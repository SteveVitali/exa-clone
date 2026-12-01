# 53_K2 — Observability and reliability: signals, SLOs, data quality, "why did URL X disappear?", failure domains, authoritative state, regional failover, drills, and a consensus/replication/fencing primer

**Stream:** K (cross-cutting, W3)
**Ledger rows covered:** K2, including the A5 gap G-3 amendment (the consensus/replication/fencing primer, §6)
**Researched:** 2026-11-30
**Author:** W3 row worker (Claude Opus 5.5)
**Depends on notes:** `docs/synthesis/Y2_contracts-and-hld-v1.md` (§4, §6, §7, §9.3, §11), Y3–Y10 (the K2-addressed contracts, risks and open questions), `14_B3` (F11, D3, D11, D12, D14), `27_E4` (D9–D12, drills), `39_G5` (§6.2, §6.7, D2, D6, D8, §9), `45_I4` (D2, D13, §9), `18_C4` (D2, D3, CT-C4-06), `24_E1` (D3, D9, D11, §7), `33_F5` (§10, REQ-F5-21/22), `41_H2` (F1, D12), `25_E2` (D12, CT-E2-7), `23_D3` (CT-D3-01), `51_J2` (F4, D2), `docs/design/capacity/` (assumptions and output)
**Confidence overall:** medium. The observability and fencing mechanisms are assembled from upstream decisions that are already specified, plus well-documented E4 practice. The availability targets, RPO/RTO values and the region-loss posture are PROPOSED E5 values. They rest on an unmeasured workload and on two operator choices (q-candidates 1 and 2).

---

## Verdict

