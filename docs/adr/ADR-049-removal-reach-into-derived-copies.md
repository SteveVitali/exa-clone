# ADR-049: Removal reach into derived and rendered copies (58_X1 DC-2, D-R1)

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1-04, REQ-X1d-03, REQ-X1d-05, REQ-X1d-06, REQ-X1d-07, REQ-X1d-10, REQ-X1a-05, REQ-E5-19, REQ-E5-20, REQ-E5-22, REQ-G5-24 (amended here), REQ-I4-31, REQ-I5-24, REQ-K3-08, REQ-K3-31; INV-4, INV-52, INV-68, INV-145, INV-184
- **Spec:** Part III (INV-4 mechanism, contracts map); Part VI (E5 removal closure and copy-class registry); Part VIII (G5 purge); Part IX (H3 Find Similar, H5 hydration); Part X (I3 novelty memory, I4 stored outputs and citation index); Part XII (K3 basis policy table)

## Context

INV-4 is the invariant most at risk across the five walks: it is at risk on walks a, b and d (58_X1 Verdict 3, §4 matrix). The deny set, its epoch broadcast and its probes on primary documents held on every path. Every risk came from a copy the deny set never sees (58_X1 F2):

- **Rendered documents probed on their own key.** Entity pages (view a) and FC-4 view (d) documents are deny-probed on their own `doc_key`. `14_B3` D11's reach table maps `vendor_withdrawal`, noindex and policy to "re-render", and marks legal and erasure "S" with no mechanism behind it. A suppressed source therefore stays quotable until L10 + L7 (p99 ≤ 60 min), beyond RM1 p99 ≤ 15 min (X1-G-13 = CF-214).
- **A meta-tag `noindex` with no emission edge** on the background path (X1-G-06 = OQ-395).
- **An unowned I4 citation index** that the class-21 purge receipt waits on (X1-G-16 = OQ-399; CT-376 registered without a confirmed owner).
- **Paraphrases and derived `outputSchema` values** left in stored job outputs (X1-G-15 = OQ-398).
- **An unregistered copy class:** I3's novelty memory (X1-G-45 = OQ-414).
- **A stored seed vector** read for Find Similar (X1-G-44 = OQ-413).
- **No stated emitter** for FC-1 `withdraw(basis)` (X1-G-38 = OQ-411).

Separately, `39_G5` D12 writes purge substitutes for every retained segment, while `28_E5` D11 needs them only for expedited purges (CF-091 = Y7-X16).

**Prior proposals.** The two walkers proposed different mechanisms for rendered documents:
- X1b-G-7: suppress the whole page until it is re-rendered;
- X1d-G-6: filter citations and source-only values at hydration, using `support_sources`.

58_X1 §3.5 D-R1 reconciles them: the field-level filter is the authority where per-field provenance exists, and the whole page is the fallback.

**Constraints and dependencies.**
- INV-4's text is frozen (Q-38 C6), but its mechanism is not (X1d §3.3).
- ADR-026 must make the renderer record per-field `support_sources` (X2 plan §4 item 3).
- ADR-008 fixes the `doc_key` reading that the probes use (§4 item 2).
- ADR-048 fixes CT-071's enum and the CT-155 stream that this ADR cites (§4 item 5).

## Decision

### 1. One rule for derived copies

This adopts REQ-X1-04 and 58_X1 inv-x1-a as INV-4's mechanism refinement. Its register text is unchanged.

> An artifact that renders, quotes, summarises or embeds another document's content records its `support_sources`. At read time it is filtered against the current deny epoch: field by field where per-field provenance exists, and whole otherwise.

Each support source must resolve to the same probe-key tuple a primary document carries: ADR-008's `doc_key` plus the scope keys the deny set matches (URL key with its host and prefix keys, content digest, `source_key`, claim, entity). One probe function therefore serves primary and derived reads.

ADR-026's `support_sources` entries already carry `source_key`, `obs_id` and `claim_id`. The renderer adds the URL-derived keys (`doc_key`, `url_key`, `content_digest`) at render time, so that hydration never needs a lookup from `obs_id` to URL.

### 2. KE-rendered documents (view a, view d): D-R1 adopted

