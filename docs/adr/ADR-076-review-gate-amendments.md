# ADR-076: Review-gate amendments (Q-44): compat parity on syndicated copies, the zero-priced empty Search, Exa's highlight shape, legacy `type` pricing, a deprecated-compatible `/context`, the parity precedence rule, and the Q-45(h) tooling items

- **Status:** Accepted (G4 ratification, Q-47(17), 2026-12-01; open defaults ruled by Q-46 and Q-47, ADR-080)
- **Date:** 2026-11-30
- **Ticket:** X12
- **Requirement ids:** amended: REQ-H3-08, REQ-B1-09, REQ-B1-49, REQ-I5-01, REQ-X8-2 (level label), REQ-X2-75, REQ-X2-88; probes named for REQ-X8-1; INV-116 (text); items CF-245, CF-246, CF-148, OQ-121, OQ-027, OQ-257, OQ-262, OQ-263, OQ-264, DI-499, DI-500, DI-501, DI-502, DI-503, SC-039, O4-separation-6, O4-separation-11, O5-hybrid-22
- **Spec:** Part I (§I.2 precedence and lifecycle table; §I.3.1 envelope routes; §I.3.3 billing rule (vii); §I.6.2 highlights; §I.6.8 code context; §I.7 fidelity matrix; §I.8 SC-039); Part III (§III.14.3 INV-116 row; CT-055 and CT-285 rows); Part V (§V.3.7.2); Part IX (§IX.3.7 DD-3 and its drill table); Part X (§X.1.2 REQ-X8-2; §X.5 REQ-I5-01 and its trade-off row); Part 0 (§0.1.9, §0.2, §0.3); Appendix F (§F.2 Part I row, §F.3 lifecycle row); `docs/spec_src/_plan/PLAN.md` §3; `docs/spec_src/tools/check_spec.py`. The per-anchor list is `72_X12` §Spec allocation.

## Context

**The ruling.** The operator passed the review gate on 2026-11-30 (Q-44):

- **(a)** Syndicated duplicates: "Match Exa in compat mode". Compat returns cross-host syndicated copies as separate results. Collapsing, with `alternates[]`, happens only in the extended profile. This amends ADR-035 item 5 and resolves CF-246 and OQ-121.
- **(b)** The four GDPR-born practices stay as product policy.
- **(c)** Sex and gender stay evaluable on shared person entities.
- **(d)** Both stateful stores stay self-run: TiKV for crawl state, PostgreSQL self-managed on GKE.
- **(e)** Every other candidate takes its working default. From X8 these are the token-budget `outputSchema` limit, a zero-priced empty Search (amending ADR-047 item 1), Exa's highlight shape in compat, legacy `type` values priced at the instant row, and no paid Webset write grant.

Q-44 also sets a reading for round 2: *"where the reference's documented behaviour and a recorded divergence disagree, O6 prefers parity unless an ADR states a safety or correctness reason."* Q-45 adds two more items. (g) sends a dated re-check of the reference's `/context` status to round 2 (O5-hybrid-22, under Q-20). (h) raises the appendix size targets and rewords §0.3 row 4.

**The evidence.**
- **The reference's documentation** (sources register): the Websets event list and the `WebsetSearch` schema (S-061, S-1036, S-1037), the Search, Contents and Answer references (S-016, S-048, S-049), the deprecations page (S-050), the changelog (S-051) and the pricing page (S-052).
- **`72_X12`**, a documentation re-check of `/context` and pricing (F1–F4) and the tooling measurements (F5, F6).
- Where the documentation is silent, an item states the clone's behaviour as a design choice under Q-44(e) and the parity reading. The live-API observations this ADR first cited are omitted from the public edition (Q-51; ADR-081 item 2).

**Why one ADR.** The amended ADRs are Accepted (Q-43(e), Q-45(d)), and accepted decisions are immutable. This ADR carries every Q-44 text change, with the old and the new text side by side. Each amended ADR gains a `- **Amended by:** ADR-076` line and nothing else.

## Decision

