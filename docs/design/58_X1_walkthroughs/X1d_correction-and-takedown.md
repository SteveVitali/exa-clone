# 58_X1d — Walkthrough (d): one correction and one takedown

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X1 (walkthrough d: "one correction and one takedown")
**Researched:** 2026-11-30 (`date -u` at writing: 2026-11-30T05:26:37Z)
**Author:** claude-opus-5-5 (X1 walkthrough worker, common brief v3)
**Depends on notes:** frame `docs/synthesis/Y2_contracts-and-hld-v1.md` (§4.1–§4.3, §7, §9.3, §10, §11); syntheses `Y5_data-platform.md` (§4.1, §5), `Y6_knowledge-engine.md` (§6.7, §9.4), `Y7_indexing.md` (§9 X-items), `Y8_retrieval-and-serving.md` (X-items), `Y9_agentic.md` (§4, §9), `Y11_cross-cutting.md` (§6.4, §7, §9); plane notes opened by section: `14_B3` (D1, D4, D9, D11), `15_C1` (state machine, D7, D9), `16_C2` (D7–D9), `20_C6` (D6, deny check), `23_D3` (D2, N-3), `27_E4` (verdict, D2, D10), `28_E5` (verdict, §0, §2–§3, D6, D8–D13), `29_F1` (D4, D7, D10, §5), `30_F2` (verdict, §5, D6, D8), `31_F3` (D11), `32_F4` (D2, D5, D6), `33_F5` (D2, D5, D13 by search), `35_G1` (D8, §6.6), `41_H2` (D9, DD5), `42_H3` (§5, D10), `45_I4` (REQ-I4-31, drill 13), `46_I1` (D11, REQ-I1-16), `47_I2` (drill 12), `48_I3` (§5.3–§5.4, DD3, DD4, D12, D13, REQ-I3-31), `53_K2` (CT-K2-5/6, REQ-K2-08), `54_K3` (verdict, §0–§5, D1–D3, D11, D12, §9); registers `conflicts.md`, `open-questions.md`, `contracts.md`, `invariants.md`; ledger §Q (Q-7, Q-25, Q-26, Q-37–Q-41).
**Confidence overall:** medium-high that both walks are complete. Every hop maps to a named contract, and the takedown is specified end to end by `14_B3` D11, `54_K3` D1–D3 and `28_E5` D9–D12. Medium on the correction: no note owns "a correction" as such. It rides the ordinary change path, and three of its hops depend on rules that two notes state differently (§3).

**Evidence class of this note:** E5 (composition over program notes, read in this row between 2026-11-30T05:00Z and 05:26Z). Statements about Exa are E2 as recorded by `54_K3` F3 and `28_E5` F9. No external source was read for this walk (design composition; no web research, per the task).

---

## Verdict

1. **Both walks close on registered contracts, and no finding contradicts a ruled HD or §Q item, so no Q-25 interrupt is raised.**
   - **The takedown is the better-specified walk.** It runs intake (CT-361) → decision (CT-362) → suppression record and deny epoch (CT-071 on CT-155) → read-time enforcement at every point `14_B3` D11 §3 lists → lineage closure (CT-160) over the copy-class registry (CT-161) → purge plan and receipts (CT-162) → PurgeLog (CT-163).
   - **The correction has no contract of its own.** It rides the ordinary change path (C2 → P-OBS → E2/E4 → G5 for the web half; FC-1 → F2 → F3 → F4 → F5 → FC-2 for the KE half). Most of the walk's gaps are on that path.
