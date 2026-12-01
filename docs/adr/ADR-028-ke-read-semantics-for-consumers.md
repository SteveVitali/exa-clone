# ADR-028: KE read semantics for consumers: `K = (ts, D)`, the `K_floor` horizon, HLD KE wording, redirect closure, suppressed supports, closure postings, home loss, the entity namespace, and I3's use of F4/F5

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-F5-02, REQ-F5-05, REQ-F5-06, REQ-F5-07, REQ-F5-18, REQ-F5-26, REQ-F5-27, REQ-F1-12, REQ-K2-23, REQ-X1-09, REQ-B3-08; INV-4, INV-8, INV-9, INV-11, INV-15, INV-75, INV-92, INV-98, INV-100
- **Spec:** Part VII (Knowledge Engine: F5 query serving); Part III (architecture: HLD v2 KE box, consistency and freshness model, contracts map); Part I (entity namespace in the product contracts); Part X (Websets Stage 0)

## Context

`33_F5` was written after the B-stream froze its consistency model, and before `31_F3`, `32_F4` and `48_I3` had read it. It and the notes around it propose nine refinements of frozen text. Each comes with a recommended resolution, and the coordinator adoption table already lists most of them (`Y6` §9.2):

| # | Item | Between | Proposal |
|---|---|---|---|
| a | CF-114, OQ-210 | `14_B3` D4 (K = a timestamp, or base + ts) vs `33_F5` D5 (K = (ts, D)) | extend CT-065 and CT-066 |
| b | CF-115, OQ-210 | `14_B3` D10's GC horizon `min(oldest cursor K, now − MVCC window)` vs `33_F5` §7.4 | `K_floor` also holds hot releases' `K_R` |
| c | Y6-X6, CF-116 | HLD v1 (`Y2` §4.1 "per-backend watermarks"; §7 "`t_safe(B) = min w_b` over the backends"; §6.2 "3 backends × 4 shards") vs `33_F5` D3–D5 | co-located partitions: one watermark per partition-replica, and one RPC per partition per round |
| d | Y6-X4 (OQ-190) | `31_F3` D6 (every plan applies the redirect closure) vs `33_F5` §4.1–§4.2 (only `Ids` → survivor; no redirect table placed) | F5 places a redirect table and applies the closure everywhere |
| e | CF-110 | `33_F5` D2 (all supports suppressed → unknown) vs `32_F4` D6.6 (a fragile statement with **any** suppressed support → unknown) | adopt F4's rule; 58_X1 confirmed it on the takedown walk |
| f | CF-113 | `29_F1` §8 (closure is a query-time operator) vs `33_F5` D9 closure postings | allow them as rebuildable projections, not claims |
| g | CF-192 | `33_F5` F5-F12 (fail loud when `now − K_R` exceeds the floor) vs home-region loss (`53_K2` CF-K2-2) | measure against replicated versions in FROZEN mode (`53_K2` D10) |
| h | CF-099, OQ-170 | `11_B1` D13 `{entityHost}/<type>/<opaque id>` vs `29_F1` D6 (types can be corrected) | the namespace is frozen at minting |
| i | Y9-X18 | `48_I3` DD2 and OQ-278 (written before F4/F5) vs `32_F4` D6.7 and `33_F5` D2 | check I3's Stage 0 against the F notes |

58_X1 applied (a) on walks b, d and e, and (e) on walk d (CF-114, CF-110 status notes). It also found that `K_floor` is squeezed from two sides, by a frozen `ke_cut` and by open cursors, and asked for one `K_floor` budget (F6; REQ-X1-09). ADR-026 removes the first squeeze. None of these items changes a public contract: the read-set token is opaque (CT-065).

## Decision

**(a) The KE version is `K = (ts, D)`** (adopts CF-114 and OQ-210; refines `14_B3` D4).
- `D` names the active projection definitions: the entity-vector encoder generation, the alias normaliser and the closure rules (`33_F5` §4.3).
- CT-065's `K` field and CT-066's `ke_cut` both carry `(ts, D)` (ADR-026 point 8).
- A plan never mixes `D` values. A request whose model set implies a `D` the bound replica lacks routes to the blue/green replica that holds it, or the KE branch is skipped with `generator_skipped` (`33_F5` F5-F11).
- Two replicas on different bases of the **same** `D` serve identical results at the same `ts` (INV-75).

