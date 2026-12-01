# ADR-027: KE items in web results: the link-role vocabulary, the band-0 observation, a KE statement item in the ContextPack, an attribute detector on `auto`

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1b-04, REQ-X1b-05, REQ-X1b-06, REQ-X1b-07, REQ-X1b-10, REQ-X1-06 (link roles; "KE statement item"), REQ-F4-24, REQ-B4-05, REQ-H1-15, REQ-H5-09; INV-5, INV-11, INV-20, INV-79, INV-99, INV-116, INV-128
- **Spec:** Part IX (Retrieval, ranking and serving: H1 detection, H3 fusion and collapse, H5 hydration and the ContextPack); Part VII (Knowledge Engine: F3 entity-link rows); Part X (Answer citations); Part III (contracts map)

## Context

The KE → web seam was the third-weakest seam the walks found (58_X1 Verdict 5 (iii), DC-3). Four items sit on it, and all four were found on walk b (X1b).

- **X1-G-08 (CF-211; X1b-G-6).** F3 emits entity-link roles `subject | mention` in CT-187 (`31_F3` D12). H3 and H5 consume `represents | primary_subject | mentions`:
  - `42_H3` D5 collapses only on `represents`;
  - `44_H5` D14 attaches only `represents` and `primary_subject`.

  No note maps one vocabulary to the other, decides which of an entity's pages `represents` it, or emits the row for the entity page itself. Read literally, either nothing collapses or every subject page collapses into one result (INV-116; RK-153).
- **X1-G-11 (CF-213; X1b-G-4).** On QC-03, `42_H3` D5 makes the web document the representative, while `44_H5` D14 hydrates the band-0 KE item to the entity page. One result can therefore carry the web page's `url` with the entity page's text and first highlight. That breaks INV-11's per-result agreement and blurs INV-128 (citations ⊆ pack).
- **X1-G-12 (OQ-397; X1b-G-5).** CT-242 `ContextPack` items have no statement key, supports, `license_class`, attribution or truth status. Answer citations therefore cannot honour `attribution_required` (`30_F2` D9; INV-79) or REQ-F4-24 (one representative per independent group, displayable supports only).
- **X1-G-10 (OQ-396; X1b-G-3).** No component maps "how many people work at" to `employee_count@v` on `lite` or `auto`:
  - `40_H1`'s S2 detectors have no attribute lexicon;
  - CT-219 and `33_F5` D1's grounder are deep-only;
  - REQ-B4-05 forbids an extra model call on `auto`.

  So QC-03's band-0 item cannot form on Answer `standard`, and the answer degrades to document retrieval over the entity page.

A further naming drift (X1b-G-8, a facet of CF-150): the serving notes call the pinned item a "KE claim", but in F1's vocabulary a claim is one source's assertion (CT-167). F5 returns a statement (CT-170).

ADR-026 supplies what these decisions consume: the entity page as an indexed observation, and an `EntityPageRender` record with per-field `support_sources`, licence flags, attribution and spans.

## Decision

**1. One link-role vocabulary in CT-187: `represents | primary_subject | mentions`.** F3 stays the single producer.
- **`represents`** is emitted for exactly two kinds of document per entity:
  - (i) the entity page, by construction from the entity registry, since its `doc_key` derives from the entity URL (ADR-008);
  - (ii) at most one primary web page, chosen by `31_F3` D12's page-subject key ranking (identifiers > own profile URL > the owned domain's homepage). Ties break by link confidence, then by the lowest `doc_key`. The choice is re-made at each publication of the view.
