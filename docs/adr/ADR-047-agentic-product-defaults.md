# ADR-047: Agentic product defaults

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Amended by:** ADR-076 (Q-44, review-gate amendments)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-I1-04, REQ-I1-12, REQ-I1-14, REQ-I1-17, REQ-I1-19, REQ-I1-24, REQ-I1-26, REQ-I1-29, REQ-I3-15, REQ-I3-33, REQ-J2-07; INV-6, INV-8, INV-10, INV-18, INV-127
- **Spec:** Part X (agentic products: Answer, Agent, Websets, Agent Monitors); Part I (charter: scope tiers); Part XII (cross-cutting: security and compliance, for contact data and write-back)

## Context

The W2 agentic notes returned a set of operator-level and fidelity questions, each with a working default (Y9 §9.1, §9.3). Q-39 did not name them. The X2 plan has them recorded as ADRs on the defaults the notes used, flagged as G2 candidates rather than ruled, and Q-26 lets drafting proceed on them (X2 plan §2). Two of them are already ruled by §Q.

| Item | Question | Source and working default |
|---|---|---|
| OQ-262 | Does an `insufficient_evidence` Answer bill? | `46_I1` OQ 1: yes, as a delivered 200. Empty-gate answers, which make no LLM call, may be zero-priced (§6.4) |
| OQ-265 | Drop or annotate unsupported statements? | `46_I1` OQ 2: drop. An `extended` C1 option returns them separately |
| OQ-263 | How Exa renders inline citations in Answer text | a probe (Q-12). Hedge: no inline markers in compat (`46_I1` OQ 3) |
| OQ-264 | Exa's Answer `outputSchema` limits | a probe (Q-12). Hedge: 25 properties and 3 levels (`46_I1` D9; REQ-I1-24) |
| OQ-266 | Latency targets for `fast`, `pro` and `research` | B1 gives only `standard`, 2 s / 6 s. `46_I1` D7 proposes a table, for X2 to ratify |
| OQ-270 | A code-execution tool for the agent | `47_I2` OQ 3: omitted at C0. A sandboxed, network-less calculator at C2 if K1 shows the need |
| OQ-271 | The contact-enrichment source and opt-in | `47_I2` OQ 4: a CT-056 provider at C2, with ZDR eligibility, per-team opt-in, and no first-party harvesting |
| OQ-284 | Websets are refused under ZDR, and ZDR was the default for residency teams | `48_I3` OQ-I3-8. Residency teams are withdrawn by ADR-074, so only the ZDR refusal remains |
| OQ-285 | The HD-8 write-back default and k-threshold | `48_I3` D14: opt-in; ≥ 2 independent jobs per claim; ≥ 24 h delay |
| OQ-038 | Add the `max` Agent effort? | `11_B1` SC-038: C2, behind a beta token |
| OQ-036 | Agent Monitors in scope? | `11_B1` §4.15, SC-037: C2, `extended` |

**What Exa does.**
- An EU team "runs with zero data retention by default", and its region is fixed at creation (`51_J2` F4, E1). This is evidence only: the clone has no EU region and no residency teams (Q-43(c); ADR-074).
- Websets are refused under ZDR with `403 FEATURE_DISABLED` (exact; `11_B1` D12).
- `/agent/monitors` is an SDK-only beta behind `agent-monitors-2026-08-04`. Its refreshes are billed in ACUs (`11_B1` §4.15, via 09_A8 F9, F10).
- A `max` effort exists behind a dated beta token (09_A8 F9).

**Rulings already made.**
- **Q-38 accepted G1 B3,** the scope tiers, including SC-037 (Agent Monitors, C2) and SC-038 (`max`, C2).
- **Q-38 accepted G1 B5,** Agent Monitors as the public KE-backed surface at C2, with no bespoke API.
- **Q-12** allows probes under a $10 cap, read with the operator's key only by a row whose brief grants it. This row's brief grants no key.

**Items disposed here:** OQ-262, OQ-265, OQ-263, OQ-264, OQ-266, OQ-270, OQ-271, OQ-284, OQ-285, OQ-038, OQ-036.

Evidence class: E5 over E2 (`11_B1` §4.4, §4.6, §4.15, D12), E1 (`51_J2` F4; 09_A8 via `11_B1` F14) and the notes' arithmetic.

## Decision

Every default below holds for drafting under Q-26. Items marked **G2** go to the operator with that default as the recommendation.

