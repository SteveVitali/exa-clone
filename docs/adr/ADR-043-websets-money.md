# ADR-043: Websets money (58_X1 DC-5)

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Amended by:** ADR-076 (Q-44, review-gate amendments)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1c-02, REQ-X1c-05, REQ-X1c-07, REQ-X1c-12, REQ-I3-16, REQ-I3-17, REQ-I4-02 (amended here), REQ-I4-07, REQ-I4-10, REQ-I4-11 (amended here), REQ-J1-08, REQ-J1-14, REQ-J1-15, REQ-J1-16 (amended here); INV-6, INV-8, INV-18, INV-138, INV-146
- **Spec:** Part X (agentic products: Websets); Part XI (platform shell: spend leases, metering, admission classes); Part XII (cross-cutting: cost, reliability under home-region loss)

## Context

58_X1 found that Websets money is the weakest edge of walk c, and grouped it as decision cluster DC-5. The envelope, the leaked-key clamp, the billed unit and the stop reasons on the wire are one ledger story (58_X1 §3.5).

- **The envelope has no size (X1-G-20 = OQ-402; X1c-G-1).**
  - I4 leases "fixed price, or `maxCostDollars`" at create (`45_I4` D4, REQ-I4-02), and Websets have neither on the wire.
  - I3 leases "the team's available balance up to a PROPOSED per-search ceiling", with no value given (`48_I3` D9).
  - The key's `budgetCents` (`11_B1` D6 §5) is not part of the minimum.
  - Leasing the whole balance into one search starves the team's sibling searches and its synchronous traffic, which share one balance (`50_J1` D6).
  - A ceiling stop has no honest wire reason: `out_of_credits` would mislead (INV-8).
  - CT-271's "envelope lease against J1's ledger" has no J1-side API (Y10 X-11).
- **The billed unit over-counts (X1-G-24 = CF-217; X1c-G-13).**
  - I3 D9 bills "each H2 execution the search ran". At 0.2 executions/s and 1.5 candidates/s, that is ≈ 7.5 candidates per billed search.
  - I3's own reading of Exa's usage is ≈ 85–150 candidates per billed search (`48_I3` F1, F3).
  - Walk c's cancelled work therefore bills ≈ $0.115 of searches, against ≈ $0.006–0.010 at Exa's ratio. The hard example bills ≈ $4.00 against ≈ $0.36 (X1c §6).
  - `55_K4` DD5 prices executions as COGS only, and never reconciles the billed unit.
- **Stop causes have no wire mapping (X1-G-23 = OQ-405; X1c-G-7).**
  - The compat `canceledReason` is the closed enum `webset_deleted | webset_canceled | out_of_credits` (exact).
  - It has no value for a search-only cancel, a service-side failure, `credential_revoked` or a ceiling stop.
  - B1 bills a cancel's accrued usage but not a service-side failure (`11_B1` D6(iv)), so a customer who sees `canceled` cannot tell whether they were billed.
  - INV-18 forbids widening the enum. Whether `canceledReason` may be absent needs a fidelity probe.
