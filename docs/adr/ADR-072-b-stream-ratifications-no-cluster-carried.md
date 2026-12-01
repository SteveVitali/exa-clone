# ADR-072: B-stream ratifications that no cluster carried: a newer head copy as a disclosed content replacement on Search (CF-067), and HIPAA's omitted freshness as cache-only (CF-068)

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2 (consolidation)
- **Requirement ids:** REQ-X2-84, REQ-X2-85; REQ-C6-02; REQ-B1-19; REQ-B3-14; INV-4, INV-10, INV-11, INV-39
- **Spec:** Part I (Contents and Search freshness contract, `11_B1` D10); Part III (consistency model, `14_B3` D7); Part IV (C6 on-demand fetch); `docs/design/59_X2_contract-reconciliation.md` §3.4

## Context

**Reconciles:** CF-067 and CF-068. Consolidator decision: the X2 coverage check (59_X2 §3.1) found them, and no cluster listed them.

Both rows are `resolved` in the conflicts register, so the X2 plan's item rule (every CF row whose status does not begin with `resolved`) did not select them. But their "resolved by" cells ask a frozen B row to ratify the resolution: "20_C6 (B3 to ratify)" and "20_C6 (B1 to ratify)". B3 and B1 are done, and their decisions are part of the HLD v1 frame (Q-38). No later row will ratify them, so X2 has to. The sibling rows CF-065 and CF-066 were ratified by ADR-003 and ADR-005 D5.

1. **CF-067** (`14_B3` D7 vs `20_C6` D3; `20_C6` CF-C6-3). `14_B3` D7 says Search's age test uses the indexed observation, and that a live fetch replaces content. `20_C6`'s Search walkthrough (a `maxAgeHours: 1` request on `auto`) adds a step: for a top result whose indexed copy is too old, C6's `Resolve` (CT-104) first checks whether the URL's content head holds a newer admissible copy that meets the bound, and serves that copy instead of fetching. It calls this "a content replacement like a live fetch, disclosed by `observedAt`". Three later ADRs touch the same step:
   - ADR-001 D1: the content head is per primary representation, and Search hydration otherwise reads the observation that the bound release indexed;
   - ADR-002: what a user fetch may write back, and from which region;
   - ADR-037 item 9: age is `now − t_seen`, with `t_seen = max(t_fetch, t_verified)`, and `extended` `observedAt` reports `t_seen`.
   None of them states the head-copy step.
2. **CF-068** (`11_B1` D10 row 17 vs Exa's HIPAA page; `20_C6` F4, CF-C6-4). Exa documents HIPAA mode as "cached retrieval only". It lists "omit freshness fields, or set `maxAgeHours: -1` on `/contents`" as compatible, and freshness settings that need a live fetch (`maxAgeHours: 0` or a positive value) and `summary` as rejected (E2, `20_C6` F4, retrieved 2026-11-29). `11_B1` D10 row 17 rejects only explicit live options, so under it an omitted `maxAgeHours` could still fall through to a live fetch on a cache miss. REQ-C6-02 already carries the fix ("an omitted `maxAgeHours` on `/contents` behaves as `-1`"), but the B1 row it amends was never ratified.

## Decision

**1. CF-067: ratified, as one rule with four conditions.** When the age test fails for a Search result, C6 `Resolve` may serve the URL's current content head instead of fetching live. All four conditions must hold:
   - **(a) Age.** The head meets the request's bound under ADR-037 item 9's age rule (`now − t_seen ≤ maxAgeHours`).
   - **(b) Admissibility.** The head is admissible under ADR-001 D1: the primary representation, not suppressed, not noindex, not a requester-only result, and, for a user-fetch observation, `shared_head = true` under ADR-002. The hydration deny check (INV-4) runs on it as on any served copy.
   - **(c) Region.** The head is readable in the request's region. A request never reads another region's copy (INV-10, region-bound execution, as amended by ADR-074). If the head is not readable locally, C6 fetches live under ADR-005 D4.
   - **(d) Disclosure.** It is disclosed with the values `11_B1` D10 already has for a stored copy: `compat` `source: cached`; `extended` `contentOrigin: index_cache` and `observedAt` = the head's `t_seen` (CT-244), which differs from the indexed observation's time and so shows the replacement. Text and highlights are computed from the replacement's content record. No new wire value is needed.

   Ranking never changes (B1 D9): the replacement is content, not ranking. INV-11 therefore needs no new exception. The replacement is the same disclosed content exception that `14_B3` D7 already grants to a live fetch. `14_B3` D7 is amended to read: "a live fetch, or a newer admissible content-head copy that meets the bound, replaces content (disclosed)". With no admissible head copy, the walkthrough's later steps are unchanged: a live fetch, then `STALE_CONTENT` with the indexed content if the fetch fails.

**2. CF-068: ratified.** Under the HIPAA-like profile (CT-053, C3), an omitted `maxAgeHours` on `/contents` behaves as `-1`. A cache miss returns the per-URL status `CONTENT_NOT_CACHED` and never falls through to a live fetch. Explicit live options (`0`, a positive value) and `summary` are rejected with 400, as row 17 already says. `11_B1` D10 row 17 is amended to "rejects explicit live options; on `/contents` an omitted freshness field is cache-only (row 9's behaviour)", and REQ-C6-02 stands as written. `/search` needs no change: an omitted `maxAgeHours` is already cache-only there (D10 row 3).

## Consequences

- Search requests with a tight `maxAgeHours` save a live fetch whenever the crawler or another user fetch has already refreshed the page, and the caller sees the true observation time.
- No wire change: the replacement reuses `source: cached` and `contentOrigin: index_cache`, and `observedAt` carries the difference (INV-18 unaffected).
- A HIPAA request can never cause an egress fetch, whatever its fields say. This matches "cached retrieval only" and Exa's "Exa does not persist PHI".
- Two frozen B rows (`14_B3` D7, `11_B1` D10 row 17) take one-line amendments in their spec Parts. Notes stay frozen.

## Alternatives considered

- **Leave both rows as `resolved` and let O2 draft from the C6 note.** Rejected: Part III and Part I would then carry B text that contradicts Part IV, and the walk that exercises Search freshness (58_X1 walk a) would read two rules.
- **CF-067: always fetch live when the indexed copy fails the test** (B3 D7 literally). Rejected: it pays origin load and latency for bytes that are already stored and newer, and the contract never promised a fetch, only a bound.
- **CF-067: let the head copy change ranking.** Rejected: it breaks B1 D9 and INV-11. Ranking reads the bound release only.
- **CF-068: keep B1's literal row 17 and treat an omitted field as the default live fallback.** Rejected: it contradicts Exa's documented HIPAA contract and allows egress fetches in a profile that forbids them.

## Revisit trigger

- A Q-12 probe, or a change to Exa's documentation, shows HIPAA mode treating an omitted freshness field differently on `/contents` or `/search`.
- K2 finds Search results whose `observedAt` disagrees with the copy actually served (a head-copy replacement reported with the indexed time, or the reverse) above 0.1% of replaced results. That would be a disclosure bug.
- The observation layer stops replicating content heads to read regions, so condition (c) would send every regional request to a live fetch.

- **Amended by:** ADR-081 (item 2; Q-51): the Q-12 probe in the revisit trigger runs only with the reference provider's written permission.
