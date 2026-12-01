# 59_X2 — Reconciliation cluster `ke-internal`: Knowledge Engine construction (claims, identity resolution, truth and KE quality)

**Stream:** X (cross-stream convergence, wave W4)
**Ledger rows covered:** X2, cluster 4 of 9 (`ke-internal`; `docs/research/_meta/X2_plan.md` §3.4)
**Researched:** 2026-11-30
**Author:** X2 cluster worker `ke-internal` (Opus 5.5, fresh context)
**Depends on notes:**
- consistency model, product contracts, capacity and the worksheet: `14_B3` (D1, D3, D4, D10, D12), `11_B1` D13, `13_B2` and the worksheet (`docs/design/capacity/`);
- metadata: `22_D2` (CT-D2-05, D9);
- the F stream: `29_F1`, `30_F2`, `31_F3`, `32_F4`, `33_F5` (D4, D5, D14), `34_F6`;
- walkthroughs: `58_X1` §3–§4, `58_X1_walkthroughs/X1b_entity-answer.md` §7;
- syntheses: `Y2` §10, `Y6` §6 and §9;
- the registers (conflicts, open questions, contracts, invariants, risks) and ledger §Q;
- ADRs published in parallel by other clusters, read for consistency: ADR-009, ADR-026, ADR-027, ADR-028, ADR-049, ADR-051, ADR-053, ADR-054.

