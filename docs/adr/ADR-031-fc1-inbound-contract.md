# ADR-031: FC-1 inbound contract: the emission predicate (including cosmetic corrections), re-observation witnesses, D1 side inputs, vendor acceptance and cursor retention

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1d-01, REQ-E2-17, REQ-E4-04, REQ-D3-05 (amended), REQ-F2-15…REQ-F2-18, REQ-F2-21…REQ-F2-23, REQ-X1-03; INV-1, INV-4, INV-5, INV-13, INV-14, INV-16, INV-24, INV-78
- **Spec:** Part VI (Data platform: FC-1 emission and transport); Part VII (Knowledge Engine: F2 consumer and vendor ingest); Part V (D1 artifact fields)

## Context

FC-1 (CT-068) is the docs → KE feed. It carries every accepted, parsed observation before corpus selection (`14_B3` D9). Five notes refined it in parallel, and the walks found where they disagree.

- **CF-087 (Y6-X12).**
  - `30_F2` N1 sizes FC-1 at 88,459 records/s, one per success.
  - `25_E2` D13 emits only when the FC-1 column set is complete *and* one of its keys changed: ≤ 70,602 upserts/s (payload-bearing observations).
  - `27_E4` D2 reconciles the two with an optional `reobserve {doc_key, obs_id, doc_gen, t_fetch, dedup_of}` op for byte-identical refreshes (≤ 17,847/s × 64 B), and leaves consumption to F1/F2 (CF-E4-3).
  - Y6 X-12 (synthesis inference): F2's evidence-only re-witness rows (`30_F2` D6.3) and F4's `held_through` freshness sidecar (CT-197) both need re-observations of unchanged pages. If FC-1 carries only payload-changing upserts, those witnesses arrive only through `reobserve`.
- **X1-G-17 (CF-216; X1d-G-2).** Can a cosmetic correction reach the KE?
  - REQ-D3-05 says "embedding and claim cascades key on *material* only".
  - CT-068's register row carries `22_D2`'s "re-emits only on material change".
  - F2's own gate is block-level (`30_F2` D1, D6).
  - A two-token fix is *cosmetic* (Simhash Hamming ≤ 3, `23_D3` D2). Under the first reading the KE keeps the wrong value indefinitely while Search shows the fix.
  - Walk d proceeded under the block-gate reading (WA-1).
- **OQ-176.** F2 needs per-block `template_repeat_ratio` and volatile-token-masked block hashes (`30_F2` D3, D6). CT-109 (`21_D1` §5) has a per-document `quality.template_repeat_ratio` and a per-block `text_hash` over canonical NFC text. It has neither per-block repeat ratios nor masked hashes.
- **OQ-180.** Who owns the vendor acceptance primitive, and what replaces FC-1's cursor retention for vendor deliveries? Walk b adds two facets (X1b V2):
  - (i) `30_F2` D8 makes acceptance "one short transaction" over the delivery, its observations and the outbox entry, while `24_E1` D3 commits per table shard and rejects cross-table atomicity;
  - (ii) the observation dedup key contains `delivery`, so an unchanged record re-delivered in a later snapshot becomes a new observation row, against `30_F2` D10's sampled "delivery witness".

The materiality vocabulary (identical, cosmetic, material) and its consumer map are ADR-009's. This ADR fixes FC-1's row in that map. The KE extraction base (new-or-changed documents) is ADR-025's. This ADR defines what "changed" means at FC-1.

## Decision

**1. The FC-1 emission predicate** (resolves X1-G-17 and CF-216; adopts `25_E2` D13 as the single rule).

```
emit(doc_key, o) :=
  source_class(o) ≠ ke                                      // never the KE's own entity pages (ADR-026)
  ∧ FC-1 column set of (doc_key, o) is complete             // 25_E2 D13
  ∧ ( any FC-1 artifact key ≠ last emitted for doc_key  → op = upsert
    ∨ o is a pointer observation (byte-identical)        → op = reobserve )
withdraw(basis) and tombstone: in band, per 14_B3 D9 (the withdraw emitter is ADR-049's)
```

