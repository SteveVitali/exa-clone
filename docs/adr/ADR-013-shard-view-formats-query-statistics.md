# ADR-013: Shard view formats and query statistics: ordinal order, the lexical lead rule, T2 page summaries, `CollectionStats` consumers, score completion, filter counts, selectivity statistics, domain semantics, segmentation

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-076 (Q-44, review-gate amendments)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-G1-07, REQ-G1-19, REQ-G3-27, REQ-G3-28 (amended), REQ-G4-03, REQ-G4-10, REQ-G4-17, REQ-G4-22
- **Spec:** Part VIII (G1 lexical, G3 vector, G4 filters, G5 build); Part IX (H1 statistics, H3 completion, as consumers)

## Context

The G-stream notes were written in parallel, and each assumed another's format. This ADR settles those conflicts in one pass (Y7 §9.3). It reconciles:
- CF-171 / Y7-X1;
- CF-163 / Y7-X5;
- CF-164 / Y7-X4;
- CF-160 / Y7-X3;
- CF-161 / Y7-X20;
- CF-172, CF-174 / Y7-X6 / OQ-336;
- CF-173 / Y7-X22;
- OQ-334;
- OQ-317.

It also ratifies OQ-235, OQ-246, OQ-335 and OQ-343. Evidence class E5.

- **Ordinal order (CF-171, Y7-X1).**
  - `37_G3` §3 and `39_G5` §3 / §6.1 assign segment ordinals in `doc_key` order.
  - `38_G4` D1 assigns them in URL sort-key order, so that domain filters become ordinal intervals. `35_G1` D1 sides with G4, and its compression figures assume URL order.
- **Lead rule (CF-163, Y7-X5).**
  - `38_G4` D6: filter-led iff m ≤ `df_min` of the rarest *required or scoring* term, under "block-max WAND".
  - `35_G1` D10: L is computed over `must` terms only; with none, ¼ × the rarest df; a T2 cap of 5×10⁴; MaxScore. G4 asked G1 to own the definition.
- **T2 metadata (CF-164, Y7-X4).** `13_B2` D4, `39_G5` A-G1-2 and `38_G4` assume block-level lexical metadata in RAM. `35_G1` D6 uses page-level summaries in T2. Block-level metadata needs ≈ 28 B/doc, which does not fit T2's 7.4 B/doc slack.
- **Statistics (CF-160, Y7-X3).**
  - `39_G5` D10 / CT-329 ships `CollectionStats` to shards as a score overlay.
  - `35_G1` D9 has the broker ship term weights, because a shard-resident table would take 50–360 GB per shard against ≈ 24 GB of T2 slack.
- **Score completion (CF-161, Y7-X20).** `42_H3` D3 sizes completion at "tens of µs". In T2 each (term, document) seek outside an already-read page is an NVMe read, up to ≈ 320 per shard-query (`35_G1` CF-G1-3).
- **Filter counts (CF-172, CF-174, OQ-336).**
  - `37_G3` §2 expects exact cardinality in O(containers) for arbitrary filters, and §6.3 assumes "a 4 B read and a bitmap test" per entry.
  - `38_G4` D4 gives exact counts or an upper bound.
  - `38_G4` §2.3 computes 4.7–32 ms of cache misses per filtered T2 shard-query, and D5 answers with inline tags and a deletion test after stage A.
  - G3 has not accepted either change.
- **Selectivity (CF-173, Y7-X22).** `40_H1` D5 uses a count-min sketch for tail hosts and assumes independence. `38_G4` D7 uses exact heavy hosts, a deterministic tail bound and joint count tables.
- **Operator q-candidates.**
  - **OQ-334, domain semantics.** Does a bare host match `www.` and subdomains? Does `*.d` match the apex? Is a path prefix byte-wise? A probe needs a Q-12 key grant (≤ $0.03).
  - **OQ-317.** Should Thai, Lao, Khmer and Myanmar get dictionary segmentation at C0?

## Decision

1. **Ordinal order** (closes CF-171 and Y7-X1).
   - Adopt `38_G4` D1. Every segment in every tier, base and delta, web and dedicated, assigns u32 ordinals in `sort_key = rev_host ++ 0x01 ++ path ++ 0x00 ++ doc_key` order.
   - All views of a segment share those ordinals. Shard placement stays hash-random (`39_G5` D4).
   - The sort key is built from the member document's own URL (ADR-008).
   - `sort_key_policy_version` sits in every readiness record and in the manifest. A segment with mixed versions is refused, and a policy change ships as new segments.
   - Compaction is a k-way merge on the sort key (DI-437).
   - **Owner:** G4.
   - **Amended text:** `37_G3` §3; `39_G5` §3 and §6.1 ("ordinals are assigned in sort-key order").
   - G3's properties are preserved, as `38_G4` §7.1 shows.
