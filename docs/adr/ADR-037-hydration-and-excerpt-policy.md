# ADR-037: Hydration and excerpt policy: the content record (IR vs rendering), the lexical-highlight fallback and the partiality SLO, snippet policy, Dynamic Highlights, highlight and pack ordering, Contents verbosity and selectors, and `t_verified`

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-076 (Q-44, review-gate amendments)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-H5-04, REQ-H5-13, REQ-H5-21, REQ-H5-24, REQ-H5-25, REQ-H5-28, REQ-H2-11, REQ-H2-12, REQ-I1-32, REQ-B1-41, REQ-B3-14, REQ-D1-22; DI-347, DI-351, DI-352; INV-11, INV-123, INV-124, INV-125; items CF-132, Y8-X11, OQ-256, OQ-257, OQ-258, CF-138, OQ-105, OQ-107, OQ-345
- **Spec:** Part IX (H5 hydration, highlights and packs; H2 stage table); Part I (Contents verbosity, highlight and Dynamic Highlights contract notes); Part V (D1 IR and renderer); Part VI (E1 content record); Part III (B3 D7 age test)

## Context

- **The content record (CF-132).**
  - `24_E1` D7 writes content records as "markdown + extras" (3.5 KB mean) into content packs that are point-read with one ranged GET.
  - `21_D1` D1 stores a section-labelled **block IR** and renders text per request, which is the only way to honour `full`, section filters and `linkStyle` without re-extraction.
  - H5 needs the IR (or a rendering plus a block map), the passage units and the display metadata in **one** GET (DI-352).
  - All three walks a, b and d met this conflict (58_X1).
- **Lexical-highlight fallback (Y8-X11).** `41_H2` §5.4 falls back to "results without highlights + `highlights_omitted`". `44_H5` D11 falls back to CPU lexical highlights first (`highlights_fallback:lexical`, DI-351) and omits highlights only after that. Neither note says whether the lexical reason counts towards the partiality SLO.
- **Snippet policy (OQ-256).** `44_H5` D12 honours `nosnippet`, `max-snippet` and `data-nosnippet` in query-dependent excerpts by default. Whether they also restrict Contents `text` is operator policy. Exa's behaviour is unknown.
- **Dynamic Highlights (OQ-258).** `11_B1` placed them at C1 behind a beta token after CF-008 (the docs say research preview; the Exa 3.0 blog says GA). `44_H5` D5 chose a shared-budget allocator over per-window scores, with the long-context single pass as a C2 option behind K1.
- **Highlight ordering (OQ-257).** Exa's order within a result, and its behaviour on Contents without `query`, are unknown. `44_H5` D4 chose score order and query-less lead highlights.
- **Pack ordering (CF-138).** `44_H5` §6.8 orders a pack by rank, strongest first. `46_I1` F8 (FreshPrompt) asks for oldest → newest ordering on time-sensitive questions.
- **Contents verbosity (OQ-105).**
  - `21_D1` keeps hidden text in the IR with `visibility: hidden`.
  - Its §7 text includes collapsed UI in `full` only, and never `display:none`.
  - Its OQ-D1-4 assumption has `standard` include collapsed tabs and accordions, and `full` include every non-script text except `aria-hidden` decoration.
  - `44_H5` emits no units for hidden blocks (INV-125).
- **Selectors (OQ-107).** Customer-supplied target and remove selectors are not in Exa's contract (OQ-D1-6).
- **`t_verified` (OQ-345).** Pointer observations (byte-identical refreshes) update `t_verified` in G5's scalar overlay but leave the indexed observation's `t_fetch` unchanged. Search's `maxAgeHours` age test (`14_B3` D7) therefore sees an older age than the bytes have, and fires live fetches it need not (`39_G5` OQ-G5-3, §Q candidate, low stakes).

## Decision

1. **The serving record is the IR, not a rendering (CF-132).** For each served `obs_id`, the content pack holds one immutable record read by **one ranged GET**. It contains:
   - the D1 block IR (CT-D1-01), with block flags `visibility`, `collapsed` and `nosnippet`;
   - the `passages` units (CT-238) under the release's `seg_def_digest`;
   - the display metadata (title, author, `publishedDate` with precision, image, favicon, language; the CT-D2-02 subset);
   - extras (links, image refs, code blocks).

   **Renderings** (`compact` / `standard` / `full`, section filters, `linkStyle`, the `highlight` render mode) are produced per request by the pure renderer the manifest names (`renderer_version`).
   - `24_E1` D7's "markdown + extras" reads "IR + units + display metadata + extras".
   - The pack writer co-locates the `passages` value for the same `content_key`. G5's P3 readiness requires it for every served document of a release delta.
   - Record bytes grow by D1's IR overhead (×1.16 median, ×1.57 at p75) plus units. The DI delta goes to ADR-054 (`ir_overhead_ratio`, `units_bytes_per_doc`; `content_store_region` re-sized).