**(b) One `K_floor` horizon and one budget** (adopts CF-115 and OQ-210; replaces `14_B3` D10's GC-horizon sentence; meets REQ-X1-09).

`K_floor = min( K_ref − MVCC window (≈ 1 h), oldest K_R among releases inside the region's hot binding window, oldest live timestamp-pinned cursor or job pin )`

- `K_ref` is `now`, except in FROZEN mode (point g).
- One budget covers the three terms. The fine-grained delta is ≈ 5.8 GB per replica per hour. The collapsed delta is ≤ 69 GB per replica at a 12 h base cadence (`33_F5` N9).
- An alarm fires when `now − K_floor > 45 min`, before any KE join fails loud. A second alarm fires at 80% of the delta budget. Both page F5 and name the term that holds the floor (release, cursor or job).
- Timestamp pins stay capped at the MVCC window (`14_B3` D10).
- A cursor holds `K_floor` only through a timestamp pin. Base pins read retained bases, and frozen ranked lists cost memory (≈ 6.4 GB per region, `33_F5` N17), not delta retention (`33_F5` D10).
- Releasing cursors on job cancel is ADR-044's (X1-G-53).

**(c) HLD v1 → v2 wording for the KE box, §6.2 and §7** (Y6-X6, CF-116). The shape is unchanged (`Y6` §4.4). The text becomes:
- **§4.1 KE box.** "F5 commit oracle · one watermark per partition-replica · `t_safe(scope)` · snapshot promotion and staged-load activation (CT-067, refined by CT-205 and CT-206)".
- **§7, KE publication.** "`t_safe(scope) = min over the partitions in the plan's declared scope of (max over replicas of w)`. A partition reached outside the declared scope is waited on for ≤ 50 ms, then the branch fails with `backend_lag`" (`33_F5` D5; REQ-F5-06).
- **§6.2.** "Co-located entity partitions: one RPC per partition per round. A C0–C2 type scan touches ≤ 4 partitions, and a point read 1."
- **§12.2.** The longer version's "the minimum watermark of the exact backends" is reworded to match §7.
- **The worksheet.** `ke_backends_touched × ke_shards_touched` (12 per query) is relabelled "partition RPCs per query", and 12 is kept as a conservative upper bound. This is a DI delta to ADR-054 (OQ-218).

**(d) Redirect closure in F5** (Y6-X4; answers the F5 half of OQ-190).
- **The table.** A versioned redirect table `(loser_id, ts_merge, survivor_id)` is replicated to every KE router in a region. It is ≈ 12 GB per router at the design point (`Y6` §6.8), and it moves off the partition nodes (ADR-030).
- **Where it applies.** The router applies the closure at the plan's `t` in four places:
  - `Ids`;
  - after every `Traverse` round, so forward-list objects that point at merged-away ids are canonicalised before the next round;
  - in every projection output;
  - to inbound references in KQ plans and cursors.
- Partition servers' status bitmaps mark merged ids, so a direct read never returns a loser as live.
- **Resolution is at the bound `K` (INV-9).** A pinned read at a `K` before the merge sees the loser as live. The entity-link rows of ADR-027 are canonicalised by the same closure.
- Merges and splits commit through the primary-record 2PC (`33_F5` F5-F8), so the redirect row and the partition changes share `ts_c`.

**(e) Suppressed supports: F4's rule** (adopts CF-110; extends `33_F5` D2).
- A **fragile** statement with **any** suppressed support (checked against `support_sources`) reads `unknown(reason = support_removed)` until F4 recomputes.
- A non-fragile statement keeps its status, and its suppressed citations are dropped.
- A statement whose supports are all suppressed is unknown, which the first rule already implies.
- The check runs at read against the **current** deny epoch, never a pinned one (INV-4).
- The statement store keeps `fragile` and the support index per statement (`33_F5` §4.2).
- The same rule drives the per-field filter on rendered entity pages (ADR-026, ADR-049).
- REQ-F5-26's acceptance gains the fragile case. INV-92 and INV-100 hold as written.

**(f) Closure postings as rebuildable projections** (adopts CF-113; amends `29_F1` §8).
- `29_F1` §8's sentence becomes: "Transitive closure is a query-time semantic. A bounded-depth closure (depth ≤ 8) MAY be materialised as a rebuildable projection (closure postings) for registry predicates flagged `closure(depth)` (OQ-220, F1). It is never a claim or a statement."
- INV-75 holds: closure postings are a function of tables at a cut.
- They are maintained on the correction's commit and checked by a nightly rebuild diff (`33_F5` D9 failure mode).
- Unbounded transitive predicates recurse at query time, with depth caps and cycle detection.

**(g) Home-region loss** (adopts `53_K2` D10 into F5; resolves CF-192). When a region enters FROZEN mode (CT-K2-9):
- `K_ref` becomes the region's newest replicated KE version `K_repl`. This applies to F5's `K_R`-age alarm, the F5-F12 fail-loud rule and the MVCC term of `K_floor`;
- lanes are reported as `frozen`;
- no KE join fails only because the home region is unreachable (REQ-K2-23's acceptance).

This is consistent with the Q-41(f)(2) working default, second-region spillover at 99.9% (ADR-056, as amended by ADR-074).

**(h) Entity namespace frozen at minting** (adopts CF-099 and OQ-170; amends `11_B1` D13).
- Ids are `{entityHost}/<ns>/<opaque>`, and `<ns>` is the public namespace of the primary type at minting (`organization`, `person`, `publication`, `place`, …).
- `<ns>` never changes. A type correction is a revision (`instance_of`, `primary_type`), not a new id, and the namespace is a routing hint. A true conflation is an F3 split (`29_F1` D6; REQ-F1-12).
- How the opaque bits are minted is ADR-022's decision (keyed minting, CF-104).
- `includeDomains: ["{entityHost}/person"]` keeps working (`11_B1` §4.10).

**(i) I3's use of F4 and F5** (Y9-X18; answers OQ-278).
- Websets Stage 0 runs compiled predicates as KQ plans (CT-201) at the job's bound `K`: `t_safe(B_exact)` at admission, or the cursor's `K`.
- It maps F5's rows exactly as `32_F4` D6.7 defines them:
  - `yes` = accepted, best rank and `P_now ≥ τ_p`;
  - `no` only from a scope-complete `NO_VALUE` or a contrary accepted value;
  - everything else is `unknown`, with `unknown_reasons ∈ {disputed, below_threshold, stale, support_removed, quarantined}`, plus `no_coverage` when no statement exists.
- `unknown` becomes `unclear`, never `no` (INV-15; `48_I3` DD2 holds as written).
- **Coverage figures.** The per-attribute coverage figure is published in CT-204 as `coverage(type, pred@v)`: the share of the type's entities with an accepted statement for `pred` at the catalogue's `K`, versioned with the catalogue. Stage 0 uses it to plan which criteria are worth a Stage 0 check, and to report. It never uses coverage to turn unknown into no.
- Re-pin semantics on `CURSOR_VERSION_EXPIRED` stay I3's (OQ-216).

## Consequences

- **Good.**
  - The KE's read contract is stated once, in the KE plane, with no public-contract change.
  - `K_floor` has one owner, one budget and an alarm that fires before joins fail loud.
  - HLD v2 describes the co-located design that F5 actually specifies.
  - Pinned reads before a merge stay correct, and reads after it never return a loser (INV-9).
  - Removal tightens: a fragile fact goes unknown the moment one support is suppressed.
  - A home-region outage no longer turns into second-region KE join failures.
  - I3 and F5 share one yes/no/unknown mapping.
- **Bad.**
  - Routers hold ≈ 12 GB more state each, growing with merges (≈ 120 GB at 10×).
  - The fragile rule raises the unknown rate briefly after a takedown, until F4 recomputes.
  - Closure postings add a projection to maintain and a nightly diff.
  - FROZEN-mode semantics mean that a region serving stale KE data during an outage does not alarm on wall-clock age. The `INDEX_FROZEN` notice discloses it instead (ADR-038 maps the notice).
- **Text amended (applied by their owners from this ADR):**
  - `14_B3` D4 (shape of `K`) and D10 (GC horizon);
  - HLD v1 §4.1, §6.2 and §7 → HLD v2;
  - `33_F5` D2, D5, §7.4 and F5-F12;
  - `29_F1` §8;
  - `11_B1` D13;
  - CT-065, CT-066, CT-204 and CT-205.

## Alternatives considered

- **(a)** Encode `D` implicitly in the model set `M`. Rejected: the KE's alias normaliser and closure rules are not models, and a replica on the wrong `D` would be undetectable.
- **(b)** Keep `14_B3` D10's two-term horizon. Rejected: Search's `K_R` lags by up to L7 (p99 ≤ 60 min) and would fall below the floor (`33_F5` CF-F5-4). Separate budgets per term were also rejected, because one delta store pays for all three.
- **(c)** Keep the HLD wording as a simplification. Rejected: it misstates `t_safe` and makes the sub-request row look 3× worse.
- **(d)** Put redirects on the partition servers. Rejected: a traversal landing on a loser would need an extra round to its partition. A probabilistic filter in front of the table was also rejected: a false positive still needs the table.
- **(e)** Keep F5's all-suppressed rule. Rejected: a fragile fact whose decisive support was withdrawn would stay `yes` until recompute, against INV-92.
- **(f)** Forbid materialised closure. Rejected: deep `located_in` chains would recurse on every geo query.
- **(g)** Let FROZEN regions fail KE joins after the budget. Rejected: an outage that serving survives would become an entity-path outage everywhere.
- **(h)** Re-mint on type change (breaks INV-9), or drop the type from the path (diverges from Exa's URL form and breaks path filters; `29_F1` D6).
- **(i)** Let Stage 0 treat low coverage as `no`. Rejected: this is the "no funding" failure INV-15 forbids.

## Revisit trigger

- The `K_floor` alarm fires more than once a week, or the delta budget is exceeded.
- Router redirect state exceeds 50 GB.
- The rate of fragile reads that go unknown after a takedown exceeds 1% of statements of a predicate family for more than one F4 recompute cycle.
- A closure rebuild diff is non-empty on two consecutive nights.
- A home-region drill (K2-1) shows any KE join failure.
- An Exa entity URL form is observed to change namespace on a type change.

*Amended by ADR-079 (row X11, O6, 2026-11-30): (b) the age alarm excludes the MVCC term, K_floor gains a clipped stalled-partition term and the delta budget gets a value (item 11); (c) gains the in-scope stall ladder (item 3).*