**1. Syndicated copies: compat parity (Q-44(a); CF-246, OQ-121, OQ-027, DI-499; amends ADR-035 items 5 and 8, its Consequences and its first revisit trigger).**

- *Old (ADR-035 item 5, bullet 1):* "Syndicated near-duplicates are collapsed by default: filter before collapse, indexed secondaries, one result per key."
- *New:* the pipeline order is unchanged. Filter and deny run, then collapse by key, then rank assignment and the rerank window on representatives (ADR-035 items 1 and 3, INV-50, REQ-X2-49), so syndicated copies still never consume rerank-window slots (§IX.3.7 DD-3). What differs is the **emission**:
  - **`compat`**: after the rerank cut and before the `numResults` cut, each result whose key is a `cluster_id` is followed by that key's other members, as separate results. These are the eligible, servable members seen in this execution, taken after the deny filter: the same set `alternates[]` names. Members are emitted in member-level fused-score order, and at most 5 per key (PROPOSED: the `alternates[]` bound, so a story yields at most 6 copies). Each member is hydrated as its own result. The expanded members count toward `numResults`.
  - **`extended`**: unchanged. One result per key, and from C1 the copies in `results[].alternates[{id, url}]`.
- **What compat de-duplication still does** (sources: ADR-008 items 2–3; REQ-D3-10; REQ-H3-06):
  - **Exact duplicates:** never two items with one `doc_key`. URL variants that normalise to one `norm_url` share a `doc_key` (ADR-008).
  - **Same-host variants** (protocol, parameters, print views) are aliases that are never indexed (REQ-D3-10; `23_D3` §7.4), so they never appear twice.
  - **Entity-represented pages** keep collapsing to one item per represented entity (REQ-H3-06, REQ-X1b-07). Q-44(a) concerns syndicated copies only.
  - A key with more than 100 members seen is not collapsed and is alarmed (`cluster_suspect`, REQ-H3-24), unchanged.
- *Old (ADR-035 item 8, INV-116):* "*no two returned items share a `doc_key` or `cluster_id`; within bands ≥ 1, no two share a represented entity; …*"
- *New (INV-116):* *no two returned items share a `doc_key`; within bands ≥ 1, no two share a represented entity; in `extended`, no two share a `cluster_id`; in `compat`, items that share a `cluster_id` are the expanded cross-host members of one key (≤ 5 beside the representative, ADR-076 item 1); a band-0 KE statement item is keyed by its entity page's `doc_key`.* REQ-H3-08 is amended to match: "No response contains two items with the same `doc_key` or represented entity. In `extended`, none share a `cluster_id`. In `compat`, items sharing a `cluster_id` are the expanded members of one key." *Acceptance:* the 10⁵-replay invariant check runs per profile, and a syndicated-pair fixture returns both copies in `compat` and one copy plus `alternates[]` in `extended`.
- *Old (ADR-035 Consequences, Bad):* "Collapse by default may diverge from Exa if Exa returns syndicated copies separately (the OQ-027 fidelity risk)."
- *New:* compat returns syndicated copies as separate results (Q-44(a)). The residual differences are ranking only: copies follow their representative, and there are at most 5 per key. Ranking is not contract (ADR-035 item 7).
- *Old (ADR-035 revisit trigger 1):* "The Q-12 probe batch shows that Exa returns syndicated duplicates separately (OQ-121) … The `compat` defaults are then reviewed."
- *New:* ruled by Q-44(a). Revisit when a REQ-X8-1 probe (item 11) shows the reference capping or collapsing copies.
- The K1 duplicate-ratio metric (REQ-H3-21; drill H3-FD-2) is reported per profile. `compat` is read against the reference baseline and `extended` is expected to be 0.

**2. The zero-priced empty Search, and Answer billing (Q-44(e); CF-245, DI-501, OQ-262; amends ADR-047 item 1).**

