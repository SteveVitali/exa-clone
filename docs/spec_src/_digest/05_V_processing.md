# Digest: Part V — Document processing

Companion digest of `docs/spec_src/05_V_processing.md` (row O8, Q-43(d)). It adds no facts and defines no
requirements. Every `§` anchor resolves to a heading of the full spec (`docs/exa-clone-spec.md`); every `H:` id is a
line of `docs/design/capacity/capacity_output.md` (worksheet v4, price book v2, GCP), quoted at the design point.

## 1. What this Part owns

Processing turns a committed observation into servable text, a description of the document, and a decision about
whether to serve it (§V.0). D1 extraction (§V.1) turns payload bytes into a section-labelled block IR plus a pure
renderer that produces Contents and Search text at read time. D2 metadata and classification (§V.2) produces
per-observation evidence and then per-document metadata: dates, language, category, title, author, mentions and
canonical evidence. D3 quality, deduplication and corpus selection (§V.3) produces one selection verdict, a duplicate
cluster, host quality and a daily tier plan; its verdict runs before embedding and is what the release cut reads
(§VIII.5). D1 and D2 are typed derived columns on the §VI.2 substrate, and every transformation is pure, offline and
deterministic (§V.0). Tenant-private corpus documents (§XI.3; ADR-077) are not observations: they reuse D1's extractor
with a corpus-scoped context digest and never enter the shared document table, dedup, quality or selection (§V.1, §V.3).

## 2. Contracts

Owners per the contracts map (§III.15.5); each is described in its section's item 4.

| Section | CT | One-line interface |
|---|---|---|
| §V.1.4 | CT-109 | `ContentDocument`: the block IR, committed put-if-absent, activated by column generation |
| §V.1.4 | CT-110 | `TextRendering`: pure renderer; `renderer_version` pinned by the read set |
| §V.1.4 | CT-111 | `ContentInsufficiency`: advisory signal to C5, C2 and K2 (C5 decides whether to render) |
| §V.1.4 | CT-112 | extractor definition registry; holds `ChangeClass@v` (ADR-009 item 2) |
| §V.1.4 | CT-113 | `SpanLocator`: stable for the artifact's life, `PURGED` after purge |
| §V.1.4 | CT-114 | template profile store (C1 tier), applied only after the cluster's gate |
| §V.2.4 | CT-115 | `DocEvidence`: put-if-absent, reused on a byte-identical refresh |
| §V.2.4 | CT-116 | `DocMetadata`: emitted only on a `material_hash` change |
| §V.2.4 | CT-117 | `MentionSet`: keyed by dictionary version |
| §V.2.4 | CT-118 | `HostProfile`: per host on a table cut, one owner per field |
| §V.2.4 | CT-120 · CT-121 | category taxonomy and public mapping (a release-manifest component) · metadata definition registry |
| §V.3.4 | CT-122 | `SelectionVerdict`: per-row diff in `verdict_gen` order |
| §V.3.4 | CT-123 | `DupCluster` and change feed: copy groups |
| §V.3.4 | CT-124 | `HostQuality`: one owner per field, joined by `host_key` |
| §V.3.4 | CT-125 | `TierPlan`: forward-only, fenced |
| §V.3.4 | CT-126 | `SafetyLabels`: `unknown` is a distinct state |
| §V.3.4 | CT-127 | policy-suppression request to the removal service, idempotent on `(scope, basis, request_id)` |
| §V.3.4 | CT-128 | selection definition registry (models, scalars, exemplar sets, eval report id) |

## 3. Invariants

One-line texts are the register's (§III.14.3). Enforced in this Part:

- INV-41 extraction determinism; INV-42 extraction conservation; INV-43 locator stability (§V.1.7.2).
- INV-44 metadata agreement; INV-45 date stickiness (§V.2.7.1).
- INV-46 conservation of emission (§V.1.7.2, §V.2.7.2).
- INV-47 last servable copy; INV-48 reversible selection; INV-50 filter before collapse (§V.3.7.2).
- INV-49 quota adherence; INV-17 tier exclusivity, enforced at publication (§V.3.7.4).
- INV-20 inference never relaxes a hard constraint (§V.2.7.3).

Frame invariants it upholds: INV-2, INV-3, INV-5, INV-6, INV-8, INV-12, INV-18, INV-24 (cited per deep dive).

## 4. Key decisions

