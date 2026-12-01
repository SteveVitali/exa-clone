# 39_G5 — Index build, sharding, value tiers, replication and release publication

**Stream:** G (indexing)
**Ledger rows covered:** G5. It also answers the items other notes handed to G5: Y2 §9.3 R2 / Q-38 C2 (cross-region transport, "G5 decides"); OQ-070 / OQ-B3-07 (required vs optional views per tier); OQ-066 / RK-B3-01 (pin retention cost); RK-043 (1,440 manifests per day per region); OQ-G3-7 and OQ-G3-9 (checksum-verifiable regional materialisation; the T2 ordinal ceiling); G3-DI-3 (codebook closure, compaction cadence); H2's CT-H2-2 and DD3 requirements (multi-release residency, status codes, the replica-set binding rule); `13_B2` D7 (replica floors, rebuild windows); DI-114/DI-115 (base + delta, ServingRelease, both *contested*); DI-113, DI-116, DI-126; OQ-003 and OQ-004 (lens only).
**Researched:** 2026-11-29 (fetches 2026-11-29T23:54:35Z–23:59:46Z); written 2026-11-30 (`date -u` at writing: 2026-11-30T00:07:06Z)
**Author:** W2 row worker (claude-opus-5-5, fresh context; common brief v3; effort xhigh per Q-24)
**Depends on notes:** `37_G3` (dep: G3, read in full where it touches segments, sharding, updates, determinism, removal and memory); `25_E2` (dep: E2; interfaces, data model, D9, D13); `14_B3` (dep: B3; D4, D6, D7, D9, D11, D12, D14); frame `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen by Q-38); `13_B2` + `docs/design/capacity/` (numbers); `23_D3` (tier planner, verdicts, move budgets); `24_E1` (cut record, retention roots, regions); `36_G2` §6.8 and D10 (migrations); `41_H2` (DD3 binding rule, CT-H2-1/2); `01_A7` (F15, F19–F22); `04_A4` (F5, F18); registers (CT-065…075, INV-1…25, DI-*, OQ-*, RK-043). **`35_G1` (dep: G1) was absent at writing**: its interfaces are stated as assumptions A-G1-1…5 (§2) and flagged in Open questions for X2.
**Confidence overall:** medium. The publication shape is fixed by B3, and the mechanisms chosen here (immutable segments, merge tiers, bucketed placement, segment replication, object-store-backed cold reads, in-sync replica sets) agree across four source families: an IR paper, OSS engine docs, production write-ups and Exa's disclosures. Every per-release, merge and transfer number is E5 arithmetic over worksheet rows. Write amplification, inversion cost and the cosmetic-refresh share are unmeasured, and that is why several figures are given as ranges.

> **How to read this note.** The order is: verdict; requirements; §1 numbers; §2 interfaces; §3 data model; §4 findings (F1–F13); §5 the design on one page; §6 deep dives; §7 decisions (D1–D12); §8 trade-offs; §9 failure drills; §10 evolution; §11 invariants; §12 reference product; then the closing sections. Worksheet ids appear as `` `id` ``. Exa mechanisms appear only as compared alternatives (Q-5/Q-21). No paid calls were made (spend $0).

---

## Verdict

1. **No separate fresh index.** Each value-tier shard holds an LSM-shaped set of immutable segments: a few size-capped **base** segments, plus deltas at three levels (**L0** per release, Δ ≈ 60 s; **L1** every 10 min; **L2** hourly). Every **mutable per-document column** is a **versioned sparse overlay** on top: deletions, the doc→observation map, and fast-changing doc scalars. The "fresh lane" is the newest L0 segments of the same shard, as B3 D6 and HD-2 left open. This settles DI-114 (*contested*) as an in-shard design, not a second fleet. A separate fresh fleet in the style of Earlybird or Galene (F1, F8) would add a cross-fleet shadowing problem that per-shard deletion overlays already solve (D1).
2. **The build is a pure function, run once, in the home region.** A leased, fenced **release coordinator** cuts the document table every Δ (P1). It turns E2's per-view completion ranges (CT-E2-5) and D3's verdicts into a per-(tier, shard) delta set Δₙ. Stateless builders then produce content-addressed segments in G1/G3/G4 formats (P2–P3).
   - **The re-insert rule:** a document version re-enters a segment **only if one of its segment-resident view keys changed** (lexical, filter, vector).
   - Otherwise only its overlays change. That covers cosmetic refreshes, about 26,771/s, and metadata-only touches, about 44,643/s.
   - The rule keeps new segment bytes at about 6.8 TB/day. Re-inserting cosmetic refreshes would add up to 10.1 TB/day (§1.2).
   - The rule resolves a conflict between G3 §6.4 (re-insert on carry-forward) and E2 D9 (map-only update) in E2's favour (CF-G5-1).
3. **Required vs optional views per tier (closes OQ-070):**
   - lexical, filter/metadata and the doc→obs + deletion overlays are required everywhere;
   - in **T0, the vector view is required for updates** of an existing document, up to a 30-min staleness cap, and optional for inserts;
   - in T1 and T2 it is optional.

   At steady state the difference is about 0.02% of T0. Under a GPU backlog it decides whether the most-queried documents vanish from dense retrieval or stay one version stale. G5 chooses stale (D3).
4. **Sharding** is document-partitioned within each tier: `doc_key` → one of **2¹⁶ buckets** per tier → a shard, by rendezvous-style weighted election (F5). Shards are exhaustive within a tier. **Selection happens across tiers, never across shards inside a tier.** Topical shards (selective search, F10) save shard CPU, but B2's fleet is **RAM-bound with CPU to spare** (CPU binds only at ≈ 1.6× the design-point QPS, `13_B2` §4.9). They would also put enumeration and filter-heavy recall at risk (D4). Resharding and tier moves are bucket moves and document moves under per-release budgets, applied in one manifest (INV-17).
5. **Replicas are read-only caches of immutable segments.** They hold no write path and no write consensus. The only consensus is the release registry (one CAS per minute) and the per-region **serving directory**. The directory records which replicas have staged, verified and activated which releases, and it is what H2's binding rule (≥ h_min = 2 activated replicas per touched shard group, `41_H2` DD3) evaluates. A replica that lags is removed from the directory's in-sync set rather than holding back the region (F6) (D6).
6. **The hot binding window costs almost nothing, and 7-day pins are cheap.**
   - **Hot window (15 min = 15 releases, B3 D4).** Consecutive releases share segments, so holding the whole window resident costs only the per-release overlay deltas (≈ 1–2 MB per shard per release) and the compaction inputs retained for one window (≤ 10% of shard RAM by merge admission).
   - **Pins beyond 15 min** are served by a small **pin pool** that mounts a release's segment set from the segment store with a local cache (the searchable-snapshot pattern, F7).
   - **Cost:** all superseded segments for 7 days are ≈ 190–290 TB per region on object storage, ≈ $4–6k/month per region. That answers OQ-066 / RK-B3-01: the 7-day pin is affordable when it lives on object storage. It was never affordable in RAM (D7).
7. **Cross-region transport (Q-38 C2; Y2 §9.3 R2): replicate content-addressed segments.** Manifests are region-independent and name segments by `segment_id = H(build inputs)` with an expected checksum. Read regions copy bytes and never rebuild by default.
   - **Cost:** ≈ 27–41 TB/day per secondary region (2.5–3.8 Gbit/s, ≈ $16–25k/month), against ≈ 6.8 TB/day for index rows. That is +$12–21k/month, ≈ 0.15–0.25% of the $8.25M list cost.
   - **What it buys:**
     - one build gated once and served byte-identical everywhere, so hedges and pins never depend on regional build parity;
     - no builder fleet or derived-column rows in the EU;
     - seeding by object copy.
   - **Staging rule:** compaction outputs are **staged in every region before a manifest references them**, so a large base transfer never stalls freshness.
   - **Fallback:** deterministic rebuild from rows (G3 D9) stays as a verification audit and a fallback.
   - This amends `13_B2` D8 and keeps `14_B3` D6 (D8).
8. **Compaction** uses tiered merges with a size cap: no segment above **5% of its shard's RAM** and **2²⁸ ordinals** (which also closes OQ-G3-9, the u32 ordinal ceiling). Merges are triggered by the dead fraction and admitted against a RAM budget. Deletes that arrive during a merge are remapped onto the output before it is referenced (D9).
9. **One global `CollectionStats` generation per day is a manifest component** (with G1). Lexical scores are comparable across 55 shards and 3 tiers (DI-126's precondition) and reproducible under pins. The same artifact carries per-tier document frequencies, which feed a **tier-routing summary** so that lite can send a rare literal straight to T2 (RK-B2-6) (D5, D10).
10. **Two release classes:**
    - **Data releases** publish every Δ behind an automatic manifest checker: tier exclusivity, quotas ± 1%, checksums, per-document agreement, and a per-delta self-retrieval test.
    - **Structural releases** carry K1 gate evidence. These are a builder version, analyser, codebook or encoder generation, shard map, stats rotation or selection policy.

    **Rollback** is a forward release (B3 D6). Inside the hot window it takes one activation (≤ 60 s). For older targets it is bounded by reload from NVMe or object storage (≈ 2–6 min per T0 shard). Whole-release rollback is always valid. Component rollback is valid only for a component whose old generation is still dual-maintained (D11).

**Invariants upheld:** INV-2, INV-3, INV-4, INV-5, INV-8, INV-10, INV-11, INV-12, INV-13, INV-16, INV-17, INV-20, INV-25. Proposed here: INV-G5-a (residency precedes activation), INV-G5-b (logical release, physical materialisation), INV-G5-c (overlay closure), INV-G5-d (bounded residency window) (§11).

---

## Requirements framing

**Functional.**
- **Publish every value tier, view and component of a region as one release** at cadence Δ, with per-document version agreement and tier exclusivity (CT-066; INV-11, INV-17; `14_B3` D6).
- **Absorb the write rate without blocking the lane.** That is ≈ 1.24×10⁶ index upserts per release (`stage_index_upserts_per_s` × 60), plus ≈ 1.6×10⁶ cosmetic row versions and ≈ 2.7×10⁶ metadata touches (`25_E2` §0; `stage_index_touch_per_s`), plus D3's admissions, evictions and tier moves (`23_D3` N-15).
- **Keep every release in the hot window loaded and addressable** on every replica that activated a newer one, so a hedge always finds `R` (`41_H2` §2 requirement on G5; B3 D4).
- **Serve pins (C2) for 7 days** without a latency guarantee, and return `409 RELEASE_NOT_RETAINED` past that (B3 D4).
- **Roll back** by a forward release that carries current suppressions (INV-4; B3 D6).
- **Replicate to read regions** with per-region activation, and refuse foreign tokens (INV-10; HD-10; `04_A4` F18).
- **Carry the entity views consistently:** entity pages (view a) as documents, the entity-link view at `ke_cut` K_n, dedicated vertical indexes (view d) as components, and K_n recorded in every manifest (B3 D9).
- **Apply D3's tier plan** (`23_D3` CT-D3-04) within move budgets, with tier counts and bytes inside quota ± 1% (REQ-B2-04; INV-D3-c).
- **Model migrations:** carry two vector generations and switch atomically per region (`36_G2` D10).
- **Removal:** mask newly suppressed documents at build, never resurrect on rollback, compaction or replay, and complete physical purge within RM2 across live, retained and pinned segments (INV-4; B3 D11).

**Non-functional.**
- L1i p50 ≤ 5 min and p99 ≤ 30 min, of which G5 owns the `bud_l1_publish` 60 s p50 allocation (B2 §4.4). Activation lag p99 ≤ 60 s (B3 D6).
- RAM and NVMe within B2's per-tier budgets (`ram_per_doc_tN`, `ssd_per_doc_tN`) inside the 30% node headroom (`node_ram_usable` = 0.7). G5's own overheads (merges, residency, overlays) must fit in that headroom.
- Fan-out stays ≈ 47 shard RPCs per execution at the design point (`fanout_per_exec`). G5 adds no RPC hop.
- Replica floors: 3 primary and 2 secondary per tier (`min_replicas_primary`, `min_replicas_secondary`; `13_B2` D7).
- G5's added infrastructure (builders, segment store, transfer, pin pool) stays ≤ ~1% of the list cost (`13_B2` §4.12).

**Assumptions added here (E5, PROPOSED):** Δ = 60 s (B3 N4); hot window 15 min (B3 D4); merge write amplification W = 4–6; lexical inversion ≈ 1 µs per posting; object-store read throughput ≈ 3 GB/s per serving node; local NVMe ≈ 10 GB/s (as G3 D11 uses). Each assumption is a worksheet row in Register deltas, and each is to be measured (REQ-B2-16).

---

## 1. Numbers (design point unless stated; worksheet ids cited)

### 1.1 Topology per replica

| Quantity | T0 | T1 | T2 | Unit · population | Kind | Source |
|---|---|---|---|---|---|---|
| Served docs | 2×10⁹ | 8×10⁹ | 9×10¹⁰ | docs (served, not tracked) | E1 total, E5 split | `served_t0…t2` |
| Shards (= nodes) per replica | 14 | 13 | 28 | shards | E5 | `nodes_t0…t2` |
| Docs per shard | 1.43×10⁸ | 6.15×10⁸ | 3.21×10⁹ | docs | E5 | served ÷ shards |
| RAM / NVMe per shard | 1.10 TB / 0 | 0.75 / 0.63 TB | 0.75 / 6.5 TB | bytes (index structures) | E5 | `ram_tier_tN`, `ssd_tier_tN` ÷ shards |
| Replicas: primary + EU | 3 + 2 | 3 + 2 | 3 + 2 | replicas | E5 | `replicas_primary_tN`, `replicas_secondary_tN` |
| Nodes, all replicas | 70 | 65 | 140 | nodes (275 total) | E5 | `nodes_all_tN`, `index_nodes_all` |
| One full index image | 46.1 TB RAM + 189.5 TB NVMe = 235.6 TB | | | bytes per replica | E5 | `index_ram_per_replica`, `index_ssd_per_replica` |

### 1.2 Per-release volumes (Δ = 60 s)

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| Index upserts (new + materially changed) | 1.24×10⁶ per release (20,668/s) | doc versions | E5 | L0 delta size | `stage_index_upserts_per_s` |
| … per shard | T0 25.3k (101k vectors) · T1 17.4k · T2 23.6k | docs per shard per release | E5 | builder parallelism = one task per shard | `37_G3` §1.1 |
| Cosmetic refreshes (bytes changed, segment-view keys unchanged) | ≤ 1.61×10⁶ per release (26,771/s) | row versions | E5 | overlay, not re-insert (D2) | `25_E2` §0 |
| Metadata-only touches | 2.68×10⁶ per release (44,643/s) | doc scalars | E5 | scalar overlay | `stage_index_touch_per_s` |
| D3 churn | ≈ 3.5×10⁵ admits + evictions; ≈ 7×10⁴ tier moves | docs per release | E5 | move budget per release | `23_D3` N-14, N-15 |
| New segment bytes per release (re-insert rule) | T0 2.74 GB + T1 0.51 GB + T2 1.48 GB = **4.7 GB** → **6.8 TB/day** | bytes, one copy | E5 | transfer and merge volume | upserts × (`ram_per_doc_tN` + `ssd_per_doc_tN`) |
| … if cosmetic refreshes were re-inserted | +10.1 TB/day (T0 +6.95, T1 +1.15, T2 +2.0) | bytes/day | E5 | why the re-insert rule matters | refresh shares from `refresh_days_tN`, 45% cosmetic |
| Overlay deltas per shard per release | deletions ≈ 30k ordinals (≈ 120 KB) + doc→obs ≈ 29k × 24 B (≈ 0.7 MB) + scalars ≈ 49k × 8 B (≈ 0.4 MB) | bytes | E5 | a 15-release window costs ≈ 20 MB per shard | above ÷ 55 shards |
| Bytes per upsert, T0-weighted | 3.8 KB (vs the served-share average of 2,356 B) | bytes per changed doc | E5 | B2's `repl_bytes_per_day` underweights T0 churn by 1.6× (CF-G5-3) | 6.8 TB ÷ `docs_embedded_per_day` |

### 1.3 Publication and activation (p50 critical path inside `bud_l1_publish` = 60 s)

| Step | p50 allocation | Basis |
|---|---|---|
| Wait for the next cut (Δ/2) | 30 s | B3 N4 |
| P1 cut + Δₙ partitioning | ≤ 3 s | reads CT-E2-5 ranges from 64 table shards (`24_E1` D6) |
| P2–P3 build (55 parallel tasks) | ≤ 12 s | T0 task: ≈ 25k docs, ≈ 1.1×10⁷ postings + positions, 101k vector assignments × 0.25 ms (`37_G3` §1.4) over 16 vCPU |
| P4 manifest + P5 CAS | ≤ 2 s | parent + diff, ≈ 42 KB per release |
| P6 stage → verify → self-test → flip | ≤ 10 s | ≈ 195 MB per T0 shard delta at ≈ 3 GB/s (E5), plus checksum and probes |
| **Total** | **≈ 57 s** | activation p99 ≤ 60 s is B3's separate bound |

### 1.4 Storage, transfer and cost (G5's additions)

| Quantity | Value | Kind | Source / formula |
|---|---|---|---|
| Segment bytes written | 6.8 TB/day × W (4–6) = **27–41 TB/day** per copy | E5 (W assumed) | §1.2 |
| Cross-region segment transfer per secondary | 27–41 TB/day = 2.5–3.8 Gbit/s ≈ **$16–25k/month** | E5 on E4 | × `inter_region_usd_gb` ($0.02/GB) |
| B2's row transport, for comparison | 11.5 TB/day (incl. content and claims) ≈ $7.0k/month | E5 | `repl_bytes_per_day`, `cost_replication` |
| Segment store per region: live image + 7 days superseded | 235.6 TB + 190–290 TB ≈ 0.43–0.53 PB ≈ **$9–11k/month** | E5 | × `s3_standard_usd_gb_mo` |
| Builder fleet (home) | ≈ 880 vCPU provisioned for latency (55 tasks × 16), ≈ 15% mean utilisation, ≈ $29k/month | E5 | price per vCPU-h from `37_G3` §1.4 ($374 ÷ 8.4k vCPU-h) |
| Full index rebuild from columns (structural) | lexical inversion 4.5×10¹³ postings ≈ 1.25×10⁴ vCPU-h (≈ $560) + vector re-assignment 8.4k vCPU-h (≈ $374) | E5 | `postings_total`; `37_G3` §1.4 |
| Seeding a read region | 598.7 TB ≈ 13.3 h at 100 Gbit/s | E5 | `region_seed_bytes`, `region_seed_hours_100g` |
| Replica cold start | T0 shard 1.1 TB: ≈ 2 min from local NVMe, ≈ 6 min from object storage; T2 shard 6.5 TB NVMe image ≈ 36 min from object storage | E5 | throughput assumptions above |
| Manifests | ≈ 1.27 MB full checkpoint per hour + 1,440 × 42 KB diffs ≈ 90 MB/day/region | E5 | 55 shards × ~6 views × ~60 segments × 64 B |

**What the numbers say.**
- The write path into the index is small: ≈ 10 vCPU of vector assignment and ≈ 17 vCPU of inversion in steady state, plus merges. Builders are sized for **latency**, not throughput.
- G5's other costs are mostly bytes: merges, cross-region copies and retention. With the builders included, they total ≈ $65–80k/month (builders ≈ $29k, segment stores in two regions ≈ $18–22k, EU transfer ≈ $16–25k), ≈ 0.8–1% of the list cost. They buy one-build-everywhere, cheap pins and fast rollback.
- The decisive constraint is RAM headroom per node. Merges, the hot window and structural changes must all fit inside the 30% that `node_ram_usable` leaves, and that budget is what shapes D3, D7, D9 and D11.

---

## 2. Interfaces (contracts produced and consumed)

**Produced (provisional ids; the coordinator assigns final ids):**

| id | Contract | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-066 (refined)** | Web release manifest + registry | G5 → replicas, H2, K1, K2, Monitors, E1 (retention roots) | B3's fields, plus: `kind: data \| structural`, `gate_evidence[]` (structural), `shard_map@gen` per tier, `stats@gen`, `selection{policy_version, plan_id, verdict_gen range}` (`23_D3` §4), per (tier, view, shard) `segments[SegmentRef]` + `overlay{deletions, doc_obs, scalars}@release`, `required_views{insert, update}` per tier, `codebook_id` + `index_profile_id` per vector view (`37_G3`), builder digests. Region-independent and content-addressed. Encoded as parent + diff, with a full checkpoint every 60 releases |
| **CT-G5-01** | `SegmentRef` / segment artifact envelope | G5 builders → segment store, replicas, E5 purge, K1 | `{segment_id = H(kind, tier, shard, view set, input cut range, doc-set digest, build_def digest, codebook/profile ids, stats gen, parent segments for merges), kind ∈ L0 \| L1 \| L2 \| base, ordinal range, doc count, bytes by residence (RAM \| NVMe), checksum}`. Extends CT-G3-02 to every view (lexical, filter, doc→obs, features, entity links) |
| **CT-G5-02** | `ShardMap@gen` | G5 → builders, replicas, H2, D3 | per tier: 2¹⁶ buckets → shard, by weighted rendezvous over shard ids; a generation change moves only reassigned buckets |
| **CT-G5-03** | Serving directory (per region) | G5 directory service ← CT-075 reports → H2 (binding, routing, hedging), K2 | per (tier or component, shard): replicas `{endpoint, failure domain, state ∈ loading \| in_sync \| lagging \| draining, resident releases [lo, hi], staged segments}`; derived `R_bind` per shard group (≥ h_min in-sync replicas activated); a monotone version |
| **CT-G5-04** | Compaction plan | G5 planner → builders (home), replicas (staging), K2 | deterministic in (release id, segment set, policy version): `{plan_id, inputs[], output segment_id, ordinal remap ref, delete catch-up up to release m}`. The output is referenced only after it is staged in every serving region (D8, D9) |
| **CT-G5-05** | `CollectionStats@gen` (with G1) | G5 build → shards (score overlay), H1/H2 (tier routing), K1 | `{gen, cut, N per tier, avg field lengths, df_global(term), df_tier(term)}`; a daily generation; a manifest component |
| **CT-G5-06** | Tier-routing summary | G5 → H1, H2 | per release or stats gen: per-term `df_tier` for query terms (KV lookup) plus a **T2-only presence filter** (PROPOSED; G1 sizes the vocabulary) |
| **CT-G5-07** | Pin replay service | G5 pin pool → H2 (RM-P beyond the hot window) | serves CT-H2-2 for a pinned `R` from the segment store with a local cache; no latency-tier guarantee; `RELEASE_NOT_RETAINED` past retention |
| **CT-075 (refined)** | Replica activation report | replicas → directory, registry, K2 | adds `staged[segment_id]`, `self_test{probes, passed}`, `resident_window [lo, hi]` |
| **CT-H2-2 (implemented)** | Shard query RPC | G5 shard service ← H2 | statuses `OK \| RELEASE_NOT_LOADED \| OVERLOADED_RETRY_ELSEWHERE \| OVERLOADED_DONT_RETRY \| DEADLINE_EXCEEDED \| BAD_QUERY`; coverage; dequeue drops (`41_H2` §2) |

**Consumed:**
- CT-E1-2 (table cut record), CT-E1-4 (retention roots: every retained manifest and pin registers its segments), CT-E1-5 (purge execution).
- CT-E2-4 / CT-E2-5 (bindings and per-view completion ranges; the source of Δₙ), CT-E2-1 (definition digests that enter `build_def`).
- CT-D3-01 (verdicts: `tier_target`, `tier_prev`, eviction), CT-D3-04 (`TierPlan`: quotas, move budgets).
- CT-071 (deny set at `E_build`), CT-069 (FC-2 entity pages arrive as documents), CT-070 (view-shape declarations for components).
- CT-G3-01/02/05 (codebook, vector segment format, recall report), CT-G2 `QueryEncoderConfig` (paired per vector view).
- CT-064 (worksheet), CT-065 (read-set token, validated on every shard call), CT-H2-1 (ExecContext).

**Assumed from G1 (absent note; flagged for X2):**
- **A-G1-1.** The lexical view is per-segment: a term dictionary plus postings with block-max metadata, sharing the segment's ordinal space with G3 and G4 (as `37_G3` §3 states for its side).
- **A-G1-2.** T0 indexes positions; T2 postings live on NVMe with block-max data in RAM (`13_B2` D4).
- **A-G1-3.** Top-k evaluation is safe (exact) dynamic pruning, so results do not depend on segment layout. Non-exact early termination would need D8's exact-materialisation mode.
- **A-G1-4.** BM25 scores use the release's `CollectionStats` rather than per-segment statistics (D10).
- **A-G1-5.** The `lexical` derived column (analysed terms, E2 §3) is the builder's input, so builds never re-tokenise.

---

## 3. Data model

```
ReleaseManifest n  (CT-066; immutable; id = H(full logical content))
  parent n-1, created_at, op_id, publisher_epoch, kind: data | structural, gate_evidence[]
  input_cut V_n (CT-E1-2), deny_epoch_at_build E_b, ke_cut K_n, stats@gen, selection{policy_version, plan_id, verdicts}
  tiers[t]: shard_map@gen, required_views{insert[], update[], update_cap_s}
            views[v][shard s]: segments[SegmentRef], overlay_refs{deletions@n, doc_obs@n, scalars@n}
            vector views: codebook_id, index_profile_id, space_id (+ second generation during a migration)
  components[c]: component version + own input cut (view d)
  models: query encoder per vector view, reranker, highlights
  readiness[(tier, view, shard)] = {V_n, segment ids, doc count, checksum}            -- P3
  diff: {added segments, removed segments, overlay deltas} vs parent; checkpoint every 60 releases

