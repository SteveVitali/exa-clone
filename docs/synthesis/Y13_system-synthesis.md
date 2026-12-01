# Y13 — System synthesis (L3): HLD v2, the invariant set and the contract map, carried into G2

**Stream:** Y (L3 system synthesis; whole system; the primary input to O2 for spec Parts 0–XV)
**Ledger row:** Y13 (synthesises the L2 syntheses Y1–Y11 (Y12 is omitted from the public edition), the convergence notes X1–X4, ADR-001…ADR-073 and the registers; carries HLD v2, the invariant set and the contract map into G2)
**Amended:** 2026-11-30 under Q-43(b): the Q-41(b) ruling line, one §9.1 bullet and §10 item H5 are withdrawn.
**Written:** 2026-11-30 (`date -u` at writing: 2026-11-30T09:04:19Z)
**Author:** claude-opus-5-5 (system-synthesis worker, common brief v3, YSTREAM brief adapted to the whole system; W4 under Q-25, xhigh per Q-24)
**Mode:** living until G2 closes, then frozen (`docs/synthesis/README.md`). A later round supersedes it with a new version.
**Depends on:** `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, the frozen frame, Q-38); `Y1`, `Y3`…`Y11`; `docs/design/58_X1_end-to-end-walkthroughs.md` (with `58_X1_walkthroughs/X1a…X1e`, read through X1 and the X2 cluster files); `docs/design/59_X2_contract-reconciliation.md` (§2 register, §4 invariants, §5 ADR index, §6 G2 items, §7 the HLD v2 change list); `docs/design/60_X3_stack-and-build-vs-buy.md`; `docs/design/61_X4_build-ladder-and-testing.md`; `docs/adr/ADR-001…ADR-073` (Decision sections of those this file cites); `55_K4` §1 (the cost reconciliation); `01_A7` findings index; registers snapshot 2026-11-30 (contracts CT-001…CT-389, invariants INV-1…INV-203, conflicts to CF-237, open questions to OQ-447, risks to RK-281, design inputs to DI-498); ledger §Q (Q-7, Q-21, Q-25, Q-26, Q-37, Q-38, Q-39, Q-40, Q-41) and the HD-1…HD-12 rulings; meta-plan §7 (spec skeleton) and §8 (gates).
**Confidence overall:** high for shape, ownership and the change list: each is a mechanical merge of X2's tables with the ADR it names, and every HLD v2 line below maps to an ADR (REQ-X2-90). Medium for numbers: worksheet v2 (ADR-054) has **not** been regenerated, so every contested line carries the worksheet v1 value with the K4 and X2 corrections beside it (Q-41(c)), and every figure stays E5 until v0 measures it. Medium for the X3/X4 portion: those notes landed after X2 and outside its end-to-end pass, and this synthesis found three seams between them (§13.3).

**Rulings applied:** Q-38 (HLD v1 is the frozen frame; it changes only through ADRs, so §5 maps every change to one); Q-39 (a) robots precedence is never more permissive than `*` (ADR-003), (b) a leaked data-plane key is clamped at once and revoked at 1 h (ADR-040), (c) the T2 dense recall floor is 0.90 under K1's per-slice gates (ADR-014), (d) `product` entities stay out of the design-point KE hot set (ADR-030); Q-41 (a) *(omitted from the public edition)*, (b) superseded by Q-43(b), (c) worksheet values lead with K4's reconciled values beside them, (e) Q-37 remnants neutralised, (f) the nine working defaults stand as ADRs for G2; Q-7 (language-neutral everywhere except §9.1, which reports X3's ruling); Q-21 (system shape follows Exa's likely architecture, internals first-principles); Q-26 (G2 is non-blocking; drafting proceeds on the defaults in §10); Q-37 and Q-40 (evidence scope and path hygiene).

> **No new facts.** This file restates notes, ADRs and registers only. Every statement cites a note finding or decision (`13_B2` §4.7, `55_K4` §1.4), an ADR (`ADR-032` item 1), an X2 section (`59_X2` §7.3), a capacity id (`` `attempts_per_day` ``) or a register id (`CT-`, `INV-`, `CF-`, `OQ-`, `RK-`, `DI-`, `IP-`, `CL-`). A line that combines numbers from two sources says "synthesis arithmetic". Where two sources disagree, both are given with their ids, and the disagreement is listed in §13.3 for the coordinator. Technologies appear only in §9.1, which reports `60_X3`.

---

## Verdict

1. **HLD v2 is HLD v1's shape with one stated exception and every internal seam owned.** No convergence note contradicts a ruled HD or §Q entry (`58_X1` Verdict 1; `59_X2` Verdict 5). The only change to the frame text is HD-10's single exception: removal state is held by a cross-region quorum (ADR-048 §8). Every other change is inside an existing box or on an existing arrow (§5).
2. **The system is two serving stacks on one shared substrate.** A shared crawl writes immutable observations. One table and dataflow substrate runs streaming appends and backfills. The web-index stack publishes a fenced release about every 60 s. The Knowledge Engine (KE) reads every processed document through FC-1, commits at one timestamp and serves typed queries at `t_safe(scope)`. Its entity pages come back into the web index through a renderer that the web-index stack owns (ADR-026, CT-378). A shared GPU model plane serves both, agentic products own no index, and removal, evaluation, observability and cost span every box (§4.1).
3. **Three paths carry the design** (§4.4). The **write path** runs observation → derivation → selection → embedding → release, plus FC-1 → claims → resolution → truth → FC-2 → renderer. The **read path** checks a result cache, binds one read set per (release, model set), and only then classifies and plans. The **agentic path** runs durable jobs with two ledgers, spend leased in chunks from the gateway, and one cancel fence.
4. **The invariant set is INV-1…INV-203** (§6). X2 checked INV-1…INV-193 end to end:
   - 91 hold as written, 101 hold once a named ADR lands (99 plus the new INV-192 and INV-193), and **INV-191 fails today** until worksheet v2 pins the price book (ADR-054, ADR-055);
   - INV-140 is merged into INV-58 (b), and INV-182 into INV-180 (ADR-070; ADR-048 §7);
   - X3 and X4 add INV-194…INV-203, which are `proposed` and outside X2's pass.
5. **The contract map has 389 rows with exactly one owner each** (§7): CT-001…CT-379 from X2 under ADR-069's rule, plus CT-380 (X3) and CT-381…CT-389 (X4). Seven superseded or alias rows resolve to a successor. The register and X2's owner column agree on all 379 X2 rows (checked in this synthesis).
6. **The numbers are dual-valued until worksheet v2 lands** (§8). Infrastructure is $8.25M/month at list excluding LLM on worksheet v1 and ≈ $8.68M reconciled (`55_K4` §1.4). LLM tokens are ≈ $2.54M/month on price-feasible routing, so total COGS is ≈ $11.2M list and ≈ $6.9M committed (`55_K4` §1.3). X2's ADRs then move several lines that no total yet includes: the KE hot set (−$185k gross), the read pool (≈ 301–302 GPUs), the KV fleet (≈ 24 nodes) and the token line (−3%). RK-256 has materialised.
7. **X3 recommends building the engines and buying the commodities, and X4 stages C0 as S0 → S1 → S2 → S3** (§9). Under X3, every custom engine has an oracle mode, and each bought stateful component sits behind an adapter with a conformance suite (`60_X3` D1, D4, D9, D15). X4's ladder has ten stages on two tracks. In it, a hook is real only if a nightly simulation runs it at N ≥ 2, merge is gated by determinism, and activation is gated by evaluation (`61_X4` Verdict 1–6).
8. **G2 has 66 items, none blocking** (§10): X2's 56 (9 working defaults, 3 interpretations or low-stakes ratifications, 24 decisions, 4 counsel readings, 14 confirmations, 1 probe grant, 1 informational), X3's 5 and X4's 5. Each has a recommended default, and drafting proceeds on them (Q-26). The items most worth the operator's eye are HD-10's text (A1), the stack (H1), Q-15 (I1) and the live-crawl authorisation (I2).
9. **Three seams remain for the coordinator** (§13.3):
   - X3's prototype-path stage labels predate X4's ladder (X3's "S4 scale-out" is X4's S8);
   - X3 sizes the crawl-state KV on ADR-007's 121.9 TB per copy, where ADR-071 says ≈ 159.7 TB;
   - two of X4's `[X3-…]` marks (the build tool and the LLM providers) have no X3 decision (OQ-445).

   None of them changes a ruling.

---

## 1. Scope & inputs

**Rows covered:** the whole system. Y13 reads the L2 syntheses (Y1 ground truth; Y2 contracts and HLD v1; Y3 acquisition; Y4 processing; Y5 data platform; Y6 Knowledge Engine; Y7 indexing; Y8 retrieval and serving; Y9 agentic; Y10 platform shell; Y11 cross-cutting; Y12 *(omitted from the public edition)*) and the four W4 convergence notes. It opens individual notes and ADRs only for the sections it cites.

| Input | What this synthesis takes from it |
|---|---|
| `Y2` §4–§8, §12 | HLD v1: shape, component register, hop tables R1–R9, W1–W7, O1–O9 and E1–E8, product contracts, numbers, consistency model, routing, the summaries |
| `Y1` §2.2, §3.3; `01_A7` F1–F22 | Exa's disclosed shape and the unknowns (§3) |
| `Y3`…`Y11` §2, §4, §6, §10 | per-plane state of the art, decisions, numbers and REQ targets (§2, §14) |
| `Y12` | *(omitted from the public edition)* |
| `58_X1` Verdict, §2, §3 | the five walks; the 65 gap items X1-G-01…65; INV-4 as the most exposed invariant |
| `59_X2` Verdict, §2, §4, §5, §6, §7 | the 379-row register, invariant verdicts, ADR index, G2 batch and the HLD v2 change list |
| `60_X3` Verdict, §5.2, D1–D16 | stack, build-vs-buy matrix, prototype path, q-candidates (OQ-433…437) |
| `61_X4` Verdict, §5.1–§5.12, D1–D12 | ladder, tiers, hooks, test pyramid, golden corpora, decompose-spec handle, q-candidates (OQ-440…444) |
| ADR-001…ADR-073 | the Decision sections cited per line (all `Proposed`, Ticket X2) |
| registers | CT-001…CT-389, INV-1…INV-203, CF-233…CF-237 (X4), OQ-433…OQ-447 (X3, X4), RK-249…RK-281 |

**What is missing, stated once.**
- **Worksheet v2 (ADR-054) has not run.** `docs/design/capacity/` is unchanged since G1, so every capacity line in §8 follows ADR-054 §7's presentation rule (worksheet v1 first, reconciled values beside it). `59_X2` Open question 1 named the regeneration as the coordinator's unit before Y13, and RK-256 named this risk.
- **X3 and X4 were not reconciled against each other or against X2.** They ran in parallel after X2 (Q-26). X4 marks every technology step `[X3-…]` (`61_X4` §0.3), and X3 uses an older stage vocabulary for its prototype path (`60_X3` D15). §9.3 aligns them by mapping existing decisions, and §13.3 lists the residue.

---

## 2. State of the art (whole system, independent of Exa)

The system is a composition of eight problem families. Each L2 synthesis gives the domain's own state of the art. This table keeps only what shapes the composition.

| Problem family | Mechanism families and the canonical trade-off | Classic failure at the composition level | Where (state of the art) |
|---|---|---|---|
| API contracts for programs | closed schemas make additive fields breaking, so versioned profiles or opt-in extensions; idempotency keys and opaque, parameter-bound continuation tokens; at-least-once webhooks with stable event ids | a silent default change that a strict client cannot see | `Y2` §2.1 (`11_B1` F8, F13; `14_B3` F7) |
| Crawling at web scale | value-weighted refresh (a daily full refresh is unaffordable); per-host politeness with fenced egress; rendering as a scarce budget; on-demand fetch with coalescing | crawl traps, politeness violations, stale content served as fresh | `Y3` §2 |
| Document processing | page-type-routed extraction, near-duplicate clustering, corpus selection before expensive work | an extractor regression silently stripping bodies | `Y4` §2 |
| Incremental data platforms | table-centric truth with keyed, versioned derivations; streaming appends and backfills on one engine; outbox and change feeds; at-least-once delivery with exactly-once *effects* | duplicate effects under retry; resurrection of removed data after replay or restore | `Y5` §2; `Y2` §2.3 (`14_B3` F2–F5) |
| Knowledge graphs from the web | claims with provenance → reversible entity resolution → truth discovery → bitemporal entity revisions; multi-backend query engines read at one safe timestamp | a merge bridge that fuses two entities; copies counted as independent witnesses | `Y6` §2 |
| Indexing | inverted and vector indexes per value tier; quantised codes in RAM with rescoring; filtered ANN degrading with selectivity; atomic manifest publication | a torn read across two indexes built from different cuts | `Y7` §2; `Y2` §2.2 |
| Retrieval and serving | hybrid generation (BM25 is a robust zero-shot baseline; single vectors cannot represent every top-k set), fusion, multi-stage rerank; scatter-gather with per-shard deadlines and hedging (0.99ⁿ) | tail amplification under fan-out; a misclassification that drops a needed generator | `Y8` §2; `Y2` §2.4 (`12_B4` F4) |
| Agentic products | durable workflows with budgets reserved before spend; grounding verification; enumeration scored on completeness (where every current system does badly) | a retried create that bills twice; an unsupported statement delivered as fact | `Y9` §2; `12_B4` F7 |
| Shell, evaluation, reliability, compliance, cost | key lifecycle and admission; per-slice evaluation as a release gate; consensus with fencing; removal as a read-time deny set; activity-based unit costing | a removal that one copy never sees; a cost line nobody owns | `Y10` §2; `Y11` §2 |

**The whole-system lesson the families share.** Correctness comes from a few composable disciplines, not from one global transaction (`14_B3` Verdict; `Y2` §7):
- immutable inputs;
- keyed, versioned derivations;
- explicit, fenced, forward-only publication per stack;
- one read set bound per request;
- read-time removal;
- idempotent effects over at-least-once delivery.

X1 tested exactly this composition and found that it holds in shape. What it did not cover were the edges nobody owned (`58_X1` F1, F3).

---

## 3. Exa's position (evidence-labelled, dated; as of 2026-11-29, Q-20)

- **Disclosed shape (E1).** Exa discloses one three-part backbone (crawl → process → serve) with agentic products layered on top (`Y1` §2.2; CL-036). Its parts:
  - a shared crawl;
  - a data platform with one engine for streaming ingestion and backfills, where queues carry pointers and tables hold state (`01_A7` F15);
  - value-partitioned, mutually exclusive serving indexes, a content cache read from object storage, and a crawl-history table (`01_A7` F20);
  - memory-resident compressed retrieval structures (`01_A7` F21);
  - a typed request DAG, and rerankers that choose about 10 of about 50 finalists, reading their content from the content cache (CL-045, CL-037);
  - an EU read replica that refuses rather than fails over (`Y1` §2.2; CL-013, CL-030, CL-041).
- **The Knowledge Engine (E3 only).** A separately named, greenfield team and system with construction pipelines and a multi-backend query engine (graph, vector, full-text, time-series, geo) appears in role text only (`01_A7` F1–F3; CL-001, CL-003, CL-046). Whether it is in production is unclear (`01_A7` F5).
- **Verticals (E1, E2).** Today's verticals are separate pipelines that predate the KE: people, company, publications, places, flights and podcasts. All of them surface as documents in one search surface (`01_A7` F7–F12). Q-22 rules that our clone builds the **target** state, in which the KE produces the entity verticals.
- **What is unknown, never "absent"** (`Y1` §3.3):
  - the KE's data-platform substrate (CF-001);
  - what partitions the value tiers (OQ-003);
  - whether a fresh or delta index exists (OQ-004; `01_A7` F19);
  - the crawl-state store product (CF-002);
  - crawler internals;
  - the cross-URL near-duplicate mechanism;
  - how agentic jobs are isolated from serving;
  - agent write-back.
- **Scale anchors (E1).** About 10¹¹ served pages, 2×10¹² tracked URLs, ≈ 700B crawl-history rows, a 10¹⁰ pages/day pipeline target, and ≈ 770 req/s on average (`Y2` §3; `13_B2` §8). ADR-054 rule 2 keeps each anchor as its own dated row that is never ratioed against another.
- **Fidelity rule.** Q-21 makes our *shape* follow this reading (HD-1, HD-2, HD-12). Our *internals* are first-principles, and Exa's specific mechanisms appear only in non-normative reference-product notes (Q-5, Q-14).

---

## 4. HLD v2

### 4.1 The system diagram (compact version)

Each box names its owning ledger rows, and each arrow carries the contract ids of §7. Read top-down for the read path and bottom-up for the write path. The cross-cutting planes at the bottom span every box. Changes from HLD v1 carry their ADR. §5 lists every change, and nothing else differs from `Y2` §4.1. PROPOSED values (Δ ≈ 60 s, MVCC ≈ 1 h, bases 7 days, extraction ≤ 10%) remain design inputs that plane rows may tune without reopening the shape (`Y2` §4.1).

```
  CLIENTS: agents · SDKs (CT-051) · MCP adapter (CT-050, CT-296) · webhook receivers (CT-060)
   ▼ CT-027 /search · CT-029 /contents · CT-030 /findSimilar (C1) · CT-031 /answer · CT-032 /agent/runs · CT-033 /websets
     CT-036/CT-037 monitors (C1) · CT-054 batch (C2) · CT-025 agent monitors (C2) · CT-038 Snapshot (C2) · CT-055 → 410
   ▲ CT-065 read-set token · CT-041 errors · CT-048 warnings + notices · CT-046 lists · CT-047 job events · CT-043 costs
