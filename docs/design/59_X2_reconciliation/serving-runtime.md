# 59_X2 — Cluster `serving-runtime`: the Search and Contents request runtime (routing, caching, fusion, ranking and hydration)

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X2, cluster 6 of 9 (`serving-runtime`, `docs/research/_meta/X2_plan.md` §3.6)
**Researched:** 2026-11-30
**Author:** X2 cluster worker (Opus 5.5, fresh context; common brief v3)
**Depends on notes:** read through the syntheses and registers first, then only the sections named here.
- **Syntheses:** `Y2` §4.1, §4.3, §6.2, §8, §10 C; `Y4` §9.3 N6; `Y7` §9.3; `Y8` §9; `Y9` §9.
- **B-stream:** `11_B1` D3, D9, D15 and §4.1; `12_B4` D10 and REQ-B4-15; `14_B3` D4.
- **D and E streams:** `21_D1` D1, OQ-D1-4 and OQ-D1-6; `22_D2` D4–D6, OQ-D2-1 and OQ-D2-2; `23_D3` §7.4 (D6), D10, OQ-D3-3 and OQ-D3-6; `24_E1` D7; `26_E3` verdict and numbers.
- **G stream:** `35_G1` (analyser, D5, D9); `39_G5` §6.2, §6.5, D6, the manifest, OQ-G5-3 and OQ-G5-4.
- **H stream:** `40_H1` §4–§5, D1–D11, open questions and REQs; `41_H2` §5, DD3, DD5, D3, D6–D9, open questions and REQs; `42_H3` §5, D4–D13 and REQs; `43_H4` F2, §1.3, D2, D3, D7–D11, open questions and REQs; `44_H5` §2, §6.2, §6.8, §6.12, D1–D6, D8, D11, D12, open questions and REQs.
- **I stream:** `45_I4` D9; `46_I1` F8, D7 and D11; `49_I5` §2, §6.1–§6.3, D3–D11, open questions and REQs.
- **K, F and X1:** `52_K1` D14, the rerank row and OQ-K1-4; `53_K2` §5.7 and OQ-K2-4; `33_F5` header; `58_X1` §3.5, §4 and X1-G-27; `X1e` gap rows.
- **Published X2 ADRs read for agreement:** ADR-013, ADR-016, ADR-027, ADR-028, ADR-056, ADR-064.
- **Registers (rows for every item, CT and INV of this cluster) and ledger §Q:** Q-7, Q-25, Q-26, Q-37, Q-38, Q-39, Q-41.

**Confidence overall:** high for the dispositions. Every item has a note-level recommendation, and the ADRs pick among them with stated reasons. Medium for three G2-dependent defaults (snippet policy, version policy, licence posture) and for the fidelity defaults awaiting Q-12 probes.
**Evidence class:** E5 (our analysis over notes and registers; no new external facts).
**Retrieved:** registers and notes read 2026-11-30T06:12Z–06:42Z; published ADRs read 2026-11-30T06:43Z.

## Verdict

1. **All 60 items are disposed of, and CF-123 is closed.**
   - 52 are resolved by this cluster's eight ADRs (ADR-032…ADR-039).
   - 2 were already resolved by a note decision (OQ-243 by `41_H2` REQ-H2-11; OQ-258 by `11_B1` and `44_H5` D5).
   - 1 is deferred to the disclosure crosswalk (Appendix F) because it cannot change the build (OQ-255).
   - 5 go to the operator at G2 with working defaults recorded in ADRs: CF-125, OQ-256, OQ-294, OQ-295, OQ-300.
2. **HLD v1's read path is redrawn**: S0 → cache → bind → classify → plan, and the tier is fixed by `type`. Every other read-path change is an amendment inside existing boxes. The shape is unchanged (Q-21).
3. **The cross-cluster seams hold.**
   - ADR-034's binding predicate is the general case of ADR-016's transition rule: per-(R, M) binding, Rule T with surge replicas, and the degraded fallback only by approval. The two ADRs are ratified together.
   - ADR-033's cache key carries M, as ADR-016 asks.
   - ADR-035 confirms ADR-013's T0 + T1 score-completion default and ratifies ADR-027's INV-116 text.
   - ADR-034 leaves the EU replica count to ADR-056.
   - INV-15's new text waits for `ke-boundary`'s concurrence.
4. **No item contradicts a ruled HD or §Q**, so there is no Q-25 interrupt.

## 1. Disposition table

Decision codes:
- (a) resolved by one of this cluster's ADRs;
- (b) already resolved by a note decision or a §Q ruling;
- (c) deferred to a named spec Part (it cannot change the build);
- (d) needs the operator at G2 (the recommended default is recorded in the ADR).

Disposition vocabulary per the X2 plan §0. "+ probe" marks a default that stands until a Q-12 fidelity probe contradicts it (§7).

