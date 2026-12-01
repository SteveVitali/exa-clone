# Part III — Architecture: planes, paths, invariants and contracts

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

Part III is the frame every plane Part builds against. It draws the system once (HLD v2), names who owns each box, walks the four paths, and fixes the cross-cutting semantics: identities and clocks, freshness lanes, read sets, publication, feeds, cursors, removal, effects, history and regions. It ends with the two registers the plane Parts cite by id: the invariant register (§III.14) and the contracts map (§III.15).

**How to read it.**
- **Frame rule (Q-38).** HLD v1 (`Y2` §4, §7) is frozen. HLD v2 (`Y13` §4) is HLD v1 plus the ADR-backed deltas of §III.1.2, and nothing else differs. G2 ratified ADR-001 … ADR-073 with amendments (Q-43): ADR-074 removes the EU (Q-43(c)) and ADR-075 re-bases prices and machine shapes on GCP (Q-43(a)), each amending the ADRs it names. ADR-001 … ADR-073 are Accepted (Q-43(e); Q-45(d)), and ADR-074 and ADR-075 were accepted at the review gate (Q-44); round 2's ADR-076 … ADR-079 and the ratification ADR-080 are Accepted at G4 (Q-46, Q-47; Q-47(17); §0.3). An ADR wins over the note it amends.
- **Defines, and cites.** Per PLAN §4, this Part defines identities and clocks (§III.4), lanes (§III.5), read sets and modes (§III.6), the publication protocols (§III.7), the feeds and view shapes (§III.8), removal semantics (§III.10), effects and fencing (§III.11), regions (§III.13), every INV row (§III.14) and every CT row (§III.15). Wire fields stay in Part I (`§I.6.n`), numbers in Appendix H, query classes in §II.4, stages and hooks in Part XV. The implementing components are the plane sections named in each table.
- **Labels.** Mechanisms in this Part are PROPOSED (E5) unless marked DOCUMENTED (an E2 public contract, Part I). Exa comparisons appear only in Appendix F (§F.2), never here (Q-5, Q-14). The system *shape* follows the likely architecture assembled in `01_A7` (Q-21); component internals are first-principles.
- **Numbers.** Every capacity number cites worksheet v4 · price book v2 by line id (`H:<id>`, Appendix H) at the design point unless marked (`73_X13`; ADR-075; REQ-X13-01), so no value here carries a version tag. Consistency parameters are PROPOSED design values from `14_B3` and the ADRs named beside them. The KE's are worksheet v4 lines (DI-205 applied by ADR-079 item 15): `H:ke_mvcc_window_h`, `H:ke_base_interval_h`, `H:ke_base_retention_days`, `H:ke_stall_tolerance_h` and `H:ke_act_wait_s`. The hot binding window, `D_max`, RM1 and RM2 are not worksheet lines.
- **Shape.** Prose and tables, no 13-item skeleton and no reference-product note (PLAN §5).

**The principle, in one line.** There is no global transaction. Correctness comes from immutable observations, versioned derivations, explicit fenced publication per stack, one read set bound per request, read-time removal, and exactly-once effects over at-least-once delivery (`Y2` §7; `14_B3` Verdict).

## §III.1 System shape: HLD v2

**The planes.** HLD v2 has five stacks and the planes that span them:
- **acquisition**, shared by every consumer (§IV.0);
- **the observation layer and the table/dataflow substrate**, shared (§VI.0), with the **shared model-serving plane** inside it (§VI.3);
- **the web-index stack**: build and publication (§VIII.0) and its serving replicas, read by one search surface (§IX.0);
- **the Knowledge Engine stack**: construction, the KE query engine and the live stores (§VII.0);
- **the agentic stack**, which owns no index and calls serving as a tool (§X.0);
- **the platform shell**, kept thin (§XI.0);
- **the cross-cutting planes**: evaluation, observability and reliability, removal and compliance, cost (§XII.0), plus the control registries.

**Why this shape.** It is argued from requirements, and the record of Exa's likely shape is kept apart in Appendix F:
- **One shared substrate, separate serving stacks (HD-1).** The KE reads every processed document, not only the served set, so both stacks consume one observation layer through versioned feed contracts (§III.8). Each serving stack publishes on its own clock (web releases every Δ, KE commits in seconds), because a global cut would make the slower stack stall the faster one (`14_B3` D4, D9). The feed contracts keep both substrate variants buildable (CF-001).
- **A separate KE query engine.** The KE's publication contract (snapshot promotion, ordered live updates, stable pagination) cannot be met by filters over the web index (REQ-A7-06; `01_A7` F3). It holds under either HD-1 option.
- **No claim about Exa's data platform.** Whether Exa shares one data platform between its stacks is unknown (`01_A7` F4, F6), and no rationale in this Part depends on it (REQ-A7-07).
- **A shared model-serving plane with isolated pools (Q-38 C5).** The write path and the read path use one gateway (CT-016) and one class register, with read pools that write work never degrades beyond a bounded reclaim (INV-57; ADR-019).

**Requirements.**

- **REQ-A4-01 (MUST)** `stage: spec` — override: its hook checks the HLD; the system obligation is E3's shared model-serving plane (§VI.3; O4-separation-4). The HLD shows a **model-serving plane** used by the write path and the read path, with workload isolation between ingest backfills and interactive inference. *Acceptance:* §3.2 v0.2 [§III.1] has the box and both edges. B2 sizes interactive GPU capacity for query embedding, rerank and highlights per tier (F6, F8). *(source: `04_A4`; builder E3, §VI.3; ADR-019)*
- **REQ-A7-06 (MUST)** `stage: spec` — override: its hook checks the HLD; the system obligation is F5's KE query engine (§VII.5; O4-separation-4). The knowledge query engine is a separate serving subsystem with its own publication contract (snapshot promotion, ordered live updates, stable pagination) under either HD-1 option. *Acceptance:* the HLD has a separate KE serving box (F3). *(source: `01_A7`; builder F5, §VII.5)*
- **REQ-A7-07 (MUST)** `stage: spec` The HD-1 and HD-2 rationales must not assert that Exa shares or separates its data platform, because this is unknown (F4, F6). *Acceptance:* §Q argues from requirements, and every Exa reference carries an E1 or E3 label. *(source: `01_A7`; ADR-021)*
- **REQ-X2-90 (SHOULD)** `stage: spec` HLD v2 (Y13) applies §7's [§III.1.2] change list, and each change cites its ADR. *Acceptance:* HLD v2's delta table maps every §7 row to a changed HLD line, and no HLD line changes without an ADR. *(source: `59_X2` §7)*

### §III.1.1 The diagram

Each box names its owning ledger rows, and each arrow carries the contract ids of §III.15. Read top-down for the read path and bottom-up for the write path. The cross-cutting planes at the bottom span every box. Changes from HLD v1 carry their ADR (§III.1.2). Numbers are worksheet v4 · price book v2 at the design point (REQ-X13-01); the table after the diagrams gives each line id.

```
  CLIENTS: agents · SDKs (CT-051) · MCP adapter (CT-050, CT-296) · webhook receivers (CT-060)
   ▼ CT-027 /search · CT-029 /contents · CT-030 /findSimilar (C1) · CT-031 /answer · CT-032 /agent/runs · CT-033 /websets
     CT-036/CT-037 monitors (C1) · CT-054 batch (C2) · CT-025 agent monitors (C2) · CT-038 Snapshot (C2) · CT-055 → 410
   ▲ CT-065 read-set token · CT-041 errors · CT-048 warnings + notices · CT-046 lists · CT-047 job events · CT-043 costs
┌─ GATEWAY & PLATFORM SHELL [J1 J2] (thin, Q-4) · edge stages S0–S11 (not build stages; §0.1.9), ADR-041 §3 ─────────────┐
│ S0 request id → S0a geo-block → S1 route (410) → S2 overload gate (sheds once, on H2's admission signal CT-226) →      │
│ S3a/S3 key + deny channel → S4 team standing → S5 parse, profile, data class → S6–S11 admission (GCRA                  │
│ cells, queue before reject), spend leases, metering · one context: CT-290 TenantContext ⊂ CT-287 AdmissionContext      │
│ data-plane keys: active → exposed (spend clamped at once) → revoked at 1 h → deleted (Q-39(b), ADR-040)                │
│ ─▶ CT-043 metering → billing boundary · CT-379 spend/envelope lease broker · CT-018 demand aggregates (no raw query)   │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
┌─ SERVING: one search surface [H1–H5] ────────────────────┐          ┌─ AGENTIC: owns no index [I1–I5] ───────────────┐
│ R1 admit (CT-226) · R2 S0 normalise + FilterSpec, then   │          │ I1 Answer: one synthesis engine + grounding    │
│    exact-repeat result cache (tenant, R, M; ADR-033)     │          │    verifier; alias → tier stage set (ADR-032)  │
│ R3a H2 binds ONE read set {region, R, K_R, E_min, M}:    │          │ I2 Agent runs: controller over ledgers; calls  │
│    per (R, M), h_min per region (ADR-034, ADR-016)       │          │    deep tiers as tools (loops are serving's)   │
│ R3b H1 classify (4-stage cascade) + route, after bind;   │ ◀─tool─  │ I3 Websets (façade over I4) · Monitors · one   │
│    `type` fixes the tier, recommendedTier advisory       │ CT-027   │    collection engine (ADR-046) · envelope =    │
│ R4 ≈ 39 shard RPCs · deadlines · hedge · PARTIAL_RESULTS │ CT-029   │    min(ceiling, key budget, team available),   │
│ H3 lexical ∪ dense over R (incl. fresh L0 segments) ∪    │ per call,│    leased in chunks from J1 (ADR-043)          │
│    entity ∪ geo ∪ live ∪ version → eligibility (deny)    │ own read │ I5 code: a query class + corpus (C1)           │
│    → collapse → fuse → elect → bands → window (ADR-035)  │ set      │ I4 durable runtime: ONE job model CT-047, two  │
│ H4 light 50 → heavy 15 → k; deep-lite / deep = H2        │          │    ledgers, cancel fence, terminal ≤ cancel    │
│    Expand loops, pool-then-rerank (ADR-032, ADR-036)     │          │    + 5 s (ADR-044) · events + replay · CT-060  │
│ H5 one-GET IR record of the INDEXED observation ·        │          │ I4 LLM gateway CT-270 → external / self-hosted │
│    usage gate → ContextPack · highlights (ADR-037)       │          │ I4 citation index CT-376 · HD-8 write-back C3  │
│ Contents: head (RM-C) or live fetch via C6 (RM-L)        │          │                                                │
└──────────────────────────────────────────────────────────┘          └────────────────────────────────────────────────┘
    ▼ CT-066 manifest of R (+ M, router)   ▼ obs_id reads · CT-017   ▼ CT-067/CT-205 at K_R, t_safe(scope)  ▼ CT-070 FC-3
    ▼ CT-071 deny set, every path          ▼ Snapshot (C2, home only) ▼ CT-072 cursor ◀── I3, I4
┌─ WEB-INDEX SERVING [G5 H2] ─┐  ┌─ CONTENT STORE [E1 G5] ───┐  ┌─ KE QUERY ENGINE [F5] ────┐  ┌─ LIVE STORES [F5] ──────┐
│ value tiers T0 · T1 · T2,   │  │ object store + NVMe cache │  │ graph · entity vec · FTS  │  │ view (b), C2            │
│ mutually exclusive (INV-17) │  │ content head: primary     │  │ time-series · geo         │  │ per-key seq order       │
│ lexical · vector · filter   │  │ representation, then W1   │  │ K = (ts, D); K_floor      │  │ applied version         │
│ views + fresh L0 segments   │  │ IR record by one GET      │  │ w per partition-replica   │  │ template render,        │
│ + entity pages (view a)     │  │ version index CT-017      │  │ t_safe(scope)             │  │ no LLM                  │
│ serving directory CT-327    │  │ (Snapshot, C2)            │  │ hot: C0–C2, 9 per replica │  │                         │
│ T2 RAM ≈ 90.0%, alarm 99%   │  │                           │  │ warm: product (NVMe)      │  │                         │
└─────────────────────────────┘  └───────────────────────────┘  └───────────────────────────┘  └─────────────────────────┘
┌─ CORPUS SERVING POOL [§XI.3; J2 G5 H2] (C3; ADR-077) ──────────────────────────────────────────────────────────────────┐
│ a segment set per tenant corpus, beside the public shards (never in CT-066); fed by home intake CT-392 →               │
│ corpus builder → CT-393 TenantCorpusManifest per corpus; bound per corpus as TC in the read set; deletes via the       │
│ CT-394 tombstone log; separate RRF inputs with reserved slots in H3 (rank fusion, one-way statistics)                  │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
    ▲ CT-066 publish P1–P7 · CT-075 activation · segments replicated to regions (ADR-015)  ▲ CT-069 FC-2 · CT-207/208 FC-4
┌─ SHARED MODEL-SERVING PLANE, GPU [E3, Q-38 C5] · gateway CT-016 · model sets CT-144 · off-the-shelf only (HD-9) ───────┐
│ class register: origin (fresh > refresh > discovery > dual-write > repair > backfill > shadow) × resource stage        │
│ (embed · extract · classify · doc-model · resolve); fitted scalars are configuration, never weights (ADR-019, ADR-060) │
│ read pool (primary + us-east4): Q 6 · H 180 · L 111 · V 36 · archive 2 = 335 GPUs ◀── H1 · H4 · H5 · I1                │
│ write pool, home region: EMB 222 · EXT 195 · CLS 17 · resolve 14 → 448 provisioned at C0 ◀── D · E · F · G2 (bulk)     │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
┌─ WEB-INDEX BUILD & PUBLICATION [D3 G1–G5] ───────────────┐  ┌─ KNOWLEDGE ENGINE CONSTRUCTION [F1–F4, F5 commit, F6] ───┐
│ D3 selection on the streaming path (CT-122), dedup,      │  │ F2 claim extraction (selective) + vendor ingest          │
│    value-tier plan CT-125                                │  │    (FC-1 inbound contract, ADR-031)                      │
│ G1 lexical · G2 embeddings · G3 vectors · G4 filters     │  │ F3 entity resolution, reversible (verifier on the        │
│ G5 release every Δ ≈ 60 s: one manifest over every       │  │    `resolve` stage) · F4 truth discovery                 │
│    tier, view, component; per-document agreement;        │  │ F1 claim → statement → entity revision, bitemporal       │
│    model set(s) M; router release; ke_cut = (ts, D);     │  │ F5 commit oracle · one watermark per partition-          │
│    fenced, forward-only registry; segment store,         │  │    replica · t_safe(scope) · promotion CT-205/206        │
│    compaction, pin replay, membership log (ADR-015)      │  │ KE lanes L8 → (L9) → L10 → L6 (→ L7) (ADR-059)           │
│ G5 entity-page renderer: FC-2 → CT-378 → synthetic       │  │ F6 knowledge-quality evaluation → K1 gates               │
│    observation, source_class = ke (ADR-026)              │  │                                                          │
└──────────────────────────────────────────────────────────┘  └──────────────────────────────────────────────────────────┘
    ▲ document-table cut V_n · derived columns · verdicts     ▲ CT-068 FC-1 docs → KE (every processed doc, pre-selection)
┌─ ONE TABLE / DATAFLOW SUBSTRATE [E1 E2 E4 E5; D1 D2] · HD-2: versioned tables are truth, queues carry pointers ────────┐
│ E2 DAG (CT-134): parse → extract → classify → select (hop H3b, ADR-010) → embed admitted rows only → passages, feature │
│ node kinds and stage groups · binding states · one backpressure law (ADR-011) · one engine for appends and backfills   │
│ E4 edges: doorbells CT-149 · keyed feeds CT-150 · outbox CT-153 · outlinks → C1 · link graph · robots directives       │
│ · FC-1 withdraw(basis) emitter (ADR-010; ADR-049 §6–§7) · E5 migrations CT-157 · purges · copy-class registry CT-161   │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
    ▲ CT-074 ObservationCommitted (pointers + keys)      ▲ vendor deliveries, live-feed events → KE directly (REQ-A7-01)
┌─ OBSERVATION LAYER [E1] · immutable (INV-1) · one clock per source ────────────────────────────────────────────────────┐
│ crawl history (1.99×10¹² rows of every kind; 180-day retention) · vendor delivery manifests · live-feed event logs     │
│ P-OBS: create-only pack record (or a pointer observation on head-digest equality) → metadata in one fenced shard       │
│ commit whose version log is the outbox → ack (ADR-001 D3) · a render is its own observation · SHA-256 of decoded body  │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
    ▲ crawler observations   ▲ C6 write-back: 8-condition predicate, home-region execution, ZDR writes nothing (ADR-002)
┌─ ACQUISITION, shared [C1–C6] ──────────────────────────────────────────────────────────────────────────────────────────┐
│ C1 frontier (2×10¹² tracked URLs; drops entity-host URLs, ADR-073 §1) · C2 refresh portfolio; tier periods = envelopes │
│ C3 politeness: robots never more permissive than `*` (Q-39(a), ADR-003) · C4 fetch fleet (9.94×10⁹ attempts/d)         │
│ C5 render fleet (12% of fetches) · C6 user-fetch identity (HD-11): live fetch; maxAgeHours 0 ⇒ t_fetch ≥ t_req − 60 s  │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
    ▲ web · sitemaps/feeds    ▲ vendor datasets, APIs    ▲ live feeds (flight-like)    partner DBs → Agent tools only (C2)
  SOURCES

┌─ CROSS-CUTTING PLANES (span every box above) ──────────────────────────────────────────────────────────────────────────┐
│ K3 removal service: state in a cross-region quorum (2 home + 2 us-east4 + witness voter); heartbeat = freshness proof  │
│    (ADR-048) · CT-071 deny epoch ──▶ every enforcement point, before top-k and at hydration · field-level filter on    │
│    CT-378 support_sources, whole-page fallback · copy classes incl. 31–34 (ADR-049) · fail closed on heartbeat age     │
│ K1 evaluation: per-slice release gates (CT-345), T2-served stratum, recall floor 0.90 (Q-39(c), ADR-014) · F6 feeds it │
│ K2 observability: lane registry v2 (ADR-059), SLOs CT-352, drills CT-360, coordination CT-358 · K4 price book CT-372   │
│ control: release registry (G5) · model registry, sets (E3) · budget ledger (I4) · lease broker (J1) · worksheet CT-064 │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

The same shape in Mermaid. Arrows point from a box to what it reads from or is built from; dotted arrows are cross-cutting enforcement.

```mermaid
flowchart TD
    CL["Clients: agents, SDKs, MCP adapter, webhook receivers"]
    subgraph SHELL["Gateway and platform shell: J1, J2"]
        GW["Edge S0 to S11: request id, key and deny channel, team standing, parse, admission, spend leases, metering"]
    end
    subgraph SERVE["Serving: one search surface, H1 to H5"]
        H2["H2 admit, result cache, bind one read set per R and M"]
        H1["H1 classify and route after bind; type fixes the tier"]
        H3["H3 generators, eligibility with deny, collapse, fuse"]
        H4["H4 light then heavy rerank; deep loops in serving"]
        H5["H5 hydrate the indexed observation; usage gate; ContextPack"]
    end
    subgraph AGENT["Agentic products: own no index"]
        I13["I1 Answer, I2 Agent, I3 Websets and Monitors, I5 code"]
        I4["I4 durable runtime: one job model, two ledgers, cancel fence; LLM gateway"]
    end
    subgraph STORES["Read-side stores"]
        WIS["Web-index serving: tiers T0, T1, T2; directory"]
        CS["Content store and version index"]
        KEQ["KE query engine: K = ts and D, t_safe of scope; product warm tier"]
        LS["Live stores, C2"]
        CP["Corpus serving pool, C3: a segment set per tenant corpus, bound as TC"]
    end
    MP["Shared model-serving plane E3: gateway CT-016, model sets, read and write pools"]
    subgraph BUILD["Build and construction"]
        PUB["Web-index build and publication: D3 selection, G1 to G5, release every 60 s"]
        REN["G5 entity-page renderer CT-378"]
        KEC["KE construction: F2 claims, F3 resolution, F4 truth, F5 commit, F6 quality"]
    end
    SUB["Table and dataflow substrate: E2 DAG, E4 edges, E5 migrations and purges"]
    OBS["Observation layer E1: immutable, P-OBS create-only packs"]
    ACQ["Acquisition C1 to C6: frontier, scheduling, politeness, fetch, render, live fetch"]
    SRC["Sources: web, sitemaps, vendors, live feeds"]
    subgraph XC["Cross-cutting planes"]
        K3["K3 removal: cross-region quorum, deny epoch CT-071"]
        K1["K1 evaluation gates CT-345"]
        K2["K2 observability, lanes, drills, coordination CT-358"]
        K4["K4 price book and unit costs"]
    end

    CL -->|"CT-027, CT-029, CT-031, CT-032, CT-033"| GW
    GW -->|"CT-287 AdmissionContext"| H2
    GW -->|"CT-287, CT-379 leases"| I4
    H2 --> H1
    H1 -->|"CT-062 plan"| H3
    H3 --> H4
    H4 --> H5
    I13 --> I4
    I4 -->|"tool calls, own read set"| H2
    H2 -->|"CT-222 shard RPCs, CT-066 manifest"| WIS
    H5 -->|"obs_id reads"| CS
    H2 -->|"CT-067 at K_R"| KEQ
    H2 -->|"FC-3 CT-070"| LS
    H2 -->|"TC binding, corpus shard RPCs"| CP
    GW -->|"CT-392 corpus intake, home only"| CP
    I4 -->|"CT-072 cursor"| KEQ
    H4 -->|"CT-016 score"| MP
    I4 -->|"CT-270 LLM calls"| MP
    WIS -->|"CT-066 publish, CT-075 activation"| PUB
    PUB --> REN
    REN -->|"CT-069 FC-2 input"| KEC
    KEQ -->|"CT-205 watermarks"| KEC
    PUB -->|"cut V_n, derived columns"| SUB
    KEC -->|"CT-068 FC-1"| SUB
    SUB -->|"CT-016 embed, extract"| MP
    SUB -->|"CT-074 ObservationCommitted"| OBS
    CS --> OBS
    OBS --> ACQ
    ACQ --> SRC
    K3 -.->|"deny set, every read path"| H3
    K3 -.-> CS
    K3 -.-> KEQ
    K1 -.->|"release gates"| PUB
    K2 -.-> SUB
    K4 -.-> MP
