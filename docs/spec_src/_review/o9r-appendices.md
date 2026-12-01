# Round-3 fix record: group appendices (generated Appendices A–E, G, H; tooling)

Ledger row O9, wave W7, round 3 (ratification apply), appendix and rebuild step. Written 2026-12-01T03:02:44Z. Findings: `docs/design/78_O9_verify.md` (ids `O9-*`). Rulings applied: ledger §Q Q-5, Q-33, Q-37, Q-43, Q-44, Q-45, Q-46 and Q-47 (Q-46 and Q-47 read in full).

**Collection.** A table parse of `78_O9_verify.md` kept each finding whose part-file cell names a generated appendix (`90_`–`94_`, `96_`, `97_`): O9-10, O9-11 and O9-12 (3 minor). Each is dispositioned here for the appendix and tooling share only. The Part shares are in `o9r-a1.md`, `o9r-a2.md` and `o9r-a3.md`.

**Counts.** 3 findings: 1 accept, 2 adapt, 0 rebut, 0 defer. O9-10 leaves one item to the coordinator (ADR-080's header lines), so §E.6.2 shows it as partly deferred.

**Where the fixes are.** Every fix is in `docs/spec_src/tools/gen_appendices.py`. No generated file was edited by hand, and no Part file, digest source, ADR or register was touched:
- `adr_index()` (Appendix B §B.3) reads the header fields from the first 40 lines, as before, but reads `- **Amended by:**` lines from the whole ADR file.
- `gen_E()` §E.6 gains a summary and an UNDISPOSITIONED list at its head, §E.6.1 (the `o9-<group>` ratification records, the table that was there before) and §E.6.2 (one row per `78_O9_verify.md` finding with its `o9r-<group>` dispositions). The new helpers are `verify_findings()`, `verify_dispositions()` (a row that a file repeats verbatim counts once), `risk_aliases()` and `register_risk_ids()`. §E.1–§E.5 are unchanged.
- `review_dispositions()` skips `o9r-` files explicitly. These files hold no O4 or O5 ids, so round-1 output is unchanged.

No REQ id was minted here.

## Dispositions

| finding id | disposition | rationale | change made (anchor) |
|---|---|---|---|
| O9-10 | adapt (ADR-080 header lines completed at the O7 close-out, `o9-close.md` Q-49(f)) | Appendix share. The generator half is fixed. `adr_index()` read only `lines[1:40]`, so it missed every `Amended by` line appended at the end of an ADR: the ADR-080 lines and also seven earlier ADR-077 lines (ADR-016, -033, -034, -041, -045, -059 and -064). It now reads them from the whole file. §B.3 lists ADR-080 as an amender of all twelve ADRs in ADR-080's `Amends` line. The count of ADRs with an `Amended by` line is now computed as 56 (it was 47). The ADR-080 row's Parts and the missing REQ ids come from ADR-080's own `Spec` and `Requirement-ids` lines. Those lines are coordinator files (`docs/adr/`), outside this group. They are deferred to the coordinator before the canonical flip (row O7): add Part VIII (§VIII.5.6) and Part XV (REQ-X4-24, MG-S7; REQ-X10-11), and REQ-B1-01, REQ-B3-26, REQ-E5-19, REQ-E5-20, REQ-F5-25, REQ-K3-05, REQ-K3-20, REQ-O6-202, REQ-X1-01, REQ-X4-24 and REQ-X10-11 (the lists from `o9r-a2.md` and `o9r-a3.md`). Appendix B picks them up on the next generation | `gen_appendices.py` `adr_index()`; §B.3 amender column and count |
| O9-11 | accept | Appendix share. §B.4 row 16 is copied from Part 0 §0.3, which group a1 fixed (RK-X16-1 → RK-312), so regenerating removes Appendix B's one RK-X16 citation. In Appendix E, the §E.6.1 records quote the `o9-<group>` texts, which cite the row-local ids. The generator now reads each alias from the risks register (`docs/research/registers/risks.md`, rows RK-312 and RK-313, which keep the local ids as aliases) and prints the register id in place of the alias. A text that records the replacement itself ("RK-X16-1 → RK-312", "… as RK-312") is left as written, and §E.6.2 quotes the dispositions verbatim, because they describe the alias | `gen_appendices.py` `risk_aliases()`, `register_risk_ids()`; §B.4 row 16; §E.6.1 |
| O9-12 | adapt | Appendix share: §E.6.2 lists O9-12 with group a3's disposition and this row. *(omitted from the public edition)* | `gen_appendices.py` `gen_E()`; §E.6 head and §E.6.2 |

## Not collected

O9-1 (major) names only digest sources (`docs/spec_src/_digest/`), which belong to no fix group and are outside this group's files. It has no `o9r-` disposition yet, so §E.6 lists it as UNDISPOSITIONED until the digest step records one.

## q-candidates for the coordinator

1. **ADR-080 header lines (O9-10):** extend the `Spec` line with Part VIII and Part XV and the `Requirement-ids` line with the eleven REQ ids above, then regenerate Appendix B.
2. **REQ-L2-10 (O9-12):** record the dated re-fetch line, or mint an open-question id that re-dates the acceptance.
3. **O9-1:** the digest step writes its disposition (an `o9r-` file naming O9-1), which clears §E.6's UNDISPOSITIONED row on regeneration.

**Check.** `req_inventory.py` ran clean (1,689 live ids, 1,704 in all). `gen_appendices.py` regenerated Appendices A–E, G and H. Appendix B lists 46 §Q rows through Q-47 and ADR-001…ADR-080, all 80 `Accepted` as read from the files, with 56 that carry an `Amended by` line, at 44.8 KB (target 20–45). Appendix E §E.6 holds 142 record rows in §E.6.1 and 13 finding rows in §E.6.2 (21 group shares: 12 accept, 8 adapt, 1 rebut, 0 defer), with 1 UNDISPOSITIONED (O9-1, the digest), at 184.2 KB (target 60–222). §E.1–§E.5 counts are unchanged. `BUILD.sh` wrote `docs/exa-clone-spec.md` (3,276,506 bytes). `BUILD.sh --check` reports the spec and the digest current, and `check_spec.py` reports OK (1,689/1,689 defined/allocated; homonyms 384, warn-only). The added text contains no local absolute path and no personal data (Q-37). No Exa API key was read and no Exa API call was made.
