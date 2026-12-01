# ADR-011: Derivation and propagation control: one binding-state vocabulary, the backpressure law, optional vs required views, cursor-root retention, the substrate DAG and engine count

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-E2-03, REQ-E2-05, REQ-E2-07, REQ-E2-14, REQ-E4-18 (amended), REQ-E4-20, REQ-E4-21, REQ-E4-25, REQ-G3-14 (amended), REQ-G5-22, REQ-A6-13
- **Spec:** Part VI (E2 derivation control, E4 propagation); Part VIII (G5 required views); Part III (INV-2 text)

## Context

Reconciles CF-082, CF-088, CF-089, Y5-X5, Y7-X9, Y5-X13, Y5-X9 and CF-032, and ratifies CF-072, the INV-2 text. Evidence class E5.

- **CF-082: one term, two value sets.**
  - `21_D1`'s IR field `materialization` is per extraction artifact: `ok | empty_legitimate | empty_suspected_client_rendered | unsupported_format | guard_tripped(…) | decode_failed | parse_failed`.
  - `25_E2` D4's binding states are per (row, column): `NOT_REQUIRED, MATERIALISED, VALID_NULL, CARRIED, FAILED_RETRYABLE, FAILED_TERMINAL`.
  - `25_E2` D4 already maps D1's outcomes onto the binding states.
- **CF-088: two adjustment rules.**
  - `26_E3` D10 adjusts C2 admission by ±10% per 5 min.
  - `27_E4` D7 halves admission at sustained RED (×0.5 per 5 min) and adds back +10% of nominal per 5 min. Its stall-tolerance arithmetic (§0) shows ±10% would take 25 min to remove half of discovery, longer than the ≈ 25 min stall the day's p99 absorbs.
- **CF-089 / Y5-X5 / Y7-X9: optional or required vectors.**
  - `14_B3` D6 drops an optional view's old entry immediately.
  - `27_E4` D6 proposes hold-then-degrade with H = 90 s, and states that "GPU pressure is therefore not on the L1i critical path".
  - `39_G5` D3 makes T0's doc-slot vector **required for updates for up to 30 min** (`t0_update_vector_cap_s` = 1,800 s, DI-446). Its reason: a 1 h GPU backlog would remove ≈ 2.1×10⁷ T0 documents (1.06%) from dense retrieval.
  - `37_G3` (OQ-G3-5, REQ-G3-14) and `25_E2` D9 assume optional vectors everywhere.
  - OQ-070's resolution pointer cites a `40_H1` routing input (Y7 §9.3 X-9).
- **Y5-X13: cursor roots vs version retention.** `27_E4` D8 lets cursor roots extend table-version retention up to 72 h, while `24_E1` D9 retains versions for 24 h. The GC delay is unpriced (OQ-153).
- **Y5-X9: the substrate box.** HLD v1 §4.1 draws the substrate as a linear chain, "parse → extract → classify → passages → embed → features" (`Y2` §4.1). `25_E2` D2 specifies a typed DAG.
- **CF-032: how many engines.** The prior design ran several engines (a batch engine, separate enrichment, optional streaming), against HD-2's "one engine for streaming appends and backfills". CF-032 assigns that question to X3.

## Decision

1. **One binding-state vocabulary** (closes CF-082).
   - "Materialisation state" and "binding state" refer **only** to E2's closed set: (pending), `NOT_REQUIRED`, `MATERIALISED`, `VALID_NULL(reason)`, `CARRIED(from, gate)`, `FAILED_RETRYABLE(n, class)`, `FAILED_TERMINAL(class)` (`25_E2` D4; REQ-E2-05).
   - D1's IR field is renamed **`extraction_outcome`**. It is a per-definition outcome enum, stored in the IR and read by D3's eligibility gate and by K2.
   - Each definition maps its outcomes onto binding states at registration (REQ-E2-07). For D1:

