# 31_F3 — Entity resolution at scale: subject linkage and reference linking, blocking, a scoring cascade, clustering without transitive trust, reversible identity decisions, stable ids, incremental and bulk ER, and human review hooks

**Stream:** F
**Ledger rows covered:** F3. Discharges what upstream rows hand to F3: 29_F1 §3.4 and CT-F1-4 ("F3 owns the content" of memberships and resolution decisions), D6 ("F3 mints ids"; "a true conflation is an F3 split"); 30_F2 OQ-F2-3 (the alias dictionary contract and page-subject blocking-key ranking); 22_D2 OQ-D2-5 (CT-D2-05, produced here); 14_B3 D8 step 2 ("the mechanism is F3's and F5's"), D12 (ER decisions are conditional transactions), the identity table ("F3 owns entity minting"); 11_B1 §4.6 ("I3 and F3 own" item identity) and D13; GAP-L2-2 (the F3 part: skewed blocks). Dispositions DI-035, DI-102, DI-103, DI-104, DI-105, DI-108, DI-145, DI-153, DI-176.
**Researched:** 2026-11-30 (fetches 2026-11-30T00:06:35Z–00:11:11Z; `date -u` at writing 2026-11-30T00:22:51Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, ROW brief; effort xhigh as re-dispatched)
**Depends on notes:** 29_F1 (`dep:`; D1, D6, D7, D8, D10, §3, read in full where cited), 30_F2 (`dep:`; D3, D6, D7, D10, D11, §1, §3, §4, Open questions), 14_B3 (D1 identity table, D8, D11, D12; INV-9; FS-11), 11_B1 (D13, §4.6, §4.15), 13_B2 with `docs/design/capacity/` (KE rows, GPU and node prices), Y2 (HLD v1 §4, §6, §7, §10 B8, B15), 12_B4 (D7, D8), 22_D2 (§7.6, CT-D2-05, REQ-D2-22/23), 01_A7 (F11), 08_A6 via the design-inputs register. No F4, F5 or F6 note exists yet; the assumptions this note makes about them are flagged in Open questions.
**Confidence overall:** **medium-high** for the mechanisms: they compose E4 evidence from three independent families (ER research papers on blocking, clustering, incremental linkage and LLM matching; OSS ER toolkits; production identifier registries and resolution services) with the frozen F1/B3 semantics. **Low-medium** for the rates (new mentions, NIL share, uncertain-band share, mints, merges, splits): they are E5 placeholders with no measured denominator, and v0 must measure them (REQ-F3-35). Exa's own ER internals are **unknown** beyond role text and product behaviour.

> **How to read this note.** Verdict · §0 scope · §1 requirements and numbers · §2 findings F1–F13 (fresh evidence) · §3 interfaces · §4 data model · §5 the pipeline · §6 decisions D1–D14 (the deep dives) · §7 a worked example · §8 alternatives compared · §9 failure drills · §10 evolution · §11 invariants. Provisional ids: `CT-F3-1…10`, `INV-F3-a…g`, `REQ-F3-01…35`, `OQ-F3-1…9`, `RK-F3-1…8`, `CF-F3-1…4`, `DI-F3-1…9`, `CL-F3-1…12`. Labels: DOCUMENTED (E2), DISCLOSED (E1/E3, dated), INFERRED, PROPOSED (ours), UNKNOWN. Facts about Exa are as of 2026-11-29 (Q-20). Decisions are DECIDED (F3) for the spec's Part VII unless marked PROVISIONAL; PROPOSED values are design inputs F4–F6 and B2 may tune without reopening a decision.

---

## Verdict

1. **Two resolution problems, one decision model.** A *subject* mention (a profile page, a homepage, a vendor record) carries a rich identity profile and is resolved by **record linkage**. A *reference* mention (an employer string, an author name, a "worksFor" value) carries a name and some context and is resolved by **entity linking with NIL**. Both are **entity-centric**: a mention is scored against canonical identity profiles, not against every member mention. Both have four outcomes: `attach`, `mint`, `nil` and `pending`. Unresolved is never "different" (INV-15). Reference mentions never merge or split established entities on their own (D1).
2. **Identifiers have declared semantics** (D2). The registry says whether a scheme is unique, reusable after expiry (domains, phones, tickers), single or multiple per entity, registry-issued or self-asserted, and which hosts are platforms. Those declarations decide whether a shared value is a hard link, strong evidence or weak evidence, and whether conflicting values are a **cannot-link**. Exa's own documentation shows why a domain is evidence of a corporate family, not of one company: an imported URL "resolved to 'PERSOL Vietnam Japan Desk' … a regional subsidiary page" (F2).
3. **Blocking is a typed union of routes with frequency caps and measured recall** (D3). Each core type has three or more routes, among them identifiers, owned domains, composite name keys, geo cells and ANN over off-the-shelf entity vectors. Stop keys are purged, and each mention keeps at most 50 candidates by meta-blocking weight. Pair completeness is measured separately from matching, including "leave-one-route-out" silver positives built from shared strong identifiers (F3, F5). All-pairs would be 7.2×10²¹ mention pairs. Blocking reduces the online path to ≈ 2.8×10⁵ comparisons/s.
4. **Scoring is a cost-ordered cascade** (D4): rules (hard links, cannot-links, locks), then Fellegi–Sunter log-likelihood weights with term-frequency adjustment (F6), then an off-the-shelf LLM verifier on the uncertain band only, then review. Thresholds come from **measured precision per score band** and a per-type cost ratio of false merges to false splits: persons 10 (τ ≈ 0.91), organizations 5 (≈ 0.83), publications and places 3 (≈ 0.75). The verifier costs ≈ 14 GPUs at the 1.5B class, about 0.9% of design-point cost. An LLM on every candidate pair would need ≈ 3,400 GPUs (D4).
5. **Clustering never trusts a transitive bridge** (D5). Transitive closure gives poor clusters (F7). Two established entities merge only if every one of these holds:
   - no cannot-link and no lock against the merge;
   - the average-linkage score clears τ_merge;
   - **≥ 2 independent provenance groups** (or one registry-issued hard link) support it;
   - the size guard and the anti-flap cooldown pass.

   A merge nominated by a single bridge edge stays pending. Splits re-cluster the component locally with greedy merge/split/move (F8) under hysteresis.
6. **Merges are O(1) and reversible through a one-hop redirect layer** (D6). Memberships keep pointing at the id a mention was attached to. A merge writes one redirect row, the survivor's rebuilt statements and two revisions, in one KE transaction at one commit timestamp (no torn merge). An unmerge closes the redirect, so the old id is live again (11_B1 D13). Inbound references are canonicalised at build and read time, then rewritten lazily, which is Wikidata's practice for keeping merges easy to revert (F10). This refines F1 D1's join to claim ⋈ membership ⋈ redirect* at T (CF-F3-1).
7. **Ids are stable by rule, not by luck** (D7). Ids are minted put-if-absent from **keyed** bits, so a replayed decision or a rebuilt base mints the same id (CF-F3-2 refines F1 D6). Mints are conditional on a strong-key uniqueness index. The survivor is the oldest-minted id. A split keeps the id with the larger anchor weight. A batch re-run passes each old id to the new cluster that holds the plurality of its anchor weight, and its id churn is gated.
8. **Incremental ER separates commutative attaches from structural operations** (D8).
   - Attaches are conditioned only on the target's status version, so 10³ concurrent attaches to one hub do not conflict.
   - Merges, splits and moves are conditional on the structure versions they read (14_B3 D12).
   - Divergence from batch is bounded and measured. Touched components are re-clustered, a full base is re-run every 7 days, and F6 tracks the incremental-vs-batch disagreement.
   - Schedule independence therefore holds for effects and at base promotion, not between promotions (CF-F3-3).
   - New lane **L9** (mention committed → resolution committed) has these PROPOSED targets: p50 ≤ 30 s and p99 ≤ 5 min automatically; p99 ≤ 30 min in the verifier band.
9. **Bulk and policy-change ER is a base build plus promotion** (D9). A full re-run of 1.2×10¹¹ mentions costs ≈ 2×10⁴ vCPU-h (≈ $0.9k, ≈ 10 h on 2,000 vCPU), so policy changes go through full re-runs, never through incremental patching. Persisted verifier judgments make a threshold change cheap. Changing the verifier *model* is the expensive case (≈ 3.4×10⁴ GPU-h cold, ≈ $232k) and is staged by slice.
10. **Real-world change is not identity change** (D10). Acquisitions, renames, spin-offs and relocations are relations or statements with valid time. Identity merges are only for "always the same thing". GLEIF draws the same line between a DUPLICATE registration and a MERGED or CORPORATE_ACTION successor (F11).
11. **Humans set constraints and labels; they are never on the critical path** (D11). Human capacity is ≈ 10⁻⁵ of changed decisions (a hypothetical 10⁴ reviews/day against 8.6×10⁸). Reviews are prioritised by expected loss. Reviewer outcomes are must-link and cannot-link **locks** that every automatic path, batch re-runs included, must honour.
12. **Read-side identity** (D12): a read-only **Resolve API** for Websets item dedup and imports and for Agent Monitors' `{name, domain, description}` → `canonicalEntityId`, shaped like the W3C Reconciliation API (score, features, boolean match, F12). It never mints. F3 also publishes the **alias dictionary** (CT-D2-05, answering OQ-D2-5 and OQ-F2-3) and the **entity-link view** rows for the web release.
13. **ER is ≈ 1% of cost; its risk is correctness.** The online path takes ≈ 45 vCPU on average. Indexes and profiles fit in ≈ 0.5 TB RAM plus ≈ 5 TB NVMe. The verifier takes ≈ 14 GPUs. Five `q_candidates` go back to the operator and coordinator: HD-9 status of EM-fitted Fellegi–Sunter scalars; whether G1 B8's ≤ 1.5B cap binds the ER verifier; the scope of the human-review interface; retention of hashed "do-not-resurrect" keys for erased persons; and the coordinator's adoption of CF-F3-1/-2/-3 and lane L9.

---

## 0. Scope and boundaries

**F3 owns** the step from source-side KE rows (mentions and their claims, CT-F1-2/-3) to entity-side identity: which entity each mention denotes, when entities are minted, merged, split or unmerged, the ids, the decision log, the resolution policies, the read-only resolution service, the alias dictionary, the entity-link rows, and the review interface.

| Concern | Owner | F3's interface to it |
|---|---|---|
| Mentions, claims, evidence, scope-complete retraction | F2 (writer), F1 (schema) | consumes CT-F1-2/-3 and CT-F2-1 commits; never writes claims (REQ-F1-01) |
| Registry: types, predicates, datatypes | F1 | extends `identifier(scheme)` with ER semantics (CT-F3-2) |
| Statements, truth, ranks, copy groups | F4 | F3 calls F4's statement build inside structural transactions (D6); F3's profiles do **not** depend on F4's truth outputs (D1) |
| KE commit oracle, watermarks, `t_safe`, promotion, query engine | F5 | F3 commits through CT-067; Resolve is a read-only F5 plan shape (D12) |
| Knowledge-quality gates and labels | F6 / K1 | F3 emits CT-F3-9 telemetry and audit samples; F6 owns metrics and gates (D14) |
| GPU pools and model gateway | E3 (G1 C5) | the verifier is a CT-016 workload class in the write pool (D4) |
| Suppression, erasure, retention | K3 (E5 purges) | F3 enforces at resolution and keeps do-not-resurrect keys under K3 rules (D13) |
| Webset items, Agent Monitors | I3 / I4 | consume Resolve (CT-F3-5) and identity change events (CT-F3-4) |
| Entity-link release view | G5 | consumes CT-F3-7 rows at `K_n` |

---

## 1. Requirements and the numbers that drive the design

**Functional requirements.**
- **R1. One record per real thing.** "Build a system that knows every company and person in the world, with one evidence-backed record each, resolved across the web and every source we ingest" (KE–DI posting, E3; F1). The decomposition is the posting's own: "entity resolution across billions of records (blocking, pairwise scoring, clustering) into canonical people, companies, places and publications" (F1).
- **R2. Stable, fetchable, never-reused ids; merges resolve to the survivor; resolution at the bound K** (INV-9; 11_B1 D13). An undone resolution makes the old id live again (11_B1 D13).
- **R3. Reversible decisions with attribution.** A wrong merge or split is fixed by a new decision, never by mutation or time travel (14_B3 D8 step 7; HD-6; INV-5).
- **R4. Incremental under continuous change.** "A fact that changes on the web reaches it in minutes" (E3; A5) needs new mentions resolved in minutes, and evidence withdrawal must be able to undo a merge (DI-104).
- **R5. Bulk.** "A new billion-row dataset from first delivery to queryable entities in days" (E3); policy changes re-resolve the corpus.
- **R6. Product read paths.** Websets items deduplicate on entity identity, and imports resolve URLs to entities (11_B1 §4.6; F2). Agent Monitors resolve `{name, domain, description}` to `canonicalEntityId` (11_B1 §4.15). Entity links join documents at `K_R` (14_B3 D9).
- **R7. Human review hooks**, plus labelled evaluation of resolution ("labeled evals for extraction and resolution", E3; F1).
- **R8. Safety and privacy.** No contact data as person features (REQ-F1-23). Erasure must stick (INV-4). Tenant data never alters shared identity (INV-10). Write-back is lower trust (HD-8).

**Non-functional:** precision over recall for typed facts, because "a wrong or unattributable result costs more than a missing one" (meta-plan §2.1); bounded cost per mention; no unbounded block; exactly-once effects (INV-16).

**Numbers** (design point, Q-23; worksheet ids from `docs/design/capacity/`, CT-064):

| # | Quantity | Value | Unit · population | Kind | Source | Decision it drives |
|---|---|---|---|---|---|---|
| N1 | Canonical entities | 3×10⁹ | entities | E5 on E1 vertical counts | `entities` | profile store and blocking index sizes (§4) |
| N2 | Per-source claims · statements | 6×10¹¹ · 3×10¹¹ | claims · entity facts | E5 | 29_F1 N2–N3 | ER never touches claims (F1 D1) |
| N3 | Mentions | 1.2×10¹¹ (0.2 per claim) | distinct source-scoped mentions | E5 | 29_F1 `mentions_per_claim` (proposed) | the resolution population |
| N4 | Subject vs reference share · NIL share | ≈ 50% / 50% · 0.3 | mentions | E5 (new) | this note | two policies (D1); NIL is a first-class outcome |
| N5 | Resolved mentions per entity | 0.7 × 1.2×10¹¹ / 3×10⁹ ≈ **28** mean; hubs 10⁶+ | mentions/entity | E5 | derived | merges must not rewrite memberships (D6) |
| N6 | Claim emissions · lifecycle mutations | 1.36×10⁵/s · 2.7×10⁴/s | claim rows · claim versions | E5 | 30_F2 §1 | upper bound on resolution triggers |
| N7 | New mentions | **≈ 1.0×10⁴/s** (bracket 5.4×10³–1.1×10⁴) | mentions/s | E5 (new) | derived below | the online work rate |
| N8 | Re-resolutions (identity-feature changes, withdrawals) | ≈ 4×10³/s | work items/s | E5 (new) | derived below | trigger design (D8) |
| N9 | Work items, mean / peak | **1.4×10⁴/s / 4.2×10⁴/s** (×3 burst) | resolution work items | E5 | N7 + N8; 30_F2 D10 burst factor | CPU, verifier and queue sizing |
| N10 | Mints · merges · splits | 2×10⁶ · 2×10⁵ · 2×10⁴ per day (23 · 2.3 · 0.23 per s) | structural outcomes | E5 placeholders (new) | this note | 2PC rate, redirect table, review capacity |
| N11 | Vendor rows · one disclosed people feed | 2×10⁸/day (2,315/s) · "50M+ updates per week" ≈ 83/s | rows · updates | E5 · E1 (2025-12-17) | `vendor_rows_per_day`; F2 | a single vertical's feed is tiny; burst and correctness size ER |
| N12 | Onboarding target | 10⁹ rows in ≈ 3 days | rows · one dataset | E3 | A5; 30_F2 N9 | bulk ER lane (D9) |
| N13 | KE commit clock · MVCC · bases | ≈ 2×10⁵ ts/s · ≈ 1 h · 6–24 h, kept 7 days | — | PROPOSED | 14_B3 D8 | structural commits are cheap; re-runs promote bases |
| N14 | KE queries · Resolve calls | 3,000 / 7,500 per s · 2×10³ / 5×10³ per s (new) | queries/s, mean / peak | E3-anchored E5 · E5 | `ke_qps`, `ke_qps_peak`; this note | Resolve is a KE plan shape: +≈ 67% in calls, but ≈ 4 sub-requests each vs ≈ 12 per KE query, so ≈ +20% in sub-requests (OQ-F3-4) |
| N15 | All-pairs | n(n−1)/2 = 7.2×10²¹ (mentions) · 4.5×10¹⁸ (entities) | candidate pairs | E5 | F3 (Papadakis: quadratic) | blocking is mandatory |
| N16 | GPU economics | 1.5B params; MFU 0.15; 9.89×10¹⁴ FLOP/s peak → ≈ 4.9×10⁴ tokens/s/GPU; $6.88/GPU-h | — | E4 prices, E5 MFU | `ke_extract_params`, `mfu_extract`, `gpu_peak_flops`, `gpu_usd_h` | verifier sizing (D4) |
| N17 | Human review capacity | 10⁴/day (≈ 21 reviewers × 8 h × 60/h) | reviews/day | E5 hypothetical | this note | humans set locks and labels only (D11) |
| N18 | External anchors | Splink: 10⁶ records → ≈ 5×10¹¹ pairs (F6); largest block > 70% of all pairs in a 114k-record product dataset blocked on a 3-letter title prefix (F4); incremental greedy linkage cut execution time 76.7–95.7% (correlation clustering) vs batch on ≈ 5K-record snapshots (F8); LLM matching prompts averaged 76–1,009 tokens per pair (F9) | — | E4 | F4, F6, F8, F9 | the design choices in D3–D5, D8 |

