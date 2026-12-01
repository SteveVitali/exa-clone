# ADR-039: Code-context surface (I5): the Search version policy, licence posture, example-index tier, the cluster-splitting key, and I5's requirements on G1, D3, H4 and H5

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-076 (Q-44, review-gate amendments)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-I5-02, REQ-I5-06, REQ-I5-07, REQ-I5-08, REQ-I5-11, REQ-I5-13, REQ-I5-14, REQ-I5-19, REQ-I5-23, REQ-I5-26, REQ-G1-14 (code profile), REQ-H4-18 (QC-09 slice); DI-396, DI-397; INV-143, INV-144, INV-17, INV-20, INV-21; items OQ-294, OQ-295, OQ-300, OQ-301, Y9-X20
- **Spec:** Part X (code context, I5); Part IX (QC-09 routing, the H4 version feature, the H5 `code@v` pack policy); Part V (D3 dedup key); Part VIII (G1 code analyser; G4 facet postings; the G5 `PackageCatalogue` component)

## Context

`49_I5` designs code context as a QC-09 policy bundle over Search. It has no endpoint (D1); it uses registry metadata as a KE vendor-like source published as `PackageCatalogue@gen` (D2), interval version attribution (D3), version intent as a ranking feature (D4), example annotations over H5 units (D6) and the extractive pack policy `code@v` (D9, D13). It returned three q-candidates and one D3 delta, and it placed requirements on rows that had no notes when it was written (Y9 §9.4 X-20).

- **OQ-294.** Should `extended` Search accept an explicit version policy (`codeVersionPolicy: strict | best_effort`, plus a `{package: version}` map)? The hedge is C1 best-effort only on Search, with `strict` for internal callers.
- **OQ-295.** What is the licence posture for repositories with no detected licence? Serve excerpts and Contents? Index repository source files at C2?
- **OQ-300.** Is the dedicated example index a C1 fidelity commitment (Exa disclosed one in 2025-09, `49_I5` F2), or C2 gated by S-QC09?
- **OQ-301.** `23_D3` must treat the version interval as a cluster-splitting key for versioned documentation, because two pages with identical text and different version paths answer different version intents (`49_I5` §6.1; DI-396).
- **Y9-X20.** The owners must accept I5's requirements:
  - G1: a code-aware analyser and a `code_symbols` field;
  - D3: the splitting key;
  - H4: the version-match feature values;
  - H5: reserved code windows (DI-397) and the `code@v` policy.

## Decision