- The FC-1 artifact keys are text (`content_doc`), `claim_input`, `doc_meta`, language, class labels and `mentions` (`14_B3` D9; `27_E4` D2).
- **D3's change classes never gate FC-1.** A cosmetic refresh changes the exact claim projection (claims are literal; `25_E2` D6, REQ-E2-17), so its `claim_input` key changes and it is emitted as an upsert.
- `22_D2`'s `material_hash` rule still governs only whether the `doc_meta` key itself changes. It never suppresses the record.
- **REQ-D3-05 is amended** to: "embedding cascades key on *material* only; claim cascades key on the exact claim projection, and F2's block gate decides model work".
- F2 evaluates its block-level gate on every upsert whose text or `claim_input` key changed, whatever D3's class (REQ-X1d-01). The model runs only for changed relevant blocks.

**2. Re-observation witnesses: F2 consumes `reobserve`** (resolves CF-087 and Y6-X12). The op becomes required to consume, not optional.
- **On `reobserve`.** F2 looks up the document's active claims (by `source_key`, through a per-document has-active-claims bitmap), then:
  - updates F4's freshness sidecar `held_through` for them (CT-197; `32_F4` D5), batched daily;
  - writes evidence-only re-witness rows only for **contested** slots, sampled to ≤ 1 row per (claim, `source_key`) per day (`32_F4` D10.4).
