# Part VI — Data platform and incremental computation

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

## §VI.0 Overview: the shared substrate

**Role in HLD v2.** Part VI is the shared storage-and-computation plane under every stack (§III.1). It owns five boxes of the component register (§III.2): the **observation layer** and the **content store with the version index** (E1, §VI.1), the **table / dataflow substrate** (E2, E4 and E5; §VI.2, §VI.4, §VI.5) and the **shared model-serving plane** (E3, §VI.3; Q-38 C5). It adds no stack and no new arrow class to HLD v1 (`Y5` §4.4). It fills those boxes and adds control objects HLD v1 drew only as text: the column registry and desired-generation register (CT-134), the model registry and model sets (CT-141, CT-144), the pressure register (CT-152), the broadcast class (CT-155), the migration controller (CT-157), the copy-class registry (CT-161) and the PurgeLog (CT-163).

**HD-2, made concrete.** Truth is table-centric. One engine serves streaming appends and backfills, and queues carry pointers only. Five patterns recur in every section (`Y5` §4.3):
1. **The commit is the only atomic act, and it is the outbox.** Messages are doorbells. Positions over version histories are the authority (INV-61).
2. **Logical keys cross versions; physical addresses never do** (INV-51). `obs_id`, `(doc_key, obs_id)` with a stable row id, `artifact_key` and `doc_gen` are permanent. `(fragment, offset)` and `(pack, offset)` are valid in one generation only.
3. **Keys over values make recomputation minimal.** An artifact key hashes the identities of the values read, so a byte-identical refresh costs nothing and an unchanged projection stops the cascade (INV-24, INV-55).
4. **Every publication is one fenced, forward-only pointer, and at most two versions are live** (INV-12, INV-66). Rollback is always a forward move.
5. **Fail loud with explicit states.** `VALID_NULL` vs pending vs `FAILED_*`, refusal codes instead of substitutes, residue metrics, purge receipts and `RESYNC_REQUIRED` make INV-8 checkable.

**Paths served** (§III.3). On the **write path** the plane carries hops W3 (P-OBS), W3b (parse at `H:stage_parse_per_s`), W4 (selection then embedding), W5 (the document-table cut) and the inbound side of W6 (completion ranges to G5 P1). It carries the cross-stack hop E1 (FC-1 to the KE, §III.8). On the **read path** it serves hydration through immutable content refs (§VI.1) and every model call through CT-016 (§VI.3). On the **removal path** it runs closure, purge cycles, receipts and the PurgeLog (§VI.5) behind the read-time deny set (§III.10).

```
OBSERVATION LAYER (§VI.1)        DERIVATION (§VI.2)                 PUBLICATION (§VIII.5, outside VI)
 C4/C6 bodies → create-only packs → obs shard commit (fenced CAS; version log = outbox)
                                    │ doorbell CT-149 (hint) · CT-074 version range (authority)  (§VI.4)
                                    ▼
                    planner: desired − actual → CT-135 descriptors on CT-151 queues
                                    ▼
          G-CPU → docs shard commit (row + CPU columns + FC-1 fragment) ─→ FC-1 → KE (§VII.2)
                                    ▼
          MODEL PLANE (§VI.3): write pool (home) → column patches → completion ranges CT-138 → G5 P1
STORAGE: packs · docs table (2-D fragments) · content packs per region · KV (derived)
CONTROL: CT-134 · CT-141/144 · CT-152 · CT-155 · CT-157 (§VI.5) · CT-161 · CT-163
```

**Seams.**
- Wire fields belong to Part I. Identities and clocks belong to §III.4, lanes to §III.5, read sets to §III.6, publication protocols to §III.7 and feeds FC-1…FC-3 to §III.8.
- The removal *decision*, the reach table and `D_max` belong to §III.10 and §XII.3. §VI.5 owns purges and the copy-class registry.
- G5 owns cross-region segment transport (§VIII.5). §VI.4 owns the ordered replication stream that G5's choice rides on.
- Every model user cites its class and pool in §VI.3. Model training is out of scope (HD-9; ADR-060).
- Products are named only in Part XIV (§XIV.4 table substrate, §XIV.7 model plane).

No plane-wide REQ is allocated to §VI.0.

## §VI.1 Corpus storage, the observation layer and the version index

### §VI.1.1 Problem & product contract

- **In scope:** raw payload storage (packs), the observation table and P-OBS, the document table's physical layout, the content store and content heads, the version index (CT-017), retention roots, GC, tiering, and purge *execution* (CT-133).
- **Out of scope:** what a derived column means (§VI.2), the removal decision (§III.10, §XII.3), Snapshot's wire contract (§I.6), segment formats (§VIII.5). Tenant-private corpus documents are not observations: they never enter the observation table, P-OBS, the version index or the shared packs (§XI.3; ADR-077).
- **Assumptions:** 180-day payload retention (Q-38), an object store that is atomic per key only, `regions_read` = 2 at the design point.
- **The hard part:** fifty petabytes of immutable history that must take a new 217 TB column without rewriting 367 TB, hydrate in one GET for a 7-day-old pin, and still forget an erased page in every copy.

It serves the Contents and Snapshot contracts (§I.6) through hydration and the version index, and P-OBS (§III.7) for every observation producer.

### §VI.1.2 Requirements

**Functional (top three first).**

- **REQ-E1-03 (MUST)** `stage: S0` P-OBS order: pack durable → one shard commit (rows + `op_id` + epoch) → ack. The dedup key is checked inside the commit path. *Acceptance:* crash injection at each boundary yields no lost and no duplicate observations (INV-16). *(source: `24_E1`; ADR-001)*
- **REQ-E1-01 (MUST)** `stage: S0` Raw payloads are stored as records in immutable, create-only packs (target 64 MiB). Each record is self-describing (`obs_id`, `url_key`, digest, kind, codec, lengths, CRC) and independently decodable. *Acceptance:* a pack rebuilt from a scan reproduces its footer index; an overwrite attempt on an existing pack key fails. *(source: `24_E1`; ADR-001)*
- **REQ-E1-07 (MUST)** `stage: S0` Adding or replacing one derived column writes only that column's bytes plus metadata. *Acceptance:* on a fixture table, the bytes written for an embedding backfill are ≤ 1.1 × the size of the new column. *(source: `24_E1`)*
- **REQ-E1-04 (MUST)** `stage: S0` Table commits are admitted only through a CAS that validates the committer epoch. *Acceptance:* a zombie-committer test is rejected. *(source: `24_E1`)*
- **REQ-E1-05 (MUST)** `stage: S0` CT-074 consumers can enumerate exactly the rows committed in `(v_prev, v_now]` from table metadata. Queue loss never loses an observation. *Acceptance:* drop every notification and confirm consumers catch up from versions. *(source: `24_E1`)*
- **REQ-E1-06 (MUST)** `stage: S0` A byte-identical refresh commits a pointer observation (`dedup_of`) with no payload record and no new document version. *Acceptance:* refresh with identical bytes → zero payload bytes written and zero derivations (INV-24). *(source: `24_E1`; ADR-001)*
- **REQ-X2-01 (MUST)** `stage: S0` The content head is chosen within the policy-designated primary representation, then by W1. *Acceptance:* a fixture whose static re-fetch is an empty shell after a good render keeps the rendered head; K2's `head_mode_flip` counter is exported. *(source: `59_X2`, cluster `acquisition-storage`)*
- **REQ-X2-02 (MUST)** `stage: S0` Every digest is SHA-256 over the decoded body. *Acceptance:* the same page delivered gzip-encoded and identity-encoded yields one payload and one pointer observation. *(source: `59_X2`, cluster `acquisition-storage`)*
- **REQ-X2-03 (MUST)** `stage: S0` A render commits its own `obs_id`. *Acceptance:* a render-direct fixture yields two observations that share `g` and differ in profile and `obs_id`. *(source: `59_X2`, cluster `acquisition-storage`)*
- **REQ-E1-08 (MUST)** `stage: S0` Document rows carry stable row ids. Column patches address stable ids or a base version that still contains the target fragment, and the committer rejects stale-base patches. *Acceptance:* compaction concurrent with a backfill yields correct alignment, verified by artifact keys. *(source: `24_E1`)*
- **REQ-E1-09 (MUST)** `stage: S0` Multi-shard snapshots are named only by a fenced, forward-only cut record (CT-E1-2 [CT-130]). *Acceptance:* G5 builds from cut ids only; reading a non-cut shard version is a static-check failure. *(source: `24_E1`)*
- **REQ-E1-10 (MUST)** `stage: S0` Hydration and RM-C reads resolve through immutable content refs. Table compaction never invalidates a retained release's refs. *Acceptance:* compact every `docs` shard during a pinned replay; the content is identical. *(source: `24_E1`)*
- **REQ-E1-11 (MUST)** `stage: S0` Physical addresses (table, fragment, offset, pack) are carried only together with their validity scope (version or pack generation) and the logical key (INV-E1-a [INV-51]). *Acceptance:* contract lint over CT-074, CT-066, CT-E1-1 [CT-129]. *(source: `24_E1`; ADR-001)*
- **REQ-E1-13 (MUST)** `stage: S0 (KE-claim clause at S1)` Policy expiry compacts an observation to a provenance stub retained ≥ `obs_stub_retention_days` (400) and never expires a rooted payload. *Acceptance:* a KE claim older than 180 days resolves to a stub (INV-5). *(source: `24_E1`; ADR-001, ADR-007)*
  - *Amended by ADR-001 D6 and ADR-007:* the stub is `{obs_id, url_key, t_fetch, digest, source_class, status, basis = expiry}`, retained 400 days after 180-day payload retention.
  - *Stage split (O4-decomposability-4):* at S0, an observation past 180 days resolves to its stub, and a rooted payload is never expired. The KE-claim case needs the KE, so it runs at S1.
- **REQ-E1-15 (MUST)** `stage: S0` Purge (CT-E1-5 [CT-133]) runs only after RM1 suppression. It rewrites each affected pack at most once per cycle, expires the referencing table versions, enumerates every copy class in a receipt, and verifies absence. *Acceptance:* the remove-then-read matrix plus a receipt that lists regional content, candidate content, caches, KV, exports, versioning and backups (INV-4, INV-E1-b [INV-52]). *(source: `24_E1`)*
- **REQ-E1-17 (MUST)** `stage: S5` — a second region (read-region content packs). Read regions hold only replicated content packs and heads for the served set. A release activates in a region only when every content ref in its delta is readable there. *Acceptance:* the P3 readiness test with a delayed pack copy (INV-10). *(source: `24_E1`; ADR-007)*
  - *Amended by ADR-007:* second-region pins register their retention roots with the region's own content store for the 7-day pin horizon, never with home history (REQ-X2-14).
- **REQ-X2-14 (MUST, C2)** `stage: S6` Snapshot is served only in the home region: the front door routes Snapshot operations home, and a Snapshot request that reaches another region is refused before metering. Second-region pins register their roots with that region's content store. *Acceptance:* a read-region Snapshot fixture is refused unmetered; a Snapshot call from a team with second-region affinity is served at home; a second-region pin survives home-region GC. *(source: `59_X2`, cluster `acquisition-storage`)*
  - *Amended by ADR-074 §7 (Q-43(c)):* the whole text is folded as amended (routing by team affinity, REQ-X7-02).
  - *Ruled by Q-43(e):* G2 took the OQ-134 default (home-region-only Snapshot at C2; ADR-007 D2). OQ-134 is closed, and "pending" is dropped from the level (O4-coverage-6, O4-separation-7, O4-decomposability-14).
  - *Stage note (O4-decomposability-9):* home-region Snapshot routing is S6. The two second-region clauses (the read-region refusal fixture and the second-region pin surviving home GC) need both the second region (S5) and Snapshot (S6). They therefore run at whichever of S5 and S6 completes later. This holds whether or not §XV.1 keeps the S5 → S6 edge, now that Q-43(c) keeps a US second region (us-east4) for the region-loss posture and the removal quorum.
- **REQ-E1-19 (SHOULD)** `stage: S0` Fast-changing per-document scalars (tier, scores, `last_verified`) live outside the heavy document rows and enter cuts as a versioned narrow column group. *Acceptance:* the 44,643/s metadata-only touches rewrite no document fragment. *(source: `24_E1`; ADR-009)*
  - *Amended by ADR-009:* "the pointer touches and scalar changes rewrite no document fragment; cosmetic refreshes append row versions" (REQ-X2-17).
- **REQ-E1-20 (SHOULD)** `stage: S0` WARC 1.1 export and import exist for eval sets, legal-hold exports and external archives, mapping identical payloads to `revisit` records. *Acceptance:* round-trip a fixture and preserve digests. *(source: `24_E1`; ADR-007)*
- **REQ-E1-22 (MUST)** `stage: S0` v0 implements the same logical model, record format and CT-E1-1…5 [CT-129…133] with S = 1. *Acceptance:* the X4 v0 stage passes the REQ-E1-01…15 tests. *(source: `24_E1`)*

**Non-functional.**

- **REQ-E1-02 (MUST)** `stage: S0` Every blob read verifies the digest (body) or CRC (record) and fails closed on mismatch. *Acceptance:* a flipped-bit fixture returns an integrity error, never bytes. *(source: `24_E1`; ADR-001)* → §VI.1.7, §VI.1.9, §VI.1.11
  - *Amended by ADR-001 D2:* the digest checked is the one definition, SHA-256 over the decoded body (rendered observations: over the serialised flattened DOM record; vendor and feed records: over the decoded record bytes).
- **REQ-E1-12 (MUST)** `stage: S0` GC collects only bytes unreachable from registered roots (CT-E1-4 [CT-132]), after a safety delay ≥ 48 h, and halts when the root registry is staler than the delay. *Acceptance:* a stale-registry test halts GC; a drop-root test raises the integrity alarm. *(source: `24_E1`; ADR-007)* → §VI.1.7, §VI.1.9, §VI.1.11
- **REQ-E1-14 (MUST)** `stage: S0` Payload packs older than `history_hot_days` move to the cold class (GCS Coldline) by explicit lifecycle, not by access-driven auto-tiering. Worksheet rows `snapshot_qps` and the cold-class GET and retrieval prices are added, and `cost_history` includes read fees. *Acceptance:* `capacity.py --check` shows the read-fee line; a lifecycle configuration test. *(source: `24_E1`; ADR-007)* → §VI.1.7, §VI.1.9, §VI.1.11
  - *Amended by ADR-007:* payloads are retained 180 days (`history_retention_days`), standard for 30 (`history_hot_days`), then the cold class (GCS Coldline: 90-day minimum, millisecond access) until day 180. Worksheet v4 applies DI-235 and DI-236 (`70_X10` D15; ADR-078 items 11–12): `H:snapshot_qps` (50, hypothetical), 50 payload reads per Snapshot query of which `H:snapshot_cold_read_share` (83.3%) hit the cold class, and the Coldline and Nearline request and retrieval prices of price book v2 (`65_X6` F4). The read-fee line is `H:cost_snapshot_cold_reads` ($59.0k/month, inside `H:cost_history`, now $437.4k/month), and the cold-class switch condition is `H:snapshot_cold_crossover_qps` (275.4 QPS, Coldline → Nearline). `snapshot_qps` stays hypothetical until measured.
  - *Amended by ADR-075 (Q-43(a)):* the archive class of the source text is re-based to GCS Coldline at price book v2 (`65_X6` F4). The 150-day cold residency exceeds Coldline's 90-day minimum, so the minimum adds no charge (`H:obj_cold_min_days`).
- **REQ-X10-15 (SHOULD)** `stage: S6` K4's Snapshot read-fee alarm reads `H:cost_snapshot_cold_reads` per QPS band, and the cold-class switch condition is `H:snapshot_cold_crossover_qps` (Coldline → Nearline at price book v2). *Acceptance:* the K4 alarm config cites both lines, and a synthetic QPS sweep crosses the alarm at the line's value ± 5%. *(source: `70_X10` D15; ADR-078 item 12)* → §VI.1.7.3, §VI.1.8, §VI.1.9 (E1-FD-9), §VI.1.11
- **REQ-E1-16 (MUST)** `stage: S0` Object-store versioning or soft-delete retention of non-current objects is ≤ 7 days on every bucket that holds observation bytes. *Acceptance:* a configuration audit. *(source: `24_E1`)* → §VI.1.7, §VI.1.9, §VI.1.11
- **REQ-E1-18 (SHOULD)** `stage: S0` Pack keys are spread over ≥ 256 hash prefixes. *Acceptance:* a load test at 2× `content_gets_per_s` without throttling. *(source: `24_E1`)* → §VI.1.7, §VI.1.9, §VI.1.11
- **REQ-E1-21 (MAY)** `stage: S0` Host-clustered block recompression of cold packs, enabled only after a measured ratio gain ≥ 1.5× at ≤ 128 KiB blocks on a 10⁷-record sample. *Acceptance:* the K4 experiment report. *(source: `24_E1`)* → §VI.1.7, §VI.1.9, §VI.1.11

### §VI.1.3 Back-of-envelope

All values are worksheet v4 · price book v2 (GCP; ADR-075; `73_X13`), design point, unless marked.

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| Static payload ingest | 268.4 TB/day | bytes/day · payload-bearing static observations | derived (E5) | packs of 64 MiB, not one object per payload (≈ $0.93M/month of PUTs at one object each, `24_E1` D2; note value) | `H:payload_ingest_per_day` |
| Payload-bearing rows | 6.10×10⁹ | rows/day · static history rows | derived | pack and commit sizing | `H:payload_rows_per_day` |
| Observation-table commits | 127,927 | rows/s · every observation kind | derived | group commit per shard at ≈ 64 shard-commits/s (`H:obs_shard_commits_per_s`), not per-row transactions | `H:stage_observation_commits_per_s` |
| Byte-identical refreshes | 1.54×10⁹ | refreshes/day · pointer observations | derived | pointer rows with no payload and no derivation (INV-24) | `H:pointer_refresh_per_day` |
| Crawl history | 60.8 PB (10.1 PB standard, 50.7 PB cold class) | bytes · all observation kinds, 180 days | derived | lifecycle to the cold class (GCS Coldline: 90-day minimum, millisecond access) after 30 days | `H:history_bytes`, `H:history_hot_bytes`, `H:history_cold_bytes` |
| Content store | 447.0 TB per region; 43,254 GET/s behind a 22.4 TB cache | bytes · served docs; GETs · read path | derived | content packs with immutable refs; ≥ 256 hash prefixes | `H:content_store_region`, `H:content_gets_per_s`, `H:content_cache_region` |
| Version index | 43.9 TB | bytes · payload versions | derived | a derived, rebuildable KV | `H:snapshot_index_bytes_total` |
| Snapshot cold-class reads | 5.48×10⁹ reads/month; $59.0k/month on Coldline ($7.62k on Nearline) | reads · Snapshot payload reads at the hypothetical `H:snapshot_qps` = 50, 83.3% cold | derived (hypothetical QPS) | the K4 read-fee alarm per QPS band (REQ-X10-15) | `H:snapshot_cold_reads_per_month`, `H:cost_snapshot_cold_reads`, `H:snapshot_nearline_reads_usd_month` |
| Snapshot cold-class crossover | 275.4 QPS | Snapshot queries/s above which Nearline is cheaper than Coldline for the cold class | derived | ADR-007's revisit trigger (as amended by ADR-078 item 12) | `H:snapshot_cold_crossover_qps` |
| Crawl-history cost | $437.4k/month | list · storage + PUTs + Snapshot cold-class read fees | derived | REQ-E1-14's read-fee line is inside it | `H:cost_history` |

The 217 TB vs 367 TB column-backfill comparison (CL-416) and the ≈ 80 B stubs kept 400 days rest on DI-239 and DI-238, which v4 still leaves unapplied. They are note values (`24_E1` D5, D6), not worksheet lines. Populations are not ratioed (§II.2).

### §VI.1.4 Interfaces / API

**Core entities.**
- *Payload pack:* a create-only object of self-describing records `{obs_id, url_key, digest, kind, codec, lengths, CRC}`.
- *Observation row* (≈ 400 B, `H:obs_meta_bytes`): identity, clocks (§III.4), response fields, `digest` with `payload_ref` or `dedup_of`, policy versions.
- *Document row:* `(doc_key, obs_id)` plus a stable row id, with derived columns as `(value, state, artifact_key)` (§VI.2.5).
- *Content pack and head:* parsed content addressed by immutable refs; a per-`url_key` head chain.
- *Retention root:* `(root_id, kind, refs | cut_id, expires_at)`.

**Contracts** (fields in §III.15; never restated here).
- **Produces:** CT-074 `ObservationCommitted` (a pointer to a committed version range; the version log is the replay authority); CT-017 version index; CT-129 blob read (digest-verified, fail-closed, re-resolved by `obs_id`); CT-130 table cut record (realises the cut `V_n`); CT-131 table commit operation (append, delete-mask, column-patch, rewrite, schema-add, expire, purge, with `op_id` and epoch); CT-132 retention-root registration; CT-021 content heads.
- **Consumes:** CT-133 purge execution and receipt, executed for its owner E5 (§VI.5; idempotent on `purge_id`); CT-071 deny set (enforced before any blob or head read); CT-066 release manifest (names `cut_id`, registers itself as a root); CT-016 (through §VI.2, the model digest is part of the definition digest); CT-064 worksheet.
- **Errors and idempotency:** an integrity mismatch is a typed error, never bytes. Commits are idempotent by `op_id` lookup in committed history (§III.11).

### §VI.1.5 Data model