| Decision | Rejected alternative | Where |
|---|---|---|
| Store the IR once and render at read time | store compact text only (loses `full` and section filters); re-extract on every read | ADR-037; §V.1.7.1 |
| One D1-owned `ChangeClass@v` gates every expensive cascade | re-embedding on any byte change | ADR-009; §V.0, §V.1.7.2 |
| Page-type-routed native rules on CPU at C0; template distillation from model labels at C1 | small-LM block labelling per page; frontier VLM on screenshot + DOM | ADR-060, ADR-019, ADR-065; §V.1.7.4 |
| Family-ranked dates with agreement, bounds, suppression and stickiness; `unknown` stays honest | `Last-Modified` / `lastmod` as `t_pub`; imputing crawl time | ADR-059; §V.2.7.1 |
| Two-axis taxonomy with a versioned public mapping, released classifiers only | a trained or fine-tuned classifier (HD-9) | ADR-060; §V.2.7.3 |
| A fingerprint per purpose (exact · Simhash · MinHash) on the main IR projection; 20 permuted tables | one full-page fingerprint; 4 or 35 tables | ADR-009, ADR-012; §V.3.7.1 |
| Star clusters with eligible-only election: collapse, never drop; collapse runs after hard filters, and `compat` then emits a key's other eligible members as separate results after the rerank (every eligible member seen, no per-key cap), while `extended` keeps one result with `alternates[]` | transitive union-find clustering; dropping non-canonical copies; collapsing in `compat` (before Q-44(a)); the ≤ 5 copy cap (lifted by Q-46(a)) | ADR-008; ADR-076 item 1; ADR-080 item 1; §V.3.7.2 |
| Simhash features pinned as `features@v`: word unigrams minus a per-language stop-list plus all bigrams, weighted 1 + ln tf, no idf, fixed seed (see REQ-X10-07) | idf weighting (ties every fingerprint to corpus statistics) | ADR-078; §V.3.5 |
| Never-serve classes go to the removal service as `policy` suppressions | a D3-local filter (a second removal mechanism) | §V.0, §V.3.8 |

## 5. Numbers

| Quantity | Value (design point) | Line |
|---|---|---|
| Documents to extract (payload-bearing) | 70,602 docs/s | `H:stage_parse_per_s` |
| Extraction CPU budget | 25.0 ms/doc | `H:parse_cpu_ms` |
| Processing fleet | 2,189 vCPU busy on 27.0 nodes | `H:proc_vcpu`, `H:proc_nodes` |
| Content record · content store per region | 4,470 B/doc · 447.0 TB | `H:content_bytes_per_doc`, `H:content_store_region` |
| Refresh change classes, per day | material 1.29×10⁹ · cosmetic 2.31×10⁹ · byte-identical 1.54×10⁹ | `H:changed_per_day`, `H:cosmetic_refresh_per_day`, `H:pointer_refresh_per_day` |
| Served set by tier | T0 2.00×10⁹ · T1 8.00×10⁹ · T2 9.00×10¹⁰ | `H:served_t0`, `H:served_t1`, `H:served_t2` |
| Admissions per day | 5.00×10⁸ | `H:new_admits_per_day` |
| Near-dup state per copy · Simhash tables | 40.8 TB · 16.0 TB | `H:near_dup_state_bytes`, `H:simhash_bytes_total` |
| Embedded docs | 20,668 docs/s | `H:stage_embed_docs_per_s` |
| L1i allocations: parse · select | 30.0 s · 10.0 s (p50) | `H:bud_l1_parse`, `H:bud_l1_select` |
| Near-dup lookups/s, mean · peak | 43,816 · 56,961 | `H:near_dup_lookups_per_s`, `H:near_dup_lookups_peak` |
| Near-dup probes/s at peak · share of one dense node's read IOPS · table inserts/s | 1.14×10⁶ · 29.2% · 413,360 | `H:near_dup_probes_peak`, `H:near_dup_iops_share`, `H:near_dup_table_inserts_per_s` |

Sources: §V.1.3, §V.2.3, §V.3.3.

## 6. Build

- **S0-G Processing** (§XV.1) builds the C0 core: rule-core extraction, metadata, exact and Simhash dedup in RAM,
  static quantile tiers and the selection verdict. Most of the Part's REQs carry `stage: S0`; five are S4 and one is
  S8 with its simulation at S0. Round 2's Simhash feature definition is S0 (see REQ-X10-07); how the 20 tables and
  `dup_index` shard across nodes is REQ-D3-06's S8 ticket; the embed-backlog drill D3-FD-11 is registered in CT-360
  (ADR-078 item 6).
- **Hardening hooks** (§XV.3; row D1–D3):
  - D1: day-one versioned extractor definitions (CT-112); off at v0 the layout router and template profiles; proof is the determinism canary (empty diff on replay, one artifact from two workers); cashed in S8, S9 (§V.1.12).
  - D2: day-one versioned metadata definitions (CT-121) and the taxonomy as a manifest component; D2's own C1 tier stays off; same determinism proof; S8, S9 (§V.2.12).
  - D3: day-one CT-128, CT-122 and tier exclusivity; off at v0 streaming selection (daily batch instead) and host trust propagation; proof is two concurrent cuts never double-tiering a document (INV-17); S8, S9 (§V.3.12).

## 7. Where to read next

- §V.0 — the paths, the seams with §VI.2, §VIII.4 and §VIII.5, and the plane-wide rules.
- §V.1.7.1 — store the IR, render at read time.
- §V.1.7.2 — version axes, IR projections and the determinism envelope.
- §V.2.7.1 — what each date clock means and the precedence that estimates it.
- §V.3.7.2 — collapse, not drop: election, secondaries and filter-before-collapse.
- §V.3.7.4 — value score, tier planner and GPU-aware admission.
