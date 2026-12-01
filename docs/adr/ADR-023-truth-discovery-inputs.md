# ADR-023: Truth-discovery inputs: structural copy groups as the breadth unit (merge and profile rules), the freshness sidecar, licence-limited vendor facts (Y6 Q-C)

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-F1-13, REQ-F3-11, REQ-F3-32, REQ-F4-01, REQ-F4-03, REQ-F4-13, REQ-F4-15, REQ-F4-17, REQ-F4-24, REQ-F4-25, REQ-F2-25, REQ-F5-33
- **Spec:** Part VII (Knowledge Engine: entity resolution, truth discovery, serving read rules); Part III (the `14_B3` D4 read-set clause and the D10 retention clause for the sidecar)

## Context

**Reconciles:** CF-109, Y6-X5 (Y6 §9.4 X-5), OQ-200, CF-108, OQ-172, OQ-221, Y6-X9 (Y6 §9.4 X-9; operator candidate Y6 §9.1 Q-C). OQ-200's B2 rows (CF-111) are folded by ADR-025. Y6 §9.2 lists "structural copy groups as F3's breadth unit; lane L10; the freshness sidecar and `INFERRED_TRANSITION`" as one coordinator adoption.

1. **Breadth unit (CF-109, Y6-X5).** `31_F3` counts breadth over "independent provenance groups", which F3 defines as distinct hosts. It uses that count in two rules:
   - the merge rule (`31_F3` D5.2 iii: ≥ 2 groups or one hard link; INV-81);
   - the profile rule (`31_F3` D1 failure mode: an alias or domain joins an entity's matching features only with ≥ 2 groups or a strong key).

   Distinct hosts can be copies: D3 near-duplicate clusters, mirrors, syndication, resold registries. `32_F4` D2 layer (i) defines **structural copy groups** (CT-193, `groups@g`) without reading any truth output. Group ids are keyed on origins, so they are stable across D3 cluster generations (`32_F4` §4.2).
2. **Fact currency (CF-108).** REQ-F1-13 forbids bumping `rev` on witness-only evidence, and statement fields are MVCC-versioned. Truth needs currency at read: `P_now = P × exp(−λ_p · (now − held_through))` (`32_F4` D5.6). `32_F4` proposes a daily **freshness sidecar** outside statement MVCC, plus `bound_basis = INFERRED_TRANSITION` for the before/after bounds it infers (`32_F4` D5.3).
3. **Witness supply (Y6 §9.4 X-12, a synthesis inference).** `held_through` advances only when an unchanged page is re-observed. If FC-1 carries only payload-changing upserts, those witnesses arrive only through E2's optional `reobserve` op (CF-087: ≤ 17,847/s).
4. **Licence-limited vendor facts (OQ-172, OQ-221; Y6 Q-C).** Four notes apply consistent hedges and wait for one ruling:
   - `30_F2` D9 and q-candidate 1;
   - `31_F3` §3 ("may support resolution … but never appear in Resolve's features");
   - `32_F4` D10.5 and REQ-F4-17;
   - `33_F5` OQ-F5-10 and REQ-F5-33 ("used in filters only with an explicit `use` permission").

   Walk (b) carries a worked case: a vendor-only `revenue_annual` that cannot be accepted publicly (`58_X1_walkthroughs/X1b_entity-answer.md`, K2; open question 3). Neither Q-39 nor Q-41(f) names Q-C. Under Q-26, drafting proceeds on the working default, and G2 rules.
5. **Lane L10.** No registered lane measures input committed → statement committed (`32_F4` D8.4; Y6 §9.4 X-2).

## Decision

1. **CT-193 structural copy groups are F3's breadth unit, in both rules.**
   - **Merge rule** (amends `31_F3` D5.2 iii, REQ-F3-11 and the INV-81 text): "≥ 2 **distinct CT-193 structural groups** contribute cross support, or one hard link".
   - **Profile rule** (amends `31_F3` D1): an alias or domain enters an entity's matching features only with ≥ 2 distinct CT-193 groups or a strong key.
   - The alias dictionary's priors count by the same groups (ADR-022 item 5).
   - **F3 reads only layer (i)** (`groups@g`): same `source_key`, host-template key, D3 cluster origin, host family and declared lineage (`32_F4` D2.1). It never reads layer (ii) statistical dependence (CT-194, F4-internal), trust or statements. The F3 → F4 dependency stays one-way (`31_F3` D1.5), and REQ-F4-03's lint covers it.
   - **Version binding.** Each ER decision records the `groups@g` it read. A new `groups@g` activation does not re-test committed merges. It applies through normal triggers and in full at the next weekly ER base (`31_F3` D9).
   - **Unchanged.** Tenant, `agent_job` and self-asserted evidence never satisfy breadth on their own (REQ-F3-32).
2. **The freshness sidecar (CT-197; F4 owner) sits outside statement MVCC.**
   - **Row:** `(statement_key, held_through_day, witness_groups_last_30d)`. It is built daily from witness aggregates as part of KE base promotion (`14_B3` D8 step 5).
   - **No version churn.** Re-witnesses and elapsed time write no statement version and bump no `rev` (REQ-F1-13 and REQ-F4-15 stand unchanged).
   - **Reads** (adds a clause to `14_B3` D4). A read bound at `K = (ts, D)` (ADR-028) uses the newest sidecar base ≤ `ts`. Currency is therefore reproducible at day granularity, and the read set needs no new field.
   - **Consumers.**
     - F5 computes `P_now` and returns `unknown(reason = stale)` below τ_p.
     - H5 renders `lastCorroborated` from the sidecar, in `extended` only.
     - F6 calibrates `P_now` through re-verification audits (ADR-024).
   - **Retention** (adds a clause to `14_B3` D10). Sidecar bases are retained at least as long as KE bases (7 days, `14_B3` D8), so every retained K or base pin finds its sidecar.
   - **Rebuildability (INV-75).** The sidecar is a projection rebuildable from witness rows at a cut, provided `evidence_full_days` (30) ≥ the sidecar window (30 days). The worksheet (ADR-054) keeps that inequality, and after compaction the retained last witness still yields `held_through`.
   - **Witness supply.**
     - A re-observation that triggers **no claim extraction** is recorded as one **source-level witness** `(source_key, day, obs_id)`, never as per-claim evidence rows. That covers byte-identical observations, and observations whose claim projection is identical under ADR-009. The daily build expands the witness to the source's active claims.
     - At the design point the byte-identical part alone is ≈ 1.54×10⁹ refreshes/day ≈ 1.8×10⁴/s ≈ 25 GB/day at 16 B per row (E5, from `refresh_per_day × identical_refresh_fraction`, `30_F2` N3). That matches CF-087's `reobserve` ceiling of ≤ 17,847/s.
     - The claim-projection-identical part is an unmeasured share of the further ≈ 2.31×10⁹ non-material refreshes a day. The upper bound is ≈ 4.5×10⁴/s and ≈ 62 GB/day.
     - Observations whose claim projection changed already reach F2, which writes evidence-only rows for their unchanged blocks (`30_F2` D6.3).
     - A source-level witness on a contested slot, or one inside an open transition window, also enqueues a `rewitness` work item (CT-200; `32_F4` D5.7, ≈ 5% of witnesses).
     - Which feed carries re-observations (FC-1 `reobserve` or an equivalent) is ADR-031's. This ADR is the consumer requirement that decision must meet.
3. **`bound_basis` vocabulary** (CT-166 datatype; CT-170 field): `STATED`, `SOURCE_DATED`, `INFERRED_TRANSITION`, `UNKNOWN`.
   - `INFERRED_TRANSITION` bounds are before/after bounds anchored on witnesses, never precise dates (INV-91; REQ-F4-13).
   - An erratum (a source correcting its own value, X1-G-18) must not produce an `INFERRED_TRANSITION` history. ADR-051 rules on the erratum signal and the `rule = correction` policy (CT-191).
4. **Lane L10 semantics** (registered by ADR-059).
   - **Start:** `t_ke_commit` of an input change that alters some slot's inputs: an assertion set, a membership or redirect decision, or a withdrawal.
   - **End:** `t_ke_commit` of the statement version, or of the no-op decision, that reflects it.
   - **Population:** online-lane slot evaluations. The `rewitness`, `backfill` and `bulk` lanes are reported but have no SLO.
   - **Targets** (PROPOSED, REQ-F4-25): p50 ≤ 5 s, p99 ≤ 60 s.
   - **Structural changes** commit inside F3's transaction and are measured on L9 (ADR-022).
   - **Chain:** L8 → (L9) → L10 → L6 (→ L7).
5. **Licence-limited vendor facts: the working default (Y6 Q-C; for G2 to ratify).** The licence flags of CT-178 compile into `license_class` (ADR-021 item 4), and the read-time rules are:

   | Flag state | Resolution (F3) | Truth (F4) | Public statement | Citation and explanation | F5 filters and ranking |
   |---|---|---|---|---|---|
   | `derive_facts = false` | no use | no weight | — | lineage only | no use |
   | `derive_facts = true`, `display_value = false` | blocking keys only; never a Resolve feature or output | may add weight (corroborate) | `accepted` requires ≥ 1 active, displayable, unsuppressed support (REQ-F4-17; INV-92). A licence-limited support alone yields at most `unknown` | never cited (REQ-F4-24); omitted from every external `Explain` view | never a ranking feature; usable in a filter **only if** the licence grants the new flag `filter_use`. Otherwise the value is invisible to predicates (reads `unknown`, INV-15) |
   | `display_value = true` | as any claim | as any claim | as any claim | cited with `attribution_required` honoured | as any claim |

   - **The new flag.** `filter_use` joins CT-178's compiled flag set. A filter over a hidden value discloses that value through result membership, so this permission must be granted explicitly (REQ-F5-33).
   - **Fallbacks if G2 rules otherwise.** "No corroboration": licence-limited claims keep blocking use only, and F4 gives them zero weight. "Display allowed for internal tenants": a `tenant_only` overlay (C3) carries the claims. Either fallback changes rule tables only. Schemas and contracts stay as they are.

## Consequences

- **Good.**
  - Two scraper hosts that copy one profile no longer count as two independent groups, for merges or for profile features. That is the identity-hijacking and bridge defence of `31_F3` D13.5, made consistent with F4's copy model (INV-88).
  - Fact currency costs no statement versions. A 30-day recrawl series of an unchanged page writes zero statement versions (REQ-F4-15 acceptance), and stale values surface as `unknown(stale)` instead of silently ageing.
  - Source-level witnesses cost ≈ 25–62 GB/day, about a tenth of what per-claim rows would cost.
  - The licence rule table gives one answer that every plane applies the same way.
- **Bad.**
  - Currency is reproducible only at day granularity. An as-of read inside a day sees the previous day's `held_through`.
  - The sidecar depends on a witness feed that ADR-031 has not yet ruled. Until it does, `held_through` advances only on changed pages, so currency is pessimistic: values on stable pages decay toward `unknown(stale)`. The fail-safe direction (INV-8) is acceptable, but coverage drops.
  - Groups versioning adds `groups@g` to F3's decision inputs, and so to its replay keys.
  - Corroboration by licence-limited facts lets a value that no one may see tip a public status. G2 may refuse that, at the cost of fewer accepted statements.

## Alternatives considered

- **Breadth unit:**
  - (a) distinct hosts (F3 as written). Copies count as independent.
  - (b) F4's full dependence model (layers i + ii). That feeds truth-derived statistics back into identity, which breaks the one-way F3 → F4 dependency.
  - (c) CT-193 structural groups only (chosen).
- **Currency:**
  - (a) bump statement versions on every witness. That is the churn REQ-F1-13 forbids.
  - (b) MVCC per witness on a separate column. ≈ 1.36×10⁵/s more MVCC versions.
  - (c) a daily sidecar base outside MVCC (chosen).
- **Witness supply:**
  - per-claim evidence rows for identical refreshes (≈ 10 claims per document → ≈ 1.8×10⁵/s);
  - source-level witnesses (chosen);
  - no witnesses for identical refreshes, which leaves currency pessimistic.
- **Licence-limited facts:**
  - (a) internal to resolution only, with no truth weight;
  - (b) corroborate but never carry (chosen default);
  - (c) treat them as displayable for truth and filters. That breaches CT-178's terms.

## Revisit trigger

Reopen this decision if any of these happens:
- G2 rules on Q-C differently from item 5.
- ADR-031 rules that re-observations of byte-identical documents are not carried. Then item 2's witness supply must be re-derived, and currency stays pessimistic.
- F6's re-verification audits show `P_now` mis-calibrated by more than 0.05 on any family slice (`34_F6` D9).
- The share of `unknown(stale)` reads on accepted statements exceeds 5% while re-verification finds them still true.
- A `groups@g` activation changes the breadth verdict on more than 0.1% of committed merges in the weekly ER base diff.
