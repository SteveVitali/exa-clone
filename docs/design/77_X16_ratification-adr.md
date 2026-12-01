# 77_X16 — Ratification ADR (ADR-080): Q-46 and Q-47 recorded, X14's flips and X15's parity items applied, ADR-076…079 Accepted

**Stream:** X (convergence; ratification, round 3)
**Ledger rows covered:** X16 (Q-46 (a)–(h), Q-47 (1)–(17); the flips of `76_X14`; the parity items of row X15)
**Researched:** 2026-12-01
**Author:** row worker X16 (Claude Opus 5.5)
**Depends on notes:** `76_X14` (D1–D3, §5, §6, Open questions 3); `73_X13` (Open questions 1); `11_B1` D2; ADR-035, ADR-042, ADR-047, ADR-049, ADR-050, ADR-053, ADR-054, ADR-075, ADR-076, ADR-077, ADR-078, ADR-079; ledger §Q rows Q-5, Q-25, Q-33, Q-37, Q-38, Q-43, Q-44, Q-45, Q-46, Q-47; the open-questions, conflicts, invariants, claims and risks registers; Appendix E (§E.5 round-2 deferrals); the Part anchors in §Spec allocation
**Confidence overall:** high for the recording, because each item quotes the ruling and the ADR text it changes, read in this session. Medium for two readings this row had to make: item 5's reach into legal-hold exports, and item 28's billing flip. Both are returned as q-candidates.
**Public edition:** row X15's live-API record is omitted, and the items that cited it rest on the reference's documentation or on design choices, as ADR-080 now reads (Q-51; ADR-081 item 2). Q-50 later narrowed D2 (ADR-081 item 1).

## Verdict

ADR-080 (`docs/adr/ADR-080-ratification-q46-q47.md`, Accepted) records **34 items**:

- 8 for Q-46;
- 17 for Q-47;
- 4 for X15's items;
- 3 for X14's flips;
- 1 for X14's keep-reasons and parity gaps;
- 1 for the worksheet version.

What else this row changed:

- **Amended ADRs.** Twelve ADRs carry an appended `Amended by: ADR-080 (item n)` line: ADR-035, -042, -047, -049, -050, -053, -054, -075, -076, -077, -078 and -079. Their own text is unchanged.
- **Statuses.** ADR-076…079 moved from Proposed to Accepted (status lines only).
- **Index.** The ADR index was regenerated with the build-memory `adr-index.sh docs/adr`. The build-memory check reports no violations and 0 warnings, and no ADR is left Proposed.

Four outcomes need attention:

1. **Q-46(e) reverses the hold default.**
   - A tenant's own document, corpus or team delete hides the content at once. It purges the bytes and destroys the corpus key within 24 h, and no CT-364 or §512(g) hold defers it.
   - Applied literally, the purge also reaches a class-27 legal-hold export of those bytes, including a §2258A preservation capture (REQ-K3-20).
   - This is recorded as risk RK-X16-1 and counsel item OQ-497, and not argued (D2). Q-50 later narrowed it: legal preservation obligations survive the delete (ADR-081 item 1).
2. **The clone's zero-priced empty gate has no stated safety or correctness reason.**
   - An Answer about a fictional company is exactly REQ-I1-14's empty-gate fixture, which ADR-047 item 1 zero-prices.
   - The pricing page lists `/answer` at a flat price per request with no exemption stated (S-052), and no ADR gives a safety or correctness reason for the zero price (Q-51; ADR-081).
   - ADR-080 item 28 flips it under Q-46(b) (D1).
3. **Q-47(13) mints four open questions:** OQ-493 (path-prefix probe depth, working cap 8), OQ-494 (contracts-register transport column), OQ-495 (worksheet v5 Answer-alias and lane-target lines) and OQ-496 (the KE base reader). Item 5 adds OQ-497.
4. **No new requirement is emitted.** Every testable change amends an existing REQ (§Spec requirements emitted).

## 1. ADR-080 at a glance

