# O4 adversarial review: lens `fidelity`

- **Row:** O4 (wave W5b), lens `fidelity` (brief `docs/research/_meta/briefs/O4.md`).
- **Reviewed:** the assembled first draft as patched for the Q-43 re-scope, in `docs/spec_src/` (Parts I and IV–XII sampled, plus the Q-43 residue in II, III, XIII, XIV and Appendix D).
- **Rulings applied:** ledger §Q, especially Q-38, Q-39, Q-41, Q-42 and Q-43. Q-43 means GCP, no EU, and the X6, X7 and X8 notes applied.
- **Written:** 2026-11-30T20:02:12Z. The spec was not edited.

## Verdict

The draft is faithful to its decisions almost everywhere I looked.

**What holds.** ADR amendments are folded into the REQ lists with explicit "*Amended by*" lines. The worksheet-v3 numbers agree across Parts II, III, VII, VIII and XII. Nine of row X8's ten corrections reach their named anchors (row X8's note is omitted from the public edition; Q-51, ADR-081), and most of the re-scope residue is gone. No AWS product names or v2 AWS headline figures remain in the Parts. No EU region or residency remains.

**Where it drifts.** The drift sits in prose sections and in decisions that no REQ carries:

- **A withdrawn check survives in an HLD.** Part XI's edge-stage S4 still checks "the key's region" and refuses with 403. Q-43(c) and ADR-074 withdrew this, and REQ-J1-02 was already amended.
- **An operator-ruled number is missing.** Q-39(b)'s clamp allowance, and the spike rule that goes with it, appear in no normative Part.
- **Two ADR decisions are dropped:**
  - ADR-006 D1/D2's discovery-budget split, with its reserved exploration share;
  - ADR-023 item 1's identity-profile admission rule.