- Billing rule (vii) of §I.3.3 is ratified: a `200` Search with zero results is zero-priced (`costDollars.total = 0`), a design choice under Q-44(e). The PROPOSED and "pending" labels drop (item 12). REQ-B1-09's amendment bullet becomes a ruled amendment.
- *Old (ADR-047 item 1, bullet 1):* "… **bills `answer.request{model}`**: it is a delivered 200, and an empty Search bills the same way (`11_B1` D6; `46_I1` OQ 1)."
- *New:* "… **bills `answer.request{model}`**: it is a delivered 200 for which a synthesis call was made (`46_I1` OQ 1)." The empty-Search premise is withdrawn.
- **The Answer rule is otherwise unchanged.** What the sources support:
  - The reference's pricing page lists `/answer` at "$5 / 1k requests", with no exemption stated (read 2026-11-30T21:24:52Z, `72_X12` F4).
  - No probe has measured how the reference bills an Answer whose retrieval finds nothing. That behaviour is **unknown**.
  - The empty-gate line (a deterministic template and no LLM call, REQ-I1-14) stays zero-priced. It is now the Answer-side analogue of rule (vii), because the retrieval found nothing usable and no model ran.
  - An `insufficient_evidence` answer that did make a synthesis call still bills. Nothing observed contradicts this, so the parity reading does not apply.
  - Item 11 names a probe for this.

**3. Highlight shape in compat (Q-44(e); OQ-257, DI-502; amends ADR-037 item 5).**

- *Old:* "Within a result, excerpts are in **score order, best first**, in both profiles. `extended` may request document order."
- *New:* passages are **selected** by score, best first, in both profiles. In `compat` they are **emitted** in document order as one string per result, joined by `"\n\n...\n\n"`, with no `highlightScores`. The reference documents `highlights` as an array of strings (S-048) and lists `highlightScores` as removed on May 1, 2026 (S-050); the emission order and the join string are design choices under Q-44(e). `extended` may return separate excerpts with offsets and scores. The query-less lead highlight (REQ-H5-24) stands. §I.6.2 and §IX.5.6 step 3 already carry this text, so the change there is a label change only.

**4. Legacy `type` values priced at the instant row (Q-44(e); DI-503; amends ADR-038 item 5).**

- *Old:* "`neural`, `keyword` and `hybrid` alias to `auto` with `LEGACY_VALUE` … This is a declared divergence from Exa's 'neural scores unchanged' (`43_H4` F2)."
- *New:* `neural`, `keyword` and `hybrid` are SDK-only legacy values. They run `lite` compute with the full parameter set, are priced at the `instant` / `lite` row, and carry `LEGACY_VALUE`. They return no `score` in either profile. The evidence: the pricing page keeps `instant` at "$4 / 1k requests", says the legacy types "keep these prices" and names no `neural` row (S-052, re-read 2026-11-30T21:24:52Z), so pricing the SDK-only values at that row is the clone's reading of it under Q-44(e). The deprecations page says `auto` "does not return relevance scores" (S-050), and the clone returns none on the legacy values either; it is recorded as a design choice, no longer a divergence. INV-117 and INV-120 hold with no exception. §I.2 and §I.6.1 already carry this text.

**5. Answer fidelity defaults (Q-44(e) and the parity reading; OQ-263, OQ-264, DI-500; amends ADR-047 item 3).**

- *Old (working defaults):* "compat Answer text carries **no inline citation markers** … Answer `outputSchema` limits are **≤ 25 properties and ≤ 3 levels**, checked before any model call."
- *New:*
  - compat Answer text carries inline `[n]` markers that resolve to `citations[n-1]`. `citations[]` lists the cited results in first-citation order, then the uncited results supplied to synthesis (REQ-I1-26 as amended by REQ-X8-2). The Answer reference documents `citations[]` but no marker format (S-049), so the markers are a design choice under Q-44(e).
  - An `outputSchema` has no fixed property or depth limit, because the reference documents none (S-049: "A JSON Schema Draft 7 specification"). A schema is admitted against an estimated output-token budget before any model call. Over budget, the request gets `400 INVALID_JSON_SCHEMA` naming the budget, and a truncated structured answer is never returned (REQ-I1-24 as amended by REQ-X8-3).
  - The typed 400 is a declared divergence with a correctness reason: a truncated structured answer is not valid output, so the clone refuses before the model call rather than return one. The parity reading therefore does not reach it.
