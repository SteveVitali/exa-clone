# 59_X2 — Reconciliation cluster `removal-compliance`: removal, corrections, data handling and security across planes

**Stream:** X
**Ledger rows covered:** X2 (cluster 8 of 9, `removal-compliance`; X2 plan §3.8)
**Researched:** 2026-11-30
**Author:** X2 cluster worker (Opus 5.5, fresh context)
**Depends on notes:**
- the X2 plan (`docs/research/_meta/X2_plan.md`) and ledger §Q;
- syntheses: Y2 (B11), Y3 §9.3, Y7 §9.3 X-16, Y11 §9;
- 58_X1 (Verdict, F2, §3.3–§3.5, §4) and walk files X1a (G-5) and X1d (§3.1, open questions, REQs, register deltas);
- `14_B3` D11 and D14; `15_C1` D9; `16_C2` D9; `17_C3` D11; `24_E1` D11; `28_E5` D8–D13 and open questions; `32_F4` D2; `39_G5` §6.8 and REQ-G5-24; `42_H3` D10; `48_I3` D12; `49_I5` FD-8; `51_J2` D6 and D7;
- `53_K2` D8–D10 and open questions; `54_K3` Verdict, §1, §3, D1–D6, D11, D12, §7 and open questions;
- the registers: conflicts, open questions, contracts and invariants.

**Confidence overall:** medium-high.
- Every item has an owning ADR or a cited note decision.
- Five legal readings stay with G2 or counsel, and each has a working default the build can run on.
- ADR-049's field-level authority rests on ADR-026's `fields[].support_sources`, which ADR-026 already defines. Two additive fields (`render_deny_epoch` and URL-derived probe keys) are handed to the consolidator, with a conservative interim bound.
- Wherever provenance is missing, the whole-page fallback keeps INV-4 safe at the cost of over-hiding.

**Evidence class:** E5 throughout: our analysis over the notes and registers named above, with no new external facts. Legal premises are the E4 findings of `54_K3` (F4–F11), cited and not re-fetched.
**Retrieved:** 2026-11-30T06:31:07Z (register and note snapshot).
**Rulings applied:**
- Q-38 (HLD v1 frozen; CT-071 changes by additive enum values only, C6);
- Q-39(a) (on the lift re-fetch);
- Q-41(f) items 1 and 7 (working defaults recorded as ADR-048 and ADR-052 for G2);
- Q-25 and Q-26 (G2 is non-blocking);
- Q-7 (language-neutral);
- Q-37 (no personal data in examples; no local absolute paths).

---

## Verdict

1. **All 41 items are disposed of:**
   - 35 are resolved by this cluster's six ADRs;
   - 1 was already resolved by a note decision (CF-094 by `54_K3` D3; ADR-053 records the hold-table amendment it implies);
   - 5 need the operator or counsel at G2, and each has a recommended default that ADR-053 records;
   - none is deferred.
2. **INV-4 now holds end to end, through the ADRs.** It failed only through copies the deny set never saw (58_X1 F2), and ADR-049 closes each one:
   - rendered KE documents (field filter, with whole-page fallback);
   - a meta `noindex` with no emitter;
   - the unowned citation index;
   - derived job-output values;
   - novelty memory;
   - stored seed vectors.

   ADR-048 closes the home-loss case, and ADR-050 adds the lift companion.
3. **Removal across regions.** K2's quorum holds the set and the heartbeat, and K3's add/lift asymmetry is the quorum's semantics. Region-originated adds survive only as a buffer for when the quorum is unavailable, and they never renew freshness. INV-180 and INV-182 become one statement (ADR-048).
4. **CT-071 stays frozen.** Its only changes are additive enum values: `court_order`, `usage_pref`, and the sub-bases `objection` and `policy:<category>`. The heartbeat and the region-originated stream ride CT-155, so no field is added (ADR-048 §4–§5).
5. **No additional ADR is needed.** Twelve cross-cluster hand-offs are listed in §6 for the consolidator.

---

## 1. Disposition table

**Decision codes:**
- (a) resolved by one of this cluster's ADRs;
- (b) already resolved by a note decision or a §Q ruling;
- (c) deferred to a spec Part;
- (d) needs the operator at G2, with a recommended default.

**G2 column:**
- *ratify:* a Q-41(f) working default;
- *confirm:* a low-stakes §Q candidate whose default the ADR records;
- *rule:* an operator or counsel decision.

