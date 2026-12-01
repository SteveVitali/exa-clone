# 02_A1 — Prior research corpus: provenance and distillation

**Stream:** A
**Ledger rows covered:** A1
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, effort medium, common brief v1)
**Depends on notes:** 01_A7 (cited for findings it already re-verified); `docs/research/_meta/briefs/A1.md`, `_COMMON.md`
**Confidence overall:** high for the structure and counts described here. Every Exa-specific claim taken from the corpus stays **LEAD** until a later row re-verifies it against a primary source (Q-3).

> The evidence for this note was a local read of a prior private research corpus (not redistributed). No network fetches were made.

## Summary

- A prior private research corpus was consulted at the start of this program. It held deep-research evidence ledgers about Exa's crawl, data and query systems, a prior reference design, and a catalog of Exa blog posts.
- Its content was distilled into this repository's own registers:
  - its claims went into the claims register (`registers/claims.md`) by row **A2**;
  - its design mechanisms went into the design-inputs register by row **A6**;
  - its load-bearing claims were re-verified against primary sources by row **A4**.
- The raw corpus is not redistributed. Later notes cite it only as "prior private research corpus (not redistributed)", optionally with a historical claim id such as `C14`, `D22` or `Q31`.

## Findings

### F1 — Provenance: the corpus is a consulted source, not a redistributed one

**Claim:** The corpus was read locally and its useful technical content was carried forward only through A2 (claims), A4 (re-verification) and A6 (design inputs). No file of the corpus remains in this repository.
**Status:** VERIFIED (process record)
**Evidence class:** E5 (our process record)
**Evidence:** this program's ledger rows A2, A4 and A6.
**Implication for the spec:** No spec claim may rest on the corpus alone. A claim is citable only once A4 or a later row has re-verified it against a primary source.
**Outline delta:** CONFIRMS meta-plan §5.3 (prior corpus is LEAD; prior designs are E5).

### F2 — The deep-research evidence ledgers are the main LEAD source: 205 claims in three families, 59 sources, and a promotion crosswalk

**Claim:**
- **Claims:** the ledgers normalise 205 atomic claims:
  - **C01–C65**: acquisition and crawl (sources CS01–CS27).
  - **D01–D73**: data and knowledge construction (sources DS01–DS21).
  - **Q01–Q67**: query and serving (sources QS01–QS21).
  - Statuses are disclosed 113, directly_disclosed 61, unknown 15, inference 12, inferred 4.
- **Sources:** these sources deduplicate into 59 URL-level records, S01–S59, keeping the original aliases.
- **Crosswalk:** a claim-to-adoption crosswalk marks 18 claims `promoted_scoped_evidence` and 187 `retained_reference_only`.
- **DX01–DX13** are not claims. They are suggested design changes attached to the data family.
**Status:** VERIFIED (structure and counts; claim contents stay LEAD)
**Evidence class:** the records are E1–E4 mixed per record; this finding is E5
**Evidence:** prior private research corpus (not redistributed): deep-research evidence ledgers and their methodology.
- **Provenance:** the methodology describes the records as "compact paraphrases with source IDs, dates, scope, caveats", and says raw retrieval responses were not reconstructed.
- **Dates:** the corpus cutoff is 2026-11-28.
- **Already re-verified:** 01_A7 re-fetched the macro-architecture subset of these leads (for example 01_A7 F15 and F20).
**Implication for the spec:** These three families are the backbone of the claims register (A2). The crosswalk's adoption state is a prior session's judgement, not a re-verification.
**Outline delta:** CONFIRMS meta-plan §5.3 (deep-research claims in scope; LEAD status).

### F3 — The prior reference design is E5 compared prior art

**Claim:** The corpus holds one integrated prior reference design (multiple chapters with figures and a design memory). The design memory holds 25 correctness invariants and a block of hypothetical workload assumptions explicitly flagged as not attributable to Exa: for example 10⁸ top-level fetch attempts/day; 10⁹ hot and 10¹¹ expansion documents; 2,000 average and 10,000 peak search QPS; fast search p95 ≤ 500 ms and p99 ≤ 1 s. It also records the prior session's decisions and ten open questions.
**Status:** VERIFIED (contents as described)
**Evidence class:** E5 (prior design, not evidence about Exa)
**Evidence:** prior private research corpus (not redistributed): prior reference design and design memory.
**Implication for the spec:** A6 harvested the invariants and mechanisms as compared prior art. B2 may take the workload assumptions as *one* hypothetical input set, labelled E5 and never attributed to Exa. Most of the prior open questions overlap rows A4, A7, E2, E4, G3 and H2.
**Outline delta:** CONFIRMS meta-plan §5.3 (prior designs are E5).

