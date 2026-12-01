# 08_A6 — Prior-design harvest: a prior private research corpus (not redistributed), dispositioned against the agreed design

**Stream:** A
**Ledger rows covered:** A6
**Amended:** 2026-11-30 under Q-43(b). The public edition omits some items; ids that must stay carry a stub.
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, common brief v2)
**Depends on notes:** 01_A7, 02_A1, 03_A3, 04_A4 (and meta-plan §3.2, §3.2.1, §3.4, §3.5, §3.6, §3.6.1)
**Confidence overall:** high for the inventory and for the dispositions of mechanisms and invariants (every item was read in full and checked against the HD table and the A7/A4 findings). Medium for the target-row mapping, because the plane rows (C–K) have not yet been written and may re-cut scope.

> **Evidence class.** Everything harvested here is **E5 prior design**: our own earlier analysis, never evidence about Exa (meta-plan §5.1, `02_A1` F4). An `accepted` disposition means "consistent with the agreed design and worth carrying into the named rows, labelled PROPOSED". It does **not** mean "Exa does this". Any Exa fact that appears inside these files stays **LEAD** unless A3, A4 or A7 already re-fetched it. The relevant re-fetch is cited in the reason column.

## Verdict

1. **The prior design is a strong, mostly reusable set of correctness protocols.** Its mechanisms are all first-principles and labelled "proposed". They include acquisition generations with head compare-and-swap, a fenced egress gateway, the transactional outbox, artifact commit separated from activation, admissible cuts, output-complete watermarks, release manifests, reversible identity decisions, tombstone and visibility ledgers, removal overrides, budget reservations and shared-dependency cancellation. Each one fills a gap that the A7/A4 evidence leaves open, which is the internals Q-5/Q-21 asks us to design from first principles. **127 of the 140 harvested items are accepted, 8 are contested and 5 are rejected** (table below).
2. **The prior design's *system shape* predates HD-1, HD-2, HD-12 and §3.2.1. Those parts are contested or rejected** (§"Where our rulings changed the prior design"):
   - it serves everything from "the same versioned knowledge platform", with one `ServingRelease` spanning the lexical, vector, entity and geo backends (HD-1 instead has separate web-index and KE stacks with their own publication contracts, REQ-A7-06);
   - it treats "batch lakehouse writes" and a separate Spark path as the route to scale (HD-2 instead has one engine for streaming appends and backfills, with streaming as the default);
   - its design point is 10⁹ hot documents and 10⁸ fetches/day (Q-23 instead sets 10¹¹ served and 10⁹–10¹⁰ pages/day);
   - it has no shared model-serving plane, no evaluation plane, no value-tiered served set and no vertical view shapes;
   - its public interfaces (`/v1/entities`, `/v1/research-jobs`, cursors on Search) do not match the current contracts (§3.1.1).
3. **Very few over-attributions remain.** The prior design's own review notes (DX01–DX13) had already scoped most Exa references correctly. The residual corrections:
   - the Snapshot wording ("current retrieval signals", A4 C22 PARTIAL);
   - the "Exa-oriented reference stack" (S3+Lance+SQS+K8s+custom engines), which is useful reference-product material but must not become normative (Q-5, Q-7, HD-4);
   - two of our own planning texts that the prior design shaped and the rulings have since overtaken (meta-plan §2.3 rows "Batch vs streaming" and "Generic vs vertical"; ledger theses T2 and T3). These are flagged for the coordinator (CF-A6-1), not edited.
4. *(omitted from the public edition)*

## Scope and method

Read in full (local files; retrieval stamps are the read times):
- **Design chapters:** orientation, public architecture (§§ "Two execution graphs" onward), foundations, crawl, knowledge, query and operations.
- **The prior design's review notes:** its decision log (D1–D10), its open questions (1–10), three chapter reviews, and a list of suggested corrections (DX01–DX13).
- **Four worked designs** (polite-fresh-crawler, web-to-knowledge-graph, fresh-document-search and hybrid-search-serving): each design's scope, design and failure analysis.
- **Topic notes:** on the data pipeline, the knowledge engine and code context, plus the package integration review.
- **Program notes:** `02_A1` F4/F7 and the routing table; `01_A7` (verdict and F6, F14–F22); `04_A4` (verdict, F6–F9, HD re-check, C22/C27 corrections); `03_A3` F14/F15 (Contents contract) and the `numResults` row.

The figures and a session-memory file were not read. Their content is restated in the chapters, which carry the figure guidance in prose. No web fetch was needed: this row dispositions prior *design*, and the Exa facts it touches were already re-fetched by A3, A4 and A7, as cited.

The origin column cites locations in a prior private research corpus (not redistributed), recorded only as opaque pointers (`WD1`–`WD4` name the four worked designs).

## Findings

### F1 — The imported corpus contains one complete prior design and supporting design material, all E5

**Claim:** The guide contains one integrated reference design:
- a base scenario and 12 staged extensions;
- requirements and capacity arithmetic;
- a four-plane architecture;
- acquisition, knowledge and serving chapters;
- an operations chapter with one end-to-end correction walkthrough and a technology plan.

Four worked designs add failure analyses. Every file self-labels its designs and numbers as original and hypothetical.
**Status:** VERIFIED (about the corpus)
**Evidence class:** E5
**Evidence:**
- `ch02` (the base scenario and its 12 staged extensions);
- `ch90` (operations);
- `ch02` §Workload: its numbers are labelled hypothetical, "not Exa capacity measurements";
- the worked designs' headers: "Original design, not Exa's disclosed internals".
**Retrieved:** local read, 2026-11-29T20:38:22Z
**Implication for the spec:** Every harvested item enters the spec labelled PROPOSED (E5) with its A6 id. Prior numbers are never cited as Exa facts or as our targets without B2 re-derivation.
**Outline delta:** CONFIRMS meta-plan §5.3 and `02_A1` F4.

### F2 — The prior architecture is "one versioned knowledge platform behind one serving plane", which HD-1 superseded

**Claim:** The guide decomposes the system into acquisition, data, serving and control planes. Serving answers "against explicitly selected views" of a single platform. Its `ServingRelease` binds `lexical_snapshot_id, vector_snapshot_id, entity_snapshot_id, geo_snapshot_id` into one release token for strict reads.
**Status:** VERIFIED (about the corpus)
**Evidence class:** E5
**Evidence:**
- `ch02` §"Separate four responsibilities";
- `chQ` intro ("We will solve them as interfaces over the same versioned knowledge platform") and §"Define the serving records and API" (`ServingRelease` record);
- `chK` §"Publish a coherent release".

The guide also says Exa's KE implementation is unknown (`ch01`, `DEC` D2), which matches REQ-A7-07.
**Retrieved:** local read, 2026-11-29T20:38:22Z
**Implication for the spec:** Keep the release-manifest *mechanism*. Instantiate it once per stack:
- web index: G5 value-tier/index release;
- KE: F5 snapshot promotion (REQ-A7-06).

Join the two stacks through the HD-1 feed contracts, which carry version references. A single global cross-stack release becomes, at most, an extension for a strict cross-stack read mode, if B3 finds one is needed (A6-090; CF-A6-2).
**Outline delta:** CONTRADICTS the prior design (not our HLD). CONFIRMS HD-1 and REQ-A7-06.

### F3 — The prior data platform is "change events + bulk backfills under the same rules", but splits engines and scales via batch lakehouse writes

**Claim:** The guide's opening sentence matches HD-2's core: "Change events would drive incremental recomputation, while bulk backfills use the same identity and publication rules." Its scaling and technology guidance then diverges:
- "batch lakehouse writes" are the route to larger scale;
- "Spark over a suitable lakehouse format" handles vendor ingestion and ER joins;
- a "separate resource-efficient path for expensive enrichment" handles inference;
- Flink is used "when their requirements justify it".

It also proposes an immutable base index plus smaller delta indexes.
**Status:** VERIFIED (about the corpus)
**Evidence class:** E5
**Evidence:** `ch02` (opening) and §"Build a practical first version"; `chK` §"Choose technologies by the work they own" (table); `chQ` §"Build immutable indexes and a bounded update layer".
**Retrieved:** local read, 2026-11-29T20:38:22Z
**Implication for the spec:** Every correctness mechanism carries over unchanged: shared identity rules, desired-generation fences, admissible cuts and output-complete readiness. They are engine-agnostic. Two things do not carry over:
- **The multi-engine split.** It is contested under HD-2 (one engine for streaming appends and concurrent column backfills on the same tables; A7 F15). It is also undecided by CF-001 for the KE.
- **Base+delta indexes.** These are a G5 internal option to be justified from requirements, because no fresh or delta tier is disclosed (A7 F19).
**Outline delta:** CONFIRMS HD-2 (shared rules). CONTRADICTS the prior design's scale path and engine split.

### F4 — The prior design point is 10⁹ hot documents and 10⁸ fetch attempts/day; Q-23 raised it

**Claim:** The guide's reference workload has:
- 10⁸ fetch attempts/day and 10⁹ hot documents, with 10¹¹ only as an "expansion scenario";
- 2,000 average and 10,000 peak search QPS, and 20,000 entity-lookup QPS at peak;
- p95 ≤ 500 ms and p99 ≤ 1 s for search;
- 95% of priority updates visible within 5 minutes of accepted observation.

The worked designs use 10⁷–10⁸ documents.
**Status:** VERIFIED (about the corpus)
**Evidence class:** E5
**Evidence:** `ch02` §"Workload assumptions"; `WD3/c` (10M docs); `WD4/c` (100M); `WD2/c` (100M entities, 10k obs/s); `WD1/c` (10⁹ URLs, 10⁸ attempts/day).
**Retrieved:** local read, 2026-11-29T20:38:22Z
**Implication for the spec:**
- The *arithmetic templates* are accepted: Little's law for renders, bytes per URL, vector bytes, refresh feasibility, backfill hours, shard fan-out and tail probability.
- B2 must recompute them at Q-23 scale: 10¹¹ served, 10¹²–10¹³ tracked, 10⁹–10¹⁰ pages/day, 10³–10⁴ QPS.
- The prior values survive only as a labelled intermediate scenario.
- The 5-minute priority objective is consistent with Exa's disclosed ≈3-minute p50 crawl→retrievable (A7 F18, E1). It stays our E5 target, with its quantile and clock named (REQ-A4-10, INV-7).
**Outline delta:** CONTRADICTS the prior design point. CONFIRMS meta-plan §3.5 and Q-23.

### F5 — The prior design lacks five boxes and edges that A7 and A4 added

**Claim:** None of the prior files has:
- (a) a shared GPU model-serving plane used by both ingest and the read path (it has "isolated CPU/GPU workers" for ingest and treats highlights as a per-request selector only);
- (b) an evaluation plane fed by aggregate demand and Snapshot;
- (c) a value-tiered, mutually exclusive served set (it has "selective corpus retention" and "index tiers");
- (d) the four vertical view shapes;
- (e) the serving → crawl-history and demand → corpus edges.
**Status:** VERIFIED (absence in the corpus; not a claim about Exa)
**Evidence class:** E5
**Evidence:**
- `ch02` §"Separate four responsibilities" and §"Build a practical first version";
- `ch90` (evolution toward a hundred billion documents: "selective corpus retention", "index tiers");
- `chQ` §"Budget the context returned to an agent".