**Derived here (E5).**
- **New mentions (N7), two derivations.**
  - (a) F1's stock ratio applied to flow: new mentions ≈ 0.2 × 2.7×10⁴ claim mutations/s ≈ **5.4×10³/s**. That is a lower bound, because new pages bring their mentions with all their claims.
  - (b) From F2's document shares. About 20% of the 4.39×10⁴ new-or-changed docs/s carry KE claims, i.e. ≈ 8,800/s. Assume half are new sources, each with about 2 claim-participating mentions (8,800/s); the changed half adds about 0.5 new mentions each (2,200/s); vendors add ≈ 2,315 rows/s × 0.1 new records × 1.5 mentions ≈ 350/s. Total ≈ **1.1×10⁴/s**.
  - Design value: **1.0×10⁴/s** ≈ 8.6×10⁸/day. Against the 1.2×10¹¹ stock, that implies ≈ 140-day mention turnover, consistent with the 180-day payload horizon.
- **Re-resolutions (N8).** Identity-bearing predicates (names, aliases, identifiers, domains, locations, affiliations, author lists) are ≈ 30% of the 2.7×10⁴/s claim mutations. About half of those change a mention's identity-profile digest: ≈ **4×10³/s**.
- **Online CPU.** 1.4×10⁴ work items/s × (≈ 6 blocking probes + 20 candidate scorings at ≈ 10 μs + profile reads) ≈ 1 ms each, i.e. ≈ 14 vCPU. Profile maintenance and index upkeep roughly triple that: **≈ 45 vCPU mean, ≈ 130 vCPU peak**. Three CPU nodes for availability (`cpu_node_vcpu` 192, `cpu_node_usd_h` $8.568) cost ≈ **$18.8k/month**.
- **Verifier.** 5% of work items = 700/s × 1,000 tokens = 7.0×10⁵ tokens/s. That is 7.0×10⁵ × 2 × 1.5×10⁹ = 2.1×10¹⁵ FLOP/s against 9.89×10¹⁴ × 0.15 per GPU, i.e. **≈ 14 GPUs ≈ 340 GPU-h/day ≈ $71k/month**. That is ≈ 0.86% of `cost_total_ex_llm` ($8.25M) and ≈ 5.2% of the extraction line (6,583 GPU-h/day). The escalation band (0.5% × 1.4×10⁴/s × 1,500 tokens ≈ 1.05×10⁵ tokens/s ≈ 9.1×10⁹ tokens/day, ≈ 1.1% of the 8.0×10¹¹ agentic tokens/day) goes through the LLM gateway (q_candidate 2).
- **LLM on every pair instead** (rejected in D4): 1.4×10⁴/s × 20 candidates × 600 tokens = 1.7×10⁸ tokens/s → ≈ 3,400 GPUs, about 12× the extraction pool.
- **Storage.**
  - Blocking index: 3×10⁹ × 10 keys × 16 B = **480 GB RAM**, plus NIL and pending mention keys 3.6×10¹⁰ × 5 × 16 B = **2.9 TB NVMe**.
  - Identity profiles: 3×10⁹ × 600 B = **1.8 TB**.
  - Match edges (top 2 per mention): 1.2×10¹¹ × 2 × 32 B = **7.7 TB** (warm).
  - Decision log: changed-outcome decisions ≈ 8.6×10⁸/day × 48 B compacted ≈ 41 GB/day ≈ **15 TB/year**, plus ≈ 7.7 TB of 30-day detail rows.
  - Redirects: ≈ 3.7×10⁸ rows over 5 years × 32 B ≈ **12 GB**.
  - Read regions replicate the blocking index and profiles for Resolve: +0.48 TB RAM per KE replica, i.e. **+3.7%** on the 13.1 TB hot set (`ke_hot_bytes`).
- **KE write load.**
  - Attaches ≈ 7×10³/s, group-committed per mention bucket (≤ 100 ms), give ≤ 10³ transactions/s, i.e. **≤ 0.5%** of the oracle.
  - Structural decisions ≈ 2.5/s, each a 2–3-participant 2PC rebuilding ≈ 200 statement versions (≈ 500 statement versions/s), against the ≈ 5×10⁴/s of KE MVCC versions (29_F1 D4).
- **Batch full re-run.**
  - Compute: 1.2×10¹¹ mentions × 10 candidates = 1.2×10¹² comparisons × 20 μs = 6,667 vCPU-h. With 3× overhead for shuffle and build, ≈ 2×10⁴ vCPU-h × $0.0446 ≈ **$0.9k**, ≈ 10 h on 2,000 vCPU.
  - Verifier with a cold cache: 6×10⁹ adjudications × 1,000 tokens = 6×10¹² tokens → **3.4×10⁴ GPU-h ≈ $232k**.
- **Onboarding 10⁹ records.** 10¹⁰ comparisons ≈ 170 vCPU-h, plus the verifier at 5×10¹⁰ tokens ≈ **281 GPU-h ≈ $1.9k**, ≈ 7 h on the extraction pool's 15% reserve (≈ 41 GPUs).
- **Read-region replicas** of the blocking index and profiles add ≈ 3.7% to the KE query fleet (`cost_ke_fleet` $556k/month), ≈ $21k/month.
- **Total ER ≈ $90–115k/month ≈ 1.1–1.4% of the design-point total**, excluding the escalation band's gateway tokens, which K4 prices with the other LLM tokens.

**New E5 assumptions proposed for `assumptions.csv`** (a B2 delta under REQ-B2-16; the worksheet is not edited here):

| Proposed id | Value | Unit | Rationale |
|---|---|---|---|
| `er_new_mentions_per_s` | 1.0e4 | mentions/s | N7, bracketed by two derivations |
| `er_reresolve_per_s` | 4.0e3 | work items/s | N8 |
| `er_peak_factor` | 3 | × | 30_F2 D10 burst factor |
| `er_nil_fraction` | 0.3 | share of mentions | long-tail references without enough identity; measure in v0 |
| `er_subject_fraction` | 0.5 | share of mentions | F2 D7 claim-participating mentions |
| `er_candidates_mean` · `er_candidates_max` | 20 · 50 | candidate entities per mention | Block Filtering cap (D3) |
| `er_cpu_ms_per_item` | 1.0 | vCPU-ms (×3 with upkeep) | sizing |
| `er_llm_band_fraction` · `er_llm_tokens` | 0.05 · 1,000 | share of work items · tokens per adjudication | F9 prompt sizes; measure |
| `er_escalation_fraction` · `er_escalation_tokens` | 0.005 · 1,500 | share · tokens | gateway band (q_candidate 2) |
| `er_mints_per_day` · `er_merges_per_day` · `er_splits_per_day` | 2e6 · 2e5 · 2e4 | outcomes/day | placeholders; measure (REQ-F3-35) |
| `er_profile_bytes` · `er_block_keys_per_entity` · `er_block_entry_bytes` | 600 · 10 · 16 | bytes · keys · bytes | §4 |
| `er_batch_candidates` · `er_batch_cmp_us` | 10 · 20 | candidates per mention · μs per comparison | D9 |
| `er_review_capacity_per_day` | 1e4 | reviews/day | hypothetical (D11) |
| `er_cost_ratio_{person, org, pub, place}` | 10 · 5 · 3 · 3 | false-merge cost ÷ false-split cost | D4 thresholds |

---

## 2. Findings (fresh evidence read in this row)

Every source was fetched in this row with `curl` (PDFs converted locally with PDFKit). Quotations are from the fetched text.

### F1 — Exa's KE posting names the three ER stages, the four canonical types and labelled resolution evals

**Claim:** The Knowledge Engine – Data Infrastructure posting (San Francisco, 2026-06-14; Zurich, 2026-11-09; identical text) asks for "entity resolution across billions of records (blocking, pairwise scoring, clustering)" into canonical people, companies, places and publications. It asks for a system that knows every company and person in the world with one evidence-backed record each, resolved across the web and every ingested source, and for labeled evals for extraction and resolution with per-source coverage and correctness metrics.
**Status:** VERIFIED (re-fetch of S-001)
**Evidence class:** E3
**Evidence:** `https://api.ashbyhq.com/posting-api/job-board/exa` (JSON `descriptionPlain` of both KE–DI postings).
**Retrieved:** 2026-11-30T00:08:30Z
**Implication for the spec:** The posting's own decomposition (blocking → pairwise → clustering, four canonical types, labelled evals) is the pipeline skeleton. F3 adds what the posting leaves out: reversibility, ids, incremental operation, NIL and review. "Billions of records" puts n ≥ 10⁹, so all-pairs is out (F3).
**Outline delta:** CONFIRMS meta-plan §2.2.

### F2 — Exa's product already resolves URLs to entities and deduplicates items; one documented resolution lands on a subsidiary

**Claim:**
- Exa's Websets imports guide gives an example in which a parent company's URL (`persol-group.co.jp`) resolved to a regional subsidiary's page in the entity data; the row is still imported and enriched, "it just resolved to a regional subsidiary page".
- When a web search rediscovers an imported company, "the duplicate is automatically handled".
- The company-search post (2026-01-22) says Exa "built an ingestion pipeline optimized for entity matching".
- The people-search post (2025-12-17) says Exa "indexed 1B+ people" and that its "ingestion pipeline is built for 50M+ updates per week".

**Status:** VERIFIED
**Evidence class:** E2 (imports guide), E1 (posts)
**Evidence:** `https://exa.ai/docs/websets/imports-and-search.md`; `https://exa.ai/blog/company-search-benchmarks`; `https://exa.ai/blog/people-search-benchmark`. The Websets preview reference also returns a "detected entity" typed as Company, Person, Article or ResearchPaper (`https://exa.ai/docs/websets/api/websets/preview-a-webset.md`).
**Retrieved:** 2026-11-30T00:10:54Z (imports guide); 2026-11-30T00:08:29Z (posts); 2026-11-30T00:10:56Z (preview reference)
**Implication for the spec:**
- URL → entity resolution and identity-based item dedup are product behaviour, so the clone needs a read-side Resolve service (D12).
- The subsidiary case is the canonical domain-to-hierarchy error: a registrable domain is evidence of a corporate family, not of one company (D2, and the parent/subsidiary cannot-link in D5).
- 50M+/week (≈ 83/s) for one vertical is small next to our 1.4×10⁴/s of work items. Correctness and burst size ER, not steady throughput.
- How Exa resolves is **UNKNOWN**.

**Outline delta:** EXTENDS 01_A7 F11 (adds the documented subsidiary resolution and automatic item dedup).

### F3 — Blocking trades recall for comparisons, is measured by pair completeness and reduction ratio, and prunes stop-word blocks

**Claim:**
- ER "suffers from a quadratic time complexity, O(n²)" without candidate selection.
- Blocking quality is measured by Pair Completeness PC = |D(B)|/|D(E)| (recall), Pairs Quality PQ (precision) and Reduction Ratio RR = 1 − ‖B‖/‖E‖.
- "Block Purging discards blocks that exceed an upper limit on block cardinality", and Block Filtering "retains every entity in r % of its smallest blocks", because large blocks "correspond to stop words".
- Meta-blocking weights co-occurring pairs "based on the principle that the more blocks two entities share, the more likely they are to be matching" and prunes low-weight edges at "similar effectiveness".
- "Real-time Entity Resolution" matches a query entity "in (ideally) sub-second run-time" with dynamic indexes.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** Papadakis, Skoutas, Thanos, Palpanas, "A Survey of Blocking and Filtering Techniques for Entity Resolution" (ACM CSUR 2020), `https://arxiv.org/pdf/1905.06167` (§2, §4, §9).
**Retrieved:** 2026-11-30T00:06:35Z
**Implication for the spec:** D3's caps (purge, filter, meta-blocking weight) and its separate recall measurement come from here. The online path is a real-time ER problem (query entity against an index), and the batch path is classical blocking.
**Outline delta:** CONFIRMS DI-102.

### F4 — Skewed blocks dominate distributed ER; splitting large blocks across workers restores near-linear scaling

**Claim:** In MapReduce ER on a 114k-record product dataset blocked on the first three letters of the title, "the required time to process the largest block (that accounts for more than 70% of all pairs)" bounded the basic strategy, which "does not scale for more than two nodes"; at 160 reduce tasks the skew-aware strategies were faster "by a factor of 6". BlockSplit and PairRange, which use a preprocessing job to analyse the block distribution and split large blocks across reduce tasks, "scale almost linearly up to 10 nodes" (114k records) "and up to 40 nodes" (1.4M records).
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** Kolb, Thor, Rahm, "Load Balancing for MapReduce-based Entity Resolution" (ICDE 2012), `https://arxiv.org/pdf/1108.1631` (§I, §VI).
**Retrieved:** 2026-11-30T00:06:37Z
**Implication for the spec:** Batch ER computes a block-size histogram first and partitions comparisons, not blocks (REQ-F3-06). This discharges the F3 part of GAP-L2-2.
**Outline delta:** *(omitted from the public edition)*

### F5 — Embedding-based blocking complements rule-based blocking

**Claim:**
- Across eight deep-learning blockers, "all eight solutions can achieve high recall (above 90%) with relatively small candidate sets".
- The best of them "outperform AutoBlock … (which uses labeled data), suggesting that we do not need labeled data".
- Unioning the output of the best DL solutions with that of the best non-DL solution (RBB) "significantly increases recall", while the blocking output grows only modestly.

**Status:** VERIFIED (with a scope caveat)
**Evidence class:** E4
**Evidence:** Thirumuruganathan et al., "Deep Learning for Blocking in Entity Matching: A Design Space Exploration" (PVLDB 14(11), 2021), `https://www.vldb.org/pvldb/vol14/p2459-thirumuruganathan.pdf` (§1, §5.1).
**Retrieved:** 2026-11-30T00:10:56Z
**Implication for the spec:** An ANN route over off-the-shelf entity vectors (CT-016) is unioned with rule routes (D3). *Caveat:* the best performers in the paper are self-supervised blockers trained per dataset, which HD-9 excludes. The complementarity of an off-the-shelf-embedding route is therefore a hypothesis that K1/F6 measures, not a borrowed number.
**Outline delta:** EXTENDS DI-102 (an ANN route).

### F6 — Fellegi–Sunter scoring is a sum of log Bayes factors under independence, with term-frequency adjustments for common values

**Claim:**
- Splink's documentation defines the Fellegi–Sunter parameters: λ, the prior that two records match; m = Pr(observation | match); u = Pr(observation | non-match).
- The match weight is M = log₂(λ/(1−λ)) + Σᵢ log₂(mᵢ/uᵢ).
- "A key assumption of the Fellegi Sunter model is that observations from different column/comparisons are independent".
- Term-frequency adjustments raise the weight of a match on an uncommon name ("Portia") and lower it for a common one ("Jack").
- Blocking is a union: Splink "will then produce all record comparisons that satisfy at least one of your blocking rules", "a longer list of strict blocking rules" is better than "a short list of loose blocking rules", and 10⁶ records would give "around 500 billion pairwise record comparisons".

**Status:** VERIFIED (OSS documentation; the 1969 original was INACCESSIBLE, see F13)
**Evidence class:** E4
**Evidence:**
- `https://moj-analytical-services.github.io/splink/topic_guides/theory/fellegi_sunter.html`
- `https://moj-analytical-services.github.io/splink/topic_guides/comparisons/term-frequency.html`
- `https://moj-analytical-services.github.io/splink/topic_guides/blocking/blocking_rules.html`

**Retrieved:** 2026-11-30T00:08:26Z–00:08:27Z
**Implication for the spec:** Stage 1 of D4 uses additive log-likelihood weights with TF adjustment. Its weakness is the independence assumption, so thresholds are set on **measured band precision**, not on the model's posterior (D4).
**Outline delta:** EXTENDS DI-103 (a concrete scoring model).

### F7 — Transitive closure gives poor duplicate clusters; pairwise probabilities are not transitive; bridges signal false positives

**Claim:**
- Hassanzadeh et al. found that partitioning (transitive closure) "results in poor quality of duplicate groups", even "compared to other clustering algorithms that are as efficient".
- They found that "Cut clustering and Correlation clustering, gave lower accuracy than some of the more efficient single-pass algorithms", that Markov clustering "is among the most accurate algorithms for this task and is also very efficient", and that "none of the clustering algorithms produce perfect clusterings".
- dedupe's documentation: with A–0.6–B–0.6–C, "the estimated pairwise probabilities are not transitive", and hierarchical clustering with centroid linkage gave dedupe its best results.
- Splink: an edge is a bridge "if its removal splits a cluster into two smaller clusters", and "Bridges can be signalers of false positives in linked data".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- Hassanzadeh, Chiang, Lee, Miller, "Framework for Evaluating Clustering Algorithms in Duplicate Detection" (PVLDB 2(1), 2009), `https://www.vldb.org/pvldb/vol2/vldb09-1025.pdf` (§2.1, §4)
- `https://docs.dedupe.io/en/latest/how-it-works/Grouping-duplicates.html`
- `https://moj-analytical-services.github.io/splink/topic_guides/evaluation/clusters/graph_metrics.html`

