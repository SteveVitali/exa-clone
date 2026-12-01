# 59_X2 — Cluster `frame-capacity-cost`: capacity worksheet, cost, lane and clock registry, evaluation policy, glossary and program text

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X2 (cluster 9 of 9, `docs/research/_meta/X2_plan.md` §3.9)
**Researched:** 2026-11-30
**Author:** X2 cluster worker `frame-capacity-cost` (Opus 5.5, fresh context)
**Depends on notes:** `docs/research/_meta/X2_plan.md`; ledger §Q (Q-1…Q-41, HD-1…HD-12); `docs/synthesis/Y2_contracts-and-hld-v1.md` §6, §10; Y3 §9.3, Y4 §1 and §9.3, Y5 §9.3, Y6 §9.1–§9.4, Y9 §6.8 and §9.4, Y11 §6.6, §6.7 and §9.1–§9.3; `docs/design/58_X1_end-to-end-walkthroughs.md` §3–§4; `13_B2` (D1, OQ list, REQs), `14_B3` D2/D3, `55_K4` (Verdict, §1.2–§1.4, F4, D1–D9, DD7, OQs, REQs), `52_K1` (D2, D3, D6, D11, D12, D14, D15, OQs, REQs), `53_K2` (§5.2, D10, D12, §9, N14/N15, REQs), `15_C1` D11, `16_C2` D7, `22_D2` (`t_mod`), `30_F2` D2/D10, `31_F3` (N17, D5/D9/D11, persons, L9), `32_F4` (L10), `34_F6` (N7, q-candidates), `23_D3` (N-7, N-8), `45_I4` (§0.3, drill 6, ledger kinds), `07_A2` F3; registers `conflicts.md`, `open-questions.md`, `contracts.md`, `invariants.md`, `design-inputs.md`, `glossary.md`; sibling ADRs ADR-021, ADR-022, ADR-023 (for names this cluster registers)
**Confidence overall:** high for the dispositions and tables. Every item traces to a register row, a §Q ruling or a note decision, and no new external fact is used (E5). Medium for the worksheet v2 figures, which are a procedure here and are produced only after every cluster's DI deltas land.

> **How to read this file.** This file is design composition (E5) over the registers, syntheses and notes named above. No web source was read.
> - §1 is the verdict.
> - §2 is the disposition table: every one of the 107 items, with a decision code and the ADR or ruling.
> - §3 is the single-owner interface table for this cluster's 28 contracts.
> - §4 is the end-to-end invariant table for its 17 invariants.
> - §5 lists the ADRs and the cross-cluster hand-offs.
>
> Decision codes: **(a)** resolved by an ADR of this cluster; **(b)** already resolved by a note decision or a §Q ruling (cited); **(c)** deferred to a named spec Part (cannot change the build); **(d)** needs the operator at G2. The **G2** column marks ADRs that record a working default or interpret an operator ruling; G2 ratifies them (Q-41(f), Q-26). Language-neutral throughout (Q-7). Q-37's public-readiness rules apply: repository-relative paths only.

## 1. Verdict

1. **All 107 items are disposed of:** 87 by this cluster's ADRs and 20 by an existing ruling or note decision. None is deferred or left to the operator as primary disposition. Fifteen ADRs (ADR-054…ADR-068) are written as `Proposed`. Eight of them record working defaults or interpret an operator ruling, and G2 ratifies them: ADR-056, -057, -058, -060, -061, -062, -063 and -064.
2. **The worksheet is regenerated once, by procedure (ADR-054).** The 118 B2-targeted `proposed` DI rows and every cluster's DI deltas are applied in one change set, after all clusters land. Until then Q-41(c)'s rule holds: worksheet v1 leads, with K4's reconciled value beside it. INV-191 does **not** hold today, because K4's ≈ $8.68M is synthesis arithmetic outside the worksheet. It holds once v2 pins the price-book version.
3. **One HD-9 test for every plane (ADR-060).** An artifact is training if it changes neural weights, or if it is a loss-minimised predictor over anonymous features. Four allowed classes cover the nine pending rows: C-policy, C-stats, C-index and C-rules. B8's ≤ 1.5B cap binds bulk claim extraction only.
4. **Lane and clock registry v2 (ADR-059).** It registers five clocks (`t_disc`, `t_due`, `t_signal`, `t_mod`, `t_rm_recv`), a `kind` label on `t_ke_commit`, seven lanes (LD1, LD2, LR1, L8, L9, L10, RM0) and the derived L0-KE. Vendor L2 gets one definition, with F2's "live L2" renamed to L8's vendor class. K2 SLIs cover every lane and cancellation. Drill ids take the form `<ROW>-FD-<n>`.
5. **Evaluation evidence (ADR-065).** K1 D6.3 governs judge-only gates in every plane. Freshness is a census plus lanes. Frames are retention roots, not pins. There is one activation precondition list per K1 class, CT-214 is merged into CT-345, and K2 gains gate-health alarms.
6. **Invariants.** Of the 17 invariants, 6 hold end to end as written: INV-171, -174, -175, -177, -178 and -189. Nine hold with one of this cluster's ADRs: INV-7, -23, -169, -170, -172, -173, -176, -188 and -190. INV-179 holds with other clusters' INV-12 ADRs (ADR-016, ADR-044). INV-191 is **no** today and **yes with ADR-054 and ADR-055**.
7. **No additional ADRs are needed.**

## 2. Disposition table (107 items)