| Item | Ruling or source | ADR text amended (old → new in ADR-080) | Effect |
|---|---|---|---|
| 1 | Q-46(a); `76_X14` D1 | ADR-076 item 1, Consequences, Alternatives, the ADR-035 revisit trigger; INV-116 | the ≤ 5 copy cap is lifted in `compat`; `extended` unchanged |
| 2 | Q-46(b) | ADR-076 item 7 (so ADR-042 item 1) | parity is a general rule: a divergence keeps only an ADR-stated safety or correctness reason |
| 3 | Q-46(c); CF-266 | INV-18 | new values of open sets may appear in `compat`; `PACKAGE_UNKNOWN` stays `extended`-only |
| 4 | Q-46(d) | none | row X15's parity checks (record omitted; Q-51, ADR-081) |
| 5 | Q-46(e) | ADR-077 item 7; ADR-053 item 1; INV-186 | a tenant's own delete outranks every hold (≤ 24 h purge and key destruction); narrowed by Q-50, ADR-081 item 1 |
| 6–8 | Q-46(f)–(h) | by reference (ADR-077 items 8, 7, 5) | ZDR corpora; three bases reach uploads (counsel open); per-key defaults in `compat` |
| 9 | Q-47(1) | ADR-050 item 3 | a usage-reserved page is never a Websets item |
| 10 | Q-47(2) | ADR-077 item 6 | tenant KE scope: timestamp pins only, no tenant bases |
| 11 | Q-47(3) | ADR-079 item 6 | base pins become timestamp pins with checkpoint and re-pin until OQ-496 |
| 12 | Q-47(4) | ADR-077 item 9 | document deletes during a home loss are accepted in us-east4 and merged at heal |
| 13 | Q-47(5) | ADR-049 item 3; ADR-077 item 7 | copy class 35 (corpus stores) with receipts; job-output quotes purged ≤ 24 h |
| 14 | Q-47(6) | ADR-077 item 1 | a tenant fetch writes no public record and may read a fresh public copy |
| 15 | Q-47(7) | ADR-077 items 2 and 13 | one pool node per region at S7; replicas, shards and dedicated nodes at S8 |
| 16 | Q-47(8) | ADR-077 item 5 | `lite`: explicit `corpora` is a 400; `defaultCorpora` are skipped with `CORPORA_SKIPPED` |
| 17 | Q-47(9) | ADR-078 items 1, 4, 5, 9 and 10 (labels) | X10 defaults ratified; thresholds PROPOSED until measured |
| 18 | Q-47(10) | ADR-079 item 9 (ratified as written) | catch-up drains may borrow the long-tail share |
| 19–20 | Q-47(11)–(12) | by reference | tenant corpora stay a scenario column; façade defaults stay declared |
| 21 | Q-47(13) | none | OQ-493…496 minted |
| 22 | Q-47(14) | — | *(omitted from the public edition)* |
| 23 | Q-47(15) | ADR-076 item 10 and Consequences | size bands re-baselined; homonym cleanup becomes build tooling |
| 24 | Q-47(16) | none | Part XIII tenant walk and the v4 spillover (O9), with OQ-374 closed by them |
| 25 | Q-47(17) | status lines of ADR-076…079 | Accepted |
| 26 | row X15; `72_X12` F1 | ADR-076 items 8 and 11 (iv) | `/context` stays in the archived shape, documented as deprecated, not removed; OQ-471 closes |
| 27 | row X15; Q-46(a) | ADR-076 item 11 (i) | uncapped emission, a design choice; OQ-472 closes |
| 28 | row X15; S-052; Q-46(b) | ADR-047 item 1; ADR-076 item 2 and Alternatives | the empty-gate Answer bills `answer.request{model}`; `compat` lists its retrieved results uncited |
| 29 | row X15; S-049; Q-46(b) | ADR-076 item 5 | `[n]` → `citations[n-1]`, a design choice; OQ-X8-3 (OQ-457) resolved |
| 30–32 | `76_X14` D1–D3 | ADR-035 item 7 and Alternatives (D2); none for D3 | Find Similar excludes only the source `doc_key` in `compat`; Batch `limit` unbounded |
| 33 | `76_X14` §5.4, §6 | none (cites `11_B1` D2) | brand-neutral names keep a provenance-correctness reason; G1 `SNAPSHOT_NOT_IN_CONTRACT`; G2 token-value aliases; E4 `confidence` row |
| 34 | `73_X13` OQ 1; CF-264 | ADR-054 item 8; ADR-075 item 7 | worksheet v4 is current; the measured mix is v5 |

## 2. Decisions this row had to make

### D1 — The empty-gate Answer bills `answer.request{model}` (ADR-080 item 28)

