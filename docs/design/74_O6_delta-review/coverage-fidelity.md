# O6 delta review: lens `coverage-fidelity`

- **Row:** O6 (wave W6, round 2), lens `coverage-fidelity`. Brief: `docs/research/_meta/briefs/O6REV.md`. Mode: `synthesize-spec` review, delta-only.
- **Reviewed:** `git diff 89a5312..HEAD -- docs/spec_src/` (48 files, +2,782 / −568), plus the sections the diff touches and what they cite. Everything was navigated by grep and line ranges; no whole Part was read.
  - The five round-2 notes (`69_X9` … `73_X13`): their *Spec allocation*, *Spec requirements emitted*, impact and changed-line tables, and the D-sections the findings name.
  - ADR-076 … ADR-079. No ADR-080 exists.
  - `docs/spec_src/_review/o6-g1.md` … `o6-g6.md` and the round-1 `appendices.md`.
  - Appendix E §E.3–§E.5, Appendix A, Appendix B §B.3 and Appendix H.
  - `docs/spec_src/tools/gen_appendices.py` (the GAP scan only).
  - Ledger §Q: Q-5, Q-33, Q-37, Q-38, Q-43, Q-44 and Q-45.
- **Tools run:**
  - `python3 docs/spec_src/tools/check_spec.py`: OK. 1,687 of 1,687 live ids are defined. The homonym lint warns on 429 bare uses (warn-only). There are 18 size warnings.
  - Ad hoc scripts, not committed:
    - a verbatim comparison of the 63 round-2 REQ definitions against their notes;
    - level and stage agreement with Appendix A and with the item-12 rows;
    - resolution of every drill and fixture id that a new REQ cites;
    - every `H:<id>` in the Parts checked against Appendix H;
    - a check that each deferred share has a §E.5 record;
    - a scan of the Parts' GAP markers against §E.4;
    - a scan for "worksheet v3".
- **Written:** 2026-12-01T00:06:26Z. The spec was not edited.

## Verdict

Round 2 delivers the coverage it promised, with no blocker.

- **The new ids.** All 63 are present: X9 30, X10 15, X11 15 and X13 3.
  - Each is defined once, at the home its note allocates, and verbatim. The only additions are source and trace annotations and bracketed spec anchors.
  - Each carries the note's level and stage tag, and Appendix A agrees.
  - Each has an acceptance hook. 54 have item-12 rows whose stage cells match their tags. The 9 homed outside a subsystem section (§I.8, §II.7, §II.8, §III.7, §III.9, §XV.3, §XV.10) carry an inline *Acceptance:*.
  - There are no REQ-X12 ids (ADR-076 amends existing REQs) and no REQ-O6 ids yet, both as expected.
- **Round 1's deferrals.** Every one of the 34 deferred or partly deferred findings now shows a round-2 status.
- **The rulings.** Q-44 (a)–(e) and Q-45 (f)–(h) are applied, and no "pending the operator" label survives in the Parts.

There are two majors:

- **Worksheet v3 is still named as current.** REQ-X13-01 is a new MUST saying that no spec text names worksheet v3 as current. About 20 statements in seven Parts still do, including Part XV's "is the single source of capacity and cost numbers". REQ-X13-01's own acceptance test cannot catch them.
- *(omitted from the public edition)*

There are nine minors:

- **Record gaps:**
  - §E.4 misses five open GAP markers, because the generator matches only `GAP:` and `GAP,`.
  - The appendices group's nine deferred shares have no round-2 record.
  - Seven past-G4 deferrals carry no open-question id.
- **Small drifts from ADR-076, ADR-078 and ADR-079:**
  - §I.2's precedence wording;
  - §I.3.9 treats the compat stale-entity notice as settled, while Part IX keeps it open;
  - ADR-076 gives a quality reason, not a safety or correctness one, for the ≤ 5 expansion cap;
  - §IV.1.5 still assumes 15 crawl cells.
- **REQ-X10-11's fixture-id rule against round 2's acceptances:** six round-2 acceptances name fixtures that have no id.
- **Two new size warnings.**

## Findings