```

**Numbers in the diagram** (design point unless marked; populations are never ratioed against one another, REQ-A7-05):

| Diagram figure | Value · unit · population | Line |
|---|---|---|
| tracked URLs | 2.00×10¹² URLs in the frontier (E1-anchored design input) | `H:tracked_urls` |
| fetch attempts | 9.94×10⁹ attempts/day, including errors, retries and redirect hops (114,997/s mean) | `H:attempts_per_day`, `H:attempts_per_s` |
| render share | 0.12 of successful fetches | `H:render_fraction` |
| crawl history | 1.99×10¹² observation rows of every kind; 1.41×10¹² fetch and vendor rows; 180-day retention | `H:history_rows`, `H:history_fetch_rows`, `H:history_retention_days` |
| write pool | 448 GPUs provisioned at C0 (EMB 222 · EXT 195 · CLS 17 · resolve 14), home region | `H:write_gpus_provisioned`, `H:write_emb_provisioned`, `H:write_ext_provisioned`, `H:write_cls_provisioned`, `H:write_resolve_provisioned` |
| read pool | 335 GPUs provisioned, all regions (primary 280, second region us-east4 55); split per `62_X5` §5.1 row 13 | `H:read_gpus_provisioned`, `H:read_gpus_primary`, `H:read_gpus_secondary` |
| shard RPCs | 38.7 shard RPCs per retrieval execution, one replica | `H:fanout_per_exec` |
| T2 RAM | 90.0% of usable RAM per T2 node (937.3 of 1,042 GiB on the GCP index NVMe class, ADR-075 item 2); alarm at 0.99 | `H:t2_node_ram_fill`, `H:t2_node_ram_gib`, `H:t2_ram_alarm_fill` |
| KE hot tier | 9 nodes per replica (hot set 8.03 TB per replica) | `H:ke_nodes_per_replica`, `H:ke_hot_bytes` |
| release cadence Δ | 60 s (PROPOSED parameter) | `H:release_delta_s` |
| served documents | 1.00×10¹¹ docs, of which 1.5×10⁹ entity pages | `H:served_docs`, `H:entity_pages` |

### §III.1.2 What changed from HLD v1 (REQ-X2-90)

One row per row of `59_X2` §7. Each row names the HLD v1 line, the v2 text and the ADR. No HLD line changes without an ADR. The "why" for each row is in `Y13` §5.

| Δ | HLD v1 line | v2 (where) | ADR |
|---|---|---|---|
| F-1 | HD-10: single write region | one exception: removal state in a cross-region quorum; intake review and the legal store stay home (§III.10, §III.13) | ADR-048 §8 |
| F-2 | component register | E3 owns the model plane; G5 the renderer CT-378; J1 the lease broker CT-379; I4 the citation index CT-376 (§III.2) | ADR-019; ADR-026; ADR-069; ADR-049 |
| F-3 | contract map | the 389-row map, one owner each, with a disconnect rule per path (§III.15) | ADR-069; ADR-044 §11 |
| F-4 | invariant list | register v2: statuses, two merges, new texts, INV-192…203 (§III.14) | ADR-070 |
| S-1 | acquisition → observation layer | P-OBS as a create-only pack or a pointer on head-digest equality; content head per primary representation; `source_class = ke` | ADR-001; ADR-026 §5 |
| S-2 | substrate | drawn as the E2 DAG; selection on the streaming path; the unowned E4 edges drawn | ADR-011; ADR-010; ADR-049 §6–§7 |
| S-3 | index build and publication | segment store, serving directory CT-327, pin replay CT-331, compaction, membership log; segments replicated to regions | ADR-015 |
| S-4 | model plane | one class register (origin × resource stage, with `resolve`); read pool resized | ADR-019; ADR-073 §2 |
| S-5 | Knowledge Engine | the renderer as a G5 box; `K = (ts, D)` with `K_floor`; one watermark per partition-replica; `product` on a warm tier | ADR-026; ADR-028; ADR-030 |
| S-6 | serving | classify after bind; result cache and deep loops in H2; one `Fuse` order | ADR-032; ADR-033; ADR-035 |
| S-7 | shell | edge order S0 → S0a → … → S11; CT-290 ⊂ CT-287; the lease broker; shed once on H2's signal | ADR-041 §3, §7, §8 |
| S-8 | removal | quorum-held state; field-level filter on CT-378 `support_sources` | ADR-048; ADR-049 |
| P-1 | W1 | tier periods are envelopes; per-URL intervals value-optimal inside them | `59_X2` acquisition-storage §3 row 2 (CF-055) |
| P-2 | W3 | P-OBS rewritten | ADR-001 D3 |
| P-3 | W3b, W4 | parse rate on payload-bearing rows; select before embed | ADR-009; ADR-010 |
| P-4 | O1 | `maxAgeHours: 0` ⇒ `t_fetch ≥ t_req − 60 s`, reuse permitted | ADR-005 D1 |
| P-5 | O2 | one eight-condition write-back predicate; home-region execution; ZDR writes nothing | ADR-002 D3 |
| P-6 | O1b | a newer admissible head copy may replace stale indexed content, disclosed | ADR-072 |
| P-7 | R1–R3 | admit → normalise → result cache → bind per (R, M) → classify → plan | ADR-032 item 1; ADR-034 |
| P-8 | R4 | hedge only to a replica bindable for (R, M) | ADR-034; ADR-016 |
| P-9 | R6 | the deny filter also runs inside `Fuse`, before any cut | ADR-035 |
| P-10 | R7 | one `Fuse` order; deep tiers pool, then rerank | ADR-035; ADR-036 |
| P-11 | R8 | one-GET record of the indexed observation; usage gate before packing | ADR-037; ADR-073 §3 |
| P-12 | R9 | `INDEX_FROZEN`; `PARTIAL_RESULTS` reasons in both profiles | ADR-038 |
| P-13 | R5, E4, E5 | every KE read in Search and Answer binds `K_R = ke_cut` | ADR-027; ADR-028 |
| P-14 | removal path | quorum adds; heartbeat freshness; field-level filter; copy classes 31–34 | ADR-048; ADR-049 |
| P-15 | job path | envelope leases from J1; the cancel fence; terminal at cancel + 5 s; `HOME_OUTAGE` journal | ADR-043; ADR-044 |
| C-1…C-7 | `Y2` §5 product-contract lines | key lifecycle; MCP lifetimes; gateway failover; `score` within one model set; Answer billing; semantic cache deferred; qualified homonyms (stated in Part I) | ADR-040; ADR-042 §5; ADR-044 §12; ADR-018 §3; ADR-047 §1–§2; ADR-033 item 5; ADR-066 |
| N-1 | `Y2` §6.2 numbers | regenerated as worksheet v2 (`62_X5`) and re-priced on GCP as worksheet v3 · price book v2 (`65_X6`), now regenerated as worksheet v4 (`73_X13`), never hand-edited (Appendix H) | ADR-054; ADR-071; ADR-075 |
| N-2 | result cache 10% | 5% (`H:result_cache_hit`) | ADR-033 |
| N-3 | read GPUs 270 | 335 (`H:read_gpus_provisioned`) | ADR-019 |
| N-4 | KE 12 nodes per replica | 9 per replica plus a warm tier of 3 nodes (`H:ke_nodes_per_replica`, `H:ke_warm_nodes_all`) | ADR-030 |
| N-5 | T2 RAM per doc | per-node tally 937.3 GiB, 90.0% (`H:t2_node_ram_gib`) | ADR-014; ADR-075 |
| N-6 | 9.55×10⁹ attempts/day | 9.94×10⁹ at 1.30 attempts per success (`H:attempts_per_day`) | CF-207 via ADR-054 |
| N-7 | "$8.25M … LLM unpriced" | superseded by the priced total (Appendix H) | ADR-054 item 5 |
| N-8 | KE populations | KE statements 3×10¹¹ (`H:ke_statements`) and per-source claims 6×10¹¹ (`H:ke_claim_rows`) are separate populations | ADR-021 |
| G2-1 | HD-10's second read region, outside the US in HLD v1 | one US read region, us-east4, sizing unchanged; no team pinned, routing by team affinity; the removal quorum's voters and witness voter all in the US (§III.10.4, §III.13) | ADR-074 (Q-43(c)) |
| G2-2 | the reference cloud and price book | GCP, home us-central1; price book v2 and worksheet v3 (now v4, `73_X13`); a storage-dense NVMe class for crawl-state KV and the content cache; the DR storage region and the quorum's witness voter us-west1 (§III.13) | ADR-075 (Q-43(a)) |
| CF-1…9 | `Y2` §7 consistency rows | heads, identities, lanes, read sets, optional views, content replacement, pagination and GC, removal, effects (§III.4–§III.11) | ADR-001, 008, 005, 031, 021, 059, 034, 016, 028, 037, 011, 072, 048, 049, 022, 070 |
| RT | `Y2` §8 routing | routing changes are stated in §II.4 and §IX.1 | ADR-032; ADR-033; ADR-038 |
| FM | `Y2` §11 failure modes | FROZEN with spillover to the second region (us-east4); `HOME_OUTAGE` journal; fail closed on heartbeat age; DR restore fails closed for cancels (§III.13; drills in §XII.2, §XIII.8) | ADR-056; ADR-043 §5; ADR-048; ADR-044 §10 |

*Synthesis ruling (III-SR-1):* `Y13` §5.5 quotes the N-row values before worksheet v2 was regenerated. The N rows above take worksheet v3's values (`62_X5` §5.1 as re-priced by `65_X6` §6.1), which win under ADR-054 and ADR-075; worksheet v4, the current source, changes none of them (`73_X13` §4; REQ-X13-01).

### §III.1.3 The system-shape check (Q-21)

| HD | Verdict after convergence | Evidence |
|---|---|---|
| HD-1 shared substrate, separate serving stacks, four view shapes | holds; the KE → web seam gains an owner (G5's renderer) and one version handle `(ts, D)` | ADR-026; ADR-028 |
| HD-2 table-centric truth, one engine, named lanes | holds; the substrate is drawn as a DAG | ADR-011 item 6 |
| HD-3 hybrid → fusion → multi-stage rerank, routed | holds, tightened: a class never changes the tier; one `Fuse` order | ADR-032; ADR-035 |
| HD-4 engines at contract level | ruled by X3 (G2): build the engines, buy the commodities (Part XIV) | `60_X3` D4, D9 |
| HD-5 typed request DAG | holds; cache before binding, binding before classification | ADR-032 item 1 |
| HD-6 observation → claim → revision, bitemporal | holds; claims keyed on their source | ADR-021 |
| HD-7 durable runtime isolated from serving | holds; the deep loops move to serving | ADR-032 item 3 |
| HD-8 write-back | holds as opt-in at C3 | ADR-047 §7 |
| HD-9 off-the-shelf models | holds: fitted scalars, calibrators, centroids and codebooks are configuration, gated by K1 | ADR-060 |
| HD-10 single write region, replicated read regions | holds with one stated exception: removal state is quorum-replicated | ADR-048 §8 |
| HD-11 separate fetch identities | holds; job-originated URLs use `subpage` robots mode | ADR-003 D2 |
| HD-12 value-tiered served set | holds; the T2 tally and admission rule; `product` entities on a KE warm tier | ADR-014; ADR-030 |

No convergence note contradicts a ruled HD, so no Q-25 interrupt arises (`59_X2` Verdict 5).

## §III.2 Component register and ownership

Each box has owner rows and a home section. "First tier" is the scope tier at which the box first ships (§I.8). Principal contracts only; §III.15 lists every row. The ownership rule is ADR-069 D1 (§III.15.1).

| Box | Stack | Owner rows → section | Produces (principal CTs) | First tier | v2 change (ADR) |
|---|---|---|---|---|---|
| Gateway and platform shell | shell (thin, Q-4) | J1 → §XI.1; J2 → §XI.2 | CT-041…044, CT-287, CT-379; CT-046, CT-050…052, CT-290 | C0 keys, admission; C1 ZDR, MCP, SDK | edge order; one context; lease broker; shed once (ADR-041); key lifecycle (ADR-040) |
| Router and classifier | serving | H1 → §IX.1 | CT-061, CT-062, CT-218, CT-316 | C0 | classifies after binding; `type` fixes the tier (ADR-032) |
| Request runtime and result cache | serving | H2 → §IX.2 | CT-027, CT-029, CT-065, CT-221…226 | C0 | cache keyed (tenant, R, M) before binding (ADR-033); binding per (R, M) (ADR-034); deep loops (ADR-032) |
| Candidate generation and fusion | serving | H3 → §IX.3 | CT-030, CT-227…231 | C0 | one `Fuse` order (ADR-035) |
| Rerank cascade | serving | H4 → §IX.4 | CT-232…237 | C0 | pool-then-rerank on deep tiers (ADR-036) |
| Hydration, highlights, ContextPack | serving | H5 → §IX.5 | CT-088, CT-238…245 | C0 | one-GET IR record; usage gate (ADR-037) |
| Web-index serving replicas | web index | G5 (with H2) → §VIII.5 | shard query service per tier and view; CT-327 | C0 | segments replicated to regions (ADR-015); T2 tally (ADR-014) |
| Web-index build and publication | web index | D3 → §V.3; G1…G5 → §VIII.1…§VIII.5 | CT-066, CT-075, CT-122…128, CT-297…299, CT-301…306, CT-309…313, CT-315, CT-317…320, CT-325…331 | C0 | select before embed (ADR-010); manifest names `M` and the router release (ADR-016, ADR-032) |
| Entity-page renderer | web index | G5 → §VIII.5 | CT-378 | C0 entity pages | new owner (ADR-026) |
| Content store and version index | shared storage | E1 → §VI.1 | CT-017, CT-074, CT-129…132 | C0 heads; C2 version index | content head per primary representation (ADR-001 D1) |
| KE query engine | KE | F5 → §VII.5 | CT-039, CT-040, CT-067, CT-069, CT-070, CT-072, CT-201…210 | C0 entity pages and joins; C2 Agent Monitors | `K = (ts, D)`; `t_safe(scope)`; warm tier (ADR-028, ADR-030) |
| Live stores | KE (Q-22) | F5 → §VII.5 | FC-3 (CT-070, CT-210) | C2 | — |
| KE construction | KE | F1…F4, F6 → §VII.1…§VII.4, §VII.6; F5 commit → §VII.5 | CT-166…200, CT-211…213, CT-215…217 | C0 entity pages; C1–C2 depth | source-keyed claims (ADR-021); FC-1 inbound (ADR-031); KE lane chain (ADR-059) |
| Shared model-serving plane | shared | E3 → §VI.3 | CT-016, CT-141…148, CT-307 | C0 | E3 owns it; one class register (ADR-019; ADR-073 §2) |
| Table and dataflow substrate | shared | E2 → §VI.2; E4 → §VI.4; E5 → §VI.5 (D1 → §V.1, D2 → §V.2 derivations) | CT-068, CT-109…118, CT-133…140, CT-149…165 | C0 | E2 DAG; owned E4 edges (ADR-010, ADR-011, ADR-049 §6–§7) |
| Observation layer | shared | E1 → §VI.1 | CT-074; crawl history; CT-017 | C0 | P-OBS v2; a render is its own observation (ADR-001 D3, D4) |
| Acquisition | shared | C1…C6 → §IV.1…§IV.6 | CT-077…087, CT-089…107, CT-332…339 | C0 | robots precedence (ADR-003); live-fetch semantics and write-back (ADR-005, ADR-002); render accounting (ADR-004); class plan (ADR-006) |
| Agentic products | agentic | I1 → §X.1; I2 → §X.2; I3 → §X.3; I5 → §X.5 | CT-025, CT-028, CT-031, CT-033…037, CT-246…267, CT-269 | C0 Answer, Agent, Websets core; C1 Monitors, code | one collection engine (ADR-046); Websets money (ADR-043); defaults (ADR-047) |
| Durable job runtime and LLM gateway | agentic | I4 → §X.4 | CT-032, CT-045, CT-047, CT-060, CT-270…277, CT-376 | C0 | cancellation (ADR-044); limits (ADR-045); citation index (ADR-049 §4) |
| Removal service | cross-cutting | K3 → §XII.3 (E5 purges → §VI.5) | CT-071, CT-361…371, CT-377 | C0 (the contract) | quorum-held state (ADR-048); copy classes (ADR-049); corrections (ADR-051) |
| Evaluation plane | cross-cutting | K1 (+ F6) → §XII.1 | CT-308, CT-314, CT-340…350 | C0 gates; C2 pins and replays | gate evidence (ADR-065); T2-served stratum (ADR-014) |
| Observability and reliability | cross-cutting | K2 → §XII.2 | CT-351…355, CT-357…360 | C0 | lane registry v2 (ADR-059); region-loss posture (ADR-056) |
| Cost model | cross-cutting | K4 → §XII.4 | CT-372…375 | — | price book v2, GCP list at us-central1 (ADR-055 as re-based by ADR-075) |
| Capacity worksheet | control | B2 → §II.8, Appendix H | CT-064 | — | worksheet v2 by one regeneration (ADR-054; `62_X5`), re-priced on GCP as v3 (ADR-075; `65_X6`), regenerated as v4, the current version (`73_X13`; REQ-X13-01) |
| Stack register; build-ladder artefacts | build | X3 → Part XIV; X4 → Part XV | CT-380; CT-381…389 | S0 | new; ratified at G2 with GCP as the reference cloud and the out-of-scope items withdrawn (Q-43(a), (b)) |

**Single-owner seams** (PLAN §4): the model-serving plane is defined in §VI.3, the entity-page renderer in §VIII.5, the exact-repeat result cache in §IX.2, the citation index in §X.4, the lease broker in §XI.1 and the `product` warm tier in §VII.5. Everyone else cites them.

## §III.3 The paths: write, read, agentic and removal

HLD v1's hop ids are kept (`Y2` §4.3). New hops take a suffix, and every changed hop names its ADR. The guarantees are stated once here; each plane section implements its hops and cites them.

### §III.3.1 Write path (background, throughput-bound)

**Targets.** L1i p50 ≤ 300 s and p99 ≤ 1,800 s (`H:slo_l1_p50_s`, `H:slo_l1_p99_s`); the fresh class p50 ≤ 120 s and p99 ≤ 300 s (`H:slo_l1_fresh_p50_s`, `H:slo_l1_fresh_p99_s`). Each hop sits in exactly one `bud_l1_*` budget line and the lines sum to 300 s (ADR-010 item 3; Appendix H §H.3). Quantiles are never added (§III.5).

| Hop | From → to | Contract | What crosses, and the guarantee |
|---|---|---|---|
| W1 | demand → frontier and scheduler (§IV.1, §IV.2) | CT-018, CT-088 | aggregate demand drives priority and admission, aggregates only (INV-30); tier periods are envelopes (CF-055); entity-host URLs dropped with a counted reason (ADR-073 §1) |
| W2 | scheduler → fetch, render (§IV.3–§IV.5) | CT-090; CT-332…334 | generation `g` reserved before dispatch; the egress gateway rejects stale epochs (INV-12, INV-31); robots never more permissive than `*` (Q-39(a); ADR-003; INV-166) |
| W3 | fetch → observation layer (§VI.1) | CT-074 | P-OBS v2 (§III.7.3); a render is its own observation; digest over the decoded body (ADR-001 D2–D4) |
| W3b | observation → processing (§V.1, §V.2) | CT-109…121; CT-016 | 70,602 docs/s parsed, payload-bearing (`H:stage_parse_per_s`); 1.28×10⁵ observation rows/s committed, every kind (`H:stage_observation_commits_per_s`); one `ChangeClass@v` vocabulary (ADR-009) |
| W4 | processing → selection → embedding (§V.3, §VI.2, §VI.3) | CT-122; CT-134; CT-016 | selection is a streaming step before embedding; only rows eligible with a tier target are embedded (ADR-010 item 1); derived columns keyed by `artifact_key` (INV-2) |
| W5 | substrate → index build (§VIII.1–§VIII.4) | cut `V_n` | value-tier assignment and tier exclusivity (INV-17); required and optional views, hold then degrade (ADR-011 item 3) |
| W6 | build → registry → replicas (§VIII.5) | CT-066, CT-075, CT-327 | P1–P7 (§III.7.2); segments replicated to regions (ADR-015) |
| W7 | noindex at acceptance → removal service (§XII.3) | CT-071 | fast-path suppression, independent of L1i; a parse-time `noindex` has its emission edge (ADR-049 §6) |
| E1 | substrate → KE construction (§VII.2) | FC-1 CT-068 | every processed document before selection; per-document generation order; in-band `withdraw(basis)` (ADR-031; ADR-049 §7) |
| E2 | observation layer → KE | CT-074, CT-177 | vendor deliveries and live feeds enter directly (REQ-A7-01); vendor dedup key without `delivery` (ADR-031) |
| E3 | KE construction → KE stores (§VII.5) | CT-067, CT-205, CT-206 | one commit timestamp per transaction; the KE lane chain L8 → (L9) → L10 → L6 (ADR-059 §4) |
| E4 | KE → web index, view (a) | FC-2 CT-069 → CT-378 | `rev` order → G5's renderer → synthetic observation → a release recording `ke_cut K_n = (ts, D)` over the live render path (§III.7.5) |
| E5 | KE → serving, views (c), (d), entity links | FC-4 CT-207, CT-208; CT-187 | listings at `K_R`; one link-role vocabulary (ADR-027 item 1) |
| E6 | live stores → serving, view (b) | FC-3 CT-070, CT-210 | per-key `seq` order; renders record store and template versions |
| E7 | KE → clients (C2) | CT-025; CT-073 | Agent Monitors cells with citations and a change feed on the commit clock |
| E8 | jobs → observation layer (C3) | CT-269 | HD-8 write-back, opt-in: public cited evidence only, de-identified, delayed ≥ 24 h, from k ≥ 2 independent jobs (ADR-047 §7) |

### §III.3.2 Read path (interactive, latency-bound)

**Targets** (server-side, gateway ingress to last byte, PROPOSED): Search `lite` p50 200 ms and p99 600 ms; `auto` p50 1,000 ms and p99 2,500 ms (`H:slo_lite_p50`, `H:slo_lite_p99`, `H:slo_auto_p50`, `H:slo_auto_p99`). Availability over 30 days: 0.999 for `lite`, `auto`, cached Contents and the job APIs; 0.995 for deep tiers and Answer (`H:slo_avail_interactive`, `H:slo_avail_deep`; ADR-056 §2).

| Hop | From → to | Contract | Guarantee |
|---|---|---|---|
| R1 | client → gateway (§XI.1) → H2 `admit()` | CT-027…030; CT-226; CT-287 | request id and ingress time first; edge order S0 → S0a → … → S11 (ADR-041 §3); region and compliance profile bound (INV-10) |
| R2 | gateway → H1 normalise → H2 result cache (§IX.2) | CT-316; ADR-033 key | deterministic, model-free normalisation; the cache key evaluates (R, M) by the binding rule, and a hit is filtered against the current deny set; hit rate 5% (`H:result_cache_hit`); no semantic cache |
| R3a | H2 bind | CT-065, CT-327 | the read set `{region, R, K_R, E_min, M}` (§III.6.3) |
| R3b | H1 classify and route (§IX.1) | CT-061, CT-218 | after binding; the only model call on `lite` and `auto` is the query embedding |
| R3c | H1 → H2 plan | CT-062 → CT-223 | `type` fixes the tier; a class adds generators or reweights within the tier's deadline and never drops a hard constraint (ADR-032 item 2; INV-20, INV-21) |
| R4 | H2 → web-index replicas | CT-222; CT-066 | 38.7 shard RPCs per execution (`H:fanout_per_exec`); sub-deadlines, hedges only to replicas bindable for (R, M), late shards fused out with `PARTIAL_RESULTS` (ADR-034) |
| R5 | H2 → KE query engine | CT-067, CT-205; CT-202 | read at `K_R = ke_cut`; `t_safe(scope)` (§III.7.4); a plan never mixes `D` values (ADR-028) |
| R6 | deny set → candidate filter | CT-071 | suppression before any cut, inside `Fuse` as eligibility, again at hydration, and on Find Similar seeds (ADR-035; ADR-049 §8) |
| R7 | H3 → H4 (§IX.3, §IX.4) | CT-229 → CT-233; CT-016 | one `Fuse` order; light then heavy rerank; deep tiers pool, then rerank (ADR-035, ADR-036) |
| R8 | H4 → H5 (§IX.5) | CT-240…242; CT-378 | a one-GET record of the indexed observation; entity fields filtered field by field on `support_sources` (ADR-037; ADR-049 §2) |
| R9 | serving → client | CT-027; CT-065; CT-048; CT-043; CT-018 | `x-<P>-release` carries the token; `INDEX_FROZEN` in FROZEN mode; metering event; ZDR-safe demand aggregate (ADR-038) |
| O1 | Contents live fetch: gateway → C6 (§IV.6) | CT-029; CT-104…107 | `maxAgeHours: 0` ⇒ `t_fetch ≥ t_req − 60 s`, reuse permitted (ADR-005 D1); SSRF guard on every hop |
| O1b | Search with `maxAgeHours` | CT-027; CT-074 | a newer admissible head copy may replace stale indexed content, disclosed (ADR-072; §III.7.3) |
| O2 | C6 → observation layer | CT-074; CT-106 | one write-back predicate; home-region execution only; ZDR writes nothing (ADR-002) |
| O9 | Snapshot (C2) → version index | CT-038; CT-017 | candidates from the current R; content = newest unsuppressed observation with `t_fetch ≤ t`; home region only at C2 (ADR-007 D2) |

### §III.3.3 Agentic path (durable, job-bound)

| Hop | From → to | Contract | Guarantee |
|---|---|---|---|
| O3 | job create: gateway → I4 (§X.4) | CT-032, CT-033, CT-036; CT-045; CT-047 | one job and one charge per `Idempotency-Key`; the run id is returned first (INV-19); the job persists CT-290 and revalidates it every step |
| O3b | I4 ↔ J1 lease broker (§XI.1) | CT-379; CT-271 | envelope = min(ceiling, key budget remaining, team available), leased in chunks of ≤ 60 s of spend (§III.15.2) |
| O4 | I4 step → serving | CT-027, CT-029 as tools; CT-272 | each tool call binds its own read set and the job logs every token (INV-5); the deep loops run in serving (ADR-032 item 3) |
| O5 | I4 → LLM gateway, model plane | CT-270; CT-016; CT-275 | reserve, then settle; uncertain job attempts keep their reservation (INV-6); fallbacks only inside the declared equivalence set (INV-58 v2) |
| O6 | I3 Websets → KE query engine | CT-072; CT-185 | enumeration pins a KE base (§III.9) |
| O7 | Monitor run → serving | CT-076; CT-268 | window `(r_prev, r_now]` on release ids (§III.9); a monitor never re-delivers (INV-136) |
| O8 | I4 → client | CT-047; CT-035, CT-060 | gap-free `seq`; `Last-Event-ID` replay; at-least-once signed webhooks with stable event ids |
| X-cancel | client → I4 → every in-flight effect | CT-047; CT-272; CT-072; CT-104 | one container cancel; every effect conditional on the fence; terminal at cancel + 5 s (ADR-044) |
| X-home | home-region loss during a job | CT-379; CT-047 | `HOME_OUTAGE` mode: spend continues on a journal and is reconciled later (ADR-043 §5); a DR restore of a job store fails closed for cancels (ADR-044 §10) |

### §III.3.4 The removal path (cross-cutting; INV-4)

1. **Intake and decision.** A request is received (`t_rm_recv`), decided (`t_rm_accept`) and committed as an add by the cross-region quorum; a lift is leader-issued by record id (§III.10.4; ADR-048).
2. **Fan-out.** The deny epoch reaches every enforcement point on the broadcast table (CT-155); RM1 measures acknowledgement in every in-scope region (§III.5).
3. **Read-time enforcement** at every point of §III.10.3, against the current epoch, whatever version the read is bound to.
4. **Derived copies** are probed on their sources' keys: entity pages and view (d) documents through `support_sources` with whole-page fallback, and the registered copy classes 31–34 (ADR-049 §2–§4).
5. **Purge and verification** within RM2 (§VI.5), recorded on the PurgeLog (CT-163).

## §III.4 Identities and clocks

**Requirements.**

- **REQ-A7-01 (MUST)** `stage: spec` — override: its hook checks the HLD; the system obligations are F2's vendor path (§VII.2, S1) and the C2 live stores (§VII.5, S6) (O4-separation-4). The decomposition admits non-crawl observations with their own identities and clocks: vendor deliveries with corrections, live feeds and federated calls. *Acceptance:* the HLD shows vendor and live-feed paths that bypass the web-document table (F2, F8, F12, F13). *(source: `01_A7`; stage: the vendor path is F2's, §VII.2, at S1; the live-feed path is the C2 live stores, §VII.5, at S6)*
- **REQ-B3-01 (MUST)** `stage: S0` The URL key is 128 bits over the canonical URL under a versioned normalisation policy. A policy change is a migration through an alias table. *Acceptance:* the N1 analysis is in the spec; a normalisation migration test shows dual reads and no lost history. *(source: `14_B3` D1; ADR-008)*
  - *Amended by ADR-008 item 1:* the normalised URL is named `norm_url@p`; "canonical" is reserved for D3's cluster election (`canonical_doc_key`).
- **REQ-B3-02 (MUST)** `stage: S0` Cross-version references use logical keys. Queue pointers carry `(table, version, fragment, row mask)` plus the logical keys, and consumers re-resolve by key when the version has been collected. *Acceptance:* a pointer-after-GC test. *(source: `14_B3` D1, D12; ADR-001 D5)*
- **REQ-B3-03 (MUST)** `stage: S0` Every timestamp field and metric names a clock from the D2 [§III.4.2] registry. Rules W1–W3 hold. *Acceptance:* the OpenAPI and metric lints; a ±5 s skew-injection test. *(source: `14_B3` D2; ADR-059)*
  - *Amended by ADR-059 item 1:* the registry gains `t_disc`, `t_due`, `t_signal`, `t_mod` and `t_rm_recv`, and `t_ke_commit` carries a required `kind`. *Amended by ADR-001 D1:* W1 orders observations within the policy-designated primary representation.
- **REQ-X2-15 (MUST)** `stage: S0` One `doc_key` definition: the member document's `url_key`, immutable. `cluster.canonical_doc_key` is the representative. *Acceptance:* the identity-table lint finds one definition, and a canonical re-election re-keys no `docs` row. *(source: `59_X2`, was REQ-X2-DIP-01; ADR-008)*

### §III.4.1 Identities (v2)

Logical references always use keys. Physical addresses are valid only inside the table version or pack generation that minted them, and they always travel with the logical key that re-resolves them (INV-51; ADR-001 D5).

| Identity | Key | Minted by | Stable across | Not stable across |
|---|---|---|---|---|
| URL (locator) | `url_key = H128(norm_url@p)`, `p` = C1's normalisation-policy version; 128 bits because a 64-bit key over `H:tracked_urls` 2.00×10¹² URLs would give ≈ n² ÷ 2⁶⁵ ≈ 1.1×10⁵ colliding pairs (birthday bound; E5) | C1 (§IV.1) | crawls, releases, model changes, regions | a policy migration, through an alias table `old_key → new_key` |
| Representation | `(url_key, profile)`, profile = {actor, region, render mode, tenant scope (C3)} | acquisition | as the URL | — |
| Observation | `obs_id`, minted at acceptance. Dedup key by actor: crawler `(url_key, profile, g)`; home-region user fetch `(url_key, profile, flight_id)`; vendor `(vendor, dataset, record_key, record_version \| row_hash)`; live feed `(feed, partition, seq)` | observation layer (§VI.1) | forever (INV-1); a purge keeps a tombstone with the same `obs_id` | — |
| Content body | `digest = SHA-256` over the decoded body (rendered: over the flattened DOM record) | observation layer | forever, until purge | — |
| Document | `doc_key = url_key` of the document's own URL, immutable from its first `docs` append | docs pipeline | releases, clustering, canonical re-election, model and definition changes | a normalisation-policy migration |
| Cluster | `DupCluster{cluster_id@gen, canonical_doc_key, members}`; `cluster_id@gen` is a per-release collapse key, never public | D3 (§V.3) | — (derived, unstable) | every generation |
| Document version | `(doc_key, obs_id, active definition set)` | docs pipeline | — | — |
| Row / fragment | logical: the table's primary key as a stable row id; physical: `(table, version, fragment, offset)` | substrate (§VI.1, §VI.2) | logical: forever; physical: one version | compaction and rewrite |
| Derived artifact | `artifact_key = H(definition digest, identities of the immediate inputs, H(declared context))` | the committing derivation | forever (content-addressed) | — |
| Per-source claim | `claim_id = H128(subject mention_key, predicate_id@version, value_kind, value_key, object mention_key?, qualifier identity, stated valid interval, source_key, extractor definition digest)`; re-observation witness rows keyed `(claim_id, obs_id)` | F2 (§VII.2) | re-observation and re-extraction of the same source | a new extractor definition |
| Entity | `entity_id = {entityHost}/<type>/<opaque id>`, namespace frozen at minting | F3 (§VII.3) | releases, re-indexing, model and ER-policy changes; never reused | — |
| Revision, version | entity `(entity_id, rev)`; web release id `n` (global); KE commit timestamp; promotion id; deny epoch `e`; job event `seq` | the owning stack | forever | — |

Sources: `14_B3` D1 as amended by ADR-008 (document, cluster, public `id`), ADR-001 D2 (digest), ADR-005 D5 (user-fetch key), ADR-031 (vendor key), ADR-021 (claim and re-observation witness keys), ADR-028 (h) (entity namespace). The public Search `id` is the `norm_url` of the `doc_key` that represents the result's cluster in that response (ADR-008 item 5; §I.6.1).

### §III.4.2 The clock registry (v2; INV-7)

Ordering, conflict and visibility decisions use logical clocks. Wall clocks measure SLOs and carry product semantics, and they decide order in exactly one place, rule W1.

| Physical clock | Event it stamps | Stamped by | Used for |
|---|---|---|---|
| `t_pub` | source-claimed publication or update (estimated, untrusted) | D1, D2 | date filters; LD1, L0 |
| `t_mod` | last significant modification estimate (`extended` only; never orders, never a filter) | D2 | recency priors |
| `t_valid` | the interval `[from, to)` in which a claimed fact holds | KE construction | bitemporal queries |
| `t_disc` | first discovery of a `url_key`, per source class | C1 | LD1 end, LD2 start |
| `t_due` | planned dispatch time (scheduling only; never an SLO start) | C2 | scheduling |
| `t_signal` | durable receipt of a change signal | C2 | LR1 start |
| `t_fetch` | fetch completion at our fetcher | C4, C6 | `maxAgeHours`, `snapshotAsOf`, W1, L1c, L1i, L4 |
| `t_deliver` / `t_event` | vendor delivery time; live-feed event time | ingest | L2, L3 (informational) |
| `t_accept` | durable commit of the observation | observation layer | L2, L3 starts |
| `t_derive` | commit of the table version holding an artifact | substrate | L1i breakdown |
| `t_head` | content-head advance | content store | L1c end |
| `t_rel_pub` | release registry CAS | G5 | audit |
| `t_act` | a replica (or a region, at a quantile) starts serving a release | replicas | L1i, L7 end |
| `t_ke_commit{kind}` | KE transaction commit; kind ∈ `claim \| resolution \| statement \| revision \| promotion` | KE oracle | L6–L10 |
| `t_ke_vis` | `t_safe` passed `t_ke_commit` in a region | KE query engine | L6 end |
| `t_render` | a render of view (b) or (c), or an entity page | serving, G5 | L3 end |
| `t_req` | arrival at the gateway | gateway | L4 start; binding |
| `t_job` | job create, start, end, schedule transitions | I4 | L5; cancellation SLIs |
| `t_rm_recv`, `t_rm_accept`, `t_rm_eff`, `t_purged` | removal received, accepted, effective everywhere, purge verified | K3 | RM0, RM1, RM2 |
| `t_tenant_ack` | durable acknowledgement of a tenant document version (C3) | corpus intake (CT-392) | LT1 start; a private result's `observedAt` |
| `t_corpus_act` | a region starts serving a corpus version (C3) | corpus serving pool | LT1 end |
| `t_tenant_del` | durable acceptance of a tenant document delete in the corpus tombstone log (C3); during a home loss, acceptance of a region-originated tombstone in us-east4, merged into home's log at heal (Q-47(4); ADR-080 item 12) | corpus intake (CT-394) | LT2 start |

**Logical clocks**, each monotone in its scope: acquisition generation `g` (one representation); vendor sequence and feed `seq` (one source key); table version (one table); column generation (one derived column); web release id `n` (global, activated per region); KE commit timestamp (the KE); entity `rev` (one entity); KE promotion id; deny epoch `e` (global); job event `seq` (one job); Monitor window cursor (one monitor).

**Rules.**
- **W1 (v2).** The content head of a URL is the newest admissible observation by `t_fetch`, ties broken by `obs_id`, **within the policy-designated primary representation** (ADR-001 D1). Inside one representation, generation decides.
- **W2.** No freshness value is computed on a clock other than the one its field names (`maxAgeHours` uses `t_fetch`).
- **W3.** Clock skew is monitored per host. A host whose skew exceeds 1 s (PROPOSED) is fenced from stamping `t_fetch`, and a head advance with `t_fetch > t_accept + ε` is rejected.

## §III.5 Freshness lanes

**Requirements.**

- **REQ-A4-07 (MUST)** `stage: spec` — override: its hook checks the HLD text and the B1 contracts; the system obligation is REQ-B3-04's lane metrics (O4-separation-4). Every freshness claim names one of at least five lanes: crawl→retrievable, vendor feed→indexed, live feed→rendered, request-time fetch, and scheduled-job slack. *Acceptance:* the HD-2 text and B1 contracts list the lanes and their clocks (F22; extends REQ-A7-04). *(source: `04_A4`)*
- **REQ-B3-04 (MUST)** `stage: S0` The ten lanes of D3 [§III.5] (plus the derived L0) each have a K2 metric with a start event, end event, population, quantile and region, aggregated as mergeable histograms. *Acceptance:* a metric-catalogue lint; each release emits an L1i histogram. *(source: `14_B3` D3; ADR-059)*
  - *Amended by ADR-059 items 2, 5:* lane registry v2 adds LD1, LD2, LR1, L8, L9, L10, RM0 and the reported L0-KE, and every lane has a K2 SLI or is labelled `reported`.

**Lane registry v2** (`14_B3` D3 with ADR-059). Every freshness metric and SLO names exactly one lane, its population (with recorded exclusions), its quantile and its region. Targets are PROPOSED; B2 and K2 own them, and the SLIs are §XII.2's.

| Lane | Start → end | Population | Target |
|---|---|---|---|
| LD1 publication → discovered | `t_pub` → `t_disc` | URLs with a trusted `t_pub` | reported |
| LD2 discovered → first fetch | `t_disc` → first `t_fetch` | admitted URLs, by source class | fast-path classes p50 ≤ 2 min, p99 ≤ 15 min |
| LR1 signal → refetch | `t_signal` → `t_fetch` | signals with learned precision ≥ 0.5 | p50 ≤ 2 min, p99 ≤ 15 min |
| L0 publication → searchable (derived) | `t_pub` → `t_act` | documents with a trusted `t_pub` | reported; L0 = LD1 + LD2 + L1i (new) or LR1 + L1i (update) |
| L1c crawl → content-visible | `t_fetch` → `t_head` | accepted public observations that advance a head | p50 ≤ 2 min, p99 ≤ 10 min |
| L1i crawl → retrievable | `t_fetch` → `t_act` of the first release indexing `(doc_key, obs_id)` | changed versions admitted to the served set | p50 ≤ 300 s, p99 ≤ 1,800 s (`H:slo_l1_p50_s`, `H:slo_l1_p99_s`) |
| L2 vendor feed → indexed | `t_accept` → `t_act` or `t_ke_vis` | records that change visible state | per source contract; for KE-bound records L2 = L8(vendor) + (L9) + L10 + L6 |
| L3 live feed → rendered | `t_accept` → store watermark | events that change rendered state | p99 < 60 s |
| L4 request-time fetch | `t_req` → `t_fetch` | URLs that took the live path | ≤ `livecrawlTimeout` T (§I.3.7) |
| L5 scheduled-job slack | scheduled time → `t_job` start | scheduled runs | ≤ 30 min (Search Monitors) |
| L6 KE synthesis → queryable | `t_ke_commit` → `t_ke_vis` | KE transactions | p50 ≤ 5 s, p99 ≤ 30 s |
| L7 entity revision → entity page | `t_ke_commit{revision}` → `t_act` | revisions that change the rendered page | p50 ≤ 10 min, p99 ≤ 60 min |
| L8 observation → KE claims | `t_fetch` or `t_accept` → `t_ke_commit{claim}` | selected documents and vendor records, by method | CPU p99 ≤ 10 min; priority LLM p50 ≤ 5 min, p99 ≤ 30 min; vendor incremental p99 ≤ 15 min |
| L9 mention → resolution | trigger → `t_ke_commit{resolution}` | ER work items, by band | automatic p50 ≤ 30 s, p99 ≤ 5 min |
| L10 input → KE statement | input change → `t_ke_commit{statement}` | online slot evaluations | p50 ≤ 5 s, p99 ≤ 60 s |
| L0-KE fetch → KE visible | `t_fetch` or `t_accept` → `t_ke_vis` | canary facts we control | reported (measured, never composed) |
| LR package release → docs retrievable | registry `t_accept` → docs-root `t_act` | demand-scoped packages (C1) | p50 ≤ 2 h, p99 ≤ 24 h (PROPOSED; REQ-I5-17) |
| RM0 removal receipt → decision | `t_rm_recv` → `t_rm_accept` or rejection | removal requests, by basis | automated 0; verified owner ≤ 1 h; legal and erasure ≤ 5 business days |
| RM1 removal → suppressed | `t_rm_accept` (noindex: `t_accept`) → every in-scope replica acknowledges | accepted suppressions, by basis | p99 ≤ 15 min |
| RM2 removal → purged | `t_rm_accept` → `t_purged` | suppressions whose basis requires a purge | ≤ 30 days |
| LT1 tenant ingest → retrievable (C3) | `t_tenant_ack` → `t_corpus_act` of the first corpus version indexing that document version, per region | single-document upserts ≤ 1 MB | p50 ≤ 10 s, p99 ≤ 60 s home; p99 ≤ 120 s second region (REQ-X9-16) |
| LT2 tenant delete → invisible (C3) | `t_tenant_del` → every in-scope replica's applied tombstone watermark | tenant document deletes | p99 ≤ 30 s (REQ-X9-13) |
| LT3 corpus delete → shredded (C3) | `t_rm_accept` → corpus key destroyed. No hold defers it: a tenant's own corpus or team delete shreds whatever hold covers the corpus, the document or the team, and the clock never starts at hold expiry. A copy under a legal preservation obligation is first moved to the sealed legal-records store and re-encrypted under that store's key, so the shred still lands ≤ 24 h (Q-50; ADR-081 item 1, amending ADR-080 item 5; INV-186 as scoped there; supersedes O6-consistency-separation-1). Counsel review: OQ-497 (RK-312, mitigated by Q-50) | corpus and team deletes | ≤ 24 h (REQ-X9-14) |

**Measurement rules.** Lane latency is reported as mergeable histograms per region; shard or region p99s are never averaged, and per-segment quantiles are never added to quote an end-to-end figure (the KE chain L8 → (L9) → L10 → L6 → (L7) is measured end to end as L0-KE; INV-176). A lane metric without a start event, an end event and a denominator is not a lane metric (INV-7).

**Per-surface binding.** Search (any tier): L1i, L2, L3, and L7 for entity pages, plus L4 when `maxAgeHours` triggers a live fetch. Contents: L1c and L2 cached, L4 live, L6 by entity id, L3 and L6 for renders and listings. Answer: as Search `auto`. Agent and Websets: L1c, L1i, L2–L4 and L6 through their tools. Code context (C1): LR, I5's lane (§X.5). Monitors: L5 + L1i. Snapshot: none. The KE query engine and Agent Monitors: L6. Tenant corpora (C3), on any read surface: LT1 and LT2 for private documents, LT3 for a corpus delete (§I.6.16; `69_X9` §1.11). Each surface section of Part I (§I.3.7) cites these lanes.

## §III.6 Read sets and read modes

**Requirements.**

- **REQ-B3-05 (MUST)** `stage: S0 (cross-region clause at S5)` — override: the cross-region refusal needs a second region (§0.1.4); header presence and tamper are tested at S0 (O4-consistency-5). Search, Contents and Answer responses carry the read-set token (CT-B3-01) in `x-<P>-release`. It is opaque, integrity-protected, region-scoped and non-authorising. *Acceptance:* header presence; tamper → 400; cross-region → refused. *(source: `14_B3` D4; CT-B3-01 is CT-065)*
- **REQ-B3-06 (MUST)** `stage: S0` A request, cursor page or tool call binds one read set at admission, and every DAG node reads only that set. The hot binding window is at least the largest server deadline plus a margin. *Acceptance:* a rollover-during-request test; a trace audit finding one release id per request. *(source: `14_B3` D4; ADR-034)*
  - *Amended by ADR-034 items 1–5:* Search binds one `(R, M)`; `R` is the newest release bindable on at least `h_target(region, group) = min(h_min(region), n_healthy_bindable(group))` in-sync replicas for every shard group the plan may touch; below `h_min` binding is degraded and disclosed internally, never stalled. The trace audit asserts one `R` and one `K` per trace.
- **REQ-B3-07 (MUST)** `stage: S0` Every cell of the §3 [§III.6.5] matrix is an executable conformance test. *Acceptance:* the conformance suite has a test per row and column. *(source: `14_B3` §3; rows for C1–C3 surfaces join at their tier's stage)*
- **REQ-B3-08 (MUST)** `stage: S1` Search joins entities and hydrates entity pages at `K_R`, the KE cut recorded in its release. Contents reads `K_now`. *Acceptance:* a pinned-replay join-reproducibility test; the FS-24 behaviour is documented. *(source: `14_B3` D4; builder: the entity joins, §IX.5, §VII.5; ADR-026; ADR-028)*
  - *Amended by ADR-028 (a) and ADR-026 point 8:* the KE version is `K = (ts, D)`, and `K_R` is the manifest's `ke_cut K_n = (ts, D)`, computed from the renderer's `RenderProgress` rows.
- **REQ-B3-09 (SHOULD, C2)** `stage: S6` Pins follow D4 [§III.6.4]: a hot class of at least 15 min and a pin class (PROPOSED 7 days, subject to q_candidate 3) with no latency-tier guarantee. A pin outside retention is `409 RELEASE_NOT_RETAINED`. A replay equals the original minus suppressed items, back-filled deterministically. *Acceptance:* a pin-replay diff test that explains every difference by a suppression. *(source: `14_B3` D4; ADR-015)*
  - *Ruled by Q-38 (HLD v1 §10 B13):* q_candidate 3 (CF-B3-03, OQ-B3-03) is closed: two classes, a hot class of ≈ 15 min at tier latency and 7-day pins on a colder path with no latency guarantee (O4-separation-7).
- **REQ-B3-34 (MUST)** `stage: S3` The job store gives read-your-writes per tenant and region. *Acceptance:* a create-then-get test across nodes and failover. *(source: `14_B3` D5; builder I4 runtime, §X.4)*

### §III.6.1 What a read set is

A **read set** is the tuple of versions one request, cursor page or job tool call reads:

```
ReadSet {
  region,                         // INV-10
  R: web release id | null,       // one manifest: every tier, view and component of the region
  M: model-set id,                // bound with R; from the region's cohort pointer during a cutover (ADR-016, ADR-034)
  K: KE version (ts, D) | null,   // ts ≤ t_safe, or a promoted base plus ts; D = active KE projection definitions (ADR-028)
  C: content-head table version | null,  // Contents only
  TC: { corpus_id -> corpus version } | {},  // C3: tenant corpora, bound per corpus at admission (ADR-077; REQ-X9-05)
  E: deny epoch (lower bound),    // informational; never pinnable
  S: { live store -> applied version },  // view (b) renders; lineage only; not pinnable
  fmt                             // token format version
}
```

### §III.6.2 The token

The read-set token (CT-065) is the opaque, URL-safe, integrity-protected serialisation of a ReadSet, carried in `x-<P>-release` (CT-059; §I.3.6). It names what was read and confers no authority: a replayed token is re-authorised like any request. It is region-scoped, it names `M` because one release may carry two bindable model sets (ADR-034 C3), and it records a degraded binding for audit. The `extended` profile can add `readSet{releasePublishedAt, keAsOf}`; nothing about suppression is disclosed per item.

### §III.6.3 Binding rules

Binding happens once, at admission, and every operator in the request DAG reads only the bound versions. The exact-repeat result cache sits before binding and keys on (tenant, R, M) evaluated by this rule, with no deny epoch in the key (ADR-033; §IX.2).

| Surface | `R`, `M` | `K` | `C` |
|---|---|---|---|
| Search (every tier), Answer's and Monitors' retrieval | the newest release bindable for (R, M) on `h_target` in-sync replicas of the region (ADR-034); `M` from the region's fenced cohort pointer | `K_R` = the manifest's `ke_cut`; geo listings in Search also render at `K_R` | — |
| Contents by URL (cached) | — | `K_now` (entity joins on web URLs) | newest committed head-table version |
| Contents by entity id (view a), listings (view c) | — | `K_now = t_safe` in the region | — |
| Render-on-request (view b) | — | — | — (the store's applied version is recorded in `S`) |
| KE query engine (internal; Agent Monitors C2) | — | `t_safe(scope)` at admission, or the pinned `K` | — |
| Tenant corpora (C3; `TC`) | each selected corpus binds its newest bindable version once at admission, by ADR-034's rule per corpus; a cursor page and a job tool call bind their own `TC`; result-cache and coalescing keys include `TC`; corpus versions stay loaded for the 900 s hot window and are not pinnable beyond it; document deletes are enforced against the current tombstone watermark, never the bound version (ADR-077 item 3; REQ-X9-05, REQ-X9-13) | — | — |
| A cursor page | the cursor's pinned version | the cursor's pinned version | — |
| A job tool call | per call, as for its surface; the job logs every token (INV-5) | per call | per call |

**Hot binding window.** A bound release stays loaded for at least the largest server deadline plus a margin: 900 s (ADR-034 item 6; PROPOSED; DI-205). A replica drops a model set's views only after the region's last binding of that set is older than the hot window (ADR-016 Rule T; INV-164 v2). `h_min` is 2 replicas in the primary and in the second region, us-east4 (`H:h_min_primary`, `H:h_min_secondary`).

### §III.6.4 Pins (C2)

- `<P>-Release: <token>` replays with the token's `R`, `M`, `K` and `C`. **`E` is always the current epoch**: the result is the original ranking with suppressed items removed and back-filled deterministically from the next candidates (§III.10).
- A pin outside retention is `409 RELEASE_NOT_RETAINED`, never served at "latest" (INV-8). A pin minted in another region is refused (INV-10).
- **Retention classes:** hot, the binding window, at full tier latency; pin, 7 days (`H:pin_retention_days`), served from the segment store's pin pool with no latency-tier guarantee (ADR-015; §VIII.5).
- **Exception:** a geo listing (view c) inside a pinned replay renders at `K_R` only while `K_R` is inside the KE MVCC window; after that it renders from the newest retained base at or before `K_R`, recorded in the replay's token. View (b) renders are never reproducible.

### §III.6.5 Read modes and the surface matrix

| Mode | Binds | Guarantees | Does not guarantee |
|---|---|---|---|
| RM-F fast/latest | `(R, M)`, `K_R`, current `E` | one release per request (INV-11); ranking deterministic in R for non-generative tiers; content = R's indexed observation | monotonic reads across requests (a replica can serve `n`, then `n−1`) |
| RM-P pinned release (C2) | the token's `R`, `M`, `K`, `C`; current `E` | RM-F's guarantees, reproducibly, minus suppressed items | latency tier; availability past retention (409) |
| RM-C content head | `C`, `K_now`, current `E` | the newest admissible stored copy by W1 at `C` | equality with what Search shows at that moment |
| RM-L live fetch | the live observation; `R` for ranking on Search | content observed ≤ 60 s before the request for `maxAgeHours: 0`; ranking unaffected | reproducibility of content |
| RM-S snapshot (C2) | `R` for candidates, bound `t`, current `E` | content = newest unsuppressed observation with `t_fetch ≤ t` | a frozen ranking (combine with RM-P) |
| RM-R render-on-request | store version (b) or `K_now` (c), current `E` | identical inputs and version give an identical render | equality of renders seconds apart |
| RM-KF KE fast | `t = t_safe(scope)` | one timestamp across every backend; every returned fact as of `t` | recall of facts newer than a recall backend's version; monotonic reads across plans (a plan with a wider scope can bind an older `t`); a caller that needs them binds `at(K_read)` (`33_F5` §4.1) while `K_read` stays at or above `K_floor`. A requested `K_read` above `t_safe(scope)` waits ≤ 50 ms (§III.7.4 item 4), then fails with `backend_lag{K_read = t_safe}` and never binds lower; the caller may retry with `fast` and accept `stale_bind` (O6-ke-hybrid-7) |
| RM-KP KE pinned enumeration | pinned `K` (timestamp inside the MVCC window, or a base); current `E` | no duplicates, skips or mixing across pages (INV-14) | that items are still true now; for a base pin, any latency tier (it reads the base at `base_cut` from the colder path, `33_F5` §7.8); the base pin's age is disclosed as `base_age_s` on page 1 (REQ-X11-06) |
| RM-KA KE as-of (C2) | `T_tx`, `T_v`, current `E` | knowledge as recorded at `T_tx` about `T_v` | facts whose sources have since been removed (INV-4) |
| RM-J job store | the job store's transactions | read-your-writes per tenant and region | snapshot consistency across a Webset in processing |

**The read-mode × surface matrix** (`14_B3` §3; every cell is a conformance test, REQ-B3-07). Removal is enforced at read time against the current `E` on every row; the column says where.

| Surface (tier) | Mode | Rank | Content | Lanes | Removal | Repro | Continuation | Loss |
|---|---|---|---|---|---|---|---|---|
| Search `lite` | RM-F | stable in R | R's indexed observation | L1i, L2, L3, L7 | filter + hydration | pin (C2) | none | n/a |
| Search `auto`, `deep-lite`, `deep` | RM-F + generative | `auto` stable in R; deep: none | R's indexed observation; synthesis cites hydrated results | as `lite` | filter + hydration + citations | `auto` with a pin | none | — |
| Search + `maxAgeHours` | RM-F + RM-L | stable in R | live, head copy (ADR-072) or R's | + L4 | + live-fetch gateway | ranking with a pin | none | per-URL omission + notice |
| Search + `snapshotAsOf` (C2) | RM-F + RM-S | stable in R | newest unsuppressed `t_fetch ≤ t` | none | + Snapshot resolver | ranking with a pin | none | dropped + `SNAPSHOT_FILTERED`; a suppression-caused drop is never counted (REQ-B3-30) |
| Search + pin (C2) | RM-P | identical modulo removals | R's indexed observation | frozen | filter + hydration | yes (modulo E) | none | `409 RELEASE_NOT_RETAINED` |
| Contents, cached | RM-C | n/a | content head at C | L1c, L2 | head read | with a pin (C) | none | `CONTENT_NOT_CACHED` or live |
| Contents, live | RM-L | n/a | fetched ≤ 60 s ago, or new | L4 | live-fetch gateway | no | none | per-URL error tag |
| Contents, entity id (view a) | RM-KF render | n/a | one revision at `K_now`; merged id → survivor | L6 | entity and source checks | with a KE pin | none | `ENTITY_NOT_FOUND` |
| Contents, render URL (view b) | RM-R | n/a | one store version; dated URL | L3 | entity and source check | no | none | per-URL error |
| Contents, listing (view c) | RM-R over the KE | n/a | members at `K_now` | L2, L6 | member filter | ids only | none | — |
| Answer | RM-F + generative | none | citations ⊆ hydrated results | as `auto` | as Search + citations | no | SSE: at most one reset | — |
| Agent run (per tool call) | composed | none | per call | L1–L4, L6 | per call + stored-output redaction | lineage only | `seq` replay | — |
| Websets search, enrich | RM-KP + RM-F | none | items deduplicated by entity | L1–L4, L6 | at emission and every item read | no | items tailable | `CURSOR_VERSION_EXPIRED` → re-pin |
| Webset items, events lists | RM-J | n/a | stored items | — | redaction on read | — | keyset (§I.3.8) | `INVALID_CURSOR` |
| Search Monitor run | RM-F over `(r_prev, r_now]` | none | first visible in the window | L5 + L1i | before delivery | no | window cursor | — |
| Websets monitor run | as Websets + window | — | appends items | L5, L1i, L6 | as Websets | no | items tailable | — |
| Agent Monitors (C2) | RM-KF; change-feed cursor | n/a | cells with citations at K | L6 | claim and entity checks; tombstones | no | change-feed cursor | `RESYNC_REQUIRED` |
| Agent Monitors backtest (C2) | RM-KA | n/a | as of `T_tx` | none | current E dominates | yes, modulo E | — | — |
| KE queries (internal) | RM-KF | plan-deterministic at `t` | facts as of `t` | L6 | exact-operator filter | at a pinned `t` | — | — |
| KE enumeration (internal) | RM-KP | `(sort key, entity_id)` | as of K | — | every page | within TTL | KE cursor | `CURSOR_VERSION_EXPIRED` |
| Job create, get, cancel | RM-J | n/a | read-your-writes | — | — | — | keyset | — |
| Eval replays (K1) | RM-P + RM-S + RM-KA | yes, modulo E | as bound | — | current E, diff classified | yes | — | fails only on unexplained diffs |

## §III.7 Publication: web-index releases, observation commit and KE snapshots

**One shape for every stack.** Materialise immutable artifacts → prove them output-complete at an admissible cut → move one fenced, conditional, forward-only pointer with an `op_id` (INV-3, INV-12). Readiness is output-complete, never "input consumed" and never an event-time watermark. Each serving stack has its own protocol, and cross-stack linkage is a versioned feed (§III.8), never a global transaction.

**Requirements.**

- **REQ-A6-05 (MUST)** `stage: S1 (web half at S0)` Each serving stack has its own publication manifest protocol: the web-index release (G5) and KE snapshot promotion (F5). Each has a conditional pointer update with an operation id and readiness evidence at an admissible cut. Cross-stack linkage is a versioned feed contract, not a global transaction. *Acceptance:* X2 shows two publication protocols and the feed contract's version fields (A6-090, A6-091; HD-1). *(source: `08_A6`; stage: the web release lands with REQ-B3-10 at S0, the KE promotion with F5 at S1)*
- **REQ-B3-10 (MUST)** `stage: S0` Web publication follows P1–P7 with the CT-B3-02 manifest, an `op_id`, a fencing epoch and a forward-only registry. *Acceptance:* a crash-injection suite with a crash after each step and recovery per the D6 [§III.7.2] table. *(source: `14_B3` D6; CT-B3-02 is CT-066; ADR-015, ADR-016, ADR-026, ADR-032)*
- **REQ-X11-01 (MUST)** `stage: S1 (read-region clause at S5)` A region's activation of web release `n` waits at most `ke_act_wait_s` (60 s) for its KE `t_safe` over the join scope to reach `K_n.ts`. It then activates `n` with Search's entity joins bound to `K_n`, to the held cut `K_held` (the region's newest bound `K` with `D(K_held) = D(K_n)` and `K_held.ts ≥ K_floor`), or with entity payloads omitted. A request never mixes `K` or `D`. Each activation report carries `ke_gate{waited_s, mode, K_bound}`. *Acceptance:* X11-FD-1 (i)–(iii): `ke_gate.waited_s` ≤ 60 on every release, L1i p99 unchanged in the region, one `K` and one `D` per response, and `K_R` snaps forward at the first eligible release. *(source: `71_X11` D1; ADR-079 item 1)*
- **REQ-B3-11 (MUST)** `stage: S0` Per-document version agreement holds across the views of a tier, with required and optional views declared per tier. *Acceptance:* a manifest checker runs on every release, and a view-lag test shows the old version kept in every view. *(source: `14_B3` D6; ADR-011)*
  - *Amended by ADR-011 item 3:* optional views follow hold-then-degrade: a version is admitted once its required views are complete and either its optional views are complete or `hold_window_s` = 90 s (`H:hold_window_s`) has passed; on degrade the optional view drops the old version through the deletion bitmap. The T0 doc-slot vector on updates is required up to 1,800 s, then optional.
- **REQ-B3-12 (MUST)** `stage: S0` Tier exclusivity holds (INV-17). *Acceptance:* the manifest checker passes on every release, including a re-tier test. *(source: `14_B3` D6)*
- **REQ-B3-13 (MUST)** `stage: S0` A rollback is a forward release that carries current deletion bitmaps. A column rollback is a new desired generation. *Acceptance:* a rollback test with a removal in between keeps the removal. *(source: `14_B3` D6)*
- **REQ-B3-14 (MUST)** `stage: S0` Search hydration and rerank read the observation the release indexed. A live fetch replaces only the content. Contents reads the content head. *Acceptance:* advance a head after a release; Search returns the indexed observation and Contents the head. *(source: `14_B3` D7; ADR-001; ADR-037; ADR-072)*
  - *Amended by ADR-072 item 1:* "a live fetch, or a newer admissible content-head copy that meets the bound, replaces content (disclosed)"; ranking never changes. *Amended by ADR-037 item 9:* the age test measures `now − t_seen`, with `t_seen = max(t_fetch, t_verified)` of the indexed observation at `R`.
- **REQ-B3-15 (MUST)** `stage: S0` Observation commit follows P-OBS (payload, then metadata and outbox in one commit, then acknowledge). Head CAS rules follow D7 [§III.7.3]. *Acceptance:* crash tests at each step; the generation 41/42 race (REQ-A6-03). *(source: `14_B3` D7; ADR-001; ADR-002)*
  - *Amended by ADR-001 D3:* P-OBS is a create-only pack record, or no payload and a pointer observation when the decoded-body digest equals the representation head's; then metadata in one fenced shard group commit whose version log is the outbox; then acknowledge.
- **REQ-B3-16 (MUST)** `stage: S1` The KE uses one commit-timestamp order, atomic multi-partition transactions, per-backend watermarks with heartbeats, `t_safe(B_exact)` reads, exact operators at `t`, and candidate validation. *Acceptance:* a torn-merge test; a stalled-backend test; an L6 staleness-bound test. *(source: `14_B3` D8; ADR-028)*
  - *Amended by ADR-028 (c):* one watermark per partition-replica; `t_safe(scope)` = min over the partitions in the plan's declared scope of (max over replicas of `w`); a partition reached outside the scope is waited on ≤ 50 ms, then the branch fails with `backend_lag`.
- **REQ-B3-17 (MUST)** `stage: S1` KE snapshot promotion builds at a cut, catches up, validates and CASes, retaining the old base for pinned readers. Physical and logical rollback are distinguished. *Acceptance:* a promotion-during-pagination test; a physical rollback test; a compensating-commit test. *(source: `14_B3` D8)*
- **REQ-X11-02 (MUST)** `stage: S1` While Search binds a held cut, entity payloads older than the L7 p99 (3,600 s) carry one `STALE_CONTENT{scope: entities, ke_cut, age_s}` notice. When the held cut would fall below `K_floor` or cross a `D` boundary, payloads are omitted and the response carries `PARTIAL_RESULTS` with `reasons ∋ ke_lag`. *Acceptance:* X11-FD-1 shows the notice from 60 min onward, the omission once the budget is spent, and no payload served below `K_floor`. *(source: `71_X11` D1; ADR-079 item 2)*
- **REQ-B3-18 (SHOULD)** `stage: S1` The KE MVCC window (PROPOSED ≈ 1 h) and base retention (PROPOSED 7 days) are B2 parameters, and the GC horizon respects live cursors. *Acceptance:* B2 worksheet rows; a GC-with-open-cursor test. *(source: `14_B3` D8, D10; ADR-028)*
  - *Amended by ADR-028 (b):* the GC horizon is `K_floor` (§III.9.2), with one budget and an alarm at `now − K_floor > 45 min`.
  - *Amended by O5-ke-query-6:* the 45-min alarm reads the age of the non-window terms, `now − min(oldest K_R in the hot binding window, oldest timestamp pin)`, as REQ-F5-07 does for `K_R` (§III.9.2); the MVCC-window term always sits about one window behind `now`, so an alarm on `now − K_floor` would always fire.
  - *Worksheet rows (O5-ke-query-5; DI-205 applied in worksheet v4 by ADR-079 item 15):* `H:ke_mvcc_window_h` 1 h, `H:ke_base_interval_h` 12 h and `H:ke_base_retention_days` 7 days; `H:ke_bases_retained` 14 bases per region and `H:ke_base_bytes_retained` 897.0 TB in all regions, worst case with no early collection, at `H:cost_ke_bases` $16.7k/month list; the delta budget `H:ke_delta_budget_bytes` 172.8 GB per replica, `H:ke_delta_budget_fill` 32.1% of the RAM headroom under the fill cap (`73_X13`; `71_X11` D10).

### §III.7.1 The web release manifest (CT-066)

Immutable and content-addressed, written once:

```
ReleaseManifest {
  release_id n, parent n-1, created_at, input_cut: doc-table version V_n,
  ke_cut: K_n = (ts, D),                  // from the renderer's RenderProgress rows (ADR-026 point 8)
  tiers: { tier -> { views: { lexical | vector@generation | filter/metadata | features | doc->obs | entity-links
                              -> { segment ids, deletion-bitmap version } } } },
  components: { dedicated index id -> version + its own input cut },   // view (d)
  models: model set(s) M per vector view, reranker, highlights model;  router release (ADR-016, ADR-032)
  readiness: [ per (tier, view) output-complete record at V_n ],
  op_id, publisher_epoch
}
```

### §III.7.2 The protocol P1–P7 (G5 implements, §VIII.5)

Δ = 60 s (`H:release_delta_s`). Every step is idempotent.

| Step | Action | A crash after it leaves | Recovery |
|---|---|---|---|
| P1 cut | choose a committed doc-table version `V_n`; the document-complete set Δₙ = documents whose required-view artifacts for one observation are committed by `V_n` and differ from `R_{n−1}` | nothing visible | restart the cut |
| P2 build | per tier and view: delta segments for Δₙ, plus deletion bitmaps over inherited segments (superseded versions, tier moves, known suppressions) | orphan segments | GC after a grace period |
| P3 readiness | each view writes `{view, V_n, segment ids, doc count, checksum}`, output-complete for Δₙ | orphan readiness records | GC |
| P4 manifest | write `M_n`, put-if-absent | an orphan manifest | GC |
| P5 publish | CAS `registry.current: n−1 → n` with `op_id` and the fencing epoch; the registry rejects a stale epoch and never moves backwards | a published `n`, response possibly lost | look up `op_id` in the registry history; never re-publish |
| P6 activate | per region, replicas prefetch and check segments, flip their pointer and report `{replica, n, M, t_act}` (CT-075); a region waits ≤ `ke_act_wait_s` (`H:ke_act_wait_s` 60 s) for its KE `t_safe` ≥ `K_n.ts`, then activates with a held cut or omitted entity payloads (REQ-X11-01, -02) | a mix of `n−1` and `n` replicas | allowed: each request binds one release; replicas converge forward |
| P7 retire | after the hot binding window and pin retention, unreferenced segments are collected | — | GC respects in-flight bindings and pins |

**Rules.**
- **Per-document agreement (INV-11).** Within a release, every view of a tier that contains `doc_key d` indexes the same observation of `d`. Required views: lexical, filter/metadata, doc→obs and the overlays. Optional views lag only by lacking a document, never by holding an older version (hold-then-degrade, ADR-011). A GPU backlog delays one document's freshness and never splits it across versions.
- **Tier exclusivity (INV-17).** A tier move is an add plus a deletion-bitmap entry in the same manifest.
- **Components.** View (d) indexes are manifest components with their own input cut; the manifest fixes the combination, and the checker rejects a component whose vector keys carry a different `D` from `K_n` (ADR-026 point 8).
- **Model and index compatibility.** A vector view names its query encoder; during a migration a release may carry two generations and the router uses only matched pairs (INV-108, INV-154).
- **Regions.** The home region builds and publishes; read regions replicate manifests and segments and activate independently. Release ids are global; activation is per region (§III.13).
- **Rollback** is a forward release that re-points components to an earlier release's segments and carries current deletion bitmaps (INV-4). A column rollback is a new desired generation, then a new release.
- **The KE activation gate is bounded** (`71_X11` D1; ADR-079 item 1, amending ADR-026 item 8; O5-end-to-end-5). A region waits for its KE at most `ke_act_wait_s` = 60 s per release (2 × the L6 p99, equal to Δ and to `H:bud_l1_reserve`, so a held activation never consumes more than the L1i slack). It then binds `K_R(region, n)` = `K_n` if `t_safe(join scope) ≥ K_n.ts`, else the held cut `K_held` (the newest `K` already bound in the region, with `D(K_held) = D(K_n)` and `K_held.ts ≥ K_floor`), else activates `n` with entity payloads omitted. The join scope is the partitions of the types H5 joins (§III.7.5). Activation never waits on the KE longer than 60 s, so L1i needs no exclusion reason; CT-075 activation reports carry `ke_gate{waited_s, mode ∈ normal | held | omitted, K_bound}`. At the first release whose `K_m.ts ≤ t_safe(join scope)` the region snaps `K_R` forward. The drill is X11-FD-1.

**The atomicity table.**

| Boundary | Atomic? | What a reader may observe | Bound |
|---|---|---|---|
| tiers × views of one region and release | yes | — | INV-11, INV-17 |
| a result's ranking vs its inline content | yes, unless content is replaced (live fetch or head copy) | newer content than was ranked, disclosed by `observedAt` | §III.7.3 |
| web release vs content heads | no | `/contents` newer than `/search` | L1c vs L1i |
| web release vs dedicated indexes | fixed combination | a component slightly older or newer | component cuts in the manifest |
| web release vs KE | no; Search is release-aligned at `K_R` | Search's entity payload older than `/contents` (FS-24) | L7; the token names both |
| replicas in a region | no | `n`, then `n−1` on consecutive requests | activation lag p99 ≤ 60 s (PROPOSED); the token |
| regions | no | a second-region (us-east4) response older than a home one | per-region L1i; a team's requests go to its affinity region, and region-scoped tokens stay in their issuing region (INV-10) |
| removal vs anything | no; always current | a suppressed item disappears from a pinned replay | RM1; INV-4 |
| job store vs indexes | no | a stored output cites a superseded release | tokens in the step log (INV-5) |
| payload vs metadata | metadata and outbox commit together, payload first | an invisible orphan pack record | GC |

### §III.7.3 Observation commit, content heads and hydration

- **P-OBS v2** (ADR-001 D3; E1 implements, §VI.1): (1) write the payload as a record of a create-only pack, or, when the decoded-body digest equals the representation head's digest, write no payload and commit a pointer observation (`dedup_of = head`); a 304 commits a validation observation; (2) commit the metadata in one fenced shard group commit whose version log is the outbox (CT-074); (3) acknowledge the work item. A crash between (1) and (2) leaves an invisible orphan; between (2) and (3), a redelivery deduplicated by the observation's dedup key.
- **Heads.** The representation head of `(url_key, profile)` advances by CAS on generation, only for an admissible observation, forward only (INV-12); a failed newer attempt never blocks an older success (FS-19). The content head is W1 within the primary representation (ADR-001 D1). Admissible means not suppressed, not noindex, not requester-only, and for a user fetch `shared_head = true` under ADR-002.
- **Hydration.** Search's text, highlights and summary come from the observation the bound release indexed, and the reranker reads the same one: what was ranked is what is shown (INV-11, INV-122). Under `maxAgeHours`, a live fetch or a newer admissible head copy that meets the bound replaces content only, disclosed (ADR-072). Contents (cached) reads the head at `C`; Contents (live) reads the live observation.
- **Retention.** A payload referenced by a retained release, pin or cursor is retained through its retention root (CT-132); a purge overrides retention (INV-4), and the item is suppressed before the purge, so it is never hydrated.

### §III.7.4 KE publication (F5 implements, §VII.5)

1. **Commit clock.** Every KE transaction commits at one timestamp from a monotone, batched commit-timestamp service.
2. **Atomic transactions.** A multi-partition transaction is visible in every backend at exactly `ts_c` or not at all, so an ER merge never shows the redirect without the moved per-source claims (no torn merge, FS-11).
3. **Ordered live updates.** Each backend applies the commit log in `ts` order per partition, idempotently (skip `ts ≤ applied`; INV-13), publishes an applied watermark `w` per partition-replica, and heartbeats when idle.
4. **The safe read timestamp.** `t_safe(scope)` = min over the plan's partitions of max over replicas of `w` (ADR-028 (c)). The scope is the plan's declared `scope` (`types[]`, tenant overlay, region; `33_F5` §4.1), fixed at admission (`33_F5` D5). A partition reached at run time outside it is waited on ≤ 50 ms, then the branch fails with `backend_lag`. One stalled partition of a type therefore ages every plan that declares that type, and no other plan (`33_F5` D5, option (b)). **The in-scope stall ladder** (`71_X11` D2; ADR-079 items 3–4, amending ADR-028 (c); O5-ke-query-3): with `a = now − t`, a KE-native plan is served normally while `a` ≤ the L6 p99 (30 s); served with `coverage.reasons ∋ stale_bind{K_read, age_s}` while `a` ≤ `ke_mvcc_window_h + ke_stall_tolerance_h` (1 h + 6 h); and refused with `backend_lag` beyond that, because `t` is then below `K_floor`, so a plan never reads unbound (REQ-X11-03, §VII.5). F5 re-seeds a partition whose every replica has stalled within 30 min of detection, and quarantines a poison record for a compensating commit (REQ-X11-04). Exact operators read MVCC state at `t`; candidate-recall operators read their latest index and every candidate is validated at `t`, so every returned fact is as of `t` and a recall backend's lag costs only measured recall.
5. **Versions.** `K = (ts, D)`, where `D` names the active KE projection definitions; a plan never mixes `D` values (ADR-028 (a)).
6. **Snapshot promotion.** Build a base at cut `c` → catch up over `(c, now]` → validate, including K1 and F6 gates → CAS the routing pointer with `op_id` and fencing epoch. The old base is retained for pinned readers. Bases are cut every 6–24 h (`H:ke_base_interval_h` 12 h at the design point) and retained 7 days (`H:ke_base_retention_days`); fine-grained versions are retained ≈ 1 h (`H:ke_mvcc_window_h`; PROPOSED). Retained bases live on the colder object-storage path (`33_F5` §7.8 and N16, priced at the object-store standard class): `H:ke_bases_retained` 14 per region and `H:cost_ke_bases` $16.7k/month list, worst case. As sized, each base is the hot set plus the support index in each read region: `H:ke_base_bytes_retained` 897.0 TB = `H:ke_bases_retained` × (`H:ke_hot_bytes` 8.03 TB + `H:ke_support_index_bytes` 24.0 TB) × `H:regions_read` 2, so ≈ 32 TB per base, with no file sharing (`71_X11` D10). `H:ke_hot_bytes` excludes the warm-tier share (`ke_warm_share`), so the sized bases hold no warm-tier types (O6-ke-hybrid-6). A base cut never passes `K_floor`: while the floor is held, promotion cuts at `min(planned cut, K_floor)` (ADR-079 item 11).
7. **Rollback.** Physical: a promotion CAS forward to a retained base of the same logical state. Logical: compensating commits, never time travel, because consumers have already observed the revisions.
8. **Read-time removal.** Exact operators drop per-source claims whose source is suppressed and drop suppressed entities; a fragile KE statement with a suppressed support reads `unknown(reason = support_removed)` until recomputed (ADR-028 (e)).

### §III.7.5 The web ↔ KE seam

The entity-page renderer (G5, §VIII.5) consumes FC-2 in `rev` order and commits each page as a synthetic observation with `source_class = ke` and `obs_id = H(entity_id, rev, render_version)`; the head for its `doc_key` advances by CAS on `rev` (INV-13). `ke_cut K_n` = min over FC-2 partitions of `live_complete_through` among progress rows with `at_docs_version ≤ V_n`, recorded as `(ts, D)`. Backfill renders (promotion or template causes) run on the render backfill path (ADR-073 (b)), lag by at most `B_max` = 7 days (PROPOSED) and are disclosed; `ke_cut` advances over the live render path only (ADR-026 points 5, 8, 9). FC-1 never emits `source_class = ke`, so the KE never extracts from its own pages.

**The held cut** (`71_X11` D1; ADR-079 items 1–2; REQ-X11-01, REQ-X11-02). When a read region's KE lags `K_n.ts` past the 60 s activation wait, Search's entity joins bind the held cut `K_held`, and the read-set token names it (CT-065 carries `K_R` apart from `R`). While `now − K_held.ts` ≤ the L7 p99 (3,600 s) the staleness is inside what L7 already promises (FS-24). Past that, Search carries one `STALE_CONTENT` notice with `details{scope: "entities", ke_cut, age_s}` in both profiles (§I.3.9). When the held cut would fall below `K_floor` (the delta budget is spent: `H:ke_stall_tolerance_h` 6 h past the MVCC window) or `D(K_n) ≠ D(K_held)`, the region activates `n` with entity payloads omitted (no `entities[]` on results; `PARTIAL_RESULTS` with `details.reasons ∋ ke_lag`). A `D` boundary goes straight to omission, because a request never mixes `D` (ADR-028 (a)). The metrics are `ke_gate_mode`, `ke_join_cut_age_s` and `ke_gate_waited_s`; the 45-min and 80%-budget alarms name the term that holds the floor (§III.9.2).

**Aligned job pins** (`71_X11` D7; ADR-079 item 12; REQ-X11-11). A job that needs one cross-stack view may bind its KE reads at the `K_R` of the web release it bound: a timestamp pin at `K_R.ts` with `D = K_R.D`. It is allowed only while `now − K_R.ts` ≤ the timestamp-pin hard cap (the MVCC window), and the KE cursor holds `K_floor` through its pin term. On `CURSOR_VERSION_EXPIRED` the job re-binds both stacks together (a new `R` and that release's `K_R`), deduplicates by `doc_key` and `entity_id`, and never re-pins one stack alone. Jobs otherwise keep `t_safe(B_exact)` at admission. Because `K_R` trails `now` by the render lag, an aligned pin starts part-aged (≈ 50 min of traversal left at the L7 p50). **A global strict mode** (one transaction or cut across the web index and the KE) **is a non-goal** (HD-1).

## §III.8 View shapes and cross-stack feeds

**Requirements.**

- **REQ-A4-06 (SHOULD)** `stage: S0` Query-demand aggregation is a privacy-safe (ZDR-compatible, aggregate-only) contract feeding crawl priority, corpus admission, vertical prioritization and eval seeding. *Acceptance:* a contract with no raw-query retention and named consumers (F13, F14). *(source: `04_A4`; CT-018, CT-088)*
- **REQ-B3-19 (MUST)** `stage: S1` FC-1 (CT-B3-04): the fields, per-document generation order, in-band withdrawals, cut-based backfill, PROPOSED 7-day retention, and `RESYNC_REQUIRED`. *Acceptance:* a replay test; a lag-past-retention test. *(source: `14_B3` D9; CT-B3-04 is CT-068; stage: FC-1's first consumer is F2, §VII.2; ADR-031; ADR-049 §7)*
  - *Amended by ADR-031 and ADR-049 §7:* the inbound contract on F2's side (artifact keys, vendor dedup without `delivery`), and the owned `withdraw(basis)` emitter for parse-derived directives.
- **REQ-B3-20 (MUST)** `stage: S1` FC-2 (CT-B3-05): per-entity `rev` order, the status records, and `ke_cut` recording with its output-complete definition. *Acceptance:* a rev-order test; a merge and split test; a `ke_cut` correctness check. *(source: `14_B3` D9; CT-B3-05 is CT-069; ADR-026)*
  - *Amended by ADR-026 points 2, 8:* the FC-2 record gains `lane ∈ {live, backfill}` and `cause`, its `render_inputs_ref` is a content-addressed `RenderInputs` artifact, and `ke_cut` is computed from `RenderProgress`.
- **REQ-B3-21 (MUST)** `stage: S6` FC-3: per-key `seq` order; the render records the store and template versions; an undated URL resolves to the entity-local date and returns the dated URL. *Acceptance:* a render-determinism test; a date-resolution test. *(source: `14_B3` D9; live stores are C2)*
- **REQ-B3-22 (MUST)** `stage: S1` Every vertical's view-shape declaration (CT-B1-14) carries D9's [§III.8] consistency fields. *Acceptance:* a declaration lint. *(source: `14_B3` D9; CT-B1-14 is CT-040)*

**The four view shapes** (HD-1; `14_B3` D9):

| View | What it is | Produced by | Version source | Lane |
|---|---|---|---|---|
| (a) entity pages in the web index | a rendered page per live entity, indexed like a document | G5 renderer from FC-2 (§VIII.5) | `K_R` via `ke_cut` | L7 |
| (b) render-on-request | a page rendered from a live store; nothing indexed beyond optional discovery stubs | live stores, FC-3 (§VII.5) | store applied version | L3 |
| (c) ephemeral listings | a listing rendered from the KE geo backend, members filtered by current `E` | FC-4 (CT-208) | `K_R` in Search, `K_now` on `/contents` | L2, L6 |
| (d) dedicated indexes | vertical indexes published as release components | FC-4 (CT-207) → G5 | component cut in the manifest | L1i |

**View-shape declaration** (extends CT-040): every vertical declares `{view shape, freshness lane, read mode, version source (R | K_R | K_now | store version), re-fetch determinism, removal check point}`.

**The feed contracts.** Each is at-least-once, carries pointers and keys (never blobs), is ordered per key, is versioned, and is backfillable from an admissible cut.

| Feed | CT · owner → consumer | Record | Order | Removal | Retention, backfill |
|---|---|---|---|---|---|
| FC-1 docs → KE | CT-068 · E2 (§VI.2) → F2 (§VII.2) | `{doc_key, obs_id, generation, t_fetch, t_pub, digest, artifact keys, table version, op: upsert \| withdraw}`; every processed document before selection | per `doc_key` by generation | in-band `withdraw(basis)`; the deny set stays the read-time authority | 7 days (`H:fc1_retention_days`), then `RESYNC_REQUIRED` and a rebuild from a removal-clean snapshot; backfill from snapshot `V` plus the feed |
| FC-2 entity revisions → renderer | CT-069 · F5 (§VII.5) → G5 (§VIII.5) | `EntityRevisionCommitted{entity_id, type, schema_version, rev, ke_commit_ts, status, changed_fields, render_inputs_ref, lane, cause}` | per entity by `rev` | `suppressed` status; field filter on CT-378 | template change = new `render_version`, re-rendered as a backfill |
| FC-3 live stores → serving | CT-070, CT-210 · F5 → H2 | store events; renders record `{store_version, template_version, t_render}` | per key by `seq` | entity and source check at render | live stores keep no history |
| FC-4 KE → serving, views (c), (d) and joins | CT-207, CT-208; CT-187 · F5 → H2, G5 | listing plans; entity documents; entity-link rows `(doc_key, entity_id, role, confidence, ke_cut)` | per key | `render_deny_epoch` and probe keys per support (ADR-049 §1–§2) | at the release's `K_n` |

**Inputs that bypass the web-document table.** Vendor deliveries and live feeds enter the KE from the observation layer directly, with their own identities and clocks (REQ-A7-01); a truncated vendor snapshot never implies deletes (INV-78).

**Demand aggregation** (REQ-A4-06). Serving emits demand aggregates (CT-018, owner H2) and `ServedDocAggregate` (CT-088, owner H5). They are aggregate-only, ZDR-excluded and k-tenant gated (INV-30), and they feed C1/C2 priority, D3 admission, vertical prioritisation and K1 seeding.

**Agentic write-back (HD-8, C3).** Verified job claims enter the observation layer as source class `agent_job` with key `(job_id, step, claim hash)` and a lower trust class; nothing bypasses the publication protocols (ADR-047 §7).

## §III.9 Cursors and stable pagination

**Requirements.**

- **REQ-B3-23 (MUST)** `stage: S1` The KE enumeration cursor (CT-B3-08) is per D10 [§III.9.1], with `CURSOR_VERSION_EXPIRED` and no silent re-bind. *Acceptance:* a traversal-under-promotion test; an expiry test. *(source: `14_B3` D10; CT-B3-08 is CT-072; ADR-028)*
- **REQ-X11-06 (MUST)** `stage: S1 (job defaults at S3)` At cursor open the caller declares `traversal_wall_s` or `pin`. The router gives a timestamp pin when `traversal_wall_s` ≤ 1,800 s and a base pin otherwise, with the D4 class defaults when nothing is declared. Page 1 returns `pin_kind` and, for base pins, `base_cut` and `base_age_s`. *Acceptance:* a conformance table per caller class; a base-pinned page shows `base_age_s`; an under-declared timestamp pin expires explicitly at the hard cap. *(source: `71_X11` D4; ADR-079 item 6)*
  - *Amended by ADR-080 item 11 (Q-47(3); ADR-079 item 6 as amended; O6-ke-hybrid-2):* until a base reader exists (OQ-496), every traversal gets a timestamp pin. A declared `traversal_wall_s` above 1,800 s, `pin: base`, or a base-pin class default (Websets search and enrichment, Agent Monitors backfill, exports) is served by a timestamp pin with checkpoint, re-pin and dedup on `entity_id` (REQ-I3-06); on `CURSOR_VERSION_EXPIRED` the job resumes after its checkpointed keyset position at a fresh pin. Page 1 returns `pin_kind = timestamp`, so the substitution is disclosed (INV-8). INV-14's single-version guarantee then holds per pin segment (RK-313). Base pins return once F5 specifies the base reader with its page target, cost line and admission rule; retained bases stay for the KE's own repair and for `K_floor`. *Acceptance (added):* a caller declaring `traversal_wall_s: 7200` or `pin: base` gets `pin_kind = timestamp` on page 1, and a forced `CURSOR_VERSION_EXPIRED` resumes after the checkpoint with no `entity_id` returned twice.
  - *Amended by ADR-080 item 10 (Q-47(2); O6-ke-hybrid-1):* a `scope.tenant` cursor takes a timestamp pin whatever `traversal_wall_s` it declares. Tenant partitions keep no retained bases, so base pins never cover tenant data and LT3 shreds no tenant base; a longer traversal checkpoints and re-pins (REQ-I3-06), and REQ-O6-202's per-page tombstone check runs at every pin. *Acceptance (added):* a `scope.tenant` cursor declaring `traversal_wall_s` above 1,800 s returns `pin_kind = timestamp`.
- **REQ-X11-11 (MAY)** `stage: S3` A job may bind its KE reads at its web release's `K_R` (an aligned timestamp pin) while `now − K_R.ts` ≤ the timestamp-pin hard cap. On expiry it re-binds both stacks together and deduplicates. A global strict mode is a non-goal. *Acceptance:* a Websets fixture whose `entities[]` and KE criteria agree at one `K_R`; an expiry test shows a joint re-bind and no single-stack re-pin. *(source: `71_X11` D7; ADR-079 item 12)*
  - *Amended by O6-coverage-fidelity-10:* the Websets fixture takes a `<ROW>-FX-<n>` id in CT-383 when its owner stage registers it, under REQ-X10-11 and §XV.10's rule for fixtures named without an id.
- **REQ-B3-24 (MUST)** `stage: S0` Change-feed cursors deliver at least once with per-key monotone versions, retain tombstones at least as long as the feed, and return `RESYNC_REQUIRED` past the horizon. *Acceptance:* a lag-beyond-retention test that shows no missed tombstone. *(source: `14_B3` D10; builder E4, §VI.4)*
- **REQ-B3-25 (MUST)** `stage: S4` The Monitor window cursor runs on release ids. Run completion commits the window and the outbox together, and a cancelled run commits nothing. *Acceptance:* a cancellation-gap test and a duplicate-run test. *(source: `14_B3` D10; Monitors are C1; ADR-015 item 4)*

### §III.9.1 The continuation contracts

All are opaque, integrity-protected and parameter-bound, and none carries authority (INV-14).

| Contract | Token encodes | Guarantee | Validity | Past validity |
|---|---|---|---|---|
| KE enumeration cursor (CT-072; Websets, Agent list-building, Agent Monitors) | plan fingerprint, pinned K (timestamp; base + timestamp once the base reader exists, OQ-496), last sort key + `entity_id` tiebreak, filter hash, tenant, region, issued and expiry times, format | one KE version across pages; no item twice; order `(sort key, entity_id)`; for exact plans no surviving item skipped; recall-bounded plans disclose the bound | pages of ≤ 1,000 items at the KP-5 target, p50 ≤ 150 ms and p99 ≤ 1,000 ms (`33_F5` D10, §2.3); idle TTL 15 min; hard cap ≤ the MVCC window for timestamp pins, ≤ base retention for base pins (PROPOSED); a base pin reads `base_cut` from the colder path with no latency guarantee (`33_F5` §7.8). **pin choice** (`71_X11` D4; ADR-079 item 6; REQ-X11-06): the caller declares `traversal_wall_s` or `pin ∈ {timestamp, base}`; ≤ 1,800 s takes a timestamp pin, longer a base pin; undeclared defaults are timestamp for Search listings, Answer, Contents listing re-fetch and Agent list-building inside one step, and base for Websets search and enrichment, Agent Monitors backfill, exports and other long-running jobs; page 1 returns `pin_kind` and, for a base pin, `base_cut` and `base_age_s`. **Until the base reader exists (OQ-496; Q-47(3); ADR-080 item 11)**, every request that would take a base pin (a declared `traversal_wall_s` above 1,800 s, `pin: base`, or a base-pin class default) is served by a timestamp pin with checkpoint, re-pin and dedup on `entity_id` (REQ-I3-06), disclosed by `pin_kind = timestamp`; `scope.tenant` reads are timestamp-only, because tenant partitions keep no retained bases (Q-47(2); ADR-080 item 10). A ranked cursor ends at its frozen list (≤ 10⁴ ids) with `exhaustive = false` and the plan's recall bound (REQ-X11-05). Open cursors are capped per job and per tenant, refused with `CURSOR_LIMIT_REACHED` (REQ-X10-10, §XI.1) | `CURSOR_VERSION_EXPIRED{reason ∈ ttl, promotion, cursor_state_lost, cap}`, never a silent re-bind or recompute; an explicit `continueAtLatest` re-issues at the current version, flagged |
| Public list cursors (CT-046) | Part I's encoding | keyset stability; ascending lists tailable | while the parent exists | `400 INVALID_CURSOR` (§I.3.8) |
| Agent event replay (CT-047) | `Last-Event-ID` = `(jobId, seq)` | gap-free `seq` order | the run's event retention | exact Part I behaviour |
| Change feeds (KE change feed; Agent Monitors `/changes` C2; FC-1/FC-2 consumers; CT-073) | partition, commit ts or LSN, format | at-least-once, ordered per key, monotone `version`; consumers deduplicate on `(key, version)` (INV-16); tombstones delivered | tombstone retention ≥ feed retention | `RESYNC_REQUIRED` with a snapshot handle; never a silent resume |
| Monitor window (CT-076) | the last release id committed by a completed run, `r_prev` | a run retrieves documents whose `first_visible_release ∈ (r_prev, r_now]` from G5's release-stamp columns (CT-268); completion commits `r_now` and the outbox together | the monitor's life | — |
| Search beyond 100 results | none | one response at one read set; Search has no cursor | — | — |

### §III.9.2 Rules

- **Removal on every page.** Each page re-checks the current `E`; keyset positions are sort keys, not offsets, so a mid-traversal suppression skips nothing else (FS-07).
- **Tenant deletes on every page** (O6-ke-hybrid-1; INV-4's tenant reach; LT2). A read with `scope.tenant`, at any pin (timestamp, `stale_bind` or base), checks each returned tenant-sourced KE statement's `source_key` against the corpus's current tombstone watermark (CT-394) per page and per plan, as the index path does whatever `TC` is bound (§III.10.2). A KE statement whose only support is a deleted document is treated as absent, and a row whose match depended on it is dropped as a removal is (keyset-safe). The current `E` includes `tenant_corpus` suppressions, so a corpus or team delete reaches the same pages. Tenant partitions keep no retained bases, so a `scope.tenant` read binds a timestamp pin only, a longer traversal checkpoints and re-pins (REQ-I3-06), and the per-page check runs at every pin (Q-47(2); ADR-080 item 10; REQ-X11-06 as amended).
- **Monitor cancellation.** A cancelled or superseded run commits no window, so the next run covers `(r_prev_committed, r_now]` with no gap (FS-17).
- **The KE GC horizon** (ADR-028 (b), as amended by ADR-079 item 11): `K_floor = min(K_ref − MVCC window, oldest K_R among releases inside the region's hot binding window, oldest live timestamp-pinned cursor or job pin, max(min over stalled partitions of w, K_ref − MVCC window − ke_stall_tolerance_h))`. The fourth term keeps a stalled type readable for KE-native plans, and Search's held cut readable, for as long as the budget allows (REQ-X11-15, §VII.5). One budget covers the four terms: `H:ke_delta_budget_bytes` 172.8 GB per replica, sized over the base interval, the MVCC window and `H:ke_stall_tolerance_h` 6 h (`H:ke_delta_budget_fill` 32.1% of the RAM headroom under the fill cap; REQ-X13-03 refuses a regeneration that exceeds it); an alarm fires when `now − min(oldest K_R in the hot binding window, oldest timestamp pin) > 45 min` (the REQ-F5-07 form; the MVCC-window term is excluded from the age test because it always sits about one MVCC window behind `now`; a timestamp pin still within its hard cap, aligned job pins included, is excluded too, because a compliant aligned pin can be ≤ 60 min old (§III.7.5), and an under-declared pin, older than its declared `traversal_wall_s`, alarms instead; O6-ke-hybrid-8) and at 80% of the delta budget, naming the term that holds the floor (O5-ke-query-6). A cursor holds `K_floor` only through a timestamp pin; base pins read retained bases, and until the base reader exists (OQ-496) no cursor takes one (ADR-080 item 11). `K_ref` is `now`, except in FROZEN mode, where it is the region's newest replicated KE version.
- **Cost control.** Open KE cursors are admission-controlled per tenant (§XI.1), and job cancellation releases them (ADR-044).

## §III.10 Removal and suppression

**Requirements.**

- **REQ-A6-06 (MUST)** `stage: S0` Visibility/tombstone state per logical key survives compaction and the replay horizon. The current removal policy overrides every pinned, historical (Snapshot) and cached read. *Acceptance:* tests show (i) a delayed revision-8 event after revision-9 withdrawal stays invisible after compaction; (ii) a removed URL is absent from a pinned-cursor page and a snapshot read (A6-088, A6-129; REQ-A4-04). *(source: `08_A6`)*
- **REQ-B3-26 (MUST)** `stage: S0` The suppression record (CT-B3-07) and D11's [§III.10] reach table hold. The deny set is enforced before the top-k cut and at hydration, at every enforcement point, and is never pinnable. *Acceptance:* the remove-then-read matrix across §3 [§III.6.5]. *(source: `14_B3` D11; CT-B3-07 is CT-071; ADR-049)*
  - *Amended by ADR-049 §1–§4:* derived and rendered copies are probed on their sources' keys: entity pages and view (d) documents field by field on CT-378 `support_sources` with whole-page fallback, and copy classes 31–34 (external processors, I3 novelty memory, I5's example index, the I4 citation index CT-376) are registered enforcement points.
  - *Amended by O5-end-to-end-1:* the remove-then-read matrix runs once per scope (`url`, `url_prefix`, `host`, `content_digest`, `entity`, `source`, `claim`), each case proving that a candidate is matched through its probe-key tuple (§III.10.1).
  - *Amended by ADR-080 item 13 (Q-47(5)):* tenant corpus stores (segments, payload and content records, tenant KE partitions) are copy class 35, a registered enforcement point with per-store purge receipts (REQ-E5-24).
