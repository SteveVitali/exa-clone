# ADR-081: Public-edition rulings: legal preservation survives a tenant's own delete (Q-50), and no live-API observations are published (Q-51)

- **Status:** Accepted (records Q-50 and Q-51, answered by the operator, 2026-12-01)
- **Date:** 2026-12-01
- **Ticket:** Q-50, Q-51 (public-edition review)
- **Requirement ids:** affected (Q-50): REQ-K3-20, REQ-K3-21, REQ-K3-05, REQ-K3-09, REQ-X9-13, REQ-X9-14, INV-186 (scope). Affected (Q-51): REQ-X8-1, REQ-A8-17, REQ-G4-03, MG-S0 item 10, and every other requirement that calls the reference API. No new requirement, and no id is renumbered.
- **Spec:** Part I (§I.6.16); Part III (§III.5 LT3 row; §III.14.3 row 186); Part XI (§XI.3: REQ-X9-13 and REQ-X9-14, §XI.3.7 *Legal holds*); Part XII (§XII.3.2 REQ-K3-20 and REQ-K3-21; §XII.3.7.4; §XII.3.9 K3-FD-8; REQ-X8-1; REQ-A8-17); Part XV (MG-S0); Appendices B, E and F (regenerated); the digest.
- **Amends:** (item 1) ADR-080 items 5, 13 and 35, its Consequences, Alternatives and revisit trigger; ADR-077 item 7; ADR-053 item 1; ADR-049 item 3; INV-186's scope. (Item 2) ADR-076 (Context; items 1–6, 8 and 11; Consequences; Alternatives; revisit trigger); ADR-080 (title; Context; items 1, 4, 26–29 and 31; Consequences; revisit trigger); ADR-062 item 2; ADR-047 (item 3; the ADR-080 amendment line); ADR-033; ADR-035; ADR-042; and the probe plans of ADR-013, ADR-037, ADR-038, ADR-041, ADR-043, ADR-044, ADR-072 and ADR-077. Each carries an appended `Amended by: ADR-081 (item n)` line.

## Context

- **The review.** Before the public release, a review of the ratified record (2026-12-01) found two problems that the program's own gates had not caught.
  - **Legal preservation.** ADR-080 item 5 (Q-46(e)) let a tenant's own delete purge, within 24 h, every copy of its uploads whatever hold existed, and item 35 (Q-48) extended that to the sealed §2258A preservation capture of a tenant upload (REQ-K3-20). 18 U.S.C. §2258A(h) requires a provider that reports apparent CSAM to preserve the reported material. Court orders, governmental preservation requests and litigation holds carry similar duties. A published MUST requirement to destroy that material on the uploader's request reads as a design for non-compliance. RK-312 and OQ-497 had logged the exposure for counsel.
  - **The reference provider's terms.** The program made read-only calls to the reference API (rows A3, X8 and X15) and published their results: call logs, request ids, response excerpts, reported prices and observed behaviours. `54_K3` had recorded the terms of service as INACCESSIBLE (ADR-062 Context). The review read them on 2026-12-01 (https://exa.ai/terms, a PDF with no revision date). Among other things, they restrict publishing information obtained through the service (§4.2(a)), reverse engineering (§4.2(b)), using the service to develop a competing product (§4.2(f)) and automated queries that extract information (§4.2(j)).
- **The rulings** (operator, 2026-12-01; ledger §Q):
  - **Q-50:** follow the law's preservation requirements, and nothing beyond them. It narrows Q-46(e) and Q-48.
  - **Q-51:** "We should definitely remove the probes."
- **Form.** Like ADR-076 and ADR-080, this ADR gives each change with its old and new text, and each amended ADR gains an appended `Amended by: ADR-081` line. One difference: under Q-51, the public edition may not carry the observations at all, so the amended ADRs' own text is also edited in place to remove them. Where an old text below contained an observation, it is shown as *[observation omitted]*.
- **Legal framing.** Item 1 is an engineering design that follows an operator ruling. It is not a legal conclusion, and counsel review stays open (OQ-497).