### F4 — The blog catalog is a dated index of first-party posts, not the posts themselves

**Claim:** The catalog lists 103 Exa blog posts, checked 2026-11-19: 50 live editorial/product/engineering posts, 34 Learn articles, 18 historical or migrated posts and 1 Metaphor-era post. Each row gives the published date, author, tags and updated date.
**Status:** VERIFIED (catalog structure); its per-post facts are LEAD
**Evidence class:** E1 index
**Evidence:** prior private research corpus (not redistributed): blog catalog.
**Implication for the spec:** A4's chronology starts from this list and re-fetches each engineering post.
**Outline delta:** CONFIRMS meta-plan §5.2 ("50 dated posts").

### F5 — Known problem: the corpus's id namespaces collide

**Claim:** Besides the C/D/Q/S families above, the corpus carries several independent id schemes in its older notes and source ledgers. The same labels appear with different meanings: `C01` names claims in two unrelated families, `C1` is used again in a third, and `E1`, `E2`, … mean first-party posts in one ledger and something else in another, besides being this program's evidence classes. The older notes also record a ScyllaDB-vs-DynamoDB discrepancy, which 01_A7 re-fetched (01_A7 F16).
**Status:** VERIFIED (id schemes as read)
**Evidence class:** E5
**Evidence:** prior private research corpus (not redistributed).
**Implication for the spec:** A2 qualified every imported id by its family. No note may cite a bare `C01` or `E1` without that qualifier.
**Outline delta:** EXTENDS A2 (namespace normalisation is a required step).

### F6 — Known problem: the older layers are thin and partly duplicated

**Claim:** The corpus's older layers (dated notes and an earlier research bundle) mainly hold pointers to Exa engineering posts on the vector DB, BM25, Canon, exa-d, crawler politeness, evals and public GitHub. These posts are re-fetched by A4 anyway, and later rows read the public sources themselves (01_A7 F1–F5).
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:** prior private research corpus (not redistributed).
**Implication for the spec:** Low value as evidence beyond pointers.
**Outline delta:** none.

## Open questions

- **Hedge:** a claim id from the corpus (`C14`, `D22`, `Q31`) is a historical identifier only. A reader must resolve it through the claims register, not through the corpus.

## Spec requirements emitted

None. A1 is a provenance row. It adds no system behaviour, so it has no requirement to test.

## Register deltas

- **Sources** (one provisional entry per group):
  - `S-A1-01` Deep-research evidence ledgers (C01–C65, D01–D73, Q01–Q67; S01–S59) · prior research ledger · Exa (all planes) · E1–E4 mixed per record · 2026-11-28 · prior private research corpus (not redistributed) · LEAD
  - `S-A1-02` Claim/source adoption crosswalk · crosswalk · Exa · E1–E4 mixed · 2026-11-28 · prior private research corpus (not redistributed) · LEAD
  - `S-A1-03` Prior reference design (chapters, figures, design memory) · prior design · all planes · E5 · 2026-11-28 · prior private research corpus (not redistributed) · E5 prior design
  - `S-A1-04` Older research notes and source ledgers · research notes · Exa engineering pointers · E1–E3 mixed · 2026-11 · prior private research corpus (not redistributed) · LEAD
  - `S-A1-05` Exa blog catalog (103 posts) · catalog · Exa first-party · E1 index · 2026-11-19 · prior private research corpus (not redistributed) · LEAD
- **Claims:** none added. Claim triage belongs to A2.
- **Glossary:**
  - *LEAD*: a claim from the prior corpus not yet re-fetched in this program.
  - *E5 prior design*: the prior reference design; a design, not evidence about Exa.
- **Conflicts:**
  - `CF-A1-01`: prior-corpus id namespaces collide (F5). A2 must qualify every id by family.
- **Design inputs:**
  - `DI-A1-01`: the hypothetical workload set (F3), as an E5 candidate input for B2. Never attribute it to Exa.
  - `DI-A1-02`: the 25 correctness invariants (F3), as E5 candidates for B3.
