# ADR-078: Review gaps in crawl and platform (O6): one cell per gateway node, live-permit priority at the gateway, pre-fetch template prediction, 429 signals beyond one host, the capability-URL heuristic, fixture and drill ids, three hook rows, unknown packages, KE cursor caps, the lite content stage, and the deferred capacity lines

- **Status:** Accepted (G4 ratification, Q-47(17), 2026-12-01; open defaults ruled by Q-46 and Q-47, ADR-080)
- **Date:** 2026-11-30
- **Ticket:** X10
- **Requirement ids:** new: REQ-X10-01…15. Touched: REQ-C4-12, REQ-C5-01, REQ-C1-13, REQ-K3-33, REQ-D3-22, REQ-D3-06, REQ-A4-03, REQ-H2-14, REQ-I5-08, REQ-I5-18, REQ-J2-08, REQ-J2-18, REQ-J2-21, REQ-B1-57, REQ-X4-08, REQ-X4-23, REQ-E1-14. Items: O5-crawl-3, -5, -6, -9, -17; O5-end-to-end-9; O5-ke-query-16; O5-hybrid-4, -20, -21; O4-separation-7; O4-coverage-11 (g2 share); the §IV.1.7.5, §V.3.9, §XI.2.12 and §VI.1.2 GAP markers; DI-235, DI-236, DI-272…276, DI-330, DI-394, DI-395; OQ-452.
- **Spec:** Part IV (§IV.0, §IV.1.7.5, §IV.3.7–§IV.3.8, §IV.4.3, §IV.4.6–§IV.4.10, §IV.5.5, §IV.6.7.4), Part V (§V.3.3, §V.3.5, §V.3.9), Part VI (§VI.1.2, §VI.1.7.3, §VI.5.3, §VI.5.7), Part XI (§XI.1.7, §XI.2.12), Part XV (§XV.3, §XV.10), Part X (§X.5.3, §X.5.7, §X.5.12), Part VII (§VII.6.12), Part VIII (§VIII.2.12), Part II (§II.6), Part IX (§IX.2), Part I (§I.3.9), Part III (§III.15.5), Part XII (§XII.2.9). The per-anchor list is `70_X10` §Spec allocation.
- **Amends:** ADR-003, ADR-004, ADR-007 (each carries `Amended by: ADR-078`).

## Context

O4 and O5 left these GAPs open because no source answered them. Q-45(g) sent the crawl gaps to the O6 delta round. Q-44 passed the review gate with working defaults, and added a reading for round 2: prefer the reference's documented behaviour unless an ADR states a safety or correctness reason. The design analysis, the rejected alternatives and the arithmetic are in `70_X10` D1–D15. This ADR records the load-bearing outcomes.

## Decision

