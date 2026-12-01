# 14_B3 — Consistency, versioning, freshness and removal model

**Stream:** B
**Ledger rows covered:** B3. Resolves OQ-B1-03 (the `releaseId`) and OQ-B1-05 (undated render-on-request URLs); answers 08_A6 open question 1 (cross-stack strict mode); disposes of CF-013 and CF-A6-2; re-reads the source behind CF-016.
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, common brief v2)
**Depends on notes:**
- 11_B1 (contracts; D8–D13, §4.2, §4.6, §4.7, §4.9, §4.10, §4.15; its register deltas), required;
- 01_A7 (F3, F14–F22), 04_A4 (F14–F18, F22; REQ-A4-04, REQ-A4-07), 08_A6 (A6-001…A6-134 as harvested; REQ-A6-02…07, 13), CL-053 (the public KE job-posting phrases), read as inputs;
- registers: invariants (INV-1…INV-10, proposed), contracts, claims, conflicts, open questions, glossary;
- meta-plan §2, §3 (§3.2, §3.2.1, §3.3, §3.4, §3.5, §3.6, §3.6.1), §5; ledger §Q (Q-5/Q-21, Q-13, Q-22, Q-23, Q-30…Q-33).

**Confidence overall:** **high** for the semantics, because they are composed from well-understood E4 mechanisms (snapshot isolation, table-format commits, idempotent consumers, fencing) and fit every B1 contract. **Medium** for the numbers: every target is PROPOSED (E5) and B2 must re-derive it. **Exa's own consistency internals are unknown** (01_A7 F19, 04_A4 Verdict 2); nothing here is attributed to Exa except where an E1/E2 source is cited.

> **How to read this note.**
> - §0 restates the requirements and the numbers that drive the design.
> - §1 holds the fresh evidence (F1–F11): E4 literature and upstream docs, plus Exa's removal pages (E2).
> - §2 holds the decisions (D1–D14). Each is DECIDED (B3) for the spec's Part III unless marked PROVISIONAL. Values marked PROPOSED are design inputs that B2 sizes and the plane rows (E, F, G, H, I, K) may tune without reopening the decision.
> - §3 is the **read-mode × surface guarantee matrix**, §4 the **invariant table** (INV-1…INV-18), §5 the **failure scenarios**.
> - §6 is a short, non-normative reference-product note. The required closing sections follow.
>
> **Operator rulings this note depends on** (all ruled 2026-11-29, ledger §Q): Q-30 (a self-hosted model plane, so model versions are part of release identity), Q-32 (Snapshot at full depth, C2, so history reads are a real read mode), Q-33 (tenant-private corpora are C3, so identities, caches and coalescing are tenant-aware now). Q-22 (target state) puts entity verticals in the KE.
>
> **No paid calls.** This row was granted no API key. Spend: $0.

## Verdict

1. **A reader binds one *read set* per request and sees nothing else.** A read set is a fixed tuple: the web-index release `R` (one manifest across every value tier, view and dedicated vertical index of a region), a KE version `K`, a content-head version `C` where Contents is involved, and the current removal epoch `E`. It is named by an opaque **read-set token**, which is what B1's `x-<P>-release` carries (D4; resolves OQ-B1-03). Every backend read in the request uses that tuple. `R`, `K` and `C` can be pinned (C2). **`E` can never be pinned: removal is always current** (D11; INV-4, INV-11).
2. **There is no global transaction, and the note says exactly where atomicity stops** (D6–D9, the atomicity table in D6):
   - **Atomic:** one web release across tiers and views (with per-document version agreement), one KE transaction at one commit timestamp, one observation commit, one content-head advance.
   - **Not atomic, but bounded and disclosed:** the web release against content heads; the web index against the KE; replicas and regions against each other; the removal epoch against everything.
   - The cross-stack link is a versioned feed contract, not a global cut. A6's single cross-stack `ServingRelease` is therefore not needed: the read-set token pins both stacks when a product needs reproducibility (answers 08_A6 OQ 1; resolves CF-A6-2).
3. **Each stack has its own publication protocol, and all of them share one shape:** materialise immutable artifacts, then prove readiness (output-complete at an admissible cut), then make a fenced, conditional, forward-only pointer move with an operation id (D6–D8; INV-3, INV-12).
   - **Web index:** a release manifest per region, published every Δ ≈ 60 s (PROPOSED). Δ is the number that sets crawl→retrievable.
   - **KE:** an oracle commit timestamp, per-backend applied watermarks and a **safe read timestamp** `t_safe = min` over the authoritative backends a plan reads exactly. Snapshot promotion of bulk bases sits on top. Exact operators read MVCC state at `t_safe`. Candidate-recall operators do not hold `t_safe` back; their candidates are validated at `t_safe`.
   - **Views:** live stores publish an applied version (view b); listings render at `K` (view c); dedicated indexes publish as release components (view d); entity pages enter through the docs pipeline (view a).
4. **Freshness is ten named lanes, each with a start event, an end event, a population and a measurement method, plus one derived user-facing measure (L0)** (D3). The lanes are B1's L1–L5, with L1 split into L1c (content head) and L1i (index), plus **L6 KE synthesis→queryable**, **L7 entity revision→entity page**, and two removal lanes, **RM1 (suppression)** and **RM2 (purge)**. Ordering uses logical clocks only. The one sanctioned wall-clock ordering is "newest observed copy" by fetch time (D2; INV-7).
5. **Removal dominates through a small, always-current deny set enforced at read time on every path**, backed by tombstones that survive compaction, replay and restore. Asynchronous purges follow (D11).
   - The deny set is cheap: about 125 MB as a filter for 10⁸ keys, probed at most about 10⁷ times a second per region. So read-time enforcement can be the authority, and index rebuilds are only an optimisation.
   - A replica whose deny epoch is too old stops serving (fail closed).
   - PROPOSED clocks: suppression p99 ≤ 15 min after acceptance (all regions); purge ≤ 30 days, inside GDPR Art. 12(3)'s one month; robots.txt re-read ≤ 24 h (RFC 9309).
   - Exa documents only "noindex, removed after the next re-fetch", with no stated clock (F10).
6. **Effects are exactly-once over at-least-once delivery** (D12). This rests on stable keys everywhere, idempotent consumers, outbox commits, table commits that carry operation ids, fencing tokens on every pointer and egress, and desired-generation activation (INV-2, INV-12, INV-16).
7. **The invariant set grows from 10 proposed to 18 refined, testable invariants** (§4). New: INV-11 one read set per request, INV-12 monotone fenced publication, INV-13 ordered per-key application, INV-14 stable continuation, INV-15 open-world reads, INV-16 effect idempotency, INV-17 tier exclusivity. INV-18 carries B1's wire-compatibility invariant for completeness.
8. **Four operator questions are returned** (`q_candidates`):
   - whether removal reaches quoted content in tenants' stored job outputs;
   - whether to publish removal clocks;
   - the cost of B1's 7-day release pin at Exa scale;
   - robots-disallow handling for already-indexed pages.

## 0. Requirements and the numbers that drive the design

**Functional requirements (what a reader may observe).**
- **R1. Reads are coherent.** A request never mixes versions of one stack (no torn release, no half-applied merge). Its content matches its ranking, unless live fetch says otherwise (B1 D9).
- **R2. Reads are fresh within named bounds.** Exa's disclosed lanes: crawl→retrievable p50 ≈ 3 min (CL-012); live feed < 1 min (CL-010); "queryable seconds after it's synthesized" (KE–Query posting, E3; A5); Contents per `maxAgeHours` (CL-020).
- **R3. Reads are reproducible on request:** release pinning (C2; B1 D9), Snapshot (C2; B1 §4.9) and version-stable KE pagination (CL-003).
- **R4. Removal wins** on every path, pinned and historical ones included (REQ-A4-04; B1 INV-4 refinement).
- **R5. Effects are idempotent:** retries, replays and duplicate deliveries create no second job, charge, webhook or artifact (B1 D8, D12; CL-053 "converges … however runs interleave, fail or replay").
- **R6. Everything is attributable:** each output resolves to observations and transformation versions (INV-5).

**Numbers** (E5 unless marked; the design-point populations are Q-23 and 01_A7 F22):

| # | Quantity | Value | Consequence (the decision it drives) |
|---|---|---|---|
| N1 | Tracked URLs | 2×10¹² (E1, 2026-10), up to 10¹³ | A 64-bit URL hash gives n²/2⁶⁵ ≈ **1.1×10⁵** colliding pairs at 2×10¹², and 2.7×10⁶ at 10¹³. 128 bits gives ≈ 6×10⁻¹⁵. **The URL key is 128 bits** (D1) |
| N2 | Pages processed per day | 10⁹–10¹⁰ (≈ 1.2×10⁴–1.2×10⁵ /s) | The docs→KE feed carries pointers, at ≈ 100 B × 10¹⁰ ≈ 1 TB/day. Seven days of feed retention is ≈ 7 TB, which is cheap (D9) |
| N3 | Served-set changes per day | f × N2 with f ∈ [0.1, 0.5] (an E5 assumption; unchanged recrawls are detected and skipped by fingerprint, CL-060) → 10⁸–5×10⁹ doc-versions/day | At Δ = 60 s: 7×10⁴–3.5×10⁶ doc-versions per release, 1,440 releases/day/region (D6) |
| N4 | Web release cadence Δ | PROPOSED 60 s | L1i ≈ processing (60–120 s) + Δ/2 + build/publish (30–60 s) + activation (10–30 s) = 130–240 s ≈ **2.2–4 min p50**, consistent with CL-012 (D3, D6) |
| N5 | Superseded versions held by a pin of window W | ≤ N3 × W: **7×10⁸–3.5×10¹⁰** for 7 days against 10¹¹ served, i.e. **0.7%–35%** of the hot footprint; 0.1%–5% for 24 h | A 7-day pin cannot live in the in-memory tier. Hot binding windows are ≈ 15 min; older pins are served from a colder path without a latency-tier promise (D4; q_candidate) |
| N6 | KE input | 10⁵ docs/s (E3, CL-002) → assume 10⁵ transactions/s and 10⁵–10⁶ claim updates/s | An oracle at 2 timestamps per transaction needs ≈ 2×10⁵ ts/s. Percolator served ≈ 2×10⁶ ts/s from one machine (F4), so a batched oracle is feasible (D8) |
| N7 | KE MVCC window | 10⁵–10⁶ updates/s × 3,600 s ≈ 3.6×10⁸–3.6×10⁹ versions per hour, against 10¹¹–10¹² claims (0.04%–4% per hour) | Fine-grained KE pins are limited to ≈ 1 h (PROPOSED). Longer enumerations pin a **promoted snapshot base**: bases are immutable, shared and retained 7 days (D8, D10) |
| N8 | Deny set | 10⁷–10⁹ keys (host and prefix scopes compress); 10⁸ keys ≈ 1.6 GB exact at 16 B/key, or ≈ 125 MB as a ~1%-FPR filter (≈ 10 bits/key) with an exact confirm on a hit | Replicated to every serving replica and probed per candidate: 10³–10⁴ QPS × ≤ 10³ candidates ≈ 10⁶–10⁷ probes/s per region, in memory. **Read-time enforcement is affordable, so it is the authority** (D11) |
| N9 | Removal clocks (anchors) | robots.txt cache ≤ 24 h (RFC 9309, F10); erasure "without undue delay", with a response within one month that can be extended by two (GDPR Art. 12(3), F10) | RM1 suppression p99 ≤ 15 min; RM2 purge ≤ 30 days (PROPOSED; D3, D11) |
| N10 | Tombstone retention | Kafka's default `delete.retention.ms` is 24 h, and a consumer lagging longer misses deletes (F5) | Every feed's tombstone retention ≥ its replay horizon; past the horizon a consumer must resync from a snapshot that already excludes removals (D10, D11) |

## 1. Findings (fresh evidence read in this row)

Every E4 source below was fetched in this row with `curl`; the PDFs were converted locally with PDFKit. The quotations are from the fetched text.

### F1 — Snapshot isolation reads at one start timestamp and admits write skew; read skew is the anomaly a mixed-version read produces

**Claim:** Under snapshot isolation (SI) "each transaction reads data from a snapshot of the (committed) data as of the time the transaction started", commits are first-committer-wins, and SI "is non-serializable" because write skew (A5B) can occur. Read skew (A5A) is a read that sees x before and y after another transaction's commit. PostgreSQL's MVCC gives each statement or transaction "a snapshot of data (a database version)", and "reading never blocks writing and writing never blocks reading".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- Berenson et al., "A Critique of ANSI SQL Isolation Levels" (SIGMOD 1995), https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tr-95-51.pdf §4.2 (Start-Timestamp, Commit-Timestamp, "First-committer-wins prevents lost updates") and the A5A and A5B definitions in the same paper.
- PostgreSQL docs, https://www.postgresql.org/docs/current/mvcc-intro.html and https://www.postgresql.org/docs/current/transaction-iso.html (Read Committed takes "a snapshot of the database as of the instant the query begins"; Repeatable Read "sees a snapshot as of the start of the first non-transaction-control statement in the transaction").
**Retrieved:** 2026-11-29T21:11:40Z (paper); 2026-11-29T21:11:33Z (PostgreSQL)
**Implication for the spec:**
- The read model is snapshot reads at a bound version. Writes are fenced, conditional pointer moves, so a stale writer cannot win (first-committer-wins at the pointer).
- The product hazard is **read skew across backends**: lexical at one release and vector at another, or a merge visible in the graph but not yet in full-text search. INV-11 forbids it.
- Write skew matters only where a decision reads several items and writes one: ER merges and budget reservations. Those take conditional transactions on what they read (D12; A6-080, A6-121).
**Outline delta:** EXTENDS INV-3 (B3 adds the read-set binding, INV-11).

### F2 — Table formats publish by an atomic, conditional swap of one metadata pointer; logical deletes leave readable bytes until snapshots expire

**Claim:**
- **Iceberg.** "All changes to table state create a new metadata file and replace the old metadata with an atomic swap". Readers "use the snapshot that was current when they load the table metadata". Writers commit optimistically and "must retry" when the base is no longer current. Writes "are never partially visible". Every commit gets a sequence number, and point-in-time reads use the "snapshot-log". In v3 and later, a `_row_id` gives each row a stable identity across rewrites.
- **Delta.** A table is "a single serial history of atomic versions". **Transaction identifiers** (`appId`, `version`) recorded "atomically … along with" the data make external writers' commits "_idempotent_". A `remove` action stays "as a _tombstone_ until it has expired". Unreferenced files are deleted by vacuum "after a user-specified retention period (default 7 days)".
- **Lance.** Commits rely on `put-if-not-exists` / `rename-if-not-exists`, which "guarantee that exactly one writer succeeds". Conflicting writers "rebase".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://iceberg.apache.org/spec/ (§Optimistic Concurrency, §Sequence Numbers, §Point in Time Reads, §Row Lineage); https://raw.githubusercontent.com/delta-io/delta/master/PROTOCOL.md (§Delta Table Specification, §Transaction Identifiers, §Add File and Remove File); https://lance.org/format/table/transaction/ (§Commit). `https://lancedb.github.io/lance/format.html` returned **404** (INACCESSIBLE; superseded by the lance.org page).
**Retrieved:** 2026-11-29T21:11:34Z (Iceberg, Delta); 2026-11-29T21:12:23Z (Lance); 2026-11-29T21:12:24Z (the 404)
**Implication for the spec:**
- Every publication in this note (web release, content head, column activation, KE promotion, deny epoch) is a **conditional pointer move**. That is the same primitive, and it is available on object storage (D6–D8; INV-12).
- The Delta `txn` pattern is the template for an **idempotent commit**: record the operation id inside the commit and check it before retrying (D12; A6-052).
- **Snapshot semantics alone do not honour later removals.** A time-travel read at version v still returns rows deleted at v+1 until those snapshots expire and the bytes are vacuumed. Removal must therefore be enforced at read time on historical and pinned reads, independently of the table format, and purges must expire snapshots (D11; INV-4).
- Physical row addresses change on rewrite. Logical references use stable keys (D1).
**Outline delta:** CONFIRMS HD-2 (versioned tables are the truth). EXTENDS INV-4 (format time travel is not removal-safe).

### F3 — Brokers deliver at least once; exactly-once is an *effect* property achieved with idempotent consumers, transactional offsets or two-phase sinks

**Claim:**
- **Kafka.** Kafka "guarantees at-least-once delivery by default". When messages have a primary key, "the updates are idempotent (receiving the same message twice just overwrites a record with another copy of itself)". Exactly-once uses a transactional producer that writes the consumer offset "in the same transaction as the output topics". "Exactly-once delivery for other destination systems generally requires cooperation with such systems".
- **Flink.** Exactly-once means "each incoming event affects the final results exactly once".
- **Outbox.** The transactional outbox avoids two-phase commit across a database and a broker, but its relay "might publish a message more than once". Idempotent consumers "record the IDs of processed messages in the database".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://kafka.apache.org/44/design/design/ (§Message Delivery Semantics, §Using Transactions; `/documentation/` is a JavaScript redirect shell, so the versioned page was read); https://flink.apache.org/2018/02/28/an-overview-of-end-to-end-exactly-once-processing-in-apache-flink-with-apache-kafka-too/; https://microservices.io/patterns/data/transactional-outbox.html; https://microservices.io/patterns/communication-style/idempotent-consumer.html.
**Retrieved:** 2026-11-29T21:12:37Z (Kafka); 2026-11-29T21:11:34Z–21:11:35Z (others)
**Implication for the spec:** Every queue in the system is at-least-once and may reorder (Skeleton is at-least-once, 01_A7 F15). "Exactly once" in this spec always means **exactly-once effects**: a stable key per effect, an idempotent apply, and state plus announcement committed together (outbox). It never means exactly-once delivery (D12; INV-16).
**Outline delta:** CONFIRMS HD-2 ("queues carry pointers"). EXTENDS INV-2 to every consumer and external effect.

### F4 — Percolator: Google's incremental web indexing on snapshot isolation, with observers, at-most-one commit per change, and a timestamp oracle

**Claim:** Percolator replaced batch indexing for Google's web index with incremental processing, which cut the average age of documents in Google search results by 50%. It provides "snapshot isolation semantics". Observers are triggered by column changes, and at most one observer transaction commits per change of an observed column; several writes may collapse into one invocation ("message collapsing"). The notification runs in a separate transaction from the triggering write, so the two are not atomic. A timestamp oracle hands out strictly increasing timestamps, about 2 million per second from a single machine. Lock cleanup is lazy, synchronised on a primary lock, and can delay a commit by tens of seconds, which the paper calls "tolerable" for incremental indexing of the web.
**Status:** VERIFIED
**Evidence class:** E4 (OSDI 2010)
**Evidence:** Peng and Dabek, "Large-scale Incremental Processing Using Distributed Transactions and Notifications", https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Peng.pdf (§1, §2.2, §2.3, §2.4).
**Retrieved:** 2026-11-29T21:11:39Z
**Implication for the spec:**
- An E4 precedent for two of our choices. Derived pipelines are trigger-on-change, at-most-one-committed effect per change, and coalescing (D12). The KE commit clock comes from a monotone oracle with batching, sized in N6 (D8).
- It also shows that the triggered work is *not* atomic with its trigger. Readiness has to be proven at publication; trigger order proves nothing (INV-3).
**Outline delta:** CONFIRMS T8 (correctness without global transactions over the whole system); EXTENDS INV-2.

### F5 — Tombstones expire; a consumer that lags past tombstone retention can miss deletes