┌─ GATEWAY & PLATFORM SHELL [J1 J2] (thin, Q-4) · edge order ADR-041 §3 ─────────────────────────────────────────────────┐
│ S0 request id → S0a geo-block → S1 route (410) → S2 overload gate (sheds once, on H2's admission signal CT-226) →      │
│ S3a/S3 key + deny channel → S4 team standing, key region → S5 parse, profile, data class → S6–S11 admission (GCRA      │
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
│ R4 ≈ 47 shard RPCs · deadlines · hedge · PARTIAL_RESULTS │ CT-029   │    min(ceiling, key budget, team available),   │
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
│ serving directory CT-327    │  │ (Snapshot, C2)            │  │ hot: C0–C2, 8 per replica │  │                         │
│ T2 RAM ≈ 98.1%, alarm 99%   │  │                           │  │ warm: product (NVMe)      │  │                         │
└─────────────────────────────┘  └───────────────────────────┘  └───────────────────────────┘  └─────────────────────────┘
    ▲ CT-066 publish P1–P7 · CT-075 activation · segments replicated to regions (ADR-015)  ▲ CT-069 FC-2 · CT-207/208 FC-4
┌─ SHARED MODEL-SERVING PLANE, GPU [E3, Q-38 C5] · gateway CT-016 · model sets CT-144 · off-the-shelf only (HD-9) ───────┐
│ class register: origin (fresh > refresh > discovery > dual-write > repair > backfill > shadow) × resource stage        │
│ (embed · extract · classify · doc-model · resolve); fitted scalars are configuration, never weights (ADR-019, ADR-060) │
│ read pool (primary + EU): Q 6 · H 166 · L ≈ 90–91 · V ≈ 37 · archive 2 = ≈ 301–302 GPUs ◀── H1 · H4 · H5 · I1          │
│ write pool, home region: EMB ≈ 221 · EXT ≈ 302 · CLS ≈ 17 → ≈ 540 provisioned at C0 ◀── D · E · F · G2 (bulk)          │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
┌─ WEB-INDEX BUILD & PUBLICATION [D3 G1–G5] ───────────────┐  ┌─ KNOWLEDGE ENGINE CONSTRUCTION [F1–F4, F5 commit, F6] ───┐
│ D3 selection on the streaming lane (CT-122), dedup,      │  │ F2 claim extraction (selective) + vendor ingest          │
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
│ crawl history (1.41×10¹² rows; 180-day payloads, cold after 30 d) · vendor delivery manifests · live-feed event logs   │
│ P-OBS: create-only pack record (or a pointer observation on head-digest equality) → metadata in one fenced shard       │
│ commit whose version log is the outbox → ack (ADR-001 D3) · a render is its own observation · SHA-256 of decoded body  │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
    ▲ crawler observations   ▲ C6 write-back: 8-condition predicate, home-region execution, ZDR writes nothing (ADR-002)
┌─ ACQUISITION, shared [C1–C6] ──────────────────────────────────────────────────────────────────────────────────────────┐
│ C1 frontier (2×10¹² tracked URLs; drops entity-host URLs, ADR-073 §1) · C2 refresh portfolio; tier periods = envelopes │
│ C3 politeness: robots never more permissive than `*` (Q-39(a), ADR-003) · C4 fetch fleet (9.55→9.93×10⁹ attempts/d)    │
│ C5 render fleet (12% of fetches) · C6 user-fetch identity (HD-11): live fetch; maxAgeHours 0 ⇒ t_fetch ≥ t_req − 60 s  │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
    ▲ web · sitemaps/feeds    ▲ vendor datasets, APIs    ▲ live feeds (flight-like)    partner DBs → Agent tools only (C2)
  SOURCES

┌─ CROSS-CUTTING PLANES (span every box above) ──────────────────────────────────────────────────────────────────────────┐
│ K3 removal service: state in a cross-region quorum (2 home + 2 EU voters + witness); heartbeat is the freshness proof  │
│    (ADR-048) · CT-071 deny epoch ──▶ every enforcement point, before top-k and at hydration · field-level filter on    │
│    CT-378 support_sources, whole-page fallback · copy classes incl. 31–34 (ADR-049) · fail closed on heartbeat age     │
│ K1 evaluation: per-slice release gates (CT-345), T2-served stratum, recall floor 0.90 (Q-39(c), ADR-014) · F6 feeds it │
│ K2 observability: lane registry v2 (ADR-059), SLOs CT-352, drills CT-360, coordination CT-358 · K4 price book CT-372   │
│ control: release registry (G5) · model registry, sets (E3) · budget ledger (I4) · lease broker (J1) · worksheet CT-064 │
└────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

**Sources for the diagram:**
- **Frame:** `Y2` §4.1.
- **Changes:** `59_X2` §7.1–§7.3, with the ADR named on each line:
  - shell: ADR-041 §3, §7, §8 and ADR-040;
  - serving: ADR-032, ADR-033, ADR-034, ADR-035, ADR-036, ADR-037;
  - agentic: ADR-043, ADR-044, ADR-046, ADR-049 §4;
  - KE: ADR-026, ADR-028 (c), ADR-030;
  - model plane: ADR-019, ADR-060, ADR-073 §2;
  - G: ADR-014, ADR-015;
  - substrate: ADR-010, ADR-011, ADR-049 §6–§7;
  - observation: ADR-001;
  - write-back: ADR-002;
  - acquisition: ADR-003, ADR-005, ADR-073 §1, CF-055, CF-207;
  - removal: ADR-048, ADR-049.
- **Numbers:** §8, which carries the dual-value rule.

### 4.2 The same shape in mermaid (mermaid 10, top-down)

Arrows point from a box to what it reads from or is built from, so the chart reads top-down like the compact version. Dotted arrows are cross-cutting enforcement. The diagram parses under the mermaid flowchart grammar (checked in this synthesis).

```mermaid
flowchart TD
    CL["Clients: agents, SDKs, MCP adapter, webhook receivers"]
    subgraph SHELL["Gateway and platform shell: J1, J2"]
        GW["Edge S0 to S11: request id, key and deny channel, team and region, parse, admission, spend leases, metering"]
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

### 4.3 Component register v2 (box → owner rows → owning notes → what it produces)

"First tier" is `11_B1` §6's scope tier at which the box first ships (C0 core; C1–C3 extensions). The v2 column names what changed from `Y2` §4.2 and the ADR that changed it. "—" means unchanged.

| Box | Stack | Owner rows · owning notes | Produces (principal contracts; §7.3 lists every row) | First tier | v2 change (ADR) |
|---|---|---|---|---|---|
| Gateway & platform shell | shell (thin, Q-4) | J1 `50_J1`; J2 `51_J2` | J1: CT-041…044, CT-049, CT-055, CT-058, CT-287…289, CT-295, CT-379. J2: CT-046, CT-050…052, CT-290…294, CT-296 | C0 keys, admission; C1 ZDR, MCP, SDK; C2 residency | edge order S0 → S0a → … → S11; one context CT-290 ⊂ CT-287; the lease broker CT-379; S2 sheds once on H2's signal (ADR-041); key lifecycle with `exposed` (ADR-040) |
| Router / classifier | serving | H1 `40_H1` | CT-061, CT-062, CT-218, CT-219, CT-281, CT-286, CT-316 | C0 | classifies **after** binding; `type` fixes the tier; `recommendedTier` advisory; the router release is a manifest handle (ADR-032) |
| Request runtime + result cache | serving | H2 `41_H2` | CT-027, CT-029, CT-038, CT-059, CT-065, CT-018, CT-221…226, CT-300 | C0 | exact-repeat result cache keyed (tenant, R, M) before binding (ADR-033); binding per (R, M) with `h_min` per region (ADR-034); owns the deep-lite and deep `Expand` loops (ADR-032 item 3) |
| Candidate generation + fusion | serving | H3 `42_H3` | CT-030, CT-227…231 | C0 | one `Fuse` order: merge → eligibility → collapse → fuse → elect → bands → window (ADR-035) |
| Rerank cascade | serving | H4 `43_H4` | CT-232…237 | C0 | pool-then-rerank on deep tiers; one rerank and highlight window geometry (ADR-036) |
| Hydration, highlights, ContextPack | serving | H5 `44_H5` | CT-088, CT-238…245 | C0 | one-GET IR record; usage gate before packing; lexical highlight fallback (ADR-037; ADR-073 §3). The result cache moves to H2 |
| Web-index serving replicas | web-index | G5 `39_G5` (with H2) | shard query service per tier and view; serving directory CT-327 | C0 | the G components drawn inside the box; segments replicated to regions (ADR-015); T2 tally ≈ 98.1%, alarm 99% (ADR-014) |
| Web-index build & publication | web-index | D3 `23_D3`; G1 `35_G1`; G2 `36_G2`; G3 `37_G3`; G4 `38_G4`; G5 `39_G5` | CT-066, CT-023, CT-075, CT-122…128, CT-268, CT-297…299, CT-301…306, CT-309…313, CT-315, CT-317…320, CT-325…331, CT-356 | C0 | selection on the streaming lane before embedding (ADR-010); the manifest names model set(s) and the router release (ADR-016, ADR-032 item 8) |
| **Entity-page renderer** (new box, inside build & publication) | web-index | **G5** `39_G5` (ADR-026) | CT-378 `EntityPageRender` + `RenderProgress` | C0 (entity pages) | was unowned (X1-G-01). Defines `ke_cut = (ts, D)` from progress rows; backfill lane decoupled from `ke_cut` (ADR-026 points 8–9) |
| Content store + version index | shared storage | E1 `24_E1` (with G5) | CT-017, CT-021, CT-074, CT-129…132 | C0 heads; C2 version index | content head = newest admissible observation in the primary representation (ADR-001 D1); the record formula plus units (ADR-071 item 2) |
| KE query engine | KE | F5 `33_F5` | CT-039, CT-040, CT-067, CT-069, CT-070, CT-072, CT-201…210, CT-321…324 | C0 entity pages and joins; C2 Agent Monitors | `K = (ts, D)` with `K_floor`; one watermark per partition-replica; `t_safe(scope)`; `product` on a warm NVMe tier (ADR-028, ADR-030) |
| Live stores | KE (Q-22) | F5 `33_F5` | FC-3 (CT-070, CT-210) | C2 | — |
| KE construction | KE | F1 `29_F1`; F2 `30_F2`; F3 `31_F3`; F4 `32_F4`; F5 (commit); F6 `34_F6` | CT-166…200, CT-211…217 (CT-214 adopted into CT-345) | C0 entity pages; C1–C2 depth | source-keyed claims and one population vocabulary (ADR-021); FC-1 inbound contract (ADR-031); the KE lane chain L8 → (L9) → L10 → L6 (→ L7) (ADR-059) |
| Shared model-serving plane | shared | **E3** `26_E3` (Q-38 C5) | CT-016, CT-141…148, CT-307 | C0 | was "unassigned". One class register, origin × resource stage including `resolve`; read pool ≈ 301–302 GPUs; write pool ≈ 540 provisioned at C0 (ADR-019; ADR-073 §2) |
| Table / dataflow substrate | shared | E2 `25_E2`; E4 `27_E4`; E5 `28_E5` (with D1 `21_D1`, D2 `22_D2` derivations) | CT-068, CT-109…118, CT-120, CT-121, CT-133…140, CT-149…165 | C0 | drawn as the E2 DAG; E4 gains the previously unowned edges (outlinks → C1, link graph, robots-directive emission, the FC-1 `withdraw` emitter) (ADR-010, ADR-011, ADR-049 §6–§7) |
| Observation layer | shared | E1 `24_E1` | CT-074 `ObservationCommitted`; crawl history; version index CT-017 | C0 | P-OBS as a create-only pack or a pointer on head-digest equality; a render is its own observation (ADR-001 D3, D4) |
| Acquisition | shared | C1 `15_C1`; C2 `16_C2`; C3 `17_C3`; C4 `18_C4`; C5 `19_C5`; C6 `20_C6` | CT-077…087, CT-089…107, CT-332…339 | C0 | robots precedence never more permissive than `*` (ADR-003); live-fetch semantics and the write-back predicate (ADR-005, ADR-002); render accounting (ADR-004); frontier class plan (ADR-006) |
| Agentic products | agentic | I1 `46_I1`; I2 `47_I2`; I3 `48_I3`; I5 `49_I5` | CT-003, CT-006, CT-008…010, CT-025, CT-028, CT-031, CT-033…037, CT-246…267, CT-269, CT-278…280, CT-282…285 | C0 Answer, Agent, Websets core; C1 Monitors, code | one collection engine and verdict vocabulary (ADR-046); Websets money (ADR-043); product defaults (ADR-047); deep loops leave I2 (ADR-032) |
| Durable job runtime + LLM gateway | agentic | I4 `45_I4` | CT-007, CT-011, CT-032, CT-045, CT-047, CT-054, CT-056, CT-060, CT-270…277, **CT-376** | C0 | cancellation across the runtime (ADR-044); limits, ids and sizing (ADR-045); I4 owns the citation index (ADR-049 §4) |
| Removal service | cross-cutting | K3 `54_K3` (E5 purges) | CT-071, CT-361…371, CT-377 | C0 (the contract) | state held by a cross-region quorum, with intake review and the legal store at home (ADR-048); field-level filter on CT-378; copy classes 31–34 (ADR-049); corrections intake (ADR-051) |
| Evaluation plane | cross-cutting | K1 `52_K1` (+ F6) | CT-308, CT-314, CT-340…350 (CT-345 adopts CT-214) | C0 gates; C2 pins and Snapshot replays | gate evidence (ADR-065); judges (ADR-061); opt-in eval logs (ADR-064); T2-served stratum (ADR-014) |
| Observability & reliability | cross-cutting | K2 `53_K2` | CT-351…355, CT-357…360 | C0 | lane registry v2 and per-lane SLIs (ADR-059); region-loss posture (ADR-056); new drills (ADR-073 §5) |
| Cost model | cross-cutting | K4 `55_K4` | CT-372…375 | — | price book and conventions (ADR-055); commitments (ADR-057); premium SKUs (ADR-058) |
| Capacity worksheet | control | B2 `13_B2` | CT-064 | — | v2 by one regeneration (ADR-054; not yet run) |
| Stack register; build ladder artefacts | build | X3 `60_X3`; X4 `61_X4` | CT-380; CT-381…389 | S0 | new, outside X2's pass (§7.4) |

### 4.4 The three paths, hop by hop

HLD v1's hop ids are kept (`Y2` §4.3). New hops get a suffix, and every changed hop names its ADR. Unchanged guarantees are given in brief, with the v1 table as their source.

#### 4.4.1 Write path (background, throughput-bound)

**Targets.** L1i p50 ≤ 5 min and p99 ≤ 30 min. Each hop sits in exactly one `bud_l1_*` line, and the lines sum to 300 s (`14_B3` D3; ADR-010 item 3; REQ-X2-19).

| Hop | From → to | Contract | What crosses, and the guarantee |
|---|---|---|---|
| W1 | demand → frontier and scheduler (C1, C2) | CT-018, CT-088 | aggregate demand drives priority and admission (only aggregates; INV-30). Tier periods (T0 daily, T1 weekly, T2 45 days) are **envelopes**, and per-URL intervals are value-optimal inside them (CF-055). C1 drops `UrlCandidate`s on the entity-page host set with a counted reason (ADR-073 §1) |
| W2 | scheduler → fetch, render (C3–C5) | CT-090 permit; CT-332…334 | generation `g` reserved before dispatch, and the gateway rejects stale epochs (INV-12, INV-31). Robots: the own-token group if present, otherwise `*`, plus any stricter major-engine restriction, never more permissive than `*` (Q-39(a); ADR-003; INV-166) |
| W3 | fetch → observation layer | CT-074 | **P-OBS:** create-only pack record (or a pointer observation on head-digest equality) → metadata in one fenced shard commit whose version log is the outbox → ack (ADR-001 D3). A render commits its own `obs_id` (ADR-001 D4). Digest = SHA-256 over the decoded body (ADR-001 D2) |
| W3b | observation → processing (D1, D2) | CT-109…118, CT-120, CT-121; CT-016 | parse at `stage_parse_per_s` = 70,602/s mean (91,752/s peak) (ADR-009, DI-243). One `ChangeClass@v` vocabulary governs every consumer (ADR-009). Commit units are ≈ 9.1×10⁴ rows/s in ≈ 64 shard-commits/s (ADR-010 item 4) |
| W4 | processing → selection → embedding (D3, E2, E3) | CT-122; CT-134; CT-016 | **selection is a streaming step before embedding** (hop H3b `select`, p50 ≤ 10 s): G-EMB embeds only rows that are eligible with a tier target at the current `verdict_gen` (ADR-010 item 1; REQ-X2-18). Derived columns are keyed by `artifact_key` (INV-2) |
| W5 | substrate → index build (G1–G4) | document-table cut `V_n` | value-tier assignment and tier exclusivity (INV-17). Required and optional views per tier: hold, then degrade (ADR-011 item 3) |
| W6 | build → registry → replicas (G5) | CT-066, CT-075, CT-327 | P1 cut → P2 build → P3 readiness → P4 manifest (with model set(s) `M`, the router release and `ke_cut = (ts, D)`) → P5 fenced CAS → P6 per-region activation → P7 retire. Segments are replicated to regions (ADR-015 item 6), and carried entries keep INV-11 (ADR-015 item 2) |
| W7 | noindex at acceptance → removal service | CT-071 | fast-path suppression without waiting for L1i (RM1 p99 ≤ 15 min). A parse-time `noindex` now has an emission edge (ADR-049 §6) |
| E1 | substrate → KE construction | **FC-1** CT-068 (owner E2) | a change feed over every processed document, before selection; per-document generation order; in-band `withdraw(basis)` from its owned emitter (ADR-049 §7); the inbound contract on F2's side (ADR-031) |
| E2 | observation layer → KE | (REQ-A7-01); CT-074, CT-177 | vendor deliveries and live feeds enter directly; the vendor dedup key carries no `delivery` (ADR-031 (ii)). One vendor L2 definition applies: L2 = L8(vendor) + (L9) + L10 + L6 for KE-bound records (ADR-059 §3) |
| E3 | KE construction → KE stores | CT-067, CT-205, CT-206 | one commit timestamp per transaction; claims keyed on their source (ADR-021); the KE lane chain L8 → (L9) → L10 → L6, never adding quantiles (ADR-059 §4). L6 p50 ≤ 5 s, p99 ≤ 30 s |
| E4 | KE → web index, view (a) | **FC-2** CT-069 → **CT-378** | `EntityRevisionCommitted` in `rev` order → **G5's renderer** → synthetic observation (`source_class = ke`) → document table → a release recording `ke_cut K_n = (ts, D)` over the **live lane**. A region activates release n only when its KE `t_safe` ≥ `K_n.ts`. Backfill renders lag by ≤ `B_max` = 7 days and are disclosed. L7 p50 ≤ 10 min (ADR-026 points 1, 5, 8–10) |
| E5 | KE → serving, views (c), (d), entity links | FC-4 CT-207, CT-208; CT-187 | listings at `K_R`; one link-role vocabulary, `represents \| primary_subject \| mentions` (ADR-027 item 1) |
| E6 | live stores → serving, view (b) | FC-3 CT-070, CT-210 | per-key `seq` order; render records store and template versions (unchanged, `Y2` §4.3) |
| E7 | KE → clients (C2) | CT-025; CT-073 | Agent Monitors: entity × field cells with citations and a change feed on the commit clock (unchanged, `Y2` §4.3) |
| E8 | jobs → observation layer (C3) | CT-269 | HD-8 write-back is opt-in at C3: public cited evidence only, de-identified, delayed ≥ 24 h, from k ≥ 2 independent jobs (ADR-047 §7) |

#### 4.4.2 Read path (interactive, latency-bound)

**Targets.** Search `auto` p50 1.0 s and p99 2.5 s; `lite` p50 200 ms and p99 600 ms, server-side (`Y2` §6.3). ADR-032 item 1 replaces R1–R3 with R1, R2 and R3a–c. R4–R9 keep their numbers with the amendments named.

| Hop | From → to | Contract | What crosses, and the guarantee |
|---|---|---|---|
| R1 | client → gateway (J1) → H2 `admit()` | CT-027…030; CT-226; CT-287 | request id and ingress time at S0. The edge order is S0 → S0a → S1 → S2 → S3a/S3 → S4 → S5 → S6–S11, and S0 always runs first (ADR-041 §3). Tenant bucket and queue ≤ `max_queue_ms`; execution-unit admission (503 before any work); region and compliance profile (INV-10) |
| R2 | gateway → H1 S0 → H2 result cache | CT-316 `FilterSpec`; ADR-033 key | S0 is deterministic, model-free and release-independent. The cache key evaluates (R, M) by the binding rule, so a hit is filtered against the current deny set and answers with no model work. No removal epoch sits in the key (ADR-032 item 1; ADR-033). Hit rate ≈ 5% (DI-320). There is no semantic cache (ADR-033 item 5, G2 C12) |
| R3a | H2 bind | CT-065, CT-327 | the read set `{region, R, K_R, E_min, M}`. `R` is the newest release bindable for every touched shard group on ≥ `h_target` in-sync replicas in the region. `h_min` is per region, and below it binding is degraded and disclosed, never stalled. During a model cutover, `M` comes from the region's cohort pointer (ADR-034 items 1–3; ADR-016 item 3) |
| R3b | H1 classify + route | CT-061, CT-218 | S1 explicit parameters → S2 detectors → S3 query embeddings (the only model call on `lite` and `auto`) → S4 LLM interpretation on deep tiers only. Classification happens after binding (ADR-032 item 1) |
| R3c | H1 → H2 plan | CT-062 → CT-223 | `PlanTemplate` from the bound `RouterRelease`. `type` fixes the tier, and `recommendedTier` is advisory. A class adds generators, reweights fusion, or changes rerank depth within the tier's deadline. It never changes the tier and never drops a hard constraint (ADR-032 item 2). Tier hints only add tiers (item 4) |
| R4 | H2 → web-index replicas | CT-222; CT-066 | ≈ 47 shard RPCs, per-shard sub-deadlines, hedge after p95, late shards fused out with `PARTIAL_RESULTS`. A hedge goes only to a replica bindable for (R, M); below `h_min` there is no hedge target (ADR-034; ADR-016) |
| R5 | H2 → KE query engine (class-dependent) | CT-067, CT-205; CT-202 | read at `K_R = ke_cut` (ADR-027, ADR-028). `t_safe(scope)` = min over the plan's partitions of the max over replicas of `w`, and a partition outside the scope is waited on ≤ 50 ms, then `backend_lag` (ADR-028 (c)). A plan never mixes `D` values (ADR-028 (a)). Product reads go to the warm tier (ADR-030) |
| R6 | deny set → candidate filter | CT-071 | suppression before **any** cut: also inside `Fuse`, as eligibility before rank assignment (ADR-035); again at hydration; a `GetVector` deny check for Find Similar seeds (ADR-049 §8) |
| R7 | H3 → H4 | CT-229 → CT-233; CT-016 | `Fuse` = merge → eligibility → collapse → fuse → elect → bands → window W = max(d_L + 2, ⌈1.1·d_L⌉). Light 50 → heavy 15 → k from the content store. Deep tiers use pool-then-rerank and `LlmSelect` (ADR-035; ADR-036) |
| R8 | H4 → H5 | CT-240…242; CT-378 | a one-GET record (IR + units + display metadata) of **the indexed observation**. The usage gate runs before packing and before any generative call. Lexical highlight fallback precedes omission (ADR-037; ADR-073 §3). A KE statement item carries its supports and `K`, and band 0 is the entity page's observation (ADR-027 items 2–3). Entity fields are filtered field by field on `support_sources` (ADR-049 §2) |
| R9 | serving → client | CT-027 response; CT-065; CT-048; CT-043; CT-018 | `x-<P>-release` carries the token. `INDEX_FROZEN` appears in FROZEN mode. `PARTIAL_RESULTS` reasons appear in both profiles, with coverage in `extended` only (ADR-038). Metering event; ZDR-safe demand aggregate |
| O1 | Contents live fetch: gateway → C6 | CT-029; CT-104…107 | `maxAgeHours: 0` ⇒ `t_fetch ≥ t_req − 60 s`, and reuse is permitted. Coalescing is a mechanism, not a contract (ADR-005 D1). A 304 satisfies `0` only on hosts with validator reliability ≥ 0.99 (ADR-005 D2). SSRF guard on every hop |
| O1b | Search with `maxAgeHours` | CT-027; CT-074 | a newer admissible **head copy** may replace a stale indexed copy under four conditions, with `source: cached` disclosed. Under the HIPAA-like profile, Contents with the field omitted is cache-only (ADR-072; REQ-X2-84, -85) |
| O2 | C6 → observation layer | CT-074; CT-106 | one eight-condition write-back predicate; home-region execution only; ZDR writes nothing; region-pinned tenants never write back home (ADR-002 D1, D3) |
| O9 | Snapshot (C2): serving → version index | CT-038; CT-017 | candidates from the current R; content = newest unsuppressed observation with `t_fetch ≤ t`. Home region only at C2, refused before metering elsewhere; EU pins stay in scope (ADR-007 D2; REQ-X2-14) |

**Routing (`Y2` §8 → v2; `59_X2` §7.7).**
- **Baseline.** Every plan keeps the baseline generators — lexical and dense over the bound release, including its fresh-lane L0 segments — and every hard filter.
- **`fresh_window`.** The generator kind formerly called `fresh` is `fresh_window`, an optional heap. It is never part of the baseline (ADR-032 item 5).
- **Recency.** An explicit date filter is hard, and an inferred window is a soft prior (item 6).
- **Language.** The query-language filter is conditional on language-ID confidence and query length, and `und` passes (ADR-038; INV-20 v2).
- **Enumeration.** QC-06 runs union mode on any synchronous tier with `RESULTS_NOT_EXHAUSTIVE`, and advises Websets or Agent.
- **Agent traffic (D10).** An exact-normalised cache scoped to the tenant and (R, M), plus C1 opt-in candidate reuse.

#### 4.4.3 Agentic path (durable, job-bound)

| Hop | From → to | Contract | What crosses, and the guarantee |
|---|---|---|---|
| O3 | job create: gateway → I4 | CT-032, CT-033, CT-036; CT-045; CT-047 | `Idempotency-Key` gives one job and one charge per key; the run id is returned first (INV-19). The job persists CT-290 as of creation and revalidates it at every step (ADR-041 §2) |
| O3b | I4 ↔ J1 lease broker | **CT-379**; CT-271 | Websets envelope = min(ceiling, key budget remaining, team available), leased in rolling chunks of ≤ ≈ 60 s of spend. One outstanding chunk at a time, and each renewal re-reads all three terms, so an `exposed` clamp bites within one chunk (ADR-043 §1; ADR-040 §2). Billed unit: one discovery sub-query (`websets.search`) (ADR-043 §2) |
| O4 | I4 step → serving | CT-027, CT-029 as tools; CT-272 | each tool call binds its own read set, and the job logs every token (INV-5). Agent and Answer call the deep tiers as tools, and the loops run in serving (ADR-032 item 3). Answer's stage set follows its alias's tier (item 7) |
| O5 | I4 → LLM gateway / model plane | CT-270; CT-016; CT-275 | reserve, then settle; uncertain attempts keep their reservation (INV-6). Separate in-flight caps on tool and LLM calls (ADR-045 §1). A fallback outside the declared equivalence set is refused, and an in-set fallback is disclosed as `MODEL_FALLBACK` (INV-58 v2; ADR-070) |
| O6 | I3 Websets → KE query engine | CT-072; CT-185 | enumeration pins a KE base. A cursor holds `K_floor` only through a timestamp pin (ADR-028 (b)). On `CURSOR_VERSION_EXPIRED`, checkpoint and re-pin with entity-id dedup |
| O7 | Monitor run → serving | CT-076; CT-268 | window `(r_prev, r_now]` on release ids, from G5's release-stamp columns (ADR-015 item 4). The novelty memory is a registered copy class (ADR-049 §3 class 32). A monitor never re-delivers (INV-136), and corrections are enumerated into tenant outputs, never rewritten (ADR-051 §6) |
| O8 | I4 → client | CT-047 events; CT-035, CT-060 webhooks | gap-free `seq`; `Last-Event-ID` replay; disconnect semantics per lane (ADR-044 §11); at-least-once signed webhooks with stable event ids |
| X-cancel | client → I4 → every in-flight effect | CT-047; CT-272; CT-072; CT-104 | the container cancel is one operation. Every P1 and P3 is conditional on the fence. `cancelling` is internal. Terminal is reached at cancel + 5 s. Propagation covers KE cursors and live fetches. Orphan verdicts are promoted, not re-paid. Cancel keeps cells, and delete removes them (ADR-044 §1–§7). Cancel ack p99 ≤ 1 s and abort p99 ≤ 5 s are SLIs, and dispatch after cancel pages (ADR-059 §5) |
| X-home | home-region loss during a job | CT-379; CT-047 | `HOME_OUTAGE` mode: spend continues on a journal and is reconciled later (ADR-043 §5). A DR restore of a job store fails closed for cancels (ADR-044 §10) |

**Answer.**
- **Billing.** A delivered 200 is billed after synthesis, and an empty-gate answer (no LLM call) is zero-priced (ADR-047 §1).
- **Unsupported statements** are dropped (ADR-047 §2), and INV-127 applies on every surface and effort (ADR-046 §4).

#### 4.4.4 The removal path (cross-cutting; INV-4)

- **Commit.** An add is idempotent from any region and committed by the cross-region quorum. A lift is leader-issued by record id (ADR-048 items 1–2).
- **Freshness proof.** A replica fails closed only when its newest applied heartbeat is older than `D_max`. Region-originated adds are written only while the quorum is unreachable (items 3–4).
- **Reach into derived copies.** Derived and rendered copies are probed on their **sources'** keys:
  - entity pages and view (d) documents through `support_sources`, with whole-page fallback (ADR-049 §2);
  - registered copy classes 31–34: external processors, I3 novelty memory, I5's example index, and the I4 citation index CT-376 (§3–§4).
  - A takedown removes quotes and citations from stored job outputs, and an erasure hides sole-support derived fields (§5; G2 E5).
- **Lifts and preferences.** A lift restores reachability (INV-192). Usage preferences apply per surface (INV-193; ADR-050). Erasure scope is global (ADR-052).
- **Targets.** RM1 p99 ≤ 15 min and RM2 ≤ 30 days are unchanged. RM0, receipt → decision, is a new lane (ADR-059 §2).

### 4.5 Consistency and freshness on one page (v2 deltas only; `Y2` §7 otherwise unchanged)

| Item | v2 | ADR |
|---|---|---|
| Content head (RM-C) | the newest admissible observation by `t_fetch` within the policy-designated primary representation | ADR-001 D1 |
| Identities | one `doc_key` per member document (its `url_key`, immutable); the `norm_url` rename; digest over the decoded body; user-fetch dedup by `flight_id`; vendor dedup key without `delivery`; source-keyed `claim_id` | ADR-008; ADR-001 D2; ADR-005 D5; ADR-031; ADR-021 |
| Read set | binding per (R, M), `h_min` per region, Rule T during model transitions; `K = (ts, D)` with `K_floor`; the age test counts `t_verified` | ADR-034; ADR-016; ADR-028; ADR-037 item 9 |
| Lanes | registry v2: LD1, LD2, LR1, L8, L9, L10, RM0, and L0-KE (reported); `t_mod` as an `extended`-only clock; `t_ke_commit{kind}`; every lane has a K2 SLI or is labelled `reported` | ADR-059 |
| Optional views | hold, then degrade | ADR-011 item 3 |
| Content replacement | live fetch **or** a newer admissible head copy, disclosed | ADR-072 |
| KE cursors and GC | one `K_floor` horizon and one budget; alarm at `now − K_floor > 45 min` | ADR-028 (b) |
| Removal | fail closed on heartbeat age; reach rows for rendered documents and job outputs; the quorum | ADR-048; ADR-049 |
| Effects | schedule independence scoped for ER and truth tables | ADR-022 §3; ADR-070 §4 |

### 4.6 System-shape consistency check (Q-21), after X1–X4

| HD | Verdict after convergence | Evidence |
|---|---|---|
| HD-1 shared substrate, separate serving stacks, four view shapes | **holds**; the KE → web seam gains an owner (G5's renderer) and one version handle `(ts, D)` | ADR-026; ADR-028 |
| HD-2 table-centric truth, one engine, named lanes | **holds**; the substrate is drawn as a DAG; no Spark, Flink or Ray in the C0 default stack | ADR-011 item 6; `60_X3` D6 |
| HD-3 hybrid → fusion → multi-stage rerank, routed | **holds, tightened**: a class never changes the tier; one `Fuse` order | ADR-032; ADR-035 |
| HD-4 engines at contract level, custom vs. off-the-shelf in X3 | **ruled by X3 (G2)**: build the engines, buy the commodities | `60_X3` D4, D9 |
| HD-5 typed request DAG | **holds**; cache before binding, binding before classification | ADR-032 item 1 |
| HD-6 observation → claim → revision, bitemporal | **holds**; claims keyed on their source; statements, claims and witnesses named apart | ADR-021 |
| HD-7 durable runtime isolated from serving | **holds**; the deep loops move to serving because they are not durable jobs | ADR-032 item 3; `61_X4` Verdict 3 |
| HD-8 write-back (extension) | **holds** as opt-in at C3 | ADR-047 §7 |
| HD-9 off-the-shelf models | **holds under one interpretation**: fitted scalars, calibrators, centroids and codebooks are configuration in four classes, gated by K1 | ADR-060 (G2 B1) |
| HD-10 single write region, replicated read regions | **holds with one stated exception**: removal state is replicated by quorum | ADR-048 §8 (G2 A1) |
| HD-11 separate fetch identities | **holds**; job-originated URLs use `subpage` robots mode | ADR-003 D2 (G2 E1) |
| HD-12 value-tiered served set | **holds**; the T2 tally and admission rule; `product` entities on a KE warm tier | ADR-014; ADR-030 |

**Verdict.** No convergence note contradicts a ruled HD, so no Q-25 interrupt arises (`59_X2` Verdict 5). HD-10's text change is put to the operator as G2 A1 because it edits agreed HD text, not because it contradicts it.

---

## 5. What changed from HLD v1, and why

HLD v1 (`Y2`) stays frozen (Q-38). This table is REQ-X2-90's delta table:
- it has one row for every row of `59_X2` §7;
- each row names the HLD v1 line it changes, the v2 text in this file, and the ADR that changes it;
- no HLD line changes without an ADR.

The **why** column is the defect the ADR closes, by its X1 or register id.

**5.1 Frame-level text (`59_X2` §7.1)**

| Δ | HLD v1 line | v2 (where in this file) | ADR | Why |
|---|---|---|---|---|
| F-1 | HD-10: single write region, replicated serving | one stated exception: removal state is held by a cross-region quorum with a heartbeat; intake review and the legal store stay home (§4.4.4, §4.6) | ADR-048 §8 | K2 D9 and K3 D1 fixed the same home-loss flaw two ways (Y11 X-1; CF-191, OQ-369); G2 A1 |
| F-2 | `Y2` §4.2 component register | E3 owns the model plane; G5 owns the renderer (CT-378); J1 owns the lease broker (CT-379); I4 owns the citation index (CT-376) (§4.3) | ADR-019; ADR-026; ADR-069; ADR-049 | Q-38 C5; X1-G-01 (renderer unowned, a blocker); X1-G-20; X1-G-16 |
| F-3 | `Y2` §5.4 contract map | replaced by the 389-row map with one owner each, with a disconnect rule per lane (§7) | ADR-069; ADR-044 §11 | 97 producer cells named no row and 40 named two or more (`59_X2` Verdict 2) |
| F-4 | `Y2` §7 invariant list | invariant register v2: X2's statuses, two merges, INV-2 and INV-164 v2 texts, INV-192, INV-193; plus X3/X4's INV-194…203 (§6) | ADR-070 | INV-140 duplicated INV-58; INV-182 is part of INV-180 |

**5.2 The system shape (`Y2` §4.1; `59_X2` §7.2)**

| Δ | Box | v2 | ADR | Why |
|---|---|---|---|---|
| S-1 | Acquisition → observation layer | P-OBS = create-only pack, or a pointer on head-digest equality; the content head is per primary representation; `source_class = ke` for rendered entity pages | ADR-001; ADR-026 §5 | CF-061, CF-057, CF-059; X1-G-01 |
| S-2 | Substrate | drawn as the E2 DAG with node kinds and stage groups. D3's admission verdict sits on the streaming lane. The previously unowned E4 edges are drawn: outlinks → C1, the link graph, robots-directive emission, and the FC-1 `withdraw` emitter | ADR-011; ADR-010; ADR-049 §6–§7 | Y5-X9; CF-085; X1-G-04, -05, -06, -38 ("unowned edges are the dominant gap class", `58_X1` F3) |
| S-3 | Index build and publication (G) | segment store, serving directory (CT-327), pin replay (CT-331), stats lookup (CT-304), tier-routing summary (CT-330), compaction (CT-328) and membership log (CT-356) inside the existing boxes; segments replicated to regions | ADR-015 | Y7-X12, Y7-X8 |
| S-4 | Model plane | one class register (origin × resource stage, with the new `resolve` stage); read pool ≈ 301–302 GPUs (Q 6, H 166, L ≈ 90–91, V ≈ 37, archive 2) | ADR-019; ADR-073 §2 | Y5-X4, Y5-X2, Y8-X13; the ER verifier had no stage |
| S-5 | Knowledge Engine | the renderer as a G5 box emitting CT-378; KE reads bind `K = (ts, D)` with a `K_floor` horizon; one watermark per partition-replica, with `t_safe(scope)` = min over the scope's partitions of max over replicas; `product` moves to a warm tier | ADR-026; ADR-028 (c); ADR-030 | X1-G-01; CF-114, CF-115, CF-116; Q-39(d), X1-G-42 |
| S-6 | Serving | H1 "classify (4-stage cascade) + route, after bind"; H2 gains the exact-repeat result cache (tenant, R, M) and the deep-lite and deep loops; H3 runs lexical ∪ dense (including fresh-lane L0) ∪ entity ∪ geo ∪ live ∪ version → eligibility → collapse → fusion; H5 loses the result cache; I2 loses the deep loops | ADR-032; ADR-033; ADR-035 | Y8-X1, Y8-X2, Y9-X8; CF-124…127; CF-128…130 |
| S-7 | Shell | edge order S0 → S0a → … → S11; one context object (CT-290 ⊂ CT-287); the lease broker (CT-379); the shed-once rule on H2's admission signal | ADR-041 §3, §7, §8 | Y10-X5, Y10-X8 |
| S-8 | Removal | the K3 service's state sits in the cross-region quorum; field-level hydration filtering on CT-378's `support_sources` | ADR-048; ADR-049 | X1-G-13 (INV-4 at derived copies) |

**5.3 The paths, hop by hop (`Y2` §4.3; `59_X2` §7.3)**

| Δ | Hop | v2 (§4.4) | ADR | Why |
|---|---|---|---|---|
| P-1 | W1 | tier periods read as envelopes; per-URL intervals are value-optimal inside them | `59_X2` acquisition-storage §3 row 2 (CF-055; worksheet delta) | B2's periods were read as fixed intervals |
| P-2 | W3 | P-OBS = create-only pack (or pointer) → one fenced shard commit → ack | ADR-001 D3 | CF-061 |
| P-3 | Processing (W3b, W4) | `stage_parse_per_s` = 70,602/s mean (91,752/s peak); commit units ≈ 9.1×10⁴ rows/s in ≈ 64 shard-commits/s; select before embed | ADR-009 (DI-243); ADR-010 | Y4-N2, CF-086, CF-085 |
| P-4 | O1 | "`0` ⇒ `t_fetch ≥ t_req − 60 s`; reuse permitted". Coalescing is a mechanism, not a contract | ADR-005 D1 | CF-023 |
| P-5 | O2 | one eight-condition write-back predicate; home-region execution only; ZDR writes nothing | ADR-002 D3 | CF-050, CF-069, OQ-307 |
| P-6 | Search live path (O1b) | a newer admissible head copy may replace a stale indexed copy (four conditions); HIPAA `/contents` with the field omitted is cache-only | ADR-072 | CF-067, CF-068, which no cluster carried |
| P-7 | R1–R3 → R1, R2, R3a–c | admit → S0 → result cache → bind (per (R, M), `h_min` per region) → classify + route → plan; the tier comes from `type` only, and `recommendedTier` is advisory | ADR-032 item 1; ADR-034; `59_X2` serving-runtime §3.1 | Y8-X2, Y9-X8, CF-178 |
| P-8 | R4 | hedge only to a replica bindable for (R, M); below `h_min`, degraded binding with no hedge target | ADR-034; ADR-016 | X1-G-27 (Rule T), OQ-346 |
| P-9 | R6 | the deny filter also runs inside `Fuse`, as eligibility before rank assignment and before any cut | ADR-035 | CF-128 |
| P-10 | R7 | `Fuse` order merge → eligibility → collapse → fuse → elect → bands → window W = max(d_L + 2, ⌈1.1·d_L⌉); deep tiers pool, then rerank | ADR-035; ADR-036 | CF-129, CF-131, Y8-X3 |
| P-11 | R8 | a one-GET record (IR + units + display metadata) of the indexed observation; the usage gate before packing; lexical highlight fallback before omission | ADR-037; ADR-073 §3 | CF-132, Y8-X11 |
| P-12 | R9 | `INDEX_FROZEN`; `PARTIAL_RESULTS` reasons in both profiles, coverage in `extended` only | ADR-038 | OQ-371, Y8-X14 |
| P-13 | KE path (R5, E4, E5) | every Search and Answer KE read binds `K_R = ke_cut`; KE statement items carry their supports and `K`; band 0 is the entity page's observation | ADR-027; ADR-028 | X1-G-08, -10, -11, -12 |
| P-14 | Removal path | adds are quorum-committed; the heartbeat is the freshness proof; field-level filter with whole-page fallback; registered copy classes 31–34 | ADR-048; ADR-049 | X1-G-13, -15, -16, -45 |
| P-15 | Job path (O3b, X-cancel, X-home) | Websets envelope = min(ceiling, key budget, team available), leased in rolling chunks from J1 (CT-379); the cancel fence; terminal at cancel + 5 s; `HOME_OUTAGE` journal | ADR-043; ADR-044 | X1-G-20, -24, -49…-56; CF-195 |

**5.4 Product contracts (`Y2` §5; `59_X2` §7.4)**

| Δ | HLD v1 line | v2 | ADR |
|---|---|---|---|
| C-1 | §5.2, §5.3 keys | key lifecycle `active → exposed → revoked → deleted` | Q-39(b); ADR-040 |
| C-2 | §5.2, §5.3 MCP | the MCP two-lifetime sentence | ADR-042 §5 |
| C-3 | §5.2, §5.3 failover | the gateway-failover sentence | ADR-044 §12 |
| C-4 | §5.3 Find Similar | `score` is comparable only within one model set | ADR-018 §3 |
| C-5 | §5.3 Answer | billing of `insufficient_evidence` and the unsupported-statement default | ADR-047 §1–§2 (G2 C19, C20) |
| C-6 | §5.3 caching | the semantic cache is deferred | ADR-033 item 5 (G2 C12) |
| C-7 | §5.1 vocabulary | the qualified homonyms apply ("lane", "witness", "statement", "claim") | ADR-066; ADR-073 §6 |

**5.5 Numbers (`Y2` §6; `59_X2` §7.5)**

| Δ | HLD v1 line | v2 (§8) | ADR |
|---|---|---|---|
| N-1 | §6.2 as a whole | regenerated from worksheet v2, never hand-edited; ADR-071's five combination rules apply. **Not yet run**, so §8 shows v1 with corrections beside it | ADR-054; ADR-071 |
| N-2 | §6.2 result cache 10% | ≈ 5% | DI-320; ADR-033 |
| N-3 | §6.2 read GPUs 270 | ≈ 301–302 | ADR-019 |
| N-4 | §6.2 KE 12 nodes per replica | 8 nodes per replica, plus a warm tier | ADR-030 |
| N-5 | §6.2 T2 RAM (232 B/doc) | the T2 tally ≈ 703.7 of 717 GiB, alarm at 99% | ADR-014 |
| N-6 | §6.2 9.55×10⁹ attempts/day | 9.93×10⁹/day at 1.30 attempts per success | CF-207 (via ADR-054) |
| N-7 | §6.2 "$8.25M … LLM unpriced" | superseded | ADR-054 item 5 |
| N-8 | §6.1 KE populations | KE statements (3×10¹¹) and per-source claims (6×10¹¹) are separate populations | ADR-021 |

**5.6 Consistency and freshness (`Y2` §7; `59_X2` §7.6).** Nine rows: heads, identities, lanes, read sets, optional views, content replacement, pagination and GC, removal, and effects. Each is in §4.5 with its ADR (ADR-001, ADR-008, ADR-005, ADR-031, ADR-021, ADR-059, ADR-034, ADR-016, ADR-028, ADR-037, ADR-011, ADR-072, ADR-048, ADR-049, ADR-022, ADR-070).

**5.7 Routing (`Y2` §8; `59_X2` §7.7).** These changes are in §4.4.2 "Routing" (ADR-032, ADR-033, ADR-038):
- the D3 rule's replacement sentence;
- "Tier → escalation" becomes "Requested tier → `recommendedTier` (advisory)";
- QC-06 runs union mode;
- the amended cells: QC-07's `fresh_window` heap of 200; QC-02's containment verified by H4; QC-09's bounded version-match feature; QC-12's exclusion of the source's near-duplicate cluster;
- D10's agent-traffic cache;
- recency as a prior;
- the conditional language filter.

**5.8 Failure modes (`Y2` §11; `59_X2` §7.8).** Home-region loss and the new drills are in §11:
- FROZEN with EU spillover at 99.9% (ADR-056);
- spend on the `HOME_OUTAGE` journal (ADR-043 §5);
- removal fails closed only on heartbeat age (ADR-048);
- a DR restore fails closed for cancels (ADR-044 §10);
- the new drills: I4-FD-6 (ADR-059) and ADR-073 §5's two.

**5.9 Other frozen B-stream text, amended in its spec Part (`59_X2` §7.9; the notes stay frozen).**
- `11_B1` D9: the public `id` (ADR-008) and the cache key (ADR-033).
- `11_B1` D10 row 17: ADR-072.
- `11_B1` D13: the entity payload (ADR-028 (h)).
- `12_B4` D10b: the cache key excludes the deny epoch (CF-123, ADR-033).
- `13_B2` D8 / REQ-B2-13: segment replication (ADR-015).
- `13_B2` D2: tier periods as envelopes (CF-055).

**5.10 What worksheet v2 receives (`59_X2` §7.10).** These are inputs to ADR-054, listed so the spec can cite v2's lines when they exist:
- the twelve acquisition-storage rows;
- DI-225, DI-234, DI-243, DI-244, DI-258, DI-264, DI-407, DI-408, DI-416, DI-438, DI-446 and DI-486;
- the model-migration pools (DI-482, DI-483);
- the KE populations and folds;
- DI-481, DI-485, DI-300, DI-260 and the Q-39(d) re-size;
- DI-319, DI-320, DI-332, DI-337, DI-339, DI-347;
- the agentic-shell, removal-compliance, ADR-071 and ADR-073 §2/§7 rows.

**Changes after X2 that this file adds (outside `59_X2` §7, each from an X note, not an ADR).** All three are **proposals for G2**, not HLD changes. They do not alter any HLD v1 line, and they enter the spec only through Parts XIV and XV:
- §4.3's last row (CT-380…389 build artefacts) and §6's INV-194…203 come from X3 and X4 (`60_X3` §4, §11; `61_X4` §3.1, §10);
- §9 reports their stack and ladder.

---

## 6. The invariant set (register v2)

### 6.1 Status

**Counts and statuses.** The set is **INV-1…INV-203**: 203 ids and 201 active rows after two merges.

| Range | Source | Status |
|---|---|---|
| INV-1…INV-18 | the frame invariants, `14_B3` §4 with the R3 amendment, frozen for W2 (Q-38 C6 for INV-4) | `proposed`/`refined` → **X2-confirmed** (ADR-070 item 1) |
| INV-19…INV-191 | plane candidates from W2/W3 | `candidate` → **`proposed (X2-confirmed end to end)`** (ADR-070 item 1) |
| INV-192, INV-193 | new from X2: lift restores reachability; the AI-use reservation | `proposed` (ADR-070 §6; ADR-050 §2–§3) |
| INV-194…INV-196 | new from X3 (INV-X3-a…c) | `proposed (new)`; outside X2's end-to-end pass |
| INV-197…INV-203 | new from X4 (INV-X4-a…g) | `proposed (new)`; outside X2's end-to-end pass |

**What X2's end-to-end check found** (`59_X2` §4; ADR-070), over INV-1…INV-193:
- **91** hold as written;
- **101** hold once named ADRs land (X2's 99, plus INV-192 and INV-193);
- **1 fails today:** INV-191. Its K4 unit costs are arithmetic outside the worksheet. It holds once ADR-054 regenerates the worksheet and ADR-055 pins the price-book version.

**Merges.** No candidate was rejected on substance:
- INV-140 is merged into INV-58 (b), because it states INV-58's property for the LLM gateway;
- INV-182 is merged into INV-180 (ADR-048 §7).

**Ratification.** G2 ratifies the set together with the ADRs (Q-26). The X4 harness asserts every unmerged row (REQ-X2-80), and INV-203 makes that an invariant.

### 6.2 The frame invariants (INV-1…INV-18): one line each, v2 text where an ADR amends it

| INV | Invariant (v2 one line) | Enforced by (contract or mechanism) | X2 verdict (ADRs that close the walk risks) |
|---|---|---|---|
| 1 | Observations are immutable. Only **two** changes to a payload reference are permitted: a purge, which leaves a tombstone, and policy expiry to a provenance stub kept ≥ 400 days (v2 text) | P-OBS (CT-074); retention roots (CT-132) | holds with ADR-026, ADR-001 (text: ADR-001 D6) |
| 2 | `artifact_key = H(definition digest, identities of the immediate inputs, H(declared context))`; one selected output per key; a function of (inputs ≤ cut, active definitions) under every legal schedule, with ER and truth scoped (v2 text) | CT-134…138 | holds with ADR-011, ADR-010 (text: ADR-070 §4) |
| 3 | Readers see only committed publications; materialisation ≠ activation | CT-066, CT-067, CT-071, heads CAS | holds with ADR-011, ADR-016 |
| 4 | Removal dominates on **every** read path, pinned and historical included; never pinnable; fail closed (frozen text unchanged, Q-38 C6) | CT-071 deny set; CT-161 copy classes; CT-378 `support_sources` | holds with ADR-049, ADR-048, ADR-050, ADR-026 (mechanism cell per ADR-049) |
| 5 | Every result, field and claim resolves through its read-set token to observations and definitions | CT-065; lineage CT-140 | holds with ADR-026, ADR-027, ADR-031 |
| 6 | Every expensive unit has a durable owner; reserve before spend; never billed twice or beyond a cap | CT-271, CT-379, CT-043 | holds with ADR-040, ADR-043, ADR-044, ADR-017 (text: ADR-043) |
| 7 | Every timestamp names a registered clock. Every lane in the registry has a K2 SLI or is labelled `reported`, and `t_ke_commit` carries its kind (v2 clause) | clock and lane registry; CT-352 | holds with ADR-059 (text: ADR-059 §7) |
| 8 | Fail loud: no silent degradation, mode change or re-bind | CT-048 notices; CT-224 | holds with ADR-030, ADR-043, ADR-018, ADR-032, … |
| 9 | Entity ids are fetchable, stable and never reused; merges resolve to the survivor | CT-039; CT-183 | holds with ADR-028 |
| 10 | Region confinement; tokens, pins, cursors and suppressions are region-bound | CT-053; CT-065 | holds |
| 11 | One read set per request; per-document and per-result agreement, including carried entries | CT-065, CT-066; CT-327 | holds with ADR-026, ADR-027, ADR-015, ADR-016, … |
| 12 | Publication pointers move only forward, fenced, with `op_id` | CT-066 registry; CT-358 | holds with ADR-044, ADR-016 |
| 13 | Per-key versions become visible in order | keyed feeds CT-150 | holds |
| 14 | Continuation tokens are stable, parameter-bound and non-authorising | CT-046, CT-072, CT-073, CT-076 | holds |
| 15 | Open world: unknown never satisfies a KE predicate, a Websets criterion **or an explicit metadata filter** (v2 text) | KQ semantics CT-201; `FilterSpec` CT-316 | holds (text: ADR-038, with KB's concurrence) |
| 16 | Exactly-once effects over at-least-once delivery | the D12 key table; outbox CT-153 | holds with ADR-045, ADR-010 |
| 17 | Each served `doc_key` is in exactly one value tier per release | CT-125; CT-066 | holds with ADR-008, ADR-026 |
| 18 | Wire compatibility: `compat` validates against the pinned Exa schema | CT-041, CT-058 | holds with ADR-043, ADR-044, ADR-041 |

**Other v2 texts** (`59_X2` §4 "text:" column):
- **INV-20 v2.** Hard constraints come only from explicit request fields. The query-language filter is the one declared exception, and it passes `und` and `zxx` (ADR-038).
- **INV-58 v2.** Absorbs INV-140, and is tested in three scopes (REQ-X2-81).
- **INV-109 v2.** States the language-ID exception (ADR-038).
- **INV-164 v2.** Every release newer than (newest − 15 min) is servable, for every model set a request may be bound to, on ≥ `h_min(r)` replicas (ADR-070 item 5; ADR-016 Rule T).
- **INV-180.** One home, fenced, plus one cross-region quorum (ADR-048 §7).

### 6.3 The rest of the set, by enforcing cluster

**Format.** Each line gives the id, a short name and, in parentheses, the ADRs it holds with. No parentheses means it holds as written. Clusters are X2's: AS acquisition-storage, DIP dataflow-index-publication, MM model-migration, KI ke-internal, KB ke-boundary, SR serving-runtime, AG agentic-shell, RC removal-compliance, FCC frame-capacity-cost (`59_X2` §4).

- **Acquisition and storage (cluster AS), 21:** INV-26 No silent URL loss (ADR-010, ADR-007) · INV-27 Policy-versioned URL identity · INV-28 Budget conservation per class and window (ADR-004, ADR-006) · INV-29 Bounded staleness of served docs (ADR-050, ADR-006) · INV-30 Aggregate-only demand (ADR-006, ADR-002) · INV-31 Fenced, single-gateway egress · INV-32 Identity bound at egress · INV-33 Validated, pinned destinations · INV-34 Fail-closed renderer egress · INV-35 A render is an observation (ADR-001) · INV-36 Renders reserved before start · INV-37 Honest identity, no evasion (ADR-003) · INV-38 One flight · INV-39 Freshness modes hold (ADR-005) · INV-40 Gated write-back (ADR-002) · INV-51 Physical addresses stay local (ADR-001) · INV-165 Politeness bound (ADR-004) · INV-166 Fail-closed robots for automation (ADR-003) · INV-167 Verdict provenance (ADR-003) · INV-168 Monotone-down signals · INV-187 Most-restrictive composition (ADR-003, ADR-050).
- **Dataflow, index and publication (cluster DIP), 30:** INV-24 No wasted expensive work (ADR-010, ADR-009, ADR-031) · INV-25 Never return on a compressed score alone · INV-41 Extraction determinism · INV-42 Extraction conservation · INV-43 Locator stability · INV-44 Metadata agreement · INV-45 Date stickiness (ADR-009) · INV-46 Conservation of emission (ADR-009) · INV-47 Last servable copy (ADR-008) · INV-48 Reversible selection · INV-49 Quota adherence · INV-53 Presence ≠ validity (ADR-011) · INV-54 Alignment by identity · INV-55 Keys from immediate inputs · INV-56 Acyclic derivation (ADR-010) · INV-61 Notification is never the authority · INV-62 Dedup horizons cover replay · INV-63 Backpressure never drops accepted work (ADR-010) · INV-64 No upstream coupling across stacks or regions (ADR-010, ADR-011) · INV-150 Rank safety · INV-151 Stats-independent bytes · INV-152 One analyser · INV-153 No hidden new rare term · INV-155 Codebook closure · INV-156 Filter exactness (ADR-013) · INV-157 Deterministic shard response · INV-158 Count soundness (ADR-013) · INV-159 Filter determinism (ADR-013) · INV-163 Overlay closure (ADR-015) · INV-164 Bounded residency window (ADR-015, ADR-016).
- **Model plane and migration (cluster MM), 11:** INV-57 Read isolation: write work never degrades read pools beyond the bounded reclaim of lent GPUs (ADR-017, ADR-019) · INV-58 No silent model substitution · INV-59 Bound model sets are served in region before activation (ADR-017) · INV-60 Canary-verified batch outputs · INV-65 Serving completeness during change (ADR-016) · INV-66 At most two live versions (ADR-016) · INV-69 Revoked artifacts are never bound, reused or published (ADR-020) · INV-108 Encoder/view agreement (ADR-018) · INV-154 Space closure (ADR-016) · INV-161 Residency precedes activation (ADR-016) · INV-162 Logical release, physical materialisation; a release id never means different logical content in different regions.
- **Knowledge Engine internals (cluster KI), 31:** INV-70 No entity ids in claims or mentions (ADR-022, ADR-027, ADR-049) · INV-71 Predicate ids never reused; `@version` on every row · INV-72 Retraction ≠ negation · INV-73 The three confidences stay distinct · INV-74 Valid time never from an observation clock · INV-75 Every KE projection rebuildable at a cut (ADR-023, ADR-028) · INV-76 Grounding and derivability · INV-77 Retraction requires a coverage proof · INV-78 Absence-based vendor retraction needs a complete manifest and a passed shrink guard · INV-80 Template-repeated content: one claim per host (ADR-021, ADR-031) · INV-81 The merge rule (ADR-023, ADR-027) · INV-82 Identity changes are deterministic, recorded decisions (ADR-022) · INV-83 Locks dominate every automatic path · INV-84 Read paths never mint or write identity · INV-85 No resurrection of suppressed entities (ADR-022, ADR-053) · INV-86 Redirects one hop and acyclic (ADR-022, ADR-028) · INV-87 Corporate actions never merge identities · INV-88 Copies are one witness (ADR-023) · INV-89 Truth is a pure function of declared inputs (ADR-023) · INV-90 Every statement names its explanation inputs · INV-91 Inferred valid-time bounds are witness-anchored, with basis (ADR-023, ADR-051) · INV-92 An accepted public statement has a displayable, unsuppressed support (ADR-023, ADR-028) · INV-93 Uncontested claims never update trust · INV-94 The breadth cap on unestablished sources · INV-95 Hysteresis and a per-slot flip limit · INV-101 Probability samples with stored π; judges are not labels · INV-102 Every quality number names its full frame (ADR-024) · INV-103 Fit/eval separation (ADR-024) · INV-104 Frozen-cut comparison; a no-op gives an empty diff · INV-105 Coverage names its reference population · INV-106 No tenant data in frames.
- **Knowledge Engine boundary (cluster KB), 7:** INV-79 Licence governs rendering and citation (ADR-026, ADR-027, ADR-029, ADR-049) · INV-96 Plan independence · INV-97 No silent caps · INV-98 Read at t over `[K_floor, w]` (ADR-026, ADR-028, ADR-044) · INV-99 Grounding only through the registry (ADR-027) · INV-100 Removal → unknown, never no · INV-160 Three-valued exactness in the KE.
- **Serving runtime (cluster SR), 24:** INV-20 Inference never relaxes a hard constraint (ADR-027, ADR-038, ADR-035, ADR-032) · INV-21 Additive routing (ADR-027, ADR-032) · INV-50 Filter before collapse (ADR-035) · INV-107 Routing determinism (ADR-032, ADR-064) · INV-109 Hard constraints from the request only (ADR-038) · INV-110 Deadline safety · INV-111 Single I/O boundary · INV-112 Correctness nodes never degrade (ADR-035, ADR-034, ADR-037) · INV-113 Bounded amplification · INV-114 Interest-counted cancellation · INV-115 Deterministic fusion · INV-116 One result per key (ADR-008, ADR-027, ADR-035) · INV-117 Fused scores are internal · INV-118 Stage monotonicity · INV-119 Bounded promotion · INV-120 Deterministic, internal scores (ADR-036, ADR-038) · INV-121 Terminating deep loop (ADR-036) · INV-122 Rerank reads indexed text only · INV-123 Verbatim unit-run excerpts · INV-124 Every excerpt has reproducing locators · INV-125 No hidden-block text in any excerpt (ADR-037) · INV-126 Highlight work ≤ one L-pool batch per request · INV-143 Code lines and package names verbatim · INV-144 Version attribution carries rule, clock and cut; unknown never coerced (ADR-038, ADR-039).
- **Agentic products and shell (cluster AG), 21:** INV-19 Run-id-first · INV-22 Completeness needs a recall estimate (ADR-046) · INV-127 No unsupported delivered statement (ADR-046) · INV-128 Citations ⊆ pack ⊆ read set (ADR-027) · INV-129 No instruction disables grounding · INV-130 No evidence, no value · INV-131 Untrusted content never steers · INV-132 The controller owns stopping · INV-133 Item only if all criteria `yes` (ADR-044) · INV-134 One live item per entity key · INV-135 No repeated paid verification (ADR-044) · INV-136 No monitor re-delivery (ADR-051) · INV-137 Valid, cited enrichments (ADR-044) · INV-138 Log-ordered billing (ADR-044) · INV-139 Holds resolve only on evidence · INV-140 No silent model substitution (**merged into INV-58 (b)**, ADR-070) · INV-141 Job isolation · INV-142 Controller determinism · INV-146 Bounded spend (ADR-043) · INV-147 Tenant confinement (ADR-041) · INV-149 No credential passthrough.
- **Removal and compliance (cluster RC), 14:** INV-52 Purge completeness: every copy class registered (ADR-049) · INV-67 Migrations never shrink removal coverage · INV-68 Removal closure within RM2 (ADR-049, ADR-053, ADR-050) · INV-145 Removal reaches code examples, including cluster representatives · INV-148 Retention class dominates sinks · INV-180 One home, fenced; one cross-region quorum (ADR-048) · INV-181 Every suppression has a basis and evidence · INV-182 Adds commute; lifts single-writer (**merged into INV-180**, ADR-048 §7) · INV-183 Registered egress only (ADR-048, ADR-003) · INV-184 Untrusted bytes without secrets or routes · INV-185 Attested, non-executable artefacts only · INV-186 Legal hold is the only override · INV-192 Lift restores reachability (ADR-050 §2) · INV-193 AI-use reservation (ADR-050 §3).
- **Frame, capacity, cost, evaluation and observability (cluster FCC), 16:** INV-23 Every capacity figure names population, unit, scenario and worksheet id (ADR-054, ADR-066, ADR-021) · INV-169 Kind-matched gate class at activation (ADR-065) · INV-170 Judge and gold independence (ADR-061) · INV-171 Named evaluation numbers · INV-172 Census for zero tolerance (ADR-065) · INV-173 No tenant text in evaluation data except opt-in, region-confined (ADR-064, ADR-017) · INV-174 Per-slice gating, worst slice reported · INV-175 Determinism canary · INV-176 Named measurement; quantiles merged, never averaged (ADR-059) · INV-177 Telemetry is subordinate; sink content classes · INV-178 Tested restores; deny set first · INV-179 No authority from time alone (epochs, self-fence) (ADR-044, ADR-016) · INV-188 Cost and price never mix (ADR-055, ADR-043) · INV-189 Every dollar attributed (≥ 99.9%) · INV-190 Forward-only repricing; commitments ≤ 12-month floor (ADR-057) · INV-191 Unit costs reproducible from (worksheet version, price-book version) (**fails today**; holds with ADR-054, ADR-055).

**X3 and X4 additions (`proposed (new)`, outside X2's pass; register rows):**
- **INV-194 Adapters only.** A bought component is reached only through an adapter trait whose conformance suite passes on every backend (`60_X3` INV-X3-a).
- **INV-195 Stack register complete and gated** (INV-X3-b).
- **INV-196 Oracle equality.** An optimised engine path ships only with equality against its oracle mode (INV-X3-c).
- **INV-197 Contract-first.** No cross-plane interface exists outside `contracts/`, and each CT row has exactly one owner (`61_X4` INV-X4-a; extends REQ-X2-77 to code).
- **INV-198 No unversioned behaviour change.** On a frozen frame, any output difference implies a changed version (INV-X4-b; extends INV-2 from data to code).
- **INV-199 Every hook runs.** Each configured-off scale or region path has a nightly simulation at N ≥ 2.
- **INV-200 No third-party content in the repository.**
- **INV-201 Stage ratchet.**
- **INV-202 Fixture-only egress outside live profiles** (refines INV-183).
- **INV-203 Inventory completeness** (REQ-X2-80 as an invariant).

### 6.4 Where the set is most exposed

From `58_X1`'s cross-walk matrix, confirmed by `59_X2` §4:

| INV | Why it is exposed | What holds it in v2 |
|---|---|---|
| **INV-4** removal dominates | it was at risk on three of five walks, always through something the deny set never sees: rendered entity pages, view (d) documents, paraphrased job outputs, novelty memory, a stored seed vector, a meta-tag `noindex` with no emission edge, an unowned index (`58_X1` Verdict 3, F2) | ADR-049 (copy classes; field-level filter on CT-378 with whole-page fallback; `GetVector` deny check; parse-time emission); ADR-048 (heartbeat as the freshness proof); ADR-050 (the lift companion, INV-192). Residual risk: RK-249, RK-266 |
| **INV-11** one read set | it holds through a model-set switch only under the per-(R, M) binding predicate | ADR-016 and ADR-034 ratified **together** (Rule T); ADR-015 §2 for carried entries; ADR-072 needs no new exception |
| **INV-8** fail loud | every degradation needs one disclosure | no silent tier change (ADR-032); disclosed degraded binding (ADR-034); `INDEX_FROZEN` (ADR-038); the `ceiling_reached` stop cause (ADR-043); warm-tier latency (ADR-030); space-keyed scores (ADR-018) |
| **INV-191** reproducible unit costs | fails today | ADR-054 v2 + ADR-055's price-book pin |
| T2 RAM (INV-25, RK-209) | ≈ 98–99% fill | ADR-014's admission rule; ADR-071 item 5 forbids spending the last 1% silently |

The five invariants that explain most failures are INV-11, INV-12, INV-16, INV-4 and INV-8.

---

## 7. The contract map

### 7.1 The ownership rule

**The rule (ADR-069 D1).** A contract's owner is the one ledger row that **emits it in production** and answers for its schema version and compatibility promise. Rows that wrote its normative text, or that define a format it uses, are recorded as text rows or format rows and never as owners. The recurring cases:

| Case | Owner |
|---|---|
| a public API surface | the runtime plane that executes it |
| a registry artefact | its registry row |
| a many-emitter intake or telemetry schema | the admitting row |
| a derived column that E2 executes | its definition row |
| an artefact built in another row's format | the builder |
| a request-time IR | the row that builds it |
| a superseded, merged or alias row | no separate owner; it resolves to its successor |

**Owner rulings where the clusters disagreed (ADR-069 D2; G2 E12):**
- CT-306 → G2;
- CT-316 `FilterSpec` → H1;
- CT-281 `CodeIntent` and CT-286 `package_demand` → H1;
- CT-283 → I5;
- CT-348 → K1;
- CT-214 → merged into CT-345.

**Lints.** REQ-X2-77 and REQ-X2-78 fail the spec build on a row with zero or two owners, or on a contract-changing ADR that the contract's row does not cite.

### 7.2 The cross-plane seams (the arrows of §4.1)

Each row is one interface that crosses a plane boundary. "Owner" is the single owner. Consumers and key semantics come from the contracts register.

| CT | Interface | Owner | Producer plane → consumer planes | Key semantics (ADR) |
|---|---|---|---|---|
| CT-027, CT-029, CT-031…033 | `/search`, `/contents`, `/answer`, `/agent/runs`, `/websets` | H2, H2, I1, I4, I3 | runtime → clients, MCP, SDK | lifecycle-versioned; `compat` / `extended` profiles (INV-18) |
| CT-287 ⊃ CT-290 | `AdmissionContext` ⊃ `TenantContext` | J1 ⊃ J2 | shell → H2, I4, C6 | signed across process boundaries; accepted only from the gateway or the job runtime (ADR-041 §2) |
| CT-379 | spend and envelope leases (`grant` / `renew` / `settle` / `release`) | J1 | shell → I3, I4 (the J1 side of CT-271) | envelope = min(ceiling, key budget remaining, team available); chunks ≤ 60 s of spend (ADR-043 §1) |
| CT-043 | metering event | J1 | every surface → billing | one step metering id `H(I4, jobId, stepId, unit)` (ADR-045 §2) |
| CT-018 / CT-088 | demand aggregates / `ServedDocAggregate` | H2 / H5 | serving → C1, C2, D3, K1 | aggregate-only; no raw queries; ≥ k tenants (INV-30) |
| CT-065 | read-set token | H2 | serving → clients, K1, jobs | opaque, MAC'd, region-scoped; `E` never pinnable |
| CT-066 | web release manifest + registry (P1–P7) | G5 | publication → replicas, H2, K1, K2, Monitors | per-document agreement; tiers; model set(s); router release; `ke_cut = (ts, D)`; fenced, forward-only (ADR-015, ADR-016, ADR-026, ADR-032) |
| CT-327 | serving directory | G5 | publication → H2 binding | bindability per (R, M) per replica (ADR-034) |
| CT-222 | shard query RPC | H2 | serving ↔ G5 replicas | statuses, sub-deadlines, partial results |
| CT-016 | model gateway (envelope with typed profiles) | E3 | model plane → D, E, F, G2, H1, H4, H5, I1 | a model version is part of artefact identity (CT-144 model sets) |
| CT-270 | LLM gateway call | I4 | agentic → model plane, external providers | reserve, then settle; at most one in-class failover inside the deadline; H2 never retries a model call (ADR-044 §12) |
| CT-074 | `ObservationCommitted` (+ head advance) | E1 | observation → docs pipeline, KE, version index | pointers and keys only; at-least-once, dedup by observation id |
| CT-068 | **FC-1** docs → KE change feed | E2 | substrate → F2 | every processed doc, pre-selection; generation order; in-band `withdraw(basis)`; 7-day retention, then `RESYNC_REQUIRED` (ADR-031, ADR-049 §7) |
| CT-069 | **FC-2** `EntityRevisionCommitted` | F5 | KE → G5 renderer | per-entity `rev` order; status records |
| CT-378 | `EntityPageRender` + `RenderProgress` | G5 | renderer → E1/E2, G5 release coordinator, H5, K3, I1 | `RenderInputs` digest; per-field `support_sources`; `render_deny_epoch`; progress rows define `ke_cut` (ADR-026) |
| CT-070, CT-207, CT-208, CT-210 | **FC-3**, **FC-4** view contracts | F5 | KE → serving router, G5 | view shapes (a)–(d) |
| CT-067, CT-205 | KE commit timestamp, watermarks, `t_safe` | F5 | KE → routers, H2, FC-2, K2 | one watermark per partition-replica; `K_floor` (ADR-028) |
| CT-072 | KE enumeration cursor | F5 | KE → I3, I4, Agent Monitors | holds `K_floor` only through a timestamp pin |
| CT-071 | suppression record, deny epoch, acknowledgement | K3 | removal → every enforcement point | additive enum changes only (Q-38 C6); state in the cross-region quorum (ADR-048) |
| CT-160, CT-161 | removal closure; copy-class registry | E5 | data platform → purge executors, K3, K2 | every write path lands in a registered class (INV-52) |
| CT-376 | I4 citation index | I4 | agentic → E5 closure, K3, I3 | `(doc_key or entity_id) → (job_id, item_id)` (ADR-049 §4) |
| CT-157 | migration record | E5 | data platform → E2, G5, E3, K1, K2, K4, J | fenced CAS + `op_id`; ≤ 2 live versions; per-region cutover; `impact_plan` v2 (ADR-016, ADR-017) |
| CT-144 | model set `M` | E3 | model plane → G5 manifest, H2 read set, K1 | content-addressed set of roles |
| CT-345 | gate record (adopts CT-214) | K1 | evaluation → every activation CAS, K2, E5 | frames, suite, judge, power per slice, seed (ADR-065) |
| CT-358 | coordination service API | K2 | reliability → C1/C4, E1, E2, E4, F5, G5, I4, K3 | lease, epoch, CAS, `op_id`; watches as doorbells |
| CT-316 | `FilterSpec` | H1 | serving → every generator, H5, H2 cache, K1 | canonical, request-only, digest (ADR-069 D2) |
| CT-122, CT-125 | `SelectionVerdict`, `TierPlan` | D3 | processing → G5, C2, H3, K1, K2, E2 | per document version; streaming (ADR-010) |
| CT-047 | canonical job model, state machine, event log | I4 | runtime → Agent, Websets, Monitors, Batch, clients | `cancelling` internal; terminal ≤ cancel + 5 s (ADR-044) |
| CT-064 / CT-372 | capacity worksheet / price book | B2 / K4 | control → every plane | one writer; v2 by regeneration (ADR-054); forward-only price versions (ADR-055) |

**Disconnect semantics per lane (ADR-044 §11).** The contract map states one rule per lane:

| Lane | What a disconnect or stream close does | Billing |
|---|---|---|
| Job lane | never cancels; only an explicit cancel does | log-ordered (INV-138) |
| Synchronous lane | aborts the request through H2's interest-counted cancellation | per delivered stage; Answer bills at the `citations` chunk |
| MCP request | cancels only that request's wait | none for the wait |

### 7.3 Every contract, by its single owner (CT-001…CT-389)

389 rows: CT-001…CT-379 from `59_X2` §2.2, and CT-380…CT-389 from the register (X3, X4). Seven superseded or alias rows resolve to their successor. Interface names are X2's, and a name ending in "…" is abbreviated there; the register holds the full text. Consumers, key fields, versioning and the folded deltas (flag D, 24 rows) are in the contracts register and `59_X2` §2.2.

| Owner | Owning note | n | Contracts (id · interface) |
|---|---|---|---|
| **B1** | `11_B1` | 2 | CT-048 Warnings and notices registry · CT-063 Search notice codes (additions) |
| **B2** | `13_B2` | 1 | CT-064 Capacity worksheet … |
| **C1** | `15_C1` | 7 | CT-077 `UrlCandidate` · CT-078 URL registry + change feed · CT-079 Frontier dispatch `GetReady` + checkout TTL · CT-080 Alias / equivalence edges · CT-081 Normalisation policy artefact · CT-082 Host/domain discovery record · CT-083 Owner push intake (extension tier C1) |
| **C2** | `16_C2` | 5 | CT-084 Schedule fields in the registry · CT-085 Change-and-value model · CT-086 `RecrawlRequest` · CT-087 Budget plan and class ledger · CT-089 `crawl_class`, `sched_reason`, `lane_hint` |
| **C3** | `17_C3` | 8 | CT-332 `HostPolicy` · CT-333 `RobotsVerdict` · CT-334 Group budget lease · CT-335 Host readiness · CT-336 Policy artefacts · CT-337 `UsagePreference` (on CT-074 metadata) · CT-338 Identity policy (semantic half of CT-094) · CT-339 Robots sitemap hints (via CT-077) |
| **C4** | `18_C4` | 7 | CT-090 Fetch permit · CT-091 Gateway fetch API · CT-092 `FetchOutcome` · CT-093 Host/address feedback · CT-094 Identity registry + public artefacts · CT-095 Attempt log · CT-096 vbucket assignment table |
| **C5** | `19_C5` | 7 | CT-097 `RenderRequest` · CT-098 `RenderGrant` · CT-099 `RenderOutcome` · CT-100 Render policy per host template · CT-101 Paired comparison record · CT-102 Render budget ledger · CT-103 Render capacity/latency record |
| **C6** | `20_C6` | 4 | CT-104 `Resolve` · CT-105 Flight protocol · CT-106 Head-admission record · CT-107 Live-fetch signals |
| **D1** | `21_D1` | 6 | CT-109 `ContentDocument` artifact · CT-110 `TextRendering` · CT-111 `ContentInsufficiency` signal · CT-112 Extractor definition registry · CT-113 `SpanLocator` · CT-114 Template profile store |
| **D2** | `22_D2` | 6 | CT-115 `DocEvidence` · CT-116 `DocMetadata` · CT-117 `MentionSet` · CT-118 `HostProfile` · CT-120 Category taxonomy + public mapping · CT-121 Metadata definition registry |
| **D3** | `23_D3` | 7 | CT-122 `SelectionVerdict` · CT-123 `DupCluster` + change feed (`canonical_changed`) · CT-124 `HostQuality` · CT-125 `TierPlan` · CT-126 `SafetyLabels` · CT-127 Policy-suppression request · CT-128 Selection definition registry |
| **E1** | `24_E1` | 7 | CT-017 Version index `(url_key, t_fetch desc)` → payload ref … · CT-021 `ObservationCommitted` / `HeadAdvanced` · CT-074 `ObservationCommitted` (+ head advance), a pointer to the committed … · CT-129 Blob read `get(ref)` · CT-130 Table cut record · CT-131 Table commit operation · CT-132 Retention root registration |
| **E2** | `25_E2` | 8 | CT-068 FC-1 docs → KE change feed · CT-134 Derived-column registry + desired-generation register (the DAG) · CT-135 Work descriptor · CT-136 Candidate output (row-id-tagged column file + sidecar) · CT-137 Binding and fragment summary · CT-138 Derivation completion (version ranges + per-view completion) · CT-139 Impact plan · CT-140 Lineage query + run events |
| **E3** | `26_E3` | 10 | CT-016 Model gateway API: one envelope with typed profiles … · CT-141 Model registry entry: content-addressed, licence-gated, mirrored per … · CT-142 Serving profile: model + task, template, truncation, batching, engine … · CT-143 Runtime descriptor … · CT-144 Model set `M`: content-addressed set of roles · CT-145 Regional readiness report (`servable ∧ floor_met` per M per region) · CT-146 Batch execution contract … · CT-147 Pool pressure (age-based signal) · CT-148 GPU usage record per owner · CT-307 Encode profile on CT-016 (roles query, document, passage) |
| **E4** | `27_E4` | 9 | CT-073 Change-feed cursor and checkpoint; external token for Agent Monitors … · CT-149 Commit announcement (doorbell) · CT-150 Keyed feed log · CT-151 Work-queue contract · CT-152 Pressure register · CT-153 Outbox relay · CT-154 Replication stream + replicated cut · CT-155 Broadcast table · CT-156 Propagation stamps |
| **E5** | `28_E5` | 10 | CT-133 Purge execution order + per-class receipt entry · CT-157 Migration record: fenced CAS + `op_id`, ≤ 2 live versions, modes … · CT-158 Migration events (via the CT-153 outbox; at-least-once, stable ids) · CT-159 Repair order: defect predicate, containment, scope, materiality; KE … · CT-160 Removal closure `closure(scope, basis)` · CT-161 Copy-class registry · CT-162 Purge plan and receipt · CT-163 PurgeLog · CT-164 Derived suppression request · CT-165 Schema version register: live versions, readers, oldest live root |
| **F1** | `29_F1` | 2 | CT-166 Type, predicate, datatype, vocabulary and view registry · CT-172 Projection spec |
| **F2** | `30_F2` | 10 | CT-167 Claim + evidence tables · CT-168 Mention table · CT-173 Source mapping · CT-174 `AssertionSet` (commit unit) · CT-175 Task-template registry · CT-176 Wrapper profile · CT-177 Delivery manifest + acceptance · CT-178 Licence policy record · CT-179 Extraction work item + budget ledger · CT-180 Extraction telemetry |
| **F3** | `31_F3` | 12 | CT-119 Alias dictionary (table; one contract with CT-186) · CT-169 Membership + resolution decision tables · CT-181 Resolution policy registry `policy@v` · CT-182 Identifier-scheme semantics · CT-183 Identity tables … · CT-184 Identity change events (on CT-073) · CT-185 Resolve API (internal, read-only) · CT-186 Alias dictionary · CT-187 Entity-link rows `(doc_key, entity_id, role, confidence, ke_cut)` · CT-188 Review queue + lock contract · CT-189 ER telemetry · CT-190 Resolution work item |
| **F4** | `32_F4` | 12 | CT-170 Statement table + current-value projection · CT-171 Entity revision record · CT-191 Truth-policy registry `policy@v` · CT-192 Source registry + trust table `trust@v` · CT-193 Structural copy groups `groups@g` · CT-194 Statistical dependence table `dep@v` · CT-195 Statement build API · CT-196 Explanation record + `Explain` · CT-197 Freshness sidecar · CT-198 Truth telemetry · CT-199 Anomaly signals (`SplitHint`, `MappingHint`) · CT-200 Truth work item |
| **F5** | `33_F5` | 20 | CT-039 Entity payload and entity-page namespace (`compat`/`extended`) · CT-040 Vertical view-shape declaration … · CT-067 KE commit timestamp, watermark, `t_safe`, promotion record · CT-069 FC-2 `EntityRevisionCommitted` / entity-page feed · CT-070 View-shape consistency fields + live-store render contract (FC-3, FC-4) · CT-072 KE enumeration cursor · CT-201 KQ plan IR · CT-202 `KEQuery` RPC · CT-203 Plan explain record · CT-204 KE statistics catalogue · CT-205 Watermark table / safe-time service · CT-206 Promotion and activation records · CT-207 FC-4(d) entity-document feed · CT-208 Listing plan + render contract (view c) · CT-209 `GroundedCriteria` · CT-210 Live-store contract (FC-3) · CT-321 `AttributeIndex` (three-valued ranges) · CT-322 `GeoIndex` · CT-323 `SeriesStore` · CT-324 Dedicated-index capability fields (400 on unsupported) |
| **F6** | `34_F6` | 6 | CT-211 Label record and store · CT-212 Audit task feed · CT-213 Gate definition registry (KE artifact kinds) · CT-215 Quality estimates feed · CT-216 KE golden query suite and reference answers · CT-217 Quality hints |
| **G1** | `35_G1` | 5 | CT-297 `AnalyzerDefinition` · CT-298 `lexical` derived column (G1 definition; E2 executes) · CT-301 `LexicalCandidates` · CT-302 `ScoreOrdinals` (C1 completion) · CT-303 `LexicalGate` |
| **G2** | `36_G2` | 3 | CT-305 `EmbeddingSpace` descriptor … · CT-306 `DocEmbedding` / `PassageEmbedding` derived-column rows … · CT-309 `QueryEncoderConfig` … |
| **G3** | `37_G3` | 4 | CT-310 `Codebook` · CT-312 `DenseSearch` shard RPC · CT-313 `CoarseProbe` operator · CT-315 `GetVector(doc_key)` |
| **G4** | `38_G4` | 2 | CT-317 `FilterOrdinalSet` · CT-320 `HostCanonPolicy` |
| **G5** | `39_G5` | 18 | CT-023 `ReleasePublished(release_id, generation, epoch, input_cut, handles …` · CT-066 Web release manifest + registry (P1–P7) · CT-075 Replica and region activation report · CT-268 Release-stamp filter columns … · CT-299 `LexicalView` segment + readiness (G1 format) · CT-304 `TermStatsLookup` · CT-311 `VectorSegment` + `VectorViewReadiness` (G3 format) · CT-318 `FilterView` + readiness + `DeadCounts` (G4 format) · CT-319 `FilterStatistics` (G4 definition) · CT-325 `SegmentRef` · CT-326 `ShardMap@gen` · CT-327 Serving directory · CT-328 Compaction plan · CT-329 `CollectionStats@gen` (G1 definition) · CT-330 Tier-routing summary · CT-331 Pin replay service · CT-356 Release membership change log · CT-378 `EntityPageRender` + `RenderProgress` |
| **H1** | `40_H1` | 7 | CT-061 `QueryClassification` · CT-062 Routing policy artifact / `PlanTemplate` · CT-218 `RouterRelease` · CT-219 `QueryInterpretation` · CT-281 `CodeIntent` (a facet of CT-061) · CT-286 `package_demand` aggregate · CT-316 `FilterSpec` |
| **H2** | `41_H2` | 15 | CT-001 `POST /search` (observed) · CT-002 `POST /contents` (observed) · CT-018 Demand aggregate feed family … · CT-027 `POST /search`, all tiers · CT-029 `POST /contents` · CT-038 Snapshot read mode (C2) · CT-059 Release header and pin · CT-065 Read-set token · CT-221 `ExecContext` · CT-222 Shard query RPC · CT-223 Plan-template schema and operator catalogue · CT-224 `PARTIAL_RESULTS` details · CT-225 Node span schema · CT-226 Admission signal and `admit()` · CT-300 `LexicalQuery`, inside CT-222 |
| **H3** | `42_H3` | 7 | CT-005 `POST /findSimilar` (observed, deprecated) · CT-030 `POST /findSimilar` (C1) · CT-227 `CandidateList` · CT-228 `FusionPolicy` · CT-229 `FusedCandidateList` · CT-230 `SimilarPlan` · CT-231 Fusion explain record |
| **H4** | `43_H4` | 6 | CT-232 `RerankPolicy` · CT-233 `RankedList` · CT-234 Rerank pair profile · CT-235 `ExpandDecision` · CT-236 `LlmSelect` · CT-237 Rank explain record |
| **H5** | `44_H5` | 9 | CT-088 `ServedDocAggregate` (refines CT-018) · CT-238 `PassageUnits` (`passages` column) · CT-239 `WindowPlan` library and profiles · CT-240 `HydrateRequest` / `HydratedResult` · CT-241 `HighlightSpec` / `HighlightSet` · CT-242 `ContextPack` + `resolve()` · CT-243 Summary call profile on CT-270 · CT-244 Result provenance block (`extended`) · CT-245 Impression feed |
| **I1** | `46_I1` | 10 | CT-003 Search SSE stream (observed) · CT-006 `POST /answer` (+SSE) (observed) · CT-028 Search SSE stream · CT-031 `POST /answer` plus SSE · CT-246 `SynthesizeRequest` / `SynthesisResult` · CT-247 `GroundingVerifier` · CT-248 Alias profile artifact · CT-249 `SynthEvent` internal stream · CT-250 `SynthesisRecord` · CT-251 Notice codes (`INSUFFICIENT_EVIDENCE`, `MODEL_FALLBACK`, …) |
| **I2** | `47_I2` | 9 | CT-025 Agent Monitors API (`/agent/monitors` and sub-routes) · CT-252 `EffortProfile` · CT-253 `TaskSpec` + `ResearchPlan` · CT-254 `Finding` / evidence ledger · CT-255 `TargetTable` · CT-256 `CompiledOutputSchema` · CT-257 Agent event vocabulary · CT-258 Grounding assembly · CT-259 Agent eval record |
| **I3** | `48_I3` | 18 | CT-008 Websets API (observed) · CT-009 Websets events and webhooks (observed) · CT-010 Search Monitors API and webhook payloads (observed) · CT-033 Websets API · CT-034 Imports API (C1) · CT-035 Websets events and webhooks · CT-036 Search Monitors API and webhook payloads (C1) · CT-037 Websets monitors API (C1) · CT-076 Monitor window cursor · CT-260 Collection spec · CT-261 Candidate record · CT-262 Verdict record · CT-263 Item (internal) → `webset_item` · CT-264 Enrichment cell · CT-265 Item correction · CT-266 Recall estimate · CT-267 Seen-set entry and novelty memory · CT-269 Write-back batch (C3) |
| **I4** | `45_I4` | 17 | CT-007 Agent runs API, event stream and replay (observed) · CT-011 Batch API (beta) (observed) · CT-032 Agent runs API plus events · CT-045 `Idempotency-Key` · CT-047 Canonical job model, state machine and event log · CT-054 Batch API (C2) · CT-056 Connect tool registry (C2) · CT-060 Webhook delivery policy · CT-270 LLM gateway call · CT-271 Budget ledger API (+ envelope lease against J1's ledger) · CT-272 Tool-call envelope · CT-273 Step record · CT-274 Job event relay and stream · CT-275 Model-class routing policy artifact · CT-276 Schedule record · CT-277 COGS attribution record · CT-376 I4 citation index (table) |
| **I5** | `49_I5` | 7 | CT-278 `CodeFacets` · CT-279 `ExampleUnits` · CT-280 `PackageCatalogue@gen` · CT-282 Policy `code@v` · CT-283 `ReleaseEvent` → `RecrawlRequest` · CT-284 S-QC09 suite · CT-285 Code-context recipe and SDK helper |
| **J1** | `50_J1` | 15 | CT-013 Admission and region headers (observed) · CT-026 Beta-gating header `<P>-Beta` (alias `Exa-Beta`) · CT-041 Error registry and per-surface serialisers · CT-042 Request identity, tracing, timing and region headers · CT-043 Metering event · CT-044 Admission headers and limits · CT-049 Lifecycle, beta and deprecation annotations and headers · CT-053 Compliance and residency profiles (ZDR C1; region C2; HIPAA-like C3) · CT-055 Removed endpoints (`410 ENDPOINT_REMOVED`) · CT-058 Response-profile header `<P>-Profile` · CT-287 `AdmissionContext` (internal) · CT-288 `UsageStatementLine` (billing export) · CT-289 `CreditEvent`, `EntitlementChange` (inbound) · CT-295 Usage read model · CT-379 J1 spend- and envelope-lease API (`grant`/`renew`/`settle`/`release`) |
| **J2** | `51_J2` | 12 | CT-014 Team keys API (observed) · CT-046 List envelope and cursor · CT-050 MCP tool surface (C1) · CT-051 SDK surface (C1) · CT-052 Team keys API (thin) · CT-108 Live quota config · CT-290 `TenantContext` · CT-291 OpenAPI source + generated bundles · CT-292 Data-handling policy + sink registry · CT-293 Key directory replica feed · CT-294 Team standing + abuse actions · CT-296 MCP adapter contract |
| **K1** | `52_K1` | 14 | CT-214 Gate record (F6) · CT-308 `EquivalenceCertificate` (probe-set proof per (space, runtime)) · CT-314 `AnnRecallReport` (G3 definition) · CT-340 `EvalSuite@v` + slice registry · CT-341 `QuerySet@v` with provenance and partitions · CT-342 `EvalFrame` · CT-343 `Judgment` · CT-344 `EvaluationRequest` · CT-345 Gate record fields (adopts CT-214) · CT-346 Judge registry entry · CT-347 Calibration report · CT-348 Online quality aggregates · CT-349 Comparison run record · CT-350 Measurement report |
| **K2** | `53_K2` | 9 | CT-351 Telemetry envelope and metric schema · CT-352 SLO registry · CT-353 Alert contract · CT-354 Data-quality check registry and verdicts · CT-355 URL dossier query · CT-357 Authoritative-state register · CT-358 Coordination service API · CT-359 Region state record · CT-360 Drill catalogue and results |
| **K3** | `54_K3` | 13 | CT-071 Suppression record, deny epoch, acknowledgement protocol · CT-361 `RemovalRequest` · CT-362 `RemovalDecision` · CT-363 Basis policy table (versioned, signed) · CT-364 `LegalHold` · CT-365 Egress register · CT-366 Untrusted-input isolation register · CT-367 Secret-custody register · CT-368 Artefact-attestation policy · CT-369 Content-policy categories · CT-370 Dataset-terms registry · CT-371 Requester notice · CT-377 `CorrectionRequest` (intake record) |
| **K4** | `55_K4` | 4 | CT-372 Price book · CT-373 Unit-cost table · CT-374 COGS roll-up · CT-375 Cost ceilings |
| **L1** | *(omitted from the public edition)* | 1 | CT-019 |
| **O5** | *(omitted from the public edition)* | 1 | CT-020 |
| **X3** | `60_X3` | 1 | CT-380 Stack register (manifest) `StackRow` |
| **X4** | `61_X4` | 9 | CT-381 `StageRegistry` · CT-382 `CorpusManifest@v` · CT-383 `FixtureCatalogue@v` · CT-384 `SimScenario` / `SimRun` · CT-385 `InvariantHarnessInventory` · CT-386 `ReplayDiffReport` · CT-387 `LlmCassette` · CT-388 `EnvProfile` · CT-389 `HookRegister` |
| **—** | superseded or alias; resolves to its successor | 7 | CT-004 Entity payload (message; `03_A3` observed surface) (superseded → CT-039) · CT-012 Error envelope and `x-request-id` (observed) (superseded → CT-041) · CT-015 MCP tool surface (observed) (superseded → CT-050) · CT-022 `EntityRevisionCommitted(entity, prev, new, changed_fields)` (`08_A6`) (superseded → CT-069 (ADR-026)) · CT-024 Entity-page feed version fields … (superseded → CT-069 (ADR-026, ADR-028)) · CT-057 Knowledge-query cursor, version-pinned (`11_B1`) (superseded → CT-072) · CT-220 G4 filter statistics (assumed by H1) (superseded → CT-319 (ADR-013)) |

### 7.4 Owners by stream

| Stream | F | I | H | E | K | C | G | J | D | X | B | L | O |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Contracts owned | 62 | 61 | 44 | 44 | 40 | 38 | 32 | 27 | 19 | 10 | 3 | 1 | 1 |

These match `59_X2` §2.1 plus X3's 1 and X4's 9. Seven rows are superseded (CT-004, CT-012, CT-015, CT-022, CT-024, CT-057, CT-220).

---

## 8. The reconciled numbers

**The presentation rule (Q-41(c); ADR-054 item 7; ADR-071 item 4).** Until worksheet v2 is regenerated, every contested line shows the **worksheet v1** value first, then the corrections beside it:
- the **K4** reconciliation (`55_K4` §1.4, synthesis arithmetic, "not reproducible from the worksheet");
- the **X2** corrections (each ADR's DI delta to ADR-054).

After v2 lands, v2 values lead and only the deltas v2 did not absorb stay as corrections (REQ-L4-02). All values are E5 at the design point (Q-23), server-side, with units and populations explicit (INV-23). No figure below is new: where this file combines two sources it says so.

### 8.1 Populations (never ratioed against one another; REQ-A7-05)

| Population | Unit | Worksheet v1 | Correction | Source |
|---|---|---|---|---|
| Tracked URLs (frontier) | URLs | 2×10¹² | — | `tracked_urls` (E1 anchor) |
| Served docs T0 / T1 / T2 | docs | 2×10⁹ / 8×10⁹ / 9×10¹⁰ (= 10¹¹) | — | `served_t0…t2` |
| Crawl-history rows (180 days) | rows | 1.41×10¹² | rendered observations counted as their own population | `history_rows`; ADR-001 D4, ADR-007 |
| Payload-bearing versions (= Snapshot versions) | versions | 1.10×10¹² | — | `history_payload_rows` |
| Vectors · postings | vectors · postings | 1.06×10¹¹ · 4.5×10¹³ | — | `vectors_total`, `postings_total` |
| KE entities | entities | 3×10⁹ | — | `entities` |
| KE statements (entity-side facts) | statements | 3×10¹¹ named `ke_claims` | renamed **`ke_statements`** | ADR-021 item 3 |
| Per-source claims | claims | 6×10¹¹ named `ke_evidence_rows` | renamed **`ke_claim_rows`** | ADR-021 |
| Witnesses (evidence rows) | observation runs | — | ≈ 1.46×10¹² at `evidence_full_days` 30, as **`ke_witness_rows`** (new) | ADR-021 |
| Entity pages (view a) | documents | — | a new population row | DI-481 (ADR-026 point 11) |
| External requests mean / peak | req/s | 4,000 / 10,000 | stands until K1 measures a mix (G1 B6) | `ext_req_per_s`, `ext_peak`; ADR-054 item 3 |
| Retrieval executions mean / peak | exec/s | 4,176 / 10,439 | ≈ +130 exec/s from the Answer alias mix | `exec_total`; ADR-045 §7 via ADR-054 |
| Exa anchors | each dated, by source | one row | people 1B+ and 300M+, companies 70M+ and 30M+, papers 350M and 500M, pages 100B and 130B+, Snapshot "> 400B" and ≈ 700B crawl rows, each its own anchor row | ADR-054 item 2 (CF-005, CF-015) |

### 8.2 Per plane

| Plane | Worksheet v1 (`13_B2`) | K4 reconciliation (`55_K4` §1.4) | X2 correction (ADR) |
|---|---|---|---|
| **Fetch** | 9.55×10⁹ attempts/day = 110,574/s at 1.25 attempts per success; 7.64×10⁹ successes/day (5.14×10⁹ refresh + 2.50×10⁹ discovery); 11 fetch nodes | 15 fetch nodes (+$25k; `18_C4` N8) | **9.93×10⁹ attempts/day at 1.30** (CF-207 → ADR-054) |
| **Render** | 9.17×10⁸/day = 10,615/s; 12% of fetches; 166 nodes | contingent −$0.32M at C5's measured 3.46 s and 0.6 GiB (115 nodes), **not applied** (provision at 6 s until K2 measures) | gateway provisioned for page, user and subresource attempts (REQ-X2-08; ADR-004) |
| **Frontier and KV state** | 73.9 TB per copy; 12 KV nodes | 18 nodes (+$48k; exact URL index, CF-052; ADR-007's 121.9 TB) | **≈ 159.7 TB per copy and ≈ 24 KV nodes**, summing ADR-007 and ADR-012 once. ≈ 438 TB at ×3 if the Simhash tables stay ×2, else ≈ 479 TB (ADR-071 item 1) |
| **History** | 48.9 PB at 180 days; $335k/month | ≈ +$0.05M (standard ≈ 10.4 PB, cold $163k, read fees) | no DR copy of raw history at C0 (avoids ≈ $165k/month and ≈ 48.9 PB; ADR-007 D3, G2 C1) |
| **Processing** | 88,459 docs/s parse/extract/classify; ~10⁵ observation commits/s | — | **`stage_parse_per_s` = 70,602/s mean (91,752/s peak)** (ADR-009, DI-243); commits ≈ 9.1×10⁴ rows/s in ≈ 64 shard-commits/s (ADR-010) |
| **Content store** | 3.5 KB/doc → 350 TB per region; 184,179 reads/s → 36,836 GETs/s | — | one record formula: ADR-012's plus the units term, with `ir_overhead_ratio` once (1.16, p75 1.57 as sensitivity) (ADR-071 item 2); churn ≈ 3.4× E1's write rate (RK-265) |
| **Write GPUs** | 444 continuous (embedding 170, extraction 274); 10,664 write GPU-h/day | **540 provisioned** (+$0.48M); extraction focus windows −$0.51M | **457 continuous at C0** (+ CLS 13); **≈ 540 provisioned** (388–479 with claim gating); ≈ 672 at C1 and ≈ 718 at C2; a `resolve` stage for the ER verifier (ADR-019 item 3; ADR-073 §2) |
| **Read GPUs** | 270 (229 primary + 41 EU) | 279 vs 270 (+$45k), then heavy −35 (−$175k, DI-337), highlights +11–12 (+$60k, DI-347), `verify` +37 (+$0.19M, RK-169); net **+$0.12M** | **≈ 301–302**: Q 6 · H 166 · L ≈ 90–91 · V ≈ 37 · archive 2 (ADR-019 item 2) |
| **Web-index serving** | 46.1 TB RAM + 189.5 TB NVMe per replica; 55 shards; 5 replicas → 230.5 TB RAM; 275 nodes; $2.29M/month | — | **T2 tally ≈ 703.7 of 717 GiB (98.1%)**, alarm at 99%, block at 100%. Any new per-doc line needs a node delta. DI-334's views would add ≈ 5.7 GiB (≈ 709.4 GiB, 98.9%; ≈ 710.6 GiB with the host → site map), so they enter T2 RAM only after the `obs_id` lever, otherwise staying on NVMe or bringing a node delta (ADR-014 item 4; ADR-071 item 5). Recall floors: T0/T1 ≥ 0.95, **T2 ≥ 0.90** (Q-39(c)) |
| **Result cache** | 10% hit | — | **≈ 5%** (DI-320; ADR-033) |
| **Knowledge Engine** | tables 86.7 TB; hot set 13.1 TB per replica, 12 nodes per replica; 60 nodes; $556k/month | new KE lines: ER $90–115k, truth $21k, evaluation ≈ $90k (+$0.20–0.23M) | **8 RAM nodes per replica** (C0–C2 types ≈ 8.1–8.3 TB, 88–90% fill); 40 nodes ≈ $370.9k (**−$185.4k**); `product` warm tier 3 NVMe nodes ≈ $24.1k; net ≈ **−$161k** (ADR-030; G2 G) |
| **LLM tokens** | 8.0×10¹¹/day, **unpriced** | **$2.54M/month** on price-feasible routing (2.43×10¹³ tokens/month at $0.104 per 10⁶); all class S $2.13M; all M $41.5M; all F $82.9M | ≈ **7.77×10¹¹/day** (−3%) on I3's cascade; self-hosted Websets lane ≈ 38–63 GPUs (≈ 19–32 at the target cascade), not 65–108; synchronous share ≈ 0.79 becomes a derived output; provider capacity ≈ 56× one top self-serve tier, basis "negotiated with ≥ 2 providers plus the lane", UNVERIFIED (ADR-054 item 4; G2 B2) |
| **Regions** | replication 11.5 TB/day ≈ 1.06 Gbit/s ≈ $7k/month; seeding ≈ 599 TB ≈ 13.3 h at 100 Gbit/s | — | segments replicated to regions (ADR-015 item 6). C0 posture: EU spillover in FROZEN mode, 99.9%; a US standby is the 99.99% path, kept as a scenario column (ADR-056) |
| **Re-embed / migration** | 1.36×10¹⁴ tokens = 181k GPU-h; 45 h on 4,000 GPUs or 15 days on 512; ≈ $1.25M | $0.54M idle committed · $1.08M capacity blocks · **≈ $1.37M lifecycle** | ≈ **$1.39–1.41M** (≈ 246 h) on ADR-017's schedule. The 2,048-GPU, 4-day block, not G2's ≈ 1,080 GPUs ≤ 7 days (CF-229). KE blue/green ≈ $17k per region. Annual budget = 2 × the quoted lifecycle ≈ $2.7–2.8M (ADR-071 items 3–4; ADR-017 §2; ADR-020 §3) |
| **Labels** | — | — | one `human` group ≈ 296 annotator-hours/day across F3, F6, K1, K3; capacity lengthens gates, never weakens them (ADR-063) |

### 8.3 Latency, freshness and availability (server-side; PROPOSED)

| Target | Value | Source |
|---|---|---|
| Search `lite` / `auto` | p50 200 ms / 1.0 s; p99 600 ms / 2.5 s; deadlines 1 s / 5 s | `Y2` §6.3 (unchanged) |
| `deep-lite` / `deep` / `deep-reasoning` | p50 4 / 10 / 20 s; p99 8 / 30 / 50 s | `Y2` §6.3 |
| Contents cached · Answer | 150 ms / 600 ms · 2 s (TTFT ≤ 1.2 s) / 6 s | `Y2` §6.3 |
| L1i crawl → retrievable · L1c crawl → content-visible | p50 ≤ 5 min, p99 ≤ 30 min · p50 ≤ 2 min, p99 ≤ 10 min | `14_B3` D3 |
| LD2 discovered → first fetch · LR1 signal → refetch | fast-path p50 ≤ 2 min, p99 ≤ 15 min · p50 ≤ 2 min, p99 ≤ 15 min | ADR-059 §2 |
| L8 observation → claims · L9 mention → resolution · L10 input → statement | CPU p99 ≤ 10 min, vendor incremental p99 ≤ 15 min · automatic p50 ≤ 30 s · p50 ≤ 5 s, p99 ≤ 60 s | ADR-059 §2 |
| L6 KE queryable · L7 entity page (live lane) | p50 ≤ 5 s, p99 ≤ 30 s · p50 ≤ 10 min, p99 ≤ 60 min; backfill lag ≤ `B_max` = 7 days | `14_B3` D3; ADR-026 points 9–10 |
| KE warm tier (`product`) | KP-1 point 10 / 60 ms; KP-2 40 / 200 ms (hot 5 / 25, 20 / 80) | ADR-030 item 3 |
| RM0 receipt → decision · RM1 suppressed · RM2 purged | automated 0, owner ≤ 1 h, legal ≤ 5 business days · p99 ≤ 15 min · ≤ 30 days | ADR-059; `14_B3` D11 |
| Cancel | ack p99 ≤ 1 s; abort p99 ≤ 5 s; zero dispatches after cancel | ADR-059 §5; ADR-044 |
| Availability | 99.9% (30 days) for `lite`, `auto`, cached Contents, Find Similar, job APIs, webhooks; 99.5% for deep tiers and Answer | ADR-056 item 2 |

Exa's published tier figures are mostly client-side p50s and are never our targets (REQ-A4-10; CF-012, CF-014).

### 8.4 Cost (list unless stated; price book v1)

| Line | Worksheet v1 | K4 (`55_K4` §1.3) | X2 |
|---|---|---|---|
| Infrastructure excluding LLM | $8.25M/month; $0.785 per 10³ requests | ≈ **$8.68M** reconciled (+5%); $4.13M committed on the B2 basis, ≈ $4.35M reconciled | the row "$8.25M … LLM unpriced" is **superseded**, and v2 gives `cost_total_ex_llm`, the LLM line and `cost_total_with_llm` at a pinned price-book version (ADR-054 item 5; INV-191) |
| LLM | unpriced | ≈ $2.54M/month | lane and token deltas above |
| Total COGS | — | ≈ **$11.2M list / ≈ $6.9M committed**; LLM 23% / 37% | not recomputed here; v2 computes it |
| Per 10³ external requests | $0.785 excluding LLM | $1.07 list / $0.66 committed | — |
| Per tier, fully loaded per 10³ | — | `lite` $0.34 · `auto` $0.49 · `deep-lite` $4.35 · `deep` $13.0 (margin −8% at list) · Answer $1.09 · Contents $0.29 per 10³ pages | premium SKUs: class S within Exa-like prices, none at C0 (ADR-058) |
| Hand-offs nobody priced | — | judge tokens, eval frames, comparison adapter, telemetry ceiling, US standby (`Y11` §6.6 synthesis arithmetic) | added as v2 rows; the standby as a scenario column (ADR-054 item 6) |

**Thesis T9 (CF-202), partly confirmed.** Serving search is cheap per request, but its RAM fleet is the largest infrastructure line, and model-class routing is the largest single lever (`55_K4` DD7; ADR-054 item 5).

**X2 corrections that no total yet includes:**
- KE −$185.4k gross (−$161k net);
- read pool ≈ 301–302 GPUs against K4's 279;
- KV ≈ 24 nodes against K4's 18;
- tokens −3%.

A hand-summed new total would break INV-191's reproducibility rule, so this file gives none.

### 8.5 The reference build (v0 column; `13_B2` §6; `61_X4` §1.3)

| Quantity | v0 | Design point |
|---|---|---|
| Served docs | 5×10⁶ | 10¹¹ |
| External req/s, mean / peak | 5 / 15 | 4,000 / 10,000 |
| Index RAM per replica | 2.3 GB (9.5 GB NVMe) | 46.1 TB |
| Crawl history | 260 GB | 48.9 PB |
| Infra $/month, excluding LLM | $5.3k | $8.25M (v1) |
| Live crawl budget | 321,429 attempts/day | 9.55–9.93×10⁹/day |

**v0 fits on one host with one small GPU** (`13_B2` §6). X4 makes that host the S0–S3 envelope (`61_X4` §1.3, DI-192). Its corpus is GC-2, a 5×10⁶-document, host-clustered sample of one pinned open-crawl archive (≈ 220 GB of WARC, addressed by locator), plus the fixture web (`61_X4` Verdict 7).

---

## 9. The stack (X3) and the build ladder (X4), in brief

### 9.1 The stack recommendation (`60_X3`; ruled at G2, Q-7)

This subsection is the one place in this file that names technologies, because it reports X3, the row Q-7 assigns to name them.

- **Languages (D3).** Rust for every service and engine; Python for the model plane, the evaluation plane and the SDK; TypeScript only for the render worker, the TypeScript SDK and the MCP adapter.
  - **Why.** The hot path is memory-bound and byte-priced: 1% overhead on the 230.5 TB index fleet is ≈ $18.5k a month. Parsing must be native: a 25 ms budget against a measured 121 ms for a Python cascade (CF-070). Exa's own engines are Rust (E1).
  - **Runner-up and switch.** Go for control-plane services, if Rust tickets' first-pass CI-green rate falls below 0.7× Python's for language reasons (`60_X3` Verdict 1).
- **HD-4 made operational (D4, §5.1).** Build a component when its contract *is* its mechanism, when it is a top-four cost lever, or when an off-the-shelf product would need its semantics re-implemented around it. Otherwise buy.
  - **Built:** the lexical, vector, filter and publication engines; the request runtime; the derivation control layer; the KE query engine (on the same crates); the durable job runtime; the LLM gateway; the fetch gateway; the extraction core.
  - **Bought:** object storage, the table format, coordination, the relational store, the crawl-state KV, the inference engine, the browser, the DNS resolver, observability and infrastructure.
- **The picks (§5.2, 31 rows):**
  - Lance for tables (closes OQ-131);
  - etcd for coordination (CT-358) and, as a separate cluster, the removal quorum;
  - PostgreSQL for the job store, ledgers, registries, metering and work queues;
  - TiKV for the crawl-state KV at scale-out, with embedded RocksDB until then (closes CF-002's product question);
  - vLLM for every model role, behind a custom CT-016 envelope;
  - Chromium via Playwright for rendering;
  - DataFusion for in-process relational batch;
  - no Spark, Flink or Ray in the C0 default stack (CF-032);
  - no agent framework in the product path (D12).
- **Adapters and the licence gate (D1, D2).** Every bought stateful component sits behind an adapter trait with a conformance suite and an in-memory fake (INV-194). A licence and maintenance gate excludes source-available licences and archived projects (INV-195).
- **Prototype path (D15).** v0 is one Rust workspace built as one multi-role binary on one host. Its only external processes are PostgreSQL and etcd, plus a single-GPU vLLM or a deterministic fake model server. Every custom engine has an oracle mode (exhaustive scoring, flat exact search) that later optimised paths must equal (INV-196).
- **For the operator at G2:** §10 group H.

### 9.2 The build ladder (`61_X4`)

- **Ten stages on two tracks, as a DAG with one gate per stage (D1; §5.1):**
  - **Round 1, C0 on one host:** S0 Search + Contents (work packages S0-A…S0-K) → S1 Entities → S2 Synthesis, Answer and the deep tiers → S3 Agent + Websets → **MG-C0**.
  - **Round 2, extensions at reference scale:** S4 (C1) and S5 (a read region, `ref2`) fork from MG-C0; S6 (C2) needs both; S7 (C3) follows S6.
  - **Round 3, hardening:** S8 (scale-out in one region) and S9 (the design-point topology), emitted as skeleton tickets behind the operator's MG-PROD.
  - **Edges:** S0→S1→S2→S3→MG-C0; MG-C0→S4, S5; {S4, S5}→S6→S7; {MG-C0, MG-PROD}→S8; {S8, S5}→S9.
- **One ADR moves one dependency.** ADR-032 puts the deep loops in serving, so SC-B1-02 depends on the LLM gateway, not the job runtime, and lands in S2 (CF-234).
- **Global stage ids (D2).** Plane notes' local labels resolve through one alias table: "S1 (multi-node)", "Mid", "prior (10⁹)" and "C0 at scale" all mean **S8** (§5.4; CF-233). The ledger row's example order is superseded: Contents and highlights are S0 (CF-235).
- **Hooks (D3; §5.5; Q-2).** A production-hardening hook has three parts:
  - a contract that is already the design-point one;
  - a configured-off path;
  - a deterministic-simulation scenario that runs it at **N ≥ 2 at least nightly** (INV-199).

  Sharding, replicas, fencing epochs, leases, regions and quorums are all exercised in-process from S0.
- **Tests (D5, D6).**
  - The mix is ≈ 80/15/5 small/medium/large by count. Deterministic simulation carries the invariants, and the invariant harness asserts every unmerged row (REQ-X2-80; INV-203).
  - **Merge is gated by determinism.** An unversioned behaviour change blocks the merge (INV-198).
  - **Activation is gated by evaluation.** A versioned change merges dark and activates only through K1's gate (REQ-K1-01).
  - **At v0.** The blocking signals are census checks, the determinism canary and public-qrel tripwires. Judged slices stay monitors until a judge is calibrated and a slice reaches min_n (D9).
- **Golden corpora (D7, D8; Q-15).** GC-0 is the hermetic fixture web, and GC-2 is the 5×10⁶-document open-crawl sample. A **live polite crawl** of ≤ 10⁴ approved hosts sits behind MG-LIVE. The five X1 walks run as golden tests (REQ-X1-01).
- **Repository (D4).** One repository with the spec, a `contracts/` package as the single source of every CT schema, and one version of every dependency (INV-197).
- **Decompose-spec handle (§5.12).** Part XV carries, as data:
  - the stage registry (CT-381) and each REQ's `stage:` tag (default by owner row: §5.3);
  - 12 milestone gates (MG-LIVE, MG-S0, MG-S1, MG-S2, MG-C0, MG-S4…S7, MG-PROD, MG-S8, MG-S9);
  - 11 human prerequisites (HP-1…HP-11);
  - the cross-cutting invariants (INV-1…18, INV-X4-a…g);
  - the out-of-scope list.

  Rough size: C0 ≈ 85–115 tickets, extensions ≈ 40–60, hardening ≈ 40–60 skeletons (E5).
- **Q-39 in the ladder.** (a) sits in the MG-LIVE suite, (b) in S0-B's key state machine, (c) is wired at S0 and binding at S8, and (d) is the warm tier at S7 (`61_X4` header).

### 9.3 Where X3 and X4 meet (OQ-445: X4's `[X3-…]` marks resolved against X3)

| Mark | What X4 waits on | X3's decision | Status |
|---|---|---|---|
| X3-a | languages; schema IDL and code generator | D3 (Rust, Python, TypeScript); REQ-X3-06: CT types in one `contracts` crate, protobuf internally and OpenAPI publicly, generated or checked in CI | resolved |
| X3-b | hermetic, cacheable, one-version build; CI runners incl. one GPU runner | one Rust workspace; a shared target cache in CI "(X4 sizes it)"; hermeticity through fakes (D1, D3 failure mode, D15) | **partly**: no build tool is named for hermetic, cacheable actions across the Rust, Python and TypeScript trees (`61_X4` F7, A-X4-1) |
| X3-c | table and storage engine; object store and local emulator | D5 Lance; `object_store` on the local filesystem in v0 (§5.2 rows 1–2) | resolved |
| X3-d | embedded ordered KV; coordination, 1- or 3-voter local | D8 embedded RocksDB at S0–S3; D7 etcd (1 node in v0) | resolved |
| X3-e | lexical and vector engines, custom vs. library | D9 custom crates with oracle modes | resolved |
| X3-f | job store and durable runtime | D12 hand-rolled runtime on PostgreSQL ledgers | resolved |
| X3-g | browser engine and sandbox | D13 Chromium via Playwright, service workers blocked, every request through the gateway | resolved |
| X3-h | inference server and model picks | D11 vLLM; the embedding bake-off stays G2 D11's, run in S0-H | resolved (engine); models by the bake-off |
| X3-i | LLM providers behind the gateway | "an external LLM provider" (D15), with no named provider; K4's price book prices two (`55_K4` F5) | **open**: HP-5 supplies accounts and a cap |
| X3-j | telemetry stack | OpenTelemetry, Prometheus, Jaeger (§5.2 row 27) | resolved |
| X3-k | local substrate; multi-node deploy target | containers for PostgreSQL and etcd at S0; Kubernetes + KEDA at scale-out (D15; row 29) | resolved |

**Stage vocabulary.** X3 D15 labels its prototype path "S0 vertical slice, S1 contents and highlights, S2 knowledge and entities, S3 agentic jobs, S4 scale-out". That is the ledger row's superseded example order (CF-235). Read through X4's alias table (§5.4), each X3 label becomes:

| X3 D15 label | X4 stage |
|---|---|
| S0 vertical slice | S0 |
| S1 contents and highlights | S0 |
| S2 knowledge and entities | S1 |
| S3 agentic jobs | S2 (LLM gateway) and S3 (runtime) |
| S4 scale-out | **S8** |

X3's "TiKV at S4", "distributed products enter at S4" and "optimised paths gated at S4" therefore mean **S8** in Part XV (§13.3 item 1).

---

## 10. G2 items, each with a recommended default

**What G2 ratifies** (meta-plan §8: walkthroughs clean, contracts reconciled, stack decision ratified, build ladder accepted):
- HLD v2 (§4, §5);
- the 73 ADRs, all `Proposed`;
- invariant register v2 (§6) and the contract map (§7);
- X3's stack (§9.1) and X4's ladder (§9.2).

**G2 is non-blocking (Q-26).** Drafting proceeds on every default below. Overruling one changes at most the ADR point named, or, for the stack, only Part XIV and the matching technology cells of X4's ladder (`60_X3` Verdict 8).

**Count.** 66 items: X2's 56 (groups A–G), X3's 5 (H) and X4's 5 (I). **No X2 item contradicts a ruled HD or §Q entry** (`59_X2` §6). X3's and X4's items are q-candidates that each carry a recommended default, and none blocks drafting (`60_X3` Verdict 8; `61_X4` Verdict 10).

**A. Ratify the Q-41(f) working defaults (9)**

| # | Item | Recommended default | ADR |
|---|---|---|---|
| A1 | Removal across regions (OQ-369, CF-191) | cross-region quorum (2 home + 2 EU voters + a witness voter in the home jurisdiction's DR region) holds the suppression set and its heartbeat; adds from any region, lifts leader-issued by id; fail closed only on heartbeat age > `D_max`. **HD-10 gains one stated exception** | ADR-048 |
| A2 | Region-loss posture (OQ-368, CF-193) | EU spillover in FROZEN mode, 99.9% for C0; a standby is the 99.99% path; lever #7 stays blocked | ADR-056 |
| A3 | Judges above the write-pool cap (OQ-356) | judges of any class through the Q-30 gateway, independent of the judged model, never fed tenant text | ADR-061 |
| A4 | Comparison adapter (OQ-357) | designed; run only under an explicit grant and K3's terms check; one pass ≈ $175 > the $10 cap, so a smoke slice only and no cap raise now | ADR-062 |
| A5 | Label capacity (OQ-358, OQ-186, OQ-222) | one `human` group ≈ 296 annotator-hours/day; capacity lengthens gates, never weakens them; `annotator_usd_per_h` a placeholder | ADR-063 |
| A6 | Opt-in eval logs (OQ-239) | C2, region-confined, never on by default; a separate `eval_exploration` flag for randomised plans | ADR-064 |
| A7 | Erasure scope (OQ-375) | global; region scope only for region-mapped court orders and tenant-region bases | ADR-052 |
| A8 | Commitment posture (OQ-380, OQ-143) | `55_K4` D2's portfolio; a 12-month floor ceiling, 1 year as the sensitivity case; block rate $5.97 per GPU-hour | ADR-057 |
| A9 | Premium synthesis SKUs (OQ-381) | class S within Exa-like prices; no premium SKU at C0; a shortfall goes to a self-hosted mid class or a priced SKU, never a silent upgrade | ADR-058 |

**B. Ratify an interpretation and two low-stakes rows (3)**

| # | Item | Recommended default | ADR |
|---|---|---|---|
| B1 | HD-9 boundary (11 OQs) | fitted scalars, calibrators, wrappers, centroids, rotations and PQ codebooks are configuration in four declared classes (C-policy, C-stats, C-index, C-rules), gated by K1; weights never change; the ≤ 1.5B cap binds bulk extraction only, and the ER escalation band (≤ 0.5%) runs through the gateway on class M | ADR-060 |
| B2 | Provider LLM capacity (OQ-287) | report the ≈ 56× self-serve gap as a check row; basis "negotiated with ≥ 2 providers plus the self-hosted lane", UNVERIFIED | ADR-054 §4 |
| B3 | Compute-unit publication (OQ-268) | publish the CU (alias ACU) weights: $0.10 billed; COGS ≤ $0.04 internal | ADR-055 §5 |

**C. Decide; defaults recorded (24)**

| # | Item | Default | ADR |
|---|---|---|---|
| C1 | DR copy of raw crawl history (OQ-133) | no at C0 (≈ $165k/month and ≈ 48.9 PB avoided); Snapshot and history pause on home loss | ADR-007 D3 |
| C2 | Snapshot in read regions (OQ-134) | home only at C2, refused before metering elsewhere; EU pins in scope | ADR-007 D2 |
| C3 | Domain filter semantics (OQ-334) | bare host = host + `www.`; `*.d` = subdomains + apex; byte-prefix paths; versioned policy (+ probe) | ADR-013 §8 |
| C4 | South-East Asian segmentation (OQ-317) | UAX #29 at C0, per-script recall flagged; dictionary segmentation at C1 | ADR-013 §9 |
| C5 | Bake window (OQ-155) | 72 h on T0 + T1 after the last regional cutover; T2 contracts at cutover | ADR-017 §6 |
| C6 | PDF/OCR budget (OQ-103) | yes at C2 (≈ 42 GPUs); the publication OCR backfill (≈ 278k GPU-hours) is a separate impact plan the operator approves | ADR-019 §4 |
| C7 | Embedding-model licences (OQ-321) | permissive OSI only, registry-wide; a licence loss means `revoked` plus a forced migration | ADR-020 §2 |
| C8 | Migration budget and cadence (OQ-322) | ≤ 2 planned re-embeds a year at 2 × the lifecycle (≈ $2.7–2.8M/year); ≤ 1 a month; forced ones outside | ADR-020 §3 |
| C9 | Licence-limited vendor facts (OQ-172, OQ-221) | corroborate only; never carry a public statement, never cited, never a ranking or Resolve feature; filters only with a `filter_use` grant | ADR-023 §5 |
| C10 | KE quality estimates (OQ-224) | internal only at C0 | ADR-024 §6 |
| C11 | Disputes in `compat` (CF-107, OQ-199) | omit a disputed single-valued field unless it leans (P ≥ 0.6, margin ≥ 0.2); `extended` lists `disputes[]` | ADR-029 |
| C12 | Semantic answer cache (CF-125) | none; at C1, opt-in candidate reuse within one session, same (R, M) and `FilterSpec`, never for QC-02/07/08 (amends HLD v1 §8 D10) | ADR-033 item 5 |
| C13 | Publisher snippet controls (OQ-256) | honour `nosnippet`, `max-snippet`, `data-nosnippet` in query-dependent excerpts; `record_only` for Contents `text` | ADR-037 item 3 |
| C14 | Code version policy on Search (OQ-294) | none at C1; `strict` internal; an `extended` hint is a C2 candidate | ADR-039 item 1 |
| C15 | Unlicensed repositories (OQ-295) | same posture as other pages; source files not indexed before C2, then only under a licence ruling | ADR-039 item 2 |
| C16 | Code-example index (OQ-300) | C2, gated by S-QC09's example-recall gate | ADR-039 item 3 |
| C17 | Secret read-back in `compat` (OQ-302, CF-152) | from a sealed secret: admin host only, audited, rate-limited, per-team opt-out; `extended` omits it | ADR-040 §5 |
| C18 | Durable ZDR intermediate state (OQ-286) | yes, encrypted per job, crypto-shredded at terminal + 10 min | ADR-045 §6 |
| C19 | Billing `insufficient_evidence` Answers (OQ-262) | bill a delivered 200 after synthesis; empty-gate answers zero-priced | ADR-047 §1 |
| C20 | Unsupported statements (OQ-265) | drop them; an `extended` annotate option at C1 | ADR-047 §2 |
| C21 | A code-execution tool (OQ-270) | none before C2; then a sandboxed, network-less calculator behind K1 evidence | ADR-047 §5 |
| C22 | Contact enrichment (OQ-271) | a CT-056 provider at C2 with ZDR eligibility and per-team opt-in; no first-party harvesting | ADR-047 §5 |
| C23 | Websets for ZDR-default residency teams (OQ-284) | Exa-exact refusal under ZDR; opting out of ZDR enables in-region Websets | ADR-047 §6 |
| C24 | HD-8 write-back (OQ-285) | opt-in at C3: public cited evidence only, de-identified, ≥ 24 h delay, k ≥ 2 independent jobs | ADR-047 §7 |

**D. Counsel readings (4).**
- **D1.** No per-item GDPR Art. 19 notice at C0. An `extended` event is reserved (ADR-053 §2).
- **D2.** Indexing is not TDM. Extraction and generative use are (ADR-053 §6).
- **D3.** No data-broker registration is assumed at C0. DROP ingest is a C2 extension, off by default (ADR-053 §7).
- **D4.** A transparency report is internal at C0. If it is published, it carries aggregates only, with a minimum cell of 10 (ADR-053 §8).

**E. Confirm (14).**
- **E1.** Job-originated URLs use `subpage` robots mode, failing closed on UNKNOWN (ADR-003 D2).
- **E2.** Region-pinned tenants never write back home (ADR-002 D1).
- **E3.** A 304 satisfies `maxAgeHours: 0` only on hosts with validator reliability ≥ 0.99 (ADR-005 D2).
- **E4.** A 25% partition floor per read region (ADR-005 D4).
- **E5.** Erasure hides sole-support derived fields in job outputs, and a takedown removes quotes and citations (ADR-049 §5).
- **E6.** Value-correction intake is internal at C0, with a public `extended` surface at C1 or later (ADR-051 §4).
- **E7.** The usage mapping applies per surface, including Contents (ADR-050 §3).
- **E8.** Corrections are enumerated into tenant outputs, never rewritten (ADR-051 §6).
- **E9.** No clear-text escrow of erasure suppressions (ADR-053 §3).
- **E10.** Salted do-not-resurrect keys, kept while the suppression is active (ADR-053 §4).
- **E11.** No personal contact data on shared person entities (ADR-053 §5).
- **E12.** The seven contract-owner rulings (ADR-069).
- **E13.** Head-copy replacement on Search, and HIPAA omitted freshness as cache-only (ADR-072).
- **E14.** "Lane" and "witness" are qualified in normative text, plus the seven hand-off closures (ADR-073).

**F. One Q-12 probe grant (1).** Read-only calls within the $10 cap, estimated well under $1 in total. *Default:* grant it once. Each default stands until a probe contradicts it (`59_X2` §6 F). The probes:
- X1-G-23 (`canceledReason`);
- X1-G-55 (the 19 Websets event types and the cancel path);
- OQ-263 and OQ-264 (Answer citations and `outputSchema` limits);
- OQ-334 (domain semantics);
- OQ-105 (verbosity);
- OQ-110 (a date filter on undated results);
- OQ-121 with OQ-247 (syndication and same-site);
- OQ-257 (highlight order);
- Y8-X7 (`type: neural`);
- OQ-234 (a name-only query under language filtering).

**G. Informational (1).** Q-39(d) as applied: the KE hot set lands at 8 nodes per replica (−$185k gross, ≈ −$161k net), not the 7-node −$232k end of the ruling's range, because F3's 0.48 TB of replicated rows does not fit in 7 nodes. *Default:* accept 8 (ADR-030).

**H. Stack (X3, 5; OQ-433…437).** Overruling one changes only Part XIV and the matching X4 cells.

| # | Item | Recommended default | Source |
|---|---|---|---|
| H1 | Language preference (OQ-433) | Rust for services and engines; Python for the model and evaluation planes; TypeScript at three edges; Go the runner-up for control-plane services | `60_X3` D3 |
| H2 | Self-run TiKV vs managed DynamoDB for crawl state (OQ-434) | self-run, behind the `CrawlStateStore` adapter. The decision is made at scale-out (X4 S8). Managed is ≈ 2.9× at on-demand list | `60_X3` D8, N8 |
| H3 | Reference cloud (OQ-435) | AWS, consistent with K4's price book; the core path uses no proprietary API | `60_X3` §5.2 row 29 |
| H4 | Licence policy (OQ-436) | OSI-permissive allowed; weak copyleft as unmodified tooling; strong copyleft out of process only; source-available excluded | `60_X3` D2 |
| H5 | removed (Q-43(b); OQ-437 closed) | — | `60_X3` D16 (withdrawn) |

**I. Ladder (X4, 5; OQ-440…444).**

| # | Item | Recommended default | Source |
|---|---|---|---|
| I1 | Q-15, the S0 corpus (OQ-440) | **both**: the GC-2 open-crawl sample and a bounded live polite crawl, on top of the fixture web | `61_X4` D8 |
| I2 | Authorise the live crawl (OQ-441) | ≤ 10⁴ approved hosts plus operator-owned canaries, ≤ 321,429 attempts/day, behind MG-LIVE (HP-3, HP-4); otherwise minimal live mode | `61_X4` D8 |
| I3 | Label budget for the reference build (OQ-442) | ≈ 5,000 labels before MG-S2 | `61_X4` OQ-X4-3 |
| I4 | Round 3 funding (OQ-443) | keep S8–S9 as specified skeletons until MG-PROD | `61_X4` D11 |
| I5 | One repository for spec and code (OQ-444) | yes | `61_X4` D4 |

---

## 11. Failure modes & drills (whole system)

**Twelve cross-plane failure drills**, each read against v2:

| # | Inject | What it discriminates | v2 mechanism |
|---|---|---|---|
| 1 | lexical on release n+1, vector on n | binding to one manifest | INV-11; ADR-034's bindability per (R, M) |
| 2 | partition the old committer, start a new one | fencing at the resource | INV-12; CT-358; INV-179 |
| 3 | removal while a pin, cursor or cache entry is live | read-time deny on every path | INV-4; ADR-049 copy classes; the cache key carries no epoch and a hit is deny-filtered (ADR-033) |
| 4 | one of ~47 shards slow | hedge, sub-deadline, partial | R4; hedges only to replicas bindable for (R, M) (ADR-034) |
| 5 | a news spike while write GPUs are out for 1 h | publication never waits on GPUs | ADR-019's reserved tier; T0 vector lag ≤ 1,800 s with lexical retrievability (ADR-032 item 5) |
| 6 | an extractor release strips bodies on one CMS | recompute from observations | INV-1, INV-2; repair order CT-159 |
| 7 | a CDN challenges every crawler request | never evade | INV-37; the `challenge(kind)` outcome (REQ-X2-06) |
| 8 | a hot `maxAgeHours: 0` URL behind a slow origin | one flight | INV-38; ADR-005 D1 (coalescing is a mechanism) |
| 9 | a bad merge bridge | reversible identity | INV-82, INV-83; ADR-022 |
| 10 | a stalled KE partition watermark | one read timestamp | `t_safe(scope)`; ≤ 50 ms wait then `backend_lag` (ADR-028 (c)) |
| 11 | a worker killed mid-LLM call (and 64 steps racing for the last $1) | two ledgers, no double bill | INV-6, INV-138; CT-379 chunks (ADR-043) |
| 12 | a provider reprices overnight | forward-only price book | INV-190; ADR-055 |

**What convergence added** (`59_X2` §7.8; ADR-059 §6; ADR-073 §5):

| Drill | Inject | Expected v2 behaviour | Source |
|---|---|---|---|
| Home-region loss | home unreachable from the EU for 30 min | EU serves in FROZEN mode with `INDEX_FROZEN`; removal keeps working through the quorum and fails closed only on heartbeat age; spend continues on the `HOME_OUTAGE` journal | ADR-056; ADR-048; ADR-043 §5; ADR-038 |
| DR restore with a recent cancel | restore a job store across regions within its RPO | the restore fails closed for cancels and does not resurrect a cancelled job | ADR-044 §10; ADR-073 §5 |
| Home loss during a Websets run | the lease broker loses the home ledger mid-run | `HOME_OUTAGE` journal, then reconciliation; envelope bounds hold | ADR-043 §5; ADR-073 §5 |
| I4-FD-6 cancel drill | cancel with ≥ 30 calls in flight | ack p99 ≤ 1 s, abort p99 ≤ 5 s, zero dispatch after cancel | ADR-059 §6; ADR-044 |
| Embedding cutover under traffic | home on model B, EU on A for a day | Rule T binding per (R, M); dual-view releases; per-replica residency before activation | ADR-016; INV-164 v2; walk (e) |
| Takedown on a mirrored canonical | a takedown names the canonical of 40 mirrors | probe on source keys across copy classes; field-level filter on entity pages | ADR-049; walk (d) |
| T2 RAM pressure | a new per-doc feature lands on T2 | the tally alarms at 99% and blocks at 100%; no silent fit | ADR-014 item 4; ADR-071 item 5 |

**The five X1 walks are the composition drills, and they run as golden tests (REQ-X1-01):**
- (a) a URL to a cited result;
- (b) a vendor row plus a page to an entity answer;
- (c) a Websets job with cancellation;
- (d) a correction and a takedown;
- (e) an embedding migration under live traffic.

---

## 12. Summary and misreadings

### 12.1 In brief (the whole system)

> Exa is a search engine whose customers are programs, so we start from the contracts: ranked documents and typed entities for long queries, page contents under a cache-age freshness policy, latency tiers from about 200 ms to tens of seconds, and durable agent jobs with budgets, stop reasons and cancel. We size it at Exa's scale: 10¹¹ served pages out of 2×10¹² tracked URLs, nearly 10¹⁰ fetch attempts a day, and 4,000 requests a second on average with 10,000 at peak.
>
> The shape is two serving stacks on one shared substrate. A shared crawler writes immutable observations. One table platform runs streaming appends and backfills, and selection admits each document into exactly one value tier before it is embedded. The web-index stack publishes a fenced release manifest about every minute. The Knowledge Engine reads a change feed of every processed document, extracts per-source claims, resolves entities reversibly, and serves typed queries at one safe timestamp. Entity pages come back into the web index through a renderer the index stack owns, so each release records exactly which KE version it shows.
>
> A request checks an exact-repeat cache, then binds one read set: one release, one model set, one KE version and the current removal epoch. Only then is it classified, and its requested type fixes the tier. It fans hybrid retrieval out over about 47 shards with deadlines and hedging, filters removed documents before any cut, fuses, reranks 50 then 15 on a shared GPU plane, and hydrates exactly the observation it ranked. Agentic products own no index: one durable runtime, with two ledgers, spend leased in chunks and a cancel fence, calls search as a tool.
>
> Three rules keep it correct. Publication is a fenced, forward-only pointer. Removal is a deny set held by a cross-region quorum, checked on every read path and every derived copy, and never pinnable. Effects are exactly-once over at-least-once delivery. The money goes to serving RAM, extraction and rerank GPUs, and tokens: $8.25M a month of infrastructure at list on the worksheet, about $8.7M reconciled, plus about $2.5M of LLM tokens.

*Sources:*
- contracts: `11_B1` Verdict;
- populations and load: `13_B2` §3, CF-207;
- shape: HD-1, HD-2, HD-12, ADR-010, ADR-026;
- read path: ADR-032 item 1, ADR-034, ADR-035, ADR-037;
- agentic: ADR-043, ADR-044;
- rules: `14_B3` D6, D11, D12, ADR-048, ADR-049;
- cost: `55_K4` §1.3–§1.4 under Q-41(c).

### 12.2 The longer version

**Requirements and contracts.** The customer is a program, so the contract is about predictability (`11_B1` §7).
- Tiers are capability profiles, and `type` fixes the tier. Inference never escalates or demotes it (ADR-032 item 2).
- Freshness is a per-request policy. `maxAgeHours: 0` means a fetch within 60 s of the request, and a newer stored head may replace a stale indexed copy, with disclosure (ADR-005 D1; ADR-072).
- Every degradation is disclosed (INV-8). Async work runs on one durable job model with reserved budgets, typed stop reasons and a cancel that settles within 5 s (ADR-044). Entity ids survive merges (INV-9).

**The numbers that choose the design** (with the corrections of §8).
- Three populations, never ratioed: 10¹¹ served, 2×10¹² tracked, 1.41×10¹² history rows.
- 110,574 fetch attempts/s against the 1.45M/s a daily refresh would need, so refresh is a value-tiered portfolio. With 1.30 attempts per success, the attempt line is 9.93×10⁹/day (CF-207).
- ≈ 46 TB RAM + 190 TB NVMe per replica × 5. T2 sits at ≈ 98% of node RAM, so every new byte per document needs a node delta (ADR-014).
- 47 shard RPCs mean only 62.6% of executions see every shard on time.
- Read GPUs ≈ 301–302 and write GPUs ≈ 540 provisioned (ADR-019).
- $8.25M/month list excluding LLM (≈ $8.68M reconciled), plus ≈ $2.54M of tokens, from $2.1M to $41M by model class.

**The shape** (§4.1).
- **Shared:** acquisition with two fetch identities; an immutable observation layer; one table substrate drawn as a DAG with selection before embedding.
- **Web index:** value tiers T0/T1/T2 → a manifest about every minute, naming its model set and router release → replicas. G5 also owns the entity-page renderer.
- **Knowledge Engine:** FC-1 → per-source claims → reversible ER → truth → revisions at one commit timestamp → a query engine. Reads take `t_safe(scope)` = min over the plan's partitions of max over replicas. `product` entities sit on a warm tier.
- **Around them:** a shared GPU plane with one class register, agentic products that own no index, and cross-cutting removal, evaluation, observability and cost.

**The read path and routing** (§4.4.2).
- **Order.** Admit → exact-repeat cache keyed by (tenant, R, M) → bind per (R, M), with `h_min` per region → classify with a four-stage cascade → plan.
- **Additive routing.** The lexical and dense baseline over the bound release (including fresh L0 segments) is always present. Classes add KE, geo, live or version generators.
- **Ranking.** The deny filter runs inside fusion before any cut. Rerank 50 → 15 from one-GET IR records, with the usage gate before any generative packing.
- **Enumeration.** "All companies that …" gets `RESULTS_NOT_EXHAUSTIVE` on synchronous Search and goes to Websets.

**Write path, consistency and freshness** (§4.4.1, §4.5).
- **Web index.** Create-only observation packs → one fenced shard commit with the outbox → streaming selection → embedding → a release with per-document agreement, published by fenced CAS and activated per region. L1i ≤ 5 min p50.
- **KE.** Claims → resolution → statements, on the lane chain L8 → (L9) → L10 → L6, measured end to end on canaries and never by adding quantiles. The renderer's progress rows define `ke_cut = (ts, D)`.
- **Removal.** A quorum-held deny set; RM1 ≤ 15 min; purge ≤ 30 days; replicas fail closed only on heartbeat age.

**Failures, trade-offs, evolution.**
- **Drills (§11):** a half-published release; rollover mid-request; a zombie publisher; removal through derived copies; a stalled KE partition; home-region loss in FROZEN mode; a cancel with 30 calls in flight.
- **Trade-offs:**
  - release alignment means Search's entity value can trail Contents by L7;
  - T2 at 98% RAM forces a lever or a node delta for any new byte per document;
  - the EU replica runs 99.9% with spillover, not a hot standby.
- **Evolution:** v0 on one host; C0 as S0 Search + Contents → S1 entities → S2 synthesis → S3 Agent and Websets; then C1, a read region, C2, C3; scale-out and the design-point topology behind MG-PROD (§9.2).

### 12.3 *(omitted from the public edition)*

### 12.4 Misreadings to avoid

1. Quoting worksheet v1 numbers without the reconciled value beside them, or a hand-summed "new total" (Q-41(c); INV-191).
2. Saying the router may escalate `auto` to a deep loop. It may not: `type` fixes the tier (ADR-032 item 2).
3. Putting the deny epoch in the result-cache key. It is not there; a hit is filtered against the current deny set instead (ADR-033; CF-123).
4. "Removal is a deny set, so it is done." Derived copies need source-key probes (ADR-049).
5. Calling the 0.90 T2 recall floor a quality guarantee. It is an index-recall floor guarded by per-slice end-to-end gates (ADR-014; Q-39(c)).
6. Treating statements, per-source claims and witnesses as one population (ADR-021).
7. Any Exa internal (a KE substrate, a delta index, the state-store product) stated as fact. All are unknown (`Y1` §3.3).
8. Naming a technology outside the stack discussion before G2 rules (Q-7). The spec names the mechanism and offers the product as one option.

---

## 13. Open questions, risks and contradictions

### 13.1 Open items that affect Parts 0–XV

| # | Item | Hedge until it closes | Id |
|---|---|---|---|
| 1 | **Worksheet v2 has not been regenerated.** ADR-054's change set is unblocked; every input is in §5.10 | two numbers per contested line (§8); INV-191 "fails today" | ADR-054; RK-256 (materialised); `59_X2` Open question 1 |
| 2 | The field-level removal filter needs the renderer's per-field provenance | whole-page fallback over-hides entity pages until then | RK-266; `59_X2` Open question 3 |
| 3 | Measurements that several ADRs depend on: gateway CPU per subresource, `rendered_dom_bytes`, T2 reads per shard-query and the `obs_id` lever, ER verifier GPUs, `support_keys_per_rendered_doc`, EU N−1 T0 load, provider LLM capacity | each ADR's revisit trigger names its threshold; K1 or K2 measures at v0 | `59_X2` Open question 4; RK-258, RK-270, RK-179 |
| 4 | Design-point class mix | B6's mix stands until K1's v0 campaign; then a v3 regeneration | ADR-054 item 3; OQ-057 |
| 5 | X3/X4 open rows | owner-local crawl state (OQ-438), PDF P0 binding licence (OQ-439), GC-2 domain count (OQ-446), CPU-runtime certificates for rerankers (OQ-447) | `60_X3` Open questions; `61_X4` Open questions |
| 6 | Twelve Q-12 probes whose defaults stand until contradicted | G2 F | §10 F |

### 13.2 Risks (whole-system)

| RK | Risk | Rating | Mitigation in v2 |
|---|---|---|---|
| RK-004 / Q-31 | quality gap against Exa's trained models under HD-9 | tracked | K1 measures; ADR-060's configuration classes |
| RK-179 | provider LLM capacity ≈ 56× one self-serve tier | high / high | ≥ 2 negotiated providers plus the self-hosted lane (ADR-054 item 4) |
| RK-209 | T2 RAM at ≈ 98–99% | medium / medium | ADR-014's tally and admission rule; the `obs_id` lever |
| RK-249 | removal leaks through derived copies | medium / high (legal) | ADR-049 |
| RK-250 | KE freshness in Search rests on the renderer | high if unresolved / high | owner assigned (ADR-026); the backfill lane decoupled |
| RK-251 | the migration cutover re-prices (≈ $10⁵ per migration) | high / medium | ADR-016, ADR-017 |
| RK-253 | Websets spend escapes its owner | medium / medium–high | ADR-043 chunks; ADR-040 clamp |
| RK-256 | worksheet v2 slips past Y13 | materialised | §8 dual values |
| RK-273…276 | Rust throughput, `tikv-client` maturity, API churn, relicensing | not rated | X3's switch conditions; D2's gate; adapters |
| RK-277 | simulation optimism | medium / high | X4 D5; production canaries |
| RK-279 | label scarcity keeps judged slices as monitors | high / medium | ADR-063; I3's label budget |
| RK-280 | S0 overflows the decomposition (≈ 45–60 tickets) | medium / medium | X4's WP split; orchestrate-build may re-split |

### 13.3 Contradictions and seams found in this synthesis (for the coordinator; each is a candidate conflict row)

1. **X3's prototype-path stage labels against X4's ladder** (`60_X3` D15, D8, Verdict 6 against `61_X4` D1, D2, §5.4; same class as CF-233 and CF-235).
   - X3 writes "S1 contents and highlights … S4 scale-out", and puts TiKV, multi-node etcd and the optimised paths "at S4".
   - In X4, S4 is the C1 extension stage, and scale-out is **S8**.
   - *Proposed resolution:* read X3's labels through §9.3's mapping and amend Part XIV's text to X4's global ids. No decision changes. OQ-434 ("an S4 decision") becomes an S8 decision.
2. **The crawl-state KV size in X3** (`60_X3` N4, N8, F7, Verdict 3 against ADR-071 item 1).
   - X3 uses ADR-007's 121.9 TB per copy and an 18-node self-run fleet. ADR-071 combines ADR-007 and ADR-012 into ≈ 159.7 TB per copy and ≈ 24 nodes, and says neither 121.9 TB nor ≈ 112 TB is quoted after v2.
   - X3's conclusion that FoundationDB is out at a tested 100 TB is unaffected, since the larger figure excludes it further.
   - Its managed-vs-self-run cost comparison (≈ $0.42M vs ≈ $0.144M; OQ-434's ≈ $0.28M gap) scales with the larger figure.
   - *Proposed resolution:* worksheet v2 recomputes N8, and G2 H2 is read against v2.
3. **X4's `[X3-…]` marks** (OQ-445). Nine of the eleven resolve against X3 (§9.3). The two that do not:
   - **X3-b:** no build tool is named for hermetic, cacheable, one-version builds across the Rust, Python and TypeScript trees.
   - **X3-i:** no LLM providers are named.
   - *Proposed resolution:* X3-b goes to X3 as a G2 addendum, or to S0-A as a recorded decision under INV-197. X3-i stays with HP-5. Neither blocks drafting.
4. **Register-state notes** (not contradictions in substance):
   - The ledger's CURRENT STATE still names `nextUnit: X1`, and rows X1–X4 are `open` in the §X table, while the four notes and the X2/X3/X4 register folds exist (CT-380…389 and INV-194…203 are in the registers). The coordinator owns those cells.

---

## 14. REQ and ADR index by spec Part

**REQ totals.** The program has emitted **1,606 REQ ids** (1,543 in the notes' "Spec requirements emitted" sections plus the 63 walk-local REQ-X1a…e ids). Three are withdrawn: REQ-A5-03, -04 and -11 (`Y1` §10). Y13 emits none, because it adds no new facts.

**Where the per-REQ targets live.** Each L2 synthesis's REQ index gives every REQ's proposed target, and O1 ratifies them:
- `Y1` §10, `Y2` §14, `Y3` §10 … `Y11` §10 (`Y12` *(omitted from the public edition)*);
- X2's REQ-X2-01…90 by cluster;
- X1, X3 and X4 by their own sections.

**What this table gives.** For each Part: the primary REQ families, the cross-Part REQs, and the ADRs whose "Spec:" line names the Part (mechanically extracted from ADR-001…ADR-073).

| Part | Content (meta-plan §7) | Primary REQ families (count) | Notable cross-Part REQs | ADRs naming the Part |
|---|---|---|---|---|
| 0 | how to use; normative vs. reference product; REQ convention | REQ-L1-01…06, -11, -12 *(omitted from the public edition)* | REQ-X2-75, -88 (glossary lints); REQ-A2-02…04 (LEAD and provenance) | ADR-066, 067, 068 |
| I | charter, surfaces and contracts, scope tiers | REQ-B1 (64; the contract rows), REQ-A3 (20; with IX, X, XI), REQ-A8 (the contract rows) | REQ-B1-59 (tier order, also XV); REQ-X2-84, -85 | ADR-005, 007, 018, 028, 029, 035, 037, 038, 042, 047, 072 |
| II | requirements and capacity model | REQ-B2 (17), REQ-B4 (20) | REQ-A7-05; REQ-A4-10; REQ-X2-66…76 (frame-capacity-cost); REQ-X2-82, -83, -89 | ADR-004, 019, 025, 030, 033, 036, 045, 054, 063, 071 |
| III | architecture, planes, paths, ownership, invariants, consistency, contracts map | REQ-B3 (36); REQ-X2-77…81, -90 (map, invariants, HLD v2) | REQ-A7-01, -06, -07; REQ-A4-01, -05, -07; REQ-A6-05, -06; REQ-X1-03 (edge lint) | 37 ADRs: 001, 002, 004, 006, 008, 010, 011, 015, 016, 019, 021, 022, 023, 026, 027, 028, 032, 033, 034, 037, 038, 040, 041, 044, 045, 046, 048, 049, 052, 054, 056, 059, 060, 066, 069, 070, 072 |
| IV | acquisition | REQ-C1…C6 (134) | REQ-X2-01…14 (acquisition-storage); REQ-X2-86; REQ-A5-08; REQ-A6-03, -04; REQ-B1-39, -40 | ADR-001, 002, 003, 004, 005, 006, 007, 010, 012, 050, 067, 072, 073 |
| V | document processing | REQ-D1…D3 (76) | REQ-A5-09; REQ-X2-16 (one `ChangeClass@v`) | ADR-008, 009, 012, 031, 037, 039, 060 |
| VI | data platform and incremental computation | REQ-E1…E5 (133) | REQ-X2-15…29 (dataflow-index-publication), REQ-X2-30…44 (model-migration); REQ-A6-02, -07; REQ-B2-03, -08 | ADR-001, 007, 009, 010, 011, 016, 017, 019, 020, 031, 036, 037, 049, 053, 073 |
| VII | Knowledge Engine | REQ-F1…F6 (186) | REQ-A5-06, -07; REQ-A8-11; REQ-B1-28, -51, -64; REQ-B2-11 | ADR-017, 018, 021, 022, 023, 024, 025, 026, 027, 028, 029, 030, 031, 050, 051, 053, 060, 063 |
| VIII | indexing | REQ-G1…G5 (125) | REQ-X2-15…29 (publication rows); REQ-B2-04, -09, -12; REQ-A4-04 | ADR-008, 011, 013, 014, 015, 016, 020, 026, 034, 039, 049, 060, 065, 071 |
| IX | retrieval, ranking and serving | REQ-H1…H5 (126) | REQ-X2-45…58 (serving-runtime); REQ-A3-03…09; REQ-A4-02, -03; REQ-B1-13…15, -34…36 | ADR-013, 016, 018, 027, 029, 030, 032, 033, 034, 035, 036, 037, 038, 039, 049, 050, 060, 064, 065, 073 |
| X | agentic products | REQ-I1…I5 (157) | REQ-A3-10…14; REQ-A6-08, -09; REQ-A8-01, -09, -15, -20; REQ-B1-22…27, -43…48 | ADR-015, 027, 028, 032, 033, 039, 043, 044, 045, 046, 047, 049, 050, 051, 053, 055, 058, 061, 065, 071 |
| XI | platform shell (thin) | REQ-J1, J2 (54) | REQ-A3-16…18; REQ-A8-02, -04, -07, -13, -14; REQ-B1-52…56 | ADR-002, 040, 041, 042, 043, 064 |
| XII | cross-cutting: evaluation, observability, reliability, security and compliance, cost | REQ-K1…K4 (121) | REQ-X2-59…65 (removal-compliance), REQ-X2-66…76; REQ-A4-08; REQ-A8-17…19 | 28 ADRs: 003, 014, 017, 020, 024, 036, 038, 040, 043, 044, 047, 048, 049, 050, 051, 052, 053, 055, 056, 057, 058, 059, 060, 061, 062, 063, 064, 065 |
| XIII | end-to-end walkthroughs and failure drills | REQ-X1-01…12 and REQ-X1a…e (75) | — | ADR-059, 073 |
| XIV | technology selection and build-vs-buy | REQ-X3-01…20 | — | none. X3's D1–D16 are its decisions, and G2 rules on them (§10 H) |
| XV | build ladder, repo, testing (the decompose-spec handle) | REQ-X4-01…38 | REQ-A6-13; REQ-B1-59; REQ-B2-02; REQ-X1-01; REQ-X2-80; REQ-L3-07 (MAY) | none. X4's D1–D12 are its decisions, and G2 rules on them (§10 I) |
| XVI | *(omitted from the public edition)* | — | — | — |
| App. A–H | REQ index · decision register · research index · glossary · review dispositions · Exa crosswalk · OUTLINE_TRACE proof · worksheet | — | REQ-A2-01, -07 (App. C); REQ-B2-01, -02, -16 (App. H) | App. B: ADR-060, 068 · App. C: ADR-068 · App. D: ADR-008, 021, 066, 069, 073 · App. F: ADR-042 · App. H: ADR-007, 009, 010, 012, 014, 015, 021, 025, 054, 055, 057, 063, 066, 071 |

**Notes on the index.**
- **The ADR index itself.** Titles, clusters and the items each ADR reconciles are in `59_X2` §5. Decision register Appendix B carries §Q, HD-1…HD-12 and ADR-001…ADR-073 (ADR-068).
- **Stage tags.** Every normative REQ also carries a `stage:` tag. It defaults from its owner row and tier, as in `61_X4` §5.3: C, D, E, G, H (except `Expand`, `LlmSelect`, `ContextPack`), J and K → S0; F, the renderer and entity joins → S1; I1, the LLM gateway and the three H exceptions → S2; I2, I3 and the I4 runtime → S3; C1-scoped REQs and I5 → S4; region and quorum REQs → S5 and S9; C2 → S6; C3 → S7; multi-node mechanisms → S8, with their simulation due at the owner's functional stage.
- **The REQ-id pattern** for decomposition is `REQ-[A-Z][A-Z0-9]*[a-z]?(-[A-Za-z]+)?-[0-9]+` (`61_X4` §5.12 item 8).