- **The Q-43 re-scope REQs are not placed.** REQ-X6-01…13, REQ-X7-01…04 and REQ-X8-1…3 are unallocated (the checker's 20 FAILs). As a result, Q-43(a)'s "no proprietary API on the core path" is normative only at SHOULD strength, and the Bigtable conformance run is absent.

**The rest are minor:**

- labels and cross-references in Part I's fidelity matrix;
- two switch paths that would need training under HD-9;
- a missing PROPOSED bound in ER;
- two stale price-book or AWS references;
- an X8 event correction that never reaches its contract or implementing section.

There are no blockers. Five majors should be accepted before G3.

## Findings

| id | severity | part file | anchor | finding | evidence | proposed disposition | fix |
|---|---|---|---|---|---|---|---|
| O4-fidelity-1 | major | 11_XI_platform-shell.md | §XI.1.6 (read-path step 1; ASCII pipeline sketch; mermaid node `S4`) | Edge stage S4 still "checks standing and the key's region", the sketch shows `S4 standing · key region → 403`, and the mermaid node reads "S4 standing and region". Q-43(c) withdrew region-pinned keys and `REGION_MISMATCH`. On a home loss the front door fails affinity traffic over to us-east4 (ADR-074 item 4; ADR-056). A ticket built from this HLD would refuse those requests with 403, against REQ-X7-02 and the 99.9% posture. | ADR-074 item 2 ("Withdrawn: … region-pinned keys and `403 REGION_MISMATCH`") and its REQ-J1-02 row; ADR-041 item 3 table (S4 = "team standing", `REGION_MISMATCH` withdrawn); `66_X7` §6 row 3 (lists "ADR-041 S4"); 11_XI §XI.1.2 REQ-J1-02 (already amended: "team-state refusals (S4)"); 01_I §I.7 row "region-locked keys … not adopted (Q-43(c))"; 11_XI §XI.2.5 `Team` ("no team region") | accept | Step 1: "Edge stage S4 checks team standing (`403 TEAM_BLOCKED`) and binds CT-290." Sketch: `S4  team standing → 403 TEAM_BLOCKED  ── bind CT-290`. Mermaid: `S4[S4 team standing; bind CT-290]`. |
| O4-fidelity-2 | major | 12_XII_cross-cutting.md, 11_XI_platform-shell.md, 13_XIII_walkthroughs-drills.md | §XII.3.2 (REQ-K3-26), §XII.3.7, §XII.3.9 (K3-FD-12); §XI.0 (key custody line), §XI.2.2 (REQ-J2-17), §XI.2.7 DD1; §XIII.3 (REQ-X1c-03) | Q-39(b) ruled the numbers, but the spec drops them in three ways. (a) The clamp allowance appears nowhere outside the verbatim §Q copy in Appendix B: REQ-K3-26 says only "clamps spend at once". (b) The spike rule is delegated: §XI.0 sends it to §XII.3 (K3) and REQ-J2-17 cites K3's `exposed_spike_rule`, but §XII.3 never defines it. (c) REQ-X1c-03 caps a running job at "the clamp's remaining **daily** allowance", whereas ADR-040 counts one allowance from `t_exposed`. A ticket cannot set the clamp, the spike trigger, or the FD-6 / REQ-X1c-03 acceptance bound ("spend after the mark ≤ the clamp"). | Q-39(b) ("spend clamped to min(plan floor, $5/day), revoked at 1 h"); ADR-040 item 2 ("`clamp_allowance = min(plan_floor_usd, $5)` of billable spend, counted from `t_exposed`") and item 1 (spike rule: ≥ 50% of the allowance within 10 minutes of exposure, or a public-package-registry match); ADR-040 Consequences ("at most min(plan floor, $5), plus its in-flight reservations") | accept | REQ-K3-26: "…sets `exposed` and clamps billable spend to `clamp_allowance = min(plan_floor_usd, $5)` counted from `t_exposed` (ADR-040 item 2), then revokes at 1 h…". Add to §XII.3.7.2: "**Spike rule** (`exposed_spike_rule`, K3-owned): revoke at once if the exposed credential consumes ≥ 50% of its clamp allowance within 10 min of exposure, or if the match came from a public package registry (ADR-040 item 1)." REQ-X1c-03: replace "remaining daily allowance" with "remaining clamp allowance (counted from `t_exposed`)". |
| O4-fidelity-3 | major | 04_IV_acquisition.md | §IV.1.6, §IV.1.7.2, §IV.2.2 (REQ-X2-11, REQ-X2-12), §IV.2.6 | The discovery budget's default split is dropped, and so is its exploration reservation. The spec keeps only "`robots` … at 2%" (§IV.2.3). ADR-006 D1's guarantee is missing: "the 10% exploration share stays reserved for low-prior and cold domains, so ordering by V₀ cannot starve them". REQ-X2-11 orders never-fetched URLs by prior with no reserved share. New domains with low priors then never get fetched, so their yield never raises their prior: the starvation ADR-006 rules out. | ADR-006 D1 ("The 10% exploration share of discovery stays reserved … so ordering by `V₀` cannot starve them") and D2 (split: hubs, feeds and sitemaps 5%, robots 2%, verified push 5%, re-tests 10%, exploration 10%, ranked new 68%); `15_C1` D9 (default split, "C2 consumes the split as a default") | accept | Add to §IV.2.6 (C2 owns the allocation): "**Default discovery split** (`15_C1` D9 as amended by ADR-006 D2): hubs, feeds and sitemaps 5% · robots 2% · verified push 5% · admission re-tests 10% · exploration of low-prior and cold domains 10% (reserved; never borrowed by ranked-new) · ranked new 68%. Inside ranked-new, URLs dispatch by `V₀` (ADR-006 D1)." Add a K2 metric "exploration share consumed per day" in §IV.2.11. Extend REQ-X2-11's acceptance: "the exploration share is ≥ 10% of discovery dispatches in the 10⁴-candidate fixture". |
| O4-fidelity-4 | major | 07_VII_knowledge-engine.md | §VII.3.4 (Identity profile), §VII.3.7 DD-2 and DD-4, §VII.3.2 | ADR-023 item 1's **profile rule** is dropped: "an alias or domain enters an entity's matching features only with ≥ 2 distinct CT-193 groups or a strong key". The spec carries only the merge rule (REQ-F3-11) and a looser line, "each weighted by independent provenance groups". Attach decisions read profile features without the merge rule's breadth test. One aggregator page asserting a wrong domain for a company therefore makes that domain a matching feature, and later mentions on the domain attach to the wrong entity. | ADR-023 item 1 ("**Profile rule** (amends `31_F3` D1): an alias or domain enters an entity's matching features only with ≥ 2 distinct CT-193 groups or a strong key"); ADR-022 item 5 (the alias priors count by the same groups) | accept | §VII.3.4 Identity profile: append "An alias or domain enters the profile's matching features only with ≥ 2 distinct CT-193 structural groups or a strong key (ADR-023 item 1); a single group's assertion is evidence, not a feature." DD-2: add the same sentence with INV-81. Add an acceptance line under REQ-F3-11, or a new REQ under ADR-023: "a single-group alias fixture does not attach a mention". |
| O4-fidelity-5 | major | 02_II_requirements-capacity.md, 03_III_architecture.md, 08_VIII_indexing.md, 10_X_agentic-products.md, 12_XII_cross-cutting.md, 14_XIV_technology.md | §II.8 (REQ-X5-01/-03 amendments), §III.13 ("Pending allocation"), §VIII.5, §X.1.2, §XII.1, §XII.4, §XIV.3, §XIV.5 (REQ-X3-10, REQ-X3-16) | The Q-43 ruling's own REQs are unplaced. `check_spec.py` reports 20 FAILs, "allocated Part file does not exist", for REQ-X6-01…13, REQ-X7-01…04 and REQ-X8-1…3, and the Parts define none of them (§III.13 cites X7-01/02 as pending). This weakens several ruled decisions. (a) Q-43(a)'s "core path stays free of proprietary APIs" survives only as REQ-X3-16, a **SHOULD** with a lint, whereas REQ-X6-11 is a **MUST** requiring ≥ 2 conformance-tested backends. (b) REQ-X3-10's suite runs on RocksDB and TiKV only; REQ-X6-09 requires Bigtable, the ruled managed alternative, before S8. (c) Several ruled items exist only as prose or not at all: the spot-multiplier re-read (X6-07), `t2_reload_s` (X6-08), DWS-only migration pricing (X6-05), GKE Standard for GPU pools (X6-13), the X8 probe re-run at each C-stage sign-off (X8-1), and the US-only basis table (X7-03). | `docs/spec_src/_plan/req-allocation.csv` rows REQ-X6-01…13, REQ-X7-01…04, REQ-X8-1…3 (`rule = unallocated`); `check_spec.py` run (20 violations); Q-43(a) ("Bigtable is the managed alternative to TiKV; the core path stays free of proprietary APIs"); `65_X6` §6; `66_X7` §6; row X8's corrections | accept | Allocate and define each REQ in place: X6-01, -02, -04, -06, -07 and -12 → §XII.4.2; X6-03 and -13 → §XIV.3; X6-05 → §VI.3.2; X6-08 → §VIII.5.2; X6-09 and -11 → §XIV.5. Raise REQ-X3-16 to MUST with REQ-X6-11's two-backend clause, and add Bigtable to REQ-X3-10's acceptance. X6-10 and X7-01/02 → §III.13 (replace the "Pending allocation" note); X7-03 → §XII.3.2; X7-04 → §I.8; X8-1 → §XII.1.2; X8-2/3 → §X.1.2. Rerun `check_spec.py` to zero FAILs. |
| O4-fidelity-6 | minor | 07_VII_knowledge-engine.md | §VII.3.7 DD-3; §VII.6.2 (REQ-F6-18) | DD-3 says the incremental-vs-batch disagreement is "gated", with no bound. ADR-022 item 3(iii) scopes schedule independence to a measured disagreement of **≤ 0.5% of mentions** (PROPOSED), held down by re-clustering any component that accumulates **k = 5** decisions. Without the number, REQ-F6-18's gate has no threshold. | ADR-022 item 3(iii) | accept | DD-3: "…by at most ≤ 0.5% of mentions (PROPOSED; ADR-022 item 3), held down by re-clustering any component that accumulates k = 5 decisions and by the weekly base." REQ-F6-18 acceptance: add "disagreement ≤ 0.5% of mentions". |
| O4-fidelity-7 | minor | 10_X_agentic-products.md, 09_IX_retrieval-serving.md | §X.1.7 DD2 ("Switch when … a distilled checker"); §X.1.10 ("unless a distilled checkpoint"); §IX.5.8 row "Semantic or proposition chunking" (switch: "a K1 slice shows a win") | Three switch paths lead to training that HD-9 excludes. ADR-060 item 3 lists "distillation into a student" and fine-tuning as training, always excluded. A "distilled checker" or a "fine-tuned segmenter" is in scope only as a third party's released checkpoint (ADR-060 item 4). As written, the switch conditions invite building one. | HD-9 (ledger §Q HLD table); ADR-060 items 3–4 | adapt | §X.1.7 DD2 and §X.1.10: "…an **off-the-shelf** distilled checkpoint (released weights unchanged, ADR-060 item 4; never our own distillation)…". §IX.5.8: "propositions need a fine-tuned segmenter (excluded, HD-9)", with switch "an off-the-shelf released segmenter passes a K1 slice". |
| O4-fidelity-8 | minor | 01_I_charter.md | §I.6.1 ("Request semantics (exact unless noted) … by default results are limited to the query's detected language"); §I.7 row "query-language filtering … as reference" | The contract states the language filter as exact and unconditional. ADR-038 item 2 makes it conditional: it applies only to a non-neutral class with language-ID confidence ≥ τ_lang (0.9) and ≥ 3 alphabetic tokens, never excludes `und`/`zxx`, and is relabelled "compatible: conditional on language-ID confidence". The changelog documents the language filter (S-051); the condition is a design choice (Q-51; ADR-081). | ADR-038 items 1–2; S-051; 09_IX §IX.1.2 REQ-H1-09 | accept | §I.6.1: "…by default results are limited to the query's detected language **when** the class is not language-neutral, language-ID confidence ≥ τ_lang and the query has ≥ 3 alphabetic tokens (compatible; REQ-H1-09)". §I.7 row Clone column: "conditional on language-ID confidence (ADR-038 item 2)". |
| O4-fidelity-9 | minor | 01_I_charter.md, 04_IV_acquisition.md | §I.7 (the "complete delta" rule); §IV.3.1 ("§I.7 for the registered precedence deviation") | §I.7 calls itself the complete delta, but three declared divergences are missing. (a) The default collapse of syndicated near-duplicates: §IX.3.7 DD-3 says it is "recorded on B1's divergence registry". (b) An undated render-on-request URL resolves to the current instance; B1 marks this extended. (c) The robots-precedence deviation of Q-39(a), which §IV.3.1 says §I.7 registers. Only Appendix F carries it. | 09_IX §IX.3.7 DD-3; `11_B1` D1 (fidelity line "extended for the resolution of undated URLs"); Q-39(a) ("a registered one-line deviation"); 95_appendix-F row 52 | accept | Add rows to §I.7: "Search · syndicated near-duplicates · collapsed by default; copies in `extended` `alternates[]` (C1) · C · C0". "Contents · undated render-on-request URL · resolves to the current instance · X · C2" (Q-51; ADR-081). "Shell · crawler robots precedence · own token, else `*` AND a stricter first major-engine group (Q-39(a)) · C · C0". |
| O4-fidelity-10 | minor | 01_I_charter.md, 10_X_agentic-products.md | §I.6.6 (Events); §X.3.7 DD2 | Row X8's read of the documented event list (S-1036) contradicted ADR-044 §9's default. The correction ("compat emits `webset.search.canceled` (`data` = WebsetSearch), `webset.idle` and `webset.deleted` (`data` = Webset)") appears only in Part XIII's discharge note under REQ-X1c-17. The contract section says "19 event types" without naming the three or their payloads, and the implementing section says nothing about emitting them. | S-061, S-1036; 13_XIII §XIII.3 (REQ-X1c-17 discharge note) | accept | §I.6.6 Events: "…including `webset.search.canceled` (`data` = WebsetSearch), `webset.idle` and `webset.deleted` (`data` = Webset), each carrying the full resource (S-1036)". §X.3.7 DD2: "a search cancel, an idle transition and a delete each append their event in the state-change transaction". |
| O4-fidelity-11 | minor | 12_XII_cross-cutting.md | §XII.4.2 (REQ-K4-11) | REQ-K4-11 still reads "an S-class token cap ≤ 50k **at price-book v1**". The `65_X6` global substitution missed the hyphenated form. Its acceptance, "COGS per deep ≤ $0.0072 p99", does not name its basis. As fully loaded COGS it cannot be met at GCP list: §XII.4.3 gives `deep` at $15.1 per 10³ before the fixes and a margin of about +4% (≈ $11.5 per 10³) after both. | `65_X6` §6 ("price book v1" → "price book v2") and its §7 item 7 (`deep` −26%, +4% with both fixes); 12_XII §XII.4.3; ADR-075 | adapt | "…an S-class token cap ≤ 50k at price book v2." State the basis: "*Acceptance:* K1 eval plus **LLM-layer** COGS per `deep` ≤ $0.0072 p99", or, if fully loaded COGS was meant, restate the bound from worksheet v3. |
| O4-fidelity-12 | minor | 93_appendix-D_glossary.md (via `docs/research/registers/glossary.md`) | §D.1 row "instant-retrieval archive class (S4)" | The archive-class term still aliases only "S3 Glacier Instant Retrieval (GIR)". The Parts now use GCS Coldline: price book v2, a 90-day minimum, millisecond access (Q-43(a)). | Q-43(a); ADR-075; 06_VI §VI.1.2 REQ-E1-14 amendment (Coldline) | accept | In the glossary register (Appendix D is generated): aliases "GCS Coldline (price book v2); S3 GIR (v1, AWS, superseded)". |

**Count by severity:** 0 blocker · 5 major · 7 minor.

## Not found (checked and held)

**Part IV (acquisition)**
- **§IV.3 robots (Q-39(a)).** Matches ADR-003 D1–D3: the own-token, `*` and stricter-major-engine chain; the three conformance fixtures; the crawl-delay clamp of [0.1 s, 86,400 s] as a share limit; `user_rate_max`.
- **§IV.6 live fetch (ADR-005).** The 60 s reuse bound, the 0.99 validator reliability, 5–6 live subpages per default host, the read-region floor of ≤ 25% and ≤ 1 outstanding, no cross-region coalescing.
- **§IV.1 failure table.** C1-FD-1…10 match `15_C1` C1-F1…F10, plus the poller-stall drill.

**Part V (processing)**
- **§V.1–§V.3 materiality (ADR-009).** Three classes, cosmetic at Hamming ≤ 3, embedding keyed on material and claims on the exact projection. Change-class volumes match: material 1.29×10⁹, cosmetic 2.31×10⁹, byte-identical 1.54×10⁹ per day.
- **Verbosity.** ADR-037 item 7's collapsed-UI clause is withdrawn per ADR-076 item 6 (S-048; a design choice under Q-44(e)).

**Part VI (data platform)**
- **§VI.1 retention.** 180-day history (Q-38) on GCS Coldline, stubs 400 days.
- **§VI.3 GPU plane.** E3 owns the shared model-serving plane (Q-38 C5). The read pool of 335 GPUs agrees with §III. DWS calendar-mode blocks follow ADR-017 as amended.
- **§VI.4 fresh lane.** The L1i allocation sums to 300 s with `select` 10 s and `activate` 30 s (ADR-010 item 3).

**Part VII (Knowledge Engine)**
- **§VII.2 extraction cap.** min(0.20 × new-or-changed, 0.10 × processed), ≤ 1.5B parameters (Q-38; ADR-025).
- **§VII.3 identity.** Keyed minting mod 62¹¹ and lane L9 targets (ADR-022 items 2 and 4). The merge rule's ≥ 2 CT-193 groups (ADR-023 item 1, merge half).
- **§VII.4 sidecar.** The freshness sidecar outside MVCC (ADR-023 item 2).
- **§VII.5 hot set.** `product` stays warm, so the hot set is 8.03 TB on 9 nodes (84.4%). This agrees across II, III and VII (Q-39(d); ADR-030 as re-priced).

**Part VIII (indexing)**
- **§VIII.1.** T2 postings on NVMe (Q-38).
- **§VIII.3 T2 floor.** The dense floor of 0.90, the remedy ladder, and ≈ $232k per T2 replica set on price book v2 (Q-39(c); ADR-014).
- **§VIII.4 host filters.** `HostCanonPolicy@v2` per ADR-076 item 6 (S-016, S-051), also in CT-320.

**Part IX (retrieval and serving)**
- **§IX.3.** Filter, then collapse, then rank (ADR-035).
- **§IX.4.** The 48 + 32 + 176 pair geometry; a deep pool of 40 with ≤ 1 / ≤ 3 rounds (ADR-036).
- **§IX.5.** Highlights selected by score and emitted in document order (ADR-076 item 3; S-048, S-050).
- **§IX.1.** REQ-H1-09 carries the conditional language gate.

**Part X (agentic products)**
- **§X.1 Answer.** `[n]` markers and citation order; schemas admitted against an output-token budget; alias deadlines 8/20/45/90 s (ADR-047 as corrected by ADR-076 item 5; Q-51, ADR-081).
- **§X.3 Websets.** `canceledReason: null` for failure and revocation (S-1037). HD-8 write-back is C3, opt-in, labelled "no Exa evidence".
- **§X.4 job runtime.** Per-kind in-flight caps and the 10-minute ZDR hold (ADR-045).

**Part XI (platform shell)**
- **§XI.1–§XI.2 keys.** The deny channel at ≤ 10 s p99, the epoch channel at ≤ 60 s, and revoke at 1 h (ADR-040). REQ-J1-02 is amended (only the HLD prose drifts: finding 1).

**Part XII (cross-cutting)**
- **§XII.1 comparison adapter.** Not run by default; a run needs a grant (ADR-062). Q-31's gap is a tracked risk.
- **§XII.2 regions.** The 99.9% target with us-east4 spillover; the 99.99% path at +$2.36M per month (ADR-056 as amended by ADR-074).
- **§XII.3 legal bases.** US law and product policy only. The quorum is 2 + 2 + a us-west1 witness (ADR-074 items 4 and 6).
- **§XII.4 headline.** $11.5M / $5.86M infrastructure and $14.7M / $9.09M total, which match ADR-075 item 9 and §II.7.

**Part I (product contracts) against `03_A3` and Q-5**
- **Search.** The lite allow-list (F8); `numResults` 1–100; ≤ 1,200 domain entries; `outputSchema` ≤ 10 properties and ≤ 2 levels (F7, F12).
- **Category routing.** The category filter matrix (F10).
- **Answer.** The request and response shape and SSE chunks (F23).
- **Agent.** Efforts, budgets ($5 and $20), the eight stop reasons, stop vs cancel (F24).
- **Code context.** `/context` returns 410 with the Search recipe (F29).
- **Snapshot.** Snapshot semantics (F30).
- **Pricing.** Legacy `neural`, `keyword` and `hybrid` at the `instant` price (S-052; ADR-076 item 4), and billing rule (vii) for a zero-result Search (Q-44(e); ADR-076 item 2) (Q-51; ADR-081).

**Q-43 and HD residue across the Parts**
- No AWS product names, v2 AWS figures, EU region, residency or region bundles. The one exception is the S4 prose in finding 1.
- Q-42(a): no ClickHouse-class replica.
- No HD was reopened. HD-1, HD-10 (one write region; "a second write region stays out"), HD-11 and HD-12 hold as stated in §III.