- **REQ-B3-27 (MUST)** `stage: S0` Enforcement points fail closed past `D_max` (PROPOSED 10 min). Restores and replays load the deny set first. *Acceptance:* a deny-lag test; a restore test. *(source: `14_B3` D11; ADR-048)*
  - *Amended by ADR-048 item 3:* an enforcement point's freshness is the newest quorum heartbeat it has applied; a replica whose newest applied heartbeat is older than `D_max` stops serving and drains, so a home outage alone does not trip fail-closed.
- **REQ-B3-28 (MUST)** `stage: S0` RM1 p99 ≤ 15 min and RM2 ≤ 30 days (PROPOSED; K3 ratifies). Noindex takes the fast path at acceptance. A purge is a logical delete, then snapshot expiry, then vacuum, then verification. *Acceptance:* the RM1 and RM2 metrics; a purge-verification audit; a time-travel-after-purge test returns nothing. *(source: `14_B3` D11; ADR-049 §6; ADR-059 §2)*
- **REQ-B3-29 (MUST)** `stage: S0` Robots.txt handling is exact (F10): a Disallow stops crawling within 24 h and does not de-index; a 5xx robots.txt means complete disallow. *Acceptance:* C3 tests. *(source: `14_B3` D11; builder C3, §IV.3)*
- **REQ-B3-30 (MUST)** `stage: S0` No response discloses an individual suppression. *Acceptance:* a schema and content test on suppressed reads. *(source: `14_B3` D11)*
  - *Amended by O5-end-to-end-10:* the acceptance includes a Snapshot case: a `content_digest` suppression that leaves no unsuppressed version ≤ `t` drops the candidate without counting it in `SNAPSHOT_FILTERED` (§III.6.5).