**Claim:** In a compacted Kafka log, a null-payload record is "a tombstone". Delete markers "will themselves be cleaned out of the log after a period of time". A consumer sees all delete markers only if it "reaches the head of the log in a time period less than the topic's delete.retention.ms setting (the default is 24 hours)"; otherwise "it is possible for a consumer to miss delete markers".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://kafka.apache.org/44/design/design/ (§Log Compaction). Delta's tombstone expiry (F2) is the table-format analogue.
**Retrieved:** 2026-11-29T21:12:37Z
**Implication for the spec:**
- Every change feed and replay path needs **tombstone retention ≥ its replay horizon**.
- A consumer past the horizon gets an explicit "resync required" error and rebuilds from a snapshot that already excludes removed keys. It never silently resumes (D10, D11; INV-4, INV-14).
- This is the classic way a removal is resurrected.
**Outline delta:** EXTENDS INV-4 (A6-060, A6-088).

### F6 — Search engines expose visibility as "refresh" or "immediate", and consistent deep pagination as a point-in-time that keeps old segments alive

**Claim:**
- **Elasticsearch.** Documents are searchable "within 1 second". A **refresh** "makes all operations performed on an index since the last refresh available for search".
  - Without a point in time (PIT), "If a refresh occurs between these requests, the order of your results may change, causing inconsistent results across pages".
  - A PIT is "a lightweight view into the state of the data as it existed when initiated". "Keeping older segments alive means that more disk space and file handles are needed".
  - PIT searches add a unique tiebreaker (`_shard_doc`). `from`/`size` stops at 10,000 hits, and deep paging uses `search_after` with a PIT.
- **Vespa.** "After a successful response, changes to the search indexes are immediately visible by default". Vespa offers "eventual consistency across replicas". "Multi-document transactions are not supported". "Each document write assigns a new wall-clock timestamp", so NTP is required and clock drift can cause "timestamp collisions".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- https://www.elastic.co/guide/en/elasticsearch/reference/current/near-real-time.html, which redirected to https://www.elastic.co/docs/manage-data/data-store/near-real-time-search;
- https://www.elastic.co/docs/api/elasticsearch/operation/operation-open-point-in-time;
- https://www.elastic.co/docs/reference/elasticsearch/rest-apis/paginate-search-results;
- https://docs.vespa.ai/en/content/consistency.html. The first try at `docs.vespa.ai/en/consistency.html` landed on a 404 page (INACCESSIBLE); the `/en/content/` path was read.
**Retrieved:** 2026-11-29T21:11:38Z–21:11:39Z (Elastic); 2026-11-29T21:12:23Z (Vespa; the failed path at 21:11:38Z)
**Implication for the spec:**
- **Visibility granularity is a cost/freshness dial.** Per-document immediate visibility (Vespa) and second-level refresh (Elasticsearch) both lack a multi-document or cross-index atomic cut. Our release-per-Δ trades seconds of freshness for that cut (D6; N4).
- A PIT is the E4 analogue of the KE's version-pinned cursor, with its retention cost made explicit (D10; N7).
- Ordering by wall-clock timestamps needs bounded skew and still collides. We order by logical clocks (D2; INV-7).
**Outline delta:** EXTENDS HD-4 (contract-level comparison material for X3) and REQ-A7-06.

### F7 — API conventions for continuation and idempotency: opaque, parameter-bound, non-authorising page tokens; keys retained ≈ 24 h and compared against the original parameters

**Claim:**
- **AIP-158 (pagination).** Page tokens "must be opaque (but URL-safe) strings". When paginating, the other parameters "must match", or the API "should send an INVALID_ARGUMENT error". Tokens "must not provide any form of authorization to the underlying resources". APIs "may expire page tokens a reasonable time after they have been sent".
- **AIP-155 (request ids).** A request id "must guarantee idempotency", and a duplicate should return "the response for the previously successful request".
- **Stripe.** Keys of up to 255 characters may be pruned after "at least 24 hours". The idempotency layer "compares incoming parameters to those of the original request and errors if they're not the same".

**Status:** VERIFIED
**Evidence class:** E4 (upstream API design guidance; Stripe as an E2-like public contract of a third party)
**Evidence:** https://google.aip.dev/158; https://google.aip.dev/155; https://docs.stripe.com/api/idempotent_requests.
**Retrieved:** 2026-11-29T21:11:37Z
**Implication for the spec:** These confirm B1 D8 and D11. B3 adds one rule: **a cursor never carries authority**. Every page re-checks tenancy, region and the current deny epoch, so a cursor minted before a removal cannot reveal the removed item (D10; INV-14, INV-4).
**Outline delta:** CONFIRMS B1 D8, D11.

### F8 — Event time is not processing time, and watermarks are not proof of completeness

**Claim:** "Event time for a given event essentially never changes, but processing time changes constantly". Watermarks "are sometimes too fast, meaning there may be late data that arrives behind the watermark", and "sometimes too slow … the watermark can be held back for the entire pipeline by a single slow datum".
**Status:** VERIFIED
**Evidence class:** E4 (VLDB 2015)
**Evidence:** Akidau et al., "The Dataflow Model", https://www.vldb.org/pvldb/vol8/p1792-Akidau.pdf (§1.1, §2.3).
**Retrieved:** 2026-11-29T21:11:39Z
**Implication for the spec:**
- **Readiness is output-complete at a committed table version.** It is never an event-time watermark (A6-067).
- A global minimum watermark (the KE's `t_safe`) is held back by its slowest backend. The design therefore computes `t_safe` over the backends a plan touches, requires heartbeats from idle partitions, and alarms on watermark stalls (D8).
- Late, earlier-dated corrections are new versions, not out-of-window drops (A6-062).
**Outline delta:** CONFIRMS INV-7 (distinct clocks).

### F9 — Bitemporal history and session guarantees

**Claim:**
- **Bitemporal history.** It "treats time as two dimensions: actual history records what history should be given perfect transmission of information, while record history captures how our knowledge of history changes".
- **Monotonic reads.** If a process performs r1 then r2, "r2 cannot observe a state prior to the writes which were reflected in r1"; "reads cannot go backwards".
- **Read-your-writes.** A write before a read in a session "must be visible to the read".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** Fowler, "Bitemporal History" (2021-04-07), https://martinfowler.com/articles/bitemporal-history.html; https://jepsen.io/consistency/models/monotonic-reads; https://jepsen.io/consistency/models/read-your-writes.
**Retrieved:** 2026-11-29T21:11:35Z (Fowler); 2026-11-29T21:15:35Z (Jepsen)
**Implication for the spec:**
- KE claims carry **valid time** ("actual") and entity revisions carry **transaction time** ("record"). An as-of read names both coordinates (D13; A6-075).
- **Search makes no cross-request monotonic-reads promise.** A client can see an older release on a different replica during a rollover. It can detect this from the token, or pin.
- **The job store does promise read-your-writes per tenant and region**, so a created job is always visible to the next read (D5).
**Outline delta:** EXTENDS HD-6 (bitemporal) and B1 D8 ("cannot tell not yet visible from never created").

### F10 — Removal anchors: Exa removes on re-fetch (no stated clock); robots.txt caches for ≤ 24 h; GDPR sets "without undue delay" and one month to act

**Claim:**
- **Exa (E2).**
  - ExaSearchBot: "robots.txt controls crawling, not indexing. To remove a page already in Exa's index, use a noindex … ExaSearchBot drops the page after it next re-fetches it" (page "Last Updated: November 13, 2026").
  - ExaUser: "Because fetches are initiated by a user, robots.txt rules may not apply" ("Last Updated: November 2, 2026").
  - The FAQ: "Exa removes the page after its next re-fetch", and "The index changes continuously as pages are discovered, refreshed, or removed".
  - No removal clock, takedown process or erasure process is documented in the pages read. That is **unknown, not absent**.
- **RFC 9309.** Crawlers "SHOULD NOT use the cached version for more than 24 hours, unless the robots.txt file is unreachable". An unreachable robots.txt (5xx) means the crawler "MUST assume complete disallow". The rules "are not a form of access authorization".
- **GDPR.** Art. 17 grants erasure "without undue delay". Where data were made public, the controller takes "reasonable steps" to inform others of erasure requests for "any links to, or copy or replication of" the data. Art. 12(3) requires action "without undue delay and in any event within one month", extensible "by two further months".

**Status:** VERIFIED
**Evidence class:** E2 (Exa); E4 (RFC; regulation text)
**Evidence:** https://crawler.exa.ai/; https://exauser.crawler.exa.ai/; https://exa.ai/docs/admin/faqs.md (found via https://exa.ai/docs/llms.txt); https://www.rfc-editor.org/rfc/rfc9309.txt (§2.3.1.4, §2.4); https://gdpr-info.eu/art-17-gdpr/; https://gdpr-info.eu/art-12-gdpr/.
**Retrieved:** 2026-11-29T21:15:00Z (Exa crawler pages, llms.txt); 2026-11-29T21:15:06Z (FAQ); 2026-11-29T21:11:35Z–21:11:36Z (RFC, GDPR)
**Implication for the spec:**
- Removal has **several bases with different reach and clocks** (D11).
- For noindex, the suppression clock starts at the re-fetch that sees it. Fidelity is exact: robots.txt governs crawling, not indexing.
- A user-initiated fetch may read a noindexed page, but its copy is never served to anyone else. Legal removal blocks even that.
- The purge SLA sits inside one month.
- A robots.txt change is observed within 24 h on active hosts, and a 5xx robots.txt halts background crawling of that host.
- **CF-016:** the ExaUser page reads "Last Updated: November 2, 2026", which supports 04_A4's reading over S-026's 2026-11-13 (that date belongs to the crawler page).
**Outline delta:** CONFIRMS 04_A4 F16 (removal is re-fetch-driven at acquisition). EXTENDS INV-4 (bases, reach, clocks).

### F11 — Fencing tokens: the storage side must reject writes carrying a superseded token

**Claim:** A lease holder can pause past its lease and then write. The fix is "a fencing token with every write request to the storage service": a number that "increases … every time a client acquires the lock". The storage service must take "an active role in checking tokens" and reject stale ones.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** Kleppmann, "How to do distributed locking" (2016-02-08), https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html.
**Retrieved:** 2026-11-29T21:11:35Z
**Implication for the spec:**
- Every publication pointer and every head CAS checks a monotone token: acquisition generation, desired column generation, publisher lease epoch, job lease generation or deny epoch (D12; INV-12).
- 08_A6's egress gateway (A6-022) applies the same rule at network egress. A database fence cannot stop a stale socket.
**Outline delta:** CONFIRMS A6-015, A6-022, A6-058 (proposed INV-A6-a, INV-A6-d).

## 2. Decisions (D1–D14)

Every decision is **DECIDED (B3)** unless marked PROVISIONAL. Mechanisms harvested from the prior design are cited by A6 id and labelled PROPOSED (E5), per REQ-A6-01. Nothing in §2 is attributed to Exa unless an E1/E2 citation says so.

### D1 — Identities: what is stable, and across what

**Decision.** Eleven identities, each with a key rule and a stability scope. **Logical references always use keys; physical addresses are valid only inside one table version.**

| Identity | Key (PROPOSED encoding) | Minted by | Stable across | Not stable across | Notes |
|---|---|---|---|---|---|
| **URL (locator)** | `url_key = H128(canonical_url)`, where `canonical_url` is the URL normalised under normalisation policy version `p` | acquisition (C1) | crawls, releases, model changes, regions | a normalisation-policy change, which is an explicit migration with an alias table `old_key → new_key` | 128 bits because of N1. Redirects and `rel=canonical` are **observations**, not identity (A6-013) |
| **Representation** | `(url_key, profile)`, profile = {actor: crawler \| user-fetch, region, render mode, tenant scope (C3)} | acquisition | as the URL | — | Tenant-scoped representations never enter shared caches or shared coalescing (Q-33; B1 D10) |
| **Observation** | `obs_id`, unique and minted at acceptance. Its dedup key is the source position: crawl `(url_key, profile, generation g)`; vendor `(vendor, dataset, delivery, record_key, record_version)`; live feed `(feed, partition, seq)`; user fetch `(url_key, profile, request_id)` | observation layer | **forever** (INV-1). A purge removes the payload and keeps a purge tombstone with the same `obs_id` | — | `g` is a per-representation generation reserved **before** dispatch (A6-015). A vendor sequence is a position, not a time (A6-076) |
| **Content body** | `digest = SHA-256(raw bytes)`, content-addressed | observation layer | forever (until purge) | — | Many observations may share one body |
| **Document (web-index unit)** | `doc_key = url_key` of the canonical URL selected for serving; the public Search `id` is that canonical URL (B1 D9) | docs pipeline (D2/D3) | releases, while the canonical choice holds | canonical re-selection (e.g. a dedup-cluster change). No public promise beyond B1 D9, which promises stability only for entity and job ids | Near-duplicate cluster ids are derived artifacts and unstable |
| **Document version** | `(doc_key, obs_id, active definition set)` | docs pipeline | — | — | What a release indexes per document (INV-11, per-document agreement) |
| **Row / fragment** | logical: the table's primary key (`obs_id`, `doc_key`, `claim_id` …), carried as a stable row id that survives rewrites (Iceberg's `_row_id` is the E4 pattern, F2). Physical: `(table, version, fragment, offset)` | table substrate (E1/E2) | logical keys: forever. Physical: **one table version** | compaction and rewrite (physical) | Queue messages carry `(table, version, fragment, row mask)` pointers (01_A7 F15) **plus the logical keys**. If the version has been collected, the consumer re-resolves by key at a newer version (D12) |
| **Derived artifact** | `artifact_key = H(definition digest, ordered input ids)`. The definition digest covers code version, model id and version (CT-016), prompt version, parameters and output schema (A6-057, A6-059) | the derivation that commits it | forever (content-addressed) | — | Activation is separate: the desired generation token per column (A6-058; INV-12) |
| **Claim** | `claim_id = H(subject ref, predicate@version, normalised value, qualifiers, valid-time interval, source obs_id, extractor artifact_key)` | KE construction (F2) | re-runs of the same extractor version | a new extractor version, which replaces the assertion set within its declared scope (A6-086) | The same fact from two sources is two claims (two supports) |
| **Entity** | `entity_id = {entityHost}/<type>/<opaque id>` (B1 D13) | KE resolution (F3) | releases, re-indexing, model and ER-policy changes; **never reused**, not even after a purge | — | A merged-away id resolves to its survivor, and a split keeps the id with the primary cluster (INV-9) |
| **Revision / version** | entity revision `(entity_id, rev)` with `rev` monotone per entity, plus `ke_commit_ts`. Also: web release id `n` (monotone, global across regions); KE commit timestamp; promotion id; deny epoch `e`; job event `seq` | the owning stack | forever (ids are never reused) | — | These are the **logical clocks** of D2 |

**Evidence class:** E5 over E4 (F2) and E2 (B1 D9, D13)
**Evidence:** F2 (row lineage; physical addresses change on rewrite); N1; A6-013, A6-015, A6-057, A6-059, A6-076, A6-080, A6-086; B1 D9, D13; 01_A7 F15.
**Options considered for the URL key:** (a) a 64-bit hash; (b) a 64-bit hash plus a collision table; (c) 128 bits.
**Why not the others:** (a) gives ≈ 10⁵ colliding pairs at 2×10¹² URLs (N1), which would silently merge two documents' histories. (b) works but adds a lookup on the hot path and a mutable table to every join.
**Invariant:** INV-1 (observations), INV-2 (artifacts), INV-9 (entities); logical keys only cross table versions.
**Failure mode:** A normalisation-policy change re-keys URLs mid-flight. *Mitigation:* treat it as a migration: an alias table, dual reads during cutover, and a new release only once both the alias and the re-keyed views are output-complete (D6).
**Implication for the spec:** C1 owns normalisation and its versioning. E1 owns the row-id implementation. F3 owns entity minting. G5 indexes `doc_key → obs_id` per release.
**Outline delta:** EXTENDS INV-1, INV-2 and INV-9; REFINES B1 D9 (the Search `id` is stable only as far as canonical selection is).

### D2 — The clock registry (INV-7)

**Decision.** Every timestamp in the system comes from one registered clock. **Ordering, conflict and visibility decisions use logical clocks.** Wall clocks measure SLOs and carry product semantics. They decide order in exactly one place: choosing the newest observed copy of a URL (rule W1 below).

**Physical clocks** (stamped in UTC from NTP-disciplined hosts):

