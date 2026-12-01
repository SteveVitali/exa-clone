# 45_I4 — Durable job runtime and LLM gateway

**Stream:** I (agentic products)
**Ledger rows covered:** I4 (HD-7). Also re-derives A2-181 / CL-230 (the P1 LEAD assigned to I4: aborting a client request does not by itself show that remote work or billing stopped), adopts OQ-043 / OQ-B1-02 (webhook retry numbers; J1 recommends I4 as sole owner), and discharges the I4 items handed over by B1 D6, D8, D12, §4.5–§4.7, B3 D5, D10, D12, H2 D2, D7, D10, J1 D5–D7, DI-132, DI-143, DI-144, DI-146, DI-150, DI-174, DI-200, RK-017 and RK-031.
**Researched:** 2026-11-29 (sources fetched 2026-11-29T23:31:54Z–23:41:49Z; written from 2026-11-29T23:43:38Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, effort xhigh)
**Depends on notes:** 41_H2 (dep), 14_B3 (dep); also read: Y2 (HLD v1, frozen frame), 11_B1 (D6–D8, D12, §4.4–§4.7), 13_B2 + `docs/design/capacity/` (worksheet ids cited), 50_J1 (D5–D7), 51_J2 (MCP and tenancy lines), 01_A7, 04_A4, 09_A8, 07_A2 and the registers (contracts, invariants, design inputs, claims CL-230).
**Confidence overall:** high on the mechanisms (each rests on ≥ 2 source families: official engine and provider docs, OSS docs, engineering write-ups, Exa's E2 contract) and on the invariants (they compose B3's frozen rules); medium on the numbers (E5 arithmetic over the B2 worksheet plus nine new assumptions); low on Exa's internals, which are undisclosed (09_A8 F20).

> **How to read this note.** §0 states what I4 owes and to whom. §1 holds the numbers (worksheet ids in backticks). §2 holds the findings fetched in this row (F1–F12). §3–§5 give the interfaces, the data model and the design. §6 has six deep dives (mechanism → invariant → decision). §7 holds the decisions D1–D13. §8–§11 cover trade-offs, failure drills, evolution and the invariants upheld. A non-normative reference-product note and the four required closing sections follow. No paid calls were made (spend $0). Pages fetched in this row that addressed instructions to automated readers were treated as data and not followed.

## Verdict

1. **The runtime is small and the correctness is hard.** At the design point I4 runs 360 concurrent Agent runs, 1,000 active Websets searches and 11.6 monitor runs/s (`agent_concurrent`, `websets_active`, `monitor_runs_per_s`). That is ≈ 1,500 job steps/s and ≈ 3,000 job-store transactions/s, one sharded transactional store per region. What shapes the design is money and effects: every paid step must be reserved before dispatch, billed at most once, stoppable, and attributable (INV-6, INV-16, INV-5).
2. **Orchestration is state-derived, not code-replayed.** Each job kind has a controller, a pure function from (job record, typed ledgers, controller version) to next actions. Recovery re-reads the ledgers. Event-sourced replay engines work, but their history caps (51,200 events or 50 MB; 25,000 events and 256 KiB payloads in another engine) bind on a hard Websets search (≈ 60 MB of verification payloads), so the bulk state must live in ledgers anyway (D1; F1–F3).
3. **Every paid call follows one step protocol:** intent + reservation committed → dispatch with a stable key → result persisted by reference and settled in one lease-fenced transaction. It is Stripe-style atomic phases applied to LLM and tool calls (D2; F4).
4. **Two ledgers, not one.** The *billable* ledger reserves per logical step and bills only delivered, log-ordered work, never twice. The *COGS* ledger records every attempt, waste included, and enforces the fixed-price efforts' internal caps. Reservations are upper bounds by construction (input counted, output capped by `max_tokens`, price pinned), so parallel steps can never overspend a cap. Uncertain attempts stay **held** until reconciled against the provider's usage report, which lags by about 5 minutes (D3; F5, F6).
5. **Cancellation is log-first and propagated.** Neither a client disconnect nor a cancel notification stops remote work by itself (A2-181 re-derived, F6). The cancel event commits before the API acknowledges it. Steps are fenced at the next boundary, the gateway aborts the job's in-flight provider streams, and late results become orphan attempts that never change state (D5).
6. **The LLM gateway is shared, and synchronous serving owns most of it.** 72% of the 8.0×10¹¹ tokens/day are synchronous (Answer, deep loops, schema synthesis, summaries) and 28% are jobs (`tok_*`). The gateway therefore partitions provider quota by criticality, and jobs are the elastic class: they yield first and borrow only revocable slack (D7, D8).
7. **One provider's published self-serve tier is roughly 56× too small.** The mean load is ≈ 5.6×10⁸ tokens/min against a top published tier of 10⁷ input tokens/min per model class (≈ 11× even with 80% cache reads, which that provider does not count). Negotiated capacity, ≥ 2 providers and a **self-hosted lane for the bulk classes** are structural requirements under Q-30. Self-hosting Websets verification costs ≈ 65–108 GPUs (≈ $0.33–0.54M/month), against ≈ $2.4–5.3M/month at a listed small-model API rate (F7, F8; K4 confirms).
8. **Routing is by model class with eval-gated equivalence sets.** Fallback stays inside a class and is recorded. Quotas follow each provider's own accounting rule (one counts `max_tokens` at admission, another excludes cache reads), are leased to nodes by a regional broker, and are paced against ramp limits. Only one layer retries. Spend-cap 429s are never retried (D7, D8; F7, F10).
9. **Jobs call search only through H2**, with JOB criticality, binding a fresh read set per call and logging its token (INV-11, INV-5). At the design point job retrieval is 291.6 exec/s, 7% of executions, inside H2's 0.05 job floor at peak (522 exec/s). At 10⁴ active Websets it is 4× that floor, and job retrieval then needs its own replica capacity (D6; §10).
10. **Exa's job runtime internals are unknown.** Its contracts are documented: run-id-first SSE, replay that closes, stop vs cancel, budgets with stop reasons, usage-based Websets billing that charges for work even when few items match. It discloses subagents and "a fusion of frontier and cost-effective models" (F12). Our internals are first-principles (Q-5/Q-21).

---

## 0. Requirements

### 0.1 Problem, contract and scope

**What I4 owes its callers.**
- **To the product surfaces (I1–I3, B1):** one canonical job model (CT-047) behind Agent runs, Websets searches, enrichments and imports, monitor runs and Batch. Exact per-surface states. Budgets reserved at admission with typed stop reasons. Gap-free event logs with SSE replay. At-least-once signed webhooks. Schedules with bounded slack (REQ-B1-22…27, REQ-B1-44, -46, -48, -60).
- **To serving (H2) and every generative caller:** an LLM gateway that admits calls under deadlines and criticality, routes them across external and self-hosted models (Q-30), and attributes every token to an owner.
- **To billing (J1):** job-step metering events and a budget ledger that draws from J1's credit ledger.

**Scope.**
- **In scope:** the job store and state machine; controllers; the step protocol; leases and fencing; budget ledgers and reservations; cancellation, stop and soft deadlines; the tool-call envelope; event log, relay, SSE and webhooks; timers and schedules; isolation; the LLM gateway (classes, routing, quotas, retries, caching, compliance routing, COGS attribution).
- **Out of scope (owners):** agent planning, effort numbers and stop policy (I2); the Answer pipeline (I1); Websets verification, enrichment, yield and item identity (I3, F3); retrieval execution (H2); GPU serving and the model registry behind CT-016 (E3); credit ledger, keys and the billing boundary (J1); prices (K4); equivalence evals (K1); the removal service (K3).
- **Assumptions:** HLD v1 (Y2 §4) frozen at G1 (Q-38); B2's surface mix and worksheet; B3's RM-J read mode and effect-key table; H2's ExecContext (CT-H2-1), `admit()` (CT-H2-6) and partition floors; J1's AdmissionContext (CT-J1-1) and credit ledger (J1 D6).
- **The hard part:** making "stop spending" and "bill once" true when every expensive operation is a remote call whose outcome can be unknown, while a few hundred tenants share external quotas that interactive traffic also needs.

### 0.2 Functional requirements (prioritised)

1. **FR1 (top).** Every unit of expensive work is reserved before dispatch, charged to a durable owner that can stop it, billed at most once, and never beyond a cap (INV-6, INV-16; REQ-B1-24).
2. **FR2.** Jobs survive worker, node and zone failures and resume from their last committed step without duplicating effects (HD-7; INV-16).
3. **FR3.** Cancel stops new work at once and in-flight work promptly. Stop finishes gracefully. A soft deadline ends with output. A disconnect never cancels (B1 D12; REQ-B1-25).
4. **FR4.** Jobs call search, contents, the KE and LLMs as tools, through the same contracts and invariants as interactive callers (INV-11, INV-4, INV-5).
5. **FR5.** Progress and results stream with gap-free, resumable events, and webhooks deliver at least once (REQ-B1-25, -26, -60).
6. **FR6.** Job traffic never degrades interactive serving, and one tenant's jobs never starve another's (DI-132, DI-150).
7. **FR7.** One gateway admits, routes, rate-limits, retries, caches and attributes every generative call, sync and async, within compliance and region constraints (Q-30; INV-10).
8. **FR8.** Schedules fire within their slack, single-flight, with no window gaps (REQ-B1-27; CT-076).

### 0.3 Non-functional requirements (each → deep dive · drill · metric)

| NFR | Target (PROPOSED unless cited) | Deep dive · drill · metric |
|---|---|---|
| Money | billed ≤ cap on 100% of jobs; 0 double-billed steps; settled ≤ reserved on every step | DD1 · drills 2, 7 · overspend and duplicate audits |
| Durability | RPO 0 within a region (synchronous zone replicas); resume after worker loss ≤ lease TTL + 5 s | DD2 · drills 1, 10 · resume latency |
| Cancel | acknowledged ≤ 1 s p99; 0 dispatches after the cancel event; in-flight provider calls aborted ≤ 5 s p99 | DD3 · drill 6 · abort-latency histogram |
| Job-step latency (queue → dispatch) | p95 ≤ 2 s for JOB criticality at design-point load | DD5 · drill 3 · step queue age |
| Interactive protection | interactive LLM quota share ≥ 0.70 at contention; no interactive 429 caused by job traffic | DD4 · drills 3, 4 · 429s by cause and class |
| Event stream | gap-free `seq`; keep-alive ≤ 15 s; replay from any logged id | §5.7 · drill 9 · replay tests |
| Schedules | start ≤ 30 min after due (L5) | §5.8 · drill 11 · L5 histogram |
| Attribution | ≥ 99.9% of COGS dollars attributed to (tenant, owner, step) after hourly reconciliation | DD1 · drill 8 · unattributed residual |

---

