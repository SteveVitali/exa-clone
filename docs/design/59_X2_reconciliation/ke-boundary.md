# 59_X2 — Cluster `ke-boundary`: KE boundary (inbound feeds, KE query serving and the KE → web seam)

**Stream:** X (cross-stream convergence) · **Ledger row:** X2, cluster 5 of 9 (`docs/research/_meta/X2_plan.md` §3.5)
**Reconciled:** 2026-11-30 · **Author:** X2 cluster worker `ke-boundary` (Opus 5.5, fresh context)
**Depends on notes:** `14_B3` (D4, D9, D10, D11), `33_F5`, `29_F1`, `30_F2`, `31_F3`, `32_F4`, `25_E2`, `27_E4`, `23_D3`, `21_D1`, `44_H5`, `48_I3`, `53_K2`, `11_B1`, `58_X1` and its walk files X1a, X1b, X1d, X1e; syntheses `Y2`, `Y6`, `Y7`, `Y9`; registers (conflicts, open questions, contracts, invariants, design inputs); worksheet output `docs/design/capacity/capacity_output.md`; sibling ADRs ADR-009, ADR-022, ADR-038, ADR-044, ADR-049 and ADR-054, read for consistency
**Confidence overall:** high for the dispositions and ownership, because every item had a recommended resolution in its note and none contradicts a ruled HD or §Q. Medium for the warm-tier and renderer numbers, which are E5 arithmetic on worksheet rows with PROPOSED targets.
**Evidence class:** E5 (our analysis over the notes and registers named above; no new external facts). **Retrieved:** 2026-11-30T06:41:13Z (register snapshot read in this session).

**Rulings applied:**
- Q-38: HLD v1 is the frozen frame; changes are recorded as HLD v2 amendments.
- Q-39(d), applied as ADR-030.
- Q-41(c): worksheet values lead, and every number goes to ADR-054 as a DI delta.
- Q-41(f)(2): the region-loss working default (ADR-056), used by ADR-028 (g).
- Q-25 and Q-26: G2 is non-blocking, so Q-E is recorded on its working default.
- Q-7: roles and node classes only, no products.
- Q-37: public-readiness (repository-relative paths only).

## 1. ADRs written

| ADR | Title | Items | Spec Part |
|---|---|---|---|
| [ADR-026](../../adr/ADR-026-entity-page-renderer.md) | Entity-page renderer: owner, the `EntityPageRender` contract, `ke_cut` progress rows and paced re-render backfills | 5 | VIII; III; VII |
| [ADR-027](../../adr/ADR-027-ke-items-in-web-results.md) | KE items in web results: link roles, the band-0 observation, a KE statement item in the ContextPack, an attribute detector on `auto` | 6 | IX; VII; X; III |
| [ADR-028](../../adr/ADR-028-ke-read-semantics-for-consumers.md) | KE read semantics for consumers: `K = (ts, D)`, `K_floor`, HLD KE wording, redirect closure, suppressed supports, closure postings, home loss, namespace, I3's use of F4/F5 | 12 | VII; III; I; X |
| [ADR-029](../../adr/ADR-029-dispute-rendering-in-compat.md) | Dispute rendering in `compat` (Y6 Q-E): omit unless it leans | 3 | VII; I; IX |
| [ADR-030](../../adr/ADR-030-ke-hot-set-partitioning-and-warm-tier.md) | KE hot set, partitioning and the warm tier (applies Q-39(d)) | 6 | VII; II; IX |
| [ADR-031](../../adr/ADR-031-fc1-inbound-contract.md) | FC-1 inbound contract: emission predicate, re-observation witnesses, D1 side inputs, vendor acceptance, cursor retention | 6 | VI; VII; V |

**Order kept** (X2 plan §4):
- ADR-026 is written first: it is the blocker, and it requires per-field `support_sources` before ADR-049 and ADR-027 consume them.
- ADR-031 consumes ADR-009's consumer map; its FC-1 row is ADR-009's "claim extraction and FC-1 emission" row.
- Every number goes to ADR-054.

## 2. Disposition table (38 items)

Decision classes:
- **(a)** resolved by one of this cluster's ADRs;
- **(b)** already resolved by a note decision or a §Q ruling;
- **(c)** deferred to a named spec Part;
- **(d)** needs the operator at G2.

The vocabulary follows X2 plan §0.

