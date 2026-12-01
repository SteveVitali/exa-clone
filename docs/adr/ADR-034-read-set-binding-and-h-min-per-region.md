# ADR-034: Read-set binding text (14_B3 D4) and `h_min` per region, including second-region behaviour under N−1

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-H2-03, REQ-H2-07, REQ-B3-06, REQ-B1-14, REQ-G5-27, REQ-X1-07, REQ-X1e-02; items CF-178, Y7-X21, OQ-346, Y8-X6
- **Spec:** Part III (consistency and freshness model: read sets and binding); Part VIII (G5 serving directory and activation); Part IX (H2 binding, hedging and admission)

## Context

- **The binding text (CF-178, alias Y7-X21).** `14_B3` D4 binds Search to "the newest release activated **on the serving replica** at admission". A Search execution fans out to ≈ 47 shard groups, each served by independently activating replicas, and hedges land on other replicas. `41_H2` DD3 and D3 made the rule precise for a fan-out: bind the newest `R` that is activated on ≥ h_min replicas of every shard group the plan may touch. `39_G5` D6 implements it in the serving directory (CT-327), with an in-sync set and a derived `R_bind` per shard group. B3's text was left for X2 to clarify.
- **h_min per region (Y8-X6).** h_min = 2 was set "at the design point (3 primary replicas)". HLD v1 §6.2 has five replicas, three primary and **two in the second region** (us-east4 after ADR-074). There, h_min = 2 means every replica must have activated `R` before `R` can be bound. An N−1 event there leaves no release on 2 replicas, so binding stalls. H2's N−1 load arithmetic (T0 nodes 62% → 92%, 97% with hedges) covers only the primary region.
- **Binding below h_min (OQ-346).** `39_G5` D6's failure mode, two of three primary replicas lost, recommends "h = 1 and no hedge target, disclosed internally" and leaves the rule to H2 and X2.
- **Agreement with ADR-016.** 58_X1 X1-G-27 showed that a T2 per-replica structural swap with 3 (second region: 2) replicas passes through states where neither vector generation has h_min in-sync replicas. Swapped replicas also cannot serve the hot window. REQ-X1e-02 requires each switch strategy to state its transition binding rule or to declare and alarm a `degraded` window. The X2 plan (§4 item 4) requires this ADR and ADR-016 to be ratified together.

## Decision

1. **B3 D4's Search row reads:** *`R` is the newest release that, for every shard group and component the plan may touch, is **bindable** on at least `h_target` in-sync replicas in the request's region, as recorded by the serving directory (CT-327; the replica-set binding rule of `41_H2` DD3).* A replica is **bindable** for `R` when:
   - it has activated `R`; and
   - every view the plan may probe, at the vector-view generation that the region's model selection names, is resident and verified on it (INV-161 read per region and per bindable view; INV-G5-a).

   Binding still happens once, at admission (REQ-H2-03). Contents, cursor, job and pin rows of D4 are unchanged.
2. **h_min is per region, and the binding target is clamped by health:**

   `h_target(region, group) = min(h_min(region), n_healthy_bindable(group))`, with a floor of 1.

   - h_min(primary) = 2 (3 replicas) and h_min(secondary) = 2 (2 replicas).
   - In a healthy second region, a new release becomes bindable once both second-region replicas have activated it. Until then the second region binds `R−1`, so its staleness rises by at most the activation lag, which the existing alarm bounds (p99 ≤ 60 s; `14_B3` D6).
   - The worksheet's `h_min` row (`39_G5`, from `41_H2`) gains a region column. That is a DI delta to ADR-054.
3. **Below h_min, bind degraded and never stall (OQ-346).**
   - When a shard group has fewer than h_min healthy bindable replicas, the directory marks it `degraded`. This covers second-region N−1, two of three primary replicas lost, and the transition windows of item 5.
   - H2 binds with `h_target = n_healthy_bindable` (≥ 1). The group then has **no hedge target**, so its share of the hedge budget is unused.
   - The event is disclosed **internally**: a `binding_degraded{group, h}` span attribute (CT-225), the directory state, and a K2 alarm on duration and on the share of executions affected. The read-set token records the degraded binding for audit and replay, as ADR-016 item 3 requires. The token is opaque, so this is not the client-facing disclosure.
   - On the wire it is disclosed only through its effects. A shard that then misses its sub-deadline yields `PARTIAL_RESULTS{shard_timeout}`, which is already disclosed (INV-8). Binding below h_min changes neither the results' version nor the read mode, so no new notice code is added.
   - A group with **zero** bindable replicas in the region counts as missing coverage (`PARTIAL_RESULTS{shard_failed}`). It is never served from another region (INV-10) and never re-bound to another release (INV-8).
4. **Second-region capacity under N−1 is a sizing question, not a binding question.**
   - With one second-region replica left, that node carries the region's whole shard load. That exceeds `13_B2` §4.7's two-replica CPU floor at peak.
   - H2's adaptive limiter sheds in `11_B1` D7's order (batch → deep → auto → lite). No team is pinned (ADR-074), so the front door may also steer the second region's affinity traffic to the primary, within the primary's headroom (OQ-374).
   - The replica count is ADR-056's posture: `min_replicas_secondary` stays at 2, and lever #7 is blocked.
   - K2 adds the second-region N−1 T0 load figure, which feeds ADR-054 as a DI delta. Whether a third second-region group is ever needed stays with K2/G5's headroom question (OQ-374) under ADR-056. The binding rule stays as written either way.