- **The renderer is an enforcement point.**
  - The `EntityPageRender` record (ADR-026) carries `support_sources` per field and per citation, plus `render_deny_epoch`, the deny epoch the renderer applied.
  - FC-4 view (d) records (CT-207) carry the same two fields.
  - ADR-026 defines per-field `support_sources` (`fields[].support_sources`) and `t_render`. It must also carry `render_deny_epoch`, an additive field (hand-off to the consolidator).
  - **If `render_deny_epoch` is absent,** H5 uses a conservative lower bound: the newest epoch sealed before `t_render − D_max`. That bound is safe because the renderer, being an enforcement point, is never more than `D_max` behind.
  - **If `support_sources` is absent,** the fallback below applies.
- **The hydration filter is the authority** (H5, CT-240). Before passage selection, highlights, ContextPack segments (CT-242) and `entities[]` are built, H5 checks the document's support keys against the suppressions added after `render_deny_epoch`.
  - A **citation** of a suppressed source is always withheld.
  - A **field value** is withheld when the KE read rule would read its statement as unknown under the current epoch: all supports suppressed, or the statement is fragile and any support is suppressed (CF-110 as ADR-028 adopts it).
  - No suppressed content is quoted on any output, whatever the page's indexed text still holds.
- **Whole-page fallback.** The document is withheld whole while any support is suppressed in any of these cases:
  - the document lacks per-field provenance (for example at v0);
  - provenance is incomplete for any affected field;
  - `render_deny_epoch` is older than the recent-adds window (below), and a full probe of every support key fails.

  A withheld page behaves as suppressed: it is dropped and back-filled through the existing over-fetch (`14_B3` D11 §5).
- **Hygiene, not authority.** A priority FC-2 re-render inside RM1, followed by the next release's index update, is hygiene. This matches `14_B3` D11's split between authority and hygiene.
- **Cost (E5).**
  - Every suppression active at `render_deny_epoch` was already applied by the renderer, so H5 probes only the adds since then.
  - At `54_K3` N1 (10⁶ URLs/month ≈ 0.39/s, hypothetical), a 24-hour recent-adds window holds ≈ 3.4×10⁴ keys, about 3 MB at ≈ 96 B per record (N6). This window rides the CT-155 deltas.
  - A page with a few hundred support keys costs a few hundred in-memory lookups against that set. That is negligible beside the ≤ 10⁷ probes/s per region the deny set already serves (`54_K3` N3).
  - Pages rendered before the window, for example under a stalled renderer (X1-G-09), take full probes or the fallback.
- **Reach-table amendment** (CT-363; `14_B3` D11 §2, "Entity pages" column):
  - noindex, policy and `vendor_withdrawal`: "field filter (support withdrawn) + re-render as hygiene";
  - owner_request, legal_takedown and erasure: "field filter, or whole page S if provenance is absent";
  - entity-scope erasure: page S (unchanged).

### 3. Registered copy classes (CT-161)

| # | Class (owner) | What happens |
|---|---|---|
| 31 | External processors (K3) | Ratified as `54_K3` D6 states it: "aged out by contract" at `t_rm_accept + retention_days`. This is the "ratify or close" item from 54_K3 OQ 12 |
| 32 | I3 novelty memory (I3) | CT-267 summary vectors and delivered summaries, keyed `(monitor_id, doc_key)`. The novelty comparison ignores entries whose `doc_key` matches the current deny set. A targeted delete runs at the next purge cycle; maximum residence ≤ cycle + 3 d. Verified by the weekly canary (REQ-X1d-06). Closes X1-G-45 |
| 33 | I5's C2 example index (I5) | Registered when it is built. The deny bitmap applies at query, the next build re-elects a representative, and a purge rebuilds the affected example records by `D_force` (`49_I5` FD-8; REQ-I5-24) |
| 34 | CT-376 citation index (I4) | Metadata, like class 2. Entries for a purged scope become hashed tombstones once the class-21 receipt is verified |

A stored seed vector needs no new class. Doc vectors are already in classes 4, 8 and 9; point 8 governs their use. Any write path that creates content outside a registered class fails K3's static check (`28_E5` D9; INV-52).

### 4. CT-376, the I4 citation index (X1-G-16; OQ-399)

- **Owner:** I4.
- **Schema:** `(doc_key | entity_id) → (team, job_id, item_id)`. It is built from step records' read tokens and cited URLs (CT-273; INV-5) and from Websets item references.
- **Regionality:** one instance per region, beside the tenant's job store (INV-10). E5's closure (CT-160 step 7) queries every region and receives only `(team, job_id, item_id)` sets.
- **Watermark:** each instance publishes `indexed_through`. The class-21 purge receipt for a region requires `indexed_through ≥ t_rm_accept` (`28_E5` D10).
- **Authority while lagging:** read-time redaction (REQ-I4-31) is the authority while the index lags.
- **Enumeration:** the index serves K3's recipient enumeration within 24 h (REQ-K3-31; ADR-053).

