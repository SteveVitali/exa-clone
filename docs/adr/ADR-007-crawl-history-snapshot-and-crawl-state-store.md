# ADR-007: Crawl history, Snapshot topology and the crawl-state store role: retention, Snapshot regions and pins, the DR copy, history populations

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Amended by:** ADR-078 (O6 review gaps: the Snapshot cold-class switch condition is the worksheet line snapshot_cold_crossover_qps on price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** INV-1, INV-4, INV-10, INV-35, INV-51; REQ-E1-12, REQ-E1-13, REQ-E1-14, REQ-E1-17, REQ-E1-20; REQ-B3-36; REQ-C1-05, REQ-C1-06; REQ-C2-01. Items: OQ-015, OQ-058, OQ-133, OQ-134, OQ-347, Y5-X1, Y5-X12, CF-002. Fixes the values for the CF-052 and CF-058 DI deltas handed to ADR-054.
- **Spec:** Part VI (E1 corpus storage, history, Snapshot backing); Part I (the Snapshot surface, C2 scope tier); Part IV (C1/C2 crawl state); App. H (capacity worksheet)

## Context

- **Retention and Snapshot depth.**
  - Q-32 ruled Snapshot at full design depth as a C2 extension tier, which answers OQ-015.
  - Q-38 froze "180-day history" in HLD v1. OQ-058 (crawl-history retention and the Snapshot window) was raised before both rulings.
  - `24_E1` realises retention: 30 days standard, then an instant-retrieval archive class by explicit lifecycle (D8; CF-079 resolved), provenance stubs for 400 days (D5), and root-based GC (D9).
- **Snapshot regions and DR** (operator candidates from `24_E1` D11).
  - OQ-134 asks whether Snapshot is served in read regions. The recommendation is home-only at C2, with a region-capability error elsewhere.
  - OQ-133 asks whether raw crawl history gets a cross-region DR copy, at about +48.9 PB and about +$165k a month (Y5 §9.1; ≈ $150k on price book v2's per-GiB storage and transfer, ADR-075). The DR storage region is us-west1 (ADR-075 item 8). The recommendation is no.
  - `39_G5` asks to confirm that pins in the read region (us-east4 after ADR-074) are in scope even though Snapshot is home-only (OQ-347, OQ-G5-5).
  - No §Q ruling covers OQ-133 or OQ-134. Q-41(f) item 2 (region-loss posture, ADR-056) covers serving availability, not history durability.
- **History populations.**
  - HLD v1 §6.2 states `history_growth_per_day` = +271.5 TB/day. `24_E1` §0 cites the same id as 268 TB/day = 3.1 GB/s (Y5-X1).
  - `24_E1` D2 assumes B2's 44 KB mean covers `rendered_dom` records. `19_C5` measures a rendered DOM at 71 KB gzip mean and counts renders as their own observations (N20, N21; Y5-X12; OQ-130).
  - `18_C4` D10 adds payload-free outcome rows that B2 does not count (CF-058).
- **The crawl-state store.** S-003's abstract and transcript name different products for Exa's crawl-state store (CF-002). The register resolution is to specify the role, a low-latency KV for crawl state and features, and leave the product to X3 (Q-7). `15_C1` N10 adds an exact URL-seen index missing from B2's KV sizing (CF-052).

## Decision

**D1. Retention and the Snapshot window (records Q-38 and Q-32; closes OQ-058 and OQ-015 as recorded).**
- **Payload retention.** Crawl-history payloads are retained 180 days (`history_retention_days`, Q-38). They sit in standard storage for 30 days (`history_hot_days`), then in an instant-retrieval archive class by explicit lifecycle until day 180 (`24_E1` D8; REQ-E1-14).
- **After expiry.** An observation compacts to a provenance stub retained 400 days (ADR-001 D6; REQ-E1-13).
- **Roots.** Retention roots (CT-132) keep any payload that a release, pin, cursor, evaluation set or legal hold references (REQ-E1-12). A purge overrides every root (INV-4).
- **Snapshot (RM-S, CT-038)** is at full design depth as a C2 extension tier (Q-32).
  - Its content is the newest unsuppressed observation with `t_fetch ≤ t` **whose payload is retained**, taken in the primary representation (ADR-001 D1). Candidates come from the current release.
  - The window is the retained-payload horizon: 180 days of our own crawl history, plus imported external-archive versions (`source_class = external_archive`, `24_E1` D11(4)) under their import's own retention.
  - A `t` older than every retained payload for the URL returns a typed per-URL status that B1 names. A stub never serves content.
- **Version index (CT-017):** `(url_key, t_fetch desc)` at 40 B per entry, derived from `obs` and rebuildable from the sorted partitions. It publishes its applied-version watermark, and Snapshot reads at that watermark (`24_E1` D5).

**D2. Snapshot is home-region only at C2, and second-region pins are in scope (recommended default for OQ-134, G2; closes OQ-347).**
- **Recommended default for the operator.** Snapshot is served from the home region only. No team is pinned (ADR-074), so the front door routes every Snapshot operation to the home region. A Snapshot request that still reaches a read region (misrouting, or home loss) is refused before metering with the region-capability error (`FEATURE_NOT_IN_REGION`; INV-10 as amended by ADR-074). History is not replicated to read regions.
- **Second-region pins are independent of Snapshot.** RM-P pinned releases (C2) are region-scoped (INV-10; REQ-B3-36). They read the release's indexed observations from the region's own content store (`24_E1` D7; REQ-E1-17). A pin registers its retention root (CT-132) with that region's content store for the 7-day pin horizon (Q-38 item B13), never with home history. Pins are therefore in scope in every serving region, whatever OQ-134's answer.

**D3. No cross-region DR copy of raw payload history at C0 (recommended default for OQ-133, G2).**
- The DR copy covers metadata (`obs`, `docs`, cut records, KV rebuild inputs) and the served set's content packs, about 1 PB (`24_E1` D11(3)).
- Raw payload history relies on in-region multi-zone durability.
- If the home region is lost:
  - read regions keep serving the last activated release (HD-10);
  - Snapshot is unavailable until recovery;
  - history that is lost beyond repair is re-acquired going forward, not restored.
- This sits beside, and does not change, ADR-056's serving posture.

**D4. History populations are named (closes Y5-X1 and Y5-X12; DI deltas to ADR-054).**

| Worksheet id | Population | Value at the design point |
|---|---|---|
| `history_growth_per_day` | **all** crawl-history growth: payload records of every kind plus metadata of every observation kind | HLD v1's 271.5 TB/day = 6.10×10⁹ static payload rows × 44,000 B (268.4 TB) + 7.84×10⁹ rows × 400 B (3.1 TB); regenerated below |
| `payload_ingest_per_day` (new name) | static payload bytes only | 268 TB/day = 3.1 GB/s: `24_E1` §0's figure, now under its own id |
| `render_obs_rows_per_day` (new) | rendered observations, their own rows (INV-35; ADR-001 D4) | = `render_per_day` = 9.17×10⁸ |
| `rendered_dom_bytes` (new) | stored bytes per rendered observation | 71,400 B (E5, n = 106, `19_C5` N20) → +65.5 TB/day; +11.8 PB at 180 days (`19_C5` N21) |
| `outcome_rows_nopayload_per_day` (new, CF-058) | payload-free outcome observations | ≤ `attempts_per_day` − `success_per_day` (≤ 2.29×10⁹/day at 1.30 attempts per success), ≈ 200 B each (`18_C4` N18) → ≤ 0.46 TB/day |

On these values, `history_growth_per_day` ≈ 271.5 + 65.5 + 0.4 (render metadata) + 0.5 (outcome rows) ≈ **338 TB/day**, and `history_bytes` at 180 days ≈ **60.8 PB** (was 48.9 PB). Observation-table rows per day are `obs_rows_per_day` + `render_obs_rows_per_day` + `outcome_rows_nopayload_per_day`. ADR-054 regenerates the dependent rows, and ADR-055 prices them. Rendered DOM in the archive class is about $47k a month (`19_C5` N21), ≈ $44k in GCS Coldline on price book v2 (ADR-075).

**D5. The crawl-state store is a role (closes CF-002; fixes the CF-052 value).**
- **Role.** A low-latency key-value store in the write region, NVMe-resident, with 3 replicas (`kv_replicas`). It is **never durable truth**: everything in it is rebuildable from the versioned tables and the URL registry (`24_E1` D1).
- **Contents:**
  - the exact URL-seen key index (`url_key` → packed state, 24 B per URL; `15_C1` D3, N10);
  - the hot frontier;
  - the simhash tables;
  - the feature store (CT-082, CT-085);
  - the version index (CT-017).
- **Required operations** (language-neutral):
  - batched point lookups and inserts per vbucket, with no per-link RPC (REQ-C1-06);
  - exactness, so filters only accelerate (REQ-C1-05; INV-26);
  - conditional per-key writes for fencing on `sched_gen` and `owner_epoch` (REQ-C2-01);
  - ordered range reads by `(url_key, t_fetch desc)` for the version index;
  - bulk rebuild from table scans.
- **Size** (CF-052, DI delta): `url_index_bytes_per_url` = 24 B adds 48 TB per copy. `kv_state_bytes` goes from 73.9 to 121.9 TB per copy, and `kv_nodes` from 12 to 18 at ×3 (`15_C1` N10).
- **The product is not chosen here.** X3 rules it (Q-7). The two product names in CF-002's sources stay a dated, evidence-labelled reference-product comparison (Q-14), never a decision.

## Consequences

- Snapshot keeps one copy of 180 days of history. The cost is a home-only C2 surface: Snapshot is unavailable while the home region is lost (the front door routes it home; ADR-074).
- A home-region loss stops Snapshot and risks history but not serving. The recommended default accepts that risk to avoid about $165k a month (≈ $150k on price book v2) and about 48.9 PB of duplicate storage.
- The worksheet grows by about 24% in history bytes once rendered observations are counted. The rows were real before and simply uncounted. This is the largest storage delta in this cluster.
- The crawl-state store requirements are testable without naming a product. X3 picks a product against them.

## Alternatives considered

- **Snapshot in every region** (`24_E1` D11 option (b)). Lost at C2 because it roughly doubles object storage for an extension surface.
- **A DR copy of raw history.** Lost at C0 on cost (about +$165k a month; ≈ $150k on price book v2) for a C2 surface whose loss is recoverable going forward.
- **Keep `rendered_dom` inside the 44 KB static mean** (`24_E1` D2's assumption). Lost because renders are their own observations with a measured, larger mean.
- **Name the KV product now.** Lost because Q-7 reserves technology choices for X3.

## Revisit trigger

- The operator answers OQ-133 or OQ-134 at G2 differently from the recommended defaults.
- Snapshot moves to tier C1 or C0, or a contract promises Snapshot availability during region loss.
- `snapshot_qps` (OQ-128) exceeds about 320 QPS, the `24_E1` D8 storage-class crossover.
- Fleet-measured `rendered_dom_bytes` departs from 71.4 KB by more than 30% (OQ-130).
- K4 finds history above 10% of the monthly bill.
