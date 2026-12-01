# ADR-074: EU de-scope (Q-43(c)): no EU region, residency, region-pinned tenancy or EU-law requirement; the second region is us-east4

- **Status:** Accepted (review gate, Q-44, 2026-11-30; open defaults ruled)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X7
- **Requirement ids:** REQ-X7-01, REQ-X7-02, REQ-X7-03, REQ-X7-04; withdrawn: REQ-A3-18, REQ-A4-05, REQ-B1-56, REQ-I1-31, REQ-J2-12, REQ-J2-13, REQ-K4-06; amended: the 29 ids in point 7; INV-10 (amended), INV-8, INV-148, INV-173
- **Spec:** Part III (§III.13 regions and replicas; §III.14 INV-10); Part I (§I.6.13); Part XI (§XI.1, §XI.2); Part XII (§XII.2 reliability, §XII.3 security and compliance, §XII.4 cost); Appendix F (Exa crosswalk evidence row); the full per-anchor list is `66_X7` §6

## Context

**The ruling.** At G2 the operator ruled: "We should drop the EU from the requirements and spec entirely" (Q-43(c)). There is no EU region, no EU data residency, no EU-pinned tenants, no EU voters and no EU spillover, and GDPR- and EU-law-specific requirements are withdrawn. This is a product-scope decision, not a conclusion that EU law cannot apply: GDPR Art. 3(2) can reach a non-EU service that offers its services to people in the EU or monitors them, wherever its servers are. Whether any non-US law reaches the service as designed is a question for counsel. The coordinator's defaults inside the ruling, open to the operator:

- the second region becomes a US region, us-east4, so the region-loss posture (ADR-056) and the removal quorum (ADR-048) keep working;
- erasure and takedown stay, under US law (CCPA/CPRA, the California Delete Act, DMCA, 18 U.S.C. §2258A) and product policy;
- Exa's disclosed EU replica appears only as an Appendix F evidence row, marked not adopted.

Q-43(a) puts the home region in us-central1 on GCP, and ADR-075 (X6) re-prices after this ADR. Q-43(e) moves the ADRs to Accepted once X6 and X7 have amended the affected ones.

**How the EU entered the design.** `66_X7` §2 classifies each touchpoint. There were three routes:

- **Topology.** HD-10's replicated read region was the EU, after Exa's EU replica (`04_A4` F18; CL-013, CL-041). The design sizes and specifies its 2 index replicas, its read GPUs, its `h_min`, its surge groups, its spillover role and its 2 quorum voters (ADR-016, ADR-019, ADR-034, ADR-048, ADR-056).
- **Residency.** A team's region was fixed at creation. Keys were region-pinned, with `403 REGION_MISMATCH` and region bundles, and a pinned request was refused rather than failed over. Pinned teams never wrote back home, and residency teams defaulted to ZDR (`51_J2` §5.7–§5.8; REQ-A3-18, REQ-A4-05, REQ-B1-56; INV-10).
- **EU law.** The design cited GDPR Arts. 9, 12(3), 16, 17, 19, 21 and 33, DSM Art. 4(3), AI Act Art. 53(1)(c) and Google v CNIL (`54_K3` F5–F7; `28_E5`; `14_B3`).

**The US-law evidence.**
- `54_K3` read 17 U.S.C. §512 (F4), the Delete Act and its DROP lists (F8), and 18 U.S.C. §2258A (F9).
- X7 read the California Attorney General's CCPA page (`66_X7` F1). Its points:
  - the right to delete covers "personal information they collected from you";
  - "Personal information does not include publicly available information";
  - consumers may ask a business "to correct inaccurate information that they have about you".
- The statute text was not readable here: leginfo returned HTTP 403, and the CPPA PDF could not be extracted. So `66_X7` F1 is the AG's summary (E2-class), not the statute.

## Decision

**1. Topology: two US regions (REQ-X7-01).**
- The home (write) region is us-central1 (Q-43(a)). The second region is us-east4, a full read region. It has its own index replicas (min 2), read GPU pools (min 8), KE replicas, a warm-tier replica, region-local live-fetch egress, and the content store for the served set. Segments, content packs and claim rows are replicated to it from home.
- Sizing is unchanged. The worksheet keeps `regions_read` 2, `region_share_primary` 0.85, `min_replicas_secondary` 2, `h_min_secondary` 2 and `gpu_min_secondary` 8. Their labels and rationales are re-based (`66_X7` §5), and X6 re-prices.
- Exa's EU replica appears only as an Appendix F evidence row, marked "not adopted (Q-43(c))" (REQ-X7-04).