- REQ-X8-2's level label "MUST, PROPOSED" becomes "MUST". The `[n]` = `citations[n-1]` mapping is still inferred from order (OQ-X8-3), and the item 11 probe confirms it.

**6. X8's other applied corrections, carried into ADR text (Q-44 ratified the W5b patch).** The spec already carries these. The ADR texts did not.

- **ADR-013 item 8.** *Old:* "a bare host ⇒ the host plus its `www.` alias; `*.d` ⇒ proper subdomains plus the apex; a path ⇒ a byte prefix of the normalised path". *New:* `HostCanonPolicy@v2`. A bare host means the host and all its subdomains. `*.d` means proper subdomains only. `host/p` means a path equal to `/p` or under `/p/`. The reference documents the three entry forms (a hostname, a hostname with a path prefix, a wildcard subdomain; S-016, and the changelog's path and subdomain-wildcard entry, S-051); the v2 matching rules are the clone's reading of them, a design choice under Q-44(e). This is a version bump with no rebuild.
- **ADR-037 item 7.** *Old:* "`compact` excludes it; `standard` and `full` include it." *New:* collapsed UI appears in every verbosity, and verbosity scopes only the surrounding context. Hidden, non-revealable text stays excluded (INV-125). The Contents reference says only that `compact` focuses on main content and `standard` adds surrounding context (S-048), so this is a design choice under Q-44(e).
- **ADR-043 item 3.** *Old (credential revoked; service-side failure):* "absent if the pinned schema allows it, otherwise `webset_canceled`". *New:* `canceledReason: null`. The key is always present, because the documented `WebsetSearch` schema makes it required and nullable (S-1037). A search-only cancel keeps `webset_canceled`, which is undetermined; that default stands under Q-44(e).
- **ADR-044 item 9.** *Old:* "Compat, until the probe runs, emits no new event type." *New:* compat emits the reference's documented `webset.search.canceled` (`data` = WebsetSearch), `webset.idle` and `webset.deleted` (`data` = Webset). CT-035 lists the 19 documented names (S-061, S-1036). INV-18 holds, because no type outside the reference's enum is added. Monitors after a Webset cancel keep ADR-044 item 1's default (Q-44(e): no paid write grant).

**7. The parity precedence rule (Q-44's compat-parity reading; amends ADR-042 items 1 and 3).**

- *Old (item 1, bullet 2):* "Behaviour that is observed but undocumented is adopted only where it is consistent with the documented semantics, and only as `extended`."
- *New:* behaviour that is observed but undocumented is adopted only where it is consistent with the documented semantics. It enters **`compat`** when a dated probe log (REQ-X8-1) records it, it contradicts a recorded divergence, and no ADR states a safety or correctness reason to keep the divergence. Otherwise it enters only as `extended`. "When observation contradicts documentation, documentation wins" is unchanged.
- The Q-44 behaviours in items 1–5 enter `compat` under this rule. Each has a §I.7 row, so conformance tests still come from the pinned OpenAPI plus the §I.7 delta list, never from probe transcripts.
- *Item 3, route list:* the core `ErrorResponse` routes gain `/context` (item 8).

**8. `/context` is served deprecated-compatible (Q-45(g), O5-hybrid-22, Q-20; Q-44's parity reading; CF-148, SC-039; amends ADR-039's Consequences, SC-039, REQ-B1-49 and REQ-I5-01).**

- **The evidence** (`72_X12` F1–F3, all read 2026-11-30 between 21:23Z and 21:25Z):
  - The deprecations page lists `POST /context` under "Current deprecations" with status "Deprecated". It says "Deprecated APIs remain available unless otherwise noted". Its "Removed" section names only the Research API ("return HTTP 410").
  - The changelog has no `/context` entry.
  - The OpenAPI document, which the docs call "the source of truth for request and response schemas", has no `/context` path, while `/findSimilar` is present with `deprecated: true`.
  - The old reference URL redirects (`307`) to the Code & Docs migration page.
  - The last documented schema is the reference page as archived on 2026-09-04: request `query` (1–2,000 characters) and `tokensNum` (`"dynamic"` or 50–100,000, default `"dynamic"`); response `{requestId, query, response, resultsCount, costDollars, searchTime, outputTokens}`.
- **Ruling.** The reference still documents `/context` as served (deprecated), so the brief's rule applies: compat serves it deprecated-compatible, like Find Similar.
  - The 410 also contradicted ADR-042 item 2, under which a 410 is only for "a surface that Exa's as-of documentation lists as removed".
  - CF-148 ("keep B1's 410") is re-resolved to parity.
- **The surface** (C1, `stage: S4`, as Find Similar):
  - `POST /context` takes the archived request shape.
  - It runs CT-285's code-context recipe server-side: a QC-09 Search on `lite` compute (cached content, which matches the reference's own replacement advice) with `contents.highlights`, then `assembleContext` within `tokensNum`.
  - An integer `tokensNum` bounds `outputTokens`, counted by the assembler's declared tokenizer.
  - `"dynamic"` stops at the pack floor of H5's `code@v` policy and is capped at 10,000 tokens (PROPOSED, from the archived page's guidance that 5,000 suits most queries and 10,000 when more is needed).
  - `response` is Markdown: per source, a `##` title, the URL, then the passages with code fenced.
  - The response carries `Deprecation: true` in `compat` and the RFC 9745 form in `extended` (ADR-042, CF-153).
  - `costDollars` uses the legacy breakdown key `{total, search: {neural}}` (a design choice).
  - It is priced as one `lite` Search request. Prices are configuration, and the reference's pricing page has no `/context` row. Rule (vii) applies to an empty retrieval.
  - Validation errors name the field and use the core envelope.
