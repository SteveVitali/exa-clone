# 58_X1b — Walkthrough (b): one entity from a vendor row plus a web page to an entity answer

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X1, walkthrough (b)
**Researched:** 2026-11-30
**Author:** X1b walkthrough worker (Opus 5.5)
**Depends on notes:** `Y2` (HLD v1: §4.1–§4.3, §8), `Y6`, `Y7` §9.3, `Y8` (§4.2, §6.2, §9.3), `Y9` (§4.1–§4.2, §6.4, §9.4), `Y11` §9.3; `11_B1` D13; `12_B4` (QC-03 routing row); the B2 worksheet (`docs/design/capacity/assumptions.csv`); `14_B3` D3, D9, D11; `22_D2`; `23_D3`; `24_E1`; `27_E4`; `29_F1`; `30_F2`; `31_F3`; `32_F4`; `33_F5`; `39_G5`; `40_H1`; `41_H2`; `42_H3`; `43_H4`; `44_H5`; `46_I1`; `53_K2`; `54_K3`; registers (conflicts, open questions, contracts, invariants, risks); ledger §Q (Q-38, Q-39, Q-41).
**Confidence overall:** medium-high. Every hop rests on a note section that was read. The nine new items each cite both sides, and each was checked against the conflicts register, the open-questions register, ledger §Q and the L2 syntheses' X-lists before it was logged. The freshness arithmetic is synthesis arithmetic over PROPOSED targets.

---

## Verdict

1. **The walk completes inside HLD v1's shape (Q-38), and no HD is contradicted (Q-21 check).** A vendor row and a company's own web page become source-keyed claims about two source-scoped mentions. F3 resolves both mentions to one entity, and F4 turns the claims into statements. F5 commits a revision. FC-2 turns the revision into an entity page in the web document table. A web release records `ke_cut`. Answer then reads that page and the source page under one read set `{R, K_R, E_min, M}` and emits a verified, cited answer. The two source families meet at F3. Before F3, neither knows the other exists (`29_F1` D1).
2. **One hop has no owning note: the entity-page renderer** between FC-2 and the document table (**X1b-G-1, blocker**). Its outputs feed `ke_cut`, so they bind every Search and Answer KE join. No note specifies its template, its licence and dispute rules, where its synthetic observation lives, how the page is segmented and embedded, its value tier, the "KE progress rows" G5 computes `ke_cut` from, or its worksheet population.
3. **Answer sees an entity fact only at `K_R`, the `ke_cut` of its release. L7 therefore bounds every Search and Answer KE read, not only entity pages.** As sums of p99 targets, the vendor leg reaches Answer in ≈ 82 min and the web leg (LLM extraction path) in ≈ 98 min. KE-native callers (Resolve, Contents by entity id, Websets, Agent Monitors) see the same fact ≈ 21–37 min after acceptance or fetch. As written, F4's paced re-render after a policy promotion can stop `ke_cut` from advancing for days (**X1b-G-2**).
4. **On Answer `standard` (`auto` retrieval), QC-03's band-0 KE path never starts.** No note maps an attribute phrase ("how many people work at") to a predicate without an LLM (**X1b-G-3**). The answer still works, because the entity page is an ordinary indexed document. The typed path exists only on deep tiers.
5. **Three serving seams do not line up for an entity-backed result:**
   - the representative and the hydrated observation of a collapsed QC-03 result can differ (**X1b-G-4**);
   - the ContextPack has no KE-backed item kind, so licence attribution and F4's citation rules cannot reach Answer citations (**X1b-G-5**);
   - F3's entity-link roles (`subject | mention`) are not the roles H3 and H5 consume (`represents | primary_subject | mentions`) (**X1b-G-6**).
6. **Removal.** Under `14_B3` D11's reach table, a `vendor_withdrawal` (and noindex or policy) reaches entity pages only by re-rendering them. Until a re-rendered page is in an activated release, Answer can still quote a withdrawn vendor value from the entity-page text. That breaks INV-4 (**X1b-G-7**).
7. **Already registered items** that the walk meets are cited, not re-logged (§6.1). They include OQ-180 (sharpened with two facets), CF-087, CF-107, CF-110, CF-114, CF-115, OQ-172 (Q-C), OQ-190, OQ-203, OQ-214, OQ-219, Y6 X-1/X-4/X-12 and Y8 X-2/X-14. Two minor items close the log: a vocabulary drift (X1b-G-8) and incomplete lane measurement (X1b-G-9).

---

## 0. Scope, inputs and method

- **Task.** Ledger row X1(b): "one entity from a vendor row + a web page to an entity answer", walked in time order through the notes' actual contracts (CT ids), events, manifests, data models and decisions. Every gap, contradiction and ambiguity is logged with a severity and a proposed owner.
- **Out of scope.** The crawl leg in depth belongs to walkthrough (a). Websets is (c), corrections and takedowns are (d), and embedding migration is (e). The walk touches (d) once, in the R1 epilogue (licence lapse).
- **Per hop**, the walk records:
  - the component and its owning note;
  - the contract crossed;
  - the identifiers carried;
  - the invariants upheld;
  - the timing and capacity numbers;
  - the most likely failure;
  - the gaps at that hop.
- **Citation rule.** Notes opened directly are cited as `note D#` or `note §#`. Decisions of notes not opened directly are cited through their L2 synthesis (`Y6` §4.2, `Y8` §4.2, `Y9` §4.2), which introduces no new facts.
- **Rulings applied:**
  - Q-38 (HLD v1 frame, including C1: the F-stream entity paths are C0; C5: E3 owns the model plane; C6: CT-071 and INV-4 frozen);
  - Q-39(a) at W1, Q-39(b) at Q1, Q-39(c) at Q4, Q-39(d) at K3 and Q4;
  - Q-41(f) at Q2 and R1;
  - Q-7: language-neutral, with no technology named;
  - Q-37: no local absolute paths.
- **Evidence.** E5 (composition over program notes). No web research and no paid probes.

## 1. The scenario

The fictional company **"Northwind Labs"** (`northwind.example`) continues the worked examples of `29_F1` §5, `30_F2` §7 and `31_F3` §7.

| Input | What it carries | Source in the notes |
|---|---|---|
| **Vendor row** | A firmographics vendor `vendorX`, dataset `ds`. An *incremental* delivery (fictional id D-870) carries record `R`, version 7, with: name; owned domain; a registry id; `headquarters` "1 Main St, Springfield" (`valid_from` 2023-04, `STATED`); `employee_count` 150 (`SOURCE_DATED`); `founded`; `revenue_annual`. Licence: `display_ok + attribution` on every field except `revenue_annual`, which is `derive_facts` only (`display_value = false`) | `29_F1` §5 steps 2 and 6; `30_F2` §7 step 5; `30_F2` §4.4 flags |
| **Web page** | The company's own page U (obs O4, generation 12, class `company_profile`, URL `/about`). It has a site-wide `Organization` markup block (repeat ratio 0.9) and a new "Team" block: "a team of 180 people", "co-founded by Ada Ruiz" | `30_F2` §7 steps 1–4 |
| **Question** | `POST /answer`, model alias `standard`, `compat` profile, primary region: *"How many people work at Northwind Labs, and where is it headquartered?"* | `46_I1` D7 (via `Y9` §4.2) |

**What "entity answer" means here.** An Answer whose factual sentences are supported by ContextPack segments from two documents: the Northwind entity page (view (a), rendered from KE statements at `K_R`) and the company's own page. Its citations are resolved by the server, and its lineage reaches both source observations (INV-5, INV-128). §5 walks the variant `/search` with `category: company`, which returns `entities[0]`.

## 2. Timeline on one page

Times are relative to the vendor's `t_accept`. The lane figures are PROPOSED p99 targets. Their **sums are an upper-bound style, not a composed p99** (synthesis arithmetic, as in `Y6` §6.7).

| t | Event | Lane · target (p99 unless stated) | Source |
|---|---|---|---|
| T+0 | Delivery D-870 accepted; one observation per record version | — | `30_F2` §4.3 |
| ≤ T+15 min | Vendor claims KE-committed (incremental → live lane) | F2 "live L2" ≤ 15 min (`t_accept → t_ke_commit`) | `30_F2` D10 |
| ≤ T+20 min | M2 resolved: keyed mint `org/7Hq…` | L9 automatic ≤ 5 min (p50 ≤ 30 s) | `31_F3` D8 (`Y6` §6.7) |
| ≤ T+21 min | Statements committed (single group, fragile) | L10 ≤ 60 s (p50 ≤ 5 s) | `32_F4` D8 (`Y6` §6.7) |
| ≤ T+21.5 min | **KE-queryable** at `t_safe`: Resolve, Contents by id, Websets, Agent Monitors | L6 ≤ 30 s (p50 ≤ 5 s) | `14_B3` D3; `33_F5` §2.2 |
| ≤ T+82.5 min | Entity page rev 1 in an activated release; `ke_cut ≥ ts(rev 1)`; **visible to Search and Answer** | L7 ≤ 60 min (p50 ≤ 10 min), plus activation (Δ ≈ 60 s) | `14_B3` D3, D9 |
| T+3 h | Page U fetched (scheduled refresh, or a `ke_source_staleness` recrawl) | — | `Y2` W1; `32_F4` D12 (`Y6`) |
| ≤ T+3 h 30 min | Page claims KE-committed (`employee_count` and `founder` take the priority LLM path; `headquarters` takes the CPU path, ≤ 10 min) | L8 ≤ 30 min (priority LLM; p50 ≤ 5 min) | `30_F2` D2 (`Y6` §6.7) |
| ≤ T+3 h 37 min | M1 attaches to `org/7Hq…`; slots rebuilt; rev 2 committed and queryable | L9 ≤ 5 min · L10 ≤ 60 s · L6 ≤ 30 s | as above |
| ≤ T+4 h 38 min | Page rev 2 in an activated release | L7 ≤ 60 min, plus activation | `14_B3` D3 |
| T+5 h | The client asks the question | Answer `standard`: p50 2 s, p99 6 s, TTFT 1.2 s | `46_I1` D7 (`Y9`) |
| T+6 months | The vendor contract lapses (R1 epilogue) | RM1 ≤ 15 min; entity pages: re-render (X1b-G-7) | `14_B3` D3, D11 |

**What the timeline shows** (synthesis reading, no new fact):
- Search and Answer bind `K_R` from their release manifest (`14_B3` D4 via `41_H2` §5.1 step 4). Every KE read inside Search or Answer (`entities[]`, a band-0 statement, the entity page) is therefore gated by L7 plus activation, not only the entity-page text.
- `Y6` §6.7 gives the KE-native chain as L8 → (L9) → L10 → L6 and says "entity pages in Search add L7". The walk sharpens that: **for Search and Answer, every entity fact adds L7**.

