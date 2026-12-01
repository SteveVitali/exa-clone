# 28_E5 — Backfills, migrations and removal propagation: one migration controller, four cutover modes, lineage-scoped repair, schema evolution, and removal that reaches every copy

**Stream:** E (data platform & incremental computation)
**Ledger rows covered:** E5. It also answers items other notes handed to E5: G5 open question 7 (component rollback during migrations); G2 §6.8 step 7 (whether the retired space's fp16 rows are purged); E1 D8 (scope reprocessing by lineage; whole-history passes as approved events); E1 D10 / `14_B3` D11 (E5 orchestrates purges and verification); F1 D9–D10 (KE schema migrations; entity-scoped erasure handed to E5's purge); C1 D10 (E5 consumes policy migrations); E2 CT-E2-1 (a major column bump means E5 migrates consumers).
**Researched:** 2026-11-30 (fetches 2026-11-30T00:23:05Z–00:23:11Z; written from 2026-11-30T00:38:14Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, effort xhigh per Q-24)
**Depends on notes:**
- `dep:` rows, all present: `25_E2` (registry, generations, binding condition, impact plan, lineage query), `27_E4` (priority classes, pressure ladder, replay horizons, broadcast, resync), `39_G5` (structural releases, rollback, purge through publication, regional transport);
- frame: `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen by Q-38), `14_B3` (INV-1…18, D6, D7, D11, D12, D13; CT-B3-07 and INV-4 frozen by Q-38 C6), `13_B2` + `docs/design/capacity/` (numbers);
- sibling notes read for interface alignment: `24_E1` (D6, D8–D11, CT-E1-3/4/5), `26_E3` (D6–D8, CT-E3-4/5), `36_G2` (§6.7–§6.8, D8–D12), `37_G3` (D6, D7, D10), `29_F1` (D9, D10), `30_F2` (D6), `21_D1` (D2, D3), `23_D3` (re-election and removal), `15_C1` (D10, CT-C1-04/05), `41_H2` (D9), `45_I4` (removal of job outputs), `51_J2` (D3 envelope encryption), `11_B1` (D9, D13, D14), `01_A7` (F15, F20), `04_A4` (F8), `08_A6` (A6-047, A6-066…069, A6-088, A6-129); registers (CT-016…076, INV-1…25, DI-196, DI-201).
- **Absent at writing:** `K3` (W3; owns the removal service and bases), `F3`/`F4`/`F5` (ER, truth, KE serving), `G1` (lexical). Their interfaces are taken from `14_B3`, `29_F1` and `39_G5` and stated as assumptions in Open questions.

**Confidence overall:** medium-high. The migration and purge mechanisms agree across five source families: two systems papers (F1's online schema change; the compatible-embedding papers that define "backfilling"), official docs of six systems (Spanner, Vespa, Elasticsearch, Qdrant, Delta Lake, Iceberg), primary legal text (GDPR Art. 17 and 19; 17 U.S.C. §512), production write-ups (Stripe; Fowler's practitioner guide), and Exa's first-party Skeleton talk, re-fetched. Every number is E5 arithmetic over worksheet rows and the upstream notes. Exa's removal, erasure and rollback internals are **unknown** beyond the documented noindex behaviour.

> **How to read this note.** §0 requirements and numbers; §1 findings F1–F9; §2 interfaces; §3 data model; §4 decisions D1–D13; §5 deep dives; §6 trade-offs; §7 failure drills; §8 evolution; §9 invariants; the reference-product note; then the required closing sections. Worksheet ids appear as `` `id` ``. Exa mechanisms appear only as compared alternatives (Q-5/Q-21). No paid calls were made (spend $0).

---

## Verdict

1. **One migration controller runs every change that alters what a stored artifact means.** That covers an embedding space, a column definition, an extractor repair, a KE predicate version, a feed or manifest format, a URL-normalisation policy and a reshard. Every change is one `Migration` record (CT-E5-1) moving through one state machine: `expand → backfill → verify → cutover → bake → contract`. It follows the online schema-change discipline of F1 (F3): intermediate states, at most two live versions, at most one reorganisation. Transitions are fenced CAS moves with `op_id`s (INV-12). There is no second migration tool (D1).
2. **The coupling class of a column decides how it cuts over, so there are four cutover modes and no fifth:**
   - **atomic** for space-bound or analyser-bound views (vectors, codebooks, analysers, global stats). Two generations are never mixed in one read set, and the switch is one structural release per region;
   - **convergent** for row-independent columns (text, metadata, classes). The desired generation moves at once and rows converge one by one at `repair` priority;
   - **bucket-atomic** for KE assertion sets and predicate versions;
   - **aggregate-diff** for side tables (D2).

   Vespa's docs state the failure that atomic mode prevents: after an in-place reindex "a field's data can be in one state or another" (F5).
3. **A full re-embed at the design point costs ≈ $1.55M and ≈ 8 days from cut to contract.** The plan:
   - dual-write from the cut C0;
   - backfill T0 first (3.5 h on the 2,048-GPU block), then T1 (6.9 h), then T2 (78.1 h), with a go/no-go gate after each of T0 and T1. Aborting at the T0 gate frees ≈ 160k GPU-h of booked block time for queued deferrable work;
   - a 12 h verify window, cutover in the primary region, then the EU region after a 24 h soak;
   - a **tiered bake**: the old space stays dual-maintained for 72 h only in T0 and T1. In T0 the vector view is required for updates (G5 D3), and T0 + T1 carry 59% of the dual-write cost but nearly all the exposure. T2 contracts at the last cutover.

   The parts: block $1.35M (E3) + pre-cutover dual-write $118k + soak $28k + bake $49k. A rollback inside the bake is one release per region (minutes). A rollback after contract is a forward migration that re-embeds only the changed documents: ≈ $72k at 3 days, ≈ $254k at 14 days (D3, D4).
4. **Repair after an extractor bug is containment plus lineage plus materiality, and it touches current rows only:**
   - **contain:** revoke the bad digest (a new `revoked` registry state, so a later rollback cannot reuse its artifacts);
   - **scope:** E2's forward lineage over fragment summaries (definition digest, applied component, runtime);
   - **narrow:** recompute on CPU and cascade only rows whose projections changed (early cutoff);
   - **history:** history is never reprocessed. Snapshot re-parses lazily under current definitions, and the KE withdraws the revoked extractor's assertion sets with basis `extractor_defect`.

   A 6-hour bug affecting 10% of layouts costs ≈ $3k (≈ 1.5×10⁸ rows). Detection latency × affected share is the cost driver, so detection gets the investment (D6).
5. **Schema evolution is one rule applied at every layer.** Additive changes are metadata-only. Semantic changes get a new id and go through expand → migrate → contract. **At most two versions of any schema are live, and every reader supports every version reachable from a live root:** pins (7 days), feed retention (7 days), the rollback set, payload retention (180 days) and frozen eval cuts. The old version contracts only when its last root expires (D7; INV-E5-b).
6. **No identity or schema migration may shrink removal coverage.** A normalisation change p → p+1 re-keys URLs. The removal service holds hashed scope keys, and their clear text is gone after an erasure, so naive re-keying would resurrect erased pages on rediscovery. The fix has two parts:
   - derived suppressions for every alias edge are written **before** the policy pointer moves;
   - intake probes legacy-policy keys and derives a current-key suppression on sight.

   No clear text is ever escrowed (D8; INV-E5-c).
7. **Removal propagation is a closure over a registry of 30 copy classes, scheduled against RM2 = 30 days.**
   - **The closure:** removal follows lineage from the scope to observations, document rows in every generation (inactive candidates and retired rows included), carried-forward vectors, segments, KE claims and revisions, job outputs and caches (D9, D10).
   - **Ride natural compaction:** T2 segments compact on their own every ≈ 16 days and docs fragments every ≤ 17 days. Forcing a rewrite of every touched segment would rewrite the whole index each cycle, ≈ 33.7 TB/day per copy, because each T2 base segment receives ≈ 370 removals a week.
   - **Force only the laggards:** compaction is forced only for segments not compacted by **D_force = day 20**. That leaves room for the 7-day pin horizon, the 48 h GC delay and verification.
   - **Substitutes only on the expedited path:** G5's purge substitutes are kept for expedited purges, so retained segments age out instead of being rewritten (D11; refines G5 D12).
8. **Removal is verified, not assumed.** Each purge produces per-class, per-region receipts. A lineage-closure emptiness check runs, restores replay an append-only `PurgeLog` before serving, and weekly **canary purges** plant a tagged synthetic page through every copy class and prove it gone. Every migration, backfill, repair and rollback skips suppressed keys and reaches every generation. A replay, rollback, carry-forward or restore never re-materialises purged bytes (D12, D13; INV-E5-d).

**Invariants upheld:** INV-1, INV-2, INV-3, INV-4, INV-5, INV-6, INV-7, INV-8, INV-9, INV-10, INV-11, INV-12, INV-13, INV-14, INV-16, INV-17, INV-18, INV-24, INV-E1-b, INV-E2-a/c/d, INV-E4-a/c/d, INV-G5-a/b. Proposed here: **INV-E5-a** (a view is always served complete under one generation per its mode), **INV-E5-b** (two live versions; readers cover every live root), **INV-E5-c** (migrations never shrink removal coverage), **INV-E5-d** (removal closure), **INV-E5-e** (revoked artifacts are never reused) (§9).

---

## 0. Requirements and the numbers that drive the design

**Functional requirements** (frame: HD-2, HD-9, HD-10; HLD v1 §4.1 substrate box "migrations, purges (E5)"; `14_B3` D6, D11, D12; ledger row text):
- **FR1. Change a model while serving.** Re-embed 10¹¹ documents into a new space with no freshness gap and no mixed-space read, then cut over, roll back and retire (HD-9: models are versioned artifacts; CT-016, CT-E3-4).
- **FR2. Repair after a defect.** Find every artifact a bad extractor, model runtime or template touched, recompute only what changed, republish, and prove the residue is zero (INV-5 lineage).
- **FR3. Evolve every schema** (tables, columns, KE predicates, feeds, manifests, segment and record formats, identity policy) without rewriting history (INV-1) or breaking a reader that a retained root can still reach.
- **FR4. Removal reaches every copy.** Suppression is read-time and immediate (RM1, B3's authority). Purge reaches every derived artifact, index, cache, generation, region and backup within RM2, and is verified (INV-4; CT-B3-07 frozen, Q-38 C6).
- **FR5. Nothing a migration does weakens removal or attribution.** Backfills, rollbacks, replays and restores never resurrect removed content (INV-4, A6-129), and every served value still resolves to its generation and observation (INV-5).
- **FR6. Every migration is priced and owned** before it spends (INV-6; CT-E2-6), and runs under the pressure ladder without starving fresh work (`27_E4` D7).

**Numbers** (design point; worksheet ids from `docs/design/capacity/`; E5 derivations shown):

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Served docs T0 / T1 / T2 | 2×10⁹ / 8×10⁹ / 9×10¹⁰ | docs, served | E1 total, E5 split | `served_t0…t2` |
| Full re-embed | 1.36×10¹⁴ tokens; 181,309 GPU-h; $1.25M | tokens, GPU-h, served docs | E5 | `backfill_tokens`, `backfill_gpu_h`, `backfill_cost` |
| … by tier (tokens × passes) | T0 3.92% (7,110 GPU-h) · T1 7.84% (14,220) · T2 88.24% (159,979) | GPU-h | E5 | this note, from `tokens_per_doc` and `tN_embed_passes` |
| … on the 2,048-GPU capacity block | T0 3.5 h · T1 6.9 h · T2 78.1 h = 88.5 h; booked 96 h ≈ $1.35M | h | E5 | `26_E3` D8 |
| Dual-write (one extra space) | 4,081 GPU-h/day ≈ $28.1k/day; T0 44% · T1 14% · T2 41% | GPU-h/day | E5 | `embed_gpu_h_day`; this note |
| Material change rate per doc | T0 0.25/day · T1 0.036/day · T2 0.0056/day | changes/doc/day | E5 | `change_fraction` ÷ `refresh_days_tN` |
| Docs embedded per day | 1.79×10⁹ (T0 5.1×10⁸, T1 3.3×10⁸, T2 9.5×10⁸) | doc versions | E5 | `docs_embedded_per_day` |
| G-CPU input | 70,602/s | payload-bearing observations | E5 | `25_E2` §0 |
| Vectors at fp16 (one space) | 1.06×10¹¹ vectors = 217 TB ≈ $4.6k/month on object storage | bytes | E5 | `vectors_total`; `s3_standard_usd_gb_mo` |
| Code share of node RAM | T0 6.6% · T1 10.5% · **T2 55%** (128 B of 232 B/doc) | fraction of index RAM per doc | E5 | `ram_per_doc_tN`; `code_bits` |
| Removal volume (hypothetical) | 10⁶ URLs/month ≈ 0.39/s; 10⁷ observation records/month | URLs; records | E5 hypothetical | `24_E1` §0 |
| Deny set | 10⁸ keys ≈ 125 MB filter | keys | E5 | `14_B3` N8 |
| RM1 / RM2 / D_max | p99 ≤ 15 min / ≤ 30 days / 10 min | time | E5 PROPOSED | `14_B3` D3, D11 |
| Pin horizon / hot window | 7 days / 15 min | time | E5 | `14_B3` D4; `39_G5` D7 |
| FC-1 retention / table versions / cursor roots | 7 d / 24 h / ≤ 72 h | time | E5 | `27_E4` D8 |
| Payload retention / stubs | 180 d / 400 d | time | E5 | `history_retention_days`; `24_E1` D5 |

**Derived numbers that force decisions** (E5, computed in this row):
- **Churn during a re-embed.** A document backfilled at its C0 version and then materially changed before cutover is re-embedded again by dual-write.
  - With T0 first, 64% of T0's backfill is superseded before cutover (T0 changes 25%/day), 13% of T1's and 1.2% of T2's. That totals 8.3k GPU-h.
  - With T2 → T1 → T0 the total is 3.6k GPU-h.
  - On a fixed-price block the difference is ≈ 2.3 h of block time, not dollars. **Ordering is chosen for gate value, not churn** (D3).
- **Abort option.** Gates after T0 (3.9% of tokens) and after T0 + T1 (11.8%) let a space that loses on full-corpus retrieval stop before T2's 160k GPU-h (≈ $1.1M at list) is spent. That outweighs churn whenever P(fail | passed shadow) ≥ ≈ 3% (D3).
- **Bake vs rollback-after-contract.**
  - Dual-maintaining every tier for 72 h costs $84k; T0 + T1 only costs $49k.
  - Re-embedding the changed documents after contract costs ≈ 3.8k GPU-h at 1 day, 10.5k at 3 days, 21.3k at 7 days, 36.9k at 14 days and 67.7k at 30 days ($26k → $466k). Until it finishes, those documents are missing from the old space's vector view.
  - In T2 only 1.05% of documents per day lack the old vector, because T2 churn is low. **So the bake is tiered** (D4).
- **T2 cannot stage two spaces in place.** T2 codes are 55% of T2 node RAM, which is above G5's own 15% in-place threshold. A T2 shard's codes (0.41 TB) reload from NVMe in ≈ 41 s, and B2's N+1 replica floor (`min_replicas_primary` = 3, "one replica in rolling rebuild") already budgets one replica out. **So the T2 switch is a per-replica rolling swap**, with no blue/green group (D3; CF-E5-1).
- **Repair cost is detection latency × share** (G-CPU 70,602 rows/s; embed 1.81×10⁻⁶ GPU-h/doc; extraction 8.6×10⁻⁶ GPU-h/doc on the 10% selected):

  | Bad window | 1% of layouts | 10% | 100% |
  |---|---|---|---|
  | 1 h (2.5×10⁸ scope rows) | $47 GPU + 2.1k vCPU-h | $468 | $4.7k |
  | 6 h (1.5×10⁹) | $281 + 12.7k vCPU-h | $2.8k | $28k |
  | 24 h (6.1×10⁹) | $1.1k + 51k vCPU-h | $11k | $112k |
  | 7 d (4.3×10¹⁰) | $7.9k + 356k vCPU-h | $79k | $786k |

  The re-parse CPU covers the lineage scope. The GPU covers only the materially changed rows (D6).
- **A full re-parse of current observations** reads ≈ 4.4 PB, of which ≈ 30% sits in the cold class (T2 observations older than 30 days). That is ≈ $40k in retrieval fees at record granularity. **Reprocessing whole history** (E1's 30–180-day band) costs ≈ $1.2M, and Snapshot's lazy re-parse makes it unnecessary (D6).
- **Removal touches every T2 base segment every week.** A T2 base segment holds ≈ 1.6×10⁸ documents (37 GB RAM cap ÷ 232 B/doc). At 10⁶ removals/month that is ≈ 370 removed documents per base segment per week, so P(touched) ≈ 1.
  - Forcing a rewrite per cycle would rewrite the whole 235.6 TB index image per copy each week, ≈ 33.7 TB/day, about as much again as G5's whole compaction volume (27–41 TB/day).
  - Natural compaction intervals are ≈ 16 days for T2 base segments (dead-fraction growth 0.94%/day to 15%) and ≈ 17 days for docs fragments (0.3 dead at 1.8%/day churn).
  - Both fit **D_force = 30 − 7 (pin horizon) − 2 (GC delay) − 1 (verify) = 20 days** (D11).
- **Feed dual-emit is cheap.** FC-1 upserts at 70,602/s × 160 B are ≈ 11.3 MB/s, so a 7-day dual-emit of a second format is ≈ 6.8 TB (D7).

---

## 1. Findings (fresh evidence read in this row)

### F1 — Exa (Skeleton talk): model changes are dual-write + whole-index backfill + validate + switch + retire; backfills run beside appends; failed fragments are repaired; non-retriable errors are redriven

**Claim:**
- New document embedding models arrive regularly. Each one means dual-writing embeddings for a while and running a massive backfill, scaling to about 4,000 GPUs to "rip the new embedding model over our whole index" while dual-writing the new column; once it is validated, production switches models, stops writing the old column and retires the old model. The speaker wants it to become "a single-button process".
- Appends keep going during a backfill without conflict, at few-minute ingestion latency.
- A failed fragment is noticed and repaired, and additional checks run before a commit.
- One big backfill job ran about 35,000 Kubernetes pods. A dead-letter queue captures non-retriable errors so they can be redriven.
- A column backfill that "would've cost like half a million dollars" may now cost about $50,000. The first whole-index backfill took under a week, and the next one under two days.

**Status:** VERIFIED (re-fetch of `01_A7` F15 and `04_A4` F8; the new quotes are added here)
**Evidence class:** E1 (first-person talk; event 2026-11-05 per `01_A7` F15)
**Evidence:** transcript embedded in `https://lancedb.com/reverie/managing-an-index-of-100s-of-billions-of-pages-with-exa-skeleton`.
**Retrieved:** 2026-11-30T00:23:11Z
**Implication for the spec:**
- The migration **shape** (dual-write, backfill, validate, switch, retire) is Exa-consistent under Q-21. D1 adds the states, gates, bake and contract conditions as our internals.
- "Repair" of failed fragments and DLQ redrive confirm that a migration needs a residue-tracking phase.
- Exa's wall times (< 1 week, then < 2 days) bracket our 88.5 h block plan.