1. **Four signal families, one id space.** Metrics are mergeable histograms with named populations. Spans cover the read path, with tail retention. Per-item **stamps and records** cover the write path, because tracing 10⁹ documents a day costs terabytes and a 32 B stamp says the same thing. **Audit records** (attempt log, epoch acknowledgements, purge receipts, fencing rejections) are kept like data. Every family is keyed on the same identifiers: `request_id`/trace id, read-set token, `doc_key`/`obs_id`, `op_id`, epoch. Telemetry is never on a request's correctness path, and it obeys the sink content classes (ZDR) (D1).
2. **SLOs page; causes don't.** There are three SLO classes. Availability and latency are per surface and region, measured at the gateway. Freshness uses the B3 lanes. Correctness SLIs are zero-tolerance audits plus canaries. Alerts use multi-window burn rates (14.4× over 1 h/5 min and 6× over 6 h/30 min page; 1× over 3 d/6 h opens a ticket). Partial results count as available but feed a separate completeness SLI (D2, D3). The proposed public target is **99.9% per month** for interactive surfaces. Exa's status page displays 99.99% for Search over 90 days with no stated method (F13). Matching it would need a US standby read region (q-candidate 1).
3. **Data-quality checks are a registry with two actions.** A **gate** check blocks an activation CAS. It must be precise and tied to an invariant. An **alarm** check opens a ticket or quarantines a slice. Checks run at four placements: fragment seal, cut, manifest and promotion. Drift is measured against a versioned reference, never against "yesterday" (D4).
4. **"Why did URL X disappear?" is a deterministic stage walk, not a log search.** The URL dossier (CT-K2-5) walks single-writer records in pipeline order: suppression → URL registry → politeness → attempt log → observation and heads → processing → selection verdict → derivation lineage → release membership → regional activation → read-path replay. It returns the **first blocking stage** with a closed reason code. The one missing record is added here: a per-release **membership change log** from the G5 publisher (CT-K2-6). The dossier is privileged and audited, and it never discloses suppression outside authorised roles (INV-8's exception) (D5).
5. **Failure domains are a hierarchy, and change is a failure domain too.** Process → node → AZ (one replica group per AZ) → region. Correlated-change domains (binary, config, model, policy, data definition) roll out one failure domain at a time. The data plane is statically stable: in a failure it never needs the control plane (D6).
6. **Authoritative state is a short register.** HD-2 makes versioned tables the truth, so most bytes (indexes, projections, caches, KVs) are class B, rebuildable at a cut. Class A is small apart from history: the observation layer and tables, KE tables and commit log, the removal service, registries, the job store, the ledgers and the key directory. Each class-A store declares replication, backup mechanism, RPO and RTO, restore order and a last-tested restore (D7). Bulk immutable bytes are protected by soft deletion and version retention, not by a second copy. Transactional stores use point-in-time backups to a separate account and region. Content-bearing backups expire inside RM2's 30 days, and **every restore loads the current deny set before any read path opens** (D8).
7. **The removal service is the one cross-region quorum.** HD-10's single write region has a flaw that this row surfaces. Under the current rules (B3 D11, E4 D10), a home-region loss stops deny-epoch heartbeats. Every read region would then cross `D_max` and fail closed, so one region's loss would become a global outage. The fix is narrow. Suppression records and the deny-epoch head live in a 5-voter consensus group: 2 voters in the home region, 2 in the EU and 1 witness in a third location. A removal is acknowledged only once it is durable in two regions (RPO 0), and epochs keep advancing when either serving region is lost (D9).
8. **Regional failover is asymmetric, and write promotion is never automatic.** If a read region is lost, its pinned tenants are refused (Exa-exact: no silent fallback). Non-pinned traffic moves to the US. If the home region is lost, writes freeze, the EU enters **FROZEN** mode (serve the last release, disclose it, measure floors against replicated versions rather than wall-clock time), and non-pinned US traffic spills to the EU under admission. The EU's read GPUs can carry roughly 40–50% of US mean load and roughly 10% of US peak. Promoting a new home is an operator-initiated, fully automated, fenced procedure after `T_promote` (PROPOSED 4 h), with a write-plane RTO ≤ 24 h (D10).
9. **Consensus guards pointers, not data** (the primer, §6). One linearizable coordination service per home region (5 voters across 3 AZs) carries every lease, epoch and pointer CAS: crawl ownership, committer epochs, the release registry, KE promotion, relay and scheduler leases. That is ≈ 2–3×10² writes/s, against ≈ 10⁵ fetch attempts/s and ≈ 2×10⁵ KE timestamps/s that never touch consensus individually. Every correctness lease is paired with a **fencing token checked by the resource**. When the resource cannot check (an origin server on the internet), the holder self-fences, a quiet period follows, and the overshoot bound is stated (D11).
10. **Drills are a program with pass criteria.** Cheap drills run continuously in production on a minimal blast radius: zombie writers, lost CAS responses, replica kills, lease expiry. AZ evacuation runs monthly. Restore tests run monthly per class-A store. A home-region-loss game day runs quarterly in a full-scale staging region, plus a read-only production rehearsal (D12).

---

## 0. Requirements

**Functional.**
- FR1. Explain any request: a span per DAG node, the read set it bound, and why a given URL was or was not returned (H2 FR5; Exa's Canon does the same, F14).
- FR2. Explain any document: where it is in the pipeline, why it is late, why it left the served set (the K2 ledger text).
- FR3. Measure every freshness lane (L0–L7, RM1, RM2) exactly, per region (REQ-B1-18, REQ-E4-17, REQ-F5-22).
- FR4. Measure coverage: the served set against tier quotas, refresh coverage, view coverage, KE coverage (with F6).
- FR5. Run data-quality checks that can stop a bad publication.
- FR6. Declare failure domains and survive the loss of any one AZ without losing authoritative state or interactive availability.
- FR7. Replicate and back up authoritative state with stated RPO and RTO. Restore without resurrecting removed content (FS-15).
- FR8. Specify regional failover for both directions (B3 D14: "K2 owns RPO, RTO and drills").
- FR9. Provide the consensus, replication and fencing substrate the ownership, commit and publication protocols assume (G5 §6.2 cites "K2 primer"; C4 D2 "a small linearizable store … X3 picks the technology").
- FR10. Run a failure-drill program over every plane's drill catalogue.

**Non-functional.**
- NFR1. Telemetry never fails or slows a request. Executor overhead including spans is ≤ 2 ms p50 on lite (H2 §0).
- NFR2. ZDR: no raw query, page text or answer text in any telemetry sink (DI-133; J2 D6).
- NFR3. Telemetry cost ≤ ≈ 2% of infrastructure cost (E5 budget; K4 prices it).
- NFR4. Dossier answer p95 ≤ 10 s for one URL (an internal tool).
- NFR5. Alerts: page precision ≥ 90%, page detection ≤ 5 min for a fast burn (E5, using the workbook's criteria, F8).

---

## 1. Numbers (design point Q-23; worksheet ids cited; new values E5)

| # | Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|---|
| N1 | External load | 4,000 mean / 10,000 peak | req/s, all endpoints | E5 anchored E1 | SLO denominators; error budget | `ext_req_per_s`, `ext_peak` |
| N2 | Requests per 30 days | ≈ 1.04×10¹⁰ | requests | E5 (N1 × 2.592×10⁶ s) | 99.9% → ≈ 1.04×10⁷ failed requests allowed; 43.2 min of full outage | derived |
| N3 | Spans | ≈ 70 per request, ≈ 14 KB; 4.8 TB/day if all kept, ≈ 145 GB/day at ≈ 3% kept | bytes/day | E5 | tail retention; no candidate lists | `41_H2` §1, D12 |
| N4 | Propagation stamps | ≈ 32 B per version × 20,668 versions/s ≈ 57 GB/day; 7 days ≈ 400 GB | bytes | E5 | stamps, not document traces | `27_E4` D12 |
| N5 | Attempt log | 9.55×10⁹ attempts/day × ≈ 100 B ≈ 0.96 TB/day raw, ≈ 0.3 TB/day at an assumed 3× columnar ratio; 30 days ≈ 9 TB | rows, bytes | E5 (row size and ratio assumed) | per-host detail lives in tables, not in metric labels | `attempts_per_day`; CT-C4-06 |
| N6 | Metric series | ≈ 10⁴ histogram series (≈ 1.6 KB per 10 s) + ≈ 10⁵ counters (16 B per 10 s) ≈ 150 GB/day raw | series, bytes | E5 budget | cardinality rule: no host, URL or tenant labels | this note |
| N7 | Membership change log | ≤ 2.8×10⁶ doc events per release × 1,440 releases/day × ≈ 24 B ≤ 97 GB/day (upper bound); 30 days ≤ 2.9 TB | events | E5 (bound from G5 §1.2 churn) | the dossier's "it left in release n" | `39_G5` §1.2 |
| N8 | Coordination writes | ≈ 15 session renewals/s (C4) + ≈ 64 observation-shard commit CAS/s + ≈ 64 docs-shard commit CAS/s + 1 registry CAS/60 s + ≈ 1 oracle high-water write/s + ≈ 10² relay, scheduler and partition lease renewals/s ≈ 2–3×10² | linearizable writes/s, home region | E5 | one small coordination service; no consensus per item | `18_C4` D2; `24_E1` D3; `39_G5` D2; `33_F5` N10 |
| N9 | Hot-path events that never touch consensus individually | ≈ 1.1×10⁵ fetch attempts/s; ≈ 10⁵ observation rows/s; ≈ 2×10⁵ KE timestamps/s | events/s | E5 | amortisation ≈ 10³× | `attempts_per_day`; `13_B2` §4.4; `33_F5` N10 |
| N10 | Cross-region replication | 11.5 TB/day ≈ 1.06 Gbit/s per read region; lag p99 ≤ 60 s (PROPOSED) | bytes, seconds | E5 | RPO for replicated classes | `repl_bytes_per_day`; `27_E4` D9 |
| N11 | Region seed | 599 TB ≈ 13.3 h at 100 Gbit/s | bytes, hours | E5 | RTO for a new read region; replicas must be pre-provisioned | `region_seed_bytes`, `region_seed_hours_100g` |
| N12 | DR copy vs history | DR copy ≈ 1 PB (metadata + served-set content packs); raw history 48.9 PB not replicated cross-region at C0 | bytes | E5 | declared loss class for history on region destruction | `24_E1` D11; `history_bytes` |
| N13 | Deny set | ≈ 125 MB filter, ≈ 10⁷ probes/s per region; `D_max` 10 min; RM1 p99 ≤ 15 min | bytes, probes/s, minutes | E5 | read-time authority; the cross-region quorum (D9) carries records, not probes | `14_B3` N8, D11 |
| N14 | EU spare read capacity | EU has 41 of 270 read GPUs; at ≈ 17.6 ms GPU per execution that is ≈ 2,330 executions/s. EU peak is ≈ 1,566/s, so spare is ≈ 760/s at peak (≈ 9% of US peak). EU mean is ≈ 626/s, so spare is ≈ 1,700/s at mean (≈ 48% of US mean) | executions/s | E5 (GPU-bound estimate; index-replica CPU not verified) | degraded spillover on home loss, not a full failover | `13_B2` §4.5; `region_share_primary` |
| N15 | US standby read region | 2 index replicas ≈ $0.92M/month + content store ≈ $53k + minimal GPUs ≈ $1.0M/month (≈ +12%); full-capacity hot standby (3 replicas + 229 GPUs) ≈ $2.5M/month (≈ +30%) | USD/month | E5 from `cost_index_fleet` ÷ 5 and the read-GPU line | q-candidate 1 | `13_B2` §4.12 |
| N16 | Fetch-ownership timing | lease TTL 10 s, renewal 1 s, view freshness `V` 3 s, pause margin 7 s, quiet period `Q` ≈ 33 s | seconds | E5 | primer timing table (§6.6) | `18_C4` D2 |

**Sensitivity.** Telemetry bytes are dominated by the attempt log (N5) and by what share of spans is kept (N3). Raising span retention from 3% to 10% adds ≈ 340 GB/day. The coordination load (N8) is insensitive to corpus size: it scales with shard count and fleet size, not with documents. The EU spillover fraction (N14) moves linearly with the EU GPU count. It is the number to change if the operator wants a better region-loss posture without a third region.

---

## 2. Findings (research)

### F1 — Raft: commit on a majority, terms as a logical clock, at most one leader per term, and leader reads need a majority round or a clock-dependent lease

**Claim:** Raft commits an entry once its leader has replicated it on a majority of servers, and stays available while any majority is up, so a five-server cluster tolerates any two failures. "Terms act as a logical clock": a server rejects a request carrying a stale term. Elections use randomized timeouts (e.g. 150–300 ms) under `broadcastTime ≪ electionTimeout ≪ MTBF`. Before serving a read-only request a leader must check it has not been deposed, by exchanging heartbeats with a majority or by a lease, which "would rely on timing for safety". Membership changes use "joint consensus", where majorities of the old and new configurations overlap.
**Status:** VERIFIED
**Evidence class:** E4 (paper)
**Evidence:** Ongaro and Ousterhout, "In Search of an Understandable Consensus Algorithm (Extended Version)", https://raft.github.io/raft.pdf (§5.1–5.4, §6, §8). Text extracted locally from the fetched PDF.
**Retrieved:** 2026-11-30T04:04:40Z
**Implication for the spec:** The coordination service (D11) is a majority-replicated log: 5 voters across 3 AZs tolerate one AZ loss plus one more voter. A leader's term, or its lease epoch, is the fencing token. The service serves authority-bearing reads linearizably. Lease-based fast reads are allowed only where a bounded-skew assumption is stated.
**Outline delta:** EXTENDS `14_B3` D12 (fencing rules) with the underlying replication model.

### F2 — Fencing tokens: a pause defeats a lease; the resource must check a monotone token; prefer a consensus system for correctness locks

**Claim:** A lease holder whose lease has expired can still make an unsafe change, because processes get paused. "A fencing token is simply a number that increases", and the storage server must actively check tokens. Locks for **efficiency** (avoiding duplicate work) differ from locks for **correctness** (keeping concurrent processes from interfering). A timing-based scheme's safety rests on bounded network delay, bounded process pauses and bounded clock error. The post advises a proper consensus system such as ZooKeeper, with fencing tokens enforced on every resource access under the lock.
**Status:** VERIFIED (re-fetched; also `14_B3` F11)
**Evidence class:** E4 (engineering write-up)
**Evidence:** https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html (published 2016-02-08)
**Retrieved:** 2026-11-30T04:05Z
**Implication for the spec:** The primer classifies every lease in the system as an efficiency or a correctness lease (§6.5). Correctness leases always carry a checked token. Efficiency leases (J1 spend leases, I4 quota slices, C3 group budgets) state a bounded overshoot instead.
**Outline delta:** CONFIRMS `14_B3` F11, `18_C4` D2; EXTENDS them with the efficiency/correctness split.

### F3 — Chubby: a coarse-grained lock and small reliable store, designed for availability and reliability rather than throughput

**Claim:** Chubby provides "coarse-grained locking as well as reliable (though low-volume) storage", and "the design emphasis is on availability and reliability, as opposed to high performance".
**Status:** PARTIALLY VERIFIED (abstract page only; the PDF was not read)
**Evidence class:** E4 (paper)
**Evidence:** https://research.google/pubs/the-chubby-lock-service-for-loosely-coupled-distributed-systems/
**Retrieved:** 2026-11-30T04:05Z
**Implication for the spec:** This is the shape of our coordination service: low volume (N8) and coarse grain (ownership of a vbucket, a publisher, a shard committer). It is never used per item.
**Outline delta:** CONFIRMS `18_C4` D2's "small linearizable store".

### F4 — etcd: linearizable by default, serializable reads may be stale, leases expire on wall-clock TTL, revisions are a logical clock

**Claim:** etcd is linearizable by default for all operations other than watches and `serializable` reads; a `serializable` read "may access stale data with respect to quorum". Leases expire by wall-clock TTL. Each operation that modifies the store gets a single increasing revision, usable as a logical clock. etcd does not ensure linearizability for watch operations, and it may abort operations during a leader election.
**Status:** VERIFIED
**Evidence class:** E4 (official docs)
**Evidence:** https://etcd.io/docs/v3.5/learning/api_guarantees/
**Retrieved:** 2026-11-30T04:05Z
**Implication for the spec:** The CT-K2-8 API has an explicit read mode. Watches are doorbells, never proof of currency (the same rule as E1's outbox, A6-051). A caller that gets an aborted operation during an election resolves it by `op_id` lookup, never by blind retry (INV-12).
**Outline delta:** EXTENDS `14_B3` D12(4) to the coordination service.

### F5 — ZooKeeper's leader-election recipe: ephemeral sequential nodes, watch the predecessor, ephemeral nodes vanish with their session

**Claim:** Each volunteer creates a znode with "both SEQUENCE and EPHEMERAL flags"; "the process that created the znode with the smallest appended sequence number is the leader". To avoid the herd effect, "it is sufficient to watch for the next znode down". "Nodes of the members that fail abnormally will be removed automatically".
**Status:** VERIFIED (the `current` URL returned 404; the r3.9.3 page was read)
**Evidence class:** E4 (official docs)
**Evidence:** https://zookeeper.apache.org/doc/r3.9.3/recipes.html (https://zookeeper.apache.org/doc/current/recipes.html: HTTP 404)
**Retrieved:** 2026-11-30T04:07Z
**Implication for the spec:** An election is an implementation of CT-K2-8 `lease()`: the sequence number or creation revision is the epoch. The herd rule applies to our 4,096 vbucket reassignments after a cell loss. Successors watch their predecessor, and the coordinator batches reassignments.
**Outline delta:** none (implementation option for X3).

### F6 — Dynamo: R + W > N gives a quorum-like system; sloppy quorums trade authority for availability, and "deleted items can resurface"

**Claim:** "Setting R and W such that R + W > N yields a quorum-like system". The common configuration is "(3,2,2)". Dynamo uses a "sloppy quorum" over "the first N healthy nodes" with hinted handoff, and with vector-clock reconciliation "deleted items can resurface".
**Status:** VERIFIED
**Evidence class:** E4 (paper, author-hosted)
**Evidence:** https://www.allthingsdistributed.com/2007/10/amazons_dynamo.html
**Retrieved:** 2026-11-30T04:07Z
**Implication for the spec:** Leaderless or sloppy-quorum replication never holds authority in this design: no pointers, no suppression records, no ledgers. Resurfacing deletes is exactly the INV-4 failure. It is acceptable only for caches and best-effort telemetry.
**Outline delta:** CONFIRMS HD-10 (no multi-master) on mechanism.

### F7 — SRE monitoring: four golden signals, error latency kept separately, symptoms over causes, page only on urgent, actionable, user-visible conditions

**Claim:** The golden signals are latency, traffic, errors and saturation. It is "important to distinguish between the latency of successful requests and the latency of failed requests". It is "better to spend much more effort on catching symptoms than causes". "Every page should be actionable", and a rule pages only for a condition that is "urgent, actionable, and actively or imminently user-visible".
**Status:** VERIFIED
**Evidence class:** E4 (practitioner book)
**Evidence:** https://sre.google/sre-book/monitoring-distributed-systems/
**Retrieved:** 2026-11-30T04:06Z
**Implication for the spec:** Pages fire only on SLO burn or invariant breach (D2). Per-hop pressure, queue age and shard p99 are cause signals for dashboards and tickets. Latency SLIs exclude error responses, and error latency is tracked separately.
**Outline delta:** none.

### F8 — Multi-window, multi-burn-rate alerting: 14.4× (1 h/5 min) and 6× (6 h/30 min) page; 1× (3 d/6 h) tickets

**Claim:** "Burn rate is how fast, relative to the SLO, the service consumes the error budget." For a 99.9% SLO the workbook recommends paging at burn rate 14.4 over 1 h with a 5 min short window (2% of budget), paging at 6 over 6 h with 30 min (5%), and a ticket at 1 over 3 days with 6 h (10%). An alert fires only when both windows exceed the threshold. Strategies are judged on precision, recall, detection time and reset time.
**Status:** VERIFIED
**Evidence class:** E4 (practitioner book)
**Evidence:** https://sre.google/workbook/alerting-on-slos/
**Retrieved:** 2026-11-30T04:06Z
**Implication for the spec:** The CT-K2-2 SLO registry carries these windows by default. Freshness lanes use the same machinery, with a "bad event" defined as a version over the lane threshold.
**Outline delta:** none.

### F9 — Tracing: low overhead and sampling (Dapper); head sampling cannot see the whole trace; tail sampling is stateful and costly

**Claim:** Dapper's goals were "low overhead, application-level transparency, and ubiquitous deployment", with "the use of sampling". OpenTelemetry says head sampling makes it "not possible to make a sampling decision based on data in the entire trace". Tail sampling can keep "traces that contain an error" or sample "based on overall latency". It needs "stateful systems", and "this can require dozens or even hundreds of compute nodes".
**Status:** VERIFIED (the Dapper abstract page; the OTel concept page)
**Evidence class:** E4 (paper; official docs)
**Evidence:** https://research.google/pubs/dapper-a-large-scale-distributed-systems-tracing-infrastructure/ ; https://opentelemetry.io/docs/concepts/sampling/
**Retrieved:** 2026-11-30T04:06Z, 2026-11-30T04:08Z
**Implication for the spec:** K2 adopts H2 D12's retention rule (100% of error, partial, slow and hedged traces; a 1% head sample) and sizes a tail-sampling tier. That tier is the largest compute cost in observability (K4). Documents are not traced (E4 D12).
**Outline delta:** CONFIRMS `41_H2` F10, D12.

### F10 — Data quality as declarative constraints over metrics, with history and anomaly detection; validate out of band

**Claim:** Deequ is "unit tests for data". It expresses constraints such as `hasSize`, `isComplete`, `isUnique`, `isNonNegative` and `hasApproxQuantile`, persists computed metrics in a "MetricsRepository", and runs "anomaly detection" over metric history (Schelter et al., PVLDB 11(12), 2018). Google's data-integrity chapter adds out-of-band validation pipelines, focused on invariants that would seriously harm users: "trust storage systems, but verify!"
**Status:** VERIFIED (the README and the book chapter; the paper itself was not read)
**Evidence class:** E4 (OSS; practitioner book)
**Evidence:** https://github.com/awslabs/deequ ; https://sre.google/sre-book/data-integrity/
**Retrieved:** 2026-11-30T04:07Z, 2026-11-30T04:09Z
**Implication for the spec:** The CT-K2-4 check registry uses the constraint, metric and reference model. Checks gate an activation only when they encode an invariant (D4).
**Outline delta:** EXTENDS `25_E2` seal classes and `39_G5` §6.2's manifest checker into one registry.

### F11 — Backups and DR: restores, not backups; replication copies corruption; soft deletion first; failover automation with manual initiation; data-plane-only failover

**Claim:** The SRE chapter says "no one really wants to make backups; what people really want are restores". Replication pushes a corrupt row or an errant delete to every copy, soft deletion is the primary defence against developer error, and you only know you can recover recent state by actually doing so. The AWS DR whitepaper describes four strategies: backup and restore, pilot light, warm standby, and multi-site active/active. It warns that continuous replication protects less well than point-in-time backups against data corruption or malicious deletion, and that failover triggered automatically by health checks or alarms should be used with caution. Manually initiated failover is therefore common, with the failover steps themselves automated so that initiation is one action, and for maximum resiliency failover should use only data-plane operations.
**Status:** VERIFIED
**Evidence class:** E4 (practitioner book; official docs)
**Evidence:** https://sre.google/sre-book/data-integrity/ ; https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html
**Retrieved:** 2026-11-30T04:09Z, 2026-11-30T04:07Z
**Implication for the spec:** The design follows from this: D7's classes, D8's soft deletion plus PITR to a separate account, D10's operator-initiated, automated promotion, and the rule that failover uses data-plane operations only (no capacity acquisition on the critical path for serving).
**Outline delta:** EXTENDS `24_E1` D9–D11.

### F12 — Chaos engineering: steady state, hypothesis, real-world faults, minimal blast radius, continuous automation

**Claim:** Chaos Engineering "is the discipline of experimenting on a system in order to build confidence in the system's capability" to withstand turbulent conditions. Its steps are: define a "steady state" as measurable output, hypothesise that it holds in control and experimental groups, introduce real-world events ("servers that crash, hard drives that malfunction"), and try to disprove the hypothesis. Its advanced principles are to run in production, automate continuously and minimise blast radius.
**Status:** VERIFIED
**Evidence class:** E4 (practitioner write-up)
**Evidence:** https://principlesofchaos.org/
**Retrieved:** 2026-11-30T04:07Z
**Implication for the spec:** Each drill (D12) names its steady-state SLI, its hypothesis (the invariant), its blast radius and its abort condition.
**Outline delta:** EXTENDS Y2 §11 and every plane's drill table into one programme.

### F13 — Exa's own reliability disclosures: a status page with 90-day uptime per product; SOC 2 Type II; no published SLA, RPO, RTO or DR design

**Claim:** status.exa.ai lists Search API (a group of 2 components), Websets, Exa MCP and Agents API. It displayed 90-day uptime of 99.99% (Search API), 99.99% (Websets), 100.0% (MCP) and 99.92% (Agents API), with no recent notices. The measurement method is not stated. Exa's security reference says "We are proud to be SOC 2 Type II certified" and points to a trust centre. It does not mention uptime, SLAs, backups, disaster recovery or incident response.
**Status:** VERIFIED (as displayed on the retrieval date; uptime figures are Exa's self-report with an unknown method)
**Evidence class:** E1 (status page, first-party operational disclosure); E2 (docs)
**Evidence:** https://status.exa.ai ; https://exa.ai/docs/reference/security.md. Third-party monitors disagree with each other (a web search surfaced figures from 96.7% to 99.85%). They are E6 and not used.
**Retrieved:** 2026-11-30T04:09Z, 2026-11-30T04:10Z
**Implication for the spec:** Our availability SLO is our own E5 target (D2). Exa's 99.99% is context, never a target (the same rule as REQ-A4-10 for latency). Exa's failover and DR mechanisms are **unknown**.
**Outline delta:** none (new evidence; lens only).

### F14 — Exa's disclosed debuggability and residency monitoring (cited from upstream notes)

**Claim:** Exa's Canon (2026-04-17) records "timing, inputs, outputs, and decisions" at every invocation boundary. Its stated purpose includes tracing "the exact path … which subsystem dropped the URL" (`41_H2` F1, D12 trade-off row). Exa's EU post (2026-11-13) says "Monitoring alerts us if EU data ever shows up where it shouldn't". It says an EU key "works only on the EU endpoint and is refused everywhere else", and a misconfigured client "fails instead of quietly failing over to the US" (`51_J2` F4).
**Status:** VERIFIED in the cited notes (this row did not re-fetch them; the note files were read)
**Evidence class:** E1
**Evidence:** `docs/design/41_H2_request-runtime-latency.md` F1 (https://exa.ai/blog/composing-a-search-engine); `docs/design/51_J2_developer-surfaces-tenancy.md` F4
**Retrieved:** the upstream notes' stamps (2026-11-29); notes read 2026-11-30
**Implication for the spec:** Read-path explainability by node-level tracing is Exa-consistent shape. Refuse-not-fallback for pinned tenants governs D10. Residency-leak monitoring becomes a correctness SLI (D3).
**Outline delta:** CONFIRMS HD-5 (shape); CONFIRMS `51_J2` D2.

---

## 3. Interfaces (contracts produced and consumed)

**Produced (all proposed; final ids at fold):**

| Id | Contract | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-K2-1** | Telemetry envelope and metric schema | every plane → K2 sinks; K1, K4 | Every metric names `{signal, lane \| hop \| surface, population (denominator + recorded exclusions), unit, region, class?, tier?}` and is a mergeable histogram or a counter. There are no host, URL, tenant or query labels (those go to tables). Ids: `request_id`, trace id (W3C `traceparent`, accepted per B1 D5), read-set token hash, `doc_key`/`obs_id`, `op_id`, epoch. Each sink is registered in J2's sink registry with its content classes |
| **CT-K2-2** | SLO registry | K2 → alerting, dashboards, J1 status, K1 | `{slo_id, sli (good/valid event predicates), target, window 30 d rolling, region, owner row, burn windows (default F8), budget policy, exclusions}` |
| **CT-K2-3** | Alert contract | K2 → on-call | Pages only on SLO burn or an invariant-audit breach. Every alert names its runbook, owning row, failure domain and the first diagnostic query (a dossier or a lane decomposition) |
| **CT-K2-4** | Data-quality check registry and verdicts | owner rows register checks → K2 evaluates → E2 seal, E2/G5 cut, G5 P4 checker, F5/F6 promotion | `{check_id@v, placement ∈ seal, cut, manifest, promotion, stream, kind ∈ schema, bound, drift, reconcile, canary, metric, reference (versioned), threshold, action ∈ gate, alarm, quarantine, owner}`. A verdict record is referenced by the activation CAS when `action = gate` (same pattern as CT-214) |
| **CT-K2-5** | URL dossier query | K2 → support (privileged), owners, K3 | `explain_url(url \| url_key, region, as_of?, token?) → {stages[], first_blocking_stage, reason_code, evidence_refs[]}` (§5.4). Audited. Suppression appears only to roles authorised by K3 |
| **CT-K2-6** | Release membership change log | G5 publisher → K2 dossier, K1, D3 | Per release `n` and per `doc_key`: `{op ∈ add, evict, tier_move, version_replace, suppress_mask, unmask, reason_code, verdict_gen?, deny_epoch?}`. Written with the manifest, retained 30 days (N7) |
| **CT-K2-7** | Authoritative-state register | K2 schema; owner rows register stores → K2, K3, E5 (CT-161 links), X3 | `{store, owner, class ∈ A, A-audit, B, C, replication, backup mechanism, retention, RPO_az, RPO_region, RTO, restore order, rebuild source (class B), last restore test}` (D7) |
| **CT-K2-8** | Coordination service API | K2 (X3 picks the technology) → C1/C4, E1, E2, E4 relays, F5, G5, I4, K3 | `lease(ns, holder, ttl) → {lease_id, epoch}` with epochs monotone and never reused; `renew`; `release`; `cas(ns, key, expected_rev, value, epoch) → ok \| conflict{current}`; `get(ns, key, mode ∈ linearizable, serializable)`; `watch(ns, prefix, from_rev)` (a doorbell); `lookup(op_id)`. Revisions are a logical clock (F4) |
| **CT-K2-9** | Region state record | K2 failover controller → J1 admission, H2 notices, lanes, F5 floors, G5 directory | `{region, state ∈ normal, degraded, frozen, evacuating, promoting, since, home_epoch, cause, op_id}`, broadcast on E4's control class (D10 of `27_E4`) |
| **CT-K2-10** | Drill catalogue and results | K2 → owners, X4 | `{drill_id, plane, inject, steady-state SLI, hypothesis (INV), blast radius, abort condition, cadence, last run, result}` |

**Consumed:** CT-225 node spans (CT-H2-5); CT-156 propagation stamps (CT-E4-9); CT-095 attempt log (CT-C4-06); CT-093 host feedback; CT-140 lineage query (CT-E2-7); CT-138 derivation completion; CT-152 pressure register; CT-145 regional readiness; CT-205 watermark table (CT-F5-5); CT-206 promotion records; CT-122 `SelectionVerdict` (CT-D3-01); CT-111 `ContentInsufficiency`; CT-078 URL registry and CT-084 schedule fields; CT-332 `HostPolicy`; CT-106 head-admission record; CT-075 activation reports; CT-071 deny epoch and acknowledgements; CT-161 copy-class registry and CT-162 purge receipts; CT-273 step records; CT-277 COGS attribution; CT-F5-3 plan explain; F2/F3/F4 telemetry (CT-180, CT-189, CT-198); F6 estimates (CT-215).

---

## 4. Data model

| Store | Content | Keyed by | Retention | Class (D7) |
|---|---|---|---|---|
| Metrics store (per region) | histograms and counters (CT-K2-1) | series id, 10 s interval | full resolution 15 d; 5 min roll-ups 13 months | C |
| Trace store (per region) | kept traces (≈ 3%); exemplar links from metrics | trace id | 7 days | C |
| Stamps table (home, on the substrate) | CT-E4-9 per document version | `(doc_key, obs_id)` | 7 days | C (re-derivable lane history is kept as roll-ups) |
| Attempt log (home) | CT-C4-06 | `(url_key, t_start)`; secondary by `host_key` | 30 days | A-audit |
| Membership change log (home + replicated) | CT-K2-6 | `(doc_key, release)` | 30 days | A-audit |
| Fencing-rejection log | every stale-epoch reject: `{ns, key, holder, presented_epoch, current_epoch, t}` | ns, t | 90 days | A-audit |
| Epoch-ack log | deny-epoch acknowledgements per replica (RM1 evidence) | `(replica, epoch)` | 90 days | A-audit |
| Check verdicts | CT-K2-4 verdict records | `(check_id@v, subject, cut)` | as long as the gated artifact is rooted | A-audit |
| SLO, alert, drill and state registers | CT-K2-2, -3, -7, -10 | ids | versioned forever | A (small) |

**Rules.** Audit records are written through the same outbox discipline as data (INV-16). A telemetry store outage drops only class-C signals. **Audit records spool locally and back-pressure their producer's non-critical work, never its correctness path**, because an alarm built on a missing audit row would lie.

---

## 5. Design and deep dives (mechanism → invariant → decision)

### 5.1 The signal model on one page

```
 READ PATH (request-bound)                              WRITE PATH (item-bound)
 gateway ─▶ H1 ─▶ H2 DAG ─▶ shards / KE / GPUs          C4 attempt ─▶ E1 commit ─▶ E2 derive ─▶ D3 verdict ─▶ G5 cut/manifest/activate
   │ request_id, traceparent, read-set token              │ (url_key, g)   obs_id      artifact_key    verdict_gen     release n, t_act[region]
   ▼                                                      ▼
 spans per node (CT-H2-5)                               stamps per version (CT-E4-9) · attempt log · membership log
 tail-kept: error · partial · >p99 · hedged · 1%        exact lanes L1c / L1i per release; per-hop histograms
   │                                                      │
   └──────────────┬───────────────────────────────────────┘
                  ▼
   METRICS (mergeable histograms, named populations) ──▶ SLO registry ──▶ burn-rate pages / tickets
   AUDIT (fencing rejects · epoch acks · purge receipts · check verdicts) ──▶ invariant audits (zero tolerance)
   CANARIES (freshness · suppression · residency/ZDR · golden queries) ──▶ correctness SLIs
                  ▼
   DOSSIER (CT-K2-5): one URL → first blocking stage + reason code;  REPLAY (H2 explain mode) for one request
```

**Mechanism.** The read path is request-shaped, and a trace is its natural record. The write path is item-shaped: ≈ 2×10⁴ new versions/s pass through 6–9 hops over minutes. A trace per item would be ≈ 10⁹ traces/day, whereas a stamp per item is ≈ 57 GB/day and is exact (E4 D12). The two meet at the read-set token. A response's `x-<P>-release` names `R`. `R`'s membership log and the stamps say when and why each document entered, and H2's explain replay says what the request did with it.
**Invariant.** INV-5 (every result resolves to its lineage); INV-7 (every timestamp names its clock, and every SLI names its lane); INV-K2-b (telemetry never on the correctness path, never above its sink's content class).
**Decision.** D1.

### 5.2 SLOs: what pages, what tickets, what is audited

**Availability SLI** (per surface × region, measured at the gateway). Valid events are all requests except client errors (4xx other than 429). Our own load-shedding 429s and every 5xx and deadline overrun are bad events. A response with `PARTIAL_RESULTS` is *good* for availability and *bad* for the **completeness SLI**. Folding partiality into availability would either hide it (RK-148) or page on hedge-able stragglers.

**Latency SLIs** are expressed as "fraction of good responses under the threshold". The thresholds are the worksheet rows (`slo_lite_p99` 600 ms, `slo_auto_p99` 2.5 s, `slo_contents_p99` 600 ms, `slo_answer_p99` 6 s, deep tiers per `slo_deep*`), so a p99 target is the SLO "99% ≤ threshold". Error latency is tracked separately (F7).

**Freshness SLIs** are the B3 lanes (`14_B3` D3). For lane L1i, a bad event is a changed admitted version whose `t_act − t_fetch` exceeds the p99 threshold (30 min), and the SLO is 99%. The p50 target is a ticket-level objective. The same rule applies to L1c, L6 and L7, and RM1 is evaluated per region. Lanes use the F8 burn windows, but only the RM1 and L1i fast burns page. Others ticket, because a late document is rarely "urgent and user-visible" in F7's sense.

**Correctness SLIs** (zero tolerance, page on any breach):
- one `R` and one `K` per trace (H2 audit; INV-11);
- no suppressed item served (suppression canaries, §5.3; INV-4);
- no residency or ZDR leak (canary tokens through every sink; INV-10; F14 is Exa's equivalent);
- lineage resolution ≥ 99.9% (H5, I1 audits; INV-5);
- stamp completeness ≥ 99.9% (REQ-E4-17);
- zero accepted stale-epoch writes (the fencing-rejection log counts rejections; an *accepted* stale write is found by audit: attempt-log rows with an epoch older than the assignment, `18_C4` D2 residual);
- billed ≤ cap (I4 audit; INV-6).

**Proposed targets (E5, PROPOSED):**

| Surface | Availability (30 d) | Latency SLO | Completeness | Notes |
|---|---|---|---|---|
| Search lite / auto, Contents cached, Find Similar | 99.9% | 99% ≤ `slo_*_p99`; 50% ≤ `slo_*_p50` | `PARTIAL_RESULTS` ≤ 1% of auto, ≤ 0.5% of lite (PROPOSED) | 43.2 min/month of full outage |
| Search deep tiers, Answer | 99.5% | 99% ≤ `slo_deep*_p99`, `slo_answer_p99` | — | external LLM dependency (Q-30) |
| Job APIs (create, get, events) | 99.9% | create p99 ≤ 1 s (PROPOSED) | — | durability RPO 0 in region (I4) |
| Job completion (not failed by our fault) | 99% of runs | — | — | provider outages count unless failover in class succeeded |
| Webhook delivery within the published retry window | 99.9% of events | — | — | at-least-once (REQ-B1-26) |

**Why 99.9% and not Exa's displayed 99.99%.** 99.99% allows 4.3 min/month. Under HLD v1 the US region is both the home region and 85% of serving (`region_share_primary`). Any regional event longer than a few minutes spends a quarter's budget, and the EU spillover covers only part of US load (N14). 99.99% needs the US standby read region (N15, ≈ +12% cost; q-candidate 1). AZ-level failures fit inside 99.9% because replica groups are per AZ (`39_G5` D6) and class-A stores are synchronously multi-AZ.

**Low-traffic SLIs.** Agent starts (2/s), Monitors and the EU's deep tiers are too sparse for 5-minute windows. They use synthetic probes (1/min per region per surface) plus a 6 h/3 d burn only.

### 5.3 Canaries: the correctness SLIs that need a probe

| Canary | Mechanism | Measures | Owner of the response |
|---|---|---|---|
| Freshness | pages we control, published every minute with `lane_hint = fresh` (REQ-E4-29) | L1i end to end per region; L0 for sitemap-announced pages | E4, G5 |
| Suppression | a pool of canary pages we own, indexed and cached, then removed on a schedule through every basis class (owner request, noindex, legal, erasure) | RM1 per region and per enforcement point: search before top-k, hydration, result cache, content heads, Snapshot, KE, live fetch, webhooks, job outputs. Any canary served after its `t_rm_eff` is a page | K3 |
| Residency and ZDR | canary tokens in EU-pinned and ZDR requests; scanners over every sink and the home region's stores | INV-10, ZDR; mirrors Exa's "monitoring alerts us if EU data ever shows up where it shouldn't" (F14) | J2, K3 |
| Golden queries | K1's slice suite per release (structural releases) and a small per-minute set | ranking regressions; self-test coverage | K1, G5 |
| Fencing | an injected zombie (a paused holder that resumes) per protocol, daily (D12) | that every protocol's resource rejects the stale epoch | owners via K2 |

### 5.4 "Why did URL X disappear?": the dossier

**Mechanism.** The question has many meanings: never crawled, crawled but not indexed, indexed then evicted, still indexed but not returned for this query, returned in the US but not the EU, suppressed. The answer is the **first blocking stage** in pipeline order. Each stage has exactly one single-writer record, so the walk is a sequence of point reads, not a search over logs:

| # | Stage | Record read (owner) | Blocking reason codes (closed set, extended by owners) |
|---|---|---|---|
| 0 | Suppression | removal service (K3), CT-071 | `suppressed{basis class}`. Shown only to authorised roles; elsewhere the dossier stops with `not_disclosable` |
| 1 | Identity | URL normaliser policy@v (C1) | `canonicalised_to{url'}`; `normaliser_changed` (C1-F4) |
| 2 | Frontier | URL registry CT-078 (C1) | `untracked`, `quarantined_trap`, `deferred_budget`, `gone` |
| 3 | Schedule | CT-084 schedule fields (C2) | `not_due{next_at}`, `class_floor_starved` |
| 4 | Politeness | `HostPolicy` CT-332 (C3) | `robots_disallow`, `robots_unknown_blocked`, `host_paused{until}`, `group_budget` |
| 5 | Fetch | attempt log CT-095 (C4) | `fetch_failed{class}`, `bytes_cap`, `unsupported_type`, `ssrf_refused` |
| 6 | Observation and heads | observation table and head admission CT-106 (E1, C6) | `not_committed`, `head_not_admitted{reason}`, `noindex` |
| 7 | Processing | `ContentInsufficiency` CT-111, D2 records | `empty_main`, `render_needed_not_rendered`, `language_excluded` |
| 8 | Selection | `SelectionVerdict` CT-122 (D3) | `ineligible{reasons}`, `duplicate_of{cluster rep}`, `below_tier_threshold`, `evicted{plan_id}` |
| 9 | Derivation | lineage CT-140 + bindings (E2) | `derivation_pending{column}`, `hold_expired{view}`, `failed_terminal` (quarantine) |
| 10 | Release membership | membership log CT-K2-6 (G5) | `not_in_release{n}`, `left_in{n, op, reason}`, `tier_moved{from, to}` |
| 11 | Regional activation | activation reports CT-075, region state CT-K2-9 (G5, K2) | `not_activated_in{region}`, `region_frozen{since}` |
| 12 | Read path (needs a query) | H2 explain replay against the bound `R` | `not_generated`, `dropped_by{hard_filter, dedup, cutoff, rerank}`, `rank{r} > k` |

**Two refinements make it trustworthy.**
- **Time travel is bounded and declared.** Stages 2–9 read state *as of* a time `t` using each record's own version clock (`verdict_gen`, schedule generation, `g`). The dossier states which records had aged out of retention, and it never infers a stage from absence (INV-15 in spirit: missing evidence is unknown).
- **"Disappear" is a diff.** For "it was there last week", the dossier finds the release at which the `doc_key` left (CT-K2-6) and reports that release's `op` and reason. The membership log exists because the manifest alone records *what* is in a release, not *why* something left. Without it the answer means recomputing a verdict diff across thousands of releases.

**Stage 12** needs the query. ZDR tenants must resubmit it (H2 D12). Replay is exact on non-generative tiers within the hot window (15 min) or pin retention, and it refuses rather than explaining against another release (INV-8).
**Invariant.** INV-5, INV-8 (with the suppression exception), INV-15 (unknown ≠ absent), INV-10 (the region is a parameter, not an assumption).
**Decision.** D5.

### 5.5 Coverage and freshness dashboards: latency of change is not age of corpus

Two quantities are confused in practice. Lane latency (L1i) is how long a *change* takes to become visible. **Corpus age** is how old the *served copy* is: `now − t_fetch(indexed obs)`, per tier, as a distribution over served documents. A system can have excellent L1i and a stale corpus if refresh is starved (C2 floors), or the reverse. The dashboards carry both, with explicit denominators:
- **Freshness:** lanes L0–L7, RM1, RM2 per region (mergeable histograms); corpus age p50/p90/p99 by tier against C2's refresh portfolio (T0 daily, T1 weekly, T2 45 days, `13_B2` D2); K_R age per region (F5-F12); deny-epoch lag per replica.
- **Coverage:** served docs per tier against quota (± 1%, G5's checker); view coverage per tier (share of served versions with every required and optional view; the `hold_expired` rate); frontier yield and discovery share (C1); KE coverage per type with F6's confidence intervals (CT-215); host coverage (active hosts ≥ 1.1×10⁵, `active_hosts_min`).
- **Pressure:** E4's register (CT-152) per stage × class × region; GPU pool pressure (CT-147).

### 5.6 Failure domains

| Domain | Size at design point | What it takes down | Mitigation already specified | K2 rule |
|---|---|---|---|---|
| Process / node | 1 of 275 index nodes; 1 of 11 fetch nodes | one shard replica; one cell's fetch capacity | replica groups, hedging; cell reassignment after lease expiry | N+1 per group; replacement ≤ T_replace |
| Crawl cell | a set of whole vbuckets (of 4,096) | crawling of its hosts for ≈ 10 s + Q | `18_C4` D2 | quiet period honoured; no cross-cell spill |
| Shard group (index) | 55 shards × 5 replicas | a slice of a tier | in-sync set, `R_bind` with h_min (`39_G5` D6) | degraded binding is disclosed (OQ for H2) |
| KE bucket / partition | per bucket log | one partition's writes | partition leases, replicas (`33_F5`) | `t_safe` per plan |
| Job-store shard | per `team_id` | those tenants' jobs | sync zone replicas (`45_I4` D13) | RPO 0 in region |
| **AZ** | 1 of 3 in the home region | one replica group, one voter set member, ⅓ of fleets | one replica group per AZ; consensus voters 2/2/1 | must be survivable at peak with no RPO loss (D6) |
| **Region** | US (home + 85% serving) or EU (15%) | D10 | D9, D10 | asymmetric playbooks |
| **Change** (binary, config, model, policy, data definition) | potentially global | a correlated failure that redundancy copies | one group or region at a time; shadow and gates (E2, G5 D11, K1) | every change rolls out across failure domains in order, with a bake time and an automatic halt on SLO burn |

**Static stability.** A data plane in a failure never needs a control-plane operation. Serving keeps the last activated release without the registry. Key checks use the regional directory replica (`51_J2` D2). The deny set is local, with quorum-backed freshness (D9). Gateways self-fence on a stale view rather than wait for the coordinator. Capacity acquisition (autoscaling GPUs, seeding replicas) is not on any failover path (F11's data-plane rule; N11's 13.3 h seed is why index replicas are pre-provisioned).

### 5.7 Regional failover in detail

**Read region (EU) lost.**
1. EU-pinned tenants: refused at DNS or gateway (Exa-exact, F14). No data moves.
2. Non-pinned keys that used the EU endpoint are steered to the US by DNS. The US absorbs +15% of load. Whether that fits under US N+1 at peak is a K2 measurement (Y8 X-6).
3. Tokens, pins and cursors minted in the EU fail explicitly in the US (INV-10).
4. Recovery: EU replicas resume from their last activated release and catch up through the replicated cut (E4 D9). A rebuilt region seeds 599 TB in ≈ 13.3 h at 100 Gbit/s (N11).

**Home region (US) lost.**
1. **The removal quorum continues** (D9): EU + witness elect a leader within seconds. Epochs and heartbeats continue, so EU replicas stay under `D_max` and do not fail closed.
2. **The EU enters FROZEN** (CT-K2-9) when the home replicated-cut heartbeat is older than `T_freeze` (PROPOSED 5 min). Its semantics:
   - serve the last activated release `R` and KE version;
   - add a fail-loud notice (`INDEX_FROZEN{since}`) on responses (INV-8);
   - measure F5's `K_R` floor and the lane alarms against the region's newest replicated version rather than wall-clock time, and report lanes as `frozen`. This resolves the F5-F12 fail-loud rule, which would otherwise turn a home outage into KE join failures;
   - make Snapshot unavailable (home only, `24_E1` D11(2));
   - make key management unavailable (`51_J2` NFR-6);
   - keep EU jobs running (regional job store); queue HD-8 write-backs.
3. **US non-pinned traffic spills to the EU under admission.** Roughly 40–50% of US mean load and roughly 10% of US peak fit on EU read GPUs (N14). J1's ladder sheds batch → deep → auto → lite, and EU tenants keep a floor (PROPOSED 100% of their own load). Metering continues locally, with spool ≥ 1 h (`50_J1` RK-J1-1). J1's credit and spend leases need a declared home-outage mode (OQ 3).
4. **Writes freeze**: crawl, processing, KE construction and publication stop. The DR copy holds metadata and served-set content (`24_E1` D11(3)). Raw history is unavailable, and it is lost if the region is destroyed (a declared loss class, N12).
5. **Promotion** after `T_promote` (PROPOSED 4 h), or immediately on a declared region destruction:
   - an operator initiates; every step is automated;
   - the procedure bumps a **home epoch** in a new coordination service at the new home;
   - it restores class-A stores in D7's restore order, starting with suppression records (already current via D9);
   - it fences every old-home writer: old epochs are rejected at every resource;
   - it re-cuts from the last replicated cut and resumes crawl at reduced capacity.
   
   Write-plane RTO ≤ 24 h (PROPOSED). It is dominated by provisioning the fetch, render, CPU and GPU write fleets, which is control-plane work and therefore off the serving path.

**Why promotion is not automatic.** A false promotion costs a fenced epoch, a write freeze in the old home when it returns, and an RPO of the replication lag. The outage it avoids is a write freeze that serving survives in FROZEN mode. F11's guidance (manual initiation, automated steps) fits exactly.
**Invariant.** INV-10, INV-12 (one fenced home), INV-4 (deny quorum and restore order), INV-8 (FROZEN is disclosed).
**Decision.** D9, D10.

---

## 6. The consensus, replication and fencing primer (A5 gap G-3)

This section is normative where it names CT-K2-8 or a REQ. The explanatory parts are written for engineers implementing the protocols.

### 6.1 The problem in one paragraph

Machines pause, which means GC, VM migration or a kernel stall. Networks delay, drop and reorder messages, and clocks drift. A process therefore **cannot know** that it still holds authority at the instant it acts (F2). Every protocol in this design that must have one actor at a time faces this problem:
- one crawl cell per vbucket;
- one committer per table shard;
- one release publisher;
- one KE promotion controller;
- one relay per outbox shard;
- one worker per job step;
- one deny-epoch publisher.

The design answers it in three layers:
1. a small **consensus-replicated store** that decides who holds authority (election and leases);
2. **monotone epochs** that name each grant;
3. **fencing at the resource**, which rejects any action carrying a superseded epoch.

Consensus makes the grant correct. Fencing makes the *use* of the grant correct.

### 6.2 Replication modes, and where each is used

| Mode | Mechanism | Guarantee | Where in this design | Never for |
|---|---|---|---|---|
| **Consensus log** (Raft/Paxos class) | a leader appends; an entry commits on a majority; terms fence old leaders (F1) | linearizable; tolerates ⌊(n−1)/2⌋ voter failures | coordination service (D11); removal quorum (D9); table catalogs; KE commit log per bucket | bulk data |
| **Synchronous primary–backup across zones** | the primary acks after replicas in other AZs persist | RPO 0 on AZ loss; the failover leader is chosen by the consensus layer | job store shards (`45_I4` D13); ledgers (J1) | cross-region (latency) |
| **Immutable objects + pointer CAS** | write content-addressed objects anywhere and any number of times; publish by one CAS | readers see whole versions only; replicas are byte-identical | packs, column files, segments, manifests (E1, E2, G5) | mutable state |
| **Asynchronous ordered log shipping** | per-shard version order, objects before metadata, a replicated cut (`27_E4` D9) | a region sees a prefix of committed history; RPO = lag | home → read regions for tables, segments, KE | authority |
| **Epoch-snapshot broadcast** | snapshot + delta log, acknowledged epochs (`27_E4` D10) | bounded staleness with fail-closed or fail-static policy | deny set, key index, registries, routing policy | high write rates |
| **Leaderless / sloppy quorum** (Dynamo class) | R + W > N; hinted handoff (F6) | available under partitions; conflicts merged; "deleted items can resurface" | caches; best-effort telemetry | anything with a delete that matters (INV-4) |

### 6.3 Leader election and leases

- **Election.** The voters grant at most one leader per term, with randomized timeouts avoiding split votes (F1). Equivalently, as in ZooKeeper, the lowest ephemeral sequence number wins and successors watch their predecessor (F5). The term or sequence is the **epoch**.
- **Lease.** This is authority bounded in time. The holder renews before the TTL, and the grantor waits out the TTL before re-granting. It is safe only under a **clock-drift bound and a pause bound**, both of which can be violated (F1's lease caveat, F2). Holders time the lease on a **monotonic** clock from the moment they *sent* the renewal, not when the reply arrived. That makes the holder's view conservative.
- **The safety margin is a budget.** Correctness needs `holder's view expiry + max pause + max drift < grantor's re-grant time`. Fetch ownership (`18_C4` D2) spends it this way: TTL 10 s, view freshness V = 3 s, so 7 s is left for pauses and drift. Anything outside the margin is caught by fencing, or, at egress, bounded by admitted permits.

### 6.4 Quorum writes and reads

- A write is durable once a majority has persisted it. Any two majorities intersect, so a new leader always holds every committed write (F1 leader completeness). With 5 voters in 2/2/1 placement across 3 AZs, an AZ loss leaves ≥ 3 voters, and the service keeps both availability and safety.
- **Reads that confer authority** (am I still the owner? what is the current release head?) are linearizable. The leader confirms leadership with a majority round, or uses a lease read under a stated skew bound (F1, F4). Serializable reads are allowed for dashboards and caches only.
- **Watches are doorbells** (F4: not linearizable). A consumer that acts on a watch re-reads the revision it acts on.
- **Two regions cannot form a majority.** Any cross-region quorum needs an odd voter count across ≥ 3 sites, so one of them is a witness. That is why the removal quorum (D9) has a witness, and why nothing else spans regions: HD-10's single writer needs no cross-region consensus, and a transatlantic RTT on every coordination write would cost every protocol a commit-latency step for no benefit.

### 6.5 Fencing: the rule, and the cases where the resource cannot check

**Rule** (INV-12, INV-K2-d). Every correctness effect carries the epoch under which it was authorised, and the resource **conditionally applies** it: CAS on `(expected predecessor, epoch ≥ current)`. A superseded epoch can **store** (immutable, unreferenced bytes) but never **activate, advance or publish** (`14_B3` D12(5)).

**Efficiency vs correctness leases** (F2):

| Lease | Kind | If two holders overlap | Required protection |
|---|---|---|---|
| vbucket ownership → egress (C4 D2) | correctness (politeness is a safety property) | double origin load | token at the gateway + self-fence at V + quiet period Q; overshoot ≤ admitted permits |
| shard committer (E1 D3) | correctness | two version-`v+1` commits | catalog CAS on (table, expected version, committer epoch) |
| release publisher (G5 D2) | correctness | rollback or double publish | registry head CAS with lease epoch + `op_id` lookup |
| KE promotion controller, partition writers (F5) | correctness | mixed bases; torn applies | fenced promotion record; backends skip `ts ≤ applied` and reject stale partition epochs |
| column activation (E2) | correctness | old-generation column served | desired-generation fence (`14_B3` D12) |
| outbox relay (E4 D11) | correctness of *position*, not of events | duplicate events | position CAS on relay epoch; consumers dedupe by event id |
| job step worker (I4 D2) | correctness | double billing | step commit conditional on lease `gen` + state version |
| schedule shard (I4 D12), Monitor window | correctness | double fire / window gap | idempotent fire keys; window CAS on `r_prev` |
| deny-epoch publisher (K3, D9) | correctness | forked epochs | the removal quorum's term is the epoch |
| J1 spend lease, I4 quota slice, C3 group budget | **efficiency** | bounded overspend or overshoot | bounded by the outstanding lease amount; no token needed |

**When the resource cannot check.** An origin web server will never validate our epoch (`18_C4` D2 option (a)). There are then three defences: the holder self-fences early (V ≪ TTL), the grantor waits a **quiet period** covering the longest in-flight action, and the residual overshoot is bounded and audited (attempt-log epochs older than the assignment raise an alarm). The same pattern applies to provider LLM calls: an uncertain attempt keeps its reservation (I4).

### 6.6 Timing parameters (PROPOSED; one table so they are tuned together)

| Parameter | Value | Constraint it satisfies | Source |
|---|---|---|---|
| Coordination election timeout | ≈ 1–2 s randomized (E5; Raft's example is 150–300 ms on a LAN) | `broadcastTime ≪ electionTimeout ≪ MTBF` (F1); above GC and network jitter on shared hosts | F1 |
| Node session lease TTL / renewal | 10 s / 1 s | ≥ 3 missed renewals before expiry | `18_C4` D2 |
| View freshness V | 3 s | V + max pause + drift < TTL (7 s margin) | `18_C4` D2 |
| Quiet period Q | V + 30 s ≈ 33 s | longest background request ends before the new owner sends | `18_C4` D2 |
| Publisher, committer and relay lease TTL | 10 s (PROPOSED) | a new holder appears within one Δ (60 s) | `39_G5` D2; `24_E1` D3 |
| Deny-epoch heartbeat | 10 s (PROPOSED) | ≪ `D_max` (10 min), so the quorum can fail over many times inside one `D_max` | D9 |
| `T_freeze` / `T_promote` | 5 min / 4 h (PROPOSED) | D10 | this note |

**Consequence of a coordination-service outage.** Authority cannot be renewed, so holders self-fence and crawling and publishing **pause** (safe). Serving continues (static stability). A 30 s outage defers ≈ 3.3×10⁶ fetch attempts (≈ 0.035% of a day) and delays one or two releases. **Liveness is traded for safety, deliberately.**

### 6.7 Two-phase commit, where it is used, and why it is fenced

F5 commits multi-partition KE transactions (an F3 merge across two buckets) with a **primary-record two-phase commit** through the commit service. The batched oracle assigns one timestamp, the primary record decides, and partitions become visible only at `w ≥ ts_c` (`33_F5` F5-F8). It is the Percolator pattern (`14_B3` F4). A coordinator that dies after prepare leaves locks that readers resolve through the primary record, so 2PC's classic blocking is bounded by the record's lease. It is the only 2PC in the design. Everything else is single-shard and fenced.

---

## 7. Decisions

### D1 — Four signal families on one id space; stamps for items, spans for requests, audit records as data; ZDR-safe by sink registration

**Decision:** Adopt CT-K2-1. Read path: spans per H2 D12 (100% of error, partial, > p99 and hedged traces, plus 1% head samples). Write path: CT-E4-9 stamps, CT-C4-06 attempt log and CT-K2-6 membership log; documents are not traced. Metrics: mergeable histograms with named populations; no high-cardinality labels. Audit records go through the outbox. Every sink declares content classes in J2's registry, and emit libraries strip content-class fields.
**Options considered:** (a) logs-centric (grep the logs); (b) trace everything, documents included; (c) four families (chosen).
**Why not the others:** (a) cannot answer "why" without per-stage reasons, and puts content in logs (ZDR). (b) is ≈ 10⁹ traces/day; stamps carry the same information in ≈ 57 GB/day (N4).
**Evidence class:** E4 (F7, F9), E5; `41_H2` D12; `27_E4` D12
**Invariant:** INV-5, INV-7, INV-K2-a, INV-K2-b.
**Failure mode:** the telemetry pipeline is down for an hour. *Effect:* dashboards go dark. Serving is unaffected, and audit records spool. *Detect:* a synthetic heartbeat metric per producer goes missing. *Recover:* replay spooled audits. Class-C gaps are marked as gaps, never interpolated.

### D2 — SLO catalogue: availability, latency, freshness and correctness SLIs; multi-window burn-rate paging; partiality as its own SLI

**Decision:** Adopt §5.2's table and the F8 burn windows. Pages fire only on burn or invariant breach (CT-K2-3). Interactive availability is 99.9% per 30 days per region. Exa's 99.99% display is context only.
**Options considered:** (a) threshold alerts on causes (queue depth, CPU); (b) one global availability number; (c) per-surface, per-region SLOs plus burn rates (chosen); (d) 99.99%.
**Why not the others:** (a) gives low precision and pages on non-user-visible causes (F7). (b) hides the EU and deep tiers. (d) is not achievable while the US is both home and 85% of serving, without a standby region (N15).
**Evidence class:** E4 (F7, F8), E1 context (F13), E5
**Invariant:** INV-K2-a, INV-8.
**Failure mode:** a slow burn from a 0.3% error rate hides for days. *Mitigation:* the 3 d/6 h ticket window, plus weekly error-budget review.

### D3 — Correctness canaries per region: freshness, suppression, residency/ZDR, golden queries, fencing

**Decision:** Run §5.3's canaries continuously. Any suppression, residency or fencing canary failure pages.
**Options considered:** (a) audits only (offline); (b) continuous canaries (chosen).
**Why not (a):** offline audits find a leak days late. RM1 is a 15-minute promise.
**Evidence class:** E5; F14 (Exa's residency monitoring, E1)
**Invariant:** INV-4, INV-10, INV-12.
**Failure mode:** canaries pass while real items fail, because canary pages take a special path. *Mitigation:* canaries use ordinary hosts and basis classes, and they rotate over enforcement points and shards.

### D4 — A data-quality check registry with gate/alarm/quarantine actions at seal, cut, manifest and promotion

**Decision:** Adopt CT-K2-4. Gate checks must be precise and invariant-bound:
- schema and closed enums at seal;
- tier membership count = 1 and quota ± 1% at the manifest (`39_G5` §6.2);
- lineage and stamp completeness;
- self-test retrieval;
- KE base row counts and checksums (`33_F5` F5-F6);
- bounded-change budgets.

Drift checks alarm and quarantine. Examples: null rate per column per host template, extraction-length distribution, language mix, duplicate share, simhash-skip rate, claims per document, unknown share per predicate. Each is compared with a versioned reference (the definition's shadow run or the last approved generation), never with a moving "yesterday".
**Options considered:** (a) every check gates; (b) checks only alarm; (c) two classes (chosen).
**Why not the others:** (a) turns noisy drift into publication stalls, and L1i breaches daily. (b) lets a checksum-consistent but wrong segment publish (G5 FD-3).
**Evidence class:** E4 (F10), E5
**Invariant:** INV-3 (nothing gated is visible before its verdict), INV-2.
**Failure mode:** a drift threshold is tuned so loosely that a parser regression passes for days (RK-103: a ≈ $0.8M repair). *Mitigation:* per-source and per-template canaries, and E2's shadow gates for definition changes. Thresholds are reviewed against labelled incidents (K1).

### D5 — The URL dossier: a deterministic first-blocking-stage walk, a membership change log, explain-by-replay, privileged and audited

**Decision:** Adopt CT-K2-5 with §5.4's stage table. G5 produces CT-K2-6 with the manifest. Support and owners call the dossier. Results naming suppression are visible only to K3-authorised roles, and every call is audited.
**Options considered:** (a) log search across planes; (b) per-document tracing; (c) the stage walk over single-writer records (chosen); (d) store each request's candidate lists.
**Why not the others:** (a) is slow, incomplete and content-bearing. (b) is D1(b). (d) is terabytes per day and breaks ZDR (`41_H2` D12).
**Evidence class:** E5; E1 shape (F14, Canon's "which subsystem dropped the URL")
**Invariant:** INV-5, INV-8 (with the suppression exception), INV-15.
**Failure mode:** a stage's record has aged out, so the walk would guess. *Mitigation:* the dossier reports `unknown{stage, retention}` and stops. It never skips the stage.

### D6 — Failure-domain hierarchy, change as a failure domain, static stability

**Decision:** Adopt §5.6. The design must survive the loss of one AZ in the home region at peak with no RPO loss and with interactive SLOs held. Every change type rolls out one failure domain at a time with bake and halt-on-burn. No data-plane failover step uses a control-plane operation.
**Options considered:** (a) region as the only failure domain; (b) AZ-granular placement + change domains + static stability (chosen).
**Why not (a):** most real outages are a bad change or one zone. Region-only planning over-builds for the rare case and under-builds for the common one (F11).
**Evidence class:** E4 (F11), E5; `39_G5` D6
**Invariant:** INV-8, INV-12.
**Failure mode:** a config push reaches every region at once. *Mitigation:* the registries ride E4's broadcast class with an epoch per region, and promotion of a config epoch is gated per region.

### D7 — The authoritative-state register: classes A, A-audit, B and C with RPO/RTO and restore order

**Decision:** Adopt CT-K2-7 with this initial content (PROPOSED E5):

| Store | Class | In-region | Cross-region | RPO (AZ / region) | RTO | Restore order |
|---|---|---|---|---|---|---|
| Removal service: suppression records, deny epochs | A | consensus 5 voters (D9) | 2 regions + witness | 0 / 0 | seconds (quorum election) | **1** |
| Coordination service (registries, leases, heads) | A (small) | 5 voters across 3 AZs | snapshots to the DR copy | 0 / ≤ 5 min | ≤ 1 h (new home) | 2 |
| Table catalogs + observation and docs table metadata | A | multi-AZ object storage + catalog consensus | replicated cut to the EU + DR copy (E4 D9) | 0 / ≤ 60 s p99 lag | write plane ≤ 24 h | 3 |
| Served-set content packs | A | multi-AZ object storage | EU content store + DR copy | 0 / lag | serving: none (EU keeps serving) | — |
| Raw payload history (48.9 PB) | A, protected by soft deletion and version retention | multi-AZ object storage | **none at C0** (declared) | 0 / unavailable; **lost on region destruction** | until the region recovers | — |
| KE tables + commit log | A | log consensus per bucket; tables on the substrate | log shipping to the EU + DR copy | 0 / ≤ 60 s | ≤ 24 h | 4 |
| Job store (per region) | A | synchronous zone replicas | PITR log to another region's object store (≤ 5 min); ZDR state excluded | 0 / ≤ 5 min | in region: ≤ lease TTL + 5 s; cross-region: no failover at C0 | 5 |
| Ledgers (credit, usage aggregates), key directory | A | synchronous zone replicas | async to DR ≤ 1 min; keys replicated as hashes to every region | 0 / ≤ 1 min | ≤ 4 h (new home) | 2 |
| Attempt log, membership log, epoch-ack log, purge receipts, check verdicts | A-audit | multi-AZ | DR copy | 0 / ≤ 5 min | — | after 3 |
| Index segments, KE projections, KVs, Bloom filters, caches, frontier hot set | B | replicated for availability | EU segments are replicas | n/a (rebuild from A at a cut) | per owner (G5 cold start 2–36 min per node; KE rebuild ≤ 24 h, F1 D8) | after A |
| Metrics, traces, stamps | C | best effort | none | — | — | — |

**Options considered:** (a) back up everything; (b) back up only what cannot be rebuilt, and test the rebuild path for class B (chosen).
**Why not (a):** 51 PB of mostly derived or immutable bytes. A second copy of history costs ≈ +$165k/month of transfer plus storage (`24_E1` D11), protects against no failure that soft deletion and version retention do not, and enlarges the purge surface (RM2).
**Evidence class:** E4 (F11), E5; `24_E1` D9–D11; `45_I4` D13
**Invariant:** INV-K2-c, INV-4, INV-1 (amended).
**Failure mode:** class-B rebuild is untested, so a segment-store loss turns into a week. *Mitigation:* G5's periodic rebuild audit (`39_G5` §6.7(a)) doubles as the rebuild drill, and its duration is recorded as the class-B RTO.

### D8 — Backups: soft deletion and version retention for bulk immutable bytes; PITR to a separate account for transactional stores; content-bearing backups expire inside RM2; every restore applies the deny set first

**Decision:**
- Bulk object stores use create-only objects, non-current version retention ≤ 7 days (`24_E1` §7), a GC safety delay, and a GC halt on a stale root watermark (`24_E1` §7). That is SRE's soft-deletion layer (F11).
- Transactional stores (job store, ledgers, registries, catalogs) use continuous PITR to an immutable store in a **separate account** and another region.
- Backups that contain third-party page content or tenant content are retained ≤ 21 days (PROPOSED), so they age out inside RM2's 30 days. Older backups are metadata-only.
- **Every restore and every replay loads the current suppression set before any read path or emitter opens** (FS-15; `14_B3` D11(4)).
- Every class-A store has a restore test at least monthly, and each restore is timed against its RTO (INV-K2-c).

**Options considered:** (a) cross-region replicas as backups; (b) long-retention backups with purge-on-restore only; (c) the chosen split.
**Why not the others:** (a) replicates corruption and deletes (F11). (b) keeps removed content in backups past RM2, which makes the purge receipt untrue.
**Evidence class:** E4 (F11), E5
**Invariant:** INV-4, INV-K2-c.
**Failure mode:** a restore of the job store from 20 days ago would revive outputs quoting a source removed yesterday. *Mitigation:* job-output readers redact at read against the current deny set (Y2 B11). The restore path runs the purge plan (CT-162) for receipts newer than the backup.

### D9 — The removal service is the one cross-region consensus group (2 + 2 + witness); removals acknowledge only when durable in two regions; deny epochs survive the loss of either serving region

**Decision:**
- Suppression records and the deny-epoch head live in a 5-voter consensus group: 2 voters in the home region (separate AZs), 2 in the EU and 1 witness in a third location (PROPOSED: the DR storage region).
- A removal accept commits through the group, so its RPO is 0 across regions.
- The elected leader publishes epochs and a heartbeat every 10 s. Distribution stays on E4's broadcast class (`27_E4` D10).
- A replica's freshness proof is the newest heartbeat epoch it has applied. It fails closed past `D_max` only if it cannot reach a heartbeat. That now means "partitioned from the quorum", not "the home region is down".

**Options considered:**
- (a) keep removal in the home region only (B3 D14 as written);
- (b) per-region removal services with merge;
- (c) a cross-region quorum with a witness (chosen);
- (d) relax `D_max` when the home region is down.

**Why not the others:**
- (a) turns a home outage into a global outage after 10 minutes, because every EU replica fails closed. This contradicts B3 D14's "a read region … keeps serving".
- (b) is multi-master for the one dataset whose deletes must never be lost (F6's resurfacing).
- (d) silently weakens INV-4 exactly when nobody is watching.

The cost of (c) is one inter-region round trip on each removal accept (low volume) and one witness voter.
**Evidence class:** E4 (F1 majority arithmetic, F6), E5
**Invariant:** INV-4, INV-10 (region-scoped records still carry their scope), INV-12.
**Failure mode:** the witness and one region are lost together. *Effect:* 2/5 voters remain, so no quorum and no new removals. Replicas fail closed after `D_max` in the surviving region. That is deliberate: INV-4 outranks availability. *Probability:* two independent site failures at once.
**Outline delta:** AMENDS `14_B3` D14 (failover) and D11(4); CONFLICT CF-K2-1 (below).

### D10 — Asymmetric regional failover: refuse pinned tenants, steer non-pinned ones; FROZEN mode; operator-initiated, automated, fenced promotion of a new home

**Decision:** Adopt §5.7, including CT-K2-9, the FROZEN semantics (`INDEX_FROZEN` notice, floors measured against replicated versions, lanes reported as `frozen`), EU spillover under J1's ladder with an EU-tenant floor, and `T_promote` 4 h. Write-plane RTO ≤ 24 h (PROPOSED).
**Options considered:**
- (a) no failover: a home outage is a US outage;
- (b) the chosen degraded spillover plus manual promotion;
- (c) automatic promotion on health checks;
- (d) a US standby read region (q-candidate 1);
- (e) multi-master (rejected by HD-10).

**Why not the others:**
- (a) wastes ≈ 40–50% of US mean load that the EU could serve at off-peak hours (N14).
- (c) promotes on false alarms, costing a fenced epoch and replication-lag data loss (F11).
- (d) is the right answer for 99.99%, but it is an ≈ +12% cost decision for the operator.

**Evidence class:** E4 (F11), E1 (F14 refuse-not-fallback), E5
**Invariant:** INV-10, INV-12, INV-8, INV-4.
**Failure mode:** **split brain after the old home returns.** The returning writers hold old epochs. Every resource rejects them because the new home's coordination service minted higher epochs, and the returning region boots in "fenced" state until an operator re-joins it as a read region (INV-12). *Detect:* fencing-rejection log spikes.

### D11 — One linearizable coordination service per home region, 5 voters across 3 AZs, namespaced per protocol; consensus for pointers, never per item

**Decision:** Adopt CT-K2-8 and §6. One service (or one technology deployed per namespace) carries crawl ownership, committer epochs, the release registry, KE promotion and partition leases, relay and scheduler leases, and the registry heads. Its load is ≈ 2–3×10² writes/s (N8). Every correctness lease has a checked token (§6.5). Read modes are explicit. Clients resolve uncertainty by `op_id`.
**Options considered:**
- (a) a consensus round per item (per fetch, per row);
- (b) per-team ad hoc stores;
- (c) one small service with namespaces (chosen);
- (d) timing-only leases in a non-consensus cache.

**Why not the others:**
- (a) costs 1.1×10⁵–2×10⁵ writes/s against an event that happens a few times a day (`18_C4` D2(c)).
- (b) multiplies the failure semantics, as E4 D10 argued for broadcast.
- (d) is F2's unsafe case.

**Evidence class:** E4 (F1–F5), E5
**Invariant:** INV-12, INV-K2-d.
**Failure mode:** the coordination service loses quorum (two AZs down). *Effect:* writes and crawl pause, and serving continues. *Recover:* restore quorum; holders re-acquire with new epochs.

### D12 — The drill programme: continuous, monthly and quarterly drills with steady-state hypotheses and blast-radius limits

**Decision:** Adopt CT-K2-10 and the §9 catalogue.
- **Continuous (daily, production, minimal blast radius):** zombie holder per protocol, lost CAS response, replica kill, cell lease expiry, a doorbell drop, suppression canary.
- **Weekly:** one shard-group N−1 at peak.
- **Monthly:** AZ evacuation of serving (production), and a restore test per class-A store.
- **Quarterly:** a home-region-loss game day in a full-scale staging region, plus a production *rehearsal* that runs FROZEN mode and spillover on the EU for 15 min with promotion dry-run only.

Each drill states inject, steady-state SLI, hypothesis (INV), abort condition and pass criteria (F12).
**Options considered:** (a) drills only before launch; (b) a scheduled programme (chosen).
**Why not (a):** protocols decay with every deploy, and an untested restore is not a restore (F11).
**Evidence class:** E4 (F11, F12), E5
**Invariant:** every INV a drill names.
**Failure mode:** a drill causes the outage it tests. *Mitigation:* blast-radius caps, an abort on SLO burn above 6×, and drills scheduled off-peak except the peak N−1 drill, which is the point.

---

## 8. Trade-offs and alternatives (by mechanism; Exa labelled)

| Concern | Chosen | Alternatives (mechanism) | Switch when | Exa |
|---|---|---|---|---|
| Write-path observability | per-version stamps + histograms | per-document tracing; end-to-end lane metrics only | sampled document traces for drill-downs are always allowed | **UNKNOWN** |
| Read-path tracing | spans at every node, tail retention, explain-by-replay | log candidate lists; head sampling only | — | **DISCLOSED** (Canon, 2026-04-17): tracing at every invocation boundary, "which subsystem dropped the URL" (F14) |
| Alerting | SLO burn rates; invariant audits | static thresholds on causes | — | **UNKNOWN** |
| Availability target | 99.9% interactive | 99.99% with a US standby (+≈ 12% cost) | the operator funds q-candidate 1 | **DISPLAYED** (status page, 90 days to 2026-11-30): 99.99% Search, 99.92% Agents API, method unknown (F13) |
| Coordination | one consensus service, namespaces, fencing at resources | per-item consensus; timing-only leases; per-team stores | — | **UNKNOWN** |
| Cross-region authority | single home + a removal quorum with a witness | multi-master; home-only removal | — | **DISCLOSED** (2026-11-13): main index replicated into the EU; refuse rather than fall back (F14). Write topology **UNKNOWN** |
| Backups | soft deletion for bulk + PITR for transactional | full second copies; replicas as backups | history becomes contractually required (Snapshot SLA) | **UNKNOWN** (SOC 2 Type II, F13, implies controls but states none) |
| Failover | operator-initiated automated promotion; FROZEN serving | automatic promotion; no failover | detection precision is proven ≥ 99% over a year of drills | **UNKNOWN** |
| Data quality | registry: gate vs alarm | all-gate; all-alarm | — | **UNKNOWN** |

---

## 9. Failure modes and drills (the K2 catalogue; plane drills keep their own ids and link here)

| # | Inject | A naïve system shows | Detect | Recover | Invariant |
|---|---|---|---|---|---|
| K2-1 | Home region unreachable from the EU for 30 min | EU fails closed at `D_max`; global outage | region-state FROZEN; deny heartbeat from the quorum continues | serve last `R` with notice; spillover under admission | INV-4, INV-8, INV-10 |
| K2-2 | Home region destroyed | data loss of unknown scope; two homes | operator declaration | fenced promotion in D7 order; history declared lost | INV-12, INV-K2-c |
| K2-3 | Old home returns after promotion | its publisher and committers resume writing | fencing-rejection spike | boot fenced; re-join as a read region | INV-12 |
| K2-4 | One AZ in the home region lost at peak | voter quorum lost; 1 of 3 replica groups gone | AZ health; consensus remains on 3/5 voters | binding on 2 groups (h_min = 2); fleets rebalance | INV-11, INV-12 |
| K2-5 | Coordination service unavailable for 60 s | double owners; or everything fails | lease renewals fail; holders self-fence | crawl and publish pause; serving continues; re-acquire | INV-12, INV-K2-d |
| K2-6 | A zombie publisher resumes after a 40 s pause | rollback release | stale-epoch CAS reject | none (G5 FD-4) | INV-12 |
| K2-7 | Restore the job store from a 10-day-old backup | outputs quoting removed sources reappear | suppression canary on job outputs | deny set loaded first; read-time redaction; purge-plan replay | INV-4 |
| K2-8 | Telemetry store down 1 h | blind on-call; false "all green" | heartbeat metrics missing → page | audits spool; gaps marked | INV-K2-b |
| K2-9 | A parser regression empties 5% of main texts on one template | days of bad content | drift check on the template null rate (alarm + quarantine) | E2 repair order via lineage | INV-2, INV-3 |
| K2-10 | A suppression canary resurfaces in the result cache in the EU | silent policy breach | suppression canary per enforcement point → page | flush; root-cause the cache filter (B1 D9 read-time rule) | INV-4 |
| K2-11 | Witness + EU lost together | — | removal quorum lost | home fails closed after `D_max` (by design); restore a voter | INV-4 |
| K2-12 | DNS failover sends EU-pinned keys to the US | silent cross-region serving | `REGION_MISMATCH` counter (J2 FD-4) | refused before metering | INV-10 |
| K2-13 | A stage record aged out while a URL is investigated | a wrong dossier answer | dossier `unknown{stage}` | extend retention for audit classes, never guess | INV-15, INV-8 |
| K2-14 | Untested class-B rebuild (segment store lost) | week-long recovery | rebuild audit duration > RTO | budget builders; class-B RTO recorded | INV-K2-c |

---

## 10. Evolution (v0 → design point → beyond)

- **v0 (one host, 5×10⁶ docs, 5 req/s; X4 S0).** Same contracts. Spans, stamps, attempt log and membership log run on one box. The coordination service is a 3-voter local cluster, or one voter, with the same API and fencing semantics. The dossier works from day one, because it is point reads. Backups are PITR to object storage, and restore is tested in CI. No region, no witness. Canaries are freshness and suppression only.
- **Design point.** As specified: 3 AZs, the EU read region, the removal quorum with a witness, FROZEN mode, the drill programme.
- **10× / 99.99%.** A US standby read region (N15). The witness becomes a full voter site. Automatic promotion is considered only after a year of drills prove detection precision. A second write region is **deliberately not** planned: it would need cross-region conflict resolution for heads, releases and KE commits (HD-10).

---

## 11. Invariants upheld, and proposed

- **INV-4** (removal dominates): suppression canaries; deny-first restores; the removal quorum keeps freshness provable under home loss (D9).
- **INV-5** (lineage): stamps, membership log, dossier, lineage audits.
- **INV-7** (clocks): every SLI names its lane and clock. Stamps use only registered clocks.
- **INV-8** (fail loud): FROZEN notice; dossier `unknown`; partiality SLI.
- **INV-10** (region confinement): refuse-not-fallback for pinned tenants; residency canaries.
- **INV-11** (one read set): trace audit.
- **INV-12** (fenced, forward-only): CT-K2-8; fencing drills; fenced promotion.
- **INV-16** (exactly-once effects): audit records through the outbox.

**Proposed (provisional ids; the coordinator numbers them):**
- **INV-K2-a — Named measurement.** Every SLI, alarm and dashboard series names its lane or surface, its population (denominator with recorded exclusions), unit, quantile and region. Quantiles merge from histograms and are never averaged (generalises A6-005, A6-131).
- **INV-K2-b — Telemetry is subordinate.** Telemetry is never on a request's correctness path. Its loss degrades visibility, never serving. No field above a sink's registered content class reaches that sink.
- **INV-K2-c — Tested restores.** Every class-A store has a restore tested within its RTO in the last 31 days. Every restore and replay applies the current suppression set before any read path or emitter opens.
- **INV-K2-d — No authority from time alone.** Every correctness lease carries a monotone epoch checked by the resource. Where the resource cannot check, the holder self-fences inside its lease, a quiet period follows, and the overshoot bound is stated and audited.
- **INV-K2-e — One home, fenced; one cross-region quorum.** Write authority moves between regions only by an operator-initiated, fenced promotion. The removal service's quorum is the only automatic cross-region authority transfer.

---

## 12. Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (Canon post, 2026-04-17; `41_H2` F1): tracing at every invocation boundary, used to find which subsystem dropped a URL.
> - **DISCLOSED** (EU post, 2026-11-13; `51_J2` F4): EU keys refused elsewhere; no silent fallback to the US; monitoring for EU data leaving the region.
> - **DISPLAYED** (status.exa.ai, retrieved 2026-11-30; F13): 90-day uptime 99.99% Search, 99.92% Agents API. Method unknown.
> - **UNKNOWN:** coordination technology, write topology, DR posture, RPO/RTO.

---

## Open questions

1. **(q-candidate 1) Region-loss posture.** Accept degraded US service via EU spillover (≈ 48% of US mean, ≈ 9% of peak) and a 99.9% target? Or fund a US standby read region (≈ $1.0M/month, ≈ +12%; ≈ $2.5M for full capacity) for 99.99%? *Working default:* spillover and 99.9% at C0; the standby is an evolution item.
2. **(q-candidate 2) Removal quorum across regions with a witness** (D9). It amends B3 D14's failover text and adds a cross-region round trip to each removal accept. *Working default:* adopt. The alternative is to accept that a home outage fails every region closed after `D_max`.
3. **J1 credit and spend leases under home loss.** J1's ledger is home-only. Beyond the lease horizon, does a read region shed billable traffic or serve on last-known balance with a bounded overdraft? K2 needs serving to continue for ≥ `T_promote` (4 h). *Hedge:* J1 declares a home-outage mode (X2).
4. **`INDEX_FROZEN` notice code** is new on B1's notice list (CT-B1-22). X2 to ratify it, or to map it onto the read-set token's staleness disclosure.
5. **F5-F12's fail-loud on `K_R` age** must be measured against replicated versions in FROZEN mode (§5.7). F5/X2 to amend.
6. **US capacity for the EU's 15% on EU loss** at peak under N+1. K2 measures it (Y8 X-6). If it does not fit, deep tiers shed first.
7. **Witness placement.** The third location must be independent of both regions' failure domains, and its jurisdiction must be compatible with storing suppression records, which may include personal data under erasure requests (K3).
8. **Backup retention ≤ 21 days for content-bearing backups** vs legal-hold exports (`24_E1` D11(4)). K3 to confirm the hold path is separate.
9. **Class-B rebuild RTOs** (segment store loss; KE projections) are unmeasured. G5/F5 record them from the rebuild audits.
10. **Telemetry compute** (tail sampling tier) is unpriced. K4 prices it under NFR3.

## Spec requirements emitted

1. **REQ-K2-01 (MUST)** Every metric conforms to CT-K2-1: it names lane, surface or hop, population with exclusions, unit, and region, as a mergeable histogram or counter, with no host, URL, tenant or query labels. *Acceptance:* a schema lint over metric registrations; a cardinality budget alarm at 10⁴ histogram series per region.
2. **REQ-K2-02 (MUST)** Every telemetry sink is registered with its content classes in J2's sink registry, and emit libraries drop fields above them. *Acceptance:* a ZDR canary-token scan over every sink finds zero tokens.
3. **REQ-K2-03 (MUST)** Telemetry failure never fails or delays a request beyond the H2 overhead budget. *Acceptance:* a drill that kills the telemetry pipeline shows no SLO change.
4. **REQ-K2-04 (MUST)** Audit-class records (attempt log, membership log, fencing rejections, epoch acknowledgements, purge receipts, check verdicts) are written through the outbox and retained per §4. *Acceptance:* a crash-between-effect-and-audit test shows no missing audit row.
5. **REQ-K2-05 (MUST)** The SLO registry (CT-K2-2) contains §5.2's availability, latency, completeness, freshness and correctness SLIs per surface and region, with PROPOSED targets as configuration. *Acceptance:* a dashboard per SLO with a 30-day budget.
6. **REQ-K2-06 (MUST)** Paging uses multi-window burn rates (default 14.4× 1 h/5 min, 6× 6 h/30 min; ticket 1× 3 d/6 h) or an invariant-audit breach only. *Acceptance:* an alert lint rejects cause-only pages; replayed incidents show page precision ≥ 90%.
7. **REQ-K2-07 (MUST)** Availability counts our own shedding 429s, 5xx and deadline overruns as bad. `PARTIAL_RESULTS` counts as available and feeds the completeness SLI. *Acceptance:* SLI unit tests over labelled responses.
8. **REQ-K2-08 (MUST)** Suppression canaries run per region through every basis class and every enforcement point, and any canary served after its `t_rm_eff` pages. *Acceptance:* RM1 measured per point; an injected cache bypass is caught within 5 min.
9. **REQ-K2-09 (MUST)** Residency and ZDR canaries run per region over every sink and store. *Acceptance:* zero leaks over 30 days; an injected leak pages.
10. **REQ-K2-10 (MUST)** The data-quality check registry (CT-K2-4) supports gate, alarm and quarantine actions at seal, cut, manifest and promotion. A gate verdict id is required by the activation CAS. *Acceptance:* an activation without a passing gate verdict is rejected.
11. **REQ-K2-11 (SHOULD)** Drift checks compare against a versioned reference (shadow run or last approved generation), not a moving window. *Acceptance:* a property test where a gradual drift over 30 days still trips the check.
12. **REQ-K2-12 (MUST)** The URL dossier (CT-K2-5) returns the first blocking stage with a closed reason code over §5.4's stages, states `unknown{stage}` when a record has aged out, and is audited and role-gated for suppression. *Acceptance:* seeded fixtures for each stage return the right stage; p95 ≤ 10 s.
13. **REQ-K2-13 (MUST)** G5 writes the membership change log (CT-K2-6) with each manifest, retained 30 days. *Acceptance:* for a random sample of evictions and tier moves, the log names release, op and reason.
14. **REQ-K2-14 (MUST)** Freshness dashboards show lane latency and corpus age per tier and region separately, and coverage panels show served docs against tier quotas, view coverage and KE coverage with intervals. *Acceptance:* the panels exist with named denominators (INV-K2-a lint).
15. **REQ-K2-15 (MUST)** The home region survives the loss of any one AZ at peak with RPO 0 for class-A stores and with interactive SLOs held. *Acceptance:* the monthly AZ-evacuation drill.
16. **REQ-K2-16 (MUST)** Every change type (binary, config, model, policy, data definition) rolls out one failure domain at a time with bake and an automatic halt on a 6× burn. *Acceptance:* a deploy-pipeline test where an injected regression halts at the first domain.
17. **REQ-K2-17 (MUST)** No data-plane failover step depends on a control-plane operation. *Acceptance:* the failover runbook's steps are audited against a list of control-plane calls; the drill runs with the control plane disabled.
18. **REQ-K2-18 (MUST)** Every store is registered in CT-K2-7 with class, replication, backup, RPO, RTO and restore order. Class-A stores without a registration fail the deploy lint. *Acceptance:* the lint.
19. **REQ-K2-19 (MUST)** Every class-A store has a restore test at least every 31 days, timed against its RTO (INV-K2-c). *Acceptance:* the restore-test log.
20. **REQ-K2-20 (MUST)** Every restore and replay loads the current suppression set before any read path or emitter opens. *Acceptance:* a restore-then-probe test with a suppression newer than the backup.
21. **REQ-K2-21 (MUST)** Backups containing third-party page or tenant content are retained ≤ 21 days (PROPOSED), and transactional backups go to a separate account and region. *Acceptance:* a retention audit; the purge receipt enumerates backup classes.
22. **REQ-K2-22 (MUST)** The removal service runs as a 5-voter consensus group (2 home, 2 EU, 1 witness). A removal is acknowledged after quorum commit, and deny-epoch heartbeats continue when either serving region is lost. *Acceptance:* the K2-1 drill (no EU replica crosses `D_max`); the K2-11 drill (fail closed when quorum is lost).
23. **REQ-K2-23 (MUST)** Region state (CT-K2-9) drives FROZEN mode: last-release serving with an `INDEX_FROZEN{since}` notice, floors and lane alarms measured against replicated versions, Snapshot unavailable. *Acceptance:* the K2-1 drill shows the notice and no KE join failures.
24. **REQ-K2-24 (MUST)** Region-pinned tenants are refused, never failed over. Non-pinned traffic is steered with J1's shedding ladder and a floor for the receiving region's own tenants. *Acceptance:* the EU-loss drill; the J2 FD-4 counter.
25. **REQ-K2-25 (MUST)** Promotion of a new home is operator-initiated, fully automated and fenced: a new home epoch, D7's restore order, old-epoch rejection at every resource. A returning old home boots fenced. *Acceptance:* the K2-2 and K2-3 game-day drills.
26. **REQ-K2-26 (MUST)** The coordination service (CT-K2-8) is linearizable, runs 5 voters across 3 AZs, never reuses epochs, exposes explicit read modes and `op_id` lookup, and treats watches as doorbells. *Acceptance:* a Jepsen-style partition and pause test suite (X4) shows no stale-epoch acceptance.
27. **REQ-K2-27 (MUST)** Every correctness lease in §6.5's table carries an epoch checked by the resource. Egress uses self-fence + quiet period with an audited overshoot bound. *Acceptance:* the daily zombie drill per protocol is rejected; the attempt-log epoch audit is clean.
28. **REQ-K2-28 (SHOULD)** The timing parameters of §6.6 are configured in one registry and validated together (`V + pause margin < TTL`; heartbeat ≪ `D_max`). *Acceptance:* a config lint.
29. **REQ-K2-29 (MUST)** The drill catalogue (CT-K2-10) runs on §D12's cadences with steady-state SLIs, hypotheses, abort conditions and recorded results. *Acceptance:* a drill report per period; an overdue drill opens a ticket.
30. **REQ-K2-30 (SHOULD)** K2 measures and publishes to the worksheet the numbers plane rows assigned it (Y3 §6.4; REQ-C4-15, REQ-C3-24, REQ-E2-25/26, REQ-E3-21, REQ-E5-27/28, REQ-G1-20, REQ-G3-25, REQ-G4-17, REQ-G5-28; OQ-244, OQ-260). *Acceptance:* each has a dashboard panel and an `assumptions.csv` update proposal.

## Register deltas

### Sources
- In Search of an Understandable Consensus Algorithm (Extended) · paper · consensus · E4 · 2014 · 2026-11-30T04:04:40Z · https://raft.github.io/raft.pdf · VERIFIED
- How to do distributed locking · engineering write-up · locking/fencing · E4 · 2016-02-08 · 2026-11-30T04:05Z · https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html · VERIFIED
- The Chubby lock service (abstract page) · paper · coordination · E4 · 2006 · 2026-11-30T04:05Z · https://research.google/pubs/the-chubby-lock-service-for-loosely-coupled-distributed-systems/ · PARTIALLY VERIFIED
- etcd API guarantees · official docs · coordination · E4 · undated (v3.5) · 2026-11-30T04:05Z · https://etcd.io/docs/v3.5/learning/api_guarantees/ · VERIFIED
- ZooKeeper recipes (r3.9.3) · official docs · coordination · E4 · undated · 2026-11-30T04:07Z · https://zookeeper.apache.org/doc/r3.9.3/recipes.html · VERIFIED (the `current` URL returned HTTP 404)
- Amazon's Dynamo · paper (author-hosted) · replication · E4 · 2007-10 · 2026-11-30T04:07Z · https://www.allthingsdistributed.com/2007/10/amazons_dynamo.html · VERIFIED
- SRE book, Monitoring Distributed Systems · practitioner book · monitoring · E4 · 2016 · 2026-11-30T04:06Z · https://sre.google/sre-book/monitoring-distributed-systems/ · VERIFIED
- SRE workbook, Alerting on SLOs · practitioner book · alerting · E4 · 2018 · 2026-11-30T04:06Z · https://sre.google/workbook/alerting-on-slos/ · VERIFIED
- SRE book, Data Integrity · practitioner book · backups · E4 · 2016 · 2026-11-30T04:09Z · https://sre.google/sre-book/data-integrity/ · VERIFIED
- Dapper (abstract page) · paper · tracing · E4 · 2010 · 2026-11-30T04:06Z · https://research.google/pubs/dapper-a-large-scale-distributed-systems-tracing-infrastructure/ · PARTIALLY VERIFIED
- OpenTelemetry sampling concepts · official docs · tracing · E4 · undated · 2026-11-30T04:08Z · https://opentelemetry.io/docs/concepts/sampling/ · VERIFIED
- Deequ README · OSS · data quality · E4 · undated · 2026-11-30T04:07Z · https://github.com/awslabs/deequ · VERIFIED
- AWS DR whitepaper, DR options in the cloud · official docs · DR · E4 · undated · 2026-11-30T04:07Z · https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html · VERIFIED
- Principles of Chaos Engineering · practitioner write-up · drills · E4 · undated · 2026-11-30T04:07Z · https://principlesofchaos.org/ · VERIFIED
- Exa status page · first-party operational page · reliability · E1 · live (90-day window) · 2026-11-30T04:09Z · https://status.exa.ai · VERIFIED (as displayed)
- Exa security reference · docs · security · E2 · undated · 2026-11-30T04:10Z · https://exa.ai/docs/reference/security.md · VERIFIED
- Third-party Exa uptime trackers (search results only) · E6 · not used · 2026-11-30 · search "Exa API status page uptime" · UNVERIFIED

### Claims
- Raft commits on a majority, fences stale terms, and needs a majority round or a clock-bound lease for leader reads · E4 · consensus · F1 · VERIFIED
- A lease without a resource-checked fencing token is unsafe under pauses · E4 · coordination · F2 · VERIFIED
- Sloppy quorums can resurface deletes · E4 · replication · F6 · VERIFIED
- Burn-rate paging 14.4× (1 h/5 min), 6× (6 h/30 min), ticket 1× (3 d/6 h) for a 99.9% SLO · E4 · alerting · F8 · VERIFIED
- Replication is not recoverability; restores must be tested · E4 · backups · F11 · VERIFIED
- Exa's status page displays 99.99% (Search), 99.99% (Websets), 100.0% (MCP), 99.92% (Agents API) over 90 days, method unknown · E1 · Exa reliability · 2026-11-30 · F13 · VERIFIED (as displayed)
- Exa publishes no SLA, RPO, RTO or DR design in its docs · E2 · Exa · F13 · UNVERIFIED as absence (unknown, not absent)
- Under HD-10 with home-only removal, a home-region loss fails every read region closed after `D_max` · E5 · K2/K3 · D9 · derived

### Glossary
- **Stamp** (CT-E4-9): a per-version hop timestamp; the write path's unit of tracing.
- **Dossier**: the URL explanation (CT-K2-5); its output is the "first blocking stage".
- **Membership change log** (CT-K2-6): the per-release record of why a `doc_key` entered or left.
- **Corpus age**: `now − t_fetch` of the served copy (vs lane latency).
- **FROZEN** (region state): serving the last release while the home region is unreachable.
- **Efficiency lease / correctness lease**: overlap is wasteful vs overlap is unsafe (F2).
- **Quiet period Q**: a wait after re-grant covering the old holder's in-flight actions when the resource cannot check tokens.
- **Witness voter**: a third-site voter that lets two regions form a majority.
- **Class A / A-audit / B / C**: the authoritative-state classes (D7).
- **Burn rate**: the rate of error-budget consumption relative to the SLO (F8).

### Contracts
- CT-K2-1 Telemetry envelope and metric schema · every plane → K2 sinks, K1, K4 · named populations; no high-cardinality labels; sink content classes · new
- CT-K2-2 SLO registry · K2 → alerting, dashboards, J1 status, K1 · good/valid predicates; burn windows · new
- CT-K2-3 Alert contract · K2 → on-call · burn or invariant only; runbook, owner, failure domain · new
- CT-K2-4 Data-quality check registry and verdicts · owners → K2 → E2, G5, F5/F6 activation · gate/alarm/quarantine; versioned references · new
- CT-K2-5 URL dossier query · K2 → support, owners, K3 · first blocking stage; audited; suppression role-gated · new
- CT-K2-6 Release membership change log · G5 → K2, K1, D3 · per release × doc_key op + reason · new (G5 producer)
- CT-K2-7 Authoritative-state register · owners → K2, K3, E5, X3 · class, RPO, RTO, restore order; links CT-161 · new
- CT-K2-8 Coordination service API · K2/X3 → C1/C4, E1, E2, E4, F5, G5, I4, K3 · lease/epoch/CAS/op_id; explicit read modes; watches as doorbells · new (realises `18_C4` D2's "small linearizable store" and G5's "K2 primer")
- CT-K2-9 Region state record · K2 → J1, H2, lanes, F5, G5 · normal/degraded/frozen/evacuating/promoting · new
- CT-K2-10 Drill catalogue and results · K2 → owners, X4 · new
- CT-071 (refined): the removal service is a cross-region consensus group; the deny-epoch heartbeat is the freshness proof (D9)

### Invariants
- INV-K2-a Named measurement (new)
- INV-K2-b Telemetry is subordinate (new)
- INV-K2-c Tested restores, deny set first (new; refines INV-4's restore clause)
- INV-K2-d No authority from time alone (new; generalises INV-12 and INV-C4-a)
- INV-K2-e One home, fenced; the removal quorum is the only cross-region authority transfer (new; refines INV-10/INV-12 under HD-10)
- INV-4 confirmed, with the D9 mechanism for freshness under home loss

### Conflicts
- **CF-K2-1** `14_B3` D14 ("a read region that loses the home region keeps serving") vs `14_B3` D11(4) + `27_E4` D10 (a region partitioned from deny deltas fails closed past `D_max`). Under home-only removal, the second rule defeats the first. *Proposed resolution:* D9's cross-region removal quorum (q-candidate 2). Owners: K3, X2.
- **CF-K2-2** `33_F5` F5-F12 (KE joins fail loud when `now − K_R` exceeds the floor) vs home-region loss. *Proposed:* measure against replicated versions in FROZEN mode (D10). Owners: F5, X2.
- **CF-K2-3** HLD v1 places the home region and 85% of serving in one region (`region_share_primary`). A region-level event therefore costs most serving capacity, not just writes. *Disposition:* D10 spillover + q-candidate 1.
- **CF-K2-4** `45_I4` D13 (no cross-region job failover at C0) is retained. K2 adds cross-region PITR for the job store (RPO ≤ 5 min) as DR, not failover. Consistent.
- **CF-K2-5** `50_J1` credit and spend leases under home loss are unspecified (OQ 3). Owners: J1, X2.

### Open questions
- OQ-K2-1 Region-loss posture and availability target (q-candidate 1)
- OQ-K2-2 Removal quorum across regions (q-candidate 2)
- OQ-K2-3 J1 behaviour under home loss beyond the lease horizon
- OQ-K2-4 `INDEX_FROZEN` notice in B1's notice list
- OQ-K2-5 Witness placement and jurisdiction (K3)
- OQ-K2-6 Class-B rebuild RTOs (G5, F5)
- OQ-K2-7 US headroom for EU traffic at peak (Y8 X-6)

### Risks
- RK-K2-1 Home-region loss becomes global through `D_max` if D9 is not adopted · likelihood low, impact very high · D9 · K2, K3
- RK-K2-2 Untested restores fail when needed · medium / high · monthly restore tests (INV-K2-c) · K2, owners
- RK-K2-3 Alert fatigue from cause-based alarms · medium / medium · burn-rate-only paging · K2
- RK-K2-4 Canaries take a special path and pass while real items fail · low / high · ordinary hosts, rotation · K2, K3
- RK-K2-5 The tail-sampling tier is costlier than budgeted (F9: dozens to hundreds of nodes) · medium / low · 3% retention; K4 pricing · K2, K4
- RK-K2-6 False automatic promotion, if automation is later enabled · low / high · operator-initiated only · K2

### Design inputs (proposed `assumptions.csv` rows; REQ-B2-02/REQ-B2-16)
- `slo_avail_interactive` = 0.999 (E5) · `slo_avail_deep` = 0.995 (E5) · `slo_partial_auto_max` = 0.01 (E5)
- `attempt_log_row_bytes` = 100, `attempt_log_compression` = 3 (E5) · `span_keep_fraction` = 0.03 (from `41_H2`)
- `membership_event_bytes` = 24 (E5) · `audit_retention_days` = 30 (E5)
- `t_freeze_s` = 300, `t_promote_h` = 4, `rto_write_plane_h` = 24 (E5)
- `removal_quorum_voters` = 5 (2/2/1) (E5) · `deny_heartbeat_s` = 10 (E5)
- `content_backup_retention_days` = 21 (E5) · `restore_test_period_days` = 31 (E5)
- `us_standby_cost_usd_month` ≈ 1.0e6 (derived; for q-candidate 1)