| Clock | Event it stamps | Stamped by | Used for | Public field (B1 D10) |
|---|---|---|---|---|
| `t_pub` publication | When the source says the content was published or updated. Estimated, untrusted, may be missing | extraction (D1/D2) | date filters; L0 | `publishedDate` (web), `startPublishedDate`/`endPublishedDate` |
| `t_valid` valid time | The interval `[from, to)` in which a claimed fact holds in the world (half-open; A6-075) | KE construction | bitemporal queries | entity properties (C2 as-of) |
| `t_fetch` observation | Fetch completion at our fetcher | fetch fleet, user fetch | `maxAgeHours`, `snapshotAsOf`, rule W1, L1, L4 | `observedAt` (extended) |
| `t_deliver` / `t_event` | Vendor delivery time and live-feed event time (the source's) | ingest | L2, L3 (informational) | — |
| `t_accept` acceptance | Durable commit of the observation (ObservationCommitted) | observation layer | L1, L2, L3 starts | — |
| `t_derive` derivation commit | Commit time of the table version that committed an artifact | table substrate | L1 breakdown | — |
| `t_head` content-head advance | When `/contents` can serve the observation | content store | L1c end | — |
| `t_rel_pub` release publication | The registry pointer CAS for a release | release publisher | audit | — |
| `t_act` activation | When a replica (or, at a quantile, a region) started serving a release | serving replicas | **L1i end**, L7 end | — |
| `t_ke_commit` KE transaction time | Commit of a KE transaction (a claim, a resolution decision, an entity revision) | KE oracle (D8) | L6 start, L7 start; entity-page `publishedDate` (B1 D10) | `publishedDate` on view (a) |
| `t_ke_vis` KE visibility | The wall time at which `t_safe` passed `t_ke_commit` in a region | KE query engine | L6 end | — |
| `t_render` render | A render of view (b) or (c) | serving | L3 end | `publishedDate` on views (b) and (c) |
| `t_req` request | Arrival at the gateway | gateway | L4 start; binding | `searchTime` basis |
| `t_job` job store | Job create, start, end and schedule transitions | job store (I4) | L5 | `createdAt`, `startedAt`, `completedAt`, `nextRunAt` |
| `t_rm_accept`, `t_rm_eff`, `t_purged` | Removal accepted; suppression effective everywhere; purge verified | removal service (D11) | RM1, RM2 | — (internal; never per item) |

**Logical clocks** (each is monotone in its scope and is the only thing that orders events in that scope):

| Logical clock | Scope | Orders |
|---|---|---|
| acquisition generation `g` | representation `(url_key, profile)` | observations of one representation; the head CAS (A6-015) |
| vendor sequence, feed `seq` | `(vendor dataset)` or `(feed partition)` | records of one source key (A6-076) |
| table version | one table | commits; queue pointers; cuts |
| column generation | one derived column | activation (A6-058) |
| web release id `n` | global (activated per region) | web publications, rollbacks included (rollback is a forward move, D6) |
| KE commit ts | the KE (oracle, D8) | KE transactions; MVCC reads |
| entity `rev` | one entity | entity revisions; the entity-page feed |
| KE promotion id | the KE query engine | base switches |
| deny epoch `e` | global | suppression state (D11) |
| job event `seq` | one job | job events (B1 D12) |
| Monitor window cursor | one monitor | runs (D10) |

**Rules.**
- **W1 (the one sanctioned wall-clock order).** The content head of a URL is the admissible public observation with the greatest `t_fetch`, ties broken by `obs_id`. It spans representations, crawler and user fetch included. Inside one representation, generation decides (A6-015). Skew between our own NTP-disciplined fetchers is milliseconds, while content changes at the scale of minutes, so a wrong pick within the skew is harmless. This is not acceptable anywhere else: Vespa's wall-clock versioning shows the collision hazard (F6).
- **W2.** No freshness value is ever computed on a clock other than the one the field names. For example, `maxAgeHours` uses `t_fetch`, never `t_accept` or `t_rel_pub`.
- **W3.** Clock skew is monitored per host. A host whose skew exceeds 1 s (PROPOSED) is fenced from stamping `t_fetch` (a K2 alarm).

**Evidence class:** E4 (F6, F8, F9), E2 (B1 D10), E5
**Evidence:** F6 (wall-clock collisions), F8 (event vs processing time), F9; B1 D10's clock table; A6-005, A6-015, A6-075, A6-076; 04_A4 F22.
**Options considered:** (a) one wall clock for everything; (b) hybrid logical clocks everywhere; (c) a registry of named physical clocks with per-scope logical clocks for ordering.
**Why not the others:**
- (a) orders concurrent writes by skewed clocks (lost updates, F6) and conflates lanes (CF-013).
- (b) is a valid implementation of several of (c)'s logical clocks (the KE oracle may be a hybrid logical clock, OQ-B3-05). It is not a substitute for named product clocks such as `t_pub` and `t_valid`.

**Invariant:** INV-7.
**Failure mode:** A fetcher's clock jumps forward by an hour, and W1 then prefers its stale copy as "newest". *Mitigation:* W3 fencing, plus a head-advance sanity check that rejects `t_fetch > t_accept + ε`.
**Implication for the spec:** K2 owns the clock-skew monitor. Every OpenAPI date field carries B1's `x-<P>-clock` annotation (REQ-B1-17), drawn from this registry.
**Outline delta:** CONFIRMS INV-7 and B1 D10; EXTENDS them (logical clocks, W1–W3). **CF-013 disposition:** the 2025 "refresh them every minute" is a statement about revisit cadence on the scheduler clock, with no denominator. The ≈ 3-minute figure is the L1i processing lane. Different clocks and populations, never reconciled (kept separate).

### D3 — The freshness lanes: definitions, events, populations and measurement

**Decision.** There are ten lanes plus the derived L0, extending B1 D10's L1–L5. Every freshness metric and SLO names exactly one lane, and its population (the denominator, with recorded exclusions; A6-005), quantile and region. Lane latency is reported as **mergeable histograms**: shard or region p99s are never averaged (A6-131).

| Lane | Definition | Start event | End event | Population (denominator) | How measured | Target (PROPOSED; B2 re-derives) |
|---|---|---|---|---|---|---|
| **L0** publication→searchable (derived, user-facing) | discovery plus L1i | `t_pub` | `t_act` (region) | documents with a trusted `t_pub` (sitemaps or feeds with `lastmod`, news) | per document, plus canary pages we control, published on a schedule | reported, not an SLO (it depends on discovery and revisit, C2) |
| **L1c** crawl→content-visible | an observation becomes servable by `/contents` | `t_fetch` | `t_head` | accepted public observations that advance a head | exact, per observation, from lineage stamps | p50 ≤ 2 min, p99 ≤ 10 min |
| **L1i** crawl→retrievable | a new document version becomes retrievable by `/search` | `t_fetch` | `t_act` of the first release in the region that indexes `(doc_key, obs_id)` | **changed** versions admitted to the served set. Excluded and counted: unchanged recrawls (Simhash skip, CL-060), rejected and suppressed pages | exact, per release, over every newly indexed version. The release builder records `t_fetch` per document; activation records `t_act` | p50 ≤ 5 min, p99 ≤ 30 min (Exa ≈ 3 min p50, CL-012, E1, is context, not a target) |
| **L2** vendor feed→indexed | a vendor record becomes visible | `t_accept` of the delivery | `t_act` (web) or `t_ke_vis` (KE) | records that change visible state | exact, per delivery batch | per source contract (hours to days for a new dataset, minutes for an update; A5) |
| **L3** live feed→rendered | a live-store event becomes visible in renders | `t_accept` of the event | the live store's applied watermark passes it (the first render that can include it) | events that change rendered state | exact: watermark history per store; also render staleness `t_render − watermark` | p99 < 60 s (Exa flights < 1 min, CL-010, is context) |
| **L4** request-time fetch | a live fetch for a request | `t_req` | `t_fetch` (or timeout) | URLs that took the live path (B1 D10 rows 2, 5, 8b) | exact, per URL, outcome-labelled | bounded by `livecrawlTimeout` T (B1 D10) |
| **L5** scheduled-job slack | a scheduled run starts | scheduled time | `t_job` start | scheduled runs | exact | ≤ 30 min for Search Monitors (exact, B1 §4.7) |
| **L6** KE synthesis→queryable | a KE commit becomes readable through the KE query engine | `t_ke_commit` | `t_ke_vis` in the region | KE transactions (claims, resolution decisions, revisions) | exact, derived from the `t_safe` advancement history: lag(c) = (wall time at which `t_safe` ≥ c) − c | p50 ≤ 5 s, p99 ≤ 30 s (KE–Query "seconds after it's synthesized", E3, A5) |
| **L7** entity revision→entity page | a committed revision is reflected in the view (a) document served by `/search` | `t_ke_commit` | `t_act` of the release that indexes that revision's page | revisions that change the rendered page | exact, through the entity-page feed's lineage | p50 ≤ 10 min, p99 ≤ 60 min |
| **RM1** removal→suppressed | a removal takes effect on every read path in every region | `t_rm_accept`, or for noindex the `t_accept` of the observation that carries it | every serving replica in every in-scope region has acknowledged epoch `e ≥ e(rm)` (= `t_rm_eff`) | accepted suppressions, by basis | exact: epoch acknowledgements | p99 ≤ 15 min |
| **RM2** removal→purged | every derived artifact and stored copy that must be physically removed is gone and verified | `t_rm_accept` | `t_purged` (verification job passes) | suppressions whose basis requires a purge (D11) | exact, per suppression | ≤ 30 days (inside GDPR Art. 12(3)'s one month, F10) |

**Per-surface lane binding** (refines B1 D10's table):
- **Search** (any tier): L1i, L2, L3 for its candidates, and L7 for entity pages. Add L4 when `maxAgeHours` triggers a live fetch.
- **Contents:** cached is L1c and L2; live is L4; entity id is L6; render-on-request and listings are L3 and L6.
- **Answer:** as Search `auto`.
- **Agent, Websets:** L1–L4 and L6, through their tools.
- **Monitors:** L5 + L1i.
- **Snapshot:** none (history).
- **KE query engine** (internal) and **Agent Monitors** (C2): L6.

**Evidence class:** E5 over E1 (CL-010, CL-012), E3 (A5), E2 (B1 D10), E4 (F8, F10)
**Evidence:** B1 D10; 04_A4 F22 (REQ-A4-07); A6-005, A6-006, A6-131; F8, F10; N4.
**Options considered:** (a) one "freshness" SLO; (b) B1's five lanes unchanged; (c) B1's lanes plus a content/index split, the KE lanes and the removal lanes.
**Why not the others:**
- (a) is meaningless across clocks (CF-013).
- (b) leaves Contents and Search sharing one lane even though they read different publications (heads vs releases), and leaves the KE's "seconds" target and the removal clock with no lane at all.

**Invariant:** INV-7. No lane metric without a start event, an end event and a denominator.
**Failure mode:** A release stalls, so L1i breaches while L1c is healthy. *Mitigation:* the split is exactly what makes this diagnosable. The alarm fires on the release publisher, not on the crawler.
**Implication for the spec:** K2 owns one metric per lane (REQ-B1-18). B2 owns the targets. A6-006's illustrative 5-minute split is replaced by per-lane budgets derived from N4.
**Outline delta:** EXTENDS B1 D10 and REQ-A4-07 (ten lanes plus L0, against seven named until now).

### D4 — Read sets and the read-set token (the `releaseId`; resolves OQ-B1-03)

**Decision.**

**What a read set is.** A **read set** is the tuple of versions one request (or one cursor page, or one job tool call) reads:

```
ReadSet {
  region,                      // INV-10
  R: web release id | null,    // one manifest: every value tier, view and dedicated vertical index of the region
  K: KE read version | null,   // a KE timestamp (≤ t_safe), or a promoted base plus a timestamp
  C: content-head table version | null,  // Contents only
  E: deny epoch (lower bound),           // informational; never pinnable
  S: { live store -> applied version },  // used by view (b) renders; informational, for lineage (INV-5); not pinnable
  M: model-set id              // implied by R: query encoders and rerankers named in the manifest
  fmt                          // token format version
}
```

**The token.** The **read-set token** is the opaque, URL-safe serialisation of a ReadSet. It is integrity-protected (MAC) and never user-parseable (F7). The B1 header `x-<P>-release` carries it (B1 D9, CT-B1-33). It names what was read. It **confers no authority** (F7): a replayed token is re-authorised like any request.

**Binding rules.**

| Surface | `R` | `K` | `C` | Why |
|---|---|---|---|---|
| Search (every tier), Answer's retrieval, Monitors' retrieval | the newest release **activated on the serving replica** at admission | **`K_R`, the KE version recorded in the manifest of `R`**: the KE cut the release's entity pages and entity-link table were built at (D9). Geo listings (view c) shown inside Search also render at `K_R`, which is minutes old and so inside the KE MVCC window | — | **Release-aligned:** entity-page text, `entities[]` payloads, entity links and listings all come from one KE version. That gives no cross-stack read skew, and pinning `R` reproduces the joins. View (b) renders inside Search record their live-store version in `S` |
| Contents by URL (cached) | — | `K_now` (for entity joins on web URLs) | the newest committed head-table version at admission | Contents is the "freshest stored copy" path (B1 D10) |
| Contents by entity id (view a), listings (view c) | — | `K_now = t_safe` in the region at admission | — | B1 D10 row 19: the current published revision |
| Render-on-request (view b) | — | — | — (the live store's applied version is recorded instead) | its own store (D9) |
| KE query engine (internal; Agent Monitors C2) | — | `t_safe(B_exact)` at admission (fast) or the pinned `K` | — | D8 |
| A cursor page | the cursor's pinned version | the cursor's pinned version | — | D10 |
| A job tool call | per call, as for its surface. The job records every call's token (INV-5) | per call | per call | D5 |

**Binding happens once, at admission.** Every operator in the request DAG reads only the bound versions (H2). A release rollover during a request never affects it (B1 D9 failure mode; REQ-B1-14). Retention guarantees that a bound release stays loaded for at least the maximum server deadline of any tier plus a margin (the **hot binding window**, PROPOSED 15 min).

**Pins (C2; B1 D9).**
- `<P>-Release: <token>` replays with the token's `R`, `K` and `C` (plus its `M`). **`E` is always the current epoch.** The result is the original ranking with suppressed items removed and back-filled deterministically from the next candidates (D11). Pinned results are therefore reproducible **modulo removals**, and the difference from the original is exactly what removal explains (a testable property).
- A pin outside retention is `409 RELEASE_NOT_RETAINED` (B1, exact). It is never served at "latest" (INV-8).
- A pin minted in another region is refused (INV-10).
- **What a pin reproduces.** Everything served from the release itself: every tier, view and component, plus entity pages and the entity-link view, all retained with the release.
- **The one exception: geo listings.** A geo listing (view c) inside a pinned Search replay renders at `K_R` only while `K_R` is inside the KE MVCC window (≈ 1 h, D8). After that it renders from the newest retained KE base at or before `K_R`, and the replay's token records that base. View (b) renders are never reproducible (live stores keep no history; D9).
- **Retention classes** (PROPOSED; N5):
  - **hot**: the binding window, ≈ 15 min, at full tier latency;
  - **pin**: 7 days (B1's figure), served from colder copies of the superseded segments, with **no latency-tier guarantee**. The ranking inputs are identical; the latency is not.

  The 7-day figure costs up to 0.7%–35% of the hot index footprint if held hot. It is returned as a `q_candidate`.

**Extended disclosure.**
- Every response's token already identifies the read set.
- The `extended` profile MAY add `readSet{releasePublishedAt, keAsOf}` (B1 D3's opt-in extended profile; never in `compat`).
- Nothing about suppression is disclosed per item (D11).

**Evidence class:** E4 (F1, F7), E2 (B1 D9, D10, D13), E5
**Evidence:** F1 (one snapshot per transaction; read skew), F7 (opaque, non-authorising tokens), N5; B1 D9, D10, D13, OQ-B1-03; A6-003, A6-090, A6-032.
**Options considered:**
- (a) `releaseId` = the web release only;
- (b) one global release spanning both stacks (A6-090 as originally harvested);
- (c) a per-request read-set tuple naming each stack's version separately, with joins release-aligned.

**Why not the others:**
- (a) cannot reproduce entity joins or Contents reads, and leaves cross-stack skew undetectable.
- (b) couples the two stacks' publication clocks, so one stack's slowness blocks the other's freshness. It is the global cut HD-1 and REQ-A7-06 reject (CF-A6-2).

**Invariant:** INV-11 (one read set per request); INV-4 (`E` never pinned); INV-8 (no silent re-bind).
**Failure mode:** **A KE fix lands and Search keeps showing the old entity value for up to L7.** That is the price of release alignment, accepted because Search's entity freshness is a document lane anyway. *Mitigation:* Contents by entity id and the KE engine read `K_now`, and L7 is monitored.
**Implication for the spec:**
- G5 records `K_R` in every manifest.
- H2 binds at admission and threads the read set through every DAG node.
- J1 and the gateway serialise the token.
- K1 uses pins plus Snapshot (D13).
- B2 sizes both retention classes.

**Outline delta:** RESOLVES OQ-B1-03; EXTENDS CT-B1-33 into CT-B3-01; REFINES B1 D10 row 19 (it applies to `/contents`; inline contents on Search are release-aligned: CF-B3-01).

### D5 — Read modes and what each guarantees

**Decision.** Ten read modes. Each surface uses one of them, or a named composition (§3 gives the matrix).

| Mode | Binds | Guarantees | Does not guarantee |
|---|---|---|---|
| **RM-F fast/latest** (web) | `R` = the replica's newest activated release, `K_R`, current `E` | one release per request (INV-11). Ranking is deterministic in `R` for the non-generative tiers (B1 D9). Every document's content is the observation `R` indexed (D7). Staleness relative to the region's newest published release ≤ the activation lag (PROPOSED p99 ≤ 60 s) | monotonic reads across requests: a rollover can serve `n` then `n−1` from two replicas (F9). Detectable from the token |
| **RM-P pinned release** (C2) | the token's `R`, `K`, `C`; current `E` | the RM-F guarantees for that read set, reproducibly, minus suppressed items, which are back-filled deterministically (geo listings: the D4 exception) | latency tier (D4 retention classes); availability past retention (an explicit 409) |
| **RM-C content head** (Contents, cached) | `C`, `K_now`, current `E` | the newest admissible stored copy by W1 at `C` (B1 D10 rows 1, 4, 9) | that Search returns the same copy at the same moment (D6 atomicity table) |
| **RM-L live fetch** | the live observation for content; `R` for ranking when on Search | content observed ≤ 60 s before the request for `maxAgeHours: 0`, never stale (B1 D10 row 8b). Ranking is unaffected (B1 D9) | reproducibility of the content |
| **RM-S snapshot** (C2; history) | `R` for candidates, plus observation-clock bound `t`; current `E` | content = the newest **unsuppressed** observation with `t_fetch ≤ t` (B1 §4.9) | a frozen ranking (exact Exa behaviour, CL-029). Combine with RM-P for that |
| **RM-R render-on-request** (views b, c) | the live store's applied version (b), or `K_now` (c); current `E` | one store version per render. Identical inputs and version give an identical render (template version pinned) | that two renders seconds apart are equal |
| **RM-KF KE fast** | `t = t_safe(B_exact)` | **one timestamp for the whole query across every backend** (D8). Exact operators read MVCC state at `t`. Candidate-recall operators are validated at `t`, so every returned fact is as of `t` | full recall of facts committed between a recall backend's version and `t` (bounded by that backend's lag; A6-094) |
| **RM-KP KE pinned enumeration** | a pinned `K`: a timestamp inside the MVCC window (≈ 1 h) or a promoted base (7 days); current `E` | version-stable cursor pages: no duplicates, no skips, no mixing (D10; INV-14) | that items are still true now |
| **RM-KA KE as-of** (C2: backtests, eval) | a transaction-time bound `T_tx` and a valid-time point `T_v`; current `E` | knowledge as recorded at `T_tx` about the world at `T_v`, using membership and revisions as of `T_tx`, never today's mapping (A6-075) | facts whose sources have since been removed (removal dominates even here, INV-4) |
| **RM-J job store** | the job store's own transactions (I4) | **read-your-writes per tenant and region**: a created job, item or event is visible to every later read in its region (F9; B1 D8). Lists follow B1 D11 keyset semantics | snapshot consistency across a whole Webset during processing. Items are tailable instead (B1 D11) |

**Agentic jobs** (Agent, Websets, Monitors) compose these modes:
- Each search or contents call binds its own read set, and the job records the call's token in its step log (INV-5).
- A Websets candidate enumeration over the KE pins a base (RM-KP), which is A6-118's `starting_release_id`. Open-web discoveries made during the job are recorded separately, with their own tokens.
- Monitors use RM-F over a release-id window (D10).

**Evidence class:** E4 (F1, F6, F9), E2 (B1 D9–D12), E5
**Evidence:** A6-003 (the fast, strict and fresh modes), A6-092, A6-094, A6-118; B1 D9–D12; F1, F6, F9.
**Options considered:**
- (a) A6's three modes;
- (b) per-surface ad-hoc semantics;
- (c) the ten modes above, as named compositions.

**Why not the others:**
- (a) has no names for history, render, the job store or KE pinning, which the C0–C2 contracts need.
- (b) cannot be tested uniformly.

**Invariant:** each mode's guarantee is an acceptance test (§3, REQ-B3-07).
**Failure mode:** A client assumes Search is monotone across calls and treats an older result set as a regression. *Mitigation:* the token shows the release went backwards, and pinning (C2) gives monotone, reproducible reads.
**Implication for the spec:**
- H2 implements RM-F, RM-P, RM-L and RM-S.
- C6 implements RM-L.
- F5 implements RM-KF, RM-KP and RM-KA.
- I4 implements RM-J.
- K1 uses RM-P, RM-S and RM-KA.

**Outline delta:** EXTENDS A6-003 and B1 D9.

### D6 — Web-index publication: release manifests, per-document version agreement, value tiers, regions, rollback

**Decision.**

**The release manifest** (CT-B3-02, immutable and content-addressed). It is written once and never edited:

```
ReleaseManifest {
  release_id n, parent n-1, created_at,
  input_cut: doc-table version V_n,
  ke_cut: K_n,                                  // the KE version entity pages and entity links are built at (D9)
  tiers: { tier_id -> { views: { lexical | vector@model_gen | filter/metadata | features | doc->obs map | entity-links
                                 -> { segment ids, deletion-bitmap version } } } },
  components: { dedicated index id -> component version + its own input cut },   // view (d): publications, people, ...
  models: { query encoder per vector view, reranker, highlights model },         // the model/index compatibility unit (A6-069)
  readiness: [ per (tier, view) output-complete record at V_n ],                 // A6-067
  op_id, publisher_epoch
}
```

**The protocol** (G5 implements; every step is idempotent, and the crash outcome is given for each):

| Step | Action | Crash after this step leaves | Recovery |
|---|---|---|---|
| P1 cut | Choose a committed doc-table version `V_n`. The **document-complete set** Δₙ is the set of documents whose required-view artifacts for one observation are all committed by `V_n` and whose observation differs from `R_{n−1}`'s | nothing visible | restart the cut |
| P2 build | Per tier and per view: delta segments for Δₙ, plus deletion bitmaps over inherited segments (superseded versions, tier moves, suppressions known at build) | orphan segments | GC after a grace period (A6-053) |
| P3 readiness | Each view writes `{view, V_n, segment ids, doc count, checksum}`. This is output-complete for Δₙ, never "input consumed" (F8; A6-067) | orphan readiness records | GC |
| P4 manifest | Write `M_n` (put-if-absent, content-addressed) | an orphan manifest | GC |
| P5 publish | CAS `registry.current: n−1 → n`, carrying `op_id` and the publisher's fencing epoch. The registry rejects a stale epoch and **never moves backwards** (INV-12) | a published `n`, though the response may be lost | look up `op_id` in the registry history: present means success; **never re-publish** (A6-091) |
| P6 activate | In each region, replicas prefetch and verify segments, then flip their local pointer and report `{replica, n, t_act}` | a mix of `n−1` and `n` replicas | allowed: each request binds one release (INV-11). Replicas converge forward |
| P7 retire | After the hot binding window and pin retention, unreferenced segments are collected | — | GC respects in-flight bindings and pins (A6-053) |

**Rules.**
- **Per-document version agreement (INV-11).** Within a release, every view of a tier that contains `doc_key d` indexes the **same observation** of `d`.
  - A view is either *required* (lexical, filter/metadata, doc→obs map, deletion bitmaps) or *optional* (vector, features, entity links).
  - Optional views may lag. In that case they lack the document; they never hold an older version of it.
  - For an *updated* document whose optional view lags, that view **drops the old version** (deletion bitmap) until the new one is ready. This is a deliberate, bounded recall dip in that view, not a version split. A tier that cannot tolerate the dip declares the view required (OQ-B3-07).
  - A new version of `d` enters a release only once every required view has it. Until then the release keeps `d`'s previous version in **all** views.
  - So a GPU backlog delays a document's own freshness, and never splits it across versions. The alternative is the "half-published release" failure (FS-01).
- **Tier exclusivity (INV-17; HD-12).** In every release, each served `doc_key` is in exactly one value tier. A tier move is an add to the new tier plus a deletion-bitmap entry in the old one, **in the same manifest**. Manifests span all tiers of a region, so a move is atomic by construction.
- **Dedicated vertical indexes (view d)** are manifest **components**. Each component keeps its own input cut; the manifest fixes the combination. They are repeatable (one fixed vector per release) but not simultaneous. Fusion deduplicates across components by `doc_key` and entity id (H3).
- **Model and index compatibility.** A vector view names its query encoder. During an embedding migration (dual-write and backfill, 01_A7 F15), a release may carry both generations. The router uses only matched encoder/view pairs. A partial generation is never labelled complete (A6-069).
- **Cadence.** PROPOSED Δ = 60 s (N4). The fresh lane is simply a short Δ with small delta segments. Base and delta compaction is G5-internal (A6-089, contested), provided the manifest semantics above hold.
- **Regions (HD-10).** The home (write) region builds and publishes. Read regions replicate manifests and segments, then activate independently. Release ids are global; activation is per region. A read region's activation lag is part of its own L1i.
- **Home-region outage.** Read regions keep serving their last activated release. Staleness grows, the token discloses it, and an L1i alarm fires. Publication resumes from the recovered registry with a new fencing epoch (A6-130).

**Rollback** is a forward move.
- Publish `n+1` whose manifest re-points some or all components to an earlier release's segment sets, after compatibility checks.
- The new manifest carries **current** deletion bitmaps for suppressions, because a rollback cannot resurrect removed content (INV-4).
- `ke_cut` is copied with the rolled-back component unless the operator rolls back components individually.
- A rollback of a *column definition* (for example, a bad extractor) is a new desired generation pointing at the old definition, followed by a new release (A6-058).

**The atomicity table** (what is atomic, and what a reader may observe where atomicity stops):

| Boundary | Atomic? | What a reader may observe | What bounds it |
|---|---|---|---|
| tiers × views of the web stack, in one region and one release | **yes** (one manifest; per-document agreement) | — | INV-11, INV-17 |
| a document's ranking vs its inline Search contents | **yes**, unless a live fetch is triggered | live fetch: newer content than was ranked, disclosed (`observedAt`, B1 D9) | D7 |
| web release `R` vs content heads (`/contents`) | no | `/contents` may return a newer copy than `/search` shows for the same URL | L1c vs L1i; disclosed by `observedAt` |
| web release vs dedicated indexes | fixed combination, not simultaneous | a publication in its own index slightly older or newer than the web tiers | component cuts recorded in the manifest |
| web release vs KE | no; Search is release-aligned (`K_R`) | a Search entity payload older than `/contents` on the same entity id | L7; the token names both |
| replicas in a region | no | consecutive requests on different replicas: `n`, then `n−1` | activation lag (p99 ≤ 60 s, PROPOSED); the token |
| regions | no | an EU response older than a US one | per-region L1i; INV-10 (tenants are pinned) |
| removal (`E`) vs anything | no; always current, never pinned | a suppressed item disappears from a pinned replay | RM1; INV-4 |
| job store vs indexes | no | a job's stored output cites a release since superseded | the tokens in the job's step log (INV-5) |
| observation payload vs metadata | metadata and outbox commit together; the payload is written first | an orphan payload (invisible) | GC (A6-016) |

**Evidence class:** E4 (F1, F2, F6), E1 (01_A7 F15, F20, F22: value tiers, dual-write migration, EU replication), E5 (A6-067, A6-069, A6-089, A6-090, A6-091)
**Evidence:** F2 (an atomic swap of one pointer; writes are "never partially visible"), F6 (refresh vs release-cut trade-off); A6-090, accepted within a stack (contested only as a cross-stack release).
**Options considered:**
- (a) per-document immediate visibility (Vespa-like) with no release;
- (b) a periodic refresh per index (Elasticsearch-like) with no cross-index cut;
- (c) manifest releases per Δ with per-document agreement;
- (d) manifest releases with a release-wide common cut (all of Δ blocks on the slowest view).

**Why not the others:**
- (a) and (b) give no repeatable read set, so B1 D9's ranking stability and pinning are impossible, and they allow read skew across lexical and vector (F1, F6).
- (d) couples every document's freshness to the slowest derivation. One GPU backlog stalls the whole lane.

**Invariant:** INV-3, INV-11, INV-12, INV-17.
**Failure mode:** **A replica cannot load `n`** (corrupt segment). *Mitigation:* checksum verification at P6. The replica stays on `n−1` and alarms. A region-wide failure triggers a rollback release. A request never sees a partially loaded release.
**Implication for the spec:**
- G5 implements P1–P7 and the manifest (CT-B3-02).
- H2 binds per replica.
- K2 alarms on activation lag and on stuck publication.
- B2 sizes Δ, segment retention and replica prefetch bandwidth.

**Outline delta:** REFINES A6-090 (per stack, with per-document agreement and components); CONFIRMS HD-12 and HD-10.

### D7 — Observation commit, content heads and hydration

**Decision.**
- **Observation commit (P-OBS; C4, C6, E1; A6-016).**
  1. Write the payload content-addressed (put-if-absent by digest).
  2. Commit the observation metadata and an outbox record (`ObservationCommitted`, CT-B3-10) in **one** table commit.
  3. Only then acknowledge the work item.

  A crash between steps 1 and 2 leaves an orphan payload, collected later. A crash between 2 and 3 causes a redelivery, which is deduplicated by the observation's dedup key (D1).
- **Head advance (P-HEAD).**
  - The *representation head* advances by CAS on generation, and only for an admissible observation. A failed newer attempt never blocks an older success (A6-015).
  - The *content head* of a URL advances by rule W1 (D2) and is what `/contents` reads (RM-C).
  - A head only moves forward (INV-12).
- **Hydration rule** (refines B1 D10's `c` for Search):
  - **Search, cache-only:** each result's text, highlights and summary come from **the observation the bound release indexed** (`doc→obs` view). The reranker reads the same observation from the content store (REQ-A4-03). So what was ranked is what is shown, and highlights are computed on the text that was retrieved. That is B1 D9's "content stability within one release" (CF-B3-02).
  - **Search with `maxAgeHours`:** the age test uses that indexed observation's `t_fetch`. A live fetch replaces the content only. The ranking and the rerank inputs stay indexed (B1 D9).
  - **Contents (cached):** the content head at `C`.
  - **Contents (live), and Search live fetch:** the live observation.
- **Retention.** The payload of any observation referenced by a retained release, pin or cursor is retained. The one exception is a purge, which overrides retention (INV-4).
- **Live-fetch write-back (INV-1; B1 D10).** A live fetch commits an observation through P-OBS on the user-fetch representation. It is admissible to the shared content head only if public, not tenant-private (Q-33) and not suppressed. Under noindex, the live content goes back to the requesting user but is never admitted to a shared head (D11). It never changes the ranking of the request that triggered it.

**Evidence class:** E4 (F3 outbox), E2 (B1 D9, D10), E5 (A6-015, A6-016, A6-094)
**Options considered for Search hydration:**
- (a) the newest stored copy (B1 D10's literal `c`);
- (b) the release's indexed observation.

**Why not (a):** the shown text can lack the passage that made the result relevant, because rerank and highlight inputs diverge from the indexed text. Agents read the top k verbatim (thesis §2.1), so the evidence must match the ranking. (a) also contradicts B1 D9's content-stability claim, since heads advance inside a release.
**Invariant:** INV-1, INV-11 (one observation per result per request), INV-12.
**Failure mode:** **A purge deletes a payload that a pinned release still references.** *Mitigation:* the item is suppressed before the purge (RM1 precedes RM2), so it is never hydrated. A hydration miss on a non-suppressed observation is a K2 integrity alarm, and that result is omitted with `CONTENT_UNAVAILABLE` (B1 D15).
**Implication for the spec:** C6 handles live write-back. E1 handles content addressing and GC. H2 and H5 handle hydration by `obs_id`. B1 D10 row 3/9 for Search reads "the indexed observation".
**Outline delta:** REFINES B1 D10 (the meaning of `c` per surface).

### D8 — KE publication: commit timestamps, the safe read timestamp, live updates and snapshot promotion

**Decision.** F5 implements this; B3 fixes the semantics.

**1. Commit clock.** Every KE transaction (an assertion set from one extractor run, a vendor delivery, a resolution decision, a truth-recomputation output) commits at one timestamp `ts_c` from a **monotone commit-timestamp service**. The service is an oracle with batching; a hybrid-logical-clock variant is OQ-B3-05. N6 sizes it at ≈ 2×10⁵ timestamps/s, an order of magnitude under Percolator's single-machine oracle (F4).

**2. Atomic transactions.** A transaction that touches several partitions commits atomically at `ts_c`: its effects are visible in every backend at exactly `ts_c` or not at all. An ER merge therefore never shows the redirect without the moved claims (no torn merge). The mechanism is F3's and F5's: a Percolator-style two-phase commit with a primary record (F4), or a single owner per resolution cluster (A6-080). The requirement is the single visibility timestamp.

**3. Ordered live updates.** Each backend b (graph, claim store, vector, full-text, time-series, geo) consumes the KE commit log **in `ts` order per partition**.
- It applies idempotently: a key's update with `ts ≤ applied(key)` is skipped (INV-13).
- It publishes an **applied watermark** `w_b`: every commit with `ts ≤ w_b` has been applied.
- Idle partitions heartbeat, so `w_b` keeps advancing (F8: watermarks "too slow").

**4. The safe read timestamp.**
- For a set of backends B, `t_safe(B) = min_{b∈B} w_b`. A query plan reads at `t = t_safe(B_exact)` (RM-KF), where `B_exact` is the set of backends whose results the plan returns **without validation**.
- **Exact operators** read MVCC state at `t`. These are graph traversal, claim lookup, filters on the authoritative store, and a geo or time-series predicate the plan uses as an exact filter.
- **Candidate-recall operators** (ANN, full-text, geo used for candidate generation) read their latest index version and **do not hold `t_safe` back**. Every candidate is then **validated at `t`** against the authoritative store. Stale positives are removed, and new matches newer than the index are not found (A6-094).
- So **every returned fact is as of `t`**. A recall backend's lag bounds only the recall loss, and it is measured. Past a bound (PROPOSED: L6's p99), the planner either switches that operator to exact (it joins `B_exact`, and `t` gets older for that plan) or discloses the recall bound. An unvalidated read is never mixed in.

This is the E5 composition of F1 (one snapshot per reader), F4 (an oracle-ordered SI) and F8 (min watermarks). It meets the KE–Query phrases "consistent snapshot promotion, ordered application of live updates" and "queryable seconds after it's synthesized, without ever serving an inconsistent result" (CL-003; A5).

**5. Snapshot promotion (bulk bases).** Index rebuilds, compaction, a new embedding or an ER-policy re-run produce a new base `B_{k+1}` at a cut `ts = c`.
1. Build it.
2. Catch up by applying the log over `(c, now]`.
3. Validate, including eval gates (K1, F6).
4. Once it has caught up to `t_safe`, CAS the routing pointer to promotion `k → k+1`, with an op id and a fencing epoch (INV-12).

`B_k` is retained for pinned readers until its TTL. Bases are cut every 6–24 h and retained 7 days (PROPOSED). They are immutable and share files, so retention is cheap relative to the fine-grained MVCC window (N7).

**6. MVCC window.** Fine-grained versions are retained ≈ 1 h (PROPOSED, N7). Pins inside the window bind a timestamp. Longer-lived enumerations bind a base plus a timestamp within the window at bind time, and then read the base only.

**7. Rollback.**
- **Physical:** a promotion CAS forward to a retained base of the same logical state. It needs the old base to have kept consuming the log, or else a declared, bounded-stale rollback (A6-069).
- **Logical:** a bad resolution or truth policy is undone by **compensating commits**, which are new revisions. It is never undone by time travel, because downstream consumers (entity pages, Websets, change feeds) have already observed the revisions (INV-13).

**8. Read-time removal.** Exact operators drop claims whose source observation, host or vendor source is suppressed, and drop suppressed entities. Construction asynchronously withdraws support and recomputes truth (D11).

**Evidence class:** E4 (F1, F4, F8), E3 (CL-003; A5), E5 (A6-067, A6-069, A6-075, A6-080, A6-094)
**Options considered:**
- (a) per-backend "latest" with no common timestamp;
- (b) bulk snapshots only, promoted periodically;
- (c) one commit-timestamp order, per-backend watermarks, `t_safe` reads, candidate validation, and periodic base promotion;
- (d) a per-partition sequence with vector-clock cuts.

**Why not the others:**
- (a) serves inconsistent multi-backend results (read skew, F1), which the posting explicitly forbids.
- (b) misses "seconds after it's synthesized".
- (d) makes every cross-partition transaction, such as a merge, a distributed-snapshot problem for readers, and needs vectors in every cursor.

**Invariant:** INV-3, INV-11 (one KE timestamp per query), INV-13, INV-12.
**Failure mode:** **One backend's watermark stalls**, for example the geo index during a rebuild. *Mitigation:* `t_safe` is computed per plan over `B_exact`:
- plans that do not read geo exactly are unaffected;
- plans using geo only for candidates lose recall for new places but keep fresh, validated facts;
- plans using geo as an exact filter read at a consistent but older `t`.

A stall alarm fires at the L6 p99. No plan is ever inconsistent.
**Implication for the spec:**
- F5 implements steps 1–8 and the promotion record (CT-B3-03).
- F3 owns step 2's mechanism for merges.
- F1 owns MVCC storage.
- B2 sizes the oracle, the MVCC window and base retention.

**Outline delta:** EXTENDS REQ-A7-06 and A6-090 (the KE instance).

### D9 — View shapes and the cross-stack feed contracts (HD-1)

**Decision.** Four feed contracts cross a stack boundary. Each is at-least-once, carries pointers and keys (never blobs; A6-008), is ordered per key, versioned, and backfillable from an admissible cut (A6-067).

**FC-1 docs → KE (CT-B3-04).**
- **Producer and consumer:** the docs pipeline on the shared substrate, consumed by KE construction (F2).
- **Content:** a change feed over the **processed-document table**: every accepted, parsed observation, *before* corpus selection, since the KE reads all crawled documents (CL-002) and not just the served set.
- **Record:** `{doc_key, obs_id, generation, t_fetch, t_pub, digest, artifact keys (text, metadata, language, class labels, mentions), table version, op: upsert | withdraw}`.
- **Order:** per `doc_key` by generation. A consumer applies a doc version only if its generation is greater than the last one applied (INV-13).
- **Removals** arrive **in band** as `withdraw` records with the suppression basis. The deny set (D11) is still the authority at read time.
- **Backfill:** a new derived column (for example a new extractor) re-emits per document from a table snapshot `V` plus the feed from `V`, with the cut coming from the same commit protocol (A6-067). The KE replaces assertion sets within the extractor's declared scope (A6-086).
- **Retention:** 7 days (PROPOSED; N2 ≈ 7 TB). Past it, `RESYNC_REQUIRED`: rebuild from a snapshot that already excludes removals (F5).
- **Vendor deliveries and live feeds** enter the KE from the observation layer directly (REQ-A7-01). Truncated vendor snapshots never imply deletes (A6-061).

**FC-2 entity pages → web index, view (a) (CT-B3-05; refines CT-A6-2 and CT-A6-4).**
- **Producer and consumer:** KE construction, consumed by the web stack's entity-page renderer, which feeds the document table.
- **Record:** `EntityRevisionCommitted{entity_id, type, schema_version, rev, ke_commit_ts, status: live | merged_into(survivor) | split(new ids) | suppressed | deleted, changed_fields, render_inputs_ref}`.
- **Order:** per entity by `rev`. The page's observation is synthetic: `obs_id = (entity_id, rev, render_version)` with source class `ke`. Its head advances by CAS on `rev`, and a late lower `rev` is stored but never visible (INV-13).
- **Merge:** the losing id's page leaves the index (deletion bitmap). `/contents` on the losing id resolves to the survivor (B1 D13).
- **Split:** new ids mint new pages.
- **Release alignment:** the release records `ke_cut = K_n`, the highest KE timestamp such that every revision with `ke_commit_ts ≤ K_n` is output-complete in the document table at `V_n`. The entity-link table, a KE output keyed by `doc_key`, is published as a release view at the same `K_n` (D4).
- **Backfill:** a template change creates a new `render_version`, and the pages are re-rendered as a column backfill.
- **Lane:** L7.

**FC-3 live stores → serving router, view (b) (CT-B3-06 part).**
- **Producer and consumer:** a live store such as the flight graph (Q-22: live stores produce view b), consumed by the serving router.
- **Inputs and order:** feed events apply in per-key `seq` order (INV-13). The store publishes an applied version and a watermark (L3).
- **Render:** a render reads one store version and records `{store_version, template_version, t_render}`. Identical `(key, date, store_version, template_version)` gives an identical page.
- **URLs:** the undated URL resolves to the instance for the **entity-local date** at `t_render`, and the response's `url` is the dated URL. That keeps re-fetches deterministic (resolves OQ-B1-05, adopting B1's recommendation; CF-010).
- **Index:** nothing is indexed, apart from optional discovery stubs.

**FC-4 KE → serving for views (c) and (d), and read-time joins.**
- **View (c), ephemeral listings:** render from the KE geo backend at `K_R` when shown inside Search results, or at `K_now` on `/contents` of the listing URL, with members filtered by the current `E`. A listing URL is deterministic in its member ids. Its content can change with `K` (B1 §4.10).
- **View (d), dedicated indexes:** published as release components (D6).
- **Entity links on web documents:** read from the release's entity-link view at `K_R` (Search) or from the KE at `K_now` (Contents) (D4).

**View-shape declaration (extends CT-B1-14).** Every vertical declares `{view shape, freshness lane, read mode, version source (R | K_R | K_now | store version), re-fetch determinism, removal check point}` in addition to B1's capability matrix.

**Agentic write-back (HD-8, C3; I3, F4).** Verified job claims enter the observation layer as source class `agent_job`, with idempotency key `(job_id, step, claim hash)`, a lower trust class, and the FC-1/KE path from there. Nothing bypasses the publication protocols.

**Evidence class:** E1/E2 (CL-002, CL-009…CL-011; B1 §4.10, D13; live-API citations omitted, Q-51; ADR-081), E4 (F3, F5), E5 (A6-008, A6-061, A6-067, A6-086, CT-A6-2, CT-A6-4)
**Options considered:**
- (a) the KE reads the web stack's tables directly (shared-table coupling);
- (b) a global release across both stacks (A6-090 as originally harvested);
- (c) versioned feed contracts plus release-aligned joins.

**Why not the others:**
- (a) couples schemas and release cadences, and breaks the separate-lakehouse variant that HD-1 keeps buildable (CF-001).
- (b) is a global cut (D4, "Why not").

**Invariant:** INV-13 (per-key order on every feed), INV-16 (idempotent consumers), INV-4 (in-band withdrawals, plus a read-time deny set).
**Failure mode:** **The KE consumer is down past the FC-1 retention.** *Mitigation:* an explicit `RESYNC_REQUIRED` and a snapshot-based rebuild. A silent resume would miss withdrawals (F5).
**Implication for the spec:**
- E4 owns FC-1 transport.
- F2 owns the FC-1 consumer.
- F5 owns FC-2 and FC-4 production.
- G5 records `ke_cut`.
- H5 does the joins.
- X2 reconciles the contracts.

**Outline delta:** CONFIRMS HD-1 (feed contracts); RESOLVES CF-A6-2 and OQ-B1-05.

### D10 — Stable pagination and continuation

**Decision.** Six continuation contracts. All of them are opaque, integrity-protected and parameter-bound, and **none carries authority** (F7; INV-14).

| Contract | Token encodes | Guarantee within validity | Validity | Past validity |
|---|---|---|---|---|
| **KE enumeration cursor** (internal, CT-B3-08, refines CT-B1-31; consumers: Websets, Agent list-building, Agent Monitors entities) | `{plan fingerprint, pinned K (ts, or base + ts), last sort key + entity_id tiebreak, filter hash, tenant scope, region, issued_at, expires_at, fmt}` | Pages read **one** KE version. No item is returned twice. Order is by `(sort key, entity_id)`. **For exact plans**, no item that satisfied the query at `K` and has not been suppressed since is skipped. For plans with candidate-recall operators, completeness is bounded by recall, and the bound is disclosed (D8) | idle TTL 15 min and a hard cap ≤ MVCC window (≈ 1 h) for timestamp pins; ≤ base retention (7 days) for base pins (PROPOSED) | `CURSOR_VERSION_EXPIRED`. **Never a silent re-bind** (INV-8). An explicit `continueAtLatest` MAY re-issue a cursor at the current version after the last sort key, flagged in the response (no-duplicates is then promised per entity id only) |
| **Public list cursors** (B1 D11, CT-B1-20) | B1's encoding | B1 D11's keyset stability (no duplicates, no skipped survivors; ascending lists are tailable) | while the parent exists; per-resource retention | `400 INVALID_CURSOR` (B1, exact) |
| **Agent event replay** (B1 D12) | `Last-Event-ID` = `(jobId, seq)` | gap-free `seq` order | retention of the run's events | exact B1 behaviour |
| **Change feeds** (KE change feed; Agent Monitors `/changes`, C2; FC-1/FC-2 consumers) | `{partition, commit ts or LSN, fmt}` | at-least-once and ordered per key, with monotone `version` per item. Consumers deduplicate on `(key, version)` (INV-16). Tombstones are delivered | tombstone retention ≥ feed retention (F5) | `RESYNC_REQUIRED` with a snapshot handle. **Never a silent resume** that might skip tombstones |
| **Monitor window** (B1 §4.7; Search and Websets monitors) | the last release id **committed** by a completed run, `r_prev` | A run retrieves only documents whose `first_visible_release ∈ (r_prev, r_now]`, where `r_now` is the release bound at run start. Its completion commits `r_now` and the outbox webhooks together. So **no gap and no double window**; the seen-set handles re-delivery of material updates (B1 §4.7) | the monitor's life | — |
| **Search beyond 100 results** (C2, B1) | none | a single response at one read set. **No cursor** (B1 D11, exact: Search has no pagination) | — | — |

**Rules.**
- **Removal on every page.** Each page re-checks the current `E`. An item suppressed mid-traversal is absent from later pages. Keyset positions do not shift, because they are sort keys, not offsets, so nothing is skipped.
- **Monitor cancellation.** A cancelled or superseded Monitor run (B1: a new scheduled run cancels its predecessor) commits no window, so the next run covers `(r_prev_committed, r_now]` and leaves no gap.
- **Cost control.** Open KE cursors are admission-controlled per tenant (J1). The KE GC horizon is `min(oldest live cursor's K, now − MVCC window)`. Elasticsearch's PIT note gives the E4 shape of that cost: "Keeping older segments alive …" (F6).

**Evidence class:** E4 (F5, F6, F7), E2 (B1 D11, D12, §4.7, §4.15), E3 (CL-003), E5
**Options considered for KE enumerations:**
- (a) offset pagination;
- (b) a live keyset with no version pin;
- (c) a version-pinned keyset (PIT-like);
- (d) materialising the full result list at the first page.

**Why not the others:**
- (a) duplicates and skips under updates.
- (b) mixes versions across pages, which CL-003's "stable pagination across versions" rules out.
- (d) costs O(result size) per query even if the client reads one page, and still needs a version for hydration.

**Invariant:** INV-14, INV-4, INV-8.
**Failure mode:** **A snapshot is promoted mid-pagination**. *Mitigation:* the cursor keeps reading its pinned base until its TTL, then fails explicitly. It never mixes.
**Implication for the spec:**
- F5 implements the KE cursor.
- I3 and I4 consume it (Websets), and handle `CURSOR_VERSION_EXPIRED` by checkpoint and re-pin with deduplication on entity id.
- I3 and B1 §4.7 implement the Monitor window.
- E4 implements change-feed cursors.

**Outline delta:** EXTENDS B1 D11.

### D11 — Removal and suppression (INV-4)

**Decision.**

**1. The suppression record** (CT-B3-07, append-only, idempotent on `(scope, basis, request id)`):

```
Suppression {
  id, epoch e,
  scope: url | url_prefix | host | content_digest | entity | source (vendor/feed) | claim,
  scope_key: hashed (H128 of the canonical scope string; the clear text is kept only under legal hold),
  basis: noindex | owner_request | legal_takedown | erasure (RTBF) | policy (safety/spam/moderation)
         | vendor_withdrawal | tenant_delete (C3),
  reach: derived from basis (table below), region_scope: global | <region>,
  t_rm_accept, state: active | lifted, lifted_by?
}
```

**2. Reach by basis.** "S" means the item is suppressed at read time. "P" means it is purged within RM2.

| Basis | Index and Search | `/contents` cached | Snapshot and pins | KE claims and entities | Entity pages | Live fetch (user fetch) | Caches | Quoted content in stored job outputs | Physical purge |
|---|---|---|---|---|---|---|---|---|---|
| noindex (the observation carries it) | S | S | S | support withdrawn | re-render | **allowed**: the user-initiated fetch returns the live page, but it is **not** admitted to a shared head or cache (fidelity with ExaUser, F10) | S | S (read-time redaction, OQ) | not required. History keeps the observation, suppressed (Cosmos-style "even if we filter it out", 01_A7 F20) |
| owner_request, legal_takedown, erasure | S | S | S | S + withdrawn | S | **blocked**: `SOURCE_NOT_AVAILABLE` (B1 tag) | S | S (redaction, OQ) | **P** (payload, derived artifacts, history, backups by expiry or restore filter; A6-129) |
| policy (safety/spam) | S | S | S | withdrawn | re-render | blocked or allowed per policy class | S | S | per policy class |
| vendor_withdrawal | n/a | n/a | S (vendor records) | support withdrawn, not the entity (A6-060) | re-render | n/a | S | — | per contract |
| entity (an erasure about a person) | the entity page is S | entity id: `ENTITY_NOT_FOUND`-equivalent (an existence oracle is avoided) | S | the entity is S and its id stays reserved, never reused (INV-9) | S | n/a | S | items whose entity is suppressed are S (OQ) | **P** |
| tenant_delete (C3) | the tenant scope only | tenant scope | tenant scope | tenant scope | — | — | tenant scope | the tenant's own outputs | **P** |

**robots.txt changes (fidelity: exact, F10).** A Disallow stops background crawling within ≤ 24 h of the robots.txt change on active hosts (RFC 9309 caching). It **does not** remove already indexed pages, because "robots.txt controls crawling, not indexing". Those pages age out under corpus-selection policy (D3) or through an owner request. A robots.txt that returns 5xx is a complete disallow for crawling (RFC 9309). Whether to suppress proactively instead is a `q_candidate`.

**3. Enforcement.** The **deny set** is the active suppressions at the newest epoch. It is replicated to every enforcement point:
- serving replicas, at candidate filtering **before** the top-k cut and again at hydration;
- the result cache, at read time (B1 D9);
- the content-head service and the Snapshot resolver;
- the KE query engine (claim provenance and entity checks);
- the live-fetch gateway;
- the webhook dispatcher and the Monitor composer;
- job-output readers.

Enforcement is **at read time, against the current epoch, on every path, whatever version the read is bound to**. The deny set is never part of a read set's pinnable part (D4).

**4. Fail closed.**
- A replica whose acknowledged epoch is older than `D_max` (PROPOSED 10 min) behind the newest published epoch **stops serving** and drains. INV-4 outranks availability.
- A region whose replicas cannot all reach `D_max` sheds load rather than serve possibly-removed content.
- Restores and replays load the newest deny set **before** serving or emitting (A6-129).

**5. Index hygiene** (an optimisation, not the authority):
- the next release adds deletion bitmaps for newly suppressed `doc_key`s (D6 P2);
- caches drop affected entries;
- candidate generation over-fetches (k + δ) so suppressed candidates are back-filled.

Pinned replays still pass through read-time enforcement.

**6. Tombstones and visibility (A6-060, A6-088).**
- Suppressions, withdrawals and purge tombstones are **never compacted away** within the replay horizon.
- Legal and erasure suppressions are permanent, kept as hashed keys.
- A late artifact for a suppressed key (for example an embedding computed after the removal) may be stored but is never visible.
- The visibility check runs at release build **and** at read.

**7. Lifting.** A noindex suppression lifts when a *newer* observation lacks noindex, and only newer observations become servable. Legal suppressions lift only by an explicit administrative reversal (a new epoch).

**8. Clocks.**
- RM1 (suppression) p99 ≤ 15 min from `t_rm_accept`. For noindex, the clock starts at the `t_accept` of the observation that carries the directive. The suppression record is inserted as soon as the directive is detected (the `X-Robots-Tag` header at acceptance; a meta tag at the first parse). That is a fast path that does not wait for L1i.
- RM2 (purge) ≤ 30 days, and verified.

Both are PROPOSED; K3 and legal ratify them. Exa states no clock (F10). Whether to publish ours is a `q_candidate`.

**9. Purging versioned tables.**
1. Write a logical delete (a deletion vector or position delete).
2. **Expire every snapshot that still references the rows.** Our Snapshot and pin reads never rely on format time travel without the deny filter (F2).
3. Vacuum or compact, then verify that the bytes are gone.

Backups either expire within RM2 or are filtered on restore.

**10. Disclosure.** Suppression is **not disclosed per item** in responses: no notice, no count. Disclosure could itself leak an erasure. This is the one deliberate exception to INV-8's fail-loud rule. Internal audit and eval diffs record it.

**Evidence class:** E2 (F10: Exa's noindex and ExaUser), E4 (F2, F5, F10), E5 (A6-053, A6-060, A6-088, A6-129), E2 (B1 D9, §4.9; REQ-A4-04)
**Options considered:**
- (a) rebuild-driven removal: suppress by removing from the next index build only;
- (b) a read-time deny set as the authority, with index hygiene and asynchronous purge;
- (c) a per-release deny snapshot that is pinnable with the release.

**Why not the others:**
- (a) misses pins, Snapshot, caches and cursors, and ties RM1 to L1i.
- (c) lets a pinned replay resurrect removed content, which violates INV-4 by construction.

N8 shows (b) is cheap.
**Invariant:** INV-4 (refined, §4).
**Failure mode:** **The deny set fails to replicate to one region**, a partition. *Mitigation:* that region's replicas cross `D_max` and fail closed (availability is lost, removal holds). K2 pages. The tenants of that region are refused, not failed over (INV-10).
**Implication for the spec:**
- K3 owns the removal service, bases and clocks.
- E5 owns purges and verification.
- G5 adds release hygiene.
- H2 enforces at filter and hydration.
- F4 and F5 withdraw support and filter claims.
- I3 and I4 apply job-output redaction.
- K2 monitors epoch lag.

**Outline delta:** REFINES INV-4 (bases, reach, enforcement points, fail-closed, clocks); CONFIRMS REQ-A4-04 and REQ-B1-15/50.

### D12 — Effects, idempotency, replay and fencing

**Decision.**

**1. Delivery.** Every inter-plane queue and feed is **at-least-once and may reorder** (F3; 01_A7 F15). Exactly-once is defined on **effects** (F3, Flink's definition) and achieved by the rules below.

**2. Effect keys** (INV-16). Every effect has a stable key, and its consumer is idempotent on it (F3).

| Effect | Key | Where deduplicated |
|---|---|---|
| observation acceptance | the observation dedup key (D1) | observation-layer unique constraint |
| derived artifact | `artifact_key` | put-if-absent (first committed output wins; A6-057). Nondeterministic outputs are persisted and reused on replay (A6-059) |
| table commit | `op_id` recorded in the commit (Delta's `txn` pattern, F2) | check committed history before retrying (A6-052) |
| release, promotion, epoch publication | `op_id` + fencing epoch | registry history (A6-091) |
| KE apply | `(key, ts)` | the backend skips `ts ≤ applied` |
| entity-page update | `(entity_id, rev, render_version)` | head CAS on `rev` |
| job creation | `Idempotency-Key` (B1 D8) | the job store, in the same transaction that creates the job |
| job step | `(job_id, step_id, attempt-independent key)` | the step log |
| paid call (LLM, render, fetch for a job) | the reservation id | the budget ledger: reserve, then settle; uncertain attempts are held (A6-121; INV-6) |
| metering event | `(requestId \| jobId, unit, sub-key)` | the billing boundary (CT-B1-17) |
| webhook / Monitor delivery | the event id (B1 D12); the seen-set key `(monitor, doc_key, change signature)` | the receiver; the seen-set |
| suppression | `(scope, basis, request id)` | the removal service |

**3. Outbox.** A state change and the event announcing it commit atomically: `ObservationCommitted`, `EntityRevisionCommitted`, `ReleasePublished`, job events and webhook enqueue (F3; A6-016, A6-052). The relay may duplicate. Consumers deduplicate.

**4. Commit gap.**
1. Write immutable candidates.
2. Durably select the output and record publication intent (the outbox).
3. Only then acknowledge the input.

A lost commit response is resolved by looking up the `op_id` (A6-052).

**5. Fencing rules** (INV-12; F11). A superseded token can **store** but never **activate, advance or publish**.

| Pointer or effect | Token | Rule |
|---|---|---|
| representation head | acquisition generation `g` (reserved before dispatch) | CAS only if admissible and `g` > the head's (A6-015) |
| network egress (fetch) | owner epoch + single-use permit | the gateway rejects a stale epoch per HTTP request (A6-022) |
| column activation | desired generation (non-reused) + definition digest + input revision, checked together | conditional activation; a late result from an old generation is retained but inactive (A6-058; REQ-A6-02) |
| release registry, KE promotion, deny epoch | the publisher's lease epoch + `op_id` | CAS from the expected predecessor; forward only |
| KE partition writes | partition lease epoch | backends reject a stale epoch |
| ER decisions | a conditional transaction on the membership revisions read | prevents write skew (F1; A6-080) |
| job steps | job lease generation + job state version | step commit is conditional; cancellation is logged before it is acknowledged (B1 D12) |
| Monitor window | `r_prev` (expected) | CAS on completion |

**6. Replay.**
- Any derived table can be rebuilt by replaying observations up to a cut through the active definitions.
- Deterministic transforms reproduce their outputs, and nondeterministic ones reuse their persisted outputs.
- **Replays always apply the current deny set**, so there is no resurrection (A6-129).
- Late, earlier-dated corrections are new versions (A6-062).
- **Readiness for publication is output-complete at an admissible cut**: complete transactions plus dependency closure, from the same commit protocol (A6-067). It is never an event-time watermark (F8).

**7. Schedule independence (REQ-A6-13).** Under any legal delivery schedule (duplicates, reordering, delays, missing partitions until they recover, worker failures), the final logical state is identical. That is the KE–DI posting's "converges to the same state however runs interleave, fail or replay" (CL-053).

**Evidence class:** E4 (F2, F3, F4, F8, F11), E2 (B1 D8, D12), E3 (CL-053), E5 (A6-015…A6-071, A6-091, A6-121)
**Options considered:**
- (a) exactly-once delivery through end-to-end transactions (Kafka transactions everywhere);
- (b) at-least-once delivery with idempotent effects, outbox and fencing.

**Why not (a):** F3 says exactly-once to "other destination systems … requires cooperation with such systems". Our sinks (object storage, table formats, serving replicas, webhooks, billing) do not share one transaction coordinator. A global one would be the global transaction T8 rejects.
**Invariant:** INV-2, INV-12, INV-16, INV-6.
**Failure mode:** **A zombie embedding worker** (lease expired, then resumed after a GC pause) commits an old-generation column fragment after a migration. *Mitigation:* the activation fence keeps it inactive, and the release builder uses only active generations (REQ-A6-02).
**Implication for the spec:**
- E2 owns the derivation commit and activation.
- E4 owns transport and outbox.
- C4 owns acquisition fences and egress.
- G5 and F5 own publication fences.
- I4 owns job steps and budgets.
- J1 owns metering.
- X4 owns the schedule-independence harness.

**Outline delta:** CONFIRMS INV-2 (refined) and A6's fencing set; EXTENDS them to every external effect.

### D13 — Historical and bitemporal reads

**Decision.** There are three distinct "as of last Tuesday" questions (A6-032), and they are answered differently:
- **(i) The page as it was:** Snapshot (RM-S, C2). It uses the version index `(url_key, t_fetch) → obs_id` (CT-017) and returns the newest unsuppressed observation with `t_fetch ≤ t`. The ranking is current (exact; CL-029).
- **(ii) The response actually returned then:** **not retained for Search or Contents**, consistent with ZDR and Exa's no-raw-query stance (04_A4 F14). Agent and Websets outputs are retained as job records (B1 D12) and carry their read tokens. A per-tenant, opt-in eval log is a K1 option (C2).
- **(iii) A deterministic re-run:** release pinning (RM-P, C2) within retention. The reproduction is exact except for removals and D4's geo-listing exception.

**KE as-of (RM-KA, C2):**
- A query names `T_tx` (transaction time: what we knew) and `T_v` (valid time: about when).
- Resolution membership and revisions are taken as of `T_tx`, never today's mapping (A6-075).
- Valid time is never inferred from crawl time.
- It serves Agent Monitors backtests (B1 §4.15) and K1's frozen-cut evaluations (A6-128).
- **Removal dominates as-of reads**: knowledge as of last Tuesday excludes claims whose sources were removed today. That deliberately breaks perfect reproducibility (INV-4 over R3).

**Retention:**
- The crawl history is retained per E1 policy (Cosmos-style; 01_A7 F20).
- KE history is retained as promoted bases (7 days) plus a compacted revision log for as-of reads (F1 sizes the horizon).
- Pins have the D4 retention classes.

**Evidence class:** E2 (B1 §4.9, §4.15; CL-029, CL-040), E4 (F9), E5 (A6-032, A6-075, A6-128)
**Options considered:**
- (a) Snapshot freezes ranking too, through an automatic pin;
- (b) Snapshot bounds content only, with pinning as a separate feature.

**Why not (a):** it diverges from Exa's exact contract (CL-029), and it needs release retention reaching back to the snapshot date, which is impossible for "two decades" (CL-040).
**Invariant:** INV-4, INV-7 (`snapshotAsOf` is the observation clock; KE as-of names both of its clocks).
**Failure mode:** **An eval replay differs from the baseline.** *Mitigation:* the diff is classified as removal, model set or content. Only unexplained diffs fail the gate (K1).
**Implication for the spec:** E1 owns the version index. K1 owns the replay classes. F1 and F5 own bitemporal storage and queries.
**Outline delta:** CONFIRMS REQ-A4-04 and Q-32; EXTENDS A6-032.

### D14 — Regions and replicas (HD-10)

**Decision.**
- **One write region.** It owns acquisition, the observation layer, the table substrate, KE construction, the release registry, the KE commit oracle, the removal service and the job store's primary for home tenants.
- **Read regions replicate** releases (manifests and segments), the KE (log shipping with per-region watermarks, so `t_safe` is per region), content heads and history needed for hydration and Snapshot, and the deny set (global, plus region-scoped records).
- **Jobs.** A tenant's region also hosts its job store and runtime (INV-10). The job store gives read-your-writes within the region (RM-J).
- **Consistency across regions:** there is none promised beyond each region's own guarantees. A tenant sees one region only (INV-10).
- **Region-scoped tokens.** Read-set tokens, pins and cursors are region-scoped. Using them elsewhere is refused (INV-10).
- **Region-local egress.** Live fetch egresses region-locally (04_A4 F18) and writes observations back to the home region through the observation feed. The write-back is asynchronous and does not affect the request.
- **Failover:**
  - a read region that loses the home region keeps serving its last activated release and KE watermark. Staleness is disclosed by the token, lane alarms fire, and the deny-epoch freshness rule still applies, so it may fail closed (D11);
  - home-region recovery uses a fenced new owner and a recovery position before mutations resume, then re-applies current suppressions before any serving (A6-130).

**Evidence class:** E1 (04_A4 F18; CL-013, CL-041), E5 (A6-130)
**Options considered:** (a) multi-master; (b) a single write region with replicated read regions (HD-10).
**Why not (a):** HD-10 already rejected it. It would need cross-region conflict resolution for heads, releases and KE commits, which would mean a global clock.
**Invariant:** INV-10, INV-4 (fail-closed per region), INV-12 (one fenced owner).
**Failure mode:** **Split brain after a failover**, with two publishers. *Mitigation:* registry fencing epochs. The stale publisher's CAS fails (INV-12).
**Implication for the spec:** K2 owns RPO, RTO and drills. G5 and F5 own regional activation and watermarks. J2 owns tenancy pinning.
**Outline delta:** CONFIRMS HD-10 and INV-10.

## 3. Read-mode × surface guarantee matrix

**Column key** (every cell is an acceptance target; REQ-B3-07):

| Column | Meaning |
|---|---|
| Rank | Same normalised inputs on the same read set give the same ordered ids (non-generative tiers; B1 D9) |
| Content | Which observation or revision is returned |
| Fresh | The lanes that bound it (D3) |
| Removal | Enforced at read time against the current `E`, on every row (INV-4). The cell says *where* it is enforced |
| Repro | Reproducible on request |
| Cont. | Continuation semantics |
| Loss | Behaviour when the bound version is unavailable |

| Surface (tier) | Mode | Binds | Rank | Content | Fresh | Removal | Repro | Cont. | Loss |
|---|---|---|---|---|---|---|---|---|---|
| Search `lite` | RM-F | R, K_R, E | stable in R | R's indexed observation | L1i, L2, L3, L7 | candidate filter + hydration | pin (C2) | none | n/a (replica-local R is always loaded) |
| Search `auto`, `deep-lite`, `deep` (no `maxAgeHours`) | RM-F (+ generative stages) | R, K_R, E | `auto`: stable in R. The deep loops and synthesis have **no guarantee** (B1 D9) | R's indexed observation; synthesis cites only hydrated results | as `lite` | filter + hydration + citations | `auto` with a pin; deep: no | none | — |
| Search + `maxAgeHours` | RM-F ranking + RM-L content | R, K_R, E, live observation | stable in R (live fetch never re-ranks) | live observation, or R's per B1 D10 rows 4–8b | + L4 | filter + live-fetch gateway (legal basis blocks) | ranking with a pin; content no | none | per-URL omission + notice (B1 D10) |
| Search + `snapshotAsOf` (C2) | RM-F candidates + RM-S content | R, E, t | stable in R | newest unsuppressed observation with `t_fetch ≤ t` | none (history) | filter + Snapshot resolver | ranking only with a pin | none | candidate dropped + `SNAPSHOT_FILTERED` |
| Search + `<P>-Release` pin (C2) | RM-P | token's R, K, C; current E | identical modulo removals (deterministic back-fill; geo listings per D4) | R's indexed observation | frozen | filter + hydration | **yes** (modulo E) | none | `409 RELEASE_NOT_RETAINED`; never "latest" |
| Contents, cached (omitted, `-1`, or `N` with a fresh copy) | RM-C | C, K_now, E | n/a | the content head at C (rule W1) | L1c, L2 | head read | with a pin (C) | none | `CONTENT_NOT_CACHED` (`-1`) or live (omitted) |
| Contents, live (`0`, a stale `N`, a cache miss) | RM-L | live observation, E | n/a | fetched ≤ 60 s ago (`0`, never stale) or new | L4 | live-fetch gateway: legal and policy bases block; noindex returns the live page to the requester only | no | none | per-URL error tag (B1 D10) |
| Contents, entity id (view a) | RM-KF render | K_now, E | n/a | one entity revision at K_now; a merged id goes to the survivor | L6 | entity and claim-source checks | with a KE pin | none | `ENTITY_NOT_FOUND` for an id that never existed |
| Contents, render-on-request URL (view b) | RM-R | store version, E | n/a | one store version; the dated URL is returned | L3 | entity/source check | no | none | per-URL error |
| Contents, listing URL (view c) | RM-R over the KE | K_now, E | n/a | listed members at K_now, suppressed members dropped | L2, L6 | member filter | ids are deterministic; content is not | none | — |
| Answer | RM-F + generative | R, K_R, E | none (generative) | citations ⊆ hydrated results | as Search `auto` | as Search + on citations | no | SSE: at most one reset (B1) | — |
| Agent run (each tool call) | composed per call | per call; tokens logged per step | none | per call | L1–L4, L6 | per call + stored-output redaction (OQ-B3-01) | no; lineage yes | events: `seq` replay (exact) | — |
| Websets search / enrich | RM-KP over a base + RM-F for open-web discovery | pinned base K, per-call R; E | none | items deduplicated by entity identity | L1–L4, L6 | at item emission and on every item read | no | items tailable, oldest first (B1 D11) | `CURSOR_VERSION_EXPIRED` → checkpoint and re-pin (D10) |
| Webset items / events lists | RM-J | job store | n/a | stored items | — | on read: redaction of suppressed source content (OQ-B3-01) | — | B1 D11 keyset | `INVALID_CURSOR` |
| Search Monitor run | RM-F over the window `(r_prev, r_now]` | r_now, K_R, E | none (judge and compose) | documents first visible in the window | L5 + L1i | before delivery (composer + dispatcher) | no | window cursor (D10) | — |
| Websets monitor run | as Websets search + window | — | — | appends items | L5 + L1i, L6 | as Websets | no | items tailable | — |
| Agent Monitors `/entities`, `/changes` (C2) | RM-KF; change-feed cursor | K_now; (partition, ts) | n/a | cells with citations at K | L6 | claim and entity checks; tombstones in the feed | no | change-feed cursor (D10) | `RESYNC_REQUIRED` |
| Agent Monitors backtest (C2) | RM-KA | T_tx, T_v, E | n/a | knowledge as of T_tx | none | current E dominates | yes, modulo E | — | — |
| KE query engine, entity and fact queries (internal) | RM-KF | t_safe(B_exact) | plan-deterministic at t | facts as of t (candidates validated) | L6 | exact-operator filter | at a pinned t | — | — |
| KE enumeration (internal; CT-B3-08) | RM-KP | pinned K | stable order `(sort key, entity_id)` | as of K | — | on every page | yes, within TTL | KE cursor (D10) | `CURSOR_VERSION_EXPIRED` |
| Job create, get, cancel (all job surfaces) | RM-J | job store | n/a | read-your-writes per tenant and region | — | — | — | B1 D11 | — |
| Eval replays (K1) | RM-P + RM-S + RM-KA | pinned set, t, T_tx | yes, modulo E | as bound | — | current E, with the diff classified (D13) | yes | — | gate fails only on unexplained diffs |

## 4. The invariant table (the full refined set)

**Status of each invariant:**
- **INV-1…INV-10:** refined.
- **INV-11…INV-17:** new.
- **INV-18:** B1's INV-B1-a, carried for completeness.

Every row names its mechanism, what a violation looks like, and its test.

| id | Invariant (precise statement) | Scope | Mechanism(s) | Violation looks like | Test (acceptance) |
|---|---|---|---|---|---|
| **INV-1** Immutable observations | A committed observation's `obs_id`, metadata (source class, `url_key`, representation profile, generation or source sequence, `t_fetch`/`t_deliver`/`t_event`, `t_accept`, digest, policy versions) and payload reference never change. The **only** permitted change is a purge (INV-4), which deletes the payload and sensitive metadata and leaves a purge tombstone `{obs_id, hashed scope key, basis, t_purged}` | acquisition, observation layer, history | content-addressed put-if-absent payloads; metadata and outbox in one commit; append-only history; purges as separate tombstones (D1, D7) | the bytes under one `obs_id` change; a recrawl overwrites history; two Snapshot reads at the same `t` return different bytes with no intervening removal | a digest re-verification sweep (sampled `obs_id`s; recompute SHA-256); no mutation API (static check); duplicate-acquisition replay yields the same observation set |
| **INV-2** Versioned, idempotent derivation | Every derived artifact has key `H(definition digest, ordered input ids)`, and at most one output per key is ever selected. Replays and duplicate executions reuse it. Each derived table's logical content is a function of (inputs ≤ cut, active definitions) only, the same under every legal schedule | data platform, KE construction, model plane | `artifact_key` put-if-absent; persisted nondeterministic outputs; `op_id` in commits; the desired-vs-actual planner (A6-057, A6-059, A6-063; D12) | two embeddings visible for the same (observation, model version); re-processing silently changes an LLM extraction; two replays end in different states | the schedule-independence harness (REQ-A6-13): ≥ 3 adversarial schedules give identical logical contents; a duplicate-commit test |
| **INV-3** Explicit publication | Derived state is readable only through its stack's committed publication record: a web release manifest, a content-head CAS, a KE `t_safe` or promotion record, a live-store applied version, or a deny epoch. Physically present but unpublished state is never read. **Materialisation ≠ activation.** A publication is allowed only when every required view or backend is **output-complete at an admissible cut**; an input-consumed watermark never suffices | all stacks | P1–P7 (D6); P-HEAD (D7); KE steps 3–5 (D8); readiness records (A6-067) | a result from an unpublished segment; a KE read seeing `ts > t_safe` in one backend; a release published while a required view is still building | crash injection at each of P1–P7; a delayed-sink test blocks promotion (REQ-A6-07); a phantom-segment test |
| **INV-4** Removal dominates | On **every** read path (Search in every tier and mode; Contents cached, live, entity, render and listing; Snapshot; pinned releases; KE queries, cursors, as-of reads and change feeds; result and content caches; Monitor deliveries and webhooks; job-output reads; eval replays; post-restore serving), an item matching an active suppression in the **current** deny epoch is not returned, and suppressed source content is not quoted, whatever version, release, snapshot time or cursor the read is bound to. Suppression is never pinnable. Every enforcement point is ≤ `D_max` behind the newest epoch, or it stops serving. Suppression state survives compaction, replay, snapshot expiry and restore. Purges complete within RM2 and are verified | all read paths; all stores | the replicated deny set enforced before top-k and at hydration (D11); release hygiene; tombstones retained ≥ the replay horizon (F5); restore loads the deny set first; snapshot expiry, then vacuum (F2) | a removed URL in a pinned replay, a Snapshot, a cached result, page 2 of a cursor, a webhook, a KE fact, or after a restore; a late artifact resurrects it | the remove-then-read matrix across every §3 row (REQ-A6-06, REQ-A4-04, REQ-B1-15/50); compaction-plus-replay and restore resurrection tests; a deny-lag fail-closed test; purge verification |
| **INV-5** Attribution and lineage | Every returned result, field and claim resolves through its read-set token to release or KE version → artifact keys → definition digests → observation ids (and, for KE facts, to claims, resolution decisions and the truth-policy version). Every agentic output records the tokens of the tool calls that produced its evidence. Lineage is retained while the artifact is servable, and not past its purge | all | the token (D4); manifests (D6); artifact keys (D1); job step logs (D5) | a result whose content cannot be traced to an `obs_id`; an entity fact with no supporting claim | a lineage-completeness audit (≥ 99.9% of sampled responses resolve fully); citations ⊆ hydrated results |
| **INV-6** Budget ownership | Every expensive unit of work (a fetch for a request or job, a render, model inference at ingest or serve, an LLM call, a research step) is charged to a durable owner that can stop it. Paid calls **reserve before** they dispatch and settle after. Uncertain attempts keep their reservation until reconciled. Non-2xx responses and usage beyond a cap are never billed (B1). **Duplicated or retried work is never billed twice** (keys, D12) | agentic, serving, acquisition, model plane | the budget ledger; reservations (A6-121); metering keys (CT-B1-17) | two workers each spend the last $1; a retried request is billed twice | a concurrent-overspend test (REQ-A6-09); a duplicate-metering dedup test |
| **INV-7** Distinct, named clocks | Every timestamp field and every freshness, latency or SLA statement names a clock from the D2 registry. Every lane metric names its start event, end event, population (with exclusions), quantile and region, and is aggregated as mergeable histograms. Ordering, conflict and visibility decisions use logical clocks only, except W1 (the newest observed copy, by `t_fetch`) | all | the D2 registry; the D3 lanes; W1–W3 | `maxAgeHours` computed on `t_accept`; averaged p99s; updates ordered by wall clock (a lost update) | the OpenAPI clock lint (REQ-B1-17); the metric-catalogue lint; a skew-injection test (±5 s on one node; ordering unaffected) |
| **INV-8** Fail loud, never silently degrade | (as proposed by 03_A3, confirmed by B1) An unsupported option is a 400 naming it; an ignored option is a warning; a relaxed operator is a notice; residency is never failed over. **B3 adds:** a read never silently changes its mode or version. An expired pin, an expired cursor or a past-retention feed is an explicit error, never a re-bind to latest. **The single deliberate exception is per-item suppression (INV-4), which is not disclosed** | serving, API, internal consumers | the error registry (B1 D4); D4, D10 | an expired pin returns latest results with 200; an expired cursor silently restarts | the expired-pin, expired-cursor and resync-required tests |
| **INV-9** Entity identity is addressable and stable | (B1 refined) Every entity id is a canonical, fetchable entity-page URL in our namespace, stable across releases, re-indexing and model or ER changes, and never reused, even after suppression or purge. A merged-away id resolves to its survivor, and a split keeps the id with the primary. **B3 adds:** resolution is evaluated at the bound KE version, so a pinned read at a `K` before a merge resolves the id as it was at `K` | KE, serving | KE minting and resolution (F3); FC-2 status records | an id reused for a different entity; a merged id returning `ENTITY_NOT_FOUND` | a merge or split round trip; a pin-before-merge test; a reuse check over the id registry |
| **INV-10** Region confinement | (04_A4, confirmed by B1) A region-pinned tenant's request content, results and fetched pages never leave its region, and unavailable features are refused, not failed over. **B3 adds:** read-set tokens, pins, cursors and region-scoped suppressions are region-bound; presenting one in another region is refused | topology, serving, acquisition (user fetch) | region-scoped tokens (D4); D14 | an EU cursor accepted in the US; an EU live fetch egressing in the US | a cross-region token test; the residency test (REQ-A4-05) |
| **INV-11** One read set per request | Each request, cursor page and job tool call binds **at admission exactly one** read set `{R, K, C, E ≥ E_min}`, and every backend read in it uses that set. No request combines two releases of one stack or two KE versions. **Per-document agreement:** within a release, every view containing `doc_key d` indexes the same observation of `d`. **Per-result agreement:** a result's ranking inputs, text, highlights and summary come from one observation (or one entity revision), except the disclosed live-fetch content replacement | serving, KE query | binding (D4); the manifest rule (D6); hydration by `obs_id` (D7); `t_safe` reads (D8) | lexical and vector scores for one document computed on different observations; two release ids in one request trace; a half-applied merge | a release-id uniqueness audit per trace; a rollover-during-request test (REQ-B1-14); the per-document agreement checker on every manifest; a torn-merge test |
| **INV-12** Monotone, fenced publication | Every publication pointer (release registry, representation and content heads, column activation, KE promotion, deny epoch, Monitor window) moves **only forward** along its logical clock, by a conditional update carrying a fencing token and an `op_id`. A writer holding a superseded token or generation may store artifacts but can never activate, advance or publish them. A rollback is a forward move to a new id that references older content. An ambiguous outcome is resolved by looking up the `op_id`, never by blind retry. Fencing applies at the effect boundary, network egress included | all stacks; acquisition egress | CAS plus epochs (D6, D8, D12); the egress gateway (A6-022); generations (A6-015, A6-058) | R101 re-published after R102; a zombie worker's late embedding goes active; a lease-expired crawler sends requests | zombie-writer tests per pointer; a lost-response publish test; the generation 41/42 race (REQ-A6-03); a zombie-egress test (REQ-A6-04) |
| **INV-13** Ordered per-key application | For every logical key (representation, document in a view, entity, claim, live-store key, feed key), versions become visible in that key's version order. A lower version arriving after a higher one is stored but never visible. Withdrawals and tombstones are versions too, and are not overtaken by late lower versions | KE, feeds, live stores, heads | per-key apply with a `≤ applied` skip (D8); head CAS (D7); FC order rules (D9) | entity rev 8 visible after rev 9; a flight status regresses; an update after a withdrawal resurrects | out-of-order property tests (9 then 8; a tombstone then a late update) (REQ-A6-06 (i)) |
| **INV-14** Stable continuation | Every continuation token (list cursor, KE cursor, change-feed cursor, event replay id, Monitor window) is opaque, integrity-protected and bound to its parameters, tenant, region and, where versioned, read version. Within its validity a traversal never returns an item twice, never skips an item that existed and was not deleted or suppressed, and never mixes versions. Past its validity it fails explicitly. **A token never grants authorisation** | all continuations | D10; F7 | duplicates or skips under concurrent writes or promotion; a cursor revealing an item suppressed after it was minted | traversal under concurrent insert, delete and promotion; expiry, tamper and re-authorisation tests |
| **INV-15** Open-world reads | Missing evidence is **unknown, not false**. KE predicates and Websets criteria never count unknown as satisfied. Closed-world negation applies only under a declared scope (source and interval) (A6-082) | KE query, Websets | the operator semantics (F5); I3's three-valued criteria (CL-027) | "no funding" matched because an edge is missing | the "no funding" test returns unknown (REQ-A6-08) |
| **INV-16** Exactly-once effects over at-least-once delivery | Every inter-plane message may arrive more than once and out of order. Every consumer is idempotent on a stable key (D12's table). Every externally visible effect (job creation, metering, webhook, Monitor delivery, publication, write-back, suppression) has a key and applies at most once logically. A state change and the event announcing it commit atomically (outbox) | all | D12 effect keys; outbox; `op_id`s | a duplicate job, charge or webhook; a feed duplicate double-counts support for a claim | duplicate and reorder injection on every queue; the Idempotency-Key retry test (REQ-B1-11); webhook duplicate delivery |
| **INV-17** Tier exclusivity | In every web release, each served `doc_key` belongs to exactly one value tier, and a tier move is an add plus a delete in one manifest (HD-12) | web index | manifests span every tier (D6) | a document in two tiers (double-counted) or in none (lost) during a re-tier | a manifest checker: per release, the tier-membership count is 1 for every `doc_key` |
| **INV-18** Wire compatibility (B1's INV-B1-a; carried for completeness) | In `compat`, every response validates against the pinned Exa schema. Changes within a lifecycle state are additive and land only in `extended`. A closed enum is never widened | API | the CI OpenAPI diff and the per-profile validation suite (B1) | a new field in a `compat` response | B1's REQ-B1-04 |

## 5. Failure scenarios (each with the invariant it preserves)

| # | Scenario | A naïve system shows | Detection | Design response | Invariant |
|---|---|---|---|---|---|
| FS-01 | Half-published release: lexical shards on `n+1`, vector on `n` | the same document scored on two observations | trace shows two release ids; per-document checker | one manifest per region; per-document agreement; per-request binding | INV-11, INV-3 |
| FS-02 | Rollover during a deep request | early nodes read `n`, later nodes read `n+1` | trace audit | bind at admission; hot binding window ≥ the max deadline | INV-11 |
| FS-03 | A stale publisher (lease lost, then resumed) publishes `n−1` over `n` | rollback by accident | registry rejects a stale epoch | fenced CAS, forward only | INV-12 |
| FS-04 | Publish succeeded but the response was lost; the operator retries | double publish, or pointer moved backwards | `op_id` lookup | resolve via history; never re-publish | INV-12, INV-16 |
| FS-05 | A late embedding (old column generation) commits after migration | old vectors activated in a new release | activation fence | stored but inactive; the release uses active generations only | INV-12, INV-2 |
| FS-06 | An embedding for a removed URL is computed after the removal | resurrection in the next release | visibility check at build and read | deny set at read; deletion bitmaps at build | INV-4 |
| FS-07 | Removal arrives while a KE cursor or a pin is open | the removed item appears on page 2 or in the replay | page-level E check | every page and every pinned read re-checks the current E | INV-4, INV-14 |
| FS-08 | The deny set stops replicating to one region | the region serves removed content | epoch-lag monitor | replicas past `D_max` fail closed; page | INV-4 |
| FS-09 | A Snapshot read of a URL removed today | the historical copy is served | remove-then-Snapshot test | Snapshot resolver filters by the current E; the format's time travel is never used unfiltered (F2) | INV-4 |
| FS-10 | A result-cache hit after a removal | the removed result is served from cache | cache read filter | filter against the current E at cache read (B1 D9) | INV-4 |
| FS-11 | An ER merge applied in the graph but not yet in full-text search | the old id in one result, the survivor in another | torn-merge test | single-timestamp visibility; `t_safe` reads; candidate validation | INV-11, INV-3 |
| FS-12 | Entity rev 8 is delivered after rev 9 | the page or facts regress | per-key order check | skip `ts ≤ applied`; head CAS on `rev` | INV-13 |
| FS-13 | A snapshot base is promoted mid-pagination | versions mixed across pages | cursor version ≠ current | cursor stays on its pinned base until TTL, then an explicit error | INV-14, INV-8 |
| FS-14 | The KE consumer lags beyond tombstone retention | missed withdrawals; resurrected claims | feed position < horizon | `RESYNC_REQUIRED`; rebuild from a removal-clean snapshot (F5) | INV-4, INV-14 |
| FS-15 | A backup restore after a home-region failure | removed pages served again | restore runbook check | load the newest deny set before serving; backups expire within RM2 | INV-4 |
| FS-16 | Duplicate webhook delivery or a Monitor retry | the client processes the event twice | — | stable event id; the seen-set; outbox | INV-16 |
| FS-17 | A scheduled Monitor run cancels its predecessor | a window gap or overlap | window audit | only completed runs commit a window; the next run covers `(r_prev_committed, r_now]` | INV-14, INV-12 |
| FS-18 | A client retries a timed-out `POST /agent/runs` | two billed runs | key ledger | `Idempotency-Key` in the create transaction (B1 D8) | INV-16, INV-6 |
| FS-19 | Crawl attempts 41 and 42 complete out of order; 42 fails | 41 discarded, or 42's failure blocks it | generation race test | 41 may become head; both stay in history (A6-015) | INV-1, INV-12 |
| FS-20 | The query encoder is upgraded before the vector view | nonsense nearest neighbours | compatibility check at publish | manifest pairs encoder and view; dual generations during migration (A6-069) | INV-11, INV-3 |
| FS-21 | A re-tier publishes a document into tier B before removing it from tier A | duplicate results, or a lost document | manifest checker | add and delete in one manifest | INV-17 |
| FS-22 | A truncated vendor snapshot | mass deletion of that vendor's claims | completeness manifest check | absence means retraction only after a declared-complete snapshot (A6-061) | INV-13, INV-2 |
| FS-23 | A fetcher's clock skews by +1 h | its stale copy becomes "newest" | skew monitor | W3 fences the host; `t_fetch ≤ t_accept + ε` check | INV-7 |
| FS-24 | Search shows an older entity value than `/contents` on the same entity | "inconsistent API" reports | both tokens differ in K | intended: Search is release-aligned (`K_R`), Contents reads `K_now`; L7 is monitored | INV-11, INV-7 |
| FS-25 | One KE backend's watermark stalls (geo rebuild) | all KE queries stall, or geo mixes versions | L6 stall alarm | `t_safe` over each plan's `B_exact`. Geo used for candidates means a recall dip with fresh, validated facts. Geo used as an exact filter means consistent but older | INV-3, INV-11 |
| FS-26 | A noindexed page is fetched live by a user | the copy is cached and served to others | head-admission check | returned to the requester only; not admitted to a shared head or cache | INV-4 |
| FS-27 | Split brain after a region failover | two publishers | registry epoch | the stale CAS fails | INV-12 |
| FS-28 | A replica fails to load `n` (corrupt segment) | a partial release served | checksum at P6 | the replica stays on `n−1` and alarms; region-wide failures trigger a rollback release | INV-3 |

## 6. Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5; E1/E2):
> - one streaming-and-backfill engine with at-least-once delivery and a shared committer (Skeleton, 2026-11-05; 01_A7 F15);
> - value-tiered, mutually exclusive indexes (01_A7 F20);
> - crawl→retrievable p50 ≈ 3 min (CL-012);
> - noindex removal on re-fetch (crawler page, 2026-11-13; F10);
> - the KE–Query posting's "consistent snapshot promotion, ordered application of live updates and stable pagination" (E3, 2026-10-22).
>
> Everything else here is PROPOSED.

## Open questions

**Resolved by this row:**
- **OQ-B1-03** (the `releaseId`): it is the read-set token (D4).
- **OQ-B1-05** (undated render URLs): the entity-local date, with the dated URL returned (D9 FC-3).
- **08_A6 OQ 1** (cross-stack strict mode): no global cut. Per-stack publication plus the read-set token is enough, and pinning both `R` and `K` covers reproducibility (D4, D9).

**Returned to the coordinator as §Q candidates** (recommendations in `q_candidates`):
1. **OQ-B3-01 Removal reach into tenants' stored job outputs.** Webset items, Agent outputs and Monitor payloads may quote a page that is later removed.
   - *Hedge (used in this note):* read-time redaction of quoted third-party content from suppressed sources, plus a purge.
   - Entity-scoped suppression hides items whose entity is suppressed.
   - Tenant-authored fields are untouched.
2. **OQ-B3-02 Robots.txt Disallow on already indexed pages.**
   - *Hedge:* Exa-exact. Disallow stops crawling; it does not de-index (F10). Pages age out, or are removed by noindex or an owner request.
   - The alternative is proactive suppression on Disallow, which is stricter but breaks fidelity and over-removes on transient robots.txt errors.
3. **OQ-B3-03 Pin retention.** B1's 7-day pin costs up to 0.7%–35% of the hot footprint (N5).
   - *Hedge:* two retention classes (D4). The 7-day pins are served cold, with no latency-tier guarantee.
4. **OQ-B3-04 Publishing removal clocks.**
   - *Hedge:* keep RM1 (≤ 15 min) and RM2 (≤ 30 days) as internal targets. Publicly promise only "without undue delay" plus Exa's re-fetch semantics.

**For plane rows (not §Q):**
- **OQ-B3-05** (F5): the KE commit clock, an oracle or a hybrid logical clock, and the oracle's high availability (leader lease plus batched ranges, as in Percolator's restart rule, F4).
- **OQ-B3-06** (K2, K3): `D_max` and the fail-closed blast radius. Should a replica drain, or keep serving with removal-sensitive features disabled?
- **OQ-B3-07** (G5, H1): which views are *required* per tier (D6). For example, can a fresh-lane tier publish lexical-only documents while vectors lag?
- **OQ-B3-08** (K1): a per-tenant, opt-in eval response log (A6-032's "response actually returned", C2).

## Spec requirements emitted

1. **REQ-B3-01 (MUST)** The URL key is 128 bits over the canonical URL under a versioned normalisation policy. A policy change is a migration through an alias table. *Acceptance:* the N1 analysis is in the spec; a normalisation migration test shows dual reads and no lost history.
2. **REQ-B3-02 (MUST)** Cross-version references use logical keys. Queue pointers carry `(table, version, fragment, row mask)` plus the logical keys, and consumers re-resolve by key when the version has been collected. *Acceptance:* a pointer-after-GC test.
3. **REQ-B3-03 (MUST)** Every timestamp field and metric names a clock from the D2 registry. Rules W1–W3 hold. *Acceptance:* the OpenAPI and metric lints; a ±5 s skew-injection test.
4. **REQ-B3-04 (MUST)** The ten lanes of D3 (plus the derived L0) each have a K2 metric with a start event, end event, population, quantile and region, aggregated as mergeable histograms. *Acceptance:* a metric-catalogue lint; each release emits an L1i histogram.
5. **REQ-B3-05 (MUST)** Search, Contents and Answer responses carry the read-set token (CT-B3-01) in `x-<P>-release`. It is opaque, integrity-protected, region-scoped and non-authorising. *Acceptance:* header presence; tamper → 400; cross-region → refused.
6. **REQ-B3-06 (MUST)** A request, cursor page or tool call binds one read set at admission, and every DAG node reads only that set. The hot binding window is at least the largest server deadline plus a margin. *Acceptance:* a rollover-during-request test; a trace audit finding one release id per request.
7. **REQ-B3-07 (MUST)** Every cell of the §3 matrix is an executable conformance test. *Acceptance:* the conformance suite has a test per row and column.
8. **REQ-B3-08 (MUST)** Search joins entities and hydrates entity pages at `K_R`, the KE cut recorded in its release. Contents reads `K_now`. *Acceptance:* a pinned-replay join-reproducibility test; the FS-24 behaviour is documented.
9. **REQ-B3-09 (SHOULD, C2)** Pins follow D4: a hot class of at least 15 min and a pin class (PROPOSED 7 days, subject to q_candidate 3) with no latency-tier guarantee. A pin outside retention is `409 RELEASE_NOT_RETAINED`. A replay equals the original minus suppressed items, back-filled deterministically. *Acceptance:* a pin-replay diff test that explains every difference by a suppression.
10. **REQ-B3-10 (MUST)** Web publication follows P1–P7 with the CT-B3-02 manifest, an `op_id`, a fencing epoch and a forward-only registry. *Acceptance:* a crash-injection suite with a crash after each step and recovery per the D6 table.
11. **REQ-B3-11 (MUST)** Per-document version agreement holds across the views of a tier, with required and optional views declared per tier. *Acceptance:* a manifest checker runs on every release, and a view-lag test shows the old version kept in every view.
12. **REQ-B3-12 (MUST)** Tier exclusivity holds (INV-17). *Acceptance:* the manifest checker passes on every release, including a re-tier test.
13. **REQ-B3-13 (MUST)** A rollback is a forward release that carries current deletion bitmaps. A column rollback is a new desired generation. *Acceptance:* a rollback test with a removal in between keeps the removal.
14. **REQ-B3-14 (MUST)** Search hydration and rerank read the observation the release indexed. A live fetch replaces only the content. Contents reads the content head. *Acceptance:* advance a head after a release; Search returns the indexed observation and Contents the head.
15. **REQ-B3-15 (MUST)** Observation commit follows P-OBS (payload, then metadata and outbox in one commit, then acknowledge). Head CAS rules follow D7. *Acceptance:* crash tests at each step; the generation 41/42 race (REQ-A6-03).
16. **REQ-B3-16 (MUST)** The KE uses one commit-timestamp order, atomic multi-partition transactions, per-backend watermarks with heartbeats, `t_safe(B_exact)` reads, exact operators at `t`, and candidate validation. *Acceptance:* a torn-merge test; a stalled-backend test; an L6 staleness-bound test.
17. **REQ-B3-17 (MUST)** KE snapshot promotion builds at a cut, catches up, validates and CASes, retaining the old base for pinned readers. Physical and logical rollback are distinguished. *Acceptance:* a promotion-during-pagination test; a physical rollback test; a compensating-commit test.
18. **REQ-B3-18 (SHOULD)** The KE MVCC window (PROPOSED ≈ 1 h) and base retention (PROPOSED 7 days) are B2 parameters, and the GC horizon respects live cursors. *Acceptance:* B2 worksheet rows; a GC-with-open-cursor test.
19. **REQ-B3-19 (MUST)** FC-1 (CT-B3-04): the fields, per-document generation order, in-band withdrawals, cut-based backfill, PROPOSED 7-day retention, and `RESYNC_REQUIRED`. *Acceptance:* a replay test; a lag-past-retention test.
20. **REQ-B3-20 (MUST)** FC-2 (CT-B3-05): per-entity `rev` order, the status records, and `ke_cut` recording with its output-complete definition. *Acceptance:* a rev-order test; a merge and split test; a `ke_cut` correctness check.
21. **REQ-B3-21 (MUST)** FC-3: per-key `seq` order; the render records the store and template versions; an undated URL resolves to the entity-local date and returns the dated URL. *Acceptance:* a render-determinism test; a date-resolution test.
22. **REQ-B3-22 (MUST)** Every vertical's view-shape declaration (CT-B1-14) carries D9's consistency fields. *Acceptance:* a declaration lint.
23. **REQ-B3-23 (MUST)** The KE enumeration cursor (CT-B3-08) is per D10, with `CURSOR_VERSION_EXPIRED` and no silent re-bind. *Acceptance:* a traversal-under-promotion test; an expiry test.
24. **REQ-B3-24 (MUST)** Change-feed cursors deliver at least once with per-key monotone versions, retain tombstones at least as long as the feed, and return `RESYNC_REQUIRED` past the horizon. *Acceptance:* a lag-beyond-retention test that shows no missed tombstone.
25. **REQ-B3-25 (MUST)** The Monitor window cursor runs on release ids. Run completion commits the window and the outbox together, and a cancelled run commits nothing. *Acceptance:* a cancellation-gap test and a duplicate-run test.
26. **REQ-B3-26 (MUST)** The suppression record (CT-B3-07) and D11's reach table hold. The deny set is enforced before the top-k cut and at hydration, at every enforcement point, and is never pinnable. *Acceptance:* the remove-then-read matrix across §3.
27. **REQ-B3-27 (MUST)** Enforcement points fail closed past `D_max` (PROPOSED 10 min). Restores and replays load the deny set first. *Acceptance:* a deny-lag test; a restore test.
28. **REQ-B3-28 (MUST)** RM1 p99 ≤ 15 min and RM2 ≤ 30 days (PROPOSED; K3 ratifies). Noindex takes the fast path at acceptance. A purge is a logical delete, then snapshot expiry, then vacuum, then verification. *Acceptance:* the RM1 and RM2 metrics; a purge-verification audit; a time-travel-after-purge test returns nothing.
29. **REQ-B3-29 (MUST)** Robots.txt handling is exact (F10): a Disallow stops crawling within 24 h and does not de-index; a 5xx robots.txt means complete disallow. *Acceptance:* C3 tests.
30. **REQ-B3-30 (MUST)** No response discloses an individual suppression. *Acceptance:* a schema and content test on suppressed reads.
31. **REQ-B3-31 (MUST)** D12's effect keys, outbox, commit-gap protocol and `op_id` lookup hold. *Acceptance:* duplicate and reorder injection on every queue; lost-response tests.
32. **REQ-B3-32 (MUST)** D12's fencing table holds. *Acceptance:* a zombie-writer test per pointer, plus a zombie-egress test (REQ-A6-04).
33. **REQ-B3-33 (MUST)** The schedule-independence harness (REQ-A6-13) also asserts no resurrection after a suppression, under replay and restore. *Acceptance:* the X4 harness properties.
34. **REQ-B3-34 (MUST)** The job store gives read-your-writes per tenant and region. *Acceptance:* a create-then-get test across nodes and failover.
35. **REQ-B3-35 (SHOULD)** D13's historical trichotomy holds: Search and Contents keep no response log, and eval replays classify their differences. *Acceptance:* a K1 replay-classification test.
36. **REQ-B3-36 (MUST)** Tokens, pins and cursors are region-scoped. Read regions keep serving their last release when the home region fails, and recovery is fenced and loads the deny set first. *Acceptance:* a failover drill (K2).

## Register deltas

### Sources (provisional ids; title · kind · domain · E-class · published · retrieved · URL · status)

- S-B3-01 · "A Critique of ANSI SQL Isolation Levels" (Berenson et al.) · paper (SIGMOD) · databases · E4 · 1995-06 · 2026-11-29T21:11:40Z · https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tr-95-51.pdf · read
- S-B3-02 · PostgreSQL docs, Concurrency Control: Introduction · docs · databases · E4 · current · 2026-11-29T21:11:33Z · https://www.postgresql.org/docs/current/mvcc-intro.html · read
- S-B3-03 · PostgreSQL docs, Transaction Isolation · docs · databases · E4 · current · 2026-11-29T21:11:33Z · https://www.postgresql.org/docs/current/transaction-iso.html · read
- S-B3-04 · Apache Iceberg Table Spec · spec · table formats · E4 · living (v3/v4) · 2026-11-29T21:11:34Z · https://iceberg.apache.org/spec/ · read
- S-B3-05 · Delta Lake Transaction Log Protocol · spec · table formats · E4 · living (master) · 2026-11-29T21:11:34Z · https://raw.githubusercontent.com/delta-io/delta/master/PROTOCOL.md · read
- S-B3-06 · Lance table format: Transactions · spec · table formats · E4 · living · 2026-11-29T21:12:23Z · https://lance.org/format/table/transaction/ · read
- S-B3-07 · Lance format (old location) · docs · table formats · E4 · — · 2026-11-29T21:12:24Z · https://lancedb.github.io/lance/format.html · **INACCESSIBLE (HTTP 404)**
- S-B3-08 · Apache Kafka 4.4 Design (delivery semantics, transactions, log compaction) · docs · streaming · E4 · living · 2026-11-29T21:12:37Z · https://kafka.apache.org/44/design/design/ · read. `https://kafka.apache.org/documentation/` is a JavaScript redirect shell (2026-11-29T21:11:34Z)
- S-B3-09 · "An Overview of End-to-End Exactly-Once Processing in Apache Flink" · project blog · streaming · E4 · 2018-02-28 · 2026-11-29T21:11:35Z · https://flink.apache.org/2018/02/28/an-overview-of-end-to-end-exactly-once-processing-in-apache-flink-with-apache-kafka-too/ · read
- S-B3-10 · Pattern: Transactional outbox · pattern catalogue · distributed systems · E4 · living · 2026-11-29T21:11:34Z · https://microservices.io/patterns/data/transactional-outbox.html · read
- S-B3-11 · Pattern: Idempotent Consumer · pattern catalogue · distributed systems · E4 · living · 2026-11-29T21:11:34Z · https://microservices.io/patterns/communication-style/idempotent-consumer.html · read
- S-B3-12 · "Large-scale Incremental Processing Using Distributed Transactions and Notifications" (Percolator; Peng and Dabek) · paper (OSDI) · web indexing / databases · E4 · 2010-10 · 2026-11-29T21:11:39Z · https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Peng.pdf · read
- S-B3-13 · "The Dataflow Model" (Akidau et al.) · paper (VLDB) · streaming · E4 · 2015-08 · 2026-11-29T21:11:39Z · https://www.vldb.org/pvldb/vol8/p1792-Akidau.pdf · read
- S-B3-14 · "Bitemporal History" (Fowler) · article · data modelling · E4 · 2021-04-07 · 2026-11-29T21:11:35Z · https://martinfowler.com/articles/bitemporal-history.html · read
- S-B3-15 · Jepsen: Monotonic Reads · reference · consistency models · E4 · living · 2026-11-29T21:15:35Z · https://jepsen.io/consistency/models/monotonic-reads · read
- S-B3-16 · Jepsen: Read Your Writes · reference · consistency models · E4 · living · 2026-11-29T21:15:35Z · https://jepsen.io/consistency/models/read-your-writes · read
- S-B3-17 · "How to do distributed locking" (Kleppmann) · article · distributed systems · E4 · 2016-02-08 · 2026-11-29T21:11:35Z · https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html · read
- S-B3-18 · Elasticsearch: Near real-time search · docs · search engines · E4 · living · 2026-11-29T21:11:38Z · https://www.elastic.co/docs/manage-data/data-store/near-real-time-search (redirected from `/guide/en/elasticsearch/reference/current/near-real-time.html`) · read
- S-B3-19 · Elasticsearch API: Open a point in time · docs · search engines · E4 · living (v9) · 2026-11-29T21:11:38Z · https://www.elastic.co/docs/api/elasticsearch/operation/operation-open-point-in-time · read
- S-B3-20 · Elasticsearch: Paginate search results · docs · search engines · E4 · living · 2026-11-29T21:11:39Z · https://www.elastic.co/docs/reference/elasticsearch/rest-apis/paginate-search-results · read
- S-B3-21 · Vespa Consistency Model · docs · search engines · E4 · living · 2026-11-29T21:12:23Z · https://docs.vespa.ai/en/content/consistency.html · read. `https://docs.vespa.ai/en/consistency.html` landed on a 404 page at 2026-11-29T21:11:38Z (INACCESSIBLE)
- S-B3-22 · AIP-158: Pagination · API design guidance · APIs · E4 · living · 2026-11-29T21:11:37Z · https://google.aip.dev/158 · read
- S-B3-23 · AIP-155: Request identification · API design guidance · APIs · E4 · living · 2026-11-29T21:11:37Z · https://google.aip.dev/155 · read
- S-B3-24 · Stripe API: Idempotent requests · third-party API docs · APIs · E4 · living · 2026-11-29T21:11:37Z · https://docs.stripe.com/api/idempotent_requests · read
- S-B3-25 · RFC 9309: Robots Exclusion Protocol · standard · crawling · E4 · 2022-09 · 2026-11-29T21:11:35Z · https://www.rfc-editor.org/rfc/rfc9309.txt · read
- S-B3-26 · GDPR Art. 17 (right to erasure) · regulation text · legal · E4 · 2016 (applies 2018) · 2026-11-29T21:11:35Z · https://gdpr-info.eu/art-17-gdpr/ · read
- S-B3-27 · GDPR Art. 12 (incl. 12(3), one month to act) · regulation text · legal · E4 · 2016 · 2026-11-29T21:11:36Z · https://gdpr-info.eu/art-12-gdpr/ · read
- S-B3-28 · Exa Search Crawler (ExaSearchBot) page, "Last Updated: November 13, 2026" · official page · Exa acquisition · E2 · 2026-11-13 · 2026-11-29T21:15:00Z · https://crawler.exa.ai/ · read (a re-read of the source in S-026; the coordinator may map it)
- S-B3-29 · ExaUser page, "Last Updated: November 2, 2026" · official page · Exa acquisition · E2 · 2026-11-02 · 2026-11-29T21:15:00Z · https://exauser.crawler.exa.ai/ · read (bears on CF-016)
- S-B3-30 · Exa docs FAQ · docs · Exa · E2 · rolling · 2026-11-29T21:15:06Z · https://exa.ai/docs/admin/faqs.md · read (may map to an existing S-id)
- S-B3-31 · Exa docs index (`llms.txt`) · docs index · Exa · E2 · rolling · 2026-11-29T21:15:00Z · https://exa.ai/docs/llms.txt · read (used only to locate the FAQ and removal pages)

### Claims (load-bearing; provisional ids)

- CL-B3-01 · Snapshot isolation reads at a start timestamp, is first-committer-wins, and is not serializable (write skew); read skew is the mixed-version anomaly · E4 · consistency · 1995 · VERIFIED · S-B3-01, S-B3-02, S-B3-03
- CL-B3-02 · Iceberg publishes by an atomic metadata-pointer swap with optimistic retry, and writes "are never partially visible" · E4 · table formats · living · VERIFIED · S-B3-04
- CL-B3-03 · Delta transaction identifiers (`appId`, `version`) recorded atomically with the data make external writers' commits idempotent; `remove` tombstones persist until expiry, and vacuum's default retention is 7 days · E4 · table formats · living · VERIFIED · S-B3-05
- CL-B3-04 · Lance commits use put-if-not-exists / rename-if-not-exists so that exactly one writer succeeds per manifest version, with rebase on conflict · E4 · table formats · living · VERIFIED · S-B3-06
- CL-B3-05 · Kafka is at-least-once by default; exactly-once to other systems requires their cooperation · E4 · streaming · living · VERIFIED · S-B3-08
- CL-B3-06 · Kafka tombstones expire after `delete.retention.ms` (default 24 h), and a consumer lagging longer can miss deletes · E4 · streaming · living · VERIFIED · S-B3-08
- CL-B3-07 · Percolator moved Google's web index to incremental processing under snapshot isolation (a 50% lower average document age), with at most one observer commit per change and a ~2M ts/s single-machine timestamp oracle · E4 · web indexing · 2010 · VERIFIED · S-B3-12
- CL-B3-08 · Elasticsearch makes writes searchable on refresh (~1 s); consistent deep pagination needs a point-in-time, which keeps older segments alive · E4 · search engines · living · VERIFIED · S-B3-18…S-B3-20
- CL-B3-09 · Vespa writes are immediately visible after a successful response, replicas are eventually consistent, there are no multi-document transactions, and versions carry wall-clock timestamps (NTP required) · E4 · search engines · living · VERIFIED · S-B3-21
- CL-B3-10 · Watermarks can be too fast (late data) or too slow (held back by one slow datum) · E4 · streaming · 2015 · VERIFIED · S-B3-13
- CL-B3-11 · RFC 9309: robots.txt should not be cached for more than 24 h; an unreachable (5xx) robots.txt means complete disallow · E4 · crawling · 2022 · VERIFIED · S-B3-25
- CL-B3-12 · GDPR: erasure "without undue delay"; act on a request within one month, extendable by two months · E4 · legal · 2016 · VERIFIED · S-B3-26, S-B3-27
- CL-B3-13 · Exa: robots.txt controls crawling, not indexing; noindex removes a page "after it next re-fetches it"; no removal clock or takedown process is documented in the pages read · E2 · acquisition / removal · 2026-11-13 · VERIFIED (the absence is unknown, not absent) · S-B3-28, S-B3-30
- CL-B3-14 · Exa: for ExaUser (user-initiated fetches), "robots.txt rules may not apply" (page updated 2026-11-02) · E2 · acquisition · 2026-11-02 · VERIFIED · S-B3-29
- CL-B3-15 · AIP-158: page tokens are opaque, parameter-bound, may expire, and must not confer authorisation · E4 · APIs · living · VERIFIED · S-B3-22

### Glossary

- **read set**: the tuple `{region, R, K, C, E, M}` a request reads (D4).
- **read-set token**: the opaque serialisation of a read set, carried in `x-<P>-release` (aliases: releaseId, B1; release token, A6).
- **web release / release manifest**: an immutable, content-addressed manifest naming every value tier's view segments, components, models, input cut, `ke_cut` and readiness (D6) (alias: ServingRelease, A6).
- **component**: a separately cut index inside a release (a dedicated vertical index).
- **input cut**: the doc-table version a release is built from.
- **admissible cut**: a cut of complete transactions plus dependency closure, from the same commit protocol (A6-067).
- **output-complete**: every required output for a cut is committed (≠ input-consumed).
- **document-complete set**: the documents whose required-view artifacts for one observation are all committed by the cut.
- **per-document version agreement**: every view containing a document indexes the same observation of it (INV-11).
- **required / optional view**: a view a document version must be in before release vs. one that may lag.
- **activation**: a replica (or, at a quantile, a region) starting to serve a release; ≠ publication.
- **hot binding window / pin retention class**: retention for in-flight bindings vs. for C2 pins (D4).
- **release-aligned (`K_R`) / `K_now`**: the KE version recorded in a release vs. the current `t_safe`.
- **content head / representation head**: per-URL newest admissible copy (rule W1) vs. per-representation head by generation (D7).
- **W1**: the single sanctioned wall-clock ordering (the newest observed copy).
- **KE commit timestamp; applied watermark `w_b`; safe read timestamp `t_safe(B)`**: D8.
- **candidate validation**: re-checking recall-backend candidates against the authoritative MVCC store at `t` (A6-094).
- **snapshot base / promotion**: a bulk-built KE base at a cut, caught up and switched by CAS.
- **MVCC window**: the fine-grained KE version retention (≈ 1 h).
- **physical vs. logical rollback**: re-pointing to a retained build vs. compensating commits.
- **read modes**: RM-F, RM-P, RM-C, RM-L, RM-S, RM-R, RM-KF, RM-KP, RM-KA, RM-J (D5).
- **lanes**: L0, L1c, L1i, L2–L5 (B1), L6, L7, RM1, RM2 (D3).
- **deny set / deny epoch**: the replicated set of active suppressions and its monotone version.
- **suppression (record), basis, reach**: D11.
- **purge / purge tombstone**: the physical removal and its permanent record.
- **fail closed (`D_max`)**: stop serving when the deny epoch is too stale.
- **fencing token**: a monotone number checked by the storage side (F11).
- **op_id**: the operation id recorded atomically with a commit or publication.
- **effect key**: the stable key an effect is deduplicated on (D12).
- **`RESYNC_REQUIRED` / `CURSOR_VERSION_EXPIRED`**: explicit continuation failures (D10).
- **Monitor window cursor**: the last committed release id of a monitor (D10).
- **first_visible_release**: per-document metadata used by Monitor windows.

### Contracts (producer → consumers; key semantics)

| Id | Interface | Producer → consumers | Notes |
|---|---|---|---|
| CT-B3-01 | Read-set token (`x-<P>-release`; `<P>-Release` pin) | gateway / serving → clients, K1, jobs | refines CT-B1-33 (D4); opaque, MAC'd, region-scoped, non-authorising; `E` never pinnable |
| CT-B3-02 | Web release manifest + registry (P1–P7) | G5 publisher → serving replicas, K1, K2, Monitors | refines CT-A6-3 / A6-090 within the web stack; per-document agreement; tiers; components; `ke_cut`; `op_id` + fencing epoch; forward-only |
| CT-B3-03 | KE commit timestamp, per-backend watermark, `t_safe`, promotion record | F5 → KE query, FC-2, FC-4, Agent Monitors | new (D8) |
| CT-B3-04 | FC-1 docs → KE change feed | docs pipeline (E4 transport) → F2 | new (D9); per-document generation order; in-band withdrawals; 7-day retention; `RESYNC_REQUIRED` |
| CT-B3-05 | FC-2 `EntityRevisionCommitted` / entity-page feed | KE → web entity-page renderer → document table | refines CT-A6-2 and CT-A6-4; per-entity `rev` order; status records; `ke_cut` |
| CT-B3-06 | View-shape consistency fields + the live-store render contract (FC-3, FC-4) | KE, live stores, vertical producers → serving router | extends CT-B1-14 |
| CT-B3-07 | Suppression record, deny epoch and the acknowledgement protocol | removal service (K3) → every enforcement point | new (D11); idempotent on `(scope, basis, request id)` |
| CT-B3-08 | KE enumeration cursor | F5 → I3, I4, Agent Monitors | refines CT-B1-31 (D10) |
| CT-B3-09 | Change-feed cursor | E4 / F5 → feed consumers, Agent Monitors `/changes` | new (D10); tombstone retention ≥ feed retention |
| CT-B3-10 | `ObservationCommitted` (+ head advance) | observation layer → docs pipeline, KE, version index (CT-017) | refines CT-A6-1 (D7) |
| CT-B3-11 | Replica and region activation report | serving replicas → release registry, K2 | new (D6); the L1i end event |
| CT-B3-12 | Monitor window cursor | scheduler / I3 → Monitor runs | new, internal (D10) |

### Invariants (the full refined set; the statements are in §4)

| id | Status after B3 | Note |
|---|---|---|
| INV-1 | refined | purge exception made explicit |
| INV-2 | refined | artifact-key rule; schedule independence (CL-053) |
| INV-3 | refined | absorbs INV-A6-b (materialisation ≠ activation) and INV-A6-e (readiness = output-complete) |
| INV-4 | refined | bases, reach, every enforcement point, never pinnable, fail-closed, survives compaction, replay and restore; RM1, RM2 |
| INV-5 | refined | lineage through read-set tokens and job step logs |
| INV-6 | refined | reserve before spend (A6-121); no double billing under retries |
| INV-7 | refined | the clock registry; logical-clock ordering; W1; lane metric rules |
| INV-8 | refined | no silent mode or version change; suppression non-disclosure is the one exception |
| INV-9 | refined | resolution at the bound KE version; ids never reused, even after a purge |
| INV-10 | refined | tokens, pins, cursors and suppressions are region-bound |
| INV-11 | **new** | one read set per request; per-document and per-result agreement |
| INV-12 | **new** | monotone, fenced publication; absorbs INV-A6-a and INV-A6-d (egress) |
| INV-13 | **new** | ordered per-key application |
| INV-14 | **new** | stable continuation; non-authorising tokens |
| INV-15 | **new** | open-world reads (was INV-A6-c) |
| INV-16 | **new** | exactly-once effects over at-least-once delivery |
| INV-17 | **new** | tier exclusivity (HD-12) |
| INV-18 | carried | B1's INV-B1-a (wire compatibility), numbered for completeness; owner B1 |

### Conflicts

| Id | Between | Conflict | Disposition |
|---|---|---|---|
| CF-B3-01 | B1 D10 row 19 vs B3 D4 | Entity page "serve the current published entity revision" vs Search's release-aligned `K_R` | resolved: row 19 governs `/contents`; Search inline contents and joins use `K_R` |
| CF-B3-02 | B1 D10 (`c` = the newest stored copy, used by Search's cache-only rows) vs B3 D7 | Search hydrating the newest head vs the release-indexed observation | resolved by D7: B1 D9's own content-stability claim requires the release-indexed observation |
| CF-B3-03 | B1 D9 (7-day pin, PROPOSED) vs N5 | Retaining 7 days of superseded segments hot costs 0.7%–35% of the footprint | open: q_candidate 3; hedge with D4's retention classes |

**Existing conflicts:**
- **CF-013:** disposition per D2. The two figures are different clocks and populations, kept separate; the register's resolution should read "INV-7, D2 (B3)".
- **CF-A6-2:** resolved. Per-stack publication plus the read-set token; no global release.
- **CF-016:** new evidence. The ExaUser page reads "Last Updated: November 2, 2026" (re-read 2026-11-29T21:15:00Z), which supports 04_A4. The crawler page reads 2026-11-13. Recommend correcting S-026's date per page.
- **CF-010:** B1's hedge adopted. The undated URL resolves to the entity-local date and the dated URL is returned (FC-3).

### Open questions

- **Resolved:** OQ-B1-03, OQ-B1-05, 08_A6 OQ 1.
- **New:**

| Id | Question | Resolver |
|---|---|---|
| OQ-B3-01 | Removal reach into tenants' stored job outputs | §Q candidate |
| OQ-B3-02 | Robots Disallow vs already-indexed pages | §Q candidate |
| OQ-B3-03 | Pin retention class sizes (CF-B3-03) | §Q candidate; B2, G5 |
| OQ-B3-04 | Publishing removal clocks | §Q candidate; K3 |
| OQ-B3-05 | KE commit clock: oracle vs hybrid logical clock; oracle HA | F5 |
| OQ-B3-06 | `D_max` and the fail-closed blast radius | K2, K3 |
| OQ-B3-07 | Required vs optional views per tier | G5, H1 |
| OQ-B3-08 | A per-tenant opt-in eval response log | K1 |

### Risks

| Id | Risk | Mitigation |
|---|---|---|
| RK-B3-01 | Pin retention memory cost at Exa scale (N5) | D4 retention classes; B2 sizing; q_candidate 3 |
| RK-B3-02 | Fail-closed on a stale deny set reduces availability under partitions | a small, cheaply replicated set; `D_max` tuned; K2 drills |
| RK-B3-03 | The KE commit-timestamp service is a throughput and availability choke point | batching (≈ 10× headroom per F4); a leased HA oracle; OQ-B3-05 |
| RK-B3-04 | Read-time claim-provenance checks add KE query cost | filter-first probes (N8); F5 sizes them |
| RK-B3-05 | Δ = 60 s means 1,440 manifests per day per region, with metadata and activation churn | small immutable manifests; incremental segment fetch; G5 sizing |
| RK-B3-06 | Read-set threading through every DAG node and job step is easy to break | an H2 lint plus the trace audit (REQ-B3-06) |

### Design inputs

| Id | Input | Target rows |
|---|---|---|
| DI-B3-01 | The release manifest, P1–P7, per-document agreement, tiers, components, `ke_cut`, forward rollback | G5 |
| DI-B3-02 | KE commit timestamps, watermarks, `t_safe(B_exact)`, candidate validation, base promotion, MVCC window | F5, F1, F3 |
| DI-B3-03 | Artifact keys, `op_id` commits, activation fences, schedule independence | E2, E5 |
| DI-B3-04 | FC-1 transport, outbox, change-feed cursors, tombstone retention, `RESYNC_REQUIRED` | E4, F2 |
| DI-B3-05 | P-OBS, head CAS, W1, live-fetch write-back admissibility | C4, C6, E1 |
| DI-B3-06 | Admission binding, read-set token threading, hydration by `obs_id`, suppression before top-k | H2, H4, H5 |
| DI-B3-07 | Job read sets, Monitor window cursor, item redaction, KE cursor expiry handling | I3, I4 |
| DI-B3-08 | The removal service, bases and reach, purge pipeline, fail-closed, clocks | K3, E5 |
| DI-B3-09 | Lane metrics, epoch-lag and skew monitors, activation-lag alarms | K2 |
| DI-B3-10 | Replay classes (removal, model set, content) for eval gates | K1 |
| DI-B3-11 | Harness properties: no resurrection; one release per trace | X4 |
| DI-B3-12 | Numbers to re-derive: Δ, retention classes, MVCC window, deny-set size, feed retention, oracle rate | B2 |
