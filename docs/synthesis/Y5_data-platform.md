# Y5 — Data platform & incremental computation stream synthesis (L2): storage, derivation, GPU plane, propagation, migration and removal

**Stream:** E (data platform & incremental computation; also owner of the shared model-serving plane, Q-38 C5)
**Ledger row:** Y5 (synthesises E1–E5; reads HLD v1 `Y2` as the frozen frame, Q-38)
**Written:** 2026-11-30 (`date -u` at writing: 2026-11-30T01:47:35Z)
**Author:** claude-opus-5-5 (stream-synthesis worker, common brief v3, YSTREAM brief)
**Mode:** living until stream E closes, then frozen (`docs/synthesis/README.md`).
**Confidence overall:** medium-high for the mechanism families and the contract obligations. All five notes rest on VERIFIED E4 sources (format specs, object-store docs and price lists, eleven systems papers, the docs of roughly twenty OSS engines and cloud services, primary legal text), and the families agree with each other on the load-bearing ideas: the commit is the only atomic act, positions and versions carry correctness, keys over values give minimality, presence is not validity, publication moves one fenced pointer, and logical deletes are not physical deletes (`24_E1` header; `25_E2` header; `26_E3` header; `27_E4` header; `28_E5` header). Medium for the numbers: they are E5 arithmetic over worksheet rows, with two hypothetical inputs (Snapshot QPS, removal volume) and an assumed MFU per GPU profile, good to about 2× (RK-095). Low for every Exa internal. Exa discloses the *shape* (versioned columnar tables on object storage, one engine for streaming and backfills, pointer queues, accumulators and a shared committer, owned GPU clusters with priority preemption and spot burst, per-region GPUs with the same models, dual-write re-embeds) and almost nothing about the mechanisms (§3).

> **No new facts.** This file restates notes and registers only. Every statement cites a note finding or decision (`24_E1` D6, `27_E4` F5), a capacity id quoted by a note (`` `backfill_gpu_h` ``), or a register id (`CL-`, `CT-`, `INV-`, `CF-`, `OQ-`, `RK-`, `DI-`, `IP-`). The E-stream registers are folded (`docs/research/README.md`), so this file uses **final register ids** and gives the note's provisional id on first use where it helps (CT-130 = `CT-E1-2`). Where this synthesis adds or compares numbers from several notes, the line says "synthesis arithmetic". Exa facts are as of 2026-11-29 (Q-20). Labels follow meta-plan §5.1: **DOCUMENTED** (E2) · **DISCLOSED** (E1, dated) · **INFERRED** · **PROPOSED** (ours) · **UNKNOWN**.

---

## 1. Scope & inputs

**Rows covered:** E1 (corpus storage), E2 (typed derived-column dataflow), E3 (batch GPU compute and the shared model-serving plane, with the Q-38 C5 amendment), E4 (change propagation and the fresh lane), E5 (backfills, migrations and removal propagation).

**Notes read in full:**

| Note | Path | Findings · decisions · REQs | Folded register ids |
|---|---|---|---|
| 24_E1 | `docs/design/24_E1_corpus-storage.md` | F1–F10 · D1–D11 · REQ-E1-01…22 | CT-129…133 (+ CT-017, CT-074 refined); INV-51, INV-52 (+ INV-1 amended text); CL-405…416; CF-079, CF-080 (+ CF-049 resolved); OQ-128…134; RK-083…086 (+ RK-011 largely retired); DI-235…242 |
| 25_E2 | `docs/design/25_E2_derived-column-dataflow.md` | F1–F11 · D1–D13 · REQ-E2-01…27 | CT-134…140 (+ CT-066, CT-068 refined); INV-53…56 (+ INV-2, INV-11 refinements); CL-417…426 (+ CL-188, CL-190 re-derived); CF-081 (+ CF-072 resolved); OQ-135…140; RK-087…091; DI-243…247 |
| 26_E3 | `docs/design/26_E3_batch-gpu-and-model-serving.md` | F1–F15 · D1–D15 · REQ-E3-01…25 | CT-016 (owner), CT-141…148; INV-57…60; CL-427…438; CF-083, CF-084; OQ-141…147; RK-092…095; DI-248…257 |
| 27_E4 | `docs/design/27_E4_change-propagation-fresh-lane.md` | F1–F10 · D1–D12 · REQ-E4-01…30 | CT-149…156 (+ CT-073 refined by CT-E4-3; CT-068, CT-074 refined); INV-61…64 (+ INV-13, INV-16 refinements); CL-439…448; CF-085…089; OQ-148…154; RK-096…100; DI-258…265 |
| 28_E5 | `docs/design/28_E5_backfill-migration-removal.md` | F1–F9 · D1–D13 · REQ-E5-01…29 | CT-157…165; INV-65…69 (+ INV-52 generalised); CL-449…457; CF-090…096; OQ-155…162; RK-101…105; DI-266…276 |

**Register rows read:** contracts CT-016, CT-017, CT-066, CT-068, CT-071, CT-073, CT-074, CT-129…165; invariants INV-1…18 (via `Y2` §7 and the register), INV-24, INV-51…69; conflicts CF-049, CF-057, CF-072, CF-077, CF-079…096; open questions OQ-128…162; risks RK-011, RK-083…105; design inputs DI-071, DI-235…276; claims CL-166…176, CL-188, CL-190, CL-405…457. **Frame:** `Y2` §4.1 (system shape), §4.2 (component register), §4.3 (paths W1–W7, R7–R8, O5, O9, E1), §6.2–§6.3 (per-plane numbers, lane targets), §7 (identities, read set, atomicity, publication, lanes, removal, effects, INV list), §9.3 (R2, R3, R5, R6), §10 (G1 list; Q-38 accepted all).

**Register-state notes for the coordinator** (not contradictions in substance):
- The ledger rows E1–E5 still read `open` (`docs/research-ledger.md` lines 123–127), while the research index lists all five as "done (folded)".
- The migration is quoted elsewhere at "≈ $1.46M including dual-write". That is `26_E3` D8's figure; CF-092 proposes the lifecycle figure ≈ $1.55M (`28_E5` D3). Quoted figures should follow CF-092's resolution.
- The `25_E2` F5 Dagster partition limit was corrected after the W2 spot-check (a soft recommendation, not a hard limit; `25_E2` F5 text; `docs/research/_meta/SPOTCHECKS.md` row 21). This synthesis uses the corrected reading.
- `26_E3` Open question 9 and `28_E5` Open question 10 were written before several consumer notes existed (F2, H4, H5, I4 for E3; F3/F4/F5 for E5). Those notes now exist in `docs/design/`; X2 should reconcile E3's offered profiles and E5's F-stream assumptions against them (§9.3 X-14). This synthesis has not read them, so it does not judge the reconciliation.

---

## 2. State of the art (domain knowledge, independent of Exa)

### 2.1 The problem

A web-scale search platform keeps three kinds of state and changes all three continuously:
1. **What was observed:** raw payloads, immutable, by the petabyte (≈ 49 PB at six months at the design point).
2. **What was derived:** parsed content, metadata, classes, passages, vectors, claims, at ≈ 15 derived columns over 10¹¹ served rows.
3. **What is published:** releases, heads, KE versions, deny epochs.

The canonical difficulty is that *every* layer changes at once: new observations stream in at ≈ 9×10⁴ rows/s, definitions change (a new extractor, a new embedding model), aggregates are recomputed, removals arrive, and readers must never see a torn or mixed state. Every mechanism family below answers one of five questions: **where do bytes live** (storage), **what must be recomputed** (incremental computation), **who computes it on what hardware** (batch and model serving), **how does change reach consumers** (propagation), and **how does a meaning change or a removal reach every copy** (migration and removal) (`24_E1` §0; `25_E2` §0; `26_E3` §0; `27_E4` §0; `28_E5` §0).

### 2.2 Storage: blobs, tables, object stores and tiers

**Mechanism families** (`24_E1` F1–F9, §6):

| Family | Example | Mechanism | Strength | Characteristic weakness |
|---|---|---|---|---|
| Wide-column KV, versions by timestamp | Bigtable Webtable | row = reversed URL; `contents:` cell versioned by crawl time; GC by version count or age; per-block compression | point reads; host locality compressed page contents 10:1 vs gzip's 3–4:1 (one version per doc, 2006) | replicated NVMe cost at petabyte scale; read amplification on cold point reads (`24_E1` F8; CL-412) |
| Packed blob volumes + external index | Haystack, f4 | needles in ≈ 100 GB volumes; metadata in memory, one disk op per read; delete by flag then compact; warm tier after ≈ a month; f4 RS(10,4), RF 3.6 → 2.8/2.1; f4 deletes by destroying per-blob keys | cheap storage, one read per blob | GC machinery; crypto-erasure needs key granularity = delete granularity (`24_E1` F7; CL-413) |
| Archive files + columnar index | WARC 1.1, Common Crawl | each record independently gzip-compressed for random access; `revisit` records for identical payloads; a Parquet URL index of `(warc_filename, offset, length)` partitioned by crawl | interchange; random access by offset | gzip only; no slot for system identity fields (`24_E1` F6; CL-414) |
| Columnar file formats | Parquet; Lance file | Parquet: 512 MB–1 GB row groups; a single-row lookup reads one data page per projected column. Lance: no row groups; multi-MB pages readable in part | scans | point reads cost a page per column plus a footer (`24_E1` F3) |
| Table formats (versioned manifests over files) | Iceberg v1–v4, Delta, Lance | atomic metadata swap or put-if-not-exists commit; deletion vectors; stable row ids vs physical row addresses; Lance fragments take several column files on one row domain; Iceberg v4 column files "under active development"; Lance publishes a conflict matrix | merge-on-read, time travel, column backfill without rewriting (Lance native; Iceberg v4 converging) | commits need conditional PUT or a lock; physical row addresses change on compaction (`24_E1` F1, F2; CL-405…409) |
| Object storage | S3 | strong read-after-write; atomic per key; last-writer-wins, no locking; `If-None-Match: *` create-only; ≥ 3,500 writes / 11,000 reads per second per partitioned prefix; ranged server-side copy | durability, price | no multi-object atomicity (`24_E1` F4; CL-408) |
| Storage classes | Standard, Standard-IA, Glacier Instant Retrieval (GIR), Intelligent-Tiering (IT) | minimum durations and 128 KB minimum sizes; IT moves by *consecutive days without access* (30 → IA, 90 → archive instant), and any access returns the object to Frequent; objects < 128 KB are never tiered | cheap cold bytes | read fees: GIR charges $0.03/GB retrieved and $0.1 per 10k GET (`24_E1` F5; CL-410, CL-411) |
| Small-record compression | zstd dictionaries; `--patch-from` | per-dataset dictionaries; delta against a reference | small vendor/feed records; future near-dup saving | needs training data per type (`24_E1` F9) |

**What the evidence says:**
- Multi-object atomicity on an object store can come only from a table commit, because the store is atomic per key (`24_E1` F4, §5.1).
- Physical addresses are version-bound in every compared format; stable row ids are the cross-version identity (`24_E1` F1, F2).
- Column-level patching is native in one format and converging in another, so a design should state it as a requirement, with vertical partitioning as the format-neutral fallback (`24_E1` F2, D6).
- Auto-tiering keyed on "days without access" is wrong for a randomly read history (`24_E1` F5, §5.3).

### 2.3 Incremental computation: what to recompute and how to know it is done

**Mechanism families** (`25_E2` F2–F11, §6):

| Family | Example | Mechanism | What it gives | What it lacks for a 10¹¹-row corpus |
|---|---|---|---|---|
| Build-system theory | "Build Systems à la Carte" (ICFP 2018) | minimality (Def. 2.1); early cutoff; verifying vs constructive vs deep traces; self-tracking; the "Frankenbuild" when a deep trace meets a nondeterministic task | the correctness vocabulary | — (`25_E2` F2; CL-418) |
| Revision-tracked memoisation | Salsa | one global revision; "backdating" an unchanged result; durability classes validated without walking edges | row-level early cutoff; summary-level validation | resident state (`25_E2` F3; CL-419) |
| Content-addressed caches | Bazel remote cache | action hash → result + CAS; wrong hits when an input (a tool outside the workspace) is untracked | reuse across workers | key completeness is on you (`25_E2` F4; CL-420) |
| Asset orchestrators | Dagster | code version + data version; non-transitive "unsynced"; user data versions as early cutoff; randomness breaks automatic versions; ≤ 10⁵ partitions per asset recommended (soft; UI load times) | column-generation lifecycle | per-cell state at 5.1×10⁶ cells (`25_E2` F5; CL-421) |
| Stream processors | Spark Structured Streaming; Flink | logged offset ranges + idempotent sinks; `foreachBatch` at-least-once unless keyed by `batchId`; barrier snapshots; end-to-end exactly-once needs 2PC sinks | exactly-once for row streams | per-row validity, column invalidation, definition-change backfills; a coordinator across heterogeneous sinks (`25_E2` F6, F7; CL-422, CL-423) |
| Streaming batch executors | Ray Data | bounded blocks (1–128 MiB), streaming execution, backpressure, operator fusion, warm actors; moves references, not data | the execution half | durable state, memo, validity (`25_E2` F8) |
| Lakehouse change feeds | Delta CDF; Iceberg incremental reads | row-level change records after enablement, deleted by VACUUM; appends only | row change consumption | a column backfill appears as 10¹¹ row "updates"; retention-bounded (`25_E2` F9; CL-424) |
| Incremental dataflow | Differential dataflow | maintains computations as inputs change, in milliseconds | cross-row aggregates | arrangements must be resident (`25_E2` F10) |
| Lineage standards | OpenLineage | job/run/dataset events with facets | run-level lineage | cannot answer "which rows used parser@v7 on template P" (`25_E2` F11) |

**What the evidence says:** keys over the *values* read (not over event ids) give both minimality and early cutoff; deep keys across nondeterministic nodes are incorrect; "presence of a column" is not "validity", which every format makes easy to conflate ("a missing column reads as NULL", `24_E1` F1); and no compared engine provides per-row validity, early cutoff, generation fencing and row-domain alignment together (`25_E2` Verdict 1, D1).

### 2.4 Batch GPU compute and model serving

**Mechanism families** (`26_E3` F5–F15, §7):

