# ADR-035: Candidate pipeline order: filter and deny inside `Fuse`, collapse before rank assignment, one owner of band-1 containment and its notice, duplicate and same-site behaviour

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-076 (Q-44, review-gate amendments)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-H3-05, REQ-H3-06, REQ-H3-07, REQ-H3-08, REQ-H3-14 (amended), REQ-H3-16, REQ-H3-17, REQ-H3-19, REQ-H3-20, REQ-H4-15, REQ-H4-20, REQ-H5-17 (amended), REQ-H2-10, REQ-B4-07, REQ-H1-11; INV-20, INV-50, INV-112, INV-116; items CF-128, CF-129, CF-130, Y8-X4, OQ-121, OQ-247, OQ-248, OQ-124
- **Spec:** Part IX (H2 operator catalogue and plan diagram; H3 fusion; H4 bands; H5 hydration order); Part I (Search and Find Similar contract notes: duplicates, same-site, `alternates[]`)

## Context

Four notes, written in parallel, place the candidate pipeline's correctness steps differently.

- **CF-129.** `41_H2` §5.2 draws a linear `Fuse → HardFilter → DenyFilter → Dedup/Collapse`. `42_H3` D6 and D13 run the hard-filter re-check and the deny filter **inside** `Fuse`, after the per-generator merge and before any rank or cut.
- **CF-128.** `23_D3` D6 collapses near-duplicates "after fusion" and keeps the highest fused score. `42_H3` F11 shows that syndicated secondaries tie exactly in the dense list: an n-copy cluster consumes n − 1 dense ranks of every document below it unless collapse precedes rank assignment.
- **CF-130 and Y8-X4.** Band-1 containment (the exact literal of a QC-02 identifier or a quoted span) is placed three ways:
  - by H5 on hydration (`42_H3` D8);
  - by H4 at pair construction (`43_H4` D10, REQ-H4-15);
  - by H5 again on hydrated text (`44_H5` D6, REQ-H5-17, written without H4's note).

  Both MUST REQs emit `RESTRICTIONS_RELAXED` when band 1 empties.
- **Fidelity unknowns.** Exa's behaviour on syndicated duplicates (OQ-121, extending OQ-027) and on same-site crowding (OQ-247) is unknown, and a probe needs a Q-12 key grant. Find Similar excludes the source's near-duplicate cluster; whether the reference does is undocumented (OQ-248). `alternates[]` (collapsed members) is offered as an `extended` candidate (OQ-124, `23_D3` OQ-D3-6).

## Decision

1. **One normative order.** H3 owns the composite `Fuse` node.
   - **At the shard:** filters in-scan through G4's handle; the deny check before the shard's top-k; exact dense ties collapsed by `cluster_id` with δ over-fetch (`42_H3` D6, D13).
   - **At the broker, inside `Fuse`:**
     1. merge per generator across shards and tiers;
     2. **eligibility**: the `HardFilter` re-check on R's metadata, then the `DenyFilter` (E ≥ E_min), with over-fetch;
     3. **collapse keys** (`entity_id` when R marks `represents`, else `cluster_id`, else `doc_key`), with dedup per list and rank renumbering;
     4. fuse (wRRF, C1 CC, or union for QC-06);
     5. elect the representative;
     6. bands;
     7. window (reserved slots, site cap);
     8. emit CT-229.
   - **After `Fuse`:** content reads × W → light rerank (with band-1 containment at pair construction) → heavy → blend → `Hydrate` (read → deny re-check → post-checks → backfill → live replacement → render → highlights → summary → entities; `44_H5` D6) → `Serialize`.
2. **H2's diagram and catalogue follow item 1 (CF-129).**
   - `HardFilter`, `DenyFilter` and `Collapse` remain operators in the CT-223 catalogue. Inside `Fuse` they are **sub-steps of the composite**.
   - H2's type rule 4 is checked on the composite: `HardFilter` precedes any top-k cut, and `DenyFilter` precedes the first top-k cut and follows `Hydrate`.
   - No CORRECTNESS node follows a cut, except the hydration-time deny re-check, which is a second enforcement point, not a move. CORRECTNESS nodes have no fallback (REQ-H2-10).
   - `41_H2` §5.2's diagram is replaced by:

   ```mermaid
   flowchart LR
     GW[J1 gateway] --> AD[H2 admit] --> S0[H1 S0 normalise] --> RC{result cache key R tenant}
     RC -->|hit| DF0[deny filter at read] --> OUT[respond]
     RC -->|miss| BIND[bind read set] --> CL[H1 classify and plan]
     CL --> SC[scatter T0 T1 T2: filters in-scan, deny before shard top-k]
     CL --> GEN[class generators]
     SC & GEN --> FU["Fuse (H3): merge, eligibility (hard filter + deny), collapse, fuse, elect, bands, window"]
     FU --> CR[content reads x W] --> LR[light rerank + band-1 containment] --> HR[heavy rerank + blend]
     HR --> HY["Hydrate (H5): deny re-check, post-checks, backfill, render, highlights"] --> SER[serialise] --> OUT
   ```
3. **Collapse after eligibility and before rank assignment (CF-128).**
   - `23_D3` D6's sentence reads: *fusion collapses by collapse key after hard filters and deny, before rank assignment; the representative is the member with the best fused score, the canonical on ties, then the lowest `doc_key`.* D3's representative rule survives as the tie-break.
   - Indexed secondaries stay indexed, so a domain- or date-restricted query still finds its only matching copy.
   - INV-50 is refined to *filter before collapse, and collapse before rank assignment*. INV-116 is enforced at step 3.
4. **Band-1 containment has one owner (CF-130, Y8-X4).**
   - H4 verifies containment when it builds pairs, on the memoised stored text of the **indexed** observation, and demotes a failure to band 2 before scoring (`43_H4` D10, REQ-H4-15).
   - When a declared band 1 empties, H4 sets `band1_relaxed` in `RankedList` (CT-233). H2's `Serialize` emits **one** `RESTRICTIONS_RELAXED` (`11_B1` D15: one entry per code).
   - REQ-H5-17 is recast: *H5 re-checks containment of the returned head on the same memoised text as an assertion; a mismatch is a span error and a K2 alarm, never a second demotion or a second notice.*
   - `42_H3` D8's sentence "checked on the hydrated observation by H5" and REQ-H3-14's "verified containment on the hydrated observation" both read "verified by H4 at pair construction on the indexed observation's stored text".
   - Live-replacement content (`maxAgeHours`) never changes band membership, because ranking reads indexed text only (INV-122).
5. **Duplicates (OQ-121, OQ-124).**
   - Syndicated near-duplicates are collapsed by default: filter before collapse, indexed secondaries, one result per key.
   - At C1, `extended` adds `results[].alternates[{id, url}]`: other eligible, servable members of the result's collapse key seen in this execution, at most 5, taken after the deny filter. It is never present in `compat`. Members that failed a filter or are suppressed are never named.
   - Fidelity is checked by the Q-12 probe batch (OQ-027). The default stands until a probe contradicts it.
6. **Same-site (OQ-247).**
   - A soft cap of ⌈W/4⌉ per `site_id` (eTLD+1 under the Public Suffix List) applies **inside the rerank window**, and overflow goes to the backfill tail (`42_H3` D7). The cap is off for QC-01, for entity-backed categories, for `includeDomains` with ≤ 3 sites, for a `site:` literal, and for docs-site QC-09.
   - The display post-stage `SiteCrowd(m)` (H4 D13, REQ-H4-20) is **off in `compat`**.
   - Fidelity is checked by the same probe batch.
7. **Find Similar excludes the source cluster (OQ-248).** It excludes the source `doc_key` and the members of its near-duplicate cluster. `excludeSourceDomain` excludes results whose `host_id` equals the source's (hostname-exact). `score` stays the calibrated cosine (`42_H3` D10). This is a compatible divergence, because ranking is not contract.
8. **Two cross-cluster texts are confirmed here.**
   - **Score completion.** ADR-013 item 5 is confirmed as H3's C1 default: the CC step at step 4 completes lexical scores **on T0 + T1 candidates only**. A T2 candidate carrying a `score_bound` enters fusion as a single-list item through the RRF path. T2 completion stays an H3 option behind a K1 slice gate, with its reads booked to ADR-014's T2 IOPS line.
   - **INV-116.** ADR-027's refinement is ratified: *no two returned items share a `doc_key` or `cluster_id`; within bands ≥ 1, no two share a represented entity; a band-0 KE statement item is keyed by its entity page's `doc_key`.* Step 3 enforces it, and the shard identity reading is ADR-008's.

## Consequences

- **Good.**
  - Ranks never depend on ineligible items, duplicates never consume ranks, and a known violation is never returned without a notice (`12_B4` D9; INV-8).
  - Exactly one component decides band 1 and exactly one emits its notice. The two MUST REQs no longer conflict.
  - H2's diagram agrees with H3's composite and with the type checker.
- **Bad.**
  - `Fuse` now does more than its name says: it is the eligibility boundary as well as the fusion. The span schema (CT-225) records each sub-step so that replay can explain drops (CT-231).
  - Collapse by default may diverge from Exa if Exa returns syndicated copies separately (the OQ-027 fidelity risk). `extended` callers can still see the copies through `alternates[]`.
- **Text amended (the coordinator folds):** `41_H2` §5.2 and the CT-223 catalogue note; `23_D3` D6; `42_H3` D8 and REQ-H3-14; REQ-H5-17; INV-50 wording; INV-116 (ADR-027's text); CT-229, CT-230 and CT-233 field notes (`band1_relaxed`).

## Alternatives considered

- **A linear post-fusion filter chain (`41_H2` §5.2 as drawn).** Rejected: ranks would depend on ineligible items, and windows under-fill (`42_H3` D13 option a).
- **Collapse after fusion (`23_D3` D6 as written).** Rejected: syndicated copies tie exactly in the dense list and eat ranks (`42_H3` F11).
- **H5 verifies band 1 after rerank (`42_H3` D8 as written).** Rejected: band 1 is reranked with items that will be demoted, which wastes heavy slots and reorders twice (`43_H4` D10 option a).
- **Both H4 and H5 own the demotion and the notice.** Rejected: two MUST owners of one wire notice, and possibly two notices.
- **A Google-style hard display cap of 2 per site.** Rejected: it changes what agents receive on fidelity-unknown behaviour, and it is wrong for docs-site queries.
- **Find Similar keeps the source's copies.** Rejected: it returns the page the caller already has.

## Revisit trigger

- The Q-12 probe batch shows that Exa returns syndicated duplicates separately (OQ-121), or crowds same-site results (OQ-247), in a way agents depend on. The `compat` defaults are then reviewed.
- K1's per-class slices show cap-overflow items winning in more than 5% of top-10s.
- A cluster-size regression triggers H3's `cluster_suspect` alarm in more than 0.01% of executions.
- G2 or B1 decides that `alternates[]` should be in `compat`.

- **Amended by:** ADR-080 (item 31; Q-46(b), `76_X14` D2): Find Similar in `compat` excludes only the source `doc_key`, removed before the shard's tie collapse; the source's cross-host cluster members are ordinary candidates, and `extended` keeps the cluster exclusion. The Alternatives' "Find Similar keeps the source's copies" is adopted for `compat`. Item 1 also rewrites the Consequences and revisit-trigger texts that ADR-076 item 1 gave this ADR (no per-key copy cap).

- **Amended by:** ADR-081 (item 2; Q-51): the Context's Find Similar sentence no longer cites a live-API observation; the Q-12 probe batch named in items 5 and 6 and the revisit trigger runs only with the reference provider's written permission.