## Decision

### Item 1. Q-50: legal preservation survives a tenant's own delete

**The rule.**
- A tenant's own delete of its uploaded document, corpus or team hides the content from every read path at once, purges every copy and destroys the corpus key within 24 h of acceptance. The one exception is a copy under a **legal preservation obligation**:
  - a court order, subpoena or other legal process that requires preservation;
  - a statutory preservation duty: 18 U.S.C. §2258A(h) for reported apparent CSAM, or a governmental preservation request under 18 U.S.C. §2703(f);
  - a litigation hold that the operator is legally obliged to keep.
- Such a copy is moved to the sealed legal-records store (a `LegalHold`, CT-364; E1 class 27; ADR-053 items 3 and 9) and **re-encrypted under that store's key at seal time**, so the corpus key is still destroyed within 24 h. The seal completes before the key is destroyed.
- The preserved copy is never served. Access to it is restricted and audited (INV-186), and it is destroyed when the obligation ends.
- A hold with no legal obligation behind it (the DMCA §512(g) put-back hold, or any voluntary or policy hold) still loses to the tenant's delete.

**(a) ADR-080 item 5 (Q-46(e)).**
- *Old (the rule):* "A tenant's own delete of tenant-uploaded content hides it at once, and purges the bytes and destroys the corpus key within 24 h, whatever CT-364 legal hold or §512(g) put-back hold exists".
- *New:* "A tenant's own delete of tenant-uploaded content hides it at once, purges every copy and destroys the corpus key within 24 h, whatever §512(g) put-back, voluntary or policy hold exists. The one exception is a copy under a legal preservation obligation, which moves to the sealed legal-records store, re-encrypted under that store's key at seal time (Q-50; ADR-081 item 1)."
- *Old (reach):* "a class-27 legal-hold export of those bytes. A hold is met only by such an export (ADR-053 item 9), so keeping the export would let the hold win."
- *New:* "a class-27 legal-hold export of those bytes, unless a legal preservation obligation stands behind its hold. Such an export stays sealed in the legal-records store until the obligation ends."
- *Old (Recorded, not argued):* "Its sharpest case: a sealed §2258A preservation capture of a tenant upload (REQ-K3-20, under a one-year `LegalHold`) would be purged by that tenant's own delete. A court-ordered preservation of corpus content would be too."
- *New:* "Neither is purged. Both are legal preservation obligations (Q-50)."
- "No hold defers it" is unchanged for every other hold: LT3 and `corpus_purge_lag_h` never wait, because the preserved copy is sealed under the store's key, not kept under the corpus key.

**(b) ADR-080 item 35 (Q-48).**
- *Old:* "A tenant's own delete of its uploaded document, or of its corpus or team, also purges the sealed §2258A preservation capture of that upload ≤ 24 h after the delete is accepted … For a tenant upload, REQ-K3-20's one-year `LegalHold` does not survive the tenant's own delete."
- *New:* "The sealed §2258A preservation capture of a tenant upload survives the tenant's own delete. It is kept under REQ-K3-20's `LegalHold` in the legal-records store, re-encrypted under that store's key at seal time, for the period §2258A(h) requires, and then destroyed. The corpus key is still destroyed ≤ 24 h after the delete is accepted. Public content keeps the same hold."
- *Old (Recorded, not argued):* the bullet recorded the ruling and its logged risk.
- *New:* "Superseded by Q-50: every legal preservation obligation survives the delete."

**(c) ADR-080 item 13 (the class-35 row of ADR-049 item 3).**
- *Old:* "No hold defers either path (item 5)".
- *New:* "No hold defers either path; a copy under a legal preservation obligation moves to the legal-records store (item 5 as amended by ADR-081 item 1)".