2. **Correction timing.** These are sums of the notes' targets, not composed percentiles:
   - **Contents:** corrected text after LR1 + L1c (p50 ≤ 2 + 2 min).
   - **Search snippets and highlights:** after LR1 + L1i (p50 ≤ 2 min + E4's ≈ 115 s).
   - **KE reads:** after LR1 + L8 + L9 + L10 + L6. The p99 sum on the priority-LLM path is ≈ 15 + 30 + 5 + 1 + 0.5 ≈ 51.5 min.
   - **Search `entities[]` and the entity page:** add L7 (p99 ≤ 60 min).
   - **With no change signal,** the weekly T1 refresh sets the clock, bounded by T_max(T1) = 21 d.
3. **Takedown timing.**
   - **RM0 (receipt → decision):** ≤ 5 business days as the target, ≤ one month hard.
   - **RM1 (decision → suppressed everywhere):** p99 ≤ 15 min. Decision → epoch takes ≤ 10 s, and epoch → every enforcement point p99 ≤ 2 min.
   - **RM2 (purged and verified):** ≤ 30 d, with `D_force` at day 20.
   - **Capacity is never the constraint.** A record is ≈ 96 B; the deny set is ≈ 125 MB at 10⁸ keys; probes stay ≤ 10⁷/s per region. The real cost is human review, at ≈ 5 reviewer-minutes per request.
4. **The three most consequential new items:**
   - **X1d-G-2: whether the KE ever sees a small correction.** D3 classes a few-token edit as *cosmetic*, and REQ-D3-05 keys claim cascades on *material* changes only. F2's own block-level gate would catch the edit. As written, a corrected CEO name can be fixed in Search but never in the KE.
   - **X1d-G-3: an erratum looks like a real-world change.** Take "the source retracted v_old and now says v_new". F4's `temporal_state` rule turns that into an inferred transition. The erroneous value is then kept as a *true historical* statement with a closed interval, and as-of reads return it.
   - **X1d-G-6: KE-rendered documents outlive RM1.** Entity pages (view a) and KE-fed dedicated-index documents (view d) are documents with their own `doc_key`. A suppressed source they cite stays served until F4 recomputes and FC-2 re-renders (L10 + L7, p99 ≤ 60 min), which is beyond RM1's 15 min.
5. **Thirteen new items in all: 0 blockers, 7 major, 6 minor** (§3.1). The other majors:
   - no intake for a value correction (G-1);
   - the redaction scope for paraphrased or derived job outputs (G-7);
   - an unowned citation index that class-21 purge receipts depend on (G-8);
   - no C1 transition out of `suppressed`, so the documented lift + re-fetch cannot run (G-10).
6. **Registered items met on the walk are cited, not re-logged** (§3.2). They include:
   - X-1 / CF-191 / OQ-369, under Q-41(f);
   - CF-054, CF-091, CF-094 (resolved), CF-095 / OQ-064 / OQ-156, CF-110, CF-114, CF-126 (with Y2 R4/C4), CF-129, CF-135, CF-141 and CF-165;
   - OQ-074, OQ-158, OQ-166, OQ-196, OQ-207 and OQ-232;
   - Y6 X-2, Y7 X-9 and Y11 X-11.
7. **How Q-39 applies to this walk:**
   - (a) robots precedence governs the correction re-fetch;
   - (b) leaked keys are not exercised;
   - (c) deny-before-top-k with over-fetch keeps T2's 0.90 recall floor intact;
   - (d) the walk uses an organization entity, and a product-entity branch opens one minor item (G-13).

---

## 0. Frame, method and scenarios

### 0.1 Frame and rulings applied

- **HLD v1 is the frame (Q-38).** That covers the system shape (`Y2` §4.1), the paths (§4.3) and the consistency model (§7), with INV-1…18 and the R3 amendment. CT-071 (CT-B3-07) and INV-4 are frozen for W2 (`Y2` C6).
- **Q-39.**
  - (a) Robots: our own token's group if present, otherwise `*`, plus any stricter major-engine restriction. Never more permissive than `*` (INV-187).
  - (b) Leaked keys: clamp, then revoke at 1 h. Not exercised here.
  - (c) T2 dense recall floor of 0.90 under K1 slice gates.
  - (d) `product` entities stay out of the design-point KE hot set.
- **Q-41.**
  - (c) Worksheet values lead.
  - (f) The W3 working defaults stand for X2: removal across regions (X-1), region-loss posture and global erasure. X2 records each as an ADR.
- **Q-7:** language-neutral. **Q-37:** no local paths. **Q-26:** G2 is non-blocking, so every item here goes to X2.
- Product names are brand-neutral (`<P>`, `{entityHost}`; Y2 B2).

### 0.2 Method

- Hops are in time order. Each hop names:
  - the component and its owning note;
  - the contract crossed;
  - the identifiers carried;
  - the invariants upheld;
  - the timing and capacity numbers;
  - the most likely failure and how the notes handle it.
- Contract ids are the register's final ids, with the note's provisional id in brackets the first time.
- Where the notes are silent, the walk states a **working assumption (WA-n)** and logs the silence as an item.

### 0.3 The two scenarios

The entities are fictional and reuse the notes' worked examples (`29_F1` §5; `30_F2` §5).

- **Correction (walk A).** Northwind Labs is entity `org/7Hq…`.
  - Its press-release page **U** sits on its primary domain, in tier T1. U stated "chief executive: Ada Ruiz". The publisher corrects that to "chief executive: Sam Lee" and appends a one-line correction note. The edit is a few tokens in a page of roughly 1,000 words.
  - Before the correction, the error has spread to:
    - the web index;
    - a KE statement;
    - Northwind's entity page;
    - an Agent Monitor cell (C2);
    - a Websets enrichment cell;
    - one Search Monitor's past delivery;
    - one stored Agent-run output;
    - a result-cache entry.
- **Takedown (walk B).** A rights-holder sends a copyright notice naming one URL, **V**: an unauthorised full copy of a paywalled trade-press article about Northwind, on an unrelated host, in tier T2.
  - V is the canonical of a near-duplicate cluster with 40 mirrors (the `54_K3` K3-FD-4 shape).
  - F2 extracted claims from V. One supports a fragile statement S_x, and another supports a non-fragile statement S_y.
  - V is also held in:
    - an Agent-run output that quotes and cites it;
    - a Webset `article` item keyed `url:V#article`;
    - a Search Monitor's seen-set and novelty memory, plus a pending webhook retry;
    - a result-cache entry;
    - a 7-day release pin (C2);
    - Snapshot history (≈ 10 observations);
    - a K1 judged-passage set;
    - an LLM prefix cache;
    - backups.

### 0.4 Identifiers carried (walk-local names)

| Name | Definition | Owner |
|---|---|---|
| `U`, `V` | `url_key = H128(canonical_url)` under policy `p`; `doc_key = url_key` of the served canonical | C1; D3 (`14_B3` D1) |
| `O1`, `O2` | `obs_id` of U's erroneous and corrected observations; dedup key `(url_key, profile, g)` | E1 (`14_B3` D1) |
| `g` | per-representation generation, reserved before dispatch | C4 (`14_B3` D12) |
| `doc_gen`, artifact keys | per-document version; `artifact_key = H(definition digest, inputs)` for text, metadata, mentions and `claim_input` | E2, E4 (REQ-E4-04) |
| `n₀, n₁, n₂` | web release ids (monotone); each manifest records `ke_cut` | G5 (CT-066) |
| `c_e`, `c_n` | source-keyed claim ids for v_old ("Ada Ruiz") and v_new ("Sam Lee") from source U | F2 (CF-097) |
| `M_U` | page-subject mention key `H(U, page_subject/organization)` | F2/F1 |
| `S` | statement `(org/7Hq…, chief_executive, separator)` with `truth_status`, `rank`, `support_sources` | F4 (CT-170) |
| `r → r+1` | entity revision; `ts_c` the KE commit timestamp; `K = (ts, D)` (CF-114) | F5 (CT-067) |
| `R` | read set `{region, R, K_R, C, E, S, M}` in the `x-<P>-release` token | H2 (CT-065) |
| `request_id`, `decision_id` | `H(channel, requester_ref, canonical scopes, received_day)`; one decision per request version | K3 (CT-361, CT-362) |
| suppression id, `e` | CT-071 record id and deny epoch (home; `(region, local_seq)` for a regional add) | K3 (CT-071) |
| `purge_id` | idempotency key of the purge plan; PurgeLog keys `{url_key, obs_id, digest, doc_key, claim_id}` (hashed) | E5 (CT-162, CT-163) |
| `t_signal`, `t_fetch`, `t_head`, `t_act`, `t_ke_commit`, `t_ke_vis`, `t_rm_accept`, `t_purged` | registered clocks | B3 D2; C2 D7; E5 D12 |

---

## 1. Walk A — one correction

### 1.1 State before the correction (t < `t_signal`)

- **Web index.** U is served at `(doc_key U, O1)` in release n₀, with lexical, vector and passage views (G5 per-document agreement, INV-11).
- **KE.**
  - F2 emitted `c_e = (M_U, chief_executive@v, object mention "Ada Ruiz", source U, extractor)`, with evidence `(O1, span)`.
  - F3 attached `M_U` to `org/7Hq…`.
  - F4 accepted statement S on group g_U. Two other kinds of witness join g_U and add no independent weight:
    - syndicated copies of the release, which sit in U's D3 near-duplicate cluster and join the origin's group;
    - trade-press stories phrased "according to Northwind", which join through declared lineage (`32_F4` D2(i)).
  - Revision r is rendered as Northwind's entity page (view a) in release n₀, with `ke_cut` K₀.
- **Downstream copies of the error:**
  - an Agent Monitor cell (CT-025, C2) holds "Ada Ruiz";
  - a Websets enrichment cell (CT-264) holds "Ada Ruiz", citing U;
  - a Search Monitor delivered U last week, leaving a seen-set entry `(monitor, U)` (CT-267);
  - a stored Agent output says "CEO Ada Ruiz" and cites U;
  - an H2 result-cache entry is bound to R = n₀.

### 1.2 The hops

#### A1 — Change signal → frontier (C1 hint intake, `15_C1`; C2 scheduler, `16_C2` D7)
- **Contract:**
  - CT-077 `UrlCandidate`: a hint with its receipt time;
  - CT-085 change-and-value model;
  - CT-084 schedule fields on the CT-078 URL registry;
  - CT-089 dispatch fields, here `sched_reason = signal`, `lane_hint = fresh`.
- **Identifiers:** `U`, the new clock `t_signal`, the signal's source class (news sitemap `lastmod` or feed).
- **Invariants:** INV-7 (`t_signal` is registered, and LR1 names its start, end and population); INV-5 (the signal source is recorded); INV-29 (bounded staleness).
- **Numbers:**
  - LR1 (signal → refetch) is p50 ≤ 2 min and p99 ≤ 15 min, for signals whose learned precision is ≥ 0.5.
  - The fresh headroom is 5% of attempts (5,529/s).
  - A host with fewer than 20 signals uses its class prior; for sitemaps that is precision 0.2, recall 0.5 (C2 D7).
  - With no signal, U is refreshed weekly as a T1 document (Y2 W1), and the hygiene ceiling is T_max(T1) = 21 d (C2 D9).
- **Other triggers the notes give:**
  1. F4's closed loop sends a `RecrawlRequest` (CT-086 (CT-C2-03)) when a slot is contested or `P_now` decays. It is capped at ≈ 10⁷/day. F4 and C2 name the reason differently (`ke_source_staleness`/`ke_conflict` vs `ke_staleness`): **OQ-207** (registered).
  2. A tenant's live fetch (C6 D6) commits a user-fetch observation, may advance the shared head, and emits `live_changed` to C2.
  3. Owner push (CT-083) is a C1 extension, off by default: **OQ-074** (registered).
  4. A report from the entity owner has **no intake** (**X1d-G-1**; branch A-b).
- **Likely failure:** a CMS stamps `lastmod` on every URL every hour.
  - *Detect:* the per-host signal precision falls.
  - *Effect:* β tends to 0 and the signal stops moving due times, so the correction waits for the weekly refresh. No manual action is needed; T_max bounds the wait.

#### A2 — Dispatch, politeness and fetch (C1 `15_C1`; C3 `17_C3`; C4 `18_C4`)
- **Contract:**
  - CT-079 `GetReady` with a checkout TTL;
  - CT-333 `RobotsVerdict` and CT-334 group budget lease;
  - CT-090 fetch permit;
  - CT-092 `FetchOutcome`.
- **Identifiers:** `U`, the representation `(url_key, crawler profile)`, generation `g` (reserved before dispatch), and the governing `robots_obs_id` and `policy_version` (INV-167).
- **Invariants:**
  - INV-12: egress fencing rejects a stale `g`.
  - INV-165 and INV-166: the politeness bound, and fail-closed robots.
  - INV-187 under Q-39(a): if Northwind's robots.txt lets a major engine in but disallows `*`, the `*` group governs.
- **Numbers:** the fleet runs ≈ 1.1×10⁵ attempts/s (Y2 §4.1). Every refresh is a conditional GET (`If-None-Match`, `If-Modified-Since`; C2 D9). Here it returns a 200 with a new ETag.
- **Likely failure, 5xx or timeout:** exponential backoff inside C3's capacity.
- **Less likely, a robots Disallow added since the last fetch:** U is not re-fetched. The *old* observation stays served, because robots does not de-index (Y2 B12, Exa-exact), and the KE keeps v_old. C2 counts the miss as `host_unavailable`.

#### A3 — Observation commit (E1, `24_E1`; P-OBS, `14_B3` D7)
- **Contract:** CT-074 (CT-B3-10) `ObservationCommitted` (pointers, keys, `lane_hint`); CT-017 version index `(url_key, t_fetch desc)`.
- **Identifiers:** `obs_id O2`, digest `d2`, dedup key `(U, profile, g)`.
- **Invariants:** INV-1 (immutable); INV-16 (payload put-if-absent, then metadata + outbox in one commit, then ack); INV-61 (a doorbell is never the authority).
- **Numbers:** 90,774 observation rows/s across 64 shard committers with ≈ 1 s group commit (`27_E4` §0; Y5 §4.1). These are rows, not commits (CF-086).
- **Likely failure:** the ack is lost and C4 retries. The dedup key makes the second commit a no-op.

#### A4 — Processing and the content head (E2 planner → G-CPU → docs shard committer; `25_E2` D9, `27_E4` D2, `23_D3` D2)
- **Contract:**
  - CT-149 doorbell;
  - CT-135 work descriptor;
  - CT-122 `SelectionVerdict`;
  - CT-136 and CT-137 bindings;
  - CT-150 keyed feed fragment (FC-1).
- **Identifiers:** `doc_key U`, `doc_gen + 1`, artifact keys `{text, metadata, mentions, claim_input}`, and D3's change class.
- **Change class.** D3 measures Simhash Hamming ≤ 3 against U's previous version, so the edit is **cosmetic** (`23_D3` D2).
  - Population for scale: cosmetic refreshes run 2.31×10⁹/day (26,771/s); material ones 1.29×10⁹/day (`23_D3` N-3).
- **The commit.** One group commit appends the `(doc_key, obs_id)` row, its CPU columns and the FC-1 fragment. The content head then advances by rule W1 (newest admissible observation by `t_fetch`).
  - **L1c ends here:** p50 ≤ 2 min, p99 ≤ 10 min.
  - From this point Contents (RM-C) returns O2, and `observedAt = t_fetch(O2)` discloses which copy it is.
- **Invariants:**
  - INV-2;
  - INV-13 (`doc_gen` order);
  - INV-7 (W1 is the only sanctioned wall-clock order);
  - INV-24 (no expensive re-derivation for a below-threshold refresh, so vectors are not recomputed).
- **Numbers:** a D3 verdict takes ≤ 10 s p50 (`23_D3` NFR-2).
- **Likely failure:** a template drift makes D1 misread the edited block. F2's grounding check later drops any value not derivable from a quoted span (INV-76).

#### A5 — Web-index publication (G1 lexical gate, `35_G1` D8 / §6.6; G5, `39_G5`; `14_B3` D6)
- **Contract:**
  - CT-138 completion ranges, feeding G5's P1 cut;
  - CT-303 `LexicalGate`;
  - CT-066 manifest;
  - CT-075 activation report;
  - CT-356 membership log, op `version_replace`.
- **Identifiers:** release `n₁`; document version `(U, O2, definition set)`; `ke_cut`, still K₀.
- **The gate.** The gate CARRIES the indexed lexical entry unless one of its rules fires:
  - (a) an added term has df ≤ D_rare = 10⁻⁶ N. That fires only if "Sam Lee" contains a rare term.
  - (c) the BM25 mass changes by more than ε = 2%. That is unlikely for two tokens.
  - (d) the carry exceeds its age limit, 7 days in T1, which forces a re-insert.
- **Under a carry, the doc→obs overlay still moves to O2.** So hydration, highlights, the reranker and band-1 verification all read the corrected text. A stale lexical *false positive* (a query for "Ada Ruiz" still matches U) is corrected by the reranker, which reads O2. Vectors are carried (cosmetic, INV-24).
- **Invariants:**
  - INV-11 (per-document agreement; carried entries are CF-165);
  - INV-3 and INV-12 (fenced, forward-only publication);
  - INV-153 (no hidden new rare term).
- **Numbers:**
  - Δ ≈ 60 s;
  - L1i ≈ 115 s p50 and 5–6 min p99 at steady state (`27_E4` verdict 4), against targets of p50 ≤ 5 min and p99 ≤ 30 min;
  - regional activation p99 ≤ 60 s.
  - T1's vector view is optional, so the hold of up to 90 s does not apply to a carried vector.
  - If U were T0 *and* the change material, T0's required vector view could hold the version for up to 30 min (Y7 X-9).
- **Likely failure:** EU activation lags. EU requests then bind the older R, and the token discloses which release they read (correct by design, `14_B3` D6).

#### A6 — Reads in the window (H2 `41_H2` D9; H5; I1 `46_I1` D11; Snapshot)
- **Contract:** CT-221 `ExecContext`; CT-065 read set; CT-240 `Hydrate`; CT-246 synthesis.
- **Result cache.** The cache is strict on `R` (REQ-H2-16). Entries bound to n₀ die with n₀, after 60–120 s effective life (≤ 600 s cap proposed; **CF-126**, registered with Y2 R4/C4). Answer entries share H2's key plus prompt digests, and die with R the same way (I1 D11; **CF-135**).
- **Answer.** If the corrected U and an uncorrected syndicated copy are both retrieved, I1 states both values with their dates under `SOURCES_CONFLICT`, newest first for facts that change (REQ-I1-16).
- **Snapshot (C2).** At `t < t_fetch(O2)`, Snapshot returns O1. That is correct by design (RM-S).
- **Invariants:** INV-11, INV-5, INV-8.
- **Likely failure:** a cache keyed without R would replay the old answer. REQ-H2-16 excludes that design.

#### A7 — FC-1 to F2 (E4 transport `27_E4` D2; F2 consumer `30_F2` §5)
- **Contract:** CT-068 (CT-B3-04) FC-1 record `{doc_key U, obs_id O2, doc_gen, op upsert, t_fetch, t_pub, digest, artifact keys incl. claim_input}` (REQ-E4-04), with 7-day retention. F2 then applies its gate [0] (order and idempotency: `gen > applied`) and its gate [1] (change).
- **Invariants:** INV-13, INV-16, INV-14 (positions are stable and contiguous).
- **The hop the notes state two ways (X1d-G-2):**
  - **Material only:** REQ-D3-05 says "embedding and claim cascades key on *material* only". F2 sizes its eligible population as discovery plus *material* refreshes: N2 = 3.79×10⁹/day, whose "changed refreshes" term is D3's material count of 1.29×10⁹.
  - **Block-level:** F2's own gate is block-level. Unchanged relevant blocks yield evidence-only rows; a *changed* block is re-extracted (`30_F2` D6.3). It never mentions the D3 class.
  - **Consequence:** under the first reading a cosmetic correction never reaches extraction. Later refreshes of U are identical to O2, so they never become material either. The KE keeps v_old indefinitely, while Search already shows v_new.
  - **WA-1:** the walk proceeds under F2's block gate.
- **Numbers (synthesis arithmetic):** under WA-1, F2's gate input grows by up to 2.31×10⁹ cosmetic records/day (+61% on N2). The gate itself is a CPU block-hash comparison; model work runs only where a claim's block changed.
- **Likely failure:** F2 is down for more than 7 days. FC-1 then answers `RESYNC_REQUIRED`, and the consumer rebuilds from a cut snapshot. A silent resume is impossible (`27_E4` D2; FS-14).

#### A8 — Extraction and the assertion set (F2, `30_F2` D1, D2, D6)
- **Cascade.** U is a company-primary page, so the coverage target is 100% by some extractor. A validated wrapper for Northwind's template cluster runs first (precision floor 0.95). Otherwise U goes to the priority LLM class (floor 0.90), with a ≈ 768-token focus window and grounding on a verbatim span (INV-76).
- **Contract:** CT-174 `AssertionSet` (artifact key, completeness), carrying:
  - claim `c_n` (`chief_executive → object mention "Sam Lee"`), with evidence `(O2, CT-113 span locator)`;
  - the mentions;
  - a **coverage-proof retraction** of `c_e` (INV-77). The block hash of `c_e`'s locator is absent from O2, and the set covered the template's region (`30_F2` D6.2).
- **Identifiers:** `claim_id` (source-keyed, CF-097); `t_witness`, which is `t_pub` when D2's date confidence is ≥ medium, otherwise `t_fetch` (`32_F4` D5.1).
- **Invariants:** INV-72 (a retraction is never `NO_VALUE`); INV-77; INV-16 (idempotent on `artifact_key`); INV-6 (GPU reserved).
- **Numbers:** L8 (crawl → KE committed) is p99 ≤ 10 min for CPU extractors, and p50 ≤ 5 min / p99 ≤ 30 min for the priority LLM class (Y6 §6.7).
- **Likely failure:** the model output is truncated. The set is then `partial` and retracts nothing. U ends up supporting both v_old and v_new, and F4 sees a contested slot.

#### A9 — Resolution (F3, `31_F3`)
- **Contract:** CT-183 identity tables (membership, strong-key index); CT-184 identity events.
- **Mentions.** `M_U` is already a member of `org/7Hq…`. The object mention "Sam Lee" attaches to an existing person entity if the profile matches above the band. Otherwise it stays `pending`, and becomes `nil` after its TTL. It is never force-attached.
- **Invariants:** INV-9; INV-83 (locks dominate).
- **Numbers:** L9 (mention → resolution) is p50 ≤ 30 s and p99 ≤ 5 min on the automatic band.
- **Likely failure:** "Sam Lee" is ambiguous. The object stays unresolved, so the field renders as a literal or as unknown under F4's rules.

#### A10 — Truth (F4, `32_F4` D2, D5, D6)
- **Contract:** CT-195 statement build; CT-191 policy `temporal_state` for `chief_executive` (λ = 0.15/yr, τ_p = 0.8 by default, margin ≥ 0.15); CT-196 explanation; CT-197 freshness sidecar.
- **Inputs:**
  - new evidence for v_new from g_U;
  - the retraction, which multiplies g_U's support for v_old after the retraction's witness time by `(1 − exactness_g)`;
  - uncorrected syndicated copies, which still witness v_old *inside g_U's group*. How one group votes when its members disagree is unspecified (**X1d-G-4**).
- **Three outcomes the rules allow:**
  1. **g_U is established** (n_contestable ≥ 50 and ≥ 30 days old), or an authority.
     - v_new is accepted as `preferred`.
     - v_old is closed as **historical**, with `bound_basis = INFERRED_TRANSITION` (INV-91).
     - That records a transition that never happened (**X1d-G-3**). `deprecated` needs P ≤ 0.05 *and* an authority or ≥ 2 established independent contradictions, which a self-correction does not supply.
  2. **Fresh, established groups keep witnessing v_old** after v_new appears.
     - Both values become `disputed` for the overlap.
     - `compat` omits the field unless it leans (P ≥ 0.6, margin ≥ 0.2); `extended` shows `disputes[]`.
  3. **v_new's only support is unestablished** (a small company's own site).
     - The slot becomes `unknown` and is omitted.
     - The error disappears before the correction appears. That is consistent with INV-15 and Exa's documented "null when evidence does not support a field".