**Confidence overall:** high. 26 of the 30 items are adoptions the notes and Y6 §9.2 already recommend, or closures against rulings already made. Their arithmetic was re-derived here, and one slip (`31_F3` D7's 66 bits) was corrected. The other four item ids are two operator questions whose defaults await G2.
**Rulings applied:** Q-38 (HLD v1 frame; G1 B8 ≤ 10% / ≤ 1.5B; B15), Q-41(c) (ADR-054 is the single worksheet writer), Q-20 (as-of date), Q-21 (system shape), Q-25 and Q-26 (G2 is non-blocking), Q-7 (language-neutral), Q-37 (public readiness), HD-1, HD-6, HD-9. Q-39(d) is applied by ADR-030, not here.
**Evidence class:** E5 (our analysis over the notes, registers and syntheses named above; no new external facts). **Retrieved:** 2026-11-30T06:39:20Z (register and note snapshot).

---

## Verdict

1. **All 30 items are disposed of:**
   - **(a) 24** resolved by this cluster's five ADRs (ADR-021…ADR-025);
   - **(b) 2** closed against rulings already made (CF-001 → HD-1; OQ-059 → Q-38 / G1 B8);
   - **(d) 4** need the operator at G2. They are two questions, each with its working default recorded in an ADR: Q-C (OQ-172, OQ-221, Y6-X9) in ADR-023, and Q-G (OQ-224) in ADR-024;
   - **(c) 0** deferred, because every item can change the build.
2. **Claims are keyed on their source, and the FC-1 consumer stays idempotent** (ADR-021). Claim lifecycle state is a function of the *set* of observations: artifact-key dedup, a generation guard per `(source_key, extractor family)`, host-profile windows, and vendor delivery positions. So claims keep full schedule independence. ER and truth keep a scoped version (ADR-022).
3. **One KE population vocabulary.** "Claim" means one source's assertion (6×10¹¹), "statement" is the entity-side fact (3×10¹¹), and "witness" is one observation run (≈ 1.46×10¹²). The worksheet ids `ke_claims` and `ke_evidence_rows` are retired, never reused, and replaced by `ke_statements`, `ke_claim_rows` and `ke_witness_rows`. ADR-054 already uses these names.
4. **Identity determinism is now a rule, not luck** (ADR-022):
   - keyed `<opaque>` bits, 11 base62 characters ≈ 65.5 bits, which corrects F3's "66 bits";
   - an id registry that never deletes an entry;
   - attribution as `claim ⋈ membership ⋈ redirect*` at one timestamp;
   - schedule independence scoped to effects, promotion and a gated ≤ 0.5% disagreement bound.
5. **Copy groups are the breadth unit for identity as well as truth** (ADR-023). That closes the "two mirrors vouch for a merge" hole in both F3 rules, and keeps the F3 → F4 dependency one-way.
6. **The freshness sidecar needs a witness feed that does not exist yet.** Re-observations that trigger no claim extraction become source-level witnesses (≈ 1.8–4.5×10⁴/s). ADR-031 must carry them, or currency stays pessimistic.
7. **The extraction cap re-bases onto new-or-changed documents inside the Q-38 envelope.** The cap is min(0.20 × new-or-changed, 0.10 × processed) ≈ 7.58×10⁸ docs/day (ADR-025). The KE's ER, truth and evaluation lines (≈ $0.20–0.23M/month) enter the worksheet through ADR-054, with explicit line ownership so nothing is counted twice.
8. **The invariants hold:** 31 of 31 hold end to end, 13 of them "yes with ADR". No invariant fails. The walk-(b) risks on INV-70 and INV-78 sit at the read boundary, and ADR-027 and ADR-049 close them.

---

## 1. Disposition table (30 items)

Legend: **(a)** resolved by a `ke-internal` ADR · **(b)** already resolved by a note decision or a §Q ruling · **(c)** deferred to a named spec Part · **(d)** needs the operator at G2 (recommended default recorded).

| # | Item | Source | Decision | Disp. | ADR / citation |
|---|---|---|---|---|---|
| 1 | CF-097 | 14_B3 D1 vs 29_F1 D4 | Adopt source-keyed `claim_id` (≈ 5× less churn). The FC-1 consumer stays idempotent: artifact-key dedup, a generation guard per `(source_key, extractor family)`, host-profile windows, vendor positions | (a) | ADR-021 §1, §5 |
| 2 | OQ-164 | 29_F1 q-candidate 2 | Adopt (alias of CF-097) | (a) | ADR-021 §1 |
| 3 | CF-101 | 29_F1 §3.1/§3.2 vs 30_F2 D3, D9 | CT-167 gains the host-template `source_key` form `(host_key, block_class)` and a non-null `license_class` column (`web_public`, vendor-compiled, or `internal_only`) | (a) | ADR-021 §2, §4 |
| 4 | CF-098 | 13_B2 labels vs 29_F1 §0 | Relabel as statements (3×10¹¹) and per-source claims (6×10¹¹), and add witness rows. Hand to ADR-054 as a DI delta | (a) | ADR-021 §6; ADR-025 §5 |
| 5 | Y12-X2 | *(omitted from the public edition)* | One vocabulary across worksheet and notes. Retired ids are never reused, and ADR-066 lints "statement" and "KE claim" | (a) | ADR-021 §6 |
| 6 | CF-001 | S-003 (E1) vs S-001 (E3) | Closed against HD-1 (Shared substrate, G0, 2026-11-29). Dated fidelity note: as of 2026-11-29, no E1 disclosure of the KE substrate exists (CL-046). Our KE tables are on the shared substrate (`29_F1` D8) | (b) | HD-1; Q-21; recorded in ADR-021 §7 |
| 7 | CF-103 | 29_F1 D1/§3.4 vs 31_F3 D6 | Attribution = `claim ⋈ membership ⋈ redirect*` at one KE timestamp. F4 applies it in builds and rebuilds. F5 applies it on routers, in four places (ADR-028 (d)) | (a) | ADR-022 §1 |
| 8 | CF-104 | 29_F1 D6 vs 31_F3 D7 | Keyed minting: `base62(H(ns, mint key, epoch) mod 62¹¹)`. Put-if-absent into a registry that never deletes an entry. A replay is a no-op, a collision takes the counter path, a tombstone match becomes an attach | (a) | ADR-022 §2 |
| 9 | CF-105 | REQ-A6-13 / 14_B3 D12 vs 31_F3 D8 | Scope schedule independence for ER and truth to (i) effects, (ii) base promotion and (iii) a gated disagreement bound of ≤ 0.5% of mentions between promotions | (a) | ADR-022 §3 |
| 10 | OQ-188 | 31_F3 q-candidate 5 | Adopt CF-103, CF-104 and CF-105. Lane L9's semantics are defined here, and ADR-059 registers it | (a) | ADR-022 §1–§4; ADR-059 |
| 11 | OQ-114 | 22_D2 OQ-D2-5 | Alias dictionary contract: CT-119 = CT-186, F3 owner. Shape; survivors and public scope only; priors by CT-193 group; hot tier ≤ 10⁷ aliases (≈ 3.5 GB) per worker; daily full version plus hourly additive deltas; `dict_version` recorded; no rescans | (a) | ADR-022 §5 |
| 12 | CF-109 | 31_F3 D5 vs 32_F4 D2 | F3 counts merge breadth over CT-193 structural copy groups (layer i only) | (a) | ADR-023 §1 |
| 13 | Y6-X5 | Y6 §9.4 X-5 | The same CT-193 rule governs profile-feature admission (`31_F3` D1) and alias priors | (a) | ADR-023 §1 |
| 14 | OQ-200 | 32_F4 q-candidate 3 | Adopt CT-193 as the breadth unit, the freshness sidecar and `INFERRED_TRANSITION`. L10's semantics are defined here and registered by ADR-059. The B2 rows go through ADR-025 to ADR-054 | (a) | ADR-023 §1–§4; ADR-025 §5 |
| 15 | CF-108 | 29_F1 REQ-F1-13 vs 32_F4 | A daily sidecar outside statement MVCC. Reads use the newest base ≤ `K.ts`; bases are retained ≥ KE base retention; rebuildable while `evidence_full_days` ≥ the 30-day window. Re-observations that trigger no claim extraction are source-level witnesses | (a) | ADR-023 §2 |
| 16 | OQ-172 | 30_F2 q-candidate 1 (Y6 Q-C) | **Default:** a licence-limited fact may corroborate but never carry a public statement. It is never cited and never a ranking or Resolve feature | (d) | ADR-023 §5 (working default) |
| 17 | OQ-221 | 33_F5 OQ-F5-10 (Y6 Q-C) | **Default:** filter use only when CT-178 grants the new `filter_use` flag. Otherwise the value is invisible to predicates and reads `unknown` | (d) | ADR-023 §5 (working default) |
| 18 | Y6-X9 | Y6 §9.4 X-9 | One ruling (Q-C) covers OQ-172, OQ-221, `31_F3` §3, REQ-F4-17 and REQ-F5-33. One rule table is recorded | (d) | ADR-023 §5 (working default) |
| 19 | CF-117 | 32_F4 D6 vs 34_F6 §1 | Calibration exposure: ≥ 500 eval labels and (5 equal-mass bins with ECE ≤ 0.05, or intercept ±0.03 and slope [0.8, 1.2]). Applies to every KE calibrator | (a) | ADR-024 §1 |
| 20 | CF-118 | 30_F2 D2/D10 vs 34_F6 D10 | Floors pass when point ≥ f and the one-sided 95% lower bound ≥ f − 0.02, with n_min ≈ 190 / 450 / 850 and one top-up | (a) | ADR-024 §2 |
| 21 | CF-119 | 31_F3 D4 vs 34_F6 D4/D6 | Bands set on fit-partition estimates and gated on eval-partition estimates. τ unchanged | (a) | ADR-024 §3 |
| 22 | CF-120 | 33_F5 D14 vs 34_F6 D11 | Shadow regret is named `regret_lower_bound` (in CT-203 and its consumers). Replay supplies the attributed estimate | (a) | ADR-024 §4 |
| 23 | OQ-225 | 34_F6 q-candidate 4 | Adopt CF-117 and CF-118. `audit` becomes a CT-086 reason (registered by ADR-006). K1/F6 split confirmed. The 13 `f6_*` rows go to ADR-054, with hours and $/h through ADR-063 and ADR-055 | (a) | ADR-024 §5 |
| 24 | OQ-224 | 34_F6 q-candidate 3 (Y6 Q-G) | **Default:** estimates internal only at C0. Any later publication carries INV-102's fields and eval estimates only | (d) | ADR-024 §6 (working default) |
| 25 | CF-100 | 13_B2 `ke_docs_per_day` vs INV-24 | Re-base: cap = min(0.20 × new-or-changed, 0.10 × processed) ≈ 7.58×10⁸ docs/day (−0.8%) | (a) | ADR-025 §1 |
| 26 | OQ-174 | 30_F2 q-candidate 3 | Adopt the re-base. Lane L8's semantics are defined here, and ADR-059 registers it (the vendor split is ADR-059's) | (a) | ADR-025 §1, §4; ADR-059 |
| 27 | OQ-059 | 13_B2 q-candidate 3 | Closed: G1 B8 ruled ≤ 10% and ≤ 1.5B, with F2 to state per-type targets (recorded in ADR-025 §2). Broader coverage is not exercised | (b) | Q-38 (G1 B8); ADR-025 §2–§3 |
| 28 | CF-102 | 13_B2 `stage_claims_per_s` vs 30_F2 | Add markup and wrapper claims: emissions ≈ 1.35×10⁵/s (+≈ 35%). DI delta | (a) | ADR-025 §5 |
| 29 | CF-111 | 13_B2 vs 32_F4 | Fold the twelve truth row groups (incl. `ke_slots` 2×10¹¹): ≈ $21k/month. DI delta | (a) | ADR-025 §5 |
| 30 | Y6-X11 | Y6 §9.4 X-11 | ER, truth and evaluation compute lines (≈ $0.20–0.23M/month) enter the worksheet. Replica RAM goes to ADR-030, human hours to ADR-063, prices and tokens to ADR-055 and ADR-060, the verifier pool to ADR-019 | (a) | ADR-025 §5 |

