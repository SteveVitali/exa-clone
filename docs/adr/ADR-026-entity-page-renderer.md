# ADR-026: Entity-page renderer: owner, the `EntityPageRender` contract, `ke_cut` progress rows and paced re-render backfills

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1b-02, REQ-X1b-03, REQ-X1-03, REQ-X1-04 (the provenance half), REQ-X1-09 (the `ke_cut` term), REQ-B3-08, REQ-G5-25, REQ-F5-30, REQ-F5-31; INV-1, INV-2, INV-3, INV-5, INV-9, INV-11, INV-13, INV-17, INV-79, INV-98
- **Spec:** Part VIII (Indexing: G5 build, tier and publication); Part III (contracts map; consistency and freshness model); Part VII (Knowledge Engine: FC-2 production)

## Context

HLD v1 draws "entity-page renderer ◀── FC-2 from the KE" inside the web-index build and publication box (`Y2` §4.1). Path E4 runs FC-2 → renderer → document table → a release that records `ke_cut K_n` (`Y2` §4.3). `14_B3` D9 names the consumer ("the web stack's entity-page renderer, which feeds the document table"), a synthetic observation `obs_id = (entity_id, rev, render_version)` with source class `ke`, and the definition of `ke_cut`. **No note specifies the renderer.** 58_X1 logs it as blocker X1-G-01 (OQ-392; walker id X1b-G-1). The contracts register gives CT-069's consumer no owner row. The unspecified parts are:

1. the owner, and a template registry with a `render_version`;
2. licence and dispute rules at render (INV-79; CF-107);
3. where the synthetic observation lives, and whether INV-1 covers it (E1's `source_class` enum has no `ke`, `24_E1`);
4. D1 IR, D2 metadata and H5 `passages` for a synthetic page;
5. G2 embedding of the page;
6. the page's D3 tier (INV-17);
7. the "KE progress rows" that `39_G5` §5 derives `ke_cut` from (they appear only in its diagram);
8. the population: company 3–7×10⁷ + person ≈ 10⁹ + publication 3.5–5×10⁸ ≈ 1.4–1.6×10⁹ view (a) pages (`Y6` §6.1), with no worksheet row.

Search and Answer bind `K_R = ke_cut` (`14_B3` D4; `33_F5` D5). Every KE fact those surfaces show therefore waits on this unowned hop (58_X1 Verdict 2, F6).

Two more forces act on the same hop:

- **X1-G-09 (CF-212; X1b-G-2).** `32_F4` D9.4 paces a promotion's FC-2 re-renders at ≤ 1× the normal revision rate (≈ 347/s): ≈ 3.3 days at ρ = 0.1% and ≈ 17 days at ρ = 0.5%. It claims live L7 is unaffected. But the promoted revisions share one activation timestamp `ts_b` ("no slot is mixed", `32_F4` D9.2; `33_F5` D11), and `14_B3` D9 defines `ke_cut` as output-complete over every revision with `ke_commit_ts ≤ K_n`. So `ke_cut` cannot pass `ts_b` until the backfill drains. `K_R` then ages past the 45-minute alarm, the ≈ 1 h MVCC window and the `K_floor` delta budget (≤ 69 GB per replica), and KE joins fail loud (`33_F5` F5-F12; `Y6` drill #23). Live revisions after `ts_b` wait behind it too.
- **OQ-214.** The manifest must record `ke_cut` together with the KE definition set `D` (`33_F5` D5, CF-114), and view (d) components are built from CT-207 at `K_n`.

Removal and attribution both need provenance from this hop. ADR-049 adopts 58_X1 D-R1: the field-level hydration filter is the authority wherever the renderer records per-field `support_sources`. ADR-027 gives the ContextPack a KE statement item whose supports and licence flags come from the same record (INV-5, INV-79; X1-G-12).

Constraints: HD-1's feed contracts (the KE never writes the web stack's tables; `14_B3` D9 rejects shared-table coupling); INV-1; INV-17; Q-38 C1 (entity paths are C0); Q-7 (roles, not technologies).

## Decision

**1. Owner.** **G5 owns the entity-page renderer** as a component of web-index build and publication, and owns its contract (point 3). It is the single producer-owner. Its collaborators each keep their own contract:
- F5 produces FC-2 (CT-069) and the render inputs (point 2);
- F1 owns the schema views the inputs are projected through (CT-171, CT-172);
- D3 owns the tier verdict (point 7);
- ADR-054 owns the population rows (point 11);
- K3, through ADR-049, owns the read-time filter that consumes the provenance.

