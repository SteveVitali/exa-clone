# ADR-053: Legal-obligation and privacy defaults

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K3-09, REQ-K3-12, REQ-K3-13, REQ-K3-14, REQ-K3-16, REQ-K3-21, REQ-K3-31, REQ-K3-32, REQ-K2-21, REQ-E5-21, REQ-E5-23; INV-186, INV-148, INV-85, INV-67, INV-52
- **Spec:** Part XII (cross-cutting: security and compliance; legal holds; data handling); Part VII (F1 predicate registry, F3 tombstones); Part X (I4 reserved event); Part VI (E5 hold table)

## Context

`54_K3` answered or hedged a set of legal and privacy questions that plane notes had routed to K3 or to the operator. X2 records each as a decision or a working default (X2 plan §2, last paragraph: operator questions Q-39 did not name become ADRs on the working default and are flagged for G2).

| Question | Item | Where it was raised, and what is open |
|---|---|---|
| Put-back hold | CF-094 | `14_B3` D11 maps `legal_takedown` to purge with no hold, while `28_E5` D11 offers an optional hold `H_b ≤ D_force − 7 d`. `54_K3` D3 resolved it: no hold for crawled content; the put-back hold applies only to tenant-hosted material |
| Recipient notice (was GDPR Art. 19; a product choice after ADR-074) | CF-095 = OQ-156; OQ-064 narrowed | No per-item disclosure vs Art. 19's duty to notify recipients of erasure, for stored tenant outputs only (`28_E5` OQ 2; `54_K3` D12) |
| Clear-text escrow for erasure suppressions | OQ-157 | `28_E5` D8 chose derive-before-move plus derive-on-sight with no escrow. `54_K3` D11 drops erasure clear text at close |
| Do-not-resurrect keys | OQ-187 | `31_F3` D13; `54_K3` D4 adopted them with limits |
| Personal contact data on shared person entities | OQ-163 | `29_F1`; `54_K3` D4 adopted the exclusion |
| Does an AI-use reservation also exclude search indexing? (was: is indexing TDM under DSM Art. 4; product policy after ADR-074) | OQ-376 | `54_K3` D5, §7.4 |
| Data-broker status and DROP list ingest | OQ-377 | `54_K3` F8; the list format is unread |
| A transparency report | OQ-379 | `54_K3` D2 |
| Backups vs legal holds | Y11 X-9 | `53_K2` OQ 8. Content-bearing backups ≤ 21 d (REQ-K2-21) vs E1 class 27 legal-hold exports (`24_E1` D11(4)) |

## Decision

**1. Put-back hold (CF-094).** This adopts `54_K3` D3 (REQ-K3-09).
- **Crawled content: no purge hold.** A takedown of a location tool is satisfied by read-time suppression (§512(d), `54_K3` F4). A put-back is a lift followed by a re-fetch (ADR-050).
- **Tenant-hosted material (C3 private corpora):** suppressed at once. Purge is held 14 business days + 2 days for the §512(g) put-back window, and a repeat-infringer strike goes on CT-294. RM2 for this sub-basis starts at hold expiry, which is a stated exception (REQ-K3-05).
- **Amendment to `28_E5` D11.** Its `legal_takedown` hold row reads "crawled: 0; tenant-hosted: put-back window via a `LegalHold` (CT-364)".

**2. Recipient notice (CF-095; OQ-156).** A product choice: the GDPR Art. 19 duty is out of scope (Q-43(c); ADR-074).
- No per-item notice is sent to tenants at C0, because a notice would disclose the erasure to a third party (`14_B3` D11 §10).
- The enumeration below is kept as product policy. It serves ADR-049 §5's redaction of stored outputs and incident response.
- The recipient set is always enumerable within 24 h through the I4 citation index (CT-376, ADR-049) and the sink registry (CT-292) (REQ-K3-31).
- An `extended` webhook event, `removal.applied {job_id, item_ids[]}`, is reserved in I4. It carries no scope or basis, and it can be enabled as a product option without new computation (`54_K3` D12).

**3. No clear-text escrow (OQ-157).** This adopts `28_E5` D8 and `54_K3` D11.
- Scope clear text exists only in the sealed, region-local legal-records store while the request is open. It is dropped at close.
- It survives beyond close only under a `LegalHold` (CT-364) that names it.
- Identity-proof references are kept to close + 90 d, and request records to close + 3 years. Both values are PROPOSED for counsel (`54_K3` OQ 8).
- Suppressions are re-keyed under identity-policy changes by derive-before-move and derive-on-sight (INV-67; CT-164), never from escrowed text.

**4. Do-not-resurrect keys (OQ-187).** This adopts `54_K3` D4 with its limits (REQ-K3-13).
- The keys are salted hashes of F3's strong identifiers and name-plus-qualifier keys, under a per-region salt held in the KMS (CT-367).
- Their only use is blocking a re-mint (INV-85).
- They are kept while the suppression is active, and dropped on an administrative lift.
- Analytics, Resolve features and every export are denied access to them.
- A salt rotation is an E5 migration that uses derive-before-move.

**5. Personal contact data (OQ-163).** This adopts `54_K3` D4 (REQ-K3-12).
- **Shared person entities** carry no personal email or phone predicates, and no `special`-sensitivity predicates; the schema lint rejects them.
- **Organisations** may carry public contact points.
- **Personal contact data** is allowed only in tenant-scoped (C3) or job-scoped fields, for example a Websets enrichment result. Those fields inherit the tenant's data class (CT-292) and are never written back to the KE (the HD-8 write-back filter).