### §III.10.1 The suppression record (CT-071; owner K3, §XII.3)

Append-only, idempotent on `(scope, basis, request id)`:

```
Suppression {
  id, epoch e,
  scope: url | url_prefix | host | content_digest | entity | source (vendor/feed) | claim
         | tenant_corpus (C3; additive, ADR-077; scope_key H(team_id, corpus_id), basis tenant_delete),
  scope_key: H128 of the canonical scope string (clear text only under legal hold),
  basis: noindex | owner_request | legal_takedown | erasure | policy | vendor_withdrawal | tenant_delete (C3)
         | court_order | usage_pref,   // additive values (ADR-048 item 5); sub-bases erasure:objection, policy:<category>
  reach: derived from basis, region_scope: global | <region>,
  t_rm_accept, state: active | lifted, lifted_by?
}
```

CT-071 changes only by additive enum values (Q-38 C6). **Matching** probes each candidate's probe-key tuple (ADR-049 §1): its `doc_key` and the literal URL's `url_key`, the URL's host key and path-prefix keys, the observation's content digest and `source_key`, and, at the KE query engine, the claim and entity keys. Derived copies resolve their `support_sources` to the same tuple, so one probe function serves primary and derived reads. **A corpus document's tuple** (C3; O6-e2e-crawl-9; REQ-X9-15): its `content_digest` is the §III.4.1 body digest (SHA-256) over the stored decoded body for `origin: fetch` and over the uploaded bytes for a push; a document that entered by `documents:fetch` also carries the `url_key`, host key and path-prefix keys of its final URL after redirects, under policy p₀ (§IV.1.5), so host- and prefix-scope suppressions reach it. Suppressing a canonical triggers re-election at the next cut (ADR-008 item 4). **OQ-493** (was GAP-III-4, O5-end-to-end-1; minted by Q-47(13), ADR-080 item 21): the path-prefix depth probed per candidate has a working cap of 8 path-prefix keys per candidate, PROPOSED and measured at build (owner K3/E5; O6-e2e-crawl-3). The deny-set probes per candidate counted in the deny-probe budget (§XII.3) scale with that depth.

