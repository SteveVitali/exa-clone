# ADR-009: Materiality vocabulary (identical / cosmetic / material) with one consumer map; cosmetic refreshes and docs row versions; per-document work after byte-identical reuse

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-D3-03, REQ-D3-05 (amended), REQ-D2-09, REQ-D2-11 (amended), REQ-E2-17, REQ-E2-18, REQ-E2-20, REQ-E1-19 (amended), REQ-B2-08
- **Spec:** Part V (D1 projections, D2 clocks, D3 change classes); Part VI (E2 streaming lane); App. H (worksheet)

## Context

Reconciles Y4-N2, Y5-X6, Y4-N7 and CF-081, and ratifies the closure of CF-077. ADR-031 (the FC-1 emission predicate, X1-G-17) and ADR-051 (corrections, X1-G-47) consume this vocabulary (X2 plan §4 item 2). Evidence class E5.

- **Three definitions of "material"** (Y4 §9.3 N2):
  - `21_D1` D3 keys re-embedding on the exact projection hash first, then on near-identity under B2's Simhash gate. It states that "claim inputs use exact hashes, with no similarity skip, because claims are literal".
  - `22_D2` sets `t_mod.significant` whenever the projection hash changes (§7.1 rule 8; REQ-D2-11). Its stickiness rule 6 instead requires a change "beyond the D1 materiality threshold".
  - `23_D3` D2 defines **identical** (same projection hash), **cosmetic** (hash differs, Simhash Hamming ≤ `h_change` = 3) and **material** (otherwise). Its REQ-D3-05 keys "embedding and claim cascades" on *material*.
  - `16_C2` D4 counts "changed" as a material projection change against the *previous* observation.
- **Contradictions these definitions cause.**
  - REQ-D3-05 (claims on material) contradicts `21_D1` D3 and REQ-E2-17 (claims on the exact claim projection). That is the root of X1-G-17.
  - Y5-X6: `25_E2` D9 says the 44,643/s "metadata-only" refreshes never create row versions, and in the next bullet that the 26,771/s projection-unchanged refreshes do. Since 17,847 + 26,771 ≈ 44,643/s (Y5 §9.3 X-6), the same refreshes are counted both ways. `24_E1` D6(6) and REQ-E1-19 route all 44,643/s to the KV narrow group.
- **CF-077 is already closed.** `35_G1` D8 closed it: the reference-based lexical gate decides per refresh.
- **Pre-reuse throughput** (CF-081, Y4-N7).
  - HLD v1 sizes "parse/extract/classify 88,459 docs/s" (`Y2` §6.2), which is every success.
  - The D notes and `25_E2` §0 size the per-document path after byte-identical reuse: 70,602/s payload-bearing observations, 6.10×10⁹/day (`payload_rows_per_day`). `23_D3` N-1 and `21_D1` E-1b state the same population as 70,579/s.
  - DI-243 and DI-244 propose the worksheet rows.

## Decision

1. **The relation of a new observation `o′` of document `d` to a reference observation `o_ref`.**
   - **Byte-identical** (payload digest equal; `24_E1` D4). This yields a pointer observation. It is resolved before derivation, is never a materiality class, and never creates a `docs` row version (`25_E2` D9; REQ-E2-20; REQ-D3-03).
   - Otherwise, for each D1 projection `p ∈ {main, embed, claim, dedup}` (`21_D1` D3), `class_p(o′, o_ref)` is:
     - **identical**: projection hash equal;
     - **cosmetic**: hash differs and Simhash₆₄ Hamming ≤ `h_change(p)` (PROPOSED 3, `23_D3` D2);
     - **material**: otherwise.
2. **One owner.**
   - D1 owns `ChangeClass@v`: the projection set, the hash and Simhash definitions, `h_change` per projection, and per-host-template overrides (`16_C2` D4 failure mode). It is a versioned definition in the extractor registry (CT-112). `23_D3` D2's thresholds are its initial parameters.
   - A change to it is an X-class gate (`52_K1` D2) and a release-manifest definition component.
   - No consumer defines its own threshold.
