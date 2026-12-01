# 72_X12 — Review-gate amendments: ADR-076, a dated `/context` re-check, the labels Q-44 settles, and the Q-45(h) tooling items

**Stream:** X (convergence; W6, round 2, ledger row O6)
**Ledger rows covered:** X12 (Q-44; Q-45(g) for `/context`, O5-hybrid-22; Q-45(h); O4-separation-11)
**Researched:** 2026-11-30
**Author:** X12 row worker (Claude Opus 5.5)
**Depends on notes:** row X8's note (omitted from the public edition, Q-51; ADR-081); `49_I5` F1; `03_A3` F29; `23_D3` §7.4 and REQ-D3-10/-11; `42_H3` F11; `11_B1` D6; `46_I1` OQ 1; `docs/design/63_O4_review/separation.md` (O4-separation-11); ADR-008, -013, -035, -037, -038, -039, -042, -043, -044, -047, -066, -074; the spec sources under `docs/spec_src/` (read by anchor)
**Confidence overall:** high for the rulings and the label list, which are mechanical applications of Q-44, Q-45 and documents read today. Medium for the `/context` façade's shape, because the schema comes from an archived page that the reference no longer serves (F3).

## Verdict

- **ADR-076** (Proposed) records Q-44 and amends ten accepted ADRs, each by one `Amended by` line: ADR-013, -035, -037, -038, -039, -042, -043, -044, -047 and -066. Its items:
  - **(a) compat parity on syndicated copies.** The collapse still runs before rank assignment. After the rerank, `compat` emits each key's cross-host members as separate results (at most 5 per key). `extended` keeps `alternates[]`. INV-116 and REQ-H3-08 become profile-dependent.
  - **the zero-priced empty Search** is ratified. The insufficient-evidence Answer rule is unchanged but re-grounded.
  - **Exa's highlight shape and the legacy `type` prices** move from operator candidates to ratified text.
  - **the Answer defaults that X8 revised.** ADR-047 item 3's citation and schema-limit text now matches REQ-X8-2 and REQ-X8-3, and REQ-X8-2 drops its PROPOSED label.
  - **X8's four other applied corrections** are carried into ADR text.
  - **a precedence rule** says when observed behaviour may enter `compat`. This is Q-44's parity reading, written into ADR-042.
  - **Q-44(b)–(e)** are recorded by reference, with no text change.
- **`/context`** (Q-45(g), Q-20). On 2026-11-30 at 21:23Z, the reference's deprecations page still lists `POST /context` as "Deprecated". It says "Deprecated APIs remain available unless otherwise noted", and only the Research API is listed as removed. **Ruling: compat serves `/context` deprecated-compatible, like Find Similar.** It is a thin C1 façade over the code-context recipe, in the last documented shape. ADR-076 amends ADR-039, SC-039, REQ-B1-49 and REQ-I5-01, and Appendix F's two rows are corrected.
- **Labels.** 13 anchors carry a Q-44 item as PROPOSED, "pending", "operator candidate" or a stale `Proposed` ADR status. Each has replacement text in §4.
- **Q-45(h) and the tooling.**
  - The §0.3 row 4 rewording is in D9.
  - Size targets are raised for Appendices C, D, E and H and for the whole-spec total, from sizes measured today (F5).
  - The homonym lint is re-scoped to prose outside REQ definitions. A prototype puts its starting baseline at ≈ 370 occurrences (F6).
- **No REQ-X12-n is emitted.** Every ruling amends an existing REQ through ADR-076.

## 1. Method

- **Rulings.** I read Q-5, Q-20, Q-33, Q-37, Q-38, Q-43, Q-44 and Q-45 in `docs/research-ledger.md`, and the X12 row.
- **Evidence and texts.** I read row X8's note and the amended ADRs, by item, with grep and sed.
- **Labels.** I grepped `docs/spec_src/*.md` for `PROPOSED`, `pending a ruling`, `CF-X8`, `OQ-121`, `CF-245` and `CF-246` (219 hits). I widened the search to "operator candidate", "pending the operator", "deferred to G3", ADR status wording and the Q-44(b)–(d) topics, and classified every hit (§4).
- **`/context`.** Documentation only: no API key, no API call. I fetched these pages with `curl` (UTC stamps at fetch):
  - `https://exa.ai/docs/llms.txt`, `.../reference/deprecations.md`, `.../changelog.md`, `.../search/data/code.md`, `.../exa-spec.yaml` and `.../admin/pricing.md`;
  - the redirect headers of `.../reference/context.md` and `.../reference/context`;
  - two Wayback Machine captures of the old reference page, found through `archive.org/wayback/available`.
- **Sizes and lint.** I ran `python3 docs/spec_src/tools/check_spec.py`, which is read-only, at 2026-11-30T21:26:36Z. A scratch prototype of the scoped homonym lint was run outside the repo and is not committed.

## 2. ADR-076 summary