**Decision:**
- An empty-gate Answer (REQ-I1-14: no pack segment clears the relevance floor, so no LLM call is made) bills `answer.request{model}`, in both profiles.
- In `compat`, its `citations[]` lists the results its Search returned, none cited, and `answer` carries no markers.
- The gate itself, and the deterministic template, are unchanged.

**Options considered:**
- (a) Keep the zero price (ADR-047 item 1; ADR-076 item 2).
- (b) **Bill the request (chosen).**
- (c) Bill only in `compat`.

**Why not the others:**
- (a) The documented per-request price states no exemption (S-052; `72_X12` F4), and ADR-076's own revisit trigger names this case (item 11 (ii)) (Q-51; ADR-081). ADR-047's reason, "it made no LLM call", is a cost argument, and Q-46(b) keeps a divergence only for a safety or correctness reason.
- (c) Prices are one price-book row (CT-372), and a per-profile price would make one request cost two amounts.

**Invariant:** INV-6: the request has a durable owner and is metered once. INV-127 is unaffected, because uncited citations are not statements.
**Failure mode:** Customers read a charge for "nothing found" as unfair. *Mitigation:* this is the documented price row. An empty *Search* stays zero-priced under rule (vii), a design choice under Q-44(e).
**Evidence:** S-052 (the pricing page; `72_X12` F4); REQ-I1-14 (§X.1.2: "a fictional-entity fixture makes zero gateway calls"); ADR-047 item 1, bullet 2; ADR-076 item 2, its Alternatives and its Revisit trigger. All read 2026-12-01 between 02:00Z and 02:21Z.
**Outline delta:** CORRECTS row X15's reading of ADR-047 item 1: the half for an answer that made a synthesis call stands, and the empty-gate half flips.

### D2 — The reach of "tenant delete always wins" (ADR-080 item 5)

**Decision:** Q-46(e) applies as written.
- A tenant's own document, corpus or team delete purges every registered copy of the tenant-uploaded bytes, and destroys the corpus key, ≤ 24 h after acceptance:
  - class 35 (corpus stores);
  - class 21's quotes in stored job outputs;
  - a class-27 legal-hold export of those bytes.
- No CT-364 legal hold and no §512(g) put-back hold defers this.
- Holds keep every other reach:
  - another basis's purge, such as a `legal_takedown` of a document the tenant has not deleted;
  - public content;
  - a deleted team's other tenant-scoped stores (REQ-J2-19), which hold no tenant-uploaded content;
  - the legal-records store (ADR-053 item 3).

**Options considered:**
- (a) Holds defer the purge (the W6 working default; REQ-X9-13 and -14 as amended by O6).
- (b) **A tenant's own delete outranks every hold, including hold exports (chosen; Q-46(e)).**
- (c) The same, but sparing class-27 exports or §2258A preservation captures.

**Why not the others:**
- (a) is reversed by the ruling.
- (c) would let a hold keep the bytes. A hold is met only by a scoped export (ADR-053 item 9), so sparing exports contradicts "whatever legal or §512(g) holds exist". Whether a statutory duty overrides this is for counsel (OQ-497) and then the operator, not for this ADR.

**Invariant:** INV-186 (new scope): no hold overrides a tenant's own delete of tenant-uploaded content. INV-4: the content is invisible from RM1 or LT2.
**Failure mode:** A preservation duty applies to a tenant upload that the tenant then deletes. *Exposure:* a sealed §2258A capture (REQ-K3-20, one-year `LegalHold`; §XII.3.7.4 lists "`csam` preservation | 18 U.S.C. §2258A"), or a court-ordered preservation, is purged within 24 h. *Control:* RK-X16-1 and OQ-497, a counsel review before S7 (when C3 corpora ship). The legal sufficiency is UNVERIFIED: no counsel source was read.
**Evidence:** the Q-46(e) row (ledger §Q); ADR-053 items 1, 3 and 9; INV-186; REQ-K3-20, REQ-K3-21 and their scope notes (§XII.3.2); §XII.3.7.4; REQ-X9-13 and -14 with their O6 sub-bullets (§XI.3.2); §VI.5.5's class 27 row ("purge unless under legal hold").
**Outline delta:** EXTENDS ADR-077 item 7 and CONTRADICTS the O6-consistency-separation-1 amendments, by ruling.
**Later ruling (public edition):** Q-50 (2026-12-01; ADR-081 item 1) narrowed this decision. A copy under a legal preservation obligation (a court order, subpoena or other legal process; 18 U.S.C. §2258A(h) or a §2703(f) request; a litigation hold the operator is legally obliged to keep) survives the tenant's delete, sealed in the legal-records store and re-encrypted under that store's key, so the corpus key is still destroyed ≤ 24 h. Only holds with no legal obligation behind them lose to the delete.