**Ratify or close (not counted):** none (X2 plan §3.4). **Register aliases:** none. **Items deferred (c):** none.

---

## 2. The ADRs

| ADR | Title (short) | Items | Amends |
|---|---|---|---|
| ADR-021 | Claim and evidence identity; one KE population vocabulary | CF-097, OQ-164, CF-101, CF-098, Y12-X2, CF-001 | `14_B3` D1 (claim, mention and witness rows); CT-167, CT-168; REQ-F2-15, REQ-F2-25; worksheet ids (via ADR-054) |
| ADR-022 | Identity-resolution refinements | CF-103, CF-104, CF-105, OQ-188, OQ-114 | `29_F1` D1, §3.4, D6; `11_B1` D13 (the source of `<opaque>`); `14_B3` D1 (entity row), D12 item 7; REQ-A6-13 scope; REQ-F3-17, REQ-F3-28; CT-119 = CT-186; CT-169 ⊂ CT-183 |
| ADR-023 | Truth-discovery inputs | CF-109, Y6-X5, OQ-200, CF-108, OQ-172, OQ-221, Y6-X9 | `31_F3` D1, D5.2(iii); INV-81 text; REQ-F3-11; `14_B3` D4 and D10 (sidecar clauses); REQ-F4-15; CT-178 (`filter_use`); REQ-F5-33 |
| ADR-024 | KE quality-gate semantics | CF-117, CF-118, CF-119, CF-120, OQ-225, OQ-224 | `32_F4` D6.1 and REQ-F4-21; `30_F2` D2/D10 floor semantics and REQ-F2-03; `31_F3` D4.3 and REQ-F3-07; CT-203 field name |
| ADR-025 | KE extraction base and worksheet folds | CF-100, OQ-174, OQ-059, CF-102, CF-111, Y6-X11 | `13_B2` `ke_docs_per_day`, `stage_claims_per_s`, `ke_gpu_h_day` (via ADR-054); REQ-F2-01 |

**Additional ADRs needed:** none. Every topic the items raised fits ADR-021…ADR-025 or an ADR another cluster owns (§6).

---

## 3. One-pass amendment text for the frozen B-stream decisions

The consolidator applies these in one pass. Clauses marked **[ADR-028]** are decided by the `ke-boundary` cluster. They are reproduced from ADR-028 as published (2026-11-30) so that `14_B3` D4/D10 and `11_B1` D13 are each amended once. Any later change to ADR-028 supersedes those clauses.

### 3.1 `14_B3` D1: identities (Q-38 frozen text; amended)

Replace the **Claim** row and the **Entity** row's key column. Add **Mention** and **Claim witness** rows after the Claim row:

| Identity | Key | Minted by | Stable across | Not stable across | Notes |
|---|---|---|---|---|---|
| **Mention** (new) | `mention_key = H128(source_key, signature, sigver)`. `source_key` is one of: web `url_key`; host-template `(host_key, block_class)`; vendor `(vendor, dataset, record_key)`; live feed `(feed, entity key)`; agent job `(job_id, item_id)` | KE construction (F2) | observations of one source while its signature holds | a `sigver` or signature change (alarmed churn) | source-scoped; never an entity id (INV-70) [ADR-021] |
| **Claim** (replaced) | `claim_id = H128(subject mention_key, predicate@version, value_kind, value_key, object mention_key?, qualifier identity, stated valid interval, source_key, extractor definition digest)` | KE construction (F2) | re-observations of the same source asserting the same thing; re-runs of the same extractor version | a new extractor version, which replaces its declared scope (A6-086) | one source's assertion; the same fact from two sources is two claims. Lifecycle versions `(claim_id, ts)` change only with a newer source position (generation, host-profile window, vendor position). Every claim carries a non-null `license_class` [ADR-021] |
| **Claim witness** (new) | `(claim_id, obs_id)` | KE construction (F2) | forever, until purge | — | one row per observation run that asserted the claim. Kept in full for `evidence_full_days`, then first and last plus a count. A re-observation that triggers no claim extraction is one source-level witness `(source_key, day, obs_id)` [ADR-021, ADR-023] |
| **Entity** (key column replaced) | `entity_id = {entityHost}/<ns>/<opaque>`. `<ns>` is the primary type's public namespace **at minting** and never changes; a type correction is a revision **[ADR-028 (h)]**. `<opaque> = base62(H(ns, mint key, registry epoch) mod 62¹¹)`, 11 characters ≈ 65.5 bits, put-if-absent into an id registry that never deletes an entry [ADR-022] | KE resolution (F3) | releases, re-indexing, model and ER-policy changes, **replays and rebuilt bases**; never reused | — | a merged-away id redirects one hop to the survivor; a split keeps the id with the larger anchor weight |

### 3.2 `14_B3` D3: freshness lanes