3. **Two named references.**
   - `ref = prev` is the immediately previous observation of the same representation. It is used for change-rate estimation.
   - `ref = source` is the observation the consumer's current binding was derived from: the `CARRIED` source (`25_E2` D4; REQ-E2-18; `36_G2` D9). Comparing against the source stops drift from accumulating across carries.
   - A carry also has a maximum age (PROPOSED 90 days, `36_G2` D9).
4. **The consumer map.** This table is the only place a consumer's trigger is defined:

| Consumer | Projection | Reference | Triggers on | Owner |
|---|---|---|---|---|
| `docs` row version; doc→obs overlay; hydration text, highlights, summary | — | — | every payload-bearing observation (not byte-identical) | E2, G5 (`14_B3` D7; `39_G5` §6.1) |
| G-CPU columns (IR, metadata, classes, fingerprints, passages, `lexical`, mentions) | their declared inputs | exact key | any input-key change; otherwise reused by key (`25_E2` D3) | E2 |
| `doc_vec`, `passage_vecs` | embed | source | **material**; identical or cosmetic → `CARRIED` | G2 |
| lexical view key (gate CT-303) | text | source | evaluated on ≥ cosmetic; `CARRIED` unless rare-term additions, nav changes or > 2% mass (`35_G1` D8) | G1 |
| claim extraction and FC-1 emission | claim | prev (exact key) | **any** claim-projection change, cosmetic or material (`21_D1` D3; REQ-E2-17). ADR-031 owns the predicate text and F2's block gate | F2, E2 |
| D3 verdict recompute | dedup + features | exact key | any feature-key change; byte-identical reuses (REQ-D3-03) | D3 |
| C2 change model ("changed since last time") | embed or dedup | prev | **material** (`16_C2` D4) | C2 |
| `t_mod.significant` (extended field) | main | prev | **material** (amends REQ-D2-11's "projection hash changed") | D2 |
| `t_pub` stickiness, rule 6 (INV-45) | main | the observation that set the confident `t_pub` | **material** | D2 |
| `last_material_release` (CT-268, ADR-015); Monitors' `redeliverMaterialUpdates` | embed | source (= the vector gate) | **material**: a material change always re-embeds and re-inserts, so the stamp is segment-resident | G5, I3 |
| corrections reaching the KE and Monitors (X1-G-17, X1-G-47) | claim; embed | as above | ADR-031 and ADR-051 decide, using these classes | — |

   - **REQ-D3-05 amended:** "embedding cascades key on *material*; claim cascades key on the exact claim projection".
   - **REQ-D2-11 amended:** `significant` = a material main-projection change.
5. **Docs row versions** (resolves Y5-X6).
   - Byte-identical refreshes (pointer observations, 17,847/s) never create row versions. They update `t_verified` / `last_verified` doc scalars in the KV narrow group, and G5 applies them as scalar overlays.
   - **Every payload-bearing observation (70,602/s) appends a `docs` row version**: discovery, material, cosmetic (26,771/s), and payload changes whose projection stays identical. Its index-relevant columns are reused or `CARRIED`, so G5 moves only the doc→obs overlay unless a view key changed (ADR-015).
   - `stage_index_touch_per_s` (44,643/s) is split into two rows:
     - `stage_scalar_touch_per_s` = pointer refreshes + tier and score changes;
     - `stage_docobs_overlay_per_s` = payload-bearing refreshes of served documents whose view keys are unchanged.
   - `25_E2` D9's metadata-only bullet and `24_E1` D6(6) / REQ-E1-19 are amended: "the pointer touches and scalar changes rewrite no document fragment; cosmetic refreshes append row versions".
   - The docs append rate stays ≈ 1,103 payload rows per shard per second (`27_E4` §0, which already assumed it).
6. **Per-document work after byte-identical reuse** (CF-081, Y4-N7). These are DI deltas to ADR-054:
   - **DI-243:** `stage_parse_per_s` = `payload_rows_per_day` ÷ 86,400 = 70,602/s, replacing `success_per_s` (88,459/s). `proc_vcpu` ≈ 2,118 at 30 ms.
   - **DI-244:** `ke_docs_per_day` = (`discovery_fetch_per_day` + `refresh_per_day` × `claim_projection_change_fraction`) × `ke_extract_fraction`. The fraction is 0.70 (conservative; range 0.25–0.70), giving ≈ 6.10×10⁸/day.
   - 70,579/s and 70,602/s name **one** population (`payload_rows_per_day`, 6.10×10⁹/day; they differ by rounding). Consumers cite the id, not a number.
   - HLD v2 restates "parse/extract/classify 88,459 docs/s" as 70,602/s mean, ≈ 91,752/s at the ×1.3 peak (`23_D3` N-1).
7. **Content-store write rate** (a consequence of item 5; DI delta):
   - **At home.** Every payload-bearing version advances the content head (`25_E2` D9), so home-region content writes are ≈ 70,602/s × 3.5 KB ≈ 247 MB/s, not the ≈ 72 MB/s of `24_E1` D7, which counts 20,668/s.
   - **Per read region.** The writes are the served-set changes: ≈ (20,668 + 26,771)/s × 3.5 KB ≈ 166 MB/s.
   - The population per region (350 TB) is unchanged; only churn and GC volume rise. These are E5 arithmetic figures, to be measured.

## Consequences

- **Good.**
  - One definition and one table: ADR-031 and ADR-051 can state their predicates in these terms.
  - X1-G-17's contradiction is resolved in the direction `21_D1` D3 and REQ-E2-17 already took (claims are literal).
  - Search never shows text more than one cosmetic change stale. Expensive work (embedding, claims) still never runs for byte-identical refreshes, so INV-24 holds.
  - Carries cannot drift, because comparisons are against the source.
  - CF-081's GPU and CPU savings are booked once: −20% parse vCPU and −20% to −50% of KE GPU (`25_E2` §0).
- **Costs.**
  - A cosmetic body edit (a counter, a "last updated" line) no longer sets `t_mod.significant`. A recency prior may therefore under-weight a real small edit. This is accepted for resistance to freshness spam (`22_D2` FD-8).
  - The content-store write rate rises about 3.4× at home and about 2.3× per read region, a bandwidth and GC delta with no shape change.
  - Amended text: REQ-D3-05, REQ-D2-11, `25_E2` D9, `24_E1` D6(6) and D7, REQ-E1-19, and the worksheet's touch rows.

## Alternatives considered

- **(a) Two classes, changed and unchanged (B2's REQ-B2-08 reading).** Either Search stays one material change stale (cosmetic treated as unchanged, CF-077), or every cosmetic change re-embeds, which takes the embedding line from 20,668/s to ≈ 47,439/s (≈ 2.3×).
- **(b) Per-consumer thresholds with no shared definition (the status quo).** Three definitions already drifted. Claims, `t_mod` and stickiness disagreed on the same document.
- **(c) `ref = prev` everywhere.** Many sub-threshold edits accumulate against a moving reference, and a carried vector or lexical entry drifts arbitrarily far from its text (`36_G2` D9 failure mode).
- **(d) Claims on *material* only (REQ-D3-05 as written).** A few-token correction never reaches the KE (X1-G-17), and claims are literal values.
- **(e) `t_mod.significant` on any hash change (REQ-D2-11 as written).** Injected per-crawl text makes every page look freshly modified.

## Revisit trigger

Reopen this decision if any of the following happens:
- K1's new-literal probe slice, or a semantic-change audit, finds material edits classified cosmetic, for example one changed number (`21_D1` D3 failure mode), above 1% of sampled cosmetic refreshes (PROPOSED);
- the measured cosmetic share (OQ-344) or lexical-gate pass rate (OQ-315) departs from the 45% planning share by more than 15 points;
- a host class games the classes (`16_C2` D4 failure mode) at a rate that per-template `h_change` overrides cannot contain;
- ADR-031 or ADR-051 needs a class that this vocabulary cannot express.