| Item | Q-44 basis | ADR text amended (old → new, short form) | Spec state today |
|---|---|---|---|
| 1 Syndicated copies | (a); CF-246, OQ-121, DI-499 | ADR-035 item 5: "collapsed by default" → collapse before rank (unchanged); `compat` expands each `cluster_id` key's members (≤ 5) after the rerank; `extended` keeps `alternates[]`. Item 8 (INV-116) becomes per profile. Consequences and revisit trigger 1 updated | §IX.3.7 DD-3 and §V.3.7.2 say "PROPOSED, pending"; §I.7 row says "operator candidate" |
| 2 Empty Search; Answer billing | (e); CF-245, DI-501, OQ-262 | ADR-047 item 1: drop the premise "an empty Search bills the same way"; keep the rule on the ground that a synthesis call was made. Empty gate stays zero-priced, now the analogue of rule (vii) | §I.3.3 rule (vii) "PROPOSED, pending" |
| 3 Highlight shape | (e); OQ-257, DI-502 | ADR-037 item 5: "score order, best first, in both profiles" → select by score; emit in document order as one string joined by `"\n\n...\n\n"` in `compat`; scored excerpts in `extended` | already in §I.6.2, §IX.5.6 step 3 |
| 4 Legacy `type` price | (e); DI-503 | ADR-038 item 5: "alias to `auto` … a declared divergence" → `lite` compute, full parameter set, `instant` / `lite` price row, no `score` (a design choice; Q-51, ADR-081) | already in §I.2, §I.6.1, §I.7 |
| 5 Answer defaults | (e) plus parity | ADR-047 item 3: "no inline markers; ≤ 25 properties, ≤ 3 levels" → `[n]` markers (REQ-X8-2); no fixed size limit, with a token budget and a typed 400 (REQ-X8-3) | REQ-X8-2 "MUST, PROPOSED" |
| 6 X8 applied corrections | ratified with the W5b patch | ADR-013 item 8 (`HostCanonPolicy@v2`); ADR-037 item 7 (collapsed UI in every verbosity); ADR-043 item 3 (`canceledReason: null` for failure and revocation); ADR-044 item 9 (compat emits the three event types) | already applied (the W5b patch) |
| 7 Precedence | Q-44 parity reading | ADR-042 item 1: observed-undocumented "only as `extended`" → enters `compat` when a dated REQ-X8-1 probe contradicts a recorded divergence with no safety or correctness reason. Item 3 adds `/context` to the core envelope routes | §I.2 precedence paragraph still says "only as `extended`" |
| 8 `/context` | Q-45(g), parity | ADR-039 Consequences: "no new endpoint" → a deprecated-compatible façade over the same recipe. SC-039, REQ-B1-49 and REQ-I5-01 amended. CT-055 drops `/context`; CT-285 gains the façade | §I.6.8 and REQ-B1-49: 410 |
| 9 Q-44(b)–(e) | (b)–(e) | none (by reference: ADR-074 item 6, ADR-064, REQ-K3-12, §XII.3.7.4, ADR-075, `65_X6` D4) | no change |
| 10 Tooling | Q-45(h); O4-separation-11 | ADR-066 item 3(a): the lint covers prose outside REQ definitions (verbatim REQs exempt). REQ-X2-75 and REQ-X2-88 fixtures move to prose. Size targets; §0.3 row 4 | — |
| 11 Probes | REQ-X8-1 | names probes (since Q-51, run only with the reference provider's written permission; ADR-081) (i) syndication breadth, (ii) a zero-grounding Answer's cost, (iii) the marker map, (iv) `/context` liveness | — |
| 12 Labels | all | §4 below | — |

## 3. Findings and decisions

### F1 — The reference still documents `POST /context` as deprecated, not removed, and its changelog records no removal

**Claim:** The deprecations page lists `POST /context` under "Current deprecations" with status "Deprecated". It states that deprecated APIs remain available unless otherwise noted, and its "Removed" section names only the Research API.
**Status:** VERIFIED
**Evidence class:** E2 docs/API
**Evidence:**
- `https://exa.ai/docs/reference/deprecations.md`:
  - "Deprecated APIs remain available unless otherwise noted, but should not be used for new integrations. If a removal date is announced, it will be documented here and in the changelog."
  - table row: "`POST /context` | Deprecated | Use Search with highlights and assemble the context in your application."
  - "`POST /context` (Exa Code) is deprecated. Use `/search` with `contents.highlights` and assemble `results[]` into context in your application."
  - under "## Removed": "Requests to the retired Research API (`/research/*`) return HTTP 410."
  - No removal date is given for `/context`.
- `https://exa.ai/docs/changelog.md`:
  - The entries run from November 13, 2026 back. None names `/context`.
  - The April 1, 2026 "API Deprecation Notice" retires the `/research` endpoint, the `resolvedSearchType` and `highlightScores` fields and `startCrawlDate`/`endCrawlDate`, not `/context`.
- `https://exa.ai/docs/llms.txt` describes the deprecations page as covering "findSimilar, Context (Exa Code), and Research".
**Retrieved:** 2026-11-30T21:23:14Z (deprecations, changelog); 2026-11-30T21:23:05Z (llms.txt)
**Implication for the spec:** Under Q-44's parity reading and the brief's rule, compat serves `/context` deprecated-compatible (D6). The 410 also contradicted ADR-042 item 2, which reserves 410 for "a surface that Exa's as-of documentation lists as removed".
**Outline delta:** CONFIRMS `49_I5` F1 (00:30Z) and `03_A3` F29 (2026-11-29) at a later time; CONTRADICTS SC-039's and REQ-B1-49's 410 under Q-44; re-resolves CF-148.

### F2 — The reference no longer publishes a `/context` schema: the OpenAPI omits the path, and the reference URL redirects to the migration guide

**Claim:** The OpenAPI document, which the docs call the source of truth for schemas, has no `/context` path, while `/findSimilar` is present and marked deprecated. The old reference URLs redirect to the Code & Docs page.
**Status:** VERIFIED
**Evidence class:** E2 docs/API
**Evidence:**
- `https://exa.ai/docs/exa-spec.yaml` (412,952 bytes):
  - The `paths` include `/search`, `/contents`, `/answer` and `/findSimilar`, plus the monitors, agent, batches and `/v0/*` paths.
  - `/findSimilar` carries "Deprecated: prefer `/search` with a query describing the source", `x-exa-lifecycle: deprecated` and `deprecated: true`.
  - There is no `/context` path.
- The changelog page's agent header says: "The OpenAPI specs at https://exa.ai/docs/exa-spec.yaml and https://exa.ai/docs/team-management-spec.yaml are the source of truth for request and response schemas."
- `https://exa.ai/docs/reference/context.md` returns `HTTP/2 307`, `location: /docs/search/data/code.md`. `https://exa.ai/docs/reference/context` returns `HTTP/2 308`, `location: /docs/search/data/code`.
- `https://exa.ai/docs/search/data/code.md`, "## Migrating from the Context endpoint": "`POST /context` (Exa Code) is deprecated." The page tells callers to request `contents.highlights` from `/search` and assemble the passages themselves, on `lite` for cached content or `auto` for freshness controls, and to apply any `tokensNum` budget to the assembled context.
**Retrieved:** 2026-11-30T21:23:36Z (OpenAPI, code.md); 2026-11-30T21:23:42Z (redirect headers)
**Implication for the spec:** The façade cannot be generated from the pinned OpenAPI. Its shape is pinned to the last documented reference page (F3) and is listed on §I.7 as a compatible row. The redirect is consistent with deprecation. A removal would appear on the deprecations page (F1).
**Outline delta:** CONFIRMS `03_A3` F29 ("absent from the OpenAPI spec") and `49_I5` F1 (reference page serves code.md).

### F3 — The last documented `/context` schema (reference page as archived on 2026-09-04)

**Claim:** The archived reference page documents the request `{query, tokensNum}` and the response `{requestId, query, response, resultsCount, costDollars, searchTime, outputTokens}`.
**Status:** VERIFIED as an archived E2 page. This is a dated capture, not the live document.
**Evidence class:** E2 docs/API (archived)
**Evidence:**
- `http://web.archive.org/web/20260904105442/https://exa.ai/docs/reference/context` (capture 2026-09-04T10:54:42Z), page "Context (Exa Code)":
  - "The Context API (also called Exa Code) is a powerful tool for coding agents that need fast, efficient web context."
  - Parameters: `query` (required string, 1–2,000 characters) and `tokensNum` (optional, string or integer, default `"dynamic"`, which lets the service choose the length; otherwise 50–100,000 tokens). The page suggests 5,000 tokens for most queries and 10,000 "when 5k doesn't provide enough context".
  - Response Format: `{"requestId", "query", "response": "// Formatted code snippets and contextual examples …", "resultsCount", "costDollars": {"total", "search": {"neural"}}, "searchTime", "outputTokens"}`.
  - The example `response` is Markdown: `## <title>`, a URL line, then fenced code.
- An earlier capture, `http://web.archive.org/web/20251231030657/https://docs.exa.ai/reference/context` (2025-12-31), shows the same `curl -X POST 'https://api.exa.ai/context'` example with `query` and `tokensNum: 5000`.
**Retrieved:** 2026-11-30T21:24:33Z (2026-09-04 capture); 2026-11-30T21:24:32Z (2025-12-31 capture); availability lookups 2026-11-30T21:24:22Z
**Implication for the spec:** These are the request and response shapes that REQ-I5-01 now pins (D6). Two items are PROPOSED: the `"dynamic"` cap, from the page's own guidance, and the price, because the example's `costDollars` figures are illustrative and the live pricing page has no row (F4).
**Outline delta:** EXTENDS `49_I5` F1 (which had no schema) and `09_A8` (the MCP tool `get_code_context_exa`, deprecated and off).

### F4 — The pricing page has no `/context` row, prices `/answer` per request with no stated exemption, and keeps the legacy types at their rows

**Claim:** `/answer` is "$5 / 1k requests". `/search` (`instant`) and (`lite`) are "$4 / 1k requests", and (`auto`, `fast`) "$7 / 1k requests". "`instant` and `fast` are legacy search types and keep these prices." No row names `/context`, `/findSimilar` or `neural`.
**Status:** VERIFIED
**Evidence class:** E2 docs/API
**Evidence:** `https://exa.ai/docs/admin/pricing.md`, "## Search, Contents, Answer, and Monitors" table and the note under it.
**Retrieved:** 2026-11-30T21:24:52Z
**Implication for the spec:**
- The insufficient-evidence Answer rule (ADR-047 item 1) is neither contradicted nor confirmed. The page says nothing about degenerate requests, and rule (vii) zero-prices an empty Search anyway (a design choice under Q-44(e)), so the price row is not evidence that every request bills. Probe (ii) of ADR-076 item 11 settles it.
- The legacy-type price (ADR-076 item 4) stands.
- `/context` is priced by configuration, as one `lite` request.
**Outline delta:** CONFIRMS ADR-076 item 4's reading of the price rows; EXTENDS `55_K4` F1.

### F5 — Measured sizes: four appendices and the total are outside the targets

**Claim:**
- `check_spec.py` reports Appendix C at 13.0 KB (target 6–12), D at 89.4 KB (40–70), E at 82.9 KB (1–25) and H at 83.1 KB (35–55).
- The whole spec is 2,777.7 KB (band 600–1,400).
- All 16 Parts are also outside their bands, at 1.1–2.8× their maxima.
**Status:** VERIFIED (measurement)
**Evidence class:** E5 our analysis (measurement)
**Evidence:** `python3 docs/spec_src/tools/check_spec.py`, run at 2026-11-30T21:26:36Z (KB = bytes / 1,000; 21 `[words]` warnings; "OK" otherwise). Targets: `docs/spec_src/tools/check_spec.py` `SIZE_TARGETS` and `TOTAL_KB`; `docs/spec_src/_plan/PLAN.md` §3 table and the build table (C 6–12, D 40–70, E 1–25, H 35–55).
**Retrieved:** 2026-11-30T21:26:36Z
**Implication for the spec:** D8 raises C, D, E, H and the total, as Q-45(h) asks. The Parts' bands are not in Q-45(h) and are returned as an open question.
**Outline delta:** EXTENDS Q-45(h) with the numbers.

### F6 — Scoping the homonym lint to prose outside REQ definitions leaves a baseline of ≈ 370 occurrences

**Claim:** A prototype of the scoped lint finds:
- **inside** REQ-definition lines, 219 bare homonyms. These would be exempt;
- **outside** them, 423 occurrences on 355 lines in Parts I–XV, outside reference-product notes, fenced code and inline code. By word: "window" 101, "attempt" 86, "lane" 85, "statement" 63, "projection" 55, "witness" 23, "verify" 10;
- 369 once "statement" takes the section-scoped defaults (Part VII → KE statement; §X.1 → synthesis statement).

**Status:** PARTIALLY VERIFIED. This is a heuristic prototype. Its `lane` rule (a registered lane id must follow) and the `witness` post-qualifiers are approximations.
**Evidence class:** E5 our analysis (measurement)
**Evidence:** the prototype reuses `check_spec.py`'s `HOMONYMS` table and quote rule. It adds post-qualifiers for `witness` (`voter`, `time`), pre-qualifiers `re-observation`, `delivery` and `source-level`, and a `lane` rule. It was run over `docs/spec_src/01_…15_*.md`. O4-separation-11 counted 139 REQ definitions with a bare homonym, by definition rather than by occurrence (`docs/design/63_O4_review/separation.md`).
**Retrieved:** 2026-11-30T21:28Z (prototype run)
**Implication for the spec:** The re-scoped lint cannot fail the build on day one. D10 makes it warn until the baseline reaches 0 and then fail (REQ-X2-75).
**Outline delta:** EXTENDS O4-separation-11 with the post-scope numbers.

### D1 — Syndicated copies in `compat`: expand after the rerank, at most 5 members per key (ADR-076 item 1)

**Decision:**
- **Order.** Filter and deny, then collapse by key, then rank assignment, then the rerank window on representatives. This is unchanged (ADR-035 items 1 and 3; INV-50; REQ-X2-49).
- **Expansion.** In `compat`, after the rerank cut and before the `numResults` cut, each result whose key is a `cluster_id` is followed by the key's other members:
  - only eligible, servable members seen in this execution, taken after the deny filter (the `alternates[]` set);
  - in member-level fused-score order;
  - at most 5 (PROPOSED);
  - each hydrated as its own result and counted in `numResults`.
- **`extended`** keeps one result per key, with `alternates[]` from C1.
- **What compat de-duplication still does.**
  - One item per `doc_key`: exact duplicates, that is URL variants of one `norm_url` (ADR-008 items 2–3).
  - Same-host variants (protocol, parameters, print views) are never indexed (REQ-D3-10; `23_D3` §7.4), so they never repeat.
  - One item per represented entity (REQ-H3-06; REQ-X1b-07).
  - `cluster_suspect` above 100 members (REQ-H3-24).

**Invariant:** INV-116 per profile. In `compat`, items that share a `cluster_id` are the expanded members of one key. In `extended`, none share one. In both, none share a `doc_key` or a represented entity. INV-50 is unchanged.
**Failure mode:** a story syndicated widely fills up to 6 of 10 `compat` slots. *Mitigation:* the 5-member cap; the K1 duplicate-ratio metric per profile (REQ-H3-21; drill H3-FD-2); probe (i).
**Options considered:** (a) disable collapse in `compat`; (b) expand and interleave by each member's own score, uncapped; (c) expand after the rerank, adjacent, capped (chosen); (d) keep the collapse as a declared divergence (row X8's recommendation).
**Why not the others:** (a) lets copies take rerank-window slots and dense ranks (`42_H3` F11). (b) has no rerank score to order by, because only the representative is reranked, and with no cap it floods the page. (d) is overruled by Q-44(a). The copies' order is ranking, which is not contract (ADR-035 item 7).