## 1. Numbers (design point; worksheet ids from `13_B2`; new derivations E5)

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| Agent runs started / concurrent | 2/s; 360 | runs | E5 (Little's law) | the job store is small; correctness is the work | `agent_runs_per_s`, `agent_concurrent` |
| Active Websets searches | 1,000 (meta-plan: → 10⁴) | searches | E5 | verification fan-out dominates job steps | `websets_active` |
| Monitors; runs | 10⁶ active; 11.6 runs/s | monitors; runs | E5 | a due-time table, not a timer per monitor | `monitors_active`, `monitor_runs_per_s` |
| Job retrieval executions | 291.6/s (Agent 80, Websets 200, Monitors 11.6) = 7.0% of `exec_total` | executions | E5 | fits H2's job floor at peak: 0.05 × 10,439 = 522 exec/s (1.8× headroom) | `exec_jobs`, `exec_peak`; 41_H2 D10 |
| Job LLM calls | ≈ 1,123/s (Websets 1,000; Agent 100; Monitors 23) | calls | E5 | steps/s; gateway QPS | `websets_verifications_per_s_each`; new `agent_llm_calls_per_run` = 50, `monitor_llm_calls_per_run` = 2 |
| Synchronous LLM calls | ≈ 1,130/s (Answer 160; auto schema 90; deep-lite 360; deep 320; summaries 200) | calls | E5 | the gateway serves H2 too | `req_*`, `schema_fraction_auto`, `summary_fraction`; new `deep_lite_llm_calls` = 3, `deep_llm_calls` = 8 |
| LLM tokens, sync vs jobs | 6.69×10⁶/s (72%) vs 2.57×10⁶/s (28%); 9.26×10⁶/s = 8.0×10¹¹/day | tokens, in + out | E5 | interactive owns most quota; jobs are the elastic class | `tok_*`, `llm_tokens_per_day` |
| Peak tokens/min | ≈ 1.16×10⁹ (sync × 2.5; jobs concurrency-bound × 1) | tokens | E5 | quota sizing | `peak_factor` |
| One provider's top self-serve tier | 10⁷ input / 2×10⁶ output tokens/min per model class; $200k/month spend cap | tokens/min; USD | literature (E4) | mean load ≈ 56× (≈ 11× with 80% uncounted cache reads) → custom capacity, ≥ 2 providers, self-hosted lane | F7 |
| Job steps | ≈ 1,515/s (1,123 LLM + 292 tools + ≈ 100 other) | steps | E5 | — | new `job_steps_other_per_s` = 100 |
| Job-store transactions | ≈ 3,030/s mean; ≈ 6,060/s at `job_peak_factor` = 2 | transactions (2 per step) | E5 | one sharded OLTP store per region; ≈ 1,000 steps/s per database vCPU is a vendor rule of thumb (F3) | new `job_tx_per_step` = 2 |
| Job event log | ≈ 2,000 events/s ≈ 173 GB/day; 60-day retention ≈ 10 TB | events; bytes | E5 | control records carry references only | new `job_event_bytes` = 1,000, `job_events_per_step` = 1.3 |
| Step blobs (tool results, outputs) | ≈ 8 MB/s ≈ 0.7 TB/day; 30 days ≈ 21 TB | bytes | E5 | content-addressed object storage, not the log | new `step_blob_bytes_tool` = 20,000, `step_blob_bytes_llm` = 2,000 |
| A hard Websets search in a replay history | 6,000 candidates × ≈ 10 KB (2,000 tokens × 4.5 B + 1 KB verdict) ≈ 60 MB; ≈ 18,000 activity events | bytes; events | E5 on E1/E4 | exceeds a 50 MB history cap before the 51,200-event cap → ledgers, not history (DD2) | F1, F12; `bytes_per_token` |
| Self-hosted verification lane | 2.0×10⁶ tok/s × 1.6×10¹⁰ FLOP/token ÷ (989 TFLOPS × MFU 0.30) ≈ 108 H100s; ≈ 65 with 40% prefill saved by prefix reuse | GPUs | E5 on E4 | ≈ $0.33–0.54M/month vs ≈ $2.4–5.3M/month at a listed $1/MTok small-model input rate (with / without 60% cache reads) → route the bulk class self-hosted (K4 confirms; K1 gates quality) | B2 F4 (`gpu_usd_h` $6.88); F8; new `verify_model_params` = 8×10⁹, `verify_mfu` = 0.30 |
| Gateway calls and in-flight streams | ≈ 2,250 calls/s mean, ≈ 3,950/s at peak (sync × 2.5, jobs × 1); ≈ 6,800 in flight mean, ≈ 11,800 at peak | calls; concurrent streams | E5 (Little's law, 3 s mean) | I/O-bound proxy nodes; leases, not per-call coordination | new `llm_call_duration_s` = 3 |
| Polling | ≈ 560 GET/s (Agent every 1 s, Websets every 5 s) | reads | E5 | served by the job store primary (RM-J) | DI-167 |
| Idempotency store | 1.95 GB | bytes, 24 h | E5 | checked in the create transaction | `idempotency_bytes` |
| Monitor herd (scenario) | 2×10⁵ daily crons at 00:00 → 111 runs/s if spread over 30 min, 3,333/s if not | runs/s | E5 | start jitter inside L5 slack; quota pre-warm | L5 (`14_B3` D3) |

**Requests are not steps, and steps are not tokens.** An Agent run is about 40 retrievals and 50 LLM calls. A Websets search is a stream of verifications. The job store counts steps, the gateway counts tokens, H2 counts executions. Never ratio one against another.

---

## 2. Findings (fresh evidence read in this row)

### F1 — Event-sourced replay engines cap a workflow's history and deliver cancellation only through heartbeats

**Claim:** A Temporal workflow execution's event history is limited to 51,200 events or 50 MB (warning at 10,240 events or 10 MB). Incomplete activities, child workflows, signals and cancel requests are capped at 2,000 each per execution. Continue-As-New starts a fresh history and is also the remedy for code-version drift. Timers are persisted, and "a single Worker can await millions of Timers". Activity cancellation "is delivered … when they Heartbeat", so activities that do not heartbeat cannot be cancelled, and throttled heartbeats delay cancellation.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://docs.temporal.io/workflow-execution/limits ("limited to 51,200 Events or 50 MB and will warn you after 10,240 Events or 10 MB"; "by default, 2,000 for each type of operation"); https://docs.temporal.io/workflow-execution/event (append-only history; activity events; terminated past 51,200 events); https://docs.temporal.io/workflow-execution/continue-as-new (fresh history; "Workflow Versioning problems"); https://docs.temporal.io/workflow-execution/timers-delays; https://docs.temporal.io/encyclopedia/detecting-activity-failures ("Activities that don't Heartbeat can't receive a Cancellation. Heartbeat throttling may lead to Cancellation getting delivered later than expected").
**Retrieved:** 2026-11-29T23:31:54Z
**Implication for the spec:** A replay engine keeps control flow, not bulk data. Per-candidate state needs its own ledger, whatever engine runs underneath (DD2). Cancellation of remote work needs a delivery path that does not depend on the worker polling (DD3).
**Outline delta:** EXTENDS HD-7 (the runtime's history and cancellation limits are design inputs).

### F2 — Other workflow services trade duration and exactly-once for throughput, and every replay model demands determinism

**Claim:** AWS Step Functions Standard workflows run "exactly-once … unless you have specified Retry behavior", for up to one year. Express workflows are at-least-once (async) or at-most-once (sync), for up to five minutes. An execution history holds at most 25,000 events, and a state's input or output at most 256 KiB. Azure Durable Functions orchestrators "use event sourcing" and "must be deterministic", because they replay.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://docs.aws.amazon.com/step-functions/latest/dg/choosing-workflow-type.html; https://docs.aws.amazon.com/step-functions/latest/dg/service-quotas.html ("25,000 events in a single state machine execution history"; "256 KiB of data"); https://learn.microsoft.com/en-us/azure/azure-functions/durable/durable-functions-code-constraints.
**Retrieved:** 2026-11-29T23:31:54Z–23:31:55Z
**Implication for the spec:** "Exactly-once" in a workflow service means state transitions. External effects still need idempotency keys. A 3-hour Ultra run and a 10⁴-candidate search both exceed small-payload histories unless payloads go by reference (REQ-I4-05).
**Outline delta:** CONFIRMS B3 D12 (exactly-once is an effect property).

### F3 — Step-checkpoint runtimes cost one database write per step; snapshot runtimes write the whole state per step

**Claim:** DBOS checkpoints each step's outcome in Postgres: "one database write per step … plus two additional database writes per workflow". "Each Postgres vCPU can process about 1,000 workflows or steps per second", a 16-vCPU server sustains 20K/s, and sharding scales past 1M/s (vendor-reported). Steps "should be idempotent". Large inputs and outputs go to external storage with "only a small reference" checkpointed. LangGraph saves "a snapshot of graph state at each super-step", plus per-task "pending writes" so that successful sibling nodes are not re-run.
**Status:** VERIFIED (the throughput figures are the vendor's own benchmark)
**Evidence class:** E4
**Evidence:** https://docs.dbos.dev/architecture; https://docs.langchain.com/oss/python/langgraph/persistence and https://docs.langchain.com/oss/python/langgraph/checkpointers.md (super-steps, pending writes; the older langchain-ai.github.io URL now redirects).
**Retrieved:** 2026-11-29T23:31:55Z (DBOS); 2026-11-29T23:32:33Z–23:32:50Z (LangGraph)
**Implication for the spec:** At ≈ 3,000 transactions/s the job store is a modest sharded OLTP cluster (§1). Per-step persistence is affordable here, unlike H2's request DAG (41_H2 D2). Whole-state snapshots grow with the state and do not suit a 6,000-candidate ledger.
**Outline delta:** EXTENDS DI-135 (the three lifecycles have different persistence costs).

### F4 — Idempotency keys work through atomic phases between foreign state mutations, with recovery points

**Claim:** An API that mutates foreign state should split each request into atomic phases (local transactions) separated by foreign state mutations. "Atomic phases should be safely committed before initiating any foreign state mutation." The request records a named recovery point inside each phase's transaction, so a retry resumes from the last one. "Upserting the idempotency key gets its own atomic phase. Every foreign state mutation gets its own atomic phase."
**Status:** VERIFIED
**Evidence class:** E4 (engineering write-up, 2017-10-27)
**Evidence:** https://brandur.org/idempotency-keys (sections "Foreign state mutations", "Atomic phases", "Recovery points", "Background jobs and staging").
**Retrieved:** 2026-11-29T23:32:33Z
**Implication for the spec:** An LLM call, a paid tool call and a webhook are foreign state mutations. The step protocol (D2) gives each its own phase: reserve and record intent, mutate, settle and record the result.
**Outline delta:** EXTENDS B1 D8 (from job creation to every job step).

### F5 — Two-phase reservations: reserve, then post at most the reserved amount or void; budget proxies reserve per call and warn against under-declaring

**Claim:** In TigerBeetle a pending transfer reserves funds and is resolved exactly once: posted (any amount up to the pending amount, the remainder restored), voided, or expired after an optional timeout. A pending transfer that would break a balance invariant fails at once ("pessimistic"), and resolution creates a new immutable transfer. LiteLLM reserves budget before sending a request, replaces the reservation with the actual cost, and notes that "declaring less than the model emits is worse than declaring nothing". A fail-closed mode re-checks spend against the database.
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** https://docs.tigerbeetle.com/coding/two-phase-transfers/; https://docs.litellm.ai/docs/proxy/users ("Budget reservation"; "fail_closed_budget_enforcement").
**Retrieved:** 2026-11-29T23:32:34Z (TigerBeetle); 2026-11-29T23:33:25Z (LiteLLM)
**Implication for the spec:** Reservations are pending entries, and settlement posts ≤ the pending amount (REQ-I4-07). Expiry is safe only for a reservation whose call was provably never sent. An uncertain attempt is not "never sent" (DD1).
**Outline delta:** CONFIRMS DI-146; EXTENDS INV-6 (settled ≤ reserved by construction).

### F6 — A client abort, a cancel notification or a timeout does not show that remote work or billing stopped (re-derives A2-181)

**Claim:** Across five independent mechanisms, stopping on the caller's side leaves the callee's work and charges unknown:
- non-heartbeating activities cannot receive a cancellation (F1);
- MCP receivers "MAY ignore cancellation notifications" when processing has completed or "cannot be cancelled", and notifications "may arrive after request processing has completed";
- a background model response is cancelled by an explicit `POST …/cancel` ("Canceling twice is idempotent"), resumes a dropped stream from `sequence_number`, and is temporarily stored "even when you set store to false or use Zero Data Retention";
- one provider's SDK retries a failed request up to two times by default, does not retry an error inside a stream, and its usage data "typically appears within 5 minutes of API request completion", aggregated in `1m`, `1h` or `1d` buckets filterable by API key and workspace;
- Exa bills "usage accrued before cancellation" on cancel.

**Status:** VERIFIED as a re-derivation (E5 over E4 and E2 evidence). A2-181 / CL-230 moves from LEAD to re-derived.
**Evidence class:** E4, E2, E5
**Evidence:** F1; https://modelcontextprotocol.io/specification/2025-06-18/basic/utilities/cancellation; https://platform.openai.com/docs/guides/background; https://docs.claude.com/en/api/errors.md ("Retries"; "The SDK doesn't retry an error in a stream"); https://docs.claude.com/en/api/usage-cost-api.md ("within 5 minutes"); 11_B1 F6 (S-046).
**Retrieved:** 2026-11-29T23:31:54Z (Temporal); 2026-11-29T23:32:35Z (MCP); 2026-11-29T23:33:24Z (background mode); 2026-11-29T23:35:37Z (errors); 2026-11-29T23:35:53Z (usage API)
**Implication for the spec:** Cancellation must reach the provider explicitly (abort or cancel call). An attempt's cost stays unknown for minutes, so its reservation is held until reconciled (D3, D5). Provider SDK retries must be disabled, or a lost response silently becomes two charges (D7).
**Outline delta:** CONFIRMS CL-230 (re-derived); EXTENDS INV-6.

### F7 — Provider rate limits are per-organisation token buckets per model class, with provider-specific accounting, ramp limits and spend caps

**Claim:**
- **One provider** (Anthropic) limits RPM, input tokens per minute (ITPM) and output tokens per minute (OTPM) per model class, at organisation level, by token bucket. Its top self-serve tier allows 10,000,000 ITPM and 2,000,000 OTPM for most model classes (4,000,000 / 800,000 for one), with a $200,000 monthly spend cap. Higher limits are a negotiated custom tier.
  - Cache reads do not count toward ITPM ("2,000,000 ITPM limit and an 80 percent cache hit rate … 10,000,000 total input tokens per minute").
  - OTPM counts actual output, and `max_tokens` does not factor in.
  - Ramp limits return 429s "even while you're under" the limits after a sharp increase, and the doc advises raising traffic by at most one step per minute.
  - A spend-cap 429 carries no `retry-after`, and retries fail until access resumes.
- **Another provider** (OpenAI) sets limits at organisation and project level, counts "the maximum of max_tokens and the estimated number of tokens", counts unsuccessful requests against the per-minute limit, and reports `x-ratelimit-remaining-*` headers.

**Status:** VERIFIED (published tiers at retrieval; they change)
**Evidence class:** E4 (provider documentation)
**Evidence:** https://docs.claude.com/en/api/rate-limits.md (tables "Start / Build / Scale tier", "Cache-aware ITPM", "Ramp limits", "Spend limits", response headers); https://platform.openai.com/docs/guides/rate-limits.
**Retrieved:** 2026-11-29T23:33:23Z; 2026-11-29T23:33:24Z
**Implication for the spec:** The design point needs ≈ 56× one top self-serve tier at the mean (§1). The gateway must model each provider's accounting rule, pace against ramp limits, and treat a spend cap as a pool outage, not a retry (D7, D8).
**Outline delta:** EXTENDS Q-30 (external capacity is a sizing constraint, not only a price).

### F8 — Prefix caching: cheap repeated prefixes, minimum lengths, isolation scopes and compliance eligibility

**Claim:**
- **Anthropic:** cache reads cost 0.1× base input, cache writes 1.25× (5-minute TTL) or 2× (1-hour TTL); minimum cacheable prefix 512–4,096 tokens by model; caches are isolated per organisation and, on some platforms, per workspace; caching is "ZDR eligible". The fetched price table lists a small model at $1/MTok input, $0.10/MTok cache read and $5/MTok output.
- **OpenAI:** caching applies from a 1,024-token prefix, with breakpoints chosen by the provider in its default implicit mode; it discounts cached input "up to 95%", offers `prompt_cache_key` for per-customer cache accounting, and is "compatible with Zero Data Retention".
- **vLLM (self-hosted):** prefix caching hashes KV blocks along a parent chain. A per-request `cache_salt` restricts reuse to requests with the same salt, preventing "timing-based attacks where an adversary could infer cached content".

**Status:** VERIFIED (prices at retrieval)
**Evidence class:** E4
**Evidence:** https://docs.claude.com/en/docs/build-with-claude/prompt-caching.md (pricing multipliers, "Cache limitations", isolation, ZDR); https://platform.openai.com/docs/guides/prompt-caching; https://docs.vllm.ai/en/latest/design/prefix_caching.html ("Cache Isolation for Security").
**Retrieved:** 2026-11-29T23:33:24Z (Anthropic, OpenAI); 2026-11-29T23:33:25Z (vLLM)
**Implication for the spec:** Websets verification reuses one criteria prefix for every candidate, so prefix discipline cuts both cost and counted quota (D9). Our provider organisation is shared by all our tenants. Tenant-specific prompt segments must therefore begin after a tenant boundary marker, and self-hosted caches are salted per tenant (REQ-I4-24).
**Outline delta:** EXTENDS DI-133 (tenant-scoped caching) to model-side caches.

### F9 — Deadline-tolerant model work has its own priced lanes and limits, with different retention behaviour

**Claim:** OpenAI's Batch API gives a "50% cost discount" with completion "within 24 hours" and a queued-token limit separate from per-minute limits. Background responses with 2h or 8h completion windows are 30% and 40% below Standard and share the Batch/Background limit. Background mode stores response data temporarily even under ZDR (F6). Anthropic's Message Batches API has its own limits and "isn't subject to ramp limits".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://platform.openai.com/docs/guides/batch; https://platform.openai.com/docs/guides/background; https://docs.claude.com/en/api/rate-limits.md ("Message Batches API").
**Retrieved:** 2026-11-29T23:33:23Z–23:33:24Z
**Implication for the spec:** BATCH-criticality work (Batch API items, backfills, non-urgent enrichment refreshes) may use discounted asynchronous lanes. ZDR and interactive work may not (D10).
**Outline delta:** EXTENDS B1 D7 (batch is shed first, and it is also priced lowest upstream).

### F10 — An OSS gateway's failure handling: in-group failover, cooldowns, typed fallbacks and budget re-checks on fallback

**Claim:** LiteLLM's router retries a retryable failure on another deployment of the same model group, excluding the failed one. It cools a deployment down for 5 s (default) on a 429 or on > 50% failures in the current minute. It supports separate `context_window_fallbacks` and `content_policy_fallbacks` and per-exception retry policies, for example "never retry a 404". Because "budget is checked once … against the model the caller asked for", it re-checks budgets against every fallback target before trying it.
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** https://docs.litellm.ai/docs/routing; https://docs.litellm.ai/docs/proxy/reliability ("Enforce Budget on Fallbacks").
**Retrieved:** 2026-11-29T23:33:25Z
**Implication for the spec:** Fallback is a routing decision with budget and compliance consequences. Our gateway re-reserves per attempt against the target's price and re-checks eligibility per target (D7).
**Outline delta:** EXTENDS Q-30 (failover, cooldown and fallback budgeting are gateway design inputs; D7).

### F11 — Backlogs in multi-tenant asynchronous systems need protection at every layer, separate queues and age-aware draining

**Claim:** "Asynchronous services build up backlogs during outages, leading to long recovery times", and "a single queue and multitenancy are at odds with each other". Amazon's patterns: per-customer rate limits, shuffle-sharding customers onto a few of many queues, sidelining excess or old traffic to spillover queues, and message time-to-live. A 10× backlog recovers in about 10× the engagement time ("300 minutes").
**Status:** VERIFIED
**Evidence class:** E4 (engineering write-up)
**Evidence:** https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/
**Retrieved:** 2026-11-29T23:32:34Z
**Implication for the spec:** The job ready-queue is shuffle-sharded by tenant with spillover for over-rate tenants. Monitor runs that miss their slack are dropped and folded into the next window rather than run late (D12, §5.8).
**Outline delta:** CONFIRMS DI-132, DI-150.

### F12 — Exa's agentic contracts and disclosures

**Claim:**
- **DOCUMENTED (E2):**
  - The Agent API returns the run id first (`agent_run.created`, "Save the run ID as soon as the request is accepted").
  - Events of one research step share a `callId`, and `agent_run.source.added` is "a live preview" while `output.grounding` is authoritative.
  - Replay "sends the events stored at request time and then closes", and "ZDR runs do not retain events and cannot be replayed".
  - Ultra budgets: `maxCostDollars` $1–100 (default $20), `maxDurationSeconds` 300–10,800. "As a run approaches either limit, the agent stops starting new work and returns what it has found." Stop is billed "for usage up to the stop".
  - The best-practices page advises a fixed effort for predictable cost and a `budget.maxCostDollars` for `auto` and `ultra`.
- **DISCLOSED (E1):**
  - Exa Agent "divides the task into many subtasks and assigns subagents" and "uses a fusion of frontier and cost-effective models" (2026-06-16, 04_A4 #35).
  - Websets V2 usage pricing "charges for the work a search does, even when it finds few or no matches"; one search "reviewed 454 candidates to find 100 matches", another "over 6,000 candidates, but only 19 met every criterion" (2026-11-17, 04_A4 #51).

**Status:** VERIFIED (as statements; internals UNKNOWN, 09_A8 F20)
**Evidence class:** E2, E1
**Evidence:** https://exa.ai/docs/agent/quickstart.md; https://exa.ai/docs/agent/agent-ultra.md; https://exa.ai/docs/agent/best-practices.md; https://exa.ai/blog/exa-agent.md; https://exa.ai/blog/websets-v2.md (index: https://exa.ai/docs/llms.txt).
**Retrieved:** 2026-11-29T23:34:59Z (index); 2026-11-29T23:35:06Z–23:35:07Z
**Implication for the spec:** Exa's contract already separates deliverable work from charged work (usage accrues on non-matches). It already separates logged events from live previews, which our ephemeral progress ticks mirror (§5.7). It already treats budget approach as "stop starting new work", which our finish reserve makes safe (DD1). Multi-model "fusion" is consistent with routing by model class (D7).
**Outline delta:** CONFIRMS HD-7 and Q-30; EXTENDS 11_B1 §4.5 (callId grouping; preview vs authoritative grounding).

**Also read and used** (no separate finding): the WHATWG SSE section. An `id` field sets the last-event-ID buffer only when present, and authors may send a comment line "every 15 seconds or so" against proxies (https://html.spec.whatwg.org/multipage/server-sent-events.html, 2026-11-29T23:32:35Z). MCP progress values "MUST increase with each notification" (https://modelcontextprotocol.io/specification/2025-06-18/basic/utilities/progress, 23:32:35Z).

---

## 3. Interfaces

**Core entities.** *Job* (CT-047 record) · *Ledger* (typed work units per kind) · *Step* (one logical unit of work) · *Attempt* (one dispatch of a step) · *Reservation* (pending entry in a ledger) · *Controller* (per-kind decision function) · *Model class* · *Deployment* · *Quota pool* · *Event* · *Schedule*.

**Produced (provisional ids; the coordinator assigns finals):**

| Id | Interface | Producer → consumers | Key semantics |
|---|---|---|---|
| CT-047 (refined) | Canonical job model, state machine and event log | I4 → Agent, Websets, Monitors, Batch adapters | B1 D12 record plus internal fields: `controller_version`, `lease{holder, gen, expires}`, `envelope{reserved, settled, held, finish_reserve}`, `cogs{…}`, `state_version`; internal `cancelling` for every kind (surfaced only on Batch) |
| CT-I4-1 | **LLM gateway call** | I4 gateway ← H2 (Synthesize, Summarize, deep loops), I1, I2, I3, monitors | request: `model_class`, messages/tools, `max_output_tokens`, `owner{tenant, job_id \| request_id, step_id, attempt}`, `reservation_id`, `criticality`, `deadline_remaining_ms`, `compliance{zdr, region}`, `cache{segments, scope}`, `stream`. Response: output (or stream), `usage{input_uncached, cache_read, cache_write, output}`, `deployment{provider, model_version, region}`, `cost_micros@price_version`, `outcome ∈ ok \| failed_definite \| uncertain` |
| CT-I4-2 | **Budget ledger API** | I4 → controllers, gateway, tool adapters; J1 (envelope lease) | `reserve(owner, ledger ∈ billable \| cogs, amount, key) → id \| INSUFFICIENT`; `settle(id, actual ≤ reserved)`; `void(id, proof_not_sent)`; `hold(id)`; `reconcile(pool, minute)`; envelope `lease(team) / return` against J1's credit ledger |
| CT-I4-3 | **Tool-call envelope** | I4 → H2 (CT-H2-1), C6, F5, Connect providers | `{job_id, step_id, attempt, criticality = JOB \| BATCH, deadline, tenant, compliance, cost owner}`; the response's read-set token (CT-065) and result references are recorded on the step |
| CT-I4-4 | **Step record** | I4 → I1–I3, K2, K1 (lineage) | `{job_id, step_id, kind, inputs (refs), definition digest, model class, attempts[{n, deployment, outcome, usage, cogs}], selected_attempt, result_ref, read_set_tokens[], billable_units, seq_committed}` |
| CT-I4-5 | **Job event relay and stream** | I4 → SSE frontends, MCP adapter (CT-050), webhook dispatcher | logged events `(job_id, seq)` with `id`; ephemeral ticks without `id`; replay from `Last-Event-ID`; `follow` (C1) |
| CT-I4-6 | **Model-class routing policy** (versioned artifact) | I4 (K1-gated) → gateway | class → ordered deployments `{provider, model_version, region, zdr_eligible, pool, price_version}`; equivalence set; allowed downgrades; per-class step timeouts |
| CT-I4-7 | **Schedule record** | I4 ↔ I3 (monitors) | `{monitor_id, next_due, slack_s, version, single_flight}`; fire key `(monitor_id, scheduled_instant)` |
| CT-I4-8 | **COGS attribution record** | I4 → K4, J1 reconciliation, K2 | per attempt: owner, class, deployment, usage, cost, price version; hourly provider reconciliation rows and adjustments |
| CT-060 (implemented) | Webhook delivery policy | I4 dispatcher → receivers | B1 D12 numbers adopted (D11) |
| CT-076 (co-owned with I3) | Monitor window cursor | I4 scheduler ↔ I3 runs | window commits with its webhooks in one outbox transaction |

**Consumed:** CT-032 Agent API, CT-033 Websets, CT-034 imports, CT-035 Websets events, CT-036/CT-037 monitors, CT-054 Batch (adapters on CT-047); CT-045 `Idempotency-Key`; CT-043 metering event (I4 emits job-step events); CT-J1-1 AdmissionContext; CT-H2-1 ExecContext and CT-H2-6 `admit()`; CT-065 read-set token; CT-071 deny set; CT-072 KE enumeration cursor; CT-016 model gateway (self-hosted deployments, E3); CT-053 compliance profiles; CT-056 Connect registry (C2); CT-050 MCP adapter.

**Requirements on owners outside I4 (flagged for X2):**
- **H2** exposes an internal entry point that accepts CT-I4-3 at JOB or BATCH criticality, binds a read set per call, and returns the token.
- **E3** serves self-hosted LLM deployments behind CT-016 with priority levels and queue timeouts, and accepts a per-request cache salt.
- **J1** offers envelope leases (`lease/return`) on its credit ledger and accepts I4 metering events with stage keys.
- **K1** gates each model class's equivalence set per slice.
- **K4** prices `tok_*` per model class and lane, and sets the COGS envelope ratio for fixed efforts.

---

## 4. Data model (job store per region; blobs in object storage)

- **`jobs`** (sharded by `team_id`): the CT-047 record; `state ∈ accepted, queued, running, cancelling, completed, failed, cancelled, expired`; `stop_reason`; `controller_version`; `lease{holder, gen, expires_at}`; `state_version`; `envelope{lease_id, reserved, settled, held, finish_reserve}`; `caps{steps, tokens, searches, wall_s, cogs_micros, parallelism}` (values from I2's effort profiles); `price_version` pinned at admission; `event_seq`; `parent_id`; `region`; `compliance`.
- **`team_admission`** (same shard): active counts per kind (Agent ≤ 50; Websets `maxConcurrent`, `maxQueued`), idempotency entries `(team, route, key) → (body_hash, job_id, response)` retained 24 h (B1 D8).
- **`steps`**: CT-I4-4. Unique `(job_id, step_id)`. `step_id` is deterministic from the ledger position, for example `plan/3/branch/2/search/5`.
- **`attempts`**: `(job_id, step_id, n)`, deployment, `outcome ∈ ok, failed_definite, uncertain, orphan`, usage, `cogs_reservation_id`, provider request id.
- **`ledger_entries`**: `(entry_id, job_id, ledger ∈ billable | cogs, kind ∈ pending | posted | voided | held, amount_micros, key, price_version, created_seq)`. Posted ≤ pending. Resolved once (F5).
- **Kind ledgers** (typed work units; I3 owns their semantics):
  - Agent `branches` (subagent scopes) with per-branch soft caps;
  - Websets `candidates(job_id, candidate_key = entity id | canonical URL + type, stage, verdicts[], reserved, settled, lease_gen)` and `items` unique on `(webset_id, entity_key)` (DI-143, DI-144);
  - monitor `windows` (CT-076) and seen-set references.
- **`events`**: `(job_id, seq, type, data_ref, created_at)`, gap-free, written in the state-change transaction (outbox).
- **`schedules`**: CT-I4-7, indexed by `(shard, due_minute)`.
- **Blob store**: content-addressed step payloads (tool results, prompts by reference, outputs). Under ZDR, encrypted with a per-job data key (D13).
- **Gateway state** (memory plus a regional broker): per pool, mirrored provider buckets (RPM, input and output TPM), leases per node and criticality partition, cooldowns, ramp state; per deployment, health, latency histograms and price version.
- **`cogs_minutes`**: per (pool key, minute): Σ settled attempts, Σ held, the provider-reported usage when it lands, and the residual.

---

## 5. Design

### 5.1 Diagram

```
 clients ─▶ J1 gateway (keys, buckets, AdmissionContext CT-J1-1) ─▶ surface adapters (Agent · Websets · Monitors · Batch)
                                                                        │ create txn: idem key + concurrency + job row
                                                                        │ + envelope lease (J1 credit ledger) + created event
                                                                        ▼
 ┌──────────────── I4 JOB RUNTIME (per region; never inside serving frontends) ────────────────────────────────────┐
 │ job store (sharded by team, zone-replicated): jobs · steps · attempts · ledgers · events · schedules            │
 │      ▲ fenced commits (lease gen)                     │ outbox                                                   │
 │ ready queue (shuffle-sharded by tenant, spillover) ──▶ job workers: controller(job, ledgers) → actions          │
 │                                                          │ step protocol: intent+reserve ▶ dispatch ▶ settle    │
 │   scheduler (due-time table, jitter in slack) ──────────┘                                                       │
 │   event relay ─▶ SSE / replay (Last-Event-ID) · MCP adapter · webhook dispatcher (signed, at-least-once)        │
 └───────┬──────────────────────────────┬──────────────────────────────────────┬──────────────────────────────────┘
         │ tool calls CT-I4-3 (JOB)      │ LLM calls CT-I4-1                     │ envelope settle ▶ J1 · metering CT-043
         ▼                               ▼                                       
 H2 executor (own read set/call)   ┌──── LLM GATEWAY (per region; shared with H2 Synthesize/Summarize/deep) ────────┐
 C6 live fetch · F5 KE cursor      │ admit: criticality partition (interactive ≥ 0.7) · deadline · compliance filter│
 Connect providers (C2)            │ route: model class → equivalence set (K1-gated) · health · headroom · price    │
                                   │ quota: broker leases per pool · provider accounting rule · ramp pacing         │
                                   │ one retry layer · cooldown · failover in class · abort on cancel               │
                                   │ prefix discipline + tenant salt · COGS record per attempt · hourly reconcile   │
                                   └──────┬────────────────────────────┬────────────────────────────┬──────────────┘
                                          ▼ external providers          ▼ self-hosted (CT-016, E3)    ▼ async lanes (BATCH)
```

```mermaid
flowchart LR
  A[adapter create txn] --> Q[ready queue]
  Q --> W[job worker: controller]
  W -->|intent + reserve| L[(job store)]
  W -->|tool call JOB| H2[H2 executor]
  W -->|LLM call| G[LLM gateway]
  G --> P1[provider A] & P2[provider B] & SH[self-hosted via CT-016]
  H2 & G -->|result| W -->|settle + commit + event| L
  L -->|outbox| R[event relay] --> S[SSE / replay] & WH[webhooks]
  L -->|envelope settle| J1[J1 credit ledger]
```

### 5.2 The job lifecycle

1. **Create** (one transaction on the team's shard): check the idempotency key (same key and body → replay; a different body → 409); increment the kind's concurrency count (over the limit → `429 CONCURRENCY_LIMIT_REACHED`); insert the job; lease the envelope from J1 (fixed price, or `maxCostDollars`); hold the finish reserve; append `created`. Commit, then return the id. With SSE, the first frame is the created event (INV-19).
2. **Queue → run.** A worker claims the job with a lease `(holder, gen)` and runs the controller.
3. **Steps.** The controller emits step intents. Each step follows §5.3. Steps of one job run in parallel up to `caps.parallelism`.
4. **Approach a limit.** When remaining billable budget < the next step's reservation + the finish reserve, when the soft deadline is within the finish phase's p95, or when an internal cap is hit, the controller enters the **finish phase**. It starts no new exploratory steps and runs synthesis from the finish reserve. It ends `completed` with `budget_reached`, `time_limit_reached`, `iteration_limit_reached` or `token_limit_reached`.
5. **Terminal.** `completed | failed | cancelled` is absorbing. The envelope is settled to J1, unused reservations are voided, held ones stay held, the concurrency count is decremented, and the terminal event plus webhooks are written through the outbox.

### 5.3 The step protocol (CT-I4-4; atomic phases, F4)

| Phase | Transaction (one shard) | Foreign effect | Recovery if the worker dies here |
|---|---|---|---|
| P1 intent | insert step `(job_id, step_id)` (unique) + billable reservation (logical step) + COGS reservation (attempt 1), conditional on lease `gen` and a non-terminal state | — | the re-run controller finds the intent and continues at P2 |
| P2 dispatch | — | call the gateway / H2 / C6 / F5 with `(job_id, step_id, attempt)`; tools are pure reads except metering, keyed `H(jobId, stepId, unit)` | the attempt is **uncertain**: COGS reservation held; a new attempt n+1 gets its own COGS reservation; the billable reservation is unchanged |
| P3 settle | write the result blob (content address) → settle the COGS of attempt n (≤ reserved) → select the attempt → post the billable units → append the step event → outbox, conditional on lease `gen` and state | — | if P3 committed, the step is done; if not, the result blob may exist (put-if-absent) and the selection is retried by `op_id` lookup (INV-12) |

- **Selection is first-committed-wins per step key** (INV-2). Later attempts are stored as orphans and their COGS still settles.
- **Nondeterministic outputs are persisted before use** (DI-084). The controller reads the selected result only after P3, so a resumed job sees the same plan.
- **Late after a terminal or cancel event:** P3 is rejected for state. The result is kept as an orphan attempt for attribution, and nothing is billed (D5).

### 5.4 Mapping the job kinds

| Kind | Controller sketch | Ledgers | Notes |
|---|---|---|---|
| Agent run | plan step (LLM) → branches (subagents) of search / contents / read / extract steps → verification → synthesis; effort profile sets the caps | branches, steps | subagents are **branches inside one job** (one owner, one envelope, one log, `callId` = branch-step), not child jobs |
| Websets search | discover (search / KE cursor) → candidates → verify (three-valued) → items → enrich | candidates, items | façade over the Agent runtime (B1 §4.6); `count` is a target; `out_of_credits` → `canceled` with `canceledReason` (exact) |
| Monitor run | window `(r_prev, r_now]` → search → judge → compose → deliver | windows, seen-set | single-flight; a cancelled run commits no window (CT-076) |
| Batch item (C2) | one request as a job at BATCH criticality | steps | eligible for discounted async lanes (D10) |

### 5.5 How jobs call search as a tool

- **Path.** Worker → CT-I4-3 → H2's internal entry point (after `admit()` at JOB criticality, partition floor 0.05; 41_H2 D10) → the normal plan template for the requested tier. There is no job-owned retrieval path, so removal, hard filters and read-set binding are identical to interactive search (INV-4, INV-20, INV-11).
- **Read sets.** Each call binds its own read set. The token goes into the step record (B3 D5; INV-5). Websets enumeration over the KE uses a pinned cursor (CT-072, RM-KP). `CURSOR_VERSION_EXPIRED` → checkpoint, re-pin and deduplicate on entity id (B3 D10).
- **Deadlines and caps.** Each tool step has a per-call deadline (e.g., auto 5 s, deep 60 s), a per-job cap on in-flight tool calls (PROPOSED 16; ultra 32) and a per-tenant cap of ≤ 10% of the job partition (H2 D10's tenant cap).
- **Metering.** Units per B1 D6 (`agent.search`, `websets.search`, contact units), with event id `H(jobId, stepId, unit)`, so a re-dispatched step never meters twice.
- **Live fetch.** Contents with `maxAgeHours: 0` goes through C6's user-fetch identity, charged to the job, with a per-job live-fetch cap.

### 5.6 The LLM gateway pipeline (per call)

1. **Admit.** Check criticality and remaining deadline (a doomed call is rejected at dequeue, F4 of 41_H2). Filter deployments by compliance: ZDR-eligible and region-eligible only; none → typed error, never a reroute (INV-10, INV-8).
2. **Route.** Model class → equivalence set (CT-I4-6) → choose by health, quota headroom in the caller's partition, p95 latency against the deadline, and price.
3. **Reserve.** COGS reservation = (counted input tokens × input price) + (`max_output_tokens` × output price) at the deployment's pinned price version. Quota debit uses the provider's own rule (F7).
4. **Dispatch** with provider SDK retries disabled. Prefix segments are ordered for caching (D9). Streams are registered under the owner, so a cancel can abort them.
5. **Classify the outcome:** `ok`; `failed_definite` (4xx, refusal, spend cap); `uncertain` (timeout after send, connection drop, mid-stream error).
6. **Retry or fail over** (the single retrying layer): under the pool's retry budget, honouring `retry-after`; to another deployment in the equivalence set, re-reserving at its price and re-checking compliance (F10). Interactive callers get at most one failover that fits the remaining deadline.
7. **Settle and attribute.** Record usage (uncached input, cache read, cache write, output), cost and deployment on the attempt (CT-I4-8). Update quota mirrors from response headers.

### 5.7 Streaming progress and webhooks

- **Logged events** (state transitions, tool events with `callId`, sources, items, terminal) get `(job_id, seq)` in the state-change transaction and are sent with an SSE `id`.
- **Ephemeral ticks** (progress `{found, analyzed, completion, timeLeft}`, token deltas) are sent **without an `id`**, so they never move the client's replay cursor (WHATWG SSE). Exa likewise separates live previews from authoritative grounding (F12). Ticks are coalesced to ≤ 1/s per job.
- **Relay.** Per-shard outbox tailers fan out to stream frontends subscribed by `job_id`. Reconnect with `Last-Event-ID` replays from `events`, then switches to live (`follow`, C1). Plain replay closes at the stored end (exact). Keep-alive comments every ≤ 15 s (REQ-B1-60).
- **MCP** `agent_run` holds 45 s with progress heartbeats and returns `{status: running, id}`. The MCP adapter is stateless (51_J2), because the run id and events are durable here.
- **Webhooks:** D11.

### 5.8 Timers and schedules

- **Due-time table** sharded by `(shard, due_minute)`. Each shard's scheduler scans `due ≤ now + 60 s` under a shard lease.
- **Fire** creates the run job with idempotency key `(monitor_id, scheduled_instant)`, so a double scan never creates two runs (INV-16).
- **Spreading.** The start time is jittered uniformly over the monitor's remaining slack (≤ 30 min for Search Monitors, exact; the same policy is extended to Websets crons). The 00:00 herd scenario of §1 becomes ≈ 111 runs/s. The gateway pre-warms the affected pools for ramp limits (F7).
- **Single-flight:** a new scheduled run cancels a still-running predecessor (exact). A run that cannot start within its slack is skipped, and the next window covers the union (CT-076), which drops old work instead of draining a backlog (F11).

---

## 6. Deep dives (mechanism → invariant → decision)

### DD1 — Budget: two ledgers, upper-bound reservations, held uncertainty, log-ordered billing

**Mechanism.**
- **Why two ledgers.** A customer's budget is about delivered work. Our cost is about attempts. Retries, failovers and orphans cost us money but must never cost the customer (B1 D6; INV-6 "never billed twice"). Fixed-price efforts are contracts whose internal caps protect our cost, waste included (B1 §4.5). One ledger cannot express both. So:
  - **billable:** one reservation per logical step, posted once at P3;
  - **COGS:** one reservation per attempt, posted or held.
- **Upper bound by construction.** Input tokens are counted before dispatch, output is capped by `max_output_tokens`, tool and Connect calls have fixed unit prices, and the job's `price_version` is pinned at admission. Therefore posted ≤ pending on every entry (F5's rule). With conditional reservations (`remaining ≥ amount` in one shard transaction), **N parallel steps can never overspend the cap**. The proportional-scaling rule (bill the cap, scale quantities; exact) becomes a guard, not a routine event.
- **Finish reserve.** At admission, hold PROPOSED max(10% of the budget, the p95 cost of the kind's finish phase). Approaching the limit, the controller has already stopped exploring while synthesis is still funded. Exa's "stops starting new work and returns what it has found" (F12) is safe only with such a reserve.
- **Held uncertainty.** An uncertain attempt's COGS reservation is `held`. It is resolved by:
  1. the provider response, if it arrives late;
  2. reconciliation per (pool key, minute) once the provider's usage report lands (≈ 5 min, F6): residual = reported − Σ settled known attempts, distributed over that minute's held attempts up to their reservations, the rest voided.

  A hold never auto-expires into a release (DI-146).
- **Envelope lease.** The job's envelope is leased from J1's credit ledger at create, settled at terminal and at least every 60 s while running. It carries amounts and ids only (residency-safe, J1 D7). Synchronous traffic keeps J1's spend leases. Both draw on one balance (J1 D6).
- **Log-ordered billing.** Billable = units posted by steps whose P3 committed before the first terminal or cancel event in the job's log. This makes "accrued before cancellation" (exact wording) a total order instead of a race.

**Invariant.** INV-6 refined: reserve-before-dispatch on both ledgers; settled ≤ reserved; one billable post per step key; holds resolved only by evidence.
**Decision.** D3, D4.

### DD2 — Orchestration: state-derived controllers vs code replay

**Mechanism.**
- **Code replay** (F1, F2): the workflow function re-executes against its event history, and every nondeterministic result is recorded. Strengths: a natural programming model and engine-managed timers. Costs here:
  1. **History caps bind on payload.** A hard Websets search carries ≈ 60 MB of verification inputs and outputs (§1), over a 50 MB cap and far over 256 KiB per state. References fix the size, but then the bulk state lives in a ledger anyway.
  2. **Determinism across deploys.** A 3-hour Ultra run spans several deploys. Temporal itself names versioning as a reason to Continue-As-New (F1).
  3. **The customer-facing event log is a product contract** (gap-free `seq`, 19 Websets event types, 60-day retention, replay), which we must own in our schema regardless of the engine's internal history.
- **State-derived controllers:** `decide(job, ledgers, controller_version) → {start steps, enter finish, complete, fail}`, a pure function. Recovery = reload and call `decide` again. Step ids are deterministic from the ledger position, so a second `decide` after a crash proposes the same ids and the unique key rejects duplicates.
- **Cost.** One transaction per phase (F3's one write per step), ≈ 3,000/s at the design point. Versioning: `controller_version` is pinned per job. A deploy runs old controllers until their jobs drain, or migrates a job at a step boundary when the new version declares compatibility.
- **Engines stay admissible.** An off-the-shelf durable-execution engine may host the controllers if it keeps payloads by reference and lets us own the event log and ledgers (X3).

**Invariant.** INV-16 (one effect per step key), INV-12 (lease-fenced commits), INV-2 (one selected output per step key).
**Decision.** D1, D2.

### DD3 — Cancellation and stop, end to end

**Mechanism.**
1. **API.** `POST …/cancel` appends `cancel_requested` and moves the job to internal `cancelling`, then acknowledges. On a terminal job it returns the job unchanged (exact). The surface shows `cancelled` at once for Agent (exact "immediately").
2. **Fence.** Every P1 and P3 is conditional on a non-terminal state, so no new step can start after the cancel event.
3. **Propagate.** The gateway holds an owner → in-flight-streams index. On the cancel event it aborts streams and calls a provider's explicit cancel endpoint where one exists (F6). H2 calls are cancelled through ExecContext cancel ids (41_H2 D7). Child jobs (Websets searches under a Webset) receive cancel events.
4. **Settle.** In-flight attempts settle or are held as in DD1. Their units are **not billable** (log order). Results become orphans.
5. **Finish.** Append `cancelled`; void reservations; settle the envelope.

- **Stop** (high, xhigh and ultra only; exact) appends `stop_requested`. The controller enters the finish phase and ends `completed` with `stopReason: stopped`, billed up to the stop.
- **The soft deadline** is a durable timer at `maxDurationSeconds` − p95(finish).
- **Disconnects** never cancel (REQ-B1-25). MCP cancellation notifications map to nothing unless the user asks (09_A8 F15).

**Invariant.** INV-6 (work nobody wants stops being spent), terminal states absorbing (B1 D12), INV-16.
**Decision.** D5.

### DD4 — Provider quota as a shared scarce resource

**Mechanism.**
- **Pools.** Each (provider, organisation or project or workspace, model class, region) is a quota pool with its own key. We keep separate pools per criticality family and per compliance profile (ZDR, EU). That gives isolation at the provider boundary, separate usage reports for reconciliation (usage is reported per key and workspace in 1-minute buckets, F6) and separate cache scopes (F8).
- **Accounting rules differ** (F7): one provider counts `max(max_tokens, estimate)` at admission and counts failed requests. Another estimates uncached input at the start, counts output in real time and excludes cache reads. The gateway's local buckets implement the rule per pool, so they agree with the provider's view and avoid self-inflicted 429s.
- **Broker and leases.** A regional broker owns each pool's mirrored bucket and leases slices to gateway nodes per criticality partition, as J1 does with spend leases. The interactive partition is guaranteed ≥ 0.70 (PROPOSED; synchronous load is 72% of tokens). Jobs may borrow idle interactive slices, revocable within one lease period (≤ 1 s).
- **Ramp limits.** Increases are paced to ≤ one provider step per minute after low usage. Predictable surges (monitor windows, the 00:00 crons) are pre-warmed or spread (F7, §5.8).
- **Failure classes:**
  - `429 + retry-after` → drain the bucket, then back off with jitter (jobs) or fail over in class (interactive);
  - spend-cap 429 (no `retry-after`) → mark the pool exhausted for the period, page, fail over;
  - overloaded or 5xx → cooldown (5 s default in one OSS gateway, F10) and fail over;
  - `should-retry: false` and policy refusals → no retry.
- **Capacity.** §1's ≈ 56× gap means the policy artifact (CT-I4-6) must carry custom-tier contracts across ≥ 2 providers and the self-hosted lanes, with K4 deciding the weights.

**Invariant.** Interactive floors hold at contention. Quota debits never exceed leased slices. Bounded amplification: one retry layer with a per-pool budget (INV-H2-d extended).
**Decision.** D7, D8.

### DD5 — Isolation from interactive serving

**Mechanism.** Six layers:
1. **Process isolation:** job workers and the gateway's job paths never run inside H2 frontends (41_H2 D2).
2. **Retrieval:** JOB criticality with a 0.05 floor and borrowing (41_H2 D10). At the design point, 291.6 exec/s mean fits the 522 exec/s floor at peak.
3. **Model plane:** lowest priority level for job calls to the read pool (41_H2 F11).
4. **LLM quota:** partitions (DD4).
5. **Fairness between tenants:** a shuffle-sharded ready queue, per-tenant in-flight caps and a spillover queue for over-rate tenants (F11; B1 D7's concurrency limits).
6. **Backlog policy:** jobs queue rather than shed, because their contract is minutes. Monitors drop, rather than run late, past their slack. Batch is shed first (B1 D7).

**Invariant.** Proposed INV-I4-d: job work never executes in an interactive executor, and interactive floors are never borrowed by jobs at contention.
**Decision.** D6, D8.

### DD6 — What "caching" means for generative calls

**Mechanism.**
- **Prefix and KV caching cuts cost and quota without changing outputs.** Templates order segments as static instructions → tools → job-static (criteria, schema) → **tenant boundary marker** → variable (candidate evidence).
- **Arithmetic.** Writes cost 1.25× and reads 0.1× (F8), so n uses cost 1.25 + 0.1(n − 1) instead of n, which pays from the second use. A Websets search re-uses its criteria prefix about 300 times within a 5-minute TTL. If 60% of a verification's 2,000 input tokens are that prefix (PROPOSED `verify_prefix_share`), counted input falls 2.5× on a provider that excludes cache reads from ITPM.
- **Self-hosted lanes** salt per tenant (F8).
- **Response caching is excluded at C0.**
  - Generative outputs are nondeterministic ("temperature 0 is not a replay protocol", DI-084).
  - A shared answer cache leaks across tenants.
  - It would change behaviour silently (INV-8).
- **What is cached** is the job-scoped step memo keyed `H(definition digest, inputs, model-class version)`. This lets a new Websets search on the same webset reuse prior verdicts for unchanged evidence (B1 §4.6 "reuse the previous Search results"; I3 decides eligibility). It is INV-2 applied to LLM steps.

**Invariant.** INV-2; tenant scope (DI-133); INV-8.
**Decision.** D9.

---

## 7. Decisions

Every decision is **PROPOSED (E5)** inside the frozen HLD v1 frame. Each names an invariant and a failure mode.

### D1 — One durable runtime: a canonical job store with state-derived controllers over typed ledgers
**Decision:** All job kinds share one job store and state machine (CT-047). Orchestration is a per-kind controller, a pure function of the job record and its ledgers; recovery re-reads them. The contract is engine-agnostic. X3 may host controllers on an off-the-shelf durable-execution engine that keeps payloads by reference.
**Options considered:** (a) event-sourced code replay (a Temporal / Durable Functions class engine); (b) step checkpoints over a database (DBOS-style); (c) state snapshots per super-step (LangGraph-style); (d) state-derived controllers over typed ledgers; (e) queues and workers without durable orchestration.
**Why not the others:** (a) the history caps bind on Websets payloads (≈ 60 MB vs 50 MB) and determinism spans deploys on 3-hour runs; the product event log must be ours anyway (DD2). (b) is close to (d) and is acceptable as its substrate, but it replays code, so the determinism burden remains. (c) writes O(state) per step. (e) is HD-7's rejected option: no cancellation, budgets or recovery.
**Invariant:** INV-16, INV-12, terminal states absorbing.
**Failure mode:** a controller bug proposes a different step set after a deploy. *Mitigation:* `controller_version` pinned per job; migration only at a declared-compatible step boundary; a replay test per version (REQ-I4-34).
**Evidence:** F1–F3 (E4); B1 D12 (E2); DI-135, DI-174.

### D2 — The step protocol: intent + reserve → dispatch → settle + commit, lease-fenced, payloads by reference
**Decision:** §5.3. Every foreign effect has its own atomic phase. Results are persisted by content address before use. Commits are conditional on the job's lease generation and a non-terminal state.
**Options considered:** (a) dispatch, then record; (b) a single transaction around the call; (c) atomic phases with recovery points.
**Why not the others:** (a) loses the knowledge that a paid call was made if the worker dies. (b) holds a database transaction across a network call of seconds to minutes.
**Invariant:** INV-16, INV-12, INV-2.
**Failure mode:** a zombie worker commits after its lease was taken. *Mitigation:* the fenced P3 rejects it, and its result is stored as an orphan with its cost attributed.
**Evidence:** F4 (E4); B3 D12 (E5).

### D3 — Two ledgers with upper-bound reservations, a finish reserve, held uncertainty and log-ordered billing
**Decision:** DD1.
**Options considered:** (a) post-hoc metering from the usage stream; (b) one ledger charging every attempt; (c) estimated reservations (allowing overshoot); (d) two ledgers with upper-bound reservations.
**Why not the others:** (a) bounds overshoot only by the aggregation lag (J1 D6). (b) bills customers for our retries (B1 D6 iv). (c) is the failure LiteLLM warns about ("declaring less … is worse", F5).
**Invariant:** INV-6 refined; proposed INV-I4-a (log-ordered billing) and INV-I4-b (holds resolve only on evidence).
**Failure mode:** the provider's usage report never lands (an API outage). *Mitigation:* holds age into an alarm, never into a release; a manual reconciliation path; a K2 metric for held dollars.
**Evidence:** F5, F6 (E4); B1 D6, D12 (E2); J1 D6, D7.

### D4 — Job envelopes are leases from J1's credit ledger
**Decision:** At create, lease the job's envelope (fixed price or `maxCostDollars`) from J1's ledger in the home region. Reserve and settle steps locally in the job's region. Settle the envelope at terminal and at least every 60 s.
**Options considered:** (a) every step reserves in the home-region ledger; (b) local envelopes leased from the ledger.
**Why not (a):** ≈ 1,500 cross-region writes/s for EU jobs, and the job would stall whenever the home region is unreachable.
**Invariant:** INV-6; INV-10 (only amounts and ids cross regions).
**Failure mode:** the home region is unreachable at create. *Mitigation:* the create fails with 503 (not 402); running jobs continue inside their envelopes.
**Evidence:** J1 D6 (E5 over E2); B1 D6.

### D5 — Cancellation is log-first, fenced, propagated to providers, and billed by log order; stop is a finish phase
**Decision:** DD3.
**Options considered:** (a) disconnect = cancel; (b) cooperative cancel at step boundaries only; (c) log-first plus fence plus active propagation.
**Why not the others:** (a) violates REQ-B1-25. (b) lets a 3-minute in-flight generation keep spending after the cancel (F1, F6).
**Invariant:** INV-6; INV-I4-a.
**Failure mode:** a provider ignores the abort and bills the full generation. *Mitigation:* the attempt is held and reconciled as COGS, never billed to the customer.
**Evidence:** F1, F6 (E4); B1 D12 (E2); 41_H2 D7.

### D6 — Jobs reach retrieval only through H2; fan-out is capped per job and per tenant
**Decision:** §5.5.
**Options considered:** (a) a job-owned retrieval client straight to the shards; (b) the public API with a job key; (c) H2's internal entry point with JOB criticality.
**Why not the others:** (a) bypasses read-set binding, deny filters and admission (INV-11, INV-4). (b) double-counts admission and metering, and puts jobs in the interactive queue.
**Invariant:** INV-11, INV-4, INV-5.
**Failure mode:** job fan-out at 10× Websets saturates the JOB floor. *Mitigation:* per-tenant caps now; a dedicated job replica set at 10× (§10).
**Evidence:** 41_H2 D3, D10; B3 D5.

### D7 — The LLM gateway routes by model class with eval-gated equivalence, filters by compliance, and is the single retrying layer
**Decision:** §5.6 and DD4. Fallback stays inside a class's equivalence set and is recorded. A cross-class downgrade is allowed only for callers marked DEGRADABLE, with a recorded and disclosed reason. Provider SDK retries are off.
**Options considered:** (a) direct provider SDKs in each service; (b) an OSS gateway as is (F10); (c) our policy layer, possibly on an OSS data plane.
**Why not the others:** (a) scatters quotas, retries and attribution; SDK default retries double-charge silently (F6). (b) has no deadline, criticality, two-ledger or compliance semantics, and checks budgets against the requested model (F10). X3 may still use it underneath.
**Invariant:** INV-8 (no silent substitution), INV-10, INV-5 (the model version is recorded), bounded amplification.
**Failure mode:** a provider updates a model under the same name. *Mitigation:* deployments pin model versions or snapshots where offered; a K1 canary slice per class; a quality-drift alarm.
**Evidence:** F7, F8, F10 (E4); F12 (E1 "fusion"); Q-30.

### D8 — A regional quota broker with leased slices, criticality partitions and ramp-aware pacing; pools per criticality and compliance
**Decision:** DD4.
**Options considered:** (a) let providers rate-limit us (react to 429s); (b) a central per-call quota check; (c) leased slices.
**Why not the others:** (a) wastes quota on failed requests that still count (F7) and starves interactive traffic behind jobs. (b) adds a round trip to ≈ 3,950 calls/s at peak, including TTFT-sensitive Answer calls.
**Invariant:** interactive floor ≥ 0.70 at contention; debits ≤ leased slices.
**Failure mode:** the broker is partitioned. *Mitigation:* nodes run to lease expiry, then fall back to a conservative static share (≤ 50% of the last lease) and shed job calls first.
**Evidence:** F7 (E4); J1 D6 (the lease pattern); F11.

### D9 — Prefix and KV caching with tenant boundaries; a job-scoped step memo; no generative response cache at C0
**Decision:** DD6.
**Options considered:** (a) an exact or semantic response cache; (b) prefix caching only; (c) prefix caching plus a job-scoped memo.
**Why not the others:** (a) is nondeterministic, leaks across tenants and changes behaviour silently. (b) loses verdict reuse within a webset.
**Invariant:** INV-2, INV-8, DI-133.
**Failure mode:** a template change moves tenant data before the boundary and opens a timing side channel. *Mitigation:* a template lint, the cache-salt test (REQ-I4-24) and per-tenant workspaces for sensitive tenants.
**Evidence:** F8 (E4); DI-084.

### D10 — Deadline-tolerant lanes for BATCH work, never for interactive or data-retaining ZDR work
**Decision:** BATCH-criticality calls whose deadline exceeds a lane's completion window may use discounted asynchronous lanes (F9), subject to the compliance filter. Background modes that store data are excluded for ZDR tenants.
**Options considered:** (a) everything on-demand; (b) lanes for any job; (c) lanes for BATCH only.
**Why not the others:** (a) pays 30–50% more for latency nobody needs. (b) Websets and Agent users watch results stream, and lane windows (2 h, 8 h, 24 h) break that.
**Invariant:** INV-10; the ZDR profile (CT-053).
**Failure mode:** a lane request expires (`batch_expired`). *Mitigation:* re-submit on-demand at BATCH criticality, with a new reservation.
**Evidence:** F9 (E4); B1 D7.

### D11 — Event log, relay and webhooks: gap-free ids, ephemeral ticks without ids, and B1's retry schedule adopted
**Decision:**
- **Events and stream:** §5.7.
- **Webhooks** (closes OQ-043): at least once; signed per attempt; 10 s timeout; retries after 1 min, 5 min, 30 min, 2 h, 6 h and 12 h (7 attempts, ≈ 21 h), as B1 D12 proposed.
- **Per endpoint:** ≤ 8 deliveries in flight, a circuit breaker, an SSRF re-check per attempt, no redirects (exact), listable attempts, a dead-letter record after the last attempt.

**Options considered:** (a) log every progress tick; (b) poll only; (c) logged transitions plus id-less ticks.
**Why not the others:** (a) adds ≈ 1,400 events/s for data nobody replays. (b) breaks the SSE contract.
**Invariant:** INV-14, INV-16, INV-19.
**Failure mode:** a large receiver is down for a day. *Mitigation:* per-endpoint isolation (shuffle-sharded dispatch queues), backoff, dead-letter records; other tenants' deliveries are unaffected.
**Evidence:** WHATWG SSE (E4); B1 D12, F8 (E2); F11.

### D12 — Schedules: a sharded due-time table, idempotent fire keys, slack-spreading jitter, single-flight
**Decision:** §5.8.
**Options considered:** (a) one durable timer per monitor in an engine (F1: millions are possible); (b) external cron; (c) a due-time table.
**Why not the others:** (a) is viable, but it couples 10⁶ monitors to one engine's timer store and hides the herd. (b) has no idempotency or single-flight.
**Invariant:** INV-16; single-flight (B1 D12); CT-076 has no window gap.
**Failure mode:** a scheduler shard stalls. *Mitigation:* a lease handover; L5 lag alarms; fires keep their idempotent keys.
**Evidence:** F1, F11 (E4); B1 D12 (E2).

### D13 — The job store's topology, failure domains, retention and ZDR handling
**Decision:**
- **Topology:** one job store per region, sharded by `team_id` (directory overrides for large tenants), with synchronous replicas across zones (RPO 0 in region) and read-your-writes from the primary (RM-J).
- **Failover:** no cross-region job failover at C0. Region-pinned jobs are refused, not failed over (INV-10).
- **Retention (PROPOSED):** run objects until deleted (exact); events 60 days after terminal; step blobs 30 days, then references and read-set tokens only (lineage, INV-5).
- **ZDR:** no stored events (exact), outputs for 24 h (exact). Intermediate state is encrypted per job and crypto-shredded at terminal + 24 h (q_candidate 1).

**Options considered:** (a) shard by `job_id`; (b) shard by `team_id`; (c) one global store.
**Why not the others:** (a) splits the create transaction (concurrency count and idempotency key) across shards. (c) breaks INV-10 and adds cross-region round trips.
**Invariant:** INV-10, RM-J (REQ-B3-34), INV-4 (job-output redaction at read, Y2 B11).
**Failure mode:** a hot tenant overloads its shard. *Mitigation:* per-team concurrency limits already bound its load; directory-move the tenant to its own shard.
**Evidence:** B1 D12 (E2); B3 D5, D14; F3.

---

## 8. Trade-offs and alternatives (concrete technologies compared by mechanism)

| Concern | Chosen | Alternatives (mechanism) | Why chosen | Switch when | Exa (labelled) |
|---|---|---|---|---|---|
| Orchestration | state-derived controllers over typed ledgers (D1) | event-sourced code replay (Temporal-class: history 51,200 events / 50 MB; Step Functions: 25,000 events, 256 KiB, exactly-once transitions; Durable Functions: deterministic replay); DBOS-style step checkpoints; LangGraph-style super-step snapshots; plain queues | bulk state needs ledgers anyway; product event log is ours; deploy-safe 3-hour runs | X3 shows an engine that hosts our controllers with payloads by reference at lower operating cost | **UNKNOWN** (no job-runtime source public, 09_A8 F20). **DISCLOSED** (partner-written, 2025-06): the retired research endpoint used a LangGraph planner (04_A4 #15). E6: Flyte forks suggest batch orchestration (09_A8 F21) |
| Budget | two ledgers, upper-bound reservations, holds (D3) | post-hoc metering (lagging); estimate-based reservations (LiteLLM: under-declaring overshoots); single ledger | no overshoot under parallelism; never bill retries | — | **DOCUMENTED**: budgets, stop reasons, stop and cancel billed for accrued usage (F12; 11_B1 F6). **DISCLOSED**: Websets V2 charges for work done (F12) |
| Cancellation | log-first, fence, active abort (D5) | disconnect = cancel; heartbeat-delivered only (F1); notification best effort (MCP MAY ignore, F6) | spend stops; disconnect-safe | — | **DOCUMENTED**: cancel immediate, stop keeps results (F12) |
| LLM routing | model classes + equivalence sets + compliance filter (D7) | per-service SDKs; an OSS proxy's weighted routing with cooldowns and fallbacks (F10); a managed AI gateway | deadlines, criticality, two ledgers, residency | an OSS proxy accepts our policy and ledger hooks → use it as the data plane | **DISCLOSED** (2026-06): "fusion of frontier and cost-effective models"; (2025-01) inference split between own cluster and a cloud (04_A4 #8, #35) |
| Quota | broker + leased slices + per-provider accounting (D8) | react to 429s; central per-call check; static per-node quotas | failed requests still count (F7); TTFT-sensitive calls | — | **UNKNOWN** |
| Caching | prefix/KV + tenant boundary + job memo (D9) | exact/semantic response cache | nondeterminism, cross-tenant leakage, INV-8 | a deterministic, tenant-scoped function with a measured repeat rate > 15% | **UNKNOWN** |
| Async lanes | BATCH only (D10) | all on-demand; lanes for every job | 30–50% cheaper where latency is irrelevant | a provider offers minute-scale discounted lanes | **UNKNOWN** |
| Streaming | event log + relay + id-less ticks (D11) | log every tick; WebSockets; poll only | SSE is the contract; replay stays exact | — | **DOCUMENTED**: SSE first event carries the id; replay closes; ZDR no replay; previews vs authoritative grounding (F12) |
| Schedules | due-time table + jitter (D12) | engine timers (millions per worker, F1); cron | herd control, idempotent fires | — | **DOCUMENTED**: ≥ 1 h interval, ≤ 30 min slack, single-flight (11_B1 §4.7) |

---

## 9. Failure modes and drills

| # | Inject | A naive system shows | Detect (metric) | Recover | Invariant |
|---|---|---|---|---|---|
| 1 | kill a job worker mid-LLM call | the job hangs, or the call is re-run and billed twice | lease expiry; uncertain attempts/min | new lease gen; attempt n+1 with its own COGS reservation; billable unchanged | INV-16, INV-6 |
| 2 | 64 parallel steps race for the last $1 of budget | overspend | billed > cap audit | conditional reservations on one shard; upper-bound amounts; finish reserve | INV-6 |
| 3 | provider 429 storm during the interactive peak | Answer TTFT blows up behind Websets | 429s by class; partition utilisation | jobs back off; interactive keeps ≥ 0.70; failover in class | INV-I4-d |
| 4 | provider spend cap reached (429 without `retry-after`) | retry loop burns quota forever | `enforced_spend_limit` count | mark pool exhausted; page; fail over; never retry | INV-8 |
| 5 | provider outage (overloaded / 5xx) | all jobs fail | per-deployment error rate | cooldown; failover in equivalence set; if none, jobs pause and interactive fails fast with a typed error | INV-8 |
| 6 | cancel during 30 in-flight streams | spend continues for minutes | work-after-cancel tokens; abort latency | log-first cancel; fence; gateway abort + provider cancel; orphans unbilled | INV-6, INV-I4-a |
| 7 | client retries `POST /agent/runs` after a timeout | two billed runs (RK-017) | idempotent-replay count | `Idempotency-Key` in the create transaction | INV-16, INV-19 |
| 8 | lost provider response, then the provider bills it | COGS silently under-counted | held dollars; reconciliation residual | hold until the usage report; residual allocation; adjustment rows | INV-I4-b |
| 9 | SSE drop mid-run | lost or duplicated events | replay-gap test | `Last-Event-ID` replay; ticks carry no id | INV-14 |
| 10 | job-store shard primary fails over | duplicate steps after the failover | `op_id` lookups; duplicate-key rejects | synchronous replica promoted; uncertain commits resolved by `op_id` | INV-12 |
| 11 | 2×10⁵ monitors due at 00:00 | ramp-limit 429s; L5 breach | fires/s; ramp 429s | jitter inside slack; pre-warm; skip runs past slack and fold their window into the next | INV-16, CT-076 |
| 12 | a poison candidate crashes extraction | the whole Websets search fails | attempts per step | max attempts, then step `failed_definite`; the candidate is marked, the search continues | INV-8 |
| 13 | a source quoted in a stored Agent output is removed | the removed text is served from job storage | remove-then-read on outputs | redaction at read; purge of blobs (RM2) | INV-4 |
| 14 | deploy a new controller mid Ultra run | the plan diverges after resume | controller-version mix per job | versions pinned per job; migration only at compatible boundaries | INV-16 |
| 15 | a ZDR tenant's call finds no ZDR-eligible deployment | silent reroute to a retaining provider | compliance rejects | typed error; never reroute | INV-10, INV-8 |
| 16 | one tenant creates 1,000 Websets searches | other tenants' searches stall | per-tenant queue age | concurrency limits; shuffle-sharded queue; spillover | DI-132 |

---

## 10. Evolution

| Stage | What runs | What changes, and what deliberately does not |
|---|---|---|
| **v0** (X4 S3: one host) | one SQL job store, one worker process, one gateway node, one external provider plus one small self-hosted model; every contract (CT-047, step protocol, two ledgers, events, webhooks) | contracts identical from day one; broker, partitions and lanes configured off |
| **S1** (one region, multi-node) | sharded job store; worker pools per kind; broker with partitions; ≥ 2 providers; self-hosted `verify-small` on E3's plane | numbers tuned from measured step latencies and provider headers |
| **Design point** (≈ 1,500 steps/s; 9.3×10⁶ tok/s; 2 regions) | everything above; per-region job stores; compliance-filtered pools; hourly reconciliation; schedules for 10⁶ monitors | — |
| **10×** (10⁴ active Websets, ≈ 2,100 job exec/s, ≈ 20M job tok/s) | **job retrieval gets its own replica set** (4× H2's job floor otherwise); the verification lane on E3 grows to ≈ 650–1,080 GPUs; more custom provider capacity; the job store adds shards | **deliberately not:** cross-region job failover, speculative LLM calls, a generative response cache, durable H2 request DAGs |

---

## 11. Invariants upheld, and how

- **INV-6** — two ledgers; reserve before dispatch; upper-bound amounts; holds; log-ordered billing; cancel stops spend (D3–D5).
- **INV-16** — effect keys: `Idempotency-Key` (create), `(job_id, step_id)` (step), attempt and reservation ids, metering `H(jobId, stepId, unit)`, event ids, `(monitor_id, scheduled_instant)` (fires); outbox for events and webhooks.
- **INV-12** — job leases with generations; fenced P1 and P3; `op_id` lookup after a lost commit; forward-only Monitor windows.
- **INV-2** — one selected attempt per step key; persisted nondeterministic outputs; a job memo keyed on the definition and inputs.
- **INV-5** — the step record holds read-set tokens, result refs, model class and exact deployment, so every agentic output traces to its tool calls and models.
- **INV-4** — tool calls go through H2's deny filters; job-output readers redact at read; purges reach blobs.
- **INV-8** — typed stop reasons; no silent model substitution; compliance refusals are explicit; spend caps are not disguised as rate limits.
- **INV-10** — region-pinned jobs and region-eligible deployments only; envelopes move only amounts across regions.
- **INV-11** — one read set per tool call, never shared across a job.
- **INV-14** — event replay cursors; KE cursors re-pinned explicitly.
- **INV-19** — the run id is committed and returned before work.
- **INV-7** — job times on the job-store clock (`t_job`); provider usage minutes are a separate clock used only for reconciliation.

**Proposed for the register:**
- **INV-I4-a** log-ordered billing;
- **INV-I4-b** holds resolve only on evidence;
- **INV-I4-c** no silent model substitution (fallback inside the declared equivalence set, recorded);
- **INV-I4-d** job isolation (no job work in interactive executors; interactive floors not borrowed at contention);
- **INV-I4-e** controller determinism (next actions are a pure function of the job record, ledgers and controller version).

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (Agent docs, retrieved 2026-11-29; F12): run id first over SSE; replay closes; ZDR no replay; budgets stop new work near the limit; stop billed to the stop.
> - **DISCLOSED** (Exa Agent post, 2026-06-16): subagents and "a fusion of frontier and cost-effective models".
> - **UNKNOWN** (no job-runtime source public, 09_A8 F20): the engine, the ledgers, the quota handling.

---

## Open questions

1. **ZDR durability (q_candidate 1).** May a ZDR Agent run persist encrypted intermediate state during the run for crash recovery, crypto-shredded at terminal + 24 h? Exa states only that ZDR events are not retained (F12), and one provider's durable background mode stores data temporarily even under ZDR (F6). *Hedge:* yes, as D13 proposes. The alternative is memory-only ZDR runs, which fail unbilled on a worker crash.
2. **LLM capacity assumption (q_candidate 2).** The design point needs ≈ 56× one provider's top published self-serve tier. *Hedge:* assume negotiated capacity across ≥ 2 providers plus self-hosted lanes for the bulk classes (within Q-30). K4 prices the mix and X3 lists the providers.
3. **Self-hosted lane ownership and quality** (E3, K1, K4). `verify-small` and `extract-small` on E3's plane add ≈ 65–108 GPUs at the design point. K1 must gate equivalence per slice before routing shifts.
4. **Event retention for Agent runs** (B1, X2). Exa documents none. *Hedge:* 60 days after terminal (PROPOSED), run object until deleted.
5. **Finish-reserve sizing per effort** (I2). *Hedge:* max(10%, the p95 finish cost).
6. **Customer visibility of model fallbacks** (B1, X2). *Hedge:* recorded internally; an `extended`-profile notice with a count; nothing in `compat` (INV-18).
7. **The job floor at 10×** (H2, G5). A dedicated job replica set or a larger floor.
8. **Ownership of the shared gateway** (X2). I4 owns it; H2, I1 and E3 are consumers. Confirm in the contract map.

## Spec requirements emitted

1. **REQ-I4-01 (MUST)** One job store per region implements CT-047 for every job kind; surface states are adapters. *Acceptance:* mapping tests per surface and state (extends REQ-B1-22).
2. **REQ-I4-02 (MUST)** Job creation is one transaction: idempotency key, concurrency count, job row, envelope lease and the `created` event. The id is returned before any work. *Acceptance:* a crash at every point yields at most one job and one envelope; the 51st concurrent Agent run gets `429 CONCURRENCY_LIMIT_REACHED`.
3. **REQ-I4-03 (MUST)** Every paid or external step follows the three-phase protocol (§5.3), with P1 and P3 conditional on the lease generation and a non-terminal state. *Acceptance:* fault injection between every phase; the schedule-independence harness (REQ-A6-13) shows one selected output per step key.
4. **REQ-I4-04 (MUST)** Controllers are pure functions of the job record, ledgers and controller version; step ids are deterministic from the ledger position. *Acceptance:* kill the worker after every action; the resumed job proposes identical step ids and no duplicates.
5. **REQ-I4-05 (MUST)** Control records carry references, not payloads (each ≤ 4 KB). Tool results, prompts and outputs live in a content-addressed blob store. *Acceptance:* a 10⁴-candidate search keeps control records ≤ 4 KB each.
6. **REQ-I4-06 (MUST)** Each job keeps a billable ledger (one reservation and at most one post per logical step) and a COGS ledger (every attempt). *Acceptance:* a step retried 3× bills once and records 3 COGS attempts.
7. **REQ-I4-07 (MUST)** Reservations are upper bounds (input counted, output capped by `max_output_tokens`, prices pinned per job). A dispatch whose bound exceeds the remaining envelope does not start, and settled ≤ reserved on every entry. *Acceptance:* the concurrent-overspend test (REQ-A6-09) with 64 parallel steps: billed ≤ cap.
8. **REQ-I4-08 (MUST)** A finish reserve is held from admission. Approaching the budget, the soft deadline or an internal cap enters the finish phase and ends with the typed stop reason and output. *Acceptance:* one exhaustion test per stop reason (extends REQ-B1-24).
9. **REQ-I4-09 (MUST)** An attempt with an unknown outcome keeps its COGS reservation `held` until the provider response or the usage report reconciles it. Holds never auto-release. *Acceptance:* a lost-response test; the hold persists until reconciliation.
10. **REQ-I4-10 (MUST)** Billing is log-ordered: billable units are those posted by steps committed before the first terminal or cancel event. *Acceptance:* race a cancel against 20 completing steps; the invoice equals the steps with seq < the cancel seq.
11. **REQ-I4-11 (MUST)** Envelopes are leased from J1's credit ledger at create and settled at terminal and at least every 60 s. Only amounts and ids cross regions. *Acceptance:* J1's hourly reconciliation equality; a residency test.
12. **REQ-I4-12 (MUST)** Cancel commits its event before acknowledging (≤ 1 s p99). No step dispatches after it. The gateway aborts the job's in-flight calls (≤ 5 s p99), using a provider's explicit cancel where one exists. Late results are orphans. *Acceptance:* cancel during 30 in-flight steps: zero new dispatches; an abort-latency histogram.
13. **REQ-I4-13 (MUST)** Stop (high, xhigh, ultra) enters the finish phase and ends `completed` with `stopped`. *Acceptance:* a stop mid-run returns partial output (extends REQ-B1-23).
14. **REQ-I4-14 (MUST)** Job leases carry generations; a stale holder's commit is rejected and stored as an orphan. *Acceptance:* a zombie-worker test.
15. **REQ-I4-15 (MUST)** Tool calls go through H2 at JOB (or BATCH) criticality, each binding its own read set. The token, result references and metering unit are recorded on the step, with metering event id `H(jobId, stepId, unit)`. *Acceptance:* the trace audit finds no job retrieval outside H2; a re-dispatched step emits no second metering event.
16. **REQ-I4-16 (MUST)** In-flight tool and LLM calls are capped per job (PROPOSED 16; ultra 32) and per tenant (≤ 10% of the job partition). *Acceptance:* a flooding tenant stays within its cap while another tenant's job step p95 holds.
17. **REQ-I4-17 (MUST)** Job work never runs in serving frontends. Job traffic is shed before interactive traffic at every shared layer (H2 limiter, model-plane priorities, LLM quota). *Acceptance:* an overload test shows the interactive SLOs held.
18. **REQ-I4-18 (MUST)** The LLM gateway is the only egress for generative calls, synchronous and job alike. Every call carries owner, criticality, deadline, compliance, model class and reservation. *Acceptance:* an egress audit.
19. **REQ-I4-19 (MUST)** Routing is by model class. Fallback stays within the K1-gated equivalence set and is recorded. A cross-class downgrade happens only for DEGRADABLE callers, recorded and disclosed. *Acceptance:* a forced-failover test shows the recorded deployment; no cross-class substitution for CORRECTNESS callers.
20. **REQ-I4-20 (MUST)** ZDR and region-pinned calls reach only eligible deployments. Data-retaining provider modes are disabled for ZDR. With no eligible deployment the call fails with a typed error. *Acceptance:* residency and ZDR routing tests.
21. **REQ-I4-21 (MUST)** Provider quotas are tracked per pool with that provider's accounting rule, partitioned by criticality (interactive ≥ 0.70) with revocable borrowing, and updated from response headers. *Acceptance:* a replay of recorded headers shows no self-inflicted 429 at ≤ 95% of the limit.
22. **REQ-I4-22 (MUST)** After low usage, traffic to a pool rises by at most one provider step per minute, and scheduled surges are pre-warmed or spread. *Acceptance:* a cold-start surge test produces no ramp-limit 429s.
23. **REQ-I4-23 (MUST)** Only the gateway retries. Provider SDK retries are off. Retries obey a per-pool budget (PROPOSED ≤ 10%) and `retry-after`, and never apply to spend-cap, policy or `should-retry: false` responses. Interactive callers get at most one in-deadline failover. *Acceptance:* an amplification test under a failing provider.
24. **REQ-I4-24 (SHOULD)** Templates order segments static → job-static → tenant boundary → variable. Provider prompt caching is used where eligible, and self-hosted caches are salted per tenant. *Acceptance:* Websets verification cache-read share ≥ 50% in a K1 load test; a cross-tenant salt test.
25. **REQ-I4-25 (MUST)** There is no generative response cache at C0; only a job-scoped memo keyed on (definition digest, inputs, model-class version). *Acceptance:* two tenants with identical prompts never share an output.
26. **REQ-I4-26 (MUST)** Every attempt records COGS attribution (CT-I4-8), reconciled hourly against provider usage reports per pool key, with adjustment rows for differences. *Acceptance:* injected provider-side extra usage appears as an adjustment; ≥ 99.9% of COGS dollars attributed.
27. **REQ-I4-27 (MUST)** Logged events carry gap-free ids written in the state-change transaction. Ephemeral ticks carry no id. Keep-alives are sent at ≤ 15 s. Replay is by `Last-Event-ID`, and a disconnect never cancels. *Acceptance:* REQ-B1-25 and REQ-B1-60 tests, plus "ticks do not move the cursor".
28. **REQ-I4-28 (MUST, C1)** The webhook dispatcher follows D11 (7 attempts over ≈ 21 h, 10 s timeout), with per-endpoint concurrency caps and circuit breaking, an SSRF re-check per attempt, listable attempts and a dead-letter record. *Acceptance:* REQ-B1-26.
29. **REQ-I4-29 (MUST, C1)** Schedules fire from a due-time table with the idempotent key `(monitor_id, scheduled_instant)`, jittered inside the slack, single-flight, with window and webhooks committed together (CT-076). *Acceptance:* herd, overlap and no-gap-after-cancel tests (extends REQ-B1-27).
30. **REQ-I4-30 (MUST)** The job store is per region, sharded by team, synchronously replicated across zones, and gives read-your-writes. Region-pinned jobs never fail over across regions. *Acceptance:* REQ-B3-34; a zone-failover test; a residency test.
31. **REQ-I4-31 (MUST)** Job-output readers apply the current deny set: quoted content from suppressed sources is redacted, entity-scoped suppression hides items, and purges reach blobs (Y2 B11). *Acceptance:* remove-then-read on stored Agent outputs and Webset items.
32. **REQ-I4-32 (SHOULD)** Retention: run objects until deleted; events 60 days after terminal; step blobs 30 days, then references only. ZDR: no events, outputs 24 h, intermediate state crypto-shredded at terminal + 24 h. *Acceptance:* retention and shred tests.
33. **REQ-I4-33 (SHOULD, C2)** BATCH-criticality calls may use discounted asynchronous provider lanes when compliance allows, never for interactive or data-retaining ZDR work. *Acceptance:* routing tests per class; a `batch_expired` re-submit test.
34. **REQ-I4-34 (MUST)** Controller versions are pinned per job. A deploy keeps old versions until their jobs drain, or migrates at a declared-compatible step boundary. *Acceptance:* a deploy-mid-run test.

## Register deltas

### Sources
- S-I4-01 · Temporal: Workflow Execution limits · docs · durable execution · E4 · living · 2026-11-29T23:31:54Z · https://docs.temporal.io/workflow-execution/limits · read
- S-I4-02 · Temporal: Events and Event History · docs · durable execution · E4 · living · 2026-11-29T23:31:54Z · https://docs.temporal.io/workflow-execution/event · read
- S-I4-03 · Temporal: Continue-As-New · docs · durable execution · E4 · living · 2026-11-29T23:31:54Z · https://docs.temporal.io/workflow-execution/continue-as-new · read
- S-I4-04 · Temporal: Timers and Start Delays · docs · durable execution · E4 · living · 2026-11-29T23:31:54Z · https://docs.temporal.io/workflow-execution/timers-delays · read
- S-I4-05 · Temporal: Detecting Activity failures (heartbeats, cancellation) · docs · durable execution · E4 · living · 2026-11-29T23:31:54Z · https://docs.temporal.io/encyclopedia/detecting-activity-failures · read
- S-I4-06 · AWS Step Functions: Choosing workflow type · docs · workflow services · E4 · living · 2026-11-29T23:31:54Z · https://docs.aws.amazon.com/step-functions/latest/dg/choosing-workflow-type.html · read
- S-I4-07 · AWS Step Functions: Service quotas · docs · workflow services · E4 · living · 2026-11-29T23:31:54Z · https://docs.aws.amazon.com/step-functions/latest/dg/service-quotas.html · read
- S-I4-08 · Azure Durable Functions: Orchestrator code constraints · docs · durable execution · E4 · living · 2026-11-29T23:31:55Z · https://learn.microsoft.com/en-us/azure/azure-functions/durable/durable-functions-code-constraints · read
- S-I4-09 · DBOS Architecture · OSS docs · durable execution · E4 · living · 2026-11-29T23:31:55Z · https://docs.dbos.dev/architecture · read
- S-I4-10 · LangGraph: Persistence; Checkpointers · OSS docs · agent frameworks · E4 · living · 2026-11-29T23:32:33Z / 23:32:50Z · https://docs.langchain.com/oss/python/langgraph/persistence; https://docs.langchain.com/oss/python/langgraph/checkpointers.md · read (https://langchain-ai.github.io/langgraph/concepts/persistence/ returned an HTML redirect)
- S-I4-11 · Implementing Stripe-like Idempotency Keys in Postgres (Brandur Leach) · engineering write-up · API design · E4 · 2017-10-27 · 2026-11-29T23:32:33Z · https://brandur.org/idempotency-keys · read
- S-I4-12 · TigerBeetle: Two-Phase Transfers · OSS docs · ledgers · E4 · living · 2026-11-29T23:32:34Z · https://docs.tigerbeetle.com/coding/two-phase-transfers/ · read
- S-I4-13 · Amazon Builders' Library: Avoiding insurmountable queue backlogs · engineering write-up · queues · E4 · undated · 2026-11-29T23:32:34Z · https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/ · read
- S-I4-14 · WHATWG HTML: Server-sent events · spec · streaming · E4 · living · 2026-11-29T23:32:35Z · https://html.spec.whatwg.org/multipage/server-sent-events.html · read
- S-I4-15 · MCP spec 2025-06-18: Cancellation · spec · agent protocols · E4 · 2025-06-18 · 2026-11-29T23:32:35Z · https://modelcontextprotocol.io/specification/2025-06-18/basic/utilities/cancellation · read
- S-I4-16 · MCP spec 2025-06-18: Progress · spec · agent protocols · E4 · 2025-06-18 · 2026-11-29T23:32:35Z · https://modelcontextprotocol.io/specification/2025-06-18/basic/utilities/progress · read
- S-I4-17 · Anthropic: Rate limits · provider docs · LLM APIs · E4 · living · 2026-11-29T23:33:23Z · https://docs.claude.com/en/api/rate-limits.md · read
- S-I4-18 · Anthropic: Prompt caching (incl. price table) · provider docs · LLM APIs · E4 · living · 2026-11-29T23:33:24Z · https://docs.claude.com/en/docs/build-with-claude/prompt-caching.md · read
- S-I4-19 · OpenAI: Rate limits guide · provider docs · LLM APIs · E4 · living · 2026-11-29T23:33:24Z · https://platform.openai.com/docs/guides/rate-limits · read
- S-I4-20 · OpenAI: Prompt caching guide · provider docs · LLM APIs · E4 · living · 2026-11-29T23:33:24Z · https://platform.openai.com/docs/guides/prompt-caching · read
- S-I4-21 · OpenAI: Background mode guide · provider docs · LLM APIs · E4 · living · 2026-11-29T23:33:24Z · https://platform.openai.com/docs/guides/background · read
- S-I4-22 · OpenAI: Batch API guide · provider docs · LLM APIs · E4 · living · 2026-11-29T23:33:24Z · https://platform.openai.com/docs/guides/batch · read
- S-I4-23 · LiteLLM: Routing · OSS docs · LLM gateways · E4 · living · 2026-11-29T23:33:25Z · https://docs.litellm.ai/docs/routing · read
- S-I4-24 · LiteLLM: Fallbacks (reliability) · OSS docs · LLM gateways · E4 · living · 2026-11-29T23:33:25Z · https://docs.litellm.ai/docs/proxy/reliability · read
- S-I4-25 · LiteLLM: Budgets and rate limits · OSS docs · LLM gateways · E4 · living · 2026-11-29T23:33:25Z · https://docs.litellm.ai/docs/proxy/users · read
- S-I4-26 · vLLM: Automatic prefix caching (design) · OSS docs · model serving · E4 · living · 2026-11-29T23:33:25Z · https://docs.vllm.ai/en/latest/design/prefix_caching.html · read
- S-I4-27 · Anthropic: Streaming messages · provider docs · LLM APIs · E4 · living · 2026-11-29T23:35:36Z · https://docs.claude.com/en/docs/build-with-claude/streaming.md · read
- S-I4-28 · Anthropic: Errors (retries, request ids) · provider docs · LLM APIs · E4 · living · 2026-11-29T23:35:37Z · https://docs.claude.com/en/api/errors.md · read
- S-I4-29 · Anthropic: Usage and Cost API · provider docs · LLM APIs · E4 · living · 2026-11-29T23:35:53Z · https://docs.claude.com/en/api/usage-cost-api.md · read
- S-I4-30 · Exa docs index (`llms.txt`) · docs index · Exa · E2 · rolling · 2026-11-29T23:34:59Z · https://exa.ai/docs/llms.txt · read (used to locate pages)
- S-I4-31 · Exa Agent quickstart · docs · Exa · E2 · rolling · 2026-11-29T23:35:06Z · https://exa.ai/docs/agent/quickstart.md · read
- S-I4-32 · Exa Agent best practices · docs · Exa · E2 · rolling · 2026-11-29T23:35:06Z · https://exa.ai/docs/agent/best-practices.md · read
- S-I4-33 · Exa Agent Ultra · docs · Exa · E2 · rolling · 2026-11-29T23:35:06Z · https://exa.ai/docs/agent/agent-ultra.md · read
- S-I4-34 · Introducing Exa Agent · post · Exa · E1 · 2026-06-16 (04_A4 #35) · 2026-11-29T23:35:06Z · https://exa.ai/blog/exa-agent.md · read
- S-I4-35 · Websets V2 · post · Exa · E1 · 2026-11-17 (04_A4 #51) · 2026-11-29T23:35:07Z · https://exa.ai/blog/websets-v2.md · read
- (fetched, not cited) Exa Agent Ultra post · https://exa.ai/blog/exa-agent-ultra.md · 2026-11-29T23:35:07Z · no relevant statement found by the targeted read

### Claims (load-bearing; provisional ids)
- CL-I4-1 · Temporal history ≤ 51,200 events or 50 MB (warn 10,240 / 10 MB); ≤ 2,000 pending activities per execution; cancellation reaches activities only via heartbeats · E4 · durable execution · living · VERIFIED · S-I4-01, S-I4-02, S-I4-05
- CL-I4-2 · Step Functions Standard: exactly-once transitions, 1 year; Express: at-least-once / at-most-once, 5 min; 25,000 events; 256 KiB payloads · E4 · living · VERIFIED · S-I4-06, S-I4-07
- CL-I4-3 · Step-checkpoint durability costs one database write per step (+2 per workflow); vendor rule of thumb ≈ 1,000 steps/s per Postgres vCPU · E4 (vendor-reported) · living · VERIFIED · S-I4-09
- CL-I4-4 · Two-phase transfers post ≤ the pending amount, resolve once, and fail pessimistically · E4 · living · VERIFIED · S-I4-12
- CL-I4-5 · A2-181 re-derived: a client abort or cancel notification does not prove remote work or billing stopped; provider usage appears ≈ 5 min after completion; SDKs retry by default · E5 over E4/E2 · agentic · 2026-11-29 · VERIFIED (re-derived) · S-I4-05, S-I4-15, S-I4-21, S-I4-28, S-I4-29; promotes CL-230 / A2-181
- CL-I4-6 · One provider's top self-serve tier: 10M ITPM / 2M OTPM per model class, $200k/month spend cap; cache reads excluded from ITPM; ramp limits; spend-cap 429 without `retry-after` · E4 · LLM APIs · retrieved 2026-11-29 · VERIFIED · S-I4-17
- CL-I4-7 · Another provider counts max(max_tokens, estimate) toward limits and counts failed requests · E4 · living · VERIFIED · S-I4-19
- CL-I4-8 · Prefix caching: reads 0.1×, writes 1.25× / 2×, minimums 512–4,096 tokens, ZDR-eligible (one provider); from a 1,024-token prefix in implicit mode, up to 95% off, ZDR-compatible (another); `cache_salt` isolation (vLLM) · E4 · living · VERIFIED · S-I4-18, S-I4-20, S-I4-26
- CL-I4-9 · Discounted asynchronous lanes: 50% / 24 h batch; 30–40% for 2 h / 8 h background windows; background mode stores data temporarily under ZDR · E4 · living · VERIFIED · S-I4-21, S-I4-22
- CL-I4-10 · Exa Agent: run id first; replay closes; ZDR no replay; budgets stop new work near limits; stop billed to the stop; subagents and multi-model "fusion" · E2/E1 · agentic · 2026-06-16; retrieved 2026-11-29 · VERIFIED · S-I4-31, S-I4-33, S-I4-34
- CL-I4-11 · Design point: ≈ 1,500 job steps/s, ≈ 3,000 job-store tx/s; 72% / 28% sync / job split of 9.26M LLM tok/s; ≈ 56× one top self-serve tier · E5 · I4 · 2026-11-29 · PROPOSED · this note
- CL-I4-12 · Self-hosted verification ≈ 65–108 H100s (≈ $0.33–0.54M/month) vs ≈ $2.4–5.3M/month at a listed $1/MTok small-model rate · E5 on E4 · I4/K4 · 2026-11-29 · PROPOSED · this note

### Glossary
- **Step:** one logical unit of job work with a stable key `(job_id, step_id)`; billed at most once.
- **Attempt:** one dispatch of a step; each has its own COGS reservation.
- **Uncertain attempt / hold:** an attempt whose outcome is unknown; its reservation is held until evidence resolves it.
- **Orphan attempt:** a result committed after its step was selected, or after a terminal or cancel event; stored and attributed, never billed.
- **Billable ledger / COGS ledger:** what the customer owes / what we spend.
- **Envelope:** a job's budget, leased from J1's credit ledger.
- **Finish reserve:** budget and time held back from admission for the finish phase.
- **Log-ordered billing:** billability decided by commit order relative to the cancel or terminal event.
- **Controller:** a per-kind pure function from job state and ledgers to next actions.
- **Model class / equivalence set:** a capability tier / the K1-gated deployments that may serve it interchangeably.
- **Quota pool:** a provider-side rate-limit scope (organisation, project or workspace × model class × region) mirrored by the broker.
- **Ephemeral tick:** an SSE event without an `id`, outside the replayable log.
- **Alias:** Exa's "subagents" ≈ our branches inside one job.

### Contracts
- CT-047 refined (internal fields; internal `cancelling` for every kind) · I4 → adapters.
- CT-I4-1 LLM gateway call · I4 ← H2, I1, I2, I3, monitors · new.
- CT-I4-2 Budget ledger API (+ envelope lease against J1's ledger) · I4 → controllers, gateway; J1 · new; extends CT-043 usage.
- CT-I4-3 Tool-call envelope · I4 → H2 (CT-H2-1), C6, F5, Connect · new.
- CT-I4-4 Step record · I4 → I1–I3, K1, K2 · new.
- CT-I4-5 Job event relay and stream · I4 → SSE frontends, CT-050, dispatcher · refines CT-032 events.
- CT-I4-6 Model-class routing policy artifact · I4 (K1 gate) → gateway · new.
- CT-I4-7 Schedule record · I4 ↔ I3 · new.
- CT-I4-8 COGS attribution record · I4 → K4, J1, K2 · new.
- CT-060 webhook delivery policy · numbers adopted (closes OQ-043).
- Consumer requirements: to H2 (internal entry point, JOB/BATCH criticality, token returned); to E3 (CT-016 self-hosted LLM lanes with priority, queue timeout, cache salt); to J1 (envelope leases; job metering events with stage keys).

### Invariants
- **INV-6 refined:** two ledgers; settled ≤ reserved by construction; one billable post per step key; holds resolve only on evidence. Test: REQ-I4-06/07/09.
- **INV-I4-a (new) Log-ordered billing.** Test: REQ-I4-10.
- **INV-I4-b (new) Holds resolve only on evidence.** Test: REQ-I4-09.
- **INV-I4-c (new; refines INV-8) No silent model substitution.** Test: REQ-I4-19.
- **INV-I4-d (new) Job isolation.** Test: REQ-I4-17.
- **INV-I4-e (candidate) Controller determinism.** Test: REQ-I4-04.
- **INV-19 confirmed** (run-id-first) by REQ-I4-02.

### Conflicts
- CF-I4-1 · B2 counts all agentic LLM work as unpriced tokens ("not GPUs", 13_B2 header), but this note proposes self-hosting the bulk verification class on E3's plane (≈ 65–108 GPUs) · K4 decides the mix; E3 sizes the lane · X2.
- CF-I4-2 · H2 D11 says model calls "are not retried; they fall back" vs the gateway's in-class failover · reconciled: the gateway's single failover *is* the fallback, inside the remaining deadline; no other layer retries · X2 to fold the wording.
- CF-I4-3 · B1 D12 makes `cancelling` visible on Batch only; this note uses it internally for every kind · no wire change (adapter mapping) · X2 confirms.

### Open questions
- OQ-I4-1 ZDR durable intermediate state (q_candidate 1) · OQ-I4-2 LLM capacity assumption (q_candidate 2) · OQ-I4-3 self-hosted lanes (E3, K1, K4) · OQ-I4-4 Agent event retention (B1, X2) · OQ-I4-5 finish reserve per effort (I2) · OQ-I4-6 fallback visibility (B1, X2) · OQ-I4-7 the job floor at 10× (H2, G5) · OQ-I4-8 gateway ownership (X2).
- OQ-043 (webhook retry numbers) · **closed** by D11; owner I4 (J1's recommendation adopted).

### Risks
- RK-I4-1 · Provider capacity at the design point (≈ 56× one top self-serve tier) · high/high · multi-provider custom capacity, self-hosted lanes, partitions · I4, K4, X3.
- RK-I4-2 · Reconciling uncertain attempts against minute-aggregated usage is imprecise when many holds share a pool-minute · medium/low · residual allocation; separate pools per criticality; per-request ids when a provider offers per-request usage · I4, J1.
- RK-I4-3 · A provider changes model behaviour under a stable name · medium/medium · pinned versions or snapshots; K1 canary per class · I4, K1.
- RK-I4-4 · A timing side channel through shared provider prompt caches across our tenants · low/medium · tenant boundary marker; per-tenant workspaces for sensitive tenants; salts on self-hosted lanes · I4, K3.
- RK-I4-5 · Monitor herds trigger ramp-limit 429s · medium/medium · jitter in slack; pre-warm · I4.
- RK-I4-6 · Controller version skew across 3-hour runs · medium/medium · pinned versions; compatibility declarations; replay tests · I4.
- Updates: RK-017 mitigated (REQ-I4-02); RK-031 (LLM cost dominates) partly mitigated by self-hosted bulk lanes, caching and lanes; K4 still prices.

### Design inputs (proposed `assumptions.csv` rows; REQ-B2-02)
- New: `agent_llm_calls_per_run` 50 · `monitor_llm_calls_per_run` 2 · `deep_lite_llm_calls` 3 · `deep_llm_calls` 8 · `job_steps_other_per_s` 100 · `job_tx_per_step` 2 · `job_peak_factor` 2 · `job_event_bytes` 1,000 · `job_events_per_step` 1.3 · `step_blob_bytes_tool` 20,000 · `step_blob_bytes_llm` 2,000 · `step_blob_retention_days` 30 · `job_event_retention_days` 60 · `llm_call_duration_s` 3 · `verify_model_params` 8×10⁹ · `verify_mfu` 0.30 · `verify_prefix_share` 0.6 · `llm_quota_interactive_floor` 0.70 · `llm_retry_budget` 0.10 · `finish_reserve_frac` 0.10 · `job_tool_concurrency_cap` 16 (ultra 32) · `webhook_attempts` 7 · `webhook_timeout_s` 10 · `monitor_spread_window_s` 1,800 (all E5, this note).
- To E3: self-hosted `verify-small` / `extract-small` LLM lanes behind CT-016 (≈ 65–108 H100s at the design point), priority levels, queue timeouts, cache salt.
- To H2: CT-I4-3 entry point; JOB/BATCH criticality; recheck the 0.05 job floor at 10× Websets.
- To J1: envelope leases; job-step metering with stage keys; COGS export for margin monitoring.
- To I1/I2/I3: the step protocol, finish reserve, caps, branches as subagents, the job memo for verdict reuse.
- To K1: an equivalence gate per model class; a cache-read-share load test.
- To K2: metrics for held dollars, orphan attempts, step queue age, 429s by cause and class, abort latency, reconciliation residual.
- To K4: price `tok_*` per model class and lane; self-host vs external; COGS envelope ratio for fixed efforts.
- To X3: durable-execution engines and LLM gateway data planes as compared options.
- A2-181 / CL-230 · status → re-derived (E5) in 45_I4 F6.
