# Brief: O6PATCH, apply the O6 delta notes and close the deferred review items (W6; effort high)

The spec passed the review gate (Q-44). Round 2 (row O6) closes what round 1 deferred. Your prompt names the Part
files you own; edit **only those files** under `docs/spec_src/`. Other agents patch the other Parts at the same
time.

## Inputs (read the allocation and impact tables first)

- `docs/design/69_X9_tenant-private-corpora.md`, `70_X10_review-gaps-crawl-platform.md`,
  `71_X11_review-gaps-ke-serving.md`, `72_X12_review-gate-amendments.md`, `73_X13_worksheet-v4.md`: each has a
  `## Spec allocation` section (REQ homes and a spec-impact table) or a downstream-impact table.
- ADR-076…080 (whichever exist) and the `Amended by` lines they added to older ADRs.
- `docs/design/capacity/capacity_output.md`, now **worksheet v4 · price book v2**: the only source for numbers.
- `docs/spec_src/94_appendix-E_review-dispositions.md`: every row whose status is `deferred` or `partly deferred`,
  and §E.4's GAP markers.
- `docs/spec_src/_plan/req-allocation.csv` (regenerated; the new REQ-X9…X13 ids now have homes) and
  `docs/spec_src/tools/check_spec.py`.
- Ledger §Q: Q-44 and Q-45.

## Tasks

1. **Fold the new REQs.** Every REQ-X9-*, REQ-X10-*, REQ-X11-*, REQ-X12-* and REQ-X13-* allocated to your files is
   defined verbatim at its home, with its stage tag, and gets a row in that section's item-12 table.
2. **Apply the impact tables** that name your files: replace each GAP marker the notes answer with the normative
   text (cite the note's D-section and the ADR); apply ADR-076's amendments (Q-44: compat parity on syndicated
   copies, the zero-priced empty Search, Exa's highlight shape, legacy `type` pricing, and the `/context` ruling);
   drop the PROPOSED or "pending a ruling" labels that Q-44 settles; put SC-031's design into its home section at
   full depth.
3. **Re-number from worksheet v4.** Every changed `H:` line X13 lists that your files cite gets its v4 value; new
   lines are cited where the deferred findings asked for them.
4. **Close your deferred rows.** For each Appendix E row with status `deferred` or `partly deferred` whose open
   share names one of your files, either close it now (from the notes above or another source; cite it) or state
   why it stays deferred past G4 and to what (a build-time measurement, a K2 drill, an open question with an id).
   Do not guess a value that no source states.
5. **Hold the contract.** Reference-product boxes stay non-normative; anchors stay stable (new subsections are appended, never
   renumbered); REQ ids are append-only; withdrawn ids are never defined. Run
   `python3 docs/spec_src/tools/check_spec.py` and leave your files with no violations.
6. **Record.** Write `docs/spec_src/_review/o6-<group>.md` with one row per round-1 finding you touched:
   `| finding id | round-1 status | round-2 action | anchor | status now (done / deferred past G4: reason) |`, and one
   row per GAP marker in your files: `| marker anchor | resolved by | status now |`.

Return the structured result. The summary gives counts per task and per file; q_candidates list anything that
needs the operator at G4.