- **Hysteresis:** demotion at τ − 0.05, and ≤ 3 status flips per slot per day (INV-95).
- **Invariants:** INV-89, INV-91, INV-92, INV-15, INV-72.
- **Numbers:** L10 (claim committed → statement committed) is p50 ≤ 5 s and p99 ≤ 60 s, at ≈ 7×10⁴ slot items/s mean.
- **Likely failure:** the slot flaps between two alternating sources. It holds its status with `notes = flapping` and is enqueued for review (INV-95).

#### A11 — KE commit and visibility (F5, `33_F5`; `14_B3` D8)
- **Contract:** CT-067 commit timestamp, watermark, `t_safe` and promotion; CT-205 watermark table; CT-073 change feed; CT-025 Agent Monitors (C2).
- **Commit.** One `ts_c` per transaction, atomic across partitions. Contents by entity id binds `K_now` and shows v_new, or omits a disputed or unknown field (row 19 governs `/contents`: CF-045, resolved).
- **Agent Monitors (C2).** The cell emits a change on the commit clock. Its value comes from the current-value projection, with its citations, and `updatedAt` is the statement commit time (`32_F4` D6.8).
- **As-of reads.** An as-of read (RM-KA) at a `T_tx` before `ts_c` is unchanged (REQ-F1-08).
- **Invariants:** INV-3, INV-11, INV-13, INV-100.
- **Numbers:** L6 (commit → queryable) is p50 ≤ 5 s and p99 ≤ 30 s.
- **Likely failure:** one partition's replicas stall. Exact plans wait, then return `backend_lag`; a mixed-version read never happens (Y6 §7 #21).