- **Lifecycle.** REQ-X8-1's suite re-reads the deprecations page at each gate. If the reference moves `/context` to "Removed", the clone publishes a `Sunset` at least 90 days out and then answers `410 ENDPOINT_REMOVED` (REQ-B1-30).
- **Texts.**
  - *ADR-039 Consequences, old:* "Code context stays one Search recipe with no new endpoint, matching Exa's current contract (`49_I5` F1)."
  - *ADR-039 Consequences, new:* "Code context is one Search recipe. The deprecated `POST /context` is a thin façade that runs the same recipe server-side (ADR-076 item 8)."
  - *SC-039:* `/research/*` stays NG (410), and `/context` becomes a C1 thin, deprecated-compatible surface (S4).
  - *REQ-B1-49:* covers `/research/*` only (410 naming the Agent API), plus the documented recipe.
  - *REQ-I5-01* becomes: "`POST /context` is served deprecated-compatible (`Deprecation: true`) as a façade over the QC-09 recipe and CT-285's assembler, in the archived request and response shape. *Acceptance:* a shape test against the archived example; a budget test (`outputTokens` ≤ `tokensNum`); a zero-result test (`costDollars.total = 0`)."
  - CT-055 drops `/context`. CT-285 gains the façade (owner I5; consumers J2 and clients).

**9. Q-44(b)–(e), recorded by reference (no text change).**

- **(b)** The four product-policy practices are kept as ADR-074 item 6 states them:
  - AI-use and TDM reservations (ADR-050; ADR-053 §6);
  - the erasure channel with its notices and enumeration (ADR-052; ADR-053; REQ-K3-05);
  - no `special`-sensitivity predicates on shared persons (REQ-K3-12);
  - region-confined, opt-in evaluation logs (ADR-064).