| # | Item | Kind | Issue (short) | Decision | Resolution | G2 | Updated together |
|---|---|---|---|---|---|---|---|
| 1 | Q-41f-1 | §Q | Removal across regions (Y11 X-1) | (a) record working default | ADR-048 | ratify | OQ-369, CF-191, Y11-X1…X3 |
| 2 | CF-191 | CF | `14_B3` D14 ("keeps serving") vs D11(4) + `27_E4` D10 (fail closed past `D_max`) under home loss | (a) | ADR-048 §1–§3, §8 (amends D14 and D11(4)) | via Q-41f-1 | OQ-369 |
| 3 | OQ-369 | OQ | Cross-region removal quorum with a witness (`53_K2` D9) | (a) | ADR-048 §1 | ratify | CF-191 |
| 4 | Y11-X1 | Y | K2 D9 quorum vs K3 D1 regional adds | (a) | ADR-048 §1–§4 (composed) | via Q-41f-1 | OQ-B3-06 (closed) |
| 5 | Y11-X2 | Y | INV-180 and INV-182 cannot both be ratified | (a) | ADR-048 §7: one combined INV-180; INV-182 merged | — | INV-180, INV-182 |
| 6 | Y11-X3 | Y | Witness jurisdiction lands nowhere | (a) | ADR-048 §6: hashed log only; the home or EU jurisdiction only; DR storage region by default | — | OQ-372 (closed) |
| 7 | X1-G-13 | X1 | KE-rendered documents outlive RM1 | (a) | ADR-049 §2 (D-R1: field filter on `support_sources` + `render_deny_epoch`; whole-page fallback) | — | CF-214 |
| 8 | CF-214 | CF | Reach table "re-render" vs INV-4 | (a) | ADR-049 §2 (CT-363 reach-table rows) | — | X1-G-13 |
| 9 | X1-G-06 | X1 | Meta `noindex` has no emission edge | (a) | ADR-049 §6 (E2 emission node → CT-361 in the docs-append commit; D3 gate) | — | OQ-395 |
| 10 | X1-G-38 | X1 | Who emits FC-1 `withdraw(basis)` | (a) | ADR-049 §7 (docs committer at the purge logical delete; F2's CT-071 consumption is RM1) | — | OQ-411 |
| 11 | X1-G-44 | X1 | Find Similar with a suppressed seed | (a) | ADR-049 §8 (stored vector never read; outcome by basis) | — | OQ-413 |
| 12 | X1-G-45 | X1 | Novelty memory is not a copy class | (a) | ADR-049 §3 (class 32) | — | OQ-414 |
| 13 | X1-G-16 | X1 | The I4 citation index has no owner | (a) | ADR-049 §4 (CT-376 owned by I4; per-region watermark) | — | OQ-399 |
| 14 | OQ-399 | OQ | Owner and CT for the citation index | (a) | ADR-049 §4 | — | X1-G-16 |
| 15 | X1-G-15 | X1 | Redaction scope in stored job outputs | (a) | ADR-049 §5 (per-basis table) | confirm (erasure row) | OQ-398 |
| 16 | OQ-398 | OQ | Redaction scope per basis | (a) | ADR-049 §5. Default: takedown removes quotes and citations; erasure also hides sole-support derived fields | confirm | X1-G-15 |
| 17 | CF-091 | CF | G5 substitutes for every retained segment vs E5 (expedited only) | (a) | ADR-049 §9 (`28_E5` D11 governs; REQ-G5-24 amended) | — | Y7-X16 |
| 18 | Y7-X16 | Y | Purge substitutes (alias) | (a) | ADR-049 §9 | — | CF-091 |
| 19 | CF-054 | CF | `suppressed` absorbing vs the noindex recheck | (a) | ADR-050 §1 (`suppressed(recheck)` / `suppressed(do_not_fetch)`) | — | — |
| 20 | CF-215 | CF | Absorbing `suppressed` vs lift + re-fetch | (a) | ADR-050 §2 (`lifted → admitted`; CT-086 `suppression_lift` with a deadline) | — | X1-G-14 |
| 21 | X1-G-14 | X1 | Lift + re-fetch has no path through C1 | (a) | ADR-050 §2 | — | CF-215 |
| 22 | Y3-X11 | Y | `ai-use=n` is a per-surface exclusion INV-4 cannot express | (a) | ADR-050 §3 (a usage gate with named consumers; `search=n` = basis `usage_pref`) | — | OQ-349 |
| 23 | OQ-349 | OQ | Usage-preference mapping per surface, including Contents | (a) record working default (`54_K3` D5) | ADR-050 §3 | confirm | Y3-X11 |
| 24 | X1-G-18 | X1 | Erratum ≠ change | (a) | ADR-051 §2 (erratum rule (i)–(iii); as-of semantics) | — | OQ-400; OQ-166 (erratum case) |
| 25 | X1-G-19 | X1 | No value-correction intake | (a) | ADR-051 §4 (CT-377; outcomes: recrawl + review item; data-subject claim-scope route) | confirm (scope) | OQ-401; OQ-196 (data-subject half) |
| 26 | OQ-401 | OQ | Value-correction intake scope and outcomes | (a) | ADR-051 §4. Default: internal at C0; public surface `extended` at C1 or later | confirm | X1-G-19 |
| 27 | X1-G-46 | X1 | Copy-group vote after the origin corrects | (a) | ADR-051 §3 (the group votes with the origin's latest version) | — | OQ-415 |
| 28 | X1-G-47 | X1 | Re-delivery key misses cosmetic corrections | (a) | ADR-051 §5 (`content_key` change + story-novelty check) | — | OQ-416 |
| 29 | OQ-158 | OQ | Correction propagation into tenant outputs | (a) record working default (`28_E5` OQ 4) | ADR-051 §6 (enumerate, never rewrite) | confirm | — |
| 30 | Q-41f-7 | §Q | Erasure scope | (a) record working default | ADR-052 | ratify | OQ-375 |
| 31 | OQ-375 | OQ | Global vs region-scoped erasure | (a) | ADR-052 (global) | ratify | Q-41f-7; X1-G-15 |
| 32 | CF-094 | CF | `legal_takedown` purge with no hold vs §512(g) put-back | (b) `54_K3` D3 (no hold for crawled content; put-back hold only for tenant-hosted material) | Cited. ADR-053 §1 records the consequent `28_E5` D11 hold-row amendment | — | — |
| 33 | CF-095 | CF | No per-item disclosure vs the GDPR Art. 19 recipient notice | (d) | Default (ADR-053 §2): no per-item notice at C0; recipients enumerable; `removal.applied` event reserved in `extended` | rule (counsel) | OQ-156, OQ-064 |
| 34 | OQ-156 | OQ | Art. 19 notification of tenants holding redacted outputs | (d) | as row 33 | rule | CF-095 |
| 35 | OQ-157 | OQ | Clear-text escrow for erasure suppressions | (a) | ADR-053 §3 (no escrow; adopts `28_E5` D8 and `54_K3` D11) | confirm | — |
| 36 | OQ-187 | OQ | Hashed do-not-resurrect keys for an erased person | (a) | ADR-053 §4 (adopts `54_K3` D4 with its limits) | confirm | — |
| 37 | OQ-163 | OQ | Personal contact data on shared person entities | (a) | ADR-053 §5 (adopts `54_K3` D4) | confirm | — |
| 38 | OQ-376 | OQ | Is search indexing TDM under DSM Art. 4? | (d) | Default (ADR-053 §6): extraction and generative use are TDM; indexing is `search`; a reversal is a mapping version | rule (counsel) | — |
| 39 | OQ-377 | OQ | Data-broker status; DROP list ingest | (d) | Default (ADR-053 §7): no registration assumed at C0; list ingest is a C2 extension, off | rule (counsel) | — |
| 40 | OQ-379 | OQ | Publish aggregate removal counts? | (d) | Default (ADR-053 §8): internal at C0; a published report uses aggregates only, with a minimum cell count | rule | — |
| 41 | Y11-X9 | Y | Backups ≤ 21 d vs legal-hold exports | (a) | ADR-053 §9 (consistent: backups are never a hold; holds are scoped exports into the sealed store) | — | `53_K2` OQ 8 (no register row) |

**Tally:** (a) 35, (b) 1, (c) 0, (d) 5 = 41.

**Aliases co-located and updated together:**
- X1-G-06 = OQ-395; X1-G-13 = CF-214; X1-G-14 = CF-215; X1-G-15 = OQ-398; X1-G-16 = OQ-399;
- X1-G-18 = OQ-400; X1-G-19 = OQ-401; X1-G-38 = OQ-411; X1-G-44 = OQ-413; X1-G-45 = OQ-414;
- X1-G-46 = OQ-415; X1-G-47 = OQ-416.

**Ratify or close (not counted):**
- **CT-071 enum additions** (`54_K3` D2): ratified by ADR-048 §5, with `usage_pref` from `17_C3` D11 added.
- **The CT-155 region-originated stream** (`54_K3` D1): ratified by ADR-048 §4 as the buffer for when the quorum is unavailable. CT-155 also carries the quorum heartbeat (ADR-048 §3).
- **E5 copy class 31** (`54_K3` D6, 54_K3 OQ 12): ratified by ADR-049 §3.

---

## 2. ADRs written

| ADR | File | Items | Must follow (X2 plan §4) |
|---|---|---|---|
| ADR-048 | `docs/adr/ADR-048-removal-authority-across-regions.md` | Q-41f-1, CF-191, OQ-369, Y11-X1, Y11-X2, Y11-X3 | — (it precedes ADR-049) |
| ADR-049 | `docs/adr/ADR-049-removal-reach-into-derived-copies.md` | X1-G-13, CF-214, X1-G-06, X1-G-38, X1-G-44, X1-G-45, X1-G-16, OQ-399, X1-G-15, OQ-398, CF-091, Y7-X16 | ADR-008 (`doc_key`), ADR-026 (`support_sources`), ADR-048 |
| ADR-050 | `docs/adr/ADR-050-suppression-lifecycle-and-usage-preferences.md` | CF-054, CF-215, X1-G-14, Y3-X11, OQ-349 | ADR-048 (enum) |
| ADR-051 | `docs/adr/ADR-051-corrections-contract.md` | X1-G-18, X1-G-19, OQ-401, X1-G-46, X1-G-47, OQ-158 | ADR-009 (materiality), ADR-031 (FC-1 predicate) |
| ADR-052 | `docs/adr/ADR-052-erasure-scope.md` | Q-41f-7, OQ-375 | ADR-048 |
| ADR-053 | `docs/adr/ADR-053-legal-obligation-and-privacy-defaults.md` | CF-094, CF-095, OQ-156, OQ-157, OQ-187, OQ-163, OQ-376, OQ-377, OQ-379, Y11-X9 | ADR-049 (CT-376), ADR-050 (mapping) |

All six are `Proposed`. ADR-048 and ADR-052 record Q-41(f) working defaults, and G2 ratifies them.

---

## 3. Single-owner interface table (24 contracts)

**Status vocabulary:**
- *reconciled:* the owner is fixed and the semantics are unchanged;
- *amended (ADR):* the semantics change;
- *frozen + additive:* Q-38 C6;
- *new → owned:* a 58_X1 proposal whose owner is now confirmed.

Each status is folded by the coordinator.

| CT | Interface | Producer (single owner) | Consumers | Owner row | Status |
|---|---|---|---|---|---|
| CT-053 | Compliance and residency profiles (ZDR C1; region C2; HIPAA-like C3) | **J1 gateway** (placed by seam). It resolves each request's profile into the TenantContext | all planes | J1 (`50_J1`); origin `11_B1` CT-B1-27 | reconciled: profile contents are J2's data classes (CT-292) and J2 D7's region bundles (Y10 §5); J1 is the single producer of the per-request profile |
| CT-071 | Suppression record, deny epoch, acknowledgement protocol | **K3 removal service** (state held by the cross-region quorum) | every `14_B3` D11 §3 enforcement point; F2; E5; the renderer; H3 `GetVector` | K3 (`54_K3`); origin `14_B3` CT-B3-07 | **frozen + additive** (ADR-048 §5): `basis` + `court_order`, `usage_pref`; sub-bases `erasure:objection`, `policy:<category>`; derived records carry the parent basis. Heartbeat and region-originated adds ride CT-155; no field added |
| CT-127 | Policy-suppression request | **D3** (placed by seam) | K3 machine-directive intake (→ CT-361); removal service | D3 (`23_D3` CT-D3-06) | reconciled: categories from CT-369; enters as a machine-basis CT-361 (`t_rm_accept = t_received`, REQ-K3-02) |
| CT-133 | Purge execution order + per-class receipt entry | **E5** (schema owner). Executors fill entries | E1 (classes 1–7, 26–28) and every class executor; composed by CT-162 | E5 (`28_E5` D11–D12); origin `24_E1` CT-E1-5 | reconciled: the producer column "E5 / K3" becomes E5 alone; K3 consumes receipts through CT-162 |
| CT-160 | Removal closure `closure(scope, basis)` | **E5** | purge executors (E1, E2, G5, F1/F2/F5, I3, I4, I5, E3), K3 | E5 (`28_E5` D10) | amended (ADR-049): step 6 reaches rendered documents by `support_sources`; step 7 queries CT-376 per region; the citation-index proposal moves to CT-376 |
| CT-161 | Copy-class registry | **E5** (schema); owner rows register classes | K3 static check, K2, E5 verification | E5 (`28_E5` D9) | amended (ADR-049 §3): class 31 external processors (K3, ratified); 32 I3 novelty memory; 33 I5 C2 example index (when built); 34 CT-376 citation index (metadata) |
| CT-162 | Purge plan and receipt | **E5** | K3, K2, audit | E5 (`28_E5` D11–D12) | amended (ADR-049 §9: substitutes only on the expedited path; class-21 entry needs CT-376 `indexed_through ≥ t_rm_accept`) and ADR-053 §1 (`hold_until` from CT-364; tenant-hosted RM2 starts at hold expiry) |
| CT-163 | PurgeLog | **E5** | every restore and replay path (E1 DR, G5 rebuild, KE resync, E4 resync) | E5 (`28_E5` D11) | reconciled: replicated with the deny set; restore order is PurgeLog → deny set → serve (ADR-048 §1) |
| CT-164 | Derived suppression request | **E5** | removal service (→ CT-071) | E5 (`28_E5` D8) | reconciled: derive-before-move; the record carries the parent's basis; a lift of the parent lifts its derivations by id |
| CT-292 | Data-handling policy + sink registry | **J2** (placed by seam) | every sink; K3 | J2 (`51_J2` D6) | amended (ADR-053 §9): content-bearing backups are registered sinks with ≤ 21 d retention; the legal-records store is a sealed sink with no serving path |
| CT-337 | `UsagePreference` (on CT-074 metadata) | **C3** (placed by seam) | D3, K3, B3 enforcement points, H5, I1, I2, I3, Contents `summary`, F2 | C3 (`17_C3` CT-C3-06) | amended (ADR-050 §3): named consumer map; `search=n` → `usage_pref` suppression; `ai-use=n` → usage gate; mapping = K3's signed `usage_pref_mapping` |
| CT-361 | `RemovalRequest` | **K3 intake adapters** | removal service | K3 (`54_K3` CT-K3-1) | amended: E2's parse-time robots emission is a machine-directive adapter (ADR-049 §6); intake in any region proposes to the quorum leader (ADR-048 §2) |
| CT-362 | `RemovalDecision` | **K3 removal service** | CT-071 writer (quorum), E5, CT-371 | K3 (`54_K3` CT-K3-2) | reconciled: `t_rm_accept` = the quorum commit (ADR-048 §1); `region_scope` default per ADR-052 |
| CT-363 | Basis policy table (versioned, signed) | **K3** | B3 enforcement points, E5, C1, C2, C6, H3, H5, I4 | K3 (`54_K3` CT-K3-3) | amended: ADR-049 §2 (rendered-document reach rows) and §5 (job-output redaction per basis); ADR-050 §2 (`lift_refetch_deadline` column); ADR-052 (erasure global); ADR-053 §1 (crawled `legal_takedown` hold 0) |
| CT-364 | `LegalHold` | **K3 (legal role)** | E5 (CT-162 `hold_until`), E1 exports (class 27), preservation store | K3 (`54_K3` CT-K3-4) | reconciled: the only override of purge and ZDR; backups are never a hold (ADR-053 §9) |
| CT-365 | Egress register | **K3** | network policy, deploy lint, K2 | K3 (`54_K3` CT-K3-5) | amended (ADR-048 §6): removal-quorum peering endpoints added as allow-list entries |
| CT-366 | Untrusted-input isolation register | **K3** | C4, C5, D1, D2, F2, H5, I1–I5, K2 | K3 (`54_K3` CT-K3-6) | reconciled: ADR-049 §6's emission node reads the typed IR field outside the PROC sandbox |
| CT-367 | Secret-custody register | **K3** | every key holder, K2 | K3 (`54_K3` CT-K3-7) | reconciled: + quorum-log envelope keys (ADR-048 §6) and the per-region do-not-resurrect salt (ADR-053 §4); key states per ADR-040 |
| CT-368 | Artefact-attestation policy | **K3** | deploy admission, E3 model registry, C3 policy registry | K3 (`54_K3` CT-K3-8) | reconciled: CT-363 and `usage_pref_mapping` are signed policy artefacts |
| CT-369 | Content-policy categories | **K3** | J1 S6, D3 (CT-127), J2 (CT-294) | K3 (`54_K3` CT-K3-9) | reconciled: categories populate the `policy:<category>` sub-basis (ADR-048 §5) |
| CT-370 | Dataset-terms registry | **K3** | C1/E1 (`acquisition_basis`), F2 (`license_class`), D3 | K3 (`54_K3` CT-K3-10) | reconciled: `no_pii_harvest` bars person-claim extraction (ADR-053 §5) |
| CT-371 | Requester notice | **K3 removal service** | requester | K3 (`54_K3` CT-K3-11) | reconciled: never sent to tenants per item; the reserved `removal.applied` event is I4's, not CT-371's (ADR-053 §2) |
| CT-376 | I4 citation index (table) | **I4** (placed by seam; owner confirmed, OQ-399) | E5 closure (CT-160), K3 (REQ-K3-31), I3 | I4 (`45_I4`); origin 58_X1 X1-G-16 | **new → owned** (ADR-049 §4): `(doc_key \| entity_id) → (team, job_id, item_id)`; one instance per region; `indexed_through` watermark; copy class 34 |
| CT-377 | `CorrectionRequest` (intake record) | **K3 intake** | F4/F3 review, C2 (CT-086 `correction_report`) | K3 (`54_K3`); origin 58_X1 X1-G-19 | **new → owned** (ADR-051 §4): outcomes are recrawls and review items only; a data-subject route goes to claim-scope `erasure:objection` |

**Contracts outside this cluster that the ADRs touch.** The consolidator should merge each into its owning cluster's row.

| CT | Touched by | Change |
|---|---|---|
| CT-155 | ADR-048 | heartbeat + region-originated add stream |
| CT-078 | ADR-050 | `suppressed(recheck)` / `suppressed(do_not_fetch)`; `lifted → admitted` |
| CT-086 | ADR-050, ADR-051 | reasons `suppression_lift` (with deadline) and `correction_report` |
| CT-068 | ADR-049 §7 | the `withdraw` emitter |
| `EntityPageRender` (ADR-026, provisional CT-X2-KB-01) / CT-207 | ADR-049 §1–§2 | + `render_deny_epoch` and URL-derived probe keys per support (additive); `fields[].support_sources` already present |
| CT-315 | ADR-049 §8 | deny check in `GetVector` |
| CT-267 | ADR-049 §3 | purge key `(monitor_id, doc_key)` |
| CT-268 | ADR-051 §5 | `content_key` stamp |
| CT-191 | ADR-051 §2 | `rule = correction` |

---

## 4. Invariant table (14 invariants)

| INV | Statement (short) | Holds end to end | Evidence |
|---|---|---|---|
| INV-4 | Removal dominates on every read path | **yes, with ADR** | **Walks** (58_X1 §4): held on walks c and e; at risk on a (X1-G-06), b (X1-G-13), d (X1-G-13, -15, -16, -44, -45) and under home loss (CF-191). **Closed by:** ADR-049 §2–§8 (derived copies), ADR-048 §3 (heartbeat freshness), ADR-050 §2 (lift companion). **Mechanism refinement** (58_X1 inv-x1-a) adopted; the frozen text is unchanged (Q-38 C6). **Residual dependency:** ADR-026's per-field provenance; until then the whole-page fallback holds INV-4 by over-hiding |
| INV-10 | Region confinement | **yes** | **Walks:** held on a, b and c (58_X1 §4); walk e's X1-G-63 is wording only and belongs to ADR-016. **This cluster keeps it:** the quorum holds hashed records and adds no jurisdiction (ADR-048 §6); tenant-region bases stay in-region, and pinned tenants' outputs are redacted in-region (ADR-052 §2, §6); CT-376 is per region (ADR-049 §4) |
| INV-52 | Purge completeness: every copy class registered | **yes, with ADR** | The registry was incomplete: novelty memory was unregistered (X1-G-45), and the I5 example index and CT-376 were absent. ADR-049 §3 registers classes 31–34. The static check and weekly canary purge enforce it (`28_E5` D9, D12; REQ-E5-25) |
| INV-67 | Migrations never shrink removal coverage | **yes** | `28_E5` D8 (derive-before-move + derive-on-sight); held on walk e (58_X1 §4) and on walk d's normalisation variant (X1d §2). ADR-053 §3–§4 keeps re-keying and salt rotation on this path |
| INV-68 | Removal closure within RM2 | **yes, with ADR** | At risk on walk d (X1-G-45) and held on walk e (58_X1 §4). ADR-049 §3 (class 32) closes it. Holds are receipted exceptions (`54_K3` D11; ADR-053 §9); lifts never un-purge (ADR-050 §2) |
| INV-145 | Removal reaches code examples, including cluster representatives, within RM1 | **yes** | Not exercised by the five walks. `49_I5` FD-8 supplies the RM1 mechanism (deny bitmap at query, hydration re-check, re-election at build); ADR-049 §3 (class 33) adds the RM2 purge of the C2 example index |
| INV-148 | Retention class dominates sinks | **yes** | Not exercised by the walks. **Mechanisms:** `51_J2` D6 (emission-time classes, sink registry, canary audit); `54_K3` D6 (class 31 retention bound); ADR-053 §9 (backups are registered ≤ 21 d sinks); ADR-049 §4 (CT-376 holds ids only, in-region). The 10-minute ZDR hold (REQ-I4-32, REQ-J2-07) is applied in the agentic-shell cluster |
| INV-180 | One home, fenced; one cross-region quorum | **yes, with ADR** | Combined with INV-182 (ADR-048 §7). At risk on walks a, b and d under home loss (CF-191). The quorum heartbeat makes D14's "keeps serving" true (ADR-048 §3). Drills K2-1 and K2-11 |
| INV-181 | Every suppression has a basis and evidence | **yes** | Not listed by the walks. **Mechanisms:** `54_K3` D1 intake; meta-noindex evidence = `obs_id` (ADR-049 §6); `usage_pref` / noindex evidence and lift evidence (ADR-050 §4); derived records link through CT-164 |
| INV-182 | Adds commute; lifts single-writer | **yes, with ADR** | Merged into INV-180 (ADR-048 §7). Its semantics become the quorum's: adds are idempotent inserts from any region, and lifts are leader-issued by id |
| INV-183 | Registered egress only | **yes, with ADR** | `54_K3` D7 (register + default-deny lint). ADR-048 §6 registers the quorum peering. The job-originated live-fetch case (X1-G-22) belongs to ADR-003 |
| INV-184 | Untrusted bytes without secrets or routes | **yes** | `54_K3` D8 (three tiers). ADR-049 §6 places the robots emission after the sandboxed parse, on the typed field. Walk a's parse path is not contradicted |
| INV-185 | Attested, non-executable artefacts only | **yes** | `54_K3` D10. CT-363 and `usage_pref_mapping` are signed policy artefacts (ADR-050 §3). Not contradicted by the walks |
| INV-186 | Legal hold is the only override | **yes** | Held on walk d (58_X1 §4). ADR-053 §1 (the tenant-hosted put-back runs as a `LegalHold`) and §9 (backups are never a hold) |

---

## 5. Amendments to frozen or HLD text (for Y13, HLD v2)

| Text | Amended by | Change |
|---|---|---|
| `14_B3` D14, first bullet | ADR-048 §8 | the removal service's state is a cross-region quorum; review and the legal store stay home |
| `14_B3` D14, failover bullet | ADR-048 §8 | freshness is met by the heartbeat; fail closed only when partitioned from the quorum |
| `14_B3` D11(4) | ADR-048 §3 | fail closed when the newest applied heartbeat is older than `D_max` |
| HD-10 | ADR-048 §8 | one stated exception: removal state is replicated by quorum |
| `14_B3` D11 §2 reach table | ADR-049 §2, §5 | rendered-document reach rows; job-output redaction per basis |
| `15_C1` D9 | ADR-050 §1–§2 | sub-states of `suppressed`; the lift transition |
| REQ-K3-06 | ADR-048 §8 | quorum-committed adds; region-originated adds only while the quorum is unreachable |
| REQ-G5-24 | ADR-049 §9 | substitutes only on the expedited path |
| `28_E5` D11 hold row | ADR-053 §1 | crawled takedown hold 0; tenant-hosted hold by `LegalHold` |
| `48_I3` D12 and INV-136 | ADR-051 §5 | the re-delivery key becomes a `content_key` change plus the novelty check |
| INV-180 / INV-182 | ADR-048 §7 | one combined statement |

CT-071 (CT-B3-07) is not amended beyond additive enum values (Q-38 C6).

---

## 6. Additional ADRs needed

**None.** Every topic fits the six assigned ids.

**Cross-cluster hand-offs for the consolidator** (no new ADR ids):
1. **ADR-026 (ke-boundary)** already records `fields[].support_sources` (`source_key`, `obs_id`, `claim_id`, …) on `EntityPageRender` (provisional CT-X2-KB-01). Two additive fields remain for the consolidator: `render_deny_epoch`, and the URL-derived probe keys per support (`doc_key`, `url_key`, `content_digest`). The same applies to FC-4 (CT-207) records.
   - Until they land, ADR-049 §2 uses the conservative bound "the newest epoch sealed before `t_render − D_max`".
   - This meets the X2 plan's §4 item 3.
2. **ADR-028** adopts CF-110's fragile-statement read rule. ADR-049 §2 uses it for field withholding, and ADR-028 says so too.
3. **ADR-010** states that X1-G-06 and X1-G-38 are ADR-049's. ADR-049 §6–§7 therefore writes both E4 edge-register rows itself (transport, record, effect key), and ADR-011 lists the robots emission node. 58_X1 Verdict 8 lists both edges among "the four unowned edges".
4. **ADR-031** owns CT-068's emission predicate. ADR-049 §7's emitter statement merges into the same CT-068 row.
5. **ADR-015** assigns CT-268's producer. ADR-051 §5 needs a `content_key` stamp beside `last_material_release`. INV-136's text changes with it, which matters to the cluster that checks INV-136.
6. **ADR-023** defines structural copy groups. ADR-051 §3 states their vote after a correction.
7. **ADR-037** places the `ai-use` gate before generative packing (ADR-050 §3).
8. **ADR-033's** generative-cache TTL bounds how long a usage-mapping change takes to reach cached outputs.
9. **ADR-045** applies `54_K3` D6's 10-minute ZDR terminal hold (REQ-I4-32, REQ-J2-07). It is listed in 54_K3 OQ 12 but sits outside this cluster.
10. **ADR-003:** the lift re-fetch (ADR-050 §2) passes Q-39(a) robots precedence.
11. **ADR-054 (worksheet) DI deltas:**
    - `deny_recent_adds_window_h` = 24;
    - `removal_quorum_voters` = 5 (2 + 2 + witness);
    - `support_keys_per_rendered_doc` (measured by the renderer; PROPOSED "a few hundred");
    - `lift_refetch_deadline_h` per basis (24 / 72 / per order);
    - `transparency_min_cell` = 10;
    - plus `54_K3` §1's proposed deltas (`removal_requests_reviewed_month`, `review_min_per_request`, `rm0_business_days`, `deny_epoch_s`).
12. **ADR-066 (glossary):** `render_deny_epoch`, recent-adds window, usage gate, erratum (vs change), `suppressed(recheck)`, `suppressed(do_not_fetch)`, `lifted`, removal quorum heartbeat.

---

## 7. G2 batch (operator exposure)

| Item(s) | Ask | Recommended default (the build runs on it now) | ADR |
|---|---|---|---|
| Q-41f-1 / OQ-369 | Ratify removal across regions | quorum (2 + 2 + witness) with K3's add/lift semantics; witness in the home jurisdiction's DR region | ADR-048 |
| Q-41f-7 / OQ-375 | Ratify erasure scope | global; region scope only for mappable court orders and tenant-region bases | ADR-052 |
| CF-095 / OQ-156 | Art. 19 recipient notice | no per-item notice at C0; enumerable; reserved `extended` event | ADR-053 §2 |
| OQ-376 | Is indexing TDM? | no: extraction and generative use are TDM; indexing is `search` | ADR-053 §6 |
| OQ-377 | Data-broker status and DROP ingest | no registration assumed at C0; ingest is a C2 extension, off | ADR-053 §7 |
| OQ-379 | Transparency report | internal at C0; if published, aggregates with a minimum cell of 10 | ADR-053 §8 |
| X1-G-15 / OQ-398 | Erasure reach into derived job-output values | yes: sole-support derived fields are hidden under erasure | ADR-049 §5 |
| X1-G-19 / OQ-401 | Offer a value-correction channel? | internal at C0; outcomes are recrawl + review; public surface `extended` at C1 or later | ADR-051 §4 |
| OQ-349, OQ-158, OQ-157, OQ-187, OQ-163 | Confirm (low stakes) | as each ADR states | ADR-050, -051, -053 |

None of these contradicts a ruled HD or §Q item, so no Q-25 interrupt arises.

---

## Open questions

1. **Witness site.** ADR-048 assumes the DR storage region lies in the home jurisdiction. K3 confirms this at site selection, and if it does not hold, the witness moves to the EU region's jurisdiction.
2. **Lift re-fetch deadlines** (24 h owner, 72 h counter-notice) are PROPOSED (E5). K2 measures them against C2's priority class.
3. **The typo-distance erratum trigger** (ADR-051 §2 (iii); ≤ 2 characters) is PROPOSED. F6 audits its precision, and a policy version disables it.
4. **`support_keys_per_rendered_doc`** is unmeasured until the renderer exists (ADR-026). The recent-adds design bounds probe cost whatever the value.
5. **Counsel items** (record retention 3 years and identity-proof references 90 days, `54_K3` OQ 8; §2258A, OQ-378) are not in this cluster. ADR-053 cites the first as PROPOSED.

## Spec requirements emitted

Provisional ids (cluster-scoped; the consolidator renumbers them). Each amends or extends a REQ named in its ADR.

1. **REQ-X2-RC-01 (MUST)** The removal quorum's heartbeat is the `D_max` freshness proof. A replica fails closed only when its newest applied heartbeat is older than `D_max`. *Acceptance:* the K2-1 drill, plus a quiet-outage fixture (home lost, no adds for 30 min, no EU replica fails closed).
2. **REQ-X2-RC-02 (MUST)** Region-originated adds are written only while the quorum is unreachable, are enforced locally at once, never renew freshness, and merge by union. *Acceptance:* the K2-11 drill, plus a merge-diff after reconnection.
3. **REQ-X2-RC-03 (MUST)** Rendered KE documents carry per-field `support_sources` and `render_deny_epoch`. H5 withholds citations and affected field values before highlights and packing, and withholds the whole document when provenance is missing. *Acceptance:* the REQ-X1d-03 fixture, plus a v0 no-provenance fixture.
4. **REQ-X2-RC-04 (MUST)** Copy classes 31–34 are registered, and any write path that creates content outside a registered class fails the static check. *Acceptance:* the weekly canary, plus a planted-class test.
5. **REQ-X2-RC-05 (MUST)** The `ai-use` gate is enforced at H5, I1, I2, I3, Contents `summary` and F2, from CT-337. *Acceptance:* the REQ-K3-16 mapping matrix run per consumer.
6. **REQ-X2-RC-06 (MUST)** F4's erratum rule applies only under triggers (i)–(iii). An in-place change on a time-varying predicate with no signal stays a transition. *Acceptance:* the REQ-X1d-02 fixture, plus an officer-change fixture.
7. **REQ-X2-RC-07 (SHOULD)** Any published removal report merges per-basis cells below 10. *Acceptance:* a report-generator test.

## Register deltas

**Conflicts:**
- **resolved:** CF-191 (ADR-048); CF-214 and CF-091 (ADR-049); CF-054 and CF-215 (ADR-050).
- **CF-094:** resolved (`54_K3` D3; recorded in ADR-053 §1).
- **CF-095:** working default (ADR-053 §2); G2 rules.

**Open questions:**
- **answered:** OQ-369 and OQ-372 (ADR-048; OQ-369 for G2 ratification); OQ-395, OQ-399, OQ-411, OQ-413 and OQ-414 (ADR-049); OQ-349 (ADR-050); OQ-400, OQ-415, OQ-416 and OQ-158 (ADR-051); OQ-157, OQ-163 and OQ-187 (ADR-053).
- **working default, G2:** OQ-398 (ADR-049 §5); OQ-401 (ADR-051 §4); OQ-375 (ADR-052); OQ-156, OQ-376, OQ-377 and OQ-379 (ADR-053).
- **partly answered:** OQ-196 (its data-subject half, by ADR-051 §4).
- **narrowed:** OQ-064 (ADR-053 §2).
- **closed:** OQ-B3-06 (ADR-048).

**Contracts:** §3 above. That covers the 24 owned rows and the nine touched rows (CT-155, CT-078, CT-086, CT-068, CT-069/CT-207, CT-315, CT-267, CT-268, CT-191).

**Invariants:**
- INV-180 takes the combined text, and INV-182 becomes "merged into INV-180 (ADR-048)".
- INV-4's mechanism refinement (inv-x1-a) is ratified.
- **Proposed, for the coordinator to number:**
  - the companion "a lifted suppression restores reachability within the basis' lift deadline" (inv-x1d-c);
  - "a page whose usage preference reserves AI use is never a generative-stage or KE-extraction input".
- INV-91's refinement (inv-x1d-b) is ratified by ADR-051 §2.
- INV-136's text is amended by ADR-051 §5.
- INV-10, 52, 67, 68, 145, 148, 181 and 183–186 are confirmed end to end (X2), per §4.

**Glossary:** §6 item 12.

**Design inputs:** §6 item 11.

**Risks (candidates):**
- the whole-page fallback over-hides entity pages until ADR-026 ships per-field provenance (medium likelihood, low impact);
- the typo-distance erratum trigger misreads a short real rename (low likelihood, medium impact; mitigated by the F6 audit);
- the witness site adds an operated location (certain, low impact).
