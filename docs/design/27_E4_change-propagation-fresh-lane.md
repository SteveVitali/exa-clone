# 27_E4 — Change propagation and the fresh lane: change logs and feeds, outbox effects, ordering and replay, exactly-once effects, the minutes-level path, and backpressure between planes

**Stream:** E (data platform & incremental computation)
**Ledger rows covered:** E4
**Researched:** 2026-11-29 (fetches 2026-11-29T23:53:40Z–23:55:06Z; written from 2026-11-30T00:06:52Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, effort xhigh per Q-24, operator re-dispatch)
**Depends on notes:** `25_E2` and `14_B3` (the `dep:` rows, both present); frame `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen by Q-38); `24_E1`, `13_B2` + `docs/design/capacity/`, `01_A7`, `04_A4`, `08_A6`. Sibling W2 notes read for interface alignment: `18_C4` (D13 spool), `16_C2` (D7 fresh lane, CT-C2-06), `15_C1`, `21_D1`, `22_D2`, `23_D3`, `26_E3` (D6, D10, CT-E3-7), `29_F1` (D4), `30_F2`, `37_G3`, `41_H2`, `45_I4` (§5.7 relay), `50_J1`.
**Confidence overall:** medium-high. The mechanisms are VERIFIED E4 from four source families: three systems papers (MillWheel, Photon, DBLog), official docs of six systems (Spanner change streams, DynamoDB Streams, SQS, Flink, KEDA, Debezium) plus the Reactive Streams spec, one engineering write-up (AWS Builders' Library), and Exa's first-party Skeleton talk (re-fetched). They agree on the load-bearing ideas: positions and versions, not messages, carry correctness; dedup by id needs a horizon; queue backlogs are bimodal, so age is the signal. The latency budget and the drain arithmetic are E5 over worksheet rows. Exa's commit, retry and backpressure internals beyond the talk are **unknown**.

---

## Verdict

1. **The change log is the committed version history of each table shard. Every message is a doorbell, never a mailbox.** A consumer's state is a vector of positions `(table, shard, version)` or `(feed, partition, seq)`. A notification only tells it to look. Losing every notification and every queue costs latency (at most the 5 s poll interval), never correctness (INV-E4-a, D1). This is HD-2's "queues carry pointers" taken to its conclusion, and it is the shape Exa disclosed for Skeleton ("SQS is really the metadata that flows through the system", F1).
2. **Keyed change feeds are written inside the producing commit.** FC-1 (docs → KE) is a set of per-partition feed fragments that the docs shard committer writes in the same group commit that completes the row's FC-1 column set. That is an in-table outbox with contiguous sequence numbers, the same pattern as Spanner's "data change write and the data change record are written within the same transaction" (F2). Feed retention (7 days) is decoupled from table-version retention (24 h) through retention roots (D2).
3. **Exactly-once effects follow a strict preference order: position, then version, then id, then external.** Ordered partitions give O(1) dedup state per partition. Per-key logical versions give horizon-free, order-insensitive apply. Id registries are used only where neither exists, and then with a retention at least the replay horizon (INV-E4-b), because Photon shows what happens past it: "there is no way to detect duplicates" (F5). External sinks get an outbox, a stable event id and receiver dedup (D3, D11).
4. **The minutes-level path is ≈ 115 s at p50 and ≈ 5–6 min at steady-state p99, against L1i targets of 300 s / 1,800 s.** The release cadence (Δ/2 wait plus build plus activation ≈ 80 s) dominates p50. The 30 min p99 is therefore a **disturbance budget**, not a processing budget. E4 reconciles B2's `bud_l1_*` allocation (E1 and E2 had both spent `bud_l1_commit`), adds an activation line, and proposes **hold-then-degrade**: a new version waits at most H = 90 s for its optional vector view, then enters lexical-only, so a GPU backlog can never hold L1i hostage (D6).
5. **The fresh lane is a bounded priority class end to end, not a pipeline.** C2's `lane_hint = fresh` becomes strict dequeue priority at every L1i-critical stage, capped at 10% of stage capacity (2× C2's acquisition reserve), so fresh work can neither starve nor be starved. In steady state it saves only ≈ 10 s, because Δ dominates. Its value shows under pressure, where it keeps L1i[fresh] near 2 min while other classes queue (D6).
6. **Backpressure is durable-log buffering plus an age-based pressure register plus an admission ladder.** It is not blocking buffers. Within a stack, pressure flows upstream to *admission* (discovery first, never T0, fresh or user fetch). No accepted observation is ever dropped (INV-E4-c). Across stacks and regions, consumers never throttle producers: retention absorbs the lag and RESYNC bounds it (INV-E4-d) (D7).
7. **The numbers make shedding discovery the lever.** A critical-path stall of T drains in **3.3 T** at the 1.3× processing headroom, and in **1.4 T** when discovery fetches (33% of successes) are shed during the drain. The day's L1i p99 then survives a stall of ≈ **25 min** instead of ≈ 19 min (§0; D7).

**Invariants upheld:** INV-1, INV-3, INV-4, INV-5, INV-6, INV-7, INV-8, INV-10, INV-11, INV-12, INV-13 (refined), INV-14, INV-16 (refined), INV-24, INV-E2-a. Proposed here: **INV-E4-a** (a notification is never the authority), **INV-E4-b** (dedup horizon ≥ replay horizon), **INV-E4-c** (backpressure never drops accepted work), **INV-E4-d** (cross-stack consumers never back-pressure producers) (§9).

---

## 0. Requirements and the numbers that drive the design

**Functional requirements** (frame: HD-2, HD-10, HD-11; HLD v1 §4.3 write path W3–W7; `14_B3` D3, D7, D9, D10, D12; `25_E2` D7–D9, D13; `24_E1` D3):
- **FR1. Change capture.** Every committed change on the substrate (observation rows, document rows, derived columns, KE tables, registries) is consumable by any number of downstream consumers, in order per key and replayable from a position.
- **FR2. Durable effects.** A state change and the event that announces it commit together (outbox). No effect is lost or duplicated: exactly-once *effects* over at-least-once delivery (INV-16).
- **FR3. Ordering and replay.** Per-key version order is preserved through retries, redrives, reshards and region hops (INV-13). Any consumer can replay from a retained position, or resync from a cut, and converge to the same state (schedule independence, REQ-A6-13).
- **FR4. The minutes-level path.** L1c p50 ≤ 2 min / p99 ≤ 10 min, and L1i p50 ≤ 5 min / p99 ≤ 30 min (`14_B3` D3; `slo_l1_p50_s`, `slo_l1_p99_s`), with a fresh class that C2 can feed (CT-C2-06, `16_C2` D7).
- **FR5. Backpressure between planes.** Overload at any stage slows *admission* upstream and pauses deferrable work. It never drops accepted observations and never couples one stack's ingest to another stack's lag.
- **FR6. Transport for the feeds B3 assigned to E4:** FC-1 transport and outbox (`14_B3` D9), change-feed cursors CT-B3-09 (D10), the replicated feed to read regions (`13_B2` D8: "E4 and G5 define the replicated feed").

**Numbers** (design point; worksheet ids from `docs/design/capacity/`; E5 derivations shown):

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Observation rows committed | 90,774/s | rows (successes + vendor rows) | E5 | `stage_observation_commits_per_s` |
| Successful fetches | 88,459/s, of which discovery 28,935/s (32.7%) | fetches | E5 | `success_per_s`, `discovery_fetch_per_day` |
| Payload-bearing observations (G-CPU input) | 70,602/s = 1,103/s per docs shard | observations | E5 | `payload_rows_per_day` ÷ 86,400; `25_E2` §0 |
| Byte-identical refreshes (pointer observations) | 17,847/s | observations | E5 | `25_E2` §0 |
| New + changed documents (L1i population) | 20,668/s = 1.79×10⁹/day | doc versions | E5 | `stage_index_upserts_per_s` |
| Metadata-only touches | 44,643/s | docs | E5 | `stage_index_touch_per_s` |
| Vendor rows | 2,315/s | rows | E5 | `vendor_rows_per_day` |
| Live fetches (user-fetch identity, write-back) | 1,090/s | fetches | E5 | `live_fetch_per_s` |
| Table shards (obs; docs) | 64; 64 | shards | E5 | `24_E1` D5, D6 (`table_shards`, an E1 delta) |
| Shard commit cadence | ≈ 1/s per shard per table | commits | E5 | `24_E1` D3; `25_E2` §0 |
| Table-version retention | 24 h | hours | E5 | `table_version_retention_h` (E1 delta) |
| Processing headroom | 1.3× mean | ratio | E5 assumption | `fetch_peak_factor` (E3 provisions G-EMB at 1.3×, `26_E3` D6) |
| Cross-region bytes | 11.5 TB/day ≈ 1.06 Gbit/s per read region | bytes | E5 | `repl_bytes_per_day`, `repl_gbps` |
| L1 p50 allocation | queue 20 + parse 30 + embed 60 + commit 30 + publish 60 = 200 s of 300 s | s | E5 | `bud_l1_*` |
| Release cadence; activation | Δ ≈ 60 s; activation p99 ≤ 60 s | s | E5 | `14_B3` D6 |

**Derived numbers that force decisions** (E5, shown in the decisions):
- **Message rates are tiny; payloads never travel.** ≈ 128 doorbells/s (64 obs + 64 docs shard commits) plus KE-table commits, each ≈ 1 KB. That is ≈ 0.2 MB/s of announcements for ≈ 3.1 GB/s of payload ingest (`24_E1` §0). So the notification fabric is a latency device, and any broker suffices (D1).
- **Rows per shard-commit.** 90,774 ÷ 64 ≈ **1,418 observation rows** per obs shard-commit, and ≈ 1,103 payload rows per docs shard per second. A G-CPU work descriptor of one shard-commit is therefore ≈ 1,100 rows, inside the 1,000–5,000-row batches Exa discloses (F1).
- **FC-1 volume.** Upserts ≤ 70,602/s × ≈ 160 B ≈ **0.98 TB/day**. The optional `reobserve` op (D2) adds ≤ 17,847/s × 64 B ≈ 0.1 TB/day. Seven days is **≈ 7.5 TB**, consistent with `14_B3` N2's ≈ 7 TB. Per partition that is ≈ 1,100–1,400 records/s.
- **Dedup state.** An id registry for FC-1 over its 7-day replay horizon would hold 4.3×10¹⁰ ids, ≈ 0.7–1.4 TB. Version-monotone apply needs zero extra state, because the KE's source rows already carry the applied `doc_gen` (`29_F1` D4). Positional cursors are 64 partitions × ≈ 12 consumer groups × ≈ 64 B (D3).
- **The steady-state path.** p50 ≈ 8 (fetch→accept) + 2 (dispatch) + 5 (G-CPU + append) + 20 (G-EMB) + 30 (Δ/2) + 30 (build→CAS) + 20 (activation) = **≈ 115 s**. L1c ≈ 15 s (D6).
- **Backlog drain.** A critical-path stall of T builds 70,602·T observations of backlog (2.5×10⁸ after one hour). At a 1.3× headroom the spare capacity is 21,181/s, so the drain takes 70,602·T ÷ 21,181 = **3.33 T**. Shedding discovery during the drain cuts the input to 41,667/s (59%), so the spare becomes 50,116/s and the drain **1.41 T** (D7).
- **The day's p99 budget.** 1% of 1.79×10⁹ daily versions, ≈ 1.8×10⁷, may exceed 30 min. That is ≈ 14.4 min of arrivals per day. With new arrivals served first and the backlog FIFO, an item arriving a minutes into a stall of T waits T + a·(λ/spare − 1). Solving for 14.4 late minutes gives a stall tolerance of **≈ 19.1 min** without shedding and **≈ 25.5 min** with discovery shed (D7).

---

## 1. Findings (fresh evidence read in this row)

### F1 — Exa's Skeleton: queue-carried metadata, KEDA scaling on input pressure, a redrivable DLQ, 1,000–5,000-row batches, ~20 s of object-store latency, at-least-once delivery with idempotency checks

**Claim:** Skeleton's nodes communicate "using Lance files … together with SQS". Being queue-based gives a clean auto-scaling signal, so KEDA scales nodes on input-side pressure. A dead-letter queue captures non-retriable errors so they can be redriven. A batch is typically 1,000–5,000 rows. Replacing joins with a key-value store means one badly behaved page does not block the rest of the system. Routing through S3 costs roughly 20 seconds of latency across the whole graph. Valkey tracks whether every sink has processed a batch, so the batch can be garbage-collected. Delivery is at-least-once with idempotency checks (Valkey and other mechanisms), "close to 100% exactly once"; in rare cases data is duplicated but never lost, and the speaker reports no data loss since July. Crawl→retrievable is about three minutes at P50, with few-minute ingestion into all indices while backfills run.
**Status:** VERIFIED (re-fetch; consistent with `01_A7` F15, F18 and `04_A4` chronology row 49)
**Evidence class:** E1 (first-person talk, event 2026-11-05)
**Evidence:** https://lancedb.com/reverie/managing-an-index-of-100s-of-billions-of-pages-with-exa-skeleton (embedded transcript, ≈ 08:23–21:39)
**Retrieved:** 2026-11-29T23:53:54Z
**Implication for the spec:**
- System shape (Q-21): queues carry pointers, tables hold state, delivery is at-least-once, and scaling keys on input pressure. Our D1, D5 and D7 keep that shape.
- Internals are ours. "Close to 100% exactly once", with duplicates in "very specific scenarios", is the gap our position/version/id discipline closes for effects (D3). Exa's dedup store and commit protocol are **unknown**.
- Exa's 20 s routing cost is the E1 analogue of our object-store hops on the critical path (D6).
**Outline delta:** CONFIRMS HD-2 and `14_B3` D12 (at-least-once + idempotent effects); EXTENDS `04_A4` row 49 with the DLQ and batch-size details used in D5.

### F2 — Database change streams write the change record in the writing transaction, order per partition, deliver once per partition, and bound retention

**Claim:**
- **Spanner change streams.** "The data change write and the data change record are written within the same transaction." A record carries the commit timestamp, the transaction ID and a record sequence number. Retention is one to thirty days (default seven). Within a partition, records come in commit-timestamp order and each exactly once; across partitions, order is not guaranteed. Partitions split and merge. Child-partition records announce new partitions, and heartbeat records show forward progress when there have been no recent writes. To keep per-key order, records from child partitions are processed only after all records from their parent partitions.
- **DynamoDB Streams.** "Each stream record appears exactly once in the stream." Per item, records "appear in the same sequence as the actual modifications". Records are removed "after 24 hours". Shards split, and "an application must always process a parent shard before it processes a child shard".

**Status:** VERIFIED
**Evidence class:** E4 (official docs)
**Evidence:** https://cloud.google.com/spanner/docs/change-streams (§How Spanner writes and stores change streams; §Data retention); https://cloud.google.com/spanner/docs/change-streams/details (§Change stream partitions); https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Streams.html
**Retrieved:** 2026-11-29T23:53:54Z (Spanner overview, DynamoDB); 2026-11-29T23:55:06Z (Spanner details)
**Implication for the spec:**
- Two independent production systems agree on our feed shape: an in-transaction change record (D2), per-partition order with no cross-partition order (D4), heartbeats for progress without writes (D2), parent-before-child lineage on reshard (D2), and bounded retention with a resync beyond it (D8).
- Neither is our substrate. Our "transaction" is the shard group commit (`24_E1` D3).
**Outline delta:** CONFIRMS `14_B3` D9/D10 (ordered per key, retention-bounded, resync); EXTENDS them with heartbeats and partition lineage.

### F3 — The CDC outbox keys events by aggregate for partition order and carries a unique event id

**Claim:** Debezium's outbox event router captures "changes that occur in an outbox table". Its `id` column "contains the unique ID of the event", emitted as a header. Its `aggregateid` holds the event key, which the SMT uses as the key of the emitted message, to keep order correct within Kafka partitions. The pattern avoids inconsistency between a service's internal state and the state in events that other services consume.
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html (§Example outbox message; §Basic outbox table)
**Retrieved:** 2026-11-29T23:53:54Z
**Implication for the spec:** Every outbox relay outside the table substrate (job store, billing, registries) emits a stable event id for receiver dedup and routes by the entity key for per-key order (D11). It complements `14_B3` F3 (microservices.io outbox, the relay "might publish a message more than once").
**Outline delta:** EXTENDS `14_B3` D12(3) (the key and id rules for relays).

### F4 — MillWheel: exactly-once by journaling record ids with the state change, "strong productions", sequencer tokens against zombies, and low watermarks as a policy

**Claim:**
- **Exactly-once.** Every record gets a unique ID at production time, and duplicates are detected by writing that ID in the same atomic write as the state modification. A Bloom filter of known fingerprints is the fast path. Record IDs of past deliveries are garbage-collected once MillWheel can guarantee that all internal senders have finished retrying.
- **Strong productions.** "We checkpoint produced records before delivery in the same atomic write as state modification."
- **Zombies.** Each write carries "a sequencer token", which the backing store's mediator checks before the write commits; new workers invalidate any extant sequencers.
- **Watermarks.** Injectors seed low watermarks, and "computations should expect a small rate of late records". The application decides whether to discard a late record or incorporate it.
- **Latency.** "Median record delay is 3.6 milliseconds and 95th-percentile latency is 30 milliseconds", measured "with strong productions and exactly-once disabled".

**Status:** VERIFIED
**Evidence class:** E4 (peer-reviewed, VLDB 2013)
**Evidence:** Akidau et al., "MillWheel: Fault-Tolerant Stream Processing at Internet Scale", https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/41378.pdf (§4.5, §6.1.1, §6.1.2, §6.2, §7)
**Retrieved:** 2026-11-29T23:55:06Z
**Implication for the spec:**
- "Id in the same atomic write as the state change" is exactly our positional checkpoint (cursor committed with the effect, D3) and E2's slot dedup.
- Sequencer tokens are our consumer-epoch fencing on cursor stores (D3; INV-12).
- The latency figure was measured with exactly-once *off*. The fault-tolerance machinery costs latency, so our minutes-level budget must not be spent on per-record guarantees (D6).
**Outline delta:** CONFIRMS `14_B3` D12 (fencing, idempotent effects); EXTENDS INV-16 (cursor-with-effect atomicity).

### F5 — Photon: an id registry gives at-most-once joins over at-least-once dispatch, but only inside an N-day horizon

**Claim:** Photon's IdRegistry keeps the set of event ids joined in the last N days. N trades the cost of storage against the cost of dropping events delayed by more than N days; events delayed beyond N days are always discarded, because duplicates among them cannot be detected. A worker must insert the event id into the IdRegistry before it writes the joined event to output. The dispatcher retries for at-least-once delivery with minimal losses. The IdRegistry runs on Paxos with server-side batching, because "a Paxos commit can take up to 100 milliseconds". Photon guarantees at-most-once semantics at every point in time and exactly-once eventually, with a target of joining 99.9999% of events within seconds and 100% within hours.
**Status:** VERIFIED
**Evidence class:** E4 (peer-reviewed, SIGMOD 2013)
**Evidence:** Ananthanarayanan et al., "Photon: Fault-tolerant and Scalable Joining of Continuous Data Streams", https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/41318.pdf (§1, §2, §2.2.1, §2.3, §3)
**Retrieved:** 2026-11-29T23:55:06Z
**Implication for the spec:**
- An id-set dedup has a horizon, and its correctness ends there. Any id registry we keep must have a retention ≥ the replay horizon of every source feeding it (INV-E4-b, D3).
- Where a per-key logical version exists, prefer it: version comparison has no horizon (D3).
**Outline delta:** EXTENDS `14_B3` F5 (tombstone retention) to dedup state; NEW INV-E4-b.

### F6 — DBLog: full-state capture interleaved with the change log by watermarks, without locks and without stalling the log

**Claim:** A transaction log has limited retention and need not hold the full history, so the full state of the database must be captured as well. DBLog uses "a watermark based approach" to interleave log events with rows selected directly from tables. Log processing keeps progressing while selects run; selects run in chunks that can be paused and resumed, and take no locks. Each chunk is bracketed by a low and a high watermark written to the log. Log keys seen between them are removed from the chunk, so an older value from a chunk can never override newer state from the log. The authors contrast it with Debezium's lock-based consistent snapshot and Maxwell's pause, which is "prone to time-travel".
**Status:** VERIFIED
**Evidence class:** E4 (paper, arXiv 2010.12597; in production at Netflix per the authors)
**Evidence:** https://arxiv.org/abs/2010.12597 (abstract); https://ar5iv.labs.arxiv.org/html/2010.12597 (§1, §2, §3.2, Algorithm 1, Figures 3–4)
**Retrieved:** 2026-11-29T23:53:54Z (abstract); 2026-11-29T23:55:06Z (full text)
**Implication for the spec:**
- Our tables have consistent snapshots at a cut, so a resync can read a snapshot at cut c and then tail from c (D8). With version-monotone apply, any interleaving converges.
- DBLog's algorithm is the compared option for **non-table sources** whose logs are short and which lack cheap snapshots: KV stores, control databases, the job store (D8, D11).
**Outline delta:** EXTENDS `14_B3` D9's `RESYNC_REQUIRED` with a concrete bootstrap protocol.

### F7 — Backpressure as credit, as demand, and as measured time: Flink and Reactive Streams

**Claim:**
- **Flink credit-based flow control.** Receivers announce available buffers to the sender as credits ("1 buffer = 1 credit"), and the sender reports its current backlog size. A receiver that cannot keep up eventually reaches 0 credits, which puts "backpressure on this logical channel only". Less data is buffered between sender and receiver, so backpressure appears earlier, which the authors call desired.
- **Flink metrics.** Each subtask exposes `backPressuredTimeMsPerSecond`, `idleTimeMsPerSecond` and `busyTimeMsPerSecond`, adding up to ≈ 1,000 ms. Status is OK at ≤ 10% back-pressured, LOW at ≤ 50%, HIGH above. Backpressure "is propagated in the opposite direction, up the stream".
- **Reactive Streams.** It standardises "asynchronous stream processing with non-blocking backpressure", so that "the receiving side is not forced to buffer arbitrary amounts of data". A Subscriber "MUST signal demand via `Subscription.request(long n)`".

**Status:** VERIFIED
**Evidence class:** E4 (project engineering post 2019-06-05; official docs; specification)
**Evidence:** https://flink.apache.org/2019/06/05/a-deep-dive-into-flinks-network-stack/ (§Credit-based Flow Control; §Inflicting Backpressure (2)); https://nightlies.apache.org/flink/flink-docs-stable/docs/ops/monitoring/back_pressure/; https://raw.githubusercontent.com/reactive-streams/reactive-streams-jvm/master/README.md (§Goals; rules 1.1, 2.1)
**Retrieved:** 2026-11-29T23:53:54Z (Flink post, Reactive Streams); 2026-11-29T23:55:06Z (Flink docs)
**Implication for the spec:**
- Credit and demand are right *inside* an execution engine (E3's choice). Between planes they would propagate a GPU hiccup to the crawler within seconds, and their buffers are not durable (D7 "Why not (a)").
- The busy/back-pressured/idle triple is a cheap, comparable utilisation signal. It goes into the pressure record next to queue age (CT-E4-5).
**Outline delta:** none (compared alternative; metric shape adopted).

### F8 — Queue-depth autoscaling counts messages, including in-flight ones

**Claim:** KEDA's SQS scaler takes a `queueLength` target: if one pod handles 10 messages, the target is 10, and 30 messages in the queue scale it to 3 pods. By default "actual messages" is `ApproximateNumberOfMessages + ApproximateNumberOfMessagesNotVisible`, "since NotVisible in SQS terms means the message is still in-flight/processing".
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs, v2.16)
**Evidence:** https://keda.sh/docs/2.16/scalers/aws-sqs/
**Retrieved:** 2026-11-29T23:53:54Z
**Implication for the spec:** Exa's disclosed scaling signal (F1) is a message count. Our descriptors vary in cost by roughly 10× (a PDF-heavy batch against an HTML batch), so we scale on **backlog work-seconds and first-attempt age**, not count (D5).
**Outline delta:** none (compared mechanism).

### F9 — Queue backlogs are bimodal: measure age, isolate workloads, prefer fresh data, sideline old traffic, throttle producers in proportion to backlog

**Claim:** A queue-based system has "bimodal behavior": when a failure or load pattern pushes the arrival rate above the processing rate, it quickly flips into a much worse operating mode, and recovery can need double the system's capacity for another hour. Amazon measures the age of messages and splits out `AgeOfFirstAttempt` so retries do not pollute the metric. Real-time systems "prefer LIFO-ish behavior", wanting fresh data processed immediately. Techniques: separate queues per workload and shuffle-sharding; sidelining old traffic to a separate queue, which worked only once the live queue had caught up; dropping old messages that arrived before the latest anti-entropy sweep; scaling an inbound throttle limit inversely with backlog size; DLQs, alarmed on any message; and heartbeating long-running messages against parallel redelivery. Little's law ties concurrency to latency.
**Status:** VERIFIED
**Evidence class:** E4 (engineering write-up, AWS Builders' Library)
**Evidence:** https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/
**Retrieved:** 2026-11-29T23:53:54Z
**Implication for the spec:** Age, not depth, is the pressure signal. The ladder throttles admission in proportion to backlog. Old first-attempt work is sidelined so new arrivals keep normal latency. TTL-drop is allowed **only** for messages an anti-entropy sweep covers, which in our design means doorbells and demand aggregates (D5, D7).
**Outline delta:** CONFIRMS A6-043 (extraction-backlog backpressure); EXTENDS `26_E3` D10 (age-based pressure) to every stage.

### F10 — Standard queues deliver at least once and out of order; DLQs need longer retention and break strict order

**Claim:** SQS standard queues "ensure at-least-once message delivery", but may deliver more than one copy of a message and occasionally out of order. A redrive policy sets `maxReceiveCount`. SQS advises against a dead-letter queue on a FIFO queue when the exact order of messages must be kept, and to give a dead-letter queue a longer retention period than its source queue.
**Status:** VERIFIED
**Evidence class:** E4 (official docs)
**Evidence:** https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html; https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html
**Retrieved:** 2026-11-29T23:53:54Z
**Implication for the spec:** Work queues may duplicate and reorder (D5). Per-key order therefore never rests on queue order (D4). A quarantine queue outlives its source, and redrive goes through the planner, not raw re-enqueue, so ordering is restored by versions (D5).
**Outline delta:** CONFIRMS `14_B3` D12(1).

**Read from earlier notes** (cited, not re-fetched): Kafka's at-least-once default, transactional offsets and the outbox relay's duplicates (`14_B3` F3); Percolator's observers, at most one commit per change and message collapsing (`14_B3` F4); tombstone expiry (`14_B3` F5); watermarks are not completeness (`14_B3` F8); fencing tokens at the storage side (`14_B3` F11); Spark's logged offset ranges with idempotent sinks (`25_E2` F6); Flink 2PC sinks (`25_E2` F7); Delta CDF and Iceberg incremental reads are row-shaped and retention-bounded (`25_E2` F9); Lance and object-store commit semantics (`24_E1` F1, F4); Exa's freshness lanes and the absence of a disclosed fresh index (`01_A7` F18, F19).

---

## 2. Interfaces (CT ids produced and consumed)

| Contract | Direction | Semantics owned here |
|---|---|---|
| **CT-E4-1 Commit announcement (doorbell)** (new) | **produced** by every shard committer (E1 obs/docs, KE tables, registries) → every positional consumer | `{table, shard, partition_epoch, v_prev, v_now, op_id, committer_epoch, op_summary, lane_mix, t_commit}`. A hint, published after the commit. May be lost, duplicated or reordered. A gap (`v_prev` ≠ the consumer's position) means "read the version log". The authority is the version history (INV-E4-a) |
| **CT-E4-2 Keyed feed log** (new; realises CT-068 FC-1 and the CT-B3-09 shape) | **produced** by the committer that owns the key's shard → feed consumers (F2 for FC-1; D3, C1, F5 feeds reuse it) | Per-partition, append-only feed fragments written **in the producing commit**. Records `{partition, seq (contiguous), v, key, key_version, op, payload pointers}`. Partition manifest with `emitted_through_v` (the heartbeat) and lineage on reshard. Retention class per feed; tombstones kept ≥ feed retention |
| **CT-E4-3 Cursor and checkpoint** (refines CT-073 / CT-B3-09) | **produced** → every consumer; external form → Agent Monitors `/changes` (C2) | Internal: a cursor-store row per `(consumer, partition)`, CAS on `consumer_epoch`. External token `{feed, partition, lineage_epoch, seq, filter_hash, region, issued_at, fmt, mac}`: opaque, parameter-bound, region-bound (INV-10, INV-14). Past retention: `RESYNC_REQUIRED` with a snapshot handle |
| **CT-E4-4 Work-queue contract** (new; the transport for CT-E2-2) | **produced** → E2 planner (enqueue), E3 workers (lease) | Queues per (stage group × priority class). Leased delivery with heartbeats; `attempt_id` per lease; at-least-once; a quarantine (DLQ) after `max_attempts`; first-attempt age and backlog work-seconds exported. Pointers only (HD-2) |
| **CT-E4-5 Pressure register** (new; composes CT-E3-7) | **produced** → C2 budgets and C4 permits (admission), E2 planner (token buckets), E3 scheduler, G5, K2 | Per (stage, class, region) every ≤ 10 s: `{first_attempt_age_p50/p99, backlog_work_s, util{busy, backpressured, idle}, level ∈ GREEN·AMBER·RED·BLACK, since, budget_s}`. One reaction ladder (D7) |
| **CT-E4-6 Outbox relay** (new) | **produced** for stores outside the table substrate: job store (I4), usage store (J1), release registry (G5), removal service (K3), KE commit log (F5) | State + outbox row in the store's own transaction. A fenced relay per store shard tails the outbox in commit order, publishes with a stable event id and per-key routing, and advances its position only after the downstream acknowledgement |
| **CT-E4-7 Replication stream** (new; the "replicated feed" of `13_B2` D8) | **produced** home → each read region; consumed by G5 (index transport, either option), E1 (content heads and packs), H5 | Per shard and in version order: objects first, then version metadata. A per-region **replicated cut** register advances when every shard reaches the cut. Region and tenant scoping by residency policy (INV-10) |
| **CT-E4-8 Broadcast table** (new) | **produced** for small control tables: deny set (CT-071), key index (J1), model registry (CT-E3-1), routing policy (CT-062), column registry (CT-E2-1) | Epoch-numbered snapshots + a delta log. Subscribers apply in epoch order and acknowledge their epoch. Staleness policy per table: **fail-closed** (deny set at `D_max`) or **fail-static** (registries) |
| **CT-E4-9 Propagation stamps** (new) | **produced** by each hop → K2 (L1c, L1i decomposition), "why is X not searchable?" | Per document version `{doc_key, obs_id, t_fetch, t_accept, t_dispatch, t_derive_cpu, t_derive_emb \| hold_expired, t_cut, t_rel_pub, t_act[region]}` |
| CT-074 (CT-B3-10) `ObservationCommitted` | consumed (E1 produces) | The obs version log is the outbox (`24_E1` D3). E4 adds the CT-C2-06 fields `crawl_class`, `sched_reason`, `lane_hint` to the commit's per-row metadata, plus a per-commit `lane_mix` in the doorbell |
| CT-E2-2 work descriptor · CT-E2-5 derivation completion | consumed | E2 decides *what* and *when*. E4 carries descriptors (CT-E4-4) and turns completion ranges into G5's P1 input and FC-1 emission |
| CT-E1-2 cut · CT-E1-3 commit op · CT-E1-4 retention root | consumed | Feed fragments, resync snapshots and lagging cursors register roots. Every write goes through the shard committer (`24_E1` D3) |
| CT-E3-7 pool pressure | consumed into CT-E4-5 | GPU pool levels are one input of the register. E3's thresholds stand |
| CT-C2-06 `crawl_class`, `lane_hint` | consumed | Mapped to E2 priority classes at dispatch (D6) |
| CT-071 deny set · CT-066 manifest · CT-075 activation report | consumed / transported | The deny set rides CT-E4-8, never behind data. `ReleasePublished` rides CT-E4-6. Activation reports end L1i (CT-E4-9) |

**The edge register** (every edge E4 transports; consumer class from D3: **P** positional, **V** versioned, **R** id registry, **X** external):

| Edge | Transport | Class | Effect key | Position kept |
|---|---|---|---|---|
| obs → E2 planner (G-CPU) | doorbell + obs version log; descriptors on CT-E4-4 | P (planner) + slot dedup (`25_E2` D8) | `(work_id, generation)` slot; obs dedup key | per obs shard, in the planner's own table |
| obs → C1 outcome apply | version log | V (`g > applied_g`, REQ-C1-07) | `(url_key, g)` | per shard |
| obs → C2 change model | version log | V | `(url_key, g)` | per shard |
| obs → version index CT-017 | version log | V (upsert) | `(url_key, t_fetch)` | applied version recorded in the KV (`24_E1` D5) |
| obs → removal fast path (noindex header) | in-commit outbox record | V (removal service idempotent) | `(scope, basis, request id)` | per shard |
| obs (vendor, live-feed shards) → KE / live stores | version log | V (source sequence, A6-076) | vendor record key + position; live-store `(key, seq)` | per shard |
| docs → content-head advance | the append commit itself | CAS forward-only (W1) | `(url_key, head_epoch)` | — |
| docs → G-EMB | descriptors on CT-E4-4 | slot dedup | `(work_id, generation)` | — |
| docs → G5 P1 | CT-E2-5 completion ranges | P (cut vector) | release `op_id` | `V_{n−1}` → `V_n` |
| docs → FC-1 → F2 | CT-E4-2 feed fragments | V (`doc_gen`) + P (cursor in the KE commit) | `(doc_key, doc_gen)` | `(partition, seq)` |
| KE → FC-2 → entity-page renderer | CT-E4-2 (F5 produces) | V (head CAS on `rev`) | `(entity_id, rev, render_version)` | `(partition, seq)` |
| D3 `DupCluster`, C1 registry feeds | CT-E4-2 | V | cluster generation; `(url_key, field gen)` | `(partition, seq)` |
| release registry → replicas | CT-E4-6 relay + registry poll | V (forward-only activation) | `(replica, release n)` | — |
| removal service → enforcement points | CT-E4-8 | V (epoch) | epoch | acknowledged epoch |
| job store → SSE, webhooks | CT-E4-6 (`45_I4` §5.7) | X | event id `(job_id, seq)` | relay position |
| usage store → billing provider | CT-E4-6 (`50_J1` D8) | R at the provider | statement line id | relay position |
| home → read regions | CT-E4-7 | P | `(shard, version)` | replicated cut |
| read-region live fetch → home observation intake | queue | R (obs dedup key) | `(url_key, profile, g)` | — |
| serving → C2 demand (CT-018) | regional aggregates | commutative merge | `(window, region, key)` | — (lossy by design; anti-entropy by next window) |

---

## 3. Data model

```
CommitAnnouncement {                                   // CT-E4-1; ≈ 1 KB; ≈ 128/s at the design point
  table, shard, partition_epoch, v_prev, v_now, op_id, committer_epoch,
  op_summary { appended_rows, patched{column_id -> rows}, masked_rows, fragments[] , ops_digest },
  lane_mix   { fresh, refresh_t0, refresh_t1, refresh_t2, discovery, meta, repair, backfill, shadow },
  t_commit
}