**(d) ADR-080 Consequences, Alternatives and revisit trigger.**
- *Old (Consequences, Bad):* "The holds reversal (item 5) lets a tenant end a legal, court-ordered or statutory preservation of its own uploads within 24 h. This is a legal exposure the operator accepted."
- *New:* "A tenant's own delete ends a §512(g) put-back hold and any voluntary or policy hold on its uploads within 24 h. Legal preservation obligations survive in the legal-records store (Q-50)."
- *Old (Alternatives):* "Exempt statutory preservation captures or court-ordered holds from Q-46(e). Not available to this ADR."
- *New:* "Adopted by Q-50 (ADR-081 item 1)."
- *Old (revisit trigger 1):* "Counsel (OQ-497) finds that a statutory preservation duty or a court order must survive a tenant's own delete. That needs an operator ruling and a new ADR."
- *New:* "Counsel (OQ-497) finds a legal preservation obligation outside Q-50's list, or finds that one on the list does not apply."

**(e) ADR-077 item 7 (deletion), as amended by ADR-080 item 5.**
- *Old:* "No hold defers either delete (Q-46(e)). A CT-364 legal hold or a §512(g) put-back hold covering the document, the corpus or the team never delays the byte purge, the DEK destruction or LT3."
- *New:* "No hold defers either delete (Q-46(e) as narrowed by Q-50). A §512(g) put-back hold, or a voluntary or policy hold, covering the document, the corpus or the team never delays the byte purge, the DEK destruction or LT3. A copy under a legal preservation obligation is moved to the sealed legal-records store and re-encrypted under that store's key at seal time, before the DEK is destroyed. It is never served, and it is destroyed when the obligation ends."
- The backup clause and the class-21 job-output purge (ADR-080 item 13) are unchanged.

**(f) ADR-053 item 1, as amended by ADR-080 item 5.**
- *Old:* "A tenant's own delete of the document, or of its corpus or team, ends the hold for those bytes. They are purged, and the corpus key is destroyed, ≤ 24 h after the delete is accepted (Q-46(e); ADR-080 item 5). The strike stays on CT-294."
- *New:* "A tenant's own delete of the document, or of its corpus or team, ends the put-back hold for those bytes. They are purged, and the corpus key is destroyed, ≤ 24 h after the delete is accepted (Q-46(e); ADR-080 item 5). A copy under a legal preservation obligation is kept as item 9's scoped export in the legal-records store, re-encrypted under that store's key at seal time (Q-50; ADR-081 item 1). The strike stays on CT-294."

**(g) ADR-049 item 3 (the ADR-080 amendment line).**
- *Old:* "a tenant's own delete also purges a class-27 legal-hold export of its uploaded bytes."
- *New:* "a tenant's own delete also purges a class-27 legal-hold export of its uploaded bytes, unless a legal preservation obligation stands behind the hold."

**(h) INV-186 (scope).**
- *Old (as amended by ADR-080 items 5 and 35):* "**Legal hold is the only override.** A legal hold is the only override of purge or ZDR; it is scoped, dated, custodian-bound and audited; it never overrides a tenant's own delete of tenant-uploaded content (C3 corpora), which purges ≤ 24 h whatever holds exist (Q-46(e))". The Part III row adds that the purge "also reaches the §2258A preservation capture of the upload" (Q-48).
- *New:* "**Legal hold is the only override.** A legal hold is the only override of purge or ZDR; it is scoped, dated, custodian-bound and audited. Against a tenant's own delete of tenant-uploaded content (C3 corpora), only a hold backed by a legal preservation obligation overrides, and only for the copy it names. That copy is sealed in the legal-records store under that store's key, never served, and destroyed when the obligation ends (Q-50; ADR-081 item 1)."
- The Part III row 186 parenthesis becomes "(against a tenant's own corpus or document delete, only a legal preservation obligation keeps a copy, sealed in the legal-records store; Q-46(e) as narrowed by Q-50, ADR-081 item 1)".