### 5. Redaction scope in stored job outputs (X1-G-15; OQ-398)

Job-output readers (I4) apply this rule at read time against the current epoch. Class 21's purge rewrite applies the same rule.

| Basis | Quotes and citations | Paraphrases, synthesised statements, derived `outputSchema` fields |
|---|---|---|
| noindex; `usage_pref` (`search=n`); policy (non-blocking classes); vendor_withdrawal | removed; confidence recomputed (`47_I2` drill 12) | kept |
| owner_request; legal_takedown | removed | kept: the basis is reference-scoped (§512(d) "reference or link", `54_K3` F4) |
| erasure (including `objection`); court_order unless the order says less | removed | **also hidden** when their only support is the erased source |
| entity scope | items whose entity is suppressed are hidden (`14_B3` D11) | items whose entity is suppressed are hidden (`14_B3` D11) |

- **How hidden fields read.** `outputSchema` values take the surface's no-value form: `unknown` in `extended`, and the schema's existing null or omitted form in `compat`. No disclosure is made.
- **Whole-item fallback.** Where an output has no statement-level support lineage (no `SynthesisRecord`, CT-250, and no item references), the whole item is hidden under erasure.
- **Untouched.** Tenant-authored fields are never touched (Y2 B11).
- **G2.** The erasure row is a working default. G2 confirms whether erasure must also reach derived values (58_X1 q-candidate 3).

### 6. Parse-time robots directive emission (X1-G-06; OQ-395)

- **The emission node.** E2 adds a row-local emission node on `content_doc.head.robots_meta` and on the stored `X-Robots-Tag`. It writes a machine-basis `RemovalRequest` (CT-361; basis `noindex`; evidence = the `obs_id`) through the G-CPU commit's outbox, in the same transaction as the docs append (REQ-X1a-05).
- **Ordering.** Suppression is requested before any release can include the version. RM1 runs from that observation's `t_accept` (`14_B3` D11 §8).
- **Admission gate.** D3 treats `noindex`, in header or meta form, as admission-ineligible. This is defence in depth: no release membership log (CT-356) shows the version as `add`.
- **Isolation.** The node reads the typed IR field after the sandboxed parse, so the parser has no route to the removal service (INV-184; CT-366).
- **Canary.** K2 adds a meta-only-noindex canary.
- **E4 edge-register row.** ADR-010 leaves this edge to this ADR (REQ-X1-03; REQ-E4-07).
  - **Edge:** E2 emission node → K3 machine-directive intake.
  - **Transport:** the in-commit outbox of the docs append, relayed by CT-153.
  - **Record:** `{url_key, obs_id, doc_gen, directive: meta | header, value}`.
  - **Consumer class and effect key:** the K3 machine-directive adapter. It is idempotent on `request_id = H(obs_id, noindex)`, so a replay of the commit produces one request.

### 7. The FC-1 `withdraw(basis)` emitter (X1-G-38; OQ-411)

- **The KE's RM1 path.** F2's direct consumption of CT-071 is the RM1 path and the authority for the KE.
- **Who emits.** FC-1 `withdraw(basis)` is emitted only for purge bases, by the docs committer (E4 transport, CT-150), in the same commit as the purge cycle's logical delete (`28_E5` D11). It is the durable feed record of the purge, idempotent with the withdrawal F2 already made.
- **Non-purge bases emit no FC-1 withdraw.** A noindex lift reaches F2 as an ordinary FC-1 upsert of the newer observation.
- **E4 edge-register row** (left to this ADR by ADR-010).
  - **Edge and transport:** docs committer → F2, over the CT-150 keyed feed that realises FC-1, written in the logical-delete commit.
  - **Record:** `withdraw{doc_key, doc_gen, basis, suppression_id}`.
  - **Effect key:** `(doc_key, doc_gen, withdraw)`.
- **CT-068** states this emitter. ADR-031 owns the rest of CT-068's emission predicate.

### 8. Find Similar with a suppressed seed (X1-G-44; OQ-413)

