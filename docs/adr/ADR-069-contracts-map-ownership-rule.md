# ADR-069: Contracts map: one ownership rule, the X2 owner rulings, two new contract rows, and cross-cluster deltas folded into owner rows

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2 (consolidation)
- **Requirement ids:** REQ-X2-77, REQ-X2-78, REQ-X2-79; X2 ledger row ("one register of every cross-plane interface with a single owner each")
- **Spec:** Part III (contracts map); App. D (identifiers); `docs/design/59_X2_contract-reconciliation.md` §2

## Context

**Reconciles:** the owner cells of CT-001…CT-377 as the nine cluster files return them; the register rows whose producer column names no ledger row (97) or two or more (40; a ledger-row token is a stream letter A–L or O plus one or two digits, not part of a longer identifier, so "Q-38 C5" and "CT-E4-6" do not count); the cluster tables whose "Producer" and "Owner row" columns disagree; the two contract rows the clusters requested (`ke-boundary` CT-X2-KB-01, `agentic-shell` §8); and the contract deltas that one cluster's ADRs impose on a contract another cluster owns. Consolidator decision: no cluster listed it as an additional ADR, because each cluster saw only its own share.

Merging the nine single-owner tables (`docs/design/59_X2_reconciliation/*.md`) found the following (E5; mechanical merge of the tables, then a read of every disagreeing row):

1. **Coverage is complete.** Every one of CT-001…CT-377 appears in exactly one cluster's owner table, and no id appears in two owner tables. The contracts that appear in a second file (22 table rows there, naming 26 contracts) appear only in a hand-off or "deltas to contracts owned elsewhere" table (`model-migration` §2, `removal-compliance` §3, `ke-boundary` §6).
2. **The clusters used three different conventions for "owner":**
   - `acquisition-storage` §4: the owner is "the service that owns the schema and admits it";
   - `dataflow-index-publication` §3: where a builder writes bytes in another row's format, "the producer owns the contract";
   - `serving-runtime` §4 and `agentic-shell` §5: "Producer" is the owner, and "Owner row" is the row whose note defines the text.
   On 350 rows the producer cell and the owner-row cell name the same ledger row. On 27 they name different rows: 21 of these resolve under one of Decision 1's cases (for example the public surfaces, whose owner-row cell names the text row B1 or A3), and 6 need a ruling (Decision 2).
3. **Two rows were inconsistent under any one convention.** CT-298 (the lexical derived column) is owned by its definition row G1 while E2 executes it, but CT-306 (the embedding derived columns) was given to E2 although G2 defines its schema (`model-migration` §2; ADR-019 §5 itself says "CT-306 rows are E2 derived columns in G2's schema").
4. **Twenty-four contract deltas were never merged into the owner's row.** Another cluster's ADR changes the contract, but the owner cluster's status cell does not cite that ADR (list in Decision 4). The largest gap is ADR-003 D2's `url_provenance`, which `acquisition-storage` asked CT-272 and CT-221 to carry and neither owner row records. Nineteen come from the "deltas to contracts owned elsewhere" tables (`model-migration` §2, `removal-compliance` §3) and from `acquisition-storage` §8. Five more (CT-016, CT-108, CT-226, CT-375, CT-074) and a second delta on CT-086 come from the hand-off tables in `agentic-shell` §9, `ke-internal` §6 and `ke-boundary` §6, found by checking every CT id in every hand-off row against its owner row.
5. **Two requested rows have no final id**: `EntityPageRender` + `RenderProgress` (ADR-026, provisional CT-X2-KB-01) and the J1 side of the envelope lease (ADR-041 §8, ADR-043 §1, §5; `agentic-shell` §8).

## Decision

**1. One ownership rule for the contracts map.** The owner of a contract is the one ledger row that emits it in production and answers for its schema version and its compatibility promise to consumers. The rows that wrote its normative text, or that define a format it uses, are recorded as *text rows* or *format rows*. They are never owners. The rule resolves the common cases as follows:

| Case | Owner | Examples |
|---|---|---|
| Public API surface and its observed-surface record | the runtime plane that executes it; the B1/A3 note is the text row | CT-001, CT-027 → H2; CT-003, CT-028 → I1; CT-005, CT-030 → H3 |
| A registry or code list that is itself a spec artifact | its registry row | CT-048, CT-063 → B1; CT-064 → B2 |
| An intake, transport or telemetry contract with many emitters | the row that defines the schema and admits records | CT-077 → C1; CT-086 → C2; CT-132 → E1; CT-149…CT-156 → E4; CT-344, CT-348 → K1; CT-351, CT-354, CT-357 → K2 |
| A derived column or view executed on E2 (or written by E3 workers) | the definition row; E2 owns only the execution contracts CT-134…CT-140 | CT-238 → H5; CT-278, CT-279 → I5; CT-298 → G1; **CT-306 → G2** |
| An artifact built in another row's format | the builder; the format row owns its format-definition contract | CT-299, CT-311, CT-318 → G5; CT-321…CT-323 → F5 (formats CT-297/301/302 G1, CT-310/313 G3, CT-317/320 G4) |
| A request-time IR or signal | the row that builds it; a consumer's compiler is its own contract | CT-061, CT-062, CT-281, CT-286, CT-316 → H1; CT-059, CT-065 → H2 (CT-317 compiler → G4) |
| A superseded, merged or alias row | no separate owner; it resolves to its successor | CT-004, CT-022, CT-024, CT-057, CT-012, CT-015 (superseded); CT-186 → CT-119; CT-214 → CT-345; CT-169 ⊂ CT-183; CT-021 = CT-074; CT-220 → CT-319 |

