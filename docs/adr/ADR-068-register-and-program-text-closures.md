# ADR-068: Register and program-text closures (records Q-41(e) and the §Q answers still marked open in the registers)

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** Q-43(b): item 1's wording only
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-A2-01; Q-29(a)–(f), Q-37, Q-40(a), Q-41(e)
- **Spec:** App. B (decision register: §Q and ADRs); App. C (research index); Part 0 (provenance conventions); the pre-publication checklist (Q-40(a))

## Context

**Reconciles:** Q-41(e), CF-203, CF-204, CF-027, CF-007, OQ-007, OQ-008, OQ-009, OQ-019, OQ-021, OQ-028, OQ-029, OQ-276, Y4-N10, Y11-X10. Cluster `frame-capacity-cost`.

Several register rows still read `open` although a §Q ruling, a note or a coordinator action has already answered them. Some program text (ledger row wording, theses, meta-plan stance rows) is stale against the agreed HDs. Workers never edit the ledger, the meta-plan or the registers (`_COMMON.md`), so each closure below is recorded for the coordinator to apply at fold. **This ADR records; it decides only the replacement wording.**

## Decision

1. **Q-37 remnants (Q-41(e), CF-203): executed, record only.** The `08_A6` dossier-table cell (one cell of the `fresh-document-search` row) was neutralised in the working tree. History follows Q-40(a): one pre-publication scrub, with operator confirmation at that time. CF-203 → resolved (Q-41(e)).
2. **Ledger wording (CF-204).** *(omitted from the public edition)*
3. **Stale thesis and stance text (CF-027).** These are the replacement texts for the coordinator to apply. The ledger §0 theses keep their ids.
   - **T2:** "One shared substrate, separate stacks. One acquisition and observation layer and one table/dataflow substrate feed separate web-index and Knowledge Engine stacks, joined by feed contracts (HD-1, HD-2, HD-12)." The old "without per-product stacks" is superseded.
   - **T3:** unchanged text, marked "**confirmed** by `55_K4` (a daily refresh of every served doc costs ≈ 6.6× the portfolio)".
   - **T9:** unchanged text, marked "**partly confirmed** (`55_K4` DD7; CF-202): rendering, ingest inference and agentic LLM calls are ≈ 39% of list COGS (≈ 54% with all LLM tokens), and the serving-index RAM fleet is the largest infrastructure line".
   - **Meta-plan §2.3 "Batch vs. streaming"** reads: "One engine for streaming appends and backfills over table-centric truth, with named freshness lanes; queues carry pointers only (HD-2)."
   - **Meta-plan §2.3 "Generic vs. vertical"** reads: "Shared substrate; separate web-index and KE stacks with their own serving engines, joined by feed contracts; four vertical view shapes (HD-1)."
4. **Imported id collisions (CF-007): resolved.** `07_A2` F3 records the five collisions, and REQ-A2-01 requires every citation of an imported id to use A2's per-file prefixes. The raw prior corpus is removed (Q-37), so no new bare imported id can arise.
5. **§Q answers still marked open (status → answered):**
   - OQ-007 → Q-29(a): the operator's name alone is not personal data.
   - OQ-008 → Q-29(b): the three excluded files stay excluded, and their technical content is duplicated elsewhere.
   - OQ-009 → Q-29(c): key-preserving JSON redaction is the standing rule.
   - OQ-019 → Q-29(f): A5 gaps G-1…G-3 are adopted as amendments to F5, F6 and K2.
   - OQ-021 → Q-29(e): practitioner guides count as E6.
   - OQ-028 → Q-29(b) plus Q-37: no delta triage of the two excluded files, since their technical content is duplicated elsewhere and the corpus is removed.
   - OQ-022: *(omitted from the public edition)*
6. **Register conventions (OQ-029): the fold convention stands.** The owning row is the citing row, and the verifier is recorded in the status cell. No "verified by" column is added.
7. **Answered by a note (OQ-276).** "K1 has no note" is answered by `52_K1` (suites, graders, gates). The status becomes "answered".
8. **Provenance corrections (Y4-N10).**
   - INV-47's enforcement cell → "eligible-only election (`23_D3` D5)".
   - DI-227's origin → `23_D3` D3 (the 20-table Simhash index).
   - DI-228's origin → `23_D3` D4/D5 (star clusters and election).
   - The ledger rows D1–D3 already read `done` (corrected since Y4).
9. **Ledger "+" amendments from OQ-040.**
   - F5 + GAP-L2-1 (delivered by `33_F5` D9).
   - *(omitted from the public edition)*
   - *(omitted from the public edition)*
   - K2 + GAP-L2-3 (closed by INV-176 and tracing).
   - E3 + GAP-L2-2: the F3 part is closed.
10. **K-stream conflict pointers (Y11-X10).** Each registered K-stream conflict closes through its owning ADR:

    | CF | Owning disposition |
    |---|---|
    | CF-188, CF-189, CF-190 | ADR-065 |
    | CF-192 | ADR-028 (`ke-boundary`) |
    | CF-193 | ADR-056 |
    | CF-195 | ADR-043 (`agentic-shell`) |
    | CF-198 | ADR-003 (Q-39(a)) |
    | CF-201 | ADR-055 |
    | CF-202 | ADR-054 |
    | CF-158, CF-152 | ADR-040 (Q-39(b)) |
    | CF-094 | ADR-053 (`removal-compliance`) |
    | CF-194, CF-196, CF-197, CF-199, CF-200 | already resolved as folded (record only) |

## Consequences

- The registers stop reporting answered questions as open, which shrinks the G2 list to real decisions.
- The program text matches the agreed HDs, so a fresh-context worker no longer reads a superseded stance in the theses.
- Nothing here changes the design or the build.

## Alternatives considered

- **Leave the closures to O-rows.** Rejected: stale `open` rows inflate G2 and mislead W5 workers.
- **Rewrite the theses wholesale.** Rejected: thesis ids are cited across notes. The minimal amendment keeps them stable.

## Revisit trigger

- The coordinator's fold finds a row this ADR lists still open with new evidence.
- The pre-publication scrub (Q-40(a)) finds further Q-37 remnants.
- A later §Q ruling supersedes Q-29.