| Logical store | Logical key | Physical realisation | Address validity |
|---|---|---|---|
| Observation | `obs_id` (128-bit, k-sortable, embeds the shard) | `obs`: S = 64 shards by `url_key` prefix × day partitions | one table version |
| Payload | decoded-body digest within a representation | records in payload packs | one pack generation |
| Document version | `(doc_key, obs_id)` + stable row id | `docs`: 64 shards by H(`doc_key`), two-dimensional fragments | one table version |
| Parsed content | `(obs_id, extractor artifact_key)` | records in content packs, via `docs.content_ref` | one pack generation |
| Fast scalars | `doc_key` | KV narrow group exported to cuts (REQ-E1-19) | — |
| Version index, heads, PK index, dedup keys | `(url_key, t_fetch)`, `url_key`, `doc_key`, dedup tuple | KV, derived and rebuildable | — |
| Stubs and tombstones | `obs_id` | ≈ 80 B rows in `obs` | as `obs` |

- **Partitioning.** `obs` and `docs` both shard 64 ways. Whether they share one shard function is OQ-149 (REQ-E4-13, §VI.4).
- **Lifecycle.** Docs fragments move OPEN → SEALED → COMPACTED. Only SEALED fragments compact. Table versions are kept ≈ 24 h. Pins hold content refs, never table versions.
- **Retention.** Payloads: 180 days (standard 30, then the cold class). Stubs: 400 days ≥ KE evidence (365). Non-current object versions: ≤ 7 days. Candidate content: home only, 30 days.
- **Logical vs physical.** Logical keys cross versions, regions and rewrites. A carrier of a physical address always carries the logical key that re-resolves it (INV-51).

### §VI.1.6 High-level design

**Data flow.**
1. *Write.* C4 or C6 hands the decoded body and allow-listed headers. If the digest equals the representation head's digest, no payload is written and a pointer observation (`dedup_of`) is committed. Otherwise the record is appended to an open pack, which is written create-only.
2. *Write.* The shard committer group-commits rows, `op_id` and epoch about once a second through the catalog CAS. The committed version range is the outbox (CT-074), and the ack follows the commit.
3. *Write.* §VI.2 appends the document row with its CPU columns and the content record. The head advances forward-only (W1).
4. *Read.* Hydration resolves `doc → (obs_id, content_ref)` from the manifest, then one ranged GET (CT-129), with the deny set checked first.
5. *Read.* Snapshot (C2) reads the version index at its applied-version watermark, then the payload pack (home region only).
6. *On demand.* GC marks from registered roots and sweeps after ≥ 48 h. Purges run in cycles from §VI.5.

```
 C4/C6 ──body──▶ [digest = head?] ──yes──▶ pointer obs (no payload)
                       │no
                       ▼
               payload pack (create-only, 64 MiB) ──▶ obs shard committer ──CAS(epoch)──▶ catalog
                                                          │ version range = outbox (CT-074)
                                                          ▼
                     docs table (2-D fragments) ──content_ref──▶ content packs (per region)
                                                          │
           hydration ◀── manifest (cut_id, refs) ◀── G5          roots (CT-132) ──▶ GC (mark/sweep ≥ 48 h)
```

```mermaid
flowchart TD
  F[C4/C6 decoded body] --> D{digest = head digest?}
  D -- yes --> P[pointer observation]
  D -- no --> K[payload pack, create-only]
  K --> C[obs shard committer]
  P --> C
  C -- CAS on epoch --> CAT[catalog]
  C --> O[CT-074 version range]
  O --> DT[docs table fragments]
  DT --> CP[content packs per region]
  M[release manifest] --> H[hydration: one GET]
  CP --> H
  R[retention roots] --> GC[GC mark and sweep]
```

### §VI.1.7 Deep dives

#### §VI.1.7.1 The commit point is a table version, not a message

Discharges REQ-E1-02 and supports REQ-E1-03 and REQ-E1-05. *Invariant:* INV-3, INV-16, INV-12. Object stores are atomic per key only, so the only multi-row atomic act is a table commit. P-OBS ("metadata plus outbox in one commit") is met because the outbox *is* the commit. Put-if-absent alone does not fence a zombie committer, so commits pass a catalog CAS on `(table, expected version, committer epoch)`. *Chose* group commit per shard with the version log as the outbox; *switch when* per-shard commit latency threatens `bud_l1_queue` (add shards, never a second commit point).

#### §VI.1.7.2 Physical addresses need versions

Discharges REQ-E1-12 (GC safety) and REQ-E1-08. *Invariant:* INV-51, INV-11. Compaction moves rows, so a patch computed against `(fragment 17, offsets 0..2047)` is wrong after a rewrite. Fragments seal before compacting, backfilled fragments are leased, patches address stable row ids, and hydration never touches table addresses (content refs). *Chose* stable row ids plus a stale-base reject; *switch when* never: positional patches are refused.

#### §VI.1.7.3 The cold band is priced by reads, not bytes

Discharges REQ-E1-14 and REQ-E1-16. *Invariant:* none at stake (cost only). Cold-class storage is cheaper per byte but charges more per read and per GiB retrieved (GCS Coldline: $0.004 per GiB-month, $0.01 per 1,000 Class B operations, $0.02 per GiB retrieved; `65_X6` F4), and access-driven auto-tiering keys on recent access, which random Snapshot reads reset. *Chose* explicit lifecycle after `H:history_hot_days`; *switch when* Snapshot QPS passes `H:snapshot_cold_crossover_qps` (≈ 275 QPS: Coldline → Nearline at price book v2; `70_X10` D15; ADR-007's revisit trigger as amended by ADR-078 item 12), which re-derives `24_E1` D8's ≈ 320 QPS on price book v1 with the Nearline prices of `65_X6` F4 (DI-235, DI-236 applied; OQ-452 closes on the formula). At the hypothetical 50 QPS the Coldline read fees are `H:cost_snapshot_cold_reads` ($59.0k/month), against `H:snapshot_nearline_reads_usd_month` ($7.62k) for the same reads on Nearline, which costs more to store. K4's read-fee alarm per QPS band (REQ-X10-15) watches the measured QPS. A whole-history re-parse is a priced, operator-approved event (≈ $0.94M of Coldline retrieval fees on `H:history_cold_bytes` at $0.02 per GiB, price book v2).

#### §VI.1.7.4 Expiry needs stubs

Discharges REQ-E1-13. *Invariant:* INV-1 (amended), INV-5. KE claims cite `obs_id` for 365 days, longer than payloads live, so expiry compacts the row to a provenance stub that is enough to cite and to re-fetch. *Chose* stubs kept 400 days; *switch when* a dependent retention grows past 400 days.

### §VI.1.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Create-only packs of self-describing records | one ranged GET per read; tierable; PUT bill bounded | never per object | ADR-001 |
| One object per payload | ≈ $0.93M/month in PUTs; small objects cannot tier | — | ADR-001 |
| Per-representation dedup (pointer observations) | no global index at C0 | cross-URL exact duplicates > 10% of payload bytes | ADR-001 D3 |
| Two-dimensional fragments, merge-on-read, stable ids | one column backfill writes only that column | vertical partitioning if the chosen format lacks column files (§XIV.4) | ADR-007 |
| Copy-on-write wide files | rewrites every column on every backfill | — | — |
| Explicit lifecycle to the cold class (Coldline) | price kept, random reads do not reset tiering | a warmer class (Nearline) above the Snapshot-QPS crossover `H:snapshot_cold_crossover_qps` (≈ 275 QPS, price book v2; REQ-X10-15) | ADR-007, ADR-078 |
| Batched pack rewrite per purge cycle | bounded rewrite per cycle | crypto-erasure when host-scope purges dominate | — |
| Table time travel for hydration | pins would hold table versions | — | — |

### §VI.1.9 Failure modes & drills

Drill ids number `24_E1` §7's rows in table order (Synthesis ruling: the note gives no ids; ADR-059's global form `<ROW>-FD-<n>` is applied).

