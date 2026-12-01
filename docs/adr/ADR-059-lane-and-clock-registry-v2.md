# ADR-059: Lane and clock registry v2 (INV-7): acquisition lanes and clocks, the KE lane chain L8 → (L9) → L10 → L6 (→ L7), vendor L2, `t_mod`, per-lane SLIs and drills, drill-id prefixes

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-B1-17, REQ-B1-18, REQ-C1-16, REQ-F2-04, REQ-F2-28, REQ-F3-23, REQ-F4-25, REQ-X1-08, REQ-K2-01, REQ-K2-05, REQ-K2-14, REQ-K2-29; INV-7, INV-176
- **Spec:** Part III (consistency and freshness model: the clock registry and lanes, amending `14_B3` D2/D3); Part XII (observability: SLO registry and drill catalogue); Part XIII (drill index)

## Context

**Reconciles:** Y3-X4, Y6-X2, CF-228 (= X1-G-43), OQ-117, X1-G-65 (= OQ-432), Y3-X7. Cluster `frame-capacity-cost`.

Q-38 froze "lanes L0–L7 + removal lanes" and `14_B3` D2's clock registry. W2 rows then added clocks and lanes that are compatible with the frozen set but were never registered:

- **Acquisition (Y3-X4).** `15_C1` D11 adds clock `t_disc` and lanes LD1 (publication → discovered) and LD2 (discovered → first fetch). `16_C2` D7 adds clocks `t_due` and `t_signal` and lane LR1 (signal → refetch). They decompose L0 and precede L1i.
- **Knowledge Engine (Y6-X2).** `30_F2` D2 adds L8 (crawl → KE-committed). `31_F3` D8.6 adds L9 (mention → resolution). `32_F4` D8 adds L10 (claim or identity → statement). "A fact reaches the KE in minutes" is therefore the chain L8 → (L9) → L10 → L6, plus L7 for entity pages. ADR-022 and ADR-023 fix the L9 and L10 semantics and leave registration to this ADR.
- **Vendor L2 has two end events (CF-228, X1-G-43).** `14_B3` D3 ends L2 at `t_act` (web) or `t_ke_vis` (KE). `30_F2` D10's "live L2" ends at `t_ke_commit`, with p99 ≤ 15 min.
- **`t_mod` (OQ-117).** `22_D2` keeps the last *significant* modification as its own clock, separate from `t_pub`, as an `extended` field with precision and source.
- **SLIs and drills (X1-G-65, Y3-X7).** K2's SLO registry has no SLI for L8–L10 or for cancellation: ack p99 ≤ 1 s, abort p99 ≤ 5 s, zero dispatches after a cancel, and work-after-cancel tokens (`45_I4` §0.3). I4's cancel drill 6 is not in the K2 catalogue. Three drill banks (`17_C3`, `18_C4`, `19_C5` §10) reuse the ids FD-1…FD-12 for different drills.

REQ-X1-08 asks for a K2 SLI on every lane on a walk's critical path. INV-7 requires every lane metric to name start event, end event, population, quantile and region.

## Decision

1. **Clock registry v2.** Amend `14_B3` D2 with these physical clocks (UTC, NTP-disciplined, W2 and W3 apply):

   | Clock | Event it stamps | Stamped by | Used for | Public field |
   |---|---|---|---|---|
   | `t_disc` | first discovery of a `url_key`, per source class | C1 | LD1 end, LD2 start | — |
   | `t_due` | planned dispatch time (`next_due`) | C2 | scheduling only; never an SLO start | — |
   | `t_signal` | durable receipt of a change signal (sitemap, feed, push, trusted `Last-Modified`) | C2 | LR1 start | — |
   | `t_mod` | last *significant* modification estimate, with precision and source | D2 | `extended` field; recency priors may use `max(t_pub, t_mod)` | `extended` only |
   | `t_rm_recv` | durable receipt of a removal request | K3 intake | RM0 start | — (internal) |

   - **`t_mod` limits.** `t_mod` never orders anything, never computes `maxAgeHours` (that is `t_fetch`, W2), and never matches a date filter (that is `t_pub`). HTTP `Last-Modified` and sitemap `lastmod` are evidence for `t_mod` only, weighted by per-host accuracy (`22_D2`). B1 owns the `extended` field names (`modifiedDate`, `publishedDatePrecision`, `publishedDateSource`) under REQ-B1-17's clock annotation.
   - **`t_ke_commit` gains a required `kind` label:** `claim | resolution | statement | revision | promotion`. Each KE lane names the kinds at its start and its end.
   - **`t_rm_recv` naming.** If the removal-compliance ADRs name the receipt clock differently, theirs wins and this row aliases it.
