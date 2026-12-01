# O6 round-2 dispositions: group appendices (generated Appendices A–E, G, H; `_plan/PLAN.md`; tooling)

Worker O6-appendix-E (wave W6, ledger row O6, round 2). Written 2026-12-01T00:42:23Z. Brief: `docs/research/_meta/briefs/OAPPLY.md`, with the round-2 changes: the findings are the O6 delta review (`docs/design/74_O6_delta-review/*.md`, ids `O6-*`), and a defer names G4 or a reason it stays past G4. Rulings applied: ledger §Q Q-5, Q-33, Q-37, Q-38, Q-43, Q-44 and Q-45.

**Collection.** A table parse of the five review files kept every finding whose part-file column names a generated appendix (`90_`–`94_`, `96_`, `97_`): 7 findings, all from the coverage-fidelity review and the e2e-crawl scenario review. Each is dispositioned here for the appendix and tooling share only. The Part shares are in `o6r-a1.md`, `o6r-a2.md` and `o6r-a3.md`.

**Counts.** 7 findings: 3 accept, 4 adapt, 0 rebut, 0 defer.

**Where the fixes are.** Every appendix fix is in a generator or checker under `docs/spec_src/tools/`, never in a generated file:
- `gen_appendices.py` (Appendix E):
  - §E.4's scan now finds named and bare markers.
  - §E.5 "Round 2" has four new subsections: §E.5.1, the closure of the round-1 deferred rows; §E.5.2, the O6 findings with their dispositions from `o6r-*.md`; §E.5.3, the GAP markers, refreshed from the `o6-*.md` "GAP markers" tables and the scan; and §E.5.4, the items carried to G4. The round-1 record table is kept as §E.5.5.
  - Any finding or share with no disposition, and any round-1 defer share with no round-2 record, is listed as UNDISPOSITIONED at the top of §E.5.
  - A record that says it supersedes another group's record (same finding, same qualifier) replaces that record when the status is computed.
- `req_inventory.py`: `REVIEW_NOTES` gains `O6` → `docs/design/74_O6_delta-review`, so REQ-O6-201 and REQ-O6-202 (minted by group a2) get their review file as source. Both are now allocated and reach Appendix A.
- `check_spec.py` and `_plan/PLAN.md` §3: the Appendix B size target is raised (O6-coverage-fidelity-11).
- A new round-2 patch record, `docs/spec_src/_review/o6-appendices.md`, closes the appendix group's nine round-1 defer shares, and also covers three reopened or completed round-1 rows.

No REQ id was minted here.

## Dispositions