FeedRecord {                                           // CT-E4-2; ≈ 160 B (upsert), ≈ 64 B (reobserve)
  feed, partition, seq,                                // seq is contiguous per partition: the position
  v,                                                   // producing table version
  key, key_version,                                    // FC-1: doc_key, doc_gen (D4)
  op ∈ { upsert | withdraw(basis) | reobserve | tombstone },
  ptrs { obs_id, digest, artifact keys{text, metadata, language, classes, mentions, claim_input} },
  t_fetch, t_pub, lane_hint
}

FeedPartitionManifest {                                // versioned with the producing shard
  feed, partition, lineage_epoch,
  fragments[ { seq_lo, seq_hi, v_lo, v_hi, ref } ],    // compacted hourly
  emitted_through_v,                                   // heartbeat: every commit of the shard advances it
  retention_until, root_id,                            // CT-E1-4 root; independent of table-version retention
  lineage { parent?, children[]?, closed_at_seq? }     // reshard: drain parent before children
}

CursorRow { consumer_id, partition, position, consumer_epoch, updated_at }      // CAS on (position, epoch)

WorkEnvelope {                                         // CT-E4-4 around a CT-E2-2 descriptor
  work_id, attempt_id, class, est_cost_s, t_first_enqueue, attempts,
  lease_until, sidelined: bool, quarantine_reason?
}

