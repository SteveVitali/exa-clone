# 66_X7 — EU de-scope (Q-43(c))

**Stream:** X
**Ledger rows covered:** X7
**Researched:** 2026-11-30
**Author:** X7 row worker (Claude Opus 5.5)
**Depends on notes:** `04_A4`, `03_A3`, `14_B3`, `17_C3`, `20_C6`, `26_E3`, `28_E5`, `51_J2`, `53_K2`, `54_K3`, `55_K4`, `58_X1`, `59_X2`, `62_X5`; ADR-002…ADR-073; `Y11`, `Y13`; the capacity worksheet v2 (`docs/design/capacity/`)
**Confidence overall:** high for the inventory and the topology re-base, which are mechanical and grep-verified. Medium for the US legal re-basing: one regulator page was read, and the statute text was inaccessible (F2).

## Verdict

The EU is out of the requirements, the ADRs and the worksheet. This is a scope decision by operator ruling (Q-43(c)), not a conclusion that EU law cannot apply: GDPR Art. 3(2) can reach a non-EU service that offers its services to people in the EU or monitors them, wherever its servers are. Whether any non-US law reaches the service is a question for counsel. The patch phase has an anchor-by-anchor list (§6) to take it out of the spec.

- **Topology (class iii).** The second region is us-east4, and its sizing is unchanged. `regions_read` = 2, the 15% share, 2 replicas, `h_min` 2 and 8 read GPUs all stay. ADR-056's region-loss posture and ADR-048's removal quorum therefore keep working with every site in the US.
- **Residency (class i).** Withdrawn: region-pinned tenancy, `REGION_MISMATCH`, region bundles, residency teams, residency tests and the residency price multiplier.
  - Seven REQs are withdrawn in their source notes.
  - 29 REQs are amended through ADR-074.
  - INV-10 is re-based from residency confinement to **region-bound execution**.
- **EU law.** Every GDPR, DSM and AI Act basis is withdrawn.
  - **Class (ii), kept as product policy:** the practices those laws motivated. These are AI-use reservations, the public-interest review, the one-month RM0 clock, the no-special-category rule and 24 h recipient enumeration.
  - **Class (i), dropped:** the 72 h breach clock.
  - **Erasure of crawled public pages** stays global, as a product-policy remedy. The CCPA's deletion right does not reach publicly available information (F1).
- **ADR-074** records all of it. 24 ADRs are amended in place, each with an `Amended by` line.

Five borderline calls go to the operator as q-candidates (§Open questions), each with a default that this note and ADR-074 already apply.

## 1. Findings and decisions

### F1 — The California Attorney General's CCPA page: deletion covers personal information collected from the consumer, personal information excludes publicly available information, and a right to correct exists

**Claim:** Under the CCPA as the Attorney General summarises it, the right to delete covers personal information a business collected from the consumer. Publicly available information is not personal information and is exempt from deletion. Consumers may ask a business to correct inaccurate information it holds about them.
**Status:** VERIFIED. This is the regulator's summary. The statute text is INACCESSIBLE (F2).
**Evidence class:** E4 upstream docs (regulator guidance)
**Evidence:** `https://oag.ca.gov/privacy/ccpa`, page "Updated on August 28, 2026". Quoted:
- "You may request that businesses delete personal information they collected from you" (§D.1);
- "right to delete personal information collected from them (with some exceptions)";
- "Personal information does not include publicly available information (including public real estate/property records)" (§A.3);
- the deletion exemptions list "Publicly available information" (§D.5);
- "You may ask businesses to correct inaccurate information that they have about you."
**Retrieved:** 2026-11-30T18:11Z (fetched immediately after the 18:11:24Z stamp)
**Implication for the spec:**
- Erasure of crawled public pages has no CCPA driver. It is a product-policy remedy (ADR-052 as amended).
- The CCPA's deletion and correction rights apply to account and tenant data the program collects from consumers.
- The Delete Act's DROP lists stay a separate statutory path (`54_K3` F8).
**Outline delta:** CORRECTS ADR-052 and ADR-051 (their GDPR basis); EXTENDS `54_K3` F3 and F8 (the US privacy basis).

### F2 — The CCPA statute text could not be read

**Claim:** The program has not read Cal. Civ. Code §§1798.105, 1798.106 or 1798.140.
**Status:** INACCESSIBLE
**Evidence class:** E4 upstream docs
**Evidence:**
- `https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CIV&sectionNum=1798.105` (also `…1798.106` and `…1798.140`) returned HTTP 403 Forbidden.
- `https://cppa.ca.gov/regulations/pdf/cppa_act.pdf` was fetched (453 KB, PDF 1.6, compressed streams), but no PDF text extractor was available, so the text was not read.
**Retrieved:** 2026-11-30T18:11:24Z
**Implication for the spec:** F1 rests on the Attorney General's summary. The spec cites the CCPA only through F1's three points and marks the legal reading as counsel's to confirm (q-candidate 3).
**Outline delta:** none

### F3 — The EU touchpoint inventory

**Claim:** The EU reaches the design through three routes: topology, residency and EU law. The counts:
- 24 ADRs;
- 7 REQs that exist only for residency, 29 REQs with an EU clause, and 10 REQs whose rationale was EU law;
- 5 worksheet rows;
- 5 invariant rows and 44 other register rows (8 CT, 4 CF, 17 OQ, 7 RK, 4 DI, 1 SC, 3 glossary), plus 13 claims;
- ≈ 190 spec lines in 14 Part files, after false positives are excluded.
**Status:** VERIFIED (generated by grep; the counts are reproducible)
**Evidence class:** E5 our analysis
**Evidence:**
- **The pattern.** Case-insensitive grep for `\bEU\b`, `europe`, `GDPR`, `Art. N`, `residency`, `region-pinned`, `pinned tenant/team`, `DSA`, `AI Act`, `DSM`, `TDM`, `CNIL`, `C-507`, `jurisdiction`, `Ireland`, `Schrems`, `adequacy`, `REGION_MISMATCH` and `region bundle`.
- **Where it ran:**
  - `docs/adr/`;
  - `docs/research/registers/`;
  - `docs/design/capacity/`;
  - `docs/synthesis/Y11_cross-cutting.md` and `Y13_system-synthesis.md`;
  - every note's `## Spec requirements emitted` section, including `docs/design/58_X1_walkthroughs/` and `59_X2_reconciliation/`;
  - `docs/spec_src/`.
- **False positives removed:**
  - "EU" meaning *execution unit*: H2; §IX.2; REQ-H2-21; DI-363; the glossary row "execution unit (EU)"; §XV.3's "EU limiter".
  - "residency" meaning a segment resident on a replica: INV-161; INV-164; Rule T; REQ-E5-08; the body of REQ-X1e-03; ADR-016 item 2.
  - "pinned" meaning version, schema, PSL or judge pins.