| id | severity (blocker/major/minor) | part file | anchor | finding | evidence | proposed disposition | fix |
|---|---|---|---|---|---|---|---|
| O6-coverage-fidelity-1 | major | 15_XV_build-ladder.md, 03_III_architecture.md, 07_VII_knowledge-engine.md, 08_VIII_indexing.md, 09_IX_retrieval-serving.md, 10_X_agentic-products.md, 11_XI_platform-shell.md, 02_II_requirements-capacity.md | §XV.11 "Worksheet v3 rules"; §III.1.1; §III.1.2 III-SR-1; §III.14.3 INV-191 row; §VII.1.3; §VII.2.2 (ADR-025 item 1 bullet); §VII.2.3; §VII.4.3; §VII.5.3; §VII.5.8; §VIII.3.3; §VIII.4.3; §VIII.4.7.3; §VIII.5.8; §IX.0; §IX.2.3; §IX.3.3; §X.0; §X.1.3; §XI.1.1; §XI.1.3; §II.8 REQ-X5-01 | REQ-X13-01 (MUST, `stage: spec`) requires that "No spec text names worksheet v3 as current". About 20 statements still name v3 as the current source. Its acceptance test only greps the three retired ids, so it passes while the MUST fails. The sharpest cases: (1) Part XV, which the decomposer reads first, says v3 "is the single source of capacity and cost numbers"; (2) the INV-191 register row says it "holds (worksheet v3 · price book v2 …)", while §III.14's own verdict paragraph says it holds under v4; (3) REQ-X5-01's ADR-075 bullet ("the ids cited are worksheet v3's") has no v4 supersession bullet, although REQ-X5-03 and REQ-X6-02 got one | Quotes: §XV.11 "v3 (`65_X6`, ADR-075) … is the single source of capacity and cost numbers"; §XI.1.3 "Every value is worksheet v3 (Appendix H)"; §XI.1.1 "Load is worksheet v3's design point"; §X.0 "cited `H:<id>` at worksheet v3 · price book v2"; §X.1.3 "worksheet v3 (Appendix H)"; §IX.0 "(`H:<id>`, worksheet v3 · price book v2)"; §III.1.1 "Numbers are worksheet v3 · price book v2"; §III.1.2 III-SR-1 "The N rows above take worksheet v3's values"; §VII.5.3 "worksheet v3 re-prices the fleet on GCP: 9 nodes per replica"; §VIII.3.3, §VIII.4.3, §VIII.4.7.3 and §VIII.5.8 "worksheet v3's 21 [T2 shards]". Against: §II.8 and Appendix H §H.1 pin "Worksheet v4 · price book v2"; `73_X13` §4 changes none of the values these lines quote, so only the labels are stale | accept | Write "worksheet v4" wherever the text names the current source, and keep v3 only in history or disagreement contexts. Re-lead §XV.11 with the v4 pin. Update the INV-191 row's verdict cell. Add a "*Superseded in part by worksheet v4 (REQ-X13-01)*" bullet to REQ-X5-01. Extend REQ-X13-01's acceptance, or REQ-X5-01's lint, to flag "worksheet v3" outside history and disagreement rows |
| O6-coverage-fidelity-2 | major | — | — | *(omitted from the public edition)* | — | accept (or adapt) | — |
| O6-coverage-fidelity-3 | minor | 94_appendix-E_review-dispositions.md, 02_II_requirements-capacity.md, 03_III_architecture.md | §E.4; §II.6 "GAP (q_candidate O2-II-1)"; §III.10.1 GAP-III-4; §III.14.3 GAP-III-2; §III.15.3 GAP-III-3 | §E.4 says "The Part files carry 2 `GAP` markers outside REQ definitions" and lists only §IX.3.7 and §X.3.6. Five more open markers sit in the Parts (one of them in material omitted from the public edition). All five are dispositioned (deferred past G4) only in `_review/o6-g1.md` and `o6-g6.md`. Every `GAP` must be dispositioned in Appendix E before G4, so a G4 check that reads §E.4 sees 2 of 7 | `docs/spec_src/tools/gen_appendices.py`, the §E.4 scan: `re.search(r"\bGAP[:,]", line)` misses the forms `GAP-III-n`, `GAP (q_candidate …)` and `**`GAP`**`; `_review/o6-g1.md` "GAP markers in these files" rows for O2-II-1 and GAP-III-2/-3/-4 | accept | Widen the scan to `\bGAP\b` outside REQ definitions, excluding the vocabulary uses in §0.1.2. Or let `gen_appendices.py` read the "GAP markers" tables of `_review/o6-*.md` into §E.4. Regenerate, and correct the count |
| O6-coverage-fidelity-4 | minor | 94_appendix-E_review-dispositions.md, 02_II_requirements-capacity.md, 03_III_architecture.md, 10_X_agentic-products.md | §E.5 (deferred-past-G4 rows); §II.6; §III.10.1; §III.15.3; §X.3.6 | O6PATCH task 4 says a deferral past G4 must name what it is deferred to: a build-time measurement, a K2 drill, or an open question with an id. Seven deferrals name only "the coordinator" or "no OQ id yet". They are O2-II-1 (a worksheet v5 candidate), GAP-III-4, GAP-III-3, O4-coverage-3 (q-candidate 1) and three items in material omitted from the public edition. With no id, O7 cannot present them as open §Q rows, and they can drop out at G4 | `_review/o6-g1.md` rows §II.6 O2-II-1, §III.10.1 GAP-III-4 ("no OQ id yet"), §III.15.3 GAP-III-3 ("a register change … that the coordinator owns"); `_review/o6-g4.md` O4-coverage-3 ("q-candidate 1 of this record") | accept | The coordinator mints OQ ids (or §Q candidates for G4) for the seven items and cites them in the `_review` rows and §E.5. GAP-III-2 (build time, each owner stage's harness inventory) and §IX.3.7 (REQ-G3-07's simulation, owned by §VIII.1) already name a mechanism and stay as they are |
| O6-coverage-fidelity-5 | minor | 94_appendix-E_review-dispositions.md | §E.3 rows 19 (O4-consistency-19), 28 (O4-coverage-9), 32 (O4-coverage-13), 46 (O4-decomposability-14), 92 (O5-crawl-17), 158, 161, 162 and 165 (O5-ke-query-5, -8, -9, -12); §E.5 | The appendices group had defer shares on nine findings. There is no `_review/o6-appendices.md`, so §E.5 has no round-2 row for any of these shares. §E.3 still marks each "round 2: done (§E.5)" from the other groups' rows. The substance landed when I checked it, so this is a record gap: §B.3 shows 75 Accepted and 4 Proposed; §B.1 runs to Q-45; Appendix H carries `near_dup_*`, `ke_base_*`, `ke_partition_rpcs_*`, `ke_cpu_util_*`, `ke_shadow_*` and `ke_sample_budget_*` | `docs/spec_src/_review/` holds `o6-g1.md` … `o6-g6.md` only; `appendices.md` rows 22, 26, 30, 32, 39, 42–45 (each "defer … **When:** before O7 / the next worksheet regeneration"); Appendix B §B.3 header; Appendix H §H.3 rows | accept | Add `_review/o6-appendices.md` with one row per share: action, anchor and "done". Regenerate §E.5 |
| O6-coverage-fidelity-6 | minor | 09_IX_retrieval-serving.md, 01_I_charter.md | §IX.3.7 DD-3; §I.7 Search "syndicated near-duplicates" row; REQ-H3-08 amendment | Q-44 reads compat parity strictly: where the reference and a recorded divergence disagree, the spec prefers parity "unless an ADR states a safety or correctness reason". ADR-076 item 1 caps compat's expansion at 5 members per key (PROPOSED). That keeps a collapse in compat beyond the cap, while Q-44(a) says "collapsing … happens only in the extended profile". The ground ADR-076 gives is page quality ("with no cap it floods the page"), not safety or correctness. §I.7 classifies the row C with no residual divergence noted | ADR-076 item 1 ("at most 5 per key (PROPOSED …)"; Consequences "The residual differences are ranking only: … at most 5 per key"); `72_X12` D1 "Why not the others" (b); §I.7 row "… (≤ 5) …" with fidelity C and tier C0; Q-44(a) and its parity sentence (ledger) | defer (G4) | Ask the operator at G4 whether to keep the cap as a declared residual divergence, with an X note in the §I.7 row and probe (i) as its test, or to drop it (expand up to `numResults`) under the parity reading |
| O6-coverage-fidelity-7 | minor | 01_I_charter.md, 09_IX_retrieval-serving.md | §I.3.9 row `STALE_CONTENT{scope: entities}`; §IX.5.2 REQ-H5-23 amendment | §I.3.9 states compat emission of the stale-entity notice as settled ("emitted in both profiles … because INV-8 is the correctness reason ADR-076 item 7 asks for"). Part IX's amendment of the same rule keeps it open: "whether it also appears in `compat` is `71_X11` Open question 1". So does ADR-079's revisit trigger. `71_X11`'s impact table asked §I.3.9 to say "(pending Open question 1)" | §I.3.9 row text; §IX.5.2 REQ-H5-23 "*Amended by ADR-079 items 1–2*" bullet; `71_X11` Open questions 1 and the §I.3.9 impact row; ADR-079 revisit-trigger bullet "The operator rules the compat emission of the stale-entity notice differently" | accept | Add "(default; `71_X11` Open question 1, for G4)" to the §I.3.9 row, and carry the question to G4 |
| O6-coverage-fidelity-8 | minor | 01_I_charter.md | §I.2 "Clone target and precedence" | The paragraph keeps "Observed-but-undocumented behaviour is adopted only where it is consistent with documented semantics, and then only as `extended` (…)". It then adds "It enters `compat` when …". Read in order, the two sentences contradict each other. ADR-076 item 7's new text, and REQ-B1-01's amendment bullet, give the compat condition first and then "Otherwise it enters only as `extended`" | §I.2 paragraph (quoted); ADR-076 item 7 "*New:*" bullet; §I.2 REQ-B1-01 "*Amended by ADR-076 item 7*" bullet | accept | Reword the precedence paragraph to follow ADR-076 item 7: consistent with the documented semantics; compat under the three conditions; otherwise `extended` only |
| O6-coverage-fidelity-9 | minor | 04_IV_acquisition.md | §IV.1.5 Data model (Identity bullet) | §IV.1.5 still sizes vbuckets per cell at 15 cells: "At 15 cells that is ≈ 273 vbuckets per cell, so losing one node moves 1/15 of the crawl". ADR-078 item 1 and REQ-X10-01 define 42 single-node cells, 39 of them active, with `H:vbuckets_per_cell` = 105, so one node is about 1/39. Neither `70_X10`'s nor `73_X13`'s impact table lists §IV.1.5 | §IV.1.5 (quoted); REQ-X10-01 (§IV.4.2); Appendix H `crawl_cells_active` 39.0 and `vbuckets_per_cell` 105.0; `73_X13` §5 row `crawl_cells_*` (anchors listed exclude §IV.1.5) | accept | Cite `H:crawl_cells_active` and `H:vbuckets_per_cell` (≈ 105 per active cell; one node ≈ 1/39), and keep V = 4,096 and the split rule unchanged |
| O6-coverage-fidelity-10 | minor | 15_XV_build-ladder.md, 09_IX_retrieval-serving.md, 03_III_architecture.md, 10_X_agentic-products.md, 11_XI_platform-shell.md | §XV.10 REQ-X10-11 and item 5; §IX.3.12 REQ-H3-08 row; §III.9 REQ-X11-11; §X.1.2 REQ-X8-3 / REQ-I1-24 amendment; §X.5.2 REQ-X10-13; §XI.3.2 REQ-X9-26 | REQ-X10-11 (MUST, S0) says the fixture lint "finds an id of this form [`<ROW>-FX-<n>`] for every fixture a REQ acceptance names". Only four ids are assigned. Six round-2 acceptances name fixtures with no id: a "syndicated-pair fixture" (REQ-H3-08), "a Websets fixture" (REQ-X11-11), a large-schema fixture (REQ-X8-3, REQ-I1-24), a "GC-6 fixture" (REQ-X10-13), "the REQ-C6-03 tenant-private isolation fixture" (REQ-X9-26) and "match a fixture" (§XI.3.2). §XV.10 item 5 also calls the golden corpora GC-1 and GC-3-PR "benchmark fixtures", which can never take the `-FX-` form. As written, the new REQ fails on round 2's own hooks, or it is ambiguous whether the GC-n corpora are in scope | REQ-X10-11 text; `70_X10` D10 (four ids; GC-k form rejected "because fixtures are not all corpus members"); the six acceptance texts at the anchors listed | adapt | State in REQ-X10-11's home (§XV.10) that golden-corpus members (GC-n) are catalogued by their own ids and are outside the `-FX-` form. Either assign `<ROW>-FX-<n>` ids to the five named synthetic fixtures, or record that each is assigned at its owner stage's SETUP (S0-A/S0-K), so the lint's scope is explicit |
| O6-coverage-fidelity-11 | minor | 00_front-matter.md, 91_appendix-B_decisions.md | Part 0 (size); Appendix B (size) | Round 2 pushed two files out of the size targets they met in round 1. Part 0 went from 38.4 KB to 43.4 KB (target 25–40). Appendix B went from 32.6 KB to 38.6 KB (target 20–35). Q-45(h) and ADR-076 item 10 re-baselined only C, D, E, H and the total, so `check_spec.py` now has two new size warnings | `check_spec.py` output ("00_front-matter.md:0 43 KB is outside the target 25–40 KB"; "91_appendix-B_decisions.md:0 39 KB is outside the target 20–35 KB"); round-1 sizes from `git show 89a5312:` (38.4 KB, 32.6 KB); `check_spec.py` targets dict | accept | Raise Part 0 to 25–50 KB and Appendix B to 20–45 KB in both `check_spec.py` and `PLAN.md` §3 (same rule as ADR-076 item 10), or trim §0.2's round-2 allocation paragraph, which repeats `req-allocation.csv` |