2. **Highlights fall back to lexical first, under their own SLO (Y8-X11).**
   - `41_H2` §5.4's "hydrate + highlights" on-cap row reads, for `auto`, `lite` and Contents:
     1. CPU lexical highlights (BM25 + lead, sized by the same rules), with `PARTIAL_RESULTS` reason `highlights_fallback:lexical`;
     2. only if that cannot finish inside the stage cap, results without highlights and `highlights_omitted`.
   - CT-224's reason list adds `highlights_fallback:lexical` (DI-351).
   - **SLO membership.** The existing partiality SLO (`slo_partial_lite` ≤ 1%, `slo_partial_auto` ≤ 0.5% per hour per region) counts only reasons that change the **result set or ranking**: `shard_timeout`, `shard_failed`, `generator_skipped:*`, `rerank_fallback:*`, `ke_partial`, `live_fetch_timeout`.
   - A new **excerpt SLO** (`slo_excerpt_fallback`, PROPOSED) counts the excerpt reasons: `highlights_fallback:lexical` ≤ 1% and `highlights_omitted` ≤ 0.1% of highlight-requesting requests per hour per region. That is a DI delta to ADR-054. K2 pages on either SLO.
   - The lexical profile used by design for documents whose language has no gated scorer (ADR-036 item 5) is not a fallback. It counts towards neither SLO, and K1 reports it per language.
3. **Snippet policy (OQ-256; a G2 candidate).**
   - **Default `honour`** for query-dependent excerpts: highlights, Dynamic Highlights, summaries, ContextPacks and `contents.context`.
     - `nosnippet` → no excerpt or summary for that result. The result keeps its title and URL, and `extended` carries the reason `SNIPPET_RESTRICTED`.
     - `max-snippet:n` → the per-URL excerpt budget becomes min(B, n).
     - `data-nosnippet` units are never excerpt candidates.
     - The most restrictive signal wins (REQ-H5-25).
   - **Contents `text` is `record_only` at C0:** the signals are recorded and the text is served. Restricting it is an operator policy switch.
   - Ranking reads the indexed text regardless (INV-122).
4. **Dynamic Highlights (OQ-258)** are as already ruled: C1, behind the beta token (`11_B1`; CF-008 resolved). The mechanism is the shared-budget allocator over per-window scores with lexical novelty (`44_H5` D5). The long-context sub-pool stays 0 unless REQ-H5-13's K1 gate passes. `dynamic` or `verbosity` combined with `maxCharacters` is a 400.
5. **Highlight ordering (OQ-257).**
   - Within a result, excerpts are in **score order, best first**, in both profiles. `extended` may request document order.
   - Contents without a `query` returns **query-less lead highlights** from H5's shared cache (deny-filtered at read, TTL ≤ 24 h; REQ-H5-24).
   - The Q-12 probe batch checks fidelity, and this default stands until a probe contradicts it.
6. **Pack ordering (CF-138).**
   - CT-242's `policy` is the enum `rank | temporal | code@v`.
   - **`rank`** is the default: items strongest first, segments in document order.
   - **`temporal`** puts dates in every item header and places the newest dated evidence last. It is enabled for QC-07 only once K1's QC-07 A/B shows it beats `rank` (REQ-I1-32).
   - A "sandwich" order is a further K1-gated option.
   - H5 owns the policy definitions. I5 owns the `code@v` values (ADR-039).
7. **Contents verbosity (OQ-105).**
   - **Collapsed UI** is content a user can reveal by interaction: tabs, accordions, `<details>`, expandable panels. `compact` excludes it; `standard` and `full` include it. Its units carry a `collapsed` flag and are eligible excerpt candidates.
   - **Hidden text** is non-revealable: `display:none` or `visibility:hidden` without a reveal control, off-screen, zero-size, same-colour text. It appears in **no** verbosity and produces no units (INV-125). It stays in the IR only as a quality and spam signal (`quality.hidden_text_chars`).
   - `aria-hidden` decoration is excluded from every verbosity.
   - This tightens `21_D1` OQ-D1-4's assumption for `full`, because hidden text is an injection vector.
   - The Q-12 probe batch checks fidelity on a tabbed product page (≈ $0.01).
