# ADR-015: Release lineage: the carry-forward and re-insert rule, INV-11 for carried entries, compaction shape, the release-stamp producer (CT-268), pin hot cost, HLD v2 G components and segment transport

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-G3-14 (amended), REQ-G3-15 (amended), REQ-G5-22, REQ-I3-25, REQ-E2-18, REQ-B2-13 (amended)
- **Spec:** Part VIII (G5 build, shard, tier and publish); Part III (INV-11, release contract CT-066); Part X (Monitors consume CT-268); App. H (worksheet)

## Context

Reconciles:
- CF-159, Y7-X2;
- CF-165, Y7-X15;
- Y7-X14;
- CF-141, Y9-X13, OQ-277;
- CF-047;
- Y7-X12;
- Y7-X8.

It ratifies CF-175, CF-176 and OQ-331. The release lineage is the composition's spine on four of five walks (58_X1 F5), so any change to CT-066 is a five-walk change. Evidence class E5.

- **Carry-forward and re-insert (Y7-X2).**
  - `39_G5` D2 / §6.1: re-insert iff a segment-resident view's artifact key changed, otherwise update overlays only. CF-175 is resolved this way.
  - `37_G3` §6.4, D6 and REQ-G3-14 copy the code into a new segment on a carry.
  - `36_G2` D9 writes a carry-forward as a new `DocEmbedding` row with `carry_forward_of`.
  - `35_G1` D8's lexical gate re-inserts 30–60% of cosmetic refreshes (CL-652), which falsifies G5's central estimate that cosmetic refreshes are overlay-only (CF-159).
  - None of these notes states which key the vector view presents under a carry: the new row's key or the source key.
- **INV-11 under carries (CF-165, Y7-X15).** INV-11's strict per-result agreement conflicts with reusing unchanged embeddings. `36_G2` and `35_G1` §6.6 rely on recorded carries (`carry_forward_of`, `CARRIED`), and 58_X1 met carried entries on walk d.
- **Compaction (Y7-X14).** `37_G3` D6 uses a monolithic base step (T2 base about every 2 weeks). `39_G5` D9 uses a tiered, capped base (≤ 2²⁸ ordinals; DI-452), because a monolithic T2 rewrite moves 7.2 TB per shard at once.
- **Release stamps (CF-141, OQ-277, Y9-X13).**
  - `14_B3` D10's Monitor window assumes a per-document `first_visible_release`. `48_I3` CT-I3-9 (CT-268) also asks for `last_material_release`, as range-filterable integers. No G4/G5 note produces either.
  - I3's fallback, publication-date windows, is weaker and disclosed (`48_I3` D12).
  - Walk e shows a space switch must not create false "new" items (CF-141 note).
- **Pins (CF-047).** `11_B1` D9's 7-day pin would cost 0.7%–35% of the hot footprint (`14_B3` N5). `39_G5` D7 serves pins from the segment store through a pin pool, ≈ $4–6k/month per region (CL-688; ≈ $3.5–5.3k on GCS Standard at $0.020/GiB, ADR-075).
- **Transport (Y7-X8; CF-176, OQ-331 resolved).** HLD v1's Regions row says "ship rows, rebuild segments in-region" (`Y2` §6.2). `39_G5` D8 replicates content-addressed segments under Q-38 C2.
- **HLD v2 drawing (Y7-X12).** HLD v1 §4.1 omits the stats lookup (CT-304), the serving directory (CT-327), the pin pool (CT-331), the segment store and the tier-routing summary (CT-330).

## Decision