## Checked and held

- **Round-2 REQ coverage (63 ids).**
  - The ids are REQ-X9-01…30, REQ-X10-01…15, REQ-X11-01…15 and REQ-X13-01…03. Each is defined exactly once, at the home its note's *Spec allocation* gives. `req-allocation.csv` and §0.2's home list agree.
  - The texts are verbatim against each note's *Spec requirements emitted*. The only differences are appended source and trace annotations, and one bracketed citation in REQ-X9-06.
  - The level and the `stage:` tag match the note and Appendix A for all 63.
  - Item-12 rows exist for 54 ids, and their stage cells match the tags. The nine others (REQ-X9-30, REQ-X10-11, -12, REQ-X11-01, -02, -06, -11, REQ-X13-01…03) are homed outside a subsystem section and carry an inline *Acceptance:*.
- **No REQ-X12 and no REQ-O6 ids.** `72_X12` emits none, because ADR-076 amends existing REQs. PLAN R6 reserves `REQ-O6-<n>` for the O6 dispositions. Neither family appears in any Part.
- **Counts.**
  - `check_spec.py` is OK, with 1,687 of 1,687 live ids defined.
  - §0.2 says 1,702 ids, 1,687 live and 15 withdrawn (1,639 + 63).
  - §0.2's family table gives X9 30, X10 15, X11 15, X12 0 and X13 3.
