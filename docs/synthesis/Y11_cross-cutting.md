# Y11 — Cross-cutting stream synthesis (L2): evaluation and release gates, observability and reliability, security, legal and compliance, and the cost model

**Stream:** K (cross-cutting; spec Part XII)
**Ledger row:** Y11 (synthesises K1–K4; reads HLD v1 `Y2` as the frozen frame, Q-38)
**Written:** 2026-11-30 (`date -u` at writing: 2026-11-30T04:35:43Z)
**Author:** claude-opus-5-5 (stream-synthesis worker, common brief v3, YSTREAM brief; W3 under Q-25)
**Mode:** living until stream K closes, then frozen (`docs/synthesis/README.md`).
**Confidence overall:** medium. The mechanism families are well grounded: each K note composes upstream plane decisions with E4 literature, statute text or specifications read in-row (`52_K1` header; `53_K2` header; `54_K3` header; `55_K4` header). Medium on composition, because the four notes were written **in parallel** in W3 and did not read each other: two of them propose different fixes for the same home-region-loss flaw in removal (§9.3 X-1), and several hand-offs between them land nowhere (§9.3 X-3…X-6). Low-medium on every PROPOSED number: label hours, review staffing, RPO/RTO, availability targets, ρ ceilings and usage shapes are E5 inputs that v0 must measure (`52_K1` D14; `53_K2` header; `54_K3` N4–N5; `55_K4` OQ-K4-6). Low on Exa internals. Exa discloses its public evaluation method, a status page, its security posture, its price book and its ZDR texts. It says nothing about its release gating, DR design, removal process or costs (§3).

> **No new facts.** This file restates notes and registers only. Every statement cites a note finding or decision (`52_K1` D7, `53_K2` F8, `54_K3` D1, `55_K4` DD3), a capacity id quoted by a note (`` `region_share_primary` ``), or a register id (`CL-`, `CT-`, `INV-`, `CF-`, `OQ-`, `RK-`, `DI-`, `IP-`). All four K notes are folded (`docs/research/README.md` rows 52_K1, 53_K2, 54_K3, 55_K4: "done (folded)"); **no K row's note is missing, so there is no gap to state.** This file uses final register ids and gives the note's provisional id on first use where it helps, for example INV-179 = `INV-K2-d`. A line that adds, compares or combines numbers from two notes says "synthesis arithmetic". A line that proposes how X2 might reconcile notes says "reconciliation proposal (synthesis)". Neither kind adds a fact. Exa facts are as of 2026-11-29/30 (Q-20). Labels follow meta-plan §5.1: **DOCUMENTED** (E2) · **DISCLOSED** (E1, dated) · **DISPLAYED** (a first-party page as shown on a date) · **INFERRED** · **PROPOSED** (ours) · **UNKNOWN**.

---

## 1. Scope & inputs

**Rows covered:** K1 (evaluation science), K2 (observability and reliability, including the A5 gap G-3 consensus/replication/fencing primer), K3 (security, legal and compliance, "limited to what the design must enforce"), K4 (cost model). Ledger rows K1–K4 (`docs/research-ledger.md`, stream K table).

**Notes read** (header, verdict, requirements and numbers, decisions, failure drills, evolution, invariants, reference-product notes, open questions, REQ lists and register deltas; individual findings read where cited):

| Note | Path | Findings · decisions · REQs | Folded register ids (provisional → final) |
|---|---|---|---|
| 52_K1 | `docs/research/52_K1_evaluation-science.md` | F1–F13 · D1–D15 · drills #1–#10 + advanced drill · REQ-K1-01…34 | CT-340…350 (`CT-K1-1…11`); CT-213, CT-214 extended; CT-308, CT-314, CT-086, CT-097, CT-132 producer additions; INV-169…175 (`INV-K1-a…g`); INV-101…106 extended; CL-700…708 (`CL-K1-1…9`); CF-188…190 (`CF-K1-1…3`); OQ-359…367 (`OQ-K1-1…9`); RK-222…228 (`RK-K1-1…7`); DI-459…464 (`DI-K1-1…6`); sources S-922…931 plus re-reads (S-088, S-118, S-175) |
| 53_K2 | `docs/design/53_K2_observability-reliability.md` | F1–F14 · D1–D12 · §6 primer · drills K2-1…K2-14 · REQ-K2-01…30 | CT-351…360 (`CT-K2-1…10`); INV-176…180 (`INV-K2-a…e`); INV-4 confirmed; CL-709…716; CF-191…195 (`CF-K2-1…5`); OQ-368…374 (`OQ-K2-1…7`); RK-229…234 (`RK-K2-1…6`); DI-465; sources S-932…945 plus re-reads (S-238) |
| 54_K3 | `docs/research/54_K3_security-legal-compliance.md` | F1–F14 · D1–D12 · §7 deep dives · drills K3-FD-1…15 · REQ-K3-01…33 | CT-361…371 (`CT-K3-1…11`); INV-181…187 (`INV-K3-a…g`); INV-4, INV-52, INV-68 refined; CL-717…728 (`k3-c1…c12`); CF-196…198 (`k3-cf1…3`); CF-094, CF-152, CF-158 dispositions; OQ-375…379 (new q-candidates); OQ-348 updated; ≈ 16 OQs closed (proposed); RK-235…240 (`k3-rk1…6`); DI-466; sources S-946…963 plus re-reads (S-026, S-055, S-501, S-561, S-918) |
| 55_K4 | `docs/design/55_K4_cost-model.md` | F1–F8 · DD1–DD7 · D1–D9 · FM-1…FM-7 · REQ-K4-01…24 | CT-372…375 (`CT-K4-1…4`); INV-188…191 (`INV-K4-a…d`); CL-729…741 (`CL-K4-1…13`); CF-199…202 (`CF-K4-1…4`); OQ-380…386 (`OQ-K4-1…7`); OQ-280, OQ-269, OQ-136, OQ-143 answered in part; RK-241…244 (`RK-K4-1…4`); DI-467…475; sources S-964…970 plus re-reads (S-045, S-052, S-061) |

**Register rows read:** contracts CT-213, CT-214, CT-340…375; invariants INV-166…191 (and INV-4, INV-12 as cited by the notes); conflicts CF-188…202; open questions OQ-348, OQ-349, OQ-359…386; risks RK-222…244; design inputs DI-141, DI-153, DI-181, DI-249, DI-354, DI-426, DI-459…475; claims CL-700…741; sources (row counts per note only). **Frame:** `Y2` §4.1 (the cross-cutting box: K3 removal service, K1 evaluation plane, K2 observability, K4 cost), §4.2 (component-register rows "Removal service", "Evaluation plane", "Observability & reliability", "Cost model"), §6.2 (the cost row: $8.25M/month list excluding LLM; tokens unpriced), §7 (removal and `D_max`), §9.3 R7 and §10 C6 (CT-B3-07 and INV-4 frozen at G1 so W2 could build against them), B10 and B16 (G1 rulings routed to K4 and K1), §13 (OQ-B3-06, OQ-B3-08, RK-B3-02 routed to K2/K3/K1). Upstream syntheses were read only where a K note answers one of their items (Y8 X-5, X-6, X-13; Y9 X-3, X-14, X-15; Y10 X-2, X-4).

**Register-state notes for the coordinator** (not contradictions in substance):
- The ledger table still shows K1–K4 as `open` (`docs/research-ledger.md` lines for K1–K4), while the research index lists all four as "done (folded)".
- The invariants register cites contracts in a self-referencing form, e.g. INV-169 "CT-345 (CT-345)" and INV-176 "CT-351 (CT-351)". The fold replaced provisional ids on both sides of the parenthesis. It should read "CT-345 (CT-K1-6)" and so on. The contracts register has the correct pairs (CT-340…375).
- K3 used lower-case provisional ids (`k3-c*`, `k3-cf*`, `k3-rk*`) and did not number its contracts or OQs in the register-delta section. The fold assigned CT-361…371 from the note's §3 table, and new q-candidates as OQ-375…379. OQ-348 (robots precedence) was updated in place.
- K3 "closes (proposed)" about sixteen upstream OQs (OQ-311, OQ-309, OQ-267, OQ-119, OQ-163, OQ-187, OQ-078, OQ-085, OQ-092, OQ-086, OQ-073, OQ-072, OQ-080, OQ-097, OQ-352, OQ-B3-06; `54_K3` Register deltas, Open questions). This synthesis did not check every one of those register rows for a closure annotation. **OQ-B3-06 is closed by K3 with a reading that K2 does not share** (§9.3 X-1).
- K1 resolves OQ-226 (OQ-F6-1) and OQ-276 and assigns methods to about twenty plane OQs through its D14 measurement campaign (`52_K1` Register deltas, Open questions).

---

## 2. State of the art (domain knowledge, independent of Exa)

### 2.1 Evaluation science for retrieval and agentic search

- **The problem.** Ranking, model, index and routing changes need evidence that the new version is no worse than the old. For a search engine whose users are programs there is no click signal to A/B on (`52_K1` Verdict 8, D11). The field's options are judged test collections, LLM-as-judge, label-free component instruments, and online methods (`52_K1` §8).
- **LLM relevance judging works for ordering, not certification.** LLM labels can match trained assessors, but agreement with TREC assessors swings from κ 0.20 to 0.64 with prompt wording, and LLM labels may favour LLM-based rankers (`52_K1` F3; CL-702). An open reproduction gets system rankings right (τ ≈ 0.87–0.94) with only "fair" per-label agreement (graded κ ≈ 0.31–0.37) (F4; CL-703). Rankings collapse among the top systems (τ 0.51 among the top 20) and under **circularity**, when the judge is also the ranker (τ −0.40 among the top 5; an exploit run ranks 5th instead of 28th) (F5; CL-704).
- **Judge biases are measurable.** Position, verbosity and self-preference. Pairwise position consistency is 65% for one large model and 77.5% few-shot; swapping both orders mitigates it (F6; CL-705).
- **Statistics with a model in the loop.** Prediction-powered inference (PPI) gives valid intervals from many model predictions plus a small gold set, and ARES applies it to RAG evaluation with a few hundred annotations (F7). Pooling bias grows with collection size: small pools favour documents containing the topic's title words (F8; CL-706). The paired t-test is the IR field's default, with randomisation and bootstrap tests as alternatives (F12). Topic-set-size power design was INACCESSIBLE in-row (F13).
- **Agent evaluation.** A fixed curated corpus isolates the retriever's contribution to agent accuracy (55.9% → 70.1% with a stronger retriever) (F9; CL-707). Closed-answer grading rewards abstention, and nugget evaluation scales answer grading with LLMs calibrated to humans (F10). Logged exploration supports unbiased offline policy evaluation by replay (F11).
- **Multiplicity is the trap.** A release gated on many slices at conventional power almost never passes: at 25 slices and 80% power per slice, a neutral release passes ≈ 0.4% of the time (0.8²⁵) (`52_K1` §1.3; CL-708).

### 2.2 Observability

- **Signals.** The SRE canon is four golden signals, error latency kept separately, symptoms over causes, and pages only for urgent, actionable, user-visible conditions (`53_K2` F7). Multi-window, multi-burn-rate alerting pages at 14.4× over 1 h/5 min and 6× over 6 h/30 min, and tickets at 1× over 3 d/6 h, for a 99.9% SLO (F8; CL-712).
- **Tracing.** Low overhead and sampling were the original design point. Head sampling cannot see the whole trace; tail sampling sees it but is stateful and costly (F9).
- **Data quality.** Declarative constraints over metrics, with history and anomaly detection, validated out of band (F10).

### 2.3 Reliability, replication and consensus (the A5 G-3 primer)

- **Consensus.** Raft-class logs commit on a majority, use terms as a logical clock, allow at most one leader per term, and need a majority round or a clock-dependent lease for leader reads (`53_K2` F1; CL-709). A coarse-grained lock service with a small reliable store is designed for availability and reliability, not throughput (F3). A linearizable store is linearizable by default, its serializable reads may be stale, its leases expire on wall-clock TTL, and its revisions are a logical clock (F4). The leader-election recipe uses ephemeral sequential nodes and watches on the predecessor (F5).
- **Fencing.** A process pause defeats a lease. The resource must check a monotone token, and correctness locks belong in a consensus system (F2; CL-710).
- **Leaderless quorums.** R + W > N gives a quorum-like system. Sloppy quorums trade authority for availability, and "deleted items can resurface" (F6; CL-711).
- **Backups and DR.** Restores matter, not backups. Replication copies corruption. Soft deletion comes first. Failover is automated but manually initiated, and only the data plane fails over (F11; CL-713).
- **Chaos engineering.** Steady state, hypothesis, real-world faults, minimal blast radius, continuous automation (F12).
- **Two regions cannot form a majority.** Any cross-region quorum needs an odd voter count across ≥ 3 sites, so one site is a witness (`53_K2` §6.4).

### 2.4 Security, legal and compliance (what a crawler-and-index must enforce)

