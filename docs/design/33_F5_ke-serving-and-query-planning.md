# 33_F5 — Knowledge serving and query planning: the KQ plan language, measure-first cost-based planning, read-at-t projections, graph layout and hubs, stable enumeration and the four vertical view shapes

**Stream:** F
**Ledger rows covered:** F5, including the A5 gap G-1 amendment (query language and logical plan) and the GAP-L2-1 scope (graph layout, high-degree entities, statistics under live updates). It implements the KE half of `14_B3` D8 (commit clock, watermarks, `t_safe`, promotion), D10 (KE enumeration cursor) and D9 (FC-2, FC-3 and FC-4 production), and the F5 hand-offs from `29_F1` (D5 read-time current value, D7 as-of operators, D8 projections, OQ-F1-3 hubs), `38_G4` (G4-DI-8: three-valued attribute operators, geo partitions, series period indexes, exact vs candidate modes), `30_F2` (CT-F2-1 commit, CT-F2-5 licence enforcement), `41_H2` (the `KEQuery` operator, coverage flags) and `42_H3` (entity `CandidateList`s at `K_R`).
**Researched:** 2026-11-30
**Author:** claude-opus-5-5 (row worker, common brief v3, effort xhigh)
**Depends on notes:** `29_F1` (dep: F1, read in full: §0–§9, D1–D10, register deltas); `38_G4` (dep: G4, read in full where it touches the KE: §2.5, §3, §4, §7.9–§7.12, D9–D12, open questions); `14_B3` (dep: B3: D4, D8, D9, D10, D13, N6–N8); `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1 §4–§8, §10 G1 list); `30_F2` (CT-F2-1, CT-F2-5, D6 group commit); `41_H2` (CT-H2-1…4, §5.3 operator catalogue, §5.4 budgets); `42_H3` (CT-H3-01, QC-03/06/10 fusion rows); `40_H1` (CT-H1-2, alias snapshot, `KE_EMPTY`); `45_I4` (KE cursor re-pin in Websets); `37_G3` (D5 filtered-ANN switch); `12_B4` (D8 KE boundary, KE-vs-web table, slice table); `11_B1` (§4.1 category matrix, §4.10 view shapes, §4.15 Agent Monitors, D13); `13_B2` (§4.8) with `docs/design/capacity/`; GAP-L2-1; `01_A7` (F1–F3, F7–F11); `08_A6` via the design-inputs register (DI-029, DI-100, DI-107, DI-110, DI-129, DI-130, DI-195); registers (contracts, invariants, claims, open questions). **F3, F4, G5, I3, F6 and K1 have no note yet**, so every interface to them below is an assumption flagged in Open questions.
**Confidence overall:** **medium.** The mechanisms compose E4 patterns that independent families agree on: measured or sampled cardinalities (papers), safe-time snapshot reads (paper), result-id-sharded graph postings with an apply operator (production paper), filtered-vector planning by cardinality (two OSS engines), statistics-driven replanning (OSS docs). Every number is E5 arithmetic over worksheet rows and stated assumptions, and nothing was benchmarked. Exa's KE internals are **unknown** beyond E3 role text (CL-046).

> **How to read this note.** §0 verdict · §1 requirements · §2 numbers · §3 interfaces · §4 data model · §5 findings F1–F12 (fresh evidence) · §6 the design on one page, with a worked plan · §7 deep dives (mechanism → invariant → decision) · §8 decisions D1–D14 · §9 trade-offs and alternatives · §10 failures and drills · §11 evolution · §12 invariants. Labels follow meta-plan §5.1: DOCUMENTED (E2), DISCLOSED (E1), INFERRED, PROPOSED (ours), UNKNOWN. No paid calls were made (spend $0). Facts about Exa are as of 2026-11-29 (Q-20).

---

## 0. Verdict

1. **The KE query engine is RAM-bound and latency-bound, never CPU-bound, so the planner spends CPU to buy exactness and fewer round trips.** At the design point the 12-node replica is 94.6% full of hot data, but peak CPU is ≈ 2.2% of the primary region's vCPUs (§2, N3–N4). One replica could carry the whole primary-region peak at ≈ 13% of its CPU target. The planner can therefore *measure* leaf cardinalities exactly at plan time, validate every candidate, and run definition migrations blue/green by replica.
2. **The query language is an internal, typed plan IR ("KQ"), not a public language and not GQL or SPARQL on the wire** (D1). Programs build KQ: H1/H2 plan templates, I3/I2 jobs, Agent Monitors, the listing renderer. An LLM *grounder* in deep and agentic tiers proposes KQ fragments using only registry predicates (CT-F1-1). The validator type-checks them, and anything it cannot ground stays a **residual criterion** for verification. It is never approximated by text matching (`12_B4` D8). A GQL-style pattern syntax is the debug and test text form only.
3. **Every KQ expression denotes a three-valued set (yes / unknown / no)** with Kleene connectives (D2). A disputed single-valued fact, a straddling uncertain range, missing evidence and evidence whose sources were all suppressed are **unknown**. `no` comes only from present, contrary evidence, or from `NO_VALUE` under a declared closed-world scope. Exact counts never count unknown as yes. Websets' yes/no/unclear verdicts fall out of the algebra rather than being bolted on.
4. **Measure first, estimate second** (D6, D7). Leaf predicates are counted exactly from bitmap container counts, cell-range prefix counts, document frequencies and period indexes. Conjunctions on one type are counted exactly by intersecting on the partition (≤ 0.3 ms per dense AND on a company node). Hop fan-out is known exactly *before* expansion from stored per-entity degree counts. Only post-hop selectivity under correlation is estimated, by index-based sampling inside a per-tier budget (Leis 2017, F3). This is the answer to "estimates are wrong by orders of magnitude" (F2): estimate as little as possible, re-plan at hop boundaries, and make wrong estimates cost latency, never results.
5. **Graph layout follows Unicorn, not a graph database** (D9; F4). Forward adjacency lives with the subject. Reverse adjacency is a posting term `(predicate⁻¹, object)` **sharded by the subject's partition** (result-id sharding). "People who work at X" is then a leaf-level set operation that intersects with attribute bitmaps, and a hub with 10⁶ in-edges is a bitmap spread over its type group, not a 10⁶-entry list on one node. Low-cardinality objects (countries, industries) are attribute equality bitmaps. Bounded-depth containment (`located_in`) gets closure postings. Exact operators never truncate silently: they flip direction, cap and disclose `ke_partial`, or hand off to a cursor.
6. **Projections are co-located per entity bucket and serve reads at any t in a retained window** (D3, D4). One "KE partition server" holds the statement store, attribute postings, both adjacency forms, series and the entity-vector lists for its bucket. It consumes one ordered log and publishes **one watermark per partition-replica**. Each projection is an immutable base at cut c plus an in-RAM timestamped delta (≈ 5.8 GB per replica for the 1-hour fine-grained window, N9). `read@t` filters the delta at t, which is how ordered live updates and snapshot reads coexist without rebuilding bitmaps (Unicorn's mutable-over-immutable layers, F4).
7. **The read timestamp is chosen once per plan** (D5). Search reads at `K_R`, the KE cut in its web release. KE-native callers read at `t_safe` over the plan's exact scope, where `t_safe = min over partitions(max over replicas w)`. That is Spanner's rule, and any sufficiently up-to-date replica may serve the read (F5). The delta-retention floor `K_floor` covers the `K_R` of every release inside the hot binding window, which `14_B3` D10's GC horizon omitted (CF-F5-4). The KE version becomes `K = (ts, D)`, where D is the projection-definition set, because a new entity-vector model changes candidate results (CF-F5-3).
8. **Bulk loads and promotions never take the system down** (D11). A billion-row onboarding is built offline into new bases as *staged* rows and becomes visible with **one activation commit** at `ts_b`, so it is never partially visible. Rebuilds without a definition change swap per partition inside the 30% RAM headroom. Definition changes run blue/green by replica, which is affordable because one replica carries the CPU load (point 1).
9. **Stable enumeration implements CT-072** (D10). Exact enumerations page by keyset over `(sort key, entity_id)` merged across partitions, against a timestamp pin (≤ 1 h) or a base pin (≤ 7 days). Ranked candidate enumerations freeze a ≤ 10⁴-id list at the first page (DI-130). Every page re-checks the current deny epoch, and expiry is an explicit `CURSOR_VERSION_EXPIRED`.
10. **The four view shapes are declared per Q-13 type** (D12, D13). Company, person and publication get (a) entity pages through FC-2 and (d) KE-fed dedicated indexes. Place gets (c) deterministic ≤ 10-member listings, plus pages fetchable by id at `K_now`. Flight-like verticals get (b) render-on-request from live stores (FC-3; F5 owns the store). Custom types are KE-only (Websets, Agent Monitors).
11. **"Proves it chose well" is a measured property** (D14). Every operator logs estimated vs actual rows (q-error). A 0.1% shadow slice executes sampled alternatives. An offline replay injects true cardinalities, Leis's method (F2), to compute regret. A differential checker proves *plan independence*: every plan the planner may pick returns the same exact result at the same t (INV-F5-a). Planner releases are gated on regret and on zero result diffs.
12. **Two `q_candidates`:** the coordinator should adopt `K = (ts, D)` and the `K_floor` horizon as refinements of `14_B3` D4 and D10; and the coordinator and B2 should decide whether the design-point KE hot set should include C3 `product` entities, which are ≈ 42% of `entities` and ≈ $185k–$232k a month of fleet.

---

## 1. Requirements

### 1.1 Functional

| # | Requirement | Source |
|---|---|---|
| FR-1 | Answer typed attribute predicates, relations and joins, completeness over a typed population, and provenance-bearing values: the KE boundary | `12_B4` D8; CL-003 |
| FR-2 | One plan mixes traversals, retrievals, filters and aggregations across graph, vector, full-text, time-series and geo, with backend choice, order and join method chosen by cost from cardinality estimates | posting (F1); A5 |
| FR-3 | Exact operators (graph, claim lookup, authoritative filters, geo or series used as exact filters) vs candidate-recall operators (ANN, FTS, geo for candidates), with candidates validated at the read timestamp | `14_B3` D8 step 4 |
| FR-4 | Open-world, three-valued semantics. Unknown is never false; closed-world negation only under a declared scope | INV-15; `29_F1` D4; `38_G4` §7.9 |
| FR-5 | Valid-time predicates (default "now"), best-rank statements, disputes surfaced; as-of `(T_tx, T_v)` reads at C2 | `29_F1` D5, D7; `14_B3` D13 |
| FR-6 | Live updates queryable seconds after synthesis, never inconsistent (L6 p50 ≤ 5 s, p99 ≤ 30 s); bulk snapshot builds and live ingest without downtime | posting (F1); `14_B3` D3, D8 |
| FR-7 | Stable pagination across versions (CT-072): no duplicates, no skips, no mixing; explicit expiry | `14_B3` D10; INV-14 |
| FR-8 | Read bindings: `K_R` for Search, `K_now` for Contents by entity id and listings, `t_safe(B_exact)` for KE-native callers, pinned K for cursors | `14_B3` D4 |
| FR-9 | Produce FC-2 (entity pages, view a), FC-4 (listings c, dedicated indexes d, entity links) and FC-3 (live stores, view b) for the Q-13 types | `14_B3` D9; Q-13; Q-22 |
| FR-10 | Removal dominates every KE read, cursor page and feed; licence display rules enforced at read | INV-4; CT-071; REQ-F2-25 |
| FR-11 | Measure precision and completeness of plans: deploy checks and evals that show wrong or missed results; planner regret | posting (F1); A5 gap G-2 |
| FR-12 | Entity resolution by name, alias and identifier; merged ids resolve to the survivor at the bound K | INV-9; `11_B1` D13 |

### 1.2 Non-functional

| # | Requirement | Source |
|---|---|---|
| NFR-1 | 3,000 mean / 7,500 peak KE queries/s at the design point; p50/p99 per plan class (§2.3) | `ke_qps`, `ke_qps_peak` |
| NFR-2 | Inside Search: the KE generator fits the parallel retrieval stage (auto 150 ms p50, soft cap 700 ms; lite 100 ms) | `bud_auto_retrieve`, `bud_lite_retrieve`; `41_H2` §5.4 |
| NFR-3 | Hot set ≤ the replica's usable RAM (13.1 TB on 12 × 1,154 GB) | `ke_hot_bytes`, `ke_nodes_per_replica` |
| NFR-4 | One read timestamp per plan (INV-11); deterministic results for exact plans at a given K | INV-11; `11_B1` D9 |
| NFR-5 | Bounded work per query: fan-out, frontier and sampling caps per tier; no unbounded scans on the interactive path | — |

### 1.3 Out of scope (owned elsewhere)

Claim, statement and revision content and truth policy (F1–F4). Index encodings for attribute, geo and series projections (G4). The vector index internals (G3; F5 reuses the component). The request DAG, hedging and admission (H2). Classification (H1). Fusion (H3). Web release mechanics and `ke_cut` recording (G5). The deny-set service (K3). Planner-regret release gates as an eval-plane function (F6/K1; F5 emits the measurements).

---

## 2. Numbers

Design point (Q-23). Worksheet ids in backticks; "this note" marks new E5 arithmetic.

### 2.1 Load, memory, CPU, cost

| # | Quantity | Value | Unit · population | Kind | Source | Decision it drives |
|---|---|---|---|---|---|---|
| N1 | KE queries | 3,000 mean / 7,500 peak | KE queries/s (all callers) | E3-anchored E5 | `ke_qps`, `ke_qps_peak` | per-query fan-out must be pruned |
| N2 | Sub-requests at peak | 90,000/s = 7,500 × 3 backends × 4 shards | sub-requests/s | E5 | `ke_subrequests_peak` | co-location makes one round one partition RPC (CF-F5-5) |
| N3 | Hot set vs capacity | 13.1 TB vs 12 × (1,536 GiB × 0.7 = 1,154 GB) = 13.85 TB → **94.6% full** | bytes per replica | E5 | `ke_hot_bytes`, `ram_node_gib`, `node_ram_usable` | no in-place double-buffering of a full base (D11) |
| N4 | CPU at peak | 90,000 × 2 ms = 180 vCPU-s/s; primary 153 over 3 replicas × 2,304 vCPU → **2.2%** (4.4% of the 50% target); one replica alone → 6.6% | vCPU-s/s | E5 | `ke_cpu_ms`, `ke_replicas_primary`, `ram_node_vcpu` | spend CPU on exact counting and validation; blue/green by replica is affordable |
| N5 | Fleet cost | $556.3k/month ÷ (3,000 × 3,600 × 730) = **$0.071 per 1,000 KE queries** | USD | E5 | `cost_ke_fleet`, `hours_per_month` | marginal query cost ≈ 0 until RAM grows |
| N6 | Entities by type | person ≈ 10⁹; company 3–7×10⁷; place 2.11×10⁸; publication 3.5–5×10⁸; product 1.27×10⁹ (C3) | entities | E1 (conflicting counts) | `entities` rationale; 01_A7 F7–F11 | type groups (D3) |
| N7 | Hot bytes per entity (worksheet is uniform) | 13.1 TB ÷ 3×10⁹ ≈ 4.4 KB → person 4.4 TB (3.8 nodes), product 5.6 TB (4.8), publication 2.2 TB (1.9), place 0.9 TB (0.8), company 0.31 TB (0.27) | bytes | E5 (this note) | N3, N6 | company and place each fit on one or two nodes, so their scans touch one or two partition servers |
| N8 | Statements · edges · mean degree | 3×10¹¹ · 6×10¹⁰ · 40 adjacency entries per entity (both directions) | statements · edges | E5 | `ke_claims` (statements, CF-F1-2), `relation_fraction` | adjacency is small on average; hubs dominate the tail (F6) |
| N9 | Delta in RAM | fine-grained window: ≈ 5×10⁴ versions/s (`29_F1` D4) × 3,600 s = 1.8×10⁸ × 32 B ≈ **5.8 GB per replica** (0.04% of the hot set); collapsed part since the base cut (one version per changed key, 12 h cadence): ≤ 2.2×10⁹ × 32 B ≈ 69 GB per replica worst case (0.5%; ≈ 5.8 GB per node, inside the 30% headroom) | bytes | E5 (this note) | `29_F1` D4; `14_B3` N7 | read@t by delta filtering is cheap (D4) |
| N10 | Commit timestamps | F2 group commit ≈ 2×10⁴ ts/s of a ≈ 2×10⁵ ts/s oracle | timestamps/s | E5 | `30_F2` D6, N13; `14_B3` N6 | one batched oracle per write region suffices |
| N11 | Fan-out tail | P(all n within own p99) = 0.99ⁿ: n = 12 → 88.6%; n = 4 → 96.1%; n = 1 → 99% | per query | E5 | `13_B2` §4.9 template | fewer partitions per plan, not more |
| N12 | Leaf set operations | company type (7×10⁷ rows) on ≤ 2 nodes: ≤ 1,068 chunks of 2¹⁶ per node → dense AND ≤ 0.3 ms; a 32-slice range index ≤ 280 MB per node → ≤ 2–3 ms on 8 cores; person node in a 4-node group (2.5×10⁸): 3,815 chunks → ≈ 1.2 ms per dense AND | ms per partition | E5 on `38_G4` §2.3 (≈ 0.3 µs/chunk), §7.9 | `38_G4` | exact conjunction counts at plan time are affordable (D6) |
| N13 | Index lookups for sampling | ≈ 100 ns each in RAM, so 10³ lookups ≈ 0.1 ms and 10⁴ ≈ 1 ms | lookups | E4 constant (F3), E5 use | F3 | sampling budgets: auto 10³, deep and jobs 10⁴ |
| N14 | Candidate validation | 300 candidates × ≈ 4 point reads ≈ 1,200 reads ≈ 0.4 ms CPU | reads per query | E5 (this note) | — | validation is always on (D8) |
| N15 | Apply limits in a production graph-search engine | inner results ≈ 5,000; outer terms ≤ ≈ 10⁵; posting lengths p50 3, p99 59 hits per shard, longest tens of millions | results · terms · hits | E4 (F4) | F4 | per-hop caps: auto 10⁴, deep 10⁵ |
| N16 | Base files retained | ≤ 14 bases (12 h cadence, 7 days) × 13.1 TB ≈ 183 TB worst case (bases share files) ≈ $3.9k/month | bytes | E5 | `s3_standard_usd_gb_mo`; `14_B3` D8 | 7-day base pins are cheap |
| N17 | Frozen ranked cursor lists | ≤ 10⁴ ids × 16 B = 160 KB per cursor; 10⁴ jobs × 4 cursors ≈ 6.4 GB per region | bytes | E5 (this note) | DI-130 | ranked enumerations freeze ids (D10) |

**Products (C3) are 42% of `entities`.** Excluding them gives a hot set of ≈ 7.7 TB, 7–8 nodes per replica and −$185k to −$232k a month (`q_candidate` 2). This note sizes with the worksheet as it stands.

### 2.2 The L6 budget (commit → queryable, PROPOSED split of the `14_B3` D3 target)

group commit ≤ 100 ms (`30_F2` D6) → log replication ≈ 50 ms → partition apply batch ≤ 1 s → watermark heartbeat ≤ 200 ms → router watermark-table refresh ≤ 500 ms. That is ≈ 1.9 s on the p50 path against L6 p50 ≤ 5 s; the p99 ≤ 30 s target absorbs apply backlogs and replica catch-up.

### 2.3 Latency targets per KE plan class (server-side, KE router ingress → response; PROPOSED)

| Class | Shape | Rounds | p50 / p99 | Callers |
|---|---|---|---|---|
| KP-1 point | `Ids` or exact `Resolve` → project | 1 | 5 / 25 ms | Contents by id, H5 joins, QC-05 |
| KP-2 predicate set | attribute ∧ geo ∧ series on one type | 1 (+ resolve) | 20 / 80 ms | QC-03 typed fact, QC-10, listings |
| KP-3 predicates + similarity | KP-2 ∧ `Similar` (filtered ANN) | 2 | 40 / 150 ms | QC-10 on `auto` |
| KP-4 multi-hop (≤ 3 hops) | traversals with filters | ≤ 4 | 80 / 400 ms | QC-11 on deep tiers, Agent |
| KP-5 enumeration page | 1,000 items, keyset | 1–2 | 150 / 1,000 ms | Websets, Agent list-building |
| KP-6 aggregate | count, group-by, top-k over a type | 1 | 50 / 300 ms | Agent, Answer, Agent Monitors |

On `lite` no KE RPC is issued by default: H1 uses its alias snapshot in the router release instead (REQ-H1-15). On `auto`, KP-1–KP-3 run in parallel with the web scatter. KP-4 belongs to deep tiers and KP-5 to jobs. As-of reads (C2) run against the history tables, not the hot projections, and target seconds.

### 2.4 New E5 assumptions proposed for `assumptions.csv` (a B2 delta, Y2 §10 C7; the worksheet is not edited here)

| Proposed id | Value | Unit | Rationale |
|---|---|---|---|
| `ke_delta_versions_per_s` | 5×10⁴ | versions/s | `29_F1` D4 (claims, memberships, statements, revisions) |
| `ke_delta_version_bytes` | 32 | bytes | key 16 + ts 8 + op/value ref 8 |
| `ke_hop_cap_auto` · `ke_hop_cap_deep` | 10⁴ · 10⁵ | entities per hop frontier | F4's inner/outer limits |
| `ke_sample_budget_auto` · `_deep` | 10³ · 10⁴ | index lookups per plan | F3 |
| `ke_cursor_frozen_max` | 10⁴ | ids per ranked cursor | DI-130 |
| `ke_base_cadence_h` · `ke_log_retention_days` | 12 · 7 | h · days | `14_B3` D8 (6–24 h; 7 days) |
| `ke_heartbeat_ms` | 200 | ms | §2.2 |
| `ke_shadow_fraction` | 0.001 | share of KE queries | D14 |

---

## 3. Interfaces

### 3.1 Produced (provisional ids; the coordinator assigns final ids)

| id | Contract | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-F5-1** | **KQ plan IR** (logical; binary + text form) | H1/H2 plan templates, the grounder (CT-F5-9), I3, I2, Agent Monitors adapter, listing renderer → KE router | typed against CT-F1-1; `kq@version`; operators §4.1; three-valued; carries `bind`, `valid`, `scope`, `limits`, `output`; never carries authority |
| **CT-F5-2** | **`KEQuery` RPC** (H2's `KEQuery` operator; implements CT-H3-01 for `identity_space = entity`) | KE router → H2, H5, Contents, I3/I4, Agent Monitors, listing renderer | request: CT-H2-1 ExecContext + KQ + `bind ∈ {at(K) \| fast \| cursor \| asof}` + caps + `FilterSpec` (CT-G4-01) for pushdown. Response: `{K_read = (ts, D), rows[{entity_id, truth: yes \| unknown, unknown_reasons?, score?, sort_key, fields?, citations?}], counts{yes, unknown}, exhaustive: bool, recall_bound?, coverage{partitions_ok, total, reasons ⊆ {ke_partial, frontier_cap, sample_budget, backend_lag}}, cursor?, explain_ref}` |
| **CT-F5-3** | **Plan explain record** | router → H2 explain-by-replay (REQ-H2-23), K1/F6, K2 | per operator: chosen access path, mode (exact \| candidate), estimate vs actual rows (q-error), alternatives considered, re-plans, `B_exact` scope, `t`, cost units |
| **CT-F5-4** | **KE statistics catalogue** (per region, per statistics version) | partition servers → router planner, H1 (KE facet vocabulary sizes), K2 | per (type, predicate@v): value counts and MCVs, histograms over `[lo, hi]`, presence; per (type, predicate, direction): degree histogram + exact heavy-hitter table; per partition: live counts; versioned; divergence-triggered replanning |
| **CT-F5-5** | **Watermark table / safe-time service** (refines CT-067) | partition, alias and geo servers → routers, H2 (`K_now`), FC-2 producer, K2 | per (service, partition, replica): `{w, base_id, base_cut, definition_set D, heartbeat_at}`; regional `t_safe`; `K_floor`; lag alarms |
| **CT-F5-6** | **Promotion and activation records** (refines CT-067's promotion record) | promotion controller → routers, K2, K1 | `{region, projection, D, base_id, cut c, partitions, replicas, validation_ref, op_id, fencing_epoch}`; bulk-load `{load_id, staged partitions, activation ts_b}` |
| **CT-F5-7** | **FC-4(d) entity-document feed** for dedicated indexes (refines CT-070) | KE → G5 dedicated-index build (view d) | per entity in rev order: `{entity_id, type, rev, ke_commit_ts, profile_text_ref, vector_artifact_key@encoder_gen, external_url, capability fields (CT-G4-09), status}` |
| **CT-F5-8** | **Listing plan + render contract** (view c; part of CT-070) | KE → listing renderer (serving) | KQ template (geo + attributes) → ≤ 10 members ordered by `(rank, entity_id)` → URL `{entityHost}/places?ids=…`; re-fetch renders the same ids at `K_now`, dropping removed members |
| **CT-F5-9** | **`GroundedCriteria`** | grounder (deep/agentic tiers) → I3, I2, H4 deep loop | `{kq_fragment (typed), residual_criteria[{description, reason ∈ unmapped \| ambiguous \| non_typed}], grounding_trace{predicates chosen, alternatives rejected}, grounder@v}`; no hard constraint without registry typing |
| **CT-F5-10** | **Live-store contract** (FC-3; part of CT-070) | live stores (F5) → serving router, renderer | per-key `seq` apply; `{store_version, watermark}`; render `{store_version, template_version, t_render}`; undated URL → entity-local date |

**Implemented as specified upstream:** CT-067 (owner F5, `14_B3` D8), CT-072 KE enumeration cursor (D10), CT-073 KE change feed (KE side), CT-069 FC-2 production (`14_B3` D9).

### 3.2 Consumed

CT-F1-1 registry; CT-F1-2…CT-F1-7 KE tables and the projection spec; CT-G4-06/07/08 attribute, geo and series formats; CT-F2-1 assertion-set commits and CT-F2-5 licence records; CT-H2-1 ExecContext; CT-H3-01 `CandidateList`; CT-061 `QueryClassification` and CT-062 routing policy (plan templates); CT-H1-2 `QueryInterpretation` (criteria text for the grounder); CT-065 read-set token; CT-066 web manifest (`ke_cut`; **assumed** to carry the KE definition-set id, OQ-F5-3); CT-071 deny set and epoch; CT-016 model gateway (the grounder's LLM call; entity-profile embeddings at build); CT-025 Agent Monitors; CT-040/CT-070 view declarations.

---

## 4. Data model

### 4.1 The KQ IR (CT-F5-1)

```
KQuery {
  kq: 1                                     // IR version; plans are released artefacts
  scope:  {types[], tenant?, region}        // tenant overlay = public ∪ own scope (C3)
  bind:   at(K) | fast | cursor(token) | asof(T_tx, T_v)      // K = (ts, D)
  valid:  now | instant | interval          // T_v for every predicate (default now)
  root:   Expr
  output: {project: [path | view(type@v)], citations: 0..k, order: [sort key], limit,
           page?: {size, cursor?}, counts: bool, aggregate?: Agg}
  limits: {deadline_ms (from ExecContext), max_frontier, max_hops, sample_budget, cost_units,
           exhaustive_required: bool}
}
Expr :=                                     // each denotes a three-valued set over entity ids
    Scan(type)                                  exact
  | Ids([entity_id])                            exact; merged ids → survivor at K (INV-9)
  | Resolve(name | alias | identifier(scheme, v), type?, exact | fuzzy, k)
                                                exact for identifiers and exact aliases; else candidate
  | Match(pred@v, op, value, qual?, rank: best | any, truth: accepted | any)
        op ∈ eq | in | range | exists | geo_within(shape | cap) | series(period, op, value)
  | Traverse(Expr, pred@v, out | in, hops 1..n, edge_where?)      exact
  | Similar(vector@encoder_gen | text, type, k)                    candidate
  | TextSearch(fields, text, k)                                    candidate
  | Near(point, k, cap_km)                                         candidate → exact distance test
  | And(Expr…) | Or(Expr…) | Not(Expr)                            Kleene
  | Exists(path pattern) | Join(Expr, Expr, on path)               semi-join | general join