| # | Item | Alias | Decision | Disposition | ADR / citation | Ruling (one line) |
|---|---|---|---|---|---|---|
| 1 | Y8-X2 | — | (a) | amend HLD v1 §4.3 | ADR-032 item 1 | R1–R3 become S0 → cache → bind → classify → plan; CT-061 is produced after binding |
| 2 | Y8-X1 | — | (a) | amend HLD v1 §8 | ADR-032 item 2 | `type` fixes the tier; `recommendedTier` is advisory; no cross-tier escalation; `RESULTS_NOT_EXHAUSTIVE` / `LOCATION_UNRESOLVED` disclose mismatches |
| 3 | Y9-X8 | — | (a) | amend HLD v1 §4.1 | ADR-032 item 3 | the "deep-lite / deep loops" label moves from I2 to H2/H4 |
| 4 | Y7-X13 | — | (a) | adopt `39_G5` §6.5 | ADR-032 item 4 | a tier hint adds a tier in parallel, never removes one (INV-21) |
| 5 | Y8-X9 | — | (a) | amend HLD v1 §8 baseline; CT-062 | ADR-032 item 5 | fresh-lane segments are L0 segments of R in every base view; generator kind `fresh` → `fresh_window` (an optional filter-variant heap) |
| 6 | Y8-X10 | — | (a) | — | ADR-032 item 6 | an explicit publication-date filter is hard; an inferred window is a soft publication-clock prior |
| 7 | CF-136 | Y9-X10 | (a) | amend REQ-H4-01 | ADR-032 item 7 | Answer's stage set follows its alias's tier (`fast` → lite … `research` → deep); no LLM ranking on lite or auto |
| 8 | Y9-X10 | CF-136 | (a) | as #7 | ADR-032 item 7 | as #7 |
| 9 | OQ-238 | — | (a) | adopt `40_H1` D1 option c | ADR-032 item 8 | `router_release_id` in the manifest (CT-066); no read-set field; CT-075 echoes it |
| 10 | CF-124 | — | (a) | amend `11_B1` D9 | ADR-033 item 2 | `tenant_id` in the key (no wire change); ZDR bypasses by default |
| 11 | CF-125 | — | **(d)** | record working default; amend REQ-B4-15 and HLD v1 §8 D10 | ADR-033 item 5 | default: no semantic answer cache; C1 opt-in candidate reuse (same session, (R, M) and `FilterSpec`; not QC-02/07/08) |
| 12 | CF-126 | — | (a) | DI delta → ADR-054; HLD v2 serving line | ADR-033 item 3 | TTL cap 600 s (effective 60–120 s), hit rate 0.05 (DI-319, DI-320); +≈ 148 exec/s mean |
| 13 | CF-127 | OQ-240 | (a) | adopt strict R; reference-product comparison only | ADR-033 item 4 | bounded-staleness hits not adopted (they would amend RM-F); the reference's cache lifetime is undocumented (Q-51; ADR-081) |
| 14 | OQ-240 | CF-127 | (a) | as #13 | ADR-033 item 4 | as #13 |
| 15 | Y8-X8 | — | (a) | adopt one key | ADR-033 item 1 | one key: H1's S0 projection + `FilterSpec` + H2's scope fields + (R, M); the deny epoch never in it |
| 16 | CF-135 | Y9-X9 | (a) | adopt `45_I4` D9 for gateway caches, `46_I1` D11 for H2 | ADR-033 item 6 | prompt-keyed gateway caches: none at C0 (prefix/KV within tenant only); H2 request-level cache for non-ZDR generated outputs, deny-checked at hit |
| 17 | Y9-X9 | CF-135 | (a) | as #16 | ADR-033 item 6 | as #16 |
| 18 | CF-178 | Y7-X21 | (a) | amend `14_B3` D4 | ADR-034 item 1 | B3's Search row becomes the replica-set binding rule over the serving directory, per bindable view |
| 19 | Y7-X21 | CF-178 | (a) | as #18 | ADR-034 item 1 | as #18 |
| 20 | OQ-346 | — | (a) | adopt `39_G5` D6's recommendation with disclosure | ADR-034 item 3 | below h_min: bind at h = n_healthy (≥ 1), no hedge target, disclosed internally and in the token; wire disclosure through `PARTIAL_RESULTS` effects |
| 21 | Y8-X6 | — | (a) | amend `41_H2` D3; DI delta → ADR-054 | ADR-034 items 2, 4 | h_min per region (primary 2, EU 2) with a health clamp; EU N−1 never stalls binding; EU replica count per ADR-056; K2 adds the EU N−1 load figure |
| 22 | CF-128 | — | (a) | adopt H3's order; amend `23_D3` D6 | ADR-035 item 3 | collapse after eligibility, before rank assignment; D3's representative rule is the tie-break |
| 23 | CF-129 | — | (a) | adopt; redraw `41_H2` §5.2 | ADR-035 items 1–2 | hard filter and deny are sub-steps of the `Fuse` composite, before any rank or cut |
| 24 | CF-130 | Y8-X4 (facet) | (a) | adopt `43_H4` D10 | ADR-035 item 4 | H4 verifies band-1 containment at pair construction |
| 25 | Y8-X4 | CF-130 (facet) | (a) | recast REQ-H5-17; one emitter | ADR-035 item 4 | H5's check is an assertion; H4 raises `band1_relaxed`, and `Serialize` emits one `RESTRICTIONS_RELAXED` |
| 26 | OQ-121 | (OQ-027) | (a) + probe | adopt `23_D3` D6 | ADR-035 item 5 | collapse syndicated near-duplicates by default; filter before collapse; indexed secondaries |
| 27 | OQ-247 | — | (a) + probe | adopt `42_H3` D7 | ADR-035 item 6 | soft window cap ⌈W/4⌉ per site on; display `SiteCrowd` off in `compat`; collapse on |
| 28 | OQ-248 | — | (a) | adopt `42_H3` D10 | ADR-035 item 7 | Find Similar excludes the source and its near-duplicate cluster (compatible; ranking is not contract) |
| 29 | OQ-124 | — | (a) | amend B1 scope (`extended`, C1) | ADR-035 item 5 | `results[].alternates[{id, url}]` ≤ 5, `extended` only, post-deny, never naming suppressed members |
| 30 | Y8-X3 | — | (a) | amend `43_H4` D3/CT-233/CT-234, `44_H5` D3 | ADR-036 items 1–4 | 256 positions (48 + 32 + 176) in both roles; CT-239 `rr-light` is the single window source; window ids by unit range; the memo stores raw logits |
| 31 | Y8-X5 | OQ-362 | (a) | adopt `52_K1` OQ-K1-4 | ADR-036 item 5 | one gate per (model, language) with rerank (query language) and highlight (document language) sub-slices; `highlight` may bind `light_ml` |
| 32 | OQ-362 | Y8-X5 | (a) | as #31 | ADR-036 item 5 | as #31 |
| 33 | CF-131 | OQ-251 | (a) | adopt `43_H4` D11; amend `41_H2` §5.4 and REQ-H2-24; DI-337 → ADR-054; pools → ADR-019 | ADR-036 item 6 | pool-then-rerank; heavy ≈ 171 → 141 primary, 30 → 25 EU; `eu_deep` stays 15 (fan-out dominated), K4 recalibrates |
| 34 | OQ-251 | CF-131 | (a) | as #33 | ADR-036 item 6 | as #33 |
| 35 | OQ-255 | — | **(c)** | deferred to App. F (reference-product comparison only) | ADR-036 item 8 | Exa's reranking post is INACCESSIBLE; internals are first-principles (Q-21), so there is no build dependency; re-read when reachable |
| 36 | Y8-X12 | — | (a) | DI delta → ADR-054; GPU → ADR-019 | ADR-036 item 7 | W = max(d_L + 2, ⌈1.1·d_L⌉) with d_L = max(d_class, `numResults`); new `num_results_mix`; reads and light pairs ≈ W |
| 37 | CF-132 | — | (a) | amend `24_E1` D7; DI delta → ADR-054 | ADR-037 item 1 | one-GET serving record = D1 IR + units + display metadata + extras; renderings per request |
| 38 | Y8-X11 | — | (a) | amend `41_H2` §5.4 and CT-224; DI delta (excerpt SLO) | ADR-037 item 2 | lexical highlights before omission; result-set SLO and a new excerpt SLO counted separately |
| 39 | OQ-256 | — | **(d)** | record working default | ADR-037 item 3 | default `honour` in query-dependent excerpts; `record_only` for Contents `text` |
| 40 | OQ-257 | — | (a) + probe | adopt `44_H5` D4 | ADR-037 item 5 | score order per result (document order in `extended`); query-less lead highlights |
| 41 | OQ-258 | (CF-008) | **(b)** | close against `11_B1` (CF-008 resolved) and `44_H5` D5 | ADR-037 item 4 records it | C1 behind the beta token; shared-budget allocator; LC sub-pool 0 unless REQ-H5-13 passes |
| 42 | CF-138 | — | (a) | amend CT-242 policy enum | ADR-037 item 6 | `rank` by default; `temporal` for QC-07 once K1's A/B wins (REQ-I1-32); `code@v` for I5 |
| 43 | OQ-105 | — | (a) + probe | amend `21_D1` OQ-D1-4 assumption | ADR-037 item 7 | collapsed UI: not in `compact`, in `standard`/`full`; non-revealable hidden text in no verbosity and no units (INV-125) |
| 44 | OQ-107 | — | (a) | record non-goal (C0–C1) | ADR-037 item 8 | no customer-supplied selectors; an `extended` C2 candidate on demand |
| 45 | OQ-345 | — | (a) | amend `14_B3` D7 | ADR-037 item 9 | age test on `t_seen = max(t_fetch, t_verified)` at R; `extended` `observedAt` = `t_seen` |
| 46 | Y4-N6 | — | (a) | amend INV-20, INV-109; INV-15 with `ke-boundary` | ADR-038 item 1 | unknown never satisfies an explicit filter; an inferred default never excludes unknown |
| 47 | CF-073 | OQ-111 | (a) | ratify `22_D2` D5 | ADR-038 item 1 | `und` and `zxx` pass the query-language filter (a recall-preserving compatible delta) |
| 48 | OQ-111 | CF-073 | (a) | as #47 | ADR-038 item 1 | as #47 |
| 49 | CF-122 | OQ-234 | (a) | adopt `40_H1` D5; relabel `11_B1` §4.1 "compatible" | ADR-038 item 2 | conditional filter (τ_lang 0.9, ≥ 3 alphabetic tokens, not language-neutral); τ = 0 gives literal behaviour |
| 50 | OQ-234 | CF-122 | (a) + probe | as #49 | ADR-038 item 2 | as #49 |
| 51 | OQ-110 | — | (a) + probe | adopt `22_D2` D4 | ADR-038 items 1, 3 | undated documents excluded from date filters; the labelled discovery estimate satisfies |
| 52 | OQ-243 | — | **(b)** | close against `41_H2` D6 / REQ-H2-11 | ADR-038 item 4 folds it into B1 | reasons and `retryable` in both profiles on Search; numeric coverage `extended` only |
| 53 | Y8-X7 | — | (a) + probe | record declared divergence | ADR-038 item 5 | `type: neural` → `auto`, no `score`; no INV-117/INV-120 exception |
| 54 | OQ-371 | — | (a) | amend CT-048 | ADR-038 item 6 | `INDEX_FROZEN{since, region}` is a notice (Search both profiles; Contents `extended`), not token-only |
| 55 | Y8-X14 | — | (a) | reconcile each assumed interface | ADR-038 item 7 | CT-220 → CT-319 (ADR-013); G1 accepted; G5 views → ADR-014/ADR-054; E3 roles → ADR-018/ADR-019; F5 join accepted; K1 hooks discharged |
| 56 | OQ-294 | — | **(d)** | record working default | ADR-039 item 1 | Search best-effort only at C1; `strict` internal (I1/I2); an `extended` hint is a C2 candidate |
| 57 | OQ-295 | — | **(d)** | record working default | ADR-039 item 2 | `none_detected` repositories get the same posture as public pages; repository source gated to C2 under a licence ruling |
| 58 | OQ-300 | — | **(d)** | record working default | ADR-039 item 3 | dedicated example index at C2, gated by S-QC09's example-recall gate |
| 59 | OQ-301 | — | (a) | amend `23_D3` (DI-396) | ADR-039 item 4 | disjoint version intervals (confidence ≥ medium) split clusters; `unknown` never splits |
| 60 | Y9-X20 | — | (a) | confirm owners | ADR-039 item 5 | G1, H4 and H5 accept; D3 placed by ADR-039; G4 and G5 requirements stand |
| — | CF-123 | — | (b), ratified and closed (not counted) | close against Y2 C4 (Q-38) and `40_H1` D2 | ADR-033 item 1 | the deny epoch is never part of a cache key |

