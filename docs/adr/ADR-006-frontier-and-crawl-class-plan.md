# ADR-006: Frontier and crawl-class plan: never-fetched URLs, robots as a fetch class, one counted-reason enum, CT-074 field placement, demand signals (CT-018/CT-088 vs DocUtilityAggregate) and owner push

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** INV-26, INV-28, INV-29, INV-30, INV-166; REQ-C1-11, REQ-C1-12, REQ-C1-13, REQ-C1-16; REQ-C2-01, REQ-C2-03, REQ-C2-04, REQ-C2-10, REQ-C2-11, REQ-C2-13; REQ-C3-22; REQ-C4-11; REQ-K3-33. Items: X1-G-03 (alias OQ-393), Y3-X14, Y3-X13, OQ-083, OQ-073, OQ-119, OQ-308, Y4-N3, OQ-074.
- **Spec:** Part IV (C1 discovery and frontier, C2 scheduling, the class plan CT-087); Part III (contracts map: CT-018, CT-074, CT-088, CT-089)

## Context

- **Never-fetched URLs (X1-G-03; X1a-G-1).**
  - `15_C1` D9 gives 70% of the 2.5×10⁹/day discovery budget to "ranked new URLs" and hands the ranking to C2.
  - C2's `priority = µ̂/Δ̂` (`16_C2` §4) is undefined before a first observation, and `16_C2` D6 gives no formula for "a new URL's value".
  - Whether a fast-path new URL dispatches as `fresh` or `discovery_new` is also unstated. It decides whether LD2 ≤ 2 min p50 (`15_C1` D11) is reachable and what E4 sheds first at RED, since `discovery_new` is halved first (`27_E4` D7).
- **Robots as a fetch class (Y3-X14).** Robots is a fetch class (`18_C4` D12) at about 579/s, or 0.52% of attempts, with an upper bound of 3,472/s, or 3.1% (`17_C3` N2, N3). Neither the worksheet nor C2's class plan (CT-087) itemises it. CF-053 closed the same gap for polls, which already fill their 5% share of discovery (`15_C1` N14: 1.26×10⁸/day).
- **Counted reasons (Y3-X13).** INV-29 and REQ-C2-03 count T_max misses as `host_unavailable` or `blocked`. `17_C3` D4 counts a blocked host's misses as `host_blocked`, and C3 has five health states (CT-332). One enum should serve both.
- **Field placement (OQ-083).** It is unstated where `crawl_class`, `sched_reason`, the validators and the materiality verdict live relative to CT-074. `24_E1` D3 makes CT-074 a pointer to a committed version range. `27_E4` adds `lane_hint` and a per-commit `lane_mix`.
- **Demand signals (Y4-N3, OQ-119, OQ-073, OQ-308).**
  - `23_D3` proposes `DocUtilityAggregate`: hourly, per `doc_key`, with exposure per tier searched, to correct lite's tier-first bias. It was written treating C2 as absent.
  - CT-088 `ServedDocAggregate` (`16_C2` D8) already lists D3 as a consumer: daily per region, k-gated, fed by H5's impression feed (CT-245).
  - `54_K3` D6 allows `DocUtilityAggregate` at k ≥ 3, excluding ZDR and pinned teams. `54_K3` D5 sets demand-derived URL admission at k ≥ 3.
  - `51_J2` asks whether to accept the demand signal lost to ZDR and k-anonymity (OQ-308).
- **Owner push (OQ-074).** CT-083 is an IndexNow-shaped, extension-tier (C1) intake. Its public surface and any participation in cross-engine URL sharing were left open.

## Decision

**D1. The first fetch of a never-fetched URL (closes X1-G-03 and OQ-393; amends CT-084 and CT-089).**
- **Value.** C2 defines the first-fetch priority from priors alone: `V₀ = µ_prior / Δ_prior`.
  - `µ_prior` comes from D3's host value prior (CT-124), the host's served-document demand and the topic's `DemandGap` (`16_C2` D5).
  - `Δ_prior` is the pooled change-rate prior of the host and template, or of the source class when the host is new (`16_C2` D4).
  - The quantised value is written to `priority` (CT-084), so a never-fetched URL has a defined priority from the moment C2 first schedules it.
