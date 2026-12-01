# ADR-021: Claim and evidence identity (source-keyed `claim_id`, host-template source key, licence column) and one KE population vocabulary (statements vs per-source claims)

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-F1-01, REQ-F1-02, REQ-F1-04, REQ-F2-02, REQ-F2-05, REQ-F2-06, REQ-F2-15, REQ-F2-25, REQ-A6-13, REQ-A7-07, REQ-B2-16
- **Spec:** Part VII (Knowledge Engine: representation and claim extraction); Part III (the identities table and the contracts map); App. D (glossary); App. H (capacity worksheet names, through ADR-054)

## Context

**Reconciles:** CF-097, OQ-164, CF-101, CF-098, Y12-X2, CF-001. Cluster `ke-internal` (docs/research/_meta/X2_plan.md §3.4). Y6 §9.2 lists source-keyed claim identity as a coordinator adoption (first row).

1. **Claim identity.** `14_B3` D1, frozen as part of HLD v1 (Q-38), keys a claim on its source observation: `claim_id = H(subject ref, predicate@version, normalised value, qualifiers, valid-time interval, source obs_id, extractor artifact_key)`. `29_F1` D4 keys the claim on the **source key** and the subject mention key, and moves the observation into a separate evidence row. Under observation keys, every re-extraction mints new ids for every repeated fact. That is 8.64×10⁹ claim mutations a day (`29_F1` N4), and each one rewrites a statement's support set. Under source keys, with `claim_change_fraction` 0.2, it is 1.73×10⁹ a day (≈ 2.0×10⁴/s), about 5× less churn. That puts the KE at the bottom of `14_B3` N7's 10⁵–10⁶/s MVCC band (`29_F1` D4, Numbers). CF-097 adopts the change on one condition: X2 must confirm that the FC-1 consumer stays idempotent.
2. **Source-key forms and the licence column.** `29_F1` §3.1/§3.2 lists the web, vendor, live-feed and agent-job forms of `source_key`. It has no host-template form and no licence column. `30_F2` D3 needs a host-template key, because the `Organization` block repeats on ≈ 142 URLs per host (`30_F2` N12). Without that key, one site's self-description becomes ≈ 142 claims and false corroboration for F4. `30_F2` D9 stamps a `license_class` on vendor claims (CF-101).
3. **Population names.** The B2 worksheet (`docs/design/capacity/`, CT-064) defines `ke_claims` = `entities × claims_per_entity` = 3×10¹¹ and `ke_evidence_rows` = `ke_claims × evidence_per_claim` = 6×10¹¹. The F stream counts the same things as 3×10¹¹ **statements** and 6×10¹¹ **per-source claims**, and the F stream's witness rows (≈ 1.46×10¹² at 30-day full retention, `29_F1` §0) have no row at all (CF-098). The worksheet's names read "3×10¹¹ claims", and the F stream recites "3×10¹¹ statements" (Y12-X2). A figure is only meaningful with its population named, so the program needs one vocabulary.
4. **CF-001** has been open since `01_A7`. An E1 talk describes consolidation around one columnar format, and the KE engineering posting (E3) asks for a distributed batch engine over a lakehouse (wording in CF-001). The KE's data-platform substrate is undisclosed. HD-1 was agreed at G0 as "Shared substrate (Rec.)" on 2026-11-29. CL-046 (`04_A4`, VERIFIED for the swept source set) records that no E1 disclosure of the KE exists as of 2026-11-29.

## Decision

1. **Claim identity (refines `14_B3` D1 and confirms `29_F1` D4).**
   `claim_id = H128(subject mention_key, predicate_id@version, value_kind, value_key, object mention_key?, qualifier identity, stated valid interval, source_key, extractor definition digest)`.
   - Every guarantee of `14_B3` D1 holds:
     - a claim is one source's assertion;
     - the same fact from two sources is two claims;
     - a re-run of the same extractor version on the same input reproduces the same claim;
     - a new extractor version replaces its declared assertion scope (A6-086).
   - One property is added. **A re-observation of the same source asserting the same thing is the same claim plus one evidence row** (REQ-F1-02).
   - The INV-2 artifact stays per observation: `artifact_key = H(extractor digest, obs_id)`. Claims are the deduplicated logical keys that the artifact's evidence rows attach to.
   - A claim never holds an entity id (INV-70). Attribution runs through memberships and redirects (ADR-022).