- **Stored vector.** `GetVector` (CT-315) checks the deny set, and a seed matching any active suppression never has its stored vector read.
- **Outcome by basis.** This follows the B3 reach table's live-fetch column:
  - **Owner, legal, erasure, court_order and blocking policy classes** (bases that block live fetch): a request-level `SOURCE_NOT_AVAILABLE`, in a shape identical to an unreachable seed (REQ-K3-08; REQ-X1d-10).
  - **noindex and `usage_pref`** (bases that allow a user live fetch): the seed is embedded from live-fetched text through C6 (H3 D10's existing non-stored path). That text is never admitted to a shared head.
- **Disclosure:** none.

### 9. Purge substitutes (CF-091; Y7-X16)

`28_E5` D11 governs: retained segments age out within the 7-day pin horizon, and G5 writes purge substitutes only on the expedited path (REQ-E5-22). REQ-G5-24 reads:

> Builds mask every `doc_key` suppressed at the build's deny epoch. Live segments are rewritten by `D_force`. Retained segments age out within the pin horizon, and substitutes are written for them only on the expedited path. All of this is verified across regions and caches.

`39_G5` §6.8's mechanism and FD-12 stay valid for the expedited path.

## Consequences

**Good:**
- INV-4 holds on walks a, b and d, with no new tier and a bounded probe cost.
- The filter never hides more than the provenance forces.
- The copy-class registry again enumerates every derived class, so INV-52 and INV-68 hold.
- Class-21 receipts and recipient enumeration have an owned index.
- Erasure and takedown differ exactly where the law differs.

**Bad:**
- The renderer contract (ADR-026) and view (d) records carry more provenance: per-field keys, plus one epoch.
- Until the renderer ships per-field provenance (v0), entity pages fall back to whole-page withholding, which over-hides.
- Under erasure, stored outputs lose derived fields, which tenants may notice (no disclosure is made).

**Dependencies:**
- ADR-026 (`fields[].support_sources` is present; `render_deny_epoch` and the URL-derived probe keys are additive hand-offs, with the `t_render − D_max` bound as the interim);
- ADR-008 (the `doc_key` probe tuple);
- ADR-028 (the fragile-statement read rule, CF-110);
- ADR-010 (it leaves the E4 rows for X1-G-06 and X1-G-38 to this ADR, §6–§7; ADR-011 lists the robots emission node);
- ADR-031 (the rest of CT-068);
- ADR-048 (enum and stream).

## Alternatives considered

- **Whole-page suppression only (X1b-G-7).** Rejected as the authority: one suppressed citation would hide a whole entity page. It is kept as the fallback.
- **Re-render only.** Rejected: L10 + L7 (p99 ≤ 60 min, or days under X1-G-09) misses RM1.
- **Field filter with no fallback.** Rejected: v0 and any renderer without provenance would be unprotected.
- **A global reverse index from each source to every derived artifact.** Rejected: `28_E5` D10 (c) prices it at the 10¹² edges `25_E2` D12 refused.
- **Redaction of quotes only, under every basis.** Rejected for erasure: derived values whose only support is the erased source remain personal data about the requester (`54_K3` F5).
- **Substitutes for every retained segment.** Rejected: aging out inside the pin horizon already meets RM2, and forcing rewrites costs ≈ 33.7 TB/day per copy (`28_E5` D11 (b)).

## Revisit trigger

Reopen this decision if any of the following happens:
- A derived-class suppression canary (REQ-X1-04 acceptance) resurfaces content after RM1 p99.
- ADR-026 cannot carry per-field `support_sources` by C0.
- Removal volume grows 10× beyond `54_K3` N1, so that the recent-adds window exceeds about 10⁶ keys.
- A new artifact class that holds derived content is proposed.
- G2 or counsel rules differently on erasure's reach into derived job-output values.

- **Amended by:** ADR-077 (X9, tenant-private corpora): corpus readers are enforcement points for `policy`, `legal_takedown` and `court_order` suppressions (content digest; URL keys for fetched documents); CT-071 gains the additive scope `tenant_corpus` for corpus and team deletes.

- **Amended by:** ADR-080 (item 13; Q-47(5)): item 3 gains class 35, tenant corpus stores (segments, payload and content records, tenant KE partitions), purged ≤ 24 h with REQ-E5-24 receipts; class 21 removes the quotes of a deleted tenant document ≤ 24 h. (Item 5; Q-46(e)): a tenant's own delete also purges a class-27 legal-hold export of its uploaded bytes.

- **Amended by:** ADR-081 (item 1; Q-50): a tenant's own delete purges a class-27 legal-hold export of its uploaded bytes only when no legal preservation obligation stands behind the hold. An export under such an obligation stays in the sealed legal-records store, re-encrypted under that store's key at seal time, and is destroyed when the obligation ends; class 35's "No hold defers either path" reads the same way.
