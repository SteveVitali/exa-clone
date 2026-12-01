# ADR-080: Ratification (G4): the operator's product rulings (Q-46) and the coordinator's rulings (Q-47), X14's compat parity flips and X15's parity items; a tenant's own delete outranks every hold (narrowed by ADR-081: legal preservation survives); ADR-076…079 Accepted

- **Status:** Accepted (G4 ratification: records Q-46, answered by the operator, and Q-47, confirmed by the operator, 2026-12-01; item 35 records Q-48, answered by the operator, 2026-12-01; item 36 records Q-49, the coordinator's close-out applications)
- **Date:** 2026-12-01
- **Ticket:** X16
- **Requirement ids:** amended: REQ-H3-08, REQ-H3-20, REQ-B1-20, REQ-B1-09, REQ-B1-32, REQ-B1-50, REQ-X8-2, REQ-A3-04, REQ-B1-34, REQ-X9-02, REQ-X9-13, REQ-X9-14, REQ-X9-15, REQ-X9-17, REQ-X9-20, REQ-X9-26, REQ-C6-03, REQ-X11-06, REQ-X2-63, REQ-E5-24, REQ-K3-09, REQ-K3-21, REQ-B1-01, REQ-B3-26, REQ-E5-19, REQ-E5-20, REQ-F5-25, REQ-K3-05, REQ-K3-20, REQ-O6-202, REQ-X1-01, REQ-X4-24, REQ-X10-11 (round 3, row O9); amended at the O7 close-out (Q-48, Q-49): REQ-B1-04, REQ-C6-04, REQ-G4-18; INV-18, INV-116 and INV-186 take the texts of items 3, 1 and 5. No new requirement.
- **Spec:** Part 0 (§0.3 row 14); Part I (§I.2, §I.3.3, §I.3.8, §I.3.9, §I.6.1, §I.6.3, §I.6.4, §I.6.9, §I.6.16, §I.7); Part II (§II.6 GAP O2-II-1); Part III (§III.5 LT3, §III.9, §III.10.1, §III.14.3 rows 18, 116 and 186, §III.15.3); Part IV (REQ-C6-03; REQ-C6-04 at the O7 close-out); Part V (§V.3.7.2); Part VI (§VI.5.5 copy-class registry); Part VII (§VII.5.5, §VII.5.7); Part VIII (§VIII.5.6; §VIII.4.2 REQ-G4-18 and §VIII.4.4 at the O7 close-out); Part IX (§IX.2.6, §IX.3); Part X (§X.1, §X.3.6); Part XI (§XI.3); Part XII (§XII.2.3, §XII.3); Part XIII; Part XV (§XV.8 REQ-X4-24 and MG-S7; §XV.10 REQ-X10-11); Appendices B and E (regenerated); the digest. Anchors: `77_X16` §Spec allocation.
- **Amends:** ADR-035 (item 7), ADR-042 (item 1, through ADR-076 item 7), ADR-047 (item 1), ADR-049 (item 3), ADR-050 (item 3), ADR-053 (item 1), ADR-054 (item 8), ADR-075 (item 7), ADR-076 (items 1, 2, 5, 7, 8, 10 and 11; Consequences; Alternatives; Revisit trigger), ADR-077 (items 1, 2, 5, 6, 7, 9 and 13; Consequences; Revisit trigger), ADR-078 (items 1, 4, 5, 9 and 10), ADR-079 (items 6 and 9). Each carries an appended `Amended by: ADR-080 (item n)` line; its own text is not rewritten.

## Context

- **G4.** The operator answered the round-2 product questions (Q-46 (a)–(h)) and confirmed the coordinator's seventeen rulings (Q-47 (1)–(17)) on 2026-12-01 (both received 2026-12-01T01:34:53Z; ledger §Q).
- **Inputs.**
  - Row X15 ran the Q-46(d) parity checks. Its live-API record is omitted from the public edition (Q-51; ADR-081 item 2).
  - Row X14 (`76_X14`) ran the Q-46(b) parity sweep over 62 compat deltas: 3 flip, 44 keep, 15 out of scope.
- **What this ADR does.**
  - It records one item per ruling, per X15 item and per X14 flip.
  - Each item names the ADR text it amends, with the old and the new text.
  - Where a ruling reverses a working default (Q-46(e); Q-47(5) and (8)), the reversed text is quoted.
  - It argues no ruling. Legal exposure is recorded as a risk and a counsel-review item (item 5).
- **One item of this row (item 28).** An Answer about a fictional company is exactly the clone's empty-gate fixture class: REQ-I1-14's acceptance is "a fictional-entity fixture makes zero gateway calls", and ADR-047 item 1 zero-prices that answer. The reference's pricing page lists `/answer` at a flat price per request with no exemption stated (S-052; `72_X12` F4). ADR-076's revisit trigger names this case ("billing an empty-retrieval Answer (item 11 (ii))"). No ADR states a safety or correctness reason for the zero price, so under Q-46(b) it flips.

## Decision

Items 1–8 record Q-46, items 9–25 record Q-47, items 26–29 record X15's items, items 30–33 record X14's flips and reasons, item 34 records the worksheet version, and item 35 records Q-48.

### A. Q-46: the operator's product rulings

**1. Q-46(a): the compat syndicated-copy cap is lifted (amends ADR-076 item 1, its Consequences, its Alternatives and the revisit trigger it gave ADR-035; INV-116's `compat` clause; `76_X14` D1).**
- *Old (ADR-076 item 1, `compat` bullet):* "Members are emitted in member-level fused-score order, and at most 5 per key (PROPOSED: the `alternates[]` bound, so a story yields at most 6 copies)."
- *New:* "Members are emitted in member-level fused-score order, with no per-key cap: every eligible, servable member seen in the execution (Q-46(a))."
  - Unchanged: the `cluster_suspect` rule (a key with more than 100 members seen is not collapsed, and is alarmed), the pipeline order, and the rule that copies never take rerank-window slots.
  - `extended` keeps one result per key, with `alternates[]` naming the first 5 members.
- *Old (INV-116, `compat` clause):* "in `compat`, items that share a `cluster_id` are the expanded cross-host members of one key (≤ 5 beside the representative, ADR-076 item 1)".
- *New:* "in `compat`, items that share a `cluster_id` are the expanded cross-host members of one key (every eligible member seen, uncapped; Q-46(a), ADR-080 item 1)".
- *Old (ADR-035 Consequences, as rewritten by ADR-076 item 1):* "The residual differences are ranking only: copies follow their representative, and there are at most 5 per key."
- *New:* "The residual difference is ranking only: copies follow their representative. Ranking is not contract (ADR-035 item 7)."
- *Old (ADR-076 Consequences, Bad):* "A widely syndicated story can fill up to 6 of 10 `compat` slots. That is the reference-like cost of parity, bounded by the cap of 5."
- *New:* "A widely syndicated story can fill a `compat` page with its copies. `extended` is the collapsed view, and hydration stays bounded by `numResults`."
- *Old (ADR-076 Alternatives):* "Interleave expanded copies by their own scores, with no cap. Not adopted. … The breadth of the reference's behaviour is undocumented, and probe (i) settles it."
- *New:* "Uncapped emission is adopted (Q-46(a)). Interleaving copies by their own scores stays not adopted, because a copy has no rerank score of its own."
- *Old (the ADR-035 revisit trigger, as rewritten by ADR-076 item 1):* "Revisit when a REQ-X8-1 probe (item 11) shows the reference capping or collapsing copies."
- *New:* the same sentence, with the cap read as lifted by Q-46(a). (The row X15 check it names is omitted from the public edition, Q-51.)
- *Carrier:* REQ-H3-08 gains the acceptance "a syndicated fixture with 8 cross-host copies and `numResults: 10` returns all 8 after their representative in `compat`, and one result plus `alternates[]` (≤ 5) in `extended`". The spec anchors are `76_X14` §5.1 A1–A13.

**2. Q-46(b): compat parity is a general rule (amends ADR-076 item 7, and so ADR-042 item 1 as amended there).**
- *Old (ADR-076 item 7):* "It enters **`compat`** when a dated probe log (REQ-X8-1) records it, it contradicts a recorded divergence, and no ADR states a safety or correctness reason to keep the divergence. Otherwise it enters only as `extended`."
- *New (added after it):* "**General rule (Q-46(b)).** A recorded `compat` divergence from the reference's documented or observed behaviour (a §I.7 row, or a compat delta stated in an ADR) stays only while an ADR states a safety or correctness reason for it. Otherwise `compat` takes the reference's behaviour.
  - A new divergence states its reason in the ADR that creates it.
  - Additive fields, warnings and notices are not divergences (item 3), and ranking is not contract.
  - The sweep is `76_X14`: 62 items, of which 3 flip (items 30–32) and 44 keep (item 33 records the reasons no ADR stated).
  - The delta list is re-audited at each gate."
- "When observation contradicts documentation, documentation wins" is unchanged.
- *Spec:* §I.2's "Whether every existing §I.7 delta is re-audited against this half is a G4 question" becomes "The re-audit was done in round 3 (`76_X14`; ADR-080 items 2 and 30–33)". REQ-B1-01's O6-consistency-separation-8 sub-bullet changes the same way.

**3. Q-46(c): additive codes appear in `compat` (INV-18 text; CF-266; ratifies §I.2's open-set rule).**
- *Old (INV-18):* "In `compat`, every response validates against the pinned Exa schema. Changes within a lifecycle state are additive and land only in `extended`. A closed enum is never widened."
- *New (INV-18):* "In `compat`, every response validates against the pinned reference schema. Within a lifecycle state, new fields land only in `extended`. New values of the reference's open sets (warning and notice codes, error tags; `76_X14` F9, CL-853) may appear in `compat` (Q-46(c)), unless an ADR keeps a code `extended`-only. A closed enum is never widened."
- §I.2's rule ("New codes in Search's open `warnings`/`notices` sets are schema-valid and appear in `compat`, unless an ADR keeps a code `extended`-only") is ratified. Its label "(the default reading, for G4)" drops.
- On Search, these appear in `compat`:
  - `STALE_CONTENT{scope: entities}` (ADR-079 item 2; OQ-474 closes);
  - `PARTIAL_RESULTS{reasons ∋ ke_lag}`;
  - the corpus warnings and notices of §XI.3 (for example `CORPUS_BEHIND` and `CORPUS_PARTIAL`);
  - item 16's `CORPORA_SKIPPED`.
- `PACKAGE_UNKNOWN` stays `extended`-only (ADR-078 item 8), as §I.2 already says.
- On `/contents`, warnings stay `extended`-only, because the reference response has no slot for them (REQ-B1-33), which is a schema reason.

**4. Q-46(d): the parity checks were granted and run (row X15).**
- The run stayed inside the grant and the Q-12 cap. Its call record is omitted from the public edition (Q-51; ADR-081 item 2).
- Items 26–29 record the resulting decisions. No ADR text changes here.

**5. Q-46(e): a tenant's own delete outranks every hold (reverses the W6 working default; amends ADR-077 item 7, ADR-053 item 1 and INV-186's scope).**
> *Amended by ADR-081 item 1 (Q-50):* a copy under a legal preservation obligation (a court order, subpoena or other legal process; 18 U.S.C. §2258A(h) or a §2703(f) request; a litigation hold the operator is legally obliged to keep) survives the delete in the sealed legal-records store, re-encrypted under that store's key at seal time. Only holds with no legal obligation behind them lose to the delete.
- **The rule.** A tenant's own delete of tenant-uploaded content hides it at once, and purges the bytes and destroys the corpus key within 24 h, whatever CT-364 legal hold or §512(g) put-back hold exists:
  - a document delete goes on the corpus tombstone log (LT2);
  - a corpus or team delete goes through CT-071 `tenant_corpus` with `tenant_delete` (RM1).
- **No hold defers it.** LT3 and `corpus_purge_lag_h` never start at hold expiry.
- **Reach.** The purge covers every copy of the deleted bytes that the copy-class registry lists: class 35, class 21's quotes (item 13), and a class-27 legal-hold export of those bytes.
  - A hold is met only by such an export (ADR-053 item 9), so keeping the export would let the hold win.
- **What holds still reach.**
  - A purge driven by another basis: a `legal_takedown` of a corpus document that the tenant has not deleted still waits out the §512(g) put-back window.
  - Public content.
  - A deleted team's other tenant-scoped stores (REQ-J2-19), which hold no tenant-uploaded content; INV-186 applies to them unchanged.
  - The legal-records store (ADR-053 item 3).
- A team delete counts as the tenant's own delete for every corpus the team holds.
- *Old (ADR-053 item 1, tenant-hosted bullet):* "**Tenant-hosted material (C3 private corpora):** suppressed at once. Purge is held 14 business days + 2 days for the §512(g) put-back window, and a repeat-infringer strike goes on CT-294. RM2 for this sub-basis starts at hold expiry, which is a stated exception (REQ-K3-05)."
- *New (appended):* "A tenant's own delete of the document, or of its corpus or team, ends the hold for those bytes. They are purged, and the corpus key is destroyed, ≤ 24 h after the delete is accepted (Q-46(e); ADR-080 item 5). The strike stays on CT-294."
- *Old (INV-186):* "**Legal hold is the only override.** A legal hold is the only override of purge or ZDR; it is scoped, dated, custodian-bound and audited".
- *New (INV-186):* the same, plus "; it never overrides a tenant's own delete of tenant-uploaded content (C3 corpora), which purges ≤ 24 h whatever holds exist (Q-46(e))".
  - Part III's row 186 parenthesis "(it also defers C3 corpus byte purge and DEK destruction, LT3; ADR-053 item 1)" becomes "(it never defers a tenant's own corpus or document delete; Q-46(e), ADR-080 item 5)".
- *Old (ADR-077 item 7):* "Purge ≤ 24 h; backups ≤ 30 days, filtered on restore." and "The corpus is unloaded and its DEK destroyed ≤ 24 h after acceptance (LT3)." The hold deferral entered later, through the O6 patch's sub-bullets on REQ-X9-13 and REQ-X9-14 (O6-consistency-separation-1).
- *New (appended to item 7):* "No hold defers either delete (Q-46(e)). A CT-364 legal hold or a §512(g) put-back hold covering the document, the corpus or the team never delays the byte purge, the DEK destruction or LT3." The backup clause is unchanged.
- *Superseded spec text:*
  - the O6-consistency-separation-1 sub-bullets of REQ-X9-13 and REQ-X9-14, and their §XI.3.12 acceptance cells ("a held document → purge deferred", "a held corpus → DEK kept until hold expiry");
  - "held documents excluded" in REQ-X9-13's O6-e2e-crawl-2 sub-bullet;
  - the REQ-K3-21 scope note;
  - the tenant-delete reading in REQ-K3-09's scope note;
  - the §III.5 LT3 row;
  - §XI.3.7's "Legal holds" bullet and its corpus purge bullet;
  - §XII.3.7.4's hold row and its "Holds reach corpus stores" bullet;
  - the digest's Part XII row.
- **Recorded, not argued.** The legal exposure is risk RK-X16-1 and counsel-review item OQ-497 (`77_X16` §Register deltas). Its sharpest case: a sealed §2258A preservation capture of a tenant upload (REQ-K3-20, under a one-year `LegalHold`) would be purged by that tenant's own delete. A court-ordered preservation of corpus content would be too.

**6. Q-46(f): ZDR teams may hold corpora as an explicit retention contract.** By reference: ADR-077 item 8; REQ-X9-19; ADR-077's amendment of ADR-045.
- The "working default of `69_X9` Open question 1" labels drop (§XI.3.7, §XI.3.8). OQ-477 closes. No ADR text changes.

**7. Q-46(g): only `policy`, `legal_takedown` and `court_order` reach tenant uploads.** By reference: ADR-077 item 7 ("Public bases"); REQ-X9-15; §XII.3.7.4.
- §XII.3.7.4's "product policy, working default pending K3 and counsel review" becomes "product policy, ruled by Q-46(g); counsel confirmation open (OQ-478)".
- Counsel confirmation stays open: OQ-478's K3 and counsel half, and RK-304.

**8. Q-46(h): per-key default corpora apply in `compat`.** By reference: ADR-077 item 5 (CT-052 `defaultCorpora`, both profiles); REQ-X9-02.
- OQ-479 closes. Q-47(8)'s `lite` rule (item 16) is the one exception.

### B. Q-47: the coordinator's rulings (confirmed by the operator)

**9. Q-47(1): a usage-reserved page never becomes a Websets item (amends ADR-050 item 3; O4-coverage-3; the §X.3.6 GAP).**
- *Old (ADR-050 item 3, the `ai-use=n` row, Effect):* "The page is never an input to a generative stage or to KE claim extraction. It stays in Search results with links, extractive highlights and snippets".
- *New (appended):* "It never becomes a Websets item. An item must be model-verified, and a reserved page cannot be a model input, so the candidate is dropped as unverifiable. K2 counts the drop by basis and surface, with no per-item disclosure (Q-44(b); Q-47(1))."
- *Carrier:* REQ-X2-63 gains the acceptance "a reserved-page fixture in a Websets search yields no item, and one K2 exclusion count". §X.3.6's GAP sentence becomes the rule.

**10. Q-47(2): tenant KE scope takes timestamp pins only, with no retained tenant bases (amends ADR-077 item 6; O6-ke-hybrid-1).**
- *Old (ADR-077 item 6):* "`scope.tenant` reads public ∪ own, with `t_safe` over both."
- *New (appended):*
  - "A `scope.tenant` read binds a timestamp pin only.
  - Tenant partitions keep no retained bases. Base pins therefore never cover tenant data, and LT3 shreds no tenant base.
  - A traversal longer than the timestamp-pin cap checkpoints and re-pins (REQ-I3-06), and REQ-O6-202's per-page tombstone check runs at every pin."
- *Carriers:* REQ-X11-06 (a `scope.tenant` cursor takes a timestamp pin whatever `traversal_wall_s` it declares) and REQ-X9-17. The "G4 question" sentences in §VII.5.5 and §III.9.2 become this rule.

**11. Q-47(3): long KE jobs take a timestamp pin with checkpoint and re-pin until a base reader is designed (amends ADR-079 item 6; O6-ke-hybrid-2; OQ-496).**
- *Old (ADR-079 item 6):* "A traversal of ≤ 1,800 s gets a timestamp pin; a longer one gets a base pin. … Websets search and enrichment, Agent Monitors backfill and exports take a base pin."
- *New:*
  - "Until a base reader exists (OQ-496), every traversal gets a timestamp pin.
  - Each of these is served by a timestamp pin with checkpoint, re-pin and dedup on `entity_id` (REQ-I3-06): a declared `traversal_wall_s` above 1,800 s, `pin: base`, or a base-pin class default (Websets search and enrichment, Agent Monitors backfill, exports). On `CURSOR_VERSION_EXPIRED` the job resumes after its checkpointed keyset position at a fresh pin.
  - Page 1 returns `pin_kind = timestamp`, so the substitution is disclosed (INV-8).
  - Base pins return once F5 specifies the base reader with its page target, cost line and admission rule."
- Retained bases stay for the KE's own repair (ADR-079 item 4) and for `K_floor`.
- *Spec:* REQ-X11-06; the §III.9.1 CT-072 row; §VII.5.7 DD-4's "That is a G4 question (O6-ke-hybrid-2)".

**12. Q-47(4): tenant deletes during a home-region loss are accepted in us-east4 and merged at heal (amends ADR-077 item 9; O6-e2e-crawl-5).**
- *Old (ADR-077 item 9):* "Corpus writes are home-only operations (REQ-X7-02; refused elsewhere with `FEATURE_NOT_IN_REGION`)."
- *New (appended):*
  - "Deletes are the exception. While home is unreachable, a per-document delete is accepted in us-east4 as a region-originated tombstone and enforced there at once (LT2).
  - At heal it is merged into home's tombstone log, and home applies it before it serves the corpus again (INV-4).
  - Corpus and team deletes go through the quorum from either region (CT-071).
  - Intake writes stay home-only (`503` with `Retry-After` during a home outage)."
- *Carriers:* REQ-X9-20, whose "G4 question" sentence is replaced. Drill X9-FD-6 gains "a document delete during the home loss is invisible in us-east4 within LT2, and present in home's log after heal".

**13. Q-47(5): corpus stores join the copy-class registry as class 35 with purge receipts, and stored job-output quotes of a deleted tenant document are purged within the same 24 h (amends ADR-049 item 3 and ADR-077 item 7; O6-e2e-crawl-2).**
- *New row (ADR-049 item 3 table):*

  | # | Class (owner) | What happens |
  |---|---|---|
  | 35 | Tenant corpus stores (§XI.3 owner): segments, payload and content records, tenant KE partitions | A document delete runs on the corpus tombstone log, then the corpus compaction purges the bytes ≤ 24 h after `t_tenant_del`. Each store writes a byte-absence audit record, and backups (≤ 30 d) are restored only after the log. A corpus or team delete crypto-shreds the DEK ≤ 24 h. Per-store receipts (REQ-E5-24) are built from the audit records, `corpus_purge_lag_h` and the shred-lag metric. No hold defers either path (item 5) |

- *Class 21 (job outputs):* the quoted bytes of a deleted tenant document are removed by the class-21 rewrite ≤ 24 h after `t_tenant_del`, not on the cycle + 3 d bound. Citations are already redacted at read (REQ-X9-13).
- *Old (Part VI §VI.5.5):* "**Tenant corpus stores (C3) are not CT-161 classes** (O6-e2e-crawl-2). … REQ-E5-24's receipts therefore do not cover them; … whether the corpus stores instead join the registry as a class 35, by an ADR-049-style amendment, is a G4 question."
- *New:* "Tenant corpus stores are CT-161 class 35 (Q-47(5); ADR-080 item 13), and REQ-E5-24's receipts cover them."
- *ADR-077 item 7 (appended):* "A document purge also removes the document's quotes from stored job outputs ≤ 24 h (class 21), and both delete paths produce REQ-E5-24 receipts (class 35)."
- REQ-X9-13's "whether the quoted bytes are also purged ≤ 24 h is a G4 question" becomes this rule.

**14. Q-47(6): a tenant `documents:fetch` flight writes no public observation or admission record, and may read a fresh public copy (amends ADR-077 item 1; O6-e2e-crawl-1).**
- *Old (ADR-077 item 1):* "… plus a one-shot public-URL fetch through C6 under the tenant fetch profile. Tenant documents are not observations, and never pass the frontier or the observation layer."
- *New (appended):*
  - "A tenant-profile flight commits no observation and no admission record to the observation layer, and its bytes go only to the corpus prefix.
  - Instead of fetching, it may read a fresh public copy: a public head, or a recent live fetch within C6's reuse rule (ADR-005).
  - That read never writes a shared head, CT-107 or any public record (REQ-X9-26; REQ-C6-03's tenant clause)."
- REQ-X9-26's "Whether the fetch may serve a public head or recent-live copy is REQ-C6-03's tenant clause" becomes this rule, and REQ-C6-03's tenant clause gains it.

**15. Q-47(7): corpus serving first ships as one pool node per region (amends ADR-077 items 2 and 13; O6-decomposability-1).**
- *Old (item 2):* "It has 2 replicas per region and a 1 GiB-per-replica floor."
- *New (appended):* "S7 ships one pool node per region. Two replicas per region, multi-shard corpora and dedicated nodes are the S8 clause, simulated at S7 (REQ-X9-03 as amended)."
- *Old (item 13):* "SC-031 and SC-034 are S7 (C3, tier rule 3)."
- *New (appended):* "… with REQ-X9-03's replica, shard and dedicated-node clauses at S8."

**16. Q-47(8): `lite` reads no corpora (amends ADR-077 item 5; reverses the O6-consistency-separation-3 amendment of §I.6.1, REQ-A3-04 and REQ-B1-34).**
- *Old (§I.6.1, O6 amendment):* "`lite`'s allow-list includes `corpora` and `includePublic` in `extended` (C3); … an explicit `corpora` on `lite` in `extended` is accepted".
- *New:*
  - "`lite`'s closed allow-list does not carry `corpora` or `includePublic`. Either one on `lite` is `400 INVALID_REQUEST_BODY` naming the field, in both profiles.
  - The key's `defaultCorpora` are skipped on `lite`. The response then carries the warning `CORPORA_SKIPPED` (`details{tier: "lite", corpora: n}`; a new CT-048 code, emitted in both profiles under item 3).
  - `lite` reserves no corpus rerank slots."
- *ADR-077 item 5 (appended):* "On `lite`, `defaultCorpora` are skipped, with `CORPORA_SKIPPED`, and an explicit `corpora` is a 400 (Q-47(8))."
- *Spec:* the §I.6.1 `lite` row and its amendment; §I.6.16 and §XI.3.1 ("every tier", "on `lite` too"); REQ-X9-02; §IX.2.6; §XI.3.7 DD2 ("5 of `lite`'s 22").

**17. Q-47(9): X10's working defaults are accepted (amends ADR-078 items 1, 4, 5, 9 and 10, as labels).**
- *New (appended to ADR-078):* "Q-47(9) ratifies these as defaults:
  - the 42 single-node crawl cells (item 1);
  - a CDN 429 detector that may only freeze raises (item 4);
  - the broad capability-URL patterns `share-patterns@1` (item 5);
  - plan-scaled KE cursor caps (item 9);
  - 3 ms of `lite` slack (item 10).

  Every threshold in them stays PROPOSED until K2 or K4 measures it."
- OQ-485 is ruled (the caps are plan-scaled; their values stay PROPOSED). OQ-482 and OQ-483 stay open as measurements.

**18. Q-47(10): KE catch-up drains may borrow the long-tail extraction share.** ADR-079 item 9, and its amendment of ADR-025 item 1, are ratified as written. OQ-475 closes.

**19. Q-47(11): tenant corpora stay a cost scenario column outside the base.** By reference: `73_X13`'s group 15 ("scenario column outside the base"). ADR-077 item 11's COGS rows are unchanged. OQ-489 closes.

**20. Q-47(12): undocumented façade behaviours stay declared defaults.** By reference: ADR-077 item 12 and `69_X9` §2, with ADR-076 item 7 (as amended by item 2) governing later probes. OQ-480 closes.

**21. Q-47(13): open-question ids are minted.**
- **OQ-493.** The path-prefix probe depth (GAP-III-4; O5-end-to-end-1). The working cap is 8 path-prefix keys per candidate, PROPOSED and measured at build. Owner K3/E5. The deny-set probe rate in §XII.3.3 scales with it.
- **OQ-494.** The contracts-register transport column (GAP-III-3). REQ-X1-03's lint waits on it. Owner: the coordinator, as register owner.
- **OQ-495.** Worksheet v5 lines for the non-`standard` Answer alias targets and the non-L1i lane targets (O2-II-1). Owner: the B2 worksheet.
- **OQ-496.** The KE base reader (Q-47(3); O6-ke-hybrid-2): its page target, cost line and admission. Owner F5.
- Item 5 adds OQ-497, the counsel review of Q-46(e).

**22. Q-47(14): closures.**
- *(omitted from the public edition)*
- *(omitted from the public edition)*
- *(omitted from the public edition)*
- *(omitted from the public edition)*

**23. Q-47(15): size bands and tooling (amends ADR-076 item 10 and its Consequences).**
- Part size bands are re-baselined to measured sizes (row O9; `PLAN.md` §3 and `check_spec.py`), and the digest's ≈ 225 KB is accepted.
- *Old (ADR-076 item 10):* "It warns until the baseline (≈ 370 occurrences on a prototype, `72_X12` F6) reaches zero, then fails."
- *New (appended):* "Working the baseline down is build tooling, not a spec-phase obligation (Q-47(15))."
- *Old (ADR-076 Consequences, Bad):* "… a ≈ 370-occurrence baseline that the patch phase must work down."
- *New:* "… that build tooling works down."

**24. Q-47(16): applied by later rows.**
- A tenant-corpus walk is added to Part XIII (row O9; OQ-481 closes).
- The us-east4 spillover is recomputed on worksheet v4 (row O9). OQ-374 closes with that recompute, and §XII.2.3's "rests on the v1 read pool; OQ-374 recomputes it" is replaced.
- *(omitted from the public edition)*
- No ADR text changes.

**25. Q-47(17): statuses.** ADR-076, ADR-077, ADR-078 and ADR-079 move from Proposed to Accepted (status lines only). This ADR records Q-46 and Q-47, and the ADR index is regenerated.

### C. X15's items

**26. `/context` stays served in the archived shape (amends ADR-076 items 8 and 11 (iv)).**
- *Added to item 8's evidence:* "The deprecations page still lists `POST /context` as deprecated, not removed (`72_X12` F1), and the pricing page has no `/context` row, so it is priced as one `lite` request (ADR-076 item 8; `76_X14` F4)."
- Item 11 (iv) is closed. OQ-471 closes. REQ-I5-01's ruled text stands.

**27. The copy cap (answers ADR-076 item 11 (i)).**
- Item 1 lifts the cap under Q-46(a), an operator ruling, and records uncapped emission as a design choice.
- OQ-472 closes, and OQ-121's revisit trigger has been checked.

**28. A zero-grounding Answer bills (amends ADR-047 item 1, ADR-076 item 2 and ADR-076's Alternatives; answers ADR-076 item 11 (ii)).**
- **The documented price.** The pricing page lists `/answer` at a flat price per request, with no exemption stated (S-052; `72_X12` F4).
- **In the clone,** an Answer about a fictional entity is the empty-gate fixture (REQ-I1-14), which ADR-047 item 1 zero-prices.
  - The stated reason is "it made no LLM call", which is a cost argument. No ADR states a safety or correctness reason.
  - So under Q-46(b) the price flips.
  - The gate itself stays: no LLM call, and the deterministic template.
- *Old (ADR-047 item 1, bullet 2):* "**An empty-gate answer is zero-priced.** That is a deterministic insufficiency template that made no LLM call (REQ-I1-14). It meters a zero-priced line, so usage still shows the request."
- *New:*
  - "**An empty-gate answer bills `answer.request{model}`**, at the documented per-request price, which states no exemption (S-052). It is still a deterministic insufficiency template that made no LLM call (REQ-I1-14); the saving is COGS, not price.
  - In `compat`, its `citations[]` lists the results its Search returned, none cited, and `answer` carries no markers (a design choice under Q-46(b))."
- *Old (ADR-076 item 2):* "The empty-gate line (a deterministic template and no LLM call, REQ-I1-14) stays zero-priced. It is now the Answer-side analogue of rule (vii), because the retrieval found nothing usable and no model ran."
- *New:* "The empty-gate line bills `answer.request{model}` (ADR-080 item 28). Rule (vii) stays Search-only: an empty Search is zero-priced (Q-44(e)), and a zero-grounding Answer bills at the documented per-request price."
- *Old (ADR-076 Alternatives):* "Re-bill the empty-gate Answer to match the per-request price row. Rejected. … No observation shows it billing an Answer that ran no model."
- *New:* "Adopted by ADR-080 item 28. The documented price row states no exemption, and the zero price had no safety or correctness reason (Q-46(b))."
- *Carriers:*
  - REQ-B1-09: the billing matrix covers the empty-gate Answer, billed.
  - REQ-X8-2: the `compat` empty-gate `citations[]`.
  - The spec sentences in §I.3.3, §I.6.4 and the §X.1.8 trade-off row.
- OQ-473 closes, and OQ-262's "the reference's behaviour stays a probe" is closed by the documented price.

**29. `[n]` names `citations[n-1]` (amends ADR-076 item 5; OQ-X8-3, registered as OQ-457, is resolved).**
- *Old (ADR-076 item 5):* "The `[n]` = `citations[n-1]` mapping is still inferred from order (OQ-X8-3), and the item 11 probe confirms it."
- *New:* "In `compat`, marker `[n]` names `citations[n-1]`, and the citations past the highest marker are uncited. The Answer reference documents no marker format (S-049), so this is the clone's rendering rule, a design choice under Q-46(b). OQ-X8-3 is resolved."
- REQ-X8-2's ruling sub-bullet drops "is still inferred from order and is checked by probe (iii)".

### D. X14's flips and recorded reasons (`76_X14`)

**30. D1: the copy cap.** This is item 1. Its anchors are `76_X14` §5.1 A1–A13.

**31. D2: Find Similar in `compat` excludes only the source document (amends ADR-035 item 7 and its Alternatives; OQ-248).**
- *Old (ADR-035 item 7):* "**Find Similar excludes the source cluster (OQ-248).** It excludes the source `doc_key` and the members of its near-duplicate cluster. … This is a compatible divergence, because ranking is not contract."
- *New:* "**Find Similar excludes the source document (OQ-248; amended by ADR-080 under Q-46(b)).**
  - In `compat` it excludes the source `doc_key` only. The members of the source's near-duplicate cluster on other hosts are ordinary candidates (a design choice under Q-46(b)).
  - The source `doc_key` is removed before the shard's exact-tie collapse, so the cluster is represented by its best remaining eligible member.
  - In `extended`, the members of the source's cluster are also excluded.
  - `excludeSourceDomain` excludes results whose `host_id` equals the source's (hostname-exact).
  - `score` stays the calibrated cosine (`42_H3` D10). Ranking is not contract."
- *Old (ADR-035 Alternatives):* "Find Similar keeps the source's copies. Rejected: it returns the page the caller already has."
- *New:* "Adopted for `compat` (ADR-080 item 31). The rejection's reason was product quality, which Q-46(b) does not accept for a compat divergence."
- *Carriers:* REQ-H3-20, with the mobile-copy fixture; §I.6.3; the §I.7 Find Similar row.

**32. D3: the Batch list honours any `limit` (no ADR states the cap; `11_B1` D11; CT-046).**
- §I.3.8's "(at most 1,000 per page)" is withdrawn: a page holds min(`limit`, remaining) items, as the reference documents ("there is no upper bound").
- *Carrier:* REQ-B1-20, with the 1,500-item page (`76_X14` §5.3).

**33. Recorded keep-reasons and parity gaps.**
- **§I.7 rows 31 and 47 (brand-neutral names).**
  - The safety or correctness reason that keeps them is `11_B1` D2, ratified by Q-38: emitting the reference's brand-named hosts, headers or entity pages "would point clients at Exa's real pages", and such names "misattribute provenance in a system that is ours". The invariant is "No emitted identifier contains the brand, and every brand-bearing input has a documented alias".
  - This ADR is the ADR item that `76_X14` §5.4 asked for.
- **G1 (CF-265).** §I.6.9 gains `403 SNAPSHOT_NOT_IN_CONTRACT` for a contract plan whose contract does not cover Snapshot, as the reference documents (CL-849). REQ-B1-50 gains one gate test. Parity under Q-46(b).
- **G2 (OQ-492).**
  - A reference beta token value is accepted as an alias of the clone's token for the same feature, with `ALIASED_VALUE`. §I.2 holds one row per beta feature (an amendment to REQ-B1-32).
  - This extends `11_B1` D2's input-alias rule from header names to token values. Parity under Q-46(b).
- **G3 and the source URL** stay open as probes (OQ-490, OQ-491).
- **E4.** §I.7 gains the `grounding[].confidence` row that ADR-046 item 3 says the matrix records.

### E. The worksheet version

**34. Worksheet v4 is current (amends ADR-054 item 8 and ADR-075 item 7; CF-264; OQ-486).**
- *Old (ADR-054 item 8):* "… the next regeneration (the measured mix, item 3) is v4."
- *New:* "Worksheet v4 (row X13, `73_X13`) is the current output, and the measured-mix regeneration is v5."
- *Old (ADR-075 item 7):* "`capacity_output.md` is **worksheet v3 · price book v2**."
- *New:* "`capacity_output.md` is **worksheet v4 · price book v2** (`73_X13`). v3's output is frozen as `capacity_output_v3.md`."

### F. Q-48: the reach of Q-46(e) to a §2258A preservation capture (row O7)

**35. Q-48: a tenant's own delete also purges the §2258A preservation capture of its upload (amends item 5's "Recorded, not argued" bullet; REQ-K3-20; INV-186's scope; `77_X16` q-candidate 1).**
> *Superseded by ADR-081 item 1 (Q-50):* the §2258A preservation capture of a tenant upload survives the tenant's own delete for its statutory period, in the sealed legal-records store, re-encrypted under that store's key at seal time; the corpus key is still destroyed ≤ 24 h.
- *Old (item 5, "Recorded, not argued"):* "Its sharpest case: a sealed §2258A preservation capture of a tenant upload (REQ-K3-20, under a one-year `LegalHold`) would be purged by that tenant's own delete." The reach of Q-46(e) to that capture was read from the ruling's "whatever holds exist" and left as a q-candidate (`77_X16` Open question 1, q-candidate 1), and the spec marked it UNVERIFIED pending counsel (OQ-497).
- *New:* "A tenant's own delete of its uploaded document, or of its corpus or team, also purges the sealed §2258A preservation capture of that upload ≤ 24 h after the delete is accepted, as it purges every other registered copy of the uploaded bytes. For a tenant upload, REQ-K3-20's one-year `LegalHold` does not survive the tenant's own delete. Public content keeps the one-year hold." (Q-48.)
- **Superseded.** Q-50 (ADR-081 item 1) narrows this item: a copy under a legal preservation obligation, including the §2258A capture, survives the delete. Counsel review stays open as OQ-497 (risk RK-312, mitigated by Q-50).
- *Spec:* REQ-K3-20's sub-bullet and REQ-K3-21's scope note (§XII.3.2); §XII.3.7.4 (the `csam` preservation row, the holds row and the two tenant bullets); K3-FD-8 (§XII.3.9); INV-186's row (§III.14.3 row 186); §XI.3 (the REQ-X9-13 and REQ-X9-14 sub-bullets; §XI.3.7 *Legal holds*). Their "UNVERIFIED … counsel review" wording becomes this ruling and the logged risk.

### G. Q-49: close-out clarifications (row O7)

**36. Q-49: mechanical applications of Q-46 and Q-47, recorded by the coordinator at the close-out.** No new policy. (c) clarifies item 3: new and existing open-set warning, notice and error codes **appear** in `compat` unless an ADR keeps one extended-only (INV-18 reads "appear", not "may appear"; REQ-B1-04, REQ-G4-18 and the §I.3.9 registry carry it, with `SAFETY_UNKNOWN_EXCLUDED` in both profiles). (b) clarifies item 14: a tenant-profile flight may read a standard-profile recent-live copy or a public head, a copy read, never a flight join (REQ-C6-04). (d) closes OQ-374's coincident double failure under ADR-056's posture (§XII.2.3). (h) records a re-fetch of the public posting facts (2026-12-01T03:33:09Z; no delta). The full list is ledger row Q-49 and `docs/spec_src/_review/o9-close.md`.

## Consequences

- **Good.**
  - `compat` now follows the parity rule on syndicated copies (uncapped), Find Similar's source exclusion, Batch page size, Snapshot's contract tag, beta token aliases and the price of a zero-grounding Answer.
  - The parity rule is general, so every remaining delta carries a stated reason.
  - Every G4 label in the spec has a ruling id to replace it.
  - Q-47(13) mints the four open-question ids that the round-2 review could not.
  - ADR-076…079 are Accepted, so the ADR set has no Proposed record left.
- **Bad.**
  - **The holds reversal (item 5)** lets a tenant end a legal, court-ordered or statutory preservation of its own uploads within 24 h. This is a legal exposure the operator accepted. It is recorded as RK-X16-1, with OQ-497 for counsel, and not argued here. *(Narrowed by ADR-081 item 1, Q-50: legal preservation obligations now survive the delete; only holds with no legal obligation behind them end.)*
  - **The empty-gate Answer now bills** a request that ran no model. This is parity, and customers may still see it as charging for "nothing found".
  - **Long KE jobs re-pin instead of base-pinning** (item 11). A Websets enumeration that outlives a pin can see entities that changed between pins, and only dedup on `entity_id` protects it. This holds until OQ-496 lands.
  - **`lite` loses tenant corpora** (item 16). A tenant that needs private results at 200 ms has no tier for them.
- **Neutral.**
  - Every threshold that Q-47(9) ratified stays PROPOSED until it is measured.
  - Appendices B and E regenerate with this ADR's rows.

## Alternatives considered

- **Keep the empty-gate Answer zero-priced as a declared divergence.** Rejected. Its reason is cost, not safety or correctness, and Q-46(b) flips such divergences.
- **Exempt statutory preservation captures or court-ordered holds from Q-46(e).** Not available to this ADR. The ruling says "whatever holds exist". The exposure goes to counsel (OQ-497) and back to the operator if counsel finds a duty.
- **Keep O6's `lite` corpora amendment.** Overruled by Q-47(8).
- **Specify an interim KE base reader now.** Not possible: no note, ADR or register states its page target, cost or admission (Appendix E, O6-ke-hybrid-2). Q-47(3) defers it to OQ-496.
- **One open-question id per worksheet line in OQ-495.** Not adopted. The two lines share one source gap (O2-II-1), one owner and one resolving row (worksheet v5).

## Revisit trigger

- Counsel (OQ-497) finds that a statutory preservation duty or a court order must survive a tenant's own delete. That needs an operator ruling and a new ADR.
- Counsel answers OQ-478 (the public bases' reach) differently from Q-46(g).
- The reference's documentation, or a REQ-X8-1 check made with the provider's written permission (ADR-081 item 2), shows the reference capping or collapsing syndicated copies, zero-pricing a zero-grounding Answer, or returning a different `/context` shape.
- The reference's deprecations page moves `POST /context` to "Removed".
- OQ-496's base reader is specified: item 11's base pins return.
- OQ-493's measured probe depth needs more than 8 path-prefix keys to match a takedown's scope.
- K1 shows tenants needing private results on `lite` (item 16).

- **Amended by:** ADR-081 (item 1; Q-50): items 5, 13 (the class-35 row's "No hold defers either path") and 35, the Consequences' holds bullet, the Alternatives' exemption entry and the first revisit trigger. A tenant's own delete still hides the content at once and purges every copy and destroys the corpus key ≤ 24 h, except a copy under a legal preservation obligation, which moves to the sealed legal-records store, re-encrypted under that store's key at seal time, and is destroyed when the obligation ends; the §2258A capture of a tenant upload is such a copy. (Item 2; Q-51): the title, the Context, items 1, 4, 26–29 and 31, the Consequences and the third revisit trigger no longer cite live-API observations; their decisions stand on the reference's documentation or as design choices under Q-46(b).
