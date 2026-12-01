# 58_X1c — Walkthrough (c): one Websets job with cancellation

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X1 (walkthrough c: "one Websets job with cancellation")
**Researched:** 2026-11-30 (`date -u` at writing: 2026-11-30T05:20:11Z)
**Author:** claude-opus-5-5 (X1 walkthrough worker, common brief v3)
**Depends on notes:** `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, §4.3, §5.2, §5.3), `Y9_agentic.md` (§4–§7, §9), `Y10_platform-shell.md` (§9.3), `Y11_cross-cutting.md` (K4 roll-ups); `11_B1` (F4, F6, §4.6, D6, D12), `14_B3` (D5 RM-J, D12, REQ-B3-25), `45_I4` (§0.3, §1, §3–§5, DD1–DD3, D3–D13, §9, REQs), `48_I3` (§0–§5, D8–D15, §9–§11, REQs), `41_H2` (CT-H2-1, DD2, D7, D10), `26_E3` (CT-016 and its ExecContext consumption), `33_F5` (§7.8, D10, N17, `K_floor`), `20_C6` (verdict items 6–8), `50_J1` (D1, D3, D5, D6, data model), `51_J2` (D1, FD-2, REQ-J2-04), `53_K2` (SLO table, D7, D8, home-region loss), `54_K3` (D5, D9), `55_K4` (DD5, CT-K4-4); registers (conflicts, contracts, invariants, open questions, risks); ledger §Q (Q-7, Q-37, Q-38, Q-39, Q-41).
**Confidence overall:** medium-high that the walk is complete: every hop maps to a named contract, and the cancel mechanism (log-first, fenced, propagated, log-ordered billing) is specified end to end by `45_I4` and consistent with `11_B1` and `14_B3`. Medium on the Websets-specific edges: the envelope size, the wire mapping of stop causes, container-level cancel and the fate of partial work (enrichments, `override`) are under-specified or contradictory (§8). Every number is the notes' (E5 over the B2 worksheet unless marked E2); the arithmetic in §6 is this walk's and labelled as such.

**Evidence class of this note:** E5 (composition over program notes). Where a hop rests on a wire behaviour that `11_B1` marks *exact*, the underlying class is E2 (Exa's documented contract, read by B1/A3). No external source was read for this walk (design composition; no web research, per the task).

---

## Verdict

1. **The cancel path closes.** One cancel crosses twelve contracts (CT-033 → CT-287 → CT-047 → CT-270 / CT-221 / CT-016 → CT-273 / CT-271 → CT-277 → CT-043 → CT-274 / CT-060) and every hop has an owner. The mechanism is `45_I4` D5: the cancel event commits before the acknowledgement (≤ 1 s p99), every later P1/P3 is fenced, the gateway aborts the job's in-flight streams (≤ 5 s p99), late results become unbilled orphans, and the invoice is the set of steps whose P3 committed before the cancel `seq` (INV-138). This is the end-to-end check of INV-6's clause "charged to a durable owner that can stop it".
2. **What survives the cancel is product-visible and correct:** items found so far stay (`11_B1` D12, exact), with their `webset.item.created` events (`48_I3` D10). `unclear` candidates and committed verdicts stay in the Webset's ledger for reuse (INV-135). The deny set and the identity reconciler keep acting on surviving items (INV-4, INV-134).
3. **No blocker was found.** Nineteen new items are logged (§8): **7 major, 12 minor**. Twenty-one rows of registered, ruled or synthesis-raised items are cited instead of re-logged (§9).
4. **The money edges are the weakest part.** The Websets envelope has no defined size (X1c-G-1). Q-39(b)'s "spend clamped at once" does not yet reach a running job's pre-leased envelope (X1c-G-2). The billable `websets.search` unit, as I3 defines it, bills roughly 10–20× more searches per candidate than Exa's own examples (X1c-G-13).
5. **The wire edges come next.** Websets' `canceledReason` enum has no value for a search-only cancel, a service-side failure or a revoked credential, while B1 bills those cases differently (X1c-G-7). REQ-I3-01's acceptance test makes enrichment *cancel* delete results, which B1 reserves for *delete* (X1c-G-16). A cancelled `override` search can leave a Webset whose live items were verified against two different criteria sets, and INV-133 does not say which is current (X1c-G-17).
6. **Propagation has two holes, both minor.** Self-hosted model lanes drop only *queued* work on cancel (CT-016), so the 5 s abort bound holds only for external streams, and nothing bounds `cancelling` (X1c-G-9). Open KE cursors are never released, only expired (X1c-G-10).
7. **One posture gap sits on the run path, not the cancel path, and it is major.** Stage 2's job-originated live fetches use the user-fetch identity, but no note says which robots rule applies to a URL the customer did not name. Q-39(a)'s principle implies the subpage rule (the user-token group, otherwise `*`) (X1c-G-3).
8. **The rulings were applied:** Q-38 (HLD v1 frame: the I4 runtime per region, never in serving frontends), Q-39(a) at the Stage 2 live fetch, Q-39(b) at key state, Q-39(c) at the web route, Q-39(d) at the KE route (no effect: `product` is not a Websets entity type), Q-41(c) for costs (worksheet-based figures first, K4's beside), Q-41(f) for region loss (working defaults stand). Q-7: no technology is named. Q-37: no local paths.

---

## 0. Frame, scenario and assumptions

### 0.1 Frame and rulings applied

- **HLD v1 (Q-38).** Websets are durable jobs in the I4 runtime (per region; never in serving frontends) behind a compat façade (`Y2` §5.3; `48_I3` D1; HD-7). The agentic layer "owns no index" and reaches retrieval only through H2's internal entry point at JOB criticality (`45_I4` D6; INV-141).
- **Ownership on this path (Q-38 C5 and the component register).** I3 owns the Websets semantics and kind ledgers. I4 owns the job store, the step protocol, budgets, cancellation, the event relay, webhooks and the LLM gateway. J1 owns admission, keys' hot path, metering and the credit ledger. J2 owns tenancy and key revalidation per job step. H2 owns retrieval execution. F5 owns KE cursors. F3 owns Resolve. E3 owns the shared model-serving plane (CT-016). K3 owns robots precedence and secret custody. K4 owns prices. K2 owns SLIs and drills (`48_I3` §0.1 "Out of scope (owners)"; `45_I4` §0.1).
- **Q-39 applied.** (a) Robots: never more permissive than `*`; a user-named URL obeys only a user-token group; subpages obey `*` (`54_K3` D5). (b) Leaked data-plane key: `exposed` clamps spend to `min(plan floor, $5/day)` at once, revoked at 1 h (`54_K3` D9). (c) T2 dense index-recall floor 0.90 under K1 per-slice release gates. (d) `product` entities are out of the design-point KE hot set.
- **Q-41 applied.** (c) Costs lead with the worksheet-based figures (`48_I3` §1) and show K4's reconciled values beside them (`55_K4` DD5). (f) The W3 working defaults (region-loss posture among them) stand for X2. This walk uses them as given.

### 0.2 The scenario

| Parameter | Value | Why this value |
|---|---|---|
| Tenant | a non-ZDR Growth team in the US home region, pay-as-you-go (so `costDollars` is returned) | Websets are refused under ZDR (`403 FEATURE_DISABLED`, exact; OQ-284) |
| Tier | C0 Websets core plus C1 webhooks | exercises delivery (`11_B1` §4.6 fidelity/tier) |
| Request | `POST /v0/websets` with `search{query, count: 100, criteria[3]}`, one `text` enrichment, `externalId`, and an `Idempotency-Key` header | a typical company list; three criteria; count is a target, not a guarantee (exact) |
| Entity type | `company` (KE routes primary, web route secondary) | `48_I3` §5.2(2) |
| Acceptance rate | p = 0.1 | I3's design mean (`websets_accept_rate`, `48_I3` §1) |
| Cancel | `POST /v0/websets/{id}/cancel` at t ≈ 120 s, a Webset-level cancel ("stops all operations; the webset becomes `idle`", exact) | the most general cancel. The search-only cancel, out-of-credits, delete and revoked-key cases are variants (§5) |

### 0.3 Working assumptions (where the notes are silent; each is also logged in §8)

- **A-1.** The Webset container row, the search job and the enrichment job are created in **one** team-shard transaction. All rows lead with `team_id`, and the job store is sharded by `team_id` (`45_I4` D13; `48_I3` §4), so this is possible. No note says it is done (X1c-G-5).
- **A-2.** The search's envelope is `min(team available balance, a per-search ceiling)` as in `48_I3` D9. The ceiling's value is unspecified (X1c-G-1).
- **A-3.** A Webset cancel appends `cancel_requested` to every non-terminal child job in one transaction before the acknowledgement (X1c-G-5). The compat search shows `canceled` with `canceledReason: webset_canceled`, and the Webset shows `idle`, at the acknowledgement (X1c-G-6; CF-146).
- **A-4.** The billable `websets.search` unit is "each H2 execution the search ran" (`48_I3` D9), as written. §6 shows why this is contested (X1c-G-13).

---

## 1. The walk on one page

```mermaid
sequenceDiagram
  autonumber
  participant C as Client
  participant J as J1 gateway
  participant A as Websets adapter
  participant S as I4 job store, team shard
  participant L as J1 credit ledger, home region
  participant W as Job worker and controller
  participant G as LLM gateway
  participant M as Model lanes, E3 or provider
  participant H as H2 entry point at JOB
  participant K as F5 KE cursor
  participant R as Event relay and webhooks
  C->>J: POST websets, search and enrichment, Idempotency-Key
  J->>A: AdmissionContext CT-287, team, key, region
  A->>S: create txn, idempotency, maxConcurrent, job rows
  S->>L: lease envelope, amounts and ids only
  L-->>S: lease id
  S-->>C: 201, Webset id first, search running
  S->>W: ready queue, worker claims lease gen g
  W->>G: plan step CT-270 with reservation id
  G-->>W: collection spec CT-260, persisted before use
  par discover
    W->>H: web_hybrid sub-queries CT-272, own read set per call
    W->>K: ke_scan pages at a pinned K
  and verify
    W->>G: S1 and S2 verifications, up to 32 in flight
    G->>M: dispatch, provider SDK retries off
  end
  W->>S: P3 item plus webset.item.created in one txn
  S->>R: outbox to events and webhooks
  Note over C,R: t about 120 s, about 170 candidates, about 17 items, about 48 calls in flight
  C->>J: POST websets id cancel
  J->>A: AdmissionContext
  A->>S: append cancel_requested per child, internal cancelling
  S-->>C: 200 within 1 s p99, Webset idle, search canceled
  S->>W: state version moved, P1 and P3 now refused
  W->>G: abort streams owned by the job
  G->>M: abort, provider cancel where offered
  W->>H: cancel id, root cancellation cascades
  M-->>G: late result, or nothing
  G-->>W: outcome ok, failed_definite or uncertain
  W->>S: P3 rejected, orphan stored, COGS settled or held
  W->>S: append cancelled, void reservations, free the slot
  S->>L: settle envelope, billable before the cancel seq
  S->>R: terminal events, webhooks at least once
  R-->>C: webhook, retries for up to about 21 h