| # | Item | Kind | Decision | ADR / citation | Disposition | G2 | Aliases updated together |
|---|---|---|---|---|---|---|---|
| 1 | Q-41c | §Q | (a) | ADR-054 | one regeneration of CT-064 after every cluster's DI deltas; one writer | — | OQ-390 |
| 2 | OQ-390 | OQ | (b) | Q-41(c); applied by ADR-054 §7 | worksheet v1 leads, K4's reconciled value beside it; v2 leads after regeneration | — | — |
| 3 | CF-005 | CF | (a) | ADR-054 §2 | each Exa count is a dated anchor row; never ratioed or merged; design-point rows name their anchor | — | CF-015 |
| 4 | CF-015 | CF | (a) | ADR-054 §2 | Snapshot "> 400B" and crawl-history ≈ 700B are separate dated anchors; our `history_payload_rows` stays E5 | — | CF-005 |
| 5 | OQ-057 | OQ | (b) | Q-38 (G1 B6); `52_K1` D14 priority 1 | 4,000 / 10,000 req/s with the §6.2 mix stands; v2 applies derived deltas; K1 measures at v0 → v3 | — | — |
| 6 | Y11-X11 | synthesis | (a) | ADR-054 §5 (cost row); HD-10, `14_B3` D14 and CT-B3-07 parts → ADR-048 | HLD v2 §6.2 generated from v2; "$8.25M … LLM unpriced" superseded; G1 B10 discharged | — | CF-202 |
| 7 | CF-202 | CF | (a) | ADR-054 §5; `55_K4` DD7; thesis text ADR-068 §3 | T9 "partly confirmed": the RAM fleet is the largest infrastructure line; model class is the largest lever | — | — |
| 8 | Y11-X5 | synthesis | (a) | ADR-054 §6 (rows); ADR-055 §8 (prices); clamp value Q-39(b) | judge tokens, frames, adapter (0), telemetry ceiling, US standby as scenario | — | — |
| 9 | CF-144 | CF | (a) | ADR-054 §4; `55_K4` D3/D6 | self-host only flat, concurrency-bound lanes (Websets Stage 1); tokens elsewhere | — | Y9-X3 |
| 10 | Y9-X3 | synthesis | (a) | ADR-054 §4 | lane sized from I3's revised rate (≈ 38–63 GPUs; 19–32 at target); I4's 0.70 floor becomes a derived output (≈ 0.79) | — | CF-144, Y11-X8 |
| 11 | Y11-X8 | synthesis | (a) | ADR-054 §4 | K4's $361k / $163k lane figures are upper bounds; v2 prices the revised line | — | Y9-X3 |
| 12 | OQ-287 | OQ | (a) | ADR-054 §4 | ≈ 56× tier gap reported as a check row; basis "negotiated ≥ 2 providers + self-hosted lane", UNVERIFIED | ratify (low) | — |
| 13 | X1-G-62 | X1 | (a) | ADR-055 §2–§3 | headline on **booked** GPU-hours; used hours beside it | — | OQ-429 |
| 14 | CF-092 | CF | (b) | `55_K4` F4, D9 (lifecycle ≈ $1.37M); convention ADR-055 §3 | lifecycle figure adopted; older $1.25–1.55M figures superseded | — | X1-G-62, OQ-429 |
| 15 | Y12-X1 | synthesis | (a) | ADR-055 §3 | the triple $0.54M / $1.17M ($1.08M used) / $1.37M is recited with CF-092 | — | — |
| 16 | Y9-X14 | synthesis | (a) | ADR-055 §4–§5 | per-note placeholders retired; one price book; one compute unit | — | OQ-268, OQ-280 |
| 17 | OQ-268 | OQ | (a) | ADR-055 §5 | compute unit (CU, alias ACU): rate-card weights per class, published; $0.10 billed; COGS ≤ $0.04 internal | ratify (low) | OQ-280 |
| 18 | CF-201 | CF | (a) | ADR-055 §4 | `verify_large_usd_per_mtok` 0.7 retired; class M external (≈ 1.32) until a self-hosted ≈ 30B lane passes D6 (≈ 0.12) | — | OQ-280 |
| 19 | Y9-X15 | synthesis | (a) | ADR-055 §6 | I3's per-candidate target becomes a CT-375 ceiling; RK-175 disclosed; K1 measures Stage 0 at v0 | — | — |
| 20 | CF-080 | CF | (a) | ADR-055 §7 | proration and minimum-duration terms as UNVERIFIED price-book rows (OQ-383); not load-bearing | — | OQ-383 |
| 21 | Q-41f-2 | §Q | (a) | ADR-056 | EU spillover, FROZEN mode, 99.9% at C0; standby is the 99.99% upgrade path | ratify | OQ-368, CF-193 |
| 22 | CF-193 | CF | (a) | ADR-056 §2 | accepted, bounded risk under the spillover posture | ratify | OQ-368 |
| 23 | OQ-368 | OQ | (a) | ADR-056 | working default adopted | ratify | CF-193 |
| 24 | Y11-X7 | synthesis | (a) | ADR-056 §4 | lever #7 (`min_replicas_secondary` 2 → 1) blocked while ADR-056 stands | ratify | — |
| 25 | Q-41f-8 | §Q | (a) | ADR-057 | `55_K4` D2 portfolio; 12-month floor ceiling; 1-year as sensitivity | ratify | OQ-380 |
| 26 | OQ-380 | OQ | (a) | ADR-057 | working default adopted; owned hardware outside the spec | ratify | OQ-143 |
| 27 | OQ-143 | OQ | (a) | ADR-057 (posture); price half `55_K4` F4 | posture = D2; block rate $5.97 per GPU-hour | ratify | OQ-380 |
| 28 | Y5-X11 | synthesis | (b) | `55_K4` F4; recorded in ADR-057 | block prices read; migration figures re-priced | — | OQ-143 |
| 29 | Q-41f-9 | §Q | (a) | ADR-058 | class S within Exa-like prices; no premium SKU at C0 | ratify | OQ-381 |
| 30 | OQ-381 | OQ | (a) | ADR-058 | working default adopted; a shortfall goes to a self-hosted mid class or a priced SKU, never a silent upgrade | ratify | — |
| 31 | Y3-X4 | synthesis | (a) | ADR-059 §1–§2 | `t_disc`, `t_due`, `t_signal`, LD1, LD2, LR1 registered; L0 decomposed | — | — |
| 32 | Y6-X2 | synthesis | (a) | ADR-059 §4 | chain L8 → (L9) → L10 → L6 (→ L7); end to end measured as L0-KE on canaries | — | X1-G-43 |
| 33 | CF-228 | CF | (a) | ADR-059 §3 | L2 keeps B3's definition; F2's "live L2" becomes L8's vendor class (p99 ≤ 15 min) | — | X1-G-43 |
| 34 | X1-G-43 | X1 | (a) | ADR-059 §3 | as CF-228 | — | CF-228 |
| 35 | OQ-117 | OQ | (a) | ADR-059 §1 | `t_mod` registered, `extended` only; never orders, never filters; B1 names the fields | — | — |
| 36 | X1-G-65 | X1 | (a) | ADR-059 §5–§6 | K2 SLIs for LD2, LR1, L8, L9, L10, RM0 and cancellation; I4 drill 6 in CT-360 | — | OQ-432 |
| 37 | Y3-X7 | synthesis | (a) | ADR-059 §6 | global drill id `<ROW>-FD-<n>`; `K2-n` aliased `K2-FD-n` | — | — |
| 38 | OQ-053 | OQ | (b) | Q-38 (G1 B15); restated in ADR-060 | fusion weights are configuration; linear probes stay excluded | — | — |
| 39 | OQ-102 | OQ | (a) | ADR-060 (C-rules) | synthesised selector rules are configuration | ratify | Y6-X7 |
| 40 | OQ-120 | OQ | (a) | ADR-060 (off-the-shelf; C-stats) | released heads as released; exemplar centroids are closed-form statistics | ratify | — |
| 41 | OQ-173 | OQ | (a) | ADR-060 (C-rules, C-stats, C-policy) | wrappers, vote weights and Platt calibrators allowed; CERES-style classifiers excluded | ratify | Y6-X7 |
| 42 | OQ-184 | OQ | (a) | ADR-060 (C-stats, C-policy) | EM-fitted m/u, TF tables and band maps allowed | ratify | Y6-X7 |
| 43 | OQ-198 | OQ | (a) | ADR-060 (C-stats, C-policy) | per-source posteriors, copy probabilities and Platt calibrators allowed | ratify | Y6-X7 |
| 44 | OQ-223 | OQ | (a) | ADR-060 (strata and PPI are C-stats; B8 scope) + ADR-061 (judges) | yes to both, as hedged | ratify | Y6-X7, Y6-X8 |
| 45 | OQ-250 | OQ | (b) | Q-38 (G1 B15); class C-policy in ADR-060 | ≤ 8 scalars per class is "a handful" | — | — |
| 46 | OQ-320 | OQ | (a) | ADR-060 (C-index) | PCA/ITQ/OPQ rotations allowed; M-class gate | ratify | — |
| 47 | OQ-326 | OQ | (a) | ADR-060 (C-index) | centroids, PQ codebooks and random rotations allowed; M-class gate | ratify | — |
| 48 | Y6-X7 | synthesis | (a) | ADR-060 | one ruling for OQ-173/184/198/223 | ratify | — |
| 49 | OQ-185 | OQ | (a) | ADR-060 §6 | B8 binds bulk extraction only; ER escalation band (≤ 0.5%) via gateway on class M | ratify | Y6-X8 |
| 50 | Y6-X8 | synthesis | (a) | ADR-060 §6 | one ruling for OQ-185/223 | ratify | — |
| 51 | Q-41f-3 | §Q | (a) | ADR-061 | judges of any class behind the Q-30 gateway; independence; no tenant text | ratify | OQ-356 |
| 52 | OQ-356 | OQ | (a) | ADR-061 | working default adopted; PPI is configuration (ADR-060) | ratify | — |
| 53 | Q-41f-4 | §Q | (a) | ADR-062 | designed; run only under an explicit grant plus K3's terms check | ratify | OQ-357 |
| 54 | OQ-357 | OQ | (a) | ADR-062 | ≈ $175 per pass exceeds the $10 Q-12 cap; a smoke slice only without a raise | ratify | — |
| 55 | Q-41f-5 | §Q | (a) | ADR-063 | one `human` group; capacity lengthens gates, never weakens them | ratify | OQ-358 |
| 56 | OQ-358 | OQ | (a) | ADR-063 §1 | `k1_label_hours_per_day` 20 + 420 h per judge version, as parameters | ratify | — |
| 57 | OQ-186 | OQ | (a) | ADR-063 §5 | structural operations on prominent persons reviewed from C0; interface in scope, staffing not | ratify | — |
| 58 | OQ-222 | OQ | (a) | ADR-063 §1 | `f6_label_hours_per_day` 80 as a parameter | ratify | — |
| 59 | Y6-X10 | synthesis | (a) | ADR-063 | F3 (≈ 168 h/day), F6, K1 and K3 hours consolidated (≈ 296 h/day); one placeholder rate | ratify | — |
| 60 | Q-41f-6 | §Q | (a) | ADR-064 | opt-in eval log at C2, region-confined, never default | ratify | OQ-071 |
| 61 | OQ-239 | OQ | (a) | ADR-064 §2 | separate `eval_exploration` flag; logging consent does not cover randomised plans | ratify | OQ-071 |
| 62 | CF-188 | CF | (a) | ADR-065 §1 | K1 D6.3 governs; H4 D14, G2 D11 and REQ-I1-20 amended | — | OQ-359 |
| 63 | OQ-359 | OQ | (a) | ADR-065 §1 | judge-only never sufficient for M, A or circularity-sensitive releases | — | CF-188 |
| 64 | CF-189 | CF | (a) | ADR-065 §2 | S-QC07 out of paired gates; census on latest release + lane SLIs | — | — |
| 65 | CF-190 | CF | (a) | ADR-065 §3 | frames are retention roots on cold storage; G5 confirms capacity (OQ-360) | — | OQ-360 |
| 66 | Y11-X6 | synthesis | (a) | ADR-065 §4 | one precondition list per K1 class; CT-214 merged into CT-345 | — | — |
| 67 | Y11-X4 | synthesis | (a) | ADR-065 §5 | gate pass, waiver, post-pass rollback and determinism alarms; weekly report | — | OQ-366 |
| 68 | CF-121 | CF | (a) | ADR-066 | IR / KE / query projection | — | — |
| 69 | CF-134 | CF | (a) | ADR-066 | fusion window W / passage window | — | — |
| 70 | CF-150 | CF | (a) | ADR-066 | KE statement / synthesis statement | — | X1-G-39 |
| 71 | X1-G-39 | X1 | (a) | ADR-066 | "KE claim" in B4/H3/H4/H5 → "KE statement item" (facet of CF-150) | — | CF-150 |
| 72 | CF-151 | CF | (a) | ADR-066 | fetch attempt / job attempt | — | — |
| 73 | CF-226 | CF | (a) | ADR-066 | CT-271 `pending → posted \| voided`; `held` only for uncertain COGS | — | X1-G-40 |
| 74 | X1-G-40 | X1 | (a) | ADR-066 | as CF-226 | — | CF-226 |
| 75 | Y9-X17 | synthesis | (a) | ADR-066 | pointer to CF-150 and CF-151 | — | — |
| 76 | Y9-X2 | synthesis | (a) | ADR-066 | `verify-nli` / `screen-small` / `verify-large` / verifier role / migration verify | — | CF-149 |
| 77 | CF-149 | CF | (a) | ADR-066 §2 | `verify_nli_*` vs `screen_small_*` worksheet ids | — | Y9-X2 |
| 78 | Q-41a | §Q | (a) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | Y12-X3 |
| 79 | Y12-X3 | synthesis | (a) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | — |
| 80 | Q-41b | §Q | (b) | Q-41(b); ADR-067 (withdrawn) | *(omitted from the public edition)* | — | — |
| 81 | Q-41d | §Q | (b) | Q-41(d); ADR-067 (withdrawn) | *(omitted from the public edition)* | — | OQ-040 |
| 82 | OQ-040 | OQ | (a) | ADR-067 (withdrawn); ledger amendments ADR-068 §9 | *(omitted from the public edition)* | — | — |
| 83 | CF-206 | CF | (a) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | Y12-X5 |
| 84 | Y12-X5 | synthesis | (a) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | CF-206 |
| 85 | Y12-X4 | synthesis | (b) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | — |
| 86 | Y12-X7 | synthesis | (a) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | — |
| 87 | Y12-X8 | synthesis | (a) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | — |
| 88 | Y12-X9 | synthesis | (a) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | — |
| 89 | CF-078 | CF | (a) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | — |
| 90 | OQ-391 | OQ | (a) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | — |
| 91 | OQ-024 | OQ | (a) | ADR-067 (withdrawn) | *(omitted from the public edition)* | — | — |
| 92 | OQ-022 | OQ | (b) | Q-34 | *(omitted from the public edition)* | — | — |
| 93 | Q-41e | §Q | (b) | Q-41(e) (executed); recorded in ADR-068 §1 | working tree neutralised; history per Q-40(a) | — | CF-203 |
| 94 | CF-203 | CF | (b) | Q-41(e); ADR-068 §1 | resolved | — | — |
| 95 | CF-204 | CF | (a) | ADR-068 §2 | *(omitted from the public edition)* | — | — |
| 96 | CF-027 | CF | (a) | ADR-068 §3 | replacement text for T2, T3, T9 and two §2.3 rows; coordinator applies | — | CF-202 |
| 97 | CF-007 | CF | (b) | `07_A2` F3; REQ-A2-01; Q-37 | resolved: prefixes mandatory; corpus removed | — | — |
| 98 | OQ-007 | OQ | (b) | Q-29(a) | answered | — | — |
| 99 | OQ-008 | OQ | (b) | Q-29(b) | answered | — | OQ-028 |
| 100 | OQ-009 | OQ | (b) | Q-29(c) | answered | — | — |
| 101 | OQ-019 | OQ | (b) | Q-29(f) | answered | — | — |
| 102 | OQ-021 | OQ | (b) | Q-29(e) | answered | — | — |
| 103 | OQ-028 | OQ | (b) | Q-29(b); Q-37 | answered: no delta triage | — | OQ-008 |
| 104 | OQ-029 | OQ | (a) | ADR-068 §6 | the fold convention stands; no new column | — | — |
| 105 | OQ-276 | OQ | (b) | `52_K1` exists | answered | — | — |
| 106 | Y4-N10 | synthesis | (a) | ADR-068 §8 | INV-47 → `23_D3` D5; DI-227 → D3; DI-228 → D4/D5; D1–D3 already `done` | — | — |
| 107 | Y11-X10 | synthesis | (a) | ADR-068 §10 | each K-stream CF closes through its owning ADR | — | — |