- **`primary_subject`** is emitted for every other page-subject page whose link confidence is ≥ τ (F3's threshold).
- **`mentions`** is emitted otherwise.
- F3's `subject` becomes `primary_subject`, and `mention` becomes `mentions`.
- G5 publishes the rows unchanged as a release view at `K_n`. H3 collapses only on `represents`, and H5 attaches only `represents` and `primary_subject` (`44_H5` D14, unchanged).
- After a merge, rows are canonicalised at `K` through F5's redirect closure (ADR-028), and F3 republishes them at the next `K_n`.

**2. The band-0 observation: a band-0 KE statement item is its own result** (adopts X1b-G-4 option (a)).
- Its result key is the entity page's `doc_key`. Its `url` and `id` are the entity page URL, and its `obs_id` is the entity page observation indexed in `R`.
- Its text and highlights come from that one observation. The first highlight is the rendered span of the statement's field, taken from the render record (ADR-026 `fields[].span`), so it is a verbatim unit run (REQ-H5-09).
- It is never collapsed with a web document.
  - If web generators also retrieve the entity page, it merges into the band-0 item (same `doc_key`, same observation).
  - A band-1 web document that `represents` the same entity stays a separate result. It is a different observation, and the user's likely destination.
- **Value source.** The KE read at `K_R` decides *which* field to pin. The *value* shown is the page's rendered field, so every byte of the result comes from one observation (INV-11).
  - If the field is absent from the page, band 0 is absent. The field may be absent because the licence or dispute rule omitted it (ADR-026, ADR-029), because hydration filtered it (ADR-049), or because the page lags on the backfill lane.
  - An empty band 0 is simply absent (`42_H3`, unchanged).
- **INV-116 refinement** (H3 owns it; the serving-runtime cluster ratifies the text): "No two returned items share a `doc_key` or `cluster_id`. Within bands ≥ 1, no two share a represented entity. A band-0 KE statement item is keyed by its entity page's `doc_key`."
- `42_H3` D5 is unchanged for documents. `44_H5` D14's band-0 sentence is restated: "a band-0 KE statement item is a result whose `url`, `id`, `obs_id` and text all come from the entity page". `11_B1` D13 ("`url` is the source document") holds, because the entity page is the source document.

**3. A KE statement item kind in CT-242** (answers OQ-397). CT-242's owner, H5, applies the schema change.

```
ContextPackItem(kind = ke_statement) {
  cite_id, rank, band: 0, url, doc_key, obs_id,        // all of the entity page
  entity_id, statement_key@version, predicate@v, value, valid,
  truth_status, grounding_bucket, K,                   // K = the read set's K_R
  supports[{source_key, obs_id, group_id, license_flags, displayable}],
  attribution[], segments[]                           // the field's span and its context unit
}
```

- `supports[]`, `attribution[]` and `truth_status` come from the render record's field entry (ADR-026). The pack key is unchanged, since it hashes the ordered `(result_key, obs_id)` pairs (`44_H5` §3).
- **Citation rules** (extend `46_I1` D12):
  - In `compat`, `citations[]` names the entity page (url, id, title, and text = the segment). When `attribution_required` is set, the segment contains the attribution the page prints.
  - `extended` adds `supports[]`, limited to displayable, unsuppressed supports with one representative per independent group (REQ-F4-24), plus `attribution[]` and the grounding confidence bucket (`32_F4` D6).
  - A non-displayable support is never cited or listed.
- INV-128 holds: the item is a hydrated result of the request's one read set.
- Removal: ADR-049's field filter runs before the pack is built, so a suppressed support never enters a pack item.

**4. An attribute detector on `auto`, and none on `lite`** (adopts X1b-G-3 option (a) for `auto` and option (b) for `lite`).
- **The lexicon.** It is compiled into each router release from CT-166 predicate labels and aliases, per language:
  `AttributeLexicon{registry@v, lang, entries[{phrase_norm, pred@v, subject_types[], prior}]}`.
  It is CPU-only (< 0.1 ms per query; ≈ 10⁵ entries, a few MB; PROPOSED). It runs as an S2 detector in H1.
- **Typed output only.** It emits `(entity mention, pred@v)` only when the predicate applies to a candidate type of the mention, by the registry's type check. That keeps it inside INV-99 and INV-20: it can add a KE branch, but never relax a filter or invent a predicate.
- **On `auto`, and Answer `standard`, which retrieves on `auto`.** A detection issues one KP-1 or KP-2 read at `K_R` in parallel with the web scatter (p99 25 / 80 ms, against a ≈ 150 ms p50 scatter; `33_F5` §2.3). No model call is added (REQ-B4-05).
- **On `lite`.** No KE branch is issued (`33_F5` §2.3 is unchanged), and `12_B4`'s QC-03 row says so. The entity page still competes as a document in `R`.
- **Gate.** A K1 slice, S-QC03, measures band-0 precision ≥ 0.95 and a wrong-predicate rate ≤ 2% (PROPOSED). It is the release gate for each lexicon version.
- **Scope.** The lexicon maps phrases to predicates only. Entity detection still uses H1's alias snapshot, whose cadence against `K_R` stays with OQ-219 (H1).

**5. Naming.** "KE statement item" replaces "KE claim" in `12_B4`, `42_H3`, `43_H4` and `44_H5` (X1b-G-8). ADR-066 adds both terms and the three link roles to the glossary lint.

## Consequences

- **Good.**
  - Collapse and attachment work as H3 and H5 wrote them, with at most two `represents` documents per entity.
  - Every band-0 result is one observation, so INV-11 and INV-128 hold.
  - Answer can carry a vendor's attribution and cite only displayable, independent supports (INV-79; REQ-F4-24).
  - QC-03's typed path forms on Answer `standard` without a model call.
- **Bad.**
  - INV-116 needs a one-clause refinement owned by another cluster.
  - A QC-03 response may show both the entity page (band 0) and the company homepage (band 1).
  - The lexicon is a new release artifact with its own K1 gate.
  - On `lite`, typed KE facts are never pinned. This is disclosed in `12_B4`.
  - While an entity page lags on the backfill lane (ADR-026), band 0 shows the page's rendered value, not the newer value at `K_R`.
- **Cross-cluster agreements needed:** INV-116 text (serving-runtime, H3); CT-242 schema (H5); `46_I1` D12 citations (agentic-shell, I1); the S2 detector in the router release (H1); the glossary (ADR-066).

## Alternatives considered

- **Map the vocabularies at the consumer** (H3/H5 read `subject` as `represents`). Rejected. Every `subject` page would collapse into one result (RK-153), and no row would exist for the entity page.
- **Collapse the band-0 item with the `represents` web page and take everything from the entity page** (X1b-G-4 option (b)). Rejected. It drops the company's own page from the results for every QC-03 query, and it makes the representative depend on band membership.
- **Keep H3 D5's representative (the web document) and attach the KE statement as metadata.** Rejected. That is the X1-G-11 contradiction itself: text and highlights from one observation, `url` from another.
- **Put `entities[]` properties into the ContextPack instead of a statement item.** Rejected. Properties carry no supports, licence flags or truth status, so Answer still could not honour INV-79.
- **Drop QC-03's KE branch on `auto` as well.** Rejected. It loses the typed path on Answer's default tier for a CPU-only cost.
- **A small model as the attribute detector on `auto`.** Rejected. REQ-B4-05 forbids the extra model call, and a model is not registry-bound by construction.

## Revisit trigger

- S-QC03 band-0 precision falls below 0.95, or the wrong-predicate rate exceeds 2%, for two consecutive lexicon releases.
- K1 shows QC-03 users prefer one collapsed result. That reopens option (b) and the INV-116 clause.
- `lite` traffic for QC-03 queries exceeds 30% of QC-03 volume, which reopens a KE branch on `lite`.
- RK-153 materialises: a measured wrong-`represents` rate above 0.5% on K1's entity slice.