**Counts:** (a) 52, (b) 2, (c) 1, (d) 5, for 60 items in total. Alias pairs: CF-136/Y9-X10, CF-135/Y9-X9, CF-178/Y7-X21, CF-127/OQ-240, CF-131/OQ-251, Y8-X5/OQ-362, CF-073/OQ-111, CF-122/OQ-234, plus the facet pair CF-130/Y8-X4. That leaves 51 distinct issues.

## 2. ADRs written

| ADR | Title (short) | Items | Status | File |
|---|---|---|---|---|
| ADR-032 | Request pipeline and routing (HLD v1 §8 → v2) | 9 | Proposed | `docs/adr/ADR-032-request-pipeline-and-routing.md` |
| ADR-033 | Result and generative caching | 8 (+ CF-123 closed) | Proposed; item 5 is a G2 default | `docs/adr/ADR-033-result-and-generative-caching.md` |
| ADR-034 | Read-set binding text and h_min per region | 4 | Proposed; ratified with ADR-016 | `docs/adr/ADR-034-read-set-binding-and-h-min-per-region.md` |
| ADR-035 | Candidate pipeline order | 8 | Proposed | `docs/adr/ADR-035-candidate-pipeline-order.md` |
| ADR-036 | Rerank ↔ highlight geometry and scorer roles | 7 | Proposed | `docs/adr/ADR-036-rerank-highlight-geometry-and-scorer-roles.md` |
| ADR-037 | Hydration and excerpt policy | 9 | Proposed; item 3 is a G2 default | `docs/adr/ADR-037-hydration-and-excerpt-policy.md` |
| ADR-038 | Filter semantics and wire disclosures | 10 | Proposed; INV-15 text pending `ke-boundary` | `docs/adr/ADR-038-filter-semantics-and-wire-disclosures.md` |
| ADR-039 | Code-context surface (I5) | 5 | Proposed; items 1–3 are G2 defaults | `docs/adr/ADR-039-code-context-surface.md` |

**Additional ADRs needed:** none. Every topic in this cluster's items is decided by ADR-032…ADR-039. The cross-plane consequences are hand-offs to ADRs that already exist or are reserved (§6), not new topics.

## 3. HLD v2 redraw (input for the consolidator)

### 3.1 §4.3 (1) Read path, hops R1–R9

R1–R3 are replaced, and R4–R9 keep their numbers with the amendments shown. ADR-032 item 1 is the normative text.

