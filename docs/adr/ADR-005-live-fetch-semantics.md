# ADR-005: Live-fetch (C6) semantics: `maxAgeHours: 0` reuse, 304 handling, the user-rate default, the read-region partition floor, the user-fetch dedup text and region-local host admission

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** INV-38, INV-39, INV-10, INV-165; REQ-B1-19; REQ-C6-03, REQ-C6-04, REQ-C6-09, REQ-C6-11, REQ-C6-12, REQ-C6-14, REQ-C6-18, REQ-C6-19; REQ-C3-07; REQ-C4-04, REQ-C4-14. Items: CF-023, OQ-098, Y3-X12, OQ-099, Y3-X8, CF-031 (alias OQ-034). Ratifies CF-066.
- **Spec:** Part IV (C6 on-demand fetch; C4 outcome record); Part I (the Contents freshness contract text, B1 D10 and REQ-B1-19)

## Context

Six statements about live fetch disagree in wording or in numbers.

- **`maxAgeHours: 0` (CF-023).** CL-020 and HLD v1 hop O1 (`Y2` §4.3: "coalesced on (URL, fetch profile) within 60 s") call the 60 s rule "coalescing". Exa's documentation establishes only reuse: a request "can return the same copy" (`03_A3` F15; `07_A2` F7; `20_C6` F1). Coalescing is a mechanism C6 chose (`20_C6` D2).
- **304 under `0` (OQ-098).** `20_C6` D5 lets a 304 satisfy `0` only on hosts whose validator reliability is ≥ 0.99, and returns it as a q-candidate.
- **The user rate (Y3-X12; CF-186).** `20_C6` N9, N10 and D8 assume a fixed 1 fetch/s user rate: ten URLs on one host finish within `T` = 10 s, and about 10 subpages fit per host. `17_C3` D5 sets `user_rate_max = min(0.5 × cap_rate, 1 / crawl_delay_user)` with r₀ = 1/s, so the default host gives users 0.5/s. On C6's own formula, `user tokens + user_rate × (T − fetch)` is then about 1–2 + 0.5 × 8, or about 5–6 (Y3 §9.3 arithmetic).
- **The read-region partition floor (OQ-099).** `20_C6` D10 falls back to 25% of a host's limit, with one outstanding request, when a read region cannot reach the home lease service. It is returned as a q-candidate.
- **The dedup key (Y3-X8).** CT-092 `FetchOutcome` registers "dedup `(url_key, profile, g)`". CF-066 resolved the user-fetch key to `(url_key, profile, flight_id)`, since one flight serves many requests. `20_C6` D6 still takes `g` from the owner vbucket for ordering.
- **Host admission across regions (CF-031, OQ-034).** The imported prior design had home-region-only host admission. `04_A4` F18 shows region-local live egress. Both cannot be the authority.

## Decision

