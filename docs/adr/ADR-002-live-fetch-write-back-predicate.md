# ADR-002: Live-fetch write-back admission predicate (amends HLD v1 hop O2 and 14_B3 D14) for ZDR and standard tenants, by execution region

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** INV-1, INV-4, INV-10, INV-30, INV-40; REQ-C6-12, REQ-C6-13, REQ-C6-18, REQ-C6-23; REQ-J2-13; REQ-B3-15; REQ-C1-13; REQ-K3-18. Items: CF-050, OQ-072, CF-069, OQ-307, Y3-X2, Y10-X1.
- **Spec:** Part IV (C6 on-demand fetch); Part III (paths and hops, HLD v2 hop O2; regions); Part XI (tenancy)

## Context

The rule for when a live fetch's result enters the shared observation layer is stated three ways.

- **HLD v1 hop O2** (`Y2` §4.3) and `14_B3` D7: write back as an observation, "admitted to the shared head only if public, not tenant-private and not noindex".
- **`14_B3` D14:** region-local live egress "writes observations back to the home region through the observation feed", asynchronously.
- **`20_C6` D6** adds the rest: an observation always, but the shared head only through a nine-condition predicate, and the served index only through independent tracking. C6 also proposes that ZDR writes nothing and that region-pinned tenants write only a region-local cache (`20_C6` D6, D10).
- **`51_J2` D7 and §5.8** remove home write-back for region-pinned tenants (CF-069), citing INV-10 and Exa's "the page contents all stay in the EU" (CL-639). They leave the standard-tenant case "as in `14_B3` D14" (Y10 §9.3 X-1).

The ZDR case was raised by `15_C1` D7 (CF-050) and answered as proposed by `54_K3` D5 ("ZDR live fetches never write back to shared heads", OQ-072). `16_C2` §7.2 reasons from HLD v1's looser predicate ("that fetch becomes the head", so live fetches are bounded near one per N hours). Under C6's predicate that bound holds only for admitted fetches (Y3-X2).

Two facts first decided the standard-tenant question: `51_J2` §5.8 fixed a team's region at creation (Exa's EU region, E2), and `20_C6` D10 concluded that every read-region team was region-pinned. **Q-43(c) withdraws both (ADR-074):** there is no EU region and no team is pinned, and the second region (us-east4) serves unpinned teams by affinity routing. One fact decides the question now: the home region is the single writer of the observation layer (HD-10), and write-back from the second region would add a cross-region write path to fence and replay.

## Decision

**D1. Where a live fetch executes decides whether it can write back.** A live fetch writes to the home observation layer **only when it executes in the home region**. A live fetch executed in a read region never writes to the home observation layer, the home content head, CT-018 or CT-107, whatever the tenant class. That covers every team the front door routes to the second region by affinity, and home-region traffic served there during a region-loss spillover (ADR-056; ADR-074). Its result may fill only the region-local cache T6 under the head's TTL rules, and T6 is an INV-4 enforcement point (`51_J2` D7; `20_C6` D3, D10). This amends `14_B3` D14's "region-local egress … writes observations back to the home region": that clause is deleted.

**D2. Three outcomes per completed flight** (adopts `20_C6` D6, restated as the single predicate).

| Retention / execution | Observation committed | Content head | Signals (CT-107, CT-018) |
|---|---|---|---|
| ZDR (any region) | **none** | none | none |
| Read-region execution (affinity, or spillover) | none in home; T6 only | none in home | none |
| Standard, home-region execution | **always** one, through P-OBS on the user-fetch representation (`dedup_key = (url_key, profile, flight_id)`, ADR-005), asynchronously; the response never waits | only if `shared_head = true` (D3) | stale-miss and live-changed signals, k-gated (ADR-006) |

**ZDR means nothing at all.** There is no observation, no pack record, no head candidate, no demand or stale-miss signal, and no request-linked log line. Host accounting still applies: the request draws the shared host budget in memory (INV-165). Its attempt-log record (CT-095) is content-free, with `host_key`, timings and outcome class but no `url_key`, path or query, so the C6 canary drill (`20_C6` FD-C6-9) finds nothing. C6's optional "admit without linkage" flag (`20_C6` OQ 1) is **not built** at C0.

