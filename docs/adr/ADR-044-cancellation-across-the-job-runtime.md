# ADR-044: Cancellation across the job runtime

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-076 (Q-44, review-gate amendments)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-I4-03 (amended here), REQ-I4-12 (amended here), REQ-I4-27, REQ-I3-01 (acceptance amended here), REQ-I3-11, REQ-I3-12 (amended here), REQ-I3-14, REQ-B1-25, REQ-I1-29, REQ-X1c-01, REQ-X1c-06, REQ-X1c-08, REQ-X1c-09, REQ-X1c-10, REQ-X1c-11, REQ-X1c-13, REQ-X1c-14 (acceptance amended here), REQ-X1c-16, REQ-X1c-17; INV-6, INV-12, INV-16, INV-18, INV-133, INV-135, INV-137, INV-138, INV-139
- **Spec:** Part X (agentic products); Part III (architecture: the canonical job state machine CT-047, the contracts map); Part XII (cross-cutting: reliability and DR)

## Context

58_X1 walk c cancels a Webset at t ≈ 120 s, with up to 48 calls in flight. **The cancel path closes** (X1c Verdict 1). One cancel crosses twelve contracts, every hop has an owner, and `45_I4` D5 is the mechanism:
- the cancel event commits before the acknowledgement (≤ 1 s p99);
- every later P1 and P3 is fenced;
- in-flight external streams are aborted (≤ 5 s p99);
- late results become unbilled orphans;
- the invoice is the set of steps whose P3 committed before the cancel `seq` (INV-138).

Money is ADR-043. The walk also found wording gaps and missing cases around the state machine. They all sit on CT-047 and its consumers, so they are one state-machine decision (INV-6, INV-138):

- **The container cancel is not an operation (X1-G-49 = OQ-418).** Unstated: its atomicity, races with creates, whether monitors keep firing, and the bound on the acknowledgement.
- **Derived Webset status during `cancelling` (X1-G-50, a facet of CF-146).** B1 makes `cancelling` visible on Batch only. I4 uses it internally for every kind, and I3's status derivation omits it.
- **The fence wording (X1-G-51 = OQ-419).** REQ-I4-03 and DD3 condition P1/P3 on "a non-terminal state", which literally admits a P1 during `cancelling`.
- **Self-hosted decodes are not aborted, and `cancelling` has no bound (X1-G-52 = OQ-420).** CT-016 maps the cancel id only to "drop queued work".
- **KE cursors and live fetches are missing from propagation (X1-G-53 = OQ-421).**
- **Orphan verdicts are paid for again (X1-G-54 = OQ-422).** INV-135's scope is unclear.
- **Enrichment cancel vs delete (X1-G-25 = CF-218).** REQ-I3-01's acceptance makes *cancel* remove results. B1 §4.6 (exact) reserves removal for *delete*.
- **A cancelled `override` leaves mixed membership (X1-G-26 = OQ-406).** INV-133's "current verdict" has no defined criteria set.
- **The 19 Websets event types and the cancel-path payloads are unnamed (X1-G-55 = OQ-423).** This needs a fidelity probe.
- **A DR restore can resurrect a cancelled job (X1-G-56 = OQ-424).** Cross-region PITR has RPO ≤ 5 min (`53_K2` D7).
- **Disconnect semantics per lane (Y9 X-12).**
- **Gateway failover wording (CF-145) and the `cancelling` adapter mapping (CF-146), grouped as Y9 X-16.** H2 says model calls "are not retried; they fall back" (`41_H2` D11). The I4 gateway does in-class failover (`45_I4` D7).

**Items disposed here:** X1-G-25, CF-218, X1-G-26, X1-G-49, X1-G-50, CF-146, X1-G-51, X1-G-52, X1-G-53, X1-G-54, X1-G-55, X1-G-56, Y9-X12, CF-145, Y9-X16.

Evidence class: E5, over E2 (`11_B1` §4.6, D6, D12) and E4 (`45_I4` F1, F6), and over the walk (X1c §3–§5, §8).

## Decision

**1. The container cancel is one operation (X1-G-49).**
- **The fan-out.** `POST /v0/websets/{id}/cancel` is **one team-shard transaction** (every row leads with `team_id`, `45_I4` D13). In that transaction it:
  - appends `cancel_requested{op_id, reason: webset_canceled}` to every non-terminal child: searches, enrichments, imports, and any in-flight Websets-monitor run;
  - moves each child to internal `cancelling`;
  - bumps the container's `state_version`, and only then acknowledges.