**2. Inputs: FC-2 plus an immutable render-inputs artifact.**
- CT-069's record gains `lane ∈ {live, backfill}` and `cause ∈ {commit, promotion(load_id), render_version}`. Its `render_inputs_ref` is defined as a content-addressed `RenderInputs` artifact that F5 writes in the revision transaction's outbox:
  `RenderInputs{entity_id, type, ns, rev, ke_commit_ts, D, view@v, fields[{path, statement_key@version, value, valid, truth_status, P, margin, fragile, grounding_bucket, supports[{source_key, obs_id, claim_id, group_id, license_class}], alternatives[]}]}`.
- The renderer never queries the KE. A render is a pure function of `(RenderInputs, template@v, licence_policy@v, dispute_rule@v)`, so renders are keyed and replayable (INV-2).
- Volume: ≈ 347 revisions/s × ≈ 4 KB ≈ 1.4 MB/s (PROPOSED size), retained with the revision (`29_F1` §3.6).

**3. The contract: `EntityPageRender`, one new CT.** Provisional id **CT-X2-KB-01**; the consolidator assigns the final id. Producer: G5 (the renderer). Consumers: the observation layer and E2 (the synthetic observation), G5's release coordinator (`ke_cut`), H5 (hydration, the band-0 item, field filtering), K3/ADR-049 (removal), I1 through CT-242 (citations).

```
EntityPageRender {
  entity_id, type, ns, doc_key,                  // doc_key of the entity URL (ADR-008); ns frozen at minting (ADR-028)
  rev, ke_commit_ts, K_read = (ke_commit_ts, D), status: live | merged_into | split | suppressed | deleted,
  render_version = H(template_id@v, view@v, renderer@v, licence_policy@v, dispute_rule@v),
  inputs_ref (RenderInputs digest), lane, cause,
  fields[] { path, statement_key@version, rendered: value | dispute_block | omitted,
             truth_status, fragile, grounding_bucket,
             support_sources[{source_key, obs_id, claim_id, group_id, license_flags, displayable,
                              doc_key?, url_key?, content_digest?}],   // URL-derived probe keys (ADR-049)
             attribution[], span (section ordinal, char range in the rendered text) },
  citations[] { field_path, source_key, obs_id, doc_key?, url_key? },    // the page's printed citations
  licence_decisions[] {path, license_class, decision: render | render_attributed | omit},
  omitted[] {path, reason: non_displayable | disputed_not_leaning | unknown | suppressed_at_render},
  obs_id, payload_digest, t_render, render_deny_epoch                   // the deny epoch the render applied
}
RenderProgress { fc2_partition, live_complete_through (KE ts), at_docs_version V,
                 backfill[{lane_id, cause, outstanding, oldest_ke_ts, projected_drain}], heartbeat_at }
```

Every field's `support_sources` is recorded, displayable or not, because a withdrawal of a non-displayable support can still change a field's status (CF-110 via ADR-028). Citations on the page list displayable supports only.

ADR-049 asked for two additions, and this record includes both:
- the URL-derived probe keys (`doc_key`, `url_key`, `content_digest`), resolved at render time so that hydration never looks up a URL from an `obs_id`;
- `render_deny_epoch`, so that H5 probes only the suppressions added since the render.

The renderer is therefore a removal enforcement point, and it is never more than `D_max` behind the deny epoch.

**4. Licence and dispute at render.**
- A value is rendered only if at least one of its supports is displayable (`display_value`) and was unsuppressed at render time. Verbatim strings need `display_verbatim`.
- `attribution_required` makes the page print the attribution next to the field, and the record lists it in `fields[].attribution`.
- Disputes follow ADR-029. Unknown fields are omitted.
- Every choice is recorded in `licence_decisions[]` or `omitted[]`.
- Render-time filtering is **hygiene**. The **authority** at read time is ADR-049's field filter on `fields[].support_sources` against the current deny epoch, so a licence lapse or takedown never waits on a re-render (RM1 p99 ≤ 15 min holds).