- **Order.** Inside the ranked-new share, URLs dispatch by `V₀`. Ties are broken by `best_src_trust`, then `ref_domains_sketch` cardinality, then `ext_prior` (X1a's hedge), so the order is deterministic for a fixed prior snapshot. The 10% exploration share of discovery stays reserved for low-prior and cold domains (`15_C1` D9), so ordering by `V₀` cannot starve them.
- **Class.** Every first fetch dispatches with `crawl_class = discovery_new`, charged to the discovery account.
  - First fetches from the high-trust fast-path source classes (news sitemaps, feeds, WebSub, verified push; `15_C1` D11) also carry `lane_hint = fresh` and `sched_reason = signal`. They draw C2's reserved 5% fresh headroom, still charged to the discovery account (`16_C2` D7; REQ-C2-13).
  - E4's class mapping honours `lane_hint = fresh` before `crawl_class`. LD2 p50 ≤ 2 min is then reachable, and at RED E4 sheds hint-less `discovery_new` work before fast-path first fetches.
  - The E4 class register itself is ruled in ADR-011 and ADR-019. This ADR fixes only the acquisition fields they consume.

**D2. Robots is a named fetch class (closes Y3-X14; amends CT-087 and DI-185).**
- CT-087 gains `robots` as a named sub-class of discovery, beside `poll` (the CF-053 pattern). Its design-point envelope is 5×10⁷ fetches/day, about 579/s, or **2% of the discovery budget** (`17_C3` N1, N2). It is taken from the ranked-new share, so C1 D9's split becomes:
  - hubs, feeds and sitemaps 5%;
  - robots 2%;
  - verified push 5%;
  - re-tests 10%;
  - exploration 10%;
  - ranked new 68%.
- Robots is a prerequisite class. Without a valid verdict nothing on the authority is fetched (INV-166). Its floor is therefore its due work: every robots snapshot past `expires_at` with dispatch pending. In cold starts and failovers it may borrow from the floating pool up to the N3 bound (about 3,472/s), and it never borrows from the `refresh_t0` or hygiene floors. Per-cell failover re-fetches stay capped at 2% of a cell's attempts (`17_C3` D12; REQ-C3-22).
- Robots fetches are in INV-28's population (ADR-004 D2) and are charged to host budgets (`18_C4` D12).

**D3. One counted-reason enum (closes Y3-X13).** `miss_reason` is a closed, additive-only enum. It is carried in CT-084 schedule state and exported by K2. INV-29 (REQ-C2-03), C3's health and limit reasons, and C4's typed non-attempt outcomes (ADR-003 D5) all use it.

| `miss_reason` | Mapped from |
|---|---|
| `host_blocked` | C3 `health = blocked` (403 burst, challenge, 402), or a crawler robots DISALLOW for the URL (`17_C3` D4) |
| `host_unavailable` | C3 `health = unavailable` (DNS, connect or TLS failure bursts) |
| `host_backoff` | C3 `health = backoff` (`Retry-After`) holding past T_max |
| `robots_unknown` | robots state UNKNOWN or `unreachable_hold` (fail-closed, INV-166) |
| `crawl_delay` | `limit_reasons ∋ crawl_delay` and the allowed rate cannot meet T_max (ADR-003 D3) |
| `capacity_limited` | `limit_reasons ∋ class_ceiling`, `group` or `owner`, with a due backlog |

C2's `blocked` becomes `host_blocked`. A T_max miss carrying none of these reasons is a scheduler fault, raised as an alarm rather than counted (INV-29).

**D4. Field placement relative to CT-074 (closes OQ-083).** CT-074 stays a **pointer** message: the committed version range plus the per-commit `lane_mix` (`24_E1` D3; `27_E4`). Every field below is immutable observation-row metadata in the observation table, read through the version log. None is a field of the event.
- **Scheduling fields:** `crawl_class`, `sched_reason`, `lane_hint` and V/Λ at dispatch (REQ-C2-11), copied from the dispatch item (CT-079, CT-089) or the C6 flight. Also `url_provenance` and the robots mode (ADR-003 D6).
- **Validators** (`ETag`, `Last-Modified`): copied from the allow-listed headers into metadata columns, and **projected into the representation head record**. C4 and C6 read them from the head to build conditional requests (REQ-C4-11; ADR-005 D2).
- **Identity and admission fields:** the digest, `dedup_of` and `validation_of` (ADR-001), and the head-admission record (CT-106; ADR-002).
- **The materiality verdict** (identical, cosmetic, material) is **not** acquisition metadata. It is a derived value computed downstream on D1's projection, and it is owned by the processing dataflow (ADR-009). Acquisition contributes only byte-level equality (`dedup_of`).

**D5. Demand signals: one family, one gate (closes Y4-N3, OQ-119, OQ-073, OQ-308; amends CT-018 and CT-088).**
- **The gate.** CT-018 is the family envelope. Every part passes one gate at the regional aggregator:
  - ZDR teams contribute only J1's content-free counters;
  - any read-region execution contributes nothing (ADR-002 D1; no team is pinned, ADR-074);
  - a per-URL or per-document row needs ≥ k = 3 distinct teams, and below k it folds into the host row under the same gate;
  - no query text and no tenant id;
  - aggregates leave a region only as aggregates (data minimisation; ADR-074).
- **One aggregate, two cadences.** `DocUtilityAggregate` is the **hourly projection of CT-088**. CT-088 gains `tier_searched_mask` and `exposures_bucket`, the executions that searched the document's tier, which is the bias correction D3 needs (`23_D3` D11). There is one producer (H5's impression feed CT-245 into the regional aggregator), one gate and one retention (90 days, `16_C2` D8). C2 reads the daily rollup, and D3 reads the hourly partials. It is on by default (`54_K3` D6).
- **Demand-derived URL admission** (OQ-073). A URL learned only from tenant requests enters the shared frontier only when all of these hold:
  - ≥ 3 distinct non-ZDR teams named it, or it was independently discovered;
  - the capability-URL heuristic passes;
  - it is not in the deny set.

  It stays flagged `demand_only` until independent discovery arrives (`15_C1` D7; `54_K3` D5; REQ-K3-33; REQ-C1-13).