1. **The re-insert rule and the carried view key** (closes Y7-X2 and CF-159; ratifies CF-175).
   - **The rule.** A new row version (d, o′) **re-inserts iff** some segment-resident view's key for o′ differs from the indexed entry's key. Otherwise only the doc→obs overlay moves to o′ (`39_G5` D2, §6.1).
   - **Under a carry, the view key is the carried source key.** `25_E2` D4 already says "`CARRIED`: identity = the carried key".
     - Vector view: the key of the source `DocEmbedding` named by `carry_forward_of` (`36_G2` D9).
     - Lexical view: the output of the G1 gate (CT-303). `CARRIED` gives the source lexical key; a re-insert verdict gives the new key.
   - **REQ-G3-14 aligned with G5 D2.** A carry-forward does not copy the code into a new segment. Codes are copied only when the document re-inserts because another view's key changed, and they are never re-embedded.
   - **G5's central volume** (DI delta to ADR-054). New segment bytes = 6.8 TB/day + s × 10.1 TB/day, where s is the lexical-gate re-insert share of cosmetic refreshes.
     - Planning value s = 0.45, band 0.30–0.60 (CL-652).
     - New bytes: ≈ 11.3 TB/day per copy (band 9.8–12.9).
     - Written after merges (W = 4–6): ≈ 45–68 TB/day per copy (band 39–77).
     - Cross-region transfer per secondary: the same bytes, ≈ $27–41k/month (band $24–47k) at $0.02/GB on v1; ≈ $25–38k (band $22–44k) at GCP's $0.02/GiB within North America (price book v2, ADR-075).
     - These are E5 arithmetic on `39_G5` §1.2 and §1.4, and OQ-315 / OQ-344 measure them.
2. **INV-11 for carried entries** (closes CF-165 and Y7-X15). This is one proposed refinement, added after INV-11's per-document and per-result agreement clauses:
   > A view entry represents observation o of document d when its key equals the key derived for (d, o), **or** when its binding is a recorded carry (`CARRIED(from = (d′, o_src), gate g)` for any view; `carry_forward_of` for vectors) whose gate g accepted o against the source o_src (ADR-009, `ref = source`). Lineage resolves to o_src (INV-5). Text, highlights and summary come from o (`14_B3` D7). The only cross-document carry is an indexed D3 secondary's dense vector, which carries its cluster canonical's key (`23_D3` §7.4 D6) and is recorded the same way.
