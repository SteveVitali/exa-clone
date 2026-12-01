# Digest — Part III: Architecture, planes, paths, invariants and contracts

*Companion digest (ledger row O8, Q-43(d)). It restates nothing new and the full spec governs wherever the two differ. Links point at headings of the assembled full spec, `docs/exa-clone-spec.md`. Values are worksheet v4 · price book v2, design point unless marked.*

## What this Part owns

Part III is the frame every plane Part builds against. It draws the system once as HLD v2, which is the frozen HLD v1 plus ADR-backed deltas only ([§III.1](../../exa-clone-spec.md#iii1-system-shape-hld-v2), [§III.1.2](../../exa-clone-spec.md#iii12-what-changed-from-hld-v1-req-x2-90)), names the owner of each box ([§III.2](../../exa-clone-spec.md#iii2-component-register-and-ownership)) and walks the write, read, agentic and removal paths ([§III.3](../../exa-clone-spec.md#iii3-the-paths-write-read-agentic-and-removal)). It defines the cross-cutting semantics once: identities and clocks, freshness lanes, read sets and read modes, publication, view shapes and feeds, cursors, removal, effects and fencing, historical reads and regions ([§III.4](../../exa-clone-spec.md#iii4-identities-and-clocks)–[§III.13](../../exa-clone-spec.md#iii13-regions-and-replicas)). It closes with the two registers the plane Parts cite by id, the invariant register INV-1…INV-204 ([§III.14](../../exa-clone-spec.md#iii14-the-invariant-register)) and the contracts map CT-001…CT-391 ([§III.15](../../exa-clone-spec.md#iii15-the-contracts-map)). The principle in one line: there is no global transaction. Correctness comes from immutable observations, versioned derivations, explicit fenced publication per stack, one read set per request, read-time removal and exactly-once effects over at-least-once delivery. Round 2 adds the corpus serving pool (C3) to the diagram, the `TC` field to the read set, the tenant lanes LT1–LT3 and the `tenant_corpus` suppression scope (ADR-077), and bounds the web ↔ KE activation gate with a held cut (ADR-079; [§III.7.5](../../exa-clone-spec.md#iii75-the-web--ke-seam)).

## Contracts

Part III is the single source of truth for every CT row ([§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398)) and states the normative text of the frame contracts below. Owners follow the ownership rule ([§III.15.1](../../exa-clone-spec.md#iii151-the-ownership-rule)).

| CT | Interface (one line) | Owner | Defined at |
|---|---|---|---|
| CT-065 | read-set token: opaque, integrity-protected, region-scoped ReadSet `{region, R, M, K, C, E, S, fmt}`, plus `TC` (corpus id → corpus version, C3) and the KE cut `K_R` named apart from `R`; names what was read, confers no authority | H2 | [§III.6.1](../../exa-clone-spec.md#iii61-what-a-read-set-is), [§III.6.2](../../exa-clone-spec.md#iii62-the-token) |
| CT-066 | web release manifest + registry: immutable, content-addressed, with `input_cut`, `ke_cut = (ts, D)`, tiers, views, components, models, `op_id`, epoch | G5 | [§III.7.1](../../exa-clone-spec.md#iii71-the-web-release-manifest-ct-066), [§III.7.2](../../exa-clone-spec.md#iii72-the-protocol-p1p7-g5-implements-viii5) |
| CT-067 | KE commit timestamp and per-partition applied watermark; `t_safe(scope)` | F5 | [§III.7.4](../../exa-clone-spec.md#iii74-ke-publication-f5-implements-vii5) (semantics); row in [§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398) |
| CT-068 · CT-069 · CT-070/210 · CT-207/208 | feeds FC-1 docs → KE · FC-2 entity revisions → renderer · FC-3 live stores → serving · FC-4 KE → serving | E2 · F5 · F5 · F5 | [§III.8](../../exa-clone-spec.md#iii8-view-shapes-and-cross-stack-feeds) |
| CT-071 | suppression record, deny epoch and deny set; additive enum changes only | K3 | [§III.10.1](../../exa-clone-spec.md#iii101-the-suppression-record-ct-071-owner-k3-xii3) |
| CT-072 | KE enumeration cursor (pinned `K`, keyset) | F5 | [§III.9.1](../../exa-clone-spec.md#iii91-the-continuation-contracts) |
| CT-378 | `EntityPageRender` + `RenderProgress`: a render is a pure function of its inputs and records per-field `support_sources` | G5 | [§III.15.2](../../exa-clone-spec.md#iii152-the-two-new-rows-req-x2-79) |
| CT-379 | J1 spend- and envelope-lease API: `grant`, `renew`, `settle`, `release` | J1 | [§III.15.2](../../exa-clone-spec.md#iii152-the-two-new-rows-req-x2-79) |
| CT-390 | team-affinity routing map at the front door | J1 | [§III.13](../../exa-clone-spec.md#iii13-regions-and-replicas) |
| CT-393 | `TenantCorpusManifest` and the corpus registry: one manifest per corpus version, never in CT-066 (C3) | G5 | [§III.1.1](../../exa-clone-spec.md#iii11-the-diagram); row in [§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398) |
| CT-394 | corpus tombstone log and heartbeat: document deletes enforced against the current watermark, whatever `TC` is bound (C3) | J2 | [§III.10.2](../../exa-clone-spec.md#iii102-reach-by-basis) |

The cross-plane seams (shell → serving, serving ↔ web index, → model plane, between the stacks, removal, control) are listed contract by contract in [§III.15.4](../../exa-clone-spec.md#iii154-the-cross-plane-seams).

## Invariants

The frame invariants, one line each (full texts and verdicts in [§III.14.3](../../exa-clone-spec.md#iii143-the-register-inv-1--inv-210)):

| INV | Invariant | INV | Invariant |
|---|---|---|---|
| 1 | immutable observations | 10 | region-bound execution (v3, ADR-074) |
| 2 | versioned, idempotent derivation | 11 | one read set per request |
| 3 | explicit publication | 12 | monotone, fenced publication |
| 4 | removal dominates on every read path | 13 | ordered per-key application |
| 5 | attribution and lineage | 14 | stable continuation |
| 6 | budget ownership | 15 | open-world reads |
| 7 | distinct, named clocks | 16 | exactly-once effects |
| 8 | fail loud, never silently degrade | 17 | tier exclusivity |
| 9 | entity identity stable | 18 | wire compatibility |

Also enforced by Part III's mechanisms: INV-51 physical addresses stay local ([§III.4.1](../../exa-clone-spec.md#iii41-identities-v2)); INV-178 restores load the deny set first and INV-192 a lift restores reachability ([§III.10](../../exa-clone-spec.md#iii10-removal-and-suppression)); INV-180 one home, fenced, and one cross-region quorum ([§III.13](../../exa-clone-spec.md#iii13-regions-and-replicas)). Round 2 adds INV-205 (corpus-derived data stays in scope), INV-206 (tenant deletes dominate within the corpus), INV-207 (one-way statistics: public may inform tenant scoring, never the reverse), INV-208 (no priority inversion at a gateway), INV-209 (a predicted template never feeds extraction) and INV-210 (the capability heuristic loosens only with review). The register holds 210 ids, 208 active after two merges ([§III.14.1](../../exa-clone-spec.md#iii141-status-verdicts-and-v2-texts)); the 28 failure scenarios and the invariant each preserves are [§III.14.2](../../exa-clone-spec.md#iii142-failure-scenarios-and-the-invariant-each-preserves).

## Key decisions

| Decision | Alternative rejected | Basis |
|---|---|---|
| Exactly-once is a property of effects (effect keys, outbox, commit gap, fencing) over at-least-once delivery | a global transaction coordinator across storage, tables, replicas, webhooks and billing | `14_B3`; [§III.11](../../exa-clone-spec.md#iii11-effects-idempotency-replay-and-fencing) |
| One shared substrate, separate serving stacks, each publishing on its own clock (web every Δ, KE in seconds) | a global cut, where the slower stack stalls the faster | HD-1; `14_B3` D4, D9; [§III.1](../../exa-clone-spec.md#iii1-system-shape-hld-v2) |
| A separate KE query engine with its own publication contract | KE answers as filters over the web index | REQ-A7-06; [§III.1](../../exa-clone-spec.md#iii1-system-shape-hld-v2) |
| Publication = immutable artifacts → output-complete proof → one fenced, conditional, forward-only pointer with an `op_id` | readiness as "input consumed" or an event-time watermark | INV-3, INV-12; [§III.7](../../exa-clone-spec.md#iii7-publication-web-index-releases-observation-commit-and-ke-snapshots) |
| Bind one read set at admission; the result cache sits before binding, keyed on (tenant, R, M) with no deny epoch | per-operator reads of the latest versions | ADR-033; ADR-034; [§III.6.3](../../exa-clone-spec.md#iii63-binding-rules) |
| Removal at read time against the current epoch on every path; `E` is never pinnable; fail closed past `D_max` | treating index hygiene (deletion bitmaps, cache drops) as the authority | INV-4; ADR-048; [§III.10.3](../../exa-clone-spec.md#iii103-enforcement-and-fail-closed) |
| Removal state in one 5-voter consensus group: 2 voters in us-central1, 2 in us-east4, a witness voter in a third site (us-west1); HD-10's one exception | removal held only in the single write region | ADR-048; ADR-075; [§III.10.4](../../exa-clone-spec.md#iii104-authority-lifts-and-clocks), [§III.13](../../exa-clone-spec.md#iii13-regions-and-replicas) |
| One home (us-central1) and one US read region (us-east4); no team pinned, routing by team affinity; failover per request at the front door, never inside a request | pinned tenancy, refused rather than failed over | Q-43(a), (c); ADR-074; [§III.13](../../exa-clone-spec.md#iii13-regions-and-replicas) |
| Suppression is never disclosed per item (no notice, no count), the one exception to fail-loud | a per-item removal notice | REQ-B3-30; [§III.10.4](../../exa-clone-spec.md#iii104-authority-lifts-and-clocks) |
| A contract's owner is the one row that emits it in production; text and format rows never own | ownership by the row that wrote the text | ADR-069 D1; [§III.15.1](../../exa-clone-spec.md#iii151-the-ownership-rule) |
| A region's web activation waits at most `ke_act_wait_s` for its KE, then binds Search's entity joins to `K_n`, to a held cut `K_held` (same `D`, at or above `K_floor`) or omits entity payloads; `STALE_CONTENT{scope: entities}` past the L7 p99, `PARTIAL_RESULTS` with `ke_lag` on omission | an unbounded KE precondition that can freeze a read region's web freshness | ADR-079 items 1–2, amending ADR-026 item 8; see REQ-X11-01, REQ-X11-02; [§III.7.5](../../exa-clone-spec.md#iii75-the-web--ke-seam) |
| Tenant corpora bind per corpus at admission as `TC`, are never pinnable past the hot window, and deletes are checked against the current tombstone watermark on every page (index and KE alike); a corpus or team delete is a `tenant_corpus` suppression, then crypto-shredding, and no hold defers a tenant's own delete: a copy under a legal preservation obligation moves to the sealed legal-records store under that store's key (counsel review OQ-497) | binding deletes to the corpus version a request holds; holds deferring a tenant delete (the W6 default, reversed) | ADR-077 item 3; INV-206; Q-46(e); Q-50; ADR-080 item 5; ADR-081 item 1; [§III.6.3](../../exa-clone-spec.md#iii63-binding-rules), [§III.10.2](../../exa-clone-spec.md#iii102-reach-by-basis) |
| Tenant corpus stores (segments, payload and content records, tenant KE partitions) join the copy-class registry as class 35 with per-store purge receipts, and stored job-output quotes of a deleted tenant document are purged ≤ 24 h | relying on read-time suppression alone for stored copies | Q-47(5); ADR-080 item 13; [§III.10.2](../../exa-clone-spec.md#iii102-reach-by-basis) |
| During home-region loss, corpus intake stays home-only (`503`), but a per-document delete is accepted in us-east4 as a region-originated tombstone, enforced there at once (LT2) and merged into home's log at heal before home serves the corpus again | refusing deletes while home is down | Q-47(4); ADR-080 item 12; [§III.13](../../exa-clone-spec.md#iii13-regions-and-replicas) |
| Until a base reader exists (OQ-496), every cursor that would take a base pin gets a timestamp pin with checkpoint, re-pin and dedup on `entity_id`, disclosed by `pin_kind = timestamp`; `scope.tenant` cursors are timestamp-only, since tenant partitions keep no retained bases | base pins before a reader is designed; retained tenant bases | Q-47(2)–(3); ADR-080 items 10–11; [§III.9](../../exa-clone-spec.md#iii9-cursors-and-stable-pagination) |
| A job may align its KE pin to its web release's `K_R` while inside the timestamp-pin hard cap, re-binding both stacks together on expiry; a global strict mode across the two stacks stays a non-goal | one transaction or cut across the web index and the KE | ADR-079 item 12; HD-1; see REQ-X11-11; [§III.7.5](../../exa-clone-spec.md#iii75-the-web--ke-seam) |

## Numbers

| Quantity | Value | Line id | Anchor |
|---|---|---|---|
| Release cadence Δ | 60 s | `H:release_delta_s` | [§III.7.2](../../exa-clone-spec.md#iii72-the-protocol-p1p7-g5-implements-viii5) |
| Deny-epoch seal period | 10 s | `H:deny_epoch_s` | [§III.10.3](../../exa-clone-spec.md#iii103-enforcement-and-fail-closed) |
| L1i crawl → retrievable, p50 · p99 | 300 s · 1,800 s | `H:slo_l1_p50_s` · `H:slo_l1_p99_s` | [§III.3.1](../../exa-clone-spec.md#iii31-write-path-background-throughput-bound), [§III.5](../../exa-clone-spec.md#iii5-freshness-lanes) |
| Pin retention | 7 days | `H:pin_retention_days` | [§III.6.4](../../exa-clone-spec.md#iii64-pins-c2) |
| Crawl history · KE revision retention | 180 · 365 days | `H:history_retention_days` · `H:revision_retention_days` | [§III.12](../../exa-clone-spec.md#iii12-historical-and-bitemporal-reads) |
| Home share of team affinity | 0.85 (15% of teams prefer us-east4) | `H:region_share_primary` | [§III.13](../../exa-clone-spec.md#iii13-regions-and-replicas) |
| Result-cache hit rate | 0.05 | `H:result_cache_hit` | [§III.1.2](../../exa-clone-spec.md#iii12-what-changed-from-hld-v1-req-x2-90) |
| Read GPUs provisioned | 335 | `H:read_gpus_provisioned` | [§III.1.2](../../exa-clone-spec.md#iii12-what-changed-from-hld-v1-req-x2-90) |
| KE nodes per replica · warm-tier nodes | 9 · 3 | `H:ke_nodes_per_replica` · `H:ke_warm_nodes_all` | [§III.1.2](../../exa-clone-spec.md#iii12-what-changed-from-hld-v1-req-x2-90) |
| T2 node RAM fill | 937.3 GiB, 90.0% | `H:t2_node_ram_gib` · `H:t2_node_ram_fill` | [§III.1.2](../../exa-clone-spec.md#iii12-what-changed-from-hld-v1-req-x2-90), [§III.14.1](../../exa-clone-spec.md#iii141-status-verdicts-and-v2-texts) |
| Tenant lanes (C3): LT1 ingest → retrievable p50 · p99 home · p99 second region; LT2 delete → invisible p99; LT3 corpus delete → shredded | 10 s · 60 s · 120 s; 30 s; 24 h | `H:slo_lt1_p50_s` · `H:slo_lt1_p99_s` · `H:slo_lt1_p99_second_s` · `H:slo_lt2_p99_s` · `H:slo_lt3_h` | [§III.5](../../exa-clone-spec.md#iii5-freshness-lanes) |
| KE activation wait · stall tolerance past the MVCC window | 60 s · 6 h | `H:ke_act_wait_s` · `H:ke_stall_tolerance_h` | [§III.7.5](../../exa-clone-spec.md#iii75-the-web--ke-seam) |
| KE MVCC window · base interval · base retention | 1 h · 12 h · 7 days | `H:ke_mvcc_window_h` · `H:ke_base_interval_h` · `H:ke_base_retention_days` | [§III.7](../../exa-clone-spec.md#iii7-publication-web-index-releases-observation-commit-and-ke-snapshots) |
| KE bases retained per region · retained-base bytes, all regions (worst case) | 14 · 897.0 TB | `H:ke_bases_retained` · `H:ke_base_bytes_retained` | [§III.7](../../exa-clone-spec.md#iii7-publication-web-index-releases-observation-commit-and-ke-snapshots) |

PROPOSED design values with no worksheet row yet: the hot binding window of 900 s ([§III.6.3](../../exa-clone-spec.md#iii63-binding-rules)) and `D_max` = 10 min of heartbeat age ([§III.10.3](../../exa-clone-spec.md#iii103-enforcement-and-fail-closed)).

## Build

- **Stages.** Most Part III REQs are `S0` (identities, clocks, read sets, publication, removal, effects) or `S1` (KE-facing seams); the contract and invariant lints are `stage: spec` (see REQ-X2-77, REQ-X2-78); the second region is `S5` functional and `S9` at scale (see REQ-X7-01, REQ-X7-02, REQ-B3-36), and the us-west1 DR and witness site is `S9` (see REQ-X6-10).
- **Hardening hooks.** The frame's mechanisms are hardened through the owning rows in [§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks): G5 publication (three replicas with `h_min` binding, a zombie publisher, a lost CAS response), K2 coordination (five voters with partitions; restore with the deny set first) and K3 removal (deny-epoch propagation, fail closed at `D_max`). The invariant harness asserts every unmerged INV row (see REQ-X2-80; [§XV.6](../../exa-clone-spec.md#xv6-the-invariant-harness)).
- **Round 2.** The held-cut activation gate is `S1` with its read-region clause at `S5` (see REQ-X11-01); `TC` binding and the tenant lanes come with SC-031 at `S7`.
- **Open questions** minted by Q-47(13) (ADR-080 item 21): OQ-494, was GAP-III-3 (no transport column in the contracts register; owner the coordinator, [§III.15.3](../../exa-clone-spec.md#iii153-transports-and-edge-completeness-req-x1-03)); OQ-493, was GAP-III-4 (path-prefix probe depth, working cap 8 keys per candidate, PROPOSED and measured at build; [§III.10](../../exa-clone-spec.md#iii10-removal-and-suppression)); OQ-496 (the KE base reader). The second-region-loss headroom now cites the worksheet-v4 spillover recompute in §XII.2.3, which closes OQ-374 (Q-47(16)). The MVCC window and base retention now have worksheet v4 rows (ADR-079 item 15), and P6's KE precondition is bounded by `ke_act_wait_s` (ADR-079 item 1).

## Where to read next

[§III.1.1](../../exa-clone-spec.md#iii11-the-diagram) · [§III.3](../../exa-clone-spec.md#iii3-the-paths-write-read-agentic-and-removal) · [§III.6](../../exa-clone-spec.md#iii6-read-sets-and-read-modes) · [§III.7.2](../../exa-clone-spec.md#iii72-the-protocol-p1p7-g5-implements-viii5) · [§III.7.5](../../exa-clone-spec.md#iii75-the-web--ke-seam) · [§III.10](../../exa-clone-spec.md#iii10-removal-and-suppression) · [§III.15.4](../../exa-clone-spec.md#iii154-the-cross-plane-seams)