| # | Item | Kind (source) | Class | ADR / citation | Disposition | Decision in one line |
|---|---|---|---|---|---|---|
| 1 | **X1-G-01** | gap, blocker (58_X1; X1b-G-1) | (a) | ADR-026 §1–§11 | adopt + amend `14_B3` D9 and `Y2` §4.1 | G5 owns the renderer. One contract, `EntityPageRender` + `RenderProgress` (provisional CT-X2-KB-01), carries per-field `support_sources`, licence decisions, attribution, spans and `render_deny_epoch`. The synthetic observation has `source_class = ke` (INV-1 applies). D3 gives one tier; the population goes to ADR-054 (DI-481) |
| 2 | OQ-392 | open question (alias of X1-G-01) | (a) | ADR-026 | adopt | as row 1 |
| 3 | **X1-G-09** | contradiction (X1b-G-2) | (a) | ADR-026 §9 | amend `14_B3` D9, D4; `32_F4` D9.4 | `ke_cut` runs over the live lane only. A backfill-lane page may lag by ≤ `B_max` = 7 days, disclosed; pacing is 1×–3× the revision rate, and an oversize promotion is split into slot batches |
| 4 | CF-212 | conflict (alias of X1-G-09) | (a) | ADR-026 §9 | amend | as row 3 |
| 5 | OQ-214 | open question (33_F5) | (a) | ADR-026 §8 | adopt (DI-300) | CT-066 records `ke_cut = (ts, D)`; view (d) components built from CT-207 at `K_n` must carry vector keys of that `D`; regional activation needs KE `t_safe ≥ K_n.ts` |
| 6 | **X1-G-08** | contradiction (X1b-G-6) | (a) | ADR-027 §1 | adopt | CT-187 roles become `represents \| primary_subject \| mentions`, with F3 as the single producer. `represents` goes to the entity page (by construction) plus ≤ 1 primary page per entity |
| 7 | CF-211 | conflict (alias of X1-G-08) | (a) | ADR-027 §1 | adopt | as row 6 |
| 8 | **X1-G-11** | contradiction (X1b-G-4) | (a) | ADR-027 §2 | adopt + amend `44_H5` D14; INV-116 clause (H3) | A band-0 KE statement item is its own result: its `url`, `id`, `obs_id`, text and first highlight all come from the entity page, and it is never collapsed with a web document |
| 9 | CF-213 | conflict (alias of X1-G-11) | (a) | ADR-027 §2 | adopt | as row 8 |
| 10 | **X1-G-12** | gap (X1b-G-5; OQ-397) | (a) | ADR-027 §3 | adopt + amend CT-242, `46_I1` D12 | CT-242 gains item kind `ke_statement` (statement key, supports, licence flags, attribution, truth status, `K`). `compat` cites the entity page; `extended` lists displayable supports, one per independent group |
| 11 | **X1-G-10** | gap (X1b-G-3; OQ-396) | (a) | ADR-027 §4 | adopt | A registry-compiled, CPU-only attribute lexicon runs as an S2 detector on `auto` and Answer `standard`, with KP-1/KP-2 at `K_R` in parallel. There is no KE branch on `lite` (stated in `12_B4`). Gated by K1 slice S-QC03 |
| 12 | CF-114 | conflict (33_F5) | (a) | ADR-028 (a) | amend `14_B3` D4; CT-065, CT-066 | `K = (ts, D)`; a plan never mixes `D` |
| 13 | CF-115 | conflict (33_F5) | (a) | ADR-028 (b) | amend `14_B3` D10 | `K_floor = min(K_ref − MVCC window, oldest hot-window K_R, oldest timestamp pin)`, with one budget and an alarm at 45 min before joins fail loud (REQ-X1-09) |
| 14 | OQ-210 | §Q candidate (33_F5) | (a) | ADR-028 (a), (b) | adopt (coordinator adoption, `Y6` §9.2) | as rows 12–13; no public contract changes |
| 15 | Y6-X6 | synthesis gap (`Y6` §9.4 X-6) | (a) | ADR-028 (c) | amend HLD v1 → v2 (§4.1, §6.2, §7) | one watermark per partition-replica; `t_safe(scope)` = min over scope partitions of max over replicas; one RPC per partition per round |
| 16 | CF-116 | conflict (33_F5) | (a) | ADR-028 (c) + DI delta to ADR-054 | DI delta (OQ-218) | relabel `ke_backends_touched × ke_shards_touched` as partition RPCs per query; 12 is kept as a conservative upper bound |
| 17 | Y6-X4 | synthesis gap (`Y6` §9.4 X-4) | (a) | ADR-028 (d) | adopt (answers the F5 half of OQ-190) | a versioned redirect table on every KE router (≈ 12 GB); the closure is applied at `t` in `Ids`, after every `Traverse` round, in projections and on inbound references (INV-9 at the bound `K`) |
| 18 | CF-110 | conflict (32_F4) | (a) | ADR-028 (e) | adopt (extends `33_F5` D2) | a fragile statement with any suppressed support reads `unknown(support_removed)` until F4 recomputes; the same rule drives ADR-049's field filter |
| 19 | CF-113 | conflict (33_F5) | (a) | ADR-028 (f) | amend `29_F1` §8 | closure postings are allowed as rebuildable projections (INV-75), never claims |
| 20 | CF-192 | conflict (53_K2) | (a) | ADR-028 (g) | adopt `53_K2` D10 into F5 | in FROZEN mode, `K_ref` is the newest replicated KE version, so no KE join fails only because the home region is lost (REQ-K2-23) |
| 21 | CF-099 | conflict (29_F1) | (a) | ADR-028 (h) | amend `11_B1` D13 | the namespace is frozen at minting; a type correction is a revision; minting bits per ADR-022 |
| 22 | OQ-170 | open question (29_F1) | (a) | ADR-028 (h) | amend | as row 21 |
| 23 | Y9-X18 | synthesis gap (`Y9` §9.4 X-18) | (a) | ADR-028 (i) | adopt (answers OQ-278) | Stage 0 maps F5 rows per `32_F4` D6.7, and unknown becomes `unclear`; `coverage(type, pred@v)` is published in CT-204 |
| 24 | CF-107 | conflict (32_F4; operator/coordinator) | (a) | ADR-029 | record working default (G2 candidate, §7) | `compat` omits a disputed single-valued field unless it leans (P ≥ 0.6, margin ≥ 0.2); `extended` lists the disputes; the entity page shows a "values differ" block |
| 25 | OQ-199 | §Q candidate (32_F4; Y6 Q-E) | (a) | ADR-029 | record working default | as row 24 |
| 26 | Y6-X3 | synthesis gap (`Y6` §9.4 X-3) | (a) | ADR-029 §1 | amend REQ-F1-10 acceptance, `29_F1` D5 | a dispute is F4's `truth_status = disputed`; F5 lists one form |
| 27 | **Q-39d** | §Q ruling | (b) | **Q-39(d)** (ledger §Q); applied by ADR-030 | close against §Q, then apply | `product` is out of the design-point hot set and served from the warm tier |
| 28 | **X1-G-42** | gap (X1a-G-7 + X1d-G-13 + X1e-G-15; OQ-412) | (a) | ADR-030 §3–§4 | adopt | Warm tier on NVMe-tier nodes (1 per warm replica; 2 primary + 1 secondary). It shares the KE's version space, `K_floor`, L6 and per-plan `t_safe`. Latency targets are ≈ 2× hot; H5's warm branch soft cap is 80 ms; `D` switches blue/green by replica |
| 29 | Y6-X1 | synthesis gap (`Y6` §9.4 X-1) | (a) | ADR-030 §2 | adopt + DI delta | F5 re-sizes with F3's rows: 8 RAM-tier nodes per replica, ≈ 88–90% fill (from ≈ 98%) |
| 30 | CF-106 | conflict (31_F3) | (a) | ADR-030 §2, §5 | DI delta to ADR-054 (OQ-192) | Resolve calls go into `ke_qps` (+2,000 / +5,000); F3's 0.48 TB into the hot set; redirects onto the routers |
| 31 | CF-112 | conflict (33_F5 vs 38_G4) | (a) | ADR-030 §1 | adopt `33_F5` D3; amend `38_G4` §2.5/§7.9 | type-group partitioning; G4's per-partition mechanism is unchanged |
| 32 | Y7-X19 | synthesis gap (`Y7` §9.3 X-19) | (a) | ADR-030 §1 | adopt | as row 31 |
| 33 | CF-087 | conflict (30_F2 vs 25_E2; 27_E4 CF-E4-3) | (a) | ADR-031 §2 | adopt (DI-260) | upserts ≤ 70,602/s plus `reobserve` ≤ 17,847/s, and F2 **must** consume `reobserve` |
| 34 | Y6-X12 | synthesis gap (`Y6` §9.4 X-12) | (a) | ADR-031 §2 | adopt | `reobserve` feeds F4's `held_through` sidecar, plus sampled evidence-only rows for contested slots |
| 35 | **X1-G-17** | contradiction (X1d-G-2) | (a) | ADR-031 §1 | amend REQ-D3-05, CT-068 (the 22_D2 refinement) (DI-485) | FC-1 emits on any FC-1 artifact-key change, cosmetic included, and never on D3 class; F2's block gate decides model work (REQ-X1d-01); `source_class = ke` is never emitted |
| 36 | CF-216 | conflict (alias of X1-G-17) | (a) | ADR-031 §1 | amend | as row 35 |
| 37 | OQ-176 | open question (30_F2) | (a) | ADR-031 §3 | adopt (an additive CT-109 change) | CT-109 has only a per-document repeat ratio and an unmasked `text_hash`. D1 adds per-block `masked_text_hash` (`mask@v`) and per-block `template_repeat_ratio`, and F2 falls back to `text_hash` until they exist |
| 38 | OQ-180 | open question (30_F2; 58_X1 facets) | (a) | ADR-031 §4 | adopt + amend the vendor row of `14_B3` D1 (with ADR-001) | E1 owns the acceptance primitive and F2 owns the Delivery semantics. Staged observations commit through one `DeliveryAccepted` record; unchanged re-delivered rows become delivery witnesses; past 7 days F2 resumes from the deliveries table |