- **The race with creates.** A create on the same Webset bumps the same `state_version`, so the two transactions are linearised. A create commits either strictly before the cancel, and is cancelled by it, or after it, and runs.
- **Monitors.** Monitors are schedules on a container resource (`enabled | disabled`), not operations (`11_B1` D12). A Webset cancel cancels an in-flight monitor *run*, but leaves the monitor `enabled`, so its next scheduled run fires. CT-037 states this. Whether Exa does the same is part of the point 9 probe.
- **The bound.** The acknowledgement is ≤ 1 s p99 for up to `maxConcurrent + maxQueued` children (REQ-X1c-06).
- **Already idle.** A cancel on an already-`idle` Webset returns it unchanged. That follows B1 F4's rule for terminal jobs, applied by analogy (X1c V7).

**2. The fence condition (X1-G-51).** Every P1 (intent and reserve) and every P3 (settle, select, post, event) is conditional on all three of:
- `state ∈ {queued, running}`;
- the expected `state_version`;
- the current lease generation.

A `cancel_requested` or `stop_requested` that has been appended therefore fences every later step. **REQ-I4-03 and DD3(2) are amended** from "a non-terminal state" to this condition (REQ-X1c-08).

**3. `cancelling` visibility (CF-146, X1-G-50).** Every kind uses the internal `cancelling` state. The wire mapping is an adapter rule, and `compat` gains no value:

| Surface | Wire at the acknowledgement |
|---|---|
| Batch | `cancelling` (exact) |
| Agent run | `cancelled` ("immediately", exact) |
| Websets search, enrichment, import, monitor run | `canceled` |
| Webset (derived) | A `cancelling` child counts as `canceled` and is excluded from `running` in the derivation, so the container reads `idle` (exact: "the webset becomes `idle`"), with read-your-writes in region (RM-J) |

**4. A bound on `cancelling`, and model-call abort (X1-G-52).**
- **External streams.** The gateway aborts the job's in-flight provider streams through its owner-to-streams index. It calls a provider's explicit cancel endpoint where one exists (`45_I4` DD3(3)).
- **Self-hosted lanes.** CT-016 `generate` must honour the ExecContext cancel id **between decode steps**, not only by dropping queued work. This is a requirement on CT-016's owner (E3), handed to the model-migration cluster.
- **The terminal bound.** At cancel + 5 s, I4 declares every attempt still outstanding `held` (COGS, reconciled on evidence, INV-139). The job goes terminal and frees its `maxConcurrent` slot at **p99 ≤ 6 s** (REQ-X1c-09). **REQ-I4-12 is amended** to add the terminal bound.

**5. Propagation covers KE cursors and live fetches (X1-G-53).** I4 DD3(3)'s list becomes:
- gateway streams (point 4);
- H2 ExecContexts, through the cancel id (`41_H2` D7);
- **C6 live fetches**, through the cancel id. A fetch already in flight may complete and commit its observation (P-OBS). That is harmless for the corpus, and the job is not billed for it;
- **F5 KE cursors**, released through `release(cursor)` on CT-072 at cancel and at terminal. This is a requirement on CT-072's owner (F5), handed to the ke-boundary cluster. Expiry stays the backstop (REQ-X1c-10, REQ-X1-09);
- child jobs (point 1).

**6. Orphan verdicts are promoted, not re-paid (X1-G-54).**
- **What is promoted.** An orphan attempt whose result is a complete verdict record (CT-262) enters the Webset's verdict ledger with `origin = orphan`, provided:
  - it matches on criterion digest, evidence digest, verifier policy version and model-class version (REQ-I3-34);
  - it passes the same citation validation as any verdict (REQ-I3-09).
- **What a promoted verdict is.** It is unbilled. It never creates an item by itself; a later search must select it. It is never counted as billable work.
- **Reuse.** A later `append` or `override` search on the same Webset reuses it like any committed verdict (REQ-I3-11). INV-138 is untouched, because billing still follows commit order.
- **INV-135's scope** becomes "committed verdicts and promoted orphan verdicts" (REQ-X1c-11).