| Hop | From → to | Contract | What crosses, and the guarantee |
|---|---|---|---|
| R1 | client → gateway (J1) → H2 `admit()` | CT-027…CT-030; CT-226 | request id and ingress time; tenant bucket; queue ≤ `max_queue_ms`; execution-unit admission (503 before work); region and compliance profile (INV-10) |
| R2 | gateway → H1 S0 → H2 result cache | CT-316; ADR-033 key | S0 is model-free and release-independent (NFKC, whitespace, quotes, operator parse; case and tokens kept). The key evaluates (R, M) from the serving directory. A hit is filtered against the current deny set and responds with no H1 model work. A miss joins or creates an in-flight execution |
| R3a | H2 bind | CT-065, CT-327 | `{region, R, K_R, E_min, M}` by ADR-034's rule (h_min per region; health clamp; per-(R, M) during cutovers, ADR-016). The token is minted |
| R3b | H1 classify + route | CT-061, CT-218 | S1 → S2 → S3 (the query embedding is the only model call on lite/auto) → S4 on deep tiers only. CT-061 is produced after binding |
| R3c | H1 → H2 plan | CT-062 → CT-223 | `PlanTemplate` from the bound router release. The tier comes from `type` only, and `recommendedTier` is advisory. Hard filters are copied verbatim (INV-109) |
| R4 | H2 → web-index replicas | CT-222 | ≈ 47 shard RPCs; per-shard sub-deadlines; hedge after p95 **to a replica bindable for (R, M)**; below h_min, degraded binding with no hedge target (ADR-034); late shards fused out with `PARTIAL_RESULTS` |
| R5 | H2 → KE query engine (class-dependent) | CT-B3-03 | unchanged (`K_R`; ADR-028 owns `K = (ts, D)`) |
| R6 | deny set → candidate filter | CT-071 | at the shard before its top-k; **inside `Fuse` as eligibility, before rank assignment and any cut**; again at hydration (ADR-035) |
| R7 | H3 → H4 | CT-229 → CT-233 | `Fuse`: merge → eligibility → collapse → fuse → elect → bands → window W = max(d_L + 2, ⌈1.1·d_L⌉). Light over W (256-position pairs, CT-239 `rr-light` windows; band-1 containment by H4) → heavy 15 → blend. Deep tiers are pool-then-rerank (ADR-036) |
| R8 | H4 → H5 | CT-240 | one-GET record (IR + units + display metadata) of the indexed observation; per-request rendering; highlights by the language-gated light model or the lexical profile; lexical fallback before omission (ADR-037); entity joins at `K_R` |
| R9 | serving → client | CT-027 response; CT-065; CT-048 | read-set token; notices, including `INDEX_FROZEN` under FROZEN and `PARTIAL_RESULTS` reasons in both profiles with coverage in `extended` only (ADR-038); metering; ZDR-safe demand aggregate |

### 3.2 §8 Query class → routing summary (v2 deltas)

- **Routing rules (D3) — replacement sentence:** "Every plan keeps the baseline generators, **lexical and dense over the bound release, whose views include its fresh-lane L0 segments**, and every hard filter. A class may add generators, reweight fusion, change rerank depth within the tier's deadline, or attach verification on deep tiers; **it never changes the tier** and never drops a hard constraint. It may drop a baseline generator only after its eval slice shows no loss. Tier-routing hints only add tiers." (ADR-032 items 2, 4, 5.)
- **The routing table** keeps its columns, except that "Tier → escalation" becomes **"Requested tier → `recommendedTier` (advisory)"**. The cells read as typical tier → advice:
  - QC-01, QC-02 and QC-05: `lite` → advise `auto`;
  - QC-03, QC-04 and QC-07: `auto` → advise `deep-lite`;
  - **QC-06: any synchronous tier runs union mode with `RESULTS_NOT_EXHAUSTIVE`, and advises Websets/Agent**;
  - QC-08: `lite`/`auto`;
  - QC-09: `lite` → advise `auto`;
  - QC-10: `auto` → advise Websets when the request becomes "all";
  - QC-11: `deep-lite`/`deep` → advise Agent;
  - QC-12: `lite`;
  - QC-13: `auto`;
  - QC-14: `auto`/`lite`.
- **Amended cells:**
  - QC-07 "fresh-lane segments 200" → "`fresh_window` heap 200 (soft time prior)";
  - QC-02 rerank: "… containment verified by H4 at pair construction";
  - QC-09: "+ bounded version-match feature (I5)";
  - QC-12: "… source and its near-duplicate cluster excluded".
- **Agent-traffic serving rules (D10):** "an exact-normalised, tenant- and (R, M)-scoped result cache (no removal epoch in the key); session-scoped **candidate reuse** at C1, opt-in, never for QC-02/07/08" (ADR-033 item 5; G2 candidate CF-125).
- **Recency:** "an explicit publication-date filter is hard; an inferred window is a soft publication-clock prior" (ADR-032 item 6).
- **Language:** "the query-language result filter is conditional on language-ID confidence and query length (compatible); `und` passes" (ADR-038).

### 3.3 Other HLD v1 lines this cluster changes

- **§4.1 serving box:**
  - H1 "classify (4-stage cascade) + route, after bind";
  - H2 gains "exact-repeat result cache (tenant, R, M)" and "deep-lite / deep loops (`Expand`, with H4's loop policy)";
  - H3 "lexical ∪ dense (incl. fresh-lane L0) ∪ entity ∪ geo ∪ live ∪ version → eligibility → collapse → fusion";
  - H5 loses "exact-repeat result cache";
  - the I2 box loses "deep-lite / deep loops".
- **§6.2 serving line:** "result-cache hit ≈ 5% (`result_cache_hit`, K1 measures)", via ADR-054. The read-GPU line is restated by ADR-019 with this cluster's deltas (§6).

## 4. Single-owner interface table (51 contracts)

"Producer" names the one producer-owner. "Owner row" is the ledger row whose note defines the contract text. "Status" is the register status after X2: all stay `proposed` until G3; the column records what X2 changed.