PressureRecord { stage, class, region, t, first_attempt_age_p50, first_attempt_age_p99,
                 backlog_work_s, util{busy, backpressured, idle}, level, since, budget_s }   // CT-E4-5

Stamps { doc_key, obs_id, t_fetch, t_accept, t_dispatch, t_derive_cpu,
         t_derive_emb | hold_expired, t_cut, t_rel_pub, t_act[region] }        // CT-E4-9; ≈ 32 B delta-coded

ReplicationPosition { region, table, shard, v_replicated };  ReplicatedCut { region, cut_id, shard_versions[] }

BroadcastTable { table_id, epoch, snapshot_ref, deltas[epoch], policy ∈ {fail_closed, fail_static}, max_staleness }
```

**The three positions and what each may order:**

| Position | Unit | Orders | Never orders |
|---|---|---|---|
| table version `v` | one shard commit | everything committed in that shard | other shards |
| feed `seq` | one record in a partition | records of that partition (= that shard) | other partitions |
| key version (`doc_gen`, `g`, `rev`, KE `ts`, epoch) | one key | that key's states, in any transport | other keys |

A multi-shard consistent view is a **cut** (CT-E1-2), the vector of per-shard positions. Nothing else orders across shards (INV-7: logical clocks order; wall clocks never do).

**The propagation path** (home region; the read-region hop is D9):

```
 C4 fetch ─spool─▶ E1 pack PUT ─▶ obs shard committer (≈1 s group commit; commit = outbox) ─┬─ doorbell CT-E4-1 (hint)
   ▲ admission (C2 budgets, C4 permits)                                                     ▼
   └──── CT-E4-5 pressure register ◀── first-attempt age per (stage, class)        obs version log (authority, 24 h)
                                                                                            │ positional cursors
   ┌───────────────┬───────────────┬────────────────┬───────────────────┬──────────────────┤
   ▼               ▼               ▼                ▼                   ▼                  ▼
 E2 planner    C1 outcomes     C2 Δ̂ model     CT-017 index      K3 noindex path    F2/F5 vendor + live intake
   │ CT-E2-2 descriptors on per-(stage, class) queues (CT-E4-4; fresh first, capped)
   ▼
 G-CPU ─candidate─▶ docs shard committer ── append + FC-1 fragment, one commit ──▶ docs version log
                       │ content head advance (L1c ends)                                │
                       ▼                                                                ├─▶ FC-1 (7 d) ─▶ F2 (KE stack)
                 G-EMB (write pool, E3) ─patch─▶ docs committer                         ├─▶ G5 P1 cut (hold ≤ H) ─▶ P2–P5 ─▶ registry
                                                                                        │      └─ ReleasePublished (CT-E4-6) ─▶ replicas P6 (t_act)
                                                                                        └─▶ replication stream CT-E4-7 ─▶ read regions