The lane ids, SLIs and drills are registered by **ADR-059**. The definitions below are what ADR-059 registers:

| Lane | Start event | End event | Population | Target (PROPOSED) | ADR |
|---|---|---|---|---|---|
| **L8** crawl → KE-committed | `t_fetch` | `t_ke_commit` of the first assertion set with that observation's claims | new-or-changed documents selected for a class, labelled by method (vendor: ADR-059 decides L8 class vs L2) | CPU p99 ≤ 10 min; priority LLM p50 ≤ 5 min, p99 ≤ 30 min; person background p99 ≤ 6 h; long tail ≤ 24 h | ADR-025 §4 |
| **L9** mention → resolution committed | `t_ke_commit` of the trigger (new mention, identity-digest change, withdrawal, lock, type correction) | `t_ke_commit` of the `attach`, `mint` or `nil` decision (`pending` is aged, not ended) | ER work items by band | automatic p50 ≤ 30 s, p99 ≤ 5 min; verifier p99 ≤ 30 min; structural p99 ≤ 60 min | ADR-022 §4 |
| **L10** input → statement committed | `t_ke_commit` of an input change (assertion set, membership or redirect decision, withdrawal) | `t_ke_commit` of the statement version or no-op | online-lane slot evaluations | p50 ≤ 5 s, p99 ≤ 60 s | ADR-023 §4 |

Chain: L8 → (L9) → L10 → L6 (→ L7). Per-surface binding: the KE query engine and Agent Monitors add L8/L10 as upstream lanes of L6.

### 3.3 `14_B3` D4: read sets

- **[ADR-028 (a)]** The ReadSet field becomes: `K: KE read version | null, // K = (ts, D): a KE timestamp (≤ t_safe) with the projection-definition set D, or a promoted base plus a timestamp`. CT-065 and CT-066 carry `(ts, D)`, and a plan never mixes `D` values.
- **[ADR-023 §2]** A new binding rule after "Binding happens once, at admission": *KE currency.* A read bound at `K` evaluates fact currency (`P_now`) against the newest freshness-sidecar base ≤ `K.ts`. Currency is therefore reproducible at day granularity. The sidecar adds no ReadSet field, and a pin reproduces currency only while that sidecar base is retained (§3.4).

### 3.4 `14_B3` D10: pagination and the GC horizon

- **[ADR-028 (a)]** In the KE enumeration cursor's token: "pinned K (ts, or base + ts)" becomes "pinned K = (ts, D), or (base_id, base_cut) + ts".
- **[ADR-028 (b)]** "Cost control" replaces the GC-horizon sentence with: `K_floor = min(K_ref − MVCC window (≈ 1 h), oldest K_R among releases inside the region's hot binding window, oldest live timestamp-pinned cursor or job pin)`, where `K_ref` = now except in FROZEN mode. One delta budget, alarmed at `now − K_floor > 45 min` and at 80% of the budget.
- **[ADR-023 §2]** A new sentence: "Freshness-sidecar bases are retained at least as long as KE bases (7 days, D8), so every retained base pin or `K` has its sidecar."

### 3.5 `14_B3` D12: effects, item 7 (schedule independence)

Replace item 7 with:

> **7. Schedule independence (REQ-A6-13).**
> - Under any legal delivery schedule (duplicates, reordering, delays, missing partitions until they recover, worker failures), every effect applies exactly once, and the final logical state of every derived table is identical.
> - **For entity resolution and truth discovery,** the guarantee is scoped three ways:
>   - (i) effects are exactly-once (deterministic decision ids, keyed entity ids);
>   - (ii) the logical state at each KE base promotion is identical under every legal schedule;
>   - (iii) between promotions, the live clustering may depend on arrival order. It may differ from the batch result at the same cut by at most the measured incremental-vs-batch disagreement (≤ 0.5% of mentions, PROPOSED), which F6 gates on every policy activation.
> - The X4 harness asserts each part separately. [ADR-022 §3]

Cross-cluster: INV-2's last clause carries the same scope for ER and truth tables. The INV-2 owner (`dataflow-index-publication`) records the wording.

### 3.6 `11_B1` D13: entity payload and identity

- **Payload, `id` bullet.** "`id` is the canonical entity-page URL in our namespace, `{entityHost}/<type>/<opaque id>`."
  - `<type>` is the public namespace of the entity's primary type **at minting**, and never changes. A type correction is a revision, not a new id **[ADR-028 (h)]**.
  - `<opaque id>` is 11 base62 characters derived from a keyed hash of the mint key, and minted put-if-absent. A replayed decision or a rebuilt base therefore yields the same id [ADR-022 §2].
- **Identity rules: one bullet added.** "An id is never reused, including by a later mint with the same mint key after suppression or purge. Such a mint attaches to the reserved entity or takes a fresh id [ADR-022 §2]."
- The public contract is unchanged: format, stability and resolution behaviour are exactly as B1 states. Only the source of the bits is specified.

### 3.7 REQ amendments (existing ids only; this cluster emits no new REQ ids, to avoid collisions across clusters)

| REQ | Amendment | ADR |
|---|---|---|
| REQ-F1-02 | adds: "the witness key is `(claim_id, obs_id)`; lifecycle versions change only with a newer source position" | ADR-021 |
| REQ-F2-15 | "for that (doc, extractor family)" → "for that (`source_key`, extractor family)" | ADR-021 |
| REQ-F2-25 | "Every vendor claim carries a `license_class`" → "Every claim carries a non-null `license_class` (vendor-compiled; `web_public` for web; `internal_only` for unregistered terms)" | ADR-021 |
| REQ-F2-01 | the cap becomes min(0.20 × new-or-changed, 0.10 × processed) docs/day, ≤ 1.5B | ADR-025 |
| REQ-F2-03 | precision floors are tested in REQ-F6-27's tier-3 form | ADR-024 |
| REQ-F2-24 | adds the cosmetic claim-projection share of refreshes to the v0 measurements | ADR-025 |
| REQ-F3-07 | "Bands come from measured precision" → "Band thresholds come from fit-partition precision; activation gates read eval-partition precision" | ADR-024 |
| REQ-F3-11 | "≥ 2 independent provenance groups" → "≥ 2 distinct CT-193 structural groups" | ADR-023 |
| REQ-F3-17 | adds the `mod 62¹¹` encoding, the never-delete registry, replay as a no-op and the counter path | ADR-022 |
| REQ-F3-28 | adds the shape, hot-tier admission, hourly additive deltas and the `dict_version` obligation | ADR-022 |
| REQ-F4-15 | adds: "a read at `K` uses the newest sidecar base ≤ `K.ts`; bases are retained ≥ KE base retention; re-observations that trigger no claim extraction are source-level witnesses" | ADR-023 |
| REQ-F4-21 | "(≥ 500 labels, ECE ≤ 0.05)" → REQ-F6-20's form (5 equal-mass bins or slope/intercept, ≥ 500 eval labels) | ADR-024 |
| REQ-F5-33 | "explicit `use` permission" → "the `filter_use` flag of CT-178" | ADR-023 |
| REQ-F6-30 | "p95 latency regret" → "p95 `regret_lower_bound`" | ADR-024 |
| REQ-A6-13 | scoped for ER and truth as in §3.5 | ADR-022 |