**D3. The shared-head predicate** (amends HLD v1 hop O2; `14_B3` D7 "Live-fetch write-back"). `shared_head = true` iff **all** of these hold:
1. standard retention, home-region execution (D1);
2. `tenant_scope = public`. Tenant-private corpora never enter shared heads (Q-33);
3. outcome `ok_200`, or a validated 304 (ADR-005);
4. no `X-Robots-Tag: noindex` and no meta noindex, detected inline by D1 and forwarded to the removal fast path (`14_B3` D11 RM1);
5. the **crawler identity's** robots verdict for the URL is ALLOW: `Verdict(crawler, admission, url)` (CT-333). UNKNOWN admits nothing, and C3 schedules the robots fetch asynchronously (`17_C3` §12; ADR-003);
6. not suppressed at the deny epoch current at commit;
7. the quality gate passes: D1 does not classify the page as a challenge, interstitial, login wall, soft-404 or error template;
8. the regression gate passes: if the head is a crawler observation, new text below 20% of the head's length (PROPOSED) waits for a crawler confirmation.

`index_eligible = true` iff `shared_head` holds **and** C1 already tracks the URL through an independent path (crawler discovery, sitemap or feed). Otherwise C6 emits a demand candidate to C1's gate (k ≥ 3 distinct non-ZDR teams, the capability-URL heuristic, not denied; ADR-006). The admission record (CT-106: `actor`, `flight_id`, `shared_head`, `index_eligible`, reasons) is immutable observation metadata (INV-1). A head the predicate refuses still lets the requester see the live result (requester-only, live path only; `20_C6` D2, D3).

HLD v2 hop O2 reads: "C6 → observation layer (home-region execution only): a standard-retention flight commits one observation; it enters the shared head only through the ADR-002 predicate (public, non-ZDR, ok/304, not noindex, crawler robots ALLOW, not suppressed, quality and regression gates), and the index only through independent tracking or C1's demand gate. ZDR writes nothing. Read-region executions fill only the region-local cache. Never re-ranks the triggering request."

**D4. The live-fetch volume bound restated** (amends `16_C2` §7.2's premise). Live fetches per URL are bounded near one per `N` hours **only for URLs whose live result is admitted to the head**. Where the head is refused (crawler robots disallow or unknown, the quality or regression gate, tenant scope, ZDR, read-region execution), each `maxAgeHours` miss is a live fetch. It is still bounded:
- by C6's recent-live tier, at most one fetch per `(url_key, profile)` per 60 s per region (`20_C6` D3);
- per host, by `user_rate_max` (ADR-005);
- per team, by the live quota (CT-108).

C2 counts stale misses only from home-region, non-ZDR traffic (CT-107). It accepts admitted live observations as change samples (`16_C2` D4), and it must not assume a refused URL's live traffic refreshes the head.

## Consequences

- One predicate replaces three texts. INV-40's text gains the ZDR and read-region clauses: "user-fetch content reaches shared heads only through the ADR-002 predicate, never from ZDR traffic or read-region executions".
- **Lost signal, accepted.** ZDR traffic never warms caches, and second-region traffic (≈ 15% at the design point, `region_share_primary`) never feeds the home crawl. The second region's served-set refresh relies on priors, topic gaps and the same teams' demand at home (`16_C2` D8; RK-J2-4). ADR-006 accepts the demand-signal loss (OQ-308).
- Read regions never need write access to the home observation layer. The cross-region write path in `14_B3` D14 disappears. That is one fewer replication flow to fence.
- Robots-refused URLs that agents ask for often keep costing live fetches. K2 should report live fetches per URL among refused-head URLs (REQ-C6-19).

## Alternatives considered

- **HLD v1's literal predicate** (public, not tenant-private, not noindex). Lost because it poisons the shared head with challenge pages, admits pages the crawler's robots rules exclude (against Exa's "ExaUser is not used to determine whether content may appear in Exa search", `20_C6` F3), and turns one tenant's capability URL into shared content (`15_C1` F15).
- **ZDR writes the observation without request linkage** (`20_C6` OQ 1's flag). Lost because the observation still reveals that some ZDR caller fetched that URL at that time, and Exa's ZDR text ("no request or response content is retained … beyond the request's lifetime", `11_B1`) reads against it.
- **Second-region executions write back URL pointers only** (`51_J2` D7 option (b), first posed for pinned tenants). Lost because request URLs are request content (`51_J2` D6).
- **Teams served in the second region keep writing back asynchronously** (`14_B3` D14 as written). Not adopted at C0 (ADR-074): it adds a cross-region write path into the home observation layer, to fence and replay, for ≈ 15% of live-fetch results whose teams are also served at home. Residency no longer forbids it, so it is the first lever if the staleness trigger below fires.

## Revisit trigger

- Exa documents a cache-warming effect of ZDR live fetches. Reconsider D2's ZDR row.
- A read region becomes a write region (HD-10 changes). Reconsider D1.
- K2 measures more than 5% of live fetches going to refused-head URLs on hosts the crawler may fetch. The quality or regression gate is then over-refusing.
- Measured second-region served-set staleness exceeds the home region's by more than one T_max tier step (RK-J2-4). Restore asynchronous write-back from the second region (the last alternative above).
