# 59_X2 — Cluster `dataflow-index-publication`: processing, derivation dataflow and web-index publication

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X2, cluster 2 of 9 (`docs/research/_meta/X2_plan.md` §3.2)
**Researched:** 2026-11-30
**Author:** X2 cluster worker (Opus 5.5, fresh context)
**Depends on notes:**
- syntheses: `Y2` (HLD v1 §4.1, §6.2), `Y4` §9.3, `Y5` §9.3, `Y7` §9.3, `Y9` §9.4;
- walkthroughs: `58_X1` (Verdict, §2 F3–F8, §3.3–§3.4, §4) and `58_X1_walkthroughs/X1a` (X1a-G-2…G-6);
- consistency and contracts: `14_B3` D1; `11_B1` D9;
- acquisition: `15_C1` §3, §5, N2–N3; `16_C2` D4;
- document processing: `21_D1` §5, D3; `22_D2` §7.1; `23_D3` §6, §7.1–§7.4;
- data platform: `24_E1` §3, D3, D6, D7; `25_E2` §0, §3, D4, D9, D10; `26_E3` D10; `27_E4` §0, §2, D6–D8;
- indexing: `35_G1` §1.4–§1.5, D6, D8–D10; `36_G2` D9; `37_G3` D8, D11, OQ-G3-2; `38_G4` D1–D8; `39_G5` §1.2–§1.4, §6.1, D2, D3, D7–D10;
- consumers: `42_H3` D3; `48_I3` (CT-I3-9, D12); `52_K1` D2, D7;
- registers: conflicts, open questions, contracts, invariants, design inputs, glossary;
- ledger §Q (Q-1…Q-41).

**Confidence overall:** medium-high. Every item has a decision grounded in note text. The numbers are E5 arithmetic on worksheet and note values. Two operator defaults (OQ-334, OQ-317) and the measured constants remain.

**Evidence class:** E5 (our analysis over the notes, syntheses and registers above; no new external facts). **Retrieved:** 2026-11-30T06:44:51Z (register and note snapshot read in this session).
**Rulings applied:**
- Q-38: HLD v1 is the frozen frame, amended here only through ADRs.
- Q-39(c), applied as ADR-014.
- Q-41(c): worksheet values lead until ADR-054 regenerates them, so every number change here is a DI delta.
- Q-7: technologies only as roles. CF-032's technology choice goes to X3.
- Q-37: no local absolute paths.
- Q-25 / Q-26: G2 is non-blocking, so the two operator items carry working defaults.

**Outputs:**
- `docs/adr/ADR-008-doc-key-norm-url-public-id.md`
- `docs/adr/ADR-009-materiality-vocabulary.md`
- `docs/adr/ADR-010-streaming-lane-topology.md`
- `docs/adr/ADR-011-derivation-propagation-control.md`
- `docs/adr/ADR-012-document-processing-interfaces.md`
- `docs/adr/ADR-013-shard-view-formats-query-statistics.md`
- `docs/adr/ADR-014-t2-tier-budget-dense-recall-floor.md`
- `docs/adr/ADR-015-release-lineage.md`

All are Status: Proposed, Ticket: X2.

---

## 0. What this cluster decided, in order

1. **Identity first (ADR-008).**
   - `doc_key` is the immutable `url_key` of each *member* document. A cluster is named by `canonical_doc_key`, and `cluster_id@gen` is only a per-release collapse key.
   - `canonical_url` is renamed `norm_url`.
   - The public `id` is the URL of the `doc_key` that represents the cluster *in that response*: the canonical by default, or a secondary when filters or removal scope exclude the canonical.
   - Walk d's takedown fan-out, INV-17, INV-116 and ADR-049 now key on one definition (58_X1 F4).
2. **Vocabulary second (ADR-009).**
   - One D1-owned `ChangeClass@v` defines identical / cosmetic / material per projection, against a named reference (`prev` or `source`).
   - A single consumer map sets each trigger. Embeddings fire on *material*; claims and FC-1 on any claim-projection change; lexical through G1's gate; `t_mod` and stickiness on *material*.
   - Every payload-bearing observation appends a docs row version, and pointer observations never do. ADR-031 and ADR-051 consume this.
3. **The streaming lane (ADR-010).**
   - D3's verdict is a streaming step that gates G-EMB (reading (a)).
   - The L1i budget gets one line per hop: select 10 s, activate 30 s, reserve 60 s.
   - `docs.outlinks → C1` becomes a keyed feed with an effect key and a pressure rule.
   - D3 owns the link graph.
4. **Control (ADR-011).**
   - One binding-state vocabulary.
   - Backpressure follows AIMD: multiplicative decrease, additive increase.
   - Required and optional views are set per tier, with the T0-update vector required up to 30 min and a fresh-lane exception.
   - Cursor roots are capped at 72 h for a registered set of consumers.
   - The substrate is drawn as the E2 DAG, with one control layer and one planner path.
5. **Formats in one pass (ADR-013).**
   - Sort-key ordinals.
   - G1 owns the lead rule.
   - T2 page summaries.
   - Term weights are shipped by the broker, so shards hold no statistics table.
   - C1 CC on T0+T1 only.
   - G4's count kinds and inline tags, accepted on G3's behalf.
   - Exact selectivity statistics.
6. **Q-39(c) (ADR-014).**
   - T2 R_idx@100 ≥ 0.90, guarded by a K1 T2-served stratum on M-class releases.
   - Replicas, or the early D11 switch, only after a regression.
   - One T2 RAM tally: ≈ 703.7 of 717 GiB, alarm at 99%.
   - The CPU line split, and NVMe reads at 250 per shard-query.
7. **Release lineage (ADR-015).**
   - A carried view key is its source key.
   - INV-11 admits recorded carries.
   - A tiered, capped compaction base.
   - **CT-268's producer is G5**, and the stamps are never reset.
   - Pins come from the segment store.
   - Segments are replicated to regions.
   - The HLD v2 G components are drawn in.

---

## 1. Disposition table (every item: 67)

Decision key:
- **(a)** resolved by one of this cluster's ADRs;
- **(b)** already resolved by a note decision or a §Q ruling;
- **(c)** deferred to a named spec Part (used for no item here);
- **(d)** needs the operator at G2, with the recommended default given.

The disposition verbs are those of `X2_plan.md` §0.