1. **One crawl cell is one node and one egress gateway** (`70_X10` D1). The cell count equals `H:egress_gateway_nodes_provisioned`: 42 at the design point, 39 active and 3 spares. Each cell owns ≈ 105 vbuckets, its own lease, its own epoch view and its own gateway process, and runs at ≈ 56% CPU at peak. `H:fetch_nodes` and `H:gateway_subresource_nodes` are CPU floors, not cell counts. v0 keeps one cell. *Amends ADR-004 D3:* "The C4 cell layout is unchanged" becomes "The cell count follows the gateway node count; subresources still go through the owning cell's gateway (REQ-C4-12)."
2. **User permits have class priority at the gateway, and background is shed first** (D2; REQ-X10-02, -03). The user class gets strict dispatch priority, ≈ 280 reserved connection slots per cell and a CPU lane, up to a 10% ceiling. Background permit minting stops at 85% gateway CPU and resumes at 75%. In-flight requests are never aborted. K2 records `gateway_wait_ms{class}` as lane L4's gateway component, alarms at a user p99 above 100 ms for 5 minutes, and pages on any priority inversion. New drill: C6-FD-13.
3. **Templates before a first fetch come from URL shape, above thresholds** (D3; REQ-X10-04). `TemplateShapeIndex` (CT-X10-1) is owned by C5. A prediction needs support ≥ 20, purity ≥ 0.95 and a miss rate ≤ 5%, and is read by C5, C6 and C2, never by D1. The first observation stamps the true template. Otherwise the URL goes static-first. New drill: C5-FD-12.
4. **429s beyond one host** (D4; REQ-X10-05, -06). Per-host AIMD stays the control loop. A cell-local signal halves every active host of a registrable domain when ≥ 3 of its hosts see a 429 or 503 in one window. A CDN-scoped K2 detector, keyed `(cdn_network, identity)` through a new CT-093 field, only freezes raises (1 h, renewable), alarms and opens K3 outreach. It never cuts rates across a network and never changes identity. *Amends ADR-003 CF-181:* the reflex is unchanged, and the two group signals are added.
5. **The capability-URL heuristic is versioned configuration** (D6; REQ-X10-08). `CapabilityHeuristic@v` (CT-X10-2; owner C1, reviewer K3) holds the estimator `cap-entropy@1` (96 bits) and the pattern set `share-patterns@1` (SP-1…SP-5). It runs on the URL as supplied. Changes that make it fire less need K3 review.
6. **Ids.**
   - Drills: the embed-backlog drill is `D3-FD-11` (D7), and the new drills are `C3-FD-13`, `C5-FD-12`, `C6-FD-13` and `J1-FD-13`, all registered in CT-360.
   - Fixtures: ids take the form `<ROW>-FX-<n>` in CT-383 (D10; REQ-X10-11). `J2-FX-1` is the refusal fixture, `J2-FX-2` the SSRF set, `J2-FX-3` the seeded leak and `C1-FX-1` the capability-URL vectors.