2. **Source-key forms** (CT-167 and CT-168; `mention_key = H128(source_key, signature, sigver)`):

   | Source class | `source_key` | Notes |
   |---|---|---|
   | web page (crawl, user fetch) | `url_key` of the observation (`14_B3` D1) | the default for non-repeating blocks |
   | **host-template block** | `(host_key, block_class)` | used only when the block's hash is **identical** on ≥ θ = 0.3 of the host's pages (`template_repeat_ratio`, PROPOSED θ). Witnesses are sampled to ≤ 1 per host per day. A retraction needs the block to vanish over a full host-profile window, not from one page (`30_F2` D3.5; REQ-F2-06; INV-80). `host_key` is the host-record identity, whose owner ADR-012 fixes. ADR-031 confirms that D1 provides `template_repeat_ratio` per block (OQ-176) |
   | vendor record | `(vendor, dataset, record_key)` | the position `(delivery, record_version)` lives on the evidence row, not in the key |
   | live feed | `(feed, entity key)` | |
   | agent job (HD-8, C3) | `(job_id, item_id)` | lower-trust class (`32_F4` D10) |

3. **Evidence (witness) rows.** The key is `(claim_id, obs_id)`. That row carries the locator, `artifact_key`, `t_witness` and its basis, and the extraction score (`29_F1` §3.3). Full rows are kept for `evidence_full_days` = 30 (PROPOSED). After that, compaction keeps the first and last witness per claim plus a count. A byte-identical re-observation is recorded at source level, not per claim (ADR-023).
4. **The licence column.** Every claim row carries a non-null, dictionary-coded `license_class` (2 bytes; codes compiled from CT-178).
   - Vendor claims carry the class compiled from their delivery's `license_ref@v` (REQ-F2-25).
   - A vendor term that is not yet registered compiles to `internal_only`, the RK-115 mitigation.
   - Web-derived claims (crawl and user fetch) carry the reserved class `web_public`. Their display is governed by removal (INV-4) and per-surface usage preferences (ADR-050), not by a contract.
   - Agent-job claims carry the class of the pages they cite, or `internal_only`.
   - Which flags may corroborate, display or filter is decided in ADR-023.
5. **FC-1 consumer idempotency under source keys (the CF-097 condition) is confirmed.** The claim lifecycle is a function of the *set* of observations, not of their delivery order:
   - **Duplicate delivery.** A re-delivered FC-1 record has the same `obs_id`, so the same `artifact_key`, so applying it again is a no-op (INV-16; REQ-F2-15). Evidence rows are idempotent on `(claim_id, obs_id)`.
   - **Reordering.** An assertion set from generation g applies only if g is above the last applied generation for that `(source_key, extractor family)`. A late lower generation is discarded (`30_F2` D6.4; INV-13). Web `source_key` is the `url_key`, and its generation is FC-1's per-document generation (CT-068). The `doc_key` ↔ `url_key` relation is ADR-008's.
   - **Host-template claims** change lifecycle state only when a host-profile window closes, so the order of pages inside a window does not matter.
   - **Vendor claims** change state by delivery position and manifest completeness (`30_F2` D8; INV-78), never by arrival time.
   - **Consequence.** For claims, schedule independence (REQ-A6-13) holds at every cut, not only at base promotion. ER is scoped differently (ADR-022).
6. **One KE population vocabulary.** It binds every note, the worksheet and the glossary:

   | Term | Population | Design point | Worksheet id (v2) | Retired id (renamed with a note, never reused) |
   |---|---|---|---|---|
   | entity | canonical entities | 3×10⁹ | `entities` (unchanged) | — |
   | mention | source-scoped mentions | 1.2×10¹¹ | `ke_mentions` (new; `mentions_per_claim` 0.2) | — |
   | **claim** (per-source claim) | one source's assertion; table `ke_claims` | 6×10¹¹ | `ke_claim_rows` | `ke_evidence_rows` |
   | **witness** (evidence row) | one observation run that asserted a claim; table `ke_evidence` | ≈ 1.46×10¹² at `evidence_full_days` 30 | `ke_witness_rows` (new) | — |
   | **statement** | an entity-side fact `(entity, predicate, value, separator)`; table `ke_statements` | 3×10¹¹ | `ke_statements` | `ke_claims` |
   | slot | `(entity, predicate, separator)`: what truth discovery decides | ≈ 2×10¹¹ | `ke_slots` (new, ADR-023/ADR-025) | — |
   | claim emission | a claim row emitted by extraction or mapping, **before** dedup | 8.64×10⁹/day → ≈ 1.36×10⁵/s with markup and wrapper claims (ADR-025) | `ke_claim_emissions_per_day`, `stage_claim_emissions_per_s` | `ke_claims_written_per_day`, `stage_claims_per_s` |
   | claim version | a lifecycle version `(claim_id, ts)` | ≈ 2.7×10⁴/s | `ke_claim_versions_per_s` (new) | — |
   | entity revision | `(entity_id, rev)` | 3×10⁷/day | `ke_revisions` (unchanged) | — |

   - The worksheet renames follow CT-064's own rule ("a removed id is renamed with a note in the rationale"). The row arithmetic is unchanged except where ADR-025's folds change it.
   - The per-row inputs are renamed with their populations: `claims_per_entity` → `statements_per_entity` (100); `evidence_per_claim` → `claims_per_statement` (2); `claim_bytes` (120) → `statement_bytes` (64, `29_F1` §0); `evidence_bytes` (48) becomes `witness_row_bytes` (48); and a new `claim_row_bytes` is 110.
   - The id `ke_claims` is **retired and never reused** for any population, so a reader of the old text cannot meet a silent change of meaning. The F1 table name `ke_claims` (per-source claims) is a table name, not a worksheet id. The glossary row says so.
   - ADR-054 regenerates the worksheet with these ids, and ADR-066 adds "statement" and "KE claim" to its homonym lint.