**D1. `maxAgeHours: 0` is a reuse bound; coalescing is a mechanism (closes CF-023).**
- **Contract** (amends HLD v1 hop O1 and REQ-B1-19's wording): a `0` result has `t_fetch ≥ t_req − 60 s` (INV-39). A copy fetched within the last 60 s for the same `(url_key, profile)` may be returned to any caller of that profile.
- **Mechanism** (C6, not contract): a live-path request joins an in-flight flight of its key, and the 60 s recent-live tier answers repeats (`20_C6` D2, D3). Neither is promised to clients. Neither ever crosses regions, retention classes or tenant scopes (REQ-C6-03).
- CL-020 is reworded at fold to "reused within 60 s" (`07_A2` F7's proposal).

**D2. A 304 may satisfy `0` on validator-reliable hosts only (closes OQ-098).**
- When a head `c` exists but is too old, the `user_page` permit carries `c`'s validators (`20_C6` D5).
- For `maxAgeHours: 0`, validators are sent only to hosts whose measured validator reliability is ≥ 0.99. Reliability is the share of 304s that a later full fetch confirms by an unchanged decoded-body digest (ADR-001 D2), measured by C2/C4. Other hosts get an unconditional GET. For `N > 0`, validators are always sent.
- A 304 commits a validation observation (`validation_of = c.obs_id`, no payload, `t_fetch` = the validation instant) under ADR-002's write-back rules. The response returns `c`'s bytes with `observedAt` = the validation instant and `source: crawled`. INV-39 holds, because `t_fetch` is the validation instant.
- Under ZDR the same rule applies, but nothing is committed (ADR-002).

**D3. The user rate follows C3, and C6's numbers are restated (closes Y3-X12; ratifies CF-186 from C6's side).**
- `user_rate_max = min(0.5 × cap_rate, 1 / crawl_delay_user)`, floored at 0.1/s where `cap_rate` allows. A user request always finds the reserved token at once (`user_reserve_tokens` = 1). The user identity never raises `cap_rate` or `cap_concurrency` (`17_C3` D5; REQ-C3-07).
- Restated defaults at an unlearned host (`cap_rate` = r₀ = 1/s, user rate 0.5/s, burst 1–2, `T` = 10 s, fetch about 2 s):
  - live subpages per host within `T` ≈ 1–2 + 0.5 × 8 ≈ **5–6** (was about 10). At `T` = 30 s it is about 15;
  - ten named URLs on one host: URLs past about the fifth are predicted to miss `T`, and predictive admission (`20_C6` D4; REQ-C6-09) fails them fast with `CRAWL_LIVECRAWL_TIMEOUT`, or returns the stale copy under `N > 0`. Each one is disclosed per URL.
- Hosts that AIMD has raised get proportionally more. At the `default` class ceiling of 4/s the user share is 2/s, and the ten-URL case finishes within `T`.
- The subpage clamp keeps using the existing `CLAMPED_VALUE` disclosure (`20_C6` D8; `17_C3` §12 Δ8). C6's N9 and N10 figures are restated in Part IV from these values. The proposed `subpages_per_req` row becomes an effective 5–6 at default hosts (DI delta to ADR-054).

**D4. Read-region host admission is lease-bounded, with a 25% partition floor (closes CF-031 and OQ-099).**
- The home owner cell stays the single authority for every host's budget (HD-11 shared accounting).
- Each read region's gateways lease a per-host user sub-budget from it as expiring tokens of kind `user_region` (CT-334, ≤ 10 s TTL; `17_C3` D8; `20_C6` D10). The overshoot is bounded by the outstanding lease.
- If the home lease service is unreachable, the region falls back to a static floor: ≤ 25% of the host's user limit, and ≤ 1 outstanding request per host. The worst-case overshoot is ≤ 25% of the limit per read region, and it is stated in advance.
- K2 reports floor-mode time per region (REQ-C6-18).
- Live fetches are never routed to the home region for egress, because a request executes in one region (INV-10 as amended by ADR-074), and they are never coalesced across regions.

**D5. One dedup-key text for CT-092 and CT-074 (closes Y3-X8; ratifies CF-066).** The observation dedup key is chosen by actor:

| Actor | Dedup key | Ordering stamp |
|---|---|---|
| crawler (background, render, robots, sitemap, feed) | `(url_key, profile, g)`, with `g = (assignment epoch, seq)` reserved at permit minting (REQ-C4-04) | `g` |
| user fetch, home-region execution | `(url_key, profile, flight_id)`: one observation per flight, however many requests joined (REQ-C6-12) | `g` from the owner vbucket, for apply order only, never for dedup |
| user fetch, read-region execution | none: nothing reaches the home table (ADR-002) | T6 entries ordered by `(region, gateway_epoch, seq)` |

The CT-092 and CT-074 register text carries this table. `14_B3` D1's user-fetch key `(url_key, profile, request_id)` is superseded.

## Consequences

- The public contract promises only what Exa documents, a 60 s reuse bound. The mechanism can change without a contract change.
- `0` requests on validator-reliable hosts save bytes and origin load. Unreliable hosts keep paying for a full GET, which is the price of never serving a silent stale copy.
- Multi-URL, same-host Contents requests on unlearned hosts fail more URLs fast than C6's draft numbers suggested. The effect shrinks as hosts earn higher rates, it is always disclosed per URL, and it is the cost of a crawler share that the user identity cannot starve.
- A home-region partition degrades second-region live fetch to a stated floor instead of failing it closed.
- A single dedup table replaces two inconsistent texts, so a replayed flight can never commit twice and a crawler retry can never collide with a user flight.

## Alternatives considered

- **Promise coalescing in the contract.** Lost because Exa does not document it, and it would freeze a mechanism into the API.
- **Never send validators for `0`** (`20_C6` D5 option (a)). Lost because it wastes bytes and latency on unchanged pages, and RFC 9111 treats validation as a legitimate refresh.
- **Always trust 304 for `0`.** Lost because origins with static ETags would turn `0` into a silent stale serve.
- **Keep a fixed 1/s user rate.** Lost because the user identity could then take the whole default-host budget and starve the crawler's share (`17_C3` D5).
- **Fail closed on a home-region partition** (`20_C6` D10 option (b)). Lost because it makes second-region Contents unavailable for every uncached URL during a home outage.
- **Route read-region live fetches through the home region.** Lost because it adds a cross-region hop to every second-region live fetch and breaks region-bound execution (INV-10 as amended by ADR-074). Exa's disclosed regional egress (`04_A4` F18) concerns its EU region and is evidence only.

## Revisit trigger

- K2 measures more than 10% of multi-URL same-host Contents requests losing URLs to admission timeouts on hosts below the `default` ceiling. Reconsider the 0.5 share or the user reserve.
- Validator reliability at the 0.99 threshold still lets through more than 0.1% wrong 304s, measured by later digest disagreement.
- Floor-mode time in any read region exceeds 1% of a month.
- Exa documents coalescing semantics, or a different `0` window.