**2. No team is pinned; routing is by team affinity (REQ-X7-02).**
- The front door maps each team to a preferred serving region by a stable hash, weighted by `region_share_primary` (15% to us-east4 at the design point). Affinity keeps a team's cursors, pins and caches in one region. It is a routing parameter, not residency.
- A request carrying a region-scoped read-set token, cursor or pin goes to its issuing region (INV-10).
- Home-only operations go home whatever the affinity. Snapshot is one (ADR-007 D2).
- Failover is request-level at the front door (ADR-056). On a region loss, its affinity traffic moves to the survivor, and region-scoped tokens from the lost region are refused (INV-8).
- **Withdrawn:**
  - the team region fixed at creation;
  - region-pinned keys and `403 REGION_MISMATCH`;
  - region bundles and the residency variant (SC-025);
  - residency canaries and residency tests;
  - ZDR by default for residency teams;
  - the region/residency LLM price multiplier;
  - EU-pinned C3 embedding capacity (OQ-146).
- **Kept:** `403 FEATURE_NOT_IN_REGION` remains the refusal for a home-only operation that reaches another region (ADR-041 item 4).

**3. INV-10 is amended to region-bound execution.**

> **INV-10. Region-bound execution.** A request executes within one region: its index, model, KE and live-fetch work never crosses regions, and failover is request-level at the front door, never inside a request. Read-set tokens, pins, cursors and region-scoped suppressions are region-bound; presenting one in another region is refused.