**Retrieved:** 2026-11-30, from repository greps run in this session before 18:26:58Z
**Implication for the spec:** §6 lists every anchor the patch must touch.
**Outline delta:** CORRECTS meta-plan §3.2 (HD-10's read region is US, not EU)

### D1 — The second region is us-east4, with its sizing unchanged and a 15% team-affinity share

**Claim:** The design point keeps one read region, us-east4. It keeps `regions_read` = 2, `region_share_primary` = 0.85, `min_replicas_secondary` = 2, `h_min_secondary` = 2 and `gpu_min_secondary` = 8.
**Status:** decided (Q-43(c) coordinator default; ADR-074 §1)
**Evidence class:** E5
**Evidence:** Q-43(c). ADR-056 and ADR-048 need a second region. The worksheet logic is already primary/secondary-neutral (`capacity.py` `secondary(x)`). `53_K2` N14 compares peak with peak and mean with mean, with no time-zone offset, so the spillover figures carry over.
**Options considered:**
- (a) a 15% team-affinity weight;
- (b) a warm standby taking 0% of traffic;
- (c) a latency-based geographic split of ≈ 40–50%.
**Why not the others:** (b) leaves failure paths unexercised and caches cold. (c) re-sizes the second region before X6 re-prices. Both remain operator options (q-candidate 1).
**Invariant:** INV-10 (region-bound execution); HD-10 (one write region).
**Failure mode:** with coincident US peaks, spillover covers only ≈ 9% of home peak (N14). This is unchanged from the EU case, which never counted a time-zone offset.
**Implication for the spec:** §III.13 names us-central1 and us-east4. REQ-X7-01.
**Outline delta:** CORRECTS HD-10's region (EU → us-east4)

### D2 — No team is pinned; requests are routed by team affinity

**Claim:** The front door maps each team to a preferred region by a stable hash weighted by `region_share_primary`.
- Token-, cursor- and pin-carrying requests go to their issuing region.
- Home-only operations (Snapshot) go home.
- Failover is request-level.
**Status:** decided (ADR-074 §2)
**Evidence class:** E5
**Evidence:** INV-10's B3 half (region-scoped tokens), which affinity keeps valid. ADR-016 item 5 already serves tenants from both regions. ADR-007 D2 makes Snapshot home-only.
**Options considered:**
- (a) team affinity;
- (b) per-request latency routing;
- (c) keep pinning as a generic product.
**Why not the others:** (b) splits a team's paginated reads across regions, and region-scoped cursors would then be refused. (c) has no requirement behind it and brings back `REGION_MISMATCH` and region bundles.
**Invariant:** INV-10, INV-8.
**Failure mode:** after a region loss, a lost region's cursor returns its explicit error (INV-8), never another region's page.
**Implication for the spec:** REQ-X7-02. The front door gains a routing map (new contract row, §Register deltas).
**Outline delta:** EXTENDS `51_J2` (tenancy), `50_J1` (front door)

### D3 — INV-10 becomes region-bound execution

**Claim:** The residency half of INV-10 is withdrawn. Its B3 half and the "no cross-region call inside a request" rule become the invariant (text in ADR-074 §3).
**Status:** decided (ADR-074 §3)
**Evidence class:** E5
**Evidence:** INV-10's citations as a topology rule all stay valid: ADR-005, ADR-030 §3, ADR-034 item 3, ADR-072, REQ-J1-03 ("no cross-region call") and REQ-E3-11.
**Options considered:**
- (a) re-base INV-10;
- (b) withdraw INV-10 and add a new id.
**Why not the others:** (b) breaks the ≈ 62 INV-10 citations in `docs/spec_src/` and those in the ADRs, for no gain.
**Invariant:** INV-10 v3.
**Failure mode:** a component that adds an intra-request cross-region call (for example, KE fallback to the other region's warm tier) violates INV-10. Failover belongs at the front door.
**Implication for the spec:** the §III.14.3 INV-10 row, plus INV-8, INV-148 and INV-173.
**Outline delta:** CORRECTS INV-10 (04_A4 F18 provenance; 14_B3 §4)

### D4 — Second-region live-fetch write-back and demand stay off at C0

**Claim:** ADR-002 D1 and ADR-006 D5 are re-based from residency to topology.
- A live fetch in us-east4 fills only T6.
- Read-region executions feed neither CT-018 nor CT-107.
**Status:** decided (default; q-candidate 2)
**Evidence class:** E5
**Evidence:** ADR-002's one-writer argument (no cross-region write path to fence). The same teams are also served at home, so demand overlaps. RK-196.
**Options considered:**
- (a) keep it off;
- (b) restore asynchronous write-back (`14_B3` D14 as written);
- (c) replicate only the k-gated aggregates home.
**Why not the others:** (b) and (c) are now permitted by the design but add flows. ADR-002's staleness trigger restores (b) if second-region staleness exceeds home's by more than one T_max step.
**Invariant:** INV-40 (the ADR-002 predicate), INV-30 (the k-gate).
**Failure mode:** the second region's served set goes stale on pages only its traffic asks for. RK-196 tracks it.
**Implication for the spec:** the REQ-C2-10, C6-12, C6-23, H5-27 and X2-13 amendments.
**Outline delta:** CONFIRMS ADR-002 D1 (on a new basis)

### D5 — Legal bases become US law and product policy

**Claim:** Every EU-law basis is withdrawn. The practices it motivated are kept as product policy where they are good practice (class ii). Statutory bases are US: 17 U.S.C. §512, 18 U.S.C. §2258A, the CCPA for account and tenant data, and the Delete Act for DROP lists.
**Status:** decided (Q-43(c) coordinator default; ADR-074 §6 table)
**Evidence class:** E4 (F1; `54_K3` F4, F8, F9) and E5
**Evidence:** F1; `54_K3` F4 (§512), F8 (Delete Act), F9 (§2258A).
**Options considered:**
- (a) product policy plus US statutes;
- (b) statutory-only erasure;
- (c) drop the EU-derived practices too.
**Why not the others:** (b) leaves a person named on a crawled page with no remedy (q-candidate 3). (c) discards good practice that costs nothing extra (q-candidate 4).
**Invariant:** INV-4 (suppression is never disclosed per item), INV-193 (AI-use reservation), INV-186 (legal holds).
**Failure mode:** the policy over-suppresses public-interest pages (RK-235), or a US state law the program has not read imposes more (new RK).
**Implication for the spec:** the §XII.3 basis table and the trade-offs. REQ-X7-03.
**Outline delta:** CORRECTS `54_K3` D2, D5 and D12 bases (EU → US/product)

### D6 — How each REQ is disposed

**Claim:** A REQ that exists only for an EU-law or residency basis is withdrawn in its source note, in the standard withdrawn form. A REQ with an EU clause inside a requirement that still holds is amended through ADR-074 §7: the source line stays frozen, and the spec folds the amended text. A REQ whose rationale only was EU is kept unchanged.
**Status:** decided
**Evidence class:** E5
**Evidence:** the X7 brief, task 4. ADR-048 point 8 is the precedent for REQ text amended by ADR. The spec's existing "*Amended by ADR-NNN*" lines (for example §IV.6.2 under REQ-C6-12).
**Options considered:**
- (a) withdraw only class-(i) REQs and amend mixed ones by ADR;
- (b) withdraw every REQ that mentions the EU and re-emit it as REQ-X7.
**Why not the others:** (b) renumbers about 30 live requirements that the build ladder and the walkthroughs cite.
**Invariant:** every REQ id has exactly one live text (the `req_inventory.py` R4 rule).
**Failure mode:** the patch phase folds a source text without its ADR-074 amendment. The REQ-X7-04 lint catches it.
**Implication for the spec:** §0.2 lists the 7 withdrawn ids after `req_inventory.py` is re-run.
**Outline delta:** none

## 2. Classification table

Classes: **(i)** an EU-only legal basis or residency mechanic, withdrawn; **(ii)** good practice that cited EU law, kept with the rationale re-based; **(iii)** topology, re-based onto the US second region. **ev** is Exa evidence only. **fp** is a false positive.

| # | Touchpoint (where) | Class | Action | Ids |
|---|---|---|---|---|
| 1 | The second (read) region is the EU: HD-10; `Y13` §4.1, §8.2; §III.13 | iii | Second region = us-east4; sizing unchanged | REQ-X7-01; ADR-016, -019, -034, -056; worksheet `regions_read` |
| 2 | Exa's EU replica and residency product (`04_A4` F18; `03_A3` F36; `51_J2` F4) | ev | One Appendix F row, "not adopted"; the claims stay VERIFIED | CL-013, CL-030, CL-039, CL-041, CL-428, CL-639; S-024; REQ-X7-04 |
| 3 | Region-pinned tenancy: team region at creation, pinned keys, `REGION_MISMATCH`, region bundles, the residency variant | i | Withdrawn | REQ-A3-18, REQ-B1-56, REQ-J2-12; SC-025; ADR-041 S4 and item 4; glossary "region bundle" |
| 4 | "Tenancy is pinned; refuse, never fail over" | i + iii | REQ withdrawn; its topology half becomes REQ-X7-01; INV-10 re-based; INV-8 clause dropped | REQ-A4-05; INV-10; INV-8 |
| 5 | Residency data rules: content stays in region (CL-639); the usage-store residency rule; per-request lines in-region | i | Withdrawn. Raw metering events stay local as data minimisation; per-key aggregates replicate home | ADR-041 item 5; REQ-J2-16, REQ-J1-25 (amended) |
| 6 | Residency tests and canaries in acceptance hooks | i | Dropped from the hooks | REQ-K2-09, I4-11, I4-20, I4-30, J1-25, J2-16 |
| 7 | Pinned-tenant exclusion from demand, impression and package aggregates | i (+ iii) | "Pinned" dropped; the read-region exclusion kept (D4) | REQ-C2-10, C6-23, H5-27, I5-25, K3-33, X2-13; CT-088, CT-107; ADR-006 D5 |
| 8 | Live-fetch write-back from a read region | i reason, iii rule | D1 kept on topology; REQ-J2-13 withdrawn; REQ-C6-12 amended | ADR-002; CF-069; OQ-307; q-candidate 2 |
| 9 | Region-pinned Answer, LLM and job routing; pinned model calls | i | Withdrawn or amended; failover is request-level | REQ-I1-31 (withdrawn); REQ-I4-20, I4-30, E3-11 (amended) |
| 10 | ZDR by default for residency teams; Websets for residency teams | i | Withdrawn; the ZDR refusal of Websets stays | ADR-047 item 6; OQ-284 |
| 11 | EU-pinned C3 embedding capacity | i | Closed as moot | OQ-146 (`26_E3` OQ 6) |
| 12 | The region/residency LLM multiplier (`55_K4` F7) | i | REQ withdrawn; the multiplier was never applied in v2 | REQ-K4-06; DI-469 `llm_residency_mult`; CL-731 (part); CL-777; q-candidate 5 |
| 13 | Region-loss posture: EU spillover, EU-tenant floor, pinned refusal, "US standby" path | iii (+ i) | Spillover to us-east4 with an affinity floor; no pinned refusal; the 99.99% path = us-east4 sized to home peak | ADR-056; REQ-K2-24; OQ-368; CF-193 |
| 14 | Removal quorum: 2 EU voters; witness jurisdiction "home or EU" | iii (+ i) | 2 us-east4 voters; witness in a third US location; the jurisdiction clause collapses | ADR-048; REQ-K2-22; OQ-372; INV-180 |
| 15 | `h_min`, surge groups, N−1, degraded binding | iii | Relabelled (secondary) | ADR-034, ADR-016; REQ-X2-48; RK-261, RK-270 |
| 16 | Model cutover order and soak (home, then EU) | iii | Home, then the second region | ADR-016, ADR-017; REQ-X1-07, X1e-03/04/05, X2-30; CF-219 |
| 17 | Read GPU sub-pools' EU column; heavy and L splits | iii | "Secondary (us-east4)" column | ADR-019, ADR-036; DI-337, DI-347; `gpu_min_secondary` |
| 18 | Segment replication to the EU; the EU link; seeding | iii | The second region | ADR-015 |
| 19 | Read-region live fetch: "EU partition floor"; disclosed regional egress | iii | The read-region floor; egress re-based on INV-10 v3 | ADR-005; OQ-087, OQ-099; REQ-C6-18 |
| 20 | Snapshot home-only; EU pins; "EU-pinned tenants lose Snapshot" | iii (+ i) | Second-region pins; the front door routes Snapshot home | ADR-007 D2; REQ-X2-14; OQ-347 |
| 21 | KE reads during home loss | iii | Relabelled | ADR-028 |
| 22 | The us-east-1 → EU (Ireland) inter-region price; EU price deltas | iii | Relabelled as a placeholder; X6 re-prices | CL-295; `inter_region_usd_gb`; OQ-062, OQ-383; RK-035 |
| 23 | Global erasure justified by Google v CNIL | ii | Kept global; the basis becomes product policy, with the CCPA for account and tenant data (F1) | ADR-052; REQ-K3-07; CL-723; RK-235; OQ-375 |
| 24 | Art. 17(3)(a) public-interest balancing | ii | A product-policy review at intake | ADR-052 item 4 |
| 25 | RM0 ≤ one month hard (Art. 12(3)) | ii | Kept as a product commitment | REQ-K3-05; CL-311; §XII.3.3 |
| 26 | Art. 19 recipient notice | i duty, ii mechanism | The duty is withdrawn; 24 h enumeration and the reserved `removal.applied` event are kept as product options | ADR-053 item 2; CF-095; OQ-156; OQ-064; CL-453; REQ-K3-31; q-candidate 4 |
| 27 | Art. 33 72 h breach clock | i | The figure leaves the spec; 24 h enumeration is kept (ii) | `54_K3` N17, K3-FD-15; §XII.3.3 |
| 28 | DSM Art. 4(3) and AI Act Art. 53 reservations; "is indexing TDM?" | ii | Reservations are honoured as product policy; the legal question is withdrawn | ADR-050, ADR-053 item 6, ADR-070; REQ-K3-16, REQ-C3-19; INV-193; OQ-376; CL-695, CL-724 |
| 29 | Art. 9 special categories on shared persons | ii | Product policy | REQ-K3-12; RK-240 |
| 30 | Art. 16 rectification half | ii | A product-policy path; the CCPA right to correct is noted (F1) | ADR-051; OQ-196 |
| 31 | Art. 21 objection (`erasure:objection`) | ii | Enum kept (CT-071 frozen); a product-policy objection | ADR-048 item 5; CT-071 |
| 32 | Opt-in evaluation logs confined to "the tenant's region" | ii | Kept as data minimisation: the region where the log was recorded | ADR-064, ADR-061; INV-173; REQ-K1-19 |
| 33 | The head-copy region rule | iii | Region-bound execution | ADR-072 (c); REQ-X2-84 |
| 34 | Build stage S5 "residency"; SC-025 | i | Clause dropped | REQ-X4-36; §0.1.4; §XV.1 |
| 35 | Technology switch triggers naming residency | i | Residency clause dropped (X6 rewrites the AWS clause) | §XIV.3 |
| 36 | EU material in the reference-product notes | iii / i | Re-phrased to the second US region | §XI.2.13, §XII.2.13 |
| 37 | Bodies of frozen notes (`54_K3` F5–F7, D2, D5, D12; `51_J2` §5.7–§5.8; `20_C6` D10; others) | — | Untouched (frozen). Their EU text reaches the spec only through Appendix C's research index | — |
| 38 | "EU" = execution unit; segment "residency"; version "pinned" | fp | No change | REQ-H2-21; DI-363; INV-161, INV-164; REQ-E5-08 |

**Borderline (i)/(ii) cases** (all in `q_candidates`): rows 8, 12, 23–27 and 32, together with the second region's routing weight (row 1).

## 3. ADR amendment table

Each ADR below carries `- **Amended by:** ADR-074 (Q-43(c), EU de-scope)` under its Status line and stays Proposed. The ADR index (`docs/adr/README.md`) was regenerated with `build-memory adr-index`.

| ADR | What changed |
|---|---|
| ADR-002 | Title (drops "region-pinned"). D1 rests on the execution region alone; the pinned-team facts and the INV-10 residency reason are withdrawn. Second-region asynchronous write-back becomes an unadopted alternative, and the staleness trigger restores it |
| ADR-005 | Title and text: the read-region partition floor. Regional egress is re-based on region-bound execution |
| ADR-006 | D5: the pinned clause is dropped and the read-region exclusion stays as topology. Demand-derived admission counts non-ZDR teams. Revisit trigger |
| ADR-007 | D2: second-region pins. The front door routes Snapshot home, and refusal happens only on misrouting or home loss. The EU Snapshot-demand trigger is removed |
| ADR-015 | Inter-region transfer; the second-region link trigger |
| ADR-016 | EU → the second region (us-east4). Item 5 applies to every tenant, because none is pinned |
| ADR-017 | The timeline's second-region transition |
| ADR-019 | Read-pool column "Secondary (us-east4)"; DI ids `read_gpus_*_{primary,secondary}` |
| ADR-028 | Second-region spillover and KE joins |
| ADR-034 | Title; `h_min(secondary)`. The EU-pinned clause is replaced by steering affinity traffic to the primary (OQ-374) |
| ADR-036 | The heavy sub-pool split label |
| ADR-041 | S4 drops `REGION_MISMATCH`. `FEATURE_NOT_IN_REGION` gets new retry text. Item 5's residency rule becomes a regional rule: per-key aggregates replicate home, and one home read model serves usage. Dashboard, alternatives, trigger |
| ADR-043 | Second-region jobs; "data minimisation" replaces an INV-10 citation |
| ADR-047 | Item 6: residency teams are withdrawn, and the ZDR refusal stays. The OQ-284 row, consequences and alternatives follow |
| ADR-048 | Voters: 2 home + 2 us-east4 + a witness in a third US location (X6 names it). Jurisdiction clause; alternative (f) |
| ADR-050 | The usage-gate row: the TDM reservation is honoured as product policy. Revisit trigger |
| ADR-051 | The data-subject correction path is product policy, with the CCPA note |
| ADR-052 | The basis becomes product policy plus the CCPA and the Delete Act (F1). Region scope is reserved. The public-interest review is product policy. Stored outputs, alternative (d) and the non-US-region trigger change |
| ADR-053 | Items 2 and 6 become product choices; context rows, consequences, alternatives and trigger follow |
| ADR-056 | Title. Second-region spillover with no pinned refusal. Second-region loss fails over home. The 99.99% path becomes us-east4 sized to home peak (X6 re-prices). N14 carries over |
| ADR-061 | No residency question; eval logs are judged in their region |
| ADR-064 | The opt-in eval log stays in the region where it was recorded (data minimisation) |
| ADR-070 | Revisit trigger: the AI-use mapping, not TDM law |
| ADR-072 | (c) Region: region-bound execution |
| **ADR-074** | **New.** Records the de-scope, the legal-basis table, the REQ dispositions (with the 29 amended texts) and this table |

## 4. REQ dispositions

**Withdrawn.** Each definition line now reads `N. **REQ-XX-nn** — removed (Q-43(c), EU de-scope)`. `req_inventory.py` parses all seven as `withdrawn`.

| REQ | Source note (line) | Why |
|---|---|---|
| REQ-A3-18 | `docs/research/03_A3_product-surfaces.md` (870) | The residency variant (region endpoint, pinned keys) |
| REQ-A4-05 | `docs/research/04_A4_disclosure-chronology.md` (641) | Pinned tenancy with refuse-not-fail-over; its topology half is re-emitted as REQ-X7-01 |
| REQ-B1-56 | `docs/design/11_B1_product-contracts.md` (2330) | The residency variant with `403 REGION_MISMATCH` |
| REQ-I1-31 | `docs/design/46_I1_answer.md` (902) | Region-pinned Answer synthesis |
| REQ-J2-12 | `docs/design/51_J2_developer-surfaces-tenancy.md` (835) | Team region at creation, key-region check, region bundle |
| REQ-J2-13 | `docs/design/51_J2_developer-surfaces-tenancy.md` (836) | Pinned-tenant live-fetch cache; its topology half lives in ADR-002 D1 and REQ-C6-12 (amended) |
| REQ-K4-06 | `docs/design/55_K4_cost-model.md` (844) | The region/residency price multiplier for EU-pinned routes |

**Amended through ADR-074 §7** (source lines untouched; the spec folds the amended text): REQ-C2-10, C6-12, C6-23, E3-08, E3-11, E4-26, H5-27, I4-11, I4-20, I4-30, I5-25, J1-02, J1-25, J2-16, K2-09, K2-22, K2-24, K3-33, X1-07, X1e-03, X1e-04, X1e-05, X2-13, X2-14, X2-30, X2-48, X2-59, X2-84 and X4-36. That is 29 ids.

**Kept, with the rationale re-based** (text unchanged): REQ-K3-05, K3-07, K3-12, K3-13, K3-16, K3-31, K3-32, C3-19, K1-19 and F6-13.

## 5. Worksheet changes

These are `docs/design/capacity/assumptions.csv` edits. The file keeps its CRLF line endings. The worksheet was regenerated with `python3 capacity.py`, and `--check` reports "current (worksheet v2, price book v1)". **No number changed.** The diff of `capacity_output.md` touches only the source and ADR columns of the five rows. The worksheet stays v2, and X6's GCP re-price makes the next version.

| Row | Before | After |
|---|---|---|
| `regions_read` | "Read (serving) regions"; E5 on E1; source `04_A4` F18, CL-041; "Exa replicates its main index into the EU" | "Read (serving) regions: home us-central1 plus the second US region us-east4"; E5; source ADR-074 (Q-43(a), (c)), ADR-056, ADR-048; Exa's EU replica is evidence only. Value 2 unchanged |
| `region_share_primary` | source "this note"; "EU share assumed 15%" | source ADR-074 (X7); the second-region share is the team-affinity routing weight to us-east4 (it keeps replicas, caches and model pools warm and failover exercised). A routing parameter, not a geographic split. Value 0.85 unchanged |
| `inter_region_usd_gb` | "Inter-region transfer price us-east-1 to EU (Ireland)" | "Inter-region transfer price, home to the second region". The value is labelled a placeholder (the AWS us-east-1 → EU (Ireland) price, S-B2-19) for X6 to re-price as GCP us-central1 → us-east4. 0.02 unchanged |
| `gpu_min_secondary` | source `04_A4` F18; "EU runs its own rerankers and highlights (E1)" | source ADR-074, INV-10; the second region runs its own encoders, rerankers and highlights because a request never crosses regions. 8 unchanged |
| `h_min_secondary` | "EU needs 2 surge groups per tier" | "The second region needs 2 surge groups per tier". 2 unchanged |

- **Residency-only lines.** There are none to remove or zero. `llm_residency_mult` (DI-469) was never added in v2 (CL-777: "without the residency multiplier"), and no pinned-traffic share row exists.
- **Not re-priced.** The on-demand price rows (`*_usd_h` "us-east-1 Linux") and the `*_mult` rows are X6's.

## 6. Spec impact table

`docs/spec_src/` is not edited here; the patch phase applies these changes. "Relabel" means EU → the second region (us-east4), or `secondary` for worksheet-style labels. "ADR-074 text" means fold the amended REQ text from ADR-074 §7 and add "*Amended by ADR-074*". Reference-product notes lose their Exa-EU "DISCLOSED/DOCUMENTED" lines, which move to Appendix F (REQ-X7-04).

| Part file | Anchors with EU content | Change |
|---|---|---|
| `00_front-matter.md` | §0.1.4 (S5 row); §0.2 | S5 becomes "a read region (reference scale) and the removal quorum", without "residency" or SC-025. §0.2 lists the 7 withdrawn ids after `req_inventory.py` is re-run |
| `01_I_charter.md` | §I.1; §I.2; §I.3.1; §I.6.1; §I.6.6; §I.6.13; §I.7; §I.8 | §I.1 drops "residency profiles". §I.2: reference hosts are "global" only. §I.3.1 withdraws the `REGION_MISMATCH` row. §I.6.1 takes REQ-X2-84's ADR-074 text. §I.6.6: "a ZDR team needing Websets". §I.6.13 is retitled "Keys, quotas and compliance profiles"; the Residency bullet is removed, REQ-A3-18 and REQ-B1-56 are withdrawn, and REQ-X7-02 is cross-referenced. §I.7: the residency row becomes "not adopted (App. F)". §I.8 withdraws SC-025 |
| `02_II_requirements-capacity.md` | none (worksheet rows render through App. H) | Re-render App. H rows only |
| `03_III_architecture.md` | §III.1.1 (diagram lines 88, 126; read-pool row 221); §III.1.2; §III.2; §III.6.3; §III.7.2; §III.10.4; §III.13; §III.14.3 (the INV-10 row; INV-8, INV-148 and INV-173 rows); §III.15.5 (CT-053) | Relabel the diagram and the read pool (primary + us-east4). §III.1.2 gains a Q-43(c) row. §III.2 drops "C2 residency". §III.6.3, §III.7.2 (affinity replaces "tenants pinned") and §III.10.4 (voters and witness per ADR-048) change. §III.13: withdraw REQ-A4-05; add REQ-X7-01 and REQ-X7-02; name us-central1 and us-east4; drop "region-pinned tenants never write back" and "are refused rather than failed over". §III.14.3: INV-10 v3 text, with "the residency test (REQ-A4-05)" removed from the test column; the INV-8, INV-148 and INV-173 texts too. Rows 161 and 164 are segment residency (no change). CT-053 → "Compliance profiles (ZDR C1; HIPAA-like C3)" |
| `04_IV_acquisition.md` | §IV.1.2; §IV.2.2; §IV.2.7.4; §IV.6.1; §IV.6.2; §IV.6.8; §IV.6.9; §IV.6.13 | REQ-K3-33 and REQ-C2-10: ADR-074 text. The CT-088 gate drops "region-pinned". §IV.6.1: "the read-region and ZDR rules of ADR-002". §IV.6.2: REQ-C6-12 and C6-23 get ADR-074 text, and the ADR-002 D1 note reads "(affinity traffic and region-loss spillover alike)". §IV.6.8 and §IV.6.9: relabel. §IV.6.13: relabel the probe; the CL-041 line moves to App. F |
| `05_V_processing.md` | none | — |
| `06_VI_data-platform.md` | §VI.1.2; §VI.1.9; §VI.3.2; §VI.3.9; §VI.3.12; §VI.3.13; §VI.4.2; §VI.4.10; §VI.5.2; §VI.5.6 (text and diagram); §VI.5.9; §VI.5.12; §VI.5.13 | REQ-X2-14, E3-08, E3-11, E4-26 and X2-30: ADR-074 text. The ADR-007 note reads "second-region pins". Relabel the rest ("then the second region", "the 24 h second-region soak"). §VI.3.13's CL-428 line moves to App. F. REQ-E5-08's "dual residency" is segment residency (no change) |
| `07_VII_knowledge-engine.md` | none | — |
| `08_VIII_indexing.md` | §VIII.5.9; §VIII.5.10; §VIII.5.12; §VIII.5.13 | Relabel ("the second region by segment replication"; the link drill; "EU transfer" → "inter-region transfer", 76.6 TB/day per secondary). The CL-013 line moves to App. F |
| `09_IX_retrieval-serving.md` | §IX.2.2 (REQ-X2-48); §IX.2.9 (the region-loss row); §IX.2.12; §IX.4.3; §IX.4.9; §IX.5.2; §IX.5.3; §IX.5.4 | REQ-X2-48 and REQ-H5-27: ADR-074 text. §IX.2.9: "pinned tenants refused" → "affinity traffic fails over to the survivor at request level (ADR-056)". §IX.4.3 and §IX.5.3: "27 secondary" and "18 secondary". §IX.4.9: "in the second region". §IX.5.4: "ZDR and read-region executions excluded". The other §IX.2 "EU" hits are execution units (no change) |
| `10_X_agentic-products.md` | §X.1.2; §X.1.7 DD3; §X.1.9; §X.1.10; §X.1.12; §X.4.2; §X.4.8; §X.4.12; §X.5.2; §X.5.5 | Withdraw REQ-I1-31 (and its §X.1.12 row). DD3 is retitled "Caching and untrusted text", with INV-10 "(region-bound execution)". §X.1.9 row: a second-region request with no deployment for the class gets request-level failover or a typed error. §X.1.10 drops "(residency)". REQ-I4-11, I4-20, I4-30 and I5-25: ADR-074 text. §X.4.8: "double-run risk" only. §X.4.12 drops "residency tests" |
| `11_XI_platform-shell.md` | §XI.0; §XI.1.2; §XI.1.4; §XI.1.5; §XI.1.9; §XI.1.12; §XI.1.13; §XI.2.1; §XI.2.2; §XI.2.3; §XI.2.6 (text and diagram); §XI.2.7 DD3; §XI.2.8; §XI.2.9; §XI.2.10; §XI.2.11; §XI.2.12; §XI.2.13 | The largest change. §XI.0 and §XI.2.1 drop residency from tiers and scope, and drop "team region fixed at creation" and "ZDR default for residency teams". REQ-J1-02, J1-25 and J2-16: ADR-074 text. REQ-J2-12 and J2-13 are withdrawn. §XI.1.4: `FEATURE_NOT_IN_REGION` retry text (ADR-041 item 4). §XI.1.5: ADR-041 item 5's regional rule. Withdraw the `REGION_MISMATCH` rows in §XI.1.9, §XI.1.12, §XI.2.9 and §XI.2.11; the `FEATURE_NOT_IN_REGION` rate stays as a misrouting signal. §XI.2.3 and §XI.2.6 drop "region bundle". §XI.2.7 DD3 is replaced by "Two regions, no pinning" (REQ-X7-02; ADR-074), keeping the anchor. §XI.2.8: the trade-off row becomes "Region routing: team affinity, request-level failover · pinning (withdrawn)". §XI.2.10: "directory replication, region-local caches, affinity routing". §XI.2.13 is retitled without residency, and its EU deep dive, residency trap and probes are removed (S-024 → App. F) |
| `12_XII_cross-cutting.md` | §XII.2.2; §XII.2.3; §XII.2.6 (text and diagram); §XII.2.7.4; §XII.2.8; §XII.2.9; §XII.2.10; §XII.2.11; §XII.2.12; §XII.2.13; §XII.3.2; §XII.3.3; §XII.3.5; §XII.3.8; §XII.3.9; §XII.3.11; §XII.3.13; §XII.4.2; §XII.4.12 | REQ-K2-09, K2-22, K2-24, K3-33 and X2-59: ADR-074 text. REQ-K3-07 and REQ-K3-16 are unchanged, with their rationales re-based in the deep dives. §XII.2.7.4 and §XII.2.8 follow ADR-056 as amended (us-east4 spillover; no pinned refusal; the 99.99% path = us-east4 sized to home peak). K2-FD-1, -10 and -11 are relabelled, and **K2-FD-12 (EU-pinned key DNS failover) is withdrawn**. Canaries drop residency. §XII.3.3: the RM0 basis reads "product commitment (ADR-074)", not "GDPR Art. 12(3)"; the quorum reads 2 home + 2 us-east4 + witness; **the "breach notice ≤ 72 h" figure is dropped**, keeping 24 h enumeration. §XII.3.5 relabels the voters. §XII.3.8: the erasure and TDM rows are re-based (product policy; both regions in one jurisdiction). §XII.3.9: K3-FD-5 becomes "erasure accepted via one region, a query lands in the other". §XII.3.13 trap: "DMCA and CCPA". §XII.3's deep dives gain ADR-074 point 6's basis table. REQ-K4-06 is withdrawn (§XII.4.2), and §XII.4.12 drops "EU-pinned Answer" |
| `13_XIII_walkthroughs-drills.md` | §XIII.1 (V-list); §XIII.5 (W11–W12, REQ-X1e-03/04/05); §XIII.6 (REQ-X1-07); §XIII.8 | Relabel; REQ texts from ADR-074 (the REQ-X1e-04 stage override reads "the second region's cutover"). §XIII.8: K2-FD-12 is withdrawn, and the rest are relabelled. Line 245's "residency" is segment residency (no change) |
| `14_XIV_technology.md` | §XIV.3 (rows at lines 112, 118, 150); §XIV.5 | Remove "residency" from the object-store switch trigger (X6 rewrites "outside AWS" for GCP) and from the LLM-provider switch metric. etcd: "2 home + 2 us-east4 voters + witness" |
| `15_XV_build-ladder.md` | §XV.1 (lines 30, 59, 60, 131); §XV.3 (lines 184, 195) | S5 drops "+SC-025 residency", "C2 (residency)", "region bundles" and "residency". "EU pins" → "second-region pins". REQ-X4-36: ADR-074 text. §XV.3: "second-region shards" and "second-region replication"; line 197's "EU limiter" is the execution-unit limiter (no change) |
| `90_appendix-A_req-index.md` | generated | Re-run `req_inventory.py`: 7 ids become withdrawn; add REQ-X7-01 and -02 (§III.13), REQ-X7-03 (§XII.3) and REQ-X7-04 (§0 conformance / App. F) |
| `91_appendix-B_decisions.md` | generated | Add ADR-074 and mark the 24 amended ADRs |
| `93_appendix-D_glossary.md` | generated from the glossary register | Fold this note's glossary deltas |
| `95_appendix-F_exa-crosswalk.md` | — | **Add one evidence row:** "Exa EU region (api.eu.exa.ai): main index, vector DBs, inference, rerankers and highlights replicated; region-locked keys; ZDR by default; refusal, no fallback · `04_A4` F18; `03_A3` F36; `51_J2` F4; CL-013, CL-030, CL-041, CL-428, CL-639; S-024 · **not adopted (Q-43(c), ADR-074)**" |
| `97_appendix-H_capacity-worksheet.md` | generated | Re-render: 5 rows re-labelled, no numbers changed (§5) |
| O8 digest | — | Regenerate after the patch |

## Open questions

The q-candidates below go to the coordinator for the operator, who asked to be asked interactively (Q-43(f)). Each has a working default that this note and ADR-074 already apply.

1. **The second region's role and traffic share.** Default: a 15% team-affinity routing weight to us-east4 (the v1 EU share), so the sizing is unchanged. Alternatives:
   - (b) a warm standby taking 0% of traffic, which is cheaper to run but leaves failure paths unexercised and caches cold;
   - (c) a latency-based split, about 40–50% to the east, which re-sizes the second region and needs X6 to re-price.
2. **Second-region live-fetch write-back and demand aggregates.** Default: off at C0 (ADR-002 D1 and ADR-006 D5 re-based on topology). About 15% of live-fetch results and demand do not feed the home crawl. Alternative: restore asynchronous write-back and k-gated aggregates now, since residency no longer forbids them. ADR-002's staleness trigger restores them automatically.
3. **Erasure of crawled public pages under US law.** Default: keep a global product-policy erasure channel, with RM0 ≤ one month hard and a public-interest review. The CCPA's deletion right does not reach publicly available information (F1), so no statute requires it. Alternative: statutory-only erasure (CCPA account and tenant data; DROP lists if registered). Counsel should also confirm F1's reading against the statute (F2).
4. **GDPR-derived practices kept as product policy.** Default: keep all of these:
   - AI-use and TDM reservations exclude generative use and KE extraction;
   - 24 h recipient enumeration and the reserved `removal.applied` event;
   - no special-category predicates on shared persons;
   - region-confined opt-in evaluation logs.

   Alternative: drop the ones the operator sees no product reason for. The usage gate is the most user-visible.
5. **The residency price multiplier (REQ-K4-06).** Default: withdrawn, because no route needs it once the EU is gone. Alternative: re-add a ×1.1 class if the product adopts US-only inference for ZDR routes. `55_K4` F7 shows Anthropic's `inference_geo` US-only setting carries that multiplier.

**Not for the operator (the patch phase or later rows):**
- The H2 abbreviation "EU" for *execution unit* collides with the de-scoped region and will trip REQ-X7-04's lint. Suggest spelling it out, or a different abbreviation, at the patch.
- X6 names the witness's GCP region and re-prices `inter_region_usd_gb`, the 99.99% scenario column (us-east4 sized to home peak) and the ADR-016 segment-shipping figure.
- `req_inventory.py` and its allocation CSV need a re-run. `--check` reports the CSV stale after the withdrawals.
- US state privacy law beyond California is unread (new risk). It is a hedge, not a blocker.

## Spec requirements emitted

1. **REQ-X7-01 (MUST)** The design point has two serving regions: the home (write) region us-central1 and one read region us-east4. The read region holds index replicas, read GPU pools (encoders, rerankers, highlights), KE and warm-tier replicas, the served-set content store and region-local user-fetch egress. Segments, content packs and claim rows replicate from home. *Acceptance:* the §III.13 text names both regions; the worksheet's `regions_read` = 2 carries the us-east4 rationale; the home-loss drill (K2-FD-1) and the quorum-loss drill (K2-FD-11) pass with every voter site in the US.
2. **REQ-X7-02 (MUST)** No team is pinned to a region. The front door maps each team to a preferred serving region by a stable hash weighted by `region_share_primary`. A request carrying a region-scoped token, cursor or pin routes to its issuing region, and home-only operations (Snapshot) route home. Failover is request-level at the front door, and a region-scoped token presented in another region is refused (INV-10, INV-8). *Acceptance:* a routing test in which a cursor's follow-up lands in its issuing region and a Snapshot call from a team with second-region affinity is served at home; after a forced region loss, affinity traffic is served by the survivor, and the lost region's cursor returns its explicit error.
3. **REQ-X7-03 (MUST)** Every basis in the removal basis table (CT-363) cites a US statute or "product policy", and none cites EU law. The statutes are 17 U.S.C. §512, 18 U.S.C. §2258A, the CCPA for account and tenant data, and the Delete Act for DROP lists when registered. Erasure of crawled public pages is product policy: global, RM0 ≤ one month hard, with a public-interest review. *Acceptance:* a basis-table lint fails on a basis with no citation, or with an EU-law citation.
4. **REQ-X7-04 (MUST)** The spec carries no EU region, EU data residency, region-pinned tenancy or EU-law requirement. Exa's EU replica appears only as an Appendix F evidence row marked "not adopted (Q-43(c))". *Acceptance:* a lint over the built spec for EU-region, tenant-residency, region-pinned, `REGION_MISMATCH`, GDPR, DSM, AI Act and CNIL terms finds hits only in Appendix F's row, Appendix C's research index and change-history text. The execution-unit abbreviation is whitelisted or renamed.

## Register deltas

**Sources** (new):
- x7-s1 · California Attorney General, "California Consumer Privacy Act (CCPA)" · regulator page · privacy · E4 · updated 2026-08-28 · 2026-11-30T18:11Z · `https://oag.ca.gov/privacy/ccpa` · read
- x7-s2 · Cal. Civ. Code §1798.105 (leginfo) · statute · privacy · E4 · current · 2026-11-30T18:11:24Z · `https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=CIV&sectionNum=1798.105` · INACCESSIBLE (HTTP 403)
- x7-s3 · Cal. Civ. Code §1798.106 (leginfo) · statute · privacy · E4 · current · 2026-11-30T18:11:24Z · `…sectionNum=1798.106` · INACCESSIBLE (HTTP 403)
- x7-s4 · Cal. Civ. Code §1798.140 (leginfo) · statute · privacy · E4 · current · 2026-11-30T18:11:24Z · `…sectionNum=1798.140` · INACCESSIBLE (HTTP 403)
- x7-s5 · CPPA, CCPA statute text (PDF) · statute · privacy · E4 · current · 2026-11-30T18:11Z · `https://cppa.ca.gov/regulations/pdf/cppa_act.pdf` · INACCESSIBLE (fetched; no text extractor available)

**Claims** (new):
- x7-c1 · Under the CCPA (AG summary), the right to delete covers personal information a business collected from the consumer · E4 · privacy · 2026-08-28 · VERIFIED (summary; statute INACCESSIBLE) · x7-s1
- x7-c2 · Publicly available information is not personal information under the CCPA and is exempt from deletion (AG summary) · E4 · privacy · 2026-08-28 · VERIFIED (summary) · x7-s1
- x7-c3 · Consumers may ask a business to correct inaccurate information it holds about them (AG summary) · E4 · privacy · 2026-08-28 · VERIFIED (summary) · x7-s1
- x7-c4 · Erasure of crawled public pages has no CCPA driver and is a product-policy remedy · E5 · legal · 2026-11-30 · UNVERIFIED (legal reading; counsel) · x7-c1, x7-c2

**Claims** (status annotations):
- CL-013, CL-030, CL-039 (EU clause), CL-041, CL-428, CL-639 → "evidence only; not adopted (Q-43(c); App. F)".
- CL-295 → the us-east-1 → EU price is a placeholder, superseded by X6.
- CL-311, CL-453, CL-723, CL-724 → "not load-bearing after Q-43(c) (ADR-074)".
- CL-695 → the CDN's framing is kept as evidence; the usage gate is product policy.
- CL-731 → the residency ×1.1 is not used (REQ-K4-06 withdrawn).

**Glossary:**
- `region endpoint` → status "Exa evidence term only; not adopted (Q-43(c), ADR-074)".
- `region bundle` → withdrawn (ADR-074).
- `W_both` → definition "The window in which tenants served by both regions may see both model sets, disclosed by the token" ("unpinned" dropped).
- **New** `second region (us-east4)` · The single read region at the design point: a full read replica, the 15% team-affinity weight, the spillover target, and 2 removal-quorum voters · secondary region; read region · topology · 66_X7 (ADR-074) · proposed.
- **New** `home region (us-central1)` · The single write region (HD-10); ≈ 85% of serving · write region · topology · 66_X7 (Q-43(a)) · proposed.
- **New** `team affinity` · The front door's stable mapping of a team to a preferred serving region, weighted by `region_share_primary`. Not residency; failover is request-level · affinity routing · topology / serving · 66_X7 (ADR-074) · proposed.
- **New** `region-bound execution` · INV-10 v3: a request executes within one region, and failover happens only at the front door · — · topology · 66_X7 (ADR-074) · proposed.

**Contracts:**
- CT-053 → "Compliance profiles (ZDR C1; HIPAA-like C3)". The region (residency) C2 profile is withdrawn (ADR-074).
- CT-088 → key semantics "ZDR traffic and read-region executions excluded; k-tenant gate; daily, per region" ("region-pinned" dropped).
- CT-107 → "ZDR traffic and read-region executions excluded; k-gated" ("pinned" dropped).
- CT-041 → `REGION_MISMATCH` withdrawn; `FEATURE_NOT_IN_REGION` retry text per ADR-041 item 4 (as amended).
- CT-071 → fields unchanged (frozen). `region_scope: <region>` is reserved (ADR-052 item 2). `erasure:objection` is a product-policy objection.
- CT-290 → `region` is the executing region (affinity or failover), not a team attribute fixed at creation.
- CT-295 → served from the home region for every team (ADR-041 item 5 as amended).
- CT-363 → each basis carries a US-statute or product-policy citation (REQ-X7-03).
- **New** CT-X7-1 · Team-affinity routing map · producer J1 (front door) → consumers H2, K2, J2 dashboard · `team → preferred region` by stable hash at the `region_share_primary` weight. Token-, cursor- and pin-carrying requests route to their issuing region, and home-only operations route home. Failover is request-level · lifecycle-versioned · 66_X7 (ADR-074) · proposed.

**Invariants:**
- INV-10 → refined (ADR-074 §3): "**Region-bound execution.** A request executes within one region: its index, model, KE and live-fetch work never crosses regions, and failover is request-level at the front door, never inside a request. Read-set tokens, pins, cursors and region-scoped suppressions are region-bound; presenting one in another region is refused." Test: a cross-region token test, plus REQ-X7-02's routing test ("the residency test (REQ-A4-05)" is removed). Failure mode: "a second-region cursor accepted at home; a live fetch egressing outside the request's region".
- INV-8 → drop "residency is never failed over" (ADR-074).
- INV-148 → failure mode "ZDR content retained beyond its allowance".
- INV-173 → failure mode "ZDR breach, or tenant text leaking into eval sets". "Region-confined" stays, as data minimisation (ADR-064 as amended).
- INV-180 → text unchanged. Voter sites: 2 home + 2 us-east4 + a witness in a third US location (ADR-048 as amended).

**Conflicts:**
- CF-069 → "resolved by ADR-002 D1, re-based on topology by ADR-074 (residency side withdrawn)".
- CF-095 → "closed: withdrawn (Q-43(c); ADR-074). Recipient enumeration kept as product policy (ADR-053 item 2)".
- CF-193 → status unchanged. Text: "home region us-central1 carries 85% of serving; spillover to us-east4 (ADR-056 as amended)".
- CF-219 → text "A served in the second region and the bake".

**Open questions:**
- OQ-062 and OQ-383 → the "EU-region deltas" are withdrawn (Q-43(c)); us-east4 deltas go to X6.
- OQ-064 → closed: its Art. 19 residue is withdrawn (ADR-074). Reach into stored outputs is ADR-049 item 5.
- OQ-087 → text "read-region live fetch"; status unchanged.
- OQ-099 → text "the read-region partition floor"; answered (ADR-005, amended).
- OQ-146 → closed: moot (EU-pinned C3 corpora withdrawn; ADR-074).
- OQ-156 → closed: withdrawn (Q-43(c); ADR-053 item 2 as amended).
- OQ-196 → the data-subject half is a product-policy path (ADR-051 as amended).
- OQ-284 → closed: moot (no residency teams). The ZDR refusal of Websets stays (ADR-047 item 6 as amended).
- OQ-307 → closed: moot (no pinned tenants). ADR-002 D1 stands on topology.
- OQ-347 → text "second-region pins"; answered (ADR-007 D2, amended).
- OQ-368 → text: "spillover to us-east4 at 99.9%, or us-east4 sized to home peak for 99.99%"; answered by ADR-056 (amended).
- OQ-372 → answered (ADR-048 as amended: all sites in the US).
- OQ-374 → text "Home headroom for the second region's 15% on its loss, at peak under N+1"; open. Steering to the primary is now permitted (ADR-034).
- OQ-375 → moot: both regions are in the US, so the design has one erasure scope (Q-43(c)). ADR-052's basis is re-based (ADR-074).
- OQ-376 → closed: the legal question is withdrawn. The mapping stays product policy (ADR-050, ADR-053 item 6, amended).
- OQ-430 → text: every tenant is unpinned; answered unchanged.
- **New** OQ-X7-1…5 = this note's q-candidates 1–5 (operator).

**Risks:**
- RK-035 → text "unread fees (NAT, monitoring)". The EU deltas are withdrawn, and X6 re-prices.
- RK-066 → "A low second-region cache-hit rate raises live fetches beyond B2's mean" (`contents_cache_hit_secondary`).
- RK-196 → "k-anonymous demand, the ZDR exclusion and the read-region exclusion starve the refresh portfolio of second-region and ZDR demand signal"; open; accepted by ADR-006 D5 (re-based).
- RK-235 → "Policy erasure over-suppresses public-interest material". Mitigation: the public-interest review at intake (product policy) and K1 suppressed-share alerts.
- RK-240 → "A free-text claim leaks a special-category value past the predicate lint".
- RK-261 → "The second region needs 2 surge groups at h_min = 2".
- RK-270 → "Second-region N−1 saturation on the surviving replica". Mitigation adds steering affinity traffic to the primary (ADR-034).
- **New** RK-X7-1 · US state privacy law beyond California is unread. A duty elsewhere to delete or correct publicly available information would change the erasure basis · low · medium · counsel review; ADR-074 revisit trigger · K3 · open.
- **New** RK-X7-2 · Both serving regions are in the US, so a correlated US-wide event is not covered · low · high · accepted (ADR-074); the 99.99% path does not cover it · K2 · open.
- **New** RK-X7-3 · Affinity routing plus a region loss means the lost region's region-scoped cursors and pins are refused during failover · medium · low · explicit INV-8 errors; REQ-X7-02's test · J1, K2 · open.

**Design inputs:**
- DI-337 → text "30 → 25 secondary".
- DI-347 → text "including the second region's share".
- DI-457 → *(omitted from the public edition)*
- DI-469 → `llm_residency_mult` withdrawn (Q-43(c); REQ-K4-06 withdrawn). It was never applied (CL-777).
- **New** DI-X7-1 · Worksheet region rows re-based to the US second region, with labels and rationale only and no value change · applied by X7 (ADR-074); rows: `regions_read`, `region_share_primary`, `inter_region_usd_gb`, `gpu_min_secondary`, `h_min_secondary` · B2 worksheet owner.

**Scope:**
- SC-025 (residency variant) → withdrawn (Q-43(c); ADR-074).
- X4 stage S5 → "read region and removal quorum"; "C2 (residency)" removed.