**1. Answer billing (OQ-262; G2).**
- An Answer that delivers a 200 with status `insufficient_evidence` after a synthesis call **bills `answer.request{model}`**: it is a delivered 200, and an empty Search bills the same way (`11_B1` D6; `46_I1` OQ 1). The meter fires at the `citations` chunk (REQ-I1-29).
- **An empty-gate answer is zero-priced.** That is a deterministic insufficiency template that made no LLM call (REQ-I1-14). It meters a zero-priced line, so usage still shows the request.
- The rule is one price-book row (CT-372). ADR-055 sets its value.

**2. Unsupported statements are dropped (OQ-265; G2).**
- In both profiles, a statement without a `supported` verdict is never delivered in `answer`. It is re-cited, or repaired once, or dropped (prose) or nulled (fields) (`46_I1` D4; REQ-I1-12; INV-127).
- `extended`, at C1, offers `unsupportedPolicy: annotate`. It returns dropped statements in a separate `unverified[]` field, never inside `answer`.

**3. Answer fidelity probes (OQ-263, OQ-264; G2: a Q-12 key grant).**
- **Working defaults:**
  - compat Answer text carries **no inline citation markers**. Citations are the `citations[]` list, cited results only, in first-citation order (REQ-I1-26);
  - Answer `outputSchema` limits are **≤ 25 properties and ≤ 3 levels**, checked before any model call (REQ-I1-24, PROPOSED).
- **The probe.** Two read-only `/answer` calls under the operator's key, well inside the Q-12 cap. They would replace both defaults with Exa's observed values, subject to `11_B1` D1: where the documentation and the observation disagree, the documentation wins.
- They are batched with X1-G-23 and X1-G-55 (ADR-043, ADR-044) into one G2 probe request.

**4. Alias latency targets (OQ-266: ratified as PROPOSED design inputs).** `46_I1` D7's table becomes the server-side target for each alias (gateway ingress to last byte). K2's SLO table carries it.

| Alias | p50 | p99 | TTFT p50 | Server deadline |
|---|---|---|---|---|
| `fast` | 1.0 s | 3 s | 0.6 s | 8 s |
| `standard` | 2 s | 6 s | 1.2 s | 20 s |
| `pro` | 6 s | 15 s | after the loop | 45 s |
| `research` | 15 s | 45 s | after the loop | 90 s |

- `standard` is B1's value (REQ-I1-19).
- The other three are PROPOSED, and K1 or K2 re-fit them from measurement.
- A probe of Exa's aliases is not needed to build. It may inform the reference-product note (Q-14).

**5. Agent tools and enrichment sources (OQ-270, OQ-271; G2, low stakes).**
- **Code execution.** There is no code-execution tool at C0 or C1. At C2, a sandboxed, network-less calculator and table tool may be added behind K1 evidence that numeric tasks fail. It is read-only, has no egress, and lives in its own isolation tier (`54_K3` D8).
- **Contact enrichment** (email, phone) comes only through a CT-056 Connect provider at C2. Each deployment records `retention_days` and `zdr_eligible` (`54_K3` D6). Each team opts in.
  - There is no first-party contact harvesting.
  - Contact values never enter the KE or write-back (REQ-I3-15). No contact data sits on shared person entities (`54_K3` D4).
  - Contact units are billed only for validated values (`48_I3` D9).

**6. Websets under ZDR (OQ-284; G2).**
- **Exa-exact.** A team whose data class is `zdr` is refused Websets with `403 FEATURE_DISABLED`. ZDR is a team choice. The residency teams that defaulted to it, as Exa's EU teams do (`51_J2` §5.7, F4), are withdrawn (ADR-074).
- **A ZDR team that needs Websets** turns ZDR off where its plan allows: the team-screen toggle (`51_J2` §5.5; ADR-041).
- The clone does not invent a "Websets under ZDR" mode. Websets' durable items, events and 60-day retention are what ZDR forbids.

**7. HD-8 write-back (OQ-285; G2, privacy).**
- **Default off.** A team opts in (C3, SC-033).
- **What is eligible** (`48_I3` D14; REQ-I3-33):
  - verdicts and enrichment values with validated citations to public, non-suppressed, non-`noindex` observations;
  - about entities of the Q-13 KE types;
  - excluding contact formats, person-sensitive predicates and anything from imports.
- **De-identification.** `source_class = agent_job` and `source_key = H(job_id, item_id)`, with no team id. Batches are delayed ≥ 24 h.
- **The k-threshold.** A claim is released only once **≥ 2 independent jobs** support it.
- **Trust.** Such evidence alone never reaches `accepted` (29_F1 D10), and never satisfies an identity merge alone (31_F3 D13).
- **Never written back:** tenant-derived verdicts on non-public evidence, and anything from a ZDR team.

