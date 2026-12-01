# 41_H2 — Request execution runtime and latency engineering

**Stream:** H (retrieval, ranking and serving)
**Ledger rows covered:** H2 (HD-5). Also re-derives A2-150 (the P1 LEAD assigned to H2: request, materialisation and job lifecycles are distinct), answers Y2 §9.3 R4 (result-cache TTL and hit rate), and discharges the H2 items handed over by B1 D7, D9, D15, B2 D7, D10, B3 D4–D7, D11, B4 D10, REQ-A6-10, RK-029, RK-036, RK-038 and RK-044.
**Researched:** 2026-11-29 (sources fetched 2026-11-29T23:07:52Z–23:12:26Z; written from 2026-11-29T23:19:33Z)
**Author:** claude-opus-5-5 (row worker, common brief v3, effort xhigh)
**Depends on notes:** 13_B2 + `docs/design/capacity/` (dep), 14_B3 (dep); also read: Y2 (HLD v1, frozen frame), 11_B1, 12_B4, 01_A7, 03_A3, 04_A4, 07_A2, 08_A6. No W2 upstream note exists yet (H1, G5, E3, J1, I4 are proceeding in parallel), so the interfaces to them are stated as assumptions and flagged for X2.
**Confidence overall:** high on the mechanisms (each rests on ≥ 2 source families: E4 papers and docs, OSS code and Exa's E1 disclosure) and on the invariants (they compose B3's frozen rules); medium on every number (E5 arithmetic over the B2 worksheet, whose shard-latency distribution is unmeasured); the stage caps and the partiality SLO are PROPOSED starting values for K1/K2 to tune.

> **How to read this note.** §0 states what the runtime owes and to whom. §1 holds the numbers (worksheet ids in backticks). §2 holds the findings fetched in this row (F1–F12). §3–§5 give the interfaces, the data model and the design, including the per-tier latency budgets. §6 has five deep dives (mechanism → invariant → decision). §7 holds the decisions D1–D12. §8–§11 cover trade-offs, failure drills, evolution and the invariants upheld. A non-normative reference-product note and the four required closing sections follow. No paid calls were made (spend $0).

## Verdict