8. **No customer-supplied selectors (OQ-107).** Target and remove selectors are not offered at C0 or C1. They are not in Exa's contract, they would bypass the IR's section labelling and hidden-text rules, and they would make rendered output depend on caller-supplied structure. They are an `extended` C2 candidate if demand appears.
9. **`t_verified` counts for the age test (OQ-345).**
   - Search's `maxAgeHours` test measures age as `now − t_seen`, where `t_seen = max(t_fetch, t_verified)` of the indexed observation in the bound release. Pointer observations raise `t_verified` in the scalar overlay at `R`.
   - Contents' head path applies the same rule to the content head's latest byte-identical confirmation.
   - `14_B3` D7's wording is amended to match.
   - `extended` `observedAt` reports `t_seen`, since the served bytes were observed then (CT-244).
   - INV-11 holds, because `t_verified` is read from the release's own overlay.

## Consequences

- **Good.**
  - One GET hydrates a result with everything H5, the renderer and the provenance block need, and every verbosity, section filter and link style stays exact (INV-18).
  - Highlights-only agents (the MCP default) keep useful excerpts through a GPU brownout, and silent drift in either kind of partiality pages someone.
  - Publisher snippet statements are honoured where they apply (excerpts), and Contents fidelity is not broken by an unmeasured restriction.
  - Byte-identical refreshes stop triggering live fetches.
- **Bad.**
  - The content store grows by ≈ 16% at the median, more at the tail, plus the units. ADR-054 re-sizes it, and the store is ≈ 0.6% of system cost (`21_D1` D1).
  - Rendering per request costs CPU on every hydration: a linear walk of the IR (`21_D1`). If it ever shows up in p99, the default rendering is cached per document.
  - `collapsed` units may surface tab content that Exa's `standard` omits, if Exa differs; the probe settles it.
- **Text amended (the coordinator folds):** `24_E1` D7; `41_H2` §5.4 (auto, lite and Contents rows) and the partiality SLO definition; CT-224 reasons; CT-242 policy enum; `21_D1` OQ-D1-4 assumption; `14_B3` D7 age test; CT-244 `observedAt`; CT-048 gains `SNIPPET_RESTRICTED` (extended).

## Alternatives considered

- **Store compact Markdown only (`24_E1` D7 as written).** Rejected: it cannot honour `full`, section filters or `linkStyle` without re-extraction (`21_D1` D1 option a).
- **Store a compact rendering plus a block map.** Rejected: it duplicates the IR's structure without its completeness. `full` and section subsets still need the IR.
- **Pre-render all three verbosities.** Rejected: ≈ 3× storage, and it still misses 2⁷ section subsets and link modes.
- **Omit highlights on any GPU failure (`41_H2` as written).** Rejected: highlights-only agents get nothing (`44_H5` D11 option a).
- **Count the lexical fallback towards the result-set SLO.** Rejected: a GPU brownout would page as a retrieval outage, and real retrieval partials would hide inside excerpt noise.
- **Honour snippet signals in Contents `text` by default.** Deferred to the operator: it may break Exa compatibility in ways that cannot be measured without a probe.
- **Document order for highlights by default.** Rejected: it buries the best evidence. It is offered in `extended`.
- **Always oldest → newest pack order (FreshPrompt).** Rejected as a default: it is right for time-sensitive questions and wrong for evergreen ones (primacy, `44_H5` F8).

## Revisit trigger

- G2 rules OQ-256 differently.
- The Q-12 probe batch contradicts the highlight-order, query-less or collapsed-UI default.
- K1's QC-07 A/B shows `temporal` winning beyond QC-07.
- The excerpt SLO is breached for 3 consecutive days at design load. The L sub-pool (DI-347) is then re-sized.
- The chosen table format offers stable row ids, which reopens `24_E1` D7 option (b) with the same record content.
- K1 shows that `t_seen` admits stale content, i.e. a pointer observation recorded without a byte-identity check.

- **Amended by:** ADR-081 (item 2; Q-51): the Q-12 probe batch named in items 5 and 7 and the revisit trigger runs only with the reference provider's written permission; ADR-076 items 3 and 6 now rest on the documentation and on Q-44(e), not on a live-API observation.