## 3. Sequence diagram

```mermaid
sequenceDiagram
  autonumber
  participant VC as "Vendor connector F2"
  participant OBS as "Observation layer E1"
  participant ACQ as "Acquisition C1 to C5"
  participant SUB as "Substrate E2 with D1 and D2"
  participant EXT as "Extraction F2"
  participant KE as "KE commit and query F5"
  participant ER as "Resolution F3"
  participant TR as "Truth F4"
  participant RN as "Entity-page renderer UNOWNED"
  participant REL as "Web release G5"
  participant CL as "Client"
  participant SRV as "Gateway J1 and serving H1 to H4"
  participant HY as "Hydration H5"
  participant ANS as "Answer I1 via LLM gateway I4"
  Note over VC,REL: Vendor leg from T+0
  VC->>OBS: Delivery D-870 accepted - one obs per record version - t_accept
  OBS->>EXT: ObservationCommitted on the vendor version log
  EXT->>KE: AssertionSet - record-subject mention M2 - licensed claims - group commit
  KE->>ER: new subject mention M2
  ER->>KE: keyed mint org 7Hq - EntityMinted - lane L9
  KE->>TR: slots of org 7Hq
  TR->>KE: statements - single group so fragile - lane L10
  KE->>RN: FC-2 EntityRevisionCommitted rev 1 - after L6
  RN->>REL: entity page document with a synthetic obs_id
  REL->>REL: release n records ke_cut and activates - lane L7
  Note over ACQ,REL: Web leg from T+3 h
  ACQ->>OBS: page U fetched as obs O4 - robots per Q-39a
  OBS->>SUB: derived columns keyed by artifact_key
  SUB->>EXT: FC-1 record with doc_key obs_id and generation
  EXT->>KE: AssertionSet - page-subject mention M1 - lane L8
  KE->>ER: new subject mention M1
  ER->>KE: commutative attach of M1 to org 7Hq by owned domain
  KE->>TR: rebuild headquarters and employee_count slots
  TR->>KE: rev 2 - headquarters two groups - employee_count 180 or disputed
  KE->>RN: FC-2 rev 2
  RN->>REL: re-rendered page - a later release covers rev 2
  Note over CL,ANS: Query at T+5 h
  CL->>SRV: POST answer with alias standard
  SRV->>SRV: admit - cache miss - bind R and K_R - classify QC-03
  SRV->>KE: KEQuery at K_R only if the attribute is detected
  SRV->>SRV: web scatter - fuse - deny filter - rerank 50 then 15
  SRV->>HY: hydrate by obs_id
  HY->>KE: entities join at K_R with licence flags
  HY->>ANS: ContextPack with entity-page and page-U segments
  ANS->>ANS: synthesize with pack cite ids - verify tiers 0 to 2
  ANS-->>CL: answer and citations - read-set token - billed at citations
```

---

## 4. The walk, hop by hop

Hop ids: **V** is the vendor leg, **W** the web leg, **K** KE construction, **P** publication into the web index, **Q** the query, and **R** the epilogue.

### V1 — The vendor connector normalises the drop into a Delivery (T+0)

- **Component · owner:** the vendor connector and the Delivery contract (`30_F2` D8, §4.3). Dataset terms compile into the same `license_class` machinery through K3's dataset-terms registry (CT-370, `54_K3` CT-K3-10).
- **Contracts crossed:** CT-177 Delivery manifest + acceptance (CT-F2-4) · CT-178 licence policy (CT-F2-5).
- **Identifiers:**
  - `delivery_id`, `source_id`, `dataset_id`;
  - `connector` (one of `file_drop`, `table_share`, `api_cursor`, `stream`, `marketplace_revision`);
  - `kind = incremental`;
  - `position {from, to}`: a position, never a time;
  - `partitions[] {partition_key, declared_complete, row_count, checksum}`;
  - `schema_ref@v`, `license_ref@v`;
  - per record: `record_key = R`, `record_version = 7`, `row_hash`.
- **Invariants:**
  - INV-1: a finalised delivery is immutable;
  - INV-13: records are ordered by `record_version`, and by arrival only when the source declares no version;
  - INV-78: an upsert-only delivery never retracts, and absence retracts only under a complete-partition manifest that passes the shrink guard (σ = 5%);
  - INV-187: dataset terms and licence classes compose most-restrictively.
- **Numbers:**
  - 2×10⁸ vendor rows/day ≈ 2,315 rows/s at the design point, over ≈ 10³ datasets (`vendor_rows_per_day`; `Y6` §6.1–§6.2);
  - `claims_per_vendor_row` 5 (worksheet);
  - onboarding of 10⁹ rows takes ≈ 3 days on the bulk lane;
  - diff-first re-delivery: a 10⁹-row snapshot at 5% change maps 5×10⁷ rows, ≈ 17 min on 50 cores (`30_F2` D10).
