# ADR-045: Job-runtime limits, identities and sizing

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-I4-15, REQ-I4-16 (amended here), REQ-I4-18, REQ-I4-19, REQ-I4-23, REQ-I4-32 (amended here), REQ-J1-18 (amended here), REQ-J1-20, REQ-J2-07 (amended here), REQ-I1-13, REQ-I3-32, REQ-X1c-19; INV-16, INV-140, INV-141, INV-10, INV-6
- **Spec:** Part X (agentic products: the durable runtime and the LLM gateway); Part II (requirements and capacity: the sizing rows, via ADR-054); Part III (contracts map: CT-043, CT-047, CT-252, CT-270, CT-275)

## Context

The agentic notes were written in parallel. Each had to assume some parameters of the shared runtime, and Y9 and 58_X1 list where they disagree or left a parameter open:

- **In-flight caps (Y9 X-1).**
  - `45_I4` REQ-I4-16 caps in-flight tool **and** LLM calls per job at 16 (32 for ultra).
  - `48_I3` D15 allows ≤ 16 tool calls and ≤ 32 verifications in flight per search, and I3's throughput NFR of ≥ 1.5 candidates/s per search rests on it.
  - Walk c ran with up to 48 calls in flight (X1c §6).
- **The metering id for a job step is defined twice (X1-G-41 = CF-227; X1c-G-19).**
  - I4 uses `H(jobId, stepId, unit)` (REQ-I4-15).
  - J1's CT-043 refinement uses `H(source, requestId | jobId, stage, seq)`, and its aggregator "keeps the highest stage per request", which, applied per `jobId`, could collapse a job's step events into one (`50_J1` D7).
- **Who owns the LLM gateway (OQ-293).** I4 assumed it does (`45_I4` OQ 8). Y9 §9.2 recommends closing it that way.
- **Fallback visibility (OQ-291).** I4's hedge: record internally, add an `extended` notice with a count, and nothing in `compat` (`45_I4` OQ 6).
- **Agent event retention (OQ-289).** Exa documents none. I4's hedge is 60 days after terminal (`45_I4` OQ 4).
- **Durable intermediate state under ZDR (OQ-286, an operator question).**
  - `45_I4` D13 proposes encrypted per-job intermediate state, crypto-shredded at terminal + 24 h.
  - `54_K3` D6 changes the terminal hold to **10 minutes**, Exa-exact (S-561), which replaces I4's 24 h and J2's ≤ 1 h. That proposal also resolves CF-196 and CF-197.
- **Sizing rows.**
  - **Agent (CF-139, Y9 X-4).** B2 and I4 assume 40 executions and 50 LLM calls per run, and 360 concurrent runs. I2's effort mix derives 23 executions, 36 calls and 234 concurrent runs (tokens agree within 5%).
  - **Answer (CF-137, Y9 X-11).** B2's `answer_tokens` = 6,500 and one execution per request, against I1's alias mix: ≈ 7,700 tokens and 1.9 executions (DI-356, DI-357).
  - **Monitors (Y9 X-19).** I4 assumes 2 LLM calls on every run (≈ 23 calls/s). I3 makes zero calls on the ≈ 70% of runs that are empty (≈ 7 calls/s; DI-384 vs DI-385).

**Items disposed here:** Y9-X1, X1-G-41, CF-227, OQ-293, OQ-291, OQ-289, OQ-286, CF-139, Y9-X4, Y9-X19, CF-137, Y9-X11. **Ratified, not counted:** CF-196, CF-197 (the 10 min ZDR terminal hold).