Compare meta-plan §3.2.1, HD-12 and REQ-A4-01…06.
**Retrieved:** local read, 2026-11-29T20:38:22Z
**Implication for the spec:** The HLD v1 (B-stream / Y2) takes these boxes from A4/A7, not from the prior design. A6 harvests the prior design's mechanisms *inside* the boxes it does have.
**Outline delta:** CONFIRMS §3.2.1 (the prior design does not contradict it; it is silent).

### F6 — The prior public interfaces predate the §3.1.1 contract corrections

**Claim:** The prior interface map proposes:
- `POST /v1/contents` with `require_fresh / allow_stale / cache_only`;
- `GET /v1/entities/{id}` with release tokens;
- `POST /v1/search` with `consistency` and `cursor`;
- `POST /v1/research-jobs` with idempotency, budget and cancel.

It labels them "intentionally richer than Exa's documented public Search interface". Its Contents fact table, by contrast, matches the current contract:
- `maxAgeHours` semantics;
- Search cache-only by default;
- `lite` rejecting `maxAgeHours`;
- 1–100 URLs;
- `livecrawlTimeout` 10,000 ms default, 90,000 ms max.
**Status:** VERIFIED (about the corpus)
**Evidence class:** E5 (the interfaces); E2 LEAD re-verified by A3 (the Contents facts)
**Evidence:** `ch02` §"A compact interface map"; `chC` §"The cached and live content service" (table); `03_A3` F14, F15 and the `numResults` row ("No pagination").
**Retrieved:** local read, 2026-11-29T20:38:22Z
**Implication for the spec:** The public surface is Exa's (Q-5): the Agent API replaces `/research`, Search has no pagination, and entities arrive as typed `entities` payloads. The stronger prior interfaces become internal contracts or extension-tier fields (`fidelity: extended`, decided by B1):
- the KE query engine's entity-lookup, pinned-release and cursor API (F5);
- the C6 freshness modes;
- the I4 job records.
**Outline delta:** CONFIRMS §3.1.1. EXTENDS B1 with a list of candidate extended fields.

### F7 — Re-basings the prior material needs before reuse

**Claim:** Every prior scenario must be adjusted before reuse:
1. **Contract names:** `instant`/`fast`/`livecrawl`/`/research` → `lite`/`auto`/`deep-lite`/`deep`/`maxAgeHours`/Agent API.
2. **Scale:** 10⁹ → Q-23 figures, or labelled as an explicit smaller scenario.
3. **System boundary:** HD-1 separate stacks; the strict cross-backend release applies within the KE stack.
4. *(omitted from the public edition)*