**5. The synthetic observation.**
- The renderer commits each rendered page through the ordinary observation-layer commit (CT-074) with **`source_class = ke`**, an additive value on E1's enum (coordinated with ADR-001). Its identity is `obs_id = H(entity_id, rev, render_version)`. Its clocks are `t_render` (the observation clock) and `ke_commit_ts` (the source clock), per INV-7.
- **INV-1 applies in full:** the observation is immutable, and its only permitted change is a purge.
- The document-table head for the entity page's `doc_key` advances by CAS on `rev`, so a late lower `rev` is stored but never visible (INV-13).
- On a merge, the losing id's page leaves the index through the deletion bitmap. A split mints new pages (`14_B3` D9, unchanged).
- **No feedback loop.** FC-1 never emits `source_class = ke` (ADR-031), so the KE never extracts claims from its own pages. C1 excludes `{entityHost}` from discovery (handed to ADR-006).

**6. D1, D2, passages and embedding.**
- Entity pages flow through the ordinary E2 derivations; there is no side path.
- D1 parses them under a renderer profile (CT-114) that maps field anchors to blocks. Each field's `span` therefore resolves to a CT-113 span locator, which H5 uses for the band-0 first highlight (ADR-027) and ADR-049 uses for field-level filtering.
- D2 metadata comes from the record: `title` = the entity's name, `language` = the render language, category = the type. `t_pub` is null, and `ke_commit_ts` is the page's "as of" date.
- H5 segments the page into passages. G2 embeds it under the materiality map of ADR-009, so a cosmetic re-render does not re-embed.

