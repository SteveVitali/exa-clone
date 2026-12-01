# Y2 — Contracts & requirements stream synthesis (L2), carrying HLD v1 into G1

**Stream:** B (product contracts, requirements & capacity)
**Ledger row:** Y2 (synthesises B1–B4; reads Y1, 01_A7 and 03_A3 for the ground truth)
**Written:** 2026-11-29 (`date -u` at writing: 2026-11-29T21:59:47Z; inputs read from 2026-11-29T21:50:03Z)
**Author:** claude-opus-5-5 (row worker, common brief v2, effort xhigh)
**Mode:** living until gate G1 closes, then frozen (`docs/synthesis/README.md`). At G1 the operator reviews §4 (HLD v1) and rules on §10.
**Confidence overall:** high for the wire contract (B1, mechanically re-derived from Exa's OpenAPI) and for the consistency semantics (B3, composed from E4 mechanisms); medium for every number (B2: E5 arithmetic over E4 constants and E5 workload assumptions) and for the routing table (B4: PROPOSED counts). Exa's consistency internals and traffic mix stay **unknown** (§3).

> **No new facts.** This file restates notes and registers only. Every statement cites a note finding or decision (`11_B1 D10`, `14_B3 D6`), a worksheet id (`` `index_ram_all` ``, from `13_B2` and `docs/design/capacity/`), a register id (`CL-`, `CT-`, `INV-`, `OQ-`, `RK-`, `IP-`), a ledger §Q ruling, or, where the register is not yet folded, a note's `## Register deltas` entry. **All B-stream ids (`CT-B1-*`, `CT-B2-1`, `CT-B3-*`, `CT-B4-*`, `SC-B1-*`, `OQ-B*`, `RK-B*`, `DI-B*`, `CF-B*`, `INV-B*-*`) are provisional ids from unfolded register deltas (written "Δ" where the distinction matters); the coordinator assigns final ids at fold.** INV-11…INV-18 are B3's proposed numbering (`14_B3` §4). Mechanism labels follow meta-plan §5.1: DOCUMENTED (E2), DISCLOSED (E1), INFERRED, PROPOSED (ours), UNKNOWN. Facts about Exa are as of 2026-11-29 (Q-20).

**Where the brief's eight required items live:**

| Brief item | Section |
|---|---|
| 1. HLD v1: system-shape diagram, owners, the three request paths + the entity path with CT-ids | §4 |
| 2. Product contracts summary (contract, fidelity, tier per surface) | §5 |
| 3. Capacity summary per plane (units, populations) | §6 |
| 4. Consistency & freshness model on one page | §7 |
| 5. Query-class → routing summary | §8 |
| 6. Deltas vs HLD v0.1, tensions with agreed HDs | §9 |
| 7. G1 decision list with recommendations | §10 |
| 8. Summary and misreadings | §12 |

---

## 1. Scope & inputs

**Rows covered:** B1 (product contracts, fidelity map, scope tiers), B2 (workload and capacity model), B3 (consistency, versioning, freshness and removal), B4 (agent query taxonomy).

**Notes read:**

| Note | Path | Content used | Folded into registers? |
|---|---|---|---|
| 11_B1 | `docs/design/11_B1_product-contracts.md` | F1–F14; D1–D16; §4 (15 surface contracts); §5 fidelity matrix; §6 scope tiers SC-B1-01…38, NG1–NG5; REQ-B1-01…64 | **no**: Δ CT-B1-01…35, INV-B1-a, CF-B1-01…06, OQ-B1-01…10, RK-B1-01…05, DI-B1-01…06 |
| 12_B4 | `docs/design/12_B4_query-taxonomy.md` | F1–F14; D1–D10; taxonomy, routing, index-justification, KE-boundary and eval-slice tables; REQ-B4-01…20 | **no**: Δ CT-B4-1…3, INV-B4-a…c, CF-B4-1…3, OQ-B4-1…5, RK-B4-1…4, DI-B4-1…5 |
| 13_B2 | `docs/design/13_B2_capacity-model.md` + `docs/design/capacity/` (255 assumptions, 238 derived quantities per scenario) | F1–F10; populations §3; derivations §4; D1–D10; scenarios §6; sensitivity §7; cross-checks §8; key numbers §9; REQ-B2-01…17 | **no**: Δ CT-B2-1, INV-B2-a…c, OQ-B2-1…7, RK-B2-1…8, DI-B2-1…11 |
| 14_B3 | `docs/design/14_B3_consistency-model.md` | F1–F11; D1–D14; read-mode × surface matrix §3; INV-1…18 §4; FS-01…28 §5; REQ-B3-01…36 | **no**: Δ CT-B3-01…12, CF-B3-01…03, OQ-B3-01…08, RK-B3-01…06, DI-B3-01…12 |
| Y1 | `docs/synthesis/Y1_ground-truth.md` | the ground truth: Exa's contracts, shape, numbers, unknowns | — |
| 01_A7, 03_A3 | `docs/research/` | Verdicts; cited through Y1 and the B notes | yes |

**Register ids read:** CT-001…020; INV-1…10; OQ-001…027; RK-001…010; CF-001…022; DI-001…024; CL-001…062 (through Y1 and the B notes). The scope register (`registers/scope.md`) is empty: B1 §6 is its first content, pending fold. The invariants register still shows INV-1…10 as `proposed` with "(B3)" placeholders; B3 §4 fills them.
**Planning inputs:** meta-plan §3 (§3.1, §3.1.1, §3.2, §3.2.1, §3.3–§3.7), §5.1, §5.4, §6.2, §8; ledger rows B1–B4 and Y2; §Q Q-4, Q-5/Q-21, Q-13, Q-20, Q-22, Q-23, Q-25, Q-30…Q-33.

**Operator rulings this synthesis depends on** (all ruled 2026-11-29, ⚑): Q-30 (off-the-shelf models self-hosted on a shared GPU plane; LLMs through a gateway), which is load-bearing for B2's GPU lines (`13_B2` header); Q-31 (accepted quality gap); Q-32 (Snapshot at full depth, C2); Q-33 (tenant-private corpora at C3, contracts tenant-aware now); Q-22 (target state: the KE produces the entity verticals); Q-23 (Exa-scale design point).

**Cross-reading caveat.** B2 and B3 ran concurrently: B2 read B1 and B4 but not B3 (`13_B2` header), and B3 read B1 but not B2 or B4 (`14_B3` header). Their interface points are reconciled in §9.3, not silently harmonised.

---

## 2. State of the art (domain knowledge, independent of Exa)

### 2.1 Contracts for an API whose customers are programs

- **Table stakes across agent-search vendors** (E5 classification over vendor docs): latency tiers, highlights, max-age freshness with live fetch, async research jobs and cited answers appear at Tavily, Parallel, Perplexity, Firecrawl, Brave and Linkup (CL-034; 03_A3 F38).
- **Closed response schemas make additive fields breaking** for strict validators (`11_B1` F13). The standard fix is versioned profiles or opt-in extensions (`11_B1` D3).
- **Idempotency and continuation conventions** (E4): page tokens are opaque, bound to their parameters and non-authorising; idempotency keys are retained about 24 h and compared against the original parameters (`14_B3` F7).
- **Webhooks** are at-least-once by construction; deduplication needs a stable event id and signatures computed per attempt (`11_B1` F8, D12).

### 2.2 Capacity modelling

- **Little's law** (L = λW) sizes concurrency for anything that holds a resource, such as browser contexts in a render fleet (`13_B2` F9, §4.3).
- **Vector memory formulas** (E4): binary quantisation cuts memory 32× and keeps up to ~96% retrieval quality with rescoring (CL-B2-6, Δ); HNSW costs (d×4 + M×2×4) B/vector and RaBitQ (d/8 + 8) B/vector (CL-B2-7, Δ; `13_B2` F6).
- **Scatter-gather tail:** the probability that all n shards answer within their own p99 is 0.99ⁿ, so per-shard deadlines and hedging are load-bearing at n ≈ 50 (`13_B2` §4.9, the A6-106 template).
- **Page and token sizes** (E4): Common Crawl's November 2026 crawl averages ≈ 43.9 KB gzip per capture (CL-B2-1, Δ); FineWeb's sample averages ≈ 672 GPT-2 tokens per row (CL-B2-3, Δ). Each sizes a different store (history, content, GPU).
- **Discipline:** distinct populations (pages, URLs, crawls, versions, claims; requests vs executions) are never ratioed (REQ-A7-05; `13_B2` §3).

### 2.3 Consistency, publication and removal

- **Snapshot isolation** reads at one start timestamp and admits write skew. A mixed-version read produces **read skew** (`14_B3` F1).
- **Table formats publish by an atomic, conditional swap of one metadata pointer.** Logical deletes leave readable bytes until snapshots expire, so format time travel ignores later removals (`14_B3` F2).
- **Brokers deliver at least once.** Exactly-once is a property of *effects* (idempotent consumers, transactional offsets, two-phase sinks) and needs cooperating sinks (`14_B3` F3).
- **Percolator** is the canonical incremental web-indexing design: snapshot isolation, observers, a timestamp oracle at ≈ 2×10⁶ timestamps/s from one machine (`14_B3` F4, N6).
- **Tombstones expire** (Kafka's default `delete.retention.ms` is 24 h), and a consumer lagging past that misses deletes (`14_B3` F5, N10).
- **Search engines** expose visibility as "refresh" or "immediate", and consistent deep pagination as a point-in-time that keeps old segments alive (`14_B3` F6).
- **Event time is not processing time**, and a watermark is not proof of completeness (`14_B3` F8). Bitemporal history separates valid time from transaction time; session guarantees (read-your-writes, monotonic reads) are separate promises (`14_B3` F9).
- **Removal anchors:** robots.txt caches for ≤ 24 h (RFC 9309); GDPR Art. 12(3) asks for action "without undue delay" and a response within one month (`14_B3` F10).
- **Fencing tokens:** the storage side must reject a write carrying a superseded token (`14_B3` F11).

### 2.4 Query classes and routing

- **Classic intent shares** (human web logs): informational 80.6%, navigational 10.2%, transactional 9.2%; about 25% of queries are vague or multi-intent; "list" goals are 2.1–2.9% (`12_B4` F1; CL-B4-1, CL-B4-2, Δ).
- **Agent traffic differs** (two non-Exa studies): queries of 7.6–12.7 terms by intent, 89% of inter-step gaps under 1 min, 54% term reuse from retrieved context, small fixed K ∈ {1, 5, 10}, few typos (`12_B4` F2; CL-B4-3, CL-B4-4, Δ).
- **Dense retrieval is weak on rare entities and salient literals**, BM25 is a robust zero-shot baseline, and single vectors provably cannot represent every top-k set (LIMIT) (`12_B4` F4; CL-B4-5, CL-B4-6, Δ).
- **Fusion functions behave differently** and are best calibrated per domain (`12_B4` F5). **Filtered ANN degrades with selectivity** (`12_B4` F13).
- **Enumeration is scored on completeness, and every current system does badly:** best ATLAS row F1 0.66 at $8.92/task, WideSearch best 5% success, QAMPARI best F1 32.8 (`12_B4` F7; CL-B4-7, Δ).
- **Recency is its own ranking regime**, and "newer publications" differs from "a fresh copy of a changing page" (`12_B4` F8). About 13% of queries carry geographic intent (`12_B4` F9).

**Classic failure modes this stream designs against:** a torn read across indexes (FS-01), resurrection of removed content after replay or restore (FS-06, FS-15), duplicate effects under retry (FS-18), tail amplification under fan-out (`13_B2` D7), misclassification that drops a needed generator (`12_B4` D3), and ratioing different populations (Y1 §7.2).

---

## 3. Exa's position (evidence-labelled, dated)

- **Contracts (DOCUMENTED, E2).** Exa's OpenAPI 3.1 document is the clone target (`11_B1` D1; Y1 §2.1). B1's fresh pass over it found four error envelopes, eight job-status vocabularies, cursor pagination on every list except Search, `externalId` as the only create guard, closed response schemas, legacy `fast`/`instant` that accept every parameter, and no statement of determinism (`11_B1` F1, F3–F5, F7, F12, F13).
- **System shape (DISCLOSED, E1).** Shared crawl; a streaming-default table platform with backfills on the same tables; value-tiered, mutually exclusive hot indexes; a content cache on object storage; a crawl history; a typed request DAG; joint rerank of ~50 finalists read from the content store; an EU read replica (Y1 §2.2; CL-005…014, CL-036…041, CL-045). The Knowledge Engine is visible in E3 role text only (CL-001, CL-003, CL-046).
- **Numbers (E1, as cross-checks only).** ~100B served pages, 2T tracked URLs, ~700B crawl-history rows, a 10B pages/day pipeline target, ≈ 770 req/s average (Y1 §6). B2's design point lands within 1.3× of the pipeline target and at 5.2× today's request average (`13_B2` §8).
- **Consistency internals: UNKNOWN.** Exa discloses at-least-once delivery described as "close to 100% exactly once" and a shared committer (01_A7 F15), but nothing about snapshot isolation, a delta index or a release protocol (`14_B3` header; 01_A7 F19; OQ-004). Exa documents only "noindex, removed after the next re-fetch", with no stated clock (`14_B3` F10).
- **Query classes.** Exa's own evaluations split people lookup from discovery, company attribute from composite queries, static from dynamic facts, and code and enumeration separately, so its eval taxonomy is effectively a class taxonomy (CL-B4-10, Δ; `12_B4` lens). Exa calls `category` "legacy" in best-practice docs but routes it to dedicated, semantic-only indices (CF-009, CF-B4-2, Δ). **Exa's class mix is unknown** (OQ-B4-1, Δ).

---

## 4. Our position: HLD v1

### 4.1 The system shape (compact version)

Each box names its owning ledger rows. Arrows carry contract ids; B-stream ids are provisional (Δ). Read top-down for the read path, bottom-up for the write path. The cross-cutting planes at the bottom span every box. PROPOSED values (Δ ≈ 60 s, MVCC ≈ 1 h, bases 7 days, ≤ 10% extraction) are design inputs plane rows may tune without reopening the shape (`14_B3` §2 preamble; `13_B2` §1).

```
  CLIENTS: agents · SDKs (CT-B1-25) · MCP adapter (CT-B1-24) · webhook receivers
   ▼ CT-B1-01 /search · CT-B1-03 /contents · CT-B1-05 /answer · CT-B1-06 /agent/runs · CT-B1-07 /websets ·
     CT-B1-10/-11 monitors · CT-B1-28 batch (C2) · CT-B1-35 agent monitors (C2) · CT-B1-29 removed paths → 410
   ▲ CT-B3-01 read-set token (x-<P>-release) · CT-B1-15 errors · CT-B1-22 + CT-B4-3 notices · CT-B1-20 lists
┌─ GATEWAY & PLATFORM SHELL [J1 J2] (thin, Q-4) ───────────────────────────────────────────────────────────────────────┐
│ keys CT-B1-26 · admission CT-B1-18: per-class QPS, queue before reject, job concurrency, shed batch→deep→auto→lite   │
│ request id CT-B1-16 · Idempotency-Key CT-B1-19 · response profile CT-B1-32 · compliance + region profile CT-B1-27    │
│ ─▶ metering events CT-B1-17 → billing boundary          ─▶ demand aggregates CT-018 (no raw queries) → C2 · D3 · K1  │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
         ▼ interactive: deadline-bound (sync, SSE)                              ▼ durable: job-bound (async)
┌─ SERVING: one search surface [H1–H5] ────────────────────┐          ┌─ AGENTIC: owns no index [I1–I5] ───────────────┐
│ H1 classify (4-stage cascade) + route: CT-B4-1, CT-B4-2  │          │ I1 Answer (one shared synthesis engine)        │
│ H2 request DAG: bind ONE read set {R, K_R, C, E} at      │          │ I2 Agent runs · deep-lite / deep loops         │
│    admission · deadlines · hedging · PARTIAL_RESULTS     │  ◀─tool─ │ I3 Websets (façade over I4) · Monitors         │
│ H3 lexical ∪ dense ∪ entity ∪ geo ∪ live ∪ version       │  CT-B1-01│ I5 code: a query class + corpus, no endpoint   │
│    (classes add, never subtract) → fusion                │  CT-B1-03│ I4 durable runtime: ONE job model CT-B1-21,    │
│ H4 rerank cascade: light 50 → heavy 15 → k               │  per call│    budgets reserved, events + replay, webhooks │
│ H5 hydrate the INDEXED observation · highlights ·        │  read set│    CT-B1-34, Monitor window cursor CT-B3-12    │
│    entity joins at K_R · exact-repeat result cache       │          │ I4 LLM gateway → external/self-hosted (Q-30)   │
│ Contents: head (RM-C) or live fetch via C6 (RM-L)        │          │ HD-8 write-back (C3) → observation layer       │
└──────────────────────────────────────────────────────────┘          └────────────────────────────────────────────────┘
    ▼ CT-B3-02 manifest of R       ▼ obs_id reads · CT-017      ▼ CT-B3-03 at K_R / t_safe     ▼ CT-B3-06 FC-3 (view b)
    ▼ CT-B3-07 deny set (all four) ▼ Snapshot (C2)              ▼ CT-B3-08 cursor ◀── I3, I4
┌─ WEB-INDEX SERVING [G5 H2] ┐ ┌─ CONTENT STORE [E1 G5] ───┐ ┌─ KE QUERY ENGINE [F5] ──────┐ ┌─ LIVE STORES [F5] ──────┐
│ value tiers T0 · T1 · T2   │ │ object store + NVMe cache │ │ graph · entity vec · FTS    │ │ view (b) live state, C2 │
│ mutually exclusive, HD-12  │ │ content heads (rule W1)   │ │ time-series · geo           │ │ per-key seq order       │
│ lexical · vector · filter  │ │ version index CT-017      │ │ reads at t_safe(B_exact)    │ │ applied version + mark  │
│ + view (d) components      │ │ (Snapshot, C2)            │ │ MVCC ≈ 1 h · bases 7 days   │ │ template render, no LLM │
│ + entity pages (view a)    │ │ rerank reads 50 finalists │ │ candidates validated at t   │ │                         │
└────────────────────────────┘ └───────────────────────────┘ └─────────────────────────────┘ └─────────────────────────┘
    ▲ CT-B3-02 publish P1–P7 · CT-B3-11 activation        ▲ CT-B3-05 FC-2 entity pages (a) · CT-B3-06 FC-4 (c, d)
┌─ SHARED MODEL-SERVING PLANE, GPU [owner unassigned: G1 item] · model gateway CT-016 · off-the-shelf only (HD-9) ─────┐
│ read pool, per region: query encode · light + heavy rerank · highlights           ◀── H1 · H4 · H5 (interactive)     │
│ write pool, home region: doc embedding · claim extraction (≤ 10% of docs) · classifiers · backfills ◀── D · E · F    │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
┌─ WEB-INDEX BUILD & PUBLICATION [D3 G1–G5] ──────────────┐  ┌─ KNOWLEDGE ENGINE CONSTRUCTION [F1–F4, F5 commit] ──────┐
│ D3 corpus selection · dedup · value-tier assignment     │  │ F2 claim extraction (selective) + vendor ingest         │
│ G1 lexical · G2 embeddings · G3 vectors · G4 filters    │  │ F3 entity resolution (reversible) · F4 truth            │
│ G5 release every Δ ≈ 60 s: one manifest over every      │  │ F1 claim → entity → revision (bitemporal)               │
│    tier, view, component; per-document agreement;       │  │ F5 commit oracle · per-backend watermarks ·             │
│    ke_cut K_n; fenced, forward-only registry            │  │    t_safe · snapshot promotion CT-B3-03                 │
│ entity-page renderer ◀── FC-2 from the KE               │  │ F6 knowledge-quality evaluation                         │
└─────────────────────────────────────────────────────────┘  └─────────────────────────────────────────────────────────┘
    ▲ document-table cut V_n · derived columns         ▲ CT-B3-04 FC-1 docs → KE (every processed doc, pre-selection)
┌─ ONE TABLE / DATAFLOW SUBSTRATE [E1 E2 E4 E5; D1 D2] · HD-2: versioned tables are truth, queues carry pointers ──────┐
│ document table · typed derived columns: parse → extract → classify → passages → embed → features (artifact keys)     │
│ one engine for streaming appends and column backfills · outbox + change feeds CT-B3-09 · migrations, purges (E5)     │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
    ▲ CT-B3-10 ObservationCommitted (pointers + keys)   ▲ vendor deliveries, live-feed events → KE directly (REQ-A7-01)
┌─ OBSERVATION LAYER [E1] · immutable (INV-1) · one clock per source ──────────────────────────────────────────────────┐
│ crawl history (1.41×10¹² rows; 180-day payloads, cold after 30 d) · vendor delivery manifests · live-feed event logs │
│ P-OBS: payload put-if-absent → metadata + outbox in one commit → ack · version index CT-017 (url_key, t_fetch)       │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
    ▲ crawler observations                    ▲ C6 live-fetch write-back (shared head only if public and not noindex)
┌─ ACQUISITION, shared [C1–C6] ────────────────────────────────────────────────────────────────────────────────────────┐
│ C1 frontier (2×10¹² tracked URLs) · C2 refresh portfolio by value tier + discovery budget ◀── CT-018 demand          │
│ C3 politeness, robots ≤ 24 h · C4 fetch fleet (~1.1×10⁵ attempts/s) · C5 render fleet (12% of fetches)               │
│ C6 user-fetch identity (HD-11): live fetch for Contents/Search, shared per-host accounting, region egress            │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
    ▲ web · sitemaps/feeds    ▲ vendor datasets, APIs    ▲ live feeds (flight-like)    partner DBs → Agent tools only
  SOURCES                                                                                 (Connect CT-B1-30, C2; HD-1)

┌─ CROSS-CUTTING PLANES (span every box above) ────────────────────────────────────────────────────────────────────────┐
│ K3 removal service: suppression record + deny epoch CT-B3-07 ──▶ every enforcement point: serving (before top-k and  │
│    at hydration), result cache, content heads, Snapshot, KE, live-fetch gateway, webhooks, job outputs · fail closed │
│ K1 evaluation plane (+ F6): per-slice release gates for models, indexes, routing; inputs CT-018, Snapshot, pins      │
│ K2 observability: 10 freshness lanes + L0, deny-epoch lag, activation lag, traces · K4 cost · K3 security            │
│ control: release registry (G5) · model registry (CT-016) · budget ledger (I4) · capacity worksheet CT-B2-1           │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

**Sources for the diagram:** shape (meta-plan §3.2, §3.2.1; HD-1, HD-2, HD-12); boxes and owners (ledger rows C1–K4); serving internals (`12_B4` D2, D3; `13_B2` D5, D7; `14_B3` D4, D7); stores (`13_B2` D3, D4, D6, D10; `14_B3` D2 W1, D8, D9 FC-3); publication (`14_B3` D6, D8); feeds (`14_B3` D9); substrate (`14_B3` D12; 01_A7 F15); observation commit (`14_B3` D7); acquisition (`13_B2` D2, §4.2–§4.3; `14_B3` D11 robots); agentic (`11_B1` §4.4–§4.7, D12); removal and planes (`14_B3` D11; `12_B4` REQ-B4-12; `14_B3` D3).

### 4.2 Component register (box → owner → what it produces)

| Box | Stack | Owner rows | Produces (contracts) | First tier (B1 §6) |
|---|---|---|---|---|
| Gateway & platform shell | shell (thin, Q-4) | J1, J2 | CT-B1-15…20, 26, 27, 32; metering CT-B1-17; demand CT-018 | C0 (keys, admission); C1 ZDR/MCP/SDK; C2 residency |
| Router / classifier | serving | H1 | CT-B4-1 classification, CT-B4-2 routing policy | C0 |
| Request DAG runtime + result cache | serving | H2 | read-set binding (CT-B3-01), deadlines, hedging, PARTIAL_RESULTS | C0 |
| Candidate generation + fusion | serving | H3 | fused candidate list (entity-id dedup) | C0 |
| Rerank cascade | serving | H4 | light 50 → heavy 15 → k | C0 |
| Hydration, highlights, entity joins | serving | H5 | results with content from the indexed observation; `entities[]` (CT-B1-13) | C0 |
| Web-index serving replicas | web-index | G5 (with H2) | shard query service per value tier and view | C0 |
| Content store + version index | shared storage | E1 (with G5) | heads (CT-B3-10), `obs_id` reads, version index CT-017 | C0 (heads); C2 (version index) |
| KE query engine | KE | F5 | `t_safe` reads (CT-B3-03), KE cursor CT-B3-08, change feed CT-B3-09 | C0 (entity pages, joins); C2 (Agent Monitors) |
| Live stores | KE (Q-22) | F5 | FC-3 render contract (CT-B3-06) | C2 |
| Shared model-serving plane | shared | **unassigned** (G1 item C5) | model gateway CT-016; write and read GPU pools | C0 |
| Web-index build & publication | web-index | D3, G1–G5 | release manifest + registry CT-B3-02; activation reports CT-B3-11 | C0 |
| KE construction | KE | F1–F4, F5 (commit), F6 | FC-2 CT-B3-05; FC-4 (CT-B3-06); commit/watermark/promotion CT-B3-03 | C0 (entity pages); C1–C2 depth |
| Table / dataflow substrate | shared | E1, E2, E4, E5 (+ D1, D2 derivations) | derived columns, outbox, change feeds CT-B3-09, FC-1 CT-B3-04 transport | C0 |
| Observation layer | shared | E1 | ObservationCommitted CT-B3-10; crawl history; version index CT-017 | C0 |
| Acquisition | shared | C1–C6 | observations; live fetch for Contents (C6) | C0 |
| Agentic products | agentic | I1, I2, I3, I5 | CT-B1-05…11, CT-B1-35 | C0 (Answer, Agent, Websets core); C1 (Monitors) |
| Durable job runtime + LLM gateway | agentic | I4 | canonical job model CT-B1-21; webhooks CT-B1-34; Monitor window CT-B3-12 | C0 |
| Removal service | cross-cutting | K3 (E5 purges) | suppression record + deny epoch CT-B3-07 | C0 (the contract; see G1 item C6) |
| Evaluation plane | cross-cutting | K1 (+ F6) | per-slice release gates (REQ-B4-12) | C0 gates; C2 pins/Snapshot replays |
| Observability & reliability | cross-cutting | K2 | lane metrics (REQ-B3-04), epoch-lag and activation alarms | C0 |
| Cost model | cross-cutting | K4 | priced worksheet (REQ-B2-15) | — |

### 4.3 The paths, hop by hop, with the contract on each arrow

**(1) Read path: Search `auto`, interactive, latency-bound.** p50 target 1.0 s, p99 2.5 s, server-side (`11_B1` §4.1; `13_B2` §11 SLO table).

| Hop | From → to | Contract | What crosses, and the guarantee |
|---|---|---|---|
| R1 | client → gateway | CT-B1-01; CT-B1-16, CT-B1-18, CT-B1-27, CT-B1-32 | request id at ingress (REQ-B1-07); per-class admission, queue before reject (REQ-B1-10); region and compliance profile (INV-10) |
| R2 | gateway → H1 | CT-B4-1 | `QueryClassification`: class distribution, facets, per-field provenance. Explicit parameters override inference (REQ-B4-02); no extra model call in lite/auto (REQ-B4-05) |
| R3 | H1 → H2 | CT-B4-2; CT-B3-01 | routing policy → plan template; H2 **binds one read set** `{region, R, K_R, C, E, M}` at admission (`14_B3` D4; INV-11) |
| R4 | H2 → web-index replicas | CT-B3-02 | scatter to ≈ 47 shard RPCs, per-shard sub-deadlines, hedge after p95, late shards fused out with PARTIAL_RESULTS (`13_B2` D7; REQ-B2-10) |
| R5 | H2 → KE query engine (class-dependent) | CT-B3-03 | at `K_R`, the KE cut in R's manifest (`14_B3` D4); only when the class needs typed predicates, relations, completeness or provenance (`12_B4` D8) |
| R6 | deny set → candidate filter | CT-B3-07 | suppression enforced **before the top-k cut** and again at hydration (`14_B3` D11) |
| R7 | H3 → H4 | CT-016; content store by `obs_id` | fusion, then light cross-encoder over 50 → heavy reranker over 15 (`13_B2` D5); the reranker reads the content store, never postings (`12_B4` R-3) |
| R8 | H4 → H5 | CT-016; CT-B3-02 (doc→obs and entity-link views) | hydrate **the observation the release indexed** (`14_B3` D7; REQ-B3-14); query-dependent highlights per request (REQ-B1-41); entity joins at `K_R` (REQ-B3-08) |
| R9 | serving → client | CT-B1-01 response; CT-B3-01; CT-B1-22; CT-B1-17; CT-018 | `x-<P>-release` carries the read-set token (REQ-B3-05); warnings and notices (INV-8); metering event; ZDR-safe demand aggregate |

**(2) Write path: background, throughput-bound.** L1i p50 ≤ 5 min, p99 ≤ 30 min (`14_B3` D3); B2 allocates 200 s of a 300 s p50 (`` `bud_l1_*` ``).

| Hop | From → to | Contract | What crosses, and the guarantee |
|---|---|---|---|
| W1 | demand → frontier and scheduler (C1, C2) | CT-018 | aggregate demand drives crawl priority and admission (meta-plan §3.2.1); refresh portfolio T0 daily, T1 weekly, T2 45 days, plus 2.5×10⁹ discovery fetches/day (`13_B2` D2) |
| W2 | scheduler → fetch / render (C3–C5) | egress fencing (INV-12) | generation `g` reserved before dispatch; the egress gateway rejects stale epochs (`14_B3` D12) |
| W3 | fetch → observation layer | CT-B3-10 | P-OBS: payload put-if-absent, then metadata + outbox in one commit, then ack (`14_B3` D7; INV-1) |
| W4 | observation → substrate | CT-B3-10 consumers; CT-016 | derived columns keyed by `artifact_key` (INV-2); re-embed only new or changed docs (simhash gate, REQ-B2-08) |
| W5 | substrate → corpus selection → index build (D3, G1–G4) | document-table cut `V_n` | value-tier assignment; tier exclusivity (INV-17) |
| W6 | build → registry → replicas (G5) | CT-B3-02, CT-B3-11 | P1 cut → P2 build → P3 readiness → P4 manifest → P5 fenced CAS → P6 per-region activation → P7 retire; per-document version agreement (INV-11, INV-12) |
| W7 | noindex at acceptance → removal service | CT-B3-07 | fast-path suppression without waiting for L1i; RM1 p99 ≤ 15 min (`14_B3` D11) |

**(3) On-demand path: deadline-bound or durable.**

| Hop | From → to | Contract | What crosses, and the guarantee |
|---|---|---|---|
| O1 | Contents live fetch: gateway → C6 | CT-B1-03 (D10 state machine) | via the user-fetch identity (HD-11), region egress, SSRF guard re-checked per redirect hop (REQ-B1-40); `maxAgeHours: 0` coalesced on (URL, fetch profile) within 60 s, never across regions or compliance profiles (REQ-B1-19); deadline `T` (default 10 s) |
| O2 | C6 → observation layer | CT-B3-10 | write-back as an observation (INV-1); admitted to the shared head only if public, not tenant-private and not noindex (`14_B3` D7, D11); never re-ranks the triggering request (`11_B1` D9) |
| O3 | job create: gateway → I4 | CT-B1-06/07/10; CT-B1-19; CT-B1-21 | `Idempotency-Key` gives one job and one charge per key (REQ-B1-11); budget reserved at admission (INV-6); run id returned first (`11_B1` D12) |
| O4 | I4 step → serving | CT-B1-01/03 as a tool | each tool call binds its own read set; the job logs every call's token (`14_B3` D5; INV-5) |
| O5 | I4 → LLM gateway / model plane | CT-016; reservation id | reserve, then settle; uncertain attempts keep their reservation (`14_B3` D12; INV-6) |
| O6 | I3 Websets → KE query engine | CT-B3-08 | enumeration pins a KE base (RM-KP); `CURSOR_VERSION_EXPIRED` → checkpoint and re-pin with entity-id dedup (`14_B3` D10) |
| O7 | Monitor run (scheduler) → serving | CT-B3-12 | window `(r_prev, r_now]` on release ids; completion commits the window and outbox webhooks together (REQ-B3-25); seen-set dedup (`11_B1` §4.7) |
| O8 | I4 → client | CT-B1-06 events; CT-B1-34 / CT-B1-09 webhooks | gap-free `seq`; `Last-Event-ID` replay; disconnect never cancels (REQ-B1-25); at-least-once signed webhooks with stable event ids (REQ-B1-26) |
| O9 | Snapshot (C2): serving → version index | CT-B1-12; CT-017 | candidates from the current R; content = newest unsuppressed observation with `t_fetch ≤ t`; lazy re-parse of the raw payload (`13_B2` D6; `14_B3` D13) |

**(4) Entity path (HD-1, Q-22).**

| Hop | From → to | Contract | What crosses, and the guarantee |
|---|---|---|---|
| E1 | substrate → KE construction | **FC-1** CT-B3-04 | a change feed over every processed document, before corpus selection; per-doc generation order; in-band `withdraw`; 7-day retention, then `RESYNC_REQUIRED` (`14_B3` D9) |
| E2 | observation layer → KE | (REQ-A7-01) | vendor deliveries and live feeds enter directly; truncated vendor snapshots never imply deletes (FS-22) |
| E3 | KE construction → KE stores | CT-B3-03 | one commit timestamp per transaction; atomic multi-partition commit (no torn merge); per-backend applied watermarks; L6 p50 ≤ 5 s (`14_B3` D8) |
| E4 | KE → web index, view (a) | **FC-2** CT-B3-05 | `EntityRevisionCommitted` per entity in `rev` order → entity-page renderer → document table → a release recording `ke_cut K_n`; L7 p50 ≤ 10 min (`14_B3` D9) |
| E5 | KE → serving, views (c), (d), entity links | **FC-4** (CT-B3-06) | listings render at `K_R` in Search or `K_now` on Contents; dedicated indexes are manifest components; entity links are a release view (`14_B3` D9) |
| E6 | live stores → serving, view (b) | **FC-3** (CT-B3-06) | per-key `seq` order; render records store and template versions; an undated URL resolves to the entity-local date and returns the dated URL (`14_B3` D9; resolves OQ-B1-05) |
| E7 | KE → clients (C2) | CT-B1-35; CT-B3-09 | Agent Monitors: entity × field cells with citations and a change feed on the commit clock (`11_B1` §4.15) |
| E8 | jobs → observation layer (C3) | idempotency `(job_id, step, claim hash)` | HD-8 write-back as source class `agent_job`, lower trust, through FC-1 (`14_B3` D9) |

### 4.4 System-shape consistency check (Q-21) for the B-stream decisions

| HD | B-stream verdict | Evidence |
|---|---|---|
| HD-1 shared substrate, separate stacks, four view shapes | **confirmed and specified**: four versioned feed contracts, release-aligned joins at `K_R`, no global cut; the separate-lakehouse variant stays buildable | `14_B3` D4, D9; CF-A6-2 resolved |
| HD-2 table-centric truth, one engine, named lanes | **confirmed**: the "fresh lane" is a short Δ with small delta segments; base + delta stays a G5 internal | `14_B3` D6; `13_B2` §4.4 |
| HD-3 hybrid → fusion → multi-stage rerank, routed | **confirmed; made class-conditional**: baseline lexical + dense always present; hybrid gain is a per-class hypothesis | `12_B4` D3, D6 |
| HD-4 engines at contract level | **respected**: B2 names hardware, model and storage products only as dated E4 price and shape references (Q-7) | `13_B2` §1 conventions |
| HD-5 typed request DAG | **confirmed**: binding at admission, per-shard deadlines, hedging, partial results | `14_B3` D4; `13_B2` D7 |
| HD-6 observation → claim → entity revision | **confirmed**: claim and entity identity rules, bitemporal reads, compensating commits | `14_B3` D1, D8, D13; `11_B1` D13 |
| HD-7 durable runtime isolated from serving | **confirmed; extended**: one canonical job model behind Agent, Websets, Monitors and Batch; Websets as a façade over the Agent runtime | `11_B1` D12, §4.6 |
| HD-8 agent write-back (extension) | **consistent**: C3 (SC-B1-33); path defined as a lower-trust observation source | `11_B1` §6; `14_B3` D9 |
| HD-9 off-the-shelf models | **consistent; one boundary question** (fitted fusion weights or linear probes: see §9.2) | `12_B4` D2, OQ-B4-2 |
| HD-10 single write region, replicated read regions | **confirmed**; one transport inconsistency between B2 and B3 (§9.3 R2) | `14_B3` D14; `13_B2` D8 |
| HD-11 separate fetch identities | **confirmed**: live fetch, coalescing and noindex admission rules all key on the user-fetch identity | `11_B1` D10; `14_B3` D7, D11 |
| HD-12 value-tiered served set | **confirmed**: T0/T1/T2 sized; tier exclusivity is INV-17; one lite-specific nuance (§9.2) | `13_B2` §3, D3, D4; `14_B3` D6 |

**Verdict: no B-stream finding contradicts a ruled HD, so no Q-25 interrupt is raised.** Four boundary items are listed for confirmation at G1 (§9.2, §10 group B).

---

## 5. Product contracts summary

### 5.1 Vocabulary (normative for every plane; `11_B1` §1)

- **Fidelity per field or behaviour:** **exact** (same wire contract; D2 renames only) · **compatible** (same semantics; listed deltas) · **extended** (Exa-compatible plus a stronger guarantee or an additive field, only in the `extended` profile; a default is never changed and a closed enum never widened) · **omitted** (410 for removed, 404 for never-existed, `IGNORED_FIELD` for ignored) · *alias* (rewritten input, disclosed by a warning).
- **Scope tiers = build order and commitment, not depth:** **C0** core (needed for the first end-to-end build; fully specified for G4) · **C1** depends only on C0 · **C2** needs a plane capability C0 lacks (version index, read region, multi-release retention, federation registry) · **C3** needs a new trust, tenancy or compliance boundary · **NG** non-goal (`11_B1` §1.2, D16).
- **Naming:** `<P>` is our product prefix and `{entityHost}` our entity-page host; Exa names are accepted as input aliases (`11_B1` D2).

### 5.2 Cross-surface conventions (every surface; `11_B1` D1–D16)

| # | Convention | Rule in one line | Source |
|---|---|---|---|
| D1 | Clone target | the documented E2 contract; observed-undocumented behaviour only as `extended` | `11_B1` D1; REQ-B1-01 |
| D3 | Response profiles | `compat` (schema-exact, default) and `extended` (opt-in via `<P>-Profile`); one internal model, profiles as serialisation filters | `11_B1` D3; INV-18 |
| D4 | Errors | one registry, one HTTP status per tag, each surface's exact envelope, open tag set | `11_B1` D4; REQ-B1-05 |
| D5 | Request identity | `x-request-id` assigned at ingress on every response, including 429, 503 and SSE | REQ-B1-07 |
| D6 | Cost and metering | `costDollars` in Exa's shapes; non-2xx never billed; failed URLs unbilled; cache hits billed in full; nothing beyond a cap | REQ-B1-08, REQ-B1-09; INV-6 |
| D7 | Admission | per-class QPS buckets, per-tenant queue before reject, job concurrency separate from QPS, shed batch → deep → auto → lite | REQ-B1-10 |
| D8 | Idempotency | `Idempotency-Key` on every job create; same key + body → replay; different body → 409; keys kept 24 h (PROPOSED) | REQ-B1-11 |
| D9 | Determinism | identity stability MUST; ranking stability SHOULD on non-generative tiers within one release; generative stages promise nothing; live fetch never re-ranks | REQ-B1-13, REQ-B1-14 |
| D10 | Freshness | one per-URL state machine over the observation clock, 19 rows; `maxAgeHours: 0` never stale; stale fallback under `N > 0` disclosed; every date names its clock | REQ-B1-16, REQ-B1-17 |
| D11 | Lists | `{data, hasMore, nextCursor}`; opaque keyset cursors bound to filters; Webset items tailable; **Search has no pagination** | REQ-B1-20, REQ-B1-21 |
| D12 | Jobs | one canonical job record and state machine (I4); exact per-surface status spellings; reserved budgets; gap-free events; at-least-once signed webhooks | REQ-B1-22…27 |
| D13 | Entities | `entities[]` = `{id, type, version, properties}`; id = canonical entity-page URL; never reused; merges resolve to the survivor | REQ-B1-28, REQ-B1-29; INV-9 |
| D14 | Lifecycle | lifecycle annotations, `Deprecation`/`Sunset`, ≥ 90 days' notice, aliases with warnings, then 410 naming the replacement; dated beta tokens | REQ-B1-30…32 |
| D15 | Warnings and notices | warnings for the developer, notices for the model; never change the status; at most one per code with a count | REQ-B1-33; INV-8 |
| D16 | Tier assignment | four rules; the tier graph is acyclic; X4 stages C0 internally (S0 Search+Contents → S1 entities → S2 synthesis+Answer → S3 Agent+Websets) | `11_B1` D16; REQ-B1-59 |

### 5.3 Per surface: contract, fidelity, tier

**Search `POST /search`** (CT-B1-01) · fidelity compatible-to-exact per field · **C0** (`numResults` > 100 C2; `moderation` C1).
- A tier is a capability profile plus a compute profile over one served set: `lite` (closed allow-list, cache-only, 400 naming any other field), `auto` (default; hybrid, fusion, rerank, hydration), `deep-lite` and `deep` (bounded synchronous loops); legacy `instant`/`fast` alias to `lite` but accept the full parameter set; `deep-reasoning` aliases to `deep` (`11_B1` §4.1, F5).
- Server targets (PROPOSED): lite 0.2/0.6 s, auto 1.0/2.5 s (+2 s/+5 s with synthesis), deep-lite 4/8 s, deep 10/30 s; at the deadline, partial results with `PARTIAL_RESULTS`, otherwise `504 DEADLINE_EXCEEDED` (REQ-B1-35).
- `category` is first-class routing with a declared filter matrix: `company` and `people` go to dedicated entity indexes and reject unsupported filters with a 400 that names the index's limit (REQ-B1-36; CF-009).
- `outputSchema` synthesis (≤ 10 properties, ≤ 2 levels) returns `output{content, grounding[{field, citations, confidence}]}`, `null` for unsupported fields, SSE with at most one `stream-reset`; one synthesis engine serves Search, Answer and Monitors (REQ-B1-37; DI-B1-01).
- Response: no `score` on `auto`; contents absent unless requested; `extended` adds `observedAt`, `contentOrigin`, `resolvedFrom`; headers carry the read-set token.

**Contents `POST /contents`** (CT-B1-03) · exact contract and freshness state machine; highlight sizing compatible · **C0** (Dynamic Highlights C1; `snapshotAsOf` C2).
- `urls` xor `ids` (1–100); text (Markdown by default), highlights, summaries, extras, subpages; per-URL `statuses[]` inside a 200; no streaming (REQ-B1-39).
- Freshness per D10; `statuses[].source` stays the closed `{cached, crawled}`; `extended` adds `contentOrigin` ∈ `index_cache | live_fetch | render | entity_revision | snapshot` (REQ-B1-17; CF-B1-03).
- User URLs pass the SSRF guard (schemes, private/link-local/metadata ranges, every redirect hop, hop cap) (REQ-B1-40).
- Highlights are per-request, query-dependent inference, never precomputed (REQ-B1-41). Targets: cached ≤ 10 URLs p50 150 ms / p99 600 ms; highlights +100/+250 ms; live `T` + 2 s.

**Find Similar `POST /findSimilar`** (CT-B1-04) · compatible, deprecated (`Deprecation: true`, `score` returned) · **C1** · kNN over the stored document vector; hostname-level `excludeSourceDomain`; p50 ≤ 150 ms (REQ-B1-42).

**Answer `POST /answer` + SSE** (CT-B1-05) · compatible · **C0** · thin synchronous orchestration: Search → hydrate → the shared synthesis engine → citations; every claim cited; insufficient evidence is said explicitly, never fabricated; model aliases `exa*` → `standard | pro | research | fast`; p50 2 s / p99 6 s, TTFT ≤ 1.2 s p50 (REQ-B1-43).

**Agent `/agent/runs`** (CT-B1-06) · compatible (exact names, enums, operations) · **C0** (Connect C2; `effort: max` C2; `/responses` façade C3).
- Efforts `minimal … ultra` (default `auto`); budget `$1–100`, `maxDurationSeconds` 300–10,800 (ultra only); fixed efforts are fixed-price contracts with hard internal caps (REQ-B1-44).
- Eight open-enum stop reasons; graceful `stop` (high/xhigh/ultra) vs hard `cancel`; terminal states absorbing; delete only when terminal (extended).
- SSE whose first event is `agent_run.created` with the run id; JSON or `Last-Event-ID` replay; 50 active runs per team; `Idempotency-Key` (REQ-B1-60, REQ-B1-11).

**Websets `/v0/websets`** (CT-B1-07, CT-B1-08, CT-B1-09) · compatible; three-valued verdicts, `count`-as-target and `behavior` semantics exact · **C0** core (imports, scope, exclude, webhooks C1).
- Discover → verify (`yes | no | unclear` per criterion, with references) → enrich; only all-`yes` candidates become items; `unclear` kept for re-verification (REQ-B1-46).
- Implemented as a compatibility façade over the D12 Agent runtime (09_A8 F22; DI-B1-02); items dedup on entity identity; `extended` adds `entityId`.
- 19 event types retained 60 days; 403 under ZDR; items oldest-first and tailable.

**Monitors** (Search Monitors CT-B1-10; Websets monitors CT-B1-11) · compatible; single-flight, dedup and signature exact; delivery policy extended · **C1**.
- Search Monitors: interval ≥ 1 h anchored to creation, ≤ 30 min slack, a new run cancels a running predecessor, per-monitor seen-set, the shared synthesis engine, `webhookSecret` returned once (REQ-B1-27, REQ-B1-48).
- Websets monitors: 5-field cron at most daily in a time zone; run types `search | refresh`.
- Window on the index-publication clock (release ids, `14_B3` D10).

**Code context** · omitted as an endpoint (`/context` → `410 ENDPOINT_REMOVED` naming the Search-with-highlights recipe) · query class and corpus **C1** (SC-B1-18; `11_B1` §4.8; REQ-B1-49).

**Snapshot `snapshotAsOf`** (CT-B1-12) · compatible · **C2** (Q-32) · newest stored version ≤ t; candidates from the current index; ranking not frozen; rejects live-fetch options; `CONTENT_NOT_CACHED` / `SNAPSHOT_FILTERED`; removal dominates historical reads (REQ-B1-50).

**Vertical and Library surfacing** (CT-B1-13, CT-B1-14) · compatible (our host, same semantics); extended for undated-URL resolution and deterministic listings · view (a) entity pages **C0**; (d) dedicated indexes **C0**; (c) ephemeral listings (Places) **C1**; (b) render-on-request live feeds **C2**. Every vertical declares view shape, lane, read mode, version source and filter matrix (REQ-B1-51, REQ-B3-22).

**Agent Monitors** (CT-B1-35) · extended (an SDK-only Exa beta; served behaviour unverified) · **C2** · entity × field table of typed, cited cells; a resumable change feed on the commit clock; backtests over a past publication window; proposed as **our public KE-backed surface** instead of a bespoke knowledge-query API (`11_B1` §4.15; REQ-B1-64; G1 item B5).

**MCP** (CT-B1-24) · thin, **C1** · `web_search`, `web_fetch`, `agent_run` on by default; `agent_run` holds 45 s with heartbeats, then returns `{status: running, id}`; an interrupted call is not a cancellation; an idempotency key per call; no keyless tier (REQ-B1-52).

**SDKs** (CT-B1-25) · thin, **C1** · generated; open-enum tolerant; ≤ 3 attempts with full-jitter backoff honouring `Retry-After`; automatic `Idempotency-Key`; add `text.maxCharacters: 10,000` when no content option is set (REQ-B1-53, REQ-B1-63).

**Auth, keys, quotas, metering, compliance, residency** (CT-B1-26, CT-B1-27) · thin (Q-4 ⚑) · keys **C0** (stable key id across rotation, `rateLimit`, `budgetCents`, grace ≤ 90 days); content-policy refusal hook **C0**; ZDR **C1**; residency **C2** (region-pinned keys, `403 REGION_MISMATCH`, refuse before metering, region egress); HIPAA-like profile **C3** (REQ-B1-54…57).

**Batch, façades, payments** · Batch **C2** (CT-B1-28; beta token; JSONL results; background priority, shed first); OpenAI-compatible façades **C3**; x402/MPP and keyless access **NG** (REQ-B1-58).

**Removed and non-goal surfaces:** `/research/*` and `/context` → 410; Search pagination before C3, a consumer UI, ads, a dashboard beyond keys and usage, billing beyond the metering boundary, model training (SC-B1-NG1…NG5).

### 5.4 Contract map (every interface the stream touches)

| Contract | Interface | Producer → consumers | Status |
|---|---|---|---|
| CT-001…015 | observed Exa surfaces | — | refined or superseded by CT-B1-01…35 (below) |
| CT-016 | model gateway | model-serving plane → derivations, query encoder, rerankers, highlights, agentic LLM calls | candidate (04_A4); owner row unassigned (G1 item C5) |
| CT-017 | version index `(url_key, t_fetch) → obs_id` | observation layer → Snapshot | candidate; C2 |
| CT-018 | demand aggregate feed (no raw queries) | gateway / serving → C2, D3, K1 | candidate |
| CT-B1-01…14 | Search, SSE, Contents, Find Similar, Answer, Agent, Websets, imports, Websets events, Search Monitors, Websets monitors, Snapshot, entity payload, view-shape declaration | serving / agentic / KE → clients and serving | Δ, `11_B1` |
| CT-B1-15…23 | error registry, request identity, metering event, admission headers, `Idempotency-Key`, list envelope, canonical job model, warnings/notices registry, lifecycle annotations | gateway, runtime → all | Δ |
| CT-B1-24…30 | MCP, SDK, team keys, compliance/residency profiles, Batch, removed endpoints, Connect tool registry | shell → clients | Δ |
| CT-B1-31 | KE knowledge-query cursor (internal) | F5 → Search, Websets | Δ; refined by CT-B3-08 |
| CT-B1-32…35 | response profile header, release header and pin, webhook delivery policy, Agent Monitors | gateway, dispatcher → clients | Δ; CT-B1-33 refined by CT-B3-01 |
| CT-B2-1 | capacity worksheet (stable ids; changes through `assumptions.csv`) | B2 → every plane row, L4, K4, X4 | Δ, `13_B2` |
| CT-B3-01 | read-set token (`x-<P>-release`; `<P>-Release` pin) | gateway / serving → clients, K1, jobs | Δ, `14_B3` D4 |
| CT-B3-02 | web release manifest + registry (P1–P7) | G5 → replicas, K1, K2, Monitors | Δ, D6 |
| CT-B3-03 | KE commit timestamp, watermarks, `t_safe`, promotion record | F5 → KE query, FC-2, FC-4, Agent Monitors | Δ, D8 |
| CT-B3-04 | FC-1 docs → KE change feed | docs pipeline (E4 transport) → F2 | Δ, D9 |
| CT-B3-05 | FC-2 `EntityRevisionCommitted` / entity-page feed | KE → entity-page renderer → document table | Δ, D9 |
| CT-B3-06 | view-shape consistency fields + live-store render contract (FC-3, FC-4) | KE, live stores, vertical producers → router | Δ, D9 |
| CT-B3-07 | suppression record, deny epoch, acknowledgement protocol | removal service (K3) → every enforcement point | Δ, D11 |
| CT-B3-08 | KE enumeration cursor | F5 → I3, I4, Agent Monitors | Δ, D10 |
| CT-B3-09 | change-feed cursor | E4 / F5 → feed consumers, Agent Monitors `/changes` | Δ, D10 |
| CT-B3-10 | `ObservationCommitted` (+ head advance) | observation layer → docs pipeline, KE, version index | Δ, D7 |
| CT-B3-11 | replica and region activation report | replicas → registry, K2 | Δ, D6 |
| CT-B3-12 | Monitor window cursor | scheduler / I3 → Monitor runs | Δ, D10 |
| CT-B4-1…3 | `QueryClassification`, routing policy artifact, notice-code additions | H1 → H2–H4, K1, observability; serving → clients | Δ, `12_B4` |
| CT-019, CT-020 | *(omitted from the public edition)* | — | — |

---

## 6. Numbers: the capacity summary per plane

All numbers are the **design point** (Q-23: Exa scale), server-side, from `13_B2` and its worksheet unless marked. Kinds: **E1** disclosure · **E3** role target · **E4** published constant · **E5** our derivation or assumption. Every figure names its worksheet id where one exists (REQ-B2-01). Exa figures enter only as the scale anchor or as cross-checks (`13_B2` §8).

### 6.1 Populations (never ratioed against one another; REQ-A7-05)

| Population | Unit | Design point | Kind | Worksheet id |
|---|---|---|---|---|
| Tracked URLs (frontier) | URLs | 2×10¹² | E1 anchor | `tracked_urls` |
| Served docs, by value tier T0 / T1 / T2 | docs | 2×10⁹ / 8×10⁹ / 9×10¹⁰ (= 10¹¹) | E1 total, E5 split | `served_t0…t2` |
| Crawl-history rows retained (180 days) | rows | 1.41×10¹² | E5 | `history_rows` |
| Payload-bearing versions (= Snapshot versions) | versions | 1.10×10¹² | E5 | `history_payload_rows` |
| Indexed vectors (T0 4/doc; T1, T2 1/doc) | vectors | 1.06×10¹¹ | E5 | `vectors_total` |
| Postings | postings | 4.5×10¹³ | E5 | `postings_total` |
| KE entities / claims / evidence rows / revisions | each its own unit | 3×10⁹ / 3×10¹¹ / 6×10¹¹ / 1.1×10¹⁰ | E5 (claims inside E3 "hundreds of billions") | `entities`, `ke_claims`, `ke_evidence_rows`, `ke_revisions` |
| External requests/s, mean / peak | req/s | 4,000 / 10,000 | E5 anchored on E1 ≈ 770 req/s | `ext_req_per_s`, `ext_peak` |
| Retrieval executions/s, mean / peak | exec/s | 4,176 / 10,439 | E5 | `exec_total`, `exec_peak` |

**Requests ≠ executions.** A deep request runs 5–15 executions, an Agent run ~40, a result-cache hit none (`13_B2` §3).

### 6.2 Per plane

| Plane | Key numbers (unit, population) | Decision they drive | Source |
|---|---|---|---|
| **Acquisition [C]** | 9.55×10⁹ attempts/day = 110,574/s (`attempts_per_day`); 7.64×10⁹ successes/day = 88,459/s (`success_per_day`): 5.14×10⁹ refreshes + 2.50×10⁹ discovery; a full sweep of the served set every ≈ 13 days (`sweep_days`), whereas a daily full refresh would need 1.45M attempts/s; renders 9.17×10⁸/day = 10,615/s, 12% of fetches but 52% of inbound bytes, 63,690 concurrent contexts (95,536 provisioned), 166 nodes (`render_nodes`); inbound 65 Gbit/s mean, 703 TB/day (`fetch_gbps`); 11 fetch nodes; ≥ 1.1×10⁵ active hosts (`active_hosts_min`) | refresh portfolio by tier (D2); render budget and alarm (REQ-B2-07); host breadth, not bandwidth, is the constraint | `13_B2` §4.1–§4.3, D2 |
| **Frontier & KV state** | hot frontier 13.4 TB (`frontier_hot_bytes`); cold 120 TB; seen-set Bloom 2.40 TB at 1% FPR (`bloom_bytes`, a pre-filter only); simhash 3.2 TB; feature store 11.0 TB; all KV state 73.9 TB per copy, 12 nodes | tiered frontier; batched lookups | `13_B2` §4.1, §4.10 |
| **Observation layer & history [E1]** | 7.84×10⁹ observation rows/day (`obs_rows_per_day`); +271.5 TB/day (`history_growth_per_day`); **48.9 PB at 180-day payload retention** (`history_bytes`) = 95% of stored bytes but 4% of cost ($335k/month, `cost_history`); version index 43.9 TB | 180-day payloads, byte-identical refreshes as pointers, cold class after 30 days, lazy re-parse for Snapshot (D6) | `13_B2` §4.10, D6 |
| **Data platform & processing [D, E]** | parse/extract/classify 88,459 docs/s (30 nodes at peak); embedding 20,668 docs/s (3.54×10⁷ tokens/s); metadata-only touches 44,643 docs/s; ~10⁵ observation commits/s (≈ 47 object PUTs/s at 64 MiB packs); L1 allocation queue 20 + parse 30 + embed batch 60 + commit 30 + publish 60 = 200 s of a 300 s p50 (`bud_l1_*`) | change-gated derivation (REQ-B2-08); a cheap metadata-only update path | `13_B2` §4.4 |
| **Model-serving plane (GPU)** | write: embedding 4,081 GPU-h/day (≈ 170 GPUs, `embed_gpu_h_day`) and claim extraction **6,583 GPU-h/day** (≈ 274 GPUs, `ke_gpu_h_day`), the largest GPU line; read: **270 GPUs** provisioned (229 primary + 41 EU), ≈ 17.6 ms GPU per full execution; total 17,144 GPU-h/day (`gpu_h_day_total`); full re-embed 1.36×10¹⁴ tokens = 181k GPU-h: 45 h on 4,000 GPUs, 15 days on 512, ≈ $1.25M (`backfill_*`) | extraction selective and model-capped (D9); two-model read cascade (D5); model change = dual-write backfill | `13_B2` §4.5, D5, D9 |
| **Web-index serving [G]** | RAM per doc T0 7,726 B / T1 1,222 B / T2 232 B (`ram_per_doc_tN`); **46.1 TB RAM + 189.5 TB NVMe per replica**, 55 shards; 5 replicas (3 primary + 2 EU) → 230.5 TB RAM, 947 TB NVMe, 275 nodes, $2.29M/month (`index_*_all`, `cost_index_fleet`); NVMe IOPS 7.4% at peak; for comparison, one copy of all postings is 103 TB, HNSW float32 461 TB, 1024-bit codes 14.4 TB | 1024-bit codes in RAM, rescoring vectors in RAM only for T0 (D3); T2 postings on NVMe (D4: all-RAM costs +193% RAM, +56% total) | `13_B2` §4.7, D3, D4 |
| **Serving / read path [H]** | surface mix (req/s): lite 1,000 · auto 1,800 · deep-lite 120 · deep 40 · Answer 160 · Contents 800 (4,000 URLs/s) · Find Similar 20 · Agent 2 starts · Websets 18 mutations · Monitors 2 · other 38; fan-out 46.6 shard RPCs per execution → 62.6% all on time (`p_all_shards_on_time`); 486k shard RPCs/s at peak; auto p50 allocation 525 ms of 1,000 ms; **lite 188 ms of 200 ms (12 ms slack)**; result-cache hit 10% (`result_cache_hit`) | replica floors, per-shard deadlines, hedging (D7); lite queries T0+T1 first (RK-B2-6) | `13_B2` §3, §4.9, D1, D7 |
| **Content store** | 3.5 KB/doc → 350 TB per region (`content_store_region`); 184,179 reads/s (`content_reads_per_s`) → 36,836 GET/s behind an 80%-hit cache (`content_gets_per_s`); standard class $53.4k/month vs express $80.1k | standard object storage + 5% NVMe cache; express only for latency (D10) | `13_B2` §4.6, D10 |
| **Knowledge Engine [F]** | tables 86.7 TB (`ke_table_bytes`); hot set 13.1 TB per replica (`ke_hot_bytes`), 12 nodes per replica; 3,000 / 7,500 KE queries/s (`ke_qps`, E3 "thousands") × 3 backends × 4 shards = 90k sub-requests/s; 60 nodes, $556k/month; 8.64×10⁹ claim rows written/day (100k/s) | KE serving is RAM-bound and small; extraction is the cost; partition pruning is the planner's lever | `13_B2` §4.8 |
| **Agentic [I]** | 360 concurrent Agent runs (`agent_concurrent`); 1,000 active Websets searches (`websets_active`); 10⁶ monitors, 11.6 runs/s; **LLM tokens 8.0×10¹¹/day, unpriced** (`llm_tokens_per_day`); Websets verification 2.0×10⁶ tok/s and deep loops 4.8×10⁶ tok/s dominate; idempotency store 1.95 GB (`idempotency_bytes`) | K4 must price tokens on the Q-30 stance (RK-B2-1) | `13_B2` §3, §4.12, §11 |
| **Regions** | replication 11.5 TB/day ≈ 1.06 Gbit/s ≈ $7k/month (`repl_bytes_per_day`); seeding a region ≈ 599 TB ≈ 13.3 h at 100 Gbit/s | ship rows, rebuild segments in-region (D8; but see §9.3 R2) | `13_B2` §4.11, D8 |
| **Cost (list, excl. LLM)** | **$8.25M/month ≈ $0.79 per 1k requests**: serving index 28% · claim-extraction GPUs 17% · read GPUs 16% · render 13% · embedding GPUs 10% · KE query 7% · history 4% | K4 replaces list prices and prices tokens (REQ-B2-15) | `13_B2` §4.12 |

### 6.3 Latency and freshness targets (server-side, gateway ingress → last byte; PROPOSED E5)

| Target | p50 | p99 | Server deadline | Source |
|---|---|---|---|---|
| Search `lite` | 200 ms | 600 ms | 1 s | `` `slo_lite_*` ``; `11_B1` §4.1 |
| Search `auto` (no synthesis) | 1.0 s | 2.5 s | 5 s (+ `T` with live fetch) | `` `slo_auto_*` `` |
| Search `deep-lite` / `deep` / `deep-reasoning` | 4 s / 10 s / 20 s | 8 s / 30 s / 50 s | 15 s / 60 s / 90 s | `11_B1` §4.1; `` `slo_deep*` `` |
| Contents cached (≤ 10 URLs, no highlights) | 150 ms | 600 ms | — | `` `slo_contents_*` `` |
| Answer | 2 s (TTFT ≤ 1.2 s) | 6 s | — | `` `slo_answer_*` `` |
| L1i crawl → retrievable | ≤ 5 min | ≤ 30 min | — | `14_B3` D3; `` `slo_l1_*` `` (300 s / 1,800 s) |

Exa's published tier figures (lite ~200 ms … deep 4–15 s) are mostly client-side p50s or approximations and are **never** our targets (REQ-A4-10; CF-012, CF-014; Y1 §6).

### 6.4 Scenarios and sensitivity

| Quantity | v0 (reference build) | prior (A6) | design point |
|---|---|---|---|
| Served docs | 5×10⁶ | 10⁹ | 10¹¹ |
| External req/s mean / peak | 5 / 15 | 2,000 / 10,000 | 4,000 / 10,000 |
| Index RAM per replica | 2.3 GB | 461 GB | 46.1 TB |
| Crawl history | 260 GB | 519 TB | 48.9 PB |
| Write GPU-h/day · read GPUs | 0.38 · 1 | 111 · 284 | 10,664 · 270 |
| Infra $/month (excl. LLM) | $5.3k | $1.91M | $8.25M |

- **v0 fits on one machine** (2.3 GB RAM, 9.5 GB NVMe of index), so X4's v0 stage runs every function on one host plus one small GPU (`13_B2` §6).
- **Read-GPU cost scales with QPS and peak factor, not corpus size:** the prior scenario needs more read GPUs than the design point (`13_B2` §6).
- **Top movers of total cost:** `served_docs` (−30% / +60%), T2 postings in RAM (+56%), `text_bytes_per_doc` (−15% / +34%), `ke_extract_params` (−10% / +28%), `t0_share` (−11% / +21%). Stored bytes move with history retention and raw payload size; LLM tokens with Websets concurrency and QPS (`13_B2` §7).

---

## 7. The consistency & freshness model on one page (from `14_B3`)

**Principle.** No global transaction. Correctness comes from immutable observations, versioned derivations, explicit fenced publication per stack, a read set bound once per request, read-time removal, and exactly-once *effects* over at-least-once delivery (`14_B3` Verdict).

**Identities** (D1). URL key = 128-bit hash of the canonical URL under a versioned normalisation policy (64 bits gives ≈ 1.1×10⁵ colliding pairs at 2×10¹² URLs, N1). Logical keys cross table versions; physical addresses are valid inside one version only. `artifact_key = H(definition digest, ordered input ids)`; `claim_id` includes the source `obs_id` and extractor; entity ids are never reused.

**The read set** (D4). `ReadSet{region, R web release, K KE version, C content-head version, E deny epoch, S live-store versions, M model set}`, serialised as an opaque, MAC'd, region-scoped, non-authorising token in `x-<P>-release` (CT-B3-01). Binding happens once at admission. Search binds `K = K_R` (release-aligned joins); Contents binds `K_now`. `R`, `K`, `C` can be pinned (C2); **`E` never can.** Retention classes: hot ≈ 15 min at full tier latency; pin 7 days on a colder path with no latency guarantee (G1 item B13).

**What is atomic, and what is not** (D6 atomicity table):

| Atomic | Not atomic, bounded and disclosed |
|---|---|
| one web release across every tier, view and component of a region, with per-document version agreement | web release vs content heads (Contents may be newer; `observedAt` discloses) |
| one KE transaction at one commit timestamp (no torn merge) | web index vs KE (Search's entity payload can trail Contents by up to L7; FS-24) |
| one observation commit (metadata + outbox) | replicas and regions vs each other (activation lag p99 ≤ 60 s) |
| one content-head advance (CAS, forward only) | removal epoch vs everything (always current) |

**Publication protocols** (one shape for all: materialise immutable artifacts → prove output-complete at an admissible cut → fenced, conditional, forward-only pointer move with an `op_id`; INV-3, INV-12):
- **Web index:** P1 cut → P2 build → P3 readiness → P4 manifest → P5 CAS → P6 per-region activation → P7 retire, every Δ ≈ 60 s; a new document version enters only when every *required* view has it; tier moves are add + delete in one manifest; rollback is a forward release with current deletion bitmaps (D6).
- **KE:** batched commit oracle (≈ 2×10⁵ timestamps/s); per-backend applied watermarks with heartbeats; `t_safe(B) = min w_b` over the backends a plan reads exactly; candidate-recall operators do not hold `t_safe` back and are validated at `t`; bulk bases promoted every 6–24 h, retained 7 days; MVCC window ≈ 1 h (D8).
- **Heads:** representation head by CAS on generation; content head by rule W1, the newest admissible observation by `t_fetch` (D7). **Live stores:** an applied version per store (D9). **Removal:** a deny epoch (D11).

**Read modes** (D5; each surface uses one or a named composition, §3 matrix):

| Mode | Binds | Guarantees |
|---|---|---|
| RM-F fast/latest | newest activated R, `K_R`, current E | one release per request; ranking deterministic in R (non-generative tiers); content = R's indexed observation |
| RM-P pinned release (C2) | the token's R, K, C; current E | reproducible modulo removals (deterministic back-fill); `409 RELEASE_NOT_RETAINED` past retention |
| RM-C content head | C, `K_now`, E | newest admissible stored copy (W1) |
| RM-L live fetch | live observation (+ R for ranking) | `maxAgeHours: 0` ≤ 60 s old, never stale; ranking unaffected |
| RM-S snapshot (C2) | R for candidates, bound t, E | newest unsuppressed observation with `t_fetch ≤ t`; ranking current |
| RM-R render-on-request | store version or `K_now`, E | identical inputs + version → identical render |
| RM-KF KE fast | `t_safe(B_exact)` | one timestamp across every backend; every returned fact as of t |
| RM-KP KE pinned enumeration | pinned K (timestamp ≤ 1 h or base ≤ 7 days) | no duplicates, no skips, no mixing across pages |
| RM-KA KE as-of (C2) | `T_tx`, `T_v`, E | knowledge as recorded at `T_tx` about `T_v`; removal still dominates |
| RM-J job store | job store transactions | read-your-writes per tenant and region |

**Clocks** (D2; INV-7). Physical clocks: `t_pub`, `t_valid`, `t_fetch`, `t_deliver`/`t_event`, `t_accept`, `t_derive`, `t_head`, `t_rel_pub`, `t_act`, `t_ke_commit`, `t_ke_vis`, `t_render`, `t_req`, `t_job`, removal clocks. Ordering uses logical clocks only (generation, sequence, table version, column generation, release id, KE commit ts, entity rev, promotion id, deny epoch, job seq, monitor window). **W1:** the one sanctioned wall-clock order is "newest observed copy by `t_fetch`". **W2:** no freshness value on a clock other than the field's. **W3:** a host skewed > 1 s is fenced from stamping `t_fetch`. Public fields name their clock (`11_B1` D10 table): `publishedDate` is the publication clock on web documents, the revision transaction time on entity pages, the render instant on views (b, c); `maxAgeHours`/`observedAt`/`snapshotAsOf` are the observation clock; job times are the job store's clock.

**Freshness lanes** (D3; each metric names start event, end event, population, quantile, region, as mergeable histograms; targets PROPOSED):

| Lane | Start → end | Target |
|---|---|---|
| L0 publication → searchable (derived) | `t_pub` → `t_act` | reported, not an SLO |
| L1c crawl → content-visible | `t_fetch` → `t_head` | p50 ≤ 2 min, p99 ≤ 10 min |
| L1i crawl → retrievable | `t_fetch` → `t_act` (changed, admitted versions only) | p50 ≤ 5 min, p99 ≤ 30 min |
| L2 vendor feed → indexed | `t_accept` → `t_act` or `t_ke_vis` | per source contract |
| L3 live feed → rendered | `t_accept` → store watermark | p99 < 60 s |
| L4 request-time fetch | `t_req` → `t_fetch` | ≤ `T` (default 10 s, max 90 s) |
| L5 scheduled-job slack | scheduled → `t_job` start | ≤ 30 min (Search Monitors) |
| L6 KE synthesis → queryable | `t_ke_commit` → `t_ke_vis` | p50 ≤ 5 s, p99 ≤ 30 s |
| L7 entity revision → entity page | `t_ke_commit` → `t_act` | p50 ≤ 10 min, p99 ≤ 60 min |
| RM1 removal → suppressed (all regions) | `t_rm_accept` → all replicas ack epoch | p99 ≤ 15 min |
| RM2 removal → purged and verified | `t_rm_accept` → `t_purged` | ≤ 30 days |

Lane binding: Search L1i, L2, L3, L7 (+ L4 with `maxAgeHours`); Contents L1c/L2 cached, L4 live, L6 by entity id, L3 for renders; Monitors L5 + L1i; Snapshot none; the KE engine and Agent Monitors L6 (`14_B3` D3).

**Removal** (D11; INV-4). A suppression record (scope: URL, prefix, host, digest, entity, source, claim; basis: noindex, owner request, legal takedown, erasure, policy, vendor withdrawal, tenant delete) joins an always-current **deny set**: ≈ 125 MB as a ~1% filter for 10⁸ keys, probed ≤ ≈ 10⁷ times/s per region, so read-time enforcement is affordable and is the authority. Enforcement points: serving (before top-k and at hydration), result cache, content heads, Snapshot resolver, KE engine, live-fetch gateway, webhook dispatcher and Monitor composer, job-output readers. A replica more than `D_max` (PROPOSED 10 min) behind the newest epoch **stops serving**. Tombstones survive compaction, replay and restore. Purge = logical delete → snapshot expiry → vacuum → verification. Noindex still lets a user-initiated fetch return the live page to its requester, but never admits it to a shared head. Robots Disallow stops crawling within 24 h and does not de-index (Exa-exact). Suppression is **never disclosed per item**, the one deliberate exception to INV-8.

**Effects** (D12; INV-16). Every queue and feed is at-least-once and may reorder. Every effect has a stable key (observation dedup key, `artifact_key`, `op_id`, `(key, ts)`, `(entity_id, rev, render_version)`, `Idempotency-Key`, step key, reservation id, metering key, event id, suppression key) and an idempotent consumer. State change and its event commit together (outbox). Fencing: a superseded token may **store** but never **activate, advance or publish**. Replays always apply the current deny set. Under any legal schedule the final logical state is identical (schedule independence, REQ-A6-13).

**The invariant set** (`14_B3` §4; INV-1…10 refined, 11…17 new, 18 carried):

| INV | One line |
|---|---|
| 1 | Observations are immutable; the only permitted change is a purge, which leaves a tombstone (but see §9.3 R3) |
| 2 | Derivations are keyed by (definition digest, inputs); one selected output per key; schedule-independent |
| 3 | Readers see only committed publications; materialisation ≠ activation; output-complete at an admissible cut |
| 4 | Removal dominates on every read path, pinned and historical included; never pinnable; fail closed past `D_max` |
| 5 | Every result, field and claim resolves through its read-set token to observations and definitions |
| 6 | Every expensive unit has a durable owner; reserve before spend; never billed twice or beyond a cap |
| 7 | Every timestamp and freshness statement names a registered clock; logical clocks order |
| 8 | Fail loud: no silent degradation, mode change or re-bind; per-item suppression is the one undisclosed exception |
| 9 | Entity ids are fetchable, stable, never reused; merges resolve to the survivor; resolution at the bound K |
| 10 | Region confinement; tokens, pins, cursors and suppressions are region-bound |
| 11 | One read set per request; per-document and per-result version agreement |
| 12 | Publication pointers move only forward, fenced, with `op_id` lookup instead of blind retry |
| 13 | Per-key versions become visible in order; late lower versions are stored but never visible |
| 14 | Continuation tokens are stable, parameter-bound, non-authorising, and fail explicitly past validity |
| 15 | Open-world reads: missing evidence is unknown, not false |
| 16 | Exactly-once effects over at-least-once delivery |
| 17 | Each served `doc_key` is in exactly one value tier per release |
| 18 | Wire compatibility: `compat` validates against the pinned Exa schema (B1's INV-B1-a) |

Proposed but not yet numbered: INV-B2-a (every capacity figure names population, unit, scenario, worksheet id), INV-B2-b (no expensive re-derivation for byte-identical or below-threshold refreshes), INV-B2-c (no candidate returned on its compressed-code score alone), INV-B4-a (inference never relaxes a hard constraint), INV-B4-b (additive routing), INV-B4-c (a completeness claim requires a recall estimate) (Δ). The coordinator numbers them at fold.

---

## 8. Query class → routing summary (from `12_B4`)

**Two-level classification** (D1). One primary class (QC-01…QC-14) plus a facet vector: time `{none | window | recency | copyAge | asOf | live}`, geo `{none | region | nearMe}`, entity type, hard filters with a selectivity estimate, literal spans and typed identifiers, language, synthesis, horizon `{sync | async | scheduled}`, objective. Recency and filter-heavy are classes only when their constraint dominates the plan.

**Classifier cascade** (D2), stopping at the first confident stage: explicit parameters → lexical detectors (URLs, quotes, `site:`, CVE/DOI/arXiv/ticker/version/stack-trace shapes, temporal expressions) → exemplar kNN over the query embedding already computed (no extra model call) → an LLM only in deep, Agent and Websets. Nothing is trained (HD-9). Exemplars and rules are versioned artifacts released through the eval gate.

**Routing rules** (D3; R-1…R-4). Every plan keeps the baseline generators (lexical + dense over the web index + fresh-lane segments) and every hard filter. A class may **add** generators, reweight fusion, change rerank depth, escalate the tier or attach verification; it may **never drop** a hard constraint, and may drop a baseline generator only after its eval slice shows no loss. Under a small top-2 margin, the plan takes the union within a per-tier fan-out cap. The reranker reads the content store (or the version store for QC-14). LLM verification and LLM rerank run only in deep, Agent and Websets.

| Class | Adds to the baseline (PROPOSED counts) | Rerank | Tier → escalation | Lane | Failure order | Backend beyond the web index |
|---|---|---|---|---|---|---|
| QC-01 navigational | title/URL/anchor-boosted lexical 100; host/homepage lookup | light 30 → k | lite → auto | base | W > M > S | — |
| QC-02 exact identifier | lexical phrase/position 200 (identifier analyser); dense 50 rank-only; containment-gated | cross-encoder 50 → k over exact hits | lite → auto | crawl, news | **W** > M > S | — |
| QC-03 factual lookup | passage-level 200 + 200; KE claim lookup when entity + attribute are detected | 50 → 10 | auto (lite if cached) → deep-lite | static or dynamic | **W** > S > M | KE when the fact is a typed attribute |
| QC-04 long-tail descriptive | dense 300 + lexical 100, dense-weighted | 100 → 10 | auto → deep-lite | base | M ≈ W > S | — |
| QC-05 entity lookup | entity name/alias lexical 50 + entity vector 50 | light 50 → k | lite → auto | vendor, crawl | **W** > M > S | **KE primary** |
| QC-06 enumeration | KE predicate scan ∪ entity vector 1,000 ∪ base 300 per sub-query; set union, no rank fusion | per-candidate LLM verification (yes/no/unclear) | **Websets / Agent**; sync = deep + non-exhaustive notice | vendor + crawl | **M** > W > S | **KE primary** |
| QC-07 recency | fresh-lane segments 200; news prior; recency feature | 50 → 10 with freshness features | auto → deep-lite | **news, crawl** | **S** > M > W | — |
| QC-08 live state | live-store keyed lookup, pinned at rank 1 | none for the pinned item | lite / auto | **live** | **S** > W > M | **live stores** (view b) |
| QC-09 code / docs | code-aware lexical 200 + dense 200 + version metadata | 100 → 10 | lite → auto | crawl + demand recrawl | S ≈ W > M | — (no separate code index, D7a) |
| QC-10 entity discovery | entity vector 300 + KE attribute/geo predicates + relation hop | 50 → 10 | auto → Websets when it becomes "all" | vendor | **W** > M > S | **KE primary**; geo |
| QC-11 multi-hop | planner decomposes; each hop routed by its own class; KE relation traversal | per hop 50 → 10; final LLM selection | deep-lite / deep → Agent | mixed | **W** > M > S | KE relation hops |
| QC-12 similarity | stored doc-vector kNN 200 (a single generator; the baseline is removable only after its slice gate, D3) | light 50 → k (optional) | lite | base | M ≈ W > S | — |
| QC-13 filter-heavy | filter strategy by selectivity: pre-filter + exact / filter-aware ANN / post-filter with over-fetch | 50 → 10; filter re-check | auto | as decorated | **W** (violation) > M > S | — |
| QC-14 historical | the decorated class over the current index → version-index lookup ≤ t | on historical content | auto / lite (not deep) | hist | **W** > M > S | version index (CT-017) |

Sources: the taxonomy and routing tables in `12_B4`; failure order W = wrong, M = missing, S = stale (D9); the rerank anchor is Exa's disclosed ~50 → 10 (04_A4 F3).

**The KE boundary by class** (D8): the KE query engine is required when the answer depends on typed attribute **predicates**, **relations or joins**, **completeness** over a typed population, or **provenance-bearing** attribute values. A document answering is the web index's job. A typed predicate is never evaluated by text matching alone (`12_B4` D8 invariant; REQ-B4-09).

**Where hybrid matters** (D6, a per-class hypothesis tested by ablation every release, REQ-B4-10): highest for QC-02, 05, 09, 13 (rare literals); high for 01, 03, 07, 10; lower for 04, 11; none for 12, 08, 14. One line: *hybrid earns its cost when a query carries a rare literal that the embedding blurs.*

**Class → endpoint and horizon** (D5): enumeration and long research default to the async horizon; a known URL belongs on Contents; similarity is doc-vector kNN; live state resolves to a `(entity, date)` render. A synchronous response never implies completeness (INV-B4-c).

**Agent-traffic serving rules** (D10): no spelling correction by default (notice only); an exact-normalised cache plus a session-scoped semantic cache (never for QC-02, 07, 08); `objective` feeds the reranker and the class detector, not lexical generation; precision at K ∈ {1, 5, 10} is the interactive metric.

**Index justification** (D7; every index names its classes and a slice that would regress without it): lexical inverted index; dense vectors (value-tiered); stored document vectors; metadata and filter postings; fresh-lane segments; KE entity indexes (name/alias lexical, vectors, attributes, relations); geo; live stores; the version index; dedicated vertical indexes; caches. **No separate code index** at the design point; **a lexical name/alias index on the entity side**, an internal divergence from Exa's semantic-only entity indices that stays contract-compatible (D7b; G1 item B17).

**Eval slices** (`12_B4` slice table): one slice per class plus facet slices and S-router (routing regret); hard gates are filter violations = 0 (S-QC13) and version-bound violations = 0 with removal leaks = 0 (S-QC14); every release reports every slice and the worst slice, never only the mean (REQ-B4-12).

---

## 9. Deltas vs HLD v0.1, HD tensions, and cross-note reconciliation

### 9.1 What changed from HLD v0.1 (meta-plan §3), and why

| Area | HLD v0.1 | HLD v1 | Why |
|---|---|---|---|
| Boxes | §3.2 boxes; model-serving and evaluation planes added as text in §3.2.1 | Model-serving plane and evaluation plane **drawn**; new boxes for the removal service, release registry, KE commit oracle, live stores, the job store with one canonical job model, router/classifier, result cache | meta-plan §3.2.1; `14_B3` D6, D8, D11; `11_B1` D12; `12_B4` D2 |
| Contracts on arrows | none | every arrow carries a CT id; four named feed contracts FC-1…FC-4 | `14_B3` D9; §4.3 |
| Read path | route → parallel retrieval → fuse → rerank → hydrate | + **bind one read set at admission**; 4-stage classifier cascade; additive routing; **hydrate the observation the release indexed**, not the newest copy | `14_B3` D4, D7 (CF-B3-02); `12_B4` D2, D3 |
| Write path | … → index build → *release published* | release = fenced manifest CAS every Δ ≈ 60 s with per-document agreement, per-region activation; noindex fast path to removal | `14_B3` D6, D11 |
| Entity path | observations → KE → entity revisions → views a–d | FC-1 (all processed docs, before selection) → one commit timestamp → FC-2 pages with `ke_cut` → release-aligned joins at `K_R`; Contents reads `K_now` | `14_B3` D4, D8, D9 |
| On-demand path | Contents live fetch; async jobs | 19-row freshness state machine; coalescing scope; SSRF guard; noindex admission rule; one job model; Websets as a façade over Agent; MCP long-call protocol | `11_B1` D10, D12, §4.6, §4.11; `14_B3` D7 |
| Invariants | INV-1…7 proposed (§3.4); INV-8…10 from stream A | **INV-1…18** with mechanism, violation and test each; six more proposed from B2/B4 | `14_B3` §4 |
| Freshness | 3 lanes (§3.5); 5 by Y1 | **10 lanes + L0**, each with start, end, population, target | `14_B3` D3 |
| Scale envelope (§3.5) | tracked 10¹²–10¹³; history 10¹²; 10⁹–10¹⁰ pages/day; claims 10¹¹–10¹²; 10³–10⁴ QPS; jobs 10³ → 10⁴ | tracked 2×10¹²; history 1.41×10¹² rows at 180 days; 7.64×10⁹ successful fetches/day; claims 3×10¹¹; 4,000 / 10,000 req/s; 360 Agent runs + 1,000 Websets searches + 10⁶ monitors | `13_B2` §3, D1 (every value inside the §3.5 bands) |
| Latency tiers (§3.5) | "instant ≲ 0.2 s · fast ≲ 0.5 s · auto ≲ 1–2 s · deep = seconds–minutes" (pre-§3.1.1 names) | lite 0.2/0.6 s, auto 1.0/2.5 s, deep-lite 4/8 s, deep 10/30 s, p50/p99, server-side | `11_B1` §4.1; §3.1.1 renames |
| Surfaces (§3.1) | full / thin depth | C0–C3 tiers per item (SC-B1-01…38); Websets core C0 as a façade; Monitors C1; Snapshot C2; private corpora C3; Agent Monitors C2 as the public KE surface | `11_B1` §6 |
| HD-3 "entity/filters" generator | always in the union | class-conditional (the KE boundary by class) | `12_B4` D8 |
| Removal | "propagates to every derived artifact" | read-time deny set as the authority, never pinnable, fail closed, RM1/RM2 clocks; per-item non-disclosure | `14_B3` D11 |

### 9.2 Tension with agreed HDs (Q-25 check)

**No contradiction of a ruled HD was found.** The four boundary items below are confirmations, not interrupts:
1. **HD-9 boundary.** Do a fitted fusion weight or a linear probe on frozen embeddings count as "training"? B4 avoids both (exemplar kNN, rules) and treats fusion weights as parameter tuning pending a ruling (`12_B4` OQ 2; OQ-B4-2). → G1 item B15.
2. **HD-12 and lite.** HD-12 says latency tiers are compute tiers over the same served set. B2's lite plan queries T0 + T1 first and touches NVMe-resident T2 only when they under-fill (`13_B2` §4.9; RK-B2-6). The served set is unchanged, so this is consistent with HD-12's letter, but lite can miss a T2-only document. → G1 item B9 (the NVMe decision) and a K1 lite slice.
3. **HD-7 extended.** Websets runs as a compatibility façade over the Agent runtime (`11_B1` §4.6; 09_A8 F22). This strengthens HD-7's single durable runtime; it changes no wire contract. → G1 item B3.
4. **HD-10 transport.** B2 and B3 disagree on how read regions get segments (§9.3 R2). Both keep one write region. → G1 item C2.

### 9.3 Cross-note reconciliation (found in synthesis; B2 and B3 did not read each other)

| # | Inconsistency | Between | Recommended disposition |
|---|---|---|---|
| R1 | **Scope tier of the entity classes.** B4's evolution puts the KE classes (QC-05, 06, 10, 11) at C1, but B1 puts typed entities, Library pages, category routing to entity indexes and the Websets core at **C0** | `12_B4` §Failures and evolution vs `11_B1` §6 (SC-B1-06, SC-B1-09) | B1 governs tiers (it owns the scope register). B4's ordering survives as X4's internal C0 stages (S0 Search+Contents → S1 entities → S2 synthesis → S3 Agent/Websets, `11_B1` D16). Consequence for W2: the F stream (at least F1, F3, F5's entity paths) is C0 work |
| R2 | **Cross-region index transport.** B2 ships committed rows and has read regions **rebuild** segments under the same release manifest identity; B3 has read regions **replicate manifests and segments** and activate | `13_B2` D8, REQ-B2-13 vs `14_B3` D6, D14 | Both are E5 and both preserve one write region. If B2's transport is kept, B3's manifest (which lists segment ids per view) needs region-parameterised segment sets or must name logical content (input cut, doc→obs map) with per-region materialisation. G5 decides; X2 checks |
| R3 | **INV-1 vs history retention.** B3's INV-1 permits one change only, a purge. B2 expires payloads at 180 days and states INV-1 holds "until policy expiry" | `14_B3` §4 INV-1 vs `13_B2` D6, INV-1 refinement | Amend INV-1 to admit a second explicit deletion class, policy expiry: tombstoned, removal-safe, and subject to B3 D7's retention rule (payloads referenced by retained releases, pins or cursors are kept) |
| R4 | **Result-cache TTL and key.** The worksheet's `result_cache_ttl_s` is 3,600 s citing B1 D9, but B1 D9 caps the TTL at the shorter of the release's lifetime and 10 min; under B3's Δ ≈ 60 s the release lifetime is about a minute. B4 D10 keys caches on the removal epoch, while B1 D9 and B3 D11 filter against the current deny set at read time | `capacity/assumptions.csv` row `result_cache_ttl_s`; `11_B1` D9; `14_B3` D6; `12_B4` D10 | B1 D9 + B3 read-time filtering govern (do not key on the epoch, which would flush the cache at every suppression). Correct `result_cache_ttl_s` through `assumptions.csv` (REQ-B2-02) and have H2/K1 re-check the 10% hit-rate assumption (`result_cache_hit`) against the shorter window. Load impact is bounded (≤ 10% of executions) |
| R5 | **B3's numbers are not in the worksheet**: Δ, pin retention classes, KE MVCC window and base retention, deny-set size, FC-1 retention, oracle rate | `14_B3` DI-B3-12 vs `13_B2` (did not read B3) | A B2 delta (`assumptions.csv` rows) before W2 plane rows cite them, or each owning plane row (G5, F5, K3, E4) adds them under REQ-B2-16 |
| R6 | **Model-serving plane has no owner row.** §3.2.1 added the box; E3 owns batch GPU compute, H4/H5 the read-path consumers, I4 the LLM gateway; CT-016 has no owner row | ledger §E–§I; meta-plan §3.2.1 | Extend E3 to own the shared plane: write and read pools isolated (DI-B2-5), regional replication, model registry and CT-016; H1/H4/H5/F2/I4 are consumers |
| R7 | **Removal service ownership vs wave order.** B3 assigns the removal service to K3, a W3 row, but every W2 plane must enforce the deny set | `14_B3` D11 implication vs meta-plan §6.2 | Freeze CT-B3-07 and INV-4 at G1 as the contract W2 rows build against; K3 implements the service in W3 |
| R8 | **Lane naming.** B4's lane names (FL-crawl, FL-news, FL-live, FL-fetch, FL-vendor, FL-base, FL-hist) predate B3's registry (L0–L7, RM1, RM2); B3 also uses `RM-x` for read modes and `RM1/RM2` for removal lanes | `12_B4` taxonomy table vs `14_B3` D3, D5 | Adopt B3's lane ids as canonical with a B4 alias table (FL-crawl → L1i, FL-live → L3, FL-fetch → L4, FL-vendor → L2, FL-hist → none). FL-news and FL-base are B4 populations of L1i/L0, not separate lanes. Consider renaming the removal lanes (e.g. RX1/RX2) at fold |
| R9 | **Search inline contents vs entity-page clock.** B1 D10 row 19 ("serve the current published entity revision") vs B3's release-aligned `K_R` | `11_B1` D10 vs `14_B3` D4 | Already resolved by B3 (CF-B3-01): row 19 governs `/contents`; Search inline contents and joins use `K_R`. Fold the clarification into B1's table at X2 |

Also still open from stream A: meta-plan §2.3 rows and ledger theses T2/T3 state stances that HD-1/HD-2/HD-12 superseded (Y1 §4.3; 08_A6 Δ CF-A6-1).

---

## 10. The G1 decision list

The operator confirms the frame (group A), rules on the row-returned questions (group B), and accepts or redirects the reconciliations (group C). Each item carries a recommendation. Under Q-25 none is a ruled-HD contradiction.

### Group A — confirm the frame

| # | Item | Recommendation | Source |
|---|---|---|---|
| A1 | **Freeze HLD v1** (§4.1 diagram, §4.2 owners, §4.3 paths) as the frame for every W2 row | Confirm | this note |
| A2 | Adopt the invariant set **INV-1…18** (with R3's INV-1 amendment) and the six unnumbered B2/B4 proposals | Confirm; the coordinator numbers INV-B2-*/INV-B4-* | `14_B3` §4; Δ |
| A3 | Adopt the **read modes, clock registry and ten lanes + L0**, with their PROPOSED targets as design inputs | Confirm | `14_B3` D2, D3, D5 |
| A4 | Adopt the **fidelity vocabulary and cross-surface conventions** D1–D16 | Confirm | `11_B1` §1, §3 |
| A5 | Adopt the **design point** of §6 and the server-side latency targets as PROPOSED inputs | Confirm, with B6 below | `13_B2` D1; `11_B1` §4 |
| A6 | Adopt the **query taxonomy** (14 classes + facets), the cascade and additive routing as H1's starting policy | Confirm | `12_B4` D1–D4 |

### Group B — rule on the row-returned operator questions

| # | Question | Options | Recommendation | Source |
|---|---|---|---|---|
| B1 | Clone target for behaviour the documentation does not state | documented E2 · undocumented | **Documented E2**; undocumented behaviour only as `extended` where consistent (D1 is a single precedence rule) | OQ-011; `11_B1` OQ 1 |
| B2 | Brand-neutral naming | emit Exa names · emit ours with aliases | **Emit ours** (`<P>`, `{entityHost}`), accept Exa names as input aliases | `11_B1` D2; OQ-B1-07 |
| B3 | Ratify the scope tiers (SC-B1-01…38, NG1–NG5), including Websets core at C0 as a façade over Agent | as proposed · Websets at C1 | **Approve as proposed** (the alternative, Websets at C1, follows Exa steering builders to Agent) | `11_B1` §6, OQ 3; OQ-B1-08 |
| B4 | Which extended guarantees to commit to publicly | all · a subset | **All**: `Idempotency-Key` on creates, stability levels + release header, keyset/tailable cursors, published webhook retry policy, non-2xx never billed, 90-day deprecation, SSRF refusal, two response profiles | `11_B1` OQ 4; OQ-B1-09 |
| B5 | A public KE-backed surface | Agent Monitors shape (C2) · a bespoke knowledge-query API (C3) · none | **Agent Monitors at C2**; no bespoke API; the KE cursor stays internal | `11_B1` §4.15, OQ 5; OQ-B1-10 |
| B6 | Design-point load 4,000 req/s mean / 10,000 peak with the §6.2 surface mix | as proposed · other | **Accept** until K1 measures a mix; every load line is linear in `ext_req_per_s` (+17% total per doubling) | `13_B2` D1, OQ 1 |
| B7 | Crawl-history payload retention | 180 days · 365 days · other | **180 days** (≈ 6-month Snapshot window, 48.9 PB); 365 days doubles bytes for +3% cost; an external archive is a separate decision | `13_B2` D6, OQ 2 |
| B8 | KE extraction budget | ≤ 10% of docs, ≤ 1.5B model · broader | **≤ 10%, ≤ 1.5B** (≈ 274 GPUs); F2 states per-type coverage targets; broader coverage costs +17–28% total | `13_B2` D9, OQ 3 |
| B9 | Tail (T2) postings on NVMe, accepting lite-p99 risk | NVMe · RAM | **NVMe** (RAM costs +56% total); mitigate with tier-first routing, cache and head-term promotion, gated by a lite p99 slice | `13_B2` D4, OQ 5; RK-B2-6 |
| B10 | LLM token pricing basis (≈ 8×10¹¹ tokens/day) | — | **K4 prices it on the Q-30 gateway stance** with dated price lists; the worksheet already emits tokens per product | `13_B2` OQ 4; RK-B2-1 |
| B11 | Removal reach into tenants' stored job outputs | redact quoted third-party content + purge · leave outputs | **Read-time redaction of quoted content from suppressed sources, plus purge**; entity-scoped suppression hides items; tenant-authored fields untouched | `14_B3` OQ-B3-01 |
| B12 | Robots Disallow on already-indexed pages | Exa-exact (stop crawling, no de-index) · proactive suppression | **Exa-exact**; proactive suppression breaks fidelity and over-removes on transient robots errors | `14_B3` OQ-B3-02 |
| B13 | Release-pin retention (B1's 7 days costs 0.7%–35% of the hot footprint if held hot) | 7 days hot · two classes · shorter | **Two classes**: hot ≈ 15 min at tier latency; 7-day pins on a colder path with no latency guarantee | `14_B3` D4, OQ-B3-03; CF-B3-03 |
| B14 | Publish removal clocks | publish RM1/RM2 · internal only | **Internal targets** (RM1 ≤ 15 min, RM2 ≤ 30 days); publicly promise "without undue delay" plus re-fetch semantics | `14_B3` OQ-B3-04 |
| B15 | HD-9 boundary: are fitted fusion weights or linear probes "training"? | — | **Rule that fitting a handful of scalar parameters (fusion weights, thresholds) is configuration tuning, allowed**; linear probes are not needed by the D2 cascade, so defer them | `12_B4` OQ 2; OQ-B4-2 |
| B16 | Eval weighting without an Exa class mix | weighted mean on a prior · per-slice | **Per slice and worst slice**, no weighted mean, until K1 measures aggregate demand | `12_B4` OQ 1; OQ-B4-1 |
| B17 | Lexical name/alias index on the entity side (internal divergence from Exa's semantic-only entity indices) | adopt · semantic only | **Adopt** (rare-name recall, RK-B4-2); contract-compatible; low stakes, the coordinator may rule | `12_B4` D7b, open question 4 (Q-B4-4) |
| B18 | `category`: hard route vs soft hint | — | **Already disposed by B1**: first-class routing with the documented filter matrix (CF-009); confirm | `12_B4` OQ 3; `11_B1` §4.1 |
| B19 | QC-08 live state in the taxonomy with extension-tier stores | — | **Confirm**: in the taxonomy; stores at C2 (SC-B1-27) | `12_B4` open question 5 (Q-B4-5) |

*Numbering note:* B4's §Q candidates Q-B4-1…5 (its open-questions list) and its register ids OQ-B4-1…5 diverge after 3: Q-B4-4 is the entity name index and Q-B4-5 the QC-08 depth, while OQ-B4-4 is the per-class hybrid gain and OQ-B4-5 the class-exposure question (`12_B4` §Open questions vs §Register deltas). The coordinator should align them at fold.

### Group C — accept the reconciliations (§9.3) or redirect them

| # | Item | Recommendation |
|---|---|---|
| C1 | R1: entity classes are C0 per B1; B4's order becomes X4's internal C0 stages; the F stream's entity paths are C0 | Accept |
| C2 | R2: cross-region transport (rows + rebuild vs segment replication) | G5 decides; the manifest names logical content or region-parameterised segment sets; X2 checks |
| C3 | R3: INV-1 gains a second explicit deletion class, policy expiry | Accept |
| C4 | R4: result-cache TTL and key; correct `result_cache_ttl_s`; never key on the deny epoch | Accept |
| C5 | R6: the shared model-serving plane gets an owner: **extend E3** to own it (pools, isolation, regional replication, CT-016) | Accept, or name another owner |
| C6 | R7: freeze CT-B3-07 + INV-4 at G1 so W2 builds against them; K3 implements in W3 | Accept |
| C7 | R5: add B3's numbers to the worksheet before W2 rows cite them (a B2 delta or per-row REQ-B2-16 submissions) | Accept: B2 delta |
| C8 | R8: canonical lane ids from B3 with a B4 alias table | Accept |

---

## 11. Failure modes & drills

| Drill | A naïve system shows | Design response | Invariant | Source |
|---|---|---|---|---|
| Half-published release: lexical on `n+1`, vector on `n` | one doc scored on two observations | one manifest per region; per-document agreement; per-request binding | INV-11, INV-3 | FS-01 |
| Rollover during a deep request | early nodes read `n`, later `n+1` | bind at admission; hot binding window ≥ max deadline | INV-11 | FS-02 |
| Stale publisher, or a lost publish response then a retry | accidental rollback; double publish | fenced CAS, forward only; resolve by `op_id` lookup | INV-12, INV-16 | FS-03, FS-04 |
| A late old-generation embedding after a migration | old vectors activated | stored but inactive; activation fence | INV-12, INV-2 | FS-05 |
| Removal while a pin, cursor or cache entry is live; Snapshot of a removed URL | removed item resurfaces | read-time deny set on every path and every page; never pinnable | INV-4, INV-14 | FS-07, FS-09, FS-10 |
| Deny set stops replicating to one region | region serves removed content | replicas past `D_max` fail closed; page | INV-4 | FS-08 |
| Restore after a home-region failure | removed pages return | load the newest deny set before serving | INV-4 | FS-15 |
| ER merge visible in the graph, not yet in full-text | old id in one result, survivor in another | single-timestamp visibility; `t_safe` reads; candidate validation | INV-11, INV-3 | FS-11 |
| One KE backend's watermark stalls | all KE queries stall, or versions mix | `t_safe` per plan over `B_exact`: recall dip for candidate use, older-but-consistent for exact use | INV-3, INV-11 | FS-25 |
| Snapshot promoted mid-pagination | versions mixed across pages | cursor stays on its base until TTL, then `CURSOR_VERSION_EXPIRED` | INV-14, INV-8 | FS-13 |
| A client retries a timed-out `POST /agent/runs` | two billed runs | `Idempotency-Key` in the create transaction | INV-16, INV-6 | FS-18; REQ-B1-11 |
| One of ~47 shards is slow | one execution in three waits on a straggler | per-shard sub-deadlines, hedge after p95, `PARTIAL_RESULTS` | — | `13_B2` D7; REQ-B2-10 |
| Reranker fails | 503 | fall back to fused order with `PARTIAL_RESULTS` | INV-8 | `11_B1` §4.1 |
| Live-fetch storm on a slow host | request-level failures | coalescing, per-host user-fetch budgets, deadline `T`; per-URL errors only | — | `11_B1` D10 |
| Misclassified multi-intent query (~25%) | a needed generator dropped | additive routing; top-2 union; S-router regret gate | INV-B4-b | `12_B4` D3; RK-B4-1 |
| Synchronous "all companies that …" | top-10 presented as complete | non-exhaustive notice; completeness only with a recall estimate in async jobs | INV-B4-c | `12_B4` D5 |
| Monitor run cancelled by its successor | window gap or overlap | only completed runs commit a window | INV-14, INV-12 | FS-17 |
| Fetcher clock skews +1 h | its stale copy wins W1 | skew fencing (W3); `t_fetch ≤ t_accept + ε` | INV-7 | FS-23 |

---

## 12. Summary and misreadings

### 12.1 In brief (end to end)

> Exa is a search engine whose customers are programs, so we start from the contracts: ranked documents and typed entities for long queries, clean contents under a cache-age freshness policy, tiers from about 200 ms to tens of seconds, and durable agent jobs with budgets and stop reasons. We'd size it at Exa's scale: 10¹¹ served pages out of 2×10¹² tracked URLs, about 7.6 billion fetches a day, 4,000 requests a second on average and 10,000 at peak.
>
> The shape is two stacks on one shared substrate. A shared crawler writes immutable observations into a crawl history. One table platform runs streaming appends and backfills of typed derived columns: parse, extract, embed. The web-index stack selects a served set, splits it into mutually exclusive value tiers, and publishes a release manifest about every minute. The Knowledge Engine reads a change feed of every processed document, builds claims, resolves entities and answers graph, vector, text and geo queries at one safe timestamp. Feed contracts join them: documents into the KE, entity pages back into the web index.
>
> A request binds one read set at admission: one release, one KE version and the current removal epoch. It is classified without an extra model call, fans hybrid retrieval out over about 47 shards with deadlines and hedging, fuses, reranks 50 then 15 on a shared GPU plane, and hydrates exactly the observation it ranked. Agentic products own no index: one durable job runtime with reserved budgets calls search as a tool.
>
> Three rules keep it correct. Publication is a fenced, forward-only pointer move, so nothing is half visible. Removal is a small deny set checked at read time on every path and never pinned. Effects are exactly-once over at-least-once delivery. Memory is set by bytes per document per tier, about 46 TB of RAM per replica, and the biggest costs are the serving fleet, claim extraction and rerank GPUs, with LLM tokens probably above all.

*Sources:* contracts `11_B1` Verdict, §4; numbers `13_B2` §3, §4.7, §4.12; shape HD-1, HD-2, HD-12, `14_B3` D6, D8, D9; read path `14_B3` D4, D7, `12_B4` D2, `13_B2` D5, D7; rules `14_B3` D6, D11, D12.

### 12.2 The longer version

**Requirements and contracts.** The customer is a program, so the contract is about predictability (`11_B1` §7).
- Tiers are capability profiles: lite is cache-only and rejects what it can't honour with a 400.
- Freshness is a per-request policy (`maxAgeHours`) with live fetch, and every date names its clock.
- Every degradation is disclosed: warnings for the developer, notices for the model, per-URL statuses inside a 200; non-2xx is never billed.
- Async work is one durable job model with reserved budgets, typed stop reasons, stop vs cancel, replayable events and idempotent creation.
- Entities are addressable documents whose ids survive merges.

**The numbers that choose the design** (`13_B2` §9).
- Three populations, never ratioed: 10¹¹ served, 2×10¹² tracked, 1.4×10¹² history rows.
- A daily refresh of everything would need 1.45M fetches/s, so refresh is a value-tiered portfolio sweeping the set every ~13 days.
- Rendering is 12% of fetches but half the bytes and 166 nodes.
- 46 TB of RAM per replica only because codes stay in RAM and tail postings go to NVMe; all postings in RAM would be ~100 TB.
- 4,000 requests become 4,176 executions; 47 shards means 63% of executions have all shards on time.
- Claim extraction is the largest GPU line; a full re-embed is 181k GPU-hours, so model changes are dual-write backfills.

**The shape** (§4.1).
- Shared: acquisition with two fetch identities, an immutable observation layer, one table substrate.
- Web index: corpus selection → value tiers T0/T1/T2 → a manifest every minute → serving replicas, plus a warm content store.
- Knowledge Engine: FC-1 change feed → claims, ER, truth at one commit timestamp → a query engine over graph, vectors, text, time-series and geo, plus FC-2 entity pages back into the web index.
- A shared GPU plane (write and read pools), an agentic layer that owns no index, and cross-cutting removal, evaluation and observability planes.

**The read path and routing** (§4.3, §8).
- Bind the read set at admission.
- Classify with a cascade: explicit parameters, regex detectors, kNN on the query embedding already computed, an LLM only in deep tiers.
- Route additively: the lexical and dense baseline is always present; classes add KE, geo, live or version generators.
- Fuse, rerank 50 → 15 → 10 from the content store, hydrate the indexed observation, attach entities at the release's KE cut.
- "All companies that …" goes to a durable job with per-criterion verification and a recall estimate, never a top-10.

**Write path, consistency and freshness** (§7).
- Observation commit with an outbox → change-gated derivation → a release built from a cut with per-document agreement, published by fenced CAS, activated per region. L1i ≤ 5 min p50.
- The KE reads at `t_safe`, the minimum watermark of the exact backends, and validates recall candidates at that timestamp. L6 ≈ seconds.
- No global release: the read-set token pins both stacks when reproducibility matters.
- Removal is a read-time deny set: RM1 ≤ 15 min, purge ≤ 30 days, replicas fail closed when stale.

**Failures, trade-offs, evolution.**
- Drills: half-published release, rollover mid-request, zombie publisher, resurrection after restore, a stalled KE backend, a retried job create (§11).
- Trade-offs: release alignment means Search's entity value can trail Contents by L7; NVMe tail postings risk the lite p99; 7-day pins live on a cold path.
- Evolution: v0 on one host; C0 staged Search+Contents → entities → synthesis → Agent/Websets; C1 Monitors, Places, MCP; C2 Snapshot, residency, live verticals, Agent Monitors; C3 private corpora and write-back.

### 12.3 *(omitted from the public edition)*

### 12.4 Misreadings to avoid

1. "Exa is deterministic", "`fast` is just `lite`", "additive fields are always safe" (`11_B1` §7; F5, F12, F13).
2. "Exa uses snapshot isolation" or "Exa has a delta index": both unknown (`14_B3` §6; 01_A7 F19).
3. "Kafka gives exactly-once": only with cooperating sinks. "Iceberg time travel is fine for history": it ignores later removals (`14_B3` F2, F3).
4. Quoting Exa's tier latencies as p99 targets (CF-012, CF-014; REQ-A4-10).
5. Treating requests as executions, or ratioing served pages against tracked URLs (`13_B2` §3; REQ-A7-05).
6. "One embedding index for everything" (LIMIT; rare names; filters; enumeration) (`12_B4` F4, D8).
7. Letting a class *remove* a baseline generator, or answering an enumeration from a synchronous top-10 (`12_B4` D3, D5).
8. A pin that resurrects removed content: removal is never pinnable (`14_B3` D4, D11).

---

## 13. Open questions & risks

### 13.1 Open questions (non-operator; for plane rows)

| Id | Question | Resolver |
|---|---|---|
| OQ-B1-01 | whether strict third-party clients keep `compat` as the wire default | X2 |
| OQ-B1-02 | webhook retry numbers (10 s timeout, 1 min … 12 h, ~21 h horizon PROPOSED) | I4, J1 |
| OQ-B1-04 | Monitors: re-delivery of a materially changed page, and its signature threshold | I3 |
| OQ-B1-06 | cost of `includeText`/`excludeText` at the lite budget | H1 |
| OQ-B2-6 / OQ-B2-7 | unread prices (NAT, egress proxy, monitoring fees, EU deltas); unmeasured per-stage costs (parse CPU, shard CPU, render memory, MFU, attempts per success) | K4; C4, C5, D1, G1, G3, E3 |
| OQ-B3-05 | KE commit clock: oracle vs hybrid logical clock; oracle HA | F5 |
| OQ-B3-06 | `D_max` and the fail-closed blast radius | K2, K3 |
| OQ-B3-07 | required vs optional views per tier | G5, H1 |
| OQ-B3-08 | a per-tenant opt-in eval response log (C2) | K1 |
| OQ-B4-4 / OQ-B4-5 | is the per-class hybrid gain as hypothesised with off-the-shelf models; should the inferred class be exposed (default: internal and traced only) | K1, H3; B1 |
| OQ-001, OQ-003, OQ-004 | KE substrate; what partitions Exa's value tiers; whether Exa has a delta index (all lens-only now) | watch |
| OQ-010, OQ-016, OQ-027 | entity-id stability across releases; Exa's latency measurement points; cross-URL dedup | F-stream design; delta round; D3/C2 |

Resolved by this stream: OQ-012 (strict `0`), OQ-013 (clock table), OQ-B1-03 (`releaseId` = read-set token), OQ-B1-05 (entity-local date), 08_A6 OQ 1 (no global cut); OQ-016 partly (our measurement point is fixed). Register lag: OQ-014, OQ-015, OQ-018, OQ-022 are ruled in §Q but `open` in the register (Y1 §9).

### 13.2 Risks

| Id | Risk | Mitigation | Owner |
|---|---|---|---|
| RK-B2-1 | LLM tokens (≈ 8×10¹¹/day, unpriced) dominate cost | K4 prices `tok_*`; per-effort budgets and Websets concurrency limits | K4, I4 |
| RK-B2-2 / RK-004 | off-the-shelf 1024-bit codes and models lose recall vs Exa's trained models (Q-31) | rescoring (INV-B2-c), over-fetch, a 2-bit fallback, K1 slice gates | G2, G3, K1 |
| RK-B2-3 | the example light cross-encoder is English-only | a multilingual light model; language slices | H4, H5 |
| RK-B2-4 | E5 per-stage costs and MFU off by ~2× | measurements replace them (REQ-B2-16) | C4, C5, D1, E3, G1, G3 |
| RK-B2-6 | NVMe-resident T2 pushes the lite p99 past 600 ms | tier-first routing, cache, head-term promotion, lite p99 gate | G1, H1, H2 |
| RK-B2-8 | the real mix is deep- or job-heavy, multiplying executions | per-class buckets; K1 measures | J1, H2, K1 |
| RK-B3-01 | pin retention memory at Exa scale | two retention classes (B13) | B2, G5 |
| RK-B3-02 | fail-closed reduces availability under partitions | small, cheaply replicated deny set; `D_max` tuning; drills | K2 |
| RK-B3-03 | the KE commit-timestamp service is a choke point | batching (~10× headroom); leased HA oracle | F5 |
| RK-B3-05 | Δ = 60 s means 1,440 manifests/day/region | small immutable manifests; incremental segment fetch | G5 |
| RK-B3-06 | read-set threading through every DAG node and job step is easy to break | H2 lint + trace audit (REQ-B3-06) | H2 |
| RK-B4-1 / RK-B4-3 | misclassification on multi-intent queries; semantic-cache false hits on time-sensitive classes | additive routing + S-router regret; per-class cache enablement with freshness keys | H1, H2 |
| RK-B4-2 | rare-name entity lookup fails on dense-only entity indexes | lexical name/alias index (B17) | F5, G1 |
| RK-B4-4 | the eval mix is not representative | per-slice and worst-slice reporting; demand-seeded sets | K1 |
| RK-B1-01 / RK-B1-05 | profiles drift; C0 too large for the first ladder stages | one internal model with serialisation filters; X4 stages C0 internally | X2, X4 |
| RK-002 / RK-B1-03 | Exa contract churn after the 2026-11-29 pin | Q-20 delta round before O1 | coordinator |
| (new, this note) | B2/B3 cross-reading gaps (§9.3 R2–R5) leak into W2 notes as conflicting numbers or protocols | resolve C2–C7 at G1, before W2 cites them | coordinator, X2 |

---

## 14. REQ index (every REQ emitted by stream B, with a proposed spec-Part target)

Stream B emitted **137 REQs**: REQ-B1-01…64, REQ-B2-01…17, REQ-B3-01…36, REQ-B4-01…20. Y2 emits none (no new facts). Targets are this synthesis's E5 mapping onto meta-plan §7's Parts; O1 ratifies them.

| REQ ids | Topic | Proposed Part |
|---|---|---|
| REQ-B1-01, 02, 03, 04, 61, 62 | clone target, naming, response profiles, wire compatibility, unknown-field policy, no leaked fields | I, XI |
| REQ-B1-05, 06, 07 | error registry, field-naming validation errors, request id | I, XI |
| REQ-B1-08, 09 | cost estimates, metering events, billing rules | XI, XII |
| REQ-B1-10, 57 | admission control; content-policy refusal hook | XI |
| REQ-B1-11, 12 | `Idempotency-Key`; terminal-state rules and retry classes | I, X |
| REQ-B1-13, 14, 15 | ranking stability, release header and binding, result cache | III, IX |
| REQ-B1-16, 17, 18, 19 | freshness state machine, clock annotations, lanes per surface, live fetch and coalescing | I, III, IV |
| REQ-B1-20, 21 | list envelope and cursors; tailable items | I |
| REQ-B1-22, 23, 24, 25, 26, 27 | canonical job model, operations, budgets, event log and SSE, webhooks, schedules | X |
| REQ-B1-28, 29 | entity payload and identity; documented entity union | VII, I |
| REQ-B1-30, 31, 32 | lifecycle and deprecation, alias dispositions, beta tokens | I, XI |
| REQ-B1-33 | warnings and notices registry | I, IX |
| REQ-B1-34, 35, 36, 37, 38 | Search tier table, deadlines, category matrix, synthesis contract, deep-loop budgets | IX, X |
| REQ-B1-39, 40, 41 | Contents contract, SSRF guard, highlights | IV, V, IX |
| REQ-B1-42 | Find Similar (C1) | IX |
| REQ-B1-43, 44, 45 | Answer; Agent; Connect (C2) | X |
| REQ-B1-46, 47, 48 | Websets; imports (C1); Monitors (C1) | X |
| REQ-B1-49 | removed endpoints and the code-context recipe | I, X |
| REQ-B1-50 | Snapshot (C2) | VI, VIII |
| REQ-B1-51 | vertical view-shape declarations | VII, IX |
| REQ-B1-52, 53, 63 | MCP adapter, SDKs, SDK content default and MCP `agent_run` | XI |
| REQ-B1-54, 55, 56 | keys, ZDR (C1), residency (C2) | XI, XII |
| REQ-B1-58 | Batch (C2) | X |
| REQ-B1-59 | scope tiers are binding | I, XV |
| REQ-B1-60 | SSE keep-alive; first Agent event carries the run id | I, X |
| REQ-B1-64 | Agent Monitors (C2) | VII, X |
| REQ-B2-01, 02, 16 | worksheet ids on every figure; the worksheet as the single source; measurements via `assumptions.csv` | II, App. H |
| REQ-B2-03 | crawl-history retention and byte budget | VI |
| REQ-B2-04, 05, 06 | per-tier byte budgets; rescoring; cascade depth | VIII, IX |
| REQ-B2-07 | render budget | IV |
| REQ-B2-08 | change-gated re-embedding and re-extraction | VI |
| REQ-B2-09, 10 | replica floors; per-shard deadlines and hedging | VIII, IX |
| REQ-B2-11 | KE extraction budget | VII |
| REQ-B2-12 | content-store cache | VIII |
| REQ-B2-13 | cross-region replication (see §9.3 R2) | VIII, XII |
| REQ-B2-14 | server-side latency measurement and allocations | II, IX |
| REQ-B2-15 | K4 prices LLM tokens | XII |
| REQ-B2-17 | *(omitted from the public edition)* | — |
| REQ-B3-01, 02 | 128-bit URL key; logical keys across versions | III, IV, VI |
| REQ-B3-03, 04 | clock registry; lane metrics | III, XII |
| REQ-B3-05, 06, 07, 08, 09 | read-set token, binding, guarantee matrix as tests, release-aligned joins, pins (C2) | III, IX |
| REQ-B3-10, 11, 12, 13 | web publication P1–P7, per-document agreement, tier exclusivity, rollback | VIII |
| REQ-B3-14 | hydration from the indexed observation | IX |
| REQ-B3-15 | observation commit and head CAS | IV, VI |
| REQ-B3-16, 17, 18 | KE commit, `t_safe`, promotion, MVCC window | VII |
| REQ-B3-19, 20, 21, 22 | FC-1, FC-2, FC-3, view-shape consistency fields | VI, VII |
| REQ-B3-23, 24, 25 | KE cursor, change-feed cursors, Monitor window | VII, X |
| REQ-B3-26, 27, 28, 29, 30 | suppression and reach, fail closed, removal clocks and purge, robots, non-disclosure | III, XII |
| REQ-B3-31, 32, 33 | effect keys and outbox, fencing, schedule-independence harness | III, VI, XV |
| REQ-B3-34 | job-store read-your-writes | X |
| REQ-B3-35 | historical trichotomy, no response log | III, XII |
| REQ-B3-36 | regions: scoped tokens, failover | XII |
| REQ-B4-01, 02, 03, 04, 05, 06 | classification record, explicit overrides, no relaxed hard constraints, baseline generators, no extra model call, nothing trained | IX |
| REQ-B4-07, 08, 09 | relaxation notice, non-exhaustive notice, typed predicates via the KE | IX, VII |
| REQ-B4-10, 11, 12 | hybrid ablation per slice, failure-cost orders, per-slice release gates | XII |
| REQ-B4-13 | time-facet kinds with named clocks | IX, III |
| REQ-B4-14, 15, 16, 17 | no default spell-correct, caches, class-gated rewriting, `objective` channel | IX |
| REQ-B4-18 | selectivity-aware filter strategy | VIII, IX |
| REQ-B4-19 | document similarity (QC-12) | IX |
| REQ-B4-20 | ZDR-safe demand aggregates | IV, XII |

**Register deltas for this synthesis:** none. Y2 introduces no facts. Its reconciliations (§9.3) and decision items (§10) go to the coordinator and the operator at G1.