Apart from these, the prior material's designs are consistent with the agreed design.
**Status:** VERIFIED (about the corpus)
**Evidence class:** E5
**Evidence:** prior corpus; compare meta-plan §3.1.1.
**Retrieved:** local read, 2026-11-29T20:38:22Z
**Implication for the spec:** Any downstream reuse of a prior scenario (X1's walkthroughs, A6-083, A6-140) applies re-basings 1–3.
**Outline delta:** EXTENDS X1.

### F8 — Residual over-attributions are few and already scoped by the package's own reviews

**Claim:** The package's reviews already found the main attribution risks and scoped them:
- R01: "700B crawl records", not pages;
- RQ01: the job pins `starting_release_id`;
- DX01–DX13: Skeleton is not the KE, and Lance ≠ LanceDB.

Residual items:
- **Snapshot wording.** The guide says candidates come from "current retrieval signals"; the current docs say "discovers candidate URLs, then keeps only pages with a stored version…" (A4 C22 PARTIAL). The semantics are unchanged.
- **The "Exa-oriented reference choice" stack column** (`ch90` §stack) reads as a recommendation. Under Q-5/Q-7/HD-4 it is reference-product comparison and X3 material only.
- **Crawler-policy dates.** "Updated November 13, 2026" is correct for ExaSearchBot and Images. ExaUser was updated 2026-11-02 (A4 F16; C09–C11 date corrected).
- **Contested numbers.** No harvested mechanism depends on a contested Exa number. The ScyllaDB/DynamoDB conflict (A7 F16) is preserved correctly in the guide.
**Status:** VERIFIED (about the corpus)
**Evidence class:** E5
**Evidence:** prior review notes R01 and RQ01; `DX` DX01–DX13; `chC` §"Exa's acquisition actors"; `ch01` §"Public APIs do not imply…" (Snapshot row); `04_A4` C22, C09–C11, F16.
**Retrieved:** local read, 2026-11-29T20:38:22Z
**Implication for the spec:** Reference-product notes that reuse prior "How Exa does it" prose must re-cite A4 chronology rows, not the guide.
**Outline delta:** CONFIRMS REQ-A7-07.

## Design-inputs table

Disposition key:
- `accepted`: consistent with the agreed design and valuable. Carry it into the target rows, labelled PROPOSED (E5).
- `contested`: valuable, but in tension with an HD, a ruling or A7/A4 evidence. The reason says exactly how.
- `rejected`: wrong, over-attributed or superseded.

| A6 id | input (mechanism / invariant / estimate / drill) | origin (file §) | disposition | reason | target rows |
|---|---|---|---|---|---|
| A6-001 | **Invariant set:** an accepted observation has a durable payload ref + interpretable source version; a committed extraction is tied to exact input + transformation ids; replay creates no second logical effect; entity revisions are coherent and traceable to assertions + resolution decisions; a stale worker cannot publish over a newer generation; a strict query reads only the backend versions its release names; a current removal suppresses data even in an older pinned snapshot | ch02 §Establish the critical invariants | accepted | Maps onto INV-1…INV-5. Adds two candidates: a stale-generation fence (INV-A6-a) and removal-over-pinned (refines INV-4) | B3, X2 |
| A6-002 | **No global transaction.** Correctness comes from narrow transactions, durable identities, conditional writes, replayable events and explicit publication. For every cross-system op, name the authoritative transition and how another component discovers it after a crash | ch02 §reference architecture; ch90 | accepted | Matches meta-plan §2.3 "Correctness vs. simplicity" and T8 | B3, X2 |
| A6-003 | **Three read modes:** fast ranked (indexes may be at different positions; each entity hydrated from a committed revision; response declares freshness/coverage) · strict release (pinned compatible views) · fresh content (fetch-age policy on known URLs; no claim of discovery completeness) | ch02 §Define success; chK §problem; ch90 | accepted | Same as B3's planned fast / pinned-release / fresh-fetch modes. The strict mode is scoped per stack (A6-090) | B3, B1, H2, F5 |
| A6-004 | **Four operation contracts**, each with a guarantee and a limitation: ranked document search · entity lookup · indexed enumeration · open-web verified list. A large k does not make ANN a complete query engine | chQ §Define the read contracts | accepted | Sharpens B4's query classes and I3's completeness semantics. Websets "target count is a target" (A4 C33) fits the last row | B1, B4, F5, I3 |
| A6-005 | **Distinct clocks:** publication/effective, fetch completion, observation acceptance, extraction commit, entity-revision commit, index publication. A freshness SLO's denominator is a documented eligible class with recorded exclusions | ch02 §Freshness has several clocks; §Workload | accepted | Confirms INV-7. Adds the denominator rule; joins REQ-A4-07's five lanes | B3, B2, K2 |
| A6-006 | **5-minute priority budget split** (illustrative): 30 s scheduling, 90 s extraction, 60 s entity update, 60 s index publication, 60 s reserve. "Allocation choices, not composable percentile guarantees" | ch02 §Freshness has several clocks | accepted | E5 placeholder consistent with Exa's ≈3 min p50 (A7 F18, E1). B2 replaces it with per-lane budgets per INV-7 | B2, E4 |
| A6-007 | **End-to-end availability is not per-backend availability.** Specify optional branches and valid degraded modes. Omitting a required exact filter is never a valid degradation | ch02 §Freshness has several clocks (last ¶); ch90 §Choose authoritative state | accepted | Input to the B1 error model and the H2 degraded-mode policy | B1, H2, K2 |
| A6-008 | **Event vocabulary:** `ObservationCommitted` (durable acceptance position) separate from `HeadAdvanced`; `EntityRevisionCommitted(entity, prev, new, changed fields)`; `ServingReleasePublished`. Events carry references, never blobs | ch02 §compact interface map; chC §Durable records | accepted | The release event is per stack under HD-1 (A6-090) | B3, E4, X2 |
| A6-009 | **Prior public API:** `/v1/contents` (require_fresh / allow_stale / cache_only), `GET /v1/entities/{id}` with release tokens, `/v1/search` with `consistency` + `cursor`, `/v1/research-jobs` | ch02 §compact interface map; chC §cached and live; chQ §serving records | contested | Q-5: public contracts are Exa's (03_A3). Search has no pagination, there is no public entity endpoint (entities arrive as payloads), and the Agent API replaces `/research` (§3.1.1). Keep these as internal KE-query or extension contracts; B1 rules fidelity | B1, F5, C6, I2 |
| A6-010 | **Partition keys per concern:** acquisition by host/policy domain; payloads by ingestion time + distributed prefix; processing by document/fragment; entity mutation by entity id, with a coordinated merge/split; indexes by retrieval workload. Hot keys: salt physical partitions while keeping the logical owner. More partitions never raise an origin's allowed rate | ch02 §Logical and physical partition keys | accepted | First-principles; no HD tension | C1, C4, E1, F3, G5 |
| A6-011 | **Practical first version, then specialize on measured bottlenecks:** one vertical, bounded sources, one region, simple reconciliation, one release strategy; at larger scale hot/cold frontier split, isolated browser/GPU pools, distributed ER, routing, compact representations | ch02 §Build a practical first version; ch90 §evolution | accepted | Matches the X4 ladder and Q-23 ("v0 reference build stays small"). The "batch lakehouse writes" step is contested separately (A6-112) | X4, X3 |
| A6-012 | **Control plane** owns policies, model versions, schemas, quotas, deployments and source configuration. Logical boundaries matter more than process count | ch02 §Separate four responsibilities | accepted | Same as the §3.2 control plane | B3, X2 |
| A6-013 | **Identity separation:** URL (locator) ≠ representation (URL + request profile) ≠ observation (what was received, when) ≠ content body (digest, shareable) ≠ real-world entity. Conservative normalization under a versioned policy. Redirects are observations; canonical tags are hints. Private representations never enter a shared public cache | chC §Separate URL identity; WD1/a §Identity | accepted | Basis for C1 identity and D2 canonicalization | C1, D2, D3 |
| A6-014 | **Acquisition data model:** URL record · representation head (next/selected generation, selected observation) · crawl task (actor, policy version, lease epoch) · host budget (next_eligible_at, active attempts, owner_epoch) · fetch attempt · observation · extraction artifact | chC §Durable records | accepted | Seed for the C-stream data model | C1, C2, C4, E1 |
| A6-015 | **Acquisition generations + head CAS:** atomically reserve a monotone generation per (url, profile) before dispatch; always append each completed observation to history; advance the head only if the observation is admissible and its generation exceeds the selected one; a failed newer attempt does not block an older admissible success; generation ≠ real-world time; ETags are opaque | chC §Durable records; chK §Order web acquisitions; p/pipe §2; WD1/b "Newer failed acquisition" | accepted | Exa's ordering is undisclosed; this is our internal. Needed for INV-1/INV-2 under concurrent attempts | C4, C6, B3 |
| A6-016 | **Observation commit protocol:** write the immutable payload to the object store, then commit metadata + an outbox event atomically. Consumers dedupe by observation id. Orphan objects are collected after a grace period. A losing head CAS still appends history | chC §Durable records; WD2/a §Write path | accepted | Outbox semantics fit HD-2 (queues carry pointers; A7 F15) | C4, E4, E1 |
| A6-017 | **Task vs attempt identity:** lease expiry ≠ "the request did not happen". Charge every actual attempt to its budgets; dedupe committed effects, not external reads | chC §Durable records | accepted | Feeds INV-6 accounting for crawl classes | C4, K4 |
| A6-018 | **Two-level frontier:** a cold persistent candidate store plus a bounded active scheduling set; probabilistic membership only as a prefilter (exact lookup before permanent exclusion); per-site/per-pattern admission budgets and duplicate-yield feedback against traps; a reserved exploration allocation | chC §Discovery and the durable frontier; WD1/a §Durable state | accepted | Required at 10¹²–10¹³ tracked URLs (Q-23) | C1, C2 |
| A6-019 | **Frontier bytes:** 200 B/URL → 200 GB per 10⁹ URLs, 200 TB per 10¹² | ch02 §Turn volume into a capacity argument; WD1/a §Scope and math | accepted | Re-base at Q-23 (E5): 2×10¹² tracked (A7 F22) × 200 B ≈ 400 TB before indexes and replicas. This forces a cold tier | B2, C1 |
| A6-020 | **Host-then-page scheduling:** a ready-host structure keyed by next eligibility time with weighted fair selection, then due work within the host; virtual buckets of host keys own scheduling; durable task state is authoritative; in-memory heaps are indexes with version checks against resurrection | chC §Scheduling pages within eligible hosts | accepted | First-principles; consistent with Exa's "per-site rate limits" (A4 F16, E2) | C2, C4 |
| A6-021 | **Host admission semantics:** actor policy + rate budget + concurrency budget (defined as client-observed outstanding requests at the gateway) + backoff; token bucket vs minimum interval, stated explicitly; interactive work may jump the queue within a host but never exceeds the host limit; reserved capacity shares for interactive vs background | chC §Scheduling; WD1/a §Architecture | accepted | Implements HD-11's "shared admission accounting" | C3, C4, C6 |
| A6-022 | **Fenced egress gateway:** workers have no other route out; the gateway checks the current ownership epoch; permits are single-use, short-lived and bound to one attempt; enforcement is per logical HTTP request (not per TCP connection, because of HTTP/2, keep-alive and CONNECT tunnels); failover fences the old path or waits out a bounded drain; admission pauses when authority is unknown (favours politeness over availability); overshoot ≤ P outstanding permits | chC §Split brain and the limit of leases; WD1/a §Architecture; WD1/b | accepted | Core C4 protocol | C4, C3, K2 |
| A6-023 | **Subresource and redirect accounting:** a navigation spawns many requests across origins. Use separate budgets for navigations and subresources. Re-validate and admit a cross-origin redirect under the destination's own policy | chC §Split brain (last ¶); WD1/a §Architecture; WD1/b "Redirect bypass" | accepted | Needed because C5 rendering multiplies origin load | C5, C3, C4 |
| A6-024 | **Concurrency-bound origin rate (worked arithmetic):** 10 concurrent ÷ 30 s latency = 0.33 req/s, below the 1 req/s start limit; adding global workers does not help | ch90 | accepted | Worked arithmetic (E5) | C3 |
| A6-025 | **Refresh model:** value/cost priority; Poisson change rate λ; average freshness `[1−e^(−λτ)]/(λτ)` for period τ; censored change estimation; class priors; max-age rules for important classes; an exploration share; conditional GET (304 → a validation observation referencing the existing body) | chC §Refresh scheduling under a fixed budget; WD1/a §Recrawl policy | accepted | E4 literature anchors (Cho–Garcia-Molina style) still need fetching in C2. The formula is derivable here | C2 |
| A6-026 | **Refresh feasibility:** refreshing 10¹¹ documents daily needs >1.15 M attempts/s; at 10⁸ attempts/day one sweep takes 1,000 days, so differentiated refresh and selective serving are fundamental | chC §Quantify the work | accepted | Re-base at Q-23 (E5): at 10⁹–10¹⁰ pages/day, one sweep of 10¹¹ served takes 10–100 days. Supports HD-12 and the fresh lane | B2, C2, D3 |
| A6-027 | **Little's law for renders:** 1,157 attempts/s × 20% browser × 5 s ≈ 1,157 active renders (in service, not in queue); ×3 burst ≈ 3,472; machines are not derivable without memory/CPU tails | ch02 §capacity argument; chC §Quantify | accepted | Template only. Recompute at 10⁹–10¹⁰/day (≈11.6k–116k attempts/s average) | B2, C5, K4 |
| A6-028 | **Contents contract facts:** omitted `maxAgeHours` = cache-then-fetch; positive value = age bound with stale fallback; `0` = fetched within 60 s (may reuse); `-1` = cache only; Search default cache-only; `lite` rejects `maxAgeHours`; 1–100 ids/URLs; `livecrawlTimeout` 10,000 ms default, 90,000 ms max; legacy `livecrawl` must not be combined | chC §The cached and live content service | accepted | E2 facts re-verified by 03_A3 F14/F15 (consistent). A3 remains the cited source, not the guide | B1, C6 |
| A6-029 | **Proposed strict-freshness modes:** `require_fresh` (explicit error if unmet before the deadline) · `allow_stale` (stale=true + observation time + failure reason) · `cache_only`; plus a separate "validate after request start" mode | chC §The cached and live content service | contested | Exa's contract is `maxAgeHours`, with ambiguous zero-age failure wording (A3 F15). Under Q-5 these can only be internal semantics or B1 `extended` fields. A3 also found that `maxAgeHours: 0` on render-on-request pages returns `cached` (03_A3), so view shape (b) needs its own freshness clock | B1, C6 |
| A6-030 | **Request coalescing:** merge only compatible profile/freshness requests; reference-counted cancellation ownership, so a short-deadline caller stops waiting without cancelling a longer caller's fetch; every coalesced attempt still passes host admission | chC §The cached and live content service; chC §Failure drills | accepted | Exa's 60 s reuse does not prove coalescing (chC). Ours is PROPOSED | C6, H2 |
| A6-031 | **Cache layering:** raw observations cached separately from parser-versioned content (parser + output policy in the key); errors/404s cached with distinct retention; a timeout never implies deletion | chC §The cached and live content service; WD1/a §Fetch | accepted | Lets D1 reparse without refetching (INV-2) | C6, D1, E1 |
| A6-032 | **"As of last Tuesday" trichotomy:** old page version (stored observations) vs the response actually returned then (must be recorded) vs a deterministic rerun (needs retained indexes, ranker versions and query inputs) | chC §cached and live; ch01 §Public APIs; prior corpus | accepted | Exactly the Snapshot design question Q-32 opens. Exa's Snapshot gives only the first (A4 F15) | B1, B3, K1 |
| A6-033 | **Rendering policy:** escalate when cheap content is insufficient, when history shows client rendering, or when the caller explicitly asks, recording the reason; separate browser and HTTP pools; a BrowserContext is state isolation, not a security boundary; bounded completion (not network-idle) with a truncation flag; resource blocking by page class after quality comparison; sampled screenshots | chC §Browser execution and faithful extraction | accepted | Exa's browser fleet is undisclosed (OQ 8); this is our internal. Browserbase is scoped to the WebCode eval (chC; A4) | C5, D1 |
| A6-034 | **Dedup scope:** decide what dedup removes (redundant storage, redundant indexing, or independent evidence); content clusters keep a serving representative plus source associations; tune near-dup thresholds against task-relevant differences (one price) | chC §Deduplication and deletion signals | accepted | Links D3 (storage/serving) to F4 (copies are not independent witnesses) | D3, F4 |
| A6-035 | **Typed removal signals:** 404, 410, noindex, redirect change and missing content are distinct observations; a disappeared URL ≠ a closed business; publish typed removal/suppression events; measure removal lag | chC §Deduplication and deletion signals; ch90 §Protect removal semantics | accepted | Exa honours noindex on re-fetch (A4 F16). Supports INV-4 | C3, E5, K3 |
| A6-036 | **Untrusted-URL safety:** scheme/port allowlist; IPv4/IPv6 destination validation; re-check on every redirect and subresource; bind the connection to the validated address (anti-rebinding); bound redirects, bytes, decompressed bytes, parse depth and time; page content is data, never tool authority | chC §Safe handling of arbitrary public URLs; p/field §10; WD1/a (last ¶s) | accepted | OWASP references are E4 LEAD for C4/K3 to re-fetch | C4, C6, K3 |
| A6-037 | **Robots state machine:** RFC 9309 unavailable (4xx) vs unreachable (5xx/network → assume disallow); cached ≤ 24 h except the unreachable exception; crawl-delay is non-standard; ExaSearchBot's fallback to major-engine groups is company policy, not RFC | chC §Safe handling; WD1/a §Identity | accepted | RFC claims are E4 LEAD (C3 re-fetches). Exa's precedence is re-verified (A4 F16) | C3 |
| A6-038 | **Three Exa actors:** ExaSearchBot (background), ExaUser (user-initiated; "robots may not apply"), ExaSearchBot-Images (one GET per image, robots at the image host); RFC 9421 Web Bot Auth signing; a caller label must not switch actor policy | chC §Exa's acquisition actors and their policies | accepted | Re-verified by 04_A4 F16. HD-11 gains a third, image-fetch identity. Date correction: ExaUser updated 2026-11-02, not 13 Nov (A4) | C3, C4, HD-11 note |
| A6-039 | **Home-region host admission authority;** regional sub-budgets only with explicit bounds and failure behaviour | chC §Technology choices and operational tradeoffs; ch90 §Recover from regional failures | contested | Consistent with HD-10, but A4 F18 / REQ-A4-05 add region-local user-fetch egress in read regions. A host's budget must then be shared across regions without per-request cross-region coordination. C4/C6 must reconcile the two (CF-A6-5) | C4, C6, J2 |
| A6-040 | **Crawl technology alternatives** (PostgreSQL early; partitioned KV with conditional writes; a log-backed partition actor; Redis as the active index; self-managed vs managed browsers), each with "what still needs design" | chC §Technology choices | accepted | X3 compared options only (Q-7). None is normative | X3, C4 |
| A6-041 | **Crawl failure-drill bank** (11 drills: crash after upload, out-of-order fetches, origin slowdown, client timeout, parameter trap, coalesced demand, browser surge, table-dropping parser, outbox outage, old hours on a fresh page, stale owner token) + 10 crawler failure scenarios | chC §Failure drills; WD1/b | accepted | Each states the invariant and recovery. Direct input to C-stream failure sections | C1–C6 |
| A6-042 | **Acquisition funnel metrics:** admitted → scheduled → attempted → fetched → extracted → judged useful → committed → queryable, with a reason per drop; cost per newly useful document; discovery lag vs refresh lag vs publication lag | chC §Evaluation | accepted | Feeds K2 dashboards and the K4 cost denominators | K1, K2, K4, C2 |
| A6-043 | **Extraction-backlog backpressure:** queue age/bytes alarm → reduce fetch admission, keep raw blobs durable, replay idempotently, restore gradually | WD1/a §Durable state; WD1/b (diagram) | accepted | Matches HD-2's pointer queues; backpressure between planes is E4 scope | E4, C4, K2 |
| A6-044 | **Crawler reference-design parameters:** one active fetch per origin and 1 s spacing; 128 logical origin partitions; robots 5xx blocks; 429 sets origin-wide `blocked_until` ≥ Retry-After | WD1/c; WD1/a | accepted | Reference-design parameters only (E5), never spec defaults | C3 |
| A6-045 | **Four logical layers:** source history · extraction history · identity and reconciliation · serving state, each with its own identity and its own reason to change (a model change ≠ a new observation; a reversed merge ≠ a recrawl) | chK §Separate observations from interpretations | accepted | The HD-6 spine. DX02 caveat: never equate the guide's Observation with a crawl-history record ("Cosmos") | E1, E2, F1 |
| A6-046 | **Batch descriptor:** work_id (logical) vs attempt id; pinned input snapshot ids; origin fragment id + version; input row positions; visible row mask; column file refs; source revision refs; transformation definition digest; desired generation; expected sink set | chK §Proposed batch descriptors and column outputs | accepted | Concretizes HD-2's "queues carry pointers only" (A7 F15) | E2, E4 |
| A6-047 | **Row-domain alignment:** masks address a declared row domain; never compact positions without a mapping; a retry that reorders selected rows silently mislabels outputs; compaction invalidates ordinals (pin the layout, remap through stable ids, or recompute) | chK §Proposed batch descriptors; chK §column backfill; p/pipe §1; ch90 | accepted | Directly relevant to fragment-level column backfills (A7 F14/F15) | E2, E5 |
| A6-048 | **Materialization state ≠ value:** a successful extraction can legitimately yield null/unknown; record materialization separately so "unknown" is not "not yet computed" | chK §Proposed batch descriptors; chK §Versioned computation | accepted | Already in E2's row text; this confirms it | E2 |
| A6-049 | **Batch bounding** by bytes, tokens and inference memory, not row count; a defined oversized-item path that cannot repeatedly kill a worker or block a fragment | chK §Proposed batch descriptors | accepted | Input to E3 batch sizing | E3 |
| A6-050 | **Accumulator:** append and backfill are different operations with different validation (a backfill preserves the old fragment's row domain); the grouping key includes the target column generation and schema; a partition owner or conditional transition claims each assembly | chK §Accumulate outputs without losing their identities | accepted | Shared committer pattern consistent with A7 F15. The committer's internals remain ours | E2, E5 |
| A6-051 | **Queue ≠ replay authority:** a work queue delivers and retries; the ordered change journal / committed catalog holds source revisions, repair positions and admissible cuts; an empty queue does not prove outputs committed; notifications are rebuilt from committed inputs | chK §Accumulate outputs; ch90 §stack ("two separate queues"); DEC D5; p/pipe §3 | accepted | Matches HD-2: the queue is not the source of truth | E2, E4 |
| A6-052 | **Commit-gap protocol:** write immutable candidates → durably select the output for the work id + record publication intent (outbox) → then ack the input. A commit needs a stable operation id resolvable against committed history even after later commits (a lost response); a separately written receipt is insufficient; one committer process is not atomicity | chK §Close the failure gap; p/pipe §3; WD3/b 6; prior corpus | accepted | Core E2/E4/G5 protocol. Exa's committer identity is undisclosed (OQ 3) | E2, E4, G5 |
| A6-053 | **Garbage collection:** an intermediate is collectible only when no unfinished sink, retained snapshot, replay obligation or active reader needs it; losing the coordination cache defers GC; mark-and-sweep over retained manifests with a safety delay; deletion completion is verified | chK §Close the failure gap; ch90 §Protect removal semantics | accepted | Needed for E5 removal (INV-4) and E1 retention | E1, E5 |
| A6-054 | **Failure → recovery table** (7 rows: upload ok / completion lost; completion ok / next message lost; repeat after ack; partial fragment; lost commit response; old model after new target; cache loss) | chK §Close the failure gap (table) | accepted | Drill bank for E2/E4 failure sections | E2, E4 |
| A6-055 | **Delivery acceptance:** one transaction records observation + dedup identity + outbox; never hold a transaction open across a remote fetch or model call; expensive work runs outside, followed by a short conditional commit | chK §Accept a delivery durably | accepted | Vendor-feed lane (REQ-A4-07) and C4 commits | F2, E4, C4 |
| A6-056 | **Schema evolution:** version source schemas, assertion schemas and reconciliation policies separately; semantic changes (units, cardinality, namespaces) need new predicate versions; raw input that fails validation is retained and quarantined with a source-specific freshness alert; backfills pin decoders | chK §Evolve schemas without changing historical meaning | accepted | First-principles; matches HD-6's extensible schema and CL-015 schema versions | F1, F2, E5 |
| A6-057 | **Artifact key** = hash(definition digest, pinned input artifact ids). A unique-key insert plus outbox-once selects one authoritative result; duplicate execution is allowed (and can cost money); losers are collected | chK §Pseudocode for committing a derived artifact | accepted | Refines INV-2 into a concrete key rule | E2, B3 |
| A6-058 | **Commit ≠ activation:** a separate promotion transaction checks desired generation + desired definition digest + desired input revision + current source head together (no write skew); the desired generation is a non-reused control-plane fencing token, not a model-name comparison; rollback advances the generation even when it selects an older definition; isolated backfill namespaces have their own heads | chK §Promote an artifact only when it is still desired; p/pipe §2; p/kg §3; prior corpus | accepted | Key protocol for E2/E5 and for F2 re-extraction. Fills OQ 3 with our design | E2, E5, F2, B3 |
| A6-059 | **Nondeterministic extraction:** model + prompt + tool configuration + output schema go into the definition; persist the selected output; replay reuses it; a deliberate re-sample is a new task version; temperature 0 is not a replay protocol | chK §Promote (last ¶s); p/kg §3; prior corpus | accepted | Required under HD-9 off-the-shelf LLM extraction | E2, F2, I4 |
| A6-060 | **Tombstones:** versioned withdrawal operations; retention ≥ the supported replay horizon, or a durable version ledger after log compaction; not every absence is a tombstone; withdrawing a source removes its support, not the entity | chK §Tombstones and late corrections; ch90; prior corpus | accepted | Supports INV-4 and the E5 removal row | E5, F4, G5, B3 |
| A6-061 | **Full-snapshot (vendor) semantics:** absence-based retraction only after a declared-complete, validated snapshot manifest for a partition; a truncated or partial delivery proves nothing | chK §Order web acquisitions (last ¶); chK (truncated snapshot) | accepted | Vendor-delivery lane, F2 bulk ingest (CL-002 vendor feeds) | F2, E4 |
| A6-062 | **Late corrections beyond watermarks:** an event-time watermark is a lateness policy, not proof that no earlier-time correction will arrive; route late historical corrections through a segment-reconciliation path | chK §Tombstones and late corrections | accepted | E4 ordering and replay; F4 temporal truth | E4, F4 |
| A6-063 | **Desired-vs-actual planner:** resolve requested outputs backward through the dependency DAG and discard compatible committed work; plan from fragment/partition summaries (derived from committed state) before drilling to rows; presence of a column ≠ validity | chK §Versioned computation and selective invalidation; DX06 | accepted | Consistent with exa-d's "diff ideal vs actual state" (A7 F14). The mechanism is ours | E2 |
| A6-064 | **Fingerprint scope:** a substantive-text hash spares downstream embedding on chrome-only changes; a wrong scope (a layout-dependent transform keyed by a text hash) is stale | chK §Versioned computation; WD1/a §Fetch | accepted | Consistent with Exa's Simhash re-embed gate (A7 F18). Our fingerprint choice is D3's | E2, D3 |
| A6-065 | **Bottleneck scheduling:** separate I/O, CPU preprocessing, GPU inference and commit stages; persistent model workers; batch by model and size; reserve live capacity; pause low-value backfill before dropping accepted observations; queue age by priority class | chK §Schedule the work by bottleneck; ch90 §Choose authoritative state | accepted | Matches the shared model-serving plane's write/read isolation (REQ-A4-01) | E3, E4 |
| A6-066 | **Backfill duration:** changed rows ÷ sustained spare capacity. 10⁸ docs at 5,000/s ≈ 5.6 h; with 1,000/s taken by live traffic ≈ 6.94 h; excludes I/O, retries, skew and validation | chK §Schedule the work; prior corpus | accepted | Template. Re-base at Q-23 (E5): 10¹¹ docs at an assumed 10⁶ docs/s fleet ≈ 28 h. Exa's "up to 4,000 GPUs" backfill (A4 F8) is reference-product context only | B2, E3, E5 |
| A6-067 | **Snapshot + change-stream cutover:** cut C0 = committed table snapshots + corresponding per-partition log positions from the same commit protocol; admissible = complete transactions + dependency closure; G1 built from C0 while G0 serves; catch-up applies post-C0 changes under the same version checks; a late base output cannot overwrite a newer G1 head; input-consumed ≠ output-complete watermark; every required view reports a readiness manifest at C1 | chK §Snapshot and live update cutover (§Define a reproducible input cut; §Build and catch up); ch90; p/pipe §4; prior corpus | accepted | The E5 migration protocol. Consistent with Exa's disclosed dual-write + backfill (A7), whose internals are ours | E5, G5, B3, F5 |
| A6-068 | **Column backfill walkthrough:** a 2,000-row fragment split into four 500-row tasks finishing 3, 1, 4, 2; an assembly record (base snapshot, fragment identity, target column definition, expected domain, selected output by range, coverage, commit operation id, committed version); validate removals before commit | chK §Work through one column backfill | accepted | Concrete worked example for E5 | E5 |
| A6-069 | **Model and index generation are one compatibility unit:** keep the old query model with its old vector index; rollback needs G0 to have kept consuming updates or an explicit bounded-stale rollback; a partial generation is never labelled complete | chK §Failure during promotion and rollback; prior corpus; WD4/b "Model mismatch" | accepted | Supports the A4 "model change = index migration" rule (F8) | E5, G2, G5 |
| A6-070 | **Format-comparison method:** compare layouts by bytes read, bytes rewritten, metadata operations and compatibility checks for "one embedding column changes" | chK §Choose technologies (last ¶s) | accepted | A neutral X3/E1 evaluation method (Q-7) | E1, X3 |
| A6-071 | **Update-harness properties:** replay with duplicates, reordering, delays, missing partitions, schema changes and worker failure; assert no stale overwrite, no resurrection after a tombstone, reproducible artifacts, consistent release-token reads, and the same final state under different legal schedules | chK §Evaluate the system at the level where it can fail | accepted | Becomes an X4 test-strategy requirement (property and simulation tests) | X4, E2, K1 |
| A6-072 | **Physical-pipeline observability:** batch-byte distribution, GPU utilization, fragment-coverage wait, small-file growth, manifest commit conflicts, unresolved operation receipts, GC backlog; per-row disposition accounting (accepted/rejected/quarantined/committed) | chK §Evaluate (last ¶) | accepted | K2 data-quality dashboards | K2, E2 |
| A6-073 | **Knowledge records:** SourceDelivery · Observation · ExtractionArtifact · Assertion (refers to a *mention*, not the entity) · EntityMembership (system-time interval, decision id) · EntityRevision · ProcessingTarget · ServingRelease | chK §Core records and keys; WD2/a §API and data ownership | accepted | F1 seed (HD-6). Assertions keyed by mention make merges reversible | F1, F2, F3 |
| A6-074 | **Assertion schema:** typed value, polarity, valid_from/to with precision, evidence locator into a *versioned* artifact, extraction score (fidelity of reading) ≠ truth probability, predicate-specific semantics (multi-valued, time zones, exception calendars), missing ≠ asserted absence | chK §A compact assertion schema | accepted | Consistent with field-level grounding with confidence (A4 HD-6 extends) | F1, F2 |
| A6-075 | **Bitemporal semantics:** observation, commit and valid time; half-open intervals; supersession by append-only events; a knowledge-as-of(S) query uses the membership *and* revisions valid at S, never today's mapping; report expired history; never infer valid time from crawl time | chK §Time and correction semantics; p/kg §1 | accepted | Concrete HD-6 bitemporal rules | F1, F5, B3 |
| A6-076 | **Source ordering per connector contract:** use the vendor's declared sequence; opaque cursors are positions, not sortable revisions; arrival order is only a fallback | chK §Time and correction semantics (last ¶) | accepted | Applies to the vendor-feed lane (REQ-A4-07) | F2, E4 |
| A6-077 | **ER candidate generation:** a union of several blocking routes (geo cell + name tokens, phone, domain, address; for people: organization, name variants, profile ids); measure candidate recall separately from the classifier; handle large blocks (refine, approximate retrieval, or capped/sampled with stated loss); salting distributes work but does not reduce comparisons; all-pairs at 10⁹ ≈ 5×10¹⁷ | chK §Generate plausible candidates; p/kg §2 | accepted | First-principles; scale re-based in F3 at 10⁹+ people (A7 F11) | F3 |
| A6-078 | **Match decisions:** three outcomes (match / non-match / unresolved) with thresholds weighted by error cost; unresolved triggers more acquisition, a costlier verifier or review; LLM judgments are persisted with their evidence and the procedure version, and evaluated on adversarial pairs | chK §Score evidence for a match | accepted | HD-9-compatible (off-the-shelf LLM as verifier) | F3, F6 |
| A6-079 | **Clustering without transitive trust:** seed with reliable identifiers; validate component merges against hard incompatibilities; keep edge and decision history; recompute the component when evidence is withdrawn; alert on component size; union-find alone cannot undo a merge | chK §Build clusters without trusting every transitive bridge; prior corpus; WD2/b | accepted | Core F3 mechanism | F3 |
| A6-080 | **Reversible identity decisions:** durable opaque ids; a merge record (affected ids, membership changes, evidence, policy version, redirects); a split keeps the established id and mints new ones, with an audit relation and no dual redirect; serialize overlapping decisions through a component owner or a conditional transaction on the membership revisions read; greedy matching is order-dependent, so use deterministic ties + periodic reconcile, or treat the decision log as input | chK §Make identity decisions reversible; WD2/a §Write path | accepted | Satisfies stable entity ids (CL-015) under merges and splits | F3, B3 |
| A6-081 | **Truth discovery:** reliability per field and per task; copy/syndication provenance groups get capped or discounted influence; outputs accepted / disputed / unknown / withdrawn; no universal numeric truth score without calibration; keep an explanation record (evidence + policy version) | chK §Reconcile facts without counting copies; ch90; WD2/a §Write path | accepted | Core F4 mechanism. E4 papers (Data Fusion, Knowledge Vault) are LEAD for F4 to fetch | F4 |
| A6-082 | **Open-world semantics:** missing evidence = unknown, not false; closed-world negation only for a justified source and interval; strict queries never count unknown as satisfied | ch90; chQ §Plan queries; chK §Reconcile (states) | accepted | Matches Websets match / no match / unclear (E2). Proposed as INV-A6-c | F5, I3, B3 |
| A6-083 | **Juniper Coffee canonical example:** p17/p18 branches + parent org:c9; website vs directory hours; late vendor move correction; copied directories; holiday-exception misextraction (E4 → E5); phone-based false merge; page removal | chK §Follow one place; ch90 §One complete change and correction walkthrough; WD2/c; prior corpus | accepted | Ready-made X1(b)/(d) walkthrough (Q-13 place vertical). Fictional, so no attribution risk | X1, F1–F4 |
| A6-084 | **Knowledge-service capacity:** 10⁴ obs/s × 20 KB = 200 MB/s ≈ 17.28 TB/day; × 8 claims = 8×10⁴ claims/s; at 50 obs/s per worker → 286 workers at 70%; a 3× ten-minute burst leaves a 12 M backlog | WD2/a §Capacity and the first bottleneck | accepted | Template. Re-base against the E3 "100k docs/s" KE input (A7 F2) → 10× these figures | B2, F2 |
| A6-085 | **"The graph is a data model, not an engine":** construction is mostly joins, grouping and versioned materialization; choose a graph backend only for measured traversal needs | chK §Separate observations; ch90; chQ §Plan queries | accepted | Consistent with A7 F3 (a multi-backend KE query engine) and HD-4 | F1, F5, X3 |
| A6-086 | **Assertion-set replacement within an explicit scope:** an extractor run declares its observation + predicates; it publishes a complete set for that scope (additions + withdrawals) and never withdraws other extractors' fields | chK §Replace assertion sets within an explicit scope | accepted | F2 re-extraction semantics | F2, E2 |
| A6-087 | **Knowledge-chapter failure walkthrough** (9 interventions) + 10 knowledge failure scenarios (old revision after correction, copied directories, false branch merge, source revocation, GPU-saturating migration, mixed G8/G7 read, lost ack, prompt-injected page, misaligned GPU output, consumed-but-not-committed) | chK; WD2/b | accepted | F/E-stream failure sections | F2–F5, E2, E5 |
| A6-088 | **Per-key visibility ledger:** the newest committed revision eligible per logical key in a view; a late revision 8 after withdrawal 9 can store an artifact but never becomes visible; the withdrawal survives compaction and replay; GC respects retained snapshots and rollback windows | chQ §Build immutable indexes and a bounded update layer (failure walkthrough); ch90 | accepted | Implements INV-4 in serving indexes regardless of the base+delta choice | G5, E5, B3 |
| A6-089 | **Immutable base index + bounded delta / recent-update layer,** merged at query time, compacted into a new base that keeps deltas newer than its cut | chQ §Build immutable indexes; p/field §4 | contested | HD-2 leaves base+delta as a G5 internal choice, and no fresh/delta tier is disclosed (A7 F19). Keep it as a G5 option justified from the minutes-level lane, not as the default | G5, G1, G3 |
| A6-090 | **ServingRelease manifest:** opaque release_id → generation + committed epoch + input cut + backend snapshot handles + resolver/embedding/ranker versions + readiness evidence; queries resolve it once and pass it to every backend; backends serve the pinned version or fail; the pointer is a small conditional update | chQ §Define the serving records and API; chQ §Publish compatible versions deliberately; chK §Publish a coherent release | contested | Mechanism accepted **within a stack** (G5 for the web index; F5 for the KE's "consistent snapshot promotion", A7 F3). As one release spanning web-index *and* KE backends it conflicts with HD-1 (separate stacks with their own publication contracts; REQ-A7-06). The cross-stack link is the versioned feed contract (CF-A6-2) | F5, G5, B3, X2 |
| A6-091 | **Ambiguous release-publication retry:** an operation id recorded atomically with the conditional pointer change; never move the pointer backward to "repeat" R101 after R102 | ch90 §Inject a crash at each boundary; WD3/b 6; p/pipe §3 | accepted | G5/F5 publication; same principle as A6-052 | G5, F5 |
| A6-092 | **Freshness-oriented mode:** query independently advancing projections, validate results against current entity revisions and expose lag; unsuitable for reproducible counts | chQ §Publish compatible versions deliberately | accepted | The fast read mode (A6-003). Fits search over the web index | B3, H2 |
| A6-093 | **Vector snapshot pins encoder, quantizer and routing;** an updated vector that moves partition creates a missing-result window unless a recent-update layer is searched alongside it; shared buffers need immutable segment boundaries | chQ §Build immutable indexes (last ¶) | accepted | G3 update protocol; internal | G3, G5 |
| A6-094 | **Final-hydration visibility check** removes stale positives but cannot find new matches; new-match recall still depends on indexing lag | chQ §Build immutable indexes | accepted | H2 hydration node (REQ-A4-03 content-store edge) | H2, G5, E5 |
| A6-095 | **Lexical correctness:** rare-term-first is not exact without safe upper bounds on unseen contributions (WAND / block-max); document sharding by default, term sharding for specialized workloads; codec decode cost vs bytes; 32-bit offsets limit buffer growth | chQ §Lexical retrieval; p/field §2–3 | accepted | Exa's BM25 internals stay reference-product comparison only (A4 F5). The mechanics are E4 for G1 to re-fetch | G1 |
| A6-096 | **Vector arithmetic:** 768 × fp32 = 3,072 B → 3.07 TB per 10⁹; 4096 × fp16 = 8,192 B vs 256-bit binary = 32 B (×256 = ×16 dimensions × ×16 bits); totals exclude ids, routing, filters, replicas and rerank vectors; chunks multiply | ch02 §capacity argument; chQ §Semantic retrieval; ch90; WD4/a | accepted | HD-9 caveat: prefix truncation is valid only for an off-the-shelf model trained for Matryoshka use (p/field §5). Re-base at Q-23: 10¹¹ × 32 B = 3.2 TB codes; 10¹¹ × 3,072 B = 307 TB fp32 | B2, G2, G3 |
| A6-097 | **Asymmetric scoring illustration** (q = [10, 0.1] vs binary A = [1,−1], B = [−1,1] → 9.9 vs −9.9) | chQ §Semantic retrieval | accepted | Explanatory material for G3 (explains float-query × binary-doc). Not a spec requirement (Q-5) | G3 |
| A6-098 | **Retrieval cascade as separate budgets:** partitions visited, vectors scored, candidates retained, candidates reranked; a reranker cannot recover a first-stage miss; ANN alternatives (flat / HNSW / IVF / IVF-PQ / disk-resident) with their costs | chQ §Semantic retrieval; p/field §5; prior corpus | accepted | G3/H3/H4 structure. Faiss formulas are E4 LEAD | G3, H3, H4 |
| A6-099 | **Filtered ANN planning:** estimate eligible cardinality → exact scan of a small eligible subset / filter-aware traversal / adaptive widening within budget; k ÷ selectivity is only a heuristic; disclose any shortfall; post-filtering stays a defence | chQ §Filtering is part of retrieval planning; WD4/a §Selective filters; ch02 staged "Search" | accepted | Core G3/G4 mechanism | G3, G4, H3 |
| A6-100 | **Fusion:** the route chooses retrievers (not always both); remove invisible revisions before fusion; RRF Σ 1/(k+rank) with a tunable k (60 is the usual value), ranks start at 1, document id breaks ties; never sum raw BM25 and cosine; candidate budget ≠ final count; trace A,B,C × B,D,A → B,A,D,C | chQ §Fuse candidates; WD4/a §Architecture; WD3/a §Serving; prior corpus | accepted | Consistent with HD-3 and with Canon's RRF example (A4 F3) | H3 |
| A6-101 | **Exact distributed top-k proof conditions:** disjoint complete shards, exact local top-k, one globally comparable score with common statistics, a deterministic tie-breaker, eligibility applied before the local cap. Fails under approximation, reranking, dedup or missing shards | chQ §Fuse candidates; ch90; p/field §3; prior corpus | accepted | G5/H3 merge semantics | G5, H3 |
| A6-102 | **Multi-chunk documents:** define chunk→document score aggregation, cap per-document concentration, return the exact supporting chunk, dedupe and paginate by document id | chQ §Fuse candidates (last ¶) | accepted | H3/H5 passage policy | H3, H5 |
| A6-103 | **Context budgeting:** select complementary evidence across the result set under one token budget; citations stay bound to original revisions and spans through concatenation; cap input work and propagate the deadline; a fallback for when the selector is unavailable; cache key = query + ordered candidate revisions + model/policy + budget | chQ §Budget the context returned to an agent; p/code §Review | accepted | Consistent with Dynamic Highlights as per-request cross-document inference (REQ-A4-02). Cache rules are ours | H5, I1, I5 |
| A6-104 | **KE query planning:** the NL parser proposes a typed plan, validated against the schema (no invented relations); cost-based physical planning from statistics (types, predicate distributions, degree, correlation); adjacency projections by subject and object; high-degree fan-out limits; exact enumeration never caps silently; geo as a two-stage candidate+exact test; temporal relationship intervals | chQ §Plan queries over entities and relationships; p/kg §5 | accepted | Gives F5 its logical-plan layer. The 100 vs 20,000 starting-set example is reusable | F5, G4 |
| A6-105 | **Stable pagination:** the cursor binds query fingerprint, tenant/auth scope, release_id, ranking config, deterministic order and expiry, and resumes after the last sort tuple; nondeterministic ranking → freeze a bounded ranked id list for the TTL (100 × 32 B; 60k lists/min ≈ 192 MB); exports are durable jobs; an expired snapshot forces an explicit restart, never a silent move to newest | chQ §Make pagination stable and bounded; WD4/a §API; WD3/a §Contracts; WD2/a §Backfills | accepted | Required for the KE query engine ("stable pagination across versions", A7 F3). For public Search it is extension-only (no pagination, A3) | F5, B1, H2 |
| A6-106 | **Interactive latency envelope:** 2,000 average / 10,000 peak QPS; p95 ≤ 500 ms, p99 ≤ 1 s; 32 shards → 64k/320k shard RPC/s; illustrative split 60 encode / 150 retrieve / 150 rerank+hydrate / 40 coordination / 100 slack; 0.99¹⁰⁰ ≈ 36.6% (all 100 shards on time) | chQ §Engineer for latency tails and mixed workloads; ch02 §Workload | contested | The method is accepted (critical path vs aggregate work; stage p99s do not add). The numbers are superseded: Q-23 sets 10³–10⁴ sustained QPS, and B1 sets per-tier budgets for lite/auto/deep-lite/deep with a quantile and measurement point (REQ-A4-10) | B2, H2 |
| A6-107 | **Workload isolation and work-aware admission:** classes for interactive search, live content, ingestion, index builds and research jobs; admit on cost units (documents, browser-seconds, tokens, rows, verifications), not request counts; shed load early; maximum queue age for expiring work; degraded modes must still meet the contract | chQ §Engineer for latency tails; ch90 §Choose authoritative state and isolate workloads; ch02 staged "Operations" | accepted | Supports HD-7 isolation and J1 quotas | H2, I4, J1, K2 |
| A6-108 | **Cache identity:** normalized query + filters + tenant/auth scope + release + model versions + locale; a TTL is not a withdrawal mechanism; global caches without auth-aware keys leak across tenants; avoid raw queries in traces | chQ §Engineer for latency tails (last ¶); WD4/b "Cache leakage"; p/field §7 | accepted | Needed for ZDR and tenancy (J2) | H2, J2, K3 |
| A6-109 | **Retry amplification:** 3 attempts at each of 5 layers → 243; one layer owns retry, the others return classified errors; hedging capped and disabled under saturation; jittered backoff | ch90 §Retry within a budget and an idempotency boundary; chQ §Engineer for latency tails; prior corpus | accepted | H2/K2 reliability rules | H2, K2 |
| A6-110 | **Request-DAG executor ownership:** typed nodes behind one executor that owns scheduling, budgets, cancellation and tracing; all remote calls go through it; three lifecycles (request graph / derived-data materialization / durable job) with different recovery duties | chQ §Orchestrate the request graph correctly; ch01 §Two execution graphs; p/field §6 | accepted | HD-5 (Canon confirms the shape, A4 F7). The lifecycle split informs H2 vs E2 vs I4 boundaries | H2, I4, E2 |
| A6-111 | **Shared-dependency cancellation:** reference-counted consumer interests; abort only on the last release or root cancellation; evict failed or aborted attempts so later demand starts fresh; an identity check stops old cleanup from deleting a replacement; a local abort ≠ the remote work stopping (`acquireNode` sketch) | chQ §Orchestrate (code + figure guidance); ch90; prior corpus; WD4/b | accepted | Concrete H2 protocol consistent with Canon's cascading cancellation + memoization (A4 F7) | H2 |
| A6-112 | **"Batch lakehouse writes" as the scale step;** multiple engines (Spark + lakehouse for vendor normalization and ER joins; a separate enrichment path; Flink optional) | ch02 §Build a practical first version; chK §Choose technologies; ch90 §Choose a stack | contested | HD-2: one engine for streaming appends *and* column backfills on the same versioned tables, streaming by default (A7 F15). The KE substrate is unknown (CF-001), so Spark/lakehouse remains an X3 alternative for the KE, not a default | E2, E4, X3 |
| A6-113 | **Exa-oriented reference stack** (S3 + Lance fragments, SQS-style delivery, K8s CPU/GPU workers, a commit service, custom compact lexical/vector serving, a Canon-like DAG; PostgreSQL for job and release pointers) presented as the large-scale reference design | ch02 §reference architecture ¶3; ch90 §Choose a stack (table); DEC D6 | rejected | As a normative choice: Q-5 (Exa internals are compared alternatives), Q-7 (language-neutral until X3) and HD-4 (contract level first). Kept as a reference-product "How Exa appears to do it" note (citing A4 rows) and as X3 candidates | X3 (options), reference-product notes |
| A6-114 | **"Technologies don't promise":** S3 is object-level only; a PostgreSQL SELECT-then-write is not a CAS; Kafka orders per partition only; an SQS visibility timeout ≠ ownership; a Lance schema change can conflict with appends; a lakehouse commit does not coordinate serving engines; an ANN library ≠ a service | ch90 §Know what each technology does not promise; ch01 §Lance, LanceDB, S3 | accepted | X3 evaluation checklist. Each upstream doc is E4 LEAD for X3/E1 to re-fetch | X3, E1, E4 |
| A6-115 | **Missing-result trace:** absent from corpus / not admitted / not fetched / misextracted / misresolved / unindexed / filtered (with field revision + plan node) / candidate omission (absent-from-index vs ANN miss) / dedup / ranked out / content failure | ch90 §Observe the path from a source to an answer; chQ §Evaluate correctness; WD4/a §Data relationships | accepted | Directly answers "why did URL X disappear?" in K2's row text | K2, H2 |
| A6-116 | **Retrieval evaluation discipline:** judged query slices (exact names, rare terms, fresh events, multilingual, geo, selective combinations); recall@k, nDCG, filter correctness; ANN recall vs exact on held-out sets; LLM judges calibrated; groundedness separate from correctness; shadow on retained snapshots; critical-slice guardrails block an aggregate win | chQ §Evaluate correctness and relevance separately; p/field §8; WD3/b 5; WD4/b "Missing good URL"; prior corpus | accepted | Consistent with REQ-A4-08 (separate groundedness, completeness) | K1, H4 |
| A6-117 | **Operational correctness test list:** duplicate replay; out-of-order update vs tombstone; promotion with one backend unready; cursor reuse after compaction; an abandoned shared dependency; worker failure after a paid request; tenant budget exhaustion under concurrency | chQ §Evaluate correctness (last ¶) | accepted | X4 test strategy and K2 drills | X4, K2 |
| A6-118 | **Verified-entity job records:** SearchJob (tenant, idempotency key, spec versions, corpus policy, `starting_release_id`, deadline, cost budget, lease generation, counts, stop reason) · CandidateTask (stage, spec version, attempt, lease generation, reserved/settled cost) · VerifiedItem (entity + identity revision, criteria results, evidence, enrichment, result revision, first-seen sequence); open-web additions recorded separately from the pinned start | chQ §Run a verified entity search as a durable job; VAL RQ01 | accepted | I3/I4 data model. The pinned release is KE-stack scoped (A6-090) | I3, I4 |
| A6-119 | **Durable job correctness:** a unique (tenant, idempotency key) at creation; unique candidate-task identity; lease-generation-fenced commits; nondeterministic model results persisted as artifacts; progress events through an outbox; a unique (job, entity, criteria version) for items | chQ §Run a verified entity search; prior corpus | accepted | HD-7 internals | I4, I3 |
| A6-120 | **Criteria tri-state** supported / contradicted / unknown with evidence (URL, fetched-at, content hash, passage); enrichment only after acceptance; dedupe against canonical entities with an identity version; a later merge emits versioned corrections, never silent count changes | chQ §Run a verified entity search; prior corpus | accepted | Matches Websets' "yes, no, unclear" evaluations (E2, ch01 table; A3) | I3, F3 |
| A6-121 | **Budget reservations:** reserve a conservative upper bound before every paid call, settle afterwards; bound concurrency and output tokens so the bound means something; cancellation or timeout does not release an *uncertain* reservation; state the possible overshoot | chQ §Run a verified entity search; ch90 §Retry within a budget; prior corpus | accepted | Refines INV-6 (reservation-before-spend; uncertain attempts held). Consistent with Agent API budgets (A3) | I4, K4, B3 |
| A6-122 | **Stop reasons:** target reached / defined candidate scope exhausted / deadline / budget / cancelled / failed; declining yield is a heuristic, not completeness; partial verified results survive budget exhaustion | chQ §Run a verified entity search; prior corpus | accepted | Consistent with the Agent API's explicit stop reasons and Websets' target-count semantics (A3; A4 C33) | I2, I3 |
| A6-123 | **Webhooks and monitors:** at-least-once delivery with stable event ids and a result revision; HMAC over the raw body plus a timestamp replay window; a polling/catch-up endpoint; sequence numbers for order; webhook destinations SSRF-checked; one active run per monitor with a unique slot; a publication-time window is not a change feed (overlap + dedup by stable id); results + seen-set + outbox committed atomically | chQ §Run a verified entity search (last ¶); prior corpus | accepted | I3 Monitors and J1 delivery. Exa's retry schedule is undocumented here (the prior corpus says so) | I3, J1, K3 |
| A6-124 | **Selective verification arithmetic:** 100 matches at 1% acceptance ≈ 10⁴ candidates (an expectation, not a guarantee); cheap selective checks first; reserve before expensive checks; stop with partial results | ch90 | accepted | I3 yield/cost estimation and K4 | I3, K4 |
| A6-125 | **Research jobs isolated from interactive search** ("a large customer creates enough research jobs to starve interactive search") | ch02 staged "Operations"; ch90 §Choose authoritative state | accepted | HD-7. Isolation itself is not disclosed by Exa (A4 HD-7 row) | I4, J1 |
| A6-126 | **Code-context checks:** strict vs best-effort version; complementary evidence instead of 50 near-duplicates; an exact-identifier lexical path; wrong-version / no-context / irrelevant-context negative controls; 4 chunks/doc × 768 fp32 at 10⁸ docs = 1.2288 TB | p/code; WD4/b "Context duplication"; prior corpus | accepted | `/context` is deprecated (§3.1.1), so this becomes a query-class and corpus-selection concern in I5/H5, not an endpoint | I5, H5 |
| A6-127 | **Two lineages:** data lineage (observations → artifacts → assertions → decisions → revisions → projections) outlives any process; execution traces explain one attempt; link durable jobs across traces by job and artifact ids; sample traces but keep full lineage | ch90 §Observe the path from a source to an answer | accepted | K2 observability model, INV-5 | K2, B3 |
| A6-128 | **Quality and availability are separate objectives,** with per-plane quality metrics (acquisition yield; extraction fidelity; false merge/split; cluster purity; unknown/disputed rates; retrieval recall); held-out by source/template/entity/time; compare to a frozen reference at the same input cut, then canary | ch90 §Measure quality and availability independently; chK §Evaluate; p/kg §7 | accepted | K1/F6 gates. The frozen-cut comparison uses Snapshot-style reproducibility (A4 F13) | K1, F6 |
| A6-129 | **Removal semantics:** withdrawal / noindex / correction / administrative removal have different scopes; a deny record is enforced at candidate hydration, cache delivery and evidence access; completion = gateways acknowledge the revocation epoch; capability URLs limit immediacy; replay and restored backups consult revocation state; retention windows per artifact class; verified deletion | ch90 §Protect removal semantics across replay and snapshots; WD3/a §Write | accepted | INV-4 made concrete. Also covers REQ-A4-04 (removal on Snapshot reads) | E5, K3, B3, G5 |
| A6-130 | **Regional and control-plane recovery:** one fenced owner + a recovery position before mutations resume; serve a declared older release meanwhile; RPO/RTO stated; zero acknowledged-data loss needs remote durability before ack; drills cover metadata restore, outbox replay, projection rebuild and release recovery; apply current revocations before serving | ch90 §Recover from regional and control-plane failures | accepted | HD-10 failover; feeds K2 | K2, B3 |
| A6-131 | **Quantile aggregation:** never average shard p95s (worked counterexample: 10 ms true vs 505 / 29.4 ms averaged); merge compatible histograms or sketches; rank error ≠ value error; windowed expiry | prior corpus | accepted | K2 metrics | K2 |
| A6-132 | **Correctness-depth checklist** (`DEC` D10): outbox boundaries, attempt-generation selection, transformation-target fences, reversible merges, temporal assertions, publication receipts, retained backend views, tombstones, removal overrides, cancellation/budget ownership | DEC D10 | accepted | X2 reconciliation checklist and O4 adversarial-review checklist | X2, O4 |
| A6-133 | **Prior open questions 1–9** (KE substrate; Scylla vs Dynamo; committer identity; change journaling; KE schemas; Canon recovery; current retrieval paths; browser fleet; SLO populations) | OQ 1–9 | accepted | Already mapped to OQ-001…006 and rows A4, A7, E2, E4, G3, H2 (`02_A1` F4). A ready "unknown, not absent" checklist | A4 (done), E2, E4, G3, H2, C5 |
| A6-134 | **Four-plane "one versioned knowledge platform" shape:** serving over the same platform; the guide's strict release spans the lexical, vector, entity and geo backends together | ch02 §Separate four responsibilities; chQ intro; chQ §serving records | rejected | Superseded by HD-1 (shared substrate, separate web-index and KE stacks with feed contracts) and §3.2.1 (model-serving plane, evaluation plane, Snapshot and demand edges). The *mechanisms* inside are harvested separately | B2/Y2 (HLD v1), X2 |
| A6-135 | **Design point:** 10⁹ hot documents, 10⁸ attempts/day, 10¹¹ only as "expansion"; 2k/10k QPS; 20k entity lookups/s | ch02 §Workload assumptions; WD1–WD4 | rejected | Superseded by Q-23 (10¹¹ served, 10¹²–10¹³ tracked, 10⁹–10¹⁰ processed/day). The arithmetic templates are kept in A6-019/026/027/066/084/096/106; the prior values survive only as a labelled scenario | B2 |
| A6-136 | **Snapshot described as "present retrieval signals can still select and rank candidates"** | ch01 §Public APIs (table); chC §cached and live; chQ §serving records | rejected | Wording superseded. A4 C22 is PARTIAL: current docs say "discovers candidate URLs, then keeps only pages with a stored version at or before `snapshotAsOf`". The semantics (content cutoff ≠ frozen ranking) are retained in A6-032 | B1, reference-product notes |
| A6-137 | *(omitted from the public edition)* | — | contested | — | — |
| A6-138 | *(omitted from the public edition)* | — | accepted | — | — |
| A6-139 | *(omitted from the public edition)* | — | rejected | — | — |
| A6-140 | **Exa-oriented "Places-first" end-to-end scenario** (business locations + parent companies; a billion hot docs; four connected products: search, contents, entity lookup, research jobs) | ch02 | accepted | Kept as the canonical *end-to-end* scenario after re-basing (F7 items 1–3): Agent API instead of research jobs; the entity lookup is KE-internal; Q-23 scale. Q-13 makes place, company and person full-depth verticals | X1 |

**Totals: 140 rows — 127 accepted, 8 contested, 5 rejected.**
- Contested: A6-009, 029, 039, 089, 090, 106, 112, 137.
- Rejected: A6-113, 134, 135, 136, 139.
- Accepted *as templates only*, with the numbers re-based at Q-23 in B2 (REQ-A6-11): A6-019, 026, 027, 066, 084, 096.

## Where our rulings changed the prior design (flags)

| # | Prior-design assumption | Our ruling / evidence | Consequence for reuse | A6 ids |
|---|---|---|---|---|
| 1 | One integrated platform; serving over "the same versioned knowledge platform"; one strict release over lexical + vector + entity + geo | **HD-1** separate web-index and KE stacks on a shared substrate; REQ-A7-06 the KE has its own publication contract | Release manifests instantiated per stack. Cross-stack consistency via versioned feed contracts; a global strict mode only if B3 needs it | 090, 134, 003 |
| 2 | "Batch lakehouse writes" as the scale path; Spark/lakehouse + separate enrichment + optional Flink | **HD-2** one engine for streaming appends + backfills on the same tables; streaming default (A7 F15). CF-001 open for the KE | All correctness protocols carry over. The engine split is contested; X3 decides | 112, 011 |
| 3 | 10⁹ hot docs, 10⁸ fetches/day; 10¹¹ as an extension | **Q-23** Exa scale | Re-base all arithmetic (B2). Prior values become a scenario | 135, 019, 026, 027, 066, 084, 096, 106 |
| 4 | Immutable base + delta indexes as the default update layer | **HD-2** note: G5-internal; A7 F19 "no fresh/delta tier disclosed" | A G5 option justified from the minutes-level lane | 089 |
| 5 | No shared model-serving plane; highlights as a selector only | **§3.2.1**, REQ-A4-01/02, Q-30 self-host | Model-plane isolation is taken from A4. Prior scheduling-by-bottleneck still applies | 065, 103 |
| 6 | No value-tiered served set ("selective retention", "index tiers") | **HD-12** mutually exclusive value tiers; latency tiers are compute tiers | Corpus selection and tier assignment come from D3/G5, not the prior design | 026, 134 |
| 7 | No vertical view shapes; a public entity endpoint | **HD-1** four view shapes; **Q-22** KE produces entity verticals; A3 entities as payloads | Entity lookup is a KE-internal API; verticals reach Search as documents | 009, 140 |
| 8 | Public `/v1/research-jobs`, Search cursors, `require_fresh` | **§3.1.1** Agent API; no Search pagination; `maxAgeHours` | Internal or B1-`extended` fields only | 009, 029, 105 |
| 9 | *(omitted from the public edition)* | — | — | 137 |
| 10 | Exa-oriented stack as the reference design | **Q-5/Q-7/HD-4** | Reference-product comparison + X3 only | 113 |
| 11 | Home-region-only host admission | **A4 F18** region-local user-fetch egress | Reconcile cross-region host budgets | 039 |
| 12 | Two crawler actors in the design discussion; Images as a footnote | **A4 F16** three signed identities | HD-11 note: an image-fetch identity | 038 |
| 13 | No agent write-back (job discoveries recorded only as job-scope additions) | **HD-8** extension tier | The prior design is the read-only baseline. HD-8 builds on A6-118's separately versioned additions | 118 |
| 14 | *Our own* meta-plan §2.3 ("Batch-first versioned columnar platform plus a bounded streaming lane"; "One corpus, many derived views… verticals are views, not stacks") and ledger theses T2 ("One corpus, many derived views") and T3 ("delta index") | **HD-1, HD-2, HD-12** (§3.6.1) and A7 F19 | Stale text the prior design shaped. For the coordinator to amend (CF-A6-1); A6 does not edit it | — |

## Open questions

1. **Cross-stack strict consistency (§Q candidate).** Under HD-1, does any product need a single release spanning the web index and the KE (e.g. a strict cross-stack Websets enumeration), or are per-stack releases plus versioned feed contracts enough? *Hedge:* specify per-stack publication (G5, F5). The feed contract carries `(entity_id, entity_revision, ke_release_id)` on entity pages, so a later cross-stack mode can pin both. *Recommendation:* per-stack only for core tiers; global strict mode as an extension.
2. **Stale planning text (coordinator).** Meta-plan §2.3 rows "Batch vs streaming" and "Generic vs vertical", and ledger theses T2 and T3, still state the superseded "batch-first + fresh lane" and "one corpus, many derived views" stances. They should be amended to HD-1/HD-2/HD-12 wording (CF-A6-1). Workers must not edit them.
3. **Public stable pagination and entity lookup (B1).** Do we expose KE-style cursors or an entity-lookup endpoint as `extended` fields of the clone (an extension tier), or keep them internal? *Default:* internal to the KE query engine, with typed `entities` payloads in Search as Exa does.
4. **Cross-region host budgets (C4/C6).** How does region-local user-fetch egress (A4 F18) share an origin's budget with the home-region admission authority? *Hedge:* per-region sub-budgets leased from the home authority with bounded overshoot (A6-022's permit model).
5. *(omitted from the public edition)* Closed by Q-43(b).

## Spec requirements emitted

1. **REQ-A6-01 (MUST)** Every spec or plane-note use of a harvested prior-design item cites its A6 id and is labelled PROPOSED (E5). None is attributed to Exa. *Acceptance:* a lint over notes and the spec finds no A6-derived mechanism with an E1 label or without an A6 id.
2. **REQ-A6-02 (MUST)** Derived-artifact commitment and activation are separate operations. Activation is guarded in one conditional boundary by the desired generation, the definition digest and the input/source revision. Rollback advances the desired generation. *Acceptance:* E2 includes tests showing (i) a late E4 result after E5 is desired is retained but not activated; (ii) a rollback to E4's definition under a new generation does not admit the abandoned E4 in-flight work (A6-057, A6-058).
3. **REQ-A6-03 (MUST)** A per-representation acquisition generation is reserved before dispatch. Every completed observation is appended to history. The head advances only by compare-and-swap on an admissible observation with a greater generation. *Acceptance:* the C4 tests cover concurrent generations 41/42 with either order of completion and failure (A6-015).
4. **REQ-A6-04 (MUST)** Origin budgets are enforced at the egress boundary per logical HTTP request, including redirects and subresources, with stale-epoch rejection. The design states its bound on overshoot during failover. *Acceptance:* the C4 spec names the enforcement point, the permit semantics and the bound P. A zombie-worker test sends no new request under an old epoch (A6-022, A6-023).
5. **REQ-A6-05 (MUST)** Each serving stack has its own publication manifest protocol: the web-index release (G5) and KE snapshot promotion (F5). Each has a conditional pointer update with an operation id and readiness evidence at an admissible cut. Cross-stack linkage is a versioned feed contract, not a global transaction. *Acceptance:* X2 shows two publication protocols and the feed contract's version fields (A6-090, A6-091; HD-1).
6. **REQ-A6-06 (MUST)** Visibility/tombstone state per logical key survives compaction and the replay horizon. The current removal policy overrides every pinned, historical (Snapshot) and cached read. *Acceptance:* tests show (i) a delayed revision-8 event after revision-9 withdrawal stays invisible after compaction; (ii) a removed URL is absent from a pinned-cursor page and a snapshot read (A6-088, A6-129; REQ-A4-04).
7. **REQ-A6-07 (MUST)** Strict publication requires an output-complete watermark at an admissible cut. An input-consumed watermark is never sufficient. *Acceptance:* E5/G5 readiness manifests carry per-view output-complete positions, and a test with a delayed sink blocks promotion (A6-067).
8. **REQ-A6-08 (MUST)** KE query and Websets criteria use open-world, three-valued semantics: supported / contradicted / unknown. Absence counts as false only under a declared closed-world scope. *Acceptance:* the F5 operator semantics and the I3 criterion schema define unknown, and a "no funding" test returns unknown (A6-082, A6-120).
9. **REQ-A6-09 (MUST)** Every paid external call (LLM, render, fetch on behalf of a job) is preceded by a budget reservation and followed by settlement. Uncertain attempts keep their reservation until reconciled. *Acceptance:* the I4 test shows two concurrent workers cannot overspend a $1 remainder, and a timed-out call does not free its reservation (A6-121).
10. **REQ-A6-10 (MUST)** The request runtime implements shared-dependency cancellation ownership: reference-counted interests, abort only on the last release or root cancellation, and eviction of failed or aborted attempts. *Acceptance:* the H2 test cancels one of two branches sharing a query embedding, and the other branch completes (A6-111).
11. **REQ-A6-11 (SHOULD)** B2 re-derives every harvested arithmetic template at Q-23 scale, labelled E5, keeping prior values only as a named scenario. The templates are frontier bytes, refresh feasibility, render concurrency, backfill hours, KE ingest, vector bytes and shard fan-out. *Acceptance:* the B2 worksheet has a row per A6 template id (A6-019, 026, 027, 066, 084, 096, 106).
12. **REQ-A6-12 (SHOULD)** *(omitted from the public edition)*
13. **REQ-A6-13 (SHOULD)** The test strategy includes a schedule-independence property harness. It replays the same authoritative inputs with duplicates, reordering, delays, missing partitions and worker failures, and asserts the same final semantic state with no stale overwrite or resurrection. *Acceptance:* X4 names the harness and its properties (A6-071, A6-117).

## Register deltas

- **Sources** (all local reads; E5 prior design unless stated; retrieved 2026-11-29T20:38:22Z; status read):
  - S-A6-01 · Guide ch. 00 orientation · prior design · all planes · E5 · 2026-11-28 · prior private research corpus (not redistributed) · read
  - S-A6-02 · Guide ch. 01 public architecture (§§ two execution graphs → end) · prior design · all · E5 · 2026-11-28 · prior private research corpus (not redistributed) · read
  - S-A6-03 · Guide ch. 02 foundations (base scenario, 12 staged extensions, workload, architecture) · prior design · all · E5 · 2026-11-28 · prior private research corpus (not redistributed) · read
  - S-A6-04 · Guide crawl chapter · prior design · acquisition · E5 · 2026-11-28/29 · prior private research corpus (not redistributed) · read
  - S-A6-05 · Guide knowledge chapter · prior design · data platform + KE · E5 · 2026-11-28 · prior private research corpus (not redistributed) · read
  - S-A6-06 · Guide query chapter · prior design · indexing, serving, agentic · E5 · 2026-11-28 · prior private research corpus (not redistributed) · read
  - S-A6-07 · Guide ch. 90 operations (walkthrough, stack) · prior design · all · E5 · 2026-11-28 · prior private research corpus (not redistributed) · read
  - S-A6-08 · Prior design decision log D1–D10 and open questions 1–10 · prior design memory · all · E5 · 2026-11-28 · prior private research corpus (not redistributed) · read
  - S-A6-09 · Prior design reviews (R01, RQ01) · prior review · all · E5 · 2026-11-29 · prior private research corpus (not redistributed) · read
  - S-A6-10 · DX01–DX13 suggested guide changes · prior review · data platform · E5 · 2026-11-28 · prior private research corpus (not redistributed) · read
  - S-A6-11 · Polite-fresh-crawler design (scope, design, failure analysis) · worked design · acquisition · E5 · 2026-11 · prior private research corpus (not redistributed) · read
  - S-A6-12 · Web-to-knowledge-graph design (same set) · worked design · KE · E5 · 2026-11 · prior private research corpus (not redistributed) · read
  - S-A6-13 · Fresh-document-search design (same set) · worked design · indexing/serving · E5 · 2026-11 · prior private research corpus (not redistributed) · read
  - S-A6-14 · Hybrid-search-serving design (same set) · worked design · retrieval/serving · E5 · 2026-11 · prior private research corpus (not redistributed) · read
  - S-A6-15 · *(omitted from the public edition)*
  - S-A6-16 · Topic notes (data pipeline, knowledge engine, code context) · prior design · all · E5 · 2026-11 · prior private research corpus (not redistributed) · read
  - S-A6-17 · Package integration review · prior review · all · E5 · 2026-11-28 · prior private research corpus (not redistributed) · read
  - S-A6-18 · *(omitted from the public edition)*
- **Claims** (about the corpus; E5; VERIFIED by local read):
  - CL-A6-1 · The imported prior design contains one reference design with 12 staged extensions, and 4 worked designs · corpus · 2026-11-28 · S-A6-03/07/11–17
  - CL-A6-2 · The prior design's strict `ServingRelease` spans lexical, vector, entity and geo backends in one token (pre-HD-1 shape) · corpus · S-A6-06
  - CL-A6-3 · The prior design point is 10⁹ hot docs / 10⁸ attempts/day, with 10¹¹ as an expansion scenario · corpus · S-A6-03
  - CL-A6-4 · The prior Contents fact table matches 03_A3 F14/F15 (maxAgeHours semantics, 1–100 URLs, 10 s / 90 s live-crawl timeout) · corpus vs A3 · S-A6-04
- **Glossary:**
  - *acquisition generation*: a monotone per-(URL, profile) attempt order reserved before dispatch; selects the head, never real-world time.
  - *representation head*: the selected current observation for a representation.
  - *desired generation*: a non-reused control-plane fencing token for a processing target.
  - *materialization vs activation*: an artifact committed under its key vs promoted to current.
  - *admissible cut*: an input cut containing whole transactions and closed over dependencies.
  - *input-consumed vs output-complete watermark*.
  - *release manifest / ServingRelease*: a per-stack pinned set of backend handles.
  - *visibility ledger*: the newest eligible revision per logical key.
  - *egress permit*: single-use, attempt-bound admission to send one request.
  - *bounded overshoot (P)*.
  - *assembly record*: a fragment backfill coverage record.
  - *provenance group*: correlated sources that count as one witness.
  - *open-world semantics*.
  - *candidate-limited ranker*.
- **Contracts** (proposed, for X2):
  - CT-A6-1 `ObservationCommitted` / `HeadAdvanced` (acquisition → data platform; at-least-once; dedup by observation id);
  - CT-A6-2 `EntityRevisionCommitted(entity, prev, new, changed_fields)` (KE construction → KE query engine and the entity-page feed into the web index; ordered per entity);
  - CT-A6-3 per-stack `ReleasePublished(release_id, generation, epoch, input_cut, handles, versions, readiness)` with operation-id idempotency;
  - CT-A6-4 the entity-page feed carries `(entity_id, entity_revision, ke_release_id)` for future cross-stack pinning (OQ 1).
- **Invariants** (proposed or refined):
  - INV-A6-a **Stale-generation fence:** no activation, head advance or publication by work carrying a superseded generation (refines INV-2/INV-3).
  - INV-A6-b **Materialization ≠ activation:** a committed artifact is visible only through a guarded activation.
  - INV-A6-c **Open world:** unknown ≠ false, except under a declared closed-world scope.
  - INV-A6-d **Egress authority:** politeness is enforced where requests leave, not where state is written.
  - INV-A6-e **Readiness = output-complete at an admissible cut** (refines INV-3).
  - **Refine INV-4:** current removal overrides pinned, historical and cached reads, and survives compaction and replay.
  - **Refine INV-6:** reserve before spending; uncertain external attempts keep their reservation until reconciled.
- **Conflicts:**
  - CF-A6-1 Meta-plan §2.3 rows "Batch vs streaming" and "Generic vs vertical", and ledger theses T2 and T3, contradict HD-1, HD-2 and HD-12 as agreed in §3.6.1 (stale text; coordinator).
  - CF-A6-2 The prior single cross-stack `ServingRelease` vs HD-1 / REQ-A7-06 (resolved in favour of per-stack releases; OQ 1 asks whether a global strict mode is needed).
  - CF-A6-3 The prior 10⁹ design point vs Q-23 (resolved by Q-23).
  - CF-A6-4 Prior public interfaces (`/v1/entities`, `/v1/research-jobs`, Search cursors) vs A3/§3.1.1 contracts (B1 decides fidelity).
  - CF-A6-5 Home-region host admission (prior) vs region-local user-fetch egress (A4 F18); C4/C6 must reconcile.
  - CF-A6-6 The prior multi-engine data platform vs HD-2's single engine (X3; CF-001 remains for the KE).
  - CF-A6-7 *(omitted from the public edition)*
- **Open questions:** OQ 1 (cross-stack strict mode, §Q candidate), OQ 3 (public cursor and entity-lookup fidelity → B1), OQ 4 (cross-region host budgets → C4/C6), OQ 5 (closed by Q-43(b)).
- **Risks:**
  - RK-A6-1 **Laundering E5 protocols as Exa facts** in reference-product notes. *Mitigation:* REQ-A6-01.
  - RK-A6-2 **Anchoring on prior numbers** (10⁹, 2k QPS, 500 ms). *Mitigation:* REQ-A6-11.
  - RK-A6-3 **Over-engineering:** importing the strongest prior protocol (global strict release, retained cursors) into every surface. The prior design itself warns against this (`p/start`, `package-integration` §What stays optional). *Mitigation:* per-surface read modes (A6-003), with strict modes only where a contract needs them.
- **Design inputs:** the 140 rows of the design-inputs table above, A6-001…A6-140, with their dispositions as written in the table.