- **Drills and fixtures cited by the new REQs exist in item-9 tables or the fixture text:** X9-FD-1…9, X11-FD-1…4, C1-FD-7, C3-FD-13, C4-FD-11, C5-FD-12, C6-FD-13, D3-FD-11, E1-FD-9, E4-FD-3, E5-FD-19, F2-F9, F2-F11, F5-F8, F5-F12, I5-FD-7 and J1-FD-13. J2-FX-1…3 and C1-FX-1 are in §XI.2.12, §XV.10 and §IV.1.
- **Every `H:<id>` cited in Parts 0–XV resolves to an Appendix H row.** I spot-checked these v4 values against the Parts:
  - `scenario_corpus_list` $253.9k, `scenario_corpus_committed` $128.4k, `corpus_pool_nodes_all` 22, `corpus_max_gib_per_copy` 114;
  - `bud_lite_sum` 197 ms, `bud_lite_slack` 3 ms, `bud_lite_content` 8 ms, `bud_lite_fuse` 1 ms;
  - `ke_partition_rpcs_peak` 54,625/s (57,356/s hedged), `ke_cpu_util_peak` 2.4%, `ke_cost_per_1k_queries` 0.0324, `ke_oracle_util` 37.5%, `ke_delta_budget_fill` 32.1%;
  - `cost_ke_support` $10.6k, `cost_ke_bases` $16.7k, `ke_bases_retained` 14;
  - `snapshot_cold_crossover_qps` 275.4, `crawl_cells_provisioned` and `egress_gateway_nodes_provisioned` 42, `user_conn_reserve_per_cell` 280, `ke_cursors_per_tenant_default` 200;
  - `cost_total_ex_llm` $11.6M, `_committed` $5.95M, `cost_per_1k_requests_with_llm` 1.41.