- **(c)** Sex and gender stay off the `special` list (§XII.3.7.4 already says so; `54_K3` D4).
- **(d)** Self-run stores. TiKV keeps crawl state, so H2 holds and OQ-434 closes (ADR-075; `65_X6` D4), and REQ-X6-09's Bigtable conformance run stays a measurement. PostgreSQL runs self-managed on GKE.
- **(e)** Every other working default stands as recorded:
  - X7's 15% team-affinity routing and second-region write-back off at C0, with the residency multiplier withdrawn (ADR-074 items 2 and 5);
  - X6's T2 reload from the segment store, the GCP shard counts, C3 until K2 measures, Spot for the write pool with flex-start as a scenario row, and pool-then-rerank with the 50k cap for deep (ADR-075);
  - *(omitted from the public edition)*;
  - the MG-LIVE edges as applied, S0 coarse, and the read region in Round 2 at S5;
  - ADR-043 and ADR-044 for the Webset write residues.

**10. Q-45(h) and the review's tooling items.**

- **§0.3 row 4** is reworded. The hyphenated aliases (`X2-DIP-nn`, `X2-RC-nn`, `X2-fcc-nn`) can never match the pattern. The unhyphenated ones (`X2AS-nn`, `X2MM-nn`, `X2SR-nn`) would match if prefixed, so they are never written with `REQ-`, and a prefixed form names no requirement. The exact text is in `72_X12` D9.
- **Size targets.**
  - Appendix C goes to 10–20 KB, D to 70–130 KB, E to 60–160 KB and H to 60–130 KB. The measured sizes are 13.0, 89.4, 82.9 and 83.1 KB.
  - The whole-spec band goes to 2,000–3,600 KB, against a measured 2,777.7 KB, because Q-43(d) keeps the full spec.
  - The change goes in both `PLAN.md` §3 and `check_spec.py` (`72_X12` F5, D8).
- **The homonym lint (O4-separation-11; amends ADR-066 item 3(a), REQ-X2-75 and REQ-X2-88).**
  - *Old (ADR-066 item 3(a)):* "A homonym's bare form in normative text fails."
  - *New:* the lint covers normative prose outside REQ definitions, in Parts I–XV outside reference-product notes and code. Verbatim REQ definitions are exempt (§0.2), and so are their `Amended by` sub-bullets, which are written by the spec writers and are linted.
  - It adds the `lane` rule and post-qualifiers for `witness`. Section-scoped defaults go in §0.1.9: in Part VII a bare "statement" is a KE statement, and in §X.1 a synthesis statement.
  - It warns until the baseline (≈ 370 occurrences on a prototype, `72_X12` F6) reaches zero, then fails.
  - The acceptance fixtures of REQ-X2-75 and REQ-X2-88 move from "a REQ" to "a normative paragraph". A bare homonym inside a REQ definition passes.