---

## 4. Single-owner interface table (41 contracts)

"Owner row" names the row and note decision that owns the contract. "Status" is the state after this cluster's ADRs, all `Proposed` until G2.

| CT | Interface | Producer (single owner) | Consumers | Owner row | Status |
|---|---|---|---|---|---|
| CT-119 | Alias dictionary (table; one contract with CT-186) | **F3** | D2 gazetteer, H1 lexical detectors, F3 reference linking | F3 (`31_F3` D12) | contract fixed by ADR-022 §5. Placed by seam: registered by D2, owned by F3. Merge CT-186 into this row |
| CT-166 | Type, predicate, datatype, vocabulary and view registry | **F1** (control plane) | F2–F6, H1, I3, B1 views | F1 (`29_F1` D2, D3, D9) | proposed; `bound_basis` vocabulary fixed (ADR-023 §3); extended by CT-182 and CT-191 under the same owner |
| CT-167 | Claim + evidence tables | **F2** (writer; schema registered through CT-166) | F3, F4, F5, F6, E5, K3 | F2 (`30_F2` D6), schema `29_F1` D4 | **amended** by ADR-021: source-keyed `claim_id`, host-template `source_key`, non-null `license_class`, witness key `(claim_id, obs_id)` |
| CT-168 | Mention table | **F2** | F3 | F2 (`30_F2` D7; shape `29_F1` §3.1) | proposed; `mention_key` restated with the host-template form (ADR-021 §2) |
| CT-169 | Membership + resolution decision tables | **F3** | F4, F5 | F3 (`31_F3` D6) | **subsumed by CT-183** (ADR-022); kept as an alias id |
| CT-170 | Statement table + current-value projection | **F4** (through CT-195) | F5, FC-2 renderer, H5 | F4 (`32_F4` D6, D8) | proposed; `bound_basis` values fixed and currency moved to CT-197 (ADR-023). F4's other fields (`fragile`, `margin`, `decision_rule`) stay with OQ-202 (F1 plane row) |
| CT-171 | Entity revision record | **F4** (the statement-build transaction; F3 structural transactions call CT-195) | FC-2 (CT-069) renderer | F4 (`32_F4` D8; `29_F1` D6) | proposed; owner fixed as F4 (the register had F4/F5); `rev` never moves on witnesses or elapsed time (ADR-023) |
| CT-172 | Projection spec | **F1** | F5 backends | F1 (`29_F1` D8) | proposed, no change; encodings partly in CT-321…CT-323 (`ke-boundary`) |
| CT-173 | Source mapping | **F2** (authors; format in CT-166) | F2 ingest | F2 (`30_F2` D3, D8) | proposed, no change; owner fixed as F2 |
| CT-174 | `AssertionSet` (commit unit) | **F2** | KE construction commit, F4, F6 | F2 (`30_F2` D6) | ratified by ADR-021 §5: idempotent on `artifact_key`; generation guard per `(source_key, extractor family)` |
| CT-175 | Task-template registry | **F2** | router, CT-016, F6 | F2 (`30_F2` D5) | proposed, no change (model class per template → X3, OQ-182; HD-9 status → ADR-060) |
| CT-176 | Wrapper profile | **F2** | wrapper executor | F2 (`30_F2` D4) | proposed, no change (HD-9 status of rule synthesis → ADR-060) |
| CT-177 | Delivery manifest + acceptance | **F2** | connectors, observation layer | F2 (`30_F2` D8) | proposed, no change (acceptance primitive and cursor retention → ADR-031) |
| CT-178 | Licence policy record | **F2** | F5, H5, K3, E5 | F2 (`30_F2` D9) | **amended** by ADR-023 §5: compiled flags gain `filter_use`; read rules per flag state (Q-C default). ADR-021 reserves `web_public` and `internal_only` |
| CT-179 | Extraction work item + budget ledger | **F2** | E3 scheduler, I4 | F2 (`30_F2` D2) | **amended** by ADR-025 §1: the budget base is new-or-changed documents; cap = min(0.20 × N2, 0.10 × N1) |
| CT-180 | Extraction telemetry | **F2** | F6, K1, K2 | F2 (`30_F2` D12) | proposed, no change (per-item diff keys: OQ-227, F2 plane row) |
| CT-181 | Resolution policy registry `policy@v` | **F3** | F3 workers, F6, review UI | F3 (`31_F3` D4, D5) | **amended**: keyed mint rule (ADR-022), breadth over CT-193 groups (ADR-023), bands set on fit and gated on eval (ADR-024) |
| CT-182 | Identifier-scheme semantics | **F3** | F1 registry, F2, D2, F4 | F3 (`31_F3` D2) | proposed, no change |
| CT-183 | Identity tables (membership, mention state, redirect, decision, lock, strong-key index, id registry) | **F3** | F4, F5, K3, E5 | F3 (`31_F3` D6, D7) | ratified by ADR-022: one-hop redirects, effective entity = `redirect*(membership)`, keyed never-delete id registry. Subsumes CT-169 |
| CT-184 | Identity change events (on CT-073) | **F3** | I3, I4/Agent Monitors, H5, FC-2 renderer, alias builder, G5 | F3 (`31_F3` §3; REQ-F3-30) | proposed, no change |
| CT-185 | Resolve API (internal, read-only) | **F3** (semantics and policy; F5 hosts the plan) | I3, I4, Agent Monitors | F3 (`31_F3` D12) | proposed; owner fixed as F3 with F5 as host. QPS and RAM go to ADR-030 (CF-106) |
| CT-186 | Alias dictionary | → CT-119 | — | — | **merged** into CT-119 (ADR-022 §5) |
| CT-188 | Review queue + lock contract | **F3** | review tooling, K3, F6 | F3 (`31_F3` D11) | proposed, no change (capacity → ADR-063) |
| CT-189 | ER telemetry | **F3** | F6, K1, K2 | F3 (`31_F3` D14) | proposed; incremental-vs-batch disagreement is the scoped schedule-independence bound (ADR-022 §3) |
| CT-190 | Resolution work item | **F3** | E3/E4 scheduler | F3 (`31_F3` D8) | proposed; its triggers are L9's start events (ADR-022 §4) |
| CT-191 | Truth-policy registry `policy@v` | **F4** | F4, F5, H5, F6 | F4 (`32_F4` D4, D6) | proposed; calibrator exposure test per ADR-024 §1; `rule = correction` per ADR-051 |
| CT-192 | Source registry + trust table `trust@v` | **F4** | F4, F6, K2, H4 | F4 (`32_F4` D3) | proposed, no change (fitted-scalar status → ADR-060; anchors fit on the fit partition, ADR-024 §3) |
| CT-193 | Structural copy groups `groups@g` | **F4** | F4, F3 (merge, profile, alias priors), F6 | F4 (`32_F4` D2) | ratified by ADR-023 §1 as F3's breadth unit. F3 reads layer (i) only |
| CT-194 | Statistical dependence table `dep@v` | **F4** | F4 only | F4 (`32_F4` D2) | proposed, no change; F3 never reads it (ADR-023 §1) |
| CT-195 | Statement build API | **F4** | F2 commit path, F3 structural transactions, F5 base builder | F4 (`32_F4` D8) | proposed; applies the redirect closure (ADR-022 §1) |
| CT-196 | Explanation record + `Explain` | **F4** | H5, I3/I4, Agent Monitors, review, F6 | F4 (`32_F4` D7) | proposed; external views omit licence-limited supports (ADR-023 §5) |
| CT-197 | Freshness sidecar | **F4** | F5, H5, F6 | F4 (`32_F4` §4.7, D5) | ratified by ADR-023 §2: a daily base outside MVCC; read = newest base ≤ `K.ts`; retained ≥ KE base retention; source-level witnesses as input |
| CT-198 | Truth telemetry | **F4** | F6, K1, K2 | F4 (`32_F4` D12) | proposed, no change |
| CT-199 | Anomaly signals (`SplitHint`, `MappingHint`) | **F4** | F3, F2 | F4 (`32_F4` D12) | proposed, no change |
| CT-200 | Truth work item | **F4** | E3/E4 scheduler | F4 (`32_F4` D8) | proposed; the online lane is measured as L10 (ADR-023 §4) |
| CT-211 | Label record and store | **F6** | F2, F3, F4, K1, K2 | F6 (`34_F6` D4) | proposed; fit/eval export rule restated (ADR-024 §3) |
| CT-212 | Audit task feed | **F6** | review UI (shared with F3 D11) | F6 (`34_F6` D4, §3) | proposed, no change (capacity → ADR-063) |
| CT-213 | Gate definition registry (KE artifact kinds) | **F6** | K1 runner, F1–F5 release tooling | F6 (`34_F6` D10) | **amended** by ADR-024 (floor-test and calibration forms); K1's CT-340 extends it to retrieval and agentic suites |
| CT-215 | Quality estimates feed | **F6** | K2, F3, F4, B2 | F6 (`34_F6` D1, §3) | proposed; internal only at C0 (ADR-024 §6, Q-G default) |
| CT-216 | KE golden query suite and reference answers | **F6** | F5, K1 | F6 (`34_F6` D11) | proposed; K1/F6 split confirmed (ADR-024 §5) |
| CT-217 | Quality hints | **F6** | F2, F3, F4, C2 | F6 (`34_F6` §3, D2, D5) | proposed; the `audit` reason is registered on CT-086 by ADR-006 (ADR-024 §5) |