Agg := count | count_by(pred) | top_k_by(pred, k) | sum | mean (series roll-ups)
```

**Debug text form** (tests and explain only; GQL-style patterns, F11):
`MATCH (c:company)<-[:employer {title: CTO, valid ∋ now}]-(p:person) WHERE c.employee_count > 100 RETURN c`.

### 4.2 Physical layout

| Service | Partitioning | Holds (per partition) | Watermark |
|---|---|---|---|
| **Entity partition server** | `(primary type, H(entity_id) mod N_type)`, `N_type` buckets per type, placed on a **type group** of nodes (D3) | **S** statement store (MVCC: latest version + delta), live/merged/suppressed status bitmap · **A** attribute postings (CT-G4-06) · **G** forward lists `entity → [(pred, neighbour, statement_key, valid, rank, qualifier codes)]` and reverse postings `(pred⁻¹, object_id) → bitmap over local subjects` · **T** series (CT-G4-08) · **V** entity-vector list blocks (G3 component; per-type centroids replicated) · degree counts per (entity, pred, dir) · NVMe support index (citations) | one `w` per partition-replica |
| **Alias server** | `H(normalised alias or identifier)` | alias / identifier → `[(entity_id, type, alias kind, rank)]`; token postings for fuzzy names per type | own `w` |
| **Geo server** | Hilbert-range partitions balanced by point count (`38_G4` D11) | sorted level-30 cells → (entity_id, partition), coverings for shapes | own `w` |
| **Router / planner** (stateless) | per region, replicated | statistics catalogue (CT-F5-4), watermark table (CT-F5-5), cursor store (frozen lists), plan cache | — |
| **Commit service** (write region) | per KE bucket log | batched oracle, group commit, primary-record two-phase commit for multi-partition transactions, outbox → FC-2, CT-073 | log positions |
| **Live stores** (view b) | per vertical, by entity key | `(entity key, local date) → state`; per-key `seq` | `store_version` |

**Per partition, every projection = base@c + delta(c, w].**
- **Base:** immutable, with ordinals assigned in `H(entity_id)` order, so bitmap order equals the keyset order (D10).
- **Delta:** in-RAM `(key, ts, op, payload)` sorted by key, in two parts. The *collapsed* part covers `(c, K_floor]` with one version per changed key. The *fine-grained* part covers `(K_floor, w]` with every version.
- **New entities:** those minted after c get ordinals ≥ n in a sorted side list.
- **Reads:** a read at `t ∈ [K_floor, w]` combines the base with the delta entries whose `ts ≤ t`. Older reads go to a retained base at its own cut (base pins, D10).

### 4.3 Read binding and cursor

`K = (ts, D)`, where D names the active projection definitions (entity-vector encoder generation, alias normaliser, closure rules). The enumeration cursor (CT-072, MAC'd) is `{plan fingerprint (KQ digest + planner@v), K or (base_id, base_cut), last (sort key, entity_id), frozen_list_id?, filter digest, tenant, region, issued_at, expires_at, fmt}`.

---

## 5. Findings (research)

Every source below was fetched in this row with `curl` on 2026-11-30 (PDFs converted locally with PDFKit). Quotations are from the fetched text.

### F1 — Exa's KE–Query posting: a greenfield, eventually consistent, multi-backend engine whose language and planner are open decisions

**Claim:** The posting describes one query engine over backends ranging from a distributed graph database to vector, full-text, time-series and geospatial indexes. It calls for "cost-based planning from cardinality estimates" that chooses, per question, which backends to use, in what order and how to join their results, executed as traversals, retrievals, filters and aggregations in one plan. The graph is fed by live updates and bulk snapshots at once and is "eventually consistent by design"; it lists consistent snapshot promotion, ordered application of live updates and stable pagination across versions. It says no off-the-shelf system answers precise questions over hundreds of billions of evidence-backed claims at agent speed, names the query language and the planner as foundational decisions, and asks for evals and metrics that show when a plan returns wrong results or misses results it should have found.
**Status:** VERIFIED (re-fetch of S-001; confirms A5 and 01_A7 F3, and adds the "eventually consistent by design" and "no off-the-shelf system" sentences)
**Evidence class:** E3
**Evidence:** `https://api.ashbyhq.com/posting-api/job-board/exa?includeCompensation=false` (HTTP 200), job "Software Engineer, Knowledge Engine – Query", `publishedAt` 2026-10-22T19:55:29Z, `d785f622-9b1c-4e27-9cb6-686546028576`.
**Retrieved:** 2026-11-30T00:15:42Z
**Implication for the spec:** Specify a plan language (D1), a cost-based planner (D6, D7), the visibility contract (D4, D5, D10, D11) and plan evaluation (D14). The engine is our design (Q-5): "eventually consistent by design" describes the *storage* convergence that `t_safe` reads hide.
**Outline delta:** CONFIRMS CL-003, REQ-A5-06; EXTENDS A5 (bulk snapshots concurrent with live updates).