- **The lost signal is accepted** (OQ-308). Demand from ZDR traffic and below-k URLs is not recoverable without breaking the gate. Demand from second-region executions is excluded by topology (ADR-002 D1), not by privacy, and can be restored (ADR-074). C2 falls back to priors and topic gaps for those populations (`16_C2` D8), and RK-J2-4 stays the tracked risk.

**D6. Owner push stays extension-tier intake (closes OQ-074).**
- CT-083 is a C1-tier public intake. Verified owners submit URLs in an IndexNow-shaped request. Host control is verified, and submissions are hints only: content always comes from our own fetch (REQ-C1-12), charged to the `push_verify` share.
- Nothing is built at C0.
- Participation in a cross-engine sharing network (forwarding submissions to or from other engines) is not in C1. It would be a new external data flow and needs its own K3 review.

## Consequences

- C2 can schedule every URL from the moment it is admitted. The fast-path news case composes to about 4 min p50 discovery → searchable (X1a). Ordinary new URLs have a deterministic order but no first-fetch SLO, which stays reported-only (`15_C1` D11).
- Ranked-new URLs lose 2 points of share (5×10⁷/day) to robots, which was being spent anyway but not itemised. The worksheet and C2's plan now agree with C4 D12.
- K2 dashboards and C2's T_max audit share one vocabulary. The enum is additive-only, so later C3 health states extend it without breaking INV-29's audit.
- CT-074 consumers read scheduling and validator fields from the observation row. No event schema change is needed to add a field.
- D3 loses nothing by the merge. It keeps its hourly exposure-corrected view, and the system keeps one privacy gate, not two to audit.

## Alternatives considered

- **First fetches as `fresh` for every fast-path class** (X1a's alternative reading). Lost because it charges the fresh lane's headroom without the discovery account and double-counts B2's totals (`16_C2` D7).
- **A single global currency for new and known URLs.** Lost because a new URL's value is an exploration estimate, so a single Λ starves discovery (`16_C2` D6).
- **Robots inside the polls share.** Lost because polls already fill it (`15_C1` N14).
- **Two demand feeds** (CT-088 and a separate `DocUtilityAggregate`). Lost because there would be two gates, two retention rules and two privacy reviews for one population.
- **The materiality verdict on CT-074.** Lost because acquisition cannot compute it without D1's extractor, and putting it there would couple E1's commit path to D-stream versions.

## Revisit trigger

- K1 shows a ranked-new precision drop: the share of first fetches whose document D3 admits falls below 50% of the exploration share's rate. Re-weight `V₀`.
- Robots fetches exceed 3% of attempts for more than a day outside a cold start. Then N1, distinct authorities per day, is mis-estimated.
- An uncounted T_max miss rate above 0.1% of served documents. The enum is missing a reason.
- The operator or K3 wants the second-region or ZDR demand loss closed, for example by replicating the second region's k-gated aggregates home (ADR-074).
- C1-tier owner push is scheduled in X4's build ladder.