Segment (CT-G5-01; immutable; ordinals u32, assigned in doc_key order, ≤ 2^28 per segment)
  views: lexical (A-G1-1) · filter/metadata (G4) · vector@space (CT-G3-02) · doc→obs base map · features · entity links@K
  pk: doc_key → ordinal  (sorted; builder-side and replica-side lookup)

VersionedOverlay (per shard, per mutable column)                                        -- INV-G5-c
  base: bitmap / column folded at the segment's last compaction
  deltas: [(release r, sparse {ordinal → value})]  (roaring for deletions; F12)
  read at release n = base ⊕ all deltas with r ≤ n; folded into a new base at compaction
  columns: deletions (supersede, evict, move-out, suppress), doc_obs (cosmetic refresh → new obs_id, t_fetch),
           scalars (tier flags, verdict gen, quality bucket, t_verified)

ShardMap@gen (CT-G5-02):  tier → {bucket b ∈ [0, 2^16) → shard}, weights per shard, generation
ServingDirectory (CT-G5-03): region → (tier|component, shard) → replicas[...] ; R_bind(shard group); version
RegistryLog:  append-only (release n, manifest id, op_id, epoch, t_rel_pub); head CAS n-1 → n (INV-12)
PinRoot:  (release n, expires_at) registered as a retention root (CT-E1-4); 7 days; region-scoped (INV-10)
```

**Identity rules.**
- `doc_key` is the only cross-segment identity. Ordinals are per segment and never leave the shard (`37_G3` §3).
- Shard = f(tier, `doc_key`, `shard_map@gen`), so a builder never needs a global location index. It finds the previous version from (`tier_prev` in the verdict, the same hash) plus the shard's own `pk` lookup.
- A `segment_id` is a pure function of its inputs (INV-2). Two regions, two replicas or two re-runs that build it produce the same id and the same checksum (`37_G3` D9).
- Physical bytes may be replaced by a **purge substitute** (§6.8), recorded as `segment_id → (substitute object, purge receipt)`. Manifests stay immutable.

---

## 4. Findings (research)

### F1 — Earlybird: replicated, broker-coordinated, document-partitioned serving; per-server segments with one writable segment; ~10 s to searchable; tiers by quality are a separate axis

**Claim:** Twitter's real-time engine hash-partitions tweets across servers. A front-end "Blender" fans each query out and merges the results. Each server manages multiple segments (12 at the time), of which "at most one index segment" is being modified while the rest are read-only and converted in the background into an optimised layout about 55% smaller. Tweets are typically searchable within 10 s. The paper describes quality tiers ("high quality" documents in an upper tier), noting that querying tiers "sequentially or in parallel" has different efficiency/effectiveness trade-offs, and that Twitter did not use them.
**Status:** VERIFIED
**Evidence class:** E4 (peer-reviewed paper, ICDE 2012)
**Evidence:** Busch, Gade, Larson, Lok, Luckenbill, Lin, "Earlybird: Real-Time Search at Twitter", `https://cs.uwaterloo.ca/~jimmylin/publications/Busch_etal_ICDE2012.pdf` (text extracted locally from the fetched PDF):
- "replicated, broker-coordinated, document-partitioned distributed search architecture";
- "Replication has little impact on latency, but increases throughput in a linearly scalable fashion";
- "each instance of Earlybird manages multiple index segments (currently 12)"; "at most one index segment actively being modified, whereas the remaining segments are read-only";
- "Index optimization occurs in the background; a new copy of the index is created without touching the original version";
- "we typically observe a 10 second indexing latency";
- "Strategies for querying the tiers (either sequentially or in parallel) manifest different tradeoffs in efficiency and effectiveness. Twitter currently does not adopt this strategy."