### D3 — The warning for skipped default corpora on `lite` (ADR-080 item 16)

**Decision:** The warning is named `CORPORA_SKIPPED`, with `details{tier: "lite", corpora: n}`. It is a new CT-048 warning code, emitted on Search in both profiles under Q-46(c).
- Q-47(8) requires "a warning" but names none.
- Existing codes do not fit: `IGNORED_FIELD` names a request field, and here no field was sent; `CORPUS_PARTIAL` means a corpus missed its deadline.

**Invariant:** INV-8: an omission that changes what the caller receives is disclosed.
**Failure mode:** A client keyed to `CORPUS_PARTIAL` misses the skip. *Mitigation:* warning sets are open (CL-853), and clients log unknown codes.

### D4 — One open question per Q-47(13) item (ADR-080 item 21)

**Decision:** Four ids are minted from the register's next free id (OQ-492 is the last): OQ-493, OQ-494, OQ-495 and OQ-496. Item 5's counsel item takes OQ-497.
- The "Answer-alias and lane-target worksheet lines" are one gap: one source (O2-II-1, §II.6), one owner (the B2 worksheet) and one resolving version (v5). They take one id.
- The coordinator may split OQ-495 when it folds.

## 3. Checks run

- The build-memory `adr-index.sh docs/adr` (run with the `docs/adr` argument): wrote `docs/adr/README.md`. ADR-076…079 read "Accepted (G4 ratification, Q-47(17), 2026-12-01; …)", ADR-080 reads Accepted, and no row reads Proposed.
- The build-memory `check-build-memory.sh . --planning docs/research-ledger.md` (AGENTS.md's freshness check): "no violations (0 warning(s))".
- Q-37 scrub of this note and ADR-080: no local absolute paths, and no personal data. No Exa API call was made, and the key was not read.

## Spec allocation

Row O9 patches these anchors. "Item n" means ADR-080 item n, whose text gives the new wording. Appendices B and E are regenerated, not hand-edited.

| Part file | anchor | change |
|---|---|---|
| `docs/spec_src/01_I_charter.md` | §I.7 Search "syndicated near-duplicates"; §I.6.3; §I.7 Find Similar row; §I.3.8; §I.7 Batch row; REQ-B1-20 | items 1, 31 and 32: `76_X14` §5.1 A1, §5.2 and §5.3 texts |
| `docs/spec_src/01_I_charter.md` | §I.2 precedence paragraph ("Whether every existing §I.7 delta is re-audited … is a G4 question"); REQ-B1-01's O6-consistency-separation-8 sub-bullet | item 2: "re-audited in round 3 (`76_X14`; ADR-080 items 2 and 30–33)"; the general rule |
| `docs/spec_src/01_I_charter.md` | §I.2 `compat` bullet ("… the default reading, for G4"); §I.3.9 table (`STALE_CONTENT{scope: entities}` row label "for G4"; new `CORPORA_SKIPPED` row) | item 3: the label becomes Q-46(c); add the code (D3) |
| `docs/spec_src/01_I_charter.md` | §I.6.1 `lite` row and its O6-consistency-separation-3 amendment (REQ-A3-04, REQ-B1-34); §I.6.16 Search row ("every tier") | item 16: `corpora`/`includePublic` leave `lite`'s allow-list (400 in both profiles); `defaultCorpora` skipped with `CORPORA_SKIPPED`; "every tier except `lite`" |
| `docs/spec_src/01_I_charter.md` | §I.3.3 "Answer specifics" sentence; REQ-B1-09 (new sub-bullet); §I.6.4 "Billing:" sentence | item 28: the empty-gate Answer bills `answer.request{model}`; rule (vii) stays Search-only |
| `docs/spec_src/01_I_charter.md` | §I.6.8 (code context) | item 26: the deprecated status and the archived shape stand (the live-call wording is omitted; Q-51, ADR-081) |
| `docs/spec_src/01_I_charter.md` | §I.6.9; REQ-B1-50 | item 33 G1: `403 SNAPSHOT_NOT_IN_CONTRACT`; one gate test |
| `docs/spec_src/01_I_charter.md` | §I.2 beta tokens; REQ-B1-32 | item 33 G2: reference token values are aliases, with `ALIASED_VALUE`; one row per beta feature |
| `docs/spec_src/01_I_charter.md` | §I.7 rows 31 and 47 (reason cells); §I.7 new row after "Answer · insufficient evidence"; §I.7 "undated render-on-request URL" label | item 33: cite ADR-080 item 33 (`11_B1` D2); the E4 `grounding[].confidence` row; `76_X14`'s label text |
| `docs/spec_src/00_front-matter.md` | §0.3 row 14 | item 1: `76_X14` A10 |
| `docs/spec_src/02_II_requirements-capacity.md` | §II.6 "GAP (q_candidate O2-II-1)" | item 21: becomes OQ-495 (worksheet v5) |
| `docs/spec_src/03_III_architecture.md` | §III.5 LT3 row ("under a CT-364 legal hold … the clock starts at hold expiry") | item 5: no hold defers LT3 |
| `docs/spec_src/03_III_architecture.md` | §III.9 REQ-X11-06 (new sub-bullet); §III.9.1 CT-072 row ("pinned K (timestamp, or base + timestamp)"); §III.9.2 "Tenant deletes on every page" (the G4 sentence) | items 10 and 11: `scope.tenant` reads are timestamp-only; base-pin requests are served by timestamp pin + checkpoint + re-pin (REQ-I3-06) until OQ-496, disclosed by `pin_kind` |
| `docs/spec_src/03_III_architecture.md` | §III.10.1 "Matching" (GAP-III-4); §III.15.3 (GAP-III-3) | item 21: OQ-493 (working cap 8, PROPOSED); OQ-494 |
| `docs/spec_src/03_III_architecture.md` | §III.14.3 rows 18 and 186 (row 116 needs no change, `76_X14` §5.1) | items 3 and 5: the INV-18 text; row 186's parenthesis |
| `docs/spec_src/04_IV_acquisition.md` | §IV REQ-C6-03 tenant-private clause | item 14: may read a fresh public copy, read-only, under C6's reuse rule; writes no public record |
| `docs/spec_src/05_V_processing.md` | §V.3.7.2 | item 1: `76_X14` A2 |
| `docs/spec_src/06_VI_data-platform.md` | §VI.5.5 "Copy classes" line ("classes 31–34 added by ADR-049"); the CT-161 registry table (new row 35; rows 21 and 27); the "Tenant corpus stores (C3) are not CT-161 classes" paragraph | item 13: class 35 and its receipts; class 21 removes tenant-document quotes ≤ 24 h; class 27 adds "a tenant's own delete purges its uploaded bytes regardless (item 5)"; the paragraph is replaced |
| `docs/spec_src/07_VII_knowledge-engine.md` | §VII.5.5 "Tenant partitions" ("Whether tenant partitions keep retained bases … is a G4 question"); §VII.5.7 DD-4 ("That is a G4 question (O6-ke-hybrid-2)") | items 10 and 11: no tenant bases; timestamp pin + checkpoint + re-pin until the base reader (OQ-496) |
| `docs/spec_src/09_IX_retrieval-serving.md` | §IX.3.2 REQ-H3-08 and REQ-H3-20; §IX.3.7 DD-3; §IX.3.9; §IX.3.12 | items 1 and 31: `76_X14` A3–A6 and the REQ-H3-20 sub-bullet |
| `docs/spec_src/09_IX_retrieval-serving.md` | §IX.2.6 "Tenant-private corpora" ("On every tier, `lite` included") | item 16: every tier except `lite` |
| `docs/spec_src/10_X_agentic-products.md` | §X.1.2 REQ-X8-2 (the ruling sub-bullet; new empty-gate sub-bullet); §X.1.8 trade-off row "An empty-gate answer billed like a synthesis" | items 29 and 28: drop "still inferred from order"; the empty gate's `compat` `citations[]`; the row becomes "billed `answer.request{model}` at the documented per-request price; no LLM call, so COGS only" |
| `docs/spec_src/10_X_agentic-products.md` | §X.3.6 "Usage gate on verification and enrichment inputs" (GAP sentence) | item 9: a reserved candidate never becomes an item |
| `docs/spec_src/11_XI_platform-shell.md` | §XI.3.1 Search row ("every tier", "on `lite` too"); §XI.3.2 REQ-X9-02; §XI.3.7 DD2 reserved slots ("5 of `lite`'s 22") | item 16 |
| `docs/spec_src/11_XI_platform-shell.md` | §XI.3.2 REQ-X9-13 (the O6-consistency-separation-1 sub-bullet; "held documents excluded" and the quote-purge "G4 question" in the O6-e2e-crawl-2 sub-bullet), REQ-X9-14 (the O6-consistency-separation-1 sub-bullet), REQ-X9-15 (the put-back sub-bullet gains "unless the tenant deletes the document"); §XI.3.7 "Legal holds" bullet and corpus purge bullet ("A CT-364 legal hold defers the purge"); §XI.3.12 rows REQ-X9-13 and REQ-X9-14 | items 5 and 13: holds never defer a tenant's own delete; quotes purged ≤ 24 h; class-35 receipts; held-document and held-corpus acceptance cells become "purged and shredded ≤ 24 h whatever hold exists" |
| `docs/spec_src/11_XI_platform-shell.md` | §XI.3.2 REQ-X9-20 (the "G4 question" sentence); §XI.3.9 X9-FD-6 | item 12: region-originated tombstones in us-east4, merged at heal and applied by home before it serves |
| `docs/spec_src/11_XI_platform-shell.md` | §XI.3.2 REQ-X9-26 (the "Whether the fetch may serve a public head …" sentence); REQ-X9-17 | items 14 and 10 |
| `docs/spec_src/11_XI_platform-shell.md` | §XI.3.7 "ZDR and compliance profiles" ("the working default of `69_X9` Open question 1"); §XI.3.8 ZDR row | item 6: the label becomes Q-46(f) |
| `docs/spec_src/12_XII_cross-cutting.md` | §XII.3.2 REQ-K3-09 and REQ-K3-21 scope notes; REQ-X2-63 (new acceptance) | items 5 and 9 |
| `docs/spec_src/12_XII_cross-cutting.md` | §XII.3.7.4 rows "public bases reaching a tenant's uploads" and "legal holds and put-back holds on a tenant's corpus"; the bullets "Holds reach corpus stores …" and "This is a product-policy reading … at G4" | items 5 and 7: ruled by Q-46(e) and (g); counsel open (OQ-478, OQ-497) |
| `docs/spec_src/12_XII_cross-cutting.md` | §XII.3.3 deny-set row ("which GAP-III-4 leaves open"); §XII.2.3 ("rests on the v1 read pool; OQ-374 recomputes it"); §XII.4.7.5 COGS basis ("`73_X13` D2 and its q-candidate 1") | items 21, 24 and 19: OQ-493; the v4 recompute (O9); Q-47(11) |
| `docs/spec_src/13_XIII_walkthroughs-drills.md` | §XIII.1 walk (a); a new tenant-corpus walk | items 1 and 24: `76_X14` A7; Q-47(16) |
| `docs/spec_src/_digest/*.md` | `_digest/12_XII_cross-cutting.md` legal-bases row ("holds defer byte purge … a working default for G4"); 01_I, 05_V, 09_IX and 13_XIII key decisions | items 5 and 1 (`76_X14` A11); a digest rebuild after the Parts |
| `docs/spec_src/_plan/PLAN.md` §3; `docs/spec_src/tools/check_spec.py` | Part size bands | item 23: re-baselined to measured sizes; digest ≈ 225 KB |
| `docs/spec_src/91_appendix-B_decisions.md`, `94_appendix-E_review-dispositions.md` | ADR-076…080 rows; §E.5 deferred-past-G4 rows (O4-coverage-3, GAP-III-2/-3/-4, O2-II-1, O6-ke-hybrid-2) | regenerated: Accepted statuses; the deferrals close with ADR-080 item ids or OQ-493…496 |

## Open questions

1. **OQ-497 (new): counsel review of Q-46(e).**
   - Can a tenant's own delete lawfully purge, within 24 h, a §2258A preservation capture of its upload, a court-ordered preservation export, or a litigation hold's export?
   - *Hedge:* the spec states the ruled behaviour and marks the legal sufficiency UNVERIFIED, citing RK-X16-1. Counsel reports before S7.
   - *§Q candidate:* q-candidate 1.
2. **Item 28's flip** reverses a default (ADR-047 item 1) that no operator ruling set. It follows from Q-46(b) and the documented price (S-052), but a coordinator confirmation is cheap: q-candidate 2.
3. **The base reader (OQ-496).** Until it exists, a long Websets or Monitor enumeration re-pins. Dedup on `entity_id` prevents duplicates, but an entity that changes between pins may appear in its later state, so INV-14's "no mixing" holds per pin segment only. *Hedge:* `pin_kind` discloses the pin, and RK-X16-2 tracks the gap.
4. **OQ-478's counsel half** (the reach of the public bases, Q-46(g)) stays open, with RK-304.
5. **G3 and the source-URL checks** (OQ-490, OQ-491) wait for a check made with the reference provider's written permission (ADR-081). Item 28 covers an Answer whose retrieval returns *zero* results by the same rule.
6. **Assumption stated:** OQ-374 is closed by Q-47(16)'s instruction to recompute the us-east4 spillover on worksheet v4 (row O9), as the brief lists it among the closed items. The measured headroom remains a K2 acceptance.

## Spec requirements emitted

None. Every testable change is carried by an amendment to an existing requirement:

- REQ-H3-08 (8-copy fixture), REQ-H3-20 (mobile-copy fixture), REQ-B1-20 (1,500-item page): items 1, 31 and 32;
- REQ-B1-09: the empty-gate Answer is billed (item 28). REQ-X8-2: the empty gate's `compat` citations, and the marker map ruled (items 28 and 29);
- REQ-X9-13 and REQ-X9-14: a held document or corpus is still purged and shredded ≤ 24 h, and quotes are purged ≤ 24 h (items 5 and 13). REQ-E5-24 covers class 35 (item 13);
- REQ-X9-15: the put-back hold ends on a tenant's own delete. REQ-K3-09 and REQ-K3-21: scope notes (item 5);
- REQ-X9-20: a document delete during a home loss is merged at heal (item 12). REQ-X9-26 and REQ-C6-03: the tenant fetch may read a public copy and writes no public record (item 14);
- REQ-X9-02, REQ-A3-04 and REQ-B1-34: the `lite` × corpora rows (item 16). REQ-X9-17 and REQ-X11-06: pin rules (items 10 and 11);
- REQ-X2-63: no Websets item from a reserved page (item 9);
- REQ-B1-50 (`SNAPSHOT_NOT_IN_CONTRACT`) and REQ-B1-32 (token-value aliases): item 33.

## Register deltas

- **Sources** (all repo files, kind program note, ADR or spec; E5; read 2026-12-01 between 02:00Z and 02:24Z; status `read`):
  - *(omitted from the public edition)*;
  - `docs/design/76_X14_compat-parity-sweep.md` (header, verdict, method, §3 rows 31, 32 and 47, §3.2, D1–D3, §5, §6, closing sections);
  - `docs/design/73_X13_worksheet-v4.md` (Open questions);
  - `docs/design/11_B1_product-contracts.md` (D2);
  - `docs/design/74_O6_delta-review/consistency-separation.md` (O6-consistency-separation-3), and the O6-e2e-crawl-5 record *(omitted from the public edition)*;
  - the ADRs named in the header, read by item;
  - `docs/design/capacity/capacity_output.md` (header and the scenario lines);
  - the Part anchors in §Spec allocation.
  - No web source was fetched, and no Exa API call was made.
- **Claims:**
  - CL-X16-1 (E5, VERIFIED, 2026-12-01; component: Answer billing): an Answer about a fictional company is REQ-I1-14's empty-gate fixture class, which ADR-047 item 1 zero-priced; with the documented per-request price (S-052) and no safety or correctness reason, the zero price flips under Q-46(b). Sources: S-052; §X.1.2 REQ-I1-14; ADR-047 item 1. (Reworded for the public edition; Q-51, ADR-081.)
  - *(omitted from the public edition)*
- **Glossary:**
  - `CORPORA_SKIPPED`: the warning when `lite` skips a key's default corpora (item 16).
  - *region-originated tombstone*: a corpus document delete accepted in us-east4 during a home loss and merged into home's log at heal (item 12).
  - *tenant's own delete*: a document, corpus or team delete requested by the owning tenant (basis `tenant_delete`), as distinct from a removal basis acting on tenant content (item 5).
- **Contracts:**
  - CT-048 gains `CORPORA_SKIPPED`, and its open codes appear in `compat` on Search (INV-18 as reworded).
  - CT-161 gains class 35; class 21 has a ≤ 24 h bound for tenant-document quotes; class 27 has a tenant-delete exception.
  - CT-364 `LegalHold` never defers a tenant's own delete.
  - CT-363 gains a hold-rule row for `tenant_delete`: no hold.
  - CT-072: base-pin requests are served by timestamp pin + checkpoint until OQ-496, and `scope.tenant` reads are timestamp-only.
  - CT-052 `defaultCorpora`: skipped on `lite`.
  - CT-394 (CT-X9-3, the corpus tombstone log): region-originated tombstones, merged at heal.
  - CT-031 (Answer) and CT-372 (price book): the empty-gate line is `answer.request{model}`.
- **Invariants:**
  - INV-18 is reworded (item 3; resolves CF-266).
  - INV-186's scope: it never overrides a tenant's own delete of tenant-uploaded content (item 5).
  - INV-116's `compat` clause stays uncapped (already folded from `76_X14`; ADR-080 item 1 is now the owning text).
- **Conflicts:**
  - CF-264 resolved by item 34.
  - CF-265 resolved by item 33 (G1).
  - CF-266 resolved by item 3.
  - CF-094's resolution gains "a tenant's own delete ends the tenant-hosted put-back hold for those bytes (ADR-080 item 5)".
- **Open questions:**
  - *New:*
    - OQ-493: path-prefix probe depth, working cap 8, PROPOSED, measured at build (K3/E5).
    - OQ-494: contracts-register transport column (coordinator; REQ-X1-03).
    - OQ-495: worksheet v5 lines for the non-`standard` Answer alias targets and the non-L1i lane targets (B2).
    - OQ-496: the KE base reader's page target, cost line and admission (F5).
    - OQ-497: counsel review of Q-46(e)'s reach (K3 + counsel; operator if counsel finds a duty).
  - *Closed:*
    - OQ-457 (OQ-X8-3; item 29);
    - OQ-374 (Q-47(16); recomputed on v4 by O9);
    - OQ-471, OQ-472 and OQ-473 (items 26–28);
    - OQ-474 (Q-46(c));
    - OQ-475 (Q-47(10));
    - OQ-477 and OQ-479 (Q-46(f), (h));
    - OQ-480 (Q-47(12));
    - OQ-481 (Q-47(16));
    - OQ-486 (item 34);
    - OQ-489 (Q-47(11));
    - OQ-492 (item 33, adopted);
    - OQ-248 (item 31);
    - OQ-262's probe clause (item 28);
    - OQ-121's revisit trigger (Q-46(a)).
    - The O6 deferrals that had no OQ id are closed too: O4-coverage-3 (item 9).
  - *Ruled, still partly open:*
    - OQ-478 (Q-46(g); the counsel half is open);
    - OQ-485 (Q-47(9); values PROPOSED).
  - *Still open:* OQ-476, OQ-482, OQ-483, OQ-487, OQ-488, OQ-490, OQ-491.
- **Risks:**
  - RK-X16-1: under Q-46(e), a tenant's own delete purges within 24 h a held or preserved copy of its upload, including a §2258A preservation capture (REQ-K3-20) or a court-ordered preservation export. Exposure: statutory preservation duty, spoliation or contempt. Likelihood low; impact high. Control: counsel review (OQ-497) before S7, and an operator re-ruling if counsel finds a duty. Owner K3. Status: open, accepted by operator ruling. (Later mitigated by Q-50: legal preservation obligations survive the delete; ADR-081 item 1.)
  - RK-X16-2: until OQ-496 lands, long KE enumerations re-pin. An entity that changes between pins appears in its later state, so INV-14 holds per pin segment only. Owner F5. Control: `pin_kind` disclosure and dedup on `entity_id` (REQ-I3-06).
  - RK-304 stays open (OQ-478).
- **Design inputs:** none new. OQ-495 names two worksheet v5 lines.