5. **The transition binding rule agrees with ADR-016.** ADR-016 item 3 is read as the special case of item 1 for structural transitions:
   - **Binding unit.** H2 binds one `R` and one model set `M`. `M` comes from the region's fenced `model_set_target[r]` cohort pointer in the serving directory.
   - **Bindable.** A replica is bindable for `(R, M)` when it has activated `R` for `M` and every view that `M` binds is resident and verified on it (item 1).
   - **Hedges and retries** go only to replicas whose view profile serves the bound `M`. A request whose shard finds no such replica counts the shard as missing coverage. It is never re-bound (INV-8).
   - **Rule T** (ADR-016) is the plan of record for a planned transition: every model set bound in the region during the last hot window stays servable on ≥ h_min(r) bindable replicas. Surge replica groups make this hold: `s(r) = max(0, 2·h_min(r) − N(r))`. With this ADR's h_min(secondary) = 2 that is s = 1 in the primary region and s = 2 in the second region.
   - **Fallback.** The health clamp of items 2 and 3 applies automatically to **unplanned** health events. During a **planned** transition it applies only as ADR-016's approved `degraded` fallback: at most one hot window per swap, with an approval recorded on CT-157.

   The two ADRs agree on four conditions, which the reduced-scale rehearsal (REQ-X1-07) tests:
   - **C1.** No request binds `(R, M)` while a touched group has zero resident replicas serving `M`.
   - **C2.** `h < h_min(r)` occurs only inside a declared, alarmed degraded state.
   - **C3.** The read-set token names `M` (CT-065), because one release may carry two bindable model sets.
   - **C4.** A replica drops a model set's views only after the region's last binding of that model set is older than the hot window (900 s; ADR-016 Rule T; INV-164).

   ADR-016 and this ADR are ratified together. A change to either one's predicate amends both.
6. **Unchanged.**
   - A shard that answers `RELEASE_NOT_LOADED` is never silently re-bound. The executor tries another bindable replica or counts missing coverage (`41_H2` DD3).
   - The hot binding window stays 900 s.
   - Pins outside the window go to the cold path at deep criticality.
   - A trace audit asserts one `R` and one `K` per trace (REQ-B3-06).

## Consequences

- **Good.**
  - B3's frozen text now describes what G5 and H2 actually do, so INV-11 holds under independent activation, under second-region N−1 and through a T2 swap.
  - Binding never stalls. Every degraded state is visible to operators, and visible to clients exactly when it changes what they receive.
  - ADR-016's transition rule and this ADR's general rule share one predicate, plus four conditions that make the transition testable (REQ-X1-07's rehearsal: "no request binds below h_min without disclosure").
- **Bad.**
  - A healthy second region serves a release about one activation lag older than the primary region, because both second-region replicas must activate first.
  - During second-region N−1 the tail loses its hedge protection, and the partial rate in the second region may rise. The partiality SLO (`41_H2` §5.4) is measured per region, so it pages.
  - h_min(secondary) = 2 keeps ADR-016's second-region surge requirement at two groups per changed tier.
- **Text amended (the coordinator folds):** `14_B3` D4 Search row; `41_H2` D3 and REQ-H2-03 ("h_min(region)", plus the degraded clause; ADR-016 also amends REQ-H2-03 for `M`); `39_G5` D6 failure mode (now ruled); CT-225 (`binding_degraded`); CT-327 (per-region `h_min`, `degraded` state); worksheet `h_min` per region (ADR-054).

## Alternatives considered

- **B3's literal per-replica rule** (bind the serving replica's newest). Rejected: hedges lose a valid target during activation skew (`39_G5` D6 option a; `41_H2` D3).
- **Region-wide two-phase activation.** Rejected: the slowest of ≈ 165 primary nodes would set the region's activation time (`39_G5` D6 option b).
- **h_min(secondary) = 1 permanently.** Rejected: in a healthy second region, hedges would routinely land on a replica that lacks `R`, which turns the hedging benefit (≈ 62.6% → ≈ 91–98% of executions on time) into partial results. It would also lower ADR-016's second-region surge need (s(secondary) = 0), but only by giving up hedge protection on every transition.
- **Stall binding below h_min, serving `R−1` until h_min is restored.** Rejected: with one of two second-region replicas down, no release is on two replicas, so "serve `R−1`" is also unbindable. The region would stop serving.
- **A wire notice for degraded binding.** Rejected: the results' version and semantics are unchanged. A notice would fire for hours on every second-region N−1 and teach models to ignore notices (`11_B1` D15's failure mode). Effects that matter are already disclosed as `PARTIAL_RESULTS`.

## Revisit trigger

- K2 measures second-region N−1 at peak above 90% CPU on the surviving replica. A third second-region replica group or steering is then proposed as a new ADR against ADR-056.
- ADR-016's transition predicate changes, or surge capacity proves unobtainable often enough that the degraded fallback becomes routine.
- The serving region count or the per-region replica count changes.
- Degraded binding exceeds 0.1% of executions per region per day outside declared migrations.

- **Amended by:** ADR-077 (X9, tenant-private corpora): the read set gains `TC: {corpus_id -> v}`, bound per corpus at admission by this ADR's rule; corpus versions are not pinnable beyond the hot window.