```

---

## 4. Decisions

### D1 — The change log is each shard's committed version history; notifications are doorbells

**Decision:**
- **Authority.** Each table shard's version history, with its per-commit op summary, is the change log (`24_E1` D3: "the version log is the outbox"). A consumer's durable state is its position `(table, shard, v_applied)`.
- **Doorbells.** After each commit the committer publishes a CT-E4-1 announcement `(v_prev, v_now, op summary, lane mix)`. A consumer that receives one with `v_prev = v_applied` reads that range. Otherwise it lists versions in `(v_applied, head]` and reads them in order.
- **Backstop.** Every consumer also polls the catalog every `feed_poll_s` = 5 s (PROPOSED). A crash between commit and doorbell, or a broker outage, costs at most 5 s.
- **Collapsing.** A consumer may read several versions as one range (Percolator's message collapsing, `14_B3` F4). Its effects must be the same as applying them one by one, which the consumer classes of D3 guarantee.

**Numbers.** ≈ 128 doorbells/s plus KE commits; ≈ 12 consumer groups × 128 shards polling every 5 s ≈ 310 catalog list calls/s. Both are negligible next to the ≈ 3.1 GB/s of payload ingest, which never moves through the fabric.

**Options considered:**
- (a) a broker log as the source of truth (Kappa);
- (b) WAL-based CDC from a transactional database (Debezium, DBLog);
- (c) a row-level change data file for every table (Delta CDF, `25_E2` F9);
- (d) **the version history as the log, doorbells as hints, materialised keyed feeds only where keying or retention differ (D2) (chosen)**.

**Why not the others:**
- (a) HD-2 rejected it. A log cannot serve historical point reads (`24_E1` D3), and it is a second copy of the truth that must be kept consistent with the table.
- (b) Our truth is a versioned table, not an OLTP store, so there is no WAL to tail. DBLog stays the method for non-table sources (D8, D11).
- (c) A 10¹¹-row column backfill would appear as 10¹¹ row updates (`25_E2` F9). CDF also follows table retention, which is 24 h here.

**Invariant:** INV-3 (consumers read only committed versions), **INV-E4-a** (any consumer reaches the same state from the version history alone), INV-16.
**Failure mode:** **the doorbell broker is down for an hour.** *Effect:* each consumer falls back to polling, so latency rises by ≤ 5 s. Nothing is lost, and no consumer diverges. *Detection:* the doorbell-to-commit gap and poll-hit rate (K2).
**Evidence class:** E5 on E4 (F2, F9; `14_B3` F4; `25_E2` F6, F9); E1 lens (F1)
**Outline delta:** CONFIRMS HD-2 and A6-051 ("queue ≠ replay authority"); REFINES `24_E1` D3 (the doorbell contract).

### D2 — Keyed change feeds are written inside the producing commit, with their own retention, heartbeats and partition lineage

**Decision:**
- **In-commit outbox.** A feed record is written by the committer that owns the key's shard, **in the same group commit** as the state change it announces. For FC-1 that is the docs shard committer. The FC-1 column set (text, metadata, language, classes, mentions, claim input) is G-CPU output, so the record lands in the G-CPU append commit that makes the set complete with at least one changed key (`25_E2` D9, D13). Withdrawals are written in the commit that masks or tombstones the row.
- **Partitions = producing shards.** One partition per docs shard. A `doc_key` lives in one shard (`24_E1` D6(5)), so per-key order follows from per-partition order.
- **Fragments.** Each commit appends one immutable fragment per partition, ≈ 1 per second. Hourly compaction merges them, so the 5.5×10⁶ fragments/day become ≈ 1,536 files/day. The seq index stays exact.
- **Heartbeat.** Every commit of the shard advances `emitted_through_v`, even when it emits no record. A consumer can therefore assert "FC-1 is complete through cut c" exactly, which no event-time watermark can (`14_B3` F8).
- **Retention.** Fragments are registered as CT-E1-4 roots for the feed's retention class. FC-1 keeps 7 days (`14_B3` D9), independent of the 24 h table-version retention. Withdrawals and tombstones are kept at least as long (`14_B3` F5).
- **Reshard lineage.** When a shard splits or merges, the parent partition writes a lineage record at its closing seq and the children start at seq 0 under a new `lineage_epoch`. Consumers drain a parent before reading its children (F2).
- **Ops.** `upsert`, `withdraw(basis)`, `tombstone`. **Proposed extension:** `reobserve {doc_key, obs_id, doc_gen, t_fetch, dedup_of}` for pointer observations of known documents. It lets F2 refresh evidence recency without re-extraction, at ≤ 17,847/s × 64 B. F1 and F2 may ignore it. This reconciles F2's sizing basis (88,459 records/s, `30_F2` N1) with E2's emission rule (≤ 70,602 upserts/s).
- **Reuse.** CT-D3-02 (`DupCluster`), CT-C1-02 (registry) and F5's KE change feed use the same shape, each produced by its own committer.

**Options considered:**
- (a) a separate feed table written after the docs commit;
- (b) a virtual feed that every consumer derives from the docs version log and CT-E2-5;
- (c) a broker topic with 7-day retention, filled by a post-commit relay;
- (d) **in-commit feed fragments (chosen)**.

**Why not the others:**
- (a) The formats give no cross-table atomicity (`24_E1` D3), so (a) needs its own outbox and relay. That is the dual-write problem DBLog's authors list first (F6).
- (b) It is bounded by the 24 h version retention, and every consumer would re-implement FC-1's early-cutoff emission rule. They would diverge.
- (c) It is viable, and X3 may add a mirror of the fragments into a broker for push consumers. As the primary, though, it is a second copy whose relay has its own exactly-once problem.

**Invariant:** INV-13, INV-16, INV-4 (in-band withdrawals; the deny set still rules reads), INV-14 (positions are stable and bound).
**Failure mode:** **a slow consumer's position falls behind retention.** *Effect:* the producer answers `RESYNC_REQUIRED` with a snapshot handle, and the consumer resyncs (D8). A silent resume, which could skip withdrawals, is impossible because positions are contiguous.
**Evidence class:** E5 on E4 (F2, F3; `14_B3` F5, F8; `24_E1` D3)
**Outline delta:** REALISES `14_B3` D9 (FC-1 transport) and D10 (change-feed cursors); EXTENDS FC-1 with heartbeats, lineage and the optional `reobserve` op.

### D3 — Exactly-once effects: position, then version, then id, then external; cursors fenced and committed with effects

**Decision.** Every edge declares one consumer class (the edge register in §2), in this preference order:
1. **P, positional.** The source is an ordered partition with contiguous positions. The consumer stores its last applied position. If the sink is a table we own, **the position commits in the same commit as the effects** (MillWheel's id "in the same atomic write as the state modification", F4; Spark's offset ranges, `25_E2` F6). Dedup state is O(partitions).
2. **V, versioned.** The effect is a per-key upsert with a logical version named by the feed contract (`doc_gen`, `g`, `rev`, `ts`, epoch). Apply only if the version is greater than the sink's applied version for that key. Replays and reorders are no-ops, with no horizon. The applied version lives in the sink's own rows (for FC-1, the KE's source-keyed rows, `29_F1` D4). The position advances after the effects are durable.
3. **R, id registry.** Used only when the effect has neither an order nor a natural version (counters, appends, external ingestion). The effect id is checked and inserted before the effect, as Photon does (F5). The registry's retention must be ≥ the replay horizon of every source feeding it, plus the maximum redelivery delay (DLQ retention + redrive window) and a slack. An id older than the horizon is **refused and counted**, never applied blindly (INV-E4-b).
4. **X, external.** The receiver is outside our transaction scope (webhooks, billing provider). We use an outbox with a stable event id and at-least-once delivery, and the receiver deduplicates (`11_B1` D12; `50_J1` D8). Our delivery ledger records attempts for observability, never as dedup authority.

**Fencing.** A cursor-store write is a CAS on `(consumer, partition, expected position, consumer_epoch)`. A new consumer instance takes a higher epoch before it reads. A zombie can neither advance nor rewind a position (MillWheel's sequencers, F4; INV-12).

**Options considered:**
- (a) end-to-end transactions (Kafka transactions or 2PC sinks);
- (b) id-set dedup everywhere (Photon-style);
- (c) **the tiered rule (chosen)**.

**Why not the others:**
- (a) Our sinks share no coordinator (`14_B3` D12). A global one is the global transaction T8 rejects.
- (b) FC-1 alone would need a 0.7–1.4 TB id set over 7 days (§0), and correctness would end at its horizon. It would still need ordering to decide between an upsert and a withdrawal of the same key.

**Invariant:** INV-16 (refined: every effect names its class and key), INV-12, INV-13, **INV-E4-b**.
**Failure mode:** **a consumer crashes after its effects but before its position write.** *Effect:* on restart it re-reads the range. P sinks with in-commit positions see their own position and skip. V sinks compare versions and skip. R sinks find the ids. Net effect: none. *The dangerous case* is an R sink whose horizon is shorter than a replay. *Mitigation:* a config lint compares every R registry's retention with the declared horizons of its sources, and refuses to deploy a shorter one.
**Evidence class:** E5 on E4 (F4, F5; `14_B3` F3, F11; `25_E2` F6, F7)
**Outline delta:** REFINES `14_B3` D12 (a class per edge; the horizon rule); NEW INV-E4-b.

### D4 — Ordering: per shard by version, per partition by seq, per key by a logical version; nothing else

**Decision:**
- **Guarantees.** A shard is totally ordered by table version, and a feed partition by seq. A key is ordered by its logical version. There is **no order across shards or partitions**. A consumer that needs a multi-shard view reads at a cut (CT-E1-2). Arrival order, queue order and wall clocks never order anything (INV-7, INV-13; F10: standard queues reorder).
- **`doc_gen` by single writer.** The docs shard committer is the only writer of a `doc_key`'s current row. It assigns `doc_gen` = the count of current-row advances. That gives every document a monotone version without a global clock.
- **Apply-if-newer at the docs committer.** Observations of one document can arrive out of order: two URL keys of one document come from different obs shards, retries happen, and redrives re-enter. The committer advances the current row only for an observation newer under W1 (`t_fetch`, then `g`; `14_B3` D2, D7). An older observation creates no docs row version and no FC-1 record. It stays in history, where Snapshot finds it (INV-13: "late lower versions are stored but never visible").
- **Co-partitioning (recommendation to E1).** `doc_key` is the `url_key` of the canonical URL (`14_B3` D1). If `obs` and `docs` use the **same shard function of the key**, an observation of a canonical URL stays shard-local from obs commit to docs commit. Alias and `rel=canonical` observations, whose `doc_key` differs, are forwarded by `doc_key` to the owning docs shard's accumulator. Their share is unmeasured (≤ 20% assumed). Correctness does not depend on the share; only cross-shard traffic does.
- **Vendor and live feeds.** Order by the source's declared sequence; opaque cursors are positions, not revisions (A6-076; `30_F2` DI-101). Arrival order is a fallback only under a declared lateness policy. A late correction is a new version (A6-062), and a truncated snapshot never implies deletes (A6-061).

**Options considered:**
- (a) one global total order (a single log);
- (b) per-key order by arrival (FIFO queues, message groups);
- (c) **per-partition order plus per-key logical versions (chosen)**.

**Why not the others:**
- (a) One sequencer couples every shard's availability to one component, and nothing needs global order.
- (b) Arrival order breaks under retries, DLQ redrive ("don't use a dead-letter queue with a FIFO queue if you don't want to break the exact order", F10), reshards and region hops. FIFO groups also starve under backlog (F9: SQS FIFO polls only the most recent 20k messages).

**Invariant:** INV-13 (refined: each key's version is assigned by the single writer of its shard), INV-7, INV-11.
**Failure mode:** **a docs shard splits from 64 to 128 under load.** *Effect without lineage:* a consumer reads a child before the parent's tail and applies `doc_gen` 7 before 6. With V-class apply that is still safe, since 6 is then ignored as older. With P-class consumers it is a skipped range. *Mitigation:* the lineage rule (D2). Children are read only after the parent's closing seq is applied, as in Spanner and DynamoDB (F2).
**Evidence class:** E5 on E4 (F2, F10; `14_B3` D2, D7)
**Outline delta:** REFINES INV-13 (the source of per-key versions); EXTENDS `24_E1` D5/D6 (the co-partitioning recommendation).

### D5 — Work transport: per-(stage, class) leased queues carrying descriptors, quarantine with planned redrive, scaling on age and work-seconds

**Decision:**
- **Queues.** One queue per (stage group, priority class): G-CPU and G-EMB each have `fresh`, `refresh`, `discovery`, `repair`, `backfill` and `shadow` (E2 tags them, `25_E2` D7; E3 schedules GPU classes, `26_E3` D6). Separate queues give per-class age and isolation that one shared queue cannot (F9).
- **Delivery.** At-least-once, with a lease (visibility timeout) of `lease_s` and heartbeats every ≤ `lease_s`/3 for long items (F9). Each lease gets a fresh `attempt_id`, while `work_id` stays logical (`25_E2` D7). A duplicate execution is resolved at the commit authority's slot (`25_E2` D8). The queue holds pointers only (HD-2).
- **Dequeue policy.** Strict priority for `fresh`, up to its cap (D6). Then weighted fair share among `refresh`, `discovery` and `repair` (PROPOSED 60/30/10). `backfill` and `shadow` run only on capacity left over, through E2's token buckets.
- **Sidelining.** A first-attempt item older than `sideline_age_s` = 600 s (PROPOSED) moves to its class's backlog sub-queue. The sub-queue drains only when the live queue is empty, so arrivals after a stall keep their normal latency (F9's "LIFO-ish" preference, without losing FIFO inside the backlog).
- **Quarantine.** After `max_attempts` (5, `25_E2` REQ-E2-07), the descriptor goes to a quarantine queue (the DLQ) with its reason, and its rows become `FAILED_TERMINAL`, so the fragment can seal. Quarantine retention ≥ source retention (F10). **Redrive goes through the planner**, after a fix ships as a new definition or by an explicit, logged operator action. It never re-enqueues the old attempt raw, so ordering is restored by versions, not by the queue. Any quarantine arrival above the per-slice baseline alarms (F9).
- **Scaling signal.** Backlog **work-seconds** (Σ estimated cost of queued descriptors ÷ per-worker throughput) plus **first-attempt age**. Not message count (F8), because descriptor cost varies ≈ 10×. Retry age is a separate metric (F9's `AgeOfFirstAttempt`).
- **Sizes.** A G-CPU descriptor is one obs shard-commit, ≈ 1,100 rows (64/s in total). A G-EMB descriptor is pack-aligned, ≈ 1,000–5,000 docs (≈ 15/s). The fabric carries well under 10³ messages/s.

**Options considered:**
- (a) broker partitions with consumer offsets (the Kafka consumer-group model) for work;
- (b) **leased queues per (stage, class) (chosen)**;
- (c) in-memory credit-based channels inside one dataflow engine (Flink, Ray, F7);
- (d) no queues: pull work from table summaries only.

**Why not the others:**
- (a) Positional delivery is right for feeds (D2) and wrong for work. A poison item blocks its partition (head-of-line), and skipping it needs bookkeeping outside the log.
- (c) E3's engine may use credits internally. Between stages, though, the buffer must be the durable table. A credit channel loses in-flight work on failure and couples the stages' failure domains.
- (d) The state-driven planner pass is the backstop for lost work (`25_E2` D7), but alone it misses the 20 s queue allocation.

**Invariant:** INV-16, INV-12 (stale attempts store but never bind), INV-3, INV-6 (backfill classes run under budget owners).
**Failure mode:** **leases expire while workers are still running** (a GC pause, a slow PDF). *Effect:* parallel duplicates, then cascading brownouts as each copy also overruns (F9). *Mitigation:* heartbeats; a lease extension bounded by the descriptor's cost estimate; slot dedup at the authority; and an alarm on the duplicate-execution ratio (`25_E2` REQ-E2-25).
**Evidence class:** E5 on E4 (F8, F9, F10); E1 lens (F1: SQS, KEDA, DLQ redrive, 1,000–5,000-row batches)
**Outline delta:** REALISES CT-E2-2 transport; CONFIRMS A6-065.

### D6 — The minutes-level path: the hop budget, hold-then-degrade for optional views, and the fresh class end to end

**Decision 1 — the hop budget** (home region; p50 and steady-state p99 per hop, E5; percentiles do not add, so the column sums are allocations and upper bounds, not guarantees, A6-006):

| Hop | Clock start → end | Mechanism | p50 | p99 steady | B2 line (reconciled) |
|---|---|---|---|---|---|
| H1 fetch → accepted | `t_fetch` → `t_accept` | C4 spool → pack fill (≤ 10 s) + PUT + group commit (`24_E1` D3) | 8 s | 15 s | `bud_l1_queue` 20 s |
| H2 accepted → dispatched | `t_accept` → `t_dispatch` | doorbell (≤ 5 s poll) → planner → per-class queue | 2 s | 10 s | `bud_l1_queue` |
| H3 G-CPU + append | `t_dispatch` → `t_derive_cpu` (= `t_head`, **L1c ends**) | batch of ≈ 1,100 rows; ≤ 2 s group commit | 5 s | 30 s | `bud_l1_parse` 30 s |
| H4 G-EMB | `t_derive_cpu` → `t_derive_emb` | pack-aligned window (15 s; fresh 5 s) + GPU + patch commit | 20 s | 60 s, cut at H = 90 s | `bud_l1_embed` 60 s |
| H5 completion → cut | → `t_cut` | CT-E2-5 range → P1 at the next Δ boundary (Δ/2 mean) | 30 s | 60 s | `bud_l1_commit` 30 s |
| H6 build → publish | `t_cut` → `t_rel_pub` | P2–P5 (`14_B3` D6) | 30 s | 60 s | `bud_l1_publish` 60 s |
| H7 activation | `t_rel_pub` → `t_act` | prefetch, verify, flip per replica | 20 s | 60 s | **`bud_l1_activate` 30 s (new)** |
| **L1i** | `t_fetch` → `t_act` | | **≈ 115 s** | **≈ 5–6 min** | 300 s = 230 allocated + 70 reserve |
| **L1c** | `t_fetch` → `t_head` | H1–H3 | ≈ 15 s | ≈ 55 s | target 120 s / 600 s |

- **Reconciliation.** `24_E1` D3 fits the observation commit inside `bud_l1_commit`, and `25_E2` D9 maps `bud_l1_commit` to the G-EMB commit. The same 30 s was spent twice. Here the observation commit belongs to `bud_l1_queue` ("drop + queue to processing"), `bud_l1_commit` covers G-EMB commit + completion + P1 pickup, and activation, which B2 did not allocate, gets 30 s from the 100 s slack (CF-E4-1).
- **What dominates.** Δ/2 + build + activation ≈ 80 s of the 115 s. The pipeline proper (H1–H4) is ≈ 35 s, comparable to Exa's disclosed ≈ 20 s of S3 routing (F1). **The lever on p50 is Δ (G5), not the pipeline.**
- **What the p99 is for.** Steady-state p99 is ≈ 5–6 min. The remaining ≈ 24 min of the 30 min target is a **disturbance budget**, spent by stalls, backlogs and retries. Hence the retry policy for L1i-critical classes: backoff 10 s, 30 s, 2 min, 5 min, then terminal, ≈ 8 min in all (inside the budget). D7 sizes the stall tolerance.

**Decision 2 — hold-then-degrade for optional views** (refines `14_B3` D6 for OQ-B3-07; G5 implements):
- P1 admits version `o` of `d` when every *required* view is complete **and** either every optional view is complete or `H = hold_window_s` = 90 s (PROPOSED, ≈ steady G-EMB p99) has elapsed since `t_derive_cpu`.
- Past H, the version enters without the optional view, and that view drops the old version (deletion bitmap), as B3 D6 already specifies. The stamp records `hold_expired`.
- **Effect.** In steady state almost every version enters with its vector, so there is no recall dip. Under a GPU backlog, L1i is bounded by +H, and only vector-view freshness degrades. GPU pressure is therefore not on the L1i critical path, which is why `26_E3` D10's GPU-triggered ladder can react more slowly (5 min) than the CPU stages (2 min, D7).
- Per tier, G5 may still declare the vector view required (B3's escape hatch).

**Decision 3 — the fresh class end to end** (the pipeline half of C2's fresh lane; `16_C2` D7 owns the acquisition half, G5's Δ the index half):
- `lane_hint = fresh` (CT-C2-06) maps to E2's `fresh` class at dispatch.
- It gets strict dequeue priority at every L1i-critical stage (H2, H3, H5's P1 inclusion), and a 5 s flush deadline on the G-EMB batch that contains it.
- **Bounded.** Fresh work takes at most `fresh_stage_cap` = 10% of a stage's capacity, twice C2's 5% acquisition reserve (`16_C2` N6). Excess is demoted to `refresh` and counted. So a misclassified flood cannot starve the other classes, and fresh work is never starved itself.
- **Honest effect.** In steady state fresh saves ≈ 10 s (≈ 103 s against ≈ 115 s), because Δ dominates. Under pressure it keeps L1i[fresh] near 2 min while other classes wait. PROPOSED class targets: L1i[fresh] p50 ≤ 120 s and p99 ≤ 300 s, which with C2's LR1 gives signal → retrievable p50 ≈ 4 min.

**Options considered:**
- (a) the vector view required (always wait for the GPU);
- (b) the vector view optional with immediate entry (B3 D6's default);
- (c) **hold-then-degrade (chosen)**;
- (d) a separate fresh index and pipeline.

**Why not the others:**
- (a) couples L1i to the GPU backlog (`25_E2` D9's failure mode).
- (b) makes every update produce a recall dip in steady state. At 20,668 changed docs/s × 20–60 s of vector lag, 4–12×10⁵ documents are missing from the vector view at any moment, concentrated on the most-refreshed head (T0) pages that recency queries want.
- (d) is two code paths (HD-2), and Exa discloses no separate fresh index (`01_A7` F19).

**Invariant:** INV-11 (per-document agreement holds: the optional view lacks the doc rather than holding an older version), INV-3, INV-7 (every hop names its clocks), INV-17.
**Failure mode:** **H is set below steady G-EMB p99.** *Effect:* a steady trickle of lexical-only entries and vector-view dips. *Detection:* the `hold_expired` rate per tier (CT-E4-9). *Recovery:* raise H, or provision G-EMB. The alarm fires at > 1% of entries per hour in a tier.
**Evidence class:** E5 on worksheet rows; E4 (F4 latency vs guarantees; F9); E1 lens (F1: ≈ 3 min p50, ≈ 20 s routing)
**Outline delta:** REFINES `13_B2` `bud_l1_*` (reconciled; adds activation); REFINES `14_B3` D6 (hold-then-degrade, OQ-B3-07); EXTENDS `16_C2` D7 (the fresh lane's pipeline half).

### D7 — Backpressure between planes: durable buffering, an age-based pressure register, one admission ladder, never drop accepted work, never couple stacks

**Decision 1 — three kinds of edge:**
- **(I) Intra-stack, L1i-critical** (fetch → obs → G-CPU → docs → G5): the durable table is the buffer. Pressure flows upstream to *admission*.
- **(II) Cross-stack and cross-region** (FC-1, FC-2, FC-4, CT-B3-09 consumers, the replication stream): decoupled. Retention absorbs lag; scaling or RESYNC resolves it. **A consumer never throttles its producer** (INV-E4-d). The KE's lag never slows web indexing, and the reverse holds too.
- **(III) External effects** (webhooks, billing): per-destination queues with backoff and circuit breakers, owned by I4 and J1. Outbox depth absorbs the lag (`50_J1` FM-9).

**Decision 2 — the pressure register** (CT-E4-5). Every ≤ 10 s, per (stage, class, region), publish first-attempt age, backlog work-seconds and Flink-style busy/back-pressured/idle shares (F7). Levels against the stage's budget `b` (D6 table), with hysteresis (exit only after 2 min below 0.8× the threshold), matching `26_E3` D10's scheme:
- **GREEN** age ≤ b;
- **AMBER** age ≤ 2b, or backlog > 5 min of capacity;
- **RED** age > 2b, or backlog > 20 min of capacity;
- **BLACK** the oldest accepted item approaches a hard limit: > 50% of the 24 h version retention, or C4 spool > 90% (`18_C4` D13).

GPU pools publish their levels through CT-E3-7, and the register composes them.

**Decision 3 — one reaction ladder.** Each controller owns its reaction; the register only informs. The most severe L1i-critical input wins:

| Level (sustained) | E2 / E3 | C2 / C4 admission | Never touched |
|---|---|---|---|
| AMBER (≥ 1 min) | pause `shadow`; E3 reclaims lent GPUs for fresh classes; autoscale to backlog_work_s ÷ b | — | — |
| RED (≥ 2 min CPU/commit/publish; ≥ 5 min GPU, `26_E3` D10) | pause `backfill` and `repair`; sideline items older than 600 s; defer metadata-only touches | discovery explore/retest → 0; discovery_new × 0.5 per 5 min (multiplicative); then refresh_t2 × 0.5 | T0 refresh, fresh, hygiene, user fetch (HD-11), removal fast path |
| BLACK | as RED | stop discovery; refresh_t2 → 0; refresh_t1 × 0.5; C4 stops background permits at spool > 90% | as above |
| Recovery (GREEN ≥ 10 min) | resume in reverse order | +10% of nominal per 5 min (additive) | — |

- **AIMD, deliberately.** Decrease multiplicatively, increase additively. `26_E3` D10 proposes ±10% per 5 min in both directions. At RED that is too slow: removing half of discovery would take 25 min, longer than the ≈ 25 min stall the day's p99 can absorb (§0). This note proposes the asymmetry (CF-E4-4).
- **Drain cap.** While a backlog drains, the drain rate of a stage is capped by the spare capacity of its downstream stages (G-EMB pool, docs committer, G5 delta size), read from the register. That prevents the drain itself from creating the next backlog (F9: other systems "might not be prepared to handle a huge increase").
- **Never.** Drop an accepted observation (**INV-E4-c**). TTL-drop is allowed only for doorbells and demand aggregates, which anti-entropy covers (F9). Never throttle user-triggered fetch through background pressure (C6 has its own admission).

**Numbers** (§0): a stall of T drains in 3.33 T without shedding and 1.41 T with discovery shed. The day's L1i p99 tolerates ≈ 19 min of critical-path stall without shedding and ≈ 25 min with it. Shedding discovery delays L0 (discovery latency), not L1i, because new URLs enter the L1i population only when fetched.

**Options considered:**
- (a) bounded in-memory buffers that block across planes (credit or demand, F7);
- (b) unbounded queues and autoscaling only (KEDA-style, F8);
- (c) **durable buffering + age-based pressure + an admission ladder (chosen)**.

**Why not the others:**
- (a) Blocking propagates a GPU hiccup to the crawler in seconds. It wastes politeness-limited host slots (C3), and the buffers are not durable. Flink's own docs note credit-based control makes backpressure appear "earlier", which is right inside a job and wrong across planes with minutes of budget.
- (b) Autoscaling cannot exceed a fixed downstream resource: a per-shard committer, the GPU pool's reserved ceiling (`26_E3` D10 "Why not (d)"), G5's build. Past that, the backlog becomes "insurmountable" (F9). Message counts also ignore age.

**Invariant:** **INV-E4-c**, **INV-E4-d**, INV-6 (paused classes keep their budget owners), INV-8 (each pressure action is a logged control event; K2 shows which envelope paid, `16_C2` D6).
**Failure mode:** **oscillation**: pressure falls, admission surges, pressure rises again. *Mitigation:* hysteresis, the 10-minute GREEN dwell, additive increase, and a ≤ 2 level flips per hour alarm.
**Evidence class:** E5 on E4 (F7, F8, F9); E1 lens (F1: KEDA on input pressure; join-free state so one bad page "doesn't block the rest")
**Outline delta:** CONFIRMS A6-043, `18_C4` D13 and `26_E3` D10; EXTENDS them to one ladder across planes; NEW INV-E4-c, INV-E4-d.

### D8 — Replay, resync and bootstrap: four horizons, cursor roots, snapshot-plus-tail with version-monotone merge

**Decision:**
- **Replay horizons**, shortest first:
  1. doorbell redelivery (seconds);
  2. the table version log, 24 h. A lagging positional consumer may register its position as a CT-E1-4 root to extend this up to `cursor_root_cap_h` = 72 h (PROPOSED), paid in delayed GC of superseded fragments;
  3. feed fragments, 7 days for FC-1 (per-feed retention class);
  4. a snapshot at a retained cut, plus the tail.
- **`RESYNC_REQUIRED` protocol** (`14_B3` D9, D10; F2):
  1. The producer refuses a position older than retention, and returns `RESYNC_REQUIRED` with a snapshot handle: a cut id registered as a root for the resync's duration.
  2. The consumer reads the snapshot at the cut in key-range chunks. Progress is checkpointed per chunk, so the read can pause and resume.
  3. It tails the feed from the cut's positions, concurrently.
  4. Snapshot rows and tail records merge **version-monotonically** (V class), so they converge in any interleaving. That is the property DBLog builds with watermarks (F6). Our snapshot is consistent by construction, because a cut is a set of committed versions.
  5. The snapshot already excludes purged and tombstoned rows, and the consumer applies the current deny set (`14_B3` D9, D11).
- **Bootstrap** of a new consumer is a resync from the newest cut.
- **Non-table sources** (KV and feature stores, control databases, the job store): DBLog-style chunk selection bracketed by watermark records in their change log, so the live stream never pauses (F6).
- **Replays use current definitions and the current deny set.** Nondeterministic outputs are reused, not recomputed (`14_B3` D12(6); `25_E2` D11).
- **Sizing.** An FC-1 resync reads ≈ 1.75×10¹¹ rows × ≈ 160 B ≈ 28 TB of FC-1 projections, ≈ 23 min of I/O at 20 GB/s. F2's apply cost dominates, not transport.

**Options considered:**
- (a) unbounded feed retention, with compacted topics as the snapshot;
- (b) a stop-the-world snapshot with locks or a paused log;
- (c) **cut snapshot + tail with version-monotone merge (chosen)**.

**Why not the others:**
- (a) A compacted topic of 1.75×10¹¹ keys duplicates the table, and it still needs tombstone retention (`14_B3` F5).
- (b) Debezium's locking snapshot blocks writes, and Maxwell's pause is "prone to time-travel" (F6).

**Invariant:** INV-4 (no resurrection on replay or resync), INV-2, INV-14 (`RESYNC_REQUIRED` is explicit, never a silent resume), INV-E4-a.
**Failure mode:** **G5 is down for 30 h**, past the 24 h version retention. *Effect:* it cannot diff `(V_{n−1}, V_n]` from the version log. *Recovery:* resync by comparing the last release's doc→obs map with the docs cut, a full 10¹¹-row diff measured in hours. That is why G5's position is a root (horizon 2) and why G5's down-time alarm pages at 6 h.
**Evidence class:** E5 on E4 (F2, F6; `14_B3` F5)
**Outline delta:** REALISES `14_B3` D9/D10 `RESYNC_REQUIRED`; EXTENDS `24_E1` D9 (cursor roots).

### D9 — The cross-region replication stream: per-shard version order, objects before metadata, a replicated cut

**Decision:**
- **Order.** For each shard, versions are shipped to each read region in version order:
  1. copy every immutable object the version references (packs, column files, feed fragments where the region needs them);
  2. then apply the version's metadata to the region's replica catalog.

  That is the commit gap again (A6-052): a region never sees metadata whose objects are missing.
- **Replicated cut.** A region's replicated-cut register advances to cut c when every shard has reached c's version. Read-region consumers (G5's in-region build or segment activation, content heads, H5 hydration) consume **replicated cuts only**.
- **Agnostic to G5's choice** (Y2 §9.3 R2, G1 C2): rows-and-rebuild (`13_B2` D8) consumes replicated docs cuts and builds in-region. Segment replication adds G5's segments as referenced objects on the same stream.
- **Scope.** The stream carries the served-set content and index inputs (`24_E1` D11(1)). Tenant-private (C3) and region-pinned data follow the residency policy (INV-10). Raw payload history is not replicated at C0 (`24_E1` D11(3)).
- **Targets.** Lag p99 ≤ 60 s (PROPOSED). A read region's L1i is the home path plus replication lag plus its own build or activation. Mean bandwidth is 1.06 Gbit/s per read region (`repl_gbps`).
- **The deny set never waits behind data.** It travels on the broadcast class (D10).
- **The reverse direction.** Live fetches in a read region write back to the home region's observation intake (`14_B3` D14), deduplicated on `(url_key, profile, g)`: ≤ 1,090/s × 44 KB ≈ 48 MB/s if every live fetch were remote.

**Options considered:**
- (a) storage-level bucket replication (asynchronous, unordered across objects);
- (b) **ordered version shipping (chosen)**;
- (c) shipping only built segments.

**Why not the others:**
- (a) gives no cross-object order, so a region could see a manifest before its files.
- (c) is one of G5's options, layered on (b), not a substitute for it: content heads and KE inputs still need (b).

**Invariant:** INV-3 (a region reads only replicated cuts), INV-10, INV-12, INV-4 (the deny set is independent of data lag).
**Failure mode:** **the EU stream lags 30 min.** *Effect:* the EU serves its last activated release. Its L1i alarm fires and the token discloses the older release (`14_B3` D6). Removal still holds, because the deny set rides D10 and, past `D_max`, replicas fail closed.
**Evidence class:** E5 on E4 (`24_E1` F4 object semantics; F2 lineage pattern); E1 (CL-013, EU replication; mechanism **unknown**)
**Outline delta:** RESOLVES `13_B2` D8's "E4 and G5 define the replicated feed" (E4's half); CONSISTENT with both sides of Y2 §9.3 R2.

### D10 — Control-state broadcast: epoch snapshots plus deltas, a staleness policy per table

**Decision:**
- **Scope.** Small, read-hot, write-rare tables that every enforcement point needs locally: the deny set (CT-071; ≈ 125 MB as a filter, probed ≈ 10⁷ times/s per region, `14_B3` N8), the key index (`50_J1` §6.2), the model registry (CT-E3-1), the routing policy (CT-062) and the column registry (CT-E2-1).
- **Shape.** An epoch-numbered snapshot in the object store, plus a delta log announced on doorbells and polled every 1–5 s. A subscriber applies deltas in epoch order, loads a snapshot on boot or on any gap, and acknowledges its epoch. The acknowledgements are the RM1 protocol for the deny set (`14_B3` D11).
- **Staleness policy, per table:**
  - **fail-closed:** the deny set stops serving past `D_max` = 10 min;
  - **fail-static:** registries and routing keep the last good epoch and alarm.

**Options considered:**
- (a) each owner builds its own replication;
- (b) **one broadcast class (chosen)**;
- (c) a consensus store read on the hot path.

**Why not the others:**
- (a) gives five staleness semantics and five bugs.
- (c) puts a remote dependency on ≈ 10⁷ probes/s.

**Invariant:** INV-4 (fail closed), INV-12 (epochs forward only), INV-10 (region-scoped records).
**Failure mode:** **one region is partitioned from deltas.** *Effect:* its enforcement points cross `D_max` and fail closed. Availability is lost and removal holds (`14_B3` D11).
**Evidence class:** E5 (`14_B3` D11; `50_J1` §6.2)
**Outline delta:** GENERALISES `14_B3` D11's replication and J1's key feed into one transport class.

### D11 — Outbox relays for stores outside the table substrate

**Decision:**
- **Scope.** The job store (I4), the usage store (J1), the release registry (G5's `ReleasePublished`), the removal service (K3) and the KE commit log (F5's change feed).
- **Outbox.** Each store writes the state change and an outbox row in **its own transaction**.
- **Relay.** A relay per store shard tails the outbox in commit order under a fenced lease. It publishes each event with a stable id (F3's `id`) and routes it by entity key (F3's `aggregateid`, for per-key order), and advances its position only after the downstream acknowledgement.
- **GC.** Outbox rows are collected after the relay position passes them and their retention elapses.
- **Bootstrap** of a relay on a store with a WAL may use CDC; one without may use DBLog-style chunks (F6).
- I4's per-shard outbox tailers for job events and webhooks (`45_I4` §5.7) and J1's billing outbox (`50_J1` D8) are instances.

**Options considered:**
- (a) dual writes (state, then publish);
- (b) CDC from the store's WAL;
- (c) **outbox + fenced relay (chosen; (b) is an allowed implementation of the relay)**.

**Why not (a):** a crash between the two writes loses or invents an event. That is the failure that motivates both the outbox (`14_B3` F3) and DBLog (F6).
**Invariant:** INV-16, INV-12 (one relay per store shard by lease epoch), INV-13 (per-key routing).
**Failure mode:** **a relay dies after publishing and before its position write.** *Effect:* a duplicate event. *Mitigation:* the stable id; consumers are class X or V (D3).
**Evidence class:** E5 on E4 (F3, F6; `14_B3` F3)
**Outline delta:** CONFIRMS `14_B3` D12(3); NEW CT-E4-6.

### D12 — Propagation observability: per-version stamps, per-hop mergeable histograms, first-attempt age, canaries

**Decision:**
- **Stamps** (CT-E4-9). Every document version carries `t_fetch, t_accept, t_dispatch, t_derive_cpu, t_derive_emb | hold_expired, t_cut, t_rel_pub, t_act[region]`, ≈ 32 B delta-coded. They are kept 7 days in a K2 table (≈ 57 GB/day at 20,668 versions/s). L1i and L1c are computed **exactly** from them, per release (`14_B3` D3).
- **Metrics.** Per hop × class × tier × region, as mergeable histograms (A6-131): first-attempt age separately from retry age (F9), backlog work-seconds, pressure levels and level flips, feed-consumer lag in positions and seconds, `RESYNC_REQUIRED` count, quarantine arrivals, `hold_expired` rate, doorbell-to-commit gap.
- **Canaries.** Pages we control, published every minute with `lane_hint = fresh`, measure L1i end to end per region (B3 L0's method).
- **Trace.** "Why isn't URL X searchable yet?" resolves URL → `url_key` → latest `obs_id` → stamps, which name the hop holding it. Its pressure record names why.
- **Clocks** (INV-7). `t_accept`, `t_derive`, `t_rel_pub` and `t_act` are already in B3's registry. E4 registers `t_dispatch` and `t_cut` as internal, K2-only clocks.

**Options considered:** (a) end-to-end lane metrics only; (b) **per-version stamps plus per-hop histograms (chosen)**; (c) distributed tracing of every document.
**Why not the others:**
- (a) cannot say which hop broke (`14_B3` D3's failure mode).
- (c) traces 10⁹ documents a day. Stamps are the same information at ≈ 32 B per version, and sampled tracing stays available for drill-downs.

**Invariant:** INV-5, INV-7, INV-8.
**Failure mode:** **stamps are missing for a slice** (a hop is not instrumented). *Detection:* a completeness check, ≥ 99.9% of released versions fully stamped (REQ-E4-17).
**Evidence class:** E5 on E4 (F9); `14_B3` D3
**Outline delta:** EXTENDS `14_B3` D3 (the per-hop decomposition) and `25_E2` REQ-E2-25 (`l1i.derive`).

---

## 5. Deep dives (mechanism → invariant → decision)

**5.1 Why a doorbell, not a mailbox.**
- *Mechanism.* A position (version, seq) is a compact, durable summary of everything consumed. A message is one fact that can be lost, duplicated or reordered. MillWheel journals record ids with the state, and Spark logs offset ranges. Both reduce correctness to "store the position with the effect" (F4; `25_E2` F6).
- *Invariant.* INV-E4-a: the version history alone determines every consumer's state.
- *Decision.* D1. The broker becomes optional infrastructure for latency, so its at-least-once and reordering behaviour (F10) costs nothing.

**5.2 Queue backlogs are bimodal, so the design budgets the slow mode.**
- *Mechanism.* With arrival rate λ and capacity μ = 1.3λ, a stall of T builds λT of backlog that drains at μ − λ: 3.33 T. Shedding discovery cuts the arrivals to 0.59λ during the drain: 1.41 T. With new arrivals served first and the backlog FIFO, an item arriving a minutes into the stall waits T + a·(λ/(μ − λ') − 1). That gives the 19 min and 25 min stall tolerances of §0.
- *Invariant.* INV-E4-c: the backlog is never "fixed" by dropping accepted work.
- *Decision.* D7's ladder sheds discovery first, and D5's sidelining keeps new arrivals fast. Note the asymmetry: the GPU write pool needs no such budget for L1i, because hold-then-degrade (D6) takes it off the critical path.

**5.3 Why dedup by id is a trap at web scale, and versions are not.**
- *Mechanism.* An id set must remember every id for as long as a duplicate could arrive. Photon picks N days and **discards** anything older, because "there is no way to detect duplicates" (F5). A per-key version needs only the current version, which the sink already stores, and it also resolves reordering: an older version loses.
- *Invariant.* INV-E4-b, INV-13.
- *Decision.* D3's preference order. Id registries exist only for unordered, versionless effects, with horizons checked by lint.

**5.4 Why the GPU must not sit on the L1i critical path.**
- *Mechanism.* The write pool is provisioned at 1.3× for embedding and is shared with dual-write and backfills under preemption (`26_E3` D6). A required vector view makes every GPU incident an L1i incident. An optional view with immediate entry makes every update a recall dip.
- *Invariant.* INV-11: agreement by absence, never by an older version.
- *Decision.* D6 hold-then-degrade. H = 90 s converts GPU incidents into bounded vector-view lag.

**5.5 Why cross-stack consumers must not back-pressure producers.**
- *Mechanism.* The KE consumes every processed document (FC-1, before selection), at its own cadence, with LLM-bound costs (`30_F2`). If its lag throttled the docs pipeline, a KE incident would become a web-index freshness incident, joining the two stacks' failure domains, which HD-1 keeps separate.
- *Invariant.* INV-E4-d.
- *Decision.* D7 edge class (II). Seven days of retention (≈ 7.5 TB) buys the KE a week to recover. Past that, a resync costs ≈ 28 TB of reads (D8).

---

## 6. Trade-offs and alternatives (by mechanism; Exa labelled)

| Concern | Compared options (mechanism) | Chosen | Exa (label, date) |
|---|---|---|---|
| Change-log authority | broker log as truth (Kappa) · WAL CDC (Debezium; DBLog, F6) · row CDF (Delta, `25_E2` F9) · in-transaction change records (Spanner, DynamoDB Streams, F2) · **version history + doorbells** | D1 | **DISCLOSED** (Skeleton, event 2026-11-05): SQS carries metadata and pointers; tables hold state (F1; `01_A7` F15) |
| Keyed feeds | separate feed table · virtual feed from the version log · broker topic via relay · **in-commit feed fragments** | D2 | **UNKNOWN** (no docs→KE feed disclosed) |
| Exactly-once | Kafka transactions / Flink 2PC (`14_B3` F3, `25_E2` F7) · journaled ids + strong productions (MillWheel, F4) · id registry with horizon (Photon, F5) · **position → version → id → external** | D3 | **DISCLOSED**: at-least-once + Valkey idempotency checks; "close to 100% exactly once"; no loss since July (F1) |
| Work transport | broker partitions with offsets · **leased per-class queues** · credit channels in an engine (Flink, F7) · planner-only pull | D5 | **DISCLOSED**: SQS queues, KEDA scaling on input pressure, DLQ redrive, 1,000–5,000-row batches (F1) |
| Scaling signal | message count (KEDA `queueLength`, F8) · **first-attempt age + backlog work-seconds** | D5 | **DISCLOSED**: queue pressure (F1); exact metric **UNKNOWN** |
| Backpressure | blocking buffers (credit, demand; F7) · autoscale only (F8) · **durable buffering + pressure register + admission ladder** (F9) | D7 | **DISCLOSED**: KEDA; join-free state so a bad page "doesn't block the rest" (F1) |
| Fresh lane | **separate fresh index and pipeline** · **one pipeline with a bounded priority class** | D6 (the latter) | **DISCLOSED**: "few-minute latency ingestion into all our different indices", p50 ≈ 3 min (F1); no fresh index disclosed (`01_A7` F19) |
| Optional views | required · optional, immediate · **hold-then-degrade** | D6 | **UNKNOWN** |
| Resync | compacted-topic snapshot · locking snapshot (Debezium) · watermark chunks (DBLog, F6) · **cut snapshot + tail, version-monotone merge** | D8 | **UNKNOWN** |
| Cross-region | bucket replication · **ordered version shipping** · segments only | D9 | **DISCLOSED**: the main index is replicated into the EU (CL-013); mechanism **UNKNOWN** |

---

## 7. Failure modes and drills

| Drill | A naïve system shows | Design response | Invariant |
|---|---|---|---|
| Drop every doorbell for 1 h | consumers stall or miss changes | 5 s polling; positions unchanged; +≤ 5 s latency | INV-E4-a |
| Duplicate, reorder and delay 10⁶ FC-1 records | double claims; a withdrawal undone by a late upsert | V-class apply on `doc_gen`; positions contiguous | INV-13, INV-16 |
| F2 down 3 days, then 9 days | lost withdrawals, or a silent resume past tombstones | 3 d: replay from fragments; 9 d: `RESYNC_REQUIRED`, cut snapshot + tail | INV-4, INV-14 |
| A consumer crashes between its effect and its position write | double effects | P: position in the same commit; V: version check; R: id check | INV-16 |
| A zombie consumer advances a cursor after failover | a skipped range | cursor CAS on consumer epoch | INV-12 |
| The G-CPU fleet stalls for 20 min | an hours-long backlog; all classes late | RED → sideline, pause backfill, shed discovery ×0.5; drain ≈ 1.4 T; arrivals after recovery stay fast | INV-E4-c |
| A 2 h write-pool GPU outage | the lexical release stalls behind vectors | hold-then-degrade: lexical-only entries after H; the vector view drains later | INV-11, INV-3 |
| The release publisher stalls 15 min | the docs pipeline blocks | the pipeline continues; the next cut catches up (a larger delta); L1i is breached for ≈ 15 min of arrivals only | INV-3 |
| A poison PDF crashes its worker on every lease | a crash loop; a fragment never seals | `max_attempts` → quarantine; rows `FAILED_TERMINAL`; redrive after a fix, through the planner | INV-3, INV-8 |
| Leases expire under GC pauses | parallel duplicates that cascade | heartbeats; slot dedup; duplicate-execution alarm | INV-16 |
| An older alias observation arrives after the newer one | the document rolls back | apply-if-newer under W1; history keeps the older one | INV-13 |
| A docs shard splits 64 → 128 during traffic | per-key order violated at the boundary | partition lineage; parent drained before children | INV-13 |
| An id registry with a 1-day horizon fed by a 7-day replay | duplicates applied after day 1 | the horizon lint refuses the deploy; refuse-and-count at runtime | INV-E4-b |
| The KE consumer lags 2 days during a news surge | the KE lag throttles web freshness | no cross-stack backpressure; web L1i unchanged | INV-E4-d |
| EU replication lags 30 min | the EU reads a half-copied version | objects before metadata; replicated cut only; the token discloses | INV-3, INV-10 |
| The deny-set deltas stop reaching one region | removed content keeps serving | broadcast class; fail closed past `D_max` | INV-4 |
| Pressure oscillates (crawl surges after relief) | a sawtooth crawl rate | AIMD, hysteresis, 10 min GREEN dwell, flip alarm | INV-8 |

---

## 8. Evolution (v0 → design point)

| Stage | Shape | What deliberately does not change |
|---|---|---|
| **v0** (5×10⁶ served; one host, `13_B2` §6) | S = 1 shard per table; consumers poll the version log (no broker); one in-process queue per class; FC-1 as local feed files; cursors in the same embedded store as effects; no regions; pressure computed but only logged | CT-E4-1…9, the consumer classes, apply-if-newer, `RESYNC_REQUIRED` |
| **C0 at scale** | 64 shards; a doorbell broker; per-(stage, class) leased queues; the pressure register wired into C2 and C4; FC-1 fragments with 7-day roots; the replication stream to the EU; broadcast tables | the same contracts; v0 data migrates by re-sharding cuts with partition lineage |
| **C1–C2** | Agent Monitors `/changes` exposes CT-E4-3 tokens to clients (C2); FC-2/FC-4 on the same feed shape; private-corpus feeds region-confined (C3) | INV-E4-a…d |
| **Measured evolutions** | co-partitioning obs and docs (D4) once the alias share is measured; push streaming of doorbells if the 5 s poll shows in the p50; a shorter Δ for the fresh lane's index half (G5: L1i p50 ≈ 55 s + Δ/2); a broker mirror of feed fragments for push consumers | positions and versions carry correctness; messages carry latency |

---

## 9. Invariants upheld (and how)

| INV | How E4 upholds it |
|---|---|
| INV-1 | Replays and resyncs read observations by immutable refs and never rewrite them (D8) |
| INV-3 | Doorbells follow commits; consumers read committed versions only; regions read replicated cuts only (D1, D9) |
| INV-4 | Withdrawals in band and tombstones retained ≥ feed retention (D2); resync snapshots exclude removals and replays apply the current deny set (D8); the deny set never waits behind data and fails closed (D9, D10) |
| INV-5 | Per-version stamps resolve every propagation hop (D12) |
| INV-6 | Paused and shed classes keep their budget owners; backfill runs only through E2's token buckets (D5, D7) |
| INV-7 | Every hop names its start and end clocks; ordering uses positions and logical versions only (D4, D12) |
| INV-8 | Pressure actions, resyncs, quarantines and hold expiries are visible events; nothing degrades silently (D7, D12) |
| INV-10 | Cursors and the replication stream are region-scoped; residency filters what crosses regions (D3, D9) |
| INV-11 | Hold-then-degrade keeps per-document agreement by absence (D6) |
| INV-12 | Committers, relays and cursor stores are epoch-fenced; positions move forward only (D3, D11) |
| INV-13 (refined) | Per-key versions come from the single writer of the key's shard (`doc_gen`); apply-if-newer; partition lineage on reshard (D2, D4) |
| INV-14 | Cursors are opaque, MAC'd, parameter- and region-bound; past retention, `RESYNC_REQUIRED` (D2, D8) |
| INV-16 (refined) | Every edge declares a consumer class, an effect key and a position rule (D3, §2 edge register) |
| INV-24 | Pointer observations emit no FC-1 upsert; `reobserve` carries no artifact work (D2) |
| **INV-E4-a** (new) | A notification is never the authority: every consumer reaches the same state from committed version histories alone (D1) |
| **INV-E4-b** (new) | Every id-registry dedup has a retention ≥ the replay horizon of every source feeding it plus the maximum redelivery delay (D3) |
| **INV-E4-c** (new) | Backpressure acts on admission and deferrable classes only; an accepted observation is never dropped for load (D7) |
| **INV-E4-d** (new) | A cross-stack or cross-region consumer never back-pressures its producer; retention absorbs its lag and RESYNC bounds it (D7) |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (Skeleton talk, event 2026-11-05; F1): SQS carries pointers between nodes, KEDA scales on input pressure, a DLQ supports redrive, batches are 1,000–5,000 rows, delivery is at-least-once with idempotency checks ("close to 100% exactly once"), and ingestion is "few-minute" while backfills run.
> - **UNKNOWN:** the commit protocol, the dedup horizon, how the KE consumes the crawl, and the cross-region transport.

---

## Open questions

1. **Hold window H and per-tier required views** (OQ-B3-07). H = 90 s is PROPOSED from the steady G-EMB p99. G5 adopts it or declares vector required per tier, and K1's per-tier recall slice measures the dip (q-candidate 1).
2. **Co-partitioning `obs` and `docs`** with one shard function (D4). It is an E1 change with no correctness effect. Its value depends on the unmeasured alias and `rel=canonical` share (q-candidate 2).
3. **The L1i p99 evaluation window.** The daily p99 survives only ≈ 19–25 min of critical-path stall (§0). A rolling 7-day window for the SLO, with daily as an alarm, is the hedge used here (q-candidate 3).
4. **FC-1 emission volume.** The early-cutoff share is unmeasured. Sizing uses the upper bound (70,602/s), and whether F1/F2 consume `reobserve` is theirs to decide (CF-E4-3).
5. **The processing headroom** of 1.3× (`proc_headroom`, a new worksheet row) sets every drain figure. E3 provisions GPUs at 1.3×, and CPU stages should match. K4 prices the alternative of 1.5×, which gives a 2× drain.
6. **Cursor roots up to 72 h** delay GC of superseded docs fragments (≈ 6.6 TB/day of new rows, plus compaction rewrites). E1 should price the extension.
7. **Pressure thresholds and AIMD constants** are PROPOSED. K2 calibrates them against drills. The asymmetry against `26_E3` D10 is CF-E4-4 for X2.
8. **The `bud_l1_*` re-allocation** (activation 30 s, reserve 70 s) is a B2 delta (REQ-B2-02).
9. **Live-fetch write-back from read regions** for tenant-private (C3) and region-pinned tenants: C6 and J2 confirm what the intake may carry (INV-10).
10. **INV numbering.** INV-E4-a…d are proposed for X2.

## Spec requirements emitted

1. **REQ-E4-01 (MUST)** Each table shard's committed version history, with a per-commit op summary, is the sole authority for change consumption. Consumers persist positions `(table, shard, version)` or `(feed, partition, seq)` and reach identical state from committed history alone (INV-E4-a). *Acceptance:* the drop-all-doorbells drill yields an identical final state, with added latency ≤ `feed_poll_s`.
2. **REQ-E4-02 (MUST)** Doorbells (CT-E4-1) are published only after the commit and carry `(v_prev, v_now)`. A consumer that sees a gap reads the version log. Every consumer also polls at ≤ 5 s. *Acceptance:* injected loss, duplication and reordering of doorbells produce no state difference.
3. **REQ-E4-03 (MUST)** Keyed feeds are written as feed fragments referenced by the producing commit (an in-commit outbox), with contiguous per-partition seq. No feed record is written by a separate post-commit step. *Acceptance:* crash injection at every commit step never yields a record without its row version, or a row version without its due record.
4. **REQ-E4-04 (MUST)** FC-1 records carry `{doc_key, obs_id, doc_gen, op, t_fetch, t_pub, digest, artifact keys including claim_input}`. They are ordered per partition by seq and per `doc_key` by `doc_gen`, carry withdrawals in band, and are retained 7 days independently of table-version retention, with tombstones retained at least as long. *Acceptance:* a consumer resumes at 6 days 23 h, and gets `RESYNC_REQUIRED` at 7 days 1 h.
5. **REQ-E4-05 (MUST)** Every feed partition advances `emitted_through_v` with every commit of its producing shard, records or not. *Acceptance:* an idle partition's heartbeat advances; a consumer asserts completeness through a cut.
6. **REQ-E4-06 (MUST)** Resharding writes partition lineage. Consumers apply a parent through its closing seq before any child. *Acceptance:* a split from 64 to 128 under load preserves per-key order for P-class consumers.
7. **REQ-E4-07 (MUST)** Every transported edge declares its consumer class (P, V, R, X), effect key and position rule in the edge register. *Acceptance:* a lint over the register; per-class fault-injection tests.
8. **REQ-E4-08 (MUST)** A P-class consumer with an owned table sink commits its position in the same commit as its effects. Other classes advance positions only after their effects are durable. *Acceptance:* a crash between effect and position makes the replay a no-op.
9. **REQ-E4-09 (MUST)** V-class apply orders by the logical version the feed contract names, never by arrival order or wall clock. *Acceptance:* reversed delivery of 10⁶ records produces an identical state.
10. **REQ-E4-10 (MUST)** An R-class id registry's retention is ≥ the declared replay horizon of every source feeding it, plus the maximum redelivery delay and a slack. Ids older than the horizon are refused and counted (INV-E4-b). *Acceptance:* a config lint rejects a shorter horizon; an expired-id replay is refused and counted.
11. **REQ-E4-11 (MUST)** Cursor stores are CAS-fenced on `consumer_epoch`. A superseded instance can neither advance nor rewind a position. *Acceptance:* the zombie-consumer drill yields zero accepted stale writes.
12. **REQ-E4-12 (MUST)** The docs shard committer assigns `doc_gen` as the count of current-row advances and applies observations apply-if-newer under W1. A late older observation creates no docs row version and no FC-1 record, and stays in history. *Acceptance:* deliver `t2` then `t1` for one document: the current row is `t2`, history holds both, and FC-1 emits once.
13. **REQ-E4-13 (SHOULD)** `obs` and `docs` use the same shard function of the identity key. Alias and `rel=canonical` observations are forwarded by `doc_key`. *Acceptance:* the shard-local fraction is reported; correctness holds when 100% of rows cross shards.
14. **REQ-E4-14 (MUST)** Work descriptors travel on per-(stage group, class) leased queues with heartbeats at ≤ lease/3, a fresh `attempt_id` per lease and at-least-once delivery, carrying pointers only. *Acceptance:* killing workers mid-lease yields exactly one binding per slot.
15. **REQ-E4-15 (MUST)** After `max_attempts`, a descriptor is quarantined with its reason, and its rows become `FAILED_TERMINAL`. Quarantine retention exceeds source retention. Redrive goes through the planner after a fix, or by a logged operator action. *Acceptance:* the poison-PDF drill seals its fragment; redrive after the fix produces bindings.
16. **REQ-E4-16 (MUST)** Queue autoscaling and alarms use first-attempt age and backlog work-seconds per class, never message count alone. Retry age is reported separately. *Acceptance:* a retry storm does not move first-attempt age; the metric catalogue lint passes.
17. **REQ-E4-17 (MUST)** Every document version carries CT-E4-9 stamps. K2 computes L1c and L1i exactly from them, with per-hop mergeable histograms by class, tier and region. *Acceptance:* ≥ 99.9% of released versions are fully stamped, and the hop sum equals the end-to-end value.
18. **REQ-E4-18 (MUST, G5 implements)** Hold-then-degrade: a version whose required views are complete waits ≤ H (PROPOSED 90 s) for its optional views, then enters without them, and the optional view drops its old entry. *Acceptance:* in a GPU-outage drill, L1i p50 rises by ≤ H and no document is split across versions.
19. **REQ-E4-19 (MUST)** The `fresh` class has strict dequeue priority at every L1i-critical stage and a 5 s G-EMB flush deadline, capped at 10% of stage capacity. Excess is demoted and counted. *Acceptance:* a ×5 fresh surge keeps L1i[fresh] p99 ≤ 300 s; a ×50 misclassified flood keeps refresh first-attempt age within budget.
20. **REQ-E4-20 (MUST)** The pressure register (CT-E4-5) is published every ≤ 10 s per (stage, class, region), with hysteresis levels. C2, C4, E2 and E3 implement the one ladder of D7: multiplicative decrease at RED, additive increase after 10 min GREEN. *Acceptance:* in the G-CPU stall drill, discovery admission halves within 5 min of RED, and recovery shows ≤ 2 level flips per hour.
21. **REQ-E4-21 (MUST)** Backpressure never drops an accepted observation. Only admission and deferrable classes (shadow, backfill, repair, metadata-only) are shed. TTL-drop applies only to doorbells and demand aggregates (INV-E4-c). *Acceptance:* in a 2 h stall drill, every accepted observation reaches a terminal state.
22. **REQ-E4-22 (MUST)** Cross-stack and cross-region consumers never back-pressure their producers (INV-E4-d). *Acceptance:* with the FC-1 consumer stopped for 3 days, web L1i is unchanged.
23. **REQ-E4-23 (MUST)** First-attempt items older than `sideline_age_s` are sidelined, and a stage's drain rate is capped by its downstream stages' spare capacity. *Acceptance:* after a 20 min stall, arrivals after recovery see steady-state L1i, and no downstream stage turns RED from the drain.
24. **REQ-E4-24 (MUST)** `RESYNC_REQUIRED` carries a root-registered snapshot handle. The snapshot read is chunked and resumable, its merge with the tail is version-monotone, the snapshot excludes removals, and replays apply the current deny set and definitions. *Acceptance:* a resync with suppressions injected mid-resync resurrects nothing.
25. **REQ-E4-25 (SHOULD)** A lagging positional consumer may register its position as a retention root up to `cursor_root_cap_h` (PROPOSED 72 h), then resyncs. *Acceptance:* the root cap is enforced; the storage overhead is reported.
26. **REQ-E4-26 (MUST)** The replication stream ships each shard's versions in order, objects before metadata. A read region exposes only replicated cuts, and residency policy filters region- and tenant-scoped data. *Acceptance:* killing replication mid-version never lets a region read a version whose objects are missing.
27. **REQ-E4-27 (MUST)** Control tables use the broadcast class: epoch snapshots plus deltas, epoch acknowledgements, and a per-table staleness policy (fail-closed for the deny set at `D_max`; fail-static for registries). *Acceptance:* a region partitioned from deltas fails closed at `D_max`.
28. **REQ-E4-28 (MUST)** Stores outside the substrate publish effects through an outbox in the state change's transaction, with a fenced relay that assigns stable event ids and routes by entity key. *Acceptance:* crash injection at every relay step loses and invents no events.
29. **REQ-E4-29 (SHOULD)** Canary pages with `lane_hint = fresh` measure L1i end to end per region every minute. *Acceptance:* canary L1i agrees with stamp-derived L1i within 10%.
30. **REQ-E4-30 (MUST)** v0 implements the same contracts with polling and no broker, one queue per class, file-backed feeds and S = 1. *Acceptance:* the X4 v0 stage passes REQ-E4-01, -03, -08, -12, -21 and -24.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- Managing an Index of 100s of Billions of Pages with Exa Skeleton (LanceDB Reverie, transcript) · first-party talk · exa / lancedb.com · E1 · event 2026-11-05 · 2026-11-29T23:53:54Z · https://lancedb.com/reverie/managing-an-index-of-100s-of-billions-of-pages-with-exa-skeleton · read (re-fetch of S-003)
- Spanner change streams overview · official docs · cloud.google.com · E4 · rolling · 2026-11-29T23:53:54Z · https://cloud.google.com/spanner/docs/change-streams · read
- Spanner change streams: partitions, records and queries · official docs · cloud.google.com · E4 · rolling · 2026-11-29T23:55:06Z · https://cloud.google.com/spanner/docs/change-streams/details · read
- Change data capture for DynamoDB Streams · official docs · docs.aws.amazon.com · E4 · rolling · 2026-11-29T23:53:54Z · https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Streams.html · read
- Debezium Outbox Event Router · OSS docs · debezium.io · E4 · rolling (3.x) · 2026-11-29T23:53:54Z · https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html · read
- MillWheel: Fault-Tolerant Stream Processing at Internet Scale · paper (VLDB 2013) · research.google · E4 · 2013 · 2026-11-29T23:55:06Z · https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/41378.pdf · read (text extracted from PDF)
- Photon: Fault-tolerant and Scalable Joining of Continuous Data Streams · paper (SIGMOD 2013) · research.google · E4 · 2013 · 2026-11-29T23:55:06Z · https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/41318.pdf · read (text extracted from PDF)
- DBLog: A Watermark Based Change-Data-Capture Framework · paper (arXiv 2010.12597) · arxiv.org · E4 · 2020-10 · 2026-11-29T23:53:54Z (abstract), 2026-11-29T23:55:06Z (full text) · https://arxiv.org/abs/2010.12597; https://ar5iv.labs.arxiv.org/html/2010.12597 · read
- A Deep-Dive into Flink's Network Stack · project engineering post · flink.apache.org · E4 · 2019-06-05 · 2026-11-29T23:53:54Z · https://flink.apache.org/2019/06/05/a-deep-dive-into-flinks-network-stack/ · read
- Monitoring Back Pressure (Flink 2.3) · official docs · nightlies.apache.org · E4 · rolling · 2026-11-29T23:55:06Z · https://nightlies.apache.org/flink/flink-docs-stable/docs/ops/monitoring/back_pressure/ · read
- Reactive Streams specification (README) · specification · github.com/reactive-streams · E4 · rolling · 2026-11-29T23:53:54Z · https://raw.githubusercontent.com/reactive-streams/reactive-streams-jvm/master/README.md · read
- KEDA AWS SQS Queue scaler (v2.16) · OSS docs · keda.sh · E4 · rolling · 2026-11-29T23:53:54Z · https://keda.sh/docs/2.16/scalers/aws-sqs/ · read
- Avoiding insurmountable queue backlogs (AWS Builders' Library) · engineering write-up · aws.amazon.com · E4 · undated (page current) · 2026-11-29T23:53:54Z · https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/ · read
- Amazon SQS standard queues · official docs · docs.aws.amazon.com · E4 · rolling · 2026-11-29T23:53:54Z · https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/standard-queues.html · read
- Using dead-letter queues in Amazon SQS · official docs · docs.aws.amazon.com · E4 · rolling · 2026-11-29T23:53:54Z · https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html · read

### Claims (load-bearing; provisional ids)

- CL-E4-1 · Exa Skeleton: SQS pointers between nodes; KEDA scaling on input pressure; DLQ with redrive; batches of 1,000–5,000 rows; ≈ 20 s of S3 routing latency through the graph · E1 · data platform · event 2026-11-05 · VERIFIED · S-003 (re-fetch)
- CL-E4-2 · Exa Skeleton: at-least-once delivery with Valkey idempotency checks; "close to 100% exactly once"; duplicates in "very specific scenarios"; no data loss since July · E1 · data platform · event 2026-11-05 · VERIFIED · S-003
- CL-E4-3 · Spanner writes the data change record in the same transaction as the data change; retention 1–30 days, default 7; per-partition commit-ts order, exactly once per partition, no cross-partition order; heartbeats; parent-before-child · E4 · change capture · rolling · VERIFIED · Spanner docs
- CL-E4-4 · DynamoDB Streams: each record exactly once in the stream, per-item order, 24 h retention, parent shard before child · E4 · change capture · rolling · VERIFIED · DynamoDB docs
- CL-E4-5 · MillWheel: record ids journaled in the same atomic write as state; strong productions; sequencer tokens fence zombies; median 3.6 ms / p95 30 ms with exactly-once disabled · E4 · streaming · 2013 · VERIFIED · MillWheel
- CL-E4-6 · Photon: an IdRegistry of the last N days; events delayed beyond N are discarded because duplicates cannot be detected · E4 · streaming · 2013 · VERIFIED · Photon
- CL-E4-7 · DBLog: watermark-bracketed chunk selects interleave with the log without locks or stalls · E4 · change capture · 2020 · VERIFIED · DBLog
- CL-E4-8 · Builders' Library: backlogs are bimodal; recovery from a 1 h outage needs double capacity for another hour; measure first-attempt age; sideline old traffic; throttle producers inversely to backlog · E4 · queues · undated · VERIFIED · Builders' Library
- CL-E4-9 · The L1i path is ≈ 115 s p50 and ≈ 5–6 min steady p99, with Δ/2 + build + activation ≈ 80 s of the p50 · E5 · data platform · 2026-11-29 · PROPOSED · this note D6
- CL-E4-10 · A critical-path stall of T drains in 3.33 T at 1.3× headroom, and 1.41 T with discovery shed; the day's L1i p99 tolerates ≈ 19 / 25 min of stall · E5 · data platform · 2026-11-29 · PROPOSED · this note §0

### Glossary

- **Doorbell** — a post-commit announcement (CT-E4-1) that tells consumers to look; never the authority.
- **Position** — a consumer's durable progress: `(table, shard, version)` or `(feed, partition, seq)`.
- **Feed fragment** — an immutable file of feed records written by the producing commit (an in-commit outbox).
- **`emitted_through_v`** — the feed heartbeat: the producing version through which a partition's records are complete.
- **Partition lineage** — parent → children records written on reshard; parents are drained first.
- **`doc_gen`** — the per-document version, assigned by the single writer of the document's shard.
- **Apply-if-newer** — a per-key update applied only when its logical version exceeds the applied one.
- **Consumer class P / V / R / X** — positional, versioned, id-registry and external effect handling (D3).
- **Replay horizon / dedup horizon** — how far back a source may redeliver / how far back a registry remembers ids.
- **Pressure register** — the per-(stage, class, region) age, backlog and level record (CT-E4-5).
- **Shed ladder** — the ordered admission and class reductions taken per pressure level (D7).
- **Sidelining** — moving old first-attempt items to a backlog sub-queue drained after the live queue.
- **Hold window H / hold-then-degrade** — the bounded wait for optional views before lexical-only entry (D6).
- **Cursor root** — a retention root that keeps a lagging consumer's position readable, up to a cap.
- **Replicated cut** — the newest cut whose every shard version is replicated to a region.
- **Broadcast table** — a control table replicated by epoch snapshots plus deltas, with a staleness policy.
- **Propagation stamps** — the per-version hop timestamps (CT-E4-9).

### Contracts

- CT-E4-1 Commit announcement (doorbell) · every shard committer → positional consumers · new
- CT-E4-2 Keyed feed log (in-commit fragments, heartbeats, lineage; realises CT-068 FC-1) · owning committer → feed consumers · new
- CT-E4-3 Cursor and checkpoint (refines CT-073 / CT-B3-09) · E4 → all consumers; external token for Agent Monitors `/changes` · refined
- CT-E4-4 Work-queue contract (transport for CT-E2-2) · E4 → E2, E3 · new
- CT-E4-5 Pressure register (composes CT-E3-7) · E4 → C2, C4, E2, E3, G5, K2 · new
- CT-E4-6 Outbox relay · stores outside the substrate (I4, J1, G5, K3, F5) → consumers · new
- CT-E4-7 Replication stream + replicated cut · home → read regions; consumed by G5, E1, H5 · new; E4's half of `13_B2` D8
- CT-E4-8 Broadcast table · K3, J1, E3, H1, E2 control tables → enforcement points · new
- CT-E4-9 Propagation stamps · every hop → K2 · new
- CT-074 (CT-B3-10): add `lane_hint` and the per-commit `lane_mix` (with C2's CT-C2-06 fields) · E1 → consumers · field placement confirmed here
- CT-068 (FC-1): add `doc_gen` as the per-key version, `claim_input` key, and the optional `reobserve` op · E4 → F2 · refined

### Invariants

- **INV-E4-a** (new): a notification is never the authority; any consumer reaches the same state from committed version histories alone.
- **INV-E4-b** (new): every id-registry dedup has a retention ≥ the replay horizon of every source feeding it plus the maximum redelivery delay.
- **INV-E4-c** (new): backpressure acts only on admission and deferrable classes; an accepted observation is never dropped for load.
- **INV-E4-d** (new): a cross-stack or cross-region consumer never back-pressures its producer.
- INV-13 (refined): per-key versions are assigned by the single writer of the key's shard; reshards preserve order by lineage.
- INV-16 (refined): every transported edge declares a consumer class, an effect key and a position rule.

### Conflicts

- **CF-E4-1** · `bud_l1_commit` is spent twice: `24_E1` D3 places the observation commit in it, and `25_E2` D9 maps it to the G-EMB commit · resolution: the observation commit belongs to `bud_l1_queue`; `bud_l1_commit` covers G-EMB commit + completion + P1 pickup; add `bud_l1_activate` = 30 s (D6) · X2 / B2 delta.
- **CF-E4-2** · `24_E1` D3 states "≈ 9.1×10⁴ rows per commit". That is the aggregate rate across 64 shard committers; per shard-commit it is ≈ 1,418 rows · resolution: unit correction at X2.
- **CF-E4-3** · `30_F2` N1 sizes FC-1 at 88,459 records/s (every success); `25_E2` D13 emits ≤ 70,602 upserts/s (payload-bearing, key changed) · resolution: upserts ≤ 70,602/s plus an optional `reobserve` op ≤ 17,847/s (D2); F1/F2 decide whether to consume it.
- **CF-E4-4** · `26_E3` D10 adjusts C2 admission by ±10% per 5 min; this note proposes a multiplicative decrease at RED (×0.5 per 5 min) and an additive increase · resolution: X2; the stall-tolerance arithmetic (§0) favours the asymmetry.
- **CF-E4-5** · `14_B3` D6 drops the old optional-view entry immediately; this note proposes hold-then-degrade (H = 90 s) · resolution: G5 adopts it for OQ-B3-07, with per-tier overrides.

### Open questions

- OQ-E4-1 · Hold window H and per-tier required views · G5, H1, K1
- OQ-E4-2 · Co-partitioning obs and docs; the alias share · E1, D2/D3
- OQ-E4-3 · L1i p99 evaluation window (daily vs rolling 7-day) · K2, B2
- OQ-E4-4 · FC-1 `reobserve` consumption · F1, F2
- OQ-E4-5 · Processing headroom (1.3× vs 1.5×) for CPU stages · E3, K4
- OQ-E4-6 · Cost of cursor roots up to 72 h · E1
- OQ-E4-7 · Pressure thresholds and AIMD constants · K2

### Risks

- RK-E4-1 · Small-file pressure from feed fragments (≈ 5.5×10⁶/day before hourly compaction) · mitigation: hourly fragment compaction; a fragment-count SLO.
- RK-E4-2 · Control-loop oscillation between the pressure register and crawl admission · mitigation: hysteresis, GREEN dwell, AIMD, flip alarm.
- RK-E4-3 · A high alias or `rel=canonical` share makes most of the streaming lane cross-shard · mitigation: measure; the forwarding path is bounded; co-partition only pays when the share is low.
- RK-E4-4 · A 24 h table-version retention is short for G5 or consumer outages, and resyncs are expensive (a 10¹¹-row diff) · mitigation: cursor roots, 6 h paging, resync drills.
- RK-E4-5 · A misconfigured id-registry horizon silently re-applies duplicates · mitigation: the horizon lint (REQ-E4-10).

### Design inputs (worksheet deltas via REQ-B2-02 / REQ-B2-16)

- `bud_l1_activate` = 30 s; `bud_l1_reserve` = 70 s (E5; D6).
- `proc_headroom` = 1.3 (E5; matches `fetch_peak_factor` and `26_E3` D6).
- `fc1_record_bytes` = 160; `fc1_reobserve_bytes` = 64; `fc1_retention_days` = 7 (E5; D2).
- `feed_poll_s` = 5; `pressure_publish_s` = 10 (E5; D1, D7).
- `hold_window_s` = 90 (E5; D6).
- `sideline_age_s` = 600; `cursor_root_cap_h` = 72 (E5; D5, D8).
- `fresh_stage_cap` = 0.10; `slo_l1_fresh_p50_s` = 120; `slo_l1_fresh_p99_s` = 300 (E5; D6).
- `repl_lag_p99_s` = 60 (E5; D9).