The `umiacs.umd.edu` mirror returned **HTTP 404**.
**Retrieved:** 2026-11-29T23:56:22Z
**Implication for the spec:** The per-shard segment discipline (write once, convert in the background, swap without touching the original) is the standard way to absorb continuous writes while serving. Our shards use the same shape, with releases in place of in-place visibility (D1). Value tiers and document partitioning are orthogonal axes and must not be confused (§12 traps).
**Outline delta:** CONFIRMS `14_B3` D6 (immutable artifacts, then a pointer move); EXTENDS HD-12 with the sequential-vs-parallel tier-querying trade-off (D5).

### F2 — Lucene's tiered merge policy: merge segments of similar size, cap the merged size, reclaim deletes by merging

**Claim:** TieredMergePolicy "Merges segments of approximately equal size, subject to an allowed number of segments per tier". It can merge non-adjacent segments and favours merges "with lower skew, smaller size and those reclaiming more deletes". Defaults are `segmentsPerTier` 10, `maxMergedSegmentMB` 5 GB, `floorSegmentMB` 2 MB and `deletesPctAllowed` 20 (valid range 5–50). Lowering the deletes allowance raises write amplification.
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** `https://lucene.apache.org/core/9_12_0/core/org/apache/lucene/index/TieredMergePolicy.html`
**Retrieved:** 2026-11-29T23:57:23Z
**Implication for the spec:** Merge cadence is a trade between dead bytes held in RAM and write amplification. A size cap bounds both the transient merge footprint and the largest unit that must be shipped or reloaded. Our cap is in RAM fraction and ordinals, not 5 GB, because our segments are RAM-resident and few (D9).
**Outline delta:** EXTENDS `37_G3` D6 (levels) with a size cap and a delete-weighted trigger.

### F3 — Near-real-time visibility is a per-index refresh every second, only on indices searched in the last 30 s

**Claim:** Elasticsearch makes documents "fully searchable in near real-time--within 1 second". A refresh writes and opens a new segment, by default "every second, but only on indices that have received one search request or more in the last 30 seconds". Commits (flush to disk) are the expensive, rarer step.
**Status:** VERIFIED (re-read of S-239)
**Evidence class:** E4 (docs)
**Evidence:** `https://www.elastic.co/docs/manage-data/data-store/near-real-time-search`
**Retrieved:** 2026-11-29T23:59:46Z
**Implication for the spec:** Refresh-based visibility is per index, with no cut across indexes. That is why B3 rejected it (no repeatable read set). Our Δ = 60 s release is a deliberate 60× slower, cross-view-consistent "refresh". Δ is the dial that trades L1i against segment count (§6.1).
**Outline delta:** CONFIRMS `14_B3` D6's option (b) rejection.

### F4 — Segment replication copies finished segments instead of re-indexing on every copy: replica CPU falls sharply, network and replica lag rise

**Claim:** OpenSearch segment replication "involves copying segment files across shards instead of indexing documents on each shard copy". It "enhances indexing throughput and reduces resource utilization". The cited benchmark cut median p50 replica CPU from 69.857% to 8.833% (10 primaries, 9 replicas). Throughput gains were ≈ 18.5% at 40 GB and ≈ 60% at 240 GB per primary shard. The costs are network congestion on primaries under node-to-node copying, which remote-backed storage offloads by having replicas copy from the remote store, and replication lag that grows with the replica count.
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** `https://docs.opensearch.org/latest/tuning-your-cluster/availability-and-recovery/segment-replication/index/` (body read at offset 100,000)
**Retrieved:** 2026-11-29T23:56:22Z
**Implication for the spec:** B2 D8 (ship rows, rebuild per region) is "document replication" across regions, and B3 D6 (ship segments) is "segment replication". The engine literature prices the trade the same way we do: build once and pay bytes, or build N times and pay CPU plus parity risk. Copying from an object store, not from the builder, is the variant that keeps the producer unloaded (D8).
**Outline delta:** RESOLVES Y2 §9.3 R2 in favour of `14_B3` D6 (segments), amending `13_B2` D8.

### F5 — Vespa: hash location → buckets → nodes by a per-bucket weighted random election; minimal movement on node change; buckets split and join

**Claim:** Vespa maps document ids to a 58-bit location (MD5 by default). A bucket is "all the documents that shares a given amount of the least significant bits". Buckets split and join by one bit. The ideal-state algorithm seeds a pseudo-random generator with the bucket id, draws one number per node, and orders nodes by the draws (weighted by capacity). Removing a node moves only its buckets, and adding a node takes ≈ 1/n of each existing node's buckets. Modulo placement is rejected because it reshuffles nearly everything. Vespa Cloud fixes the distribution bit count at 16, so autoscaling does not redistribute everything.
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** `https://docs.vespa.ai/en/content/buckets.html`; `https://docs.vespa.ai/en/content/idealstate.html`
**Retrieved:** 2026-11-29T23:56:22Z
**Implication for the spec:** A fixed 2¹⁶-bucket space per tier, with rendezvous-style placement onto shards, makes resharding a bounded bucket move (D4).
**Outline delta:** EXTENDS DI-035 ("indexes by retrieval workload") with a concrete placement function.

### F6 — In-sync copy tracking: a master-maintained set of up-to-date copies, recorded in consensus-replicated cluster state

**Claim:** Elasticsearch's master "is responsible for tracking the subset of copies that contain the most recent data". The in-sync allocation ids are "stored in the cluster state". A divergent copy is removed on the primary's request, and only in-sync copies can be promoted.
**Status:** VERIFIED
**Evidence class:** E4 (vendor engineering post, 2017-02-08)
**Evidence:** `https://www.elastic.co/blog/tracking-in-sync-shard-copies`
**Retrieved:** 2026-11-29T23:59:46Z
**Implication for the spec:** The serving directory's in-sync set is the same idea for read-only replicas. A replica that has not activated the newest releases is marked `lagging` and excluded from binding computations, so one slow node cannot hold a region's freshness hostage (D6).
**Outline delta:** EXTENDS `41_H2` DD3 (the binding rule) with the directory that feeds it.

### F7 — Object storage as the source of truth with a local cache: partially mounted indices and object-store-first engines

**Claim:** Elasticsearch searchable snapshots back the cold and frozen tiers. A partially mounted index uses "a local cache containing only recently searched parts", "fetches the missing data from the snapshot repository", and has no replicas by default because "the underlying snapshot provides resilience". turbopuffer's documentation states the latency hierarchy: DRAM ≈ 100 ns at 300 GB/s, NVMe ≈ 100 µs at 10 GB/s, and S3 ≈ 100 ms per round trip (GET p50 63 ms, p99 78 ms). Cold queries ran ≈ 874 ms p50 against ≈ 14 ms warm (1M documents).
**Status:** VERIFIED
**Evidence class:** E4 (docs; two independent vendors)
**Evidence:** `https://www.elastic.co/docs/deploy-manage/tools/snapshot-and-restore/searchable-snapshots` (the legacy `/guide/en/…/searchable-snapshots.html` URL failed with "socket hang up"); `https://turbopuffer.com/docs/architecture`
**Retrieved:** 2026-11-29T23:57:23Z (Elastic); 2026-11-29T23:58:43Z (turbopuffer)
**Implication for the spec:** Pins older than the hot window can be served from the segment store through a cache, at sub-second-to-seconds latency with no latency-tier promise. That matches B3's "pin" retention class (D7).
**Outline delta:** RESOLVES OQ-066 / RK-B3-01's cost concern (the pin lives on object storage, not in RAM).

### F8 — LinkedIn Galene: an immutable base rebuilt offline weekly, a live-update buffer, snapshot indexes shipped to searchers, replica groups, federator → broker → searcher

**Claim:** Galene moved "index building to offline map-reduce jobs". The base index is rebuilt periodically, "say every week", and never modified. Live updates go to an in-memory buffer, which is flushed every few hours to a snapshot index built on separate "indexers" and shipped to searchers. Distribution uses BitTorrent-based "replica groups". Queries pass from a federator to per-vertical brokers to per-shard searchers.
**Status:** VERIFIED
**Evidence class:** E4 (first-party production write-up, 2014-06-05)
**Evidence:** `https://engineering.linkedin.com/search/did-you-mean-galene`
**Retrieved:** 2026-11-29T23:59:21Z
**Implication for the spec:**
- Building on separate machines and shipping immutable artifacts to searchers is proven at scale. That is our builder → segment store → replicas path.
- Galene's three-layer structure (base, buffer, snapshot) is the multi-fleet alternative we decline (D1).
- Its weekly full rebuild is the "structural release" path, not the freshness path.
**Outline delta:** CONFIRMS the build/serve separation; CONTRASTS with D1.

### F9 — Google's move from layered, periodically rebuilt indexes to continuous small-portion updates (2010)

**Claim:** The old index "had several layers, some of which were refreshed at a faster rate than others", and the main layer was refreshed "every couple of weeks". Caffeine analyses "the web in small portions" and updates "on a continuous basis, globally", claiming "50 percent fresher results".
**Status:** VERIFIED
**Evidence class:** E4 (first-party production post, 2010-06-08)
**Evidence:** `https://developers.google.com/search/blog/2010/06/our-new-search-index-caffeine` (the `googleblog.blogspot.com` copy returned only navigation)
**Retrieved:** 2026-11-29T23:56:53Z
**Implication for the spec:** Layered indexes refreshed at different rates are the historical form of "value tiers with different refresh". Continuous incremental publication replaced bulk rebuilds as the freshness mechanism. Our tiers differ in *serving* cost and refresh cadence (`13_B2` D2), but they share one incremental publication path.
**Outline delta:** CONFIRMS HD-2's continuous lane; lens only for tiers.

### F10 — Selective search: topical shards plus resource selection match exhaustive search at P@10 at an order of magnitude lower cost

**Claim:** Kulkarni and Callan studied random, source-based and topic-based allocation (k-means). They report that "selective search using topic-based shards reduces search costs by at least an order of magnitude without reducing search accuracy". On ClueWeb09 CategoryB (100 shards), searching only the top-ranked shard, under 2% of documents, matched exhaustive search at P@10. Accuracy was measured as P@10.
**Status:** VERIFIED
**Evidence class:** E4 (peer-reviewed workshop paper, LSDS-IR 2010)
**Evidence:** `https://www.cs.cmu.edu/~anaghak/lsdsir2010.pdf` (text extracted locally). The 2016 journal follow-up at `link.springer.com` is **INACCESSIBLE** (HTTP 303 redirect to an authorization endpoint).
**Retrieved:** 2026-11-29T23:58:43Z
**Implication for the spec:** Topical sharding is the strongest alternative to exhaustive document partitioning, and it is rejected on our numbers (D4):
- the measured benefit is early precision, while our enumeration and filter-heavy classes need recall;
- our fleet is RAM-bound, so CPU savings buy little.

It stays the 10× evolution option for latency-bound tiers (§10).
**Outline delta:** EXTENDS `37_G3` D4 (no cluster sharding) to the lexical side.

### F11 — Tiering is a standard large-scale IR technique, and which documents enter the high-priority tier drives its efficiency