#### A12 — Entity page and dedicated index (FC-2, FC-4; `14_B3` D9, `33_F5` D5, D13)
- **Contract:** CT-069 (CT-B3-05) `EntityRevisionCommitted(org/7Hq…, rev r+1)` in `rev` order → entity-page renderer → document table → release n₂ recording `ke_cut`. In parallel, CT-207 sends the FC-4(d) entity-document feed for KE-fed dedicated indexes.
- **Search binds `K_R`.** So `entities[]` (CT-039 (CT-B1-13)), joins and the entity page agree with one another (`33_F5` D5).
- **Numbers:** L7 is p50 ≤ 10 min and p99 ≤ 60 min.
  - Until n₂ activates, Search's entity payload trails Contents (FS-24).
  - The trail is disclosed: on entity pages, `publishedDate` is the revision's transaction time (CF-011, resolved).
- **Invariants:** INV-11, INV-9, INV-12.
- **Likely failure:** L7 stalls for 70 min. The `now − K_R > 45 min` alarm fires, `K_floor` extends, and past the delta budget KE joins fail loud (Y6 §7 #23).

#### A13 — Jobs, Websets and Monitors (I3 `48_I3` D12, D13, DD4; I4; `28_E5` D6.8)
- **Search Monitors.**
  - The window is `first_visible_release ∈ (r_prev, r_now]`, and U's `doc_key` is in `monitor_seen`, so U is dropped (INV-136).
  - By default (Exa-exact) the subscriber that received the error **never hears of the correction**.
  - The `extended` option `redeliverMaterialUpdates` re-admits U only if `last_material_release` falls in the window. A cosmetic correction never moves that stamp (**X1d-G-5**). The stamp also has no producer yet (**CF-141**, registered; Y9 X-13).
- **Websets.**
  - In `compat`, nothing refreshes: the enrichment cell keeps "Ada Ruiz" and cites a page that no longer says it.
  - `refresh` runs (`extended`, C2) compare each cell's stored evidence version vector (entity revision at K, observation content keys) with the current one. They re-run only stale cells and emit `webset.item.enriched` (I3 D13).
- **Stored Agent outputs and Answers.** These are point-in-time records with their read tokens. They are enumerated for support, never rewritten (`28_E5` D6.8). Correction propagation into tenant outputs is **OQ-158** (registered, a q-candidate).
- **Invariants:** INV-136, INV-134, INV-5, INV-14.

#### A14 — Observability (K2, `53_K2`)
- **Lanes.** K2 reports LR1, L1c, L1i, L8, L9, L10, L6 and L7 per population, as mergeable histograms. The chain they form is **Y6 X-2** (registered).
- **Tracing.** CT-156 propagation stamps (≈ 32 B per version) let K2 decompose one correction's latency. The CT-355 URL dossier answers "why does U still show X?" as a stage walk.

### 1.3 What each surface shows, and when

The offsets below are sums of p50 targets from `t_signal`. They are not composed percentiles.

| Surface | Read mode · clock disclosed | Shows v_new after | Source |
|---|---|---|---|
| `/contents?urls=U` | RM-C · `observedAt` = `t_fetch(O2)` | LR1 + L1c ≈ 4 min | A1, A4 |
| Search snippet and highlights | RM-F at R = n₁ · release token | LR1 + L1i ≈ 4 min | A5 |
| Search lexical match on "Sam Lee" | carried entry, unless a rare term or > 2% mass | ≤ the 7-day carry max in T1 if not rare (INV-153 covers only rare terms) | A5 |
| Contents by entity id | `K_now` · revision transaction time | + L8 + L9 + L10 + L6 ≈ 10–12 min (priority LLM), if WA-1 holds | A8–A11 |
| Search `entities[]`, entity page | `K_R` · revision transaction time | + L7 ≈ 20–22 min | A12 |
| Agent Monitors cell (C2) | KE change feed · `updatedAt` | as Contents by entity id | A11 |
| Webset enrichment cell | stored cell | never in `compat`; at the next `refresh` run (C2) | A13 |
| Search Monitor subscriber | delivered set | never (default); not even with `redeliverMaterialUpdates` (G-5) | A13 |
| Stored Agent output | point-in-time | never (enumerated only; OQ-158) | A13 |
| Snapshot at t < `t_fetch(O2)` | RM-S · `snapshotAsOf` | never (correct: history) | A6 |
| KE as-of read, valid time last month | RM-KA | returns v_old as historical (G-3) | A10 |

### 1.4 Branches

- **A-b: the entity owner reports the error, and the page does not change.**
  - `31_F3` D11 lists "external correction requests, from entity owners and, through K3, from data subjects" as review-queue input. But its outcomes are identity locks only.
  - F4 has no human value outcome; K3 has no correction basis.
  - The data-subject half is **OQ-196** (registered, owner K3). The entity-owner and value half is new: **X1d-G-1**.
  - **WA-2:** route the report to a `RecrawlRequest` for the first-party URL it names, plus an F4 review item. Never write a value editorially.
- **A-c: a vendor back-dated correction.**
  - The delivery has kind `correction` with a new `record_version` (`30_F2` D8). It runs on the live L2 lane, p99 ≤ 15 min.
  - It becomes a new transaction-time version with an earlier `STATED` interval. As-of reads before its commit are unchanged (`29_F1` D7.3; `32_F4` D5.5).
  - **This branch is fully specified.**
- **A-d: a systemic correction (an extractor defect).** `28_E5` D6 runs it as a repair:
  - revoke the bad digest;
  - scope the damage by forward lineage, then narrow it by materiality;
  - have the KE withdraw the bad digest's assertion sets with basis `extractor_defect`, after which F4 recomputes;
  - re-render through FC-2.

  "Caches need no flush" (they are keyed by content key and release). Tenant outputs are enumerated (OQ-158).
- **A-e: a product entity (Q-39(d)).** Products are served from the warm tier. No note gives that tier a visibility lane or a `t_safe` rule, so the L6 bound is unspecified (**X1d-G-13**, minor).
- **A-f: robots.** Under Q-39(a) the correction re-fetch obeys the most restrictive composed group. A Disallow freezes the error in place (A2).

### 1.5 Sequence diagram (walk A)

```mermaid
sequenceDiagram
  participant PUB as "Publisher page U"
  participant ACQ as "C1 C2 C3 C4 acquisition"
  participant OBS as "E1 observation layer"
  participant DP as "E2 E4 docs pipeline"
  participant WI as "G1 G5 web index"
  participant KE as "F2 F3 F4 F5 knowledge engine"
  participant SRV as "H2 H5 I1 serving"
  participant AG as "I3 I4 jobs and monitors"
  PUB->>ACQ: sitemap lastmod signal, LR1 starts at t_signal
  ACQ->>PUB: conditional GET with ETag, robots per Q-39a
  PUB-->>ACQ: 200 with corrected body
  ACQ->>OBS: P-OBS commit O2 via CT-074
  OBS->>DP: version range doorbell CT-149
  DP->>DP: D3 class cosmetic, row plus FC-1 fragment, head advance, L1c ends
  DP->>WI: lexical gate carry, doc to obs overlay moves to O2
  WI-->>SRV: release n1 activates, L1i ends, hydration reads O2
  DP->>KE: FC-1 upsert with claim_input key CT-068
  Note over DP,KE: X1d-G-2 decides whether F2 runs on a cosmetic change
  KE->>KE: assertion set with retraction, L9 resolve, L10 truth, L6 visible
  Note over KE: X1d-G-3 v_old becomes historical, not erroneous
  KE->>WI: FC-2 revision r plus 1, entity page in release n2, L7
  KE->>AG: KE change feed, Agent Monitor cell updates
  SRV->>AG: Search Monitor drops seen doc_key, INV-136
```

---

## 2. Walk B — one takedown

### 2.1 State before the notice

V is served in T2 as the canonical of a 40-mirror cluster, and §0.3 lists its copies. Exa documents no takedown process, form or clock. That is **unknown, not absent** (`54_K3` F3; `28_E5` F9).

### 2.2 The hops

#### B1 — Intake (K3 intake adapters, `54_K3` D1, D3)
- **Contract:**
  - CT-361 (CT-K3-1) `RemovalRequest`: `{request_id, channel = legal_form, basis_claimed = legal_takedown, scopes[{kind url, scope_key = H128(canonical V), clear text SEALED}], requester_ref SEALED, evidence_refs (§512(c)(3) elements present), state = received}`;
  - CT-371 receipt notice to the requester.
- **Invariants:** INV-181 (every suppression has a basis and evidence); INV-16 (idempotent on `request_id`).
- **Numbers:**
  - ≈ 10⁴ reviewed requests/month, each naming ≈ 10 URLs, against a hypothetical removal volume of 10⁶ URLs/month. ≥ 90% of that volume arrives by machine bases (`54_K3` N1, N4).
  - Sealed fields live in the legal-records store, which has no serving path. Records are kept until close + 3 years (PROPOSED; D11).
- **Likely failure:** a forged notice has elements (ii)–(iv) but no signature. It moves to `needs_info` and nothing is suppressed (K3-FD-3). A duplicate submission maps to the same `request_id`.

#### B2 — Review and decision: RM0 (K3 review queue; E5 closure preview, `28_E5` D10)
- **Scope rule.** E5's closure (CT-160) returns `related_scopes[]` as suggestions only: the 40 mirrors, same-digest URLs and dedup siblings. The reviewer adds one only if the notice's identification covers it (REQ-K3-04; K3-FD-4).
- **Basis policy.** CT-363 basis policy table, row `legal_takedown (crawled)`:
  - reach = the B3 row (`14_B3` D11 §2);
  - RM0 ≤ 5 business days (target);
  - hold before purge = 0;
  - region default = global;
  - lift = counter-notice or withdrawal, then lift + re-fetch.
- **Contract:** CT-362 (CT-K3-2) `RemovalDecision` `{decision_id, request_id, basis, sub_basis = crawled, scopes (hashed), region_scope = global, reach, reviewer_ref, reason_code, related_scopes_considered[], decided_at = t_rm_accept}`.
- **Numbers:** ≈ 5 reviewer-minutes per request ≈ 830 h/month ≈ 5 FTE at 10⁴ requests (`54_K3` N5). Lower staffing lengthens RM0 and never weakens validation.
- **Likely failure:** a fraudulent takedown of a competitor's page passes review.
  - *Detect:* the `sender_reliability` record, plus K1's suppressed-share-by-host alert.
  - *Recover:* lift + re-fetch (B8). That path is blocked today by **X1d-G-10**.
- **Expedited branch:** a court order goes to decision ≤ 24 h and purge ≤ 72 h, using purge substitutes (`28_E5` D11; `54_K3` N11).

#### B3 — Suppression record and deny epoch (K3 home writer; E4 broadcast, `27_E4` D10)
- **Contract:**
  - CT-071 (CT-B3-07) `Suppression {id, epoch e, scope url, scope_key, basis legal_takedown, reach, region_scope global, t_rm_accept, state active}`, written through the CT-153 outbox;
  - an epoch cutter seals an epoch every 10 s when there is work (immediately on the expedited lane);
  - the epoch rides CT-155 (epoch snapshots plus a delta log, on doorbells, polled every 1–5 s). Acknowledgements *are* the RM1 protocol.
- **Invariants:** INV-4, INV-12, INV-16, INV-182 (adds commute; lifts are single-writer and name ids).
- **Numbers:**
  - ≈ 96 B per record; 10⁶ records/month ≈ 96 MB/month;
  - deny set at 10⁸ keys ≈ 125 MB as a ~1% filter, or ≈ 1.6 GB exact (`54_K3` N2, N6, N7).
- **Likely failure: the home writer is unreachable.** K2 (5-voter quorum, INV-180) and K3 (regional grow-only adds, INV-182) specify different recoveries. That is **X-1 / CF-191 / OQ-369** (registered); Q-41(f) has X2 record the ADR.
  - **WA-3:** this walk uses Y11's composed reading. The quorum holds the set and the heartbeat. Adds are commutative inserts; lifts are issued by the leader and name exact ids.
- **Failure: one region is partitioned past `D_max` = 10 min.** Its replicas fail closed and drain (`14_B3` D11 §4), because INV-4 outranks availability.

#### B4 — Fan-out to every enforcement point (RM1)

RM1 runs from `t_rm_accept` to the last regional ack (`t_suppressed_all_regions`). Its budget (`54_K3` N8):
- decision → epoch ≤ 10 s;
- epoch → every point applied, p99 ≤ 2 min;
- result-cache residue ≤ 10 min, but filtered at read;
- slack ≈ 3 min;
- total p99 ≤ 15 min.

Enforcement is at read time, against the current epoch, on every path, whatever version a read is bound to (`14_B3` D11 §3).

| Enforcement point (owner) | Check and key | Effect for V | Invariant · source |
|---|---|---|---|
| URL registry and frontier (C1) | deny mirrored into `suppressed` + `do_not_fetch` (class 29) | never re-crawled; rediscovery by link stays suppressed; C2 never schedules owner, legal or erasure bases | INV-4 · `15_C1` D9, REQ-C1-13; `16_C2` D9 |
| Live-fetch gateway (C6) | deny check at the bound epoch | `SOURCE_NOT_AVAILABLE` on every row; in-flight joiners get the same and nothing is written back | INV-4 · `20_C6` D6, FD-C6-5 |
| Web-index shards (G1, G3) | probe `doc_key` before heap insertion and before shard top-k_s; over-fetch δ ≥ max(5, 10% of k_s) back-fills | V never scores into a shard list. The over-fetch keeps the T2 dense recall floor of 0.90 intact under K1's T2 slice gates (Q-39(c)) | INV-4 · `35_G1` D5; `37_G3` D10 |
| Broker `Fuse` (H3) | hard filter + `DenyFilter` before rank and collapse | 0 suppressed items in fused output. Placement relative to H2's node order is **CF-129** (registered) | INV-4 · `42_H3` §5 |
| Collapse (H3, D3) | after the filter | a mirror m becomes the representative for this request (literal scope). D3 re-elects the canonical among unsuppressed members at the next build | `23_D3` FD-9; `28_E5` D10 |
| Hydration (H5) | re-check | a late hit back-fills | INV-4 · Y2 R6 |
| Result cache (H2), Answer cache (I1) | a hit with a suppressed member turns into a miss | entries holding V are dead at once | INV-4 · `41_H2` D9; `46_I1` D11 |
| `/contents?urls=V` | deny probe | `SOURCE_NOT_AVAILABLE`, byte-identical to an unreachable host; never 451 | INV-8 exception · `54_K3` F11, K3-FD-6 |
| Snapshot resolver (C2) | newest *unsuppressed* observation with `t_fetch ≤ t` | none: a url scope covers all ≈ 10 observations of V | INV-4 · `14_B3` D11, D13 |
| Pins (C2) | RM-P, `E` never pinnable; CT-331 pin replay | reproducible modulo removals, with deterministic back-fill | INV-4, INV-14 · `14_B3` D4, D5 |
| KE query engine (F5) | exact operators drop claims whose `source_key` is V | S_x (fragile) reads `unknown(support_removed)` at once; S_y keeps its status and loses V's citation. ≈ 1.5×10⁶ probes/s | INV-92, INV-100 · `29_F1` D10; `32_F4` D6.6; **CF-110** (registered) |
| KE construction (F2 → F4) | F2 consumes CT-071 and withdraws claims by `source_key` | F4 recomputes (L10), and FC-2 re-renders the entity page (L7) | INV-13 · `30_F2` §3 |
| Entity pages (view a), KE-fed dedicated indexes (view d) | the deny probe is on the rendered document's *own* `doc_key` | **V's citation and any value whose only support is V stay served until re-render (L10 + L7, p99 ≤ 60 min)** | **X1d-G-6** |
| Job-output readers (I4, I2) | redact quoted content from suppressed sources; drop the citation; recompute field confidence (`extended`) | the Agent output loses V's quote and citation. A paraphrase or a derived `outputSchema` value remains | REQ-I4-31; `47_I2` drill 12; **X1d-G-7** |
| Websets (I3) | item read, enrichment read, monitor compose, webhook send | the `url:V#article` item is hidden at read, silently (the INV-8 exception) | REQ-I3-31 (item reads); `48_I3` drill 11 is the entity-scope analogue |
| Webhook dispatcher (I4) | filter at dispatch (class 22) | the pending retry carrying V is filtered | INV-4 · `28_E5` D9 |
| Agent Monitors (C2) | KE engine path | cells drop V's citation | INV-4 |
| Index hygiene (G5; an optimisation, not the authority) | next release adds a deletion bitmap for `doc_key V`; CT-356 logs `suppress_mask` with `deny_epoch` | within ≈ Δ | `14_B3` D11 §5 |
| Observability (K2) | deny-epoch lag per region; a suppression canary per region × basis class × enforcement point | pages on any canary resurfacing | REQ-K2-08 (⚠ X-1); CT-355 shows `not_disclosable` to unauthorised roles |

#### B5 — Purge planning (E5, `28_E5` D9–D11)
- **Precondition:** RM1 is acknowledged in every region. Nothing is purged that a reader could still return.
- **Contract:** CT-160 (CT-E5-4) `closure(scope, basis, region)` walks, in order:
  - scope → `url_key V` → `obs_id`s through the version index;
  - → `doc_key V` rows in **every generation** (classes 4, 5, 8);
  - → `carried_from` edges;
  - → segments in every tier and region, live and retained (classes 9–11);
  - → KE claims by `source_key`/`obs_id`, then statements by `support_sources`, revisions and entity pages (classes 13–15);
  - → job outputs through I4's **citation index** (class 21);
  - → caches and TTL classes, for verification only.
- **Copy classes in scope:** the CT-161 registry (30 classes) plus K3's class 31 (external LLM processors; `54_K3` D6). K1 eval sets (class 24) are included, with "purge overrides the root". Two holes:
  - The F6 label store is **OQ-232** (registered).
  - I3's per-monitor novelty memory (CT-267) is in no registered class (**X1d-G-9**).
  - The citation index the closure walks has no owner (**X1d-G-8**).
- **Contract:** CT-162 `PurgePlan {purge_id, suppression_ids, basis, scope_keys (hashed), t_rm_accept, deadline = +30 d, hold_until = none, cycle_id}`. There is no hold for crawled takedowns (`54_K3` D3; **CF-094**, resolved). A `LegalHold` (CT-364) is the only override, and it delays purge, never suppression (INV-186).
- **Invariants:** INV-68 (removal closure), INV-52, INV-186.

#### B6 — Purge execution against RM2 (E5 D11; E1; G5; F-stream; I4)

| Step | Due (days after `t_rm_accept`) | V's copies reached | Mechanism |
|---|---|---|---|
| RM1, all regions | ≤ 15 min | every read path | deny set (B4) |
| Logical deletes in `obs`, `docs`, KE; packs rewritten | next cycle (≤ 3.5) + hold (0) + ≤ 3 | payload packs (1), `obs` rows and version index (2), stubs → hashed tombstone (3), content packs and heads (6), KE claims → `purged` (13), job outputs rewritten (21), eval sets (24), URL registry clear text dropped from the hashed key (29) | CT-131 `purge`; CT-133 receipts |
| Segments and fragments compacted | natural compaction where predicted before D_force (T2 base ≈ 16 d; docs fragments ≈ 17 d); otherwise forced at D_force − 1 = 19 | live segments (9), `docs` column files in every generation (4, 8), read-region copies (11) | CT-328 compaction plan with a purge-deadline field |
| KE revisions and bases | ≤ D_force + 7 | statements and revisions by "revision surgery"; promoted bases age out (14) | F4 recompute without V |
| Retained segments and roots aged out | ≤ 27 | pin and rollback segments (10). Substitutes only on the expedited path (**CF-091**, registered) | root registry |
| GC safety delay | ≤ 29 | orphan files | E1 GC |
| Verification and receipt | ≤ 30 | all listed classes and regions | CT-162 receipts; `t_purged` |
| Always | — | backups expire ≤ 30 d, or a restore filters through the PurgeLog (CT-163) and then the deny set (INV-178); LLM prefix caches age out at TTL ≤ 24 h (20); external processors are bounded by contract (31) | E5 D11; `54_K3` D6 |

- **Volume:** at the hypothetical rate, ≈ 1.2×10⁵ URLs per cycle. Each T2 base segment takes ≈ 370 removals a week, so forcing every touched segment would rewrite ≈ 33.7 TB/day per copy. That is why purges ride natural compaction (`28_E5` §0).
- **Likely failure:** a segment's predicted natural compaction slips because merge admission is paused under RAM pressure. The forced deadline is absolute and has reserved headroom (E5 D11).

#### B7 — Verification and completion (E5 D12; K3)
- **Receipts and checks.** There is one receipt entry per (class, region), and three checks:
  - logical: the closure over live artifacts returns only tombstones;
  - physical: rewritten packs and segments are re-read;
  - temporal: TTL classes are proved by the age of their oldest entry.
- **Canary.** A weekly canary purge plants a tagged synthetic page through every class and proves it gone.
- **Completion.** `t_purged` is stamped, and the requester gets a completion notice (CT-371).
- **Invariants:** INV-68, INV-52, INV-8 (the receipt is the fail-loud record; nothing is disclosed to clients per item).
- **Likely failure:** a region's NVMe cache keeps a stale segment copy. The per-region class 10/11 verification enumerates replica-local caches by `doc_key`; the copy is evicted and re-verified.

#### B8 — Counter-notice, lift and re-fetch (K3 D1–D3; E5 D8, D11; C1; C2)
- **The lift.** A counter-notice or a withdrawal lifts the suppression. K3 lists this as the lift rule for crawled content; §512(g)'s put-back duty applies only to tenant-hosted material (`54_K3` verdict 5).
  - The home writer issues a lift that **names the suppression ids** it removes, under its fenced epoch (INV-182). A lift racing a fresh erasure of the same URL therefore leaves the new record in place (K3-FD-2).
  - Derived suppressions (CT-164) lift with their parent (E5 D8).
  - A new epoch reaches every point within the RM1 protocol.
- **The re-fetch.** V's bytes were purged, so the page comes back only by a **re-fetch and re-derivation through the normal path**, never an "un-purge" (E5 D11). After that, hops A2–A5 apply, ending at L1i.
- **Where it breaks (X1d-G-10).**
  - C1's `do_not_fetch` is "sticky until the basis is lifted". But `suppressed` is absorbing and transitions are monotone (`15_C1` D9; REQ-C1-13), so no transition back to `admitted` is specified.
  - C2's `RecrawlRequest` reasons include `owner_removal_check` but no lift reason (C2 D9).
  - Related: **CF-054** (registered) proposes a `suppressed(noindex)` sub-state, for noindex only.
  - **WA-4:** C1 adds a `lifted → admitted` transition driven by the CT-071 lift, and K3 emits a `RecrawlRequest` with the basis' lift deadline.

#### B9 — The long tail (E5 D8, D13; `27_E4` D8)
- **A normalisation change `p → p+1`.** Derived suppressions for every alias edge commit and are acknowledged before the policy pointer moves. Intake also probes legacy-policy keys and derives a current-key suppression on sight (INV-67).
- **Backfills, repairs and migrations** skip suppressed keys. A rollback carries the current deletion overlay (E5 D13; INV-69).
- **Restores and replays** apply the PurgeLog, then the deny set, before serving or emitting (INV-178; Y11 XK-2).

#### B10 — Basis variants met on the way (all specified)
- **A verified owner** self-serves through the owner console (C1 tier) with DNS or file proof. RM0 ≤ 1 h, and `do_not_fetch` is set.
- **An erasure** has entity reach, a global region scope and do-not-resurrect keys. Its global scope is Q-41(f)'s working default; **OQ-375** asks the operator.
- **Tenant notice under Art. 19** is open as **CF-095 / OQ-064 / OQ-156** (registered). The design keeps recipients enumerable through the citation index, which today has no owner (G-8).
- **A robots Disallow** stops crawling within ≤ 24 h and does not de-index (Y2 B12). Under Q-39(a) the composed group is never more permissive than `*`.

### 2.3 Sequence diagram (walk B)

```mermaid
sequenceDiagram
  participant RH as "Rights holder"
  participant K3 as "K3 removal service, home writer"
  participant BC as "E4 broadcast CT-155"
  participant EP as "Enforcement points, all regions"
  participant E5 as "E5 purge controller"
  participant CC as "Copy classes 1 to 31"
  participant C1 as "C1 URL registry"
  RH->>K3: legal form, RemovalRequest CT-361
  K3-->>RH: receipt notice CT-371
  K3->>K3: element validation, review queue, RM0 up to 5 business days
  K3->>K3: RemovalDecision CT-362 sets t_rm_accept
  K3->>BC: Suppression CT-071 through the outbox, epoch e within 10 s
  BC->>EP: snapshot plus delta, polled every 1 to 5 s
  BC->>C1: mirrored into suppressed and do_not_fetch
  EP-->>K3: ack epoch e, RM1 ends at the last regional ack
  Note over EP: X1d-G-6 entity pages keep V until FC-2 re-render
  K3->>E5: purge precondition met
  E5->>CC: closure CT-160, purge plan CT-162, twice-weekly cycles
  Note over E5,CC: X1d-G-8 citation index and X1d-G-9 novelty memory unowned
  CC-->>E5: receipts per class and region by day 30
  E5-->>K3: verified, t_purged, RM2 met
  K3-->>RH: completion notice
  RH->>K3: counter-notice or withdrawal
  K3->>BC: lift naming suppression ids, new epoch
  Note over K3,C1: X1d-G-10 no C1 transition out of suppressed for the re-fetch
```

---

## 3. Items

### 3.1 New items (X1d-G-n)

| id | kind | severity | item | contracts and notes involved | proposed owner |
|---|---|---|---|---|---|
| X1d-G-1 | gap | major | **No value-correction intake.** `31_F3` D11 accepts "external correction requests, from entity owners" into the review queue, but its outcomes are identity locks only. F4 has no human value outcome, K3 has no correction basis, and no CT carries the request. The data-subject half is OQ-196 | CT-188, CT-191, CT-361, CT-086; `31_F3` D11; `32_F4` D6; `54_K3` D2; OQ-196 | F4 (outcome) with K3 (intake); X2 |
| X1d-G-2 | contradiction | major | **Does the KE see a cosmetic correction?** REQ-D3-05 ("claim cascades key on *material* only") and F2's N2 sizing (material refreshes) disagree with F2 D1/D6's block-level gate. A few-token correction is cosmetic (Hamming ≤ 3). Under the first reading, the KE keeps v_old indefinitely while Search shows v_new | CT-068, CT-122, CT-174; `23_D3` D2, REQ-D3-05, N-3; `30_F2` D1, D6, N2; INV-24 | F2 with D3; X2 |
| X1d-G-3 | gap | major | **Erratum ≠ change.** A same-source retraction plus a new value runs F4's `temporal_state` rule. v_old becomes a `normal` historical statement with an `INFERRED_TRANSITION` interval, so as-of reads (RM-KA), `extended` history and Agent Monitors history assert a fact that was never true. `deprecated` needs an authority or ≥ 2 established contradictions. Nothing detects an erratum (a "Correction:" note) | CT-174, CT-191, CT-170; `29_F1` D4, D7; `30_F2` D6; `32_F4` D5, D6.5; INV-72, INV-91; related OQ-166 | F4 (rule) with F2 (erratum signal) and F1 (basis vocabulary) |
| X1d-G-4 | ambiguity | minor | **One structural group, conflicting witnesses.** D3 cluster members join the origin's group (`32_F4` D2(i)), and cosmetic refreshes keep their cluster. After the origin corrects, its uncorrected copies still witness v_old inside the same group. The group's vote is unspecified | CT-193, CT-123; `32_F4` D2; `23_D3` N-4 | F4 |
| X1d-G-5 | gap | minor | **Material-only re-delivery.** `redeliverMaterialUpdates` keys on `last_material_release`, which a cosmetic correction never moves, so even the opt-in never re-delivers a corrected article. Separate from CF-141 (no producer) | CT-268, CT-267; `48_I3` D12, DD4; INV-136; CF-141 | I3 (with G5 for the stamp) |
| X1d-G-6 | gap | major | **KE-rendered documents outlive RM1.** Entity pages (view a) and FC-4(d) dedicated-index documents are documents with their own `doc_key`. Read-time deny probes that key, not the cited source. A citation of V, or a value whose only support was V, stays served until L10 + L7 (p99 ≤ 60 min) against RM1 p99 ≤ 15 min. `14_B3` D11 §2 marks entity pages "S" for legal and erasure bases with no mechanism behind it | CT-069, CT-207, CT-071, CT-240; `14_B3` D11; `33_F5` D13; `28_E5` class 15; INV-4 | F5 (FC-2/FC-4 production) with H5 (hydration); X2 |
| X1d-G-7 | ambiguity | major | **What "redaction" removes.** Y2 B11 and REQ-I4-31 say "quoted content from suppressed sources is redacted". `47_I2` drill 12 drops the citation and recomputes confidence. A paraphrase, or an `outputSchema` value whose only support is the suppressed source, remains in stored outputs. That may satisfy a reference-scoped takedown (§512(d)); it may not satisfy erasure | REQ-I4-31; CT-254, CT-273; `45_I4`; `47_I2`; `54_K3` D12; Y2 B11 | I4 with K3 (per-basis rule) |
| X1d-G-8 | gap | major | **Unowned citation index.** `28_E5` D10 step 7, `54_K3` D12, K3-FD-15 and the class-21 purge receipt (which waits on its watermark) all depend on "I4's citation index `(doc_key \| entity_id) → (job_id, item_id)`". CT-160 only *proposes* it; `45_I4` has no such structure and no CT exists. RM2 verification for class 21, and recipient enumeration, cannot complete | CT-160, CT-161, CT-162, CT-273; `28_E5` D10; `45_I4`; `54_K3` D12 | I4; X2 assigns a CT |
| X1d-G-9 | gap | minor | **Novelty memory is unregistered.** I3's per-monitor novelty memory (CT-267: summary vectors for the last 2,000 deliveries or 365 days, plus delivered summaries fed to the story-novelty judge) is in none of the 31 copy classes. Vectors are content (`36_G2` F10, as `28_E5` D9 uses it), and 365 d > RM2 | CT-267, CT-161; `48_I3` §4, §5.3; `28_E5` D9; INV-68 | I3 with E5 |
| X1d-G-10 | contradiction | major | **Lift + re-fetch has no path through C1.** K3's lift rule and E5 D11 require it, but C1's `suppressed` is absorbing with monotone transitions. `do_not_fetch` is "sticky until the basis is lifted", yet no transition out is specified, and C2's `RecrawlRequest` has no lift reason. The documented recovery from a fraudulent takedown does not run. CF-054 covers noindex only | CT-078, CT-086, CT-071; `15_C1` D9, REQ-C1-13; `16_C2` D9; `54_K3` D2, D3; `28_E5` D11; CF-054 | C1 with C2 and K3 |
| X1d-G-11 | ambiguity | minor | **Who emits FC-1 `withdraw(basis)`?** Feed records are written by the docs committer in the same commit as a state change, but a suppression changes no docs row until the purge cycle's logical delete (≤ 6.5 d). F2 also consumes CT-071 directly, which covers RM1, so FC-1's in-band withdrawal role is unclear | CT-068, CT-150, CT-071; `14_B3` D9; `27_E4` D2; `30_F2` §3 | E4 with E5 |
| X1d-G-12 | ambiguity | minor | **Find Similar with a suppressed seed.** `42_H3` D10 sends a non-servable seed to C6 live fetch, which refuses legal and erasure bases with `SOURCE_NOT_AVAILABLE`. The request-level outcome is unspecified (error, empty, or seed from text), as is whether a suppressed document's stored vector may still seed | CT-030, CT-230, CT-315, CT-104; `42_H3` D10; `20_C6`; `14_B3` D11 | H3 with B1 |
| X1d-G-13 | gap | minor | **No warm-tier lane for products.** Under Q-39(d), product entities are served from the warm tier, but no note gives that tier a visibility lane (L6 equivalent) or a `t_safe` rule. A product correction's KE latency is unbounded on paper | CT-067, CT-205; `33_F5` N7, q-candidate 2; Q-39(d) | F5 (with the B2 re-size) |

### 3.2 Registered or ruled items met on the walk (cited, not re-logged)

| id | where met | status |
|---|---|---|
| X-1 (Y11 §9.3) / CF-191 / OQ-369 / OQ-372 | B3: removal authority under home-region loss (K2 D9 quorum vs K3 D1 regional adds) | open; Q-41(f) working default to X2; WA-3 assumes Y11's composed reading |
| Y11 X-11 | B2, B3: CT-071 enum additions (`court_order`, `objection`, `policy:<category>`) on a frozen contract | X2 amends |
| CF-054 | B8: `suppressed(noindex)` sub-state | open (noindex only; G-10 is the lift case) |
| CF-091 / Y7 X-16 | B6: purge substitutes only on the expedited path | open; align REQ-G5-24 |
| CF-094 | B5: no purge hold for crawled takedowns | resolved by `54_K3` D3 |
| CF-095 / OQ-064 / OQ-156 | B10: Art. 19 recipient notice | open (q-candidate; Y11 q10) |
| CF-110 | B4: fragile + any suppressed → unknown | open; adopt F4's rule |
| CF-114 | A11: `K = (ts, D)` in the read set | open |
| CF-126 with Y2 R4/C4 | A6: result-cache TTL ≤ 600 s and hit rate | open (worksheet) |
| CF-129 | B4: `DenyFilter` placement in H2's node order | open; H3's in-`Fuse` order |
| CF-135 | A6: Answer joins H2's release-bound cache | open |
| CF-141 / Y9 X-13 | A13: `first_visible_release` / `last_material_release` have no producer | open |
| CF-165 / Y7 X-15 | A5: INV-11 and carried entries | open |
| CF-086 | A3: rows vs commits | open (unit fix) |
| OQ-074 | A1: owner push as a public surface | open |
| OQ-158 | A13: correction propagation into tenant outputs | open (q-candidate) |
| OQ-166 | A10: retractions and `single_at_valid_time` disputes | addressed by `32_F4` D5 (G-3 is the erratum case it leaves) |
| OQ-196 | A-b: data-subject correction workflow | open (owner K3) |
| OQ-207 | A1: recrawl reason names | open |
| OQ-232 | B5: erasure events into F6's label store | open |
| OQ-375 | B10: global erasure | open (q-candidate; Q-41(f) default global) |
| OQ-379 | B4: aggregate removal counts | open (internal at C0) |
| Y6 X-2 | A14: the KE freshness chain L8 → L9 → L10 → L6 → L7 | proposed for X2 |
| Y7 X-9 | A5: T0's required vector view | proposed: adopt `39_G5` D3 |
| Q-39 (a)–(d) | A2, B4 (c), A-e (d); (b) not exercised | ruled; applied |

### 3.3 Check against ruled HDs and §Q (Q-25)

- **No item contradicts a ruled HD or §Q decision.**
- **G-6 is the closest.** INV-4 ("removal dominates on every read path"), frozen at G1 (Q-38 C6), is stated correctly. What is missing is its mechanism for KE-rendered documents, so G-6 is a gap in the implementation of a frozen invariant, not a contradiction of it.
- **G-10 is a contradiction between notes** (C1 vs K3/E5), not against a ruling.
- No interrupt is raised. All thirteen items go to X2 (Q-26).

---

## 4. Walk-derived drills

| # | Inject | A naive system shows | Detect | Recover | Invariant |
|---|---|---|---|---|---|
| X1d-D1 | A two-token CEO correction on a T1 first-party page | Search corrected, KE never corrected | KE vs Contents disagreement probe per slot (K1/F6) | resolve G-2: F2 runs the block gate on every FC-1 upsert | INV-5, INV-24 |
| X1d-D2 | The same correction, then an as-of query "who was CEO last month?" | the erroneous value returned as historical truth | fixture: same-source retraction + new value | resolve G-3: correction rule, no inferred interval from an erratum | INV-91 |
| X1d-D3 | Takedown of a source cited on an entity page | the citation is served for up to an hour after RM1 | suppression canary on entity pages (REQ-K2-08 extended) | resolve G-6: hydration filter or a priority re-render inside RM1 | INV-4 |
| X1d-D4 | Takedown, then counter-notice | the page never returns | lift fixture with a re-fetch deadline | resolve G-10: C1 `lifted` transition + `RecrawlRequest` | INV-4, INV-29 |
| X1d-D5 | Weekly canary purge with a Search Monitor that delivered the canary | canary vectors live 365 d in novelty memory | canary token scan of monitor stores | resolve G-9: register the class | INV-68 |
| X1d-D6 | Erasure of a page an Agent run paraphrased | paraphrased personal data stays in stored output | remove-then-read on outputs, paraphrase fixture | resolve G-7 per basis | INV-4 |
| X1d-D7 | Home region lost while the takedown decision is committed | EU fails closed, or the decision is lost | XK-1 / K3-FD-1 | X-1 ADR | INV-4, INV-180/182 |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED:** noindex drops a page at the next re-fetch; robots.txt controls crawling; the owner contact is email from the domain (`54_K3` F3; `28_E5` F9).
> - **E3 (role text):** "a fact that changes on the web reaches it in minutes" (`32_F4` R3).
> - **UNKNOWN:** takedown process, correction intake, and any removal or correction clock.

---

## Open questions

1. **X2 rulings needed** (no operator input required), with this walk's recommendations:
   - G-2: adopt F2's block gate for every FC-1 upsert, and restate REQ-D3-05 as "embedding cascades key on material only".
   - G-4: a cluster group votes with its origin's latest version.
   - G-5: key re-delivery on a content-key change that passes the story-novelty check.
   - G-11: state that FC-1 `withdraw` is emitted at the logical delete, and that F2's CT-071 consumption is the RM1 path.
   - G-12: a suppressed seed returns a request-level `SOURCE_NOT_AVAILABLE`, and its stored vector is never used.
   - G-13: the warm tier states its own L6 bound.
2. **q-candidate 1 (G-1, scope).** Should the clone offer a correction channel at all? Exa documents none (unknown). *Hedge:* an internal intake at C0, with outcomes limited to a `RecrawlRequest` and a review item. A public surface is `extended` at C1 or later.
3. **q-candidate 2 (G-7, legal).** Under erasure, must stored job outputs lose values *derived* from the erased source, or only quotes and citations? *Hedge:* takedown drops quote and citation. Erasure also hides any `outputSchema` field whose only support is the erased source, read as `unknown` in `extended`.
4. **G-3 design question for F4:** what should an as-of read return for the erratum window? *Recommendation:*
   - transaction-time reads before the correction's commit keep returning v_old (as recorded);
   - valid-time reads at current transaction time return v_new or `unknown`, never v_old;
   - v_old from the self-correcting source gets `rank = deprecated` with `rule = correction`.
5. **G-6 mechanism choice (F5 and H5):**
   - (a) H5 filters KE-rendered documents' citations and source-only values against the deny set at hydration, using the revision's `support_sources`;
   - (b) a priority FC-2 re-render lane inside RM1.

   *Recommendation:* (a) is the authority and (b) is hygiene, matching `14_B3` D11's split.

## Spec requirements emitted

1. **REQ-X1d-01 (MUST)** F2 evaluates its block-level change gate on every FC-1 upsert whose text artifact key changed, whatever D3's change class. Claim extraction runs for every changed relevant block. *Acceptance:* a two-token correction fixture (cosmetic class) yields a committed retraction and a new claim within L8.
2. **REQ-X1d-02 (MUST)** F4 has an erratum rule. When the same `source_key` retracts v_old and asserts v_new for one slot within one block lineage, v_old from that source is ranked `deprecated` with `rule = correction` and gets no inferred historical interval. *Acceptance:* the as-of fixture — a valid-time read for last month at current transaction time returns v_new or `unknown`, never v_old; a transaction-time read before the commit still returns v_old.
3. **REQ-X1d-03 (MUST)** KE-rendered documents (view a, view d) never serve a citation, or a value whose only supports are suppressed, beyond RM1. *Acceptance:* suppress a source cited on an entity page; within RM1 p99 the page carries neither the citation nor a source-only value.
4. **REQ-X1d-04 (MUST)** A lifted suppression returns the URL to the frontier. C1 has a `lifted → admitted` transition driven by the CT-071 lift, and a `RecrawlRequest` reason carries the basis' lift deadline. *Acceptance:* a counter-notice fixture is re-fetched within its deadline and re-served after L1i, with no un-purged bytes.
5. **REQ-X1d-05 (MUST)** I4 owns a citation index `(doc_key | entity_id) → (team, job_id, item_id)` with a published watermark, under its own CT. The class-21 purge receipt requires `watermark ≥ t_rm_accept`. *Acceptance:* a purge of a cited source completes its class-21 receipt, and the enumeration matches a brute-force scan of a test job store.
6. **REQ-X1d-06 (MUST)** I3's novelty memory (summary vectors and stored summaries) is a registered copy class with a purge mechanism keyed by `(monitor_id, doc_key)`. *Acceptance:* the weekly canary purge proves the canary absent from monitor stores by day 30.
7. **REQ-X1d-07 (SHOULD)** Redaction in stored job outputs is defined per basis:
   - takedown removes quotes and citations;
   - erasure also hides derived fields whose only support is the erased source.

   *Acceptance:* paraphrase and derived-field fixtures under both bases.
8. **REQ-X1d-08 (SHOULD)** A value-correction intake exists (CT to be assigned). Its outcomes are limited to a `RecrawlRequest` of the named sources and an F4 review item. *Acceptance:* an owner report on an unchanged page produces one recrawl and one review item, and no statement version is written without new evidence.
9. **REQ-X1d-09 (SHOULD)** Monitor re-delivery under `redeliverMaterialUpdates` keys on a content-key change that passes the story-novelty check, not on D3's material class. *Acceptance:* a cosmetic correction fixture is re-delivered with the option on, and never with it off.
10. **REQ-X1d-10 (SHOULD)** Find Similar with a suppressed seed returns a request-level `SOURCE_NOT_AVAILABLE` and never reads the seed's stored vector. *Acceptance:* the response-shape diff matches an unreachable seed.
11. **REQ-X1d-11 (MUST)** Both walks run as end-to-end golden tests in X4's harness, with per-lane timings asserted against §1.3 and §2.2 B4. *Acceptance:* the harness reports each lane's start and end events for one correction and one takedown.

## Register deltas

### Sources
- None external. This walk is composition over program notes and registers, which are listed in the header.

### Claims (load-bearing; E5; component; 2026-11-30; status)
- cl-x1d-1 · A cosmetic correction reaches the KE only if F2's block gate, not D3's material class, governs F2's input · E5 · KE construction · UNVERIFIED (depends on G-2's resolution) · `23_D3` REQ-D3-05; `30_F2` D6
- cl-x1d-2 · Under F4 D5 a same-source erratum yields an inferred historical interval for the erroneous value · E5 · truth · VERIFIED by reading `32_F4` D5.3–D5.4, D6.5
- cl-x1d-3 · The correction's per-surface latency is the sum of LR1 with L1c, L1i, L8–L6 and L7 respectively · E5 · e2e · PROPOSED targets · §1.3
- cl-x1d-4 · RM1 holds on every read path except KE-rendered documents, which trail by up to L10 + L7 · E5 · removal · VERIFIED by reading `14_B3` D11, `33_F5`, `28_E5` class 15
- cl-x1d-5 · A takedown lift cannot re-fetch through C1's state machine as specified · E5 · acquisition · VERIFIED by reading `15_C1` D9, `16_C2` D9

