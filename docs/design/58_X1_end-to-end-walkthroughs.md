# 58_X1 — End-to-end walkthroughs: does the composed system hold?

**Stream:** X (cross-stream convergence, W4 → G2)
**Ledger rows covered:** X1 (consolidation of walkthroughs (a)–(e): "one URL from discovery to a cited search result", "one entity from a vendor row + a web page to an entity answer", "one Websets job with cancellation", "one correction and one takedown", "one embedding-model migration under live traffic")
**Researched:** 2026-11-30 (walk files and register rows read in this row before 2026-11-30T05:40Z; written from 2026-11-30T05:40Z)
**Author:** X1 consolidation worker (fresh context) / Claude Opus 5.5 (`claude-opus-5-5`); common brief v3; effort xhigh (Q-24)
**Depends on notes:** the five walk files under [`58_X1_walkthroughs/`](58_X1_walkthroughs/) (`58_X1a` … `58_X1e`, all present); registers `conflicts.md`, `open-questions.md`, `contracts.md`, `invariants.md`, `claims.md`, `design-inputs.md`, `risks.md` (rows opened to verify every cross-reference below); ledger §Q (Q-7, Q-25, Q-26, Q-37, Q-38, Q-39, Q-41); `docs/research/CONVENTIONS.md`; `_meta/briefs/_COMMON.md` (v3). Plane notes and L2 syntheses are cited **as the walk files read them**; this row did not re-open them.
**Confidence overall:** medium-high. Every consolidated item traces to a walk finding that cites both sides, and every CF/OQ/CT/INV/DI/IP id cited here was checked against its register row. The cross-walk findings (§2) are new composition over the walks (E5) and are the part of this note most worth a second read. All numbers are the notes' PROPOSED design-point values (Q-23) or the walks' labelled arithmetic; none is measured.

> **How to read this note.** It is a design composition (E5) over five walkthroughs, which are themselves E5 compositions over the program's notes. It adds no external fact, and no web source was read. §0 states method and rulings. §1 summarises each walk (summary, hops in brief, link). §2 states what only the composition shows. §3 is the **consolidated, de-duplicated log**: 67 walker items become **65 X1 items** (`X1-G-01` … `X1-G-65`), numbered blockers first, then majors, then minors, grouped by seam. §4 lists the invariants each walk exercised. The reference-product note is non-normative. The four required closing sections follow. Walker ids (`X1a-G-1` …) stay valid inside the walk files; §3.6 maps every one to its X1 id. Language-neutral throughout (Q-7).

---

## Verdict

1. **The composed system holds in shape, and not yet in detail.** All five walks complete on the HLD v1 frame (Q-38). Every hop maps to an owning note and a named contract, except for a short list of edges that both producer and consumer assume and no note carries (§2 F3). **No walk contradicts a ruled HD or §Q item**, so no Q-25 interrupt is raised. The frame-level invariants that carry composition held:
   - INV-2 (keyed derivation) held on all five walks with no caveat.
   - INV-12 (fenced publication) and INV-16 (exactly-once effects) held everywhere except three named items: a fence-wording item (X1-G-51), a metering id defined twice (X1-G-41), and the migration register retiring the old generation too early (X1-G-29).
2. **Two hops do not compose as written. Both are blockers, and both are owned by the web-index publication plane (G5).**
   - **X1-G-01. The entity-page renderer has no owner** (X1b). It sits between FC-2 and the document table, and its progress rows define `ke_cut`. Because Search and Answer bind `K_R = ke_cut`, every KE fact those surfaces show waits on an unowned component (§2 F6).
   - **X1-G-02. The T0 in-place encoder switch does not fit in RAM** (X1e). A space change also replaces T0's RAM-resident int8 rescoring vectors, so B's T0 views need ≈ 60% of node RAM, against the ≈ 7% the plan counts and G5's ≈ 15% in-place threshold.
3. **INV-4 (removal dominates) is the invariant most at risk across walks.** It is at risk on three of five walks (a, b, d). The deny set and its probes on primary documents held on every path. The risk always comes from something the deny set never sees or does not cover:
   - **derived or rendered copies** probed on their own key instead of their sources' keys: entity pages and view (d) documents (X1-G-13, merged from X1b and X1d), paraphrased job outputs (X1-G-15), an unregistered novelty memory (X1-G-45), a stored seed vector (X1-G-44);
   - **a parse-derived directive with no emission edge**: a meta-tag `noindex` (X1-G-06);
   - **an unowned index** that purge receipts wait on (X1-G-16).