**7. Cancel keeps cells; delete removes them (X1-G-25, CF-218).**
- **Cancelling an enrichment** keeps its completed (and billed) cells and marks unfinished cells `canceled`. A cancelled enrichment cannot be resumed (exact).
- **Deleting an enrichment** cancels any running work and removes all of its results (exact).
- **A Webset cancel** cancels its enrichments, so their completed cells stay (`11_B1` D12: "items found so far stay").
- **REQ-I3-01's acceptance is reworded** to *delete*: "delete one enrichment while a search runs; the search continues and the enrichment's results disappear" (REQ-X1c-13). INV-137 holds for every surviving cell.

**8. `override` switches membership epochs atomically (X1-G-26).** An `override` search runs in two phases:
1. **Re-evaluation.** Existing items, and the previously seen candidates in the ledger, are re-verified against the new criteria. I3 already runs this phase first (`48_I3` §5.2(5)).
   - Verdicts commit to the ledger as they land: they are billable work and reusable.
   - Membership changes (removals as `removed(criteria)`, and admissions of previously seen candidates) are **staged** under membership epoch n + 1.
2. **Epoch switch, then discovery.** At the end of the re-evaluation phase, one transaction commits the staged changes and the criteria-set switch. Only then does discovery of new candidates start, and new items stream under epoch n + 1.

The rule is that the switch is atomic:
- **A cancel before the switch** discards the staged changes. The Webset stays on epoch n, its previous criteria and members.
- **A cancel after the switch** leaves a consistent epoch n + 1.

INV-133 is evaluated against exactly one criteria set: the current epoch's. **REQ-I3-12 is amended** to add the two phases. **REQ-X1c-14's acceptance becomes** "cancel at any point mid-override; every live item satisfies exactly one criteria set, the previous one before the switch and the new one after it".

**9. Cancel-path events: a working default pending a Q-12 probe (X1-G-55).** No note lists Exa's 19 Websets event types. `03_A3` gives only the ends of the range, "from `webset.created` to `webset.export.completed`" (X1c-G-14), and `11_B1` §4.6 gives the count.
- **Compat**, until the probe runs, emits no new event type (INV-18). The state changes at a search cancel, at the terminal transition and at the Webset going `idle` are carried on the already-named `webset.search.updated`, whose payload is the full search resource with its `canceledReason` (ADR-043 table), and on the Webset resource. A delete emits nothing beyond what the named types cover.
- **`extended`** adds thin events: `webset.search.canceled`, `webset.idle` and `webset.deleted`.
- **After the probe** (G2 grant), CT-035 lists Exa's exact names and payloads, and compat emits them (REQ-X1c-17).

**10. A DR restore fails closed (X1-G-56).** A cross-region PITR restore of a job store can lose an acknowledged cancel inside its RPO of ≤ 5 min (`53_K2` D7). So:
- **Every restored non-terminal job comes back held:** not dispatchable, and not resumed.
- **The reconciler** reads two sources of evidence from outside the restored store:
  - the home ledger's envelope state for the job. A settled or released envelope implies a terminal or a cancel;
  - the DR copy of the outbox and webhook log, for terminal or cancel events after the restore point.

  It applies any terminal or cancel it finds.
- **Jobs with no such evidence** end as a **service-side failure**, with no auto-resume:
  - only steps committed before the restore point are billed (INV-138);
  - `costDollars` follows ADR-043's failure row;
  - the `extended` `stopReason` is `restored_after_disaster`.
- **Recovery.** The customer continues through mechanisms that already exist: Agent `previousRunId` continuation (`47_I2` D10), or a new `append` search on the Webset.
- **Order and drill.** K2 D8's rule (load the deny set before any reader opens) runs first. K2's drill catalogue gains "restore with a cancel acknowledged in the last 5 min; no spend after restore" (REQ-X1c-16; frame cluster).

**11. Disconnect semantics per lane (Y9 X-12).** The contract map states one rule per lane:

| Lane | Disconnect or stream close | Billing |
|---|---|---|
| **Job lane** (Agent, Websets, Monitors, Batch, MCP `agent_run`) | Never cancels. Only an explicit cancel does (REQ-B1-25; `45_I4` DD3; `51_J2` D4) | log-ordered (INV-138) |
| **Synchronous lane** (Search, Contents, Answer, Find Similar, and their SSE streams) | Aborts the request through H2's interest-counted cancellation (`41_H2` D7) | per delivered stage (`11_B1` D6(vi)). Answer bills at the `citations` chunk and is unbilled before it (REQ-I1-29). J1's disconnect-before-`citations` abuse alarm applies (DI-366) |
| **MCP request** | Cancels only that request's wait (ADR-042) | none for the wait itself |

