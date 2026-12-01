# ADR-038: Filter semantics and wire disclosures: unknown never satisfies an explicit filter, an inferred default never excludes unknown; language and date filters; `compat` coverage and score; `INDEX_FROZEN`; parallel-written interfaces

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-076 (Q-44, review-gate amendments)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-H1-08, REQ-H1-09, REQ-H1-16, REQ-H2-11, REQ-B1-33, REQ-B4-02, REQ-K2-23, REQ-H4-13, REQ-H3-11, REQ-H3-26; INV-15, INV-20, INV-109, INV-117, INV-120; items Y4-N6, CF-073, OQ-111, CF-122, OQ-234, OQ-110, OQ-243, Y8-X7, OQ-371, Y8-X14
- **Spec:** Part I (Search contract: filters, language, legacy `type` values, notices registry); Part III (invariants INV-15, INV-20, INV-109; contracts map); Part IX (H1 constraint handling; H2 `PARTIAL_RESULTS`); Part XII (K2 FROZEN mode)

## Context

- **Unknown values (Y4-N6).** The notes treat "unknown" differently by filter.
  - Explicit filters treat unknown as **not satisfied**: dates and category (`22_D2` D4, D6) and `moderation` (`23_D3` D10).
  - The default query-language filter lets `und` documents pass (`22_D2` D5; CF-073, alias OQ-111).
  - Both choices are defensible, but no invariant states the rule. INV-15 is scoped to "KE predicates and Websets criteria", and `22_D2` extends it to date and category filters in passing. The Y4 synthesis asked X2 to write the rule into INV-15 and INV-20.
- **Language filtering (CF-122, alias OQ-234).** `11_B1` §4.1 documents query-language result filtering as Exa-exact and unconditional. Language ID on short text is unreliable (74% on single words, `40_H1` F12). `40_H1` D5 applies the filter only above a confidence and length bar, as "the one gated contract exception" to "hard constraints only from explicit parameters". INV-109 says, without that exception, that no hard-constraint value originates in model output.
- **Undated documents (OQ-110).** `22_D2` D4 excludes undated documents from date filters, reading Exa's "only links with a published date after this". A probe pair would settle fidelity.
- **Coverage in `compat` (OQ-243).** `41_H2` D6 and REQ-H2-11 put `details.reasons` in both profiles and numeric coverage in `extended` only. B1's registry (`11_B1` D15) has not folded this.
- **`type: neural` and `score` (Y8-X7).** Exa's changelog (2025-07-21) removed `score` from Auto and left neural scores "unchanged" (`43_H4` F2). `40_H1` D8 aliases `neural` to `auto`. INV-117 and INV-120 allow no client-visible score except Find Similar's cosine.
- **`INDEX_FROZEN` (OQ-371).** `53_K2` §5.7 and REQ-K2-23 add a fail-loud `INDEX_FROZEN{since}` notice while a read region serves its last release during a home-region outage. They ask X2 either to put it on B1's list (CT-048) or to map it onto the read-set token.
- **Parallel-written interfaces (Y8-X14).** Several H-stream notes assumed interfaces whose owning notes did not yet exist: G4 filter statistics (CT-220), G1 statistics and multi-heap scans, G5 metadata views and the router handle, E3 roles and certificates, the F5 entity join, and K1 slices and hooks. Those notes now exist, except that `26_E3` predates H4's requests.

## Decision