2. **Lane registry v2.** Amend `14_B3` D3 with these lanes. Each one is a mergeable histogram per region, with its population and its recorded exclusions.

   | Lane | Start | End | Population | Target (PROPOSED) | Owner of stamps |
   |---|---|---|---|---|---|
   | **LD1** publication → discovered | `t_pub` (trusted) | `t_disc` | URLs with a trusted `t_pub` (news sitemaps, feeds, canaries) | reported | C1 |
   | **LD2** discovered → first fetch | `t_disc` | first `t_fetch` | admitted URLs, by source class | fast-path classes p50 ≤ 2 min, p99 ≤ 15 min; others reported | C1, C4 |
   | **LR1** signal → refetch | `t_signal` | `t_fetch` | signals with learned precision ≥ 0.5 | p50 ≤ 2 min, p99 ≤ 15 min | C2, C4 |
   | **L8** observation → KE claims committed | `t_fetch` (web) or `t_accept` (vendor) | `t_ke_commit{claim}` of the first assertion set containing the observation's claims | new-or-changed documents and vendor records selected for a class, labelled by method | CPU p99 ≤ 10 min; priority LLM p50 ≤ 5 min, p99 ≤ 30 min; background ≤ 24 h (REQ-F2-04); **vendor incremental p99 ≤ 15 min** | F2 |
   | **L9** mention → resolution | `t_ke_commit` of the trigger (ADR-022) | `t_ke_commit{resolution}` (`attach`, `mint`, `nil`) | ER work items, by band | automatic p50 ≤ 30 s, p99 ≤ 5 min; verifier p99 ≤ 30 min; structural p99 ≤ 60 min (REQ-F3-23) | F3 |
   | **L10** input → statement | `t_ke_commit` of the input change (ADR-023) | `t_ke_commit{statement}` (or the no-op decision) | online-lane slot evaluations | p50 ≤ 5 s, p99 ≤ 60 s (REQ-F4-25) | F4 |
   | **RM0** removal receipt → decision | `t_rm_recv` | decision (`t_rm_accept`, or rejection) | removal requests, by basis | automated 0; verified owner ≤ 1 h; legal and erasure ≤ 5 business days target, ≤ one month hard (`54_K3` N10) | K3 |

   L0 is decomposed: L0 = LD1 + LD2 + L1i for new URLs, and LR1 + L1i for updates. The frozen L0–L7, RM1 and RM2 are unchanged.
3. **One definition of vendor L2 (CF-228, X1-G-43).**
   - **L2 stays as `14_B3` D3 defines it:** from `t_accept` of the delivery to `t_act` (web) or `t_ke_vis` (KE). It is the user-visible vendor lane.
   - **F2's "live L2" is renamed** to the vendor class of L8, with target p99 ≤ 15 min to `t_ke_commit{claim}`. For KE-bound vendor records, L2 = L8(vendor) + (L9) + L10 + L6.
   - **Bulk onboarding** (`30_F2` D10, REQ-F2-28) is the admission class `bulk`, measured to snapshot promotion and reported. It has no SLO, and a bulk load must not move L8(vendor) p99.
4. **The KE chain (Y6-X2).**
   - **The chain.** The registered chain is **L8 → (L9) → L10 → L6 (→ L7)**. L9 applies only to new or changed mentions, because already-attached mentions skip ER. L7 applies only to revisions that change a rendered entity page.
   - **No adding quantiles.** Per-segment p99s are never added to quote an end-to-end p99.
   - **End-to-end measurement.** The end-to-end figure is measured on canary facts we control, as the derived, reported lane **L0-KE**: `t_fetch` (or `t_accept`) → `t_ke_vis` in the region. "Reaches it in minutes" is quoted from L0-KE, not composed.