**Tally:** (a) 37 · (b) 1 · (c) 0 · (d) 0. One (a) item family (rows 24–25, Q-E) is a working default, carried as a G2 confirmation candidate (§7).

**Ratify or close (not counted):** OQ-211 → **ruled Q-39(d)**, closed. It is applied by ADR-030, and its implementation gap is X1-G-42 (row 28).

**Register aliases updated together:**
- X1-G-01 = OQ-392;
- X1-G-08 = CF-211;
- X1-G-09 = CF-212;
- X1-G-10 = OQ-396;
- X1-G-11 = CF-213;
- X1-G-12 = OQ-397;
- X1-G-17 = CF-216;
- X1-G-42 = OQ-412.

**Rows answered as a side effect (for the consolidator to update, not counted):**
- OQ-190 (F5 half: redirect placement and closure; ADR-028 (d));
- OQ-278 (per-attribute coverage in CT-204; ADR-028 (i));
- OQ-218 and OQ-192 (worksheet folds via ADR-054);
- CF-096 and OQ-159 (`K = (ts, D)` and blue/green by replica confirmed by ADR-028 (a) and ADR-030 §3; the timeline slot remains ADR-017's X1-G-60);
- DI-481, DI-485, DI-300 and DI-260 (adopted).

## 3. Single-owner interface table (26 contracts + 1 new)

Status vocabulary:
- **ratified**: holds as registered;
- **ratified with change**: holds, with the named ADR's amendment;
- **superseded → CT-n**: closed into its refining contract, with no separate owner.

| CT | Interface | Producer (owner) | Consumers | Owner row | Status | ADR |
|---|---|---|---|---|---|---|
| CT-004 | Entity payload (message; `03_A3` observed surface) | — (closed into CT-039) | — | B1 / F5 via CT-039 | superseded → CT-039 | — |
| CT-022 | `EntityRevisionCommitted(entity, prev, new, changed_fields)` (`08_A6`) | — (closed into CT-069) | — | F5 via CT-069 | superseded → CT-069 | ADR-026 |
| CT-024 | Entity-page feed version fields `(entity_id, entity_revision, ke_release_id)` (`08_A6`) | — (closed into CT-069) | — | F5 via CT-069 | superseded → CT-069. Its fields become `(entity_id, rev, ke_commit_ts)` in CT-069, and `K = (ts, D)` in CT-066's `ke_cut` | ADR-026, ADR-028 |
| CT-039 | Entity payload and entity-page namespace (`compat`/`extended`) | F5 (projects `view(type@v)` at the bound `K`; wire schema per B1, views per F1) | H5 (attaches `entities[]`), Contents by id, clients | F5 | ratified with change: namespace frozen at minting; dispute rendering | ADR-028 (h), ADR-029 |
| CT-040 | Vertical view-shape declaration (view, lane, read mode, version source, capability matrix) | F5 (per-type declarations; a non-KE vertical producer declares its own under the same schema) | serving router (H1/H2) | F5 | ratified (refined by CT-070, CT-324) | — |
| CT-057 | Knowledge-query cursor, version-pinned (`11_B1`) | — (closed into CT-072) | — | F5 via CT-072 | superseded → CT-072 | — |
| CT-067 | KE commit timestamp, watermark, `t_safe`, promotion record | F5 (commit service) | KE router, FC-2, FC-4, Agent Monitors | F5 | ratified with change: one `w` per partition-replica, `t_safe(scope)`, `K = (ts, D)`, warm partitions in the same table (refined by CT-205, CT-206) | ADR-028 (a)(c), ADR-030 |
| CT-068 | FC-1 docs → KE change feed | **E2** (emission predicate and record), over E4 transport (CT-150) | F2 | E2 | ratified with change: one emission predicate (cosmetic included, never `ke`); `reobserve` required to consume; consolidated record | ADR-031 |
| CT-069 | FC-2 `EntityRevisionCommitted` / entity-page feed | F5 (revision-transaction outbox, per-entity `rev` order) | **G5 entity-page renderer** (owner named) | F5 | ratified with change: `lane`, `cause`; `render_inputs_ref` = the `RenderInputs` artifact | ADR-026 |
| CT-070 | View-shape consistency fields + live-store render contract (FC-3, FC-4) | F5 | serving router | F5 | ratified (refined by CT-207, CT-208, CT-210) | — |
| CT-072 | KE enumeration cursor | F5 | I3, I4, Agent Monitors | F5 | ratified with change: `release(cursor)` (requested by ADR-044, X1-G-53); timestamp pins count in `K_floor` | ADR-028 (b) |
| CT-187 | Entity-link rows `(doc_key, entity_id, role, confidence, ke_cut)` | F3 | G5 (release view at `K_n`), H3, H5 | F3 | ratified with change: roles `represents \| primary_subject \| mentions`; canonicalised by the redirect closure | ADR-027 §1 |
| CT-201 | KQ plan IR | F5 (owns the IR; instances from H1/H2, the grounder, I2, I3, Agent Monitors and the listing renderer) | KE router | F5 | ratified (`bind` carries `K = (ts, D)`) | ADR-028 (a) |
| CT-202 | `KEQuery` RPC | F5 (KE router) | H2, H5, Contents, I3/I4, Agent Monitors | F5 | ratified with change: `unknown_reasons` include `support_removed` and `no_coverage`; warm-tier routing and its coverage reasons | ADR-028 (e)(i), ADR-030 |
| CT-203 | Plan explain record | F5 (router) | H2, K1/F6, K2 | F5 | ratified | — |
| CT-204 | KE statistics catalogue | F5 (partition servers) | planner, H1, K2, **I3** | F5 | ratified with change: versioned `coverage(type, pred@v)` | ADR-028 (i) |
| CT-205 | Watermark table / safe-time service | F5 | routers, H2, FC-2, K2 | F5 | ratified with change: the `K_floor` formula, budget and alarms; FROZEN-mode `K_ref`; warm partitions | ADR-028 (b)(g), ADR-030 |
| CT-206 | Promotion and activation records | F5 (promotion controller) | routers, K1, K2 | F5 | ratified | — |
| CT-207 | FC-4(d) entity-document feed | F5 | G5 | F5 | ratified with change: vector artifact keys must match the `D` recorded with `ke_cut` | ADR-026 §8 |
| CT-208 | Listing plan + render contract (view c) | F5 | listing renderer (H5) | F5 | ratified | — |
| CT-209 | `GroundedCriteria` | F5 (grounder) | I3, I2, H4 | F5 | ratified | — |
| CT-210 | Live-store contract (FC-3) | F5 (live stores; Part VII owns them, `33_F5` D12) | router, renderer | F5 | ratified | — |
| CT-321 | `AttributeIndex` (three-valued ranges) | F5 build (format defined by G4) | F5 | F5 | ratified (also built for warm partitions) | ADR-030 |
| CT-322 | `GeoIndex` | F5 build (G4 format) | F5, view (c) renderer | F5 | ratified | — |
| CT-323 | `SeriesStore` | F5 build (G4 format) | F5, Agent Monitors | F5 | ratified | — |
| CT-324 | Dedicated-index capability fields (400 on unsupported) | F5 (inside each type's CT-040 declaration) | serving router | F5 | ratified | — |
| **CT-X2-KB-01** (new; provisional id) | `EntityPageRender` + `RenderProgress` | **G5** (entity-page renderer) | observation layer and E2 (synthetic observation), G5 release coordinator (`ke_cut`), H5 (hydration, band 0, field filter), K3 via ADR-049, I1 via CT-242 | G5 | new; the consolidator assigns the final id | ADR-026 |

**Seam placements honoured:**
- CT-068: the docs pipeline (E2) over E4 transport → KE.
- CT-187: F3 producer; H3 and H5 consumers.
- CT-321…CT-324: built by F5 in G4's format.

**Changes decided here to contracts owned by other clusters:**
- CT-242: the `ke_statement` item kind (H5; serving-runtime). Decided in ADR-027 §3.
- CT-065 and CT-066: `K = (ts, D)`, and `ke_cut` as `(ts, D)` (serving-runtime; dataflow-index-publication). Decided in ADR-028 (a) and ADR-026 §8.
- CT-109: two per-block fields (D1; dataflow-index-publication). Decided in ADR-031 §3.
- CT-177: the vendor witness set and the `DeliveryAccepted` commit (F2/E1; the acquisition-storage identity row with ADR-001). Decided in ADR-031 §4.
- CT-363 and ADR-049's reach-table amendment: entity pages are filtered on `fields[].support_sources`, which ADR-026 now provides.

## 4. Invariant table (10)

Evidence cites 58_X1 §4 (per-walk held and at-risk lists) and the walk files, plus the mechanism.

| INV | Holds end to end | Evidence |
|---|---|---|
| INV-5 attribution and lineage | **yes, with ADR** (ADR-026, ADR-027, ADR-031) | Held on walks a, c and e. At risk on walk b (X1-G-11, X1-G-12) and walk d (X1-G-17). ADR-026 records the render's inputs digest and per-field `support_sources` (entity page → statement → claims → observations). ADR-027 gives the pack a `ke_statement` item carrying supports and `K`, and makes the band-0 result one observation. ADR-031 lets a correction reach the KE, so a corrected fact's lineage resolves to the corrected observation. Test: the lineage-completeness audit includes KE statement items (REQ-X1b-01, REQ-X1b-06) |
| INV-9 entity identity stable | **yes, with ADR** (ADR-028 (d), (h)) | Held on walk b (K1: keyed mint, one-hop redirects) and walk d. Y6-X4 found that F5 placed no redirect table (OQ-190: "matters if Northwind had been merged"). ADR-028 (d) applies the closure at the bound `K` in every plan and projection, and (h) keeps the id on a type correction. Tests: merge and split round trip; pin-before-merge; type correction |
| INV-15 open-world reads | **yes** (text v2 concurred) | Held on walks b, c and d. ADR-028 (i) fixes Stage 0's mapping (`no_coverage` → `unclear`). **This cluster concurs with ADR-038's INV-15 v2 text** ("No KE predicate, Websets criterion or explicit request filter over document metadata counts unknown as satisfied…"). It is consistent with INV-160 and adds no KE-side mechanism |
| INV-79 licence governs rendering and citation | **yes, with ADR** (ADR-026 §4, ADR-027 §3, ADR-029; with ADR-049) | At risk on walk b: citation (X1-G-12) and rendered text (X1-G-13). Licence applies at render, with recorded decisions and printed attribution. The pack item carries licence flags, and citations list displayable supports only. ADR-049's read-time field filter is the authority. **Ratify** (candidate → proposed) |
| INV-96 plan independence | **yes** | Exercised on walk b (X1b Q4) and held. Mechanism: the planner release gate and differential correctness (`33_F5` D14; REQ-F5-15). The warm tier is placement, not semantics (ADR-030). **Ratify** |
| INV-97 no silent caps | **yes** | Not violated on any walk. Mechanism: CT-202 coverage flags and the F5-F1 hub drill (REQ-F5-17, REQ-F5-27). A warm-tier timeout surfaces as `ke_partial` or `backend_lag`, never a truncated set reported as complete (ADR-030). **Ratify** |
| INV-98 read at t over `[K_floor, w]` | **yes, with ADR** (ADR-026 §9, ADR-028 (b)(g); ADR-044 for cursor release) | Exercised on walk b (K3). 58_X1 F6 found `K_floor` squeezed by a frozen `ke_cut` during backfills (X1-G-09) and by open cursors (X1c-G-10). The first is removed by the live/backfill lane split. One budget with an alarm before fail-loud (ADR-028 (b)) and FROZEN-mode `K_ref` (ADR-028 (g)) cover the rest, and ADR-044 releases cursors on cancel. **Ratify** |
| INV-99 grounding only through the registry | **yes, with ADR** (ADR-027 §4) | Mechanism: the F5-F9 drill (type checker; REQ-F5-04). Walk b's risk to INV-20/21 from an attribute detector (X1-G-10) is closed by a lexicon compiled from CT-166 and type-checked per mention, which adds a KE branch and never relaxes a filter. **Ratify** |
| INV-100 removal → unknown, never no | **yes** | Held on walks b and d (58_X1 §4). ADR-028 (e) adopts F4's fragile rule, which widens *when* unknown applies but leaves the invariant's text unchanged (REQ-F5-26's acceptance gains the fragile case). **Ratify** |
| INV-160 three-valued exactness in the KE | **yes** (by mechanism; no walk exercised it) | CT-321's three-valued range index (`38_G4` D10). Warm partitions build the same index (ADR-030). Consistent with INV-15 v2. **Ratify** |

## 5. DI deltas handed to ADR-054 (and ADR-055 for cost conventions)

| Row (proposed name) | Value | Source |
|---|---|---|
| `entity_pages` (view a) | ≈ 1.4–1.6×10⁹; render + parse ≤ 36 vCPU at the 3× backfill cap; initial render as an E5 backfill | ADR-026 §11; DI-481 |
| `ke_hot_bytes` | 13.1 TB → ≈ 7.7 TB (C0–C2 types) + `er_hot_bytes` 0.48 TB | ADR-030 §2; Q-39(d); CF-106 |
| `ke_nodes_per_replica` · `ke_nodes_all` · `cost_ke_fleet` | 12 → 8 · 60 → 40 · $556.3k → $370.9k/month | ADR-030 §2 |
| `ke_warm_entities` · `ke_warm_nodes_per_replica` · `ke_warm_replicas` · `cost_ke_warm` | 1.27×10⁹ · 1 NVMe-tier node · 2 + 1 · ≈ $24.1k/month | ADR-030 §3 |
| `ke_qps` (+ Resolve) | 3,000 → 5,000 mean; 7,500 → 12,500 peak calls/s | ADR-030 §2; OQ-192 |
| `ke_partition_rpcs_per_query` (relabel) | 12, kept as a conservative upper bound | ADR-028 (c); OQ-218 |
| `ke_router_redirect_bytes` | ≈ 12 GB per router | ADR-028 (d) |
| KE blue/green fourth replica | 8 nodes ≈ $74.2k/month, ≈ $9.8k per 96 h (was 12 nodes, ≈ $15k) | ADR-030 §5; handed to ADR-017 (X1-G-60) |
| `fc1_upserts_per_s` · `fc1_reobserve_per_s` | ≤ 70,602 · ≤ 17,847 (consumed) | ADR-031 §2; DI-260 |
| F2 gate input | + up to 2.31×10⁹ cosmetic records/day (+61% on N2), CPU only; router ≈ 35 vCPU | ADR-031 §2; DI-485 |
| vendor `obs_rows_per_day` | changed records only; delivery witnesses counted separately | ADR-031 §4 |

## 6. Cross-cluster agreements and hand-offs

| Counterpart | What this cluster needs or gives | Status |
|---|---|---|
| ADR-049 (removal-compliance) | gives per-field `support_sources`, URL-derived probe keys and `render_deny_epoch` (ADR-026 §3) | ADR-049's hand-off is folded into ADR-026 |
| ADR-038 (serving-runtime) | concurs with INV-15 v2 | concurred (§4) |
| INV-116 / H3 (serving-runtime) | one clause: band 0 is keyed by the entity page's `doc_key`, and represented-entity uniqueness applies within bands ≥ 1 | needs serving-runtime's ratification |
| CT-242 / H5; `46_I1` D12 (serving-runtime; agentic-shell) | the `ke_statement` item kind and its citation rules | decided in ADR-027 §3; applied by the owners |
| ADR-044 (agentic-shell) | `release(cursor)` on CT-072 | accepted (CT-072 row) |
| ADR-009 (dataflow) | FC-1's row in the materiality consumer map | consistent (ADR-009 row "claim extraction and FC-1 emission") |
| ADR-001 (acquisition-storage) | `source_class = ke` on E1's enum; the vendor dedup key without `delivery` | needs ADR-001's agreement |
| ADR-006 (acquisition-storage) | C1 excludes `{entityHost}` from discovery | hand-off |
| ADR-008 (dataflow) | the entity page's `doc_key` derives from the entity URL | hand-off |
| ADR-022 (ke-internal) | keyed minting; redirect semantics | consistent (ADR-022 cites ADR-028 (d)) |
| ADR-025 (ke-internal) | the extraction base; ADR-031 defines "changed" at FC-1 | consistent |
| ADR-056 (frame) | the Q-41(f)(2) region-loss default behind ADR-028 (g) | consistent |
| ADR-017 (model-migration) | the KE `D+1` slot (X1-G-60), using the 8-node fourth replica and the warm replica | hand-off |
| ADR-066 (frame) | glossary: "KE statement item"; `represents`, `primary_subject`, `mentions`; backfill lane; warm tier; delivery witness | hand-off |

**Additional ADRs needed:** none. Every decision fits ADR-026…ADR-031. The cross-cluster items above are agreements on text that other clusters own, not new topics.

## 7. G2 candidates (non-blocking; Q-26)

1. **Q-E, dispute rendering (ADR-029; CF-107, OQ-199).** *Recommended default:* `compat` omits a disputed single-valued field unless it leans (P ≥ 0.6, margin ≥ 0.2). `extended` lists `disputes[]`, and the entity page renders a "values differ" block. This is low stakes: overruling changes only the `compat` column.
2. **Q-39(d) as applied (ADR-030; informational).** The hot-set saving lands at the ruling's −$185k/month end (8 nodes per replica), not −$232k (7 nodes), because F3's 0.48 TB of replicated rows does not fit in 7 nodes. Net of the warm tier (≈ $24k/month), the change is ≈ −$161k/month. *Recommended default:* accept 8 nodes. No decision is needed unless the operator wants the 7-node point, which would mean moving product ER rows off the hot set as well.

## 8. Register deltas (for the consolidator)

- **Conflicts.** Set to `resolved (ADR-0nn)`: CF-087, CF-099, CF-106, CF-107 (working default; G2 to confirm), CF-110, CF-112, CF-113, CF-114, CF-115, CF-116, CF-192, CF-211, CF-212, CF-213, CF-216. Annotate CF-096 with ADR-028 (a) and ADR-030 §3 (X2 checked).
- **Open questions.**
  - Answered by an ADR: OQ-170, OQ-176, OQ-180, OQ-199 (working default), OQ-210, OQ-214, OQ-392, OQ-396, OQ-397, OQ-412.
  - OQ-211 is closed (ruled Q-39(d); applied by ADR-030).
  - Partially answered: OQ-190 (the F5 half, ADR-028 (d)) and OQ-278 (ADR-028 (i)).
  - Via ADR-054: OQ-192, OQ-218.
- **Contracts.**
  - CT-069's consumer gets its owner (G5).
  - Add CT-X2-KB-01 (`EntityPageRender` + `RenderProgress`; G5 → E1/E2, G5, H5, K3, I1).
  - CT-004, CT-022, CT-024 and CT-057 are marked superseded.
  - Rows 'ratified with change' per §3.
  - CT-242 gains the `ke_statement` kind (H5).
- **Invariants.**
  - INV-79, INV-96, INV-97, INV-98, INV-99, INV-100 and INV-160: candidate → proposed, X2 confirmed end to end (§4).
  - INV-15 takes ADR-038's v2 text with this cluster's concurrence.
  - INV-116 takes ADR-027's clause, pending serving-runtime's ratification.
- **Glossary.**
  - **KE statement item**: a band-0 result and pack item backed by an F1 statement.
  - **`represents` / `primary_subject` / `mentions`**: the entity-link roles.
  - **live lane / backfill lane (FC-2)**; **`B_max`**: the bound on backfill-lane page lag.
  - **`RenderInputs`**; **`EntityPageRender`**; **`RenderProgress`**.
  - **warm tier (KE)**: NVMe-resident entity partitions in the KE version space.
  - **`K_ref`**: `now`, or `K_repl` in FROZEN mode.
  - **delivery witness**; **`masked_text_hash`**.
- **Design inputs.** DI-481, DI-485, DI-300 and DI-260 are adopted. New rows as in §5.
- **Risks.**
  - RK-127 (FC-2 churn) is mitigated by ADR-026 §9.
  - RK-134 (KE RAM headroom) is mitigated by ADR-030.
  - RK-153 (a wrong `represents` link) has a trigger in ADR-027.
  - New: the warm tier's product query share is unmeasured (ADR-030 revisit trigger).