**Applied elsewhere (other files).** The spec texts that ADR-080 item 35 lists (REQ-K3-20's sub-bullet, REQ-K3-21's scope note, §XII.3.7.4, K3-FD-8, the INV-186 row, the §III.5 LT3 row, the REQ-X9-13 and REQ-X9-14 sub-bullets, §XI.3.7 *Legal holds*, §I.6.16) take this rule. Risk RK-312 is re-scored as mitigated by Q-50. Counsel review (OQ-497) stays the check on the list's completeness.

### Item 2. Q-51: no published live-API observations

**The rule.**
- The public edition publishes **no result of a live call to the reference API**: no call logs, request ids, response excerpts, observed prices or observed behaviours. Withdrawn: the probe notes of rows X8 and X15, the live-probe sections of `03_A3` (its documentation findings stay), the CL and S register rows that record probe observations, and every citation of them. Their ids stay reserved as stubs.
- **A decision keeps its decision.** Where a decision cited an observation, it is re-grounded on the reference's public documentation when the documentation supports the same point (the page and its retrieval date are in the sources register). Otherwise it is stated as a design choice under the parity rulings (Q-44(e); Q-46(b)), without describing what the API was observed to do.
- **Build-time probing is conditional.** REQ-X8-1's suite, REQ-A8-17's comparison against the reference, MG-S0 item 10, REQ-G4-03's domain check and any other requirement that calls the reference API run **only with the reference provider's written permission**. ADR-062 already set that kind of gate for its comparison adapter. Without permission, they run against recorded documentation only. No result of such a call is published in this repository.
- **The parity rule's input.** In ADR-076 item 7 and ADR-080 item 2, "the reference's documented or observed behaviour" reads as documented behaviour, or behaviour recorded by a check made with written permission. "When observation contradicts documentation, documentation wins" is unchanged.