Evidence class: E5 over the notes `45_I4` (§1, D6–D9, D13), `48_I3` (§1, D15, DD4), `46_I1` (§1.2), `47_I2` (§1.2–§1.3), `50_J1` (D7) and `54_K3` (D6, over Exa's E2 text S-561).

## Decision

**1. Per-kind in-flight caps (Y9 X-1).** CT-047's per-kind limits, and CT-252 for Agent efforts, carry **separate** caps on tool calls and on LLM calls in flight per job. **REQ-I4-16 is amended** from one cap on tool and LLM calls together to the table below. The per-tenant cap is unchanged: ≤ 10% of the job partition (REQ-I4-16; `41_H2` D10).

| Job kind | Tool calls in flight | LLM calls in flight | Basis |
|---|---|---|---|
| Agent, `minimal` … `xhigh`, `auto` | 16 | 16 | `45_I4` REQ-I4-16 |
| Agent, `ultra` (and the C2 `max` beta, ADR-047) | 32 | 32 | `45_I4` REQ-I4-16 |
| Websets search | 16 | 32 | `48_I3` D15. Throughput NFR ≥ 1.5 candidates/s |
| Websets enrichment, import, monitor run | 16 | 16 | until I3 sets kind-specific values (the enrichment controller has its own cap, `48_I3` D1) |

The per-job maximum is the sum of the two columns, for example 48 for a Websets search, as walk c observed. The cancel abort bound (ADR-044) is sized on that sum.

**2. One step metering id (X1-G-41, CF-227).**
- **Job steps.** `eventId = H(source = I4, jobId, stepId, unit)` (REQ-X1c-19). A re-emitted step produces the same id, so it dedupes (INV-16).
- **Synchronous requests.** `eventId = H(source = gateway, requestId, stage, seq)` stays.
- **Stage collapse.** "Keep the highest stage per request" (`final` over `partial`) applies **only** to `source = gateway`, never to a `jobId`.
- **REQ-J1-18 and CT-043 are amended** to state both formulas and the scope of the collapse. A 200-step job meters 200 distinct events, and a cancel mid-job meters exactly the steps before the cancel `seq`.

**3. The LLM gateway's owner (OQ-293: closed).**
- **I4 owns** the LLM gateway (CT-270) and its model-class routing policy (CT-275, K1-gated).
- **Callers:** H2 (through I1's engine and the deep loops), I1, I2, I3 and the monitors.
- **E3's self-hosted lanes** (behind CT-016) are a *backend* the gateway routes to. E3 is not a co-owner.
- The gateway is the only egress for generative calls, synchronous and job alike (REQ-I4-18).

**4. Fallback visibility (OQ-291).**
- **In-class failover** inside the K1-gated equivalence set (INV-140) is always recorded: the deployment on CT-277, and the SynthesisRecord for synthesis calls.
- **Where customers see it:**
  - `extended` discloses it: CT-251's `MODEL_FALLBACK` notice on synchronous responses, and on jobs a `fallbacks{count, classes}` field on the job object;
  - `compat` shows nothing (INV-18).
- **Cross-class downgrades** happen only for DEGRADABLE callers and are always disclosed, in `extended` (REQ-I4-19). Answer synthesis never changes class (REQ-I1-18).

**5. Event retention (OQ-289).**
- **Agent:** run objects are kept until deleted (exact). Run events are kept **60 days after terminal**, the same as Websets' exact 60 days. Step blobs are kept 30 days, then only references and read-set tokens (INV-5).
- **ZDR:** no stored events (exact).
- These are PROPOSED values that `45_I4` D13 and REQ-I4-32 already carry. This ADR closes the open question on them.

**6. ZDR terminal hold, and durable intermediate state (OQ-286: G2 working default; CF-196 and CF-197 ratified).**
- **Terminal hold.** A ZDR job's output is readable while the job runs and for **10 minutes** after it reaches a terminal state. It is then crypto-shredded (`54_K3` D6; current Exa text per Q-20).
- **Intermediate state (working default; G2 ratifies OQ-286).** A ZDR job may persist encrypted per-job intermediate state for crash recovery. It is crypto-shredded at terminal + 10 min.
- **REQ amendments.** REQ-I4-32 and REQ-J2-07 change their holds (24 h and ≤ 1 h) to 10 min.
- **Under the alternative,** memory-only ZDR runs, a worker crash fails the run unbilled (`45_I4` OQ 1).

**7. Sizing rows.** These go to ADR-054 as DI deltas, under Q-41(c). This ADR does not edit the worksheet.
- **Agent (CF-139, Y9 X-4).**
  - Keep B2's capacity values: 40 executions, 50 LLM calls and 360 concurrent runs. They are the conservative sizing.
  - Add `agent_effort_mix` (DI-368).
  - The worksheet shows I2's derived values beside them: 23 executions, 36 calls, 234 concurrent runs, 46 exec/s and 72 calls/s (`47_I2` §1.3).
  - Capacity follows the larger value until K1 measures the mix.
- **Answer (CF-137, Y9 X-11).** Adopt DI-356 and DI-357:
  - per-alias `answer_tokens` 3,250 / 6,400 / 14,300 / 33,500, mean ≈ 7,700;
  - `answer_exec_per_req` 1 / 1 / 5 / 15, mean 1.9;
  - which gives `exec_answer` ≈ 274 exec/s on the interactive and deep partitions (`46_I1` §1.2).
- **Monitors (Y9 X-19).**
  - Replace DI-385's `monitor_llm_calls_per_run` = 2 with `monitor_llm_calls_per_nonempty_run` = 2.
  - Pair it with DI-384's `monitor_nonempty_fraction` = 0.3, because empty runs make zero LLM calls (REQ-I3-26).
  - Result: ≈ 7 calls/s, against ≈ 23 (Y9 §6.8).

## Consequences

**Good.**
- I3's throughput NFR and I4's isolation caps no longer contradict each other. The cancel bound is sized on the real in-flight count.
- One metering identity per effect class. INV-16 holds on walk c, and the hourly J1–I4 reconciliation compares like with like (REQ-J1-22).
- The LLM gateway has one owner in the contract map. E3's role is unambiguous.
- Fallbacks are auditable and never leak into `compat`.
- The ZDR hold matches Exa's current text. One number replaces three.
- The worksheet gets one Agent line with its derived alternative visible, one Answer line, and a Monitor line ≈ 3× smaller.

**Costs and risks.**
- The Websets search's LLM cap of 32 doubles its per-job LLM concurrency against I4's original cap. The per-tenant cap (≤ 10% of the job partition) still bounds tenant concentration (RK-174).
- Keeping B2's Agent values over-provisions if I2's mix is right, by ≈ 35% on concurrent runs. That is accepted until K1 measures the mix.
- Durable ZDR intermediate state is a stored artefact under ZDR, even though it is encrypted and shredded at 10 min. That is why OQ-286 stays a G2 item.

**Hand-offs.** ADR-054 takes point 7. ADR-066 takes the names (`monitor_llm_calls_per_nonempty_run`, and the two `verify_*` rows of CF-149).

## Alternatives considered

- **One combined cap of 32** for every kind. Agent tool fan-out would double without need.
- **One combined cap of 16.** It breaks I3's throughput NFR.
- **J1's metering formula for job steps.** Its `seq` dedupes a re-emission only if `seq` is the step's commit `seq`, and the stage collapse can merge distinct steps.
- **One formula for both lanes** (I4's). Synchronous SSE streams need `stage` for `11_B1` D6(vi)'s per-stage billing.
- **E3 co-owning the gateway.** It splits quota, retry and compliance policy across two owners (`45_I4` D7).
- **Fallbacks visible in `compat`.** It widens closed schemas (INV-18).
- **Fallbacks never disclosed.** It hides a model change from callers who opt into `extended` (INV-8).
- **24 h or 1 h ZDR holds** (I4, J2). Both contradict Exa's documented 10 minutes (`54_K3` D6).
- **Re-size Agent capacity down to I2's derivation now.** It risks under-provisioning before K1 measures the effort mix.

## Revisit trigger

- K1 measures the Agent effort mix. Re-size to the measured values in ADR-054's next regeneration.
- G2 rules OQ-286 the other way, which makes ZDR runs memory-only.
- A delta round (Q-20) finds that Exa changed its ZDR output-retention text.
- A Websets search at 32 LLM calls in flight breaches the job-floor share (H2 D10) or the per-tenant cap in a load test.
- A billing-provider or reconciliation incident traces to an `eventId` collision.

- **Amended by:** ADR-077 (X9, tenant-private corpora): ZDR teams may hold tenant corpora as an explicit retention contract (content class `tenant_corpus`, corpus stores only, until deleted); queries over corpora stay ZDR.