**Retrieved:** 2026-11-30T00:06:36Z (paper); 2026-11-30T00:08:27Z (dedupe); 2026-11-30T00:10:17Z (Splink graph metrics)
**Implication for the spec:** D5 forbids connected components as the clustering. It uses average linkage plus a breadth rule as the merge criterion and bridges as a hold signal, and keeps MCL as a batch-lane option for X3.
**Outline delta:** CONFIRMS DI-104 with evidence.

### F8 — Incremental record linkage: new records can fix old mistakes; merge-only incremental degrades; greedy merge/split/move is near batch quality and much faster

**Claim:**
- Gruenheid, Dong and Srivastava show that inserted records can "provide extra evidence to merge" earlier clusters and can show that a member "is different from most of them".
- Their greedy algorithm examines "merging C with some other cluster(s), splitting C … and moving some of the nodes of C to another cluster".
- On 87 snapshots of ≈ 5K business records, all incremental algorithms improved over batch: for correlation clustering "the slowest one reduced the execution time by 76.7% while the fastest one by 95.7%"; for DB-index clustering, by three to nearly five orders of magnitude, where batch "takes 3.8 hours on average per snapshot".
- NAIVE (merge-only) "is also the worst incremental approach in terms of quality".
- When the objective satisfies locality, re-clustering only "the subgraph that is directly or indirectly connected to the changed nodes" is optimal (Lemma 3.14).

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** "Incremental Record Linkage" (PVLDB 7(9), 2014), `https://www.vldb.org/pvldb/vol7/p697-gruenheid.pdf` (§1–§5).
**Retrieved:** 2026-11-30T00:06:36Z
**Implication for the spec:** D8 uses local component re-clustering with merge, split and move, never merge-only. Convergence is a measured bound against periodic batch, not a proof (CF-F3-3).
**Outline delta:** EXTENDS DI-104 and DI-105 ("greedy matching is order-dependent … periodic reconcile").

### F9 — LLMs are strong zero-shot matchers at large sizes, prompt-sensitive, and cost hundreds of tokens per pair

**Claim:**
- In zero-shot matching, GPT-4 reached "an absolute performance of 89% or higher on 5 of 6 datasets without requiring any task-specific training data".
- "Llama3.1's performance is comparable to GPT-mini on all datasets"; the models tested were 70B and 8×7B open-weight models.
- "there is no single best prompt but that the prompt needs to be tuned for each model/dataset combination".
- With handwritten or learned matching rules in the prompt, every model except GPT-4 sees "improvements on some datasets of 0.3% to 17% F1 over zero-shot depending on the model/dataset combination"; GPT-4 "loses 1% to 3% F1".
- Prompts used 76–1,009 tokens per pair on average (by prompt design), with 1–89 completion tokens.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** Peeters, Steiner, Bizer, "Entity Matching using Large Language Models" (EDBT 2025), `https://arxiv.org/pdf/2310.11244` (abstract, §3, §4.2, Table 8).
**Retrieved:** 2026-11-30T00:06:36Z
**Implication for the spec:** An LLM verifier is plausible for the uncertain band (D4), and its prompt can carry the type's matching rules. The paper says nothing about a ≤ 1.5B model, the G1 B8 extraction class, so the verifier's per-type precision is **unknown** until F6 measures it (RK-F3-1; q_candidate 2). Prompt sensitivity means prompts are versioned and gated (REQ-F3-09).
**Outline delta:** EXTENDS DI-103 (LLM as verifier, with costs).

### F10 — Production registries keep identifiers permanent through redirects, and delay reference rewrites so that merges stay revertible