| `extraction_outcome` | Binding state |
|---|---|
| `ok` | `MATERIALISED` |
| `empty_legitimate` | `MATERIALISED` (empty IR) |
| `empty_suspected_client_rendered` | `VALID_NULL(client_rendered)`, plus a CT-111 `ContentInsufficiency` signal to C5 |
| `unsupported_format` | `VALID_NULL(unsupported)` |
| `guard_tripped(*)` | `FAILED_RETRYABLE` on an alternate profile, then `FAILED_TERMINAL(exhausted)` after `max_attempts` |
| `decode_failed`, `parse_failed` | `FAILED_TERMINAL` |

   - D3's gate in `23_D3` §6 is unchanged in meaning and now reads `extraction_outcome`.
   - **INV-2 text ratified** (closes CF-072): "`artifact_key = H(definition digest, identities of the immediate input values read, H(declared context))`. An input identity is the value's own artifact key or payload digest, never `obs_id`" (`25_E2` D3; REQ-E2-03).
2. **One backpressure law** (closes CF-088).
   - Pressure levels come from first-attempt age against each stage's budget, with hysteresis, in CT-152 (`27_E4` D7).
   - Controllers act only on admission and deferrable classes. They **decrease multiplicatively**: ×0.5 per 5 min on the targeted admission class while RED is sustained.
   - They **increase additively**: +10% of nominal per 5 min after GREEN has held ≥ 10 min.
   - `26_E3` D10's ±10% per 5 min survives only as the recovery step and as a rate limit on admission *increases*.
   - E3's GPU levels (fresh-embed AMBER 30 s / RED 60 s; fresh-extract 5 / 15 min) and the 5-min sustain for GPU triggers stand. They feed the register through CT-E3-7.
   - Accepted work is never dropped (INV-63). The constants stay PROPOSED, and K2 calibrates them (OQ-154).
3. **Required and optional views per tier** (closes CF-089, Y5-X5 and Y7-X9). One rule combines `39_G5` D3 with `27_E4` D6:
   - **Required in every tier:** lexical (with positions in T0), filter/metadata, doc→obs and the overlays.
   - **Optional, with hold-then-degrade:** P1 admits a version once its required views are complete and either its optional views are complete or H = `hold_window_s` = 90 s has passed since `t_derive_cpu` (REQ-E4-18; H stays PROPOSED, and OQ-148 calibrates it). This applies to:
     - the doc-slot vector on T0 *inserts* and in T1 and T2;
     - the T0 passage slots;
     - features;
     - entity links at K_n.
   - **T0 doc-slot vector on *updates*: required, up to `t0_update_vector_cap_s` = 1,800 s, then optional** (`39_G5` D3). The exception: versions whose `lane_hint = fresh` degrade at H. This keeps the fresh-lane targets (DI-264: L1i[fresh] p50 ≤ 120 s, p99 ≤ 300 s) intact under GPU incidents.
   - **On degrade,** the optional view drops the old version through the deletion bitmap (`14_B3` D6), so INV-11's per-document agreement holds. The stamp (CT-156) records `hold_expired` or `t0_cap_expired`.
   - **Statement for DI-264 and the lane registry:** GPU pressure is on the L1i path only for non-fresh T0 updates, and only up to 30 min, the L1i p99 target. `26_E3` D10's 5-min GPU ladder acts well inside that cap.
   - **Amended text:**
     - REQ-G3-14: "a re-embed whose vector lags drops the old vector at degrade time (H, or the T0 update cap)";
     - REQ-E4-18: adds the T0-update exception;
     - `25_E2` D9: "vector is optional" becomes "optional except T0 updates";
     - `14_B3` D6;
     - OQ-070's resolution pointer: `39_G5` D3 as amended here.
   - The migration-time instance (X1-G-30, CF-220) is ADR-016's.