| Family | Example | Mechanism | Canonical number |
|---|---|---|---|
| Inference servers for encoders and rerankers | Triton; text-embeddings-inference | bounded batching delay; priority levels; per-request queue timeout; cross-model rate limiting; token-budget batching; refuse rather than queue at saturation | — (`26_E3` F5, F6) |
| Generative serving | Orca; vLLM | iteration-level (continuous) batching; paged KV memory | Orca 36.9× throughput at equal latency (GPT-3 175B); vLLM 2–4× over FasterTransformer/Orca (`26_E3` F7) |
| Prefill/decode scheduling | Sarathi-Serve; DistServe; vLLM V1 | chunked prefill; disaggregated prefill and decode when both TTFT and TPOT have SLOs | Sarathi 2.6× capacity (Mistral-7B, A100); DistServe 7.4× requests or 12.6× tighter SLO (`26_E3` F8; CL-433) |
| Prefix caching | vLLM | KV blocks keyed by a hash chain over block tokens and prefix; per-tenant salts; full blocks only; outputs unchanged; reproducible hashing needs a stable encoding | — (`26_E3` F9; CL-432) |
| Batch executors and autoscalers | Ray Data actors; Ray Serve | models loaded once per actor; autoscale on ongoing requests per replica; `max_replicas` ≈ 20% above peak | — (`26_E3` F10) |
| Interposed prediction serving | Clipper (NSDI 2017) | caching, batching and *adaptive model selection* in a layer above frameworks | — (`26_E3` F15) |
| Capacity mechanisms | EC2 Spot; Capacity Blocks; Kubernetes priority | 2-minute spot notice, poll every 5 s; blocks of 1–14 days or multiples of 7 up to 182, ≤ 64 instances per block and ≤ 256 across blocks, termination 30 min before the end; pod priority with a graceful period for victims | p5.48xlarge spot band "<5%" with 57% savings in us-east-1 (data dated 2026-03-20) (`26_E3` F11–F13; CL-430, CL-431) |
| Hardware classes | H100; L40S | H100: 80 GB, 3.35 TB/s, up to 7 MIG slices; L40S: 48 GB, 864 GB/s; dense BF16 per on-demand dollar-hour 144 (H100) vs 195 (L40S) TFLOPS | (`26_E3` F14) |

**What the evidence says:** interactive inference is latency-bound and must refuse doomed work early; batch inference is throughput-bound and wants large token budgets; decoding is efficient only with continuous batching and paged KV; prefix caches change cost, not outputs; spot and reserved burst are both quota-limited (`26_E3` F5–F12).

### 2.5 Change propagation

**Mechanism families** (`27_E4` F2–F10, §6):

| Family | Example | Mechanism | Canonical numbers / quotes |
|---|---|---|---|
| In-transaction change records | Spanner change streams; DynamoDB Streams | the change record is written in the writing transaction; per-partition order, once per partition, no cross-partition order; heartbeats; parent-before-child on split | Spanner retention 1–30 days, default 7; DynamoDB 24 h (`27_E4` F2; CL-441, CL-442) |
| Outbox + CDC | Debezium outbox router | event keyed by aggregate for partition order; a unique event id for receiver dedup | — (`27_E4` F3) |
| Exactly-once stream processing | MillWheel | record ids journaled in the same atomic write as the state change; strong productions; sequencer tokens fence zombies; low watermarks are policy | median 3.6 ms / p95 30 ms **with exactly-once disabled** (`27_E4` F4; CL-443) |
| Id-registry joins | Photon | an IdRegistry of the last N days; past N, "there is no way to detect duplicates" | 99.9999% joined within seconds, 100% within hours (`27_E4` F5; CL-444) |
| Snapshot + log interleave | DBLog | watermark-bracketed chunk selects interleave with the log without locks or stalls | — (`27_E4` F6; CL-445) |
| Flow control | Flink credits; Reactive Streams | credit-based backpressure per channel; busy/back-pressured/idle time per subtask | — (`27_E4` F7) |
| Queue scaling and backlogs | KEDA; AWS Builders' Library; SQS | scale on message count (in-flight included); backlogs are bimodal; measure first-attempt age; sideline old traffic; throttle producers inversely to backlog; standard queues duplicate and reorder; DLQ retention must exceed the source's | recovery from a 1 h outage needs double capacity for another hour (`27_E4` F8–F10; CL-446) |

**What the evidence says:** correctness should rest on positions and versions, not on messages; an id-set dedup works only inside its horizon; age, not depth, is the overload signal; and across planes, backpressure means admission control, not blocking (`27_E4` Verdict, §5).

### 2.6 Migration, schema evolution and removal

**Mechanism families** (`28_E5` F2–F8, §6):

| Family | Example | Mechanism | Lesson |
|---|---|---|---|
| Compatible-representation training | BCT (CVPR 2020); FastFill (ICLR 2023) | train a new model whose features compare with old ones; ordering matters in partial backfill | avoiding a backfill needs **training** (`28_E5` F2; CL-450) |
| Online asynchronous schema change | F1 (VLDB 2013) | delete-only → write-only → one reorganisation → public; at most two schema versions in use; leases bound skew | two live versions, one reorganisation (`28_E5` F3; CL-451) |
| Background schema updates | Spanner | backfill and validation below production priority; old schema versions kept to serve earlier reads; some constraints bite before validation completes | old versions live as long as an earlier read needs them (`28_E5` F4) |
| Atomic pointer swap between complete copies | Elasticsearch and Qdrant aliases | one atomic alias move; never points to both | build beside, switch atomically (`28_E5` F5) |
| In-place reindex | Vespa | resumable, speed-controlled, yields to feed; "a field's data can be in one state or another" | in place means mixed states (`28_E5` F5) |
| Online-migration practice | Stripe; Fowler's parallel change | dual write → switch reads → switch writes → remove; find the backfill set offline; dark-read comparison; expand → migrate → contract | the state names (`28_E5` F6) |
| Soft deletes and named roots | Delta deletion vectors; Iceberg tags and branches | deletion vectors are soft deletes; physical removal needs a purge rewrite plus vacuum; tags and branches retain snapshots, by default forever; write-audit-publish | every named root is a resurrection hazard (`28_E5` F7; CL-452) |
| Legal anchors | GDPR Art. 17, 19; 17 U.S.C. §512(d), (g) | erasure "without undue delay", "reasonable steps" for copies; notify recipients; §512(d) notices name references or links; §512(g) put-back after 10–14 business days | scope is what the basis names (`28_E5` F8; CL-453) |

### 2.7 Canonical numbers (literature and comparables; not ours)

| Quantity | Value | Source |
|---|---|---|
| Webtable host-clustered compression | 10:1 vs gzip 3–4:1 on HTML (2006, one version per doc) | `24_E1` F8; CL-412 |
| Haystack volume; f4 replication | ≈ 100 GB volumes, one disk op per read, ≈ 25% of photos deleted per year; f4 RF 3.6 → 2.8 or 2.1, hot→warm after ≈ a month | `24_E1` F7 |
| Parquet row groups | 512 MB–1 GB recommended | `24_E1` F3 |
| S3 per-prefix ceilings | ≥ 3,500 writes / 11,000 reads per second | `24_E1` F4 |
| GIR pricing (us-east-1) | $0.004/GB-month · $0.03/GB retrieved · $0.1 per 10k GET · 90-day minimum | `24_E1` F5; CL-411 |
| Orca · vLLM · Sarathi · DistServe | 36.9× · 2–4× · 2.6× · 7.4× / 12.6× | `26_E3` F7, F8 |
| Spot notice; Capacity Block ceiling | 2 min; 256 instances across blocks (= 2,048 H100s) | `26_E3` F11, F12 |
| MillWheel latency | 3.6 ms median, 30 ms p95, exactly-once off | `27_E4` F4 |
| Spanner change-stream retention | 1–30 days, default 7 | `27_E4` F2 |
| Backlog recovery | 2× capacity for another hour after a 1 h outage | `27_E4` F9 |
| Dagster partition guidance | ≤ 10⁵ per asset (soft) | `25_E2` F5 |

### 2.8 Classic failure modes