1. **One executor runs every interactive request as a typed, versioned plan, bound to one read set at admission.** H1's routing policy (CT-062) yields a plan template. H2 type-checks it at release time, instantiates it per request and executes it with demand-driven parallelism, per-node deadlines, memoisation, interest-counted cancellation and a span at every node. Every remote call goes through the executor, so nothing escapes cancellation, deadlines or tracing (D1; F1).
2. **The request DAG is deliberately not durable.** It is a pure read under a ≤ 90 s deadline, so per-node retry is in memory and a crash costs one client retry. Durable work belongs to I4 jobs, and derived data to E2. That re-derives A2-150 (D2).
3. **The fan-out tail is the central number.** About 47 shard RPCs per execution means only 62.6% of executions see every shard within its own p99 (`p_all_shards_on_time`). Hedging a straggler at its p95 on another replica that holds the same release lifts this to ≈ 91–98% under independent slowness for ≈ 5% more shard RPCs (24k/s at peak). Correlated slowness is handled differently, by coverage accounting, partial results and probation (DD1, D5; F3).
4. **Degradation is a lattice, not a timeout.** Correctness nodes (binding, hard filters, suppression, region and tenant checks, lite's allow-list) fail closed. Recall and quality nodes (a shard, an optional generator, the heavy reranker, highlights) each declare a fallback and a disclosed reason. `PARTIAL_RESULTS` carries the reasons and a coverage estimate, and a **partiality SLO** caps how often it may fire (D6).
5. **Deadlines are absolute at ingress, remaining-duration on the wire, and capped per stage.** For every plan the sum of stage caps plus the maximum queue wait fits inside the tier deadline (lite 790 ms ≤ 1 s; auto 3,320 ms ≤ 5 s), so a stage overrun can degrade a response but never breach the contract deadline (D4, §5.4).
6. **Cancellation is interest-counted.** A memoised node shared by several consumers (the query embedding feeds the H1 exemplar classifier, three dense tiers and the KE entity vector) is cancelled only when its last consumer lets go. Local abort is followed by a remote cancel, and failed or aborted entries are evicted (D7; REQ-A6-10).
7. **Caching is bound to the read set.** The exact-repeat cache keys on the bound release `R` and the tenant, and filters removals at read time. Under the ≈ 60 s release cadence the effective lifetime falls from the worksheet's 3,600 s to about 60–120 s, the assumed hit rate from 10% to ≈ 5%, and executions rise by ≈ 3.5%, which is affordable. The session semantic cache breaks B1's ranking stability and is moved to C1 as opt-in, disclosed candidate reuse (D9; resolves Y2 R4; q_candidate 1).
8. **Admission is by cost, priority travels with the request, and only one layer retries.** Admission counts execution units, not requests (deep = 15 executions). A criticality class propagates to every backend, backends drop doomed work at dequeue, and the executor throttles itself adaptively. The SDK is the only retrying layer; H2 only hedges, under a budget. Worst-case shard amplification is ≈ 3.15×, against 243× for five naive layers (D10, D11).
9. **Exa's disclosed Canon runtime confirms the shape** (typed serialisable DAG, 20+ node types, 250 ms, pull-based laziness, memoised diamonds, cascading cancellation, full tracing, totality checks; F1). Its hedging, per-shard deadlines, admission internals and partial-results policy are **unknown**. Our internals are first-principles (Q-5/Q-21).

---

## 0. Requirements

### 0.1 Problem, contract and scope

**What H2 owes its callers.** Each Search tier, Contents, Answer's retrieval, Find Similar and every job tool call must return results within the tier's server deadline (gateway ingress → last byte; REQ-B1-35, REQ-B2-14). The results come from exactly one read set (INV-11) and carry either complete results or disclosed partial ones (INV-8, B1 D15). Every degradation names its reason, and no removed item leaks through any cache or fallback (INV-4).

- **In scope:** plan-template schema and type rules; read-set binding and threading; the executor (scheduling, deadlines, hedging, retries, cancellation, memoisation, coalescing); scatter-gather to web-index shards and to the other backends (KE engine, live stores, version index, model plane, content store, live fetch); partial results; the result cache; in-serving admission, priority and tenant isolation; per-node tracing; per-tier latency budgets.
- **Out of scope (owners):** classification and plan choice (H1); fusion maths (H3); rerank models and the deep-loop policy (H4); highlight selection (H5); the shard service internals (G1, G3, G5); the model plane (E3); tenant buckets, 429 queues and metering (J1); durable jobs (I4); the removal service (K3).
- **Assumptions:** HLD v1 (Y2 §4) as frozen at G1 (Q-38); B2's surface mix and worksheet; B3's read modes and hot binding window (15 min).
- **The hard part:** keeping a ≈ 47-way fan-out over independently activating replicas inside a 200 ms p50 budget with 12 ms of slack (`bud_lite_slack`), **without** ever trading away a correctness property (one read set, hard filters, removal) to save latency.

### 0.2 Functional requirements (prioritised)

1. **FR1 (top).** Execute every interactive request as one plan instance bound to one read set, within the tier deadline, returning complete results or disclosed partial ones (B1 §4.1; B3 D4; INV-11, INV-8).
2. **FR2.** Bound the fan-out tail: per-node deadlines, hedging, adaptive replica choice, coverage-aware early return, cancellation of losers (B2 D7; REQ-B2-10).
3. **FR3.** Protect the fleet and its tenants: cost-aware admission, per-tier priority, shed order batch → deep → auto → lite, retry discipline, isolation of job traffic (B1 D7; B2 D1).
4. **FR4.** Run each shared sub-computation once per request (memoisation), and each identical concurrent request once per region and tenant (coalescing). Serve exact repeats from a read-set-bound cache (B1 D9; REQ-B4-05).
5. **FR5.** Make every request explainable: a span per node, a decision summary, and explanation by deterministic replay within retention (Canon's "why did x not return z", F1; DI-140).
6. **FR6.** Host the bounded synchronous loops of `deep-lite` and `deep` under search, token and deadline budgets (REQ-B1-38), and the SSE stages of synthesis, where a client disconnect cancels the remaining stages (B1 D6 vi).

### 0.3 Non-functional requirements (each → deep dive · drill · metric)

| NFR | Target (PROPOSED unless cited) | Deep dive · drill · metric |
|---|---|---|
| Tier latency, server-side | lite 200/600 ms, deadline 1 s; auto 1.0/2.5 s, 5 s; deep-lite 4/8 s, 15 s; deep 10/30 s, 60 s; Contents cached 150/600 ms; Answer 2/6 s (`slo_*`; B1 §4.1) | DD1, DD4 · drills 1–3 · per-tier latency histograms |
| Completeness | `PARTIAL_RESULTS` on ≤ 1% of lite and ≤ 0.5% of auto requests per hour per region (loop-budget partials excluded); mean coverage ≥ 0.95 when partial | DD1 · drill 2 · partial rate by reason |
| One read set | 100% of traces carry one `R` and one `K` (REQ-B3-06) | DD3 · drill 7 · trace audit |
| Removal | 0 suppressed items served from any cache, fallback or replay (INV-4) | DD5 · drill 10 · remove-then-read matrix |
| Amplification | hedges ≤ 5% of RPCs per backend; ≤ 3 attempts per logical request end to end | DD4 · drill 5 · hedge and retry ratios |
| Executor overhead | ≤ 2 ms per lite request at p50 (scheduling, spans, memo bookkeeping), ≤ 5 ms per auto request | §5.3 · — · span self-time |
| Throughput | `exec_peak` 10,439 exec/s; `shard_rpcs_peak` 486,454 RPC/s; ≈ 8,300 requests in flight at peak (§1) | DD4 · drill 14 · in-flight EU by class |

---

## 1. Numbers (design point; worksheet ids from `13_B2`; new derivations E5)

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| External requests/s, mean / peak | 4,000 / 10,000 | requests (not executions) | E5 anchored on E1 | admission sized on executions, not requests (D10) | `ext_req_per_s`, `ext_peak` |
| Retrieval executions/s, mean / peak | 4,176 / 10,439 | executions | E5 | the executor's unit of work | `exec_total`, `exec_peak` |
| Executions per request | lite/auto 1 · deep-lite 5 · deep 15 · Agent run ≈ 40 · cache hit 0 | executions per request | E5 | execution units (EU) for admission | `searches_deep*`, `agent_searches_per_run` |
| Shard RPCs per execution | 46.6 (T0 14 + T1 13 + T2 28 × 0.7) | RPCs, one replica | E5 | per-shard sub-deadlines and hedging | `fanout_per_exec` |
| P(all touched shards within their own p99) | 62.6% | executions | E5 (A6-106 template) | hedging is load-bearing (DD1) | `p_all_shards_on_time` |
| … with a hedge at p95, independent stragglers | 91.1% / 95.4% / 97.7% for r = 0.2 / 0.1 / 0.05 | executions | E5 (this note) | hedge delay at p95, budget 5% | §6 DD1 |
| Shard RPCs/s at peak, all regions | 486,454 (+ ≈ 24,300 hedges) | RPCs | E5 | hedge budget per backend | `shard_rpcs_peak` |
| T0 node load at primary peak | 2,958 shard-q/s = 62% of `shard_capacity_t0`; 92% with one of 3 replicas out; 97% with hedges too | shard queries per node | E5 | hedging must self-throttle under N−1 (D5) | `replicas_primary_t0`, `region_share_primary` |
| p50 critical-path allocations | auto 525 ms of 1,000 (475 slack); lite 188 of 200 (**12 ms slack**) | ms, p50 | E5 | per-tier caps; lite cannot wait for NVMe T2 by default | `bud_auto_sum`, `bud_lite_sum`, `bud_lite_slack` |
| Content reads/s for rerank | 184,179 → 36,836 GETs/s behind an 80% cache | reads, GETs | E5 | memoise reads; hedge GETs (+1,842/s ≈ $1.9k/month) | `content_reads_per_s`, `content_gets_per_s` |
| Reads saved by request memoisation | 32,560/s (hydration's 10 ⊂ rerank's 50): 17.7% | content reads | E5 (this note) | memo is what makes B2's read count valid (DD2) | derived |
| GPU per full execution | 17.6 ms (heavy 14.6, light 3.05) | GPU-ms | E5 | never hedge heavy rerank; fall back instead | `read_gpu_s_per_full_exec`, `heavy_rerank_gpu_ms` |
| Requests in flight at peak (Little's law, p50 as a proxy for the mean) | ≈ 8,300 (lite 500 · auto 4,500 · deep-lite 1,200 · deep 1,000 · Answer 800 · Contents 300) | concurrent requests | E5 (this note) | the limiter counts EU in flight; per-request state ≈ 0.5 MB → ≈ 4 GB per region | derived from `req_*`, `peak_factor`, `slo_*_p50` |
| Result cache: hit rate, TTL, bytes | worksheet 10%, 3,600 s, 213 GB/region → proposed ≈ 5%, ≤ 600 s cap (60–120 s effective), ≈ 7–36 GB | requests; s; bytes | E5 | strict-`R` cache costs +148 exec/s (+3.5%) (DD5) | `result_cache_hit`, `result_cache_ttl_s`, `result_cache_bytes` |
| Retry amplification, worst case | SDK 3 attempts × (1 + 0.05 hedge) ≈ 3.15 vs 3⁵ = 243 for five naive layers | attempts per logical shard call | E5 | one retrying layer (D11) | A6-109; B1 D8 |
| Trace volume | ≈ 70 spans × 200 B ≈ 14 KB/request → 4.8 TB/day full; ≈ 145 GB/day at 3% kept | bytes/day | E5 (this note) | tail sampling plus explain-by-replay (D12) | derived |
| Hot binding window vs the longest deadline | 900 s vs 90 s (deep-reasoning) | s | E5 (B3 D4) | rollover never touches a live request (DD3) | B3 D4; B1 §4.1 |
| Release cadence and activation lag | Δ ≈ 60 s; activation p99 ≤ 60 s | s | E5 (B3 D6) | caches and binding are per-`R` (DD3, DD5) | B3 D5, D6 |

**Discipline.** Requests, executions, shard RPCs, content reads and GETs are different populations and are never ratioed across (REQ-A7-05). All latencies are server-side, measured gateway ingress → last byte on the gateway's monotonic clock (INV-7). Exa's published tier figures are client-side p50s and are not targets (F2; CF-012).

---

## 2. Findings (fresh evidence read in this row)

### F1 — Exa's Canon executes each search as a typed, serialisable DAG with demand-driven laziness, memoised diamonds, cascading cancellation, totality checks and tracing at every invocation boundary

**Claim:** Canon (2026-04-17) represents search as a DAG. It cites a 250 ms serving budget and "20+ node types". The runtime is pull-based: a node runs only when a downstream consumer asks for its value, so laziness and cancellation propagation come for free. It memoises a diamond's shared ancestor so it runs once per request. When a parent is cancelled (timeout, client disconnect, a lost race) it cancels every child. It records timing, inputs, outputs and decisions at every invocation boundary. It rejects graphs with unhandled outcomes ("totality"). Its definition is decoupled from execution (synchronous in tests, distributed in production, dry run). It retries from the failed node. The post states the boundary rule: a node that makes its own network call to a ranking service is one the runtime "can't cancel it, cache it, or trace it". Its example races several indexes, keeps the winner and cancels the rest. The reranker runs once and caches its result. Its sample graph fuses `dense` (50) and `sparse` (30) results by RRF with k = 60.
**Status:** VERIFIED (re-read of S-005, already cited in 01_A7 and 04_A4 F7)
**Evidence class:** E1
**Evidence:** https://exa.ai/blog/composing-a-search-engine (published 2026-04-17)
**Retrieved:** 2026-11-29T23:07:52Z
**Implication for the spec:** HD-5's shape is Exa-consistent. The single I/O boundary, totality and serialisable plans become our type rules (D1). Racing applies only to equivalent alternatives (hedges, replicas), not to complementary generators, which HD-3 fuses. Whether Canon's per-node retry survives a process failure is **unknown**.
**Outline delta:** CONFIRMS HD-5, A6-110 and A6-111 (shape); EXTENDS 04_A4 F7 with the I/O-boundary and decoupling statements.

### F2 — Exa's sub-200 ms figure is client-measured with ≈ 50 ms of network, and agents compound per-call latency

**Claim:** "Exa Instant is sub-200ms", benchmarked "from a datacenter in us-west-1" where "the network latency for Exa … was roughly 50ms", over "tens of billions of pages". "If a deep research agent makes 50 search calls and each one is 200ms faster, that's 10 seconds of savings." An October 2026 update recommends Lite instead.
**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** https://exa.ai/blog/exa-instant (2026-02-12)
**Retrieved:** 2026-11-29T23:11:34Z
**Implication for the spec:** Our server-side lite p50 of 200 ms is a stricter target than Exa's client-side figure (it excludes ≈ 50 ms of network). Agent sessions multiply per-call latency, which justifies lite's tight budget and the cache.
**Outline delta:** CONFIRMS REQ-A4-10 and CF-012 (measurement point).

### F3 — The tail at scale: fan-out magnifies rare slowness; hedging at p95 costs ≈ 5%; tied requests, good-enough results, canaries and probation complete the toolkit

**Claim:** With a 1 s p99 per server, 63% of requests that collect from 100 servers take more than 1 s. In a Google fan-out service the root saw a p99 of 10 ms for one leaf, 70 ms for 95% of leaves and 140 ms for all leaves: "waiting for the slowest 5% … is responsible for half of the total 99%-percentile latency". Deferring a hedged request until the 95th-percentile expected latency "limits the additional load to approximately 5%". In one BigTable benchmark a hedge after 10 ms cut the 99.9th percentile from 1,800 ms to 74 ms "while sending just 2% more requests". Tied requests (cross-cancelling copies, ≈ 1 ms delay) cut a 99.9th-percentile read by ≈ 38% with < 1% extra disk utilisation. These techniques help only when slowness is uncorrelated across replicas. Large IR systems return "good-enough" results once enough of the corpus is searched, and skip nonessential subsystems. Latency-induced probation excludes slow machines while shadowing them. Canary requests probe one or two leaves before fanning out. Caching "does not directly address tail latency".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** Dean and Barroso, "The Tail at Scale", CACM 56(2), February 2013, PDF at https://www.barroso.org/publications/TheTailAtScale.pdf. The CACM page https://cacm.acm.org/research/the-tail-at-scale/ returned HTTP 403 (INACCESSIBLE).
**Retrieved:** 2026-11-29T23:08:09Z
**Implication for the spec:** Hedge at p95 with a budget. Disclose good-enough results as coverage. Add probation and canary gating. Do not count on the cache for p99 (D5, D9).
**Outline delta:** CONFIRMS B2 D7 and A6-106 (method); EXTENDS them with tied requests, probation and canaries.

### F4 — Deadlines propagate as remaining time, the callee must stop work itself, and doomed work is dropped at dequeue

**Claim:** gRPC converts a deadline into a timeout with the elapsed time already deducted, which "shields your system from any clock skew". A server automatically cancels a call once its deadline passes, but the server application must stop any work it spawned, and cancellation should propagate to all ongoing computation. Google SRE: a deadline is set high in the stack and each stage should check the time left; deadlines far longer than the mean request latency cause thread exhaustion (a bimodal example in which only 19.6% of requests are handled). Amazon propagates the remaining time across hops and checks the timeout after dequeueing each request, discarding "doomed requests".
**Status:** VERIFIED (three independent families)
**Evidence class:** E4
**Evidence:** https://grpc.io/docs/guides/deadlines/ ; https://grpc.io/docs/guides/cancellation/ ; https://sre.google/sre-book/addressing-cascading-failures/ ; https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/
**Retrieved:** 2026-11-29T23:08:59Z; 23:09:15Z; 23:10:39Z
**Implication for the spec:** The deadline is fixed at ingress and propagated as remaining duration. Every hop checks it at dequeue and at each stage. A remote cancel is required because a local abort does not stop the callee (D4, D7).
**Outline delta:** EXTENDS HD-5 with the wire form and the dequeue check.

### F5 — Hedging and retries need throttles: gRPC caps attempts and disables both above a failure ratio; Envoy's hedge does not cancel the first try

**Claim:** gRPC's hedging policy sends copies after `hedgingDelay` and cancels the others on the first non-error response. `maxAttempts` is capped at 5, and hedging is only for methods "safe to execute multiple times". Retries and hedges are throttled per server by a token count: −1 per failure, +`tokenRatio` per success, disabled at or below `maxTokens/2`. Envoy hedges only on a per-try timeout, "without cancelling the initial timed-out request", and recommends retry budgets over static retry circuit breakers.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://github.com/grpc/proposal/blob/master/A6-client-retries.md (status Implemented, last updated 2024-08-23); https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/http/http_routing ; https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/circuit_breaking
**Retrieved:** 2026-11-29T23:08:59Z; 23:10:10Z
**Implication for the spec:** Hedges target idempotent reads only, carry a budget that switches off under failure, and cancel the loser. A proxy-level hedge that keeps the first try running is the wrong tool for a GPU or shard fan-out (D5, §8).
**Outline delta:** EXTENDS A6-109.

### F6 — Overload control: criticality propagates, clients throttle themselves adaptively, retries are budgeted, and quotas are layered

**Claim:** Google SRE: each client tracks `requests` and `accepts` over two minutes and rejects locally with probability max(0, (requests − K × accepts) / (requests + 1)). Lowering K from 2 to 1.1 tightens it. There are four criticality values (CRITICAL_PLUS … SHEDDABLE), propagated "automatically" to outgoing RPCs. Retries are capped at three attempts per request and a 10% retry ratio per client; the worst case grows to "just below 3X". Backends can return "overloaded; don't retry", and only "the layer immediately above" retries. Amazon composes token buckets, enforces quotas per tenant through layered admission control, tracks high-cardinality keys with heavy-hitter sketches, and distinguishes goodput from throughput. Netflix's concurrency-limits library argues for concurrency limits over RPS limits. It estimates queueing from RTT (Vegas: L × (1 − minRTT/sampleRTT)) and guarantees partitions their share, e.g. live 0.9 / batch 0.1.
**Status:** VERIFIED
**Evidence class:** E4 (production write-ups and OSS)
**Evidence:** https://sre.google/sre-book/handling-overload/ (the equation is an image, read as such); https://sre.google/sre-book/addressing-cascading-failures/ ; https://aws.amazon.com/builders-library/fairness-in-multi-tenant-systems/ ; https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/ ; https://github.com/Netflix/concurrency-limits (README)
**Retrieved:** 2026-11-29T23:09:15Z; 23:10:39Z; 23:10:55Z
**Implication for the spec:** Admission is layered: tenant buckets at J1, then an adaptive concurrency limit on execution units in H2 with criticality partitions, then backend priority queues. Retry and hedge budgets follow (D10, D11).
**Outline delta:** EXTENDS B1 D7 and A6-107.

### F7 — Vespa returns degraded results with an explicit coverage record and an adaptive wait after minimum coverage

**Claim:** "Coverage: the percentage of documents indexed which were evaluated by the query." A degraded response carries `coverage`, `documents` and `degraded{adaptive-timeout, match-phase, non-ideal-state, timeout, anntimeout}`. The default timeout is 500 ms, and a soft timeout allows coverage between 0% and 100%. Adaptive node timeout waits until a minimum coverage (example 0.9: 9 of 10 nodes) has replied, then waits between 0.2× and 0.3× of the remaining time for the rest. ANN search can terminate early to leave time for matching.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://docs.vespa.ai/en/performance/graceful-degradation.html (redirect from `/en/graceful-degradation.html`)
**Retrieved:** 2026-11-29T23:09:43Z
**Implication for the spec:** Partial results are measured as coverage with machine-readable reasons, and the wait after minimum coverage is adaptive (D5, D6).
**Outline delta:** EXTENDS B1 D15 (`PARTIAL_RESULTS` gains reasons and coverage).

### F8 — Adaptive replica selection cuts the tail without extra load

**Claim:** C3 (NSDI 2015) shows adaptive replica selection improving "the mean, median, and tail (up to 3 times improvement at the 99.9th percentile)" for Cassandra on EC2. Elasticsearch selects a replica by default from the "response time of prior requests", "how long the eligible node took to run previous searches" and the "queue size of the eligible node's search threadpool", and caps `max_concurrent_shard_requests` per node (default 5) so one request cannot overload a cluster.
**Status:** VERIFIED (C3: abstract only)
**Evidence class:** E4
**Evidence:** https://www.usenix.org/conference/nsdi15/technical-sessions/presentation/suresh ; https://www.elastic.co/docs/reference/elasticsearch/rest-apis/search-shard-routing
**Retrieved:** 2026-11-29T23:11:03Z; 23:11:15Z
**Implication for the spec:** Replica choice uses piggybacked queue length and EWMA service time, which shapes the tail before any hedging (D5).
**Outline delta:** none (mechanism input).

### F9 — Memoisation is per request; duplicate suppression needs explicit eviction and leaves cancellation to the caller

**Claim:** DataLoader "provides a memoization cache for all loads which occur in a single request". It "does not replace" shared application caches, and instances should not be shared across users. Go's `singleflight` (v0.25.0, published 2026-10-15) makes sure "only one execution is in-flight for a given key". Duplicates "wait for the original" and "receive the same results". `Forget` makes future calls re-execute. The work function takes no context argument.
**Status:** VERIFIED
**Evidence class:** E4 (OSS)
**Evidence:** https://github.com/graphql/dataloader (README); https://pkg.go.dev/golang.org/x/sync/singleflight
**Retrieved:** 2026-11-29T23:11:23Z; 23:10:20Z
**Implication for the spec:** Request-scoped memo and cross-request coalescing are separate scopes. A shared execution needs interest counting so the first caller's cancellation does not fail the others, which the OSS primitive leaves to its user (D7, D8).
**Outline delta:** CONFIRMS A6-111 (the hazard exists in common primitives).

### F10 — Trace context is a 16-byte trace id plus an 8-byte parent id; tail sampling keeps error and slow traces but is stateful and costly

**Claim:** W3C Trace Context (Recommendation 2021-11-23) defines `traceparent` = version, 16-byte trace-id, 8-byte parent-id and flags. OpenTelemetry: head sampling "is not possible to make a sampling decision based on data in the entire trace". Tail sampling can keep "traces that contain an error" or sample "based on overall latency", but must be stateful and "can require dozens or even hundreds of compute nodes".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://www.w3.org/TR/trace-context/ ; https://opentelemetry.io/docs/concepts/sampling/
**Retrieved:** 2026-11-29T23:10:30Z
**Implication for the spec:** Keep 100% of error, partial and slow traces, sample the rest. Answer "why missing" by replay rather than by logging candidate lists (D12). `traceparent` is accepted per B1 D5.
**Outline delta:** EXTENDS B1 D5.

### F11 — GPU inference servers expose priority levels and per-request queue timeouts that can carry a deadline

**Claim:** Triton's dynamic batcher delays a request at most `max_queue_delay_microseconds` to form a batch. `priority_levels` let higher priorities bypass lower ones. A queue policy can bound `max_queue_size` and reject or defer requests whose queue time exceeds `default_timeout_microseconds`, overridable per request (`allow_timeout_override`).
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://github.com/triton-inference-server/server/blob/main/docs/user_guide/batcher.md
**Retrieved:** 2026-11-29T23:12:26Z
**Implication for the spec:** The model gateway (CT-016, owned by E3) can honour H2's remaining deadline as a per-request queue timeout and its criticality as a priority level. Doomed rerank calls are rejected, not computed (D10).
**Outline delta:** EXTENDS CT-016 (consumer requirements).

### F12 — *(omitted from the public edition)*

*(omitted from the public edition)* This finding recorded a live-API observation (Q-51; ADR-081). The reference's result-cache lifetime is undocumented, and D9's strict per-`R` cache is a design choice that does not depend on it.

---

## 3. Interfaces

**Core entities.** *Plan template* (versioned graph of typed operators) · *Plan instance* (one per request) · *ExecContext* (the envelope on every internal call) · *Read set* (`{region, R, K, C, E_min, S, M}`, CT-065) · *Node outcome* (`ok | partial | late | failed | cancelled(reason) | skipped`) · *Execution unit (EU)* (the admission cost unit) · *Result-cache entry*.

**Produced (provisional ids; the coordinator assigns finals):**

| Id | Interface | Producer → consumers | Key semantics |
|---|---|---|---|
| CT-H2-1 | **ExecContext** envelope on every internal call | H2 → G5 shard service, F5 KE engine, E3 model gateway (CT-016), E1/G5 content store, C6 live fetch, live stores, version index (CT-017) | `request_id` (CT-042); tenant and policy class; region; read-set token + decoded `{R, K, C, E_min, M}`; `deadline_remaining_ms` (recomputed per hop; never an absolute wall-clock instant); optional `stage_cap_ms`; `criticality ∈ {LITE, INTERACTIVE, DEEP, JOB, BATCH}`; attempt `{n, hedge}`; cancel id; W3C `traceparent`; cost owner `{tenant, request_id or job_id, step}` (INV-6) |
| CT-H2-2 | **Shard query** RPC | H2 → G5 (implements) | request: ExecContext + release `R`, tier, shard, views (lexical; vector@encoder-gen; filter), query representation, hard filters, `E_min`, top-n per view, cost cap, soft-timeout allowed. Response: candidates `(doc_key, obs_id, per-view scores)`; coverage `{evaluated, total_for_R, early_terminated, reasons}`; `{queue_ms, service_ms, queue_len}`; status ∈ `OK, RELEASE_NOT_LOADED, OVERLOADED_RETRY_ELSEWHERE, OVERLOADED_DONT_RETRY, DEADLINE_EXCEEDED, BAD_QUERY`. A pure, idempotent read; drops work at dequeue when the remaining time is less than its expected service time; honours remote cancel |
| CT-H2-3 | **Plan-template schema, operator catalogue and type rules** | H2 (schema, checker) → H1 (author of templates under CT-062), K1 gate | nodes `{id, op, params, inputs, class ∈ CORRECTNESS / REQUIRED_ONE_OF(group) / DEGRADABLE, fallback, reason_code, soft_cap_ms, hedge_policy, memo}`; template `{tier, deadline_ms, max_queue_ms, partial_policy, cache_policy}`; the checker enforces the rules in §5.3. Refines CT-062 |
| CT-H2-4 | **`PARTIAL_RESULTS` details** | H2 → clients (refines CT-048) | `details.reasons[] ⊆ {shard_timeout, shard_failed, generator_skipped:<name>, rerank_fallback:<light|fused>, highlights_omitted, loop_budget:<searches|tokens|deadline>, live_fetch_timeout, ke_partial}`; `details.retryable: bool`. `extended` profile only: `details.coverage{web, ke?}`. At most one notice with a count (D15) |
| CT-H2-5 | **Node span schema and decision summary** | H2 → K2, K1 | §4 *Span*; no raw query text or content under ZDR (DI-133) |
| CT-H2-6 | **Admission signal and `admit()` call** | H2 ↔ J1 gateway | per region and class: `limit_EU`, `in_flight_EU`, shed state; `admit(class, EU, tenant)` → `grant` or `503 SERVICE_OVERLOADED` before any work (B1 D7) |

**Consumed:** CT-027 `/search`, CT-029 `/contents`, CT-031 `/answer`, CT-042 request identity, CT-043 metering events (one per request, cache hits included), CT-044 admission headers (`x-<P>-queued`, `x-<P>-queue-ms`), CT-048 notices, CT-053 compliance profiles, CT-058 response profile, CT-061 `QueryClassification`, CT-062 routing policy, CT-064 worksheet, CT-065 read-set token, CT-066 release manifest (tiers, views, model set, `ke_cut`), CT-067 KE `t_safe` (for `K_now` on Contents), CT-070 view shapes, CT-071 deny epoch and suppression set, CT-075 activation reports (which replicas hold which `R`), CT-016 model gateway, CT-017 version index (C2), CT-018 demand aggregates (emitted after the response).

**Requirements this places on owners outside H2 (design inputs, flagged for X2):** G5 keeps every release inside the hot binding window loaded and addressable per shard, and implements CT-H2-2's status codes and coverage. E3's model gateway accepts the remaining deadline as a queue timeout and criticality as a priority level (F11). F5 returns a coverage flag for candidate backends. J1 calls `admit()` after the tenant bucket and before any work.

---

## 4. Data model (all in memory unless stated; nothing in the request path is durable, D2)

- **Plan template** (versioned artifact, released through the K1 gate with the routing policy): `{template_id, version, tier, classes, nodes[], edges[], deadline_ms, max_queue_ms, caps{stage → ms}, partial_policy, cache_policy, checker_digest}`. Templates are data (F1), so they can be diffed, linted and dry-run.
- **Plan instance** (per request): `{request_id, read_set, deadline_at (monotonic), template@version, node_state[node] ∈ {PENDING, DEMANDED, RUNNING, DONE(v), FAILED(e), CANCELLED(reason), SKIPPED}, memo[key → future], interest[key → count], partial_ledger[], cost_ledger{EU, shard_rpcs, gpu_ms, content_gets, live_fetches}}`. The memo key is `(op, canonical params, input digests)`. The read set is fixed for the instance, so it is implied in every key.
- **Result-cache entry** (per region): key = H(canonical request JSON with every option and profile, `tenant_id`, policy class, freshness policy, template version, **R**); value = `{ranked [(doc_key, obs_id)], serialised payload, notices, R, created_at}`; lifetime ≤ min(retention of `R` in the hot window, 600 s); reachable only by a request that bound the same `R`. Removal is applied at read, never by key (Y2 R4).
- **Coalescing table** (per region, per tenant): `cache key → {shared instance, interest count, joined_at[]}`. It lives only while the execution is in flight.
- **Latency stats** (per backend × tier × shard group × replica): sliding-window mergeable histograms (p50, p95, p99), EWMA service time, piggybacked queue length, probation flag. They feed hedge delays and replica selection.
- **Budgets**: a hedge/retry token bucket per backend (gRPC-style, F5); per-tenant EU in flight; per-class EU limits from the adaptive limiter.
- **Quarantine list**: query fingerprint → blocked-until, for query-of-death protection (drill 9).
- **Span** (CT-H2-5): `{trace_id, span_id, parent, node_id, op, template@ver, read_set_hash, tenant (hashed under ZDR), criticality, remaining_ms_at_start, queue_ms, service_ms, outcome, cancel_reason, hedge{issued, won}, memo{hit, coalesced}, counts{in, out, dropped_by{hard_filter, suppression, dedup, cutoff}}, coverage, retries}`.

---

## 5. Design

### 5.1 The request lifecycle (read path R1–R9 of Y2 §4.3, inside H2)

1. **Ingress (J1).** The gateway assigns the request id and the ingress timestamp, which starts the deadline clock. It checks the tenant bucket, and may queue for up to `max_queue_ms` (lite 250, interactive ≤ 1,000, never > 25% of the deadline) or answer 429.
2. **Admit (H2).** `admit(class, EU, tenant)`: the regional limiter grants a slot or sheds with 503 before any work (D10). A doomed request (remaining < the tier's minimum viable budget) is rejected here.
3. **Cache.** Look up the read-set-bound result cache. On a hit, filter against the current deny set; any suppressed member turns the hit into a miss. Otherwise join an identical in-flight execution, or create one (D9).
4. **Bind.** Choose `R` by the binding rule (D3), `K = K_R` from its manifest (Contents: `K_now`), `E_min` = the region's current deny epoch, and `M` from the manifest. Mint the read-set token.
5. **Plan.** H1 classifies (CPU only, or exemplar kNN over the query embedding already demanded; REQ-B4-05) and selects the template. H2 instantiates it and starts the baseline generators speculatively.
6. **Execute.** Demand-driven execution of the DAG: scatter to shards with per-shard sub-deadlines, hedging and coverage; class-dependent generators (KE, geo, live, version); fuse; hard filters; deny filter before the top-k cut; memoised content reads; light then heavy rerank; hydrate by `obs_id`; deny re-check; highlights; optional live fetch; serialise to the profile.
7. **Respond.** Return the read-set token header, notices (`PARTIAL_RESULTS` with reasons), `searchTime` (ingress → results ready, synthesis excluded) and the optional `Server-Timing` stages (B1 D5). Emit the metering event and the demand aggregate. Close the spans.

### 5.2 Diagram

```
client ─▶ J1 gateway: request id · tenant bucket · queue ≤ max_queue_ms ──(429)
             │ admit(class, EU, tenant) ──(503 shed: batch → deep → auto → lite)
             ▼
   ┌────────────────────────── H2 executor (one per serving frontend, in-process) ──────────────────────────┐
   │ result cache (tenant, R) ─hit─▶ deny filter ─▶ respond     in-flight coalescing (interest-counted)       │
   │ bind ReadSet{R, K_R, E_min, M} by the binding rule · template from H1 (CT-062), type-checked (CT-H2-3)  │
   │                                                                                                          │
   │ classify (CPU) ◀──┐                                                                                      │
   │ encode query ─────┴─▶ scatter T0 (14) + T1 (13) [+ T2 (28): lazy or speculative] lexical + vector views  │
   │ (GPU, hedged)         per-shard sub-deadline · hedge at p95 to a replica holding R · ARS · coverage      │
   │ class generators: KE (F5) · geo · live store · version index (C2)                                       │
   │      ▼ fuse (H3) ▶ hard filters [correctness] ▶ deny filter, before top-k [correctness]                  │
   │      ▼ content reads ×50 by obs_id (memo, hedged GET) ▶ light rerank 50 ▶ heavy 15 (GPU, priority)       │
   │      ▼ hydrate by obs_id (H5) ▶ deny re-check ▶ highlights (GPU) ▶ live fetch (C6, maxAgeHours)          │
   │      ▼ serialise (compat | extended) ▶ token header · notices · Server-Timing · metering · spans           │
   └──────────────────────────────────────────────────────────────────────────────────────────────────────────┘
         every arrow carries ExecContext (CT-H2-1): remaining deadline · criticality · read set · cancel · trace
```

```mermaid
flowchart LR
  GW[J1 gateway] -->|admit EU| AD[H2 admit]
  AD --> RC{result cache R,tenant}
  RC -->|hit| DF0[deny filter] --> OUT[respond]
  RC -->|miss| BIND[bind read set]
  BIND --> CL[classify] & QE[encode query]
  QE --> SC[scatter T0/T1/T2]
  CL --> GEN[class generators]
  SC & GEN --> FU[fuse] --> HF[hard filters] --> DF1[deny filter] --> CR[content reads] --> LR[light rerank] --> HR[heavy rerank] --> HY[hydrate] --> DF2[deny re-check] --> HL[highlights] --> SER[serialise] --> OUT
```

### 5.3 Operator catalogue and type rules (CT-H2-3)

**Operators** (≈ 25 types; Canon reports 20+, F1): `Admit`, `Bind`, `Classify` (H1), `EncodeQuery` [model], `ShardQuery` [scatter leaf], `Scatter` (fan-out and coverage combinator), `KEQuery` [F5], `GeoQuery`, `LiveStoreLookup`, `VersionLookup` [C2], `Fuse` (H3), `HardFilter`, `DenyFilter`, `Dedup/Collapse`, `ContentRead` [content store], `Rerank{light | heavy}` [model], `Hydrate` (H5), `Highlight` [model], `Summarize` [LLM], `Synthesize` [LLM, streaming], `LiveFetch` [C6], `Expand` (deep-loop controller, §5.4), `Race` (first acceptable of equivalents), `Serialize{profile}`, `Emit{metering | demand}`.

**Type rules the checker enforces at template release (a template that fails any rule cannot ship):**
1. **Totality.** Every node declares its outcome set and a handler per outcome. DEGRADABLE nodes declare a fallback and a reason code (F1; D6).
2. **Single I/O boundary.** Only operators bound to backends perform I/O, and they do so only through the runtime (F1; INV-H2-b).
3. **Read-set typing.** Every data-reading operator takes `ReadSet` as a typed input. `Embedding<encoder_gen=g>` may feed only `ShardQuery<vector_view_gen=g>` as named in the manifest (FS-20, an encoder/view mismatch, becomes a type error).
4. **Correctness placement.** `HardFilter` precedes any top-k cut. `DenyFilter` precedes the first top-k cut **and** follows `Hydrate`. No CORRECTNESS node has a fallback (INV-20, INV-4).
5. **Additive baseline.** Lexical and dense generators over the web index are present unless the class's removal gate has passed (REQ-B4-04, INV-21). Every returned candidate passes a rescoring or rerank node (INV-25).
6. **Deadline safety.** Along every critical path, Σ soft caps + `max_queue_ms` + the serialise margin ≤ the tier deadline (INV-H2-a; §5.4).
7. **Amplification bound.** Hedging appears only on idempotent operators. Heavy rerank and `LiveFetch` are never hedged (D5).

**Execution model.** Demand-driven (pull) evaluation gives laziness for conditional branches (lite's T2, fallbacks, KE validation) and cancellation propagation (F1). Nodes on the baseline critical path are marked *speculative* and start at instantiation, so pull semantics never adds a round of latency. Independent demanded nodes run concurrently. Executor overhead is budgeted at ≤ 2 ms per lite request, which matters because lite has only 12 ms of slack (RK-H2-3).

### 5.4 Per-tier plans and latency budgets (PROPOSED caps; B2's p50 allocations unchanged)

Each soft cap counts from the stage's entry. On reaching it the stage takes its declared fallback. Percentiles do not add, so the caps bound the worst case and the p50 allocations describe the typical case.

**auto** (deadline 5,000 ms; queue ≤ 1,000 ms)

| Stage | p50 allocation (`bud_auto_*`) | Soft cap | On cap (class) |
|---|---|---|---|
| admit + bind | 10 | 50 | 503 / 500 (CORRECTNESS) |
| classify + route | 5 | 20 | baseline plan from explicit parameters (REQUIRED, never relaxes a constraint) |
| encode query | 15 | 150, hedged at p95 | lexical-only + `generator_skipped:dense` |
| retrieve (scatter) | 150 | 700, hedged at p95, adaptive coverage wait | fuse what arrived + `shard_timeout` |
| fuse + hard filters + deny filter | 5 | 50 | error (CORRECTNESS) |
| content reads ×50 | 60 | 300, GET hedged at p95 | rerank what arrived; `CONTENT_UNAVAILABLE` when contents were requested |
| light rerank (50) | 40 | 200 | fused order + `rerank_fallback:fused` |
| heavy rerank (15) | 120 | 400 | light order + `rerank_fallback:light` |
| hydrate + highlights | 100 | 400 | results without highlights + `highlights_omitted` |
| serialise | 20 | 50 | — |
| **Σ** | **525** | **2,320** (+ 1,000 queue = 3,320 ≤ 5,000 ✓) | |

**lite** (deadline 1,000 ms; queue ≤ 250 ms)

| Stage | p50 (`bud_lite_*`) | Soft cap | On cap |
|---|---|---|---|
| admit + bind | 5 | 20 | error |
| classify + route | 3 | 10 | baseline plan |
| encode query | 10 | 60, hedged | lexical-only + reason |
| retrieve T0 + T1 | 100 | 250, hedged | fuse what arrived + `shard_timeout` |
| T2 (NVMe) | — | only if T0 + T1 under-fill and remaining ≥ p95(T2) + downstream reserve; speculative when H1 flags a rare literal or tail class | skip + `generator_skipped:tail_tier` |
| light rerank (20) | 20 | 60 | fused order + reason |
| hydrate (cached) + highlights | 40 | 120 | no highlights + reason |
| serialise | 10 | 20 | — |
| **Σ** | **188** | **540** (+ 250 queue = 790 ≤ 1,000 ✓) | |

**deep-lite / deep** (15 s / 60 s; 5 / 15 executions). An `Expand` controller node (the loop policy is H4's) emits each iteration's sub-plans. They are appended to the same instance, so the graph stays a DAG at every instant and grows only by appending (Canon notes a DAG cannot express a cycle, F1). Each iteration reuses the auto template with caps scaled to the remaining time, under the **one read set** bound at admission (FS-02). The loop stops when remaining < the p95 of one auto iteration + the synthesis reserve, or when its search or token budget is spent, and returns `PARTIAL_RESULTS` with `loop_budget:<…>` (REQ-B1-38).

**Contents** (cached 150/600 ms; live `T` + 2 s): one node per URL, run in parallel. Content reads are hedged at p95 within a 400 ms per-URL cap, and highlights get +250 ms. Each failure stays inside its own per-URL status entry of a 200 response (B1 §4.2).

**Answer** (2/6 s; TTFT ≤ 1.2 s p50): the auto retrieval caps, then `Synthesize` through the LLM gateway, with the remaining deadline propagated. The per-model server deadline is I1's to set (open question 3).

**Partiality SLO** (PROPOSED, new worksheet rows): `PARTIAL_RESULTS` on ≤ 1% of lite and ≤ 0.5% of auto requests per hour per region, excluding deep loop budgets. A breach pages on-call and widens caps through the K1 gate. Silent drift in the partial rate is therefore detected (RK-H2-2).

---

## 6. Deep dives (mechanism → invariant → decision)

### DD1 — The fan-out tail, and what it costs to cut it

**Mechanism.**
- One execution touches 46.6 shards. If each shard is late (beyond its own p99) with probability q = 0.01, then P(all on time) = 0.99^46.6 = **62.6%** (`p_all_shards_on_time`; F3's 63% at n = 100 is the same arithmetic).
- **Hedge at p95.** If the original has not answered by the shard's p95 t_h, send the same read to another replica that holds `R`. A shard then misses its sub-deadline D only when the original is late **and** the hedge cannot finish in D − t_h. With independent replicas, q_h = q · r, where r = P(service time > D − t_h).
  - Setting D − t_h at the shard's p80, p90 or p95 gives r = 0.2, 0.1 or 0.05, and P(all on time) = **91.1%, 95.4% or 97.7%**.
  - The extra load is bounded near 5% of shard RPCs: ≈ 24,300 RPC/s on 486,454 at peak (F3: "approximately 5%"; BigTable: 1,800 → 74 ms at +2%).
  - A floor of two network RTTs on the hedge delay avoids duplicates when queues are empty (F3).
- **Where the extra 5% lands.** A T0 node at primary peak serves 2,958 shard-q/s, which is 62% of `shard_capacity_t0` (itself set at 50% CPU). During a rolling restart with one of three replicas out, load is 4,437 (92%), and the hedges push it to 97%.
  - Hedging therefore **must** throttle itself. A gRPC-style token bucket per backend (F5) and a hard off-switch whenever the backend signals overload or the region sheds deep traffic do that.
  - Hedges also run one criticality notch lower (F3: "lower priority than the primary requests").
- **Correlated slowness** defeats hedging: a deploy cold start on a replica group (`bm25-optimization`'s "faster cold starts", 04_A4 F5), a hot term or synchronised GC.
  - **Adaptive replica selection** (EWMA service time and queue length; F8) steers around slow replicas before the fact.
  - **Latency-induced probation** removes a persistently slow replica and shadows it (F3).
  - **Adaptive coverage wait** returns after a minimum coverage c_min, waiting a bounded extra share of the remaining time (Vespa's 0.2–0.3 ×, F7) instead of the full cap.
  - c_min is per tier (PROPOSED 0.9 of shards for auto, 0.95 of T0+T1 shards for lite), and coverage is computed per tier in documents, not shards.

**Invariant.** A late shard never extends a stage past its cap, or the request past its deadline (REQ-B2-10). Every excluded shard is counted in coverage and disclosed (INV-8).
**Decision.** D5. **Switch when** measured per-shard tails turn out to be correlated (hedge win-rate < 30%): move effort to tied requests inside the shard service (F3; G5) and to fewer, larger shards (B2 D7's x8g option).

### DD2 — Diamonds, memoisation and who may cancel

**Mechanism.**
- The **query embedding** has five consumers: H1's exemplar kNN (REQ-B4-05 says no extra model call), the dense generators over T0, T1 and T2, and the KE entity-vector generator. Memoised per request, it runs once (F1, F9).
- **Content reads** are shared too. Hydration reads the top 10 out of the 50 finalists that rerank already read, so one memoised read per `obs_id` saves 32,560 reads/s (17.7% of `content_reads_per_s`). The memo is what keeps B2's content-store sizing true.
- **Cancellation** flows from the root (deadline, client disconnect under SSE, race loss) down the DAG (F1, F4). Sharing complicates it. If branch A (the KE generator) is abandoned because its class turned out unneeded, cancelling the embedding would starve branch B (dense T0). So every memo entry carries an **interest count**: a consumer's cancellation releases only its own interest, and the node is cancelled only when the count reaches zero or the root is cancelled (A6-111; REQ-A6-10).
- **Local abort is not remote stop** (F4: the server application must stop its own work). Cancelling a remote node therefore sends a cancel to the shard, model or KE call. The "work after cancel" counter (CPU-ms spent after a cancel arrived) shows whether callees honour it.
- An aborted or failed memo entry is **evicted** ("forget", F9), so a later demand starts fresh instead of inheriting a cancellation. An identity check stops an old cleanup from deleting its replacement (A6-111).
- **Coalescing** across concurrent identical requests reuses the same machinery at request granularity. Joiners arrive later than the creator, so their deadlines are later too, and the shared instance runs under the creator's deadline. If the creator disconnects, the joiners' interest keeps the instance alive. Each caller is metered in full (B1 D6 iii).

**Invariant.** Memo entries are pure functions of their inputs under one read set, so sharing never mixes versions (INV-11). Nothing a caller still wants is cancelled (INV-H2-e, proposed as a REQ).
**Decision.** D7, D8.

### DD3 — One read set when replicas activate independently

**Mechanism.**
- Releases publish every Δ ≈ 60 s, and each replica activates on its own (activation lag p99 ≤ 60 s; B3 D6). A request binds once (B3 D4), but its 47 shard calls and any hedges may land on different replicas.
- **Binding rule.** Bind the newest release `R` that, for every shard group the plan may touch, is activated on at least h_min replicas in the region. h_min is 2 at the design point (3 primary replicas), so a hedge always has a target holding `R`. This makes B3's "newest activated release on the serving replica" precise for a fan-out, where the unit of activation is a replica *set*. Staleness against the newest published release stays within the activation lag.
- **Retention.** Every bound release stays loaded for the hot binding window, 900 s, which is 10× the longest deadline (90 s). A shard that answers `RELEASE_NOT_LOADED` is never silently re-bound to another release (INV-8). The executor tries another replica that holds `R`, or counts the shard as missing coverage (FS-02, FS-28).
- **Threading.** `ReadSet` is a typed input of every data-reading operator (rule 3), the ExecContext carries the token on every hop (CT-H2-1), and a trace audit asserts exactly one `R` and one `K` per trace (REQ-B3-06; RK-044).
- **Job tool calls** (I4) are separate requests, each binding its own read set, and the job logs every token (B3 D5).
- **Pins (C2, RM-P).** The pinned `R` may be outside the hot window, on the colder path with no latency guarantee (B3 D4 retention classes). H2 routes such requests to the cold-path replicas and uses the deep criticality class so they cannot crowd interactive traffic.

**Invariant.** INV-11 (one read set; per-result agreement), INV-8 (no silent re-bind), INV-10 (a token is region-bound and never hedged or retried across regions).
**Decision.** D3.

### DD4 — Overload: admit on cost, prioritise by tier, retry once

**Mechanism.**
- **Requests are not executions.** One deep request is 15 executions, so a QPS bucket alone lets a deep-heavy tenant consume 15× its share (B2 D1; RK-038). The regional limiter therefore admits **execution units** (EU). PROPOSED weights: auto = 1; lite 0.6; Answer 1 (LLM tokens are budgeted by I4's gateway); deep-lite 5; deep 15; Find Similar 0.3; Contents 0.02 per cached URL and 0.2 per live URL. They are calibrated from K4's per-stage costs.
- **Sizing.** At peak, Little's law gives ≈ 8,300 requests in flight per design point (§1). The limit is not configured statically. It is estimated adaptively from latency (Vegas or gradient style, F6), with partitions that guarantee floors: interactive 0.80, deep 0.15, jobs and batch 0.05. Unused share can be borrowed.
- **Shed order.** Above the floors, B1 D7's order holds: batch → deep → auto → lite.
- **Criticality propagation.** Every downstream call carries its criticality (F6). Shard servers and the model gateway keep shallow priority queues (F3) with priority levels (F11), and drop work at dequeue when the remaining time is less than the expected service time (F4).
- **Client-side adaptive throttling.** Between the executor and each backend, the executor rejects locally with probability max(0, (requests − K × accepts)/(requests + 1)), K = 2 (F6). An overloaded backend therefore does not spend its CPU on rejections.
- **Retries.**
  - Only the SDK retries whole requests (≤ 3 attempts, full jitter, `Retry-After`; B1 D8).
  - H2 never retries a shard call. It hedges once, under budget, and treats `OVERLOADED_DONT_RETRY` as final.
  - Model calls are not retried; they fall back.
  - The gateway never retries.
  - Worst case: 3 × 1.05 ≈ 3.15 attempts per logical shard call, against 3⁵ = 243 when five layers each retry three times (A6-109; F6: retry only at "the layer immediately above").
- **Multi-tenant isolation**, in four layers:
  1. J1's per-tenant, per-class buckets with fair queueing (B1 D7).
  2. A per-tenant cap on EU in flight. PROPOSED: ≤ 10% of the regional limit unless contracted. Heavy-hitter sketches handle 200k+ tenants (F6).
  3. A per-execution cost cap at shards, enforced by soft timeout plus coverage, so a pathological filter-heavy query (QC-13 at low selectivity) cannot monopolise a shard.
  4. Tenant-keyed caches (D9). Private corpora (C3) add a tenant-scoped generator whose release is part of the read set.

**Invariant.** A shed request did no work (B1 D7). One tenant's excess never consumes another's floor. Extra work from hedges and retries stays inside its budget (INV-H2-d).
**Decision.** D10, D11.

### DD5 — Caching under a 60-second release cadence (answers Y2 §9.3 R4)

**Mechanism.**
- B1 D9 keys the exact-repeat cache on the release, and B3 D5 makes `R` the newest activated release, so an entry is reachable only until the next activation: 60–120 s with activation skew. The worksheet's 3,600 s TTL (`result_cache_ttl_s`) cannot be realised.
- **Hit rate.** For a repeat that arrives g seconds after the original, P(same `R`) ≈ max(0, 1 − g/Δ).
  - Agents repeat exact queries about 5% of the time in one controlled study, and 89% of their inter-step gaps are under a minute (12_B4 F2).
  - A plausible hit rate is therefore ≈ 3–5%, not 10%. Re-running B2's arithmetic at 5% adds (1,000 + 1,800 + 160) × 0.05 = **148 executions/s (+3.5% of `exec_total`)**, about 370/s at peak. That is affordable.
  - Cache memory falls from 213 GB to ≈ 7 GB per region (2,960 req/s × 120 s × 20 KB).
- **Exa comparison.** The reference's result-cache lifetime is undocumented (F12), and Exa discloses no release protocol (OQ-004).
- **Alternative (c), bounded-staleness hits.** A hit bound to `R_{n−1}` would be served when it is ≤ s_max older than the newest `R`. That restores hit rate, but it amends RM-F's freshness guarantee, so it goes to X2 and is not adopted here.
- **Correctness.**
  - Removal is enforced at read: a hit containing a newly suppressed member is treated as a miss and re-executed. The fresh execution gives the deterministic back-fill and nothing is disclosed (B3 D11 §10). Removals are never handled by keying on the epoch, which would flush the cache at every suppression (Y2 R4).
  - Live-fetched content bypasses the cache (B1 D9).
  - Keys include **`tenant_id`**, not only the policy class (DI-133; CF-H2-1). Agent repeats are overwhelmingly within one tenant's session, so little is lost. A shared cache's timing would otherwise reveal another tenant's query, and ZDR handling stays simple (q_candidate 2).
- **Semantic cache.** B4 D10 and REQ-B4-15 propose a session semantic cache. Returning a cached result for a *different* query makes the ranking depend on session history. That breaks B1 D9's ranking stability (identical normalised request → identical ranking) and is a silent mode change under INV-8. It is therefore moved to **C1 as opt-in candidate reuse**: the cached candidate ids of a near-duplicate query in the same session and the same `R` are re-ranked for the current query. This skips the scatter but keeps rerank and filters. It is disabled for QC-02/07/08, labelled in `extended`, and never used when a hard parameter differs (RK-029).
- F3's caution holds throughout: caching cuts mean cost, not p99.

**Invariant.** INV-4 (no removed item from any cache), INV-11 (a hit is a read of exactly one `R`), B1 D9 (ranking stability).
**Decision.** D9. Proposed `assumptions.csv` changes are listed in the register deltas.

---

## 7. Decisions

Every decision is **PROPOSED (E5)** inside the frozen HLD v1 frame. Each names an invariant and a failure mode.

### D1 — A typed, versioned plan per request, run by one in-process executor; all I/O through it
**Decision:** H1 authors templates (CT-062) in H2's schema (CT-H2-3). H2's checker enforces the seven rules of §5.3 at release. Each serving frontend runs an in-process executor that instantiates the template per request, with demand-driven evaluation and speculative starts on the baseline path.
**Options considered:** (a) hand-written service call chains; (b) the typed plan runtime; (c) a general durable workflow engine; (d) resilience in a service mesh or sidecar (hedging, retries, timeouts) beneath imperative code.
**Why not the others:** (a) is HD-5's rejected option: Canon's predecessor was "sequential function calls, if/else branches … concurrency was hand-rolled" (F1). (c) puts a durable write on every node of a 200 ms path (D2). (d) cannot see request semantics such as read sets, coverage, partial results and memo, and a proxy hedge does not cancel the first try (F5).
**Invariant:** INV-H2-b (single I/O boundary); INV-11.
**Failure mode:** a node author bypasses the runtime with a direct client. *Mitigation:* rule 2 is enforced by code ownership of the backend clients (only runtime adapters hold them), plus a trace audit for unexplained backend traffic.
**Evidence:** F1 (E1), F4, F9 (E4); A6-110.

### D2 — The request DAG is ephemeral: no checkpoints; jobs and derivations have their own lifecycles (re-derives A2-150)
**Decision:** Three lifecycles with different recovery duties:
- **Request DAG (H2):** seconds, in memory, a pure read. On failure, per-node retry or hedge within the deadline, then partial results or an error, then an SDK retry.
- **Derived-data materialisation (E2):** durable and idempotent on `artifact_key`, replayable.
- **Durable job (I4):** event-sourced, checkpointed, with budget reservations.

**Options considered:** (a) checkpoint request DAGs (resume after a crash); (b) ephemeral DAGs.
**Why not (a):** Every request is a pure read with ≤ 90 s left. A frontend crash costs one retry of ≤ 90 s of work. At about 8,300 requests in flight, persisting per-node state would add a durable write per node, tens of thousands of writes per second, to the hot path for a rare event. Work that must survive belongs to an Agent run.
**Invariant:** INV-16 is untouched: reads have no effects; metering is keyed per request (CT-043).
**Failure mode:** a frontend crash drops ≈ 1/N of in-flight deep requests. *Mitigation:* SDK retry; frontends drain gracefully during deploys (stop admitting, finish in-flight work up to the max deadline).
**Status of A2-150:** promoted from LEAD (E5) to **re-derived** in this note.

### D3 — Bind by the replica-set binding rule and thread the read set as a type
**Decision:** As in DD3: the newest `R` with ≥ h_min activated replicas per touched shard group; `ReadSet` is a typed input; no re-bind; the hot window is ≥ 10× the max deadline; one `R` and one `K` per trace.
**Options considered:** (a) bind per shard call (the newest available); (b) bind once with no replica rule; (c) the binding rule.
**Why not the others:** (a) is FS-01's torn read. (b) leaves hedges without a valid target during activation skew, so a slow shard becomes partial instead of hedged.
**Invariant:** INV-11, INV-8, INV-10.
**Failure mode:** activation stalls on one replica, so the newest `R` lacks h_min for a long time and the region serves `R−1`. *Mitigation:* the activation-lag alarm (CT-075, K2). The token discloses `R`, and the L1i lane includes activation lag (B3 D6).

### D4 — Absolute deadline at ingress, remaining duration on the wire, stage caps, and the deadline-safety lint
**Decision:**
- The deadline is fixed on the gateway's monotonic clock at ingress. Each hop receives `deadline_remaining_ms`, already net of elapsed time (F4: no cross-host wall-clock comparison; INV-7 W3).
- Each node gets min(parent remaining − downstream reserve, stage cap). Backends check at dequeue and at each stage.
- Every template satisfies Σ caps + `max_queue_ms` + margin ≤ the tier deadline (§5.4).
- An outgoing deadline is never above the incoming remaining time, and is never a hardcoded constant.

**Options considered:** (a) fixed per-call timeouts; (b) absolute timestamps on the wire; (c) remaining-duration propagation with caps.
**Why not the others:** (a) gives SRE's 10 s → 20 s → wasted-work cascade and bimodal thread exhaustion (F4). (b) depends on synchronised clocks (F4).
**Invariant:** INV-H2-a (deadline safety); REQ-B1-35.
**Failure mode:** a backend ignores the deadline and keeps computing. *Mitigation:* the "work after deadline" counter per backend, alarms, and the dequeue drop.

### D5 — Scatter-gather: per-shard sub-deadlines, budgeted hedging at p95, adaptive replica selection, probation, adaptive coverage wait
**Decision:** As in DD1.
- **Hedge** idempotent reads (shard, content GET, query encode, KE candidate calls) at the per-(backend, tier, shard group) sliding p95, with the delay floored at 2 RTT. The budget is ≤ 5% per backend (token bucket); hedges switch off under overload or deep shedding, run at lower criticality, and the loser is cancelled.
- **Never hedge** heavy rerank (14.6 ms of GPU each; it falls back instead) or live fetch (origin politeness, HD-11; C6 coalesces instead).
- Replicas are chosen by EWMA plus queue length, with power-of-two choices.

**Options considered:** (a) wait for all shards; (b) hedging only; (c) replica selection only; (d) tied requests; (e) the combination.
**Why not the others:** (a) gives a 62.6% all-on-time rate. (b) wastes load under correlated slowness. (c) cannot fix in-flight stragglers (F3, F8). (d) needs cross-server cancellation inside G5's shard service; it is kept as an evolution step.
**Invariant:** INV-H2-d (bounded amplification); REQ-B2-10.
**Failure mode:** a hedge storm during an N−1 replica event (T0 nodes at 92% → 97%). *Mitigation:* the budget plus the off-switch; capacity alarms at 90%.

### D6 — A degradation lattice, with `PARTIAL_RESULTS` reasons, coverage and a partiality SLO
**Decision:** Nodes fall into three classes:
- **CORRECTNESS**, which fail closed: read-set binding, hard filters, the deny filter, region and tenant checks, lite's allow-list, SSRF checks on live URLs.
- **REQUIRED_ONE_OF**: at least one baseline generator must return. If none does, B1's rule applies: 504 with no results, else 200 + PARTIAL.
- **DEGRADABLE**: each with a declared fallback and reason (§5.4).

`PARTIAL_RESULTS` details carry the reasons (both profiles) and the coverage (`extended`), as in CT-H2-4. The partiality SLO bounds the rate.
**Options considered:** (a) fail the whole request on any backend loss (a strict mode); (b) silent best effort; (c) the lattice with disclosure, with coverage reported as Vespa reports it (F7).
**Why not the others:** (a) turns one slow shard in 47 into an outage. (b) violates INV-8, and agents cannot tell a degraded answer from a negative one. DI-032: "omitting a required exact filter is never a valid degradation".
**Invariant:** INV-8, INV-20, INV-H2-c (never-degradable correctness nodes).
**Failure mode:** partial results become routine and invisible in averages. *Mitigation:* the partiality SLO, per-reason rates, worst-slice reporting (REQ-B4-12).

### D7 — Interest-counted cancellation with remote cancel and eviction
**Decision:** As in DD2: root cancellation cascades; shared nodes are cancelled at interest zero; remote cancel RPCs; eviction of aborted entries; work-after-cancel metering. A client disconnect cancels the remaining synchronous SSE stages (B1 D6 vi), but never a durable job (I4).
**Options considered:** (a) tree cancellation that ignores sharing; (b) no cancellation (let work finish); (c) interest counting.
**Why not the others:** (a) starves a live consumer of a shared node (REQ-A6-10's test case). (b) wastes the losers of every race and every timeout (F1, F3).
**Invariant:** INV-6 (work nobody wants stops being spent).
**Failure mode:** a callee ignores cancel. *Mitigation:* work-after-cancel alarms per backend (D4).

### D8 — Memoisation per request, coalescing per tenant and region, no cross-request memo of intermediate nodes at C0
**Decision:**
- **Request scope:** every node is memoisable on `(op, params, inputs)` under the bound read set.
- **Cross-request scope:** only whole requests (coalescing on the result-cache key) plus two pure, version-keyed node types: query embedding keyed on (normalised text, encoder generation), and content reads, whose single-flight is the content cache's own (E1/G5).

**Options considered:** (a) a global memo of every node; (b) request memo only; (c) request memo plus a narrow cross-request set.
**Why not the others:** (a) makes every node a cache, with tenant and side-channel exposure and invalidation per release. (b) leaves hot-key stampedes on identical agent requests.
**Invariant:** INV-11 (no version mixing), DI-133 (tenant scope).
**Failure mode:** a coalesced creator with a short deadline. *Mitigation:* joiners always have later deadlines, and interest counting keeps the instance alive (DD2).

### D9 — Read-set-bound exact-repeat cache, tenant-keyed, removal filtered at read; semantic reuse at C1
**Decision:** As in DD5. Proposed worksheet changes: `result_cache_ttl_s` 3,600 → 600 (a cap; effective 60–120 s) and `result_cache_hit` 0.10 → 0.05 (K1 measures). The bounded-staleness variant is sent to X2.
**Options considered:** (a) a TTL-only cache keyed without `R`; (b) a strict-`R` cache; (c) bounded-staleness hits; (d) a semantic answer cache at C0.
**Why not the others:** (a) serves rankings from a release the request did not bind (INV-11) and breaks B1 D9. (c) amends RM-F. (d) breaks ranking stability and INV-8.
**Invariant:** INV-4, INV-11.
**Failure mode:** a suppression lands between fill and hit. *Mitigation:* read-time filtering against the current deny set; a hit with a suppressed member becomes a miss (FS-10).

### D10 — Layered admission on execution units with criticality partitions; isolation per tenant
**Decision:** As in DD4: J1 buckets (429) → H2 `admit()` on EU (503 before work) → criticality propagated → backend priority queues with dequeue drops → client-side adaptive throttling → per-tenant EU caps and per-execution cost caps. Job tool calls carry JOB criticality, and their partition floor is 0.05.
**Options considered:** (a) static RPS limits only; (b) per-class QPS (B1 D7) only; (c) layered cost-aware admission.
**Why not the others:** (a) goes stale as fleets scale (F6, Netflix). (b) lets deep traffic (15× cost) starve auto inside one bucket class.
**Invariant:** a shed request performed no work; tenant floors hold.
**Failure mode:** EU weights are wrong, so the limiter admits too much GPU work. *Mitigation:* the adaptive limit reacts to latency regardless of the weights, and K4 recalibrates the weights.

### D11 — One retrying layer; hedges are not retries; "don't retry" is honoured end to end
**Decision:** As in DD4 (SDK only; H2 hedges once; model calls fall back; `OVERLOADED_DONT_RETRY` is final; 503s carry `Retry-After`).
**Options considered:** (a) retries at every layer; (b) one layer.
**Why not (a):** 243× amplification (A6-109); SRE's "layer immediately above" rule (F6).
**Invariant:** INV-H2-d.
**Failure mode:** a retry storm after a regional 503. *Mitigation:* `Retry-After`, full jitter in the SDKs, and the client-side throttle.

### D12 — Spans at every node, tail-based retention, and explain by replay
**Decision:** A span at every invocation boundary (F1).
- **Kept at 100%:** traces with an error, `PARTIAL_RESULTS`, > p99 latency, or a hedge.
- **Also kept:** a 1% head sample, and debug traces on a per-tenant flag. Roughly 3% in total, ≈ 145 GB/day against 4.8 TB/day for all of them.
- **No candidate lists stored.** "Why was URL X missing?" is answered by **replaying** the request in explain mode against the same read set. That works within the hot window (15 min), or within pin retention at C2. The replay is exact on non-generative tiers (B1 D9) and captures per-node membership of X: generated by, rank, dropped by.
- **ZDR:** no raw query or content in spans; the caller resubmits the query to explain it.

**Options considered:** (a) log candidate lists per request; (b) head sampling only; (c) tail retention plus replay.
**Why not the others:** (a) means terabytes per day and ZDR exposure. (b) misses most error and slow traces (F10).
**Invariant:** INV-5 (lineage through the token), DI-133.
**Failure mode:** a replay differs because `R` has aged out. *Mitigation:* the replay states its bound `R` and refuses (409 `RELEASE_NOT_RETAINED` semantics) rather than explaining against another release (INV-8).

---

## 8. Trade-offs and alternatives (concrete technologies compared by mechanism)

| Concern | Chosen | Alternatives (mechanism) | Why chosen | Switch when | Exa (labelled) |
|---|---|---|---|---|---|
| Execution model | typed plan + in-process executor (D1) | imperative chains; a durable workflow engine (event-sourced, per-step persistence); reactive futures library without a graph schema; mesh-level resilience (proxy hedges and retries) | request semantics (coverage, read set, memo) need the runtime at every I/O boundary | never for interactive paths; jobs already use I4 | **DISCLOSED** (Canon, 2026-04-17; F1): typed serialisable DAG, pull-based, memoised, cascading cancellation, traced, totality-checked |
| Tail control | hedge at p95 + ARS + probation + coverage wait (D5) | wait-for-all; tied requests (cross-server cancel); hedging alone (gRPC `hedgingPolicy`); proxy hedging on per-try timeout that keeps the first try (Envoy) | covers both independent and correlated slowness at ≈ 5% load | hedge win-rate < 30% → tied requests in G5 | **UNKNOWN**; Canon's example races indexes and cancels losers (INFERRED: alternatives, not shards) |
| Partial results | lattice + reasons + coverage (D6) | fail on any shard failure (a strict partial-results switch); soft timeout with coverage (Vespa) | agents need disclosed degradation, not outages | — | **DOCUMENTED** only as tier deadlines and our `PARTIAL_RESULTS` (B1, extended) |
| Deadlines | remaining duration + caps (D4) | fixed per-call timeouts; absolute timestamps | clock-skew immune; no wasted downstream work | — | **DISCLOSED** budget "250ms" (F1); mechanism UNKNOWN |
| Admission | J1 buckets → EU limiter with partitions → priorities (D10) | static RPS token buckets; per-class QPS only; queue-length shedding (CoDel, LIFO) | cost differs 15× between tiers; limits must adapt | measured mix flat → simplify to per-class QPS | **DOCUMENTED** per-team class QPS with queue headers (CL-031) |
| Retries | SDK only; hedges budgeted (D11) | per-layer retries; mesh retry budgets | bounded amplification (≈ 3.15×) | — | Exa SDKs: no automatic retry found (03_A3 F34) |
| Cache | strict-`R`, tenant-keyed, removal at read (D9) | TTL cache without release; bounded-staleness; semantic cache | keeps INV-11 and ranking stability | K1 shows exact repeats > 15% at 60–300 s gaps → reconsider bounded staleness via X2 | **INFERRED** from a probe (F12): a result cache with hits across ≈ 100 s, so probably not bound to a ≈ 60 s release |
| Tracing | spans + tail retention + replay (D12) | log candidate lists; head sampling | volume and ZDR | — | **DISCLOSED** "trace the exact path … which subsystem dropped the URL" (F1) |
| GPU calls | priority + deadline queue timeouts; no heavy-rerank hedging | hedge all model calls; fixed batching windows | GPU is 16% of cost (B2); fall back instead | — | **DISCLOSED** rerank runs once and is memoised (F1) |

---

## 9. Failure modes and drills

| # | Inject | A naive system shows | Detect (metric) | Recover | Invariant |
|---|---|---|---|---|---|
| 1 | one T0 shard replica +200 ms (GC, noisy neighbour) | 1 in 3 executions waits on a straggler | per-shard p99; hedge rate and win-rate | hedge at p95 on a replica holding `R`; ARS steers away; probation if persistent | INV-H2-a, INV-8 |
| 2 | a replica group cold-starts after a deploy (correlated) | hedges pile onto the other slow replicas | hedge win-rate collapses; partial rate ↑ | budget switches hedges off; coverage wait returns ≥ c_min with `shard_timeout`; deploys gated on warm-up (B2 D7) | INV-H2-d, INV-8 |
| 3 | read-GPU pool saturation (burst) | rerank queues blow the auto p99 | model queue depth; queue-timeout rejects | priority levels (lite > auto > deep > jobs); doomed calls rejected at the queue (F11); heavy → light fallback; shed deep | INV-8 |
| 4 | content-store p99 ×5; cache cold after failover (H-F4) | hydration stalls | GET p99; hit rate | hedged GETs; rerank what arrived; `CONTENT_UNAVAILABLE`; warm standby cache (B2 D10) | INV-8 |
| 5 | retry storm after a regional 503 | goodput collapses | retry ratio; client-throttle reject rate | `Retry-After`; jitter; adaptive throttle; "don't retry" | INV-H2-d |
| 6 | a release rolls over mid deep request (FS-02) | early nodes read `n`, later `n+1` | trace audit: 2 release ids | bind once; hot window 900 s ≥ 90 s | INV-11 |
| 7 | activation skew: the hedge target lacks `R` | a hedge returns another release's data | `RELEASE_NOT_LOADED` count | binding rule h_min = 2; never re-bind | INV-11, INV-8 |
| 8 | a replica's deny epoch passes `D_max` | it serves removed items | epoch lag per replica | routing excludes it (fail closed); region sheds if none is left (B3 D11) | INV-4 |
| 9 | query of death: a fingerprint crashes shards | 47 shards crash, then hedges crash 47 more | crash-with-fingerprint correlation | quarantine the fingerprint (no hedge or retry) and return 500; canary gating for new templates (F3) | INV-H2-d |
| 10 | a removal between cache fill and hit (FS-10) | a removed result served | remove-then-read test | read-time deny filter; hit → miss | INV-4 |
| 11 | one consumer of a shared embedding cancels (REQ-A6-10) | the other branch starves | sibling-fail count | interest counting | INV-H2-e |
| 12 | a backend ignores deadlines or cancel | wasted CPU, cascading slowness | work after deadline or cancel | alarm; dequeue drop; fix the callee | INV-H2-a |
| 13 | the live-fetch origin is slow for a `maxAgeHours: 0` burst | request-level failures | per-URL timeouts | per-URL deadline `T`; coalescing in C6; per-URL errors, never a re-rank | INV-8 |
| 14 | a region fails; its traffic shifts to the survivor (2×) | the survivor cascades (SRE) | in-flight EU at the limit | adaptive limit; shed order; region-pinned tenants refused, not failed over | INV-10 |

---

## 10. Evolution

| Stage | What runs | What changes, and what deliberately does not |
|---|---|---|
| **v0** (X4 S0: one host, 5×10⁶ docs, 5 req/s) | the same executor, templates, read-set binding, deadlines, `PARTIAL_RESULTS`, spans, result cache; one shard per tier, so no hedging | the contracts are identical from day one; hedging, ARS and the EU limiter stay configured off |
| **S1** (multi-shard, one region) | scatter with sub-deadlines; hedging plus budgets; ARS; adaptive limiter; criticality | caps tuned from measured histograms (REQ-B2-16) |
| **Design point** (10⁴ exec/s peak; 47 shards; 2 regions, 5 replicas) | everything above; region-bound tokens; partiality SLO; tail retention; replay explain | — |
| **10×** (10⁵ exec/s → ≈ 4.9M shard RPC/s) | **fan-out becomes the cost**: tier-first and cluster routing to touch fewer shards; larger shards; two-level aggregation; tied requests inside the shard service; per-query cost model in the limiter | **deliberately not:** durable request DAGs, cross-region hedging (INV-10), semantic answer caching at C0, speculative LLM calls on interactive tiers |

---

## 11. Invariants upheld, and how

- **INV-11** — the binding rule, `ReadSet` as a type, one `R` and `K` per trace, the hot window ≥ 10× the deadline (D3).
- **INV-4** — `DenyFilter` before top-k and after hydration (rule 4), the read-time cache filter (D9), routing away from replicas past `D_max`.
- **INV-8** — the lattice and reasons (D6), no silent re-bind (D3), explain-by-replay refuses on age-out (D12). The per-item suppression exception is respected (nothing disclosed).
- **INV-20 and INV-21** — CORRECTNESS nodes have no fallback; baseline generators are type-checked (rule 5).
- **INV-25** — every returned candidate passes a rerank or rescoring node (rule 5).
- **INV-5** — the token on every response, spans and replay (D12).
- **INV-6** — the cost ledger per instance; cancellation stops spend (D7); EU admission (D10).
- **INV-7** — latency names its clock (gateway ingress → last byte); deadlines are monotonic and remaining-duration (D4).
- **INV-10** — no cross-region hedges, retries or tokens.
- **INV-16** — reads have no effects; metering is keyed per request.

**Proposed for the register:**
- **INV-H2-a** deadline safety;
- **INV-H2-b** single I/O boundary;
- **INV-H2-c** never-degradable correctness nodes;
- **INV-H2-d** bounded amplification;
- **INV-H2-e** interest-counted cancellation.

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (Canon post, 2026-04-17; F1): a typed, serialisable DAG of 20+ node types, a 250 ms budget, pull-based laziness, memoised diamonds, cascading cancellation on timeout, disconnect or a lost race, traces at every boundary, totality checks.
> - **UNKNOWN** (no disclosure found as of 2026-11-29): hedging, per-shard deadlines, admission internals, partial-results policy.
> - **UNKNOWN**: whether a result cache sits in front of search, and its lifetime (F12; the live-API observation once cited here is omitted from the public edition, Q-51).

---

## Open questions

1. **Bounded-staleness cache hits** (X2). Should a request be allowed to bind a cached `R_{n−1}` that is ≤ s_max older than the newest release, amending RM-F, to restore ≈ 10% hit rates? *Hedge:* strict `R` now; K1 measures the exact-repeat gap distribution.
2. **ZDR and the result cache** (**q_candidate 2**; J2, K3). May ZDR tenants populate and hit the in-memory, tenant-keyed result cache and coalescing table (≤ 600 s)? *Hedge:* ZDR bypasses both by default; request-scope memo only.
3. **Answer's server deadline per model alias** (I1). B1 gives p50/p99 but no deadline. *Hedge:* 30 s for `standard`, larger for `research`, set by I1; H2 requires one.
4. **Exposing coverage in `compat`** (B1, X2). *Hedge:* reasons in both profiles; numeric coverage only in `extended` (INV-18).
5. **Measured shard latency distributions** (G1, G3, G5, K2). Stage caps, c_min and hedge delays are E5 until they are measured (REQ-B2-16).
6. **Tied requests inside the shard service** (G5): an evolution option if hedging's win-rate is low.
7. **Semantic cache scope** (**q_candidate 1**). Defer REQ-B4-15 (SHOULD, C0) to an opt-in, disclosed C1 candidate-reuse feature, because it breaks B1 D9's ranking stability. *Hedge:* deferred, as this note assumes.
8. **The lite T2 policy** (OQ-061, RK-036): lazy-on-under-fill versus speculative per H1 facets; the lite p99 slice decides.

## Spec requirements emitted

1. **REQ-H2-01 (MUST)** Every interactive request (Search, all tiers; Contents; Answer retrieval; Find Similar; job tool calls) executes as an instance of a versioned plan template through one executor, and every remote call goes through that executor. *Acceptance:* a trace audit finds no backend traffic without a parent executor span; templates are versioned artifacts.
2. **REQ-H2-02 (MUST)** Templates pass the seven §5.3 checks (totality, single I/O boundary, read-set typing and encoder/view compatibility, correctness placement, additive baseline with rescoring, deadline safety, hedge eligibility) before release. *Acceptance:* the checker rejects one negative fixture per rule.
3. **REQ-H2-03 (MUST)** Each request binds one read set at admission by the binding rule (the newest `R` activated on ≥ h_min replicas of every touched shard group) and never re-binds. *Acceptance:* the rollover-during-request and activation-skew tests; the trace audit shows one `R` and one `K` per trace (extends REQ-B3-06).
4. **REQ-H2-04 (MUST)** The deadline is fixed at gateway ingress, propagated as remaining duration on every hop, checked at dequeue and at each stage, and an outgoing deadline never exceeds the incoming remaining time. *Acceptance:* injected clock skew of ±5 s changes no outcome; a hardcoded-timeout lint; a work-after-deadline metric per backend.
5. **REQ-H2-05 (MUST)** For every template, Σ stage caps on the critical path + `max_queue_ms` + the serialisation margin ≤ the tier deadline. *Acceptance:* a checker rule, plus a fault test in which every stage hits its cap and the response still meets the deadline (extends REQ-B1-35).
6. **REQ-H2-06 (MUST)** Shard RPCs carry sub-deadlines. Idempotent reads are hedged at the sliding p95 of their (backend, tier, shard group), only to replicas holding the bound `R`, with the loser cancelled. *Acceptance:* delay one shard and see a hedge and the deadline met (REQ-B2-10); hedges target only replicas listing `R`.
7. **REQ-H2-07 (MUST)** Hedges are limited to ≤ `hedge_extra_frac` of RPCs per backend by a token budget, run at lower criticality, and are disabled when the backend signals overload or the region sheds deep traffic. Heavy rerank and live fetch are never hedged. *Acceptance:* the hedge ratio stays ≤ budget under an N−1 replica fault at peak load.
8. **REQ-H2-08 (SHOULD)** Replica choice uses EWMA service time and piggybacked queue length, with latency-induced probation and shadow probes. *Acceptance:* a slowed replica's share falls below 10% within 30 s and recovers after the fault clears.
9. **REQ-H2-09 (MUST)** Scatter returns after the tier's minimum coverage plus a bounded adaptive wait, or at the stage cap. Coverage is computed per tier in documents of `R`. *Acceptance:* a coverage-accounting test with known shard sizes.
10. **REQ-H2-10 (MUST)** Every node is CORRECTNESS, REQUIRED_ONE_OF or DEGRADABLE. CORRECTNESS nodes have no fallback and fail closed. Each DEGRADABLE node declares a fallback and a reason code. *Acceptance:* a failure-injection matrix per node class: a hard-filter failure never yields unfiltered results; a heavy-rerank failure yields light order plus the reason.
11. **REQ-H2-11 (MUST)** `PARTIAL_RESULTS` carries `details.reasons` in both profiles and `details.coverage` in `extended` only, at most once per response, with a count (refines REQ-B1-33). *Acceptance:* schema tests per profile; an INV-18 compat validation.
12. **REQ-H2-12 (SHOULD)** The partiality SLO (`slo_partial_lite`, `slo_partial_auto`) is measured per region per hour and alarmed. *Acceptance:* the K2 metric exists; an alarm test.
13. **REQ-H2-13 (MUST)** Cancellation is interest-counted: a shared node is cancelled only at interest zero or root cancellation; remote calls receive a cancel; aborted or failed memo entries are evicted. *Acceptance:* REQ-A6-10's test (cancel one of two branches sharing the query embedding; the other completes); a work-after-cancel metric.
14. **REQ-H2-14 (MUST)** Within a request, identical node invocations under the bound read set run once. Hydration reuses rerank's content reads. *Acceptance:* the trace shows one `EncodeQuery` per request and content GETs ≤ the distinct `obs_id`s read.
15. **REQ-H2-15 (SHOULD)** Identical concurrent requests (same result-cache key) coalesce onto one execution, kept alive by interest counting. Each caller is metered in full. *Acceptance:* 50 concurrent identical requests cause one execution and 50 metering events.
16. **REQ-H2-16 (MUST)** The exact-repeat result cache keys on the canonical request with every option and profile, the tenant, the policy class, the freshness policy, the template version and the bound `R`. It is reachable only by requests that bound the same `R`, filters every hit against the current deny set, bypasses live-fetched content, and lives ≤ min(hot retention of `R`, `result_cache_ttl_s`). *Acceptance:* remove-after-fill (a hit becomes a miss); a cross-tenant isolation test; a release-rollover miss test (extends REQ-B1-15).
17. **REQ-H2-17 (MAY, C1)** Session-scoped semantic candidate reuse: re-rank the cached candidates of a near-duplicate query in the same session and `R`. Opt-in, disclosed in `extended`, disabled for QC-02/07/08 and on any hard-parameter difference. *Acceptance:* a ranking-stability test with the feature off; the disclosure field present when it is on.
18. **REQ-H2-18 (MUST)** System admission (`admit()`, CT-H2-6) admits execution units against an adaptive per-region limit with criticality partitions (floors: interactive 0.80, deep 0.15, jobs/batch 0.05) and sheds with `503 SERVICE_OVERLOADED` before any work, in the order batch → deep → auto → lite above the floors. *Acceptance:* an overload test shows goodput held and the shed order respected; shed requests show zero downstream spans.
19. **REQ-H2-19 (MUST)** Every internal call carries ExecContext (CT-H2-1), including criticality. Backends drop work at dequeue when the remaining time is less than their expected service time, and the model gateway maps criticality to priority and remaining time to a queue timeout. *Acceptance:* a doomed-request test at each backend type.
20. **REQ-H2-20 (MUST)** Only the SDK retries whole requests. The executor does not retry shard or model calls (it hedges once or falls back), honours `OVERLOADED_DONT_RETRY`, and applies client-side adaptive throttling per backend. *Acceptance:* an amplification test shows ≤ 3.15 attempts per logical shard call under a failing backend.
21. **REQ-H2-21 (MUST)** Per-tenant isolation: per-tenant caps on EU in flight (default ≤ 10% of the region limit), a per-execution shard cost cap with coverage, and tenant-keyed caches and coalescing. *Acceptance:* one tenant flooding deep requests leaves another tenant's auto p99 within SLO.
22. **REQ-H2-22 (MUST)** Every node emits a span (CT-H2-5). Traces with errors, partial results, > p99 latency or hedges are kept at 100%, the rest sampled; no raw query or content is kept under ZDR. *Acceptance:* the span schema validates; a ZDR trace contains no query text.
23. **REQ-H2-23 (SHOULD)** An explain mode replays a request against its read-set token within retention and reports, for a named URL, the generators, ranks and dropping node. It refuses when `R` is no longer retained. *Acceptance:* a fixture where a URL is dropped by a hard filter is explained exactly.
24. **REQ-H2-24 (MUST)** Deep-lite and deep loops run as append-only expansions of one instance under one read set, with search, token and deadline budgets. The loop stops when remaining < p95(one iteration) + the synthesis reserve, with `PARTIAL_RESULTS{loop_budget}`. *Acceptance:* budget-injection tests (extends REQ-B1-38); the trace shows one `R`.
25. **REQ-H2-25 (MUST)** A query fingerprint that correlates with shard crashes is quarantined (no hedge or retry) for a configured period, and new template versions roll out behind canary gating. *Acceptance:* a crash-injection test where hedges do not multiply crashes.
26. **REQ-H2-26 (MUST)** Executor overhead (scheduling, memo, spans) stays ≤ 2 ms p50 per lite request and ≤ 5 ms per auto request. *Acceptance:* span self-time on the K1 load test.

## Register deltas

### Sources
- S-H2-01 · Composing a Search Engine (Canon) · post · exa · E1 · 2026-04-17 · 2026-11-29T23:07:52Z · https://exa.ai/blog/composing-a-search-engine · read (re-read of S-005)
- S-H2-02 · Introducing Exa Instant · post · exa · E1 · 2026-02-12 · 2026-11-29T23:11:34Z · https://exa.ai/blog/exa-instant · read
- S-H2-03 · The Tail at Scale (Dean, Barroso), CACM 56(2) · paper · distributed systems · E4 · 2013-02 · 2026-11-29T23:08:09Z · https://www.barroso.org/publications/TheTailAtScale.pdf · read; https://cacm.acm.org/research/the-tail-at-scale/ INACCESSIBLE (HTTP 403 at 2026-11-29T23:08:09Z)
- S-H2-04 · gRPC Deadlines guide · docs · RPC · E4 · living · 2026-11-29T23:08:59Z · https://grpc.io/docs/guides/deadlines/ · read
- S-H2-05 · gRPC Cancellation guide · docs · RPC · E4 · living · 2026-11-29T23:08:59Z · https://grpc.io/docs/guides/cancellation/ · read
- S-H2-06 · gRFC A6: gRPC Retry Design (hedging, throttling) · design doc (OSS) · RPC · E4 · last updated 2024-08-23 · 2026-11-29T23:08:59Z · https://github.com/grpc/proposal/blob/master/A6-client-retries.md · read
- S-H2-07 · Site Reliability Engineering, ch. "Handling Overload" · book chapter · SRE · E4 · 2016 · 2026-11-29T23:09:15Z · https://sre.google/sre-book/handling-overload/ · read (equation image read)
- S-H2-08 · Site Reliability Engineering, ch. "Addressing Cascading Failures" · book chapter · SRE · E4 · 2016 · 2026-11-29T23:09:15Z · https://sre.google/sre-book/addressing-cascading-failures/ · read
- S-H2-09 · Vespa: Graceful Query Coverage Degradation · docs · search engines · E4 · living · 2026-11-29T23:09:43Z · https://docs.vespa.ai/en/performance/graceful-degradation.html · read
- S-H2-10 · Envoy: HTTP routing (timeouts, retries, hedging) · docs · proxies · E4 · living · 2026-11-29T23:10:10Z · https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/http/http_routing · read
- S-H2-11 · Envoy: Circuit breaking · docs · proxies · E4 · living · 2026-11-29T23:10:10Z · https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/upstream/circuit_breaking · read
- S-H2-12 · Go `golang.org/x/sync/singleflight` v0.25.0 · OSS docs · concurrency · E4 · 2026-10-15 · 2026-11-29T23:10:20Z · https://pkg.go.dev/golang.org/x/sync/singleflight · read
- S-H2-13 · W3C Trace Context · spec · observability · E4 · 2021-11-23 · 2026-11-29T23:10:30Z · https://www.w3.org/TR/trace-context/ · read
- S-H2-14 · OpenTelemetry: Sampling · docs · observability · E4 · living · 2026-11-29T23:10:30Z · https://opentelemetry.io/docs/concepts/sampling/ · read
- S-H2-15 · Amazon Builders' Library: Fairness in multi-tenant systems · engineering write-up · multi-tenancy · E4 · undated · 2026-11-29T23:10:39Z · https://aws.amazon.com/builders-library/fairness-in-multi-tenant-systems/ · read
- S-H2-16 · Amazon Builders' Library: Using load shedding to avoid overload · engineering write-up · overload · E4 · undated · 2026-11-29T23:10:39Z · https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/ · read
- S-H2-17 · Netflix concurrency-limits (README) · OSS · overload · E4 · living · 2026-11-29T23:10:55Z · https://github.com/Netflix/concurrency-limits · read
- S-H2-18 · C3: Cutting Tail Latency in Cloud Data Stores via Adaptive Replica Selection (NSDI 2015) · paper (abstract page) · distributed systems · E4 · 2015-05 · 2026-11-29T23:11:03Z · https://www.usenix.org/conference/nsdi15/technical-sessions/presentation/suresh · read (abstract only)
- S-H2-19 · Elasticsearch: Search shard routing (adaptive replica selection) · docs · search engines · E4 · living · 2026-11-29T23:11:15Z · https://www.elastic.co/docs/reference/elasticsearch/rest-apis/search-shard-routing · read
- S-H2-20 · Elasticsearch: Search settings · docs · search engines · E4 · living · 2026-11-29T23:11:09Z · https://www.elastic.co/docs/reference/elasticsearch/configuration-reference/search-settings · read; nothing relevant, not cited
- S-H2-21 · GraphQL DataLoader (README) · OSS · data loading · E4 · living · 2026-11-29T23:11:23Z · https://github.com/graphql/dataloader · read
- S-H2-22 · Triton Inference Server: Batchers (dynamic batcher, priority, queue policy) · docs · model serving · E4 · living · 2026-11-29T23:12:26Z · https://github.com/triton-inference-server/server/blob/main/docs/user_guide/batcher.md · read

### Claims (load-bearing; provisional ids)
- CL-H2-1 · Canon: typed serialisable DAG, 20+ node types, 250 ms budget, pull-based, memoised diamonds, cascading cancellation (timeout, disconnect, race loss), traces at every boundary, totality; direct network calls defeat cancel, cache and trace · E1 · serving · 2026-04-17 · VERIFIED · S-H2-01
- CL-H2-2 · Exa Instant "sub-200ms" was measured client-side with ≈ 50 ms of network · E1 · serving · 2026-02-12 · VERIFIED · S-H2-02
- CL-H2-3 · Hedging after the p95 limits extra load to ≈ 5%; BigTable p99.9 1,800 → 74 ms at +2% requests; tied requests −38% at p99.9 with < 1% overhead; techniques need uncorrelated slowness · E4 · tail latency · 2013-02 · VERIFIED · S-H2-03
- CL-H2-4 · Fan-out over 100 servers with a 1 s per-server p99 makes 63% of requests > 1 s; the slowest 5% of leaves account for half of the root p99 · E4 · 2013-02 · VERIFIED · S-H2-03
- CL-H2-5 · gRPC converts a deadline to a remaining timeout to shield against clock skew; servers must stop spawned work themselves · E4 · living · VERIFIED · S-H2-04, S-H2-05
- CL-H2-6 · Client adaptive throttling rejects with max(0, (requests − K·accepts)/(requests + 1)); retries capped at 3 per request and 10% per client; criticality propagates · E4 · 2016 · VERIFIED · S-H2-07, S-H2-08
- CL-H2-7 · gRPC hedging: `maxAttempts` ≤ 5, `hedgingDelay`, token-based throttling (−1 per failure, +ratio per success, off at ≤ max/2) · E4 · 2024-08-23 · VERIFIED · S-H2-06
- CL-H2-8 · Envoy's hedge on per-try timeout does not cancel the initial request · E4 · living · VERIFIED · S-H2-10
- CL-H2-9 · Vespa reports coverage and degraded reasons; adaptive node timeout waits after minimum coverage for 0.2–0.3 × the remaining time · E4 · living · VERIFIED · S-H2-09
- CL-H2-10 · Adaptive replica selection: up to 3× at p99.9 (C3); Elasticsearch uses response time, service time and queue size by default · E4 · 2015; living · VERIFIED · S-H2-18, S-H2-19
- CL-H2-11 · Triton supports priority levels and per-request queue timeouts with reject or defer · E4 · living · VERIFIED · S-H2-22
- CL-H2-12 · Under a ≈ 60 s release cadence a release-keyed result cache lives 60–120 s; the plausible hit rate is ≈ 3–5%, adding +148 exec/s (+3.5%) · E5 · H2 · 2026-11-29 · PROPOSED · this note

### Glossary
- **Hedged request:** a copy of an idempotent read sent to another replica after a delay (here, the p95); the first reply wins and the loser is cancelled.
- **Tied request:** copies enqueued on two servers that cancel each other when one starts.
- **Coverage:** the share of the bound release's documents (per tier) actually evaluated.
- **Degradation lattice:** the CORRECTNESS / REQUIRED_ONE_OF / DEGRADABLE classification of nodes, with a declared fallback and reason per degradable node.
- **Execution unit (EU):** the admission cost unit; one full-cascade retrieval execution = 1.
- **Criticality:** the priority class carried on every internal call (LITE, INTERACTIVE, DEEP, JOB, BATCH).
- **Binding rule:** the newest release activated on ≥ h_min replicas of every touched shard group.
- **Deadline safety:** Σ caps + queue ≤ the tier deadline.
- **Interest-counted cancellation:** a shared node is cancelled only when no consumer still wants it.
- **Partiality SLO:** a cap on the rate of partial responses.
- **Explain-by-replay:** reconstructing why a URL was dropped by re-running the request against its read set.
- **Latency-induced probation:** temporarily excluding a slow replica while shadow-probing it.
- **Query-of-death quarantine:** blocking a query fingerprint that correlates with shard crashes.
- **Goodput:** throughput completed within the client's deadline without error.
- **Alias:** Canon (Exa's request-DAG orchestrator, E1) ≈ our executor plus plan templates.

### Contracts
- CT-H2-1 ExecContext envelope · H2 → G5, F5, E3 (CT-016), E1/G5 content store, C6, live stores, version index · remaining deadline, criticality, read set, cancel, trace, cost owner.
- CT-H2-2 Shard query RPC · H2 → G5 · statuses `OK | RELEASE_NOT_LOADED | OVERLOADED_RETRY_ELSEWHERE | OVERLOADED_DONT_RETRY | DEADLINE_EXCEEDED | BAD_QUERY`; coverage; queue and service times.
- CT-H2-3 Plan-template schema, operator catalogue and type rules · H2 → H1, K1 · **refines CT-062**.
- CT-H2-4 `PARTIAL_RESULTS` details · H2 → clients · **refines CT-048**.
- CT-H2-5 Node span schema · H2 → K2, K1.
- CT-H2-6 Admission signal and `admit()` · H2 ↔ J1 · refines CT-044 semantics (503 before work).
- CT-016 consumer requirements (to E3): accept the remaining deadline as a queue timeout and criticality as a priority level; reject doomed calls.

### Invariants
- **INV-H2-a (new) Deadline safety:** no node starts work it cannot finish before its deadline; every outbound call carries the remaining budget; Σ caps + queue ≤ the tier deadline. Test: REQ-H2-04/05.
- **INV-H2-b (new) Single I/O boundary:** every remote call of a serving request goes through the executor. Test: REQ-H2-01.
- **INV-H2-c (new; refines INV-8 and INV-20):** correctness nodes never degrade; every degradation is a declared fallback with a disclosed reason. Test: REQ-H2-10.
- **INV-H2-d (new) Bounded amplification:** hedges ≤ budget per backend; one retrying layer; off under overload. Test: REQ-H2-07/20.
- **INV-H2-e (candidate) Interest-counted cancellation.** Test: REQ-H2-13.
- **INV-11 refined:** binding under independent replica activation uses the binding rule (REQ-H2-03).

### Conflicts
- CF-H2-1 · B1 D9 keys the result cache on the tenant *policy class*; A6-108 / DI-133 require tenant scope · H2 adopts `tenant_id` in the key (no wire change) · X2 folds into B1.
- CF-H2-2 · B4 D10 / REQ-B4-15 (semantic cache, SHOULD) vs B1 D9 ranking stability and INV-8 · H2 defers to C1 opt-in candidate reuse · q_candidate 1.
- CF-H2-3 · worksheet `result_cache_ttl_s` 3,600 and `result_cache_hit` 0.10 vs a release-bound cache at Δ ≈ 60 s (extends Y2 R4) · proposed changes below.
- CF-H2-4 · the reference's undocumented cache lifetime vs our strict-`R` cache · reference comparison only; bounded staleness to X2.

### Open questions
- OQ-H2-1 bounded-staleness cache binding (X2) · OQ-H2-2 ZDR and caching (J2, K3; q_candidate) · OQ-H2-3 Answer deadline per model (I1) · OQ-H2-4 coverage in `compat` (B1, X2) · OQ-H2-5 measured shard latency distributions for caps (G1, G3, G5, K2) · OQ-H2-6 tied requests in the shard service (G5) · OQ-061 lite T2 policy (H1, H2; lite p99 slice).

### Risks
- RK-H2-1 · hedges amplify load under correlated slowness or N−1 capacity · medium/high · budget, off-switch, probation · H2, G5.
- RK-H2-2 · partial results become routine and invisible · medium/high · partiality SLO, per-reason alarms · H2, K2.
- RK-H2-3 · executor overhead consumes lite's 12 ms slack · medium/medium · ≤ 2 ms budget, speculative starts, measured self-time · H2.
- RK-H2-4 · trace data leaks query content for ZDR tenants · low/high · no raw text in spans; replay requires resubmission · H2, K2, K3.
- RK-H2-5 · the release-bound cache hit rate is lower than assumed · medium/low · +3.5% executions; K1 measures · H2, K1.
- Updates: RK-029 mitigated by the C1 deferral (D9); RK-036 mitigated by lazy or speculative T2 and the lite caps; RK-038 mitigated by EU admission (D10); RK-044 mitigated by `ReadSet` typing and the trace audit (D3).

### Design inputs (proposed `assumptions.csv` changes and new rows; REQ-B2-02)
- `result_cache_ttl_s` 3,600 → **600** (cap; effective 60–120 s under Δ ≈ 60 s) · E5 · this note D9.
- `result_cache_hit` 0.10 → **0.05** · E5 · this note DD5 (K1 measures).
- New: `hedge_extra_frac` 0.05 (E4-anchored, F3) · `slo_partial_lite` 0.01, `slo_partial_auto` 0.005 · `cap_auto_*` and `cap_lite_*` (the §5.4 caps) · `max_queue_lite_ms` 250 · `hot_binding_window_s` 900 (B3 D4) · `trace_bytes_per_req` 14,000, `trace_keep_frac` 0.03 · `eu_lite` 0.6, `eu_auto` 1, `eu_deep_lite` 5, `eu_deep` 15, `eu_find_similar` 0.3, `eu_contents_cached_url` 0.02, `eu_contents_live_url` 0.2 · `limiter_floor_interactive` 0.80, `limiter_floor_deep` 0.15, `limiter_floor_jobs` 0.05 · `tenant_eu_cap_frac` 0.10 · `executor_overhead_lite_ms` 2.
- To G5: implement CT-H2-2 (statuses, coverage, dequeue drops, cancel, multi-release residency within the hot window); tied requests as an evolution option.
- To E3: CT-016 priority levels and deadline queue timeouts; the light, heavy and encoder pools are distinct priorities within the read pool.
- To H1: author templates in CT-H2-3; the lite T2 facet; the baseline fallback plan when classification misses its cap.
- To H4: fallback lattice heavy → light → fused; deep-loop policy inside `Expand`.
- To H5: hydration reuses memoised rerank reads; the highlight fallback reason.
- To J1: call `admit()`; propagate `max_queue_ms` per tier; tenant-keyed metering of cache hits and coalesced requests.
- To I4: tool calls carry JOB criticality and their own read set; durable work never runs inside an H2 instance.
- To K2: span schema, partiality SLO, hedge, retry, work-after-cancel and deadline metrics.
- A2-150 · status → re-derived (E5) in 41_H2 D2.