### F2 — Cardinality estimates for multi-join queries are routinely wrong by orders of magnitude, and robustness matters more than the cost model

**Claim:** On the Join Order Benchmark, "all estimators routinely produce large errors". Systems combine predicates under "independence" and "No system tested was able to detect join-crossing correlations". Errors span underestimates of 10⁸ and overestimates of 10⁴. "The influence of cost model errors is dwarfed by cardinality estimation errors". A purely cost-based choice can produce very bad plans, so algorithms that seldom beat more robust ones by much should not be chosen, and query processing should determine its parameters at runtime where possible. In main memory, picking an index-nested-loop join where a hash join would have been faster "is never disastrous" (≤ 5× PostgreSQL, ≤ 2× HyPer). Exhaustive enumeration beats heuristics "despite the sub-optimal cardinality estimates". The q-error (the factor between estimate and truth) bounds plan quality, and injecting true cardinalities measures what estimates cost.
**Status:** VERIFIED
**Evidence class:** E4 (Leis et al., "How Good Are Query Optimizers, Really?", PVLDB 9(3), 2015)
**Evidence:** `https://www.vldb.org/pvldb/vol9/p204-leis.pdf` (HTTP 200, 12 pages).
**Retrieved:** 2026-11-30T00:13:29Z
**Implication for the spec:** Measure leaf and conjunction cardinalities instead of estimating them. Use only index-driven joins. Re-plan at runtime. Enumerate small plans exhaustively. Log q-error per operator, and use true-cardinality injection to measure regret (D6, D7, D14).
**Outline delta:** *(omitted from the public edition)*

### F3 — Index-based join sampling gives accurate join estimates in main memory at a small, budgeted cost

**Claim:** Joining independent samples needs √(n|A|) rows per relation and collapses with each join. Index-based join sampling walks existing indexes so the "sample size stays roughly constant after each additional join". In RAM, "assuming a tuple access time of 100 ns … it is possible to sample 300,000 random rows" in 30 ms. The method runs under a budget (for example 100,000 index lookups) and falls back to traditional estimation when the budget runs out. It is "better to spend the sampling time on the smaller intermediate results". For low-latency queries the budget "can be set to a very low value (or even 0)".
**Status:** VERIFIED
**Evidence class:** E4 (Leis et al., CIDR 2017)
**Evidence:** `https://www.cidrdb.org/cidr2017/papers/p9-leis-cidr17.pdf` (HTTP 200, 8 pages).
**Retrieved:** 2026-11-30T00:13:29Z
**Implication for the spec:** Estimate hop selectivity by sampling through the adjacency and attribute indexes, with per-tier budgets of 10³ lookups on `auto` and 10⁴ on deep tiers and jobs (D6).
**Outline delta:** statistics under live updates: sample, don't maintain correlations.

### F4 — Unicorn: graph search as an in-memory inverted index of `edge-type:id` terms sharded by result id, with an apply operator, truncation limits and per-type verticals

**Claim:** Unicorn searches "trillions of edges between tens of billions of users and entities" with latencies in the hundreds of milliseconds. Adjacency lists are posting lists referenced by terms `<edge-type>:<id>`, and all posting lists are sharded by result-id, so And/Or run at the leaves. Posting lists are short (3 and 59 hits at the 50th and 99th percentiles in a representative shard); the longest reach tens of millions. Updates go to a mutable index layer on top of the immutable one. Multi-hop queries use `Apply`: the inner query runs first and its results become outer terms. The inner limit is typically around 5,000 and the outer query is capped near 10⁵ terms, so inner results are truncated and good results can be omitted. The fixes are selective denormalisation (a new edge computed offline) and query planning that starts from the smaller side. Entity types live in "verticals", each replicated as needed for its own query load.
**Status:** VERIFIED
**Evidence class:** E4 (Curtiss et al., "Unicorn: A System for Searching the Social Graph", PVLDB 6(11), 2013; a production write-up)
**Evidence:** `https://www.vldb.org/pvldb/vol6/p1150-curtiss.pdf` (HTTP 200, 12 pages).
**Retrieved:** 2026-11-30T00:13:29Z
**Implication for the spec:** Reverse adjacency as result-id-sharded posting terms. Base + delta layers. Apply-style hops with direction chosen from exact counts. Shortcut edges as derived statements. Per-type node groups, with replication of small, hot types when RAM headroom allows (D3, D9).
**Outline delta:** EXTENDS `29_F1` D8 (adjacency projection layout); RESOLVES OQ-F1-3 in part (hub paging).

### F5 — Spanner: a snapshot read at t is served by any replica whose safe time is ≥ t

**Claim:** "A replica can satisfy a read at a timestamp t if t <= tsafe", with "tsafe = min(tPaxos safe, tTM safe)". A prepared transaction keeps tsafe from advancing; the remedy is a fine-grained map from key ranges to prepared-transaction timestamps. A snapshot read can run at any sufficiently up-to-date replica. After a failure, clients continue the query on another server by repeating the timestamp and the current read position. A multi-group read-only transaction may have to wait for safe time to advance.
**Status:** VERIFIED
**Evidence class:** E4 (Corbett et al., "Spanner", OSDI 2012)
**Evidence:** `https://www.usenix.org/system/files/conference/osdi12/osdi12-final-16.pdf` (HTTP 200, 14 pages).
**Retrieved:** 2026-11-30T00:13:29Z
**Implication for the spec:** Watermarks per partition-replica. `t_safe` over a plan's partitions takes the max over replicas. Failover repeats `(t, position)`. A stalled partition is routed around, not waited on (D4, D5).
**Outline delta:** CONFIRMS `14_B3` D8 step 4 (the E4 mechanism behind `t_safe`); EXTENDS it with replica selection.

### F6 — Natural graphs are power-law: hashed placement cuts most edges, and high-degree vertices need their edges spread

**Claim:** Real-world graphs such as social networks and the web "typically have power-law degree distributions" (α ≈ 2), so a small subset of vertices connects to a large fraction of the graph, and a high-degree vertex can exceed one machine's memory. Hashed vertex placement cuts most of the edges. A vertex-cut, which assigns edges to machines, spreads high-degree vertices, and cutting a small fraction of the highest-degree vertices "can quickly shatter a graph".
**Status:** VERIFIED
**Evidence class:** E4 (Gonzalez et al., "PowerGraph", OSDI 2012)
**Evidence:** `https://www.usenix.org/system/files/conference/osdi12/osdi12-final-167.pdf` (HTTP 200, 14 pages).
**Retrieved:** 2026-11-30T00:13:29Z
**Implication for the spec:** A hub's in-edges are stored with their *sources* (a vertex-cut by construction). Traversal is set-at-a-time with one RPC per partition per hop, so cut edges cost batched messages, not per-edge hops (D9).
**Outline delta:** EXTENDS GAP-L2-1 (hub handling).

### F7 — Worst-case optimal joins pay off only when binary joins would grow intermediate results

**Claim:** Binary joins can produce "intermediate results that can become much larger than the actual query result", as cyclic graph patterns (triangles) do. However, "multi-way joins are commonly much slower than binary joins if there are no growing intermediate results". A hybrid optimiser "only replaces binary joins with growing intermediate results" and wins "by up to two orders of magnitude" on graph pattern queries while "sacrificing no performance" on TPC-H and JOB.
**Status:** VERIFIED
**Evidence class:** E4 (Freitag et al., PVLDB 13(11), 2020)
**Evidence:** `https://www.vldb.org/pvldb/vol13/p1891-freitag.pdf` (HTTP 200, 14 pages).
**Retrieved:** 2026-11-30T00:13:29Z
**Implication for the spec:** Our query classes are stars and chains (QC-05/06/10/11), which are acyclic, so index-nested-loop and hash joins suffice at C0. A worst-case optimal join is an X3 option for cyclic patterns (D7).
**Outline delta:** none (bounds the planner's operator set).

### F8 — Filtered vector search engines pick their strategy from an estimated filter cardinality

**Claim:** Vespa estimates how many documents the filter matches and falls back to exact search when the estimated hit count is below `approximateThreshold` (default 0.02). It also has `postFilterThreshold` (default 1.0, i.e. pre-filtering). In Qdrant, "planning is performed for each segment independently". It prefers a full scan below a point-count threshold, estimates the cardinality of a filtered result before choosing a strategy, uses the payload index below a threshold and the filterable vector index above it, and uses ACORN when selectivity is low but cardinality is still high. The payload index also serves the cardinality estimate, and strict mode can block queries that filter on unindexed fields ("fail-fast behavior"). Qdrant notes that strategy selection "relies heavily on heuristics".
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs, living pages)
**Evidence:** `https://docs.vespa.ai/en/querying/nearest-neighbor-search-guide.html` (HTTP 200, via a redirect from `/en/nearest-neighbor-search-guide.html`); `https://qdrant.tech/documentation/search/search/` and `https://qdrant.tech/documentation/manage-data/indexing/` (HTTP 200, redirected from `/concepts/…`).
**Retrieved:** 2026-11-30T00:14:43Z (Vespa, Qdrant search); 2026-11-30T00:14:28Z (Qdrant indexing)
**Implication for the spec:** `Similar` under a KE filter uses G3's exact-count switch (EXACT when the matching set ≤ E_max, otherwise FILTERED-IVF; `37_G3` D5). A KQ predicate without an index is rejected at plan time on interactive tiers (D7).
**Outline delta:** CONFIRMS `37_G3` D5 for the KE entity-vector use.

### F9 — A graph database's cost planner runs on count statistics, samples index selectivity, and replans when statistics diverge

**Claim:** Neo4j's planner keeps "the number of nodes with a certain label", "relationships by type" and "relationships by type between nodes with a specific label", plus "selectivity per index" from a background full index scan triggered when updates reach `db.index_sampling.update_percentage` (default 5%). "Execution plans are cached and are not replanned until the statistical information used to produce the plan changes". `dbms.cypher.statistics_divergence_threshold` (default 0.75, "change is calculated as abs(a-b)/max(a,b)") and `dbms.cypher.min_replan_interval` (10 s) control replanning. Profiled plans report "Estimated Rows" next to actual "Rows" per operator.
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs, living pages)
**Evidence:** `https://neo4j.com/docs/operations-manual/current/performance/statistics-execution-plans/`; `https://neo4j.com/docs/cypher-manual/current/planning-and-tuning/execution-plans/` (both HTTP 200).
**Retrieved:** 2026-11-30T00:15:42Z
**Implication for the spec:** Per-(type, predicate, direction) counts and heavy-hitter degrees are first-class statistics. The plan cache holds join-order skeletons invalidated by divergence. Every operator emits estimate vs actual (D6, D14).
**Outline delta:** EXTENDS `29_F1` D8 (degree counts → planner statistics).

### F10 — Runtime re-optimisation from runtime statistics is a default in a major engine

**Claim:** Adaptive Query Execution (AQE) in Spark SQL uses runtime statistics "to choose the most efficient query execution plan" and is enabled by default since Apache Spark 3.2.0. It includes converting sort-merge joins to broadcast joins and splitting skewed partitions.
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** `https://spark.apache.org/docs/latest/sql-performance-tuning.html` (HTTP 200).
**Retrieved:** 2026-11-30T00:14:28Z
**Implication for the spec:** Re-plan at materialisation points (hop boundaries) from exact intermediate sizes (D7). With F2's runtime-parameter advice, this is the second source family for adaptivity.
**Outline delta:** none.

### F11 — Plan interchange and graph-pattern standards exist, but neither carries our semantics

