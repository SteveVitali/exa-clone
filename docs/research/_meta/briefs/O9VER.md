# Brief: O9VER, verify the ratification patch (W7 / round 3; effort xhigh)

One fresh-context check that round 3 applied the ratification correctly. Run
`git diff <base>..HEAD -- docs/spec_src/` (the base commit is in your prompt) and read the changed sections plus
what they cite. Never read a whole Part or the whole spec.

Check, at least:

- Every Q-46 and Q-47 item and every X14 flip is applied as ruled (ledger §Q; ADR-080; `76_X14`), with no surviving
  text that states the old default (search for `at most 5`, `≤ 5`, `hold expires`, `pending a ruling`,
  `working default for G4`, `410`).
- Q-46(e): no normative text still lets a legal or put-back hold defer a tenant's own corpus or document delete;
  INV-186, REQ-K3-09, REQ-K3-21, LT3 and §XI.3 agree with each other.
- No new MUST contradicts an older one; restatements of the same rule agree; reference-product boxes carry no REQ id or RFC 2119
  keyword; numbers match worksheet v4 and Appendix H.
- New REQ ids (if any) are defined once, stage-tagged and have an acceptance hook; `check_spec.py` passes.

## Output

Write `docs/design/78_O9_verify.md`: a one-paragraph verdict, a findings table
`| id | severity (blocker/major/minor) | part file | anchor | finding | evidence | fix |` (ids `O9-<n>`; list every
Part file a finding spans, comma-separated), and a "checked and held" list. Do not edit the spec. Return the
structured result; the summary gives the count by severity.