**7. Tier (INV-17).**
- D3 issues exactly one tier verdict per entity page through its ordinary value plan, with `source_class = ke` as a feature.
- An entity page is admitted for as long as its entity is live. It is never evicted for low value and never clustered with web documents (entity-level dedup is F3's, `23_D3` §0).
- It defaults to T1 when D3 has no demand evidence (PROPOSED).
- A tier move is an add plus a delete in one manifest (`39_G5`).

**8. Progress rows and `ke_cut` (answers OQ-214).**
- The renderer publishes one `RenderProgress` row per FC-2 partition. *Output-complete* means the page's synthetic observation is committed and every required view is complete at `V` (`25_E2` D13). An idle partition advances on FC-2 heartbeats (CT-150 `emitted_through_v`).
- G5 computes `ke_cut K_n = min over partitions of live_complete_through` among rows with `at_docs_version ≤ V_n`. It records `K_n = (ts, D)` in CT-066, where `D` is the KE definition set active at `ts`. View (d) components built from CT-207 at `K_n` must carry vector artifact keys of the same `D`, and the manifest checker rejects a mismatch.
- **Activation precondition.** A region activates release n only when its KE `t_safe` over the join scope is ≥ `K_n.ts`. Otherwise every join would start in `backend_lag`.

**9. The backfill lane: decouple `ke_cut` from backfill renders (resolves X1-G-09 and CF-212; adopts X1b-G-2 option (a)).**
- FC-2 revisions whose cause is `promotion(load_id)` or a `render_version` change go on the **backfill lane**. `ke_cut` advances over the **live lane** only.
- A page may lag its entity's newest `rev` **only on the backfill lane**, by at most **`B_max` = 7 days** (PROPOSED). The page carries its own `rev` and `K_read` in provenance and prints an "as of" line, and `extended` may disclose it.
- A live-lane revision always renders from current inputs and supersedes a pending backfill item, through the head CAS on `rev`.
- **Pacing.** The backfill runs at 1×–3× the normal revision rate (≈ 347–1,041 pages/s), sized to drain within `B_max`. At ρ = 0.1% that is ≈ 1.0×10⁸ revisions, ≈ 3.3 days at 1×. At ρ = 0.5% it is ≈ 5.1×10⁸, ≈ 17 days at 1× and ≈ 5.7 days at 3× (synthesis arithmetic on `32_F4` §1).
- **Overflow fallback (option (b)).** A promotion whose projected drain exceeds `B_max` at 3× is split by F4 into slot batches, each with its own `ts_b`.
- Removal never waits on the backfill, because ADR-049's read-time filter is the authority.
- **Text amendments.**
  - `14_B3` D9: "`ke_cut` = `K_n`, the highest KE timestamp such that every **live-lane** revision with `ke_commit_ts ≤ K_n` is output-complete in the document table at `V_n`. Backfill-lane renders lag by ≤ `B_max` and are disclosed."
  - `14_B3` D4's release-alignment sentence gains "on the live lane".
  - `32_F4` D9.4's claim that "L7 for live updates is unaffected" becomes true under this rule.

**10. Lanes and SLIs.**
- The renderer owns L7 on the live lane: p50 ≤ 10 min, p99 ≤ 60 min (`14_B3` D3).
- A new SLI, `l7_backfill_age`, alarms at `B_max ÷ 2`.
- F5's `now − K_R > 45 min` alarm is unchanged (`33_F5` §7.4). After the decoupling it fires only on a live-lane stall, which keeps the `K_floor` budget (ADR-028) free of backfill lag.

**11. Population and numbers (DI deltas to ADR-054; adopts DI-481 and DI-300).**
- `entity_pages` ≈ 1.4–1.6×10⁹ view (a) pages (company, person, publication), DI-481. Place pages are rendered at `K_now` and not pre-indexed (`33_F5` D13). `product` pages (C3) are outside the design point (ADR-030).
- That is ≈ 1.5% of the 10¹¹ served documents. Their index bytes follow the tier mix of point 7.
- Steady render plus derivation CPU: ≤ 1,041 pages/s × (≈ 5 ms render + ≈ 30 ms parse) ≈ 36 vCPU at the 3× backfill cap (PROPOSED). Re-embeddings are ≤ 5% of the ≈ 20,668 docs/s embedding line, and only transiently.
- The initial render of ≈ 1.5×10⁹ pages is an E5 backfill job on E5's budget (≈ 17 days at 1,041/s), not FC-2 pacing.

## Consequences

- **Good.** Blocker X1-G-01 closes with one owner and one contract (REQ-X1b-02; REQ-X1-03's "exactly one owner").
  - INV-1 and INV-17 explicitly cover entity pages.
  - Removal (ADR-049) and attribution (ADR-027) get the per-field provenance they need.
  - `ke_cut`, and with it `K_R`, keeps advancing during a multi-day promotion (REQ-X1b-03).
  - HD-1's boundary holds: the KE writes only its outbox, and the web stack writes its own tables.
- **Bad.**
  - During a large promotion an entity page's text may trail the `entities[]` payload read at `K_R` by up to 7 days. The lag is bounded and disclosed, and it is a deliberate weakening of `14_B3` D4's "one KE version for page text and payload" on the backfill lane. INV-11's per-result agreement still holds, because a page result's text and highlights come from one observation.
  - One new contract and one new `source_class` value.
  - ≈ 120 GB/day of render-input artifacts.
  - D1 needs a renderer profile for field anchors.
- **Hand-offs.**
  - ADR-049: the field filter consumes `fields[].support_sources`.
  - ADR-027: the band-0 item and the pack item read `fields[]`.
  - ADR-029: the dispute rule.
  - ADR-031: FC-1 excludes `ke`.
  - ADR-006: C1 excludes `{entityHost}` from discovery.
  - ADR-008: the entity page's `doc_key`.
  - ADR-009: embedding materiality.
  - ADR-001: the E1 enum value.
  - CT-066's owner records `ke_cut` as `(ts, D)`.
  - ADR-054: the population rows.

## Alternatives considered

- **F5 owns the renderer and writes the document table.** Rejected. It crosses HD-1's boundary, the shared-table coupling that `14_B3` D9 option (a) rejects. G5 computes `ke_cut` from the renderer's output anyway, so ownership would split one hop.
- **H5 renders entity pages at read time, as it does for places.** Rejected. Pages could not be indexed, ranked, embedded or pinned with the release, and every Search result would need a KE read and a render.
- **The renderer reads the KE at render time instead of an outbox artifact.** Rejected. It couples the renderer to KE availability, and a render is no longer a pure function of keyed inputs (INV-2).
- **Write the document table directly, with no synthetic observation.** Rejected. It bypasses INV-1, the purge pipeline and the lineage chain (INV-5).
- **`ke_cut` options.** (b) Pace every promotion in slot batches: this loses F4's "no slot mixed" property on every promotion, so it is kept only as the overflow fallback. (c) Promote only after the renders are staged: this delays every truth change by days. **(a) was chosen**, as X1b recommends.

## Revisit trigger

- Any promotion breaches `B_max`, or `l7_backfill_age` exceeds 3.5 days twice in a quarter.
- The entity-page population exceeds 3×10⁹, or render plus derivation cost exceeds 1% of the processing CPU line.
- `product` entities enter the design point (ADR-030's trigger), which re-derives the population and the tier rule.
- K1 or customer evidence shows that the disclosed page-vs-`entities[]` lag harms answers, or a ruling requires entity-page text to equal `K_R` exactly.

*Amended by ADR-079 (row X11, O6, 2026-11-30): item 8's activation precondition is bounded: a region waits at most 60 s, then activates with a held KE cut or with entity payloads omitted (ADR-079 items 1-2).*