- **No v3 value that v4 changed is restated as current** outside history and disagreement rows. The values checked were $11.5M, $5.86M, $14.7M, $9.09M, $0.865, 21.9%, $378.3k, $1.59M, $2.36M, 62.1 PB, 188 ms, 150,000 sub-requests/s and ≈ 320 QPS. The retired ids (`ke_subrequests_peak`, `ke_backends_touched`, `ke_shards_touched`) appear only in history rows.
- **Round-1 deferrals.**
  - All 34 deferred or partly deferred findings in §E.3 carry a round-2 status: 14 partly deferred and 20 deferred, as in Q-44's count.
  - Each one's g1–g6 share has a §E.5 row, except the appendices shares (finding 5).
  - All of Q-45(g)'s list is present with "done": O5-crawl-3, -5, -6, -9, O5-ke-data-11, O5-ke-query-3, -4, -11, -13 and O5-end-to-end-5.
  - O4-coverage-3 and O4-separation-5's partial shares give a reason for going past G4 (finding 4 covers the ones with no id).
- **Round-1 §E.4 markers (15).**
  - Thirteen are replaced by normative text that cites the note's D-section and ADR. In Part IV: §IV.1.7.5 (`70_X10` D6), §IV.5.5 (D3) and §IV.6.7.4 (D2). In Part V: §V.3.9 (D7, D3-FD-11). Then §VII.1.3 (`71_X11` D8; REQ-X11-12), and §VII.6.12, §VIII.2.12 and §X.5.12 (`70_X10` D11; §XV.3 rows F6, G2, I5). Then §X.5.3 (D14), §X.5.7 (D12; REQ-X10-13), §XI.1.7 (D9; REQ-X10-10), §XI.2.1 (REQ-X9-28/-29) and §XI.2.12 (D10; J2-FX-1…3).
  - Two are logged and deferred with reasons: §IX.3.7 (build-time, REQ-G3-07's simulation) and §X.3.6.
  - GAP-II-2, GAP-III-1, -5, -6 and -7 are closed with citations (two more in material omitted from the public edition).
- **Q-44(a), compat parity on syndicated copies.** These places state the same per-profile emission rule as `72_X12` D1 and ADR-076 item 1:
  - §I.7's Search row, §V.3.7.2 "Why keep secondaries" and §IX.3.7 DD-3;
  - REQ-H3-08's amendment and its item-12 row, and H3-FD-2;
  - the INV-116 register row and the REQ amendment in §XIII.
  - The rule is the same everywhere: collapse before rank, `compat` expands after the rerank, and `extended` keeps `alternates[]`. The cap is finding 6.
  - ADR-035 and ADR-047 carry `Amended by: ADR-076`.
- **Q-44(b)–(d).**
  - (b) ADR-076 item 9 records the four product-policy practices. The spec states the no-special-category rule (§VII.1.2, §XII.3.7.4) and region-confined, opt-in evaluation logs (§III.12, §XII.1.2, §XI.3.7).
  - (c) Sex and gender stay evaluable (§VII.1.2, §XII.3.7.4).
  - (d) §XIV.4 row 8 reads "PostgreSQL self-run on GKE (Q-44(d))", and §XIV.5 confirms TiKV self-run with OQ-434 closed.
- **Q-44(e).**
  - Rule (vii) is ruled in §I.3.3 and in REQ-B1-09's bullet. ADR-047 item 1 is amended in §I.6.4.
  - The highlight shape and the legacy `type` pricing carry ADR-076 items 3 and 4 (§I.2, §I.6.1, §I.6.2, §IX).
  - REQ-X8-2 reads "(MUST)" in Part X and in Appendix A.
  - X7's routing and write-back defaults, X6's defaults, the MG-LIVE edges, the coarse S0 and the S5 read region stand as recorded.
  - A grep for "pending the operator", "pending a §Q", "operator candidate" and "q-candidate for G3" finds only Appendix E history rows.
- **ADR statuses.** ADR-074 and ADR-075 are Accepted in their files and in §B.3 (75 Accepted, 4 Proposed: ADR-076 … ADR-079). The Part 0 gate-status bullet agrees.
- **`/context` (Q-45(g); ADR-076 item 8; `72_X12` D6).**
  - §I.2, §I.3.1 (routes), §I.6.8, REQ-B1-49's amendment, §I.7, §I.8 (SC-016 · SC-039 row; SC-039), REQ-I5-01's amendment and its item-12 row, §X.0, §X.5.1, the §XV.1 S4 row, CT-285 and CT-055 all agree on four points:
    - the archived shape: `query` 1–2,000 characters and `tokensNum`;
    - `Deprecation: true` and C1, S4;
    - pricing as one `lite` Search;
    - a 410 only after a `Sunset` of 90 days or more.
  - The dated re-check (2026-11-30, `72_X12` F1) appears in the §X.5.13 reference-product note and in Appendix F.
- **Q-45(f), SC-031 at full depth.**
  - §XI.3.1–§XI.3.13 are present.
  - The §XI.3.12 rows reproduce `69_X9` §1.12. Two anchor references were rewritten to spec anchors.
  - The §XI.3.3 values match Appendix H.
  - `69_X9`'s impact rows were spot-checked in:
    - Part III: clocks, LT1–LT3, `TC:`, `tenant_corpus`, INV-X9-a/b/c, and CT-392…396 with their note-local aliases;
    - Part IV: REQ-C6-03 → REQ-X9-26;
    - Part V: corpus-scoped digests;
    - Part VI: §VI.1 out of scope, the §VI.3.7.2 tenant-ingest class, and §VI.5's crypto-shredding and cutover gating set;
    - Part VII: `scope.tenant`, the overlay and tenant partitions;
    - Part VIII: `TenantCorpusManifest` and one-way statistics;
    - Part IX: `w_corpus`, ⌈W/5⌉ and neutral features;
    - Part X: `zdr_eligible` and REQ-X9-18;
    - Part XII: the canary, `tenant_corpus` and the price class;
    - Part XV: S7-A…F, 14–20 tickets and the X9 hook row;
    - Appendices C, D and F.
  - REQ-X9-30's §I.8 rows (SC-031 "full (§XI.3)", S7; SC-034 "thin (REQ-X9-28/-29)") and the S5 → S7 edge are present.
- **Q-45(h).**
  - §0.3 row 4 matches `72_X12` D9.
  - §0.2's alias paragraph names `X2AS`, `X2MM` and `X2SR`.
  - The C, D, E and H targets and the 2,000–3,600 KB total are identical in `check_spec.py` and `PLAN.md` §3 (ADR-076 item 10), and C, D, E and H are now inside them.
- **`70_X10` impact rows spot-checked:**
  - Part IV: §IV.0 rule 2, the §IV.4 cell rows, §IV.3.7.3–4, §IV.5.5 and §IV.6.7.4;
  - Part V: §V.3.3 and §V.3.5 on v4 lines;
  - Part VI: the §VI.5.3 removal table, and §VI.1.2/§VI.1.7.3 on `snapshot_cold_crossover_qps`;
  - the rest: §XI.1.7 DD1 caps, §I.3.9 `PACKAGE_UNKNOWN` (`extended`), §III.15.5 CT-397/398, CT-072's `CURSOR_LIMIT_REACHED`, and §XII.2.9's drill list (D3-FD-11, C3-FD-13, C5-FD-12, C6-FD-13, J1-FD-13).
- **`71_X11` impact rows spot-checked:**
  - the §III.7 held cut (REQ-X11-01/-02);
  - the `K_floor` terms against `ke_mvcc_window_h` 1 h + `ke_stall_tolerance_h` 6 h;
  - E4-FD-3's drain, which matches D6 (0.667 days per outage day; ≈ 6 days for 9);
  - §VII.2.3, §VII.5.3 and §VII.5.5 on v4 lines.
- **`73_X13`.** REQ-X13-02 holds: Appendix H labels the corpus group "Scenario column (outside the base)". §II.7 and §XI.3.3 keep it outside `H:cost_total_ex_llm`.
- **Q-5 and Q-37.**
  - The new normative text cites the reference's documented contract for the façades and `/context` as E2 or dated captures. The probes it names are read-only and, since Q-51, run only with the reference provider's written permission (ADR-081).
  - This review cites no personal data and no local absolute path.

## q-candidates for G4

1. Keep ADR-076 item 1's ≤ 5 compat expansion cap as a declared residual divergence, or drop it under Q-44's parity reading (finding 6).
2. Compat emission of `STALE_CONTENT{scope: entities}` (`71_X11` Open question 1; finding 7).
3. *(omitted from the public edition)*
4. Open-question ids for the seven deferrals that name only the coordinator (finding 4).