**11. Probes named for REQ-X8-1** (its text admits "any probe a later ADR names"; read-only, within its $1 per run; since Q-51, each runs only with the reference provider's written permission, ADR-081 item 2):

- (i) A widely syndicated wire story: how many copies appear in the reference's top 10. This tests item 1's cap of 5.
- (ii) An Answer about a fictional entity: its `costDollars` (item 2).
- (iii) An Answer marker-to-URL check (item 5; OQ-X8-3).
- (iv) The deprecations page and one `POST /context` call: whether it still answers, and its shape (item 8). This is the only paid `/context` check, and it waits for the next key grant.

**12. Labels.** The PROPOSED and "pending a ruling" labels that Q-44 settles are dropped or replaced as listed in `72_X12` §4. Appendices B and E are regenerated rather than hand-edited, and Appendix E round 2 records the O4-separation-6 and O4-separation-11 closures.

## Consequences

- **Good.**
  - `compat` now follows Q-44's parity reading on syndicated stories, the empty Search's price, the highlight string, the legacy prices and the deprecated `/context`.
  - The rerank window and the pipeline order are untouched, because expansion happens after the rerank.
  - The precedence rule says when an observation may enter `compat`, so later probes have a rule to follow.
  - The ADR texts once again agree with the spec on all of X8's outcomes.
- **Bad.**
  - A widely syndicated story can fill up to 6 of 10 `compat` slots. That is the reference-like cost of parity, bounded by the cap of 5.
  - INV-116 becomes profile-dependent, and the replay check must run per profile.
  - `/context` adds a C1 surface, with a schema the reference no longer publishes. It is pinned to a dated archive, not to the live OpenAPI.
  - The scoped homonym lint starts with a ≈ 370-occurrence baseline that the patch phase must work down.
- **Text amended** (the patch folds; `72_X12` §Spec allocation):
  - Part I: §I.2 (precedence paragraph; lifecycle row), §I.3.1 (envelope routes), §I.3.3 (rule (vii) label; REQ-B1-09 bullet), §I.6.8 (with REQ-B1-49), §I.7 (Search duplicates row; Shell and code-context rows), §I.8 (SC-039);
  - Part III: §III.14.3 row 116; CT-055 and CT-285;
  - Part V: §V.3.7.2;
  - Part IX: §IX.3.7 (DD-3; H3-FD-2; REQ-H3-08);
  - Part X: §X.1.2 (REQ-X8-2 label); §X.5 (REQ-I5-01; trade-off row; in-scope bullet);
  - Part 0: §0.1.9, §0.2 (aliases; REQ-X2-75 and REQ-X2-88), §0.3 (row 4; §B.3 status bullet);
  - Appendix F rows; `PLAN.md` §3; `check_spec.py`.

## Alternatives considered

- **Disable collapse in `compat` entirely.** Rejected. Copies tie exactly in the dense list and would take rerank-window slots and dense ranks (`42_H3` F11), which breaks the order that ADR-035 item 1 fixes for good.
- **Interleave expanded copies by their own scores, with no cap.** Not adopted. The copies have no rerank score of their own, because the window holds only the representative. Uncapped, a story syndicated to 20 hosts fills the page. The breadth of the reference's behaviour is undocumented, and probe (i) settles it.
- **Keep the collapse as a declared divergence** (row X8's recommendation). Overruled by Q-44(a).
- **Keep `/context` at 410.** Rejected. The reference documents it as deprecated and still available, and Q-44's parity reading prefers parity. ADR-042 item 2 reserves 410 for surfaces documented as removed.
- **Serve `/context` from the live OpenAPI.** Impossible, because the OpenAPI no longer carries it. The archived reference page is the only documented schema.
- **Re-bill the empty-gate Answer to match the per-request price row.** Rejected. The row prices requests, and the reference zero-prices an empty Search. No observation shows it billing an Answer that ran no model.
- **Rewrite REQ texts to qualify homonyms.** Rejected. It breaks the verbatim rule of §0.2. O4's own alternative scopes the lint instead (O4-separation-11).

## Revisit trigger

- A REQ-X8-1 probe shows the reference capping, collapsing or interleaving syndicated copies differently (item 11 (i)), or billing an empty-retrieval Answer (item 11 (ii)).
- The reference's deprecations page moves `POST /context` to "Removed", publishes a removal date, or restores its schema to the OpenAPI.
- The reference documents its highlight order or legacy-type prices differently from items 3 and 4.
- K1 finds that `compat` users reject the expanded copies (duplicate-ratio complaints), or the scoped homonym baseline stops falling.

- **Amended by:** ADR-080 (items 1, 2, 23, 26–29; Q-46(a), (b), (d); Q-47(15)): item 1's ≤ 5 copy cap is lifted (INV-116's `compat` clause uncapped; Consequences, Alternatives and the ADR-035 revisit trigger rewritten); item 2's empty-gate line bills `answer.request{model}` (item 28), and the Alternatives' re-billing is adopted; item 5's marker map is ruled (OQ-X8-3 resolved); item 7's parity rule is general (Q-46(b)); item 8's `/context` stays in the archived shape; item 10's homonym baseline cleanup is build tooling; item 11's probes (i)–(iv) are closed.
- **Amended by:** ADR-081 (item 2; Q-51): the live-API observations this ADR first cited (Context, items 1–6, Consequences, Alternatives, Revisit trigger) are omitted from the public edition. Items 1–6 rest on the reference's documentation where it supports them (S-016, S-048, S-049, S-050, S-051, S-052, S-061, S-1036, S-1037) and otherwise on Q-44(e) as design choices. Item 7's probe log and item 11's checks exist only under the reference provider's written permission.