| # | Item | Kind | Decision | Disposition | ADR / citation | What was decided |
|---|---|---|---|---|---|---|
| 1 | X1-G-07 | X1 gap | (a) | amend `14_B3` D1 | ADR-008 | One `doc_key` per member document, immutable. Register alias CF-210 |
| 2 | CF-210 | CF | (a) | amend | ADR-008 | Alias of X1-G-07: the per-member reading is ratified |
| 3 | CF-051 | CF | (a) | amend (rename) | ADR-008 | `canonical_url` → `norm_url`. "Canonical" is reserved for D3's election |
| 4 | CF-074 | CF | (a) | adopt + amend `11_B1` D9 | ADR-008 | `id` = URL of the representing `doc_key`. Three-part stability promise (also updates OQ-115) |
| 5 | Y4-N2 | synthesis | (a) | adopt `23_D3` D2 + one consumer map | ADR-009 | D1-owned `ChangeClass@v`. REQ-D3-05 and REQ-D2-11 amended |
| 6 | Y5-X6 | synthesis | (a) | amend `25_E2` D9, `24_E1` D6(6), REQ-E1-19; DI delta | ADR-009 | Payload-bearing ⇒ row version; pointer ⇒ scalar touch; touch rows split |
| 7 | Y4-N7 | synthesis | (a) | DI delta | ADR-009 (DI-243) | HLD v2 processing = 70,602/s mean (91,752/s peak) |
| 8 | CF-081 | CF | (a) | DI delta | ADR-009 (DI-243, DI-244) | `stage_parse_per_s` = 70,602/s. `ke_docs_per_day` over claim-projection changes |
| 9 | X1-G-04 | X1 gap | (a) | adopt reading (a); amend `25_E2` §3, `27_E4` D6 | ADR-010 | Streaming `selection` gates `doc_vec`; `selection_refine` at gen+1. Alias CF-209 |
| 10 | CF-209 | CF | (a) | adopt | ADR-010 | Alias of X1-G-04 |
| 11 | X1-G-05 | X1 gap | (a) | adopt (new edge-register row) | ADR-010 | `docs.outlinks → C1` keyed feed: V-class, effect key, 7-day retention, buffered under RED. Alias OQ-394 |
| 12 | OQ-077 | OQ | (a) | ratify `23_D3` (CT-082 annotation) | ADR-010 | D3 owns the link graph. E1 stores the `outlinks` column. C1 keeps no graph |
| 13 | Y4-N8 | synthesis | (a) | DI delta | ADR-010 (DI-234, DI-486) | `bud_l1_select` = 10 s, from the reserve |
| 14 | CF-085 | CF | (a) | adopt `27_E4` D6 split; DI delta | ADR-010 (DI-258) | Observation commit in `bud_l1_queue`. `bud_l1_commit` = G-EMB commit + completion + cut wait |
| 15 | CF-225 | CF | (a) | adopt | ADR-010 | Alias of X1-G-37 |
| 16 | X1-G-37 | X1 gap | (a) | adopt E4 split; restate REQ-G5-04 | ADR-010 | `bud_l1_activate` = 30 s. One activation hop p50 = 20 s (≤ 10 s per replica) |
| 17 | CF-086 | CF | (a) | amend (unit) | ADR-010 | ≈ 9.1×10⁴ rows/s in ≈ 64 shard-commits/s, ≈ 1,418 rows each. HLD v2 text |
| 18 | CF-082 | CF | (a) | amend (rename D1 field) + adopt `25_E2` D4 mapping | ADR-011 | `materialization` → `extraction_outcome`. Binding states are E2's only |
| 19 | CF-088 | CF | (a) | adopt `27_E4` D7 | ADR-011 | AIMD: ×0.5 per 5 min at RED, +10% per 5 min after GREEN ≥ 10 min |
| 20 | CF-089 | CF | (a) | adopt hold-then-degrade with `39_G5` D3; amend `14_B3` D6 | ADR-011 | H = 90 s for optional views. T0 update vector required ≤ 30 min. Fresh degrades at H |
| 21 | Y5-X5 | synthesis | (a) | adopt | ADR-011 | GPU pressure is on L1i only for non-fresh T0 updates, ≤ 30 min. DI-264 holds |
| 22 | Y7-X9 | synthesis | (a) | amend REQ-G3-14; fix OQ-070's pointer | ADR-011 | Vector requirement is per tier and change kind |
| 23 | Y5-X13 | synthesis | (a) | adopt cap + registered set; DI delta via OQ-153 | ADR-011 | Roots ≤ 72 h for G5, C1 intake, resync and eval only. 6 h alarm |
| 24 | Y5-X9 | synthesis | (a) | amend HLD v1 §4.1 drawing | ADR-011 | Substrate drawn as the E2 DAG with node kinds and stage groups |
| 25 | CF-032 | CF | (a) | adopt shape; technology → X3 | ADR-011 | One control layer, one planner code path, one substrate. Executor products are X3's |
| 26 | Y4-N4 | synthesis | (a) | adopt field ownership | ADR-012 | C1 discovery facts; D2 document-derived host features; D3 quality. Key `host_key` |
| 27 | Y4-N9 | synthesis | (a) | adopt | ADR-012 | D2 interprets hreflang (`hreflang_alternates[]`). No election use at C0. D3 consumes CT-118 |
| 28 | OQ-126 | OQ | (a) | close against folded notes | ADR-012 | Closed against `22_D2` D7, `16_C2`, `19_C5` challenge triage, `39_G5` P1 verdict reads |
| 29 | Y4-N5 | synthesis | (a) | DI delta | ADR-012 (DI-225) | `doc_meta_bytes` is its own line. Record ≈ 4.3 KB/doc at planning values |
| 30 | CF-071 | CF | (a) | DI delta (sensitivity band) + v0 measurement | ADR-012; REQ-D1-22 | 6 KB leads. Band to ≈ 5.7 KB/doc (≈ 570 TB/region) |
| 31 | CF-075 | CF | (a) | DI delta | ADR-012 (DI-225, DI-234) | `d2_cpu_ms` 3 + `select_cpu_ms` 2 = 5 ms |
| 32 | CF-076 | CF | (a) | DI delta + amend HLD KV line | ADR-012 (DI-234) | 20 Simhash tables, ≈ 41 TB per copy × 2. KV state ≈ 112 TB per copy |
| 33 | CF-171 | CF | (a) | adopt `38_G4` D1; amend `37_G3` §3, `39_G5` §3, §6.1 | ADR-013 | URL sort-key ordinals in every segment. k-way compaction |
| 34 | Y7-X1 | synthesis | (a) | adopt | ADR-013 | Same as CF-171, and G5 is added to the amended set |
| 35 | CF-163 | CF | (a) | adopt `35_G1` D10 | ADR-013 | G1 owns L over `must` terms (¼ rule; T2 cap 5×10⁴). Upper bounds are safe |
| 36 | Y7-X5 | synthesis | (a) | adopt | ADR-013 | Name harmonised to block-max MaxScore |
| 37 | CF-164 | CF | (a) | adopt `35_G1` D6 | ADR-013 | T2 page summaries ≈ 2.6 B/doc. Term filters off until measured |
| 38 | Y7-X4 | synthesis | (a) | adopt | ADR-013 | G4 per-page interval skipping in T2 (DI-416) |
| 39 | CF-160 | CF | (a) | adopt `35_G1` D9; amend CT-329 | ADR-013 | Broker ships w_t + `stats_gen`. Shards hold scalars only |
| 40 | Y7-X3 | synthesis | (a) | adopt | ADR-013 | CT-329's consumers become the stats service, H1, H2, K1 |
| 41 | CF-161 | CF | (a) | adopt | ADR-013 | C1 CC completes on T0+T1 only. T2 returns a flagged bound and fuses by RRF |
| 42 | Y7-X20 | synthesis | (a) | adopt | ADR-013 | No completion reads added to T2 IOPS at C1 |
| 43 | CF-172 | CF | (a) | adopt `38_G4` D4 | ADR-013 | Count `{value, kind}`, never below m. G3's switch unchanged |
| 44 | CF-174 | CF | (a) | adopt `38_G4` D5 | ADR-013 | Inline 4 B tags. Deletion test after stage A (REQ-G4-10) |
| 45 | Y7-X6 | synthesis | (a) | adopt; amend REQ-G3-28 | ADR-013 | Interval-range checks replace host-bucket summaries (DI-438) |
| 46 | OQ-336 | OQ | (a) | close (G3 acceptance recorded) | ADR-013 | G3 accepts G4 D1, D4, D5 and the post-stage-A test |
| 47 | CF-173 | CF | (a) | adopt `38_G4` D7 | ADR-013 | Exact heavy hosts + deterministic tail bound. No count-min |
| 48 | Y7-X22 | synthesis | (a) | adopt; amend `40_H1` D5 | ADR-013 | CT-319 realises CT-220 |
| 49 | OQ-334 | OQ (q-candidate) | **(d)** | record working default; fidelity probe | ADR-013 §8 | **Default:** bare host ⇒ host + `www.`; `*.d` ⇒ subdomains + apex; byte-prefix path; policy-versioned, no rebuild. Probe ≤ $0.03 under a Q-12 grant |
| 50 | OQ-317 | OQ (q-candidate) | **(d)** | record working default | ADR-013 §9 | **Default:** UAX #29 at C0 with per-script recall flagged; dictionary segmentation at C1 as an analyser upgrade |
| 51 | Q-39c | §Q | (a) | apply ruling | ADR-014 | T2 floor 0.90. K1 T2-served stratum on M-class releases. Remedy ladder |
| 52 | Y7-X10 | synthesis | (a) | adopt one tally; DI delta | ADR-014 | ≈ 703.7 of 717 GiB used. Alarm at 99%. A new per-document line needs a node delta |
| 53 | Y7-X11 | synthesis | (a) | adopt CPU split; DI delta | ADR-014 | Lexical 8/5/6 ms. Filter and vector lines. Sized on the binding line |
| 54 | CF-162 | CF | (a) | DI delta | ADR-014 (DI-407) | 250 reads per shard-query (range 100–600) |
| 55 | Y7-X7 | synthesis | (a) | DI delta; HLD v2 number | ADR-014 | IOPS ≈ 19% at peak (≤ 42%). No fleet change |
| 56 | OQ-061 | OQ (q-candidate) | (b) | close against §Q | **Q-38** ("T2 postings on NVMe"); residual guard recorded in ADR-014 §7 | The lite p99 is guarded by `41_H2`'s lite T2 policy and `35_G1` D6's failure path |
| 57 | CF-159 | CF | (a) | adopt the gate as the lexical key; DI delta | ADR-015 | ≈ 11.3 TB/day new segment bytes (band 9.8–12.9). ≈ $27–41k/month per secondary |
| 58 | Y7-X2 | synthesis | (a) | adopt; amend REQ-G3-14 | ADR-015 | Carried view key = source key. No code copy on a carry |
| 59 | CF-165 | CF | (a) | amend INV-11 | ADR-015 | One carry refinement covering `CARRIED` and `carry_forward_of` |
| 60 | Y7-X15 | synthesis | (a) | amend INV-11 | ADR-015 | Same text. The secondary's canonical vector is recorded as a carry |
| 61 | Y7-X14 | synthesis | (a) | adopt `39_G5` D9; amend REQ-G3-15 | ADR-015 | Tiered, capped base (≤ 5% shard RAM, ≤ 2²⁸ ordinals) |
| 62 | CF-141 | CF | (a) | assign producer | ADR-015 | CT-268 producer G5, encoding G4. Stamps never reset |
| 63 | Y9-X13 | synthesis | (a) | assign producer | ADR-015 | Monitors' windows get the release-clock stamp |
| 64 | OQ-277 | OQ | (a) | assign producer | ADR-015 | Same as CF-141 |
| 65 | CF-047 | CF | (a) | adopt `39_G5` D7 | ADR-015 | Pins from the segment store (≈ $4–6k/month per region). Class sizes (OQ-066) → frame-capacity-cost |
| 66 | Y7-X12 | synthesis | (a) | amend HLD v1 §4.1 (v2 drawing) | ADR-015 | Segment store, CT-327, CT-331, CT-304, CT-330, CT-328, CT-356 inside existing boxes |
| 67 | Y7-X8 | synthesis | (a) | adopt `39_G5` D8; amend `13_B2` D8 / REQ-B2-13 | ADR-015 | Replicate segments. HLD v2 Regions row restated |

