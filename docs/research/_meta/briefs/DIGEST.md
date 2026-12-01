# Brief: DIGEST, the spec digest (row O8; W5b; effort high)

The operator kept the full spec and asked for a companion digest (Q-43(d)). The whole digest is about 150 KB,
roughly 8–10 KB per Part. A reader gets the system from it in one sitting. It does not replace the spec, and it
introduces no new facts.

## Per Part you own

Write `docs/spec_src/_digest/<same basename as the Part file>`, containing:

1. **What this Part owns**, in three to five sentences.
2. **Contracts:** the CT ids this Part produces, each with its one-line interface, linked to the defining anchor.
3. **Invariants:** the INV ids it enforces, one line each.
4. **Key decisions:** the five to ten decisions that shape it. For each: the decision, the alternative rejected, and the ADR or anchor.
5. **Numbers:** the five to ten numbers that matter most, with `H:` line ids. Values must match `docs/design/capacity/capacity_output.md` exactly.
6. **Build:** the stages that build it (X4 stage ids) and its production-hardening hooks.
7. **Where to read next:** three to six anchors into the full Part.

Every claim links to its anchor in the full spec. Extract by grep and read sections selectively; never read a
whole Part in one go.

For Part 0 and the appendices, write a shorter digest of what they contain and how to use them.

**Rules:**

- No REQ definitions, and no MUST/SHOULD/MAY. Name REQ ids only by reference, as in "see REQ-C4-03".
  `check_spec.py` must not count the digest as defining requirements.
- Write only your digest files.

Return the structured result.