- **Zombie writers.** Put-if-absent alone lets a superseded committer win a race (`24_E1` F1, D3); a superseded consumer advances or rewinds a cursor (`27_E4` D3).
- **Positional misalignment.** A column patch computed at version v is wrong after compaction re-addresses the fragment; a GPU batch sorted by length and written positionally mislabels every row (`24_E1` §5.2; `25_E2` §5.3).
- **Presence as validity.** "A missing column reads as NULL", so a planner recomputes legitimate nulls forever or treats unfinished rows as answered (`25_E2` §5.2).
- **Incomplete keys.** An untracked input makes two different outputs share one key (Bazel's `/usr/bin` compiler, `25_E2` F4).
- **Frankenbuilds.** A deep key across a nondeterministic node pairs an output with a different sample of its input (`25_E2` F2).
- **Dedup past its horizon.** Photon discards anything older than N days (`27_E4` F5).
- **Bimodal backlogs.** Once arrival exceeds processing, recovery needs double capacity (`27_E4` F9).
- **Mixed-state reindex.** In-place reindex serves "one state or another" per document (`28_E5` F5).
- **Soft deletes believed physical,** and named roots that keep bytes "forever" (`28_E5` F7).
- **Auto-tiering under random reads,** which keeps every cold object "hot" (`24_E1` §5.3).
- **GPU starvation behind CPU stages,** the GIL case where A100s "would sit idle" (`26_E3` F2).

---

## 3. Exa's position (evidence-labelled, dated)

| Label | What | Date (publication / event; retrieved 2026-11-29/30) | Source |
|---|---|---|---|
| DISCLOSED | exa-d: "typed columns with declared dependencies"; derived columns "declare intent"; completeness tracked "at the granularity you want to update" as column presence in Lance fragment metadata, with no auxiliary tables; planning = "the difference between the ideal state … and the actual state"; "Backfills and incremental updates follow the same codepath"; Ray Data actors keep models warm; "new iterations of this framework" under way | 2026-01-13 | `25_E2` F1; `24_E1` F10; CL-417 |
| DISCLOSED | Skeleton: Cosmos crawl history (~700B rows, pruning started); Nebula content cache read "directly from S3 or S3 Express without having to duplicate the data"; 35 PB of Lance; a key-value store "as an index on top of our Lance tables" | event 2026-11-05 | `24_E1` F10; `01_A7` F15, F20 |
| DISCLOSED | Skeleton: nodes communicate through Lance files plus SQS; KEDA scales "based on how much pressure there is on the input side"; a redrivable DLQ; batches of 1,000–5,000 rows; ≈ 20 s of S3 routing latency through the graph; at-least-once delivery with Valkey idempotency checks, "close to 100% exactly once", no data lost "since July"; crawl → retrievable ≈ 3 min p50; "few-minute latency ingestion" while backfills run | event 2026-11-05 | `27_E4` F1; CL-439, CL-440 |
| DISCLOSED | Skeleton: model changes dual-write a new column, backfill the whole index on "up to 4,000 GPUs", validate, switch, stop writing, retire; "appends can still keep going"; failed fragments are repaired; non-retriable errors redriven; 35,000 pods for one backfill; first whole-index backfill < 1 week, then < 2 days; a "single-button process" is the aspiration | event 2026-11-05 | `28_E5` F1; CL-449 |
| DISCLOSED | Exacluster: 80 A100s (2021) and 144 H200s (2025), 350 TB NVMe; Flyte + KubeRay; "Kubernetes priority classes and resource quotas; urgent inference fine-tunes preempt batch preprocessing"; "scaling to thousands of spot GPUs is a configuration flag"; Alluxio over S3 | 2025-05-15 | `26_E3` F1; CL-427 |
| DISCLOSED | Highlights server: CPU pre-processing starved the GPUs under the GIL; a Rust rewrite quadrupled throughput (dated internal, lens only) | 2024-02-21 | `26_E3` F2 |
| DISCLOSED | Highlights run "for every request … (not cached!)" in "under 100ms" and are the substrate of `/answer`, Deep and Websets; Dynamic Highlights is "one forward pass" over concatenated results | 2026-04-22; 2026-08-28 | `26_E3` F3; CL-429 |
| DISCLOSED | EU: "inference, rerankers and highlights services all run on our own GPUs in Stockholm", "the same models", "no silent fallback to the US"; benchmark gap ≤ 3 pp | 2026-11-13 | `26_E3` F4; CL-428 |
| DOCUMENTED | robots.txt controls crawling, not indexing; noindex drops the page "after it next re-fetches it" | page last updated 2026-11-13 | `28_E5` F9 |
| INFERRED | Schema evolution follows column backfills over "partial schemas" | — | `28_E5` §6 |
| UNKNOWN | raw-payload format, cold-tier policy, purge mechanics (`24_E1` §6); Skeleton's commit protocol, state model and lineage (`25_E2` §6); serving pool layout, batching, lending, the source of the 4,000 GPUs (`26_E3` §7, F12); dedup horizon, docs→KE feed, cross-region transport (`27_E4` §6); erasure process, purge clocks, rollback windows, schema mechanics (`28_E5` §6) | — | as cited |

**Fidelity reading (Q-5/Q-21).** The disclosed *shape* is what we adopt: versioned columnar tables on object storage are the truth; a crawl-history table and an object-store content table; a KV index over tables; one engine for streaming and backfills; queues carry pointers, tables carry state; a shared GPU plane with priority preemption and burst; per-region read GPUs with the same models; dual-write → backfill → switch → retire for models (`24_E1` F10; `25_E2` F1; `26_E3` F1, F4; `27_E4` F1; `28_E5` F1). Three dating cautions: exa-d is described as superseded by Skeleton (CF-003; `25_E2` F1), so exa-d statements are dated lens only; Exa's "4,000 GPUs" is not reservable through the documented block mechanism (CF-083); and Exa's ≈ 3 min p50 is context, never our target (`27_E4`).

---

## 4. Our position

### 4.1 The platform on one page

```
OBSERVATION LAYER (E1)                                   DERIVATION (E2)                         PUBLICATION (G5, outside E)
 C4/C6 bodies ─▶ 64 MiB create-only payload packs ─▶ obs shard committer (S = 64; ≈ 1 s group commit;
                 (self-describing records, digest,     catalog CAS on epoch; the version log IS the outbox)
                  CRC; If-None-Match: *)                 │ pointer observation if digest = head (no payload, no derivation)
                                                         ▼ CT-149 doorbell (hint) · CT-074 version range (authority)
                                                     E2 planner: desired − actual, from fragment summaries (≈ 1.3 GB)
                                                         │ CT-135 work descriptors on CT-151 leased queues (per stage × class)
                                                         ▼
                                     G-CPU (fused CPU nodes) ─candidate (row ids)─▶ docs shard committer + accumulator
                                                         │   append (doc_key, obs_id) + CPU columns + FC-1 fragment, one commit
                                                         │   → content-head advance (L1c ends) · CT-150 FC-1 (7 d) → KE
                                                         ▼
                     MODEL PLANE (E3): write pool (home) EMB ≈ 221 · EXT ≈ 302 · CLS ≈ 17 GPUs; canary per batch
                                                         │   column patches → docs committer (binding condition a–d)
                                                         ▼
                                     CT-138 completion ranges ─▶ G5 P1 cut (hold ≤ 90 s for optional views) ─▶ release
 docs table: two-dimensional fragments, merge-on-read, stable row ids, OPEN → SEALED → COMPACTED; fast scalars in KV
 content packs per region; immutable content refs → hydration never depends on table versions
STORAGE TIERS (E1): S0 index RAM/NVMe (G) · S1 content cache · S2 KV ≈ 57 TB/copy · S3 standard ≈ 10.4 PB · S4 GIR 40.7 PB (days 30–180)
READ POOLS per region (E3): Q 3 · H 171 · L 60 (EU 3 · 30 · 12) over 3 failure domains; idle ≈ 114 GPUs lent to evictable classes
CONTROL: column registry + desired generations (CT-134) · model registry/model sets (CT-141, CT-144) · migration controller (CT-157)
         pressure register (CT-152) → C2/C4 admission · broadcast tables (CT-155) · replication stream + replicated cut (CT-154)
REMOVAL (E5 orchestrates, K3 owns bases): deny set first (RM1) → closure over 30 copy classes (CT-160, CT-161) → purge cycles
         riding compaction, forced by day 20 → receipts (CT-162) · PurgeLog on every restore (CT-163) · weekly canary purge
```

Sources: `24_E1` D2–D8; `25_E2` D1, D7–D9, D13; `26_E3` §4, D4, D6, D7; `27_E4` §3, D1, D2, D5, D6; `28_E5` D1, D9–D12; `Y2` §4.1.

**The ordering is load-bearing.**
- The CPU stage group runs *before* a document row version exists, and its commit appends the row together with its CPU columns and its FC-1 record. So the table never holds a row without its basic columns, and content-head freshness (L1c) never waits for a GPU (`25_E2` D9; `27_E4` D2).
- The GPU patches later. A GPU backlog delays only the vector view, and hold-then-degrade bounds that delay at H = 90 s for L1i (`27_E4` D6). §9.3 X-5 records where a tier declares the vector view required.

### 4.2 Decisions

The decisions are note decisions; ADRs are created later in the program. DI ids are the worksheet deltas they drive. Grouped by row:

**E1 — corpus storage**

| Decision | What | DI | Invariants |
|---|---|---|---|
| **E1 D1** | Two blob populations (payload packs, content packs) plus versioned tables (`obs`, `docs`, KE tables) are the only durable truth; every KV is derived and rebuildable. Rejected: all-KV (≈ $0.48M/month for document rows alone), blobs inline in tables | — | INV-1, INV-3 |
| **E1 D2** | Raw payloads as records in 64 MiB create-only packs; each record self-describing and independently compressed; one ranged GET per read. Rejected: one object per payload (≈ $0.93M/month in PUTs; 1.1×10¹² objects under the 128 KB tiering floor), native WARC, inline payloads | DI-239 | INV-1 |
| **E1 D3** | P-OBS as a per-shard group commit (≈ 1 s); the table version log is the outbox; commits fenced by a catalog CAS on `(table, expected version, committer epoch)` | DI-240 | INV-1, INV-3, INV-12, INV-16 |
| E1 D4 | Byte-identical refreshes commit pointer observations (`dedup_of`, a WARC-`revisit` analogue) within the representation; no global digest index at C0 (switch at > 10% cross-URL duplicate bytes) | — | INV-1, INV-24 |
| E1 D5 | `obs` = 64 shards × day partitions, url-sorted after compaction; the version index CT-017 is a derived KV (43.9 TB); expiry compacts rows to ≈ 80 B provenance stubs kept 400 days | DI-238 | INV-1 (amended), INV-5, INV-7 |
| **E1 D6** | The docs table is two-dimensional (column files on one row domain; vertical partitioning as the fallback), merge-on-read with stable row ids, OPEN → SEALED → COMPACTED, sharded by `H(doc_key)` with a cut record, fast scalars split into a KV narrow group. One embedding column writes 217 TB instead of rewriting 367 TB | DI-239, DI-240 | INV-2, INV-3, INV-11, INV-17, INV-51 |
| E1 D7 | Parsed content in content packs referenced by immutable refs; served set + heads per region; candidates home-only for 30 days; locators survive table compaction | DI-239 | INV-4, INV-10, INV-11 |
| **E1 D8** | Payload packs: standard for 30 days, then GIR-class by **explicit lifecycle**, not auto-tiering; switch to Standard-IA above ≈ 320 Snapshot QPS; host-clustered recompression gated on measurement | DI-235, DI-236, DI-237 | INV-1 (cost only) |
| E1 D9 | GC by mark-and-sweep from registered roots (CT-132), ≥ 48 h safety delay, generational carry-forward into survivor packs; table versions kept 24 h; pins never hold table versions | DI-240 | INV-1, INV-4, INV-5, INV-11 |
| E1 D10 | Purge: suppress first, logical delete, batched pack rewrite (once per cycle), version expiry, vacuum, verify every copy class; crypto-erasure is the evolution path | DI-241 | INV-4, INV-52 |
| E1 D11 | Home region holds everything; read regions hold served-set content packs and heads; Snapshot home-only; raw history not replicated cross-region at C0; WARC 1.1 for interchange only | — | INV-4, INV-10 |

**E2 — typed derived-column dataflow**

| Decision | What | DI | Invariants |
|---|---|---|---|
| **E2 D1** | A thin control layer over the table (registry, in-table bindings and summaries, planner, per-shard commit authority); engines sit below. Rejected: orchestrator-held state (5.1×10⁶ cells), stream processors with 2PC sinks, Percolator per-row transactions | — | INV-2, INV-3, INV-16 |
| E2 D2 | Typed `ColumnDef`s; static + recorded dynamic dependencies (`applied_components`); predicates → `NOT_REQUIRED`; three node kinds (row-local, aggregate, external); stage groups G-CPU, G-EMB, G-RICH, G-AGG, G-LLM; acyclic | DI-245 | INV-2, INV-56 |
| **E2 D3** | `artifact_key = H(definition digest, identities of immediate input values, declared context)`; never `obs_id`; gated reuse is a recorded `CARRIED` against a reference; never deep keys | — | INV-2 (refined), INV-24, INV-55 |
| **E2 D4** | Closed state set per (row, column): `NOT_REQUIRED`, `MATERIALISED`, `VALID_NULL(reason)`, `CARRIED`, `FAILED_RETRYABLE`, `FAILED_TERMINAL`; pending = no binding at a desired generation; ≈ 17 B/row/column (≈ 25.5 TB) | DI-245, DI-246 | INV-53, INV-3, INV-8, INV-15 |
| **E2 D5** | Generations: commit ≠ activation; ≤ 2 desired generations (`serving`, `building`); a binding condition (a)–(d) at commit; late results stored as inactive candidates; rollback mints a new generation and reuses only previously *selected* artifacts | — | INV-12, INV-11, INV-6 |
| **E2 D6** | Every trigger is "desired key ≠ bound key"; a mandatory impact plan (CT-139) before `shadow → building`; claims gated on the exact claim projection (−20 to −50% of `ke_docs_per_day`) | DI-244, DI-247 | INV-24, INV-6, INV-2 |
| E2 D7 | One planner diff for event-driven and state-driven triggers; logical `work_id`s; priority classes; summary-level validation in steady state; token buckets against planner storms | — | INV-2, INV-16 |
| **E2 D8** | One fenced commit authority per shard with an accumulator; validates generation, digest, input keys, row-id alignment, coverage, slot dedup, removals; `op_id = H(work_id, generation, assembly digest)` | — | INV-16, INV-12, INV-54, INV-13 |
| E2 D9 | Streaming lane: G-CPU appends the row with CPU columns, G-EMB patches; sealing classes (`blocking`, `late`); metadata-only path to the KV; parse runs on 70,602/s, not 88,459/s | DI-243, DI-246 | INV-11, INV-3, INV-24 |
| E2 D10 | Aggregates in side tables versioned by cut; per-row projected values published as diffs (backdating); stable identities (canonical `doc_key`, tier value) | — | INV-2, INV-17, INV-56 |
| E2 D11 | Determinism classes: `deterministic` (sampled recompute audit 10⁻⁴), `numeric_equivalent` (certified runtimes only), `stochastic` (first selected output final) | DI-246 | INV-2, INV-5, INV-55 |
| E2 D12 | Lineage: the row is the trace; explicit storage only for dynamic parts; backward O(1), forward over summaries; run events OpenLineage-shaped | — | INV-5 |
| E2 D13 | Readiness = per-row completeness per view from version ranges, never a watermark; agreement by artifact equality; purged rows terminal | — | INV-3, INV-11, INV-4, INV-13 |

**E3 — batch GPU and the model-serving plane**

| Decision | What | DI | Invariants |
|---|---|---|---|
| **E3 D1** | One plane, read pools (per region) and write pools (home), plus burst and archive; a whole GPU has one owner pool; movement only by lending | — | INV-57, INV-10 |
| **E3 D2** | CT-016 is one envelope with typed profiles (`encode`, `score`, `highlight`, `classify`, `generate`); deadline → queue timeout; criticality → priority; `DEADLINE_UNMEETABLE`, `OVERLOADED_DONT_RETRY`; never retries internally; hedge only `encode`; never substitutes | DI-255 | INV-58, INV-8, INV-6, INV-5 |
| E3 D3 | Content-addressed model artifacts mirrored per region; deployment ≠ activation; model sets `M` (CT-144) bound in the read set; regional readiness (CT-145) gates G5 P3; archive deployment for pins | DI-256 | INV-11, INV-12, INV-59 |
| **E3 D4** | Read sub-pools Q/H/L (LC conditional) over three failure domains; heavy batches ≤ 2 executions; 279 provisioned (234 + 45) vs B2's 270; headroom 0.6 justified by losing one of three domains → 0.9 | DI-248 | INV-57 |
| E3 D5 | Read GPUs in rotation run no write work; model calls never cross regions; unpinned failover is request-level | — | INV-10, INV-11 |
| **E3 D6** | Write classes `fresh-embed` > `fresh-extract` > `meta` > `dual-write` > `repair` > `backfill` > `shadow`; fresh classes provisioned at peak with reserved shares (≈ 540 GPUs; 388–479 with claim gating); ≤ 60 s work items; outputs by stable row id | DI-249 | INV-16, INV-54, INV-6, INV-24 |
| **E3 D7** | Lending: ≈ 114 idle primary read GPUs (≈ 2,740 GPU-h/day) run `repair`/`backfill`/`shadow` only, batches ≤ 32,768 tokens, reclaim ≤ 1 s soft / 2 s hard; lent cap ≤ 60% | DI-250 | INV-57 |
| **E3 D8** | Migrations: a 2,048-GPU Capacity Block for 4 days + spot + lending; drain on notice; fresh never on spot or block | DI-252, DI-253 | INV-6, INV-12, INV-16 |
| E3 D9 | Claim extraction: continuous batching, chunked prefill, prefix caching (load-bearing: an uncached 400-token prefix adds ≈ 1,718 GPU-h/day), structured output; no disaggregation for batch | DI-251 | INV-2, INV-55, INV-6 |
| E3 D10 | Backpressure: queue age flows to the planner and to C2 admission (discovery first); accepted observations never dropped | DI-257 | INV-16, INV-7 |
| E3 D11 | Same digests per region, per-region certificates; no write pool outside home until C3 | — | INV-10, INV-11, INV-59 |
| E3 D12 | Every GPU-second has an owner (CT-148); batch reservations pause at 1.5× | — | INV-6, INV-16 |
| E3 D13 | A canary row in every write batch; quarantine after 2 failures in 10 min; certificates expire on any runtime change; drift monitors; 10⁻⁵ cross-GPU audit | — | INV-60, INV-2, INV-5 |
| E3 D14 | I4 owns LLM routing policy; E3 owns the envelope, metering, compliance enforcement and self-hosted backends; external providers stay the default (Q-30) | — | INV-6, INV-10, INV-8, INV-58 |
| E3 D15 | Hardware class is a runtime field; a second class only on measured $ per 10⁶ outputs at equal quality | — | INV-11 |

**E4 — change propagation and the fresh lane**

| Decision | What | DI | Invariants |
|---|---|---|---|
| **E4 D1** | The change log is each shard's committed version history; notifications are doorbells (CT-149); every consumer also polls every 5 s | DI-261 | INV-3, INV-61, INV-16 |
| **E4 D2** | Keyed feeds (FC-1 first) written as fragments **inside the producing commit**; contiguous seq; `emitted_through_v` heartbeats; partition lineage on reshard; own retention via roots (7 days); an optional `reobserve` op | DI-260 | INV-13, INV-16, INV-4, INV-14 |
| **E4 D3** | Exactly-once effects in preference order: positional (position in the effect's commit) → versioned (apply-if-newer) → id registry (horizon ≥ replay horizon) → external (outbox + event id); cursor CAS on consumer epoch | — | INV-16, INV-12, INV-13, INV-62 |
| E4 D4 | Order per shard by version, per partition by seq, per key by a logical version; `doc_gen` assigned by the docs committer; apply-if-newer under W1; co-partitioning `obs` and `docs` recommended | — | INV-13, INV-7, INV-11 |
| E4 D5 | Per-(stage group, class) leased queues; heartbeats; quarantine after 5 attempts with redrive through the planner; sidelining after 600 s; scaling on backlog work-seconds and first-attempt age | DI-263 | INV-16, INV-12, INV-3, INV-6 |
| **E4 D6** | The hop budget (L1i ≈ 115 s p50, ≈ 5–6 min steady p99); hold-then-degrade with H = 90 s; the fresh class as a bounded strict priority (≤ 10% of a stage) | DI-258, DI-262, DI-264 | INV-11, INV-3, INV-7, INV-17 |
| **E4 D7** | Three edge kinds; a pressure register (CT-152) with GREEN/AMBER/RED/BLACK; one ladder: multiplicative decrease, additive increase; discovery shed first; never drop accepted work; cross-stack consumers never throttle producers | DI-259, DI-261 | INV-63, INV-64, INV-6, INV-8 |
| E4 D8 | Four replay horizons; `RESYNC_REQUIRED` = cut snapshot + tail with version-monotone merge; DBLog-style chunks for non-table sources | DI-263 | INV-4, INV-2, INV-14, INV-61 |
| E4 D9 | Replication stream: per-shard version order, objects before metadata, a replicated cut per region; agnostic to G5's transport choice | DI-265 | INV-3, INV-10, INV-12, INV-4 |
| E4 D10 | Broadcast class for control tables: epoch snapshots + deltas; deny set fail-closed at `D_max` = 10 min, registries fail-static | — | INV-4, INV-12, INV-10 |
| E4 D11 | Outbox + fenced relay for stores outside the substrate (job store, usage, release registry, removal service, KE commit log) | — | INV-16, INV-12, INV-13 |
| E4 D12 | Per-version propagation stamps (CT-156), per-hop mergeable histograms, first-attempt age, canary pages | — | INV-5, INV-7, INV-8 |

**E5 — migrations, repair, schema evolution and removal**

| Decision | What | DI | Invariants |
|---|---|---|---|
| **E5 D1** | One fenced migration controller; one state machine `proposed → expanding → backfilling → verifying → cutting_over → baking → contracting` for every meaning-changing change; ≤ 2 live versions; a residue metric per migration | — | INV-12, INV-16, INV-65, INV-66, INV-6 |
| **E5 D2** | Four cutover modes by coupling class: atomic (space- or analyser-bound, or global), convergent (row-independent), bucket-atomic (KE assertion sets), aggregate-diff (side tables) | — | INV-11, INV-65, INV-3 |
| **E5 D3** | The re-embed runbook: dual-write from C0; T0 → T1 → T2 with staged gates; parity; per-region atomic switch, T2 by per-replica rolling swap; ≈ $1.55M, ≈ 8.2 days | DI-266…270 | INV-11, INV-3, INV-12, INV-65, INV-6 |
| E5 D4 | A tiered bake (T0 + T1 for 72 h, ≈ $49k); rollback inside it is one release; after contract it is a forward migration | DI-266 | INV-12, INV-11, INV-65, INV-4 |
| E5 D5 | View-family locks; affected-set fences; priority `fresh` > `dual-write` > `repair` > `backfill` > `shadow`; budgets; about one full re-embed per month | — | INV-66, INV-6, INV-2 |
| **E5 D6** | Repair = contain (`revoked`) → scope (forward lineage, current rows) → materiality (CPU recompute) → repair → downstream (KE withdrawal `extractor_defect`) → verify; history never reprocessed | — | INV-2, INV-5, INV-69, INV-53, INV-8, INV-13 |
| E5 D7 | Schema evolution: additive = metadata-only; semantic = expand → migrate → contract; contract only when no consumer declares the old version and its oldest live root has expired; no new behaviour before cutover | — | INV-66, INV-1, INV-18, INV-14 |
| E5 D8 | Identity-policy migrations: derived suppressions committed and acknowledged before the policy pointer moves; derive-on-sight at intake for legacy keys; no clear-text escrow | — | INV-67, INV-4, INV-1 |
| **E5 D9** | A copy-class registry of 30 classes with mechanism, max residence and verification; content-bearing TTL classes ≤ 28 d | DI-274 | INV-68, INV-52, INV-4 |
| E5 D10 | The removal closure: scope → keys → observations → documents (every generation, carried successors) → segments → KE → job outputs → caches; never beyond what the basis names | — | INV-68, INV-4, INV-5, INV-9, INV-15 |
| **E5 D11** | Purge cycles every 3.5 days; ride natural compaction; force only segments not compacted by D_force = day 20; substitutes only on the expedited path (≤ 72 h); PurgeLog replayed before any restore serves | DI-272, DI-273, DI-276 | INV-4, INV-68, INV-12 |
| E5 D12 | Verification: per-class, per-region receipts; logical, physical and temporal checks; weekly canary purges | DI-275 | INV-68, INV-52, INV-8 |
| E5 D13 | Backfills and repairs skip suppressed keys; every generation in purge reach; expand reaches removals first; rollbacks carry current overlays and never reuse purged or revoked inputs | — | INV-4, INV-68, INV-69, INV-12 |

### 4.3 The eight patterns the five notes converged on

1. **The commit is the only atomic act, and it is the outbox.** Object stores are atomic per key (`24_E1` F4), so the shard group commit carries rows, `op_id`, fragment summaries and feed fragments together (`24_E1` D3; `25_E2` D8; `27_E4` D2). Messages are doorbells; positions over version histories are the authority (INV-61). The broker becomes optional latency infrastructure, so its at-least-once and reordering behaviour costs nothing (`27_E4` §5.1).
2. **Logical keys cross versions; physical addresses never do.** `obs_id`, `(doc_key, obs_id)` + stable row id, `artifact_key`, `doc_gen` are forever. `(fragment, offset)` and `(pack, offset)` are valid in one generation only and always travel with their logical key (INV-51; `24_E1` §3; `25_E2` §3 three-identities table). Hydration therefore goes through immutable content refs, so table compaction and table-version expiry never break a pinned release (`24_E1` D7, D9).
3. **Keys over values make the system minimal.** Artifact keys hash the identities of the values read, so a byte-identical refresh costs nothing and an unchanged projection stops the cascade (INV-24, INV-55; `25_E2` D3). The same rule makes repairs cheap (`28_E5` §5.3), makes the claim line move (`25_E2` §5.5), and makes overlapping migrations correct in any order (`28_E5` D5).
4. **Every publication is one fenced, forward-only pointer.** The catalog CAS on committer epoch (`24_E1` D3), the desired-generation register (`25_E2` D5), cursor CAS on consumer epoch (`27_E4` D3), model-set activation through manifests (`26_E3` D3) and the migration controller's state CAS (`28_E5` D1) are one pattern (INV-12). Rollback is always a forward move: a new generation (`25_E2` D5), a forward release (`28_E5` D4), a forward migration after contract.
5. **At most two live versions, everywhere.** Two desired generations per column (`25_E2` D5), two live versions per schema, space or format (`28_E5` D7, after F1's online schema change, `28_E5` F3), and readers that cover every version a live root can reach (INV-66).
6. **Price before spend, and own every unit.** Impact plans before activation (`25_E2` D6), reservations per migration (`28_E5` D5), usage records per GPU-second (`26_E3` D12), and capacity plans inside impact plans (REQ-E3-22) all make INV-6 concrete. A whitespace fix must not become a $1.25M re-embed (`25_E2` Verdict 6); a whole-history re-parse is a ≈ $1.2M operator-approved event (`24_E1` D8).
7. **Fail loud with explicit states.** `VALID_NULL` vs pending vs `FAILED_*` (`25_E2` D4), refusal codes instead of substitutes (`26_E3` D2), residue metrics that block "done" (`28_E5` D1), purge receipts per class (`28_E5` D12), `hold_expired` stamps (`27_E4` D6) and `RESYNC_REQUIRED` (`27_E4` D8) are INV-8 made machine-checkable.
8. **Read-time authority, physical hygiene clock.** The deny set suppresses within RM1 ≤ 15 min and is the correctness authority; physical purge rides compaction to RM2 ≤ 30 days (`28_E5` §5.5). Backpressure likewise acts on admission, never on accepted work (INV-63), and the GPU is kept off the L1i critical path by hold-then-degrade (`27_E4` §5.4).

### 4.4 System-shape consistency check (Q-21)

| Shape element (HLD v1) | Stream E's placement | Consistent? |
|---|---|---|
| Observation layer: immutable, P-OBS "payload put-if-absent → metadata + outbox in one commit → ack", version index CT-017, 180-day payloads cold after 30 days (`Y2` §4.1, W3) | packs written create-only, then one shard commit whose version log is the outbox (`24_E1` D2, D3); per-representation digest equality instead of a global put-if-absent (D4); version index as a derived KV (D5); GIR-class after 30 days (D8) | **yes, refined**: P-OBS's "put-if-absent by digest" becomes create-only packs + head-digest equality (`24_E1` D4 outline delta); the cold mechanism changes, the price does not (CF-079) |
| One table/dataflow substrate: "parse → extract → classify → passages → embed → features", one engine for appends and backfills, outbox + change feeds, migrations and purges (E5) (`Y2` §4.1) | a typed DAG with three node kinds and five stage groups (`25_E2` D2); one planner diff (D7); in-commit feeds (`27_E4` D2); one migration controller (`28_E5` D1) | **yes, extended**: the linear chain becomes a DAG; matches Exa's typed column graph and one code path (CL-417) |
| Shared model-serving plane, read pool per region, write pool home region, owner unassigned (`Y2` §4.1, §4.2; G1 item C5) | E3 owns it (Q-38 C5); read sub-pools per region, write pool home only, lending between them (`26_E3` D1, D7, D11) | **yes**; resolves R6. Matches Exa's per-region GPUs and "same models" (CL-428) |
| Content store: object store + NVMe cache, heads, rerank and hydration by `obs_id` (`Y2` §4.1, R7, R8) | content packs per region, immutable refs, 5% NVMe cache keyed by content version (`24_E1` D7) | **yes**. Matches Nebula's object-store-resident content table in shape (CL-007 via `24_E1` F10) |
| W4 "re-embed only new or changed docs (simhash gate, REQ-B2-08)" | value keys plus a recorded `CARRIED` gate against a reference; claims gated on the exact projection (`25_E2` D3, D6) | **yes, extended** to claims (CF-081) |
| W5 "document-table cut `V_n`" | realised as the cut record CT-130 (`24_E1` D6(5)) | **yes** |
| E1 hop "FC-1 over every processed document, before selection; per-doc generation order; in-band withdraw; 7-day retention; `RESYNC_REQUIRED`" | in-commit feed fragments with `doc_gen`, heartbeats, lineage; resync = cut snapshot + tail (`27_E4` D2, D4, D8) | **yes**; adds an optional `reobserve` op (CF-087) |
| G5 publication P1–P7, per-document agreement, optional views drop old entries immediately (`Y2` §7; `14_B3` D6) | P1 consumes CT-138 completion ranges (`25_E2` D13); hold-then-degrade H = 90 s (`27_E4` D6) | **yes, refined** (CF-089; see §9.3 X-5) |
| Regions: "ship rows, rebuild segments" vs B3's segment replication (R2) | ordered version shipping with a replicated cut, agnostic to G5's choice (`27_E4` D9) | **consistent with both sides of R2** |
| K3 removal service (E5 purges); deny set to every enforcement point | E5 orchestrates closure, cycles, receipts, PurgeLog; deny set rides the broadcast class (`28_E5` D9–D12; `27_E4` D10) | **yes**; E5 adds the copy-class registry and the PurgeLog as new boxes inside the substrate |

**Conclusion.** Stream E adds no stack and no new arrow class. It fills the substrate, observation-layer, content-store and model-plane boxes, and it adds control objects HLD v1 drew only as text: the column registry and desired-generation register, the model registry and model sets, the migration controller, the pressure register, the broadcast class, the copy-class registry and the PurgeLog.

### 4.5 First-principles internals (Q-5)

None of the following is disclosed by Exa. Each is a first-principles choice with compared alternatives in the notes:
- the pack record format and key scheme (`24_E1` D2); the catalog-CAS fence (D3); per-representation dedup (D4); the stub (D5); the fragment lifecycle and conflict matrix (D6); content packs and refs (D7); the tier table and its switch conditions (D8); root-based GC with carry-forward (D9);
- the state set, the key rule, the binding condition, the impact plan, sealing classes, determinism classes, implicit row lineage (`25_E2` D3–D13);
- sub-pools and their batch policies, three failure domains, lending, the block-based migration plan, the canary row, the model set and readiness report (`26_E3` D3–D13);
- doorbells over version logs, in-commit feeds, the P/V/R/X consumer classes, hold-then-degrade, the bounded fresh class, the pressure register and AIMD ladder, the four replay horizons (`27_E4` D1–D10);
- the migration state machine, the four modes, the staged gates and tiered bake, the `revoked` state, the copy-class registry, the closure, D_force, the PurgeLog, canary purges (`28_E5` D1–D13).

Exa's disclosed mechanisms are used only for comparison: Lance fragments with partial schemas, column presence as completeness, Ray Data actors, SQS + KEDA + DLQ, Valkey idempotency checks, owned clusters with spot burst, and the 4,000-GPU dual-write.

---

## 5. Contracts & invariants touched

### 5.1 Contracts produced (all `proposed`)

| CT | Name | Producer → consumers | Semantics in one line |
|---|---|---|---|
| CT-129 | Blob read `get(ref)` (CT-E1-1) | E1 → H5, C6, E2, D1, Snapshot, K1 | `ref = {pack_id, offset, length, codec, digest}`; digest-verified, fail-closed; re-resolved by `obs_id` after a move |
| CT-130 | Table cut record (CT-E1-2) | E1 → G5, E2, E4, D3, F2, K1 | one committed version per shard + definition-set digests; fenced, forward-only; realises `V_n` |
| CT-131 | Table commit operation (CT-E1-3) | E1 → E2, E4, E5 | append, delete-mask, column-patch, rewrite, schema-add, expire, purge; `op_id` + epoch; the D6 conflict matrix |
| CT-132 | Retention root registration (CT-E1-4) | G5, H2/J, F5/I3, K3, K1 → E1 | GC never collects a byte reachable from a live root |
| CT-133 | Purge execution + receipt (CT-E1-5) | E5/K3 → E1 | idempotent on `purge_id`; composed by CT-162 |
| CT-134 | Derived-column registry + desired-generation register (CT-E2-1) | E2 → planners, E3, G5, FC-1, K1, K2, E5 | `ColumnDef` + `{serving, building?}` per column by fenced CAS; lifecycle `draft → shadow → building → serving → retired` (+ `revoked`, CF-093) |
| CT-135 | Work descriptor (CT-E2-2; realises DI-071) | E2 → E3, E4 | logical `work_id`, per-lease `attempt_id`, base version, row range, expected input keys, class, budget owner |
| CT-136 | Candidate output (CT-E2-3) | workers → shard commit authority | create-only column file + sidecar; per-row `{stable_row_id, obs_id, state, artifact_key}`; positional-only is invalid |
| CT-137 | Binding and fragment summary (CT-E2-4) | E2 (in tables) → G5, FC-1, E5, K2 | `(state, artifact_key)` per row and column; per-fragment state counts and applied components |
| CT-138 | Derivation completion (CT-E2-5) | E2 → G5 P1, FC-1, E1 head advance, K2 | per committed version range, the rows whose view completeness changed |
| CT-139 | Impact plan (CT-E2-6) | E2 → control plane, budget ledger, K4, E5 | affected rows by tier, projection-change fractions, GPU-h, $, wall time, dual-write overhead |
| CT-140 | Lineage query + run events (CT-E2-7) | E2 → E5, K2, K3, F2/F4, K1 | backward O(1) from a read-set token; forward over summaries then rows |
| CT-016 | Model gateway (owner E3) | E3 → H1, H4, H5, C6, D1–D3, E2 workers, F2, I4 | one envelope; typed profiles; refusal codes; no substitution |
| CT-141 | Model registry entry (CT-E3-1) | E3 → G2, H4, H5, F2, D1–D3, E2, K1, K3 | `model_id = H(weights, tokenizer, config)`; licence-gated; mirrored per region |
| CT-142 | Serving profile (CT-E3-2) | E3 → callers, K4 | task, template, truncation, token-budget batching, engine class, hardware classes |
| CT-143 | Runtime descriptor (CT-E3-3) | E3 → G2 certificates, E2 bindings, K1 | hash of engine, kernels, dtype, hardware, driver, pooling, padding |
| CT-144 | Model set `M` (CT-E3-4) | E3 (+ G2/H4/H5 choices) → G5 manifest, H2 read set, K1 | `model_set_id` over roles; CT-066 gains `model_set_id` |
| CT-145 | Regional readiness report (CT-E3-5) | E3 → G5 P3, H2, K2 | `servable ∧ floor_met` per region and `M` |
| CT-146 | Batch execution contract (CT-E3-6) | E3 workers ↔ E2 | CT-135 in, CT-136 out with `runtime_cert_id` and canary result |
| CT-147 | Pool pressure (CT-E3-7) | E3 → E2 planner, C2, K2 | oldest queued age per class; composed into CT-152 |
| CT-148 | GPU usage record (CT-E3-8) | E3 → I4 ledger, K4, K2 | idempotent per call or `(work_id, attempt_id)`; internal accounting, not billing |
| CT-149 | Commit announcement / doorbell (CT-E4-1) | every shard committer → positional consumers | `(v_prev, v_now, op summary, lane mix)`; a hint, never the authority |
| CT-150 | Keyed feed log (CT-E4-2) | owning committer → feed consumers | in-commit fragments, contiguous seq, `emitted_through_v`, lineage; realises FC-1 |
| CT-151 | Work-queue contract (CT-E4-4) | E4 → E2, E3 | per (stage group, class), leased, heartbeats, quarantine, first-attempt age |
| CT-152 | Pressure register (CT-E4-5) | E4 → C2, C4, E2, E3, G5, K2 | per (stage, class, region) age, backlog work-seconds, utilisation, level |
| CT-153 | Outbox relay (CT-E4-6) | I4, J1, G5, K3, F5 stores → consumers | state + outbox row in the store's own transaction; fenced relay; stable event ids |
| CT-154 | Replication stream + replicated cut (CT-E4-7) | home → read regions; G5, E1, H5 | objects before metadata, per-shard version order |
| CT-155 | Broadcast table (CT-E4-8) | K3, J1, E3, H1, E2 control tables → enforcement points | epoch snapshots + deltas; fail-closed or fail-static |
| CT-156 | Propagation stamps (CT-E4-9) | every hop → K2 | `t_fetch … t_act[region]`, ≈ 32 B per version |
| CT-157 | Migration record (CT-E5-1) | E5 controller → E2, G5, E3, K1, K2, K4, J | kind, mode, targets, impact plan, C0, gates, per-region cutover, bake, contract |
| CT-158 | Migration events (CT-E5-2) | E5 outbox (via CT-153) → as CT-157 | at-least-once, stable event ids |
| CT-159 | Repair order (CT-E5-3) | E5 → E2, F2/F4, K1, K2 | defect predicate, containment, scope, materiality, KE withdrawal basis |
| CT-160 | Removal closure (CT-E5-4) | E5 → purge executors, K3 | per-class work lists; `related_scopes` suggestions only |
| CT-161 | Copy-class registry (CT-E5-5) | E5 schema; owners register → K3, K2, static check | 30 classes with mechanism, residence, verification; generalises INV-52 |
| CT-162 | Purge plan and receipt (CT-E5-6) | E5 → K3, K2, audit | per class and region; composes CT-133 |
| CT-163 | PurgeLog (CT-E5-7) | E5 → every restore and replay path | hashed purged keys, replayed before serving |
| CT-164 | Derived suppression request (CT-E5-8) | E5 → removal service (CT-071) | idempotent; CT-B3-07 unchanged |
| CT-165 | Schema version register (CT-E5-9) | E5 ↔ producers and readers | ≤ 2 live versions, readers, oldest live root |

### 5.2 Contracts refined or consumed

- **CT-017** version index: a KV `(url_key, t_fetch desc)` derived from `obs`, with an applied-version watermark that Snapshot reads at (`24_E1` D5).
- **CT-074** `ObservationCommitted`: the message is a pointer to a committed version range, and the version log is the replay authority (`24_E1` D3); E4 adds `lane_hint` per row and `lane_mix` per commit (`27_E4` §2).
- **CT-068** FC-1: emission gated on the FC-1 column set's artifact keys; the record carries `doc_gen` and the `claim_input` key; optional `reobserve` op (`25_E2` D13; `27_E4` D2).
- **CT-073** change-feed cursor: refined by CT-E4-3 into internal cursor rows with epoch CAS and an opaque, MAC'd, region-bound external token (`27_E4` §2).
- **CT-066** release manifest: names column generations per view (`25_E2` D5) and one `model_set_id` (`26_E3` §2); registers itself as a retention root (`24_E1` §2).
- **CT-071** deny set: consumed everywhere; the purge precondition is RM1 acknowledgement (`24_E1` D10; `28_E5` D11); it rides the broadcast class (`27_E4` D10).
- **CT-065** read set: its `M` gains a serving obligation (INV-59; `26_E3` D3).
- **CT-064** capacity worksheet: the deltas DI-235…276 (§6).
- G5's CT-G5-04 compaction plans gain a purge-deadline field; I4 maintains a citation index for the closure (`28_E5` §Contracts, proposed to G5 and I4).

### 5.3 Invariants

**Proposed (all `candidate`, X2 to ratify):**

| INV | Note id | One line |
|---|---|---|
| INV-51 | INV-E1-a | Physical addresses stay local to the version or pack generation that minted them and always travel with their logical key |
| INV-52 | INV-E1-b | Purge completeness: every copy class is registered and enumerated in the receipt (generalised by E5 to every class holding derived bytes) |
| INV-53 | INV-E2-a | Presence ≠ validity: consumable only if the state is valid, the generation desired and the key equals the derived key |
| INV-54 | INV-E2-b | Alignment by identity, never by position |
| INV-55 | INV-E2-c | Keys from immediate inputs; no terminal-input reuse across non-deterministic nodes |
| INV-56 | INV-E2-d | The derivation graph is acyclic; feedback only through new observations at a later cut |
| INV-57 | INV-E3-a | Read isolation: in-rotation capacity ≥ floor and ≥ demand ÷ 0.6; lent GPUs are never fresh and are reclaimed within one bounded batch |
| INV-58 | INV-E3-b | No silent model substitution |
| INV-59 | INV-E3-c | Bound model sets are served in region; pinned `M` keep an archive deployment |
| INV-60 | INV-E3-d | Canary-verified batch outputs |
| INV-61 | INV-E4-a | A notification is never the authority |
| INV-62 | INV-E4-b | Dedup horizons cover every source's replay horizon plus redelivery delay |
| INV-63 | INV-E4-c | Backpressure never drops accepted work |
| INV-64 | INV-E4-d | No upstream coupling across stacks or regions |
| INV-65 | INV-E5-a | Serving completeness during change: one complete generation (atomic) or per-row valid generations (convergent) |
| INV-66 | INV-E5-b | Two live versions; readers cover every version reachable from a live root |
| INV-67 | INV-E5-c | Migrations never shrink removal coverage |
| INV-68 | INV-E5-d | Removal closure: within RM2 no registered class holds bytes derived from a purged input; nothing re-materialises them |
| INV-69 | INV-E5-e | Revocation: revoked artifacts are never bound, reused or published |

**Refined (proposed text in the register, X2 to ratify):**
- **INV-1** gains a second permitted change, policy expiry to an ≈ 80 B provenance stub kept ≥ the longest dependent retention (400 days vs KE evidence 365). This closes CF-049 and HLD v1 R3 (`24_E1` D5, D9).
- **INV-2**'s key becomes `H(definition digest, identities of the immediate input values read, declared context)`, never `obs_id` (closes CF-072; `25_E2` D3).
- **INV-11**: per-document agreement holds when each view's artifact key equals the key derived for (d, o); `CARRIED` views agree under `36_G2`'s text (`25_E2` D13).
- **INV-13**: per-key versions are assigned by the single writer of the key's shard; reshards preserve order by partition lineage (`27_E4` D4).
- **INV-16**: every transported edge declares a consumer class, an effect key and a position rule (`27_E4` D3, §2 edge register).
- **INV-4, INV-10, INV-12** are extended in reach: removal reaches KV prefix caches and every generation (`26_E3` D9; `28_E5` D13); model calls never cross regions (`26_E3` D5); rollback after contract is a forward migration (`28_E5` D4).

**Confirmed with mechanism:** INV-3, INV-5, INV-6, INV-7, INV-8, INV-9, INV-14, INV-15, INV-17, INV-18, INV-24 (`24_E1` §Invariants; `25_E2` §9; `26_E3` §9; `27_E4` §9; `28_E5` §9).

---

## 6. Numbers (design point Q-23; units and populations explicit)

### 6.1 Populations

| Population | Value | Unit | Source |
|---|---|---|---|
| Successful fetches | 88,459/s (7.64×10⁹/day): discovery 28,935/s, refresh 59,491/s | fetches | `success_per_day`; `25_E2` §0 |
| Observation rows committed | 7.84×10⁹/day ≈ 90,741/s (E1) · 90,774/s (E4, a different worksheet id; rounding) | rows (successes + vendor rows) | `obs_rows_per_day`; `stage_observation_commits_per_s` |
| Payload-bearing observations (G-CPU input) | 70,602/s = 6.10×10⁹/day ≈ 1,103/s per docs shard | observations | `payload_rows_per_day`; `25_E2` §0 |
| Byte-identical refreshes (pointer observations) | 17,847/s (30% of refreshes) | observations | `identical_refresh_fraction`; `24_E1` D4 |
| Carry-forward refreshes (bytes changed, embed gate unchanged) | 26,771/s (45% of refreshes) | docs | `25_E2` §0 |
| New + changed docs embedded (L1i population) | 20,668/s = 1.79×10⁹/day | doc versions | `stage_embed_docs_per_s` |
| Metadata-only touches | 44,643/s | docs | `stage_index_touch_per_s` |
| Served docs T0 / T1 / T2 | 2×10⁹ / 8×10⁹ / 9×10¹⁰ | docs | `served_t0…t2` |
| History stock (180 days) | 48.9 PB; 1.10×10¹² payload versions; 1.41×10¹² rows | bytes; versions; rows | `history_bytes`, `history_payload_rows`, `history_rows` |
| Indexed vectors | 1.06×10¹¹ → 217 TB at fp16, 1024-d | vectors | `vectors_total` |

**Unit trap (from all five notes):** 88k fetches/s ≠ 70.6k payload-bearing observations/s ≠ 20.7k embedded docs/s ≠ 8.8k extracted docs/s ≠ 128 shard commits/s; 1.41×10¹² rows ≠ 1.10×10¹² payload versions ≠ 10¹¹ served docs; 10⁶ removed URLs/month ≠ 10⁷ removed observation records (`24_E1`; `25_E2`; `26_E3`; `27_E4`; `28_E5`).

### 6.2 Storage (E1)

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Payload ingest | 268 TB/day = 3.1 GB/s mean; 44 KB compressed per payload row | E5 | `24_E1` §0 (`history_growth_per_day`, `raw_payload_bytes`) |
| Packs | 64 MiB; ≈ 46/s; 1,525 records per pack; 7.2×10⁸ in stock | E5 | `24_E1` D2 |
| Per-object alternative | 6.1×10⁹ PUT/day ≈ $0.93M/month in requests | E5 | `24_E1` D2 |
| Observation metadata | 400 B/row → 3.1 TB/day; 565 TB stock; stubs ≈ 80 B for 400 days (≈ 229 TB over the extra year) | E5 | `24_E1` §0, D5 |
| Docs table | ≈ 3.7 KB/row without content → 367 TB at 10¹¹ served rows; + 7.5×10¹⁰ candidate rows (37 TB, 30-day TTL); 64 shards | E5 | `24_E1` §3, D6 |
| One embedding-column backfill | 217 TB written (two-dimensional) vs 367 TB read + 367 TB written (copy-on-write) | E5 | `24_E1` D6; CL-416 |
| Docs compaction | dead fraction 0.3 → every ≈ 17 days; ≈ 15 TB/day rewritten vs 6.6 TB/day new: ≈ 3.3× write amplification | E5 | `24_E1` D6(7) |
| Content store | 3.5 KB/doc → 350 TB per region; writes ≈ 72 MB/s (≈ 1 pack/s); 36,836 GET/s behind an 80% cache; ≥ 256 hash prefixes | E5 | `24_E1` D7 |
| KV (S2) | version index 43.9 TB · PK index 8.4 TB · heads ≈ 2 TB · dedup keys ≈ 2.2 TB ≈ 57 TB/copy | E5 | `24_E1` D8 |
| Tier sizes | S3 standard ≈ 10.4 PB (≈ $0.22M/month); S4 GIR 40.7 PB ($163k storage + read fees) | E5 | `24_E1` D8 |
| Cold band at 50 Snapshot QPS (hypothetical) | GIR ≈ $225k/month (incl. ≈ $62k read fees) vs Standard-IA ≈ $517k vs standard ≈ $857k; IT ≈ standard; crossover to Standard-IA ≈ 320 QPS | E5 | `24_E1` D8; CL-415 |
| Whole-history re-parse | ≈ $1.2M in retrieval fees (40.7 PB × $0.03) | E5 | `24_E1` D8; RK-086 |
| Purge budget (hypothetical 10⁷ records/month) | ≤ 10⁷ packs rewritten (1.4%), ≈ 671 TB server-side copy/month, ≤ ≈ $20k retrieval, ≤ ≈ $8k proration | E5 | `24_E1` D10 |

### 6.3 Derivation (E2)

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Fragments; (fragment, column) cells | ≈ 3.4×10⁵ (≈ 5,340 per shard, ≈ 2.9×10⁵ rows each); 5.1×10⁶ cells at 15 columns | E5 | `25_E2` §0; CL-426 |
| State + key | ≈ 255 B/row → 25.5 TB over served rows (≈ 7% of the docs table) + ≈ 10.2 TB over candidates | E5 | `25_E2` §0 |
| Fragment summaries | ≈ 1.3 GB for the corpus | E5 | `25_E2` §0 |
| Commit rate | 64 commits/s (docs); ≈ 5.5×10⁶ versions/day kept 24 h; per shard ≈ 1,103 appended row versions + ≈ 323 embedding patches/s | E5 | `25_E2` §0 |
| Parse CPU | 70,602 × 30 ms ≈ 2,118 vCPU vs `proc_vcpu` 2,654 (−20%) | E5 | `25_E2` §0; DI-243 |
| Claim extraction with projection gating | 7,060/s (all non-identical re-extract) … 4,381/s (only embed-changed) vs 8,846/s; `ke_gpu_h_day` 6,583 → 5,256 … 3,261; −$0.28M to −$0.70M/month | E5 | `25_E2` §0, D6; CL-425; DI-244 |
| Definition change | (affected fraction) × the full pass: 2% ≈ 3,600 GPU-h ≈ $25k; 100% ≈ $1.25M | E5 | `25_E2` §0 |
| Recompute audit | 10⁻⁴ of new bindings per column per day ≈ 7×10⁵ rows/day (PROPOSED) | E5 | `25_E2` D11 |

### 6.4 GPU plane (E3, all via CT-016)

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Per-call GPU time (H100) | query encode 0.19 ms (52 tokens) · light rerank 3.05 ms (50 × 256) · heavy 14.6 ms (15 × 256) · highlights ≈ 3.2 ms; heavy = 83% of a full execution, 73% of read busy time | E5 | `26_E3` §0 |
| Read pool | 64.8 GPUs busy (Q 0.78, H 47.5, L 16.5); **279 provisioned** = primary Q 3 · H 171 · L 60 + EU 3 · 30 · 12, vs B2's 270 | E5 | `26_E3` D4; CL-434; DI-248 |
| Read cost | busy $0.034 vs provisioned $0.124 per 10³ full executions (3.7×) | E5 | `26_E3` §0 |
| Lendable | ≈ 114 primary GPUs at mean ≈ 2,740 GPU-h/day ≈ $0.57M/month of list capacity | E5 | `26_E3` D7; CL-435; DI-250 |
| Write throughput | embed ≈ 156 docs/s/GPU per pass ($12.3 per 10⁶ per pass; $15.7 at the pass mix); extract ≈ 32 docs/s/GPU ($59.2 per 10⁶) | E5 | `26_E3` §0; CL-436 |
| Write lines | embed 4,081 GPU-h/day ≈ 170 GPUs; extraction 6,583 GPU-h/day ≈ 274 GPUs (B2 basis); classifiers ≈ 13 GPUs | E5 | `26_E3` §0, D6 |
| Write pool provisioned | EMB ≈ 221 · EXT ≈ 302 · CLS ≈ 17 ≈ **540** (388–479 with claim gating); troughs ≈ 83 GPUs | E5 | `26_E3` D6; DI-249 |
| Extraction prefix | 400 tokens uncached → +26% of extraction FLOPs ≈ +1,718 GPU-h/day ≈ $0.36M/month | E5 | `26_E3` D9; CL-437; DI-251 |
| Dynamic highlights (if adopted) | ≈ 0.13–0.21 GPU-s per request, 40–67× per-passage; universal use ≈ 1,530 GPUs | E5 | `26_E3` §0; DI-254 |
| Self-hosted agentic LLMs | ≈ 500 H100s (8B) to ≈ 4,370 (70B) at 8.0×10¹¹ tokens/day | E5 | `26_E3` D14 |

### 6.5 Propagation and latency (E4)

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Doorbells; poll | ≈ 128/s × ≈ 1 KB ≈ 0.2 MB/s; ≈ 310 catalog list calls/s at a 5 s poll | E5 | `27_E4` §0, D1 |
| Rows per obs shard-commit | ≈ 1,418 (the 9.1×10⁴ in `24_E1` D3 is the aggregate) | E5 | `27_E4` §0; CF-086 |
| FC-1 | ≤ 70,602 upserts/s × 160 B ≈ 0.98 TB/day; + `reobserve` ≤ 0.1 TB/day; 7 days ≈ 7.5 TB; resync ≈ 28 TB (≈ 23 min of I/O at 20 GB/s) | E5 | `27_E4` §0, D8; DI-260 |
| Dedup state alternatives | an FC-1 id registry over 7 days: 4.3×10¹⁰ ids ≈ 0.7–1.4 TB; version-monotone apply: zero extra state | E5 | `27_E4` §0 |
| L1i hop budget | p50 ≈ 8 + 2 + 5 + 20 + 30 (Δ/2) + 30 + 20 = **≈ 115 s**; steady p99 ≈ 5–6 min; L1c ≈ 15 s p50 | E5 | `27_E4` D6; CL-447 |
| Reallocated `bud_l1_*` | queue 20 (incl. obs commit) · parse 30 · embed 60 · commit 30 (G-EMB commit + completion + P1) · publish 60 · **activate 30** · reserve 70 = 300 s | E5 | `27_E4` D6; DI-258; CF-085 |
| Fresh class | ≤ 10% of a stage; ≈ 103 s vs ≈ 115 s steady; targets p50 ≤ 120 s, p99 ≤ 300 s | E5 | `27_E4` D6; DI-264 |
| Stall drain at 1.3× headroom | 3.33 T; 1.41 T with discovery shed (input to 59%) | E5 | `27_E4` §0; CL-448 |
| Day's L1i p99 stall tolerance | ≈ 19.1 min (no shedding) → ≈ 25.5 min (discovery shed) | E5 | `27_E4` §0 |
| Replication | 1.06 Gbit/s per read region mean; lag p99 ≤ 60 s (PROPOSED); write-back ≤ 48 MB/s | E5 | `27_E4` D9; DI-265 |
| Stamps | ≈ 32 B per version, ≈ 57 GB/day, kept 7 days | E5 | `27_E4` D12 |

### 6.6 Migration and removal (E3, E5)

| Quantity | Value | Kind | Source |
|---|---|---|---|
| Full re-embed | 1.36×10¹⁴ tokens; 181,309 GPU-h ≈ $1.25M; T0 3.92% (7,110 GPU-h) · T1 7.84% (14,220) · T2 88.24% (159,979) | E5 | `backfill_*`; `28_E5` §0 |
| Fleet options | 512 steady: 354 h (14.8 d), ≈ $1.66M incl. dual-write · **2,048 block, 96 h booked: 88.5 h, ≈ $1.46M** · 4,000 (lens): 45.3 h, ≈ $1.30M, not reservable via blocks · all-spot ≈ $0.54M, availability unknown | E5 | `26_E3` D8; CL-438 |
| Dual-write | 4,081 GPU-h/day ≈ $28.1k/day; shares T0 44% · T1 14% · T2 41% | E5 | `28_E5` §0; DI-268 |
| Lifecycle total | block $1.35M + pre-cutover dual-write ≈ $118k + soak ≈ $28k + T0/T1 bake ≈ $49k ≈ **$1.55M**, ≈ 8.2 days C0 → contract; +217 TB of vectors while both live | E5 | `28_E5` D3; CL-454; DI-269 |
| Rollback after contract | 3.8k / 10.5k / 21.3k / 36.9k / 67.7k GPU-h at 1 / 3 / 7 / 14 / 30 days ($26k → $466k) | E5 | `28_E5` §0, D4 |
| T2 staging | codes 55% of T2 node RAM (128 of 232 B/doc) → per-replica rolling swap; 0.41 TB/shard reload in ≈ 41 s | E5 | `28_E5` §0; CL-455 |
| Repair | scope = window × 70,602 rows/s; a 6 h, 10%-of-layouts defect ≈ $2.8k GPU + 12.7k vCPU-h; a 7-day whole-corpus defect ≈ $0.8M | E5 | `28_E5` §0; CL-457 |
| Removal (hypothetical 10⁶ URLs/month) | ≈ 370 removed docs per T2 base segment per week; forcing every touched segment ≈ 33.7 TB/day per copy; natural compaction T2 base ≈ 16 d, docs ≈ 17 d; D_force = 30 − 7 − 2 − 1 = 20 d | E5 | `28_E5` §0, D11; CL-456; DI-272, DI-276 |
| Purge cycle | every 3.5 days ≈ 1.2×10⁵ URLs | E5 | `28_E5` D11 |
| Feed dual-emit | a second FC-1 format for 7 days ≈ 6.8 TB | E5 | `28_E5` §0 |

---

## 7. Failure modes & drills

The notes define ≈ 70 drills (`24_E1` §7; `25_E2` §7; `26_E3` §8; `27_E4` §7; `28_E5` §7). These are the ones a spec test plan most needs:

| # | Inject | A naïve system shows | Design response | Invariant | Note |
|---|---|---|---|---|---|
| 1 | Partition the old committer and start a new one | two version-`v+1` manifests; the zombie wins | catalog CAS on epoch rejects it | INV-12 | `24_E1` D3 |
| 2 | Kill a pack writer mid-upload; kill the committer after a PUT; lose a commit response | lost or duplicated observations | nothing visible before commit; dedup key; `op_id` lookup; orphan GC | INV-1, INV-16 | `24_E1` §7 |
| 3 | Compact a fragment while a backfill patches it | misaligned vectors | SEALED-only compaction, lease, stable row ids, stale-base reject | INV-51, INV-54 | `24_E1` D6; `25_E2` D8 |
| 4 | A GPU worker sorts by length and writes positionally | every vector in the batch on the wrong row | row-id digest check rejects the file | INV-54 | `25_E2` §7 |
| 5 | Desire E5, deliver a late E4 vector; roll back, deliver an abandoned E4 in-flight result | old vectors bound; the stale result activates | stored as inactive candidates; only previously selected artifacts reused | INV-12 | `25_E2` D5 (REQ-A6-02) |
| 6 | An extractor turns 40% of dates into NULL | "no date" served as fact, or a silent recompute loop | the `VALID_NULL` share shift blocks activation | INV-8, INV-53 | `25_E2` D4 |
| 7 | Flip the padding side on one embedding host | plausible but wrong vectors | the batch canary fails, nothing binds, the host is quarantined | INV-60 | `26_E3` drill B |
| 8 | A 3× traffic step while 60% of the heavy sub-pool is lent | rerank p99 blows | in-rotation ≥ demand ÷ 0.6 within 2 s | INV-57 | `26_E3` drill A |
| 9 | The Capacity Block expires at 85%, or a spot wave reclaims half the burst | a half-B index, duplicate bindings | A stays served; the switch waits; resume by `artifact_key`; re-price the residue | INV-12, INV-65 | `26_E3` D8, drill C; `28_E5` FD-1 |
| 10 | Drop every doorbell for 1 h | stalled or diverged consumers | 5 s polling; positions unchanged; ≤ 5 s added latency | INV-61 | `27_E4` §7 |
| 11 | Duplicate, reorder and delay 10⁶ FC-1 records; then stop F2 for 3 and 9 days | double claims; a withdrawal undone; a silent resume | V-class apply on `doc_gen`; replay from fragments at 3 days; `RESYNC_REQUIRED` at 9 | INV-13, INV-16, INV-4, INV-14 | `27_E4` §7 |
| 12 | Stall the G-CPU fleet for 20 min | an hours-long backlog | RED → sideline, pause backfill, halve discovery per 5 min; drain ≈ 1.4 T (≈ 28 min) | INV-63 | `27_E4` |
| 13 | A 2 h write-pool GPU outage | the lexical release stalls behind vectors | hold-then-degrade: lexical-only after 90 s; vectors catch up via `late` patches | INV-11, INV-3 | `27_E4` D6; `25_E2` D9 |
| 14 | The KE consumer lags 2 days | web freshness throttled | no cross-stack backpressure; web L1i unchanged | INV-64 | `27_E4` §7 |
| 15 | EU replication lags 30 min; deny-set deltas stop reaching a region | a half-copied version; removed content served | objects before metadata, replicated cut only; deny set fails closed past `D_max` | INV-3, INV-10, INV-4 | `27_E4` D9, D10 |
| 16 | B regresses online on day 2; found again on day 10 | days of degraded search; a panic re-embed | rollback release inside the bake (minutes for T0/T1); a forward migration after contract (≈ 28k GPU-h) | INV-12, INV-65 | `28_E5` FD-4, FD-5 |
| 17 | A rollback to an old digest picks up a revoked digest's artifacts | the bug returns | `revoked` checked at the binding condition | INV-69 | `28_E5` FD-7 |
| 18 | Ship normalisation p+1 while an erased URL's text is gone; a link rediscovers it | the erased page is crawled and served | intake probes legacy keys; a derived suppression on sight | INV-67 | `28_E5` FD-9 |
| 19 | Purge misses A's retired fp16 rows, or a carried vector from an erased version | vectors of erased text survive | the closure lists every generation and walks `carried_from` | INV-68 | `28_E5` FD-11, FD-12 |
| 20 | Restore from a 20-day-old backup after a home-region loss | erased pages return | PurgeLog, then deny set, before serving | INV-4, INV-68 | `28_E5` FD-13 |
| 21 | Drop a pinned release's root registration, then run GC | pinned content deleted | GC halts when the root-registry watermark is stale; integrity alarm | INV-11 | `24_E1` |
| 22 | Snapshot QPS × 10 | the cold-band bill jumps ≈ $0.5M/month | read-fee alarm; switch to Standard-IA above ≈ 320 QPS | — | `24_E1` §7 |

---

## 8. Summary and misreadings

### 8.1 In brief (the data platform, end to end)

> We owe four things: immutable history, recomputation of only what changed, a page searchable in minutes with no lost or doubled effects, and model changes and removals that reach every copy. The numbers: about 6×10⁹ payloads a day at 44 KB, 270 TB a day, 49 PB at six months; 70,000 payload-bearing observations a second; 10¹¹ served rows with about 15 derived columns.
>
> Raw pages go into 64 MB create-only packs of independently compressed records. One fenced committer per shard group-commits about once a second, and the commit is the outbox. A byte-identical refresh is a pointer row that triggers nothing.
>
> Derived data lives in a document table whose fragments take new column files, so a new embedding writes 217 TB instead of rewriting 367 TB. Each value carries an artifact key, the hash of its definition and of the values it read, plus a state, so "valid null" is never "not computed". A planner diffs desired against actual from fragment summaries. Workers write candidates tagged with row ids, and the committer binds only the desired generation.
>
> GPUs split into per-region read pools sized for peak over three failure zones, and a home write pool. Idle read GPUs are lent to backfills and reclaimed within a second. Every call goes through one gateway that never substitutes a model.
>
> Changes propagate as positions over version logs, with messages only as doorbells, so the path is about two minutes at p50 and the release interval dominates. A vector waits at most 90 seconds, then the page goes in lexical-only. Overload sheds discovery, never accepted work.
>
> A re-embed dual-writes, backfills head-tier first behind gates, and flips one release per region: about $1.5M and eight days. A removal is suppressed in 15 minutes and purged within 30 days across 30 registered copy classes, proved by receipts and a weekly canary.
>
> The trade-off we chose is extra control machinery (states, keys, generations, receipts) in exchange for correctness that never depends on a message, a position or a GPU.

Sources: `24_E1`; `25_E2`; `26_E3`; `27_E4`; `28_E5`.

### 8.2 *(omitted from the public edition)*

### 8.3 Misreadings to avoid

- "S3 is transactional" → atomic per key only; concurrent PUTs are last-writer-wins (`24_E1` F4).
- "Table time travel handles deletion" → deleted rows stay readable until versions expire and are vacuumed (`24_E1`; `28_E5` F7).
- "The column exists, so it's done" → presence is not validity (`25_E2`).
- "Kafka gives me exactly-once" → at-least-once delivery, exactly-once *effects* by position or version at an idempotent sink (`25_E2`; `27_E4`).
- "GPU utilisation is the metric" → CPU-stage utilisation and queue age per class matter (`26_E3` F2).
- "We'll just burst to 4,000 GPUs" → the documented reservable ceiling is 2,048 per mechanism; Exa's source is unknown (`26_E3` F12).
- "Backpressure means blocking the producer" → across planes it means admission control and shedding deferrable work (`27_E4`).
- "Freshness is three minutes because Exa does it" → E1 context; derive it from Δ and the hops (`27_E4`).
- "Backfill order improves quality during migration" → only with trained, compatible spaces (`28_E5` F2).
- "The purge deleted it" after a soft delete → deletion vectors leave bytes until a rewrite and version expiry (`28_E5` F7).
- Product names ("Lance", "Iceberg", "Dagster", "Triton", "an alias swap") instead of mechanisms → the mechanisms are: fragments that accept column files, per-row state and keys, token-budget batching, one fenced pointer per region (all five notes).
- The unit traps of §6.1.

### 8.4 *(omitted from the public edition)*

### 8.5 *(omitted from the public edition)*

---

## 9. Open questions & risks

### 9.1 Operator-question candidates (q-candidates)

| OQ | Question | The notes' assumption |
|---|---|---|
| OQ-133 | A cross-region DR copy of the raw crawl history (≈ +48.9 PB, ≈ +$165k/month transfer + storage)? | no at C0; in-region multi-zone durability; re-acquire going forward (`24_E1` D11) |
| OQ-134 | Snapshot in read regions? | home-region only at C2, with a region-capability error elsewhere (`24_E1` D11) |
| OQ-136 | Impact-plan approval thresholds and approvers | auto-approve ≤ 1% of rows or ≤ $10k (PROPOSED); K4/I4 set the rest (`25_E2` D6) |
| OQ-143 | GPU reservation posture (owned / committed / on-demand) and Capacity Block pricing | list price as proxy; block prices not read (`26_E3` D8) |
| OQ-155 | Bake window and tiers | T0 + T1 for 72 h (≈ $49k) (`28_E5` D4) |
| OQ-156 | GDPR Art. 19: notify tenants whose stored outputs were redacted after an erasure? | the citation index makes them enumerable; no client-visible per-item notice at C0 (`28_E5` F8; CF-095) |
| OQ-157 | Clear-text escrow for erasure suppressions | no escrow; derive-before-move + derive-on-sight (`28_E5` D8) |
| OQ-158 | Correction propagation into tenant outputs after defects | enumerate, never rewrite (`28_E5` D6) |

Also returned by the notes as q-candidates but registered without the §Q flag: the dynamic-highlights tier (OQ-144, `26_E3` q-candidate 2), self-hosted LLMs per product (OQ-145, q-candidate 3), the hold window and per-tier required views (OQ-148), co-partitioning `obs` and `docs` (OQ-149), and the L1i p99 evaluation window (OQ-150; `27_E4` q-candidates 1–3).

### 9.2 Non-operator open questions (for plane rows and X2)

- **E1:** OQ-128 `snapshot_qps` unmeasured (the D8 crossover); OQ-129 purge volume; OQ-130 `rendered_dom` record bytes; OQ-131 table technology against D6's requirements (X3); OQ-132 the live-fetch fall-through rate in read regions.
- **E2:** OQ-135 `claim_projection_change_fraction` (0.25–0.70); OQ-137 lexical analysis stored vs at build (G1); OQ-138 aggregate cadences; OQ-139 seal, retry and audit calibration; OQ-140 the KE claim-extraction table's key and FC-1 coupling.
- **E3:** OQ-141 peak factor and diurnal curve; OQ-142 measured MFU and tokenisation throughput; OQ-146 C3 EU embedding capacity; OQ-147 the extraction prompt prefix.
- **E4:** OQ-151 `reobserve` consumption; OQ-152 processing headroom 1.3× vs 1.5×; OQ-153 the cost of 72 h cursor roots; OQ-154 pressure thresholds and AIMD constants.
- **E5:** OQ-159 KE entity vectors across a space switch; OQ-160 the legal-takedown purge hold; OQ-161 per-request canary binding for structural releases; OQ-162 measured dead-fraction growth and natural-compaction intervals.

### 9.3 Contradictions and gaps (each becomes an X2 item)

**Registered conflicts the stream raised or resolved:**

| CF | Between | Status and proposed resolution |
|---|---|---|
| CF-049 | **HLD v1** INV-1 ("the only permitted change is a purge", `Y2` §7, R3) vs B2's 180-day payload expiry | **resolved** by `24_E1` D5/D9: policy expiry is a second permitted change leaving a provenance stub; X2 ratifies the INV-1 text |
| CF-072 | **HLD v1** `artifact_key = H(definition digest, ordered input ids)` (`Y2` §7) read as `obs_id` | **resolved** by `25_E2` D3: input identities are value identities; X2 ratifies the INV-2 text |
| CF-079 | **HLD v1 / B2** cold class = IT Archive Instant Access after 30 days (`Y2` §6.2 "cold class after 30 days") vs IT's 90-day, access-reset behaviour | **resolved** by `24_E1` D8: GIR by explicit lifecycle; price unchanged; read fees added (DI-237). **Changes HLD v1's `cost_history` line** |
| CF-080 | S3 class table (IT: no minimum) vs price list (an IT 30-day proration line) | open, not load-bearing; K4 notes it |
| CF-081 | **HLD v1 / B2** `stage_parse_per_s` = 88,459/s and `ke_docs_per_day` = 10% of successes (`Y2` §6.2 "parse/extract/classify 88,459 docs/s"; extraction 6,583 GPU-h/day) vs INV-24 | proposed: 70,602/s; claims over claim-projection changes (DI-243, DI-244). **Changes HLD v1's processing and model-plane lines** |
| CF-082 | `21_D1` materialisation outcomes vs `25_E2` binding states (one term, two value sets) | open; `25_E2` D4 already maps D1's outcomes (`empty_legitimate` → `MATERIALISED`, `unsupported_format` → `VALID_NULL`, `guard_tripped` → `FAILED_RETRYABLE`, `decode_failed` → `FAILED_TERMINAL`); X2 adopts that mapping or renames |
| CF-083 | **HLD v1 / B2** "45 h on 4,000 GPUs, 15 days on 512" (`Y2` §6.2) vs the 2,048 reservable ceiling | resolved by `26_E3` D8: 4,000 as lens only (DI-252) |
| CF-084 | B2's per-passage highlights sizing vs Dynamic Highlights (40–67× GPU) | open; H5 chooses; E3 offers an LC sub-pool |
| CF-085 | `24_E1` D3 and `25_E2` D9 both spend `bud_l1_commit` | proposed by `27_E4` D6: obs commit in `bud_l1_queue`; add `bud_l1_activate` 30 s (DI-258). **Changes HLD v1's L1 allocation line**, which has no activation share (`Y2` §6.2, §4.3) |
| CF-086 | `24_E1` D3 "≈ 9.1×10⁴ rows per commit" is the aggregate; ≈ 1,418 per shard-commit | unit correction at X2. The same slip appears in **HLD v1** §6.2 ("~10⁵ observation commits/s"): those are rows/s, and the commits are ≈ 64/s per table (synthesis reading of `27_E4` §0) |
| CF-087 | `30_F2` N1 sizes FC-1 at 88,459 records/s vs `25_E2` D13's ≤ 70,602 upserts/s | proposed: upserts + an optional `reobserve` op ≤ 17,847/s; F1/F2 decide |
| CF-088 | `26_E3` D10 ±10% per 5 min vs `27_E4` D7 multiplicative decrease, additive increase | open (X2); the stall-tolerance arithmetic favours the asymmetry |
| CF-089 | **HLD v1 / B3** optional views drop the old entry immediately (`Y2` §7; `14_B3` D6) vs hold-then-degrade H = 90 s | open; G5 adopts for OQ-B3-07 with per-tier overrides. See X-5 |
| CF-090 | `39_G5` §6.6 headroom check covers T0 only vs T2 codes at 55% of node RAM | resolved by `28_E5` D3: per-replica rolling swap within the N+1 floor; G5/X2 confirm |
| CF-091 | `39_G5` D12 substitutes for every retained segment vs age-out within the pin horizon | open; substitutes only on the expedited path |
| CF-092 | `26_E3` D8 ≈ $1.46M vs `28_E5` D3 ≈ $1.55M | open; K4 adopts the lifecycle figure |
| CF-093 | `25_E2` D5 rollback reuse has no `revoked` state | open; E5 adds `revoked` (REQ-E5-13); E2/X2 fold it |
| CF-094 | `14_B3` D11 legal takedown with no hold vs §512(g) put-back | open, low stakes; K3 |
| CF-095 | `14_B3` D11 §10 no per-item disclosure vs GDPR Art. 19 | open; operator question OQ-156 |
| CF-096 | `36_G2` D2 one space per release across stacks vs no F-stream spec of dual-space entity vectors | open; X2 checks against the F-stream notes |

**Contradictions and gaps found in synthesis** (not yet registered; each is a proposed X2 item):

| X | Between | What disagrees | Proposed handling |
|---|---|---|---|
| X-1 | **HLD v1** §6.2 (+271.5 TB/day, `history_growth_per_day`) vs `24_E1` §0 (268 TB/day = 3.1 GB/s, citing the same id) | two values under one worksheet id. The difference is about the size of the 3.1 TB/day of observation metadata (synthesis arithmetic), so the two may count different populations | X2/B2 state which population `history_growth_per_day` names and use one value |
| X-2 | **HLD v1** §6.2 read GPUs **270** (229 + 41) vs `26_E3` D4 **279** (234 + 45) | per-sub-pool rounding, three failure domains, 52-token queries | adopt DI-248; **changes HLD v1's model-plane line** and the read-GPU cost share |
| X-3 | **HLD v1** §6.2 write path ("embedding ≈ 170 GPUs", "extraction ≈ 274 GPUs") vs `26_E3` D6 provisioned ≈ 540 (388–479 with claim gating) | HLD v1 states mean GPUs only; E3 provisions fresh classes at peak | adopt DI-249 `write_gpus_provisioned` distinct from `write_gpus_continuous`; K4 prices both |
| X-4 | **Priority-class vocabularies differ across the stream.** `25_E2` D7: `fresh`, `meta`, `repair`, `backfill`, `shadow`. `26_E3` D6: `fresh-embed`, `fresh-extract`, `meta`, `dual-write`, `repair`, `backfill`, `shadow`. `27_E4` D5: `fresh`, `refresh`, `discovery`, `repair`, `backfill`, `shadow`. `28_E5` D5: `fresh` > `dual-write` > `repair` > `backfill` > `shadow` | E2 has no `dual-write`; E4 has no `dual-write` or `meta` but splits by acquisition origin (`refresh`, `discovery`); E3 splits fresh by resource | X2 defines one class register with two axes (origin from CT-074's `lane_hint`/`crawl_class`; resource stage from E3) and one total order, with `dual-write` placed between fresh and repair as E3 and E5 agree |
| X-5 | `27_E4` D6 and §5.4 ("GPU pressure is therefore not on the L1i critical path"; the vector view optional, H = 90 s) and `25_E2` D9 ("vector is optional") vs G5 D3 as reported by `28_E5` D3/D4 (T0's vector view is **required** for updates, holding up to 30 min) | for T0, the head tier that the fresh lane serves, a GPU backlog is on the L1i path for up to the T0 hold. E4's stall-tolerance and fresh-lane figures assume optional vectors | X2 reconciles CF-089 with G5 D3: either T0 accepts a ≤ 30 min L1i disturbance under GPU incidents (and `26_E3` D10's 5-minute GPU ladder is re-checked for T0), or T0's hold is capped at H. The E4 fresh-lane targets (DI-264) must state which |
| X-6 | `25_E2` D9: "pointer observations (17,847/s) and other unchanged refreshes … 44,643/s in total never create row versions" vs the next bullet: "projection-unchanged refreshes (26,771/s) do create a row version" | 17,847 + 26,771 ≈ 44,618 ≈ 44,643/s (synthesis arithmetic), so the same refreshes are said both to create and not to create row versions; `24_E1` D6(6) and REQ-E1-19 route all 44,643/s to the KV narrow group | joins CF-077 (cosmetic vs material). X2 decides whether cosmetic refreshes append a docs row version (E2's hydration argument, `14_B3` D7) or are metadata-only (B2, E1), and fixes the docs append rate (≈ 1,103/s per shard assumes every payload-bearing observation appends) |
| X-7 | **HLD v1** §7 identity rule "physical addresses are valid inside one version only" | consistent; E1 makes it INV-51 with the logical-key carriage rule | ratify INV-51 as the formal text of the HLD rule |
| X-8 | **HLD v1** W3 P-OBS "payload put-if-absent" vs `24_E1` D4 per-representation dedup and CF-057 (digest of raw bytes vs decoded body) | refinement; E1 chose the decoded body | X2 records the digest definition once (CF-057) and rewrites W3 as "create-only pack + head-digest equality" |
| X-9 | **HLD v1** §4.1 substrate box "parse → extract → classify → passages → embed → features" | a linear chain vs E2's typed DAG with aggregates and external nodes | redraw as the E2 DAG in Part VI |
| X-10 | **HLD v1** G1 item C5 / §4.2 "owner unassigned" for the model plane | resolved by Q-38 C5 and `26_E3`; CT-016 now `proposed` with owner E3 | update the component register |
| X-11 | `26_E3` D8 plans against Capacity Blocks but block prices were not read (`26_E3` F12) | every migration $ is a list-price proxy | K4 (OQ-143) |
| X-12 | `24_E1` D2 assumes the 44 KB mean covers `rendered_dom` records, which are 52% of inbound bytes (`Y2` §6.2) | the history and pack figures may understate render rows | C5/K4 measure (OQ-130) |
| X-13 | `27_E4` D8 cursor roots up to 72 h vs `24_E1` D9 table-version retention 24 h | the extension delays GC of superseded fragments; E1 has not priced it | E1/K4 price it (OQ-153) |
| X-14 | `26_E3` and `28_E5` were written before several consumer notes existed (F2, H4, H5, I4 for E3; F3, F4, F5 for E5) | E3's `generate`, `score`, `highlight` profiles and E5's KE assumptions (entity-vector dual maintenance, statement recompute after support loss) are offers, not agreements | X2 reconciles them against the now-present notes (CF-096 is one instance) |

### 9.4 Risks

| RK | Risk | Mitigation | Owner |
|---|---|---|---|
| RK-011 | HD-2 leaned on LEAD Lance/S3/SQS semantics | **largely retired**: six of seven LEAD rows re-verified (`24_E1` F1, F4); CL-171 partial, CL-176 stays LEAD | E1, E4 |
| RK-083 | Snapshot/eval read growth makes S4 read fees dominate (≈ $1.2k/month per Snapshot QPS) | read-fee alarm; switch condition | E1, K4 |
| RK-084 | Compaction debt under high delete-mask rates | rebase-not-retry; debt SLO | E1 |
| RK-085 | An unregistered copy class survives a purge | INV-52 static check | E1, K3 |
| RK-086 | A whole-history re-parse costs ≈ $1.2M | lineage-scoped reprocessing; lazy Snapshot re-parse | E1, E5 |
| RK-087 | An incomplete definition digest causes silent wrong reuse | perturbation CI; recompute audit | E2 |
| RK-088 | An impact-plan underestimate overruns a backfill | reservation; pause at 1.5× | E2, K4 |
| RK-089 | Small files from per-second patches outpace compaction | sealing classes, seal target, debt SLO | E2, E1 |
| RK-090 | A stochastic replay mismatch if persistence is skipped | determinism class at registration | E2 |
| RK-091 | An aggregate mass change cascades into predicates | per-publish change limits; tier-stability slice | E2, K1 |
| RK-092 | Lending forecast misses add read-path reclaim latency | 1.25 buffer, lent cap, reactive triggers | E3 |
| RK-093 | Burst capacity at 10³ GPUs unavailable when needed | block ≤ 8 weeks ahead; resumable backfills | E3, K4 |
| RK-094 | Prefix-cache regressions inflate the largest GPU line | hit-rate alarm; reproducible hashing | E3, F2 |
| RK-095 | MFU off by ≈ 2× moves read and write GPU counts proportionally | bake-offs measure MFU (REQ-E3-20) | E3, K4 |
| RK-096 | Feed-fragment small files (≈ 5.5×10⁶/day) | hourly compaction; fragment-count SLO | E4 |
| RK-097 | Pressure-register ↔ crawl-admission oscillation | hysteresis, GREEN dwell, AIMD, flip alarm | E4, C2 |
| RK-098 | A high alias share makes the streaming lane cross-shard | measure; bounded forwarding | E4, D3 |
| RK-099 | 24 h version retention is short for G5 or consumer outages; resyncs cost a 10¹¹-row diff | cursor roots, 6 h paging, resync drills | E4, E1 |
| RK-100 | A misconfigured id-registry horizon re-applies duplicates | the horizon lint (REQ-E4-10) | E4 |
| RK-101 | A regression after the bake costs ≈ $0.25M and a dense-recall gap | daily online canaries during the bake | E5, K1 |
| RK-102 | An unregistered copy class retains content past RM2 | static check, canary purges, sink audit | E5, K3, J2 |
| RK-103 | Detection lag turns a cheap repair into a ≈ $0.8M event | shadow gates, `VALID_NULL` drift gates, per-source canaries | E5, E2, F6, K2 |
| RK-104 | Merge-admission pauses push forced compactions to the deadline | reserved headroom; deadline monitor | E5, G5 |
| RK-105 | An identity-policy change resurrects erased URLs | derive-before-move, derive-on-sight, the resurrection fixture | E5, C1, K3 |

**Cross-cutting risk (synthesis reading):** four of the stream's cost lines rest on unmeasured inputs that the notes flag separately: Snapshot QPS (RK-083), removal volume (OQ-129), `claim_projection_change_fraction` (OQ-135) and MFU (RK-095). A v0 measurement pass (REQ-E1-22, REQ-E2-27, REQ-E3-20, REQ-E3-25, REQ-E4-30, REQ-E5-29) is the single lever that retires all four.

---

## 10. REQ index (every REQ the stream emitted, with a proposed spec-Part target)

Stream E emitted **133 REQs**: REQ-E1-01…22, REQ-E2-01…27, REQ-E3-01…25, REQ-E4-01…30, REQ-E5-01…29. Y5 emits none (no new facts). Part targets are this synthesis's mapping onto meta-plan §7. Part VI (data platform & incremental computation) is primary for every row; the other Parts listed are where the REQ is enforced or consumed. O1 ratifies the targets.

| REQ ids | Topic | Proposed Part |
|---|---|---|
| REQ-E1-01, 02 | create-only self-describing packs; digest/CRC verified on every read, fail closed | VI |
| REQ-E1-03, 04, 05 | P-OBS order with dedup in the commit path; epoch-validated commit CAS; consumers enumerate rows from version ranges | VI, III, IV |
| REQ-E1-06 | pointer observations: zero payload bytes, zero derivations | VI, IV |
| REQ-E1-07, 08, 09 | column writes only the column; stable row ids and stale-base rejection; multi-shard snapshots only by cut record | VI, VIII |
| REQ-E1-10, 11 | hydration through immutable content refs; physical addresses carried with validity scope and logical key | VI, IX, III |
| REQ-E1-12, 13 | root-based GC with safety delay; provenance stubs ≥ 400 days | VI, VII |
| REQ-E1-14 | GIR-class by explicit lifecycle; worksheet rows for read fees | VI, II, XII |
| REQ-E1-15, 16 | purge after RM1 with a receipt over every copy class; object versioning ≤ 7 days | VI, XII |
| REQ-E1-17, 18 | read regions activate only with in-region content refs; ≥ 256 hash prefixes | VI, VIII, IX |
| REQ-E1-19 | fast scalars outside heavy rows as a narrow column group | VI, V |
| REQ-E1-20, 21 | WARC 1.1 export/import; gated host-clustered recompression | VI, XII |
| REQ-E1-22 | v0 implements the same logical model at S = 1 | XV, VI |
| REQ-E2-01, 02 | typed `ColumnDef` registration with type checks; acyclic graph | VI |
| REQ-E2-03, 04 | artifact key over immediate input identities; definition-digest coverage with perturbation CI | VI, III |
| REQ-E2-05, 06, 07 | the closed state set; presence ≠ validity; outcome mapping and `FAILED_TERMINAL(exhausted)` | VI, V |
| REQ-E2-08, 09, 10 | desired generations by fenced CAS; the binding condition; rollback reuses only selected artifacts | VI, III |
| REQ-E2-11, 12, 13 | row-id-tagged candidates; one authority per shard with `op_id`; first selected output final | VI |
| REQ-E2-14, 15 | one planner diff for both triggers; summaries committed with bindings | VI |
| REQ-E2-16 | impact plan before `shadow → building`; approval thresholds; pause at 1.5× | VI, XII |
| REQ-E2-17 | claim extraction keyed on the exact claim projection; FC-1 carries the claim-input key | VI, VII, II |
| REQ-E2-18 | `CARRIED` with reference, gate version and maximum carry age | VI, VIII |
| REQ-E2-19 | aggregates as side tables with per-row diffs and stable identities | VI, V |
| REQ-E2-20 | append-with-CPU-columns; pointer observations create no row version | VI, II |
| REQ-E2-21, 22 | per-view readiness from version ranges, no watermark; purged rows terminal (resurrection test) | VI, VIII, XII |
| REQ-E2-23 | determinism classes enforced (audit, certificates, persistence) | VI, VIII |
| REQ-E2-24 | lineage query backward and forward; run events | VI, XII, VII |
| REQ-E2-25, 26 | K2 metrics per column and generation; seal classes with re-class to `late` | XII, VI |
| REQ-E2-27 | v0 implements the same registry, key rule and binding condition | XV, VI |
| REQ-E3-01, 02, 03, 04 | every model call through CT-016; deadline and criticality admission, no internal retries; exact model or a refusal; per-priority batches | VI, IX, X |
| REQ-E3-05, 06 | content-addressed, licence-gated, mirrored models; runtime descriptors expire certificates | VI, VIII, XII |
| REQ-E3-07, 08 | one `model_set_id` per manifest bound in `M`; readiness gates activation; archive deployments for pins | VI, VIII, IX, III |
| REQ-E3-09, 10, 11 | read sub-pools over three failure domains; no write work in rotation, lending limits; in-region calls only | VI, IX, II |
| REQ-E3-12, 13, 14, 15 | write-class order with reserved shares; ≤ 60 s items with drain; outputs by row id with canary; canary rejection and quarantine | VI |
| REQ-E3-16 | pressure published ≤ 10 s; C2 reduces discovery first; nothing accepted dropped | VI, IV |
| REQ-E3-17, 18 | continuous batching + chunked prefill + prefix caching; per-tenant salts; purge reaches caches | VI, VII, XII |
| REQ-E3-19 | every GPU-second recorded against an owner | VI, XII, X |
| REQ-E3-20 | bake-offs measure throughput per profile before ratification | II, XII, App. H |
| REQ-E3-21 | K2 pool and class metrics | XII |
| REQ-E3-22 | capacity plans inside impact plans for migrations > 10⁴ GPU-h | VI, XII |
| REQ-E3-23 | external LLM routes pin versions, carry ZDR and region eligibility, daily canaries | X, XII |
| REQ-E3-24 | a second hardware class only with a certificate and a cost bake-off | VI, XIV |
| REQ-E3-25 | v0 on one GPU with the same contracts | XV, VI |
| REQ-E4-01, 02 | version history as the sole change authority; post-commit doorbells and 5 s polling | VI, III |
| REQ-E4-03, 04, 05, 06 | in-commit feeds; FC-1 record and retention; heartbeats; partition lineage | VI, VII |
| REQ-E4-07, 08, 09, 10, 11 | edge register with consumer classes; positions in the effect's commit; V-class ordering; id-registry horizon lint; cursor CAS | VI, III |
| REQ-E4-12, 13 | `doc_gen` by the docs committer with apply-if-newer; co-partitioning `obs` and `docs` | VI, IV |
| REQ-E4-14, 15, 16 | leased per-class queues; quarantine and planned redrive; age and work-seconds scaling | VI |
| REQ-E4-17 | propagation stamps; exact L1c and L1i | XII, VI |
| REQ-E4-18 | hold-then-degrade (G5 implements) | VIII, VI |
| REQ-E4-19 | the bounded fresh class | VI, IV |
| REQ-E4-20, 21, 22, 23 | the pressure register and one ladder; never drop accepted work; no cross-stack backpressure; sidelining and drain caps | VI, IV, VII |
| REQ-E4-24, 25 | `RESYNC_REQUIRED` with a root-registered snapshot; cursor roots up to a cap | VI, VII |
| REQ-E4-26 | ordered replication stream with replicated cuts | VI, VIII, XII |
| REQ-E4-27 | broadcast tables with per-table staleness policy | VI, XII, XI |
| REQ-E4-28 | outbox relays for stores outside the substrate | VI, X, XI |
| REQ-E4-29 | per-region L1i canary pages | XII |
| REQ-E4-30 | v0 with polling, no broker, S = 1 | XV, VI |
| REQ-E5-01, 02, 03 | one migration controller and state machine; ≤ 2 live versions; coupling class → mode | VI, III |
| REQ-E5-04, 05, 06, 07, 08 | atomic switch per region; dual-write before C0; parity and gates before cutover; staged T0/T1 gates; primary first, soak, T2 rolling swap | VI, VIII, IX, XII |
| REQ-E5-09, 10 | tiered bake; post-contract retention of the old read path and rows | VI, VIII |
| REQ-E5-11, 12 | view-family locks and affected-set fences; budgets and pressure pauses | VI, XII |
| REQ-E5-13, 14, 15 | the `revoked` state; the repair protocol; no reprocessing of history | VI, V, VII |
| REQ-E5-16, 17 | schema evolution and contract on the oldest live root; feed dual-emit | VI, VII, III |
| REQ-E5-18 | identity-policy migrations never shrink removal coverage | VI, IV, XII |
| REQ-E5-19, 20 | the copy-class registry; the removal closure | XII, VI, VII, X |
| REQ-E5-21, 22, 23, 24, 25 | purge cycles and D_force; the expedited path; PurgeLog on restore; receipts and verification; weekly canary purges | XII, VI, VIII |
| REQ-E5-26 | backfills and repairs skip suppressed keys; every generation in reach | VI, XII |
| REQ-E5-27, 28 | dark reads in verify; K2 migration and purge metrics | XII, VI |
| REQ-E5-29 | v0 implements the same migration, closure and PurgeLog contracts | XV, VI |
