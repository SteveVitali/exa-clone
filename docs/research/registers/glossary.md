# Glossary & ontology

**Register id prefix:** `term` · **Mode:** living, append-mostly (rows are corrected by a status change or a
superseding row, never silently deleted) · **Writer:** the coordinator only, folding each note's
`## Register deltas` at wave close (meta-plan §5.4, §9) · **Owner row:** every row; B3/X2 reconcile

The canonical vocabulary of the spec: our term, its definition, and its aliases in Exa's materials and in the literature. It becomes spec Appendix D. When two notes name one thing differently, record a `CF-` conflict and resolve it here.

> **Public edition.** A note id followed by *(omitted)* cites a note that is not part of the public edition. Terms that existed only for that material are left out.

| term (canonical) | definition | aliases (Exa / literature / ours-earlier) | plane | owner note | status |
|---|---|---|---|---|---|
| LEAD | An imported claim not yet re-fetched in this program (Q-3) | — | meta (evidence) | 02_A1 | harvested |
| E5 prior design | The prior reference design in a prior private research corpus (not redistributed): a design, not evidence about Exa | — | meta (evidence) | 02_A1 | harvested |
| background | An imported file that no spec claim may rest on | — | meta (evidence) | 02_A1 | harvested |
| search type | Exa's per-request compute/capability tier on /search | type; tier; lite/auto/deep-lite/deep; legacy instant/fast/deep-reasoning; "Lite": cache-only tier, same search as Fast (04_A4); legacy SDK types `neural`, `keyword`, `hybrid` (09_A8) | serving | 03_A3; 04_A4; 09_A8 | harvested |
| capability profile | The allow-list of parameters a tier accepts (lite's closed list) · 11_B1: the parameters a tier accepts | compute profile (the retrieval and ranking work a tier performs) | serving | 03_A3; 11_B1 | harvested |
| inline contents | The contents object on /search that returns text/highlights/summary per result | contents options | serving | 03_A3 | harvested |
| highlights | Query-relevant extractive passages per result, relevance-sized by default; a per-request, query-dependent model (04_A4) | snippets, excerpts, chunks (Tavily), smart chunks (Brave) | serving / model | 03_A3; 04_A4 | harvested |
| Dynamic Highlights | Highlights with one shared context budget across the result set (beta header); one forward pass across documents (04_A4) | — | serving / model | 03_A3; 04_A4 | harvested |
| summary | A per-page LLM summary, optionally JSON-schema-shaped | — | serving | 03_A3 | harvested |
| maxAgeHours | The per-request cache-age bound triggering a live fetch | max_age_hours (Tavily), max_age_seconds (Parallel/Perplexity), maxAge (Firecrawl); legacy livecrawl | serving / freshness | 03_A3 | harvested |
| live fetch | A request-time fetch via the user-fetch identity | livecrawl; ExaUser fetch | acquisition / serving | 03_A3 | harvested |
| livecrawlTimeout | The deadline for a live fetch (ms) | — | serving | 03_A3 | harvested |
| statuses | The per-URL outcome array in a /contents 200 | — | serving | 03_A3 | harvested |
| source (status) | Whether content came from cache or a fresh crawl | cached / crawled | serving | 03_A3 | harvested |
| snapshot / snapshotAsOf | The newest stored version ≤ t | crawledBeforeDate (deprecated); Time Machine (Perplexity); as_of (Parallel) | serving / history | 03_A3 | harvested |
| entity (result) | The typed side payload {id, type, version, properties} on a result | entities[] | entities / serving | 03_A3 | harvested |
| entity page / Library page | The canonical exa.ai/library/<type>/<id> document for an entity | Library; view (a) | entities | 03_A3 | harvested |
| render-on-request page | A page built at read time from a live store (flights) | view (b) | verticals | 03_A3 | harvested |
| ephemeral listing | A per-query listing document (places) | view (c) | verticals | 03_A3 | harvested |
| category | The request hint routing to a vertical/dedicated index | data category; search_type (Perplexity) | serving | 03_A3 | harvested |
| warnings / notices | Developer-facing request notes / model-facing result-provenance notes · 09_A8: a notice describes how results were produced and is shown to the model; a warning describes the request (e.g. `IGNORED_FIELD`) and is for the developer | IGNORED_FIELD; RESTRICTIONS_RELAXED; notice vs. warning | serving | 03_A3; 09_A8 | harvested |
| output / grounding | Synthesised content and per-field citations with confidence | research basis (Parallel) | agentic / serving | 03_A3 | harvested |
| objective | The caller's broader goal, passed alongside the query | — | serving | 03_A3 | harvested |
| userIdentifier | An opaque end-user id for attribution (kept under ZDR) | — | platform | 03_A3 | harvested |
| Agent run | A durable async research job on /agent/runs | task run (Parallel); research task (Tavily/Linkup) | agentic | 03_A3 | harvested |
| effort | The Agent cost/thoroughness level (minimal…xhigh, auto, ultra) | processor (Parallel); reasoning.effort | agentic | 03_A3 | harvested |
| ACU | Agent Compute Unit, the metered model-compute unit · 09_A8: the billing unit of Agent runs, also used by Agent Monitors | agent compute unit; `totalAcus` (Agent Monitors); "agent compute unit (billing unit, not cost)" (47_I2) | agentic / billing | 03_A3; 09_A8 | harvested |
| stopReason | Why a run ended (schema_satisfied, budget_reached, …) | termination reason (Parallel FindAll) | agentic | 03_A3 | harvested |
| stop vs. cancel | Graceful end keeping results vs. abort | — | agentic | 03_A3 | harvested |
| Exa Connect / data source | A federated partner tool attached to an Agent run; runtime federation of partner data sources into Agent runs (04_A4) | dataSources; data connectors (Parallel) | agentic | 03_A3; 04_A4 | harvested |
| Webset | A durable, verified, enriched entity collection | FindAll run (Parallel, closest) | agentic | 03_A3 | harvested |
| criterion evaluation | The per-criterion yes/no/unclear verdict with references | — | agentic | 03_A3 | harvested |
| enrichment | A per-item extracted field (7 formats) | — | agentic | 03_A3 | harvested |
| import | A customer CSV used to enrich, scope or exclude | — | agentic | 03_A3 | harvested |
| Monitor (search) | An interval-scheduled deduplicated search delivering to a webhook | — | agentic | 03_A3 | harvested |
| Monitor (Websets) | A cron-scheduled search that appends items to a Webset | — | agentic | 03_A3 | harvested |
| Batch | Async JSONL execution of many requests (beta) | Task Group (Parallel); Batch (Perplexity) | platform | 03_A3 | harvested |
| ZDR | The Zero Data Retention team mode | — | platform / compliance | 03_A3 | harvested |
| compliance mode | Per-request compliance: "hipaa" restricting to cache-only | — | platform / compliance | 03_A3 | harvested |
| region endpoint | api.eu.exa.ai; a region-locked key | data residency | topology | 03_A3 | Exa evidence term only; not adopted (Q-43(c), ADR-074) [66_X7] · prior: harvested |
| x402 / MPP | Keyless pay-per-request protocols on /search and /contents | — | platform / billing | 03_A3 | harvested |
| lifecycle state | stable/beta/legacy/deprecated/removed (x-exa-lifecycle) | — | platform | 03_A3 | harvested |
| Canon | Exa's search-pipeline orchestrator (typed request DAG) | request DAG runtime (ours, HD-5); ≈ our executor plus plan templates (41_H2) | serving | 04_A4 | harvested |
| Cosmos / Orion / Andromeda / Nebula | Exa internal names: crawl history; value-tiered, mutually exclusive serving indexes; Lance content cache (as in 01_A7) | — | data platform / serving | 04_A4 (01_A7) | harvested |
| exa-d | Typed derived-column framework on Lance and Ray Data (2026-01) | — | data platform | 04_A4 | harvested |
| Skeleton | Exa's streaming and backfill engine (2026-11) | — | data platform | 04_A4 | harvested |
| atto-batch | Skeleton's sub-fragment work unit | — | data platform | 04_A4 | harvested |
| Exacluster | Exa's 144×H200 training and batch cluster | Hephaestus | model plane | 04_A4 | harvested |
| open eval | A query-list eval over any index, graded by an LLM (Exa usage) | — | eval | 04_A4 | harvested |
| groundedness (discriminative) vs correctness (generative) | The WebCode metric pair: whether output is supported by retrieved evidence vs. whether the answer is right | — | eval | 04_A4 | harvested |
| row-F1 | Completeness metric for list tasks | ATLAS, WideSearch usage | eval | 04_A4 | harvested |
| Scout | Exa's neutral benchmark agent harness · 09_A8: Exa's fixed, model-agnostic research loop used to compare search APIs under identical budgets | — | eval | 04_A4; 09_A8 | harvested |
| ExaSearchBot / ExaUser / ExaSearchBot-Images | Exa crawler identities (Web Bot Auth, RFC 9421) | — | acquisition | 04_A4 | harvested |
| Data Index | Exa's term for its vertical source catalogue | — | verticals | 04_A4 | harvested |
| Knowledge Platform team | The Exa team that builds the knowledge engine (construction + retrieval) | — | knowledge | 01_A7 F1 | harvested |
| Index Intelligence | Exa research track owning the signals and decisions for indexing, link following, dedup, staleness and junk | — | corpus selection | 05_A5 *(omitted)* | harvested |
| Content Understanding | Exa research track for page parsing, classification, date extraction, quality and credibility | — | processing | 05_A5 *(omitted)* | harvested |
| planner regret | The extra latency or recall loss of the chosen plan against the best sampled alternative (gap G-2) | — | knowledge query / eval | 05_A5 *(omitted)* | proposed |
| decision-driving number | An estimate that selects between designs; numbers that select nothing go to the B2 worksheet | — | meta (method) | 06_L1 *(omitted)* | harvested |
| confidence tiers | DOCUMENTED / DISCLOSED / INFERRED / PROPOSED / UNKNOWN (D5) | — | meta (evidence) | 06_L1 *(omitted)* | harvested |
| near-duplicate | Pages whose main content differs only in a small portion (ads, timestamps, boilerplate); detected by Simhash Hamming distance ≤ k | near-dup | acquisition / processing | 06_L1 *(omitted)* | harvested |
| Simhash | Charikar's fingerprint over weighted features, in which similar documents get fingerprints with small Hamming distance | — | processing | 06_L1 *(omitted)* | harvested |
| change detection (recrawl) | Comparing a page's new fingerprint with its previous one to decide whether to re-derive (e.g. re-embed); distinct from cross-URL dedup | — | acquisition / processing | 06_L1 *(omitted)* | harvested |
| origin namespace prefix | A prefix that qualifies every imported claim id by its prior store (`dr:`, `dr-crawl:`, `ho16:`, `ho16-eng:`, `ho16-src:`, `r1118:`, `r1120:`, `r1128sd:`, `r1128pk:`, `src:`), because bare ids collide (07_A2 Method) | — | meta (evidence) | 07_A2 | harvested |
| SUPERSEDED-BY | Status of an imported claim whose content a program row re-fetched; the superseding id is the citable one | — | meta (evidence) | 07_A2 | harvested |
| LEAD (E5) | Prior reasoning that no fetch can verify; the owning row re-derives it from requirements and E4 sources | — | meta (evidence) | 07_A2 | harvested |
| acquisition generation | A monotone per-(URL, profile) attempt order reserved before dispatch; selects the head, never real-world time | — | acquisition | 08_A6 | harvested |
| representation head / content head | The selected current observation for a representation · 14_B3: per-URL newest admissible copy (rule W1) vs. per-representation head by generation (D7). | content head (14_B3) | acquisition / observation | 08_A6; 14_B3 | harvested |
| desired generation | A non-reused control-plane fencing token for a processing target · 25_E2: per derived column, naming the definition to compute (`building`) or consume (`serving`) | — | data platform | 08_A6; 25_E2 | harvested |
| materialization vs activation | An artifact committed under its key vs promoted to current · 14_B3: a replica (or, at a quantile, a region) starting to serve a release; ≠ publication. | — | data platform | 08_A6; 14_B3 | harvested |
| admissible cut | An input cut containing whole transactions and closed over dependencies · 14_B3: a cut of complete transactions plus dependency closure, from the same commit protocol (A6-067). | — | data platform | 08_A6; 14_B3 | harvested |
| input-consumed vs output-complete watermark | Input-consumed: the inputs up to a position were read; output-complete: every required output for the cut is committed. Only output-complete licenses publication (A6-067) · 14_B3: every required output for a cut is committed (≠ input-consumed). | — | data platform | 08_A6; 14_B3 | harvested |
| release manifest / web release / ServingRelease | A per-stack pinned set of backend handles · 14_B3: an immutable, content-addressed manifest naming every value tier's view segments, components, models, input cut, `ke_cut` and readiness (D6) (alias: ServingRelease, A6). | web release (14_B3) | indexing / serving | 08_A6; 14_B3 | harvested |
| visibility ledger | The newest eligible revision per logical key | — | data platform / indexing | 08_A6 | harvested |
| egress permit | Single-use, attempt-bound admission to send one request | — | acquisition | 08_A6 | harvested |
| bounded overshoot (P) | The stated bound P on outstanding permits (requests an origin may receive beyond its budget) during egress failover (A6-022) | — | acquisition | 08_A6 | harvested |
| assembly record | A fragment backfill coverage record | — | data platform | 08_A6 | harvested |
| provenance group | Correlated sources that count as one witness | F3 sense: a distinct source host, vendor or registry contributing evidence, not F4's copy group (31_F3); F4 sense: copy group (32_F4); senses in conflict: CF-109 (CF-F4-3); copy group (32_F4: a set of claims that counts as one witness: same source, host template, near-duplicate cluster (origin), host family or declared lineage; refines F3's provenance group) | knowledge | 08_A6; 31_F3; 32_F4 | harvested |
| open-world semantics | Unknown ≠ false, except under a declared closed-world scope (INV-A6-c) | — | knowledge query | 08_A6 | harvested |
| candidate-limited ranker | — (listed by 08_A6 without a definition; define at reconcile) | — | serving | 08_A6 | harvested |
| Agent Monitor | A beta Exa object that keeps an entity × field table fresh on a cadence (≥ 6 h); cells are typed, cited values; changes appear in a versioned feed · 11_B1: an SDK-only Exa beta | `/agent/monitors` | agentic / knowledge | 09_A8; 11_B1 | harvested |
| backtest (Agent Monitors) | A one-shot job that fills fields for entities using only news published within a past window; it expires | — | agentic | 09_A8 | harvested |
| `Exa-Beta` token | A dated identifier (e.g. `agent-monitors-2026-08-04`) sent in a comma-separated header to enable a pre-GA feature | — | platform / API | 09_A8 | harvested |
| call window (MCP) | The bounded time a long-running tool call holds before returning `running` + id for resumption | — | agentic / MCP | 09_A8 | harvested |
| degraded result (Scout) | An answer produced by a forced synthesis turn after a budget was exhausted, labelled with its stop reason | — | evaluation | 09_A8 | harvested |
| MCP tool names | The current Exa MCP tool names (`web_search_exa`, `web_fetch_exa`, `agent_run`, …) | `crawling_exa` → `web_fetch_exa`; `agent_create_run` etc. → `agent_run` | agentic / MCP | 09_A8 | harvested |
| visibility contract | What a KE query may see while data converges (snapshot promotion, ordered live updates, version-stable cursors) | — | knowledge query | 10_L2 *(omitted)* | harvested |
| hub entity | A graph node whose degree makes unbounded traversal infeasible | — | knowledge query | 10_L2 *(omitted)* | harvested |
| response profile | `compat` (schema-exact by default) or `extended` (opt-in additive fields) | `<P>-Profile` | serving / API | 11_B1 | harvested |
| error registry | the single tag → status, retry class and per-surface serialiser table | — | serving / API | 11_B1 | harvested |
| retry class | the client action a status implies (D8 table) | retryable | serving / API | 11_B1 | harvested |
| canonical job | the internal job record and state machine behind every async surface | job kind | agentic | 11_B1 | harvested |
| container resource | a long-lived resource with child jobs (Webset, Monitor) whose status is derived | — | agentic | 11_B1 | harvested |
| idempotency key | the client header deduplicating job creates for 24 h | `Idempotency-Key`; `externalId` (Websets) | platform / API | 11_B1 | harvested |
| read-set token | the opaque serialisation of a read set, carried in `x-<P>-release` (aliases: releaseId, B1; release token, A6). · was (11_B1): the opaque id of the index publication set that served a request | `x-<P>-release`; release id / releaseId (11_B1); release token (08_A6) (naming reconciled: CF-048) | serving | 11_B1; 14_B3 | harvested |
| release pinning | serving a request from a named retained release (C2) | `<P>-Release` | serving | 11_B1 | harvested |
| ranking stability | identical ordered result ids within a release for the non-generative tiers | determinism | serving | 11_B1 | harvested |
| observation clock | the fetch-completion time of a stored copy; what `maxAgeHours` is measured against | `observedAt` | freshness | 11_B1 | harvested |
| `contentOrigin` | the extended per-result origin: `index_cache`, `live_fetch`, `render`, `entity_revision`, `snapshot` | — | serving / API | 11_B1 | harvested |
| freshness lanes (L0, L1c, L1i, L2–L5, L6, L7, RM1, RM2) | crawl→retrievable, vendor feed→indexed, live feed→rendered, request-time fetch, scheduled-job slack · 14_B3: L0, L1c, L1i, L2–L5 (B1), L6, L7, RM1, RM2 (D3). | L0, L1c, L1i, L6, L7, RM1, RM2 (14_B3); LD1, LD2 (publication→discovered, discovered→first-fetch; 15_C1); LR1 (acquisition half of the fresh lane; 16_C2); L8 (crawl→KE-committed; 30_F2); L9 (mention committed → resolution committed; 31_F3); L10 (input committed → statement committed (truth); 32_F4); bare "lane" in normative text means only a registered freshness lane with its ADR-059 id (ADR-073 §6(b); CF-231) | freshness | 11_B1; 14_B3; 15_C1; 16_C2; 30_F2; 31_F3; 32_F4 | harvested |
| keyset cursor / tailable cursor | an opaque cursor over an immutable sort key / one that can be resumed to read newly appended items | — | serving / API | 11_B1 | harvested |
| `{entityHost}` | our entity-page namespace | Library (Exa) | entities | 11_B1 | harvested |
| `resolvedFrom` | the extended pointer from a survivor entity to the merged-away id that was requested | — | entities | 11_B1 | harvested |
| metering unit / metering event | a billable quantity / the deduplicated event that carries it to billing | — | platform | 11_B1 | harvested |
| `<P>` | the configurable product prefix replacing brand-bearing names | — | platform / API | 11_B1 | harvested |
| legacy value / alias | an accepted old input rewritten to a canonical value, with a warning | — | serving / API | 11_B1 | harvested |
| seen-set | a monitor's record of what it has delivered | — | agentic (Monitors) | 11_B1 | harvested |
| single-flight (monitors) | at most one run per monitor at a time; a new run cancels its predecessor | — | agentic (Monitors) | 11_B1 | harvested |
| load shedding | refusing work with 503 before processing it, under system overload | — | platform | 11_B1 | harvested |
| Query class (primary class) | the routing unit QC-01…QC-14: what is sought and in what result shape | intent (Broder), user goal (Rose & Levinson), search type (Exa uses this word for **tiers**, not classes: avoid the collision) | serving | 12_B4 | harvested |
| Facet (query facet) | an orthogonal constraint decorating any class: time, geo, entityType, filters, literals, synthesis, horizon, objective | query modifier | serving | 12_B4 | harvested |
| Time-facet kinds | `window` (publication range), `recency` (prefer newest), `copyAge` (`maxAgeHours`), `asOf` (`snapshotAsOf`), `live` | — | serving | 12_B4 | harvested |
| Safe-default (additive) routing | classes add generators and reweight, never drop the baseline or hard constraints | — | serving | 12_B4 | harvested |
| Routing regret | the quality loss of the chosen plan against the best available plan on the same query | — | eval | 12_B4 | harvested |
| Enumeration | a request for all entities satisfying predicates; scored by completeness (row F1) | list goal (Rose & Levinson), wide search (WideSearch), list building (Exa docs), FindAll (Parallel) | knowledge/agentic | 12_B4 | harvested |
| Known-item / navigational | a query with a single authoritative target the requester has in mind (Rose & Levinson rule) | — | serving | 12_B4 | harvested |
| Live state | a volatile fact rendered on request from a live store (flight status, scores, weather) | render-on-request view (HD-1 view (b)) | knowledge/serving | 12_B4 | harvested |
| Failure-cost order | a per-class ranking of wrong / missing / stale that sets the metric and abstention | — | eval | 12_B4 | harvested |
| Retrieval execution | one pass of candidate generation over the served indexes. Distinct from an external *request*. Deep requests and jobs issue many; a result-cache hit issues none. | — | serving / capacity | 13_B2 | harvested |
| Shard-query | one execution's work on one shard (node). Capacity is shard-queries/s per node. | — | serving / capacity | 13_B2 | harvested |
| Full-cascade execution | an execution that runs light rerank → heavy rerank (every surface but lite and Find Similar). | — | serving / capacity | 13_B2 | harvested |
| Payload-bearing row | a crawl-history row holding a raw payload, as opposed to a pointer to a byte-identical earlier payload. These rows are the Snapshot versions. | — | data platform | 13_B2 | harvested |
| Value tier T0/T1/T2 | a mutually exclusive partition of the served set with its own representation, residence and refresh quota (HD-12). Not a latency tier. (HD-12 value tiers; cf. 'search type' for latency tiers) | 39_G5 alias trap: value tier ≠ storage temperature (hot/warm/cold) ≠ latency tier (lite…deep) | indexing / serving | 13_B2; 39_G5 | harvested |
| Candidate code / rescoring vector | the compressed in-RAM vector used for candidate generation, and the higher-precision vector used to rescore candidates. | — | serving / capacity | 13_B2 | harvested |
| MFU | achieved fraction of a GPU's peak FLOPs for a workload. | — | model plane | 13_B2 | harvested |
| Sweep time | served docs ÷ successful fetches per day; the time one full pass of the served set would take. | — | acquisition | 13_B2 | harvested |
| Worksheet id | a stable assumption or derived id in `docs/design/capacity/`. | — | meta (capacity) | 13_B2 | harvested |
| read set | the tuple `{region, R, K, C, E, M}` a request reads (D4). | — | consistency | 14_B3 | harvested |
| component | a separately cut index inside a release (a dedicated vertical index). | — | indexing / publication | 14_B3 | harvested |
| input cut | the doc-table version a release is built from. | — | indexing / publication | 14_B3 | harvested |
| document-complete set | the documents whose required-view artifacts for one observation are all committed by the cut. | — | indexing / publication | 14_B3 | harvested |
| per-document version agreement | every view containing a document indexes the same observation of it (INV-11). | — | indexing / publication | 14_B3 | harvested |
| required / optional view | a view a document version must be in before release vs. one that may lag. | — | indexing / publication | 14_B3 | harvested |
| hot binding window / pin retention class | retention for in-flight bindings vs. for C2 pins (D4). | — | indexing / publication | 14_B3 | harvested |
| release-aligned (`K_R`) / `K_now` | the KE version recorded in a release vs. the current `t_safe`. | — | knowledge query | 14_B3 | harvested |
| W1 | the single sanctioned wall-clock ordering (the newest observed copy). | — | consistency | 14_B3 | harvested |
| KE commit timestamp; applied watermark `w_b`; safe read timestamp `t_safe(B)` | D8. | — | knowledge query | 14_B3 | harvested |
| candidate validation | re-checking recall-backend candidates against the authoritative MVCC store at `t` (A6-094). | — | knowledge query | 14_B3 | harvested |
| snapshot base / promotion | a bulk-built KE base at a cut, caught up and switched by CAS. | — | knowledge query | 14_B3 | harvested |
| MVCC window | the fine-grained KE version retention (≈ 1 h). | — | knowledge query | 14_B3 | harvested |
| physical vs. logical rollback | re-pointing to a retained build vs. compensating commits. | — | indexing / publication | 14_B3 | harvested |
| read modes | RM-F, RM-P, RM-C, RM-L, RM-S, RM-R, RM-KF, RM-KP, RM-KA, RM-J (D5). | — | consistency | 14_B3 | harvested |
| deny set / deny epoch | the replicated set of active suppressions and its monotone version. | — | removal / compliance | 14_B3 | harvested |
| suppression (record), basis, reach | D11. | — | removal / compliance | 14_B3 | harvested |
| purge / purge tombstone | the physical removal and its permanent record. · 24_E1: distinct from policy expiry, which leaves a provenance stub (INV-1 amended text) | — | removal / compliance | 14_B3 | harvested |
| fail closed (`D_max`) | stop serving when the deny epoch is too stale. | — | removal / compliance | 14_B3 | harvested |
| fencing token | a monotone number checked by the storage side (F11). | — | consistency | 14_B3 | harvested |
| op_id | the operation id recorded atomically with a commit or publication. | — | consistency | 14_B3 | harvested |
| effect key | the stable key an effect is deduplicated on (D12). | — | consistency | 14_B3 | harvested |
| `RESYNC_REQUIRED` / `CURSOR_VERSION_EXPIRED` | explicit continuation failures (D10). | — | consistency | 14_B3 | harvested |
| Monitor window cursor | the last committed release id of a monitor (D10). | — | consistency | 14_B3 | harvested |
| first_visible_release | per-document metadata used by Monitor windows. | release stamps: `first_visible_release`, `last_material_release` (never reset; ADR-015) | indexing / publication | 14_B3 | adopted (ADR-015) [59_X2] · prior: harvested |
| norm_url | The URL normalised under policy `p`; the input to `url_key`. Replaces 14_B3 D1's `canonical_url` in that role (rename open: see conflicts) | `canonical_url` (14_B3 D1, ours-earlier) | acquisition / identity | 15_C1 | adopted (rename accepted, ADR-008) [59_X2] · prior: proposed |
| normalisation policy `p` | The versioned normalisation artefact (parser version, PSL digest, strip list, rules, test vectors); pinned per release | policy p, p₀ | acquisition / identity | 15_C1 | harvested |
| alias edge | A reversible, evidence-carrying equivalence between two `url_key`s (redirect, `rel=canonical`, sitemap, learned rule, policy migration) | — | acquisition / identity | 15_C1 | harvested |
| URL registry | The authoritative table of tracked URLs; distinct from a Monitor's seen-set (11_B1) | — | acquisition | 15_C1 | harvested |
| URL-seen key index | The exact NVMe index `url_key → packed state`, rebuildable from the registry (named to avoid clashing with "seen-set") | URL-seen (Mercator) | acquisition | 15_C1 | harvested |
| hot due set | Tracked URLs with `next_due` within the horizon (7 d) | — | acquisition | 15_C1 | harvested |
| workbench | Per-host in-memory ready queues plus a readiness heap | workbench (BUbiNG) | acquisition | 15_C1 | harvested |
| vbucket | A virtual partition of registrable domains; the unit of frontier and fetch-scheduling ownership | virtual bucket | acquisition | 15_C1 | harvested |
| registrable domain | The PSL public suffix plus one label; the unit of discovery budgets | pay-level domain, PLD (IRLbot); eTLD+1 | acquisition | 15_C1 | harvested |
| discovery budget `B_d` | The per-domain new-URL admission rate, scaled by reputation and yield | — | acquisition | 15_C1 | harvested |
| deferral tier | An exponential backoff queue for over-budget or quarantined candidates | BEAST (IRLbot) | acquisition | 15_C1 | harvested |
| pattern table | Per-host URL templates with growth and unique-content yield | — | acquisition | 15_C1 | harvested |
| front size | The number of hosts ready for dispatch; it determines throughput | front (BUbiNG) | acquisition | 15_C1 | harvested |
| `t_disc` | The discovery clock (added to the 14_B3 D2 clock registry) | — | acquisition / clocks | 15_C1 | harvested |
| capability URL | A URL whose secrecy is its access control | — | acquisition / privacy | 15_C1 | harvested |
| source class (discovery) | Where a URL candidate came from: link, link_rendered, sitemap, feed, websub, push_owner, bootstrap, partner, ke_claim, demand | — | acquisition | 15_C1 | harvested |
| crawl value V(τ) | The marginal freshness value of crawling a page τ after its last crawl, (µ/Δ)·R₁(Δτ) | crawl value function (Google) | acquisition / scheduling | 16_C2 | harvested |
| Λ, λ_host, Λ_render | Shadow prices of the class envelope, the host capacity and the render fleet (per browser-second; 19_C5 uses Λ_render in its escalation test) | — | acquisition / scheduling | 16_C2; 19_C5 | harvested |
| effective age τ_eff | Elapsed time plus β per change-indicating signal received | — | acquisition / scheduling | 16_C2 | harvested |
| change-indicating signal (CIS) | A hint that a page changed (sitemap `lastmod`, feed item, WebSub ping, push, `Last-Modified`, CDN hint), with learned recall and false-positive rate | noisy change-indicating signal (Busa-Fekete et al.) | acquisition / scheduling | 16_C2 | harvested |
| hygiene ceiling T_max | The maximum re-observation interval per value tier | — | acquisition / scheduling | 16_C2 | harvested |
| validation observation | An observation from a 304 that references the stored body and advances `t_fetch` | — | acquisition | 16_C2 | harvested |
| saturated URL | One whose recent observations all show change, so its rate is unidentifiable without probes | — | acquisition / scheduling | 16_C2 | harvested |
| staleness-at-serve (SAS) | The impression-weighted share of served results whose source changed materially since the indexed observation | — | acquisition / eval | 16_C2 | harvested |
| fresh lane (acquisition half) | The `fresh` crawl class with reserved headroom and lane LR1; G5's short Δ is the index half | — | acquisition / freshness | 16_C2 | harvested |
| `t_due`, `t_signal` | New clocks: the scheduler due time and the signal receipt time | — | acquisition / clocks | 16_C2 | harvested |
| crawl cell | One node that owns whole vbuckets and runs the workbench, the policy cache, the fetch controller and the egress gateway; the cell count equals the gateway node count (70_X10 D1) | — | acquisition | 18_C4; 70_X10 | harvested; redefined (cell count = gateway node count) [70_X10] · prior: A node that owns whole vbuckets and runs the workbench, the policy cache, the fetch controller and the egress gateway |
| egress gateway | The only process with an internet route; it is the HTTP client, checks permits per logical request, guards destinations and signs | — | acquisition | 18_C4 | harvested |
| fetch permit | A single-use token binding (attempt, `g`, vbucket epoch, identity, class, caps, deadline) | — | acquisition | 18_C4 | harvested |
| assignment epoch | A monotone per-vbucket ownership counter | — | acquisition | 18_C4 | harvested |
| handover quiet period (Q) | The wait before a new owner sends to a moved host (≈ 33 s); 53_K2 generalises it: a wait after re-grant covering the old holder's in-flight actions when the resource cannot check tokens | quiet period Q (53_K2) | acquisition | 18_C4; 53_K2 | harvested |
| view freshness (V) | The maximum age of a gateway's assignment view before it self-fences (3 s) | — | acquisition | 18_C4 | harvested |
| destination guard | The parse → resolve → unmap → special-purpose check → pin pipeline, run per connection | SSRF guard | acquisition / security | 18_C4 | harvested |
| outcome class | The closed enum of checkout results (18_C4 §4) | — | acquisition | 18_C4 | harvested |
| attempt / checkout / outcome | A network try; a unit of dispatched work; the one committed observation per checkout | — | acquisition | 18_C4 | harvested |
| fetch class | page, robots, sitemap, feed, subresource, user_page, user_subpage | — | acquisition | 18_C4 | harvested |
| render escalation | The decision to run a browser on a URL after (or instead of) its static fetch | — | acquisition / rendering | 19_C5 | harvested |
| render-gain posterior | The per-host-template Beta estimate of P(material gain from rendering) | — | acquisition / rendering | 19_C5 | harvested |
| render-direct | Rendering without a prior static fetch, committing the navigation response as the static observation | — | acquisition / rendering | 19_C5 | harvested |
| fulfil_from_obs | Answering the browser's navigation from a committed static observation | — | acquisition / rendering | 19_C5 | harvested |
| RenderGrant | A token bundling `g`, epoch, identity and subresource limits for one render | — | acquisition / rendering | 19_C5 | harvested |
| settle point | The moment capture begins (load + network-almost-idle, capped) | — | acquisition / rendering | 19_C5 | harvested |
| paired record | A static and a rendered observation of the same URL extracted by the same D1 version | — | acquisition / rendering | 19_C5 | harvested |
| interactive / bulk / eval pools | Live-fetch, background and evaluation render capacity, sharing no browsers | — | acquisition / rendering | 19_C5 | harvested |
| flight | One in-progress live fetch for a (url_key, fetch profile) at its owner shard, with an interest set of joiners | single-flight; request collapsing | acquisition / live fetch | 20_C6 | harvested |
| fetch profile | {region, retention, tenant scope, render mode, fetch class} for the user identity; the coalescing and cache-key dimension (extraction options excluded) | — | acquisition / live fetch | 20_C6 | harvested |
| recent-live tier | Owner-local results with `t_fetch` ≤ 60 s old, reusable by live-path requests | — | acquisition / live fetch | 20_C6 | harvested |
| requester-only result | A live result returnable to live-path requesters but never admitted to shared heads or cached reads (noindex, crawler-disallowed, quality-gated) | — | acquisition / live fetch | 20_C6 | harvested |
| successor flight | The single re-fetch allowed after a transient flight failure, joined only by callers with sufficient deadline | — | acquisition / live fetch | 20_C6 | harvested |
| live path / cached path | Whether a URL's policy row requires a fetch (rows 2, 5, 8, 8b) or is answered from stored state (rows 1, 4, 9, 10) | — | acquisition / live fetch | 20_C6 | harvested |
| validator reliability | Per host, the share of 304 validations later confirmed by an unchanged digest | — | acquisition / live fetch | 20_C6 | harvested |
| ContentDocument (content IR) | The section-labelled block representation of one observation's payload (CT-D1-01) | content IR | document processing | 21_D1 | harvested |
| renderer | The pure function IR + options → text (CT-D1-02) | — | document processing | 21_D1 | harvested |
| projection | A versioned, hashed view of the IR used as input by D3, G2 or F2 | — | document processing | 21_D1 | harvested |
| layout type | The structural page type (WCXB taxonomy), distinct from D2's semantic category | structural page type (WCXB) | document processing | 21_D1 | harvested |
| template profile | Per-cluster selector rules distilled from model labels | template distillation (MinerU-HTML) | document processing | 21_D1 | harvested |
| content insufficiency | D1's advisory signal that static HTML lacks the content (CT-D1-03) | — | document processing | 21_D1 | harvested |
| materialisation state | ok / empty / failed / guard-tripped, per extraction artifact (cf. "materialization vs activation") · 25_E2 (derivation bindings): `NOT_REQUIRED`, `MATERIALISED`, `VALID_NULL(reason)`, `CARRIED`, `FAILED_RETRYABLE`, `FAILED_TERMINAL`; pending = no binding at a desired generation (mapping: CF row) | — | document processing | 21_D1; 25_E2 | harvested |
| negative control (extraction) | A page whose correct output is empty or must exclude specific text, or a nonce-perturbed copy | — | document processing / eval | 21_D1 | harvested |
| text layer (PDF) | Characters encoded in the PDF content stream, as opposed to OCR output | — | document processing | 21_D1 | harvested |
| document anchoring | Feeding text-layer tokens into a VLM prompt (olmOCR) | — | document processing | 21_D1 | harvested |
| main content extraction (MCE) | Selecting a page's primary content and removing boilerplate | boilerplate removal; MCE | document processing | 21_D1 | harvested |
| `t_mod` | Last *significant* modification time of a page (its content projection changed); distinct from `t_pub` | — | document processing | 22_D2 | harvested |
| evidence family | A class of date, title or author signal with its own trust (typed structured data, OG, named meta, byline text, `time`, URL path, discovery) | — | document processing | 22_D2 | harvested |
| template date | A date shared by ≥ θ of a host's pages; treated as boilerplate | — | document processing | 22_D2 | harvested |
| stickiness (date) | The rule that a confident `t_pub` survives later observations without stronger evidence | — | document processing | 22_D2 | harvested |
| `und` / `zxx` | Undetermined language / no linguistic content (code, data) | BCP 47 / ISO 639 special codes | document processing | 22_D2 | harvested |
| format × source type | D2's two-axis category taxonomy; public categories are predicates over it | — | document processing | 22_D2 | harvested |
| materiality hash (`material_hash`) | Hash of the served metadata fields; gates downstream emission | — | document processing | 22_D2 | harvested |
| selective gazetteer | The KE alias dictionary restricted to low-ambiguity, high-prior aliases | — | document processing / KE | 22_D2 | harvested |
| selection verdict | The per-document-version decision (eligibility, cluster role, value, tier), versioned and published with a release | — | document processing / corpus selection | 23_D3 | harvested |
| cluster (near-duplicate) | A canonical-anchored star of documents verified against the canonical; generation-scoped id | — | document processing / corpus selection | 23_D3 | harvested |
| canonical / secondary / member | The served representative; an indexed, collapsed cross-domain copy; a recorded but unindexed copy | — | document processing / corpus selection | 23_D3 | harvested |
| change class | identical · cosmetic · material (per URL, against its previous version) | `ChangeClass@v` (ADR-009); byte-identical (a fourth, stricter class, ADR-009); `ref = prev` / `ref = source` | document processing | 23_D3 | adopted (ADR-009) [59_X2] · prior: harvested |
| filter-before-collapse | Hard filters run before cluster collapse (INV-D3-d) | — | serving / corpus selection | 23_D3 | harvested |
| tier plan | The daily quantile cut-offs, quotas, hysteresis and move budgets (CT-D3-04) | — | corpus selection | 23_D3 | harvested |
| exposure-corrected utility | Impressions per execution that searched the doc's tier | — | corpus selection | 23_D3 | harvested |
| soft-404 | A 2xx response whose content is an error or empty page; distinct from a challenge page (a fetch failure) | soft 404 | document processing / corpus selection | 23_D3 | harvested |
| host circuit breaker | The pause on evictions for a host with a sudden error wave | — | corpus selection | 23_D3 | harvested |
| served set | The documents selected for serving across value tiers (HD-12) | corpus selection output; hot set | corpus selection | 23_D3 | harvested |
| blob pack | An immutable, create-only object (≈ 64 MiB) of independently compressed, self-describing records with a footer index | pack | data platform (storage) | 24_E1 | harvested |
| payload ref / content ref | `{pack_id, offset, length, codec, digest}`; valid for one pack generation (INV-E1-a) | — | data platform (storage) | 24_E1 | harvested |
| pointer observation | An observation whose body is byte-identical to the representation head's; carries `dedup_of` and no payload | WARC `revisit` record (literature) | observation layer | 24_E1 | harvested |
| provenance stub | The ≈ 80 B residue of an expired observation: URL key, `t_fetch`, digest, source class, status (INV-1 amended text) | — | observation layer | 24_E1 | harvested |
| cut record | A fenced, forward-only record naming one committed version per table shard; realises `V_n` | document-table cut V_n (HLD v1) | data platform | 24_E1 | harvested |
| fragment lifecycle | OPEN → SEALED → COMPACTED | Lance fragment (literature) | data platform (storage) | 24_E1 | harvested |
| survivor pack | A long-lived pack that receives payloads carried forward past retention because they are still rooted | — | data platform (storage) | 24_E1 | harvested |
| copy class | Any registered location class that can hold observation bytes, or bytes derived from an observation, with its mechanism, maximum residence and verification; enumerated for purge (24_E1); generalised to every derived copy (28_E5, CT-161 (CT-E5-5)); 54_K3 adds class 31: bytes sent to an external LLM or Connect provider, bounded by contract retention | copy class 31, external processor (54_K3) | data platform / removal | 24_E1; 28_E5; 54_K3 | harvested |
| instant-retrieval archive class (S4) | A cold object class with millisecond reads, a minimum duration and per-GB retrieval fees | S3 Glacier Instant Retrieval (GIR) | data platform (storage) | 24_E1 | harvested |
| artifact key | H(definition digest, identities of the immediate input values, declared context): the identity of one derived value; input identity is the value's own artifact key or payload digest, never `obs_id` | `artifact_key` (14_B3); action hash (Bazel); data version (Dagster) | data platform | 25_E2 | harvested |
| binding | The (row version, column) slot holding state, artifact key and value; column-file metadata holds the generation and digest | — | data platform | 25_E2 | harvested |
| valid null | A computed answer of "none / unknown", distinct from not computed and from failed (`VALID_NULL(reason)`) | — | data platform | 25_E2 | harvested |
| inactive candidate | A stored output that failed the binding condition; retained (TTL), never bound | — | data platform | 25_E2 | harvested |
| early cutoff / backdating | Stopping recomputation where a re-derived value is unchanged | early cutoff (Build Systems à la Carte); backdating (Salsa) | data platform | 25_E2 | harvested |
| gate / carry-forward | A versioned approximate-reuse decision recorded as `CARRIED`; 36_G2: a recorded reuse of a prior observation's embedding for a new observation that passed the change gate | `CARRIED` (36_G2); carry-forward (36_G2); lexical gate (35_G1) | data platform | 25_E2; 36_G2 | harvested |
| impact plan | A priced dry run of a definition activation | — | data platform | 25_E2 | harvested |
| stage group | Fused derivation nodes sharing a resource class and commit: G-CPU, G-EMB, G-RICH, G-AGG, G-LLM | — | data platform | 25_E2 | harvested |
| seal class | `blocking` or `late`: whether a column must be terminal before a fragment seals | — | data platform | 25_E2 | harvested |
| Frankenbuild | An output paired with a different sample of a nondeterministic input | Build Systems à la Carte | data platform | 25_E2 | harvested |
| read pool / write pool / burst / archive | The model-serving plane's capacity families: read pools per serving region (query encode, rerank, highlights); write pools in the home region (embedding, extraction, classifiers, backfill) | — | model plane | 26_E3 | harvested |
| sub-pool (Q, H, L, LC; EMB, EXT, CLS, BF) | A per-profile deployment inside a pool | — | model plane | 26_E3 | harvested |
| lending | The temporary assignment of an idle read GPU to an evictable write class, reclaimed within one bounded batch | — | model plane | 26_E3 | harvested |
| model set (`M`) | The content-addressed set of model roles a release names and a read set binds (CT-E3-4) | `models` (CT-066, replaced by `model_set_id`) | model plane | 26_E3 | harvested |
| serving profile | A model plus its task, template, truncation, batching and engine class (CT-E3-2) | — | model plane | 26_E3 | harvested |
| runtime descriptor | The hash of everything below the weights that can change numerics (CT-E3-3) | — | model plane | 26_E3 | harvested |
| canary row | A fixed probe input inside every write batch whose output must match its certified value | — | model plane | 26_E3 | harvested |
| pool pressure | The age-based backpressure signal of the model plane (CT-E3-7); composed into the pressure register | — | model plane | 26_E3 | harvested |
| doorbell | A post-commit announcement (CT-E4-1) that tells consumers to look; never the authority (INV-E4-a) | notification; pointer message (Skeleton SQS) | data platform (propagation) | 27_E4 | harvested |
| position | A consumer's durable progress: `(table, shard, version)` or `(feed, partition, seq)` | offset; checkpoint | data platform (propagation) | 27_E4 | harvested |
| feed fragment | An immutable file of feed records written by the producing commit (an in-commit outbox) | transactional outbox (literature) | data platform (propagation) | 27_E4 | harvested |
| `emitted_through_v` | The feed heartbeat: the producing version through which a partition's records are complete | heartbeat record (Spanner change streams) | data platform (propagation) | 27_E4 | harvested |
| partition lineage | Parent → children records written on reshard; parents are drained first | parent/child shards (DynamoDB Streams, Spanner) | data platform (propagation) | 27_E4 | harvested |
| `doc_gen` | The per-document version, assigned by the single writer of the document's shard | — | data platform (propagation) | 27_E4 | harvested |
| apply-if-newer | A per-key update applied only when its logical version exceeds the applied one | — | data platform (propagation) | 27_E4 | harvested |
| consumer class P / V / R / X | Positional, versioned, id-registry and external effect handling | — | data platform (propagation) | 27_E4 | harvested |
| replay horizon / dedup horizon | How far back a source may redeliver / how far back a registry remembers ids | IdRegistry window (Photon) | data platform (propagation) | 27_E4 | harvested |
| pressure register | The per-(stage, class, region) age, backlog and level record (CT-E4-5) | — | data platform (propagation) | 27_E4 | harvested |
| shed ladder | The ordered admission and class reductions taken per pressure level | — | data platform (propagation) | 27_E4 | harvested |
| sidelining | Moving old first-attempt items to a backlog sub-queue drained after the live queue | sideline queue (AWS Builders' Library) | data platform (propagation) | 27_E4 | harvested |
| hold window H / hold-then-degrade | The bounded wait for optional views before lexical-only entry | — | data platform (fresh lane) | 27_E4 | harvested |
| cursor root | A retention root that keeps a lagging consumer's position readable, up to a cap | — | data platform (propagation) | 27_E4 | harvested |
| replicated cut | The newest cut whose every shard version is replicated to a region | — | data platform (replication) | 27_E4 | harvested |
| broadcast table | A control table replicated by epoch snapshots plus deltas, with a staleness policy (CT-E4-8) | — | data platform (replication) | 27_E4 | harvested |
| propagation stamps | The per-version hop timestamps (CT-E4-9) | stamp (53_K2: the write path's unit of tracing) | data platform (observability) | 27_E4; 53_K2 | harvested |
| migration controller | The single fenced control-plane component that drives every `Migration` record through the shared state machine | — | data platform (migrations) | 28_E5 | harvested |
| cutover mode | atomic · convergent · bucket-atomic · aggregate-diff, selected by a target's coupling class | — | data platform (migrations) | 28_E5 | harvested |
| expand / backfill / verify / cutover / bake / contract | The migration states (F1 delete-only/write-only → reorganisation → public, then the reverse) | expand/contract, parallel change (Fowler); F1 schema-change states | data platform (migrations) | 28_E5 | harvested |
| parity criterion | Before an atomic switch, per tier: served docs lacking the new generation ≤ those lacking the old + δ | — | data platform (migrations) | 28_E5 | harvested |
| staged gate | A go/no-go after a tier's backfill (G-T0, G-T1), before the T2 spend | — | data platform (migrations) | 28_E5 | harvested |
| priority flip | Promoting the new generation's dual-write to the fresh class shortly before cutover | — | data platform (migrations) | 28_E5 | harvested |
| tiered bake | Dual-maintaining the old space after cutover only where rollback gaps hurt (T0, T1) | — | data platform (migrations) | 28_E5 | harvested |
| revoked | A registry state for a defective definition, runtime or model whose artifacts are never reused (INV-E5-e) | — | data platform | 28_E5 | harvested |
| materiality (repair) | The subset of a repair's lineage scope whose projections actually change | cf. materiality hash (22_D2) | data platform (repair) | 28_E5 | harvested |
| affected-set fence | A downstream migration defers rows that an upstream migration is about to change | — | data platform (migrations) | 28_E5 | harvested |
| view-family lock | At most one atomic migration per family of compared views | — | data platform (migrations) | 28_E5 | harvested |
| live root | Anything that can still read an old version: a pin, a feed fragment, a cursor root, the rollback set, a frozen eval cut, a legal hold | retention root (24_E1 CT-132 (CT-E1-4)) | data platform | 28_E5 | harvested |
| derived suppression / derive-on-sight | A suppression re-keyed under a new identity policy before the pointer moves, or created at intake on a legacy-key hit | — | removal | 28_E5 | harvested |
| removal closure | The lineage walk from a removal scope to every artifact in every class, generation and region | — | removal | 28_E5 | harvested |
| D_force | The forced-compaction deadline: RM2 − pin horizon − GC delay − verification = 20 d | — | removal | 28_E5 | harvested |
| expedited purge | A purge with a deadline shorter than RM2 (target ≤ 72 h), using forced compactions and purge substitutes | — | removal | 28_E5 | harvested |
| PurgeLog | The append-only log of hashed purged keys that every restore applies before serving (CT-E5-7) | — | removal | 28_E5 | harvested |
| canary purge | A weekly erasure of a tagged synthetic page that traversed every copy class | — | removal | 28_E5 | harvested |
| dark read | An aggregate-only comparison of the staged new release against live results on sampled non-ZDR traffic | shadow traffic (literature) | data platform (migrations) | 28_E5 | harvested |
| mention | A source-scoped reference to a would-be entity (`mention_key`), stable across observations of one source | — | knowledge (representation) | 29_F1 | harvested |
| claim (KE) | One source's assertion about a mention; refines 14_B3's "claim" to source-keyed identity (CF-097 (CF-F1-1)) | claim (14_B3: observation-keyed); per-source claim (qualified term; ADR-021, ADR-066) | knowledge (representation) | 29_F1 | adopted (ADR-021) [59_X2] · prior: harvested |
| evidence (witness) | One observation run's support for a claim, with locator and witness time | witness | knowledge (representation) | 29_F1 | harvested |
| statement | The entity-level group of claims with the same value; carries truth status, rank and probability (B2's `ke_claims` population; CF-098 (CF-F1-2)) | fact (informal); Wikibase statement; "KE statement item" (serving name for an F1 statement pinned in band 0; 58_X1, facet on CF-150); "KE claim" (B4/H3/H4/H5 usage, to be renamed); "KE statement" (qualified term, ADR-066 §1); 3×10¹¹ KE statements vs 6×10¹¹ per-source claims (ADR-021 §3; ADR-073 §6(e)) | knowledge (representation) | 29_F1 | adopted (ADR-021, ADR-066) [59_X2] · prior: harvested |
| value kind | VALUE / SOME_VALUE / NO_VALUE | value / some-value / no-value snaks (Wikibase) | knowledge (representation) | 29_F1 | harvested |
| retraction | A source stops asserting a claim (scope-complete set); distinct from **withdrawal** (source suppressed or replaced) | withdrawal (the distinct case) | knowledge (representation) | 29_F1 | harvested |
| witness time | When a source presented a fact as current (`t_pub` or `t_fetch` with basis) | qualified homonym of "witness" (ADR-073 §6(c); CF-232) | knowledge (time) | 29_F1 | harvested |
| separator qualifier | A qualifier under which a single-valued predicate may take several values | — | knowledge (representation) | 29_F1 | harvested |
| current-value projection | Best-rank statements valid at the query's valid time | "truthy" (Wikibase) | knowledge (serving) | 29_F1 | harvested |
| schema view | A versioned render from statements to a public type's closed `properties` | — | knowledge (representation) | 29_F1 | harvested |
| primary type / namespace | The type fixed at minting that sets an entity id's path segment (CF-099 (CF-F1-3)) | — | knowledge (identity) | 29_F1 | harvested |
| derived statement | An aggregate computed from a KE cut; never corroboration | — | knowledge (representation) | 29_F1 | harvested |
| KE projection | A rebuildable, watermarked index built from KE tables (distinct from 21_D1's IR "projection") | projection (29_F1) | knowledge (serving) | 29_F1 | harvested |
| extraction cascade | Cost-ordered extractors: identifiers → markup → wrapper → LLM | — | knowledge (extraction) | 30_F2 | harvested |
| residual-value router | The CPU scorer that admits model work for predicates not already covered | — | knowledge (extraction) | 30_F2 | harvested |
| focus window | The block subset given to the model, with recorded input coverage | — | knowledge (extraction) | 30_F2 | harvested |
| grounding (extraction) | Locating an extracted value's verbatim quote in the input | span alignment (LangExtract) | knowledge (extraction) | 30_F2 | harvested |
| derivability | The value is the deterministic normalisation of its quote | — | knowledge (extraction) | 30_F2 | harvested |
| assertion set | One extractor run's committed output for one source scope | — | knowledge (extraction) | 30_F2 | harvested |
| coverage proof | The block or partition that justifies a retraction | — | knowledge (extraction) | 30_F2 | harvested |
| host-template scope | A source key for content repeated across a host's pages | — | knowledge (extraction) | 30_F2 | harvested |
| wrapper profile | Synthesised field rules for one D1 template cluster | wrapper (wrapper induction) | knowledge (extraction) | 30_F2 | harvested |
| delivery / manifest | A vendor's finalised, immutable unit and its declaration | revision (AWS Data Exchange) | knowledge (vendor ingest) | 30_F2 | harvested |
| shrink guard | The partition row-count check before absence-based retraction | — | knowledge (vendor ingest) | 30_F2 | harvested |
| licence class | The compiled display and use flags on a vendor claim (`license_class`) | — | knowledge (vendor ingest) | 30_F2 | harvested |
| bulk lane / live L2 lane | F2's two vendor-ingest paths: bulk loads (base build and promotion) and live deltas under lane L2 | — | knowledge (vendor ingest) | 30_F2 | harvested |
| subject mention / reference mention | A mention whose role designates the source's subject (rich profile) versus one that names another entity inside a claim (thin profile) | — | knowledge (entity resolution) | 31_F3 | harvested |
| subject linkage / reference linking | Record linkage over identity profiles versus entity linking with NIL | record linkage / entity linking (literature) | knowledge (entity resolution) | 31_F3 | harvested |
| NIL / pending | A mention with not enough identity to decide (indexed for later) / one awaiting a verifier, review or evidence; neither means "different" | — | knowledge (entity resolution) | 31_F3 | harvested |
| identity profile | A per-entity multiset of identity features from member claims, weighted by independent provenance groups | — | knowledge (entity resolution) | 31_F3 | harvested |
| blocking route · stop key · meta-blocking weight | One candidate-generation key family · a key whose posting list exceeds `B_max` · Σ IDF of keys two items share | — | knowledge (entity resolution) | 31_F3 | harvested |
| pair completeness (PC) · reduction ratio (RR) | Blocking recall · the share of comparisons avoided | pairs quality (Papadakis et al.) | knowledge (entity resolution) | 31_F3 | harvested |
| silver positives (leave-one-route-out) | Pairs sharing a registry-issued id, used to estimate the recall of the other routes | — | knowledge (entity resolution) | 31_F3 | harvested |
| match weight / band precision | A Fellegi–Sunter log₂ Bayes factor sum / measured precision of the decisions in a weight band | — | knowledge (entity resolution) | 31_F3 | harvested |
| hard link · cannot-link · lock | A merge-grade identifier agreement · a hard incompatibility · a human-imposed must-link or cannot-link constraint | must-link (literature) | knowledge (entity resolution) | 31_F3 | harvested |
| bridge | An edge whose removal splits a cluster; a hold signal | — | knowledge (entity resolution) | 31_F3 | harvested |
| structural operation · commutative attach | Merge, split, move, unmerge or mint · an attach that conflicts only with status changes | — | knowledge (entity resolution) | 31_F3 | harvested |
| redirect closure · effective entity | `redirect*(membership target)` at T | — | knowledge (identity) | 31_F3 | harvested |
| survivor · anchor weight · id inheritance | The oldest-minted id · founding mentions, locked must-links and strong keys of an id · plurality assignment of old ids to new clusters on a re-run | — | knowledge (identity) | 31_F3 | harvested |
| keyed minting | Id bits derived from a hash of the mint key, so replays agree (CF-104 (CF-F3-2)) | keyed mint (ke-internal cluster) | knowledge (identity) | 31_F3 | adopted (ADR-022) [59_X2] · prior: harvested |
| do-not-resurrect tombstone | Hashed keys of an erased entity that make new mentions attach to it, suppressed | — | knowledge (identity) / removal | 31_F3 | harvested |
| identity merge vs corporate action | "Always the same entity" vs a real-world event modelled as a relation | DUPLICATE vs MERGED / CORPORATE_ACTION (LEI-CDF 3.1) | knowledge (identity) | 31_F3 | harvested |
| slot | `(effective entity, predicate@v, separator key)`, the unit of truth evaluation | data item (truth-discovery literature); X2 form: The `(entity, predicate, separator)` triple that truth discovery decides (ADR-021) | knowledge (truth) | 32_F4 | adopted (ADR-021) [59_X2] · prior: harvested |
| structural vs statistical dependence | Groups computed without truth outputs (safe for F3) vs dependence inferred from shared rare false values (F4-internal) | copy detection (literature) | knowledge (truth) | 32_F4 | harvested |
| breadth cap | The cap on the combined weight of unestablished sources per value | — | knowledge (truth) | 32_F4 | harvested |
| established source | A trust key with ≥ 50 contestable claims that is at least 30 days old | — | knowledge (truth) | 32_F4 | harvested |
| contestable slot | A slot with ≥ 2 independent groups, or an authority or audit label; the only slots that update trust | — | knowledge (truth) | 32_F4 | harvested |
| trust key / back-off | A hierarchical source identifier (class → publisher → predicate family → predicate); estimation uses the nearest level with enough data | — | knowledge (truth) | 32_F4 | harvested |
| `a_lcb` | The 10% lower bound of a source's accuracy posterior | — | knowledge (truth) | 32_F4 | harvested |
| effective witness time | Witness time minus the source's capture lag | — | knowledge (time) | 32_F4 | harvested |
| inferred transition bound | A valid-interval bound `(after, before]` between witnesses, basis `INFERRED_TRANSITION` | — | knowledge (time) | 32_F4 | harvested |
| currency (`P_now`) | The probability that a current fact still holds now, computed at read time from `held_through` and `λ_p` | — | knowledge (truth) | 32_F4 | harvested |
| freshness sidecar | The daily table of `held_through` per statement (CF-108 (CF-F4-2)) | — | knowledge (truth) | 32_F4 | harvested |
| fragile statement | A statement whose status depends on a single group | — | knowledge (truth) | 32_F4 | harvested |
| precision back-off | Accepting a coarser value when finer candidates conflict | — | knowledge (truth) | 32_F4 | harvested |
| leaning dispute | A dispute whose preferred value has P ≥ 0.6 and a margin ≥ 0.2 (CF-107 (CF-F4-1)) | — | knowledge (truth) | 32_F4 | harvested |
| KQ IR | The KE's internal, typed, versioned plan language (CT-201 (CT-F5-1)) | — | knowledge (query) | 33_F5 | harvested |
| grounder | The schema-constrained LLM step that maps natural-language criteria to registry predicates; outputs `GroundedCriteria` | — | knowledge (query) | 33_F5 | harvested |
| residual criterion | A criterion the grounder could not type; verified downstream, never text-matched | — | knowledge (query) | 33_F5 | harvested |
| exact operator / candidate operator | Returns the KE's state at t / returns a scored candidate set validated at t | — | knowledge (query) | 33_F5 | harvested |
| exact scope | The set of partitions a plan reads exactly; it determines `t_safe` | — | knowledge (query) | 33_F5 | harvested |
| type group | The node set holding a primary type's partitions | vertical (Unicorn) | knowledge (serving) | 33_F5 | harvested |
| reverse posting term | `(pred⁻¹, object) → bitmap` of subjects, stored in the subject's partition | — | knowledge (serving) | 33_F5 | harvested |
| closure posting | A rebuildable bitmap of entities whose bounded transitive chain reaches an area (CF-113 (CF-F5-2)) | — | knowledge (serving) | 33_F5 | harvested |
| base + delta | An immutable projection base at cut c plus a timestamped in-RAM change set serving read@t | mutable over immutable index (Unicorn) | knowledge (serving) | 33_F5 | harvested |
| `K_floor` | The oldest timestamp a partition must still serve (MVCC window, `K_R` of hot releases, timestamp pins) (CF-115 (CF-F5-4)) | — | knowledge (serving) | 33_F5 | harvested |
| definition set (D) | The projection definitions (encoder generation, normalisers, closure rules) that, with ts, form the KE version (CF-114 (CF-F5-3)) | — | knowledge (serving) | 33_F5 | harvested |
| staged load / activation commit | A bulk load built into bases invisibly and made visible by one commit | — | knowledge (serving) | 33_F5 | harvested |
| plan independence | All admissible plans of an exact query return identical results at one K | — | knowledge (query) | 33_F5 | harvested |
| q-error | max(estimate/actual, actual/estimate) | — | knowledge (query) | 33_F5 | harvested |
| rung | One evaluated stage of the KE quality ladder (D1) | — | knowledge (evaluation) | 34_F6 | harvested |
| TWCS | Two-stage weighted cluster sampling (entities ∝ size, then m items) | — | knowledge (evaluation) | 34_F6 | harvested |
| frame | The population at a KE cut from which a sample is drawn | sampling frame (statistics) | knowledge (evaluation) | 34_F6 | harvested |
| judge strata | Strata defined by an LLM judge's verdict; humans label within them | — | knowledge (evaluation) | 34_F6 | harvested |
| paired diff | Labels on items whose output differs between versions at a frozen cut | — | knowledge (evaluation) | 34_F6 | harvested |
| ρ (diff fraction) | Changed share of a slice | — | knowledge (evaluation) | 34_F6 | harvested |
| fit / eval partition | Hash split of sampled units; fit labels may train scalars, and only eval labels gate | — | knowledge (evaluation) | 34_F6 | harvested |
| relative recall | Recall against a pooled set of known-correct items | — | knowledge (evaluation) | 34_F6 | harvested |
| fact currency | The share of accepted current statements still true at evaluation time (a metric; cf. currency `P_now`, 32_F4) | — | knowledge (evaluation) | 34_F6 | harvested |
| event panel | A declared stream of real-world changes with independent event times | — | knowledge (evaluation) | 34_F6 | harvested |
| Kleene partition oracle | Yes/no/unknown results must be disjoint and union to the unfiltered result | TLP (SQLancer) | knowledge (evaluation) | 34_F6 | harvested |
| known-positive recall | Planner recall on queries built from audited true statements | — | knowledge (evaluation) | 34_F6 | harvested |
| router release | The immutable, gated bundle of router configuration (exemplars, rules, grammar, LID, calibration, policy) named in the web release manifest | `RouterRelease` (CT-218 (CT-H1-1)) | serving (router) | 40_H1 | harvested |
| abstention (router) | The calibrated "not sure" outcome of class detection; selects the generic hybrid baseline | — | serving (router) | 40_H1 | harvested |
| two-sided constraint rule | Inference neither relaxes nor adds hard constraints; inferred constraints are soft priors or added generators | cf. INV-20, INV-109 (INV-H1-c) | serving (router) | 40_H1 | harvested |
| plan contingency | A declared binary trigger with one bounded action inside a plan (e.g. `EXACT_HITS_ZERO` → relax soft literals) | — | serving (router) | 40_H1 | harvested |
| lexical / dense projection (query) | The two normalised forms of one query: operators and client boilerplate removed for lexical matching; full text for the encoder | distinct from "projection" (21_D1) and "KE projection" (29_F1); see CF-121 | serving (router) | 40_H1 | harvested |
| encoder/view agreement | A dense probe uses the query vector of the probed view's model, instruction and dims | INV-108 (INV-H1-b) | serving (router) | 40_H1 | harvested |
| query interpretation | The deep-tier LLM output schema (sub-queries, soft hints, criteria) | `QueryInterpretation` (CT-219 (CT-H1-2)) | serving (router) | 40_H1 | harvested |
| hedged request | A copy of an idempotent read sent to another replica after a delay (here, the p95); the first reply wins and the loser is cancelled | hedging (Dean, Barroso) | serving (runtime) | 41_H2 | harvested |
| tied request | Copies enqueued on two servers that cancel each other when one starts | — | serving (runtime) | 41_H2 | harvested |
| coverage (execution) | The share of the bound release's documents (per tier) actually evaluated | Vespa coverage | serving (runtime) | 41_H2 | harvested |
| degradation lattice | The CORRECTNESS / REQUIRED_ONE_OF / DEGRADABLE classification of nodes, with a declared fallback and reason per degradable node | — | serving (runtime) | 41_H2 | harvested |
| execution unit (EU) | The admission cost unit; one full-cascade retrieval execution = 1 | — | serving (runtime) | 41_H2 | harvested |
| criticality | The priority class carried on every internal call (LITE, INTERACTIVE, DEEP, JOB, BATCH) | criticality (SRE book) | serving (runtime) | 41_H2 | harvested |
| binding rule | The newest release activated on ≥ h_min replicas of every touched shard group | — | serving (runtime) | 41_H2 | harvested |
| deadline safety | Σ caps + queue ≤ the tier deadline | INV-110 (INV-H2-a) | serving (runtime) | 41_H2 | harvested |
| interest-counted cancellation | A shared node is cancelled only when no consumer still wants it | INV-114 (INV-H2-e) | serving (runtime) | 41_H2 | harvested |
| partiality SLO | A cap on the rate of partial responses | — | serving (runtime) | 41_H2 | harvested |
| explain-by-replay | Reconstructing why a URL was dropped by re-running the request against its read set | — | serving (runtime) | 41_H2 | harvested |
| latency-induced probation | Temporarily excluding a slow replica while shadow-probing it | — | serving (runtime) | 41_H2 | harvested |
| query-of-death quarantine | Blocking a query fingerprint that correlates with shard crashes | — | serving (runtime) | 41_H2 | harvested |
| goodput | Throughput completed within the client's deadline without error | — | serving (runtime) | 41_H2 | harvested |
| generator | A candidate source that returns a `CandidateList` (lexical, dense, fresh window, entity alias, entity vector, KE predicate, geo listing, live render, dedicated index, host lookup, stored-vector kNN) | retriever (literature) | serving (fusion) | 42_H3 | harvested |
| collapse key | The identity fusion ranks on: entity id (for `represents` links), `cluster_id` (indexed near-duplicate cluster) or `doc_key` | — | serving (fusion) | 42_H3 | harvested |
| representative | The member returned for a collapsed key | cf. canonical / secondary / member (23_D3) | serving (fusion) | 42_H3 | harvested |
| window W (fusion) | The fused prefix admitted to the light reranker (depth + over-fetch) | homonym of "window (passage)" (44_H5); see CF-134 | serving (fusion) | 42_H3 | harvested |
| reserved slots (q_g) | The per-generator guaranteed admissions into the window | — | serving (fusion) | 42_H3 | harvested |
| band (fusion) | A fusion stratum (0 pinned, 1 containment, 2 rest) that reranking never crosses | — | serving (fusion) | 42_H3 | harvested |
| union mode | Set-valued fusion for enumeration, without a rank claim | — | serving (fusion) | 42_H3 | harvested |
| score completion | Computing a candidate's missing per-generator score at the shard | — | serving (fusion) | 42_H3 | harvested |
| TM2C2 | Convex combination of theoretical-min-max normalised scores (Bruch et al.) | CC | serving (fusion) | 42_H3 | harvested |
| `site_id` | eTLD+1 under the full Public Suffix List; distinct from `host_id` | registrable domain | serving (fusion) | 42_H3 | harvested |
| hybrid (retrieval) | Lexical ∪ dense (∪ class generators) + fusion | "hybrid search" (engines) | serving (fusion) | 42_H3 | harvested |
| RRF k | The rank constant of reciprocal rank fusion | η (Bruch et al.) | serving (fusion) | 42_H3 | harvested |
| light / heavy stage | The small cross-encoder over the fused window / the 0.6B reranker over the light head | "heavy reranker" (13_B2) = `heavy` role in CT-144 (CT-E3-4) | serving (ranking) | 43_H4 | harvested |
| head (rerank) | The top heavy-depth items of a band after the light stage | distinct from "representation head / content head" | serving (ranking) | 43_H4 | harvested |
| bounded blend | Heavy log-odds plus clipped, capped additive feature contributions | INV-119 (INV-H4-b) | serving (ranking) | 43_H4 | harvested |
| pool-then-rerank | Deep-tier pattern of light-only sub-searches, a pooled collapse, and one heavy pass against the original request | — | serving (ranking) | 43_H4 | harvested |
| `LlmSelect` | The schema-bound LLM set selector with per-item support and missing aspects | CT-236 (CT-H4-05) | serving (ranking) | 43_H4 | harvested |
| stop reason | The typed termination cause of a deep request | — | serving (ranking) | 43_H4 | harvested |
| skip regret | Quality lost when a stage is skipped, measured by sampled full runs | — | serving (ranking) | 43_H4 | harvested |
| quantum (rerank) | The fixed-point unit of rerank scores (1/64 logit) | — | serving (ranking) | 43_H4 | harvested |
| cross-encoder | Pointwise reranker over (query, text) pairs | monoBERT-style reranker | serving (ranking) | 43_H4 | harvested |
| unit (passage) | A block-bounded, sentence-aligned span (≈ 48–96 tokens) of D1 canonical text; the atom of excerpts and citations | `PassageUnits` (CT-238 (CT-H5-01)) | serving (highlights) | 44_H5 | harvested |
| window (passage) | A contiguous run of units packed for one consumer's model (profile `hl-256`, `g2-t0`, `rr-light`) | "passage" (B2, G2) ≡ a window under a named profile; "chunk" (vendor docs) ≡ a retrieval window; homonym of "window W (fusion)" (42_H3), see CF-134 | serving (highlights) | 44_H5 | harvested |
| relevance-sized highlights | `highlights: true`; length chosen from calibrated relevance, with a ceiling | — | serving (highlights) | 44_H5 | harvested |
| shared budget | One character (or token) budget across all results (`dynamic`, context packs) | — | serving (highlights) | 44_H5 | harvested |
| context pack | A token-budgeted, cite-id-addressed selection of evidence for an agentic consumer (CT-242 (CT-H5-05)) | — | serving (highlights) | 44_H5 | harvested |
| query-less lead highlights | Highlights scored against title ⊕ description when no query exists | — | serving (highlights) | 44_H5 | harvested |
| snippet policy | The deployment rule for publisher excerpt restrictions (`honour \| record_only`) | — | serving (highlights) | 44_H5 | harvested |
| synthesis engine | The one component that turns a ContextPack into an answer or schema object with citations, shared by Answer, Search `outputSchema`, deep-tier finals and Monitor compose | realises DI-008; CT-246 (CT-I1-1) | agentic (answer) | 46_I1 | harvested |
| statement (synthesis) | A sentence (or list item) of the output; the unit of citation and verification at C0 | homonym of "statement" (KE, F-stream); see CF-150 | agentic (answer) | 46_I1 | harvested |
| checkable / uncheckable | Whether a statement asserts something about the world (needs a citation) or is a transition, hedge or insufficiency note | — | agentic (answer) | 46_I1 | harvested |
| support / contradiction score | The calibrated NLI probability that the cited segments entail / contradict a statement | — | agentic (answer) | 46_I1 | harvested |
| re-attribution | Rewriting a statement's citation to an alternative pack segment that supports it | — | agentic (answer) | 46_I1 | harvested |
| sentence gating | Releasing streamed text only after its statement passes verification | — | agentic (answer) | 46_I1 | harvested |
| empty gate | Skipping the LLM when no pack segment clears the relevance floor | — | agentic (answer) | 46_I1 | harvested |
| answer status | `answered \| partial \| insufficient_evidence`, computed from verified coverage | — | agentic (answer) | 46_I1 | harvested |
| alias profile | The versioned mapping from an Answer model alias to retrieval depth, pack budget, model class, caps and deadline (CT-248 (CT-I1-3)) | Answer model aliases: `exa` ≡ `standard`; `exa-pro` ≡ `pro`; `exa-research` ≡ `research`; `exa-fast` ≡ `fast` | agentic (answer) | 46_I1 | harvested |
| spotlighting / datamarking | Transforming untrusted input to carry a continuous provenance signal to the model | — | agentic (security) | 46_I1 | harvested |
| EffortProfile | Versioned set of caps and model roles behind an effort level (CT-252 (CT-I2-1)) | — | agentic (research) | 47_I2 | harvested |
| plan-as-data | The research plan as a typed, versioned ledger record rather than model transcript state | — | agentic (research) | 47_I2 | harvested |
| finding (agent) | A typed, evidenced extraction `(subject, field, value, passages, verdict)` (CT-254 (CT-I2-3)) | not a research-note finding (F-n) | agentic (research) | 47_I2 | harvested |
| target table | Rows × cells compiled from `outputSchema` (or aspects for text-only runs) (CT-255 (CT-I2-4)) | — | agentic (research) | 47_I2 | harvested |
| assembly (agent output) | Building `output.structured` deterministically from cells | distinct from "assembly record" (08_A6) | agentic (research) | 47_I2 | harvested |
| finish reserve | Budget and time held back from admission to fund the finish phase (synthesis and grounding) | — | agentic (jobs / research) | 45_I4; 47_I2 | harvested |
| stop ladder | The ordered stop rules of 47_I2 DD3; the exhaustion **basis** ∈ coverage, exhausted, no_novelty | — | agentic (research) | 47_I2 | harvested |
| URL provenance | The origin class that licenses a live-fetch URL inside a run | — | agentic (research) | 47_I2 | harvested |
| verification round | Independent re-derivation branches for uncertain cells | — | agentic (research) | 47_I2 | harvested |
| row F1 / item F1 / discovery F1 | List-task metrics (47_I2 F3); row F1 is the headline | — | eval (agents) | 47_I2 | harvested |
| branch | A unit of parallel work inside one job, with its own context, returning typed findings | subagent (Exa); "subagents" ≈ branches inside one job (45_I4) | agentic (jobs / research) | 47_I2; 45_I4 | harvested |
| candidate key | The entity key of a thing under evaluation (effective KE entity id, or canonical URL + type) | "candidate reviewed" (Exa blog) = candidate evaluated | agentic (Websets) | 48_I3 | harvested |
| route (discovery) | One discovery generator (`ke_scan`, `entity_vector`, `web_hybrid`, `relation_hop`, `import_frame`) | — | agentic (Websets) | 48_I3 | harvested |
| compiled criterion | A natural-language criterion with an optional KE predicate fragment and its coverage | — | agentic (Websets) | 48_I3 | harvested |
| Stage 0 / 1 / 2 (verification) | Deterministic predicates; small-model screen; targeted evidence plus stronger model | — | agentic (Websets) | 48_I3 | harvested |
| abstention (verification) | A verdict below its calibrated threshold; after Stage 2 it is the wire value `unclear` | cf. "abstention (router)" (40_H1) | agentic (Websets) | 48_I3 | harvested |
| verdict ledger | Per-(candidate, criterion digest, evidence digest, policy) verdict records, reused within a Webset | — | agentic (Websets) | 48_I3 | harvested |
| import frame | The set of candidate keys resolved from an import, used for enrich, scope or exclude | — | agentic (Websets) | 48_I3 | harvested |
| item correction | A recorded change of Webset membership caused by an identity event (CT-265 (CT-I3-6)) | — | agentic (Websets) | 48_I3 | harvested |
| release-stamp columns | `first_visible_release`, `last_material_release` per document (CT-268 (CT-I3-9)) | — | agentic (Monitors) / serving | 48_I3 | harvested |
| story novelty | Whether a document adds information beyond what a monitor already delivered (judge check), distinct from document novelty (seen-set) | — | agentic (Monitors) | 48_I3 | harvested |
| item (Webset) | A verified member of a Webset | "match" (Exa pricing) | agentic (Websets) | 48_I3 | harvested |
| step (job) | One logical unit of job work with a stable key `(job_id, step_id)`; billed at most once | — | agentic (jobs) | 45_I4 | harvested |
| attempt (job) | One dispatch of a step; each has its own COGS reservation | homonym of "attempt" (C4 fetch: a network try); see CF-151 | agentic (jobs) | 45_I4 | harvested |
| uncertain attempt / hold | An attempt whose outcome is unknown; its reservation is held until evidence resolves it | — | agentic (jobs) | 45_I4 | harvested |
| orphan attempt | A result committed after its step was selected, or after a terminal or cancel event; stored and attributed, never billed | — | agentic (jobs) | 45_I4 | harvested |
| billable ledger / COGS ledger | What the customer owes / what we spend | — | agentic (jobs) / billing | 45_I4 | harvested |
| envelope (budget) | A job's budget, leased from J1's credit ledger | — | agentic (jobs) / billing | 45_I4 | harvested |
| log-ordered billing | Billability decided by commit order relative to the cancel or terminal event | INV-138 (INV-I4-a) | agentic (jobs) / billing | 45_I4 | harvested |
| controller (job) | A per-kind pure function from job state and ledgers to next actions | — | agentic (jobs) | 45_I4 | harvested |
| model class / equivalence set | A capability tier / the K1-gated deployments that may serve it interchangeably | — | agentic (LLM gateway) | 45_I4 | harvested |
| quota pool | A provider-side rate-limit scope (organisation, project or workspace × model class × region) mirrored by the broker | — | agentic (LLM gateway) | 45_I4 | harvested |
| ephemeral tick | An SSE event without an `id`, outside the replayable log | — | agentic (jobs) | 45_I4 | harvested |
| code slice | The demand-scoped, registry-anchored subset of the general corpus with code facets; not a separate index | — | serving (code) | 49_I5 | harvested |
| version interval | A closed or half-open range over per-ecosystem release order keys attributed to a document or section | — | serving (code) | 49_I5 | harvested |
| evidence rule (R1–R7) | The rule that produced a version attribution | — | serving (code) | 49_I5 | harvested |
| match state | MATCH \| NEAR \| MISMATCH \| UNKNOWN between a query version spec and a document interval | — | serving (code) | 49_I5 | harvested |
| example record | An annotation over H5 `code_lines` units plus lead-in units (CT-279 (CT-I5-02)) | — | serving (code) | 49_I5 | harvested |
| documentation fallback | Allocation of pack budget to prose API sections when examples fail the sufficiency test | — | serving (code) | 49_I5 | harvested |
| context harm | P(fail with pack ∣ pass without pack) on paired runs | — | eval (code) | 49_I5 | harvested |
| H-PKG / H-API / H-VER / H-DEP | Hallucination classes: nonexistent package / API or parameter / wrong version / deprecated usage | — | eval (code) | 49_I5 | harvested |
| `LR` lane | Freshness lane: release → docs retrievable | — | freshness (code) | 49_I5 | harvested |
| Exa Code | Exa's code-context surface: a recipe over Search with highlights; the deprecated `POST /context` is served as a façade (ADR-076 item 8) | `/context` = exa-code | serving (code) | 49_I5; 72_X12 | harvested; definition amended (ADR-076 item 8) [72_X12] · prior: Exa's code-context surface (now a recipe over Search with highlights) |
| GCRA | Generic cell rate algorithm: one theoretical arrival time (TAT) per cell; a policy equivalent to a token bucket | generic cell rate algorithm; token bucket (equivalent) | platform (gateway) | 50_J1 | harvested |
| rate-limit cell | One rate-limit state `(region, scope, id, class)` | cell (50_J1); distinct from crawl cell (18_C4) | platform (gateway) | 50_J1 | harvested |
| spend lease | A pre-authorised slice of a billing account's balance held by a gateway node; bounds overshoot (INV-146 (INV-J1-a)) | credit lease | platform (billing) | 50_J1 | harvested |
| billing account | The entity whose credits fund one or more teams | billing team (Exa) | platform (billing) | 50_J1 | harvested |
| service key | An admin-scoped credential for the Team Management API, distinct from an API key | — | platform (admin) | 50_J1; 51_J2 | harvested |
| usage statement line | A per-account hourly aggregate sent across the billing boundary (CT-288 (CT-J1-2)) | — | platform (billing) | 50_J1 | harvested |
| TenantContext | The immutable principal bound at ingress (CT-290 (CT-J2-01)) | overlaps CT-287 `AdmissionContext` (J1); both fixed by ADR-041 | platform (tenancy) | 51_J2 | adopted (ADR-041) [59_X2] · prior: harvested |
| data class | `standard \| zdr \| hipaa_like`: the retention and feature profile carried on the TenantContext | — | platform (tenancy) | 51_J2 | harvested |
| content class | A per-field tag `content \| identifier \| metadata \| units` in the OpenAPI source | — | platform (data handling) | 51_J2 | harvested |
| sink registry | The registry of sinks with their region, retention and accepted content classes (CT-292 (CT-J2-03)) | — | platform (data handling) | 51_J2 | harvested |
| directory epoch | The monotone version of the replicated key directory | — | platform (auth) | 51_J2 | harvested |
| region bundle | The OpenAPI subset served in a region | — | platform (developer surfaces) | 51_J2 | withdrawn (Q-43(c); ADR-074) [66_X7] · prior: harvested |
| ID-JAG | Identity Assertion JWT Authorization Grant (MCP Enterprise-Managed Authorization) | Okta XAA (Exa EMA) | platform (auth) | 51_J2 | harvested |
| CIMD | Client ID Metadata Document | — | platform (auth) | 51_J2 | harvested |
| key quarantine | The `exposed` key state before automatic revocation | quarantine (key); distinct from query-of-death quarantine (41_H2); `exposed` (the state name; ADR-040, ADR-066) | platform (abuse) | 51_J2 | harvested |
| crypto-shredding | Deletion by destroying a data key | — | platform (data handling) / removal | 51_J2 | harvested |
| tf′ / len′ | Folded (simple BM25F) term frequency and length: weighted sums over streams, computed at index time | BM25F folding | indexing (lexical) | 35_G1 | harvested |
| Pareto (tf′, norm) set | The non-dominated (frequency, length-code) pairs of a block, page or list; the stats-independent source of upper bounds | Lucene "competitive impacts" | indexing (lexical) | 35_G1 | harvested |
| rank-safe | Pruned top-k equals exhaustive top-k | — | indexing (lexical) | 35_G1 | harvested |
| essential / non-essential terms | MaxScore's partition of query terms by cumulative upper bound against the threshold θ | — | indexing (lexical) | 35_G1 | harvested |
| page summary | Per 4 KiB T2 posting page, the RAM-resident first/last ordinal and Pareto set | — | indexing (lexical) | 35_G1 | harvested |
| impact prefix | Per long T2 posting list, the top-M postings by partial impact plus a residual bound; certified pass 1 | champion list (literature, approx.) | indexing (lexical) | 35_G1 | harvested |
| lexical gate | The reference-based rule deciding whether a refreshed version's lexical view is CARRIED or re-inserted | cf. gate / carry-forward (25_E2) | indexing (lexical) | 35_G1 | harvested |
| `text` / `nav` families | The BM25F-folded main posting list; the title/URL/host list (T0) | — | indexing (lexical) | 35_G1 | harvested |
| BMM / BMW / SaaT / DAAT | Block-max MaxScore / block-max WAND / score-at-a-time / document-at-a-time query evaluation | block-max MaxScore = BMM | indexing (lexical) | 35_G1 | harvested |
| embedding space | The immutable identity (weights, tokenizer, pooling, normalisation, template, truncation, dims, dtype) within which query and document vectors are comparable | `EmbeddingSpace` (CT descriptor) | indexing (embeddings) | 36_G2 | harvested |
| QuantizerProfile | The calibrated parameters (k dims, code kind, thresholds, int8 scale/zero) that derive codes and rescoring vectors from fp16 | — | indexing (embeddings) | 36_G2 | harvested |
| retention ratio ρ | recall@k in the deployed representation (code + rescore) ÷ recall@k at fp16, per slice | distinct from R_idx / R_full (37_G3) | indexing (embeddings) / eval | 36_G2 | harvested |
| equivalence certificate | The probe-set proof that a runtime reproduces a space's reference vectors | `EquivalenceCertificate` | model serving / embeddings | 36_G2 | harvested |
| re-derive vs re-embed | A CPU recomputation of codes from stored fp16, vs a GPU re-encoding of documents into a new space | — | indexing (embeddings) | 36_G2 | harvested |
| asymmetric scoring | A float query scored against binary or int8 document codes | — | indexing (vector) | 36_G2 | harvested |
| MaxP aggregation | Doc score = max over its doc and passage vector scores | MaxP (literature) | indexing (vector) | 36_G2 | harvested |
| codebook (IVF coarse quantizer) | The per-tier set of list centroids (plus their search graph) shared by every shard and segment of a tier's vector view in a release; versioned by generation | coarse quantizer; `codebook_id` | indexing (vector) | 37_G3 | harvested |
| prefix block / tail block | The split storage of each 1024-bit code: stage A scans only the first p bits (default 256); stage B reads the remaining bits for survivors | — | indexing (vector) | 37_G3 | harvested |
| stage A / B / C | Prefix scan → full-code asymmetric score → int8 rescore, inside one shard | — | indexing (vector) | 37_G3 | harvested |
| CoarseProbe | The once-per-tier, per-execution search over centroids that yields the probe list | — | indexing (vector) / serving | 37_G3 | harvested |
| EXACT / FILTERED-IVF | The two filtered dense strategies, chosen per segment from an exact filter cardinality | — | indexing (vector) | 37_G3 | harvested |
| ordinal-first scan | Reading a list block's ordinals and testing the filter bitmap before touching code bytes | — | indexing (vector) | 37_G3 | harvested |
| R_idx@k / R_full@k | ANN recall against exact search over the same int8 representation / against fp16; distinct from G2's ρ | index recall | eval / indexing (vector) | 37_G3 | harvested |
| self-recall canary | Overlap of production results with a high-effort re-run on sampled non-ZDR traffic | — | eval / indexing (vector) | 37_G3 | harvested |
| codebook closure | The rule that all segments and the probe of a tier view share one `codebook_id` | — | indexing (vector) | 37_G3 | harvested |
| IndexProfile | The versioned per-tier vector parameter set (codebook, quantizer profile, p, nprobe, pruning, M_A, k′, E_max, B_f, escalation, k_s rule, layout, kernel version) | `index_profile_id` | indexing (vector) | 37_G3 | harvested |
| sort key (URL sort key) | `rev_host ++ 0x01 ++ path ++ 0x00 ++ doc_key`; defines segment ordinal order | — | indexing (filters) | 38_G4 | harvested |
| domain interval | The contiguous ordinal range a domain entry denotes under the sort key | — | indexing (filters) | 38_G4 | harvested |
| count table | Per-segment sparse prefix sums over (language × public category × moderation × day) giving exact conjunction counts | — | indexing (filters) | 38_G4 | harvested |
| dead-count table / dead-rank index | Per deletion-bitmap version, the count table of deleted ordinals and cumulative per-chunk deleted counts | `DeadCounts` | indexing (filters) | 38_G4 | harvested |
| inline filter tag | 4 bytes beside each vector list entry carrying day, language class and flag bits | — | indexing (filters / vector) | 38_G4 | harvested |
| S_scan, E_cap | The exact-count scan bound (10⁷ ordinals) and the materialisation cap per tier | — | indexing (filters) | 38_G4 | harvested |
| tail bound | The smallest count in the heavy-host table: an exact upper bound for any absent host | — | indexing (filters) / routing | 38_G4 | harvested |
| three-valued range index | Range slices over `lo` and `hi` plus presence, yielding yes / no / unknown | — | knowledge (indexes) | 38_G4 | harvested |
| period-sliced range index | A three-valued range index per series predicate per recent period | — | knowledge (indexes) | 38_G4 | harvested |
| Hilbert-range partition | A geo projection partition owning a contiguous range of cell ids, balanced by point count | — | knowledge (geo) | 38_G4 | harvested |
| re-insert rule | A document version enters a new segment only if one of its segment-resident view keys changed; otherwise only overlays change | — | indexing (build) | 39_G5 | harvested |
| versioned sparse overlay | A per-shard mutable per-document column (deletions, doc→obs, scalars) stored as an immutable base plus per-release sparse deltas, read at release r as base ⊕ deltas ≤ r | `VersionedOverlay` | indexing (build) / serving | 39_G5 | harvested |
| data release / structural release | A release that adds data under unchanged definitions, vs one that changes a builder, analyser, codebook, encoder, shard map, stats generation or selection policy (and carries gate evidence) | — | indexing (publication) | 39_G5 | harvested |
| serving directory / in-sync set / `R_bind` | The per-region record of replica states; the in-sync set holds replicas current within T_lag; `R_bind` is the newest release activated on ≥ h_min in-sync replicas of a shard group | in-sync shard copies (Elastic) | serving / publication | 39_G5 | harvested |
| pin pool | The regional cold-path service that serves pinned releases older than the hot window from the segment store | pin replay service | serving / publication | 39_G5 | harvested |
| segment store | The per-region object-storage home of all live and retained segments; the durable truth for segments | — | indexing (storage) | 39_G5 | harvested |
| purge substitute | A retained segment rewritten without purged documents under the same logical `segment_id`, with a recorded receipt | — | indexing / removal | 39_G5 | harvested |
| staged before referenced | A compaction output enters a manifest only after every serving region has it | — | indexing (publication) | 39_G5 | harvested |
| tier-routing summary / T2-only presence filter | Per-tier term statistics and a Bloom filter of terms present only in T2, used for lite routing | — | indexing / routing | 39_G5 | harvested |
| authority (robots) | `(scheme, host, port)`, the unit a robots.txt governs | — | acquisition (politeness) | 17_C3 | harvested |
| robots chain | The ordered list of product tokens an identity evaluates; the first token named in the file decides (never a union) | product token = robots user-agent token | acquisition (politeness) | 17_C3 | harvested |
| verdict mode | `background`, `subresource`, `named`, `subpage` or `admission`: the context that selects a robots chain | — | acquisition (politeness) | 17_C3 | harvested |
| HostPolicy | C3's versioned per-host record (`policy_epoch`) of robots state, capacity, health and groups | host capacity record (16_C2, 18_C4, 19_C5, 20_C6 assumed shape); "crawl capacity limit" (Google) ≈ its `cap_rate` | acquisition (politeness) | 17_C3 | harvested |
| user reserve token | Host-bucket capacity that background work may not consume, so a user fetch is admitted at once | — | acquisition (politeness) | 17_C3 | harvested |
| demand-bound | A host whose scheduled demand exceeds its current crawler rate; the only condition under which AIMD increases | — | acquisition (politeness) | 17_C3 | harvested |
| gateway reflex | The immediate pause (Retry-After) and halving the gateway applies on 429/503 before C3 reconciles | — | acquisition (politeness, egress) | 17_C3 | harvested |
| group budget | A leased budget shared by hosts on one shared-hosting address or one platform operator | IP-level budget (OQ-079) | acquisition (politeness) | 17_C3 | harvested |
| render view | One render's admission against a host, carrying a bounded number of first-party subresource requests | — | acquisition (rendering, politeness) | 17_C3 | harvested |
| usage preference | A machine-readable statement about use (`train-ai`, `ai-use`, `search`), distinct from access (Allow/Disallow) | `Content-Usage` (IETF aipref); `Content-Signal` (CDN) | acquisition / policy | 17_C3 | harvested |
| gate class (D, N, P, M, A, X, K) | The evidence tier an artifact kind requires before activation (52_K1 D2) | — | evaluation | 52_K1 | harvested |
| eval frame | A frozen, retained evaluation corpus or release binding R, K, M and region; modes open-index, closed-corpus, as-of | frame (cf. the sampling-frame sense of 34_F6) | evaluation | 52_K1 | harvested |
| diff-first evaluation | Replay both versions on one frame and judge only the changed (query, content) pairs | paired diff (34_F6) | evaluation | 52_K1 | harvested |
| judgment vs label | A judgment is an LLM verdict (used for strata and predictions); a label is a human verdict in the label store | — | evaluation | 52_K1 | harvested |
| Δ-rectifier / Δ-agreement | The human-labelled correction of a judge's paired difference, and the judge's sign agreement with human Δ over past releases | PPI rectifier (literature) | evaluation | 52_K1 | harvested |
| circularity-sensitive release | A release that introduces or changes an LLM in ranking, selection or verification | — | evaluation | 52_K1 | harvested |
| census check | An exhaustive count over the whole slice, used for zero-tolerance properties | — | evaluation | 52_K1 | harvested |
| dev / gate / sealed partitions | Query partitions for tuning, gating and overfitting detection | fit / eval partition (34_F6) | evaluation | 52_K1 | harvested |
| comparison adapter | A retrieval adapter in the reference agent loop that calls another provider's API | — | evaluation (agentic) | 52_K1 | harvested |
| dossier (URL) | The URL explanation (CT-355); its output is the first blocking stage | "why did URL X disappear?" | observability | 53_K2 | harvested |
| membership change log | The per-release record of why a `doc_key` entered or left (CT-356) | — | observability / index | 53_K2 | harvested |
| corpus age | `now − t_fetch` of the served copy, as distinct from lane latency | staleness (vs freshness) | observability | 53_K2 | harvested |
| FROZEN (region state) | Serving the last release while the home region is unreachable | — | reliability | 53_K2 | harvested |
| efficiency lease / correctness lease | A lease whose overlap is merely wasteful vs one whose overlap is unsafe (53_K2 F2) | — | reliability (coordination) | 53_K2 | harvested |
| witness voter | A third-site voter that lets two regions form a majority | witness (consensus); qualified homonym of "witness" (ADR-073 §6(c); CF-232) | reliability (coordination) | 53_K2 | adopted (ADR-048, ADR-073 §6(c)) [59_X2] · prior: harvested |
| authoritative-state class (A / A-audit / B / C) | The classes of authoritative state that set RPO, RTO and restore order (53_K2 D7) | — | reliability | 53_K2 | harvested |
| burn rate | The rate of error-budget consumption relative to the SLO (53_K2 F8) | — | observability | 53_K2 | harvested |
| RM0 | The removal-intake lane, receipt → decision (`t_received` → `t_rm_accept`) | — | removal / legal | 54_K3 | harvested |
| region-originated add | A suppression inserted by a non-home region while the home writer is unavailable; add-only | — | removal | 54_K3 | harvested |
| basis policy table | A versioned map from removal basis to reach, clocks, holds, region default and lift rule (CT-363) | — | removal / legal | 54_K3 | harvested |
| legal hold | A scoped, dated, audited delay of purge (never of suppression) | — | removal / legal | 54_K3 | harvested |
| preservation store | The sealed, region-local store for statutory preservation (CSAM class only) | — | trust & safety | 54_K3 | harvested |
| K3 checked registers | K3's four checked registers: egress, untrusted-input isolation, secret custody and artefact attestation (CT-365…368) | egress register; isolation register; custody register; attestation policy | security | 54_K3 | harvested |
| `acquisition_basis` | An observation field: `own_crawl`, `user_fetch`, `vendor:<contract>` or `bootstrap:<terms_id>` | — | acquisition / legal | 54_K3 | harvested |
| `exposed` (key state) | A verified key leak: spend clamped at once, key revoked at 1 h | — | platform / security | 54_K3 | harvested |
| isolation tiers VM / PROC / DATAFLOW | The isolation tiers for untrusted input | — | security | 54_K3 | harvested |
| price book | K4's versioned internal cost rates (not customer prices) | — | cost | 55_K4 | harvested |
| rate card | J1's customer prices | price list; tariff | cost / billing | 55_K4 | harvested |
| commitment portfolio | Per-fleet shares of on-demand, 1-year, 3-year, spot and block capacity | — | cost | 55_K4 | harvested |
| effective multiplier | Effective rate ÷ on-demand list rate | — | cost | 55_K4 | harvested |
| LLM price class S / M / F / SH | Provider-neutral LLM price classes: small, mid and frontier external; self-hosted | — | cost / LLM gateway | 55_K4 | harvested |
| serving-variable layer / corpus layer / access unit | K4 D4 allocation terms; an access unit is one retrieval execution or one Contents page | — | cost | 55_K4 | harvested |
| ρ_mean / ρ_cap | The COGS-to-list-price ratios at p50 / p99 (55_K4 D5) | ρ (COGS ratio, 47_I2) | cost | 55_K4 | harvested |
| Λ_render | The render shadow price, in $ per browser-second | — | cost / rendering | 55_K4 | harvested |
| contribution margin | Price minus LLM and serving-variable cost (before corpus) | — | cost | 55_K4 | harvested |
| virtual clock | A simulated time source and event list that makes simulation tests deterministic | — | testing | 61_X4 (DST) | harvested |
| switch condition | A measurable threshold, stated in a note, at which a decision should be revisited | switch-when | design | 57_L4 *(omitted)* | harvested |
| allocation vs percentile | A p50 critical-path budget, which does not add as a percentile | — | serving / latency | 57_L4 *(omitted)* | harvested |
| walkthrough hop | One producer → consumer crossing with a named contract | — | end to end | 58_X1 | harvested |
| unowned edge | A contract or data flow that a producer and a consumer both assume, with no transport or owner in any note (58_X1 §2 F3) | — | end to end / contracts | 58_X1 | harvested |
| derived copy (removal sense) | An artifact that renders, quotes, summarises or embeds another document's content; its removal is governed by its `support_sources` (58_X1 §2 F2; REQ-X1-04) | — | removal | 58_X1 | harvested |
| decision cluster | A set of X1 items that X2 should rule as one ADR (58_X1 §3.5) | — | meta (convergence) | 58_X1 | harvested |
| `doc_key` (two readings) | Pending X2: (i) one key per served canonical (14_B3 D1) or (ii) one immutable key per member document, the serving representative being `cluster.canonical_doc_key` (23_D3, 24_E1, 25_E2); both recorded until X2 rules | — | identity | 58_X1 (CF-210, with CF-051) | retired: X2 adopts reading (ii) (ADR-008); see the `doc_key` row [59_X2] · prior: proposed (X2 to rule) |
| primary representation | The policy-designated render mode whose newest admissible observation is the content head | — | acquisition / storage | X2 term (59_X2; App. D owner ADR-001) | proposed (X2; G2 ratifies) |
| `url_provenance` | Why a URL is being fetched: `customer_named`, `request_result` or `job_selected`; selects the robots mode | — | acquisition / policy | X2 term (59_X2; App. D owner ADR-003) | proposed (X2; G2 ratifies) |
| `miss_reason` | The counted enum recorded when a URL misses its T_max | — | acquisition / scheduling | X2 term (59_X2; App. D owner ADR-006) | proposed (X2; G2 ratifies) |
| `payload_ingest_per_day` | Static payload bytes ingested per day, distinct from `history_growth_per_day` | — | acquisition / capacity | X2 term (59_X2; App. D owner ADR-007) | proposed (X2; G2 ratifies) |
| refused-head live fetch | A live fetch whose observation is stored but refused as the shared content head by the write-back predicate | — | acquisition / serving | X2 term (59_X2; App. D owner ADR-002) | proposed (X2; G2 ratifies) |
| `doc_key` | One immutable key per member document; the serving representative is `cluster.canonical_doc_key` (reading (ii); closes the "two readings" row) | — | identity | X2 term (59_X2; App. D owner ADR-008) | proposed (X2; G2 ratifies) |
| `canonical_doc_key` | The `doc_key` of a duplicate cluster's serving representative | — | identity | X2 term (59_X2; App. D owner ADR-008) | proposed (X2; G2 ratifies) |
| `cluster_id@gen` | A duplicate-cluster id qualified by its generation: derived and unstable across generations | — | identity / dedup | X2 term (59_X2; App. D owner ADR-008) | proposed (X2; G2 ratifies) |
| `extraction_outcome` | D1's per-definition extraction outcome enum, stored in the IR and mapped onto binding states at registration | — | document processing | X2 term (59_X2; App. D owner ADR-011) | proposed (X2; G2 ratifies) |
| binding state | Per (row, column) derivation state in E2's set only: `NOT_REQUIRED`, `MATERIALISED`, `VALID_NULL`, `CARRIED`, `FAILED_RETRYABLE`, `FAILED_TERMINAL` | — | dataflow | X2 term (59_X2; App. D owner ADR-011) | proposed (X2; G2 ratifies) |
| T2-served stratum | The slice of traffic served from T2, on which K1's per-slice release gates guard the T2 recall floor | — | indexing / evaluation | X2 term (59_X2; App. D owner ADR-014) | proposed (X2; G2 ratifies) |
| `selection_refine` | The generation+1 refinement of streaming `selection`, which gates `doc_vec` | — | dataflow | X2 term (59_X2; App. D owner ADR-010) | proposed (X2; G2 ratifies) |
| `bud_l1_select`, `bud_l1_activate` | L1 latency budget components for selection (10 s) and activation (30 s) | `bud_l1_reserve` (60 s) | dataflow / freshness | X2 term (59_X2; App. D owner ADR-010) | proposed (X2; G2 ratifies) |
| `t0_update_vector_cap_s` | The cap on T0 vector-update latency (1,800 s; DI-446) | — | indexing | X2 term (59_X2; App. D owner ADR-010) | proposed (X2; G2 ratifies) |
| credential generation | The generation counter of an API credential; a credential state change bumps it so leases and caches can revalidate | — | platform (auth) | X2 term (59_X2; App. D owner ADR-040, ADR-066) | proposed (X2; G2 ratifies) |
| deny channel | The fast channel that carries key revocation and `exposed` clamps to every region (≤ 10 s p99) | — | platform (auth) | X2 term (59_X2; App. D owner ADR-040) | proposed (X2; G2 ratifies) |
| epoch channel | The monotone-epoch push/pull channel for all other credential changes (create, rotation, quotas; ≤ 60 s p99) | — | platform (auth) | X2 term (59_X2; App. D owner ADR-040) | proposed (X2; G2 ratifies) |
| `AdmissionContext` | CT-287, J1's admission record handed to H2, I4 and C6; reconciled with `TenantContext` | — | platform (tenancy) | X2 term (59_X2; App. D owner ADR-041) | proposed (X2; G2 ratifies) |
| `HOME_OUTAGE` | A region's mode when its lease broker cannot reach the home ledger for longer than one lease validity plus one grace lease | — | platform (billing) | X2 term (59_X2; App. D owner ADR-043) | proposed (X2; G2 ratifies) |
| membership epoch | The epoch an `override` Websets search switches atomically after re-evaluation | — | agentic (Websets) | X2 term (59_X2; App. D owner ADR-044) | proposed (X2; G2 ratifies) |
| orphan verdict | A completed verification whose job was cancelled; promoted as an unbilled, reusable verdict, never an item | — | agentic (Websets) | X2 term (59_X2; App. D owner ADR-044) | proposed (X2; G2 ratifies) |
| `basis` (verdict) | The single four-valued verdict basis of the shared collection engine, with a lossless projection to `yes` / `no` / `unclear` | — | agentic | X2 term (59_X2; App. D owner ADR-046) | proposed (X2; G2 ratifies) |
| `render_deny_epoch` | The deny epoch an entity-page render was checked against | — | removal / knowledge | X2 term (59_X2; App. D owner ADR-026, ADR-049) | proposed (X2; G2 ratifies) |
| recent-adds window | The window of recent suppression adds that a render older than it must be probed against | — | removal | X2 term (59_X2; App. D owner ADR-049) | proposed (X2; G2 ratifies) |
| usage gate | The normative check that keeps usage-reserved content out of generative inputs, applied upstream of packing | — | removal / serving | X2 term (59_X2; App. D owner ADR-050, ADR-073 §3) | proposed (X2; G2 ratifies) |
| erratum (vs change) | A correction signal handled by the erratum rule in truth discovery, distinct from an ordinary content change | — | knowledge / removal | X2 term (59_X2; App. D owner ADR-051) | proposed (X2; G2 ratifies) |
| `suppressed(recheck)` | Suppression sub-state for bases an observation can lift (`noindex`, `usage_pref`), with a scheduled hygiene recheck | — | removal / acquisition | X2 term (59_X2; App. D owner ADR-050) | proposed (X2; G2 ratifies) |
| `suppressed(do_not_fetch)` | Suppression sub-state for bases no observation can lift; the URL is not fetched | — | removal / acquisition | X2 term (59_X2; App. D owner ADR-050) | proposed (X2; G2 ratifies) |
| `lifted` | URL state after a suppression lift, leading to `admitted` and a `suppression_lift` recrawl (INV-192) | — | removal / acquisition | X2 term (59_X2; App. D owner ADR-050) | proposed (X2; G2 ratifies) |
| removal quorum heartbeat | The leader's periodic heartbeat (every 10 s); the newest applied one is the freshness proof for `D_max` | — | removal / reliability | X2 term (59_X2; App. D owner ADR-048) | proposed (X2; G2 ratifies) |
| KE statement item | A band-0 result and pack item backed by an F1 statement | — | serving / knowledge | X2 term (59_X2; App. D owner ADR-027) | proposed (X2; G2 ratifies) |
| `represents` / `primary_subject` / `mentions` | The entity-link roles between a document and an entity | — | knowledge (linking) | X2 term (59_X2; App. D owner ADR-027) | proposed (X2; G2 ratifies) |
| render backfill path | The entity-page renderer's paced re-render path (FC-2); bounded by `B_max` | backfill lane (frozen-note form); homonym of "lane" (CF-231) | knowledge (rendering) | X2 term (59_X2; App. D owner ADR-026, ADR-073 §6(b)) | proposed (X2; G2 ratifies) |
| warm tier (KE) | NVMe-resident entity partitions in the KE version space | — | knowledge (serving) | X2 term (59_X2; App. D owner ADR-030) | proposed (X2; G2 ratifies) |
| delivery witness | FC-1 record that a feed item was delivered | homonym of "witness" (CF-232) | dataflow / knowledge | X2 term (59_X2; App. D owner ADR-031, ADR-073 §6(c)) | proposed (X2; G2 ratifies) |
| re-observation witness | FC-1 record that a source was observed again | homonym of "witness" (CF-232) | dataflow / knowledge | X2 term (59_X2; App. D owner ADR-031, ADR-073 §6(c)) | proposed (X2; G2 ratifies) |
| `K_ref` | The KE reference cut: `now`, or `K_repl` in FROZEN mode | — | knowledge (serving) | X2 term (59_X2; App. D owner ADR-028) | proposed (X2; G2 ratifies) |
| `EntityPageRender`, `RenderProgress`, `RenderInputs` | The entity-page render record (CT-378), its progress feed, and its recorded inputs digest | — | knowledge (rendering) | X2 term (59_X2; App. D owner ADR-026) | proposed (X2; G2 ratifies) |
| source-level witness | A re-observation counted as evidence that a source still presents a fact | homonym of "witness" (CF-232) | knowledge (truth) | X2 term (59_X2; App. D owner ADR-023) | proposed (X2; G2 ratifies) |
| claim emission | A claim row emitted by extraction or mapping, before dedup | — | knowledge | X2 term (59_X2; App. D owner ADR-021) | proposed (X2; G2 ratifies) |
| structural copy group | A CT-193 group of structurally copied sources counted as one for corroboration breadth | — | knowledge (truth) | X2 term (59_X2; App. D owner ADR-023) | proposed (X2; G2 ratifies) |
| `web_public`, `internal_only`, `filter_use` | Licence classes and the filter-use flag added to the claim licence contract (CT-178) | — | knowledge (licensing) | X2 term (59_X2; App. D owner ADR-021) | proposed (X2; G2 ratifies) |
| `regret_lower_bound` | The renamed CT-203 field (ke-internal) | — | knowledge | X2 term (59_X2; App. D owner ADR-024) | proposed (X2; G2 ratifies) |
| id registry | The never-delete registry of minted entity ids; tombstones block reuse | — | knowledge (identity) | X2 term (59_X2; App. D owner ADR-022) | proposed (X2; G2 ratifies) |
| `ke_self_host` | C1 intake drop reason for URLs on the entity-page host set; counted (INV-26) | — | acquisition / knowledge | X2 term (59_X2; App. D owner ADR-073 §1) | proposed (X2; G2 ratifies) |
| `resolve` (stage) | The E3 resource stage for entity-resolution pair verification through CT-016 `score` | — | model plane | X2 term (59_X2; App. D owner ADR-073 §2) | proposed (X2; G2 ratifies) |
| dual-view release | A release in one lineage that carries views for two model sets during a transition | — | model plane / indexing | X2 term (59_X2; App. D owner ADR-016, ADR-017) | proposed (X2; G2 ratifies) |
| bindable model set | A model set whose views are on ≥ h_min in-sync replicas, so a request may be bound to it | — | model plane / serving | X2 term (59_X2; App. D owner ADR-016, ADR-034) | proposed (X2; G2 ratifies) |
| Rule T | The T0/T2 transition rule: a swap without dual residency adds surge groups s(r) = max(0, 2·h_min(r) − N(r)) | — | model plane / indexing | X2 term (59_X2; App. D owner ADR-016) | proposed (X2; G2 ratifies) |
| surge group | An extra replica group added for a model-set swap to keep both sets bindable | — | model plane / capacity | X2 term (59_X2; App. D owner ADR-016) | proposed (X2; G2 ratifies) |
| `W_both` | The window in which tenants served by both regions may see both model sets, disclosed by the token | — | model plane / serving | X2 term (59_X2; App. D owner ADR-016) | proposed (X2; G2 ratifies); 66_X7: definition re-based ("unpinned" dropped; Q-43(c)) [66_X7] |
| `archive_until` | Archive horizon of a model: max(contract + 7 d, latest retention-root expiry naming it), capped at 180 d | — | model plane | X2 term (59_X2; App. D owner ADR-017) | proposed (X2; G2 ratifies) |
| live-cut frame | A dual-view eval frame on a live cut used by paired A-vs-B gates | — | evaluation | X2 term (59_X2; App. D owner ADR-017) | proposed (X2; G2 ratifies) |
| `fresh_window` | An optional time-prior filter-variant heap; additive | — | serving | X2 term (59_X2; App. D owner ADR-032) | proposed (X2; G2 ratifies) |
| fresh-lane segments | The L0 segments of release R in every base view | — | serving / indexing | X2 term (59_X2; App. D owner ADR-032) | proposed (X2; G2 ratifies) |
| degraded binding | Binding below h_min at h = n_healthy with no hedge target, disclosed in the span and token | `h_target`; bindable replica | serving | X2 term (59_X2; App. D owner ADR-034) | proposed (X2; G2 ratifies) |
| `t_seen` | max(`t_fetch`, `t_verified`) from the bound release; used by Search's `maxAgeHours` test | — | serving / freshness | X2 term (59_X2; App. D owner ADR-037) | proposed (X2; G2 ratifies) |
| excerpt SLO | The highlights-fallback SLO measured per region per hour, separate from result-set partiality | — | serving / reliability | X2 term (59_X2; App. D owner ADR-037) | proposed (X2; G2 ratifies) |
| booked / used / provisioned GPU-hours | Three distinct GPU-hour populations; name which before quoting a number | `gpu_h_booked`, `gpu_h_used`, `gpu_h_provisioned` | cost / capacity | X2 term (59_X2; App. D owner ADR-055) | proposed (X2; G2 ratifies) |
| Compute unit (CU) | The billed compute unit | ACU | cost | X2 term (59_X2; App. D owner ADR-055) | proposed (X2; G2 ratifies) |
| adapter trait | The only code path to a bought component; it has a fake and a conformance suite | — | platform / stack | 60_X3 | harvested |
| conformance suite | Backend-agnostic tests derived from the owning contract, run on every backend | — | platform / stack | 60_X3 | harvested |
| fake (backend) | An in-memory or embedded implementation of an adapter trait, used in unit tests and v0 | — | platform / stack | 60_X3 | harvested |
| oracle mode | An engine's exhaustive or exact execution path, used as ground truth for its optimised paths | — | platform / stack | 60_X3 | harvested |
| stack register | The per-component technology register: decision, product, version pin, licence, maintenance, adapter, entry stage, runner-up, switch metric (CT-380) | CT-X3-1 | platform / stack | 60_X3 | harvested |
| licence gate / maintenance gate | The CI checks that admit a dependency only under the licence and maintenance policy (60_X3 D2) | — | platform / stack | 60_X3 | harvested |
| technology entry stage | The X4 ladder stage where a product first runs | `entry_stage` | platform / stack | 60_X3 | harvested |
| build ladder / stage (S0…S9) | The DAG of build stages: S0–S3 = C0, S4 = C1, S5 = read region, S6 = C2, S7 = C3, S8 = scale-out in one region, S9 = design-point topology | plane-note stage aliases (61_X4 §5.4; CF-233) | build / testing | 61_X4 | harvested |
| work package (WP) | A suggested ticket group inside a stage (`S0-A`…); not a ticket id | — | build / testing | 61_X4 | harvested |
| milestone gate (MG-*) | A stage-exit gate with pre-registered thresholds; becomes a build `GATE-G<k>` marker | `GATE-G<k>` | build / testing | 61_X4 | harvested |
| human prerequisite (HP-*) | Operator work the build chain depends on; becomes `HUMAN-H<k>` | `HUMAN-H<k>` | build / testing | 61_X4 | harvested |
| production-hardening hook | A design-point contract plus a configured-off path plus a nightly N ≥ 2 simulation scenario (61_X4 D3) | hook | build / testing | 61_X4 | harvested |
| two of everything in simulation | The hook-proof practice: every scale or region path runs with N ≥ 2 in simulation | — | build / testing | 61_X4 | harvested |
| deterministic simulation test (DST) | Real code in one process with a seeded scheduler, virtual clock and fault menu; classed as a small test | DST | build / testing | 61_X4 | harvested |
| sans-I/O core | Core logic that receives time, randomness, scheduling and I/O through injected interfaces | — | build / testing | 61_X4 | harvested |
| fixture web (GC-0) | Synthetic, hermetic sites served by a fixture server | GC-0 | build / testing | 61_X4 | harvested |
| bootstrap corpus (GC-2) | A manifest-addressed open-crawl sample, `acquisition_basis = bootstrap:<terms_id>` | GC-2 | build / testing | 61_X4 | harvested |
| golden corpus (GC-0…GC-7) | A manifest-defined evaluation or test corpus | — | build / testing | 61_X4 | harvested |
| tripwire slice | A public human-qrel slice that blocks regressions only and never justifies an activation | — | build / testing | 61_X4 | harvested |
| quality ratchet | Every stage gate replays all earlier frames and walks | stage ratchet (INV-X4-e) | build / testing | 61_X4 | harvested |
| unversioned behaviour change | An output difference on a frozen frame without a version bump of its producer | — | build / testing | 61_X4 | harvested |
| merge dark | A versioned change merged but not activated | — | build / testing | 61_X4 | harvested |
| cache audit | Recomputing a sample of cached artifacts to detect key collisions | — | build / testing | 61_X4 | harvested |
| cassette | A recorded LLM gateway call keyed on its CT-270 digest | `LlmCassette` | build / testing | 61_X4 | harvested |
| environment profile | One of `sim \| dev \| ref \| ref2 \| scale` | `EnvProfile` | build / testing | 61_X4 | harvested |
| MG-LIVE | The gate that enables the live polite crawl | — | build / testing | 61_X4 | harvested |
| minimal live mode | The fallback if the live crawl is declined | — | build / testing | 61_X4 | harvested |
| worksheet v2 | CT-064's second regeneration (ADR-054), pinned to price book v1 | — | meta (capacity) | 62_X5 | harvested |
| X5-CR1 | The extraction-base combination rule reconciling ADR-009 and ADR-025 on `ke_docs_per_day` | — | meta (capacity) / knowledge | 62_X5 | harvested |
| provisioned basis | GPUs priced at their provisioned count, not at mean GPU-hours | — | cost / model plane | 62_X5 | harvested |
| egress-gateway nodes | The page + user + subresource egress gateway fleet | egress gateway (18_C4) | acquisition | 62_X5 | harvested |
| display group | A worksheet assumption group no formula reads (`slo`, `anchor`, `param`, `meta`, `list_price`) | — | meta (capacity) | 62_X5 | harvested |
| `screen_small_params` | Worksheet parameter count of the small screening model | `sh_params` (55_K4) | cost / model plane | 62_X5 | harvested |
| segment-boundary path prefix | A path entry `/p` matches `/p` and `/p/…`, never `/pq` | path prefix (byte-prefix reading superseded, ADR-013 §8) | indexing / filters | *(omitted)* | harvested |
| apex | The registrable host itself (`github.com`), as distinct from its subdomains | apex domain; see registrable domain | indexing / filters | *(omitted)* | harvested |
| second region (us-east4) | The single read region at the design point: a full read replica, the 15% team-affinity weight, the spillover target, and 2 removal-quorum voters | secondary region; read region | topology | 66_X7 (ADR-074) | proposed |
| home region (us-central1) | The single write region (HD-10); ≈ 85% of serving | write region | topology | 66_X7 (Q-43(a)) | proposed |
| team affinity | The front door's stable mapping of a team to a preferred serving region, weighted by `region_share_primary`. Not residency; failover is request-level | affinity routing | topology / serving | 66_X7 (ADR-074) | proposed |
| region-bound execution | INV-10 v3: a request executes within one region, and failover happens only at the front door | — | topology | 66_X7 (ADR-074) | proposed |
| DWS calendar mode | A future reservation of 1–80 GPU VMs for 1–90 days at DWS pricing; the GCP analogue of a reserved GPU block (`gpu_block_usd_h`) | calendar-mode reservation; reserved GPU block (v1 AWS: Capacity Block) | cost / GPU | 65_X6 (ADR-075) | proposed |
| DWS flex-start | GPU VMs allocated when capacity is found within a wait window, then running ≤ 7 days, at DWS pricing (`gpu_flexstart_usd_h`) | flex-start VMs | cost / GPU | 65_X6 (ADR-075) | proposed |
| resource-based CUD | A 1- or 3-year commitment to an amount of vCPU, memory, GPU or Local SSD in one region; uncancellable | committed use discount (resource-based) | cost | 65_X6 (ADR-075) | proposed |
| compute flexible CUD | A spend-based, billing-account-wide commitment, 28% / 46% off eligible families | spend-based CUD | cost | 65_X6 (ADR-075) | proposed |
| storage-dense NVMe class | The worksheet's node class for capacity-bound NVMe roles (KV, content cache), distinct from the index NVMe class (`dense_node_*`) | dense node class | cost / capacity | 65_X6 (ADR-075) | proposed |
| Titanium SSD | GCP's local NVMe on C4 `-lssd`, Z3, Z4D and Z4M; replaces "instance storage" in the spec | Local SSD; instance storage (v1 AWS) | infra / storage | 65_X6 (ADR-075) | proposed |
| zonal object class | GCS Rapid storage, the analogue of v1's "single-zone express class" (`content_class_zonal`) | GCS Rapid; single-zone express class (v1) | storage | 65_X6 (ADR-075) | proposed |
| price book v2 | CT-372 version 2 (GCP list, us-central1, 2026-11-30) | the GCP price book | cost | 65_X6 (ADR-075) | proposed |
| expanded member | In `compat`, a cross-host member of a `cluster_id` key emitted as its own result after the rerank (at most 5 per key) | — | serving (fusion) | 72_X12 (ADR-076 item 1) | proposed |
| deprecated-compatible façade | A deprecated reference endpoint served in its last documented shape over a current mechanism, with a `Deprecation` header (Find Similar, `/context`) | — | API (lifecycle) | 72_X12 (ADR-076 item 8) | proposed |
| KE activation gate | The per-region check that a web release's `K_n` is readable before activation; bounded by `ke_act_wait_s` (60 s) | — | publication | 71_X11 D1 (ADR-079) | proposed [71_X11] |
| held cut (K_held) | The KE version a region keeps binding for Search's entity joins when its `t_safe` trails `K_n.ts` past the gate wait | — | publication / KE | 71_X11 D1 (ADR-079) | proposed [71_X11] |
| stall tolerance | How far `K_floor` may be held below the MVCC window (6 h) before KE reads fail loud | — | KE | 71_X11 D2 | proposed [71_X11] |
| delta budget | The bytes per replica `K_floor`'s terms may hold in the delta (`ke_delta_budget_bytes`) | — | KE | 71_X11 D2 (values ADR-028 (b)) | proposed [71_X11] |
| stale_bind | Coverage reason: a KE plan bound a `t` older than the L6 p99; carries `{K_read, age_s}` | — | KE | 71_X11 D2 | proposed [71_X11] |
| aligned pin | A job's KE timestamp pin at its web release's `K_R` | cross-stack pin | KE / jobs | 71_X11 D7 | proposed [71_X11] |
| catch-up drain | F2's value-ordered extraction of a replay or resync backlog on the reserve plus the lent long-tail share | — | KE construction | 71_X11 D6 | proposed [71_X11] |
| oracle rating | The engineered timestamp rate of the KE commit oracle (2×10⁵ ts/s), distinct from demand | — | KE | 71_X11 D9 | proposed [71_X11] |
| tenant corpus | A team-owned, encrypted collection of pushed or once-fetched documents, searchable beside the public web only through the team's grants (SC-031) | private corpus; tenant-private corpus; "private data sources" (Exa) | tenancy / serving | 69_X9 | proposed [69_X9] |
| corpus serving pool | The pooled node tier that serves tenant corpora as one segment set per corpus with the public engine and formats; dedicated nodes above 256 GiB per copy | corpus tier | serving | 69_X9 (ADR-077) | proposed [69_X9] |
| `TenantCorpusManifest` | The per-corpus, per-version immutable manifest (segments, corpus statistics, model sets, readiness, `op_id`, epoch), published by fenced CAS. *Not* `CorpusManifest@v` (CT-382, X4 test corpora) | tenant overlay manifest (`51_J2`) | indexing | 69_X9 | proposed [69_X9] |
| TC (corpus versions) | The read-set field `{corpus_id → version}` bound at admission | — | consistency | 69_X9 | proposed [69_X9] |
| corpus tombstone log | The per-corpus, monotone log of document deletes with a heartbeat, enforced at read time against the current watermark | — | removal / tenancy | 69_X9 | proposed [69_X9] |
| leak-channel registry | The per-sink, per-store `corpus_rule` in CT-292 that enumerates every path tenant-derived data could take | — | data handling | 69_X9 | proposed [69_X9] |
| cross-tenant canary audit | Continuous probes with unique-token canary corpora across teams, surfaces and shared stores; a release gate | — | observability | 69_X9 | proposed [69_X9] |
| corpus index profile (`ram`, `nvme`) | The derived layout of a corpus: `ram` = T0 layout below 10⁷ docs, `nvme` = T1 layout at or above. Deliberately not "P0/P1", which name D1's PDF tiers | — | indexing | 69_X9 | proposed [69_X9] |
| tenant overlay (KE) | The KE read scope public ∪ own tenant partitions (`scope.tenant`). Distinct from G5's `versioned sparse overlay` | — | KE | `33_F5`, 69_X9 | proposed [69_X9] |
| reserved corpus slots | ⌈W/5⌉ rerank-window entries reserved for corpus candidates when any exist | — | retrieval | 69_X9 | proposed [69_X9] |
| user-class gateway wait | Time from gateway admission to the first byte sent, for `user_page` and `user_subpage` permits; the gateway component of lane L4 | — | acquisition (egress) | 70_X10 | proposed [70_X10] |
| priority inversion (gateway) | A user permit refused or expired while the same gateway admitted background work in the same window | — | acquisition (egress) | 70_X10 | proposed [70_X10] |
| URL shape | D3's pre-fetch key: a URL's host and path shape (with backed-off levels), used to predict a template before a first fetch | shape key | acquisition (rendering) | 70_X10 | proposed [70_X10] |
| predicted template (`template_id_pred`) | The template a URL shape implies above the support and purity thresholds; never feeds extraction | — | acquisition (rendering) | 70_X10 | proposed [70_X10] |
| domain 429 signal | A cell-local registrable-domain 429 signal beside per-host AIMD; only lowers rates (D4) | — | acquisition (politeness) | 70_X10 | proposed [70_X10] |
| CDN raise freeze (`raise_frozen{cdn_network}`) | A CDN-scoped detector state that freezes rate raises for hosts on one CDN network; never cuts (D4) | — | acquisition (politeness) | 70_X10 | proposed [70_X10] |
| `cap-entropy@v` | The versioned capability-token estimator: a deterministic alphabet-times-length rule with a word gate and a Shannon gate (D6) | — | acquisition (admission) | 70_X10 | proposed [70_X10] |
| `share-patterns@v` | The versioned pattern set for capability URLs: signed-URL families, OAuth codes, JWS-shaped values, share-marker paths, token-named keys (D6) | — | acquisition (admission) | 70_X10 | proposed [70_X10] |
| `CapabilityHeuristic@v` | The pair `cap-entropy@v` + `share-patterns@v` as one version read by the C1 gate and K3 admission (CT-398) | — | acquisition (admission) | 70_X10 | proposed [70_X10] |
| fixture id (`<ROW>-FX-<n>`) | The id form for CT-383 fixtures, mirroring ADR-059's drill ids (D10) | — | testing | 70_X10 | proposed [70_X10] |
| `PACKAGE_UNKNOWN` | An `extended` notice: the package is not in a fresh catalogue (distinct from `CATALOGUE_STALE`); no substitution, filter or boost (D12) | — | serving (code) | 70_X10 | proposed [70_X10] |
| `CURSOR_LIMIT_REACHED` | Internal, retryable CT-072 refusal of an over-cap KE cursor open; the public surface reuses `429 CONCURRENCY_LIMIT_REACHED` at job start (D9) | — | KE | 70_X10 | proposed [70_X10] |
| lite content stage | Lite's cache-only, memoised content read (`bud_lite_content` = 8 ms, 15 ms soft cap); missing slots keep their fused rank (D13) | — | serving (lite) | 70_X10 | proposed [70_X10] |
| `ke_partition_rpcs_peak` | Worksheet line: KE partition RPCs per second at peak, unhedged (54,625/s at the design point); hedges are the separate `ke_partition_rpcs_peak_hedged` line (57,356/s) (73_X13 D4) | `ke_subrequests_peak` (retired v3 line; CT-064 rename rule) | capacity (KE) | 73_X13 | proposed [73_X13] |
| scenario column | A worksheet line priced at the pinned price book and shown beside the base total, never inside it (existing usage, now also for tenant corpora; 73_X13 D2) | scenario line | capacity / cost | 73_X13 | proposed [73_X13] |
| `CORPORA_SKIPPED` | The warning returned when `lite` skips a key's default corpora (ADR-080 item 16) | — | API (Search) / tenant corpora | 77_X16 | proposed [77_X16] |
| region-originated tombstone | A corpus document delete accepted in us-east4 during a home loss and merged into home's tombstone log at heal (ADR-080 item 12) | — | tenant corpora / removal | 77_X16 | proposed [77_X16] |
| tenant's own delete | A document, corpus or team delete requested by the owning tenant (basis `tenant_delete`), as distinct from a removal basis acting on tenant content (ADR-080 item 5) | `tenant_delete` | removal / data handling | 77_X16 | proposed [77_X16] |