- The residency half (a region-pinned tenant's confinement, refuse-not-fail-over) is withdrawn. B3's half is kept.
- The citations of INV-10 as "no cross-region fallback inside a request" stay valid (ADR-005, ADR-030 §3, ADR-034 item 3, ADR-072).
- **INV-8** drops "residency is never failed over".
- **INV-148** and **INV-173** drop the residency words from their failure modes. INV-173's region confinement of opt-in evaluation data stays, as data minimisation (ADR-064).

**4. The region-loss posture and the removal quorum keep working (ADR-056 and ADR-048 amended).**
- **Home loss.** The system enters FROZEN mode. us-east4 serves all home traffic as degraded spillover under J1's ladder, with a floor for its own affinity traffic. No pinned tenants are refused. The 99.9% target stands. The 99.99% upgrade path becomes sizing us-east4 to home peak, not adding a third region (X6 re-prices).
- **Second-region loss.** Its affinity traffic fails over to home at request level (headroom: OQ-374).
- **Quorum.** 2 home voters, 2 us-east4 voters, and a witness in a third US location: the DR storage region, us-west1 (Oregon; named by ADR-075). All three sites are in the US, so the witness-jurisdiction clause collapses and the quorum adds no cross-border transfer.

**5. Live fetch and demand stay topology rules (ADR-002 D1 and ADR-006 D5 re-based).**
- A live fetch executed in us-east4 fills only T6, and read-region executions contribute nothing to CT-018 and CT-107.
- Residency no longer forbids write-back from the second region. It stays off at C0 to keep one writer and no cross-region write path, and ADR-002's staleness trigger restores it (`66_X7` q-candidate 2).
- Demand-derived URL admission counts distinct non-ZDR teams. "Non-pinned" is dropped.

**6. Legal bases: US law and product policy.**

| Basis or rule | Was | Now |
|---|---|---|
| `erasure`, crawled public pages | GDPR Art. 17; global by Google v CNIL | **Product policy**, applied globally: both regions are in the US, and the design has one erasure scope (ADR-052). The CCPA right to delete covers personal information collected from the consumer and excludes publicly available information (`66_X7` F1) |
| `erasure`, account and tenant data | GDPR | the CCPA right to delete (`66_X7` F1) |
| `erasure` from deletion lists | the Delete Act (already US) | unchanged: a C2 extension, off by default (ADR-053 §7) |
| `erasure:objection` sub-basis | GDPR Art. 21 | a product-policy objection. The CT-071 enum is unchanged (frozen, Q-38 C6) |
| correction routed to a claim-scope objection | GDPR Art. 16 | product policy. The CCPA right to correct concerns personal information (ADR-051) |
| `legal_takedown` | 17 U.S.C. §512 | unchanged |
| `csam` preservation | 18 U.S.C. §2258A | unchanged |
| RM0 ≤ one month hard | GDPR Art. 12(3) | a product commitment, value unchanged (REQ-K3-05) |
| public-interest review at intake | GDPR Art. 17(3)(a) | product policy (ADR-052 §4) |
| recipient enumeration ≤ 24 h; the reserved `removal.applied` event | GDPR Art. 19 and Art. 33's 72 h | product policy. The 72 h breach-notice figure leaves the spec (`66_X7` §6, §XII.3.3) |
| AI-use and TDM reservations exclude generative use and KE extraction | DSM Art. 4(3); AI Act Art. 53(1)(c) | product policy (ADR-050, ADR-053 §6). INV-193 is unchanged |
| no `special`-sensitivity predicates on shared persons | GDPR Art. 9 | product policy (REQ-K3-12) |
| `region_scope` on CT-071 | erasure mapped to a jurisdiction | reserved: both regions are in the US, and the design has one erasure scope (ADR-052 §2) |

REQ-X7-03 makes the basis table carry these citations.

**7. REQ dispositions.**
- **Withdrawn** (each source line is marked removed): REQ-A3-18, REQ-A4-05, REQ-B1-56, REQ-I1-31, REQ-J2-12, REQ-J2-13 and REQ-K4-06.
  - REQ-A4-05's topology half is re-emitted as REQ-X7-01.
  - REQ-J2-13's topology half lives in ADR-002 D1 and in REQ-C6-12 as amended.
- **Amended.** The source notes are frozen, so the spec patch folds these texts verbatim and marks each "*Amended by ADR-074*". Only the changed clause is shown.

| REQ | Amended clause |
|---|---|
| REQ-C2-10 | "ZDR and region-pinned traffic contribute no per-document rows" → "ZDR traffic and read-region executions contribute no per-document rows (ADR-006 D5)" |
| REQ-C6-12 | "Region-pinned flights write only to the region-local cache" → "Flights executed outside the home region write only to the region-local cache (ADR-002 D1)" |
| REQ-C6-23 | "excluding ZDR and region-pinned traffic" → "excluding ZDR traffic and read-region executions" |
| REQ-E3-08 | acceptance "a cold EU encoder" → "a cold second-region encoder" |
| REQ-E3-11 | "Pinned tenants never fall back cross-region, and unpinned failover is request-level at the gateway shell" → "Failover is request-level at the gateway shell (INV-10)". Acceptance → "the second-region-encoder-down test serves lexical contingencies with notices or fails requests over at request level" |
| REQ-E4-26 | "residency policy filters" → "the replication policy filters" |
| REQ-H5-27 | "excluding ZDR and region-pinned traffic" → "excluding ZDR traffic and read-region executions" |
| REQ-I4-11 | acceptance "a residency test" → "a cross-region payload audit (only amounts and ids cross)" |
| REQ-I4-20 | "ZDR and region-pinned calls" → "ZDR calls". Acceptance "residency and ZDR routing tests" → "ZDR routing tests" |
| REQ-I4-30 | "Region-pinned jobs never fail over across regions" is deleted, and so is the acceptance's "a residency test" |
| REQ-I5-25 | "with ZDR and region-pinned tenants excluded" → "with ZDR tenants excluded" |
| REQ-J1-02 | "region and team-state refusals (S4)" → "team-state refusals (S4)". Acceptance "a `REGION_MISMATCH` or `TEAM_BLOCKED` request" → "a `TEAM_BLOCKED` request" |
| REQ-J1-25 | acceptance "the residency test (REQ-A4-05) extended to the meter log" → "a cross-region transfer audit of the meter log: no raw event leaves its region" |
| REQ-J2-16 | the residency sentence (as ADR-041 item 5 amended it) and the acceptance's "a residency test" are deleted |
| REQ-K2-09 | "Residency and ZDR canaries" → "ZDR canaries" |
| REQ-K2-22 | "(2 home, 2 EU, 1 witness)" → "(2 home, 2 second-region, 1 witness in a third US location)". Acceptance "no EU replica" → "no second-region replica" |
| REQ-K2-24 | whole text → "No team is pinned to a region. On a region loss, traffic is steered to the surviving region with J1's shedding ladder and a floor for the receiving region's own affinity traffic. *Acceptance:* the home-loss and second-region-loss drills." |
| REQ-K3-33 | "non-ZDR, non-pinned teams" → "non-ZDR teams" |
| REQ-X1-07 | acceptance "the EU binds M_A" → "the second region binds M_A" |
| REQ-X1e-03 | acceptance "the EU binds M_A" → "the second region binds M_A" |
| REQ-X1e-04 | acceptance "after the EU cutover" → "after the second region's cutover" |
| REQ-X1e-05 | acceptance "EU T0 update holds" → "second-region T0 update holds" |
| REQ-X2-13 | acceptance "a below-k, ZDR, pinned and read-region fixture" → "a below-k, ZDR and read-region fixture" |
| REQ-X2-14 | whole text → "Snapshot is served only in the home region: the front door routes Snapshot operations home, and a Snapshot request that reaches another region is refused before metering. Second-region pins register their roots with that region's content store. *Acceptance:* a read-region Snapshot fixture is refused unmetered; a Snapshot call from a team with second-region affinity is served at home; a second-region pin survives home-region GC." |
| REQ-X2-30 | acceptance "the EU on M_A" → "the second region on M_A" |
| REQ-X2-48 | acceptance "EU N−1" → "second-region N−1" |
| REQ-X2-59 | acceptance "no EU replica fails closed" → "no second-region replica fails closed" |
| REQ-X2-84 | "In the region-pinned variant" → "In the read-region variant" |
| REQ-X4-36 | "S5 for the read region, the removal quorum and residency" → "S5 for the read region and the removal quorum" |

- **Kept, with the rationale re-based and the text unchanged.** REQ-K3-05, REQ-K3-07, REQ-K3-12, REQ-K3-13, REQ-K3-16, REQ-K3-31, REQ-K3-32, REQ-C3-19, REQ-K1-19 and REQ-F6-13 (point 6).

**8. Amended ADRs.** Each carries `- **Amended by:** ADR-074 (Q-43(c), EU de-scope)` and is still Proposed.

| ADR | What changed |
|---|---|
| ADR-002 | The title drops "region-pinned". D1 rests on the execution region alone, and the pinned-team facts and the INV-10 residency reason are withdrawn. Second-region write-back becomes an unadopted alternative with a staleness trigger |
| ADR-005 | "EU partition floor" → read-region partition floor (title and text). Regional egress is re-based on region-bound execution |
| ADR-006 | D5: the pinned clause is dropped, and the read-region exclusion stays as topology. Admission counts non-ZDR teams. Revisit trigger |
| ADR-007 | D2: second-region pins. The front door routes Snapshot home, and refusal happens only on misrouting or home loss. The EU Snapshot-demand trigger is dropped |
| ADR-015 | Inter-region transfer; the second-region link trigger |
| ADR-016 | EU → second region (us-east4) throughout. Item 5 applies to every tenant, because none is pinned |
| ADR-017 | The timeline's second-region transition |
| ADR-019 | The read-pool table column becomes Secondary (us-east4); the DI ids use `_secondary` |
| ADR-028 | Second-region spillover and KE joins |
| ADR-034 | `h_min(secondary)`. The EU-pinned clause is replaced by steering to the primary. Title |
| ADR-036 | The heavy sub-pool split label |
| ADR-041 | S4 drops `REGION_MISMATCH`, and `FEATURE_NOT_IN_REGION` gets new retry text. Item 5's residency rule becomes a regional rule: per-key aggregates replicate home and one home read model serves usage. Dashboard, alternatives, trigger |
| ADR-043 | Second-region jobs; "data minimisation" replaces the INV-10 citation |
| ADR-047 | Item 6: residency teams are withdrawn, and the ZDR refusal of Websets stays |
| ADR-048 | Voters: 2 home + 2 us-east4 + a witness in a third US location. The jurisdiction clause collapses. Alternative (f) |
| ADR-050 | The usage-gate row: TDM reservations are honoured as product policy. Revisit trigger |
| ADR-051 | Data-subject corrections become product policy, with the CCPA note |
| ADR-052 | The basis becomes product policy plus the CCPA and the Delete Act. Region scope is reserved. The public-interest review, stored outputs, alternative (d) and the trigger change |
| ADR-053 | Item 2 (recipient notice) and item 6 (the AI-use mapping) become product choices. Context, consequences, alternatives and trigger follow |
| ADR-056 | Title. Second-region spillover, with no pinned refusal. Second-region loss fails over home. The 99.99% path is to size us-east4 |
| ADR-061 | Judges: no residency question; eval logs are judged in their region |
| ADR-064 | The opt-in eval log stays in the region where it was recorded (data minimisation) |
| ADR-070 | Revisit trigger: the AI-use mapping, not TDM law |
| ADR-072 | (c) Region: region-bound execution |

**9. Registers.** `66_X7` §Register deltas lists every CT, INV, CF, OQ, RK, DI, SC and glossary change. The coordinator folds them; this ADR edits no register.

## Consequences

**Good.**
- **One topology.** There are two US regions and no pinning. The residency-only mechanics leave S5: pinned-key checks, `REGION_MISMATCH`, region bundles, residency canaries and the refusal paths.
- **Failover gets simpler.** Every request can fail over, and intra-US latency makes spillover cheaper for clients than a transatlantic hop.
- **One country.** The removal quorum's three sites sit in the US, and erasure has one scope.
- **X6 prices the same topology.** Sizing is unchanged, so X6 re-prices it in one pass (ADR-075; worksheet v3).

**Bad.**
- **Fidelity.** Exa's EU residency product (CL-030, CL-041, CL-639) is not cloned. Appendix F records the divergence.
- **Correlated outages.** Both serving regions are in the US, so a correlated US-wide event is not covered. That was already true for writes.
- **Lost signal.** Second-region traffic (≈ 15%) feeds neither live-fetch write-back nor demand. That is a topology choice, revisitable through ADR-002 and ADR-006.
- **Erasure rests on policy.** Erasure of crawled public pages rests on product policy, not statute, so its scope and clocks are commitments the program chooses. A US law the program has not read, beyond California's, could later add duties, and so could a non-US law if counsel finds one reaches the service.
- **Coincident peaks.** US peaks coincide across the two regions, so N14's ≈ 9% of home peak is the operative spillover figure. N14 never counted a time-zone offset, so nothing is lost relative to the EU case.

## Alternatives considered

- **Keep an EU region as an optional C3 tier.** Rejected by the ruling.
- **One region only.** Not adopted (the coordinator default): ADR-056's posture and ADR-048's quorum need a second region.
- **The second region as a pure warm standby (0% of traffic).** Not adopted: its failure paths go unexercised and its caches stay cold (`66_X7` q-candidate 1).
- **A latency-based geographic split** (≈ 40–50% to the east). Not adopted at C0: it re-sizes the second region. The routing weight is a parameter (`66_X7` q-candidate 1).
- **Keep region pinning as a generic US residency product.** Rejected: no requirement or customer asks for it, and it brings back `REGION_MISMATCH`, region bundles and refusal paths.
- **Withdraw the EU-motivated practices too** (AI-use reservations, the public-interest review, the one-month clock, special categories, 24 h enumeration). Rejected: each is good practice with a US or product rationale.
- **Restore second-region write-back now.** Not adopted at C0 (ADR-002 D1; `66_X7` q-candidate 2).

## Revisit trigger

- A decision to serve customers under EU law, or to open an EU or any other non-US region, or a finding by counsel that EU or other non-US law reaches the service as designed. Restore a regional basis table, `region_scope`, and a residency design if needed.
- A customer contract or a US law requires data residency or region pinning.
- Counsel finds a US federal or state duty to delete or correct publicly available information (beyond the California texts read), or finds that the program is a data broker (ADR-053 §7).
- The operator overrules a coordinator default within Q-43(c), or one of `66_X7`'s q-candidates.
- ADR-002's second-region staleness trigger or ADR-056's spillover trigger fires.