**12. Gateway failover wording (CF-145, Y9 X-16).** The HLD v2 text and the H2 and I4 notes are folded into one sentence:

> H2 never retries a model call. The LLM gateway (I4) is the only layer that retries. For an interactive caller, the gateway's at most one in-class failover inside the remaining deadline *is* the fallback that `41_H2` D11 refers to (REQ-I4-23; INV-140).

## Consequences

**Good.**
- One state machine (CT-047), one fence, one terminal bound, and one wire mapping per surface. Every walk-c caveat on INV-12, INV-133, INV-135 and INV-137 is closed.
- A cancel stops all spend, including self-hosted decodes, and frees its slot in ≤ 6 s p99. Open KE cursors stop holding `K_floor` (REQ-X1-09).
- Verifications that were already paid for are never paid for twice, even when they landed after the cancel.
- Membership stays single-valued through a cancelled `override`, and items still stream during discovery.
- A disaster restore cannot silently resume spending on a cancelled job.

**Costs and risks.**
- An `override` delays new items until the re-evaluation phase ends. That takes about (existing items + previously seen candidates) ÷ the search's verification throughput: ≈ 67 s for 100 items at 1.5 candidates/s (`48_I3` §1).
- Jobs with no terminal evidence fail after a DR restore, even if nobody cancelled them. That is deliberate: it is a rare disaster path, and continuation exists.
- Compat event names stay provisional until the probe. `extended` receivers get explicit events now.
- Webset cancel leaves monitors `enabled`. A customer who means "stop everything" must also disable the monitor. The probe checks Exa's behaviour.

**Cross-cluster requirements handed off.**
- CT-016's decode-step abort goes to E3 (model-migration cluster).
- CT-072's `release(cursor)` goes to F5 (ke-boundary cluster).
- The cancel SLIs, the cancel drill and the restore drill go to K2 (frame-capacity-cost cluster; REQ-X1c-15).

## Alternatives considered

- **Fan out per child, outside one transaction.** A create can then race in and run after the acknowledgement.
- **Disable monitors on a Webset cancel.** A configuration change would ride on an operation, against B1 D12's split between containers and jobs.
- **Fence on "non-terminal"** (the current wording). It admits a P1 during `cancelling`.
- **Expose `cancelling` on every surface.** It widens compat enums (INV-18).
- **Let self-hosted decodes run to completion.** A 4,000-token Stage 2 escalation keeps spending after the cancel, and nothing bounds `cancelling`.
- **Narrow INV-135 to committed verdicts.** It is cheaper to state, but walk c's next `append` would re-pay for verifications we already hold.
- **Cancel removes cells** (REQ-I3-01 as written). It contradicts B1 §4.6 (exact) and deletes work the customer was billed for.
- **Stage the whole `override` until completion** (X1c-G-17 option 1). It is atomic, but no item streams until the end.
- **Partial application with disclosure** (X1c-G-17 option 2). It leaves INV-133 multi-valued.
- **Auto-resume after a DR restore.** It can resurrect a cancelled job and spend against the owner's wish (INV-6).
- **Hold restored jobs for owner confirmation.** It needs a new resume operation that compat does not have.

## Revisit trigger

- The Q-12 probe lists Exa's 19 event types or shows its container-cancel behaviour for monitors. Update points 1 and 9.
- `override` re-evaluation on large Websets (≥ 10³ items) pushes the first new item past 5 min p50. Consider concurrent discovery into the staged epoch.
- A K2 restore drill shows evidence sources that can prove the absence of a cancel, which would make auto-resume safe.
- E3 cannot honour the cancel id between decode steps on some serving runtime. Bound `cancelling` by the decode cap for that lane instead.
- A provider's abort is ignored often enough that held COGS ages past the alarm on more than 1% of cancels.

- **Amended by:** ADR-081 (item 2; Q-51): the Q-12 probe of item 9 and the revisit trigger runs only with the reference provider's written permission; ADR-076 item 6's event list rests on the documented Websets event types (S-061, S-1036).