- **On an upsert whose claim-bearing blocks are unchanged,** the same sampling applies to F2's evidence-only rows (`30_F2` D6.3).
- **Sizing (replaces `30_F2` N1's basis).**
  - Upserts ≤ 70,602/s and `reobserve` ≤ 17,847/s, ≈ 88,449 records/s in total, consistent with N1's 88,459/s.
  - F2's router runs on upserts only: ≈ 35 vCPU at < 0.5 ms, down from ≈ 45.
  - F2's block-gate input grows by up to 2.31×10⁹ cosmetic records/day (+61% on N2), which costs CPU block-hash comparisons only.
  - **No new GPU line.** E2's conservative `claim_projection_change_fraction` = 0.70 already counts every non-identical refresh (`25_E2` D6), and F2's block gate trims from there. ADR-025 owns the base, and ADR-054 receives the relabel.

**3. D1 side inputs** (answers OQ-176). D1 adds two additive per-block fields to CT-109 `ContentDocument`:
- `masked_text_hash`: the block's canonical text with volatile tokens masked (dates, counters, relative times) by a versioned rule `mask@v`, which is part of D1's definition digest;
- `template_repeat_ratio`: the share of the block's template-cluster pages that carry the same `masked_text_hash` at the same block position, from CT-114 profile statistics. It is absent when no profile is active.

F2 uses `masked_text_hash` for its unchanged-block gate and for coverage-proof retraction (ii) (`30_F2` D6.2). It uses `template_repeat_ratio` for host-template claims (`30_F2` D3). Until the fields exist for an observation, F2 falls back to `text_hash`, and the per-source retraction-churn alarm disables retraction (ii) for that template (`30_F2` D6 failure mode). New observations get the fields at once. Old ones get them only through E2's ordinary lazy re-derivation, with no forced backfill.

**4. Vendor acceptance** (answers OQ-180). Ownership is split along the seam.
- **E1 owns the acceptance primitive**: staging, verification and the commit, as an observation-layer operation.
- **F2 owns the Delivery semantics** (CT-177: kinds, completeness, shrink guard, mapping) and the claim derivation.

Three rules follow:
- **(i) Atomicity across shards.** A delivery commits in two steps, mirroring `33_F5` D11's staged load.
  - First, its changed-record observations are written *staged* on their E1 shards, tagged with `delivery_id` and invisible.
  - Then one `DeliveryAccepted{delivery_id, position, partitions[], witness_count, outbox}` record is committed in a deliveries table keyed by `delivery_id`. This is the single commit point.
  - Staged observations become visible only through that record. Those of a delivery that never commits are orphans, collected after the grace period (`24_E1` failure table).
  - This keeps `24_E1` D3's per-shard commits, and still makes acceptance atomic (INV-1, INV-16).
- **(ii) Unchanged re-delivered records.**
  - At acceptance, a record whose `(record_key, record_version | row_hash)` equals its latest accepted version becomes a **delivery witness** (`{record_key, prior obs_id}` in the delivery's witness set), not a new observation.
  - Only changed records mint observations. The vendor observation dedup key becomes `(vendor, dataset, record_key, record_version | row_hash)`, with the delivery recorded as membership. This change is coordinated with ADR-001 on observation identity, and amends the vendor row of `14_B3` D1's identity table.
  - F2 samples witnesses into the sidecar as `30_F2` D10 already does.
  - `obs_rows_per_day` for vendors then counts changed rows only (a DI delta to ADR-054).
- **(iii) Cursor retention.**
  - The vendor → KE edge (`27_E4` edge register, class V) carries `DeliveryAccepted` pointers with 7-day retention.
  - Past retention, F2 resumes by listing accepted deliveries after its checkpointed position from the durable deliveries table (`RESYNC_FROM_TABLE`), with no snapshot rebuild.
  - Revocations and licence purges are deliveries (kind `revocation`) or purge tombstones in that table, so a resume can never skip them (INV-4, INV-14).

**5. The consolidated FC-1 record** (CT-068, realised by CT-150):

`{doc_key, obs_id, doc_gen, source_class, t_fetch, t_pub, digest, artifact keys {content_doc, claim_input, doc_meta, language, class_labels, mentions}, table version, op ∈ upsert | withdraw(basis) | reobserve | tombstone}`

- Ordering is per `doc_key` by `doc_gen` (INV-13). Retention is 7 days, then `RESYNC_REQUIRED` (unchanged).
- The producer-owner is E2 (the emission predicate), and E4 owns the transport (CT-150).

## Consequences

- **Good.**
  - One emission rule replaces three. A cosmetic correction reaches the KE, so walk d's CEO fix lands in the KE and not only in Search.
  - F4's freshness sidecar gets witnesses for unchanged pages.
  - F2's retraction gate stops misfiring on volatile tokens.
  - Vendor acceptance is atomic without cross-shard transactions.
  - Re-delivered snapshots stop inflating observation rows.
  - A lagging F2 can always catch up on vendor data without a rebuild.
- **Bad.**
  - F2 processes +61% records through its CPU gate.
  - `reobserve` consumption adds a per-document active-claims bitmap.
  - CT-109 grows two per-block fields and a mask rule to version.
  - The vendor dedup-key change touches the frozen identity table (one row), and ADR-001 must agree.
  - FC-1's `source_class ≠ ke` clause makes the feed depend on the renderer's source class being set correctly. A missing value would loop the KE's own pages back into extraction. The FC-1 conformance test checks it.

## Alternatives considered

- **Gate FC-1 on D3 materiality** (REQ-D3-05 and `22_D2` as written). Rejected: the KE would never see small corrections (X1-G-17), and claims are literal, so similarity is the wrong gate for them.
- **Emit every success as an upsert** (`30_F2` N1's basis). Rejected: +25% feed volume of payload-free records, and every byte-identical refresh would look like a change.
- **Leave `reobserve` optional.** Rejected: F4's `held_through` and F2's re-witness rows silently starve on stable pages (Y6-X12).
- **F2 computes masked hashes itself from block text.** Rejected: it duplicates D1's normalisation outside D1's definition digest, so two hashes could disagree on one block.
- **One cross-shard transaction per delivery.** Rejected: the table formats provide no cross-table atomicity (`24_E1` D3).
- **Keep `delivery` in the dedup key.** Rejected: every snapshot re-delivery multiplies vendor observation rows by the snapshot count.
- **Rebuild from a snapshot on vendor-feed lag.** Rejected: the deliveries table is already durable and ordered by position.

## Revisit trigger

- F2's gate CPU exceeds 2× the PROPOSED ≈ 35 vCPU.
- The measured `claim_projection_change_fraction` falls below 0.25. Then re-check whether cosmetic upserts dominate FC-1.
- A K1 freshness slice shows `held_through` stale for more than 10% of stable C0 facts.
- The retraction-churn alarm fires on more than 1% of templates after `masked_text_hash` ships.
- Vendor witness sets exceed 10⁹ rows/day.
- ADR-001 or ADR-009 settles on a materiality or identity rule incompatible with points 1 or 4.