3. **Compaction shape** (closes Y7-X14).
   - Adopt `39_G5` D9.
     - **Levels:** L0 every Δ → L1 (10 min) → L2 (1 h) → a tiered base of about 10 similar-size segments.
     - **Caps:** ≤ 5% of shard RAM and ≤ 2²⁸ ordinals per segment.
     - **Trigger:** dead fraction ≥ 15%, or delta ≥ 10% of the base.
     - **Admission:** ≤ 2 concurrent large merges per node, with the transient ≤ 10% of node RAM.
     - **Delete catch-up** is applied before an output's first reference (CT-328).
   - Merges are k-way on the sort key (ADR-013).
   - **Amended text:** REQ-G3-15 (the "≤ 5% of the shard" transient becomes G5's admission rule) and `37_G3` §6.4 / D6 cadence. OQ-G3-9 is closed.
4. **The release-stamp producer** (closes CF-141, OQ-277 and Y9-X13; assigns CT-268).
   - **Owner.** The producer-owner is **G5**. G4 owns the encoding: range-filterable u32 columns on the release clock in the filter view. They fit inside G4's 96 B per-document metadata line (≈ 50 B used, `38_G4` §2.2), so no new RAM line is needed.
   - **Semantics per `doc_key`** (ADR-008):
     - `first_visible_release` is the first release whose membership adds d as served, per CT-356's first `add`. It is **never reset**: not by a tier or bucket move, a re-insert, compaction, a structural rebuild, a space switch, or eviction and readmission.
     - `last_material_release` is the release that first indexed d's most recent version classed *material* by ADR-009's vector gate. A material change always re-inserts, so both stamps are segment-resident and need no overlay.
   - **Production.**
     - G5 writes the stamps at P2 from the coordinator's membership state.
     - Builders carry them into every rebuilt or merged segment from the previous release's filter view.
     - CT-356, the membership change log, is the source of truth for audits and rebuild-from-rows.
   - **Consumer.** I3 reads the stamps through H2: `first_visible_release ∈ (r_prev, r_now]`, with an optional `∨ last_material_release ∈ W` (REQ-I3-25).
   - **Corrections.** Re-delivery after cosmetic corrections (X1-G-47) is ADR-051's decision. The constraint from here: a stamp that moves on a non-re-inserting version must be a scalar overlay that G4 can filter on. That is a cost on G4's filter path, so prefer a seen-set content key in I3 if it suffices.
5. **Pins and their hot cost** (closes CF-047).
   - Adopt `39_G5` D7. Every in-sync replica keeps the last 15 min of releases servable (INV-164).
   - Pins up to 7 days are served by a regional **pin pool** from the segment store. The pool has a local cache, its own admission (a J1 `BATCH` class) and no latency-tier promise. Superseded segments over 7 days are ≈ 190–290 TB per region, ≈ $4–6k/month (≈ $3.5–5.3k on price book v2).
   - Nothing beyond the window is held hot.
   - `11_B1` D9's contract stands: a 7-day pin, and `409 RELEASE_NOT_RETAINED` past it.
   - Pin-class sizes (OQ-066) belong to frame-capacity-cost.
6. **Segment transport** (closes Y7-X8; ratifies CF-176 and OQ-331).
   - Adopt `39_G5` D8 (Q-38 C2):
     - global, immutable, region-independent, content-addressed manifests;
     - segments replicated into each region's segment store, with activation per region;
     - a compaction output referenced only after every serving region has staged it;
     - rebuild-from-rows kept as an audit and disaster fallback only.
   - The bandwidth-constrained variant ships L0s and compacts locally with checksum verification.
   - **HLD v2's Regions row:** "replicate segments, ≈ 45–68 TB/day per secondary (≈ $25–38k/month on price book v2)", replacing "ship rows, 11.5 TB/day". `13_B2` D8 and REQ-B2-13 are amended.
7. **HLD v2 G components** (closes Y7-X12). They are drawn inside the existing web-index boxes with no shape change (Y7 §4.4):
   - the per-region segment store (`39_G5` D8, D12);
   - the serving directory (CT-327);
   - the pin pool (CT-331);
   - the term-statistics lookup (CT-304);
   - the tier-routing summary on the router tier (CT-330);
   - the compaction planner (CT-328);
   - the release-membership change log (CT-356).

## Consequences

- **Good.**
  - Carried entries satisfy INV-11 by rule, not by exception, and lineage still resolves to real text.
  - Monitor windows get a producer. Walk e's "no false new items" property becomes a stated invariant of the stamp: never reset.
  - Pins cost object storage, not RAM.
  - One release id means identical bytes in every region, which keeps hedges and pins deterministic (INV-157).
- **Costs.**
  - Segment write volume and inter-region transfer rise ≈ 1.66× over G5's original central estimate: about +$11–17k/month per secondary (≈ +$10–16k on price book v2).
  - The stamps add 8 B/doc to the filter view's metadata line.
  - Text amendments: REQ-G3-14, REQ-G3-15, `37_G3` §6.4 / D6, `13_B2` D8, REQ-B2-13, INV-11, CT-066 (stamp columns named in the filter-view readiness) and the HLD v2 drawing.

## Alternatives considered

- **Re-insert:**
  - (a) Re-insert on every new row version (`37_G3` §6.4 as written): up to +10.1 TB/day for no recall gain (`39_G5` D2 (c)).
  - (b) A carry presents the new row's key. Every carry would then force a re-insert, which collapses the overlay path.
- **INV-11:**
  - Strict per-result agreement, which re-embeds every refresh, about 4× the embedding work (`36_G2` D9 (a)).
  - Silent reuse with no record, which breaks INV-5 lineage (`36_G2` D9 (b)).
- **Compaction:** a monolithic base, with a 7.2 TB rewrite per T2 shard and a u32 ordinal ceiling (`39_G5` D9 (a)).
- **Stamps:**
  - (a) A publication-date window (`48_I3` D12). It misses late-indexed pages and re-delivers re-dated ones.
  - (b) Stamps in the scalar overlay. Every Monitor filter would become overlay-aware for no benefit, because both stamps change only when a document is (re-)inserted.
  - (c) Reset on re-insert. A space switch or a tier move would create false "new" items (walk e).
- **Pins:** held hot (up to 35% of hot RAM), or replayed from rows (minutes of compute per pin, and rows are kept only 24 h) (`39_G5` D7).
- **Transport:** ship rows and rebuild per region (`13_B2` D8), so N regions get N chances to diverge. Region-parameterised manifests, under which one release id means different bytes (`39_G5` D8 (d)).

## Revisit trigger

Reopen this decision if any of the following happens:
- the measured lexical re-insert share falls outside 0.30–0.60, or segment bytes written exceed 77 TB/day per copy;
- the link to the second region stays below the L0 rate for more than a day;
- the pin pool's admission rejects K1 replay campaigns for more than a week;
- Monitors report false "new" items, which would indicate a stamp reset;
- a product requires a stamp that moves on cosmetic changes (ADR-051).