**Claim:** "Tiering is an essential technique for building large-scale information retrieval systems". The selection of documents for high-priority tiers "critically impacts the efficiency of tiering", and the authors cast it as stochastic optimisation over future queries.
**Status:** PARTIALLY VERIFIED (abstract only; the PDF's text could not be extracted locally)
**Evidence class:** E4 (paper, arXiv 2005.07893, 2020-05-16)
**Evidence:** `https://arxiv.org/abs/2005.07893`
**Retrieved:** 2026-11-29T23:58:43Z
**Implication for the spec:** Tier *membership* is D3's optimisation, done offline and daily. G5 must apply it faithfully (quotas, budgets) and expose exposure statistics so D3 can correct its bias (`23_D3` §7.9).
**Outline delta:** CONFIRMS HD-12 and `23_D3` D11's framing.

### F12 — Roaring bitmaps compress sparse and dense sets well, and intersect fast

**Claim:** Roaring "uses packed arrays for compression instead of RLE". It often compresses about twice as well as WAH or Concise and is "up to 900 times faster for intersections".
**Status:** VERIFIED (abstract)
**Evidence class:** E4 (paper, Software: Practice and Experience 2016; arXiv 1402.6407)
**Evidence:** `https://arxiv.org/abs/1402.6407`
**Retrieved:** 2026-11-29T23:59:21Z
**Implication for the spec:** Per-release deletion deltas (≈ 30k ordinals per shard) are sparse sets, and folded bases are dense bitmaps. One container format serves both, and the filter path intersects them cheaply (D7).
**Outline delta:** none (mechanism choice).

### F13 — Exa's disclosed shape for this row (lens only)

**Claim:**
- **Two value tiers.** Exa names two "mutually exclusive indices that have a different value" with "a different serving stack", plus a content cache read from S3 and a crawl history (CL-007).
- **Fast publication into every index.** Its streaming engine reaches "few-minute latency ingestion into all our different indices" while backfills run (CL-006), and crawl→retrievable is ≈ 3 min at p50 (CL-012).
- **Real-time EU replication.** It "replicated our main web index into the EU. Petabytes of data, maintained in real time" (CL-013, CL-041).
- **Startup loading.** Its BM25 post lists "faster cold starts" (`04_A4` F5).
- **Not disclosed:** no delta or fresh index tier, no release protocol, no tier criterion, and no regional transport mechanism (`01_A7` F19; OQ-003, OQ-004).
**Status:** VERIFIED for the quotes (through `01_A7` F15, F20, F22 and `04_A4` F5, F18, both spot-checked); internals UNKNOWN
**Evidence class:** E1
**Evidence:** `01_A7` F15, F19, F20, F22; `04_A4` F5, F18 (S-003, S-024)
**Retrieved:** 2026-11-29T19:32:18Z–20:15:21Z (by those rows; not re-fetched here)
**Implication for the spec:** The shape is consistent with Exa's (value-tiered hot indexes, a warm content store, cold history, a full EU replica). The internals here are ours (Q-21). "Faster cold starts" is a hint that startup load time matters operationally, so we budget cold start explicitly (§1.4).
**Outline delta:** CONFIRMS HD-10 and HD-12; leaves OQ-003 and OQ-004 open (lens only).

**Triangulation.**

| Conclusion | Families |
|---|---|
| D1 (in-shard segments, no fresh fleet) | paper (F1), OSS docs (F2, F3), production write-ups (F8, F9), Exa (F13: no delta tier disclosed) |
| D4 (hashed buckets, exhaustive within a tier) | OSS docs (F5), paper (F10) |
| D6 (in-sync directory) | OSS docs and vendor blog (F6), paper (F1: replication for throughput) |
| D7 (pins on object storage) | two vendors' docs (F7) |
| D8 (segment replication) | OSS docs (F4), production write-up (F8: snapshots shipped to searchers), Exa (F13: real-time EU replica) |

---

## 5. Design: build, shard, tier and publish on one page

```
 HOME REGION
 docs table (E1/E2) ─ CT-E2-5 per-view completion ranges (V_{n-1}, V_n] ─┐
 D3 verdicts at V_n (tier_target, tier_prev, evict) · TierPlan budgets ──┤
 deny set at E_b (CT-071) · KE progress rows → ke_cut K_n ───────────────┤
                                                                         ▼
          ┌─ RELEASE COORDINATOR (leased; fenced epoch) ───────────────────────────────┐
          │ P1 cut V_n → Δₙ: route each doc version by ShardMap(tier, doc_key)          │
          │    re-insert iff a segment-view key changed; else overlay-only               │
          │    moves/evictions → delete in old (tier, shard), add in new                │
          └───────┬────────────────────────────────────────────────────────────────────┘
                  ▼  55 parallel, stateless, pure build tasks (one per tier-shard) + components
     [T0·s0] … [T0·s13] [T1·s0] … [T1·s12] [T2·s0] … [T2·s27]
       L0 segments (lexical · filter · vector@space · doc→obs · features · links@K_n)
       + overlay deltas (deletions incl. E_b masks · doc_obs · scalars) + readiness (P3)
                  ▼ put-if-absent by segment_id
          SEGMENT STORE (object storage; live image + 7-day superseded; per-region copy, D8)
                  ▼ P4 manifest (parent + diff; checker) ─▶ P5 CAS registry (op_id, epoch; forward only)
                  │
   compaction planner (deterministic) ─▶ outputs built at home ─▶ staged in EVERY region ─▶ referenced later
                  │
 EACH REGION      ▼  P6: replicas stage → verify checksum → self-test → flip → CT-075 report
   replica groups (one per failure domain): T0 14 + T1 13 + T2 28 shards each; 3 groups primary, 2 EU
                  ▼
   SERVING DIRECTORY (in-sync set, R_bind per shard group) ─▶ H2 binds R (≥ h_min = 2) · scatter ≈ 47 RPCs
   PIN POOL (cold path; mounts any retained R from the segment store) ◀─ H2 for pins > 15 min
   P7 GC: segments unreachable from {hot window, pins (7 d), rollback set} — purge overrides
```

**The three storage temperatures, with three different "tier" words kept apart:**

| Temperature | What | Where | Read path | Size (design point) | Owner |
|---|---|---|---|---|---|
| **Hot** | serving index per value tier: codes, T0/T1 postings, metadata, T0 rescoring (RAM); T2 postings and T1/T2 rescoring (NVMe) | serving nodes | every execution, ≈ 47 RPCs | 46.1 TB RAM + 189.5 TB NVMe per replica | G5 (+ G1, G3, G4 formats) |
| **Warm** | content store (served set + heads); segment store (live + 7 d superseded) | object storage + NVMe cache | rerank and hydration (≈ 50 finalists); cold starts, pins, rollback | 350 TB per region (`content_store_region`); 0.43–0.53 PB per region | E1 (content), G5 (segments) |
| **Cold** | crawl history, version index | object storage, archive class after 30 d | Snapshot (C2, home region only), replay | 48.9 PB (`history_bytes`) | E1 |

*Value tiers* (T0/T1/T2) partition the served set by value. *Storage temperatures* place bytes. *Latency tiers* (lite…deep) are compute profiles over the same served set (CL-014). They are three different axes.

---

## 6. Deep dives (mechanism → invariant → decision)

### 6.1 The segment lifecycle and the re-insert rule

**Mechanism.**
- **Per release, per shard, one L0 segment per segment-resident view group.** It holds every document version in Δₙ that must be (re-)inserted: new admissions, material changes, tier move-ins and bucket move-ins. Ordinals are assigned in `doc_key` order.
- **The previous version** of each re-inserted document is found by `pk` lookup in the same shard (or in `tier_prev`'s shard for a move). It is masked in the same release's deletion overlay, so INV-11's "drop the old version" rule holds per view.
- **Re-insert rule.** For a new row version (d, o′) whose indexed version is (d, o):
  - if every segment-resident view's artifact key for o′ equals the indexed one, then by E2 D13's agreement-by-artifact-equality the indexed entries already represent o′. Only the **doc→obs overlay** moves to o′ (hydration shows o′; `14_B3` D7);
  - any key change, even a single lexical term, re-inserts the document with every view rebuilt or copied (codes are copied, never re-embedded, `36_G2` D9).
- **Metadata-only touches** never create row versions (`25_E2` D9). They update the **scalar overlay** only: tier flags, verdict gen, quality bucket, `t_verified`.
- **Levels:**
  - L0 every Δ;
  - L1 merges the last 10 L0s (10 min);
  - L2 merges six L1s (hourly);
  - base segments merge tiered (≈ 10 per tier, F2) under the D9 caps.
- **Why Δ = 60 s.**
  - At Δ = 15 s, L1i p50 drops by ≈ 22 s (Δ/2 from 30 s to 7.5 s), but a shard carries 40 L0 segments per 10 min instead of 10, and manifests quadruple.
  - At Δ = 300 s, L1i p50 rises by ≈ 2 min and breaks the ≈ 3–5 min target band (`14_B3` N4; CL-012).
  - Δ stays a dial (REQ-G5-04).

**Invariant.** INV-11 (per-document agreement by artifact equality), INV-13 (a lower version arriving late is stored, never visible: the coordinator applies versions in generation order per `doc_key`), INV-G5-c (an overlay entry refers to an ordinal live in the same segment set).
**Decision.** D1, D2.

### 6.2 Publication, activation and binding

**Mechanism.**
- **P1–P5 run in the home region under one leased coordinator.** The registry is an append-only log with a head CAS from n−1 to n, carrying `op_id` and the lease epoch. It is the only linearizable write G5 needs: one per minute, on any consensus-backed store (K2 primer). A lost CAS response is resolved by `op_id` lookup and never by re-publishing (DI-116; FS-04).
- **The manifest checker** runs before P5. It refuses the release on any failure:
  - tier membership count = 1 per `doc_key` (INV-17);
  - per-tier docs and bytes within quota ± 1%;
  - every referenced segment has a readiness record and a checksum;
  - codebook closure per vector view (`37_G3` REQ-G3-02);
  - required views present for every new version;
  - move and eviction counts within the TierPlan budget.
- **P6 per replica:** stage (fetch the new L0 objects, ≈ 195 MB on a T0 shard), verify checksums, then **self-test**. The self-test retrieves k sampled documents of the delta by their own rare terms and by their own vector (top-1 = self expected), and probes that k masked documents are absent. Then the replica flips and reports CT-075.
- **The directory** marks a replica `in_sync` when it has activated the newest release within T_lag (PROPOSED 3Δ). `R_bind` for a shard group is the newest release activated on ≥ h_min in-sync replicas.
- **H2 binds** the newest R such that every shard group the plan may touch has `R_bind ≥ R` (`41_H2` DD3). A lagging replica receives no traffic and no longer holds `R_bind` back.

**Invariant.** INV-3 (nothing is readable before its manifest commits and the replica activates); INV-12 (fenced, forward-only head); INV-G5-a (a replica activates n only when every segment n references is resident and verified); INV-11 (H2's binding over the directory).
**Decision.** D2, D6.

### 6.3 The hot window, overlays and pins

**Mechanism.**
- **Fifteen releases share their segments**, since an L0 is referenced by every later release until it is compacted away. A replica therefore keeps resident:
  - (a) the segment union over the window;
  - (b) one overlay delta per release.

  A request at release r reads `base ⊕ deltas ≤ r` (F12). Only candidates are probed against the delta maps (≈ 2,000 per shard query), so the cost per query is a few microseconds.
- **Compaction inputs** stay resident until no release in the window references them, at least 15 min after the output's first release. Merge admission caps that transient (D9).
- **Pins.**
  - **Hot class (≤ 15 min):** served on the serving replicas at tier latency.
  - **Pin class (≤ 7 days):** the token's R is served by the **pin pool**, which reads the manifest, mounts its segment set lazily from the segment store with a local NVMe cache (F7), and applies the *current* deny set (INV-4). The ranking inputs are identical to the original, so the response is the original ranking modulo removals, with deterministic back-fill (`14_B3` D4). Latency is seconds (cold) and has no tier promise.
  - **Retention roots** (CT-E1-4): every manifest inside 7 days. GC sweeps segments unreachable from {hot window, pins, rollback set}.
  - **Regions:** pins are region-scoped (INV-10), so each region retains its own superseded segments.

**Invariant.** INV-G5-d (bounded residency: every release in the hot window is servable on every in-sync replica); INV-4 (pins read the current deny set and are never pinnable for removal); INV-8 (an expired pin is an explicit `409`).
**Decision.** D7.

### 6.4 Shards, buckets and value tiers

**Mechanism.**
- **Placement.** `bucket = H128(doc_key) mod 2¹⁶`, then shard = the argmax over shards of `w_s^{-1}`-weighted draws seeded by (tier, bucket) (F5).
- **Tier moves** from D3 (≤ 7×10⁴ per release; `23_D3` N-15) are a delete in (`tier_prev`, shard) plus an insert in (`tier_target`, shard′) in one manifest, so INV-17 holds by construction.
  - A T1→T0 promotion must satisfy T0's required views for an insert: lexical with positions (CPU, from the `lexical` column) and filter. Passage vectors arrive later as an optional view.
- **Resharding.** For example, T2 growing past 28 shards at a scale step. The planner mints `shard_map@gen+1` with one more weighted shard, which takes ≈ 1/(n+1) of the buckets (F5). Buckets migrate under a per-release budget (PROPOSED ≤ 1% of a tier per day, as `23_D3` N-14 does for tier moves). A bucket in flight is in exactly one shard per release, and the manifest names the shard map generation for each bucket range.
- **Why not topical shards (F10).**
  - (i) Our fleet's binding resource is RAM, not shard CPU: CPU needs 2 replicas and availability needs 3 (`13_B2` §4.9). Querying fewer shards does not shrink the RAM fleet.
  - (ii) QC-06 enumeration and QC-13 filter-heavy queries need recall over the whole tier, and F10 measured P@10.
  - (iii) Hot topics would create hot shards.
  - (iv) A re-embed would move documents across shards (`37_G3` D4).

**Invariant.** INV-17; INV-20 (residence and placement never change recall, only latency); INV-11 (a bucket move is a version move inside one manifest).
**Decision.** D4, D5.

### 6.5 Routing across tiers and the tier-routing summary

**Mechanism.**
- **Routing has four levels, and G5 owns the data for two:**
  - region (tenant pinning; J2/H2);
  - tier selection (H1's policy: auto and above query all tiers in parallel; lite queries T0 + T1 and escalates to T2 on under-fill, `13_B2` §4.9);
  - shard groups (all shards of a touched tier);
  - replicas (H2's ARS and hedging over the directory).
- **G5 publishes `CollectionStats@gen`** with `df_tier(term)`, plus a **T2-only presence filter** (CT-G5-06). It lets H1 send a lite query whose rare literal (QC-02: CVE, SKU, version string) is absent from T0 + T1 but present in T2 to all three tiers **in parallel** from the start. Sequential fall-through would add a second retrieval round to lite's 12 ms of slack (`13_B2` §4.9; RK-B2-6).
- **Presence-filter size:** ≈ 9.6 bits per distinct T2-only term at 1% FPR. That is ≈ 12 GB per region if T2-only distinct terms reach 10¹⁰. This is E5: the vocabulary is unmeasured and G1 sizes it. It is hosted on the router tier, not on shards.
- **A flat fan-out** of ≈ 47 RPCs from H2 adds no aggregation hop at the design point. A tier-broker tree pays off only near ~10× the shard count (§10).

**Invariant.** INV-20 (a hint adds tiers and never removes one that the policy requires); INV-21 (additive routing).
**Decision.** D5, D10.

### 6.6 Structural changes, migrations and rollback

**Mechanism.**
- **A structural release** changes the meaning of segments: a builder major version, analyser, codebook or encoder generation, shard map, stats generation or selection policy.
  - A **shadow build** produces the new segment sets from columns at a cut (≈ $1k of compute for the whole index, §1.4) and then catches up deltas.
  - Replicas **stage** the new sets.
  - K1's per-generator gate (`37_G3` D8) and slice suite run against staged copies.
  - The switch is **one release per region** (`36_G2` §6.8 step 5).
- **The headroom rule decides where staging happens:**
  - changed views per shard ≤ ~15% of node RAM → stage in place. A vector codebook or encoder switch touches T0's codes, 544 B of 7,726 B (7%), and the 0.26 TB per shard on average that `36_G2` cites, so it fits;
  - otherwise → a **temporary extra replica group** (blue/green). A T0 analyser change touches 2,990 of 7,726 B (39%), which exceeds the 30% headroom. An extra group is 55 nodes, ≈ $15–20k per day of overlap at list price (E5 from `cost_index_fleet` ÷ 5 groups).
- **Rollback:**
  - **whole-release:** a forward release n+1 whose segment sets equal some earlier release m's, with the **current** deletion overlay for suppressions (INV-4). If m is inside the hot window, the activation is immediate (≤ 60 s). Otherwise segments reload from NVMe or the store (≈ 2–6 min per T0 shard);
  - **component rollback:** valid only if that component's old generation is still maintained against current document versions. Examples are a dual-written encoder generation during G2's ≥ 30-day window, or a retained codebook generation re-assigned incrementally. A stale component cannot be swapped under current versions without breaking per-document agreement.
- **The rollback set:** the previous structural release's segment sets, kept on NVMe; daily checkpoints for 7 days in the store.

**Invariant.** INV-12 (rollback moves forward); INV-4; INV-11 (no component rollback that splits document versions); INV-3 (a partial generation is never labelled complete, DI-094).
**Decision.** D11.

### 6.7 Cross-region transport and regional activation

**Mechanism.**
- The home region builds and publishes. Segment objects replicate to each read region's segment store as immutable copies, with checksums verified on arrival.
- The read region's replicas activate n independently once every segment of n is in-region and verified (INV-G5-a). Activation lag counts in that region's L1i (`14_B3` D6).
- **L0 segments** are small (4.7 GB per release in total) and arrive within seconds.
- **Compaction outputs** can be large: a T2 base segment is capped at ≈ 37 GB of RAM structures plus its NVMe part. They are referenced only after the read regions' staging reports show them present (CT-G5-04), so a transfer never stalls freshness.
- **The rebuild fallback** (B2 D8) remains for two uses:
  - (a) a periodic audit: rebuild a sample of segments from rows at home and compare checksums, which catches nondeterminism (`37_G3` D9);
  - (b) a disaster where the segment store is lost but the tables survive.
- **Home-region loss:** read regions keep serving their last activated release, and the deny-set D_max rule still applies (`14_B3` D14, D11).

**Invariant.** INV-G5-b (one logical release, any byte-identical materialisation); INV-10 (tokens, pins and directories are region-scoped); INV-4 (the deny set replicates independently of segments and is fail-closed).
**Decision.** D8.

### 6.8 Removal through publication

**Mechanism.**
- **Build time:** P2 masks every `doc_key` suppressed at `E_b`, as index hygiene (`14_B3` D11 §5).
- **Read time:** shards probe the current deny set before the shard top-k (`37_G3` D10). This is the authority.
- **Purge (RM2 ≤ 30 days):**
  1. E5 issues CT-E1-5.
  2. G5 runs targeted compactions of every *live* segment holding the purged ordinals.
  3. For *retained* superseded segments (pins, rollback set), G5 writes a **purge substitute**: the same segment minus the purged documents, under the same logical `segment_id`, with the substitution and receipt recorded in the segment store's index.
  4. The original object is deleted and verified absent (`24_E1` D10).
- **Effect on pinned replays:** they read the substitute, and their results are unchanged apart from the purged (already suppressed) documents. "Reproducible modulo removals" therefore still holds (B3 D4).
- **Late artifacts:** a vector computed after a removal may land in a segment but is masked from its first release (FS-06).

**Invariant.** INV-4 (removal dominates on hot, pinned and rollback paths; bytes gone within RM2); INV-1 is untouched (observations live in E1).
**Decision.** D12.

---

## 7. Decisions

### D1 — In-shard immutable segment sets plus versioned sparse overlays; no separate fresh fleet

**Decision:**
- Every (tier, shard, view group) is a set of immutable segments: size-capped base segments plus L0/L1/L2 deltas.
- Every mutable per-document column is a versioned sparse overlay (deletions, doc→obs, scalars).
- The fresh lane is the newest L0s.
- Dedicated vertical indexes (view d) remain separate manifest components.

**Evidence class:** E4 (F1, F2, F3, F8, F9) and E5
**Options considered:**
- (a) in-shard LSM segments with overlays;
- (b) a separate fresh/real-time fleet queried in parallel, migrated into a periodically rebuilt base (Galene-style, F8; Earlybird as a separate engine, F1);
- (c) per-document immediate visibility or 1 s refresh without releases (F3);
- (d) periodic full rebuilds (pre-Caffeine layers, F9).

**Why not the others:**
- (b) A document's two versions would live in two fleets, so masking the base copy becomes a cross-fleet join, and per-document agreement spans fleets. It adds ≈ 28 more RPCs if the fresh fleet is sharded like T2, and the fresh fleet's hot spots follow the news.
- (c) Rejected by B3 D6: no repeatable read set.
- (d) Fails L1i by orders of magnitude.

**Invariant:** INV-3, INV-11, INV-13, INV-G5-c.
**Failure mode:** **Segment count explodes when compaction falls behind** (for example, builders are throttled), so per-query segment overhead grows. *Mitigation:* a per-shard segment-count alarm (> 80) and compaction priority over new structural work. Δ never pauses, since L0s are cheap. The planner can coarsen L1 cadence.
**Outline delta:** SETTLES DI-114 (*contested*) as the in-shard variant; RESOLVES OQ-004 for our design (Exa's stays unknown).

### D2 — One fenced coordinator, stateless pure builders, the re-insert rule, and two release classes

**Decision:**
- **Coordinator.** A single leased coordinator per home region runs P1, P4 and P5. Builders run P2 and P3 as pure tasks keyed by `(release, tier, shard, view group)`, and are idempotent: the same inputs give the same `segment_id`.
- **Re-insert rule (§6.1).** Re-insert iff a segment-resident view key changed; otherwise update overlays only.
- **Data releases** auto-publish every Δ after the manifest checker and per-delta self-tests.
- **Structural releases** additionally carry K1 gate evidence ids and are staged before the switch.

**Evidence class:** E5 on E4 (F1, F8 build/serve separation), `25_E2` D8, D13 (commit authority, completion ranges)
**Options considered:**
- (a) builders co-located on serving nodes (each replica indexes its own deltas, Earlybird- and Elasticsearch-style);
- (b) a separate builder fleet with shipped artifacts (chosen);
- (c) re-insert every new row version (G3 §6.4 as written);
- (d) one release class with a full gate on every Δ.

**Why not the others:**
- (a) Five replicas × 55 shards would each re-do the work, and replicas would compete with queries for CPU (F4's 87% replica CPU drop is the size of that waste). Bytes could also diverge across replicas.
- (c) Up to +10.1 TB/day of new segment bytes, so ≈ 2.5× merge and transfer volume, for no recall gain (§1.2).
- (d) A K1 slice suite cannot run every 60 s. G3 already gates per generator, not per release (`37_G3` D8).

**Invariant:** INV-2 (segment identity from inputs), INV-12, INV-16 (re-running a build has no second effect), INV-11.
**Failure mode:** **The coordinator's lease expires mid-publish, and the zombie later tries P5.** *Mitigation:* the registry rejects the stale epoch (INV-12; FS-03). The new coordinator re-cuts from the last published release. Orphan segments are collected by GC.
**Outline delta:** REFINES `14_B3` D6 P1/P2 (Δₙ from CT-E2-5; overlays); RESOLVES CF-G5-1.

### D3 — Required vs optional views per tier (closes OQ-070 / OQ-B3-07)

**Decision:**

| View | T0 | T1 | T2 |
|---|---|---|---|
| lexical (T0 with positions) | required | required | required |
| filter / metadata | required | required | required |
| doc→obs + deletion overlays | required | required | required |
| vector@space, doc slot | **insert: optional · update: required up to 30 min, then optional** | optional | optional |
| vector@space, passage slots (T0) | optional | — | — |
| features | optional | optional | optional |
| entity links at K_n | optional | optional | optional |

**Evidence class:** E5 on worksheet rows
**Evidence:**
- **Steady state:** T0 updates run at 5.1×10⁸/day. With a ≈ 60 s embed window (`bud_l1_embed`), ≈ 3.5×10⁵ T0 documents (0.018%) are in flight at once, so either rule costs little.
- **Under a 1-hour GPU backlog**, ≈ 2.1×10⁷ T0 documents (1.06%, the most-queried ones) would vanish from dense retrieval under the optional rule. Under the required rule they stay one version stale.
- **The 30-min cap** equals the L1i p99 (`14_B3` D3). Past it, the update publishes without the vector (a bounded dip), so the L1i p99 still holds.
- **T1/T2** are low-exposure, and their lexical freshness serves QC-02/QC-07.

**Options considered:**
- (a) vector optional everywhere (B3's default);
- (b) vector required everywhere;
- (c) per tier and per change kind with a cap (chosen).

**Why not the others:**
- (a) drops the head from dense retrieval exactly when GPU capacity is short.
- (b) couples T1/T2 freshness, and every insert, to the GPU backlog (the same objection as `25_E2` D9 (c)).

**Invariant:** INV-11 (never two versions across views), INV-7 (the cap is on the L1i clock).
**Failure mode:** **A long write-pool outage keeps T0 updates stale for 30 min, then dips them.** *Mitigation:* K2 alarms on vector lag and dip counts per tier. D3's GPU-aware admission raises θ_served (`23_D3` §7.9) so new work does not pile up.
**Outline delta:** CLOSES OQ-070 / OQ-B3-07 / OQ-G3-5; EXTENDS `14_B3` D6 (requirements may depend on change kind, with a cap).

### D4 — Document-partitioned tiers: 2¹⁶ hash buckets, rendezvous placement, exhaustive within a tier; no topical shards

**Decision:**
- Per tier, `doc_key` → 2¹⁶ buckets → shards by weighted rendezvous (`ShardMap@gen`, CT-G5-02).
- A shard is one node at the design point: 14 / 13 / 28 (`nodes_tN`).
- Every query that touches a tier touches all its shards.
- Resharding moves whole buckets under a per-release budget.

**Evidence class:** E4 (F5, F10), E5
**Options considered:**
- (a) modulo hashing over the shard count;
- (b) bucketed hash with rendezvous placement (chosen);
- (c) range partitioning by `doc_key`;
- (d) topical shards with resource selection (F10).

**Why not the others:**
- (a) reshuffles nearly every document on a count change (F5).
- (c) needs split and merge machinery and invites hot ranges, for no query benefit, since `doc_key` order carries no locality we query by.
- (d) on our numbers: RAM-bound fleet, recall-hungry classes, hot topics, re-embed moves (§6.4).

**Invariant:** INV-17, INV-20, INV-11.
**Failure mode:** **A bucket's documents are skewed**, for example a mass-admitted host that hashes uniformly by `doc_key` but is all in one tier. *Mitigation:* `doc_key` hashing spreads by document, not host. Per-shard size alarms at ± 10% trigger a weight change, which moves a few buckets.
**Outline delta:** EXTENDS `37_G3` D4 and DI-035; CONFIRMS DI-126's "disjoint complete shards" precondition.

### D5 — Tier-level selection, flat fan-out, and a tier-routing summary

**Decision:**
- G5 exposes tiers as the unit of selection. H1 chooses tiers per class and tier (lite: T0 + T1, plus T2 on under-fill or on a T2-only literal hint).
- H2 fans out flat to every shard of the chosen tiers.
- G5 publishes CT-G5-05/06 so the hint costs one KV or filter lookup at routing time.

**Evidence class:** E4 (F1: sequential vs parallel tier querying; F11), E5
**Options considered:**
- (a) always query every tier;
- (b) sequential fall-through only;
- (c) parallel by default, with a lite exception driven by a presence hint (chosen);
- (d) a two-level broker tree.

**Why not the others:**
- (a) spends T2's fan-out (28 shards × 0.7 touch) on lite queries that do not need it, against 12 ms of slack.
- (b) adds a second round trip exactly for the rare-literal class that needs T2.
- (d) adds a hop with no benefit at ≈ 47 RPCs (§10).

**Invariant:** INV-20, INV-21.
**Failure mode:** **A presence-filter false negative cannot happen**, because Bloom filters have no false negatives. *A stale filter* (built at stats gen g, with a term new in T2 since then) can, and the lite query then falls back to under-fill escalation. *Mitigation:* the filter is rebuilt with each stats generation and union-updated per release from Δₙ terms.
**Outline delta:** EXTENDS `13_B2` §4.9 and RK-B2-6's mitigation list.

### D6 — Read-only replica groups, staged activation, and a serving directory with an in-sync set

**Decision:**
- **Replica groups.** Each region runs replica groups, each a complete copy of every tier, placed one group per failure domain (AZ): 3 primary and 2 EU (`min_replicas_*`).
- **Roles.** Replicas only stage, verify, self-test, activate and serve.
- **Directory.** It tracks the in-sync set and `R_bind` per shard group, and H2 binds on it.
- **Lagging replicas.** A replica that misses T_lag = 3Δ becomes `lagging` and gets no traffic until it catches up.
- **Rolling operations** (deploys, kernel upgrades) go one group at a time, gated on warm-up (`13_B2` D7).

**Evidence class:** E4 (F1, F6), E5
**Options considered:**
- (a) per-replica independent activation, with binding to "the replica's newest" (B3 D4's literal text);
- (b) a region-wide two-phase activation (every replica prepares, then all flip);
- (c) independent activation plus a directory with an in-sync set and H2's h_min rule (chosen).

**Why not the others:**
- (a) leaves hedges without a valid target during skew (`41_H2` D3).
- (b) makes the slowest of ≈ 165 primary-region nodes the region's activation time, and one stuck node stalls everyone.

**Invariant:** INV-11, INV-G5-a, INV-10.
**Failure mode:** **Two of three primary replicas of one shard group fail**, so `R_bind` cannot reach h_min = 2. *Mitigation:* the directory reports `degraded`, and H2 binds with h = 1 and no hedge target (an open question for H2/X2). Capacity alarms fire, and a replacement node cold-starts in ≈ 2–36 min by tier (§1.4).
**Outline delta:** REFINES `14_B3` D6 P6 (staging, self-test) and CT-075; EXTENDS `41_H2` DD3.

### D7 — The hot window by shared segments and overlays; pins by the segment store and a pin pool

**Decision:**
- Replicas keep every release of the last 15 min servable: shared segments plus one overlay delta per release, and compaction inputs retained until unreferenced.
- Pins up to 7 days are served by a regional pin pool from the segment store with a local cache. They have no latency-tier promise.
- GC roots are the window, the pins and the rollback set.

**Evidence class:** E4 (F7, F12), E5
**Evidence:**
- Overlay cost is ≈ 1.3 MB per shard per release, so ≈ 20 MB per window.
- Superseded segments over 7 days are 190–290 TB per region, ≈ $4–6k/month (§1.4).
- B3 N5's 0.7%–35% of the *hot* footprint is avoided entirely.

**Options considered:**
- (a) full per-release copies of mutable structures (402 MB per T2 shard deletion bitmap × 15);
- (b) shared segments + sparse overlays (chosen);
- (c) pins held hot (B1's original 7-day figure);
- (d) pins replayed by rebuilding from rows at the cut.

**Why not the others:**
- (a) costs 6 GB per T2 shard for nothing.
- (c) costs up to 35% of hot RAM (B3 N5).
- (d) is minutes of compute per pin and depends on rows still being retained (`table_version_retention_h` is 24 h, `25_E2` §0).

**Invariant:** INV-G5-d, INV-4, INV-8, INV-10.
**Failure mode:** **Pin-pool overload during a K1 replay campaign** (many old releases mounted at once). *Mitigation:* the pin pool has its own admission and queue (J1 class `BATCH`). It never borrows serving replicas.
**Outline delta:** RESOLVES OQ-066 and RK-B3-01 (cost) and RK-043 (manifest churn: ≈ 90 MB/day/region).

### D8 — Cross-region transport: replicate content-addressed segments; region-independent manifests; stage before reference (Q-38 C2)

**Decision:**
- Manifests are global, immutable and region-independent. They name segments by `segment_id` with checksums.
- Read regions receive segment objects by replication into their own segment store. Activation is per region.
- A compaction output is referenced only after every serving region has staged it.
- Rebuild-from-rows is an audit and disaster fallback, never the default.

**Evidence class:** E4 (F4, F8), E1 lens (F13), E5
**Evidence:**
- Transfer is 27–41 TB/day per secondary, ≈ $16–25k/month, against ≈ 6.8 TB/day for index rows (B2's 2,356 B/doc row estimate is 1.6× low for T0-heavy churn, CF-G5-3). The delta is ≈ +0.2% of total cost.
- Regional builders would need the docs table's index columns in-region (≈ 2.4–3.8 KB per changed doc) and a builder fleet per region.

**Options considered:**
- (a) ship rows, rebuild per region (`13_B2` D8);
- (b) ship segments (`14_B3` D6) (chosen);
- (c) ship L0s, compact locally with checksum verification;
- (d) region-parameterised manifests (Y2 C2's other option).

**Why not the others:**
- (a) Each region becomes a second builder. Every builder version and every nondeterminism bug gets N chances to diverge, and hedges and pins assume identical bytes (`37_G3` §6.6). It also forces derived-column rows and builder infrastructure into the EU.
- (c) Saves ≈ 20–34 TB/day but adds regional compaction scheduling and a mismatch-handling path. Keep it as the bandwidth-constrained variant.
- (d) Makes one release id mean different bytes in different regions, which complicates INV-5 lineage and pins for no gain.

**Invariant:** INV-G5-b, INV-10, INV-11, INV-3.
**Failure mode:** **The EU link degrades** (for example to 1 Gbit/s). *Mitigation:*
- L0s, at ≈ 0.6 Gbit/s mean, still flow, so freshness degrades only slightly;
- compaction outputs queue, and the publisher keeps referencing their inputs, so EU segment counts rise (alarm);
- past a backlog threshold, switch the EU to variant (c) for compactions, with checksum verification.

**Outline delta:** RESOLVES Y2 §9.3 R2 / Q-38 C2; AMENDS `13_B2` D8 and REQ-B2-13 (transport and worksheet rows); CONFIRMS `14_B3` D6; RESOLVES OQ-G3-7.

### D9 — Compaction: levels, a tiered base, size caps, a dead-fraction trigger, RAM admission and delete catch-up

**Decision:**
- **Levels:** L0 (Δ) → L1 (10 min) → L2 (1 h) → base tiers of about 10 similar-size segments (F2).
- **Caps:** no segment above **5% of shard RAM**, and no segment above **2²⁸ ordinals**.
- **Merge trigger:** the dead fraction ≥ 15% (`37_G3` D6), or the delta share ≥ 10% of the base.
- **Admission:** ≤ 2 concurrent large merges per node, and the transient (outputs + inputs retained for one window) ≤ 10% of node RAM.
- **Delete catch-up:** deletes that arrive after the merge's cut are applied to the output via the ordinal remap before the output is first referenced (CT-G5-04).

**Evidence class:** E4 (F2), E5
**Evidence:**
- **Segment counts.** A T2 shard's base becomes ≈ 20 segments of ≤ 37 GB of RAM structures, and T0 likewise ≈ 20 segments of ≤ 55 GB. Per-shard segment count stays ≤ ~50.
- **Ordinal ceiling.** The cap removes OQ-G3-9's ceiling: G3's 3.21×10⁹ ordinals in one T2 segment would be 75% of u32.
- **Write amplification** W ≈ 4–6 gives 27–41 TB/day per copy (§1.4).

**Options considered:**
- (a) a monolithic base per shard, rebuilt when the dead fraction crosses a threshold (`37_G3` D6's base step);
- (b) tiered, capped merges (chosen);
- (c) no base (pure levelled merging).

**Why not the others:**
- (a) A T2 base rewrite moves 7.2 TB per shard at once: a large transient, a large transfer that can stall activation, and a u32 ceiling.
- (c) Unbounded segment counts per query.

**Invariant:** INV-G5-c (overlays fold into the new base exactly), INV-4 (a merge drops masked and purged ordinals and never resurrects), INV-11.
**Failure mode:** **A merge output is referenced before its delete catch-up**, which would resurrect a document deleted after the merge cut. *Mitigation:* the manifest checker requires the output's catch-up release to equal the referencing release. The test inserts a delete during a merge.
**Outline delta:** REFINES `37_G3` D6 (base step and cadence); CLOSES OQ-G3-9.

### D10 — Global `CollectionStats`, one generation per day, as a manifest component (with G1)

**Decision:**
- Lexical scoring on every shard and tier uses the release's `stats@gen`: N, average field lengths and df per term, global plus per tier, computed from a cut.
- A generation rotates daily, as a stats-only structural release with an automatic rank-correlation check on a golden query set.
- Terms unseen in the generation score with df = 1 (maximal IDF) until the next generation.
- Per-segment statistics are never used for scoring.

**Evidence class:** E5, on DI-126's precondition ("one globally comparable score with common statistics")
**Options considered:**
- (a) per-shard local statistics (the engine default);
- (b) exact global statistics updated every release;
- (c) a daily global generation (chosen).

**Why not the others:**
- (a) Tier-local IDF is incomparable across T0 and T2 (head vs tail distributions), so fusion would be biased by tier. Within a tier, rare-term IDF varies by shard.
- (b) Every score in the index changes every 60 s, which hurts cache reuse and pin reproducibility, and costs a vocabulary-wide aggregation per release.

**Invariant:** INV-11 (one stats generation per release), INV-5 (the manifest names it).
**Failure mode:** **A term surges within a day** (breaking news), so its df is understated and its IDF overstated. *Mitigation:* the bias is bounded to a day. A term whose per-release df delta exceeds a threshold triggers an early rotation. K1's QC-07 slice watches it.
**Outline delta:** NEW; flagged to G1 (A-G1-4) and H3 (comparability).

### D11 — Structural changes by shadow build and staging (in place or blue/green by the headroom rule); rollback is forward and whole-release unless a component is dual-maintained

**Decision:** As §6.6.
**Evidence class:** E5 on `36_G2` §6.8, `14_B3` D6, F8
**Options considered:**
- (a) always in place;
- (b) always blue/green;
- (c) by the headroom rule (chosen);
- (d) a rolling per-group switch with two release lineages.

**Why not the others:**
- (a) A T0 lexical change needs 39% of node RAM transiently, which exceeds the 30% headroom.
- (b) Pays ≈ $15–20k per day for changes that fit in place, such as codebook switches.
- (d) Two concurrent lineages double publication state and break "one newest release per region".

**Invariant:** INV-12, INV-3, INV-11, INV-4.
**Failure mode:** **A structural release passes K1 offline but regresses live** (traffic not covered by the slices). *Mitigation:* the previous structural segment sets stay on NVMe, rollback is one release, and the regression is detected by K1 online canaries and S-router regret.
**Outline delta:** EXTENDS `36_G2` D10 and DI-094.

### D12 — Storage temperatures and removal through publication

**Decision:**
- Residency follows §5's table. The segment store is the durable truth for segments, and replicas' local copies are caches.
- Removal is masked at build (`E_b`) and enforced at read time. Purges are targeted compactions of live segments plus purge substitutes for retained ones, verified (§6.8).

**Evidence class:** E4 (F7), E5; `14_B3` D11; `24_E1` D10
**Options considered:**
- (a) purge only live segments and let retained copies age out;
- (b) delete affected retained segments, so pins and rollbacks referencing them fail;
- (c) purge substitutes (chosen).

**Why not the others:**
- (a) Leaves bytes past RM2 for up to 7 days (pins), which violates RM2.
- (b) Turns a purge into spurious `RELEASE_NOT_RETAINED` errors and lost rollback targets.

**Invariant:** INV-4, INV-5 (substitution recorded with its receipt).
**Failure mode:** **A purge misses a regional copy.** *Mitigation:* verification scans every region's segment store and replicas' local caches by `doc_key` before the receipt closes (`24_E1` D10).
**Outline delta:** REFINES `37_G3` D10 and `14_B3` D11 §9 for retained segments.

---

## 8. Trade-offs and alternatives (by mechanism; Exa labelled)

| Concern | Chosen | Alternatives (mechanism) | Why chosen | Switch when | Exa |
|---|---|---|---|---|---|
| Freshness structure | in-shard L0 deltas + overlays (D1) | separate fresh fleet (F1, F8); 1 s refresh (F3); full rebuilds (F9) | per-shard masking keeps per-document agreement local; no extra fan-out | a sub-Δ lane with different ranking (e.g. a firehose): add a fresh *component* (view d) | **UNKNOWN** (`01_A7` F19) |
| Who builds | home builders, ship artifacts (D2) | each replica indexes (F4 document replication) | build once; replicas free for queries | never at our replica counts | **UNKNOWN** |
| Cross-region | segment replication (D8) | rows + rebuild (B2 D8); L0 + local compaction | byte identity; small EU footprint | link-constrained region → local compaction | **DISCLOSED**: a real-time EU replica, petabytes (F13); mechanism unknown |
| Placement | 2¹⁶ buckets + rendezvous (D4) | modulo; range; topical (F10) | bounded movement, uniform load | a latency-bound tier at 10× | **UNKNOWN** |
| Tier querying | parallel; lite T0+T1 plus hint (D5) | always all; sequential only | lite slack | lite p99 slice fails → promote T2 head terms (`13_B2` D4) | **UNKNOWN** whether every query hits both tiers (OQ-003) |
| Activation | independent + directory + h_min (D6) | per-replica newest; two-phase | no straggler hostage | — | **UNKNOWN** |
| Pins | segment store + pin pool (D7) | hot retention; rebuild per pin | ≈ $5k/month per region vs up to 35% of hot RAM | pin QPS grows → dedicated warm replicas | n/a (pinning is our C2 extension) |
| Merges | tiered, capped (D9) | monolithic base; pure levelled | bounded transient, transfer and ordinals | measured W > 8 → raise `deletesPctAllowed` | **UNKNOWN** |
| Scoring stats | daily global generation (D10) | local; per-release global | comparability + reproducibility | high-churn vocabulary → per-release df deltas for flagged terms | **UNKNOWN** |
| Structural change | shadow + stage; blue/green by headroom (D11) | always in place; dual lineage | fits RAM | — | **DISCLOSED**: "dual write … backfill … switch the production models" (`01_A7` F15), for embeddings |

---

## 9. Failure modes and drills

| # | Inject | Detect | Recover | Invariant |
|---|---|---|---|---|
| FD-1 | the builder fleet stops for 20 min | L1i alarm; no new manifests; cut lag | builders are pure, so restart, and the next release carries a 20-min Δₙ; the window and pins are unaffected | INV-3, INV-16 |
| FD-2 | a corrupt L0 object (bit flip in the store) | P6 checksum mismatch on every replica | refetch; if the bytes at the source are bad, rebuild that task (same `segment_id`); the release stays unactivated | INV-G5-a, INV-3 |
| FD-3 | a builder bug writes a wrong but checksum-consistent segment | per-delta self-test (a document's own vector or term misses) | the manifest checker refuses; if published, forward rollback within one window | INV-3, INV-12 |
| FD-4 | zombie coordinator after a GC pause | a stale-epoch CAS rejected | none needed; orphans GC'd | INV-12 |
| FD-5 | P5 response lost; retry | duplicate `op_id` | lookup shows success; never re-publish | INV-16 |
| FD-6 | one replica's activation stalls | directory `lagging`; activation-lag p99 | excluded from binding; replace after T_replace | INV-11 |
| FD-7 | the tier plan moves 10% of T0 to T2 (planner bug) | manifest checker: moves > budget, T0 quota −10% | release refused; D3 rolls back its policy; G5 unaffected | INV-17 |
| FD-8 | GPU write pool down for 1 h | vector-lag metric by tier | T0 updates held ≤ 30 min, then dipped; T1/T2 dip; lexical freshness intact | INV-11 |
| FD-9 | a merge output referenced without delete catch-up | checker (catch-up ≠ referencing release) | refused; replay the catch-up | INV-4 |
| FD-10 | the EU link at 10% capacity for 6 h | EU segment-count and staging-backlog alarms | L0s flow; compaction outputs queue; switch to local compaction past the threshold | INV-G5-b |
| FD-11 | home region lost | registry unreachable | read regions serve their last release (disclosed by the token); the deny set and D_max still apply; resume with a new epoch | INV-4, INV-12 |
| FD-12 | purge during an active 7-day pin | purge receipt pending on retained segments | purge substitute; the pin replays without the purged document | INV-4 |
| FD-13 | RAM pressure: window residency + merges + query spike | node RAM above 90% of headroom | merge admission pauses; L1 cadence coarsens; never evict window releases (INV-G5-d) | INV-G5-d |
| FD-14 | a stats rotation shifts rankings sharply | golden-set rank correlation below threshold | refuse the rotation; keep gen g | INV-11 |

---

## 10. Evolution (v0 → design point → 10×)

| Stage | What exists | What deliberately does not |
|---|---|---|
| **v0** (X4 S0: one host, 5×10⁶ docs, 2.3 GB RAM, `index_ram_per_replica` v0) | the same manifest, registry, Δ, segment levels, overlays, checker, self-test and directory (one replica, one shard per tier); a local disk as the segment store | regions, pin pool, blue/green, presence filter (all configured off) |
| **S-scale-out** | multiple shards and replicas per tier; object-store segment store; builders split from serving | EU |
| **Design point** | 55 shards × 5 replicas, EU by segment replication, pins at C2 | topical shards, broker trees |
| **10× served docs** (10¹² served) | ≈ 550 shards → ≈ 470 RPCs per execution, P(all shards on time) ≈ 1%. Add **per-tier broker aggregation** and hedging inside tiers; reconsider **topical shards for T2 only** (F10) with an exhaustive fallback for recall classes; T2 lists to NVMe (`37_G3` D11 trigger) | a separate fresh fleet (still unneeded: Δ is unchanged) |
| **10× QPS** | replicas scale linearly (CPU binds at ≈ 1.6×, `13_B2` §4.9); the directory and binding are unchanged | changes to publication |

---

## 11. Invariants upheld (and how)

- **INV-2.** `segment_id` is a function of the inputs, and re-builds are no-ops (D2).
- **INV-3.** Nothing is visible before P5 + P6. Structural changes are staged, never partially labelled (D2, D11).
- **INV-4.** Masking happens at build and read time. Rollbacks carry current suppressions, merges drop purged ordinals, and purge substitutes cover retained copies (D9, D12).
- **INV-5.** Manifest → `segment_id` → build def + cut → artifact keys (E2 lineage).
- **INV-8.** Pins past retention fail explicitly. A lagging replica is never served silently as current (D6, D7).
- **INV-10.** The directory, pins and segment stores are region-scoped (D7, D8).
- **INV-11.** Per-document agreement holds by artifact equality and the re-insert rule. H2 binds over the directory (D1–D3, D6).
- **INV-12.** The registry is a fenced CAS, forward only. Rollback is a new release (D2, D11).
- **INV-13.** Per `doc_key`, versions apply in generation order, and a late lower version is stored, never visible (§6.1).
- **INV-16.** Build tasks, publishes and purges are keyed and idempotent.
- **INV-17.** The checker enforces one tier per `doc_key`, and moves are atomic in one manifest (D4).
- **INV-20 / INV-21.** Residence and hints never remove a required tier or filter (D5).
- **INV-25.** Untouched: rescoring stages are G3's.

**Proposed (provisional ids):**
- **INV-G5-a, residency precedes activation.** A replica activates release n only after every segment n references is resident on it and checksum-verified.
- **INV-G5-b, logical release, physical materialisation.** A release's logical content is its manifest. Any materialisation whose bytes match the manifest's checksums is a valid copy, whether shipped, rebuilt or purge-substituted (with a receipt), and a release id never means different logical content in different regions.
- **INV-G5-c, overlay closure.** Every overlay entry at release n refers to an ordinal of a segment referenced by n. Folding overlays into a base preserves the logical view at every release that references the base.
- **INV-G5-d, bounded residency window.** Every release newer than (newest − 15 min) is servable on every in-sync replica of every shard group it covers.

---

## 12. Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (Skeleton talk, event 2026-11-05; `01_A7` F20): two mutually exclusive value-tiered indexes with different serving stacks, a content cache read from object storage, and a crawl history.
> - **DISCLOSED** (EU residency post, 2026-11-13; `04_A4` F18): the main index is replicated into the EU, "maintained in real time".
> - **DISCLOSED** (BM25 post, 2025-05-05; `04_A4` F5): "faster cold starts" listed as a benefit, which implies startup load time matters.
> - **UNKNOWN**: a delta or fresh index, the release protocol, what separates the tiers, whether every query hits both (`01_A7` F19; OQ-003, OQ-004).

---

## Open questions

1. **G1 assumptions (X2).** A-G1-1…5 (§2) were stated without `35_G1`. The load-bearing ones:
   - exact (layout-invariant) top-k pruning;
   - global statistics in place of per-segment statistics;
   - shared segment ordinals;
   - the `lexical` column as builder input.

   If G1 chooses non-exact early termination for T2, D8's identical-bytes rule becomes *required* for hedging (already the default), and variant (c) is unavailable for that view.
2. **Cosmetic-refresh share with unchanged segment-view keys (K2, D1, E2).** Unmeasured. It decides whether new segment bytes are ≈ 6.8 or up to ≈ 16.9 TB/day. *Hedge:* the overlay path is designed for the best case and sized for the worst (merge and transfer ranges).
3. **`t_verified` and `maxAgeHours` on Search (B1, H5, X2).** Pointer observations (byte-identical refreshes) update the scalar overlay's `t_verified` but not the indexed observation, so the Search age test (`14_B3` D7) still sees the older `t_fetch`, and live fetches fire when they need not. Should the age test use `t_verified`? It is defensible, since the content is byte-identical, but it changes B3 D7's wording. **§Q candidate (low stakes)**.
4. **Binding below h_min (H2, X2).** When a shard group has fewer than h_min healthy replicas, the recommendation is h = 1 without hedging, disclosed internally (D6).
5. **Measured constants (REQ-B2-16).** Write amplification, inversion µs/posting, object-store throughput per node, cold-start times, and T2 vocabulary size (for the presence filter).
6. **Exa (watch; lens only).** OQ-003 (tier criterion; whether every query hits both) and OQ-004 (delta index) stay open. Nothing here depends on them.
7. **Component rollback during migrations (E5, G2).** Rolling back a dual-maintained encoder generation is defined. Rolling back a codebook generation that is no longer re-assigned is not offered. Confirm with E5's migration runbook.
8. **Snapshot is home-region only (`24_E1` D11).** Pins are per region. Confirm that EU pins (C2) are in scope even though Snapshot is not (B1 scope tiers).

## Spec requirements emitted

1. **REQ-G5-01 (MUST)** Each (tier, shard, view group) is a set of immutable segments (base + L0/L1/L2). No activated segment is mutated. *Acceptance:* segment checksums are stable after activation; FS-01/FS-05 tests.
2. **REQ-G5-02 (MUST)** Mutable per-document state (deletions, doc→obs, doc scalars) is held only in versioned sparse overlays, readable at any release in the hot window. *Acceptance:* the overlay-closure checker (INV-G5-c) at every release; a read at r returns base ⊕ deltas ≤ r.
3. **REQ-G5-03 (MUST)** A document version is re-inserted into a segment iff a segment-resident view's artifact key differs from the indexed one. Otherwise only overlays change. *Acceptance:* a replay of a cosmetic-refresh fixture yields no segment bytes and a moved doc→obs entry.
4. **REQ-G5-04 (MUST)** The release cadence Δ is a configuration value (PROPOSED 60 s). The publish p50 (cut wait + build + manifest + activation) is ≤ `bud_l1_publish`. *Acceptance:* K2 component metrics of L1i.
5. **REQ-G5-05 (MUST)** One leased, fenced coordinator per home region performs P1, P4 and P5. Builders are stateless, and a re-run with identical inputs produces the same `segment_id` and checksum. *Acceptance:* a double-run test; the zombie-coordinator test (FS-03).
6. **REQ-G5-06 (MUST)** Before P5, a manifest checker verifies: tier membership = 1 per `doc_key`; tier docs and bytes within quota ± 1%; readiness and checksum for every segment; codebook closure; required views for new versions; move and eviction counts within the TierPlan budget; merge-output catch-up equal to the referencing release. *Acceptance:* each check has a negative test that blocks publication.
7. **REQ-G5-07 (MUST)** Required views per tier follow D3's table, including T0's update rule with a 30-min cap (PROPOSED) after which the vector view becomes optional for that update. *Acceptance:* the view-lag test; no document with two versions across views; dip counts reported.
8. **REQ-G5-08 (MUST)** Replicas activate a release only after every referenced segment is resident and checksum-verified, and only after a per-delta self-test passes (sampled self-retrieval by rare term and own vector; masked documents absent). *Acceptance:* corrupt-object and wrong-segment injection tests (FD-2, FD-3).
9. **REQ-G5-09 (MUST)** Each region runs a serving directory (CT-G5-03) with an in-sync set and `R_bind` per shard group. A replica that misses T_lag (PROPOSED 3Δ) is marked `lagging` and receives no traffic. *Acceptance:* the stalled-replica drill (FD-6).
10. **REQ-G5-10 (MUST)** Every release newer than (newest − hot window, PROPOSED 15 min) stays servable on every in-sync replica, and the shard service implements CT-H2-2's statuses. *Acceptance:* a rollover-during-deep-request test; zero `RELEASE_NOT_LOADED` on in-sync replicas for in-window releases.
11. **REQ-G5-11 (MUST)** Pins up to 7 days are served by a regional pin pool from the segment store. Past retention they return `409 RELEASE_NOT_RETAINED`. Pins apply the current deny set. *Acceptance:* a pin replay equals the original modulo removals; a purge-during-pin test.
12. **REQ-G5-12 (MUST)** Segments are garbage-collected only when unreachable from the hot window, registered pins (CT-E1-4), the rollback set and in-flight compaction plans. A purge overrides retention via purge substitutes. *Acceptance:* the GC root audit; a purge verification scan.
13. **REQ-G5-13 (MUST)** Per tier, `doc_key` maps to 2¹⁶ buckets, placed on shards by weighted rendezvous. A shard-map generation change moves only reassigned buckets, each bucket in exactly one shard per release. *Acceptance:* a movement-fraction test for n → n+1 shards (≈ 1/(n+1)); INV-17 checker.
14. **REQ-G5-14 (MUST)** Tier moves and bucket moves are a delete plus an insert in one manifest, within per-release budgets. *Acceptance:* the FD-7 drill.
15. **REQ-G5-15 (MUST)** Every query that touches a tier queries all its shards. Selection happens across tiers only, at the design point. *Acceptance:* a plan audit; S-QC06/S-QC13 slices unaffected by routing hints.
16. **REQ-G5-16 (SHOULD)** G5 publishes `CollectionStats@gen` (daily) with per-tier df, and a tier-routing summary including a T2-only presence filter, for H1's lite routing. *Acceptance:* the lite p99 slice on QC-02 T2-only fixtures; filter FPR ≤ 1%.
17. **REQ-G5-17 (MUST)** Lexical scoring uses the manifest's stats generation, never per-segment statistics. A stats rotation is a structural release with a golden-set rank-correlation check. *Acceptance:* identical scores across replicas and regions; the rotation-refusal test (FD-14).
18. **REQ-G5-18 (MUST)** Compaction follows D9: no segment above 5% of shard RAM or 2²⁸ ordinals; ≤ 2 concurrent large merges per node; merge transient ≤ 10% of node RAM; delete catch-up before reference. *Acceptance:* a segment-size audit; a delete-during-merge test.
19. **REQ-G5-19 (MUST)** Manifests are region-independent and content-addressed, naming segments by `segment_id` with checksums. Read regions receive segments by replication and activate independently. *Acceptance:* a byte-equality audit across regions; a foreign-token refusal (INV-10).
20. **REQ-G5-20 (MUST)** A compaction output is referenced by a manifest only after every serving region reports it staged. *Acceptance:* the FD-10 drill; no activation stall attributable to a base transfer.
21. **REQ-G5-21 (SHOULD)** A periodic audit rebuilds a sample of segments from rows and compares checksums. Any mismatch is a K2 integrity alarm. *Acceptance:* the audit runs daily, and an injected nondeterminism is caught.
22. **REQ-G5-22 (MUST)** Structural releases carry K1 gate evidence ids and are staged before the switch: in place when the changed views are ≤ ~15% of node RAM per shard, otherwise on a temporary replica group. *Acceptance:* a headroom check in the release plan; the migration runbook test.
23. **REQ-G5-23 (MUST)** Rollback is a forward release re-pointing to earlier segment sets with the current deletion overlay. Component-level rollback is permitted only for dual-maintained generations. *Acceptance:* a rollback-after-takedown test (removed content stays hidden); a version-split refusal test.
24. **REQ-G5-24 (MUST)** Builds mask every `doc_key` suppressed at the build's deny epoch. Purges rewrite live segments and substitute retained ones within RM2, verified across regions and caches. *Acceptance:* the resurrection test across rollback, merge, pin and restore.
25. **REQ-G5-25 (MUST)** Every manifest records `ke_cut` K_n, `selection{policy_version, plan_id, verdict_gen range}`, `stats@gen`, `shard_map@gen` and builder digests (INV-5). *Acceptance:* lineage explain from a read-set token down to segment inputs.
26. **REQ-G5-26 (SHOULD)** Manifests are stored as parent + diff with a full checkpoint every 60 releases. *Acceptance:* a manifest-bytes-per-day metric ≤ 200 MB per region.
27. **REQ-G5-27 (MUST)** Replica groups are placed one per failure domain, with rolling operations one group at a time and serving gated on warm-up. *Acceptance:* an AZ-loss drill keeps ≥ h_min replicas per shard group in the primary region.
28. **REQ-G5-28 (MUST)** K2 metrics: per-shard segment count, overlay bytes, merge backlog, staging backlog per region, activation lag, vector lag and dip counts per tier, self-test failures, and directory in-sync size. *Acceptance:* the dashboards exist, with alarms at the thresholds named here.

## Register deltas

### Sources
- Earlybird: Real-Time Search at Twitter (Busch et al., ICDE 2012) · paper · search engines · E4 · 2012 · 2026-11-29T23:56:22Z · https://cs.uwaterloo.ca/~jimmylin/publications/Busch_etal_ICDE2012.pdf · read (text extracted locally); umiacs.umd.edu mirror **INACCESSIBLE** (HTTP 404 after a 302)
- Segment replication · OSS docs · opensearch.org · E4 · living · 2026-11-29T23:56:22Z · https://docs.opensearch.org/latest/tuning-your-cluster/availability-and-recovery/segment-replication/index/ · read (body at offset 100,000)
- Vespa: Buckets · OSS docs · vespa.ai · E4 · living · 2026-11-29T23:56:22Z · https://docs.vespa.ai/en/content/buckets.html · read
- Vespa: Ideal state distribution algorithm · OSS docs · vespa.ai · E4 · living · 2026-11-29T23:56:22Z · https://docs.vespa.ai/en/content/idealstate.html · read
- Web Search for a Planet: The Google Cluster Architecture (IEEE Micro 2003) · paper · search engines · E4 · 2003 · 2026-11-29T23:56:53Z · https://static.googleusercontent.com/media/research.google.com/en//archive/googlecluster-ieee.pdf · **INACCESSIBLE** (PDF fetched; no text extractable locally); not cited
- Our new search index: Caffeine · first-party production post · google.com · E4 · 2010-06-08 · 2026-11-29T23:56:53Z · https://developers.google.com/search/blog/2010/06/our-new-search-index-caffeine · read (the googleblog.blogspot.com copy returned navigation only)
- Lucene 9.12 TieredMergePolicy javadoc · OSS docs · apache.org · E4 · 9.12.0 · 2026-11-29T23:57:23Z · https://lucene.apache.org/core/9_12_0/core/org/apache/lucene/index/TieredMergePolicy.html · read
- Elasticsearch: Searchable snapshots · docs · elastic.co · E4 · living · 2026-11-29T23:57:23Z · https://www.elastic.co/docs/deploy-manage/tools/snapshot-and-restore/searchable-snapshots · read (legacy /guide URL: "socket hang up")
- turbopuffer: Architecture · vendor docs · turbopuffer.com · E4 · living · 2026-11-29T23:58:43Z · https://turbopuffer.com/docs/architecture · read
- Tiering as a Stochastic Submodular Optimization Problem (Yun et al.) · paper · IR · E4 · 2020-05-16 · 2026-11-29T23:58:43Z · https://arxiv.org/abs/2005.07893 · read (abstract; PDF text not extractable)
- Topic-based Index Partitions for Efficient and Effective Selective Search (Kulkarni, Callan; LSDS-IR 2010) · paper · IR · E4 · 2010-07 · 2026-11-29T23:58:43Z · https://www.cs.cmu.edu/~anaghak/lsdsir2010.pdf · read (text extracted locally); the 2016 Springer follow-up (10.1007/s10791-016-9290-6) **INACCESSIBLE** (303 to an authorization endpoint)
- Better bitmap performance with Roaring bitmaps (Chambi et al.) · paper · data structures · E4 · 2014-02-26 (rev. 2016) · 2026-11-29T23:59:21Z · https://arxiv.org/abs/1402.6407 · read (abstract)
- Did you mean "Galene"? (LinkedIn) · first-party production post · linkedin.com · E4 · 2014-06-05 · 2026-11-29T23:59:21Z · https://engineering.linkedin.com/search/did-you-mean-galene · read
- Tracking in-sync shard copies (Elastic) · vendor engineering post · elastic.co · E4 · 2017-02-08 · 2026-11-29T23:59:46Z · https://www.elastic.co/blog/tracking-in-sync-shard-copies · read
- S-239 Elasticsearch: Near real-time search · re-read 2026-11-29T23:59:46Z (refresh "every second, but only on indices that have received one search request or more in the last 30 seconds")

### Claims
- G5-CL-1 · Document-partitioned, replicated, broker-coordinated serving with per-server segment sets (one writable, the rest read-only and optimised in the background) gave ~10 s indexing latency at Twitter · E4 · search engines · 2012 · VERIFIED · Earlybird
- G5-CL-2 · Segment replication cut replica p50 CPU from 69.857% to 8.833% (−87%) in OpenSearch's benchmark, at the cost of network on the source and replica lag · E4 · replication · VERIFIED · OpenSearch docs
- G5-CL-3 · Vespa's per-bucket weighted random election moves only a failed node's buckets, and ≈ 1/n of each node's buckets on an add; 16 distribution bits are fixed in its cloud · E4 · placement · VERIFIED
- G5-CL-4 · Topic-based selective search matched exhaustive P@10 on ClueWeb09-B searching < 2% of documents, ≥ 10× lower cost · E4 · IR · 2010 · VERIFIED (accuracy at P@10 only)
- G5-CL-5 · Partially mounted searchable snapshots fetch missing data from the repository on demand and keep no replicas by default; S3 round trips are ~100 ms (turbopuffer: cold 874 ms vs warm 14 ms p50 at 1M docs) · E4 · storage · VERIFIED
- G5-CL-6 · At the design point, new segment bytes are ≈ 6.8 TB/day under the re-insert rule, vs ≈ 16.9 TB/day if cosmetic refreshes were re-inserted · E5 · G5 · UNVERIFIED (the cosmetic share with unchanged keys is unmeasured)
- G5-CL-7 · Segment replication to one secondary region costs ≈ 27–41 TB/day (≈ $16–25k/month), ≈ +0.2% of the list cost over row shipping · E5 · regions · UNVERIFIED (write amplification assumed)
- G5-CL-8 · 7-day pins on object storage cost ≈ $4–6k/month per region (190–290 TB of superseded segments) · E5 · pins · UNVERIFIED

### Glossary
- **Re-insert rule:** a document version enters a new segment only if one of its segment-resident view keys changed; otherwise only overlays change.
- **Versioned sparse overlay:** a per-shard mutable per-document column (deletions, doc→obs, scalars) stored as an immutable base plus per-release sparse deltas, read at release r as base ⊕ deltas ≤ r.
- **Data release / structural release:** a release that adds data under unchanged definitions, versus one that changes a builder, analyser, codebook, encoder, shard map, stats generation or selection policy (and carries gate evidence).
- **Serving directory / in-sync set / `R_bind`:** the per-region record of replica states. The in-sync set holds replicas current within T_lag. `R_bind` is the newest release activated on ≥ h_min in-sync replicas of a shard group.
- **Pin pool:** the regional cold-path service that serves pinned releases older than the hot window from the segment store.
- **Segment store:** the object-storage home of all live and retained segments, per region; the durable truth for segments.
- **Purge substitute:** a retained segment rewritten without purged documents under the same logical `segment_id`, with a recorded receipt.
- **Staged before referenced:** a compaction output enters a manifest only after every serving region has it.
- **Tier-routing summary / T2-only presence filter:** per-tier term statistics and a Bloom filter of terms present only in T2, used for lite routing.
- **Alias trap:** *value tier* (T0/T1/T2) ≠ *storage temperature* (hot/warm/cold) ≠ *latency tier* (lite…deep).

### Contracts
- CT-066 · refined (fields in §2; region-independent; parent + diff; kind; gate evidence; shard map; stats gen; selection; required views; overlays)
- CT-075 · refined (staged segments, self-test, resident window)
- CT-G5-01 `SegmentRef` · G5 builders → segment store, replicas, E5, K1 (new; generalises CT-G3-02)
- CT-G5-02 `ShardMap@gen` · G5 → builders, replicas, H2, D3 (new)
- CT-G5-03 Serving directory · G5 → H2, K2 (new; feeds `41_H2` DD3)
- CT-G5-04 Compaction plan · G5 → builders, replicas, K2 (new)
- CT-G5-05 `CollectionStats@gen` · G5 (+ G1) → shards, H1, H2, K1 (new)
- CT-G5-06 Tier-routing summary · G5 → H1, H2 (new, PROPOSED)
- CT-G5-07 Pin replay service · G5 → H2 (new; realises RM-P beyond the hot window)
- CT-H2-2 · implemented by G5 (statuses, coverage)

### Invariants
- INV-G5-a (new, proposed) · residency precedes activation (refines INV-3)
- INV-G5-b (new, proposed) · logical release, physical materialisation (refines INV-11 across regions; supports INV-5)
- INV-G5-c (new, proposed) · overlay closure (refines INV-11, INV-4)
- INV-G5-d (new, proposed) · bounded residency window (realises B3 D4's hot binding window; supports `41_H2` DD3)
- INV-11 · refined: per-document agreement realised by artifact equality plus the re-insert rule; required views may depend on change kind with a cap (D3)
- INV-17 · mechanised: the manifest checker plus atomic move semantics

### Conflicts
- CF-G5-1 · `37_G3` §6.4 ("an unchanged-text refresh still gets a new ordinal in the new segment") vs `25_E2` D9 ("G5 updates only the doc→obs map and metadata for them") · resolution: E2 wins via the re-insert rule (D2); G3's own §1.1 delta sizing already excludes carried documents.
- CF-G5-2 · `13_B2` D8 (rows + rebuild) vs `14_B3` D6 (segments) · resolution: segments (D8); B2 D8 and REQ-B2-13 amended; rebuild kept as an audit and fallback.
- CF-G5-3 · `13_B2` `repl_bytes_per_day` uses `index_bytes_per_doc_avg` (2,356 B, served-share weighted), but churn is T0-heavy: ≈ 3.8 KB of new segment bytes per changed doc · resolution: worksheet delta (below).
- CF-G5-4 · `14_B3` D4's binding text ("the newest release activated on the serving replica") vs fan-out over independently activating replicas · resolution: `41_H2` DD3's replica-set rule, fed by the directory (D6); B3 text to be clarified at X2.

### Open questions
- OQ-G5-1 · G1 assumptions A-G1-1…5 (exact pruning, global statistics, shared ordinals, `lexical` column input) · G1, X2
- OQ-G5-2 · share of cosmetic refreshes with unchanged segment-view keys · K2, E2, D1
- OQ-G5-3 · `t_verified` for Search's `maxAgeHours` test · B1, H5, X2 (§Q candidate, low stakes)
- OQ-G5-4 · binding below h_min · H2, X2
- OQ-G5-5 · EU pins with home-only Snapshot · B1, X2
- Resolved here: OQ-070 (D3), OQ-066 cost part (D7), OQ-G3-5 (D3), OQ-G3-7 (D8), OQ-G3-9 (D9), Y2 §9.3 R2 / Q-38 C2 (D8), RK-043 sizing (D7). OQ-003 and OQ-004 remain open (lens only).

### Risks
- RK-G5-1 (new) · RAM headroom contention among merges, the hot window and structural staging · medium / high · merge admission, the headroom rule, FD-13 alarms.
- RK-G5-2 (new) · write amplification above 6× doubles transfer and segment-store cost · medium / low · measure; tune `deletesPctAllowed`-like thresholds.
- RK-G5-3 (new) · compaction backlog in a link-constrained region raises segment counts and per-query cost · low / medium · variant (c) switch-over.
- RK-G5-4 (new) · a stats-generation bias for surging terms (≤ 1 day) · medium / low · early rotation trigger; QC-07 slice.
- RK-B3-01 · mitigated (pins on object storage; D7). RK-043 · mitigated (≈ 90 MB/day/region of manifests).

### Design inputs (worksheet deltas via REQ-B2-02 / REQ-B2-16)
- New rows: `release_delta_s` = 60 (B3 N4); `hot_window_s` = 900; `pin_retention_days` = 7; `seg_write_amp` = 5 (range 4–6, E5); `inversion_us_per_posting` = 1 (E5, G1 measures); `objstore_node_gbps` = 24 (≈ 3 GB/s, E5); `local_nvme_gbps` = 80 (≈ 10 GB/s, E5); `seg_max_frac_shard_ram` = 0.05; `seg_max_ordinals` = 2²⁸; `merge_ram_frac` = 0.10; `t_lag_releases` = 3; `h_min` = 2 (from `41_H2`); `builder_vcpu` = 880; `t0_update_vector_cap_s` = 1,800.
- New derived rows: `new_segment_bytes_per_day` (≈ 6.8 TB; formula per tier from upserts × bytes per doc), `segment_bytes_written_per_day` (× `seg_write_amp`), `repl_segment_bytes_per_day`, `cost_repl_segments`, `segment_store_bytes_region` (live image + `pin_retention_days` × written/day), `cost_segment_store`, `manifest_bytes_per_day`.
- Changed rows: `repl_amplification` replaced by explicit segment transport (CF-G5-2/3); `result_cache_ttl_s` untouched (H2's concern).
- To H2: consume CT-G5-03; h_min fallback (OQ-G5-4); pins beyond 15 min go to CT-G5-07.
- To H1: CT-G5-05/06 for lite tier routing (RK-B2-6).
- To G1: A-G1-1…5; the stats-overlay size per shard; vocabulary measurements for CT-G5-06.
- To G3: CF-G5-1 (carry-forward is overlay-only); segment caps (D9) replace the monolithic base step.
- To D3: move budgets enforced by the checker; the manifest carries `selection{…}`; exposure counts per tier for `DocUtilityAggregate`.
- To E5: purge substitutes for retained segments; migration-window component rollback.
- To K1: structural-release gate evidence; golden-set rank correlation for stats rotations; pin-pool replays for eval.
- To K2: the REQ-G5-28 metrics; FD-1…FD-14 drills.