### §III.10.2 Reach by basis

"S" = suppressed at read time; "P" = purged within RM2.

| Basis | Index, Search, cached Contents, Snapshot, pins, caches | KE | Entity pages | Live fetch | Stored job outputs | Purge |
|---|---|---|---|---|---|---|
| noindex | S | support withdrawn | re-render | allowed for the requester only; never admitted to a shared head or cache | S | not required; history keeps it, suppressed |
| owner request, legal takedown, erasure | S | S + withdrawn | S | blocked (`SOURCE_NOT_AVAILABLE`) | S; quotes and citations removed (ADR-049 §5) | P |
| policy | S | withdrawn | re-render | per policy class | S | per class |
| vendor withdrawal | S (vendor records) | support withdrawn, not the entity | re-render | n/a | — | per contract |
| entity (erasure about a person) | the entity page S; entity id answers as not found | entity S; id reserved, never reused (INV-9) | S | n/a | items of that entity S | P |
| tenant delete (C3) | a document delete: the corpus tombstone log (CT-394), enforced at read time against the current watermark whatever `TC` is bound, LT2 p99 ≤ 30 s, and a replica past `D_max_corpus` = 5 min stops serving the corpus (REQ-X9-13); a corpus or team delete: CT-071 `tenant_corpus` through the quorum, unbound within RM1, then crypto-shredding ≤ 24 h (LT3; REQ-X9-14). No hold defers either path; a copy under a legal preservation obligation moves to the sealed legal-records store first, under that store's key (Q-50; ADR-081 item 1) | S (the per-page tombstone-watermark check, §III.9.2) + claims withdrawn from the tenant KE partitions | — | — | citations redacted at read; stored quotes purged ≤ 24 h after `t_tenant_del` (class 21; Q-47(5), ADR-080 item 13) | P: bytes ≤ 24 h, with class-35 purge receipts (REQ-E5-24; ADR-080 item 13); backups ≤ 30 days, restored only after the log is applied |
| public bases on tenant uploads (C3) | `policy`, `legal_takedown` and `court_order` reach corpus documents through their probe keys (`content_digest`, plus URL keys for documents that entered by `documents:fetch`); the other bases do not, and requests about corpus content are routed to the tenant as the data's owner (`69_X9` D7; REQ-X9-15) | as the index column | — | a `documents:fetch` of a blocked URL is refused (`SOURCE_NOT_AVAILABLE`) | as the index column | per basis |

**Robots.txt** (REQ-B3-29) controls crawling, not indexing: already indexed pages age out under selection policy or through an owner request. Crawl precedence is the own-token group if present, otherwise `*`, plus any stricter major-engine restriction, never more permissive than `*` (Q-39(a); ADR-003; §IV.3).

### §III.10.3 Enforcement and fail-closed

- **The deny set** is the active suppressions at the newest epoch, sealed every 10 s when there is work (`H:deny_epoch_s`) and replicated on the broadcast table (CT-155) to every enforcement point: serving replicas before the top-k cut (inside `Fuse`) and at hydration; the result cache at read; the content-head service and the Snapshot resolver; the KE query engine; the live-fetch gateway; the entity-page renderer and H5's field filter; the webhook dispatcher and Monitor composer; job-output readers; the registered copy classes.
- **Probe, then confirm.** A probe may first test an approximate-membership filter of the deny set, but a filter hit never drops a candidate by itself: every hit is confirmed against the exact set (`14_B3` N8; sizing in §XII.3). The read-time authority is the exact set.
- **Never pinnable.** Enforcement is at read time, against the current epoch, on every path, whatever version the read is bound to (INV-4).
- **Fail closed** past `D_max` = 10 min (PROPOSED) of heartbeat age (ADR-048); a region that cannot meet it sheds load rather than serve possibly removed content. Restores and replays apply the PurgeLog, then the deny set, before any read path or emitter opens (INV-178).
- **Index hygiene** is an optimisation, not the authority: the next release adds deletion bitmaps, caches drop entries, and candidate generation over-fetches so suppressed candidates are back-filled.
- **Tombstones.** Suppressions, withdrawals and purge tombstones are never compacted away within the replay horizon; a late artifact for a suppressed key is stored but never visible (FS-06).

### §III.10.4 Authority, lifts and clocks

- **The quorum (ADR-048; HD-10's one exception).** Suppression records, lifts and the deny-epoch head live in one 5-voter consensus group: 2 home voters (us-central1), 2 second-region voters (us-east4) and a witness voter outside both serving regions' failure domains, in a third US location: the DR storage region us-west1 (ADR-048 as amended by ADR-074 and ADR-075; REQ-X6-10). All three sites are in one jurisdiction, so the quorum adds no cross-border transfer. An add is acknowledged only after a quorum commit and can be proposed from any region; a lift is issued only by the elected leader, by exact suppression id. When the quorum is unreachable, region-originated adds apply locally and merge by union later; they are never a freshness proof (INV-180). A C3 corpus or team delete is such an add (`tenant_corpus`), so either region may propose it during a home outage (REQ-X9-14; O6-e2e-crawl-5).
- **Lifts** restore reachability through the reviewed path (INV-192; ADR-050). A noindex suppression lifts when a newer observation lacks noindex; legal suppressions lift only by explicit reversal.
- **Clocks.** RM0 (receipt → decision), RM1 (p99 ≤ 15 min, with the noindex fast path from `t_accept`; a parse-time meta `noindex` has its own emission edge, ADR-049 §6) and RM2 (≤ 30 days, verified), all PROPOSED (§III.5).
- **The hard bound behind RM1** (O5-end-to-end-8; derived, E5). The leader seals a deny epoch every `H:deny_epoch_s` 10 s and publishes a heartbeat every 10 s that certifies every epoch up to its own, and a replica serves only while its newest applied heartbeat is younger than `D_max` (ADR-048 item 3; REQ-B3-27). So an add accepted through the quorum at `t_c` is enforced at every serving replica by `t_c` + `H:deny_epoch_s` + one heartbeat period + `D_max` ≈ 10 min 20 s. RM1 (p99 ≤ 15 min, from acceptance to every in-scope acknowledgement) is the SLO, and this bound is the safety bound. Region-originated adds made while the quorum is unreachable are outside it (INV-180).
- **Purging versioned tables** (E5, §VI.5): logical delete → expire every snapshot that still references the rows → vacuum or compact → verify the bytes are gone. Backups expire within RM2 or are filtered on restore.
- **Disclosure** (REQ-B3-30). Suppression is never disclosed per item: no notice and no count. This is the one deliberate exception to INV-8's fail-loud rule; audit and eval diffs record it internally.

## §III.11 Effects, idempotency, replay and fencing

**Requirements.**

- **REQ-B3-31 (MUST)** `stage: S0` D12's [§III.11] effect keys, outbox, commit-gap protocol and `op_id` lookup hold. *Acceptance:* duplicate and reorder injection on every queue; lost-response tests. *(source: `14_B3` D12)*
- **REQ-B3-32 (MUST)** `stage: S0` D12's fencing table holds. *Acceptance:* a zombie-writer test per pointer, plus a zombie-egress test (REQ-A6-04). *(source: `14_B3` D12)*
- **REQ-B3-33 (MUST)** `stage: S0` The schedule-independence harness (REQ-A6-13) also asserts no resurrection after a suppression, under replay and restore. *Acceptance:* the X4 harness properties. *(source: `14_B3` D12; builder X4, §XV.6; ADR-022)*
  - *Amended by ADR-022 §3:* for entity-resolution and truth tables, schedule independence holds for effects and at each base promotion; between promotions the live clustering may differ from the batch result by the gated incremental-vs-batch disagreement (≤ 0.5% of mentions, PROPOSED).

**Delivery.** Every inter-plane queue and feed is at-least-once and may reorder. Exactly-once is a property of **effects** (INV-16), achieved by the rules below; a global transaction coordinator across object storage, tables, replicas, webhooks and billing is rejected.

**Effect keys.**

| Effect | Key | Where deduplicated |
|---|---|---|
| observation acceptance | the observation dedup key (§III.4.1) | observation-layer unique constraint |
| derived artifact | `artifact_key` | put-if-absent; nondeterministic outputs persisted and reused |
| table commit | `op_id` in the commit | committed history checked before retry |
| release, promotion, epoch publication | `op_id` + fencing epoch | registry history |
| KE apply | `(key, ts)` | backend skips `ts ≤ applied` |
| entity-page update | `(entity_id, rev, render_version)` | head CAS on `rev` |
| job creation | `Idempotency-Key` | the job store, in the creating transaction |
| job step | `(job_id, step_id, attempt-independent key)` | the step log |
| paid call | the reservation id | the budget ledger: reserve, then settle (INV-6) |
| metering event | `(requestId \| jobId, unit, sub-key)`; for job steps `H(I4, jobId, stepId, unit)` | the billing boundary (CT-043) |
| webhook, Monitor delivery | event id; seen-set key `(monitor, doc_key, change signature)` | the receiver; the seen-set |
| suppression | `(scope, basis, request id)` | the removal quorum |

**Outbox.** A state change and the event announcing it commit atomically (`ObservationCommitted`, `EntityRevisionCommitted`, `ReleasePublished`, job events, webhook enqueue). The relay may duplicate; consumers deduplicate.

**Commit gap.** Write immutable candidates → durably select the output and record publication intent → only then acknowledge the input. A lost commit response is resolved by `op_id` lookup.

**Fencing** (INV-12): a superseded token can store but never activate, advance or publish.

| Pointer or effect | Token | Rule |
|---|---|---|
| representation head | generation `g`, reserved before dispatch | CAS only if admissible and `g` exceeds the head's |
| network egress | owner epoch + single-use permit | the egress gateway rejects a stale epoch per request |
| column activation | desired generation + definition digest + input revision | conditional activation; a late result is retained, inactive |
| release registry, KE promotion, deny epoch | publisher lease epoch (quorum term for the deny epoch) + `op_id` | CAS from the expected predecessor, forward only |
| KE partition writes | partition lease epoch | backends reject a stale epoch |
| ER decisions | a conditional transaction on the membership revisions read | prevents write skew |
| job steps | job lease generation + job state version | conditional step commit; cancellation logged before acknowledged; every effect conditional on the cancel fence (ADR-044) |
| Monitor window | expected `r_prev` | CAS on completion |
| serving directory model-set target | fenced `model_set_target[r]` | per-region cohort pointer (ADR-016) |

**Replay.** Any derived table can be rebuilt by replaying observations to a cut through the active definitions; deterministic transforms reproduce, and nondeterministic ones reuse persisted outputs. Replays always apply the current deny set first, so nothing resurrects. Late, earlier-dated corrections are new versions.

**Schedule independence** (REQ-A6-13 as scoped by ADR-022 §3; the harness is §XV.6). Under any legal schedule (duplicates, reordering, delays, missing partitions until recovery, worker failure) the final logical state is identical, with the ER and truth scoping in the amendment above.

## §III.12 Historical and bitemporal reads

**Requirements.**

- **REQ-B3-35 (SHOULD)** `stage: S0` D13's [§III.12] historical trichotomy holds: Search and Contents keep no response log, and eval replays classify their differences. *Acceptance:* a K1 replay-classification test. *(source: `14_B3` D13; builder K1, §XII.1)*

**Three questions, three answers.**
1. **The page as it was:** Snapshot (RM-S, C2) on the version index `(url_key, t_fetch) → obs_id` (CT-017): the newest unsuppressed observation with `t_fetch ≤ t`, ranked by the current release, home region only at C2 (ADR-007 D2).
2. **The response actually returned:** not retained for Search or Contents (no response log). Agent and Websets outputs are job records that carry their read tokens. A per-tenant, opt-in, region-confined evaluation log is a K1 option (ADR-064; INV-173).
3. **A deterministic re-run:** release pinning (RM-P, C2) within retention, exact except for removals and the geo-listing exception.

**KE as-of (RM-KA, C2).** A query names `T_tx` (what we knew) and `T_v` (about when). Membership and revisions are taken as of `T_tx`, never today's mapping; valid time is never inferred from crawl time (INV-74). Removal dominates as-of reads, which deliberately breaks perfect reproducibility (INV-4).

**Retention.** Crawl history for 180 days (`H:history_retention_days`); KE revisions for 365 days (`H:revision_retention_days`) plus promoted bases; pins per §III.6.4. An eval replay that differs from its baseline is classified as removal, model set or content, and only unexplained diffs fail the gate (§XII.1).

## §III.13 Regions and replicas

**Requirements.**

**Withdrawn here:** REQ-A4-05 (pinned tenancy, refused rather than failed over; Q-43(c), ADR-074 item 7; §0.2). Its topology half is re-emitted as REQ-X7-01.

- **REQ-X7-01 (MUST)** `stage: S5` — the second-region rule (§0.1.4): functional at S5, at scale at S9. The design point has two serving regions: the home (write) region us-central1 and one read region us-east4. The read region holds index replicas, read GPU pools (encoders, rerankers, highlights), KE and warm-tier replicas, the served-set content store and region-local user-fetch egress. Segments, content packs and claim rows replicate from home. *Acceptance:* the §III.13 text names both regions; the worksheet's `regions_read` = 2 carries the us-east4 rationale; the home-loss drill (K2-FD-1) and the quorum-loss drill (K2-FD-11) pass with every voter site in the US. *(source: `66_X7`; ADR-074 item 1)*
- **REQ-X7-02 (MUST)** `stage: S5` — the second-region rule (§0.1.4). No team is pinned to a region. The front door maps each team to a preferred serving region by a stable hash weighted by `region_share_primary`. A request carrying a region-scoped token, cursor or pin routes to its issuing region, and home-only operations (Snapshot) route home. Failover is request-level at the front door, and a region-scoped token presented in another region is refused (INV-10, INV-8). *Acceptance:* a routing test in which a cursor's follow-up lands in its issuing region and a Snapshot call from a team with second-region affinity is served at home; after a forced region loss, affinity traffic is served by the survivor, and the lost region's cursor returns its explicit error. *(source: `66_X7`; ADR-074 item 2; the routing map is CT-390)*
- **REQ-X6-10 (MUST)** `stage: S9` The DR storage region and the removal-quorum witness site are us-west1 (ADR-048 item 6). *Acceptance:* the topology manifest names us-west1; the quorum-loss drill (K2-FD-11) passes with that witness. *(source: `65_X6`; ADR-075 item 8)*
  - *Qualified per ADR-073 (c):* "that witness" is the quorum's witness voter.

- **REQ-B3-36 (MUST)** `stage: S5` Tokens, pins and cursors are region-scoped. Read regions keep serving their last release when the home region fails, and recovery is fenced and loads the deny set first. *Acceptance:* a failover drill (K2). *(source: `14_B3` D14; ADR-007; ADR-048; ADR-056)*

**One write region (HD-10).** The home region is us-central1 (Q-43(a)). It owns acquisition, the observation layer, the substrate, KE construction, the release registry, the KE commit oracle, the removal intake and legal store, and the job-store primary for jobs created there. Removal state is the one exception: it lives in the cross-region quorum (§III.10.4).

**The second region** is one read region, us-east4, with its sizing unchanged from the design (Q-43(c); ADR-074 item 1; REQ-X7-01). It replicates release manifests and segments (ADR-015), the KE by log shipping with per-region watermarks (so `t_safe` is per region), content heads and the history needed for hydration, and the deny set. It hosts index replicas (at least `H:min_replicas_secondary` 2 per tier), the read model pools (encoders, rerankers and highlights; `H:read_gpus_secondary` 55 GPUs, at least `H:gpu_min_secondary` 8), KE and warm-tier replicas, the served-set content store, its own user-fetch egress, and the job store and runtime for jobs created there. Serving regions: 2 at the design point (`H:regions_read`). A third US site, the DR storage region us-west1, holds DR copies and the quorum's witness voter and serves no traffic (ADR-075 item 8; REQ-X6-10). Replication to each secondary is 76.6 TB/day (segments, content packs and per-source claim rows; 7.09 Gbit/s mean), and seeding a new read region moves 692.6 TB (`H:repl_bytes_per_day`, `H:repl_gbps`, `H:region_seed_bytes`).

**Routing (REQ-X7-02; ADR-074 item 2; the team-affinity routing map CT-390, owner J1).** No team is pinned to a region. The front door maps each team to a preferred serving region by a stable hash weighted by `H:region_share_primary` (0.85 home, so 15% of teams prefer us-east4); the weight is a routing parameter that keeps the second region's replicas, caches and model pools warm and its failure paths exercised, not residency. A request carrying a region-scoped read-set token, cursor or pin goes to its issuing region; home-only operations (Snapshot, ADR-007 D2) go home; `403 FEATURE_NOT_IN_REGION` refuses a home-only operation that reaches the other region (ADR-041 item 4).

**Consistency across regions.** None is promised beyond each region's own guarantees. A request executes in one region and binds its read set there, and affinity keeps a team's cursors, pins and caches in one region (INV-10, region-bound execution). Release ids are global and activation is per region, so a read region's activation lag is part of its own L1i. Pins in a serving region read that region's own content store and register their retention roots there (ADR-007).

**Egress.** Live fetch egresses region-locally. Write-back to the shared head runs in the home region only: a live fetch executed in us-east4 fills only the region-local cache (T6) and contributes nothing to the demand aggregates (CT-018, CT-107), and ZDR writes nothing (ADR-002 D1 and ADR-006 D5, as amended by ADR-074 item 5). Second-region write-back stays off at C0 to keep one writer, and ADR-002's staleness trigger restores it.

**Failover** (ADR-056; §XII.2 owns the posture).
- **Home loss.** us-east4 enters FROZEN mode: it keeps serving its last activated release and KE watermark, discloses `INDEX_FROZEN`, takes all home traffic as degraded spillover under the shell's ladder with a floor for its own affinity traffic, and keeps enforcing removal (the quorum still has a majority with the us-east4 voters and the us-west1 witness voter). Corpus intake writes stay home-only (`503` with `Retry-After`), but a tenant document delete is accepted in us-east4 as a region-originated tombstone, enforced there at once (LT2) and merged into home's log at heal, before home serves the corpus again (Q-47(4); ADR-080 item 12). `K_ref` becomes the region's newest replicated KE version. No team is refused for its region. The 99.9% target stands; the 99.99% path is to size us-east4 to the home read side, `H:scenario_secondary_home_peak_list` +$2.37M a month list (ADR-056 as amended by ADR-074 and ADR-075).
- **Second-region loss.** Its affinity traffic fails over to home at request level (headroom: the worksheet-v4 recompute in §XII.2.3, which closes OQ-374 under Q-47(16), ADR-080 item 24; the measured headroom stays a K2 acceptance), and region-scoped tokens issued in the lost region are refused with their explicit error, never answered from the other region (INV-8, INV-10).
- Write authority moves only by an operator-initiated, fenced promotion (INV-12, INV-180). Recovery re-applies current suppressions before any serving (INV-178). Job spend continues on the `HOME_OUTAGE` journal (ADR-043 §5).
- Split brain is prevented by registry fencing epochs: the stale publisher's CAS fails (FS-27).

## §III.14 The invariant register

This section is the single source of truth for INV ids (PLAN §4). Plane sections cite them in their deep dives (item 7) and drills (item 9); the full prose of each row stays in the invariants register (`docs/research/registers/invariants.md`).

**Requirements.**

- **REQ-X2-80 (MUST)** `stage: S0` Invariant register v2 has one status per row, an enforcing contract or mechanism, and an acceptance fixture, and the X4 harness asserts every unmerged invariant (INV-1…INV-193 except INV-140 and INV-182). *Acceptance:* the harness inventory equals the register's unmerged rows. *(source: `59_X2`; ADR-070; builder X4, §XV.6; each row's assertion lands at its owner stage)*
  - *Amended by O4-consistency-10 and O4-coverage-2:* the set is every unmerged row of §III.14.3, INV-1…INV-204 except the merged INV-140 and INV-182. It includes INV-194…196 (X3), INV-197…203 (X4) and INV-204 (X8), and the CT-385 inventory and §XV.6 name this one set.
