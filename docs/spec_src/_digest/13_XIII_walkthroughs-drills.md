# Digest — Part XIII: End-to-end walkthroughs and failure drills

*Companion digest (ledger row O8, Q-43(d)). It restates nothing new and the full spec governs wherever the two differ. Links point at headings of the assembled full spec, `docs/exa-clone-spec.md`. Values are worksheet v4 · price book v2, design point unless marked (the walks' lines are unchanged from v3).*

## What this Part owns

Part XIII follows six concrete objects through the composed system, hop by hop, against HLD v2, naming at each hop the owning section, the contracts produced and consumed, the invariants kept and the lanes started or ended ([§XIII.0](../../exa-clone-spec.md#xiii0-how-the-walkthroughs-work)). The walks are (a) one URL from discovery to a cited search result, (b) one entity from a vendor row and a web page to an entity answer, (c) one Websets job cancelled mid-flight, (d) one correction and one takedown, (e) one embedding-model migration under live traffic and, added at G4 (Q-47(16); ADR-080 item 24; OQ-481 closed), (f) one tenant-private corpus document from ingest to delete with a cross-tenant canary ([§XIII.9](../../exa-clone-spec.md#xiii9-walk-f-one-tenant-private-corpus-document-from-ingest-to-delete-with-a-cross-tenant-canary); walks (a)–(e) in [§XIII.1](../../exa-clone-spec.md#xiii1-walk-a-one-url-from-discovery-to-a-cited-search-result)–[§XIII.5](../../exa-clone-spec.md#xiii5-walk-e-one-embedding-model-migration-under-live-traffic)). It records what only the composition shows, eight cross-walk findings and seven decision clusters with their closing ADRs ([§XIII.6](../../exa-clone-spec.md#xiii6-what-only-the-composition-shows-cross-walk-findings-and-dispositions)), the invariants each walk exercised ([§XIII.7](../../exa-clone-spec.md#xiii7-invariants-exercised-per-walkthrough)), and the whole-system drill catalogue, which composes the plane sections' drills and defines none of its own ([§XIII.8](../../exa-clone-spec.md#xiii8-the-whole-system-failure-drill-catalogue)). Its REQs are end-to-end obligations run as golden tests; the plane sections implement the hops.

## Contracts

Part XIII defines no contract. It proves contract chains end to end and relies on these instruments (owners per [§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398)):

| CT | Role in the walks | Owner | Anchor |
|---|---|---|---|
| CT-156 | propagation stamp emitted at every hop of a golden walk | E4 | [§XIII.0](../../exa-clone-spec.md#xiii0-how-the-walkthroughs-work) |
| CT-355 | URL dossier query; reports a failed walk's first blocking stage | K2 | [§XIII.0](../../exa-clone-spec.md#xiii0-how-the-walkthroughs-work), [§XIII.1](../../exa-clone-spec.md#xiii1-walk-a-one-url-from-discovery-to-a-cited-search-result) |
| CT-360 | drill catalogue and results, with cadences | K2 | [§XIII.8](../../exa-clone-spec.md#xiii8-the-whole-system-failure-drill-catalogue) |
| CT-033 → CT-287 → CT-047 → CT-270/221/016 → CT-273/271 → CT-277 → CT-043 → CT-274/060 | the twelve-contract cancel chain of walk (c), every hop owned | various | [§XIII.3](../../exa-clone-spec.md#xiii3-walk-c-one-websets-job-with-cancellation) |

Walk (a) touches CT-077…CT-079, CT-084, CT-089, CT-332, CT-333, CT-335 (discovery), CT-090, CT-092, CT-074 (fetch and observation) and CT-149, CT-135, CT-122, CT-016, CT-306 (processing) before publication and serving ([§XIII.1](../../exa-clone-spec.md#xiii1-walk-a-one-url-from-discovery-to-a-cited-search-result)).

## Invariants

- **INV-2** (versioned, idempotent derivation) is the only invariant kept on all five original walks with no caveat ([§XIII.7](../../exa-clone-spec.md#xiii7-invariants-exercised-per-walkthrough)).
- **INV-4** (removal dominates) carried the most risk, through derived copies the deny set never saw; it never failed through the deny set itself (finding F2, [§XIII.6](../../exa-clone-spec.md#xiii6-what-only-the-composition-shows-cross-walk-findings-and-dispositions)).
- **INV-11** (one read set) carried risk through cross-stack seams and model-set switches ([§XIII.7](../../exa-clone-spec.md#xiii7-invariants-exercised-per-walkthrough)).
- Walk-specific: (a) INV-26, INV-63, INV-116, INV-17; (b) INV-1, INV-17, INV-7, INV-20, INV-21; (c) INV-133, INV-135, INV-137, with INV-138 log-ordered billing kept; (d) INV-91, INV-68, INV-136, INV-29, INV-72 kept; (e) INV-3, INV-65, INV-161, INV-164, INV-59, INV-173; (f) INV-205, INV-206, INV-207, INV-147 and INV-186 as Q-46(e) scopes it (no hold defers a tenant's own delete), with no column in the per-walk table because it was added at G4 ([§XIII.7](../../exa-clone-spec.md#xiii7-invariants-exercised-per-walkthrough)).

Texts are in [§III.14.3](../../exa-clone-spec.md#iii143-the-register-inv-1--inv-210).

## Key decisions

These are the convergence rulings the walks forced. Each closes walker items (X1-G-…) for HLD v2.

| Decision | Alternative rejected | Basis |
|---|---|---|
| G5 owns the entity-page renderer and its record CT-378 | an unowned renderer (blocker X1-G-01) | ADR-026; [§XIII.2](../../exa-clone-spec.md#xiii2-walk-b-one-entity-from-a-vendor-row-and-a-web-page-to-an-entity-answer) |
| Removal reach into rendered copies: the field-level hydration filter on `support_sources` is the authority; whole-page suppression only where provenance is absent | whole-page suppression as the only mechanism | ADR-049; D-R1; [§XIII.6](../../exa-clone-spec.md#xiii6-what-only-the-composition-shows-cross-walk-findings-and-dispositions) |
| Cancel: the cancel event commits before the acknowledgement, later step commits are fenced on state, and the invoice is the steps committed before the cancel `seq` | billing results that land after the cancel (they become unbilled orphan verdicts) | ADR-044; INV-138; [§XIII.3](../../exa-clone-spec.md#xiii3-walk-c-one-websets-job-with-cancellation) |
| Websets money: envelope = min(per-search ceiling, key budget remaining, team available), leased in rolling ≤ 60 s chunks, with a `HOME_OUTAGE` allowance | — (closes X1-G-20, -23, -24, -48) | ADR-043; [§XIII.3](../../exa-clone-spec.md#xiii3-walk-c-one-websets-job-with-cancellation) |
| Migration cutover per region, tier and replica | T0 cut over in place, which does not fit in RAM (blocker X1-G-02) | ADR-016; [§XIII.5](../../exa-clone-spec.md#xiii5-walk-e-one-embedding-model-migration-under-live-traffic) |
| Embedding follows admission, so the migration's dual-write covers admitted rows only | embedding before admission, which multiplies the steady line and the dual-write | ADR-010; finding F8; [§XIII.6](../../exa-clone-spec.md#xiii6-what-only-the-composition-shows-cross-walk-findings-and-dispositions) |
| One `doc_key` per member document | per-walker `doc_key` readings that split the takedown's literal scope | ADR-008; finding F4; [§XIII.6](../../exa-clone-spec.md#xiii6-what-only-the-composition-shows-cross-walk-findings-and-dispositions) |
| Edge completeness: every producer–consumer contract names a transport and one owner, closing unowned edges as a class | fixing unowned edges one at a time | see REQ-X1-03; finding F3; [§XIII.6](../../exa-clone-spec.md#xiii6-what-only-the-composition-shows-cross-walk-findings-and-dispositions), [§III.15.3](../../exa-clone-spec.md#iii153-transports-and-edge-completeness-req-x1-03) |
| Walk (f) composes on §XI.3 as the ratification amends it and finds no new item: it re-traces the round-2 findings G4 closed (holds against a tenant delete, narrowed by Q-50 to keep legally preserved copies sealed; the quote purge and copy class 35, deletes during a home loss, the tenant fetch, tenant KE pins, `lite` and corpora), with variants V1–V8 each exercising one ratified rule | a new walk-level ruling | Q-46(e), (f), (h); Q-47(2), (4)–(6), (8); ADR-080; [§XIII.9](../../exa-clone-spec.md#xiii9-walk-f-one-tenant-private-corpus-document-from-ingest-to-delete-with-a-cross-tenant-canary) |
| Lane sums are upper bounds from per-lane targets, never composed percentiles | adding per-segment quantiles | ADR-059 item 4; [§XIII.0](../../exa-clone-spec.md#xiii0-how-the-walkthroughs-work) |
| Walk (a)'s syndicated-duplicate variant: collapse still runs before rank assignment, so the copy takes no rerank-window slot; `compat` then returns the cross-host copy after its representative, with no per-key cap, and `extended` one result with `alternates[]` | collapsing the copy in both profiles (round 1); the ≤ 5 cap (round 2) | Q-44(a); ADR-076 item 1 as amended by ADR-080 item 1 (Q-46(a)); [§XIII.1](../../exa-clone-spec.md#xiii1-walk-a-one-url-from-discovery-to-a-cited-search-result) |

## Numbers

| Quantity | Value | Line id | Anchor |
|---|---|---|---|
| L1i fresh class, p50 · p99 (walk a) | 120 s · 300 s | `H:slo_l1_fresh_p50_s` · `H:slo_l1_fresh_p99_s` | [§XIII.1](../../exa-clone-spec.md#xiii1-walk-a-one-url-from-discovery-to-a-cited-search-result) |
| `auto` p50 allocation against target (walk a) | 525 ms · 1,000 ms | `H:bud_auto_sum` · `H:slo_auto_p50` | [§XIII.1](../../exa-clone-spec.md#xiii1-walk-a-one-url-from-discovery-to-a-cited-search-result) |
| Answer `standard` p50 (walk a) | 2,000 ms | `H:slo_answer_p50` | [§XIII.1](../../exa-clone-spec.md#xiii1-walk-a-one-url-from-discovery-to-a-cited-search-result) |
| Served documents · vectors in the migration (walk e) | 1.00×10¹¹ · 1.06×10¹¹ | `H:served_docs` · `H:vectors_total` | [§XIII.5](../../exa-clone-spec.md#xiii5-walk-e-one-embedding-model-migration-under-live-traffic) |
| Peak executions during the migration (walk e) | 11,151 exec/s | `H:exec_peak` | [§XIII.5](../../exa-clone-spec.md#xiii5-walk-e-one-embedding-model-migration-under-live-traffic) |
| Migration lifecycle: duration · cost | 247 h · $1.32M | `H:migration_lifecycle_h` · `H:migration_lifecycle_usd` | [§XIII.5](../../exa-clone-spec.md#xiii5-walk-e-one-embedding-model-migration-under-live-traffic) |
| Space-B T0 views per document (the cutover blocker) | 4,640 bytes | `H:t0_space_bytes_per_doc` | [§XIII.5](../../exa-clone-spec.md#xiii5-walk-e-one-embedding-model-migration-under-live-traffic) |

Walk (f)'s lanes ([§XIII.9](../../exa-clone-spec.md#xiii9-walk-f-one-tenant-private-corpus-document-from-ingest-to-delete-with-a-cross-tenant-canary)): LT1 ingest → searchable p50 10.0 s, p99 60.0 s at home and 120.0 s in us-east4 (`H:slo_lt1_p50_s` · `H:slo_lt1_p99_s` · `H:slo_lt1_p99_second_s`); LT2 delete → invisible p99 30.0 s (`H:slo_lt2_p99_s`); LT3 corpus delete → key destroyed 24.0 h (`H:slo_lt3_h`), all PROPOSED, with a live legal hold changing neither clock; RM1 p99 ≤ 15 min to unbind the corpus. Including a corpus adds ≤ 50 ms to a tier's server-side p99 (REQ-X9-23, PROPOSED, no worksheet line).

Walk targets with no worksheet line: walk (c) cancels at t ≈ 120 s with up to 48 calls in flight (32 verifications, 16 tool calls), and the I4-FD-6 drill expects acknowledgement p99 ≤ 1 s, abort p99 ≤ 5 s and zero dispatches after the cancel ([§XIII.3](../../exa-clone-spec.md#xiii3-walk-c-one-websets-job-with-cancellation), [§XIII.8](../../exa-clone-spec.md#xiii8-the-whole-system-failure-drill-catalogue)); walk (d)'s takedown names the canonical of a 40-mirror cluster ([§XIII.4](../../exa-clone-spec.md#xiii4-walk-d-one-correction-and-one-takedown)).

## Build

- **Stages** (golden tests; see REQ-X4-24 in [§XV.8](../../exa-clone-spec.md#xv8-the-evaluation-harness-as-a-ci-gate)): (a) S0 through Search, then S2; (b) S1, then S2; (c) S3; (d) S0, S1, then S3; (e) e1 at MG-C0, e2 at S5; (f) S7, over the canary corpora and teams of fixture `X9-FX-3`, reported at MG-S7 (ADR-080 item 24; [§XIII.0](../../exa-clone-spec.md#xiii0-how-the-walkthroughs-work)). The golden-walk harness is REQ-X1-01 (`S0`), run as the test-level L5 golden-walk test over the golden corpora ([§XV.5](../../exa-clone-spec.md#xv5-the-test-pyramid-and-deterministic-simulation), [§XV.7](../../exa-clone-spec.md#xv7-golden-corpora-and-the-s0-corpus)).
- **Hardening hooks.** Model-set switches under failure-domain staging are `S8 (simulation at S3)` (see REQ-X1e-13); the second-region cutover REQs are `S5` (see REQ-X1e-03…-05). Drill cadences are §XII.2's: continuous drills daily, the shard-group N−1 drill weekly, AZ evacuation and restore tests monthly, the home-region-loss game day quarterly ([§XIII.8](../../exa-clone-spec.md#xiii8-the-whole-system-failure-drill-catalogue), [§XII.2.9](../../exa-clone-spec.md#xii29-failure-modes--drills)).
- **Drill catalogue.** Twelve whole-system fault scenarios read against HLD v2, seven convergence drills (home-region loss, DR restore with a recent cancel, home loss during a Websets run, I4-FD-6, embedding cutover under traffic, takedown on a mirrored canonical, T2 RAM pressure), K2's catalogue K2-FD-1 … K2-FD-14 (K2-FD-12 withdrawn under Q-43(c)), and walk (d)'s local drills X1d-D1 … X1d-D7 ([§XIII.8](../../exa-clone-spec.md#xiii8-the-whole-system-failure-drill-catalogue)).

## Where to read next

[§XIII.0](../../exa-clone-spec.md#xiii0-how-the-walkthroughs-work) · [§XIII.9](../../exa-clone-spec.md#xiii9-walk-f-one-tenant-private-corpus-document-from-ingest-to-delete-with-a-cross-tenant-canary) · [§XIII.3](../../exa-clone-spec.md#xiii3-walk-c-one-websets-job-with-cancellation) · [§XIII.5](../../exa-clone-spec.md#xiii5-walk-e-one-embedding-model-migration-under-live-traffic) · [§XIII.6](../../exa-clone-spec.md#xiii6-what-only-the-composition-shows-cross-walk-findings-and-dispositions) · [§XIII.6.1](../../exa-clone-spec.md#xiii61-the-per-surface-freshness-table-req-x1-10) · [§XIII.8](../../exa-clone-spec.md#xiii8-the-whole-system-failure-drill-catalogue)
