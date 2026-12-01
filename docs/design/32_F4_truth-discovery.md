# 32_F4 — Truth discovery and reconciliation: slots and independent witnesses, layered copy detection, hierarchical source trust, temporal truth and fact currency, status and explanation, and incremental convergence

**Stream:** F
**Ledger rows covered:** F4. Discharges what upstream rows hand to F4: 29_F1 §3.5 and CT-F1-5 ("F4 writes" statements; `truth_status`, `rank`, `truth_probability`, `policy@v`, `explanation_ref`), D3 ("truth policy `policy_id` (F4)"), D5 (F4 owns the policy; source trust tables), D7 (witness time for recency), D10 (HD-8 `agent_job` may not reach `accepted` unless F4's policy allows it), OQ-F1-2 (disputes on `single_at_valid_time`; how retractions close intervals); 30_F2 OQ-F2-4 (weighing markup self-assertion, host-template claims and evidence-only re-witnesses), D3 and D11 (copy-driven false corroboration; coordinated campaigns as a source-trust problem), `q_candidate` 1 hedge (licence-limited support); 31_F3 OQ-F3-1 (statement build inside structural transactions; inbound relations by effective object id; copy groups vs provenance groups), D6 (F4's rebuilt statements commit in the merge transaction); 33_F5 OQ-F5-2 (staged bulk statements and the reconcile set; the dispute rule); 23_D3 D13/§7.10 (cluster membership and origin → F4); 14_B3 D8 step 8 and D11 ("construction withdraws support and recomputes truth"); HD-8 (lower-trust write-back class). Dispositions DI-059, DI-085, DI-087, DI-106, DI-108, DI-153 (F4 parts).
**Researched:** 2026-11-30 (fetches 2026-11-30T00:36:54Z–00:42:05Z; `date -u` at writing 2026-11-30T00:49:29Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, ROW brief; effort xhigh per Q-24)
**Depends on notes:** 29_F1 (`dep:`; §0, §3, D1–D10, register deltas, read in full where cited), 31_F3 (`dep:`; §0–§6, D1, D5–D10, D13, D14, open questions, register deltas), 30_F2 (§0–§1, D3, D6–D9, D11, open questions), 33_F5 (verdict, §7.2, §7.7, D2, open questions), 23_D3 (CT-D3-02, CT-D3-03, §7.3, §7.10, D13), 16_C2 (CT-C2-02, CT-C2-03), 22_D2 (date confidence, visible-consistency flag), 44_H5 (D14), 14_B3 (D2, D8, D11, D12, D13, §4), Y2 (HLD v1 §4, §6, §7, §10 B8, B15), 11_B1 (D13, §4.15), 13_B2 with `docs/design/capacity/` (KE and CPU rows), 01_A7, 08_A6 via the design-inputs register. No F6, I3 or K3 note exists; the assumptions made about them are flagged in Open questions.
**Confidence overall:** **medium-high** for the mechanisms. They compose E4 evidence from three independent families: truth-discovery and data-fusion papers (source dependence, dynamic truth, knowledge fusion and knowledge-based trust at billions of triples, multi-truth, long-tail confidence, a survey), an OSS truth-discovery library read at a pinned commit, and three production statement or provenance models (Wikidata ranks, Data Commons facets, Overture per-property sources). They also fit the frozen F1/F3/B3 semantics. **Low-medium** for the rates (contested and disputed shares, publisher counts, trust churn): they are E5 placeholders, and v0 must measure them (REQ-F4-31). Exa's truth-discovery internals are **unknown** beyond one sentence of role text and Agent product behaviour.

> **How to read this note.** Verdict · §0 scope · §1 requirements and numbers · §2 findings F1–F12 (fresh evidence) · §3 interfaces · §4 data model · §5 the pipeline · §6 decisions D1–D12 (the deep dives: mechanism → invariant → decision) · §7 a worked example · §8 alternatives compared · §9 failure drills · §10 evolution · §11 invariants. Provisional ids: `CT-F4-1…10`, `INV-F4-a…h`, `REQ-F4-01…31`, `OQ-F4-1…9`, `RK-F4-1…7`, `CF-F4-1…5`, `DI-F4-1…6`, `CL-F4-1…12`. Labels: DOCUMENTED (E2), DISCLOSED (E1/E3, dated), INFERRED, PROPOSED (ours), UNKNOWN. Facts about Exa are as of 2026-11-29 (Q-20). Decisions are DECIDED (F4) for the spec's Part VII unless marked PROVISIONAL. PROPOSED values are design inputs that F6 and B2 may tune without reopening a decision. No paid calls were made (spend $0).

---

## Verdict

1. **The unit of truth is the slot, and the unit of evidence is an independent witness.** A slot is `(entity, predicate@v, separator key)`. Its candidates are the values that current claims assert through memberships and redirects (29_F1 D1; 31_F3 D6). Truth is computed over **provenance groups**, not over claims or pages. A copied value is one witness however many pages carry it (D1, D2). Every statement version is a **pure function** of the slot's inputs at one KE cut plus five versioned artifacts: `policy@v`, `trust@v`, `dep@v`, `groups@g` and `calibrator@v`. So a replay reproduces it, and a re-evaluation with unchanged inputs writes nothing (INV-F4-b).
2. **Copies are detected in three layers, cheapest and safest first** (D2).
   - **(i) Structural groups** need no truth outputs: one `source_key`; host-template claims (30_F2 D3); D3 near-duplicate clusters cited by their origin member (CT-D3-02); mirror and host-family links (CT-D3-03); declared lineage (a vendor that resells a registry; an "according to X" attribution; an `agent_job` claim and the pages it cites).
   - **(ii) Statistical dependence** follows the shared-false-value test (Dong et al., F4). It is run weekly only on publisher pairs that co-occur on ≥ 50 contestable slots, and applied as a vote discount.
   - **(iii) A breadth cap** limits the combined weight of *unestablished* sources (too little history to test) on any slot value to one median established source.

   Layer (i) is truth-independent, so it is safe for F3's merge-breadth rule (answers OQ-F3-1; CF-F4-3). Pairwise copy detection "remains an open problem" at billions of sources (KBT, F6). We therefore never attempt it all-pairs.