**Outline delta:** CONFIRMS HD-2 (one engine for appends and backfills) and `36_G2` D10; EXTENDS `01_A7` F15 with the repair, DLQ and cost quotes.

### F2 — "Backfilling" is the cost that compatible-representation learning exists to avoid; it needs training, and backfill order matters once spaces are compatible

**Claim:**
- Shen et al. (CVPR 2020) define the problem: "bypass computing new features for all previously seen images when updating the embedding models, a process known as backfilling". They propose backward-compatible training (BCT), so "'new' features can be compared directly to 'old' features".
- Jaeckle et al. (FastFill, ICLR 2023) note "an inherent trade-off between the new model performance and its compatibility with the old model". They show "the importance of both the training objective and the ordering in online partial backfilling".

**Status:** VERIFIED (abstracts)
**Evidence class:** E4 (peer-reviewed papers)
**Evidence:** `https://arxiv.org/abs/2003.11942` (submitted 2020-03-26, v3 2021-01-06); `https://arxiv.org/abs/2303.04766` (submitted 2023-03-08).
**Retrieved:** 2026-11-30T00:23:05Z (both)
**Implication for the spec:**
- Every compatibility route needs a **trained** alignment (BCT, FastFill's alignment), and HD-9 ⚑ excludes training. So our spaces are incompatible by construction, and the only correct cutover is atomic per read set (D2, D3). This confirms `36_G2` D10's rejection of query-side adapters.
- FastFill's ordering result applies to partial backfill **with** compatible spaces. For us, ordering changes when gate evidence arrives and what is at risk if capacity ends early, not serving quality during the migration (D3).

**Outline delta:** CONFIRMS HD-9's consequence (a model change = an index migration, `04_A4` F8); EXTENDS `36_G2` D10 with a reason for the backfill order.

### F3 — F1's online asynchronous schema change: intermediate states, at most two schema versions in use, at most one reorganisation, and leases that bound version skew

**Claim:**
- Rae et al. (VLDB 2013): a protocol that is asynchronous (servers move to a new schema at different times) and online (all servers can read and update all data during the change).
- It is correct "so long as all servers are no more than one schema version behind". Allowing more than two schema versions at once would make correctness much harder to reason about for little benefit.
- It uses two intermediate states. A "delete-only" element's key–value pairs cannot be read by user transactions, and it receives only deletes. A "write-only" element accepts inserts, deletes and updates, but none of its pairs can be read.
- Adding an index is: absent → delete-only → write-only → a "database reorganization that inserts key–value pairs … for all rows" → public. That is "a sequence of consistency-preserving schema changes and at most one database reorganization" (Theorem 1). Dropping reverses the order.
- Servers hold schema **leases** and "terminate" if they cannot renew one. The change process waits a lease period between steps.

**Status:** VERIFIED
**Evidence class:** E4 (peer-reviewed paper)
**Evidence:** `https://www.vldb.org/pvldb/vol6/p1045-rae.pdf` (PVLDB 6(11), 2013), pp. 1, 4–6.
**Retrieved:** 2026-11-30T00:23:05Z
**Implication for the spec:** Our migration states map onto F1's (D1):
- *expand* = delete-only, then write-only. Removals reach the new generation before anything is written to it, then dual-write starts;
- *backfill* = the one reorganisation;
- *cutover* = public;
- *contract* = the reverse sequence.

The "two versions, one behind" rule becomes INV-E5-b, bounded here by retention horizons rather than leases. A reader whose leases lapse corresponds to a replica past `D_max` or a pin past retention: it fails closed or explicitly (INV-4, INV-8).
**Outline delta:** CONFIRMS `25_E2` D5 (≤ 2 desired generations); EXTENDS it from columns to every schema layer (D7).

### F4 — Spanner: schema updates without downtime; backfill and validation run in the background below production priority; old schema versions are kept to serve reads of earlier data

**Claim:**
- "Schema updates in Spanner don't require downtime": reads and writes continue while Spanner applies the update as a long-running operation.
- Adding an index means "Spanner backfills the index using existing data", and "data validation happens in the background at a lower priority than production traffic". It "can take from several minutes to many hours" and can be cancelled.
- Spanner keeps the older schema version to serve reads while the update is processed. Old versions "can consume significant server and storage resources" and are retained until no longer needed to serve reads of earlier data.
- Some updates change behaviour early: adding NOT NULL "almost immediately begins rejecting writes", and if validation then fails, "there will have been a period of time when writes were blocked".

**Status:** VERIFIED
**Evidence class:** E4 (official docs; page "Last updated 2026-11-12 UTC")
**Evidence:** `https://cloud.google.com/spanner/docs/schema-updates`
**Retrieved:** 2026-11-30T00:23:06Z
**Implication for the spec:**
- Backfill runs in a class below fresh work (`27_E4` D5 `backfill`; `26_E3` D6).
- Old versions live exactly as long as a reader of earlier data needs them: the "live root" rule of D7.
- A constraint that bites before validation completes is the anti-pattern behind D2's rule: **a new definition never changes what readers see before its cutover**, except in convergent mode, where only rows already recomputed change.

**Outline delta:** CONFIRMS `27_E4` D5 and `25_E2` D7 (backfill yields to fresh); EXTENDS D7 here.

### F5 — Search engines cut over by an atomic pointer swap between complete copies; in-place reindex leaves mixed states

**Claim:**
- Elasticsearch: the aliases API performs several actions "in a single atomic operation"; during the swap the alias has no downtime and never points to both targets at once.
- Qdrant: a second collection can be built in the background and the alias switched from old to new; alias changes are atomic, so concurrent requests are unaffected.
- Vespa reindexing visits all documents and re-feeds them through the indexing chain. It avoids write races with concurrent feed by locking small subsets of the corpus, yields resources to external feed and serving, resumes from where it failed and has a user-set speed (0.0 halts it).
- Vespa's caveat: while reindexing runs, "a field's data can be in one state or another"; for a more atomic change, reindex into a new field and switch queries to it when done, at the cost of more memory and disk during the transition.

**Status:** VERIFIED
**Evidence class:** E4 (official docs)
**Evidence:** `https://www.elastic.co/guide/en/elasticsearch/reference/current/aliases.html`; `https://qdrant.tech/documentation/concepts/collections/` (Collection Aliases); `https://docs.vespa.ai/en/operations/reindexing.html`.
**Retrieved:** 2026-11-30T00:23:07Z (all three)
**Implication for the spec:**
- The release manifest (CT-066) is our alias. A structural release switches every vector view and its query encoder together, one release per region (D3).
- Vespa's in-place mode is exactly what atomic mode forbids for space-bound views, and what convergent mode permits for row-independent ones (D2).
- Vespa's resumable, speed-controlled, yielding reindex is the E4 pattern behind backfill admission through E2's token buckets.
- The "memory and disk in the transition" cost is the T2 RAM problem (D3).

**Outline delta:** CONFIRMS `14_B3` D6 (manifest CAS) and `36_G2` D10 (atomic switch); EXTENDS D2 here.

### F6 — Online-migration practice: dual write → switch reads → switch writes → remove; dark reads compare both paths; parallel change is expand, migrate, contract

**Claim:**
- Stripe (2017-02-02) names "a common 4 step dual writing pattern": dual-write to the old and new tables, switch all read paths to the new table, switch all write paths to write only the new table, then remove the old data.
- Stripe finds the backfill set offline: finding every object that needs migration is the most expensive part of backfilling, so it moved that to an offline process over snapshots.
- Stripe verifies read paths with GitHub's Scientist, which runs both code paths and alerts when their results differ in production.
- Fowler (Danilo Sato, 2014-05-13): "Parallel change, also known as expand and contract … three distinct phases: expand, migrate, and contract". "Most database refactorings follow the parallel change pattern", and "BlueGreenDeployment" is one of its applications.

**Status:** VERIFIED
**Evidence class:** E4 (Stripe: first-hand production write-up) · E6 (Fowler: practitioner guide, Q-29(e))
**Evidence:** `https://stripe.com/blog/online-migrations`; `https://martinfowler.com/bliki/ParallelChange.html`.
**Retrieved:** 2026-11-30T00:23:06Z (Stripe); 2026-11-30T00:23:10Z (Fowler)
**Implication for the spec:**
- Our state names come from parallel change.
- Stripe's "find what needs migrating offline" is the fragment-summary diff (`25_E2` D7).
- Scientist-style comparison becomes **dark reads** in the verify state: aggregate-only, non-ZDR, ≤ 1% of executions (D3).

**Outline delta:** CONFIRMS A6-067's snapshot-plus-stream cutover; EXTENDS D1 (states) and D3 (dark reads).

### F7 — Logical deletes are not physical deletes, and named retention roots keep bytes alive: deletion vectors need a purge rewrite plus vacuum; Iceberg tags and branches retain snapshots, by default forever

**Claim:**
- Delta Lake: "Deletion vectors indicate changes to rows as soft-deletes". Changes become physical only on a rewrite. UPDATE, MERGE and OPTIMIZE "do not have strict guarantees for resolving changes recorded in deletion vectors".
- `REORG TABLE … APPLY (PURGE)` rewrites every data file holding modified records and is idempotent. Afterwards the soft-deleted data may still sit in the old files until VACUUM physically deletes them, using the REORG's version timestamp as the retention threshold.
- Iceberg: branches and tags are named references to snapshots with independent lifecycles, and "the default retention for branches and tags is forever". They can serve GDPR handling and keep historical snapshots for auditing.
- Iceberg's audit branch (write-audit-publish): writes go to a separate audit branch outside the main table history, and after validation the main branch is fast-forwarded to the audit branch's head.

**Status:** VERIFIED
**Evidence class:** E4 (official docs)
**Evidence:** `https://docs.delta.io/latest/delta-deletion-vectors.html`; `https://iceberg.apache.org/docs/latest/branching/` (1.10.x docs).
**Retrieved:** 2026-11-30T00:23:08Z (both)
**Implication for the spec:**
- **A purge has three steps:** logical delete, a forced rewrite of the files that hold the rows, then expiry of every version that still references the old files. This confirms `14_B3` D11 §9 and `24_E1` D10.
- **Every named root is a resurrection and retention hazard:** pins, rollback sets, frozen eval cuts, legal holds, tags. So a purge overrides roots, and copy classes with long-lived roots are enumerated (D9, D11).
- WAP is the pattern of our verify-then-publish states. Fast-forward corresponds to our forward-only CAS (INV-12).

**Outline delta:** CONFIRMS `14_B3` F2 and `24_E1` D9 ("a purge overrides roots"); EXTENDS D9–D11 here.

### F8 — Legal anchors for reach and scope: erasure "without undue delay" with "reasonable steps" for copies; notify recipients; for search engines a takedown names references or links, with a put-back procedure for hosted material

**Claim:**
- GDPR Art. 17(1): erasure "without undue delay".
- Art. 17(2): where data were made public, the controller takes "reasonable steps, including technical measures" to inform other controllers of the request to erase "any links to, or copy or replication of" the data.
- Art. 17(3) exempts processing "for exercising the right of freedom of expression and information" and certain archiving.
- Art. 19: "The controller shall communicate any rectification or erasure … to each recipient to whom the personal data have been disclosed, unless this proves impossible or involves disproportionate effort."
- 17 U.S.C. §512(d) (information location tools: "a directory, index, reference, pointer, or hypertext link"): on notice the provider "responds expeditiously to remove, or disable access to" the material. The notice identifies "the reference or link … that is to be removed … and information reasonably sufficient to permit the service provider to locate that reference or link".
- §512(g) (for material residing at a subscriber's direction): after a counter-notice the provider "replaces the removed material … not less than 10, nor more than 14, business days" later, unless suit is filed.

**Status:** VERIFIED (statutory text; not legal advice)
**Evidence class:** E4 (primary legal text)
**Evidence:** `https://gdpr-info.eu/art-17-gdpr/` (re-fetch of S-247); `https://gdpr-info.eu/art-19-gdpr/`; `https://www.law.cornell.edu/uscode/text/17/512`.
**Retrieved:** 2026-11-30T00:23:09Z (Art. 17); 2026-11-30T00:23:10Z (Art. 19, §512)
**Implication for the spec:**
- **Scope is what the basis names.** A §512(d) notice locates references, so the removal closure never auto-expands to mirrors or near-duplicates. It *suggests* related scopes to K3 (D10).
- Disabling access satisfies §512(d), so read-time suppression is the legal effect. Purge is for erasure and hygiene.
- A put-back is a lift of the suppression plus a re-acquisition when bytes were purged. Never an "un-purge" (D11).
- **Art. 19 raises a recipient-notification question for tenants' stored outputs** that B3's per-item non-disclosure rule does not answer (q-candidate 2; CF-E5-6).

**Outline delta:** CONFIRMS `14_B3` F10 (Art. 17); EXTENDS INV-4's reach with recipient and put-back semantics for K3.

### F9 — Exa's documented removal contract is unchanged: robots.txt controls crawling, noindex drops the page at the next re-fetch, and no clock or erasure process is documented

**Claim:** The crawler page ("Last Updated: November 13, 2026") states "robots.txt controls crawling, not indexing". A page already in Exa's index is removed with a `noindex` robots meta tag or an `X-Robots-Tag: noindex` header, and ExaSearchBot drops it after its next re-fetch.
**Status:** VERIFIED (re-fetch; consistent with `14_B3` F10)
**Evidence class:** E2
**Evidence:** `https://crawler.exa.ai/`
**Retrieved:** 2026-11-30T00:23:10Z
**Implication for the spec:**
- The noindex fast path (`14_B3` D11) stays Exa-exact.
- Exa's erasure, takedown and purge mechanics remain **unknown, not absent**. Everything in D8–D13 is PROPOSED (E5).

**Outline delta:** CONFIRMS `14_B3` F10 and Y2 G1 item B12.

---

## 2. Interfaces (CT ids produced and consumed)

**Produced (provisional ids; the coordinator assigns final ids):**

| Contract | Direction | Semantics owned here |
|---|---|---|
| **CT-E5-1 Migration record** (new) | E5 controller → E2 (desired-generation register moves), G5 (structural-release requests), E3 (capacity booking, priority flips), K1 (gate runs), K2, K4, J (operator approval) | One record per change (§3). Its state moves only by fenced CAS with `op_id` (INV-12). It carries the kind, the cutover mode, targets, the impact-plan id (CT-E2-6), the budget owner and reservation (INV-6), cut C0, order policy, fences, gates, per-region cutover, the bake and contract conditions |
| **CT-E5-2 Migration events** (new) | E5 outbox (CT-E4-6) → consumers above | `MigrationStateChanged {migration_id, from, to, state_version, evidence_refs}`, at-least-once with a stable event id (INV-16) |
| **CT-E5-3 Repair order** (new) | E5 → E2 planner (via a convergent migration), F2/F4 (KE withdrawal basis), K2, K1 | `{repair_id, defect predicate, window, severity, containment, scope (CT-E2-7 result), materiality result, policy, downstream actions, report}` |
| **CT-E5-4 Removal closure** (new) | E5 → purge executors (E1 CT-E1-5, G5, F-stream, I4, E3 caches), K3 | `closure(scope, basis, region) → {copy_class → work items (keys, locations), related_scopes[] (suggestions only)}`. It is evaluated over lineage (CT-E2-7) plus feed keys, across stacks |
| **CT-E5-5 Copy-class registry** (new; generalises `24_E1` INV-E1-b) | E5 (schema) ← every owner row registers; → K3, K2, the static check | `{class_id, holds, owner_row, regions, mechanism, max_residence_days, verification, roots[]}`. A sink not registered here fails the K3 static check and the canary audit |
| **CT-E5-6 Purge plan and receipt** (new; composes CT-E1-5) | E5 → K3 (receipt), K2, legal audit | `{purge_id, suppression_ids, basis, deadline, hold_until, cycle_id, per-class state and receipts per region, t_purged}`. Idempotent on `purge_id` |
| **CT-E5-7 PurgeLog** (new) | E5 → every restore and replay path (E1 DR, G5 rebuild, KE resync, `27_E4` D8 resync) | An append-only log of hashed scope keys and key kinds per purge, retained like tombstones (never compacted inside any backup horizon). Every restore replays it **before** serving, together with the deny set |
| **CT-E5-8 Derived suppression request** (new) | E5 → removal service (CT-071; K3 owns the record) | `{derived_from: suppression_id, scope_key under policy p+1 (or a legacy policy), reason ∈ {identity_migration, derive_on_sight}, request_id}`. Idempotent on `(scope, basis, request_id)` (CT-B3-07 unchanged) |
| **CT-E5-9 Schema version register** (new) | E5 → every reader class; ← producers | Per schema id: `{live versions (≤ 2), readers' supported versions, oldest live root per version (from CT-E1-4), contract eligibility}` |

**Consumed:**
- **E2:** CT-E2-1 (registry; E5 adds the `revoked` lifecycle state), CT-E2-4 (bindings and summaries: parity, coverage), CT-E2-5 (completion), CT-E2-6 (impact plan), CT-E2-7 (lineage: backward and forward).
- **E1:** CT-E1-2 (cut C0), CT-E1-3 (`schema-add`, `purge`, `expire`), CT-E1-4 (roots; the oldest-live-root query), CT-E1-5 (purge execution and receipt).
- **G5:** CT-066 (manifest `models`, `kind: structural`, `gate_evidence[]`), CT-G5-01 (`SegmentRef`, purge substitutes), CT-G5-04 (compaction plans; E5 adds a deadline field), CT-G5-03 (serving directory: rolling-swap progress).
- **G2 / G3:** CT-G2-01 (space), CT-G2-04 (certificate), CT-G2-05 (`QueryEncoderConfig`); CT-G3-01 (codebook generation).
- **E3:** CT-E3-4 (model set `M`), CT-E3-5 (regional readiness: `servable ∧ floor_met` before a region cuts over), CT-E3-8 (GPU usage per migration owner), D8 (capacity block).
- **E4:** CT-E4-4 (`backfill`/`repair`/`shadow` queues), CT-E4-5 (pressure register: backfill pauses at RED), CT-E4-2 (feed `fmt`, dual-emit), CT-E4-8 (broadcast of the deny set and registries).
- **KE and acquisition:** CT-068 FC-1 (re-emission; withdrawals), CT-069 FC-2 (re-render on purge), CT-F1-2 (claims and evidence; `purged` state), CT-C1-04 / CT-C1-05 (alias edges, policy artefact).
- **Removal and jobs:** CT-071 deny set and RM1 acknowledgements (the purge precondition), I4's job store and step logs (citations of removed sources), J2's per-team envelope keys (tenant-scope crypto-shredding).

---

## 3. Data model

```
Migration {                                                          // CT-E5-1
  migration_id, kind ∈ {model_space, column_definition, repair, predicate_version, feed_format,
                        manifest_format, segment_format, identity_policy, reshard, read_model, aggregate_policy},
  mode ∈ {atomic, convergent, bucket_atomic, aggregate_diff},       // D2
  targets[]  {column_id@major | space_id | predicate@v | feed@fmt | manifest@fmt | policy p→p+1 | shard_map@gen},
  from, to                                                           // digests / generations / versions (≤ 2 live, INV-E5-b)
  impact_plan_id (CT-E2-6), budget_owner, reservation_id, capacity_booking?   // INV-6
  cut_C0 (CT-E1-2), order {tiers[], within_tier: fragment | pack, class: backfill | repair}
  fences {affected_set_fence: [migration_id], view_family_lock}      // D5
  gates[] {gate_id, kind ∈ {shadow, staged_tier, full_slice, certificate, readiness, parity, dark_read},
           threshold, evidence_ref, verdict, t}
  regions[] {region, state, cutover_release, t_cutover, soak_until, rollback_release?}
  bake {tiers_dual_maintained[], until}, contract {no_registered_consumers, oldest_live_root_after, t_contract}
  state ∈ {proposed, approved, expanding, backfilling, verifying, cutting_over, baking, contracting,
           done, aborted, rolled_back}
  state_version, controller_epoch, op_id                             // fenced CAS (INV-12)
  progress {tier, shard → coverage, parity, rejects by reason}, cost {plan vs actual GPU-h, vCPU-h, $}
}

Repair {                                                             // CT-E5-3
  repair_id, defect {definition_digest | component@v | runtime_id | model_id | host/source predicate},
  window [t_first_bad, t_contained], severity ∈ {S1 wrong facts served, S2 degraded quality, S3 cosmetic},
  containment ∈ {revoke(digest), rollback_to(digest), block_publication},
  scope {lineage query, rows by tier/class}, materiality {rows whose projections changed},
  policy ∈ {eager, refresh_driven(deadline)}, downstream {fc1_reemit, ke_withdraw(basis = extractor_defect), rerender},
  migration_id (the convergent migration that executes it), report {rows, cost, wall time, residue}
}

CopyClass {                                                          // CT-E5-5
  class_id, holds ∈ {raw, derived_content, statistic, pointer, metadata}, owner_row, regions[],
  mechanism ∈ {read_filter, logical_delete+compaction, rewrite_per_cycle, substitute, ttl, age_out_root, crypto_shred},
  max_residence_days, verification ∈ {scan, lookup, age_bound, config_check, restore_drill, canary}, roots[]
}

PurgePlan { purge_id, suppression_ids[], basis, scope_keys (hashed), t_rm_accept, deadline, hold_until, cycle_id,
            classes{class_id → {state ∈ pending | logically_deleted | rewritten | aged_out | verified, receipts[]}},
            t_purged }                                               // CT-E5-6
PurgeLogEntry { purge_id, key_kind ∈ {url_key, obs_id, digest, doc_key, claim_id, entity_id, tenant_scope},
                hashed_key, basis, t_purged }                        // CT-E5-7
DerivedSuppression { derived_id, derived_from, scope_key, policy_version, reason, epoch }   // CT-E5-8
SchemaVersion { schema_id, version, state ∈ {live, retiring, retired}, readers[], oldest_live_root }  // CT-E5-9
```

**The state machine** (every kind, every mode; F1's states in brackets, F3):

| State | Entry condition | What runs | Exit |
|---|---|---|---|
| `proposed` | a definition, space, predicate or format is registered | E2 shadow on a stratified sample; impact plan (CT-E2-6); K1 offline gate | approval above E2's thresholds; budget reserved; capacity booked if the plan needs a block |
| `expanding` [delete-only → write-only] | approved | register `to` as `building`; deny-set hygiene reaches it **before** any write; certify runtimes (CT-G2-04); open dual-write or dual-emit | dual paths healthy for one planner cycle; cut C0 recorded |
| `backfilling` [reorganisation] | C0 | the planner diffs desired vs actual from C0, in order; work items in class `backfill` or `repair`; staged gates | coverage = 100% of the required set (atomic) or residue = 0 (convergent) |
| `verifying` | complete | parity, full K1 suite in the deployed representation, dark reads, E3 regional readiness, certificates | all gates pass |
| `cutting_over` [public] | verified | one structural release per region, home first, then read regions after a soak | every region activated |
| `baking` | cut over | the old generation is dual-maintained for the bake tiers; rollback is one release | `bake.until` passed with no rollback |
| `contracting` [reverse] | baked | stop dual-write; retire `from`; drop consumers; GC after the oldest live root | no reader and no root reaches `from` |
| `aborted` / `rolled_back` | any state before `contracting`, or a rollback inside the bake | forward release to `from`; `to` retained as inactive, never deleted to invalidate | — |

---

## 4. Decisions

### D1 — One migration controller and one state machine for every meaning-changing change

**Decision:**
- Every change in the kind list (§3) is a `Migration` (CT-E5-1) run by a single leased, fenced controller in the home region (HD-10).
- The controller *orchestrates* and never *executes*:
  - E2 moves desired generations and plans work;
  - E3 provides GPUs;
  - E4 transports;
  - G5 publishes;
  - F2/F5 apply KE changes;
  - K1 gates.
- States follow §3. Every transition is a CAS on `(state_version, controller_epoch)` with an `op_id`. A lost response is resolved by `op_id` lookup (INV-12, INV-16).
- **At most two live versions per target** (F3; `25_E2` D5). A third version waits for the second to contract, or replaces it if it never reached `cutting_over`. In that case the abandoned `to` becomes inactive, never adopted (REQ-A6-02 (ii)).
- **Every migration carries its own residue metric.** The residue is the rows, buckets or segments not yet at the target, by tier and reason (rejects, `FAILED_TERMINAL`, quarantine). The DLQ redrive of F1 goes through the planner under a new definition, never raw (`27_E4` D5).
- **Read-model changes** (reranker, highlights, query instructions) are migrations of kind `read_model` with no backfill: gate → manifest `models` change → per-region switch → bake. They reuse the state machine with empty `backfilling`.

**Options considered:**
- (a) per-owner tooling (G2 runs re-embeds, F1 runs predicate changes, C1 runs policy changes);
- (b) **one controller and one state machine (chosen)**;
- (c) a general workflow engine with free-form runbooks;
- (d) stop-the-world maintenance windows.

**Why not the others:**
- (a) gives each owner its own idea of "done", its own rollback and its own removal hygiene, and nothing stops two owners from migrating overlapping columns at once (D5).
- (c) loses the invariants: a free-form runbook can skip `expanding` and write before removals reach the new generation.
- (d) contradicts every source read (F1, F3–F6) and Exa's practice ("appends can still keep going").

**Invariant:** INV-12, INV-16, INV-E5-a, INV-E5-b, INV-6.
**Failure mode:** **the controller dies mid-cutover** (primary switched, EU not). *Effect:* the regions run different spaces, which is allowed, since a tenant sees one region (INV-10). *Recovery:* a new controller takes a higher epoch, reads the record and resumes. Per-region cutover is idempotent by release `op_id`.
**Evidence class:** E5 on E4 (F3, F4, F6); E1 lens (F1)
**Outline delta:** CONFIRMS HD-2 and HD-9; NEW CT-E5-1/2; EXTENDS `25_E2` D5 (from columns to every target).

### D2 — Four cutover modes, chosen by coupling class

**Decision.** A target's **coupling class** decides its mode. The registry entry (CT-E2-1, or the schema register CT-E5-9) declares it, and registration rejects a mismatch.

| Mode | Coupling class | Targets (C0) | Mechanism | Never |
|---|---|---|---|---|
| **atomic** | the query side must match the index side (space-bound, analyser-bound), or the value is global | `doc_vec`, `passage_vecs` and KE entity vectors (one space per read set, `36_G2` D2); G3 codebook generations; G1 analysers; `CollectionStats` generations; segment formats | `to` built beside `from` (dual-write + backfill, or shadow build); one structural release per region pairs the views with their query-side artefacts (CT-066 `models`, CT-E3-4) | mix generations inside one read set; tier-staged switches (`36_G2` D10 (c)) |
| **convergent** | row-independent: a row's value is correct on its own and readers compare nothing across rows | `content_doc` and projections, `metadata`, `classes`, `fingerprints`, `passages` spans, `lexical` terms (if G1 stores them), `mentions` | `serving := to` at once. The planner recomputes at `repair` priority. Releases inherit each document's previous entry until its new keys are complete (`25_E2` D13; `14_B3` D6), so each document moves forward independently | report "done" while residue > 0 |
| **bucket-atomic** | a set of rows must agree (an assertion set, the statements of one entity bucket) | F2 extractor versions (`30_F2` D6.5), F1 predicate versions (`29_F1` D9) | old and new coexist under different digests. At an output-complete cut per KE bucket, one KE transaction replaces the scope | switch a bucket before it is output-complete |
| **aggregate-diff** | many-row aggregate with a stable per-row value | dedup clusters, `value_tier`, link features (`25_E2` D10) | a new side table at a cut; per-row values published as diffs under change-volume limits | publish a mass change above the limit without approval |

- **Rule of thumb for an unclassified target:** if a reader ever *compares* two values of it (two documents' vectors; a query vector against a document vector; BM25 scores across shards), it is atomic. Otherwise it is convergent, unless it joins with other rows into a set, which is bucket-atomic.
- **Codebooks and quantiser profiles are atomic but CPU-cheap.** A re-assignment is ≈ 8.4k vCPU-h ≈ $374 (`37_G3` D7). So they are **not** dual-maintained for rollback. A rollback re-assigns under the old generation as a forward migration (answers G5 open question 7).

**Options considered:**
- (a) atomic for everything;
- (b) convergent for everything (Vespa's in-place reindex default, F5);
- (c) **four modes by coupling class (chosen)**;
- (d) per-migration choice by the operator.

**Why not the others:**
- (a) would freeze a text-extraction fix until the whole corpus is recomputed and staged. That doubles RAM for no reader benefit, and a defect fix would wait days.
- (b) mixes spaces, which F2 shows is incorrect without trained compatibility. Vespa itself recommends "a new field for a more atomic change" (F5).
- (d) makes correctness a runtime judgement. The coupling class is a property of the data.

**Invariant:** INV-11 (one model set per read set; per-document agreement), INV-E5-a, INV-3.
**Failure mode:** **a column declared convergent is really compared across rows**, for example a classifier score used as a fusion feature with thresholds tuned on the old distribution. *Effect:* ranking drifts as rows converge. *Mitigation:*
- registration requires the consumer list (`required_for`);
- a consumer that uses a column as a cross-row feature forces atomic;
- K1's per-slice gate runs on the converging mix at 10%, 50% and 90% residue checkpoints.

**Evidence class:** E5 on E4 (F2, F3, F5); `25_E2` D5, D10, D13; `30_F2` D6; `29_F1` D9
**Outline delta:** EXTENDS `25_E2` D5 (lifecycle) with the mode; REFINES `39_G5` D11 (component rollback for codebooks is a cheap forward re-assignment).

### D3 — The re-embedding runbook at the design point

**Decision** (atomic mode; `36_G2` D10 steps, with E5's states, gates, order and numbers):

| Step | t (h) | Action | Gate / evidence |
|---|---|---|---|
| `proposed` | −weeks | E2 shadow (10⁵ rows per tier × slice), K1 offline suite in the **deployed** representation (`36_G2` D11), impact plan, booking of E3's 2,048-GPU block (≤ 8 weeks ahead, `26_E3` D8) | approval; reservation id |
| `expanding` | 0 | register space B; certify write and read runtimes in every region (CT-G2-04); B's query encoder deployed but unroutable; deny-set hygiene active for B; **dual-write on** (class `dual-write`); record C0 | dual-write healthy one cycle |
| codebook sample | 0–0.5 | embed a stratified sample (≥ 30 × K per tier, `37_G3` D7) and fit B's codebook | codebook checks (list balance) |
| T0 backfill | 0.5–4.0 | 7,110 GPU-h; build B's T0 segments by shadow build (G5) | **G-T0:** K1 T0-restricted slices, A vs B, at equal depth |
| T1 backfill | 4.0–10.9 | 14,220 GPU-h | **G-T1:** lite-like T0 + T1 slices |
| T2 backfill | 10.9–89 | 159,979 GPU-h; resumable by `artifact_key`; drains on notice (`26_E3` D8) | residue → 0 |
| `verifying` | 89–101 | parity per tier (below); full K1 slice suite and worst slice; **dark reads** on ≤ 1% of non-ZDR executions against B's staged release through the pin pool, aggregates only; E3 readiness `servable ∧ floor_met` per region (CT-E3-5); a **priority flip** at ≈ T−1 h (fresh-B takes the fresh class and A drops to `dual-write`) so B leads at the switch | all pass |
| `cutting_over` | 101 | primary region: one structural release pairs every tier's B views with B's `QueryEncoderConfig`. T0/T1 swap in place (codes 6.6% / 10.5% of node RAM); **T2 by per-replica rolling swap** (drain a replica, load B codes ≈ 0.41 TB/shard in ≈ 41 s from NVMe, verify, rejoin; H2 binds n only once ≥ h_min replicas have it) | activation reports (CT-075) |
| soak, then EU | 101–125 | 24 h soak; EU cutover by the same release identity (segments replicated, G5 D8) | soak metrics |
| `baking` | 125–197 | T0/T1 keep dual-maintaining A; T2 contracts at EU cutover | no rollback trigger |
| `contracting` | 197 | stop A's write path. A's read path (query encoder, segments in the segment store) stays servable for the **pin horizon (7 d)**, because pinned replays of pre-cutover releases need `M_A` (CT-E3-5). A's fp16 rows are retained 30 d (`36_G2` step 6), inside purge reach, then GC'd (not "purged": retention expiry) | no live root reaches A |

- **Parity criterion** (cutover precondition, per tier and region). Every served document whose A vector is valid for its indexed observation has a valid B vector, except in-flight documents: |served docs lacking B| ≤ |served docs lacking A| + δ, with δ = 10⁻⁴ of the tier (PROPOSED). Under G5 D3, T0 updates hold for B up to 30 min. So the switch never makes head documents vanish from dense retrieval.
- **Order rationale.** T0 first buys an abort option worth ≈ $1.1M of block time at ≈ 3.9% of the spend. Churn costs 8.3k GPU-h vs 3.6k for T2 → T1 → T0, which is ≈ 2.3 h of a fixed-price block. Within a tier, the order is pack-aligned fragments (`25_E2` D9), for one sequential read per batch.
- **Cross-stack.** The KE's entity-vector backend (F5) dual-maintains A and B entity vectors and selects by the read set's `M`. Entity vectors therefore switch with the web release that switches `M`. There is no separate KE switch. Cost ≈ 2.1k GPU-h for 3×10⁹ entities at an assumed 512 tokens each (E5 assumption).
- **Caches are space-safe by key.** The query-embedding cache keys on `qcfg_id` (`36_G2` D7) and the result cache on the release id (`11_B1` D9), so no cache hit crosses spaces.
- **Accounting:** block $1.35M (booked 96 h, E3) + pre-cutover dual-write 101 h ≈ $118k + soak 24 h ≈ $28k + T0/T1 bake 72 h ≈ $49k ≈ **$1.55M**. Also ≈ 217 TB of extra vector bytes in the docs table while both spaces live (≈ $4.6k/month). About 8.2 days from C0 to contract.

**Options considered:**
- (a) stop-the-world rebuild;
- (b) backward-compatible training or a query-side adapter (F2);
- (c) **dual-write + ordered backfill + staged gates + per-region atomic switch (chosen; Exa DISCLOSED shape, F1)**;
- (d) a tier-staged switch with two query encodes and rank fusion;
- (e) a blue/green replica group for the whole region.

**Why not the others:**
- (a) loses freshness for ≈ 4 days (F4, F5).
- (b) is training (HD-9 ⚑).
- (d) needs two encodes per execution and incomparable scores (`36_G2` D10). Lite's 12 ms of slack (`13_B2` §4.9) cannot absorb a second encode.
- (e) costs ≈ $15–20k/day per group (`39_G5` §6.6) when per-replica rolling swaps fit inside the existing N+1 replica floor.

**Invariant:** INV-11, INV-3, INV-12, INV-E5-a, INV-6; FS-05 and FS-20 are guarded.
**Failure mode:** **the block expires at 85%** (`26_E3` D8). *Effect:* A stays fully served, parity is not reached, and the switch waits. *Recovery:* re-price the remainder (≈ 27k GPU-h) onto lending, troughs and spot, or a 1-day block. Dual-write costs $28k/day while it waits, which the record shows (INV-8).
**Evidence class:** E5 on worksheet rows; E4 (F2, F5); E1 lens (F1)
**Outline delta:** EXTENDS `36_G2` D10 (gates, parity, order, cross-stack entity vectors, priority flip); CORRECTS `39_G5` §6.6's headroom check for T2 (CF-E5-1); REFINES `26_E3` D8's cost (verify, soak and bake added).

### D4 — The bake is tiered, rollback inside it is one release, and rollback after it is a forward migration

**Decision:**
- **Bake** `W_bake` = 72 h after the last region's cutover (PROPOSED; q-candidate 1). It covers T0 and T1 only:
  - T0's vector view is *required* for updates (G5 D3), so a rollback without A maintenance would be invalid there;
  - T0 + T1 are 59% of dual-write cost and nearly all the exposure;
  - T2 is optional and low-churn, so it contracts at the last cutover.
- **Rollback inside the bake** is a forward structural release re-pairing A's views and encoder (INV-12):
  - T0/T1: minutes. Segments reload from NVMe at ≈ 2–6 min per T0 shard (`39_G5` §6.6);
  - T2: A's vector view drops the documents that changed or were admitted since cutover. That is ≈ 1.05% of T2 per day, by deletion overlay (an optional view lacks the document; it never holds a stale version, `14_B3` D6). A `repair`-class catch-up re-embeds them (≈ 1.7k GPU-h per elapsed day).
- **Rollback after contract** is a new migration whose target is A's digest (`25_E2` D5: a new generation reuses previously *selected* A artifacts by key). Cost ≈ 3.8k / 10.5k / 21.3k / 36.9k / 67.7k GPU-h at 1 / 3 / 7 / 14 / 30 days. Until it completes, those documents are missing from the dense view, disclosed per D2's convergent-residue metric.
- **Codebook rollback** is a re-assignment ($374 CPU). **Column-definition rollback** follows `25_E2` D5. **Release rollback** is G5's hot-window activation (≤ 60 s).
- A's fp16 rows are retained 30 days (`36_G2`), but **as content**: every purge reaches them (D13). After 30 days they are collected by retention, unless a K1 frozen eval cut roots them. In that case the root is subject to purge override (F7).

**Options considered:**
- (a) no bake (contract at cutover);
- (b) every tier for 72 h ($84k);
- (c) **T0 + T1 for 72 h ($49k) (chosen)**;
- (d) every tier for 30 days ($842k).

**Why not the others:**
- (a) makes any rollback in the first days a multi-hour dense-recall hole for the head: 22% of T0 changes in a day.
- (b) pays $35k for instant T2 rollback, a tier where a lagging view only costs a 1–3% recall dip.
- (d) costs 57% of the migration again.

**Invariant:** INV-12 (rollback is a forward move), INV-11 (per-document agreement holds through the T2 dip), INV-E5-a, INV-4.
**Failure mode:** **the regression is found on day 10.** *Effect:* the bake is over. *Recovery:* the forward migration to A costs ≈ 28k GPU-h ≈ $0.2M: ≈ 14 h on a 2,048-GPU block, or ≈ 6 days on lent read capacity plus write troughs (≈ 197 GPUs, `26_E3` D6–D7), with T0 first because it churns fastest. K1's online canaries and S-router regret run daily during the bake so that most regressions surface inside it.
**Evidence class:** E5 on worksheet rows; `39_G5` D3, §6.6
**Outline delta:** EXTENDS `36_G2` step 6; ANSWERS `36_G2` step 7 (A's fp16 rows: retained 30 d as content, then GC'd) and G5 open question 7.

### D5 — Scheduling and concurrency: affected-set fences, view-family locks, budgets and the calendar

**Decision:**
- **View-family lock.** At most one atomic migration per view family (the vector views of the space; the lexical views; global stats) is between `expanding` and `contracting`. A second waits.
- **Affected-set fence.** When an upstream migration U (say an extractor repair) and a downstream one D (say a re-embed) overlap:
  - D's planner **defers** rows in U's affected set until U has committed them;
  - D then recomputes them once, against U's output.

  Correctness never depends on the order, because keys chain through immediate inputs and D's desired key follows U's new projection (`25_E2` D3, INV-E2-c). The fence only removes double GPU spend. Without it, a 2% repair during a re-embed wastes ≤ 3.6k GPU-h.
- **Priority:** `fresh` > `dual-write` > `repair` > `backfill` > `shadow` (`26_E3` D6; `27_E4` D5). Backfill admission runs through E2's per-class token buckets, and backfill pauses at RED and BLACK on the pressure ladder (`27_E4` D7). A migration's wall-time target lives in its impact plan, and the controller replans its end date from the pressure history.
- **Budgets.** Each migration reserves its impact plan's GPU-h, vCPU-h and $ under a named owner (INV-6). Spend past 1.5× the plan pauses it (`25_E2` D6). The record carries plan and actual.
- **Calendar.** Full re-embeds need a block booked ≤ 8 weeks ahead and take ≈ 8 days to contract. So at most about one per month is practical. Between them, convergent repairs and predicate migrations run on lending and troughs (`26_E3` D7: ≈ 2,740 lendable GPU-h/day).

**Options considered:**
- (a) serialise all migrations;
- (b) allow free concurrency;
- (c) **view-family locks + affected-set fences (chosen)**.

**Why not the others:**
- (a) blocks a 6-hour defect repair behind a week-long re-embed.
- (b) lets two atomic migrations on one view family produce a third live generation, which breaks INV-E5-b and the parity accounting.

**Invariant:** INV-E5-b, INV-6, INV-2 (schedule independence; the fence changes cost, never results).
**Failure mode:** **a repair is fenced behind a stalled re-embed.** *Mitigation:* the fence defers only the *downstream* rows. The upstream repair always proceeds. A repair never waits for a backfill.
**Evidence class:** E5 on `25_E2` D3, D6, D7; `26_E3` D6–D8; `27_E4` D5, D7
**Outline delta:** NEW (cross-migration concurrency); EXTENDS `25_E2` D7 (the planner learns fences).

### D6 — Repair after an extractor bug: contain, scope by lineage, narrow by materiality, repair current rows, withdraw downstream, prove zero residue

**Decision** (a repair is a convergent migration of kind `repair`, plus CT-E5-3):
1. **Detect.** Inputs: F6's per-source correctness drops, E2's `VALID_NULL` drift and recompute audit (`25_E2` D4, D11), K1 canaries, the K2 "why did URL X change?" trace, operator reports.
2. **Contain (minutes).**
   - Mark the bad digest **`revoked`** in CT-E2-1. That is a new lifecycle state: its artifacts are never reused by key, by rollback or by replay (INV-E5-e; CF-E5-4). It differs from `retired`, which allows reuse.
   - Set `serving := g_fix`, bound either to a fixed digest or to the last good digest as a forward rollback. New rows get correct outputs at once.
   - For an atomic target (a bad runtime drifting vectors), revoke the runtime certificate (`36_G2` D8). If the drift was published, roll the release forward to the previous structural release.
3. **Scope (minutes).** E2's forward lineage (CT-E2-7): `digest = d_bad ∨ applied_components ∋ c_bad ∨ runtime_cert = r_bad`, optionally ∧ host/source, over fragment summaries, then rows. The scope covers **current row versions only** (not delete-masked), plus KE assertion sets with extractor digest `d_bad`. It reports counts by tier and class and auto-generates the impact plan.
4. **Narrow (CPU).** Recompute the fixed definition over the scope and compare projection hashes. Only rows whose projections changed cascade (early cutoff, `21_D1` D3). The ratio scope ÷ material is reported.
5. **Repair.** Class `repair`, eager by default for S1/S2. `refresh_driven(deadline)` is allowed only for S3 or non-defect improvements: T0 is then fixed in ≈ 1 day, T1 in ≈ 7, T2 in ≈ 45, by natural refresh.
6. **Downstream:**
   - FC-1 re-emits only changed keys (`25_E2` D13);
   - F2 re-extracts under new claim-input keys;
   - **the KE withdraws every assertion set produced under `d_bad`** with basis `extractor_defect`, including sets whose only evidence is a *non-current* observation, which is not re-extracted. F4 recomputes;
   - FC-2 re-renders affected entity pages;
   - G5 re-inserts documents whose segment-view keys changed;
   - caches need no flush: content and result caches are keyed by content key and release (`11_B1` D9).
7. **History.** Never reprocessed. Snapshot re-parses raw payloads lazily under current definitions (`14_B3` D13; `13_B2` D6), so a fixed extractor fixes historical reads for free. That avoids E1's ≈ $1.2M whole-history retrieval bill. A whole-history pass is an operator-approved event (`24_E1` D8).
8. **Verify.**
   - The post-repair lineage query returns 0 current rows bound to `d_bad`, and 0 active KE sets;
   - per-source metrics recover;
   - the report records rows, cost, wall time and residue (INV-8);
   - stored job outputs that cited affected documents are **enumerated** for support. They are not rewritten: outputs are point-in-time with their read tokens (`11_B1` D9; q-candidate 4).

**Numbers.** §0's table: a 6 h, 10%-of-layouts defect ≈ $2.8k GPU + 12.7k vCPU-h (≈ $0.6k). The re-parse reads ≤ 67 TB of recent payloads from the standard class, with no retrieval fees. A full-week, whole-corpus defect ≈ $0.8M, approaching a full migration. **The lever is detection latency**: the shadow gate, the date-drift gate and the per-source canaries.

**Options considered:**
- (a) re-run the whole pipeline over the corpus;
- (b) dataset-level lineage (OpenLineage-shaped, `25_E2` F11) to pick partitions;
- (c) **row-level forward lineage + materiality + current-rows-only + lazy history (chosen)**;
- (d) wait for natural refresh.

**Why not the others:**
- (a) is a $1.25M re-embed and a $1.2M history read for a bug in one template.
- (b) cannot find "rows whose applied template profile was X" (`25_E2` D12).
- (d) leaves wrong facts served for up to 45 days in T2. It is kept only for S3.

**Invariant:** INV-2, INV-5, INV-E5-e, INV-E2-a, INV-8, INV-13 (KE withdrawals are versions and are not overtaken).
**Failure mode:** **a rollback to an older digest re-adopts a revoked digest's artifacts**, because the bad digest was itself once "serving". *Mitigation:* `revoked` is checked at the binding condition (`25_E2` D5 (b), extended). A revoked digest's selected artifacts are excluded from reuse.
**Evidence class:** E5 on `25_E2` D3, D6, D12, `30_F2` D6, `24_E1` D8; E1 lens (F1 "repair", DLQ redrive); E3 (A5: public posting text asking for lineage that "pinpoints which source or stage broke")
**Outline delta:** EXTENDS `25_E2` D5 (new `revoked` state) and D6 (repair trigger → full protocol); RESOLVES `24_E1` D8's instruction to E5.

### D7 — Schema evolution: one compatibility rule at every layer, and readers that cover every live root

**Decision:**

| Layer | Compatible (metadata-only) | Semantic / breaking | Mechanism | Readers must cover |
|---|---|---|---|---|
| Observation records and packs (E1 D2) | an added optional field in self-describing records | a record-format version | new records only; **payload bytes never rewritten** (INV-1) | every format within payload retention (180 d) and stubs (400 d) |
| Tables (`obs`, `docs`, KE) | `schema-add` (CT-E1-3), rename by id | type change = a new `column_id@major` | expand (new column + backfill) → migrate consumers → contract (stop writing; unreferenced files GC'd at compaction) | every column version a retained cut names (24 h versions; cut roots) |
| Derived definitions (E2) | minor output-schema additions | a new digest = a new generation | D2 modes | the generations named by retained releases (7 d) |
| KE predicates and types (F1 D9) | new predicate, optional qualifier, open code | `predicate@v+1` + mapping (deterministic → derived backfill; re-extract → FC-1 backfill) | bucket-atomic | as-of reads keep `@v` meaning (DI-081) |
| Feeds (FC-1…4, CT-E4-2) | an added optional field (FULL_TRANSITIVE, `29_F1` F9) | `fmt n+1` | **dual-emit** n and n+1 for ≥ the feed's retention (7 d ≈ 6.8 TB for FC-1); resync snapshots use the newest fmt | both fmts within retention |
| Manifests and registry (CT-066) | an added optional field | `fmt n+1` | the publisher writes n+1; replicas and the pin pool read both | pin horizon (7 d) + rollback set |
| Segment formats (G1/G3/G4 builders) | — | a builder major | G5 structural release (D11 of G5) | every format a retained release references (7 d) |
| Public entity schemas (`11_B1` D13/D14) | `extended` additions | `version` bump | 90-day window; views pin predicate versions | B1's lifecycle |
| Identity policy (C1 D10) | — | p → p+1 | D8 | alias edges permanent |

- **The two-version rule** (F3): at most two versions of a schema are *live*.
- **The contract rule:** `from` retires only when both hold:
  - (i) no registered consumer declares it (CT-E2-1 `required_for`, CT-E5-9);
  - (ii) the **oldest live root** reaching it has expired. Roots are pins, feed retention, cursor roots, the rollback set, K1 frozen cuts and legal holds (CT-E1-4).
- Until both hold, every reader keeps both decoders. This is F4's "retained until … no longer needed to serve reads of earlier versions", made checkable (INV-E5-b).
- **No behaviour before cutover.** A new constraint (validation, a required field) is enforced on reads only after cutover. On writes it is enforced in `expanding` only as a *shadow* check. This avoids Spanner's "writes were blocked" window (F4).

**Options considered:**
- (a) in-place edits;
- (b) **expand / migrate / contract with ids and live-root contracts (chosen)**;
- (c) never change, only add (`29_F1` D9 (c));
- (d) unlimited versions with adapters.

**Why not the others:**
- (a) silently reinterprets history (`29_F1` F9: "un-delete" by name reuse).
- (c) accumulates zombie columns and predicates.
- (d) multiplies the reader test matrix and loses F1's provable two-version reasoning.

**Invariant:** INV-E5-b, INV-1, INV-18 (wire compatibility stays B1's), INV-14 (cursors and feeds never read a format their reader lacks).
**Failure mode:** **a consumer resyncs from a 6-day-old FC-1 fragment after the producer contracted fmt n.** *Mitigation:* contract is gated on the oldest live root, and FC-1 fragments are roots for 7 days (`27_E4` D2). So fmt n's decoder is still deployed, and the CI matrix tests readers against every live fmt.
**Evidence class:** E4 (F3, F4, F6; `29_F1` F9), E5
**Outline delta:** EXTENDS `29_F1` D9 (KE) and `25_E2` D5 (columns) to every layer; NEW CT-E5-9.

### D8 — Identity-policy migrations never shrink removal coverage

**Decision** (C1 D10's p → p+1, with removal safety added):
1. **Dry run** (C1: mandatory). Fan-in report per host, plus **the suppression intersection**: count the active suppressions whose scope key is the `from_key` of a planned alias edge.
2. **Derive before move.** For every alias edge `old → new` (CT-C1-04), the removal service receives a derived suppression `{derived_from, scope_key = new}` (CT-E5-8). It commits and is acknowledged in every region (RM1 protocol) **before** the policy pointer moves (INV-E5-c). Lifting the original lifts its derivations.
3. **Derive on sight.** Some suppressions are host- or prefix-scoped, or their URL clear text is gone (erasure keeps hashed keys only, `14_B3` D11). For those, intake (discovery, admission, live fetch) computes a URL's key under every **legacy policy that still keys an active suppression** (the set `P_legacy`) and probes the deny set. A hit inserts a derived current-key suppression and blocks admission. Normalisation is ≈ µs per URL, and `|P_legacy|` grows by at most one per policy change.
4. **Read time stays one probe.** Serving probes `doc_key` (current policy) only, because nothing reaches the served set without passing step 3 or step 2.
5. **No escrow.** Clear-text scope strings are not retained to re-key future policies (q-candidate 3).

**Options considered:**
- (a) re-key suppressions from retained clear text (escrow);
- (b) probe every legacy key at read time;
- (c) **derive-before-move plus derive-on-sight at intake (chosen)**.

**Why not the others:**
- (a) keeps erased URLs (which can name the person) in clear text indefinitely.
- (b) multiplies the ≈ 10⁷ probes/s per region by `|P_legacy|` and needs legacy keys for every served document. At 16 B × 10¹¹ that is 1.6 TB of index RAM per legacy policy.

**Invariant:** INV-E5-c, INV-4, INV-1 (history keeps the old keys, C1 D10).
**Failure mode:** **an erased page is rediscovered through a link after p+1 ships**, and its new key matches nothing. *Mitigation:* step 3 catches it at discovery, before fetch. The K3 resurrection test runs a policy change against a seeded erasure fixture.
**Evidence class:** E5 on `15_C1` D10, `14_B3` D1/D11
**Outline delta:** REFINES `14_B3` D1's failure mitigation and `15_C1` D10 (removal-safe order); NEW CT-E5-8.

### D9 — The copy-class registry: what holds removable bytes, how each class is reached, and how long it may keep them

**Decision.** Removal reaches a class through its registered mechanism. A class whose mechanism cannot meet RM2 is a defect.

| # | Copy class (owner) | Holds | Mechanism | Max residence after the purge starts | Verification |
|---|---|---|---|---|---|
| 1 | payload packs, S3/S4 (E1) | raw | rewrite per cycle (E1 D10) | ≤ cycle + 3 d | footer re-read; digest absent |
| 2 | `obs` rows, version index, dedup keys (E1) | metadata | purge tombstone; entries removed | 1 commit | lookup → tombstone |
| 3 | provenance stubs, 400 d (E1) | metadata (URL) | replaced by a hashed tombstone | 1 commit | lookup |
| 4 | `docs` rows, every column file and **every generation** (serving, building, retired, shadow) (E1/E2) | derived content | delete-mask → natural or forced fragment compaction → version expiry (F7) | ≤ D_force + 1 d | stable-row-id scan |
| 5 | inactive candidates, orphan files (E2) | derived content | TTL ≤ 7 d | ≤ 9 d | age bound |
| 6 | content packs and heads, per region (E1) | derived content | rewrite per cycle; head entries removed | ≤ cycle + 3 d | per-region scan |
| 7 | content caches, per region (E1/H5) | derived content | invalidate by key at logical delete | minutes | probe |
| 8 | retired-generation rows (A fp16, 30 d) (G2) | vectors = content (`36_G2` F10) | as class 4 | as 4 | as 4 |
| 9 | live segments L0…base, per region (G5) | postings, codes, rescoring vectors | natural or forced compaction by D_force | ≤ D_force | segment scan by `doc_key` |
| 10 | retained segments (hot window, pins, rollback set) and pin-pool caches (G5) | as 9 | **age out** once no live release references them (≤ 7 d) + GC 48 h; substitutes only on the expedited path | ≤ D_force + 9 d | root registry + absence |
| 11 | staged and compaction outputs in read regions (G5 D8) | as 9 | as 9 and 10 | as 9 | per region |
| 12 | FC-1/FC-2 feed fragments (E4) | pointers, keys, digests | TTL 7 d; withdrawals in band | 7 d | age |
| 13 | KE claims, evidence, mentions (F1/F2) | claim values | `purged` tombstone (`29_F1` D4) + compaction | ≤ D_force | claims-by-source empty |
| 14 | KE statements, entity revisions (365 d), projections, promoted bases (7 d) (F1/F5) | derived values | recompute substitute ("revision surgery"); bases age out | ≤ D_force + 7 d | support check |
| 15 | entity pages, view (a) (F5 → docs) | rendered text | re-render or S (FC-2); then as class 4 | as 4 | as 4 |
| 16 | aggregate side tables (dedup, tier, link features) (D3, C2) | statistics, memberships | dropped at the next aggregate run (cadence ≤ D_force) | ≤ D_force | membership lookup |
| 17 | `CollectionStats`, quality and link scores (G5, D3) | statistics | age out at the next generation | ≤ 1 d | — |
| 18 | result cache (H2) | result lists, snippets | read-time filter + TTL ≤ 10 min | 10 min | — |
| 19 | query-embedding cache (G2) | tenant query vectors | TTL ≤ 24 h | 24 h | age |
| 20 | LLM prefix and KV caches (E3/I4) | prompt states with source text | TTL (≤ 24 h), tenant-salted | 24 h | age |
| 21 | job outputs and blobs (I4) | quoted source content | read-time redaction + rewrite substitute (Y2 B11) | ≤ cycle + 3 d | citation-index lookup |
| 22 | pending webhook and Monitor deliveries (I4) | event payloads | filter at dispatch (`14_B3` D11 enforcement point) | at dispatch | — |
| 23 | propagation stamps (CT-E4-9), run events, lineage | metadata | TTL 7 d; lineage removed with its artifact | 7 d | age |
| 24 | K1 eval sets, frozen cuts, judged passages | content | **purge overrides the root**; eval set rewritten | ≤ cycle + 3 d | scan |
| 25 | K2 logs and traces | no content by construction (J2 D6) | TTL ≤ 28 d | 28 d | canary audit |
| 26 | backups and DR copies (E1 D11) | everything | expiry ≤ 30 d, or PurgeLog filter on restore | ≤ 30 d | restore drill |
| 27 | exports (WARC, legal-hold exports) (E1) | raw | export ledger; purge unless under legal hold | per class | ledger |
| 28 | object-store versioning and soft delete | prior object versions | non-current retention ≤ 7 d (E1 D10) | 7 d | config check |
| 29 | URL registry and frontier rows (C1) | URL text | `suppressed` (absorbing); clear text dropped for erasure; hashed key kept | 1 commit | lookup |
| 30 | quarantine queues (E4 D5) | descriptors (pointers only, HD-2) | pointers resolve to tombstones | — | — |

- **Content-bearing vs statistic-bearing.** Classes holding text, vectors, rendered values or quotes (1, 4–11, 13–15, 18–22, 24, 26, 27) are purged. Classes holding counts and scores (16, 17) age out at their next recompute, whose cadence is bounded by D_force. A count is not the content (F8's Art. 17 concerns the personal data itself).
- **TTL-bounded classes** holding derived content have TTL ≤ RM2 − 2 d = 28 d, or they must support targeted purge.

**Options considered:**
- (a) E1's observation-byte classes only (INV-E1-b);
- (b) **every class that can hold bytes derived from an observation (chosen)**;
- (c) rely on read-time suppression and let bytes age out under each class's own retention.

**Why not the others:**
- (a) misses vectors, claims, job outputs, eval sets and prefix caches, each of which can reconstruct content (`36_G2` F10).
- (c) leaves bytes for 180 days (history), 365 days (revisions) or "forever" (tags, F7).

**Invariant:** INV-E5-d, INV-E1-b (generalised), INV-4.
**Failure mode:** **an unregistered class appears** (a debugging dump of passages). *Mitigation:* a write path creating content outside a registered class fails the K3 static check. The weekly canary purge (D12) finds the canary's tag in sampled sinks.
**Evidence class:** E5 on E4 (F7); `24_E1` D10, `36_G2` D12, `29_F1` D10, `45_I4` (REQ-I4-31), `51_J2` D3/D6
**Outline delta:** GENERALISES `24_E1` INV-E1-b; NEW CT-E5-5.

### D10 — The removal closure: from a scope to every artifact, across stacks, every generation, and never beyond what the basis names

**Decision.** `closure(scope, basis)` (CT-E5-4) walks, in order:
1. **Scope → keys.**
   - url / prefix / host → `url_key`s (registry, version index);
   - content_digest → `obs_id`s by digest;
   - entity → `entity_id` + memberships (`29_F1` D10 via `ke_claims_by_entity`);
   - source (vendor) → `source_key`;
   - tenant → tenant scope.
2. **Keys → observations:** version index → `obs_id`s (≈ 10 versions per URL), payload refs, digests.
3. **Observations → documents:** PK index → `doc_key` (only if the URL is the served canonical) → row versions → every column binding in **every generation** (class 4, 8), inactive candidates (5), content refs (6).
4. **Carry and reuse edges.**
   - Walk `carried_from` (`25_E2` CT-E2-3). A live successor whose vector was carried from a purged observation is re-embedded (`36_G2` D12). This happens under content_digest-scoped erasure, when an old version held the personal data and the current one does not.
   - Artifact keys include `url_key` context (`21_D1` D2), so no cross-URL artifact is shared at C0.
5. **Documents → index:** segments by `doc_key` in every tier, live and retained, in every region (9–11).
6. **Observations → KE:**
   - claims by `source_key`/`obs_id` (13) → statements by `support_sources` → revisions (14) → entity pages (15);
   - for entity scope, every claim of the entity (the id is reserved forever, INV-9). Hashed mention keys stay, so a re-crawl's mentions are re-suppressed at resolution (`29_F1` D10).
7. **Everything → jobs:** I4's **citation index** `(doc_key | entity_id) → (job_id, item_id)`, built from step logs' read tokens and cited URLs (INV-5) → class 21.
8. **Caches and TTL classes:** listed for verification only.

**Rules:**
- **Never expand beyond the basis.** Mirrors, other URLs with the same digest and dedup-cluster siblings are returned as `related_scopes[]` *suggestions* for K3. They are never auto-suppressed (F8: §512(d) notices locate references; Art. 17(2) is "reasonable steps"). D3 re-elects a cluster's canonical among unsuppressed members (`23_D3` FD-9).
- **The statement recompute** for a source-scoped removal drops the source's support. F4 recomputes values, and a statement whose only support was purged becomes absent (unknown, INV-15), never `NO_VALUE`.

**Options considered:**
- (a) per-owner removal handlers triggered by a broadcast;
- (b) **one lineage-driven closure with per-class work lists (chosen)**;
- (c) a global reverse index from observations to every artifact.

**Why not the others:**
- (a) cannot prove completeness: no one knows which handler was missing.
- (c) is the 10¹²-edge structure `25_E2` D12 rejected. The closure evaluates over fragment summaries and point indexes instead.

**Invariant:** INV-E5-d, INV-4, INV-5, INV-9, INV-15.
**Failure mode:** **the citation index lags**, so a job output quoting the source is not in the work list. *Mitigation:* read-time redaction (I4) is the authority meanwhile. The purge receipt for class 21 requires the citation index's watermark to be ≥ `t_rm_accept`.
**Evidence class:** E5 on `25_E2` D12, `29_F1` D10, `36_G2` D12, `45_I4`; E4 (F8)
**Outline delta:** NEW CT-E5-4; REFINES `14_B3` D11 §2 (reach) into an executable closure.

### D11 — Purge scheduling against RM2: cycles, holds, natural-compaction riding, a forced deadline, an expedited path and the PurgeLog

**Decision:**
- **Precondition:** RM1 suppression is acknowledged in every region (`14_B3` D11). Nothing is purged that a reader could still return.
- **Cycles.** Purges batch into cycles **twice weekly** (`purge_cycle_days` = 3.5, PROPOSED), so each pack is rewritten once per cycle (`24_E1` D10). Volume: ≈ 1.2×10⁵ URLs per cycle at the hypothetical rate.
- **Per-basis hold** (K3 ratifies):
  - erasure, owner_request: 0;
  - legal_takedown: optional `H_b ≤ D_force − 7 d`, so that a put-back (F8 §512(g)) needs no re-crawl;
  - policy: per class;
  - vendor_withdrawal: per contract;
  - tenant_delete: **crypto-shred** the team's envelope key (`51_J2` D3), then GC.
- **The deadline schedule** (RM2 = 30 d):

  | Step | Due (days after `t_rm_accept`) |
  |---|---|
  | RM1 suppression, all regions | ≤ 15 min |
  | logical deletes in sources of truth (`obs`, `docs`, KE), packs rewritten | next cycle (≤ 3.5) + hold + ≤ 3 |
  | segments and fragments compacted (natural, else **forced**) | ≤ **D_force = 20** |
  | retained segments and roots aged out (pin horizon) | ≤ 27 |
  | GC safety delay (`24_E1` D9) | ≤ 29 |
  | verification and receipt | ≤ 30 |

- **Ride natural compaction.** G5's compaction planner (CT-G5-04) receives each purge's per-segment deadline. A segment whose predicted natural compaction (from its dead-fraction growth) lands before D_force is left alone. Otherwise a targeted compaction is scheduled for D_force − 1 d. Expected natural intervals are T2 base ≈ 16 d, T1 ≈ 4 d, T0 ≈ 1 d, docs fragments ≈ 17 d, so forced compactions are the exception. Forcing every touched segment instead would rewrite ≈ 33.7 TB/day per copy (§0).
- **Purge substitutes only on the expedited path** (CF-E5-2). Retained segments age out within the 7-day pin horizon after the last release that references them. A purge that starts by day 20 therefore needs no substitutes. Substitutes (`39_G5` D12) remain for an **expedited purge** (a court order or deadline < RM2, target ≤ 72 h):
  - forced compaction of every live segment now;
  - substitutes for every retained segment;
  - immediate pack rewrites;
  - cache flush by key.
- **Restore and replay.** The PurgeLog (CT-E5-7) is replicated with the deny set. Every restore (E1 DR, G5 rebuild, KE resync, E4 resync) applies the PurgeLog, then the deny set, **before** serving or emitting (FS-15). Backups expire ≤ 30 d, or restore is filtered.
- **Lifting** a suppression whose bytes were purged means a re-fetch and re-derivation through the normal path. Never an "un-purge".

**Options considered:**
- (a) purge on request, one rewrite per request;
- (b) cycle-batched with every touched segment forced each cycle;
- (c) **cycle-batched, natural-compaction riding with a forced deadline, substitutes only when expedited (chosen)**;
- (d) crypto-shredding everywhere.

**Why not the others:**
- (a) costs a 64 MiB pack copy and a segment rewrite per URL (`24_E1` D10 (c)).
- (b) rewrites the whole index every cycle: ≈ 33.7 TB/day per copy, which adds 0.8–1.25× G5's whole compaction volume (27–41 TB/day) on top of it.
- (d) needs URL-granularity keys: ≈ 4.5×10¹¹ keys, ≈ 21 TB of key store (`24_E1` D10). It is kept for tenant scope at C0 and as the evolution path for host scope.

**Invariant:** INV-4, INV-E5-d, INV-12 (compaction outputs are referenced only after staging, G5 D8).
**Failure mode:** **a segment's predicted natural compaction slips** (merge admission paused under RAM pressure, G5 FD-13). *Mitigation:* the forced deadline is absolute. Merge admission may delay merges but never past a purge deadline, and the forced compaction gets reserved headroom.
**Evidence class:** E5 on E4 (F7); worksheet rows; `24_E1` D9, D10; `39_G5` D9, D12
**Outline delta:** REFINES `39_G5` D12 (substitutes become the expedited path); EXTENDS `14_B3` D11 §9 (a schedule); NEW CT-E5-6/7.

### D12 — Verification: receipts per class and region, an empty closure, and canary purges

**Decision:**
- **Receipt** (CT-E5-6) has one entry per (class, region): mechanism, evidence and time. E1's CT-E1-5 receipts are entries. The purge is `verified` only when every class the closure listed has an entry.
- **Three checks:**
  - **logical:** `closure(scope)` over *live* artifacts returns only tombstones;
  - **physical:** rewritten packs and segments re-read, old objects absent, versioning non-current ≤ 7 d;
  - **temporal:** TTL and age-out classes are proved by the age of their oldest entry vs `t_purge_start`.
- **Canary purges (weekly).** A synthetic site under our control publishes pages carrying a unique canary token. The pages are crawled through the normal path, so they reach classes 1–30: indexed, extracted, entity-linked, cited by synthetic Websets and Agent runs, cached and backed up. Each week one canary page gets an erasure. Verification proves its absence from every class by day 30. The token's presence in any sampled sink, including unregistered ones, fails the audit (the J2 canary-audit pattern).
- **Clocks:** `t_rm_accept`, `t_purge_start`, `t_class_done[class, region]`, `t_purged` are registered (INV-7). RM2 is measured per basis as mergeable histograms (K2).

**Options considered:**
- (a) trust each executor's success return;
- (b) a full content scan of every store;
- (c) **per-class receipts + closure check + canary purges (chosen)**.

**Why not the others:**
- (a) cannot detect a missed class.
- (b) scans ≈ 50 PB per purge.

**Invariant:** INV-E5-d, INV-E1-b, INV-8 (the receipt is the fail-loud record; per-item suppression stays undisclosed to clients).
**Failure mode:** **the canary is purged but a region's NVMe cache keeps a stale segment copy.** *Detection:* the class 10/11 per-region verification enumerates replica-local caches by `doc_key` (`39_G5` D12). *Recovery:* evict, then re-verify.
**Evidence class:** E5; `24_E1` D10, `39_G5` D12, `51_J2` (canary audit)
**Outline delta:** EXTENDS `14_B3` D11 §9 (verify) into a continuous drill.

### D13 — Removal inside migrations, backfills, repairs and rollbacks

**Decision:**
- **Backfills and repairs skip suppressed keys.** The planner excludes every `doc_key` in the current deny set (all bases, not only purge bases): no GPU is spent and no new copy is made. A noindex lift requires a newer observation anyway, which the fresh path derives (`14_B3` D11 §7).
- **Every generation is in reach:** serving, building, retired (A's 30-day fp16 rows), shadow, inactive candidates. The closure (D10) enumerates them by column-file generation.
- **Expand reaches removals first** (F3's delete-only). A new generation is created with deny-set hygiene active. The commit authority drops purged rows (`25_E2` D8), and the backfill's cut C0 is taken *after* the generation registers, so no row purged before C0 is scheduled.
- **Rollback re-applies current state.** A rollback release carries the **current** deletion overlay (`14_B3` D6). A rollback migration (D4) never reuses an artifact whose input is purged or revoked (INV-E5-d, INV-E5-e).
- **KE migrations:** a predicate migration's both versions are in the closure. A bucket switch recomputes without purged supports.

**Options considered:**
- (a) let read-time suppression cover migrations;
- (b) **explicit migration-removal rules (chosen)**.

**Why not:** (a) spends GPU on suppressed content, creates fresh copies that later need purging, and lets a rollback to A's retained rows resurface bytes whose B copies were purged.
**Invariant:** INV-4, INV-E5-d, INV-E5-e, INV-12.
**Failure mode:** **a backfill worker leased a fragment before a purge and commits its vector after.** *Mitigation:* the authority's binding condition (d) ("row not purged", `25_E2` D5) drops it, and the candidate file is class 5 (TTL ≤ 7 d).
**Evidence class:** E5 on `25_E2` D5, D8, D13; `14_B3` D6, D11; E4 (F3)
**Outline delta:** CONFIRMS FS-06; EXTENDS A6-129 to migrations.

---

## 5. Deep dives (mechanism → invariant → decision)

**5.1 Why a re-embed cannot be partial, and what ordering is still for.**
- *Mechanism:* without trained compatibility (F2), a dot product between a B query and an A document is meaningless. A read set that mixes spaces returns nonsense neighbours (FS-20). So completeness is all-or-nothing per read set, and the switch is a pointer move between two complete views (F5).
- *Invariant:* INV-11, INV-E5-a.
- *Decision:* D3. Ordering moves *evidence* earlier, through the T0 gate at 3.9% of spend. It does not move quality earlier. FastFill's ordering gains need a compatible model we may not train.

**5.2 Why the bake is tiered.**
- *Mechanism:* a rollback needs A vectors for every document that changed after cutover. Dual-maintaining A costs exactly what re-embedding those documents would cost later, but it is paid always instead of only on rollback. The insurance is worth buying only where a gap hurts: T0, where the view is required for updates and churn is 25%/day.
- *Invariant:* INV-11 (an optional view may lack a document), INV-12.
- *Decision:* D4.

**5.3 Why repair is cheap when detection is fast.**
- *Mechanism:* artifact keys over immediate inputs mean that a fixed extractor that leaves a projection unchanged stops the cascade there (`25_E2` D3). The lineage scope is (bad window × G-CPU rate), and the material set is (scope × affected share).
- *Invariant:* INV-2, INV-24.
- *Decision:* D6. Every hour of detection latency adds ≈ 2.5×10⁸ scope rows. Shadow gates and drift alarms are the spend that matters.

**5.4 Why identity migrations are removal events.**
- *Mechanism:* the deny set keys on hashes of canonical strings. A policy change moves the canonical string, and erasure deliberately destroys the clear text needed to recompute it.
- *Invariant:* INV-E5-c.
- *Decision:* D8. Derive what you can before the pointer moves. Probe legacy keys wherever a URL is still in clear text (intake), and never at serving, where only keys exist.

**5.5 Why purges ride compaction.**
- *Mechanism:* removals are sparse but uniform (≈ 370 per T2 base segment per week), so batching cannot reduce the *number* of touched segments, only how often each is rewritten. Natural compaction already rewrites every segment within ≈ 16 days.
- *Invariant:* INV-4 (read-time authority makes physical latency a hygiene clock, RM2, not a correctness clock).
- *Decision:* D11.

---

## 6. Trade-offs and alternatives (by mechanism; Exa labelled)

| Concern | Compared options (mechanism) | Chosen | Exa (label, date) |
|---|---|---|---|
| Model migration | stop-the-world rebuild · backward-compatible training / FastFill partial backfill (F2; trained) · in-place reindex (Vespa default, mixed states, F5) · new field/collection + atomic alias swap (F5) · **dual-write + ordered backfill + staged gates + per-region atomic switch** · two-space rank fusion | D3 | **DISCLOSED** (Skeleton, event 2026-11-05; F1): dual-write into a new column, whole-index backfill on up to 4,000 GPUs, validate, switch, stop writing, retire |
| Cutover granularity | global · **per region** · per tier · per-request canary binding (option for X2) | D3 | **UNKNOWN** |
| Rollback window | none · **tiered 72 h bake** · all tiers 72 h · 30 days | D4 | **UNKNOWN** |
| Schema change | in-place DDL · **intermediate states / expand-migrate-contract** (F3, F6) · versioned copies forever | D7 | **INFERRED** from "partial schemas" and column backfills (`24_E1` F10; F1) |
| Repair scoping | full recompute · dataset lineage · **row lineage + materiality + current rows + lazy history** | D6 | **DISCLOSED**: fragment repair and DLQ redrive (F1); scoping mechanism **UNKNOWN** |
| Physical purge | rebuild-driven · per-request rewrite · **cycle batches + natural-compaction riding + forced deadline** · crypto-shredding (tenant scope at C0) | D11 | **UNKNOWN**; crawl history persists pages "even if we filter it out" (`01_A7` F20) |
| Retention roots | honour roots (Iceberg tags "forever", F7) · **purge overrides roots** | D9, D11 | **UNKNOWN** |
| Restore safety | rewrite backups · short-TTL backups · **PurgeLog replay before serving** (+ ≤ 30 d expiry) | D11 | **UNKNOWN** |
| Identity migration × removal | clear-text escrow · read-time multi-policy probe · **derive-before-move + derive-on-sight** | D8 | **UNKNOWN** |
| Removal trigger (documented) | — | noindex at next re-fetch (exact) | **DOCUMENTED** (crawler page, 2026-11-13; F9) |

---

## 7. Failure modes and drills

| # | Inject | A naïve system shows | Detect | Recover | Invariant |
|---|---|---|---|---|---|
| FD-1 | the backfill block expires at 85% | a half-B index, or a stall | parity < target; booking expiry | A stays served; re-price the residue; switch waits | INV-E5-a |
| FD-2 | B's query encoder is routable in the EU before B's segments are staged | nonsense neighbours | G5 pairing check; CT-E3-5 readiness | refuse the release | INV-11 |
| FD-3 | a late A vector arrives after cutover | old vectors in the new view | binding-condition reject | stored, never bound | INV-12 |
| FD-4 | B regresses online on day 2 | days of degraded search | K1 online canary; S-router regret | rollback release: T0/T1 in minutes; T2 dips ≈ 2% and catches up | INV-12, INV-11 |
| FD-5 | the regression is found on day 10 (after contract) | an expensive panic re-embed | as FD-4 | forward migration to A: ≈ 28k GPU-h (≈ $0.19M), ≈ 14 h on a block or ≈ 6 days on lending | INV-E5-a |
| FD-6 | an extractor deploy blanks dates on one template for 6 h | "no date" served as fact for weeks | `VALID_NULL` drift; per-source canary | revoke; lineage by applied component; materiality; eager repair ≈ $3k | INV-E5-e, INV-2 |
| FD-7 | a rollback to an old digest picks up the revoked digest's artifacts | the bug returns | revoked check at binding | excluded from reuse | INV-E5-e |
| FD-8 | a re-embed and an extractor repair overlap | double GPU on repaired rows | fence metric | the downstream defers the fenced rows | INV-6, INV-2 |
| FD-9 | p+1 re-keys an erased URL; a link rediscovers it | the erased page is crawled and served | intake legacy probe | derived suppression on sight; never admitted | INV-E5-c |
| FD-10 | erasure while a 7-day pin references the segment | the page in the pinned replay | read-time deny set | hidden now; segment compacts by D_force; the pin ages out | INV-4 |
| FD-11 | the purge misses A's retired fp16 rows | vectors of an erased page survive 30 days | closure lists every generation; class 8 scan | purge them | INV-E5-d |
| FD-12 | the current vector is carried from an erased old version | an embedding of erased text stays live | `carried_from` walk | re-embed the successor | INV-E5-d |
| FD-13 | restore from a 20-day-old backup after a home-region loss | erased pages return | restore runbook gate | PurgeLog, then deny set, before serving | INV-4 |
| FD-14 | an engineer's debugging export holds passages | an unregistered copy survives | canary token found in a sink | delete; register or ban the sink | INV-E1-b |
| FD-15 | FC-1 changes format while F2 lags 5 days | F2 cannot read its backlog | reader CI matrix | dual-emit for 7 d; contract gated on the oldest root | INV-E5-b |
| FD-16 | a manifest format change while 7-day pins exist | pinned replays fail | pin-pool decode errors | both formats until the oldest pin expires | INV-E5-b |
| FD-17 | erasure of a person entity during a predicate migration | old-version claims survive | closure covers both versions | purge both; the id stays reserved | INV-9, INV-E5-d |
| FD-18 | a backfill from a C0 taken before a removal schedules the removed row | GPU spent; a new copy | planner deny-set filter | skipped; the authority drops it | INV-4 |
| FD-19 | merge admission paused (RAM pressure) past a purge deadline | bytes past RM2 | deadline monitor | forced compaction in reserved headroom | INV-4 |
| FD-20 | the controller crashes between the primary and EU cutovers | split state, unknown progress | stale `state_version` | the new epoch resumes; per-region release ids are idempotent | INV-12, INV-16 |

---

## 8. Evolution (v0 → design point)

| Stage | Shape | What deliberately does not change |
|---|---|---|
| **v0** (5×10⁶ served; one host, `13_B2` §6) | the controller as a loop in-process; a full re-embed ≈ 9 GPU-h (`backfill_gpu_h` v0) runs in the steady pool; no bake (instant rebuild); purge is synchronous: rewrite, compaction and verify in one run; canary purge in CI | the `Migration` record, the four modes, the closure, the copy-class registry, the PurgeLog, INV-E5-a…e |
| **C0 at scale** | 2,048-GPU blocks; staged gates; tiered bake; cycle-batched purges riding compaction; weekly canary purges in production | the same contracts |
| **C1–C3** | Agent Monitors (C2): KE change feed consumers in the closure; Snapshot (C2): history packs purged per cycle (already C0 for erasure); private corpora (C3): tenant scope crypto-shredding; HD-8 write-back: `agent_job` claims in the closure | INV-E5-d |
| **Measured evolutions** | Exa's "single-button" aspiration (F1): auto-approval of migrations inside policy bands; crypto-erasure per (host, month) when host-scope purges dominate (`24_E1` D10); a cross-URL CAS (`24_E1` D4) would need closure edges for shared artifacts first | atomic switch per read set (HD-9); RM1 read-time authority |

---

## 9. Invariants upheld (and how)

| INV | How E5 upholds it |
|---|---|
| INV-1 | migrations never write observations; record formats evolve forward-only; purge and policy expiry are the only payload changes (D7, D11) |
| INV-2 | migrations are derivations under new generations; fences change cost, never results (D5); repairs never recompute unchanged projections (D6) |
| INV-3 | cutover only at output-complete parity; convergent rows enter releases only when complete (D2, D3) |
| INV-4 | closure over 30 classes; schedule against RM2; skip suppressed keys; PurgeLog on restore; rollbacks carry current overlays (D9–D13) |
| INV-5 | releases name generations and spaces; substitutions carry receipts; repairs report scope and residue (D3, D6, D12) |
| INV-6 | impact plans, reservations and capacity bookings per migration; pause at 1.5× (D5) |
| INV-7 | `t_cutover`, `t_purge_start`, `t_class_done`, `t_purged` are registered clocks (D12) |
| INV-8 | residue, parity, rejects and receipts are visible states; nothing reports "done" with residue (D1, D12) |
| INV-9 | entity ids survive migrations and erasure; reserved forever (D10, FD-17) |
| INV-10 | per-region cutover; regional receipts; tokens stay region-bound across migrations (D3, D12) |
| INV-11 | one model set per read set; parity; per-document agreement through the T2 dip (D3, D4) |
| INV-12 | fenced controller; forward-only rollback; revoked artifacts never activate (D1, D4, D6) |
| INV-13 | KE withdrawals as versions; re-keys keep per-key order via alias edges (D6, D8) |
| INV-14 | live cursors keep their bound K and spaces until validity ends (D7) |
| INV-16 | migration events and purge requests are keyed and idempotent (CT-E5-2, CT-E5-6, CT-E5-8) |
| INV-17 | tier moves during migrations stay single-manifest (G5); aggregate-diff limits (D2) |
| INV-18 | public schema changes stay in B1's lifecycle (D7) |
| INV-24 | early cutoff in repairs; backfills skip unchanged inputs (D6) |
| **INV-E5-a** (new) | **Serving completeness during change.** Every view a read set can bind is complete under exactly one generation (atomic mode), or under per-row valid generations (convergent). A migration never leaves a view with neither complete, and an abort is a forward release to the previous state |
| **INV-E5-b** (new) | **Two live versions; readers cover live roots.** At most two versions of any schema, space or format are live. Every reader supports every version reachable from a live root (pins, feeds, cursors, rollback sets, frozen cuts, retention) |
| **INV-E5-c** (new) | **Migrations never shrink removal coverage.** For every active suppression and every live identity policy, the suppression matches. Derived suppressions commit before a policy pointer moves |
| **INV-E5-d** (new) | **Removal closure.** Within RM2, no registered copy class holds bytes derived from a purged input. Reuse by key, carry-forward, rollback, replay or restore never re-materialises them |
| **INV-E5-e** (new) | **Revocation.** An artifact produced under a revoked definition, runtime or model is never bound, reused or published again |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (Skeleton talk, event 2026-11-05; F1): dual-write into a new column, whole-index backfill on up to 4,000 GPUs, validate, switch, retire; appends continue; failed fragments are repaired; a DLQ allows redrive.
> - **DOCUMENTED** (crawler page, 2026-11-13; F9): noindex removes a page at the next re-fetch; robots.txt does not de-index.
> - **UNKNOWN:** Exa's erasure process, purge clocks, rollback windows and schema-evolution mechanics.

---

## Open questions

1. **Bake window and tiers** (D4). 72 h on T0 + T1 (≈ $49k) is PROPOSED. Alternatives: every tier for 72 h ($84k), 7 days ($197k), or none. *Hedge:* the bake is a migration parameter, and K1's online canaries decide whether regressions surface inside 72 h (q-candidate 1).
2. **Art. 19 recipient notification vs per-item non-disclosure** (F8; `14_B3` D11 §10). Erasure redacts tenants' stored outputs (Y2 B11). Does the controller notify those tenants? *Hedge:* the citation index makes the affected set enumerable; no client-visible per-item notice at C0 (q-candidate 2; CF-E5-6).
3. **Clear-text escrow for erasure suppressions** (D8). *Hedge:* derive-before-move plus derive-on-sight, with no escrow. K3 may choose escrow under legal hold (q-candidate 3).
4. **Corrections into tenant outputs after a defect** (D6). *Hedge:* enumerate, never rewrite (q-candidate 4).
5. **KE entity vectors across a space switch** (D3). `F5` is absent. The design assumes the KE vector backend dual-maintains A and B and selects by the read set's `M`, so entity vectors switch with the web release. F5 confirms; X2 checks `36_G2` D2's "one space per release" across stacks (CF-E5-7).
6. **Legal-takedown purge hold** (D11). Optional, ≤ D_force − 7 d. K3 ratifies whether a hold is wanted at all, given §512(d) treats disabling access as sufficient (CF-E5-5).
7. **Per-request canary binding** for structural releases (§6). Binding a fraction of requests to release n while others bind n−1 is compatible with INV-11. It changes RM-F's "newest activated R", so X2 decides; the default is a whole-region switch.
8. **Natural-compaction predictions** (D11). Dead-fraction growth rates (T2 ≈ 0.94%/day) are E5 estimates. K2 measures them; the forced deadline is the hedge.
9. **The removal volume** of 10⁶ URLs/month is hypothetical (`24_E1`). Above ≈ 10⁷/month, natural compaction still suffices, but pack rewrites per cycle rise ≈ linearly (`24_E1` D10).
10. **Absent notes.** K3 (bases, holds, clocks, the static check), F3/F4 (statement recompute after support loss), G1 (whether `lexical` terms are a stored column, which decides convergent vs atomic for analyser changes). Stated as assumptions above, for X2.
11. **INV numbering.** INV-E5-a…e are proposed for X2.

## Spec requirements emitted

1. **REQ-E5-01 (MUST)** Every change that alters the meaning of stored artifacts (§3 kinds) is a `Migration` record (CT-E5-1) driven by one fenced controller through `proposed → expanding → backfilling → verifying → cutting_over → baking → contracting`. Transitions are CAS with `op_id`. *Acceptance:* a zombie-controller test cannot move a state backwards; a lost transition response resolves by `op_id` lookup.
2. **REQ-E5-02 (MUST)** At most two versions of any target are live, and a third is refused until one contracts or is abandoned (INV-E5-b). *Acceptance:* registering a third live generation for `doc_vec` fails.
3. **REQ-E5-03 (MUST)** Every target declares a coupling class mapping to exactly one cutover mode (atomic, convergent, bucket-atomic, aggregate-diff). A target with a cross-row consumer is atomic. *Acceptance:* a registry lint rejects a convergent column used as a fusion feature.
4. **REQ-E5-04 (MUST)** Atomic migrations never place two generations of a view family in one read set. The switch is one structural release per region, pairing views with their query-side artefacts (CT-066 `models`, CT-E3-4). *Acceptance:* a read-set audit over the switch window finds no trace with mixed `space_id`s; the FS-20 test refuses an encoder-first release.
5. **REQ-E5-05 (MUST)** Dual-write (or dual-emit) is active before cut C0 is recorded, and the backfill plans from C0. *Acceptance:* every served doc version after C0 has a `to` binding without backfill work.
6. **REQ-E5-06 (MUST)** Cutover requires per-tier parity (|lacking `to`| ≤ |lacking `from`| + δ, δ PROPOSED 10⁻⁴), passing K1 slices in the deployed representation, certificates for every runtime, and E3 readiness (`servable ∧ floor_met`) per region. *Acceptance:* a fixture with 0.1% missing B vectors in T0 blocks cutover.
7. **REQ-E5-07 (SHOULD)** Re-embeds run staged gates after T0 and after T0 + T1, before the T2 backfill. An abort retains `to` as inactive and redirects the remaining reserved capacity. *Acceptance:* a fixture where B loses on T0 slices stops before T2 work is leased.
8. **REQ-E5-08 (MUST)** The primary region cuts over first. Read regions cut over after a soak (PROPOSED 24 h). T2 switches by per-replica rolling swap without dual residency, within the N+1 replica floor. *Acceptance:* during the T2 swap, H2 binds release n only when ≥ h_min replicas per shard group have it.
9. **REQ-E5-09 (MUST)** After the last regional cutover, the `from` generation stays dual-maintained for the bake tiers (PROPOSED T0 + T1, 72 h). A rollback inside the bake is one release per region. *Acceptance:* a rollback drill on day 2 restores A in T0/T1 within the G5 reload bound, and T2's dip is reported as residue.
10. **REQ-E5-10 (MUST)** After contract, `from`'s read path (query encoder and segments) stays servable for the pin horizon (7 d), and its fp16 rows for 30 d, inside purge reach. *Acceptance:* a pinned replay of a pre-cutover release succeeds on day 6; an erasure on day 10 removes the A rows.
11. **REQ-E5-11 (MUST)** At most one atomic migration per view family is in flight. Overlapping migrations apply the affected-set fence (downstream defers rows in the upstream's affected set). *Acceptance:* a concurrent repair + re-embed fixture spends no GPU twice on fenced rows and ends in the same state as the serial order.
12. **REQ-E5-12 (MUST)** Every migration reserves its impact plan under a budget owner, records plan vs actual, pauses at 1.5× plan, and pauses backfill at RED/BLACK pressure. *Acceptance:* an over-budget fixture pauses; a pressure drill pauses `backfill` before `fresh` is affected.
13. **REQ-E5-13 (MUST)** CT-E2-1 gains a `revoked` state for definitions, runtimes and models. Artifacts produced under a revoked id are never bound, reused by key, or published (INV-E5-e). *Acceptance:* REQ-A6-02 (ii) extended: a rollback to a pre-defect digest does not reuse any artifact selected under the revoked digest.
14. **REQ-E5-14 (MUST)** A repair runs contain → scope (forward lineage over current row versions and KE assertion sets) → materiality (CPU recompute; cascade only changed projections) → repair (`repair` class) → downstream (FC-1 re-emit, KE withdrawal basis `extractor_defect`, FC-2 re-render) → verify (zero current bindings to the revoked digest). *Acceptance:* the K-F5 drill on a seeded one-template date bug reports scope, material and residue counts, and the residue reaches 0.
15. **REQ-E5-15 (MUST)** Repairs never reprocess non-current observations. Historical reads use lazy re-parse under current definitions. A whole-history pass is an operator-approved migration with its own impact plan. *Acceptance:* after a repair, a Snapshot read of a pre-repair version returns the fixed extraction.
16. **REQ-E5-16 (MUST)** Every schema layer (§D7 table) follows additive-is-metadata-only and semantic-is-expand-migrate-contract. `from` contracts only when no registered consumer declares it and its oldest live root has expired (CT-E5-9). *Acceptance:* contracting FC-1 fmt n while a 6-day-old fragment is rooted is refused.
17. **REQ-E5-17 (MUST)** Feed format changes dual-emit both formats for ≥ the feed's retention, and resync snapshots carry the newest format. *Acceptance:* a consumer 5 days behind drains both formats without error.
18. **REQ-E5-18 (MUST)** An identity-policy migration writes and acknowledges derived suppressions for every alias edge whose `from_key` is suppressed **before** the policy pointer moves. Intake probes keys under every legacy policy that still keys an active suppression, and derives a current-key suppression on a hit (INV-E5-c). *Acceptance:* the resurrection fixture (erased URL, clear text gone, p+1 changes its key, rediscovery by link) never admits the URL.
19. **REQ-E5-19 (MUST)** A copy-class registry (CT-E5-5) enumerates every class that can hold bytes derived from an observation, with holds, mechanism, max residence and verification. A content-bearing TTL class has TTL ≤ 28 d. A write path to an unregistered class fails the static check. *Acceptance:* the registry lint passes; an unregistered sink fixture fails CI.
20. **REQ-E5-20 (MUST)** `closure(scope, basis)` (CT-E5-4) covers keys → observations → documents (every generation, inactive candidates, carried-forward successors) → segments (live, retained, every region) → KE claims, statements, revisions, entity pages → job outputs via the citation index → caches. It never auto-expands beyond the basis; related scopes are suggestions only. *Acceptance:* a seeded erasure's closure lists items in every applicable class, and a mirror URL appears only in `related_scopes`.
21. **REQ-E5-21 (MUST)** Purges run in cycles (PROPOSED every 3.5 d) after RM1 acknowledgement in all regions. Segments and fragments not naturally compacted by D_force (20 d) are force-compacted. Retained roots age out within the pin horizon. Verification completes within RM2 (30 d). *Acceptance:* the RM2 histogram per basis is ≤ 30 d at p100 over a quarter of canary and real purges.
22. **REQ-E5-22 (MUST)** An expedited purge (deadline < RM2, target ≤ 72 h) forces compactions now, writes G5 purge substitutes for retained segments, rewrites packs and flushes caches by key. *Acceptance:* the 72 h drill.
23. **REQ-E5-23 (MUST)** Every restore or replay path applies the PurgeLog (CT-E5-7), then the current deny set, before serving or emitting. Backups expire ≤ 30 d or are restore-filtered. *Acceptance:* the FS-15 drill from a 20-day-old backup returns no purged item.
24. **REQ-E5-24 (MUST)** Each purge produces per-class, per-region receipts. It is `verified` only when the logical closure over live artifacts is tombstones-only, rewritten objects are confirmed absent, and TTL classes are age-proved. *Acceptance:* removing one class's receipt keeps the purge unverified, and K2 pages before RM2.
25. **REQ-E5-25 (SHOULD)** A weekly canary purge erases a synthetic tagged page that traversed every copy class, and audits sampled sinks for the tag. *Acceptance:* the canary's RM2 is reported weekly; a planted unregistered copy is found.
26. **REQ-E5-26 (MUST)** Backfills and repairs skip every key in the current deny set. Every generation (serving, building, retired, shadow, inactive candidates) is in purge reach. Rollbacks carry current deletion overlays and never reuse artifacts whose inputs are purged or revoked. *Acceptance:* FD-11, FD-12 and FD-18 drills.
27. **REQ-E5-27 (SHOULD)** The verify state runs dark reads on ≤ 1% of non-ZDR executions against the staged `to` release, recording aggregate overlap and latency only. *Acceptance:* no raw query is persisted; ZDR tenants are excluded.
28. **REQ-E5-28 (SHOULD)** K2 exposes per migration: state, coverage and parity per tier and region, residue by reason, cost plan vs actual, and the fence deferrals. Per purge: class states and deadline slack. *Acceptance:* the metric-catalogue lint.
29. **REQ-E5-29 (MUST)** v0 implements the same `Migration` record, modes, closure, copy-class registry, PurgeLog and receipts at S = 1. *Acceptance:* the X4 v0 stage passes REQ-E5-01, -04, -13, -18, -20, -23 and -26.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- Managing an index of 100s of billions of pages with Exa Skeleton (LanceDB Reverie talk page, transcript) · first-party talk · exa · E1 · event 2026-11-05 · 2026-11-30T00:23:11Z · https://lancedb.com/reverie/managing-an-index-of-100s-of-billions-of-pages-with-exa-skeleton · read (re-fetch; new quotes on repair, DLQ, 35,000 pods, wall times)
- Towards Backward-Compatible Representation Learning (Shen, Xiong, Xia, Soatto; CVPR 2020) · paper (abstract) · embeddings · E4 · 2020-03-26 (v3 2021-01-06) · 2026-11-30T00:23:05Z · https://arxiv.org/abs/2003.11942 · read
- FastFill: Efficient Compatible Model Update (Jaeckle, Faghri, Farhadi, Tuzel, Pouransari; ICLR 2023) · paper (abstract) · embeddings · E4 · 2023-03-08 · 2026-11-30T00:23:05Z · https://arxiv.org/abs/2303.04766 · read
- Online, Asynchronous Schema Change in F1 (Rae, Rollins, Shute, Sodhi, Vingralek; PVLDB 6(11)) · paper · databases · E4 · 2013 · 2026-11-30T00:23:05Z · https://www.vldb.org/pvldb/vol6/p1045-rae.pdf · read (pp. 1, 4–6)
- Spanner: Schema updates · official docs · databases · E4 · last updated 2026-11-12 · 2026-11-30T00:23:06Z · https://cloud.google.com/spanner/docs/schema-updates · read
- Online migrations at scale (Stripe, Jacqueline Xu) · production write-up · databases · E4 · 2017-02-02 · 2026-11-30T00:23:06Z · https://stripe.com/blog/online-migrations · read
- Elasticsearch: Aliases · official docs · search engines · E4 · living · 2026-11-30T00:23:07Z · https://www.elastic.co/guide/en/elasticsearch/reference/current/aliases.html · read
- Qdrant: Collections (Collection Aliases) · official docs · vector databases · E4 · living · 2026-11-30T00:23:07Z · https://qdrant.tech/documentation/concepts/collections/ · read
- Vespa: Reindexing · official docs · search engines · E4 · living · 2026-11-30T00:23:07Z · https://docs.vespa.ai/en/operations/reindexing.html · read
- Delta Lake: What are deletion vectors? · official docs · table formats · E4 · living (feature since 2.3.0) · 2026-11-30T00:23:08Z · https://docs.delta.io/latest/delta-deletion-vectors.html · read
- Apache Iceberg: Branching and Tagging · official docs · table formats · E4 · living (1.10.x) · 2026-11-30T00:23:08Z · https://iceberg.apache.org/docs/latest/branching/ · read
- GDPR Art. 17 (right to erasure) · regulation text · legal · E4 · 2016 · 2026-11-30T00:23:09Z · https://gdpr-info.eu/art-17-gdpr/ · read (re-fetch of S-247)
- GDPR Art. 19 (notification obligation to recipients) · regulation text · legal · E4 · 2016 · 2026-11-30T00:23:10Z · https://gdpr-info.eu/art-19-gdpr/ · read
- 17 U.S.C. §512 (limitations on liability relating to material online; (d) information location tools; (g) replacement) · statute text · legal · E4 · current · 2026-11-30T00:23:10Z · https://www.law.cornell.edu/uscode/text/17/512 · read
- ParallelChange (Danilo Sato, martinfowler.com bliki) · practitioner guide · software engineering · E6 · 2014-05-13 · 2026-11-30T00:23:10Z · https://martinfowler.com/bliki/ParallelChange.html · read
- ExaSearchBot crawler page · official docs · exa · E2 · last updated 2026-11-13 · 2026-11-30T00:23:10Z · https://crawler.exa.ai/ · read (re-fetch)

### Claims (load-bearing; provisional ids)

- CL-E5-1 · Exa's embedding migrations dual-write a new column, backfill the whole index on up to 4,000 GPUs, validate, switch, then stop writing and retire the old model. Appends continue during backfills, and failed fragments are repaired · E1 · data platform · event 2026-11-05 · VERIFIED · Skeleton transcript (F1)
- CL-E5-2 · Compatible embedding updates without backfilling require trained compatibility (BCT, FastFill), and the ordering of partial backfill matters only with compatible spaces · E4 · embeddings · 2020/2023 · VERIFIED · arXiv (F2)
- CL-E5-3 · F1's online schema change is safe with at most two schema versions in use, delete-only and write-only intermediate states, and at most one reorganisation · E4 · databases · 2013 · VERIFIED · PVLDB (F3)
- CL-E5-4 · Deletion vectors are soft deletes; physical removal needs a purge rewrite plus a vacuum after the retention threshold. Iceberg tags and branches retain snapshots, by default forever · E4 · table formats · living · VERIFIED (F7)
- CL-E5-5 · §512(d) notices identify the reference or link to remove or disable; GDPR Art. 19 requires notifying recipients of erasures unless impossible or disproportionate · E4 · legal · current · VERIFIED (F8)
- CL-E5-6 · A full re-embed costs ≈ $1.55M and ≈ 8.2 days from cut to contract at the design point, including dual-write, soak and a tiered bake · E5 · migrations · 2026-11-30 · PROPOSED · this note D3
- CL-E5-7 · T2's 1024-bit codes are ≈ 55% of T2 index RAM per document, so a T2 encoder switch cannot stage two spaces in place; a rolling per-replica swap fits the N+1 floor · E5 · indexing · 2026-11-30 · PROPOSED · this note §0, D3
- CL-E5-8 · At 10⁶ removals/month each T2 base segment receives ≈ 370 removed documents a week; natural compaction (≈ 16 days) meets a 20-day forced deadline, while forcing every touched segment would rewrite ≈ 33.7 TB/day per copy · E5 · removal · 2026-11-30 · PROPOSED · this note §0, D11
- CL-E5-9 · Repair cost scales with detection latency × affected share: ≈ $3k for a 6 h, 10%-of-layouts defect; ≈ $0.8M for a week-long whole-corpus defect · E5 · data platform · 2026-11-30 · PROPOSED · this note §0, D6

### Glossary

- **Migration controller** — the single fenced control-plane component that drives every `Migration` record through the shared state machine.
- **Cutover mode** — atomic · convergent · bucket-atomic · aggregate-diff, selected by a target's **coupling class**.
- **Expand / backfill / verify / cutover / bake / contract** — the migration states (F1 delete-only/write-only → reorganisation → public, then the reverse).
- **Parity criterion** — before an atomic switch, per tier: served docs lacking the new generation ≤ those lacking the old + δ.
- **Staged gate** — a go/no-go after a tier's backfill (G-T0, G-T1), before the T2 spend.
- **Priority flip** — promoting the new generation's dual-write to the fresh class shortly before cutover.
- **Tiered bake** — dual-maintaining the old space after cutover only where rollback gaps hurt (T0, T1).
- **Revoked** — a registry state for a defective definition, runtime or model whose artifacts are never reused.
- **Materiality** — the subset of a repair's lineage scope whose projections actually change.
- **Affected-set fence** — a downstream migration defers rows that an upstream migration is about to change.
- **View-family lock** — at most one atomic migration per family of compared views.
- **Live root** — anything that can still read an old version: a pin, a feed fragment, a cursor root, the rollback set, a frozen eval cut, a legal hold.
- **Derived suppression / derive-on-sight** — a suppression re-keyed under a new identity policy before the pointer moves, or created at intake on a legacy-key hit.
- **Copy class** — a registered location class that can hold bytes derived from an observation, with mechanism, max residence and verification.
- **Removal closure** — the lineage walk from a removal scope to every artifact in every class, generation and region.
- **D_force** — the forced-compaction deadline (RM2 − pin horizon − GC delay − verification = 20 d).
- **Expedited purge** — a purge with a deadline shorter than RM2 (target ≤ 72 h), using forced compactions and purge substitutes.
- **PurgeLog** — the append-only log of hashed purged keys that every restore applies before serving.
- **Canary purge** — a weekly erasure of a tagged synthetic page that traversed every copy class.
- **Dark read** — an aggregate-only comparison of the staged new release against live results on sampled non-ZDR traffic.

### Contracts

- CT-E5-1 Migration record · E5 controller → E2, G5, E3, K1, K2, K4, J · new · fenced CAS + `op_id`; ≤ 2 live versions; modes; gates; per-region cutover; bake; contract on the oldest live root
- CT-E5-2 Migration events · E5 outbox (CT-E4-6) → same consumers · new · at-least-once, stable event ids
- CT-E5-3 Repair order · E5 → E2 planner, F2/F4, K1, K2 · new · defect predicate, containment, scope, materiality, KE withdrawal basis `extractor_defect`
- CT-E5-4 Removal closure · E5 → purge executors (E1, G5, F-stream, I4, E3), K3 · new · per-class work lists; `related_scopes` suggestions only
- CT-E5-5 Copy-class registry · E5 schema; owner rows register → K3, K2, static check · new · generalises INV-E1-b
- CT-E5-6 Purge plan and receipt · E5 → K3, K2, audit · new · composes CT-E1-5 receipts per class and region
- CT-E5-7 PurgeLog · E5 → every restore and replay path · new · hashed keys; replayed before serving
- CT-E5-8 Derived suppression request · E5 → removal service (CT-071) · new · idempotent on `(scope, basis, request_id)`; CT-B3-07 unchanged
- CT-E5-9 Schema version register · E5 ↔ producers and readers · new · live versions, readers, oldest live root
- **Changed:** CT-E2-1 gains lifecycle state `revoked` and a `coupling_class` field (proposed to E2/X2); CT-G5-04 compaction plans gain a purge-deadline field; I4 maintains a citation index `(doc_key | entity_id) → (job_id, item_id)` for the closure (proposed to I4)

### Invariants

- **INV-E5-a (proposed)** Serving completeness during change: every bindable view is complete under one generation (atomic) or per-row valid generations (convergent); an abort is a forward release.
- **INV-E5-b (proposed)** Two live versions; readers cover every version reachable from a live root.
- **INV-E5-c (proposed)** Migrations never shrink removal coverage; derived suppressions commit before a policy pointer moves.
- **INV-E5-d (proposed)** Removal closure: within RM2 no registered copy class holds bytes derived from a purged input; reuse, carry-forward, rollback, replay or restore never re-materialises them.
- **INV-E5-e (proposed)** Revocation: artifacts under a revoked definition, runtime or model are never bound, reused or published.
- **Refined:** INV-E1-b (generalised from observation bytes to every derived copy class); INV-4 (a schedule against RM2, the restore order, migration rules); INV-12 (rollback after contract is a forward migration).

### Conflicts

- **CF-E5-1** · `39_G5` §6.6's headroom check for an encoder switch covers T0 only (codes 7% of node RAM). T2's codes are ≈ 55% of T2 node RAM, above G5's own 15% in-place threshold. Resolved here by a per-replica rolling swap within B2's N+1 floor (no dual residency, no blue/green). G5/X2 confirm.
- **CF-E5-2** · `39_G5` D12 writes purge substitutes for every retained segment. Retained segments age out within the 7-day pin horizon, so substitutes are needed only for expedited purges (D11). X2 aligns G5's REQ text.
- **CF-E5-3** · `26_E3` D8 prices a migration at ≈ $1.46M (block + backfill-window dual-write). The full lifecycle adds verify, soak and bake: ≈ $1.55M. K4 adopts the lifecycle figure.
- **CF-E5-4** · `25_E2` D5's rollback reuses artifacts selected under any earlier generation, and its lifecycle has no `revoked` state. A defect rollback could re-adopt the defect. E5 adds `revoked` (REQ-E5-13). E2/X2 fold it.
- **CF-E5-5** · `14_B3` D11 maps `legal_takedown` to purge with no hold. §512(g)'s put-back window suggests an optional hold inside RM2 (low stakes; K3).
- **CF-E5-6** · `14_B3` D11 §10 (no per-item disclosure) vs GDPR Art. 19 (notify recipients of erasure). It concerns stored tenant outputs only (q-candidate 2).
- **CF-E5-7** · `36_G2` D2 ("one space per release serves documents, passages, entities and queries") implies the KE entity-vector backend switches with the web release. No F-stream note specifies dual-space entity vectors (F5 absent). X2 checks.

### Open questions

- OQ-E5-1 · Bake window and tiers (q-candidate 1) · operator, K4, K1
- OQ-E5-2 · Art. 19 notification of tenants holding redacted outputs (q-candidate 2) · operator, K3
- OQ-E5-3 · Clear-text escrow for erasure suppressions (q-candidate 3) · operator, K3
- OQ-E5-4 · Correction propagation into tenant outputs after defects (q-candidate 4) · operator, I4
- OQ-E5-5 · KE entity vectors across a space switch · F5, X2
- OQ-E5-6 · Legal-takedown purge hold · K3
- OQ-E5-7 · Per-request canary binding for structural releases · X2, H2, G5
- OQ-E5-8 · Measured dead-fraction growth and natural-compaction intervals per tier · K2, G5

### Risks

- RK-E5-1 · A regression surfaces after the bake, and the forward migration back costs ≈ $0.25M plus a multi-day dense-recall gap · medium · medium · K1 online canaries daily during the bake; the bake length is a parameter · E5, K1
- RK-E5-2 · An unregistered copy class retains removed content past RM2 · medium · high · static check, canary purges, the sink audit · E5, K3, J2
- RK-E5-3 · A detection lag turns a cheap repair into a migration-scale event (≈ $0.8M for a week-long whole-corpus defect) · medium · medium · shadow gates, `VALID_NULL` drift gates, per-source canaries · E5, E2, F6, K2
- RK-E5-4 · Merge-admission pauses push forced compactions to the deadline under RAM pressure · low · medium · reserved headroom for forced compactions; deadline monitor · E5, G5
- RK-E5-5 · An identity-policy change resurrects erased URLs through rediscovery · low · high · derive-before-move, derive-on-sight, the resurrection fixture · E5, C1, K3

### Design inputs (worksheet deltas via REQ-B2-02 / REQ-B2-16)

- `migration_verify_h` = 12; `migration_region_soak_h` = 24; `migration_bake_h` = 72; `migration_bake_tiers` = T0,T1 (E5, PROPOSED; D3, D4)
- `migration_parity_delta` = 1e-4 (E5, PROPOSED; D3)
- `dual_write_share_t0` = 0.444, `dual_write_share_t1` = 0.142, `dual_write_share_t2` = 0.414 (derived; D3)
- `migration_total_usd` (derived) = block + `embed_gpu_h_day` × `gpu_usd_h` × (backfill + verify + soak) ÷ 24 + bake share; ≈ $1.55M at the design point (D3)
- `entity_embed_tokens` = 512 (E5 assumption; D3)
- `retired_gen_retention_days` = 30 (from `36_G2`); `pin_retention_days` = 7 (from `14_B3`)
- `purge_cycle_days` = 3.5; `purge_force_deadline_days` = 20; `purge_gc_delay_h` = 48; `purge_verify_days` = 1; `rm2_days` = 30 (from `14_B3`) (E5, PROPOSED; D11)
- `removal_urls_per_month` = 1e6 (E5 hypothetical, from `24_E1`)
- `content_ttl_max_days` = 28 (E5; D9); `inactive_candidate_ttl_days` = 7 (E5; D9)
- `canary_purge_period_days` = 7 (E5; D12)
- `t2_dead_growth_per_day` = 0.0094 (E5 estimate; K2 measures; D11)