**Counts.** (a) 87 · (b) 20 · (c) 0 as primary (one sub-part in item 82) · (d) 0. By kind: CF 24, OQ 39, X1 5, synthesis 27, §Q 12. **Register aliases updated with their items:** OQ-429 (X1-G-62), OQ-432 (X1-G-65), CF-228 (X1-G-43), CF-226 (X1-G-40), X1-G-39 facet of CF-150; also OQ-071 (with ADR-064), OQ-280 (with ADR-055), OQ-383 (with CF-080), OQ-360 (G5 confirmation, with CF-190) and OQ-366 (with Y11-X4).

## 3. Single-owner interface table (28 contracts)

Status codes: **confirmed** (X2 found no change needed), **amended** (by the named ADR), **merged**. All of them remain `proposed` until G2.

| CT | Interface | Producer | Consumers | Owner row | Status at X2 |
|---|---|---|---|---|---|
| CT-019 | *(omitted from the public edition)* | — | — | — | — |
| CT-020 | *(omitted from the public edition)* | — | — | — | — |
| CT-064 | Capacity worksheet (`assumptions.csv`, `capacity.py`, `capacity_output.md`) | B2 | every plane row C–K, K4, X4 | B2 worksheet owner; X2 is the one-time v2 writer (ADR-054) | amended by ADR-054 (v2 regeneration, anchors, population names, price-book pin), ADR-055 (price groups imported), ADR-063 (`human` group), ADR-066 (renames) |
| CT-214 | Gate record (F6) | F6 (K-class records) | F1–F5 activation CAS, K2 | K1 (placed by seam) | merged into CT-345 (ADR-065 §4) |
| CT-340 | `EvalSuite@v` + slice registry | K1 | runner, owners, K2 | K1 | amended by ADR-065 (S-QC07 becomes a census) |
| CT-341 | `QuerySet@v` with provenance and partitions | K1 | suites, F6 | K1 | amended by ADR-064 (provenance kind (e) only under `eval_logging`, C2) |
| CT-342 | `EvalFrame` | K1 | runner, G5 pin pool, E1 retention roots | K1 | amended by ADR-065 §3 (retention roots, ≤ 2 live, expiry) |
| CT-343 | `Judgment` | K1 judging service | estimators, samplers | K1 | confirmed (ADR-061: never a fit label) |
| CT-344 | `EvaluationRequest` | artifact owners | K1 runner | K1 | confirmed; class derived from the digest diff (ADR-065); bundle contents ADR-018 |
| CT-345 | Gate record fields (adopts CT-214) | K1 | every activation CAS, K2, E5 | K1 | amended by ADR-065 §4 (one schema; precondition list per class) |
| CT-346 | Judge registry entry | K1 | judging service, I4 gateway | K1 | amended by ADR-061 (any class via the gateway; excluded families include the judge's own family when it serves product) |
| CT-347 | Calibration report | K1 | runner, owners | K1 | confirmed (ADR-061, ADR-063: 420 h per judge version) |
| CT-348 | Online quality aggregates | serving runtime (H2) | K1, K2, H1, D3/C2 | K1 | confirmed (never a gate; ADR-064 consent flags) |
| CT-349 | Comparison run record | K1 | RK-004 tracking, K4 | K1 | amended by ADR-062 (grant id, spend, terms check; "no run" record) |
| CT-350 | Measurement report | K1 | OQ owners, B2 worksheet | K1 | confirmed (feeds v3 regeneration, ADR-054) |
| CT-351 | Telemetry envelope and metric schema | every plane | K2 sinks, K1, K4 | K2 | amended by ADR-059 (lane and `t_ke_commit{kind}` labels) |
| CT-352 | SLO registry | K2 | alerting, dashboards, J1 status, K1 | K2 | amended by ADR-059 (lane and cancel SLIs), ADR-056 (targets), ADR-065 (gate-health series) |
| CT-353 | Alert contract | K2 | on-call | K2 | amended by ADR-059 (RM0 and dispatch-after-cancel page) and ADR-065 (gate health tickets) |
| CT-354 | Data-quality check registry and verdicts | plane owners | E2, G5, F5/F6 activation | K2 | amended by ADR-065 §4 (required for classes D, M, X, K) |
| CT-355 | URL dossier query | K2 | support, owners, K3 | K2 | confirmed; 58_X1's additive stage 13 "Citation" (REQ-X1a-09) accepted as additive |
| CT-357 | Authoritative-state register | plane owners | K2, K3, E5, X3 | K2 | confirmed |
| CT-358 | Coordination service API | K2 (contract); X3 picks the technology (Q-7) | C1/C4, E1, E2, E4, F5, G5, I4, K3 | K2 | confirmed (INV-179) |
| CT-359 | Region state record | K2 | J1, H2, lanes, F5, G5 | K2 | confirmed (ADR-056 posture) |
| CT-360 | Drill catalogue and results | K2 | owners, X4 | K2 | amended by ADR-059 §6 (global ids `<ROW>-FD-<n>`; `I4-FD-6`; lane drills) |
| CT-372 | Price book | K4 | I4, I2, I3, E2, E3, E5, C2, C5, D3, J1 (lease sizing), K2 | K4 | amended by ADR-055 (single rate source; class rows replace placeholders; proration rows; hand-off rows) |
| CT-373 | Unit-cost table | K4 | D3, C2, C5, H1/H2, I1/I2/I3, K1 | K4 | amended by ADR-054 §8 and ADR-055 (cites worksheet v2 and price-book versions; booked-hour convention) |
| CT-374 | COGS roll-up | K4 (from CT-148, CT-277, CT-102, CT-095, CT-087, invoices) | K2, finance | K4 | confirmed (INV-189) |
| CT-375 | Cost ceilings | K4 | I1, H2, I2, I3, C6 | K4 | amended by ADR-055 §6 (I3 per-candidate ceiling), ADR-058 (class S ceilings stand) |

## 4. Invariant table (17 invariants, end to end)

"Holds end to end" combines `58_X1` §4's per-walk results with the contract mechanisms. "Not walk-exercised" means that no X1 walk traced the invariant, and the verdict rests on its enforcing contract.

| INV | Statement (short) | Holds end to end | Evidence |
|---|---|---|---|
| INV-7 | Distinct, named clocks; every lane metric names start, end, population, quantile, region | **yes, with ADR-059** | held on walks (a) and (d); at risk on (b) through X1-G-43 (vendor L2's two end events); unregistered clocks and lanes (Y3-X4, Y6-X2, OQ-117) and missing SLIs (X1-G-65). ADR-059 registers them and amends the wording |
| INV-23 | Every capacity figure names population, unit, scenario and worksheet id | **yes, with ADR-054 and ADR-066** (plus ADR-021) | not walk-exercised (document invariant). Violations found: Exa anchors without dates (CF-005, CF-015), KE population names (Y12-X2, ADR-021), duplicate `verify_*` ids (CF-149), the superseded cost row (Y11-X11). Mechanism: `capacity.py --check` and the usage check (REQ-B2-02), plus ADR-066's lint |
| INV-169 | Kind-matched gate class at activation | **yes, with ADR-065** | held on walk (a); two activation artifacts with no stated rule (Y11-X6) become one precondition list per class; CT-214 merged into CT-345 |
| INV-170 | Judge and gold independence | **yes, with ADR-061** | not walk-exercised; `52_K1` D5 and CT-346 excluded families; ADR-061 extends exclusion to gateway judges' own families; gold rule per OQ-K1-6 |
| INV-171 | Named evaluation numbers | **yes** | not walk-exercised; CT-345 fields (REQ-K1-02); unchanged by X2 |
| INV-172 | Census for zero tolerance | **yes, with ADR-065** | not walk-exercised; REQ-K1-05; freshness moves to a census plus lanes (CF-189) |
| INV-173 | No tenant text in evaluation data except opt-in, region-confined | **yes, with ADR-064** (ADR-017 applies it) | held on walk (a); at risk on (e) through X1-G-36 (dark reads on non-opted-in traffic). ADR-064 §4 constrains dark reads |
| INV-174 | Per-slice gating, worst slice reported | **yes** | held on walk (a); implements G1 B16 (Q-38) |
| INV-175 | Determinism canary | **yes** | not walk-exercised; REQ-K1-08; ADR-065 adds a canary-failure alarm |
| INV-176 | Named measurement; quantiles merged, never averaged | **yes, with ADR-059** | held on walk (a); L8–L10, LD2, LR1, RM0 and cancellation had no SLI (X1-G-65). ADR-059 §5 |
| INV-177 | Telemetry is subordinate; sink content classes | **yes** | not walk-exercised (K2-8 drill); CT-351 sink classes; REQ-K2-02/03 |
| INV-178 | Tested restores; deny set first | **yes** | held on walk (d) (restore with the current deny set; K2-7); REQ-K2-19/20 |
| INV-179 | No authority from time alone (epochs, self-fence) | **yes, with other clusters' ADRs** | through INV-12: held on (a), (b) and (d); (c) fence wording X1-G-51 → ADR-044; (e) register retiring A at cutover X1-G-29 → ADR-016. CT-358 unchanged |
| INV-188 | Cost and price never mix | **yes, with ADR-055** | not walk-exercised end to end; walk (c)'s billed-unit contradiction (X1-G-24, CF-217 → ADR-043) sits beside it. ADR-055 makes worksheet price rows imports from a pinned price-book version |
| INV-189 | Every dollar attributed (≥ 99.9%) | **yes** | not walk-exercised; CT-374, REQ-K4-14; walk (c)'s double metering id (X1-G-41 → ADR-045) concerns INV-16, not attribution |
| INV-190 | Forward-only repricing; commitments ≤ 12-month floor | **yes, with ADR-057** | REQ-K4-03, REQ-K4-13; ADR-057 §2 adds the utilisation review |
| INV-191 | Unit costs reproducible from (worksheet version, price-book version) | **no today; yes with ADR-054 and ADR-055** | K4's reconciled ≈ $8.68M (§1.4) and the stream deltas are synthesis arithmetic outside the worksheet. ADR-054 §8 regenerates and pins the price-book version |

## 5. ADRs and cross-cluster hand-offs

### 5.1 ADRs written (all `Proposed`, Ticket X2)

| ADR | File | Items | G2 |
|---|---|---|---|
| ADR-054 | `docs/adr/ADR-054-capacity-worksheet-v2.md` | 12 | — |
| ADR-055 | `docs/adr/ADR-055-cost-conventions-and-price-book.md` | 8 | CU publication (low) |
| ADR-056 | `docs/adr/ADR-056-region-loss-posture.md` | 4 | ratify |
| ADR-057 | `docs/adr/ADR-057-commitment-posture.md` | 4 | ratify |
| ADR-058 | `docs/adr/ADR-058-premium-synthesis-skus.md` | 2 | ratify |
| ADR-059 | `docs/adr/ADR-059-lane-and-clock-registry-v2.md` | 7 | — |
| ADR-060 | `docs/adr/ADR-060-hd9-boundary-across-planes.md` | 13 | ratify |
| ADR-061 | `docs/adr/ADR-061-judges-above-write-pool-cap.md` | 2 | ratify |
| ADR-062 | `docs/adr/ADR-062-comparison-adapter.md` | 2 | ratify |
| ADR-063 | `docs/adr/ADR-063-label-capacity-and-human-effort.md` | 5 | ratify |
| ADR-064 | `docs/adr/ADR-064-opt-in-evaluation-logs.md` | 2 | ratify |
| ADR-065 | `docs/adr/ADR-065-evaluation-gate-evidence.md` | 6 | — |
| ADR-066 | `docs/adr/ADR-066-glossary-and-lint.md` | 10 | — |
| ADR-067 | `docs/adr/ADR-067-withdrawn.md` | 15 | — |
| ADR-068 | `docs/adr/ADR-068-register-and-program-text-closures.md` | 15 | — |

The item counts sum to 107. **Additional ADRs needed:** none.

### 5.2 Hand-offs and constraints across clusters

- **Into ADR-054 (numbers last; plan §4 item 6).** Every cluster hands its worksheet deltas to ADR-054 as DI rows with the disposing ADR named. Known inputs: acquisition rows (CF-052, CF-055, CF-056, CF-058, CF-063, CF-207, Y3-X5, via the `acquisition-storage` DI list); ADR-014 (T2 tally, NVMe IOPS); ADR-016/ADR-017 (dual-write pool, DI-483; T0 rescoring bytes, DI-482); ADR-019 (pools restated); ADR-021/ADR-025 (KE populations and folds); ADR-026 (entity-page population, DI-481); ADR-030 (`product` out of the KE hot set, Q-39(d)); ADR-045 (Agent, Monitor and Answer sizing). The regeneration waits for all of them.
- **ADR-064 → ADR-017.** Dark reads copy tenant queries only from `eval_logging` tenants in-region. Otherwise they run on eval or synthetic sets or on aggregate-only comparisons (X1-G-36).
- **ADR-065 → ADR-017.** Migration gates are class M and need human diff labels on every gated slice. That sets the label load behind X1-G-34 within ADR-063's capacity.
- **ADR-060 → every plane.** Each fitted artifact's registry entry declares C-policy, C-stats, C-index or C-rules. Registries refuse unclassed artifacts and weight changes.
- **ADR-059 ← ADR-022, ADR-023.** The L9 and L10 semantics are theirs, and ADR-059 registers the ids, SLIs and drills. If `removal-compliance` names RM0's receipt clock, its name wins over `t_rm_recv`.
- **ADR-056 ↔ ADR-034.** EU h_min under N−1 (Y8 X-6) is ADR-034's. Lever #7 stays blocked while ADR-056 stands.
- **ADR-066 runs after** ADR-008, ADR-021, ADR-027, ADR-040 and ADR-045 have fixed their terms.

## Open questions

1. **Worksheet v2 timing.** Regeneration must wait for every cluster's ADRs. If any cluster lands late, the consolidator should still run ADR-054 once and list the missing deltas under "unapplied", rather than run two partial regenerations.
2. **Provider capacity (OQ-287).** Whether negotiated LLM capacity at ≈ 56× one self-serve tier is obtainable is UNVERIFIED. The hedge is the self-hosted lane as overflow, through a v3 regeneration.
3. **Spillover estimate.** K2's N14 is GPU-bound, and index-replica CPU is unverified. ADR-056's posture depends on it, and K2 measures it at v0.
4. **Annotator rate.** `annotator_usd_per_h` is a placeholder. No dollar figure for human effort may be quoted until K4 reads one.
5. **New §Q candidates** (returned as q-candidates): G2 ratification of the eight working-default and interpretation ADRs. The only new operator-facing choices are the comparison-adapter grant with a Q-12 cap raise, and CU publication.

## Spec requirements emitted

Provisional local ids; the consolidator assigns final ids.

1. **REQ-X2-fcc-01 (MUST)** Worksheet v2 is produced as one change set from the dispositioned DI rows, each line citing its disposing ADR. Undisposed DI rows are listed as unapplied. *Acceptance:* `capacity.py --check` passes, the output has an "unapplied deltas" section, and it records the price-book version.
2. **REQ-X2-fcc-02** *(omitted from the public edition)*
3. **REQ-X2-fcc-03 (MUST)** Every reservation cost names `gpu_h_booked` and `gpu_h_used`. The headline is booked. *Acceptance:* E5 plans cite both, plus the lifecycle figure.
4. **REQ-X2-fcc-04 (MUST)** Every fitted artifact declares one HD-9 class (C-policy, C-stats, C-index, C-rules). Registries refuse unclassed artifacts and any weight change to a registered model. *Acceptance:* a registry lint test with an unclassed artifact and a modified-weight artifact.
5. **REQ-X2-fcc-05 (MUST)** Every lane in registry v2 has a K2 SLI or is labelled `reported`, and `t_ke_commit` carries its transaction kind. *Acceptance:* the metric-catalogue lint lists no lane without an SLI or a label.
6. **REQ-X2-fcc-06 (SHOULD)** Drill ids use `<ROW>-FD-<n>` in CT-360, Part XIII and the walk files' maps. *Acceptance:* no duplicate drill id across the catalogue.
7. **REQ-X2-fcc-07 (MUST)** The activation CAS checks the precondition list for the artifact's K1 class (ADR-065 §4). *Acceptance:* an M-class activation with a gate record but no CT-354 verdict is refused.
8. **REQ-X2-fcc-08 (MUST)** Tenant policy carries `eval_logging` and `eval_exploration`, both off by default. Exploration requires both. *Acceptance:* a router exploration on a tenant with only `eval_logging` is refused.
9. **REQ-X2-fcc-09 (MUST)** A comparison-adapter run requires a recorded operator grant id and K3 terms confirmation in CT-349. *Acceptance:* a run without a grant id is refused before dispatch.
10. **REQ-X2-fcc-10 (SHOULD)** Normative text uses qualified forms of registered homonyms, and the spec build lint fails on a bare homonym. *Acceptance:* the lint fixture with "statement" in a REQ fails.
11. **REQ-X2-fcc-11 (SHOULD)** K2 reports gate pass rate, waiver rate, post-pass rollback rate and determinism-canary failures weekly. *Acceptance:* the weekly report exists.

## Register deltas

- **Sources:** none (no external source read; E5 composition).
- **Claims:** none new.
- **Conflicts:**
  - Status per §2: CF-005, CF-015, CF-080, CF-121, CF-134, CF-144, CF-149, CF-150, CF-151, CF-188, CF-189, CF-190, CF-193, CF-201, CF-202, CF-204, CF-206, CF-226, CF-228 and CF-027 → resolved by the named ADR (Proposed).
  - CF-092, CF-203 and CF-007 → resolved by the cited ruling or note.
  - CF-078 → resolved (ADR-067).
- **Open questions:**
  - Status per §2. The OQ rows with (a) → answered by the named ADR. Those for ADR-056…ADR-058 and ADR-060…ADR-064 read "working default; G2 ratifies".
  - The (b) rows → answered by the cited ruling.
  - Aliases: OQ-429, OQ-432, OQ-071 and OQ-280 → answered with their items. OQ-383 → partly (proration rows UNVERIFIED). OQ-360 → still G5's (capacity confirmation). OQ-366 → answered (ADR-065 §5).
- **Contracts:** status per §3. CT-214 → merged into CT-345.
- **Invariants:**
  - INV-7 wording amended (ADR-059 §7).
  - INV-23 and INV-169…INV-179 and INV-188…INV-190 → "ratified at X2 (G2 pending)", with §4's evidence.
  - INV-191 → "holds after ADR-054 regeneration".
  - INV-47 provenance cell corrected (ADR-068 §8).
- **Glossary:**
  - Qualified terms per ADR-066 §1: IR projection, query projection, fusion window W, passage window, KE statement, synthesis statement, KE statement item, fetch attempt, job attempt, migration verify, `verify-nli`, `screen-small`, `verify-large`, verifier role.
  - CT-271 reservation states `pending → posted | voided`; `held` (uncertain COGS).
  - Compute unit (CU), alias ACU.
  - Lanes LD1, LD2, LR1, L8, L9, L10, RM0 and L0-KE; clocks `t_disc`, `t_due`, `t_signal`, `t_mod`, `t_rm_recv`.
  - C-policy, C-stats, C-index, C-rules.
  - Booked, used and provisioned GPU-hours.
- **Design inputs (worksheet v2 rows, through ADR-054):**
  - group `anchor` (dated Exa counts);
  - `price_book_version`;
  - `gpu_h_booked`, `gpu_h_used`, `gpu_h_provisioned`;
  - `provider_tier_tok_per_min` (check row);
  - `llm_quota_interactive_floor` as a derived output;
  - group `human` (`k1_label_hours_per_day`, `k1_judge_calibration_hours`, `f6_label_hours_per_day`, `f3_reviews_per_day`, `f3_review_min`, `k3_removal_review_hours_per_day`, `human_hours_per_day_total`);
  - `annotator_usd_per_h` (price book, placeholder);
  - `telemetry_share_max` 0.02;
  - a US standby scenario column;
  - renames `verify_nli_params`/`_mfu` and `screen_small_params`/`_mfu`;
  - the retirements listed in ADR-055 §4.
- **Risks:** RK-175 stays (disclosed in Part X, ADR-055 §6). CF-193 is recorded as an accepted bounded risk (ADR-056).
