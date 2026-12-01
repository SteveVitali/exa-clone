# 24_E1 — Corpus storage: the observation store, the document table, the logical vs physical model, and storage tiers

**Stream:** E (data platform & incremental computation)
**Ledger rows covered:** E1
**Researched:** 2026-11-29 (fetches 2026-11-29T23:10:03Z–23:19:24Z; written from 2026-11-29T23:20:50Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, effort as dispatched: high per Q-24)
**Depends on notes:** `13_B2` (+ `docs/design/capacity/`), `14_B3` (the two `dep:` rows, both present); frame `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen by Q-38); `01_A7`, `04_A4`, `07_A2` (re-verification worklist), `08_A6`, `11_B1`
**Confidence overall:** medium-high. The mechanisms are VERIFIED E4 (format specs, object-store docs, price list, three systems papers), and the arithmetic is E5 over worksheet rows. Two inputs are hypothetical and drive two decisions: Snapshot read load (`snapshot_qps`, not yet a worksheet row) and purge volume. Exa's raw-payload format, tiering and purge mechanics are **unknown**.

---

## Verdict

1. **Two immutable blob-pack populations plus versioned tables hold the corpus.** Raw payloads and parsed content live in **immutable 64 MiB packs** of independently compressed, self-describing records, addressed by `(pack_id, offset, length, digest)`. The truth about *what was observed* and *what was derived* lives in **versioned columnar tables** that reference those packs: the observation table and the document table. One object per payload is rejected: it costs ≈ $0.93M/month in PUTs alone, and objects under 128 KB cannot be tiered (D2).
2. **The commit protocol is a group commit, and the table's version log is the outbox.** Each table shard has one fenced committer that commits about once a second (≈ 9×10⁴ rows per commit at the design point). A commit is admitted only through an epoch-checked catalog CAS. Bare put-if-absent does not fence a zombie (D3).
3. **The document table is two-dimensional.** Rows sit in fragments, and columns sit in column files on a shared row domain. Upserts are merge-on-read with deletion vectors, rows carry stable row ids, content is stored out of line, and fast-changing scalars are split off by change rate. Adding one embedding column then writes 217 TB instead of reading and rewriting 367 TB (D6). This is the shape Exa disclosed for exa-d. The spec states it as a requirement that more than one format can meet.
4. **Hydration goes through immutable content refs, not table time travel.** Pins and releases therefore never hold table versions alive. Table versions can expire after ≈ 24 h while pins last 7 days (D7, D9).
5. **The 30–180-day payload band goes to an instant-retrieval archive class by explicit lifecycle, not to auto-tiering.** Random Snapshot reads would keep about every cold pack "recently accessed". That **corrects B2 D6's mechanism** while keeping its storage price. It also surfaces ≈ $62k/month of read fees at 50 Snapshot QPS, and makes a full-history re-parse a priced event (≈ $1.2M in retrieval fees) (D8).
6. **INV-1's R3 amendment, made concrete.** Policy expiry drops the payload and compacts the metadata row into an ≈ 80 B provenance stub, retained 400 days so KE evidence (365 days) still resolves (INV-5). A purge leaves a hashed tombstone (D9, D10). This resolves CF-049.

**Invariants upheld:** INV-1 (amended), INV-2, INV-3, INV-4, INV-5, INV-7, INV-10, INV-11, INV-12, INV-13, INV-16, INV-24. Two are newly proposed: INV-E1-a (physical addresses are version-qualified) and INV-E1-b (purge completeness).

---

## 0. Requirements and the numbers that drive the design

**Functional requirements**, inherited from the frozen frame:
- **Store every accepted observation immutably** (INV-1) behind P-OBS: payload durable → metadata + outbox in one commit → ack (`14_B3` D7).
- **Serve three read patterns from one store:**
  - point reads of parsed content for reranking and hydration, at 184,179 reads/s per region (`content_reads_per_s`);
  - historical point reads through the version index (CT-017, Snapshot C2; Q-32);
  - bulk scans for derivations, backfills and index builds (HD-2).
- **Make backfills of one derived column cheap.** Appends keep flowing during backfills (HD-2; CL-006).
- **Retain payloads 180 days** (Q-38 B7). Purges complete within RM2 ≤ 30 days and are verified (INV-4; `14_B3` D11).
- **Honour one write region and replicated read regions** (HD-10), with region confinement (INV-10).

| Quantity (design point) | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Observation rows | 7.84×10⁹/day | rows (fetch successes + vendor rows) | E5 | `obs_rows_per_day` |
| Payload-bearing rows | 6.10×10⁹/day | rows (byte-identical refreshes excluded) | E5 | `13_B2` §4.10 |
| Raw payload, mean, compressed | 44,000 | bytes per payload row | E4 | `raw_payload_bytes` |
| Payload ingest | 268 TB/day = 3.1 GB/s mean | bytes | E5 | `history_growth_per_day` |
| History stock (180 days) | 48.9 PB; 1.10×10¹² versions; 1.41×10¹² rows | bytes; versions; rows | E5 | `history_bytes`, `history_payload_rows`, `history_rows` |
| Observation metadata | 400 B/row → 3.1 TB/day; 565 TB stock | bytes | E5 | `obs_meta_bytes`, `history_meta_bytes` |
| Version index | 43.9 TB (40 B/entry) | bytes, KV | E5 | `snapshot_index_bytes_total` |
| Content store | 3.5 KB/doc → 350 TB per region | bytes, served docs | E5 | `content_store_region` |
| Content GETs behind the 80% cache | 36,836/s per region | GET/s | E5 | `content_gets_per_s` |
| New + changed docs | 20,668/s = 1.79×10⁹/day (1.8% of the served set per day) | docs | E5 | `13_B2` §4.4 |
| Metadata-only touches | 44,643/s | docs | E5 | `13_B2` §4.4 |
| Indexed vectors | 1.06×10¹¹ → 217 TB at fp16, 1024-d | vectors | E5 | `vectors_total`, `rescore_dims` |
| Pack size | 64 MiB | bytes | E5 | `object_pack_bytes` |
| Snapshot load (**new; hypothetical**) | 50 QPS × 50 candidates = 2,500 payload reads/s | queries/s | E5 hypothetical | `13_B2` §4.10 text; Exa's developer plan is 10 QPS (04_A4 F15) |
| Purge volume (**new; hypothetical**) | 10⁷ observation records/month (10⁶ URLs × ~10 versions) | records | E5 hypothetical | this note |

**The derived numbers that force decisions** (E5, shown in the decisions):
- 4.0×10⁶ packs/day (46/s), 1,525 records per pack, 7.2×10⁸ packs in stock;
- 90,741 rows per one-second commit;
- per-object storage would need 6.1×10⁹ PUT/day.

---

## 1. Findings (fresh evidence read in this row)

### F1 — Lance: fragments with several column files, deletion files, row addresses vs stable row ids, a published conflict matrix, and commits that need conditional PUT or a lock

**Claim:**
- **Layout.** Lance organises a dataset as versioned collections of fragments, data files, deletion files and indices, and each version is "an immutable manifest". A fragment can hold several data files, each providing one or more columns, so writers can add or backfill columns by attaching new data files to existing fragments instead of rewriting the table. A missing column reads as NULL, and a rewritten column tombstones its old field id (`-2`).
- **Deletes and rows.** A deletion file stores the 0-based positions of deleted rows.
- **Row identity.** The row address is `(fragment_id << 32) | local_row_offset`, and it "change[s] when data is reorganized through compaction or updates". Stable row ids "remain constant throughout a row's lifetime". Secondary indices reference row addresses ("work to support stable row IDs in indices is in progress").
- **Conflicts.**
  - Append conflicts only with Overwrite, Restore and UpdateMemWalState.
  - Rewrite is a *retryable* conflict with DataReplacement, Delete and Update "only if overlapping fragments", and conflicts with CreateIndex unless stable row ids or a fragment-reuse index are in use.
  - Delete vs Delete/Update is rebaseable by merging deletion masks.
  - Merge (the general operation that can add columns) is a retryable conflict with Append "always", while Project (drop/rename) is not.
- **Commits.** Commits use put-if-not-exists or rename-if-not-exists, which "guarantee that exactly one writer succeeds". On S3, safe concurrent writes need the store to enforce create-only PutObject atomically (`If-None-Match: *`), or a custom distributed commit lock shared by every writer. An external manifest store helps serialise commits and apply governance checks.
- **Distributed writes.** Workers write fragments in parallel, then collect all the `FragmentMetadata` and commit it to one dataset in a single `LanceOperation`.

**Status:** VERIFIED. This re-verifies 07_A2 LEAD rows A2-116, A2-117, A2-119, A2-120 and A2-122 (CL-166, CL-167, CL-169, CL-170, CL-172). A2-121 (CL-171, "schema changes can conflict with concurrent appends") is **PARTIALLY VERIFIED**: true for Merge, false for Project. A2-126 (CL-176, Ray integration) was not re-fetched and stays LEAD.
**Evidence class:** E4
**Evidence:** https://lance.org/format/table/ (§Overview, §Design Goals, §Fragments, §Data Evolution); https://lance.org/format/table/transaction/ (§Append/Delete/Rewrite/Merge/Project Compatibility); https://lance.org/format/table/row_id_lineage/ (§Row Address, §Stable Row ID); https://lance.org/guide/object_store/ (concurrent writes, commit locks); https://lance.org/guide/distributed_write/; https://lance.org/guide/data_evolution/
**Retrieved:** 2026-11-29T23:10:03Z (table, transaction, file, row-id, data-evolution, object-store pages); 2026-11-29T23:19:24Z (distributed write)
**Implication for the spec:**
- Two-dimensional storage is a real, specified format mechanism (D6).
- The conflict matrix is the template for the committer's own matrix (D6).
- Physical row addresses are version-bound (INV-E1-a).
- Fencing a committer needs more than put-if-absent (D3).

**Outline delta:** CONFIRMS HD-2. EXTENDS `14_B3` F2 (the conflict classes).

### F2 — Iceberg and Delta: deletion vectors and stable row ids are standard; column-level files are in Iceberg v4, which is "under active development and has not been formally adopted"

**Claim:**
- **Iceberg** commits by "an atomic swap of one table metadata file for another".
  - v2 added delete files "to delete or replace individual rows in immutable data files without rewriting the files".
  - v3 adds "Binary deletion vectors", and makes "row lineage" mandatory for new rows: `_row_id` is "a unique long identifier for every row within the table", and writers must preserve it when "an existing row is moved to a different data file".
  - v4 adds "column updates" through an "adaptive metadata tree", with data manifests listing "data files and, in v4, their deletion vectors and column files". A column file holds "Live field IDs stored in this column file". "Version 4 is under active development and has not been formally adopted."
- **Delta.** Deletion vectors mark rows "logically deleted … still physically present". A row has a fresh Row ID (one version) and a stable Row ID that is "preserved" "when a row is updated or copied". Optional change data files carry `_change_type` (`insert`, `update_preimage`, `update_postimage`, `delete`).

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://iceberg.apache.org/spec/ (§Format Versioning v1–v4, §Optimistic Concurrency, §Row Lineage, §Column File); https://raw.githubusercontent.com/delta-io/delta/master/PROTOCOL.md (§Deletion Vectors, §Row Tracking/Row IDs, §Change Data Files)
**Retrieved:** 2026-11-29T23:10:03Z
**Implication for the spec:**
- Merge-on-read with stable row identity is available in every compared format (D6).
- Column-level patching is native in one format today and converging in another, so the spec states it as a **requirement**, with vertical partitioning as the fallback (D6; Q-7).
- A change feed can come from the format (change data files, version diffs). That supports "the table is the outbox" (D3).

**Outline delta:** EXTENDS `14_B3` F2.

### F3 — Parquet: large row groups are recommended, and a single-row lookup reads one data page per column

**Claim:** Parquet recommends "large row groups (512MB - 1GB)" and calls data page size a trade-off in which small pages favour point lookups. With the page index, a single-row lookup on a row group's sort column reads only one data page per retrieved column. Lance's file format drops row groups, which it calls "fundamentally harmful to performance". Its pages are large enough to justify a dedicated I/O even on cloud storage (typically several megabytes), and they "can be read in part" for random access.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://parquet.apache.org/docs/file-format/; https://parquet.apache.org/docs/file-format/pageindex/; https://parquet.apache.org/docs/file-format/configurations/; https://lance.org/format/file/
**Retrieved:** 2026-11-29T23:10:03Z; 2026-11-29T23:11:22Z (configurations)
**Implication for the spec:** A point read of one 3.5 KB record from a columnar file costs at least one page per projected column, plus a cached footer. A blob pack with a stored `(offset, length)` costs exactly one ranged GET. Content therefore goes out of line (D7).
**Outline delta:** none.

### F4 — Object-store semantics: strong read-after-write, atomic per key, last-writer-wins without locking, conditional create, per-prefix request ceilings, ranged server-side copy

**Claim:** S3 "provides strong read-after-write consistency for PUT and DELETE requests", and updates to a single key are atomic. It has no object locking for concurrent writers: among simultaneous PUTs to one key, "the request with the latest timestamp wins". `If-None-Match: *` prevents overwriting existing data. It supports at least 3,500 PUT/COPY/POST/DELETE or 11,000 GET/HEAD requests per second per partitioned prefix. Multipart parts are "5 MiB to 5 GiB", and `UploadPartCopy` accepts `x-amz-copy-source-range: bytes=first-last`.
**Status:** VERIFIED. This re-verifies A2-123 / CL-173 ("S3 updates are atomic per key, not across keys").
**Evidence class:** E4
**Evidence:** https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html; …/conditional-writes.html; …/optimizing-performance.html; …/qfacts.html; https://docs.aws.amazon.com/AmazonS3/latest/API/API_UploadPartCopy.html
**Retrieved:** 2026-11-29T23:11:56Z–23:11:57Z
**Implication for the spec:**
- Multi-object atomicity must come from a table commit (D3).
- Pack keys are create-only (D2).
- Content GETs (36.8k/s) need ≥ 4 partitioned prefixes, so pack keys carry a hash prefix (D7).
- A purge can rewrite a pack server-side by copying ranges (D10).

**Outline delta:** CONFIRMS DI-139 ("S3 is object-level only").

### F5 — Storage classes: minimum durations and sizes, auto-tiering driven by consecutive days without access, and the instant-retrieval archive's price shape

**Claim:**
- **Minimums.** Standard-IA: 30 days, 128 KB. Glacier Instant Retrieval (GIR): 90 days, 128 KB. Intelligent-Tiering (IT): none and none in the class table.
- **Intelligent-Tiering.** IT moves an object to Infrequent Access "when they haven't been accessed for 30 consecutive days", and to Archive Instant Access "after 90 days of no access". Access moves it back to Frequent. "Objects less than 128KB are not monitored and always stored in the Frequent Access tier."
- **Lifecycle transitions.** Transitions are charged per object, and objects under 128 KB do not transition by default.
- **Prices** (price list published 2026-11-29T21:33:00Z, us-east-1):
  - IT: Frequent $0.021/GB-month (over 500 TB); Infrequent $0.0125; Archive Instant Access $0.004; monitoring $0.0025 per 1,000 objects per month.
  - GIR: $0.004/GB-month; "$0.03 per GB … for all bytes retrieved"; "$0.1 per 10,000 GET"; "$0.02 per 1,000 transitions".
  - Standard-IA: $0.0125/GB-month; $0.01/GB retrieved; $0.01 per 10,000 GET.
  - Standard GET: $0.004 per 10,000.
- **Divergence.** The price list also carries an IT line "prorated for objects deleted or overwritten before 30 days". The class table says IT has no minimum duration. The two sources disagree.

**Status:** VERIFIED (both texts as quoted). The IT minimum-duration divergence is recorded, not resolved.
**Evidence class:** E4
**Evidence:** https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html; …/intelligent-tiering-overview.html; …/lifecycle-transition-general-considerations.html; https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-east-1/index.json
**Retrieved:** 2026-11-29T23:11:56Z (docs); 2026-11-29T23:12:36Z (price list)
**Implication for the spec:**
- Auto-tiering is wrong for a randomly read history (D8).
- A cold class costs read fees, which B2 did not model (D8).
- Packs clear every 128 KB minimum (D2).

**Outline delta:** CORRECTS `13_B2` D6 and F8's cold-class mechanism (IT Archive Instant Access after 30 days). Its price ($0.004) is unchanged.

### F6 — WARC and Common Crawl: per-record compression for random access, revisit records for identical payloads, and a columnar index pointing into archive files

**Claim:**
- **WARC 1.1.** A valid GZIP file "consists of any number of GZIP 'members', each independently compressed". The spec says to "compress each record of a WARC file independently", so that external indexes can record each record's starting position and allow random access to individual records. The `revisit` profile `identical-payload-digest` records a capture whose payload digest "is identical to a previously archived version", and recommends that "server response headers be preserved".
- **Common Crawl.** Common Crawl publishes WARC files and a URL index "STORED AS parquet" with `content_digest`, `warc_filename`, `warc_record_offset` and `warc_record_length`. The index is partitioned by `crawl` and `subset`.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://iipc.github.io/warc-specifications/specifications/warc-format/warc-1.1/ (§revisit profiles; Annex on GZIP record-at-time compression); https://commoncrawl.org/get-started; https://commoncrawl.org/columnar-index
**Retrieved:** 2026-11-29T23:10:03Z; 2026-11-29T23:11:41Z (columnar index)
**Implication for the spec:**
- "Packs of independently compressed records + a columnar table of `(file, offset, length)`" is the established archive layout (D2, D5).
- Pointer observations are WARC revisits (D4).
- WARC is the interchange format (D11).

**Outline delta:** CONFIRMS A6-016 (DI-041).

### F7 — Haystack and f4: pack blobs into large volumes with an in-memory index; delete by flag then compact; move aged blobs to a warm tier; f4 deletes by destroying per-blob keys

**Claim:**
- **Haystack** stores photos as "needles" in a physical volume, "a very large file (100 GB)". It keeps metadata in memory so that it needs "at most one disk operation per read". It deletes by setting a flag, and compaction copies needles "into a new file while skipping any duplicate or deleted entries", after which the files are swapped atomically. About 25% of photos are deleted per year.
- **f4.**
  - It holds "warm" BLOBs (65 PB logical) in volumes locked at about 100 GB, with Reed-Solomon(10,4).
  - It cuts the effective replication factor from 3.6 to 2.8 or 2.1.
  - Its hot-to-warm cutoff is "an age of a month" for most types (three months for photos).
  - "All BLOBs are encrypted with keys that are stored in an external database. Deleting the encryption key for a BLOB in f4 logically deletes it."

**Status:** VERIFIED
**Evidence class:** E4 (peer-reviewed papers)
**Evidence:** https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Beaver.pdf (OSDI 2010; §3.4.3, §3.6.1); https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-muralidhar.pdf (OSDI 2014; Abstract, §Volumes, §Warm Content)
**Retrieved:** 2026-11-29T23:13:06Z–23:13:07Z
**Implication for the spec:** Packs with an external index, delete-then-compact GC, and an age-based warm tier (D2, D8, D9). Crypto-erasure is the compared purge alternative (D10).
**Outline delta:** none.

### F8 — Bigtable's Webtable: versions by crawl timestamp, garbage collection by version count or age, and host locality that compressed page contents 10:1 against gzip's 3–4:1

**Claim:**
- **Data model.** The Webtable row is "a reversed URL". The `contents:` cell holds versions with "timestamps … at which these page versions were actually crawled". Garbage collection keeps "the last n versions" or "only new-enough versions".
- **Compression.** Compression is "applied to each SSTable block", so that "small portions … can be read without decompressing the entire file". A two-pass scheme (Bentley-McIlroy over "a large window", then a fast 16 KB-window pass) "achieved a 10-to-1 reduction in space", against "typical Gzip reductions of 3-to-1 or 4-to-1 on HTML pages", "because … all pages from a single host are stored close to each other". The experiment stored one version per document.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://static.googleusercontent.com/media/research.google.com/en//archive/bigtable-osdi06.pdf (§2 Data Model, §6 Refinements: Compression)
**Retrieved:** 2026-11-29T23:13:06Z
**Implication for the spec:** Host-clustered block compression is a large, measured lever (2006, Google's corpus). It costs read amplification on point reads, which D8 prices against the GIR retrieval fee. It is an evolution path, gated on a measurement.
**Outline delta:** none.

### F9 — zstd: dictionaries help small records; `--patch-from` is diff-style compression against a reference

**Claim:** zstd says that "the smaller the amount of data to compress, the more difficult it is to compress", and that a trained dictionary makes "the compression ratio achievable on small data improve dramatically", "one dictionary per type of data". `--patch-from FILE` "is effectively dictionary compression" with a window larger than the source.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://raw.githubusercontent.com/facebook/zstd/dev/README.md; https://raw.githubusercontent.com/facebook/zstd/dev/programs/zstd.1.md
**Retrieved:** 2026-11-29T23:14:38Z
**Implication for the spec:**
- Per-dataset dictionaries suit small vendor and live-feed records (D2).
- Delta-against-previous-version is the mechanism behind any future near-duplicate saving (D8 evolution).

**Outline delta:** none.

### F10 — Exa (E1, lens only): fragments with partial schemas, completeness tracked "at the granularity you want to update", an atomic manifest with rebase, and an S3-resident content cache read without duplication

**Claim:**
- **exa-d (2026-01-13).** Modifying data by "rewriting every column on every interaction … would result in significant write amplification". The design therefore tracks "completeness at the granularity you want to update". "Data lives in Lance on S3", as "fragments with partial schemas". A commit races "to commit to the manifest" and is "rebased onto the latest version". Planning diffs "the ideal state" against the actual state.
- **Skeleton (2026-11-05; via 01_A7).** Skeleton names Cosmos (crawl history, ~700B rows, pruning started), Nebula (content cache, "parsed content directly from S3 or S3 Express without having to duplicate the data") and 35 PB of Lance. A key-value store serves "as an index on top of our Lance tables".

**Status:** VERIFIED. exa-d was re-fetched in this row. The Skeleton items cite `01_A7 F15, F20` and `04_A4` row 49, which were verified there.
**Evidence class:** E1
**Evidence:** https://exa.ai/blog/exa-d (§The Storage Layer); `01_A7 F14, F15, F20`; `04_A4` chronology row 49; CL-005, CL-007
**Retrieved:** 2026-11-29T23:14:24Z (exa-d); 01_A7: 2026-11-29T19:32:18Z
**Implication for the spec:** Under Q-21 this confirms the **shape**: versioned columnar tables on object storage are the truth; there is a crawl history table, a randomly accessed content store on object storage, and a KV index over tables. Internals stay first-principles (Q-5). Exa's raw-payload format, tier policy and purge mechanics are **UNKNOWN**.
**Outline delta:** CONFIRMS HD-2 and §3.2 (observation layer, content store).

---

## 2. Interfaces (CT ids produced and consumed)

| Contract | Direction | Semantics owned here |
|---|---|---|
| CT-074 (CT-B3-10) `ObservationCommitted` | **produced** (observation layer) | The committed version range of an observation-table shard. The message carries `(shard, version, fragment ids, row ranges)` plus logical keys (`obs_id`, `url_key`). The table's version log is the replay authority (D3) |
| CT-017 version index | **produced** | `(url_key, t_fetch desc) → {obs_id, payload_ref, flags}`, removal-filtered at read (INV-4). Rebuildable from the observation table (D5) |
| **CT-E1-1 Blob read** (new) | **produced** → H5, C6, E2, D1, Snapshot, K1 | `get(ref) → bytes`, where `ref = {pack_id, offset, length, codec, digest}`. Verifies the digest on read and fails closed. The ref stays valid while the pack generation exists, and is re-resolved by `obs_id` after a move (INV-E1-a) |
| **CT-E1-2 Table cut record** (new; realises "document-table cut `V_n`") | **produced** → G5 (P1), E2, E4, D3, F2 (FC-1), K1 | `{cut_id, table, shard_versions[S], definition_set_digest per shard, t_cut, op_id}`. Fenced and forward-only (INV-12). The only legal way to name a multi-shard snapshot (D6) |
| **CT-E1-3 Table commit operation** (new) | **produced** → E2 (commit authority), E4, E5 | operation ∈ {append, delete-mask, column-patch, rewrite, schema-add, expire, purge}, with `op_id` and committer epoch. Conflict matrix as in D6. The committed-history lookup is by `op_id` (INV-16) |
| **CT-E1-4 Retention root registration** (new) | **produced** → G5 (releases), H2/J (pins), F5/I3 (cursors), K3 (legal holds), K1 (frozen eval cuts) | `register(root_id, kind, refs \| cut_id, expires_at)` and `release(root_id)`. GC never collects a byte reachable from a live root (D9) |
| **CT-E1-5 Purge execution** (new; E5 orchestrates, K3 owns the basis) | **produced** → E5, K3 | `purge(scope keys, basis, purge_id) → receipt{locations purged, verification evidence, t_purged}`. Idempotent on `purge_id` (D10) |
| Content head store (the `C` of the read set) | **produced** → H5 (RM-C), J (pins) | `(url_key) → [(head_epoch, obs_id, content_ref)]`. W1 forward-only CAS. Read at `C` = the newest entry with `head_epoch ≤ C` (D7) |
| CT-071 (CT-B3-07) deny set | consumed | Enforced before any blob or head read on every path. The purge pipeline requires RM1 (suppression) to precede RM2 |
| CT-066 (CT-B3-02) release manifest | consumed | The manifest names `cut_id` and carries the `doc → (obs_id, content_ref)` view. It registers itself as a retention root (CT-E1-4) |
| CT-016 model gateway | consumed (through E2) | The model version is part of a derived column's definition digest, and so of the artifact key (INV-2) |
| CT-064 capacity worksheet | consumed + deltas | §Register deltas lists the new rows |

---

## 3. Data model: logical vs physical

**Rule (refines `14_B3` D1):** logical keys cross versions, regions and rewrites. Physical addresses are valid only inside the version or pack generation that minted them, and every carrier of a physical address also carries the logical key that re-resolves it (**INV-E1-a**).

| Logical store | Logical key | Physical realisation | Physical address and its validity | Owner of the semantics |
|---|---|---|---|---|
| Observation | `obs_id` (128-bit, minted at acceptance, k-sortable by `t_accept`, embeds the shard id) | the `obs` table: S = 64 shard tables by `url_key` prefix × day partitions on `t_accept` | `(shard, version, fragment, offset)`: one table version | E1 (+ C4/C6 producers) |
| Payload (raw bytes) | `digest = SHA-256(decoded body)` within a representation; referenced by `obs_id` | records in payload packs | `{pack_id, offset, length}`: one pack generation | E1 |
| Document version | `(doc_key, obs_id)` + stable row id | the `docs` table: 64 shard tables by H(`doc_key`), two-dimensional fragments | `(shard, version, fragment, offset)` | E1 layout; E2 derivation semantics; D1–D3 columns |
| Parsed content | `(obs_id, extractor artifact_key)` | records in content packs, referenced from `docs.content_ref` | `{pack_id, offset, length}`: one pack generation | E1 (+ D1 producer) |
| Fast-changing doc scalars (tier, quality scores, `last_verified`) | `doc_key` | KV/feature store with versioned exports to the cut | none (KV) | D3, C2 producers; E1 storage rules (D6) |
| Version index (CT-017) | `(url_key, t_fetch)` | KV, derived from `obs` | none (KV) | E1 |
| Content head | `url_key` | KV with a 7-day per-key epoch chain | none | E1 store; the docs pipeline advances it |
| Primary-key index | `doc_key` → `(shard, stable row id, obs_id, content_ref)` | KV | none | E1 |
| Observation dedup keys | `(url_key, profile, g)` · `(vendor, dataset, delivery, record_key, record_version)` · `(feed, partition, seq)` | KV with TTL ≥ the redelivery horizon (7 days) | none | E1 |
| Tombstones and provenance stubs | `obs_id` | stub rows in `obs` (≈ 80 B) | as `obs` | E1 (expiry); K3/E5 (purge basis) |

**Observation row (≈ 400 B, `obs_meta_bytes`):**
- identity: `obs_id`, `source_class` (crawl, user_fetch, vendor, live_feed, agent_job [C3]), `url_key`, `profile`, generation `g` or source position;
- clocks: `t_fetch` / `t_deliver` / `t_event`, `t_accept` (INV-7);
- response: HTTP status, the **parsed** header fields that matter downstream (content type, length, ETag, Last-Modified, robots directives, language, redirect target);
- content identity: `digest`, `payload_ref` or `dedup_of` (the `obs_id` whose payload is reused);
- policy versions (normalisation, robots, extraction profile).

The **full** raw header block sits inside the payload record, so a pointer observation carries no header blob (D4).

**Document row (≈ 3.7 KB without content):**
- `doc_key`, `obs_id`, definition-set digest;
- per derived column: `(value, materialisation_state, artifact_key)`. A valid null is distinct from "not computed" (A6-048; E2 owns the states);
- `content_ref`, metadata, classifications, passage spans;
- the doc vector plus up to 3 passage vectors at fp16 (2 KB each; 1.06 vectors/doc on average);
- simhash.

At 10¹¹ served docs that is **367 TB**, plus ≈ 7.5×10¹⁰ candidate rows of ≈ 0.5 KB (37 TB, TTL 30 days). Content is out of line (D7).

---

## 4. Decisions

### D1 — Two blob populations and versioned tables; nothing else is durable truth

**Decision:**
- Corpus bytes live in exactly two kinds of durable structure:
  - (a) **immutable blob packs**, holding raw payloads and parsed content;
  - (b) **versioned columnar tables**: `obs`, `docs`, and the KE's own tables (F-stream, out of scope here).
- KV stores (version index, heads, primary-key index, dedup keys) are **derived and rebuildable** from (a) and (b), except the content-head epoch chain, which is rebuildable from `obs` + `docs` by replaying W1.
- Queues carry pointers only (HD-2).

**Options considered:**
- (a) blobs + tables;
- (b) everything in a wide-column KV (Bigtable-style: row = URL, versions by crawl time, F8);
- (c) everything in a lakehouse table, blobs inline.

**Why not the others:**
- (b) puts ≈ 0.37 PB of document rows plus 48.9 PB of history on replicated NVMe. The document rows alone are ≈ 1.1 PB of copies, ≈ $0.48M/month at B2's KV node price (`kv_nodes`), against ≈ $8k on object storage.
- (c) makes every point read pay a page per column (F3), and couples blob GC to table compaction.

**Invariant:** INV-1, INV-3 (only committed table versions and registered packs are readable).
**Failure mode:** a KV index diverges from its table. *Mitigation:* every KV has a rebuild job from a named cut, plus a sampled reconciliation check (K2).
**Evidence class:** E5 over E4 (F1–F4, F6–F8); E1 lens (F10).
**Outline delta:** CONFIRMS HD-2.

### D2 — Raw payloads: 64 MiB create-only packs of self-describing, independently compressed records

**Decision:**
- **Pack format.** A payload record is `{magic, format version, obs_id, url_key, digest (SHA-256 of the decoded body), payload kind, codec, raw length, compressed length, header-block length, CRC32C}`, followed by the compressed HTTP header block and the compressed body.
  - Payload kinds: `body`, `rendered_dom`, `vendor_record`, `feed_event`.
  - Each record is an independent compression frame (zstd-class codec; per-dataset dictionaries for vendor and feed records, F9).
  - A pack is the concatenation of records plus a footer index `[(obs_id, offset, length)]` and a pack checksum.
- **Keys and writes.** A pack key is `<hash prefix>/<writer epoch>/<writer id>/<seq>` and is written with `If-None-Match: *` (F4), so no pack is ever overwritten.
- **Writers.** Writers flush at min(64 MiB, 10 s). At 3.1 GB/s this means ≈ 46 packs/s, and with 128 writers a pack fills in 2.8 s.
- **Reads.** One read is one ranged GET plus a digest check (CT-E1-1).
- **Recovery.** Because records are self-describing, a lost index is rebuilt by scanning packs.

**Options considered:**
- (a) packs as above;
- (b) one object per payload;
- (c) native WARC files (gzip members, F6);
- (d) payload bytes inline in the observation table.

**Why not the others:**
- (b) needs 6.1×10⁹ PUT/day = **$0.93M/month** in requests alone. It also creates 1.1×10¹² objects, and every object under 128 KB is untierable and unmonitored (F5): the history would sit in the frequent tier at ≈ $1.03M/month.
- (c) is gzip-only, has text headers with no slot for our identity fields, and gives no gain over (a). WARC stays the export format (D11).
- (d) has the F3 point-read penalty, and its compaction rewrites 48 PB of blobs.

**Invariant:** INV-1. Bytes under an `obs_id` never change; a pack is immutable, and a rewrite creates a new `pack_id`.
**Failure mode:** a writer dies with an open pack. Nothing was committed, the work items redeliver, and the partial upload is never visible (F4). A pack that was uploaded but not committed is an orphan, collected after a grace period (D9).
**Evidence class:** E5 on E4 (F4, F5, F6, F7)
**Implication for the spec:** C4/C6 hand E1 decoded bodies plus headers. A render produces a second record (`rendered_dom`) under the same `obs_id`. K4 should check B2's 44 KB mean for render rows (Open questions).
**Outline delta:** EXTENDS `13_B2` §4.4 ("≈ 47 object PUTs/s at 64 MiB packs").

### D3 — P-OBS realised as a group commit per shard; the table's version log is the outbox; commits are fenced by catalog CAS

**Decision:**
1. A record is appended to an open pack.
2. The pack is PUT, create-only.
3. The shard's **single committer** gathers the observation rows of every durable pack. It checks each row's **dedup key** with a conditional insert into the dedup-key KV, and drops duplicates. It then appends the rows in **one table commit** about every second (≈ 9.1×10⁴ rows per commit at the design point). The commit records the `op_id` and committer epoch.
4. Work items are acked only after the commit.

**The version log is the outbox.** CT-074 is the range of versions `(v_prev, v_now]` of a shard. The notification message is a pointer to that range, not the authority (A6-051): a consumer that misses a message re-reads by version.

**Fencing.** The new version is admitted by a **catalog CAS on (table, expected version, committer epoch)**. A commit from a superseded epoch is rejected by the storage side (`14_B3` F11). Put-if-absent of `version+1` alone would let a zombie that wins the race commit (F1).

**Options considered:**
- (a) per-shard group commit with the version log as the outbox;
- (b) a commit per pack, with a separate outbox table written in the same transaction;
- (c) a log (broker) as the source of truth, with the table as a sink.

**Why not the others:**
- (b) gives ≈ 46 commits/s against one table, with cross-table atomicity that the formats do not provide (F2).
- (c) is Kappa, which HD-2 rejected; a log also cannot serve historical point reads.

**Invariant:**
- INV-1 and INV-16 (a redelivery dedupes on the dedup key; a lost commit response is resolved by an `op_id` lookup, `14_B3` F2 Delta-`txn` pattern);
- INV-12 (fenced, forward-only versions);
- INV-3 (consumers read only committed versions).

**Failure mode:**

| Crash point | Effect | Recovery |
|---|---|---|
| after the PUT, before the commit | orphan bytes | GC after the grace period (D9) |
| after the commit, before the ack | redelivery | dedup key drops the duplicate |
| committer partition | a new committer takes a higher epoch | the old one is fenced at the catalog |

*Alarm:* oldest uncommitted pack age > 30 s (K2).

**Latency:** pack fill ≤ 10 s + PUT ≈ 1 s + commit ≤ 2 s fits inside B2's 30 s commit allocation (`bud_l1_commit`).
**Evidence class:** E5 on E4 (F1, F2, F4); E1 lens (Skeleton's "shared committer", 01_A7 F15)
**Implication for the spec:** E2's commit authority and E4's transport build on CT-E1-3. Neither may commit around the shard committer.
**Outline delta:** REFINES `14_B3` D7 (the outbox is the commit itself).

### D4 — Byte-identical refreshes become pointer observations, deduplicated within the representation; no global digest index at C0

**Decision:**
- **Pointer observations.** When a fetched body's digest equals the representation head's digest, the observation commits with `dedup_of = head obs_id` and **no payload record**, the analogue of a WARC `revisit` (F6). It costs a metadata row only. This is B2's 30% (`identical_refresh_fraction`). No new document version is created and no derivation runs (INV-24).
- **Scope of content addressing.** It is per representation `(url_key, profile)`. `14_B3` D1's "content body, digest, many observations may share one body" holds inside a representation.
- **Deferred.** Cross-URL exact dedup is deferred: D3 (the corpus-selection row) owns serving-level clustering.

**Options considered:**
- (a) per-representation dedup against the head digest;
- (b) a global `digest → payload_ref` index;
- (c) no dedup.

**Why not the others:**
- (b) costs ≈ 1.1×10¹² × 48 B ≈ 53 TB of KV, ≈ +$69k/month at B2's KV price. It would save an unmeasured cross-URL duplicate share: at 5% that is 2.4 PB, ≈ $10–50k/month depending on tier.
- (c) adds 30% of payload rows (≈ 80 TB/day).

**Switch when:** K4 measures cross-URL exact duplicates > ≈ 10% of payload bytes.
**Invariant:** INV-1 (a pointer observation is still a distinct immutable observation); INV-24.
**Failure mode:** an alternating A/B page stores A twice. That is harmless: an extra copy, never a wrong one.
**Evidence class:** E5 on E4 (F6)
**Outline delta:** REFINES `14_B3` D1/D7 ("put-if-absent by digest" means create-only packs + digest equality against the head).

### D5 — The observation table: 64 shards × day partitions, url-sorted after compaction; the version index is a derived KV; stubs after expiry

**Decision:**
- **Partitioning.** `obs` is S = 64 shard tables (by `url_key` prefix), each partitioned by `t_accept` day.
- **Compaction.**
  - Commit-sized files (≈ 36 MB per shard-commit) are compacted within the day into ≈ 1 GiB files sorted by `(url_key, t_fetch)`, a ≈ 2× write amplification on 3.1 TB/day.
  - That leaves ≈ 2,900 files/day and ≈ 5×10⁵ files at 180 days.
  - The metadata structure must share unchanged subtrees across versions, so a commit costs O(changed files) (F2 manifest reuse; Lance fragment-metadata tree, F1).
- **Version index.** CT-017 is a KV keyed `(url_key, t_fetch desc)` at 40 B/entry (43.9 TB), updated by a consumer of CT-074 and rebuildable from the sorted partitions.
- **Expiry.** At payload expiry (D9) the row is compacted to a **provenance stub** `{obs_id, url_key, t_fetch, digest, source_class, status, basis = expiry}` of ≈ 80 B, retained `obs_stub_retention_days` = 400 (≥ KE `revision_retention_days` = 365, so KE evidence keeps resolving, INV-5). That is 0.63 TB/day and ≈ 229 TB over the extra year.

**Options considered:**
- (a) time-partitioned + url-sorted compaction + KV index;
- (b) a url-clustered LSM table only;
- (c) time-partitioned only, scanned for history.

**Why not the others:**
- (b) makes 180-day expiry a full merge instead of partition-scoped work, and turns streaming appends into random writes.
- (c) turns a Snapshot lookup into a scan.

**Invariant:**
- INV-1 (rows are never edited; compaction preserves `obs_id` and payload refs);
- INV-5 (stubs);
- INV-7 (`t_fetch` is the only ordering clock for versions, W1).

**Failure mode:** the version index lags `obs`, so a Snapshot misses a version. *Mitigation:* the index records its applied version, Snapshot reads at that watermark, and lag is a K2 metric.
**Evidence class:** E5 on E4 (F2, F6 Common Crawl's partitioned columnar index)
**Outline delta:** RESOLVES CF-049 and Y2 §9.3 R3 (expiry = a second deletion class that leaves a stub).

### D6 — The document table: two-dimensional, merge-on-read with stable row ids, sharded with a cut record, columns split by change rate

**Decision:**
- **(1) Shape requirement, format-neutral (Q-7).** Adding or replacing one derived column MUST write only that column's bytes plus metadata. Either of two layouts satisfies this:
  - **two-dimensional fragments**: several column files on one row domain (F1 native; F2 Iceberg v4 in development), **preferred**;
  - **vertical partitioning**: one table per column family, co-partitioned and co-sorted by `doc_key` and merge-joined, the **fallback** on any format.
- **(2) Upserts are merge-on-read.** A new document version is appended as a new row; the superseded row gets a deletion-mask bit. The primary-key KV (`doc_key → shard, stable row id, obs_id, content_ref`; ≈ 1.75×10¹¹ × 48 B ≈ 8.4 TB) finds the old row. Rows carry **stable row ids** (F1, F2).
- **(3) Fragment lifecycle.**
  - OPEN: recent, small; derivation stages patch columns.
  - SEALED: every active column is materialised or explicitly null-stated.
  - COMPACTED: merged into ≈ 1 GiB fragments, deletion masks applied.
  - Compaction only touches SEALED fragments, so patch-vs-rewrite conflicts cannot happen by construction. Backfill column patches on COMPACTED fragments hold a per-fragment lease against compaction.
- **(4) Conflict matrix**, enforced by the shard committer as the safety net, after F1:
  - append vs anything: no conflict;
  - delete-mask vs delete-mask: rebase by merging masks;
  - column-patch vs rewrite on the same fragment: retryable;
  - rewrite vs delete-mask: compaction rebases by re-applying the newer masks through stable row ids;
  - schema-add vs append: no conflict (a Project-like operation).
- **(5) Sharding.** S = 64 shard tables by H(`doc_key`). The **cut record** (CT-E1-2) names one version per shard. A document lives in one shard, so a cut needs no cross-shard transaction.
- **(6) Split by change rate.** The 44,643 metadata-only touches/s and the tier and score changes go to the KV/feature store. They are exported into the cut as a narrow versioned column group, never as row rewrites.
- **(7) Compaction trigger.** A COMPACTED fragment is rewritten when its deleted fraction exceeds `docs_compact_dead_frac` = 0.3. At 1.8% churn/day that means every ≈ 17 days, ≈ 15 TB/day rewritten against 6.6 TB/day of new rows: a **write amplification of ≈ 3.3×**, with ≈ 15% mean space overhead. At 0.5 the figures are 2.0× and ≈ 25%.

**"One embedding column changes"** (A6-070's method; 10¹¹ served docs; new fp16 vectors = 217 TB; every option also reads the 350 TB of content as model input):

| Option | Bytes read (other columns) | Bytes written | Metadata ops | Conflicts with live upserts | Monthly storage |
|---|---|---|---|---|---|
| O1 wide files, copy-on-write (Parquet + v1–v3 tables) | 367 TB | 367 TB | replace every data file | every rewritten file vs 20k upserts/s: high retry rate | object storage |
| **O2 two-dimensional fragments (chosen)** | 0 | 217 TB | one column file per fragment | only fragments under concurrent rewrite (leased) | object storage |
| O3 vertical partition (fallback) | 0 | 217 TB | a new table | none in-table; readers merge-join by `doc_key` | object storage |
| O4 wide-column KV | 0 | 217 TB × compaction amplification | per row | low | ≈ $0.48M/month (NVMe ×3) |

**Why not the others:**
- O1 doubles backfill I/O, and a multi-day rewrite contends with 20k upserts/s.
- O4 fails on cost (D1).
- O3 is kept as the fallback: it pays a key join on every read that needs two families.

**Invariant:**
- INV-2 (each column value carries its `artifact_key`; one selected output per key);
- INV-3 (readers address the table only through a cut record);
- INV-11 (a document version is `(doc_key, obs_id)`, and every column of a version derives from that `obs_id`);
- INV-17 (the tier assignment is single-valued per cut);
- INV-E1-a.

**Failure mode:** compaction starves under the delete-mask rate. *Mitigation:* rebase-not-retry for masks, plus a per-shard compaction-debt SLO (deleted fraction p95 ≤ 0.45; small-file count; A6-072). Second failure mode: a backfill patch lands on a re-addressed fragment. *Mitigation:* patches address stable row ids, and the committer rejects a patch whose base version no longer contains the target fragment (A6-047).
**Evidence class:** E5 on E4 (F1, F2, F3); E1 lens (F10, exa-d "partial schemas")
**Implication for the spec:** E2 owns the materialisation states and the planner. G5 consumes cuts. E3's backfill job writes column patches through CT-E1-3.
**Outline delta:** EXTENDS HD-2 (the storage side of "one engine for appends and backfills"). CONFIRMS A6-047, A6-050, A6-070.

### D7 — The content store: content packs referenced from `docs`; served set + heads per region; locators stable across table compaction

**Decision:**
- **Content records.** Parsed content records (markdown + extras, 3.5 KB mean) are written to **content packs** with the same blob primitive as D2. `docs.content_ref` points at them. There is one copy per region, read in two patterns:
  - scans: pack-sequential, for derivations;
  - point reads: one ranged GET, for H5 and RM-C.
- **Write rate.** Content writes are ≈ 20,668/s × 3.5 KB ≈ 72 MB/s, ≈ 1 pack/s.
- **Population per region.** The content of each served document's indexed observation, plus its content-head observation when that one is newer: 350 TB per region (`content_store_region`).
- **Candidates.** Processed but unserved documents keep content in the **home region only**, for `candidate_content_days` = 30 (≈ 210 TB). In a read region such a URL has no `c`, so Contents falls through to B1 D10 row 2 (live fetch), which the contract permits.
- **Releases.** A release's `doc → (obs_id, content_ref)` view refers to immutable packs, so **docs-table compaction never invalidates a release's locators**.
- **Content heads.** The KV keeps a 7-day per-key epoch chain. Head epochs group-commit about every second, and `C` in the read set is a head epoch. Advances are forward-only by W1 (`14_B3` D7).
- **Keys and cache.** Pack keys carry a hash prefix (≥ 256 prefixes against the 11k GET/s per-prefix ceiling, F4). The cache follows B2 D10 (5% NVMe, 80% hits), keyed by `(obs_id, extractor artifact)` (B2 D10 invariant).

**Options considered:**
- (a) content packs + refs;
- (b) content as a column of `docs`, read through page-level random access (F3; Exa's Nebula is a Lance table, F10);
- (c) a separate KV for content.

**Why not the others:**
- (b) works with a random-access file format and cached footers, but couples content locators to table compaction: locators would have to be re-resolved or held in a fragment-reuse map for 7-day pins.
- (c) puts 350 TB on NVMe per region.

**Switch to (b) when:** the chosen table format offers stable row ids in indices (F1 says that work is "in progress") and K1 shows page-read amplification ≤ 2× on 3.5 KB records.
**Invariant:**
- INV-11 (hydration reads the indexed observation by an immutable ref, `14_B3` D7);
- INV-10 (read regions hold only replicated packs; no cross-region fallback);
- INV-4 (the deny set is checked before the GET).

**Failure mode:** a read region activates a release before its content packs arrive. *Mitigation:* G5's P3 readiness requires every `content_ref` in the release's delta to be readable in-region. That puts pack copying on the activation path: ≈ 1 pack/s per region at ≥ 1 Gbit/s, which fits the 60 s activation budget.
**Evidence class:** E5 on E4 (F3, F4, F7); E1 lens (F10)
**Outline delta:** REFINES `13_B2` D10 (packing = content packs; the cache key is the content version). EXTENDS Y2 §9.3 R2: content transport is object replication of immutable packs, independent of the index transport G5 chooses.

### D8 — Storage tiers and classes: standard for 30 days, an instant-retrieval archive class by explicit lifecycle for days 30–180, no auto-tiering for packs

**Decision:**

| Tier | Medium / class | Holds | Size (design point) | Monthly cost (list) | Read latency class |
|---|---|---|---|---|---|
| S0 serving (G owns) | RAM + NVMe | index codes, postings, T0 rescoring vectors | 230.5 TB RAM, 947 TB NVMe | in `cost_index_fleet` | µs–ms |
| S1 content cache | NVMe/RAM | 5% of the content store, per region | 17.5 TB/region | B2 D10 | ms |
| S2 KV | NVMe × 3 | version index 43.9 TB · PK index 8.4 TB · heads ≈ 2 TB · dedup keys ≈ 2.2 TB | ≈ 57 TB/copy (+ B2's frontier/simhash/features) | ≈ $73k (extends `kv_nodes`) | ms |
| S3 standard object | standard | payload packs ≤ 30 days (8.15 PB), `obs` (565 TB + stubs), `docs` (≈ 0.4 PB), content packs (350 TB/region + 210 TB candidates), vendor raw (36 TB) | ≈ 10.4 PB | ≈ $0.22M | tens of ms |
| S4 instant archive | GIR-class: 90-day min, per-GB retrieval | payload packs 30–180 days | 40.7 PB | $163k storage + read fees | tens to hundreds of ms |
| S5 restore-required archive | (not used at C0) | optional external-archive imports, legal-hold exports | — | — | minutes–hours |

**Read fees** at the hypothetical 50 Snapshot QPS: 2,500 payload reads/s, of which ≈ 5/6 fall in S4 if `snapshotAsOf` is uniform over 180 days. That is 5.5×10⁹ GET/month: **≈ $55k in GETs + ≈ $7k in retrieval**. Transitions add ≈ 4×10⁶ packs/day × $0.02/1,000 ≈ $2.4k/month.

**Options considered for days 30–180**, monthly, at 50 Snapshot QPS:

| Option | Storage | Read fees | Total |
|---|---|---|---|
| standard | $855k | ≈ $2k | ≈ $857k |
| Standard-IA | $509k | ≈ $8k | ≈ $517k |
| **GIR (chosen)** | $163k | ≈ $62k | ≈ $225k |
| Intelligent-Tiering | see below | none | ≈ standard |

**Why not IT:**
- 5.5×10⁹ random reads/month over ≈ 6×10⁸ cold packs means about 9 accesses per pack per month.
- Every accessed pack returns to the Frequent tier, so IT degenerates to ≈ standard pricing.
- Even with zero access, IT's 30→90-day IA band gives ≈ $473k, not B2's $335k (F5).

**Why GIR over Standard-IA:** GIR's extra read cost overtakes Standard-IA's storage premium only above ≈ **320 Snapshot QPS**. That is the **switch condition**: switch to Standard-IA there.

**Re-derivation from raw.** A full re-parse of the 30–180-day band now costs **≈ $1.2M in retrieval fees** (40.7 PB × $0.03). E5 must scope reprocessing by lineage (affected set, head observations first) and price any whole-history pass as an operator-approved event.

**Deliberately not at C0:** host-clustered block recompression of cold packs. F8's 10:1 vs 3–4:1 suggests ≈ 2× on S4, saving ≈ $80k/month. But a point read would then retrieve a whole block (≈ 10× the bytes at ≈ 0.5 MiB blocks), which adds ≈ $65k/month of retrieval at 50 QPS. Adopt only when K4 measures a ratio gain ≥ 1.5× with ≤ 128 KiB blocks on a 10⁷-record sample.

**Invariant:** none weakened. Tiering changes the cost and latency class, never the bytes (INV-1). A tier move is a lifecycle transition of the same object, or a create-only rewrite.
**Failure mode:** Snapshot or eval QPS grows 10×, and S4 read fees pass $600k/month. *Mitigation:* a K4 read-fee alarm per QPS band and the switch condition above.
**Evidence class:** E5 on E4 (F5, F7 f4's hot/warm age cutoff, F8)
**Implication for the spec:** a new worksheet row `snapshot_qps`, GIR read prices, and a change of cold-class mechanism (REQ-E1-14).
**Outline delta:** CORRECTS `13_B2` D6 and F8 (cold-class mechanism; unmodelled read fees). EXTENDS meta-plan §5 (memory hierarchy).

### D9 — Retention and garbage collection: mark-and-sweep from registered roots, generational carry-forward, short table-version retention

**Decision:**
- **Roots (CT-E1-4):**
  - observation rows within payload retention (180 days), including pointer observations' `dedup_of` targets;
  - content heads;
  - retained releases and their `content_ref`s (hot ≈ 15 min; pins 7 days);
  - KE and job cursors (only where they hold refs);
  - legal holds;
  - K1 frozen eval cuts;
  - in-flight builds and backfills holding a cut.
- **Payload packs.** A daily mark over the `payload_ref` column of `obs` within retention reads ≈ 22 TB of a 16 B column. Then:
  - a pack with no live records is deleted after a safety delay of ≥ 48 h (A6-053);
  - a pack whose live fraction is < 0.5 at or after day 180 is rewritten by **carrying the live records forward** into long-lived "survivor" packs in S4. Records that outlive 180 days (stable pages referenced by pointer observations, heads of rarely refreshed documents) are likely to keep surviving, so the second generation is rewritten rarely;
  - a pack held by a retained release's physical ref is **not** rewritten until that root expires (≤ 7 days). Purge is the exception (D10).
- **Content packs.** The same rule, roots = `docs` rows in retained cuts + heads + release refs. Churn of 1.8% of rows/day gives ≈ 3.6% of content bytes/day copied at a 0.5 threshold.
- **Table versions.** Fine-grained versions are kept `table_version_retention_h` = 24 h. Beyond that, only versions named by a retained cut record. Pins never hold table versions alive, because hydration resolves through immutable refs (D7).
- **INV-1 as amended (R3, Q-38 C3).** An observation's payload may be dropped by **policy expiry**. The row becomes a stub (D5), and expiry never takes a rooted payload.

**Options considered:**
- (a) mark-and-sweep with roots and generational carry-forward;
- (b) drop whole day partitions at 180 days;
- (c) reference counting per record.

**Why not the others:**
- (b) breaks pointer observations and long-lived heads (dangling refs) and violates `14_B3` D7's retention rule.
- (c) needs a count update on every commit across 10¹² records, with no repair story after a lost decrement.

**Invariant:** INV-1 (amended), INV-4 (a purge overrides roots), INV-5 (stubs), INV-11 (hydration never misses for a retained release).
**Failure mode:** a lost root (a release not registered) makes GC delete live bytes, so hydration misses. *Mitigation:*
- the safety delay;
- GC refuses to run if the root registry's freshness watermark is older than the delay;
- a hydration miss on a non-suppressed observation is a K2 integrity alarm and returns `CONTENT_UNAVAILABLE` (`14_B3` D7; B1 D15).

**Evidence class:** E5 on E4 (F7 compaction; F2 snapshot expiry); A6-053 (DI-078)
**Outline delta:** CONFIRMS A6-053. REFINES `14_B3` D7 (retention rule → root registry).

### D10 — Purge execution: suppress first, then logical delete, batched pack rewrite, snapshot expiry, vacuum, verify every copy

**Decision.** CT-E1-5, for a `purge_id`, with scope resolved by K3 to `obs_id`s and digests:
1. **Precondition.** RM1 suppression is active, so no reader returns the item (INV-4).
2. **Logical delete.** In one commit per affected shard: write purge tombstones `{obs_id, hashed scope key, basis, t_purged}`, delete-mask the rows, remove the version-index and head entries, and remove `docs` rows and content refs.
3. **Rewrite packs.** Each affected payload or content pack is rewritten **once per purge cycle**, however many purged records it holds. In S3 the survivors are copied server-side by byte range (F4; parts ≥ 5 MiB, last part any size). In S4 the pack is re-encoded where a range copy is not available. The old `pack_id` is deleted. A forwarding entry `(old pack, offset) → new ref` is kept until every retained root holding the old ref expires (≤ 7 days), like Lance's fragment-reuse idea (F1).
4. **Expire** every table version that still references the purged rows, then vacuum (`14_B3` D11 §9).
5. **Cover every copy class:**
   - regional content packs;
   - candidate content;
   - content caches (invalidated in step 2);
   - KV replicas;
   - exports;
   - any object-store versioning or soft-delete retention, whose non-current retention must be ≤ 7 days;
   - backups, which expire within RM2 or are filtered on restore.
6. **Verify.** Re-read the new packs' footers and the table versions, confirm that neither the `obs_id` nor the digest is present, and emit a receipt.

**Budget at the hypothetical 10⁷ records/month:**
- ≤ 10⁷ packs rewritten (1.4% of 7.2×10⁸), ≈ 671 TB copied server-side per month;
- requests ≈ $0.2–0.6k;
- S4 retrieval on re-encoded packs ≤ ≈ $20k;
- early-deletion proration ≤ ≈ $8k;
- all within RM2 ≤ 30 days.

**Options considered:**
- (a) batched rewrite;
- (b) crypto-erasure: per-key encryption with key deletion (f4, F7);
- (c) rewrite on every purge request.

**Why not (b) at C0:**
- Key granularity must equal the smallest purge scope (a URL). That means ≈ 4.5×10¹¹ keys (≈ 21 TB of key store), whose own backups then need purging.
- (b)'s real advantage is backups and exports without restore filtering. It is the **evolution path**: per-(host, month) keys for host-scope erasures, with rewrites for URL scope.

**Why not (c):** a 64 MiB copy per request, unbatched.
**Invariant:**
- INV-4 (the RM1-before-RM2 ordering; tombstones survive compaction and replay);
- **INV-E1-b (proposed):** every location class that can hold observation bytes is enumerated in the purge receipt, and an unenumerated copy class fails the purge verification test.

**Failure mode:** a copy outside the enumerated classes (an ad-hoc export, a debugging dump) survives. *Mitigation:* a registry of copy classes; a write path that creates a new class without registering it fails a static check (K3).
**Evidence class:** E5 on E4 (F2, F4, F5, F7); `14_B3` D11
**Implication for the spec:** E5 orchestrates, K3 owns bases and clocks, and E1 provides the primitive and the receipt.
**Outline delta:** EXTENDS `14_B3` D11 §9 (purge of packs and every copy class).

### D11 — Regions, disaster recovery and interchange

**Decision:**
- **(1) Home region** (HD-10) holds all of: packs, `obs`, `docs`, the KVs and the version index. **Read regions** hold content packs for the served set, content heads for the served set, and their caches. Copying is by immutable object (D7).
- **(2) Snapshot (C2) is served from the home region only.** A read-region request gets a region-capability error that B1 names. Replicating history would cost ≈ 48.9 PB plus ≈ $165k/month of transfer (q-candidate 2).
- **(3) Disaster recovery.** The DR copy covers metadata (`obs`, `docs`, cut records, KV rebuild inputs) and the served set's content packs (≈ 1 PB). **Raw payload history is not replicated cross-region at C0.** It relies on in-region multi-zone durability and can be re-acquired going forward. Snapshot is C2 (q-candidate 1).
- **(4) Interchange.** WARC 1.1 with per-record gzip and revisit records (F6) is the **export and import** format: eval sets (K1), legal-hold exports, and imports of external archives into the version index as `source_class = external_archive` (`external_archive_versions`, B2; the ">400B snapshots spanning 2 decades" population, CF-015). It is never the native store (D2).

**Options considered:**
- (a) as above;
- (b) full history in every region;
- (c) WARC as the native format.

**Why not the others:** (b) roughly doubles object storage for a C2 surface in one region. (c) is rejected in D2.
**Invariant:** INV-10 (no read-region fallback to home-region bytes), INV-4 (imported archives enter through the deny set like any source).
**Failure mode:** the home region is lost. The read regions keep serving the last activated release, writes stop (HD-10), and Snapshot is unavailable until the region recovers.
**Evidence class:** E5 on E4 (F4, F6); E1 (CL-030, CL-041: EU serves Search and Contents with no US fallback)
**Outline delta:** EXTENDS HD-10.

---

## 5. Deep dives (mechanism → invariant → decision)

**5.1 Why the commit point is a table version, not a message.**
- *Mechanism:* object stores are atomic per key only (F4), and the table formats give one atomic pointer swap (F2). The only multi-row atomic act available is a table commit.
- *Invariant:* "metadata + outbox in one commit" (P-OBS) is satisfied without cross-table atomicity if the outbox *is* the commit (INV-3, INV-16).
- *Decision:* D3. Queues are a latency optimisation. A consumer that falls behind, or a lost notification, is repaired by reading versions `(v_prev, v_now]`. An empty queue never proves completeness (A6-051).

**5.2 Why physical addresses need versions** (the A6-047 trap).
- *Mechanism:* compaction moves rows (F1 row addresses; F2 fresh vs stable Row IDs). A column patch computed against `(fragment 17, offsets 0..2047)` at version v is wrong after fragment 17 is rewritten at v+1.
- *Invariant:* INV-E1-a.
- *Decision:* D6 seals before compacting and leases backfilled fragments. Patches address stable row ids. D7 keeps the serving path off table addresses altogether.

**5.3 Why the cold tier is priced by reads, not bytes.**
- *Mechanism:* GIR-class storage is 5× cheaper than standard but charges 25× standard's GET price plus $0.03/GB. Auto-tiering keys on consecutive days without access (F5).
- *Invariant:* none at stake; cost only.
- *Decision:* D8. At 50 Snapshot QPS the cold band costs $225k/month, not B2's $163k, and Intelligent-Tiering would cost ≈ 3.8× that. A re-parse of history is a $1.2M event, so E5's affected-set discovery is a cost control, not just hygiene.

**5.4 Why expiry needs stubs.**
- *Mechanism:* KE claims (`claim_id` includes the source `obs_id`) and revisions are retained 365 days, longer than payloads (180 days).
- *Invariant:* INV-5 requires every claim to resolve to an observation.
- *Decision:* D5 and D9. The resolution target outlives its bytes as a stub: URL, fetch time and digest, which is enough to cite and to re-fetch. That is the second deletion class Q-38 C3 admitted.

---

## 6. Trade-offs and alternatives (by mechanism; Exa labelled)

| Concern | Compared options (mechanism) | Chosen | Exa (label, date) |
|---|---|---|---|
| Table format | Iceberg v3 (atomic metadata swap, DVs, `_row_id`; v4 column files in development) · Delta (serial log, DVs, stable Row IDs, change data files) · Lance (fragments × column files, deletion files, stable row ids, conflict matrix, put-if-not-exists or an external manifest store) · wide-column KV (Bigtable model) | the **requirements** of D6: two-dimensional or vertically partitioned, merge-on-read, stable ids, fenced commits, structural sharing. X3 picks the technology | **DISCLOSED** (exa-d, 2026-01-13; Skeleton, 2026-11-05): Lance on S3, fragments with partial schemas, manifest rebase, 35 PB |
| File format | Parquet (row groups 512 MB–1 GB, page index → one page per column per lookup) · Lance file (no row groups, random-access encodings) | the scan format is X3's call; point reads avoid file formats (D7) | **DISCLOSED**: Nebula is a Lance table served from S3/S3 Express (01_A7 F20) |
| Raw archive | per-object · WARC (gzip members + CDX/columnar index) · Haystack-style packs + external index | packs (D2); WARC for interchange (D11) | **UNKNOWN** (Cosmos's row format is not disclosed) |
| Dedup | per-representation digest · global digest index · none | per-representation (D4) | **DISCLOSED**: per-page simhash decides re-embed (CL-060) — change detection, not storage dedup |
| Cold tier | standard · Standard-IA · GIR-class · auto-tiering · restore-required archive | GIR-class by explicit lifecycle (D8) | **DISCLOSED**: S3 Express for low latency (04_A4 #49); history tiering **UNKNOWN** |
| Purge | batched rewrite · crypto-erasure (f4) · per-request rewrite | batched rewrite; crypto-erasure as the evolution (D10) | **UNKNOWN** |
| Index over tables | KV primary-key index · format merge-insert by scan | KV (D6) | **DISCLOSED**: DynamoDB "as an index on top of our Lance tables" (04_A4 #49; state-store conflict CF-002) |

---

## 7. Failure modes and drills

| Drill | A naïve system shows | Design response | Invariant |
|---|---|---|---|
| Kill a pack writer mid-upload; kill the committer after a PUT | lost observations, or duplicates | nothing visible until commit; redelivery deduped by dedup key; orphan GC | INV-1, INV-16 |
| Partition the old committer, start a new one | two version-`v+1` manifests; a zombie commit wins | catalog CAS on epoch rejects the zombie | INV-12 |
| Lose the commit response, retry | a double append | `op_id` lookup in committed history | INV-16 |
| Compact fragment 17 while a backfill patches it | misaligned vectors (A6-047) | SEALED-only compaction; lease; stable row ids; committer rejects a stale base | INV-2, INV-E1-a |
| Expire day 180 while pointer observations reference day-10 payloads | dangling refs; hydration misses | mark from roots; carry-forward; safety delay | INV-1 (amended), INV-11 |
| Drop a root registration for a pinned release | GC deletes pinned content | GC halts when the root-registry watermark is stale; integrity alarm | INV-11, INV-8 |
| Purge a URL whose payloads are in 30 packs, one in S4, with a copy in the EU content store and a 3-day-old export | bytes survive in some copy | receipt over every copy class; versioning non-current retention ≤ 7 days; verification fails on an unenumerated class | INV-4, INV-E1-b |
| Flip a bit in a cold pack | silent corruption served | digest check on every read (CT-E1-1); sampled re-verification sweep | INV-1 |
| Snapshot QPS ×10 | the cold-band bill jumps ≈ $0.5M/month | K4 read-fee alarm; switch to Standard-IA above ≈ 320 QPS | — |
| Hot prefix: 37k content GET/s on one prefix | 503 throttling | ≥ 256 hash prefixes (F4) | — |
| Read region activates before its content packs arrive | `CONTENT_UNAVAILABLE` storm | P3 readiness includes content readability in-region | INV-10, INV-11 |

---

## 8. Evolution (v0 → design point)

| Stage | Storage shape | What deliberately does not change |
|---|---|---|
| **v0** (5×10⁶ served; 260 GB history; `13_B2` §6) | one host; S = 1 shard per table; packs on a local or single bucket; KVs embedded; no tiering; GC and purge run as the same code paths at small scale | the logical model, CT-E1-1…5, the record format, P-OBS order, stubs |
| **C0 at scale** | S = 64; group commit; catalog-fenced commits; S4 lifecycle; root registry; batched purge | the same contracts; v0 data migrates by re-sharding cuts |
| **C2** | full version index + Snapshot (home region); read-region content copying; 7-day pins via the root registry; external archive import | Snapshot stays home-region-only unless q-candidate 2 flips |
| **Measured evolutions** | host-clustered cold recompression (D8 gate); a global digest index (D4 gate); crypto-erasure for host-scope purges and backups (D10); content as a table column (D7 gate) | INV-1 bytes-never-change; addressing by logical key |

---

## 9. Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (`01_A7 F20`, event 2026-11-05): a crawl-history table (~700B rows, pruning started), a content cache that is a Lance table read from S3/S3 Express "without having to duplicate the data", and 35 PB of Lance.
> - **DISCLOSED** (exa-d blog, 2026-01-13): fragments with partial schemas, and completeness tracked "at the granularity you want to update".
> - **UNKNOWN:** the raw-payload format, the cold-tier policy, purge mechanics.

---

## Open questions

1. **Snapshot and eval read load is unmeasured.** D8's tier choice flips at ≈ 320 Snapshot QPS. Hedge: GIR now, a K4 read-fee alarm, and the Standard-IA switch. B2 should add `snapshot_qps` (50, E5) to the worksheet.
2. **Purge volume is hypothetical** (10⁷ records/month). D10's budget scales linearly with packs touched. K3 should estimate it from legal and owner-request rates.
3. **Render payload size.** B2's 44 KB mean may not cover `rendered_dom` records (renders are 52% of inbound bytes). K4/C5 should check.
4. **Intelligent-Tiering minimum-duration divergence** (F5): the docs table says none, the price list carries a 30-day proration line. Not load-bearing now that D8 rejects IT; K4 should note it.
5. **Table format choice** (X3): D6 states requirements. The preferred two-dimensional layout is native in one compared format and in development in another (F1, F2).
6. **Candidate content retention** (30 days, home region only) sets how often Contents live-fetches unserved URLs. H5/C6 should measure the row-2 rate.
7. **INV numbering.** INV-E1-a and INV-E1-b are proposed for X2.
8. **q-candidate 1:** a cross-region DR copy of the raw crawl history (≈ +48.9 PB, ≈ +$165k/month of transfer plus storage). Recommendation: **no** at C0.
9. **q-candidate 2:** Snapshot availability in read regions. Recommendation: **home-region only** at C2, with a region-capability error elsewhere.

## Spec requirements emitted

1. **REQ-E1-01 (MUST)** Raw payloads are stored as records in immutable, create-only packs (target 64 MiB). Each record is self-describing (`obs_id`, `url_key`, digest, kind, codec, lengths, CRC) and independently decodable. *Acceptance:* a pack rebuilt from a scan reproduces its footer index; an overwrite attempt on an existing pack key fails.
2. **REQ-E1-02 (MUST)** Every blob read verifies the digest (body) or CRC (record) and fails closed on mismatch. *Acceptance:* a flipped-bit fixture returns an integrity error, never bytes.
3. **REQ-E1-03 (MUST)** P-OBS order: pack durable → one shard commit (rows + `op_id` + epoch) → ack. The dedup key is checked inside the commit path. *Acceptance:* crash injection at each boundary yields no lost and no duplicate observations (INV-16).
4. **REQ-E1-04 (MUST)** Table commits are admitted only through a CAS that validates the committer epoch. *Acceptance:* a zombie-committer test is rejected.
5. **REQ-E1-05 (MUST)** CT-074 consumers can enumerate exactly the rows committed in `(v_prev, v_now]` from table metadata. Queue loss never loses an observation. *Acceptance:* drop every notification and confirm consumers catch up from versions.
6. **REQ-E1-06 (MUST)** A byte-identical refresh commits a pointer observation (`dedup_of`) with no payload record and no new document version. *Acceptance:* refresh with identical bytes → zero payload bytes written and zero derivations (INV-24).
7. **REQ-E1-07 (MUST)** Adding or replacing one derived column writes only that column's bytes plus metadata. *Acceptance:* on a fixture table, the bytes written for an embedding backfill are ≤ 1.1 × the size of the new column.
8. **REQ-E1-08 (MUST)** Document rows carry stable row ids. Column patches address stable ids or a base version that still contains the target fragment, and the committer rejects stale-base patches. *Acceptance:* compaction concurrent with a backfill yields correct alignment, verified by artifact keys.
9. **REQ-E1-09 (MUST)** Multi-shard snapshots are named only by a fenced, forward-only cut record (CT-E1-2). *Acceptance:* G5 builds from cut ids only; reading a non-cut shard version is a static-check failure.
10. **REQ-E1-10 (MUST)** Hydration and RM-C reads resolve through immutable content refs. Table compaction never invalidates a retained release's refs. *Acceptance:* compact every `docs` shard during a pinned replay; the content is identical.
11. **REQ-E1-11 (MUST)** Physical addresses (table, fragment, offset, pack) are carried only together with their validity scope (version or pack generation) and the logical key (INV-E1-a). *Acceptance:* contract lint over CT-074, CT-066, CT-E1-1.
12. **REQ-E1-12 (MUST)** GC collects only bytes unreachable from registered roots (CT-E1-4), after a safety delay ≥ 48 h, and halts when the root registry is staler than the delay. *Acceptance:* a stale-registry test halts GC; a drop-root test raises the integrity alarm.
13. **REQ-E1-13 (MUST)** Policy expiry compacts an observation to a provenance stub retained ≥ `obs_stub_retention_days` (400) and never expires a rooted payload. *Acceptance:* a KE claim older than 180 days resolves to a stub (INV-5).
14. **REQ-E1-14 (MUST)** Payload packs older than `history_hot_days` move to an instant-retrieval archive class by explicit lifecycle, not by access-driven auto-tiering. Worksheet rows `snapshot_qps` and the GIR GET and retrieval prices are added, and `cost_history` includes read fees. *Acceptance:* `capacity.py --check` shows the read-fee line; a lifecycle configuration test.
15. **REQ-E1-15 (MUST)** Purge (CT-E1-5) runs only after RM1 suppression. It rewrites each affected pack at most once per cycle, expires the referencing table versions, enumerates every copy class in a receipt, and verifies absence. *Acceptance:* the remove-then-read matrix plus a receipt that lists regional content, candidate content, caches, KV, exports, versioning and backups (INV-4, INV-E1-b).
16. **REQ-E1-16 (MUST)** Object-store versioning or soft-delete retention of non-current objects is ≤ 7 days on every bucket that holds observation bytes. *Acceptance:* a configuration audit.
17. **REQ-E1-17 (MUST)** Read regions hold only replicated content packs and heads for the served set. A release activates in a region only when every content ref in its delta is readable there. *Acceptance:* the P3 readiness test with a delayed pack copy (INV-10).
18. **REQ-E1-18 (SHOULD)** Pack keys are spread over ≥ 256 hash prefixes. *Acceptance:* a load test at 2× `content_gets_per_s` without throttling.
19. **REQ-E1-19 (SHOULD)** Fast-changing per-document scalars (tier, scores, `last_verified`) live outside the heavy document rows and enter cuts as a versioned narrow column group. *Acceptance:* the 44,643/s metadata-only touches rewrite no document fragment.
20. **REQ-E1-20 (SHOULD)** WARC 1.1 export and import exist for eval sets, legal-hold exports and external archives, mapping identical payloads to `revisit` records. *Acceptance:* round-trip a fixture and preserve digests.
21. **REQ-E1-21 (MAY)** Host-clustered block recompression of cold packs, enabled only after a measured ratio gain ≥ 1.5× at ≤ 128 KiB blocks on a 10⁷-record sample. *Acceptance:* the K4 experiment report.
22. **REQ-E1-22 (MUST)** v0 implements the same logical model, record format and CT-E1-1…5 with S = 1. *Acceptance:* the X4 v0 stage passes the REQ-E1-01…15 tests.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- Lance Table Format · spec · lance.org · E4 · rolling · 2026-11-29T23:10:03Z · https://lance.org/format/table/ · read
- Lance Transactions (conflict resolution) · spec · lance.org · E4 · rolling · 2026-11-29T23:10:03Z · https://lance.org/format/table/transaction/ · read
- Lance File Format · spec · lance.org · E4 · rolling · 2026-11-29T23:10:03Z · https://lance.org/format/file/ · read
- Lance Row ID & Lineage · spec · lance.org · E4 · rolling · 2026-11-29T23:10:03Z · https://lance.org/format/table/row_id_lineage/ · read
- Lance Data Evolution guide · docs · lance.org · E4 · rolling · 2026-11-29T23:10:03Z · https://lance.org/guide/data_evolution/ · read
- Lance Object Store guide · docs · lance.org · E4 · rolling · 2026-11-29T23:10:03Z · https://lance.org/guide/object_store/ · read
- Lance Distributed Write guide · docs · lance.org · E4 · rolling · 2026-11-29T23:19:24Z · https://lance.org/guide/distributed_write/ · read
- Apache Iceberg Table Spec (v1–v4) · spec · iceberg.apache.org · E4 · rolling · 2026-11-29T23:10:03Z · https://iceberg.apache.org/spec/ · read
- Delta Transaction Log Protocol · spec · github.com/delta-io · E4 · rolling · 2026-11-29T23:10:03Z · https://raw.githubusercontent.com/delta-io/delta/master/PROTOCOL.md · read
- Parquet File Format · docs · parquet.apache.org · E4 · 2026-11-07 (last modified) · 2026-11-29T23:10:03Z · https://parquet.apache.org/docs/file-format/ · read
- Parquet Page Index · docs · parquet.apache.org · E4 · rolling · 2026-11-29T23:10:03Z · https://parquet.apache.org/docs/file-format/pageindex/ · read
- Parquet Configurations · docs · parquet.apache.org · E4 · 2026-11-24 (last modified) · 2026-11-29T23:11:22Z · https://parquet.apache.org/docs/file-format/configurations/ · read
- WARC File Format 1.1 · standard · iipc.github.io · E4 · 2017 (ISO 28500:2017 lineage) · 2026-11-29T23:10:03Z · https://iipc.github.io/warc-specifications/specifications/warc-format/warc-1.1/ · read
- Common Crawl Get Started · docs · commoncrawl.org · E4 · rolling · 2026-11-29T23:10:03Z · https://commoncrawl.org/get-started · read
- Common Crawl URL (columnar) Index · docs · commoncrawl.org · E4 · rolling · 2026-11-29T23:11:41Z · https://commoncrawl.org/columnar-index · read
- Amazon S3 User Guide: What is S3 (consistency) · docs · aws · E4 · rolling · 2026-11-29T23:11:56Z · https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html · read
- S3 conditional writes · docs · aws · E4 · rolling · 2026-11-29T23:11:56Z · https://docs.aws.amazon.com/AmazonS3/latest/userguide/conditional-writes.html · read
- S3 storage classes · docs · aws · E4 · rolling · 2026-11-29T23:11:56Z · https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html · read
- S3 Intelligent-Tiering overview · docs · aws · E4 · rolling · 2026-11-29T23:11:56Z · https://docs.aws.amazon.com/AmazonS3/latest/userguide/intelligent-tiering-overview.html · read
- S3 lifecycle transition considerations · docs · aws · E4 · rolling · 2026-11-29T23:11:56Z · https://docs.aws.amazon.com/AmazonS3/latest/userguide/lifecycle-transition-general-considerations.html · read
- S3 UploadPartCopy API · docs · aws · E4 · rolling · 2026-11-29T23:11:56Z · https://docs.aws.amazon.com/AmazonS3/latest/API/API_UploadPartCopy.html · read
- S3 multipart limits (qfacts) · docs · aws · E4 · rolling · 2026-11-29T23:11:56Z · https://docs.aws.amazon.com/AmazonS3/latest/userguide/qfacts.html · read
- S3 performance design patterns · docs · aws · E4 · rolling · 2026-11-29T23:11:57Z · https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance.html · read
- AWS S3 price list (us-east-1) · price list · aws · E4 · 2026-11-29T21:33:00Z · 2026-11-29T23:12:36Z · https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-east-1/index.json · read
- Bigtable: A Distributed Storage System for Structured Data · paper (OSDI 2006) · research.google · E4 · 2006 · 2026-11-29T23:13:06Z · https://static.googleusercontent.com/media/research.google.com/en//archive/bigtable-osdi06.pdf · read
- Finding a needle in Haystack · paper (OSDI 2010) · usenix.org · E4 · 2010 · 2026-11-29T23:13:06Z · https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Beaver.pdf · read
- f4: Facebook's Warm BLOB Storage System · paper (OSDI 2014) · usenix.org · E4 · 2014 · 2026-11-29T23:13:07Z · https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-muralidhar.pdf · read
- Zstandard README · docs · github.com/facebook · E4 · rolling · 2026-11-29T23:14:38Z · https://raw.githubusercontent.com/facebook/zstd/dev/README.md · read
- zstd(1) manual · docs · github.com/facebook · E4 · rolling · 2026-11-29T23:14:38Z · https://raw.githubusercontent.com/facebook/zstd/dev/programs/zstd.1.md · read
- exa-d (Exa blog) · first-party post · exa.ai · E1 · 2026-01-13 · 2026-11-29T23:14:24Z · https://exa.ai/blog/exa-d · read (re-fetch of S-0xx; see 01_A7 F14)

### Claims (load-bearing; provisional ids)

- E1-CL-1 · Lance fragments hold multiple column files; columns can be added or backfilled without rewriting the table; deletion files; row addresses change on compaction, stable row ids do not · E4 · table format · rolling · VERIFIED · Lance table/row-id specs. **Promotes** CL-166, CL-167, CL-170 (A2-116, A2-117, A2-120)
- E1-CL-2 · Lance concurrent commits need put-if-not-exists (`If-None-Match: *` on S3) or a shared commit lock; distributed writers commit collected fragment metadata in one operation · E4 · commit protocol · VERIFIED · Lance object-store and distributed-write guides. **Promotes** CL-169, CL-172 (A2-119, A2-122)
- E1-CL-3 · In Lance, Merge (general, can add columns) retryably conflicts with Append; Project (drop/rename) does not · E4 · concurrency · PARTIALLY VERIFIES CL-171 (A2-121)
- E1-CL-4 · S3 updates are atomic per key; concurrent PUTs are last-writer-wins; no locking · E4 · object storage · VERIFIED · **promotes** CL-173 (A2-123)
- E1-CL-5 · Iceberg v4 adds column files and column updates; v4 is under active development and not formally adopted; v3 has DVs and mandatory row lineage · E4 · table format · 2026-11-29 · VERIFIED · Iceberg spec
- E1-CL-6 · Intelligent-Tiering moves objects by consecutive days without access (30 → IA, 90 → Archive Instant Access), and access returns them to Frequent; objects < 128 KB are never tiered · E4 · storage classes · VERIFIED · S3 docs
- E1-CL-7 · GIR: $0.004/GB-month, $0.03/GB retrieved, $0.1 per 10k GET, 90-day minimum · E4 · price · 2026-11-29 · VERIFIED · price list
- E1-CL-8 · Webtable host-clustered two-pass compression achieved 10:1 vs gzip 3–4:1 on HTML (one version per doc) · E4 · compression · 2006 · VERIFIED · Bigtable paper
- E1-CL-9 · f4 logically deletes warm BLOBs by deleting per-BLOB encryption keys; the hot→warm cutoff is about one month for most types · E4 · blob storage · 2014 · VERIFIED · f4 paper
- E1-CL-10 · Common Crawl's URL index is Parquet with `warc_filename`, `warc_record_offset` and `warc_record_length`, partitioned by crawl and subset · E4 · archive layout · VERIFIED
- E1-CL-11 (E5) · At 50 Snapshot QPS the 30–180-day band costs ≈ $225k/month on GIR vs ≈ $857k standard; Intelligent-Tiering degenerates to ≈ standard under random reads; the crossover to Standard-IA is ≈ 320 QPS · E5 · cost · this note D8
- E1-CL-12 (E5) · One embedding-column backfill over 10¹¹ docs writes 217 TB (two-dimensional) vs reads and rewrites 367 TB (copy-on-write wide files) · E5 · this note D6

### Glossary

- **Blob pack:** an immutable, create-only object (≈ 64 MiB) of independently compressed, self-describing records with a footer index.
- **Payload ref / content ref:** `{pack_id, offset, length, codec, digest}`; valid for one pack generation.
- **Pointer observation:** an observation whose body is byte-identical to the representation head's; carries `dedup_of` and no payload (≈ a WARC `revisit`).
- **Provenance stub:** the ≈ 80 B residue of an expired observation (URL key, `t_fetch`, digest, source class, status).
- **Cut record:** a fenced, forward-only record naming one committed version per table shard (realises `V_n`).
- **Fragment lifecycle:** OPEN → SEALED → COMPACTED.
- **Survivor pack:** a long-lived pack that receives payloads carried forward past retention because they are still rooted.
- **Copy class:** any location kind that can hold observation bytes (enumerated for purge).
- **Instant-retrieval archive class (S4):** a cold object class with millisecond reads, a minimum duration and per-GB retrieval fees.

### Contracts

- CT-E1-1 Blob read (`get(ref)`, digest-verified, fail-closed) · E1 → H5, C6, E2, D1, Snapshot, K1 · new
- CT-E1-2 Table cut record · E1 → G5, E2, E4, D3, F2, K1 · new; realises "document-table cut V_n" from HLD v1 W5
- CT-E1-3 Table commit operation (append, delete-mask, column-patch, rewrite, schema-add, expire, purge; `op_id` + epoch; conflict matrix D6) · E1 → E2, E4, E5 · new
- CT-E1-4 Retention root registration · G5, H2/J, F5/I3, K3, K1 → E1 · new
- CT-E1-5 Purge execution + receipt · E5/K3 → E1 · new
- CT-074 (CT-B3-10) refined: the message is a pointer to the committed version range; the version log is the replay authority
- CT-017 refined: KV `(url_key, t_fetch desc)`, derived from `obs`, applied-version watermark exposed to Snapshot

### Invariants

- **INV-1 amended text (proposed for fold, Q-38 C3; closes CF-049):** "… The permitted changes are (i) a **purge** (INV-4), which deletes the payload and sensitive metadata and leaves a purge tombstone `{obs_id, hashed scope key, basis, t_purged}`, and (ii) **policy expiry**, which drops the payload of an unrooted observation and leaves a provenance stub `{obs_id, url_key, t_fetch, digest, source_class, status}` retained ≥ the longest dependent retention (KE evidence, job records)."
- **INV-E1-a (new, proposed):** a physical address (table/fragment/offset or pack/offset) is never carried or resolved outside the version or pack generation that minted it, and is always accompanied by the logical key that re-resolves it.
- **INV-E1-b (new, proposed):** purge completeness. Every copy class that can hold observation bytes is registered; a purge receipt enumerates all of them; an unregistered copy class fails verification.
- Confirmed with mechanism here: INV-2 (artifact keys per column value), INV-3 (cut records), INV-4 (purge pipeline), INV-5 (stubs), INV-11 (immutable content refs), INV-12 (catalog CAS on epoch), INV-16 (`op_id`), INV-24 (pointer observations).

### Conflicts

- **New:** `13_B2` D6 / F8 assume the cold class is Intelligent-Tiering Archive Instant Access after 30 days. IT reaches that tier only after 90 days without access, and random reads reset it. Resolved here by D8 (GIR-class by explicit lifecycle; storage price unchanged; read fees added). Owner: B2 worksheet delta.
- **New (minor):** the S3 class table (IT: no minimum duration) vs the price list (an IT proration line within 30 days). Not load-bearing; K4 to note.
- **CF-049** (B2 vs B3 on INV-1): **resolved** by D5/D9 and the INV-1 amended text above.

### Open questions

- OQ-E1-1 · `snapshot_qps` is unmeasured; the D8 crossover is ≈ 320 QPS · K1, K4, B2
- OQ-E1-2 · Purge volume per month (D10 budget) · K3
- OQ-E1-3 · Mean stored bytes of `rendered_dom` records · C5, K4
- OQ-E1-4 · Choice of table technology against the D6 requirements · X3
- OQ-E1-5 · Rate of Contents falling through to live fetch for unserved URLs in read regions (D7) · H5, C6
- q-candidate: a cross-region DR copy of the raw crawl history (rec. no)
- q-candidate: Snapshot in read regions (rec. home-region only at C2)

### Risks

- RK-E1-1 · Snapshot/eval read growth makes S4 read fees dominate (≈ $1.2k/month per Snapshot QPS) · medium likelihood · medium impact · K4 alarm + switch condition (D8)
- RK-E1-2 · Compaction debt under high delete-mask rates degrades scans · medium · medium · rebase-not-retry, debt SLO (D6)
- RK-E1-3 · An unregistered copy class survives a purge · low · high (legal) · INV-E1-b static check (D10)
- RK-E1-4 · A whole-history re-parse costs ≈ $1.2M in retrieval fees · low · high · lineage-scoped reprocessing (E5)
- RK-011 (existing, HD-2 leans on LEAD Lance/S3 semantics): **largely retired**. Six of seven LEAD rows were re-verified here (F1, F4); CL-171 is partial; CL-176 stays LEAD

### Design inputs (worksheet deltas via REQ-B2-16)

- `snapshot_qps` = 50 (E5; Exa's developer-plan anchor is 10 QPS, 04_A4 F15)
- `s3_gir_get_usd_10k` = 0.1; `s3_gir_retrieval_usd_gb` = 0.03; `s3_gir_transition_usd_1k` = 0.02 (E4, F5)
- `cold_class` = GIR via lifecycle (replaces the IT-AIA assumption for `cost_history`)
- `obs_stub_bytes` = 80; `obs_stub_retention_days` = 400
- `candidate_content_days` = 30; `docs_row_bytes` ≈ 3,670 (excluding content); `docs_pk_index_bytes` = 48 per row
- `docs_compact_dead_frac` = 0.3; `table_shards` = 64; `table_version_retention_h` = 24; `gc_safety_delay_h` = 48
- `purge_records_per_month` = 10⁷ (hypothetical)
- KV additions: PK index ≈ 8.4 TB, dedup keys ≈ 2.2 TB, head chains ≈ 2 TB (extend `kv_state_bytes`)
