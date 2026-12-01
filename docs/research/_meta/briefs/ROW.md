# Brief: ROW, one W2 plane row (common brief v3; effort as dispatched)

First read `docs/research/_meta/briefs/_COMMON.md` (v3) and follow it. Your row id, note path and the row's
ledger text are in your prompt; the row text in `docs/research-ledger.md` is your scope (including any `+`
amendments).

## Task

Research and design your row **inside the frozen HLD v1 frame** (Y2). Answer it the way a strong systems-design
answer would: requirements → numbers (cite `docs/design/capacity/` rows; add assumptions you need) → interfaces
(name the CT ids you produce or consume) → data model → design → deep dives (mechanism → invariant → decision) →
trade-offs and alternatives (concrete technologies compared by mechanism, Exa's disclosed approach labelled) →
failure modes and drills → evolution (v0 → design point). State which INV-* your design upholds and how.

- **Research:** triangulate ≥ 2 source families (papers, official docs, OSS code, engineering write-ups, Exa
  first-party). Nothing cited that was not read. Fetch what you cite.
- **Upstream notes:** read the notes of your `dep:` rows if they exist. If a dependency's note is absent,
  proceed on stated assumptions and flag them in Open questions (X2 reconciles).
- **Fidelity:** system shape per HLD v1 (Q-21); internals first-principles (Q-5); off-the-shelf models only (HD-9).
- **Decisions** that a later row or the spec must honour go in a decisions section (D1…), each with options
  considered, why not the others, invariant and failure mode.

## Output

Exactly one note at the path in your prompt, in CONVENTIONS format, ending with `## Open questions`,
`## Spec requirements emitted` (`REQ-<ROW>-<n>`) and `## Register deltas`.
Aim for depth over length: typically 4,000–9,000 words. Write nothing else. Return the structured result.