**Claim:**
- Wikidata: "Wikidata item IDs are designated as persistent identifiers. Therefore, merged items should be redirected. Never reuse merged items for other things."
- The recipient "is usually the item that is used more often … When in doubt, it's best to choose the item with the lowest Q####, as it will be the older item."
- Statements that point at a merged item "will not immediately be switched to use the new item … This allows a merge to be easily reverted if it was done in error", and a bot rewrites them after a few days.
- Double redirects are cleaned up "by changing the first item to directly redirect to the third".
- On the query service, a redirect is `owl:sameAs`.
- MusicBrainz: an MBID "is permanently assigned"; "An entity can have more than one MBID. When an entity is merged into another, its MBIDs redirect to the other entity."

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- `https://www.wikidata.org/wiki/Help:Merge`
- `https://www.wikidata.org/wiki/Help:Redirects`
- `https://musicbrainz.org/doc/MusicBrainz_Identifier` (transcluded revision #78859)

**Retrieved:** 2026-11-30T00:08:27Z–00:08:28Z
**Implication for the spec:** D6 adopts one-hop redirects, a lazy rewrite of inbound references after a cool-down, and the "older id" survivor rule (D7).
**Outline delta:** CONFIRMS INV-9 and DI-105 with production precedent.

### F11 — The LEI standard separates a duplicate registration (an identity error) from a merger (a real-world event)

**Claim:** LEI-CDF 3.1 registration statuses include:
- `DUPLICATE`: an LEI registration found to duplicate another registration of the same legal entity; the status "is assigned to the non-surviving registration";
- "MERGED" (deprecated), "RETIRED" and "ANNULLED".

Expiration reasons include "CORPORATE_ACTION - The Entity was acquired or merged with another Entity", and `SuccessorEntity` (`SuccessorLEI` or `SuccessorEntityName`) became a repeating field in 3.1.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** GLEIF, "Level 1 Data: LEI-CDF Format 3.1", `https://www.gleif.org/en/about-lei/common-data-file-format/current-versions/level-1-data-lei-cdf-3-1-format`.
**Retrieved:** 2026-11-30T00:10:20Z
**Implication for the spec:** D10 keeps identity merges ("always the same entity") apart from corporate actions (a relation with valid time). A vendor LEI marked DUPLICATE is a hard identity link to its survivor. A successor LEI is a relation, never an identity link (D2).
**Outline delta:** EXTENDS 29_F1 D2 (event and relation predicates), D7.

### F12 — Resolution services are entity-centric and expose score, features and a boolean match; ambiguous matches cause invisible false positives

**Claim:**
- The AWS Entity Resolution user guide describes "rule-based matching" (each match group carries the rule number, "rule one is more precise than rule two"), ML matching with "a confidence score of 0.0–1.0", and "data service provider-led matching".
- It describes "manual bulk processing … which re-processes all data" versus "automatic incremental processing", which is rule-based only and "compares [new records] against existing records".
- Its `GetMatchId` call is a "near real-time lookup" that "helps you synchronously retrieve an existing match ID".
- The W3C Reconciliation Service API 0.2 (CG final report, 2023-04-10) returns candidates with `id`, `name`, `type`, a `score` ("a higher score indicates a better match"), optional matching `features`, and `match`, "a boolean matching decision, which indicates whether the service considers this candidate good enough to be chosen as a correct match".
- Senzing's guide (a vendor write-up) says its engine "resolves each new record into an entity as it arrives, using everything already known about that entity, while … revisiting past decisions as new data comes in". It also warns that arbitrarily assigning ambiguous records creates "an invisible false positive".

**Status:** VERIFIED
**Evidence class:** E4 (AWS user guide, W3C report), E6 (Senzing, vendor marketing: context only)
**Evidence:**
- `https://docs.aws.amazon.com/entityresolution/latest/userguide/what-is-service.html`
- `https://www.w3.org/community/reports/reconciliation/CG-FINAL-specs-0.2-20230410/` (reached via `https://reconciliation-api.github.io/specs/latest/` → `/0.2/` meta-refresh)
- `https://senzing.com/what-is-entity-resolution/`

**Retrieved:** 2026-11-30T00:08:29Z (AWS); 2026-11-30T00:11:11Z (W3C); 2026-11-30T00:10:21Z (Senzing)
**Implication for the spec:**
- Entity-centric scoring (D1), bulk versus incremental lanes (D8, D9) and a read-only lookup (D12) are the established shape.
- The Resolve contract mirrors `{score, features, match}` and adds `unclear` (INV-15).
- The ambiguity warning supports `pending`/`nil` over forced assignment (D1, D4).

**Outline delta:** CONFIRMS HD-6's resolution-as-data and EXTENDS 11_B1 §4.15 (a resolution contract for Agent Monitors).

### F13 — Sources attempted but not read

**Claim:** Four sources this row tried to read could not be read, and nothing is cited from them.
**Status:** INACCESSIBLE
**Evidence class:** E4 (intended)
**Evidence:**
- Fellegi & Sunter (1969): `https://courses.cs.washington.edu/courses/cse590q/04au/papers/Felligi69.pdf` returned HTTP 200 with a 2,204-byte HTML page, not a PDF.
- Whang & Garcia-Molina, "Entity Resolution with Evolving Rules" (PVLDB 2010): `https://www.vldb.org/pvldb/vldb2010/papers/R117.pdf` and `…/pvldb_vol3/R117.pdf` each returned a 36,448-byte HTML page, not a PDF.
- Bansal, Blum, Chawla, "Correlation Clustering": `https://www.cs.cmu.edu/~avrim/Papers/correlationj.pdf` returned HTTP 404.
- ORCID, "working with deprecated records": `https://info.orcid.org/documentation/integration-guide/working-with-deprecated-records/` returned HTTP 404.

**Retrieved:** 2026-11-30T00:10:55Z (Fellegi–Sunter mirror); 2026-11-30T00:06:37Z and 00:10:17Z (VLDB 2010 paths); 2026-11-30T00:10:17Z (CMU); 2026-11-30T00:10:21Z (ORCID)
**Implication for the spec:** The Fellegi–Sunter model is cited through Splink's documentation (F6). Correlation clustering is cited through F7 and F8. ORCID deprecation semantics stay an assumption (D2 treats ORCID as registry-issued and never reused; OQ-F3-7).
**Outline delta:** none.

---

## 3. Interfaces (contracts consumed and produced)

| Contract | Direction | What F3 fixes or assumes |
|---|---|---|
| CT-F1-3 mentions · CT-F1-2 claims + evidence | consumed | `role` selects the policy (D1). Identity features come from identity-bearing claims of the mention's assertion sets. Claims are never written |
| CT-F2-1 `AssertionSet` commits | consumed (trigger) | new mention keys and identity-feature digests create work items (CT-F3-10) |
| CT-F1-1 registry | consumed, **extended** | identifier-scheme ER semantics (CT-F3-2); type hierarchy for cannot-links |
| CT-067 KE commit ts, watermarks, `t_safe`, promotion | consumed | decisions commit through the oracle; structural decisions use 2PC; batch bases promote (D6, D9) |
| CT-071 suppression record, deny epoch | consumed | the deny set applies at resolution and in Resolve; do-not-resurrect keys (D13) |
| CT-016 model gateway | consumed | verifier workload class; entity vectors for the ANN route (D3, D4) |
| CT-073 change-feed cursor | produced onto | identity change events (CT-F3-4) are KE change-feed records |
| CT-069 FC-2 · CT-F1-6 revisions | constrained | structural decisions write revisions with status `merged_into(survivor)` / `split(new ids)`; FC-2 carries them |
| CT-F2-4 manifest · CT-F2-5 licence | consumed | vendor `delete` ops withdraw identity evidence. Licensed-not-displayable facts may support resolution (30_F2 D9 hedge) but never appear in Resolve's features |
| CT-D2-05 alias dictionary | **produced** (assumed by D2) | D12 fixes it |
| **CT-F3-1** resolution policy registry `policy@v` | produced (control plane) → F3 workers, F6 gates, review UI | per type: routes, caps, comparisons and levels, FS scalars, TF tables, cost ratio, bands, hard constraints, merge and split parameters, mint rule, verifier template, cooldowns |
| **CT-F3-2** identifier-scheme semantics | produced (registry extension) → F2, D2, F3, F4 | uniqueness, reuse, per-entity cardinality, authority, shared hosts, match effect (D2) |
| **CT-F3-3** identity tables | produced (content of CT-F1-4, extended) → F4, F5, K3, E5 | `ke_membership`, `er_mention_state`, `er_redirect`, `er_decision`, `er_lock`, the strong-key index (§4) |
| **CT-F3-4** identity change events | produced → I3, I4/Agent Monitors, H5 caches, FC-2 renderer, alias-dictionary builder, G5 entity-link view | `EntityMinted`, `EntityMerged{loser, survivor}`, `EntityUnmerged`, `EntitySplit{original, new[]}`, `EntityTypeCorrected`; keyed by `decision_id`, in `ts` order |
| **CT-F3-5** Resolve API (internal, read-only) | produced (an F5 plan) → I3, I4, Agent Monitors, H1 (optional) | §4.7; at a bound K; never mints |
| **CT-F3-6** alias dictionary (= CT-D2-05) | produced → D2 gazetteer, H1 lexical detectors | `{dict_version, ke_cut, aliases[{alias_norm, entity_ids[≤ k], prior, ambiguity}]}`, hot and long-tail tiers |
| **CT-F3-7** entity-link rows | produced → G5 (release view), H5 | `(doc_key, entity_id, role ∈ {subject, mention}, confidence, ke_cut)` |
| **CT-F3-8** review queue + lock contract | produced → review tooling, K3 corrections, F6 | items, priority, outcomes as `human_review` decisions and locks |
| **CT-F3-9** ER telemetry | produced → F6, K1, K2 | per (type, policy@v, route, band, source class): PC, RR, band precision, verifier agreement, NIL and pending rates, structural ops, flaps, component sizes, bridges, incremental-vs-batch disagreement, id churn, L9 |
| **CT-F3-10** resolution work item | internal queue contract → E3/E4 scheduler | `{item_key = H(mention_key, identity digest, policy@v), trigger, priority, lane ∈ {online, verifier, structural, bulk}, owner}` |

---

## 4. Data model

```
 SOURCE SIDE (F2)                RESOLUTION (F3)                                       ENTITY SIDE (F4/F5)
 mention ─┬─▶ work item ──▶ candidates ──▶ score cascade ──▶ decision ─┬─▶ membership(mention → attach id)
 claims ──┘   (CT-F3-10)   (blocking idx)   rules·FS·LLM·review         ├─▶ mention state (pending | nil)
                           ▲ profiles ◀── identity features of members  ├─▶ redirect(loser → survivor), one hop
                           │                                            ├─▶ mint (id registry, strong-key index)
                           └── locks (human) · cannot-links · policy@v  └─▶ statements rebuilt + revisions (structural, one ts)
 effective entity(mention, T) = redirect*( membership(mention).entity_id ) at T          → FC-2, entity links, alias dictionary
```

Every row carries `t_ke_commit` and `scope` (`public` | `tenant:<id>`), as F1 §3 requires.

### 4.1 Identity profile (`er_profile`; derived, rebuildable; one per entity per version)

`(entity_id, type, status, names[≤ 16 {name_norm, script, support_groups}], identifiers[{scheme, value, valid [from, to), authority, support_groups}], domains[{registrable_domain, role ∈ primary | secondary, valid}], geo[{cell, support}], affiliations[{entity_id, role, valid}] (persons: employer and education; organizations: parent), dates{founded | birth_year range | publication year}, member_count, signature_count, anchor_digest, cannot_link_digest, lock_refs, profile_version, inputs_cut)`.

- Features are a **multiset over member claims**, weighted by **independent provenance groups**: distinct source host, vendor or registry. They are not truth-selected, so F3 does not depend on F4 (D1).
- Size ≈ 600 B (`er_profile_bytes`), ≈ 1.8 TB in total, on NVMe with a RAM cache.

### 4.2 Blocking index (projection; rebuildable; watermarked like CT-F1-7)

`block_key (H64(route, normalised key)) → postings[{entity_id | mention_key (pending/nil), weight}]`, plus a per-key frequency for stop-key purging. Entity postings take ≈ 480 GB RAM; pending/NIL mention postings take ≈ 2.9 TB NVMe. The index is sharded by key hash and replicated to read regions for Resolve.

### 4.3 Membership and mention state (CT-F1-4, extended)

- `ke_membership(mention_key → entity_id, tx [ts_from, ts_to), decision_id)` is F1's row. `entity_id` is the **attach target**, which may later be a redirect source.
- `er_mention_state(mention_key, state ∈ {attached, pending(reason, since, ttl), nil(since)}, last_decision_id, best_candidates_digest)` is new: F1 recorded only attached mentions.

### 4.4 Redirect (`er_redirect`; entity-level identity status)

`(entity_id, status ∈ {live, merged_into(survivor), suppressed}, tx [ts_from, ts_to), decision_id)`. The invariant is **one hop and acyclic** at every committed `ts` (INV-F3-f). There are ≈ 3.7×10⁸ rows over 5 years, ≈ 12 GB, held in RAM on KE replicas.

### 4.5 Decision (`er_decision`; CT-F1-4's decision, extended)

`(decision_id = H(kind, sorted inputs with their read versions, policy@v, evidence digest), kind ∈ {mint, attach, nil, pend, merge, unmerge, split, move, type_correction, lock, unlock}, inputs {mention keys, entity ids, profile_version, redirect and membership versions}, scores {band, match_weight, per-comparison weights}, verifier {artifact_key, verdict, reason_codes}?, reviewer {pseudonymous_id, reason}?, outputs {memberships, redirects, mints, splits}, t_ke_commit)`.
- Structural decisions keep full rows forever (≈ 2 KB each, ≈ 0.44 GB/day).
- Attach, mint and nil decisions keep full rows for 30 days, then compact to `(decision_id, kind, policy@v, band)` (48 B).
- No-op re-evaluations write nothing (INV-F3-b).

### 4.6 Locks, strong-key index, edges, tombstones

- **Strong-key index:** `(scheme, value, valid) → entity_id`, unique for schemes with `uniqueness = one_entity_per_value`. Mints and attaches are conditional on it (D2, D7).
- **Locks** (`er_lock`): `(scope ∈ {mention–entity, entity–entity}, kind ∈ {must, cannot}, subjects, reviewer pseudonym, reason, evidence snapshot ref, ts, expiry?)`.
- **Match edges** (`er_edge`, warm): the top 2 scored candidates per mention with band and features digest. Used for split analysis and bridge detection; ≈ 7.7 TB.
- **Do-not-resurrect keys** (`er_tombstone`, K3-governed): `(suppressed entity_id, hashed strong ids, hashed (name key, qualifier) keys)` (D13).

### 4.7 Resolve API (CT-F3-5; internal)

```
POST /internal/ke/resolve   (read-only; binds K = t_safe(B_exact) or a pinned K; region-bound)
{ type?, name, aliases[], identifiers[{scheme, value}], url?, domain?, location?, affiliation?, description?,
  context?, limit ≤ 10, tenant_scope? }
→ { k, candidates[{ entity_id (survivor at K), score, match: yes | no | unclear,
                    features[{id, value}], reasons[] }], nil: bool, policy: "policy@v" }
```

---

## 5. Design: the pipeline

```
  CT-F2-1 commits ──▶ [T] triggers: new mention · identity digest changed · evidence withdrawn · lock · type fix
        │                    (work item key = H(mention_key, identity digest, policy@v); idempotent)
        ▼
  [R] route by role:  subject (page/record) ─────────────┐        reference (inline/field) ─────────────┐
        ▼                                                ▼                                             ▼
  [B] blocking: union of typed routes over the index ─▶ ≤ 50 candidates (meta-blocking weight; stop keys purged)
        ▼
  [S0] rules: hard links (registry ids) · cannot-links · locks · do-not-resurrect ──▶ decide, or continue
  [S1] FS weights + TF adjustment vs candidate profiles ──▶ band: attach | uncertain | non-match
  [S2] uncertain subject mentions ──▶ verifier (CT-016; typed profiles + quoted spans; persisted) ──▶ band move
  [S3] still uncertain or high impact ──▶ review queue (CT-F3-8); else pending(ttl) ──▶ nil
        ▼
  [D] decision (conditional commit):
        attach / nil / pend ─▶ commutative; group commit per mention bucket ──▶ F4 incremental statement build
        mint ─▶ strong-key index CAS + id registry put-if-absent (keyed id)
        merge / split / move / unmerge ─▶ component re-clustering ─▶ ONE KE tx (2PC): identity rows + F4 rebuild + revisions
        ▼
  [O] outputs: CT-F3-4 events ─▶ I3 · Agent Monitors · FC-2 · alias dictionary (daily) · entity-link rows (per K_n)
  side lanes: [P] profile + blocking-index maintenance (async, versioned) · [C] touched-component reconcile ·
              [X] weekly / policy-change batch base ─▶ shadow ─▶ F6 gates ─▶ promotion (D9) · [H] review loop ─▶ locks
```

---

## 6. Decisions

### D1 — Two problems, one decision model: subject linkage and reference linking, both entity-centric, with NIL and pending as outcomes

**Decision.**
1. Each CT-F1-3 mention is resolved by exactly one policy, chosen by `role`:
   - `page_subject`/`record_subject` use **subject linkage**: record linkage over a rich identity profile.
   - `inline`/`field:*` use **reference linking**: a name, a type hint and context (the claim's subject entity, the page's host entity, co-mentions), with alias priors from CT-F3-6.
2. Both are **entity-centric**. A mention is scored against the identity profiles (§4.1) of candidate entities, and against pending/NIL mentions that share keys. It is never compared with every member mention. This is the real-time ER setting (F3) and the shape of AWS's `GetMatchId` and Senzing's "everything already known about that entity" (F12).
3. **Outcomes:** `attach(entity)`, `mint`, `nil` (not enough identity to decide; indexed so that later evidence can find it) and `pending(reason, ttl)` (awaiting the verifier, review or more evidence). Pending and NIL mentions contribute no claims to any statement. **Unresolved is unknown, not "different"** (INV-15).
4. **Reference mentions never mint or merge on their own.** A reference may mint only under a type rule that names enough corroboration. Example: publication authors with the same name key and ≥ 2 co-author or venue overlaps across independent records. A reference never satisfies the merge rule (D5) for two established entities.
5. **Profiles do not depend on truth.** Profiles aggregate member claims by provenance group, not F4's selected values, so F3 → F4 is a one-way dependency.

**Evidence class:** E4 (F3, F8, F12), E5 (populations N4).
**Options considered:**
- (a) periodic all-pairs dedup over mentions (classical record linkage, batch only);
- (b) entity-centric incremental resolution plus periodic batch reconcile (chosen);
- (c) one policy for both roles.

**Why not the others:**
- (a) cannot meet "minutes" (R4), and re-clusters 1.2×10¹¹ mentions to absorb 10⁴/s.
- (c) applies record-linkage thresholds to thin references. Either most references go NIL (employer ids disappear from payloads, F1 D6), or, with lowered thresholds, references bridge entities: "Apple" attaches to the wrong company and then pulls statements with it.

**Invariant:** INV-15; INV-F3-a (structural ops need subject-grade support).
**Failure mode:** **A profile drifts on one bad attach.** A wrong alias enters a profile and attracts further wrong attaches. *Mitigation:* an alias or domain joins the profile's matching features only with ≥ 2 independent provenance groups or a strong key. An attach whose only agreement is a support-1 profile feature is `pending`. The per-entity attach-rate anomaly is a CT-F3-9 alarm.
**Implication for the spec:** CT-F3-3 states; F2's `role` is the switch (30_F2 D7); F1 D6's "name only when unresolved" render rule covers NIL references.
**Outline delta:** EXTENDS DI-102 and DI-104 (two mention classes); CONFIRMS 29_F1 D1.

### D2 — Identifier semantics decide hard links, evidence and cannot-links

**Decision.** CT-F1-1's `identifier(scheme)` datatype gains ER declarations (CT-F3-2):

| Declaration | Values | Examples |
|---|---|---|
| `uniqueness` | `one_entity_per_value` · `many` | DOI, ORCID, LEI, national registry ids → one; a business phone → many |
| `reuse` | `never` · `after_expiry` | DOI, ORCID, LEI → never; domains, phone numbers, tickers, social handles → after expiry |
| `per_entity` | `single` · `multi` | ORCID → single; domains → multi |
| `authority` | `registry_issued` · `platform` · `self_asserted` · `derived` | LEI and DOI · platform profile URLs · `sameAs` in markup · domain derived from a homepage URL |
| `shared_host` | list | platform and hosting domains (code hosts, social networks, blog platforms) are never organization identity; their path may be a platform identifier |

**Match effects:**
- **Hard link** (merge-grade): the same value of a `registry_issued`, `one_entity_per_value`, `never`-reused id, with overlapping validity.
- **Cannot-link:** different values of a `single`-per-entity unique scheme at overlapping valid times, e.g. two ORCIDs or two LEIs that do not stand in a DUPLICATE relation.
- **Strong evidence:** a shared `platform` id, or an owned registrable domain within its validity window.
- **Weak evidence only:** `self_asserted` ids and `reuse = after_expiry` values outside a common window.

**Registry statuses:** an LEI with status DUPLICATE is a hard link to its surviving LEI. A `SuccessorLEI` under CORPORATE_ACTION is a relation, never identity (F11; D10).

**Domain ownership roles:** a registrable domain maps to the entity whose `domain` statement holds it with `role = primary`, usually the parent. A subsidiary holds it only through its own subdomain or path, or its own primary statement. This is the mechanism that avoids Exa's documented subsidiary resolution (F2) when the parent is the intent.

**A strong-key uniqueness index** `(scheme, value, valid) → entity` is maintained transactionally. Mints and attaches are conditional on it (D7).

**Evidence class:** E4 (F11), E2 (F2), E5 (DI-108's phone-based false merge).
**Options considered:**
- (a) every identifier is an exact join key;
- (b) identifiers are ordinary similarity features;
- (c) declared scheme semantics (chosen).

**Why not the others:**
- (a) merges through reused or shared values: expired and re-registered domains, a chain's central phone number (DI-108), platform hosts.
- (b) gives up the cheapest high-precision decisions, and the cannot-link power of conflicting unique ids, which is the main defence against bridges (D5).

**Invariant:** INV-F3-a; INV-7 (validity uses stated valid time or witness time, never crawl time as validity, INV-F1-e).
**Failure mode:** **A domain changes hands.** An expired domain is re-registered by an unrelated company, and the old and new organisations merge. *Mitigation:* domains are `after_expiry`. A discontinuity (a vendor registrant change, a homepage simhash and name shift, a gap in witnesses longer than G = 180 days, PROPOSED) closes the old validity interval. A domain alone never links across a closed interval.
**Implication for the spec:** F1's registry gains the fields; D2's identifier mentions (22_D2 §7.6) feed the strong routes; F2 emits identifier claims only from subject positions (30_F2 D7).
**Outline delta:** EXTENDS 29_F1 D3; EXTENDS DI-102.

### D3 — Candidate generation: a typed union of routes, frequency caps, and recall measured on its own

**Decision.**
1. **At least three routes per type, unioned** (F6: "at least one of your blocking rules"; strict rules over loose ones):

| Type | Routes |
|---|---|
| organization | registry ids, LEI, Wikidata-style ids · owned registrable domain (shared hosts excluded) · (legal-name key with legal suffixes stripped, country) · name q-gram/phonetic key · ANN over entity vectors (CT-016) |
| person | ORCID, platform profile URLs · (family-name key, given initial, affiliation entity) · (name key, geo cell) · co-author or co-affiliation overlap · ANN |
| publication | DOI, arXiv, PMID, ISBN · (title key, year ± 1, first-author family-name key) · ANN on title |
| place | vendor and map-provider ids · (geo cell, name key) · normalised address · business phone (TF-adjusted; `many`, reusable) |

2. **Frequency caps.** A key whose posting list exceeds `B_max` (1,000 entities online, 10⁴ in batch; PROPOSED) is a **stop key** on its own (Block Purging, F3). It is used only inside a composite key. Each mention keeps at most `c_max` = 50 candidates (mean ≈ 20), ranked by meta-blocking weight Σ IDF(shared keys) (F3).
3. **The index** (§4.2) is a rebuildable, watermarked KE projection.
4. **Recall is measured apart from matching** (DI-102):
   - pair completeness per route and for the union, on F6's audited labels;
   - **silver positives**: mention pairs that share a registry-issued id, re-run with that id's route masked ("leave-one-route-out"). This estimates the recall of the remaining routes for mentions that carry no id. Its bias (mentions with ids are not representative) is stated in the telemetry.
5. **Batch skew** (GAP-L2-2): compute the block-size histogram first; partition comparisons, not blocks (BlockSplit/PairRange-style, F4); alarm on stragglers.

**Evidence class:** E4 (F3, F4, F5, F6), E5.
**Options considered:**
- (a) one blocking key per type;
- (b) schema-agnostic token blocking plus meta-blocking only;
- (c) ANN only;
- (d) a typed union with caps (chosen).

**Why not the others:**
- (a) bounds ER recall by one key's errors.
- (b) is the generic method, but it spends comparisons on stop tokens and cannot use identifier semantics (D2).
- (c) misses exact-identifier and rare-token matches and makes recall hard to attribute. F5's evidence is that the union is complementary.

**Invariant:** bounded cost (no unbounded block); INV-F3-a (strong routes carry merge-grade links).
**Failure mode:** **K-F7: a skewed block** (a common person name, a legal suffix, a platform host). *Detect:* the block-size histogram and the straggler alarm. *Recover:* composite keys, a sorted-neighbourhood window inside the block, and a stated recall loss in CT-F3-9.
**Implication for the spec:** CT-F3-1 routes; F5 builds the projection; X3 compares ANN engines for the route.
**Outline delta:** CONFIRMS DI-102; DISCHARGES GAP-L2-2 (F3 part).

### D4 — Scoring: a four-stage cascade with three outcomes and cost-derived thresholds

**Decision.**
1. **Stage 0, rules.**
   - Hard links (D2).
   - Cannot-links: type incompatibility; conflicting unique ids; incompatible dates (birth-year ranges, founding years beyond a tolerance); place distance above the category's `d_max`; an existing parent or subsidiary relation between the two organisations; locks (D11); do-not-resurrect (D13).
2. **Stage 1, Fellegi–Sunter weights** (F6).
   - Per type, 8–12 comparisons with 3–5 levels each (exact · fuzzy · embedding-cosine band · different · missing).
   - TF adjustments for names and phones.
   - Correlated comparisons are grouped into one joint comparison: an organisation's name and domain-label, for example.
   - Entity-centric comparison takes, per comparison, the best-agreeing profile value, weighted by its support.
   - m is fitted by EM on unlabelled pairs, and u by random sampling. That is ≈ 300 scalars per type, versioned in `policy@v`. HD-9 status: scalar fitting under Q-38/G1 B15, pending q_candidate 1.
3. **Bands from measured precision.**
   - F6 measures precision per weight band on audited samples. A band attaches when its measured precision is ≥ τ_T.
   - τ_T comes from the type's cost ratio r = c(false merge)/c(false split): attach when P(match) ≥ r/(1+r). Persons r = 10 → 0.91; organisations 5 → 0.83; publications and places 3 → 0.75 (PROPOSED).
   - Non-match when P(match) ≤ τ_lo (0.05, PROPOSED). In between is uncertain.
4. **Stage 2, verifier.** It runs on uncertain *subject* mentions only.
   - It is an off-the-shelf model in the write pool (CT-016).
   - Input: two typed profiles serialised from claims, plus ≤ 3 quoted evidence spans per side. Never raw HTML.
   - Output: an enum `{same, different, unclear}` plus closed reason codes, with temperature 0.
   - The judgment is persisted, keyed by `(profile digests, prompt@v, model@v)` (DI-103; INV-2).
   - Budget: ≤ 5% of work items, ≈ 14 GPUs (§1).
   - The verifier may move an uncertain attach to attach or to non-match. For structural operations it only **nominates** (D5).
   - The prompt carries the type's matching rules, which F9 shows can help smaller models on some datasets (a per-model, per-type measurement, not a given).
5. **Stage 3, review.** High-impact items go to review (D11). Otherwise they go `pending(ttl)` and then `nil`, never to a forced attach (F12's "invisible false positive").

**Evidence class:** E4 (F6, F9, F12), E5.
**Options considered:**
- (a) rules only;
- (b) a trained matcher (a fine-tuned PLM or LLM; F9 reports fine-tuning gains);
- (c) an LLM on every candidate pair;
- (d) the cascade (chosen).

**Why not the others:**
- (a) gives brittle recall and no calibrated middle.
- (b) is excluded by HD-9.
- (c) costs ≈ 3,400 GPUs (§1), about 12× the extraction pool, and is prompt-sensitive per dataset (F9).

**Invariant:** INV-F3-b (persisted and replayable), INV-6 (verifier reservations charged to `owner = ke_construction/er`), INV-15 (`unclear` is not `different`).
**Failure mode:** **FS independence is violated.** Correlated features double-count, the weights become overconfident, and false merges appear in the top band. *Mitigation:* bands are set on measured precision, not on the posterior; correlated comparisons are joint; F6 slices by type, source class and band; a precision drop in a band raises its floor automatically, by policy, until review.
**Implication for the spec:** CT-F3-1 carries the scalars, ratios and bands; E3 schedules verifier batches as a class (CT-F2-6 quotas); F6 measures band precision.
**Outline delta:** CONFIRMS DI-103; EXTENDS it with cost-derived thresholds and band calibration.

### D5 — Clustering without trusting transitive bridges

**Decision.**
1. **Clusters are entities**, and merges and splits are explicit, scored, recorded decisions. Connected components over match edges are never the clustering (F7).
2. **The merge rule.** Two established entities A and B (each with ≥ 1 subject mention) merge only if **all** of these hold:
   - (i) no cannot-link between their profiles and no lock against the merge;
   - (ii) the cluster-level average-linkage weight over evaluated cross pairs (mention signatures × profiles) is ≥ τ_merge, one band above τ_T;
   - (iii) **breadth**: ≥ 2 independent provenance groups contribute cross support, or one hard link (D2);
   - (iv) the **size guard**: if |A ∪ B| would exceed the type's alarm size (persons 10⁴ mention signatures, PROPOSED), or either entity is prominent (top 10⁷ by exposure), the merge goes to review;
   - (v) the pair is not inside the anti-flap cooldown of an earlier unmerge (30 days, PROPOSED) unless a new provenance group appears.
3. **The bridge check.** If the only support crossing the cut between A and B is a bridge edge (F7), the merge stays `pending`, whatever the verifier says.
4. **The split rule.** When an entity's cohesion drops (evidence withdrawn, a cannot-link discovered, a lock added), the component is re-clustered with greedy split and move (F8). The objective is the correlation-clustering penalty with weights as edge costs. A split happens only if the penalty improves by a margin δ. This is the hysteresis: τ_split < τ_merge.
5. **Scope of re-clustering.** A component is the entity plus every entity within one uncertain-band edge or sharing a strong key, at most 50 entities and 10⁴ signatures. Anything larger goes to the batch lane. Mentions are first collapsed into **signatures** (identical identity features from one provenance group), so a hub re-clusters in O(signatures), not O(10⁶ mentions).

**Evidence class:** E4 (F7, F8), E5 (DI-104).
**Options considered:**
- (a) transitive closure over thresholded edges;
- (b) global correlation clustering;
- (c) hierarchical clustering with centroid or average linkage (dedupe);
- (d) Markov clustering;
- (e) entity-centric assignment with an explicit merge rule plus local greedy re-clustering (chosen).

**Why not the others:**
- (a) gives poor clusters (F7) and produces single-bridge giant clusters (K-F4).
- (b) is NP-hard, infeasible globally at 10¹¹, and not more accurate in F7's study. It survives as the local objective.
- (c) is good locally, and its average linkage is the merge criterion in (ii).
- (d) was accurate and efficient in F7 but is a batch method. It is an X3 candidate for the batch lane (D9).

**Invariant:** INV-F3-a; INV-9.
**Failure mode:** **K-F4: a bridge merge.** An aggregator page lists two people's affiliations as one, and the two persons merge. *Detect:* a cluster-size jump, temporal or type conflicts in the merged profile, bridge counts in CT-F3-9. *Recover:* an `unmerge` decision (D6) makes both ids live again; a cannot-link lock follows if review confirms. *Invariant kept:* INV-9, INV-5.
**Implication for the spec:** CT-F3-1 holds τ_merge, δ, the cooldown and the size guards; F6 tracks size distributions and bridges.
**Outline delta:** CONFIRMS DI-104 with a concrete, testable rule.

### D6 — Identity decisions are data: the decision log, memberships, a one-hop redirect layer and atomic structural commits

**Decision.**
1. **Every outcome change is a decision row** (§4.5). Its id is deterministic in its inputs and policy, and no-op re-evaluations write nothing.
2. **A membership points at the id a mention was attached to. A merge is a redirect row** `loser → survivor`. The **effective entity** of a mention at T is `redirect*(membership.entity_id)` at T.
   - Redirects stay **one hop**: when B merges into C, every row X → B is rewritten X → C in the same transaction. The set of ids that redirect into one survivor is small: Wikidata cleans double redirects the same way (F10).
   - The transaction also checks acyclicity.
3. **Costs.**
   - A merge is O(1) identity rows plus the survivor's statement rebuild.
   - An **unmerge** closes the redirect, so the loser is live again with its memberships intact (11_B1 D13).
   - A **split** moves memberships of the moved signatures only.
4. **Atomicity.**
   - A structural decision (merge, unmerge, split, move, type correction) commits in **one KE transaction at one `ts_c`**. The transaction holds the identity rows, F4's rebuilt statements for every affected entity, and the new revisions (status `merged_into` or `split`), using 14_B3 D8's primary-record 2PC across the entity buckets (2–3 participants).
   - Attaches commit alone, as commutative operations (D8), and F4's incremental statement build absorbs the new member's claims in a later transaction.
   - Readers never read memberships directly: entity-side visibility is statements and revisions. So attach-then-build is lag, not a torn read.
5. **Inbound references** are relation statements on *other* entities whose object is the loser.
   - They are canonicalised through the redirect closure at statement build (F4 groups by effective object id) and at read (F5/H5).
   - A background compaction rewrites them after a cool-down (7 days, PROPOSED), as Wikidata delays rewriting "to allow a merge to be easily reverted" (F10).

**Evidence class:** E4 (F10), E5 (DI-105, A6-080; 14_B3 D8, D12).
**Options considered:**
- (a) rewrite every membership of the loser on merge (F1 §3.4 read literally);
- (b) redirect indirection (chosen);
- (c) union-find parent pointers on mutable entity records, with no decision log.

**Why not the others:**
- (a) is O(mentions of the loser) across mention buckets: ≈ 28 on average, but 10⁶+ for hubs. Every unmerge repeats it, and the inbound-reference rewrites on other entities are O(in-degree).
- (c) cannot undo a merge (DI-104) and loses attribution (INV-5).

**Invariant:** INV-9 ("resolution is evaluated at the bound KE version", through versioned redirects); INV-11 (one `ts_c`); INV-13; INV-16; **INV-F3-f** (one hop, acyclic).
**Failure mode:**
- **FS-11: a torn merge** (the graph shows the survivor, full-text still the loser). *Mitigation:* one `ts_c`; projections apply in `ts` order; candidates are validated at `t` (14_B3 D8).
- **A redirect cycle** from concurrent opposite merges. *Mitigation:* structural decisions are conditional on the redirect rows they read, and the acyclicity check is inside the transaction.

**Implication for the spec:** **CF-F3-1:** F1 D1's join becomes `claim ⋈ membership ⋈ redirect*` at one T. INV-F1-a holds unchanged (no entity ids in claims). F5 applies the closure in every plan; H5 renders the survivor plus `resolvedFrom` (11_B1 D13).
**Outline delta:** REFINES 29_F1 D1 and §3.4; CONFIRMS DI-105; CONFIRMS 14_B3 D8 step 2.

### D7 — Stable ids: keyed minting, the survivor rule, the split primary and id inheritance on re-runs

**Decision.**
1. **Minting.** `<opaque>` = base62 of the first 66 bits of H(namespace, mint key, registry epoch). The **mint key** is the sorted anchor mention keys of the new cluster.
   - The id is written put-if-absent into the id registry. On a collision (≈ 0.24 expected pairs at 3×10⁹ with 64 bits, 29_F1 D6), a counter enters the hash and is recorded.
   - The format is F1 D6's (11 base62 characters). Only the source of the bits changes, from random to keyed, so a replayed decision or a rebuilt base mints the **same** id (INV-2).
   - A mint is conditional on the strong-key index (D2). If a live entity already holds one of the mint's strong keys, the decision becomes an attach.
2. **The mint lane.** Pending and NIL subject mentions are routed by their strongest blocking key, so co-referent new mentions that arrive together serialise. The duplicate-mint races that remain merge later at O(1) cost (D6).
3. **The survivor** is the **oldest-minted** id (minimum mint `ts`, then lexicographic order) unless a lock names another. This is deterministic and independent of arrival order, and matches Wikidata's "lowest Q####" tie rule (F10). Losers redirect and are never reused (INV-9).
4. **The split primary.** The original id stays with the sub-cluster that holds the larger share of its **anchor weight**: founding mentions, locked must-links and strong keys. Ties go to the earliest-attached member. Other sub-clusters get keyed new ids. There is no dual redirect (DI-105). `EntitySplit{original, new[]}` lets consumers re-resolve their own items.
5. **Inheritance on re-runs** (D9). Each old id goes to the new cluster holding the plurality of its anchor weight. If a cluster receives several old ids, it keeps the oldest and the others redirect to it. Clusters with no inherited id mint keyed ids. The diff (mints, merges, splits, moves and **id moves**: an id whose plurality anchor set changed by more than 50%) is reported and gated.

**Evidence class:** E4 (F10, F11), E2 (11_B1 D13), E5.
**Options considered:**
- For the survivor: (a) oldest; (b) most-referenced (Wikidata's primary rule); (c) largest cluster.
- For the id bits: random or keyed.

**Why not the others:**
- (b) depends on usage counts that move with time and replay order, so it is non-deterministic unless pinned. Redirects are cheap here (D6), so saving redirect traffic is not worth losing determinism.
- (c) flips as clusters grow.
- Random bits mean a rebuilt base or a replayed mint mints a different id, so one entity has two ids across replays (INV-2, INV-9).

**Invariant:** INV-9, INV-2, INV-16; INV-F3-b.
**Failure mode:** **A policy re-run silently moves ids.** A popular id ends up denoting a different real entity. *Detect:* the id-move count and exposure-weighted churn in the re-run diff. *Recover:* the gate rejects the base, and the current base stays.
**Implication for the spec:** **CF-F3-2** refines 29_F1 D6 to keyed bits. REQ-B1-28 and REQ-B1-29 are satisfied.
**Outline delta:** REFINES 29_F1 D6; CONFIRMS DI-105, DI-176.

### D8 — Incremental ER under continuous change

**Decision.**
1. **Triggers become work items** (CT-F3-10), idempotent on `H(mention_key, identity digest, policy@v)`:
   - a new mention;
   - a change in a mention's identity-feature digest (identity predicates only, by policy);
   - retraction or withdrawal of identity evidence;
   - source suppression;
   - a lock or unlock;
   - a type correction;
   - a policy change, which goes to the batch lane (D9).
2. **Two operation classes.**
   - **Attach, nil and pend are commutative** with one another on the same entity. They are conditional only on the target's *status version*: live, not suppressed, no new lock. They are not conditional on its member list, so 10³ concurrent attaches to one hub do not conflict.
   - **Structural operations** (merge, split, move, unmerge, mint) are conditional on the structure versions of every entity they read, as 14_B3 D12 requires for ER, and retry on conflict.
3. **Profiles** are derived asynchronously and versioned. Each decision records the profile version it read.
4. **Evidence withdrawal** recomputes the cohesion of the affected entity. Below τ_split, the component is re-clustered (D5.4). A merge is never left standing on vanished evidence (DI-104).
5. **Convergence** is bounded and measured, not assumed. Incremental greedy linkage depends on order (F8; DI-105).
   - (i) A component that accumulates k decisions (5, PROPOSED) is re-clustered with the batch algorithm on its subgraph; F8's locality result makes that the right scope.
   - (ii) A full base re-run happens every 7 days (PROPOSED) and on every policy change (D9).
   - (iii) F6 tracks **incremental-vs-batch disagreement**: pairwise F1 between the live clustering and the re-run at the same cut. It has a gate.
6. **Lane L9: mention committed → resolution committed.** PROPOSED targets:
   - automatic bands: p50 ≤ 30 s, p99 ≤ 5 min;
   - verifier band: p99 ≤ 30 min;
   - structural re-clustering: p99 ≤ 60 min;
   - review: no SLO, but counted.

   Claims of mentions that are already attached skip ER entirely. They take L8 (30_F2) plus the statement build plus L6.
7. **Hysteresis and rate limits.** τ_split < τ_merge; the unmerge cooldown (D5); at most 3 structural operations per entity per day (PROPOSED), beyond which the entity goes to review.

**Evidence class:** E4 (F8, F12), E5 (14_B3 D12; 30_F2 L8).
**Options considered:**
- (a) nightly batch only;
- (b) naive incremental, merge-only;
- (c) incremental merge, split and move plus periodic batch (chosen);
- (d) a single owner (actor) per component.

**Why not the others:**
- (a) misses "minutes" (R4).
- (b) has the worst quality, and its mistakes accumulate (F8).
- (d) does not fit, because components are unknown before candidate generation and change shape with every merge. OCC with commutative attaches gives the same safety without re-partitioning (14_B3 D8 allows either).

**Invariant:** INV-13, INV-16, INV-2. Schedule independence (REQ-A6-13) holds for **effects** and **at base promotion**. Between promotions, the live clustering differs from the batch base by at most the measured disagreement (CF-F3-3).
**Failure mode:** **Flapping.** Two sources alternate, and the entity merges and unmerges repeatedly. *Detect:* the flap counter (an unmerge within 30 days of a merge). *Recover:* cooldown, then review, then a lock.
**Implication for the spec:** CT-F3-10; E3/E4 schedule the lanes; F6 owns the disagreement gate; the lane registry gains L9 (coordinator).
**Outline delta:** EXTENDS 14_B3 D12 (commutative attach); CF-F3-3 scopes REQ-A6-13 for ER.

### D9 — Bulk and policy-change ER: a base build and promotion

**Decision.**
1. **Batch ER over a KE cut c** covers onboarding a dataset (30_F2 D10) and every policy change (routes, FS scalars, thresholds, verifier prompt or model):
   - skew-aware blocking (D3);
   - scoring (D4), reusing persisted verifier judgments;
   - constrained clustering that honours locks and cannot-links;
   - id inheritance (D7.5) and the diff;
   - a shadow scope;
   - F6 gates: golden-set pairwise precision and recall, a false-merge audit of a stratified sample of the diff's merges, id churn, incremental-vs-batch disagreement;
   - **promotion** (14_B3 D8 step 5): catch-up **re-resolves the mentions touched in (c, now] under the new policy**, then a CAS.
2. **Costs.**
   - A full re-run at the design point takes ≈ 1.2×10¹² comparisons and ≈ 2×10⁴ vCPU-h (≈ $0.9k; ≈ 10 h on 2,000 vCPU). Policy changes are therefore full re-runs.
   - A threshold change re-adjudicates only the pairs that enter the band. A verifier-model change is the expensive case (≈ 3.4×10⁴ GPU-h cold, ≈ $232k) and is rolled out by type and slice.
3. **Onboarding 10⁹ records** takes ≈ 170 vCPU-h plus ≈ 281 GPU-h of verifier time, ≈ 7 h on the extraction pool's 15% reserve. The "days" target is dominated by mapping and audit (30_F2 D10), not by ER compute.
4. **A large diff needs review before promotion.** That means more than 0.1% of entities merged or split, or any structural operation on a prominent entity. A stratified sample of the diff is reviewed first.

**Evidence class:** E4 (F4, F12: AWS bulk vs incremental), E3 (N12), E5.
**Options considered:**
- (a) apply policy changes incrementally, re-resolving on touch;
- (b) a batch base plus promotion (chosen);
- (c) a separate ER store merged later.

**Why not the others:**
- (a) leaves the corpus under mixed policies for months and makes F6 attribution impossible.
- (c) creates a second system of record (29_F1 D8; 30_F2 D10 (c)).

**Invariant:** INV-3, INV-12, INV-2.
**Failure mode:** **K-F13: a mass merge from a bridging vendor dataset.** A vendor's "parent company" column is mapped as identity. *Detect:* the diff's merge count exceeds the gate. *Recover:* reject the base and quarantine the mapping (30_F2 D8). *Invariant kept:* INV-3.
**Implication for the spec:** E2/E3 run batch ER; F6 owns the gates; X3 compares batch engines (dataflow engines, MCL implementations).
**Outline delta:** CONFIRMS 14_B3 D8 step 5 ("an ER-policy re-run produce[s] a new base").

### D10 — Real-world change is not identity change

**Decision.**
- **Identity merges are only for "always the same entity"**: duplicate registrations, duplicate extractions, two profiles of one person.
- **Real-world events are relations or statements with valid time:**
  - acquisition or merger → an `acquired_by` or `merged_into_org` relation plus an `operating_status` statement;
  - rename → a `name` statement with a valid interval on the same id;
  - spin-off → a new entity plus `spun_off_from`;
  - a person's name change → the same id;
  - a place that moves → the same id with a new location, whereas a new branch is a new entity (DI-108).
- **A type correction** is a `type_correction` decision, and the namespace stays frozen (29_F1 D6).
- **Identity predicates are not extractable.** `same_as`-style predicates are not in LLM task templates (30_F2 D5's closed enums). Identity comes only from identifiers and profile agreement.
- GLEIF draws the same line between DUPLICATE and MERGED or CORPORATE_ACTION with a successor LEI (F11).

**Evidence class:** E4 (F11), E5.
**Options considered:** (a) treat a corporate merger as an ER merge; (b) a relation with valid time (chosen).
**Why not the others:** (a) erases the acquired company's history into the parent's. An Agent Monitor or Webset on the acquired company would silently redirect, and claims about B would be attributed to A (INV-5).
**Invariant:** **INV-F3-g**; INV-5; INV-7.
**Failure mode:** **An extractor turns "X is now part of Y" into identity.** *Mitigation:* no identity predicate in templates; a lint on registry activation; the acquisition fixture in REQ-F3-24.
**Implication for the spec:** F1's registry carries the event and relation predicates; F4 handles `operating_status`; F5 can render "acquired by" in payload views.
**Outline delta:** EXTENDS 29_F1 D2.

### D11 — Human review hooks: a prioritised queue, locks as constraints, audits as labels

**Decision.**
1. **Queue items** (CT-F3-8):
   - escalations: structural operations over the size guard or on prominent entities; cannot-link conflicts with high weights; verifier–FS disagreement in the merge band; `unclear` verdicts on prominent targets;
   - stratified audit samples for F6;
   - external correction requests, from entity owners and, through K3, from data subjects;
   - tenant feedback (Webset duplicates), as a low-trust signal.
2. **Priority** = expected loss = P(error) × impact, where impact is exposure (served references, Webset and Monitor subscriptions) and prominence, aged.
3. **Outcomes are `human_review` decisions.** They are must-link or cannot-link **locks** (mention–entity or entity–entity), a survivor choice, or split assignments, each with a reason code, a scope, an optional expiry and a pseudonymous reviewer id.
   - **Locks are hard constraints for every automatic path, batch re-runs included** (INV-F3-c).
   - Contradicting evidence opens a re-review item. It never overrides the lock.
4. **Presentation.** The reviewer sees the claims' spans and citations (INV-5), the per-comparison weights (a waterfall), the verifier's reason codes and the component graph with its bridges.
5. **Capacity.** ≈ 10⁴ reviews/day (hypothetical) against ≈ 8.6×10⁸ changed decisions/day is ≈ 1.2×10⁻⁵, or ≈ 4.5% of structural decisions. The allocation is ≈ 40% escalations, 40% audits and 20% corrections. Humans set constraints and labels and never sit on L9's automatic bands. A pending item unreviewed past its TTL becomes `nil`, never a forced attach.
6. **Staffing and the review UI are out of scope** (meta-plan §3.7 non-goal). The interface is in scope (q_candidate 3).

**Evidence class:** E4 (F12: the reconciliation `match` and features; F7: bridges as review cues), E5 (DI-103, DI-153).
**Options considered:** (a) no human loop; (b) humans approve every merge; (c) a targeted queue plus locks (chosen).
**Why not the others:**
- (a) leaves no recovery path for systematic errors and no labels for F6.
- (b) needs ≈ 2.2×10⁵ approvals/day, about 22× the assumed capacity.

**Invariant:** INV-F3-c; INV-5.
**Failure mode:** **Lock rot.** An old cannot-link blocks a correct later merge, for example two profiles that a person later links. *Mitigation:* every lock records its evidence snapshot; new strong evidence, such as a hard link, opens a re-review; a lock is removed only by review.
**Implication for the spec:** CT-F3-8; K3 handles data-subject requests; F6 designs the sampling.
**Outline delta:** EXTENDS DI-103 (review as a constraint source).

### D12 — Read-side identity: the Resolve API, the alias dictionary and the entity-link rows

**Decision.**
1. **Resolve** (CT-F3-5, §4.7).
   - It is read-only and binds K (`t_safe` or a pinned K). It runs the same `policy@v` stages 0–1 as construction, with no verifier (latency): an uncertain result returns `match: unclear`.
   - **It never mints and never writes** (INV-F3-d). A NIL result may come back into the system only as an HD-8 observation (C3), at lower trust.
   - It enforces the deny set (INV-4), applies the tenant overlay at C3 (INV-10), and returns survivor ids at K.
   - Consumers: I3 (Webset item dedup "on entity identity"; imports URL → entity; 11_B1 §4.6), Agent Monitors (`{name, domain, description}` → `canonicalEntityId`; 11_B1 §4.15) and I4 tools.
   - Targets (PROPOSED): p50 ≤ 20 ms, p99 ≤ 100 ms; 2×10³ queries/s mean and 5×10³ peak, counted as a KE plan shape (OQ-F3-4).
   - Domain inputs follow D2's ownership roles. A registrable domain returns its primary holder first, with subsidiaries as further candidates whose `reasons` say `subsidiary_of`.
2. **The alias dictionary** (CT-F3-6 = CT-D2-05).
   - It is built from the labels and aliases of live entities (survivors only).
   - `prior` = P(entity | alias), counted from resolved mentions by provenance group. `ambiguity` = the number of entities above a prior floor.
   - It is versioned on a KE cut, published daily and also after large merges or splits, with a hot tier of ≤ 10⁷ aliases per worker (REQ-D2-23) and a long-tail tier.
   - This answers OQ-D2-5 and the first half of OQ-F2-3.
3. **Entity-link rows** (CT-F3-7) per `doc_key` at `K_n`:
   - the page-subject mention's effective entity (role `subject`);
   - identifier mentions resolved through the strong-key index (role `mention`);
   - gazetteer hits with `ambiguity = 1` and prior ≥ 0.9 (role `mention`, with confidence).

   G5 publishes them as a release view (14_B3 D9).
4. **Page-subject blocking-key ranking** (the second half of OQ-F2-3), strongest first:
   - identifiers in subject positions;
   - the page's own platform profile URL (persons);
   - the owned registrable domain (organisation homepages, never shared hosts);
   - site-name or title tokens plus the type hint;
   - ANN.

**Evidence class:** E4 (F12), E2 (F2; 11_B1 §4.6, §4.15), E5.
**Options considered:** Resolve could run (a) over the web index (Search); (b) as a dedicated read-only KE plan (chosen); (c) synchronously on construction workers.
**Why not the others:**
- (a) is text retrieval: it cannot apply identifier semantics or cannot-links (12_B4 D8: typed predicates are never evaluated by text matching alone).
- (c) ties read latency to the write pool. Minting on read would also create shared ids from tenant input.

**Invariant:** INV-F3-d, INV-4, INV-9, INV-10.
**Failure mode:** **Tenant input poisons shared identity.** A customer's CSV with wrong domains creates or merges entities. *Mitigation:* Resolve is read-only; write-back is C3 HD-8 at lower trust and never meets the merge breadth rule on its own (D13).
**Implication for the spec:** F5 hosts the plan; I3 and I4 consume it; B2 adds the QPS; D2 consumes the dictionary; G5 publishes the rows.
**Outline delta:** RESOLVES OQ-D2-5 and OQ-F2-3; EXTENDS 11_B1 §4.6 and §4.15.

### D13 — Removal, privacy, tenancy, write-back and adversarial identity

**Decision.**
1. **Source suppression and vendor withdrawal.** The source's claims are withdrawn (F1 D10; 30_F2 D8), so its identity evidence is withdrawn and cohesion is recomputed (D8.4), possibly into a split. Read-time hiding happens first, through statements' `support_sources`.
2. **Entity erasure** (K3).
   - The entity is suppressed and its id stays reserved (INV-9). Its memberships remain, in suppressed scope.
   - A **do-not-resurrect** tombstone keeps hashed strong identifiers and hashed (name key, qualifier) blocking keys.
   - A new mention that matches the tombstone at the type's τ, with ≥ 2 features beyond name, attaches to the suppressed entity and stays invisible. It never mints a fresh id (INV-F3-e).
   - Whether keeping those hashes is allowed is a privacy call (q_candidate 4).
3. **Persons.** No email or phone features or keys (REQ-F1-23). The cost ratio is 10. A merge never rests on the name alone: it needs ≥ 2 independent identity features beyond the name, or a hard link. Structural operations on prominent persons go to review.
4. **Tenancy (C3).** Tenant-scope mentions may attach to public entities only in a tenant overlay. They never change shared memberships, never mint shared ids and never count toward merge breadth (INV-10).
5. **Low-trust identity evidence.** `agent_job` write-back, `structured_markup` `sameAs`, and any third-party self-assertion can support attaches. Without another independent group, they never satisfy the breadth rule (D5.2 iii) for two established entities. This is the defence against **identity hijacking**: an SEO page claiming `sameAs` to a large company.
6. **Verifier safety.** Its inputs are typed profiles and quoted spans, with hidden text excluded (30_F2 D11), and its output is a closed enum. An injected "these are the same entity" inside a span cannot change the enum's meaning, and FS must also agree for any structural operation.

**Evidence class:** E5 (29_F1 D10; 30_F2 D11; 14_B3 D11), E6 (F12: Senzing's invisible false positives).
**Options considered:**
- (a) erase and forget, so a re-crawl re-mints;
- (b) block resolution for every mention with an erased name;
- (c) hashed tombstone keys matched at τ (chosen).

**Why not the others:**
- (a) resurrects an erased person under a new id.
- (b) over-blocks namesakes.

**Invariant:** INV-4, INV-10, INV-F3-e.
**Failure mode:** **A namesake is swallowed.** A different person with the same name and city as an erased person attaches to the suppressed entity and becomes invisible. *Mitigation:* a tombstone match needs the full τ_person and two features beyond the name. A false suppression can be reviewed through K3.
**Implication for the spec:** K3 owns the retention rules and the correction workflow; F6 audits tombstone matches.
**Outline delta:** EXTENDS 29_F1 D10 (do-not-resurrect by blocking keys).

### D14 — Telemetry and gates: F6 owns the gates, F3 emits what they need

**Decision.** CT-F3-9 emits, per (type, `policy@v`, route, band, source class, region):
- blocking pair completeness, from labels and silver positives, and the reduction ratio;
- band precision and recall, from audits;
- verifier–FS agreement and the verifier's precision on adversarial pairs (DI-103);
- NIL and pending rates, and pending age;
- mints, merges, splits, unmerges and flaps per day;
- component size distribution and bridge counts;
- incremental-vs-batch disagreement;
- id churn per re-run;
- L9 histograms;
- review overturn rate, the share of automatic decisions that reviewers reverse.

Every policy change passes a **frozen-cut** comparison (DI-153) before promotion: no golden-set precision loss above the floor in any type slice, the false-merge audit below its floor, id churn below its floor.

**Evidence class:** E4 (F3 metrics; F7 graph metrics), E3 (F1: "labeled evals for extraction and resolution"), E5.
**Options considered:** (a) gate on aggregate F1 only; (b) per-slice gates with structural-churn and id-churn floors (chosen).
**Why not the others:** (a) hides a person-slice regression behind organisation gains, and it misses id churn entirely.
**Invariant:** INV-8 (fail loud); INV-3 (a policy becomes visible only through a gated promotion).
**Failure mode:** **A metric is gamed by NIL.** Precision rises because the policy NILs more. *Mitigation:* the NIL rate and pair completeness are gated alongside precision.
**Implication for the spec:** F6 defines the gates and the samples; K1 hosts the frozen cuts; K2 alarms on L9.
**Outline delta:** EXTENDS DI-153 (ER-specific gates).

---

## 7. Worked example (fictional; extends 29_F1 §5 and 30_F2 §7)

1. **Subject linkage.** Northwind Labs' homepage gives a page-subject mention M1. Its blocking keys are the owned domain `northwind.example` and the legal-name key "northwind labs" with country US. A vendor record gives M2, carrying a registry id R and the same domain.
   - Stage 0 finds no hard link, because the homepage carries no registry id.
   - Stage 1 scores the domain (owned, inside its validity) and the name key into the org attach band (measured precision 0.9 > τ_org 0.83).
   - M2 was minted first as `org/7Hq…`, keyed on M2's mention key, so M1 attaches to it, a commutative attach.
2. **A reference.** A person profile lists "worksFor: Northwind" as reference mention M3. The alias "northwind" has ambiguity 3, but the context (the profile links to `northwind.example`) moves it to attach. Without that context it would stay `nil`, and the view would render the name only (29_F1 D6).
3. **A duplicate mint and its merge.** A press release creates a page-subject mention M4 with only "Northwind Laboratories, Inc." and a city. It goes `pending`, and after its TTL with no candidate above τ_lo it mints `org/K2p…`. A month later a registry delivery links both domains under R, a hard link. The merge rule holds (no cannot-link, a hard link, below the size guard), so one KE transaction redirects `org/K2p…` → `org/7Hq…` (the older id), rebuilds the survivor's statements and writes two revisions. `EntityMerged` reaches I3, which merges two Webset items and emits a versioned correction (DI-145).
4. **An acquisition.** Northwind is acquired by Contoso. This is an `acquired_by` relation with a valid time, not a merge (D10). Both ids stay live, and an Agent Monitor on Northwind keeps working.
5. **A bridge.** An aggregator page lists "Dana Ito, CTO, Northwind" next to a profile URL that belongs to a different Dana Ito in Osaka. The cross support between the two Dana Itos is that single edge, and the birth-year ranges conflict. The merge is refused: a cannot-link, and a lone bridge (D5).

---

## 8. Trade-offs and alternatives

### 8.1 Clustering compared by mechanism

| Option | Mechanism | Resists bridges? | Incremental? | Reversible? | Cost at 10¹¹ mentions | Evidence | Verdict |
|---|---|---|---|---|---|---|---|
| Transitive closure (connected components) | union of thresholded edges | no: one edge joins two clusters | trivially | no (union-find) | linear | poor quality (F7) | **rejected** |
| CENTER / MERGE-CENTER (single pass) | assign to the first center seen in sorted edges | partly | order-dependent | no | linear | efficient, mid quality (F7) | not chosen |
| Correlation clustering | minimise disagreements | yes, by objective | greedy local versions (F8) | via decisions | NP-hard globally | not more accurate than simpler methods (F7) | **objective for local re-clustering** |
| Hierarchical (average or centroid linkage) | agglomerate on linkage | yes, needs broad support | local | via decisions | high globally | dedupe's choice (F7) | **merge criterion** (D5) |
| Markov clustering | random-walk flow | yes | batch | n/a | batch only | among the most accurate (F7) | **X3 option for the batch lane** |
| Entity-centric assignment + explicit merge rule + local greedy (chosen) | score against profiles; structural operations under rules | yes (breadth + bridge rule) | yes | yes (D6) | ≈ 45 vCPU online; ≈ 2×10⁴ vCPU-h per full re-run | F8, F12 | **chosen** |

### 8.2 Matchers compared

| Matcher | Labels needed | Precision control | Cost | HD-9 | Verdict |
|---|---|---|---|---|---|
| Rules only | none | high precision, low recall | ≈ 0 | ok | Stage 0 |
| Fellegi–Sunter + TF (EM-fitted scalars) | none (EM); audits for bands | via measured bands | ≈ μs per comparison | scalar fitting (q_candidate 1) | **Stage 1** |
| Fine-tuned PLM or LLM matchers | thousands of pairs (F9) | good in domain, brittle out of distribution (F9) | training pipeline | **excluded** | rejected |
| Zero-shot LLM, every pair | none | strong at large sizes, prompt-sensitive (F9) | ≈ 3,400 GPUs (§1) | ok | rejected on cost |
| LLM verifier on the uncertain band | prompt rules | nominates; persisted | ≈ 14 GPUs | ok | **Stage 2** |
| Human review | — | highest | ≈ 10⁴/day | ok | **Stage 3, locks** |

### 8.3 Architectures compared

| Architecture | Freshness | Quality over time | Cost | Evidence | Verdict |
|---|---|---|---|---|---|
| Batch only (nightly or weekly) | hours to days | consistent | cheap | AWS bulk mode (F12) | misses R4 |
| Naive incremental (merge-only) | minutes | degrades (F8) | cheap | F8 | rejected |
| Entity-centric incremental, revisiting decisions | seconds to minutes | good; order-dependent | modest | F8, F12 | **chosen**, plus a batch base |
| Single owner per component | minutes | good | re-partitioning on every merge | 14_B3 D8 option | not chosen (D8) |

### 8.4 How Exa appears to do it (comparison only; Q-14)

- **DISCLOSED in role text** (E3, 2026-06-14 / 2026-11-09; F1): ER "across billions of records (blocking, pairwise scoring, clustering)" into four canonical types; "one evidence-backed record each"; labelled resolution evals.
- **DISCLOSED** (E1, 2026-01-22; 2025-12-17; F2): "an ingestion pipeline optimized for entity matching" for companies; 50M+ people updates per week over 1B+ people.
- **DOCUMENTED** (E2, as of 2026-11-29; F2; CL-015; 09_A8 F10):
  - Websets imports resolve URLs to entity data, and one example resolves to a regional subsidiary;
  - duplicates between imports and discovery are "automatically handled";
  - entity ids are stable and carry a schema version;
  - Agent Monitors expose `canonicalEntityId` (SDK beta).
- **UNKNOWN:** blocking keys, matcher, clustering algorithm, id policy for merges and splits, incremental mechanics, the review process.

---

## 9. Failure modes and drills

| Drill | Inject | Detect | Recover | Invariant kept |
|---|---|---|---|---|
| F3-F1 Bridge merge (K-F4) | an aggregator page links two people's identities | size jump; conflicts in the merged profile; bridge count | unmerge decision; cannot-link lock | INV-9, INV-F3-a |
| F3-F2 Skewed block (K-F7) | a common name or legal suffix block of 10⁷ | block-size histogram; stragglers | stop key; composite key; split comparisons | bounded cost |
| F3-F3 Reused identifier | an expired domain re-registered by a new company | name and simhash shift on a shared domain; validity gap | close the old validity; unmerge | INV-7, INV-F3-a |
| F3-F4 Parent/subsidiary conflation | a group domain resolves to a regional subsidiary (cf. F2) | ownership-role mismatch; parent relation exists | primary-holder rule; cannot-link parent ≠ child | INV-5 |
| F3-F5 Acquisition merged as identity | an extractor emits `same_as` for "acquired by" | lint (no identity predicate in templates); merge-rate spike | revert by unmerge; relation instead | INV-F3-g |
| F3-F6 Flapping | two sources alternate | flap counter | cooldown → review → lock | INV-13 |
| F3-F7 Torn merge (FS-11) | a merge visible in the graph before full-text | property test at every `t_safe` | single `ts_c`; validation at `t` | INV-11, INV-3 |
| F3-F8 Duplicate or lost decision | a work item delivered twice; a crash after the decision | decision-id uniqueness; outbox replay | idempotent `decision_id`; outbox | INV-16 |
| F3-F9 Id churn on a re-run | new thresholds move a popular id | id-move count in the diff | gate rejects the base | INV-9 |
| F3-F10 Erased person resurrected | a re-crawl of an erased person's profile | tombstone match count | attach to the suppressed entity | INV-4, INV-F3-e |
| F3-F11 Identity hijack | a spam page asserts `sameAs` to a large company | low-trust-only merge nominations | breadth rule refuses; host flagged | INV-F3-a |
| F3-F12 Verifier injection or drift | quoted text "these are the same company"; model update | verifier–FS disagreement; adversarial-pair precision | structural operations need FS; pin and roll back `model@v` | INV-F3-b |
| F3-F13 Mass merge from bulk (K-F13) | a vendor parent column mapped as identity | diff merge count over the gate | reject the base; quarantine the mapping | INV-3 |
| F3-F14 Hot-entity contention | 10³/s attaches to one hub | OCC conflict rate | commutative attach on the status version | liveness |
| F3-F15 Redirect cycle | concurrent A→B and B→A merges | acyclicity check fails | conditional commit retries one; cycle refused | INV-F3-f |

---

## 10. Evolution: v0 → design point → 10×

- **v0 (X4 S1 "entities", one host; `entities` v0 = 10⁴).**
  - The same tables and decision log, an in-process blocking map, and rules plus FS with EM over the v0 corpus.
  - The verifier is optional and off by default, and component re-clustering runs inline.
  - A nightly batch base replaces the weekly one, and review is a CLI over the queue.
  - Resolve serves Websets dedup.
  - **Measure** the NIL share, the uncertain-band share, the subject/reference split, mint/merge/split rates and band precision (REQ-F3-35).
- **Design point.**
  - Sharded blocking and profile projections; online, verifier, structural and bulk lanes.
  - Weekly bases with promotion; L9 SLOs; Resolve replicated to read regions; the review queue and locks.
- **What changes at 10× mentions:**
  - more index shards;
  - a stricter `c_max` with more composite keys;
  - the verifier band shrinks as FS bands are refined, because tokens scale linearly;
  - batch re-runs take longer, so the cadence moves from weekly to fortnightly, with per-type bases.
- **What deliberately does not change:** the decision model, redirect indirection, keyed ids, the merge rule, locks.
- **Deliberately not built:** trained matchers (HD-9), global correlation clustering, human-in-the-loop on the automatic path, minting on read.

---

## 11. Invariants upheld and proposed

| INV | How F3 upholds it |
|---|---|
| INV-2 | decisions keyed by inputs and policy; keyed minting; persisted verifier judgments; a base build is a pure function of its cut |
| INV-3 | policy changes and bulk results are visible only through promotion; projections are watermarked |
| INV-4 | the deny set applies at resolution and in Resolve; do-not-resurrect; suppressed entities stay suppressed |
| INV-5 | every effective entity traces to a decision with inputs, weights, verifier artifact and reviewer, and through claims to observations |
| INV-6 | verifier and escalation reservations are charged to `ke_construction/er` |
| INV-7 | identifier validity uses stated or witness time, never crawl time as validity |
| INV-8 | gates and alarms on NIL, churn and disagreement; no silent policy change |
| INV-9 | ids are never reused; survivor rule; resolution at K through versioned redirects; unmerge revives |
| INV-10 | tenant scope is an overlay; it never touches shared identity |
| INV-11 | structural decisions land at one `ts_c` with their statements |
| INV-13 | memberships, redirects and mention states are versioned per key, in `ts` order |
| INV-15 | `pending`, `nil` and `unclear` are never "different" |
| INV-16 | idempotent work items and decisions; outbox events keyed by `decision_id` |
| **INV-F3-a…g** (proposed) | a: two established entities merge only with no cannot-link, τ_merge average linkage, ≥ 2 independent provenance groups or one hard link, and no contradicting lock · b: every identity change is a recorded decision with a deterministic id, and no-ops write nothing · c: locks dominate every automatic path · d: read paths never mint or write identity · e: a mention matching a suppressed entity's tombstone never mints · f: redirects are one hop and acyclic at every `ts` · g: real-world corporate actions, renames and relocations never produce identity merges |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (E3, 2026-06-14/11-09; F1): blocking, pairwise scoring, clustering into four canonical types, "one evidence-backed record each".
> - **DOCUMENTED** (E2; F2): Websets imports resolve URLs to entity data (one guide example landed on a regional subsidiary) and deduplicate automatically.
> - **UNKNOWN:** matcher, clustering algorithm, id policy, review loop.

---

## Open questions

**Returned as `q_candidates`:**
1. **HD-9 boundary for ER scoring.** Are EM-fitted Fellegi–Sunter m/u parameters (≈ 300 scalars per type), TF tables and band-calibration maps fitted on audit labels "configuration tuning" under Q-38/G1 B15? *Hedge used here:* yes. No model weights change, and the same reasoning as F2's q_candidate 2 applies. *Fallback:* hand-set weights from rules, with the verifier covering more of the band, which is costlier.
2. **Does G1 B8's ≤ 1.5B extraction cap bind the ER verifier?** May a small escalation band (≤ 0.5% of work items, ≈ 9×10⁹ tokens/day) use a larger off-the-shelf model through the LLM gateway (Q-30)? *Hedge used here:* the verifier uses the write pool's ≤ 1.5B class. Escalations go through the gateway, charged to KE construction, and are priced by K4. F9 shows that strong zero-shot matching was measured only on far larger models.
3. **Human review scope.** Confirm that F3 specifies the review *interface* (queue, locks, audit sampling, correction intake) while staffing and UI stay non-goals (meta-plan §3.7). Also confirm whether structural operations on prominent **person** entities require review at C0, or only from C1.
4. **Do-not-resurrect keys.** May hashed strong identifiers and hashed name-plus-qualifier keys of an **erased person** be retained so that a re-crawl does not re-mint them (D13)? *Hedge used here:* yes, minimal hashed keys under K3 retention rules. The alternative is accepting re-creation after erasure.
5. **(Coordinator)**
   - Adopt CF-F3-1 (redirect closure in the F1 join) and CF-F3-2 (keyed minting bits) as refinements of 29_F1.
   - Scope REQ-A6-13 for ER as in CF-F3-3.
   - Add lane L9 to 14_B3's lane registry, after F2's L8.

**For plane rows (not §Q):**
- **OQ-F3-1 (F4):** the statement build called inside structural transactions (the API, and the cost for hubs); grouping inbound relation statements by effective object id; how F4's copy groups relate to F3's provenance groups (kept independent here to avoid circularity).
- **OQ-F3-2 (F5):** the redirect closure in every plan and projection; the Resolve plan shape and its SLO; whether redirects live in RAM or behind a filter.
- **OQ-F3-3 (F6, K1):** band-precision sampling design, adversarial pair sets for the verifier, the incremental-vs-batch disagreement gate, the bias correction for silver positives.
- **OQ-F3-4 (B2):** fold the proposed `er_*` rows; add Resolve calls to `ke_qps` (+≈ 67% in calls; ≈ +20% in sub-requests, since a Resolve call is ≈ 4 sub-requests against ≈ 12 for a KE query); add the ER verifier GPU class to the write pool; add blocking index and profiles to `ke_hot_bytes` (+3.7%).
- **OQ-F3-5 (I3):** item reconciliation on `EntityMerged`/`EntitySplit` (DI-145 versioned corrections); `maxPeoplePerCompany` grouping through effective employer ids.
- **OQ-F3-6 (E3, X3):** batch engine and skew handling; MCL as a batch-lane option; ANN engine for the blocking route.
- **OQ-F3-7 (F1, F2):** identifier-scheme declarations per scheme, including whether ORCID deprecation behaves like a redirect (the ORCID source was INACCESSIBLE, F13); preprint versus published versions of publications (separate entities linked by `version_of`, PROPOSED).
- **OQ-F3-8 (K3):** the data-subject correction workflow and its link to review locks; tombstone retention.
- **OQ-F3-9 (G5):** the entity-link view as an optional or required release component, and its size per tier.

## Spec requirements emitted

1. **REQ-F3-01 (MUST)** Every mention is resolved by the subject-linkage or the reference-linking policy, selected by `role`, with outcomes `attach | mint | nil | pending`. Pending and NIL mentions contribute no claims to any statement, and neither counts as "different". *Acceptance:* a state-machine test; a lint finds no statement support from NIL mentions.
2. **REQ-F3-02 (MUST)** The registry declares for each identifier scheme `uniqueness`, `reuse`, `per_entity`, `authority` and the shared-host list, and match effects (hard link, cannot-link, strong or weak evidence) follow D2's table. A scheme without them cannot be activated. *Acceptance:* a registry lint; the reused-domain fixture (F3-F3).
3. **REQ-F3-03 (MUST)** A transactional strong-key uniqueness index exists, and every mint and attach is conditional on it. *Acceptance:* two concurrent mints sharing an ORCID yield one entity.
4. **REQ-F3-04 (MUST)** Each core type has ≥ 3 unioned blocking routes, a per-key cap `B_max`, a per-mention cap `c_max`, and a stop-key list maintained from frequency statistics. *Acceptance:* no probe returns more than `B_max` postings; the skew fixture stays bounded.
5. **REQ-F3-05 (MUST)** Blocking pair completeness is reported per route and for the union, on audited labels and on leave-one-route-out silver positives, with the bias stated. *Acceptance:* the CT-F3-9 dashboard; an F6 gate.
6. **REQ-F3-06 (MUST)** Batch ER partitions comparisons, not blocks, driven by a block-size histogram. *Acceptance:* on the skew fixture, the maximum worker load is ≤ 2× the mean.
7. **REQ-F3-07 (MUST)** Scoring runs in the order rules → FS weights with TF → verifier → review, with three outcomes. Bands come from measured precision and the per-type cost ratios declared in `policy@v`. *Acceptance:* a policy lint; a band-precision report per type.
8. **REQ-F3-08 (MUST)** No trained or fine-tuned matcher is used. FS parameters, TF tables and calibration maps are versioned scalar sets in `policy@v` (pending q_candidate 1). *Acceptance:* the model registry lists only off-the-shelf models for ER.
9. **REQ-F3-09 (MUST)** Verifier inputs are typed profiles plus quoted spans, never raw HTML. The output is a constrained enum, decoded at temperature 0. Judgments are persisted, keyed by (profile digests, `prompt@v`, `model@v`), and budget is reserved before the call. *Acceptance:* a replay reproduces every decision without a model call.
10. **REQ-F3-10 (MUST)** Verifier volume stays ≤ 5% of work items and escalation ≤ 0.5% (PROPOSED), both reported per type. *Acceptance:* the budget ledger.
11. **REQ-F3-11 (MUST)** Two established entities merge only under D5's rule (no cannot-link and no contrary lock; τ_merge average linkage; ≥ 2 independent provenance groups or one hard link; size guard; cooldown). A single-bridge nomination stays pending. *Acceptance:* the bridge fixture does not merge; the hard-link fixture does.
12. **REQ-F3-12 (MUST)** Splits come from local re-clustering with hysteresis (τ_split < τ_merge, margin δ). More than 3 structural operations per entity per day raises an alarm and a review item. *Acceptance:* the flap fixture converges with at most one merge and one unmerge.
13. **REQ-F3-13 (MUST)** Every identity change is a decision row with a deterministic `decision_id`, and no-op re-evaluations write nothing. *Acceptance:* a duplicated work item produces one decision; an unchanged re-evaluation produces none.
14. **REQ-F3-14 (MUST)** Merges are one-hop redirect rows, and effective entity = `redirect*(membership)` at T. Chains are path-compressed and cycles refused inside the transaction. *Acceptance:* A→B then B→C leaves A→C; the concurrent-cycle test refuses one side.
15. **REQ-F3-15 (MUST)** A structural decision commits identity rows, F4's rebuilt statements and the revisions in one KE transaction at one `ts_c`, across buckets if needed. *Acceptance:* the FS-11 torn-merge property test at every `t_safe`.
16. **REQ-F3-16 (MUST)** Attaches are conditional only on the target's status version. Structural operations are conditional on the structure versions of every entity they read. *Acceptance:* 10³ concurrent attaches to one entity have zero conflicts; the concurrent-merge write-skew test is refused.
17. **REQ-F3-17 (MUST)** Ids are minted put-if-absent with bits keyed on the mint key, and a replay or a rebuilt base mints the same ids. *Acceptance:* two builds of the same base give identical ids; the collision path is tested.
18. **REQ-F3-18 (MUST)** The survivor is the oldest-minted id unless a lock names another. Losers redirect and are never reused, and an unmerge makes the loser live again. *Acceptance:* the merge/unmerge round trip; the INV-9 reuse check.
19. **REQ-F3-19 (MUST)** A split keeps the original id with the sub-cluster holding the larger anchor weight, mints keyed ids for the others, emits `EntitySplit`, and creates no dual redirect. *Acceptance:* the split fixture.
20. **REQ-F3-20 (MUST)** Batch re-runs assign ids by plurality anchor weight with oldest-wins and report id moves. A promotion fails above the id-churn floor. *Acceptance:* a re-run with an unchanged policy gives zero id changes.
21. **REQ-F3-21 (MUST)** Policy changes and onboardings run as batch base → shadow → F6 gates → promotion. Catch-up re-resolves the mentions touched after the cut under the new policy. *Acceptance:* after the CAS, no mention carries a decision from the old policy made after the cut.
22. **REQ-F3-22 (MUST)** Withdrawal of identity evidence triggers a cohesion recompute and, if needed, re-clustering within L9's structural target. *Acceptance:* withdrawing the bridging source splits the fixture entity.
23. **REQ-F3-23 (MUST)** Lane L9 (mention committed → resolution committed) is measured per band, with PROPOSED targets: automatic p50 ≤ 30 s and p99 ≤ 5 min; verifier p99 ≤ 30 min; structural p99 ≤ 60 min. *Acceptance:* mergeable histograms per 14_B3 D3.
24. **REQ-F3-24 (MUST)** Acquisitions, renames, spin-offs and relocations are relations or statements, never identity merges, and identity predicates are absent from LLM task templates. *Acceptance:* in the acquisition fixture both ids stay live and a relation exists.
25. **REQ-F3-25 (MUST)** Human decisions are locks that every automatic path honours, batch included. A conflict opens a re-review and never overrides the lock. *Acceptance:* the lock fixture survives a full re-run.
26. **REQ-F3-26 (MUST)** The review queue is ordered by expected loss, and pending items past their TTL become NIL. The queue never blocks L9's automatic bands. *Acceptance:* a queue-saturation test leaves L9 automatic latencies unchanged.
27. **REQ-F3-27 (MUST)** Resolve is read-only at a bound K. It never mints or writes; it returns survivor ids, score, `match ∈ {yes, no, unclear}` and features; it applies the deny set and the tenant overlay; and it meets p99 ≤ 100 ms (PROPOSED). *Acceptance:* contract tests; a lint finds no write path.
28. **REQ-F3-28 (MUST)** The alias dictionary (CT-D2-05) is published per KE cut with priors and ambiguity, from survivors only, with a hot tier of ≤ 10⁷ aliases per worker. *Acceptance:* the D2 dictionary-bump test; no merged id appears.
29. **REQ-F3-29 (MUST)** Entity-link rows are emitted per `doc_key` at `K_n` with role and confidence, following D12.3. *Acceptance:* the release-view agreement test (14_B3 D9).
30. **REQ-F3-30 (MUST)** Identity change events (`EntityMinted`, `EntityMerged`, `EntityUnmerged`, `EntitySplit`, `EntityTypeCorrected`) are emitted on the KE change feed in `ts` order, keyed by `decision_id`. *Acceptance:* the I3 item-reconciliation test (DI-145).
31. **REQ-F3-31 (MUST)** An erased entity's do-not-resurrect keys block re-minting (pending q_candidate 4). *Acceptance:* a re-crawl of an erased person's profile creates no new id and serves nothing.
32. **REQ-F3-32 (MUST)** Tenant-scope, `agent_job` and self-asserted evidence never alter shared memberships and never satisfy merge breadth for established entities on their own. *Acceptance:* the write-back abuse fixture and the `sameAs`-spam fixture.
33. **REQ-F3-33 (MUST)** Person resolution uses no contact-data features, applies the cost ratio 10, and never merges on name alone. *Acceptance:* the namesake fixture.
34. **REQ-F3-34 (MUST)** CT-F3-9 telemetry is emitted, and every policy change passes the per-slice frozen-cut gates of D14. *Acceptance:* a fixture regression in one type slice blocks promotion.
35. **REQ-F3-35 (MUST, v0)** v0 measures the NIL share, the uncertain-band share, the subject/reference split, mint, merge and split rates, and band precision on a stratified sample, and feeds them to B2. *Acceptance:* the measured values replace the E5 rows.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- Exa job board JSON (KE–DI SF `1f90ebb9…`, KE–DI Zurich) · role postings · exa · E3 · 2026-06-14 / 2026-11-09 · 2026-11-30T00:08:30Z · https://api.ashbyhq.com/posting-api/job-board/exa · read (re-fetch of S-001)
- Exa, "How to Use Imports" (Websets) · docs · exa · E2 · living · 2026-11-30T00:10:54Z · https://exa.ai/docs/websets/imports-and-search.md · read
- Exa, "Preview a webset" API reference · docs · exa · E2 · living · 2026-11-30T00:10:56Z · https://exa.ai/docs/websets/api/websets/preview-a-webset.md · read
- Exa docs index (llms.txt) · docs index · exa · E2 · living · 2026-11-30T00:10:18Z · https://exa.ai/docs/llms.txt · read
- Exa, company search benchmarks post · blog · exa · E1 · 2026-01-22 · 2026-11-30T00:08:29Z · https://exa.ai/blog/company-search-benchmarks · read
- Exa, people search benchmark post · blog · exa · E1 · 2025-12-17 · 2026-11-30T00:08:29Z · https://exa.ai/blog/people-search-benchmark · read
- Papadakis et al., "A Survey of Blocking and Filtering Techniques for Entity Resolution" · paper (ACM CSUR) · entity resolution · E4 · 2020 (arXiv v4 2020-08-21) · 2026-11-30T00:06:35Z · https://arxiv.org/pdf/1905.06167 · read
- Gruenheid, Dong, Srivastava, "Incremental Record Linkage" · paper (PVLDB 7(9)) · entity resolution · E4 · 2014 · 2026-11-30T00:06:36Z · https://www.vldb.org/pvldb/vol7/p697-gruenheid.pdf · read
- Hassanzadeh, Chiang, Lee, Miller, "Framework for Evaluating Clustering Algorithms in Duplicate Detection" · paper (PVLDB 2(1)) · entity resolution · E4 · 2009 · 2026-11-30T00:06:36Z · https://www.vldb.org/pvldb/vol2/vldb09-1025.pdf · read
- Peeters, Steiner, Bizer, "Entity Matching using Large Language Models" · paper (EDBT 2025) · entity resolution · E4 · 2025 · 2026-11-30T00:06:36Z · https://arxiv.org/pdf/2310.11244 · read
- Kolb, Thor, Rahm, "Load Balancing for MapReduce-based Entity Resolution" · paper (ICDE 2012) · entity resolution / distributed systems · E4 · 2012 (arXiv 2011) · 2026-11-30T00:06:37Z · https://arxiv.org/pdf/1108.1631 · read
- Thirumuruganathan et al., "Deep Learning for Blocking in Entity Matching: A Design Space Exploration" · paper (PVLDB 14(11)) · entity resolution · E4 · 2021 · 2026-11-30T00:10:56Z · https://www.vldb.org/pvldb/vol14/p2459-thirumuruganathan.pdf · read
- Splink, "The Fellegi-Sunter model" · OSS docs · record linkage · E4 · living · 2026-11-30T00:08:26Z · https://moj-analytical-services.github.io/splink/topic_guides/theory/fellegi_sunter.html · read
- Splink, "Blocking rules" · OSS docs · record linkage · E4 · living · 2026-11-30T00:08:26Z · https://moj-analytical-services.github.io/splink/topic_guides/blocking/blocking_rules.html · read
- Splink, "Term frequency adjustments" · OSS docs · record linkage · E4 · living · 2026-11-30T00:08:27Z · https://moj-analytical-services.github.io/splink/topic_guides/comparisons/term-frequency.html · read
- Splink, "Cluster evaluation" overview · OSS docs · record linkage · E4 · living · 2026-11-30T00:08:27Z · https://moj-analytical-services.github.io/splink/topic_guides/evaluation/clusters/overview.html · read
- Splink, "Graph metrics" (bridges) · OSS docs · record linkage · E4 · living · 2026-11-30T00:10:17Z · https://moj-analytical-services.github.io/splink/topic_guides/evaluation/clusters/graph_metrics.html · read
- dedupe, "Grouping Duplicates" · OSS docs · record linkage · E4 · 3.0.2 (© 2024) · 2026-11-30T00:08:27Z · https://docs.dedupe.io/en/latest/how-it-works/Grouping-duplicates.html · read
- Wikidata, Help:Merge · production docs · knowledge graphs · E4 · living · 2026-11-30T00:08:27Z · https://www.wikidata.org/wiki/Help:Merge · read
- Wikidata, Help:Redirects · production docs · knowledge graphs · E4 · living · 2026-11-30T00:08:27Z · https://www.wikidata.org/wiki/Help:Redirects · read
- MusicBrainz, "MusicBrainz Identifier" · production docs · identifiers · E4 · revision #78859 · 2026-11-30T00:08:28Z · https://musicbrainz.org/doc/MusicBrainz_Identifier · read
- GLEIF, "Level 1 Data: LEI-CDF Format 3.1" · standard · identifiers / legal entities · E4 · current version · 2026-11-30T00:10:20Z · https://www.gleif.org/en/about-lei/common-data-file-format/current-versions/level-1-data-lei-cdf-3-1-format · read
- W3C Entity Reconciliation CG, "Reconciliation Service API 0.2" · CG final report · entity reconciliation · E4 · 2023-04-10 · 2026-11-30T00:11:11Z · https://www.w3.org/community/reports/reconciliation/CG-FINAL-specs-0.2-20230410/ (via https://reconciliation-api.github.io/specs/latest/ and /0.2/, meta-refresh pages retrieved 2026-11-30T00:08:28Z and 00:10:54Z) · read
- AWS Entity Resolution User Guide, "What is AWS Entity Resolution?" · official docs · entity resolution services · E4 · living · 2026-11-30T00:08:29Z · https://docs.aws.amazon.com/entityresolution/latest/userguide/what-is-service.html · read
- Senzing, "What is entity resolution?" · vendor write-up · entity resolution · E6 · undated (living) · 2026-11-30T00:10:21Z · https://senzing.com/what-is-entity-resolution/ · read (context only)
- Fellegi & Sunter, "A Theory for Record Linkage" (1969), course mirror · paper · record linkage · E4 · 1969 · attempted 2026-11-30T00:10:55Z · https://courses.cs.washington.edu/courses/cse590q/04au/papers/Felligi69.pdf (HTTP 200, 2,204-byte HTML, not a PDF) · **INACCESSIBLE**
- Whang & Garcia-Molina, "Entity Resolution with Evolving Rules" · paper (PVLDB 3) · entity resolution · E4 · 2010 · attempted 2026-11-30T00:06:37Z, 00:10:17Z · https://www.vldb.org/pvldb/vldb2010/papers/R117.pdf and https://www.vldb.org/pvldb/vldb2010/pvldb_vol3/R117.pdf (36,448-byte HTML pages, not a PDF) · **INACCESSIBLE**
- Bansal, Blum, Chawla, "Correlation Clustering" · paper · clustering · E4 · 2004 · attempted 2026-11-30T00:10:17Z · https://www.cs.cmu.edu/~avrim/Papers/correlationj.pdf (HTTP 404) · **INACCESSIBLE**
- ORCID, "Working with deprecated records" · docs · identifiers · E4 · — · attempted 2026-11-30T00:10:21Z · https://info.orcid.org/documentation/integration-guide/working-with-deprecated-records/ (HTTP 404) · **INACCESSIBLE**

### Claims (load-bearing)

- CL-F3-1 · Exa's KE–DI postings require ER across billions of records via blocking, pairwise scoring and clustering into canonical people, companies, places and publications, with one evidence-backed record each and labelled resolution evals · E3 · KE construction · 2026-06-14 / 2026-11-09 · VERIFIED · Ashby (S-001)
- CL-F3-2 · Exa's Websets import guide documents a URL resolved to a regional subsidiary in the entity data, and automatic handling of duplicates between imports and web discovery · E2 · Websets / entities · as of 2026-11-29 · VERIFIED · Exa imports guide
- CL-F3-3 · Exa built "an ingestion pipeline optimized for entity matching" for company search (2026-01-22); people search indexes 1B+ people with 50M+ updates per week (2025-12-17) · E1 · verticals · 2026-01-22 / 2025-12-17 · VERIFIED · Exa blog
- CL-F3-4 · Blocking quality is measured by pair completeness, pairs quality and reduction ratio; block purging and filtering remove stop-word blocks; meta-blocking prunes at similar effectiveness · E4 · ER · 2020 · VERIFIED · Papadakis et al.
- CL-F3-5 · In MapReduce ER, the largest block can account for > 70% of pairs; BlockSplit and PairRange restore near-linear scaling (to 10 and 40 nodes) · E4 · ER · 2012 · VERIFIED · Kolb et al.
- CL-F3-6 · Transitive-closure clustering gives poor duplicate clusters even against equally efficient algorithms; correlation and cut clustering were less accurate than some single-pass methods; MCL was among the most accurate · E4 · ER · 2009 · VERIFIED · Hassanzadeh et al.
- CL-F3-7 · Incremental greedy linkage (merge, split, move) cut execution time by 76.7–95.7% vs batch for correlation clustering on ≈ 5K-record snapshots at similar quality; merge-only incremental had the worst quality · E4 · ER · 2014 · VERIFIED · Gruenheid et al.
- CL-F3-8 · Zero-shot GPT-4 matching reached ≥ 89% F1 on 5 of 6 benchmarks; open 70B models were comparable to GPT-mini; mean prompts were 76–1,009 tokens per pair; no single best prompt · E4 · ER · 2025 · VERIFIED · Peeters et al.
- CL-F3-9 · Fellegi–Sunter match weights are additive log₂ Bayes factors under an independence assumption; TF adjustments correct common and rare values · E4 · ER · living · VERIFIED · Splink docs
- CL-F3-10 · Wikidata ids are persistent; merged items redirect and are never reused; the older item is the default recipient; references are rewritten only after a delay so that merges stay revertible; MusicBrainz merged MBIDs redirect · E4 · identity · living · VERIFIED · Wikidata, MusicBrainz
- CL-F3-11 · LEI-CDF 3.1 distinguishes DUPLICATE (non-surviving registration of the same legal entity) from MERGED and CORPORATE_ACTION with successor LEIs · E4 · identifiers · current · VERIFIED · GLEIF
- CL-F3-12 · Resolution services expose synchronous lookup (AWS `GetMatchId`) and candidates with score, features and a boolean match (W3C Reconciliation 0.2); AWS separates bulk reprocessing from rule-based incremental processing · E4 · ER services · living / 2023-04-10 · VERIFIED · AWS ER guide, W3C report

### Glossary

- **Subject mention / reference mention:** a mention whose role designates the source's subject (rich profile) versus one that names another entity inside a claim (thin profile).
- **Subject linkage / reference linking:** record linkage over identity profiles versus entity linking with NIL.
- **NIL / pending:** a mention with not enough identity to decide (indexed for later) / one awaiting a verifier, review or evidence; neither means "different".
- **Identity profile:** a per-entity multiset of identity features from member claims, weighted by independent provenance groups.
- **Provenance group (F3 sense):** a distinct source host, vendor or registry contributing evidence; not F4's copy group.
- **Blocking route · stop key · meta-blocking weight:** one candidate-generation key family · a key whose posting list exceeds `B_max` · Σ IDF of keys two items share.
- **Pair completeness (PC) · reduction ratio (RR):** blocking recall · the share of comparisons avoided.
- **Silver positives (leave-one-route-out):** pairs sharing a registry-issued id, used to estimate the recall of the other routes.
- **Match weight / band precision:** a Fellegi–Sunter log₂ Bayes factor sum / measured precision of the decisions in a weight band.
- **Hard link · cannot-link · lock:** a merge-grade identifier agreement · a hard incompatibility · a human-imposed must-link or cannot-link constraint.
- **Bridge:** an edge whose removal splits a cluster; a hold signal.
- **Structural operation · commutative attach:** merge, split, move, unmerge or mint · an attach that conflicts only with status changes.
- **Redirect closure · effective entity:** `redirect*(membership target)` at T.
- **Survivor · anchor weight · id inheritance:** the oldest-minted id · founding mentions, locked must-links and strong keys of an id · plurality assignment of old ids to new clusters on a re-run.
- **Keyed minting:** id bits derived from a hash of the mint key, so replays agree.
- **Do-not-resurrect tombstone:** hashed keys of an erased entity that make new mentions attach to it, suppressed.
- **Identity merge vs corporate action:** "always the same entity" vs a real-world event modelled as a relation.
- **Lane L9:** mention committed → resolution committed.

### Contracts

- CT-F3-1 resolution policy registry `policy@v` · F3 (control plane) → F3 workers, F6, review UI · per-type routes, caps, FS scalars, TF, cost ratios, bands, constraints, merge and split parameters, mint rules, verifier template · new
- CT-F3-2 identifier-scheme semantics · F3 → F1 registry (extension), F2, D2, F4 · uniqueness, reuse, per_entity, authority, shared hosts, match effects · new (extends CT-F1-1)
- CT-F3-3 identity tables (membership, mention state, redirect, decision, lock, strong-key index) · F3 → F4, F5, K3, E5 · versioned per key; one-hop redirects; deterministic `decision_id` · extends CT-F1-4
- CT-F3-4 identity change events on the KE change feed · F3 → I3, I4/Agent Monitors, H5, FC-2 renderer, alias builder, G5 · keyed by `decision_id`, in `ts` order · new (on CT-073)
- CT-F3-5 Resolve API (internal, read-only) · F5 plan → I3, I4, Agent Monitors · bound K; never mints; score, features, match ∈ {yes, no, unclear} · new
- CT-F3-6 alias dictionary · F3 → D2, H1 · = CT-D2-05 (produced); survivors only; per KE cut · resolves the CT-D2-05 assumption
- CT-F3-7 entity-link rows · F3 → G5 release view, H5 · `(doc_key, entity_id, role, confidence, ke_cut)` · new (refines 14_B3 D9 "entity-link table")
- CT-F3-8 review queue + lock contract · F3 → review tooling, K3, F6 · priority = expected loss; outcomes as `human_review` decisions · new
- CT-F3-9 ER telemetry · F3 → F6, K1, K2 · per (type, policy, route, band, source class) · new
- CT-F3-10 resolution work item · F3 → E3/E4 scheduler · idempotent `item_key`; lanes online, verifier, structural, bulk · new

### Invariants

- Confirmed: INV-2, -3, -4, -5, -6, -7, -8, -9, -10, -11, -13, -15, -16 (mechanisms in §11).
- Proposed:
  - **INV-F3-a** the merge rule (no cannot-link, τ_merge, breadth ≥ 2 provenance groups or one hard link, no contrary lock);
  - **INV-F3-b** identity changes are recorded decisions with deterministic ids, and no-ops write nothing;
  - **INV-F3-c** locks dominate every automatic path;
  - **INV-F3-d** read paths never mint or write identity;
  - **INV-F3-e** no resurrection of suppressed entities;
  - **INV-F3-f** redirects are one hop and acyclic at every `ts`;
  - **INV-F3-g** corporate actions, renames and relocations never produce identity merges.

### Conflicts

- **CF-F3-1** · 29_F1 D1/§3.4: entity attribution = claim ⋈ membership@T, and a merge rewrites memberships · vs F3 D6: membership targets are kept and merges are one-hop redirects, so attribution = claim ⋈ membership ⋈ redirect* at one T · recommended: adopt (O(1) reversible merges; INV-F1-a unchanged); X2 confirms F4 and F5 apply the closure.
- **CF-F3-2** · 29_F1 D6: `<opaque>` is ≥ 64 *random* bits · vs F3 D7: bits keyed on the mint key (same format), so replays and rebuilt bases mint identical ids · recommended: adopt (INV-2 for base builds).
- **CF-F3-3** · REQ-A6-13 / 14_B3 D12: "under any legal schedule the final logical state is identical" · vs F3 D8: incremental clustering depends on order; schedule independence holds for effects and at base promotion, with a measured bound between promotions · recommended: scope REQ-A6-13 for ER as stated; F6 gates the bound.
- **CF-F3-4** · 13_B2 `ke_qps` and `ke_hot_bytes` omit Resolve calls and the ER index and profile replicas · recommended: add them (+≈ 67% calls, ≈ +20% sub-requests; +3.7% hot bytes) (OQ-F3-4).

### Open questions

- OQ-F3-1…OQ-F3-9 as listed under §Open questions (owners F4, F5, F6/K1, B2, I3, E3/X3, F1/F2, K3, G5).
- `q_candidates`: HD-9 status of FS scalar fitting (operator); scope of the G1 B8 cap for the ER verifier (operator); human-review interface scope and the person review gate (operator); do-not-resurrect key retention (operator, privacy); CF-F3-1/-2/-3 and lane L9 (coordinator).

### Risks

- **RK-F3-1** the precision of a ≤ 1.5B verifier on ER is unmeasured (F9 tested ≥ 8×7B-class models) · mitigated by FS cross-checks, nominate-only for structural operations, F6 adversarial sets, and the escalation band · owner F3/F6.
- **RK-F3-2** FS independence violations make the top bands overconfident · mitigated by measured-band thresholds and joint comparisons · owner F3/F6.
- **RK-F3-3** order dependence of incremental ER · bounded by component reconcile, weekly bases and the disagreement gate · owner F3.
- **RK-F3-4** human capacity (≈ 10⁻⁵ of decisions) cannot absorb systematic errors · mitigated by expected-loss priority and batch fixes · owner F3/F6.
- **RK-F3-5** identity hijacking through self-asserted `sameAs` and write-back · mitigated by the breadth rule and trust classes (D13) · owner F3/K3.
- **RK-F3-6** id churn on policy re-runs breaks consumers' references · mitigated by plurality inheritance and the id-move gate (D7) · owner F3.
- **RK-F3-7** do-not-resurrect hashes are themselves retained personal data · pending q_candidate 4 · owner K3.
- **RK-F3-8** rates are E5 placeholders (NIL share, band share, merge and split rates) · v0 measures them (REQ-F3-35) · owner F3/B2.

### Design inputs

- DI-035 (entity mutation by entity id with coordinated merge and split) **confirmed**: 2PC structural transactions and commutative attaches (D6, D8).
- DI-102 (ER candidate generation) **confirmed and specified**: typed routes, caps, silver-positive recall (D3).
- DI-103 (match decisions, three outcomes, persisted LLM judgments) **confirmed**, plus cost-derived thresholds and review locks (D4, D11).
- DI-104 (clustering without transitive trust) **confirmed** with a concrete merge rule, bridges and hysteresis (D5).
- DI-105 (reversible identity decisions) **confirmed**; refined with redirect indirection, the oldest-id survivor, keyed minting and id inheritance (D6, D7).
- DI-108 (Juniper: phone-based false merge, branches) **used**: the phone is `many` and reusable; branches are distinct entities (D2, D10).
- DI-145 (Websets dedup; later merges emit versioned corrections) **supported**: CT-F3-4 events (D12; OQ-F3-5).
- DI-153 (quality metrics: false merge and split, cluster purity) **specified for ER** (D14).
- DI-176 (never reuse an id; merges resolve to the survivor; splits keep the primary) **confirmed** (D7).
- New: DI-F3-1 entity-centric resolution with NIL · DI-F3-2 identifier-scheme semantics · DI-F3-3 cost-derived bands · DI-F3-4 one-hop redirects · DI-F3-5 keyed minting · DI-F3-6 commutative attach · DI-F3-7 batch base for policy changes · DI-F3-8 identity ≠ corporate action · DI-F3-9 read-only Resolve API.