4. **Counts after de-duplication: 65 items = 2 blockers, 34 major, 29 minor; 22 contradictions, 30 gaps, 13 ambiguities.** Three merges removed duplicates (the Q-39(d) warm tier, met on three walks; entity-page removal reach, met on two; K2's missing SLIs, met on two). One split separated a distinct contradiction (vendor "L2") from a measurement gap. Two items fold into existing rows as facets (CF-150, CF-146). **Register effect:** 22 new CF rows, 41 new OQ rows and 2 facet notes, plus status notes on 73 existing register rows (and seven synthesis items) that the walks confirmed or extended.
5. **The weakest seams, in order of consequence:**
   - (i) the **migration cutover** (X1-G-02, -27, -28, -32): one decision, with OQ-161 and OQ-389 as its mechanism;
   - (ii) **removal reach into derived copies** (X1-G-13, -15, -16, -45, -06);
   - (iii) the **KE → web seam**: renderer, `ke_cut`, link roles, ContextPack and the collapsed QC-03 result (X1-G-01, -08, -09, -11, -12);
   - (iv) **identity and vocabulary drift** on five keys (X1-G-07, -08, -39, -40, -41);
   - (v) **agentic money and wire edges**: envelope, leaked-key clamp, billable unit, stop causes (X1-G-20, -21, -23, -24).
6. **Owner load.** The KE serving plane (F5) and the removal and compliance plane (K3) are owner or co-owner of items on **all five** walks. G5 is on four and carries both blockers. Websets (I3) carries the most items (11, nine of them from walk c). X2 itself is the proposed owner of five items (X1-G-04, -07, -37, -39, -40).
7. **Rulings applied, and where each needs a follow-up.**
   - **Q-39(a)** robots precedence: applied on walks a, b and d. Walk c found the uncovered case of job-originated live fetches (X1-G-22).
   - **Q-39(b)** leaked keys: applied at the gateway. Walk c found that the clamp does not reach a running job's pre-leased envelope (X1-G-21).
   - **Q-39(c)** T2 recall floor 0.90: applied on all five walks (a V1, b Q4, c web route, d deny over-fetch, e B's T2 view), with no gap found.
   - **Q-39(d)** products out of the KE hot set: its "warm tier" is unspecified on three walks (X1-G-42).
   - **Q-41(c)** worksheet values lead and **Q-41(f)** working defaults stand: applied throughout. Walk e found that E5's dark reads contradict the Q-41(f) opt-in default (X1-G-36).
8. **What X2 must do first.**
   - Name the renderer's owner and contract (X1-G-01).
   - Rule the cutover ADR (X1-G-02, -27, -28, -32).
   - Adopt one removal-reach rule for derived copies (X1-G-13, using the reconciliation in §3.5, D-R1).
   - Ratify one `doc_key` (X1-G-07). Walk d's own fan-out table only works under the reading X1a proposes (§2 F4).
   - Add the four unowned edges to E4's register (X1-G-04, -05, -06, -38).
   - Define the Websets envelope and billed unit (X1-G-20, -24).
9. **Operator exposure is small.** Three low-stakes q-candidates surface (X1-G-22, X1-G-19, X1-G-15), plus one Q-12 fidelity probe (X1-G-23/-55). Every other item is an X2 decision under Q-25, Q-26 and Q-41(f). Existing operator rows the walks touched (OQ-155, OQ-158, OQ-172, OQ-284, OQ-322, OQ-375) are unchanged.

---

## 0. Inputs, method and rulings

### 0.1 Inputs

All five walk files are present. **None is missing**, so no walk is treated as a gap.

| Walk | File | Hops | Walker items (blocker · major · minor) | Walker REQs |
|---|---|---|---|---|
| (a) URL → cited result | [`X1a_url-to-cited-result.md`](58_X1_walkthroughs/X1a_url-to-cited-result.md) | 30 (19 write, 11 read and cite) + 10 variants | 7 (0 · 5 · 2) | REQ-X1a-01…10 |
| (b) vendor row + page → entity answer | [`X1b_entity-answer.md`](58_X1_walkthroughs/X1b_entity-answer.md) | 23 (V1–V4, W1–W3, K1–K3, P1–P3, Q1–Q9, R1) + 1 variant | 9 (1 · 6 · 2) | REQ-X1b-01…10 |
| (c) Websets job with cancellation | [`X1c_websets-cancellation.md`](58_X1_walkthroughs/X1c_websets-cancellation.md) | 16 (A1–A7, B1–B7, C1–C2) + 9 variants | 19 (0 · 7 · 12) | REQ-X1c-01…19 |
| (d) one correction and one takedown | [`X1d_correction-and-takedown.md`](58_X1_walkthroughs/X1d_correction-and-takedown.md) | 24 (A1–A14, B1–B10) + 5 branches | 13 (0 · 7 · 6) | REQ-X1d-01…11 |
| (e) embedding migration under live traffic | [`X1e_embedding-migration.md`](58_X1_walkthroughs/X1e_embedding-migration.md) | 16 (W0–W15) | 19 (1 · 10 · 8) | REQ-X1e-01…13 |
| **Total** | | **109 hops** | **67 (2 · 35 · 30)** | **63** |

### 0.2 Method and de-duplication rules

- **Read order.** Each walk's verdict, gap log, invariant trace and closing sections were read in full. Hop text was read where a merge or a cross-walk claim depended on it. Register rows were opened for every id cited here.
- **D-M1, merge.** Two walker items are merged only when they share a root cause **and** a fix. The merged item takes the higher severity. Its kind is *contradiction* when two notes' texts disagree, otherwise *gap*.
- **D-M2, keep apart.** Items about one component but needing different fixes stay separate and are cross-referenced. Examples are X1-G-44 and X1-G-64 (two Find Similar issues) and X1-G-39 and X1-G-40 (two homonyms).
- **D-M3, facet.** An item that only adds a case to an existing open register row with the same resolver becomes a **facet note** on that row, with no new row: X1-G-39 → CF-150; X1-G-50 → CF-146. An item that needs its own decision gets a new row cross-referenced to the old one (for example X1-G-27 → OQ-389).
- **D-M4, split.** A walker item that bundles two fixes for two owners is split. X1b-G-9 → X1-G-43 (lane definition, B3/F2) and X1-G-65 (SLIs, K2).
- **Severity scale** (X1c §8): **blocker** means the walk cannot complete as specified. **Major** means wrong money, wrong wire behaviour, an invariant violation or a posture violation would likely be built. **Minor** means wording, naming, efficiency or a rare path.
- **Kinds.** *gap*: no note specifies the hop. *contradiction*: two notes disagree. *ambiguity*: a note admits two readings.

### 0.3 Rulings applied

- Q-38 frame (HLD v1, INV-1…18 with the R3 amendment, lanes L0–L7 plus removal lanes, C1–C8 row amendments).
- Q-39(a)–(d) as in Verdict 7.
- Q-41(c) (numbers lead with worksheet values, K4 values beside) and Q-41(f) (W3 working defaults stand for X2: removal across regions X-1, region-loss posture, opt-in eval logs, erasure scope).
- Q-26: G2 is non-blocking, so every item goes to X2.
- Q-7: language-neutral.
- Q-37: no local absolute paths. Links are repo-relative.

---

## 1. The five walkthroughs

### 1.1 Walk (a): one URL from discovery to a cited search result

**Summary.** A news article (`news.example.org/…/widget-recall`) arrives twice, as a news-sitemap entry (fast path) and as a hub outlink. It merges into one registry row, is fetched under a reserved generation, becomes an immutable observation, is derived on CPU and admitted to T0. It is then embedded, built into a release and activated. An agent's `/search` (`auto`, QC-07) returns it, and `/answer` (`standard`) cites it. **Discovery → searchable ≈ 4 min p50** on the news fast path (LD2 ≤ 2 min + L1i ≈ 115 s). The release cadence Δ is ≈ 80 of those 115 s. On the read side, Search `auto` allocates 525 of 1,000 ms at p50, and Answer `standard` ≈ 1,895 ms. K2's URL dossier (CT-355) maps onto the 30 hops "without residue", which is the walk's evidence that the system has one stage order.

**Hops in brief.**
1. **Discovery and frontier (1–5).** `UrlCandidate` (CT-077) → normalise, key, seen-test, admit (CT-078) → schedule (CT-084, CT-089) → host readiness and robots verdict, never more permissive than `*` (CT-332/333/335; Q-39(a)) → dispatch (CT-079).
2. **Fetch and observation (6–10).** Permit with generation `g` (CT-090) → one outcome per checkout (CT-092) → P-OBS commit, ack after commit (CT-074) → render not taken → outcome applied back to the frontier.
3. **Processing (11–15).** Doorbell and work descriptor (CT-149, CT-135) → G-CPU D1/D2/passages/lexical → docs append, content head, FC-1 (**L1c ≈ 15 s**) → `SelectionVerdict` T0 (CT-122) → embed (CT-016 → CT-306).
4. **Publication (16–19).** Completion and cut → segments → manifest under fenced CAS (CT-066) → stage, verify, self-test, activate (CT-075) (**L1i ≈ 115 s p50**).
5. **Read path (20–27).** Gateway (CT-287/290) → cache, then bind one read set `{region, R, K_R, C, E, M}` (CT-065; Y8 X-2 order) → classify QC-07 → scatter with deny before top-k (CT-222) → fuse → rerank on indexed text by `obs_id` → hydrate, highlights, entities → respond with the release token.
6. **Citation (28–30).** `ContextPack` (CT-242) → `SynthesizeRequest` + per-statement `GroundingVerifier` (CT-246/247) → impression feed → `ServedDocAggregate` (CT-245 → CT-088).

**Items.** 7 walker items → X1-G-03, -04, -05, -06, -07, -37, -42. About 75 registered items were met and cited (X1a §5). Variants V1–V10 cover T2 landing, a new host, render, the EU reader, `maxAgeHours: 0`, a syndicated duplicate, `noindex`, `ai-use=n`, home-region loss and a product primary subject.

### 1.2 Walk (b): one entity from a vendor row plus a web page to an entity answer

**Summary.** A firmographics vendor row (`employee_count` 150, HQ, licence `display_ok + attribution` except `revenue_annual`) and the company's own `/about` page ("a team of 180 people") meet **at entity resolution, and nowhere earlier**: claims never name entities (`29_F1` D1). F4 builds statements, F5 commits a revision, FC-2 drives an entity page into the document table, and a release records `ke_cut`. An Answer then cites the entity page and the source page under one read set, with lineage to both observations. **Freshness:** KE-native callers (Resolve, Contents by id, Websets, Agent Monitors) see the vendor fact ≈ 21 min after acceptance, as a sum of p99 targets. Search and Answer see it only at `K_R = ke_cut`, ≈ 82 min, because **L7 bounds every KE read inside Search and Answer**, not only entity-page text.

**Hops in brief.**
1. **Vendor leg (V1–V4).** `Delivery` → observation commit → record-subject mention + claims → group commit (F2 "live L2" ≤ 15 min).
2. **Web leg (W1–W3).** Page fetched (T+3 h) → derived columns + FC-1 → F2 extraction (L8 ≤ 30 min, priority LLM path).
3. **KE (K1–K3).** F3 resolves both mentions to one entity (L9) → F4 statements (L10) → F5 commit, revision, `t_safe` (L6).
4. **Publication (P1–P3).** FC-2 → **entity-page renderer (unowned)** → document table → read-side identity artefacts at `K_n` → the release records `ke_cut` and activates.
5. **Query (Q1–Q9).** Gateway → bind `{R, K_R, E_min, M}` → H1 classifies QC-03 → H2 runs the web scatter in parallel with the KE branch at `K_R` → H3 fuses and collapses → H4 reranks within bands → H5 hydrates, attaches `entities[]`, builds the pack → I1 synthesises and verifies → response, billing, lineage.
6. **Epilogue (R1).** The vendor licence lapses at T+6 months.

**Items.** 9 walker items → X1-G-01, -08, -09, -10, -11, -12, -13 (merged), -39, -43 and -65 (split). OQ-180 gains two facets and OQ-219 a cadence note (X1b §6.1).

### 1.3 Walk (c): one Websets job with cancellation

**Summary.** A Growth team creates a Webset (`count: 100`, three criteria, one enrichment) and cancels it at t ≈ 120 s, with up to 48 calls in flight (32 verifications + 16 tool calls). **The cancel path closes**: twelve contracts (CT-033 → CT-287 → CT-047 → CT-270/221/016 → CT-273/271 → CT-277 → CT-043 → CT-274/060), every hop owned. The mechanism (`45_I4` D5) has five steps:
- the cancel event commits before the acknowledgement (≤ 1 s p99);
- every later P1/P3 is fenced;
- in-flight external streams are aborted (≤ 5 s p99);
- late results become unbilled orphans;
- the invoice is the set of steps whose P3 committed before the cancel `seq` (INV-138).

Items, their events, committed verdicts and `unclear` candidates survive. The weak edges are **money** (envelope size, leaked-key clamp on running jobs, billed-unit definition) and **wire** (stop causes in a closed enum, enrichment cancel vs delete, a cancelled `override`).

**Hops in brief.**
1. **Create and run (A1–A7).** J1 admission → adapter → I4 create transaction (Idempotency-Key, envelope lease) → worker claim and plan → discover (H2 at JOB criticality, F5 cursors, F3 Resolve) → verify (cascade, ContextPack, CT-016, C6 live fetch) → accept, stream, deliver → enrich.
2. **Cancel (B1–B7).** `POST …/cancel` → I4 cancel transaction and ack → fence on `state_version` → propagate (gateway abort, H2, child jobs) → settle in-flight attempts (orphans, holds) → terminal, envelope settlement, metering → delivery and observation.
3. **After (C1–C2).** What persists, and what keeps acting on it (deny set, identity reconciler); retention, reconciliation, DR.

**Numbers at the cancel** (X1c §6, labelled arithmetic): ≈ 170 candidates evaluated, ≈ 17 items, ≈ 23 H2 executions, LLM COGS ≈ $0.026–0.031. Under I3's billed unit that is ≈ $0.115 of searches, against ≈ $0.006–0.010 at Exa's documented ratio.

**Items.** 19 walker items → X1-G-20…26, -40, -41, -48…56, -65 (merged).

### 1.4 Walk (d): one correction and one takedown

**Summary.**
- **Walk A, correction.** A first-party page corrects its CEO's name: a few tokens, so a *cosmetic* change by Simhash. The fix rides the ordinary change path, and no contract owns "a correction". Per-surface clocks, as sums of p50 targets from the change signal:
  - Contents ≈ 4 min (LR1 + L1c);
  - Search snippets ≈ 4 min (LR1 + L1i);
  - KE reads + L8 + L9 + L10 + L6, ≈ 10–12 min on the priority LLM path, *if* the KE ever sees the change;
  - `entities[]` and the entity page + L7.
- **Walk B, takedown.** A copyright notice names one URL, the canonical of a 40-mirror cluster. It runs RM0 (≤ 5 business days) → RM1 (suppressed everywhere, p99 ≤ 15 min, ≈ 19 enforcement points) → RM2 (purged and verified ≤ 30 d). The deny set is ≈ 125 MB per 10⁸ keys. **Capacity is never the constraint; human review is.**

**Hops in brief.**
1. **Correction (A1–A14).** Change signal → frontier and scheduler (LR1) → fetch → observation → processing and content head (cosmetic class) → web publication (lexical carry; the observation pointer moves) → reads in the window → FC-1 → F2 extraction (does the block gate run?) → F3 → F4 truth (erratum or change?) → F5 commit → entity page and dedicated index (FC-2, FC-4) → jobs, Websets, Monitors → observability. Branches A-b…A-f cover an owner report, a vendor back-dated correction, an extractor defect, a product entity and robots.
2. **Takedown (B1–B10).** Intake (CT-361) → review and decision (CT-362) → suppression record and deny epoch (CT-071) → fan-out to every enforcement point → purge planning (CT-160, CT-161) → execution (CT-162) → verification (CT-163) → counter-notice, lift, re-fetch → long tail → basis variants.

**Items.** 13 walker items → X1-G-13 (merged), -14…-19, -38, -42 (merged), -44…-47. The walk also contributes seven failure drills (X1d-D1…D7).

### 1.5 Walk (e): one embedding-model migration under live traffic

**Summary.** Space A is replaced by B over 10¹¹ served documents (1.06×10¹¹ vectors), two regions and 10,439 executions/s at peak, while the freshness lanes keep their targets. One fenced controller (CT-157) drives `proposed → expanding → backfilling → verifying → cutting_over → baking → contracting`. The lifecycle is **≈ 197 h (≈ 8.2 days), ≈ $1.55M at list or ≈ $1.37M at price-book rates** (CF-092 resolved by K4). The streaming half and the fences hold: dual-write from C0, keyed backfill, the binding condition, runtime certificates, closure checks, and H2's typed encoder generation. **The cutover hop does not compose:** T0 in place does not fit (blocker), the T2 rolling swap breaks h_min, and publication while the regions serve different spaces is unspecified. Gate time, the eval frame and dual-write capacity are not budgeted.

**Hops in brief.**

| Hop | t (h) | What happens | Items |
|---|---|---|---|
| W0–W1 | −weeks | bake-off; impact plan; approval; capacity booking | X1-G-33, -61, -62 |
| W2–W3 | 0 → 197 | expanding; streaming dual-write keyed by `H(space_id, input_digest)` | X1-G-30, -33 |
| W4–W6 | 0–89 | codebooks; T0 backfill and gate G-T0; T1, G-T1, T2 | X1-G-34, -35 |
| W7 | continuous | shadow build and staging of B's segments | **X1-G-02**, -28 |
| W8 | 89–101 | verifying (dark reads, parity, K1 suite) | X1-G-34, -36, -57 |
| W9–W10 | 101 | home cutover (structural release; T2 rolling swap); first query on B | **X1-G-02**, -27, -31, -32, -57, -64 |
| W11 | 101–125 | 24 h soak; EU cutover | X1-G-27…-30, -63 |
| W12 | 101–197 | KE entity vectors (`K = (ts, D)`) | X1-G-42, -60 |
| W13 | 125–197 | 72 h bake; rollback | X1-G-29, -58 |
| W14–W15 | 197 → +30 d | contract and retire; removal across generations | X1-G-59 |

**Items.** 19 walker items → X1-G-02, -27…-36, -42 (merged), -57…-64.

---

## 2. What only the composition shows (cross-walk findings)

### F1 — The shape composes, and the frame invariants hold on every walk

**Claim:** On all five walks, every hop has an owning note and a named contract, except the edges in F3. No walk contradicts a ruled HD or §Q item. INV-2 holds on all five walks. INV-12 and INV-16 hold everywhere except three named items (X1-G-29, -41, -51).
**Status:** VERIFIED (composition over the five walk files)
**Evidence class:** E5
**Evidence:**
- X1a Verdict 1 and §7 (30 hops onto K2's 13 dossier stages "without residue").
- X1b Verdict 1 ("no HD is contradicted (Q-21 check)").
- X1c Verdict 1 ("every hop has an owner") and §7.
- X1d Verdict 1 and §3.3 ("no item contradicts a ruled HD or §Q decision").
- X1e Verdict 1–2 and §5.
- The caveats: X1c-G-8 (INV-12 fence wording), X1c-G-19 (INV-16 metering id), X1e-G-4 (INV-12: the register retires A too early).

**Retrieved:** 2026-11-30T05:40Z (files read)
**Implication for the spec:** HLD v2 (Y13) can keep HLD v1's shape. X2's work is reconciliation, not redesign.
**Outline delta:** CONFIRMS Y2 §4 (HLD v1 shape) and Q-38.

### F2 — INV-4 fails through what the deny set never sees, never through the deny set itself

**Claim:** The deny set, its epoch broadcast and its probes on primary documents held on every path. Every INV-4 risk found on the walks is one of three things:
- a derived or rendered artifact whose read-time check probes its *own* key, or nothing, rather than the keys of the sources it quotes;
- a parse-derived directive that never reaches the removal service;
- an unowned index that the purge proof depends on.
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:** the INV-4 risks found on the walks, and where each is logged:
- X1a-G-5: a meta `noindex` has no producer for its removal request.
- X1b-G-7: the `14_B3` D11 reach table maps `vendor_withdrawal`, noindex and policy to "re-render" for entity pages.
- X1d-G-6: entity pages and view (d) documents are deny-probed on their own `doc_key`.
- X1d-G-7: paraphrases and derived `outputSchema` values in stored job outputs.
- X1d-G-8: the class-21 purge receipt waits on an unowned citation index.
- X1d-G-9: novelty memory is absent from the 31 copy classes.
- X1d-G-12: a stored seed vector for Find Similar.
- X1c §7 and X1e §5: INV-4 holds on the job and migration paths.

**Retrieved:** 2026-11-30T05:40Z
**Implication for the spec:** One rule covers the class. An artifact that renders, quotes, summarises or embeds another document's content records its support sources and is filtered at read time against the current deny epoch. Where per-field support provenance is absent, the whole artifact is suppressed while any support is suppressed (REQ-X1-04). This also sets the renderer's contract (X1-G-01 must carry `support_sources`).
**Outline delta:** REFINES INV-4 (Q-38 C6 froze its text, not its mechanism; X1d §3.3).

### F3 — Unowned edges are the dominant gap class

**Claim:** Seven consolidated items (five gaps, one contradiction, one ambiguity) are edges or components that a producer and a consumer both assume and no note transports, owns or sizes.
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:** the seven edges, and the gap that exposes each:
- the entity-page renderer (X1b-G-1);
- `docs.outlinks → C1` intake, ≈ 3.46×10⁶ links/s (X1a-G-3);
- meta `noindex` → removal (X1a-G-5);
- `selection → doc_vec`, absent from the E2 DAG and E4's hop table (X1a-G-2);
- the I4 citation index (X1d-G-8: CT-160 only proposes it);
- the FC-1 `withdraw` emitter (X1d-G-11);
- the dual-write GPU pool (X1e-G-6).

CF-141 (no producer for `first_visible_release`) and Y10 X-11 (no J1-side lease API) are registered instances of the same class.
**Retrieved:** 2026-11-30T05:40Z
**Implication for the spec:** X2 runs an edge-completeness lint. Every contract with a producer and a consumer names a transport and one owner, and every E2 DAG emission node maps to an E4 edge (REQ-X1-03).
**Outline delta:** EXTENDS X2's scope ("one register of every cross-plane interface with a single owner each") with a mechanical check.

### F4 — Identity drift on `doc_key` already splits the walkers, and walk d's takedown depends on X1a's resolution

**Claim:** Walkers used different `doc_key` readings, and the X1d takedown fan-out is only consistent under the D3/E1/E2 reading that X1a-G-4 proposes.
- X1a flags two definitions (X1a-G-4).
- X1d's identifier table uses B3's reading, "`doc_key = url_key` of the served canonical" (X1d §0.4).
- But X1d's enforcement table probes "`doc_key` before heap insertion" and then lets "a mirror m become the representative for this request (literal scope)" (X1d §2.2 B4). That requires each mirror to have its own `doc_key`.
- Under B3's reading, the 40 mirrors are served under V's key, so a probe on `doc_key V` would hide the whole cluster. That contradicts `54_K3` D3's literal scope, as X1d records it.

**Status:** VERIFIED (X1a §6 X1a-G-4; X1d §0.4 and §2.2 B4 read side by side)
**Evidence class:** E5
**Evidence:** X1a-G-4 (`14_B3` D1 vs `23_D3` CT-D3-02, `24_E1` §3/D6, `25_E2` D10); X1d §0.4, §2.2 B4 (rows "Web-index shards" and "Collapse"); X1d §2.2 B10.
**Retrieved:** 2026-11-30T05:40Z
**Implication for the spec:** X1-G-07 is not only naming. Takedown literal scope, INV-116 collapse and Monitor seen-sets (OQ-125) all depend on it. Ratify the D3/E1/E2 reading (REQ-X1a-04) and amend `14_B3` D1 with CF-051.
**Outline delta:** STRENGTHENS X1a-G-4 (severity stays major; its blast radius includes RM1 scope).

### F5 — The release lineage is the composition's spine

**Claim:** Δ, the release cadence, and G5's single region-independent lineage set the dominant latency or the key constraint on four of five walks:
- **(a)** Δ/2 + build + activation ≈ 80 of ≈ 115 s of L1i;
- **(b)** `ke_cut` + activation gate every Search/Answer KE read;
- **(d)** Search shows a correction only at the next release, and index hygiene follows "within ≈ Δ";
- **(e)** one lineage while the regions serve two spaces (X1e-G-3).

**Status:** VERIFIED
**Evidence class:** E5
**Evidence:** X1a §3; X1b Verdict 3 and §2; X1d §1.3 and B4 ("Index hygiene … within ≈ Δ"); X1e-G-3.
**Retrieved:** 2026-11-30T05:40Z
**Implication for the spec:** Any change to the release contract (CT-066) is a five-walk change. X1-G-09 (`ke_cut` under backfill) and X1-G-28 (two generations per release) must be decided together, because both redefine what one release promises.
**Outline delta:** CONFIRMS Y2 §7 (consistency built on releases); EXTENDS `39_G5` D8, D11.

### F6 — KE-in-Search freshness rests on an unowned component, and `K_floor` is squeezed from two sides

**Claim:** Because `K_R = ke_cut` and `ke_cut` is computed from renderer progress rows, the "minutes" KE freshness that Search and Answer offer depends on X1-G-01. Two independent walk findings push the KE's `K_floor` past its MVCC window:
- a frozen `ke_cut` during a paced FC-2 backfill (X1b-G-2: days, past the ≈ 1 h window and the ≤ 69 GB delta budget);
- open KE cursors that are never released on cancel, only expired (X1c-G-10). Timestamp pins of ≤ 1 h hold `K_floor`. Frozen id lists (≈ 6.4 GB per region at 10⁴ jobs × 4 cursors) count against the tenant's open-cursor admission until they idle out.

**Status:** VERIFIED for each input; the combination is this row's composition
**Evidence class:** E5
**Evidence:** X1b Verdict 2–3, X1b-G-1, X1b-G-2; X1c-G-10; X1d §1.3 (entity page + L7).
**Retrieved:** 2026-11-30T05:40Z
**Implication for the spec:** F5 states one `K_floor` budget across release `ke_cut` lag, cursor pins and job pins, with an alarm before KE joins fail loud (REQ-X1-09). The renderer's owner (X1-G-01) owns an L7 SLI.
**Outline delta:** EXTENDS Y6 X-2 (the KE freshness chain) and `33_F5` (K_floor).

### F7 — Each Q-39 ruling is applied, and three have an uncovered case

**Claim:** Every Q-39 ruling is applied on at least one walk. (a), (b) and (d) each have one implementation case that no note covers. (c) has none.
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:** Q-39 in ledger §Q; X1a Verdict 7; X1b §0; X1c §0.1 and X1c-G-2, G-3; X1d Verdict 7; X1e Verdict 8. The uncovered cases are X1-G-22 (a), X1-G-21 (b) and X1-G-42 (d).
**Retrieved:** 2026-11-30T05:40Z
**Implication for the spec:** X2 records, for each Q-39 ruling, its enforcement point on every path the walks exercised (REQ-X1-11).
**Outline delta:** EXTENDS Q-39's "X2 applies them".

### F8 — Two walker proposals interact: the selection gate sizes the dual-write

**Claim:** X1a-G-2's two readings set the dual-write capacity of X1e-G-6.
- X1e's dual-write is the steady embedding line re-run in space B: ≈ 170 GPUs mean, the same ≈ 170-GPU line X1a quotes for 20,668 embedded docs/s.
- Under X1a's reading (b), embedding before admission (≈ 70,579 docs/s, ≈ 3.4×), both the steady line and the dual-write would grow ≈ 3.4×, to ≈ 580 GPUs.

**Status:** VERIFIED (the two figures read in X1a §3 and X1e W3 / §4); the multiplication is labelled arithmetic
**Evidence class:** E5
**Evidence:** X1a-G-2 ("≈ 3.4× the ≈ 170-GPU embedding line"); X1e W3 ("Dual-write costs +4,081 GPU-h/day ≈ 170 GPUs on average").
**Retrieved:** 2026-11-30T05:40Z
**Implication for the spec:** Rule X1-G-04 before sizing X1-G-33. Reading (a) is assumed in every migration figure.
**Outline delta:** links X1a-G-2 and X1e-G-6.

### D1 — How the consolidated log was built

**Decision:** Merge only on shared root cause and shared fix (D-M1). Keep separate otherwise (D-M2). Fold pure extensions into existing rows as facets (D-M3). Split bundled items (D-M4). Number blockers first, then majors, then minors, grouped by seam.
**Invariant:** every walker item maps to exactly one X1 item (§3.6), and every X1 item names its walker source.
**Failure mode:** an over-eager merge hides a second fix. Mitigation: each merged row names every walker id and keeps both walkers' proposals (§3.5).
**Options considered:** (a) keep all 67 walker items as they are; (b) **rule-based merge (chosen)**; (c) aggressive clustering into ≈ 20 themes.
**Why not the others:** (a) leaves three duplicated rows that X2 would resolve twice. (c) loses owner-level traceability, which X2 needs for ADR assignment. The themes appear instead as decision clusters (§3.5).

---

## 3. Consolidated gap and contradiction log

### 3.1 Counts

| | Blocker | Major | Minor | Total |
|---|---|---|---|---|
| Contradiction | 1 | 16 | 5 | **22** |
| Gap | 1 | 15 | 14 | **30** |
| Ambiguity | 0 | 3 | 10 | **13** |
| **Total** | **2** | **34** | **29** | **65** |

By seam (§3.2–§3.4 grouping):
- write path and edges: 6;
- identity and vocabulary: 5;
- the KE → web seam: 7;
- removal reach: 6;
- corrections: 5;
- agentic money, wire and cancel: 16;
- migration: 19;
- measurement: 1.

### 3.2 Blockers

| Id | Kind | Item | Refs (notes, contracts) | Proposed owner | Existing ids | From |
|---|---|---|---|---|---|---|
| **X1-G-01** | gap | **The entity-page renderer (FC-2 consumer → document table) has no owning note.** Unspecified: <br>• template and `render_version`; <br>• licence and dispute rules at render (INV-79); <br>• the synthetic observation (E1's `source_class` has no `ke`; is INV-1 in scope?); <br>• D1 IR, D2 metadata, passages and embedding; <br>• its D3 tier (INV-17); <br>• the "KE progress rows" `ke_cut` is computed from; <br>• the population (≈ 1.4–1.6×10⁹ view (a) pages, unmodelled). <br>Every Search and Answer KE read binds `K_R = ke_cut`, so this hop gates all of them (F6). It must also carry `support_sources` for removal (X1-G-13) and attribution (X1-G-12) | `14_B3` D9; `39_G5` §5; `24_E1`; `33_F5` D13; `44_H5` D14; `Y2` §4.1, §4.3 E4; CT-069, CT-074, CT-066 | **G5** (HLD v1 draws the renderer in its box; G5 computes `ke_cut`), with F5 (inputs), D3 (tier) and B2 (population). X2 assigns | CT-069 (no owner); OQ-323 (entity card only); CF-107 (must apply); RK-127 | X1b-G-1 |
| **X1-G-02** | contradiction | **The T0 in-place encoder switch does not fit.** A space change replaces T0's RAM-resident int8 rescoring vectors (4,096 B/doc) as well as its codes (544 B/doc). B's T0 views are then 4,640 of 7,726 B/doc ≈ 60% of node RAM, above G5's ≈ 15% in-place threshold and the 30% headroom. `28_E5` D3 ("codes 6.6%") and `39_G5` §6.6 ("7% … fits") count codes only. The fix needs a temporary T0 replica group or a per-replica swap (which then meets X1-G-27), and the cost and the "T0/T1 rollback in minutes" claim must be re-derived | `13_B2` §4.7; `36_G2` D5; `37_G3` D11; `39_G5` §6.6, D11, REQ-G5-22; `28_E5` §0, D3, D4 | **G5** (headroom rule), with E5 (runbook) and K4 (re-price); X2 | CF-090 (resolved for T2 only); decision cluster DC-1 | X1e-G-1 |

### 3.3 Majors

| Id | Kind | Item | Refs | Proposed owner | Existing ids | From |
|---|---|---|---|---|---|---|
| **Write path and unowned edges** | | | | | | |
| X1-G-03 | gap | **First-fetch value and class for never-fetched URLs.** C2's `priority = µ̂/Δ̂` is undefined before the first fetch. C1's 70% "ranked new URLs" share has no ranking function. Whether a fast-path new URL dispatches as `fresh` or `discovery_new` is unstated, which decides whether LD2 ≤ 2 min is reachable and what RED sheds first | `15_C1` D9, D11, §5; `16_C2` §4, D6, D7; `23_D3` §7.9; `27_E4` D7; CT-084, CT-089 | C2, with C1 and D3 | DI-185 (budget split only) | X1a-G-1 |
| X1-G-04 | contradiction | **Where D3's admission verdict sits on the streaming lane.** D3 puts a per-document verdict (≤ 10 s) *before* embedding. E2 models `selection` as a per-cut aggregate, gates `doc_vec` on admission and maps no stage for it. E4's hop table goes G-CPU → G-EMB. Gating after admission adds ≈ 10 s to L1i. Embedding before admission costs ≈ 3.4× the embedding line, and sets X1-G-33 too (F8) | `23_D3` §6, NFR-2; `25_E2` §3, D9, D10; `27_E4` D6; `53_K2` §5.4; CT-134 | X2, with E2, D3 and E4 | Y4 §9.3 N8 (budget row only); DI-234 | X1a-G-2 |
| X1-G-05 | gap | **The `docs.outlinks → C1` intake edge has no transport owner.** ≈ 3.46×10⁶ link occurrences/s, the largest event edge in acquisition. Unstated: consumer class, effect key, partitioning by target vbucket, retention (≥ 7 d), backpressure under RED, region | CT-077 (names D1 as producer), CT-109 (omits C1); `15_C1` §3, §5; `21_D1` §5; `25_E2` §3; `27_E4` §2 | E4, with C1 | — | X1a-G-3 |
| X1-G-06 | gap | **A meta-robots `noindex` has no emission edge on the background path.** `14_B3` D11 requires suppression "at the first parse", and K3 assigns it to D1/D2. But D1 only records `robots_meta`, D3's gates omit it, and E2/E4 carry only the header form. A meta-only `noindex` page can be admitted and published | `14_B3` D11 §8; `54_K3` intake; `21_D1` §5; `22_D2`; `23_D3` §6; `25_E2` §3; `27_E4` §2; `20_C6` D6 (live path only); CT-361, CT-071 | D1, with E2/E4 and K3; D3 (defence-in-depth gate); K2 (canary) | CF-054 (sub-state, related) | X1a-G-5 |
| **Identity and vocabulary** | | | | | | |
| X1-G-07 | contradiction | **`doc_key` has two definitions.** `14_B3` D1 has one per served canonical, changing on re-selection. `23_D3`, `24_E1` and `25_E2` have one per member document, with the cluster identified by its canonical's `doc_key`. G-CPU writes `(doc_key, obs_id)` before D3 elects anything. Affects INV-116, INV-17, Monitor seen-sets and takedown literal scope (F4) | `14_B3` D1; `23_D3` CT-D3-02, §7.3; `24_E1` §3, D6; `25_E2` D9, D10 | X2, with B3, E1 and D3 (+ glossary) | CF-051, CF-074 / OQ-115, OQ-125 | X1a-G-4 |
| X1-G-08 | contradiction | **Entity-link role vocabulary mismatch.** F3 (CT-187) emits `subject \| mention`, while H3/H5 consume `represents \| primary_subject \| mentions`. There is no mapping, and no row for the entity page itself. Read literally, either nothing collapses or every subject page collapses into one result | `31_F3` D12; `42_H3` D5, §1.5; `44_H5` D14, §2; CT-187 | F3 (producer), with G5 and H3/H5 | RK-153 (its root), OQ-197 | X1b-G-6 |
| **The KE → web seam** | | | | | | |
| X1-G-09 | contradiction | **A paced FC-2 re-render backfill after a promotion freezes `ke_cut`, and with it `K_R`.** `32_F4` D9.4 paces it over days and claims live L7 is unaffected. But `14_B3` D9's output-complete `ke_cut` cannot pass the promotion's single `ts_b`, so `K_R` ages past the alarm, the MVCC window and the `K_floor` budget, and KE joins fail loud (F6) | `32_F4` D9; `14_B3` D9; `33_F5` D4, D11; CT-066, CT-069 | F5 (FC-2) and G5 (`ke_cut`); X2 amends B3 D9 | RK-127; Y6 drill #23 | X1b-G-2 |
| X1-G-10 | gap | **No attribute-to-predicate detector on `lite`/`auto`.** QC-03's band-0 KE item cannot form on Answer `standard`. H1 S2 has no attribute lexicon, and the grounder and `QueryInterpretation` are deep-only. The answer degrades to document retrieval over the entity page | `12_B4` QC-03; `40_H1` S2, REQ-H1-15; `33_F5` D1; CT-219; REQ-B4-05 | H1, with F1 (labels, CT-166) and K1 (slice) | OQ-219 (cadence) | X1b-G-3 |
| X1-G-11 | contradiction | **The collapsed QC-03 result mixes observations.** H3 D5 makes the web document the representative. H5 D14 hydrates band 0 to the entity page. So `url`, `obs_id` and text can come from different observations, against INV-11 per-result agreement and INV-128's citations ⊆ pack | `42_H3` D5; `44_H5` D14; `11_B1` D13; `46_I1` D12 | H5 (hydration), with H3, I1 and B1 | — | X1b-G-4 |
| X1-G-12 | gap | **The ContextPack (CT-242) has no KE-backed item kind.** There is no statement key, supports, `license_class`, attribution or truth status, so Answer citations cannot honour `attribution_required` (`30_F2` D9, INV-79) or REQ-F4-24 (one representative per independent group, displayable supports only) | `44_H5` §2–§3; `46_I1` D2, D12; `30_F2` D9; `32_F4` REQ-F4-24; CT-242 | H5 (CT-242) and I1, with F2 | — | X1b-G-5 |
| **Removal reach** | | | | | | |
| X1-G-13 | contradiction | **KE-rendered documents outlive RM1 (merged).** Entity pages (view a) and FC-4 view (d) documents are deny-probed on their *own* `doc_key`. `14_B3` D11's reach table maps `vendor_withdrawal`, noindex and policy to "re-render" for entity pages, and marks them "S" for legal and erasure with no mechanism. H5's immediate licence check covers only `entities[]`. So a citation of a suppressed source, or a value whose only support it was, stays quotable in page text, highlights and pack segments until L10 + L7 (p99 ≤ 60 min, days under X1-G-09), beyond RM1 p99 ≤ 15 min. That violates INV-4 (frozen, Q-38 C6) | `14_B3` D11; `30_F2` D9; `33_F5` D13; `44_H5` D14; `28_E5` class 15; CT-069, CT-207, CT-071, CT-240, CT-363 | K3 (reach table, CT-363), with H5 (hydration filter), F5 (FC-2/FC-4) and the X1-G-01 owner (`support_sources`) | INV-4; CF-110 (fragile + suppressed → unknown) | X1b-G-7 + X1d-G-6 |
| X1-G-14 | contradiction | **Lift + re-fetch has no path through C1.** K3 and E5 lift a takedown by lift then re-fetch. But C1's `suppressed` is absorbing with monotone transitions, `do_not_fetch` has no specified exit, and C2's `RecrawlRequest` has no lift reason. A page restored by counter-notice is never re-fetched | `15_C1` D9, REQ-C1-13; `16_C2` D9; `54_K3` D2, D3; `28_E5` D11; CT-078, CT-086, CT-071 | C1, with C2 and K3 | CF-054 (covers noindex only) | X1d-G-10 |
| X1-G-15 | ambiguity | **Redaction scope in stored job outputs.** REQ-I4-31 redacts quoted content and I2 drops citations. Paraphrases and derived `outputSchema` values whose only support is the suppressed source remain. That may satisfy a reference-scoped takedown; it may not satisfy erasure | REQ-I4-31; `47_I2` drill 12; `54_K3` D12; Y2 B11; CT-254, CT-273 | I4, with K3 (per-basis rule) | OQ-375 (global erasure), OQ-158 | X1d-G-7 |
| X1-G-16 | gap | **The I4 citation index has no owner.** `(doc_key \| entity_id) → (job_id, item_id)` is relied on by `28_E5` D10 step 7, `54_K3` D12, K3-FD-15 and the class-21 purge receipt (which waits on its watermark). CT-160 only *proposes* it, and `45_I4` has no such structure. RM2 verification for class 21, and recipient enumeration, cannot complete | `28_E5` D10; `54_K3` D12; `45_I4`; CT-160, CT-161, CT-162 | I4; X2 assigns a CT | CT-160 (proposal); OQ-158 | X1d-G-8 |
| **Corrections** | | | | | | |
| X1-G-17 | contradiction | **A cosmetic correction never reaches the KE under one reading.** REQ-D3-05 and F2 N2 key claim cascades on *material* changes only, but F2 D1/D6 uses a block-level gate. A few-token fix is cosmetic (Hamming ≤ 3), so the KE keeps the wrong value while Search shows the fix. The contracts register's CT-068 row also carries 22_D2's "re-emits only on material change" refinement, which reads on the first side. The fix therefore names the FC-1 emission predicate as well as F2's gate | `23_D3` D2, REQ-D3-05, N-3; `30_F2` D1, D6, N2; CT-068 (22_D2 refinement), CT-122, CT-174; INV-24 | F2, with D3 and E2/E4 (the FC-1 emission predicate) | — | X1d-G-2 |
| X1-G-18 | gap | **Erratum ≠ change.** A source retracting its own value and asserting a new one runs F4's `temporal_state` rule. The wrong value becomes a `normal` historical statement with an `INFERRED_TRANSITION` interval, so as-of reads, `extended` history and Agent Monitors history assert a fact that was never true. Nothing detects an erratum | `29_F1` D4, D7; `30_F2` D6; `32_F4` D5, D6.5; CT-170, CT-174, CT-191; INV-72, INV-91 | F4 (rule), with F2 (erratum signal) and F1 (basis vocabulary) | OQ-166 (retractions; G-18 is the erratum case it leaves) | X1d-G-3 |
| X1-G-19 | gap | **No value-correction intake.** `31_F3` D11 accepts entity-owner correction requests, but its outcomes are identity locks only. F4 has no human value outcome, K3 has no correction basis, and no contract carries the request | `31_F3` D11; `32_F4` D6; `54_K3` D2; CT-086, CT-188, CT-191, CT-361 | F4 (outcome), with K3 (intake) | OQ-196 (data-subject half), OQ-074 | X1d-G-1 |
| **Agentic money, wire and posture** | | | | | | |
| X1-G-20 | gap | **The Websets envelope has no defined size.** I4 leases "fixed price or `maxCostDollars`", and Websets have neither on the wire. I3's per-search ceiling has no value, the key's `budgetCents` is not in the minimum, and leasing the whole balance starves sibling searches and synchronous traffic on the same balance. A ceiling stop has no honest wire reason | `48_I3` D9; `45_I4` §5.2, D4, REQ-I4-02/11; `50_J1` D6; `11_B1` D6 §5; CT-047, CT-271, CT-287, CT-372, CT-375 | X2 (I3, J1; K4 prices) | Y10 X-11; CF-195 / OQ-370; RK-175 | X1c-G-1 |
| X1-G-21 | gap | **Q-39(b)'s clamp does not reach a running job.** "Spend clamped at once" applies to new requests. Per-step revalidation specifies only the `revoked` outcome, so a job whose envelope was leased before the key became `exposed` keeps spending to that envelope | Q-39(b); `54_K3` D9; `51_J2` D1, FD-2, REQ-J2-04; `45_I4` D4; CT-052, CT-293, CT-271 | X2 (J1, J2, I4) | CF-158 (resolved by Q-39(b)); CF-156 | X1c-G-2 |
| X1-G-22 | gap | **No robots rule for job-originated live fetches.** Stage 2 fetches URLs the controller chose, through C6's user-fetch identity. Q-39(a) and `20_C6` let only a *user-named* URL bypass generic groups. Q-39(a)'s principle implies the subpage rule (the user-token group, otherwise `*`) | `48_I3` §5.1, D4; `45_I4` §5.5; `20_C6` items 7–8, F3; `54_K3` D5 (INV-K3-g); `47_I2` D9; CT-221, CT-272 | X2 (K3, C6, I4); low-stakes q-candidate | CF-187 / CF-198 / OQ-348 (ruled Q-39(a)) | X1c-G-3 |
| X1-G-23 | ambiguity | **The wire mapping of Websets stop causes.** `canceledReason` ∈ {`webset_deleted`, `webset_canceled`, `out_of_credits`} (exact) has no value for a search-only cancel, a service-side failure, `credential_revoked` or a ceiling stop. B1 bills a cancel and a failure differently, so the customer sees `canceled` either way and cannot tell whether they were billed. INV-18 forbids widening the enum. Needs a fidelity probe | `11_B1` §4.6, D6(iv), D12; `48_I3` §4, §5.2(7), D8; `51_J2` FD-2; CT-033, CT-047, CT-043; INV-8, INV-18 | X2 (I3, B1) | CF-146 (related) | X1c-G-7 |
| X1-G-24 | contradiction | **The billable `websets.search` unit over-counts.** I3 D9 bills each H2 execution: 0.2 exec/s at 1.5 candidates/s, ≈ 7.5 candidates per billed search, against Exa's ≈ 85–150 (CL-104). The hard example bills ≈ $4.00 of searches vs Exa's ≈ $0.36. K4 prices executions as COGS only and does not reconcile the billed unit | `48_I3` D9, §1, F1, F3; `13_B2` `websets_searches_per_s_each`; `55_K4` DD5, F2; `11_B1` D6; CT-043 | X2 (I3, K4) | CF-201 / OQ-280 / RK-175 | X1c-G-13 |
| X1-G-25 | contradiction | **Enrichment cancel vs delete.** REQ-I3-01's acceptance says an enrichment *cancel* removes results. B1 §4.6 (exact) reserves removal for *delete*: a cancelled enrichment "cannot be resumed". The fate of completed, billed cells after a Webset cancel is undefined | `48_I3` REQ-I3-01; `11_B1` §4.6, D12; `03_A3`; CT-264, CT-033 | X2 (I3) | — | X1c-G-16 |
| X1-G-26 | ambiguity | **A cancelled `override` leaves mixed membership.** `override` is the default and re-evaluates existing items first. A cancel midway leaves live items verified under two criteria sets, and INV-133's "current verdict" has no defined criteria set | `48_I3` §5.2(5), D6, REQ-I3-12; `11_B1` §4.6; CT-262, CT-263; INV-133 | X2 (I3) | — | X1c-G-17 |
| **Migration cutover** (decision cluster DC-1 with X1-G-02) | | | | | | |
| X1-G-27 | gap | **The T2 per-replica rolling swap breaks h_min and the hot window.** With 3 replicas and h_min = 2, step 2 leaves 1 replica on A and 1 on B (in the EU, from step 1), so no space is bindable on h_min. Swapped replicas cannot serve A-bound requests, hedges or retries for the 15-minute hot window (INV-164). No note states the transition binding rule | `28_E5` D3, REQ-E5-08; `39_G5` D6, D7; `41_H2` DD3; `assumptions.csv` `min_replicas_*`; `13_B2` §4.7 | G5 (via OQ-389), with E5 and H2 | CF-205 / OQ-389; OQ-161; CF-090 | X1e-G-2 |
| X1-G-28 | gap | **Publication while the regions serve different spaces.** During the 24 h soak, home serves B and the EU serves A. G5 has one region-independent lineage (D8, INV-162) and rejects two (D11 (d)). Unstated: dual-view releases with M chosen per region (which conflicts with INV-161 once home's T2 drops A), an EU freeze (which breaks EU L1i), or a second lineage. The same question applies to the T0/T1 bake and the shadow lineage | `28_E5` D3, D4; `39_G5` §3, D8, D11; `25_E2` D5; CT-066, CT-144, CT-065; INV-161, INV-162 | G5, with E5 | OQ-161 | X1e-G-3 |
| X1-G-29 | contradiction | **E2's register retires A at cutover.** CT-134 holds `{serving, building?}`, so A's dual-write outputs fail binding condition (a) during the soak and the bake. E5 FD-3 itself says late A vectors are "stored, never bound". The register has no per-tier or per-region scope | `25_E2` D5; `28_E5` D3, D4, FD-3, REQ-E5-09; CT-134 | E2 | CF-093 (`revoked` state) | X1e-G-4 |
| X1-G-30 | contradiction | **The priority flip demotes a generation that still serves.** At ≈ T − 1 h, B takes the fresh class and A drops to `dual-write` while still serving (the EU until 125 h). The write pool is home-only, so EU T0 updates run at `dual-write` priority and dip under backlog. G2, E3 and E5 state three different class orders | `28_E5` D3; `26_E3` D1, D6, D11; `39_G5` D3; `36_G2` §6.8 | E5, with E3 | CF-089; Y5 §9.3 X-4, X-5 | X1e-G-5 |
| X1-G-31 | contradiction | **H1 still plans tier-mixed, two-encode migrations.** H1 lets R carry T0 on A and T1/T2 on B, with two encodes per execution (≈ 4 encoder GPUs). G2 D10(c), E5 D2/D3(d) and REQ-E5-04 forbid mixed spaces in a read set, and lite's 12 ms slack cannot absorb a second encode | `40_H1` Verdict 3, D3, DD-2, REQ-H1-05, REQ-H1-20; `36_G2` D2, D10; `28_E5` D2, D3, REQ-E5-04 | H1 (X2) | DI-317 | X1e-G-10 |
| X1-G-32 | contradiction | **The rollout domain contradicts K2.** K2 requires every model change to roll out one failure domain at a time, with bake and halt-on-burn. The embedding switch is atomic per region across all replica groups. INV-11 forbids mixing within a request, not across requests, so per-domain or per-fraction binding is possible but is OQ-161 (open) | `53_K2` D6, REQ-K2-16; `28_E5` D3, REQ-E5-04; `36_G2` D10; `39_G5` D6 | K2, with E5 (X2) | OQ-161 | X1e-G-11 |
| **Migration capacity, gates and evaluation** | | | | | | |
| X1-G-33 | gap | **No pool runs dual-write.** Dual-write needs ≈ 170 GPUs mean and ≈ 221 at peak, and ≈ 99 in the bake. Fresh shares are reserved, lent GPUs are barred, troughs are already used, and the block is consumed by the backfill and ends at 96 h of 197 h. Pricing it at on-demand list breaks REQ-K4-18. The figure depends on X1-G-04 (F8) | `26_E3` D6, D7, D8; `27_E4`; `28_E5` §0, D3; `55_K4` D2, REQ-K4-18; REQ-E3-22 | E3, with K4 | CF-083, CF-092; OQ-380 (posture) | X1e-G-6 |
| X1-G-34 | contradiction | **The timeline gives gates no wall time.** E5 gives G-T0 and G-T1 0 h and `verifying` 12 h. K1's M class needs the full suite with human-labelled diffs, typically ≤ 48 h. Either the block idles (≈ $12.2k/h) or the backfill runs speculatively, eroding the ≈ $1.1M abort option. A 48 h verify adds ≈ $42k of dual-write | `28_E5` D3, REQ-E5-06/07; `52_K1` D2, D7, D15; CT-344, CT-345 | E5, with K1 | CF-188 | X1e-G-7 |
| X1-G-35 | gap | **There is no frame for an A-vs-B paired replay.** K1's open frames are month-old releases in space A. ≈ 100% / 67% / 15% of T0 / T1 / T2 documents differ from C0, and embedding those versions would cost ≈ 41k GPU-h. No note chooses among a C0 frame, a re-embedded frame or closed-corpus-only gates | `52_K1` D3; `28_E5` §0, D3; CT-342 | K1 | CF-190 | X1e-G-8 |
| X1-G-36 | contradiction | **Dark reads vs K1's shadow rule.** E5 runs dark reads on ≤ 1% of non-ZDR traffic through the pin pool. K1 allows shadow execution on opted-in traffic only (0.1%), and Q-41(f) keeps opt-in eval logs as the working default. The pin pool serves registered pins, not staged unpublished releases | `28_E5` D3, REQ-E5-27; `52_K1` D11, REQ-K1-29; `39_G5` §6.6, D7; CT-331; INV-173 (INV-K1-e) | K1, with K3 and G5 | OQ-071; Q-41(f) | X1e-G-9 |

### 3.4 Minors

| Id | Kind | Item | Refs | Proposed owner | Existing ids | From |
|---|---|---|---|---|---|---|
| **Write path and publication** | | | | | | |
| X1-G-37 | contradiction | Two allocations of L1i's publish segment. G5 books cut wait + activation (≤ 10 s) inside `bud_l1_publish` (≈ 57 s). E4 books cut wait in `bud_l1_commit` and activation (20 s p50) in a new `bud_l1_activate`. Accounting only: both are inside 300 s | `39_G5` §1.3, REQ-G5-04; `27_E4` D6 | X2 / B2 worksheet, with G5 and E4 | CF-085 (a different pair); DI-258 | X1a-G-6 |
| X1-G-38 | ambiguity | Who emits FC-1 `withdraw(basis)` for a suppression. The docs committer writes feed records only with a row change, and a suppression changes no docs row until the purge cycle's logical delete (≤ 6.5 d). F2 also consumes CT-071 directly (the RM1 path) | `14_B3` D9; `27_E4` D2; `30_F2` §3; CT-068, CT-150, CT-071 | E4, with E5 | — | X1d-G-11 |
| **Identity and vocabulary** | | | | | | |
| X1-G-39 | ambiguity | "KE claim" in B4, H3, H4 and H5 denotes an F1 *statement* (CT-170) at `K_R`, not a per-source claim (CT-167): a third homonym beyond CF-150. **Facet on CF-150** | `29_F1` §3.2, §3.5; `12_B4`; `42_H3`; `43_H4`; `44_H5` D14 | X2 (glossary) | **CF-150** | X1b-G-8 |
| X1-G-40 | contradiction | The "held" homonym across CT-271. J1's `Reservation.state` uses `held` for an *active* reservation (`held/settled/released`). I4's ledger kinds use `held` for uncertain COGS frozen until reconciliation (`pending/posted/voided/held`; INV-139) | `50_J1` §4; `45_I4` §4, DD1; CT-271 | X2 (vocabulary), with J1 and I4 | CF-150, CF-151 (pattern) | X1c-G-12 |
| X1-G-41 | contradiction | The metering event id for a job step is defined twice. I4 uses `H(jobId, stepId, unit)`. J1's CT-043 uses `H(source, requestId\|jobId, stage, seq)`, and its "highest stage per request" aggregation could collapse a job's step events | `45_I4` §5.5, REQ-I4-15; `50_J1` §4, D7; CT-043, CT-273; INV-16 | J1, with I4 | — | X1c-G-19 |
| **KE serving** | | | | | | |
| X1-G-42 | gap | **The Q-39(d) warm tier is unspecified (merged, met on three walks).** No note defines the KE "warm tier" where `product` entities are served: <br>• (a) its read latency and `K_R` consistency for H5's `entities[]` join (assumed 10–30 ms, `ke_partial` cap); <br>• (d) its visibility lane (an L6 equivalent) and `t_safe` rule, so a product correction's KE latency is unbounded on paper; <br>• (e) its behaviour across an encoder switch (`D`). <br>C3-tier scope, so minor at C0 | Q-39(d); `33_F5` N7; `44_H5` §1.4, D14; `11_B1` D13; CT-067, CT-202, CT-205 | F5, with B2 (re-size) and H5 | OQ-211 (ruled Q-39(d)); Y8 X-14; CF-096 | X1a-G-7 + X1d-G-13 + X1e-G-15 (warm-tier half) |
| X1-G-43 | contradiction | Vendor "L2" has two end events. `14_B3` D3 ends L2 at `t_act` (web) or `t_ke_vis` (KE). `30_F2` D10's "live L2" ends at `t_ke_commit` (p99 ≤ 15 min), and for vendor rows L8 also starts at `t_accept` | `14_B3` D3; `30_F2` D2, D10 | B3 text at X2, with F2 | Y6 X-2 | X1b-G-9 (split) |
| **Removal and corrections** | | | | | | |
| X1-G-44 | ambiguity | Find Similar with a suppressed seed. H3 D10 sends a non-servable seed to C6, which refuses legal and erasure bases. The request-level outcome is unspecified, as is whether the stored seed vector may be used | `42_H3` D10; `20_C6`; `14_B3` D11; CT-030, CT-230, CT-315, CT-104 | H3, with B1 | — (cf. X1-G-64) | X1d-G-12 |
| X1-G-45 | gap | I3's novelty memory (CT-267: summary vectors and summaries for up to 2,000 deliveries or 365 days) is not a registered copy class. Vectors count as content, and 365 d > RM2 | `48_I3` §4, §5.3; `28_E5` D9; CT-267, CT-161; INV-68 | I3, with E5 | — | X1d-G-9 |
| X1-G-46 | ambiguity | After an origin document corrects itself, its uncorrected near-duplicate copies still witness the old value inside the same structural copy group. How that group votes is unspecified | `32_F4` D2; `23_D3` N-4; CT-193, CT-123 | F4 | — | X1d-G-4 |
| X1-G-47 | gap | `redeliverMaterialUpdates` keys on `last_material_release`, which a cosmetic correction never moves, so even the opt-in never re-delivers a corrected article | `48_I3` D12, DD4; CT-268, CT-267; INV-136 | I3, with G5 (the stamp) | CF-141 (no producer; separate), OQ-277 | X1d-G-5 |
| **Agentic cancel** | | | | | | |
| X1-G-48 | ambiguity | Which J1 rate class admits a Websets cancel (`websets` 20 QPS or `jobs-control`). A cancel could be 429'd behind the creates it is trying to stop (INV-6) | `50_J1` D3, F1; `11_B1` §4.6; CT-033, CT-044 | J1 | — | X1c-G-4 |
| X1-G-49 | gap | Webset (container) cancel is not specified as an operation. Unstated: atomic fan-out to every non-terminal child in one team-shard transaction; create-vs-cancel races; whether monitors keep firing; the ack bound for N children | `11_B1` §4.6, D12; `45_I4` DD3, D13; `48_I3` D1, §4; CT-033, CT-037, CT-047 | I3, I4 | — | X1c-G-5 |
| X1-G-50 | ambiguity | The derived Webset status omits the internal `cancelling`, while B1 promises "`idle`" at the cancel. **Facet on CF-146** (extends it to containers) | `48_I3` §4; `11_B1` D12; `45_I4` DD3(1); CT-047 | I3 | **CF-146** | X1c-G-6 |
| X1-G-51 | ambiguity | The fence wording. REQ-I4-03 and DD3 condition P1/P3 on "a non-terminal state", but `cancelling` is internal and non-terminal. The fence must be on `state ∈ {queued, running}` at `state_version` | `45_I4` DD3, §5.3, REQ-I4-03/12; `14_B3` D12; CT-047, CT-271, CT-273; INV-12, INV-138 | I4 | — | X1c-G-8 |
| X1-G-52 | gap | CT-016 maps the cancel id only to "drop queued work". A running self-hosted `generate` is not aborted, so the 5 s abort bound holds only for external streams, and nothing bounds `cancelling` before the job goes terminal and frees its concurrency slot | `26_E3` §2; `45_I4` §0.3, DD3(4), REQ-I4-12; `48_I3` D15; `55_K4` D3; CT-016 | E3, I4 | Y9 X-1 | X1c-G-9 |
| X1-G-53 | gap | Cancel propagation omits F5 KE cursors (no `release` call; pins hold `K_floor` and the tenant's cursor admission until expiry, F6) and direct C6 live fetches | `33_F5` §7.8, D10, N17; `45_I4` DD3(3); CT-072, CT-221, CT-272 | F5, I4 | — | X1c-G-10 |
| X1-G-54 | ambiguity | Orphan verdicts (results after the cancel `seq`) are not reusable by later searches, so verifications already held are paid for again. INV-135's scope is unclear | `45_I4` §5.3, D5, D9; `48_I3` D6, REQ-I3-11; CT-262, CT-273; INV-135, INV-138 | I3 | — | X1c-G-11 |
| X1-G-55 | gap | No note enumerates the 19 Websets event types. The events and payloads emitted on a search cancel, the Webset going `idle` and a delete are unspecified. Needs a fidelity probe | `11_B1` §4.6, D12; `03_A3`; `48_I3` D10; CT-035; INV-18 | I3, B1 | OQ-283 | X1c-G-14 |
| X1-G-56 | gap | A cross-region DR restore of the job store (PITR, RPO ≤ 5 min) can lose an acknowledged cancel and resume a cancelled job. K2 D8 restores the deny set first but says nothing about non-terminal jobs | `53_K2` D7, D8, drill K2-7; `45_I4` D13, REQ-I4-12; CT-047; INV-6 | K2, I4 | CF-194 (consistent) | X1c-G-18 |
| **Migration** | | | | | | |
| X1-G-57 | gap | The runbook omits B's `RouterRelease` (exemplars, kNN calibration) and C1's `FusionPolicy` α keyed to `space_id`. Without them, H1 abstains to the baseline and H3 falls back to RRF at cutover, a quality step the M gate did not measure | `40_H1` D3, D4, D11; `42_H3` D3, REQ-H3-22; `28_E5` D3; CT-218, CT-228, CT-144, CT-344 | E5 (runbook), with H1 and H3 | — | X1e-G-12 |
| X1-G-58 | gap | E3 retires a model set from rotation 30 min after the hot window, but a minutes-scale rollback during the 72 h bake needs M_A at `floor_met` in every region | `26_E3` D3; `28_E5` D4, REQ-E5-09; CT-145 | E3 | — | X1e-G-13 |
| X1-G-59 | gap | INV-59's archive covers 7-day pins only. K1 frames (30–60 d) and frozen cuts rooted before cutover need M_A's encoder, codebooks and segments beyond E5's 7-day horizon | `26_E3` D3; `28_E5` D4, REQ-E5-10; `52_K1` D3 | E3, with K1 | CF-190 | X1e-G-14 |
| X1-G-60 | gap | The KE D+1 build and the blue/green replica have no timeline slot. A fourth replica for soak + bake is ≈ 96 h, ≈ $15k | `28_E5` D3; `33_F5` §7.7, D11 | F5, with E5 | CF-096, OQ-159, CF-114 | X1e-G-15 (KE-timeline half) |
| X1-G-61 | contradiction | G2 sizes the re-embed at ≈ 1,080 GPUs for ≤ 7 days, echoed in Y7. E3 and E5 plan a 2,048-GPU, 4-day block | `36_G2` §6.8, D10; `26_E3` D8; `28_E5` D3; `Y7` §6.5 | G2 (text alignment at X2) | CF-083 (resolved; settles 4,000 only) | X1e-G-16 |
| X1-G-62 | ambiguity | K4 states the block cost as $1.17M (booked hours, F4) and as $1.08M (used GPU-h, D9). Headline figures need one convention | `55_K4` F4, D9 | K4 | CF-092 | X1e-G-17 |
| X1-G-63 | ambiguity | E5 D1 justifies split regions with "a tenant sees one region (INV-10)". That is true only for region-pinned tenants. Unpinned tenants can see both spaces during the soak; each request is still valid (INV-11) | `28_E5` D1; `11_B1` REQ-B1-13; `50_J1` | E5, with B1 | — | X1e-G-18 |
| X1-G-64 | gap | Find Similar's client-visible calibrated-cosine `score` changes scale when M switches. No B1 statement covers score comparability across model sets | `42_H3` D10, REQ-H3-20; `11_B1` REQ-B1-42, REQ-B1-13; `43_H4` §6.3 | B1, with H3 | — (cf. X1-G-44) | X1e-G-19 |
| **Measurement** | | | | | | |
| X1-G-65 | gap | **K2's SLI and drill catalogue omits lanes the walks rely on (merged).** <br>• (b) L8, L9, L10 have no SLI, so the KE "minutes" chain is partly unmeasured. <br>• (c) No cancel SLIs: ack p99, abort p99, zero dispatches after the cancel, work-after-cancel tokens. I4's cancel drill 6 is absent from the catalogue | `53_K2` FR3, SLO table; `45_I4` §0.3, drill 6; REQ-F2-04, REQ-F3-23, REQ-F4-25; CT-360 | K2 | Y6 X-2 | X1b-G-9 (SLI half) + X1c-G-15 |

### 3.5 Decision clusters for X2, and walker proposals reconciled

**Decision clusters** (items that should be ruled together):

| Cluster | Items | Why together | Mechanism rows | Suggested ADR scope |
|---|---|---|---|---|
| **DC-1 Migration cutover** | X1-G-02, -27, -28, -32 (+ -29, -30) | One decision on how a structural release changes M per region, tier and replica | OQ-161, OQ-389, CF-205, CF-090 | X1e's hedge: releases from cutover to contract carry both generations' vector views per tier, with M chosen per region; T0 stages on a temporary T0-only replica group (REQ-G5-22); T2 swaps per replica under an explicit transition binding rule, or declares a `degraded` window with an alarm; INV-161 read per region and per bindable view; CT-134 gains a post-cutover slot (X1-G-29); A keeps fresh-class priority until its last regional cutover (X1-G-30) |
| **DC-2 Removal reach into derived copies** | X1-G-13, -15, -16, -45, -06, -38, -44 | One rule (F2): derived artifacts carry support provenance and are filtered at read time | CT-071, CT-160, CT-161, CT-363 | REQ-X1-04 |
| **DC-3 KE → web seam** | X1-G-01, -08, -09, -11, -12 | The renderer's contract carries the link-role row, `ke_cut` progress, attribution and `support_sources`, and fixes which observation a band-0 result is | CT-069, CT-187, CT-242, CT-066 | one renderer CT (X1b's `EntityPageRender{…}` sketch) + CT-242 item kind |
| **DC-4 Identity and vocabulary** | X1-G-07, -08, -39, -40, -41 | One glossary pass with a lint | CF-051, CF-074, CF-150, CF-151 | REQ-X1-06 |
| **DC-5 Websets money** | X1-G-20, -21, -24, -23 | Envelope, clamp, billed unit and the stop reasons on the wire are one ledger story | CT-271, CT-043, CT-033; Y10 X-11 | envelope = min(ceiling, key budget, team available), leased in rolling ≤ 60 s chunks; one unit; one stop-cause table |
| **DC-6 Corrections** | X1-G-17, -18, -19, -46, -47 | No correction contract exists; the change path must carry small edits and errata | CT-068, CT-191, CT-268 | X1d's recommendations |
| **DC-7 Migration capacity and gates** | X1-G-33, -34, -35, -36, -04 | Pool, gate time, frame and dark-read eligibility are one impact-plan schema | CT-157, CT-344, REQ-E3-22, REQ-K4-18 | REQ-X1e-06…09 |

**Walker proposals reconciled.**

- **D-R1: removal reach for KE-rendered documents (X1-G-13).** The two walkers proposed different mechanisms:
  - X1b-G-7 recommends suppressing the **whole** entity page at read time until it is re-rendered;
  - X1d-G-6 recommends that H5 filter the page's **citations and source-only values** at hydration, using the revision's `support_sources`, with a priority re-render as hygiene.

  **Consolidated recommendation:** the field-level hydration filter is the authority wherever the renderer records per-field `support_sources` (X1-G-01 must require that). Whole-page suppression is the fallback for any rendered document without per-field provenance (for example at v0), and while the deny epoch is newer than the page's render and provenance is incomplete. A priority FC-2 re-render inside RM1 is hygiene in both cases. This keeps RM1 p99 ≤ 15 min, never hides more than the provenance forces, and matches `14_B3` D11's split between authority and hygiene.
- **D-R2: the `doc_key` reading.** X1d used B3's reading in its identifier table, but its enforcement table needs the D3/E1/E2 reading (F4). The consolidation adopts X1a-G-4's proposal; X1d's table rows stand as written.
- **D-R3: K2 measurement.** X1b-G-9 and X1c-G-15 both ask K2 for SLIs. They are merged into X1-G-65, and the lane-definition half is split out to B3 and F2 (X1-G-43).

### 3.6 Walker id → X1 id

- **X1a:** G-1→**03**, G-2→**04**, G-3→**05**, G-4→**07**, G-5→**06**, G-6→**37**, G-7→**42**.
- **X1b:** G-1→**01**, G-2→**09**, G-3→**10**, G-4→**11**, G-5→**12**, G-6→**08**, G-7→**13**, G-8→**39**, G-9→**43** + **65**.
- **X1c:** G-1→**20**, G-2→**21**, G-3→**22**, G-4→**48**, G-5→**49**, G-6→**50**, G-7→**23**, G-8→**51**, G-9→**52**, G-10→**53**, G-11→**54**, G-12→**40**, G-13→**24**, G-14→**55**, G-15→**65**, G-16→**25**, G-17→**26**, G-18→**56**, G-19→**41**.
- **X1d:** G-1→**19**, G-2→**17**, G-3→**18**, G-4→**46**, G-5→**47**, G-6→**13**, G-7→**15**, G-8→**16**, G-9→**45**, G-10→**14**, G-11→**38**, G-12→**44**, G-13→**42**.
- **X1e:** G-1→**02**, G-2→**27**, G-3→**28**, G-4→**29**, G-5→**30**, G-6→**33**, G-7→**34**, G-8→**35**, G-9→**36**, G-10→**31**, G-11→**32**, G-12→**57**, G-13→**58**, G-14→**59**, G-15→**42** + **60**, G-16→**61**, G-17→**62**, G-18→**63**, G-19→**64**.

---

## 4. Invariants exercised, per walkthrough

"Held" means the walk traced the mechanism that upholds the invariant on its path. "At risk" names the X1 item that threatens it. Each list covers the main path and the variants, as the walk file cites them.

**(a) URL → cited result.**
- **Held** (cited as upheld on the main path or a variant): INV-1, 2, 3, 5, 6, 7, 10, 11, 12, 13, 16, 18, 20, 21, 30–37, 41–45, 47–51, 53/54, 57, 58, 60, 61, 65, 107–110, 112, 113, 115, 117–120, 122–124, 126–129, 131, 146, 147, 150–157, 161, 162, 164–169, 173, 174, 176, 187 (Q-39(a)).
- **At risk:**
  - INV-4: meta `noindex`, X1-G-06;
  - INV-24: holds only if embedding follows admission, X1-G-04;
  - INV-26 / INV-63: outlinks under RED have no buffering rule, X1-G-05;
  - INV-116 / INV-17: they depend on the `doc_key` reading, X1-G-07;
  - INV-8: holds through `ke_partial`, with an unknown miss rate, X1-G-42;
  - INV-180/182: under home loss, the Q-41(f) default, CF-191 (registered).

**(b) Vendor row + page → entity answer.**
- **Held:** INV-2, 3, 6, 8, 9, 10, 12, 13, 15, 16, 24, 74, 76, 77, 80, 84, 86, 88, 89, 91, 92, 95, 100, 127, 129, 187.
- **At risk:**
  - INV-1 and INV-17: is the synthetic page observation in scope, and what is its tier? X1-G-01;
  - INV-4: X1-G-13;
  - INV-5 / INV-128: X1-G-11, X1-G-12;
  - INV-7: X1-G-43;
  - INV-11: `K_R` freeze, X1-G-09; mixed observations, X1-G-11;
  - INV-20 / INV-21: an attribute detector must stay registry-bound, X1-G-10;
  - INV-70, 78, 79: X1-G-12, X1-G-13;
  - INV-81 / INV-82 and INV-116: X1-G-08.

**(c) Websets cancellation.**
- **Held:** INV-2, 4, 5, 10, 11, 14, 15, 19, 134, 138, 139, 140, 141, 142.
- **Held with a caveat:**
  - INV-6: envelope size, X1-G-20; `exposed` clamp, X1-G-21;
  - INV-8: stop causes with no wire value, X1-G-23;
  - INV-12: fence wording, X1-G-51;
  - INV-16: metering id defined twice, X1-G-41;
  - INV-18: closed enum, X1-G-23, X1-G-55;
  - INV-133: X1-G-26;
  - INV-135: orphans paid for again, X1-G-54;
  - INV-137: cells after a cancel, X1-G-25;
  - INV-187 / INV-K3-g: the job-originated fetch case, X1-G-22.

**(d) Correction and takedown.**
- **Held:** INV-1, 2, 3, 7, 9, 12, 13, 14, 15, 16, 52, 72 (retraction ≠ negation), 76, 77, 89, 92, 95, 100, 134, 165, 166, 167, 178, 186, 187. INV-153 holds as written: it covers rare terms only, and the lexical carry for common terms is disclosed.
- **At risk:**
  - INV-4: X1-G-13, -15, -16, -44, -45;
  - INV-5 / INV-24: X1-G-17;
  - INV-91: X1-G-18;
  - INV-68: X1-G-45;
  - INV-136: X1-G-47;
  - INV-29: the lift, X1-G-14;
  - INV-11: carried entries, CF-165 (registered);
  - INV-180/181/182: removal under home loss, CF-191 / OQ-369 (Q-41(f) default).

**(e) Embedding migration.**
- **Held:** INV-2, 4, 5, 16, 25, 53, 54, 57, 60, 61, 63, 66, 67, 68, 69, 108, 154, 155, 157, 162.
- **At risk:**
  - INV-3: X1-G-28;
  - INV-6: X1-G-33;
  - INV-8: X1-G-57;
  - INV-10: wording, X1-G-63;
  - INV-11: X1-G-27, -28, -31;
  - INV-12: X1-G-29;
  - INV-59: X1-G-58, -59;
  - INV-65: X1-G-02, -27;
  - INV-161: X1-G-02, -28;
  - INV-164: X1-G-27;
  - INV-173 (INV-K1-e): X1-G-36.

**Cross-walk matrix** (invariants exercised by at least three walks; ✓ held, ⚠ at risk with the X1 item, · not exercised):

| INV | (a) | (b) | (c) | (d) | (e) |
|---|---|---|---|---|---|
| INV-2 keyed derivation | ✓ | ✓ | ✓ | ✓ | ✓ |
| INV-4 removal dominates | ⚠ 06 | ⚠ 13 | ✓ | ⚠ 13, 15, 16, 44, 45 | ✓ |
| INV-5 lineage | ✓ | ⚠ 11, 12 | ✓ | ⚠ 17 | ✓ |
| INV-6 budget ownership | ✓ | ✓ | ⚠ 20, 21 | ✓ | ⚠ 33 |
| INV-8 fail loud | ⚠ 42 | ✓ | ⚠ 23 | ✓ | ⚠ 57 |
| INV-10 region confinement | ✓ | ✓ | ✓ | · | ⚠ 63 (wording) |
| INV-11 one read set | ✓ | ⚠ 09, 11 | ✓ | ⚠ CF-165 | ⚠ 27, 28, 31 |
| INV-12 fenced publication | ✓ | ✓ | ⚠ 51 (wording) | ✓ | ⚠ 29 |
| INV-16 exactly-once effects | ✓ | ✓ | ⚠ 41 | ✓ | ✓ |
| INV-24 no wasted expensive work | ⚠ 04 | ✓ | · | ⚠ 17 | · |
| INV-187 most-restrictive robots | ✓ | ✓ | ⚠ 22 | ✓ | · |

**Reading the matrix.**
- INV-2 is the only invariant that held on all five walks with no caveat.
- INV-4 and INV-11 carry the most risk. INV-4's risk comes through derived copies (F2). INV-11's comes through cross-stack seams: the KE cut under backfill, a band-0 result mixing two observations, and two spaces across regions.
- INV-6 is weak only where money is pre-leased (Websets) or capacity is unowned (dual-write).

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (CL-012, S-003, event 2026-11-05): crawl → retrievable is about 3 min at p50 ("less than five minutes").
> - **DISCLOSED** (CL-039, 2025-01…2026-11): Exa runs its own GPU fleets and did a dual-write backfill on up to 4,000 GPUs.
> - **DOCUMENTED** (CL-069, superseded by 04_A4 F16; policy update 2026-11-13): a `noindex` removes an indexed page only after the crawler next re-fetches it.
> - **DOCUMENTED** (CL-104, re-verified by 04_A4; 2026-11-17): Websets examples report 454 candidates for 100 matches and over 6,000 for 19.
> - **UNKNOWN:** the takedown process, correction intake, cancel internals and migration cutover mechanics.

**Walk summaries** (non-normative; one row per walk: the path, its headline number, a common misreading and the gap the walk found):

| Walk | Scenario | Path | The number | Common misreading | Gap found |
|---|---|---|---|---|---|
| (a) | "Trace a page to a cited answer" | candidate → one key → fresh class → verdict → permit → observation → CPU derivations → admit → embed → release → bind read set → retrieve with deny → rerank on indexed text → pack → verify → cite | ≈ 4 min p50 to searchable; Δ ≈ 80 of 115 s | "embedding happens on fetch": only admitted, changed documents | meta-tag `noindex` and outlinks have no owner (X1-G-06, -05) |
| (b) | "A dataset and a web page describe one company; answer a question about it" | claims about mentions → resolve → statements → revision → entity page → release `ke_cut` → one read set → web and KE branches → pack → cite page + source | ≈ 21 min KE-native vs ≈ 82 min in Answer | "the KE is fresh, so Answer is fresh": Answer reads at `ke_cut` | the renderer has no owner; withdrawn values stay quotable in page text (X1-G-01, -13) |
| (c) | "Cancel a long-running job with 40 calls in flight" | log the cancel before the ack → fence later commits → abort streams → orphans unbilled → bill by log order → items stay | ack ≤ 1 s, abort ≤ 5 s p99 | "stop at the next step boundary": a 3-minute generation keeps spending | the envelope has no size; a leaked key's clamp misses running jobs (X1-G-20, -21) |
| (d) | "A source fixes a fact; a rights-holder sends a takedown" | correction = newer observation on the ordinary path, per-surface clocks · takedown = review → one record → deny epoch everywhere → verified purge | RM1 p99 ≤ 15 min; deny set ≈ 125 MB per 10⁸ keys | "the KE overwrites the value": new versions, history kept | a two-token fix may never reach the KE; an erratum becomes history (X1-G-17, -18) |
| (e) | "Ship a new embedding model over 10¹¹ pages" | register → impact plan → dual-write → keyed backfill per tier with gates → parity → per-region structural release → soak → bake → contract | ≈ 197 h, ≈ $1.37M | "swap in place": T0's rescoring vectors change too | T0 doesn't fit in place; the rolling swap breaks h_min (X1-G-02, -27) |

---

## Open questions

1. **DC-1 cutover ADR (X1-G-02, -27, -28, -32).** One X2 decision. *Hedge:* X1e's (§3.5): dual-view releases with M chosen per region, a temporary T0 replica group, an explicit T2 transition binding rule or a declared `degraded` window, and INV-161 read per region. Not an operator question, but it re-prices the migration (K4 re-derives the ≈ $1.37M).
2. **D-R1 (X1-G-13) mechanism.** Does X2 accept the field-level hydration filter as the authority, with whole-page suppression as the fallback for rendered documents that lack per-field provenance? *Hedge:* yes (§3.5).
3. **X1-G-09 option.** May an entity page lag its entity's newest `rev` on the backfill lane by a bounded, disclosed age (X1b's option (a))? *Hedge:* yes, with the bound in `14_B3` D9. Note that it raises the importance of D-R1, because lagging pages can carry withdrawn values.
4. **X1-G-04 before X1-G-33.** Rule selection-before-embedding (reading (a)) first. Every migration and embedding-capacity figure assumes it (F8).
5. **`K_floor` budget (F6).** F5 sets one budget across `ke_cut` lag, cursor pins and job pins. *Hedge:* alarm at 50% of the MVCC window.
6. **q-candidate 1: X1-G-22, low stakes.** Do job-originated live fetches follow the subpage rule (the user-token group, otherwise `*`, never more permissive than `*`)? *Hedge:* yes. It follows from Q-39(a)'s principle, and the coordinator may rule it under Q-25.
7. **q-candidate 2: X1-G-19.** Should the clone offer a value-correction channel at all? Exa documents none (UNKNOWN). *Hedge:* an internal intake at C0 whose outcomes are only a recrawl and a review item, never an editorial value write. A public surface is `extended`, C1 or later.
8. **q-candidate 3: X1-G-15, legal.** Under erasure, must stored job outputs lose values *derived* from the erased source, or only quotes and citations? *Hedge:* a takedown drops quote and citation. Erasure also hides `outputSchema` fields whose only support is the erased source, read as `unknown` in `extended`.
9. **Fidelity probe (X1-G-23, -55).** May compat omit `canceledReason` on a search-only cancel, and which of the 19 Websets event types fire on a cancel and a delete? This needs a Q-12 probe within the $10 cap. *Hedge until probed:* omit the field, emit no new event types (INV-18), and carry the internal stop reason in `extended`.
10. **Re-walk after X2.** Should Y13 re-run the five walks against HLD v2 (REQ-X1-12)? *Hedge:* yes, as short deltas.

Existing operator rows touched but unchanged: OQ-155 (bake window; X1e found three positions), OQ-158, OQ-172 (Q-C), OQ-284, OQ-322, OQ-375.

## Spec requirements emitted

The 63 walker requirements stand under their own ids (REQ-X1a-01…10, REQ-X1b-01…10, REQ-X1c-01…19, REQ-X1d-01…11, REQ-X1e-01…13), each with the acceptance hook its walk file gives. The list below adds the consolidated and cross-walk requirements, and records which walker requirements each subsumes or reconciles.

1. **REQ-X1-01 (MUST)** The five walks run as golden end-to-end tests in X4's harness. Each test emits propagation stamps (CT-156) at every hop and asserts the per-lane start and end events and targets given in its walk file:
   - (a) a canary URL in a controlled news sitemap, searched and cited;
   - (b) a fictional company from one vendor delivery plus one crawled page, with an Answer whose lineage reaches both observations;
   - (c) a Webset cancelled with ≥ 30 calls in flight;
   - (d) one two-token correction and one takedown with counter-notice;
   - (e) a reduced-scale embedding migration rehearsal through soak and rollback.

   It subsumes REQ-X1a-08, REQ-X1b-01, REQ-X1c-01 and REQ-X1d-11, and adds (e). *Acceptance:* the harness reports pass or fail per walk, lane timings, and on failure the dossier's first blocking stage (CT-355).
2. **REQ-X1-02 (MUST)** X2 dispositions every X1-G item. Blockers and majors get an ADR or a register resolution before Y13 carries HLD v2. Minors get at least an owner-assigned register row with a status. *Acceptance:* each of the 65 ids appears in X2's output with an owner and a status other than "open, unowned". Y13 cites the ADRs for X1-G-01 and X1-G-02.
3. **REQ-X1-03 (MUST)** Edge completeness. Every contract in the contracts register with a producer and a consumer names its transport (an E4 edge-register entry, an API or a table read) and exactly one owner. Every E2 DAG emission node maps to an E4 edge. This closes X1-G-01, -04, -05, -06, -16 and -38 as a class (F3). *Acceptance:* a register lint finds zero producer–consumer pairs without a transport or an owner.
4. **REQ-X1-04 (MUST)** Removal reach for derived copies (DC-2; D-R1):
   - every artifact that renders, quotes, summarises or embeds another document's content records its `support_sources`. This covers entity pages, view (d) documents, ContextPack segments, stored job outputs, novelty memory and stored seed vectors;
   - the artifact is filtered against the current deny epoch at read time, field by field where per-field provenance exists;
   - an artifact without per-field provenance is suppressed whole while any support is suppressed.

   It reconciles REQ-X1b-08 with REQ-X1d-03 and frames REQ-X1a-05, REQ-X1d-05, REQ-X1d-06, REQ-X1d-07 and REQ-X1d-10. *Acceptance:* a suppression canary per derived class (REQ-K2-08 extended) resurfaces zero times after RM1 p99 ≤ 15 min, and no derived artifact class is missing from the copy-class registry (CT-161).
5. **REQ-X1-05 (MUST)** The Q-39(d) warm tier is specified once: placement, read latency per caller class, `K_R` and `t_safe` behaviour with a visibility lane, and behaviour across an encoder-generation switch (X1-G-42). It subsumes REQ-X1a-07. *Acceptance:* a C3 fixture with product primary subjects reports join latency, the `ke_partial` rate and the warm-tier visibility lag per region. A migration rehearsal shows no product-entity vector bound to the wrong generation.
6. **REQ-X1-06 (MUST)** One identity and vocabulary table covers `doc_key`, entity-link roles, "KE statement item", reservation and ledger states, and the job-step metering event id. Each term has one definition in the glossary and names the contract that carries it (DC-4). It subsumes REQ-X1a-04, REQ-X1b-07, REQ-X1b-10, REQ-X1c-18 and REQ-X1c-19. *Acceptance:* a glossary lint finds each term defined once. CT-187's roles, CT-271's states and CT-043's id formula match the table.
7. **REQ-X1-07 (MUST)** The migration cutover is one ADR covering X1-G-02, -27, -28, -29, -30 and -32, with OQ-161 and OQ-389 (DC-1). It subsumes REQ-X1e-01…05 and REQ-X1e-13 as its acceptance set. *Acceptance:* a reduced-scale rehearsal in which home binds M_B and the EU binds M_A, data releases continue every Δ, no request binds below h_min without disclosure, and no replica activates a release whose bindable views are not resident.
8. **REQ-X1-08 (SHOULD)** Every lane on a walk's critical path has a K2 SLI with a named start event, end event, population and region: LD1, LD2, LR1, L1c, L1i, L2 (one definition), L6–L10, RM0–RM2, cancel ack and abort, and migration state durations (X1-G-43, -65). It subsumes REQ-X1b-09 and REQ-X1c-15. *Acceptance:* K2's catalogue lists each SLI, and a per-region lane dashboard exists.
9. **REQ-X1-09 (SHOULD)** F5 states one `K_floor` budget covering release `ke_cut` lag, open cursor pins and job pins, with an alarm before KE joins fail loud (F6; X1-G-09, -53). *Acceptance:* a replay with a frozen `ke_cut` and 10⁴ open cursors raises the alarm before the KE fails loud, and a cancelled job's cursors are released ≤ 5 s after terminal.
10. **REQ-X1-10 (SHOULD)** The spec publishes one per-surface freshness table, surface × source family. It covers Contents, Search, `entities[]`, the entity page, KE-native reads, Agent Monitors, Websets cells, Search Monitor deliveries, stored outputs and Snapshot. For each it gives the lanes summed, the clock disclosed, and whether that surface ever reflects a correction (merging X1b §2 and X1d §1.3). *Acceptance:* the table exists in the spec, and REQ-X1-01's walk (d) asserts it.
11. **REQ-X1-11 (SHOULD)** For each Q-39 ruling, X2 records its enforcement point on every path the walks exercised, including the three uncovered cases:
    - (a) job-originated live fetches (X1-G-22);
    - (b) running jobs' envelopes (X1-G-21);
    - (d) the warm tier (X1-G-42).

    *Acceptance:* an ADR table with one row per ruling × path, and no row empty.
12. **REQ-X1-12 (SHOULD)** After X2 folds its rulings, Y13 re-walks (a)–(e) against HLD v2 and logs any surviving or new item with an X1-G-style id. *Acceptance:* a re-walk delta per walk with zero blockers.

## Register deltas

Provisional local ids below use the `x1` prefix. The coordinator assigns final ids; the next free ids are CF-208, OQ-392, RK-249, DI-481 and INV-192.

### Sources

- None. No external source was read. All inputs are program files: the five walk files, registers and ledger §Q.

### Claims (E5; component; 2026-11-30)

- **cl-x1-1** · Every INV-4 risk found across the five walks is something the deny set never sees or covers (a derived copy probed on its own key, a parse-derived directive with no emission edge, an unowned index), never a failure of the deny set or its probes on primary documents · removal · VERIFIED by composition (§2 F2).
- **cl-x1-2** · Seven consolidated items (five gaps, one contradiction, one ambiguity) are edges or components that a producer and a consumer both assume and no note owns · contracts · VERIFIED (§2 F3).
- **cl-x1-3** · X1d's takedown fan-out (literal scope with mirror back-fill) is consistent only under the per-member `doc_key` reading · identity · VERIFIED by reading X1d §0.4 and §2.2 B4 against X1a-G-4 (§2 F4).
- **cl-x1-4** · Embedding before admission would scale both the steady embedding line and migration dual-write by ≈ 3.4× (≈ 170 → ≈ 580 GPUs) · capacity · labelled arithmetic over X1a §3 and X1e W3 (§2 F8).
- **cl-x1-5** · F5 and K3 are owner or co-owner of items on all five walks; G5 is on four and carries both blockers · ownership · VERIFIED from the walks' proposed owners (Verdict 6).

### Glossary

- **walkthrough hop:** one producer → consumer crossing with a named contract (X1).
- **unowned edge:** a contract or data flow that a producer and a consumer both assume, with no transport or owner in any note (§2 F3).
- **derived copy (removal sense):** an artifact that renders, quotes, summarises or embeds another document's content. Its removal is governed by its `support_sources` (§2 F2; REQ-X1-04).
- **decision cluster:** a set of X1 items that X2 should rule as one ADR (§3.5).
- Record both `doc_key` readings until X2 rules (with CF-051). Add "KE statement item" as the serving name for an F1 statement pinned in band 0 (facet on CF-150).

### Contracts (consolidated refinements; no new ids except where marked)

- **CT-069:** the consumer gets an owner and a render contract, for example `EntityPageRender{entity_id, rev, render_version, template@v, inputs_cut, licence decisions, support_sources (per field), digest}`, and the progress rows from which `ke_cut` is computed (X1-G-01, -13).
- **CT-066:** the `ke_cut` definition under backfill renders (X1-G-09); two generations per vector view with a per-region model set during soak and bake (X1-G-28).
- **CT-074 / E1 `source_class`:** add `ke` (X1-G-01).
- **CT-187:** one role vocabulary, with `represents` emitted for the entity page and at most one primary page per entity (X1-G-08).
- **CT-242:** a KE statement item kind with supports, licence flags and attribution (X1-G-12).
- **CT-363 / `14_B3` D11 reach table:** KE-rendered documents are filtered at read time on their `support_sources` (X1-G-13; D-R1).
- **CT-077:** transport E4, as a keyed feed. **CT-109:** add consumer C1 (X1-G-05).
- **CT-084 / CT-089:** a first-fetch priority and class rule (X1-G-03).
- **CT-134:** the edge `selection → doc_vec` (X1-G-04); an emission node for parse-time robots directives → CT-361 (X1-G-06); a post-cutover, dual-maintained slot scoped by tier and region (X1-G-29).
- **CT-068:** the emission predicate covers text-artifact changes of the cosmetic class (X1-G-17); the `withdraw` emitter is stated (X1-G-38).
- **CT-078:** a `lifted` transition out of `suppressed`. **CT-086:** a lift reason with a deadline (X1-G-14).
- **CT-160 → new CT:** the I4 citation index `(doc_key | entity_id) → (team, job_id, item_id)` with a watermark (X1-G-16; walker CT-x1d-2).
- **New CT:** `CorrectionRequest` (K3 intake → F4/F3 review, C2), whose outcomes are recrawls and review items only (X1-G-19; walker CT-x1d-1).
- **CT-161:** add I3 novelty memory as a copy class (X1-G-45).
- **CT-191:** add `rule = correction` (X1-G-18).
- **CT-047:** container cancel as an operation (X1-G-49); the fence condition `state ∈ {queued, running}` at `state_version` (X1-G-51).
- **CT-271:** one state vocabulary (X1-G-40); the envelope sizing rule and rolling lease (X1-G-20, with Y10 X-11).
- **CT-052 / CT-293:** per-step revalidation applies the `exposed` clamp to running jobs' envelopes (X1-G-21).
- **CT-043:** the `websets.search` unit (X1-G-24); one event-id formula for job steps (X1-G-41).
- **CT-033 / CT-035:** the stop-cause mapping table (X1-G-23); cancel-path events (X1-G-55).
- **CT-044 / J1 classes:** cancel, stop and delete are admitted in `jobs-control` (X1-G-48).
- **CT-264:** cancel vs delete semantics (X1-G-25).
- **CT-016:** `generate` honours the cancel id between decode steps (X1-G-52).
- **CT-072:** add `release(cursor)` (X1-G-53).
- **CT-157:** gate wall times and the frame id per gate (X1-G-34, -35); a named dual-write pool per hour (X1-G-33).
- **CT-145:** a `floor_met` obligation for rollback targets during a bake (X1-G-58).
- **CT-344:** the candidate bundle includes the new space's `RouterRelease` and `FusionPolicy` (X1-G-57).
- **CT-202 / CT-205:** the warm tier's visibility lane and `t_safe` rule (X1-G-42).
- **CT-355:** add a stage 13, "Citation", reading CT-250 (REQ-X1a-09).

### Invariants (proposed refinements; no new ids)

- **INV-4 refinement (inv-x1-a):** "A derived copy (rendered, quoted, summarised or embedded) is filtered at read time on its support sources against the current deny epoch, field by field where provenance allows, and whole otherwise." It merges X1a's parse-time candidate, X1b's entity-page refinement and X1d's INV-x1d-a.
- **INV-91 refinement:** "an erratum never manufactures history" (walker INV-x1d-b).
- **INV-29 / INV-4 companion:** "a lifted suppression restores reachability within the basis' lift deadline" (walker INV-x1d-c).
- **INV-24 rider:** "embedding follows admission" (X1-G-04).
- **INV-133:** evaluated against one membership epoch (X1-G-26).
- **INV-138:** the fence is on `state_version`, so it covers `cancelling` (X1-G-51).
- **INV-135:** scope note: committed verdicts, plus promoted orphans if X1-G-54 is adopted.
- **INV-161:** "every segment of every view bindable in that region" (X1-G-28).
- **INV-164:** its interaction with structural releases (X1-G-27).
- **INV-65:** "for every region's bound model set".
- **Confirmed end to end** (§4 matrix): INV-2 on all five walks; INV-6 on the agentic path, except X1-G-20 and X1-G-21; INV-12 and INV-16 with wording caveats.

### Conflicts (22 new rows)

| prov. id | between | conflict | resolution (proposed) | resolved by | status |
|---|---|---|---|---|---|
| cf-x1-01 (X1-G-02) | `13_B2` §4.7 vs `28_E5` D3 / `39_G5` §6.6 | T0 in-place switch: RAM-resident int8 rescoring changes with the space (≈ 60% of node RAM), but the plan counts codes only (≈ 7%) | temporary T0 replica group or per-replica swap; re-derive cost and rollback | X2 (G5, E5; DC-1) | open |
| cf-x1-02 (X1-G-04) | `23_D3` §6 vs `25_E2` §3/D9 vs `27_E4` D6 | admission verdict before embedding vs per-cut aggregate vs no stage | reading (a): streaming verdict gates G-EMB; add a select hop | X2 (E2, D3, E4) | open |
| cf-x1-03 (X1-G-07) | `14_B3` D1 vs `23_D3` CT-D3-02 / `24_E1` §3, D6 / `25_E2` D10 | `doc_key` per served canonical vs per member document | per member document, immutable; the serving representative is `cluster.canonical_doc_key` | X2 (with CF-051) | open |
| cf-x1-04 (X1-G-08) | `31_F3` D12 vs `42_H3` D5 / `44_H5` D14 | link roles `subject\|mention` vs `represents\|primary_subject\|mentions` | F3 emits the consumers' vocabulary; `represents` for the entity page and ≤ 1 primary page | X2 (F3) | open |
| cf-x1-05 (X1-G-09) | `32_F4` D9.4 vs `14_B3` D9 | paced re-render backfill vs output-complete `ke_cut` | decouple `ke_cut` from backfill renders with a bounded, disclosed page lag | X2 (F5, G5) | open |
| cf-x1-06 (X1-G-11) | `42_H3` D5 vs `44_H5` D14 (+ `11_B1` D13, `46_I1` D12) | collapsed QC-03 representative vs band-0 hydration to the entity page | a band-0 KE item is its own result; `url`, `id`, `obs_id` and text from the entity page | X2 (H5, H3) | open |
| cf-x1-07 (X1-G-13) | `14_B3` D11 reach table vs INV-4 / `30_F2` D9 (+ `33_F5` D13) | "re-render" for entity pages and view (d) documents vs removal dominates within RM1 | D-R1: field-level hydration filter on `support_sources`; whole-page fallback; re-render as hygiene | X2 (K3, H5, F5) | open |
| cf-x1-08 (X1-G-14) | `15_C1` D9 vs `54_K3` D2/D3, `28_E5` D11 | absorbing `suppressed` vs lift + re-fetch | `lifted → admitted` transition and a `RecrawlRequest` lift reason | X2 (C1, C2, K3) | open |
| cf-x1-09 (X1-G-17) | `23_D3` REQ-D3-05, `30_F2` N2, CT-068 (22_D2 refinement) vs `30_F2` D1/D6 | claim cascades on material changes only vs block-level gate | the block gate governs on every FC-1 upsert with a changed text artifact | X2 (F2, D3, E2/E4) | open |
| cf-x1-10 (X1-G-24) | `48_I3` D9 vs `48_I3` F1/F3 (Exa ratio) / `55_K4` DD5 | billed search = every H2 execution vs ≈ 85–150 candidates per billed search | billed unit = a planner discovery sub-query; evidence executions stay COGS | X2 (I3, K4) | open |
| cf-x1-11 (X1-G-25) | `48_I3` REQ-I3-01 vs `11_B1` §4.6 | enrichment cancel removes results vs only delete removes | cancel keeps completed cells; delete removes all | X2 (I3) | open |
| cf-x1-12 (X1-G-29) | `25_E2` D5 / CT-134 vs `28_E5` D3, D4, FD-3 | register retires A at cutover vs A served in the EU and the bake | a post-cutover slot scoped by tier and region | X2 (E2; DC-1) | open |
| cf-x1-13 (X1-G-30) | `28_E5` D3 vs `26_E3` D1/D11, `39_G5` D3 (+ `36_G2` §6.8) | priority flip before the last regional cutover vs a serving generation needing the fresh class | keep fresh-class priority until the last regional cutover; one class order | X2 (E5, E3) | open |
| cf-x1-14 (X1-G-31) | `40_H1` D3, DD-2, REQ-H1-05/20, DI-317 vs `36_G2` D10(c), `28_E5` D2/D3(d), REQ-E5-04 | tier-mixed two-encode reads vs one space per read set | one encode per execution; retire DI-317's factor | X2 (H1) | open |
| cf-x1-15 (X1-G-32) | `53_K2` D6, REQ-K2-16 vs `28_E5` D3 / `36_G2` D10 | per-failure-domain rollout vs atomic per-region switch | per-request fraction binding under OQ-161, or a recorded exception | X2 (K2, E5; DC-1) | open |
| cf-x1-16 (X1-G-34) | `28_E5` D3 vs `52_K1` D2, D15 | 0 h staged gates, 12 h verify vs ≤ 48 h human-labelled M-class gates | budget gate time in the timeline and the booking | X2 (E5, K1) | open |
| cf-x1-17 (X1-G-36) | `28_E5` D3, REQ-E5-27 vs `52_K1` D11, REQ-K1-29; Q-41(f) | dark reads on 1% of non-ZDR traffic via the pin pool vs opted-in shadow only | follow K1 until amended; serve from staged replicas | X2 (K1, K3, G5) | open |
| cf-x1-18 (X1-G-37) | `39_G5` §1.3 vs `27_E4` D6 | two allocations of the publish segment | E4's split; restate REQ-G5-04 | X2 / B2 | open |
| cf-x1-19 (X1-G-40) | `50_J1` §4 vs `45_I4` §4 | `held` = active vs `held` = uncertain COGS | `pending → posted \| voided`; `held` only for uncertain COGS | X2 (vocabulary) | open |
| cf-x1-20 (X1-G-41) | `45_I4` REQ-I4-15 vs `50_J1` CT-043 | two job-step event-id formulas; per-request stage collapse | `H(I4, jobId, stepId, unit)`; collapse for synchronous requests only | X2 (J1, I4) | open |
| cf-x1-21 (X1-G-43) | `14_B3` D3 vs `30_F2` D10 | vendor L2 ends at `t_act`/`t_ke_vis` vs at `t_ke_commit` | one definition; rename one lane | X2 (B3, F2) | open |
| cf-x1-22 (X1-G-61) | `36_G2` §6.8, D10 (+ Y7 §6.5) vs `26_E3` D8 / `28_E5` D3 | ≈ 1,080 GPUs for ≤ 7 d vs a 2,048-GPU, 4-day block | align G2's text to the block plan | X2 (G2) | open |

Walker-local CF candidates are superseded by the rows above: X1a's three, X1b's four, X1c's four, X1d's cf-x1d-1 and cf-x1d-2, and X1e's eight (X1e-G-1, -4, -5, -7, -9, -10, -11, -16).

### Open questions (41 new rows)

Raised by 58_X1 (consolidating the walk files). All are non-blocking (Q-26) unless marked.

| prov. id | X1 item | question | resolver row | §Q link | status |
|---|---|---|---|---|---|
| oq-x1-01 | X1-G-01 | Owner and contract of the entity-page renderer (template, licence, synthetic observation, passages, embedding, tier, progress rows, population) | X2 → G5, F5, D3, B2 | — | open (**blocker**) |
| oq-x1-02 | X1-G-03 | First-fetch value and class rule for never-fetched URLs | C2 (C1, D3) | — | open |
| oq-x1-03 | X1-G-05 | Transport, effect key, partitioning, retention and backpressure of `docs.outlinks → C1` | E4, C1 | — | open |
| oq-x1-04 | X1-G-06 | Producer and edge for a parse-time meta `noindex` | D1, E2/E4, K3 | — | open |
| oq-x1-05 | X1-G-10 | A registry-bound attribute lexicon on `lite`/`auto`, or drop QC-03's KE branch there | H1, F1, K1 | — | open |
| oq-x1-06 | X1-G-12 | A KE statement item kind in CT-242, and citation rules for attribution | H5, I1, F2 | — | open |
| oq-x1-07 | X1-G-15 | Redaction scope per basis in stored job outputs (paraphrase, derived fields) | I4, K3; operator for erasure | q-candidate | open |
| oq-x1-08 | X1-G-16 | Owner and CT for the I4 citation index and its watermark | I4; X2 | — | open |
| oq-x1-09 | X1-G-18 | The erratum rule in truth discovery, and as-of semantics for the erratum window | F4, F2, F1 | — | open |
| oq-x1-10 | X1-G-19 | Value-correction intake: scope and outcomes | F4, K3; operator for scope | q-candidate | open |
| oq-x1-11 | X1-G-20 | Websets envelope sizing (ceiling value, key budget, rolling lease) and the ceiling stop reason | I3, J1, K4 | — | open |
| oq-x1-12 | X1-G-21 | Applying the `exposed` clamp to running jobs' leased envelopes | J1, J2, I4 | Q-39(b) | open |
| oq-x1-13 | X1-G-22 | Robots rule for job-originated live fetches (subpage rule) | K3, C6, I4 | q-candidate (low stakes; Q-39(a)) | open |
| oq-x1-14 | X1-G-23 | Mapping internal Websets stop causes onto the compat wire (needs a fidelity probe) | I3, B1 | Q-12 probe | open |
| oq-x1-15 | X1-G-26 | Staged `override` (membership epoch) vs partial application with disclosure | I3 | — | open |
| oq-x1-16 | X1-G-27 | Transition binding rule for a T2 per-replica swap (h_min, hot window, hedges) | G5, E5, H2 (with OQ-389, OQ-161) | — | open |
| oq-x1-17 | X1-G-28 | Release shape while regions bind different model sets (soak, bake, shadow) | G5, E5 (with OQ-161) | — | open |
| oq-x1-18 | X1-G-33 | Pool and price-book rate for dual-write in every hour from C0 to contract | E3, K4 | — | open |
| oq-x1-19 | X1-G-35 | Eval frame for paired A-vs-B gates, and its cost | K1 | — | open |
| oq-x1-20 | X1-G-38 | Emitter of FC-1 `withdraw(basis)` for suppressions | E4, E5 | — | open |
| oq-x1-21 | X1-G-42 | The Q-39(d) warm tier: latency, `K_R`/`t_safe`, visibility lane, dual-generation behaviour | F5, B2, H5 | Q-39(d) | open |
| oq-x1-22 | X1-G-44 | Find Similar with a suppressed seed: outcome and stored-vector use | H3, B1 | — | open |
| oq-x1-23 | X1-G-45 | Register I3 novelty memory as a copy class with a purge key | I3, E5 | — | open |
| oq-x1-24 | X1-G-46 | Group vote when an origin corrects and its copies do not | F4 | — | open |
| oq-x1-25 | X1-G-47 | The re-delivery key for `redeliverMaterialUpdates` after a cosmetic correction | I3, G5 | — | open |
| oq-x1-26 | X1-G-48 | J1 rate class for job cancel, stop and delete (`jobs-control`) | J1 | — | open |
| oq-x1-27 | X1-G-49 | Container cancel: atomic fan-out, races, monitors, ack bound | I3, I4 | — | open |
| oq-x1-28 | X1-G-51 | Fence condition `state ∈ {queued, running}` at `state_version` | I4 | — | open |
| oq-x1-29 | X1-G-52 | Mid-decode cancel on self-hosted `generate`; a bound on `cancelling` | E3, I4 | — | open |
| oq-x1-30 | X1-G-53 | `release(cursor)` on CT-072, and C6 in cancel propagation | F5, I4 | — | open |
| oq-x1-31 | X1-G-54 | Promote orphan verdicts as unbilled reusable verdicts, or narrow INV-135 | I3 | — | open |
| oq-x1-32 | X1-G-55 | The 19 Websets event types and the cancel-path payloads (fidelity probe) | I3, B1 | Q-12 probe | open |
| oq-x1-33 | X1-G-56 | DR restore: restored non-terminal jobs come back held until reconciled | K2, I4 | — | open |
| oq-x1-34 | X1-G-57 | B's `RouterRelease` and `FusionPolicy` in the migration runbook and candidate bundle | E5, H1, H3 | — | open |
| oq-x1-35 | X1-G-58 | Model-set floor obligation for rollback targets during a bake | E3 | — | open |
| oq-x1-36 | X1-G-59 | Archive horizon for M_A beyond 7 days for eval frames and frozen cuts | E3, K1 (with CF-190) | — | open |
| oq-x1-37 | X1-G-60 | Timeline slot for the KE D+1 build and the blue/green replica | F5, E5 (with OQ-159) | — | open |
| oq-x1-38 | X1-G-62 | One headline convention for the block cost ($1.17M booked vs $1.08M used) | K4 | — | open |
| oq-x1-39 | X1-G-63 | Unpinned tenants during the soak: disclose, or pin for the soak | E5, B1 | — | open |
| oq-x1-40 | X1-G-64 | Find Similar `score` comparability across model sets | B1, H3 | — | open |
| oq-x1-41 | X1-G-65 | K2 SLIs for L8–L10 and for cancel; the cancel drill in the catalogue | K2 | — | open |

The facets that take no new row are X1-G-39 (on **CF-150**) and X1-G-50 (on **CF-146**); see the status notes. The walker-local OQ candidates (X1a's four, X1b's five, X1c's fifteen, oq-x1d-1…11, X1e's eleven) are superseded by the rows above.

### Risks (consolidated candidates)

- **rk-x1-1** · Removal leaks through derived copies: entity pages, view (d) documents, job outputs, novelty memory, a meta-only `noindex` page (X1-G-06, -13, -15, -45) · likelihood medium, impact high (legal) · control: REQ-X1-04 and derived-class canaries · owner K3, H5, F5. Merges X1a's meta-noindex risk and rk-x1d-3.
- **rk-x1-2** · KE freshness in Search and Answer is bounded by L7 plus activation, which rest on an unowned renderer, and can freeze for days under a policy promotion (X1-G-01, -09) · likelihood high if unresolved, impact high · control: X1-G-01 owner and an L7 SLI · owner G5, F5. Merges X1b's new risk; RK-127 gains this consequence.
- **rk-x1-3** · The migration cutover re-prices: a T0 temporary group, extra replicas, gate time and an owned dual-write pool (X1-G-02, -27, -33, -34) · likelihood high, impact medium (≈ $10⁵ per migration) · control: the DC-1 ADR and a K4 re-derivation · owner G5, E5, K4.
- **rk-x1-4** · Corrections fixed in Search but never in the KE, and errata recorded as history (X1-G-17, -18) · likelihood high if unresolved, impact high (served facts) · owner F2, F4. Merges rk-x1d-1 and rk-x1d-2.
- **rk-x1-5** · Websets spend escapes its owner: a leaked key past the clamp, a cancel throttled behind creates, and invoices over-counting searches against Exa (X1-G-21, -48, -24) · likelihood medium, impact medium to high (trust) · owner J1, I3, K4. Merges X1c's three candidates.
- **rk-x1-6** · `K_floor` pressure from a frozen `ke_cut` and unreleased cursors makes KE joins fail loud (F6; X1-G-09, -53) · likelihood medium, impact medium · control: REQ-X1-09 · owner F5.

### Design inputs (worksheet candidates, via REQ-B2-02/16)

- **di-x1-1** · a view (a) entity-page population row (≈ 1.4–1.6×10⁹ pages), with index bytes and render CPU (X1-G-01).
- **di-x1-2** · a T0 rescoring-bytes term in the structural-release headroom check, 4,096 B/doc (X1-G-02).
- **di-x1-3** · `dual_write_gpus_provisioned` ≈ 221 at peak, with its pool (X1-G-33).
- **di-x1-4** · `websets_search_ceiling_usd` (K4; hedge ≈ $3.4) and `websets_billed_search_per_subquery` = 1 (X1-G-20, -24).
- **di-x1-5** · F2 gate input under REQ-X1d-01: up to +2.31×10⁹ cosmetic records/day (+61% on N2), CPU only; measure the claim-block share at v0 (X1-G-17).
- **di-x1-6** · `bud_l1_select` = 10 s (DI-234) placed in E4's hop table; `bud_l1_activate` = 30 s (DI-258) adopted over G5's split (X1-G-04, -37).
- **di-x1-7** · `cancel_hold_after_s` = 5 (X1-G-52).
- **di-x1-8** · the five golden walks as X4 test-strategy inputs (REQ-X1-01).
- Retire DI-317's dual-encode factor if X1-G-31 is ruled as proposed.

### Status notes on existing rows (confirmed or extended by the walks)

| Row | Note to fold | Walk(s) |
|---|---|---|
| **CF-150** | **facet:** a third sense, "KE claim" = F1 statement in B4/H3/H4/H5; rename to "KE statement item" (X1-G-39) | b |
| **CF-146** | **facet:** extends to the derived Webset (container) status; the adapter maps an internal `cancelling` child to `canceled` and excludes it from `running` (X1-G-50) | c |
| CF-051 | rule together with X1-G-07 (`doc_key`) | a, d |
| CF-054 | noindex sub-state only; the lift case is X1-G-14; the meta-tag emission is X1-G-06 | a, d |
| CF-074 / OQ-115 | the public `id` depends on X1-G-07's reading | a |
| CF-083 | resolved for 4,000; G2's 1,080-GPU text is cf-x1-22 | e |
| CF-085 | confirmed (a different pair from X1-G-37) | a, b |
| CF-089; Y5 X-4/X-5 | X1-G-30 is the migration-time instance | a, e |
| CF-090 | "resolved (G5/X2 to confirm)": the T2 staging fit is confirmed (X1e), the same omission exists for T0 (X1-G-02), and the binding hole is X1-G-27 | e |
| CF-092 | resolved by K4; X1-G-62 asks for one headline convention | e |
| CF-093 | applies if B is rolled back for a defect | e |
| CF-096 / OQ-159 / CF-114 | F5's `K = (ts, D)` proposal applied on walks b, d and e; X1-G-60 adds the timeline slot and X1-G-42 the warm tier | b, d, e |
| CF-107 | the renderer (X1-G-01) must apply the same rule | b |
| CF-110 | confirmed on the takedown: adopt F4's rule (fragile + any suppressed → unknown) | b, d |
| CF-126; CF-128, CF-129; CF-132; CF-135 | met and confirmed open; no new facet | a, b, d |
| CF-141 / OQ-277 | still no producer; X1-G-47 is separate; walk e shows a space switch creates no false "new" items | d, e |
| CF-156 | met on the revocation variant; unchanged | a, c |
| CF-158 | resolved by Q-39(b); its running-job consequence is X1-G-21 | c |
| CF-165 | met on the correction (carried entries) and on the migration (no new issue) | d, e |
| CF-178 | met on activation; unchanged | a, b |
| CF-187 / CF-198 / OQ-348 | resolved by Q-39(a) and applied on walks a, b and d; the job-originated case is X1-G-22 | a, b, c, d |
| CF-188 | sets the label load behind X1-G-34 | e |
| CF-190 | context for X1-G-35 and X1-G-59 | e |
| CF-191 / OQ-369 / OQ-372 (Y11 X-1) | the Q-41(f) working default was applied on walks a, b and d; unchanged | a, b, d |
| CF-193 | met on the EU reader; unchanged | a |
| CF-194 | confirmed "resolved (consistent)"; X1-G-56 is the DR-restore consequence | c |
| CF-195 / OQ-370 | met on home loss during a Websets run; unchanged | c |
| CF-201 / OQ-280 / RK-175 | confirmed; X1-G-24 is the billed-unit contradiction beside them | c |
| CF-205 / OQ-389 | X1-G-27 extends: the transition violates h_min and INV-164 | e |
| OQ-125 | depends on X1-G-07 | a |
| OQ-155 | three rollback-horizon positions found (≥ 30 d in G2 and G5, 72 h in E5, 24 h in K1); one ruling should align the texts | e |
| OQ-158 | met on walk d (stored outputs, enumerated only) | d |
| OQ-161 | the mechanism behind X1-G-27, -28 and -32 | e |
| OQ-166 | addressed by `32_F4` D5; the erratum case it leaves is X1-G-18 | d |
| OQ-172 (Q-C) | worked case (`revenue_annual`); still the operator's | b |
| OQ-180 | two facets from X1b §6.1: the atomicity of F2's "one short transaction" across E1 shards, and re-delivered unchanged rows becoming new observations | b |
| OQ-196 | the data-subject half of X1-G-19 | d |
| OQ-203 | decides whether the company's own page can close the vendor's older value | b |
| OQ-211 | ruled Q-39(d); the implementation gap is X1-G-42 | a, d, e |
| OQ-219 | cadence note: a daily dictionary vs Δ ≈ 60 s releases; a new entity can be undetectable on `lite`/`auto` for up to a day | b |
| OQ-283 | met on the out-of-credits variant; relates to X1-G-55 | c |
| OQ-284 | Websets refused under ZDR; still the operator's | c |
| OQ-322 | the budget and the capacity ceiling are not a contradiction; still the operator's | e |
| OQ-327 | ruled Q-39(c); applied on all five walks, no gap | all |
| OQ-349 (Y3-X11) | confirmed: `ai-use=n` has no serving consumer (H5 and I1 are assigned by `54_K3` D5) | a |
| OQ-375 | relates to X1-G-15 (erasure scope) | d |
| RK-127 | add the `ke_cut` consequence (X1-G-09) | b |
| RK-153 | its root is X1-G-08 | b |
| DI-234, DI-258 | placed per di-x1-6 | a |
| DI-317 | retire if X1-G-31 is ruled as proposed | e |
| Y4 N8, Y6 X-2, Y8 X-2, Y8 X-14, Y9 X-1, Y10 X-11, Y11 X-11 (synthesis items) | Y8 X-2's order was followed by walks a and b. Y6 X-2 is sharpened: every Search/Answer entity fact adds L7. Y8 X-14 is partly closed: F5 KP-1 p99 25 ms fits H5's 10–30 ms. The rest are confirmed for X2 | a, b, c |