### D2 — Zero-priced empty Search ratified; the Answer rule stays on its synthesis ground (ADR-076 item 2)

**Decision:** Billing rule (vii) is ruled. ADR-047 item 1 drops "an empty Search bills the same way". It keeps "a delivered 200 for which a synthesis call was made" for `insufficient_evidence`. The empty-gate Answer stays zero-priced, now the Answer-side analogue of rule (vii). The reference's billing of a zero-grounding Answer is **unknown** (F4), and probe (ii) tests it.
**Invariant:** INV-6 (budget ownership) is unaffected. The billing rule itself is that a billed Answer line corresponds to a model call that was made and delivered.
**Failure mode:** if the reference zero-prices an `insufficient_evidence` Answer, our `compat` bills where it does not. *Detection:* probe (ii). *Remedy:* an amendment under ADR-042 item 1 as amended.
**Options considered:** bill every 200 Answer, matching the price row literally; zero-price every `insufficient_evidence` answer; keep ADR-047 item 1 with its new ground (chosen).
**Why not the others:** the price row is not a billing rule for degenerate requests (F4; rule (vii), Q-44(e)). Zero-pricing a delivered synthesis has no evidence behind it and gives up the cost of a model call.

### D3 — Highlight shape (ADR-076 item 3)

**Decision:** ratify the text the W5b patch already put in §I.6.2 and §IX.5.6 step 3. In `compat`, passages are selected by score, emitted in document order and joined into one string per result. `extended` may return scored excerpts. The only spec change is the citation (ADR-076 item 3).
**Invariant:** INV-11, per-result agreement of highlight text and contents, unchanged.
**Failure mode:** the reference changes its emission order. *Detection:* REQ-X8-1's gate re-runs.
**Options considered:** row X8's §Q candidate (4).
**Why not the others:** Q-44(e) took the working default.

### D4 — Legacy `type` values priced at the instant row (ADR-076 item 4)