### Glossary
- **correction (walk sense):** a newer source observation, or a vendor record version, that changes an already-served value. It is distinct from a removal.
- **erratum:** a correction in which the same source retracts its own earlier assertion as wrong. It is not a change in the world.
- **lift + re-fetch:** the only way a purged page returns: a lift by suppression id, then normal acquisition and derivation.

### Contracts
- **CT-x1d-1 `CorrectionRequest`** (new; K3 intake → F4/F3 review, C2): `{request_id, channel, entity_id?, slot?, urls[], evidence_refs, requester_ref (sealed)}`. Outcomes are `RecrawlRequest`s and review items only (G-1).
- **CT-x1d-2 citation index** (new; owner I4 → E5 closure, K3 D12): `(doc_key | entity_id) → (team, job_id, item_id)` with a watermark (G-8).
- **CT-086 `RecrawlRequest`:** add a lift reason with a deadline (G-10).
- **CT-078 URL registry:** add a `lifted` transition out of `suppressed` (G-10).
- **CT-161 copy-class registry:** add I3 novelty memory (G-9).
- **CT-191 truth policy:** add `rule = correction` (G-3).
- **CT-068 FC-1:** state the `withdraw` emitter (G-11).

### Invariants (proposed)
- **INV-x1d-a:** a KE-rendered document never serves a citation, or a value whose supports are all suppressed, beyond RM1 (refines INV-4; G-6).
- **INV-x1d-b:** an erratum never manufactures history. A value its own source retracted as wrong gets no inferred valid interval from that source (refines INV-91; G-3).
- **INV-x1d-c:** a lifted suppression restores reachability. Its URL re-enters the frontier within the basis' lift deadline (G-10).