1. **Search version policy (OQ-294; a G2 candidate).**
   - At C1, Search is **best-effort only**. Version intent is parsed from the query text (CT-281 `CodeIntent`) and used as a bounded ranking feature (+2 / +1 / 0 / −2 within INV-119's per-class bounds; `43_H4` D4) and as labels in pack headers. Search has no request field for it.
   - `strict` exists only as an internal tool argument for I1 and I2 callers (CT-281 `version_policy`). It excludes known MISMATCH items from a pack. If nothing compatible survives, the pack carries `VERSION_UNMATCHED` plus a labelled best NEAR item, and nothing is dropped silently (INV-8).
   - An `extended` request hint (`codeVersionPolicy`, `{package: version}`) is a C2 candidate pending the operator.
   - Inferred version intent is never a filter (INV-20, INV-21). UNKNOWN is never coerced (INV-144; ADR-038's table).
2. **Licence posture (OQ-295; a G2 candidate).**
   - Repositories whose licence is `none_detected` get the **same excerpt and Contents posture as any public web page**, subject to the snippet policy (ADR-037), robots precedence (Q-39(a); never more permissive than `*`) and K3 removal.
   - The licence flag travels in `extended` provenance (CT-244) and in pack item headers.
   - Repository source files (`source_kind = repo_source`) are **not indexed before C2**. At C2 they are indexed only under an operator or K3 licence ruling, with licence-scoped serving.
3. **The example index is C2, gated (OQ-300; a G2 candidate).**
   - Example records (CT-279 `ExampleUnits`) exist from C1, so a dedicated example index is a G5 build from an existing column, not a new pipeline.
   - It is built at C2 when S-QC09's document-level example-recall gate fails: a gold example sits in a document outside the top 10 (`49_I5` D6; `12_B4` D7a).
   - Exa's disclosed index stays a dated reference-product comparison (Q-14).
4. **D3 splits clusters on the version interval (OQ-301).**
   - Near-duplicate clustering in `23_D3` treats the `code_facets` version interval (CT-278) as a **splitting key**. Two near-identical documents whose intervals are **disjoint**, each attributed at confidence ≥ medium (rules R1–R5), are never in one cluster.
   - Intervals that intersect may collapse under D3's normal canonical election. This includes an alias slug (`latest`, `stable`) resolved at `t_fetch` to the same version as a concrete page.
   - `unknown` never splits.
   - CT-278 gains D3 as a consumer, and the dataflow computes `code_facets` before D3's cluster assignment for code-slice documents. Tier assignment stays D3's (INV-17). DI-396 is accepted.
5. **The owners accept I5's requirements (Y9-X20).**

   | Owner | Requirement | Status |
   |---|---|---|
   | G1 | code profile: camelCase, snake_case and dotted-path splitting with whole identifiers kept; version strings whole; a `code_symbols` stream fed from CT-279 | **accepted** in `35_G1` (pipeline and code profile; "CONFIRMS `49_I5` D5") |
   | D3 | version interval as a cluster-splitting key | **placed by this ADR** (item 4). `23_D3` predates `49_I5` |
   | H4 | QC-09 "version match (≤ 2)" feature with I5's state values (MATCH +2, NEAR +1, UNKNOWN 0, MISMATCH −2) | **accepted**: `43_H4` §6.4 and the class feature table name the feature. I5 supplies the values, and K1 tunes scalars only (HD-9) |
   | H5 | honour `code@v` (CT-282): ≤ 8 reserved code windows per document on QC-09 inside the 24-window per-document cap (DI-397), item headers, elision markers, `code_lines` units kept whole | **accepted**: `44_H5` §6.8 ("I5 owns the policy values"). The reserved windows fit inside INV-126's one-batch bound |
   | G4 | facet postings `pkg_id`, `ver_lo`/`ver_hi`, `source_kind`, `lang`, served only as ranking inputs or explicit filters | requirement stands (INV-20) |
   | G5 | publish `PackageCatalogue@gen` (CT-280) as a manifest component bound to `R` | requirement stands. Placed by seam: KE FC-4 projection → G5 component |

## Consequences

- **Good.**
  - Code context stays one Search recipe with no new endpoint, matching Exa's current contract (`49_I5` F1).
  - Version handling is evidence-backed and never a hidden filter.
  - Versioned documentation keeps each version's page, which is the case where wrong-version context does the most damage (`49_I5` F3, F7).
- **Bad.**
  - Agents holding a lockfile cannot ask Search for strict version matching until C2. They must use the internal callers (Answer, Agent) or filter client-side.
  - Splitting on the version interval keeps more near-identical pages in the served set. The slice is demand-scoped, so the quota effect is bounded, and D3 accounts for it in its value signal.
- **Hand-offs.** OQ-296 (a code-capable embedding space) is the embeddings row's bake-off (`36_G2`). OQ-297 (module → package mapping) belongs to I5/F2. OQ-298 (Markdown variants as alternate representations) belongs to C1/D1. None changes this ADR.

## Alternatives considered

- **An explicit `codeVersionPolicy` on Search at C1.** Deferred to the operator: it adds a contract field Exa lacks (Exa advises putting the version in the query text, `49_I5` F1).
- **An inferred hard version filter.** Rejected: it violates INV-20 and INV-21, and it drops UNKNOWN-version official docs, which are often the only source (`49_I5` D4 option a).
- **Never serving unlicensed repositories.** Rejected: it hides public pages that any search engine serves, and it is stricter than the rest of the corpus without a legal basis we have read.
- **Indexing repository source at C1.** Rejected: licensing exposure, AST chunking cost, and a 115 TB-class corpus that is mostly unrequested (`49_I5` D11).
- **A dedicated example index from day one.** Rejected: it adds a generator, a publication component and a removal surface before any slice shows document retrieval failing (`49_I5` D6 option a).
- **Dedup ignoring versions.** Rejected: it collapses `/docs/1.x/` into `/docs/2.x/` and serves one version for both intents.

## Revisit trigger

- G2 rules OQ-294, OQ-295 or OQ-300 differently.
- S-QC09's example-recall gate fails, which builds the C2 index.
- K3 or the operator issues a licence ruling for repository source.
- D3's served-set quota for the code slice exceeds its budget because of version splits.
- Exa adds a version parameter to Search.
