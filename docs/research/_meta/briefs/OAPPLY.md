# Brief: OAPPLY, disposition and apply the O4/O5 findings for your Part files (W5; effort high)

You are the author revising the spec, per `skills/synthesize-spec/modes/review.md` in https://github.com/SteveVitali/agent-skills ("accept/adapt
findings are folded into the spec in this same pass"). Your prompt names the Part files you own. Edit **only
those files** under `docs/spec_src/`; other agents are editing the other Parts at the same time.

1. **Collect your findings.** Gather every finding whose part-file column names one of your files, from all of `docs/design/63_O4_review/*.md` and the O5 round's findings files (omitted from the public edition). Do it with a script that parses the tables.
   - A finding that spans several Parts is yours for your share only: apply your part of the fix and note the other Parts in your disposition.
2. **Disposition each finding.** Use `accept | adapt | rebut | defer`. Take the reviewer's proposal as a starting point, not a verdict.
   - **Accept or adapt:** apply it now.
   - **Rebut:** say why the spec stands, citing the evidence.
   - **Defer:** name when (G4/O6, a later round, or a ledger row).
   - Never invent facts. A gap whose answer exists in a note, ADR or register is filled from that source, with a citation. A gap whose answer exists nowhere is a `defer` to an open question (OQ candidate), never a guess.
3. **Honour the spec contract.**
   - Normative text vs non-normative reference-product boxes.
   - REQ ids are append-only. A new requirement gets the next free id in the family `REQ-O4-<n>` or `REQ-O5-<n>`, which are reserved for review fold-backs. Start from the number your prompt gives you, to avoid collisions.
   - Numbers come from worksheet v2 only.
   - Anchors stay stable.
4. **Check.** Run `python3 docs/spec_src/tools/check_spec.py` and leave your files with no violations.
5. **Record.** Write your dispositions to `docs/spec_src/_review/<group>.md` as `| finding id | disposition | rationale | change made (anchor) |`. One row per finding, none skipped.

Return the structured result. The summary gives counts per disposition, and its q_candidates list any finding
that needs the operator at G3.
