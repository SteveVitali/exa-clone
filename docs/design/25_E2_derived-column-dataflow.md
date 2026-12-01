# 25_E2 — Typed derived-column dataflow: the derivation DAG, materialisation state, selective invalidation, the commit authority and lineage

**Stream:** E (data platform & incremental computation)
**Ledger rows covered:** E2
**Researched:** 2026-11-29 (fetches 2026-11-29T23:31:06Z–23:33:03Z; written from 2026-11-29T23:40:51Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, effort xhigh per Q-24)
**Depends on notes:** `24_E1` (the `dep:` row, present); frame `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen by Q-38); `13_B2` + `docs/design/capacity/`, `14_B3`, `01_A7`, `04_A4`, `07_A2` (worklist A2-138, A2-140), `08_A6`; sibling W2 notes read for interface alignment: `21_D1`, `36_G2`, `29_F1`, `41_H2`
**Confidence overall:** medium-high. The mechanisms are VERIFIED E4 from three source families (a peer-reviewed build-systems paper, the docs of six OSS engines, and Exa's own exa-d post), and they agree on the two load-bearing ideas: keys over input values give minimality and early cutoff, and presence is not validity. Every number is E5 over worksheet rows. Exa's current derivation internals after exa-d (Skeleton's committer, its state model) are **unknown** beyond the talk summaries in `01_A7`.

---

## Verdict

1. **The derivation layer is a thin, purpose-built control layer over the E1 table, not an off-the-shelf engine.** It has four parts. A **typed column registry** declares each derived column's inputs, type, predicate, determinism class and gate. **Per-row bindings** in the table record `(state, artifact_key)` for every row and column. A **desired-vs-actual planner** computes the work. A **fenced per-shard commit authority** (the E1 shard committer, extended with an accumulator) is the only writer. Execution engines, schedulers and GPU pools sit below it (E3). No compared engine gives per-row validity, early cutoff, generation fencing and row-domain checks together, so the spec states them as requirements and X3 picks the technology (D1).
2. **Artifact identity is computed from the values a definition actually reads, not from `obs_id`.** `artifact_key = H(definition digest, immediate input value identities, declared context)`. A byte-identical refresh therefore costs nothing (INV-24). A change that leaves an intermediate value unchanged stops the cascade there (early cutoff). This resolves CF-D1-3 in D1's and G2's favour. One rule keeps it safe: keys are built from *immediate* inputs. They are never built from terminal inputs across a nondeterministic node, because that combination produces inconsistent outputs (the "Frankenbuild" of F2) (D3).
3. **Presence is not validity (re-derives A2-138 / CL-188).** Every (row, column) has a closed-set state: `NOT_REQUIRED`, `MATERIALISED`, `VALID_NULL(reason)`, `CARRIED(from, gate)`, `FAILED_RETRYABLE`, `FAILED_TERMINAL`. "Pending" is the absence of a binding at a desired generation. A value is consumable only when its state is valid *and* its key equals the desired key under a desired generation (INV-E2-a). This costs ≈ 17 B per row per column, ≈ 25.5 TB at 10¹¹ served rows, which is already inside E1's 3.7 KB row (D4).
4. **Alignment is by identity, not position (re-derives A2-140 / CL-190).** Physical row position, logical identity `(doc_key, obs_id)` and source-revision order are three different things. Every candidate output carries stable row ids and the input keys it read. The commit authority rejects outputs that are misaligned, stale-input or stale-generation (INV-E2-b) (D8).
5. **Generations fence activation, and rollback moves forward.** A column has at most two desired generations: `serving` and `building`. Streaming dual-writes both during a migration. A late result from an undesired generation is stored but never bound (REQ-A6-02 (i)). A rollback mints a new generation, which may reuse earlier *selected* artifacts by key but never adopts abandoned in-flight work (REQ-A6-02 (ii)) (D5).
6. **Invalidation is a change of desired state, priced before it runs.** Input changes, definition changes, aggregate changes and bug repairs all reduce to "the desired key differs from the bound key". The planner diffs fragment summaries (≈ 1.3 GB for the whole corpus). Every definition activation first produces an **impact plan** (affected rows, GPU-h, $). A whitespace fix must not trigger a $1.25M re-embed (D6, D7).
7. **The numbers move two worksheet lines.** Enforcing INV-24 at the derivation layer means parse runs on payload-bearing observations: 70,602/s, not 88,459/s (−20%). Keying claim extraction on the exact claim projection cuts `ke_docs_per_day` by 20–50%. That saves ≈ $0.28M–$0.70M/month on the largest GPU line, `cost_ke_gpu` = $1.38M (§0, Register deltas).

**Invariants upheld:** INV-1, INV-2 (refined), INV-3, INV-4, INV-5, INV-6, INV-7, INV-8, INV-11 (carry-forward refinement endorsed), INV-12, INV-13, INV-16, INV-17, INV-24, INV-E1-a. Proposed here: INV-E2-a (presence ≠ validity), INV-E2-b (alignment by identity), INV-E2-c (keys from immediate inputs), INV-E2-d (acyclic DAG; feedback only through new observations) (§9).

---

## 0. Requirements and the numbers that drive the design

**Functional requirements** (frame: HD-2; HLD v1 §4.1 substrate box; `14_B3` D1, D6, D9, D12; `24_E1` D3, D6):
- **One engine, two modes.** Streaming appends and column backfills run concurrently on the same versioned tables, through one code path (HD-2; CL-006; exa-d F1).
- **Derive only what changed.** No expensive work for byte-identical or below-threshold refreshes (INV-24, REQ-B2-08). Downstream work stops where an intermediate value is unchanged.
- **Distinguish "computed, and the answer is empty" from "not computed" and from "failed"** (A6-048 / DI-073; ledger row text).
- **Change a definition without stopping appends.** That covers a new extractor, embedding model or classifier: the affected set is found, priced, recomputed and activated (HD-9 models are versioned artifacts; CT-016).
- **Exactly-once effects** over at-least-once work delivery, with a single commit authority per table shard (INV-16; `24_E1` D3).
- **Lineage** from any served field back to the observation and the definitions that produced it (INV-5). Forward from any definition, runtime or observation set to its affected artifacts (E5 consumes this).
- **Readiness for publication** that G5 (P1) and FC-1 can trust: output-complete, never "input consumed" (INV-3; REQ-A6-07).

**Numbers** (design point; worksheet ids from `docs/design/capacity/`; E5 derivations shown):

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Successful fetches | 88,459/s (7.64×10⁹/day) | fetches | E5 | `success_per_day` |
| of which discovery / refresh | 28,935/s / 59,491/s | fetches | E5 | `discovery_fetch_per_day`, `refresh_per_day` |
| Byte-identical refreshes (pointer observations; no derivation) | 17,847/s (30% of refreshes) | observations | E5 | `identical_refresh_fraction` × refresh |
| Payload-bearing observations (the CPU group's real input) | **70,602/s** (6.10×10⁹/day) | observations | E5 | `payload_rows_per_day` ÷ 86,400 |
| Refreshes with changed bytes but an unchanged embed gate (carry-forward) | 26,771/s (45% of refreshes) | docs | E5 | (1 − 0.3 − `change_fraction`) × refresh |
| Re-embedded or newly embedded | 20,668/s | docs | E5 | `stage_embed_docs_per_s` |
| Model-based claim extraction (B2 basis: every success) | 8,846/s | docs | E5 | `stage_ke_extract_per_s` |
| Metadata-only touches (to the KV/feature store, never row rewrites) | 44,643/s | docs | E5 | `stage_index_touch_per_s`; `24_E1` D6(6) |
| Docs table | 10¹¹ served rows ≈ 367 TB; 7.5×10¹⁰ candidate rows | rows | E5 | `24_E1` §3 |
| Shards | 64 | tables | E5 | `table_shards` (E1 delta) |
| Full re-embed | 181,309 GPU-h ≈ $1.25M; 45.3 h on 4,000 GPUs, 354 h on 512 | GPU-h | E5 | `backfill_gpu_h`, `backfill_cost`, `backfill_hours_fleet_*` |
| L1i p50 allocation | queue 20 + parse 30 + embed 60 + commit 30 + publish 60 = 200 s of 300 s | s | E5 | `bud_l1_*` |

**Derived numbers that force decisions** (E5):
- **Fragments.** 367 TB ÷ 1 GiB compacted fragments ≈ **3.4×10⁵ fragments** (≈ 5,340 per shard, ≈ 2.9×10⁵ rows each). With ≈ 15 derived columns that gives **5.1×10⁶ (fragment, column) cells**. That is 51× the 10⁵ partitions per asset an asset orchestrator recommends (F5; a soft recommendation, whose stated cost is slower UI load times). So per-cell state belongs in the table, not in an orchestrator's database (D1, D4).
- **State cost.** 15 columns × (1 B state + 16 B key) ≈ 255 B/row, so **25.5 TB** over served rows (≈ 7% of the docs table) plus ≈ 10.2 TB over candidates. The fragment summaries are ≈ **1.3 GB** (3.4×10⁵ × 15 × 256 B), so a whole-corpus diff fits in one planner's memory (D7).
- **Commit rate.** One multi-op group commit per shard per second: 64 commits/s, ≈ 5.5×10⁶ table versions/day, retained 24 h (`table_version_retention_h`). Per shard per second that is ≈ 1,103 appended row versions and ≈ 323 embedding patches (≈ 0.66 MB of fp16 vectors). The patches are tiny column files, so sealing and compaction are load-bearing (D9).
- **Parse.** Running the CPU group only on payload-bearing observations takes 70,602 × 30 ms ≈ 2,118 vCPU, against `proc_vcpu` = 2,654 (−20%).
- **Claims.** Gating claim extraction on the exact claim projection gives 0.1 × 70,602 = 7,060/s when every non-identical document re-extracts, down to 0.1 × (28,935 + 14,873) = 4,381/s when only embed-changed documents do. That is −20% to −50% of `ke_gpu_h_day` (6,583 → 5,256 … 3,261 GPU-h/day) and **−$0.28M to −$0.70M/month** of `cost_ke_gpu` (D6).
- **Migration.** A definition change costs (affected fraction) × the full pass: 2% of docs is ≈ 3,600 GPU-h ≈ $25k, and 100% is $1.25M. Streaming dual-write doubles the embed line for the migration window: +4,081 GPU-h/day ≈ +$28k/day. That is ≈ $53k on fleet A (45 h) and ≈ $0.41M on fleet B (354 h), so **backfill speed is itself a cost lever** (D5; E5 owns the choice).

---

## 1. Findings (fresh evidence read in this row)

### F1 — Exa's exa-d (January 2026): typed columns with declared dependencies, completeness = column presence per fragment, planning = ideal-minus-actual, one code path for backfills and increments

**Claim:**
- **Model.** exa-d "represents the index as typed columns with declared dependencies. Base columns are ingested data, while derived columns declare intent, forming an explicit dependency graph". "Column definitions are contracts", and the builder pattern enforces types (e.g. `Tokenizer: str → Tensor`).
- **Completeness.** Storage "track[s] completeness at the granularity you want to update". Lance fragments have "partial schemas", and "missing derived columns are expected". A "global view of column validity" needs no "auxiliary tables, NULL-filled results or external backfill bookkeeping … because the fragment metadata records which columns are present". Repair is to "delete or invalidate that column for those fragments".
- **Planning.** Planning "take[s] the difference between the ideal state (all columns are fully populated) and the actual state". A topological sort orders columns, there are "checkpoints after each fragment", and there is one rule: "compute missing or invalid columns … Backfills and incremental updates follow the same codepath". "The important property is convergence".
- **Execution.** Columns become Ray Data stages. "Scheduling is gated by fragment completeness". Actors "load the embedding model once", and separate actor stages give pipeline parallelism.
- **Status of the framework.** "We are in the process of building new iterations of this framework."

**Status:** VERIFIED (fresh fetch; consistent with `01_A7` F14 and `24_E1` F10)
**Evidence class:** E1
**Evidence:** https://exa.ai/blog/exa-d (published 2026-01-13; Yuan, Sridhar): §1 Typed columns, §The Logical Layer, §The Storage Layer, §The Execution Layer, §Pipelined Execution on Ray Data, §DAG Example, §Where we're going.
**Retrieved:** 2026-11-29T23:31:06Z
**Implication for the spec:**
- **Shape** (Q-21): it confirms a typed derived-column DAG over versioned columnar tables, with one code path for increments and backfills.
- **Internals** (lens only, Q-5): presence-per-fragment as validity is Exa's choice. Our streaming fragments complete row by row, and a null can be a real answer, so we track state per row (D4).
- **Dating.** exa-d was described as superseded by Skeleton in November 2026 (`01_A7` F15, F17; CF-003), so every lens statement is dated.

**Outline delta:** CONFIRMS HD-2 (typed derived columns; one engine). EXTENDS it with the validity rule (D4).

### F2 — Build systems give the theory: minimality, early cutoff, trace kinds, self-tracking, and why deep traces plus nondeterminism break correctness

**Claim:**
- **Minimality.** "A build system is minimal if it executes tasks at most once per build and only if they transitively depend on inputs that changed since the previous build" (Definition 2.1).
- **Early cutoff.** "When it executes a task and the result is unchanged from the previous build, it is unnecessary to execute the dependent tasks". Make and Excel lack it, and Shake and Bazel have it.
- **Self-tracking.** Excel is "self-tracking": "if a formula is modified, Excel will recompute it", whereas software build systems often need "a full rebuild even if just a single task has changed".
- **Trace kinds.** A *verifying trace* stores only hashes of a key's dependencies. A *constructive trace* also stores results, which enables sharing (cloud builds). A *deep constructive trace* looks "only at the terminal input keys". It "require[s] the tasks to be deterministic, as otherwise it is possible to violate correctness", and it "cannot support early cutoff".
- **Frankenbuild.** The worked failure is the "Frankenbuild" (Fig. 11): a non-deterministic intermediate is regenerated with a new hash, a downstream output is fetched from a deep trace, and the two "are inconsistent".

**Status:** VERIFIED
**Evidence class:** E4 (peer-reviewed; ICFP 2018)
**Evidence:** Mokhov, Mitchell, Peyton Jones, "Build Systems à la Carte", Proc. ACM Program. Lang. 2 (ICFP), Article 79, 2018, https://www.microsoft.com/en-us/research/uploads/prod/2018/03/build-systems.pdf (§2.1–§2.4, §4.2.1–§4.2.4, §6.4–§6.5, Fig. 3, Fig. 11). Text extracted from the PDF content streams; the ligature "fi" is dropped in the extraction.
**Retrieved:** 2026-11-29T23:31:06Z
**Implication for the spec:**
- Our planner must be minimal, with early cutoff and self-tracking (definition changes are inputs).
- Artifact keys are verifying-trace keys over immediate input values. Each row's previous version is its local constructive cache.
- Deep keys across stochastic nodes are forbidden (INV-E2-c; D3, D11).

**Outline delta:** EXTENDS INV-2 (key construction rule); CONFIRMS A6-057.

### F3 — Salsa: revision-tracked memoisation, "backdating", and durability classes

**Claim:**
- **Revisions.** Salsa tracks one global revision, incremented on every input set. For each tracked function it records the dependencies and "the revisions when their value last changed".
- **Backdating.** If a re-executed function's result equals the previous one, it can "backdate the result, meaning that we say that, even though the inputs changed, the output didn't".
- **Durability.** "Durability" classes record, per class, the last revision in which an input of that class changed. A function depending "only on high durability inputs" is validated without "travers[ing] the input edges one by one".

**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** https://salsa-rs.github.io/salsa/reference/algorithm.html ("The red-green algorithm"; §Backdating; §Durability); https://salsa-rs.github.io/salsa/reference/durability.html
**Retrieved:** 2026-11-29T23:33:03Z
**Implication for the spec:**
- Backdating is the row-level early cutoff we need for aggregate outputs: a recomputed dedup cluster or tier that did not change for a row must not invalidate that row (D10).
- Durability classes map onto **planning by fragment summary**. Columns whose inputs are rarely changing definitions can be validated per fragment without touching rows (D7).

**Outline delta:** EXTENDS A6-063 (plan from summaries).

### F4 — Bazel remote cache: an action cache keyed by action hash plus a CAS, and wrong hits when an input is untracked

**Claim:**
- **Two stores.** The remote cache stores "the action cache, which is a map of action hashes to action result metadata" and "a content-addressable store (CAS) of output files". Each action "has inputs, output names, a command line, and environment variables", declared explicitly.
- **Key incompleteness.** Bazel "does not track tools outside a workspace". With a compiler from `/usr/bin`, "two users with different compilers installed will wrongly share cache hits because the outputs are different but they have the same action hash".

**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** https://bazel.build/remote/caching (§Remote caching overview; §Known issues: "Bazel does not track tools outside a workspace")
**Retrieved:** 2026-11-29T23:33:03Z
**Implication for the spec:**
- The definition digest must cover every input that can change the output: code, model weights by digest, runtime class, prompt, parameters, guard limits and declared context.
- A sampled recompute audit plus a perturbation test detect an incomplete key (D3, D11). This is D1's D2 mitigation generalised to every column.

**Outline delta:** CONFIRMS A6-057; EXTENDS REQ-D1-06 to all definitions.

### F5 — Dagster: code version + data version, non-transitive "unsynced", user data versions as early cutoff, and a recommended partition count

**Claim:**
- **Two versions.** Dagster's versioning "is based on the idea that the result of an asset materialization shouldn't change as long as" the code and the input data are the same. It keeps a *code version* and a *data version*, and the default data version is "a hash of the code version together with the data versions of any inputs".
- **Unsynced.** "Unsynced" appears when the code version changed, the dependencies changed, or a parent's data version changed. "'Unsynced' status is not transitive".
- **User data versions.** A user-supplied data version lets a cosmetic code change (`10 + 10` for `20`) leave dependents synced, which is early cutoff.
- **Randomness.** With "an element of randomness … multiple materializations … will produce the same data version for different outputs".
- **Scale.** "We recommend limiting the number of partitions for each asset to 100,000 or fewer." The stated consequence of exceeding it is only that such assets "will likely have slower load times in the UI". It is a soft recommendation, not a hard limit (corrected after the W2 spot-check, 2026-11-30).

**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** https://docs.dagster.io/guides/build/assets/asset-versioning-and-caching (steps 1–4); https://docs.dagster.io/guides/build/partitions-and-backfills/partitioning-assets
**Retrieved:** 2026-11-29T23:31:06Z (versioning); 2026-11-29T23:33:03Z (partitions)
**Implication for the spec:**
- The semantics match ours at the *column-generation* level: definition digest ≈ code version, artifact key ≈ data version, projection hash ≈ user data version.
- At 5.1×10⁶ cells we would run 51× past the vendor's recommended partition count, a regime it does not design for. That weighs against an orchestrator as the holder of per-fragment or per-row state (D1); it is a soft limit, not a proof.
- The randomness caveat is why stochastic outputs are persisted and reused, never re-sampled (D11).

**Outline delta:** CONFIRMS A6-058, A6-059, A6-063 against an independent family.

### F6 — Spark Structured Streaming: exactly-once from replayable sources, logged offset ranges and idempotent sinks; `foreachBatch` is at-least-once unless keyed by `batchId`

**Claim:**
- **Exactly-once.** "The engine uses checkpointing and write-ahead logs to record the offset range of the data being processed in each trigger. The streaming sinks are designed to be idempotent for handling reprocessing. Together, using replayable sources and idempotent sinks, Structured Streaming can ensure end-to-end exactly-once semantics under any failure."
- **foreachBatch.** "By default, foreachBatch provides only at-least-once write guarantees. However, you can use the batchId provided to the function as way to deduplicate the output".

**Status:** VERIFIED
**Evidence class:** E4 (official docs)
**Evidence:** https://spark.apache.org/docs/latest/streaming/getting-started.html (§Fault Tolerance Semantics); https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html (§foreachBatch)
**Retrieved:** 2026-11-29T23:31:45Z; 2026-11-29T23:31:06Z
**Implication for the spec:**
- This is the same shape as ours, but at a coarser grain. Our "offset range" is the table version range `(v_prev, v_now]` (`24_E1` D3), and our `batchId` is the work-assembly `op_id` (D8).
- Spark gives none of: per-row validity, column-level invalidation, or definition-change backfills. Exa moved off Spark for scaling reasons (`01_A7` F15, "didn't scale linearly"; lens only).

**Outline delta:** CONFIRMS `14_B3` D12 (exactly-once = effects).

### F7 — Flink: barrier snapshots inside the engine; end-to-end exactly-once needs sinks that commit or roll back with checkpoints

**Claim:**
- **Barriers.** Flink's fault tolerance "continuously draws snapshots of the distributed data stream and operator state". Barriers separate "the records that go into the current snapshot" from the next.
- **End-to-end.** End-to-end exactly-once needs external systems that "provide a means to commit or roll back writes that coordinate with Flink's checkpoints", via `TwoPhaseCommitSinkFunction`. "A commit bundles all writes between two checkpoints."

**Status:** VERIFIED
**Evidence class:** E4 (official docs; project engineering post, 2018-02-28)
**Evidence:** https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/stateful-stream-processing/ (§Checkpointing, §Barriers); https://flink.apache.org/2018/02/28/an-overview-of-end-to-end-exactly-once-processing-in-apache-flink-with-apache-kafka-too/
**Retrieved:** 2026-11-29T23:33:03Z
**Implication for the spec:**
- Our sinks (the object store, table formats, serving replicas, the KE) share no transaction coordinator (`14_B3` D12). A 2PC sink across them would be the global transaction T8 rejects.
- The table commit is therefore the only atomic act, and derivation commits use it alone (D8).

**Outline delta:** CONFIRMS `14_B3` D12 "Why not (a)".

### F8 — Ray Data: a streaming executor over bounded blocks, with backpressure, warm actors and operator fusion; it moves references, not data

**Claim:**
- **Blocks.** Blocks are "the basic unit of data" in the object store, bounded "between 1 MiB and 128 MiB".
- **Streaming.** "Ray Data's streaming execution doesn't wait for one operator to complete to start the next". The executor "manipulates references to those objects, and doesn't fetch the underlying data".
- **Backpressure.** It "applies backpressure and stops launching tasks once enough data is buffered".
- **Operators.** Map operators run on tasks or actors, and an `OperatorFusionRule` "combines a chain of physical map operators into a single map operator".

**Status:** VERIFIED
**Evidence class:** E4 (official docs)
**Evidence:** https://docs.ray.io/en/latest/data/data-internals.html (§Blocks, §Operators and planning, §Streaming execution, §Memory management)
**Retrieved:** 2026-11-29T23:31:06Z
**Implication for the spec:**
- A streaming batch executor of this kind can run the *execution* half: fused CPU stage groups, warm GPU actors, backpressure.
- It holds no durable state, memo or validity. That is why the derivation state lives in the table (D1, D9). E3 owns the engine choice.

**Outline delta:** CONFIRMS A6-065 (bottleneck stages, persistent workers).

### F9 — Lakehouse change consumption is row-change-shaped and retention-bounded: Delta CDF and Iceberg incremental reads

**Claim:**
- **Delta CDF.** Delta's Change Data Feed "track[s] row-level changes between versions" and records whether each row "was inserted, deleted, or updated". It records "only changes made after you enable" it. Its files "follow the retention policy of the table … if you run the VACUUM command, change data feed data is also deleted".
- **Iceberg incremental reads.** They take a `start-snapshot-id` (exclusive) and an `end-snapshot-id`. They return "only the data from append operation" and "cannot support replace, overwrite, delete operations".

**Status:** VERIFIED
**Evidence class:** E4 (official docs)
**Evidence:** https://docs.delta.io/latest/delta-change-data-feed.html; https://iceberg.apache.org/docs/latest/spark-queries/ (§Incremental read)
**Retrieved:** 2026-11-29T23:33:03Z
**Implication for the spec:**
- **Row-change feeds are the wrong unit for column backfills.** A column patch over 10¹¹ rows is, to a row-change feed, 10¹¹ "updates". Downstream consumers need *column-level, key-level* change: which rows' artifact keys changed (D6).
- Change retention is bounded, so a consumer past retention must resync from a cut. The FC-1 `RESYNC_REQUIRED` rule (`14_B3` D9) has the same shape.

**Outline delta:** EXTENDS `24_E1` F2 (change files); CONFIRMS `14_B3` F5.

### F10 — Differential dataflow: maintaining computations as their inputs change

**Claim:** Differential dataflow is "a computational framework … intended for efficiently performing computations on large amounts of data and maintaining the computations as the data change". Once a program runs, "you can change the data inputs … and differential dataflow will promptly show you the corresponding changes in its output … in as little as milliseconds".
**Status:** VERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** https://timelydataflow.github.io/differential-dataflow/introduction.html
**Retrieved:** 2026-11-29T23:33:03Z
**Implication for the spec:**
- This is the compared option for **cross-row aggregates** (dedup clusters, host statistics, link-graph features), where change-in → change-out maintenance beats a periodic recompute.
- It is deferred at C0 because its maintained state (arrangements) must be resident (D10).

**Outline delta:** none (alternative).

### F11 — OpenLineage: lineage as job/run/dataset events with facets, not per-row

**Claim:**
- **Object model.** OpenLineage's model has Jobs, Runs (a `runId` UUID, "recommended to use UUIDv7"; a `parent` facet) and Datasets. A Dataset is "a table" or an object in a bucket, and per-run subsets ("a time partition … that was read or written") go into Input/Output facets.
- **Event kinds.** Design-time `JobEvent`/`DatasetEvent` are separate from runtime `RunEvent`.

**Status:** VERIFIED
**Evidence class:** E4 (open standard docs)
**Evidence:** https://openlineage.io/docs/spec/object-model
**Retrieved:** 2026-11-29T23:33:03Z
**Implication for the spec:**
- Dataset-level lineage suits the *control plane*: definition activations, backfill runs, cuts.
- It cannot answer "which 3×10⁸ rows used parser@v7 on template P". That needs row-level lineage, which the table already holds implicitly (D12).

**Outline delta:** EXTENDS INV-5 (two lineage granularities).

**Read from earlier notes** (cited, not re-fetched):
- Percolator's observers: at most one committed observer transaction per change, message collapsing, and a notification that is "not atomic" with its trigger (`14_B3` F4).
- Watermarks are not completeness (`14_B3` F8).
- Lance: "a missing column reads as NULL"; row addresses change on compaction while stable row ids do not; Merge conflicts retryably with Append (`24_E1` F1). Iceberg v3 row lineage (`24_E1` F2).
- Skeleton: one engine for streaming and backfills, SQS pointers plus row masks, accumulators and a shared committer, dual-write backfill on "up to 4,000 GPUs" (`01_A7` F15; `04_A4` F8 and chronology row 49).

---

## 2. Interfaces (CT ids produced and consumed)

| Contract | Direction | Semantics owned here |
|---|---|---|
| **CT-E2-1 Derived-column registry** (new) | **produced** → planners, workers (E3), G5, FC-1 producer, K1, K2, E5; definition families from D1 (CT-D1-04), D2, D3, G1, G2 (CT-G2-01), H5, F2 | One record per `(column_id, definition_digest)` (§3). It also holds the **desired-generation register**, `column_id → {serving: g, building: g′?}`, updated only by fenced CAS (INV-12). Lifecycle `draft → shadow → building → serving → retired` |
| **CT-E2-2 Work descriptor** (new; realises DI-071) | **produced** → E3 execution engine; E4 transport (pointers only) | `{work_id, attempt_id, shard, base_version, fragment_id, fragment_version, row_range, stable_row_ids_ref, visible_mask_ref, column_group, generation, definition_digest, input_columns[], expected_input_keys_ref, priority_class, budget_owner}`. `work_id` is logical and stable. `attempt_id` changes per execution |
| **CT-E2-3 Candidate output** (new) | worker → shard commit authority | An immutable, create-only column file plus a sidecar. Per row: `{stable_row_id, obs_id, state, artifact_key, value?, reason?, carried_from?, gate_version?, applied_components?}`. File level: `{work_id, attempt_id, generation, definition_digest, runtime_cert_id, row_id_digest}`. Positional-only outputs are invalid (INV-E2-b) |
| **CT-E2-4 Binding and fragment summary** (new) | **produced** (in the docs table and the KE stack's derived tables) → G5 P1, FC-1 producer, E5 affected-set, K2 | Per row and column: `(state, artifact_key)`, under a column file's `(generation, definition_digest)`. Per fragment and column: `{generation, definition_digest set, state counts, applied-component set, min/max t_derive, sealed?}` |
| **CT-E2-5 Derivation completion** (new) | **produced** → G5 (P1 document-complete set), FC-1 (CT-068) emission, the content-head advance (E1), K2 lane components | The committed version range of a docs shard plus, per row, the set of *views* whose required columns became complete in that range. The table's version log is the authority. A notification is a pointer (`24_E1` D3) |
| **CT-E2-6 Impact plan** (new) | **produced** → control plane approval, the budget ledger (INV-6), K4, E5 | For a proposed `(column, definition)` activation: affected rows by tier, downstream cascade estimate (the projection-change fraction from a shadow sample), GPU-h, $, wall time per fleet option, dual-write overhead. Activation requires an approved plan above thresholds (D6) |
| **CT-E2-7 Lineage query** (new) | **produced** → E5, K2 ("why did URL X change?"), K3, F2/F4, K1 | Backward: `explain(row | read-set token, column) → {obs_id, payload digest, definitions, input keys, gate decisions, runtime}`. Forward: `affected(predicate over definition component, runtime, obs set, input key) → fragment set → row set`, evaluated over summaries and then rows (D12) |
| CT-074 (CT-B3-10) `ObservationCommitted` | consumed | Version ranges of `obs` shards. They trigger the streaming lane (D9) |
| CT-E1-2 cut record · CT-E1-3 commit operation · CT-E1-1 blob read · CT-E1-4 root registration | consumed | All derivation commits are `append` / `column-patch` operations through the shard committer, with `op_id` and epoch. Backfills register their base cut as a retention root. Inputs are read by immutable refs |
| CT-016 model gateway; CT-G2-03 encode profile, CT-G2-04 equivalence certificate | consumed | Model-backed definitions name a space or model digest and a runtime class. A runtime without a certificate cannot produce a binding (D11) |
| CT-068 FC-1 | consumed as the record schema; E2 decides *when* a record is due | Emission is gated on the FC-1 column set's artifact keys (D9) |
| CT-071 deny set | consumed | The planner and replays exclude purged rows. Purge tombstones are terminal (D13) |
| CT-066 release manifest | consumer of CT-E2-4/5 | Manifests name column generations per view, so G5 can carry two generations during a migration (`14_B3` D6) |
| CT-064 capacity worksheet | consumed + deltas | Register deltas |

---

## 3. Data model

**Column definition** (CT-E2-1; one row per definition digest):

```
ColumnDef {
  column_id            name@major                 -- a major bump = a new column (breaking type change; E5 migrates consumers)
  owner_row            D1 | D2 | D3 | G1 | G2 | H5 | F2 | …
  table                docs | ke.<table> | <aggregate side table>
  value_type           schema@minor; null_semantics ∈ {none, valid_null(reason enum)}
  inputs[]             {source: column_id | base field, projection: field path, null_policy: propagate | compute | not_required}
  dynamic_inputs[]     declared kinds recorded per row: definition components (e.g. template profile id@v), aggregate lookups
  context[]            declared context fields that affect output (e.g. url_key, final_url, base_href, representation profile)
  predicate            applicability over cheap inputs (tier, source_format, language, ke_selected, …) → NOT_REQUIRED
  kind                 row_local | aggregate | external
  determinism          deterministic | numeric_equivalent(cert) | stochastic
  gate                 exact | approximate{fn@version, reference: last_materialised_source, max_carry_age}
  resource_class       cpu | gpu_embed | gpu_model | llm          -- E3 batch hints: bytes, tokens, memory (A6-049)
  seal_class           blocking | late
  required_for[]       views: lexical | filter | doc_obs_map | vector | features | content_head | fc1 | ke.<x>
  retry_policy         max_attempts, backoff, alternate_profile?   -- then FAILED_TERMINAL
  definition_digest    H(code digest, model/space digest + runtime class, prompt@v, params, output schema@v,
                         guard limits, inputs, context, predicate, gate)
  eval_report_id       K1 gate evidence for building → serving
}
```

**Binding** (CT-E2-4; per row version × column, stored in the column file next to the value):

```
row:    (doc_key, obs_id, stable_row_id)          -- docs; KE derived tables key on their own logical ids
state:  NOT_REQUIRED | MATERIALISED | VALID_NULL(reason) | CARRIED | FAILED_RETRYABLE(n, class) | FAILED_TERMINAL(class)
key:    artifact_key = H(definition_digest, [identity(input_i)], H(context))          -- 16 B
value:  inline (labels, scores, vectors) or a ref into a content pack (content_doc, CT-E1-1)
extras: carried_from (artifact_key), gate_version, applied_components[]  -- only when present
file-level: generation, definition_digest, runtime_cert_id, work_id, t_derive
```

`identity(input)` is the input binding's `artifact_key` for a derived input. For a base input it is the payload digest (D3). A `VALID_NULL` input has identity `H("null", reason)`. A `NOT_REQUIRED` input makes the consumer `NOT_REQUIRED` unless its `null_policy` says otherwise.

**Fragment column summary** (per fragment × column; in the table's fragment metadata or a side table at the same version): `{generation, definition digests present, counts by state, applied-component set (exact up to 64 values, else a filter), min/max t_derive, sealed}`. It is ≈ 256 B per cell, ≈ 1.3 GB in total.

**The three identities and three orders** (re-derives CL-190):

| Concern | Identity / order | Valid across | Used for | Never used for |
|---|---|---|---|---|
| Physical alignment | `(fragment, version, offset)` | one table version (INV-E1-a) | positional column files inside one fragment version | binding a value to a row after any rewrite |
| Logical identity | `(doc_key, obs_id)` + stable row id; KE: `claim_id`, `entity_id` | forever | binding, lineage, purge scope | ordering versions |
| Source-revision order | per representation: generation `g` and W1 `t_fetch`; per entity: `rev` | forever | which row version is current; per-key apply order (INV-13) | alignment; deciding derivation validity |

`entity_id` is never an alignment key for web-stack columns. KE merges change it, and that is the F stream's concern (`14_B3` D1).

**The derivation DAG at C0** (the definitions belong to their owner rows; E2 fixes the node kinds and the rules):

| Node (column) | Owner | Kind | Resource | Static inputs | Predicate | Determinism | Gate | Seal | Required for |
|---|---|---|---|---|---|---|---|---|---|
| `content_doc` (IR) | D1 | row-local | CPU (P0) | payload digest + fetch context | payload-bearing, supported type | deterministic | exact | blocking | content head, all below |
| `content_doc_rich` (PDF/OCR tiers) | D1 | row-local | GPU (P1/P2) | payload, `content_doc` | PDF, table-dense T0, scans | stochastic (P2) | exact | late | via the selector below |
| `content_eff` (selector) | D1 | row-local | CPU | `content_doc`, `content_doc_rich` | — | deterministic | exact | blocking | projections |
| projections {main, embed, claim, dedup} | D1 | row-local | CPU | `content_eff` | — | deterministic | exact (hash per projection) | blocking | gates for G2, F2, D3 |
| `metadata` (dates, language, canonical, structured) | D2 | row-local | CPU | `content_eff`.head, obs headers | — | deterministic | exact | blocking | filter view, FC-1 |
| `classes` (category, etc.) | D2 | row-local | CPU/GPU small | metadata, main projection | — | numeric_equivalent | exact | blocking | filter view, routing |
| `fingerprints` + `quality` | D3 | row-local | CPU | dedup projection, IR quality | — | deterministic | exact | blocking | dedup, selection |
| `passages` (spans) | H5 | row-local | CPU | IR blocks | — | deterministic | exact | blocking | passage vectors, highlights |
| `lexical` (analysed terms) | G1 | row-local | CPU | text projection | — | deterministic | exact | blocking | lexical view |
| `mentions` | D2 → F2 | row-local | CPU | main projection, metadata | — | deterministic | exact | blocking | FC-1 |
| `doc_vec` | G2 | row-local | GPU embed | embed projection | candidate admitted to the served set | numeric_equivalent | approximate (simhash vs reference, `36_G2` D9) | blocking | vector view |
| `passage_vecs` | G2 | row-local | GPU embed | passages, `content_eff` | tier = T0 | numeric_equivalent | approximate | blocking | T0 vector view |
| `dedup_cluster` → canonical `doc_key` | D3 | aggregate | CPU | fingerprints (all rows) at a cut | — | deterministic per cut | per-row value | late (narrow export) | serving membership |
| `selection`, `value_tier` | D3 | aggregate + external (CT-018) | CPU | quality, cluster, link features, demand | — | deterministic per cut | per-row value | KV narrow group (`24_E1` D6(6)) | build, predicates |
| `link_features` | D3 / C2 | aggregate | CPU | outlinks (all rows) | — | deterministic per cut | per-row value | KV narrow group | selection, ranking features |
| `entity_links` | F5 (KE) | external | — | KE at `K_n` | — | — | per-row value | release view | entity joins (`14_B3` D9) |
| FC-1 record | E2 rule, E4 transport | emission | — | keys of text, metadata, language, classes, mentions | processed | — | early cutoff on the keys | — | F2 |
| `claim_extraction` (KE stack table) | F2 | row-local over FC-1 | LLM | claim projection, extractor definition | `ke_selected` (≤ 10%) | stochastic | exact on the claim projection | KE table | KE construction |

Index segments are not columns. G5 builds them from columns at a cut. Claims are a **KE-stack derived table** on the same substrate and under the same rules, but with their own tables and commit authority (HD-1). They therefore never block a docs fragment from sealing.

---

## 4. Decisions

### D1 — The derivation layer is a control layer over the table; engines are below it

**Decision:**
- E2 specifies four components, format- and engine-neutral (Q-7):
  - (1) the typed **column registry** with its desired-generation register (CT-E2-1);
  - (2) **bindings and fragment summaries** stored *in* the versioned tables (CT-E2-4);
  - (3) a **planner** that turns desired state minus actual state into work descriptors (CT-E2-2);
  - (4) the **shard commit authority**, which is E1's per-shard fenced committer extended with an accumulator (D8).
- **Execution** belongs to a streaming batch engine (F8 class), and **GPU serving** to the shared plane (E3, CT-016). Transport and change feeds belong to E4.
- The **control plane** for definition lifecycles (shadow runs, impact plans, approvals, run lineage) may use an asset-orchestrator pattern at column-generation granularity (F5, F11). It never holds per-cell state.

**Options considered:**
- (a) an asset orchestrator holding materialisation state per partition (F5);
- (b) a stateful stream processor with a lakehouse sink (F6, F7);
- (c) Percolator-style per-row transactions with observers (`14_B3` F4);
- (d) **a purpose-built control layer with state in the table (chosen)**;
- (e) exa-d's presence-per-fragment model (F1).

**Why not the others:**
- (a) fails on cardinality: 5.1×10⁶ (fragment, column) cells against a 10⁵-partition guidance, and rows are 10¹¹.
- (b) gives exactly-once for row streams but has no column-level invalidation, no definition-change backfill and no per-row validity. A 2PC sink across our stores is the global transaction T8 rejects (F7).
- (c) pays a distributed transaction per document per stage, ≈ 10⁵–10⁶ small transactions/s. Lock cleanup "potentially delays transaction commit by tens of seconds" (`14_B3` F4). Group commits on fragments do the same job with ≈ 64 commits/s.
- (e) is the closest option. It loses valid-null vs missing, not-applicable rows and partially complete streaming fragments (D4).

**Invariant:** INV-2, INV-3, INV-16.
**Failure mode:** a second writer bypasses the commit authority (a "quick fix" script patching columns). *Mitigation:* only the shard committer holds the catalog epoch (`24_E1` D3). A static check rejects any table write path outside CT-E1-3.
**Evidence class:** E5 on E4 (F5–F8; `14_B3` F4); E1 lens (F1)
**Outline delta:** EXTENDS HD-2 (the derivation half of "one engine"); CONFIRMS DI-135's lifecycle split (`41_H2` D2: "derived data to E2").

### D2 — The DAG: typed definitions, static and recorded dynamic dependencies, predicates, three node kinds, stage groups, acyclic

**Decision:**
- **Definitions.** Every derived column is a `ColumnDef` (§3). Registration type-checks the definition: input types match producers, and the output schema is compatible with registered consumers (additive within a major version). Execution order follows the graph, never a script (F1).
- **Dependencies.** *Static* dependencies are declared. *Dynamic* dependencies are recorded per row as `applied_components`: for example D1's applied template profile (`21_D1` D2), or the definition parts a row actually exercised. This is the monadic-task, dynamic-dependency case of F2, and it keeps a profile change from re-keying the corpus.
- **Predicates.** A predicate decides applicability: passage vectors only in T0; claims only for `ke_selected`. A false predicate yields `NOT_REQUIRED`, which counts as complete.
- **Node kinds:**
  - **row-local**: the output for row r depends only on r's inputs. This is nearly every node; it is parallel by fragment and incremental by row.
  - **aggregate**: the output for r depends on many rows (dedup clusters, link features, tier assignment). Handled by D10.
  - **external**: the value comes from another stack or plane through a feed (entity links at `K_n`, demand aggregates CT-018). It is consumed per row as a value.
- **Stage groups.** Nodes are grouped by resource class and latency into **stage groups**, the unit of scheduling and commit:
  - **G-CPU** fuses the CPU nodes: `content_doc` → projections → metadata → classes → fingerprints → passages → lexical → mentions;
  - **G-EMB** runs `doc_vec` and `passage_vecs`;
  - **G-RICH** runs the GPU content tiers in the background;
  - **G-AGG** runs the aggregates;
  - the KE stack's **G-LLM** runs `claim_extraction`.
  Fusion is the engine optimisation of F8. Each column keeps its own state, so a classifier crash does not discard a valid parse.
- **Acyclic.** The graph must be acyclic at registration (Excel-style cycle refusal; F2). **Feedback goes only through new inputs at a later cut** (INV-E2-d). Demand → crawl → a new observation is legal. `value_tier` → `passage_vecs` is legal. A definition that reads its own downstream output is rejected.

**Options considered:**
- (a) static dependencies only;
- (b) **static + recorded dynamic dependencies (chosen)**;
- (c) one column per pipeline variant;
- (d) allowing cycles with fixpoint iteration.

**Why not the others:**
- (a) forces a digest over all possible components, so one new template profile among thousands per day re-keys every document (`21_D1` §7.3 (i)).
- (c) is the duplication exa-d was built to remove (F1).
- (d) gives no convergence bound and no clean cut for publication.

**Invariant:** INV-2 (logical content is a function of inputs ≤ cut and active definitions); INV-E2-d.
**Failure mode:** a dynamic dependency read at runtime is not recorded, so a later change to it is not seen. *Mitigation:* definitions read components only through a recording accessor. The sampled recompute audit (D11) catches the residual.
**Evidence class:** E5 on E4 (F2, F8); E1 lens (F1)
**Outline delta:** CONFIRMS HD-2 (typed derived columns); EXTENDS the ledger's linear "parse → … → index feeds" into a typed DAG with three node kinds.

### D3 — Artifact identity: keys over immediate input values and declared context, never `obs_id`; bindings tie keys to rows

**Decision:**
- **Key rule.** `artifact_key = H(definition_digest, identity(input₁) … identity(inputₙ), H(declared context))`, where `identity` is the input's own `artifact_key` (derived input) or the payload digest (base input). The row binding records the key; `obs_id` lives in the row, not in the key.
- **Consequences:**
  - (i) a **byte-identical refresh** creates no new row version at all (a pointer observation, `24_E1` D4), and even a re-parse of identical bytes yields the same key (INV-24);
  - (ii) **early cutoff:** if a new extractor leaves the embed projection unchanged for a row, the `doc_vec` key is unchanged and nothing downstream runs (`21_D1` D3);
  - (iii) **purge scoping:** context includes `url_key` wherever D1 declares it, so a URL's artifacts are its own and a purge deletes exactly them (`21_D1` D2 (b); E1 D4 defers cross-URL sharing).
- **Reuse.** The **local constructive cache** is the key's own history: the previous row version of the same `doc_key` (found through E1's primary-key index) and retained selected artifacts. If the desired key equals a selected key, the value is copied into the new row version with state `MATERIALISED` and no compute. Cross-URL reuse (a global CAS, F4) is deferred with E1 D4's switch condition.
- **Gated reuse** (approximate early cutoff). A definition may declare a versioned gate, e.g. G2's simhash gate. When the gate accepts a *different* input, the binding is `CARRIED` with `carried_from` and `gate_version`. The gate compares against the **reference** (the last materialised source), not the previous observation, and has a maximum carry age (`36_G2` D9). This is the only sanctioned way a value outlives its own input, and lineage shows it (INV-5).
- **Immediate, not deep.** Keys chain one level at a time (verifying/constructive traces). They are never computed from terminal inputs across a node whose determinism is not `deterministic`, because deep traces with nondeterministic tasks produce Frankenbuilds (F2) (INV-E2-c).

**Options considered:**
- (a) `H(definition, obs_id)` (B3's literal reading);
- (b) a payload digest only, cross-URL;
- (c) **immediate input values + declared context (chosen)**;
- (d) deep keys over terminal inputs.

**Why not the others:**
- (a) turns every refresh into new keys, so the change gate becomes a special case and re-parse runs 88,459/s instead of 70,602/s.
- (b) breaks relative-link resolution and purge scope (`21_D1` D2).
- (d) loses early cutoff and is incorrect with stochastic nodes (F2).

**Invariant:** INV-2 (one selected output per key; refined: the input identity is the value read), INV-24, INV-E2-c, INV-5.
**Failure mode:** **an incomplete key** (Bazel's untracked tool, F4). An output-affecting input is missing from the digest, so two different outputs share one key and a stale value is reused. *Mitigation:*
- CI perturbs each declared input, context field and runtime-class field, and asserts either a key change or an identical output;
- a sampled recompute audit (D11) compares stored and recomputed values for deterministic columns;
- model weights are named by digest, never by tag (`36_G2` D8).

**Evidence class:** E5 on E4 (F2, F3, F4, F5)
**Implication for the spec:** RESOLVES CF-D1-3. B3's "ordered input ids" are the identities of the values read. This is consistent with `21_D1` D2 and `36_G2` CT-G2-02.
**Outline delta:** REFINES INV-2 and `14_B3` D1 (derived artifact identity).

### D4 — Materialisation state: a closed state set separate from the value, a declared validity rule, per-row storage, per-fragment summaries

**Decision:**

| State | Meaning | Complete? | Consumable as input? | Retry? |
|---|---|---|---|---|
| *(no binding at a desired generation)* | pending | no | no | planner schedules |
| `NOT_REQUIRED` | the predicate is false, or an input is `NOT_REQUIRED` under `null_policy: not_required` | **yes** | consumers see "absent" | re-evaluated when predicate inputs change |
| `MATERIALISED` | computed; the value may legitimately be empty (zero passages, empty list) | yes | yes | no |
| `VALID_NULL(reason)` | computed; the answer is "none / unknown" (no publication date; language undetermined; a JS shell `empty_suspected_client_rendered`, `21_D1` D8) | yes | yes, with identity `H("null", reason)` | no |
| `CARRIED(from, gate)` | the gate accepted reuse of a prior value | yes | yes (identity = the carried key) | no |
| `FAILED_RETRYABLE(n, class)` | transient: OOM, timeout, gateway unavailable, guard tripped under one profile | no | no (blocks dependents) | yes, up to `max_attempts`, optionally on an alternate profile |
| `FAILED_TERMINAL(class)` | a deterministic failure under this definition (decode or parse failure, schema violation, poison input) | **yes** (for sealing) | no; dependents become `NOT_REQUIRED(upstream_failed)` | only under a new definition |

- **The validity rule** (INV-E2-a, re-deriving CL-188): a value of column c in row r is valid iff (1) the binding's state ∈ {`MATERIALISED`, `VALID_NULL`, `CARRIED`}, (2) its column file's generation ∈ c's desired set, and (3) its key equals the key the planner derives from r's current input bindings. **Presence of a column file is never validity.** Formats make that conflation easy: "a missing column reads as NULL" (`24_E1` F1).
- **Outcome mapping.** Each definition maps its own outcome enum onto these states at registration. D1's `empty_legitimate` → `MATERIALISED` (empty IR). `unsupported_format` → `VALID_NULL(unsupported)`. `guard_tripped(time)` → `FAILED_RETRYABLE` with an alternate profile. `decode_failed` → `FAILED_TERMINAL`.
- **Storage.** The state (1 B, run-length-friendly) and the 16 B key sit next to the value in the column file. Generation and definition digest are column-file metadata, not per row. Fragment summaries aggregate counts.
- **Fail loud** (INV-8). The `VALID_NULL` share and the `FAILED_*` rates per (column, generation, slice) are K2 metrics. A `VALID_NULL` share that moves by more than a threshold between `serving` and `building` **blocks activation** (D5). "40% of pages lost their date" must look different from "40% of pages have no date".

**Options considered:**
- (a) presence per fragment (F1);
- (b) NULL value = not computed;
- (c) an external bookkeeping table per backfill;
- (d) **in-row state + key, with summaries (chosen)**.

**Why not the others:**
- (a) cannot represent a row that is not applicable, a legitimate null, or a half-complete OPEN fragment in the streaming lane.
- (b) re-computes legitimate nulls forever (the "date extractor runs every day on dateless pages" loop) and hides failures.
- (c) diverges from the table under concurrent compaction, and exa-d's authors explicitly avoided it (F1).

**Invariant:** INV-E2-a, INV-3 (readiness = output-complete), INV-8, INV-15 (unknown is not false; a `VALID_NULL` date is unknown, never "undated").
**Failure mode:** a retryable failure never resolves, so a fragment never seals and small files accumulate. *Mitigation:*
- `max_attempts` (PROPOSED 5 with exponential backoff, ≤ 6 h), then `FAILED_TERMINAL(exhausted)`;
- an OPEN-fragment age alarm (PROPOSED p99 ≤ 30 min);
- an oversized-item path, so one poison document cannot repeatedly kill a GPU worker (A6-049).

**Evidence class:** E5 on E4 (`24_E1` F1; F5 "Unsynced" ≠ "materialised"); E1 lens (F1)
**Outline delta:** RESOLVES A2-138 / CL-188 (LEAD → re-derived with mechanism); CONFIRMS DI-073.

### D5 — Definitions, generations and activation: commit ≠ activation; at most two desired generations; rollback moves forward

**Decision:**
- **Generations.** A **generation** is a non-reused, monotone integer per column, minted by the control plane and bound to one definition digest. The desired-generation register holds `{serving: g_s, building: g_b?}` per column and changes only by fenced CAS with an `op_id` (INV-12).
- **Lifecycle:**
  - `draft` → `shadow`: computed on a stratified sample only, never bound to serving rows, and producing the impact plan (D6);
  - → `building`: approved; streaming **dual-writes** both generations for new rows, and the planner backfills older rows;
  - → `serving`: K1's gate has passed and the column is output-complete at a cut for the views that need it (P3 readiness, `14_B3` D6);
  - the old serving generation → `retired`: retained for rollback until its retention expires.
  A release names column generations per view, so G5 can carry both during cutover and the router pairs encoders with views (`14_B3` D6; `36_G2` D8).
- **The binding condition** (one conditional boundary, REQ-A6-02). A candidate output binds to a row only if all of these hold when the authority commits:
  - (a) its generation ∈ the desired set;
  - (b) its definition digest equals that generation's digest;
  - (c) its recorded input keys equal the row's current input bindings;
  - (d) the row version is current and not purged.
- **Late and stale results** fail one of the four conditions. Their files are retained as **inactive candidates** and never bound.
- **Rollback.** A rollback mints g_new bound to the *old* digest. The planner then reuses, by key, only artifacts that were **selected** (bound) under an earlier generation. It never adopts an inactive candidate from abandoned in-flight work. Rows whose inputs changed since then recompute.

**Tests required by REQ-A6-02:**
- (i) desire E5; deliver a late E4 result; assert it is stored and unbound;
- (ii) roll back to E4's digest under g_new; deliver an abandoned E4 in-flight result; assert it is not bound, while previously selected E4 artifacts are reused by key.

**Options considered:**
- (a) activation by model-name comparison;
- (b) one desired generation with stop-the-world cutover;
- (c) **≤ 2 desired generations with dual-write (chosen)**;
- (d) unlimited concurrent generations.

**Why not the others:**
- (a) is A6-058's write-skew trap: a name is not a fence.
- (b) makes every migration either a freshness gap (new rows lack the new column) or a streaming stall. Exa does dual-write (`01_A7` F15; lens).
- (d) multiplies streaming GPU load per concurrent experiment. Shadow covers experiments without binding.

**Invariant:** INV-12, INV-11 (a release pairs matched generations), INV-6 (a building generation's backfill is charged to a named owner), INV-3.
**Failure mode:** a zombie GPU worker resumes after a migration and commits old-generation fragments. *Mitigation:* the condition (a)–(d) check at the authority. Rejects are counted by reason, and a non-zero `stale_generation` rate after cutover is expected noise. A *growing* rate means a fleet still runs the old definition, and it pages.
**Evidence class:** E5 on E4 (F5; `14_B3` F11); E1 lens (`01_A7` F15 dual-write; `04_A4` F8)
**Outline delta:** CONFIRMS A6-058 / DI-083; makes REQ-A6-02 testable here.

### D6 — Selective invalidation: every trigger is "desired key ≠ bound key", scoped, gated and priced before it runs

**Decision.** Five triggers, one mechanism:

| Trigger | What changes | Scope found by | Cascade stops at |
|---|---|---|---|
| New observation (input change) | a new row version `(doc_key, obs_id)`; base identity = the new payload digest | the CT-074 version range | the first node whose value identity is unchanged (exact), or a gate accepting reuse (`CARRIED`) |
| Definition change | a new generation for column c | summaries: every fragment holding c at `g_s`; **narrowed by `applied_components`** when only one component changed | per row, the first downstream node whose input identity is unchanged |
| Aggregate change (cluster, tier, link features) | per-row projected values | the per-row value diff published by the aggregate (D10) | rows whose projected value is unchanged (backdating, F3) |
| Predicate change (e.g. T1 → T0) | applicability | the tier diff | `NOT_REQUIRED` → required schedules work. Required → `NOT_REQUIRED` keeps the artifact retained for key reuse (hysteresis) |
| Repair (an extractor bug, E5) | the desired state of an affected set | the lineage query (CT-E2-7), forward, by definition component, runtime or host | as above, after a fixed definition is minted |

- **The impact plan** (CT-E2-6) is mandatory before any `shadow → building` move. A shadow run over a stratified sample (PROPOSED 10⁵ rows per tier × layout slice) measures the **projection-change fraction** of every downstream node and extrapolates rows, GPU-h, $ and wall time. Activation above a threshold needs explicit approval, charged to a budget owner (INV-6). PROPOSED auto-approve: ≤ 1% of rows or ≤ $10k; operator-level thresholds are a K4/I4 policy. A whitespace fix whose embed projection change fraction is 0 costs ≈ 0 GPU-h. The same fix, if it altered every projection, would cost $1.25M. The plan makes that visible before it is spent.
- **Claims gating** (the number that matters). `claim_extraction` keys on the **exact** claim projection, with no similarity gate, because claims are literal (`21_D1` D3). A re-observed document whose claim projection is unchanged reuses the extraction artifact. F2 still records a new support (claim rows carry the new `obs_id`, `14_B3` D1) with CPU work only. The FC-1 record carries the claim-input key so F2 can tell. This turns `ke_docs_per_day` from 10% of all successes into 10% of *discovery + claim-projection-changed* documents: −20% to −50%, ≈ $0.28M–$0.70M/month (§0).
- **Never delete to invalidate.** Old artifacts stay retained (rollback, lineage) until GC. Invalidation changes desired state only. That is exa-d's "invalidate", without losing the old value (F1).

**Options considered:**
- (a) dirty bits propagated transitively (Excel, F2);
- (b) re-run every downstream node of a changed node;
- (c) **key-diff with early cutoff, gates and priced activation (chosen)**;
- (d) time-based periodic full recompute.

**Why not the others:**
- (a) over-approximates. It marks every dependent dirty even when the value did not change, which is exactly the 181k GPU-h cascade.
- (b) is not minimal (F2 Definition 2.1).
- (d) wastes ≈ the whole GPU budget per cycle and still lags.

**Invariant:** INV-24, INV-6, INV-2, INV-E2-a.
**Failure mode:** **a real semantic change slips under an approximate gate** (one changed number on a page). *Mitigation:*
- exact-hash projections for claims;
- the reference-based gate and the maximum carry age for embeddings (`36_G2` D9);
- a K1 slice comparing carried vs fresh vectors on a sample.

Second failure mode: **the impact plan underestimates**, for instance because the shadow sample misses a layout class. *Mitigation:* the backfill runs under a budget reservation. Spend past 1.5× the plan pauses it and asks for re-approval.
**Evidence class:** E5 on E4 (F2, F3, F5, F9); worksheet rows
**Outline delta:** EXTENDS REQ-B2-08 (gating applies to claims, not only embeddings); RE-BASES `ke_docs_per_day` (Register deltas).

### D7 — The planner: one code path for streaming and bulk, planned from summaries, converging after any failure

**Decision:**
- **Two triggers, one diff function.**
  - **Event-driven:** each committed version range (CT-074 for `obs`, CT-E2-5 for docs) yields per-row diffs for the next stage groups. These are Percolator-style observers with collapsing: several changes of one row inside a window produce one work item (`14_B3` F4).
  - **State-driven:** periodically, and on every desired-generation change, the planner compares fragment summaries with the desired state. It drills to rows only for fragments with mixed coverage (A6-063).
  Both emit CT-E2-2 descriptors with a *logical* `work_id = H(shard, fragment, column group, generation, row range, base version)`. Re-planning after a crash re-emits the same `work_id`s for unfinished work, so convergence follows from idempotence (F1; A6-071).
- **Priority classes** (E3 schedules, E2 tags): `fresh` (L1i-critical: new or changed rows), `meta` (KV touches), `repair`, `backfill`, `shadow`. Backfill yields to fresh (A6-065) and is paused before any accepted observation is dropped.
- **Durability-style shortcut** (F3). A fragment whose summary shows every row of column c at `g_s` with one definition digest, and no input-column generation change since, is validated without reading rows. In steady state that covers most of the 3.4×10⁵ fragments.
- **Planning cost.** All summaries are ≈ 1.3 GB, so a whole-corpus diff is a memory scan of seconds to minutes. Row drills read only state and key columns (17 B/row).

**Options considered:**
- (a) separate streaming and backfill pipelines;
- (b) **one diff over two triggers (chosen)**;
- (c) state-driven only (periodic scans);
- (d) event-driven only.

**Why not the others:**
- (a) is the two-code-path divergence that exa-d and Skeleton both removed (F1; `01_A7` F15).
- (c) misses the L1i budget: the queue allocation is 20 s.
- (d) cannot express a definition change or recover a lost notification. Queues are not the replay authority (A6-051).

**Invariant:** INV-2 (schedule independence), INV-16.
**Failure mode:** **planner storms.** A definition change on a 10¹¹-row column emits 3.4×10⁵ fragment items at once and starves fresh work. *Mitigation:* backfill items are admitted through a token bucket per class, sized by the impact plan's wall-time target. Fresh work keeps a reserved share (E3 sizes it).
**Evidence class:** E5 on E4 (F1, F3, `14_B3` F4); E1 lens (F1)
**Outline delta:** CONFIRMS A6-063, DI-088.

### D8 — The commit authority and accumulator: fenced, validating, `op_id`-idempotent; outputs bound by identity, never by position

**Decision.** The protocol is the commit-gap protocol (A6-052) on CT-E1-3, per shard:
1. **Compute outside any transaction** (A6-055). A worker reads its inputs by immutable refs and computes.
2. **Write the candidate.** The worker writes a create-only candidate column file plus sidecar (CT-E2-3). Every row in it carries `stable_row_id`, `obs_id`, `state` and `artifact_key`, plus the input keys it read (as a file-level digest when they equal the descriptor's expected keys).
3. **Send a pointer** `(work_id, attempt_id, file ref)` to the shard authority. Delivery is at-least-once.
4. **The authority** is the single epoch-fenced committer of that docs shard (`24_E1` D3), with an accumulator. It validates:
   - the binding condition (a)–(d) of D5;
   - **alignment:** the candidate's row-id sequence digest equals the target fragment's at the base version, or the rows remap through stable ids after a rewrite (`24_E1` D6 (4));
   - **coverage:** the assembled candidates cover the descriptor's row range exactly once;
   - **dedup:** a slot already bound for this generation keeps its first selected output, and later duplicates are discarded. For `stochastic` columns this choice is final and replayable (D11);
   - **removals:** rows purged since the base version are dropped (A6-068).
5. **Commit** in the shard's ≈ 1 s group commit, as `append` (G-CPU creates the row version together with its CPU columns) or `column-patch` (later groups). `op_id = H(work_id, generation, assembly digest)` is recorded in the commit, and fragment summaries are updated in the same commit.
6. **Ack** the work item only after the commit. A lost commit response is resolved by an `op_id` lookup in committed history, never by a blind retry (INV-16).
7. **Downstream notification** is the version log (the commit is the outbox, `24_E1` D3).

**Alignment rule** (INV-E2-b; the A6-047 trap). GPU workers commonly **sort a batch by length** to cut padding. Any output written positionally after such a sort mislabels every vector silently. Positional-only candidates are therefore invalid by contract: the authority rejects a file whose row-id digest mismatches, whatever the worker's ordering.

**Options considered:**
- (a) workers commit directly with optimistic concurrency (rebase on conflict, as Lance permits, F1);
- (b) **a single authority per shard with an accumulator (chosen)**;
- (c) a global committer;
- (d) a separate accumulator service in front of E1's committer.

**Why not the others:**
- (a) gives ≈ 10³ committers per shard racing one manifest. Merge (add-column) conflicts retryably with Append "always" (`24_E1` F1), so the retry rate grows with streaming load.
- (c) is a single throughput and availability choke point for 64 shards.
- (d) adds a second fence and a second failure domain for no throughput gain: at ≈ 1,103 + 323 rows/s per shard, validation is cheap.

**Invariant:** INV-16, INV-12, INV-E2-b, INV-13 (a late output for a superseded `obs_id` binds only to its own, delete-masked row version, never to the newer one), INV-E1-a.
**Failure mode:**

| Crash or fault | Effect | Recovery |
|---|---|---|
| worker dies after writing the candidate, before the pointer | orphan file | redelivery re-executes; orphan GC after the grace period (`24_E1` D9) |
| pointer duplicated | two assemblies of one `work_id` | dedup at the slot; one `op_id` |
| commit succeeds, response lost | retry looks like a duplicate | `op_id` lookup → success |
| authority partitioned | a new authority takes a higher epoch | the old epoch is rejected at the catalog |
| fragment compacted under a pending patch | stale base | remap by stable ids or reject as stale; the planner re-emits |

*Alarm:* oldest unassembled candidate > 60 s for `fresh`; reject rate by reason.
**Evidence class:** E5 on E4 (F6, F7; `24_E1` F1, D3, D6); E1 lens (Skeleton's accumulators and shared committer, `04_A4` row 49)
**Outline delta:** CONFIRMS A6-050, A6-052, DI-077; RESOLVES A2-140 / CL-190 with mechanism.

### D9 — The streaming lane: stage groups against the L1i budget, append-with-derivations, sealing classes, a metadata-only path

**Decision:**
- **CPU first, then the row.** G-CPU runs before a row version exists. The first commit appends `(doc_key, obs_id)` *with* its CPU columns and delete-masks the superseded version (`24_E1` D6 (2)). That is one commit, and the table never holds a row whose identity exists without its basic columns. The append makes `content_doc` available, so it triggers the **content-head advance** (L1c, `14_B3` D7).
- **G-EMB** reads the embed projection through the content ref. Batches are **pack-aligned**: content packs fill ≈ 1/s (`24_E1` D7), so one sequential pack read feeds a batch. G-EMB patches `doc_vec` / `passage_vecs`.
- **Budget mapping** (`bud_l1_*`, p50):

  | Allocation | Stage |
  |---|---|
  | queue 20 s | obs version → G-CPU pickup |
  | parse 30 s | G-CPU, including its ≤ 2 s group commit |
  | embed 60 s | G-EMB batch window |
  | commit 30 s | G-EMB commit and completion; the actual cost is ≤ 3 s, the rest is slack |
  | publish 60 s | G5 Δ |

  E2 reports `l1i.derive` = obs commit → all *required* views complete, as a K2 component of L1i (not a new lane; B3's registry is canonical, Q-38 C8). PROPOSED p50 ≤ 120 s, p99 ≤ 20 min.
- **Required vs optional** follows `14_B3` D6:
  - lexical, filter/metadata and the doc→obs map are required;
  - vector is optional: a vector backlog delays only that view for the document, and never splits versions.
- **Sealing classes** (`24_E1` D6 (3)).
  - `blocking` columns (G-CPU, G-EMB) must be in a terminal state before a fragment seals. PROPOSED seal target is OPEN age ≤ 10 min, after which compaction merges the ≈ 192 small column files per second (64 shards × ≈ 3 groups).
  - `late` columns (rich content tiers, backfills) patch SEALED or COMPACTED fragments under the compaction lease, like a backfill.
  - KE claims live in KE tables and never touch docs sealing.
- **Metadata-only path.** Pointer observations (17,847/s) and other unchanged refreshes (`observedAt`, `last_verified`; 44,643/s in total) never create row versions. They go to the KV/feature store and enter cuts as a narrow versioned column group (`24_E1` D6 (6)).
- **Projection-unchanged refreshes** (26,771/s) do create a row version, because hydration must show the observation the release indexed (`14_B3` D7). Every index-relevant column, however, is reused or `CARRIED`, so G5 updates only the doc→obs map and metadata for them. **Per-document agreement holds by artifact equality:** a view's entry is valid for observation o iff its key equals the desired key for (d, o) (D13).

**Options considered:**
- (a) create the row on observation, then patch every stage (≥ 2 extra commits per document);
- (b) **append-with-CPU-columns, then patch GPU (chosen)**;
- (c) hold the row until every column, including GPU, completes (one commit);
- (d) one commit per node.

**Why not the others:**
- (a) creates rows with no content for up to 30 s, and readers must special-case them.
- (c) couples content-head freshness (L1c) to the GPU backlog.
- (d) multiplies commits by about 8 and small files by about 8.

**Invariant:** INV-11, INV-3, INV-24, INV-7 (`t_derive` is its own clock; lanes name start and end events).
**Failure mode:** **GPU backlog.** A write-pool outage leaves OPEN fragments waiting on `doc_vec`. *Mitigation:*
- vector is an optional view, so publication continues for lexical (B3 D6);
- fragments past the seal target re-class pending `doc_vec` as `late` and seal;
- the backlog drains by `late` patches;
- alarms fire on `l1i.derive` p99 and OPEN-fragment count.

**Evidence class:** E5 on E4 (F8 fusion and streaming; `24_E1` D6, D7); worksheet rows
**Outline delta:** REFINES `13_B2` §4.4 (parse runs on payload-bearing observations, 70,602/s); EXTENDS `24_E1` D6 (sealing classes).

### D10 — Cross-row (aggregate) derivations: side tables versioned by cut, per-row values published as diffs, stable identities, backdating

**Decision:**
- **Computation.** An aggregate reads its input columns at a **cut** (CT-E1-2). It computes in batch, or incrementally where its owner (D3) specifies, and writes a **side table** whose version names its input cut (INV-2: a function of inputs ≤ cut).
- **Publication into rows.** The aggregate then publishes **per-row projected values** (canonical `doc_key`, `value_tier`, link features) into the docs cut as a narrow versioned column group, *as a diff*: only rows whose projected value changed are patched (backdating, F3). Downstream row-local nodes use the projected value as their input identity, so an unchanged value invalidates nothing.
- **Stable identities in projected values.** A dedup cluster is identified by its canonical `doc_key`, not by a run-local cluster number. Renumbering clusters on every recompute would change 10⁹ "values" and invalidate the corpus. Likewise, tier is a value, not a rank position.
- **Cadence** is set by the owner row (D3, C2), within the lane budget. The cut each aggregate used is recorded in the release manifest components (G5). INV-17's single-valued tier is enforced at the per-row publish (one value per `doc_key` per cut).
- **Incremental maintenance** in the differential-dataflow style (F10) is the switch option for aggregates whose recompute misses its freshness target.

**Options considered:**
- (a) aggregates as row-local columns that read other rows (hidden cross-row reads);
- (b) **side tables + per-row diffs (chosen)**;
- (c) a continuously maintained incremental dataflow for every aggregate.

**Why not the others:**
- (a) breaks fragment-parallel planning, and the key can no longer name its inputs.
- (c) keeps resident state for 10¹¹–10¹² keys. It is adopted per aggregate only when measured lag requires it.

**Invariant:** INV-2, INV-17, INV-E2-d.
**Failure mode:** **an aggregate publishes a mass change** (a threshold bug moves 30% of documents to another tier). *Mitigation:*
- per-publish change-volume limits (PROPOSED: a > 2% per-row value change needs approval through the impact plan);
- the K1 tier-stability slice;
- rollback = re-publish the previous side table's values as a new diff.

**Evidence class:** E5 on E4 (F3, F10)
**Outline delta:** EXTENDS HD-12 (tier assignment as an aggregate with a stable per-row value).

### D11 — Determinism classes, persistence of nondeterministic outputs, runtime certificates, audits

**Decision:**
- **`deterministic`** (D1's IR, projections, fingerprints, lexical): recomputation must reproduce the stored value byte-for-byte (`21_D1` INV-D1-a). **A sampled recompute audit** (PROPOSED 10⁻⁴ of new bindings per column per day; ≈ 7×10⁵ rows/day) compares the two. A mismatch is either an incomplete key or a nondeterministic dependency; it pages and blocks new activations of that column.
- **`numeric_equivalent`** (embeddings, small classifiers): GPU outputs are not bitwise stable across batch shapes and kernels (`36_G2` §6.7). The persisted value is selected and reused. Only runtimes holding a passing equivalence certificate may produce bindings (CT-G2-04), and the audit compares within tolerance.
- **`stochastic`** (LLM claim extraction, VLM OCR): the first selected output is final. Replay and rollback reuse it, a deliberate re-sample is a new definition, and temperature 0 is not a replay protocol (A6-059 / DI-084; F5's randomness caveat).
- **The Frankenbuild rule** (INV-E2-c). Because keys chain through immediate inputs (D3), re-sampling a stochastic intermediate changes its key. That invalidates every dependent automatically, so an output can never be paired with a different sample of its input (F2 Fig. 11).

**Options considered:**
- (a) treat every model output as deterministic;
- (b) **classes + persistence + certificates + audit (chosen)**;
- (c) re-run models on replay.

**Why not the others:** (a) and (c) make replays and rollbacks change outputs silently, which breaks schedule independence (REQ-A6-13) and attribution (INV-5).
**Invariant:** INV-2, INV-5, INV-E2-c.
**Failure mode:** a runtime upgrade drifts vectors. *Mitigation:* certificate expiry on any runtime change (engine, kernel, dtype, hardware class); the gateway refuses uncertified encodes (`36_G2` D8).
**Evidence class:** E5 on E4 (F2, F4, F5)
**Outline delta:** CONFIRMS DI-084; EXTENDS INV-2.

### D12 — Lineage: the row is the trace; explicit storage only for dynamic parts; two granularities

**Decision:**
- **Row-level lineage is implicit.** A binding's key, the row's `obs_id` and the definition's declared inputs reconstruct the trace: the input columns' keys sit in the same row (a verifying trace, F2). Stored explicitly, and only when present: `applied_components`, `carried_from` + `gate_version`, and `runtime_cert_id` (per column file). That is ≤ 30 B per affected row.
- **Backward query** (CT-E2-7): read-set token → release R → the doc→obs map → row version → bindings → definitions and observation → payload. These are O(1) point reads (INV-5). For KE facts, F-stream lineage continues from the `claim_extraction` key.
- **Forward query** (impact, repair, audit): a predicate over (definition digest or component, runtime, observation set, input key) is evaluated over **fragment summaries** first, then rows. There is no global reverse index: 10¹¹ rows × 15 columns of edges would be a 10¹²-edge structure that has to be maintained on every commit.
- **Run-level lineage** (OpenLineage-shaped, F11): every generation move, backfill run, shadow run and aggregate publish emits job, run and dataset events. Each carries `runId`, the cut, the generation and the impact-plan id. This is the K2/K4 view of "what ran, why, and what it cost".
- **Retention.** Lineage lives as long as its artifact is servable or rooted. A provenance stub keeps `obs_id` → URL, `t_fetch` and digest for 400 days after payload expiry (`24_E1` D5). A purge removes the lineage with the artifact (INV-4).

**Options considered:**
- (a) a per-edge lineage graph store;
- (b) dataset-level lineage only (F11);
- (c) **implicit row traces + summaries + run events (chosen)**.

**Why not the others:**
- (a) duplicates the table at 10¹² edges, and its consistency with the table becomes a new failure mode.
- (b) cannot find the affected set of an extractor bug, which E5 and the KE require.

**Invariant:** INV-5.
**Failure mode:** a forward query misses rows because an applied-component set overflowed into a lossy filter. *Mitigation:* a filter's false positives only add rows to the drill-down, and a false negative is impossible by construction (exact sets up to 64 values, a Bloom filter above). The drill-down checks exact per-row values.
**Evidence class:** E5 on E4 (F2, F11)
**Outline delta:** EXTENDS INV-5 (two granularities).

### D13 — Readiness and the publication interface: output-complete per view, from version ranges; a policy for terminal failures

**Decision:**
- **Per view.** A row version is **complete for view v** iff every column in v's required set is valid (INV-E2-a) or `NOT_REQUIRED` by its own predicate. A `NOT_REQUIRED(upstream_failed)` never counts as complete. CT-E2-5 reports, per committed version range, the rows whose completeness changed. G5's P1 builds Δₙ from these ranges up to the cut V_n (`14_B3` D6). FC-1 emits when the FC-1 column set becomes complete *and* one of its keys changed (early cutoff on re-emission; `21_D1` D3).
- **Never by watermark.** Readiness is never an "input consumed" or event-time watermark (`14_B3` F8; REQ-A6-07).
- **Agreement by artifact equality.** "Every view indexes the same observation of d" (INV-11) is satisfied when each view's key equals the key derived for (d, o). A view carried across observations is in agreement by definition. A `CARRIED` view is in agreement under the refinement `36_G2` proposes, which this note endorses.
- **Terminal failure in a required column of a new version.** The release keeps the previous version in all views (`14_B3` D6). The row is flagged `stale_due_to_derivation_failure`, and K2 alarms on its rate per host and slice. D3 and G5 own the serving policy beyond that (PROPOSED: keep the previous version up to the tier's refresh interval, then drop it).
- **Removal.** Rows with a purge tombstone are terminal. The planner never schedules them, and replays apply the current deny set (`14_B3` D12 (6)). A "missing output" on a purged row is never re-derived. This is the resurrection test.

**Options considered:**
- (a) a per-shard "derived up to version v" watermark;
- (b) **per-row completion in version ranges (chosen)**.

**Why not (a):** completion is out of order (GPU backlog, retries), so a watermark either stalls on one slow row or lies about completeness (`14_B3` F8).
**Invariant:** INV-3, INV-11, INV-4, INV-13.
**Failure mode:** **FC-1 re-emission storms** after an extractor change. *Mitigation:* emission is keyed on value identities, so an unchanged mention or metadata projection emits nothing. The impact plan predicts the FC-1 volume and F2's GPU cost.
**Evidence class:** E5 on E4 (`14_B3` F8; F2)
**Outline delta:** REFINES `14_B3` D6 P1 (the document-complete set comes from CT-E2-5); REFINES INV-11 (agreement by artifact equality).

---

## 5. Deep dives (mechanism → invariant → decision)

**5.1 Why keys over values make the system minimal, and where approximation enters.**
- *Mechanism:* a verifying trace re-executes a node only if the hash of some input changed (F2). Early cutoff stops propagation when an output's hash is unchanged (F2, F3).
- *Invariant:* INV-24 and INV-2 together. One selected output per key, and no work when the key already has one.
- *Decision:* D3. The approximate case (a simhash-gated embedding) is admitted only as a recorded `CARRIED` decision against a fixed reference. "Minimal" stays exact everywhere else.

**5.2 Why a NULL cannot mean "not computed".**
- *Mechanism:* storage formats read a missing column as NULL (`24_E1` F1). Orchestrators distinguish "materialised" from "unsynced" by versions, not by presence (F5).
- *Invariant:* INV-E2-a, INV-15. Unknown is a computed answer; "not yet" is a scheduling fact.
- *Decision:* D4. Without it the planner either recomputes legitimate nulls forever or treats unfinished rows as answered.

**5.3 Why alignment needs identities, not positions** (the A6-047 trap restated for GPUs).
- *Mechanism:* positional column files plus length-sorted batches plus compaction give three independent ways to shift a row's value onto another row (`24_E1` F1).
- *Invariant:* INV-E2-b, INV-E1-a.
- *Decision:* D8. A row-id digest check on every candidate costs one hash per file and removes the whole class of silent mislabelling.

**5.4 Why generations, not model names, fence activation.**
- *Mechanism:* a late writer and a rollback both produce outputs whose definition looks valid. Only a non-reused token checked together with the inputs separates "still desired" from "was once desired" (A6-058; `14_B3` F11).
- *Invariant:* INV-12.
- *Decision:* D5. Selected artifacts can be reused by key across generations; abandoned candidates cannot.

**5.5 Why the claim line moves.**
- *Mechanism:* the worksheet charges model extraction for every successful fetch (`ke_docs_per_day` = `success_per_day` × 0.1). INV-24 removes the 30% byte-identical refreshes. An exact claim-projection key removes refreshes whose literal main text did not change.
- *Invariant:* INV-24.
- *Decision:* D6. Re-base the worksheet line (−20% to −50%) and let F2 add evidence rows for re-observations without an LLM call.

---

## 6. Trade-offs and alternatives (by mechanism; Exa labelled)

| Concern | Compared options (mechanism) | Chosen | Exa (label, date) |
|---|---|---|---|
| Where derivation state lives | orchestrator DB per partition (Dagster: code + data versions, ≤ 10⁵ partitions/asset recommended, F5) · engine checkpoints (Spark WAL offsets, F6; Flink barriers, F7) · per-row transactions (Percolator, `14_B3` F4) · **in-table per-row state + key + fragment summaries** | in-table (D1, D4) | **DISCLOSED** (exa-d, 2026-01-13): completeness = column presence in fragment metadata; no auxiliary tables (F1) |
| Incrementality | dirty bits (Excel) · verifying traces (Shake) · constructive / CAS (Bazel, F4) · deep traces · backdating (Salsa, F3) · diffs (differential dataflow, F10) | verifying keys over immediate values + local constructive reuse + gates (D3, D6) | **DISCLOSED**: "compute missing or invalid columns"; ideal-minus-actual diff (F1). Re-embed gated by simhash (CL-060) |
| Exactly-once | 2PC sinks (Flink, F7) · replayable source + idempotent sink (Spark, F6) · **idempotent slot binding + `op_id` in a table commit** | table commit only (D8) | **DISCLOSED**: accumulators + a shared committer; at-least-once delivery (`01_A7` F15; `04_A4` row 49). Commit protocol **UNKNOWN** |
| Change consumption | row CDF (Delta, retention-bounded, F9) · append-only incremental reads (Iceberg, F9) · **version ranges + per-row completion + key-level change** | version ranges (D13) | **DISCLOSED**: queues carry pointers and row masks (`01_A7` F15) |
| Execution | streaming executor with backpressure and actors (Ray Data, F8) · micro-batch (Spark) · record-at-a-time (Flink) | engine-neutral; E3 picks; fused CPU groups + warm GPU actors (D2, D9) | **DISCLOSED**: Ray Data stages and actors (exa-d, 2026-01); then Spark Structured Streaming; then Skeleton (Kubernetes, SQS, KEDA) (`01_A7` F15, F17) |
| Aggregates | hidden cross-row reads · periodic side tables · incremental dataflow (F10) | side tables + per-row diffs (D10) | **UNKNOWN** (dedup and tier mechanics undisclosed; Orion/Andromeda partitioning OQ-003) |
| Lineage | per-edge graph · dataset-level events (OpenLineage, F11) · **implicit row traces + summaries + run events** | D12 | **UNKNOWN** beyond public posting text asking for lineage that "pinpoints which source or stage broke" (E3, A5) |
| Migration | stop-the-world · **dual-write + backfill + switch** · unlimited generations | ≤ 2 desired generations (D5) | **DISCLOSED**: dual-write into a new column, backfill on "up to 4,000 GPUs", switch (`04_A4` F8, event 2026-11-05) |

---

## 7. Failure modes and drills

| Drill | A naïve system shows | Design response | Invariant |
|---|---|---|---|
| Desire E5, then deliver a late E4 embedding (REQ-A6-02 (i)) | old vectors bound to rows | stored as an inactive candidate; the binding condition fails on generation | INV-12 |
| Roll back to E4 under g_new; an abandoned E4 in-flight result arrives (REQ-A6-02 (ii)) | the stale result activates | not adopted; only previously *selected* E4 artifacts reused by key | INV-12, INV-2 |
| A GPU worker sorts by length and writes vectors positionally | every vector in the batch on the wrong row, silently | the row-id digest check rejects the file | INV-E2-b |
| Compaction rewrites fragment 17 while a backfill patch is in flight | misaligned column | stale-base reject or stable-id remap; the planner re-emits | INV-E1-a, INV-E2-b |
| A date extractor deploy turns 40% of dates into NULL | "no date" served as fact; or a silent recompute loop | `VALID_NULL` share shift blocks activation; `FAILED_*` alarms | INV-8, INV-E2-a |
| One poison PDF kills a GPU worker on every retry | worker crash loop; a fragment never seals | `max_attempts` → `FAILED_TERMINAL(exhausted)`; oversized-item path; the fragment seals | INV-3 |
| The planner sees "missing" columns on a purged row | the purged document re-derives from a cached input | tombstoned rows are terminal; replays apply the current deny set | INV-4 |
| A model runtime upgrade with no definition change | different vectors under the same key | the certificate expires on a runtime change; uncertified runtimes cannot bind; the audit detects drift | INV-2, INV-E2-c |
| An untracked definition input (Bazel's `/usr/bin` compiler, F4) | wrong reuse across rows | perturbation CI + sampled recompute audit | INV-2 |
| A whitespace-only extractor fix | 181k GPU-h re-embed + KE-wide re-extraction | early cutoff on projections; the impact plan shows ≈ 0 GPU-h | INV-24, INV-6 |
| A dedup recompute renumbers cluster ids | every row "changed"; corpus-wide invalidation | canonical `doc_key` as the cluster identity; backdating | INV-2 |
| A tier flip-flops T0 ↔ T1 | passage vectors recomputed every flip | hysteresis: retained artifacts reused by key | INV-24 |
| A stochastic claim extraction is re-sampled while downstream is kept | a Frankenbuild: claims inconsistent with their input sample | keys chain through immediate inputs; dependents invalidate | INV-E2-c |
| The commit response is lost and the worker retries | a double patch | `op_id` lookup | INV-16 |
| Every notification queue is dropped for an hour | lost work | the planner re-diffs from version ranges and summaries | INV-16 |
| A write-pool GPU outage for 2 h | the lexical release stalls behind vectors | vector is an optional view; `late` re-class; drain | INV-11, INV-3 |

---

## 8. Evolution (v0 → design point)

| Stage | Shape | What deliberately does not change |
|---|---|---|
| **v0** (5×10⁶ served; one host, `13_B2` §6) | S = 1 shard; the planner is a topological loop over the table; execution in-process; the registry as a file; G-CPU and G-EMB run in one process with a small GPU | the registry schema, the key rule, the state set, the binding condition, CT-E2-1…7 |
| **C0 at scale** | 64 shards; stage groups on a streaming executor; per-shard authority + accumulator; fragment summaries; impact plans; dual-write migrations; aggregates as periodic side tables | the same contracts. v0 tables migrate by re-sharding cuts |
| **C1–C2** | the rich content tiers as `late` columns; Agent-Monitors-era KE derived tables on the same rules; run-level lineage feeding K4 cost attribution | INV-E2-a…d |
| **Measured evolutions** | a cross-URL CAS for identical content (`24_E1` D4 switch: > 10% duplicate bytes); incremental maintenance for an aggregate that misses its lag target (F10); automated approval tiers for impact plans | keys over values; presence ≠ validity |

---

## 9. Invariants upheld (and how)

| INV | How E2 upholds it |
|---|---|
| INV-1 | Derivations read observations by immutable refs and never write `obs` (D8) |
| INV-2 (refined) | key = H(definition, identities of the values read, context); one selected output per slot; schedule-independent re-planning (D3, D7, D8) |
| INV-3 | Bindings are readable only through committed versions; publication uses per-row completeness, never a watermark (D13) |
| INV-4 | Tombstoned rows are terminal; replays apply the current deny set; purge scope = `url_key` context (D3, D13) |
| INV-5 | Implicit row traces + explicit dynamic parts + run events (D12) |
| INV-6 | Impact plans; backfills reserve against a budget owner; pause at 1.5× the plan (D6) |
| INV-7 | `t_derive` is its own clock; ordering uses generations and table versions (D5, D9) |
| INV-8 | `FAILED_*` and `VALID_NULL` are visible states with gates and alarms (D4) |
| INV-11 (refined) | Agreement by artifact equality; `CARRIED` admitted under G2's refinement (D13) |
| INV-12 | Desired generations by fenced CAS; the binding condition at the authority (D5, D8) |
| INV-13 | Outputs bind only to the row version whose `obs_id` they read (D8) |
| INV-16 | Slot dedup + `op_id` in the table commit; the version log as the outbox (D8) |
| INV-17 | Single-valued tier at the per-row aggregate publish (D10) |
| INV-24 | Pointer observations; value keys; exact and gated early cutoff; claims gated too (D3, D6) |
| INV-E1-a | No physical address is bound outside its version; stable-id remap (D8) |
| **INV-E2-a** (new) | Presence ≠ validity: a value is consumable only if its state is valid, its generation is desired and its key equals the derived key (D4) |
| **INV-E2-b** (new) | Every derived output binds by stable row identity and the input revision it read, never by position alone (D8) |
| **INV-E2-c** (new) | Artifact keys chain through immediate input identities. No reuse via terminal-input keys across a non-`deterministic` node (D3, D11) |
| **INV-E2-d** (new) | The derivation graph is acyclic; feedback enters only as new inputs at a later cut (D2) |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (exa-d blog, 2026-01-13): typed columns with declared dependencies; completeness = column presence per fragment; plan = ideal minus actual; backfills and increments on one code path; Ray Data actors.
> - **DISCLOSED** (Skeleton talk, event 2026-11-05; `01_A7` F15): one engine for streaming and backfills, pointer queues, accumulators and a shared committer, dual-write migrations.
> - **UNKNOWN:** Skeleton's commit protocol, state model and lineage.

---

## Open questions

1. **`claim_projection_change_fraction` is unmeasured.** It is the fraction of refreshes whose exact claim projection changes. D6's saving ranges from −20% (0.70: every non-identical refresh re-extracts) to −50% (0.25: only embed-changed refreshes do). *Hedge:* the worksheet adds it at 0.70 (conservative); K4/F2 measure it from shadow runs.
2. **The impact-plan approval thresholds** (PROPOSED auto-approve ≤ 1% of rows or ≤ $10k) are an operational policy. K4 and I4 should set them with the budget ledger (q-candidate 1).
3. **Whether lexical analysis is a stored column or build-time work** (G1). E2 supports both; storing it saves re-tokenising at every build, at a bytes cost G1 should price.
4. **Aggregate cadences** for dedup clusters, tier and link features (D3, C2) set how fast canonical and tier changes reach releases. E2 fixes only the mechanism.
5. **Seal and retry parameters** (OPEN age ≤ 10 min, `max_attempts` 5, audit rate 10⁻⁴) are PROPOSED. K2 should calibrate them against small-file counts and compaction debt (`24_E1` RK-E1-2).
6. **The INV-11 refinement** for `CARRIED` (`36_G2` D9) is endorsed here; X2 ratifies the text.
7. **The KE-stack derived tables** use these rules with their own commit authorities (D2). F2 and F5 confirm the claim-extraction table's key and its FC-1 coupling.
8. **INV numbering.** INV-E2-a…d are proposed for X2.

## Spec requirements emitted

1. **REQ-E2-01 (MUST)** Every derived column is registered as a typed `ColumnDef` (CT-E2-1) with declared inputs, context, predicate, determinism class, gate, resource class, seal class, required-for views and definition digest. Registration type-checks inputs and outputs against producers and consumers. *Acceptance:* registering a definition with a mismatched input type fails; a definition without a digest component list is rejected.
2. **REQ-E2-02 (MUST)** The derivation graph is acyclic at registration, and no definition reads its own transitive output (INV-E2-d). *Acceptance:* a cycle fixture is rejected.
3. **REQ-E2-03 (MUST)** `artifact_key = H(definition_digest, identities of immediate inputs, H(declared context))`. A base input's identity is the payload digest, and a derived input's identity is its artifact key. `obs_id` is never a key component. *Acceptance:* a byte-identical re-parse yields the same key; a changed upstream value yields a changed key.
4. **REQ-E2-04 (MUST)** The definition digest covers code, model or space digest and runtime class, prompt version, parameters, output schema, guard limits, declared inputs, context, predicate and gate. *Acceptance:* a CI perturbation test per component asserts a key change or an identical output.
5. **REQ-E2-05 (MUST)** Each (row, column) binding stores a state from {`NOT_REQUIRED`, `MATERIALISED`, `VALID_NULL(reason)`, `CARRIED`, `FAILED_RETRYABLE`, `FAILED_TERMINAL`} and the artifact key, separate from the value. Absence at a desired generation means pending. *Acceptance:* a fixture with a legitimately dateless page, an unsupported format and a guard trip produces three distinct states, and none is recomputed by a second planner pass.
6. **REQ-E2-06 (MUST)** A value is consumable only if its state is valid, its generation is desired and its key equals the key derived from the row's current inputs (INV-E2-a). Column presence alone is never validity. *Acceptance:* after a definition change, consumers reading the old generation's column file see the rows as pending.
7. **REQ-E2-07 (MUST)** Every definition maps its outcome codes onto the state set at registration. `FAILED_RETRYABLE` becomes `FAILED_TERMINAL(exhausted)` after `max_attempts`, and terminal failures count as complete for sealing. *Acceptance:* a poison-input test seals its fragment within the retry budget.
8. **REQ-E2-08 (MUST)** Desired generations are non-reused, monotone, bound to one digest, at most two per column (`serving`, `building`), and changed only by fenced CAS with an `op_id`. *Acceptance:* a zombie control-plane writer cannot move a generation backwards.
9. **REQ-E2-09 (MUST)** A candidate output binds only if its generation is desired, its digest matches, its recorded input keys equal the row's current inputs, and the row is current and not purged. Otherwise it is retained as an inactive candidate. *Acceptance:* REQ-A6-02 tests (i) and (ii) as stated in D5.
10. **REQ-E2-10 (MUST)** A rollback mints a new generation and reuses by key only artifacts previously selected. It never adopts inactive candidates. *Acceptance:* REQ-A6-02 (ii) plus a reuse-count assertion.
11. **REQ-E2-11 (MUST)** Candidate outputs carry stable row ids and `obs_id` per row and a row-id sequence digest per file. The commit authority rejects positional-only or misaligned files (INV-E2-b). *Acceptance:* a length-sorted batch written positionally is rejected; one written with ids is bound correctly.
12. **REQ-E2-12 (MUST)** Exactly one commit authority per table shard binds derivation outputs, through CT-E1-3 operations carrying `op_id = H(work_id, generation, assembly digest)`. A lost response is resolved by `op_id` lookup. *Acceptance:* crash injection at each D8 step yields no lost and no duplicate binding.
13. **REQ-E2-13 (MUST)** A slot already bound for a generation keeps its first selected output. For `stochastic` columns that output is final for replay and rollback (DI-084). *Acceptance:* a duplicate-execution test with differing LLM outputs keeps the first and replays it.
14. **REQ-E2-14 (MUST)** One planner diff function serves event-driven (version-range) and state-driven (summary) triggers. `work_id`s are logical and stable across re-planning. *Acceptance:* kill the planner mid-backfill and restart; the re-emitted set equals the remaining diff, and the final state equals an uninterrupted run (REQ-A6-13).
15. **REQ-E2-15 (MUST)** Fragment column summaries (generation, digests, state counts, applied components, sealed) are committed atomically with the bindings they summarise. *Acceptance:* a summary-vs-rows consistency check over a random 1% of fragments after a concurrent backfill and compaction run.
16. **REQ-E2-16 (MUST)** Every `shadow → building` move produces an impact plan (CT-E2-6) from a stratified shadow sample: affected rows, downstream projection-change fractions, GPU-h, $, wall time and dual-write overhead. Activation above the configured threshold requires approval charged to a budget owner, and spend past 1.5× the plan pauses the backfill. *Acceptance:* a fixture definition with 0% projection change plans ≈ 0 GPU-h; an over-budget backfill pauses.
17. **REQ-E2-17 (MUST)** Model-based claim extraction keys on the exact claim projection. A re-observed document with an unchanged claim projection reuses the extraction artifact, and FC-1 carries the claim-input key. *Acceptance:* refresh a page with chrome-only changes; zero LLM calls and one new evidence row result.
18. **REQ-E2-18 (MUST)** Approximate reuse is a `CARRIED` binding with `carried_from`, `gate_version`, a reference-based comparison and a maximum carry age. *Acceptance:* a drift test of many sub-threshold edits re-embeds once the cumulative change against the reference passes τ.
19. **REQ-E2-19 (MUST)** Aggregate derivations read a cut, write a side table versioned by that cut, and publish per-row values as diffs using stable identities (the canonical `doc_key`, the tier value). *Acceptance:* a recompute with unchanged clusters patches zero rows.
20. **REQ-E2-20 (MUST)** The first stage group appends a new row version together with its CPU columns. Later groups patch. Pointer observations and metadata-only touches create no row version (INV-24). *Acceptance:* a byte-identical refresh writes no docs-table bytes; the CPU group's input rate equals `payload_rows_per_day` ÷ 86,400.
21. **REQ-E2-21 (MUST)** Readiness for a view is per-row completeness over that view's required columns, reported per committed version range (CT-E2-5). No event-time or input-consumed watermark gates publication. *Acceptance:* a delayed-sink test blocks only the affected rows' views (REQ-A6-07).
22. **REQ-E2-22 (MUST)** Purge-tombstoned rows are terminal for the planner, and every replay applies the current deny set. *Acceptance:* the resurrection test: purge, drop outputs, re-plan, replay; nothing is derived for the purged row.
23. **REQ-E2-23 (MUST)** Determinism classes are enforced. `deterministic` columns pass a sampled recompute audit (PROPOSED 10⁻⁴/day). `numeric_equivalent` columns bind only from certified runtimes. `stochastic` outputs are persisted and reused. *Acceptance:* an injected nondeterministic dependency fails the audit and blocks activations.
24. **REQ-E2-24 (MUST)** The lineage query (CT-E2-7) answers backward from a read-set token to observation and definitions in O(1) reads, and forward from a definition component, runtime or observation set to the affected rows via summaries. Run events carry `runId`, cut, generation and impact-plan id. *Acceptance:* ≥ 99.9% of sampled results resolve fully (INV-5); a forward query for one template profile returns exactly the rows whose `applied_components` contain it.
25. **REQ-E2-25 (SHOULD)** K2 exposes, per (column, generation, slice): state shares, `VALID_NULL` drift, failure rates, carry ratio, duplicate-execution ratio, reject counts by reason, OPEN-fragment age and `l1i.derive`. A `VALID_NULL` shift beyond a threshold blocks `building → serving`. *Acceptance:* the metric-catalogue lint; the date-regression drill.
26. **REQ-E2-26 (SHOULD)** Columns declare a seal class. Blocking columns past the seal target re-class to `late`, so fragments seal and compact. *Acceptance:* a 2 h GPU outage leaves no OPEN fragment older than the target plus one planner cycle.
27. **REQ-E2-27 (MUST)** v0 implements the same registry, key rule, state set, binding condition and CT-E2-1…7 with S = 1. *Acceptance:* the X4 v0 stage passes REQ-E2-03, -05, -09, -11, -14 and -22.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- exa-d: Data Framework to Process the Web (Exa blog) · first-party post · exa.ai · E1 · 2026-01-13 · 2026-11-29T23:31:06Z · https://exa.ai/blog/exa-d · read (re-fetch; see 01_A7 F14, 24_E1 F10)
- Build Systems à la Carte (Mokhov, Mitchell, Peyton Jones) · paper (ICFP 2018, PACMPL 2 Art. 79) · microsoft.com · E4 · 2018-09 · 2026-11-29T23:31:06Z · https://www.microsoft.com/en-us/research/uploads/prod/2018/03/build-systems.pdf · read (text extracted from PDF streams)
- Build systems à la carte: Theory and practice (JFP) · paper · cambridge.org · E4 · 2020 · 2026-11-29T23:32:15Z · https://www.cambridge.org/core/journals/journal-of-functional-programming/article/build-systems-a-la-carte-theory-and-practice/097CE52C750E69BD16B78C318754C7A4 · INACCESSIBLE (HTTP 403)
- Salsa: the red-green algorithm · OSS docs · salsa-rs.github.io · E4 · rolling · 2026-11-29T23:33:03Z · https://salsa-rs.github.io/salsa/reference/algorithm.html · read
- Salsa: durability · OSS docs · salsa-rs.github.io · E4 · rolling · 2026-11-29T23:33:03Z · https://salsa-rs.github.io/salsa/reference/durability.html · read
- Bazel: Remote Caching · official docs · bazel.build · E4 · rolling · 2026-11-29T23:33:03Z · https://bazel.build/remote/caching · read
- Dagster: Asset versioning and caching · official docs · dagster.io · E4 · rolling · 2026-11-29T23:31:06Z · https://docs.dagster.io/guides/build/assets/asset-versioning-and-caching · read
- Dagster: Partitioning assets · official docs · dagster.io · E4 · rolling · 2026-11-29T23:33:03Z · https://docs.dagster.io/guides/build/partitions-and-backfills/partitioning-assets · read
- Spark Structured Streaming: getting started (fault-tolerance semantics) · official docs · spark.apache.org · E4 · rolling · 2026-11-29T23:31:45Z · https://spark.apache.org/docs/latest/streaming/getting-started.html · read
- Spark Structured Streaming: APIs on DataFrames and Datasets (foreachBatch) · official docs · spark.apache.org · E4 · rolling · 2026-11-29T23:31:06Z · https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html · read
- Flink: Stateful Stream Processing (checkpointing, barriers) · official docs · apache.org · E4 · rolling · 2026-11-29T23:33:03Z · https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/stateful-stream-processing/ · read
- An Overview of End-to-End Exactly-Once Processing in Apache Flink · project engineering post · flink.apache.org · E4 · 2018-02-28 · 2026-11-29T23:33:03Z · https://flink.apache.org/2018/02/28/an-overview-of-end-to-end-exactly-once-processing-in-apache-flink-with-apache-kafka-too/ · read
- Ray Data internals · official docs · docs.ray.io · E4 · rolling · 2026-11-29T23:31:06Z · https://docs.ray.io/en/latest/data/data-internals.html · read
- Delta Lake: Change Data Feed · official docs · docs.delta.io · E4 · rolling · 2026-11-29T23:33:03Z · https://docs.delta.io/latest/delta-change-data-feed.html · read
- Iceberg: Spark queries (incremental read) · official docs · iceberg.apache.org · E4 · rolling · 2026-11-29T23:33:03Z · https://iceberg.apache.org/docs/latest/spark-queries/ · read
- Differential Dataflow: introduction · OSS docs · timelydataflow.github.io · E4 · rolling · 2026-11-29T23:33:03Z · https://timelydataflow.github.io/differential-dataflow/introduction.html · read
- OpenLineage: object model · open standard docs · openlineage.io · E4 · rolling · 2026-11-29T23:33:03Z · https://openlineage.io/docs/spec/object-model · read

### Claims (load-bearing; provisional ids)

- E2-CL-1 · exa-d tracks completeness as column presence in Lance fragment metadata, with no auxiliary bookkeeping; it plans by ideal-minus-actual and runs backfills and increments on one code path; "new iterations" are underway · E1 · data platform · 2026-01-13 · VERIFIED · exa-d (re-fetch)
- E2-CL-2 · A minimal build system executes a task only if it transitively depends on a changed input; early cutoff stops at an unchanged result; deep constructive traces require deterministic tasks and cannot early-cut-off; Frankenbuilds arise from deep traces with nondeterministic tasks · E4 · incremental computation · 2018 · VERIFIED · BSalC
- E2-CL-3 · Salsa backdates a re-executed function whose output is unchanged, and skips validation of functions that depend only on high-durability inputs · E4 · incremental computation · VERIFIED · Salsa docs
- E2-CL-4 · Bazel's remote cache is an action cache (action hash → result) plus a CAS; untracked tools produce wrong cache hits under equal action hashes · E4 · caching · VERIFIED · Bazel docs
- E2-CL-5 · Dagster's data version defaults to hash(code version, input data versions); "unsynced" is non-transitive; user data versions give early cutoff; randomness breaks automatic data versions; ≤ 100,000 partitions per asset recommended · E4 · orchestration · VERIFIED · Dagster docs
- E2-CL-6 · Spark Structured Streaming's end-to-end exactly-once = replayable sources + checkpointed offset ranges + idempotent sinks; foreachBatch is at-least-once unless deduplicated by batchId · E4 · streaming · VERIFIED · Spark docs
- E2-CL-7 · Flink's end-to-end exactly-once requires external systems that commit or roll back with checkpoints (two-phase commit) · E4 · streaming · 2018-02-28 · VERIFIED · Flink post
- E2-CL-8 · Delta CDF records row-level changes only after enablement, and its files are deleted by VACUUM; Iceberg incremental reads return appends only · E4 · lakehouse · VERIFIED · Delta, Iceberg docs
- E2-CL-9 (E5) · Enforcing INV-24 at derivation puts the CPU group at 70,602/s (−20% vs `stage_parse_per_s`). Exact claim-projection keys cut `ke_docs_per_day` by 20–50% (≈ $0.28–0.70M/month) · E5 · cost · this note §0, D6
- E2-CL-10 (E5) · Per-row state + key costs ≈ 25.5 TB over 10¹¹ served rows; fragment summaries ≈ 1.3 GB; 5.1×10⁶ (fragment, column) cells · E5 · this note §0
- Re-derived: **CL-188** (A2-138) "column presence needs a declared validity rule" → re-derived with mechanism (D4, INV-E2-a); **CL-190** (A2-140) "fragment alignment ≠ entity identity ≠ source-revision order" → re-derived with mechanism (§3 table, D8, INV-E2-b). Both remain E5 (design reasoning), now backed by E4 mechanisms (`24_E1` F1; F2, F5).

### Glossary

- **Artifact key:** H(definition digest, identities of the immediate input values, declared context); the identity of one derived value.
- **Binding:** the (row version, column) slot holding state, artifact key and value; column-file metadata holds the generation and digest.
- **Materialisation state:** `NOT_REQUIRED`, `MATERIALISED`, `VALID_NULL(reason)`, `CARRIED`, `FAILED_RETRYABLE`, `FAILED_TERMINAL`; pending = no binding at a desired generation.
- **Valid null:** a computed answer of "none / unknown", distinct from not computed and from failed.
- **Desired generation:** a non-reused control-plane token per column naming the definition to compute (`building`) or consume (`serving`).
- **Inactive candidate:** a stored output that failed the binding condition; retained, never bound.
- **Early cutoff / backdating:** stopping recomputation where a re-derived value is unchanged.
- **Gate / carry-forward:** a versioned approximate-reuse decision recorded as `CARRIED`.
- **Impact plan:** a priced dry run of a definition activation.
- **Stage group:** fused nodes sharing a resource class and commit (G-CPU, G-EMB, G-RICH, G-AGG, G-LLM).
- **Seal class:** `blocking` or `late`, deciding whether a column must be terminal before a fragment seals.
- **Frankenbuild:** an output paired with a different sample of a nondeterministic input (F2).

### Contracts

- CT-E2-1 Derived-column registry + desired-generation register · E2 → planners, E3, G5, FC-1, K1, K2, E5 · new
- CT-E2-2 Work descriptor (realises DI-071) · E2 → E3, E4 · new
- CT-E2-3 Candidate output (row-id-tagged column file + sidecar) · workers → shard commit authority · new
- CT-E2-4 Binding and fragment summary · E2 (in tables) → G5, FC-1, E5, K2 · new
- CT-E2-5 Derivation completion (version ranges + per-row view completion) · E2 → G5 P1, FC-1 (CT-068), E1 head advance, K2 · new
- CT-E2-6 Impact plan · E2 → control plane, budget ledger, K4, E5 · new
- CT-E2-7 Lineage query (backward/forward) + run events · E2 → E5, K2, K3, F2/F4, K1 · new
- CT-068 FC-1 refined: emission gated on the FC-1 column set's artifact keys; the record carries the claim-input key
- CT-066 refined: manifests name column generations per view (dual-generation cutover)

### Invariants

- **INV-2 refinement (proposed text):** "… key `H(definition digest, identities of the immediate input values read, declared context)`; the input identity is the value's own artifact key or payload digest, never the `obs_id`…" (resolves CF-D1-3).
- **INV-11 refinement:** endorse `36_G2`'s `CARRIED` text, and add "per-document agreement holds when each view's artifact key equals the key derived for (d, o)".
- **INV-E2-a (new):** presence ≠ validity (D4).
- **INV-E2-b (new):** alignment by identity (D8).
- **INV-E2-c (new):** keys from immediate inputs; no terminal-input reuse across non-deterministic nodes (D3, D11).
- **INV-E2-d (new):** acyclic derivation graph; feedback only through new observations at a later cut (D2).
- Confirmed with mechanism here: INV-3, INV-4, INV-5, INV-6, INV-8, INV-12, INV-13, INV-16, INV-17, INV-24.

### Conflicts

- **CF-D1-3** (21_D1: artifact-key input identity) · **resolved** by D3: value identities, not `obs_id`.
- **New:** `13_B2` `stage_parse_per_s` = `success_per_s` (88,459/s) and `ke_docs_per_day` = `success_per_day` × 0.1 charge derivation work to byte-identical refreshes, contrary to INV-24 / `24_E1` D4. Resolution: the worksheet deltas below. Owner: B2 worksheet (REQ-B2-02).

### Open questions

- OQ-E2-1 · `claim_projection_change_fraction` (D6 range 0.25–0.70) · F2, K4
- OQ-E2-2 · Impact-plan approval thresholds and approvers · K4, I4 (q-candidate)
- OQ-E2-3 · Lexical analysis as a stored column vs at build · G1
- OQ-E2-4 · Aggregate cadences (dedup, tier, link features) · D3, C2
- OQ-E2-5 · Seal target, retry budget and audit-rate calibration · K2
- OQ-E2-6 · The KE-stack claim-extraction table's key and FC-1 coupling · F2, F5

### Risks

- RK-E2-1 · An incomplete definition digest causes silent wrong reuse · medium likelihood · high impact · perturbation CI + recompute audit (D3, D11)
- RK-E2-2 · An impact-plan underestimate makes a backfill overrun · medium · medium · budget reservation, pause at 1.5× (D6)
- RK-E2-3 · Small-file growth from per-second patches outpaces compaction · medium · medium · sealing classes, seal target, compaction-debt SLO (D9; `24_E1` RK-E1-2)
- RK-E2-4 · A stochastic-column replay mismatch if persistence is skipped for "cheap" models · low · high · determinism class enforced at registration (D11)
- RK-E2-5 · Aggregate mass changes (a tier-threshold bug) cascade into predicates · low · high · per-publish change limits + K1 tier-stability slice (D10)

### Design inputs (worksheet deltas via REQ-B2-02 / REQ-B2-16)

- `stage_parse_per_s` = `payload_rows_per_day` ÷ 86,400 (70,602/s), replacing `success_per_s`; `proc_vcpu` follows (≈ 2,118 vCPU)
- `claim_projection_change_fraction` = 0.70 (E5, conservative; range 0.25–0.70; fraction of refreshes whose exact claim projection changes); `ke_docs_per_day` = (`discovery_fetch_per_day` + `refresh_per_day` × `claim_projection_change_fraction`) × `ke_extract_fraction` (≈ 6.10×10⁸/day at 0.70; ≈ 3.79×10⁸/day at 0.25)
- `derived_columns_per_row` = 15; `binding_bytes` = 17 (state 1 B + key 16 B); `fragment_summary_bytes` = 256 (E5)
- `derive_commit_hz_per_shard` = 1; `seal_target_s` = 600; `derive_max_attempts` = 5; `recompute_audit_rate` = 10⁻⁴ (E5, PROPOSED)
- `dual_write_gpu_h_day` = `embed_gpu_h_day` during a migration window (E5), for K4's migration pricing