**Claim:** Substrait "is a format for describing compute operations on structured data", designed for interoperability across languages and systems. Its spec "focuses on the semantics of each operation", with logical and physical relations and binary and text serialisations, for example to pass a compute plan from a SQL parser to an execution engine. GQL, ISO/IEC 39075:2024, is a standard for property graphs. It was published in April 2024 (the GQL standards site announced it on 2024-04-17; Wikipedia gives 12 April 2024). Its graph pattern matching language is kept "as identical as possible" to SQL/PGQ. In its model "property graphs are multigraphs", and the model "does not include n-ary relationships linking more than two entities".
**Status:** PARTIALLY VERIFIED. The ISO catalogue pages returned **HTTP 403** (`https://www.iso.org/standard/76120.html` at 2026-11-30T00:14:28Z; the OBP preview at 00:16:11Z), so the standard's text was **INACCESSIBLE**. Statements come from gqlstandards.org and Wikipedia (E6 for the date).
**Evidence class:** E4 (Substrait docs; gqlstandards.org, the committee-proponents' site), E6 (Wikipedia)
**Evidence:** `https://substrait.io/`; `https://www.gqlstandards.org/`; `https://en.wikipedia.org/wiki/Graph_Query_Language` (all HTTP 200).
**Retrieved:** 2026-11-30T00:14:28Z (Substrait); 2026-11-30T00:16:11Z (GQL)
**Implication for the spec:** Make the plan IR a typed, versioned serialisation in Substrait's spirit. Borrow GQL's pattern syntax for the debug text form. Neither standard expresses three-valued evidence semantics, valid time, exact-vs-candidate modes, deadlines or partiality, and qualified n-ary facts need reification (event entities, `29_F1` D3), so neither is the IR (D1).
**Outline delta:** RESOLVES A5 gap G-1 (language and IR form).

### F12 — Exa's verticals already use all four view shapes (cited, not re-fetched)

**Claim:** Library pages "live in the same index as the open web" (01_A7 F7). Flights are rendered on request from a flight graph with canonical URLs and sub-minute freshness (01_A7 F8). Places listings carry "up to ten matching places" per query area and cannot be re-fetched reliably (01_A7 F9). Publications have a dedicated index fused at query time (01_A7 F10). People and company search have their own pipelines and stable entity ids (01_A7 F11), with a narrower documented filter set (03_A3 F10; Q-51; ADR-081).
**Status:** VERIFIED (by the cited rows; not re-fetched here, per the common brief)
**Evidence class:** E1, E2
**Evidence:** 01_A7 F7–F11; 03_A3 F10.
**Retrieved:** n/a (cited findings, retrieved 2026-11-29 by A7 and A3)
**Implication for the spec:** The view-shape table (D13) is shape-faithful (Q-21). Whether Exa's KE produces these views is **unknown** (OQ-002); our target state is that it does (Q-22).
**Outline delta:** CONFIRMS HD-1 view shapes; RESOLVES OQ-002 for our design (the KE produces a, c, d; F5's live stores produce b).

---

## 6. Design on one page

```
 callers: H2 KEQuery (Search auto/deep, Answer) · H5 entity joins · Contents by id · listing renderer (c)
          · I3/I2 jobs · Agent Monitors (C2)                     │ CT-F5-2 {ExecContext, KQ, bind, caps}
                                                                 ▼
 ┌─ KE ROUTER / PLANNER (stateless, per region) ─────────────────────────────────────────────────────────┐
 │ 1 type-check KQ against the registry (CT-F1-1) · licence and sensitivity rules                        │
 │ 2 rewrite: push predicates down · low-cardinality objects → attribute bitmaps · closure postings       │
 │ 3 MEASURE leaf counts (exact) · degree sums · sampled hop selectivity (budget)                         │
 │ 4 enumerate plans (exhaustive DP ≤ 8 relations, ≤ 1 ms) · choose lead, direction, mode exact|candidate │
 │ 5 BIND t: K_R (Search) | t_safe over exact scope | cursor K · replicas with w ≥ t                      │
 │ 6 execute in rounds (one RPC per partition per round) · re-plan at hop boundaries if q-error > 10      │
 │ 7 validate candidates at t (S) · deny-check supports and entities before top-k · licence flags        │
 │ 8 merge · order · page (keyset | frozen list) · project views + citations · explain (CT-F5-3)         │
 └─────────┬─────────────────────────────────┬──────────────────────────────────┬───────────────────────┘
           ▼                                 ▼                                  ▼
 ENTITY PARTITION SERVERS (type, H(id))   ALIAS SERVERS (H(alias))        GEO SERVERS (Hilbert ranges)
 S · A · G(fwd + rev postings) · T · V    exact + fuzzy name/identifier   coverings → exact tests
 base@c + delta(c, w] · read@t · w        read@t · w                      read@t · w
           ▲                                 ▲                                  ▲
           └────────── KE COMMIT LOG (per bucket, ts order) ◀── COMMIT SERVICE (oracle · group commit · 2PC)
                                     │                               ◀── F2 assertion sets · F3 decisions · F4 statements
                                     └─▶ outbox: FC-2 EntityRevisionCommitted (a) · CT-073 change feed · FC-4 (c, d, links)
 PROMOTION CONTROLLER: base builds at cut c · staged bulk loads · validate · fenced CAS (CT-F5-6)
 LIVE STORES (b): per-key seq apply · store_version · template render (FC-3, CT-F5-10)
```

**Worked plan: "companies in Zurich with > 100 employees founded after 2015 whose CTO previously worked at a search engine".** Counts are illustrative E5.

```
MATCH (c:company)<-[:employer {title: CTO, valid ∋ now}]-(p:person)-[:employer {valid.to < now}]->(e:company)
WHERE c.hq_in_area = Resolve("Zurich", place) AND c.employee_count > 100 AND c.founded > 2015
  AND e.industry = web_search
RETURN DISTINCT c ORDER BY c.employee_count DESC LIMIT 25
```

1. **Resolve** "Zurich" on the alias server: one RPC, an exact alias → place id.
2. **Measure** on the company type group (≤ 2 partition servers, one round, ≈ 1 ms). `hq_in_area = Zurich` is 2×10⁴ yes. `employee_count > 100` is 1.4×10⁶ yes and 2×10⁷ unknown. `founded > 2015` is 9×10⁶ yes. The exact AND is **C1 = 600 yes (and 900 unknown)**. `industry = web_search` is 3×10³ yes.
3. **Choose direction from exact degree sums.**
   - Forward from the 600: `Σ in-degree(employer)` is 9×10⁴ edges.
   - Backward from the 3×10³ search companies: `Σ in-degree` is 6×10⁶, because big-tech hubs dominate.
   - The planner takes the forward plan, which is Unicorn's smaller-side rule (F4) with exact counts instead of guesses.
4. **One round on the person type group** (4 nodes). Each person partition runs three steps locally, because forward and reverse edges of a person are co-located:
   - the reverse posting `employer⁻¹ ∈ C1` with `title = CTO, valid ∋ now`, about 700 persons;
   - for each of them, the forward `employer` list with `valid.to < now`, tested against the shipped 3×10³-id set;
   - the result is about 20 persons with their `c`.
5. **Finish.** There is no candidate operator, so no validation is needed. The router deny-checks `support_sources` of the matching statements, projects `company@1` with 3 citations from the NVMe support index, and orders by `employee_count`.
   - It returns about 18 `yes` rows plus counts.
   - The 900 unknown-employee companies are returned as `unknown` rows only when the caller asks (Websets verification).
6. **The read timestamp.** Inside Search, t is `K_R`. For a job, t is `t_safe` over {company node, person group, alias partition}.
   - KE time: 4 rounds (resolve, measure, person group, project), ≈ 25 ms p50.

---

## 7. Deep dives (mechanism → invariant → decision)

### 7.1 A plan language for programs and LLMs, not people

**Mechanism.** The KE's callers are code paths and, in deep tiers, an LLM. A textual language would need a parser on the hot path and invites an LLM to invent relations. A typed IR inverts that:
- **construction** — a plan template or a constrained-decoding schema whose predicate field is a closed enum from the registry (the same discipline as `30_F2`'s extraction schemas);
- **validation** — a type checker over the registry's domain, range, datatype, unit and cardinality declarations (`29_F1` D3);
- **execution** — the planner.

Ungrounded criterion text ("a fast-growing startup") becomes a `residual_criterion` and is verified downstream (I3's three-valued verdicts). It is never compiled into text matching, which is `12_B4` D8's invariant.

**Inferred vs explicit.** Predicates inferred by H1 or the grounder restrict only the KE generator's own candidates. They never filter other generators, so routing stays additive (INV-21), and explicit request filters still apply to every generator (INV-20).

**Invariant.** INV-20, INV-21, INV-F5-d. **Decision.** D1.

### 7.2 Three-valued sets and what "exact" means

**Mechanism.** A predicate over statements valid at `T_v` evaluates per entity:
- **yes** — every best-rank, accepted statement satisfies it (for multi-valued predicates, some statement does);
- **no** — the evidence is present and contrary;
- **unknown** — no evidence; a dispute (two preferred values for a single-valued predicate, `29_F1` D5); a straddling range (`38_G4` §7.9); `truth_status ∉ {accepted}`; or every support suppressed.

`Not` swaps yes and no and keeps unknown. `And` and `Or` are Kleene min and max. `Traverse` yields `yes` for targets reached through yes-sources over yes-edges, and `unknown` for those reachable only through an unknown source or edge.

An **exact** result means: the yes-set and the unknown-set are exactly those of the KE at `t` for this expression, within declared caps. It is a statement about our knowledge at t. It is never a statement about the world (INV-15, INV-22): public text never says "there are N companies", only "N known entities match".

**Invariant.** INV-15; INV-G4-c; INV-F5-e. **Decision.** D2.

### 7.3 Measure first: why the KE can afford exact counts where a relational optimiser estimates

**Mechanism.** F2's lesson is that join-crossing correlations defeat summary statistics. Three properties of our layout remove most estimation:
- **(i) Leaf counts are free and exact.** Bitmap container counters, cell-range prefix counts, per-partition document frequencies and period-index counts (G4) give them.
- **(ii) Conjunctions on one type are cheap to count exactly.** They are computed on the partition, at ≈ 0.3 ms per dense AND on a company node and ≈ 1.2 ms on a person node (N12). This covers the attribute ∧ geo ∧ series core of QC-10.
- **(iii) Hop fan-out is exact before expansion.** It is `Σ degree(entity, pred, dir)` over the frontier, read from stored counts (`29_F1` D8) in O(|frontier|), or from the heavy-hitter table for hubs.

What remains uncertain is the *post-hop* selectivity of later predicates, for example "of the people who work at these 600 companies, how many are CTOs?". Index-based sampling (F3) estimates it: draw up to n frontier members, walk their edges through the adjacency index, test the predicate, under a budget of 10³ lookups (≈ 0.1 ms) on `auto` and 10⁴ on deep tiers and jobs. When measuring would exceed the tier's planning slack, the planner falls back to histogram estimates (`CT-F5-4`). KP-1 point plans skip measurement entirely, with a budget of 0, as F3 suggests for low-latency queries.

**Statistics under live updates.** Leaf counts are maintained by the delta (exact at `w`). Degree counts update with each statement version. Histograms and heavy-hitter tables rebuild at base promotion and on divergence. Plan-cache entries (template skeletons) are invalidated when a statistic they used drifts by `|a − b| / max(a, b) ≥ 0.5`, with a minimum re-plan interval of 10 s. That is Neo4j's rule (F9) with a tighter threshold, which is cheap because leaf counts are re-measured on every execution anyway.

**Invariant.** INV-F5-a (results never depend on statistics). **Decision.** D6, D7.

### 7.4 Read at t: base + timestamped delta, watermarks and the floor

**Mechanism.**
- **Apply.** Each partition applies its log in `ts` order, idempotently on `(key, ts)` (INV-13).
- **Delta first.** It appends changes to the in-RAM delta and only later folds them into a new base. Unicorn calls this "mutable index layer over immutable" (F4).
- **Watermark.** After applying everything `≤ w`, a replica publishes `w`, with heartbeats every ≤ 200 ms when idle.
- **Reads at t.** A read at `t ∈ [K_floor, w]` evaluates base ⊕ {delta entries with `ts ≤ t`}: bitmaps are base ∪ adds≤t ∖ removes≤t, and statements are the latest version ≤ t. That gives snapshot reads without rebuilding bitmaps, and it is what lets live updates and consistent reads coexist.

**Delta retention.** Every version is retained back to
`K_floor = min(now − MVCC window (≈ 1 h), oldest K_R among web releases inside the hot binding window, oldest live timestamp-pinned cursor)`.
That is about 5.8 GB per replica for an hour (N9). Older delta entries collapse to one version per key until the next base rebuild resets them, ≤ 69 GB per replica at a 12 h cadence. `14_B3` D10's GC horizon names only cursors and the MVCC window. Search binds `K_R`, which lags by L7 (p99 ≤ 60 min, close to the window), so the floor must also include it (CF-F5-4). An alarm fires when `now − K_R > 45 min`.

**Choosing t** (Spanner's rule, F5). For a KE-native plan, `t = min over p ∈ exact scope (max over replicas r of w_{p,r})`. Each partition is read from a replica with `w ≥ t`. A replica that falls behind is routed around and fenced from serving below its watermark. A failed RPC is retried on another replica with the same `(t, position)`.

**Adaptive switching.** An operator may switch from candidate to exact mid-plan only on partitions whose `w ≥ t` at admission. Watermarks only rise, so the switch never changes t (INV-11).

**The KE version.** It is `K = (ts, D)`. D names projection definitions such as the entity-vector encoder generation, so two replicas on different bases of the *same* D serve identical results at the same ts (INV-F1-f). A plan never mixes D values.

**Invariant.** INV-3, INV-11, INV-13, INV-F5-c. **Decision.** D4, D5.

### 7.5 Exact vs candidate operators and validation

**Mechanism.**
- **Candidate operators** are `Similar`, fuzzy `Resolve`, `TextSearch` and `Near`'s cell candidates. They read their latest version and do not hold `t` back.
- **Validation.** Each candidate's constraining predicates are re-evaluated at `t` by point reads on S (≈ 0.4 ms for 300 candidates, N14). Stale positives disappear. Matches newer than the candidate index are not found, which is a measured recall loss.
- **Lag bound.** Past a lag bound (PROPOSED: L6 p99 = 30 s behind `t`), the planner either replaces the candidate operator with an exact one when an exact access path exists (`Match` for names via the alias server, `geo_within` for areas), or returns `recall_bound` with `exhaustive = false`.

**`Similar` under filters** follows G3's switch:
- if the exact matching set (measured, §7.3) is `m ≤ E_max = 2×10⁵`, it scores all m codes (EXACT);
- otherwise it runs FILTERED-IVF with the partition's filter bitmap.

This is the Vespa and Qdrant pattern (F8). The query vector carries `encoder_gen`, and a mismatch with the projection's D is a type error. That is H2's FS-20 rule applied to the KE: the KE's entity vectors use the same off-the-shelf encoder generation as the web release's dense view, so H2's memoised query embedding serves both.

**Invariant.** INV-11, INV-25, INV-F5-a. **Decision.** D8.

### 7.6 Graph layout and hubs

**Mechanism.**
- **Forward lists** live with the subject. They hold the neighbour id, statement key, valid interval, rank and filterable qualifier codes such as a title class.
- **Reverse edges** are posting terms `(pred⁻¹, object)` held in the *subject's* partition. A hub's 10⁶ in-edges are therefore 10⁶ bits spread over its source type group: a vertex-cut by construction (F6).
- **Leaf-level set operations.** For a frontier set X, `employer⁻¹ ∈ X` is an OR over |X| terms per partition, which Unicorn's outer-term cap bounds at ≈ 10⁵ (F4). It intersects with attribute bitmaps in the same partition.
- **Both directions come from one statement version at one ts** (REQ-F1-16).

**Four rules bound the cost:**
1. **Low-cardinality objects become attributes.** If an object's in-degree exceeds 10⁵ and the predicate is `category-like` in the registry (country, industry, `instance_of`), "in the US" is an equality bitmap, not a traversal.
2. **Bounded-depth transitive predicates get closure postings.** For predicates like `located_in` with depth ≤ 8, the projection keeps `in_area:<area> → bitmap` of every entity whose chain reaches the area. It is maintained incrementally and rebuildable, and it is not a claim, so `29_F1` §8's "no materialised inference" intent is kept (CF-F5-2). Unbounded transitive predicates (`subsidiary`) recurse at query time with depth caps and cycle detection.
3. **Shortcut edges** (`backed_by`, which collapses company → funding round → investor) are **derived statements** (`29_F1` D5), added when plan logs show demand. This is Unicorn's selective denormalisation, never corroboration.
4. **Frontier caps:** 10⁴ on `auto`, 10⁵ on deep tiers; jobs stream through cursors. At a cap the planner does one of three things:
   - reverses direction or switches to a semi-join from the smaller side;
   - returns `ke_partial` with the true frontier size;
   - for jobs, hands off to a cursor.
   It never truncates silently (DI-129; INV-F5-b).

**Why not a native distributed graph database.** It answers single-version edges well, but our edges are qualified, versioned and three-valued, and they must intersect with attribute bitmaps at the leaf. Locality partitioning (edge-cut) of a power-law graph is poor (F6), and live updates move entities. Set-at-a-time hops cost one RPC per partition per round regardless of cut edges.

**Invariant.** INV-F5-b; REQ-F1-16. **Decision.** D9.

### 7.7 Bulk loads and promotion without downtime

**Mechanism.** Applying a billion-row onboarding through the log would take 5×10⁹ statements ÷ 5×10⁴/s ≈ 28 h, stalling `t_safe` for every plan reading those partitions.

**Instead, a staged load with one activation commit:**
1. F4 writes the load's rows as *staged*, tagged with `load_id`.
2. The base builder produces `B' = tables@c ∪ staged(load_id)`, with staged rows invisible.
3. Each replica loads `B'` per partition and catches up through the log (c, now].
4. When every partition of the affected type groups holds caught-up `B'`, the commit service commits `activate(load_id)` at `ts_b`. That is one small log record.
5. Partitions resolve staged visibility to `ts_b`, the way Percolator resolves a primary (`14_B3` F4). Reads at `t < ts_b` never see the load, and reads at `t ≥ ts_b` see all of it.

The activation transaction carries F4's reconcile set for statements touched by both the load and live commits in (c, ts_b] (assumption for F4, OQ-F5-2).

**Rebuilds** come in two kinds:
- **Same definition** (compaction, repartition, histogram refresh): bases are interchangeable at the same ts, so a swap happens per partition within the 30% RAM headroom (PROPOSED ≈ 300 buckets per node, so one swap needs ≈ 0.3% of a node).
- **Definition change** (new encoder, alias normaliser, closure rule): the change produces a new D and runs **blue/green by replica**. A replica rebuilt with D+1 serves requests bound to D+1. The region's routing pointer moves by fenced CAS with an `op_id` (INV-12). One replica carries the region's CPU load at ≈ 13% of target (N4), so a temporary fourth replica (+12 nodes ≈ $111k/month, ≈ $11k for a three-day migration) restores N+1 availability.

A web-stack encoder migration and the KE's D+1 switch are coordinated through `M` in the read set. The KE serves both generations until the web release no longer binds the old one.

**Invariant.** INV-3, INV-12, INV-F5-c. **Decision.** D11.

### 7.8 Stable enumeration (CT-072)

**Mechanism.**
- **Exact enumerations.** Within a base, ordinals follow `H(entity_id)`. Each partition streams its yes-set (and, if asked, its unknown-set) in ordinal order, resumes by binary search on `H(id) > last`, and merges its delta side-list. The router k-way merges the partitions by `(sort key, entity_id)`, cuts at the page size, and emits the next keyset.
- **Attribute-ordered enumerations** use per-partition sorted `(value, entity_id)` arrays. They exist only for registry predicates flagged `sortable`.
- **Ranked candidate enumerations** freeze the first `≤ 10⁴` validated ids in the router's cursor store at page 1 (DI-130), with an idle TTL of 15 min.
- **Pins.**
  - A timestamp pin lasts ≤ 1 h, and every page reads base + delta at the pinned `ts`.
  - A base pin lasts ≤ 7 days. It reads the base only at `base_cut` (`14_B3` D8 step 6), from the colder path of N16 with no latency guarantee.
- **Removal on every page.** Each page applies the current deny epoch. Keyset positions are sort keys, not offsets, so a suppression mid-traversal never shifts or skips anything (`14_B3` D10).
- **Expiry.** Past validity the cursor returns `CURSOR_VERSION_EXPIRED`. An explicit `continueAtLatest` re-issues a flagged cursor at the current version (`14_B3` D10). I3 re-pins and deduplicates on entity id (`45_I4`).
- **Cost control.** Open cursors are admission-controlled per tenant, and `K_floor` includes the oldest timestamp pin.

**Invariant.** INV-14, INV-4, INV-8. **Decision.** D10.

### 7.9 Proving the planner right

**Mechanism.** The program measures plan quality three ways and blocks two kinds of release.

**Measurements:**
- **(i) Online q-error.** Every operator records `(estimate, actual)` in the explain record, as Neo4j's "Estimated Rows" vs "Rows" does (F9). Histograms are kept per operator type, class and type group.
- **(ii) Shadow alternatives.** For 0.1% of KE queries, the router re-executes the best rejected alternative asynchronously on an off-peak replica at the same `t`. It records the latency regret `cost(chosen) / cost(best)` and asserts identical exact results.
- **(iii) Offline true-cardinality replay** (F2's method). Logged plans are re-optimised with measured cardinalities injected, which isolates estimation regret from cost-model regret.

**Correctness:**
- **Differential checking.** Golden and sampled queries run through every admissible plan, and through a slow reference evaluator over the tables at a fixed K. The run must show zero result diffs (INV-F5-a), and recall is measured for candidate plans against the exact reference.
- **Release gates.** A planner, statistics or cost-constant release goes through F6/K1. Fitting cost constants is configuration tuning under G1 ruling B15, not training (HD-9).

**Invariant.** INV-F5-a. **Decision.** D14.

---

## 8. Decisions

### D1 — The query language is an internal typed plan IR with a GQL-style debug text form; natural language enters only through a registry-bound grounder

**Decision:** CT-F5-1 as in §4.1, with `kq` versions released through K1. The producers are:
- plan templates (H1/H2, CT-062);
- I3/I2 and Agent Monitors adapters;
- the listing renderer;
- the **grounder** (CT-F5-9). This is one schema-constrained LLM call through I4's gateway in deep tiers and jobs only. Its output is cached per normalised criteria text and validated by the type checker, and unmapped criteria become residuals.

There is no public KE language (G1 ruling B5: Agent Monitors shape at C2, no bespoke API).
**Evidence class:** E3 (F1: greenfield language), E4 (F11), E5 (DI-129: "the NL parser proposes a typed plan, validated against the schema").
**Options considered:** (a) GQL/Cypher as the wire language; (b) SPARQL over an RDF projection; (c) SQL with property-graph extensions; (d) **a typed IR plus a grounder (chosen)**; (e) natural language straight into the planner.
**Why not the others:**
- (a)–(c) need a parser and still lack three-valued evidence semantics, valid time, exact-vs-candidate modes, deadlines and partiality (F11). They also let an LLM write any relation name, which is checked only at execution.
- (b) also requires the reified triple projection that `29_F1` D8 rejected as truth.
- (e) makes plans non-reproducible and unverifiable.

**Invariant:** INV-20, INV-21, **INV-F5-d**.
**Failure mode:** **The grounder maps a criterion to a plausible but wrong predicate**, for example "revenue" to `funding_total`. *Mitigation:* a grounding trace with rejected alternatives; an eval slice of criteria → predicate pairs (F6); residuals when the top-2 predicates are within a margin; I3 verification of samples.
**Implication for the spec:** Part VII specifies the IR, type rules and grounder. H1 builds templates. I3 consumes residuals.
**Outline delta:** RESOLVES A5 G-1 and OQ-019 (G-1 part); EXTENDS DI-129.

### D2 — Three-valued Kleene semantics, disputes as unknown, removal as unknown

**Decision:** §7.2. An exact response carries `counts{yes, unknown}` and `exhaustive`. Search uses yes rows only. Jobs may request unknown rows with `unknown_reasons`. A statement whose supports are all suppressed contributes unknown, never no.
**Evidence class:** E4 (range-encoded bitmaps, via `38_G4` §7.9's three-valued ranges), E5 (DI-107), E2 (Websets yes/no/unclear, `11_B1` §4.6).
**Options considered:** (a) two-valued (missing = false); (b) two-valued with a separate "unknown" side list; (c) **Kleene three-valued throughout (chosen)**.
**Why not the others:** (a) violates INV-15 (the "no funding" failure). (b) loses unknown through `Not` and joins.
**Invariant:** INV-15, INV-4, **INV-F5-e**.
**Failure mode:** **Unknown floods enumerations**, for example 2×10⁷ unknown `employee_count`. *Mitigation:* the counts are returned, verification spends only on unknown rows that pass the other predicates (DI-149), and K2 alarms on unknown share per predicate.
**Implication for the spec:** I3 maps yes/unknown to Websets criteria states. H3 bands yes-only KE claims (band 0, QC-03).
**Outline delta:** EXTENDS INV-15 to operator algebra.

### D3 — Co-located entity partitions, key-partitioned alias and geo services, and per-type node groups

**Decision:** §4.2. The placement rule per primary type is:
`g_type = max(⌈hot_bytes_type ÷ usable node RAM⌉, ⌈full-type scan ÷ per-node 10 ms budget⌉)`.
A small, hot type MAY be replicated `r_type` times inside the replica when RAM headroom allows. At the design point's 94.6% fill it does not, and CPU is not the constraint (N4), so the three replicas across the region are the hedging targets instead.

Illustrative 12-node layout, bin-packed at 94.6% fill: person g = 4; product (C3) g = 5; publication g = 2; place g = 1, plus the geo service; company g = 2, in the space left on two nodes. A C0–C2 type scan then touches 1–4 partition servers, a point lookup 1 and a resolve 1, which is consistent with the worksheet's 4 shards touched.
**Evidence class:** E4 (F4 verticals, result-id sharding; F5 replica selection), E5 (N7, N11, N12).
**Options considered:** (a) one service per backend (graph DB, search engine, vector DB, time-series DB, geo); (b) **co-located per entity bucket, separate alias and geo (chosen)**; (c) all types spread over all 12 nodes.
**Why not the others:**
- (a) makes every cross-backend intersection a network join, with five watermark families and five failure domains per plan.
- (c) puts every type scan on 12 partitions: 88.6% vs 96.1% of executions free of a straggler at n = 12 vs 4 (N11). It also spreads a 0.31 TB type over 12 nodes for no RAM benefit.

**Invariant:** INV-11 (one watermark per partition simplifies `t_safe`), INV-13.
**Failure mode:** **A hot type group** (company queries spike). *Mitigation:* CPU headroom is ≈ 20× (N4), so the first response is spreading reads across the region's replicas. If RAM headroom appears (for example, products leave the C0–C2 sizing, `q_candidate` 2), raise `r_company` at the next placement change.
**Implication for the spec:** X3 compares engines per service. G4's per-node arithmetic for companies changes (CF-F5-1). B2 relabels sub-requests (CF-F5-5).
**Outline delta:** CONFIRMS DI-110 ("the graph is a data model"); REFINES `38_G4` §2.5.

### D4 — Projections serve read@t from base + timestamped delta; watermarks per partition-replica; the K_floor horizon

**Decision:** §7.4. The delta retention horizon is `K_floor`. Watermark heartbeats are ≤ 200 ms. The watermark table (CT-F5-5) replicates to every router with a ≤ 500 ms refresh.
**Evidence class:** E4 (F4 mutable-over-immutable; F5 safe time), E5 (N9).
**Options considered:** (a) latest-only projections, reads at `w` only; (b) full MVCC inside every structure; (c) **immutable base + timestamped delta (chosen)**; (d) copy-on-write snapshots per release.
**Why not the others:**
- (a) cannot read at `K_R` or at a cursor's pin, and gives every backend its own "now", which is read skew.
- (b) costs version chains in every bitmap.
- (d) multiplies RAM by snapshots held, at 94.6% fill (N3).

**Invariant:** INV-3, INV-13, **INV-F5-c**.
**Failure mode:** **The delta grows past budget** under a write burst. *Mitigation:* an early base fold for that partition (same D), and admission throttling of bulk-flagged transactions (D11) before the delta exceeds 3× its hourly norm.
**Implication for the spec:** CT-F5-5 refines CT-067. `14_B3` D10's GC horizon gains `K_R` (CF-F5-4).
**Outline delta:** IMPLEMENTS `14_B3` D8 steps 3 and 6.

### D5 — One read timestamp per plan: K_R, t_safe over the exact scope, or the cursor's pin; KE version K = (ts, D)

**Decision:** The binding per caller:

| Caller | t |
|---|---|
| Search, Answer retrieval, Monitors retrieval, H5 joins, listings inside Search | `K_R` from the manifest (with its D) |
| Contents by entity id, listing re-fetch | `K_now` = `t_safe` over the plan's declared scope at admission |
| Jobs and Agent Monitors | `t_safe(B_exact)` at admission, or the cursor's K |
| As-of (C2) | `(T_tx, T_v)` against the history tables |

`t_safe` is Spanner's rule over partitions (§7.4). Every partition in the declared scope has `max w ≥ t` by construction. A partition reached at run time *outside* the declared scope with `max w < t` is waited on for up to 50 ms. After that the branch fails with `coverage.reasons ⊇ {backend_lag}` (INV-8); it never reads unbound.
**Evidence class:** E4 (F5), E5 (`14_B3` D4, D8).
**Options considered:** (a) one global regional `t_safe` for every plan; (b) **per-plan scope (chosen)**; (c) per-operator timestamps.
**Why not the others:** (a) lets one lagging partition age every plan. (c) is read skew, which INV-11 forbids.
**Invariant:** INV-11, INV-8, INV-9 (resolution at the bound K).
**Failure mode:** **An activated web release's `K_R` falls below `K_floor`** after a long L7 stall. *Mitigation:* the floor includes it by construction. If the stall outlives the delta budget, the release's KE joins fail loud (`ke_partial`), G5 is paged, and nothing reads at a different K.
**Implication for the spec:** CT-065 and CT-066 carry `K = (ts, D)` (CF-F5-3). G5 records D with `ke_cut`.
**Outline delta:** REFINES `14_B3` D4 (K's shape).

### D6 — Cardinalities: measure leaves and single-type conjunctions exactly; exact hop fan-out from degree counts; sample post-hop selectivity under a budget; statistics versioned

**Decision:** §7.3. CT-F5-4 holds:
- per (type, predicate) value counts, MCVs and `[lo, hi]` histograms;
- per (type, predicate, direction) degree histograms and an exact heavy-hitter table (top 10⁵ by degree);
- per-partition live counts.

Sampling budgets are 10³ / 10⁴ lookups. Plan-cache invalidation follows the divergence rule (§7.3).
**Evidence class:** E4 (F2, F3, F9), E5 (N12, N13).
**Options considered:** (a) histograms and an independence assumption (textbook); (b) learned cardinality models; (c) **measure + degree counts + sampling (chosen)**; (d) always execute and count everything.
**Why not the others:**
- (a) is F2's failure mode on correlated multi-hop queries.
- (b) is training, which HD-9 rules out, and is brittle to drift.
- (d) wastes the budget on large intermediates; F3 says spend on the small ones.

**Invariant:** INV-F5-a (statistics never change results).
**Failure mode:** **A correlation hides in a hop** ("CTOs of AI startups" sampled at the wrong end). The estimate is off 1000×, and the result is still correct. *Mitigation:* re-plan at the hop boundary (D7); q-error alarms per operator; a shadow regret slice.
**Implication for the spec:** F1's degree counts become a planner contract. K2 tracks statistics freshness.
**Outline delta:** RESOLVES the statistics part of GAP-L2-1.

### D7 — Physical planning: exhaustive enumeration of small plans, index-driven joins only, robust choices, adaptive re-planning at hop boundaries

**Decision:**
- **Enumeration.** Plans over ≤ 8 relations (entity sets and hops) are enumerated exhaustively over connected sub-plans in ≤ 1 ms; larger ones use greedy smaller-side-first.
- **Join methods.** Index-nested-loop over adjacency or postings, bitmap intersection, or hash join with tables sized at run time. Non-index nested-loop joins are never used (F2).
- **Lead vs verify.** The smallest exact set leads. Other predicates are verified on forward values when the lead set is ≤ 10⁴, otherwise intersected as bitmaps (G4's lead/verify, F5).
- **Robustness rule.** Among plans whose estimated costs are within 2×, prefer the one whose cost under a ×100 q-error on its uncertain inputs stays inside the tier's soft cap.
- **Adaptivity.** At each hop boundary the frontier is materialised and counted. If the q-error exceeds 10, the remainder is re-planned (direction flip, lead change), at most twice per query (F10).
- **Unindexed predicates.** On interactive tiers a predicate without an index is rejected at plan time with `UNSUPPORTED_PREDICATE` (Qdrant's strict mode, F8). Jobs may scan.
- **Worst-case optimal joins** are deferred to X3 for cyclic patterns (F7).

**Evidence class:** E4 (F2, F7, F8, F10), E5.
**Options considered:** (a) rule-based fixed plans per class; (b) pure cost-based plans with static execution; (c) **cost-based, robust and adaptive (chosen)**; (d) worst-case optimal joins everywhere.
**Why not the others:**
- (a) cannot adapt to the 600-vs-3,000 driving sets of §6 across tenants.
- (b) is F2's "purely cost-based" failure.
- (d) is slower without growing intermediates (F7).

**Invariant:** INV-F5-a, NFR-5.
**Failure mode:** **Re-plan oscillation** on a skewed frontier. *Mitigation:* the cap of two re-plans, then the best-known plan with `PARTIAL_RESULTS` if the deadline approaches.
**Implication for the spec:** CT-F5-3 records alternatives and re-plans. K1 owns the regret gate.
**Outline delta:** *(omitted from the public edition)*

### D8 — Candidate operators never return unvalidated rows; a recall-lag bound switches to exact or discloses

**Decision:** §7.5. Validation at `t` is on S. The lag bound is L6 p99, after which the operator switches to exact or returns `recall_bound`. `Similar` uses G3's E_max switch and requires an `encoder_gen` match. Hedging (H2) applies only to candidate RPCs. Exact RPCs fail over to another replica at the same `(t, position)` (F5).
**Evidence class:** E4 (F5, F8), E5 (`14_B3` D8 step 4).
**Options considered:** (a) trust candidate indexes; (b) **validate at t (chosen)**; (c) make every backend exact (hold t back).
**Why not the others:** (a) mixes versions, which is read skew. (c) lets the slowest ANN rebuild age every plan.
**Invariant:** INV-11, INV-25, INV-8.
**Failure mode:** **A validation storm** (a candidate backend returns 10⁵ stale ids). *Mitigation:* candidate `k` is capped per tier (300 on `auto`); the lag alarm fires; the operator switches to exact.
**Implication for the spec:** H2's `KEQuery` declares coverage. H3 trusts KE scores only within the entity list.
**Outline delta:** IMPLEMENTS `14_B3` D8 step 4.

### D9 — Graph layout: forward lists with subjects, reverse posting terms sharded by subject, attribute bitmaps for category-like objects, closure postings, derived shortcut edges, per-tier frontier caps

**Decision:** §7.6.
**Evidence class:** E4 (F4, F6), E5 (N8, N15).
**Options considered:** (a) a native distributed graph database as the adjacency backend; (b) adjacency lists by source only, scattering reverse hops to the object's partition; (c) **forward with subject plus reverse terms sharded by result id (chosen)**; (d) locality-partitioned graph (min edge-cut).
**Why not the others:**
- (a): see §7.6.
- (b) puts a hub's 10⁶ in-edges on one partition (F6's memory and work imbalance).
- (d) partitions power-law graphs poorly and decays under live updates (F6).

**Invariant:** **INV-F5-b**, REQ-F1-16.
**Failure mode:** **The closure posting for a large area drifts** after a `located_in` correction. *Mitigation:* closure maintenance is a projection apply on the correction's commit, plus a nightly rebuild diff (K2).
**Implication for the spec:** F1's registry gains `category_like` and `closure` projection flags (OQ-F5-9).
**Outline delta:** RESOLVES GAP-L2-1 and OQ-F1-3; CONFLICTS (softly) with `29_F1` §8 (CF-F5-2).

### D10 — The KE enumeration cursor (CT-072): keyset for exact plans, frozen lists for ranked plans, timestamp or base pins, deny re-check per page

**Decision:** §7.8. Page size is ≤ 1,000. The idle TTL is 15 min. The hard cap is ≤ the MVCC window for timestamp pins and ≤ 7 days for base pins.
**Evidence class:** E4 (`14_B3` F6, F7), E5 (DI-130).
**Options considered:** (a) offset pages; (b) a live keyset with no pin; (c) **pinned keyset plus frozen ranked lists (chosen)**; (d) materialising every result at page 1.
**Why not the others:** (a) and (b) break INV-14. (d) costs O(result) for one page.
**Invariant:** INV-14, INV-4, INV-8.
**Failure mode:** **A base pin outlives its base** after an early retirement. *Mitigation:* base retirement checks open pins (CT-F5-6) and `CURSOR_VERSION_EXPIRED` is explicit.
**Implication for the spec:** I3 and I4 implement re-pin and deduplication. J1 limits open cursors per tenant.
**Outline delta:** IMPLEMENTS `14_B3` D10.

### D11 — Promotion: staged bulk loads with one activation commit; per-partition swap for same-definition rebuilds; blue/green by replica for definition changes

**Decision:** §7.7. Validation before activation includes four checks:
- per-partition row and checksum equality with the tables at c;
- golden-query differential results against the serving replica at the same t;
- a recall eval for vector projections;
- F6/K1 gates.

Bases are retained 7 days. Rollback is a forward CAS to a retained base of the same logical state (`14_B3` D8 step 7).
**Evidence class:** E4 (`14_B3` F4 Percolator primary resolution; F4 here), E5 (N3, N4).
**Options considered:** (a) apply bulk loads through the log; (b) **staged load + activation commit (chosen)**; (c) double-buffer full bases inside each replica; (d) stop-the-world reload.
**Why not the others:**
- (a) stalls `t_safe` for ≈ 28 h.
- (c) does not fit at 94.6% fill.
- (d) violates the posting's "never take the system down" (F1).

**Invariant:** INV-3, INV-12, **INV-F5-c**.
**Failure mode:** **Activation fires while one replica still lacks `B'`.** *Mitigation:* the activation is conditional on the promotion controller's readiness record for every partition and replica (an output-complete cut, INV-3). A lagging replica is fenced from serving `t ≥ ts_b` until it loads `B'`.
**Implication for the spec:** F4 writes staged loads and reconcile sets (OQ-F5-2). CT-F5-6.
**Outline delta:** IMPLEMENTS `14_B3` D8 step 5; EXTENDS the posting's "bulk snapshot builds and live ingest".

### D12 — Live stores (view b): per-key ordered state, applied version, deterministic template render

**Decision:** CT-F5-10.
- **Store.** A live store holds `(entity key, local date) → state` for a rolling instance window (12 months for flight-like data, 01_A7 F8). It applies feed events in per-key `seq` order, idempotently on `(key, seq)`, and publishes `store_version` and a watermark (L3 p99 < 60 s).
- **Render.** A render reads one `store_version` and a `template_version`, with no LLM. The undated URL resolves to the entity-local date at `t_render` and returns the dated URL.
- **Identity and history.** Identity and schedule are KE claims (`29_F1` §5). Status is not. There is no history beyond the instance window, so renders are not reproducible across versions (`14_B3` D9).
- **Tier.** C2. Flight-like is a worked extension example (Q-13).

**Evidence class:** E1 (01_A7 F8), E5 (`14_B3` D9).
**Options considered:** (a) live status as KE claims; (b) **a separate per-vertical live store (chosen)**; (c) re-index live pages into the web index.
**Why not the others:** (a) turns 4M daily state changes into claim churn (`29_F1` §5). (c) makes freshness wait for L1i.
**Invariant:** INV-13, INV-4 (deny check at render).
**Failure mode:** **A feed gap** (missing `seq`). *Mitigation:* a gap buffer for ≤ 30 s, then a per-key `stale_since` flag in the render plus an alarm; a stale state is never shown as current.
**Implication for the spec:** Part VII owns live stores (HLD v1 box). The router dispatches `(entity, date)` renders (QC-08).
**Outline delta:** RESOLVES OQ-002 (the live-store owner).

### D13 — View shapes per Q-13 type, and FC-2 and FC-4 production

**Decision:**

| Type | (a) entity page | (b) render-on-request | (c) ephemeral listing | (d) dedicated index | KE engine (classes) | Declared lane · read mode · version source | Tier |
|---|---|---|---|---|---|---|---|
| company | indexed page via FC-2 | — | — | `category: company` index fed by CT-F5-7 (semantic; domain filters on the company site; date filters 400) | QC-03, 05, 06, 10, 11 | L7 · RM-F · `K_R`; `/contents` by id L6 · `K_now` | C0 |
| person | indexed page via FC-2 | — | — | `category: people` (`includeDomains` only, on the profile host) | same | same | C0 |
| publication | indexed page via FC-2 | — | — | the publication index fused with web (all filters) | author and cites hops, QC-11 | same | C0 |
| place | fetchable by id at `K_now` (rendered, not pre-indexed) | — | Places listing, ≤ 10 members (CT-F5-8) | — | geo and attribute predicates; near-me | L2/L3 · RM-R · `K_R` in Search, `K_now` on re-fetch | C1 |
| custom (generic) | — | — | — | — | Websets and Agent Monitors fields (`t:` namespace) | L6 · RM-KF | C2 |
| podcast, episode (extension example) | indexed page | — | — | optional | release-date series | L7 | ext. |
| flight-like (extension example) | identity pages through (b) | live store (D12) | — | — | schedule and identity claims | L3 · RM-R · store version | C2 |

**FC-2** is emitted from the revision transaction's outbox in per-entity `rev` order (CT-069). **FC-4** carries three things: (c) listings render at `K_R` or `K_now`; (d) CT-F5-7 records feed G5's dedicated-index builds at `ke_cut K_n`, with vector artifact keys so the web stack does not re-embed; and entity links (doc_key → entity_id from page-subject memberships) are published as a release view at `K_n`. Each type publishes a CT-040/CT-070 declaration with these fields plus the CT-G4-09 capability matrix.
**Evidence class:** E1/E2 (F12), E5 (`14_B3` D9; `11_B1` §4.10, D13).
**Options considered:** (a) the KE serves `category: company/people` directly; (b) **KE-fed dedicated indexes as web release components (chosen)**; (c) only entity pages (no dedicated index).
**Why not the others:**
- (a) breaks release pinning of Search's entity results (they would read the KE at `K_R` with KE-side ranking, not a release component) and duplicates H3's fusion inside the KE.
- (c) loses the per-category capability limits (narrower filter sets) that Exa documents (03_A3 F10).

**Invariant:** INV-9 (every id fetchable), INV-11 (release-aligned at `K_R`), INV-18.
**Failure mode:** **A place id in `entities[]` is not fetchable** because place pages are not indexed. *Mitigation:* `/contents` by entity id renders at `K_now` for every type, so INV-9 needs no indexing.
**Implication for the spec:** G5 builds view (d) from CT-F5-7. The H5 renderer handles place fetches.
**Outline delta:** CONFIRMS Q-22 target state; EXTENDS `11_B1` §4.10 (fetch-only place pages).

### D14 — Plan quality is measured and gated: q-error, shadow alternatives, true-cardinality replay, differential correctness

**Decision:** §7.9. The shadow fraction is 0.001. The gates are zero exact-result diffs; p95 latency regret ≤ 1.5 on every class slice; and no slice's recall drops below its baseline.
**Evidence class:** E4 (F2 method, F9), E3 (F1 "evals and metrics"), E5.
**Options considered:** (a) latency monitoring only; (b) offline benchmark only; (c) **online q-error + shadow + offline replay + differential checks (chosen)**.
**Why not the others:** (a) cannot tell a bad plan from a hard query. (b) misses drift in live statistics.
**Invariant:** **INV-F5-a**.
**Failure mode:** **Shadow load hurts the tail.** *Mitigation:* shadows run on an off-peak replica at JOB criticality and are shed first.
**Implication for the spec:** F6/K1 own the gate (A5 G-2). F5 emits CT-F5-3.
**Outline delta:** *(omitted from the public edition)*

---

## 9. Trade-offs and alternatives (by mechanism)

| Concern | Options (mechanism) | Chosen | Why | Exa's approach |
|---|---|---|---|---|
| Plan language | GQL/Cypher text · SPARQL · SQL+PGQ · **typed IR + grounder** | typed IR | no parser on the hot path; registry-typed; three-valued; modes and partiality explicit (F11) | the language is a greenfield decision (F1, E3); UNKNOWN which |
| Backend topology | one engine per backend · **co-located per bucket + alias + geo** · one monolith | co-located | leaf intersections; one watermark per partition | DISCLOSED in role text: "a distributed graph database" among several backends (F1, E3, 2026-10-22); internals UNKNOWN |
| Cardinality | histograms + independence · learned · **measure + degrees + sampling** | measure first | F2's errors; F3's cheap in-RAM sampling; N12 | "cost-based planning from cardinality estimates" (E3); method UNKNOWN |
| Snapshot reads | latest-only · full MVCC · **base + timestamped delta** · copy-on-write | base + delta | 5.8 GB per hour of history vs RAM-scale copies (N9) | "snapshot promotion, ordered application of live updates" (E3) |
| Read timestamp | global cut · **per-plan t_safe, replica max** · per-operator | per plan | Spanner's rule (F5); one lagging partition does not age every plan | "without ever serving an inconsistent result" (E3) |
| Graph layout | graph DB · by-source only · **forward + reverse terms by result id** · locality partitioning | Unicorn-style | hubs spread (F6); leaf set operations (F4) | UNKNOWN |
| Hubs | sample and truncate · **direction from exact degree sums, caps, attribute and closure postings, shortcut edges** | bounded and disclosed | never silent truncation (DI-129) | UNKNOWN |
| Joins | binary hash · **index-nested-loop + bitmaps** · worst-case optimal | index-driven | acyclic classes (F7); main memory is forgiving (F2) | UNKNOWN |
| Filtered vectors | post-filter · ACORN · **exact-count switch** | G3's switch | Vespa and Qdrant both switch on counts (F8) | Exa's web stack pre-filters (`37_G3` F1, 2024); KE UNKNOWN |
| Bulk loads | via log · stop-the-world · **staged + activation** | staged | no t_safe stall; atomic visibility | "bulk snapshot builds and live ingest that never take the system down" (E3) |
| Pagination | offset · live keyset · **pinned keyset + frozen ranked lists** | pinned | INV-14 | "stable pagination across versions" (E3); public Search has none (`11_B1` D11) |
| Verticals | KE serves categories · **KE-fed release components** · pages only | release components | release-aligned joins; per-category capability limits (03_A3 F10) | DISCLOSED: dedicated people/company/publication indexes, flight render-on-request, places listings (F12, E1) |

**Where we deliberately differ from a naive reading:** the graph is not the database (F1, DI-110); estimates are not trusted where measurement is cheap; and "eventually consistent by design" is a property of the storage, never of what a reader sees.

---

## 10. Failure modes and drills

| Drill | Inject | Detect | Recover | Invariant kept |
|---|---|---|---|---|
| F5-F1 Hub traversal | a reverse hop from a 10⁶-employee company on `auto` | the degree sum exceeds `ke_hop_cap_auto` before expansion | flip direction or semi-join from the smaller side; else `ke_partial` with the true frontier size | INV-F5-b |
| F5-F2 Estimate off 1000× | correlated "CTO of AI startups" | the q-error at the hop boundary exceeds 10 | re-plan the remainder (≤ 2); shadow regret records it | INV-F5-a (results unchanged) |
| F5-F3 Partition replica stalls | one person-partition replica stops applying | its `w` is flat; the heartbeat is missing | route to the replica with `max w`; fence the stalled one; L6 alarm | INV-11, INV-3 |
| F5-F4 All replicas of a partition stall | a log consumer bug | regional `t_safe` is flat for that partition | exact plans over it wait ≤ 50 ms, then `backend_lag`; candidate plans validate elsewhere | INV-8 |
| F5-F5 Promotion mid-pagination | a base promotion while a Webset pages a base pin | cursor `base_id` ≠ current | serve the pinned base from the cold path until TTL; then `CURSOR_VERSION_EXPIRED`; I3 re-pins and deduplicates | INV-14 |
| F5-F6 Bad base | a base with a corrupt geo partition | row and checksum mismatch, or a golden-query diff at validation | the activation never fires; rebuild from tables | INV-3, INV-F1-f |
| F5-F7 Partial bulk visibility | a crash between replica loads | the readiness record is incomplete | activation is conditional; nothing is visible until all partitions are ready | INV-F5-c |
| F5-F8 Merge across partitions | an F3 merge commits at `ts_c` over two buckets | a property test reads at `ts_c ± 1` | primary-record 2PC; both partitions visible only at `w ≥ ts_c` | INV-11, INV-9 |
| F5-F9 Grounder invents a relation | "employees who tweet" → `tweets_about` | the type checker rejects it (not in the registry) | a residual criterion → verification | INV-F5-d, INV-20 |
| F5-F10 Removal mid-enumeration | a source takedown while a cursor is open | the deny epoch advances | the next page drops rows whose supports are all suppressed; keyset unaffected | INV-4, INV-14 |
| F5-F11 Encoder mismatch | a request with encoder gen g+1 against D with g | the type check on `Similar` | route to the blue/green replica holding g+1, or `generator_skipped` | INV-11 |
| F5-F12 `K_R` ages past the floor | an L7 stall of 70 min | `now − K_R > 45 min` alarm | the floor already extends; beyond the delta budget, KE joins fail loud and G5 is paged | INV-8, INV-11 |
| F5-F13 Metro hot spot | an event surge on one Hilbert range | the geo partition's p99 | replicas for the hot range; a count- and load-balanced split at the next base | NFR-1 |
| F5-F14 Live-feed gap | a missing `seq` on a flight | gap detected in the buffer | a `stale_since` flag in the render; alarm | INV-13, INV-8 |

---

## 11. Evolution (v0 → design point → 10×)

- **v0 (X4 S1 "entities", one host).**
  - **Projections.** One process holds S, A, G, F and V over ≈ 10⁴ entities (`entities` v0). The geo projection is an in-process sorted array.
  - **Commit.** The commit service is a single-writer counter.
  - **Planner and IR.** The planner measures every leaf exactly (everything is tiny), picks the lead and direction by exact counts, and runs a fixed DP. KQ IR v1, the three-valued semantics, `K = (ts, D)` and the keyset cursor exist from day one, so no contract changes later.
  - **No grounder.** Templates only.
- **C0 design-point build.** Entity partition servers per type group; the alias and geo services; the watermark table; base + delta; FC-2 and view (d) feeds; Search at `K_R`; KP-1–KP-3 on `auto`.
- **C1–C2.** Places listings (c); the grounder for deep tiers and Websets; KP-4/KP-5; Agent Monitors and the KE change feed; as-of reads from the history tables; live stores (b).
- **10× (entities or QPS).**
  - More buckets per type and larger type groups. RAM grows linearly, but CPU still has ≈ 10× headroom (N4).
  - Sampling budgets stay constant, because they are per plan.
  - Hubs grow faster than averages (F6), so the heavy-hitter table and caps matter more.
  - **What deliberately does not change:** the IR, the three-valued semantics, the read-at-t contract and the plan-independence invariant.
- **Deliberately not built:** a public KE query language (G1 ruling B5); worst-case optimal joins (X3 option); learned cardinality or cost models (HD-9); materialised inference beyond projection-level closure postings.

---

## 12. Invariants upheld and proposed

| INV | How F5 upholds it |
|---|---|
| INV-3 | Projections are readable only at `t ≤ w` within `[K_floor, w]`; staged loads are invisible until activation; promotions are fenced and conditional |
| INV-4 | Entity suppression bitmap and `support_sources` probes before every top-k and on every page; citations re-checked at projection; counts after entity-scoped suppression |
| INV-5 | The explain record + K + statement → claims → evidence citations; grounding traces for typed criteria |
| INV-8 | `ke_partial`, `backend_lag`, `frontier_cap`, `CURSOR_VERSION_EXPIRED`; never a silent re-bind or truncation |
| INV-9 | `Ids` resolves merges at the bound K; every type fetchable by id at `K_now` (D13) |
| INV-11 | One `t` per plan; replica max-watermark routing; one D per plan |
| INV-12 | Promotion pointers and activation records are fenced CAS with `op_id` |
| INV-13 | Per-partition ordered idempotent apply on `(key, ts)`; live stores on `(key, seq)` |
| INV-14 | CT-072 as D10 |
| INV-15 | Kleene three-valued algebra; `NO_VALUE` only under declared scopes |
| INV-20, INV-21 | Typed predicates only through the registry; inferred predicates restrict only the KE generator |
| INV-22 | `exhaustive` is about the KE at t, never the world; counts phrased as "known entities" |
| INV-25 | Candidate rows are always validated or reranked downstream |
| **INV-F5-a** (proposed) | **Plan independence:** for an exact KQ plan, every physical plan the planner may choose returns the same yes-set, unknown-set and counts at the same K; plan choice and statistics change latency, never results |
| **INV-F5-b** (proposed) | **No silent caps:** an exact operator that hits a frontier, sample or cost cap never returns a truncated set as complete; the response carries `exhaustive = false`, the reason and the true frontier size |
| **INV-F5-c** (proposed) | **Read at t:** every projection used exactly serves the state at any `t ∈ [K_floor, w]`; a read at t observes every commit with `ts ≤ t` and none with `ts > t`, including staged loads (visible exactly from `ts_b`) |
| **INV-F5-d** (proposed) | **Grounding:** natural-language criteria become typed predicates only through the registry; ungrounded criteria are carried as residuals, never approximated (refines INV-20 and `12_B4` D8) |
| **INV-F5-e** (proposed) | **Removal → unknown:** a fact whose supports are all suppressed contributes unknown or drops the row, never `no` |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED in role text** (S-001, KE–Query posting, published 2026-10-22; F1): one engine over a distributed graph database plus vector, full-text, time-series and geo indexes; cost-based planning from cardinality estimates; eventually consistent by design, with snapshot promotion, ordered live updates and stable pagination; the query language and planner are greenfield.
> - **DISCLOSED** (01_A7 F8–F11, 2025-12…2026-11): dedicated people, company and publication indexes; flights rendered on request; places listings per query area.
> - **UNKNOWN** (CL-046): the planner, the storage layout and the consistency mechanism.

---

## Open questions

**Returned as `q_candidates`:**
1. **(Coordinator)** Adopt `K = (ts, D)` (the KE version names the projection-definition set) and the `K_floor` delta horizon (includes `K_R` of every release in the hot binding window) as refinements of `14_B3` D4 and D10 (CF-F5-3, CF-F5-4). *Recommendation:* adopt. Neither changes a public contract. Both close a gap where an encoder migration or an L7 stall could produce a read at an unservable K.
2. **(Coordinator / B2)** Should the design-point KE hot set include `product` entities (1.27×10⁹ ≈ 42% of `entities`; product is C3 in `11_B1` D13)? *Hedge used here:* the worksheet as is (12 nodes per replica). Excluding them gives ≈ 7.7 TB, 7–8 nodes per replica and −$185k to −$232k a month, and restores promotion headroom (RK-F5-3).

**For plane rows (not §Q):**
- **OQ-F5-1 (F3):** the merge mechanism. F5 assumes a primary-record two-phase commit through the commit service, rather than a single owner per resolution cluster (`14_B3` D8 step 2). Either works with D4 and D5.
- **OQ-F5-2 (F4):** staged bulk statements and the reconcile set at activation (D11). Also the dispute rule (two preferred values → unknown) for `single_at_valid_time` predicates (OQ-F1-2).
- **OQ-F5-3 (G5, X2):** the web manifest records `ke_cut` together with the KE definition-set id. View (d) components are built from CT-F5-7 at `K_n`.
- **OQ-F5-4 (F6, K1):** regret gate thresholds (p95 ≤ 1.5 PROPOSED) and the shadow fraction; a grounding eval slice.
- **OQ-F5-5 (I3):** consumption of unknown rows and residual criteria; re-pin semantics.
- **OQ-F5-6 (X3):** engines per service (custom partition servers vs composing OSS engines); worst-case optimal joins for cyclic patterns.
- **OQ-F5-7 (B2):** fold §2.4's rows. Relabel `ke_backends_touched × ke_shards_touched` as "partition RPCs per query" (CF-F5-5).
- **OQ-F5-8 (H1):** alias-snapshot (router release) vs alias-server consistency. Pin the snapshot to the `K_R` of the release it ships with.
- **OQ-F5-9 (F1):** registry flags `category_like`, `closure(depth)`, `sortable` and filterable qualifiers (D9, D10).
- **OQ-F5-10 (F2, operator via F2's open question):** whether licensed-but-not-displayable vendor values may be used in filters. *Hedge:* only with an explicit `use` permission in `license_class`; never displayed.

## Spec requirements emitted

1. **REQ-F5-01 (MUST)** KE queries are expressed in the versioned KQ IR (CT-F5-1) and type-checked against the registry (CT-F1-1). An unknown predicate, a datatype mismatch or a unit mismatch is rejected before execution. *Acceptance:* a fuzzed IR corpus yields zero executions of an ill-typed plan.
2. **REQ-F5-02 (MUST)** Every KQ expression evaluates under Kleene three-valued semantics. Disputes, straddling uncertain ranges, missing evidence and fully suppressed supports are unknown. Exact counts never count unknown as yes. *Acceptance:* the "no funding" and dispute fixtures return unknown; a property test over `Not`/`And`/`Or` matches the Kleene tables.
3. **REQ-F5-03 (MUST)** Predicates inferred by H1 or the grounder restrict only the KE generator's own output and never filter other generators or relax explicit filters. *Acceptance:* a routing trace shows baseline generators unaffected by inferred KE predicates (INV-21).
4. **REQ-F5-04 (MUST)** Natural-language criteria become typed predicates only through the registry-bound grounder (CT-F5-9). Ungrounded criteria are returned as residuals. *Acceptance:* a criteria fixture with an unmapped phrase yields a residual and no text-match predicate.
5. **REQ-F5-05 (MUST)** Every plan binds exactly one KE version `K = (ts, D)`: `K_R` for Search-family callers, `t_safe` over the plan's exact scope for KE-native callers, or the cursor's pin. Every exact operator reads at that ts. *Acceptance:* the trace audit shows one K per plan; a mixed-K plan fails the type check.
6. **REQ-F5-06 (MUST)** `t_safe` for a plan is `min over its exact-scope partitions of (max over replicas of w)`. Each partition read goes to a replica with `w ≥ t`, and a failed exact RPC is retried elsewhere with the same `(t, position)`. *Acceptance:* the stalled-replica drill (F5-F3) returns identical results.
7. **REQ-F5-07 (MUST)** Every projection used exactly serves the state at any `t ∈ [K_floor, w]` (base + timestamped delta). `K_floor` = min(now − MVCC window, oldest `K_R` in the hot binding window, oldest timestamp pin). *Acceptance:* reads at random t in the window match the reference evaluator on the tables; an alarm fires at `now − K_R > 45 min`.
8. **REQ-F5-08 (MUST)** Candidate operators (`Similar`, fuzzy `Resolve`, `TextSearch`, `Near` candidates) never return rows unvalidated at t. Past a lag of L6 p99, the operator switches to an exact access path or the response carries `recall_bound` and `exhaustive = false`. *Acceptance:* a stale-candidate injection returns no stale positive.
9. **REQ-F5-09 (MUST)** `Similar` requires the query vector's `encoder_gen` to match the projection definition in D. It uses EXACT scoring when the measured filter set ≤ E_max, otherwise FILTERED-IVF. *Acceptance:* the encoder-mismatch drill (F5-F11); the S-QC10 slice by selectivity bucket.
10. **REQ-F5-10 (SHOULD)** The planner measures leaf cardinalities and single-type conjunction counts exactly when the cost fits the tier's planning budget (≤ 1 ms on `auto`). *Acceptance:* the explain records show exact counts for ≥ 95% of KP-2/KP-3 leaves.
11. **REQ-F5-11 (MUST)** Hop fan-out is computed from stored per-(entity, predicate, direction) degree counts, and from the heavy-hitter table for hubs, before expansion. *Acceptance:* the frontier estimate equals the actual pre-dedup frontier on a golden set.
12. **REQ-F5-12 (SHOULD)** Post-hop selectivity is estimated by index-based sampling under per-tier budgets (`ke_sample_budget_*`), falling back to histograms. *Acceptance:* the q-error p90 on hop operators ≤ 10 on the K1 slice.
13. **REQ-F5-13 (SHOULD)** Plans over ≤ 8 relations are enumerated exhaustively within ≤ 1 ms. Joins are index-nested-loop, bitmap intersection or run-time-sized hash joins; non-index nested-loop joins are never used. *Acceptance:* the planner micro-benchmark; an operator-catalogue lint.
14. **REQ-F5-14 (SHOULD)** When a materialised hop frontier's q-error exceeds 10, the remainder of the plan is re-planned, at most twice per query. *Acceptance:* the F5-F2 drill shows a re-plan and an unchanged result.
15. **REQ-F5-15 (MUST)** Plan independence: for exact plans, every admissible physical plan returns the same yes-set, unknown-set and counts at the same K (INV-F5-a). *Acceptance:* the differential checker over golden and sampled queries reports zero diffs per planner release.
16. **REQ-F5-16 (MUST)** Reverse adjacency is stored as `(pred⁻¹, object)` posting terms in the subject's partition, and forward lists with the subject. Both are written from one statement version at one ts. *Acceptance:* a property test finds no hanging inverse (with REQ-F1-16); a hub's in-edges are spread across its sources' partitions.
17. **REQ-F5-17 (MUST)** Every traversal has a per-tier frontier cap (10⁴ `auto`, 10⁵ deep; jobs via cursors). At the cap the planner reverses direction or switches to a semi-join, or returns `ke_partial` with the true frontier size. A truncated set is never returned as complete (INV-F5-b). *Acceptance:* the F5-F1 drill.
18. **REQ-F5-18 (SHOULD)** Registry predicates flagged `category_like` are served as attribute equality bitmaps. Bounded-depth transitive predicates get rebuildable closure postings. Shortcut edges exist only as derived statements. *Acceptance:* "companies in the US" executes as a bitmap; a closure rebuild diff is zero.
19. **REQ-F5-19 (MUST)** Projections are co-located per entity bucket (S, A, G, T, V, support index) with one watermark per partition-replica. The alias index is partitioned by normalised key, and geo by Hilbert range. *Acceptance:* a deployment manifest check; a point lookup costs one partition RPC.
20. **REQ-F5-20 (SHOULD)** Types are placed on type groups sized by the D3 rule. Small, hot types MAY be replicated inside a replica when RAM headroom allows. *Acceptance:* the placement report; C0–C2 type-scan plans touch ≤ 4 partition servers at the design point.
21. **REQ-F5-21 (MUST)** The commit service assigns one timestamp per KE transaction from a batched monotone oracle. It group-commits per bucket and commits multi-partition transactions atomically at one ts. Partitions apply the log in ts order idempotently on `(key, ts)` and heartbeat watermarks every ≤ 200 ms. *Acceptance:* the out-of-order and duplicate-delivery tests (INV-13, INV-16); the merge drill F5-F8.
22. **REQ-F5-22 (MUST)** L6 (`t_ke_commit` → `t_ke_vis`) is measured per region as mergeable histograms against p50 ≤ 5 s and p99 ≤ 30 s. *Acceptance:* the K2 lane dashboard.
23. **REQ-F5-23 (MUST)** Bulk loads above a size threshold are staged and become visible through one activation commit at `ts_b`, conditional on readiness of every affected partition and replica. *Acceptance:* the F5-F7 drill; reads at `ts_b − 1` and `ts_b` differ by exactly the load.
24. **REQ-F5-24 (MUST)** Same-definition rebuilds swap per partition after catch-up and validation. Definition changes create a new D and switch per region by fenced CAS after blue/green replica readiness. Bases are retained 7 days. *Acceptance:* the bad-base drill F5-F6; a promotion record with `op_id` and epoch.
25. **REQ-F5-25 (MUST)** The KE enumeration cursor implements CT-072 per D10: keyset over `(sort key, entity_id)` for exact plans; a frozen list of ≤ 10⁴ ids for ranked plans; timestamp pins ≤ the MVCC window or base pins ≤ 7 days; a deny re-check on every page; explicit `CURSOR_VERSION_EXPIRED`. *Acceptance:* traversal under concurrent inserts, deletes, removals and promotion shows no duplicate, skip or mix (INV-14).
26. **REQ-F5-26 (MUST)** Exact operators drop suppressed entities and statements whose supports are all suppressed before any top-k cut and on every page. Returned citations are re-checked. Aggregate counts apply entity-scoped suppression. *Acceptance:* the remove-then-read matrix rows for KE queries, cursors and change feeds (INV-4).
27. **REQ-F5-27 (MUST)** Every `KEQuery` response carries `K_read`, `counts`, `exhaustive`, `coverage` (with reasons ⊆ {`ke_partial`, `frontier_cap`, `sample_budget`, `backend_lag`}) and an explain reference. *Acceptance:* a schema test; H2's `PARTIAL_RESULTS` mapping of `ke_partial`.
28. **REQ-F5-28 (MUST)** Every operator records estimated and actual rows. A shadow slice (`ke_shadow_fraction`) executes the best rejected alternative at the same K. Planner, statistics and cost-constant releases pass F6/K1 gates on zero result diffs and latency regret. *Acceptance:* the gate record per release.
29. **REQ-F5-29 (MUST)** Each Q-13 type publishes a view-shape declaration (view shape, lane, read mode, version source, re-fetch determinism, removal check point, capability matrix) per D13. *Acceptance:* the declaration lint; the router rejects undeclared filters before dispatch.
30. **REQ-F5-30 (MUST)** FC-2 `EntityRevisionCommitted` is emitted from the revision transaction's outbox in per-entity `rev` order. Listings (CT-F5-8) are deterministic in member ids, ordered by `(rank, entity_id)`, ≤ 10 members. *Acceptance:* the FC-2 reorder test; the listing re-fetch test drops only removed members.
31. **REQ-F5-31 (SHOULD)** View (d) dedicated indexes are built by G5 from the CT-F5-7 feed at `ke_cut K_n`, with vector artifact keys so the web stack does not re-embed. *Acceptance:* a manifest shows view (d) components at `K_n`; zero duplicate embedding jobs.
32. **REQ-F5-32 (MUST, C2)** Live stores apply feed events in per-key `seq` order, publish `store_version` and a watermark, and render deterministically from `(store_version, template_version)`. Gaps are flagged `stale_since`. *Acceptance:* the S-QC08 slice; the live-feed gap drill F5-F14.
33. **REQ-F5-33 (MUST)** Values whose `license_class` forbids display are never projected into responses, and they are used in filters only with an explicit `use` permission. *Acceptance:* a forbidden-display fixture never renders (with REQ-F2-25).
34. **REQ-F5-34 (SHOULD)** Server-side latency per plan class meets §2.3 (PROPOSED) at the design-point load, and inside Search the KE generator fits `bud_auto_retrieve`. *Acceptance:* the KE latency dashboard per class; the auto p99 trace budget.
35. **REQ-F5-35 (MUST)** On interactive tiers a predicate without an index is rejected at plan time with `UNSUPPORTED_PREDICATE`; jobs may scan under a cost cap. *Acceptance:* a strict-mode test.
36. **REQ-F5-36 (MUST)** Public text derived from KE counts names the population as known entities at K, never a world count (INV-22). *Acceptance:* an I1/I2 output lint.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- Exa job board JSON, "Software Engineer, Knowledge Engine – Query" (`d785f622…`) · posting · exa · E3 · 2026-10-22 · 2026-11-30T00:15:42Z · https://api.ashbyhq.com/posting-api/job-board/exa · read (re-fetch of S-001)
- Leis et al., "How Good Are Query Optimizers, Really?" · paper · query optimisation · E4 · PVLDB 9(3), 2015 · 2026-11-30T00:13:29Z · https://www.vldb.org/pvldb/vol9/p204-leis.pdf · read
- Leis et al., "Cardinality Estimation Done Right: Index-Based Join Sampling" · paper · query optimisation · E4 · CIDR 2017 · 2026-11-30T00:13:29Z · https://www.cidrdb.org/cidr2017/papers/p9-leis-cidr17.pdf · read
- Curtiss et al., "Unicorn: A System for Searching the Social Graph" · paper (production) · graph search · E4 · PVLDB 6(11), 2013 · 2026-11-30T00:13:29Z · https://www.vldb.org/pvldb/vol6/p1150-curtiss.pdf · read
- Corbett et al., "Spanner: Google's Globally-Distributed Database" · paper · distributed databases · E4 · OSDI 2012 · 2026-11-30T00:13:29Z · https://www.usenix.org/system/files/conference/osdi12/osdi12-final-16.pdf · read
- Gonzalez et al., "PowerGraph" · paper · graph systems · E4 · OSDI 2012 · 2026-11-30T00:13:29Z · https://www.usenix.org/system/files/conference/osdi12/osdi12-final-167.pdf · read
- Freitag et al., "Adopting Worst-Case Optimal Joins in Relational Database Systems" · paper · joins · E4 · PVLDB 13(11), 2020 · 2026-11-30T00:13:29Z · https://www.vldb.org/pvldb/vol13/p1891-freitag.pdf · read
- Vespa: nearest neighbor search guide · OSS docs · vector search · E4 · living · 2026-11-30T00:14:43Z · https://docs.vespa.ai/en/querying/nearest-neighbor-search-guide.html · read (also `…/querying/nearest-neighbor-search.html`)
- Qdrant: Search (query planning) · OSS docs · vector search · E4 · living · 2026-11-30T00:14:43Z · https://qdrant.tech/documentation/search/search/ · read
- Qdrant: Indexing · OSS docs · vector search · E4 · living · 2026-11-30T00:14:28Z · https://qdrant.tech/documentation/manage-data/indexing/ · read
- Neo4j Operations Manual: statistics and execution plans · OSS docs · graph databases · E4 · living · 2026-11-30T00:15:42Z · https://neo4j.com/docs/operations-manual/current/performance/statistics-execution-plans/ · read
- Neo4j Cypher Manual: execution plans · OSS docs · graph databases · E4 · living · 2026-11-30T00:15:42Z · https://neo4j.com/docs/cypher-manual/current/planning-and-tuning/execution-plans/ · read
- Apache Spark: SQL performance tuning (AQE) · OSS docs · query engines · E4 · living · 2026-11-30T00:14:28Z · https://spark.apache.org/docs/latest/sql-performance-tuning.html · read
- Substrait home · spec docs · plan interchange · E4 · living · 2026-11-30T00:14:28Z · https://substrait.io/ · read
- GQL Standards site · standards proponents · graph query languages · E4 · 2024-04-17 (announcement) · 2026-11-30T00:16:11Z · https://www.gqlstandards.org/ · read
- Wikipedia: Graph Query Language · encyclopedia · graph query languages · E6 · living · 2026-11-30T00:16:11Z · https://en.wikipedia.org/wiki/Graph_Query_Language · read
- ISO/IEC 39075:2024 catalogue page · standard · graph query languages · E4 · 2024 · attempted 2026-11-30T00:14:28Z and 00:16:11Z (OBP) · https://www.iso.org/standard/76120.html · **INACCESSIBLE** (HTTP 403 both)

### Claims (load-bearing)

- CL-F5-1 · Exa's KE–Query posting states the graph "is eventually consistent by design" while being fed by live updates and bulk snapshots, and that no off-the-shelf system answers its queries at agent speed · E3 · knowledge query · 2026-10-22 · VERIFIED · S-001
- CL-F5-2 · Industrial cardinality estimators routinely err by orders of magnitude on multi-join queries; cost-model errors are dwarfed by estimation errors; in main memory an index-nested-loop instead of a hash join costs ≤ 5× · E4 · query optimisation · 2015 · VERIFIED · Leis 2015
- CL-F5-3 · Index-based join sampling keeps sample size roughly constant per join and runs under a lookup budget; in RAM ≈ 100 ns per lookup · E4 · query optimisation · 2017 · VERIFIED · Leis 2017
- CL-F5-4 · Unicorn shards posting lists by result id, layers a mutable index over an immutable one, caps apply operands (≈ 5,000 inner; ≈ 10⁵ outer), plans from the smaller side to avoid truncation, and replicates per-type verticals · E4 · graph search · 2013 · VERIFIED · Unicorn
- CL-F5-5 · Spanner serves a snapshot read at t from any replica with t ≤ tsafe = min(tPaxos, tTM) · E4 · distributed databases · 2012 · VERIFIED · Spanner
- CL-F5-6 · Natural graphs have power-law degree distributions (α ≈ 2); hashed vertex placement cuts most edges · E4 · graph systems · 2012 · VERIFIED · PowerGraph
- CL-F5-7 · Worst-case optimal joins beat binary joins only with growing intermediate results · E4 · joins · 2020 · VERIFIED · Freitag 2020
- CL-F5-8 · Vespa and Qdrant choose exact vs approximate filtered-vector strategies from an estimated filter cardinality (Vespa `approximateThreshold` default 0.02) · E4 · vector search · living · VERIFIED · Vespa, Qdrant docs
- CL-F5-9 · Neo4j replans cached plans when statistics diverge by ≥ 0.75 (abs(a−b)/max(a,b)), at most every 10 s, and samples index selectivity at 5% updates · E4 · graph databases · living · VERIFIED · Neo4j docs

### Glossary

- **KQ IR:** the KE's internal, typed, versioned plan language (CT-F5-1).
- **Grounder:** the schema-constrained LLM step that maps natural-language criteria to registry predicates; outputs `GroundedCriteria`.
- **Residual criterion:** a criterion the grounder could not type; verified downstream, never text-matched.
- **Exact operator / candidate operator:** returns the KE's state at t / returns a scored candidate set validated at t.
- **Exact scope:** the set of partitions a plan reads exactly; it determines `t_safe`.
- **Type group:** the node set holding a primary type's partitions.
- **Reverse posting term:** `(pred⁻¹, object) → bitmap` of subjects, stored in the subject's partition.
- **Closure posting:** a rebuildable bitmap of entities whose bounded transitive chain reaches an area.
- **Base + delta:** an immutable projection base at cut c plus a timestamped in-RAM change set serving read@t.
- **K_floor:** the oldest timestamp a partition must still serve (MVCC window, `K_R` of hot releases, timestamp pins).
- **Definition set (D):** the projection definitions (encoder generation, normalisers, closure rules) that, with ts, form the KE version.
- **Staged load / activation commit:** a bulk load built into bases invisibly and made visible by one commit.
- **Plan independence:** all admissible plans of an exact query return identical results at one K.
- **q-error:** max(estimate/actual, actual/estimate).

### Contracts

- CT-F5-1 KQ plan IR · producers H1/H2, grounder, I3, I2, Agent Monitors, listing renderer → KE router · typed, versioned, three-valued · new
- CT-F5-2 `KEQuery` RPC · KE router → H2, H5, Contents, I3/I4, Agent Monitors · K_read, counts, exhaustive, coverage, cursor · new; implements CT-H3-01 for entities
- CT-F5-3 plan explain record · router → H2, K1/F6, K2 · estimates vs actuals, alternatives, re-plans · new
- CT-F5-4 KE statistics catalogue · partition servers → planner, H1, K2 · versioned; divergence-triggered replanning · new
- CT-F5-5 watermark table / safe-time service · KE services → routers, H2, FC-2, K2 · per partition-replica `w`, `K_floor` · refines CT-067
- CT-F5-6 promotion and activation records · promotion controller → routers, K1, K2 · fenced CAS, `op_id`, staged-load activation · refines CT-067
- CT-F5-7 FC-4(d) entity-document feed · KE → G5 · rev-ordered, vector artifact keys · refines CT-070
- CT-F5-8 listing plan + render contract (view c) · KE → listing renderer · deterministic members · refines CT-070
- CT-F5-9 `GroundedCriteria` · grounder → I3, I2, H4 · typed fragment + residuals + trace · new
- CT-F5-10 live-store contract (FC-3) · live stores → router, renderer · per-key seq, store_version · refines CT-070
- CT-065 / CT-066 · **change requested**: K becomes `(ts, D)`; the manifest records D with `ke_cut` (CF-F5-3)
- CT-072 · implemented per D10 (keyset vs frozen lists; pin classes)

### Invariants

- Confirmed: INV-3, -4, -5, -8, -9, -11, -12, -13, -14, -15, -20, -21, -22, -25 (mechanisms in §12).
- Proposed: **INV-F5-a** plan independence · **INV-F5-b** no silent caps · **INV-F5-c** read at t over `[K_floor, w]`, including staged loads · **INV-F5-d** grounding only through the registry · **INV-F5-e** removal → unknown, never no.

### Conflicts

- **CF-F5-1** · `38_G4` §2.5/§7.9 spread company partitions over all 12 KE nodes (5.8×10⁶ per node) vs F5 D3, which concentrates each type on a node group sized by its RAM and scan cost (company on ≤ 2 nodes) · recommended: adopt D3. G4's per-partition mechanism is unchanged; the arithmetic scales (N12).
- **CF-F5-2** · `29_F1` §8 "transitive closure is a query-time operator" vs F5 D9 closure postings for bounded-depth predicates · recommended: allow them as rebuildable projections, not claims (INV-F1-f holds).
- **CF-F5-3** · `14_B3` D4 K = timestamp (or base + ts) vs F5 K = (ts, D) · recommended: extend CT-065/CT-066 (`q_candidate` 1).
- **CF-F5-4** · `14_B3` D10 GC horizon `min(oldest cursor K, now − MVCC window)` omits `K_R` of hot releases · recommended: `K_floor` (`q_candidate` 1).
- **CF-F5-5** · `13_B2` models KE sub-requests as backends × shards (3 × 4) vs co-located partitions (one RPC per partition per round) · recommended: relabel the row; the current value stays a conservative upper bound.

### Open questions

- OQ-F5-1…OQ-F5-10 as listed under §Open questions (owners F3, F4, G5/X2, F6/K1, I3, X3, B2, H1, F1, F2/operator).
- `q_candidates`: `K = (ts, D)` and `K_floor` (coordinator); products in the KE design-point hot set (coordinator/B2).

### Risks

- **RK-F5-1** hub and category traversals blow interactive budgets · mitigated by D9 caps, direction choice and attribute/closure postings · owner F5.
- **RK-F5-2** correlated misestimates inflate latency · mitigated by measure-first planning, re-planning and the regret gate (D6, D7, D14) · owner F5/K1.
- **RK-F5-3** 94.6% RAM fill leaves no room for full-base double-buffering · mitigated by per-partition swaps, blue/green by replica, and the product-scope `q_candidate` · owner F5/B2.
- **RK-F5-4** `K_R` ages toward the MVCC window under L7 stalls · mitigated by `K_floor` and the 45-min alarm · owner F5/G5.
- **RK-F5-5** the grounder picks a wrong predicate · mitigated by residual margins, an eval slice and sampled verification · owner F5/F6.

### Design inputs

- DI-129 (KE query planning) **confirmed and specified** (D1, D6, D7, D9).
- DI-130 (stable pagination) **confirmed** (D10), with keyset vs frozen-list modes.
- DI-110 ("the graph is a data model, not an engine") **confirmed** (D3, D9).
- DI-107 (open-world semantics) **extended** to the operator algebra (D2).
- DI-100 (bitemporal semantics) **served** via as-of plans against the history tables (§2.3, D5).
- DI-195 (KE commit, watermarks, `t_safe`, validation, promotion) **implemented** (D4, D5, D8, D11).
- New: **DI-F5-1** · G5 records D with `ke_cut` and builds view (d) from CT-F5-7 → G5. **DI-F5-2** · I3 consumes unknown rows and residual criteria → I3. **DI-F5-3** · F1 registry flags `category_like`, `closure`, `sortable`, filterable qualifiers → F1. **DI-F5-4** · F4 staged bulk loads and activation reconcile sets → F4. **DI-F5-5** · K1/F6 planner gate on CT-F5-3 → K1, F6.