- **The cancel can be throttled (X1-G-48 = OQ-417; X1c-G-4).** No note says which J1 class admits a Websets cancel. J1 has both `websets` (Exa's 20 QPS) and `jobs-control` (`50_J1` D3). A client creating at its limit could be refused the cancel that would stop its spend.
- **Spend leases under home loss (CF-195, OQ-370).**
  - J1's ledger lives only in the home region.
  - K2 needs serving to continue for at least `T_promote` (4 h, `53_K2`).
  - Beyond the lease horizon, the behaviour is unspecified: shed, or serve on the last-known balance with a bounded overdraft.

**Items disposed here:** X1-G-20 (alias OQ-402), X1-G-24 and CF-217 (aliases of one issue), X1-G-23 (alias OQ-405), X1-G-48 (alias OQ-417), CF-195, OQ-370.

Evidence class: E5, over E2 (`11_B1` §4.6, D6, D12; `48_I3` F1; `55_K4` F2) and the walk arithmetic (X1c §6).

## Decision

**1. The envelope: min(ceiling, key budget remaining, team available), leased in rolling chunks (X1-G-20).**

- **The three terms:**
  - **ceiling** = min(`extended` `budget.maxCostDollars`, `websets_search_ceiling_usd`). The second term is a K4 cost-ceiling row (CT-375).
    - K4 sizes it from the billed price of a hard search at point 2's unit, per 100 of `count`, times a margin. The anchor is Exa's 6,000-candidate example, which bills ≈ $0.835 (`55_K4` F2, DD5).
    - The value is a price placeholder for ADR-055.
    - Enrichment, import and Websets-monitor-run jobs get their own ceiling rows under the same rule.
  - **key budget remaining** = the creating key's `budgetCents`, minus committed, reserved and leased spend in the period (`50_J1` D6). Under `exposed`, the clamp allowance replaces this term (ADR-040).
  - **team available** = credits (or the overage allowance), minus committed, reserved and leased spend.
- **Rolling chunks.**
  - A Websets job holds **at most one outstanding chunk**.
  - Chunk size = min(envelope remaining, max(60 s × the job's spend rate over its last 60 s, $0.05)). For the first chunk, the planner's rate estimate stands in for the observed rate.
  - The chunk is renewed when less than 25% of it remains. It is settled at terminal and at least every 60 s (REQ-I4-11 unchanged).
  - Every chunk is a J1 `SpendLease` with `scope = job`, recorded in the ledger before use (INV-146).
- **Each renewal re-reads all three terms.** A sibling search, synchronous traffic, a budget change or an `exposed` clamp therefore takes effect within one chunk, which is at most about 60 s of the job's spend.
- **Exhaustion.** A step's reservation may not fit the remaining chunk and the renewal may be refused. The job then stops starting work, settles, and stops with the cause of the binding term (point 3): `ceiling_reached`, `key_budget_exceeded`, `out_of_credits` or `key_exposed_clamp`.
- **REQ amendments.**
  - **REQ-I4-02 and I4 D4** read "fixed price, `maxCostDollars`, or, for Websets kinds, the rule of ADR-043".
  - **REQ-I4-11** adds "in rolling chunks".
  - The J1-side lease operation gets its own contract row (cluster file §6).

**2. One billed unit (X1-G-24, CF-217).**
- **The unit.** `websets.search` = **one discovery sub-query the planner issues against a route**: a web-route query or a KE enumeration query.
  - It is counted once, when its first execution commits.
  - Re-pins, continuation pages, Stage 2 evidence executions and retries are COGS and never billed.
- **The metering line** is `websets.search{route}` on CT-043. The event id is the job-step formula of ADR-045.
- **Acceptance.** K4 replays Exa's two documented usage examples. The billed searches must come to ≈ 3 for the 454-candidate, 100-item example, and ≈ 71 for the 6,000-candidate, 19-item example (REQ-X1c-12).
- `websets.compute_unit` and contact units are unchanged (`48_I3` D9).

**3. One stop-cause table on the wire (X1-G-23).** This table is data. Serialisers and lifecycle tests are generated from it, and it is registered on CT-033 and CT-047. Compat never gains an enum value (INV-18). `extended` `stopReason` is an open enum (`x-<P>-enum-open`).

| Internal cause | Compat search status | Compat `canceledReason` | Billing (`11_B1` D6) | `extended` `stopReason` |
|---|---|---|---|---|
| target reached | `completed` | — | accrued | `target_reached` |
| frontier exhausted | `completed` | — | accrued | `frontier_exhausted` |
| low yield | `completed` | — | accrued | `low_yield` |
| per-search ceiling | `completed` (`count` is a target, not a guarantee; exact) | — | accrued (a budget stop) | `ceiling_reached` |
| team credits exhausted | `canceled` | `out_of_credits` (exact, REQ-I3-17) | accrued | `out_of_credits` |
| key budget exhausted | `canceled` | `out_of_credits` (nearest exact value: the spender can no longer pay) | accrued | `key_budget_exceeded` |
| `exposed` clamp exhausted (ADR-040) | `canceled` | `out_of_credits` | accrued | `key_exposed_clamp` |
| Webset cancel | `canceled` | `webset_canceled` | accrued before the cancel `seq` (INV-138) | `webset_canceled` |
| search-only cancel | `canceled` | `webset_canceled` (working default; see below) | accrued before the cancel `seq` | `search_canceled` |
| Webset delete | `canceled` | `webset_deleted` | accrued before the cancel `seq` | `webset_deleted` |
| credential revoked (ADR-040) | `canceled` | absent if the pinned schema allows it, otherwise `webset_canceled` | accrued before the stop (an owner action) | `credential_revoked` |
| service-side failure | `canceled` | absent if the pinned schema allows it, otherwise `webset_canceled` | **not billed**: the remaining billable posts are voided and `costDollars` = 0 (`11_B1` D6(iv)) | `failed{code}` |

- **The open fidelity question** (a Q-12 probe, G2): whether Exa omits `canceledReason`, or sends a fourth value, on a search-only cancel and on a failure.
- **Until the probe runs:**
  - the build validates each row against the pinned schema;
  - where the field is optional, it is omitted for failures and revocations;
  - a user-initiated search-only cancel uses `webset_canceled`, because both are customer cancels.
- **Billing is visible either way.** For pay-as-you-go teams, `costDollars` (exact) shows whether a stop was billed.

**4. The cancel admission class (X1-G-48).**
- **Which operations.** Cancel, stop and delete on every job surface are admitted in J1's **`jobs-control`** class. That covers Agent runs, Webset containers, Websets searches and enrichments, Websets monitors, Search Monitors and Batches.
- **Never with creates.** None of these operations shares the `websets` or `agent-start` cells.
- **The cells.** `jobs-control` has its own key ∧ team GCRA cells, which create traffic cannot exhaust. The PROPOSED rate equals the surface's create rate, for example 20 QPS for Websets, in a separate cell. Polling GETs stay free.
- **Shedding.** The S2 overload gate sheds `jobs-control` last, after `lite`, because a cancel reduces load (ADR-041). It is still subject to the network abuse cell.
- **Fidelity.** This is a compatible relaxation: Exa's 20 QPS still bounds creates.

**5. Spend leases under home-region loss (CF-195, OQ-370).** A region enters **`HOME_OUTAGE` mode** when its lease broker has been unable to reach the home ledger for longer than one lease's validity (30 s) plus one grace lease (`50_J1` D1, D6). In that mode:

- **The allowance.** Per billing account, the region grants new spend leases and job chunks from a **regional outage allowance**:
  - outage allowance = min(B, S), where:
    - **B** is the broker's last cached available balance;
    - **S** is the account's p95 hourly spend over a trailing 7 days × `T_promote` (4 h, `53_K2` D10).
  - The allowance is apportioned across regions by J1's quota split (`50_J1` D3).
  - For an account with overage enabled, the balance term drops out, and the allowance is S alone.
- **Recording.** Every outage lease is recorded before use in a durable **regional outage journal**. The home ledger replays it idempotently, by lease id, on recovery or at promotion.
  - **INV-146 is amended** to: "every lease is ledger-recorded before use; in `HOME_OUTAGE` mode, in the regional outage journal that the home ledger replays".
- **Exhausting the allowance** returns `402` only if the cached balance is ≤ 0 and overage is off. Otherwise it returns `503`, because a dependency failure is not the customer's lack of credit (`50_J1` D6; **REQ-J1-16 amended** to name the mode).
- **Jobs.**
  - Running jobs renew their chunks from the outage allowance.
  - Job **creates** are admitted against the allowance too. This amends I4 D4's "503 at create when home is unreachable", which would stop every new Agent and Websets job for up to `T_promote`.
  - Only amounts and ids cross regions (data minimisation; ADR-074).
- **The bound.** Overdraft per account ≤ Σ regional outage allowances. Spend beyond a prepaid balance becomes a negative balance on replay, which is the overage mechanism. During the outage, `GET /credits` reports a stale `generated_at` (an exact field).
- **Hand-off.** K2's drill catalogue gains "home-region loss during a Websets run", with this bound as the pass criterion (frame cluster).

## Consequences

**Good.**
- One rule sizes every Websets envelope. Two hard searches and the team's synchronous traffic share a balance without any of them being refused while credits remain (REQ-X1c-02).
- The `exposed` clamp reaches running jobs within one chunk (ADR-040). INV-6 and INV-146 hold on walk c's money edges.
- The billed unit replays Exa's documented ratios. Walk c's invoice falls from ≈ $0.115 to Exa's order of a cent, and the hard example from ≈ $4.00 to ≈ $0.36 of searches.
- Every stop cause has a compat rendering that validates, an honest `extended` reason, and a billing rule a pay-as-you-go customer can see in `costDollars`.
- A cancel is never throttled behind the creates it is trying to stop.
- A home-region outage of up to `T_promote` neither stops paid work nor lets an account overspend without bound.

**Costs and risks.**
- Chunk renewal is about one ledger lease per job per ~45–60 s. At ≈ 10³ active searches per region, that is about 20 leases/s. The broker already handles gateway leases at a larger rate (`50_J1` D6).
- The ceiling value is a placeholder until ADR-055. A ceiling that is too low turns hard searches into `completed` searches with few items. `extended` discloses `ceiling_reached`, but compat shows only `completed`.
- `out_of_credits` covers three budget causes in compat. Customers who need to tell them apart use `extended`.
- In `HOME_OUTAGE` mode a prepaid account can go negative by at most its outage allowance. That is accepted, and recovered through the overage mechanism.

**Hand-offs.**
- ADR-055 sets `websets_search_ceiling_usd` and the other ceiling rows.
- ADR-054 takes the billed-unit rate change on the B2 Websets line.
- ADR-066 takes the reservation-state vocabulary on CT-271 (X1-G-40).
- The consolidator numbers the J1 envelope-lease contract row.

## Alternatives considered

- **Lease the team's whole available balance** (I3 D9 as written). It starves sibling searches and synchronous traffic, and a leaked key could pre-lease the account.
- **One fixed envelope per search, leased at create.** Neither a budget change nor an `exposed` clamp could act until terminal.
- **Reserve every step in the home ledger** (I4 D4 option (a)). That is ≈ 1,500 cross-region writes/s for second-region jobs, and a stall whenever home is unreachable.
- **Bill per H2 execution** (I3 D9). It over-bills by 10–20× against Exa's documented examples.
- **Bill per match** (Exa's legacy plans). It puts the yield risk on us, and on hard queries the cost per match is unbounded (`48_I3` D9).
- **Widen the compat `canceledReason` enum.** It violates INV-18.
- **Map a ceiling stop to `out_of_credits`.** It misleads the customer when credits remain (INV-8).
- **Admit the cancel in the `websets` cell.** A 429 can then fall on the operation that stops the spend.
- **Shed all billable traffic beyond the lease horizon.** It fails K2's `T_promote` requirement.
- **An unbounded last-known-balance overdraft.** It breaks INV-146.

## Revisit trigger

- The Q-12 probe shows that Exa omits `canceledReason`, or emits another value, on a search-only cancel or a failure. Update point 3's rows; no structural change.
- K4's replay of the two documented examples misses ±25% on billed searches. Redefine the unit's counting rule.
- A delta round (Q-20) finds that Exa changed its Websets pricing units.
- The chunk-renewal rate exceeds 10% of the lease broker's capacity, or a measured overdraft in a `HOME_OUTAGE` drill exceeds the allowance.
- More than 5% of hard searches stop with `ceiling_reached` while their preview `cost_bounds` fitted under the ceiling.

- **Amended by:** ADR-081 (item 2; Q-51): the Q-12 probe of item 3 and the revisit trigger runs only with the reference provider's written permission; ADR-076 item 6's `canceledReason: null` rests on the documented `WebsetSearch` schema (S-1037).