**(a) ADR-076: the items whose evidence was a probe.** Each decision stands. The evidence changes as follows (the ADR's text is edited in place).

| ADR-076 place | Old evidence | New grounding |
|---|---|---|
| Context, "The evidence" | seven live-API findings of row X8 *[observations omitted]* | the reference's documentation (S-016, S-048, S-049, S-050, S-051, S-052, S-061, S-1036, S-1037) and `72_X12`; design choices under Q-44(e) where the documentation is silent |
| Item 1: syndicated copies in `compat` | an observation *[omitted]* | Q-44(a), an operator ruling, as a design choice |
| Item 2: rule (vii), the zero-priced empty Search | "as the reference reports it *[observation omitted]*" | a design choice under Q-44(e) |
| Item 3: the highlight shape | an observation *[omitted]* | `highlights` is documented as an array of strings (S-048), and `highlightScores` as removed on May 1, 2026 (S-050). The emission order and the join string are design choices |
| Item 4: legacy `type` pricing and no `score` | a reported price and an observation *[omitted]* | the pricing page's `instant` row, its "keep these prices" for legacy types and its lack of a `neural` row (S-052); `auto` documented without relevance scores (S-050). The legacy-value pricing and the missing `score` are design choices |
| Item 5: Answer markers, `outputSchema` limits, the typed 400 | observations *[omitted]* | S-049 documents `citations[]` but no marker format, and `outputSchema` as a Draft 7 schema with no size limit. The markers and the token budget are design choices. The typed 400's reason is correctness: a truncated structured answer is not valid output |
| Item 6: ADR-013 item 8, ADR-037 item 7, ADR-043 item 3, ADR-044 item 9 | observations *[omitted]*, and two documentation findings cited through the X8 note | the documented domain entry forms (S-016; S-051); the documented verbosity text (S-048); the documented `WebsetSearch` schema (S-1037); the documented event list (S-061, S-1036). The domain matching rules and collapsed-UI handling are design choices |
| Item 8: the `costDollars` breakdown key | attributed to the reference *[observation omitted]* | "uses the legacy breakdown key `{total, search: {neural}}` (a design choice)" |
| Item 11: probes named for REQ-X8-1 | run under a key grant | run only with the reference provider's written permission |
| Consequences, Alternatives, revisit trigger | citations of the X8 observations | the same statements without them |

**(b) ADR-080: the X15 items.**
- *Title. Old:* "… X14's compat parity flips and X15's probe results …". *New:* "… X14's compat parity flips and X15's parity items …".
- *Context. Old:* "Row X15 ran the Q-46(d) probe batch: *[calls and reported cost omitted]*", and an item-28 paragraph that cited the billed call. *New:* "Row X15 ran the Q-46(d) parity checks. Its live-API record is omitted from the public edition." The item-28 paragraph rests on the pricing page (S-052; `72_X12` F4).
- *Item 1.* Three citations of an observation *[omitted]* are removed. The copy cap is lifted by Q-46(a), recorded as a design choice.
- *Item 4. Old:* "*[calls and reported prices omitted]*, inside the grant … and the $10 cap." *New:* "The run stayed inside the grant and the Q-12 cap. Its call record is omitted from the public edition."
- *Item 26. Old:* "Confirmed live *[time, response and price omitted]*". *New:* the deprecations page still lists `POST /context` as deprecated, not removed (`72_X12` F1), and the pricing page has no `/context` row, so it is priced as one `lite` request (ADR-076 item 8).
- *Item 27. Old:* "No copy cap observed *[observation omitted]*." *New:* "Item 1 lifts the cap under Q-46(a), an operator ruling, and records uncapped emission as a design choice."
- *Item 28. Old:* "**Observed.** *[response and price omitted]*", and new texts for ADR-047 item 1, ADR-076 item 2 and ADR-076's Alternatives that cited it. *New:* "**The documented price.** The pricing page lists `/answer` at a flat price per request, with no exemption stated (S-052)." Each new text cites the documented price instead. The `compat` citations of an empty-gate Answer (none cited) are a design choice under Q-46(b).
- *Item 29. Old:* "Probe (iii) confirmed the mapping *[observation omitted]*". *New:* "In `compat`, marker `[n]` names `citations[n-1]`, and the citations past the highest marker are uncited. The Answer reference documents no marker format (S-049), so this is the clone's rendering rule, a design choice under Q-46(b)."
- *Item 31. Old:* "… are ordinary candidates *[observation omitted]*." *New:* "… are ordinary candidates (a design choice under Q-46(b))."
- *Consequences (Good). Old:* "`compat` now matches the reference on syndicated copies (uncapped), Find Similar's *[observation omitted]* …". *New:* "`compat` now follows the parity rule on syndicated copies (uncapped), Find Similar's source exclusion, …".
- *Revisit trigger 3. Old:* "A REQ-X8-1 probe shows …". *New:* "The reference's documentation, or a REQ-X8-1 check made with the provider's written permission, shows …".

**(c) ADR-062 item 2: the terms gate covers every reference call.**
- *Old (item 2, second condition):* "K3's confirmation, before the first run, that competitor benchmarking is compatible with the provider's terms".
- *New:* "the reference provider's written permission, before the first run (Q-51)". The gate now covers every call to the reference API: REQ-X8-1, REQ-A8-17's comparison, MG-S0 item 10, REQ-G4-03 and every other requirement that calls the reference, not only the comparison adapter.
- ADR-062's revisit trigger "K3 reads the provider's terms" fired on 2026-12-01 (Context).

**(d) ADR-047.**
- *Old (the ADR-080 amendment line):* "… bills `answer.request{model}`, *[observation omitted]*". *New:* "… bills `answer.request{model}`, at the documented per-request price, which states no exemption (S-052)".
- Item 3's Answer probes run only with written permission.

**(e) Other ADRs that cited an observation.**
- *ADR-033, Context. Old:* "*[observation omitted]* (a probe register row; `41_H2` F12)". *New:* "The reference's cache lifetime is undocumented (`41_H2` F12)." *Consequences. Old:* "The hit rate stays below *[observation omitted]*". *New:* "The hit rate stays low".
- *ADR-035, Context. Old:* "… while Exa was observed *[observation omitted]* (OQ-248)". *New:* "… whether the reference does is undocumented (OQ-248)".
- *ADR-042, item 7 (CF-153). Old:* "… exactly as observed." *New:* "`compat` sends the boolean form `Deprecation: true` (a design choice)." *Alternatives. Old:* "It rests on n = 1 probes that a result cache confounds, and it inherits Exa's bugs as obligations." *New:* "It rests on single live calls that a result cache confounds, and it inherits observed, undocumented quirks as obligations."

**(f) Probe plans that now need written permission** (no other text change): ADR-013 item 8; ADR-035 items 5 and 6 and its revisit trigger; ADR-037 items 5 and 7 and its revisit trigger; ADR-038's Context, items 3 and 5 and its revisit trigger; ADR-041's, ADR-042's, ADR-072's and ADR-077's revisit triggers; ADR-043 item 3 and its revisit trigger; ADR-044 item 9 and its revisit trigger; ADR-047 item 3.

**Applied elsewhere (other files).** REQ-X8-1, REQ-A8-17, REQ-G4-03 and MG-S0 item 10 become permission-gated, with a documentation-only path. REQ-X8-2, REQ-X8-3 and REQ-I1-24 carry no observed figure. The CL and S rows that record probe observations become stubs. The repository's agent instructions drop the probe-call instruction. `54_K3`'s record of the terms is updated to say they were read.

## Consequences

- **Good.**
  - The public spec no longer tells an implementer to destroy material the law requires it to keep. A tenant's delete still wins over every other hold, and the corpus key is still destroyed within 24 h.
  - The repository publishes nothing obtained through the reference API. Every statement about the reference product rests on public documentation, posts, talks, public repositories or public postings, dated and labelled.
  - One gate (the reference provider's written permission) covers every future call to the reference.
  - No ADR decision is reversed by item 2; only the evidence changes.
- **Bad.**
  - A tenant's delete no longer guarantees that every copy is gone: a legally preserved copy can outlive it, sealed, for the obligation's term. The delete confirmation must not promise otherwise.
  - The delete path must read each hold's basis, so CT-364 has to record whether a legal obligation stands behind a hold. The seal must complete before the corpus key is destroyed, inside the 24 h.
  - Several `compat` behaviours now rest on design choices rather than recorded reference behaviour. A difference from the reference shows up only through a documentation change or a permitted check.
  - Without written permission, REQ-X8-1 and MG-S0 item 10 check against documentation only, and cannot detect undocumented drift.
- **Neutral.**
  - No requirement, invariant, register or ADR id is renumbered. Withdrawn notes and register rows keep their ids as stubs.
  - Appendices B, E and F and the digest are regenerated with these texts.

## Alternatives considered

- **Keep Q-46(e) and Q-48 as ruled, gated on counsel review before S7.** Rejected by Q-50. A published requirement to destroy legally preserved material is a legal and reputational risk now, not at S7.
- **Let every hold defer the tenant's delete (the W6 working default).** Rejected. Q-50 asks for the minimum the law requires, so only holds with a legal obligation behind them survive.
- **Keep the corpus key alive until the obligation ends, instead of re-encrypting the preserved copy.** Rejected. It would keep the whole corpus decryptable, not just the preserved copy, and break LT3's 24 h bound.
- **Keep the probe records**, as small, read-only calls made on the operator's own paid account. Rejected by Q-51: the terms restrict publishing information obtained through the service.
- **Drop the decisions that rested on probes.** Rejected. Each has an independent ground (the documentation or the operator's parity rulings), and dropping them would reopen ratified rulings.

## Revisit trigger

- Counsel (OQ-497) finds a legal preservation obligation outside Q-50's list, or finds that one on the list does not apply.
- A statute, court or regulator changes a listed obligation, for example §2258A(h)'s preservation period.
- The reference provider grants written permission to call its API, or to publish results. A new ADR records the permission's scope.
- The reference provider changes its terms of service.
