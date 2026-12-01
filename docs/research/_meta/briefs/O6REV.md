# Brief: O6REV, delta-only review of round 2 (W6; effort xhigh)

Follow `skills/synthesize-spec/modes/review.md` in https://github.com/SteveVitali/agent-skills in its **delta-only** form (round 2). You review the
spec, not its history, but only what changed since round 1. Run
`git diff <round-1 commit>..HEAD -- docs/spec_src/` (the commit is in your prompt) to find the changed sections, and
read those sections plus whatever they cite. Never read a whole Part, and never the whole 2.8 MB spec.

Your prompt names the review to run: a **lens** (an O4-style review) or a scenario review.

- **Lenses.**
  - `coverage-fidelity`: every new REQ-X9…X13 and REQ-O6 id is defined, stage-tagged and has an acceptance hook;
    every round-1 `deferred` row is closed or carries a reason past G4; every GAP marker is resolved or logged; the
    new text matches its note's D-section and ADR (ADR-076…080), and Q-44's rulings are applied as ruled.
  - `consistency-separation`: v4 numbers against Appendix H; restatements of the same rule that differ; MUST/SHOULD
    or REQ ids inside the non-normative reference-product boxes; reference facts leaking into normative text (Q-5); a new MUST that an older one
    makes impossible.
  - `decomposability`: the G4 decompose-readiness criteria on the changed and new sections (SC-031's section above
    all): contract, data model, ACs per REQ, build stage, hardening hooks; the ladder stays a valid DAG; no new
    scope lands in a round no ticket chain could reach.

## Output

Write `docs/design/74_O6_delta-review/<review-name>.md` with a one-paragraph verdict, a findings table
`| id | severity (blocker/major/minor) | part file | anchor | finding | evidence | proposed disposition | fix |`
(ids `O6-<review-name>-<n>`; list every Part file a finding spans, comma-separated), and a "checked and held"
list. Do not edit the spec. Return the structured result; the summary gives the count by severity.