**2. Owner rulings where the cluster tables disagree.**

| CT | Cluster table said | Ruling | Why |
|---|---|---|---|
| CT-306 `DocEmbedding` / `PassageEmbedding` rows | owner E2 (`model-migration`) | **G2** | Definition-row case. Consistent with CT-298 (G1) and ADR-019 §5. E2 keeps CT-134…CT-140 and the commit authority |
| CT-316 `FilterSpec` | producer H1, owner row G4 "schema and compiler" (`serving-runtime`) | **H1** | Request-time IR built by S1 from explicit fields, and part of the cache key (ADR-033). G4 owns CT-317 (the compiled shard program) and CT-320 (the filterable-field definitions). A FilterSpec change needs G4's acceptance as a consumer |
| CT-281 `CodeIntent` | producer H1, owner row I5 | **H1** | A facet of CT-061 (H1). I5 is the text row |
| CT-286 `package_demand` aggregate | producer H1, owner row I5 | **H1** | The cluster itself resolved the register's "H1 / H5" to H1 as the single producer. I5 is the text row |
| CT-283 `ReleaseEvent → RecrawlRequest` | producer "F2 registry adapter (I5 mapping)", owner row I5 | **I5** | The mapping is I5's definition, and F2's registry adapter executes it (the derived-column case) |
| CT-348 online quality aggregates | producer H2, owner row K1 | **K1** | Telemetry-schema case. H2 emits, and K1 defines the aggregate and its "never a gate" semantics (ADR-064) |
| CT-214 F6 gate record | producer F6, owner row K1 | merged into CT-345 (K1) | ADR-065 §4 |

Every other row keeps the owner its cluster named. The register's 97 role-only producer cells and 40 multi-row producer cells are replaced by the single owner in `59_X2` §2.

**3. Two new contract rows** (the coordinator confirms the next free ids; REQ-X2-79):
- **CT-378 (was CT-X2-KB-01): `EntityPageRender` + `RenderProgress`.** Owner **G5** (the entity-page renderer, ADR-026). Consumers: the observation layer and E2 (the synthetic observation, `source_class = ke`), G5's release coordinator (`ke_cut` progress), H5 (hydration, band 0 and the field filter), K3 through ADR-049, and I1 through CT-242. It carries `fields[].support_sources` with the URL-derived probe keys (`doc_key`, `url_key`, `content_digest`) and `render_deny_epoch`, as ADR-026 already records. `removal-compliance` §6 item 1 lists both fields as open, but ADR-026 already contains them, so no further change is needed. The same two fields apply to FC-4 records (CT-207).
- **CT-379: the J1 spend- and envelope-lease API.** Owner **J1** (its regional lease broker). Consumers: gateway nodes (synchronous `SpendLease`) and I4 (job-scoped chunks). Semantics: `grant(scope ∈ {team, key, job}, amount, ttl) → leaseId`, `renew`, `settle(consumed)` and `release`. A lease is recorded in the ledger, or in `HOME_OUTAGE` mode in the regional outage journal, before use. It is the J1 side of CT-271 (I4), which Y10 X-11 found unowned (ADR-041 §8; ADR-043 §1, §5).

**4. Cross-cluster deltas folded into the owner rows.** Each owner row's status now also cites the ADR in the right-hand column:

| CT (owner) | Delta | ADR |
|---|---|---|
| CT-327 serving directory (G5) | fenced `model_set_target[r]`; replica view profiles; `R_bind` per (region, M) | ADR-016 §1, §3 |
| CT-075 activation report (G5) | activation per (replica, M) | ADR-016 §2 |
| CT-065 read-set token (H2) | carries D(M) for the KE binding | ADR-018 §4 |
| CT-151 queues, CT-152 pressure (E4) | one queue per (stage group, origin); pressure per (stage, origin, region) | ADR-019 §1 |
| CT-342 `EvalFrame` (K1) | mode `live-cut` with both `space_id`s | ADR-017 §4 |
| CT-344, CT-345 (K1) | the bundle includes M_B's `RouterRelease` and `FusionPolicy`; records list frames with `space_id`s; kind `screen` | ADR-017 §3; ADR-018 §2 |
| CT-202 `KEQuery` (F5) | binds K = (ts, D(M)); entity-vector keys per space | ADR-018 §4 |
| CT-207 FC-4 (F5) | entity-vector keys per space; `render_deny_epoch` and URL-derived probe keys per support | ADR-018 §4; ADR-049 §1–§2 |
| CT-331 pin replay (G5) | never used for dark reads; serves live-cut frames under `BATCH` | ADR-017 §4, §5 |
| CT-372 price book (K4) | rate ids for the block, idle committed, the `W_both` reservation and index-node surge | ADR-016; ADR-017 §1 |
| CT-086 `RecrawlRequest` (C2) | reasons `suppression_lift` (with deadline), `correction_report` and F6's `audit` (≈ 170/day, bounded by `f6_reverify_per_month`), each additive on ADR-006's one counted-reason enum | ADR-050 §2; ADR-051 §4; ADR-024 §5 (a) |
| CT-068 FC-1 (E2) | the `withdraw` emitter for parse-derived directives | ADR-049 §7 |
| CT-378 (G5) | as Decision 3 | ADR-049 §1–§2 |
| CT-315 `GetVector` (G3) | deny check before a stored vector is returned as a seed | ADR-049 §8 |
| CT-268 release stamps (G5) | a `content_key` stamp beside `last_material_release` | ADR-051 §5 |
| CT-272 tool-call envelope (I4) | `url_provenance ∈ {customer_named, request_result, job_selected}`, set by I2, I3 and I4 | ADR-003 D2 |
| CT-221 `ExecContext` (H2) | carries `url_provenance` to C6 | ADR-003 D2 |
| CT-016 model gateway API (E3) | `generate` honours the ExecContext cancel id between decode steps, not only by dropping queued work | ADR-044 §4 |
| CT-108 live quota config (J2) | the per-team live-fetch quota is a field of J2's tenant model, carried to each region on CT-293's epoch channel and consumed by C6 | ADR-041 §8 |
| CT-226 admission signal (H2) | J1 S2 sheds only on gateway-local overload and on this published signal, in H2's criticality order; one shed per request, one tag | ADR-041 §7 |
| CT-375 cost ceilings (K4) | `websets_search_ceiling_usd` and the enrichment, import and Websets-monitor-run ceiling rows (values from ADR-055) | ADR-043 §1 |
| CT-074 `ObservationCommitted` (E1) | ADR-005 D5's per-actor dedup table gains the vendor row `(vendor, dataset, record_key, record_version \| row_hash)`, with the delivery recorded as membership; an unchanged re-delivered record is a delivery witness, not an observation | ADR-031 (ii) |

CT-066, CT-134, CT-139, CT-155, CT-078, CT-267, CT-191, CT-218/CT-228, CT-242 and CT-048 already cite the touching ADR in their owner rows, so they need no fold.

**5. The contracts-map lint.** The spec build fails if any CT row has no owner or two owners, if a superseded or merged row has no successor, or if an ADR that changes a contract is missing from that contract's row (REQ-X2-77, REQ-X2-78).

## Consequences

- Part III gets one owner per contract and one rule an agent can apply to the next contract without asking. 137 register rows change their producer cell.
- CT-306's owner change moves no work: E2 still executes and commits. G2 answers for the schema, which ADR-016 and ADR-020 (`revoked` spaces) already assume.
- `url_provenance` is now carried end to end, so ADR-003 D2's job-originated robots rule is enforceable at C6. Without the fold, a job's subpage fetch would reach C6 with no provenance and be treated as customer-named (Q-39(a) uncovered case, X1-G-22).
- The cost: two new rows to number, and a lint to write.

## Alternatives considered

- **Keep each cluster's convention.** Rejected: an agent reading Part III would see "owner" mean three things, and CT-298 vs CT-306 would stay inconsistent.
- **The schema owner always owns (the `acquisition-storage` reading).** Rejected: for built artifacts (CT-299, CT-321) it gives the format row ownership of bytes it never writes, and for public APIs it makes B1, a design row, the production owner.
- **The producer always owns (the `dataflow-index-publication` reading).** Rejected: for E2-executed derived columns it makes E2 own every plane's column semantics, and for many-emitter telemetry it gives no single owner.
- **Leave the deltas in the touching clusters' files.** Rejected: O2 drafts Part III from the owner's row, so an unmerged delta would be lost (the `url_provenance` case).

## Revisit trigger

- A new contract fits none of the cases in Decision 1.
- G5 or G2 declines its ruled ownership (CT-378, CT-306) at plane review.
- The coordinator's fold finds a CT row that an ADR changes but that the row does not cite.