1. **The unknown rule: *unknown never satisfies an explicit filter; an inferred default filter never excludes unknown.*** The coordinator folds these invariant texts:
   - **INV-20 (v2).** *Inference never relaxes a hard constraint. Hard constraints — filters, the snapshot bound, region, compliance and the tier capability allow-list — come only from explicit request fields (INV-109) and hold regardless of classification. An explicit filter admits a document only when the document's value is known to satisfy it (INV-15). The one filter applied by default from inference, the contract-mandated query-language result filter, applies only under `40_H1` D5's gate and never excludes a document whose language is unknown (`und`) or neutral (`zxx`).*
   - **INV-109 (v2).** *No hard-constraint value originates in model or LLM output, with one declared exception: the query-language result filter of INV-20, whose value comes from language ID under `40_H1` D5's gate. LLM output schemas cannot express filters (CT-219).*
   - **INV-15 (v2; proposed with, and subject to the concurrence of, the `ke-boundary` cluster, which owns INV-15).** *Open-world reads. Missing evidence is unknown, not false. No KE predicate, Websets criterion or explicit request filter over document metadata (published date, category, moderation) counts unknown as satisfied. Closed-world negation applies only under a declared scope (source and interval).*

   **The application table** (`compat` and `extended` alike):

   | Filter | Kind | Unknown value | Source |
   |---|---|---|---|
   | `startPublishedDate` / `endPublishedDate` | explicit | excluded. A labelled discovery estimate (rank 7, high-trust fresh sources only) satisfies the filter and shows `source_family = discovery` in `extended` | `22_D2` D4 (OQ-110) |
   | `category` | explicit | excluded: below the per-label precision threshold counts as unknown | `22_D2` D6 |
   | `moderation: true` | explicit | excluded when the safety label is unknown | `23_D3` D10 |
   | `includeDomains` / `excludeDomains` | explicit | not applicable (the host is always known) | `42_H3` D13 |
   | query-language result filter | inferred default | `und` and `zxx` pass | `22_D2` D5 (CF-073, OQ-111) |
   | code version, `strict` (internal callers only) | an exclusion of *known* mismatches | UNKNOWN passes, labelled, never coerced | `49_I5` D4; INV-144 |

2. **The language filter is conditional (CF-122, OQ-234).** The query-language result filter applies only when all of these hold:
   - the class is not language-neutral (not QC-02, QC-09, QC-12, or a URL- or identifier-only QC-01);
   - the language-ID confidence is ≥ τ_lang (0.9, PROPOSED);
   - `lexicalText` has ≥ 3 alphabetic tokens.

   The decision and its reason are recorded (REQ-H1-09). τ_lang and the token bar are `RouterRelease` scalars; setting both to 0 gives the literal, documented behaviour. `11_B1` §4.1's "Query language … (exact behaviour)" is relabelled **compatible: conditional on language-ID confidence**. The Q-12 probe batch can settle fidelity on a short query.
