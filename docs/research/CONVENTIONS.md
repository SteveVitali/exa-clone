<!--
  docs/research/CONVENTIONS.md (BM-SYNTH-02), from the build-memory template, extended for this program
  (evidence classes, imported-claim handling). Applies to docs/research/ and docs/design/.
-->
# Research & design note conventions

## File naming

`docs/research/<NN>_<row-id>_<slug>.md` (research) or `docs/design/<NN>_<row-id>_<slug>.md` (design).
`NN` is a two-digit sequence assigned by the coordinator at dispatch, e.g. `07_C3_politeness-and-identity.md`.
Notes are **frozen** once their row is `done`. A correction is a new note that supersedes the old one, by id.

Imported material (a prior private research corpus, not redistributed) was never edited; it was removed from the
repository under Q-37, and its content survives as distilled claims and design inputs. Registers live under
`docs/research/registers/` (claims, design inputs, contracts).

## File header (required)

```
# <NN>_<row-id> — <title>

**Stream:** <ledger stream letter>
**Ledger rows covered:** <row ids>
**Researched:** <date -u +%F>
**Author:** <agent id / model>
**Depends on notes:** <note ids read as inputs>
**Confidence overall:** high | medium | low (+ one line why)
```

## Finding format (required for every material claim)

```
### F<n> — <short claim>

**Claim:** <one sentence>
**Status:** VERIFIED | PARTIALLY VERIFIED | UNVERIFIED | CONTRADICTED | INACCESSIBLE
**Evidence class:** E1 disclosure | E2 docs/API | E3 public posting, dated | E4 upstream docs/paper | E5 our analysis | E6 anecdote
**Evidence:** <URL(s) actually fetched or files actually read, and what they said>
**Retrieved:** <date -u +%FT%TZ, at the fetch>
**Implication for the spec:** <what the design must do about it>
**Outline delta:** CONFIRMS | CORRECTS | EXTENDS | CONTRADICTS <meta-plan §x / HD-n / note id> — <detail>
```

Design notes may replace findings with **decisions**, using the same fields plus `Options considered` and `Why
not the others`. Every decision states its invariant and its failure mode.

## Rules

1. **Nothing cited that was not read.** Every material claim carries a fetched URL or file path and a date. A
   failed fetch is `INACCESSIBLE` with the exact failure. It is never paraphrased into a claim.
2. **Imported claims are `LEAD`** (Q-3). A note may promote one to `VERIFIED` only by re-fetching its source in
   this program, citing both the import id and the fresh fetch.
3. **Macro-faithful, product-faithful, internals first-principles (Q-5 as amended by Q-21).** E1 evidence *may*
   justify **system shape**: which stacks exist, their boundaries, how data flows between them, and which product
   is served by which stack. State the evidence and a confidence. E1 evidence about a component's **internals**
   (encodings, model training, specific optimisations) informs alternatives and the non-normative reference-product notes only. Internal design
   decisions are justified from requirements (B-stream) and E4/E5 reasoning.
4. **Language-neutral (Q-7).** Specify contracts, data models, algorithms and protocols. Name technologies only
   as compared options until X3 rules.
5. **Units and denominators are explicit.** Keep hypothetical inputs, targets stated in public postings (E3) and reported
   measurements (E1) separate. A median is not a p99. Pages, attempts, documents, passages, vectors and claims
   are different populations.
6. **Structured reasoning.** Reason requirements → numbers → interfaces → data model → design →
   trade-offs → failures → evolution, in that order.
7. **Status is honest.** `UNVERIFIED` and `INACCESSIBLE` are valid outcomes, not gaps to paper over.
8. *(omitted from the public edition)*

## Every note ends with

- `## Open questions`: unresolved items, how the spec should hedge, and any new §Q candidate (flagged for the coordinator).
- `## Spec requirements emitted`: a numbered list of concrete, testable requirements, each with a stable id
  `REQ-<ROW>-<n>` (e.g. `REQ-C3-04`), the MUST/SHOULD/MAY level and an acceptance hook.
- `## Register deltas`: what the coordinator must fold into `registers/` at wave close (meta-plan §5.4, rule 3).
  Use one bullet list per register that changes, and give provisional local ids (the coordinator assigns the
  final `S-`/`CL-`/`CF-`/… ids):
  - **Sources**: title · kind · domain · E-class · published · retrieved · URL · status, for every source read,
    in any domain.
  - **Claims**: the load-bearing ones, each with E-class, component, date, status and source.
  - **Glossary**: terms defined, or aliases found.
  - **Contracts**: interfaces introduced or changed (producer → consumers, key semantics).
  - **Invariants**: INV-* confirmed, refined or newly proposed.
  - **Conflicts · Open questions · Risks · Design inputs**: as applicable.

L2/L3 syntheses (`docs/synthesis/`) follow the shape in `docs/synthesis/README.md`.