**8. The effort set (OQ-038: closed against Q-38, G1 B3).**
- **The set.** `minimal`, `low`, `medium`, `high`, `xhigh`, `auto` and `ultra`, with the profiles in `47_I2` §1.2 (CT-252). Plus **`max` at C2**, behind `<P>-Beta`, with Exa's token accepted as an alias.
- **The `max` profile** is `ultra`'s, with a larger dollar ceiling: a K4 row in CT-375, via ADR-055 (`47_I2` OQ 5). Its in-flight caps are `ultra`'s (ADR-045).
- **Stop** is available at `high`, `xhigh`, `ultra` and `max`.

**9. Agent Monitors scope (OQ-036: closed against Q-38, G1 B5).**
- **Scope.** `/agent/monitors` (CT-025) is the clone's public KE-backed entity-fact surface: tier **C2**, fidelity **extended**, behind `<P>-Beta: agent-monitors-<date>`, with Exa's token accepted as an alias (`11_B1` §4.15). There is no bespoke knowledge-query API (SC-035 superseded).
- **Ownership.** I2 owns it as an Agent-runtime product: refreshes are billed in ACUs and run as I4 jobs. It reads the KE through F5 (CT-072, `33_F5` CT-F5-2).
- **The change feed** follows INV-14.
- **Fidelity.** The contract follows the SDK types until a delta round re-checks it (D1).

## Consequences

**Good.**
- Every agentic product default is written down once. The G2 list is short and each item has a recommendation.
- Defaults 1–7 change at most one price row, one serialiser option or one tier flag if G2 overrules them. None changes a contract's shape.
- Exa-exact behaviour is kept where Exa documents it (ZDR refusal, Agent Monitors' shape). Divergences are documented as `extended` or as compatible deltas.

**Costs and risks.**
- Dropping unsupported statements makes some answers terse (RK-167). The `extended` annotate option is the escape valve.
- ZDR teams get no Websets until they opt out of ZDR, which matches Exa but may surprise customers. The dashboard toggle makes the trade explicit.
- Write-back at k ≥ 2 with a 24 h delay still leaks *some* research interest for rare entities (RK-178). That is why it is opt-in and stays a privacy item for G2.
- The probe defaults (no inline markers; 25/3 limits) may differ from Exa's observed behaviour. Clients tuned to Exa's quirks would then see a compatible delta until the probe runs.

## Alternatives considered

- **Bill nothing for `insufficient_evidence`.** It charges nothing for real synthesis work, and invites abuse by unanswerable queries.
- **Bill empty-gate answers.** It charges for a template that made no model call.
- **Annotate unsupported statements by default.** It delivers unverified text in the default path, against INV-127's intent.
- **Inline citation markers in compat.** They are not in Exa's documented schema, so they are an INV-18 risk until a probe shows Exa emits them.
- **A code-execution tool at C0.** It is a new isolation tier and egress surface, with no Exa evidence that it is needed (`47_I2` F11 is another provider).
- **First-party contact harvesting.** It creates a personal-data liability (`54_K3` D4).
- **A Websets-under-ZDR mode.** It contradicts Exa's exact refusal, and ZDR's "nothing retained".
- **Turn ZDR off by default for residency teams.** Moot: residency teams are withdrawn (ADR-074).
- **Write-back on by default, or a shared cross-tenant verdict cache.** It leaks tenant interest and reuses tenant-worded verdicts (`48_I3` D14).
- **`max` at C1.** Q-38 B3 placed it at C2.
- **A bespoke public KE API.** Q-38 B5 chose Agent Monitors instead.

## Revisit trigger

- G2 rules any of OQ-262, OQ-265, OQ-270, OQ-271, OQ-284 or OQ-285 differently. Update that point only.
- The Q-12 probe returns Exa's inline-marker rendering or schema limits (OQ-263, OQ-264). Update point 3 under `11_B1` D1.
- K1 measures an alias's p99 more than 25% off its target for 7 days.
- K1 shows numeric-task failures above its slice gate. Reconsider the C2 calculator tool.
- A delta round (Q-20) finds that Exa documented `/agent/monitors`, `max`, or a Websets ZDR mode.
- A privacy review finds that k = 2 is insufficient for some entity class.

- **Amended by:** ADR-080 (item 28; Q-46(b)): item 1's empty-gate answer bills `answer.request{model}`, at the documented per-request price, which states no exemption (S-052); it still makes no LLM call (REQ-I1-14), and in `compat` its `citations[]` lists the retrieved results, none cited.
- **Amended by:** ADR-081 (item 2; Q-51): item 3's Answer probes, and any later check of the reference API, run only with the reference provider's written permission; the item 28 amendment above no longer cites a live-API observation.