| Fault | Detection (§VI.1.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Pack writer or committer killed mid-write | orphan-pack count; commit-gap alarm | nothing visible before commit; dedup key; orphan GC | INV-1, INV-16 | E1-FD-1 |
| Zombie committer after a partition | CAS-reject counter | catalog CAS on epoch rejects it | INV-12 | E1-FD-2 |
| Compaction during a backfill patch | stale-base reject count | SEALED-only compaction, lease, stable ids | INV-51, INV-54 | E1-FD-4 |
| A root registration dropped for a pinned release | root-registry watermark age | GC halts when the registry is stale; integrity alarm | INV-11, INV-8 | E1-FD-6 |
| Purge across 30 packs, the cold class, the second-region (us-east4) store and an export | receipt completeness per class | receipt over every copy class; versioning ≤ 7 days | INV-4, INV-52 | E1-FD-7 |
| A flipped bit in a cold pack | integrity-error rate | digest check on every read; sampled re-verification | INV-1 | E1-FD-8 |
| Snapshot QPS ×10 | cold-class read-fee alarm (K4, per QPS band, reading `H:cost_snapshot_cold_reads`) | switch to a warmer class (Nearline) above `H:snapshot_cold_crossover_qps` | — | E1-FD-9 |
| A read region activates before its content packs land | P3 readiness failures | content readability is part of P3 | INV-10, INV-11 | E1-FD-11 |

### §VI.1.10 Evolution

- **v0** (`H:served_docs` v0 = 5×10⁶): one host, S = 1 per table, packs in one bucket, embedded KVs, no tiering. GC and purge run the same code paths at small scale (REQ-E1-22).
- **Design point:** S = 64, group commit, catalog-fenced commits, lifecycle tiering, the root registry, batched purge. C2 adds the full version index and Snapshot at home, and read-region content copies.
- **100×:** the cold band and its read fees dominate. Host-clustered recompression (REQ-E1-21's gate), a global digest index (the D4 gate) and crypto-erasure become worth their complexity.
- **Deliberately not built:** Snapshot outside the home region (C2 refuses it, REQ-X2-14); raw history replicated cross-region at C0 (a declared loss class, §XII.2); table time travel as a serving path. Each would enlarge the purge surface or the bill without protecting a contract.

### §VI.1.11 Observability & evaluation

- **Metrics:** integrity errors per read; commit latency and CAS rejects per shard; orphan-pack bytes; root-registry watermark age; GC bytes swept; per-class tier bytes and archive read fees; `head_mode_flip` (REQ-X2-01); purge receipt completeness.
- **SLIs:** W3's share of L1i (`bud_l1_queue`, lane L1i, §III.5); RM2 for purge execution (§III.10). K2 owns the SLI definitions (§XII.2).
- **K1 gate class:** storage changes carry no quality gate. Format changes are migrations (§VI.5) and pass class D evidence at the manifest (§XII.1).

### §VI.1.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Acceptance outcome | Layer (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-E1-01, -02, -11, REQ-X2-02 | S0 | pack and blob fixtures → overwrite refused; flipped bit yields an integrity error; contract lint passes; gzip and identity encodings yield one payload | L0, L1 | deterministic |
| REQ-E1-03, -04, -05, -06, REQ-X2-03 | S0 | crash injection and zombie-committer runs → no lost, duplicate or zombie commit; consumers catch up with every notification dropped | L3 | deterministic |
| REQ-E1-07, -08, -09, -10, -19 | S0 | backfill-with-compaction fixture → bytes ≤ 1.1× the column; alignment by artifact keys; pinned replay byte-identical | L3, L4 | deterministic |
| REQ-E1-12, -13, -15, -16 | S0 | GC and purge fixtures → stale registry halts GC; receipt lists every class; configuration audit passes | L4 | deterministic |
| REQ-E1-14, -18, -21 | S0 | `capacity.py --check` shows `cost_snapshot_cold_reads` inside `cost_history`; load test at 2× GETs; the K4 experiment report | L0, L7 | deterministic (L7 agentic review of the report) |
| REQ-X10-15 | S6 | K4 alarm config cites `H:cost_snapshot_cold_reads` and `H:snapshot_cold_crossover_qps`; synthetic QPS sweep → alarm at the line's value ± 5% | L0, L3 | deterministic |
| REQ-E1-17, REQ-X2-14 | S5, S6 | P3 readiness with a delayed pack copy; read-region Snapshot refused unmetered | L4 | deterministic |
| REQ-E1-13 (KE-claim clause) | S1 | a KE claim older than 180 days → resolves to a stub (INV-5) | L4 | deterministic |
| REQ-E1-20, -22, REQ-X2-01 | S0 | WARC round trip preserves digests; the v0 stage passes REQ-E1-01…15; `head_mode_flip` exported | L4 | deterministic |

**Part XIII walk REQs exercising this section:** REQ-X1-01 (§XIII.0), REQ-X1a-08 (§XIII.1), REQ-X1d-11 (§XIII.4).

**Hardening hook** (`61_X4` §5.5, E1 row; §XV.3). *Day-one hook:* P-OBS order, the catalogue-fenced commit API and retention roots. *Configured off at v0:* S = 64, group commit, lifecycle tiering. *Simulation proof:* S = 2 shards with a zombie writer, fenced (INV-12). *Cashed in:* S8.

### §VI.1.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-004, 2026-01-13; CL-417): a typed column framework over fragments with partial schemas, completeness tracked as column presence.
> - **DISCLOSED** (S-003, event 2026-11-05; CL-007): the crawl history is a large row store and a content cache sits on an object store.
> - **UNKNOWN** (S-003, 2026-11-05): the raw record format and history tiering.

## §VI.2 Derived-column dataflow

### §VI.2.1 Problem & product contract

- **In scope:** the column registry and desired generations (CT-134), artifact keys, the per-(row, column) state set, the binding condition and the per-shard commit authority, the planner, impact plans, aggregates, determinism classes, lineage and per-view readiness (CT-138), and FC-1 emission gating.
- **Out of scope:** what each column computes (Parts V, VII, VIII), GPU execution (§VI.3), transport and queues (§VI.4), migrations and repair procedure (§VI.5).
- **Assumptions:** ≈ 15 derived columns over 10¹¹ served rows; ≤ 2 desired generations per column; one versioned table substrate (HD-2; ADR-011 item 5).
- **The hard part:** recompute exactly what changed, and nothing else, across 10¹¹ rows, while a zombie worker, a late result or a rollback can never bind the wrong value.

It serves every derived view that §VIII.5 publishes and the FC-1 feed (§III.8) that the KE consumes.

### §VI.2.2 Requirements

**Functional (top three first).**

- **REQ-E2-03 (MUST)** `stage: S0` `artifact_key = H(definition_digest, identities of immediate inputs, H(declared context))`. A base input's identity is the payload digest, and a derived input's identity is its artifact key. `obs_id` is never a key component. *Acceptance:* a byte-identical re-parse yields the same key; a changed upstream value yields a changed key. *(source: `25_E2`; ADR-011)*
  - *Amended (O5-ke-data-1; reconciles REQ-D1-14 with `25_E2` D3 consequence (ii), `21_D1` D3, ADR-011 item 1's "identities of the immediate input values read", and INV-55):* when the input is a **declared IR projection** (`embed_input`, `claim_input`, `dedup_input`) or the output of a definition registered `deterministic`, its identity as an input is its **value digest** (the projection hash), not its artifact key. This is early cutoff by backdating. A new extractor that leaves a row's `embed_input` byte-identical therefore leaves the `doc_vec` key unchanged. For an input produced by a non-deterministic definition, the identity stays its artifact key (INV-55: no reuse across non-deterministic nodes). *Added acceptance:* an extractor-definition change that leaves `embed_input` byte-identical on a fixture corpus leaves every `doc_vec` key unchanged, spends 0 GPU-h, and rewrites only the CPU-side bindings of the new extractor's outputs. The impact plan reports that CPU rewrite cost (REQ-E5-12).
- **REQ-E2-09 (MUST)** `stage: S0` A candidate output binds only if its generation is desired, its digest matches, its recorded input keys equal the row's current inputs, and the row is current and not purged. Otherwise it is retained as an inactive candidate. *Acceptance:* REQ-A6-02 tests (i) and (ii) as stated in D5 [§VI.2.7]. *(source: `25_E2`)*
  - *Amended by ADR-020 item 1:* the binding condition gains clause (e): no id in the candidate's lineage (definition digest, runtime, model digest, space) is revoked.
- **REQ-E2-05 (MUST)** `stage: S0` Each (row, column) binding stores a state from {`NOT_REQUIRED`, `MATERIALISED`, `VALID_NULL(reason)`, `CARRIED`, `FAILED_RETRYABLE`, `FAILED_TERMINAL`} and the artifact key, separate from the value. Absence at a desired generation means pending. *Acceptance:* a fixture with a legitimately dateless page, an unsupported format and a guard trip produces three distinct states, and none is recomputed by a second planner pass. *(source: `25_E2`; ADR-011)*
  - *Amended by ADR-011 item 1:* "materialisation state" and "binding state" name only this closed set, written `CARRIED(from, gate)`, `FAILED_RETRYABLE(n, class)`, `FAILED_TERMINAL(class)`.
- **REQ-E2-01 (MUST)** `stage: S0` Every derived column is registered as a typed `ColumnDef` (CT-E2-1 [CT-134]) with declared inputs, context, predicate, determinism class, gate, resource class, seal class, required-for views and definition digest. Registration type-checks inputs and outputs against producers and consumers. *Acceptance:* registering a definition with a mismatched input type fails; a definition without a digest component list is rejected. *(source: `25_E2`)*
- **REQ-E2-02 (MUST)** `stage: S0` The derivation graph is acyclic at registration, and no definition reads its own transitive output (INV-E2-d [INV-56]). *Acceptance:* a cycle fixture is rejected. *(source: `25_E2`; ADR-010)*
  - *Amended by ADR-010 item 1:* post-embedding refinement is a separate node, `selection_refine` (inputs `selection`, `doc_vec`; emits `verdict_gen + 1`), so the DAG stays acyclic.
- **REQ-E2-04 (MUST)** `stage: S0` The definition digest covers code, model or space digest and runtime class, prompt version, parameters, output schema, guard limits, declared inputs, context, predicate and gate. *Acceptance:* a CI perturbation test per component asserts a key change or an identical output. *(source: `25_E2`)*
- **REQ-E2-06 (MUST)** `stage: S0` A value is consumable only if its state is valid, its generation is desired and its key equals the key derived from the row's current inputs (INV-E2-a [INV-53]). Column presence alone is never validity. *Acceptance:* after a definition change, consumers reading the old generation's column file see the rows as pending. *(source: `25_E2`)*
- **REQ-E2-07 (MUST)** `stage: S0` Every definition maps its outcome codes onto the state set at registration. `FAILED_RETRYABLE` becomes `FAILED_TERMINAL(exhausted)` after `max_attempts`, and terminal failures count as complete for sealing. *Acceptance:* a poison-input test seals its fragment within the retry budget. *(source: `25_E2`; ADR-011)*
- **REQ-E2-08 (MUST)** `stage: S0` Desired generations are non-reused, monotone, bound to one digest, at most two per column (`serving`, `building`), and changed only by fenced CAS with an `op_id`. *Acceptance:* a zombie control-plane writer cannot move a generation backwards. *(source: `25_E2`)*
- **REQ-A6-02 (MUST)** `stage: S0` Derived-artifact commitment and activation are separate operations. Activation is guarded in one conditional boundary by the desired generation, the definition digest and the input/source revision. Rollback advances the desired generation. *Acceptance:* E2 includes tests showing (i) a late E4 result after E5 is desired is retained but not activated; (ii) a rollback to E4's definition under a new generation does not admit the abandoned E4 in-flight work (A6-057, A6-058). *(source: `08_A6`; ADR-020)*
  - *Amended by ADR-020 item 1(b):* test (ii) is extended: roll back to a pre-defect digest and assert that no artifact selected under the revoked digest is bound.
- **REQ-E2-10 (MUST)** `stage: S0` A rollback mints a new generation and reuses by key only artifacts previously selected. It never adopts inactive candidates. *Acceptance:* REQ-A6-02 (ii) plus a reuse-count assertion. *(source: `25_E2`)*
- **REQ-E2-11 (MUST)** `stage: S0` Candidate outputs carry stable row ids and `obs_id` per row and a row-id sequence digest per file. The commit authority rejects positional-only or misaligned files (INV-E2-b [INV-54]). *Acceptance:* a length-sorted batch written positionally is rejected; one written with ids is bound correctly. *(source: `25_E2`)*
- **REQ-E2-12 (MUST)** `stage: S0` Exactly one commit authority per table shard binds derivation outputs, through CT-E1-3 [CT-131] operations carrying `op_id = H(work_id, generation, assembly digest)`. A lost response is resolved by `op_id` lookup. *Acceptance:* crash injection at each D8 [§VI.2.7] step yields no lost and no duplicate binding. *(source: `25_E2`)*
- **REQ-E2-13 (MUST)** `stage: S0` A slot already bound for a generation keeps its first selected output. For `stochastic` columns that output is final for replay and rollback (DI-084). *Acceptance:* a duplicate-execution test with differing LLM outputs keeps the first and replays it. *(source: `25_E2`)*
- **REQ-E2-14 (MUST)** `stage: S0` One planner diff function serves event-driven (version-range) and state-driven (summary) triggers. `work_id`s are logical and stable across re-planning. *Acceptance:* kill the planner mid-backfill and restart; the re-emitted set equals the remaining diff, and the final state equals an uninterrupted run (REQ-A6-13). *(source: `25_E2`; ADR-011)*
- **REQ-E2-15 (MUST)** `stage: S0` Fragment column summaries (generation, digests, state counts, applied components, sealed) are committed atomically with the bindings they summarise. *Acceptance:* a summary-vs-rows consistency check over a random 1% of fragments after a concurrent backfill and compaction run. *(source: `25_E2`)*
- **REQ-E2-17 (MUST)** `stage: S0` Model-based claim extraction keys on the exact claim projection. A re-observed document with an unchanged claim projection reuses the extraction artifact, and FC-1 carries the claim-input key. *Acceptance:* refresh a page with chrome-only changes; zero LLM calls and one new evidence row result. *(source: `25_E2`; ADR-009, ADR-031)*
- **REQ-E2-18 (MUST)** `stage: S0` Approximate reuse is a `CARRIED` binding with `carried_from`, `gate_version`, a reference-based comparison and a maximum carry age. *Acceptance:* a drift test of many sub-threshold edits re-embeds once the cumulative change against the reference passes τ. *(source: `25_E2`; ADR-009, ADR-015)*
- **REQ-E2-19 (MUST)** `stage: S0` Aggregate derivations read a cut, write a side table versioned by that cut, and publish per-row values as diffs using stable identities (the canonical `doc_key`, the tier value). *Acceptance:* a recompute with unchanged clusters patches zero rows. *(source: `25_E2`; ADR-008)*
- **REQ-E2-20 (MUST)** `stage: S0` The first stage group appends a new row version together with its CPU columns. Later groups patch. Pointer observations and metadata-only touches create no row version (INV-24). *Acceptance:* a byte-identical refresh writes no docs-table bytes; the CPU group's input rate equals `payload_rows_per_day` ÷ 86,400. *(source: `25_E2`; ADR-009)*
- **REQ-X2-17 (MUST)** `stage: S0` Every payload-bearing observation appends a `docs` row version. Pointer observations never do. *Acceptance:* in a replay, row-version appends = payload-bearing observations ± 0.1%. *(source: `59_X2`, cluster `dataflow-index-publication`)*
- **REQ-X2-23 (MUST)** `stage: S0` Each host-record field has one owner table, keyed by `host_key`. *Acceptance:* a schema lint finds no field in two tables. *(source: `59_X2`, cluster `dataflow-index-publication`)*
- **REQ-X2-34 (MUST)** `stage: S0` CT-134 carries a `retiring` slot with a tier predicate, binding is by row scope, and the slot is mutually exclusive with `building`. *Acceptance:* REQ-X1e-04's bake fixture. *(source: `59_X2`, cluster `model-migration`)*
- **REQ-E2-21 (MUST)** `stage: S0` Readiness for a view is per-row completeness over that view's required columns, reported per committed version range (CT-E2-5 [CT-138]). No event-time or input-consumed watermark gates publication. *Acceptance:* a delayed-sink test blocks only the affected rows' views (REQ-A6-07). *(source: `25_E2`)*
- **REQ-A6-07 (MUST)** `stage: S0` Strict publication requires an output-complete watermark at an admissible cut. An input-consumed watermark is never sufficient. *Acceptance:* E5/G5 readiness manifests carry per-view output-complete positions, and a test with a delayed sink blocks promotion (A6-067). *(source: `08_A6`)*
- **REQ-E2-22 (MUST)** `stage: S0` Purge-tombstoned rows are terminal for the planner, and every replay applies the current deny set. *Acceptance:* the resurrection test: purge, drop outputs, re-plan, replay; nothing is derived for the purged row. *(source: `25_E2`)*
- **REQ-E2-24 (MUST)** `stage: S0` The lineage query (CT-E2-7 [CT-140]) answers backward from a read-set token to observation and definitions in O(1) reads, and forward from a definition component, runtime or observation set to the affected rows via summaries. Run events carry `runId`, cut, generation and impact-plan id. *Acceptance:* ≥ 99.9% of sampled results resolve fully (INV-5); a forward query for one template profile returns exactly the rows whose `applied_components` contain it. *(source: `25_E2`)*
- **REQ-E2-27 (MUST)** `stage: S0` v0 implements the same registry, key rule, state set, binding condition and CT-E2-1…7 [CT-134…140] with S = 1. *Acceptance:* the X4 v0 stage passes REQ-E2-03, -05, -09, -11, -14 and -22. *(source: `25_E2`)*
- **REQ-A7-04 (SHOULD)** `stage: spec` — the REQ constrains the HD-2 text, not the system. HD-2 supports concurrent streaming appends and column backfills on the same tables. It names at least three freshness clocks: crawl→retrievable, feed→rendered and request-time fetch. *Acceptance:* the HD-2 text names the two modes and the three clocks (F15, F18). *(source: `01_A7`)*

**Non-functional.**

- **REQ-E2-16 (MUST)** `stage: S0` Every `shadow → building` move produces an impact plan (CT-E2-6 [CT-139]) from a stratified shadow sample: affected rows, downstream projection-change fractions, GPU-h, $, wall time and dual-write overhead. Activation above the configured threshold requires approval charged to a budget owner, and spend past 1.5× the plan pauses the backfill. *Acceptance:* a fixture definition with 0% projection change plans ≈ 0 GPU-h; an over-budget backfill pauses. *(source: `25_E2`)* → §VI.2.7, §VI.2.9, §VI.2.11
- **REQ-E2-23 (MUST)** `stage: S0` Determinism classes are enforced. `deterministic` columns pass a sampled recompute audit (PROPOSED 10⁻⁴/day). `numeric_equivalent` columns bind only from certified runtimes. `stochastic` outputs are persisted and reused. *Acceptance:* an injected nondeterministic dependency fails the audit and blocks activations. *(source: `25_E2`)* → §VI.2.7, §VI.2.9, §VI.2.11
- **REQ-E2-25 (SHOULD)** `stage: S0` K2 exposes, per (column, generation, slice): state shares, `VALID_NULL` drift, failure rates, carry ratio, duplicate-execution ratio, reject counts by reason, OPEN-fragment age and `l1i.derive`. A `VALID_NULL` shift beyond a threshold blocks `building → serving`. *Acceptance:* the metric-catalogue lint; the date-regression drill. *(source: `25_E2`)* → §VI.2.7, §VI.2.9, §VI.2.11
- **REQ-E2-26 (SHOULD)** `stage: S0` Columns declare a seal class. Blocking columns past the seal target re-class to `late`, so fragments seal and compact. *Acceptance:* a 2 h GPU outage leaves no OPEN fragment older than the target plus one planner cycle. *(source: `25_E2`)* → §VI.2.7, §VI.2.9, §VI.2.11

### §VI.2.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| G-CPU input | 70,602 | docs/s · payload-bearing observations (not 88,459 successful fetches/s) | derived | the CPU group runs on payload rows only; pointer rows derive nothing | `H:stage_parse_per_s` |
| Embedded doc versions | 20,668 | docs/s · new + materially changed | derived | G-EMB patches later; L1c never waits for a GPU | `H:stage_embed_docs_per_s` |
| Cosmetic refreshes | 26,786 | records/s · payload changed, not materially | derived | append a row version; reuse view keys (overlay moves `H:stage_docobs_overlay_per_s` = 14,732/s) | `H:cosmetic_records_per_s` |
| Scalar touches | 17,857 | docs/s · pointer refreshes | derived | KV narrow group, no fragment rewrite | `H:stage_scalar_touch_per_s` |
| Claim extraction | 7.64×10⁸ | docs/day · ADR-025 cap binds | derived | exact claim-projection keys decide reuse inside the cap | `H:ke_docs_per_day` |
| A 100% definition change | $2.01M · 181,309 GPU-h (on-demand list proxy, a comparison only) | USD · whole served set | derived | an impact plan prices every `shadow → building` move, and it quotes the lifecycle cost ($1.32M, §VI.5.3), not this list proxy | `H:backfill_cost`, `H:backfill_gpu_h`, `H:migration_lifecycle_usd` |

State and key bytes (≈ 25.5 TB over served rows, CL-426) and fragment summaries (≈ 1.3 GB) are note values; DI-245 is unapplied in v2.

### §VI.2.4 Interfaces / API

**Core entities.**
- *`ColumnDef`:* typed inputs, context, predicate, kind (row-local, aggregate, external), determinism, gate, resource and seal class, required-for views, definition digest.
- *Binding:* per (row version, column) `(state, artifact_key)` beside the value, with `carried_from` and `applied_components` only when present.
- *Desired-generation register:* `{serving, building?}` per column, moved by fenced CAS.
- *Work descriptor and candidate output:* logical `work_id`, per-lease `attempt_id`, expected input keys; row-id-tagged create-only column files.

**Contracts** (fields in §III.15).
- **Produces:** CT-134 registry and desired generations (lifecycle `draft → shadow → building → serving → retired`, plus `revoked` and the `retiring` slot); CT-135 work descriptor; CT-136 candidate output; CT-137 binding and fragment summary; CT-138 derivation completion (per committed version range, the rows whose view completeness changed); CT-139 impact plan; CT-140 lineage query and run events; CT-068 FC-1 emission gating (the record carries `doc_gen` and the `claim_input` key).
- **Consumes:** CT-131 commit operations (§VI.1); CT-149, CT-151 (§VI.4); CT-016 via §VI.3; CT-071 deny set at plan and replay; CT-130 cuts for aggregates.
- **Idempotency:** `op_id = H(work_id, generation, assembly digest)`; a lost response resolves by `op_id` lookup (§III.11).

### §VI.2.5 Data model

- **Binding record:** `row (doc_key, obs_id, stable_row_id)` · `state` · `artifact_key` (16 B) · inline value or a content ref · file-level `generation, definition_digest, runtime_cert_id, work_id, t_derive`.
- **Input identity:** a base input's payload digest; a declared IR projection's or a `deterministic` definition's output's value digest (early cutoff, REQ-E2-03 as amended); any other derived input's artifact key; `H("null", reason)` for a `VALID_NULL` input; never `obs_id`.
- **Fragment column summary:** per fragment × column `{generation, digests present, counts by state, applied-component set, min/max t_derive, sealed}`, committed with the bindings (REQ-E2-15).
- **Three identities.** Physical `(fragment, version, offset)` is valid for one version; logical `(doc_key, obs_id)` plus stable row id is permanent; value identity is `artifact_key`, except that a declared IR projection or a `deterministic` output enters downstream keys by its value digest (REQ-E2-03 as amended). Only the logical identity binds.
- **Aggregates:** side tables versioned by cut; per-row projections published as diffs keyed by canonical `doc_key` (REQ-E2-19).
- **Retention:** bindings live with the row version; superseded generations stay in purge reach until contract (§VI.5).

### §VI.2.6 High-level design

**Data flow.**
1. *Write.* A CT-074 version range, or a summary diff, reaches the planner. The planner computes desired key ≠ bound key per (row, column) and emits CT-135 descriptors per (stage group, class).
2. *Write.* G-CPU parses and classifies, then the docs committer appends the row version with its CPU columns, its FC-1 fragment and its content ref in one commit. L1c ends here.
3. *Write.* G-EMB and the other groups write candidate files tagged with row ids. The commit authority checks the binding condition (a)–(e) and binds, or stores an inactive candidate.
4. *Read.* Consumers read a value only if its state is valid, its generation is desired and its key matches (INV-53).
5. *On demand.* A definition change goes `shadow → building` with an impact plan, and the same planner diff runs it as a backfill.

```
 CT-074 range ─▶ PLANNER (desired − actual, from summaries) ─▶ CT-135 descriptors ─▶ queues (§VI.4)
                                                                   │
            G-CPU ─append row + CPU cols + FC-1 fragment─▶ docs COMMIT AUTHORITY (per shard, fenced)
            G-EMB / G-RICH / G-LLM ─candidate (row ids)──▶   binding condition (a)–(e)
                                                                   │ bind | inactive candidate
                                                                   ▼
                       CT-137 summaries ─▶ CT-138 completion ranges ─▶ G5 P1 (§VIII.5) · FC-1 (§VII.2)
 CT-134 registry {serving, building} ──▶ planner, authority          CT-139 impact plan ──▶ approval
```

```mermaid
flowchart TD
  V[CT-074 version range] --> PL[planner: desired minus actual]
  REG[CT-134 registry] --> PL
  PL --> Q[CT-135 descriptors]
  Q --> CPU[G-CPU]
  Q --> GPU[G-EMB and model groups]
  CPU --> AUTH[docs commit authority]
  GPU --> AUTH
  AUTH -->|binding condition holds| B[bound value]
  AUTH -->|fails| IC[inactive candidate]
  B --> S[CT-137 summaries]
  S --> CR[CT-138 completion]
  CR --> P1[G5 P1]
  AUTH --> FC1[FC-1 fragment]
```

### §VI.2.7 Deep dives

#### §VI.2.7.1 Keys over immediate inputs, never `obs_id` (D3)

Discharges REQ-E2-16 (spend is planned before it happens) and REQ-E2-23. *Invariant:* INV-2 (ratified text, ADR-011 item 1), INV-24, INV-55. A key over the identities of the values read gives early cutoff: a byte-identical re-parse keeps its key, so nothing downstream moves; an unchanged claim projection reuses extraction (REQ-E2-17). Keys over terminal inputs would reuse across a non-deterministic node and produce a Frankenbuild. *Chose* immediate-input keys plus a recorded `CARRIED` gate against a reference; *switch when* cross-URL duplicate bytes exceed 10% (add a content-addressed store first, with closure edges, §VI.5).

#### §VI.2.7.2 Commit ≠ activation; the binding condition (D5, D8)

Discharges REQ-E2-26 and REQ-E2-25 (state metrics). *Invariant:* INV-12, INV-53, INV-54, INV-69. A candidate binds only if (a) its generation is desired, (b) its digest matches, (c) its recorded input keys equal the row's current inputs, (d) the row is current and not purged, and (e) nothing in its lineage is revoked (ADR-020). Otherwise it is kept as an inactive candidate. Rollback mints a new generation and reuses only previously *selected* artifacts. *Chose* one fenced authority per shard with an accumulator; *switch when* a shard's commit rate threatens `bud_l1_parse` (split the shard; never two authorities).

#### §VI.2.7.3 Readiness from version ranges, never a watermark (D13)

Discharges REQ-E2-26 (sealing under a GPU outage). *Invariant:* INV-3, INV-11. Readiness is per-row completeness over a view's required columns, reported per committed version range. An input-consumed watermark is never sufficient (REQ-A6-07). Blocking columns past the seal target re-class to `late`, so fragments seal and compact. *Chose* per-row completeness; *switch when* never: watermarks are refused.

#### §VI.2.7.4 Determinism classes (D11)

Discharges REQ-E2-23. *Invariant:* INV-2, INV-55. `deterministic` columns pass a sampled recompute audit at 10⁻⁴ of new bindings per day; `numeric_equivalent` columns bind only from certified runtimes (§VI.3.7); `stochastic` outputs are persisted, and the first selected output is final. *Chose* three classes; *switch when* an audit fails: the column moves class and its activations block.

### §VI.2.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| A thin control layer over the table (registry, in-table bindings, planner) | state lives with the data; one code path for streaming and bulk | — | ADR-011 |
| Orchestrator-held state | ≈ 5.1×10⁶ cells outside the table drift from it | — | — |
| Stream processor with two-phase-commit sinks | couples correctness to the engine's checkpoint | — | — |
| Per-row transactions across tables | a coordinator per row at 7×10⁴/s | — | — |
| Column presence as completeness | cannot tell `VALID_NULL` from pending | — | ADR-011 |
| Deep (terminal-input) keys | unsafe across stochastic nodes | — | ADR-011 |
| Projection-gated claim extraction | literal claims; cosmetic edits that change the projection re-extract | never weaker than the exact projection | ADR-009, ADR-031 |

### §VI.2.9 Failure modes & drills

Drill ids number `25_E2` §7's rows in table order (Synthesis ruling, as §VI.1.9).

| Fault | Detection (§VI.2.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| A late old-generation embedding after a new one is desired | reject counts by reason | stored inactive; never bound | INV-12 | E2-FD-1 |
| Rollback meets an abandoned in-flight result | reuse-count assertion | only selected artifacts reused | INV-12, INV-2 | E2-FD-2 |
| A GPU worker writes positionally after sorting by length | row-id digest rejects | file rejected; re-leased | INV-54 | E2-FD-3 |
| An extractor turns 40% of dates into NULL | `VALID_NULL` drift per slice | activation blocked | INV-8, INV-53 | E2-FD-5 |
| A poison input on every retry | `FAILED_*` rate; OPEN-fragment age | `FAILED_TERMINAL(exhausted)`; fragment seals | INV-3 | E2-FD-6 |
| A purged row looks "missing" to the planner | resurrection test | tombstoned rows terminal; deny set at replay | INV-4 | E2-FD-7 |
| A whitespace-only extractor fix | impact plan ≈ 0 GPU-h | early cutoff on projections | INV-24, INV-6 | E2-FD-10 |
| A 2 h write-pool outage | `l1i.derive`; seal lag | vector optional; `late` re-class; drain | INV-11, INV-3 | E2-FD-16 |

### §VI.2.10 Evolution

- **v0:** S = 1; the planner is a topological loop; in-process execution; the registry as a file; G-CPU and G-EMB in one process on one GPU (REQ-E2-27).
- **Design point:** 64 shards, stage groups on a streaming executor, per-shard authority with an accumulator, fragment summaries, impact plans, dual-write migrations, periodic aggregate side tables.
- **100×:** the same contracts; incremental maintenance for an aggregate that misses its lag; automated approval tiers for impact plans.
- **Deliberately not built:** a per-row lineage edge store (≈ 10¹² edges; the row is the trace, forward lineage goes through summaries); a cross-URL content-addressed store before closure edges exist (§VI.5).

### §VI.2.11 Observability & evaluation

- **Metrics** (REQ-E2-25): per (column, generation, slice) state shares, `VALID_NULL` drift, failure rates, carry ratio, duplicate-execution ratio, reject counts by reason, OPEN-fragment age, `l1i.derive`; impact plan vs actual spend; recompute-audit failures.
- **SLIs:** L1c (content head advance) and the derive share of L1i (§III.5, §XII.2).
- **K1 gate class:** a column-definition change is class X (extractors, classifiers) or class M (models, spaces), and its `building → serving` move needs the CT-345 record plus CT-354 verdicts (§XII.1).

### §VI.2.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Acceptance outcome | Layer (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-E2-01, -02, -04, -07 | S0 | registry fixtures → mismatched type, missing digest list and cycle rejected; perturbation changes the key | L0, L1 | deterministic |
| REQ-E2-03, -05, -06, -13, -17, -18, -19, -20, REQ-X2-17 | S0 | key, state and reuse fixtures → identical re-parse keeps the key; three distinct states; chrome-only refresh makes zero LLM calls; appends = payload observations ± 0.1% | L1, L4 | deterministic |
| REQ-E2-08, -09, -10, -11, -12, -15, REQ-A6-02 | S0 | DST with zombies, late results and crashes → no backward move, no misbinding, summaries match rows | L3 | deterministic |
| REQ-E2-14, -16, -21, -22, -24, REQ-A6-07 | S0 | planner kill-and-restart, delayed sink, resurrection and lineage runs → remaining diff equals the re-emitted set; only affected views blocked; nothing derived for purged rows | L3, L4 | deterministic |
| REQ-E2-23, -25, -26 | S0 | audit, metric-catalogue lint, 2 h GPU outage → audit blocks; no OPEN fragment past target | L0, L7 | deterministic |
| REQ-X2-23, REQ-X2-34, REQ-E2-27 | S0 | schema lint; REQ-X1e-04's bake fixture; the v0 stage passes the listed REQs | L0, L5 | deterministic |
| REQ-A7-04 | spec | O4 reads the HD-2 text → two modes and three clocks named | — | agentic |

**Part XIII walk REQs exercising this section:** REQ-X1a-02 (§XIII.1), REQ-X1d-01 (§XIII.4), REQ-X1e-04 (§XIII.5).

**Hardening hook** (`61_X4` §5.5, E2 row; §XV.3). *Day-one hook:* `artifact_key`, the binding condition, CT-134…140. *Configured off at v0:* the streaming executor, per-shard authority, impact-plan approvals. *Simulation proof:* replay with duplicates, reordering, missing partitions and worker loss reaches the same state (REQ-A6-13). *Cashed in:* S8.

### §VI.2.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-004, 2026-01-13; CL-417): typed columns with declared dependencies, completeness as column presence, ideal-minus-actual planning on one code path.
> - **DISCLOSED** (S-003, event 2026-11-05; CL-060): a per-page similarity hash decides re-embed or reuse.
> - **UNKNOWN** (S-004, 2026-01-13): whether artifact keys or explicit binding states exist is not described.

## §VI.3 Batch GPU and the shared model-serving plane

### §VI.3.1 Problem & product contract

- **In scope:** the one model-serving plane for both paths (Q-38 C5): the CT-016 envelope and its profiles, the model registry and model sets, runtime certificates and canaries, read sub-pools per region, the home write pool, the class register (origin × stage) and its protection order, lending, capacity for migrations, usage records and backpressure out of the pools.
- **Out of scope:** which model a caller picks (§VIII.2, §IX.4, §VII.2), LLM routing policy across providers (§X.4 owns it; ADR-019), training (HD-9).
- **Assumptions:** off-the-shelf models; on-demand list price $11.06 per GPU-h (`H:gpu_usd_h`, price book v2, GCP a3-highgpu-8g in us-central1, 2026-11-30); two read regions at the design point.
- **The hard part:** keep interactive p99 intact while backfills, re-embeds and claim extraction share the same hardware class, and never let a model or runtime change alter a vector silently.

Every model user cites its class and pool here (§III.2 seam).

### §VI.3.2 Requirements

**Functional (top three first).**

- **REQ-E3-01 (MUST)** `stage: S0` Every model call (encode, score, highlight, classify, generate; interactive or batch; self-hosted or external) goes through CT-016 with a profile id, a model digest or route version, and an ExecContext or BatchContext. *Acceptance:* a static check finds no model invocation outside the gateway client; an integration test calls each task type. *(source: `26_E3`)*
- **REQ-E3-03 (MUST)** `stage: S0` A call executes exactly the named model digest on a certified runtime, or fails with `MODEL_NOT_SERVED_IN_REGION` or `UNCERTIFIED_RUNTIME`. No call is served by a substitute model (INV-E3-b [INV-58]). *Acceptance:* removing a model's deployment makes its calls fail with the code; no response ever carries a different `model_digest` from the request. *(source: `26_E3`)*
- **REQ-E3-07 (MUST)** `stage: S0` Release manifests name one or two bindable model sets, and a request binds exactly one (CT-E3-4 [CT-144]). The read path binds it in `M`, and every model call on a request uses only roles of its bound `M`. *Acceptance:* trace audit across hedges and partial retries; a mid-request model-set change has no effect on in-flight requests. *(text as amended by ADR-016 item 7)* *(source: `26_E3`; ADR-016, ADR-018)*
- **REQ-E3-05 (MUST)** `stage: S0` Model artifacts are content-addressed (`model_id`), licence-gated at registration, mirrored per region before deployment, and resolved only from the regional mirror. *Acceptance:* a registry audit; a runtime with external network access denied starts and serves. *(source: `26_E3`; ADR-020)*
  - *Amended by ADR-020 item 2:* the licence gate runs before any quality gate and records the licence id and version, the evidence URL with its retrieval date, the reviewer and the date.
- **REQ-E3-06 (MUST)** `stage: S0` `runtime_id` covers engine and version, kernels, dtype, hardware class, driver, pooling and padding configuration. Any change creates a new runtime and expires its certificates. *Acceptance:* a perturbation test per component yields a new `runtime_id` and an uncertified state. *(source: `26_E3`; ADR-020)*
- **REQ-E3-08 (MUST)** `stage: S5` — its acceptance needs a second region (cold second-region encoder); readiness gating itself exists from S0. G5 activates a manifest in region r only if CT-E3-5 [CT-145] reports its `M` `servable ∧ floor_met` in r. A model set leaves in-rotation capacity only after the newest manifest naming it is older than 2× the hot window. Pinned model sets keep an archive deployment for the pin retention. *Acceptance:* activation with a cold second-region encoder is refused; a pinned replay after 6 days succeeds without a latency SLO. *(source: `26_E3`; ADR-017, ADR-020)*
  - *Amended by ADR-074 §7 (Q-43(c)):* the acceptance is folded as amended.
  - *Amended by ADR-017 item 6:* a model set named as a rollback target on an open migration record keeps `servable ∧ floor_met` in every region until the bake closes (REQ-X2-39); its encoder co-resides in the Q sub-pool.
- **REQ-E3-11 (MUST)** `stage: S5` — a second region. Model calls are served only in the request's region. Failover is request-level at the gateway shell (INV-10). *Acceptance:* the second-region-encoder-down test serves lexical contingencies with notices or fails requests over at request level. *(source: `26_E3`)*
  - *Amended by ADR-074 §7 (Q-43(c)):* the failover clause and the acceptance are folded as amended.
- **REQ-E3-12 (MUST)** `stage: S0` Write-pool classes are scheduled in the order `fresh-embed` > `fresh-extract` > `meta` > `dual-write` > `repair` > `backfill` > `shadow`. Fresh classes have reserved shares, and preemption between classes happens only at work-item boundaries. *Acceptance:* a backfill launched at full scale leaves `fresh-embed` queue age p50 within `bud_l1_embed`. *(source: `26_E3`; ADR-019)*
  - *Amended by ADR-019 item 1:* one class register with two axes (origin `fresh` | `refresh` | `discovery` | `dual-write` | `repair` | `backfill` | `shadow` × resource stage `embed` | `extract` | `classify` | `doc-model`, plus `resolve` per ADR-073) and one protection order `fresh` > `refresh` > `discovery` > `dual-write` > `repair` > `backfill` > `shadow`; E3's `fresh-embed`, `fresh-extract` and `meta` map onto it, and `meta` becomes the CPU stage `meta-touch` (REQ-X2-42).
- **REQ-X2-42 (MUST)** `stage: S8 (simulation at S0)` One class register (origin × stage) and one protection order, with `repair` ≥ 10% of non-reserved capacity. *Acceptance:* a write-pool backlog drill during a migration shows no serving generation and no repair starved. *(source: `59_X2`, cluster `model-migration`)*
  - *Stage (O4-decomposability-3):* the tag now matches §VI.3.12. The class register and the protection order are day-one hooks from S0. Isolated pools and lending are configured off at v0, and their simulation (`repair` ≥ 10% protected) is due at S0.
- **REQ-X2-89 (MUST)** `stage: S0` The E3 class register has the `resolve` stage, and worksheet v2 carries the ER verifier line under it. Every price-book or ceiling row handed over by ADR-073 §7 exists, with a value or `placeholder`. *Acceptance:* the class-register lint finds `resolve`. The capacity output lists the verifier line with its disposing ADR, and its "unapplied" section lists any row that is still a placeholder. *(source: `59_X2`, ADR-073 §2, §7; ADR-073)*
- **REQ-E3-14 (MUST)** `stage: S0` Batch outputs are written by stable row id regardless of internal batch order, and include `runtime_cert_id` and a canary result (CT-E3-6 [CT-146]). *Acceptance:* a length-sorted batch binds correctly (REQ-E2-11); a missing canary field rejects the candidate. *(source: `26_E3`)*
- **REQ-E3-16 (MUST)** `stage: S0` Pools publish CT-E3-7 [CT-147] every ≤ 10 s. The E2 planner throttles lower classes first, and C2 reduces discovery, then T2, then T1 refresh admission on sustained RED of a fresh class. Accepted observations are never dropped. *Acceptance:* a 2 h write-pool outage drill shows C2 admission reduced and zero dropped observations. *(source: `26_E3`; ADR-019)*
- **REQ-E3-18 (MUST)** `stage: S0` Shared LLM pools salt KV prefix caches per tenant and compliance profile. Purge and ZDR rules apply to query-embedding and prefix caches. *Acceptance:* a cross-tenant cache-hit test finds zero hits; the purge test drops salted entries. *(source: `26_E3`)*
- **REQ-E3-22 (MUST)** `stage: S0` Migrations above a threshold (PROPOSED > 10⁴ GPU-h) carry a capacity plan in the impact plan: block size and dates (2,048 GPUs in the plan of record), spot top-up, lending, drain deadlines, and dual-write cost per day. *Acceptance:* the impact-plan schema check; a migration rehearsal at prior scale. *(source: `26_E3`; ADR-017, ADR-019)*
  - *Amended by ADR-075 via ADR-017 (Q-43(a)):* the source's "documented ceiling" was price book v1's block limit (ADR-017). On GCP the block is DWS calendar mode: requests of ≤ 80 GPU VMs, booked ≥ 87 h ahead, so 2,048 GPUs is ≥ 4 requests, and a fleet-wide ceiling is unverified (`65_X6` F9).
- **REQ-E3-25 (MUST)** `stage: S0` v0 implements the same CT-016, registry, model sets, certificates, canaries and usage records on a single GPU, with cross-model priority. *Acceptance:* the X4 v0 stage passes REQ-E3-01, -03, -07, -14, -15 and -19. *(source: `26_E3`)*

**Non-functional.**

- **REQ-E3-02 (MUST)** `stage: S0` The gateway maps criticality to priority levels and remaining deadline to a per-request queue timeout. It rejects at dequeue with `DEADLINE_UNMEETABLE` when the remaining time is below the profile's expected service time, and returns `OVERLOADED_DONT_RETRY` at saturation. It never retries internally. *Acceptance:* a load test at 1.5× sub-pool capacity shows zero computed calls past their deadline and zero internal retries. *(source: `26_E3`)* → §VI.3.7, §VI.3.9, §VI.3.11
- **REQ-E3-04 (MUST)** `stage: S0` Batches are formed per priority level; lower levels only fill spare token budget. *Acceptance:* a mixed-criticality test shows no `INTERACTIVE` call delayed by a `JOB` or `BATCH` call beyond one batch window. *(source: `26_E3`)* → §VI.3.7, §VI.3.9, §VI.3.11
- **REQ-E3-09 (MUST)** `stage: S8 (simulation at S0)` — N > 1 pools over three failure domains. Each read sub-pool (Q, H, L; LC if adopted) is a separate deployment spread evenly over three failure domains per region. It is provisioned at `max(floor, ⌈busy × peak × share ÷ 0.6⌉)`, rounded to the domain count. *Acceptance:* the capacity worksheet reproduces 234 + 45 at the design point; a failure-domain-loss drill keeps utilisation ≤ 0.9. *(source: `26_E3`; ADR-019)* → §VI.3.7, §VI.3.9, §VI.3.11
  - *Amended by ADR-019 item 2 and worksheet v2:* the read pool is restated once with sub-pools Q, H, L and V plus an archive deployment; the provisioned total at the design point is `H:read_gpus_provisioned` = 335 (280 primary, 55 secondary), which replaces the 234 + 45 of the acceptance check (DI-248, applied amended).
- **REQ-E3-10 (MUST)** `stage: S8 (simulation at S0)` — lending exists only with separate read and write pools. No write work runs on a read GPU while it is in rotation. Lent GPUs run only `repair`, `backfill` or `shadow` classes, with batches capped at 32,768 tokens. Reclaim completes within 1 s soft and 2 s hard (INV-E3-a [INV-57]). *Acceptance:* drill A [E3-FD-13] passes; a fresh-class item is never observed on a lent GPU. *(source: `26_E3`; ADR-017, ADR-019)* → §VI.3.7, §VI.3.9, §VI.3.11
  - *Amended by ADR-017 item 1:* `dual-write` work for a generation that is bindable nowhere may also run on lent GPUs, scheduled above `repair`; fresh-class work stays off lent GPUs and spot.
- **REQ-E3-13 (MUST)** `stage: S0` Batch work items are sized to finish within 60 s on one GPU of the target class. Leases expire at 2× expected duration. Drain on spot notice, block end or cluster preemption stops leasing and completes or abandons the current item. *Acceptance:* a spot-notice injection loses ≤ 1 item per instance and produces no duplicate bindings. *(source: `26_E3`)* → §VI.3.7, §VI.3.9, §VI.3.11
- **REQ-E3-15 (MUST)** `stage: S0` Every write batch carries a canary row. A canary deviation beyond tolerance rejects the batch, and two failures in 10 min (or an uncorrectable device fault) quarantine the GPU. Read replicas probe every 60 s and before entering rotation (INV-E3-d [INV-60]). *Acceptance:* drill B [E3-FD-14]. *(source: `26_E3`)* → §VI.3.7, §VI.3.9, §VI.3.11
- **REQ-E3-17 (MUST)** `stage: S0` `generate` batch profiles use continuous batching, chunked prefill, prefix caching with a cryptographic, reproducible block hash, and structured output. KV-preemption rate, prefix-hit rate and achieved MFU are exported per profile. *Acceptance:* the K2 metric catalogue lint; a 0% prefix-hit alarm test. *(source: `26_E3`)* → §VI.3.7, §VI.3.9, §VI.3.11
- **REQ-E3-19 (MUST)** `stage: S0` Every GPU-second is recorded in an idempotent usage record (CT-E3-8 [CT-148]) against an owner. Batch work debits an impact-plan or crawl-class reservation and pauses at 1.5× plan. *Acceptance:* the usage sum per owner reconciles with device-time telemetry within 2% daily; an over-budget backfill pauses. *(source: `26_E3`)* → §VI.3.7, §VI.3.9, §VI.3.11
- **REQ-E3-20 (MUST)** `stage: S0` The bake-offs (G2 D11, H4, F2) measure docs/s/GPU (or pairs/s, tokens/s) per profile and hardware class. They feed `mfu_*` and per-stage costs into the worksheet before any profile's design-point sizing is ratified. *Acceptance:* measured values are present in `assumptions.csv` with E-class E4/E5-measured. *(source: `26_E3`; ADR-019)* → §VI.3.7, §VI.3.9, §VI.3.11
- **REQ-E3-21 (SHOULD)** `stage: S0` K2 exposes per sub-pool and class: queue age, in-rotation, lent, reclaim latency, GPU and CPU-stage utilisation, brownout rate, canary failures, and preemption and prefix-hit rates. *Acceptance:* the metric-catalogue lint. *(source: `26_E3`)* → §VI.3.7, §VI.3.9, §VI.3.11
- **REQ-E3-24 (SHOULD)** `stage: S0` A second hardware class enters a profile only with its own certificate and a bake-off showing lower $ per 10⁶ outputs at equal K1 quality. *Acceptance:* bake-off report attached to the profile change. *(source: `26_E3`; ADR-019)* → §VI.3.7, §VI.3.9, §VI.3.11

REQ-E3-23 (the LLM gateway boundary) is defined in §X.4 (R2).

### §VI.3.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| Read GPUs busy | 77.3 | GPUs · mean, all read sub-pools | derived | provisioning is peak ÷ 0.6 over three failure domains, not mean | `H:read_gpus_avg` |
| Read GPUs provisioned | 335 (280 primary, 55 secondary): Q 3+3, H 153+27, L 93+18, V 30+6, archive 1+1 | GPUs · design point | derived | the idle trough is lent, never shared | `H:read_gpus_provisioned`, `H:read_gpus_h_primary` |
| Heavy rerank per execution | 14.6 | GPU-ms · one auto execution | derived | H dominates read busy time; batches ≤ 2 executions | `H:heavy_rerank_gpu_ms` |
| Write GPUs provisioned (C0) | 448: EMB 222, EXT 195, CLS 17, `resolve` 14 | GPUs · home region | derived | reserved shares per class priced at provisioned count (`62_X5` D2) | `H:write_gpus_provisioned` |
| Write troughs | 74.2 | GPUs · provisioned − mean | derived | troughs carry `dual-write` and deferrable work | `H:write_troughs_gpus` |
| Embedding and extraction | 4,081 · 4,242 | GPU-h/day · write path | derived | EMB and EXT pools sized separately | `H:embed_gpu_h_day`, `H:ke_gpu_h_day` |
| Re-embed block | 196,608 booked vs 181,309 used | GPU-h · 2,048 GPUs × 96 h | derived | blocks, not a fleet we cannot reserve | `H:reembed_block_booked_gpu_h`, `H:backfill_gpu_h` |

The ≈ 114 lendable primary read GPUs (`26_E3` D7) were computed on the v1 pool and are a note value; v2 has no lending line.

### §VI.3.4 Interfaces / API

**Core entities.**
- *Model artifact:* `model_id = H(weights, tokenizer, config)`, licence-gated, mirrored per region.
- *Runtime descriptor and certificate:* a hash of engine, kernels, dtype, hardware class, driver, pooling and padding; any change expires certificates.
- *Model set `M`:* roles → models, bound in the read set (§III.6).
- *Pool and class:* read sub-pools Q, H, L, V per region; write pools by stage; classes by origin.

**Contracts** (fields in §III.15).
- **Produces:** CT-016 model gateway (one envelope, profiles `encode`, `score`, `highlight`, `classify`, `generate`; refusal codes `DEADLINE_UNMEETABLE`, `OVERLOADED_DONT_RETRY`, `MODEL_NOT_SERVED_IN_REGION`, `UNCERTIFIED_RUNTIME`; no internal retries; no substitution); CT-141 registry entry; CT-142 serving profile; CT-143 runtime descriptor; CT-144 model set; CT-145 regional readiness (`servable ∧ floor_met`); CT-146 batch execution contract (CT-135 in, CT-136 out with `runtime_cert_id` and canary result); CT-147 pool pressure; CT-148 GPU usage record; CT-307 encode profile.
- **Consumes:** H2's `ExecContext` (deadline → queue timeout, criticality → priority); CT-135 descriptors; CT-139 impact plans (budget owner); CT-152 pressure out.
- **Idempotency:** usage records are idempotent per call or `(work_id, attempt_id)`.

### §VI.3.5 Data model

- **Registry rows** (replicated as regional mirrors): model entries, runtime descriptors, certificates, model sets, the revocation list (ADR-020), the class register.
- **Readiness report** per (region, `M`): per role, in-rotation capacity vs floor.
- **Usage record:** `(owner, class, stage, GPU-s, call or work id)`; internal accounting, not billing.
- **Logical vs physical.** A GPU belongs to exactly one pool at any instant. Movement between families is only by lending, reclaimed within one bounded batch.
- **Retention:** certificates until a runtime change; archive deployments for pinned `M` until `archive_until(M)` (REQ-E5-10).

### §VI.3.6 High-level design

**Data flow.**
1. *Read.* H1, H4, H5 and I1 call CT-016 with an `ExecContext`. The gateway queues per priority, rejects at dequeue if the deadline cannot be met, and runs the bound `M`'s role on a certified runtime in the request's region.
2. *Write.* E2 leases CT-135 descriptors from per-(stage, origin) queues. A write pool batches by token budget, adds a canary row, and writes row-id-tagged candidates with `runtime_cert_id`.
3. *Write.* Pools publish CT-147 queue age every ≤ 10 s; it composes into CT-152 and reaches the planner and C2 admission.
4. *On demand.* Idle read GPUs are lent to `repair`, `backfill`, `shadow` and non-bindable `dual-write`, reclaimed in ≤ 1 s soft / 2 s hard. Migrations add a reserved GPU block (DWS calendar mode).

```
            READ (per region, 3 failure domains)                 WRITE (home only)
 H1/H4/H5/I1 ─CT-016─▶ Q · H · L · V sub-pools ◀─lend/reclaim─▶ EMB · EXT · CLS · resolve
                        │ certified runtime, bound M             │ canary row per batch
                        ▼                                         ▼
               refusal codes, never substitutes        candidates (row ids, cert id) ─▶ §VI.2
 registry: models · runtimes · certificates · model sets · revocations   CT-148 usage ─▶ §XII.4
 CT-145 readiness ─▶ G5 P3          CT-147 queue age ─▶ CT-152 ─▶ planner, C2 admission
```

```mermaid
flowchart TD
  C[callers: H1 H4 H5 I1] -->|CT-016| GW[gateway: priority, deadline, refusal]
  GW --> RP[read sub-pools Q H L V]
  RP <-->|lend and reclaim| WP[write pools EMB EXT CLS resolve]
  E2[E2 descriptors] --> WP
  WP -->|row-id candidates + canary| AUTH[E2 commit authority]
  REG[registry and certificates] --> GW
  REG --> WP
  RP --> RR[CT-145 readiness] --> G5[G5 P3]
  WP --> PR[CT-147 pressure] --> PRS[CT-152]
```

### §VI.3.7 Deep dives

#### §VI.3.7.1 Read isolation by whole-GPU ownership and lending

Discharges REQ-E3-09, REQ-E3-10, REQ-E3-02, REQ-E3-04. *Invariant:* INV-57. Interactive and batch work never share a batch, a context or a queue. Sub-pools are provisioned at `max(floor, ⌈busy × peak × share ÷ 0.6⌉)` over three failure domains, so losing one domain leaves utilisation at 0.9. The trough is lent only to evictable classes, with batches ≤ 32,768 tokens. *Chose* lending; *switch when* reclaim p99 exceeds 2 s or a lent-cap breach recurs (lower the cap; never share a GPU).

#### §VI.3.7.2 One class register and one protection order

Discharges REQ-E3-13, REQ-E3-19, REQ-X2-42. *Invariant:* INV-6, INV-16, INV-63. Origin (`fresh`, `refresh`, `discovery`, `dual-write`, `repair`, `backfill`, `shadow`) × resource stage (`embed`, `extract`, `classify`, `doc-model`, `resolve`). The reserved tier is provisioned at peak and never lent, preempted or put on spot; `fresh` runs first up to its cap, then `refresh` : `discovery` at 60 : 30; `repair` keeps ≥ 10% of non-reserved capacity (ADR-019 item 1). Work items finish in ≤ 60 s, inside a spot notice. **Tenant-ingest class** (C3; §XI.3; ADR-077; `69_X9` §1.6): tenant-private corpus documents embed on the write pool at the criticality of their path, `INTERACTIVE` for single upserts and `BATCH` for intake jobs, onboarding and cutover re-embeds, which run in write-pool troughs (`H:write_troughs_gpus`; churn `H:corpus_embed_gpu_h_day` = 85.4 GPU-h/day and the largest onboarding `H:corpus_onboard_max_gpu_h` = 228.5 GPU-h, scenario lines). *Chose* one order across E3, E4 and E5; *switch when* a measured class starves (re-weight inside the tier, never reorder tiers).

#### §VI.3.7.3 Correctness never depends on the GPU

Discharges REQ-E3-15, REQ-E3-17, REQ-E3-20, REQ-E3-24. *Invariant:* INV-58, INV-60, INV-54. Each write batch carries a canary row whose output must match its certified value; two failures in 10 min quarantine the GPU. Any runtime change expires certificates. Claim extraction uses continuous batching, chunked prefill and prefix caching with a reproducible block hash; prefill/decode disaggregation is refused for batch (no TTFT objective). *Chose* in-band canaries; *switch when* never: an uncertified runtime cannot bind.

#### §VI.3.7.4 Migrations buy time with blocks

Discharges REQ-E3-13 and REQ-E3-22. *Invariant:* INV-6, INV-12. A full re-embed books 2,048 GPUs × 96 h (`H:reembed_block_booked_gpu_h`) as a reserved GPU block in DWS calendar mode: a request reserves 1–80 GPU VMs (≤ 640 H100s) for 1–90 days, starts ≥ 87 h after it is made and takes no CUD, so the block is ≥ 4 requests at $5.20 per GPU-hour; a fleet-wide calendar-mode ceiling was not read (UNVERIFIED; ADR-017, `65_X6` F9); fresh work never runs on spot or a block, except ADR-017's `W_both` reservation. *Chose* a block plus troughs and lending; *switch when* a re-embed outgrows a week of block time (rolling re-derivation by tier, §VI.3.10).

### §VI.3.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| One plane, two pool families, GPU-granular ownership | isolation without per-request interference | — | ADR-019 |
| Shared GPUs with priority only | a backfill raises query p99 | — | ADR-019 |
| Lending idle read capacity to evictable classes | uses the trough without capacity risk to reads | reclaim p99 > 2 s | ADR-017, ADR-019 |
| Autoscaling the read pool from zero | cold starts at peak | — | — |
| Reserved GPU block (DWS calendar mode) + Spot + lending for migrations | reservable ≥ 87 h ahead; drain on notice | re-embed > one week of block | ADR-017 |
| A standing 4,000-GPU fleet | idle between migrations; no verified calendar-mode ceiling covers it (ADR-017) | — | ADR-017 |
| Hedging `encode` only | cheap, idempotent | — | ADR-018 |
| A second hardware class | only on measured $ per 10⁶ outputs at equal K1 quality | a bake-off wins | ADR-019 |

### §VI.3.9 Failure modes & drills

Drill ids number `26_E3` §8's rows in table order, then drills A–C as E3-FD-13…15 (Synthesis ruling, as §VI.1.9).

| Fault | Detection (§VI.3.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Heavy sub-pool overload at peak | queue-age p99; `DEADLINE_UNMEETABLE` rate | reject at dequeue; light-only fallback with notice; reclaim lent GPUs | INV-8, INV-57 | E3-FD-1 |
| Loss of one failure domain | in-rotation drop | utilisation 0.6 → 0.9; reclaim all lent GPUs | INV-57 | E3-FD-2 |
| Release activates before the second-region encoder is warm | P3 readiness check | activation refused | INV-59 | E3-FD-9 |
| A lent GPU will not yield | reclaim latency > 2 s | hard kill; item re-leased; lent cap lowered | INV-57 | E3-FD-11 |
| Reclaim storm: 3× traffic with 60% of H lent | in-rotation vs demand ÷ 0.6 | in-rotation restored within 2 s | INV-57 | E3-FD-13 |
| Zombie runtime: padding side flipped on one host | canary failure | nothing binds; host quarantined | INV-60 | E3-FD-14 |
| Migration under spot loss at hour 40 | progress vs plan | no duplicate bindings; switch waits; plan re-priced | INV-12, INV-65 | E3-FD-15 |

### §VI.3.10 Evolution

- **v0:** one GPU; Q, L, H and EMB co-resident in one process with cross-model priority by a rate limiter; the same CT-016, registry, model sets, certificates and canaries (REQ-E3-25).
- **Design point:** isolated pools, three failure domains, lending, block-based migrations, continuous-batching extraction (`H:write_gpus_provisioned`, `H:read_gpus_provisioned`).
- **100×:** read stays QPS-driven, not corpus-driven. The write pool and migrations grow linearly; a full re-embed no block can buy in a week becomes continuous rolling re-derivation by tier (T0 first, T2 over a quarter).
- **Deliberately not built:** a write pool outside the home region before C3; cross-region model calls; any model substitution. Each would break INV-10 or INV-58 for a capacity gain the read pool does not need.

### §VI.3.11 Observability & evaluation

- **Metrics** (REQ-E3-21): per sub-pool and class queue age, in-rotation, lent, reclaim latency, GPU and CPU-stage utilisation, brownout rate, canary failures, preemption and prefix-hit rates, achieved MFU; usage reconciled with device time (≤ 2% daily).
- **SLIs:** the model share of read-path latency (`slo_auto_p99` 2,500 ms, server-side, gateway ingress to last byte); `fresh` queue age against `bud_l1_embed` on L1i (§III.5, §XII.2).
- **K1 gate class:** a runtime, kernel or hardware change is class N (the CT-308 certificate); a new model or space is class M (§XII.1).

### §VI.3.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Acceptance outcome | Layer (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-E3-01, -05, -06, -21, REQ-X2-89 | S0 | static checks and lints → no model call outside the gateway; perturbation yields a new `runtime_id`; class register has `resolve` | L0, L1 | deterministic |
| REQ-E3-02, -03, -04 | S0 | load test at 1.5× capacity → zero calls computed past deadline; no substitute digest | L4, L7 | deterministic |
| REQ-E3-07, -08, -11 | S0, S5 | trace audit across hedges; cold-second-region-encoder activation refused; encoder-down requests fail over at request level | L4 | deterministic |
| REQ-E3-09, -10, REQ-X2-42 | S8 (simulation at S0) | two pools with lending under DST → `repair` ≥ 10% protected; reclaim ≤ 2 s; drill E3-FD-13 | L3, L7 | deterministic |
| REQ-E3-12, -13, -14, -15, -16 | S0 | backfill at full scale, spot-notice injection, length-sorted batch, drill E3-FD-14, 2 h outage → `fresh` within budget; no duplicate binding | L3, L4 | deterministic |
| REQ-E3-17, -18, -19, -22 | S0 | metric lint, cross-tenant cache test, usage reconciliation, impact-plan schema check | L0, L4 | deterministic |
| REQ-E3-20, -24 | S0 | bake-off reports → measured `mfu_*` in `assumptions.csv`; a second class only with a winning report | L6 | agentic |
| REQ-E3-25 | S0 | the v0 stage passes REQ-E3-01, -03, -07, -14, -15, -19 | L5 | deterministic |

**Part XIII walk REQs exercising this section:** REQ-X1c-09 (§XIII.3), REQ-X1e-05, REQ-X1e-06, REQ-X1e-12 (§XIII.5).

**Hardening hook** (`61_X4` §5.5, E3 row; §XV.3). *Day-one hook:* the CT-016 envelope, model sets, certificates, the class register. *Configured off at v0:* isolated pools, lending, reserved GPU blocks (DWS calendar mode). *Simulation proof:* two pools with lending; `repair` ≥ 10% protected (REQ-X2-42). *Cashed in:* S8, S9.

### §VI.3.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-003, event 2026-11-05; CL-039, CL-449): owned GPU fleets, and embedding migrations dual-write and backfill on up to 4,000 GPUs.
> - **UNKNOWN** (S-003, 2026-11-05): pool isolation and lending.

## §VI.4 Change propagation and the fresh path

### §VI.4.1 Problem & product contract

- **In scope:** the change log as committed version histories, doorbells, keyed feeds written in-commit (FC-1 first), the edge register and consumer classes (P, V, R, X), ordering and exactly-once effects, work transport and quarantine, the L1i hop budget with hold-then-degrade, the fresh class, the pressure register and admission ladder, replay and resync, the replication stream, the broadcast class, outbox relays and propagation stamps.
- **Out of scope:** what is derived (§VI.2), publication P1–P7 (§VIII.5), segment transport across regions (§VIII.5, Q-38 C2), lane definitions and SLIs (§III.5, §XII.2).
- **Assumptions:** release cadence Δ = 60 s (PROPOSED, §VIII.5); L1i p50 ≤ 300 s, p99 ≤ 1,800 s; L1i[fresh] p50 ≤ 120 s, p99 ≤ 300 s.
- **The hard part:** make a page searchable in about two minutes, exactly once, while losing every message costs only latency and no consumer anywhere can stall the crawl.

It serves the freshness lanes L1c, L1i and L1i[fresh] (§III.5) and the FC-1 contract (§III.8).

### §VI.4.2 Requirements

**Functional (top three first).**

- **REQ-E4-01 (MUST)** `stage: S0` Each table shard's committed version history, with a per-commit op summary, is the sole authority for change consumption. Consumers persist positions `(table, shard, version)` or `(feed, partition, seq)` and reach identical state from committed history alone (INV-E4-a [INV-61]). *Acceptance:* the drop-all-doorbells drill yields an identical final state, with added latency ≤ `feed_poll_s`. *(source: `27_E4`)*
- **REQ-E4-03 (MUST)** `stage: S0` Keyed feeds are written as feed fragments referenced by the producing commit (an in-commit outbox), with contiguous per-partition seq. No feed record is written by a separate post-commit step. *Acceptance:* crash injection at every commit step never yields a record without its row version, or a row version without its due record. *(source: `27_E4`)*
- **REQ-E4-12 (MUST)** `stage: S0` The docs shard committer assigns `doc_gen` as the count of current-row advances and applies observations apply-if-newer under W1. A late older observation creates no docs row version and no FC-1 record, and stays in history. *Acceptance:* deliver `t2` then `t1` for one document: the current row is `t2`, history holds both, and FC-1 emits once. *(source: `27_E4`)*
- **REQ-E4-02 (MUST)** `stage: S0` Doorbells (CT-E4-1 [CT-149]) are published only after the commit and carry `(v_prev, v_now)`. A consumer that sees a gap reads the version log. Every consumer also polls at ≤ 5 s. *Acceptance:* injected loss, duplication and reordering of doorbells produce no state difference. *(source: `27_E4`)*
- **REQ-E4-04 (MUST)** `stage: S0` FC-1 records carry `{doc_key, obs_id, doc_gen, op, t_fetch, t_pub, digest, artifact keys including claim_input}`. They are ordered per partition by seq and per `doc_key` by `doc_gen`, carry withdrawals in band, and are retained 7 days independently of table-version retention, with tombstones retained at least as long. *Acceptance:* a consumer resumes at 6 days 23 h, and gets `RESYNC_REQUIRED` at 7 days 1 h. *(source: `27_E4`; ADR-031)*
- **REQ-E4-05 (MUST)** `stage: S0` Every feed partition advances `emitted_through_v` with every commit of its producing shard, records or not. *Acceptance:* an idle partition's heartbeat advances; a consumer asserts completeness through a cut. *(source: `27_E4`)*
- **REQ-E4-06 (MUST)** `stage: S8 (simulation at S0)` — resharding exists only with N > 1 shards. Resharding writes partition lineage. Consumers apply a parent through its closing seq before any child. *Acceptance:* a split from 64 to 128 under load preserves per-key order for P-class consumers. *(source: `27_E4`)*
- **REQ-E4-07 (MUST)** `stage: S0` Every transported edge declares its consumer class (P, V, R, X), effect key and position rule in the edge register. *Acceptance:* a lint over the register; per-class fault-injection tests. *(source: `27_E4`; ADR-010, ADR-049)*
  - *Amended by ADR-010 item 5 and ADR-049 §6–§7:* the register gains the previously unowned edges (outlinks → C1, the link graph, the parse-time robots-directive emission, the FC-1 `withdraw` emitter).
- **REQ-X2-20 (MUST)** `stage: S0` `docs.outlinks → C1` is an edge-register row with transport, class, effect key, position, retention ≥ 7 days and a pressure rule (as REQ-X1a-03). *Acceptance:* a replayed batch has no second effect, and under RED no accepted candidate is lost. *(source: `59_X2`, cluster `dataflow-index-publication`)*
- **REQ-E4-08 (MUST)** `stage: S0` A P-class consumer with an owned table sink commits its position in the same commit as its effects. Other classes advance positions only after their effects are durable. *Acceptance:* a crash between effect and position makes the replay a no-op. *(source: `27_E4`; ADR-010)*
- **REQ-E4-09 (MUST)** `stage: S0` V-class apply orders by the logical version the feed contract names, never by arrival order or wall clock. *Acceptance:* reversed delivery of 10⁶ records produces an identical state. *(source: `27_E4`)*
- **REQ-E4-10 (MUST)** `stage: S0` An R-class id registry's retention is ≥ the declared replay horizon of every source feeding it, plus the maximum redelivery delay and a slack. Ids older than the horizon are refused and counted (INV-E4-b [INV-62]). *Acceptance:* a config lint rejects a shorter horizon; an expired-id replay is refused and counted. *(source: `27_E4`)*
- **REQ-E4-11 (MUST)** `stage: S0` Cursor stores are CAS-fenced on `consumer_epoch`. A superseded instance can neither advance nor rewind a position. *Acceptance:* the zombie-consumer drill yields zero accepted stale writes. *(source: `27_E4`)*
- **REQ-E4-13 (SHOULD)** `stage: S0` `obs` and `docs` use the same shard function of the identity key. Alias and `rel=canonical` observations are forwarded by `doc_key`. *Acceptance:* the shard-local fraction is reported; correctness holds when 100% of rows cross shards. *(source: `27_E4`; ADR-008)*
- **REQ-E4-14 (MUST)** `stage: S0` Work descriptors travel on per-(stage group, class) leased queues with heartbeats at ≤ lease/3, a fresh `attempt_id` per lease and at-least-once delivery, carrying pointers only. *Acceptance:* killing workers mid-lease yields exactly one binding per slot. *(source: `27_E4`)*
- **REQ-E4-15 (MUST)** `stage: S0` After `max_attempts`, a descriptor is quarantined with its reason, and its rows become `FAILED_TERMINAL`. Quarantine retention exceeds source retention. Redrive goes through the planner after a fix, or by a logged operator action. *Acceptance:* the poison-PDF drill seals its fragment; redrive after the fix produces bindings. *(source: `27_E4`)*
  - *Clarified (O5-ke-data-8; `27_E4` D5):* `max_attempts` = 5 leases per descriptor (PROPOSED), the same budget as REQ-E2-07.
- **REQ-E4-24 (MUST)** `stage: S0` `RESYNC_REQUIRED` carries a root-registered snapshot handle. The snapshot read is chunked and resumable, its merge with the tail is version-monotone, the snapshot excludes removals, and replays apply the current deny set and definitions. *Acceptance:* a resync with suppressions injected mid-resync resurrects nothing. *(source: `27_E4`)*
- **REQ-E4-26 (MUST)** `stage: S5` — a second region (replication stream). The replication stream ships each shard's versions in order, objects before metadata. A read region exposes only replicated cuts, and the replication policy filters region- and tenant-scoped data. *Acceptance:* killing replication mid-version never lets a region read a version whose objects are missing. *(source: `27_E4`)*
  - *Amended by ADR-074 §7 (Q-43(c)):* the filter clause is folded as amended.
- **REQ-E4-27 (MUST)** `stage: S5` — its acceptance partitions a region; the broadcast class itself exists from S0. Control tables use the broadcast class: epoch snapshots plus deltas, epoch acknowledgements, and a per-table staleness policy (fail-closed for the deny set at `D_max`; fail-static for registries). *Acceptance:* a region partitioned from deltas fails closed at `D_max`. *(source: `27_E4`)*
- **REQ-E4-28 (MUST)** `stage: S0` Stores outside the substrate publish effects through an outbox in the state change's transaction, with a fenced relay that assigns stable event ids and routes by entity key. *Acceptance:* crash injection at every relay step loses and invents no events. *(source: `27_E4`)*
- **REQ-E4-30 (MUST)** `stage: S0` v0 implements the same contracts with polling and no broker, one queue per class, file-backed feeds and S = 1. *Acceptance:* the X4 v0 stage passes REQ-E4-01, -03, -08, -12, -21 and -24. *(source: `27_E4`)*

**Non-functional.**

- **REQ-X2-19 (MUST)** `stage: S0` The L1i allocation puts each hop in exactly one `bud_l1_*` line, summing to 300 s. *Acceptance:* the worksheet sum, and K2 component metrics per line. *(source: `59_X2`, cluster `dataflow-index-publication`)* → §VI.4.7, §VI.4.9, §VI.4.11
- **REQ-E4-17 (MUST)** `stage: S0` Every document version carries CT-E4-9 [CT-156] stamps. K2 computes L1c and L1i exactly from them, with per-hop mergeable histograms by class, tier and region. *Acceptance:* ≥ 99.9% of released versions are fully stamped, and the hop sum equals the end-to-end value. *(source: `27_E4`; ADR-010)* → §VI.4.7, §VI.4.9, §VI.4.11
- **REQ-E4-19 (MUST)** `stage: S0` The `fresh` class has strict dequeue priority at every L1i-critical stage and a 5 s G-EMB flush deadline, capped at 10% of stage capacity. Excess is demoted and counted. *Acceptance:* a ×5 fresh surge keeps L1i[fresh] p99 ≤ 300 s; a ×50 misclassified flood keeps refresh first-attempt age within budget. *(source: `27_E4`; ADR-010)* → §VI.4.7, §VI.4.9, §VI.4.11
- **REQ-E4-16 (MUST)** `stage: S0` Queue autoscaling and alarms use first-attempt age and backlog work-seconds per class, never message count alone. Retry age is reported separately. *Acceptance:* a retry storm does not move first-attempt age; the metric catalogue lint passes. *(source: `27_E4`)* → §VI.4.7, §VI.4.9, §VI.4.11
- **REQ-E4-20 (MUST)** `stage: S0` The pressure register (CT-E4-5 [CT-152]) is published every ≤ 10 s per (stage, class, region), with hysteresis levels. C2, C4, E2 and E3 implement the one ladder of D7 [§VI.4.7]: multiplicative decrease at RED, additive increase after 10 min GREEN. *Acceptance:* in the G-CPU stall drill, discovery admission halves within 5 min of RED, and recovery shows ≤ 2 level flips per hour. *(source: `27_E4`; ADR-011)* → §VI.4.7, §VI.4.9, §VI.4.11
- **REQ-X2-22 (MUST)** `stage: S0` Admission controllers decrease multiplicatively and increase additively, with hysteresis. *Acceptance:* the stall drill drains in ≤ 1.5 T with discovery shed. *(source: `59_X2`, cluster `dataflow-index-publication`)* → §VI.4.7, §VI.4.9, §VI.4.11
- **REQ-E4-21 (MUST)** `stage: S0` Backpressure never drops an accepted observation. Only admission and deferrable classes (shadow, backfill, repair, metadata-only) are shed. TTL-drop applies only to doorbells and demand aggregates (INV-E4-c [INV-63]). *Acceptance:* in a 2 h stall drill, every accepted observation reaches a terminal state. *(source: `27_E4`; ADR-010, ADR-011)* → §VI.4.7, §VI.4.9, §VI.4.11
- **REQ-E4-22 (MUST)** `stage: S0` Cross-stack and cross-region consumers never back-pressure their producers (INV-E4-d [INV-64]). *Acceptance:* with the FC-1 consumer stopped for 3 days, web L1i is unchanged. *(source: `27_E4`; ADR-010)* → §VI.4.7, §VI.4.9, §VI.4.11
- **REQ-E4-23 (MUST)** `stage: S0` First-attempt items older than `sideline_age_s` are sidelined, and a stage's drain rate is capped by its downstream stages' spare capacity. *Acceptance:* after a 20 min stall, arrivals after recovery see steady-state L1i, and no downstream stage turns RED from the drain. *(source: `27_E4`)* → §VI.4.7, §VI.4.9, §VI.4.11
- **REQ-E4-25 (SHOULD)** `stage: S0` A lagging positional consumer may register its position as a retention root up to `cursor_root_cap_h` (PROPOSED 72 h), then resyncs. *Acceptance:* the root cap is enforced; the storage overhead is reported. *(source: `27_E4`; ADR-011)* → §VI.4.7, §VI.4.9, §VI.4.11
  - *Amended by ADR-011 item 4:* only the registered long-lag set (the G5 release coordinator, C1 outlinks intake, resync snapshot handles, K1 eval roots on retained releases) may register such a root; each root has an owner, an age metric and an alarm at 6 h.
- **REQ-E4-29 (SHOULD)** `stage: S0` Canary pages with `lane_hint = fresh` measure L1i end to end per region every minute. *Acceptance:* canary L1i agrees with stamp-derived L1i within 10%. *(source: `27_E4`)* → §VI.4.7, §VI.4.9, §VI.4.11

REQ-E4-18 (hold-then-degrade at P1) is defined in §VIII.5 (R2).

### §VI.4.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| L1i allocation | queue 20 · parse 30 · select 10 · embed 60 · commit 30 · publish 60 · activate 30 · reserve 60 = 300 | s · p50 critical path, one hop per line | derived | each hop in exactly one line (REQ-X2-19) | `H:bud_l1_sum`, `H:bud_l1_reserve` |
| L1i targets | p50 300, p99 1,800; fresh p50 120, p99 300 | s · crawl → retrievable, PROPOSED | role target | the 30 min p99 is a disturbance budget, not a processing budget | `H:slo_l1_p50_s`, `H:slo_l1_p99_s`, `H:slo_l1_fresh_p50_s`, `H:slo_l1_fresh_p99_s` |
| Hold window H | 90 | s · from `t_derive_cpu` | derived | a GPU backlog cannot hold L1i hostage | `H:hold_window_s` |
| Fresh class cap | 10% | of a stage's capacity | derived | bounded strict priority | `H:fresh_stage_cap` |
| FC-1 | 70,602 upserts/s; 17,857 re-observe/s | records/s · payload-bearing docs | derived | in-commit fragments with 7-day roots | `H:fc1_upserts_per_s`, `H:fc1_reobserve_per_s` |
| Replication per secondary | 76.6 TB/day ≈ 7.09 Gbit/s | bytes · segments + content + claims | derived | ordered per-shard shipping, objects before metadata | `H:repl_bytes_per_day`, `H:repl_gbps` |

The stall arithmetic (a stall of T drains in ≈ 3.3 T at 1.3× headroom, ≈ 1.4 T with discovery shed; CL-448) and the ≈ 115 s p50 hop sum (CL-447) are note values (`27_E4` §0, D6).

### §VI.4.4 Interfaces / API

**Core entities.**
- *Position:* `(table, shard, version)` or `(feed, partition, seq)`; a consumer's state is a vector of positions.
- *Feed record:* `{feed, partition, seq, v, key, key_version, op, ptrs, t_fetch, t_pub, lane_hint}`.
- *Edge-register row:* transport, consumer class, effect key, position rule, retention, pressure rule.
- *Pressure record:* per (stage, class, region) first-attempt age, backlog work-seconds, utilisation, level.

**Contracts** (fields in §III.15).
- **Produces:** CT-149 doorbell (a hint, never the authority); CT-150 keyed feed log (realises FC-1, CT-068); CT-151 work queues; CT-152 pressure register; CT-153 outbox relay; CT-154 replication stream and replicated cut; CT-155 broadcast table; CT-156 propagation stamps; CT-073 refined into internal cursor rows with epoch CAS and an opaque, MAC'd, region-bound external token.
- **Consumes:** CT-074 version ranges (§VI.1); CT-135 descriptors (§VI.2); CT-147 (§VI.3); CT-071 deny set as a broadcast table.
- **Idempotency:** effects in preference order — positional, versioned (apply-if-newer), id registry (horizon ≥ replay horizon), external (outbox plus event id) (§III.11).

### §VI.4.5 Data model

- **Feed partition manifest** (versioned with its producing shard): fragments `{seq_lo, seq_hi, v_lo, v_hi, ref}`, `emitted_through_v`, `retention_until`, `root_id`, lineage `{parent, children, closed_at_seq}`.
- **Cursor row:** `{consumer_id, partition, position, consumer_epoch, updated_at}`, CAS on `(position, epoch)`.
- **Work envelope:** `{work_id, attempt_id, class, est_cost_s, t_first_enqueue, attempts, lease_until, sidelined, quarantine_reason}`.
- **Stamps:** `{doc_key, obs_id, t_fetch, t_accept, t_dispatch, t_derive_cpu, t_derive_emb | hold_expired, t_cut, t_rel_pub, t_act[region]}`, ≈ 32 B per version, kept 7 days.
- **Partitioning:** feeds per producing shard; queues per (stage group, origin) (ADR-019 item 1).
- **Retention horizons:** table versions ≈ 24 h; feeds 7 days; cursor roots ≤ 72 h for the registered long-lag set; quarantine longer than its source.

### §VI.4.6 High-level design

**Data flow.**
1. *Write.* A shard commit lands; the committer publishes a doorbell after the commit. Every consumer also polls every ≤ 5 s.
2. *Write.* The docs committer writes FC-1 fragments in the same commit that completes the row's FC-1 column set, with contiguous `seq` and an `emitted_through_v` heartbeat.
3. *Write.* Descriptors travel on leased queues per (stage group, origin); `fresh` dequeues first up to 10%; a version waits ≤ H for optional views, then enters lexical-only.
4. *Read.* A consumer applies by its class rule and commits its position with, or after, its effects.
5. *On demand.* A consumer past the feed's retention gets `RESYNC_REQUIRED`: a root-registered cut snapshot plus the tail, merged version-monotonically.

```
 shard commit (version v) ──doorbell──▶ consumers (poll ≤ 5 s as backstop)
     │ in-commit FC-1 fragments (seq, emitted_through_v, lineage) ─▶ KE (V-class, doc_gen)
     ▼
 CT-151 queues per (stage, origin) ─▶ G-CPU ─▶ select ─▶ G-EMB (hold ≤ 90 s) ─▶ commit ─▶ cut ─▶ P1…P6
     ▲ fresh ≤ 10% strict priority                                         stamps CT-156 at every hop
 CT-152 pressure (age per stage, class, region) ─▶ AIMD admission at C2/C4 (discovery first)
 home ──CT-154 ordered versions, objects before metadata──▶ read region (replicated cut only)
 control tables ──CT-155 epoch snapshot + deltas──▶ enforcement points (deny set fail-closed at D_max)
```

```mermaid
flowchart TD
  CM[shard commit] -->|doorbell| CON[consumers]
  CM -->|poll 5 s| CON
  CM --> FEED[in-commit FC-1 fragments]
  FEED --> KE[KE consumer, V-class]
  Q[queues per stage and origin] --> CPU[G-CPU] --> SEL[select] --> EMB[G-EMB, hold 90 s] --> CUT[cut] --> PUB[P1 to P6]
  PR[CT-152 pressure] --> ADM[C2 and C4 admission]
  CM --> REP[CT-154 replication] --> RR[read region replicated cut]
  CT[control tables] --> BC[CT-155 broadcast]
```

### §VI.4.7 Deep dives

#### §VI.4.7.1 Doorbells over version logs

Discharges REQ-E4-16 and REQ-E4-17 (exact lane measurement from stamps, not message counts). *Invariant:* INV-61, INV-16. A notification only says "look". Losing every doorbell and queue costs at most the 5 s poll. *Chose* positions as the authority; *switch when* the 5 s poll shows in the L1i p50 (push streaming of doorbells, never mailbox semantics).

#### §VI.4.7.2 Exactly-once in preference order

Discharges REQ-E4-21 and REQ-E4-22 indirectly by making replay safe. *Invariant:* INV-13, INV-16, INV-62. Ordered partitions give O(1) dedup per partition; per-key logical versions (`doc_gen`) give horizon-free, order-insensitive apply; id registries are used only where neither exists, with retention ≥ every source's replay horizon plus redelivery. *Chose* position → version → id → external; *switch when* a sink offers neither position nor version (outbox with event ids).

#### §VI.4.7.3 The hop budget and hold-then-degrade (D6)

Discharges REQ-X2-19, REQ-E4-19, REQ-E4-29. *Invariant:* INV-11, INV-3, INV-7. The release cadence (Δ/2 wait plus build plus activation ≈ 80 s) dominates the ≈ 115 s p50, so the fresh class saves ≈ 10 s in steady state and its value shows under pressure. A version waits at most H = 90 s for an optional view, then publishes lexical-only; T0 vector *updates* stay required up to 1,800 s except for `fresh` (ADR-011 item 3). *Chose* hold-then-degrade with a bounded fresh class; *switch when* G5 shortens Δ for the fresh path's index half (lane L1i).

#### §VI.4.7.4 Backpressure is admission, never loss (D7)

Discharges REQ-E4-20, REQ-X2-22, REQ-E4-21, REQ-E4-22, REQ-E4-23, REQ-E4-25. *Invariant:* INV-63, INV-64. Levels come from first-attempt age against each stage's budget with hysteresis. Controllers act only on admission and deferrable classes: ×0.5 per 5 min while RED, +10% per 5 min after 10 min GREEN (ADR-011 item 2). Discovery is shed first; T0, fresh, user fetch and removal are never slowed. Cross-stack and cross-region consumers never throttle producers: retention absorbs lag and `RESYNC_REQUIRED` bounds it. *Chose* one AIMD ladder for C2, C4, E2 and E3; *switch when* K2's calibration (OQ-154) moves the constants.

### §VI.4.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Version history as the log; doorbells as hints | loss costs latency only | — | ADR-011 |
| A broker as the system of record | at-least-once and reordering become correctness problems | — | — |
| In-commit feed fragments | no record without its row, or row without its record | — | ADR-031 |
| A post-commit feed writer | crash window between commit and record | — | — |
| Message-id dedup only | horizons expire; duplicates past the horizon are undetectable | a sink with no position or version | ADR-011 |
| Hold-then-degrade at H = 90 s | GPU incidents cannot breach L1i | OQ-148 calibrates H | ADR-010, ADR-011 |
| Blocking buffers between planes | a KE outage would stall ingestion | — | ADR-011 |
| Ordered version shipping to regions | agnostic to G5's transport choice | — | ADR-015 |

### §VI.4.9 Failure modes & drills

Drill ids number `27_E4` §7's rows in table order (Synthesis ruling, as §VI.1.9).

| Fault | Detection (§VI.4.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Every doorbell dropped for 1 h | consumer lag vs head version | 5 s polling; positions unchanged | INV-61 | E4-FD-1 |
| FC-1 duplicated, reordered, delayed | apply-reject counts | V-class apply on `doc_gen` | INV-13, INV-16 | E4-FD-2 |
| F2 down 3 days, then 9 days | feed lag vs retention | replay; then `RESYNC_REQUIRED` (cut snapshot plus tail). F2 coalesces the backlog by `doc_key`, orders it by value (core types first) and drains it on the reserve plus the lent long-tail share, never the core share and never above the cap: core-type drain ≤ 7 days for outages ≤ 10 days (§VII.2.3; REQ-X11-09; `71_X11` D6; ADR-079 item 9), at `H:ke_drain_days_per_outage_day` (0.667 days per outage day), so the 9-day case drains its core types in ≈ 6 days; the rest becomes coverage debt | INV-4, INV-14 | E4-FD-3 |
| Zombie consumer after failover | stale-epoch CAS rejects | cursor CAS on epoch | INV-12 | E4-FD-5 |
| G-CPU stalls 20 min | first-attempt age; level RED | sideline, pause backfill, halve discovery per 5 min | INV-63 | E4-FD-6 |
| 2 h write-pool GPU outage | `hold_expired` stamps | lexical-only after H; vectors drain later | INV-11, INV-3 | E4-FD-7 |
| Docs shard split 64 → 128 under load | per-key order checker | partition lineage; parent before children | INV-13 | E4-FD-12 |
| KE consumer lags 2 days | cross-stack lag | no backpressure; web L1i unchanged | INV-64 | E4-FD-14 |
| Deny-set deltas stop reaching a region | broadcast epoch age | fail closed past `D_max` | INV-4 | E4-FD-16 |

### §VI.4.10 Evolution

- **v0:** S = 1 per table; consumers poll the version log (no broker); one in-process queue per class; FC-1 as local feed files; cursors in the same embedded store as effects; pressure computed and logged only (REQ-E4-30).
- **Design point:** 64 shards; a doorbell broker; per-(stage, origin) leased queues; pressure wired into C2 and C4; FC-1 fragments with 7-day roots; the replication stream to the second region (us-east4); broadcast tables.
- **100×:** the per-shard commit rate stays flat because shards grow in number; co-partitioning `obs` and `docs` once the alias share is measured; a broker mirror of feed fragments for push consumers.
- **Deliberately not built:** cross-stack backpressure (INV-64); a broker as the authority; a shorter global Δ to buy fresh-path (lane L1i) p50 (G5 owns Δ). Each trades a correctness property for latency the fresh class already provides.

### §VI.4.11 Observability & evaluation

- **Metrics:** per-hop mergeable histograms from stamps by class, tier and region; first-attempt age and backlog work-seconds per (stage, class); retry age separately; pressure level flips per hour; quarantine counts; id-registry refusals; feed lag vs retention; replication lag; broadcast epoch age; canary L1i per region per minute.
- **SLIs:** L1c, L1i, L1i[fresh] (§III.5; computed exactly from CT-156 by K2, §XII.2); the replication lag target is PROPOSED (DI-265 unapplied).
- **K1 gate class:** none for transport; a feed-format change is a migration (§VI.5) with class D evidence.

### §VI.4.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Acceptance outcome | Layer (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-E4-01, -02, -03, -05, -08, -11, -12 | S0 | DST with doorbell loss, crashes and zombies → identical final state; no record without its row; replay is a no-op | L3 | deterministic |
| REQ-E4-04, -09, -10, -24 | S0 | reversed 10⁶ records, horizon lint, resync with injected suppressions → identical state; nothing resurrected; resume at 6 d 23 h, resync at 7 d 1 h | L3, L4 | deterministic |
| REQ-E4-06 | S8 (simulation at S0) | split 64 → 128 under load → per-key order kept | L3 | deterministic |
| REQ-E4-07, -13, REQ-X2-20 | S0 | edge-register lint; replayed outlinks batch has no second effect | L0, L3 | deterministic |
| REQ-E4-14, -15, -16, -23 | S0 | worker kills, poison-PDF drill, retry storm, 20 min stall → one binding per slot; fragment seals; steady L1i after recovery | L3, L7 | deterministic |
| REQ-E4-17, -19, -29, REQ-X2-19 | S0 | stamps and canaries → ≥ 99.9% fully stamped; ×5 fresh surge keeps L1i[fresh] p99 ≤ 300 s; worksheet sum = 300 s | L0, L5, L7 | deterministic |
| REQ-E4-20, -21, -22, -25, REQ-X2-22 | S0 | stall and consumer-stop drills → discovery halves within 5 min of RED; ≤ 2 flips/h; no accepted observation lost; drain ≤ 1.5 T | L7 | deterministic |
| REQ-E4-26, -27 | S5 | replication killed mid-version; region partitioned from deltas → no read of missing objects; fail closed at `D_max` | L4, L7 | deterministic |
| REQ-E4-28, -30 | S0 | relay crash injection; the v0 stage passes REQ-E4-01, -03, -08, -12, -21, -24 | L3, L5 | deterministic |

**Part XIII walk REQs exercising this section:** REQ-X1a-02, REQ-X1a-03, REQ-X1a-05, REQ-X1a-06 (§XIII.1), REQ-X1-08 (§XIII.6).

**Hardening hook** (`61_X4` §5.5, E4 row; §XV.3). *Day-one hook:* doorbells, the keyed feed, apply-if-newer, `RESYNC_REQUIRED`. *Configured off at v0:* the broker, leased queues, pressure wiring, the replication stream. *Simulation proof:* doorbell loss; a consumer restarting beyond retention gets `RESYNC_REQUIRED` (INV-61, INV-62). *Cashed in:* S8, S5.

### §VI.4.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-003, event 2026-11-05; CL-439): queue messages carry pointers between graph nodes, scaling follows input pressure, and a dead-letter queue supports redrive.
> - **UNKNOWN** (S-003, 2026-11-05): how exactly-once effects and feed retention are achieved.

## §VI.5 Backfill, migration and removal purges

### §VI.5.1 Problem & product contract

- **In scope:** the migration controller and its one state machine for every meaning-changing change (embedding space, column definition, repair, predicate version, feed, manifest or segment format, identity policy, reshard); the four cutover modes; the re-embed runbook with Rule T, cohort ramps, staged gates, the tiered bake, rollback and archive horizons; repair after a defect; schema evolution; identity-policy migrations; the copy-class registry, the removal closure, purge cycles, receipts, the PurgeLog and canary purges.
- **Out of scope:** the removal *decision*, bases, the reach table and `D_max` (§III.10, §XII.3); publication mechanics (§VIII.5); K1's gate content (§XII.1).
- **Assumptions:** RM1 p99 ≤ 15 min (read-time authority) and RM2 ≤ 30 days (§III.10); a 7-day pin horizon (`H:pin_retention_days`); about two migrations a year budgeted (`H:migrations_per_year_budget`).
- **The hard part:** change what 10¹¹ stored artifacts mean, or remove one page's bytes from every copy, while serving never mixes two embedding spaces and nothing ever re-materialises a purged input.

It serves the removal contracts of §I.6 and §III.10 and keeps INV-11 across every model change (§III.6).

### §VI.5.2 Requirements

**Functional (top three first).**

- **REQ-E5-01 (MUST)** `stage: S0` Every change that alters the meaning of stored artifacts (§3 [§VI.5.5] kinds) is a `Migration` record (CT-E5-1 [CT-157]) driven by one fenced controller through `proposed → expanding → backfilling → verifying → cutting_over → baking → contracting`. Transitions are CAS with `op_id`. *Acceptance:* a zombie-controller test cannot move a state backwards; a lost transition response resolves by `op_id` lookup. *(source: `28_E5`)*
  - *Clarified (O5-ke-data-7; `28_E5` §3):* the full state set is the one in §VI.5.5. `approved` sits between `proposed` and `expanding`, and `done`, `aborted` and `rolled_back` are terminal.
- **REQ-E5-04 (MUST)** `stage: S0` Atomic migrations never place two generations of a view family in one read set. The switch is one structural release per region, pairing views with their query-side artefacts (CT-066 `models`, CT-E3-4 [CT-144]). *Acceptance:* a read-set audit over the switch window finds no trace with mixed `space_id`s; the FS-20 [`14_B3` FS-20] test refuses an encoder-first release. *(source: `28_E5`; ADR-016, ADR-018)*
- **REQ-E5-20 (MUST)** `stage: S0` `closure(scope, basis)` (CT-E5-4 [CT-160]) covers keys → observations → documents (every generation, inactive candidates, carried-forward successors) → segments (live, retained, every region) → KE claims, statements, revisions, entity pages → job outputs via the citation index → caches. It never auto-expands beyond the basis; related scopes are suggestions only. *Acceptance:* a seeded erasure's closure lists items in every applicable class, and a mirror URL appears only in `related_scopes`. *(source: `28_E5`; ADR-049)*
  - *Tenant scope (`69_X9` D7; ADR-077; §XI.3):* for a tenant-private corpus or a team, `closure(tenant, …)` is crypto-shredding: the corpus is invisible within RM1 under CT-071 scope `tenant_corpus`, its per-corpus DEK is destroyed ≤ 24 h, and the corpus id stays reserved. Single tenant documents are deleted through the tenant-local tombstone log, not through CT-071 per document. Public bases reach corpora only for policy, legal takedown and court order (ruled by Q-46(g), ADR-080 item 7; counsel confirmation open, OQ-478). No hold defers a tenant's own corpus, team or document delete; a copy under a legal preservation obligation moves to the sealed legal-records store under that store's key instead (Q-50; ADR-081 item 1). Restores apply the corpus tombstone logs and CT-071 before any read path opens (INV-178).
- **REQ-E5-02 (MUST)** `stage: S0` At most two versions of any target are live, and a third is refused until one contracts or is abandoned (INV-E5-b [INV-66]). *Acceptance:* registering a third live generation for `doc_vec` fails. *(source: `28_E5`)*
- **REQ-E5-03 (MUST)** `stage: S0` Every target declares a coupling class mapping to exactly one cutover mode (atomic, convergent, bucket-atomic, aggregate-diff). A target with a cross-row consumer is atomic. *Acceptance:* a registry lint rejects a convergent column used as a fusion feature. *(source: `28_E5`)*
- **REQ-E5-05 (MUST)** `stage: S0` Dual-write (or dual-emit) is active before cut C0 is recorded, and the backfill plans from C0. *Acceptance:* every served doc version after C0 has a `to` binding without backfill work. *(source: `28_E5`)*
- **REQ-E5-06 (MUST)** `stage: S0` Cutover requires per-tier parity (|lacking `to`| ≤ |lacking `from`| + δ, δ PROPOSED 10⁻⁴), passing K1 slices in the deployed representation, certificates for every runtime, and E3 readiness (`servable ∧ floor_met`) per region. *Acceptance:* a fixture with 0.1% missing B vectors in T0 blocks cutover. *(source: `28_E5`; ADR-017)*
- **REQ-E5-07 (SHOULD)** `stage: S0` Re-embeds run staged gates after T0 and after T0 + T1, before the T2 backfill. An abort retains `to` as inactive and redirects the remaining reserved capacity. *Acceptance:* a fixture where B loses on T0 slices stops before T2 work is leased. *(source: `28_E5`; ADR-017)*
- **REQ-E5-08 (MUST)** `stage: S5` — a second region (walk (e2), REQ-X4-24). The primary region cuts over first. Read regions cut over after a soak (PROPOSED 24 h). T2 switches by per-replica rolling swap without dual residency, within the N+1 replica floor. *Acceptance:* during the T2 swap, H2 binds release n only when ≥ h_min replicas per shard group have it. *(source: `28_E5`; ADR-016)*
  - *Amended by ADR-016 item 7:* "within the N+1 floor, no blue/green" is replaced by Rule T with `s(r)` surge groups (REQ-X2-31); the 24 h second-region soak is kept.
- **REQ-X2-30 (MUST)** `stage: S5` — per-region model-set choice (walk (e2), REQ-X4-24). A release names ≤ 2 bindable model sets, each with its `QueryEncoderConfig` and views, and closure is checked per set. The per-region model-set choice is a fenced directory pointer, not manifest content. *Acceptance:* REQ-X1-07's soak fixture, with home on M_B, the second region on M_A and releases every Δ. *(source: `59_X2`, cluster `model-migration`)*
  - *Amended by ADR-074 §7 (Q-43(c)):* the acceptance is folded as amended.
- **REQ-X2-31 (MUST)** `stage: S8 (simulation at S0)` — Rule T needs ≥ 2 replicas per shard group (`61_X4` §5.5 E5 row). Rule T: every model set bindable by a request admitted in the last hot window is servable on ≥ h_min(r) in-sync replicas of its shard groups. Plans add `s(r)` surge groups per non-fitting tier, or carry an approved, alarmed `degraded` fallback. *Acceptance:* 3-replica and 2-replica swap drills never bind below h_min without disclosure. *(source: `59_X2`, cluster `model-migration`)*
  - *Cutover gating set (`69_X9` D10; ADR-077; REQ-X9-21):* tenant-private corpora are in the gating set. A corpus manifest records its model sets, corpora re-embed at `BATCH` class in write-pool troughs during a cutover, and no region retires `M_from` while any active corpus lacks new-`M` vectors: Rule T extends to corpus segment sets.
- **REQ-X2-32 (MUST)** `stage: S0` Model-set switches ramp by tenant-sticky cohorts (1 → 10 → 50 → 100%) per region, primary first, and halt on a 6× burn. *Acceptance:* an injected burn halts at the first step (REQ-X1e-13). *(source: `59_X2`, cluster `model-migration`)*
- **REQ-X2-35 (MUST)** `stage: S0` A generation is fresh-class in every tier while bindable in any region, and `dual-write` otherwise. *Acceptance:* REQ-X1e-05's backlog drill during the soak. *(source: `59_X2`, cluster `model-migration`)*
- **REQ-E5-09 (MUST)** `stage: S0` After the last regional cutover, the `from` generation stays dual-maintained for the bake tiers (PROPOSED T0 + T1, 72 h). A rollback inside the bake is one release per region. *Acceptance:* a rollback drill on day 2 restores A in T0/T1 within the G5 reload bound, and T2's dip is reported as residue. *(source: `28_E5`; ADR-016, ADR-017)*
- **REQ-E5-10 (MUST)** `stage: S0` After contract, `from`'s read path (query encoder and segments) stays servable for the pin horizon (7 d), and its fp16 rows for 30 d, inside purge reach. *Acceptance:* a pinned replay of a pre-cutover release succeeds on day 6; an erasure on day 10 removes the A rows. *(source: `28_E5`; ADR-017)*
  - *Amended by ADR-017 item 6:* `archive_until(M) = max(contract + 7 d, the latest expires_at of any retention root whose release names M)`, capped by K1's 180-day frame ceiling.
- **REQ-X2-39 (MUST)** `stage: S0` A rollback target keeps `servable ∧ floor_met` in every region through the bake, and `archive_until(M)` follows retention roots. *Acceptance:* a rollback drill at bake hour 70 activates without warm-up, and a frame replay on day 30 binds M_A. *(source: `59_X2`, cluster `model-migration`)*
- **REQ-E5-11 (MUST)** `stage: S0` At most one atomic migration per view family is in flight. Overlapping migrations apply the affected-set fence (downstream defers rows in the upstream's affected set). *Acceptance:* a concurrent repair + re-embed fixture spends no GPU twice on fenced rows and ends in the same state as the serial order. *(source: `28_E5`)*
- **REQ-E5-13 (MUST)** `stage: S0` CT-E2-1 [CT-134] gains a `revoked` state for definitions, runtimes and models. Artifacts produced under a revoked id are never bound, reused by key, or published (INV-E5-e [INV-69]). *Acceptance:* REQ-A6-02 (ii) extended: a rollback to a pre-defect digest does not reuse any artifact selected under the revoked digest. *(source: `28_E5`; ADR-020)*
  - *Amended by ADR-020 item 1:* revocation is id-level and terminal for definition digests, runtime descriptors, model digests and `EmbeddingSpace`s, recorded in one forward-only revocation list (REQ-X2-43).
- **REQ-X2-43 (MUST)** `stage: S0` Revocation is checked at binding, reuse, publication, readiness and evaluation. *Acceptance:* REQ-A6-02 (ii) extended. *(source: `59_X2`, cluster `model-migration`)*
- **REQ-X2-44 (SHOULD)** `stage: S0` The licence gate re-runs at registration and when each migration enters `proposed`. A licence loss produces a forced-migration plan with a deadline. *Acceptance:* a registry fixture with a changed licence opens a migration record. *(source: `59_X2`, cluster `model-migration`)*
- **REQ-E5-14 (MUST)** `stage: S0` A repair runs contain → scope (forward lineage over current row versions and KE assertion sets) → materiality (CPU recompute; cascade only changed projections) → repair (`repair` class) → downstream (FC-1 re-emit, KE withdrawal basis `extractor_defect`, FC-2 re-render) → verify (zero current bindings to the revoked digest). *Acceptance:* the K-F5 drill on a seeded one-template date bug reports scope, material and residue counts, and the residue reaches 0. *(source: `28_E5`)*
- **REQ-E5-15 (MUST)** `stage: S0 (Snapshot-read clause at S6)` Repairs never reprocess non-current observations. Historical reads use lazy re-parse under current definitions. A whole-history pass is an operator-approved migration with its own impact plan. *Acceptance:* after a repair, a Snapshot read of a pre-repair version returns the fixed extraction. *(source: `28_E5`)*
  - *Stage split (O4-consistency-5, O4-decomposability-4):* at S0, a lazy re-parse of a pre-repair observation under current definitions returns the fixed extraction, and no non-current observation is reprocessed. The Snapshot read is C2 (SC-023), so it runs at S6.
- **REQ-E5-16 (MUST)** `stage: S0` Every schema layer (§D7 [§VI.5.7] table) follows additive-is-metadata-only and semantic-is-expand-migrate-contract. `from` contracts only when no registered consumer declares it and its oldest live root has expired (CT-E5-9 [CT-165]). *Acceptance:* contracting FC-1 fmt n while a 6-day-old fragment is rooted is refused. *(source: `28_E5`)*
- **REQ-E5-17 (MUST)** `stage: S0` Feed format changes dual-emit both formats for ≥ the feed's retention, and resync snapshots carry the newest format. *Acceptance:* a consumer 5 days behind drains both formats without error. *(source: `28_E5`)*
- **REQ-E5-18 (MUST)** `stage: S0` An identity-policy migration writes and acknowledges derived suppressions for every alias edge whose `from_key` is suppressed **before** the policy pointer moves. Intake probes keys under every legacy policy that still keys an active suppression, and derives a current-key suppression on a hit (INV-E5-c [INV-67]). *Acceptance:* the resurrection fixture (erased URL, clear text gone, p+1 changes its key, rediscovery by link) never admits the URL. *(source: `28_E5`)*
- **REQ-E5-19 (MUST)** `stage: S0` A copy-class registry (CT-E5-5 [CT-161]) enumerates every class that can hold bytes derived from an observation, with holds, mechanism, max residence and verification. A content-bearing TTL class has TTL ≤ 28 d. A write path to an unregistered class fails the static check. *Acceptance:* the registry lint passes; an unregistered sink fixture fails CI. *(source: `28_E5`; ADR-049)*
  - *Amended by ADR-049 §3:* copy classes 31–34 (external processors, I3 novelty memory, I5's example index, the I4 citation index) are registered (REQ-X2-62).
  - *Amended by ADR-080 item 13 (Q-47(5); O6-e2e-crawl-2):* the registry also enumerates class 35, the tenant corpus stores (C3), which hold tenant-uploaded content rather than bytes derived from an observation. REQ-E5-24's receipts cover class 35, and its write paths fall under the same static check.
- **REQ-X2-62 (MUST)** `stage: S0` Copy classes 31–34 are registered, and any write path that creates content outside a registered class fails the static check. *Acceptance:* the weekly canary, plus a planted-class test. *(source: `59_X2`, cluster `removal-compliance`)*
- **REQ-E5-23 (MUST)** `stage: S0` Every restore or replay path applies the PurgeLog (CT-E5-7 [CT-163]), then the current deny set, before serving or emitting. Backups expire ≤ 30 d or are restore-filtered. *Acceptance:* the FS-15 [`14_B3` FS-15] drill from a 20-day-old backup returns no purged item. *(source: `28_E5`; ADR-048, ADR-053)*
  - *Amended by ADR-048 and ADR-053:* the PurgeLog head is replicated with the deny set, and restores never bring the legal-records store into a serving region.
- **REQ-E5-26 (MUST)** `stage: S0` Backfills and repairs skip every key in the current deny set. Every generation (serving, building, retired, shadow, inactive candidates) is in purge reach. Rollbacks carry current deletion overlays and never reuse artifacts whose inputs are purged or revoked. *Acceptance:* FD-11, FD-12 and FD-18 [E5-FD-11, E5-FD-12, E5-FD-18] drills. *(source: `28_E5`)*
- **REQ-X2-36 (MUST)** `stage: S0` The impact plan v2 names a pool and rate id for every hour and every (generation, tier, class), gates with wall time and frames, the dark-read policy id, the bake, the archive and the KE slot. *Acceptance:* the schema check rejects an unowned or unexcepted on-demand interval (REQ-X1e-06). *(source: `59_X2`, cluster `model-migration`)*
- **REQ-X2-38 (MUST)** `stage: S0` Dark reads run only under ADR-064's policy id, on staged replicas, outside the response path. Operational checks use synthetic replay. *Acceptance:* the eligibility lint finds no dark read outside opt-in (REQ-X1e-09). *(source: `59_X2`, cluster `model-migration`)*
- **REQ-E5-29 (MUST)** `stage: S0` v0 implements the same `Migration` record, modes, closure, copy-class registry, PurgeLog and receipts at S = 1. *Acceptance:* the X4 v0 stage passes REQ-E5-01, -04, -13, -18, -20, -23 and -26. *(source: `28_E5`)*

**Non-functional.**

- **REQ-E5-21 (MUST)** `stage: S0` Purges run in cycles (PROPOSED every 3.5 d) after RM1 acknowledgement in all regions. Segments and fragments not naturally compacted by D_force (20 d) are force-compacted. Retained roots age out within the pin horizon. Verification completes within RM2 (30 d). *Acceptance:* the RM2 histogram per basis is ≤ 30 d at p100 over a quarter of canary and real purges. *(source: `28_E5`; ADR-053)* → §VI.5.7, §VI.5.9, §VI.5.11
  - *Sized by worksheet v4 (`70_X10` D8; ADR-078 item 11):* D_force is `H:purge_force_deadline_days` (20 d, derived from RM2, the pin horizon, the GC delay and verification). With removals arriving continuously, the deadline binds every T2 base segment, so the effective compaction interval is `H:purge_compaction_interval_days_min`–`_mean` (13.5–15.2 d) instead of the natural `H:t2_natural_compaction_days` (16.0 d).
- **REQ-X10-09 (SHOULD)** `stage: S8 (simulation at S0)` K2 reports, per purge cycle, the share of T2 base compactions advanced by purge deadlines and their rewrite bytes. It alarms when the advanced bytes exceed 10% of `H:seg_written_bytes_per_day`, or when any purge reaches D_force − 1 day without a scheduled compaction. *Acceptance:* a simulation with merge admission paused (G5 FD-13) raises the alarm before D_force, and the canary purge receipt still lands within RM2. *(source: `70_X10` D8; ADR-078 item 11)* → §VI.5.7, §VI.5.9 (E5-FD-19), §VI.5.11
  - *Amended by O6-decomposability-9 (§0.1.4, two obligations; Q-45(a)'s form for REQ-X6-08):* retagged from `S8` to `S8 (simulation at S0)`. The acceptance is a simulation (merge admission paused), and the purge cycles it watches are S0 (REQ-E5-21), so the simulation is ticketed at S0 and the production alarm at S8.
- **REQ-E5-22 (MUST)** `stage: S0` An expedited purge (deadline < RM2, target ≤ 72 h) forces compactions now, writes G5 purge substitutes for retained segments, rewrites packs and flushes caches by key. *Acceptance:* the 72 h drill. *(source: `28_E5`; ADR-049)* → §VI.5.7, §VI.5.9, §VI.5.11
- **REQ-E5-24 (MUST)** `stage: S0` Each purge produces per-class, per-region receipts. It is `verified` only when the logical closure over live artifacts is tombstones-only, rewritten objects are confirmed absent, and TTL classes are age-proved. *Acceptance:* removing one class's receipt keeps the purge unverified, and K2 pages before RM2. *(source: `28_E5`)* → §VI.5.7, §VI.5.9, §VI.5.11
- **REQ-E5-12 (MUST)** `stage: S0` Every migration reserves its impact plan under a budget owner, records plan vs actual, pauses at 1.5× plan, and pauses backfill at RED/BLACK pressure. *Acceptance:* an over-budget fixture pauses; a pressure drill pauses `backfill` before `fresh` is affected. *(source: `28_E5`)* → §VI.5.7, §VI.5.9, §VI.5.11
- **REQ-X6-05 (MUST)** `stage: S8` Migration impact plans price reserved capacity at the DWS calendar-mode rate or at idle committed capacity, never on-demand. They book ≥ 87 h ahead, in requests of ≤ 80 GPU VMs. *Acceptance:* the E5 plan record carries the rate id, the booking time and the request count; the plan validator rejects a block booked < 87 h ahead. *(source: `65_X6`; ADR-075; folded per O4-coverage-1)*
- **REQ-X2-37 (MUST)** `stage: S0` Staged gates are screens of ≤ 4 h with bounded speculation. The M gate has 48 h on live-cut and closed-corpus frames, and gate records list frames with their `space_id`s. *Acceptance:* a rehearsal records gate wall times against the plan (REQ-X1e-07, -08). *(source: `59_X2`, cluster `model-migration`)* → §VI.5.7, §VI.5.9, §VI.5.11
- **REQ-E5-25 (SHOULD)** `stage: S0` A weekly canary purge erases a synthetic tagged page that traversed every copy class, and audits sampled sinks for the tag. *Acceptance:* the canary's RM2 is reported weekly; a planted unregistered copy is found. *(source: `28_E5`)* → §VI.5.7, §VI.5.9, §VI.5.11
- **REQ-E5-27 (SHOULD)** `stage: S0` The verify state runs dark reads on ≤ 1% of non-ZDR executions against the staged `to` release, recording aggregate overlap and latency only. *Acceptance:* no raw query is persisted; ZDR tenants are excluded. *(source: `28_E5`; ADR-017)* → §VI.5.7, §VI.5.9, §VI.5.11
  - *Amended by ADR-017 item 5:* the "≤ 1% of non-ZDR executions" eligibility is withdrawn; dark reads follow ADR-064's opt-in policy at ≤ K1's shadow rate, on staged replicas, and the operational checks move to synthetic replay (REQ-X2-38).
- **REQ-E5-28 (SHOULD)** `stage: S0` K2 exposes per migration: state, coverage and parity per tier and region, residue by reason, cost plan vs actual, and the fence deferrals. Per purge: class states and deadline slack. *Acceptance:* the metric-catalogue lint. *(source: `28_E5`)* → §VI.5.7, §VI.5.9, §VI.5.11

### §VI.5.3 Back-of-envelope

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| Full re-embed | 1.36×10¹⁴ tokens · 181,309 GPU-h | tokens, GPU-h · served set, all tiers | derived | head-tier first behind staged gates | `H:backfill_tokens`, `H:backfill_gpu_h` |
| Re-embed cost triple | $0.88M idle committed · $1.02M block booked ($0.94M used) · $1.32M lifecycle (247 h) | USD · one migration, price book v2 | derived | the impact plan quotes the lifecycle, not the list proxy | `H:reembed_cost_idle_committed`, `H:reembed_cost_block_booked`, `H:migration_lifecycle_usd` |
| Lifecycle wall time | 247 (block 96 · verifying 48 · `W_both` 31 · bake 72) | h · cut to bake close | derived | verify and bake windows budgeted in the plan | `H:migration_lifecycle_h`, `H:migration_verify_h`, `H:migration_bake_h` |
| Dual-write | 31,660 GPU-h; 222 GPUs at peak | GPU-h, GPUs · staged generation | derived | troughs and lending carry it; pool by bindability | `H:dual_write_gpu_h`, `H:dual_write_gpus_provisioned` |
| Index surge for Rule T | 180.8 node-days | per migration · T0 and T2 surge groups | derived | surge groups instead of an approved degraded fallback | `H:migration_surge_node_days` |
| Annual migration budget | $2.64M | USD/year · 2 lifecycles | derived | migration cadence | `H:migration_annual_budget_usd` |

Removal figures are worksheet v4 lines (DI-272…276 applied; `70_X10` D8; ADR-078 item 11; O5-end-to-end-9):

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| Removal volume | 10⁶ URLs/month; 115,068 per 3.5-day cycle; 230,137 a week | removed URLs | hypothetical (DI-273) | purge cycle sizing | `H:removal_urls_per_month`, `H:removal_urls_per_cycle`, `H:removal_urls_per_week` |
| Removals per T2 base segment | 363 a week | URLs · one segment of 1.58×10⁸ docs at the 37 GB RAM cap | derived | every segment is touched every week, so the deadline binds every segment | `H:removals_per_t2_segment_week`, `H:t2_segment_docs` |
| D_force | 20 | days · RM2 30 − pin horizon 7 − GC delay 2 − verification 1 | derived | the forced-compaction deadline | `H:purge_force_deadline_days` |
| Natural compaction | 16.0 (T2 base); 16.7 (`docs` fragments) | days · dead-entry threshold ÷ growth | derived (growth measured by K2) | riding compaction alone would miss D_force | `H:t2_natural_compaction_days`, `H:docs_fragment_compaction_days` |
| Logical-delete lag | 4.75 mean; 6.50 worst | days · wait for the next cycle plus ≤ 3 days of pack rewrite | derived | the deadline a segment's oldest removal sets | `H:purge_delete_lag_days_mean`, `H:purge_delete_lag_days_max` |
| Effective T2 base compaction interval | 15.2 mean; 13.5 worst | days · min(natural, D_force − lag) | derived | purge deadlines advance every T2 base compaction | `H:purge_compaction_interval_days_mean`, `H:purge_compaction_interval_days_min` |
| Deadline-advanced rewrite | 593.0 GB/day mean; 2.33 TB/day worst (4.1% of segment writes) | bytes/day per copy | derived | the headroom to reserve; REQ-X10-09's 10% alarm | `H:purge_extra_rewrite_bytes_mean`, `H:purge_extra_rewrite_bytes_max`, `H:purge_extra_rewrite_share_max` |
| Forcing every touched segment each cycle (rejected) | 67.9 TB/day | bytes/day per copy · the whole index image every 3.5 days | derived | ride-then-force, not force-all | `H:purge_forced_all_bytes_per_day` |
| History pack rewrites | ≤ 671.1 TB/month | bytes copied server-side · upper bound, one pack per record | derived | purge pack rewrites are a priced background load | `H:purge_pack_rewrite_bytes_month` |

`28_E5` §0's ≈ 33.7 TB/day for forcing every touched segment is the once-a-week figure, which does not match the 3.5-day cycle; the per-cycle figure is 67.9 TB/day (CF-X10-1), which strengthens the rejection.

### §VI.5.4 Interfaces / API

**Core entities.**
- *Migration:* kind, mode, targets, `from`/`to`, impact plan, `cut_C0`, fences, gates, per-region state, bake, contract, `state_version`, `controller_epoch`.
- *Repair:* defect predicate, window, containment, lineage scope, materiality, downstream actions, residue.
- *Copy class:* holds, owner, regions, mechanism, max residence, verification, roots.
- *Purge plan and receipt:* scope keys (hashed), basis, deadline, cycle, per-class and per-region receipts.

**Contracts** (fields in §III.15).
- **Produces:** CT-157 migration record; CT-158 migration events (via CT-153); CT-159 repair order; CT-160 removal closure (`related_scopes` are suggestions only); CT-161 copy-class registry; CT-162 purge plan and receipt (composes CT-133); CT-163 PurgeLog (hashed keys, replayed before serving); CT-164 derived suppression request (to CT-071); CT-165 schema version register.
- **Consumes:** CT-071 deny set and RM1 acknowledgements (§III.10); CT-139 impact plans and CT-134 (§VI.2); CT-140 lineage; CT-145 readiness (§VI.3); CT-066 manifests and the serving directory (§VIII.5); K1 gate records CT-345 (§XII.1); the I4 citation index CT-376 (§X.4).
- **Idempotency:** transitions are CAS with `op_id`; purges are idempotent on `purge_id`; per-region release ids are idempotent (§III.11).

### §VI.5.5 Data model

- **Migration kinds:** `model_space`, `column_definition`, `repair`, `predicate_version`, `feed_format`, `manifest_format`, `segment_format`, `identity_policy`, `reshard`, `read_model`, `aggregate_policy`.
- **States:** `proposed → approved → expanding → backfilling → verifying → cutting_over → baking → contracting → done`, with `aborted` and `rolled_back`; one fenced controller.
- **Column lifecycle mapping** for a `column_definition` migration (O5-ke-data-7; `28_E5` §3 state table). The column definition's own CT-134 lifecycle advances inside the CT-157 states. `proposed`: the `to` definition is in CT-134 `shadow`, and E2 runs it on a stratified sample to produce the impact plan (REQ-E2-16). `approved` → `expanding`: `to` is registered `building`. `backfilling` and `verifying`: `to` stays `building`. `cutting_over`: the structural release makes `to` the desired generation (`building → serving`). `baking`: `from` is dual-maintained for the bake tiers, so a rollback is one release. `contracting`: `from` moves to `retired`. `aborted` or `rolled_back` is a forward release to `from`, which serves again, and `to` is retained inactive, never deleted.
- **Modes by coupling class:** atomic (space- or analyser-bound, or global), convergent (row-independent), bucket-atomic (KE assertion sets), aggregate-diff (side tables).
- **Copy classes:** 30 registered by E5 (raw, derived content, statistics, pointers, metadata), with mechanisms `read_filter`, `logical_delete+compaction`, `rewrite_per_cycle`, `substitute`, `ttl`, `age_out_root`, `crypto_shred`; classes 31–34 added by ADR-049; class 35 (tenant corpus stores) added by ADR-080 item 13 (Q-47(5)).
- **Copy-class registry (CT-161), enumerated** (O5-end-to-end-2; `28_E5` D9 for classes 1–30, ADR-049 §3 for 31–34, ADR-080 item 13 for 35). Removal reaches a class only through its registered mechanism, and a class whose mechanism cannot meet RM2 is a defect. "Max residence" runs from the start of the purge.

| # | Copy class (owner) | Holds | Mechanism | Max residence | Verification |
|---|---|---|---|---|---|
| 1 | payload packs, standard and cold class (E1) | raw | rewrite per cycle | ≤ cycle + 3 d | footer re-read; digest absent |
| 2 | `obs` rows, version index, dedup keys (E1) | metadata | purge tombstone; entries removed | 1 commit | lookup → tombstone |
| 3 | provenance stubs, 400 d (E1) | metadata (URL) | replaced by a hashed tombstone | 1 commit | lookup |
| 4 | `docs` rows, every column file and every generation (serving, building, retired, shadow) (E1/E2) | derived content | delete-mask → natural or forced fragment compaction → version expiry | ≤ D_force + 1 d | stable-row-id scan |
| 5 | inactive candidates, orphan files (E2) | derived content | TTL ≤ 7 d | ≤ 9 d | age bound |
| 6 | content packs and heads, per region (E1) | derived content | rewrite per cycle; head entries removed | ≤ cycle + 3 d | per-region scan |
| 7 | content caches, per region (E1/H5) | derived content | invalidate by key at logical delete | minutes | probe |
| 8 | retired-generation rows (A fp16, 30 d) (G2) | vectors (content) | as class 4 | as 4 | as 4 |
| 9 | live segments L0…base, per region (G5) | postings, codes, rescoring vectors | natural or forced compaction by D_force | ≤ D_force | segment scan by `doc_key` |
| 10 | retained segments (hot window, pins, rollback set) and pin-pool caches (G5) | as 9 | age out once no live release references them (≤ 7 d) + GC 48 h; substitutes only on the expedited path | ≤ D_force + 9 d | root registry + absence |
| 11 | staged and compaction outputs in the second region (G5) | as 9 | as 9 and 10 | as 9 | per region |
| 12 | FC-1/FC-2 feed fragments (E4) | pointers, keys, digests | TTL 7 d; withdrawals in band | 7 d | age |
| 13 | KE claims, evidence, mentions (F1/F2) | claim values | `purged` tombstone + compaction | ≤ D_force | claims-by-source empty |
| 14 | KE statements, entity revisions (365 d), projections, promoted bases (7 d) (F1/F5) | derived values | recompute substitute (revision surgery); bases age out | ≤ D_force + 7 d | support check |
| 15 | entity pages, view (a) (F5 → docs) | rendered text | re-render or substitute (FC-2); then as class 4 | as 4 | as 4 |
| 16 | aggregate side tables (dedup, tier, link features) (D3, C2) | statistics, memberships | dropped at the next aggregate run (cadence ≤ D_force) | ≤ D_force | membership lookup |
| 17 | `CollectionStats`, quality and link scores (G5, D3) | statistics | age out at the next generation | ≤ 1 d | — |
| 18 | result cache (H2) | result lists, snippets | read-time filter + TTL ≤ 10 min | 10 min | — |
| 19 | query-embedding cache (G2) | tenant query vectors | TTL ≤ 24 h | 24 h | age |
| 20 | LLM prefix and KV caches (E3/I4) | prompt states with source text | TTL ≤ 24 h, tenant-salted | 24 h | age |
| 21 | job outputs and blobs (I4) | quoted source content | read-time redaction + rewrite substitute; the quoted bytes of a deleted tenant document are removed by the rewrite ≤ 24 h after `t_tenant_del` (ADR-080 item 13) | ≤ cycle + 3 d (tenant-document quotes ≤ 24 h) | citation-index lookup |
| 22 | pending webhook and Monitor deliveries (I4) | event payloads | filter at dispatch | at dispatch | — |
| 23 | propagation stamps (CT-E4-9), run events, lineage | metadata | TTL 7 d; lineage removed with its artifact | 7 d | age |
| 24 | K1 eval sets, frozen cuts, judged passages | content | purge overrides the root; eval set rewritten | ≤ cycle + 3 d | scan |
| 25 | K2 logs and traces | no content by construction | TTL ≤ 28 d | 28 d | canary audit |
| 26 | backups and DR copies (E1) | everything | expiry ≤ 30 d, or PurgeLog filter on restore | ≤ 30 d | restore drill |
| 27 | exports (WARC, legal-hold exports) (E1) | raw | export ledger; purge unless under legal hold; a tenant's own delete purges its uploaded bytes from any export, unless a legal preservation obligation covers them, which moves them to the sealed legal-records store (Q-50; ADR-081 item 1) | per class (tenant-uploaded bytes ≤ 24 h after `t_tenant_del`) | ledger |
| 28 | object-store versioning and soft delete | prior object versions | non-current retention ≤ 7 d | 7 d | config check |
| 29 | URL registry and frontier rows (C1) | URL text | `suppressed` (absorbing); clear text dropped for erasure; hashed key kept | 1 commit | lookup |
| 30 | quarantine queues (E4) | descriptors (pointers only) | pointers resolve to tombstones | — | — |
| 31 | external processors (K3) | — | aged out by contract at `t_rm_accept + retention_days` (`54_K3` D6, ratified) | `retention_days` | — |
| 32 | I3 novelty memory (I3) | CT-267 summary vectors and delivered summaries, keyed `(monitor_id, doc_key)` | the novelty comparison ignores deny-set `doc_key`s; targeted delete at the next purge cycle | ≤ cycle + 3 d | weekly canary (REQ-X1d-06) |
| 33 | I5's C2 example index (I5), registered when built | example records | deny bitmap at query; the next build re-elects a representative; a purge rebuilds the affected records | by D_force | — |
| 34 | CT-376 citation index (I4) | metadata, like class 2 | entries for a purged scope become hashed tombstones once the class-21 receipt is verified | after class 21's receipt | — |
| 35 | tenant corpus stores (§XI.3 owner): segments, payload and content records, tenant KE partitions | tenant-uploaded content | a document delete runs on the corpus tombstone log, then the corpus compaction purges the bytes; backups (≤ 30 d) are restored only after the log; a corpus or team delete crypto-shreds the corpus DEK (LT3); no hold defers either path, and a copy under a legal preservation obligation moves to the sealed legal-records store first (ADR-080 items 5 and 13; Q-50, ADR-081 item 1) | ≤ 24 h after `t_tenant_del` | per-store byte-absence audit record; receipts from the audit records, `corpus_purge_lag_h` and the shred-lag metric (REQ-E5-24) |

  Of classes 1–30, those holding text, vectors, rendered values or quotes (1, 4–11, 13–15, 18–22, 24, 26, 27) are purged (`28_E5` D9). Classes holding counts and scores (16, 17) age out at their next recompute, whose cadence is bounded by D_force, because a count is not the content. A TTL-bounded class holding derived content has TTL ≤ RM2 − 2 d = 28 d, or it must support targeted purge (`28_E5` D9). A write path that creates content outside a registered class fails the K3 static check (REQ-E5-19).
- **Tenant corpus stores are CT-161 class 35** (Q-47(5); ADR-080 item 13; O6-e2e-crawl-2), and REQ-E5-24's receipts cover them. Corpus segments, payload and content records and tenant KE partitions hold tenant content, never observations (§VI.1.1), and their removal does not run on the purge cycle: a document delete runs on the corpus tombstone log with bytes purged ≤ 24 h and backups ≤ 30 days, restored only after the log (REQ-X9-13), and a corpus or team delete crypto-shreds the corpus DEK ≤ 24 h (LT3, REQ-X9-14; §III.10.2). Stored job-output quotes of a deleted tenant document are class 21's, removed ≤ 24 h. No hold defers either path: a copy under a legal preservation obligation moves to the sealed legal-records store, under that store's key, and every other hold loses to the delete (Q-50; ADR-081 item 1, amending ADR-080 item 5). The tenant-salted caches (classes 19 and 20) already expire in 24 h. §XI.3 (REQ-X9-13's owner) owns the class-35 audit records that the receipts are built from.
- **Retention:** migration records and receipts are audit data; the PurgeLog is append-only and replicated with the deny set; content-bearing TTL classes ≤ 28 days; backups ≤ 30 days or restore-filtered.

### §VI.5.6 High-level design

**Data flow (re-embed).**
1. *Write.* The controller opens a `model_space` migration with an impact plan v2 (pools, rates, gates, bake, archive, KE slot) and turns on dual-write before recording `C0`.
2. *Write.* Backfill runs T0, gate, T1, gate, T2 on the block, troughs and lending; Rule T surge groups stage the new space on replicas.
3. *Read.* Verify: parity per tier, K1 class M gate, certificates and readiness per region; dark reads only under ADR-064's policy on staged replicas.
4. *Read.* Cutover: a tenant-sticky cohort ramp (1 → 10 → 50 → 100%) in the primary region, then the second region after a 24 h soak; one encoder and one space per request.
5. *On demand.* Bake for 72 h on T0 + T1; a rollback is one release per region; then contract.

**Data flow (removal).** RM1 suppression at read time first → closure over every registered class → purge cycles every 3.5 days riding compaction, forced at D_force → per-class, per-region receipts within RM2 → the PurgeLog applied before any restore serves.

```
 MIGRATION  proposed ─▶ expanding (dual-write, C0) ─▶ backfilling (T0 ▸gate ▸ T1 ▸gate ▸ T2)
            ─▶ verifying (parity, K1 M, certs, readiness) ─▶ cutting_over (cohorts, home then second region)
            ─▶ baking (T0+T1, 72 h; rollback = 1 release/region) ─▶ contracting   [fenced CAS, op_id]
 REMOVAL    deny set (RM1) ─▶ closure(scope, basis) over copy classes 1…34 ─▶ purge cycle (3.5 d)
            ─▶ ride compaction · force at D_force ─▶ receipts per class/region (RM2) ─▶ PurgeLog
            restore/replay: PurgeLog ▸ deny set ▸ then serve
```

```mermaid
flowchart TD
  P[proposed] --> E[expanding: dual-write, C0]
  E --> B[backfilling: T0, gate, T1, gate, T2]
  B --> V[verifying: parity, K1 M, readiness]
  V --> C[cutting_over: cohorts, home then second region]
  C --> K[baking: T0 and T1, 72 h]
  K --> X[contracting]
  K -->|rollback| R[one release per region]
  D[deny set RM1] --> CL[closure over copy classes]
  CL --> PC[purge cycle, ride compaction, D_force]
  PC --> RC[receipts within RM2]
  RC --> PL[PurgeLog]
  PL --> RS[restore applies PurgeLog then deny set]
```

### §VI.5.7 Deep dives

#### §VI.5.7.1 One controller, four modes, two live versions

Discharges REQ-E5-12 and REQ-X2-37. *Invariant:* INV-65, INV-66, INV-12, INV-6. Every meaning-changing change follows the online schema-change discipline: intermediate states, at most two live versions, readers covering every version a live root reaches. Atomic mode never places two generations of a view family in one read set; convergent mode moves the desired generation at once and rows converge at `repair` priority. Overlapping migrations apply the affected-set fence. *Chose* one state machine for all kinds; *switch when* never: a fifth mode is refused.

#### §VI.5.7.2 The re-embed runbook: Rule T, ramps and a tiered bake

Discharges REQ-X2-37, REQ-E5-27 (as amended), REQ-E5-28. *Invariant:* INV-11, INV-59, INV-65. Every model set bindable by a request admitted in the last hot window is servable on ≥ `h_min(r)` in-sync replicas (Rule T), with surge groups or an approved, alarmed `degraded` fallback (ADR-016). The bake keeps the old space only for T0 + T1, which carry most of the exposure; T2 contracts at the last cutover, and a rollback after contract is a forward migration that re-embeds only changed documents. *Chose* a tiered 72 h bake (OQ-155 default, which G2 took under Q-43(e); ADR-017 §6); *switch when* K1's online canary needs a longer window for T2.

#### §VI.5.7.3 Repair is containment plus lineage plus materiality

Discharges REQ-E5-12 and REQ-E5-28. *Invariant:* INV-69, INV-2, INV-5, INV-53. Revoke the bad id (never reused), scope by forward lineage over current rows, recompute on CPU and cascade only changed projections, withdraw KE assertion sets with basis `extractor_defect`, verify zero current bindings to the revoked digest. History is never reprocessed; Snapshot re-parses lazily. *Chose* current rows only; *switch when* an operator approves a whole-history pass as its own migration.

#### §VI.5.7.4 Removal rides compaction and is proved

Discharges REQ-E5-21, REQ-E5-22, REQ-E5-24, REQ-E5-25. *Invariant:* INV-4, INV-52, INV-67, INV-68. The deny set is the correctness authority within RM1; physical purge is hygiene within RM2. Cycles every 3.5 days ride natural compaction and force at D_force = day 20 (`H:purge_force_deadline_days`), leaving room for the 7-day pin horizon, the 48 h GC delay and verification. Because every T2 base segment takes removals every week, T2 base compactions are advanced to ≈ 13.5–15.3 days by purge deadlines; the cost is `H:purge_extra_rewrite_bytes_*` (0.59–2.33 TB/day per copy, ≤ 4.1% of segment writes; `70_X10` D8; ADR-078 item 11), which K2 reports per cycle and alarms above 10% of `H:seg_written_bytes_per_day` (REQ-X10-09). Substitutes are written only on the expedited path (≤ 72 h). Identity-policy changes write derived suppressions before the pointer moves, and intake derives on sight. *Chose* ride-then-force; *switch when* host-scope purges dominate (crypto-erasure per host and month).

### §VI.5.8 Trade-offs & alternatives

| Option | Why chosen or not | Switch when | ADR |
|---|---|---|---|
| Dual-write + ordered backfill + staged gates + per-request atomic switch, ramped per region | bounded exposure; one space per request | — | ADR-016, ADR-017, ADR-018 |
| Two-space rank fusion or tier-mixed reads | scores incomparable; a second encode breaks lite's slack | — | ADR-018 |
| In-place reindex | mixed states inside a view | — | ADR-016 |
| Tiered 72 h bake (T0 + T1) | most exposure for 59% of dual-write cost | K1 needs a longer T2 window | ADR-017 |
| Keep everything 30 days | doubles dual-write for little exposure | — | ADR-017 |
| Ride compaction with a forced deadline | `H:purge_forced_all_bytes_per_day` (67.9 TB/day per copy) avoided, at a deadline-advanced cost of `H:purge_extra_rewrite_bytes_*` (0.59–2.33 TB/day per copy) | host-scope purges dominate | ADR-049, ADR-078 |
| Rewrite every touched segment at once | rewrites the whole index each cycle | — | ADR-049 |
| PurgeLog replay before serving | restores safe without rewriting backups | — | ADR-048, ADR-053 |
| Clear-text escrow for re-keying | defeats erasure | — | — |

### §VI.5.9 Failure modes & drills

Drill ids are `28_E5` §7's FD numbers under ADR-059's global form.

| Fault | Detection (§VI.5.11) | Recovery | INV kept | Drill |
|---|---|---|---|---|
| Backfill block expires at 85% | parity < target; booking expiry | A stays served; re-price the residue | INV-65 | E5-FD-1 |
| B regresses online on day 2 | K1 online canary | rollback release in minutes (T0/T1) | INV-12, INV-11 | E5-FD-4 |
| B regresses online on day 10, after contract (O5-ke-data-9) | K1 online canary; S-router regret | the bake is over, so the fix is a forward migration to A that re-embeds only the documents changed since cutover. It needs ≈ 28k GPU-h (derived, `28_E5` D4: changed documents × embed GPU-s per document, bracketed by 21.3k GPU-h at 7 days and 36.9k at 14 days). That is ≈ 14 h on a 2,048-GPU block, or ≈ 6 days on lent read capacity plus write troughs (≈ 197 GPUs), T0 first. Priced on price book v2: ≈ $146k at `gpu_block_usd_h` ($5.20) or ≈ $136k at the idle-committed rate (`reembed_cost_idle_committed` ÷ `backfill_gpu_h` ≈ $4.86/GPU-h). The changed documents are missing from the dense view until it completes, disclosed as convergent residue | INV-65, INV-12 | E5-FD-5 |
| Rollback picks up a revoked digest's artifacts | revoked check at binding | excluded from reuse | INV-69 | E5-FD-7 |
| Normalisation p+1 re-keys an erased URL | intake legacy probe | derived suppression; never admitted | INV-67 | E5-FD-9 |
| Purge misses retired fp16 rows | class scan in the receipt | closure lists every generation | INV-68 | E5-FD-11 |
| Restore from a 20-day-old backup | restore runbook gate | PurgeLog, then deny set, before serving | INV-4 | E5-FD-13 |
| FC-1 format change while F2 lags 5 days | reader CI matrix | dual-emit 7 d; contract on the oldest root | INV-66 | E5-FD-15 |
| Merge admission paused past a purge deadline | deadline monitor; REQ-X10-09's alarm at D_force − 1 day without a scheduled compaction | forced compaction in reserved headroom (`H:purge_extra_rewrite_bytes_max` sizes it) | INV-4 | E5-FD-19 |
| Controller crash between home and second-region cutovers | stale `state_version` | the new epoch resumes; release ids idempotent | INV-12 | E5-FD-20 |

### §VI.5.10 Evolution

- **v0:** the controller as an in-process loop; a full re-embed ≈ 9 GPU-h (`H:backfill_gpu_h` v0) in the steady pool; no bake; synchronous purge; canary purge in CI (REQ-E5-29).
- **Design point:** 2,048-GPU blocks, staged gates, the tiered bake, Rule T surge groups, cycle-batched purges riding compaction, weekly canary purges.
- **100×:** a full re-embed outgrows any block, so migrations become rolling re-derivation by tier; crypto-erasure per (host, month) when host-scope purges dominate; auto-approval of migrations inside policy bands.
- **Deliberately not built:** a global reverse index from each source to every derived artifact (≈ 10¹² edges, ADR-049); compatible-representation training (HD-9); clear-text escrow. The first two cost more than the lineage walk; the third defeats erasure.

### §VI.5.11 Observability & evaluation

- **Metrics** (REQ-E5-28): per migration state, coverage and parity per tier and region, residue by reason, cost plan vs actual, fence deferrals; per purge class states and deadline slack; canary RM2 weekly; the RM2 histogram per basis; per purge cycle, the share of T2 base compactions advanced by purge deadlines and their rewrite bytes, alarmed above 10% of `H:seg_written_bytes_per_day` or at D_force − 1 day without a scheduled compaction (REQ-X10-09).
- **SLIs:** RM1 and RM2 (§III.10; K2, §XII.2); L1i during a migration (the reserved tier is never starved).
- **K1 gate class:** a space change is class M (CT-345 plus CT-354 verdicts on re-embedded columns); an extractor repair is class X; a format or reshard migration is class D (§XII.1).

### §VI.5.12 Acceptance criteria, build stage & hardening hooks

| REQs | Stage | Acceptance outcome | Layer (§XV.5) | Kind |
|---|---|---|---|---|
| REQ-E5-01, -02, -03, -11, -16, -17 | S0 | controller and registry DST → no backward move; third generation refused; convergent fusion feature rejected; same state as serial order | L0, L3 | deterministic |
| REQ-E5-04, -05, -06, -07, -09, -10, REQ-X2-35, -36, -39 | S0 | migration rehearsal fixtures → no mixed `space_id` trace; 0.1% missing vectors block cutover; day-2 rollback within the reload bound; schema check rejects unowned intervals | L3, L5 | deterministic |
| REQ-E5-08, REQ-X2-30 | S5 | walk (e2) soak fixture (home on M_B, second region on M_A) → binds only at ≥ `h_min` | L5 | deterministic |
| REQ-X2-31 | S8 (simulation at S0) | Rule T swap drills at 2 and 3 replicas → never below `h_min` undisclosed | L3, L7 | deterministic |
| REQ-X2-32, -37, -38, REQ-E5-27 | S0 | injected burn halts at step 1; gate wall times vs plan; eligibility lint; no raw query persisted | L0, L6 | agentic (K1 gate records) |
| REQ-E5-12, -13, -14, -15, REQ-X2-43, -44 | S0 | over-budget pause; revoked reuse refused; seeded date bug → residue 0; changed licence opens a migration | L3, L4 | deterministic |
| REQ-E5-15 (Snapshot-read clause) | S6 | after a repair, a Snapshot read of a pre-repair version → the fixed extraction | L4 | deterministic |
| REQ-E5-18, -19, -20, -26, REQ-X2-62 | S0 | resurrection fixture never admits the URL; unregistered sink fails CI; closure lists every class; drills E5-FD-11, -12, -18 | L0, L4 | deterministic |
| REQ-E5-21, -22, -23, -24, -25, -28 | S0 | RM2 histogram ≤ 30 d at p100; 72 h drill; restore drill returns nothing purged; missing receipt keeps the purge unverified; canary finds a planted copy | L4, L7 | deterministic |
| REQ-E5-29 | S0 | the v0 stage passes REQ-E5-01, -04, -13, -18, -20, -23, -26 | L5 | deterministic |
| REQ-X6-05 | S8 | plan record carries rate id, booking time and request count; a block booked < 87 h ahead → rejected by the plan validator | L0, L4 | deterministic |
| REQ-X10-09 | S8 (simulation at S0) | simulation with merge admission paused (G5 FD-13) → alarm before D_force; canary purge receipt within RM2 | L3, L7 | deterministic |

**Part XIII walk REQs exercising this section:** REQ-X1d-05, REQ-X1d-06 (§XIII.4); REQ-X1e-02, REQ-X1e-07, REQ-X1e-09, REQ-X1e-10, REQ-X1e-13 (§XIII.5); REQ-X1-04, REQ-X1-07 (§XIII.6).

**Hardening hook** (`61_X4` §5.5, E5 row; §XV.3). *Day-one hook:* migration record states, the copy-class registry, the PurgeLog. *Configured off at v0:* staged gates, the tiered bake, batched purge. *Simulation proof:* crash at each migration state; Rule T at 2 and 3 replicas (REQ-X2-31). *Cashed in:* S3 (walk e1), S5 (walk e2), S8.

### §VI.5.13 Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (S-003, event 2026-11-05; CL-449): embedding migrations dual-write a new column, backfill the whole index on up to 4,000 GPUs, validate, switch and retire the old model.
> - **DOCUMENTED** (S-026, 2026-11-13; CL-312): a noindex page is removed after the crawler next re-fetches it; no removal clock is documented.
> - **UNKNOWN** (S-003, 2026-11-05): cutover granularity, rollback windows and physical purge.