3. **Date filters exclude undated documents (OQ-110)**, per item 1's table. The probe pair in the Q-12 batch settles fidelity, and RK-D2-5 (recall loss if Exa imputes dates) stays tracked.
4. **Coverage in `compat` (OQ-243)** is as already decided in `41_H2` D6 and REQ-H2-11. On Search, `PARTIAL_RESULTS` carries `details.reasons[]` and `details.retryable` in both profiles, because the notice set and its details are open in `compat` (`11_B1` D3, D15). Numeric `details.coverage` appears in `extended` only (INV-18). On Contents, notices appear in `extended` only. REQ-B1-33 folds this text.
5. **`type: neural` returns no score (Y8-X7).** `neural`, `keyword` and `hybrid` alias to `auto` with `LEGACY_VALUE` (`11_B1` §4.1's legacy-alias row, `extended` fidelity), so they return no `score` in either profile. This is a declared divergence from Exa's "neural scores unchanged" (`43_H4` F2), recorded on the B1 legacy-alias row. INV-117 and INV-120 stand with no exception, and Find Similar's cosine remains the only client-visible score. The Q-12 probe batch confirms what Exa returns for `type: neural` today.
6. **`INDEX_FROZEN` is a notice (OQ-371).** CT-048 gains **`INDEX_FROZEN`** (kind notice, fidelity `extended`, `details{since, region}`).
   - It appears on every Search response in both profiles (open set) and on Contents in `extended`, while the region state (CT-K2-9) is FROZEN.
   - It is **not** mapped onto the read-set token: the token is opaque and never user-parseable (`14_B3` D4), so a token-only disclosure would be silent (INV-8).
   - Snapshot's unavailability under FROZEN keeps its own error.
7. **Parallel-written interfaces, reconciled (Y8-X14).**

   | Assumed interface (assuming note) | Owner note now | Ruling |
   |---|---|---|
   | CT-220 filter statistics: count-min plus independence (`40_H1` D5) | `38_G4` D7, CT-319 | G4's `FilterStatistics` governs, decided under ADR-013 (CF-173). `40_H1` D5's count-min text is superseded. Statistics choose a filter strategy only, never relax a filter (INV-20) |
   | G1 release-global statistics, multi-heap scans with the minimum θ, C1 score completion (`42_H3` §2, DI-335) | `35_G1` D5, D9 | Accepted (closes OQ-H3-1). T2 completion goes to ADR-013 (CF-161) |
   | G5 R-bound metadata views (`cluster_id`/role, `host_id`, typed entity links), the ranking-feature view, the router handle (`42_H3`, `43_H4`, `40_H1`) | `39_G5` (CT-066 refinements) | Manifest views and components. RAM and NVMe rows (DI-334, DI-340) go to ADR-014 and ADR-054; the router handle to ADR-032; the link-role vocabulary to ADR-027 |
   | E3 roles `light_ml` and heavy prefix sharing on CT-016 `score`; the drift certificate (`43_H4` §2) | `26_E3` (predates them); CT-308 (K1) | Requirements on the model plane: `model-migration` adds the roles to CT-144 (ADR-018) and the pools (ADR-019). This ADR only states them |
   | F5 entity join at `K_R` with its own cap (`44_H5` §2) | `33_F5` (H5 entity joins are a `KEQuery` caller) | Accepted. The cap is H5's caller budget inside the hydrate stage cap. KE item kinds in packs go to ADR-027 |
   | K1 slices and hooks (`43_H4` D14; DI-354) | `52_K1` (rerank row; D14) | Discharged: stage-to-stage recall, `light_ml` language slices, stability replay and H5 slices are in K1's catalogue |

## Consequences

- **Good.**
  - One sentence now governs every filter, and it is testable as a census property (REQ-K1-05: filter violations = 0).
  - The only inference-driven filter is named, gated and unable to drop an unreadable page.
  - The wire tells agents when the index is frozen, and it never invents a score.
  - Every H-stream assumption now has an owner's answer or a named hand-off.
- **Bad.**
  - Excluding undated documents can lose recall relative to Exa if Exa imputes dates (RK-D2-5).
  - Keeping `und` documents can return a few off-language results relative to Exa's literal behaviour.
  - Both are fidelity deltas that the probe batch measures.
  - INV-15's new text waits for `ke-boundary`'s concurrence. Until then, the serving side applies it as INV-20's second sentence.
- **Text amended (the coordinator folds):** INV-20, INV-109, INV-15 (with `ke-boundary`); `11_B1` §4.1 (language label; legacy-alias note); `11_B1` D15 and CT-048 (`INDEX_FROZEN`); REQ-B1-33; `40_H1` D5 (statistics text); CT-220 (superseded by CT-319).

## Alternatives considered

- **Unknown satisfies every filter (recall first).** Rejected: an explicit date filter would return undated pages, which contradicts the documented wording and INV-15.
- **Unknown fails every filter, including the language default.** Rejected: pages we could not read would silently disappear from default results, the worst failure for an agent (`22_D2` D5 option i).
- **An unconditional language filter (`11_B1` as written).** Rejected: it drops correct results for short and name-only queries. τ_lang = 0 keeps the literal option available.
- **Coverage numbers in `compat`.** Rejected: they would be an additive field inside a `compat` body (INV-18). Reasons carry the actionable signal.
- **A cosine-like score for `neural`.** Rejected: it would expose an internal, non-comparable score (INV-117) to emulate a legacy SDK value.
- **`INDEX_FROZEN` carried only in the token.** Rejected: an opaque token cannot disclose anything to a model (INV-8).

## Revisit trigger

- The Q-12 probe batch shows Exa returning undated documents under a date filter, off-language results for short queries, or a `score` on `type: neural` that SDK users depend on.
- `ke-boundary` declines the INV-15 text.
- K1 shows `und` documents above 5% of default-filtered results in any language slice.
- G4 changes CT-319's semantics.
- K2's FROZEN mode gains a partial state, for example frozen KE but live web.

- **Amended by:** ADR-081 (item 2; Q-51): the probes named in the Context, items 3 and 5 and the revisit trigger run only with the reference provider's written permission; item 3 rests on the documented date-filter text (S-016), and ADR-076 item 4 now rests on the pricing page and Q-44(e).