**Counts:** (a) 64 · (b) 1 · (c) 0 · (d) 2. Total 67. By source: CF 28 · OQ 7 · X1 4 · synthesis 27 · §Q 1.

### 1.1 Ratify or close (not counted)

| Row | Action | ADR |
|---|---|---|
| CF-072 | INV-2 text ratified: key over immediate input value identities and declared context, never `obs_id` (`25_E2` D3) | ADR-011 §1 |
| CF-077 | Closure by `35_G1` D8 ratified: lexical follows the reference-based gate | ADR-009 §4 |
| CF-175 | Re-insert rule (`39_G5` D2) ratified, with the carried-key definition | ADR-015 §1 |
| CF-176 | Segment transport (`39_G5` D8) ratified | ADR-015 §6 |
| OQ-235 | Filter-statistics owner and format = CT-319 (G5 publisher, G4 definition) | ADR-013 §7 |
| OQ-246 | Release-global statistics (`35_G1` D9) | ADR-013 §4 |
| OQ-331 | Segment replication with checksums (`39_G5` D8) | ADR-015 §6 |
| OQ-335 | G1 interface assumptions and acceptance of `38_G4` D1 (`35_G1` D10) | ADR-013 §10 |
| OQ-343 | G5's A-G1-1…5 answered by `35_G1`; residuals decided | ADR-013 §10 |
| OQ-327 | Q-39(c) closure: ruled and applied | ADR-014 §1 |