- **Most likely failure:** the vendor silently re-partitions, so the old partitions look empty. The shrink guard (per partition and per dataset) holds the delivery as `pending_confirmation`: upserts apply, absences do not, and the source owner is alerted (`30_F2` D8; `Y6` drill #7). An incremental delivery cannot retract by absence at all.
- **Gaps:** none new.

### V2 — Acceptance commits the delivery to the observation layer (T+0 to ≈ T+1 s)

- **Component · owner:** acceptance, steps 1–5 of `30_F2` §4.3 (stage, verify counts and checksums, validate the schema, hash rows, commit once). It runs on the observation layer (`24_E1`; P-OBS, `14_B3` D7 via `Y2` W3). **Who owns the acceptance primitive is open (OQ-180).**
- **Contracts crossed:** CT-074 `ObservationCommitted` (CT-B3-10) · CT-131 table commit operation (CT-E1-3).
- **Identifiers:**
  - `obs_id`, minted at acceptance;
  - dedup key `(vendor, dataset, delivery, record_key, record_version)` (`14_B3` identity table; `24_E1`);
  - `source_class = vendor`, payload kind `vendor_record`;
  - clocks `t_deliver` and `t_accept` (INV-7);
  - `acquisition_basis = vendor:<contract>` (`54_K3`).
- **Invariants:** INV-1 · INV-16 (a redelivery dedupes on the dedup key) · INV-7.
- **Numbers:**
  - one fenced committer per table shard, committing about once a second;
  - ≈ 9.1×10⁴ rows per commit is the aggregate across 64 shard committers, ≈ 1,418 per shard commit (`24_E1` D3; CF-086);
  - vendor raw payloads ≈ 36 TB on standard object storage (`24_E1` storage table).
- **Most likely failure:** the committer dies after the payload PUT and before the ack. The work redelivers and the dedup key drops the duplicate. A pack that was uploaded but not committed is an orphan, collected after a grace period (`24_E1` failure table). A delivery that fails its checksum or schema is stored as `rejected(reason)` with its bytes kept, and it never produces claims (`30_F2` §4.3).
- **Gaps (registered; OQ-180, sharpened here):**
  - (i) `30_F2` D8 makes acceptance "one short transaction" over the delivery, its observations and the outbox entry. `24_E1` D3 commits per table shard: one fenced committer group-commits about every second, under a catalog CAS per table. `24_E1` D3 also rejects an option because it would need "cross-table atomicity that the formats do not provide". Whether a delivery whose observations land on several shards is accepted atomically is undefined.
  - (ii) The dedup key contains `delivery`, so an *unchanged* record re-delivered in a later snapshot becomes a new observation row. `30_F2` D10 instead treats unchanged rows as one sampled "delivery witness". That moves `obs_rows_per_day`.

### V3 — The vendor observation is mapped to a record-subject mention and claims (≤ T+15 min)

- **Component · owner:** F2's vendor branch, stages V1–V3 (`30_F2` §5): diff-first `row_hash`, the source mapping, the record-subject mention, claims stamped with `license_class`, and the lane choice. Transport is E4's edge "obs (vendor, live-feed shards) → KE": a version log, class V, ordered by source sequence (`27_E4` edge register).
- **Contracts crossed:** CT-173 source mapping (format F1, author F2) · CT-168 mention · CT-167 claims + evidence · CT-178 licence.
- **Identifiers:**
  - `mention_key M2 = H(vendorX/ds/R, record_subject, sigver)`, with blocking keys `identifier(scheme = vendor:<id>)`, the registry id and the domain (`30_F2` D7; `29_F1` §3.1);
  - `claim_id = H128(subject mention_key, predicate@v, value_kind, value_key, …, source_key, extractor digest)`, source-keyed (CF-097's proposed direction);
  - `method = vendor_mapping`, `extractor = vendorX@v2`;
  - `valid` with `valid_basis`: `STATED` for headquarters, `SOURCE_DATED` for `employee_count`;
  - `license_class`, 2 bytes, with flags `{derive_facts, display_value, display_verbatim, attribution_required, public_ok, tenant_only, expires_at}` (`30_F2` §4.4).
- **Invariants:**
  - INV-70: no entity id in a claim or a mention;
  - INV-74: valid time never comes from an observation clock, and `valid_basis` is always set;
  - INV-79: every vendor claim carries a `license_class`;
  - INV-2.
- **Numbers:**
  - an incremental delivery takes the **live lane**: p99 ≤ 15 min from `t_accept` to `t_ke_commit`;
  - onboarding and full re-deliveries take the bulk lane: a base build plus promotion (INV-3);
  - burst: 3× for ten minutes ≈ 1.6×10⁸ claims of backlog, drained in ≈ 40 min at 1.5× headroom (`30_F2` D10).
- **Most likely failure:** a mapping stamps `valid_from = t_fetch`. *Recover:* quarantine `mapping@v`, withdraw its claims by lineage, and re-map as a backfill (`Y6` drill #1; INV-74). Or a "parent company" column is mapped as identity, and the batch diff's merge-count gate rejects the base (drill #13).
- **Gaps:** CF-101 (registered: CT-167 lacks the `license_class` column and the host-template key form).

### V4 — Group commit into the KE (≤ 100 ms batching)

- **Component · owner:** F2 group commit (`30_F2` D6 via `Y6` §4.2) through F5's commit service (`33_F5` §2.2; `14_B3` D8 via `Y2` E3).
- **Contracts crossed:** CT-174 `AssertionSet` (CT-F2-1) · CT-067 KE commit timestamp, refined by CT-205 (watermark table) and CT-206 (promotion records).
- **Identifiers:** `artifact_key = H(definition digest, ordered input ids)` · source bucket · `ts_c`.
- **Invariants:** INV-16 (idempotent on `artifact_key`) · INV-11 (one `ts_c` per assertion set) · INV-13 · INV-77 (a partial set never retracts).
- **Numbers:**
  - group commit per source bucket at ≤ 100 ms or ≤ 5,000 sets;
  - ≈ 5×10⁴ sets/s over ≈ 2,000 buckets gives ≈ 2×10⁴ timestamps/s, ≈ 10% of a ≈ 2×10⁵ ts/s oracle (`Y6` §6.2).
- **Most likely failure:** a commit backlog. Accepted deliveries are durable, so lag is a queue, never loss (`30_F2` D10, backpressure).
- **Gaps:** none new.

### W1 — Page U is fetched (T+3 h; the crawl leg is compressed here)

- **Component · owner:** C1 frontier, C2 refresh portfolio, C3 politeness, C4 fetch, and C5 render when needed (`Y2` W1–W3).
- **Contracts crossed:** CT-079 `GetReady` (CT-C1-03) · CT-333 `RobotsVerdict` (CT-C3-02) · CT-090 fetch permit (CT-C4-01) · CT-092 `FetchOutcome` (CT-C4-03) · CT-074.
- **Identifiers:** `url_key U` · generation `g = 12` · fetch profile · `obs_id O4` · `t_fetch` · `acquisition_basis = own_crawl`.
- **Invariants:**
  - INV-12: the egress gateway rejects a stale generation (`Y2` W2);
  - INV-1;
  - INV-187 under **Q-39(a)**: use the own-token group if present, otherwise `*`, plus any stricter restriction from the first major-engine group; never more permissive than `*`.
- **Numbers:**
  - refresh portfolio: T0 daily, T1 weekly, T2 45 days, plus 2.5×10⁹ discovery fetches/day;
  - robots cached ≤ 24 h;
  - ≈ 1.1×10⁵ fetch attempts/s, with renders on 12% of fetches (`Y2` §4.1, W1);
  - F4 can also request this fetch: `ke_source_staleness` RecrawlRequests (CT-086), ≤ 10⁷/day (`32_F4` D12 via `Y6`).
- **Most likely failure:** a robots.txt 5xx is a complete disallow for crawling (`14_B3` D11), so the refresh is skipped and the KE keeps the vendor-only state. A 429 triggers C4's gateway reflex, which C3 reconciles within one 10 s window (CF-181, resolved).
- **Gaps:** none new. Walkthrough (a) owns this leg.

### W2 — Derived columns, then FC-1 to the KE (T+3 h, plus minutes)

- **Component · owner:** E2's derived-column dataflow over D1 (block IR, template clusters), D2 (`DocEvidence`, `DocMetadata`, `MentionSet`), H5 `passages` and G2 embeddings. E4 transports FC-1 (`Y2` W4, E1; `14_B3` D9).
- **Contracts crossed:**
  - CT-109 `ContentDocument`, CT-114 template profiles;
  - CT-115/116/117 (D2; the `MentionSet` carries CT-113 `SpanLocator`s and alias-dictionary candidates from CT-119 = CT-186);
  - **CT-068 FC-1** (CT-B3-04) over CT-150 keyed feed log.
- **Identifiers:**
  - `doc_key`, `content_key`, artifact keys per column;
  - FC-1 record `{doc_key, obs_id, gen, artifact keys, op}`;
  - feed position `(partition, seq)`, effect key `(doc_key, doc_gen)` (`27_E4`).
- **Invariants:** INV-2 · INV-24 (no model work on byte-identical or relevant-block-unchanged content) · INV-13 (per-document generation order) · INV-4 (in-band `withdraw`).
- **Numbers:**
  - FC-1 carries every processed document before corpus selection: 7.64×10⁹/day = 88,459/s;
  - 3.79×10⁹/day of those are new or changed;
  - retention 7 days, then `RESYNC_REQUIRED` (`14_B3` D9; `Y6` §6.2);
  - B2 allocates 200 s of a 300 s p50 to L1 derivations (`Y2` §4.3).
- **Most likely failure:** the F2 consumer falls behind past retention. *Recover:* `RESYNC_REQUIRED`, rebuilding from a snapshot that already excludes removals (`Y6` drill #8; INV-4, INV-16).
- **Gaps (registered):**
  - CF-087: FC-1 is sized at every success, while E2 emits ≤ 70,602 upserts/s plus an optional `reobserve` op;
  - Y6 X-12: on a later *unchanged* recrawl of U, F4's `held_through` sidecar for "180" is refreshed only if FC-1 carries re-observations. The vendor leg re-witnesses without that dependency (`30_F2` D10).

### W3 — F2 extracts the page's claims (lane L8)

- **Component · owner:** the F2 cascade (`30_F2` §5, steps 0–7; §7, steps 1–4).
- **Contracts crossed:**
  - CT-176 wrapper profile, CT-175 task-template registry, CT-179 extraction work item + budget ledger;
  - CT-016 model gateway (write pool; E3 owns the plane, Q-38 C5);
  - CT-174, CT-168, CT-167.
- **Identifiers:**
  - work item `item_key = H(doc_key, generation, template@v)`, `reservation_id`, `owner = ke_construction/<class>`;
  - page-subject mention `M1 = H(U, page_subject/organization, sigver)`, with **no surface form**;
  - evidence `(claim_id, obs_id, locator, quote_hash, t_witness = t_fetch, …, calibrator@v)`;
  - a host-template `source_key` for the `Organization` markup block.
- **Invariants:**
  - INV-24;
  - INV-76: a value comes from a quoted span and is derivable from it;
  - INV-80: template-repeated markup contributes one claim per host;
  - INV-77: O1's older `employee_count = 120` claim is retracted only because this set covers the team region;
  - INV-6: GPU time is charged to an owner.
- **Numbers:**
  - model-extracted documents are capped at 7.64×10⁸/day = 8,846/s (G1 B8, ≤ 1.5B parameters);
  - focus windows are ≤ 1,024 tokens (mean 768); here 2 blocks, 610 tokens;
  - the router takes < 0.5 ms per record;
  - ≈ 173 extraction GPUs with focus windows;
  - L8: CPU extractors p99 ≤ 10 min (`headquarters`, `founded` via markup or wrapper); priority LLM p50 ≤ 5 min, p99 ≤ 30 min (`employee_count`, `founder`) (`Y6` §6.2, §6.7).
- **Most likely failure:** the model emits a few-shot value (`revenue_annual: "$40M"`) whose quote is not in the input. The verifier drops it as `ungrounded`. Above 2% per template, F2 re-pins the template and rotates its examples (`30_F2` §7 step 3; `Y6` drill #4).
- **Gaps:** none new.

### K1 — F3 resolves both mentions to one entity (lane L9)

- **Component · owner:** the F3 pipeline (`31_F3` §5; §7 step 1).
- **Contracts crossed:**
  - in: CT-174 commits;
  - out: CT-183 identity tables (membership, decision, strong-key index) and CT-184 identity events on the KE change feed CT-073 (`EntityMinted`);
  - CT-190 work items, under CT-181 `policy@v` and CT-182 identifier semantics.
- **Identifiers:**
  - work item `H(mention_key, identity digest, policy@v)`;
  - a deterministic `decision_id`;
  - keyed mint: base62 of 66 bits of `H(namespace, sorted anchor mention keys, epoch)` (CF-104) → `org/7Hq…`;
  - the public id is `{entityHost}/<ns>/<opaque>` (`29_F1` D6). Whether the namespace is frozen at minting is CF-099.
- **Walk.**
  - M2 (vendor) arrives first. Stage 0 finds no existing hard link, so M2 mints through the strong-key-index CAS and an id-registry put-if-absent.
  - M1 (page) arrives about 3 h later. Its owned domain (inside its validity) and its legal-name key score into the organization attach band at stage 1: measured precision 0.9, above τ_org ≈ 0.83. That is a commutative attach (`31_F3` §7 step 1).
- **Invariants:**
  - INV-81 (the merge rule);
  - INV-82;
  - INV-84 (read paths never mint);
  - INV-9;
  - INV-70;
  - INV-15 (unresolved is never "different").
- **Numbers:** L9 automatic p50 ≤ 30 s, p99 ≤ 5 min; verifier band p99 ≤ 30 min · ≈ 1.0×10⁴ new mentions/s · ≤ 50 candidates per mention · `B_max` 1,000 online (`Y6` §4.2, §6.3).
- **Most likely failure:** a weaker page (a press release, M4) mints a duplicate. A later hard link merges it in one KE transaction (2PC at one `ts_c`) as a one-hop redirect, loser → survivor (`31_F3` §7 step 3; INV-86). A false merge through an aggregator bridge is refused (`Y6` drill #9).
- **Gaps (registered):** CF-103 (attribution = claim ⋈ membership ⋈ redirect*) · CF-104 · CF-109 · Y6 X-4 / OQ-190 (redirect closure in every F5 plan).

### K2 — F4 builds the statements (lane L10)

- **Component · owner:** F4 (`32_F4` D1–D8 via `Y6` §4.2; the method mirrors `32_F4` §7).
- **Contracts crossed:** CT-195 statement build API · CT-193 structural copy groups · CT-192 source trust · CT-191 truth policy · CT-170 statements · CT-196 explanation · CT-197 freshness sidecar.
- **Identifiers:**
  - the slot `(entity, predicate@v, separator)` and `statement_key`;
  - `policy@v`, `trust@v`, `groups@g`, `dep@v`, `calibrator@v`;
  - `support_sources` (≤ 8, plus an overflow flag).
- **Walk.**
  - **`headquarters`.** The vendor group and the page group agree, so the statement is `accepted`, `preferred`, and no longer fragile (two groups; `29_F1` §5 step 3).
  - **`employee_count`** (`single_at_valid_time`, `temporal_state`). The vendor says 150 (`SOURCE_DATED`); page U says 180 (`valid_basis UNKNOWN`, witness O4).
    - A credible later value **from an established group** closes the old interval with an `INFERRED_TRANSITION` bound (F4 D5).
    - "Established" needs ≥ 50 contestable accurate claims as well as age (F4 D11), and the `first_party` class is not yet mapped (**OQ-203**).
    - If the company's own site counts for its own predicates, 180 is accepted from ≤ `t_witness(O4)`.
    - Otherwise the breadth cap holds 180. Both values may stay above 0.25, which makes the slot `disputed` (F4 D6). **CF-107** then decides what `compat` renders.
  - **`revenue_annual`.** Only the vendor supports it, and its licence forbids display, so it cannot be `accepted` publicly (INV-92). **OQ-172 (Q-C)** decides whether it may corroborate anything.
- **Invariants:**
  - INV-88: copies are one witness;
  - INV-89: truth is a pure function, and a no-op writes nothing;
  - INV-92;
  - INV-93;
  - INV-95: hysteresis, ≤ 3 flips per day;
  - INV-73: the three confidences stay distinct;
  - INV-91.
- **Numbers:**
  - `τ_p = r/(1+r)` with r = 4 (τ = 0.8; r = 9 for person predicates); margin ≥ 0.15; hysteresis 0.05;
  - L10 p50 ≤ 5 s, p99 ≤ 60 s;
  - ≈ 7×10⁴ slot evaluations/s mean (`Y6` §6.4, §6.7).
- **Most likely failure:** the vendor keeps re-witnessing 150 (an unchanged-row delivery witness) after the site says 180. Lag-adjusted witness times explain the vendor's witnesses (drill #16; INV-91). The sidecar's `held_through` absorbs re-witnesses without writing statement versions (CF-108).
- **Gaps (registered):** OQ-203 · CF-107 (Q-E) · OQ-172 (Q-C) · CF-108 · CF-110.

### K3 — Commit, revision and KE visibility (lane L6)

- **Component · owner:** F5's commit service, entity partition servers and watermark table (`33_F5` §2.2; D3–D5 via `Y6`).
- **Contracts crossed:** CT-067 (refined by CT-205, CT-206) · CT-171 entity revision · CT-172 KE projection spec · CT-073 KE change feed.
- **Identifiers:**
  - `ts_c`;
  - the revision `(entity_id, rev, ke_commit_ts, status, changed_fields, renders[(view, view_version, render_version, digest)], inputs_cut)` (`29_F1` §3.6);
  - a watermark `w` per partition-replica, a regional `t_safe`, and `K = (ts, D)`.
- **Invariants:** INV-11 · INV-3 · INV-98 (read at t over `[K_floor, w]`) · INV-13 · INV-75.
- **Numbers:**
  - L6 p50 ≤ 5 s. The p50 path is budgeted at ≈ 1.9 s: group commit ≤ 100 ms → log replication ≈ 50 ms → apply batch ≤ 1 s → heartbeat ≤ 200 ms → router refresh ≤ 500 ms (`33_F5` §2.2). L6 p99 ≤ 30 s.
  - Revisions ≈ 3×10⁷/day ≈ 347/s.
  - Company partitions sit on ≤ 2 nodes (F5 D3; CF-112).
  - **Q-39(d):** `product` entities leave the design-point hot set, leaving ≈ 7.7 TB per replica. As the worksheet stands it is 13.1 TB, 94.6% full. F3's replicated blocking index and profiles add ≈ 0.48 TB per replica (Y6 X-1). Company, the type in this walk, stays in the hot set.
- **State at this point.** Resolve, Contents by entity id (`K_now`), Websets and Agent Monitors see Northwind. Search and Answer do not, because they read at `K_R`.
- **Most likely failure:** one partition's replicas stop applying the log, and its watermark flattens. *Recover:* route to the freshest replica; exact plans wait briefly, then return `backend_lag`; never a mixed read (`Y6` drill #21).
- **Gaps (registered):** CF-114 (`K = (ts, D)`) · CF-115 (`K_floor`) · CF-116 · Y6 X-6 (the HLD's KE-box wording).

### P1 — FC-2 → entity-page renderer → document table (first part of L7)

- **Component · owner:**
  - producer: F5, which emits FC-2 from the revision transaction's outbox in per-entity `rev` order (`33_F5` D13);
  - consumer: "the web stack's entity-page renderer, which feeds the document table" (`14_B3` D9). **No note specifies this renderer (X1b-G-1).**
- **Contracts crossed:** CT-069 FC-2 `EntityRevisionCommitted{entity_id, type, schema_version, rev, ke_commit_ts, status, changed_fields, render_inputs_ref}`, carried on CT-150 with effect key `(entity_id, rev, render_version)` and a head CAS on `rev` (`27_E4`).
- **Identifiers:** a synthetic `obs_id = (entity_id, rev, render_version)` with source class `ke` (`14_B3` D9) · the entity page's `doc_key`.
- **Invariants:**
  - INV-13: a late, lower `rev` is stored but never visible;
  - INV-9;
  - INV-18: schema views are validated, with a golden-render diff;
  - INV-79: only displayable values are rendered;
  - INV-4.
- **Numbers:**
  - L7 p50 ≤ 10 min, p99 ≤ 60 min (`14_B3` D3);
  - FC-2 amplification after a re-evaluation: ρ = 0.1% ≈ 3.3 days and ρ = 0.5% ≈ 17 days of revision flow (`32_F4` D9).
- **Most likely failure:** the renderer stalls and `K_R` ages. At `now − K_R > 45 min` an alarm fires. `K_floor` extends, and beyond the delta budget KE joins fail loud (`Y6` drill #23; INV-8, INV-11). CF-192 (proposed) handles the same fail-loud rule when the home region is lost.
- **Gaps:** **X1b-G-1** (no owner) · **X1b-G-2** (paced backfill vs the `ke_cut` definition) · **X1b-G-7** (removal does not reach rendered text) · RK-127 (registered churn risk).

### P2 — Read-side identity artefacts at `K_n`

- **Component · owner:**
  - F3 D12: entity-link rows (CT-187) and the alias dictionary (CT-186 = CT-119);
  - F5 D13: the FC-4 feed for view (d) (CT-207), which goes to G5.
- **Identifiers:**
  - CT-187 rows `(doc_key, entity_id, role, confidence, ke_cut)`;
  - the dictionary `{dict_version, ke_cut, aliases[{alias_norm, entity_ids, prior, ambiguity}]}`;
  - CT-207 `{entity_id, type, rev, ke_commit_ts, profile_text_ref, vector_artifact_key@encoder_gen, external_url, capability fields, status}`.
- **Walk.** Page U gets role `subject`, because it carries the page-subject mention's effective entity (`31_F3` D12). H3 and H5 consume `represents`, `primary_subject` and `mentions` instead (**X1b-G-6**).
- **Numbers:**
  - the dictionary is published daily and after large merges or splits, with a hot tier of ≤ 10⁷ aliases per worker;
  - ≈ 6×10⁹ `represents` links at 12 B each ≈ 72 GB (`42_H3` §1.5).
- **Most likely failure:** a wrong `represents` link merges two distinct results (RK-153). The mitigation is link lineage plus K1's entity slice (`42_H3` D5).
- **Gaps:**
  - **X1b-G-6**;
  - OQ-197 (registered: is the entity-link view optional or required?);
  - **OQ-219** (registered: the alias snapshot vs `K_R`). The walk adds the cadence gap: a daily dictionary against a Δ ≈ 60 s release means a freshly minted entity can be invisible to H1's S2 detectors for up to a day (Q3);
  - OQ-214 (registered: the manifest records `D` with `ke_cut`);
  - OQ-323 (registered: the entity card in the embedding space).

### P3 — A web release records `ke_cut` and activates (Δ ≈ 60 s)

- **Component · owner:** the G5 release coordinator, publication steps P1–P7 (`39_G5` §5; `Y2` W6).
- **Contracts crossed:** CT-066 manifest + registry, recording `ke_cut K_n`, `selection{…}`, `stats@gen` and builder digests (REQ-G5-25) · CT-075 activation report · CT-071 deny set at `E_b`.
- **Identifiers:** release `n`, `V_n`, `ke_cut K_n`, `E_b`, `op_id`, fencing epoch, segment ids.
- **Invariants:**
  - INV-3;
  - INV-11 (per-document agreement);
  - INV-12 (fenced, forward-only CAS);
  - INV-17 (tier exclusivity; but no rule assigns entity pages to a tier, X1b-G-1).
- **Numbers:** Δ ≈ 60 s · 55 build tasks (T0 14, T1 13 and T2 28 shards) · `ke_cut` from "KE progress rows", which appear only in `39_G5` §5's diagram.
- **Most likely failure:** a replica has not activated `R`. The binding rule binds a replica set that holds `R` (CF-178, a text clarification).
- **Gaps:** X1b-G-1 (the KE progress rows) · X1b-G-2.

### Q1 — Client → gateway (T+5 h)

- **Component · owner:** the J1 gateway (`Y2` R1; `41_H2` §5.1 step 1).
- **Contracts crossed:** CT-031 `POST /answer` (+ SSE) · CT-052 keys · CT-287 `AdmissionContext` · CT-042 request id · CT-044 admission · CT-053 compliance and region profile · CT-058 response profile.
- **Identifiers:** request id and ingress timestamp (which start the deadline clock) · team and key ids · region.
- **Invariants:** INV-10 (region confinement) · INV-6.
- **Numbers:**
  - Answer: 160 requests/s mean, 400 peak; `standard` is 70% of the alias mix (`Y9` §6.4);
  - queue ≤ 1,000 ms for interactive requests, and never more than 25% of the deadline (`41_H2` §5.1).
- **Most likely failure:** the tenant bucket is exhausted, so the request queues and then gets a 429. If the data-plane key has leaked, **Q-39(b)** applies: the key enters `exposed`, spend is clamped to min(plan floor, $5/day) at once, and the key is revoked at 1 h.
- **Gaps:** none new.

### Q2 — Admit, cache, bind one read set

- **Component · owner:** H2 (`41_H2` §5.1 steps 2–4; D3, D9, D10). The walk follows Y8 X-2's redrawn order: S0 normalise → cache → bind → classify.
- **Contracts crossed:** CT-226 `admit()` · CT-065 read-set token · CT-221 `ExecContext`.
- **Identifiers:** the read set `{region, R, K_R, C, E_min, M}`. `K_R` is `R`'s manifest `ke_cut`, carrying `D` under CF-114.
- **Invariants:**
  - INV-11;
  - INV-4: a cache hit is filtered against the current deny set, and a suppressed member turns it into a miss;
  - INV-8.
- **Numbers:** admit + bind p50 10 ms, soft cap 50 ms (`auto`).
- **Most likely failure:** a cache hit with a newly suppressed member becomes a miss (`41_H2` D9).
- **Ruling:** **Q-41(f).** Removal across regions and the region-loss posture are working defaults, recorded as ADRs at X2 (CF-191; Y11 X-1).
- **Gaps:** none new.

### Q3 — H1 classifies: QC-03 with an entity facet

- **Component · owner:** the H1 cascade (`12_B4` D2 via `Y2` §8; `40_H1` S0–S3).
- **Contracts crossed:** CT-061 `QueryClassification` · CT-062 routing policy · CT-218 `RouterRelease` (`gazetteer_version` = the KE place/alias snapshot id).
- **Identifiers:** class QC-03 (factual lookup) · facets {entity type `company`; the mention span "Northwind Labs" → alias candidate `org/7Hq…`} · `router_release_id`.
- **Invariants:** INV-20 · INV-21 (a class adds generators and never subtracts) · REQ-B4-05 (no extra model call on `auto`).
- **Numbers:** classify + route p50 5 ms, soft cap 20 ms; routing ≤ 1 ms of CPU (`41_H2` §5.4; `Y8` §6.2).
- **Most likely failure:** the alias snapshot predates Northwind's mint, so there is no entity facet and the plan runs the baseline. The entity page is still reachable through the lexical and dense generators (OQ-219).
- **Gaps:** **X1b-G-3.** On `auto`, nothing maps "how many people work at" to `employee_count@v`.

### Q4 — H2 executes: the web scatter in parallel with the KE branch at `K_R`

- **Component · owner:** the H2 executor (`41_H2` §5.2–§5.4); the F5 KE router; the G1, G3 and G4 shard services.
- **Contracts crossed:** CT-222 shard query RPC · CT-201 KQ · CT-202 `KEQuery` (`bind = at(K_R)`) · CT-227 `CandidateList`.
- **Identifiers:** `ExecContext` (remaining deadline, criticality, read set, cancel, trace) · the `KEQuery` response `{K_read = (ts, D), rows[{entity_id, truth ∈ yes | unknown, fields, citations?}], exhaustive, coverage}` (`33_F5` §3.1).
- **Invariants:**
  - INV-11;
  - INV-15 and INV-100: a fact whose supports are suppressed reads unknown, never no. Under CF-110 that is any suppressed support of a fragile statement;
  - INV-25;
  - INV-96.
- **Numbers:**
  - the scatter is ≈ 47 shard RPCs: p50 150 ms, soft cap 700 ms, hedged at p95;
  - KP-1 (5/25 ms) and KP-2 (20/80 ms) run in parallel with the scatter;
  - the KE fleet runs at 3,000 mean and 7,500 peak queries/s;
  - on `lite` no KE RPC is issued; only the alias snapshot is used (`33_F5` §2.3);
  - **Q-39(c):** if U is served from T2, the dense generator holds index recall ≥ 0.90 under K1's per-slice release gates.
- **Most likely failure:** a slow KE adds the `ke_partial` reason. A shard that misses its sub-deadline is fused out with `shard_timeout` (`PARTIAL_RESULTS`, CT-224).
- **Gaps:** X1b-G-3 (the branch is issued only if the attribute is detected) · OQ-190 (registered; matters if Northwind had been merged).

### Q5 — H3 fuses, collapses and filters

- **Component · owner:** H3 `Fuse` (`42_H3` D5 and its QC-03 row).
- **Contracts crossed:** CT-228 `FusionPolicy` · CT-229 `FusedCandidateList` · CT-071 deny set.
- **Identifiers:** `result_key`, `rep_doc_key`, `obs_id` (the observation `R` indexed), `band`, `entity_id`, collapse key.
- **Walk.**
  - QC-03 runs passage lexical 200 + passage dense 200 + the KE item, fused by weighted RRF with k = 60, into a window of 50 + 5. **Band 0 is the KE item.** The site cap is on.
  - If U's `subject` link counted as `represents` (X1b-G-6), U and the entity page would collapse into one result key.
  - On QC-03, "the web document wins" the representative slot (`42_H3` D5), while `44_H5` D14 hydrates band 0 to the entity page (**X1b-G-4**).
- **Invariants:** INV-116 (one result per key or represented entity) · INV-4 (deny filtering before any top-k cut) · INV-20.
- **Numbers:** fuse + filters + deny p50 5 ms, soft cap 50 ms; fusion arithmetic ≈ 0.1–0.3 ms (`Y8` §6.2).
- **Most likely failure:** a newly suppressed member is dropped before the cut. An empty band 0 is simply absent; `RESTRICTIONS_RELAXED` applies only to band 1.
- **Gaps:** X1b-G-4 · X1b-G-6 · CF-128, CF-129 (registered: the order of collapse and filters).

### Q6 — H4 reranks within bands

- **Component · owner:** H4 (`43_H4`).
- **Contracts crossed:** CT-232 `RerankPolicy` · CT-233 `RankedList` · CT-234 pair profile · CT-016 read pool · content store by `obs_id`.
- **Identifiers:** `RankedList` result keys · window ids.
- **Invariants:** INV-H4-a (a stage only reorders or removes) · INV-25 (every item is scored, in band 0, or a declared fallback).
- **Numbers:**
  - content reads ×50: p50 60 ms, cap 300 ms;
  - light rerank of 50: p50 40 ms, cap 200 ms;
  - heavy rerank of 15: p50 120 ms, cap 400 ms;
  - QC-03 passes the soft instruction "prefer primary or official sources" and a host-trust bonus ≤ 1 (`43_H4` QC-03 row; `41_H2` §5.4).
- **Most likely failure:** the heavy stage hits its cap and the light order is kept, with `rerank_fallback:light`.
- **Gaps:** CF-136 (registered: Answer's H4 stage set per alias).

### Q7 — H5 hydrates, attaches entities and builds the ContextPack

- **Component · owner:** H5 (`44_H5` D14; CT-240 `Hydrate`; CT-242 `ContextPack`).
- **Identifiers:**
  - provenance `{obs_id, content_key, renderer_version, seg_def_digest, highlights[spans]}`;
  - `pack_id = H(read_set, policy@v, budget, tokenizer_id, query_norm, ordered[(result_key, obs_id)], M)`;
  - `cite_id`;
  - `entities[]` entries `{id, type, version, properties}` (CT-039).
- **Walk.**
  - **U.** Hydrate O4, the observation `R` indexed. Re-check the deny set. Take the highlight "a team of 180 people". Attach `entities[]` from `R`'s entity-link view, with properties read from F5 at `K_R`, licence flags (CT-178) applied, and disputes handled per CF-107.
  - **The band-0 KE item.** Hydrate to the entity page, with "the claim's statement as its first highlight and its support sources in provenance" (`44_H5` D14).
  - **The pack.** 6k tokens for `standard`.
- **Invariants:** INV-11 (per-result agreement) · INV-5 · INV-128 (citations ⊆ pack ⊆ hydrated results) · INV-79 · INV-4.
- **Numbers:**
  - hydrate + highlights: p50 allocation 100 ms (estimated 15–35 ms), soft cap 400 ms;
  - the `entities[]` join is a parallel branch, assumed to take 10–30 ms, with its own soft cap. F5's KP-1 (p99 25 ms) fits that assumption, which closes this part of Y8 X-14 by reading.
- **Most likely failure:** the join hits its cap, and results return without `entities[]`, reason `ke_partial`. A highlight-scorer problem falls back to lexical highlights with `highlights_fallback:lexical` (Y8 X-11).
- **Gaps:** **X1b-G-5** (the pack has no KE-backed fields) · **X1b-G-4** · CF-132 (registered: content record as IR or markdown, for one-GET hydration) · CF-107.

### Q8 — I1 synthesises and verifies

- **Component · owner:** the I1 engine (`46_I1` D1–D8 via `Y9` §4.2; `46_I1` D6, D12 read directly) and the I4 LLM gateway (`45_I4` D7–D8 via `Y9` §4.2).
- **Contracts crossed:** CT-246 `Synthesize` · CT-270 gateway call · CT-275 model-class routing · CT-247 `GroundingVerifier` · CT-248 alias profile · CT-251 notice codes.
- **Identifiers:** reservation id (INV-6) · model class `synth-standard` · `verifier@1` · cite ids drawn from the pack's enum.
- **Walk.**
  - The model writes: "Northwind Labs has about 180 employees [entity page, U] and is headquartered at 1 Main St, Springfield [entity page]."
  - Tier 1 checks that "180" and "1 Main St" appear in the cited segments. Tier 2 runs a 0.4B NLI check.
  - If F4 left `employee_count` disputed, the answer gives both values with their dates and the `SOURCES_CONFLICT` notice. QC-03 prefers abstention to a near miss (`46_I1` §6.4).
- **Invariants:** INV-127 · INV-128 · INV-129 · INV-6.
- **Numbers:**
  - `standard` = `auto` retrieval, a 6k pack, 800 output tokens and a 20 s deadline; p50 2 s, p99 6 s, TTFT 1.2 s;
  - at p50, ≈ 1,145 ms client TTFT and ≈ 1,895 ms end to end, if the median answer is ≤ ≈ 150 tokens at ≥ ≈ 180 tok/s;
  - the verifier uses ≈ 37 provisioned read-pool GPUs, with thresholds 0.70 / 0.40 / contradiction 0.60;
  - status is `answered` when ≥ 90% of checkable statements, including the first, are supported;
  - the gateway's interactive partition is ≥ 0.70 (`Y9` §4.2, §6.4).
- **Most likely failure:**
  - A provider 429 or outage triggers one retry layer and an in-class failover only. Answer has no cross-class downgrade (I1 D7).
  - If the renderer formats the number differently from the model's sentence, Tier 1 fails on the entity-page segment. The verifier then re-attributes to ≤ 2 alternative segments (U's highlight) and drops the statement otherwise (I1 D3, D4).
- **Gaps (registered):** CF-135 (generative cache) · CF-137 (Answer token line) · CF-150 (the "statement" homonym) · Y9 X-2 (three meanings of "verify") · Y9 X-7 (three meanings of `confidence`).

### Q9 — Response, billing and lineage

- **Contracts crossed:** the CT-031 response (`answer`, `citations[]`) · CT-065 `x-<P>-release` · CT-043 metering at the `citations` chunk · CT-250 `SynthesisRecord` · CT-018 / CT-088 demand aggregate · CT-245 impression feed.
- **Identifiers:** the read-set token · the metering event id · citations in first-citation order · `extended.attributions` offsets (`46_I1` D12).
- **Invariants:**
  - INV-5: for the KE path, field → statement → claims → evidence → artifact → observation (O-vendor and O4); for the page, highlight → span → O4;
  - INV-18;
  - INV-8.
- **Most likely failure:** the client disconnects before the `citations` chunk. The answer is unbilled, and J1's abuse alarm watches the pattern (I1 D5; Y9 X-12).
- **Gaps:** none new.

### R1 — Epilogue: the vendor licence lapses (T+6 months)

- **What happens:** a `vendor_withdrawal` suppression scoped to the vendor's source (`30_F2` §7 step 6; `14_B3` D11).
  - It is a machine basis with zero intake delay (REQ-K3-02), so RM1 p99 ≤ 15 min.
  - Values are hidden at read time in every KE operator and in `entities[]` (H5's licence checks).
  - Construction withdraws the vendor claims. F4 recomputes `headquarters` from the page group alone (fragile again) and `employee_count` from 180 alone.
  - The purge follows the licence duty (RM2 class).
- **Gaps:**
  - **X1b-G-7.** The entity page is "re-render" in the reach table, so its text keeps the vendor's values until a re-rendered page is in an activated release;
  - Q-41(f) / CF-191 (registered: removal across regions is a working default).

---

## 5. Variant: `/search` with `category: company` (view (d))

- **Plan and index.** The query "Northwind Labs" with `category: company` routes to the dedicated `category: company` index. That index is a G5 release component built from CT-207 records at `ke_cut K_n` (semantic; domain filters on the company site; date filters → 400) (`33_F5` D13).
- **Result shape.** The entity-backed shape wins: `url` is the external page (`northwind.example`) and `id` = `entities[0].id` is the entity page (`11_B1` D13; `42_H3` D5). H5 attaches `entities[0]` with properties at `K_R` under licence flags (`44_H5` D14).
- **Same seams as the main walk:**
  - CT-207's `profile_text_ref` and `vector_artifact_key` need an entity card, which is OQ-323 (registered; F5);
  - the `represents` link of the external page is X1b-G-6.
- **What does not apply.** X1b-G-3 does not, because the category route makes no attribute lookup.

---

## 6. Gap log

### 6.1 Already registered or ruled (cited, not re-logged)

| Id | Met at | Status | What this walk adds |
|---|---|---|---|
| Q-39(a) | W1 | ruled | applied (own-token or `*`, plus a stricter major-engine restriction; INV-187) |
| Q-39(b) | Q1 | ruled | applied |
| Q-39(c) | Q4 | ruled | applied (T2 dense recall ≥ 0.90 under K1 slice gates) |
| Q-39(d) / OQ-211 | K3, Q4 | ruled | company stays in the hot set; F5 and B2 re-size |
| Q-41(f) / CF-191 / Y11 X-1 | Q2, R1 | working default | — |
| OQ-180 | V2 | open (E1/E4, X2) | two facets: (i) the atomicity of F2's "one short transaction" for a delivery whose observations land on several shards, given E1's per-shard fenced committers; (ii) unchanged re-delivered rows become new observations (the dedup key includes `delivery`), while F2 records one sampled delivery witness |
| CF-085, CF-086 | V2 | open | — |
| CF-097, CF-101 | V3 | open | — |
| CF-087, Y6 X-12 | W2, K2 | open | only the vendor leg re-witnesses without depending on `reobserve` |
| CF-099, CF-103, CF-104, CF-109, OQ-190 / Y6 X-4 | K1, Q4 | open | — |
| OQ-203 | K2 | open (F2) | decides whether the company's own page can close the vendor's older `employee_count` |
| CF-107 (Q-E) | K2, P1, Q7 | open | the renderer must apply the same rule (X1b-G-1) |
| CF-108, CF-110 | K2, Q4 | open | — |
| OQ-172 (Q-C), OQ-221 | K2 | open (operator) | `revenue_annual` in this walk is the worked case |
| CF-112, CF-114, CF-115, CF-116, OQ-214, Y6 X-6 | K3, P3, Q2 | open | — |
| Y6 X-1, RK-134 | K3 | partly ruled (Q-39(d)) | — |
| Y6 X-2 | §2 | X2 item | for Search and Answer, every entity fact (not only entity pages) adds L7, because `K_R` = `ke_cut` |
| OQ-197, OQ-323 | P2, §5 | open | — |
| OQ-219 | P2, Q3 | open (H1) | the cadence: a daily dictionary vs Δ ≈ 60 s releases; a new entity can be undetectable on `lite` and `auto` for up to a day |
| RK-127 | P1 | open | its consequence for `ke_cut` is X1b-G-2 |
| RK-153 | P2, Q5 | open | its root is X1b-G-6 |
| CF-128, CF-129 | Q5 | open | — |
| CF-132 | Q7 | open | — |
| CF-135, CF-136, CF-137, CF-150 | Q6, Q8 | open | CF-150 gains a third sense (X1b-G-8) |
| CF-178 | P3 | open (text) | — |
| CF-192 | P1 | proposed | — |
| Y8 X-2 | Q2 | X2 item | the walk follows the redrawn order |
| Y8 X-14 | Q7 | X2 item | partly closed: F5 KP-1 p99 25 ms fits H5's assumed 10–30 ms join |
| Y9 X-2, X-7, X-12 | Q8, Q9 | X2 items | — |

### 6.2 New items

#### X1b-G-1 — The entity-page renderer (FC-2 consumer → document table) has no owning note

**Kind:** gap · **Severity:** blocker · **Proposed owner:** G5. HLD v1 draws the renderer inside the "Web-index build & publication" box, and G5 computes `ke_cut`. F5 (the FC-2 producer) supplies the render inputs, and X2 assigns.
**Claim:** Every note that touches view (a) assumes an entity-page renderer, and none specifies it. Q-38 C1 makes the entity paths C0, and `ke_cut` (so `K_R` for every Search and Answer KE read) depends on the renderer's output.
**Status:** VERIFIED. The cited sections were read, and all notes and registers were searched for "renderer", "entity page" and "KE progress".
**Evidence class:** E5.
**Evidence:**
- `Y2` §4.1 (the box) and §4.3 E4.
- `14_B3` D9:
  - the consumer is "the web stack's entity-page renderer, which feeds the document table";
  - the synthetic `obs_id`, source class `ke`;
  - the `ke_cut` definition.
- `39_G5` §5: "KE progress rows → ke_cut K_n". CT-069 is consumed as "FC-2 entity pages arrive as documents".
- `24_E1`: observation `source_class` ∈ {crawl, user_fetch, vendor, live_feed, agent_job}. There is no `ke`.
- `33_F5` D13: F5 produces FC-2; G5 builds view (d) from CT-207; "the H5 renderer handles place fetches" (places only).
- `44_H5` D14 and REQ-H5-09: band 0 hydrates to the entity page, and every highlight is a verbatim unit run, which needs `passages` over the page.
- `42_H3` §1.5: ≈ 6×10⁹ `represents` links, including entity pages.
- `23_D3` §0: entity-level dedup is out of scope, and there is no entity-page rule.
- `assumptions.csv`: no entity-page population row.
- The contracts register: CT-069's consumer is "web entity-page renderer → document table", with no owner row.
- OQ-323 covers only CT-207's entity card.

**Retrieved:** 2026-11-30T05:22:13Z (files read in this session).
**What is unspecified:**
1. The owner, and a template registry that maps a schema view to page text with a `render_version`.
2. Licence and dispute handling at render time (INV-79; CF-107).
3. Where the synthetic observation lives, and whether INV-1 applies to it. E1's enum lacks `ke`.
4. D1 IR, D2 metadata and H5 `passages` for a synthetic page.
5. G2 embedding of the page.
6. The page's value tier under D3 (INV-17).
7. The "KE progress rows" G5 derives `ke_cut` from.
8. The population. Synthesis arithmetic over `Y6` §6.1: company 3–7×10⁷ + person ≈ 10⁹ + publication 3.5–5×10⁸ ≈ 1.4–1.6×10⁹ view (a) pages, with their index bytes and render CPU unmodelled.

**Implication for the spec:** X2 names one owner and one contract, for example `EntityPageRender{entity_id, rev, render_version, template@v, view@version, inputs_cut, licence decisions, support_sources, digest}`. The renderer writes a synthetic observation (add `ke` to E1's `source_class`) and progress rows, and G5 reads those progress rows for `ke_cut`. B2 adds the population.
**Outline delta:** EXTENDS `14_B3` D9 and `Y2` §4.1 (the box gains an owner).

#### X1b-G-2 — Paced FC-2 re-renders after a promotion can freeze `ke_cut`, and with it `K_R`

**Kind:** contradiction · **Severity:** major · **Proposed owner:** F5 (FC-2 producer) and G5 (`ke_cut`); X2 amends `14_B3` D9's text.
**Claim:** The two notes cannot both hold as written:
- `32_F4` D9.4 sends the revisions caused by a promotion through FC-2's `render_version` backfill lane at ≤ 1× the normal revision rate (≈ 347/s): ≈ 3.3 days at ρ = 0.1% and ≈ 17 days at ρ = 0.5%. It states that "L7 for live updates is unaffected".
- `14_B3` D9 defines `ke_cut` as the highest KE timestamp such that every revision with `ke_commit_ts ≤ K_n` is output-complete in the document table.

The promoted revisions belong to one activation `ts_b`: "no slot is mixed" (`32_F4` D9.2; `33_F5` D11). So `ke_cut` cannot pass `ts_b` until the backfill drains, and `K_R` ages for days:
- past the `now − K_R > 45 min` alarm;
- past the ≈ 1 h MVCC window and the `K_floor` delta budget (≤ 69 GB worst case at a 12 h base cadence);
- after which KE joins fail loud (`Y6` drill #23; `33_F5` F5-F12).

Live revisions after `ts_b` wait behind it, so live L7 is affected too.
**Status:** VERIFIED (the two definitions read side by side).
**Evidence class:** E5.
**Evidence:** `32_F4` D9; `14_B3` D9 (release alignment); `33_F5` D4, D11 (via `Y6` §4.2, §6.5); RK-127 registers the churn, not this contradiction.
**Retrieved:** 2026-11-30T05:22:13Z.
**Options:**
- (a) **Decouple `ke_cut` from backfill renders.** The release's `ke_cut` names the KE timestamp its joins read. A page may lag its entity's newest `rev` only on the backfill lane, by a bounded age, with the page's own `rev` in provenance. The trade-off: in one response, the page text may differ from the `entities[]` properties for up to the backfill's span.
- (b) **Pace the promotion itself**, in batches of slots, each with its own `ts`. That trades the "no slot mixed" property for bounded FC-2 load.
- (c) Promote only after the renders are staged, which delays the truth change itself by days.

**Synthesis recommendation:** (a), with the bound and its disclosure stated in B3 D9 and REQ-B3-20.
**Outline delta:** CONTRADICTS `32_F4` D9.4's claim; REFINES `14_B3` D9.

#### X1b-G-3 — No note maps an attribute phrase to a predicate on `lite` or `auto`, so QC-03's band-0 KE item cannot form on Answer `standard`

**Kind:** gap · **Severity:** major · **Proposed owner:** H1, with F1 (predicate labels in CT-166) and K1 (the slice).
**Claim:** QC-03's KE path is specified at every stage after detection:
- `12_B4`'s QC-03 row adds a KE claim lookup "if the entity and attribute are detected";
- `42_H3` and `43_H4` pin that item in band 0, and `44_H5` D14 hydrates it.

But nothing detects the attribute on `lite` or `auto`:
- `40_H1`'s S2 detectors are compiled rules and small dictionaries for identifiers, URLs, time, geo, language and entity mentions;
- the LLM `QueryInterpretation` (CT-219) runs only on deep tiers;
- `33_F5` D1 limits the registry-bound grounder to deep tiers and jobs;
- REQ-B4-05 forbids an extra model call on `auto`.

Nothing maps "how many people work at" to `employee_count@v` there.
**Consequence:** Answer `standard` and Search `auto` fall back to the base generators. The entity page still ranks, because it is a document in `R`, so the entity answer degrades to document retrieval rather than failing. The typed path, its provenance and its band-0 pinning exist only on `deep-lite` and `deep`.
**Status:** VERIFIED (H1 S2 list, CT-219 scope and F5 D1 read; no attribute detector found in H1, B4 or F5).
**Evidence class:** E5.
**Evidence:** `12_B4` (QC-03 routing row); `42_H3` (QC-03 row, band 0); `43_H4` (band 0, QC-03 row); `44_H5` D14; `40_H1` (S2 detectors, REQ-H1-15); `33_F5` D1.
**Retrieved:** 2026-11-30T05:22:13Z.
**Options:**
- (a) A registry-compiled attribute lexicon as an S2 detector: predicate labels and aliases from CT-166, per language and versioned in the router release. Gate it on a K1 slice: S-QC03 band-0 precision, with a wrong-predicate rate.
- (b) Remove the KE branch from QC-03 on `auto` and say so in `12_B4`.

**Synthesis recommendation:** (a). It is CPU-only and registry-bound, which keeps INV-20.
**Outline delta:** EXTENDS `40_H1` S2.

#### X1b-G-4 — For a collapsed QC-03 result, the notes disagree on the representative and on the hydrated observation

**Kind:** contradiction · **Severity:** major · **Proposed owner:** H5 (the hydration rule), with H3 (the representative), I1 (citation serialisation) and B1 (the wire).
**Claim:** The four rules conflict:
- `42_H3` D5: the collapse key is the entity id when `R`'s link view marks a document `represents`. The entity-backed shape (`url` = external page, `id` = entity URL) wins only on `category` company or people, QC-05 and QC-10; "otherwise the web document wins, with `entities[]` attached by H5".
- `44_H5` D14: "a band-0 KE claim item (QC-03) hydrates to its entity page, with the claim's statement as its first highlight".
- `11_B1` D13: on an entity-backed result, `url` is the source document.
- `46_I1` D12: `citations[].text` is the rendering of the same observation the pack used.

On QC-03, the band-0 item and a `represents` web page share one collapse key. One result can then carry the web page's `url` while its text and first highlight come from the entity page, a different observation. That breaks per-result agreement (INV-11) and blurs INV-128's "citations ⊆ pack".
**Status:** VERIFIED (the four sections read).
**Evidence class:** E5.
**Evidence:** `42_H3` D5 and identity spaces §3; `44_H5` D14; `11_B1` D13; `46_I1` D12.
**Retrieved:** 2026-11-30T05:22:13Z.
**Options:**
- (a) A band-0 KE item is its own result, with `url` = `id` = the entity page, and is never collapsed with a web document.
- (b) It collapses, and the result's `url`, `obs_id` and text all come from the entity page.

**Synthesis recommendation:** (a). Answer citations then always name the document whose text supports the sentence, and H3's representative rule stays as written for documents.
**Outline delta:** CONTRADICTS (`42_H3` D5 vs `44_H5` D14).

#### X1b-G-5 — The ContextPack has no KE-backed item kind, so Answer cannot honour licence attribution or F4's citation rules for KE facts

**Kind:** gap · **Severity:** major · **Proposed owner:** H5 (the CT-242 schema) and I1 (citations), with F2 (licence semantics).
**Claim:** Answer has no carrier for a KE fact's licence and supports:
- CT-242 items carry `{cite_id, rank, url, title, published, observed_at, doc_key, obs_id, content_key, segments[], band}` (`44_H5` §3). There is no field for the statement key, its supports, its `license_class` flags, its truth status or a dispute.
- `30_F2` D9 requires `attribution_required` to add the source's attribution to grounding and citations. INV-79 says the licence class governs rendering *and citation*.
- `32_F4` REQ-F4-24 requires citations to list one representative per independent group and only displayable supports.
- `46_I1` D2 and D12 resolve cites to pack items and list the cited results; they have no rule for KE supports or attribution.
- `entities[]` properties never enter the pack, so a KE fact reaches synthesis only as entity-page text.

**Consequence:** an Answer sentence citing the entity page for the vendor's 150 cannot carry `vendorX`'s attribution. A citation's supports can be filtered only if the unowned renderer happened to filter them (X1b-G-1).
**Status:** VERIFIED (CT-242's shape, `46_I1` D12, `30_F2` D9, INV-79 and REQ-F4-24 read).
**Evidence class:** E5.
**Evidence:** `44_H5` §2 (CT-H5-05) and §3; `46_I1` D2, D12; `30_F2` D9; the invariants register (INV-79, INV-128); `32_F4` REQ-F4-24.
**Retrieved:** 2026-11-30T05:22:13Z.
**Proposed resolution:**
- A CT-242 item kind `ke_statement` with `{entity_id, statement_key, K_R, truth_status, supports[{source_key, obs_id, license_flags}], attribution[]}`.
- I1 D12 extended: compat `citations[]` names the entity page, and `extended` adds the supports and the attribution.
- The renderer prints attribution on the page, so compat text carries it too.

**Outline delta:** EXTENDS CT-242 and `46_I1` D12.

#### X1b-G-6 — F3 produces entity-link roles `subject | mention`; H3 and H5 consume `represents | primary_subject | mentions`

**Kind:** contradiction · **Severity:** major · **Proposed owner:** F3 (the CT-187 producer), with G5 (publishes the view) and H3/H5 (consumers).
**Claim:** The producer and the consumers use different vocabularies:
- `31_F3` D12 emits role `subject` (the page-subject mention's effective entity) and `mention` (identifiers through the strong-key index; gazetteer hits with ambiguity 1 and prior ≥ 0.9).
- `42_H3` D5 collapses only on `represents`: "the entity page, or the primary profile or homepage that the vertical pipeline linked".
- `44_H5` D14 attaches only `represents` and `primary_subject`, and `44_H5` §2 asks F5 and G5 for `represents`, `primary_subject` and `mentions`, with confidence.

No note maps one vocabulary to the other or decides which of an entity's pages `represents` it. Every page on `northwind.example` that carries a page-subject mention gets `subject`. No note emits the row for the entity page itself, a synthetic document with no mention. Read literally, either nothing collapses (there are no `represents` rows), or every `subject` page collapses into one result (INV-116; RK-153).
**Status:** VERIFIED (the three sections read).
**Evidence class:** E5.
**Evidence:** `31_F3` D12; `42_H3` D5, §1.5; `44_H5` D14 and §2; OQ-197 (required vs optional view; related, not the same).
**Retrieved:** 2026-11-30T05:22:13Z.
**Proposed resolution:**
- F3 emits `represents` for (i) the entity page, from FC-2 by construction, and (ii) at most one primary page per entity, chosen by D12's page-subject key ranking: identifiers > own profile URL > the owned domain's homepage.
- F3 emits `primary_subject` for other page-subject pages above τ, and `mention` otherwise.
- G5 publishes the rows unchanged, and H3/H5 keep their rules.

**Outline delta:** CONTRADICTS (`31_F3` D12 vs `42_H3` D5 / `44_H5` D14).

#### X1b-G-7 — Vendor withdrawal (and noindex or policy) leaves withdrawn values quotable in entity-page text until a re-render ships

**Kind:** contradiction · **Severity:** major · **Proposed owner:** K3 (the removal reach table and CT-363 basis policy), with F5/H5 and the renderer owner (X1b-G-1).
**Claim:** The mitigations do not reach the indexed entity-page text:
- `14_B3` D11's reach table maps `vendor_withdrawal`, noindex and policy to "re-render" for entity pages. That is not read-time suppression.
- INV-4 requires that "suppressed source content is not quoted, whatever version, release, snapshot time or cursor the read is bound to".
- `30_F2` D9's mitigation for a licence downgrade relies on "read-time checks at H5 apply immediately (L7 does not gate removal)". But H5's licence checks (D14) cover `entities[]` properties read from F5. They do not cover the indexed entity-page text, its highlights, or the ContextPack segments drawn from it.

In R1, until a re-rendered page is in an activated release, Answer can quote and cite the vendor's withdrawn values from the entity page. That window is L7 (p99 ≤ 60 min) plus `ke_cut` advance, and days under X1b-G-2.
**Status:** VERIFIED (the reach table, INV-4 and `30_F2` D9 read).
**Evidence class:** E5.
**Evidence:** `14_B3` D11 (reach by basis); the invariants register (INV-4); `30_F2` D9 failure mode; `44_H5` D14.
**Retrieved:** 2026-11-30T05:22:13Z.
**Options:**
- (a) Suppress at read time (S) any entity page whose render inputs include a suppressed `source_key`, until it is re-rendered. The page's provenance must carry `support_sources`, and the deny set is matched at hydration.
- (b) At hydration, re-render the affected fields of the page from F5 at `K_R` whenever the deny epoch is newer than the page's render.

**Synthesis recommendation:** (a). It is simpler and keeps RM1 (p99 ≤ 15 min) for entity pages, at the cost of hiding the whole page for up to one L7.
**Outline delta:** CONTRADICTS (`14_B3` D11 reach table vs INV-4).

#### X1b-G-8 — "KE claim" in the serving notes is an F1 statement

**Kind:** ambiguity · **Severity:** minor · **Proposed owner:** X2 (glossary), and the H3/H4/H5 text.
**Claim:** `12_B4` (QC-03), `42_H3` (band 0), `43_H4` (band 0) and `44_H5` D14 call the pinned item a "KE claim". In F1's vocabulary a claim is one source's assertion (CT-167) and never names an entity. What F5 returns at `K_R` is a statement (CT-170), with a status and supports. CF-150 already records the KE vs synthesis homonym for "statement"; this is a third, distinct drift.
**Status:** VERIFIED.
**Evidence class:** E5.
**Evidence:** `29_F1` §3.2, §3.5; the cited H notes; CF-150.
**Retrieved:** 2026-11-30T05:22:13Z.
**Proposed resolution:** rename it "KE statement item" in B4, H3, H4 and H5; fold it into CF-150's vocabulary reconciliation.

#### X1b-G-9 — The entity path's freshness lanes are not all measured, and two notes define vendor "L2" with different end events

**Kind:** gap · **Severity:** minor · **Proposed owner:** K2 (lane SLIs), with the `14_B3` D3 text at X2.
**Claim:** Two lane problems sit on the entity path:
- `53_K2` FR3 and its freshness SLIs cover L0–L7, RM1 and RM2 only. The F-stream lanes have no SLI: L8 (crawl, or `t_accept` → KE-committed; REQ-F2-04), L9 (REQ-F3-23) and L10 (REQ-F4-25).
- `14_B3` D3 defines L2 from `t_accept` to `t_act` (web) or `t_ke_vis` (KE), with a per-contract target. `30_F2` D10's "live L2" ends at `t_ke_commit` (p99 ≤ 15 min), and for vendor rows L8 also starts at `t_accept`.

The chain the "minutes" posting target rests on (Y6 X-2: L8 → (L9) → L10 → L6 → L7) is therefore partly unmeasured, and the vendor lane has two meanings.
**Status:** VERIFIED.
**Evidence class:** E5.
**Evidence:** `53_K2` FR3 and the SLI section; `14_B3` D3 (lane table); `30_F2` D2, D10; `Y6` §6.7, X-2.
**Retrieved:** 2026-11-30T05:22:13Z.
**Proposed resolution:** K2 adds L8–L10 as SLIs. B3 and F2 keep one vendor lane: either L2's KE end becomes `t_ke_commit` with L6 adding visibility, or F2's lane is renamed.

---

## 7. Invariants checked end to end

| INV | Where the walk upholds it | At risk from |
|---|---|---|
| INV-1 | V2, W1 (immutable observations; deliveries finalised) | X1b-G-1 (is the synthetic page observation in scope?) |
| INV-2, INV-16 | V4, W2, W3, K1 (artifact keys, idempotent commits, deterministic decisions) | — |
| INV-3, INV-12 | K3, P3 (promotion; fenced, forward-only release) | — |
| INV-4 | V1, Q2, Q4, Q5, Q7, R1 (deny set before top-k and at hydration; suppressed supports read unknown) | **X1b-G-7** |
| INV-5, INV-128 | Q7, Q9 (lineage to O-vendor and O4; citations ⊆ pack) | X1b-G-4, X1b-G-5 |
| INV-6 | W3, Q8 (GPU and LLM reservations owned) | — |
| INV-7, INV-74 | V2, V3 (named clocks; `valid_basis` always set) | X1b-G-9 (lane end events) |
| INV-8 | K3, P1, Q4, Q7 (`backend_lag`, `ke_partial`, `PARTIAL_RESULTS`) | — |
| INV-9, INV-84, INV-86 | K1 (keyed mint; read paths never mint; one-hop redirects) | — |
| INV-10 | Q1 | — |
| INV-11 | K3, Q2, Q4, Q7 (one `ts` per plan; one read set) | **X1b-G-2** (`K_R` freeze), X1b-G-4 (mixed observations in one result) |
| INV-13 | V1, W2, P1 (per-key order; head CAS on `rev`) | — |
| INV-15, INV-100 | K1, K2, Q4 (unknown is not false) | — |
| INV-17 | P3 | X1b-G-1 (no tier rule for entity pages) |
| INV-20, INV-21 | Q3, Q5 | X1b-G-3 (an attribute detector must stay registry-bound) |
| INV-24, INV-76, INV-77, INV-80 | W3 | — |
| INV-70, INV-78, INV-79 | V1, V3, Q7 | X1b-G-5 (citation), X1b-G-7 (rendered text) |
| INV-81, INV-82 | K1 | X1b-G-6 (link roles feed collapse, not merges) |
| INV-88, INV-89, INV-91, INV-92, INV-95 | K2 | — |
| INV-116 | Q5 | **X1b-G-6** |
| INV-127, INV-129 | Q8 | — |
| INV-187 | V1, W1 (Q-39(a)) | — |

---

## Open questions

1. **X1b-G-2 option (a) vs (b).** This is a coordinator call at X2, not an operator question. May an entity page lag its entity's newest `rev` on the backfill lane by a bounded, disclosed age? *Hedge:* yes, with the bound in B3 D9 and the page's `rev` in provenance.
2. **X1b-G-7 option (a) vs (b)** (K3). *Hedge:* suppress the whole page until it is re-rendered.
3. **Q-C (OQ-172) remains the operator's.** The walk's `revenue_annual` is a worked case. The hedge in use: display-forbidden vendor values support resolution and internal truth only, and an accepted public statement needs a displayable support (INV-92).
4. **Is a company's own site "established" for its own predicates?** (OQ-203; F2/F4.) The answer decides whether the walk's `employee_count` resolves to 180 or stays disputed.
5. **No new §Q candidate.** Every new item has a technical owner, and Q-41(f)'s working defaults cover the cross-region parts.

## Spec requirements emitted

1. **REQ-X1b-01 (MUST)** An end-to-end fixture: a vendor delivery plus a crawled page for one fictional company produce one entity. An Answer about it cites the entity page and the page, and its lineage resolves to both source observations. *Acceptance:* a golden-corpus test at the KE ladder stage, with a lineage query from the read-set token down to O-vendor and O4.
2. **REQ-X1b-02 (MUST)** The entity-page renderer is a named component with an owner, a template registry (`render_version`), licence and dispute rules, a synthetic observation class, segmentation and embedding, a tier rule, and the progress rows from which `ke_cut` is computed (X1b-G-1). *Acceptance:* the X2 contract map lists CT-069's consumer with an owner, and a B2 row for the view (a) population exists.
3. **REQ-X1b-03 (MUST)** A promotion whose FC-2 backfill takes days does not stop `ke_cut` from advancing for live revisions (X1b-G-2). *Acceptance:* a ρ = 0.1% replay keeps `now − K_R` under its alarm, and live L7 stays within target.
4. **REQ-X1b-04 (MUST)** QC-03 on `lite` and `auto` detects (entity, attribute) pairs with a registry-bound, CPU-only attribute lexicon, or the routing table drops the KE branch there (X1b-G-3). *Acceptance:* the S-QC03 slice reports the band-0 rate and the wrong-predicate rate.
5. **REQ-X1b-05 (MUST)** A band-0 KE item is a result whose `url`, `id`, `obs_id` and text all come from the entity page (X1b-G-4). *Acceptance:* a QC-03 fixture shows every returned result's text, highlights and `url` from one observation.
6. **REQ-X1b-06 (MUST)** CT-242 carries a KE statement item kind with supports, licence flags and attribution. Answer citations honour `attribution_required` and REQ-F4-24 (X1b-G-5). *Acceptance:* a licensed-vendor fixture shows the attribution in citations and in `extended`, and no non-displayable support is cited.
7. **REQ-X1b-07 (MUST)** One entity-link role vocabulary runs from F3 through G5 to H3 and H5, with `represents` emitted for the entity page and for at most one primary page per entity (X1b-G-6). *Acceptance:* a multi-page company fixture returns one collapsed result, and the other pages keep their own results with `entities[]`.
8. **REQ-X1b-08 (MUST)** After a `vendor_withdrawal` (or noindex or policy) suppression, no entity-page text, highlight or pack segment quotes the withdrawn support once RM1 is acknowledged (X1b-G-7). *Acceptance:* a licence-lapse drill finds zero quotes of withdrawn values after `t_rm_eff`.
9. **REQ-X1b-09 (SHOULD)** K2 measures L8, L9 and L10, and one vendor-lane definition (X1b-G-9). *Acceptance:* the lane dashboard lists them per region.
10. **REQ-X1b-10 (SHOULD)** The serving notes call the pinned KE item a "KE statement item" (X1b-G-8). *Acceptance:* a glossary lint.

## Register deltas

- **Sources:** none. This is composition over program notes, and no external source was read.
- **Claims:** none (E5 only).
- **Glossary:**
  - "entity answer (X1b)": an Answer whose sentences are supported by entity-page and source-page segments under one read set, with lineage to both source observations;
  - "KE statement item": proposed for the pinned QC-03 item (X1b-G-8).
- **Contracts** (refinements requested; no new ids):
  - CT-069: the consumer gets an owner and a render contract (X1b-G-1);
  - CT-066: the `ke_cut` definition under backfill renders (X1b-G-2);
  - CT-187: one role vocabulary (X1b-G-6);
  - CT-242: a KE statement item kind (X1b-G-5);
  - CT-363 / the `14_B3` D11 reach table: entity pages under `vendor_withdrawal`, noindex and policy (X1b-G-7);
  - CT-074 / E1 `source_class`: add `ke`.
- **Invariants:** an INV-4 refinement is proposed: "A document rendered from a suppressed support is suppressed at read time until a re-render without that support is published." There are no new INV ids.
- **Conflicts:**
  - X1b-G-2 (`32_F4` D9.4 vs `14_B3` D9);
  - X1b-G-4 (`42_H3` D5 vs `44_H5` D14);
  - X1b-G-6 (`31_F3` D12 vs `42_H3` D5 / `44_H5` D14);
  - X1b-G-7 (`14_B3` D11 vs INV-4 and `30_F2` D9).
- **Open questions:**
  - X1b-G-1 (G5/F5), X1b-G-3 (H1), X1b-G-5 (H5/I1), X1b-G-8 (X2), X1b-G-9 (K2);
  - OQ-180 gains two facets (§6.1);
  - OQ-219 gains the cadence note (§6.1).
- **Risks:**
  - a new risk: "Search and Answer entity freshness is bounded by L7 plus activation, because `K_R` = `ke_cut`" (owner G5/F5; mitigation: L7 alarms; see X1b-G-2);
  - RK-127: add the `ke_cut` consequence.
- **Design inputs:** none.