| CT | Interface | Producer (single owner) | Consumers | Owner row | Status (X2) |
|---|---|---|---|---|---|
| CT-001 | `POST /search` (observed Exa surface) | H2 executor behind J1 | clients, I1, I2, I3 Monitors | A3 → B1 | observed surface; normative text is CT-027 |
| CT-002 | `POST /contents` (observed) | H2 Contents plan (E1 content store; C6 live fetch) | clients, I2, I3 | A3 → B1 | observed; normative text is CT-029 |
| CT-003 | Search SSE stream (observed) | I1 shared synthesis engine, via H2 `Synthesize` | clients | A3 → B1 | observed; normative text is CT-028 |
| CT-005 | `POST /findSimilar` (observed, deprecated) | H3 `SimilarPlan`, via H2 | clients | A3 → B1 | observed; normative text is CT-030 |
| CT-027 | `POST /search`, all tiers | H2 executor | clients, I1, I2, I3 | B1 | amended: tier from `type` only (ADR-032); language filter "compatible" and `neural` without score (ADR-038); `alternates[]` in `extended` C1 (ADR-035) |
| CT-028 | Search SSE stream | I1 synthesis engine | clients | B1 | confirmed (cache replays streamed text, ADR-033) |
| CT-029 | `POST /contents` | H2 Contents plan + H5 hydrate + C6 | clients, I2, I3 | B1 | amended: verbosity and collapsed UI, `t_seen`, snippet policy (ADR-037) |
| CT-030 | `POST /findSimilar` (C1) | H3 | clients | B1 | amended: source-cluster exclusion confirmed (ADR-035); refined by CT-230 |
| CT-048 | Warnings and notices registry | B1 registry; emitted by H2 `Serialize` | clients, models | B1 | amended: `INDEX_FROZEN` (ADR-038), `SNIPPET_RESTRICTED` (`extended`, ADR-037); one `RESTRICTIONS_RELAXED` per response (ADR-035) |
| CT-059 | Release header and pin | H2 (minted at bind) | clients, K1 | B1 → B3 (CT-065) | confirmed |
| CT-061 | `QueryClassification` | H1 | H2, H3, H4, K1, traces, C2/D3 aggregates | H1 (from B4) | amended: produced after binding; `recommendedTier` advisory and internal at C0 (ADR-032) |
| CT-062 | Routing policy artifact / `PlanTemplate` | H1 (inside `RouterRelease`) | H2, K1 gate | H1 (from B4) | amended: `fresh` → `fresh_window`; tier hints additive; tier never inferred (ADR-032) |
| CT-063 | Search notice codes (additions) | B1 registry (usage by H1, H4) | clients (models) | B1 (from B4) | confirmed; `RESTRICTIONS_RELAXED` for band 1 is raised by H4 and emitted once (ADR-035) |
| CT-065 | Read-set token | H2 (minted at bind) | clients, K1, I4 jobs | B3 | amended: binding text (ADR-034); names `M` (ADR-016, ADR-034 C3); records degraded binding; `K = (ts, D)` per ADR-028 |
| CT-218 | `RouterRelease` | H1 build; published as a manifest handle by G5 | G5 manifest → replicas; CT-075 echo | H1 | confirmed as a manifest handle, not a read-set field (ADR-032); space-keying per ADR-018 |
| CT-219 | `QueryInterpretation` | H1 (deep tiers) | H4 `Expand`, I2 planner, I3 preview | H1 | confirmed |
| CT-221 | `ExecContext` | H2 | G5, F5, E3, E1, C6, live stores, version index, I4 entry (CT-272) | H2 | confirmed |
| CT-222 | Shard query RPC | H2 (interface owner); G5 implements | G5 | H2 | confirmed: hedges only to replicas bindable for (R, M); `RELEASE_NOT_LOADED` never re-binds (ADR-034); multi-heap per `35_G1` D5 |
| CT-223 | Plan-template schema and operator catalogue | H2 | H1, K1 | H2 | amended: `HardFilter`, `DenyFilter` and `Collapse` are sub-steps of the `Fuse` composite (ADR-035); `Expand` is pool-then-rerank (ADR-036) |
| CT-224 | `PARTIAL_RESULTS` details | H2 | clients | H2 | amended: `highlights_fallback:lexical`; two SLO classes (ADR-037); coverage `extended` only (ADR-038) |
| CT-225 | Node span schema | H2 | K2, K1 | H2 | amended: `binding_degraded{group, h}` (ADR-034); `Fuse` sub-step spans (ADR-035) |
| CT-226 | Admission signal and `admit()` | H2 | J1 | H2 | confirmed (`eu_deep` 15 kept pending K4, ADR-036) |
| CT-227 | `CandidateList` | H3 (definition; every generator adapter implements it) | H3 | H3 | confirmed; `fresh_window` is a filter-variant heap (ADR-032) |
| CT-228 | `FusionPolicy` | H3 (definition; authored by H1 in `RouterRelease`) | H3, K1 | H3 | confirmed; space-keying per ADR-018 |
| CT-229 | `FusedCandidateList` | H3 | H4, H5, H2 | H3 | amended: eligibility and collapse order (ADR-035); W formula (ADR-036) |
| CT-230 | `SimilarPlan` | H3 | H2, H1 | H3 | confirmed: source-cluster exclusion (ADR-035) |
| CT-231 | Fusion explain record | H3 | H2 replay, K1 | H3 | confirmed |
| CT-232 | `RerankPolicy` | H4 (definition, in `RouterRelease`) | H1, H2, K1 | H4 | amended: one language gate per (model, language) with two sub-slices (ADR-036) |
| CT-233 | `RankedList` | H4 | H5, H2, I1, I2 | H4 | amended: `light_window_id` by unit range; k + 5; raw-logit memo (ADR-036); `band1_relaxed` (ADR-035) |
| CT-234 | Rerank pair profile | H4 | E3 (CT-016 `score`) | H4 | amended: 256 positions = 48 + 32 + 176 in both roles; shared heavy prefix (ADR-036) |
| CT-235 | `ExpandDecision` | H4 | H2 `Expand` | H4 | amended: pool-then-rerank, ≤ 1 / ≤ 3 rounds (ADR-036) |
| CT-236 | `LlmSelect` | H4 | I4 gateway; offered to I2, I3 | H4 | confirmed: deep tiers only, including Answer `pro`/`research` by alias (ADR-032) |
| CT-237 | Rank explain record | H4 | H2 replay, K1 | H4 | confirmed |
| CT-238 | `PassageUnits` (`passages` column) | H5 (definition); E2 executes | H5, G2, H4, F2, I1, K1 | H5 | amended: `collapsed` flag; no units for hidden text (ADR-037) |
| CT-239 | `WindowPlan` library and profiles | H5 | H4, G2, H5 | H5 | amended: the single window source for H4's light stage (ADR-036) |
| CT-240 | `HydrateRequest` / `HydratedResult` | H5 | H2/H4 → H5 → `Serialize` | H5 | amended: one-GET serving record (ADR-037); containment re-check is an assertion (ADR-035) |
| CT-241 | `HighlightSpec` / `HighlightSet` | H5 | serialiser, CT-242 | H5 | amended: language-gated model per result; score order (ADR-036, ADR-037) |
| CT-242 | `ContextPack` + `resolve()` | H5 | I1, I2, I3, I5, synthesis engine, `contents.context` | H5 | amended: `policy ∈ rank \| temporal \| code@v` (ADR-037); KE statement item kind (ADR-027) |
| CT-243 | Summary call profile on CT-270 | H5 | I4 | H5 | confirmed; snippet policy applies (ADR-037) |
| CT-244 | Result provenance block (`extended`) | H5 | clients, K1, I1 | H5 | amended: `observedAt = t_seen`; `highlight_model` may be `lexical`; licence flag (ADR-037, ADR-039) |
| CT-245 | Impression feed | H5 | C2 | H5 | confirmed |
| CT-278 | `CodeFacets` | I5 (definition); E2 executes | G4, H4, H5, H1, K1, **D3** | I5 | amended: D3 consumes the version interval as a cluster-splitting key (ADR-039) |
| CT-279 | `ExampleUnits` | I5 (definition); E2 executes | H5, C2 example index, K1 | I5 | confirmed; dedicated index at C2 (ADR-039) |
| CT-280 | `PackageCatalogue@gen` | I5 (definition); built from the KE FC-4 projection; G5 publishes the component | H1, H4, H5, I5, K1 | I5 | confirmed (placed by seam: G5 manifest component) |
| CT-281 | `CodeIntent` (a facet of CT-061) | H1 | H3, H4, H5, I1, I2 | I5 (definition) | amended: `strict` only from internal callers at C1 (ADR-039) |
| CT-282 | Policy `code@v` | I5 | H5 (CT-242 `policy@v`) | I5 | confirmed |
| CT-283 | `ReleaseEvent` → `RecrawlRequest` | F2 registry adapter (I5 mapping) | C2 | I5 | confirmed |
| CT-284 | S-QC09 suite | I5 | K1 | I5 | confirmed; gates the C2 example index (ADR-039) |
| CT-285 | Code-context recipe and SDK helper | I5 | J2 | I5 | confirmed |
| CT-286 | `package_demand` aggregate | H1 (QC-09 intents, through the CT-018 aggregate path) | C2, D3, K1 | I5 | confirmed; single producer H1 (the register's "H1 / H5" resolved to H1) |
| CT-316 | `FilterSpec` | H1 (S1 builds it from explicit fields) | all generators, H5, H2 cache, K1 | G4 (schema and compiler) | confirmed: request-only, part of the cache key (ADR-033); placed by seam (H1/H2 producer, shard compiler consumer) |

## 5. Invariant table (26)

"Holds end to end" means against the 58_X1 §4 per-walk table and this cluster's ADRs. **yes** = held on the walks or by construction; **yes with ADR** = holds once the named ADRs land; **no** = does not hold. No invariant of this cluster is "no". Each is proposed for ratification from `candidate` to `proposed (X2-confirmed)` with the text noted.

| INV | Short name | Holds end to end | Evidence |
|---|---|---|---|
| INV-8 | Fail loud, never silently degrade | yes with ADR | Walks b and d held; a, c and e at risk through X1-G-42 (ADR-030), X1-G-23 (ADR-043) and X1-G-57 (ADR-018). This cluster: no silent tier change (ADR-032), no re-bind and disclosed degraded binding (ADR-034), one `RESTRICTIONS_RELAXED` emitter (ADR-035), the `highlights_fallback:lexical` reason (ADR-037), `INDEX_FROZEN` (ADR-038) |
| INV-11 | One read set per request | yes with ADR | Walks a and c held; b at risk (X1-G-09 → ADR-026, X1-G-11 → ADR-027); d (CF-165 → ADR-015); e (X1-G-27, -28 → ADR-016; X1-G-31 → ADR-018). This cluster: the binding predicate per region and per (R, M) (ADR-034), a hit is a read of one (R, M) (ADR-033), the router release in R (ADR-032), the same window, model and observation for memo reuse (ADR-036), `t_verified` from R's overlay (ADR-037) |
| INV-20 | Inference never relaxes a hard constraint | yes with ADR | Walk a held; b at risk (X1-G-10 → ADR-027). Text amended with the unknown rule and the declared language-filter exception (ADR-038); hard filters inside `Fuse` before rank (ADR-035); tier from `type` only (ADR-032) |
| INV-21 | Additive routing | yes with ADR | Walk a held; b at risk (X1-G-10 → ADR-027). Tier hints only add tiers; `fresh_window` is additive (ADR-032); reserved baseline slots (`42_H3` D4). Ratify |
| INV-50 | Filter before collapse | yes with ADR | Walk a held. Refined to "filter before collapse, collapse before rank assignment" (ADR-035) |
| INV-107 | Routing determinism | yes with ADR | Walk a held. The plan is a pure function of a request bound to one read set, with the router release in R (ADR-032). ε-exploration only under `eval_exploration` (ADR-064); shadow-only otherwise. Ratify |
| INV-109 | Hard constraints from the request only | yes with ADR | Walk a held. Text amended with the one declared exception, the gated query-language filter (ADR-038). CT-219 cannot express filters |
| INV-110 | Deadline safety | yes | Walk a held. The deep stop rule (remaining < p95(one iteration) + reserve) is kept under pool-then-rerank (ADR-036); stage caps unchanged |
| INV-111 | Single I/O boundary | yes | Not exercised by the walks. Holds by H2 type rule 2 at template release (`41_H2` §5.3; REQ-H2-01) |
| INV-112 | Correctness nodes never degrade | yes with ADR | Walk a held. No CORRECTNESS node follows a cut (ADR-035); binding is CORRECTNESS, and the health clamp changes hedge targets, not correctness (ADR-034); degradations are declared with reasons (ADR-037) |
| INV-113 | Bounded amplification | yes | Walk a held. Degraded binding removes hedge targets, so it never adds load (ADR-034); heavy is never hedged (`43_H4` D8) |
| INV-114 | Interest-counted cancellation | yes | Not exercised by the walks (walk c's cancellation is job-level). Holds by `41_H2` D7 and REQ-H2-13 |
| INV-115 | Deterministic fusion | yes | Walk a held. Fixed `Fuse` order (ADR-035); policy in `RouterRelease` under R (ADR-032) |
| INV-116 | One result per key | yes with ADR | At risk on walk a (X1-G-07 → ADR-008) and b (X1-G-08 → ADR-027). Collapse before rank assignment; ADR-027's text ratified (ADR-035) |
| INV-117 | Fused scores are internal | yes | Walk a held. No exception needed for `type: neural` (ADR-038) |
| INV-118 | Stage monotonicity | yes | Walk a held. `LlmSelect` only removes, on deep tiers only (ADR-032 item 7) |
| INV-119 | Bounded promotion | yes | Walk a held. I5's version feature (±2) is within the per-class bounds (ADR-039) |
| INV-120 | Deterministic, internal scores | yes with ADR | Walk a held. Raw-logit memo with per-consumer quantisation (ADR-036); no `neural` exception (ADR-038) |
| INV-121 | Terminating deep loop | yes with ADR | Not exercised by the walks. Pool-then-rerank, ≤ 1 / ≤ 3 rounds, typed stops, budgets per round (ADR-036; REQ-H4-16) |
| INV-122 | Rerank reads indexed text only | yes | Walk a held. Windows come from units of the indexed observation (ADR-036); band membership ignores live replacement (ADR-035) |
| INV-123 | Verbatim unit-run excerpts | yes | Walk a held |
| INV-124 | Every excerpt has reproducing locators | yes | Walk a held. The locator offset unit (OQ-259) is D1's wording item, outside this cluster |
| INV-125 | No hidden-block text in any excerpt | yes with ADR | Not listed on walk a. Hidden vs collapsed UI is defined; hidden text gets no units and no verbosity (ADR-037) |
| INV-126 | Highlight work ≤ one L-pool batch per request | yes | Walk a held. I5's reserved code windows fit inside the 24 / 128 caps (ADR-039); language routing does not change the caps (ADR-036) |
| INV-143 | Code lines and package names verbatim | yes | Not exercised by the walks (no code walk). Holds by `49_I5` D13 and REQ-I5-14; confirmed (ADR-039) |
| INV-144 | Version attribution carries rule, clock and cut; unknown never coerced | yes with ADR | Not exercised by the walks. `strict` only from internal callers; unknown passes `strict` labelled (ADR-038 table); D3 split keeps versions apart (ADR-039) |

## 6. Cross-cluster hand-offs and agreements

| To | What | Why |
|---|---|---|
| ADR-016 (`model-migration`) | **Ratify together with ADR-034.** The shared predicate is per-(R, M) bindability, with Rule T (surge groups s(r) = max(0, 2·h_min(r) − N(r)); s = 1 primary, s = 2 EU at h_min(EU) = 2) and the degraded fallback only by approval. Conditions C1–C4 are in ADR-034 item 5 | X2 plan §4 item 4 |
| ADR-018 (`model-migration`) | `light_ml` and `highlight` roles in CT-144; heavy prefix sharing on CT-016 `score`; space-keyed `RouterRelease` exemplars and `FusionPolicy` | ADR-032 item 8; ADR-036 item 5; ADR-038 item 7 |
| ADR-019 (`model-migration`) | Read-pool deltas: heavy −30 primary / −5 EU (pool-then-rerank, DI-337); `light_ml` ≈ +3.3 mean busy (DI-339); L sub-pool ≈ +11–12 (DI-347); light pairs and content reads ×1.1 (window over-fetch); `num_results_mix` | ADR-036 items 6–7 |
| ADR-054 (`frame-capacity-cost`) | DI deltas: DI-319, DI-320 (cache); DI-337 (deep heavy pairs); DI-332 `fuse_window_factor` applied to `content_reads_per_s` and `light_pairs_per_s`; new `num_results_mix`; `h_min` per region; an EU N−1 T0 load figure (from K2); `slo_excerpt_fallback` (new); `ir_overhead_ratio`, `units_bytes_per_doc` and the `content_store_region` re-size; the HLD v2 serving line (hit ≈ 5%) | Q-41(c): one worksheet writer |
| ADR-055 (`frame-capacity-cost`) | ≈ −$175k/month from pool-then-rerank; K4 recalibrates execution-unit weights (`eu_deep`) | ADR-036 item 6 |
| ADR-056 (`frame-capacity-cost`) | EU replicas stay at 2 (lever #7 blocked). ADR-034 shows that binding never stalls under EU N−1; OQ-374's headroom question stays with K2/G5 | ADR-034 item 4 |
| ADR-064 (`frame-capacity-cost`) | INV-107 relies on `eval_exploration` being separate from `eval_logging` | ADR-032; INV table |
| `ke-boundary` (owner of INV-15) | **Concurrence needed** on ADR-038's INV-15 v2 sentence. Until then the serving side applies the rule through INV-20 v2 | the brief's instruction for ADR-038 |
| ADR-013 (`dataflow-index-publication`) | Confirmed: C1 score completion on T0 + T1 only (ADR-035 item 8); CT-220 superseded by CT-319 (ADR-038) | ADR-013 item 5 asked for confirmation |
| ADR-027 (`ke-boundary`) | INV-116 text ratified (ADR-035 item 8); the CT-242 KE item kind applied by H5 | ADR-027 asked serving-runtime to ratify |
| ADR-014 (`dataflow-index-publication`) | DI-334 and DI-340 RAM/NVMe rows (metadata views, ranking-feature view) in the T2 tally | ADR-038 item 7 |
| `agentic-shell` (B1 conventions, I1) | `46_I1` D11 key extension; REQ-H4-01's alias wording; the CT-048 additions (`INDEX_FROZEN`, `SNIPPET_RESTRICTED`) for B1's registry | ADR-032, ADR-033, ADR-037, ADR-038 |

## 7. G2 list (operator) and the Q-12 probe batch

**Operator decisions, with recommended defaults** (each recorded in a Proposed ADR; G2 is non-blocking per Q-26):

1. **CF-125 — semantic cache.** *Default:* no semantic answer cache. C1 opt-in candidate reuse within one session, (R, M) and `FilterSpec`, never for QC-02/07/08, disclosed in `extended` (ADR-033). This amends HLD v1 §8 D10, which G1 accepted.
2. **OQ-256 — publisher snippet controls.** *Default:* honour `nosnippet`, `max-snippet` and `data-nosnippet` in query-dependent excerpts (highlights, summaries, packs); `record_only` for Contents `text` (ADR-037).
3. **OQ-294 — an explicit code version policy on Search.** *Default:* none at C1; `strict` only for internal I1/I2 callers; an `extended` hint is a C2 candidate (ADR-039).
4. **OQ-295 — repositories without a licence.** *Default:* the same posture as other public pages; repository source files not indexed before C2, and then only under a licence ruling (ADR-039).
5. **OQ-300 — the dedicated code-example index.** *Default:* C2, gated by S-QC09's example-recall gate (ADR-039).

**Q-12 probe batch** (optional; read-only; ≈ $0.01 each per the notes' estimates, ≈ $0.06–0.10 in total, inside the $10 cap). Each default stands until a probe contradicts it:
- OQ-105: three verbosities on a tabbed product page;
- OQ-110: a date-filtered query whose results lack `publishedDate`;
- OQ-121 with OQ-247: a syndicated wire story, and a same-site-heavy query;
- OQ-257: highlight order, and Contents without `query`;
- Y8-X7: `type: neural` and `score`;
- OQ-234: a short, name-only query under language filtering.

## Open questions

1. **`ke-boundary` concurrence on INV-15 v2** (ADR-038 item 1). If it is declined, INV-15 keeps its KE and Websets scope, and the document-filter rule lives only in INV-20 v2.
2. **EU N−1 capacity.** K2's EU N−1 T0 load figure decides whether ADR-056's two-replica posture needs a new ADR (ADR-034 revisit trigger).
3. **`light_ml` and multilingual highlight quality per language** (OQ-252, OQ-261). These are K1's priority-1 experiments; ADR-036's routing depends on their outcomes.
4. **Excerpt SLO thresholds** (`slo_excerpt_fallback`): PROPOSED at 1% and 0.1%, which K2 calibrates on v0 traffic.
5. **§Q candidates:** the five G2 items of §7 and the probe-batch grant.

## Spec requirements emitted

The REQ ids carry the cluster suffix so that they cannot collide across the X2 clusters.

1. **REQ-X2SR-01 (MUST)** The read path runs S0 → result cache → bind → classify → plan. S0 is release-independent, and CT-061 is produced after binding. *Acceptance:* traces show zero encoder spans on hits, and a classification timestamp later than the bind timestamp.
2. **REQ-X2SR-02 (MUST)** No plan's tier profile differs from the one `type` implies. `RESULTS_NOT_EXHAUSTIVE` / `LOCATION_UNRESOLVED` disclose the two named mismatches. *Acceptance:* a plan audit over 10⁴ sampled traces.
3. **REQ-X2SR-03 (MUST)** One result-cache key (ADR-033 item 1) covers every field that can change the response, includes `tenant_id` and (R, M), and excludes the deny epoch. *Acceptance:* a key-coverage test per parameter; a remove-then-read test.
4. **REQ-X2SR-04 (MUST)** Binding uses h_min per region with the health clamp. Below h_min, the group binds at h = n_healthy with no hedge target and `binding_degraded` in the span and the token. *Acceptance:* EU N−1 and 2-of-3 primary drills never stall binding, never mix releases, and alarm.
5. **REQ-X2SR-05 (MUST)** Hard filter and deny precede rank assignment, collapse and any cut inside `Fuse`. Collapse precedes rank assignment. *Acceptance:* a property test on random lists with ineligible and duplicate members.
6. **REQ-X2SR-06 (MUST)** Band-1 containment is decided only by H4, and at most one `RESTRICTIONS_RELAXED` is emitted per response. *Acceptance:* QC-02 fixtures in which H5's assertion never fires.
7. **REQ-X2SR-07 (MUST)** Light pairs are 256 positions (48 + 32 + 176) in both roles. H4's light window comes from CT-239 `rr-light`, and window ids are unit ranges. *Acceptance:* the trace shows one score per (model, query, window) per request.
8. **REQ-X2SR-08 (MUST)** A multilingual scorer serves a role for a language only after that role's sub-slice passes K1's gate for that language. *Acceptance:* gate records per (model, language, role).
9. **REQ-X2SR-09 (MUST)** One ranged GET returns the IR, the units and the display metadata for a served `obs_id`. *Acceptance:* a hydration trace with exactly one content GET per result.
10. **REQ-X2SR-10 (SHOULD)** The excerpt SLO (`highlights_fallback:lexical`, `highlights_omitted`) is measured per region per hour, separately from the result-set partiality SLO. *Acceptance:* a K2 metric and alarm.
11. **REQ-X2SR-11 (MUST)** No explicit filter admits a document whose value for it is unknown, and the default language filter never excludes `und` or `zxx`. *Acceptance:* a K1 census (REQ-K1-05) with zero violations.
12. **REQ-X2SR-12 (MUST)** Under region state FROZEN, every Search response carries `INDEX_FROZEN{since, region}` (and every Contents response in `extended`). *Acceptance:* the K2-1 drill.
13. **REQ-X2SR-13 (MUST)** D3 never clusters two documents whose version intervals are disjoint at confidence ≥ medium. *Acceptance:* a versioned-docs fixture keeps both pages.
14. **REQ-X2SR-14 (MUST)** Search's `maxAgeHours` test uses `t_seen = max(t_fetch, t_verified)` from the bound release. *Acceptance:* a byte-identical refresh triggers no live fetch.

## Register deltas

For the coordinator to fold; this file edits no register.

- **Conflicts:**
  - Proposed resolved (ADR, Proposed): CF-073, CF-122 (ADR-038); CF-124, CF-126, CF-127, CF-135 (ADR-033); CF-128, CF-129, CF-130 (ADR-035); CF-131 (ADR-036); CF-132, CF-138 (ADR-037); CF-136 (ADR-032); CF-178 (ADR-034).
  - CF-125: "working default (ADR-033 item 5); G2".
  - CF-123: "ratified and closed (ADR-033 item 1)".
- **Open questions:**
  - Proposed answered: OQ-238 (ADR-032); OQ-240 (ADR-033); OQ-346 (ADR-034); OQ-121, OQ-124, OQ-247, OQ-248 (ADR-035); OQ-251, OQ-362 (ADR-036); OQ-105, OQ-107, OQ-257, OQ-345 (ADR-037); OQ-110, OQ-111, OQ-234, OQ-371 (ADR-038); OQ-301 (ADR-039).
  - Answered by a note: OQ-243 (`41_H2` REQ-H2-11) and OQ-258 (`11_B1`; `44_H5` D5).
  - Deferred: OQ-255 (App. F; reference-product comparison only).
  - Working default plus G2: OQ-256, OQ-294, OQ-295, OQ-300.
- **Invariants:**
  - INV-20 v2 and INV-109 v2 (ADR-038 item 1).
  - INV-15 v2 (proposed; `ke-boundary` concurrence).
  - INV-50 refined (ADR-035).
  - INV-116 text per ADR-027 (ADR-035).
  - INV-21, INV-107, INV-110…INV-126, INV-143 and INV-144 confirmed end to end, `candidate` → `proposed (X2-confirmed)` (§5).
- **Contracts:** the "Status (X2)" amendments in §4, notably:
  - CT-061 (after bind; advisory tier);
  - CT-062 (`fresh_window`);
  - CT-066 (`router_release_id`);
  - CT-065 (names `M`; degraded binding);
  - CT-223 (`Fuse` composite);
  - CT-224 (`highlights_fallback:lexical`; SLO classes);
  - CT-233 (unit-range window id; `band1_relaxed`);
  - CT-234 (256 positions);
  - CT-242 (policy enum);
  - CT-048 (`INDEX_FROZEN`, `SNIPPET_RESTRICTED`);
  - CT-278 (D3 consumer);
  - CT-220 marked superseded by CT-319.
- **Design inputs (to ADR-054):** DI-319, DI-320, DI-332 (applied to reads and light pairs), DI-337, DI-339, DI-347; new rows `num_results_mix`, `h_min` per region, `eu_t0_load_n_minus_1`, `slo_excerpt_fallback`, `units_bytes_per_doc` (with `ir_overhead_ratio`); DI-396 and DI-397 accepted.
- **Glossary:** *fresh-lane segments* (L0 segments of R in every base view); *`fresh_window`* (an optional time-prior filter-variant heap); *bindable replica*; *h_target* / *degraded binding*; *`t_seen`*; *collapsed UI* vs *hidden text*; *excerpt SLO*.
- **Risks:**
  - 176-token light windows may lose paraphrased answers (guarded by REQ-H4-19).
  - EU N−1 saturation on the surviving replica (K2 measures).
  - Collapse by default may diverge from Exa (the OQ-027 probe).