### 1.2 Register rows updated together (aliases and related rows; not items)

**Aliases, per X2 plan §3.2:**
- X1-G-04 = CF-209;
- X1-G-05 = OQ-394;
- X1-G-07 = CF-210;
- X1-G-37 = CF-225.

**Related rows the ADRs touch:**
- OQ-115: id semantics, ADR-008.
- OQ-125: Monitor seen-set aliasing stays with I3; ADR-008 recommends aliasing on `canonical_changed`.
- OQ-070: resolution pointer, ADR-011.
- OQ-148 and OQ-154: H and the AIMD constants, still calibrated by K2.
- OQ-153: root GC pricing, E1/K4.
- OQ-066: pin class sizes, frame-capacity-cost.
- OQ-319: stats-lookup placement default, ADR-013.
- OQ-339: `obs_id` residence lever, ADR-014.
- OQ-314, OQ-315, OQ-344: measurements behind ADR-014 and ADR-015.
- DI-486: adopted.

---

## 2. ADR index

| ADR | Title (short) | Items | Spec Part | Key G2 exposure |
|---|---|---|---|---|
| ADR-008 | One `doc_key`; `norm_url`; public `id` | 4 | III, V, VIII, App. D | none |
| ADR-009 | Materiality vocabulary and consumer map; docs row versions; post-reuse work | 4 | V, VI, App. H | none |
| ADR-010 | Streaming-lane topology: select hop, unowned edges, L1i lines, commit units | 9 | VI, III, IV, App. H | none |
| ADR-011 | Derivation and propagation control | 8 | VI, VIII, III | none |
| ADR-012 | Document-processing interfaces and sizing | 7 | V, IV, App. H | none |
| ADR-013 | Shard view formats and query statistics | 18 | VIII, IX | OQ-334, OQ-317 working defaults |
| ADR-014 | T2 tier budget and recall floor (Q-39(c)) | 6 | VIII, XII, App. H | none (Q-39(c) ruled) |
| ADR-015 | Release lineage | 11 | VIII, III, X, App. H | none |

**Order respected** (X2 plan §4):
- ADR-008 precedes ADR-015's keys and ADR-049's enforcement table.
- ADR-009 precedes ADR-031 and ADR-051.
- ADR-010's reading (a) precedes ADR-017's dual-write sizing (58_X1 F8).

---

## 3. Single-owner interface table (65 contracts)

"Owner row" is the one producer-owner for the contract. Where a builder produces bytes in another row's format, the producer owns the contract, and the format owner is named in the interface column.

Every row remains `proposed` in the register lifecycle. The status column records what X2 did:
- **reconciled**: confirmed with no change;
- **amended (ADR)**: changed by the ADR named;
- **assigned (ADR)**: a producer was given to a contract that had none;
- **superseded**: replaced by another contract.