2. **Lexical lead rule** (closes CF-163 and Y7-X5).
   - **G1 owns the definition** (`35_G1` D10, §6.8).
   - Filter-led iff the filter count's value is ≤ L.
     - L is the df of the rarest `must` term.
     - With no `must` term, L = ¼ × the rarest df.
     - In T2, L ≤ 5×10⁴.
   - An `upper_bound` count may select filter-led. If the bound is ≤ L, so is the true count. If it is not, the term-led path is correct, only slower.
   - Interval skipping runs at block level in T0/T1 and at page level in T2, before decode or I/O. A residual check runs before heap entry.
   - The pruning family is named **block-max MaxScore** everywhere (`35_G1` D5). `38_G4` D6's "WAND" and `df_min` wording are amended.
3. **T2 lexical metadata** (closes CF-164 and Y7-X4).
   - Adopt `35_G1` D6: 4 KiB posting pages, RAM page summaries (≈ 2.6 B/doc in total with the dictionary samples), inline short lists, and certified impact prefixes.
   - Base-segment term filters (+2.3 B/doc) stay **off** until absent-term reads exceed 10% of reads.
   - G4 interval skipping works per page in T2 (DI-416).
   - **Amended text:** `13_B2` D4; `39_G5` A-G1-2; the block-level assumption in `38_G4`.
4. **`CollectionStats` consumers** (closes CF-160 and Y7-X3; ratifies OQ-246 and OQ-343).
   - G5 still builds `CollectionStats@gen` daily from a cut, with an early-rotation trigger, as a stats-only structural release (`39_G5` D10). Scoring is release-global, never per segment (OQ-246).
   - **Term weights are resolved off-shard.**
     - A term-sharded `TermStatsLookup` service (CT-304) serves df.
     - H2 resolves the weights w_t and ships them with `stats_gen` inside `LexicalQuery` (CT-300, carried in CT-222).
   - **Shards hold no statistics table.** They keep only the generation's scalars (N, average field lengths, global and per tier) and validate `stats_gen`. A mismatch returns `BAD_QUERY`.
   - Unseen terms score with df = 1.
   - If the lookup is unavailable, the lexical generator is skipped with `generator_skipped:lexical_stats`. This fails loud (INV-8) rather than guessing.
   - **CT-329's consumers** become the stats service, H1, H2 and K1. Shards are removed.
   - **CT-304's placement** (OQ-319) defaults to one replicated service per region, as `35_G1` D9 states. G5 and H2 confirm it; it does not change the build.
5. **Score completion** (closes CF-161 and Y7-X20).
   - CT-302 `ScoreOrdinals` is exact in T0 and T1, which are in RAM.
   - In T2 it is exact within the shard's page budget, and otherwise returns a flagged `score_bound` (`35_G1` CT-G1-06; REQ-G1-19).
   - **C1 default:** H3's convex combination (`42_H3` D3) completes lexical scores **on T0 + T1 candidates only**. A T2 candidate that carries a `score_bound` enters fusion as a single-list item through the RRF path (`42_H3` D2).
   - So C1 adds no completion reads to `lex_ssd_reads_per_shard_query` (ADR-014).
   - Enabling T2 completion remains an H3 option. It must add its reads (≤ ≈ 320 per shard-query) to the T2 IOPS line and pass a K1 slice gate.
   - The serving-runtime cluster confirms this in its fusion ADR.
6. **Filter counts and the filtered scan** (closes CF-172, CF-174, Y7-X6 and OQ-336). Adopt `38_G4` D4 and D5, recorded on G3's behalf:
   - **Counts.** `FilterOrdinalSet.count = {value, kind ∈ exact | upper_bound}`. It is exact in the three common cases and never below m (INV-158).
   - **G3's switch is unchanged.** G3's EXACT / FILTERED-IVF switch reads `count.value` with the same logic. An upper bound can only steer toward FILTERED-IVF, never lose a candidate (INV-156).
   - **Inline tags.** Vector list entries carry 4-byte tags `{pub_day u16, lang_class u8, flags u8}`, tested in the scan together with domain intervals. Survivors are re-checked on forward columns.
   - **The deletion-bitmap test moves after stage A,** with M_A over-provisioned by the segment's dead fraction (REQ-G4-10).
   - **REQ-G3-28's** host-bucket list summaries are replaced by interval-range block checks (DI-438).
   - **Amended text:** `37_G3` §2, §6.3, D5; REQ-G3-28.