7. **Hook-register rows for F6, G2 and I5** go in CT-389 as `70_X10` D11 states them (REQ-X10-12).
8. **A package the catalogue lacks** (D12; REQ-X10-13): no substitution, no filter or boost, and a `PACKAGE_UNKNOWN` notice in `extended` only (`compat` is unchanged, per Q-44's parity reading). `CATALOGUE_STALE` takes precedence when the watermark is stale. A registry check runs only behind a k ≥ 3 non-ZDR demand gate.
9. **KE cursor caps** (D9; REQ-X10-10): 4 per job; per tenant, 4 × the job concurrency of cursor-opening job kinds (200 at the default plan). Only cursors with router-held state count. An over-cap open returns the internal, retryable `CURSOR_LIMIT_REACHED` on CT-072. The public surface reuses `429 CONCURRENCY_LIMIT_REACHED`, at job start only.
10. **The lite content stage** (D13; REQ-X10-14): `bud_lite_content` = 8 ms, cache-only and memoised, with a 15 ms soft cap; unread slots keep their fused rank. `bud_lite_fuse` = 1 ms (DI-330), which leaves 3 ms of slack. T0 content is pinned in the regional content cache.
11. **Deferred capacity lines go to worksheet v4** (D5, D8, D14, D15; `70_X10` §Capacity inputs for X13):
    - near-duplicate lookups, probes and inserts;
    - the Simhash feature weighting (REQ-X10-07);
    - removal volume, the purge deadline arithmetic, deadline-advanced compaction (≈ 0.6–2.3 TB/day per copy) and pack rewrites;
    - QC-09 load and code storage;
    - Snapshot cold-class read fees on Coldline and Nearline.
12. **The Snapshot cold-class switch condition is the worksheet line `snapshot_cold_crossover_qps`** (D15; REQ-X10-15): ≈ 275 QPS on price book v2 by `70_X10`'s arithmetic. *Amends ADR-007's revisit trigger:* "exceeds about 320 QPS, the `24_E1` D8 storage-class crossover" becomes "exceeds `H:snapshot_cold_crossover_qps` (Coldline → Nearline at the pinned price book)".

## Consequences

- **Good:**
  - Every crawl and platform GAP that O4/O5 deferred to O6 now has a normative answer, or a named owner (X9, X11, the coordinator).
  - The cell topology keeps one fencing protocol, and node-loss blast radius falls ≈ 3.25×.
  - Live fetch keeps its deadline under crawl saturation at almost no cost to background (user traffic is ≈ 0.34% of gateway requests at peak).
  - The capability heuristic becomes testable by fixture.
  - Three hook rows close the register's coverage.
  - The worksheet gains the lines that §V.3, §VI.5, §II.6 and §X.5 were citing as note values.
- **Bad:**
  - 39 cells fragment connections to third-party subresource hosts, which means more TLS work. ADR-004's 6 ms per-request trigger watches it.
  - Lite's slack falls to 3 ms.
  - The broad token-named keys in SP-4 withhold demand-only admission from some benign URLs.
  - Deadline-advanced compaction adds 1–4% of segment writes.
- **Measured later:**
  - the CDN-detector thresholds (OQ-X10-1);
  - the content-cache hit latency for lite (OQ-X10-2);
  - `snapshot_qps` (still hypothetical).

## Alternatives considered

- **Topology:**
  - host_key-sharded gateway nodes inside a cell (a second fencing level, and a network hop per permit);
  - larger cell nodes (no GCP shape read in `65_X6` fits ≈ 530 vCPU; larger blast radius);
  - a shared subresource gateway pool (breaks REQ-C4-12 and the single per-host account).
- **Live priority:** rely on the ≈ 1% mean share (fails at saturation); a separate user gateway fleet (breaks INV-31); weighted fair queueing (a weight tuned on nothing).
- **Templates:** static-first always (wastes an attempt and adds a render hop); inherit the linking page's template (wrong by construction); host-level policy only (over-renders mixed hosts).
- **429s:** per-host only (misses zone-wide limits and is silent on CDN throttles); a CDN group budget (throttles unrelated customers); address-scoped signals (meaningless on anycast).
- **Capability estimator:** a fixed per-character Shannon limit (capped by log₂ n for short tokens); length × alphabet with no gates (slugs fire); a learned classifier (HD-9).
- **Cursor cap:** a flat per-tenant number (ignores the plan); per job only (leaks unbounded); reservation at admission (wastes slots).
- **Unknown packages:** silent drop (violates INV-8); an error (fails legitimate internal or new packages); near-name suggestions (a typosquat steering vector).
- **Lite budget:** fold content into retrieve (hides the stage REQ-A4-03 asks for); lower hydrate (changes a v3 value nothing forces); a RAM rerank head (≈ 2.6 TB per replica, kept as the switch).

## Revisit trigger

- K2 measures subresource CPU above 6 ms per request or per-cell gateway CPU above `cpu_util` at peak (re-size the cell count), or a mega-domain's skew alarms more than weekly at 39 cells.
- Any priority inversion pages in production, or user-class gateway wait p99 stays above 100 ms with background paused.
- The template-prediction miss rate passes 5% on more than 1% of predicting shapes, or saved static attempts fall below the renders wasted on mispredictions.
- The CDN detector freezes raises for more than 24 h on any network, or never trips while K3 receives CDN complaints.
- A C1-FD-7 incident (a capability URL admitted through demand) occurs, or the K1 firing share on GC-2 URLs exceeds 5%.
- A tenant reaches `CURSOR_LIMIT_REACHED` while it has no leaked cursors (the cap is too tight for its plan).
- `lite_content_stage_ms` p50 exceeds 8 ms, or the K1 lite slice fails its non-inferiority bound against a full-content replay.
- Measured `snapshot_qps` comes within 20% of `H:snapshot_cold_crossover_qps`.

- **Amended by:** ADR-080 (item 17; Q-47(9)): items 1, 4, 5, 9 and 10 are ratified defaults (42 single-node crawl cells; a CDN 429 detector that only freezes raises; `share-patterns@1`; plan-scaled KE cursor caps; 3 ms `lite` slack); their thresholds stay PROPOSED until K2 or K4 measures them.