| finding id | disposition | rationale | change made (anchor) |
|---|---|---|---|
| O6-coverage-fidelity-2 | adapt | This group's share is the §E.5 O4-separation-5 rows, which concern REQs withdrawn in the public edition. The tooling share stands: a later record can supersede another group's record for the same finding and qualifier | `o6-appendices.md` row "O4-separation-5 / REQ-B2-17, REQ-L2-03", which supersedes `o6-g6`'s row for those ids; `gen_appendices.py` `round2_effective()`; §E.5.1, §E.5.4, §E.5.5 |
| O6-coverage-fidelity-3 | accept | The round-1 scan matched only `\bGAP[:,]`. It now also matches named markers (`GAP-<Part>-<n>`), `GAP (…)` and a bold `GAP`, outside code and REQ definition lines. It skips the vocabulary uses and the `GAP-L2-n` ids of an omitted note, and it marks a marker "closed" when the nearby text says so. §E.4's count is now computed, and the stale sentence about O4-separation-7's hook gaps is gone (those markers were removed in round 2, `o6-g3`, `o6-g4`). §E.5.3 joins each marker to its `o6-<group>` "GAP markers" row | `gen_appendices.py` `gap_scan()`, `round2_gap_records()`; §E.4; §E.5.3 |
| O6-coverage-fidelity-4 | adapt | Minting open-question ids is the coordinator's job: the registers and §Q have a single writer (AGENTS.md). This group instead makes the gap visible and checkable. The generator tests every deferral past G4 against brief O6PATCH task 4 (an OQ id, a K2 drill or a build-time measurement). §E.5.4 marks each one that names none as "needs an id", so O7 can present them as §Q rows. It marks nine rows, which cover exactly the seven items the finding lists: O2-II-1, GAP-III-3, GAP-III-4, O4-coverage-3, GAP-XVI-1, REQ-A4-09 and REQ-L3-11 (the last three concern the omitted Part XVI). Two rows repeat an item: O5-end-to-end-1 repeats GAP-III-4, and the §X.3.6 marker repeats O4-coverage-3. GAP-III-2 and §IX.3.7 name a build-time mechanism and pass | `gen_appendices.py` `DEFER_TARGET`, `defer_needs_id()`; §E.5.4 |
| O6-coverage-fidelity-5 | accept | The appendix group's nine round-1 defer shares had no round-2 record. Each was checked against its source and the regenerated appendix: §B.1 (Q-44, Q-45), the `Status` lines behind §B.3, the ledger rows X6, X7, X8, L5, O2 and O3, and worksheet v4 as printed in Appendix H. All nine are done. §E.5 now lists any round-1 defer share with no round-2 record as UNDISPOSITIONED | `docs/spec_src/_review/o6-appendices.md` (nine rows); §E.5.1; §E.5 head |
| O6-coverage-fidelity-11 | adapt | Appendix B share: the target goes to 20–45 KB (measured 38.8 KB) in `check_spec.py` `SIZE_TARGETS` and in `PLAN.md` §3, in both the table and the build table. This follows Q-45(h)'s rule that appendix targets are raised to fit generated content. Part 0's band is a Part target. Q-45(h) does not cover Part targets, and `72_X12` D8 returned the Parts' bands as an open question, so Part 0 goes to G4 with them (group a1 also left the warning) | `docs/spec_src/tools/check_spec.py`; `docs/spec_src/_plan/PLAN.md` §3 |
| O6-e2e-crawl-3 | adapt | Appendix share (§E.3 row 95 and §E.4). §E.4 now finds GAP-III-4 (see O6-coverage-fidelity-3). Row 95 (O5-end-to-end-1) is reopened through `o6-appendices.md`, so §E.3 shows "round 2: deferred past G4". The finding suggested "partly done", but this appendix's status vocabulary has no such term, so it uses the existing one. The depth itself stays deferred: no source fixes it (`o6r-a1`, defer), and the reviewer's 8 is not a sourced value | `o6-appendices.md` row O5-end-to-end-1; §E.3 row 95; §E.4; §E.5.1; §E.5.4 |
| O6-e2e-crawl-4 | accept | Appendix share (§E.3 row 98). Group a3 applied O5-end-to-end-4's Part XVI share under O6-e2e-crawl-4 (omitted from the public edition). Row 98 now carries a round-2 record and reads "round 2: done" | `o6-appendices.md` row O5-end-to-end-4; §E.3 row 98; §E.5.5 |

## q-candidates for G4 (this group)

1. **Open-question ids for the deferrals past G4 that name none** (O6-coverage-fidelity-4; the §E.5.4 rows marked "needs an id"): O2-II-1, GAP-III-3, GAP-III-4, O4-coverage-3, GAP-XVI-1, REQ-A4-09 and REQ-L3-11 (the last three concern the omitted Part XVI). The coordinator mints the ids, or the operator rules on each.
2. **The L4 lint** (O6-coverage-fidelity-2). Build it in `check_spec.py`, or ratify the recorded traces as the standing spec-gate acceptance of REQ-B2-17 and REQ-L2-03?
3. **Size bands for the Parts, Part 0 included** (O6-coverage-fidelity-11; `72_X12` D8's open question). All seventeen Part files are outside their planning bands. They are advisory warnings, which Q-45(h) did not re-baseline.