| CT | Interface | Producer | Consumers | Owner row | Status |
|---|---|---|---|---|---|
| CT-023 | `ReleasePublished(release_id, generation, epoch, input_cut, handles, versions, readiness)` event (web instance) | G5 publisher | serving replicas (via CT-153 relay) | G5 (the KE instance belongs to F5) | reconciled; realised by CT-066 + CT-153 |
| CT-066 | Web release manifest + registry (P1–P7) | G5 publisher | serving replicas, H2, K1, K2, I3 (Monitors), E1 (retention roots) | G5 | amended: ADR-010 (activation hop), ADR-011 (`required_views{insert, update}` per tier, T0 cap, fresh exception), ADR-013 (`sort_key_policy_version`, `stats@gen`), ADR-015 (stamp columns in filter-view readiness; segment transport). `ke_cut` → ADR-026; two generations per view → ADR-016 |
| CT-073 | Change-feed cursor and checkpoint; external token for Agent Monitors `/changes` | E4 (CT-E4-3) | feed consumers (F2, C1 intake, D3/C1 feeds), Agent Monitors | E4 | reconciled; C1 intake added (ADR-010) |
| CT-075 | Replica and region activation report | serving replicas (G5 runtime) | release registry, serving directory CT-327, K2, E4 stamps | G5 | amended (ADR-010: activation hop p50 20 s; ≤ 10 s per replica) |
| CT-109 | `ContentDocument` artifact | D1 | H5, serving, G1, G2, D2, D3, F2 (FC-1), I5, K1, **C1** | D1 | amended (ADR-010: consumer C1 via the outlinks feed; ADR-011: `extraction_outcome`) |
| CT-110 | `TextRendering` | D1 | serving (H5) | D1 | reconciled (H5's render-mode requests stay with serving-runtime) |
| CT-111 | `ContentInsufficiency` signal | D1 | C5, C2, K2 | D1 | reconciled; emitted with `VALID_NULL(client_rendered)` (ADR-011) |
| CT-112 | Extractor definition registry | D1 | control plane, E2, K1 | D1 | amended (ADR-009: carries `ChangeClass@v`; ADR-011: outcome → binding-state mapping) |
| CT-113 | `SpanLocator` | D1 | F2, H5, I1 | D1 | reconciled (offset unit: serving-runtime) |
| CT-114 | Template profile store | D1 | D1, C1 | D1 | reconciled |
| CT-115 | `DocEvidence` | D2 | D2 resolution, K1 | D2 | reconciled |
| CT-116 | `DocMetadata` | D2 | G4, H5, D3, C2, F2 (FC-1), Snapshot | D2 | amended (ADR-012: `hreflang_alternates[]`, `doc_meta_bytes` line; ADR-009: `t_mod.significant` = material) |
| CT-117 | `MentionSet` | D2 | F2, F3, H5 | D2 | reconciled |
| CT-118 | `HostProfile` | D2 | D2, **D3**, C2, K2 | D2 | amended (ADR-012: field ownership, key `host_key`, D3 consumes) |
| CT-120 | Category taxonomy + public mapping | D2 | H1, G4, K1 | D2 | reconciled |
| CT-121 | Metadata definition registry | D2 | control plane, K1, E2 | D2 | reconciled |
| CT-122 | `SelectionVerdict` | D3 | **E2 planner (`doc_vec` predicate)**, G5, C2, H3, K1, K2 | D3 | amended (ADR-010: streaming verdict on the lane; `verdict_gen` gate; refinement at gen+1) |
| CT-123 | `DupCluster` + change feed (`canonical_changed`) | D3 | G5, H3, F4, C2, C1, K1, **I3** (seen-set aliasing) | D3 | amended (ADR-008: per-member `doc_key`, `canonical_doc_key` identity; transport CT-150) |
| CT-124 | `HostQuality` | D3 | C1, C2, C3, F4, H4, K2 | D3 | amended (ADR-012: owns the D3 feedback fields; C1 reads it rather than copying) |
| CT-125 | `TierPlan` | D3 | G5, C2, K4, K1, D3 select (side input) | D3 | reconciled |
| CT-126 | `SafetyLabels` | D3 | G4/G5 filter view, H2 | D3 | reconciled |
| CT-128 | Selection definition registry | D3 | control plane, K1, E2 | D3 | reconciled |
| CT-134 | Derived-column registry + desired-generation register (the DAG) | E2 | planners, E3, G5, FC-1, K1, K2, E5 | E2 | amended (ADR-010: streaming `selection`, `selection_refine`, edge `selection → doc_vec`, outlinks emission node; ADR-011: binding states, per-tier required views). `revoked`/`coupling_class` → ADR-020; robots emission node → ADR-049; dual-maintained slot → ADR-016 |
| CT-135 | Work descriptor | E2 | E3, E4 | E2 | reconciled (priority-class register → ADR-019) |
| CT-136 | Candidate output (row-id-tagged column file + sidecar) | workers (E3 executes) | shard commit authority | E2 | reconciled |
| CT-137 | Binding and fragment summary | E2 | G5, FC-1, E5, K2 | E2 | amended (ADR-011: one state vocabulary) |
| CT-138 | Derivation completion (version ranges + per-view completion) | E2 | G5 P1, FC-1 (CT-068), E1 head advance, K2 | E2 | amended (ADR-011: per-tier required set; hold timer from `t_derive_cpu`) |
| CT-139 | Impact plan | E2 | control plane, budget ledger, K4, E5 | E2 | reconciled (schema unification → ADR-017) |
| CT-140 | Lineage query + run events | E2 | E5, K2, K3, F2/F4, K1 | E2 | amended (ADR-015: carries resolve to their source) |
| CT-149 | Commit announcement (doorbell) | every shard committer | positional consumers | E4 | reconciled (commit units restated, ADR-010) |
| CT-150 | Keyed feed log | owning committer | feed consumers | E4 | amended (ADR-010: `docs.outlinks → C1` feed) |
| CT-151 | Work-queue contract | E4 | E2, E3 | E4 | amended (ADR-010: `select` stage queues per class) |
| CT-152 | Pressure register | E4 | C2, C4, E2, E3, G5, K2 | E4 | amended (ADR-011: AIMD law; ADR-010: `select` stage, b = 10 s) |
| CT-153 | Outbox relay | stores outside the substrate (I4, J1, G5, K3, F5) | consumers | E4 | reconciled |
| CT-154 | Replication stream + replicated cut | home region | read regions; G5, E1, H5 | E4 | reconciled; G5 segment replication uses it (ADR-015) |
| CT-155 | Broadcast table | K3, J1, E3, H1, E2 control tables (E4 transports) | enforcement points | E4 | reconciled (region-originated add stream → ADR-048) |
| CT-156 | Propagation stamps | every hop | K2 | E4 | amended (ADR-010: `t_select`; ADR-011: `t0_cap_expired`) |
| CT-220 | G4 filter statistics (assumed by H1) | G4 | H1 | G4 | **superseded** by CT-319 (ADR-013); OQ-235 closed |
| CT-268 | Release-stamp filter columns (`first_visible_release`, `last_material_release`) | **G5** (values at P2; G4 encoding) | I3 via H2 | **G5** | **assigned** (ADR-015) |
| CT-297 | `AnalyzerDefinition` | G1 | E2, H1/H2, F5, K1 | G1 | reconciled (SEA-script default, ADR-013) |
| CT-298 | `lexical` derived column (G1 definition; E2 executes) | E2 | G5 builders, lexical gate, K1 | G1 | reconciled |
| CT-299 | `LexicalView` segment + readiness (G1 format) | G5 build | replicas, G5 P3/P4, E5 | G5 | amended (ADR-013: sort-key ordinals; T2 page summaries) |
| CT-300 | `LexicalQuery`, inside CT-222 | H2 | shards | H2 | amended (ADR-013: carries w_t and `stats_gen`) |
| CT-301 | `LexicalCandidates` | shard (G1 semantics) | H2/H3 | G1 | reconciled |
| CT-302 | `ScoreOrdinals` (C1 completion) | shard (G1 semantics) | H3 D3 | G1 | amended (ADR-013: exact in T0/T1; flagged bound in T2; CC on T0+T1 at C1) |
| CT-303 | `LexicalGate` | G1 | E2, G5, K2 | G1 | reconciled; ratified as the lexical view key (ADR-015) |
| CT-304 | `TermStatsLookup` | G5 stats build → stats service | H1/H2 | G5 | amended (ADR-013: the only path for term weights; placement default OQ-319) |
| CT-310 | `Codebook` | G3 build | G5 manifest, shard runtime, H2 CoarseProbe, K1 | G3 | reconciled |
| CT-311 | `VectorSegment` + `VectorViewReadiness` (G3 format) | G5 build | replicas, G5 P3/P4, E5, K1 | G5 | amended (ADR-013: sort-key ordinals, inline tags; ADR-015: no code copy on a carry) |
| CT-312 | `DenseSearch` shard RPC | shard (G3 semantics) | H2/H3 | G3 | amended (ADR-013: `FilterSpec` digest, `count.kind`, deletion test after stage A) |
| CT-313 | `CoarseProbe` operator | G3 definition | H2 DAG | G3 | reconciled |
| CT-314 | `AnnRecallReport` (G3 definition) | K1 harness | G5 gate, K2 | K1 | amended (ADR-014: floors per tier; T2-served stratum) |
| CT-315 | `GetVector(doc_key)` | owning shard (G3) | H1/H3 (QC-12) | G3 | reconciled |
| CT-317 | `FilterOrdinalSet` | shard filter compiler (G4) | G3, G1, dedicated indexes | G4 | amended (ADR-013: count kinds accepted by G3) |
| CT-318 | `FilterView` + readiness + `DeadCounts` (G4 format) | G5 build | replicas, G5 P3/P4, K1, E5 | G5 | amended (ADR-013: sort key; ADR-015: stamp columns) |
| CT-319 | `FilterStatistics` (G4 definition) | G5 publisher | H1, K1, K2 | G5 | amended (ADR-013: replaces count-min; realises CT-220) |
| CT-320 | `HostCanonPolicy` | G4 definition | H1, G5, C1 consistency check | G4 | amended (ADR-013: working default pending the OQ-334 probe) |
| CT-325 | `SegmentRef` | G5 builders | segment store, replicas, E5, K1 | G5 | reconciled |
| CT-326 | `ShardMap@gen` | G5 | builders, replicas, H2, D3 | G5 | reconciled |
| CT-327 | Serving directory | G5 | H2, K2 | G5 | reconciled (the activation hop ends when it advances, ADR-010) |
| CT-328 | Compaction plan | G5 | builders, replicas, K2 | G5 | amended (ADR-015: tiered, capped base; k-way sort-key merge) |
| CT-329 | `CollectionStats@gen` (G1 definition) | G5 | stats service (CT-304), H1, H2, K1 | G5 | amended (ADR-013: shards removed as consumers) |
| CT-330 | Tier-routing summary | G5 | H1, H2 | G5 | reconciled (sourced from CT-304; hint semantics → ADR-032) |
| CT-331 | Pin replay service | G5 | H2 | G5 | reconciled; ratified (ADR-015) |
| CT-356 | Release membership change log | G5 | K2, K1, D3, G5 stamp producer | G5 | amended (ADR-015: source of truth for `first_visible_release`) |

**Owner tally:** G5 17 · E4 9 · E2 7 · D1 6 · D2 6 · D3 6 · G1 5 · G3 4 · G4 3 · H2 1 · K1 1 = 65.

**Placed by seam:**
- CT-220: assumed by H1, realised by G4/G5's CT-319.
- CT-268: registered by I3; G5 is the producer.
- CT-356: G5 produces it for K2's dossier.

**Edge-completeness lint** (58_X1 F3): every contract above with both a producer and a consumer maps to one E4 edge-register row, or to an in-process read inside one plane. ADR-010 adds the two rows this cluster was missing.

---

## 4. Invariant table (36 invariants)

"Holds end to end" uses 58_X1 §4, the per-walk lists and the cross-walk matrix, together with this cluster's ADRs:
- **yes:** held on the walks that exercise it, or holds by a named mechanism when no walk traces it;
- **yes with ADR:** holds once the named ADR is applied, or needs a text refinement;
- **no:** does not hold (no invariant in this cluster).

| INV | Holds end to end | Evidence |
|---|---|---|
| INV-2 versioned, idempotent derivation | yes with ADR | Held on all five walks (58_X1 §4 matrix). ADR-011 §1 ratifies the refined key text (CF-072; `25_E2` D3). ADR-010 puts `verdict_gen` inside `doc_vec`'s input identity |
| INV-3 explicit publication | yes with ADR | Held on walks a, b, d. Readiness = per-tier required views output-complete (ADR-011 §3). Walk e risk X1-G-28 → ADR-016 |
| INV-12 monotone, fenced publication | yes with ADR | Held on a, b, d through the fenced coordinator and registry CAS (`39_G5` D2). Walk c wording X1-G-51 → ADR-044; walk e X1-G-29 → ADR-016 |
| INV-13 ordered per-key application | yes | Held on a, b, d. G5 applies versions per `doc_key` in generation order (`39_G5` §6.1). Verdicts apply in `verdict_gen` order, and `selection_refine` emits gen+1 (ADR-010) |
| INV-16 exactly-once effects | yes with ADR | Held on a, b, d, e. Walk c X1-G-41 → ADR-045. The new outlinks edge declares its effect key and position (ADR-010 §5) |
| INV-17 tier exclusivity | yes with ADR | Walk a risk X1-G-07 resolved by ADR-008: each served `doc_key`, secondaries included, is in one tier, checked by the manifest checker (`39_G5`). Walk b risk X1-G-01 (synthetic page tier) → ADR-026 |
| INV-24 no wasted expensive work | yes with ADR | Walk a risk X1-G-04 resolved by ADR-010's rider, "embedding follows admission". Text refinement: "below the consuming column's `ChangeClass` threshold" (ADR-009). Walk d X1-G-17 → ADR-031. Walk b held |
| INV-25 never return on a compressed score alone | yes | Held on e. Stage C rescoring on every returned candidate (`37_G3`; `43_H4` per the register). Ratified as written |
| INV-41 extraction determinism | yes | Held on a (`21_D1` D2, D10). Ratified |
| INV-42 extraction conservation | yes | Held on a. Ratified |
| INV-43 locator stability | yes | Held on a. Ratified |
| INV-44 metadata agreement | yes | Held on a. `38_G4` extends it to served URLs and Snapshot. Ratified |
| INV-45 date stickiness | yes with ADR | Held on a. ADR-009 defines "beyond the materiality threshold" as *material* on the main projection against the observation that set `t_pub` |
| INV-46 conservation of emission | yes with ADR | No walk traces it. ADR-009's consumer map defines a served-field change per consumer. `35_G1` confirms (register) |
| INV-47 last servable copy | yes with ADR | Held on a. Under ADR-008, election is among eligible members with per-member keys, and a suppressed canonical triggers re-election (`23_D3` §7.3) |
| INV-48 reversible selection | yes | Held on a. Verdicts are derived columns with plan ids (`23_D3` D1) |
| INV-49 quota adherence | yes | Held on a (`TierPlan`; manifest checker) |
| INV-53 presence ≠ validity | yes with ADR | Held on a, e. ADR-011 §1 makes E2's states the only binding-state vocabulary (CF-082) |
| INV-54 alignment by identity | yes | Held on a, e (`25_E2` D8) |
| INV-55 keys from immediate inputs | yes | No walk traces it. Mechanism: `25_E2` D3, D11 (determinism class at registration). Ratified |
| INV-56 acyclic derivation | yes with ADR | No walk traces it. ADR-010 splits `selection` and `selection_refine`, so the new edge keeps the DAG acyclic (REQ-E2-02) |
| INV-61 notification is never the authority | yes | Held on a, e (`27_E4` D1) |
| INV-62 dedup horizons cover replay | yes | No walk traces it. Horizon lint REQ-E4-10. The outlinks edge is V-class (a version-keyed merge), not an id registry (ADR-010) |
| INV-63 backpressure never drops accepted work | yes with ADR | Walk a risk X1-G-05 resolved by ADR-010: candidates are buffered in the 7-day feed, and RED sheds fetch admission, never intake. Held on e |
| INV-64 no upstream coupling across stacks or regions | yes with ADR | No walk traces it. FC-1 and replication are decoupled (`27_E4` D7). C1 intake lag never back-pressures G-CPU (ADR-010). Cursor roots are capped (ADR-011 §4) |
| INV-150 rank safety | yes | Held on a (`35_G1` D5). The lead rule accepts upper bounds safely (ADR-013 §2) |
| INV-151 stats-independent bytes | yes | Held on a. Term weights shipped by the broker keep shard bytes independent of statistics (ADR-013 §4) |
| INV-152 one analyser | yes | Held on a (CT-297 in every manifest) |
| INV-153 no hidden new rare term | yes | Held on a and d, "as written: rare terms only; the common-term carry is disclosed" (58_X1 §4 d) |
| INV-155 codebook closure | yes | Held on a, e (manifest checker; `CODEBOOK_MISMATCH`) |
| INV-156 filter exactness | yes with ADR | Held on a. ADR-013 §6 records G3's acceptance of G4 D4/D5: count kinds, and the deletion test after stage A |
| INV-157 deterministic shard response | yes | Held on a, e. Segment replication keeps bytes identical across regions (ADR-015 §6) |
| INV-158 count soundness | yes with ADR | No walk traces it. G3 reads `count.value`, and an upper bound is never below m (ADR-013 §6) |
| INV-159 filter determinism | yes with ADR | No walk traces it. `sort_key_policy_version` is in readiness, and mixed versions are refused (ADR-013 §1) |
| INV-163 overlay closure | yes with ADR | No walk traces it. Delete catch-up runs before an output's first reference, and overlays fold exactly into a tiered base (ADR-015 §3) |
| INV-164 bounded residency window | yes with ADR | Held on a. Pins are outside the window (ADR-015 §5). Walk e risk X1-G-27 (T2 per-replica structural swap) → ADR-016 |

**Counts:** yes 18 · yes with ADR 18 · no 0.

**Text amendments proposed:**
- INV-2: ratified text.
- INV-11 (not in this cluster's set): the carry refinement in ADR-015 §2.
- INV-24: the threshold reference and the admission rider.
- INV-45: the threshold reference.

The candidate invariants INV-25, 41–49, 53–56, 61–64, 150–153, 155–159, 163 and 164 move to ratified (X2).

---

## 5. Cross-cluster hand-offs

| To | What this cluster fixed that the other ADR must use |
|---|---|
| ADR-031 (ke-boundary) | FC-1 emission and F2 extraction key on **any** claim-projection change, cosmetic or material (ADR-009 map). REQ-D3-05 is amended to match |
| ADR-051 (removal-compliance) | Corrections use ADR-009's classes. A stamp that moves on cosmetic changes must be a scalar overlay G4 can filter (ADR-015 §4) |
| ADR-049 (removal-compliance) | One `doc_key` per member, with literal-scope matching on the literal URL (ADR-008). The robots-directive emission node in CT-134 and its edge-register row are reserved for ADR-049 |
| ADR-016, ADR-017 (model-migration) | The embedding line stays 20,668/s under reading (a) (ADR-010), so dual-write sizing inherits it. The T0-update vector cap (ADR-011) also applies at cutover (X1-G-30). INV-164 under structural swaps (X1-G-27) |
| ADR-019 (model-migration) | Priority classes now include the `select` stage (ADR-010) |
| ADR-026 (ke-boundary) | `ke_cut` in CT-066 and the synthetic entity-page tier (INV-17 walk b) |
| serving-runtime (H1, H2, H3; ADR-032 and the fusion ADR) | `40_H1` D5 now reads CT-319. CT-300 carries w_t and `stats_gen`. C1 CC on T0+T1 only (ADR-013 §5). Tier-hint semantics (Y7-X13) → ADR-032 |
| agentic-shell (I3) | CT-268 semantics (never reset). Seen-set aliasing on `canonical_changed` (OQ-125) |
| ADR-054, ADR-055 (frame-capacity-cost) | The DI deltas in Register deltas → Design inputs below |
| ADR-066 (glossary lint) | Terms fixed here: `doc_key`, `norm_url`, `canonical_doc_key`, `cluster_id@gen`, `extraction_outcome`, binding state, `ChangeClass`, byte-identical / identical / cosmetic / material, T2-served stratum, release stamps |

---

## 6. Additional ADRs needed

None. Every item fits ADR-008…ADR-015. The two operator items (OQ-334, OQ-317) are recorded as working defaults inside ADR-013 and listed for G2 below.

---

## Open questions

- **G2 candidates** (working defaults recorded; Q-26 lets drafting proceed):
  - **OQ-334, domain semantics.** The default is in ADR-013 §8. It needs a Q-12 probe (≤ $0.03); batch it with the X2 plan §4 item 7 probe list.
  - **OQ-317, SEA-script segmentation.** UAX #29 at C0, dictionary segmentation at C1 (ADR-013 §9). Low–medium stakes.
- **Measurements that set this cluster's constants:**
  - OQ-314: T2 reads per shard-query;
  - OQ-315 and OQ-344: lexical-gate pass rate and cosmetic share, which set ADR-015's segment volume;
  - OQ-153: cursor-root GC cost;
  - OQ-148: H;
  - OQ-154: AIMD constants;
  - OQ-339: `obs_id` residence, the T2 RAM lever;
  - REQ-D1-22 and REQ-D2-24: content bytes;
  - OQ-G3-4: memory bandwidth.
- **Confirmations owed by other clusters:**
  - H3 confirms CC on T0+T1 at C1 (serving-runtime).
  - I3 adopts seen-set aliasing (OQ-125).
  - ADR-031 and ADR-051 state their predicates in ADR-009's vocabulary.
- **Hedge.** If ADR-031 instead chose *material* for FC-1, X1-G-17 would reopen and walk d's KE correction would fail. This cluster recommends against that.

## Spec requirements emitted

Ids are local to this cluster file (`REQ-X2-DIP-n`); the consolidator may renumber.

1. **REQ-X2-DIP-01 (MUST)** One `doc_key` definition: the member document's `url_key`, immutable. `cluster.canonical_doc_key` is the representative. *Acceptance:* the identity-table lint finds one definition, and a canonical re-election re-keys no `docs` row.
2. **REQ-X2-DIP-02 (MUST)** One D1-owned `ChangeClass@v`, and every consumer cites it with a projection and a reference. *Acceptance:* the registry lint finds no consumer-local materiality threshold.
3. **REQ-X2-DIP-03 (MUST)** Every payload-bearing observation appends a `docs` row version. Pointer observations never do. *Acceptance:* in a replay, row-version appends = payload-bearing observations ± 0.1%.
4. **REQ-X2-DIP-04 (MUST)** G-EMB embeds only rows admitted at the current `verdict_gen` (as REQ-X1a-02). *Acceptance:* embedded docs/s = admitted ∧ material ± 1% in a replay.
5. **REQ-X2-DIP-05 (MUST)** The L1i allocation puts each hop in exactly one `bud_l1_*` line, summing to 300 s. *Acceptance:* the worksheet sum, and K2 component metrics per line.
6. **REQ-X2-DIP-06 (MUST)** `docs.outlinks → C1` is an edge-register row with transport, class, effect key, position, retention ≥ 7 days and a pressure rule (as REQ-X1a-03). *Acceptance:* a replayed batch has no second effect, and under RED no accepted candidate is lost.
7. **REQ-X2-DIP-07 (MUST)** Required views follow ADR-011 §3 per tier: the T0-update vector is required up to 1,800 s, and fresh degrades at H. *Acceptance:* in a GPU-outage drill, T0 non-fresh updates stay one version stale for ≤ 30 min with no dense dip, and L1i[fresh] p99 ≤ 300 s.
8. **REQ-X2-DIP-08 (MUST)** Admission controllers decrease multiplicatively and increase additively, with hysteresis. *Acceptance:* the stall drill drains in ≤ 1.5 T with discovery shed.
9. **REQ-X2-DIP-09 (MUST)** Each host-record field has one owner table, keyed by `host_key`. *Acceptance:* a schema lint finds no field in two tables.
10. **REQ-X2-DIP-10 (MUST)** All views of a segment share URL sort-key ordinals under one `sort_key_policy_version`. *Acceptance:* the manifest checker refuses mixed versions.
11. **REQ-X2-DIP-11 (MUST)** Shards hold no term-statistics table. Term weights and `stats_gen` travel with the query. *Acceptance:* shard RAM inventory, and a `stats_gen` mismatch returns `BAD_QUERY`.
12. **REQ-X2-DIP-12 (MUST)** T2 dense R_idx@100 ≥ 0.90. Every M-class release touching a T2-served view passes the T2-served stratum. Replicas or the D11 switch only follow a recorded regression. *Acceptance:* the gate record names the stratum, and the remedy ADR cites the failing report.
13. **REQ-X2-DIP-13 (MUST)** One T2 per-node RAM block in the worksheet, alarming at 99% of usable. A new per-document line carries a node delta. *Acceptance:* `capacity.py` reproduces ADR-014 §4.
14. **REQ-X2-DIP-14 (MUST)** A carried view presents its source key. INV-11 admits recorded carries only. *Acceptance:* the per-document agreement checker passes on a replay with carries, and lineage resolves every carry to its source.
15. **REQ-X2-DIP-15 (MUST)** CT-268 stamps are produced by G5 and never reset. *Acceptance:* a space-switch drill and a tier-move drill create no new `first_visible_release` values.

## Register deltas

- **Conflicts** (status → "resolved by ADR-NNN (Proposed, X2)"):
  - ADR-008: CF-051, CF-074, CF-210;
  - ADR-009: CF-081;
  - ADR-010: CF-085, CF-086, CF-209, CF-225;
  - ADR-011: CF-082, CF-088, CF-089, CF-032 (shape; technology → X3);
  - ADR-012: CF-071 (planning band; measured at v0), CF-075, CF-076;
  - ADR-013: CF-160, CF-161, CF-163, CF-164, CF-171, CF-172, CF-173, CF-174;
  - ADR-014: CF-162;
  - ADR-015: CF-047, CF-141, CF-159, CF-165.
  - Ratified: CF-072, CF-077, CF-175, CF-176.
- **Open questions:**
  - Resolved: OQ-077 (ADR-010), OQ-126 (ADR-012), OQ-277 (ADR-015), OQ-336 (ADR-013), OQ-394 (ADR-010).
  - OQ-061: closed against Q-38, with the guard in ADR-014.
  - OQ-334, OQ-317: working default recorded in ADR-013; G2 candidate.
  - Ratified: OQ-235, OQ-246, OQ-331, OQ-335, OQ-343, OQ-327.
  - OQ-115: answered by ADR-008.
  - OQ-070: resolution pointer → `39_G5` D3 as amended by ADR-011.
- **Contracts:** the §3 status column, row by row:
  - CT-268 producer = G5;
  - CT-220 superseded by CT-319;
  - CT-329's consumers changed;
  - CT-109 adds consumer C1;
  - CT-077 transport = E4 for the `link` and `link_rendered` source classes.
- **Invariants:**
  - INV-2 ratified text (ADR-011).
  - INV-11 carry refinement (ADR-015 §2).
  - INV-24 text refined, with the "embedding follows admission" rider (ADR-009, ADR-010).
  - INV-45 threshold reference (ADR-009).
  - Candidates → ratified (X2): INV-25, 41–49, 53–56, 61–64, 150–153, 155–159, 163, 164.
- **Glossary:**
  - `doc_key`: one reading (retire the "two readings" row);
  - `norm_url`: accepted;
  - `canonical_doc_key`;
  - `cluster_id@gen`: derived, unstable;
  - `extraction_outcome`;
  - binding state: E2's set only;
  - `ChangeClass@v`, byte-identical, identical, cosmetic, material, `ref = prev` / `ref = source`;
  - `selection_refine`;
  - `bud_l1_select`, `bud_l1_activate`;
  - `t0_update_vector_cap_s`;
  - T2-served stratum;
  - `first_visible_release`, `last_material_release`: never reset.
- **Design inputs** (DI deltas to ADR-054 / ADR-055; E5 unless measured):
  - ADR-009:
    - DI-243 and DI-244 adopted;
    - `stage_index_touch_per_s` split into `stage_scalar_touch_per_s` and `stage_docobs_overlay_per_s`;
    - content-store write rate ≈ 247 MB/s at home and ≈ 166 MB/s per read region (`24_E1` D7's ≈ 72 MB/s).
  - ADR-010:
    - DI-234's `bud_l1_select` = 10 s;
    - DI-258 `bud_l1_activate` = 30 s;
    - `bud_l1_reserve` = 60 s;
    - DI-486 adopted;
    - `obs_shard_commits_per_s` ≈ 64 per table.
  - ADR-012:
    - DI-225 `d2_cpu_ms` = 3 and `doc_meta_bytes` = 500 as its own line;
    - `select_cpu_ms` = 2;
    - content record formula ≈ 4.3 KB/doc (band to ≈ 5.7);
    - `simhash_tables` = 20, ≈ 41 TB per copy × 2;
    - KV state ≈ 112 TB per copy.
  - ADR-014:
    - DI-407 reads = 250, `ssd_iops_util_t2` ≈ 19%;
    - DI-408 `ram_per_doc_t2` ≈ 235;
    - the T2 RAM block, alarm at 99%;
    - CPU lines lexical / vector / filter per tier.
  - ADR-015:
    - segment bytes ≈ 11.3 TB/day new, 45–68 TB/day written per copy (band 39–77);
    - transfer ≈ $27–41k/month per secondary.
  - ADR-011: cursor-root GC (OQ-153), to price.
  - DI-446's `t0_update_vector_cap_s` = 1,800 adopted.
- **Risks:**
  - RK-209 (T2 RAM) is mitigated by ADR-014's admission rule.
  - New candidate: "content-store churn about 3.4× the `24_E1` D7 write rate" (ADR-009; low impact; E1/K4).