Count: 1 + 21 + 13 + 3 + 3 = 41 ids, one line each. Owners after X2: F1 2, F2 10, F3 10 (plus CT-186, merged into CT-119), F4 12, F6 6. That is 40 owned rows plus 1 merged alias.

---

## 5. Invariant table (31 invariants)

"Holds end to end" means traced through the walks (`58_X1` §4; `X1b_entity-answer.md` §7) or, where no walk exercises the invariant, through its enforcing mechanism. "Yes with ADR" means it holds once the named ADR is applied.

| INV | Statement (short) | Holds end to end | Evidence |
|---|---|---|---|
| INV-70 | No entity ids in claims or mentions | **yes with ADR** (ADR-022; ADR-027, ADR-049) | Walk (b) V1/V3 upheld it, and ADR-022 keeps it under the redirect join (attribution never writes a claim). The walk groups INV-70, 78 and 79 against X1b-G-5 and X1b-G-7 (X1-G-12, X1-G-13). Those threaten citation and removal at the read boundary, and ADR-027 (KE statement item) and ADR-049 (field-level filter) close them |
| INV-71 | Predicate ids never reused; `@version` on every row | yes | Registry lifecycle (`29_F1` D2, D9; REQ-F1-05). Not walk-exercised. ADR-021 applies the same never-reuse rule to worksheet ids |
| INV-72 | Retraction ≠ negation | yes | Walk (d) held. Coverage-proof sets never emit `NO_VALUE` (`29_F1` D4; `30_F2` D6) |
| INV-73 | The three confidences stay distinct | yes | Walk (b) K2. `29_F1` D5, REQ-F1-09 |
| INV-74 | Valid time never from an observation clock | yes | Walk (b) V2/V3. The grouped X1b-G-9 risk (lane end events) belongs to INV-7, which ADR-059 handles |
| INV-75 | Every KE projection rebuildable at a cut | **yes with ADR** (ADR-023; ADR-028) | Walk (b) query hop. The sidecar is rebuildable only while `evidence_full_days` ≥ the sidecar window (ADR-023 §2). Closure postings (ADR-028 (f)) |
| INV-76 | Grounding and derivability | yes | Walks (b) W3 and (d). `30_F2` D5 span verifier |
| INV-77 | Retraction requires a coverage proof | yes | Walks (b) W3 and (d). `30_F2` D6; REQ-F2-16 |
| INV-78 | Absence-based vendor retraction needs a complete manifest and the shrink guard | yes | Walk (b) W1: an upsert-only delivery never retracts; absence only under a complete partition with σ = 5%. The grouped X1b-G-5/-7 risk concerns INV-79 and INV-4 (ADR-027, ADR-049), not this mechanism |
| INV-80 | Template-repeated content: one claim per host | **yes with ADR** (ADR-021; ADR-031) | Walk (b) W3. The host-template `source_key` is now in CT-167 (ADR-021 §2). Needs D1's per-block `template_repeat_ratio` (ADR-031) |
| INV-81 | The merge rule | **yes with ADR** (ADR-023) | Walk (b) K1. Breadth is counted over CT-193 structural groups, and the text is amended. X1b-G-6 (link roles) feeds result collapse, not merges (ADR-027) |
| INV-82 | Identity changes are deterministic, recorded decisions | **yes with ADR** (ADR-022) | Walk (b) K1. Keyed minting extends determinism to ids. Registry replay is a no-op |
| INV-83 | Locks dominate every automatic path | yes | `31_F3` D11, D7.3, D9 (re-runs honour locks). Not walk-exercised |
| INV-84 | Read paths never mint or write identity | yes | Walk (b) K1. Resolve is read-only (REQ-F3-27); the alias dictionary is read-only |
| INV-85 | No resurrection of suppressed entities | **yes with ADR** (ADR-022; ADR-053) | The never-delete registry turns a re-mint of a reserved id into an attach or a fresh id. Tombstone keys are kept while the suppression is active (ADR-053 §4). Not walk-exercised |
| INV-86 | Redirects one hop and acyclic | **yes with ADR** (ADR-022; ADR-028) | Walk (b) K1. ADR-022 §1 fixes the semantics, and ADR-028 (d) places the table on routers |
| INV-87 | Corporate actions never merge identities | yes | `31_F3` D10. Walk (b)'s failure variant: a "parent company" column mapped as identity is rejected by the batch merge-count gate (drill #13) |
| INV-88 | Copies are one witness | **yes with ADR** (ADR-023) | Walk (b) K2. The rule now also governs F3 breadth and alias priors |
| INV-89 | Truth is a pure function of declared inputs | **yes with ADR** (ADR-023) | Walks (b) and (d). The sidecar sits outside statement inputs and affects `P_now` at read only |
| INV-90 | Every statement names its explanation inputs | yes | `32_F4` D7; CT-196. Not walk-exercised |
| INV-91 | Inferred valid-time bounds are witness-anchored, with basis | **yes with ADR** (ADR-023; ADR-051) | Walk (b) held. Walk (d)'s erratum risk (X1-G-18) is closed by ADR-051 §2 (erratum ≠ change, `rule = correction`) |
| INV-92 | An accepted public statement has a displayable, unsuppressed support | **yes with ADR** (ADR-023; ADR-028) | Walks (b) and (d). Licence rule table (ADR-023 §5, Q-C default). Fragile + any suppressed → `unknown` (ADR-028 (e)) |
| INV-93 | Uncontested claims never update trust | yes | Walk (b) K2; REQ-F4-07 |
| INV-94 | The breadth cap on unestablished sources | yes | `32_F4` D2 layer (iii); REQ-F4-05. Not walk-exercised; F6 canaries test it (REQ-F6-21) |
| INV-95 | Hysteresis and a per-slot flip limit | yes | Walks (b) and (d). `32_F4` D6.3 |
| INV-101 | Probability samples with stored π; judges are not labels | yes | `34_F6` D3, D5; REQ-F6-14. Judges above the write-pool cap are ADR-061's and do not change this. Not walk-exercised |
| INV-102 | Every quality number names its full frame | **yes with ADR** (ADR-024) | `34_F6` D1. Any publication must carry the fields (ADR-024 §6) |
| INV-103 | Fit/eval separation | **yes with ADR** (ADR-024) | Bands, calibrators and trust anchors are fit on fit and gated on eval (ADR-024 §3; REQ-F6-11) |
| INV-104 | Frozen-cut comparison; a no-op gives an empty diff | yes | `34_F6` D10; REQ-F6-26 determinism canary. Rests on INV-2, which held on all five walks (`58_X1` §4) |
| INV-105 | Coverage names its reference population | yes | `34_F6` D8 |
| INV-106 | No tenant data in frames | yes | `34_F6` D13. Consistent with ADR-064's opt-in, region-confined eval-log default |