3. **Source trust is hierarchical, sample-size-aware and separate from extraction confidence** (D3). A trust key backs off from `(publisher, predicate)` to `(publisher, predicate family)`, then `publisher`, then `source class`, KBT's split-and-merge idea (F6). Each key holds a Beta posterior. Fusion uses its **lower confidence bound**, so a source with two claims cannot outvote one with two thousand (CATD, F9). Extraction confidence (F2's calibrated reading fidelity) and source accuracy multiply. They are never one number (KBT, F6; INV-F1-d).
   - **Only contestable slots update trust:** slots with ≥ 2 independent groups, or an authority or audit label. An uncontested claim cannot raise its own source's trust (INV-F4-f).
   - Trust is estimated by a weekly batch EM (≤ 5 rounds, Knowledge Fusion's MapReduce shape, F7), anchored by audit labels and authority overlap, with daily gated deltas.
4. **Fusion policies are typed by predicate, not one algorithm** (D4). The registry's `truth policy` id (29_F1 D3) selects among:
   - `accu_vote` for single-valued predicates (accuracy-weighted Bayesian vote with an empirical false-value distribution);
   - `multi_truth` (two-sided per-value evidence; omissions count only from scope-complete sources, LTM, F8);
   - `temporal_state` for `single_at_valid_time` predicates;
   - `numeric` (tolerance and granularity aware);
   - `authority_first` (registry-issued facts within a declared scope);
   - `per_source` (ratings: no fusion);
   - `series_facet` (one preferred source per series, never spliced, alternatives kept, as Data Commons does with facets, F12).

   No method dominates across domains (F3), so the policy is per predicate family and is gated per slice.
5. **Temporal truth is a witness timeline with source freshness, never a crawl date** (D5). Each witness gets an *effective time*: its witness time minus the source's estimated capture lag (CEF freshness, F5). A credible later value from fresh, independent sources **closes** the old value's interval with an inferred bound `(last old effective witness, first credible new witness]` and basis `INFERRED_TRANSITION`, never a precise date (INV-F4-d; INV-F1-e).
   - A stale directory still showing the old address is evidence about the past, not against the present.
   - A coverage-proof retraction is weak change evidence only (29_F1 D4).
   - **Currency is computed at read time**: `P_now = P × exp(−λ_p · (now − held_through))`. `held_through` lives in a **daily freshness sidecar**, so time passing and re-witnessing write no statement versions and bump no `rev` (REQ-F1-13 kept; CF-F4-2).
6. **Status, rank and probability follow cost-derived thresholds with hysteresis** (D6).
   - `accepted` needs a calibrated `P ≥ τ_p = r_p/(1+r_p)` (r_p is the cost of a false fact over a missing one: 4 by default, 9 for person predicates), a margin of ≥ 0.15 over the runner-up, and ≥ 1 active, displayable, unsuppressed support.
   - `disputed` holds when two values each have P ≥ 0.25 and neither is accepted. `unknown` covers everything weaker. `withdrawn` means no active support remains.
   - **Precision back-off:** when two dates disagree on the day but agree on the year, the year is accepted and the day is disputed.
   - A **fragile** bit marks statements whose status depends on one group. A fragile statement with any suppressed support reads as unknown until recomputed (INV-4).
   - F5's three-valued algebra maps `accepted` to yes and everything else to unknown (33_F5 D2).
7. **Public rendering prefers absence to a guess** (D6; CF-F4-1).
   - In `compat`, a disputed single-valued property renders only if it leans (preferred P ≥ 0.6, margin ≥ 0.2). Otherwise it is omitted.
   - `extended` carries `disputes[]` with alternatives and citations.
   - This tightens 44_H5 D14 and 29_F1 D5 ("a disputed value renders its preferred value"). It matches Exa's documented Agent behaviour of returning `null` "when evidence does not support a field" (F2). It is returned as `q_candidate` 2.
8. **Explanations are first-class and reproducible** (D7). Each statement version names its inputs. For contested slots (≈ 10% of slots, E5) the explanation is **materialised**: candidates, groups and their kind, each group's representative citation, trust lower bound, extraction confidence, independence weight, recency weight, contribution, and the rule that fired. Every other explanation is **re-derived on demand** from the as-of inputs, and a re-derivation must equal the materialised record (INV-F4-c).
   - **Citations put one representative per independent group first.** The representative is the D3 origin member of a copy cluster. So an agent sees how much *independent* support a fact has.
9. **Incremental by default, batch for policy and trust changes** (D8, D9).
   - **Online:** idempotent work items per slot from claim lifecycle commits, attaches, structural ER decisions, copy-group changes, suppressions and contested re-witnesses: ≈ 7×10⁴ slot evaluations/s mean, ≈ 2×10⁵/s peak, ≈ 63 vCPU at peak.
   - Structural ER commits call F4's **in-transaction rebuild**. It is a union of the two entities' per-slot group summaries, O(slots × groups), not a claim re-scan (answers OQ-F3-1).
   - New lane **L10** (claim or identity committed → statement committed), PROPOSED: p50 ≤ 5 s, p99 ≤ 60 s.
   - **Batch:** a new trust or policy version re-evaluates only the slots whose stored margin is smaller than the largest score shift the change can cause. A full re-evaluation of 2×10¹¹ slots costs ≈ 5.6×10³ vCPU-h (≈ $250) and is a **staged base with a reconcile set** (answers OQ-F5-2).
   - **The real limit is downstream churn, not compute.** A re-run that changes 0.5% of statements would revise ≈ 17× a normal day's entities through FC-2. So diffs above 0.1% of accepted statements need review, and FC-2 bulk re-renders are rate-limited.
10. **Lower-trust and special classes are rules, not tuning** (D10).
    - **HD-8 `agent_job` write-back is a second reading of the pages it cites, not a second source.** It joins those pages' groups and can raise their extraction confidence, never their vote count. With no resolvable citation it stays unknown.
    - Derived statements are excluded (29_F1 D5).
    - Markup self-assertion is first-party evidence only on the entity's primary domain and when visible-consistent (22_D2).
    - Licence-limited supports may count internally, but an accepted public statement needs a displayable support (30_F2 `q_candidate` 1 hedge).
    - Tenant-scope claims never support shared statements (INV-10).
11. **Freshness of facts is closed-loop** (D5, D12). As `P_now` decays toward `τ_p` on a high-value entity, F4 emits a `RecrawlRequest` (CT-C2-03, reason `ke_source_staleness`) for the slot's most trusted first-party source. It is capped at ≈ 10⁷/day ≈ 116/s, about 0.1% of fetch attempts. Conflicts that look like resolution or mapping errors become **anomaly signals** to F3 (split nominations) and F2 (mapping quarantine). "A lot of conflicts on an object from one source is a red flag" for instance mapping, and on an attribute for schema mapping (F3). F3 decides on its own evidence, so its no-dependency-on-truth rule holds.
12. **Truth is ≈ 0.3% of design-point cost; its risks are correctness and churn amplification.** The online path takes ≈ 3 CPU nodes (≈ $18.8k/month). Weekly EM, dependence detection and a full re-evaluation together cost ≈ $2k/month. ≈ 18 TB of tables, explanations and sidecars cost ≈ $0.4k/month. No model is required at C0.
13. **Three `q_candidates`:**
    - whether per-source accuracy estimated by EM (≈ 10⁸ statistics) and per-family Platt calibrators fall inside G1 B15's "scalar fitting is tuning", or need an operator ruling (hedge: derived statistics like TrustRank; no model weights);
    - the dispute-rendering refinement (item 7);
    - for the coordinator: adopt the structural copy groups as F3's independence unit (CF-F4-3), lane L10, and the freshness sidecar (CF-F4-2).

---

## 0. Scope and boundaries

**F4 owns** the step from source-side claims, already attributed to entities through memberships and redirects, to entity-side **statements**. That covers grouping claims into candidate values per slot; deciding which witnesses are independent; estimating source trust and freshness; choosing the current value, the alternatives and the historical intervals; assigning `truth_status`, `rank` and calibrated `truth_probability`; writing explanations; and emitting truth telemetry, anomaly signals and re-verification demand.

| Concern | Owner | F4's interface to it |
|---|---|---|
| Claim schema, statement shape, registry, MVCC layout | F1 | writes CT-F1-5 rows; reads the predicate's cardinality, temporal kind and `truth policy` from CT-F1-1; proposes a freshness sidecar (CF-F4-2) |
| Claims, evidence, lifecycles, extraction confidence, licence class | F2 | consumes CT-F1-2 and CT-F2-1 commits and CT-F2-5; never writes claims |
| Memberships, redirects, identity events, identifier authority | F3 | consumes CT-F3-3, CT-F3-4, CT-F3-2; provides the in-transaction rebuild (D8); publishes structural copy groups F3 may use (CF-F4-3) |
| Commit oracle, `t_safe`, promotion, query engine, three-valued reads | F5 | commits through CT-067; F5 reads statements, the freshness sidecar and the currency function (D5, D6) |
| Near-duplicate clusters and origin; host quality and mirrors | D3 | consumes CT-D3-02 and CT-D3-03 |
| Per-URL change rate; targeted recrawl | C2 | consumes CT-C2-02 as a freshness prior; produces CT-C2-03 requests (D12) |
| Knowledge-quality gates, audit labels, calibration measurement | F6 / K1 | emits CT-F4-8 telemetry and audit samples; consumes labels; F6 owns the gates |
| Suppression, erasure, licence-term withdrawal | K3 (E5 purges) | read-time hiding happens first (F1 D10); F4 recomputes after withdrawal (D11) |
| Payload rendering (`entities[]`, disputes, provenance) | H5 | consumes CT-F4-6 explanations and the rendering rule (D6) |
| Agent write-back, Agent Monitors cells | I3 / I4 | the `agent_job` rule (D10); currency and confidence for cells (D6) |

**Out of scope:** extraction and its confidence (F2), identity decisions (F3), query planning (F5), and the LLM synthesis of answers (I1, I2). The Answer and Agent surfaces compute their own grounding from retrieved documents. F4 governs only KE-backed facts they consume.

---

## 1. Requirements and the numbers that drive the design

**Functional requirements.**
- **R1. Reconcile conflicting claims by reliability, recency and corroboration.** The Exa KE–DI posting asks for "truth discovery that weighs source reliability, recency and corroboration to reconcile conflicting claims" (E3; F1). Every per-source value is kept, together with the chosen value and its alternatives (29_F1 R3).
- **R2. Copies are not independent witnesses.** One wire story copied 500 times must not count 500 times (DI-059). FC-1 delivers every processed document *before* corpus selection, so the KE sees every duplicate (23_D3 §7.10).
- **R3. Temporal truth.** Facts change. Sources lag. Corrections arrive late and back-dated. Valid time is never inferred from crawl time (29_F1 D7; DI-087, DI-100). "A fact that changes on the web reaches it in minutes" (E3).
- **R4. Explain every field** (INV-5): "for KE facts, to claims, resolution decisions and the truth-policy version" (invariants register, INV-5).
- **R5. Open world** (INV-15): an omission is unknown; a dispute is unknown to typed filters (33_F5 D2).
- **R6. Converge under any schedule.** The posting says "every job is idempotent and resumable", so the graph converges to the same state however runs interleave, fail or replay, and readers see only committed, consistent versions; the graph "is eventually consistent by design" (E3; F1).
- **R7. Removal dominates** (INV-4): a suppressed source stops supporting at read time, before any recomputation (29_F1 D10).
- **R8. Measurability.** "per-source coverage and correctness metrics, and lineage that pinpoints which source or stage broke and why" (E3; F1).
- **R9. Robustness to manipulation.** Coordinated campaigns that plant grounded false facts across many hosts are a source-trust problem (30_F2 D11).

**Non-functional:** precision before recall for typed facts ("a wrong or unattributable result costs more than a missing one", meta-plan §2.1); bounded work per slot (hub slots); and no unbounded write amplification into FC-2.

**Numbers** (design point, Q-23; worksheet ids from `docs/design/capacity/`, CT-064):

| # | Quantity | Value | Unit · population | Kind | Source | Decision it drives |
|---|---|---|---|---|---|---|
| N1 | Statements (entity facts) · per-source claims | 3×10¹¹ · 6×10¹¹ | statements · claims | E5 inside E3 | `ke_claims`, `ke_evidence_rows` (relabelled, 29_F1 N2–N3) | the output and input populations |
| N2 | Slots | ≈ 2×10¹¹ (1.5 statements per slot) | slots | E5 (new) | this note, `ke_slots` | the unit of evaluation (D1) |
| N3 | Claim lifecycle mutations · evidence appends | 2.7×10⁴/s · 1.36×10⁵/s | claim versions · witness rows | E5 | 30_F2 §1 (derived) | the online trigger rate; re-witnesses must not trigger (D5, D8) |
| N4 | Attaches · structural ER ops | ≈ 7×10³/s (≈ 5 claims each) · ≈ 2.5/s × ≈ 200 statements | membership decisions | E5 | 31_F3 §1 | in-transaction rebuild cost (D8) |
| N5 | Entity revisions | 3×10⁷/day ≈ 347/s | revisions | E5 | `entities` × `entity_change_fraction_day` | the FC-2 budget a re-run must respect (D9) |
| N6 | KE MVCC versions · commit oracle | ≈ 5×10⁴/s · ≈ 2×10⁵ ts/s | versions · timestamps | E5 / PROPOSED | 29_F1 D4; 14_B3 D8 | F4 writes only on material change (D6, D8) |
| N7 | Claim-bearing publishers · vendor datasets | 5×10⁷ · 10³ | registrable domains · datasets | E5 (new) | this note; KBT's 26M websites with extractions as the anchor (F6) | trust table size (D3) |
| N8 | Contested · disputed slots | 10% · 1% | share of slots | E5 (new) | this note; measure (REQ-F4-31) | explanation storage; dispute load |
| N9 | Conflict prevalence where coverage is dense | 70% of data items have > 1 value; outdated data causes ≈ 20% of inconsistency across both domains (introduction), 34% in Stock and 11% in Flight (§3.2) | data items · two domains, 2011 | E4 | F3 | conflicts are the norm; staleness is a first-class cause |
| N10 | Majority vote vs copy-aware fusion | VOTE .908 / .864 → copiers removed .923 / .927; ACCUCOPY with sampled trust .958 / .960 | precision · Stock / Flight | E4 | F3 | copies and trust matter, and only if estimated accurately |
| N11 | Single-source extracted triples | 51% of triples come from one page, ≈ 30% accurate; 75% come from one extractor, ≈ 30% accurate | triples · KV 2014 | E4 | F7 | single-source facts need a high source × extraction bar to be accepted (D6) |
| N12 | Long-tail sources | dropping sources with < 1% of the largest source's claims keeps 88.07% coverage but loses 20.74% of claims | claims · City Population | E4 | F9 | use lower confidence bounds; never drop small sources (D3) |
| N13 | Web-scale trust anchors | 2.8×10⁹ triples → trust for 1.19×10⁸ pages and 5.6×10⁶ websites; KBT and PageRank "almost orthogonal" | triples · pages | E4 | F6 | link authority is a weak prior only (D3) |
| N14 | CPU price | $8.568 per 192-vCPU node-hour ≈ $0.0446/vCPU-h | — | E4 price | `cpu_node_usd_h`, `cpu_node_vcpu` | sizing (§1 derived) |

**Derived here (E5).**
- **Online slot evaluations.** Claim mutations give 2.7×10⁴/s. Attaches give 7×10³ × 5 = 3.5×10⁴/s. Structural rebuilds give ≈ 500/s. Contested-slot re-witnesses (5% of evidence appends) give ≈ 6.8×10³/s. Withdrawals are ≈ 10²/s. Total **≈ 7×10⁴/s mean, ≈ 2.1×10⁵/s at ×3 peak**. At ≈ 100 µs each (reading the slot state, then scoring ≤ 256 groups), that is 7 vCPU mean and 21 at peak. With ×3 for group commit, OCC retries and I/O, it is ≈ 21 / 63 vCPU. Three nodes for availability cost 3 × $8.568 × 730 ≈ **$18.8k/month**.
- **Statement writes.** Support-set changes already produce ≈ 2.7×10⁴ statement versions/s inside F1's ≈ 5×10⁴/s MVCC budget (29_F1 D4). F4-only changes (status, rank, a probability bucket, a copy-group regrouping) add ≈ 10%, i.e. ≈ 3×10³/s, because probabilities are quantised to 1/64 and status changes have hysteresis (D6).
- **Weekly trust EM.** 6×10¹¹ claim rows × 2 stages × 5 rounds × ≈ 1 µs ≈ 6×10⁶ vCPU-s ≈ 1.7×10³ vCPU-h. With ×3 for shuffle, ≈ 5×10³ vCPU-h ≈ **$223 per run**, ≈ $1k/month. Each stage shuffles ≈ 6×10¹¹ × 32 B ≈ 19 TB. Restricting to contestable slots (≈ 40% of claims) cuts this further.
- **Weekly dependence detection.** ≈ 30% of slots × 3 pairs, plus heavy slots capped at 64 groups (2,016 pairs) × 10⁸ slots, gives ≈ 4×10¹¹ pair incidences × 0.5 µs ≈ **56 vCPU-h**, with a 6.4 TB shuffle. Candidate pairs with ≥ 50 shared contestable slots are assumed to number ≈ 10⁸ (4.8 GB per version).
- **Full re-evaluation** (base): 2×10¹¹ × 100 µs = 2×10⁷ vCPU-s ≈ **5.6×10³ vCPU-h ≈ $248**, ≈ 2.8 h on 2,000 vCPU. Changed-statement output is what costs (D9).
- **Storage.**
  - trust table 10⁸ keys × 64 B = 6.4 GB per version (52 weekly plus 30 daily retained, < 1 TB);
  - slot state 2×10¹¹ × 40 B ≈ 8 TB (derived, rebuildable);
  - materialised explanations: 2×10¹⁰ contested slots × 300 B ≈ 6 TB, plus 30 days of history (≈ 3×10³/s × 300 B × 30 d ≈ 2.3 TB);
  - freshness sidecar 3×10¹¹ × 4 B ≈ 1.2 TB per daily base (changed rows only).

  ≈ 18 TB at $0.021/GB-month ≈ **$0.4k/month**.
- **Total ≈ $21k/month ≈ 0.26% of `cost_total` ($8.25M).**
- **FC-2 amplification.** A re-run that changes ρ = 0.5% of statements changes 1.5×10⁹ statements on ≈ 5×10⁸ entities (≈ 3 per entity). That is ≈ 17 days of N5's 3×10⁷ revisions/day. At ρ = 0.1% it is ≈ 10⁸ entities ≈ 3.3 days of revision flow (D9 gate).
- **Re-verification demand.** ≈ 30% of statements are state-like. With λ ≈ 0.3/yr, ≈ 2.7×10¹⁰ real-world changes happen per year (≈ 860/s), most of them unobserved. Targeting high-value entities only, capped at 10⁷ requests/day (≈ 116/s), costs ≈ 0.1% of the ≈ 1.1×10⁵ fetch attempts/s (Y2 §6.2).

**New E5 assumptions proposed for `assumptions.csv`** (a B2 delta under REQ-B2-16; the worksheet is not edited here):

| Proposed id | Value | Unit | Rationale |
|---|---|---|---|
| `ke_slots` | 2e11 | slots | statements ÷ 1.5 |
| `truth_contested_fraction` · `truth_disputed_fraction` | 0.10 · 0.01 | share of slots | N8; measure in v0 |
| `truth_publishers` · `truth_vendor_datasets` | 5e7 · 1e3 | sources | N7 |
| `truth_trust_keys` · `truth_trust_key_bytes` | 1e8 · 64 | keys · bytes | D3 hierarchy |
| `truth_eval_us` · `truth_eval_overhead` | 100 · 3 | µs per slot · × | §1 derived |
| `truth_group_cap` | 256 | groups per slot evaluated | hub slots (D8); the tail is summarised |
| `truth_rewitness_trigger_fraction` | 0.05 | share of evidence appends that trigger | contested slots only (D5) |
| `truth_em_rounds` · `truth_em_period_days` | 5 · 7 | rounds · days | F7's R = 5; weekly base |
| `truth_dep_min_overlap` · `truth_dep_pair_cap_per_slot` | 50 · 64 | shared slots · groups | D2 |
| `truth_rerun_review_fraction` | 0.001 | share of accepted statements changed per promotion | D9 gate |
| `truth_reverify_cap_per_day` | 1e7 | recrawl requests/day | D12 |
| `truth_explain_bytes` | 300 | bytes per materialised explanation | D7 |

---

## 2. Findings (fresh evidence read in this row)

Paper PDFs were fetched with `curl` and converted to text locally with a scratch `pypdf` script. Quotes come from that text.

### F1 — Exa's KE posting names truth discovery over reliability, recency and corroboration, an eventually consistent graph, and per-source correctness metrics

**Claim:** The Knowledge Engine – Data Infrastructure posting (SF `1f90ebb9…`, `publishedAt` 2026-06-14; Zurich `aafbd05e…`, 2026-11-09) includes these phrases:
- "Decide what to trust: entity resolution … then truth discovery that weighs source reliability, recency and corroboration to reconcile conflicting claims".
- "foundational decisions, from how claims are represented and resolved to how trust is assigned";
- "streams arrive continuously, out of order and at very different rates, so the graph is eventually consistent by design";
- "every job is idempotent and resumable", so the graph converges to the same state however runs interleave, fail or replay, and readers see only committed, consistent versions;
- "per-source coverage and correctness metrics, and lineage that pinpoints which source or stage broke and why";
- "a fact that changes on the web reaches it in minutes".

The KE–Query postings do not mention truth discovery.
**Status:** VERIFIED (re-fetched; promotes A5's quotation of the same text)
**Evidence class:** E3
**Evidence:** `https://api.ashbyhq.com/posting-api/job-board/exa` (JSON; `descriptionPlain` of both KE–DI postings and of KE–Query `d785f622…` and `352ee095…`).
**Retrieved:** 2026-11-30T00:36:54Z
**Implication for the spec:** R1, R6 and R8 are posting targets. Our design must name its reliability, recency and corroboration mechanisms (D3–D5), make truth a convergent pure function (D8), and emit per-source correctness metrics (D12). The posting says nothing about the algorithm Exa uses (UNKNOWN).
**Outline delta:** CONFIRMS A5; EXTENDS R6 (eventual consistency with committed reads).

### F2 — Exa's Agent documents null-over-guess, built-in citations and confidence, and "cannot verify" as distinct from "absent"

**Claim:** Exa's Agent docs say:
- "Agent may return `null` when evidence does not support a field, even if the submitted schema marks it as required or non-nullable";
- "Do not duplicate Exa's built-in citations or confidence in your schema";
- completed runs carry "`output.grounding`: citations for text or structured fields".

The quickstart's verification example says to use `absent` only after successfully inspecting the website and finding no such page, and `cannot_verify` when the site is unreachable, blocked, fails to render or cannot be inspected reliably: "Never use absent when inspection failed". The enum is `present | absent | cannot_verify`.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/agent/best-practices.md` (lines on `null`, citations and confidence); `https://exa.ai/docs/agent/quickstart.md` ("Verify and enrich a specific entity"); index `https://exa.ai/docs/llms.txt`. 11_B1 §4.5 records the `grounding[{field, citations[], confidence ∈ low|medium|high}]` shape from the OpenAPI document.
**Retrieved:** 2026-11-30T00:41:25Z (index); 00:41:31Z (pages)
**Implication for the spec:**
- The product contract prefers absence to unsupported values (D6's rendering rule).
- Confidence is a product field, so our KE-backed confidence must be calibrated or omitted (D6).
- "Cannot verify ≠ absent" is the same discipline as INV-15 and F2's coverage-proof retraction (D5, D10).

This is evidence about product behaviour, not about Exa's KE internals.
**Outline delta:** CONFIRMS INV-15 at the product layer; EXTENDS 11_B1 §4.5 (Agent grounding) to KE facts.

### F3 — Even "clean" domains conflict heavily; copying and staleness are major causes; no fusion method dominates; accurate trust knowledge would fix about half the errors

**Claim:** Li, Dong, Lyons, Meng and Srivastava studied two domains, Stock (55 sources, 1,000 symbols, every weekday of July 2011) and Flight (38 sources, December 2011):
- For 70% of data items more than one value is provided; of these conflicts, nearly 50% come from various kinds of ambiguity, 20% from out-of-date data and 30% "seem to be caused purely by mistakes". In Stock, about one third of conflicts come from out-of-date data (34% in the reason breakdown); in Flight, 11%.
- Only 70% of correct values are provided by a majority of the sources.
- Dominant-value voting reaches 0.908 (Stock) and 0.864 (Flight). Keeping one source per copying group raises this to 0.923 and 0.927.
- Copying groups include 11 sources that "all derive their data from Financial Content"; others work through "query redirection" or an "embedded interface".
- The copy-aware ACCUCOPY scores 0.958 / 0.960 given sampled source trustworthiness, but 0.892 on Stock without it, because its copy detection handles similar values poorly and produces many false positives.
- No method was consistently better than the others.
- Knowing precise trustworthiness "can fix nearly half of the mistakes in the best fusion results".
- Many conflicts on one attribute from one source are "a red flag" for its schema mapping; many conflicts on one object from one source flag its instance mapping.
- The paper proposes seeding trust "from sampling or based on results on the data items where data are fairly consistent".

**Status:** VERIFIED
**Evidence class:** E4 (PVLDB 6(2), 2012; VLDB 2013)
**Evidence:** `http://www.vldb.org/pvldb/vol6/p97-li.pdf` (§1, §3.2–§3.4, Tables 5, 7–9, §5).
**Retrieved:** 2026-11-30T00:37:32Z
**Implication for the spec:**
- Copy grouping (D2) and trust estimation (D3) are both load-bearing, and inaccurate trust can harm fusion. Hence anchors and gates.
- Numeric similarity breaks naive copy detection (D2's exact-rare-value rule).
- Staleness is a primary cause of conflict (D5).
- Policies are chosen per predicate family and gated per slice (D4).
- Conflicts feed F3 and F2 as anomaly signals (D12).

**Outline delta:** CONFIRMS DI-106 ("copy/syndication provenance groups get capped or discounted influence"); EXTENDS it with the staleness and anomaly-signal uses.

### F4 — Source dependence: shared false values reveal copying; the vote discount is I(S) = Π(1 − c·P(S∼S′)); authoritative copiers can still win

**Claim:** Dong, Berti-Equille and Srivastava (VLDB 2009) argue that "sharing the same false value is typically a rare event when the sources are fully independent", so two sources that share many false values are likely dependent. Accuracy also gives direction: when the accuracy of the shared data differs sharply from one source's overall accuracy, that source is more likely the copier.
- Vote counts are estimated in a greedy source order with `I(S) = Π_{S0∈Pre(S)} (1 − c·P(S ∼ S0))`. The estimate t satisfies `t0 ≤ t ≤ 1.5 t0` and costs `O(s² log s)` per object.
- In the falsifier experiments, "even 1000 falsifiers cannot falsify one true value against 25 non-falsifiers" when they copy blindly. But with copy probability 0.5 the falsifiers "look like independent sources and only 6 falsifiers are required under the ACCU algorithm". "Only 4 falsifiers" suffice when they are accurate copiers (εf = 0, cf = .8).
- On the AbeBooks set: NAIVE 0.71, DEPEN 0.83, ACCU 0.87.
- The survey adds the limit: the principle "becomes ineffective when some sources copy information from a good source".

**Status:** VERIFIED
**Evidence class:** E4 (PVLDB 2(1):550–561, 2009)
**Evidence:** `https://lunadong.com/publication/dependence_vldb.pdf` (§1, §3.2.2 Theorem 3.4, §6.4 falsifiers, Table 6); `https://arxiv.org/pdf/1505.02463` §3.2.3 (the limit).
**Retrieved:** 2026-11-30T00:39:19Z; 2026-11-30T00:37:32Z
**Implication for the spec:**
- D2's statistical layer uses the shared-rare-false-value test with this discount, run only where overlap is enough to test.
- Copiers of good sources are harmless to accuracy but still not independent, so structural grouping matters even when they are right.
- Partial copiers that look independent motivate the breadth cap (D2 iii).
- Accurate authorities can be falsified by a few accurate copiers, so authority scope is bounded (D4, D11).

**Outline delta:** EXTENDS DI-106 with the concrete discount.

### F5 — Dynamic truth: sources differ in coverage, exactness and freshness; slow updaters are not copiers; lifespan inference is quadratic in sources

**Claim:** "Truth Discovery and Copying Detection in a Dynamic World" (VLDB 2009) models source quality as **coverage** ("how many values in the history a source covers"), **exactness** ("how many updates conform to the reality") and **freshness** ("how quickly a source captures a new value").
- Its 12 Manhattan restaurant sources, crawled weekly from 1/2009 to 3/2009, range in freshness from .10 to .93 and in exactness from .90 to .996. One aggregator "seems to have copied from several other sources, including some out-of-date listings".
- The HMM considers coverage, freshness and exactness "to avoid identifying slow updaters as copiers", and "a copier is more likely to remain as a copier".
- One round of LIFESPAN costs `O(|O|·|S|²·|T| + m·|O|·|S|·|T|² + u·|S|)`.
- "Delayed publishing" is handled when a source publishes an update later than the change is observed.

**Status:** VERIFIED
**Evidence class:** E4 (PVLDB 2(1):562–573, 2009)
**Evidence:** `https://lunadong.com/publication/lifespan_vldb.pdf` (abstract, §1 Table 1, §2 CEF definitions, Proposition 4.2, §5).
**Retrieved:** 2026-11-30T00:39:19Z
**Implication for the spec:**
- Trust carries freshness (a capture-lag distribution) next to accuracy (D3).
- Temporal decisions use lag-adjusted effective times (D5).
- Lifespan-style HMM inference is quadratic in sources and time points, so it is not an online mechanism at 5×10⁷ publishers. We take its *measures*, not its inference.

**Outline delta:** CONFIRMS DI-087 (late corrections); EXTENDS 29_F1 D7 (witness time) with source lag.

### F6 — Knowledge-Based Trust: separate extraction errors from source errors; adapt source granularity by split and merge; trust is orthogonal to PageRank; copy detection at billions of sources is open

**Claim:** KBT (Dong et al., Google, 2015) estimates a source's trustworthiness as the probability that it holds the correct value for a fact, given that it mentions any value for that fact, so sources with few facts are not penalised "so long as they are correct".
- It separates extraction errors from factual errors in the web source by joint inference in a multi-layer probabilistic model, because "extraction errors are far more prevalent than source errors".
- Granularity is adaptive. A source is `⟨website, predicate, webpage⟩`. Too-small sources "back off" to a parent to "borrow statistical strength", and too-large ones are split. The defaults are m = 5 and M = 10K, and "on average each iteration has a speed up of 3".
- It covers 2.8B triples, trust for 119M webpages and 5.6M websites. "KBT and PageRank are orthogonal signals": of 85 trustworthy sites, "only 20 … have a PageRank over 0.5". Of 15 gossip sites, 14 are in the top 15% by PageRank, "for all of them the KBT are in the bottom 50%".
- Footnote: "Previous works … discussed how to detect copying and correlations between sources in data fusion; however, scaling them up to billions of web sources remains an open problem".
- Initialising from a gold standard helps most at fine granularity.

**Status:** VERIFIED
**Evidence class:** E4 (arXiv 1502.03519, 2015-02-12; PVLDB)
**Evidence:** `https://arxiv.org/pdf/1502.03519` (§1, §2 with footnote 2, §4, §5.3–§5.4, Table 7, Figures 7 and 10).
**Retrieved:** 2026-11-30T00:37:32Z
**Implication for the spec:**
- Trust keys are hierarchical with back-off (D3).
- Extraction confidence and source accuracy are separate factors (D3; INV-F1-d).
- D3's TrustRank-style host trust is a weak prior, not trust (D3).
- Copy detection is restricted to structural signals plus bounded candidate pairs (D2).

**Outline delta:** CONFIRMS 29_F1 D5 (three confidences); CORRECTS any design that uses link authority as source accuracy.

### F7 — Knowledge fusion at 1.6B triples: provenance = (extractor, URL); MapReduce E/M stages with sampling and a round cap; calibrated probabilities are achievable; single-provenance triples are about 30% accurate

**Claim:** "From Data Fusion to Knowledge Fusion" (PVLDB 7(10), 2014) fuses 1.6B unique triples from 12 extractors over more than 1B pages.
- It treats "each (Extractor, URL) pair as a data source, which we call a provenance".
- ACCU and POPACCU are implemented as MapReduce stages: partition by data item (Bayesian inference), then by provenance (accuracy), iterated, with sampling of "L triples (by default we set L = 1M)" per reducer and forced "termination after R rounds (by default we set R = 5)".
- POPACCU "is more robust than ACCU in case there exists copying between the sources, because copied false values may be considered as popular false values".
- All three methods "assume single-truth … theoretically invalid for non-functional predicates, but in practice it performs surprisingly well".
- After the authors' improvements, triples predicted above 0.9 have real accuracy 0.94, those below 0.1 about 0.2, and those in [0.4, 0.6) about 0.6.
- 75% of the triples are extracted by a single extractor, with accuracy near 30%; 51% are extracted from a single web page, also with accuracy near 30%.
- Extractors "can be correlated", with a precision drop "when the number of extractors increases from 8 to 9, mainly because of correlations between the extractors".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://arxiv.org/pdf/1503.00302` (§1, §3.1–§3.2.2, §4.1 Figure 8, §4.2).
**Retrieved:** 2026-11-30T00:37:32Z
**Implication for the spec:**
- The batch EM shape: item stage, source stage, ≤ 5 rounds, per-reducer caps (D3, D8).
- POPACCU's empirical false-value distribution in `accu_vote` (D4).
- Calibration is a gate, not an assumption (D6).
- A single provenance is weak unless source × reading quality is high (D6 thresholds).
- Correlated extractors are why `agent_job` re-readings never add a vote (D10).

**Outline delta:** CONFIRMS DI-106 ("no universal numeric truth score without calibration").

### F8 — Multi-truth needs two-sided source quality; "unknown" can be a correct output

**Claim:** LTM (Zhao et al., PVLDB 5(6), 2012) models false positives and false negatives as two separate aspects of source quality. It is the first approach designed for multi-valued attributes, runs in linear time, and has a faster incremental variant that reuses quality learned so far for inference on new data. The survey (Li et al., 2015) says:
- most truth-discovery methods hold the "single truth" assumption, which does not always hold (book authors, for example);
- for objects without a truth, "the choice of 'unknown' can be a correct output";
- labelling loses information, while scoring assigns each claimed value a score, usually a probability;
- most methods output opaque results, and explanation methods list the supporting evidence as positive explanations and the opposing evidence as negative ones.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://arxiv.org/pdf/1203.0058` (abstract, §1, §3); `https://arxiv.org/pdf/1505.02463` (§3.5.1–§3.5.5).
**Retrieved:** 2026-11-30T00:37:32Z
**Implication for the spec:**
- `multi_truth` uses per-value two-sided evidence. Omissions count only from scope-complete sources (open world) (D4).
- `unknown` is a first-class status (D6).
- Explanations list supporting and opposing evidence per candidate (D7).

**Outline delta:** CONFIRMS INV-15; EXTENDS 29_F1 D3 (cardinality drives the policy).

### F9 — Long-tail sources: most sources make few claims; confidence intervals discount them without dropping them

**Claim:** CATD (Li et al., PVLDB 8(4), 2014) says most sources provide only a few claims and only a few sources make many, which makes reliability estimates for small sources "unreasonable".
- Its estimator uses "the confidence interval of the variance", where "the chi-squared distribution … incorporates the effect of sample size", so that for small sources "the weight is mostly dominated by the chi-squared probability value".
- Removing sources with "less than 1% of the number of claims made by the biggest source" leaves 88.07% coverage and loses "10491 claims counting for 20.74% of all claims".
- The survey: "a source is useless only when it guesses answers randomly"; "the incorporation of bad sources may even hurt the performance".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.vldb.org/pvldb/vol8/p425-li.pdf` (abstract, §1, Figure 2); survey §3.2.7.
**Retrieved:** 2026-11-30T00:41:48Z; 2026-11-30T00:37:32Z
**Implication for the spec:** Fusion uses a trust *lower confidence bound* (a Beta quantile for categorical predicates, CATD-style variance bounds for numeric ones). Small sources are kept, discounted and backed off (D3).
**Outline delta:** EXTENDS DI-106 ("reliability per field and per task") with sample-size awareness.

### F10 — The survey's general principle, initialisation, streaming and evaluation problems

**Claim:** The survey (Li et al., arXiv 1505.02463, 2015) states the principle: a source that often provides trustworthy information is assigned high reliability, and information supported by highly reliable sources is likely to be selected as truth. It can find "the wisdom of minority".
- Under uniform initialisation, "the aggregated results … rely on the majority to a certain extent", and in knowledge-graph tasks "most of the sources are unreliable" ("62% of the true responses are produced only by 1 or 2 of the 18 systems").
- "even a small set of labeled truths could improve the performance".
- Most existing truth-discovery methods "are batch algorithms", inefficient on streaming data because they must re-run when new data arrive.
- Without ground truth, evaluation of knowledge-graph construction "becomes a big challenge".
- Fine-grained reliability ("a website may have very different reliabilities for different attributes") and source correlations (positive, as with "sharing similar rules for information extractors", and negative) are discussed.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://arxiv.org/pdf/1505.02463` (§2.2, §3.1.6, §3.1.7, §3.2.3–§3.2.6, §5).
**Retrieved:** 2026-11-30T00:37:32Z
**Implication for the spec:**
- Seed trust from labels and authorities, not uniformly (D3).
- The online path evaluates against a fixed trust version, and batch re-estimates it (D8). That is our answer to "streaming re-runs the batch".
- Evaluation needs F6's audit labels and authority overlap (D12).

**Outline delta:** CONFIRMS DI-153 (quality gates without full ground truth).

### F11 — An OSS truth-discovery library iterates whole-dataset matrices for a fixed 20 rounds and max-normalises scores, which are therefore not probabilities

**Claim:** The `truthdiscovery` Python library (`github.com/joesingo/truthdiscovery`, commit `3ca752c06c5ca6a14ac1bfeecd3c82f7598e26de`) implements Majority voting, Sums, Average.Log, Investment, PooledInvestment, TruthFinder (and a `crh.py` module).
- "all algorithms are *iterative*", and "the default `iterator` is a `FixedIterator` for 20 iterations"; TruthFinder iterates "until convergence in `DistanceMeasures.COSINE` with threshold 0.001".
- `Sums._run` computes `new_trust = data.sc @ belief; belief = data.sc.T @ new_trust`, then normalises both "so that the largest entries in each are 1; otherwise trust and belief scores grow without bound".
- `BaseIterativeAlgorithm.run` processes the whole `Dataset` each call. There is no incremental entry point.

**Status:** VERIFIED
**Evidence class:** E4 (OSS)
**Evidence:** `https://truthdiscovery.readthedocs.io/en/latest/_sources/algorithms.rst.txt`; `https://api.github.com/repos/joesingo/truthdiscovery/git/trees/master?recursive=1` (sha above); raw `truthdiscovery/algorithm/base.py`, `algorithm/sums.py`, `utils/iterator.py`, `algorithm/truth_finder.py` at that sha.
**Retrieved:** 2026-11-30T00:41:00Z (docs, tree); 00:41:07Z (source files)
**Implication for the spec:**
- Hub-and-authority style scores are relative rankings, so they must never be exposed as confidence (D6: calibrated or null).
- Off-the-shelf implementations are batch and whole-graph. The incremental path is ours to design (D8).
- They are useful as v0 baselines and as F6 comparison arms (§10).

**Outline delta:** EXTENDS F10 (the streaming gap, seen in code).

### F12 — Three production models agree: keep every source's value with provenance, mark a preferred value with a reason, and keep alternatives queryable

**Claim:**
- **Wikidata, Help:Ranking.**
  - "Ranks should not be confused with references … References merely state where a data value comes from; ranks indicate what data value is considered the most correct". "The *preferred* rank is assigned to the most current statement or statements that best represent consensus".
  - "A normal rank provides no judgement or evaluation of a value's accuracy". The *deprecated* rank is "for statements that are known to include errors … or that represent outdated knowledge (i.e. information that was never correct …)", but "This *does not* apply to correct historical information … Such statements should instead be annotated with the appropriate P580/P582 qualifiers".
  - Deprecating rather than deleting "allows other users to know not to re-add the value". "More than one value can be assigned the preferred rank". Reasons go in P7452 and P2241 qualifiers, and disputes in "statement disputed by".
- **Data Commons.**
  - "multiple sources might provide data on the same variable, but use different measurement methods, cover data spanning different time spans, use different units"; each is a *facet*.
  - One facet is designated "the preferred facet", chosen by an internal ranking that prioritises completeness and data quality; unless told otherwise, endpoints return values from preferred facets.
  - The v2 observation page says a query returns all available facets by default, so results may mix observations, and consistency requires "a facet filter".
- **Overture Maps.**
  - A `SourceItem` has `property` (a JSON Pointer; the root value `""` means the record applies to the whole feature, except properties that have their own source record), `dataset`, `license` ("a valid SPDX license identifier"), `record_id`, `update_time` (last update of the source record) and `confidence` (the source dataset's confidence value, relevant for ML-derived data).
  - A Place's `confidence` is "how confident we are that the place exists. A confidence score of 0 … will always be paired with an operating_status of "permanently_closed"".

**Status:** VERIFIED. Overture's `/schema/reference/core/source_item/` returned HTTP 404 (**INACCESSIBLE**), and `/schema/reference/common/source_item/` returned 200 and is the page read. The two Data Commons pages differ on the default behaviour (the glossary says preferred facets; the v2 observation page says all facets); both are recorded, and nothing here depends on which is current.
**Evidence class:** E4 (production schemas and docs)
**Evidence:** `https://www.wikidata.org/w/index.php?title=Help:Ranking&action=raw`; `https://raw.githubusercontent.com/datacommonsorg/docsite/master/glossary.md`; `https://docs.datacommons.org/api/rest/v2/observation`; `https://docs.overturemaps.org/schema/reference/common/source_item/`; `https://docs.overturemaps.org/schema/reference/places/place`.
**Retrieved:** 2026-11-30T00:40:20Z (Wikidata, Data Commons, Overture place); 00:40:38Z (Overture source item)
**Implication for the spec:**
- **Rank and truth are distinct from provenance.** Historical values are `normal` with intervals, not deprecated. `deprecated` means judged erroneous and is kept to prevent re-adding. Several preferred values are allowed for multi-valued predicates (D6).
- Every decision carries a reason (D7).
- Series are never spliced across facets with different methods; one preferred facet is chosen with alternatives kept (D4 `series_facet`).
- Existence (a place's operating status) is a fact with its own confidence (D4, §7).

**Outline delta:** CONFIRMS 29_F1 D5 (ranks, read-time current value); EXTENDS it with rank semantics and reasons.

---

## 3. Interfaces (contracts consumed and produced)

| Contract | Direction | What F4 fixes or assumes |
|---|---|---|
| CT-F1-1 registry | consumed | `cardinality`, `temporal kind`, `truth policy`, unit and normaliser (value equality and tolerance), `closed-world scopes`, sensitivity; F4 adds per-policy parameters through CT-F4-1 |
| CT-F1-2 claims + evidence · CT-F2-1 assertion sets | consumed (trigger) | lifecycle (active, retracted, withdrawn, purged); `extraction_confidence` (calibrated); `method`; `source_class`; `license_class`; `t_witness` and `witness_basis`; `assertion_scope` completeness |
| CT-F1-4 / CT-F3-3 memberships, redirects · CT-F3-4 identity events | consumed (trigger) | claim attribution is `claim ⋈ membership ⋈ redirect*` at one T (CF-F3-1); relation values are canonicalised to effective object ids |
| CT-F3-2 identifier-scheme semantics | consumed | `authority = registry-issued` marks authority scopes for `authority_first` (D4) |
| CT-D3-02 `DupCluster` · CT-D3-03 `HostQuality` | consumed | cluster membership and **origin** (structural copy group; cite the origin); `mirror_of`, `trust`, `spam_score` as weak priors (D2, D3) |
| CT-C2-02 change-and-value model | consumed | per-URL change interval `Δ̂` as a freshness prior for page sources (D3) |
| CT-D2-02 `DocMetadata` | consumed (via evidence) | `t_pub` confidence decides whether `witness_basis = t_pub` is usable (D5); visible-consistency flag for markup (D10) |
| CT-067 KE commit ts, watermarks, promotion | consumed | statement transactions commit at one `ts_c`; bases promote by CAS (D8, D9) |
| CT-071 deny set | consumed | read-time hide first; F4 recomputes after construction withdraws (D11) |
| CT-F1-5 statements | **produced (writer F4)** | `support` grouped by F4 groups; `truth_status`, `rank`, `truth_probability` (quantised, calibrated or null), `valid` with inferred bounds and basis, `policy@v`, `explanation_ref`; new fields `fragile`, `margin` (D6) |
| CT-F1-6 entity revisions | produced with F5 | `rev` increments only on render-relevant statement change (29_F1 D6) |
| **CT-F4-1** truth-policy registry `policy@v` | produced (control plane) → F4 workers, F5 (currency function), H5 (render rule), F6 | per predicate family: policy kind, `τ_p`, margin, hysteresis, `λ_p`, tolerance and granularity lattice, authority scopes, breadth cap κ, calibrator ref |
| **CT-F4-2** source registry and trust table `trust@v` | produced → F4, F6, K2, H4 (optional feature) | hierarchy keys; Beta posterior; lower bound; freshness lag distribution; CEF measures; authority scopes; declared lineage `derived_from`; `established` flag |
| **CT-F4-3** structural copy groups `groups@g` | produced → F4, **F3 (merge breadth, CF-F4-3)**, F6 | `(source_key or doc_key) → group_id` with kind ∈ {source_key, host_template, dup_cluster, host_family, declared_lineage}; truth-independent by construction |
| **CT-F4-4** statistical dependence table `dep@v` | produced → F4 only (truth-dependent; never fed to F3) | `(publisher pair) → P(dependent), direction?, c_hat, evidence counts` |
| **CT-F4-5** statement build API | produced → F2 commit path (incremental), F3 structural transactions (in-transaction), F5 base builder (staged) | `evaluate(slots, at snapshot) → statement versions + explanations`; idempotent on the input digest |
| **CT-F4-6** explanation record + `Explain` (internal RPC, an F5 plan shape) | produced → H5 (extended provenance), I3/I4, Agent Monitors citations, review tools, F6 audits | §4.6; materialised for contested slots, re-derived otherwise at a bound K |
| **CT-F4-7** freshness sidecar | produced → F5 (currency at read), H5 (`lastCorroborated`, extended), F6 (fact-age metrics) | `(statement_key) → held_through (day)`; daily base; not MVCC per witness (CF-F4-2) |
| **CT-F4-8** truth telemetry | produced → F6, K1, K2 | per (type, predicate family, policy@v, source class): contested, disputed and unknown rates; flip rate; calibration bins; trust drift; breadth-cap and quarantine hits; L10 histograms; re-run diff stats |
| **CT-F4-9** anomaly signals | produced → F3 review queue and triggers, F2 mapping alarms | `SplitHint{entity, slot set, mention partition}`; `MappingHint{source, predicate, conflict rate}`; hints only, never features |
| **CT-F4-10** truth work item | internal queue contract → E3/E4 scheduler | `{item_key = H(slot_key, input version vector), trigger, lane ∈ {online, structural, rewitness, backfill, bulk}, owner}` |
| CT-C2-03 `RecrawlRequest` | produced onto | reason `ke_source_staleness` or `ke_conflict`; capped per day (D12) |

---

## 4. Data model

```
 SOURCE SIDE (F2)        ATTRIBUTION (F3)                  TRUTH (F4)                                          ENTITY SIDE
 claim ─┐                                       ┌─ group resolver ◀── CT-F4-3 groups@g ◀── D3 clusters, hosts, lineage
 evidence ┴─▶ claim ⋈ membership ⋈ redirect* ──▶ slot state ──▶ policy(policy@v) ──▶ decision ──▶ statements (CT-F1-5)
 lifecycle         (entity, predicate, sep)     (group summaries)   ▲ trust@v · dep@v · calibrator@v  ├─▶ explanation (CT-F4-6)
                                                                    │                                 ├─▶ freshness sidecar (daily)
                                    batch: EM over contestable slots ┘                                └─▶ telemetry · hints · recrawl
```

### 4.1 Slot state (`ke_slot_state`; derived, rebuildable; clustered with statements by entity bucket)

`(slot_key = H(entity_id, predicate@v, separator key), ts, groups[≤ 256 {group_id, kind, values{value_key → {best_claim_id, n_claims, e_max, first_witness, last_witness, licence_display_ok}}}], tail{n_groups, n_claims, value_hist_top8}, margin, fragile, input_digest)`.

The slot state is the unit that merges union. Group summaries are additive over disjoint groups and deduplicated by `group_id` (D8). It is ≈ 40 B per slot on average, ≈ 8 TB in total.

### 4.2 Group assignment (CT-F4-3)

`group_id` is resolved in this order, first match wins:
1. declared lineage root (source registry `derived_from`, an `attributed_to` qualifier, or an `agent_job` citation);
2. the origin member of a D3 cluster (`dup_cluster`), keyed by the origin `doc_key`, never by the unstable cluster id;
3. host-template source key;
4. host family (`mirror_of`, or one registrable domain);
5. the claim's own `source_key`.

Group ids are stable across D3 cluster generations because they are keyed on origins.

### 4.3 Trust table row (CT-F4-2)

`(trust_key = (level, source class, publisher | dataset, predicate family?, predicate?), α, β, n_contestable, a_lcb = Beta⁻¹(0.10; α, β), lag{p50, p90} (days, per temporal kind), coverage, exactness, established ∈ {yes, no}, authority_scopes[], derived_from[], prior_basis, trust@v)`. A row exists only where `n_contestable ≥ m = 5` (KBT's m); otherwise the key backs off to its parent.

### 4.4 Dependence row (CT-F4-4)

`(publisher_a, publisher_b, n_shared_slots, k_true_shared, k_false_shared_rare, k_diff, P_dep, direction ∈ {a←b, b←a, unknown}, c_hat, dep@v)`.

### 4.5 Statement fields F4 writes (CT-F1-5, extended)

These are F1's fields, plus:
- `fragile: bool`: the status would change if the top group were removed;
- `margin`: the score gap to the runner-up, quantised;
- `valid` bounds with `bound_basis ∈ {STATED, SOURCE_DATED, INFERRED_TRANSITION, UNKNOWN}`;
- `truth_probability` quantised to 1/64, or null if the slice is uncalibrated;
- `decision_rule ∈ {authority, vote, transition, backoff, per_source, facet, quarantine}`.

### 4.6 Explanation record (CT-F4-6)

`(statement_key, ts, slot_key, inputs {cut ts, policy@v, trust@v, dep@v, groups@g, calibrator@v}, decision {status, rank, probability, rule, margin, fragile}, candidates[{value_key, score, probability, status}], groups[{group_id, kind, members, representative {claim_id, obs_id, url_key, locator}, a_lcb, e, I, r, contribution, value_key}], opposing[{…}], transition? {old, new, window [after, before]}, notes[reason codes])`. ≈ 300 B compacted. It is materialised for contested slots and re-derived otherwise.

### 4.7 Freshness sidecar (CT-F4-7)

`(statement_key, held_through_day, witness_groups_last_30d)`. It is rebuilt daily from evidence aggregates as part of KE base promotion (14_B3 D8 step 5). It is **not** MVCC per witness. A read at `t` uses the newest sidecar base ≤ `t`, so it is reproducible at day granularity.

---

## 5. Design: the pipeline

```
 triggers (CT-F4-10, idempotent on H(slot_key, input versions)):
   F2 assertion-set commits (claim lifecycle) · F3 attaches · F3 structural tx (synchronous) · D3 cluster-feed changes
   · suppression withdrawals · contested-slot re-witnesses · trust/policy/dependence version activation (backfill)
        │
        ▼
 [A] attribute: claims ⋈ memberships ⋈ redirect* at snapshot ts_r → slot inputs (per entity bucket)
 [G] group: CT-F4-3 resolver → group summaries (cap 256 by weight; tail summarised) → slot state
 [P] policy(predicate): accu_vote | multi_truth | temporal_state | numeric | authority_first | per_source | series_facet
        inputs: a_lcb (trust@v), e (extraction), I (dep@v discount, greedy order), r (recency/currency), breadth cap κ
 [C] calibrate (calibrator@v per predicate family) → status / rank / probability with τ_p, margin, hysteresis,
        precision back-off, fragile bit
 [W] write if changed: statement versions + slot state + explanation (contested) in ONE KE tx at ts_c (group commit
        per bucket ≤ 100 ms; OCC on slot input versions) ──▶ F5 projections (L6) ──▶ revisions / FC-2 (L7)
 [O] side outputs: telemetry (CT-F4-8) · anomaly hints → F3, F2 (CT-F4-9) · RecrawlRequest → C2 (CT-C2-03)

 batch lanes:
   [E] weekly trust EM over contestable slots at cut c (≤ 5 rounds; anchors) ─▶ trust@v+1 ─▶ F6 gate ─▶ activate (CAS)
   [X] weekly dependence detection over candidate pairs ─▶ dep@v+1 ─▶ gate ─▶ activate
   [R] margin-filtered re-evaluation backfill after activation (bulk priority)
   [B] full re-evaluation base (policy change, monthly) ─▶ staged rows + reconcile set ─▶ diff gate ─▶ promotion (D9)
   [F] daily freshness sidecar build ─▶ part of KE base promotion
```

---

## 6. Decisions

### D1 — The slot, the independent witness, and truth as a pure function of versioned inputs

**Decision.**
1. **Slot.** `(effective entity, predicate@v, separator key)`, where the separator comes from F1's `single_per(…)` qualifiers. Relation slots use the object's **effective** entity id as the value key (F3 D6.5), so a statement about a merged-away object groups with the survivor at the next evaluation. F5 and H5 apply the closure at read meanwhile.
2. **Candidates** are the distinct `value_key`s of active claims in the slot, under the predicate's equality semantics (F1 D3), plus `SOME_VALUE`. `NO_VALUE` counts only from a declared closed-world scope (REQ-F1-03). Values related by granularity or tolerance form a lattice, not separate candidates (D6.4).
3. **Witnesses are groups** (D2). A group contributes at most one vote per value. Its strength is its best member (max extraction confidence, latest witness), not its size.
4. **Determinism.** `statement_versions(slot) = F(slot inputs @ ts_r, policy@v, trust@v, dep@v, groups@g, calibrator@v)`. The output digest is stored, and an equal digest writes nothing. The five versioned artifacts move only by fenced activation (INV-12), so every statement names the versions it was computed under.

**Evidence class:** E4 (F3, F4, F7: provenance-level fusion; F12: statements vs references), E3 (F1: convergence), E5.
**Options considered:**
- (a) fuse at the claim level (each claim one vote);
- (b) fuse over independent groups per slot (chosen);
- (c) fuse per entity as a joint model over all slots.

**Why not the others:**
- (a) makes 500 syndicated copies 500 votes (K-F6), and it rewards host-template repetition 142× (30_F2 D3).
- (c) captures object relations (the survey's "object relations" direction, F10) but couples every slot of a hub into one inference and breaks per-slot incremental evaluation. Cross-slot constraints (birth before death; founded before a funding round) are instead **checks** that emit anomaly hints and lower probability by a declared rule (D12).

**Invariant:** **INV-F4-a** (copies are one witness); **INV-F4-b** (pure function; no-op writes nothing); INV-2; INV-16.
**Failure mode:** **A group key changes meaning between versions** (D3 regenerates clusters), so supports appear to churn. *Mitigation:* group ids are keyed on cluster **origins** (§4.2), regrouping is a versioned `groups@g` activation, and re-evaluation after it is margin-filtered (D8).
**Implication for the spec:** CT-F4-5. F1's statement `support` is grouped by F4's `group_id`.
**Outline delta:** CONFIRMS 29_F1 §3.5 ("copies are one group"); RESOLVES the unit of fusion for Part VII.

### D2 — Copy and correlation detection in three layers, with a breadth cap

**Decision.**
1. **Layer (i): structural groups** (CT-F4-3), truth-independent and recomputed with `groups@g`:
   - the same `source_key`;
   - host-template claims (one per host, 30_F2 D3);
   - **D3 near-duplicate clusters**: every member's claims join the group of the cluster's **origin** document (23_D3 §7.10), and the origin is the cited representative;
   - **host family**: one registrable domain, D3 `mirror_of`, and declared ownership links;
   - **declared lineage**:
     - (a) the source registry's `derived_from`, for example a firmographic vendor that resells a registry, which joins the registry's group for the predicates it resells;
     - (b) the `attributed_to` qualifier F2 extracts from "according to X" phrasing (proposed to F2, OQ-F4-3);
     - (c) `agent_job` claims, which join the groups of the pages they cite (D10).
2. **Layer (ii): statistical dependence** (CT-F4-4), weekly in batch, F4-internal.
   - **Candidate pairs** are publisher pairs that co-occur in ≥ 50 contestable slots. Pair incidences are emitted from the slot evaluations, capped at the top 64 groups of a slot.
   - **The statistic** is Dong et al.'s Bayesian posterior over shared true values, shared false values and differing values (F4), with three changes:
     - only **exact `value_key` equality on non-trivial values** counts as a shared value. Values within numeric tolerance, coarse values and the top 1% most frequent values of the predicate are excluded. This is the remedy for the numeric false positives F3 reports;
     - shared false values are weighted by rarity (POPACCU's distribution, F7);
     - a **temporal precedence** term counts how often b's first witness of a value follows a's by ≤ 14 days, never the reverse. It orients direction, adjusted for each source's capture lag so that slow updaters are not taken for copiers (F5).
   - The discount is applied as `I(g) = Π_{g′ ∈ Pre(g)} (1 − c·P(g ∼ g′))` in Dong's greedy order (F4). `c` is fitted per pair; it is a scalar under B15.
   - It uses `trust@v` and statement outputs of the **previous** cycle, so there is no online feedback loop.
3. **Layer (iii): the breadth cap.**
   - A group is **established** when its trust key has `n_contestable ≥ 50` and is at least 30 days old.
   - The combined contribution of unestablished groups to any one value is capped at κ = 1 × the median established-group contribution for that predicate family.
   - This is the defence against partial copiers that "look like independent sources" (6 sufficed in F4's experiment) and against coordinated campaigns of fresh hosts (30_F2 D11).
4. **Burst quarantine.** When F2's alarm sees a cross-host burst of identical new claims, the slot's new value gets `rule = quarantine`. It counts as one unestablished group until the burst ages ≥ 7 days with an established independent group appearing, or a reviewer clears it.

**Evidence class:** E4 (F3, F4, F5, F6 footnote, F7), E5 (thresholds; the cap).
**Options considered:**
- (a) assume independence and use POPACCU only;
- (b) all-pairs statistical copy detection;
- (c) structural groups only;
- (d) layered structural + bounded statistical + breadth cap (chosen).

**Why not the others:**
- (a) is "more robust … in case there exists copying" (F7), but it still counts 500 syndicated copies as popular support for a value.
- (b) is "an open problem" at billions of sources (F6), and LIFESPAN-style inference is quadratic in sources and time points (F5).
- (c) misses undeclared aggregator copying, such as the 11 Financial Content sources (F3).

**Invariant:** INV-F4-a; **INV-F4-g** (breadth cap); INV-5 (the group kind is in the explanation).
**Failure mode:** **A false dependence suppresses an independent confirming source.** Two accurate registries share many rare *true* values. *Mitigation:* only shared values judged false raise P(dependence), as in Dong's model; shared true values do not. The discount is bounded (I ≥ 0.2). An F6 slice compares accuracy with and without layer (ii) and gates its activation.
**Implication for the spec:**
- CT-F4-3 is consumable by F3's breadth rule, so two scraper hosts copying one profile are no longer "two independent provenance groups" (CF-F4-3).
- F2 proposes `attributed_to`.
- D3 keeps origin stable.

**Outline delta:** EXTENDS DI-059 and DI-106; RESOLVES OQ-F3-1 (copy groups vs provenance groups).

### D3 — Source trust: hierarchical keys, Beta lower bounds, extraction kept separate, anchored batch EM, freshness as part of trust

**Decision.**
1. **Keys and back-off** (F6). Levels:
   - L0 source class (`registry`, `first_party`, `vendor`, `crawl`, `user_fetch`, `live_feed`, `agent_job`);
   - L1 publisher (registrable domain) or vendor dataset;
   - L2 publisher × predicate family;
   - L3 publisher × predicate.

   A level is used if it has ≥ 5 contestable claims; otherwise its parent is used. A source with very many claims is split by a hash of the page for *estimation* only, as KBT does with M = 10K, to keep reducers balanced.
2. **Posterior and bound.** `A ~ Beta(α₀ + s, β₀ + f)`, where s and f are sums of `P(claim correct)` and `P(claim incorrect)` over **contestable** claims. A contestable claim is one in a slot with ≥ 2 independent groups, or with an authority or audit label. **Fusion uses `a_lcb`, the 10% quantile** (F9's sample-size argument). The lower bound is what makes small sources harmless without dropping them.
3. **Extraction is a separate factor.** A group's effective reading accuracy is `A*_g = e_g · a_lcb(g) + (1 − e_g) · q`, where `e_g` is F2's calibrated extraction confidence and `q` the empirical chance that a misread value collides with the truth (≈ 0). Extraction failures therefore do not lower a source's trust (F6, F7).
4. **Priors (α₀, β₀)**, by strength:
   1. **audit labels** (F6 samples): the strongest, used as semi-supervised anchors (F10; F3 "seed trust");
   2. **authority overlap**: agreement with `authority_first` values where they exist (registries, DOI and ORCID registrars) gives silver labels for other sources' accuracy on those predicates;
   3. **class priors**, for example registry 0.97, first-party on self-description 0.9, vendor 0.85, generic crawl 0.7 (PROPOSED; F6 measures);
   4. **D3 `HostQuality.trust`**, as a weak nudge only, because link authority is orthogonal to factual accuracy (F6).
5. **Freshness is part of trust** (F5). Per key and temporal kind it stores the capture-lag distribution (p50, p90). The lag is estimated from transitions with a `STATED` or authority-witnessed change time. The default is C2's per-URL `Δ̂` for page sources (CT-C2-02) and the vendor's declared delivery cadence for datasets. Coverage and exactness are kept for F6 metrics.
6. **Estimation.**
   - A **weekly batch EM at cut c** runs over contestable slots in the KV MapReduce shape: E-stage by slot, M-stage by trust key, ≤ 5 rounds, damping 0.5, per-reducer sampling caps (F7).
   - **Daily deltas** of sufficient statistics come from changed slots, published as `trust@v+δ`.
   - Every version passes F6's gates: calibration and accuracy on held-out audits; a trust-drift check against audited accuracy; and the share of slots that would flip.
   - Activation is fenced and forward-only.
7. **Self-confirmation is impossible.** Uncontested claims never update s or f, so a source cannot raise its own trust by being the only voice (INV-F4-f).

**Evidence class:** E4 (F3, F5, F6, F7, F9, F10), E5 (priors, thresholds).
**Options considered:**
- (a) one global trust score per host;
- (b) per-(host, predicate) scores without back-off;
- (c) hierarchical Beta keys with lower bounds and anchored EM (chosen);
- (d) a learned trust model (a classifier over host features).

**Why not the others:**
- (a) ignores that "a website may have very different reliabilities for different attributes" (F10). A news site is accurate on headquarters and noisy on revenue.
- (b) is unestimable for the long tail (F9).
- (d) is training and is ruled out by HD-9.

**Invariant:** INV-F4-f; INV-F1-d (three confidences distinct); INV-12 (trust activation).
**Failure mode:** **A rich-get-richer feedback loop.** A popular aggregator's values become "truth", which raises its trust, which entrenches its values, including its stale ones. *Mitigations:*
- audit anchors carry the strongest weight;
- trust is re-estimated from scratch at each weekly cut, not only incrementally;
- the M-stage excludes slots where the aggregator is the only established group;
- a K2 alarm fires on trust drift without audit support (|Δ a_lcb| > 0.1 in a week with no new labels);
- freshness lag discounts its stale witnesses (D5).

**Implication for the spec:** CT-F4-2. F6 owns the audit sampler and the gates. The HD-9 classification is `q_candidate` 1.
**Outline delta:** EXTENDS DI-106 ("reliability per field and per task") and 29_F1 D5 (where source trust lives).

### D4 — Fusion policies are typed by predicate

**Decision.** CT-F4-1 binds each predicate family to one policy kind. Kinds and mechanisms:

| Policy | Applies to (F1 D3) | Mechanism | Output shape |
|---|---|---|---|
| `accu_vote` | `single`, `single_per(sep)`, static | each group adds `I_g · r_g · ln(n_d · A*_g / (1 − A*_g))` to its value, where n_d comes from the predicate's empirical false-value distribution (POPACCU, F7); softmax with an "other" mass; then calibrate | one preferred (or a dispute) |
| `multi_truth` | `multi` | per value, a two-sided likelihood ratio: groups asserting v contribute `sens/fpr`; **scope-complete** groups (a closed-world declaration, or a coverage-proof complete assertion set for this predicate on this entity) that do not assert v contribute `(1−sens)/(1−fpr)`; incomplete omissions contribute nothing (F8; INV-15) | several preferred |
| `temporal_state` | `single_at_valid_time` | D5 | one preferred per valid instant; historical `normal` intervals |
| `numeric` | quantities, money | tolerance clustering by unit (counts ±5%, money ±1%, PROPOSED); trust-weighted median within the winning cluster; ranges (vendor bands) support contained points; CATD-style variance bounds for small sources (F9) | value + `precision` |
| `authority_first` | registry-issued scopes (CT-F3-2): legal name, registry id, incorporation date, officers in a registry, DOI metadata | an active authority claim within scope wins; if ≥ 2 established independent groups contradict it, it stays accepted but is flagged `authority_contradicted` for review | one preferred |
| `per_source` | `single_per(source)`: ratings, vendor scores | no fusion; one statement per source, rendered with attribution | per-source |
| `series_facet` | `series` | per (entity, predicate), one preferred facet by (authority, `a_lcb`, completeness over the window, recency of the last point); never splice two sources into one series; alternatives kept and queryable (F12) | one series + facets |
| `derived` | aggregates (F1 D5) | not fused; recomputed by derivation; excluded from every evidence set | derived |

**Evidence class:** E4 (F3: no method dominates; F7, F8, F9, F12), E5.
**Options considered:**
- (a) one global algorithm (ACCU or TruthFinder) for every predicate;
- (b) a typed policy registry (chosen);
- (c) per-predicate learned fusion.

**Why not the others:**
- (a) mis-handles multi-valued predicates (F8). It treats ratings as conflicts. It averages vendor series with different methods (F12's mixed-facet warning). And "it is not clear that the advanced method would definitely improve over the basic method on all data sets" (F3).
- (c) is training (HD-9).

**Invariant:** INV-15 (omissions count only from scope-complete sources); INV-F1-d.
**Failure mode:** **The wrong policy kind for a predicate.** For example, `employer` is declared `single` and a person's concurrent roles become a dispute. *Mitigation:* the policy kind is a registry declaration that passes F1's compatibility gate, and F6's per-predicate dispute-rate alarm catches it (a dispute rate above 3× the family median).
**Implication for the spec:** CT-F4-1. F1's registry `truth policy` references a CT-F4-1 id.
**Outline delta:** EXTENDS 29_F1 D3 (truth policy declaration).

### D5 — Temporal truth: witness timelines, source lag, inferred transitions as bounds, and currency at read time

**Decision.**
1. **Witness clock.** A witness's time is `t_pub` when D2's `t_pub` confidence is ≥ medium and `t_pub ≤ t_fetch`; otherwise `t_fetch` or `t_deliver` (29_F1 D7). A future-dated `t_pub` is clamped to `t_fetch`.
2. **Effective time.** `t_eff = t_witness − lag_p50(g)`, where the lag is the group's capture lag for the predicate's temporal kind (D3.5). A `STATED` valid interval outranks every witness inference.
3. **Transition rule** (`temporal_state`), deterministic and explainable:
   - for each candidate value v, take its credible witnesses: groups with `A*_g ≥ τ_cred = 0.6`;
   - v_new is the value with the **latest first credible effective witness** that is supported by ≥ 1 established group or an authority;
   - an older value v_old is **historical** if all its credible witnesses with `t_eff > first_eff(v_new)` come from groups whose freshness says they lag (lag p90 > the gap). Its interval is closed with `to ∈ (last_eff(v_old), first_witness(v_new)]` and `bound_basis = INFERRED_TRANSITION`;
   - if fresh, established groups keep witnessing v_old after v_new appears, both values become `disputed` for the overlapping window.
4. **Retractions** (coverage-proof, 30_F2 D6) multiply the retracting group's support for v_old after the retraction's witness time by `(1 − exactness_g)`. They never add support to another value. A retraction never emits `NO_VALUE` (INV-F1-c).
5. **Back-dated corrections** (vendor `record_version`) are new transaction-time inputs with earlier `STATED` intervals. They re-evaluate the slot at their commit, and as-of reads before that commit are unchanged (29_F1 D7.3).
6. **Currency at read time.** For open-ended current statements, `P_now = P × exp(−λ_p · max(0, now − held_through))`. `held_through` is the latest effective witness day of the statement's credible groups, from the **daily freshness sidecar** (§4.7). `λ_p` comes from CT-F4-1, for example headquarters 0.1/yr, chief executive 0.15/yr, employee count 1/yr, opening hours 0.5/yr, place operating status 0.3/yr (PROPOSED; F6 measures from observed transition rates).
   - F5 evaluates `P_now ≥ τ_p` for "yes" and returns `unknown(reason = stale)` otherwise.
   - Passing time and re-witnesses write no statement versions and bump no `rev`.
7. **Re-witness triggers.** An evidence-only append re-evaluates its slot only if the slot is contested (≥ 2 candidates with P ≥ 0.25) or in an open transition window. Otherwise it updates only the next sidecar build (≈ 5% of appends trigger).

**Evidence class:** E4 (F5: CEF and lag; F3: staleness causes 11–34% of conflicts by domain; F12: preferred = "most current", historical values with intervals), E2 via 22_D2 (date confidence), E5.
**Options considered:**
- (a) latest witness wins ("most recent data", Data Commons v1's choice, F12);
- (b) valid time from crawl time;
- (c) a lag-adjusted witness timeline, inferred bounds and read-time currency (chosen);
- (d) a full HMM lifespan inference online.

**Why not the others:**
- (a) lets one fresh but wrong page flip a fact, and treats stale sources as contradicting.
- (b) invents history and is forbidden (INV-F1-e).
- (d) is quadratic in sources and time points (F5) and opaque to explain.

**Invariant:** **INV-F4-d** (inferred bounds only); INV-7; INV-F1-e; INV-13.
**Failure mode:** **A lagging but popular source holds back a real change.** A directory shows the old address for months. *Mitigation:* its lag p90 marks its post-transition witnesses as stale; the first-party site's fresh witness establishes v_new; the explanation shows `transition` with the window. **Converse failure:** a fresh but wrong single source flips a fact. *Mitigation:* v_new needs an established group or an authority, plus the margin and hysteresis of D6.
**Implication for the spec:**
- F5 implements the currency function and reads the sidecar (CF-F4-2).
- F1 gains `bound_basis = INFERRED_TRANSITION` and the sidecar.
- C2 receives re-verification demand (D12).

**Outline delta:** RESOLVES OQ-F1-2 (retractions and disputes on `single_at_valid_time`); CONFIRMS DI-087, DI-100.

### D6 — Status, rank, probability, thresholds, hysteresis, precision back-off, fragility and public rendering

**Decision.**
1. **Calibration.** Raw policy scores are mapped to probabilities per predicate family by `calibrator@v`, a Platt map with two scalars (B15), fitted on F6 audit labels. The probability is **exposed only for slices with ≥ 500 audited labels and expected calibration error ≤ 0.05**; otherwise `truth_probability = null` and only the status and the confidence bucket are exposed (F7 shows calibration is achievable; F11 shows raw scores are not probabilities).
2. **Thresholds.**
   - `τ_p = r_p/(1 + r_p)`, where r_p is the cost of a false accepted fact over a missing one: default 4 (τ = 0.8); person predicates 9 (0.9); low-stakes descriptive predicates 1.5 (0.6) (PROPOSED).
   - **accepted:** `P ≥ τ_p`, a margin ≥ 0.15 over the runner-up, and ≥ 1 active, displayable, unsuppressed support (30_F2 `q_candidate` 1 hedge).
   - **disputed:** ≥ 2 values with P ≥ 0.25 and none accepted.
   - **unknown:** otherwise, including when the only supports are `agent_job`, unestablished or licence-limited.
   - **withdrawn:** no active support.
3. **Hysteresis and rate limits.** Accept at τ_p; demote below τ_p − 0.05. At most 3 status flips per slot per day, after which the slot holds its last status with `notes = flapping` and goes to review.
4. **Precision back-off.** Candidates form a refinement lattice: time precision (day → month → year), place containment (`located_in`), and numeric range containment.
   - The policy evaluates the finest level first.
   - If no finest value is accepted but their common coarsening reaches τ_p, the coarse value is accepted with `rule = backoff` and the fine values are `disputed`.
   - A coarse claim supports a fine candidate only as consistency: it adds no discriminating weight between fine alternatives. F3 notes that a finer value need not be wrong.
5. **Rank** (F12 semantics):
   - `preferred`: accepted and current (for multi-valued predicates, every accepted current value);
   - `normal`: accepted historical values with closed intervals, alternatives below acceptance, and per-source values;
   - `deprecated`: P ≤ 0.05 and contradicted by an authority or by ≥ 2 established independent groups. It is kept so that the value is not "re-added" as new and so that explanations can show it, and it is never returned by default.
6. **Fragility.** `fragile = true` if removing the single highest-contribution group would drop the status. **At read time, a fragile statement with any suppressed support (checked against `support_sources`) reads as `unknown(reason = support_removed)`** until F4 recomputes. Non-fragile statements keep their status, and their suppressed citations are dropped (29_F1 D10).
7. **Mapping to F5's algebra** (33_F5 D2): `yes` means accepted, best rank and `P_now ≥ τ_p`. Everything else is `unknown`, with reasons ∈ {disputed, below_threshold, stale, support_removed, quarantined}. `no` comes only from a scope-complete `NO_VALUE` or a contrary accepted value.
8. **Public rendering** (H5; CF-F4-1):
   - `compat` renders accepted preferred values. A disputed single-valued field renders its preferred value only if it **leans** (P ≥ 0.6 and margin ≥ 0.2); otherwise it is omitted. Unknown fields are omitted. This is consistent with Exa's "null when evidence does not support a field" (F2).
   - `extended` adds `disputes[{path, values[{value, confidence, citations}]}]` and `lastCorroborated` (sidecar, witness clock).
   - **Grounding confidence buckets** for KE-backed fields: `high` if accepted and `P_now ≥ 0.9`; `medium` if accepted below 0.9, or a leaning dispute; `low` otherwise.
   - Agent Monitors cells take `value` from the current-value projection, `citations` by D7's rule and `updatedAt` as the statement commit time.

**Evidence class:** E4 (F7, F11, F12), E2 (F2), E5 (cost-derived thresholds, as in 31_F3 D4).
**Options considered:**
- for disputes in `compat`: (a) render the preferred value (H5 D14 as written); (b) omit unless leaning (chosen); (c) always omit;
- for probability exposure: always, never, or only when calibrated (chosen).

**Why not the others:**
- (a) silently hands agents a coin flip in a closed schema with no dispute marker.
- (c) discards a clearly leaning value. For example, 0.75 against 0.2 on a person's location.
- Always exposing raw scores misleads (F11). Never exposing them wastes F7's demonstrated calibration.

**Invariant:** **INV-F4-e** (accepted needs a displayable, unsuppressed support; fragile plus suppressed reads unknown); **INV-F4-h** (hysteresis and a flip limit); INV-15; INV-4; INV-8 (disputes are disclosed in `extended`, never hidden).
**Failure mode:** **Calibration drift after a policy or trust activation**: "high" facts are wrong 20% of the time. *Mitigation:* F6's per-slice reliability diagram is a gate on every `calibrator@v`, `trust@v` and `policy@v` activation. A slice whose expected calibration error exceeds 0.05 falls back to `truth_probability = null` and buckets from status only (INV-8: disclosed in telemetry).
**Implication for the spec:** H5 adopts the rendering rule (CF-F4-1). F5 adopts the reasons and the fragile read rule (CF-F4-4).
**Outline delta:** REFINES 44_H5 D14 and 29_F1 D5 (dispute rendering); EXTENDS 33_F5 D2 (reasons; fragile).

### D7 — Explanations, citations and the Explain API (INV-5)

**Decision.**
1. **Every statement version names its inputs** (`policy@v`, `trust@v`, `dep@v`, `groups@g`, `calibrator@v`, cut ts) in `explanation_ref`. With F1's 365-day as-of horizon, re-derivation is always possible within it. Trust, dependence and policy versions are retained ≥ 365 days (< 1 TB).
2. **Materialise** the full record (§4.6) for contested slots, for every `authority_contradicted`, `quarantine` or `backoff` decision, and for prominent entities (an F6-defined list). That is ≈ 6 TB current plus 30 days of history. Everything else is re-derived by `Explain`, an F5 plan shape that runs the same pure function at the bound K. A CI property test asserts that materialised records equal their re-derivation (INV-F4-c).
3. **Citations.** By default up to 3:
   - one representative per **independent** group, in order of contribution;
   - the representative is the D3 cluster origin for copy clusters, otherwise the member with the highest `e · a_lcb`, then the latest witness;
   - only licence-displayable supports;
   - a copy is never cited where its origin is citable.

   The explanation counts the members it collapsed ("+41 copies"), so an agent sees **independent** support, not page counts.
4. **Opposing evidence is part of the record.** It lists the alternatives with their groups and the reason codes that disfavoured them (stale, dependent, unestablished, below threshold), as the survey's positive and negative explanations do (F8).

**Evidence class:** E4 (F8 explanation; F12 reasons for rank), E3 (F1 lineage), E5.
**Options considered:**
- (a) store only the decision;
- (b) materialise every explanation (≈ 3×10¹¹ × 300 B ≈ 90 TB, plus history);
- (c) materialise contested slots and re-derive the rest (chosen).

**Why not the others:**
- (a) breaks INV-5 for KE facts ("the truth-policy version" is required).
- (b) costs ≈ 15× more for records almost nobody reads, because uncontested slots have a one-line explanation.

**Invariant:** **INV-F4-c**; INV-5; INV-2.
**Failure mode:** **A re-derived explanation differs from the decision actually served**, because an input version was garbage-collected early. *Mitigation:* retention of trust, dependence, policy and calibrator versions is tied to the as-of horizon, and a lineage audit (≥ 99.9% of sampled facts fully resolve; INV-5's test) runs in K1.
**Implication for the spec:** CT-F4-6. H5 renders `extended` provenance from it. The review UI and F6 audits consume it.
**Outline delta:** EXTENDS DI-106 ("keep an explanation record (evidence + policy version)").

### D8 — Incremental computation: work items, slot state, the in-transaction rebuild, lane L10 and convergence

**Decision.**
1. **Work items** (CT-F4-10) are keyed on `H(slot_key, input version vector)` and deduplicated. Lanes, in priority order:
   - `structural` (synchronous, inside F3 transactions);
   - `online` (claim lifecycles, attaches, withdrawals);
   - `rewitness` (contested slots);
   - `backfill` (activation of a new trust, dependence or groups version);
   - `bulk` (D9).
2. **Evaluation transaction.** Read the slot inputs at snapshot ts_r: claims of the slot's mentions via `ke_claims_by_entity`, memberships, redirects and slot state. Evaluate. Commit the statements, slot state and explanation at one ts_c, **conditional on the slot's input versions** (OCC), and retry on conflict. Group commit runs per entity bucket (≤ 100 ms or ≤ 5,000 slots). This is 29_F1 D1's one-snapshot rule.
3. **In-transaction rebuild for F3 structural operations** (answers OQ-F3-1):
   - **merge:** survivor slot state ∪ loser slot state, per slot, deduplicating by `group_id` (a host that wrote about both keeps one vote), then evaluate. The cost is O(Σ slots × groups ≤ 256). For a hub with 10³ attribute slots that is ≤ 2.6×10⁵ group merges, ≈ 0.3 s of CPU, inside F3's structural p99 of 60 min;
   - **split:** re-read the claims of the moved signatures' mentions and rebuild both sides' affected slots;
   - **inbound relations** on other entities are not rebuilt in the transaction. They are canonicalised by the redirect closure at read (F5, H5) and at their next evaluation (F3 D6.5).
4. **Lane L10: input committed → statement committed.** The start event is the `t_ke_commit` of an assertion set, membership decision or withdrawal that changes some slot's inputs. The end event is the `t_ke_commit` of the statement version, or of the no-op decision, reflecting it. PROPOSED: p50 ≤ 5 s, p99 ≤ 60 s for the online lane. Structural changes follow F3's L9. So "a fact that changes on the web reaches it in minutes" is L8 + L10 + L6 ≈ 10–30 min p99 + 60 s + 30 s (30_F2 L8; 14_B3 L6).
5. **Activation of a new trust, dependence or groups version** (backfill lane).
   - For each changed key with |Δ logit a_lcb| > ε = 0.05, scan its claims bucket-locally. `ke_claims` is clustered by `source_key` (29_F1 D8), so "all claims of source s" is local.
   - Collect their slots, and re-evaluate only slots whose stored `margin` < the largest score shift the change can cause in that slot (`Σ_g I_g |Δ ln(A*/(1−A*))|` over the changed groups).
   - The rest keep their statements, which still name the old version. The explanations stay honest, and the next full base recomputes everything.
6. **Convergence.** Given the same inputs at a cut and the same five versions, the output is identical (INV-F4-b). Between activations the live state mixes statements computed under adjacent versions, each labelled. At every base promotion (D9) all slots are recomputed under one version. Schedule independence (REQ-A6-13) therefore holds for effects and at promotion, which is the same scope F3 adopted (CF-F3-3) and the posting's "eventually consistent by design … converges to the same state" (F1).

**Evidence class:** E4 (F7 MapReduce stages; F10 the streaming gap; F11 batch-only code), E3 (F1), E5 (rates §1).
**Options considered:**
- (a) a nightly full batch only;
- (b) online incremental EM (trust and truth updated together per event);
- (c) online evaluation against fixed trust versions, with batch re-estimation and margin-filtered backfill (chosen).

**Why not the others:**
- (a) misses "minutes" (R3) and recomputes 2×10¹¹ slots to absorb 7×10⁴/s.
- (b) is order-dependent and can oscillate (a trust change re-flips a slot, which changes trust …). It also cannot name one trust version in an explanation.

**Invariant:** INV-F4-b; INV-11 (one snapshot per evaluation); INV-13; INV-16; INV-12 (activations).
**Failure mode:** **A backfill storm after a large trust change** (a major vendor's accuracy drops). Its 10⁹ claims touch 10⁸ slots. *Mitigation:* the margin filter (typically ≤ 5% of touched slots re-evaluate); the backfill lane is rate-limited beneath the online lane; L10's online p99 is alarmed separately; activation is staged by predicate family.
**Implication for the spec:** CT-F4-5, CT-F4-10. Lane L10 goes to the lane registry (coordinator). F3 calls the rebuild API.
**Outline delta:** RESOLVES OQ-F3-1; EXTENDS 14_B3 D8 (truth recomputation as a KE transaction class).

### D9 — Bulk recompute, policy and trust changes: staged bases, the reconcile set, diff gates and FC-2 pacing

**Decision.**
1. **Full re-evaluation at cut c** runs for every `policy@v` change, monthly for hygiene, and after a dataset onboarding (30_F2 D10). Statement rows are written **staged** under `load_id` (33_F5 D11).
2. **Reconcile set** (answers OQ-F5-2): the slots whose inputs changed in (c, now] (from the KE commit log). They are re-evaluated under the new versions in catch-up rounds until the residual set is ≤ 10⁴ slots. The `activate(load_id)` transaction carries the residual. Reads at t < ts_b see the old statements, reads at t ≥ ts_b see the new ones, and no slot is mixed.
3. **Diff gate.** The run reports changed accepted values, status flips, newly disputed slots and entities revised, per type and predicate family.
   - If **> 0.1% of accepted statements change** (`truth_rerun_review_fraction`), or any prominent entity's preferred value changes, a stratified sample of the diff is reviewed before promotion.
   - F6's frozen-cut comparison (DI-153) must also pass: no per-slice precision loss beyond the floor and no calibration regression.
4. **FC-2 pacing.** Revisions caused by a promotion go through FC-2's `render_version` backfill lane at ≤ 1× the normal revision rate (≈ 347/s) on top of live traffic, so L7 for live updates is unaffected. At ρ = 0.1% that drains in ≈ 3.3 days (§1).

**Evidence class:** E5 (composition of 14_B3 D8 step 5, 33_F5 D11, 31_F3 D9).
**Options considered:**
- (a) apply policy changes incrementally on touch;
- (b) staged base plus reconcile plus gates (chosen);
- (c) a big-bang rewrite through the live MVCC path.

**Why not the others:**
- (a) leaves the KE under mixed policies indefinitely and makes F6 attribution impossible (the same argument as 31_F3 D9).
- (c) pushes ≈ 10⁹ statement versions through a ≈ 5×10⁴/s MVCC budget (≈ 5.6 h at full rate), stalling `t_safe` for every plan (33_F5 §7.7).

**Invariant:** INV-3, INV-12, INV-F4-b.
**Failure mode:** **A policy release mass-flips one predicate.** A tolerance bug makes 30% of `employee_count` statements disputed. *Detect:* the diff gate's per-family dispute delta. *Recover:* reject the base; the current base stays (INV-3).
**Implication for the spec:** F5 implements staged visibility. F6 owns the gates. FC-2 owns the backfill lane.
**Outline delta:** RESOLVES OQ-F5-2.

### D10 — Lower-trust and special source classes

**Decision.**
1. **`agent_job` write-back (HD-8, C3)** is a **re-reading of the cited pages, not a new source.**
   - Its group is the union of the groups of the pages it cites (declared lineage, D2).
   - It can raise those groups' effective extraction confidence. Two readers agreeing on a span is reading evidence, as correlated extractors are (F7). It can never add a vote.
   - A claim whose citations do not resolve to KE observations stays `unknown`, whatever the job's confidence.
   - Tenant-scope job claims never support shared statements (29_F1 D10).
   - This keeps the Websets ↔ KE flywheel from turning one page into "two sources".
2. **Structured-markup self-assertion** (answers OQ-F2-4) is `first_party` for **self-description predicates** (name, website, logo, contact point for organisations, headquarters as stated) only when the host is the entity's **primary** domain in F3's profile and D2's visible-consistency flag is true. Otherwise it is an ordinary `crawl` claim, and invisible markup lowers its extraction confidence by a policy factor (cloaking risk, 22_D2). Self-description is biased for promotional predicates (revenue, employee counts, awards), which are never `first_party`.
3. **Host-template claims** are already one per host (30_F2 D3). Their re-witnesses are sampled to ≤ 1 per host per day, so recency is host-level.
4. **Evidence-only re-witnesses** update the freshness sidecar only, unless the slot is contested (D5.7).
5. **Licence-limited supports** (`display_value = false`) may contribute internally. An accepted public statement needs ≥ 1 displayable support, and citations exclude non-displayable supports (30_F2 D9 hedge; INV-F4-e).
6. **Derived statements** are excluded from every evidence set by `source_class` (REQ-F1-11).
7. **`user_fetch` observations** admitted to the shared head (14_B3 D7) are ordinary page witnesses of their host.
8. **`live_feed` state** (view b) is not knowledge (29_F1 §5). It never enters fusion.

**Evidence class:** E4 (F7 correlated extractors), E2 (22_D2 visibility rule; 30_F2), E5.
**Options considered for write-back:**
- (a) a separate low-trust source class that votes;
- (b) a re-reading of the cited sources (chosen);
- (c) ignore write-back.

**Why not the others:**
- (a) double-counts: the job read the same pages already in the KE, and its "verification" is correlated with them.
- (c) wastes a strong reading signal on exactly the facts customers care about.

**Invariant:** INV-F4-a (no independent vote from write-back or derived statements); INV-10; INV-F2-d (licence).
**Failure mode:** **Write-back cites a page the KE never ingested** (fetched live by the job). *Mitigation:* the cited observation enters the KE through C6 write-back when it is public and admissible (14_B3 D7). Until then the claim is unknown.
**Implication for the spec:** I3/I4 write-back carries citation `obs_id`s. F2 maps the `first_party` class.
**Outline delta:** EXTENDS HD-8 (a trust rule with a mechanism); RESOLVES OQ-F2-4.

### D11 — Adversarial robustness and removal interplay

**Decision.**
1. **Manipulation defences, in order:** structural grouping (D2 i); the breadth cap and burst quarantine (D2 iii, 4); authority scopes (D4); the established-group requirement for transitions (D5.3); fragility (D6.6); and review of `authority_contradicted` and quarantined slots.
2. **Authority is scoped, never global.** A registry is `authority_first` only for its declared predicates. Outside them it is an ordinary high-trust source, so "4 accurate falsifiers" (F4) cannot extend an authority's reach.
3. **Removal.** Read-time hiding through `support_sources` is first and is the authority (INV-4; 29_F1 D10). F4 then recomputes from the withdrawn claims at online priority, so the fragile window closes within L10.
   - A vendor's licence term end or revocation is a source-scoped suppression: its statements are recomputed from the remaining sources, as in 30_F2 §7 step 6.
   - Erasure of an entity hides the entity, and F4 does not run for suppressed entities.
4. **Prompt-injected pages** are a source of claims like any other: grounding limits what they can make us record (30_F2 D11), and D2/D3 limit how much they count.

**Evidence class:** E4 (F4 falsifiers), E5.
**Options considered:**
- (a) rely on trust alone;
- (b) layered defences (chosen);
- (c) an allow-list of sources.

**Why not the others:**
- (a) fails against fresh hosts with no history.
- (c) kills the long tail, where 20.74% of claims live (F9).

**Invariant:** INV-4, INV-F4-e, INV-F4-g.
**Failure mode:** **A slow campaign ages its hosts past the 30-day "established" bar.** *Mitigation:* "established" also needs ≥ 50 *contestable* claims on which the host proved accurate. Layer (ii) catches campaign hosts that share rare false values. F6's adversarial audit slice tracks planted-fact recall.
**Implication for the spec:** K3 owns removal. F2's burst alarm feeds quarantine. F6 owns the adversarial slice.
**Outline delta:** EXTENDS 30_F2 D11 (the source-trust half of the coordinated-campaign defence).

### D12 — Telemetry, evaluation hooks, anomaly feedback and re-verification demand

**Decision.**
1. **CT-F4-8 telemetry** per (type, predicate family, `policy@v`, source class, region):
   - contested, disputed, unknown and withdrawn rates;
   - flip rate;
   - calibration bins against audits;
   - trust drift per key;
   - breadth-cap and quarantine hits;
   - layer-(ii) dependence counts;
   - fragile share;
   - fact-age distribution (`now − held_through`) for accepted current statements;
   - L10 histograms;
   - re-run diff statistics.

   These are the posting's "per-source coverage and correctness metrics" (F1).
2. **Audit hooks.** A stratified sampler, run by F6, draws contested slots, single-group accepted slots and authority-contradicted slots. Labels feed the trust anchors (D3) and calibrators (D6).
3. **Anomaly signals** (CT-F4-9), hints only:
   - **`SplitHint`**: one entity's single-valued slots show ≥ 2 value clusters whose supports partition by mention subsets (two people merged). It goes to F3's work-item trigger and review queue, and F3 decides on its own profiles, so its one-way dependence holds (31_F3 D1.5).
   - **`MappingHint`**: one source shows a conflict rate above 3× its family median on one predicate across many entities. It goes to F2's mapping quarantine. These are the "red flags" for instance and schema mapping that finding F3 quotes.
   - **Cross-slot checks** (birth before death, founded before the first funding round) lower probability by a declared rule and emit hints.
4. **Re-verification demand** (CT-C2-03, reason `ke_source_staleness`). When `P_now` of an accepted statement on a high-value entity is projected to cross τ_p within 30 days, request a recrawl of the slot's highest-`a_lcb` page source (first-party preferred). Requests are capped at 10⁷ per day and deduplicated per URL per week. Conflicting fresh evidence on a prominent slot raises reason `ke_conflict`.

**Evidence class:** E4 (F3 red flags; F10 evaluation), E3 (F1), E5.
**Options considered:**
- (a) metrics only;
- (b) metrics plus closed-loop hints and recrawl demand (chosen).

**Why not (a):** freshness of facts is ultimately a scheduling problem (C2), and many conflicts are ER or mapping bugs that only F3 or F2 can fix.
**Invariant:** INV-8 (fail loud); INV-6 (recrawl demand is charged to `ke_construction` in C2's `recrawl_request` class).
**Failure mode:** **A recrawl feedback loop.** Stale facts trigger recrawls of a site that blocks us, the facts stay stale, and the requests repeat. *Mitigation:* C2's per-class ceiling and `REJECTED{robots}`; per-URL weekly dedup; after 3 rejections the slot is marked `unverifiable_source` and decays naturally.
**Implication for the spec:** F6 consumes CT-F4-8. F3 and F2 consume CT-F4-9. C2 admits CT-C2-03 requests from F4.
**Outline delta:** EXTENDS 16_C2 R8 (F-stream recrawl requests) and DI-153.

---

## 7. Worked example (fictional "Juniper Coffee", the DI-108 place walkthrough; extends 29_F1 §5)

1. **Inputs.** Entity `place/Jx…` (one café branch). Its slot `opening_hours` has claims from:
   - the café's own site (wrapper, e = 0.97; first-party; lag p50 3 d);
   - three directory sites that all copy one listing vendor (D3 near-duplicate cluster: one group, origin = the vendor's listing page);
   - a vendor delivery (declared lineage: the same listing vendor, so the same group);
   - a food blog (LLM claim, e = 0.9; unestablished).
2. **Grouping.** Six claims become **three groups**: G1 first-party, G2 the vendor plus its three copies, G3 the blog.
3. **Change.** The site starts stating new hours on 2026-10-01 (stated in a markup `validFrom`, so `bound_basis = STATED`). G2 still shows the old hours with lag p90 ≈ 60 d. G3 shows the new hours.
4. **Decision.**
   - `temporal_state`: v_new has a first credible witness from G1 (established), so v_old is closed at `to = 2026-10-01` (STATED). G2's post-change witnesses are lag-explained.
   - Votes in the post-transition window: G1 and G3 (G3 capped as unestablished) against G2 (stale-discounted).
   - Calibrated P(v_new) = 0.91, accepted (τ = 0.8), margin 0.6, fragile = true (G1 decides).
5. **Holiday exception.** A December exception on the site is mis-extracted as permanent hours (DI-108's misextraction). It is a different `value_key`, has one group (G1) and contradicts G1's own regular-hours claim on the same assertion scope. F2's extraction confidence for that template drops on audit, and the slot shows a dispute between G1's two readings. `MappingHint` goes to F2. Status: the regular hours stay preferred because the exception claim's e < 0.5.
6. **Removal.** The café site is taken down by its owner (suppression on the host). At read time, `support_sources` matches and the statement is fragile, so it reads `unknown(support_removed)`. F4 recomputes: only G2 (stale) and G3 (unestablished) remain, so the status is unknown. `extended` shows both values. A recrawl request goes to the vendor's listing page.
7. **Late vendor correction.** The vendor delivers corrected hours with `valid_from = 2026-10-01`. G2 now agrees with G3, and P = 0.82. Accepted, not fragile (two groups). As-of reads at `T_tx` before the delivery are unchanged (29_F1 D7).

---

## 8. Trade-offs and alternatives

### 8.1 Truth-discovery methods compared by mechanism

| Method | Mechanism | Copies | Multi-valued | Time | Small sources | Explainable | Incremental | Verdict |
|---|---|---|---|---|---|---|---|---|
| Majority vote | count per value | inflated by copies (F3: .864 on Flight) | no | no | equal weight | trivially | yes | v0 baseline only |
| Sums / Investment (Pasternack–Roth; OSS F11) | hub-authority iteration | no | no | no | no | weak (max-normalised) | no (whole graph, 20 rounds) | comparison arm |
| TruthFinder | iterative trust with value implication | no | partial | no | no | weak | no | comparison arm |
| ACCU / POPACCU (F7) | Bayesian accuracy vote; empirical false values | POPACCU somewhat robust | single-truth assumption | no | no | yes | batch MapReduce | **base of `accu_vote`** |
| DEPEN / ACCUCOPY (F4) | shared false values → dependence discount | yes, but false positives on numeric values (F3) | no | no | no | yes | batch, O(s² log s) per object | **layer (ii), bounded** |
| LIFESPAN (F5) | HMM copying + CEF | yes, dynamic | no | yes | no | moderate | no (quadratic) | **measures only (lag, CEF)** |
| LTM (F8) | two-sided Bayesian, Gibbs | no | yes | no | priors | moderate | incremental variant | **base of `multi_truth`** |
| CATD (F9) | variance confidence intervals | no | no | no | yes | yes | batch | **lower-bound weighting** |
| KBT (F6) | multi-layer (extractor × source), split/merge | open problem at scale | no | no | back-off | yes | batch | **hierarchy and the e × A separation** |

### 8.2 Architectures compared

| Architecture | Online freshness | Determinism | Explainability | Cost | Verdict |
|---|---|---|---|---|---|
| Global batch fusion nightly (the OSS/KV shape) | hours to a day | high per run | per run | low | the batch half only |
| Per-event online EM | seconds | order-dependent | cannot name a trust version | low | rejected (D8) |
| **Online evaluation on versioned trust + weekly batch EM + staged bases** | seconds (L10) | pure function per version | full | ≈ $21k/month | **chosen** |
| Human curation with ranks (the Wikidata community) | days | n/a | reasons per statement | human-bound | F12's semantics adopted; the process not |

### 8.3 How Exa appears to do it (comparison only; Q-14)

- **DISCLOSED in role text** (E3; KE–DI postings `publishedAt` 2026-06-14 and 2026-11-09; F1): "truth discovery that weighs source reliability, recency and corroboration to reconcile conflicting claims"; "how trust is assigned" as a foundational decision; "eventually consistent by design"; "per-source coverage and correctness metrics". Truth discovery is listed as a bonus skill.
- **DOCUMENTED** (E2; Agent docs as of 2026-11-30; F2): `null` when evidence does not support a field; built-in citations and confidence on grounding; "cannot_verify" kept distinct from "absent" in a documented example.
- **UNKNOWN:** the fusion algorithm; whether copies are detected and how; where trust is stored; batch versus streaming; whether entity payloads expose disputes. Exa's public `entities[].properties` show no dispute or confidence field (11_B1 D13).

---

## 9. Failure modes and drills

| Drill | Inject | Detect | Recover | Invariant kept |
|---|---|---|---|---|
| F4-F1 Syndicated copies (K-F6) | one wire story with a wrong figure on 500 hosts | D3 cluster → one group; explanation shows "+499 copies" | none needed; if D3 misses the cluster (paraphrase), layer (ii) and the breadth cap bound it | INV-F4-a |
| F4-F2 Coordinated campaign | 1,000 fresh hosts assert "X acquired Y" | F2 burst alarm; breadth-cap hits | quarantine; review; host trust stays unestablished | INV-F4-g |
| F4-F3 Copy-detector false positives | two registries share many rare true values | layer-(ii) A/B accuracy slice | only false shared values raise dependence; I ≥ 0.2 floor; gate deactivates `dep@v` | INV-F4-b |
| F4-F4 Trust feedback loop | an aggregator's stale values entrench | trust drift without audit support | from-scratch weekly EM; audit anchors; lag discount | INV-F4-f |
| F4-F5 Stale popular source | directories lag a move by months | transition with stale witnesses; fact-age alarm | lag-adjusted effective times (D5) | INV-F4-d |
| F4-F6 Fresh wrong single source | one page claims a new CEO | v_new lacks an established group | stays disputed or unknown until corroborated | INV-F4-h |
| F4-F7 Trust activation storm | a big vendor's accuracy drops | backfill queue depth; L10 online p99 | margin filter; rate-limited backfill; staged by family | INV-F4-b |
| F4-F8 Policy release mass-flip | tolerance bug on `employee_count` | diff-gate per-family delta | reject the base (INV-3) | INV-3 |
| F4-F9 False merge surfaces as conflict | two people's employers on one id | `SplitHint` (bimodal slots partitioned by mentions) | F3 decides the split; F4 rebuilds in the transaction | INV-9 (F3) |
| F4-F10 Vendor unit error | revenue in thousands | `MappingHint`; the source's accuracy on the predicate collapses | F2 quarantines the mapping; withdraw by `mapping@v`; recompute | INV-5 |
| F4-F11 Source removal on a fragile fact | host takedown | deny-set match ∩ fragile | read as unknown; recompute within L10 | INV-4, INV-F4-e |
| F4-F12 Flapping slot | two sources alternate daily | flip counter > 3/day | hold status; review | INV-F4-h |
| F4-F13 Calibration drift | new extractor version inflates e | reliability diagram on audits | fall back to null probability for the slice; refit the calibrator | INV-8 |
| F4-F14 Hub slot | 10⁵ news claims about one company's headquarters | group cap 256 hit | top groups by weight; tail summarised as counts in the explanation | bounded cost |
| F4-F15 Future-dated `t_pub` | a page claims tomorrow's date | `t_pub > t_fetch` | clamp to `t_fetch` (D5.1) | INV-7 |
| F4-F16 Write-back echo | a Webset re-asserts a KE fact as `agent_job` | write-back claim in a cited group | no vote added (D10) | INV-F4-a |

---

## 10. Evolution: v0 → design point → 10×

- **v0 (X4 S1 "entities", single host).**
  - Policies: `authority_first`, `accu_vote` with **fixed class priors** (no EM), `per_source`, and the D5 transition rule. Structural groups are limited to same `source_key`, host-template, the D3 exact cluster and the registrable domain.
  - Every explanation is materialised.
  - The OSS library (F11) runs offline as a comparison arm in F6.
  - v0 measures the contested share, disputed share, flip rate, lag distributions and calibration (REQ-F4-31).
- **Design point (C0).** Anchored weekly EM with hierarchical back-off; the breadth cap; `numeric` and `multi_truth`; calibrated probabilities where slices qualify; the in-transaction rebuild; staged bases; anomaly hints; re-verification demand. Layer (ii) dependence ships behind a gate at C1, once audit labels exist to validate it.
- **C2/C3.** As-of explanations (RM-KA); Agent Monitors confidence; `series_facet` for web-traffic-style series; tenant overlays and HD-8 write-back at C3.
- **At 10× sources or claims:** more trust keys (linear growth, still GB-scale); the dependence candidate cap binds (more pairs fall back to the breadth cap); bigger EM shuffles (≈ 200 TB a stage).
- **Deliberately unchanged:** the pure-function evaluation, slots and groups as the units, three distinct confidences, and inferred bounds rather than dates.
- **Deliberately not built:** a learned trust model (HD-9), online EM, all-pairs copy detection, and LLM adjudication of disputes at C0 (disputes are surfaced, not guessed).

---

## 11. Invariants upheld and proposed

| INV | How F4 upholds it |
|---|---|
| INV-2 | statement versions are pure functions keyed by the input digest and five artifact versions |
| INV-3 | trust, dependence, groups and policy versions and bases become visible only by gated activation or promotion |
| INV-4 | fragile plus suppressed reads unknown; non-fragile drops suppressed citations; recompute after withdrawal |
| INV-5 | explanation records; `explanation_ref` names every input version; independent-group citations |
| INV-7 | witness clock rules; effective time names the lag; currency uses the sidecar's witness-day clock |
| INV-8 | disputes disclosed in `extended`; uncalibrated slices expose null, not a fake number |
| INV-9 | relation values canonicalised to effective ids; merges rebuilt in F3's transaction |
| INV-10 | tenant-scope claims never support shared statements |
| INV-11 | one snapshot per evaluation; one `ts_c` per commit |
| INV-12 | fenced, forward-only activation of every versioned artifact |
| INV-13 | statement versions per key in `ts` order; OCC on slot inputs |
| INV-15 | omissions count only from scope-complete sources; disputes and staleness are unknown to filters |
| INV-16 | work items idempotent on `H(slot_key, input versions)`; no-op evaluations write nothing |
| **INV-F4-a…h** (proposed) | a: copies are one witness, and write-back and derived claims add no vote · b: truth is a pure function of declared inputs and versions, and no-ops write nothing · c: every statement names its explanation inputs, and a materialised explanation equals its re-derivation · d: F4-inferred valid-time bounds are before/after bounds anchored to witness times, with basis recorded, never precise dates · e: an accepted public statement has ≥ 1 active, displayable, unsuppressed support, and a fragile statement with a suppressed support reads unknown · f: uncontested claims never update source trust · g: unestablished sources' combined contribution per value is capped · h: status changes need margin and are rate-limited per slot |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (KE–DI posting, 2026-06-14 / 2026-11-09; F1): truth discovery "weighs source reliability, recency and corroboration"; the graph is "eventually consistent by design"; "per-source coverage and correctness metrics".
> - **DOCUMENTED** (Agent docs, as of 2026-11-30; F2): `null` when evidence does not support a field; built-in citations and confidence; "cannot_verify" ≠ "absent".
> - **UNKNOWN:** the algorithm, copy handling and trust store.

---

## Open questions

**Returned as `q_candidates`:**
1. **HD-9 and G1 B15 boundary for trust estimation.** Are per-source accuracy estimates fitted by EM (≈ 10⁸ Beta posteriors over trust keys), per-pair copy probabilities and per-family Platt calibrators "configuration tuning" under B15? B15 speaks of "a handful of scalar parameters".
   - *Hedge used here:* yes. They are derived statistics of our own data, comparable to D3's TrustRank; no model weights change.
   - *Fallback:* anchored counting only. Trust comes from agreement with audit labels and authorities, with no EM iteration. That costs some accuracy on unlabelled sources (F3: trust accuracy fixes up to half the errors).
   - This is the same family as 31_F3 `q_candidate` 1 and 30_F2 `q_candidate` 2.
2. **Dispute rendering in `compat`.** Omit a disputed single-valued property unless it leans (P ≥ 0.6, margin ≥ 0.2), rather than rendering the preferred value as 44_H5 D14 and 29_F1 D5 say. *Recommendation:* adopt (D6; CF-F4-1), consistent with Exa's documented null-over-guess (F2). The alternative keeps H5 as written and accepts a known share of coin-flip values in closed payloads.
3. **(Coordinator)**
   - Adopt CT-F4-3 structural copy groups as F3's independence unit for the merge-breadth rule (CF-F4-3).
   - Add lane L10 after L8 and L9.
   - Adopt the freshness sidecar and `bound_basis = INFERRED_TRANSITION` as refinements of 29_F1 (CF-F4-2).
   - Fold the B2 rows (CF-F4-5).

**For plane rows (not §Q):**
- **OQ-F4-1 (F6, K1):** the audit sampler design (strata, sizes), calibration slice minimums (≥ 500 labels, ECE ≤ 0.05 PROPOSED), the gates for `trust@v`, `dep@v`, `policy@v` and `calibrator@v`, the adversarial planted-fact slice, and the layer-(ii) A/B.
- **OQ-F4-2 (F1):** add `fragile`, `margin`, `decision_rule`, `bound_basis = INFERRED_TRANSITION` and the sidecar to CT-F1-5. The registry `truth policy` references CT-F4-1, with `λ_p` and the tolerance lattice.
- **OQ-F4-3 (F2):** extract an `attributed_to` qualifier ("according to X") for declared lineage. Map the `first_party` class (primary domain plus visible-consistent). Emit the cross-host burst alarm to F4 as a quarantine trigger.
- **OQ-F4-4 (F3):** consume CT-F4-3 in the breadth rule, consume CT-F4-9 `SplitHint`s as triggers, and confirm that the in-transaction rebuild API (CT-F4-5) fits the 2PC participant model.
- **OQ-F4-5 (F5):** implement currency at read (`P_now`), unknown reasons, the fragile read rule, the sidecar read at t, and `Explain` as a plan shape. Staged statement loads with the reconcile set (D9).
- **OQ-F4-6 (H5, B1):** the `extended` shapes `disputes[]` and `lastCorroborated`, and the grounding-bucket mapping for KE-backed fields.
- **OQ-F4-7 (C2):** admit `ke_source_staleness` and `ke_conflict` reasons in the `recrawl_request` class, with a ≤ 10⁷/day ceiling.
- **OQ-F4-8 (I3, I4):** write-back claims must carry citation `obs_id`s. Webset item verdicts map to F5 unknown reasons.
- **OQ-F4-9 (B2):** fold the twelve proposed rows. KE construction gains ≈ 3 CPU nodes and the weekly batch lines.

## Spec requirements emitted

1. **REQ-F4-01 (MUST)** Truth is computed per slot `(effective entity, predicate@v, separator key)` over provenance groups. A group contributes at most one vote per value. *Acceptance:* a fixture with 500 copies of one page yields one group in the explanation.
2. **REQ-F4-02 (MUST)** Every statement version is a pure function of its slot inputs at one snapshot plus `policy@v`, `trust@v`, `dep@v`, `groups@g` and `calibrator@v`. A re-evaluation with an unchanged input digest writes nothing. *Acceptance:* a replay of a day's work items produces byte-identical statements and zero new versions.
3. **REQ-F4-03 (MUST)** Structural copy groups cover the same `source_key`, host-template keys, D3 near-duplicate clusters (keyed by origin), host family and declared lineage. They are computed without reading truth outputs. *Acceptance:* a dependency lint shows CT-F4-3 builds read no CT-F1-5 or CT-F4-2 data.
4. **REQ-F4-04 (SHOULD, C1)** A statistical dependence layer runs on publisher pairs with ≥ 50 shared contestable slots, counting only exact, non-trivial shared values, and is applied as a bounded discount (I ≥ 0.2). It uses the previous cycle's truth and trust. *Acceptance:* the numeric-similarity fixture raises no dependence; the shared-rare-false fixture does.
5. **REQ-F4-05 (MUST)** The combined contribution of unestablished groups to one value is capped at κ × the median established-group contribution for the predicate family. *Acceptance:* 1,000 fresh-host claims never exceed one median group's weight.
6. **REQ-F4-06 (MUST)** Source trust uses hierarchical keys with back-off at < 5 contestable claims. Fusion uses the 10% lower bound of a Beta posterior. *Acceptance:* a source with 2 correct claims carries less weight than one with 2,000 claims at 95% accuracy.
7. **REQ-F4-07 (MUST)** Only claims in contestable slots (≥ 2 independent groups, or an authority or audit label) update trust statistics. *Acceptance:* a source that is the only voice on 10⁶ slots keeps its prior.
8. **REQ-F4-08 (MUST)** Extraction confidence and source accuracy are separate factors combined as `A* = e·a_lcb + (1−e)·q`. Extraction failures do not lower source trust. *Acceptance:* a schema review; a fixture where an extractor bug lowers e but leaves `a_lcb` unchanged.
9. **REQ-F4-09 (MUST)** Trust versions are produced by a weekly anchored batch EM (≤ 5 rounds) plus gated daily deltas, and activate by fenced CAS. *Acceptance:* an activation without F6 gate approval is refused.
10. **REQ-F4-10 (MUST)** Each predicate family binds one policy kind from CT-F4-1 (`accu_vote`, `multi_truth`, `temporal_state`, `numeric`, `authority_first`, `per_source`, `series_facet`, `derived`). *Acceptance:* registry activation refuses a predicate without a policy; a rating predicate is never disputed across sources.
11. **REQ-F4-11 (MUST)** `multi_truth` counts an omission as evidence only from a source that is scope-complete for the predicate on that entity. *Acceptance:* the "no funding" fixture stays unknown (with REQ-F1-03).
12. **REQ-F4-12 (MUST)** `series_facet` never splices two sources into one series and keeps the alternative facets queryable. *Acceptance:* a two-vendor series fixture returns one preferred facet plus alternatives.
13. **REQ-F4-13 (MUST)** Temporal decisions use effective witness times (witness minus the source's lag p50), require an established group or an authority for a new value, and close old intervals only with before/after bounds and `bound_basis`. *Acceptance:* the relocation fixture closes the interval with `INFERRED_TRANSITION` and no exact date.
14. **REQ-F4-14 (MUST)** `t_pub` is a witness time only at D2 confidence ≥ medium and only if ≤ `t_fetch`. *Acceptance:* the future-date fixture clamps to `t_fetch`.
15. **REQ-F4-15 (MUST)** Currency is computed at read as `P × exp(−λ_p · (now − held_through))` from a daily freshness sidecar. Re-witnesses and elapsed time write no statement versions and bump no `rev`. *Acceptance:* a 30-day re-crawl series of an unchanged page yields zero statement versions; F5 returns `unknown(stale)` once `P_now < τ_p`.
16. **REQ-F4-16 (MUST)** Status thresholds are `τ_p = r_p/(1+r_p)` with a margin ≥ 0.15, hysteresis of 0.05 and ≤ 3 flips per slot per day. *Acceptance:* the alternating-source fixture holds status after 3 flips and enqueues review.
17. **REQ-F4-17 (MUST)** `accepted` requires ≥ 1 active, displayable, unsuppressed support. *Acceptance:* a licence-limited-only statement is not accepted.
18. **REQ-F4-18 (MUST)** Precision back-off accepts the common coarsening when finer values conflict. *Acceptance:* two disagreeing days in the same year yield an accepted year and a disputed day.
19. **REQ-F4-19 (MUST)** Statements carry `fragile`. At read time a fragile statement with any suppressed support reads `unknown(support_removed)`. *Acceptance:* the remove-then-read matrix row for a single-source fact.
20. **REQ-F4-20 (MUST)** Rank semantics: preferred is accepted and current; normal is historical or alternative; deprecated means judged erroneous (P ≤ 0.05 with authority or ≥ 2 established contradictions), retained and never returned by default. *Acceptance:* a historical CEO is normal with a closed interval, not deprecated.
21. **REQ-F4-21 (MUST)** `truth_probability` is exposed only for calibrated slices (≥ 500 labels, ECE ≤ 0.05) and is null otherwise. *Acceptance:* the reliability-diagram gate; an uncalibrated slice returns null.
22. **REQ-F4-22 (SHOULD)** In `compat`, a disputed single-valued property renders only if it leans (P ≥ 0.6, margin ≥ 0.2). `extended` carries `disputes[]` (pending `q_candidate` 2). *Acceptance:* the 0.5/0.45 fixture is omitted in `compat` and listed in `extended`.
23. **REQ-F4-23 (MUST)** Every statement version records `explanation_ref` naming all input versions. Contested slots materialise the explanation; others are re-derivable through `Explain`. *Acceptance:* a CI property test that materialised equals re-derived; the INV-5 lineage audit ≥ 99.9%.
24. **REQ-F4-24 (MUST)** Citations list at most one representative per independent group (the D3 origin for clusters), only licence-displayable supports, and a collapsed-member count. *Acceptance:* a copy is never cited where its origin is citable.
25. **REQ-F4-25 (MUST)** Online evaluation commits statements, slot state and explanation in one KE transaction, conditional on the slot's input versions. Lane L10 targets p50 ≤ 5 s and p99 ≤ 60 s (PROPOSED). *Acceptance:* the torn-read property test; L10 histograms in K2.
26. **REQ-F4-26 (MUST)** F3 structural transactions call the in-transaction rebuild (a slot-state union deduplicated by group). *Acceptance:* the FS-11 torn-merge test at every `t_safe`; a merge of two entities sharing one host counts that host once.
27. **REQ-F4-27 (MUST)** Activation of a new trust, dependence or groups version re-evaluates only slots whose stored margin is below the maximal score shift, in a rate-limited backfill lane. *Acceptance:* a large-vendor trust drop re-evaluates ≤ 5% of touched slots in the fixture, and the online L10 p99 holds.
28. **REQ-F4-28 (MUST)** Policy changes run as staged full bases with a reconcile set and a diff gate (> 0.1% of accepted statements changed → review). FC-2 re-renders are paced at ≤ 1× the normal revision rate. *Acceptance:* the tolerance-bug fixture is rejected at the gate; the activation is atomic at `ts_b`.
29. **REQ-F4-29 (MUST)** `agent_job` claims join the groups of the pages they cite and add no vote. Without resolvable citations they cannot exceed unknown. Derived statements are excluded. *Acceptance:* the write-back echo fixture leaves probability unchanged.
30. **REQ-F4-30 (SHOULD)** F4 emits `SplitHint`, `MappingHint` and `RecrawlRequest{ke_source_staleness | ke_conflict}` (≤ 10⁷/day). *Acceptance:* the two-people-merged fixture produces a `SplitHint`; the request cap holds.
31. **REQ-F4-31 (MUST)** v0 measures the contested, disputed and flip rates, the lag distributions per source class, and calibration per predicate family on a stratified sample, and folds them into B2 rows. *Acceptance:* the v0 report lists each proposed `truth_*` assumption with a measured value and an interval.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- Exa job board JSON (KE–DI `1f90ebb9…`, `aafbd05e…`; KE–Query `d785f622…`, `352ee095…`) · role postings · Exa · E3 · publishedAt 2026-06-14 / 2026-11-09 / 2026-10-22 / 2026-10-29 · 2026-11-30T00:36:54Z · https://api.ashbyhq.com/posting-api/job-board/exa · read
- Exa Agent best practices · docs · Exa · E2 · rolling · 2026-11-30T00:41:31Z · https://exa.ai/docs/agent/best-practices.md · read
- Exa Agent quickstart · docs · Exa · E2 · rolling · 2026-11-30T00:41:31Z · https://exa.ai/docs/agent/quickstart.md · read
- Exa docs index · docs · Exa · E2 · rolling · 2026-11-30T00:41:25Z · https://exa.ai/docs/llms.txt · read
- Li, Dong, Lyons, Meng, Srivastava, "Truth Finding on the Deep Web: Is the Problem Solved?" · paper · data fusion · E4 · PVLDB 6(2), 2012 · 2026-11-30T00:37:32Z · http://www.vldb.org/pvldb/vol6/p97-li.pdf · read
- Dong, Berti-Equille, Srivastava, "Integrating Conflicting Data: The Role of Source Dependence" · paper · data fusion · E4 · PVLDB 2(1), 2009 · 2026-11-30T00:39:19Z · https://lunadong.com/publication/dependence_vldb.pdf · read
- Dong, Berti-Equille, Srivastava, "Truth Discovery and Copying Detection in a Dynamic World" · paper · data fusion · E4 · PVLDB 2(1), 2009 · 2026-11-30T00:39:19Z · https://lunadong.com/publication/lifespan_vldb.pdf · read
- Dong et al., "Knowledge-Based Trust: Estimating the Trustworthiness of Web Sources" · paper · knowledge fusion · E4 · arXiv 2015-02-12 · 2026-11-30T00:37:32Z · https://arxiv.org/pdf/1502.03519 · read
- Dong et al., "From Data Fusion to Knowledge Fusion" · paper · knowledge fusion · E4 · PVLDB 7(10), 2014 · 2026-11-30T00:37:32Z · https://arxiv.org/pdf/1503.00302 · read
- Zhao, Rubinstein, Gemmell, Han, "A Bayesian Approach to Discovering Truth from Conflicting Sources for Data Integration" (LTM) · paper · truth discovery · E4 · PVLDB 5(6), 2012 · 2026-11-30T00:37:32Z · https://arxiv.org/pdf/1203.0058 · read
- Li et al., "A Survey on Truth Discovery" · paper (survey) · truth discovery · E4 · arXiv 1505.02463, 2015 · 2026-11-30T00:37:32Z · https://arxiv.org/pdf/1505.02463 · read (venue not verified in the fetched text)
- Li et al., "A Confidence-Aware Approach for Truth Discovery on Long-Tail Data" (CATD) · paper · truth discovery · E4 · PVLDB 8(4), 2014 · 2026-11-30T00:41:48Z · https://www.vldb.org/pvldb/vol8/p425-li.pdf · read
- `truthdiscovery` library docs and source at sha `3ca752c06c5ca6a14ac1bfeecd3c82f7598e26de` · OSS · truth discovery · E4 · — · 2026-11-30T00:41:00Z / 00:41:07Z · https://truthdiscovery.readthedocs.io/en/latest/_sources/algorithms.rst.txt; https://github.com/joesingo/truthdiscovery · read
- Wikidata Help:Ranking (raw) · production docs · knowledge graphs · E4 · rolling · 2026-11-30T00:40:20Z · https://www.wikidata.org/w/index.php?title=Help:Ranking&action=raw · read
- Data Commons glossary · production docs · statistical KG · E4 · rolling · 2026-11-30T00:40:20Z · https://raw.githubusercontent.com/datacommonsorg/docsite/master/glossary.md · read
- Data Commons REST v2 observation · production docs · statistical KG · E4 · rolling · 2026-11-30T00:40:20Z · https://docs.datacommons.org/api/rest/v2/observation · read
- Overture Maps SourceItem schema · production schema · maps · E4 · last updated 2026-09-17 · 2026-11-30T00:40:38Z · https://docs.overturemaps.org/schema/reference/common/source_item/ · read (`/core/source_item/` → HTTP 404, INACCESSIBLE)
- Overture Maps Place schema · production schema · maps · E4 · v2.0.0 · 2026-11-30T00:40:20Z · https://docs.overturemaps.org/schema/reference/places/place · read
- Google Search Central canonicalization and duplicate-URL pages · docs · search · E4 · rolling · 2026-11-30T00:42:05Z · https://developers.google.com/search/docs/crawling-indexing/canonicalization; …/consolidate-duplicate-urls · read; no syndication guidance found; **not relied on**
- Berti-Equille et al., "Sailing the Information Ocean with Awareness of Currents" · paper · E4 · arXiv 0909.1776 · 2026-11-30T00:39:19Z · https://arxiv.org/pdf/0909.1776 · fetched, **not read; not relied on**

### Claims (load-bearing)

- CL-F4-1 · Exa's KE–DI postings call for truth discovery that "weighs source reliability, recency and corroboration" and a graph "eventually consistent by design" · E3 · KE construction · 2026-06-14 / 2026-11-09 · VERIFIED · Ashby JSON
- CL-F4-2 · Exa Agent "may return `null` when evidence does not support a field" and has "built-in citations or confidence" · E2 · Agent · as of 2026-11-30 · VERIFIED · Agent best practices
- CL-F4-3 · In Stock/Flight deep-web data, 70% of items conflict; dominant-value precision .908/.864 rises to .923/.927 when copiers are removed; no fusion method dominates · E4 · truth discovery · 2012 · VERIFIED · Li et al.
- CL-F4-4 · Shared false values indicate copying; the vote discount is `I(S) = Π(1 − c·P(S∼S0))` with `t0 ≤ t ≤ 1.5t0` in O(s² log s) · E4 · 2009 · VERIFIED · Dong et al.
- CL-F4-5 · Source quality over time decomposes into coverage, exactness and freshness; slow updaters must not be taken for copiers; LIFESPAN is quadratic in sources · E4 · 2009 · VERIFIED · Dong et al.
- CL-F4-6 · KBT separates extraction from source errors, adapts granularity by split and merge, and finds trust "orthogonal" to PageRank; copy detection at billions of sources is open · E4 · 2015 · VERIFIED · Dong et al.
- CL-F4-7 · Knowledge fusion over 1.6B triples: provenance = (extractor, URL); ≤ 5 rounds; calibrated probabilities (0.94 above 0.9); 51% of triples single-page at ≈ 30% accuracy · E4 · 2014 · VERIFIED · Dong et al.
- CL-F4-8 · Multi-valued truth needs two-sided source quality; "unknown" can be a correct output · E4 · 2012 / 2015 · VERIFIED · LTM; survey
- CL-F4-9 · Long-tail sources dominate claim counts; confidence intervals discount them (20.74% of claims sit in sources < 1% of the largest) · E4 · 2014 · VERIFIED · CATD
- CL-F4-10 · A widely used OSS truth-discovery library is batch, whole-dataset, 20 fixed rounds, with max-normalised scores · E4 · VERIFIED · `truthdiscovery`@3ca752c
- CL-F4-11 · Wikidata: preferred = most current consensus; deprecated = known errors, not historical values; normal is neutral · E4 · VERIFIED · Help:Ranking
- CL-F4-12 · Data Commons keeps all facets and designates a preferred facet by completeness and quality; Overture records per-property source, record id, update time, licence and confidence · E4 · VERIFIED · docs

### Glossary

- **Slot:** `(effective entity, predicate@v, separator key)`, the unit of truth evaluation.
- **Provenance group (F4 sense) / copy group:** a set of claims that counts as one witness: same source, host template, near-duplicate cluster (origin), host family or declared lineage. It refines F3's provenance group.
- **Structural vs statistical dependence:** groups computed without truth outputs (safe for F3) vs dependence inferred from shared rare false values (F4-internal).
- **Breadth cap:** the cap on the combined weight of unestablished sources per value.
- **Established source:** a trust key with ≥ 50 contestable claims that is at least 30 days old.
- **Contestable slot:** a slot with ≥ 2 independent groups, or an authority or audit label; the only slots that update trust.
- **Trust key / back-off:** a hierarchical source identifier (class → publisher → predicate family → predicate); estimation uses the nearest level with enough data.
- **`a_lcb`:** the 10% lower bound of a source's accuracy posterior.
- **Effective witness time:** witness time minus the source's capture lag.
- **Inferred transition bound:** a valid-interval bound `(after, before]` between witnesses, basis `INFERRED_TRANSITION`.
- **Currency (`P_now`):** the probability that a current fact still holds now, computed at read time from `held_through` and `λ_p`.
- **Freshness sidecar:** the daily table of `held_through` per statement.
- **Fragile statement:** a statement whose status depends on a single group.
- **Precision back-off:** accepting a coarser value when finer candidates conflict.
- **Leaning dispute:** a dispute whose preferred value has P ≥ 0.6 and a margin ≥ 0.2.
- **Lane L10:** input committed → statement committed (truth).

### Contracts

- CT-F4-1 truth-policy registry `policy@v` · F4 (control plane) → F4, F5, H5, F6 · policy kind, τ, margin, hysteresis, λ, tolerance lattice, authority scopes, κ, calibrator · new (referenced by CT-F1-1 `truth policy`)
- CT-F4-2 source registry and trust table `trust@v` · F4 → F4, F6, K2, H4 · hierarchical keys, Beta posterior, `a_lcb`, lag, CEF, authority, `derived_from`, established · new
- CT-F4-3 structural copy groups `groups@g` · F4 → F4, **F3**, F6 · truth-independent; keyed on origins · new
- CT-F4-4 statistical dependence table `dep@v` · F4 → F4 only · pairwise P, direction, c · new
- CT-F4-5 statement build API (incremental, in-transaction, staged) · F4 → F2 commit path, F3 structural tx, F5 base builder · idempotent on the input digest · new (writes CT-F1-5)
- CT-F4-6 explanation record + `Explain` · F4 → H5, I3/I4, Agent Monitors, review, F6 · materialised for contested slots; re-derivable · new
- CT-F4-7 freshness sidecar · F4 → F5, H5, F6 · daily base; `held_through` · new (refines CT-F1-5)
- CT-F4-8 truth telemetry · F4 → F6, K1, K2 · per family and source class · new
- CT-F4-9 anomaly signals (`SplitHint`, `MappingHint`) · F4 → F3, F2 · hints, not features · new
- CT-F4-10 truth work item · F4 → E3/E4 scheduler · idempotent key; lanes · new
- CT-C2-03 `RecrawlRequest` · F4 as producer (reasons `ke_source_staleness`, `ke_conflict`) · extends producer list

### Invariants

- Confirmed: INV-2, -3, -4, -5, -7, -8, -9, -10, -11, -12, -13, -15, -16 (mechanisms in §11).
- Proposed:
  - **INV-F4-a** copies are one witness; write-back and derived claims add no vote;
  - **INV-F4-b** truth is a pure function of declared inputs and versions; no-ops write nothing;
  - **INV-F4-c** every statement names its explanation inputs; materialised = re-derived;
  - **INV-F4-d** F4-inferred valid-time bounds are witness-anchored before/after bounds with basis, never precise dates;
  - **INV-F4-e** an accepted public statement has a displayable, unsuppressed support; fragile plus suppressed reads unknown;
  - **INV-F4-f** uncontested claims never update trust;
  - **INV-F4-g** the breadth cap on unestablished sources;
  - **INV-F4-h** hysteresis and a per-slot flip limit.
- Refined: INV-5 (the KE-fact lineage includes `trust@v`, `dep@v`, `groups@g`, `calibrator@v`).

### Conflicts

- **CF-F4-1** · 44_H5 D14 and 29_F1 D5: "a disputed value renders its preferred value" · vs F4 D6.8: `compat` renders a disputed single-valued field only if it leans; otherwise it is omitted, and alternatives go to `extended` · recommended: adopt (`q_candidate` 2).
- **CF-F4-2** · 29_F1 REQ-F1-13 (`rev` never on witness-only evidence) and §3.5 (statement fields) · vs the need for fact currency at read · resolution: a daily freshness sidecar outside statement MVCC, plus `bound_basis = INFERRED_TRANSITION` · recommended: adopt (no `rev` churn; consistent at day granularity).
- **CF-F4-3** · 31_F3 glossary: "Provenance group (F3 sense): a distinct source host, vendor or registry; not F4's copy group", and D5's breadth rule counts distinct hosts · vs F4 D2: distinct hosts can be copies (clusters, mirrors, lineage) · recommended: F3 counts breadth over CT-F4-3 structural groups, which are truth-independent, so F3's no-dependency-on-truth rule holds.
- **CF-F4-4** · 33_F5 D2: "a statement whose supports are all suppressed contributes unknown" · vs F4 D6.6: a fragile statement with **any** suppressed support reads unknown · recommended: adopt (extends F5; closes the window before recompute).
- **CF-F4-5** · 13_B2: no rows for truth computation, slot counts or the trust tables · recommended: fold the twelve proposed rows (OQ-F4-9).

### Open questions

- OQ-F4-1…OQ-F4-9 as listed under §Open questions (owners F6/K1, F1, F2, F3, F5, H5/B1, C2, I3/I4, B2).
- `q_candidates`: the HD-9/B15 scope for trust EM and calibrators (operator); dispute rendering in `compat` (operator or coordinator); CF-F4-2/-3/-5 and lane L10 (coordinator).

### Risks

- **RK-F4-1** trust estimates without enough audit anchors entrench popular stale sources · mitigated by audit anchors, from-scratch weekly EM, drift alarms and lag discount · owner F4/F6.
- **RK-F4-2** statistical copy detection has false positives on near-equal values (F3) · mitigated by exact-rare-value counting, a bounded discount and an A/B gate · owner F4.
- **RK-F4-3** re-run churn amplifies into FC-2 re-renders and Agent Monitors change feeds · mitigated by the diff gate, margin filtering and paced backfill · owner F4/G5.
- **RK-F4-4** calibration needs labels the program does not yet have · mitigated by null probabilities until calibrated · owner F6.
- **RK-F4-5** the coordinated-campaign defence depends on F2's burst alarm and D3 clustering coverage · owner F2/D3/F4.
- **RK-F4-6** contested and disputed shares, lag distributions and publisher counts are E5 placeholders · v0 measures them (REQ-F4-31) · owner F4/B2.
- **RK-F4-7** omitting non-leaning disputes in `compat` lowers field coverage versus Exa's payloads · accepted for precision; measured by K1 · owner H5/F4.

### Design inputs

- DI-106 (truth discovery) **confirmed and specified**: per-field reliability (D3), copy groups capped or discounted (D2), the accepted/disputed/unknown/withdrawn outputs (D6), calibration required (D6), explanation records (D7).
- DI-059 (copies are not independent witnesses) **confirmed**: CT-D3-02 → CT-F4-3 (D2).
- DI-085 (tombstones; withdrawing a source removes support, not the entity) **confirmed** (D11).
- DI-087 (late corrections beyond watermarks) **confirmed**: back-dated corrections re-evaluate at commit (D5.5).
- DI-108 (Juniper Coffee: copied directories, website vs directory hours, late vendor correction, holiday misextraction, removal) **used** (§7).
- DI-153 (quality separate from availability; frozen-cut comparison) **extended** with truth gates (D9, D12).
- New DI-F4-1…6 (PROPOSED for the register):
  - DI-F4-1 layered copy detection with a breadth cap;
  - DI-F4-2 lower-bound trust with back-off;
  - DI-F4-3 lag-adjusted witness timelines with inferred bounds;
  - DI-F4-4 read-time currency through a freshness sidecar;
  - DI-F4-5 write-back as a re-reading of cited sources;
  - DI-F4-6 margin-filtered re-evaluation on trust activation.