### Conflicts
- cf-x1d-1 · `23_D3` REQ-D3-05 and `30_F2` N2 vs `30_F2` D1/D6 (claim cascade on material only vs the block gate) · proposed: the block gate governs (G-2).
- cf-x1d-2 · `15_C1` D9 (absorbing `suppressed`) vs `54_K3` D2/D3 and `28_E5` D11 (lift + re-fetch) · proposed: add a `lifted` transition (G-10).

### Open questions
- oq-x1d-1 · G-1 value-correction intake (q-candidate 1).
- oq-x1d-2 · G-3 erratum semantics.
- oq-x1d-3 · G-4 group vote.
- oq-x1d-4 · G-5 re-delivery key.
- oq-x1d-5 · G-6 mechanism.
- oq-x1d-6 · G-7 redaction scope (q-candidate 2).
- oq-x1d-7 · G-8 citation index owner.
- oq-x1d-8 · G-9 novelty-memory copy class.
- oq-x1d-9 · G-11 withdraw emitter.
- oq-x1d-10 · G-12 Find Similar seed.
- oq-x1d-11 · G-13 warm-tier lane.

### Risks
- rk-x1d-1 · Corrections fixed in Search but never in the KE (G-2) · likelihood high if unresolved / impact high (served facts) · owner F2.
- rk-x1d-2 · Errata become recorded history (G-3) · medium / medium · owner F4.
- rk-x1d-3 · Takedown leakage through entity pages (G-6) · medium / high (legal) · owner F5/H5.

### Design inputs (worksheet, via REQ-B2-02/16)
- di-x1d-1 · Under REQ-X1d-01, F2's gate input rises by up to 2.31×10⁹ cosmetic records/day (+61% on N2), CPU-only block-hash comparisons; model work changes only by the share of cosmetic refreshes that touch a claim block. That share is unmeasured, so v0 should measure it.
- di-x1d-2 · Correction-intake review load, a parameter like `54_K3` N5 (hypothetical; unpriced).