```

Log-ordered billing at the cancel (`45_I4` DD1, DD3; INV-138, INV-139):

```mermaid
flowchart LR
  X["an attempt of step k finishes"] --> Q{"did P3 of step k commit before the cancel seq?"}
  Q -- "yes" --> B["billable units posted once, COGS settled at actual"]
  Q -- "no" --> O["orphan attempt stored by content address, never billed"]
  O --> U{"outcome known?"}
  U -- "ok or failed_definite" --> SET["COGS settled, at most the reservation"]
  U -- "uncertain" --> HLD["COGS held until the provider response or the usage report"]
```

---

## 2. Phase A — create and run (t = 0 → 120 s)

Each hop lists the component and its owning note, the contract crossed, the identifiers carried, the invariants upheld, the numbers, the most likely failure, and the gaps and register items.

### A1 — Client → J1 gateway (t ≈ 0; `50_J1`, `51_J2`)

- **Contract:** CT-033 Websets API (compat profile); CT-045 `Idempotency-Key`; CT-042 request identity; CT-287 `AdmissionContext` out; CT-293 key directory (hashes only, monotone epoch) in.
- **Identifiers:** `x-request-id` (assigned at ingress, REQ-B1-07); `keyPublicId`, `teamId`, `region`, compliance flags, `deadline`, `spendLeaseId` (CT-287 fields, `50_J1` §3); `externalId` (≤ 300 chars, exact) and the idempotency key, passed through.
- **Invariants:** INV-10 (the job is pinned to the team's region); INV-8 (refusals are typed); INV-J2-a (one TenantContext bound at ingress, `51_J2` D1).
- **Numbers:** admission S0–S8 ≤ 10 ms p50 for non-lite classes (`50_J1` D1). The `websets` class is 20 QPS per team (exact, `11_B1` §4.6), as a two-level GCRA cell (key ∧ team) after a network cell (`50_J1` D3). There are 18 Websets mutations/s at the design point (`48_I3` §1). Concurrency is **not** counted here: I4's create transaction counts it (`50_J1` D5).
- **Most likely failure:** a ZDR team gets `403 FEATURE_DISABLED` before metering (exact). Otherwise a 429 from the team cell with `Retry-After`. Under Q-39(b), a key in `exposed` is admitted with its spend clamped. What that clamp means for a job created now is X1c-G-2.
- **Gaps / registered:** OQ-284 (Websets refused under ZDR while J2 defaults residency teams to ZDR). X1c-G-2.

### A2 — Websets adapter → I4 create transaction (t ≤ 1 s; `45_I4` §5.2(1), D4; `48_I3` §5.2(1))

- **Contract:** CT-047 canonical job model (internal `accepted`, wire `created`); CT-271 budget ledger API plus an envelope lease against J1's credit ledger; CT-274 (the `created` event in the outbox).
- **Identifiers:** `webset_id` (plus `externalId`); the search `job_id`; `enrichment_id` (a job); `lease{holder, gen}` (empty until claimed); `envelope{lease_id, reserved, finish_reserve}`; `price_version` and `controller_version` pinned at admission; the idempotency entry `(team, route, key) → (body_hash, job_id, response)`, kept 24 h (`45_I4` §4).
- **Invariants:** INV-19 (the id is returned before any work, REQ-I4-02); INV-16 (one job per idempotency key, in the same transaction); INV-6 (budget reserved at admission); INV-10.
- **Numbers:** create p99 ≤ 1 s (PROPOSED, `53_K2` SLO table). The job store runs ≈ 3,030 transactions/s mean, 6,060 at `job_peak_factor` 2 (`45_I4` §1). The idempotency store is 1.95 GB per 24 h. Over `maxConcurrent`, the job waits as `pending` up to `maxQueued`. Beyond that, `429 CONCURRENCY_LIMIT_REACHED` (`48_I3` §5.2(1)).
- **Most likely failure:** a client retry after a timeout. The same key with the same body replays the response. A different body is a 409, and a duplicate `externalId` is a 409 (exact). Second most likely: the home region is unreachable when the envelope is leased. The create fails with 503, not 402 (`45_I4` D4), and running jobs continue inside their envelopes.
- **Gaps / registered:** **X1c-G-1** (no envelope size for Websets). `45_I4` §5.2 leases "fixed price, or `maxCostDollars`", and Websets have neither. Y10 X-11 (J1 defines no envelope-lease API for CT-271). CF-195 / OQ-370 (J1's ledger is home-only, and behaviour beyond the lease horizon is unspecified). Assumption A-1 (one transaction for the container and its children) feeds X1c-G-5.

### A3 — Worker claim and plan (t ≈ 1–5 s; `45_I4` D1, D2; `48_I3` §5.2(2), REQ-I3-02)

- **Contract:** CT-047 lease `(holder, gen)`. CT-270 LLM gateway call (`model_class` planner, `owner{tenant, job_id, step_id, attempt}`, `reservation_id`, `criticality`, `deadline_remaining_ms`). CT-273 step record. CT-260 collection spec (immutable, persisted before use).
- **Identifiers:** `step_id`, deterministic from the ledger position (for example `plan/1`). `attempt` n. `spec_digest`. Criteria `c_id` and `text_digest`, plus compiled KE predicate fragments with a coverage figure. Five to twenty web sub-queries.
- **Invariants:** INV-142 (controller determinism); INV-2 (one selected output per step key; nondeterministic outputs persisted before use, DI-084); INV-16; INV-140 (no silent model substitution).
- **Numbers:** queue → dispatch p95 ≤ 2 s at JOB criticality (`45_I4` §0.3). Mean gateway call ≈ 3 s (`llm_call_duration_s`). Controller records ≤ 4 KB, with payloads by reference (REQ-I4-05).
- **Most likely failure:** the worker dies mid-call. The lease expires, a new generation resumes within lease TTL + 5 s, the decide function proposes the same step ids, attempt n+1 gets its own COGS reservation, and the billable reservation is unchanged (`45_I4` §5.3; drill 1).
- **Gaps / registered:** none new.

### A4 — Discover (t ≈ 5–120 s; `48_I3` D2, D3; `45_I4` §5.5, D6; `41_H2` D10; `33_F5` D10; `31_F3`)

- **Contracts:**
  - CT-272 tool-call envelope → CT-221 ExecContext at H2's internal entry point (JOB criticality, cost owner `{tenant, job_id, step}`, cancel id);
  - CT-065 read-set token, returned and recorded on the step;
  - CT-072 KE enumeration cursor (pinned K);
  - CT-187 entity-link rows; CT-185 Resolve (read-only, never mints);
  - CT-261 candidate record;
  - CT-071 deny set at candidate admission.
- **Identifiers:** a read-set token per call `{region, R, K, C, E_min, M}`. The cursor token (MAC'd: plan fingerprint, K or `(base_id, base_cut)`, last `(sort key, entity_id)`, `frozen_list_id?`, tenant, region, `expires_at`). `candidate_key` (entity id, or canonical URL + type). Metering key `H(jobId, stepId, unit)`.
- **Invariants:** INV-11 (each tool call binds its own read set); INV-4 (removal applied at admission and at hydration); INV-5 (tokens recorded); INV-14 (cursor stability); INV-15 (open world); INV-141 (no job work inside interactive executors).
- **Numbers:**
  - 0.2 H2 executions/s per active search. That is 200/s across 1,000 active searches, inside the job floor of 0.05 × 10,439 = 522 exec/s at peak (`45_I4` §1).
  - Per-call deadline 5 s for `auto` (`45_I4` §5.5). In-flight tool calls are capped at 16 per job, and at ≤ 10% of the job partition per tenant (REQ-I4-16).
  - Resolve ≈ 1,050 calls/s against F3's 2×10³/s mean budget (`48_I3` §1).
  - KE cursors: timestamp pin ≤ 1 h, base pin ≤ 7 days, ranked lists frozen at ≤ 10⁴ ids with a 15 min idle TTL (`33_F5` §7.8).
- **Rulings at this hop:**
  - Q-39(c): the web route's T2 dense tier runs at index-recall floor 0.90 under K1's per-slice gates. A Websets recall estimate (CT-266) therefore never claims more than the route union saw (INV-22).
  - Q-39(d): `company` and `person` KE scans stay in the hot set. `product` is not a Websets entity type (`11_B1` §4.6: person, company, article, research_paper, custom), so the ruling does not touch this path.
- **Most likely failure:** a KE base promotion mid-scan returns `CURSOR_VERSION_EXPIRED`. The job checkpoints, re-pins and deduplicates on entity id (REQ-I3-06; `33_F5` F5-F5). Second: H2 returns `OVERLOADED_*` at the JOB floor, and the job backs off without touching interactive floors (INV-141).
- **Gaps / registered:** none new on the run path. The cancel-time consequence of open cursors is X1c-G-10.

### A5 — Verify (t ≈ 5–120 s; `48_I3` D4–D6, D15; `45_I4` §5.3, §5.6, D7, D8; `44_H5` CT-242; `26_E3` CT-016; `20_C6`)

- **Contracts:** CT-242 ContextPack (server-resolved cite ids); CT-270 → CT-275 (model-class routing within a K1-gated equivalence set) → CT-016 (self-hosted lane) or an external provider; CT-271 `reserve` (billable for the logical step, COGS per attempt); CT-273; CT-262 verdict record; CT-277 COGS attribution; and, in Stage 2, CT-221 → C6 live fetch (user-fetch identity, HD-11).
- **Identifiers:** `(job_id, step_id, attempt)`, `reservation_id`, `price_version`; verdict reuse key `(criterion_digest, evidence_digest, verifier_policy@v)`; cite ids; `model_class@v`; read-set tokens.
- **Invariants:** INV-15 (Stage 0 never turns unknown into `no`, REQ-I3-08); INV-135 (no repeated paid verification for an unchanged key); INV-6 (upper-bound reservations, so N parallel steps cannot overspend, REQ-I4-07); INV-139 (holds resolve only on evidence); INV-140; INV-141 (interactive quota ≥ 0.70 at contention).
- **Numbers:**
  - Throughput: 1.5 candidates/s per search, ≤ 32 verifications in flight, 1.26 LLM calls/s per search (`48_I3` §1, D15).
  - Tokens: the PROPOSED cascade spends ≈ 906 tokens per candidate (Stage 0 passes 0.6; a 600-token screen; 2,000 tokens for 0.35; escalation at 4,000 tokens for 0.15 of those).
  - Stage 1 thresholds: precision ≥ 0.95 for `yes` and ≥ 0.98 for `no`, per slice.
  - COGS per candidate: ≈ $1.5×10⁻⁴ (`48_I3`; Y9 §6.6). K4 beside it: $1.85×10⁻⁴ (self-hosted small lane plus external M class, `55_K4` DD5; Q-41(c)).
  - Stage 1 runs on the self-hosted job lane (CF-144 resolved (proposed) by `55_K4` D3/D6).
- **Q-39(a) at the Stage 2 live fetch:** the URL is chosen by the controller from search results, so the customer did not name it. Under `54_K3` D5 and `20_C6`, only a user-named URL bypasses generic robots groups, and subpages obey the user-token group, otherwise `*`. No note says which rule a job-originated URL follows (**X1c-G-3**). This walk assumes the subpage rule, the only reading that is never more permissive than `*`.
- **Most likely failure:** a provider 429 storm at the interactive peak. Jobs back off, interactive traffic keeps ≥ 0.70, and the gateway fails over in class (`45_I4` drill 3). An attempt with an unknown outcome is held, not retried blind (REQ-I4-09).
- **Gaps / registered:** Y9 X-1 (I4's 16 in-flight cap per job covers tool **and** LLM calls; I3 runs 32 verifications plus 16 tool calls). Y9 X-2 / CF-149 (three things called "verify"). Y9 X-5 (two verdict vocabularies for the shared collection engine). CF-145 (gateway failover wording). CF-151 ("attempt" homonym). CF-201 / OQ-280 (large-verifier price). RK-175 (COGS vs retail on hard queries). **X1c-G-3.**

### A6 — Accept, stream and deliver (first item p50 ≤ 30 s; `48_I3` D3, D10; `45_I4` §5.7, D11)

- **Contracts:** CT-263 item → `webset_item`; CT-274 event relay (logged events with gap-free `seq`); CT-035 Websets events and webhooks; CT-060 webhook policy.
- **Identifiers:** `item_id`, `item_seq` (strictly increasing per Webset; the tail cursor key), `entity_key`, and `entityId` in `extended`. Event `id` derived from `(jobId, seq)`, which is the receivers' dedup key.
- **Invariants:** INV-133 (all-`yes` with ≥ 1 validated reference); INV-134 (≤ 1 live item per effective entity key); INV-16 (the item and its event in one outbox transaction, REQ-I3-20); INV-14; INV-18 (no new compat event types); INV-4 (filtered at read and at send).
- **Numbers:** first `webset.item.created` p50 ≤ 30 s for a 10-item broad Webset (`48_I3` §0.3). `webset.search.updated` is logged and coalesced to ≤ 1 per 30 s per search (CF-142, resolved). Region-wide: ≈ 450 item events/s and ≈ 33 updates/s. Polling ≈ 560 GET/s (Websets every 5 s). Webhooks: 10 s timeout; retries at 1 min, 5 min, 30 min, 2 h, 6 h and 12 h (7 attempts, ≈ 21 h); ≤ 8 deliveries in flight per endpoint (`45_I4` D11).
- **Most likely failure:** the receiver is down. Delivery backs off, attempts are listable, and after the last attempt a dead-letter record is written. Other tenants are unaffected (shuffle-sharded dispatch queues). A duplicate delivery is deduplicated on the event id (`48_I3` drill 9).
- **Gaps / registered:** CF-142 (resolved).

### A7 — Enrich (`48_I3` D7)

- **Contract:** CT-264 enrichment cell. The enrichment job tails items by `item_seq`, answers KE-first, then extracts with typed, cited, validated values, and emits `webset.item.enriched`.
- **Identifiers:** `(item_id, enrichment_id)`, `definition_digest`, evidence versions, units `{compute, searches, contacts}`.
- **Invariants:** INV-137 (valid for its format, cites a supporting passage); INV-135; contacts billed only when validated (REQ-I3-14).
- **Most likely failure:** a poison item makes extraction fail repeatedly. After max attempts the step is `failed_definite`, the item is marked, and the job continues (`45_I4` drill 12).

**State at the cancel (t ≈ 120 s; this walk's arithmetic, §6).** About 170 candidates have been evaluated and ≈ 17 items accepted (p = 0.1). About 23 H2 executions have run. Up to 32 verification calls and up to 16 tool calls are in flight (Y9 X-1). Some enrichment cells are in flight.

---

## 3. Phase B — the cancel (t ≈ 120 s → 125 s)

### B1 — Client → J1 → adapter: `POST /v0/websets/{id}/cancel` (`50_J1` D3; `11_B1` §4.6)

- **Contract:** CT-033 (the cancel operation, exact: "stops all operations; the webset becomes `idle`"); CT-287.
- **Identifiers:** `webset_id` (or `externalId`: exact for GET, extended to every Webset path); `x-request-id`; the team from the key.
- **Invariants:** INV-6 (the owner can stop the work); INV-J2-a.
- **Numbers:** ≤ 10 ms p50 admission.
- **Most likely failure:** the cancel is throttled. No note maps the Websets cancel to J1's `jobs-control` class rather than `websets`. Exa's 20 QPS covers `/websets/*`, so a client creating at its 20 QPS limit can get a 429 on the cancel that would stop its spend (**X1c-G-4**).
- **Gaps:** **X1c-G-4.**

### B2 — I4 cancel transaction and acknowledgement (≤ 1 s p99; `45_I4` DD3(1), D5, REQ-I4-12; `11_B1` D12; `14_B3` D5, D12)

- **Contract:** CT-047. Every non-terminal child (the search job, the enrichment job) gets `cancel_requested` and the internal state `cancelling`, in the state-change transaction. The response is the Webset: wire `idle`, search `canceled` with `canceledReason: webset_canceled`, enrichment `canceled` (assumption A-3).
- **Identifiers:** the cancel event's `(job_id, seq)` per child. **This `seq` is the billing cut** (INV-138). The `state_version` bump is the fence token for later commits (`14_B3` D12, fencing table: "job steps — job lease generation + job state version").
- **Invariants:** INV-12 (fenced, forward-only); INV-16 (the state change and its event commit atomically); INV-138; terminal states absorbing (B1 D12). RM-J read-your-writes: the client's next GET sees the cancel in-region (`14_B3` D5).
- **Numbers:** acknowledgement ≤ 1 s p99; RPO 0 in region (synchronous zone replicas, `45_I4` D13).
- **Most likely failure:** a shard primary fails over during the cancel. The cancel is recorded as an event before it is acknowledged, so an acknowledged cancel survives the zone failover, and workers check the log at every step boundary (`11_B1` D12 failure mode; `45_I4` drill 10). An ambiguous outcome is resolved by `op_id` lookup, not a blind retry (INV-12).
- **Gaps / registered:**
  - **X1c-G-5:** the container cancel's fan-out, atomicity and ack bound; races with concurrent creates; whether the Webset's monitors keep firing.
  - **X1c-G-6:** the derived Webset status while a child is `cancelling`. Extends CF-146.
  - **X1c-G-7:** the wire mapping of stop causes (`canceledReason`).
  - CF-146 (`cancelling` visible on Batch only; adapter mapping).

### B3 — Fence (immediately; `45_I4` DD3(2), §5.3, REQ-I4-03; `14_B3` D12)

- **Mechanism:** every P1 (intent + reserve) and every P3 (settle + select + post + event) is conditional on the lease generation and the job's state version. The controller's next decide call sees the cancel and proposes no steps. Queued step intents for the job are not dispatched.
- **Invariants:** INV-12, INV-138, INV-142.
- **Numbers:** zero dispatches after the cancel event (`45_I4` §0.3, NFR "Cancel").
- **Most likely failure:** a zombie worker holding a superseded generation tries to commit. The commit is rejected and the result stored as an orphan (REQ-I4-14).
- **Gaps:** **X1c-G-8.** REQ-I4-03 and DD3 condition P1/P3 on "a non-terminal state", and `cancelling` is non-terminal. Read literally, the fence admits P1 during `cancelling`.

### B4 — Propagate (≤ 5 s p99; `45_I4` DD3(3), D5; `41_H2` D7, DD2; `26_E3`; `33_F5`; `20_C6`)

| Target | Mechanism in the notes | Bound | Most likely failure |
|---|---|---|---|
| External LLM streams | the gateway's owner → in-flight-streams index aborts the job's streams, and a provider's explicit cancel endpoint is called where one exists (`45_I4` DD3(3)) | ≤ 5 s p99 (REQ-I4-12) | the provider ignores the abort and bills the full generation. The attempt is held and reconciled as COGS, never billed (`45_I4` D5) |
| Self-hosted lanes (Stage 1 on E3) | CT-016 consumes the ExecContext cancel id as "drop queued work" (`26_E3` §2). No abort of a running `generate` is specified | none specified | a decode in progress runs to completion. Short for Stage 1 (≈ 600-token screens), up to a 4,000-token escalation for Stage 2 (**X1c-G-9**) |
| H2 executions | the ExecContext cancel id; root cancellation cascades with remote cancels to shards, models and the KE; aborted memo entries are evicted; a work-after-cancel counter runs (`41_H2` D7) | the per-call deadline (5 s for `auto`) bounds it anyway | a callee ignores cancel. A work-after-cancel alarm fires per backend (`41_H2` D7 failure mode) |
| F5 KE cursors | none. Cursors expire (timestamp pin ≤ 1 h; frozen lists after a 15 min idle TTL) | expiry only | a cancelled search's cursors keep counting against the tenant's cursor admission and hold `K_floor` (**X1c-G-10**) |
| C6 live fetches | not in DD3's list. The ExecContext carries a cancel id to C6 (CT-221 consumers) | not stated | an in-flight fetch completes and commits its observation (P-OBS, `20_C6` item 6). That is harmless for the corpus, and the job is not billed (**X1c-G-10**) |
| F3 Resolve | read-only calls; not cancelled | ms-scale | none material |
| Child jobs | "Child jobs (Websets searches under a Webset) receive cancel events" (`45_I4` DD3(3)) | the B2 transaction under A-3 | see X1c-G-5 |

- **Invariants:** INV-6 ("work nobody wants stops being spent", `45_I4` DD3); INV-141.
- **Numbers:** region-wide, ≈ 6,800 gateway streams are in flight at the mean (`45_I4` §1). This job holds ≤ 48 (32 LLM + 16 tool calls, Y9 X-1). I4's drill 6 sizes the test at 30.
- **Gaps / registered:** **X1c-G-9, X1c-G-10.** Y9 X-1.

### B5 — Settle the in-flight attempts (t ≈ 120–125 s, holds up to ≈ 5 min; `45_I4` §5.3, DD1, DD3(4))

- **Contract:** CT-271 (`settle ≤ reserved`, `void(proof_not_sent)`, `hold`, `reconcile(pool, minute)`); CT-273 (attempt outcome `ok | failed_definite | uncertain | orphan`); CT-277 COGS attribution.
- **Mechanism:** a late result arrives. Its P3 is rejected for state, the result blob is kept by content address as an orphan attempt, its COGS settles, and nothing is billed. An uncertain attempt keeps its COGS reservation `held` until the provider response or the per-(pool key, minute) usage report reconciles it (≈ 5 min, `45_I4` DD1). Holds never auto-release.
- **Invariants:** INV-138, INV-139, INV-6, INV-2 (first-committed-wins per step key).
- **Most likely failure:** the provider's usage report never lands. The held dollars age into an alarm, never into a release, and a manual reconciliation path exists (`45_I4` D3 failure mode).
- **Gaps:**
  - **X1c-G-11:** orphan verdicts are not reusable. A later `append` search pays again for verifications we already hold.
  - **X1c-G-12:** "held" means different things in J1's and I4's reservation vocabularies across CT-271.

### B6 — Terminal, envelope settlement and metering (t ≈ 125 s; `45_I4` §5.2(5), DD3(5); `48_I3` D9; `50_J1` D6; `11_B1` D6)

- **Contracts:** CT-047 terminal (`cancelled`; wire `canceled`); CT-271 envelope settle against J1's ledger (amounts and ids only cross regions); CT-043 metering events (`websets.compute_unit`, `websets.search`, contact units), `eventId = H(source, jobId, stage, seq)` (J1 refinement), deduplicated at the billing boundary; CT-274 terminal events; CT-060.
- **Mechanism:**
  1. Append the terminal event for each child.
  2. Void the unused billable reservations, including those of in-flight steps. Release the finish reserve.
  3. Settle the envelope: billable = units posted by steps whose P3 committed before the cancel `seq`.
  4. Decrement the `maxConcurrent` count.
  5. Write the terminal events and webhooks through the outbox.

  Usage "accrued before cancellation" is billed (exact, B1 D6(iv)). `costDollars` is returned for pay-as-you-go teams.
- **Identifiers:** `envelope.lease_id`; metering keys `H(jobId, stepId, unit)`; `price_version` (pinned at admission, so a mid-run K4 repricing settles under the old version, `55_K4` FM-1).
- **Invariants:** INV-6, INV-138, INV-16 (a re-dispatched step never meters twice, REQ-I4-15), INV-10.
- **Numbers:** the envelope settles at terminal and at least every 60 s while running (REQ-I4-11). `GET /credits` is ≤ 60 s stale (extended, `50_J1` D6). J1 reconciles hourly, and REQ-I4-11's acceptance is the reconciliation equality.
- **Most likely failure:** the home region is unreachable at settlement. The job is regional, so the terminal transition completes locally, and the envelope settlement waits. How long, and what is served on the last-known balance meanwhile, is CF-195 / OQ-370 (open).
- **Gaps / registered:**
  - **X1c-G-13:** the billable `websets.search` unit over-counts against Exa's examples.
  - **X1c-G-14:** the cancel-path event names are unspecified.
  - **X1c-G-9:** no bound on `cancelling` before the slot frees.
  - **X1c-G-19:** I4 and J1 define the metering event id for a job step differently.
  - CF-195 / OQ-370.

### B7 — Delivery and observation (seconds → ≈ 21 h; `45_I4` D11; `53_K2`)

- **Contracts:** CT-035 and CT-060 (signed per attempt, `<P>-Event-Id` stable across attempts, SSRF re-check per attempt, no redirects); `/v0/events` (team-wide merged view ordered by `(createdAt, id)`, 60 days, exact).
- **Invariants:** INV-16 (at-least-once delivery, idempotent receivers); INV-14. Ordering is not guaranteed: an `item.enriched` from the enrichment job and the search's terminal event come from different jobs' `seq` spaces, so receivers order by `createdAt` (B1 D12).
- **Observation:** I4 defines the cancel metrics (work-after-cancel tokens, abort latency, `45_I4` drill 6), and H2 defines a work-after-cancel counter. K2's SLO table carries job create p99 ≤ 1 s and no cancel SLI (**X1c-G-15**).
- **Most likely failure:** the receiver is down for hours. Retries run for ≈ 21 h, then a dead-letter record. The client can always pull `/v0/events`.
- **Gaps:** **X1c-G-15.**

---

## 4. Phase C — after the cancel

### C1 — What persists, and what keeps acting on it (`11_B1` D12; `48_I3` §4, §5.2, DD3, D6; `45_I4` REQ-I4-31)

- **Items stay** (≈ 17): listable oldest-first by `item_seq` and tailable (B1 D11). Readers apply the current deny set at read and at send (INV-4; REQ-I3-31). The identity reconciler keeps tailing CT-184 for entity ids referenced by live items, and applies corrections as CT-265 within ≤ 1 h. In compat a superseded item answers `404 ITEM_SUPERSEDED` (INV-134; CF-143, resolved).
- **The verdict ledger stays.** Committed verdicts, and `unclear` candidates kept for re-verification, are compacted to columnar storage "when the search ends" (`48_I3` §4). A later search on the same Webset reuses verdicts whose (criterion digest, evidence digest, policy) match, so it makes no new verification calls for unchanged candidates (REQ-I3-11; INV-135). Orphans are excluded (X1c-G-11).
- **The Webset is `idle`, not terminal.** A new search may be created later. Containers are not jobs (`11_B1` D12).
- **Enrichment cells:** it is not settled whether completed cells of the cancelled enrichment stay. B1 says *delete* removes results and a cancelled enrichment cannot be resumed. REQ-I3-01's acceptance test says *cancel* removes them (**X1c-G-16**).
- **`override`, the default behaviour:** had this been a second search on an existing Webset, it would re-evaluate existing items first and mark failures `removed(criteria)` (`48_I3` §5.2(5); REQ-I3-12). Cancelled midway, some live items have been verified under the new criteria and others only under the old ones. INV-133 does not say which set is current (**X1c-G-17**).

### C2 — Retention, reconciliation and disaster recovery (`45_I4` D13; `53_K2` D7, D8)

- **Retention:** events 60 days after terminal, step blobs 30 days, then references and read-set tokens only (INV-5). COGS is reconciled hourly with ≥ 99.9% attributed (REQ-I4-26). K4's COGS roll-up (CT-374) keys rows by attempt ids, in the same log order (`55_K4` DD5 invariant).
- **Disaster recovery:** the job store has RPO 0 in region but cross-region PITR at RPO ≤ 5 min (`53_K2` D7; CF-194, consistent: PITR is DR, not failover). A cancel acknowledged inside that window is lost on a DR restore. K2 D8 loads the deny set before any reader opens, but says nothing about restored non-terminal jobs (**X1c-G-18**).

---

## 5. Variants

| # | Variant | What changes | Contracts and rules | Gap / registered |
|---|---|---|---|---|
| V1 | **Search-only cancel** (`POST /v0/websets/{id}/searches/{sid}/cancel`) | Only the search job is fenced. The enrichment keeps tailing the existing items and completes. The Webset stays `running` until the enrichment ends | CT-047; REQ-I3-01 (siblings continue) | **X1c-G-7**: `canceledReason` has no value for a user search cancel (the enum is `webset_deleted \| webset_canceled \| out_of_credits`, exact) |
| V2 | **Out of credits** | `reserve` returns `INSUFFICIENT`. The job stops starting work, settles, and ends `canceled` / `out_of_credits` with items kept (`48_I3` D9, REQ-I3-17; exact). Log-ordered billing holds | CT-271; `45_I4` drill 2 (64 parallel steps race for the last $1) | **X1c-G-1**: reaching the per-search ceiling while the team still has credits has no honest wire value. OQ-283 (`webset.paused` for a billing hold is UNKNOWN) |
| V3 | **Webset delete** | Exact: cancel, then delete. The search ends `canceled` / `webset_deleted`. Item and event deletion follows. Event retention for a deleted Webset is unstated | CT-033 | X1c-G-14 (event names) |
| V4 | **The creating key is revoked or marked `exposed` mid-run** | `revoked`: J2's per-step revalidation fails the next step, and the job stops with the extended stop reason `credential_revoked`, reservations settled (`51_J2` D1, FD-2, REQ-J2-04). `exposed`, under Q-39(b), should clamp spend "at once" | CT-052 (`active → exposed → revoked → deleted`, Q-39(b)); CT-293; CT-271 | **X1c-G-2** (the clamp vs a pre-leased envelope). **X1c-G-7** (compat wire for `credential_revoked`). CF-156 (revocation bound ≤ 10 s vs 60 s). CF-158 (resolved by Q-39(b)) |
| V5 | **Home region unreachable** during the run or the cancel | The cancel is local to the job's region and completes. Envelope settlement waits. EU-pinned jobs keep running in a home loss (`53_K2` home-region loss, step 2) | INV-10; `45_I4` D4 | CF-195 / OQ-370 (Q-41(f) working default stands) |
| V6 | **Client disconnects or stops polling** | Nothing is cancelled. A disconnect never cancels a durable job (REQ-B1-25; `45_I4` DD3) | CT-274 | Y9 X-12 (state the disconnect rule per lane in the contract map) |
| V7 | **Cancel on an already-`idle` Webset** | Assumed to return the Webset unchanged, by analogy with B1 F4 ("cancelling or stopping a finished job returns it unchanged", verified for Agent; Batch differs) | CT-033 | assumption only (Websets' own behaviour is not recorded in B1 F4) |
| V8 | **The worker crashes between the acknowledgement and the terminal transition** | A new lease generation runs decide, which sees `cancel_requested` and completes steps B5–B6 idempotently. Metering keys prevent double posts | INV-16, INV-142 | none |
| V9 | **The search was spawned by a Websets monitor `search` run** | The monitor run is a separate CT-047 job (REQ-I3-01). Whether a Webset cancel cancels the run, and whether the monitor's next cron fires a new search, is unstated. A cancelled Search Monitor run commits no window (REQ-B3-25), but that rule is for Search Monitors | CT-037; CT-076 | **X1c-G-5** |

---

## 6. Numbers at the moment of cancel (this walk's arithmetic, E5 over the notes' rates)

| Quantity | Value | Derivation | Source of the rates |
|---|---|---|---|
| Candidates evaluated by t ≈ 120 s | ≈ 170 | 1.5 candidates/s × ≈ 115 s of verification (after a ≈ 5 s plan) | `48_I3` §1 (`websets_candidates_per_s_each` = 1.5) |
| Items | ≈ 17 | 170 × p = 0.1 | `websets_accept_rate` = 0.1 |
| H2 executions | ≈ 23 | 0.2/s × ≈ 115 s | `websets_searches_per_s_each` = 0.2 |
| LLM COGS for the committed work | ≈ $0.026 (I3), ≈ $0.031 (K4) | 170 × $1.5×10⁻⁴; 170 × $1.85×10⁻⁴ | `48_I3` / Y9 §6.6; `55_K4` DD5 (Q-41(c): worksheet-based first, K4 beside) |
| Billed `websets.search` units, as I3 D9 defines them | ≈ 23 × $0.005 ≈ **$0.115** | one billable search per H2 execution | `48_I3` D9; price from `55_K4` F2 ($5 per 10³ searches) |
| The same work at Exa's documented ratio | ≈ 1–2 searches ≈ **$0.006–0.010** | 170 ÷ (85–150 candidates per billed search) | `48_I3` §1 / F1 (0.9 ACU + 3 searches for 454 candidates; 4.8 ACU + 71 for 6,000) |
| Billed compute at Exa's ratio (illustration only) | ≈ 0.14–0.34 units ≈ $0.014–0.034 | 170 × (0.0008–0.002 ACU per candidate) × $0.10 | ACU stand-in $0.10 billed (OQ-280, partly answered by `55_K4`) |
| Calls in flight at the cancel (voided billable reservations; COGS settled or held) | ≤ 48 | 32 verifications + 16 tool calls | `48_I3` D15; REQ-I4-16; Y9 X-1 |
| Spend after the cancel | ≤ 5 s p99 of in-flight decode on external streams; unbounded by contract on self-hosted decodes (X1c-G-9) | the abort bound | REQ-I4-12 |

**What the table shows.**
1. With the search unit as I3 defines it, the search line (≈ $0.115) dominates the invoice for the cancelled work, ≈ 10–20× Exa's ratio. At the hard example (6,000 candidates → ≈ 800 executions) it would bill ≈ $4.00 of searches against Exa's 71 × $0.005 ≈ $0.36 (**X1c-G-13**).
2. COGS for the cancelled work is a few cents. The compute line is thin or negative at the PROPOSED cascade, which is RK-175 (hard searches cost $1.51 / $1.72 at K4 against $0.835 retail; I3's own estimate is ≈ $0.90).

---

## 7. Invariants across the walk

| Invariant | Where it is upheld on this walk | Status on this walk |
|---|---|---|
| INV-2 (idempotent derivation) | first-committed-wins per step key; orphans never selected (B5) | holds |
| INV-4 (removal dominates) | candidate admission, item read, webhook send, after the cancel (A4, A6, C1) | holds |
| INV-5 (lineage) | read-set tokens on every step; COGS per attempt (A4, B5) | holds |
| INV-6 (budget ownership) | reserve before dispatch; the cancel stops spend; log-ordered settlement (A5, B2–B6) | holds **except** the envelope size (X1c-G-1) and the `exposed` clamp on running jobs (X1c-G-2) |
| INV-8 (fail loud) | typed refusals; recall names its method | at risk where a stop cause has no wire value (X1c-G-7) |
| INV-10 (region) | job pinned to the team's region; envelope crosses as amounts and ids only (A2, B6) | holds |
| INV-11 (one read set per call) | each H2 call binds its own (A4) | holds |
| INV-12 (fenced publication) | the state version fences P1/P3 (B3) | holds in mechanism; wording gap (X1c-G-8) |
| INV-14 (stable continuation) | cursor re-pin; event replay ids; item tail cursor (A4, A6) | holds |
| INV-15 (open world) | Stage 0; `unclear` kept (A5, C1) | holds |
| INV-16 (exactly-once effects) | idempotency key at create; metering keys; outbox; webhook event ids (A2, A6, B6) | holds in I4; the metering id is defined twice (X1c-G-19) |
| INV-18 (wire compatibility) | no new compat event types or enum values (A6, B6) | at risk: mapping new stop causes into a closed enum (X1c-G-7, X1c-G-14) |
| INV-19 (run id first) | A2 | holds |
| INV-133 (item only if all criteria `yes`) | the cascade and citation validation (A5, A6) | ambiguous after a cancelled `override` (X1c-G-17) |
| INV-134 (one live item per entity key) | keys and the reconciler, through and after the cancel (A6, C1) | holds |
| INV-135 (no repeated paid verification) | the verdict ledger (A5, C1) | holds for committed verdicts; orphans re-paid (X1c-G-11) |
| INV-137 (valid, cited enrichments) | A7 | holds; the fate of cells after a cancel is contested (X1c-G-16) |
| INV-138 (log-ordered billing) | the cancel `seq` is the cut (B2, B6) | holds |
| INV-139 (holds resolve only on evidence) | B5 | holds |
| INV-140 (no silent model substitution) | in-class failover only (A5) | holds |
| INV-141 (job isolation) | JOB criticality; interactive ≥ 0.70 (A4, A5) | holds |
| INV-142 (controller determinism) | A3, V8 | holds |

---

## 8. Gap log (new items)

Severity scale: **blocker** (the walk cannot complete), **major** (wrong money, wrong wire behaviour or a posture violation would likely be built), **minor** (wording, naming, efficiency or a rare path). Items are numbered in walk order. "Owner" is the proposed resolving row, with the content owner in parentheses. The plane notes are frozen, so each lands as an X2 reconciliation or ADR.

| Id | Hop | Kind | Severity | Item | Contracts and notes involved | Proposed resolution | Owner |
|---|---|---|---|---|---|---|---|
| **X1c-G-1** | A2, V2 | gap | **major** | **The Websets envelope has no size.** I3 D9 leases "the team's available balance up to a PROPOSED per-search ceiling" with no value. I4's create transaction and D4 lease "fixed price, or `maxCostDollars`", and Websets have neither on the wire. The enrichment and import jobs' envelopes are unspecified. The key's `budgetCents` (B1 D6 §5) is not in the minimum. Leasing the whole available balance into one search starves the team's other searches and its synchronous traffic, which share one balance (J1 D6). Reaching the ceiling while credits remain has no honest wire reason: `out_of_credits` would mislead (INV-8) | CT-271, CT-047, CT-287, CT-372, CT-375; `48_I3` D9; `45_I4` §5.2, D4, REQ-I4-02, REQ-I4-11; `50_J1` D6; `11_B1` D6 §5; relates to Y10 X-11 | envelope = min(per-search ceiling, key budget remaining, team available), leased in rolling chunks (≤ 60 s of the job's spend rate) rather than as a lump. K4 sizes the ceiling from the hard-search COGS on the PROPOSED cascade (≈ $1.5–1.7, `55_K4` DD5) times a margin. The ceiling stop maps per X1c-G-7 | X2 (I3, J1; K4 prices) |
| **X1c-G-2** | A1, V4 | gap | **major** | **Q-39(b)'s clamp does not reach a running job.** `exposed` must clamp spend to `min(plan floor, $5/day)` at once. J2 revalidates the key at every job step but specifies only the `revoked` outcome (`credential_revoked`). A job whose envelope was leased before the key became `exposed` keeps spending to that envelope. A leaked key can start `maxConcurrent` searches, each leasing up to the ceiling of X1c-G-1 | CT-052, CT-293, CT-271; Q-39(b); `54_K3` D9; `51_J2` D1, FD-2, REQ-J2-04; `45_I4` D4; `48_I3` D9 | per-step revalidation reads the key state. On `exposed`, the job's remaining envelope is capped at the clamp's remaining daily allowance (shared with synchronous spend) at the next step or the next 60 s re-lease, whichever is first. On `revoked`, the job stops with log-ordered billing | X2 (J1, J2, I4; applying Q-39(b)) |
| **X1c-G-3** | A5 | gap | **major** | **Robots rule for job-originated live fetches.** Stage 2 "targeted evidence (H2/C6)" fetches URLs the controller chose, through C6's user-fetch identity (`45_I4` §5.5). Under Q-39(a) and `20_C6`, only a *user-named* URL bypasses generic robots groups, and subpages obey the user-token group, otherwise `*`. No note says which rule a job-chosen URL follows. Treating it as user-named would let a job fetch thousands of `*`-disallowed URLs "in an automatic fashion", which C6 F3 says the user identity is not for | CT-221, CT-272; `48_I3` §5.1 (S2), D4; `45_I4` §5.5; `20_C6` items 7–8, F3; `54_K3` D5 (INV-K3-g); `47_I2` D9 (URL provenance) | job-originated URLs follow the subpage rule (the user-token group if present, else `*`), never more permissive than `*`. A URL is user-named only if it is in the customer's request (I2's URL-provenance rule). K3 confirms under Q-39(a)'s principle (low-stakes q-candidate) | X2 (K3, C6, I4) |
| **X1c-G-4** | B1 | ambiguity | minor | **Which J1 rate class admits a Websets cancel.** J1 D3 has both `websets` (Exa's `/websets/*` 20 QPS) and `jobs-control`. No note maps the Webset, search or enrichment cancel. If the cancel shares the `websets` cell, a client at its create limit gets a 429 on the cancel that would stop its spend | CT-033, CT-044; `50_J1` D3, F1; `11_B1` §4.6; INV-6 | cancel, stop and delete are admitted in `jobs-control`, which creates cannot exhaust (a compatible relaxation: Exa's 20 QPS still bounds creates) | X2 (J1) |
| **X1c-G-5** | B2, V9 | gap | minor | **Container-level cancel is not specified as an operation.** B1: "cancel (stops all operations; the webset becomes `idle`)". I4 DD3: "child jobs … receive cancel events". Unstated: (a) whether all non-terminal children (searches, enrichments, imports, a Websets monitor's in-flight run) are cancelled in one team-shard transaction before the acknowledgement; (b) a search or enrichment create racing the cancel; (c) whether the Webset's monitors keep firing and start new searches after a cancel; (d) the ack bound for N children | CT-033, CT-037, CT-047; `11_B1` §4.6, D12; `45_I4` DD3, D13; `48_I3` D1, §4, REQ-I3-01 | one shard transaction appends `cancel_requested{op_id, reason}` to every non-terminal child, and a create commits either before it (and is cancelled) or after it (and runs). Monitors are schedules, not operations, so they keep firing unless disabled. State that explicitly on CT-037 | X2 (I3, I4) |
| **X1c-G-6** | B2 | ambiguity | minor | **Derived Webset status during `cancelling`.** I3 §4 derives `running` if any child is running, …, else `idle`, and omits the internal `cancelling`. B1 promises "the webset becomes `idle`" at the cancel. I4 DD3 promises an immediate `cancelled` only for Agent. Extends CF-146 to containers | CT-047, CT-033; `48_I3` §4; `11_B1` D12 wire table; `45_I4` DD3(1); CF-146 | the adapter maps an internal `cancelling` child to wire `canceled` and excludes it from `running` in the derivation, so the acknowledgement reads `idle` (RM-J read-your-writes) | X2 (I3; with CF-146) |
| **X1c-G-7** | B2, B6, V1, V4 | ambiguity | **major** | **The wire mapping of Websets stop causes.** The compat `canceledReason` enum is `webset_deleted \| webset_canceled \| out_of_credits` (exact). I3's internal set has a single `canceled` for both Webset-level and search-level cancels, plus `failed`. J2 adds `credential_revoked`, and X1c-G-1 adds a ceiling stop. B1's wire table maps a failed Webset search to `canceled` "with `canceledReason`" while no reason fits. B1 D6(iv) bills a cancel's accrued usage but not a service-side failure, so the customer sees `canceled` either way and cannot tell whether they were billed. INV-18 forbids widening a closed enum in compat | CT-033, CT-047, CT-043; `11_B1` §4.6, D6(iv), D12; `48_I3` §4, §5.2(7), D8; `51_J2` FD-2; INV-8, INV-18 | one table-driven mapping per internal cause, with an extended `stopReason`/`failReason`. Settle by a fidelity probe whether compat may omit `canceledReason` on a search-only cancel. A service-side failure is `canceled` with `costDollars` = 0 and an extended reason | X2 (I3, B1) |
| **X1c-G-8** | B3 | ambiguity | minor | **The fence's condition.** CT-047 makes `cancelling` an internal non-terminal state. REQ-I4-03 and DD3(2) condition P1/P3 on "a non-terminal state", which literally admits a P1 during `cancelling`. REQ-I4-12 ("no step dispatches after it") and B3 D12 (fence on the job state version) mean the stricter rule | CT-047, CT-271, CT-273; `45_I4` DD3, §5.3, REQ-I4-03, REQ-I4-12; `14_B3` D12; INV-12, INV-138 | condition P1/P3 on `state ∈ {queued, running}` and the expected `state_version`, so no `cancel_requested` or `stop_requested` has been appended | X2 (I4) |
| **X1c-G-9** | B4, B6 | gap | minor | **Abort on self-hosted lanes, and a bound on `cancelling`.** CT-016 maps the ExecContext cancel id only to "drop queued work". A running `generate` call (Stage 1 or a self-hosted Stage 2) is not aborted, so I4's "in-flight provider calls aborted ≤ 5 s p99" holds only for external streams. No note bounds how long a job stays `cancelling` before outstanding attempts are declared held and the job goes terminal, freeing its `maxConcurrent` slot | CT-016, CT-221, CT-270; `26_E3` §2; `45_I4` §0.3 NFR "Cancel", DD3(4), REQ-I4-12; `48_I3` D15; `55_K4` D3 (Stage 1 is self-hosted) | CT-016 `generate` honours the cancel id between decode steps. I4 declares outstanding attempts held at cancel + 5 s and goes terminal, so the slot frees at p99 ≤ 6 s | X2 (E3, I4) |
| **X1c-G-10** | B4 | gap | minor | **Cursors and live fetches are missing from cancel propagation.** I4 DD3(3) lists the gateway, H2 and child jobs. F5 cursors have no release call. They expire (timestamp pins ≤ 1 h hold `K_floor`, and frozen lists of ≤ 10⁴ ids idle out after 15 min, ≈ 6.4 GB per region at 10⁴ jobs × 4 cursors) while counting against the tenant's open-cursor admission. Direct C6 calls from a job are not listed either | CT-072, CT-221, CT-272; `33_F5` §7.8, D10, N17; `45_I4` DD3(3) | add `release(cursor)` to CT-072, issued at cancel and at terminal, with expiry as the backstop. List C6 (cancel id) in DD3's propagation | X2 (F5, I4) |
| **X1c-G-11** | B5, C1 | ambiguity | minor | **Orphan verdicts are not reusable.** Late results after the cancel are orphans kept for attribution only (I4 §5.3). Verdict reuse reads the Webset's `verdicts` table (I3 D6), and the job-scoped memo (I4 D9) dies with the job. So a later `append` search pays again for verifications we already hold. INV-135 is stated per Webset | CT-262, CT-273; `45_I4` §5.3, D5, D9; `48_I3` D6, REQ-I3-11; INV-135, INV-138 | promote completed orphan verdicts into the Webset ledger as unbilled, reusable verdicts (never items, never billable), or scope INV-135 to committed verdicts. Promotion is cheaper and leaves INV-138 intact | X2 (I3) |
| **X1c-G-12** | B5 | contradiction | minor | **"held" names two different states across CT-271.** J1's `Reservation.state ∈ held, settled, released` uses `held` for an *active* reservation. I4's ledger kinds `pending \| posted \| voided \| held` use `held` for an uncertain attempt's COGS, frozen until reconciliation ("holds never auto-release", INV-139). J1's `released` corresponds to I4's `voided`. At the cancel, I4 voids unused reservations and keeps uncertain ones held, and in J1's vocabulary the two look alike | CT-271; `50_J1` §4 data model; `45_I4` §4, DD1; INV-139; glossary "uncertain attempt / hold"; homonym pattern of CF-150 / CF-151 | one vocabulary on CT-271: `pending → posted \| voided`, with `held` reserved for uncertain COGS. J1 reads totals only | X2 (vocabulary) |
| **X1c-G-13** | B6, §6 | contradiction | **major** | **The billable `websets.search` unit over-counts.** I3 D9 bills "searches (each H2 execution the search ran)". B2 and I3 set 0.2 executions/s per search at 1.5 candidates/s, ≈ 7.5 candidates per execution, and Stage 2 evidence searches are executions too. I3's own reading of Exa's usage is ≈ 85–150 candidates per billed search. The hard example then bills ≈ 800 × $0.005 ≈ $4.00 of searches against Exa's ≈ $0.36. K4 DD5 prices the executions as COGS only and does not reconcile the billed unit | CT-043; `48_I3` D9, §1, F1, F3; `13_B2` `websets_searches_per_s_each`; `55_K4` DD5, F2; `11_B1` D6 (unit `websets.search`) | define the billable `websets.search` as a discovery sub-query the planner issues (the Exa-visible unit), not every H2 execution. Evidence executions stay COGS. K4 replays Exa's two documented examples as the acceptance test | X2 (I3, K4) |
| **X1c-G-14** | B6, V3 | gap | minor | **The cancel-path events are unnamed.** No note enumerates the 19 Websets event types. The notes name `webset.item.created`, `webset.item.enriched`, `webset.search.updated`, `webset.paused`, `monitor.run.created` and `monitor.run.completed`, plus `webset.item.superseded` in extended. The event that announces a search cancel, the Webset going `idle` or a deletion, and its payload, are unspecified, and I3 D10 covers only item and progress events | CT-035; `11_B1` §4.6, D12; `03_A3` (19 types "from `webset.created` to `webset.export.completed`"); `48_I3` D10; INV-18 | a fidelity probe lists the 19 types. CT-035 names the events emitted at the cancel, the terminal transition and deletion, and their payloads (the full resource with `canceledReason` in compat) | X2 (I3, B1) |
| **X1c-G-15** | B7 | gap | minor | **Cancel is not observed.** K2's SLO table carries only job create p99 ≤ 1 s. I4's cancel NFRs (ack ≤ 1 s p99, abort ≤ 5 s p99, zero dispatches after the cancel, work-after-cancel tokens) and I4's drill 6 have no K2 SLI, alert or entry in the drill catalogue | CT-360 (CT-K2-10); `53_K2` SLO table; `45_I4` §0.3, drill 6; `41_H2` D7 | add the four cancel SLIs and the cancel-during-30-streams drill to K2's catalogue | X2 (K2) |
| **X1c-G-16** | C1 | contradiction | **major** | **Enrichment cancel vs delete.** REQ-I3-01's acceptance test reads: "cancel one enrichment while a search runs; the search continues and the enrichment's results disappear (exact)". B1 §4.6 (exact): "*Deleting* an enrichment cancels any running enrichment work and removes its results", and "a cancelled enrichment cannot be resumed", with nothing saying cancel removes results. Under a Webset-level cancel, which cancels enrichments, the walk cannot say whether completed and billed cells stay | CT-264, CT-033; `48_I3` REQ-I3-01; `11_B1` §4.6, D12 ops table ("Webset: items found so far stay"); `03_A3` (enrichment status `pending\|completed\|canceled`) | cancel keeps completed cells and marks unfinished ones `canceled`. Delete removes all. Reword REQ-I3-01's acceptance to *delete* | X2 (I3) |
| **X1c-G-17** | C1 | ambiguity | **major** | **A cancelled `override` leaves mixed membership.** `override` is the default. It re-evaluates existing items first and marks failures `removed(criteria)`. A cancel midway leaves some live items verified under the new criteria and others only under the old ones. INV-133 ("every criterion's *current* verdict is `yes`") has no defined criteria set after a cancelled override | CT-262, CT-263; `48_I3` §5.2(5), D6, REQ-I3-12; INV-133; `11_B1` §4.6 (`behavior` semantics exact) | stage an override as a membership epoch. Removals and re-verifications commit atomically at completion, and a cancel discards them, so the Webset stays on the previous epoch. Alternatively, declare partial application with an extended disclosure. Pick one; the first keeps INV-133 single-valued | X2 (I3) |
| **X1c-G-18** | C2 | gap | minor | **A DR restore can resurrect a cancelled job.** Cross-region PITR of the job store has RPO ≤ 5 min (K2 D7). A cancel acknowledged inside that window is lost on a DR restore. K2 D8 loads the deny set first but says nothing about restored non-terminal jobs, so they may resume and spend | CT-047; `53_K2` D7, D8, drill K2-7; `45_I4` D13, REQ-I4-12; CF-194 (consistent); INV-6 | restored non-terminal jobs come back held (no auto-resume) until reconciled against J1's ledger (async to DR ≤ 1 min) and the client's view. Add a drill | X2 (K2, I4) |
| **X1c-G-19** | B6 | contradiction | minor | **The metering event identity for a job step is defined twice.** I4 keys it `H(jobId, stepId, unit)` (REQ-I4-15; `45_I4` §5.5). J1's CT-043 refinement keys it `H(source, requestId \| jobId, stage, seq)`, and its aggregator "keeps the highest stage per request". Applied per `jobId`, that rule could collapse a job's many step events into one. With J1's `seq`, a step re-emitted after a lost P3 acknowledgement dedupes only if `seq` is the step's commit `seq` | CT-043, CT-273; `45_I4` §5.5, REQ-I4-15; `50_J1` §4 `MeteringEvent`, D7 (event id, stage, 48 h dedup); `11_B1` D6 §4; INV-16 | one formula for job steps: `eventId = H(source = I4, jobId, stepId, unit)`. Stage collapsing ("highest stage per request") applies to synchronous requests only | X2 (J1, I4) |

**Counts:** 19 new: 7 major (G-1, G-2, G-3, G-7, G-13, G-16, G-17), 12 minor, 0 blocker. By kind: 9 gaps (G-1, -2, -3, -5, -9, -10, -14, -15, -18), 6 ambiguities (G-4, -6, -7, -8, -11, -17), 4 contradictions (G-12, -13, -16, -19). G-1…G-18 follow walk order; G-19 was found last, while verifying B6.

---

## 9. Already registered or ruled (cited, not re-logged)

| Id | What it covers on this walk | State |
|---|---|---|
| CF-146 | `cancelling` is visible on Batch only; internal for every kind (B2). X1c-G-6 extends it to the derived container status | open (X2) |
| CF-195 / OQ-370 | J1's credit ledger is home-only; envelope settlement and leases beyond the horizon under home loss (A2, B6, V5) | open |
| Y10 X-11 | CT-271's "envelope lease against J1's ledger" has no J1-side API (A2) | synthesis item, for X2 |
| Y9 X-1 | per-job in-flight cap: I4's 16 (tool **and** LLM) vs I3's 32 verifications + 16 tool calls; sets the in-flight count at the cancel (A5, B4) | synthesis item, for X2 |
| Y9 X-2 / CF-149 | three things called "verify" (Stage 1/2 classes vs the NLI verifier) (A5) | open |
| Y9 X-5 | two owners and two verdict vocabularies for the shared collection engine (A5) | synthesis item, for X2 |
| Y9 X-12 | disconnect semantics stated per lane (V6) | synthesis item, for X2 |
| CF-145 | "not retried; fall back" vs the gateway's failover (A5) | open (wording) |
| CF-151 | "attempt" homonym (fetch vs job) (A5, B5) | open |
| CF-142, CF-143 | `webset.search.updated` logged and coalesced; `ITEM_SUPERSEDED` plus correction records (A6, C1) | resolved (48_I3) |
| CF-144 | self-hosted Stage 1 lane (A5) | resolved (proposed) by `55_K4` D3/D6 |
| CF-201 / OQ-280 / RK-175 | large-verifier price; ACU stand-in; COGS vs retail on hard queries (A5, §6) | open / partly answered / open |
| CF-156 | revocation bound ≤ 10 s (J1) vs 60 s (J2) (V4) | open |
| CF-158 | leaked-key handling (V4) | resolved by Q-39(b); X2 applies (X1c-G-2 is the running-job consequence) |
| CF-187 / CF-198 (OQ-348) | robots precedence (A5) | resolved by Q-39(a); X1c-G-3 is the job-originated case it does not cover |
| OQ-327 | T2 recall floor (A4) | ruled Q-39(c) |
| OQ-211 | `product` entities in the KE hot set (A4) | ruled Q-39(d); no effect on Websets entity types |
| OQ-284 | Websets refused under ZDR while J2 defaults residency teams to ZDR (A1) | open (operator) |
| OQ-283 | meaning of `webset.paused` (V2) | open |
| CF-194 | no cross-region job failover vs K2's PITR (C2) | resolved (consistent) |
| RK-179 | provider capacity ≈ 56× one top tier (A5) | open |

---

## Open questions

1. **X1c-G-3 as a §Q candidate (low stakes).** Should job-originated live fetches follow the subpage rule (never more permissive than `*`)? *Hedge:* yes. It follows from Q-39(a)'s principle and C6's own reading of the user identity. The coordinator may rule it under Q-25 without the operator.
2. **X1c-G-7 needs a fidelity probe:** may the compat `canceledReason` be omitted (null) on a search-only cancel, and which Websets events does Exa emit on a cancel and a delete (X1c-G-14)? *Hedge:* until probed, compat omits the field on a search-only cancel and emits no new event types (INV-18). `extended` carries the internal stop reason.
3. **X1c-G-1 sizing:** K4 must give the per-search ceiling a value. *Hedge:* 2× K4's hard-search COGS on the PROPOSED cascade at external small-class prices ($1.72, `55_K4` DD5), so ≈ $3.4, leased in 60 s chunks, with `extended` `budget.maxCostDollars` to lower it.
4. **X1c-G-17 choice:** staged override (atomic membership epoch) vs partial application with disclosure. *Hedge:* staged, because it keeps INV-133 single-valued and makes cancel a pure discard.
5. **Whether a Webset cancel should disable its monitors** (X1c-G-5(c)). *Hedge:* no. Cancel stops operations, schedules keep firing, and the documentation must say so.

No new operator question is raised. Items 1–5 are X2 decisions under Q-25 and Q-41(f), recorded as ADRs.

## Spec requirements emitted

1. **REQ-X1c-01 (MUST)** The end-to-end cancel test passes. Cancel a Webset at t ≈ 120 s with ≥ 30 calls in flight: ack ≤ 1 s p99; zero dispatches after the cancel `seq`; invoice = the steps with `seq` < the cancel `seq`; items, verdicts and `unclear` candidates retained; envelope settled; `maxConcurrent` slot freed at p99 ≤ 6 s; terminal webhooks delivered at least once. *Acceptance:* an X4 golden scenario built on this walk (§1, §6).
2. **REQ-X1c-02 (MUST)** A Websets job's envelope is `min(per-search ceiling, key budget remaining, team available)`, leased in rolling chunks of ≤ 60 s of spend, with the ceiling priced by K4 (CT-372). Reaching the ceiling is a typed stop distinct from `out_of_credits` (X1c-G-1). *Acceptance:* two concurrent hard searches plus synchronous traffic on one balance; none is refused while the balance is positive.
3. **REQ-X1c-03 (MUST)** Per-step key revalidation enforces CT-052's state machine on running jobs. On `exposed`, the job's remaining envelope is capped at the clamp's remaining daily allowance within one step or 60 s. On `revoked`, the job stops with log-ordered billing (X1c-G-2; Q-39(b)). *Acceptance:* mark the creating key `exposed` during a 30-minute search; spend after the mark ≤ the clamp.
4. **REQ-X1c-04 (MUST)** A job-originated live fetch (a URL not named in the customer's request) obeys the user-token group if present, otherwise `*`, and is never more permissive than `*` (X1c-G-3; Q-39(a)). *Acceptance:* a Stage 2 fetch on a C3-FD-3 host (`* Disallow /`) is not made.
5. **REQ-X1c-05 (MUST)** Cancel, stop and delete on every job surface are admitted in J1's `jobs-control` class, which creates cannot exhaust (X1c-G-4). *Acceptance:* saturate Websets creates at the team limit; the cancel is admitted.
6. **REQ-X1c-06 (MUST)** A Webset cancel is one team-shard transaction that appends `cancel_requested{op_id, reason}` to every non-terminal child before the acknowledgement. A concurrent create commits strictly before (and is cancelled) or after (and runs). CT-037 states that monitors keep firing (X1c-G-5). *Acceptance:* a create-vs-cancel race test; a cancel with five children acknowledged ≤ 1 s p99.
7. **REQ-X1c-07 (MUST)** One table maps every internal Websets stop cause (user search cancel, Webset cancel, delete, out of credits, ceiling, credential revoked, service-side failure) to the compat wire (status, `canceledReason` or its absence, `costDollars`) and to an extended reason, with B1 D6(iv)'s billing (X1c-G-7). *Acceptance:* a table-driven lifecycle test per cause; compat schema validation (INV-18).
8. **REQ-X1c-08 (MUST)** P1 and P3 are conditional on `state ∈ {queued, running}` at the expected `state_version`, not merely a non-terminal state (X1c-G-8). *Acceptance:* inject a P1 during `cancelling`; it is refused.
9. **REQ-X1c-09 (SHOULD)** CT-016 `generate` honours the ExecContext cancel id between decode steps, and I4 declares outstanding attempts held at cancel + 5 s and goes terminal (X1c-G-9). *Acceptance:* `cancelling → cancelled` p99 ≤ 6 s with self-hosted Stage 2 calls in flight.
10. **REQ-X1c-10 (SHOULD)** CT-072 gains `release(cursor)`. I4's cancel propagation releases the job's open KE cursors and cancels its C6 fetches by cancel id (X1c-G-10). *Acceptance:* a job's open cursors fall to zero ≤ 5 s after terminal.
11. **REQ-X1c-11 (SHOULD)** Completed orphan verdicts enter the Webset's verdict ledger as unbilled, reusable verdicts, and never create items (X1c-G-11). *Acceptance:* cancel, then append with identical criteria; no verification calls for orphan-verified candidates; the invoice is unchanged.
12. **REQ-X1c-12 (MUST)** The billable `websets.search` unit is defined (a discovery sub-query, not every H2 execution) and priced so that Exa's two documented usage examples replay within their published search counts (X1c-G-13). *Acceptance:* replay 454 → 100 and > 6,000 → 19; billed searches ≈ 3 and ≈ 71.
13. **REQ-X1c-13 (MUST)** Enrichment cancel keeps completed cells and marks unfinished ones `canceled`. Enrichment delete removes all results. REQ-I3-01's acceptance is reworded to delete (X1c-G-16). *Acceptance:* the enrichment lifecycle suite under both operations.
14. **REQ-X1c-14 (MUST)** An `override` search stages membership changes as an epoch committed atomically at completion and discarded on cancel, so INV-133 is evaluated against exactly one criteria set (X1c-G-17). *Acceptance:* cancel mid-override; every live item satisfies the previous search's criteria.
15. **REQ-X1c-15 (SHOULD)** K2 carries cancel SLIs (ack p99, abort p99, dispatches after the cancel = 0, work-after-cancel tokens) and the I4 cancel drill in CT-360 (X1c-G-15). *Acceptance:* the SLIs are on the job dashboard; the drill has run once per quarter.
16. **REQ-X1c-16 (SHOULD)** A DR restore of a job store brings every restored non-terminal job back held, not resumed, until it is reconciled (X1c-G-18). *Acceptance:* restore with a cancel acknowledged in the last 5 min; no spend after the restore.
17. **REQ-X1c-17 (SHOULD)** CT-035 names the events emitted at search cancel, Webset idle and Webset deletion, with their compat payloads, from a fidelity probe of the 19-type enum (X1c-G-14). *Acceptance:* an event-type conformance test.
18. **REQ-X1c-18 (SHOULD)** CT-271 uses one reservation-state vocabulary shared by J1 and I4 (`pending → posted | voided`; `held` only for uncertain COGS) (X1c-G-12). *Acceptance:* the hourly J1–I4 reconciliation compares like with like.
19. **REQ-X1c-19 (MUST)** A job step's metering event id is `H(I4, jobId, stepId, unit)`. J1's highest-stage-per-request collapsing applies to synchronous requests only (X1c-G-19). *Acceptance:* a 200-step job meters 200 distinct events; a re-emitted step's event dedupes; a cancel mid-job meters exactly the steps before the cancel `seq`.

## Register deltas

- **Sources:** none (no external source read; composition over program notes).
- **Claims:** none new from external evidence. One E5 synthesis claim: under I3 D9's unit, billed Websets searches per candidate are ≈ 10–20× Exa's documented ratio (§6; X1c-G-13).
- **Glossary:** *container cancel*: a cancel on a long-lived container (Webset) that fans out to its child jobs. *Orphan verdict*: a verification result that arrived after the cancel `seq`, stored for attribution. *Membership epoch* (proposed): the unit in which an `override` search commits its membership changes. *Billing cut*: the cancel event's `(job_id, seq)`.
- **Contracts:**
  - CT-047: add the container-cancel operation (X1c-G-5) and the fence condition `state ∈ {queued, running}` at `state_version` (X1c-G-8);
  - CT-271: one state vocabulary (X1c-G-12), and the envelope sizing rule and rolling lease (X1c-G-1, with Y10 X-11);
  - CT-072: `release(cursor)` (X1c-G-10);
  - CT-016: `generate` honours the cancel id mid-decode (X1c-G-9);
  - CT-033 / CT-035: the stop-cause mapping table and cancel-path events (X1c-G-7, X1c-G-14);
  - CT-043: the definition of the `websets.search` unit (X1c-G-13), and one event-id formula for job steps (X1c-G-19);
  - CT-044 / J1 classes: cancel in `jobs-control` (X1c-G-4);
  - CT-264: cancel vs delete semantics (X1c-G-16).
- **Invariants:** INV-6 confirmed end to end on the agentic path, with the caveats X1c-G-1 and X1c-G-2. INV-138 refined: the fence is on `state_version`, so it covers `cancelling` (X1c-G-8). INV-133 refined: evaluated against one membership epoch (X1c-G-17). INV-135 scope note: committed verdicts, plus promoted orphans if X1c-G-11 is adopted. INV-2, INV-4, INV-5, INV-10, INV-11, INV-14, INV-15, INV-16, INV-19, INV-134, INV-137, INV-139–142 confirmed on this walk.
- **Conflicts (new, for the coordinator to number):** X1c-G-12 (J1 vs I4 "held"), X1c-G-13 (I3 D9 billed unit vs I3 F1 / Exa ratio, priced in K4 DD5), X1c-G-16 (REQ-I3-01 vs B1 §4.6), X1c-G-19 (I4 REQ-I4-15 vs J1 CT-043 event id).
- **Open questions (new):** X1c-G-1, -2, -3, -4, -5, -6, -7, -8, -9, -10, -11, -14, -15, -17, -18, each with the owner in §8. Open question 1 (X1c-G-3) is flagged as a low-stakes q-candidate.
- **Risks (candidates):** (i) a leaked key drives running Websets spend past the `exposed` clamp (X1c-G-2; L medium / I high); (ii) a cancel is throttled behind creates (X1c-G-4; L low / I medium); (iii) Websets invoices over-count searches against Exa (X1c-G-13; L high if unchanged / I medium, a fidelity and trust risk).
- **Design inputs (proposed `assumptions.csv` rows; values PROPOSED):** `websets_search_ceiling_usd` (owner K4, value TBD; hedge ≈ 3.4); `cancel_hold_after_s` = 5 (I4); `websets_billed_search_per_subquery` = 1 (I3/K4, replacing per-execution billing).