5. **Per-lane SLIs (X1-G-65; REQ-X1-08).**
   - **Freshness SLIs.** K2's SLO registry (CT-352) gains one SLI for each of LD2, LR1, L8 (per class and method), L9 (per band), L10, L0-KE (reported) and RM0 (per basis). Each follows `53_K2` §5.2: the bad event is "beyond the p99 threshold", the SLO is 99%, the p50 is a ticket objective, and none pages except RM0's legal-clock breach.
   - **Cancellation SLIs (`t_job` clock).** Cancel ack p99 ≤ 1 s and abort p99 ≤ 5 s are latency SLIs, and they ticket. Dispatches after the cancel event are a zero-tolerance correctness SLI, and they page. Work-after-cancel tokens is a counter.
   - **Migration state durations.** E5's migration state durations are reported series, not lanes.
   - **The registry rule.** Every lane in registry v2 has a K2 SLI or is explicitly labelled `reported`.
6. **Drills and drill ids (Y3-X7).**
   - **Global form.** The global drill id is `<ROW>-FD-<n>`, where `<ROW>` is the ledger row: `C3-FD-4`, `C4-FD-4` and `C5-FD-4` are three different drills. K2's own catalogue ids `K2-n` are aliased as `K2-FD-n`.
   - **Where drills are listed.** CT-360 (the drill catalogue) keys on the global id. Walk drills and Part XIII cite it.
   - **Cancel drill.** I4's cancel drill 6 enters CT-360 as `I4-FD-6`, run monthly in staging. Its steady-state SLIs are the cancel SLIs above (INV-6, INV-I4-a).
   - **Lane drills.** The lane SLIs of LD2, LR1 and L8 come with the poller-stall and news-spike drills their notes already state (`15_C1`, `16_C2` D6, `30_F2` D2). Those drills are registered under their global ids.
7. **INV-7 wording (amended).** The INV-7 statement gains one clause: "every lane in the registry has a K2 SLI or is labelled `reported`, and `t_ke_commit` carries its transaction kind". Ownership is unchanged: B3 owns the registry text, K2 owns measurement, and each producing row owns its stamps.

## Consequences

- INV-7 and INV-176 hold on walk (b): vendor L2 has one end event, and the KE chain is measured segment by segment and end to end.
- Every clock a note introduced is now registered, so the OpenAPI clock lint (REQ-B1-17) and the metric-catalogue lint have a complete list.
- F2's text is restated against L8 and L0-KE. "Minutes" becomes a measured claim.
- K2 gains seven freshness SLIs and four cancel SLIs. More SLIs mean more dashboard surface, but only RM0 and zero-dispatch-after-cancel page, so the paging load stays small.
- Plane drill ids change form, so existing walk files keep their local ids and §3.6-style maps translate them.

## Alternatives considered

- **Keep F2's "live L2" and rename B3's L2.** Rejected: B3's L2 is the user-visible lane that Search and Contents bind to (`14_B3` D3, per-surface binding), and renaming it would ripple through the frozen frame.
- **One KE lane from fetch to visibility, with no segments.** Rejected: a stalled resolver and a stalled extractor would look the same, which is the diagnosability that `14_B3` D3 split L1c and L1i to keep.
- **Compose the KE chain by adding segment p99s.** Rejected: quantiles do not add (`14_B3` D3, A6-131), and the sum overstates the tail. L0-KE measures it instead.
- **Leave drill ids local.** Rejected: a whole-system drill index (Part XIII) would collide on FD-n.

## Revisit trigger

- A new lane or clock is proposed by any later row.
- An L8, L9 or L10 SLO is breached for 4 consecutive weeks, which means its target or its segmentation is wrong.
- K2 finds an SLI that cannot be measured from the registered stamps.
- B1 changes the `extended` date fields.

- **Amended by:** ADR-077 (X9, tenant-private corpora): lanes LT1 (tenant ingest to retrievable), LT2 (tenant delete to invisible), LT3 (corpus delete to shredded) and clocks `t_tenant_ack`, `t_corpus_act`, `t_tenant_del`.