**Tally:** 18 yes, 13 yes with ADR, 0 no.

---

## 6. Hand-offs to other clusters (what this cluster's ADRs need, or give, elsewhere)

| To | What | From |
|---|---|---|
| ADR-054 (`frame-capacity-cost`) | DI deltas: the population vocabulary; `29_F1` §0, `30_F2` §1, `32_F4` §1 and `34_F6` §1 rows; the extraction-base formula; focus tokens; source-witness rows and the `evidence_full_days` ≥ sidecar-window constraint; ER compute lines | ADR-021 §6; ADR-023 §2; ADR-025 §5 |
| ADR-059 | Register L8, L9 and L10 with the start and end events in §3.2. Decide whether vendor records are an L8 class or L2 only | ADR-022 §4; ADR-023 §4; ADR-025 §4 |
| ADR-060 | HD-9 status of FS m/u scalars, Platt calibrators, Beta trust, copy probabilities and wrappers; the B8 cap's scope for the ER verifier and F6 judges (Y6 Q-A, Q-B) | ADR-024 §1; ADR-025 §1 |
| ADR-063 | F3 review hours and F6 label hours as parameters (Q-41(f) item 5) | ADR-024 §5; ADR-025 §5 |
| ADR-055 | $/annotator-hour placeholder; escalation and judge tokens through the gateway | ADR-025 §5 |
| ADR-019 | The ER verifier's GPU class in the write pool (≈ 14 GPUs) | ADR-025 §5 |
| ADR-028 (`ke-boundary`) | `K = (ts, D)`, `K_floor`, the frozen namespace, router-side redirect closure, the fragile read rule, and the alias-dictionary pin to `K_R` (OQ-219). Its D4/D10/D13 clauses are merged in §3 | ADR-022 §1, §5; ADR-023 §2 |
| ADR-030 (`ke-boundary`) | Resolve QPS, ER blocking-index and profile replicas, and RAM rows (CF-106), within the Q-39(d) re-sized hot set | ADR-025 §5 |
| ADR-031 (`ke-boundary`) | A witness feed for re-observations that trigger no claim extraction (CF-087, Y6 X-12); D1's per-block `template_repeat_ratio` (OQ-176) | ADR-023 §2; ADR-021 §2 |
| ADR-027, ADR-049 | The read-boundary risks on INV-70/78/79 (X1-G-12, X1-G-13). Supports carry `group_id` and `license_class` (ADR-026) | §5 |
| ADR-051 (`removal-compliance`) | Erratum ≠ change; no `INFERRED_TRANSITION` from an erratum | ADR-023 §3 |
| ADR-053 | Do-not-resurrect keys (Q-D) interact with keyed minting | ADR-022 §2 |
| ADR-006 (`acquisition-storage`) | `audit` as an additive CT-086 reason value | ADR-024 §5 |
| ADR-008, ADR-009, ADR-012 (`dataflow-index-publication`) | `doc_key` ↔ `url_key` for the generation guard; the claim-projection change classes for the extraction base and witnesses; the `host_key` owner | ADR-021 §2, §5; ADR-023 §2; ADR-025 §1 |
| INV-2 owner (`dataflow-index-publication`) | The ER and truth scope of "the same under every legal schedule" | ADR-022 §3 |
| ADR-050 | The per-surface usage preferences that govern `web_public` display | ADR-021 §4 |
| ADR-066, ADR-067 | Lint "statement" and "KE claim"; list "3×10¹¹ claims" as a superseded recitation | ADR-021 §6 |