**Decision:** ratify the text already in §I.2, §I.6.1 and §I.7. `neural`, `keyword` and `hybrid` run `lite` compute with the full parameter set, priced at the `instant` / `lite` row, with `LEGACY_VALUE` and no `score`. The only spec change is the citation (ADR-076 item 4).
**Invariant:** INV-117 and INV-120, no client-visible `score` on `auto` or the legacy types.
**Failure mode:** the reference re-prices or drops the legacy values. *Detection:* REQ-X8-1's gate re-runs; the pricing page (F4).
**Options considered:** row X8's §Q candidate (5).
**Why not the others:** Q-44(e) took the working default. `keyword` and `hybrid` follow `neural` by analogy (UNVERIFIED).

### D5 — Answer fidelity defaults follow X8 (ADR-076 item 5)

**Decision:** ADR-047 item 3's working defaults become REQ-X8-2 (`[n]` markers; cited then uncited sources) and REQ-X8-3 (no fixed size limit, a token budget, a typed 400, never truncated JSON). REQ-X8-2 drops "PROPOSED".
**Invariant:** INV-X8-a (INV-204): a structured Answer is schema-valid or an error.
**Failure mode:** the `[n]` → `citations[n-1]` mapping is wrong. *Detection:* probe (iii) (OQ-X8-3).
**Options considered:** return whatever the model emits on huge schemas, possibly a truncated `200` (row X8's §Q candidate 2); the typed 400 (chosen).
**Why not the others:** a truncated, invalid structured answer is a correctness failure. That is the reason the parity reading allows a divergence (ADR-076 item 7).

### D6 — `/context` is a deprecated-compatible façade over the code-context recipe (ADR-076 item 8)

**Decision:**
- **Placement.** `POST /context` is C1, `stage: S4`, alongside Find Similar (SC-016).
- **Request.** `query` (1–2,000 characters) and `tokensNum` (`"dynamic"` or an integer 50–100,000; default `"dynamic"`), per F3. Out-of-range values get a 400 naming the field, in the core envelope.
- **Execution.**
  - A QC-09 Search on `lite` compute (cached content, as the reference's own migration advice says) with `contents.highlights`.
  - Then CT-285's `assembleContext(results, {tokenBudget, tokenizer})` builds `response` in Markdown: per source, a `##` title, the URL, then the passages with code fenced.
  - An integer `tokensNum` bounds `outputTokens`, counted by the assembler's declared tokenizer.
  - `"dynamic"` stops at the `code@v` pack floor and is capped at 10,000 tokens (PROPOSED, F3).
- **Response.** `{requestId, query, response, resultsCount, costDollars: {total, search: {neural}}, searchTime, outputTokens}`, with `Deprecation: true` in `compat` and the RFC 9745 form in `extended` (CF-153).
- **Price.** One `lite` Search request, which is configuration. Rule (vii) applies to an empty retrieval.
- **Lifecycle.** REQ-X8-1 re-reads the deprecations page at each gate. If the reference moves `/context` to "Removed", the clone publishes `Sunset` at least 90 days out and then answers `410 ENDPOINT_REMOVED` (REQ-B1-30).
- `/research/*` keeps its 410 (REQ-B1-49 as amended).

**Invariant:** INV-18 (wire compatibility). The façade adds no field beyond F3's documented shape. INV-6 (budget ownership) holds because the façade meters as a Search.
**Failure mode:** the reference's live `/context` differs from the archived schema, or no longer answers. *Detection:* probe (iv), which needs the next key grant (OQ-X12-1). Until then, the shape is pinned to a dated E2 capture, and §I.7 lists it as compatible (C).
**Options considered:** (a) keep the 410 as a registered delta (CF-148, the old resolution); (b) serve the façade (chosen); (c) alias `/context` to `/search` and return Search-shaped results.
**Why not the others:** (a) contradicts Q-44's parity reading and ADR-042 item 2 (F1). (c) breaks every client that reads `response` as a string.

### D7 — The parity precedence rule (ADR-076 item 7)

**Decision:** Observed-but-undocumented behaviour enters `compat` only when all three hold:
- a dated REQ-X8-1 probe log records it;
- it contradicts a recorded divergence;
- no ADR states a safety or correctness reason to keep that divergence.

Otherwise it enters only as `extended`. Documentation still beats observation, and conformance still comes from the OpenAPI plus the §I.7 delta list.
**Invariant:** INV-18; a rule for the §I.7 delta list (every `compat` behaviour not in the OpenAPI has a row citing its probe).
**Failure mode:** chasing n = 1 observations into `compat`. *Mitigation:* the rule requires a dated probe, an existing divergence and no stated reason, and each adoption is an ADR item.
**Options considered:** leave ADR-042 item 1 as written and treat Q-44's items as exceptions; amend the rule (chosen).
**Why not the others:** five exceptions with no rule would leave §I.2 contradicting §I.7.

### D8 — Size targets (Q-45(h))

**Decision:** Re-baseline from F5, with headroom for round 2 (Appendix E round 2, worksheet v4 and the X9–X11 glossary intake):

| File | Old target KB | Measured KB (21:26:36Z) | New target KB | Basis |
|---|---|---|---|---|
| `92_appendix-C_research-index.md` | 6–12 | 13.0 | **10–20** | 5 new notes in W6 |
| `93_appendix-D_glossary.md` | 40–70 | 89.4 | **70–130** | glossary intake from X9–X11 |
| `94_appendix-E_review-dispositions.md` | 1–25 | 82.9 | **60–160** | round 1 ≈ 0.49 KB per finding (170 findings); round 2 adds a delta-only review |
| `97_appendix-H_capacity-worksheet.md` | 35–55 | 83.1 | **60–130** | worksheet v4 (X13) adds rows |
| whole spec (`TOTAL_KB`) | 600–1,400 | 2,777.7 | **2,000–3,600** | Q-43(d) keeps the full spec; round 2 adds SC-031 at full depth |

Edit both `PLAN.md` §3 (the table rows, the total row and the paragraph's "≈ 1.2 MB" planning figure, recorded as "re-baselined at W6, Q-45(h)") and the build table's size column for C, D, E and H. Edit `check_spec.py` `SIZE_TARGETS` (four entries), `TOTAL_KB`, and the comment above them ("planning total is ≈ 1.2 MB").
**Invariant:** `check_spec.py`'s comment "mirror PLAN.md §3 (change both)".
**Failure mode:** the targets lose meaning as a thinness check. *Mitigation:* O4 judges thinness against content, not size (PLAN.md §3), and the Parts' own bands are a separate open question.

### D9 — §0.3 row 4, reworded (Q-45(h))

**Decision:** Replace row 4's ruling cell with:

> The pattern drops the optional `(-[A-Za-z]+)` group, so the hyphenated cluster aliases (`X2-DIP-nn`, `X2-RC-nn`, `X2-fcc-nn`) can never match it. The unhyphenated aliases (`X2AS-nn`, `X2MM-nn`, `X2SR-nn`) **would** match if they carried the `REQ-` prefix. They are therefore never written with it: Appendix A §A.4 prints every alias without the prefix, and prose writes "was `X2AS-11`". A prefixed form (`REQ-X2AS-…`, `REQ-X2MM-…`, `REQ-X2SR-…`) is a defect that names no requirement. The pattern still matches every live and withdrawn id (§0.2).

Companion edit: §0.2's Aliases paragraph reads "because the pattern below matches the prefixed `X2AS` and `X2MM` forms". It should read "… the prefixed `X2AS`, `X2MM` and `X2SR` forms", agreeing with §A.4, which names all three. *Optional:* a `check_spec.py` check that fails on a prefixed alias outside code spans. Appendix E's quoted test string is in backticks, so it is exempt.
**Invariant:** §0.2's `req_id_pattern` is unchanged.
**Failure mode:** a writer copies a prefixed alias from a note. *Detection:* the optional check.

### D10 — The homonym lint covers prose outside REQ definitions (O4-separation-11; ADR-076 item 10)

**Decision:**
- **Scope.** Parts I–XV, which are normative per §0.1.2. The lint skips:
  - reference-product notes (from a `> **Reference product**` line to the end of the blockquote);
  - fenced and inline code;
  - REQ definition lines (`^\s*- \*\*REQ-…`), which are verbatim per §0.2.

  Sub-bullets under a definition (*Amended by*, *Subsumption*, *Ruled by*) are written by the spec writers and are linted.
- **Rules.**
  - The existing `HOMONYMS` pre-qualifiers.
  - `witness` passes with the pre-qualifiers `re-observation`, `delivery` or `source-level`, or the post-qualifiers `voter` or `time`.
  - `lane` passes when a registered lane id follows (§III.5 registry v2) or when `gateway` or `job` precedes it.
  - Section-scoped defaults are recorded in §0.1.9: Part VII "statement" = KE statement; §X.1 "statement" = synthesis statement.
- **Severity.** A warning under `--homonyms` until the count reaches 0. The lint then runs by default and fails, as REQ-X2-75 requires.
- **REQ amendments.**
  - REQ-X2-75: "*Amended by ADR-076 item 10:* the lint covers normative prose outside REQ definitions; a verbatim REQ definition is exempt. *Acceptance:* a fixture paragraph with a bare 'statement' outside Part VII and §X.1 fails; the same word inside a REQ definition passes."
  - REQ-X2-88: "*Amended by ADR-076 item 10:* the fixture is a normative paragraph, not a REQ."

**Invariant:** §0.2's verbatim rule. REQ text is never rewritten to satisfy the lint.
**Failure mode:** the baseline never falls, and the lint stays a warning forever. *Detection:* the count is reported per build. A rising count is an O6 review item.
**Options considered:** O4-separation-11's two options: scope the lint (chosen by the brief), or qualify REQ texts marked "*text qualified per ADR-066*".
**Why not the others:** qualifying REQ texts breaks the verbatim fold.

## 4. The labels Q-44 settles

The grep (§1) returned 219 hits. About 190 are the §0.1.3 mechanism label "PROPOSED (ours, E5)" on design values: lane targets, `D_max`, Δ, SLO rows, assumption rows. Q-44 does not touch these, and they stay. The anchors below mark a **Q-44 item** as PROPOSED or pending, or carry an ADR status that Q-44 or Q-45(d) settled. Line numbers are hints as of 2026-11-30T21:2xZ; the anchor governs.

| # | File · anchor (line) | Current text (quoted) | Replacement | Settled by |
|---|---|---|---|---|
| 1 | `01_I_charter.md` · §I.3.3 billing-rules paragraph (155) | "Rule (vii) is **PROPOSED, pending the operator's ruling**: it touches money … (O4-separation-6)." | "Rule (vii) is ruled by Q-44(e) (ADR-076 item 2)." The paragraph's last sentence also cites "ADR-047 item 1 as amended by ADR-076 item 2" | Q-44(e) |
| 2 | `01_I_charter.md` · §I.3.3, REQ-B1-09 sub-bullet (162) | "*Amended at row X8 (PROPOSED; operator candidate, pending a §Q ruling, O4-separation-6):*" | "*Amended at row X8 (ruled by Q-44(e); ADR-076 item 2):*" | Q-44(e) |
| 3 | `01_I_charter.md` · §I.7 Search "syndicated near-duplicates" row (722) | "collapsed by default, copies in `extended` `alternates[]` (C1); *[observation omitted, Q-51]* (§IX.3.7 DD-3); an operator candidate (O4-separation-6) \| C \| C0" | "`compat`: cross-host copies are separate results, each key's members (≤ 5) following its representative after the rerank (Q-44(a); ADR-076 item 1); `extended`: one result per key, copies in `alternates[]` (C1); never two items with one `doc_key`; same-host variants never repeat \| C \| C0" | Q-44(a) |
| 4 | `05_V_processing.md` · §V.3.7.2, "Why keep secondaries" bullet (878) | "… so this collapse is relabelled a declared compatible divergence, with `alternates[]` exposing the copies (§IX.3.7). Whether collapse stays the default, or the default switches to Exa's separate results for compatibility parity, is an open operator decision (OQ-121, DI-499; CF-X8-3, routed to the operator at row X8). Collapse is PROPOSED until it is ruled, and the decision is deferred to G3 (O4-separation-6)." | "… and `compat` returns the copies separately (Q-44(a); ADR-076 item 1; CF-246 resolved). Collapse still runs after the hard filters and before rank assignment. In `compat` the key's other eligible members are emitted after the rerank as separate results (≤ 5); `extended` keeps one result per key with `alternates[]` (§IX.3.7 DD-3)." | Q-44(a) |
| 5 | `09_IX_retrieval-serving.md` · §IX.3.7 DD-3 (729) | "The default collapse of syndicated near-duplicates is a declared compatible divergence, … (the choice is an operator candidate, OQ-121)." and "Whether collapse is the *default* for `compat` is not settled: it is PROPOSED, pending the operator's ruling on CF-X8-3 (…), and switches to "copies returned by default" if the operator rules compat parity (Appendix E, O4-separation-6)." | "Emission is per profile (Q-44(a); ADR-076 item 1; CF-246 resolved). In `compat`, after the rerank cut and before the `numResults` cut, a `cluster_id` key's other eligible, servable members seen in this execution (the `alternates[]` set; ≤ 5, PROPOSED) follow the representative as separate results in member-level fused-score order. In `extended` the key stays one result, with `alternates[]` from C1." Keep "*Chose* collapse-before-rank … one normative order (ADR-035 item 1)." | Q-44(a) |
| 6 | `10_X_agentic-products.md` · §X.1.2, REQ-X8-2 (74) | "**REQ-X8-2 (MUST, PROPOSED)**" | "**REQ-X8-2 (MUST)**", plus the sub-bullet "*Ruled by Q-44 (parity reading; ADR-076 item 5). The `[n]` → `citations[n-1]` mapping is confirmed by probe (iii) of ADR-076 item 11 (OQ-X8-3).*" | Q-44(e) and parity |
| 7 | `10_X_agentic-products.md` · §X.1.2, REQ-I1-26's trailing marker (73) | "*Amended at row X8 (REQ-X8-2, PROPOSED)*" | "*Amended at row X8 (REQ-X8-2; ADR-076 item 5)*" | as 6 |
| 8 | `90_appendix-A_req-index.md` · §A.2, REQ-X8-2 row (1176) | "MUST, PROPOSED" | "MUST" (regenerate with `gen_appendices.py`; do not hand-edit) | as 6 |
| 9 | `00_front-matter.md` · gate-status bullet (17) | "ADR-001 … ADR-075 move from `Proposed` to `Accepted` once X6 and X7 have amended the affected ones (Q-43(e))" | "ADR-001 … ADR-073 are Accepted (Q-43(e); Q-45(d)), and ADR-074 and ADR-075 were accepted at the review gate (Q-44, 2026-11-30). Round 2's ADRs (ADR-076 onward) are Proposed." Add "The review gate passed (Q-44)." | Q-44; Q-45(d) |
| 10 | `00_front-matter.md` · §0.3 opening list (322–324) | "§B.1: the operator decisions Q-1 … Q-43;" · "§B.3: ADR-001 … ADR-075, all still `Proposed`. Q-43(e) moves them to `Accepted` once ledger rows X6 and X7 close; … (O4-coverage-9);" | "§B.1: the operator decisions Q-1 … Q-45;" · "§B.3: ADR-001 … ADR-076 and the other round-2 ADRs. ADR-001 … ADR-075 are Accepted (Q-43(e), Q-45(d), Q-44); ADR-076 onward are Proposed;" | Q-44; Q-45(d) |
| 11 | `03_III_architecture.md` · §III.14.1 "Ids and statuses" (944) | "G2 ratified the set with the ADRs (Q-43(e)), which stay `Proposed` until rows X6 and X7 close (§0.3)" | "G2 ratified the set with the ADRs (Q-43(e)), which are Accepted (Q-45(d); ADR-074 and ADR-075 at the review gate, Q-44)" | Q-44; Q-45(d) |
| 12 | `91_appendix-B_decisions.md` · ADR-074 and ADR-075 rows (155–156) | "Proposed; amended by ADR-075" · "Proposed" | regenerate: the index now reads "Accepted (review gate, Q-44, 2026-11-30; open defaults ruled)", and an ADR-076 row and Q-44 and Q-45 in §B.1 appear | Q-44 |
| 13 | `94_appendix-E_review-dispositions.md` · rows 32 (O4-coverage-13: deferred, "q-candidate for G3"), 66 (O4-separation-6: deferred), 71 (O4-separation-11: deferred), 134 (O5-hybrid-22: done in round 1 as an adapt that kept the 410) | deferred; or done on the superseded basis | Appendix E round 2 (O6REV) records a round-2 action for each. O4-coverage-13 and O4-separation-6 are done by Q-44 (ADR-076 items 1, 2 and 9). O4-separation-11 is done by ADR-076 item 10 (D10). O5-hybrid-22 is re-opened under Q-45(g) and done by ADR-076 item 8 (D6: the 410 is retired) | Q-44; Q-45(g), (h) |

**Checked and not Q-44's** (left as they are):
- `07_VII_knowledge-engine.md` §VII.1 sensitivity values and `12_XII_cross-cutting.md` §XII.3.7.4 already state Q-44(c)'s outcome ("Sex and gender are not on the list … stays evaluable"), with no pending label.
- `14_XIV_technology.md` §XIV.5 states H2's default and REQ-X6-09's Bigtable measurement with no pending label. Q-44(d) confirms them.
- These carry older q-candidates (G1/G2 or `29_F1`/`31_F3`/`32_F4`), not Q-44 items: REQ-G2-21 and the §VIII.2 licence row (OQ-321, ADR-020), REQ-F1-23, REQ-F3-08, REQ-F3-31 and REQ-F4-22.
- `11_XI_platform-shell.md` §XI.4's C3 row ("SC-031; depth pending the operator") belongs to Q-33 and Q-45(f), and row X9 owns it.

## Spec allocation

**REQs emitted.** None. Every ruling amends an existing REQ by ADR-076.

| REQ id | home anchor (§) | Part file |
|---|---|---|
| — (no REQ-X12-n) | — | — |

**Spec-impact table** (tasks 1–4; the patch applies these; §4 holds the exact label replacements).

| Part file | anchor | change |
|---|---|---|
| `docs/spec_src/09_IX_retrieval-serving.md` | §IX.3.7 DD-3 | §4 row 5: the per-profile emission rule (ADR-076 item 1; D1) |
| `docs/spec_src/09_IX_retrieval-serving.md` | §IX.3.7 failure-drill table, row H3-FD-2 | expected behaviour: "`compat`: the representative, then ≤ 5 expanded members; `extended`: one result plus `alternates[]`"; metric: the duplicate ratio per profile (`compat` against the reference baseline; `extended` = 0) |
| `docs/spec_src/09_IX_retrieval-serving.md` | §IX.3, REQ-H3-08 | add "*Amended by ADR-076 item 1 (Q-44(a)):* no response contains two items with the same `doc_key` or represented entity. In `extended`, none share a `cluster_id`. In `compat`, items that share one are the expanded members (≤ 5) of one key. *Acceptance:* the 10⁵-replay invariant check per profile; a syndicated-pair fixture returns both copies in `compat` and one copy plus `alternates[]` in `extended`." |
| `docs/spec_src/09_IX_retrieval-serving.md` | §IX.5.6 step 3 | the citation reads "(ADR-037 item 5 as amended by ADR-076 item 3)"; no other change |
| `docs/spec_src/03_III_architecture.md` | §III.14.3 row 116 | "One result per key (per profile: `compat` expands cross-host members after the rerank, ADR-076 item 1)"; verdict "holds with ADR 008, 027, 035, 076" |
| `docs/spec_src/03_III_architecture.md` | §III.14.1 "Ids and statuses" | §4 row 11 |
| `docs/spec_src/03_III_architecture.md` | §III.15 contracts map, CT-055 and CT-285 | CT-055 "Removed endpoints (`/research/*`; 410 `ENDPOINT_REMOVED`)"; CT-285 "Code-context recipe + SDK helper; the deprecated `POST /context` façade (C1)", consumers "J2, clients", ADR column adds 076 |
| `docs/spec_src/05_V_processing.md` | §V.3.7.2 "Why keep secondaries" | §4 row 4 |
| `docs/spec_src/01_I_charter.md` | §I.2, "Clone target and precedence" | after "…and then only as `extended`", insert: "It enters `compat` when a dated probe log (REQ-X8-1) records it, it contradicts a recorded divergence, and no ADR states a safety or correctness reason to keep that divergence (Q-44; ADR-042 item 1 as amended by ADR-076 item 7)." In "a surface the as-of documentation lists as removed answers `410`", add "(`/research/*`; `/context` is deprecated, not removed, §I.6.8)" |
| `docs/spec_src/01_I_charter.md` | §I.2 lifecycle table, row "`/research/*`; `/context`" | split into "`/research/*` \| omitted: `410 ENDPOINT_REMOVED` → Agent \| NG" and "`/context` \| deprecated-compatible façade (`Deprecation`), → Search with highlights (§I.6.8) \| C1" |
| `docs/spec_src/01_I_charter.md` | §I.2 rows for `type: neural`/`keyword`/`hybrid`; §I.6.1 legacy row; §I.7 legacy row | add the citation "ADR-038 item 5 as amended by ADR-076 item 4"; no text change |
| `docs/spec_src/01_I_charter.md` | §I.3.1 envelope table | the core-envelope route list adds `/context` (ADR-042 item 3 as amended) |
| `docs/spec_src/01_I_charter.md` | §I.3.3 | §4 rows 1–2 |
| `docs/spec_src/01_I_charter.md` | §I.6.2 `highlights` | the citation reads "(ADR-076 item 3)" |
| `docs/spec_src/01_I_charter.md` | §I.6.4 billing sentence | "(ADR-047 item 1 as amended by ADR-076 item 2)" |
| `docs/spec_src/01_I_charter.md` | §I.6.8 | replace "**Omitted as an endpoint.** `POST /context` returns `410 ENDPOINT_REMOVED` naming the replacement: …" with "**Deprecated-compatible.** `POST /context` (C1; ADR-076 item 8) is served as the reference last documented it (archived 2026-09-04, `72_X12` F3): request `query` (1–2,000 characters) and `tokensNum` (`"dynamic"` or 50–100,000); response `{requestId, query, response, resultsCount, costDollars, searchTime, outputTokens}`, with `Deprecation: true`. It runs the code-context recipe server-side: a QC-09 `lite` Search with highlights, assembled by CT-285 within `tokensNum` (`"dynamic"` capped at 10,000 tokens, PROPOSED), priced as one `lite` request. The reference documents it as deprecated and still available (`72_X12` F1). If it is removed, the clone publishes `Sunset` and then answers 410 (REQ-B1-30)." Keep the query-class, corpus and recipe sentences. `/research/*` keeps its 410 |
| `docs/spec_src/01_I_charter.md` | §I.6.8, REQ-B1-49 | add "*Amended by ADR-076 item 8:* `/research/*` returns `410 ENDPOINT_REMOVED` naming the Agent API, and the code-context recipe is documented. `/context` is served deprecated-compatible (REQ-I5-01 as amended). *Acceptance:* a 410 test for `/research/*`." |
| `docs/spec_src/01_I_charter.md` | §I.7, Shell row "`/context`; keyless payments; …" | remove `/context` from it, and add the row "Code context \| `POST /context` (deprecated) \| served deprecated-compatible with `Deprecation`: a façade over the code-context recipe in the last documented shape (§I.6.8; ADR-076 item 8; `72_X12` F1–F3) \| C \| C1" |
| `docs/spec_src/01_I_charter.md` | §I.7 Search duplicates row | §4 row 3 |
| `docs/spec_src/01_I_charter.md` | §I.8, SC-039 bullet and C1 table row | the bullet becomes "**SC-039** `/research/*` and `/context`: the reference removed `/research/*` (410 here) and deprecates `/context`, which it documents as still available (`72_X12` F1). The clone serves `/context` deprecated-compatible at C1 (thin, S4; ADR-076 item 8)." The C1 row "SC-016" gains "· SC-039 (`/context` half)" |
| `docs/spec_src/10_X_agentic-products.md` | §X.1.2 | §4 rows 6–7 |
| `docs/spec_src/10_X_agentic-products.md` | §X.5 in-scope bullet | "…plus a documented client recipe; no endpoint (`/context` returns 410)" → "…plus a documented client recipe, and the deprecated `POST /context` as a thin façade over the same recipe (ADR-076 item 8)" |
| `docs/spec_src/10_X_agentic-products.md` | §X.5, REQ-I5-01 | add "*Amended by ADR-076 item 8:* `POST /context` is served deprecated-compatible (`Deprecation: true`) as a façade over the QC-09 recipe and CT-285's assembler, in the shape of `72_X12` F3. *Acceptance:* a shape test against the archived example; a budget test (`outputTokens` ≤ `tokensNum`); a zero-result test (`costDollars.total = 0`)" |
| `docs/spec_src/10_X_agentic-products.md` | §X.5 trade-off row "A query class over Search plus a recipe; `/context` 410 (chosen)" | "A query class over Search plus a recipe; `/context` as a deprecated-compatible façade (chosen) \| matches the documented lifecycle (deprecated, available) \| — \| ADR-039, ADR-076" |
| `docs/spec_src/10_X_agentic-products.md` | §X.5 reference-product note (non-normative) | the DOCUMENTED line adds "still listed as deprecated, not removed (re-checked 2026-11-30T21:23Z)" |
| `docs/spec_src/00_front-matter.md` | gate-status bullet; §0.3 opening list | §4 rows 9–10 |
| `docs/spec_src/00_front-matter.md` | §0.3 row 4; §0.2 Aliases paragraph | D9 |
| `docs/spec_src/00_front-matter.md` | §0.1.9 | add the section-scoped defaults (Part VII "statement" = KE statement; §X.1 = synthesis statement), and the REQ-X2-75 and REQ-X2-88 amendment bullets (D10) |
| `docs/spec_src/95_appendix-F_exa-crosswalk.md` | §F.2 Part I row (dated 2026-04-01) | "What Exa states": "…`/context` deprecated, replaced by a Search-with-highlights recipe, and documented as still available ('Deprecated APIs remain available unless otherwise noted'; re-checked 2026-11-30, `72_X12` F1); its schema is no longer in the OpenAPI (F2)". "Our design": "Find Similar and `/context` kept deprecated-compatible; `/research/*` answers `410 ENDPOINT_REMOVED` (REQ-B1-49; §I.2; §I.6.3; §I.6.8; ADR-076 item 8)". "Relation": "same shape" |
| `docs/spec_src/95_appendix-F_exa-crosswalk.md` | §F.3 lifecycle row "`livecrawl`; `/context`; Find Similar" | "Find Similar and `/context` served deprecated-compatible (§I.6.3, §I.6.8); the reference lists `/context` as deprecated and still available (re-checked 2026-11-30, `72_X12` F1)" |
| `docs/spec_src/90_…`, `91_…`, `92_…`, `93_…`, `94_…` | generated appendices | regenerate after the patch (A: REQ-X8-2 level; B: ADR statuses and the ADR-076 row, Q-44 and Q-45; D: the "Exa Code" row from the glossary delta). Appendix E round 2 per §4 row 13 |
| `docs/spec_src/_plan/PLAN.md` | §3 size table and paragraph; the appendix build table | D8 |
| `docs/spec_src/tools/check_spec.py` | `SIZE_TARGETS`, `TOTAL_KB`, their comment | D8 |
| `docs/spec_src/tools/check_spec.py` | the homonyms check (`--homonyms`) | D10: iterate prose lines outside REQ definitions, reference-product notes and code (not `rec["defs"]`); add the `witness` and `lane` rules and the section-scoped defaults; warn until 0, then fail by default; report the count. *Optional:* the prefixed-alias check (D9) |

## Open questions

- **OQ-X12-1. Does the reference's live `/context` still answer, and in F3's shape?** The documents say yes (F1), but the schema is archived (F3). *Hedge:* serve the façade in F3's shape, marked C on §I.7. *§Q candidate:* include probe (iv), one `POST /context` call, in the next REQ-X8-1 key grant (since Q-51, only with the reference provider's written permission; ADR-081).
- **OQ-X12-2. How many syndicated copies does the reference return for a widely syndicated story?** It is undocumented. *Hedge:* the cap of 5 (D1). Probe (i).
- **OQ-X12-3. How does the reference bill an Answer whose retrieval finds nothing?** *Hedge:* ADR-047 item 1 as amended (D2). Probe (ii).
- **The parity reading beyond Q-44's items.** Q-44 tells O6 to prefer parity wherever documented reference behaviour and a recorded divergence disagree. X12 applied it to the Q-44 items and to `/context` only. Other §I.7 rows that record a divergence against observed reference behaviour are not swept here. An example is Find Similar's source-cluster exclusion (ADR-035 item 7; OQ-248), where the ADR's reason is product quality, not safety or correctness. *Coordinator candidate:* a one-pass sweep of §I.7's C and X rows in the O6 review.
- **The Parts' size bands.** All 16 Parts are 1.1–2.8× over their bands (F5), and Q-45(h) raises only the appendices. *Hedge:* leave the warnings. *Coordinator candidate:* re-baseline each Part to its measured size ±25%, so that the warnings flag change rather than history.
- **The `/context` price.** It is priced as one `lite` request (PROPOSED). The archived example's `costDollars.total` of 1 reads as illustrative, and the live pricing page has no row (F4). Prices are configuration, so this does not block.

## Spec requirements emitted

None. ADR-076 amends existing requirements, and the spec-impact table gives each amended text:
- REQ-H3-08 (MUST): per-profile result keys (D1);
- REQ-B1-09 (MUST): rule (vii) ruled (D2);
- REQ-B1-49 (MUST): `/research/*` only (D6);
- REQ-I5-01 (MUST): the `/context` façade (D6);
- REQ-X8-2: the level label becomes MUST (D5);
- REQ-X2-75 and REQ-X2-88 (SHOULD): lint scope and fixtures (D10);
- REQ-X8-1 (MUST): its suite gains probes (i)–(iv), which ADR-076 item 11 names under the REQ's own "any probe a later ADR names" clause (since Q-51, run only with the reference provider's written permission; ADR-081).

## Register deltas

- **Sources** (all E2 unless noted; retrieved 2026-11-30):
  - S-X12-1 · Exa docs index `llms.txt` · docs · exa.ai · E2 · undated · 2026-11-30T21:23:05Z · https://exa.ai/docs/llms.txt · read
  - S-X12-2 · API Deprecations · docs · exa.ai · E2 · undated · 2026-11-30T21:23:14Z · https://exa.ai/docs/reference/deprecations.md · read
  - S-X12-3 · Changelog (entries 2026-11-13 … 2025) · docs · exa.ai · E2 · rolling · 2026-11-30T21:23:14Z · https://exa.ai/docs/changelog.md · read
  - S-X12-4 · Code & Docs ("Migrating from the Context endpoint") · docs · exa.ai · E2 · undated · 2026-11-30T21:23:36Z · https://exa.ai/docs/search/data/code.md · read (re-read of S-677)
  - S-X12-5 · OpenAPI spec (`paths`) · docs · exa.ai · E2 · undated · 2026-11-30T21:23:36Z · https://exa.ai/docs/exa-spec.yaml · read (path list, `/findSimilar` lifecycle; no `/context`)
  - S-X12-6 · old `/context` reference URLs (redirect headers: 307 and 308 → Code & Docs) · docs · exa.ai · E2 · — · 2026-11-30T21:23:42Z · https://exa.ai/docs/reference/context.md, https://exa.ai/docs/reference/context · read (headers)
  - S-X12-7 · "Context (Exa Code)" reference page, Wayback capture 2026-09-04T10:54:42Z · archived docs · exa.ai via web.archive.org · E2 (archived) · 2026-09-04 · 2026-11-30T21:24:33Z · http://web.archive.org/web/20260904105442/https://exa.ai/docs/reference/context · read
  - S-X12-8 · "Context (Exa Code)" reference page, Wayback capture 2025-12-31T03:06:57Z · archived docs · docs.exa.ai via web.archive.org · E2 (archived) · 2025-12-31 · 2026-11-30T21:24:32Z · http://web.archive.org/web/20251231030657/https://docs.exa.ai/reference/context · read (example request only)
  - S-X12-9 · Pricing · docs · exa.ai · E2 · undated · 2026-11-30T21:24:52Z · https://exa.ai/docs/admin/pricing.md · read
  - S-X12-10 · spec size and lint measurements (`check_spec.py`; scoped-lint prototype) · dataset · repo · E5 · 2026-11-30 · 2026-11-30T21:26:36Z · `docs/spec_src/tools/check_spec.py` · read
- **Claims:**
  - CL-X12-1 · The reference lists `POST /context` as "Deprecated" under current deprecations and states "Deprecated APIs remain available unless otherwise noted". Only the Research API is listed as removed (HTTP 410), and no removal date is given for `/context` · E2 · code context / lifecycle · 2026-11-30 · VERIFIED · S-X12-2
  - CL-X12-2 · The reference's changelog has no `/context` entry. Its 2026-04-01 notice retires `/research` and some fields, not `/context` · E2 · lifecycle · 2026-11-30 · VERIFIED · S-X12-3
  - CL-X12-3 · The reference's OpenAPI has no `/context` path, while `/findSimilar` is present with `deprecated: true`. The docs call the OpenAPI the source of truth for schemas · E2 · contracts · 2026-11-30 · VERIFIED · S-X12-5, S-X12-3
  - CL-X12-4 · The old `/context` reference URLs redirect (307 and 308) to the Code & Docs migration page · E2 · docs · 2026-11-30 · VERIFIED · S-X12-6, S-X12-4
  - CL-X12-5 · The last documented `/context` schema (2026-09-04): request `query` (1–2,000 characters) and `tokensNum` (`"dynamic"` default or 50–100,000); response `{requestId, query, response, resultsCount, costDollars{total, search{neural}}, searchTime, outputTokens}` · E2 (archived) · code context · 2026-09-04 · VERIFIED (archived) · S-X12-7, S-X12-8
  - CL-X12-6 · The reference prices `/answer` at $5 per 10³ requests with no stated exemption, lists no `/context` row, and keeps `instant` and `fast` at their rows as legacy types · E2 · billing · 2026-11-30 · VERIFIED · S-X12-9
- **Conflicts:**
  - CF-245 → **resolved** (Q-44(e); ADR-076 item 2): rule (vii) added; ADR-047 item 1 re-grounded on the synthesis call.
  - CF-246 → **resolved** (Q-44(a); ADR-076 item 1): `compat` returns cross-host copies separately, expanded after the rerank (≤ 5 per key); `extended` collapses with `alternates[]`.
  - CF-148 → **re-resolved** (Q-44 parity reading; ADR-076 item 8): `/context` is served deprecated-compatible, and the 410 is retired.
- **Open questions:**
  - OQ-121 → **ruled** (Q-44(a); ADR-076 item 1).
  - OQ-027 → **closed** (design ruled by Q-44(a)).
  - OQ-257 → **ruled** (Q-44(e); ADR-076 item 3).
  - OQ-262 → **ruled** (ADR-047 item 1 as amended by ADR-076 item 2; the reference's behaviour stays a probe).
  - OQ-263 and OQ-264 → **ruled** (ADR-076 item 5).
  - OQ-434 (and its re-ask, OQ-463) → **closed** by Q-44(d): TiKV holds.
  - **New:** OQ-X12-1 (live `/context` shape, probe (iv)); OQ-X12-2 (copy count on wide syndication, probe (i)); OQ-X12-3 (billing of a zero-grounding Answer, probe (ii)).
- **Design inputs:**
  - DI-499 → ruled **otherwise** (Q-44(a): parity, not the recommended keep-collapse); applied by ADR-076 item 1.
  - DI-500, DI-501, DI-502 and DI-503 → **accepted** (Q-44(e); ADR-076 items 5, 2, 3 and 4).
- **Scope:** SC-039 → "`/research/*` (410, NG); `/context` (deprecated-compatible façade, C1, thin, S4; ADR-076 item 8)". The status note records the change from NG for the `/context` half.
- **Contracts:**
  - CT-055 drops `/context` (removed endpoints: `/research/*`).
  - CT-285 gains the `POST /context` façade (owner I5; consumers J2 and clients; deprecated, C1).
  - The Search result-composition rule (owner H3; serialised by H2) becomes per profile: `compat` expands `cluster_id` members after the rerank (≤ 5).
  - The core error-envelope routes add `/context` (CT-041 per ADR-042 item 3).
- **Invariants:** INV-116 is refined per profile (ADR-076 item 1). INV-50 is confirmed unchanged. INV-18 is confirmed for the `/context` façade, which adds no field beyond the documented shape.
- **Risks:**
  - RK-X12-1 · the `/context` façade is pinned to an archived schema the reference no longer publishes, and the live endpoint may differ or be removed without an OpenAPI change. Mitigated by REQ-X8-1's gate re-read and probe (iv).
  - RK-X12-2 · `compat` result pages fill with syndicated copies on widely republished stories. Mitigated by the cap of 5, the per-profile K1 duplicate ratio and probe (i).
- **Glossary:**
  - *expanded member*: in `compat`, a cross-host member of a `cluster_id` key emitted as its own result after the rerank (ADR-076 item 1).
  - *deprecated-compatible façade*: a deprecated reference endpoint served in its last documented shape over a current mechanism, with a `Deprecation` header (Find Similar, `/context`).
  - The Appendix D "Exa Code" row reads "Exa's code-context surface: a recipe over Search with highlights; the deprecated `POST /context` is served as a façade (ADR-076 item 8)".