- **Copyright (US).** 17 U.S.C. §512(d) asks an information-location tool to "remove, or disable access to" the reference, and the notice must identify the link. Caching has its own removal condition. §512(g) put-back applies to subscriber-hosted material. Safe-harbour eligibility needs a repeat-infringer policy and "standard technical measures" (`54_K3` F4; CL-721, CL-722).
- **Privacy (EU).** GDPR erasure "without undue delay", reasonable steps for copies, recipient notification, a one-month response clock, objection, special categories, security of processing and a 72 h breach clock (F5). Google v CNIL: de-referencing need not be worldwide but must cover all Member-State versions, with measures that "effectively prevent or, at the very least, seriously discourage" access (F6; CL-723).
- **Text and data mining (EU).** The DSM Art. 4 exception holds only if rights are not "expressly reserved … by machine-readable means", and general-purpose AI providers must honour Art. 4(3) reservations (F7; CL-724).
- **Other regimes the design touches.** The California Delete Act requires data brokers to pull DROP deletion lists at least every 45 days from 1 August 2026 (F8; CL-725). 18 U.S.C. §2258A requires a report of apparent CSAM after actual knowledge, with no duty to scan, and preservation of the reported contents for one year (F9; CL-726). Common Crawl's terms prohibit harvesting personal information "for use separately from the Crawled Content" (F10; CL-727).
- **Protocol.** RFC 7725: HTTP 451 should explain the legal demand, and "implies neither the existence nor nonexistence" of the resource (F11; CL-728).
- **Supply chain and hostile content.** SLSA build levels, keyless signing with a transparency log, and a tensor format that cannot execute code (F12). OWASP LLM01: indirect prompt injection arrives in external content such as websites. The mitigations are least privilege, human approval for high-risk actions and segregated external content (F13).

### 2.5 Cost modelling for a search-and-LLM system

- **Price structure.** Compute commitments price CPU, RAM and NVMe nodes at ≈ 0.65–0.66× on-demand for 1-year terms, ≈ 0.44–0.46× for 3-year terms and ≈ 0.26–0.35× on spot (`55_K4` F3; CL-733). GPU capacity blocks price an H100 at $5.97 per GPU-hour in every listed region (F4), and the H100-hour market spans ≈ $2.0–6.9 by commitment and provider (F6; CL-732).
- **LLM tokens.** Small-class models list at $0.10 input / $0.01 cached / $0.50 output per 10⁶ tokens at two providers; mid at $2 / $0.10–0.20 / $10; frontier at $4–8 / $20–40 (F5; CL-731). Data residency adds 10% to token prices at both providers (F7). Open-weights models are sold serverless at small-class prices (F8).
- **Method.** Activity-based costing separates marginal from fully loaded cost and publishes its allocation rule (`55_K4` D4). Self-hosting break-even depends on utilisation, not only on the unit price (D6, DD2).

### 2.6 Canonical numbers (literature and comparables; not ours)

| Quantity | Value | Source |
|---|---|---|
| LLM vs assessor κ by prompt | 0.20–0.64 | `52_K1` F3; CL-702 |
| System-ranking τ, open LLM assessor | 0.87–0.94 | F4; CL-703 |
| Top-5 τ under circularity | −0.40 | F5; CL-704 |
| Pairwise position consistency | 65% (77.5% few-shot) | F6; CL-705 |
| Burn-rate paging (99.9% SLO) | 14.4× (1 h/5 min), 6× (6 h/30 min); ticket 1× (3 d/6 h) | `53_K2` F8; CL-712 |
| §512(g) put-back window | 10–14 business days | `54_K3` F4; CL-722 |
| GDPR response clock / breach clock | one month / 72 h | F5 |
| DROP list cadence | ≥ every 45 days | F8; CL-725 |
| CSAM preservation | one year after a report | F9; CL-726 |
| Commitment multipliers (CPU/RAM/NVMe) | 1-year 0.65–0.66 · 3-year 0.44–0.46 · spot 0.26–0.35 | `55_K4` F3; CL-733 |
| H100 per GPU-hour | $2.00 (preemptible) … $6.88 (cloud on-demand); block $5.97; 3-year $2.97 | F4, F6; CL-732 |
| LLM classes per 10⁶ tokens | S $0.10/$0.01/$0.50 · M $2/$0.10/$10 · F $4–8/$0.20–0.40/$20–40; batch ×0.5; residency ×1.1 | F5, F7; CL-731 |

### 2.7 Classic failure modes (domain-level)