---

## Open questions

Returned as `q_candidates` (G2; drafting proceeds on the defaults under Q-26):
1. **Q-C (OQ-172, OQ-221, Y6-X9): licence-limited vendor facts.**
   - *Default (ADR-023 §5):* they may corroborate but never carry a public statement. They are never cited and never a ranking or Resolve feature, and are usable in filters only with an explicit `filter_use` grant.
   - *Fallback:* no corroboration, with blocking use only.
2. **Q-G (OQ-224): publishing KE quality estimates.**
   - *Default (ADR-024 §6):* internal only at C0. A C2 candidate must carry INV-102's fields and publish eval estimates only.

Non-operator, for plane rows:
- the PROPOSED alias-dictionary parameters (k = 8, ambiguity floor 0.05, hot ambiguity ≤ 3, hourly deltas), measured in v0;
- the cosmetic claim-projection share of refreshes (REQ-F2-24 extension);
- the claim-projection-identical share for source-level witnesses.

No new §Q candidate beyond the two above. No item contradicts a ruled HD or §Q (no Q-25 interrupt).

## Spec requirements emitted

None new. This cluster amends existing requirements only (§3.7), so no `REQ-X2-*` ids collide across the nine X2 clusters. Every amendment's acceptance hook is the amended REQ's own.

## Register deltas

- **Conflicts:**
  - CF-097, CF-101, CF-098 → resolved by ADR-021 (Proposed).
  - CF-001 → resolved (HD-1; dated fidelity note in ADR-021 §7).
  - CF-103, CF-104, CF-105 → resolved by ADR-022.
  - CF-109, CF-108 → resolved by ADR-023.
  - CF-117, CF-118, CF-119, CF-120 → resolved by ADR-024.
  - CF-100, CF-102, CF-111 → resolved by ADR-025 (DI deltas to ADR-054).
- **Open questions:**
  - OQ-164 → answered (ADR-021). OQ-188, OQ-114 → answered (ADR-022). OQ-200 → answered (ADR-023). OQ-225 → answered (ADR-024). OQ-174 → answered (ADR-025).
  - OQ-059 → closed against Q-38 (G1 B8).
  - OQ-172, OQ-221 → working default recorded (ADR-023 §5); G2 (Q-C). OQ-224 → working default recorded (ADR-024 §6); G2 (Q-G).
  - Annotate OQ-219 with ADR-022 §5's hourly deltas.
- **Contracts:**
  - CT-186 merged into CT-119 (one row; F3 owner).
  - CT-169 subsumed by CT-183.
  - CT-167 amended (source key, `license_class`, witness key).
  - CT-178 adds the `filter_use` flag and the `web_public` and `internal_only` classes.
  - CT-179 gets the extraction base.
  - CT-181, CT-213 amended.
  - CT-193 and CT-197 ratified.
  - Owners fixed: CT-171 = F4, CT-173 = F2, CT-185 = F3 (F5 host).
  - CT-203 (`ke-boundary`) field renamed to `regret_lower_bound`.
- **Invariants:**
  - INV-70…78, 80…95 and 101…106: status "confirmed end to end by X2 (ke-internal)", with "yes with ADR" rows naming the ADR (§5).
  - INV-81 text: "≥ 2 CT-193 structural groups".
  - INV-2: ER and truth scope (owner `dataflow-index-publication`).
- **Glossary:** claim (per-source), statement, witness (evidence row), source-level witness, claim emission, claim version, slot, structural copy group (breadth unit), `web_public`, `filter_use`, `regret_lower_bound`, keyed mint, id registry (never-delete).
- **Design inputs:** every row in ADR-025 §5, as DI deltas to ADR-054.
- **Risks** (new candidates):
  - (i) the sidecar's witness supply depends on ADR-031; currency stays pessimistic until it is carried;
  - (ii) the id registry grows without bound (≈ 3×10⁹ entries plus history);
  - (iii) licence-limited corroboration tips public statuses (pending Q-C).