4. **Cursor-root retention** (closes Y5-X13).
   - Table-version retention stays 24 h by default (`24_E1` D9).
   - A positional consumer may register its position as a retention root up to `cursor_root_cap_h` = 72 h (REQ-E4-25), but only if it is in the **registered long-lag set**:
     - the G5 release coordinator;
     - C1 outlinks intake (ADR-010);
     - resync snapshot handles;
     - K1 eval roots that run on retained releases.
   - Every root has an owner, a K2 age metric and an alarm at 6 h (`27_E4` D8's G5 pager). At the cap, the producer returns `RESYNC_REQUIRED`.
   - E1 and K4 price the extra GC delay (OQ-153) as superseded-fragment bytes per hour × (root age − 24 h), and hand it to ADR-054/055 as a DI delta.
5. **The substrate DAG** (closes Y5-X9). HLD v2 §4.1 and Part VI draw the substrate as the `25_E2` §3 DAG, not a chain:
   - node kinds: row-local, aggregate, streaming aggregate (`selection`, ADR-010), external, emission;
   - stage groups: G-CPU → select → G-EMB → late;
   - emission nodes: FC-1, `docs.outlinks → C1` (ADR-010), and the parse-time robots directive (ADR-049);
   - `selection_refine` after `doc_vec`.
6. **Engine count** (closes CF-032 for system shape; the technology choice stays with X3).
   - There is **one derivation control layer**: registry, planner and commit authority (`25_E2` D1).
   - It has **one planner code path** for streaming and bulk work (REQ-E2-14), over **one** versioned table substrate (HD-2).
   - There is no separate stream-processing engine and no separate enrichment engine. CPU workers, E3's GPU pools and the LLM gateway are executors under the planner, not engines.
   - The KE stack follows the same substrate rules with its own tables and commit authority (HD-1; `25_E2` §3).
   - Whether the executors are one product or several, and which products, is X3's choice under Q-7. The ruling here is the shape constraint X3 must meet.

## Consequences

- **Good.**
  - One state vocabulary across D1, E2, K2 and the glossary. `VALID_NULL` drift and failure-rate alarms mean the same thing everywhere.
  - Overload is shed fast enough to fit the stall tolerance, and recovery cannot oscillate faster than additive increase allows.
  - The head keeps its dense recall through GPU incidents. The fresh lane keeps its SLO.
  - Cursor roots are bounded and owned. Part VI and the HLD v2 drawing match E2's actual DAG.
- **Costs.**
  - Non-fresh T0 updates can be up to 30 min stale during a write-pool outage. That spends the L1i disturbance budget for ≈ 28% of daily index upserts (T0 updates ≈ 5.1×10⁸/day of ≈ 1.79×10⁹/day, `39_G5` D3 and `24_E1` §0).
  - One more stamp state. The `extraction_outcome` rename touches `21_D1` §5, `23_D3` §6 and K2's metric names.
  - Roots past 24 h delay GC by an amount still to be priced (OQ-153).

## Alternatives considered

- **For CF-082:**
  - (a) Rename E2's states instead. They are referenced by every derived column and by INV-53, while D1's enum is local to one definition.
  - (b) Keep both names. The glossary and K2 metrics would stay ambiguous.
- **For CF-088:** symmetric ±10% (`26_E3` D10). It is too slow at RED for the ≈ 25 min stall tolerance (`27_E4` §0, D7).
- **For CF-089:**
  - (a) Vector optional everywhere (B3, E4). The most-queried T0 documents drop out of dense retrieval during GPU backlogs (`39_G5` D3: 1.06% of T0 per hour of backlog).
  - (b) Vector required everywhere. This couples every insert, and T1/T2 freshness, to the GPU backlog (`25_E2` D9 option (c); `39_G5` D3 option (b)).
  - (c) G5 D3 with no fresh exception. The fresh-lane p99 of 300 s would break under any GPU incident longer than H.
- **For cursor roots:**
  - Unbounded roots, which make GC unbounded.
  - No roots, which forces G5 to run an hours-long full doc→obs diff after a 24 h outage (`27_E4` D8 failure mode).
- **For engine count:** a stream engine plus a batch engine, the prior design. That means two code paths with two semantics for one column, the failure HD-2 rejects.

## Revisit trigger

Reopen this decision if any of the following happens:
- the `hold_expired` rate exceeds 1% of entries per hour in a tier (`27_E4` D6 alarm), or `t0_cap_expired` dips occur more than weekly;
- K2's oscillation alarm (> 2 level flips per hour) fires repeatedly under the AIMD constants;
- a measured drain time exceeds the stall tolerance;
- roots older than 24 h occur more than weekly, or their priced GC cost exceeds 1% of the corpus-storage line;
- X3 selects executors that cannot share one planner code path.