- **REQ-X2-81 (MUST)** `stage: S2` INV-58 v2 is tested in all three scopes. *Acceptance:* an uncertified or revoked runtime is refused with a typed code; a gateway fallback outside the declared equivalence set is refused; an in-set fallback is recorded per step and disclosed as `MODEL_FALLBACK` in `extended`. *(source: `59_X2`; ADR-070 §2; stage: the LLM-gateway scope is the I4 gateway's, S2; the model-plane scope is testable from S0)*

### §III.14.1 Status, verdicts and v2 texts

- **Ids and statuses.** INV-1…INV-210: 210 ids, 208 active rows after two merges (INV-140 into INV-58 (b); INV-182 into INV-180). INV-1…18 are the frame invariants (X2-confirmed); INV-19…191 are `proposed (X2-confirmed end to end)`; INV-192 and INV-193 are new from X2; INV-194…196 (X3), INV-197…203 (X4) and INV-204 (X8, INV-X8-a) are `proposed (new)`, outside X2's end-to-end pass (ADR-070 item 1), as are round 2's INV-205…207 (X9, ADR-077) and INV-208…210 (X10, ADR-078), numbered by the invariants register. G2 ratified the set with the ADRs (Q-43(e)), which are Accepted (Q-45(d); ADR-074 and ADR-075 at the review gate, Q-44); ADR-074 item 3 amends INV-10, INV-8, INV-148 and INV-173.
- **End-to-end verdicts** (`59_X2` §4, over INV-1…193): 91 hold as written; 101 hold once named ADRs land; INV-191 failed at X2, held under worksheet v2 pinned to price book v1 (`62_X5`), holds under worksheet v3 pinned to price book v2 (`65_X6`; ADR-075; REQ-X6-02), and holds under worksheet v4 on the same price book (`73_X13`; REQ-X13-01).
- **v2 texts taken from ADRs** (ADR-070 item 7): INV-1 (ADR-001 D6: exactly two permitted payload changes, a purge or policy expiry to a provenance stub); INV-2 (ADR-070 §4, with the ER and truth scoping of ADR-022 §3); INV-4 (frozen text unchanged, Q-38 C6; mechanism cell per ADR-049); INV-6 and INV-146 (ADR-043); INV-7 (ADR-059 §7: every lane has a K2 SLI or is `reported`; `t_ke_commit` carries its kind); INV-11 (ADR-015 §2: carried entries); INV-15, INV-20 and INV-109 (ADR-038); INV-164 v2 (every release newer than newest − 15 min is servable for every bindable model set on ≥ `h_min(r)` replicas; ADR-016 Rule T); INV-180 (ADR-048 §7: one home, fenced; one cross-region quorum).
- **INV-10 v3** (ADR-074 item 3), region-bound execution: "A request executes within one region: its index, model, KE and live-fetch work never crosses regions, and failover is request-level at the front door, never inside a request. Read-set tokens, pins, cursors and region-scoped suppressions are region-bound; presenting one in another region is refused." INV-10's earlier tenant-confinement half (refuse, never fail over) is withdrawn, and INV-8, INV-148 and INV-173 drop their tenant-confinement clauses; INV-173 keeps the region confinement of opt-in evaluation data as data minimisation (ADR-064).
- **INV-58 v2** (REQ-X2-81), three scopes: (a) the model-serving plane executes exactly the named model on a certified runtime or refuses with a typed code, and refuses a revoked model; (b) the LLM gateway substitutes only inside the declared, K1-gated equivalence set, recorded per step and disclosed as `MODEL_FALLBACK` in `extended`; (c) a serving fallback configuration measured by the model-set gate is a declared configuration, not a substitution.

**Where the set is most exposed** (`58_X1` cross-walk, confirmed by `59_X2` §4):

| INV | Exposure | What holds it in v2 |
|---|---|---|
| INV-4 removal dominates | copies the deny set never saw: rendered entity pages, view (d) documents, paraphrased job outputs, novelty memory, a stored seed vector, a meta `noindex` with no emission edge | ADR-049 (copy classes; field-level filter; `GetVector` check; parse-time emission); ADR-048 (heartbeat freshness); ADR-050 (INV-192) |
| INV-11 one read set | a model-set switch | the per-(R, M) binding predicate of ADR-016 and ADR-034, ratified together (Rule T); ADR-015 §2 |
| INV-8 fail loud | every degradation needs one disclosure | ADR-032, ADR-034, ADR-038 (`INDEX_FROZEN`), ADR-043, ADR-030, ADR-018 |
| INV-191 reproducible unit costs | failed at X2 | worksheet v4 + price book v2 (ADR-054, ADR-055, ADR-075; `65_X6`, `73_X13`) |
| INV-25 and T2 RAM | 90.0% fill (`H:t2_node_ram_fill`) | ADR-014's admission rule; ADR-071 item 5 forbids spending the last 1% silently |

### §III.14.2 Failure scenarios and the invariant each preserves

From `14_B3` §5; the drills that exercise them are catalogued in §XII.2 and composed in §XIII.8.

| FS | Scenario | Design response | INV |
|---|---|---|---|
| 01 | half-published release (lexical on `n+1`, vector on `n`) | one manifest per region; per-document agreement; per-request binding | 11, 3 |
| 02 | rollover during a deep request | bind at admission; hot binding window ≥ the max deadline | 11 |
| 03 | a stale publisher publishes `n−1` over `n` | fenced CAS, forward only | 12 |
| 04 | publish succeeded, response lost, operator retries | `op_id` lookup; never re-publish | 12, 16 |
| 05 | a late old-generation embedding commits after a migration | stored but inactive; releases use active generations only | 12, 2 |
| 06 | an embedding for a removed URL is computed after removal | deny set at read; deletion bitmaps at build | 4 |
| 07 | removal while a KE cursor or a pin is open | every page and pinned read re-checks the current `E` | 4, 14 |
| 08 | the deny set stops replicating to one region | fail closed past `D_max` of heartbeat age; page | 4 |
| 09 | Snapshot of a URL removed today | the Snapshot resolver filters by the current `E` | 4 |
| 10 | a result-cache hit after a removal | filter against the current `E` at cache read | 4 |
| 11 | an ER merge visible in the graph but not in full-text | single-timestamp visibility; `t_safe` reads; candidate validation | 11, 3 |
| 12 | entity rev 8 delivered after rev 9 | skip `ts ≤ applied`; head CAS on `rev` | 13 |
| 13 | a base promoted mid-pagination | the cursor stays on its base until TTL, then fails explicitly | 14, 8 |
| 14 | the KE consumer lags beyond tombstone retention | `RESYNC_REQUIRED`; rebuild from a removal-clean snapshot | 4, 14 |
| 15 | a backup restore after a home failure | load the newest deny set before serving | 4, 178 |
| 16 | duplicate webhook or Monitor retry | stable event id; seen-set; outbox | 16 |
| 17 | a scheduled Monitor run cancels its predecessor | only completed runs commit a window | 14, 12 |
| 18 | a client retries a timed-out job create | `Idempotency-Key` in the create transaction | 16, 6 |
| 19 | crawl attempts 41 and 42 complete out of order; 42 fails | 41 may become head; both stay in history | 1, 12 |
| 20 | query encoder upgraded before the vector view | the manifest pairs encoder and view; dual generations | 11, 3 |
| 21 | a re-tier adds before it removes | add and delete in one manifest | 17 |
| 22 | a truncated vendor snapshot | absence retracts only after a declared-complete snapshot | 13, 2, 78 |
| 23 | a fetcher's clock skews +1 h | W3 fences the host | 7 |
| 24 | Search shows an older entity value than `/contents` | intended: `K_R` vs `K_now`; L7 monitored | 11, 7 |
| 25 | every replica of one KE partition stalls | in scope: `t_safe(scope)` holds at the stalled partition's `w`, so plans that declare its type bind an older, consistent `t`, served silently ≤ 30 s, with `stale_bind` ≤ 7 h, refused beyond, and the partition re-seeded within 30 min (the ladder of §III.7.4 item 4; REQ-X11-03, REQ-X11-04); out of scope: the branch waits ≤ 50 ms, then fails with `backend_lag`; candidate plans validate elsewhere (ADR-028 (c); `33_F5` D5, F5-F4) | 3, 11, 8 |
| 26 | a noindexed page fetched live by a user | returned to the requester only; never admitted to a shared head | 4 |
| 27 | split brain after a failover | registry epochs; the stale CAS fails | 12 |
| 28 | a replica fails to load `n` | checksum at P6; stays on `n−1`; region-wide failure triggers a rollback release | 3 |
| 29 | a read region's KE `t_safe` trails `K_n.ts` at activation | wait ≤ 60 s, then a held cut, then omission (§III.7.2; REQ-X11-01, -02); L1i unaffected; drill X11-FD-1 | 11, 8, 64 |

### §III.14.3 The register (INV-1 … INV-210)

**Columns.** *Cl.* is the enforcing cluster of `59_X2` §4 (AS acquisition-storage, DIP dataflow-index-publication, MM model-migration, KI KE internals, KB KE boundary, SR serving runtime, AG agentic and shell, RC removal and compliance, FCC frame, capacity, cost, evaluation and observability), or X3/X4 (and X9/X10 for the round-2 rows) for the post-X2 rows. *St.*: F frame, X2-confirmed; P proposed, X2-confirmed end to end; N new; M merged into the named row. *End-to-end verdict* lists the ADRs (by number) the row holds with. *Enforced by* names the enforcing contract or mechanism. *Acceptance fixture* is the register's named test, or a REQ whose hook is the test; `CT-385` means the fixture is the row's entry in the X4 harness inventory, assigned with its mechanism and level at the owner stage (§XV.6; GAP-III-2).

| INV | Invariant (one line) | Cl. | St. | End-to-end verdict | Enforced by | Acceptance fixture |
|---|---|---|---|---|---|---|
| 1 | Immutable observations | AS | F | holds with ADR 026, 001 | P-OBS (CT-074); retention roots (CT-132) | a digest re-verification sweep (sampled `obs_id`s … |
| 2 | Versioned, idempotent derivation | DIP | F | holds with ADR 011, 010 | CT-134…138 | the schedule-independence harness (REQ-A6-13): ≥ 3 … |
| 3 | Explicit publication | DIP | F | holds with ADR 011, 016 | CT-066, CT-067, CT-071, heads CAS | crash injection at each of P1–P7; a delayed-sink test … |
| 4 | Removal dominates on every read path (tenant reach: document deletes via CT-394, checked per page on index and KE `scope.tenant` reads, §III.9.2; corpus and team via `tenant_corpus`; public bases reach corpora as §III.10.2 states, ADR-077) | RC | F | holds with ADR 049, 048, 050, 026, 077 | CT-071 deny set; CT-161 copy classes; CT-378 `support_sources` | the remove-then-read matrix across every §3 row (REQ-A6-06 … |
| 5 | Attribution and lineage | KB | F | holds with ADR 026, 027, 031 | CT-065; lineage CT-140 | a lineage-completeness audit (≥ 99.9% of sampled responses … |
| 6 | Budget ownership | AG | F | holds with ADR 040, 043, 044, 017 | CT-271, CT-379, CT-043 | a concurrent-overspend test (REQ-A6-09); a … |
| 7 | Distinct, named clocks; every lane metric names … | FCC | F | holds with ADR 059 | clock and lane registry; CT-352 | the OpenAPI clock lint (REQ-B1-17); the metric-catalogue … |
| 8 | Fail loud, never silently degrade | SR | F | holds with ADR 030, 043, 018, 032 … | CT-048 notices; CT-224 | the expired-pin, expired-cursor and resync-required tests |
| 9 | Entity identity stable | KB | F | holds with ADR 028 | CT-039; CT-183 | a merge or split round trip; a pin-before-merge test; a … |
| 10 | Region-bound execution (v3, ADR-074 item 3) | RC | F | holds with ADR 074 | CT-065; the front-door routing map CT-390 (REQ-X7-02) | a cross-region token test |
| 11 | One read set per request (`{R, K, C, E ≥ E_min, TC}`, ADR-077) | SR | F | holds with ADR 026, 027, 015, 016, 077 … | CT-065, CT-066; CT-327 | a release-id uniqueness audit per trace; a … |
| 12 | Monotone, fenced publication | DIP | F | holds with ADR 044, 016 | CT-066 registry; CT-358 | zombie-writer tests per pointer; a lost-response publish … |
| 13 | Ordered per-key application | DIP | F | holds | keyed feeds CT-150 | out-of-order property tests (9 then 8; a tombstone then a … |
| 14 | Stable continuation | AG | F | holds | CT-046, CT-072, CT-073, CT-076 | traversal under concurrent insert, delete and promotion … |
| 15 | Open-world reads | KB | F | holds | KQ semantics CT-201; `FilterSpec` CT-316 | the "no funding" test returns unknown (REQ-A6-08) |
| 16 | Exactly-once effects | DIP | F | holds with ADR 045, 010 | the effect-key table (§III.11); outbox CT-153 | duplicate and reorder injection on every queue; the … |
| 17 | Tier exclusivity | DIP | F | holds with ADR 008, 026 | CT-125; CT-066 | a manifest checker: per release, the tier-membership count … |
| 18 | Wire compatibility (within a lifecycle state, new fields land only in `extended`; new and existing values of the reference's open sets, warning and notice codes and error tags, appear in `compat` unless an ADR keeps a code `extended`-only: Q-46(c), ADR-080 item 3, Q-49; `POST /context` validates against its archived-page fixture, the one operation outside S-046; REQ-B1-03 as amended, ADR-076 item 8) | AG | F | holds with ADR 043, 044, 041, 076, 080 | CT-041, CT-058 | B1's REQ-B1-04 |
| 19 | Run-id-first | AG | P | holds | 09_A8 F15 (MCP `agent_run` protocol) | CT-385 |
| 20 | Inference never relaxes a hard constraint | SR | P | holds with ADR 027, 038, 035, 032 | 12_B4 D3 additive routing | CT-385 |
| 21 | Additive routing | SR | P | holds with ADR 027, 032 | CT-062 | CT-385 |
| 22 | Completeness needs a recall estimate | AG | P | holds with ADR 046 | CT-063 | CT-385 |
| 23 | Every capacity figure names population, unit … | FCC | P | holds with ADR 054, 066, 021 | CT-064 | CT-385 |
| 24 | No wasted expensive work | DIP | P | holds with ADR 010, 009, 031 | change signal threshold; simhash / … | CT-385 |
| 25 | Never return on a compressed score alone | DIP | P | holds | rescoring or rerank span on every … | CT-385 |
| 26 | No silent URL loss | AS | P | holds with ADR 010, 007 | exact batched seen-test; filters as … | CT-385 |
| 27 | Policy-versioned URL identity | AS | P | holds | one normaliser library with test … | CT-385 |
| 28 | Budget conservation per class and window | AS | P | holds with ADR 004, 006 | versioned class ledger (CT-C2-04) … | CT-385 |
| 29 | Bounded staleness of served docs | AS | P | holds with ADR 050, 006 | hygiene ceilings (16_C2 D9) … | CT-385 |
| 30 | Aggregate-only demand | AS | P | holds with ADR 006, 002 | CT-C2-05 `ServedDocAggregate`; k-tenant … | CT-385 |
| 31 | Fenced, single-gateway egress (refined by `70_X10` INV-X10-a, ADR-078 item 1: one cell is one node, so every request for a host is admitted by one gateway process on the node that holds the vbucket's epoch view) | AS | P | holds | fetch permits (CT-C4-01); assignment … | CT-385 |
| 32 | Identity bound at egress | AS | P | holds | gateway signing, identity registry … | CT-385 |
| 33 | Validated, pinned destinations | AS | P | holds | destination guard (18_C4 D5); per-hop … | CT-385 |
| 34 | Fail-closed renderer egress | AS | P | holds | request interception to the gateway … | CT-385 |
| 35 | A render is an observation | AS | P | holds with ADR 001 | `RenderOutcome` commits an observation … | CT-385 |
| 36 | Renders reserved before start | AS | P | holds | render budget ledger (CT-C5-06) … | CT-385 |
| 37 | Honest identity, no evasion | AS | P | holds with ADR 003 | anti-bot posture (19_C5 D11) … | CT-385 |
| 38 | One flight | AS | P | holds | owner-routed flight shards (20_C6 D1 … | CT-385 |
| 39 | Freshness modes hold | AS | P | holds with ADR 005 | join predicate and resolution order … | CT-385 |
| 40 | Gated write-back | AS | P | holds with ADR 002 | head-admission record (CT-C6-03; 20_C6 … | CT-385 |
| 41 | Extraction determinism | DIP | P | holds | content-addressed keys; pinned … | CT-385 |
| 42 | Extraction conservation | DIP | P | holds | block IR with pruned classes (21_D1 D1) | CT-385 |
| 43 | Locator stability | DIP | P | holds | block-relative span locators (CT-D1-05 … | CT-385 |
| 44 | Metadata agreement | DIP | P | holds | per-document agreement in filter … | CT-385 |
| 45 | Date stickiness | DIP | P | holds with ADR 009 | evidence families and rank table (22_D2 … | CT-385 |
| 46 | Conservation of emission | DIP | P | holds with ADR 009 | materiality hash (22_D2 D1) | CT-385 |
| 47 | Last servable copy | DIP | P | holds with ADR 008 | eligible-only election (23_D3 D3) | CT-385 |
| 48 | Reversible selection | DIP | P | holds | verdicts as derived columns with plan … | CT-385 |
| 49 | Quota adherence | DIP | P | holds | `TierPlan` (CT-D3-04); manifest checker | CT-385 |
| 50 | Filter before collapse | SR | P | holds with ADR 035 | hard filters before collapse; indexed … | CT-385 |
| 51 | Physical addresses stay local | AS | P | holds with ADR 001 | payload refs scoped to pack generation … | CT-385 |
| 52 | Purge completeness: every copy class registered | RC | P | holds with ADR 049 | CT-133, CT-161, CT-162 | CT-385 |
| 53 | Presence ≠ validity | DIP | P | holds with ADR 011 | bindings + materialisation states … | CT-385 |
| 54 | Alignment by identity | DIP | P | holds | CT-136 | CT-385 |
| 55 | Keys from immediate inputs | DIP | P | holds | artifact keys; determinism class at … | CT-385 |
| 56 | Acyclic derivation | DIP | P | holds with ADR 010 | registry validation (25_E2 D2) | CT-385 |
| 57 | Read isolation: write work never degrades read … | MM | P | holds with ADR 017, 019 | pool families; lending reclaimed within … | CT-385 |
| 58 | No silent model substitution | MM | P | holds | CT-016 | CT-385 |
| 59 | Bound model sets are served in region before … | MM | P | holds with ADR 017 | CT-145 | CT-385 |
| 60 | Canary-verified batch outputs | MM | P | holds | canary rows (26_E3 D13) | CT-385 |
| 61 | Notification is never the authority | DIP | P | holds | CT-073, CT-149 | CT-385 |
| 62 | Dedup horizons cover replay | DIP | P | holds | horizon lint (REQ-E4-10) | CT-385 |
| 63 | Backpressure never drops accepted work | DIP | P | holds with ADR 010 | pressure register and shed ladder … | CT-385 |
| 64 | No upstream coupling across stacks or regions | DIP | P | holds with ADR 010, 011 | positions + cursor roots … | CT-385 |
| 65 | Serving completeness during change | MM | P | holds with ADR 016 | CT-157 | CT-385 |
| 66 | At most two live versions | MM | P | holds with ADR 016 | CT-165 | CT-385 |
| 67 | Migrations never shrink removal coverage | RC | P | holds | CT-164 | CT-385 |
| 68 | Removal closure within RM2 | RC | P | holds with ADR 049, 053, 050 | CT-160, CT-163 | CT-385 |
| 69 | Revoked artifacts are never bound, reused or … | MM | P | holds with ADR 020 | CT-134 | CT-385 |
| 70 | No entity ids in claims or mentions | KI | P | holds with ADR 022, 027, 049 | CT-167, CT-168 | CT-385 |
| 71 | Predicate ids never reused; `@version` on every row | KI | P | holds | CT-166 | CT-385 |
| 72 | Retraction ≠ negation | KI | P | holds | scope-complete assertion sets; declared … | CT-385 |
| 73 | The three confidences stay distinct | KI | P | holds | 29_F1 §9 (DI-099: extraction score ≠ … | CT-385 |
| 74 | Valid time never from an observation clock | KI | P | holds | witness time kept separate (29_F1 D7) | CT-385 |
| 75 | Every KE projection rebuildable at a cut | KI | P | holds with ADR 023, 028 | CT-172 | CT-385 |
| 76 | Grounding and derivability | KI | P | holds | span search, derivability check, closed … | CT-385 |
| 77 | Retraction requires a coverage proof | KI | P | holds | CT-174 | CT-385 |
| 78 | Absence-based vendor retraction needs a complete … | KI | P | holds | CT-177 | CT-385 |
| 79 | Licence governs rendering and citation | KB | P | holds with ADR 026, 027, 029, 049 | CT-178 | CT-385 |
| 80 | Template-repeated content: one claim per host | KI | P | holds with ADR 021, 031 | host-template source key (30_F2 D3) | CT-385 |
| 81 | The merge rule | KI | P | holds with ADR 023, 027 | CT-181 | CT-385 |
| 82 | Identity changes are deterministic, recorded … | KI | P | holds with ADR 022 | CT-183 | CT-385 |
| 83 | Locks dominate every automatic path | KI | P | holds | CT-183, CT-188 | CT-385 |
| 84 | Read paths never mint or write identity | KI | P | holds | CT-185 | CT-385 |
| 85 | No resurrection of suppressed entities | KI | P | holds with ADR 022, 053 | do-not-resurrect tombstones (31_F3 D13) | CT-385 |
| 86 | Redirects one hop and acyclic | KI | P | holds with ADR 022, 028 | CT-183 | CT-385 |
| 87 | Corporate actions never merge identities | KI | P | holds | relations with valid time (31_F3 D10) | CT-385 |
| 88 | Copies are one source-level witness | KI | P | holds with ADR 023 | CT-193 | CT-385 |
| 89 | Truth is a pure function of declared inputs | KI | P | holds with ADR 023 | CT-195 | CT-385 |
| 90 | Every statement names its explanation inputs | KI | P | holds | CT-196 | CT-385 |
| 91 | Inferred valid-time bounds are witness-anchored … | KI | P | holds with ADR 023, 051 | `bound_basis = INFERRED_TRANSITION` … | CT-385 |
| 92 | An accepted public statement has a displayable … | KI | P | holds with ADR 023, 028 | fragile read rule (32_F4 D6.6; CF-110 … | CT-385 |
| 93 | Uncontested claims never update trust | KI | P | holds | contestable slots only (32_F4 D3) | CT-385 |
| 94 | The breadth cap on unestablished sources | KI | P | holds | breadth cap (32_F4 D2, D11) | CT-385 |
| 95 | Hysteresis and a per-slot flip limit | KI | P | holds | CT-191 | CT-385 |
| 96 | Plan independence | KB | P | holds | planner release gate (33_F5 §7.9, D14) | CT-385 |
| 97 | No silent caps | KB | P | holds | CT-202 | CT-385 |
| 98 | Read at t over `[K_floor, w]` | KB | P | holds with ADR 026, 028, 044 | CT-205, CT-206 | CT-385 |
| 99 | Grounding only through the registry | KB | P | holds with ADR 027 | CT-209 | CT-385 |
| 100 | Removal → unknown, never no | KB | P | holds | 33_F5 D2 | CT-385 |
| 101 | Probability samples with stored π; judges are not … | KI | P | holds | CT-211 | CT-385 |
| 102 | Every quality number names its full frame | KI | P | holds with ADR 024 | CT-215 | CT-385 |
| 103 | Fit/eval separation | KI | P | holds with ADR 024 | hash partition fixed per unit (34_F6 D4) | CT-385 |
| 104 | Frozen-cut comparison; a no-op gives an empty diff | KI | P | holds | paired diffs at a frozen cut (34_F6 D10) | CT-385 |
| 105 | Coverage names its reference population | KI | P | holds | 34_F6 D8 | CT-385 |
| 106 | No tenant data in frames | KI | P | holds | frame construction (34_F6) | CT-385 |
| 107 | Routing determinism | SR | P | holds with ADR 032, 064 | pinned replay digests (40_H1) | CT-385 |
| 108 | Encoder/view agreement | MM | P | holds with ADR 018 | encode once per model named in the … | CT-385 |
| 109 | Hard constraints from the request only | SR | P | holds with ADR 038 | CT-219 | CT-385 |
| 110 | Deadline safety | SR | P | holds | REQ-H2-04/05 | CT-385 |
| 111 | Single I/O boundary | SR | P | holds | REQ-H2-01 | CT-385 |
| 112 | Correctness nodes never degrade | SR | P | holds with ADR 035, 034, 037 | degradation lattice; REQ-H2-10 | CT-385 |
| 113 | Bounded amplification | SR | P | holds | REQ-H2-07/20 | CT-385 |
| 114 | Interest-counted cancellation | SR | P | holds | REQ-H2-13 | CT-385 |
| 115 | Deterministic fusion | SR | P | holds | fixed point, total sort key, recorded … | CT-385 |
| 116 | One result per key (per profile: `compat` expands cross-host members after the rerank, ADR-076 item 1) | SR | P | holds with ADR 008, 027, 035, 076 | collapse before rank assignment (42_H3 … | CT-385 |
| 117 | Fused scores are internal | SR | P | holds | CT-229 | CT-385 |
| 118 | Stage monotonicity | SR | P | holds | 43_H4 | CT-385 |
| 119 | Bounded promotion | SR | P | holds | bounded blend (43_H4 D4) | CT-385 |
| 120 | Deterministic, internal scores | SR | P | holds with ADR 036, 038 | quantisation, total key, model set in … | CT-385 |
| 121 | Terminating deep loop | SR | P | holds with ADR 036 | 43_H4 §6.7 | CT-385 |
| 122 | Rerank reads indexed text only | SR | P | holds | reads by `obs_id` (43_H4 D3) | CT-385 |
| 123 | Verbatim unit-run excerpts | SR | P | holds | 44_H5 | CT-385 |
| 124 | Every excerpt has reproducing locators | SR | P | holds | 44_H5 | CT-385 |
| 125 | No hidden-block text in any excerpt | SR | P | holds with ADR 037 | no units for hidden blocks (44_H5 §6.3) | CT-385 |
| 126 | Highlight work ≤ one L-pool batch per request | SR | P | holds | window caps (44_H5 D3) | CT-385 |
| 127 | No unsupported delivered statement | AG | P | holds with ADR 046 | CT-247 | CT-385 |
| 128 | Citations ⊆ pack ⊆ read set | AG | P | holds with ADR 027 | server-resolved cite ids (46_I1 D2) | CT-385 |
| 129 | No instruction disables grounding | AG | P | holds | policy precedence + independent … | CT-385 |
| 130 | No evidence, no value | AG | P | holds | assembly from evidence (47_I2 DD4) … | REQ-I2-10's hook |
| 131 | Untrusted content never steers | AG | P | holds | data-flow isolation, URL provenance … | CT-385 |
| 132 | The controller owns stopping | AG | P | holds | stop ladder (47_I2 DD3); test REQ-I2-07 | REQ-I2-07's hook |
| 133 | Item only if all criteria `yes` | AG | P | holds with ADR 044 | 48_I3 DD2 | CT-385 |
| 134 | One live item per entity key | AG | P | holds | CT-265 | CT-385 |
| 135 | No repeated paid verification | AG | P | holds with ADR 044 | verdict ledger (48_I3 DD1) | CT-385 |
| 136 | No monitor re-delivery | AG | P | holds with ADR 051 | seen-set (48_I3 DD4, D12) | CT-385 |
| 137 | Valid, cited enrichments | AG | P | holds with ADR 044 | 48_I3 enrichment validation | CT-385 |
| 138 | Log-ordered billing | AG | P | holds with ADR 044 | 45_I4 DD1, DD3; test REQ-I4-10 | REQ-I4-10's hook |
| 139 | Holds resolve only on evidence | AG | P | holds | 45_I4 DD1; test REQ-I4-09 | REQ-I4-09's hook |
| 140 | No silent model substitution | AG | M → INV-58 | holds | CT-275 | REQ-I4-19's hook |
| 141 | Job isolation | AG | P | holds | 45_I4 DD5; test REQ-I4-17 | REQ-I4-17's hook |
| 142 | Controller determinism | AG | P | holds | 45_I4 DD2; test REQ-I4-04 | REQ-I4-04's hook |
| 143 | Code lines and package names verbatim | SR | P | holds | extractive packs (49_I5 D13) | CT-385 |
| 144 | Version attribution carries rule, clock and cut … | SR | P | holds with ADR 038, 039 | 49_I5 D2–D4 | CT-385 |
| 145 | Removal reaches code examples, including cluster … | RC | P | holds | 49_I5 §6 (FD-8) | CT-385 |
| 146 | Bounded spend | AG | P | holds with ADR 043 | spend leases carved from the team … | CT-385 |
| 147 | Tenant confinement (covers corpus-derived data, INV-205) | AG | P | holds with ADR 041, 077 | CT-290 | CT-385 |
| 148 | Retention class dominates sinks | RC | P | holds | CT-292 | CT-385 |
| 149 | No credential passthrough | AG | P | holds | adapter internal principal (51_J2 D5) … | CT-385 |
| 150 | Rank safety | DIP | P | holds | block-max MaxScore with valid bounds … | CT-385 |
| 151 | Stats-independent bytes | DIP | P | holds | Pareto (tf′, norm) block metadata … | CT-385 |
| 152 | One analyser | DIP | P | holds | CT-297 | CT-385 |
| 153 | No hidden new rare term | DIP | P | holds | CT-303 | CT-385 |
| 154 | Space closure | MM | P | holds with ADR 016 | CT-305, CT-308, CT-309 | CT-385 |
| 155 | Codebook closure | DIP | P | holds | manifest checker; shard … | CT-385 |
| 156 | Filter exactness | DIP | P | holds with ADR 013 | EXACT / FILTERED-IVF with shard … | CT-385 |
| 157 | Deterministic shard response | DIP | P | holds | integer kernels, `doc_key` ties … | CT-385 |
| 158 | Count soundness | DIP | P | holds with ADR 013 | CT-317 | CT-385 |
| 159 | Filter determinism | DIP | P | holds with ADR 013 | CT-316, CT-320 | CT-385 |
| 160 | Three-valued exactness in the KE | KB | P | holds | CT-321 | CT-385 |
| 161 | Residency precedes activation | MM | P | holds with ADR 016 | CT-075 | CT-385 |
| 162 | Logical release, physical materialisation; a … | MM | P | holds | segment checksums; segment replication … | CT-385 |
| 163 | Overlay closure | DIP | P | holds with ADR 015 | `VersionedOverlay` (39_G5 §3, D2) | CT-385 |
| 164 | Bounded residency window | DIP | P | holds with ADR 015, 016 | CT-327 | CT-385 |
| 165 | Politeness bound | AS | P | holds with ADR 004 | CT-334 | CT-385 |
| 166 | Fail-closed robots for automation | AS | P | holds with ADR 003 | CT-333 | CT-385 |
| 167 | Verdict provenance | AS | P | holds with ADR 003 | CT-333 | CT-385 |
| 168 | Monotone-down signals (extended by `70_X10` INV-X10-d: domain and CDN 429 signals only lower or freeze, and only C3's additive step raises) | AS | P | holds | gateway reflex; freeze-then-clamp on … | CT-385 |
| 169 | Kind-matched gate class at activation | FCC | P | holds with ADR 065 | CT-345 | CT-385 |
| 170 | Judge and gold independence | FCC | P | holds with ADR 061 | independence attestation; REQ-K1-14 | CT-385 |
| 171 | Named evaluation numbers | FCC | P | holds | CT-345 | CT-385 |
| 172 | Census for zero tolerance | FCC | P | holds with ADR 065 | REQ-K1-05 | CT-385 |
| 173 | No tenant text in evaluation data except opt-in … | FCC | P | holds with ADR 064, 017 | provenance validator; REQ-K1-19 | CT-385 |
| 174 | Per-slice gating, worst slice reported | FCC | P | holds | REQ-K1-03 | CT-385 |
| 175 | Determinism canary | FCC | P | holds | REQ-K1-08 | CT-385 |
| 176 | Named measurement; quantiles merged, never averaged | FCC | P | holds with ADR 059 | CT-351, CT-352 | CT-385 |
| 177 | Telemetry is subordinate; sink content classes | FCC | P | holds | CT-351 | CT-385 |
| 178 | Tested restores; deny set first | FCC | P | holds | CT-357 | CT-385 |
| 179 | No authority from time alone (epochs, self-fence) | FCC | P | holds with ADR 044, 016 | CT-358 | CT-385 |
| 180 | One home, fenced; one cross-region quorum | RC | P | holds with ADR 048 | CT-358, CT-359 | CT-385 |
| 181 | Every suppression has a basis and evidence | RC | P | holds | CT-071, CT-362 | CT-385 |
| 182 | Adds commute; lifts single-writer | RC | M → INV-180 | holds with ADR 048 | CT-155 | CT-385 |
| 183 | Registered egress only | RC | P | holds with ADR 048, 003 | CT-365 | CT-385 |
| 184 | Untrusted bytes without secrets or routes | RC | P | holds | CT-366 | CT-385 |
| 185 | Attested, non-executable artefacts only | RC | P | holds | CT-368 | CT-385 |
| 186 | Legal hold is the only override (against a tenant's own corpus or document delete, only a legal preservation obligation keeps a copy, sealed in the legal-records store; Q-46(e) as narrowed by Q-50, ADR-081 item 1) | RC | P | holds | CT-364 | CT-385 |
| 187 | Most-restrictive composition | AS | P | holds with ADR 003, 050 | CT-363, CT-370 | CT-385 |
| 188 | Cost and price never mix | FCC | P | holds with ADR 055, 043 | CT-372 | CT-385 |
| 189 | Every dollar attributed (≥ 99.9%) | FCC | P | holds | CT-374 | CT-385 |
| 190 | Forward-only repricing; commitments ≤ 12-month floor | FCC | P | holds with ADR 057 | CT-372 | CT-385 |
| 191 | Unit costs reproducible from (worksheet version … | FCC | P | holds (worksheet v4 · price book v2, `73_X13`; held under v3, `65_X6`; was fails) | CT-373 | CT-385 |
| 192 | Lift restores reachability | RC | N | holds with ADR 050 | ADR-050 §2 (lift path and … | CT-385 |
| 193 | AI-use reservation | RC | N | holds with ADR 050 | CT-337 | CT-385 |
| 194 | Adapters only | X3 | N | outside X2 pass | adapter traits + conformance suites … | CT-385 |
| 195 | Stack register complete and gated | X3 | N | outside X2 pass | CT-380 | CT-385 |
| 196 | Oracle equality | X3 | N | outside X2 pass | oracle modes (60_X3 D9, D15) | CT-385 |
| 197 | Contract-first | X4 | N | outside X2 pass | contract lint (61_X4 D4) | CT-385 |
| 198 | No unversioned behaviour change | X4 | N | outside X2 pass | CT-386 | CT-385 |
| 199 | Every hook runs | X4 | N | outside X2 pass | CT-384, CT-389 | CT-385 |
| 200 | No third-party content in the repository | X4 | N | outside X2 pass | CT-382, CT-387 | CT-385 |
| 201 | Stage ratchet | X4 | N | outside X2 pass | milestone gates (61_X4 D1, D9) | CT-385 |
| 202 | Fixture-only egress outside live profiles | X4 | N | outside X2 pass | CT-365, CT-388 | CT-385 |
| 203 | Inventory completeness | X4 | N | outside X2 pass | CT-385 | CT-385 |
| 204 | Structured answers are valid or an error | AG | N | outside X2 pass | CT-031; admission against an estimated output-token budget, then schema validation (REQ-X8-3) | REQ-X8-3's hook |
| 205 | Corpus-derived data stays in scope (`69_X9` INV-X9-a) | X9 | N | outside X2 pass | the leak-channel registry (CT-292), `TC` in cache keys, tenant KE partitions | the cross-tenant canary audit (REQ-X9-10) |
| 206 | Tenant deletes dominate within the corpus (INV-X9-b) | X9 | N | outside X2 pass | CT-394 tombstone log; `D_max_corpus` fail-closed | the delete-then-read matrix and the stale-watermark test (REQ-X9-13) |
| 207 | One-way statistics: public statistics may inform a tenant's scoring, never the reverse (INV-X9-c) | X9 | N | outside X2 pass | corpus-local statistics smoothed one-way (REQ-X9-07) | the statistics provenance check plus canary terms |
| 208 | No priority inversion at a gateway (`70_X10` INV-X10-b): no user permit is refused or expires while the user class is below its ceiling and the gateway admits background work in the same time window; sheds at the ceiling are by design (§IV.6.7.4 (iv); O6-e2e-crawl-6) | X10 | N | outside X2 pass | class priority, reserved user slots and a CPU lane; background shed first (REQ-X10-02) | a K2 page on any inversion (REQ-X10-03) |
| 209 | A predicted template never feeds extraction (INV-X10-c) | X10 | N | outside X2 pass | CT-397 (`TemplateShapeIndex`); shape suspension above 5% mispredictions | REQ-X10-04's hook |
| 210 | The capability heuristic loosens only with review (INV-X10-e) | X10 | N | outside X2 pass | CT-398 (`CapabilityHeuristic@v`), versioned configuration | REQ-X10-08's hook (fixture `C1-FX-1`) |

## §III.15 The contracts map

This section is the single source of truth for CT ids (PLAN §4; ADR-069). Plane sections name the CT ids they produce and consume in item 4 and never redefine a contract; a field change is an ADR. Wire fields of public contracts are Part I's.

**Requirements.**

- **REQ-X1-03 (MUST)** `stage: S0` Edge completeness. Every contract in the contracts register with a producer and a consumer names its transport (an E4 edge-register entry, an API or a table read) and exactly one owner. Every E2 DAG emission node maps to an E4 edge. This closes X1-G-01, -04, -05, -06, -16 and -38 as a class (F3). *Acceptance:* a register lint finds zero producer–consumer pairs without a transport or an owner. *(source: `58_X1` F3; ADR-010 item 6; ADR-026; ADR-031; ADR-049; stage: the lint runs over `contracts/` from S0, INV-197)*
- **REQ-X2-77 (MUST)** `stage: spec` The contracts map passes the ownership lint: every CT row names exactly one owner ledger row, and every superseded, merged or alias row names its successor. *Acceptance:* the lint passes on §2's [§III.15.5] 379 rows, and a fixture row with zero or two owners fails the spec build. *(source: `59_X2`; ADR-069 D1, D5)*
- **REQ-X2-78 (MUST)** `stage: spec` Every ADR that changes a contract is cited in that contract's row. *Acceptance:* a cross-index of ADR → CT built from ADR-001…ADR-073 matches Part III, and deleting ADR-003 from CT-272's row fails the lint. *(source: `59_X2`; ADR-069 D4, D5)*
- **REQ-X2-79 (MUST)** `stage: spec` CT-378 and CT-379 are specified in Part III with owner, consumers, key fields and versioning. *Acceptance:* a renderer conformance test emits per-field `support_sources` with probe keys and `render_deny_epoch`. A lease test runs grant → renew → settle → release, and in `HOME_OUTAGE` mode it writes the regional outage journal before use. *(source: `59_X2`; ADR-069 D3; discharged by §III.15.2)*
  - *Amended by O4-separation-4:* the two system tests are carried by build-staged REQs: the renderer conformance test by REQ-X2-61 (S1, §XII.3); the lease grant → renew → settle → release test by REQ-J1-15 (S0, §XI.1). The `HOME_OUTAGE` journal case is assigned to Part X's job-envelope REQs (§X.4).

### §III.15.1 The ownership rule

A contract's owner is the one ledger row that **emits it in production** and answers for its schema version and its compatibility promise. Rows that wrote its normative text or define a format it uses are text rows or format rows, never owners (ADR-069 D1).

| Case | Owner | Examples |
|---|---|---|
| a public API surface | the runtime plane that executes it; the B1 or A3 note is the text row | CT-027 → H2; CT-028 → I1; CT-030 → H3 |
| a registry or code list that is a spec artifact | its registry row | CT-048 → B1; CT-064 → B2 |
| an intake, transport or telemetry contract with many emitters | the row that defines the schema and admits records | CT-077 → C1; CT-149…156 → E4; CT-348 → K1 |
| a derived column executed on E2 | its definition row; E2 owns only CT-134…140 | CT-238 → H5; CT-298 → G1; CT-306 → G2 |
| an artifact built in another row's format | the builder; the format row owns the format definition | CT-299, CT-311, CT-318 → G5; CT-321…323 → F5 |
| a request-time IR or signal | the row that builds it | CT-061, CT-062, CT-316 → H1; CT-059, CT-065 → H2 |
| a superseded, merged or alias row | no owner; it resolves to its successor | CT-004 → CT-039; CT-214 → CT-345; CT-220 → CT-319 |
| an observed (A3) contract row | no owner; it resolves to its normative row (O4-consistency-9) | CT-001 → CT-027; CT-003 → CT-028; CT-011 → CT-054 |

**Owner rulings where the clusters disagreed** (ADR-069 D2): CT-306 → G2; CT-316 → H1; CT-281 and CT-286 → H1; CT-283 → I5; CT-348 → K1; CT-214 merged into CT-345.

**Lints** (REQ-X2-77, REQ-X2-78, REQ-X1-03). The spec build fails on a CT row with zero or two owners, a superseded or merged row without a successor, a contract-changing ADR missing from the row, or a producer–consumer pair without a transport. INV-197 extends the single-owner rule to the code's `contracts/` tree (§XV.4).

### §III.15.2 The two new rows (REQ-X2-79)

**CT-378 `EntityPageRender` + `RenderProgress`.**
- **Owner:** G5, as the entity-page renderer inside web-index build and publication (§VIII.5; ADR-026).
- **Consumers:** the observation layer and E2 (the synthetic observation, `source_class = ke`); G5's release coordinator (`ke_cut`); H5 (hydration, the band-0 item, the field filter); K3 through ADR-049 (removal); I1 through CT-242 (citations).
- **Key fields.** `EntityPageRender{entity_id, type, ns, doc_key, rev, ke_commit_ts, K_read = (ke_commit_ts, D), status ∈ live | merged_into | split | suppressed | deleted, render_version = H(template@v, view@v, renderer@v, licence_policy@v, dispute_rule@v), inputs_ref (RenderInputs digest), lane, cause, fields[]{path, statement_key@version, rendered, truth_status, fragile, grounding_bucket, support_sources[]{source_key, obs_id, claim_id, group_id, license_flags, displayable, doc_key?, url_key?, content_digest?}, attribution[], span}, citations[], licence_decisions[], omitted[], obs_id, payload_digest, t_render, render_deny_epoch}`. `RenderProgress{fc2_partition, live_complete_through, at_docs_version V, backfill[]{lane_id, cause, outstanding, oldest_ke_ts, projected_drain}, heartbeat_at}`.
- **Semantics.** A render is a pure function of `(RenderInputs, template@v, licence_policy@v, dispute_rule@v)`; every field records all its supports, displayable or not; the URL-derived probe keys let H5 filter field by field without resolving URLs from `obs_id`, and `render_deny_epoch` lets it probe only suppressions added since the render. The same two fields apply to FC-4 records (CT-207).
- **Versioning.** Proposed (new, X2); a field change is an ADR. A template change mints a new `render_version` and re-renders on the render backfill path (ADR-073 (b)).

**CT-379 J1 spend- and envelope-lease API.**
- **Owner:** J1, its regional lease broker (§XI.1; ADR-041 §8).
- **Consumers:** gateway nodes (synchronous spend leases) and the job runtimes holding spend envelopes (I3 Websets, I4 jobs); it is the J1 side of CT-271.
- **Key fields and semantics.** `grant(scope ∈ {team, key, job}, amount, ttl) → leaseId`, `renew`, `settle(consumed)`, `release`. A Websets envelope is min(ceiling, key budget remaining, team available), leased in rolling chunks of ≤ 60 s of spend, one outstanding chunk at a time; each renewal re-reads all three terms, so an `exposed` key clamp bites within one chunk (ADR-043 §1; ADR-040). A lease is recorded in the ledger, or in `HOME_OUTAGE` mode in the regional outage journal, before use (ADR-043 §5).
- **Versioning.** Proposed (new, X2); additive fields only without an ADR.

### §III.15.3 Transports and edge completeness (REQ-X1-03)

Every contract with a producer and a consumer names one transport: an **E4 edge** (a doorbell CT-149, keyed feed CT-150, work queue CT-151, outbox relay CT-153, replication stream CT-154 or broadcast table CT-155), each with a row in E4's edge register naming consumer class, effect key, position, retention, pressure rule and region (§VI.4; ADR-010 item 6); an **API** (an RPC or HTTP contract); or a **table read** at a published cut. ADR-010 and ADR-049 §6–§7 added the edges the walks found unowned (outlinks → C1, the link graph, robots-directive emission, the FC-1 `withdraw` emitter).

**OQ-494** (was GAP-III-3; minted by Q-47(13), ADR-080 item 21): the contracts register carries no transport column, so the table in §III.15.5 cannot yet show each row's transport; the REQ-X1-03 lint needs that column (or a join to E4's edge register) before it can pass. Owner: the coordinator, as register owner (O6-coverage-fidelity-4).

### §III.15.4 The cross-plane seams

The arrows of §III.1.1 are these contracts (`Y13` §7.2 gives each one's producer plane, consumer planes and key semantics; §III.15.5 gives owner and consumers):
- **shell → serving and jobs:** CT-287 ⊃ CT-290 (`AdmissionContext` ⊃ `TenantContext`, signed, accepted only from the gateway or the job runtime), CT-379 (leases), CT-043 (metering);
- **clients ↔ runtime:** CT-027, CT-029, CT-031…033 (lifecycle-versioned, `compat` and `extended` profiles, INV-18), CT-065 (the token), CT-047 (the job model and event log);
- **serving ↔ web index:** CT-066 (manifest and registry), CT-327 (serving directory; bindability per (R, M) per replica), CT-222 (shard RPC), CT-316 (`FilterSpec`, canonical and request-only);
- **serving and agentic → model plane:** CT-016 (model gateway; a model version is part of artifact identity), CT-144 (model set `M`), CT-270 (LLM gateway; reserve then settle, at most one in-class failover inside the deadline);
- **observation layer → consumers:** CT-074 (`ObservationCommitted`; pointers and keys, at-least-once);
- **between the stacks:** CT-068 (FC-1), CT-069 (FC-2), CT-378 (renders and progress), CT-070, CT-207, CT-208, CT-210 (FC-3, FC-4), CT-067 and CT-205 (KE time), CT-072 (KE cursor);
- **removal and data platform:** CT-071 (deny set; additive enum changes only), CT-160 and CT-161 (closure and copy classes, INV-52), CT-376 (citation index), CT-157 (migration record), CT-122 and CT-125 (selection and tier plan);
- **control:** CT-345 (gate record), CT-358 (coordination: lease, epoch, CAS, `op_id`), CT-064 and CT-372 (worksheet and price book, one writer each, forward-only versions); demand aggregates CT-018 and CT-088 (aggregate-only, INV-30).

**Disconnect semantics per path** (ADR-044 §11): on the job lane a disconnect never cancels (only an explicit cancel does; billing is log-ordered, INV-138); on the synchronous path it aborts the request through H2's interest-counted cancellation (billing per delivered stage; Answer bills at the `citations` chunk); for an MCP request it cancels only that request's wait.

**Owners by stream** (contracts owned): F 62 · I 54 · E 44 · H 41 · K 39 · C 38 · G 32 · J 28 · D 19 · X 11 · B 3 · L 1 · O 1. Eight rows are superseded or merged (CT-004, CT-012, CT-015, CT-022, CT-024, CT-057, CT-214, CT-220), and ten are observed rows that resolve to their normative rows (CT-001…003, CT-005…011).

### §III.15.5 The map (CT-001 … CT-398)

398 rows: CT-001…CT-379 from `59_X2` §2.2, CT-380…CT-389 from the register (X3, X4), CT-390 and CT-391 from the register (X7, X6), and CT-392…CT-398 from the register (X9: CT-X9-1…5; X10: CT-X10-1, -2). **Owner** is the single owner ledger row, or `→ CT-n` for a superseded, merged, alias or observed row. Interface, consumer and version cells are abbreviated where they end in "…"; the full text, key fields and folded deltas are in the contracts register (`docs/research/registers/contracts.md`). **ADRs** lists, by number, every ADR the register row cites plus every ADR whose text names the contract (III-SR-2).

*Synthesis ruling (III-SR-2):* REQ-X2-78 needs every contract-changing ADR in the row. The register's folded citations (ADR-069 D4) miss some ADRs that do change a contract (for example ADR-028's `(ts, D)` on CT-066's `ke_cut`), and a text mention is not always a change. The conservative reading is the union of the register's citations and the ADRs that name the contract; the lint's exact ADR → CT cross-index narrows it when built.

| CT | Interface | Owner | Consumers | Version | ADRs |
|---|---|---|---|---|---|
| CT-001 | POST /search (API) | → CT-027 (observed) | external clients, Answer … | lifecycle | 069 |
| CT-002 | POST /contents (API) | → CT-029 (observed) | clients, Agent, Websets | lifecycle | 069 |
| CT-003 | Search SSE stream (event) | → CT-028 (observed) | clients | lifecycle | 069 |
| CT-004 | Entity payload (message) | → CT-039 | serving → clients | versioned | 069 |
| CT-005 | POST /findSimilar (API, deprecated) | → CT-030 (observed) | clients | lifecycle | 069 |
| CT-006 | POST /answer (+ SSE) (API) | → CT-031 (observed) | clients | lifecycle | 069 |
| CT-007 | Agent runs API + event stream + replay (API … | → CT-032 (observed) | clients, MCP, Batch, /responses (via CT-396) | lifecycle | 069, 077 |
| CT-008 | Websets API (/v0/websets, searches, items … | → CT-033 (observed) | clients | lifecycle | 069 |
| CT-009 | Websets events + webhooks (event) | → CT-035 (observed) | clients | lifecycle | 069 |
| CT-010 | Search Monitors API + webhook payloads (API … | → CT-036 (observed) | clients | lifecycle | 069 |
| CT-011 | Batch API (beta) (API) | → CT-054 (observed) | clients | lifecycle | 069 |
| CT-012 | Error envelope + x-request-id (message) | → CT-041 | all consumers | lifecycle | 041, 069 |
| CT-013 | Admission and region headers (message) | J1 | clients | lifecycle | 041, 069 |
| CT-014 | Team keys API (API) | J2 | clients | lifecycle | 041, 069 |
| CT-015 | MCP tool surface (API) | → CT-050 | MCP clients | lifecycle | 041, 069 |
| CT-016 | Model gateway (API) | E3 | processing derived columns … | versioned | 018, 019, 038, 044, 045, 066, 069, 070, 073 |
| CT-017 | Version index (table/API) | E1 | Snapshot search and contents |  | 001, 007, 069 |
| CT-018 | Demand aggregate feed (event) | H2 | crawl scheduler, corpus … |  | 002, 006, 069, 074 |
| CT-019 | *(omitted from the public edition)* | — | — | — | — |
| CT-020 | *(omitted from the public edition)* | — | — | — | — |
| CT-021 | `ObservationCommitted` / `HeadAdvanced` … | E1 | data platform |  | 001, 069 |
| CT-022 | `EntityRevisionCommitted(entity, prev, new, ch … | → CT-069 | KE query engine; entity-page … |  | 026, 069 |
| CT-023 | per-stack … | G5 | serving replicas |  | 069 |
| CT-024 | entity-page feed version fields … | → CT-069 | web index (entity-page renderer) |  | 026, 028, 069 |
| CT-025 | Agent Monitors API: `POST /agent/monitors` (+ … | I2 | tenants, clients; MCP (none yet) | beta ( … | 047, 069 |
| CT-026 | Beta-gating header `<P>-Beta` (alias `Exa-Beta`) (message) | J1 | clients | a dated token … | 041, 069 |
| CT-027 | `POST /search`, all tiers | H2 | clients, Answer, Agent, Monitors | lifecycle | 032, 035, 038, 069 |
| CT-028 | Search SSE stream | I1 | clients | lifecycle | 033, 069 |
| CT-029 | `POST /contents` | H2 | clients, Agent, Websets | lifecycle | 037, 069 |
| CT-030 | `POST /findSimilar` (deprecated, C1) | H3 | clients | lifecycle | 032, 035, 069 |
| CT-031 | `POST /answer` plus SSE | I1 | clients | lifecycle | 047, 069 |
| CT-032 | Agent runs API plus events | I4 | clients, MCP, Batch | lifecycle | 044, 045, 069 |
| CT-033 | Websets API | I3 | clients | lifecycle | 043, 044, 069 |
| CT-034 | Imports API (C1) | I3 | clients | lifecycle | 043, 069 |
| CT-035 | Websets events and webhooks | I3 | clients | lifecycle | 044, 069 |
| CT-036 | Search Monitors API and webhook payloads (C1) | I3 | clients | lifecycle | 069 |
| CT-037 | Websets monitors API (C1) | I3 | clients | lifecycle | 044, 069 |
| CT-038 | Snapshot read mode (C2) | H2 | clients | lifecycle | 007, 069 |
| CT-039 | Entity payload and entity-page namespace | F5 | serving → clients | lifecycle | 028, 029, 069 |
| CT-040 | Vertical view-shape declaration (view, lane … | F5 | serving router | lifecycle | 069 |
| CT-041 | Error registry and per-surface serialisers | J1 | all | lifecycle | 041, 069, 076, 077 |
| CT-042 | Request identity, tracing, timing and region … | J1 | clients, K2 | lifecycle | 041, 069 |
| CT-043 | Metering event | J1 | billing boundary (J1) | lifecycle | 041, 043, 045, 069, 077 |
| CT-044 | Admission headers and limits | J1 | clients | lifecycle | 041, 043, 069 |
| CT-045 | `Idempotency-Key` | I4 | clients | lifecycle | 069 |
| CT-046 | List envelope and cursor | J2 | clients | lifecycle | 041, 042, 069 |
| CT-047 | Canonical job model, state machine and event … | I4 | Agent, Websets, Monitors, Batch … | lifecycle | 040, 043, 044, 045, 069 |
| CT-048 | Warnings and notices registry | B1 | clients and models | lifecycle | 035, 037, 038, 069, 077, 078, 079 |
| CT-049 | Lifecycle, beta and deprecation annotations … | J1 | clients | lifecycle | 041, 069 |
| CT-050 | MCP tool surface (C1) | J2 | MCP clients | lifecycle | 041, 042, 069 |
| CT-051 | SDK surface (C1) | J2 | developers | lifecycle | 041, 042, 069 |
| CT-052 | Team keys API (thin) | J2 | clients | lifecycle | 040, 041, 069, 077 |
| CT-053 | Compliance profiles (ZDR C1; HIPAA-like C3) | J1 | all planes | lifecycle | 069, 072, 074 |
| CT-054 | Batch API (C2) | I4 | clients | lifecycle | 069 |
| CT-055 | Removed endpoints (`/research/*`; 410 `ENDPOINT_REMOVED`) | J1 | clients | lifecycle | 041, 042, 069, 076 |
| CT-056 | Connect tool registry (C2) | I4 | providers | lifecycle | 047, 069 |
| CT-057 | Knowledge-query cursor, version-pinned | → CT-072 | Search, Websets | lifecycle | 069 |
| CT-058 | Response-profile header `<P>-Profile` | J1 | clients | lifecycle | 041, 069 |
| CT-059 | Release header and pin (`x-<P>-release` … | H2 | clients, K1 | lifecycle | 069 |
| CT-060 | Webhook delivery policy (retries, attempts … | I4 | receivers | lifecycle | 069 |
| CT-061 | `QueryClassification` record (internal) | H1 | H2 request-DAG builder (plan) … | additive | 032, 069 |
| CT-062 | Routing policy artifact | H1 | H2, K1 gate | versioned | 032, 069 |
| CT-063 | Search notice codes (additions) | B1 | API clients (models) | open code set … | 032, 035, 069 |
| CT-064 | Capacity worksheet (files: `assumptions.csv` … | B2 | every plane row (C–K), L4, K4 … | additive | 021, 025, 054, 055, 063, 066, 069, 071, 075 |
| CT-065 | Read-set token (`x-<P>-release` …; `TC`) | H2 | clients, K1, jobs |  | 016, 018, 028, 032, 034, 069, 077 |
| CT-066 | Web release manifest + registry (P1–P7) | G5 | serving replicas, K1, K2 … |  | 010, 011, 012, 013, 015, 016, 018, 026, 028, 032, 038, 069 |
| CT-067 | KE commit timestamp, per-backend watermark … | F5 | KE query, FC-2, FC-4, Agent … |  | 028, 030 |
| CT-068 | FC-1 docs → KE change feed | E2 | F2 |  | 021, 031, 049, 069 |
| CT-069 | FC-2 `EntityRevisionCommitted` / entity-page … | F5 | web entity-page renderer → … |  | 026, 069 |
| CT-070 | View-shape consistency fields + the … | F5 | serving router |  | 069 |
| CT-071 | Suppression record, deny epoch and the … (scope `tenant_corpus`) | K3 | every enforcement point |  | 048, 049, 050, 051, 052, 069, 074, 077 |
| CT-072 | KE enumeration cursor (pin choice; `CURSOR_LIMIT_REACHED`; expiry reasons) | F5 | I3, I4, Agent Monitors |  | 028, 044, 047, 078, 079 |
| CT-073 | Change-feed cursor | E4 | feed consumers, Agent Monitors … |  | 010, 069 |
| CT-074 | `ObservationCommitted` (+ head advance) | E1 | docs pipeline, KE, version … |  | 001, 005, 006, 019, 026, 031, 050, 069 |
| CT-075 | Replica and region activation report (`ke_gate`) | G5 | release registry, K2 |  | 010, 016, 032, 069, 079 |
| CT-076 | Monitor window cursor | I3 | Monitor runs |  | 069 |
| CT-077 | `UrlCandidate` (event) | C1 | C1 | at-least-once … | 010, 069, 073 |
| CT-078 | URL registry + change feed (table) | C1 | C2, C3, C4, D2/D3, E5, K2 |  | 050, 069 |
| CT-079 | Frontier dispatch `GetReady` + checkout TTL … | C1 | C4 (C3 readiness) |  | 006 |
| CT-080 | Alias / equivalence edges (table) | C1 | D2/D3, G5, serving Contents … |  |  |
| CT-081 | Normalisation policy artefact (library + test … | C1 | gateway (B1 D10 coalescing) … | `p` pinned … |  |
| CT-082 | Host/domain discovery record (feature-store … | C1 | C2, C3, D3, K2 |  | 007, 010, 012 |
| CT-083 | Owner push intake (external API, extension … | C1 | C1 |  | 006, 069 |
| CT-084 | Schedule fields (inside the URL registry) | C2 | C1, C4, K2 |  | 006 |
| CT-085 | Change-and-value model (feature store) | C2 | D3, K1, K2, F-stream |  | 006, 007 |
| CT-086 | `RecrawlRequest` | C2 | C2 |  | 024, 050, 051, 069 |
| CT-087 | Budget plan and class ledger | C2 | C4, C1, K2, K4 | versioned | 004, 006 |
| CT-088 | `ServedDocAggregate` (refines CT-018) | H5 | C2, D3, K1 |  | 006, 069 |
| CT-089 | `crawl_class`, `sched_reason`, `lane_hint` … | C2 | C4, E4, K2 |  | 006 |
| CT-090 | Fetch permit | C4 | egress gateway |  | 003, 069 |
| CT-091 | Gateway fetch API | C4 | fetch controller, C6, C5 |  | 003, 004, 069 |
| CT-092 | `FetchOutcome` | C4 | E1 ingest (producer side of … |  | 003, 005 |
| CT-093 | Host/address feedback (`cdn_network`) | C4 | C3, C2, K2 |  | 003, 078 |
| CT-094 | Identity registry + public artefacts (key … | C4 | gateway, public | versioned | 003, 069 |
| CT-095 | Attempt log | C4 | K2, K4, C3 |  | 002 |
| CT-096 | vbucket assignment table | C4 | cells, C1, C6 router, gateways |  | 069 |
| CT-097 | `RenderRequest` | C5 | render queues |  | 069 |
| CT-098 | `RenderGrant` | C5 | render agent → gateway |  | 003, 004, 069 |
| CT-099 | `RenderOutcome` | C5 | E1 (CT-074 / CT-B3-10) |  | 001 |
| CT-100 | Render policy per host template | C5 | C2 (`r_i`), C6, K2 |  | 001, 004 |
| CT-101 | Paired comparison record | C5 | K1, C1 |  | 069 |
| CT-102 | Render budget ledger | C5 | C2, J1/C6, K4 |  | 004 |
| CT-103 | Render capacity/latency record | C5 | C6, C2, K2 |  | 004 |
| CT-104 | `Resolve` | C6 | Contents front, H2 `LiveFetch` … |  | 003, 005, 072 |
| CT-105 | Flight protocol | C6 | owner shard |  | 069 |
| CT-106 | Head-admission record (on `FetchOutcome` / … | C6 | E1 heads, docs pipeline, C1, K2 |  | 002, 006 |
| CT-107 | Live-fetch signals | C6 | C2 (CT-C2-05), C1 demand gate … |  | 002, 074 |
| CT-108 | Live quota config | J2 | C6 |  | 002, 004, 041, 069 |
| CT-109 | `ContentDocument` (artifact) | D1 | H5, serving, G1, G2, D2, D3, F2 … | extractor … | 010, 011, 031 |
| CT-110 | `TextRendering` (function / artifact) | D1 | serving | renderer is a … |  |
| CT-111 | `ContentInsufficiency` (signal) | D1 | C5, C2, K2 |  | 004, 011 |
| CT-112 | Extractor definition registry (table) | D1 | control plane, E2, K1 |  | 009, 011 |
| CT-113 | `SpanLocator` (type) | D1 | F2, H5, I1 |  | 026 |
| CT-114 | Template profile store (table) | D1 | D1, C1 | versioned | 026, 031, 069 |
| CT-115 | `DocEvidence` (artifact) | D2 | D2 resolution, K1 |  |  |
| CT-116 | `DocMetadata` (artifact) | D2 | G4, H5, D3, C2, F2 (FC-1) … |  | 009, 012 |
| CT-117 | `MentionSet` (artifact) | D2 | F2, F3, H5 |  |  |
| CT-118 | `HostProfile` (table) | D2 | D2, D3, C2, K2 | versioned | 012 |
| CT-119 | Alias dictionary (table) | F3 | D2 | versioned | 022, 069 |
| CT-120 | Category taxonomy + public mapping | D2 | H1, G4, K1 | a … |  |
| CT-121 | Metadata definition registry (table) | D2 | control plane, K1 |  |  |
| CT-122 | `SelectionVerdict` (artifact) | D3 | G5, C2, H3, K1, K2 | `verdict_gen` … | 010, 012 |
| CT-123 | `DupCluster` + change feed | D3 | G5, H3, F4, C2, C1, K1 |  | 008, 012 |
| CT-124 | `HostQuality` (table) | D3 | C1, C2, C3, F4, H4, K2 |  | 006, 010, 012 |
| CT-125 | `TierPlan` | D3 | G5, C2, K4, K1 | forward-only … | 010 |
| CT-126 | `SafetyLabels` (artifact) | D3 | G4/G5 filter view, H2 |  |  |
| CT-127 | Policy-suppression request | D3 | removal service (CT-B3-07 / … |  |  |
| CT-128 | Selection definition registry (table) | D3 | control plane, K1, E2 |  |  |
| CT-129 | Blob read `get(ref)` (API) | E1 | H5, C6, E2, D1, Snapshot, K1 |  | 001 |
| CT-130 | Table cut record | E1 | G5, E2, E4, D3, F2, K1 |  |  |
| CT-131 | Table commit operation | E1 | E2, E4, E5 |  | 001 |
| CT-132 | Retention root registration | E1 | E1 |  | 001, 007, 017, 065, 069 |
| CT-133 | Purge execution + receipt | E5 | E1 |  | 069 |
| CT-134 | Derived-column registry + desired-generation … | E2 | planners, E3, G5, FC-1, K1, K2 … | definition … | 010, 011, 016, 020, 049, 069 |
| CT-135 | Work descriptor (queue message) | E2 | E3, E4 |  | 019 |
| CT-136 | Candidate output (row-id-tagged column file + … | E2 | shard commit authority |  | 069 |
| CT-137 | Binding and fragment summary (table) | E2 | G5, FC-1, E5, K2 |  | 011, 069 |
| CT-138 | Derivation completion (version ranges + … | E2 | G5 P1, FC-1 (CT-068), E1 head … |  | 011 |
| CT-139 | Impact plan | E2 | control plane, budget ledger … |  | 017, 069 |
| CT-140 | Lineage query (backward / forward) + run … | E2 | E5, K2, K3, F2/F4, K1 |  | 015, 069 |
| CT-141 | Model registry entry | E3 | G2, H4, H5, F2, D1–D3, E2, K1 … | model digest | 019, 020 |
| CT-142 | Serving profile | E3 | callers, K4 |  |  |
| CT-143 | Runtime descriptor | E3 | G2 certificates, E2 bindings, K1 |  | 020, 070 |
| CT-144 | Model set (`M`) | E3 | G5 manifest, H2 read set, K1 |  | 016, 018, 032, 036, 038, 069 |
| CT-145 | Regional readiness report | E3 | G5 P3, H2, K2 |  | 017, 020 |
| CT-146 | Batch execution contract | E3 | E2 |  | 019, 069 |
| CT-147 | Pool pressure (signal) | E3 | E2 planner, C2 scheduler, K2 |  | 019 |
| CT-148 | GPU usage record | E3 | I4 ledger, K4, K2 |  | 017, 019 |
| CT-149 | Commit announcement (doorbell; event) | E4 | positional consumers |  | 010, 069 |
| CT-150 | Keyed feed log | E4 | feed consumers |  | 010, 026, 031, 049, 069 |
| CT-151 | Work-queue contract | E4 | E2, E3 |  | 010, 019, 069 |
| CT-152 | Pressure register | E4 | C2, C4, E2, E3, G5, K2 |  | 010, 011, 019, 069 |
| CT-153 | Outbox relay | E4 | consumers |  | 041, 049, 069 |
| CT-154 | Replication stream + replicated cut | E4 | read regions; G5, E1, H5 |  | 015, 069 |
| CT-155 | Broadcast table | E4 | enforcement points |  | 040, 041, 048, 049, 069 |
| CT-156 | Propagation stamps | E4 | K2 |  | 010, 011, 069 |
| CT-157 | Migration record | E5 | E2, G5, E3, K1, K2, K4, J |  | 016, 017, 019, 034, 069 |
| CT-158 | Migration events | E5 | as CT-157 (CT-E5-1) |  | 016, 019, 069 |
| CT-159 | Repair order | E5 | E2 planner, F2/F4, K1, K2 |  | 019, 020 |
| CT-160 | Removal closure | E5 | purge executors (E1, G5 … |  | 019, 049 |
| CT-161 | Copy-class registry | E5 | K3, K2, static check |  | 049, 069 |
| CT-162 | Purge plan and receipt | E5 | K3, K2, audit |  | 049, 053 |
| CT-163 | PurgeLog | E5 | every restore and replay path |  | 019, 048 |
| CT-164 | Derived suppression request | E5 | removal service (CT-071) |  | 048, 053 |
| CT-165 | Schema version register | E5 | producers and readers |  | 016, 019 |
| CT-166 | Type, predicate, datatype, vocabulary and … | F1 | F2–F6, H1, I3, B1 views | id never … | 023, 027, 069 |
| CT-167 | Claim + evidence tables (table) | F2 | F3, F4, F5, F6, E5, K3 | lifecycle | 021, 027, 066, 069 |
| CT-168 | Mention table (table) | F2 | F3 | `sigver` | 021 |
| CT-169 | Membership + resolution decision tables … | F3 | F4, F5 |  | 022, 069 |
| CT-170 | Statement table + current-value projection … | F4 | F5, FC-2 renderer, H5 |  | 023, 027, 066, 069 |
| CT-171 | Entity revision record (record) | F4 | FC-2 (CT-069) |  | 023, 026, 069 |
| CT-172 | Projection spec (manifest) | F1 | F5 backends |  | 026, 069 |
| CT-173 | Source mapping (config) | F2 | F2 ingest | versioned | 069 |
| CT-174 | `AssertionSet` (commit unit) | F2 | KE construction commit, F4, F6 |  | 021 |
| CT-175 | Task-template registry | F2 | router, CT-016, F6 | versioned | 060, 069 |
| CT-176 | Wrapper profile (field rules) | F2 | wrapper executor |  | 060 |
| CT-177 | Delivery manifest + acceptance | F2 | connectors, observation layer |  | 031, 069 |
| CT-178 | Licence policy record | F2 | F5, H5, K3, E5 |  | 021, 023 |
| CT-179 | Extraction work item + budget ledger (queue … | F2 | E3 scheduler, I4 |  | 025 |
| CT-180 | Extraction telemetry (table) | F2 | F6, K1, K2 |  |  |
| CT-181 | Resolution policy registry `policy@v` | F3 | F3 workers, F6, review UI | versioned | 022, 023, 024, 069 |
| CT-182 | Identifier-scheme semantics | F3 | F1 registry (extension), F2 … |  |  |
| CT-183 | Identity tables (membership, mention state … | F3 | F4, F5, K3, E5 | versioned | 022, 053, 069 |
| CT-184 | Identity change events on the KE change feed … | F3 | I3, I4/Agent Monitors, H5, FC-2 … |  |  |
| CT-185 | Resolve API (internal, read-only) | F3 | I3, I4, Agent Monitors |  | 030, 069 |
| CT-186 | Alias dictionary | F3 | D2, H1 | per KE cut | 022, 069 |
| CT-187 | Entity-link rows (table) | F3 | G5 release view, H5 |  | 027 |
| CT-188 | Review queue + lock contract | F3 | review tooling, K3, F6 |  | 063 |
| CT-189 | ER telemetry (table) | F3 | F6, K1, K2 |  | 022 |
| CT-190 | Resolution work item (queue message) | F3 | E3/E4 scheduler |  | 022 |
| CT-191 | Truth-policy registry `policy@v` | F4 | F4, F5, H5, F6 | versioned | 023, 024, 051, 069 |
| CT-192 | Source registry and trust table `trust@v` | F4 | F4, F6, K2, H4 | versioned | 024, 060 |
| CT-193 | Structural copy groups `groups@g` | F4 | F4, F3, F6 | `groups@g` | 022, 023 |
| CT-194 | Statistical dependence table `dep@v` | F4 | F4 only | versioned | 023 |
| CT-195 | Statement build API (incremental … | F4 | F2 commit path, F3 structural … |  | 022 |
| CT-196 | Explanation record + `Explain` | F4 | H5, I3/I4, Agent Monitors … |  | 023 |
| CT-197 | Freshness sidecar (table) | F4 | F5, H5, F6 | daily | 023, 031 |
| CT-198 | Truth telemetry (table) | F4 | F6, K1, K2 |  |  |
| CT-199 | Anomaly signals (`SplitHint`, `MappingHint`) | F4 | F3, F2 |  |  |
| CT-200 | Truth work item (queue message) | F4 | E3/E4 scheduler |  | 023 |
| CT-201 | KQ plan IR (`scope.tenant`; `pin?`, `traversal_wall_s?`) | F5 | KE router | versioned | 028, 069, 077, 079 |
| CT-202 | `KEQuery` RPC (`coverage.reasons ∋ stale_bind`) | F5 | H2, H5, Contents, I3/I4, Agent … |  | 018, 028, 030, 069, 079 |
| CT-203 | Plan explain record | F5 | H2, K1/F6, K2 |  | 024, 069 |
| CT-204 | KE statistics catalogue | F5 | planner, H1, K2 | versioned | 028, 069 |
| CT-205 | Watermark table / safe-time service | F5 | routers, H2, FC-2, K2 |  | 028, 030, 069 |
| CT-206 | Promotion and activation records | F5 | routers, K1, K2 |  | 028, 069 |
| CT-207 | FC-4(d) entity-document feed | F5 | G5 |  | 018, 026, 049, 069 |
| CT-208 | Listing plan + render contract (view c) | F5 | listing renderer |  | 069 |
| CT-209 | `GroundedCriteria` | F5 | I3, I2, H4 |  | 069 |
| CT-210 | Live-store contract (FC-3) | F5 | router, renderer |  | 069 |
| CT-211 | Label record and store | F6 | F2, F3, F4, K1, K2 | versioned | 024 |
| CT-212 | Audit task feed | F6 | review UI (shared with F3 D11) |  | 063 |
| CT-213 | Gate definition registry | F6 | K1 runner, F1–F5 release tooling |  | 024 |
| CT-214 | Gate record | → CT-345 | F1–F5 activation CAS, K2 |  | 024, 065, 069 |
| CT-215 | Quality estimates feed | F6 | K2, F3, F4, B2 |  | 024 |
| CT-216 | KE golden query suite and reference answers | F6 | F5, K1 |  | 024 |
| CT-217 | Quality hints | F6 | F2, F3, F4, C2 |  | 006, 024 |
| CT-218 | `RouterRelease` (artifact) | H1 | G5 manifest handle → serving … | gated by K1 | 018, 032, 069 |
| CT-219 | `QueryInterpretation` (LLM output schema) | H1 | H4 deep loop, I2 planner, I3 … |  | 027, 038, 069 |
| CT-220 | G4 filter statistics (assumed) | → CT-319 | H1 |  | 013, 038, 069 |
| CT-221 | `ExecContext` envelope | H2 | G5, F5, E3 (CT-016), E1/G5 … |  | 003, 069 |
| CT-222 | Shard query RPC | H2 | G5 |  | 013, 034, 069 |
| CT-223 | Plan-template schema, operator catalogue and … | H2 | H1, K1 |  | 032, 035, 036 |
| CT-224 | `PARTIAL_RESULTS` details | H2 | clients | open code set | 037, 038 |
| CT-225 | Node span schema | H2 | K2, K1 |  | 034, 035 |
| CT-226 | Admission signal and `admit()` | H2 | J1 |  | 032, 036, 041, 069 |
| CT-227 | `CandidateList` | H3 | H3 |  | 032, 069 |
| CT-228 | `FusionPolicy` | H3 | H3; K1 gate | released in … | 018, 069 |
| CT-229 | `FusedCandidateList` | H3 | H4, H5, H2 |  | 035, 036 |
| CT-230 | `SimilarPlan` | H3 | H2/H1 |  | 035 |
| CT-231 | Fusion explain record | H3 | H2 replay, K1 |  | 035 |
| CT-232 | `RerankPolicy` | H4 | H1, H2, K1 | released in … | 036, 069 |
| CT-233 | `RankedList` | H4 | H5, H2, I1/I2 |  | 035, 036 |
| CT-234 | Rerank pair profile | H4 | E3 (CT-016 `score`) |  | 019, 036 |
| CT-235 | `ExpandDecision` | H4 | H2 `Expand` |  | 032, 036 |
| CT-236 | `LlmSelect` | H4 | I4 gateway (CT-I4-1); offered … |  | 032 |
| CT-237 | Rank explain record | H4 | H2 replay, K1 |  |  |
| CT-238 | `PassageUnits` (`passages` column) | H5 | H5, G2, H4, F2, I1, K1 |  | 037, 069 |
| CT-239 | `WindowPlan` library + profiles | H5 | H4, G2, H5 |  | 036 |
| CT-240 | `HydrateRequest`/`HydratedResult` (the … | H5 | H2/H4 → H5 → `Serialize` |  | 035, 037, 049 |
| CT-241 | `HighlightSpec`/`HighlightSet` | H5 | serialiser, CT-242 (CT-H5-05) |  | 036, 037, 069 |
| CT-242 | `ContextPack` + `resolve()` | H5 | I1, I2, I3, I5, synthesis … |  | 026, 027, 037, 049, 050, 069 |
| CT-243 | Summary call profile on CT-270 (CT-I4-1) | H5 | I4 |  | 037 |
| CT-244 | Result provenance block (`extended`) | H5 | clients, K1, I1 | `extended` … | 037, 039, 072 |
| CT-245 | Impression feed | H5 | C2 |  | 006 |
| CT-246 | `SynthesizeRequest` / `SynthesisResult` | I1 | H2 (Answer, Search schema, deep … |  |  |
| CT-247 | `GroundingVerifier` | I1 | I1, K1, I2/I3 | versioned | 046 |
| CT-248 | Alias profile artifact | I1 | H2, I4, K1 | versioned | 047 |
| CT-249 | `SynthEvent` internal stream | I1 | per-surface serialisers | internal | 069 |
| CT-250 | `SynthesisRecord` | I1 | K2, K1, H2 explain |  | 049 |
| CT-251 | Notice codes `INSUFFICIENT_EVIDENCE` … | I1 | clients | additive | 045, 070 |
| CT-252 | `EffortProfile` | I2 | I4, J1, K1, K4 | versioned | 041, 045, 047 |
| CT-253 | `TaskSpec` + `ResearchPlan` | I2 | branches, K2, `extended` read … |  |  |
| CT-254 | `Finding` / evidence ledger | I2 | controller, assembler … |  | 046 |
| CT-255 | `TargetTable` | I2 | output builder |  | 046 |
| CT-256 | `CompiledOutputSchema` | I2 | assembler, I4 gateway, validator |  |  |
| CT-257 | Agent event vocabulary | I2 | I4 relay (CT-274 (CT-I4-5)) | `extended` … |  |
| CT-258 | Grounding assembly | I2 | CT-032 `output.grounding` |  | 046 |
| CT-259 | Agent eval record | I2 | K1 |  |  |
| CT-260 | Collection spec | I3 | Websets controller, I2, K1 |  | 046 |
| CT-261 | Candidate record | I3 | I4 kind ledger |  |  |
| CT-262 | Verdict record | I3 | items, K1, write-back |  | 044, 046 |
| CT-263 | Item (internal) → `webset_item` | I3 | serialisers, events | `compat` … | 044 |
| CT-264 | Enrichment cell | I3 | items, events, billing |  | 044, 046 |
| CT-265 | Item correction | I3 | `extended` events, K1, K2 | `extended` … |  |
| CT-266 | Recall estimate | I3 | wire `recall`, K1 |  | 046 |
| CT-267 | Seen-set entry and novelty memory | I3 | I3 monitor runs |  | 049, 069 |
| CT-268 | Release-stamp filter columns … | G5 | I3 via H2 |  | 009, 015, 051, 069 |
| CT-269 | Write-back batch (C3) | I3 | observation layer → F2 |  | 047 |
| CT-270 | LLM gateway call | I4 | H2, I1, I2, I3, monitors |  | 045 |
| CT-271 | Budget ledger API (+ envelope lease against … | I4 | controllers, gateway; J1 |  | 041, 043, 066, 069 |
| CT-272 | Tool-call envelope | I4 | H2 (CT-221 (CT-H2-1)), C6, F5 … |  | 003, 044, 069 |
| CT-273 | Step record | I4 | I1–I3, K1, K2 |  | 045, 049 |
| CT-274 | Job event relay and stream | I4 | SSE frontends, CT-050 … |  | 044 |
| CT-275 | Model-class routing policy artifact | I4 | gateway | K1-gated | 045, 066, 069, 070 |
| CT-276 | Schedule record | I4 | I3 |  | 069 |
| CT-277 | COGS attribution record | I4 | K4, J1, K2 |  | 041, 045 |
| CT-278 | `CodeFacets` | I5 | G4, H4, H5, H1, K1 |  | 039, 069 |
| CT-279 | `ExampleUnits` | I5 | H5, C2 index, K1 |  | 039, 069 |
| CT-280 | `PackageCatalogue@gen` | I5 | H1, H4, H5, I5, K1 | generation-sta … | 039, 069 |
| CT-281 | `CodeIntent` (facet of CT-B4-1) | H1 | H3, H4, H5, I1, I2 |  | 039, 069 |
| CT-282 | Policy `code@v` | I5 | H5 (CT-242 (CT-H5-05) … | versioned | 039 |
| CT-283 | `ReleaseEvent` → `RecrawlRequest` | I5 | C2 |  | 069 |
| CT-284 | S-QC09 suite | I5 | K1 |  | 039 |
| CT-285 | Code-context recipe + SDK helper; the deprecated `POST /context` façade (C1) | I5 | J2, clients |  | 041, 076 |
| CT-286 | `package_demand` | H1 | C2, D3, K1 |  | 069 |
| CT-287 | `AdmissionContext` (internal) | J1 | H2, I4, C6 |  | 041, 069 |
| CT-288 | `UsageStatementLine` (billing export) | J1 | external billing provider |  | 041 |
| CT-289 | `CreditEvent`, `EntitlementChange` (inbound … | J1 | J1 ledger and limiter config |  | 041, 069 |
| CT-290 | `TenantContext` (`corpus_grants`) | J2 | all services, job runtime, emit … |  | 040, 041, 069, 077 |
| CT-291 | OpenAPI source + generated bundles | J2 | gateway, SDKs, MCP, docs … |  | 041 |
| CT-292 | Data-handling policy + sink registry (content class `tenant_corpus`, a class distinct from `content`, accepted only by corpus stores, where it persists until deleted under REQ-X9-19, so REQ-J2-07's no-persist rule and REQ-J2-08's ZDR scan, which govern `content`, do not reach the uploading team's own corpus stores (`69_X9` D5, D8; O6-consistency-separation-11); leak-channel `corpus_rule`) | J2 | every sink, K3 |  | 041, 053, 077 |
| CT-293 | Key directory replica feed | J2 | regional gateways |  | 040, 041, 069 |
| CT-294 | Team standing + abuse actions | J2 | gateway, dashboard |  | 040, 041, 053, 069 |
| CT-295 | Usage read model | J1 | dashboard, admin usage API |  | 041, 069 |
| CT-296 | MCP adapter contract | J2 | MCP clients; the API (as an … |  | 041, 042, 069 |
| CT-297 | `AnalyzerDefinition` (versioned definition) | G1 | E2, H1/H2, F5, K1 | versioned | 013, 069 |
| CT-298 | `lexical` derived column | G1 | G5 builders, the lexical gate … | keyed by … | 069 |
| CT-299 | `LexicalView` segment + readiness | G5 | replicas, G5 P3/P4, E5 | versioned | 013, 069 |
| CT-300 | `LexicalQuery` (inside CT-222 (CT-H2-2)) | H2 | shards | versioned | 013 |
| CT-301 | `LexicalCandidates` | G1 | H2/H3 (CT-227 (CT-H3-01)) |  | 069 |
| CT-302 | `ScoreOrdinals` (C1 score completion) | G1 | H3 D3 |  | 013, 069 |
| CT-303 | `LexicalGate` | G1 | E2, G5, K2 | versioned | 009, 015 |
| CT-304 | `TermStatsLookup` | G5 | H1/H2 | per … | 013, 015, 069 |
| CT-305 | `EmbeddingSpace` descriptor | G2 | G3, G5, H1, H3, F5, K1, E3, E5 | a new space = … | 018, 019, 020, 069 |
| CT-306 | `DocEmbedding` / `PassageEmbedding` … | G2 | G3, F5, K1, E5 | per space | 016, 019, 069 |
| CT-307 | Encode profile on CT-016 | E3 | write pool, H1/H3, C6 path |  | 018, 019, 020 |
| CT-308 | `EquivalenceCertificate` | K1 | E3 admission, G5 publication … | per (space … | 019, 038, 065, 069 |
| CT-309 | `QueryEncoderConfig` | G2 | G5 manifest `models`, H1, H3 |  | 016, 018, 019 |
| CT-310 | `Codebook` | G3 | G5 manifest, shard runtime, H2 … | by generation | 069 |
| CT-311 | `VectorSegment` + `VectorViewReadiness` | G5 | replicas, G5 P3/P4, E5, K1 |  | 013, 015, 069 |
| CT-312 | `DenseSearch` shard RPC | G3 | H2/H3 |  | 013, 069 |
| CT-313 | `CoarseProbe` operator | G3 | H2 DAG |  | 069 |
| CT-314 | `AnnRecallReport` | K1 | G5 gate, K2 |  | 014, 016, 017, 069 |
| CT-315 | `GetVector(doc_key)` | G3 | H1/H3 (QC-12) |  | 049, 069 |
| CT-316 | `FilterSpec` | H1 | all generators, H5, H2 cache, K1 |  | 032, 033, 069 |
| CT-317 | `FilterOrdinalSet` | G4 | G3, G1, dedicated indexes |  | 013, 069 |
| CT-318 | `FilterView` + readiness + `DeadCounts` | G5 | replicas, G5 P3/P4, K1, E5 | `sort_key_poli … | 013, 015, 069 |
| CT-319 | `FilterStatistics` | G5 | H1, K1, K2 | per release | 013, 038, 069 |
| CT-320 | `HostCanonPolicy@v2` (bare host = host + all subdomains; `*.d` = proper subdomains only; `host/p` = `/p` or under `/p/`; a version bump, no rebuild; ADR-076 item 6) | G4 | H1, G5, C1 consistency check | versioned | 013, 069 |
| CT-321 | `AttributeIndex` | F5 | F5 |  | 030, 069 |
| CT-322 | `GeoIndex` | F5 | F5, view (c) renderer |  | 069 |
| CT-323 | `SeriesStore` | F5 | F5, Agent Monitors |  | 030, 069 |
| CT-324 | Dedicated-index capability fields | F5 | router |  | 069 |
| CT-325 | `SegmentRef` | G5 | segment store, replicas, E5, K1 |  | 069 |
| CT-326 | `ShardMap@gen` | G5 | builders, replicas, H2, D3 | by generation |  |
| CT-327 | Serving directory | G5 | H2, K2 |  | 010, 015, 016, 032, 034, 069 |
| CT-328 | Compaction plan | G5 | builders, replicas, K2 |  | 015 |
| CT-329 | `CollectionStats@gen` | G5 | shards, H1, H2, K1; per 35_G1 … | by generation | 013, 032, 069 |
| CT-330 | Tier-routing summary | G5 | H1, H2 |  | 015, 032 |
| CT-331 | Pin replay service | G5 | H2 |  | 015, 017, 069 |
| CT-332 | `HostPolicy` (versioned record) | C3 | C2, C4, C5, C6, K2 | monotone … | 003, 004, 006 |
| CT-333 | `RobotsVerdict` `Verdict(identity, mode, url)` | C3 | C4 controller, C6 admission … |  | 002, 003 |
| CT-334 | Group budget lease | C3 | egress gateways |  | 003, 004, 005, 069 |
| CT-335 | Host readiness | C3 | C1 workbench, C4 controller |  |  |
| CT-336 | Policy artefacts | C3 | all cells | versioned | 003, 069 |
| CT-337 | `UsagePreference` (on CT-074 metadata) | C3 | D3, K3, H5/I1, B3 | versioned | 003, 050, 070, 073 |
| CT-338 | Identity policy (semantic half of CT-094) | C3 | C4, public pages, K3 |  | 003 |
| CT-339 | Robots sitemap hints (via CT-077) | C3 | C1 |  |  |
| CT-340 | `EvalSuite@v` + slice registry (extends … | K1 | runner, owners, K2 |  | 024, 065 |
| CT-341 | `QuerySet@v` with provenance and partitions | K1 | suites, F6 |  | 064 |
| CT-342 | `EvalFrame` | K1 | runner, G5 pin pool, E1 … |  | 017, 065, 069 |
| CT-343 | `Judgment` | K1 | estimators, samplers |  | 061, 069 |
| CT-344 | `EvaluationRequest` | K1 | K1 runner |  | 017, 018, 065, 069 |
| CT-345 | Gate record fields (adopts CT-214) | K1 | every activation CAS, K2, E5 |  | 017, 018, 024, 065, 069 |
| CT-346 | Judge registry entry | K1 | judging service, I4 gateway |  | 061 |
| CT-347 | Calibration report | K1 | runner, owners |  | 061, 063 |
| CT-348 | Online quality aggregates | K1 | K1, K2, H1, D3/C2 |  | 064, 069 |
| CT-349 | Comparison run record | K1 | RK-004 tracking, K4 |  | 062 |
| CT-350 | Measurement report | K1 | OQ owners, B2 worksheet |  | 054 |
| CT-351 | Telemetry envelope and metric schema | K2 | K2 sinks, K1, K4 |  | 059, 069 |
| CT-352 | SLO registry | K2 | alerting, dashboards, J1 … |  | 056, 059, 065, 073 |
| CT-353 | Alert contract | K2 | on-call |  | 059, 065, 073 |
| CT-354 | Data-quality check registry and verdicts | K2 | E2, G5, F5/F6 activation |  | 065, 069 |
| CT-355 | URL dossier query | K2 | support, owners, K3 |  |  |
| CT-356 | Release membership change log | G5 | K2, K1, D3 |  | 015, 049 |
| CT-357 | Authoritative-state register | K2 | K2, K3, E5, X3 |  | 069 |
| CT-358 | Coordination service API | K2 | C1/C4, E1, E2, E4, F5, G5, I4 … |  | 069 |
| CT-359 | Region state record | K2 | J1, H2, lanes, F5, G5 |  | 056 |
| CT-360 | Drill catalogue and results | K2 | owners, X4 |  | 059, 073 |
| CT-361 | `RemovalRequest` | K3 | removal service |  | 048, 049, 069 |
| CT-362 | `RemovalDecision` | K3 | CT-071 writer, E5, requester … |  | 048, 052, 069 |
| CT-363 | Basis policy table | K3 | B3 enforcement points, E5, C1 … |  | 049, 050, 052, 053 |
| CT-364 | `LegalHold` | K3 | E5 (CT-162 `hold_until`), E1 … |  | 053 |
| CT-365 | Egress register | K3 | network policy, deploy lint, K2 |  | 048 |
| CT-366 | Untrusted-input isolation register | K3 | C4, C5, D1, D2, F2, H5, I1–I5 … |  | 049 |
| CT-367 | Secret-custody register | K3 | all key holders, K2 |  | 040, 048, 053 |
| CT-368 | Artefact-attestation policy | K3 | deploy admission, E3 registry … |  | 050 |
| CT-369 | Content-policy categories | K3 | J1 S6, D3 (CT-127), J2 (CT-294) |  | 048 |
| CT-370 | Dataset-terms registry | K3 | C1/E1 (CT-074 … |  | 053 |
| CT-371 | Requester notice | K3 | requester |  | 053, 069 |
| CT-372 | Price book | K4 | I4, I2, I3, E2, E3, E5, C2, C5 … | versioned | 016, 017, 040, 047, 054, 055, 069, 073, 075 |
| CT-373 | Unit-cost table | K4 | D3, C2, C5, H1/H2, I1/I2/I3, K1 |  | 054, 055, 075 |
| CT-374 | COGS roll-up | K4 | K2, finance |  | 055, 069 |
| CT-375 | Cost ceilings | K4 | I1, H2, I2, I3, C6 |  | 043, 047, 055, 058, 069, 073 |
| CT-376 | I4 citation index (table) | I4 | E5 removal closure (CT-160) … |  | 049, 051, 053 |
| CT-377 | `CorrectionRequest` (intake record) | K3 | F4 / F3 review, C2 |  | 051, 069 |
| CT-378 | `EntityPageRender` + `RenderProgress` (record … | G5 | E1/E2, G5, H5, K3, I1 |  | 026, 049, 069, 073 |
| CT-379 | J1 spend- and envelope-lease API (`grant` / … | J1 | job runtimes holding spend … |  | 041, 043, 069 |
| CT-380 | Stack register (manifest): `StackRow` | X3 | X4, K2, K3, O-rows | versioned |  |
| CT-381 | `StageRegistry` | X4 | decompose-spec lints, build … |  |  |
| CT-382 | `CorpusManifest@v` | X4 | E1 importer, K1 frames, CI | versioned |  |
| CT-383 | `FixtureCatalogue@v` | X4 | every plane's tests, walk … | versioned |  |
| CT-384 | `SimScenario` / `SimRun` | X4 | DST harness, gates |  |  |
| CT-385 | `InvariantHarnessInventory` | X4 | REQ-X2-80 lint, gates |  |  |
| CT-386 | `ReplayDiffReport` | X4 | merge gate |  |  |
| CT-387 | `LlmCassette` | X4 | I1, I2, I3, H4, K1 tests |  |  |
| CT-388 | `EnvProfile` | X4 | dev, CI, ref hosts |  |  |
| CT-389 | `HookRegister` | X4 | Part XV, S8/S9 skeletons |  |  |
| CT-390 | Team-affinity routing map | J1 | H2, K2, J2 dashboard | lifecycle | 074 |
| CT-391 | `CrawlStateStore` adapter (X3 D8), TiKV and Bigtable backends | X3 | crawl plane (crawl-state KV users) |  | 075 |
| CT-392 | Tenant corpus and document API (`/corpora`, documents, batch, fetch) (CT-X9-1) | J2 | clients, SDKs, MCP, admin dashboard | lifecycle (C3, `extended`) | 077 |
| CT-393 | `TenantCorpusManifest` and the corpus registry (CT-X9-2) | G5 | corpus serving pool, H2 binding, K1, K2, E5 | versioned | 077 |
| CT-394 | Corpus tombstone log and heartbeat (CT-X9-3) | J2 | pool replicas, H2 result cache, job-output readers, KE tenant partitions, E5 purge, restore | versioned | 077 |
| CT-395 | `/chat/completions` façade (CT-X9-4) | I1 | OpenAI-SDK clients | lifecycle (C3) | 077 |
| CT-396 | `/responses` façade: create, get, cancel (CT-X9-5) | I4 | OpenAI-SDK clients | lifecycle (C3) | 077 |
| CT-397 | `TemplateShapeIndex` (store) (CT-X10-1) | C5 | C5 render decision, C6 live escalation, C2 render-share planning |  | 078 |
| CT-398 | `CapabilityHeuristic@v` (config) (CT-X10-2) | C1 | C1 admission gate, REQ-K3-33 admission | `@v`; loosening needs K3 review | 078 |

