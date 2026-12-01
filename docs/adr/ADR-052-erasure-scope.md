# ADR-052: Erasure scope (Q-41(f) working default, item 7): global erasure

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K3-07, REQ-K3-04, REQ-K3-05, REQ-K3-08, REQ-X1d-07; INV-4, INV-10
- **Spec:** Part XII (cross-cutting: security and compliance; the basis policy table); Part III (INV-4 and INV-10 scope)

## Context

CT-071 already carries `region_scope: global | <region>` (`14_B3` D11). Two readings are open for erasure:

- **K3 makes erasure global by default** (`54_K3` D2, §7.2). K3 argued from EU law (Google v CNIL, C-507/17; `54_K3` F6), which Q-43(c) withdraws (ADR-074). The default survives on a US basis. Both serving regions are in one jurisdiction, so a region-scoped erasure has no jurisdiction to follow. The caller is an application, not the end user, so a scope keyed to the end user's location cannot be enforced either, and a name-query-scoped one cannot be expressed over agent queries.
- **The basis under US law (ADR-074).** For crawled public pages, erasure is a product-policy remedy. The CCPA's right to delete covers personal information a business collected from the consumer, and personal information excludes publicly available information (California Attorney General, CCPA page). The statutory paths are the CCPA for account and tenant data, the Delete Act's DROP lists if the program registers as a data broker (`54_K3` F8; ADR-053 §7), and the separate takedown bases (17 U.S.C. §512; 18 U.S.C. §2258A).
- **The alternative is region-scoped erasure**, accepted as unenforceable (OQ-375; Y11 q8). With both regions in the US it is also moot (ADR-074).

Q-41(f) has X2 record the working default (global) as an ADR for G2 to ratify. 58_X1 applied it on walk d, and it relates to the redaction scope of stored outputs (X1-G-15; ADR-049 §5).

## Decision

**1. Default scope.** An `erasure` suppression, including the `objection` sub-basis, is `region_scope: global` (REQ-K3-07).

**2. Region scope is reserved.** CT-071 keeps `region_scope: <region>` (frozen, Q-38 C6), but with both serving regions in the US no basis maps to a subset of them (ADR-074):
- a `court_order` that names a jurisdiction maps to both regions;
- tenant bases (`tenant_delete`, and tenant-hosted takedowns in the C3 tier) follow the tenant's data in every region that holds it, because no team is pinned.

Region scope becomes live again only if a region outside the US is added.

**3. Reach.** Erasure follows the B3 row plus entity reach (`54_K3` D2):
- **Named URLs only.** The service never searches for the person to expand the scope. `related_scopes[]` are suggestions only (REQ-K3-04; `28_E5` D10).
- **Entity scope** applies only when the request names a KE entity id or page and the reviewer confirms the requester is that entity (`54_K3` D3).
- **Stored job outputs** lose quotes, citations and derived fields whose only support is the erased source (ADR-049 §5).
- **Do-not-resurrect keys** follow ADR-053.

**4. Over-suppression guard.**
- A public-interest review runs at intake and records a reason code. It refuses erasure of material in the public interest. This is product policy; the GDPR Art. 17(3)(a) basis is withdrawn (ADR-074).
- K1 tracks the suppressed share per host class.
- RM0 is ≤ 5 business days target and ≤ one month hard, kept as a product commitment (ADR-074). RM1 and RM2 are unchanged (REQ-K3-05).

**5. Disclosure.** None per item (`14_B3` D11 §10). A suppressed named URL returns `SOURCE_NOT_AVAILABLE` and never 451 (REQ-K3-08).

**6. Enforcement across regions.** Every region enforces global records from the cross-region quorum (ADR-048). Stored job outputs are redacted in the region whose job store holds them (ADR-049 §5). No content moves across regions to do it, because the record carries only hashed scope keys.

## Consequences

**Good:**
- One rule holds on every path for the same end user, whatever region the caller uses.
- `region_scope` remains for orders that need it.
- Implementation is unchanged from `54_K3` D2.

**Bad:**
- Policy erasure can over-suppress: a page no statute requires us to remove disappears from every region, and the public-interest review is the only limit (RK-235).
- G2 may still choose region scoping knowing it cannot be enforced. That change is a CT-363 basis-table version, not a code change (REQ-K3-11).

## Alternatives considered

- **(a) Region-scoped erasure by default.** Rejected: it cannot be enforced at an API, because the caller's region is not the end user's region (`54_K3` D2 (b)).
- **(b) Name-query de-referencing.** Rejected: there is no "name query" in an agent's query, and probabilistic triggering violates INV-4 (`54_K3` D2 (c)).
- **(c) Global plus per-jurisdiction exceptions computed from the caller's declared end-user region.** Rejected: callers do not declare it, and a declared value is unverifiable.
- **(d) Erasure only where a statute requires it** (CCPA account and tenant data; DROP lists if registered). Not adopted (ADR-074): it leaves a person named on a crawled page with no remedy, and the channel, review and clocks already exist.

## Revisit trigger

Reopen this decision if any of the following happens:
- G2 overrules the Q-41(f) erasure-scope default.
- A region outside the US is added, which makes `region_scope` live again (ADR-074).
- A court or regulator rules on an API-shaped search service's erasure reach.
- The product gains a signal for the end user's location that a regulator would accept.
- K1's suppressed-share-per-host-class metric shows systematic over-suppression of public-interest material.