7. **Selectivity statistics** (closes CF-173 and Y7-X22; ratifies OQ-235).
   - Adopt `38_G4` D7. CT-319 `FilterStatistics` is published per release by G5, under G4's definition. It holds exact heavy hosts, a deterministic tail upper bound and exact global count tables. It uses no sketch and no independence assumption.
   - Statistics set H1's class and deadline only. They never choose a shard strategy or drop a filter (INV-20).
   - CT-220 is realised by CT-319. `40_H1` D5 is amended.
8. **Domain semantics** (OQ-334: recorded working default; G2 candidate; fidelity probe).
   - `HostCanonPolicy@v` (CT-320) defaults, per `38_G4` D2:
     - a bare host ⇒ the host plus its `www.` alias;
     - `*.d` ⇒ proper subdomains plus the apex;
     - a path ⇒ a byte prefix of the normalised path;
     - IDNA, case, trailing dot and ports are normalised.
   - It is a versioned release component. Because domains are ordinal intervals over the sort key, a semantics change is a version bump with no rebuild.
   - The probe (REQ-G4-03; ≤ $0.03 under a Q-12 key grant) runs before C0 sign-off. A result different from the default is a version bump.
9. **SEA-script segmentation** (OQ-317: recorded working default; G2 candidate).
   - At C0, Thai, Lao, Khmer and Myanmar use UAX #29 default boundaries, with recall flagged per script in a K1 slice (`35_G1` D7).
   - Dictionary segmentation arrives at C1 as an analyser upgrade (`analyzer_id` change → column backfill → structural release, `35_G1` D7).
   - v0 measures those scripts' corpus share. The choice changes no contract and no format.
10. **Interface confirmations** (ratified, not counted).
    - OQ-335: G1 accepts DAAT, block ordinal ranges, `advance`, exact df and `38_G4` D1 (`35_G1` D10).
    - OQ-343: G5's assumptions A-G1-1…5 are answered by `35_G1`. The residuals, CF-160 and CF-164, are decided above.
    - OQ-235: decided by CT-319.
    - OQ-246: release-global statistics.

## Consequences

- **Good.**
  - One ordinal space and one format per view, each with a single owner (G1 lexical, G3 vector, G4 filters and sort key, G5 build and publish).
  - Domain filters are intervals, statistics take no T2 RAM, and T2 completion adds no NVMe reads at C1.
  - Filtered dense search can never leak or drop candidates because of a count estimate.
- **Costs.**
  - G3's notes need text amendments in five places (§2, §3, §6.3, D5, REQ-G3-28), and G5's in two (§3, §6.1).
  - At C1, T2 candidates are fused by rank, not by score, which may give up a little window recall on T2-heavy classes. H3's per-class gate measures this.
  - The stats lookup is a new runtime dependency on the query path. A miss fails the lexical generator loudly.
  - Domain-semantics fidelity depends on a probe not yet run.

## Alternatives considered

- **Ordinals:**
  - `doc_key` order, which makes domain filters arbitrary bitmaps;
  - host-affine sharding, which creates hot shards and breaks G3's uniform k_s rule;
  - graph-bisection reordering, which destroys domain intervals. It stays open for lexical-only layouts if G1 measures a large gain (`38_G4` D1).
- **Statistics:**
  - a shard-resident table: 50–360 GB per shard;
  - a per-query distributed-frequency round: ≈ 47 extra RPCs per execution (`35_G1` D9).
- **Completion:** exact T2 completion always, which adds up to ≈ 320 NVMe reads per shard-query for a feature that is reranked anyway.
- **Counts:**
  - estimates only (sampling or histograms), which reintroduces estimate errors;
  - an exact bitmap AND always, which costs more CPU than the per-shard allocation (`38_G4` D4).
- **Selectivity:** count-min for the tail. It is a probabilistic over-estimate where a deterministic bound is free (`38_G4` D7).
- **Domain semantics:**
  - strict string equality, under which `example.com` misses `www.example.com`;
  - registrable-domain matching through the PSL, which widens host-level entries (`38_G4` D2).

## Revisit trigger

Reopen this decision if any of the following happens:
- G1 measures a reordering compression gain above 20% for lexical-only layouts;
- K2 shows filtered T2 shard-query p99 above its CPU line after the tag lane (REQ-G4-17);
- the OQ-334 probe contradicts a default;
- K1's SEA-script slice fails its margin, or v0 measures those scripts above 1% of served documents;
- the stats lookup's availability or p99 misses its budget for a week;
- H3's gate shows a CC gain on T2-heavy classes worth the completion reads.

- **Amended by:** ADR-081 (item 2; Q-51): item 8's domain-semantics probe (REQ-G4-03) runs only with the reference provider's written permission; otherwise C0 sign-off checks `HostCanonPolicy@v2` (ADR-076 item 6) against the reference's documentation.