- **Evaluation:** a judge that shares a family with the ranker grades its own homework (F5). A suite leaks into tuning and stops measuring generalisation (`52_K1` §9 #4). A gate on many slices at low power blocks every release, and owners learn to waive (§9 #6; RK-224). Unjudged documents are scored as non-relevant (F8).
- **Observability:** cause-based alarms produce alert fatigue (`53_K2` F7; RK-231). A canary that takes a special path passes while real items fail (RK-232). Averaged quantiles hide tails (INV-176).
- **Reliability:** "replication is our backup" (F11). A lease without fencing yields two owners after a pause (F2). A sloppy quorum resurrects deletes (F6). Automatic promotion on a false alarm forks epochs (F11; RK-234).
- **Security and legal:** the removal channel becomes an attack surface through fraudulent takedowns (`54_K3` NFR; RK-238). A 451 discloses the demand (F11). SSRF through a redirect chain reaches the metadata service. A pickled model file executes code (F12).
- **Cost:** a provider price change silently erodes fixed-price margin (`55_K4` FM-1; RK-243). A prompt-template change breaks prefix caching (FM-2). Commitments are stranded when a fleet shrinks (FM-4; RK-241). Spend goes unattributed (FM-6).

---

## 3. Exa's position (evidence-labelled, dated)

| Domain | What Exa says or shows | Label · date | What is unknown | Source |
|---|---|---|---|---|
| Evaluation | "Open evals" over any index. GPT-4.1 grades the top 5 per query pointwise, with a prompt tuned to 97% (easy) / 83% (hard) agreement with human preferences, over ≈ 5,000 de-identified real queries. Exa names false negatives from sparse labels as the failure of fixed benchmarks | DISCLOSED · 2025-05-30 | release-gating policy, slice structure, human-label volume, online measurement | `52_K1` F1; CL-700 |
| Evaluation | Public harness: a fixed agent loop with swappable search adapters; task-level percentile-bootstrap intervals (10,000 resamples, seed 0, 95%) per system, with no paired comparison | DISCLOSED (code at a pinned commit) | — | `52_K1` F2; `09_A8` F17; CL-701 |
| Reliability | status page lists Search API, Websets, Exa MCP and Agents API, with 90-day uptime 99.99% / 99.99% / 100.0% / 99.92%; method not stated | DISPLAYED · retrieved 2026-11-30 | SLA, RPO, RTO, DR design, write topology, coordination technology | `53_K2` F13; CL-714, CL-715 (absence = unknown) |
| Debuggability | the Canon post: timing, inputs, outputs and decisions recorded at every invocation boundary, used to trace "which subsystem dropped the URL" | DISCLOSED · 2026-04-17 | — | `53_K2` F14 (via `41_H2` F1) |
| Residency | EU keys work only on the EU endpoint and are refused elsewhere; a misconfigured client fails rather than falling back to the US; "monitoring alerts us if EU data ever shows up where it shouldn't" | DISCLOSED · 2026-11-13 | the monitor's mechanism | `53_K2` F14 (via `51_J2` F4) |
| Security posture | SOC 2 Type II; ZDR on Growth and Enterprise plans, per team; HIPAA on Enterprise only, selected per request, cached retrieval only on `/search` and `/contents`; Websets "not currently supported" under ZDR; sanctioned regions blocked at a WAF, possibly with a non-JSON block page | DOCUMENTED · retrieved 2026-11-30 | — | `54_K3` F1; CL-718, CL-719 |
| ZDR jobs | Agent ZDR run data is available while the run executes and "for up to 10 minutes after it reaches a terminal state"; `previousRunId` is refused (400); four Connect providers are ZDR-eligible | DOCUMENTED · retrieved 2026-11-30 | — | `54_K3` F2; CL-717 |
| Removal | robots.txt controls crawling, not indexing; ExaSearchBot drops a noindex page after it next re-fetches it; no login, paywall or CAPTCHA bypass; site-owner contact by email "from an email that includes the domain"; a processor carve-out and a Delete Act disclosure in the privacy policy | DOCUMENTED · crawler page 2026-11-13; privacy policy 2026-06-29 | takedown and erasure process, clocks, holds; the terms of service (a PDF the row could not read) | `54_K3` F3; CL-720 (absence = unknown) |
| Price book | Search `lite` $4, `auto` $7, `deep-lite`/`deep` $12, `deep-reasoning` $15 per 10³ (≤ 10 results; $1 per 10³ extra results); Contents $1 per 10³ pages per content type; summaries $1; Answer $5; Monitors $2; Agent fixed efforts $0.012–$1.00 per run or metered at $0.10/ACU + $0.005/search (caps $5/$20); Websets $0.10/ACU + $5 per 10³ searches, per-match examples $0.001–$0.044 | DOCUMENTED · undated pages read 2026-11-30 | Exa's costs, discounts and commitments | `55_K4` F1, F2; CL-729, CL-730 |
| GPU fleet | own GPU fleets; backfills on up to 4,000 GPUs | DISCLOSED · 2026-11-05 | — | `55_K4` reference product (CL-039) |

**Inferred.** Exa's price book looks like its cost structure: flat per-request prices where marginal cost is small, metered compute where LLM cost is heavy-tailed (`55_K4` F1, reference product). Read-path explainability by node-level tracing is Exa-consistent shape (`53_K2` F14, "CONFIRMS HD-5").

**Fidelity notes.** Exa's 99.99% is context, never a target (`53_K2` F13, the same rule as REQ-A4-10 for latency). Our ZDR terminal hold adopts Exa's documented 10 minutes (`54_K3` D6). Two K positions **depart** from what Exa documents or does, and both are q-candidates: robots precedence is never more permissive than `*` (`54_K3` D5; CF-198; OQ-348), and evaluation suites contain no raw tenant queries, whereas Exa evaluates on ≈ 5,000 de-identified real queries (`52_K1` D4, INV-173 vs CL-700; deliberate under ZDR, INV-10).

---

## 4. Our position

### 4.1 The cross-cutting plane on one page

HLD v1 draws four cross-cutting boxes (`Y2` §4.1, §4.2). The K notes fill them without adding a stack (`54_K3` Verdict 1; `53_K2` §5.6). Each box owns **a gate, a register or a book** that the planes consume, rather than a data path:

| Box | What it gates or registers | What every plane must carry | The non-negotiable |
|---|---|---|---|
| **K1 evaluation plane** (+ F6) | the **gate record** (CT-214/CT-345) that every activation CAS checks, matched to the artifact's kind (D, N, P, M, A, X, K) | an `EvaluationRequest` (CT-344) derived from the artifact digest diff | no weighted-mean gate (INV-174); judges never labels (INV-101), never graders of their own family (INV-170) |
| **K2 observability & reliability** | the **SLO registry** (CT-352), the **data-quality check registry** (CT-354), the **authoritative-state register** (CT-357), the **coordination service** (CT-358), the **region state record** (CT-359) | telemetry in the CT-351 envelope; a CT-357 row per store; a fencing token on every correctness lease | telemetry is never on the correctness path (INV-177); no authority from time alone (INV-179); tested restores, deny set first (INV-178) |
| **K3 security, legal & compliance** | the **removal service** in front of CT-B3-07 (CT-361/362/371), the **basis policy table** (CT-363), **legal holds** (CT-364), and four registers: egress (CT-365), untrusted-input isolation (CT-366), secret custody (CT-367), artefact attestation (CT-368) | an egress-register row, an isolation-register row, a custody row per key class; `acquisition_basis` on every observation | registered egress only (INV-183); untrusted bytes never where secrets or routes are (INV-184); legal hold is the only override (INV-186) |
| **K4 cost model** | the **price book** (CT-372), **unit-cost table** (CT-373), **COGS roll-up** (CT-374), **cost ceilings** (CT-375) | usage attribution (CT-148, CT-277, CT-102, CT-095); a ceiling-feasible model class per fixed-price product | cost and price never mix (INV-188); forward-only repricing (INV-190) |

**How the four connect** (synthesis summary of the notes' interfaces): K1's gates are the activation precondition; K2's data-quality "gate" checks are a second activation precondition (§9.3 X-6), and K2's dashboards carry K1's online aggregates (CT-348) and K4's unattributed ratio (`55_K4` §5.1). K3's removal epochs are measured by K2's suppression canaries (`53_K2` §5.3) and timed by K2's lane histograms (`54_K3` REQ-K3-05). K4 prices what K1, K2 and K3 spend: judge tokens, frames, the telemetry tier, the US standby option and the leaked-key clamp. Those prices are missing (§9.3 X-5).

### 4.2 Decisions

**K1: evaluation (`52_K1`).**

| Id | Decision | Why (one line) |
|---|---|---|
| D1 | One evaluation plane shared with F6. K1 owns the runner, frozen frames, judge registry and statistics library, plus the retrieval, extraction, highlight, answer and agent definitions. F6 owns the KE definitions and the label store (CT-211) | resolves OQ-226 (OQ-F6-1); one gate record shape (CT-214) |
| D2 | Gate class follows the artifact kind: **D** data release (manifest checker, canaries; no K1 evidence), **N** numerical equivalence (certificate), **P** policy scalars (diff-first paired gate on judge labels, ≤ 2 h), **M** model or structure (full slice suite + human-labelled diffs, ≤ 48 h), **A** agentic (per-effort cost–quality, ≤ 48 h), **X** extraction and render (≤ 24 h), **K** knowledge (F6 matrix). The class is derived from the digest diff, never chosen by the requester | a 60 s release cannot be slice-gated; a model swap cannot ship on a scalar gate (INV-169) |
| D3 | Three frame modes (open-index retained release, 10⁷-doc closed corpus, as-of). Retained releases are eval roots with a 180-day ceiling | deterministic derivation (INV-2) makes unchanged rankings identical |
| D4 | Query sets from five provenance kinds (pinned public benchmarks; synthetic from k-anonymous demand topics, CT-018; KE-derived known positives from audited statements, CT-216; eval-only fixtures; opt-in tenant logs at C2). dev/gate/sealed hash partitions; regeneration every 3–6 months | no tenant text (INV-173); memorisation (RK-173) |
| D5 | Off-the-shelf graded pointwise judges for breadth, swap-both pairwise for close calls, reference-guided answer grading, deterministic graders first, a judgment cache, an independence rule | F3–F6 |
| D6 | Calibration: PPI-rectified slice estimates; Δ-calibration of each judge; human-labelled diffs for close calls and for circularity-sensitive releases | F5, F7 |
| D7 | Paired per-query non-inferiority; power for multiplicity (≈ 99.6% per slice; ≈ 830 → 1,000 queries per slice); census for zero-tolerance properties; one sequential top-up; worst-slice reporting | §1.3 arithmetic; CL-708 |
| D8 | A metric catalogue with one layer per stage, each reported separately (REQ-A4-08) | extraction fidelity ≠ groundedness ≠ answer correctness |
| D9 | Label-free component instruments (equivalence certificates CT-308, ANN recall reports CT-314) are run by the K1 harness and defined by their owners | ANN and runtime changes need no labels |
| D10 | Diff-first evaluation: replay both versions on one frame, classify the diff (identical, removal, model_set, content, unexplained), judge only the changed pairs | "label the diff" |
| D11 | Online measurement is canaries, shadow on opted-in traffic, ε ≤ 1% exploration with logged propensities, and k-gated aggregate signals: monitors and rollback triggers, never gates | agents don't click; ZDR; unconsented exploration |
| D12 | Agentic evaluation: a fixed reference loop with swappable adapters (including an Exa comparison adapter with a pinned request body) and the product agent; validity ablations; per-effort cost–quality gates | measures the Q-31 gap (RK-004) |
| D13 | Latency methodology: server-side per stage against `bud_*`; client-side with a pinned client and body | REQ-A8-19 |
| D14 | A v0 measurement campaign turns PROPOSED constants into measured ones (CT-350 reports to the worksheet) | most K and plane numbers are hypothetical |
| D15 | Budget: label hours are the constraint, compute and tokens are not | §1.3; DI-464 |

**K2: observability and reliability (`53_K2`).**

| Id | Decision | Why (one line) |
|---|---|---|
| D1 | Four signal families on one id space: metrics (mergeable histograms with named populations), spans (read path, tail retention), stamps and records (write path), audit records kept as data. ZDR-safe by sink registration | a 32 B stamp per version says what a document trace would, at 57 GB/day |
| D2 | SLO catalogue: availability, latency, freshness and correctness SLIs per surface and region; multi-window burn-rate paging; partiality (`PARTIAL_RESULTS`) as its own completeness SLI | F7, F8; RK-148 |
| D3 | Correctness canaries per region: freshness, suppression, residency/ZDR, golden queries, fencing | correctness needs a probe |
| D4 | Data-quality check registry with gate / alarm / quarantine actions at seal, cut, manifest and promotion; drift against a versioned reference | F10 |
| D5 | The URL dossier: a deterministic first-blocking-stage walk over single-writer records, a per-release membership change log (CT-356, G5 producer), explain-by-replay; privileged and audited | "why did URL X disappear?" is point reads, not log search |
| D6 | Failure-domain hierarchy (process → node → AZ → region); change is a failure domain; static stability | F11 |
| D7 | Authoritative-state register: classes A, A-audit, B (rebuildable at a cut) and C, with RPO/RTO and restore order (removal service first) | HD-2 makes most bytes class B |
| D8 | Soft deletion and version retention for bulk immutable bytes; PITR to a separate account for transactional stores; content-bearing backups ≤ 21 days, inside RM2; every restore loads the deny set first | F11; FS-15 |
| D9 | **The removal service is the one cross-region consensus group** (2 home + 2 EU + 1 witness). Removals acknowledge only when durable in two regions; deny epochs survive the loss of either serving region | home-only removal turns a home outage into a global fail-closed outage (CL-716; CF-191) |
| D10 | Asymmetric regional failover: refuse pinned tenants, steer non-pinned ones; FROZEN mode with an `INDEX_FROZEN` notice; operator-initiated, automated, fenced promotion of a new home after `T_promote` 4 h; write-plane RTO ≤ 24 h | false automatic promotions fork epochs (F11) |
| D11 | One linearizable coordination service per home region, 5 voters across 3 AZs, namespaced per protocol: consensus for pointers, never per item | ≈ 2–3×10² writes/s vs ≈ 10⁵ events/s |
| D12 | A drill programme: continuous (zombie writers, lost CAS responses, replica kills, lease expiry), monthly (AZ evacuation, restore tests), quarterly (home-loss game day in staging plus a read-only production rehearsal) | F12 |

**K3: security, legal and compliance (`54_K3`).**

| Id | Decision | Why (one line) |
|---|---|---|
| D1 | **The removal service:** trust-split intake (machine bases decided at once; verified owners self-serve; legal and erasure requests reviewed), one home writer for decisions and lifts, and **add-only emergency suppression from any region** when the home writer is unreachable > 2 min. `D_max` is measured against the newest of the home epoch and regional adds | suppressions commute, lifts do not (§7.1); INV-182 |
| D2 | Basis policy table v1 (CT-363): ratifies B3 and E5, adds RM0 (receipt → decision: 0 for machine bases, ≤ 1 h verified owner, ≤ 5 business days target / ≤ one month hard for legal and erasure), `objection`, `court_order` and `policy:<category>`; **erasure is global by default**; no per-item disclosure, never 451 | an API cannot geolocate end users (F6) |
| D3 | Validate the channel: §512(c)(3) elements, verified host control, identity proof, never-expand scope; crawled-content takedowns carry **no purge hold** (resolves CF-094); the §512(g) put-back hold applies to tenant-hosted material only | a takedown is a location-tool notice (F4) |
| D4 | Personal data enforced in the schema: no Art. 9 predicates or contact data on shared persons; salted hashed do-not-resurrect keys; `acquisition_basis` on every observation; a list-ingest extension (C2) | resolves OQ-163, OQ-187, OQ-078 |
| D5 | Acquisition posture: robots never more permissive than `*`; a widened usage mapping (TDM reservations exclude KE extraction and generative use, not indexing); no payment; published identity artefacts; demand-derived URLs only at k ≥ 3 | F7; departs from Exa's chain (q-candidate) |
| D6 | ZDR: a 10-minute terminal hold (Exa-exact); text-free records with no document ids under ZDR; external processors as copy class 31 (retention ≤ 28 days or deletion support; ZDR only to eligible deployments); CSAM preservation as the only override | F2, F9 |
| D7 | Egress: one guard library at the only two components that dial untrusted hosts (C4 gateway, I4 webhook dispatcher); allow-lists elsewhere; default-deny network policy checked against the register; TLS failure is a typed outcome | resolves OQ-085 |
| D8 | Hostile content: three isolation tiers (microVM, process sandbox, data-flow isolation for LLM readers); no secrets where bytes are parsed; one injection rule wherever a model reads page text | F13; INV-129 |
| D9 | Secret custody: one register, regional HSM-backed roots, purpose-bound keys; on a verified data-plane key leak the key goes `exposed` (spend clamped at once, revoked at 1 h); service keys revoked at once | resolves CF-158, OQ-310 |
| D10 | Supply chain: SLSA Build L2 at C0, L3 at the design point; signature-verifying deploy admission; content-addressed models in non-executable formats; signed policy artefacts; critical browser CVEs patched within 72 h | F12 |
| D11 | Legal holds delay purge only, never suppression; scoped, dated, custodian-bound; the legal-records store is sealed, region-local and has no serving path | INV-186 |
| D12 | Stored tenant outputs: redact and purge, keep recipients enumerable, no per-item recipient notice at C0 | OQ-064 narrowed to Art. 19 |

**K4: cost (`55_K4`).**

| Id | Decision | Why (one line) |
|---|---|---|
| D1 | A versioned internal price book (CT-372), separate from the customer rate card, with forward-only versions | INV-188, INV-190 |
| D2 | Commitment portfolio by load shape: 3-year terms for floor-sized fleets, spot for retryable throughput, capacity blocks for migrations; never beyond the 12-month floor forecast | ×0.50 on the B2 basis; stranding (FM-4) |
| D3 | Price-feasible model routing: class S for fixed-price synchronous products; a self-hosted job lane for flat verification load; M/F only inside metered products (Agent ≤ 15% F) | a mid-class Answer or deep costs more than its price (DD3) |
| D4 | Activity-based unit costing in three layers (LLM, serving-variable, corpus) with a published allocation rule; marginal and fully loaded as separate rows | `deep`'s contribution before corpus is +27% |
| D5 | Cost ceilings for fixed-price products at ρ_mean = 0.4 (p50) and ρ_cap = 0.6 (p99) of list price, converted into token and execution caps | answers OQ-269 (ρ_cap = 0.6 kept) |
| D6 | Self-hosted LLM lanes only where load is flat: utilisation ≥ 0.7 and a committed GPU price, ≤ 0.8× external | admits Websets Stage 1; rejects interactive deep loops |
| D7 | Tier economics as a TierPlan input: a doc earns T0 only if its value per doc-month exceeds ≈ $0.0009 | T0 costs ≈ 38× T2 per doc-month (CL-738) |
| D8 | The COGS roll-up reconciles attributed usage to invoices hourly, with `unattributed` as a first-class row | INV-189 |
| D9 | Migration and impact-plan approvals in price-book dollars: auto ≤ $10k, team ≤ $150k, operator above; the 1.5× overrun pause stays | answers OQ-136; adopts CF-092 |

### 4.3 The patterns the four notes converged on

Written in parallel, the notes still reach the same design moves (synthesis observation):

1. **Registers, not reviews.** K2's authoritative-state register (CT-357), K3's four registers (CT-365…368), K1's judge registry (CT-346) and K4's price book (CT-372) are all versioned artifacts checked by a deploy or activation lint, with a drill (`53_K2` REQ-K2-18; `54_K3` REQ-K3-22, 24, 25; `52_K1` REQ-K1-15; `55_K4` REQ-K4-01). K3 calls this "proportionality": only mechanisms a test can check (`54_K3` §0 NFR).
2. **Census for zero tolerance, sampling for estimates.** K1 census-checks filter, version-bound and removal violations (INV-172). K2 pages on any correctness-SLI breach (`53_K2` §5.2). K3 measures RM1 per enforcement point (`54_K3` REQ-K3-05).
3. **Paired comparison against a frozen baseline.** K1 replays old and new on one frame (D10). K2 measures drift against a versioned reference, never "yesterday" (D4). K4 re-derives unit costs from (worksheet version, price-book version) (INV-191).
4. **Asymmetry in authority.** K2: one home, fenced; promotion is manual (INV-180). K3: adds from anywhere, lifts from one writer (INV-182). K4: forward-only prices (INV-190). K1: the gate class is derived, not chosen (D2).
5. **Human capacity is the binding constraint, and it lengthens clocks rather than weakening checks.** K1: ≈ 20 annotator-hours/day, and lower capacity lengthens M/A gates (RK-226). K3: ≈ 5 reviewer-FTE at 10⁴ requests/month, and lower capacity lengthens RM0, never weakens validation (`54_K3` N5; RK-236).
6. **Nothing is told to the caller that leaks.** No raw tenant text in evaluation (INV-173), no content above a sink's class in telemetry (INV-177), no per-item suppression disclosure (`54_K3` D2; REQ-K3-08), no document ids in ZDR records (REQ-K3-18).

### 4.4 System-shape consistency check (Q-21)

- **No new stack.** HLD v1 already draws a removal service, an evaluation plane, observability and a cost model as cross-cutting boxes (`Y2` §4.2). K3 says it "adds no new stack" (`54_K3` Verdict 1). K2's coordination service realises the small linearizable store that `18_C4` D2 and `39_G5` §6.2 assumed (CT-358). K4's books are artifacts, not services.
- **HD-10 (single write region) is kept, and refined twice.** K2 keeps one fenced home and adds exactly one cross-region quorum, for removal (D9; INV-180). K3 keeps the single writer for decisions and lifts and makes suppression adds multi-origin (D1; INV-182). Both refinements target the same flaw (CF-191) but are different mechanisms (§9.3 X-1). K2 rejects a second write region at 10× (`53_K2` §10).
- **Exa-consistent shape.** Node-level tracing for explainability (`53_K2` F14 → HD-5), refuse-not-fallback for pinned tenants (`53_K2` D10; `51_J2` F4), own GPU floor as an option (`55_K4` D2; CL-039), and an agent harness with swappable adapters (`52_K1` D12; `09_A8` F17).
- **Departures from Exa-documented behaviour:** the robots chain (CF-198) and evaluation provenance (INV-173). Both are labelled and routed to the operator (§9.1).

### 4.5 First-principles internals (Q-5)

The internals Exa does not disclose are designed from mechanism:
- **Gate statistics** derived from margin, diff variance and multiplicity: n = ((z_α + z_β) σ_d / δ)², with β ≈ 0.004 for 25 slices at 90% all-pass (`52_K1` §1.3).
- **PPI** gives ≈ 4.9× the effective sample per human label on the stated hypothetical variances (`52_K1` §1.3).
- **The URL dossier as an ordered walk** over single-writer records (`53_K2` §5.4).
- **Fencing where the resource cannot check.** At an origin server the holder self-fences at V = 3 s and the grantor waits a quiet period Q ≈ 33 s, with the overshoot bounded by admitted permits (`53_K2` §6.5, §6.6).
- **Removal adds commute.** A grow-only set keyed by `(scope, basis, request_id)` merges by union. Lifts name exact ids, so a lift cannot race an add it has not seen (`54_K3` §7.1).
- **Activity-based unit costs** and a utilisation-aware self-hosting rule (`55_K4` D4, D6).

---

## 5. Contracts & invariants touched

### 5.1 Contracts produced (all `proposed`)

| Final id | Provisional | Name | Producer → consumers |
|---|---|---|---|
| CT-340 | CT-K1-1 | `EvalSuite@v` + slice registry (extends CT-213) | K1 → runner, owners, K2 |
| CT-341 | CT-K1-2 | `QuerySet@v` with provenance and dev/gate/sealed partitions | K1 → suites, F6 |
| CT-342 | CT-K1-3 | `EvalFrame` (open-index / closed-corpus / as-of; retention root with `expires_at`) | K1 → runner, G5 pin pool, E1 retention roots |
| CT-343 | CT-K1-4 | `Judgment` (cached; never a label) | K1 judging service → estimators, samplers |
| CT-344 | CT-K1-5 | `EvaluationRequest` (digest diff → gate class) | artifact owners → K1 runner |
| CT-345 | CT-K1-6 | Gate record fields (adopts CT-214) | K1 → every activation CAS, K2, E5 |
| CT-346 | CT-K1-7 | Judge registry entry (pinned version, excluded families) | K1 → judging service, I4 gateway |
| CT-347 | CT-K1-8 | Calibration report | K1 → runner, owners |
| CT-348 | CT-K1-9 | Online quality aggregates (refines CT-018/CT-088) | serving → K1, K2, H1, D3/C2 |
| CT-349 | CT-K1-10 | Comparison run record | K1 → RK-004 tracking, K4 |
| CT-350 | CT-K1-11 | Measurement report (v0 campaign) | K1 → OQ owners, B2 worksheet |
| CT-351 | CT-K2-1 | Telemetry envelope and metric schema | every plane → K2 sinks, K1, K4 |
| CT-352 | CT-K2-2 | SLO registry | K2 → alerting, dashboards, J1 status, K1 |
| CT-353 | CT-K2-3 | Alert contract (burn or invariant breach only) | K2 → on-call |
| CT-354 | CT-K2-4 | Data-quality check registry and verdicts | owners → K2; E2, G5, F5/F6 activation |
| CT-355 | CT-K2-5 | URL dossier query | K2 → support, owners, K3 |
| CT-356 | CT-K2-6 | Release membership change log | G5 → K2, K1, D3 |
| CT-357 | CT-K2-7 | Authoritative-state register (links CT-161) | owners → K2, K3, E5, X3 |
| CT-358 | CT-K2-8 | Coordination service API (lease / epoch / CAS / `op_id`) | K2/X3 → C1/C4, E1, E2, E4, F5, G5, I4, K3 |
| CT-359 | CT-K2-9 | Region state record (normal / degraded / frozen / evacuating / promoting) | K2 → J1, H2, lanes, F5, G5 |
| CT-360 | CT-K2-10 | Drill catalogue and results | K2 → owners, X4 |
| CT-361 | CT-K3-1 | `RemovalRequest` (idempotent on `request_id`; sealed fields) | intake adapters → removal service |
| CT-362 | CT-K3-2 | `RemovalDecision` (`t_rm_accept`; reason codes) | removal service → CT-071 writer, E5, requester notice |
| CT-363 | CT-K3-3 | Basis policy table (versioned, signed) | K3 → B3 enforcement points, E5, C1, C6 |
| CT-364 | CT-K3-4 | `LegalHold` (purge delay only) | K3 → E5 (CT-162 `hold_until`), E1 exports, preservation store |
| CT-365 | CT-K3-5 | Egress register | K3 → network policy, deploy lint, K2 |
| CT-366 | CT-K3-6 | Untrusted-input isolation register (VM / PROC / DATAFLOW) | K3 → C4, C5, D1, D2, F2, H5, I1–I5, K2 |
| CT-367 | CT-K3-7 | Secret-custody register | K3 → all key holders, K2 |
| CT-368 | CT-K3-8 | Artefact-attestation policy | K3 → deploy admission, E3 registry, C3 policy registry |
| CT-369 | CT-K3-9 | Content-policy categories | K3 → J1 S6, D3 (CT-127), J2 (CT-294) |
| CT-370 | CT-K3-10 | Dataset-terms registry | K3 → C1/E1 (CT-074 `acquisition_basis`), F2 (`license_class`), D3 |
| CT-371 | CT-K3-11 | Requester notice | removal service → requester |
| CT-372 | CT-K4-1 | Price book (list and effective rates; never a rate card; forward-only) | K4 → I4, I2, I3, E2, E3, E5, C2, C5, D3, J1 (lease sizing only), K2 |
| CT-373 | CT-K4-2 | Unit-cost table (three layers; reproducible) | K4 → D3, C2, C5, H1/H2, I1/I2/I3, K1 |
| CT-374 | CT-K4-3 | COGS roll-up (hourly; `unattributed` row) | K4 (from CT-148, CT-277, CT-102, CT-095, CT-087, invoices) → K2, finance |
| CT-375 | CT-K4-4 | Cost ceilings (ρ_mean 0.4 / ρ_cap 0.6) | K4 → I1, H2, I2, I3, C6 |

### 5.2 Contracts refined or consumed

- **Refined:** CT-213 (gate definition registry) is extended to retrieval and agentic suites (CT-340), and CT-214 (gate record) gains K1's fields (CT-345) (`contracts.md` rows 223–224). CT-B3-07 (suppression record) gains `court_order` and the `objection` and `<category>` sub-bases as an additive enum change (`54_K3` D2). CT-155 (E4 broadcast) gains a region-originated add stream (`54_K3` D1). CT-161 (E5 copy-class registry) gains class 31, external processors (`54_K3` D6). CT-056 (provider deployments) gains `retention_days` and `zdr_eligible` (D6). CT-048 (B1 notice list) may gain `INDEX_FROZEN` (OQ-371).
- **Producer additions:** K1 is the harness producer for CT-308 (`EquivalenceCertificate`) and CT-314 (`AnnRecallReport`), and is added as a producer on CT-086, CT-097 and CT-132 (eval reasons, gold renders, eval retention roots) (`52_K1` Register deltas, Contracts).
- **Consumed:** CT-018 (demand aggregates; K1 synthetic queries), CT-211 (label store), CT-216 (audited statements), CT-B3-01/CT-065 (read-set token; K1 replays bind one read set), CT-B3-02 (manifests; K2 membership log), CT-071 (deny set), CT-162 (purge plan), CT-148/CT-277/CT-102/CT-095/CT-087 (usage attribution into K4), CT-294 (J2 strikes; K3 repeat-infringer record), CT-333 (`RobotsVerdict`) (`52_K1` §3; `53_K2` §3; `54_K3` §3; `55_K4` §3).

### 5.3 Invariants

**Proposed by stream K** (all "candidate (X2 to ratify)" in `invariants.md`):

| Id | Provisional | Statement (short) | Breach it prevents |
|---|---|---|---|
| INV-169 | INV-K1-a | Kind-matched gate class (refines INV-3, INV-12) | a model change ships on a parameter-class gate |
| INV-170 | INV-K1-b | Judge and gold independence | circular evaluation inflates the system under test |
| INV-171 | INV-K1-c | Every evaluation number names slice, frame, suite@v, label source, estimator, interval, n, power | irreproducible numbers |
| INV-172 | INV-K1-d | Zero-tolerance properties are census checks | a single violation ships |
| INV-173 | INV-K1-e | No tenant text in evaluation data without opt-in, region-confined | ZDR/residency breach through eval sets |
| INV-174 | INV-K1-f | Per-slice gating; no weighted-mean gate | small-slice regressions hidden in a mean |
| INV-175 | INV-K1-g | Determinism canary or that kind's gates block | noisy diffs |
| INV-176 | INV-K2-a | Named measurement; quantiles merge from histograms, never averaged | incomparable numbers; hidden tails |
| INV-177 | INV-K2-b | Telemetry is subordinate and content-class bound | a telemetry outage takes down serving; content leaks to sinks |
| INV-178 | INV-K2-c | Tested restores (≤ 31 days), deny set first (refines INV-4's restore clause) | untested restores; resurrection on restore |
| INV-179 | INV-K2-d | No authority from time alone (generalises INV-12, INV-31) | two owners after a pause |
| INV-180 | INV-K2-e | One home, fenced; the removal quorum is the only automatic cross-region authority transfer | split-brain writes ⚠ X-2 |
| INV-181 | INV-K3-a | Basis and evidence for every suppression | unauditable suppressions |
| INV-182 | INV-K3-b | Adds commute and are multi-origin; lifts single-writer by id | a lift races an add; a home outage blocks removal ⚠ X-1/X-2 |
| INV-183 | INV-K3-c | Registered egress only | SSRF or exfiltration via an unregistered path |
| INV-184 | INV-K3-d | Untrusted bytes without secrets or routes | hostile content reaches credentials or internal networks |
| INV-185 | INV-K3-e | Attested, non-executable artefacts only | a compromised dependency or model file executes |
| INV-186 | INV-K3-f | Legal hold is the only override of purge or ZDR | silent retention |
| INV-187 | INV-K3-g | Most-restrictive composition of robots fallbacks, usage preferences, licence classes, dataset terms | a permissive source overrides a restrictive one |
| INV-188 | INV-K4-a | Cost and price never mix | a rate-card change moves COGS caps |
| INV-189 | INV-K4-b | ≥ 99.9% of spend attributed; `unattributed` alarmed | invisible cost growth |
| INV-190 | INV-K4-c | Forward-only repricing; commitments ≤ 12-month floor forecast | retroactive repricing; stranded capacity |
| INV-191 | INV-K4-d | Reproducible unit costs | untraceable numbers |

**Refined or confirmed by stream K:**
- INV-4 (removal dominates, never pinnable, fail closed past `D_max`) is upheld by all four notes. K2 confirms it with the D9 quorum mechanism. K3 refines the `D_max` reading to the newest of home and regional adds (`54_K3` Register deltas). The two readings differ (X-1).
- INV-101…106 (F6's evaluation invariants) are extended from KE to retrieval and agentic evaluation (`52_K1` §11).
- INV-52 and INV-68 gain class 31 (`54_K3`).
- INV-6 (reserve before dispatch) is the base for K1's `eval` budget owner (REQ-K1-33), K4's ceilings (D5) and K3's `exposed` clamp (D9).
- INV-10 (region confinement) governs K1 frames and shadow traffic, K2's refusal of pinned tenants and K4's residency multiplier (REQ-K4-06).
- INV-12 (fenced epochs) is generalised by INV-179.
- K3 also confirms INV-5, 8, 9, 32, 33, 34, 37, 67, 79, 85, 100, 125, 129, 147…149 and 165…166 (`54_K3` Register deltas).

---

## 6. Numbers (design point Q-23; units and populations explicit)

### 6.1 Populations (never ratioed against one another without saying so)

Requests (4,000/s mean, 10,000 peak; `ext_req_per_s`) ≠ retrieval executions (4,176/s; a `deep` request is 15) ≠ Contents pages ≠ fetch attempts (9.55×10⁹/day) ≠ successful fetches (7.64×10⁹/day) ≠ renders (9.17×10⁸/day) ≠ served docs (10¹¹) (`55_K4` §1.1; `53_K2` N1, N5). Removal requests ≠ URLs ≠ observation records ≠ deny-set keys (`54_K3` N1, N2). Gated slices ≠ queries per slice ≠ judged (query, doc) pairs (`52_K1` §1.3). Lane latency (time for a change) ≠ corpus age (age of the served copy) (`53_K2`).

### 6.2 Evaluation (K1)

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Gated slices | ≈ 25 | slices (14 class + facet + router + lite + language) | PROPOSED | `52_K1` §1.3 |
| Queries per gated slice | ≈ 830 → 1,000 | queries; δ = 1 nDCG point, σ_d 0.067, β ≈ 0.004 | derived (E5) | §1.3; CL-708 |
| Neutral-release pass rate at 80% power, 25 slices | ≈ 0.4% | probability | derived | §1.3 |
| PPI effective-sample gain | ≈ 4.9× per human label | slice SE 0.0112 vs 0.025 | derived on hypothetical variances | §1.3 |
| Judge tokens per incremental gate | ≈ 2.4×10⁷ (≈ 15,000 new pairs × 1,600) | tokens | derived | §1.3 |
| First full suite | ≈ 8×10⁸ tokens (≈ 5×10⁵ pairs; ≈ 0.1% of a day's agentic tokens) | tokens | derived | §1.3 |
| Replay GPU per gate | ≈ 15 GPU-min (50,000 executions × 0.0176 GPU-s) | GPU time | derived | `52_K1` |
| Retained eval frame | ≈ 236 TB ≈ $940/month cold | one full segment set | derived | §1.3 |
| Human label time | 60 s/label (hypothetical) | web page | hypothetical | §1.3 |
| K1 annotator budget | ≈ 20 h/day + ≈ 420 h per judge version | hours | hypothetical | Verdict 10; DI-464 |
| Gate wall time | < 2 h (judge evidence) / < 48 h (human diffs) | hours | PROPOSED | Verdict 10 |
| Drift canary | ≥ 2,000 human-labelled pairs daily | pairs | PROPOSED | REQ-K1-18 |
| Comparison-adapter suite pass | ≈ $175 at list | USD per retrieval-suite pass | derived | Verdict 9; OQ q-candidate 2 |
| Evaluation spend caps | ≤ 1% of read-path GPU, ≤ 0.5% of agentic tokens | shares | PROPOSED | §1.2 |

### 6.3 Observability and reliability (K2)

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Requests per 30 days | ≈ 1.04×10¹⁰ → 99.9% allows ≈ 1.04×10⁷ failures, 43.2 min full outage | requests, minutes | derived | `53_K2` N2 |
| Spans | ≈ 70/request, ≈ 14 KB; 4.8 TB/day all, ≈ 145 GB/day at ≈ 3% kept | bytes/day | E5 | N3 |
| Propagation stamps | ≈ 32 B × 20,668 versions/s ≈ 57 GB/day | bytes | E5 | N4 |
| Attempt log | ≈ 0.96 TB/day raw, ≈ 0.3 TB/day at 3×; 30 days ≈ 9 TB | bytes | E5 (row size and ratio assumed) | N5 |
| Metric series | ≈ 10⁴ histograms + ≈ 10⁵ counters ≈ 150 GB/day raw | series, bytes | E5 budget | N6 |
| Membership change log | ≤ 97 GB/day (upper bound); 30 days ≤ 2.9 TB | events, bytes | E5 | N7 |
| Coordination writes | ≈ 2–3×10² | linearizable writes/s, home region | E5 | N8 |
| Hot-path events not on consensus | ≈ 1.1×10⁵ fetch attempts/s; ≈ 10⁵ observation rows/s; ≈ 2×10⁵ KE timestamps/s | events/s | E5 | N9 |
| Cross-region replication | 11.5 TB/day ≈ 1.06 Gbit/s per read region; lag p99 ≤ 60 s | bytes, s | E5 | N10 |
| Region seed | 599 TB ≈ 13.3 h at 100 Gbit/s | bytes, hours | E5 | N11 |
| DR copy vs history | ≈ 1 PB DR copy; 48.9 PB raw history not replicated cross-region at C0 (declared lost on region destruction) | bytes | E5 | N12; D7 |
| EU spare read capacity | ≈ 760 exec/s at peak (≈ 9% of US peak); ≈ 1,700 exec/s at mean (≈ 48% of US mean) | executions/s | E5 (GPU-bound; index CPU not verified) | N14 |
| US standby read region | ≈ $1.0M/month (≈ +12%) minimal; ≈ $2.5M/month (≈ +30%) full | USD/month, list, vs B2 | E5 | N15 |
| Fetch-ownership timing | TTL 10 s, renewal 1 s, V 3 s, margin 7 s, Q ≈ 33 s | seconds | E5 | N16; §6.6 |
| Election timeout · deny heartbeat · `T_freeze` / `T_promote` | ≈ 1–2 s · 10 s · 5 min / 4 h | seconds | PROPOSED | §6.6 |
| Availability targets | 99.9% interactive; 99.5% deep and Answer; job APIs 99.9%; job completion 99%; webhooks 99.9% | 30-day | PROPOSED | §5.2 |
| Completeness | `PARTIAL_RESULTS` ≤ 1% of auto, ≤ 0.5% of lite | share | PROPOSED | §5.2 |
| Telemetry budget | ≤ ≈ 2% of infrastructure cost | share | E5 | NFR3 |

### 6.4 Removal, security and compliance (K3)

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Removal volume | 10⁶ URLs/month ≈ 0.39 URL/s; 10⁷ observation records/month | URLs; records | hypothetical | `54_K3` N1 |
| Deny set | 10⁸ keys ≈ 125 MB as a ~1% FPR filter (≈ 1.6 GB exact); 10⁶–10⁷ probes/s per region | keys, bytes, probes | derived | N2, N3 |
| Intake mix | ≥ 90% machine bases; ≈ 10⁴ reviewed requests/month × ≈ 10 URLs | requests, URLs | hypothetical | N4 |
| Review effort | ≈ 5 reviewer-min/request → ≈ 830 h/month ≈ 5 FTE | hours | hypothetical | N5 |
| Suppression record | ≈ 96 B; 10⁶/month ≈ 96 MB/month | bytes | derived | N6 |
| RM0 | 0 (machine) · ≤ 1 h (verified owner) · ≤ 5 business days target, ≤ one month hard (legal, erasure) | time to decision | PROPOSED; GDPR-anchored | N10 |
| RM1 budget | decision → epoch ≤ 10 s; epoch → every point p99 ≤ 2 min; cache residue ≤ 10 min filtered at read; slack ≈ 3 min; RM1 p99 ≤ 15 min | seconds | PROPOSED | N8 |
| RM2 | ≤ 30 days, `D_force` day 20; expedited decision ≤ 24 h, purge ≤ 72 h | days, hours | PROPOSED | N9, N11 |
| Guarded connections | ≈ 1.44×10⁵ attempts/s at peak + ≈ 93 gateway requests per render | connections | derived | N12 |
| Leaked signing key verification bound | ≈ 10 min (directory cache 300 s + signature expiry 300 s) | seconds | derived | N13 |
| API-key revocation | ≤ 10 s p99 fast path; ≤ 60 s epoch otherwise | seconds | PROPOSED (Y10 X-2) | N14 |
| ZDR terminal hold | 10 min | minutes | E2, Exa-exact | N15 |
| CSAM preservation | 365 days | days | E4 | N16 |
| Breach notification | ≤ 72 h | hours | E4 | N17 |
| Critical renderer CVE patch | ≤ 72 h | hours | PROPOSED | D10 |

### 6.5 Cost (K4; list unless stated)

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Infrastructure, B2 basis | $8.25M/month list → $4.13M committed (×0.501) | derived | `55_K4` §1.3 |
| Infrastructure, reconciled with stream deltas | ≈ $8.68M list (+5%) → ≈ $4.35M committed | derived | §1.4 |
| LLM, D3 routing | $2.54M/month (2.43×10¹³ tokens/month at a blended $0.104 per 10⁶); all-S $2.13M; premium $5.4M; all-M $41.5M; all-F $82.9M | derived on E4 prices | Verdict 1; CL-734 |
| Total COGS | ≈ $11.2M list / ≈ $6.9M committed; LLM 23% / 37% | derived | §1.3 |
| Per 10³ external requests | $1.07 list / $0.66 committed (vs B2's $0.785 excl. LLM) | derived | §1.3 |
| Corpus maintenance (fixed) | $6.01M list / ≈ $3.0M committed | derived | §1.3 |
| Fully loaded per 10³ requests | `lite` $0.34 · `auto` $0.49 · `deep-lite` $4.35 · `deep` $13.0 · Answer $1.09 · Contents $0.29 per 10³ pages · Monitor run $0.79 → $0.59 | derived | §5.3; CL-735 |
| Margin at list | 91% / 93% / 64% / **−8%** / 78% / 71% / 61% → 71% | derived | Verdict 3 |
| Per execution | `lite` $0.089 per 10³; full cascade $0.223 per 10³ | derived | §5.3 |
| Per 10⁶ pages | fetch $0.32 per 10⁶ attempts; history $1.78 per 10⁶ payload rows (180 days); parse $0.62–0.81; render $37 (B2) / $26 (C5); embed $15.7; extract $59; all-in ≈ $17 per 10⁶ processed pages | derived | Verdict 4; CL-736 |
| Storage per usable TB-month | RAM $8,031 ($3,643 3-year) · NVMe $382 ($177) · express $110 · standard $21 · cold $4 | derived on E4 | Verdict 5; CL-737 |
| T0 vs T2 doc-month | $0.00090 vs $0.000023 (≈ 38×) | derived | CL-738 |
| Agentic units | Answer $0.0006 LLM; Agent mean $0.137 LLM / $0.16 all-in, ultra ≈ $3.6; Websets item $0.0013 at acceptance 0.22 … ≈ $0.096 at 0.003 | derived | Verdict 6 |
| Self-hosting | Websets lane $163k self-hosted (3-year, util 0.8) vs $361k external S; interactive deep $1.69M self-hosted (util 0.24) vs $1.14M external | derived | CL-739 |
| Daily full refresh | $54.7M vs $8.25M (6.6×) | derived | CL-740 |
| Break-even | ≈ 356 mean req/s (list infra) / ≈ 201 (committed); list revenue upper bound ≤ $71.5M/month; gross margin ≈ 85–91% | derived | CL-741; Verdict 10 |
| Re-embed of the index | $0.54M (idle committed) · $1.08M (capacity blocks) · ≈ $1.37M lifecycle | derived | D9 |

### 6.6 Synthesis arithmetic on the hand-offs nobody priced (labelled; no new facts)

These combine one K note's quantity with another's price. They are inputs for X2 and K4, not decisions (§9.3 X-5).
- **K1 judge tokens.** At K4's blended class-S rate (≈ $0.082–0.13 per 10⁶; `55_K4` §1.2), one incremental gate (≈ 2.4×10⁷ tokens; `52_K1` §1.3) costs ≈ $2–3, and a first full suite (≈ 8×10⁸) costs ≈ $66–104. At the blended class-F rate (≈ $3.18 per 10⁶), they cost ≈ $76 and ≈ $2,500. K1's q-candidate 1 asks whether judges may exceed the small class.
- **K1 frames.** Two retained frames (`k1_frames_retained` = 2; DI-464) at ≈ $940/month each is ≈ $1.9k/month cold, consistent with K4's $4 per TB-month (CL-737).
- **K2 telemetry.** K2's NFR3 ceiling (≤ ≈ 2% of infrastructure) on K4's reconciled $8.68M list is ≈ $0.17M/month (≈ $87k committed). The tail-sampling tier (RK-233) has to fit inside it.
- **K2 US standby.** K2 prices the standby against B2's list basis (+12% of $8.25M). Against K4's total list COGS (≈ $11.2M), ≈ $1.0M is ≈ 9%. Under K4's index-fleet commitment multiplier (0.518; `55_K4` §1.2), the index-replica part (≈ $0.92M) would be ≈ $0.48M.

### 6.7 Worksheet deltas the stream proposes (for B2/X1 under REQ-B2-02/15/16)

- **K1 (DI-464):** `k1_gated_slices` 25, `k1_queries_per_slice` 1,000, `k1_label_hours_per_day` 20, `k1_label_s` 60, `k1_judge_tokens_per_pair` 1,600, `k1_frames_retained` 2, `k1_frame_days` 60.
- **K2 (DI-465):** `slo_avail_interactive` 0.999, `slo_avail_deep` 0.995, `slo_partial_auto_max` 0.01, `attempt_log_row_bytes` 100, `attempt_log_compression` 3, `span_keep_fraction` 0.03, plus the membership-log and timing rows.
- **K3 (DI-466):** `removal_requests_reviewed_month` 1e4, `review_min_per_request` 5, `rm0_business_days` 5, `deny_epoch_s` 10, `zdr_terminal_hold_min` 10, `csam_preserve_days` 365, `secret_patch_sla_h` 72.
- **K4 (DI-467…475):** commitment multipliers, portfolio shares, LLM classes, usage shapes, Exa list prices, ρ ceilings, derived unit-cost ids, reconciliation rows (`write_gpus_provisioned` 540 priced; read pool restated; new KE lines) and sensitivity additions.

---

## 7. Failure modes & drills

The K notes each carry a full drill table (`52_K1` §9 #1–#10; `53_K2` K2-1…K2-14; `54_K3` K3-FD-1…15; `55_K4` FM-1…FM-7). The drills below are the cross-cutting ones, where a fault in one plane is caught or contained by another K box.

| # | Inject | A naïve system shows | Detect (who) | Recover | Invariant |
|---|---|---|---|---|---|
| XK-1 | Home region unreachable from the EU for 30 min (K2-1) or down for 2 h while noindex directives and an erasure arrive (K3-FD-1) | every EU replica crosses `D_max` and fails closed: a global outage | region state FROZEN (K2); RM1 histogram and epoch age per region (K3) | K2: the removal quorum keeps heartbeats flowing. K3: region-originated adds apply locally and the home merges on recovery with an empty diff. **The two notes specify different recoveries** (X-1) | INV-4, INV-180 / INV-182 |
| XK-2 | Restore the job store from a 10-day-old backup (K2-7) | outputs quoting removed sources reappear | suppression canary on job outputs (K2 §5.3) | deny set loaded first; read-time redaction; purge-plan replay (K2 D8; K3 D11) | INV-4, INV-178 |
| XK-3 | A suppression canary resurfaces in the EU result cache (K2-10) | silent policy breach | suppression canary per enforcement point → page (REQ-K2-08) | flush; root-cause the cache filter | INV-4 |
| XK-4 | A judge provider updates its model under a stable name (`52_K1` §9 #1; RK-223) | gates pass a verbose-page regression | daily drift canary on ≥ 2,000 human pairs: κ −0.12 (K1) | freeze judge@v for gating; human diff labels; new calibration | INV-101, INV-170 |
| XK-5 | A tenant's raw query is pasted into a fixture set (`52_K1` §9 #7) | ZDR breach | provenance validator on `QuerySet` (K1); ZDR canary scan (K2 REQ-K2-09) | delete; audit; K3 | INV-173, INV-177 |
| XK-6 | Multiplicity false blocks: a 25-slice gate at 80% power (`52_K1` §9 #6) | every release blocks; owners waive by habit | gate pass-rate and waiver-rate dashboards (assigned to K2 by K1, **not in K2's catalogue**, X-4) | min_n by D7; sequential top-up | INV-174 |
| XK-7 | A provider's small-class output price doubles overnight (FM-1) | margin erodes silently | `price_delta_max` > 5% on weekly re-read; `cogs_over_ceiling_rate` (K4, alarmed in K2) | new price-book version; ceilings recomputed; reservations settle under their own version | INV-190, INV-6 |
| XK-8 | A prompt-template change breaks the shared prefix (FM-2) | `deep` COGS +46% | `cache_read_share` per pool (K2 measures; REQ-K4-08) | roll back; prefix lint in CI | INV-6 |
| XK-9 | A data-plane key appears in a public repository (K3-FD-12) | spend runs until someone notices | scanner intake → `exposed` within seconds (K3) | spend clamped at once (**clamp value unpriced**, X-5); revoked at 1 h | INV-6 |
| XK-10 | A new extraction step calls a stock HTTP client to the metadata address (K3-FD-9) | SSRF | deploy lint against the egress register; default-deny drop; egress canary | refuse at deploy | INV-183 |
| XK-11 | A zombie publisher resumes after a 40 s pause (K2-6) | rollback release | stale-epoch CAS reject; daily injected zombie per protocol (K2 D12) | none needed | INV-12, INV-179 |
| XK-12 | An LLM provider's retention terms move to 90 days (K3-FD-14) | erased text persists at a processor | provider-registry review | deployment ineligible for non-ZDR traffic; rerouted in class (K3 D6; K4 D3 route versions) | class 31; INV-8 |
| XK-13 | A structural release passes offline and regresses live on uncovered traffic (`52_K1` §9 #10) | re-query rate +20% on one class | bake-window canary + two aggregate signals (CT-348) | one-release rollback; add a slice | INV-174 |
| XK-14 | Witness + EU lost together (K2-11) | — | removal quorum lost | home fails closed after `D_max` by design; restore a voter | INV-4 outranks availability |

**Advanced drills.**
- **Circular gold** (`52_K1` §9 advanced drill). A new embedding space passes every slice, but its S-QC05 gold came from KE records resolved with the same space. The fix is to draw known positives from F6's eval-partition audited statements only (OQ-364; INV-170 extended).
- **The `D_max` trap** (`53_K2`). If the deny epoch comes only from the home region, every replica fails closed once `D_max` (ten minutes) passes.
- **Breach tabletop** (K3-FD-15). The sink registry plus the citation index enumerate the affected teams and data classes within 24 h, inside Art. 33's 72 h.

---

## 8. Summary and misreadings

### 8.1 In brief (how the system knows it works, keeps working, stays legal and stays affordable)

> Four cross-cutting pieces, each a gate or a register rather than another data path.
>
> **Evaluation is the release gate**, not a dashboard. A data release every minute changes no definitions, so it gets checkers and canaries. A new model, space, router or threshold must be non-inferior on every query-class slice, and we report the worst slice, never a blended mean. Agents don't click, so we replay old and new on a frozen frame and judge only the diff. An off-the-shelf LLM judge gives breadth, but it never grades its own model family, and human labels anchor close calls. With 25 slices we power each one near 99.6%, about a thousand queries, or a neutral release blocks almost every time. Zero-tolerance properties like removal leaks we count exhaustively.
>
> **Observability** separates request-shaped from item-shaped visibility: spans with tail retention for requests, a 32-byte stamp per hop for documents. 'Why did URL X disappear' is a walk over single-writer records that returns the first blocking stage. We page only on SLO burn rates and invariant breaches.
>
> **Reliability** is one fenced home region and one small consensus store for pointers, about two hundred writes a second, with an epoch every resource checks. Losing the home region freezes writes and the EU serves its last release with a notice. The trap is removal: if the deny epoch only comes from home, every replica fails closed after ten minutes. So removal must keep working across regions, either through a cross-region quorum with a witness or because suppression adds commute and any region can add.
>
> **Compliance** is three removal clocks: decision, 15-minute suppression, 30-day purge with receipts. Erasure is global because an API can't see where the end user is. There's one SSRF guard at the only two places that dial untrusted hosts.
>
> **Cost** is three layers. Corpus maintenance is about $6M a month at list whatever the traffic. Serving-variable is cents per thousand executions. LLM tokens range from $2.5M to $40M a month depending on model class, so model class is the biggest lever. A lite search costs about 34 cents per thousand against a $4 price. Deep is the only product under water, and pool-then-rerank plus a token ceiling fixes it.

(Composed from `52_K1`, `53_K2`, `54_K3` and `55_K4`. The removal sentence states both K2's and K3's mechanisms because X2 has not chosen between them, X-1.)

### 8.2 *(omitted from the public edition)*

### 8.3 Misreadings to avoid

- "LLM judges agree with humans 97% of the time." That figure is one vendor's tuned prompt on easy examples (83% on hard ones). Per-label κ in open reproductions is ≈ 0.3–0.6 (`52_K1`).
- "p = 0.03, so it's better." A release needs non-inferiority on every slice plus a power statement (`52_K1`).
- "Recall@10 dropped", without saying which recall. R_idx vs exact, R_full vs fp16, ρ and window recall are different populations (`52_K1`).
- "Replication is our backup." It copies corruption and deletes (`53_K2`; F11).
- "A lease guarantees one owner." Only with fencing at the resource (`53_K2`; F2).
- "99.99% because Exa shows 99.99%." That status-page number has an unknown method, and our topology prices 99.99% at about +12% (`53_K2`).
- "We comply with GDPR/DMCA" as a design. Name the mechanism and the clock (`54_K3`).
- "robots.txt Disallow de-indexes." It does not, and Exa says so explicitly (`54_K3` F3).
- "Region-scoped erasure, like Google." Google can geolocate searchers; an API cannot (`54_K3` F6, D2).
- "We delete it from the index", meaning a soft delete. Deletion vectors leave bytes until rewrite and version expiry (`54_K3`; `28_E5` F7).
- "Serving search is cheap." It is cheap per request, but the RAM fleet is the largest infrastructure line (`55_K4`).
- "Self-hosting is 10× cheaper." That holds only against last year's small-model prices and at utilisation 1 (`55_K4`).
- Quoting $6.88 as "the" GPU price. The market runs $2–7 by commitment (`55_K4`).
- Product names instead of mechanisms. The mechanisms are "a five-voter linearizable store with leases and revision-based CAS", "a paired randomisation test over per-query differences", "a small-class model at ≈ $0.10/$0.50 per 10⁶ tokens" (`53_K2`, `52_K1`, `55_K4`).
- Mixing populations: requests, executions, fetch attempts, renders, processed pages and served docs; removal requests, URLs, records and keys (§6.1).

### 8.4 *(omitted from the public edition)*

### 8.5 *(omitted from the public edition)*

---

## 9. Open questions & risks

### 9.1 Operator-question candidates (q-candidates)

| # | Question | Working default (note) | Register |
|---|---|---|---|
| q1 | **Removal across regions:** K2's cross-region 5-voter quorum (2 + 2 + witness), or K3's multi-origin grow-only adds with home-only lifts, or both composed? | K2: adopt the quorum. K3: adopt regional adds. **The two defaults conflict** (X-1) | OQ-369 (K2), OQ-B3-06 (closed by K3, proposed) |
| q2 | Region-loss posture and availability target: EU spillover and 99.9%, or a US standby read region (≈ $1.0M/month) for 99.99%? | spillover, 99.9% at C0 (`53_K2` q-candidate 1) | OQ-368; CF-193 |
| q3 | Judges larger than the write-pool cap, behind the Q-30 gateway and including external providers; is PPI rectifier fitting "configuration tuning" under G1 B15? | yes to both; judge verdicts never become fit labels (`52_K1` q-candidate 1) | — (note OQ list only) |
| q4 | Run the Exa comparison adapter monthly (≈ $175 per retrieval-suite pass), subject to the provider's terms (K3)? | designed; running it needs an explicit grant (Q-12 pattern) | RK-227 |
| q5 | K1 label capacity ≈ 20 h/day plus ≈ 420 h per judge version, as worksheet parameters | yes; lower capacity lengthens M/A gates (`52_K1` q-candidate 3) | DI-464; RK-226 |
| q6 | Per-tenant opt-in eval logs at C2 | C2, region-confined, never default | OQ-071 / OQ-B3-08 |
| q7 | Robots precedence: never more permissive than `*` (departs from Exa's chain) | K3 D5 default; one policy-artefact line to revert | OQ-348; CF-198; RK-239 |
| q8 | Global erasure vs region-scoped erasure accepted as unenforceable | global (`54_K3` D2) | OQ-375; RK-235 |
| q9 | Is search indexing TDM under DSM Art. 4? | KE extraction and generative use are TDM; indexing is `search` | OQ-376 |
| q10 | Recipient notification (Art. 19): no per-item notice at C0 | recipients enumerable; `extended` event reserved | OQ-064 |
| q11 | Data-broker status of the people/Websets vertical; DROP list ingest | C2 extension, off | OQ-377 |
| q12 | §2258A applicability to a search API (counsel) | preservation store exists, used only on a reported item | OQ-378 |
| q13 | Publish aggregate removal counts (transparency report)? | internal at C0 | OQ-379 |
| q14 | Commitment posture: the D2 portfolio (3-year on floor fleets and ≈ 80% of GPUs) or 1-year only; own the GPU floor? | D2 | OQ-380; RK-241 |
| q15 | Premium synthesis as separately priced SKUs (mid class) vs class S within Exa-like prices | D3 (class S) | OQ-381; RK-242 |

### 9.2 Non-operator open questions (for plane rows, X2 and v0)

- **K1:** OQ-359 (judge-only gates in H4/G2/I1 vs D6; CF-188); OQ-360 (eval retention roots and pin-pool BATCH capacity; CF-190); OQ-361 (measure σ_d, rectifier SD and the false-block rate; sign-flip vs bootstrap); OQ-362 (one language gate for rerank and highlights; Y8 X-5); OQ-363 (the Snapshot as-of frame needs the version index at C0); OQ-364 (S-QC05/S-QC10 gold from eval-partition statements only); OQ-365 (K4 to price judge tokens, frames, adapter); OQ-366 (K2 alarms on gate pass, waiver and rollback rates); OQ-367 (propensity logging schema).
- **K2:** OQ-370 (J1 credit and spend leases under home loss beyond the lease horizon; CF-195); OQ-371 (`INDEX_FROZEN` on CT-048); OQ-372 (witness placement and jurisdiction, K3); OQ-373 (class-B rebuild RTOs unmeasured); OQ-374 (US headroom for EU traffic at peak under N+1; Y8 X-6). The note's OQ 8 (backup retention vs legal-hold exports) and OQ 10 (telemetry compute unpriced) have no register rows (§9.3 X-5, X-9).
- **K3:**
  - `54_K3` OQ 8 (legal-records retention for counsel);
  - OQ 10 (Exa's terms of service were INACCESSIBLE; a later row with a PDF tool should read them);
  - OQ 11 (the `exposed` clamp value waits on K4);
  - OQ 12, the X2 items: CF-158, part of CF-152, the CT-B3-07 enum additions, the CT-155 region-originated stream, E5 class 31, and REQ-I4-32 / REQ-J2-07 moving to 10 min.
- **K4:** OQ-382 (ρ values PROPOSED); OQ-383 (unread prices: EU compute deltas, customer egress, ingress, NAT/egress proxy, tiering monitoring, CF-080 proration); OQ-384 (vendor-data licensing unpriced); OQ-385 (usage shapes measured per pool by K2); OQ-386 (purchase option behind reserved figures, ±10% on committed lines); OQ-280 answered in part (CF-201 open).

### 9.3 Contradictions and gaps (each becomes an X2 item)

**X-1 — Two different fixes for the home-region-loss removal flaw (between notes; the main K-stream contradiction).**
- **The flaw both notes find.** Under `14_B3` D11(4) and `27_E4` D10, home-only removal fails every read region closed after `D_max` (10 min) when the home region is lost. That contradicts `14_B3` D14's "a read region … keeps serving" (CF-191; CL-716; OQ-B3-06).
- **`53_K2` D9.** Suppression records and the deny-epoch head live in a **5-voter cross-region consensus group** (2 home, 2 EU, 1 witness). A removal is acknowledged only after a two-region quorum commit (RPO 0 across regions). The quorum leader publishes a heartbeat every 10 s, and a replica fails closed only if it is partitioned from the quorum (REQ-K2-22; INV-180). K2's fencing table lists "deny-epoch publisher (K3, D9)", with the quorum's term as the epoch (`53_K2` §6.5). The cost is one inter-region round trip per accept and a witness. If the witness and one region are lost together, no new removals are possible (K2-11).
- **`54_K3` D1.** **One home-region writer** issues decisions and lifts under its fenced epoch. When the home writer has been unreachable for more than 2 min, any region may insert **region-originated adds** (`epoch = (region, local_seq)`) into a grow-only set, and the home merges them by union on recovery. `D_max` is measured "against the newest of the home epoch and regional adds" (REQ-K3-06; INV-182). There is no witness. A regional add lost with its region is re-derived from the intake log (`54_K3` D1 failure mode). K3 explicitly rejects multi-writer lifts (an OR-set) and records option (b), "a single global writer, with no emergency path".
- **Why they conflict.** Neither note read the other. The registers carry both: CF-191's proposed resolution names only K2 D9, OQ-369 is open for K2's quorum, K3 marks OQ-B3-06 closed with the regional-add reading, and INV-180 ("the removal service's quorum is the only automatic cross-region authority transfer") sits beside INV-182 ("adds … may originate in any region"). They differ on:
  - the RPO of an accepted removal across regions (0 vs re-derivable);
  - where suppression records are authoritative (the quorum vs the home writer plus regional logs);
  - the `D_max` freshness proof (the quorum heartbeat vs the newest home or regional add);
  - the witness and its jurisdiction (OQ-372 is assigned to K3, but K3 has no witness);
  - the drills (K2-1/K2-11 vs K3-FD-1/2).
- **A gap in K3's reading** (synthesis observation; no new fact). K3 does not state what a read region uses as its freshness proof during a home outage in which **no** regional adds are flowing. As written, "newest of the home epoch and regional adds" could still age past `D_max` in a quiet period. K2's heartbeat answers exactly that case.
- **Reconciliation proposal (synthesis).** The two mechanisms compose. K2's quorum could hold the suppression set and heartbeat, which gives the freshness proof and RPO 0. K3's add/lift asymmetry could become the quorum's semantics: adds are commutative, idempotent inserts, and lifts are issued only by the elected leader and name exact ids. K3's region-originated add path would then be needed only when the quorum itself is unavailable (K2-11).
- **Decision owners.** The operator rules q1. X2 then amends `14_B3` D14, D11(4), INV-180 and INV-182 together, and assigns OQ-372.

**X-2 — Invariant wording (consequence of X-1).** INV-180 and INV-182 cannot both be ratified as written. INV-180 says the quorum is the only automatic cross-region authority transfer. INV-182 lets any region originate an authoritative add. X2 should ratify one combined statement after q1.

**X-3 — Witness jurisdiction lands nowhere.** K2 OQ-372 asks K3 to confirm that the witness's jurisdiction is compatible with storing suppression records. Those records may include personal data under erasure requests, although K3 hashes scope keys (`54_K3` D11: "hashed scope keys are kept for as long as the suppression is"). K3 did not address a witness, because it did not read K2. Owner: K3/X2 after q1.

**X-4 — K1 → K2: gate-health alarms are missing from K2's catalogue.** K1 asks K2 for gate pass-rate, waiver-rate and post-pass-rollback alarms and a weekly report (OQ-366; REQ-K1-34; `52_K1` §9 #6, the waiver-culture risk RK-224). `53_K2`'s SLO, alert and canary sections do not mention them. K2 lists K1 as a consumer of CT-352 and K1's golden queries as a canary (§5.3), but nothing more. Owner: K2/X2.

**X-5 — Cost hand-offs nobody priced.** Five K-stream items wait on K4, and `55_K4` (written in parallel) prices none of them:
- K1's judge tokens, frames and comparison adapter (OQ-365);
- K2's tail-sampling tier and telemetry compute (RK-233; `53_K2` OQ 10, which has no register row);
- K3's `exposed` spend clamp value (`54_K3` OQ 11: "`min(plan floor, $5/day)` waits on K4");
- K2's US standby read region, which K2 priced itself at B2 list (N15), not on K4's price book or portfolio.

§6.6 gives labelled synthesis arithmetic for all of these except the clamp. Owner: K4 (a CT-372 version) and X2.

**X-6 — Two activation-time evidence artifacts.** K1 makes a kind-matched gate record (CT-345) the activation CAS precondition (INV-169; REQ-K1-01). K2 makes "a gate verdict id" from its data-quality registry (CT-354) a required activation-CAS input (REQ-K2-10). K1's class D (data releases) names its evidence as "manifest checker; none from K1" (`52_K1` D2), and K2 D4 places its checks at seal, cut, manifest and promotion.
- **Reconciliation proposal (synthesis).** The CT-354 verdict at manifest placement *is* class D's evidence. For classes N…K the CAS checks both artifacts: the K1 gate record for the definition change and any CT-354 gate verdicts for the data it produced. X2 should state one precondition list per artifact kind, so that neither record is silently optional.

**X-7 — K4's lever table vs K2's region-loss posture.** K4 lists `min_replicas_secondary` 2 → 1 (−$0.57M/month; owners G5, K2; trade-off "EU availability") as lever #7 (`55_K4` DD7). K2's degraded-failover posture depends on EU read capacity: ≈ 48% of US mean via spillover (N14; D10). Y8 X-6 already notes that h_min = 2 in the EU makes every EU replica load-bearing. Taking the lever would weaken q2's working default. K4 records the trade-off but not this dependency. Owner: K2/K4 at q2.

**X-8 — K4 prices B2's Websets token line, not the revised one.** K4 prices the Websets verification lane at B2's 2.0×10⁶ tok/s (`55_K4` DD2 table, line "Websets verification lane (2.0×10⁶ tok/s)") and total LLM at 8.0×10¹¹ tokens/day. Y9 §6.8 and Y9 X-3 put the I3 cascade at ≈ 1.17×10⁶ small tok/s (1.36×10⁶ total Websets) and the total at ≈ 7.77×10¹¹/day (−3%). *Synthesis inference:* K4's $361k external and $163k self-hosted lane figures are therefore upper bounds, as are I4's 65–108 H100s against Y9's ≈ 38–63. K4's self-hosting rule (D6) compares the two options at the same load, so it is driven by utilisation and the GPU price rather than by the lane's token volume. Owner: K4/I3/I4 (Y9 X-3 stays open).

**X-9 — Backup retention vs legal holds: probably consistent, needs recording.** K2 sets content-bearing backups ≤ 21 days (D8; REQ-K2-21) and asks K3 to confirm that the legal-hold path is separate (`53_K2` OQ 8, no register row). K3 D11 puts holds in a sealed, region-local legal-records store with no serving path, never restored into a serving region, and holds delay purge only. *Synthesis reading:* that answers K2 OQ 8 (consistent). `24_E1` D11(4)'s legal-hold exports (E1 class 27, referenced by CT-364) should be checked against K2's ≤ 21-day rule. X2 records it.

**X-10 — Already registered K-stream conflicts** (dispositions as folded):
- **CF-188** (open, OQ-359): judge-only gates in `43_H4` D14 / `36_G2` D11 vs K1 D6.
- **CF-189** (open): S-QC07 as a gated slice vs freshness as a census check plus K2 lanes. K1 and K2 are consistent here; X2 amends `12_B4`.
- **CF-190** (proposed; OQ-360): pins ≤ 7 days vs eval frames as cold retention roots.
- **CF-192** (proposed): F5 fail-loud on `K_R` age in FROZEN mode.
- **CF-193** (open; q2).
- **CF-194** (resolved, consistent): job-store PITR is DR, not failover.
- **CF-195** (open; OQ-370).
- **CF-196 / CF-197** (resolved, proposed): ZDR hold 10 min replaces I4's 24 h and J2's 1 h. K2 D7 excludes ZDR state from the job-store PITR, which is consistent.
- **CF-198** (open; q7).
- **CF-199** (resolved): the external Websets lane is ≈ $0.36M at current small-class prices; I4's decision stands for capacity reasons.
- **CF-200** (resolved): I2 adopts the price book; Y9 X-14 closed.
- **CF-201** (open; OQ-280): I3's `verify_large_usd_per_mtok` 0.7 vs ≈ 1.32 external M / ≈ 0.12 self-hosted.
- **CF-202** (partly resolved): T9 is only partly confirmed.
- **Also dispositioned by K3:** CF-094 (no purge hold for crawled takedowns), CF-158 (leaked key: clamp at once, revoke at 1 h) and CF-152 (recommendation recorded; OQ-302 stands).

**X-11 — Against HLD v1.** No K decision contradicts a G1 ruling outright. Three refinements need X2 to amend frozen text:
- HD-10 and `14_B3` D14 are amended by X-1's outcome.
- CT-B3-07, frozen at G1 (Y2 C6), gains additive enum values (`54_K3` D2).
- `Y2` §6.2's cost row ("$8.25M/month … LLM unpriced") is superseded by K4's ≈ $8.68M reconciled infrastructure plus $2.54M LLM. Y2 B10 is discharged (`55_K4` §1.3–§1.4).

Y2 B16 (per-slice, worst-slice eval) is implemented by INV-174.

### 9.4 Risks

| Id | Risk | L / I | Mitigation | Owner |
|---|---|---|---|---|
| RK-229 | Home-region loss becomes global through `D_max` if neither D9 nor D1 is adopted | low / very high | X-1 | K2, K3 |
| RK-222 | LLM judge unreliable among strong systems and under circularity | high / high | independence rule; human diffs; PPI | K1 |
| RK-223 | Judge drift under a stable provider model name | medium / high | pinned versions; daily drift canary | K1, I4 |
| RK-224 | Multiplicity false blocks lead to a waiver culture | high / medium | power for multiplicity; top-up; waiver limits (alarms missing, X-4) | K1, K2 |
| RK-225 | Synthetic suites diverge from real agent queries | medium / medium | aggregate-distribution comparison; opt-in calibration (C2) | K1 |
| RK-226 | Label capacity below ≈ 20 h/day lengthens M/A gates | medium / medium | priority order | K1 |
| RK-227 | Competitor benchmarking blocked by terms | unknown / low | internal suites still gate; the Q-31 gap is then unmeasured | K1, K3 |
| RK-228 | Frames expire before multi-release comparisons finish | low / low | monthly frames; label reuse | K1, G5 |
| RK-230 | Untested restores fail when needed | medium / high | monthly restore tests (INV-178) | K2 |
| RK-231 | Alert fatigue | medium / medium | burn-rate-only paging | K2 |
| RK-232 | Canaries take a special path | low / high | ordinary hosts; rotation | K2, K3 |
| RK-233 | Tail-sampling tier costlier than budgeted | medium / low | 3% retention; K4 pricing (X-5) | K2, K4 |
| RK-234 | False automatic promotion if automation is enabled later | low / high | operator-initiated only | K2 |
| RK-235 | Global erasure over-suppresses public-interest material | medium / medium | Art. 17(3)(a) balancing; K1 suppressed-share alerts | K3, K1 |
| RK-236 | Review queue backs up; RM0 breaches one month | medium / high | staffing parameter; bulk verified-owner tooling | K3, K2 |
| RK-237 | A provider retention change exceeds class 31's bound | low / medium | quarterly registry review | K3, I4 |
| RK-238 | Removal-channel abuse | medium / medium | element validation, literal scope, sender reliability | K3 |
| RK-239 | The robots departure reduces coverage vs Exa | medium / low | measured; one artefact line to revert | K3, K1 |
| RK-240 | A free-text claim leaks an Art. 9 category past the lint | medium / high | F6 probe; E5 repair | F2, F6, K3 |
| RK-241 | Stranded commitments after measured fleet reductions | medium / medium | D2 portfolio rule; re-homing | K4 |
| RK-242 | Class-S quality insufficient for deep or Answer premium | medium / high | K1 gates; separate SKUs (q15) | K4, K1 |
| RK-243 | Provider repricing or cache-hit collapse erodes margins | medium / medium | weekly re-read; prefix lint | K4 |
| RK-244 | `deep` has a negative fully loaded margin | high / medium | pool-then-rerank; token cap (REQ-K4-11) | K4, I2 |

**Updated upstream risks:**
- RK-004 (the Q-31 off-the-shelf quality gap) is measured monthly via CT-349.
- RK-030 and RK-173 are covered by K1 D4.
- RK-151 is covered by K1 D14.
- RK-175 stands: hard Websets searches cost $1.5–1.7 on the PROPOSED cascade vs $0.835 retail (`55_K4` Register deltas).

---

## 10. REQ index (every REQ the stream emitted, with a proposed spec-Part target)

Stream K emitted **121 REQs**: REQ-K1-01…34, REQ-K2-01…30, REQ-K3-01…33 and REQ-K4-01…24. Y11 emits none (no new facts). Part XII (cross-cutting) is primary for every row. The other Parts listed are where the REQ is enforced, measured or consumed, mapped onto meta-plan §7: III architecture and invariants, IV acquisition, VI data platform, VII KE, VIII indexing, IX serving, X agentic, XI platform shell, XIII walkthroughs and drills, XV build and testing. ⚠ marks a REQ affected by a §9.3 item.

**K1 — evaluation**

| REQ ids | Topic | Proposed Part |
|---|---|---|
| REQ-K1-01 ⚠ X-6 | gate class per artifact kind, derived from the digest diff; CAS refuses the wrong class | XII, III |
| REQ-K1-02 | gate records in the CT-214 shape with CT-345 fields | XII, III |
| REQ-K1-03 | per-slice one-sided non-inferiority bound; every slice and the worst slice; no weighted-mean gate | XII |
| REQ-K1-04 | min_n for ≤ 10% all-slice false-block; underpowered slices labelled | XII |
| REQ-K1-05 | census checks for zero-tolerance properties | XII, IX |
| REQ-K1-06 | one sequential top-up doubling n | XII |
| REQ-K1-07 | replays on frozen frames; one read set per execution; current deny set applies | XII, III, VIII |
| REQ-K1-08 | determinism canary or that kind's gates block | XII, VIII |
| REQ-K1-09 | diff classes; content/unexplained block; removal excluded | XII |
| REQ-K1-10 | unjudged documents never non-relevant; complete judgments before scoring | XII |
| REQ-K1-11 | judgment cache key; judgments never stored as labels | XII, VII |
| REQ-K1-12 | deterministic graders before LLM judges | XII |
| REQ-K1-13 | pairwise in both orders; split = tie | XII |
| REQ-K1-14 | judge and gold independence attestation | XII |
| REQ-K1-15 | calibration report per judge@v per gated slice before gating | XII |
| REQ-K1-16 | PPI-rectified absolute slice estimates | XII |
| REQ-K1-17 | ≥ 50 blind human diff labels per affected slice for M/A, circularity-sensitive and near-margin releases | XII |
| REQ-K1-18 | daily judge drift canary (≥ 2,000 pairs) freezes a judge version | XII, X |
| REQ-K1-19 | no raw tenant text in evaluation data except opt-in (C2), region-confined | XII, XI |
| REQ-K1-20 | dev/gate/sealed partitions; quarterly sealed run | XII |
| REQ-K1-21 | memorisation share and degraded-search sensitivity per suite | XII, X |
| REQ-K1-22 | suite regeneration every 3–6 months; committee-built agentic gold | XII |
| REQ-K1-23 | `EquivalenceCertificate` and `AnnRecallReport` on change and nightly | XII, VIII |
| REQ-K1-24 | nightly lexical exhaustive-vs-pruned identity audit; stats-rotation check | XII, VIII |
| REQ-K1-25 | separate metric catalogue layers (REQ-A4-08) | XII |
| REQ-K1-26 | routing gate as regret per slice; class accuracy reported only | XII, IX |
| REQ-K1-27 | reference loop + product agent; comparison adapter; per-effort cost–quality class-A gates | XII, X |
| REQ-K1-28 | ≥ 3 seeds per agent task; run-to-run variance reported separately | XII, X |
| REQ-K1-29 | online = canaries, opted-in shadow, ε ≤ 1%, k-gated aggregates; never a gate; one-release rollback | XII, IX |
| REQ-K1-30 | latency methodology (server-side per stage; pinned client) | XII, II, IX |
| REQ-K1-31 | eval frames as retention roots; replays on the pin pool under BATCH, never serving replicas | XII, VIII |
| REQ-K1-32 | v0 measurement campaign reports per OQ before C0 ratification | XII, XV, II |
| REQ-K1-33 | judge, adapter and replay calls reserve on owner `eval` via I4 | XII, X |
| REQ-K1-34 ⚠ X-4 | waiver rules; weekly gate pass, waiver and rollback report by K2 | XII |

**K2 — observability and reliability**

| REQ ids | Topic | Proposed Part |
|---|---|---|
| REQ-K2-01 | metrics conform to CT-351; no host, URL, tenant or query labels; cardinality alarm | XII |
| REQ-K2-02 | sinks registered with content classes; ZDR canary scan finds zero tokens | XII, XI |
| REQ-K2-03 | telemetry failure never fails or delays a request | XII, IX |
| REQ-K2-04 | audit-class records through the outbox | XII, VI |
| REQ-K2-05 | SLO registry with §5.2's SLIs per surface and region | XII |
| REQ-K2-06 | burn-rate or invariant-breach paging only | XII |
| REQ-K2-07 | availability counts own 429s, 5xx and overruns; `PARTIAL_RESULTS` feeds completeness | XII, IX |
| REQ-K2-08 ⚠ X-1 | suppression canaries per region, basis class and enforcement point | XII, III |
| REQ-K2-09 | residency and ZDR canaries over every sink and store | XII, XI |
| REQ-K2-10 ⚠ X-6 | data-quality registry with gate/alarm/quarantine; a gate verdict id required by the activation CAS | XII, VI, VIII |
| REQ-K2-11 | drift against a versioned reference | XII |
| REQ-K2-12 | URL dossier: first blocking stage, `unknown{stage}`, audited, role-gated; p95 ≤ 10 s | XII, XIII |
| REQ-K2-13 | G5 membership change log, 30 days | XII, VIII |
| REQ-K2-14 | lane latency vs corpus age dashboards; coverage panels | XII, IV |
| REQ-K2-15 | survive any one AZ at peak with class-A RPO 0 | XII, III |
| REQ-K2-16 | changes roll out one failure domain at a time; halt on 6× burn | XII, XV |
| REQ-K2-17 | no data-plane failover step depends on the control plane | XII |
| REQ-K2-18 | every store registered in CT-357; deploy lint | XII, VI |
| REQ-K2-19 | class-A restore test every ≤ 31 days, timed against RTO | XII |
| REQ-K2-20 | every restore and replay loads the current suppression set first | XII, III, VI |
| REQ-K2-21 ⚠ X-9 | content-bearing backups ≤ 21 days; transactional backups to a separate account and region | XII, VI |
| REQ-K2-22 ⚠ X-1 | removal service as a 5-voter cross-region quorum; acknowledge after quorum commit | XII, III |
| REQ-K2-23 | FROZEN mode driven by the region state record; `INDEX_FROZEN{since}` notice (OQ-371) | XII, IX, I |
| REQ-K2-24 ⚠ X-7 | refuse region-pinned tenants; steer non-pinned with J1's ladder and a receiving-region floor | XII, XI |
| REQ-K2-25 | operator-initiated, automated, fenced promotion; a returning old home boots fenced | XII, III, XIII |
| REQ-K2-26 | coordination service: linearizable, 5 voters / 3 AZs, never reuses epochs, `op_id` lookup, watches as doorbells | XII, III, XIV |
| REQ-K2-27 | resource-checked epoch on every correctness lease; egress self-fence + quiet period | XII, IV |
| REQ-K2-28 | one timing-parameter registry validated together | XII |
| REQ-K2-29 | drill catalogue on D12 cadences | XII, XIII |
| REQ-K2-30 | K2 measures the plane-assigned numbers and proposes worksheet updates | XII, II |

**K3 — security, legal and compliance**

| REQ ids | Topic | Proposed Part |
|---|---|---|
| REQ-K3-01 | removal service intake on every CT-B3-07 basis; idempotent; audited state machine | XII, III |
| REQ-K3-02 | machine bases decided with zero intake delay | XII, IV |
| REQ-K3-03 | §512(c)(3)(A) element validation; `needs_info`; designated-agent contact (C0) | XII, I |
| REQ-K3-04 | takedowns suppress only listed references | XII |
| REQ-K3-05 | RM0 ≤ one month hard; RM1 p99 ≤ 15 min; RM2 ≤ 30 days (or hold expiry + 30 days) | XII, III, VI |
| REQ-K3-06 ⚠ X-1 | adds from any region while home is unavailable; lifts only by the fenced home writer, by id | XII, III |
| REQ-K3-07 | erasure defaults to global region scope | XII, III |
| REQ-K3-08 | no per-item disclosure; `SOURCE_NOT_AVAILABLE`; never 451 | XII, I, IX |
| REQ-K3-09 | no purge hold for crawled takedowns; put-back hold and strike for tenant-hosted (C3) | XII, XI |
| REQ-K3-10 | owner console verifies host control on every request and lift | XII, IV |
| REQ-K3-11 | basis policy table is versioned, signed, config-only to change | XII, III |
| REQ-K3-12 | no special-category or contact predicates on shared persons | XII, VII |
| REQ-K3-13 | do-not-resurrect keys: salted hashes, regional salt, limited use | XII, VII |
| REQ-K3-14 | `acquisition_basis` on every observation; `no_pii_harvest` bootstrap never feeds person extraction | XII, IV, VII |
| REQ-K3-15 | robots never more permissive than `*` (SHOULD, q-candidate) | XII, IV |
| REQ-K3-16 | TDM reservation excludes generative inputs and KE extraction, not indexing | XII, IV, VII |
| REQ-K3-17 | ZDR job data ≤ 10 min after terminal, then crypto-shredded | XII, X, XI |
| REQ-K3-18 | ZDR diagnostic records carry no doc keys, URLs, cite ids or ranges | XII, X |
| REQ-K3-19 | provider deployments carry `retention_days` and `zdr_eligible`; class 31 registered | XII, X, VI |
| REQ-K3-20 | only `csam` triggers sealed preservation under a one-year hold | XII |
| REQ-K3-21 | legal holds delay purge only; end date; custodian; expiry alert | XII, VI |
| REQ-K3-22 | egress register; default-deny policy; arbitrary destinations only via the C4 guard | XII, IV |
| REQ-K3-23 | `https` certificate failures typed `tls_invalid`; no downgrade | XII, IV |
| REQ-K3-24 | isolation register (VM/PROC/DATAFLOW); no secrets in VM or PROC workloads | XII, IV, V, X |
| REQ-K3-25 | custody-register row per key class | XII, XI |
| REQ-K3-26 ⚠ X-5 | verified data-plane leak → `exposed`, spend clamp, revoke at 1 h; service keys at once | XII, XI |
| REQ-K3-27 | signed provenance at deploy (SLSA L2 at C0, L3 at design point) | XII, XV |
| REQ-K3-28 | models only in non-executable, content-addressed, licence-gated formats | XII, VI |
| REQ-K3-29 | signed, reviewed policy artefacts; two reviewers for permissiveness-widening changes | XII, IV |
| REQ-K3-30 | critical VM/PROC-tier CVEs patched within 72 h | XII |
| REQ-K3-31 | enumerate affected teams and data for any sink or scope within 24 h | XII, XI |
| REQ-K3-32 | data-broker list ingest ≥ every 45 days (MAY, C2) | XII, VII |
| REQ-K3-33 | demand-derived URLs only at k ≥ 3 eligible teams, after heuristics and the deny set | XII, IV |

**K4 — cost**

| REQ ids | Topic | Proposed Part |
|---|---|---|
| REQ-K4-01 | versioned, forward-only price book with sourced, dated rates | XII |
| REQ-K4-02 | price book separate from the rate card; ceilings record both versions | XII, XI |
| REQ-K4-03 | reservations settle under their own price version | XII, X, XI |
| REQ-K4-04 | provider rates re-read ≤ 7 days, cloud ≤ 30 days; > 5% change opens a version | XII |
| REQ-K4-05 | LLM rates per usage type and lane | XII, X |
| REQ-K4-06 | residency multiplier ≥ 1.1 on ZDR and EU-pinned routes | XII, X, XI |
| REQ-K4-07 | three-layer unit costs, reproducible from (worksheet, price-book) versions | XII, II |
| REQ-K4-08 | K2 measures output, cache-read and cache-write shares; prefix lint | XII, X |
| REQ-K4-09 | CostCeilings at ρ_mean 0.4 / ρ_cap 0.6 per fixed-price product | XII, IX, X |
| REQ-K4-10 | fixed-price synchronous products route to a ceiling-feasible class; validator | XII, X |
| REQ-K4-11 | `deep` pool-then-rerank and S-class token cap ≤ 50k | XII, IX |
| REQ-K4-12 | self-hosted lane only at ≤ 0.8× external at measured utilisation; flat load | XII, X |
| REQ-K4-13 | commitments ≤ 12-month floor forecast; spot only for idempotent work | XII, XV |
| REQ-K4-14 | hourly COGS roll-up; ≥ 99.9% attributed | XII |
| REQ-K4-15 | C5 receives Λ_render from the price book | XII, IV |
| REQ-K4-16 | TierPlan receives per-tier marginal cost per doc-month | XII, V |
| REQ-K4-17 | impact plans and migrations approved in price-book dollars | XII, VI |
| REQ-K4-18 | migration capacity planned on block or idle committed rates | XII, VI |
| REQ-K4-19 | worksheet gains price, portfolio, LLM-class and usage-shape rows | XII, II |
| REQ-K4-20 | lever table regenerated per release with sensitivity | XII, II |
| REQ-K4-21 | unit-economics check per price-book version; contribution margin first | XII, I |
| REQ-K4-22 | price-driven route changes through I4's eval-gated classes | XII, X |
| REQ-K4-23 | spend leases sized from the largest tenant's peak spend rate | XII, XI |
| REQ-K4-24 | a v0 price book may hold three LLM classes and list prices only | XII, XV |