**6. AI-use reservations and indexing (OQ-376).** Product policy (ADR-074). This adopts `54_K3` D5 and §7.4 (REQ-K3-16) without their EU-law basis.
- An express machine-readable AI-use or TDM reservation excludes KE claim extraction and generative use (ADR-050). The DSM Art. 4(3) and AI Act Art. 53 basis is withdrawn (ADR-074); the rule stands as product policy.
- Search indexing is the vocabulary's `search` category and is kept.
- The stricter reading (a reservation also excludes search indexing) is a `usage_pref_mapping` version, applied at serving and extraction time with no re-crawl.

**7. Data-broker status and list ingest (OQ-377).** Working default; **G2 and counsel rule**.
- At C0 the program assumes no data-broker registration.
- DROP-style list ingest (REQ-K3-32) is a C2 extension, off by default. When enabled, it pulls at least every 45 days, matches lists against CT-183's strong-key index, and emits entity-scoped erasures.
- The match key is an assumption, because the list format is unread (`54_K3` F8, INACCESSIBLE).

**8. Transparency report (OQ-379).** Working default; **G2 rules**.
- Aggregate counts per basis per quarter go to an internal report at C0 (`54_K3` D2).
- If a report is published, it uses aggregates only, with per-cell counts below a floor merged into "other" (PROPOSED floor: 10), so that a single erasure cannot be inferred.

**9. Backups vs legal holds (Y11 X-9).** These are consistent, and that is recorded here.
- **Backups are never a hold mechanism.** Content-bearing backups expire ≤ 21 days, with no exception (REQ-K2-21). The purge receipt enumerates backup classes (E5 class 26).
- **A hold is met only by a scoped export.** The export goes into the sealed legal-records or preservation store under a `LegalHold` (CT-364; E1 class 27), with an end date and a custodian role, and is audited (INV-186; REQ-K3-21).
- **Restores never bring held material back.** Restores apply the PurgeLog and the deny set first, and never restore the legal-records store into a serving region (`54_K3` D11; REQ-E5-23).

## Consequences

**Good:**
- One record carries every legal default that plane notes assumed.
- Each "operator" item has a working default the build can use now. A reversal is a policy-artefact or basis-table version, except list ingest, which is an extension that is already designed.
- INV-186 stays the single override of purge and ZDR, and backups cannot become a silent second one.

**Bad:**
- Items 7 and 8 rest on legal readings the program cannot make, and items 2 and 6 are product choices (ADR-074). If one is reversed, a contract changes:
  - item 2: enabling the event;
  - item 6: a mapping version;
  - item 7: enabling ingest and registration duties;
  - item 8: publication.
- No escrow means a future identity policy that cannot be derived from hashed keys has to rely on derive-on-sight at intake only.

## Alternatives considered

- **A purge hold for crawled takedowns.** Rejected: §512(g) put-back concerns subscriber-hosted material, and a lift plus re-fetch restores crawled content (`54_K3` D3).
- **Per-item recipient notice by default.** Rejected: it leaks erasures to third parties. **Never notifying, and keeping no enumeration**, also rejected: a later ruling would then be expensive (`54_K3` D12 (b)).
- **Escrowing clear text to re-key future policies.** Rejected: it keeps erased URLs, which can name the person, in clear text indefinitely (`28_E5` D8 (a)).
- **Excluding person entities at C0.** Rejected: it drops a Q-13 vertical (`54_K3` D4 (c)).
- **Treating an AI-use reservation as a search exclusion by default.** Rejected as the default: it would remove reserving sites from Search, which the usage vocabulary keeps separate. It is kept as a mapping-version switch.
- **Using long-retention backups as a hold store.** Rejected: it makes purge receipts untrue (`53_K2` D8 (b)).

## Revisit trigger

Reopen this decision if any of the following happens:
- Counsel or the operator rules on data-broker status or on publishing a transparency report, or the product changes its recipient-notice or AI-use mapping choice (ADR-074).
- A tenant-hosted (C3) corpus launches, which makes the put-back hold live.
- A regulator or court treats hashed do-not-resurrect keys as disproportionate retention.
- A legal hold is requested whose basis cannot be met by a scoped export within the 21-day backup horizon.

- **Amended by:** ADR-080 (item 5; Q-46(e)): item 1's tenant-hosted hold ends for bytes the tenant itself deletes: a tenant's own document, corpus or team delete purges and destroys the corpus key ≤ 24 h whatever legal or §512(g) hold exists. INV-186 never overrides a tenant's own delete of tenant-uploaded content.

- **Amended by:** ADR-081 (item 1; Q-50): item 1's tenant-hosted bullet as amended by ADR-080. A tenant's own delete still ends the §512(g) put-back hold and any voluntary or policy hold, but a copy under a legal preservation obligation (a court order, subpoena or other legal process; 18 U.S.C. §2258A(h) or a §2703(f) request; a litigation hold the operator is legally obliged to keep) survives it as item 9's scoped export in the sealed legal-records store, re-encrypted under that store's key at seal time, never served, and destroyed when the obligation ends. INV-186's scope is narrowed the same way.