7. **CF-001 is closed against HD-1, as a dated fidelity note.** *As of 2026-11-29 (the Q-20 as-of date):*
   - no first-party (E1) disclosure of the Knowledge Engine's data-platform substrate exists in the swept source set (CL-046);
   - the E1 statement concerns the web stack's storage consolidation, and the E3 posting names a batch-plus-lakehouse stack for the KE. Neither establishes the KE's system of record.
   - The clone follows HD-1 (agreed at G0, 2026-11-29): one shared table and dataflow substrate, with separate web-index and KE serving stacks joined by feed contracts. The KE's tables are versioned columnar tables on that substrate (`29_F1` D8).
   - That is a requirements-derived system-shape decision (Q-21 and REQ-A7-07), not a fidelity claim. Reference-product notes present it as "our design; Exa's KE substrate undisclosed (as of 2026-11-29)". Technologies stay unnamed until X3 (Q-7).

## Consequences

- **Good.**
  - Claim churn falls about 5×, and re-crawling an unchanged fact writes no claim version and no statement version (REQ-F1-02 acceptance). FC-2 and Agent Monitors see fewer spurious revisions (RK-127).
  - Host-template keys remove ≈ 99% of duplicate claim churn from site-wide blocks, together with the false corroboration it would feed F4 (`30_F2` verdict 7).
  - A non-null licence column makes INV-79's "every vendor claim carries a `license_class`" a schema property rather than a lint.
  - One vocabulary lets the worksheet and the F notes recite the same populations.
- **Bad.**
  - Mention-signature churn becomes claim churn. A site redesign that changes name rendering re-keys every claim on its pages (RK-106). The mitigations stand (`29_F1` D4 failure mode): roles without surface forms for `page_subject`/`record_subject`, `sigver`, a per-source churn alarm at 3× the 7-day median, and retraction only on a coverage-proof set.
  - Lineage to an observation now needs the evidence join `(claim_id, obs_id)` instead of being read off the claim id. INV-5 is kept through evidence rows.
  - A host-template false positive (a CMS block that hides per-page facts) remains possible. The identical-hash rule and the per-host audit (`30_F2` D3 failure mode) bound it.
  - The worksheet rename touches every recitation of "3×10¹¹ claims". ADR-066's lint carries the change.

## Alternatives considered

- **Claim identity:**
  - (a) observation-keyed claims (`14_B3` D1 as written). Correct, but every recrawl rewrites support sets, about 5× the churn, and produces a statement version per witness.
  - (b) source-keyed claims with evidence rows (chosen).
  - (c) statement-only storage with source lists. This loses per-source values and qualifiers, so F4 cannot weigh disagreeing sources, and one source's withdrawal cannot be applied precisely.
- **Site-wide blocks:**
  - per-page keys, which inflate corroboration ≈ 142× and churn on every refresh;
  - dropping the blocks, which loses the best `domain ↔ organization` signal (DI-102);
  - host-template keys (chosen).
- **Licence column:**
  - nullable, with null meaning web. Rejected: a missing licence would read as permissive, against RK-115's `internal_only` default.
  - a non-null reserved `web_public` class (chosen).
- **Vocabulary:**
  - (i) reuse `ke_claims` for per-source claims. Rejected: its meaning would change silently from 3×10¹¹ to 6×10¹¹.
  - (ii) keep the B2 labels and add a glossary note. Rejected: it fails the say-the-population rule at every recitation.
  - (iii) new ids, with retired ids renamed under CT-064's rule (chosen).

## Revisit trigger

Reopen this decision if any of these happens:
- v0 measures `claim_change_fraction` above 0.5 (REQ-F2-24), so source keys save less than 2× churn.
- The per-source claim-churn alarm fires on more than 1% of sources in any 7-day window, which would mean mention signatures are not stable enough to key claims.
- A licence model needs more than 2¹⁶ distinct `license_class` codes, or per-claim terms that a class cannot express.
- A delta round (Q-20) finds an E1 disclosure of the KE's system of record. That reopens only the CF-001 fidelity note, not HD-1.
