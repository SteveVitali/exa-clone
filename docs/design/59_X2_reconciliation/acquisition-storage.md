# 59_X2 — Cluster `acquisition-storage`: acquisition ↔ observation layer and corpus storage (X2 reconciliation)

**Stream:** X (cross-stream convergence, wave W4)
**Ledger rows covered:** X2, cluster `acquisition-storage` (X2 plan §3.1)
**Researched:** 2026-11-30
**Author:** X2 cluster worker (Opus 5.5, fresh context)
**Depends on notes:**
- syntheses: `Y2` §4.3, §6.2, §7; `Y3` §9.3; `Y4` §9.3 N3; `Y5` §9.1, §9.3; `Y10` §9.3 X-1;
- program text: `58_X1` §3–§4 and the X1a and X1c walk files; `_meta/X2_plan.md` §3.1; ledger §Q (Q-7, Q-32, Q-37, Q-38, Q-39, Q-41);
- notes, the sections cited inline: `14_B3` D1, D7, D14; `15_C1` D7, D9, D11, N10, N14; `16_C2` D1–D9, §7.2; `17_C3` D3, D5, D7–D9, D12, §12; `18_C4` §4, D8, D10, D12; `19_C5` D1–D5, D12, F9, N14–N21; `20_C6` D2–D7, D10; `21_D1` §7.7; `23_D3` §4; `24_E1` D2–D5, D11; `51_J2` §5.8, D7; `54_K3` D5, D6;
- registers: conflicts, open-questions, contracts, invariants; `docs/design/capacity/`.

**Confidence overall:** medium-high. Every ruling below follows a decision a plan note already made, a §Q ruling, or arithmetic over registered worksheet rows. The two items left to the operator are cost and availability choices that no ruling covers.
**Evidence class:** E5 (our analysis over the notes and registers named; no new external facts). **Retrieved:** 2026-11-30T06:31:10Z (register and note snapshot).

**ADRs written (all `Proposed`):**
- `docs/adr/ADR-001-observation-payload-identity.md`
- `docs/adr/ADR-002-live-fetch-write-back-predicate.md`
- `docs/adr/ADR-003-politeness-and-robots-policy.md`
- `docs/adr/ADR-004-render-and-subresource-accounting.md`
- `docs/adr/ADR-005-live-fetch-semantics.md`
- `docs/adr/ADR-006-frontier-and-crawl-class-plan.md`
- `docs/adr/ADR-007-crawl-history-snapshot-and-crawl-state-store.md`

**Rulings applied:**
- Q-38: HLD v1 is the frozen frame. Every change to it is an explicit amendment, listed in §6.
- Q-39(a): applied as ADR-003, and extended to job-originated live fetches.
- Q-41: working defaults. G2 is non-blocking (Q-25, Q-26), so drafting proceeds on the recommended defaults in §7.
- Q-7: roles only, and X3 picks products (CF-002).
- Q-37: no local absolute paths.

---

## 1. Disposition table (54 items)

**Legend:**
- **a**: resolved by an ADR of this cluster.
- **b**: already resolved by a note decision or a §Q ruling (cited).
- **c**: deferred to a named spec Part. None here: every item changes the build.
- **d**: needs the operator at G2. The recommended default is recorded in the named ADR, and drafting proceeds on it (Q-26).
- **DI**: a worksheet delta. The value is decided in this cluster (the ADR or §3 named), and ADR-054 regenerates the worksheet (Q-41(c); one writer for CT-064).

| # | Item | Source | Disp. | Decision | ADR / citation |
|---|---|---|---|---|---|
| 1 | CF-061 | conflicts (`19_C5` cf2) | a | The content head is the newest admissible observation by `t_fetch` **within the policy-designated primary representation** (`19_C5` D2). `21_D1` §7.7's "newest admissible one" is corrected. The register alias OQ-091 closes with it | ADR-001 D1 |
| 2 | Y3-X1 | `Y3` §9.3 B | a | The HLD v1 §7 "Heads", RM-C and `14_B3` D7 P-HEAD texts are amended. W1 stays the only wall-clock order, applied inside the primary representation | ADR-001 D1 |
| 3 | CF-057 | conflicts (`18_C4` cf2) | a | `digest` = SHA-256 over the **decoded** body, for every consumer (sweep, CT-129, pointer equality, `live_changed`). `14_B3` D1 is amended | ADR-001 D2 |
| 4 | Y5-X8 | `Y5` §9.3 X-8 | a | Hop W3 rewritten: create-only pack record, or a pointer observation on head-digest equality, then one fenced shard commit (the version log is the outbox), then ack | ADR-001 D3 |
| 5 | Y5-X7 | `Y5` §9.3 X-7 | a | INV-51 ratified as the formal text of HLD v1's "physical addresses are valid inside one version only" | ADR-001 D5 |
| 6 | CF-059 | conflicts (`18_C4` cf4) | a | PDF cap 64 MiB decoded. `21_D1` adopts it in place of its assumed 50 MB | ADR-001 D7 |
| 7 | CF-050 | conflicts (`15_C1` cf1) | a | ZDR live fetches write nothing: no observation, head candidate or signal, and a content-free attempt-log record | ADR-002 D2 |
| 8 | OQ-072 | open-questions | a | As CF-050. Confirms `54_K3` D5 and `20_C6` D6 | ADR-002 D2 |
| 9 | CF-069 | conflicts (`51_J2` CF-J2-1) | a | Live fetches executed in a read region never write to the home observation layer, whatever the tenant class. They fill only the region-local cache T6 | ADR-002 D1 |
| 10 | OQ-307 | open-questions (`51_J2` OQ-J2-2) | a | Confirmed for region-pinned tenants: T6 only, no CT-018 contribution. This is the only reading consistent with INV-10 and Exa's "page contents all stay in the EU" (CL-639). X2 decides it under Q-25 and lists it as a low-stakes G2 confirmation | ADR-002 D1 |
| 11 | Y3-X2 | `Y3` §9.3 B | a | HLD v1 hop O2 amended to the single eight-condition predicate. `16_C2` §7.2's premise ("that fetch becomes the head") restated: the one-per-N-hours bound holds only for admitted fetches. Refused-head misses are bounded by the 60 s tier, `user_rate_max` and quotas | ADR-002 D3, D4 |
| 12 | Y10-X1 | `Y10` §9.3 X-1 | a | Standard tenants write back only from home-region execution. `14_B3` D14's read-region write-back clause is deleted, which is stated explicitly as Y10 asked | ADR-002 D1 |
| 13 | Q-39a | ledger §Q | b | Q-39(a) (2026-11-30): own-token group if present, otherwise `*` plus any stricter first-major-engine restriction, never more permissive than `*`. K3 owns `major_engine_tokens`. Applied | Q-39(a); applied in ADR-003 D1 |
| 14 | X1-G-22 | `58_X1` §3.3 (X1c-G-3) | a | Job-originated URLs are in `subpage` mode: the user-token group if present, otherwise `*`, fail-closed on UNKNOWN. A URL is `named` only if it is in the customer's request, or is a result of the customer's own synchronous Search (`20_C6` D7) or Answer retrieval (extended here) asked to be fetched live. `url_provenance` travels on CT-272 and CT-221. The register alias OQ-404 closes with it. Low-stakes G2 confirmation | ADR-003 D2 |
| 15 | Y3-X6 | `Y3` §9.3 B | a | The C3 interface (CT-332, CT-333, CT-334) ratified as the one record that C2, C4, C5 and C6 use. Closes OQ-082 | ADR-003 D4 |
| 16 | CF-062 | conflicts (`19_C5` cf3) | a | The stored-header allow-list adds `cf-mitigated`. The closed outcome enum adds `challenge(kind)` and `payment_required_402`, both definitive, never worked around and never paid | ADR-003 D5 |
| 17 | CF-183 | conflicts (`17_C3` Δ5) | a | The stored-header allow-list adds `Content-Usage`, which feeds CT-337 | ADR-003 D5 |
| 18 | OQ-350 | open-questions (`17_C3` oq-c3-3) | a | Crawl-delay honoured from the selected group, clamped to [0.1 s, 86,400 s], as a share limit with one outstanding request (`17_C3` D7) | ADR-003 D3 |
| 19 | CF-060 | conflicts (`19_C5` cf1) | a | The gateway is sized for page + user + subresource attempts. The working values are 5×10⁵ subresource attempts/s at 4 ms, about +11 nodes, handed as DI. The register alias OQ-090 closes with it | ADR-004 D3 |
| 20 | Y3-X3 | `Y3` §9.3 B | a | INV-28's population is C2-dispatched logical requests only. Subresources (bounded by INV-36 × the 150-request grant cap) and user fetches (bounded by quotas and the host page budget) are separate populations. The gateway is provisioned for the sum | ADR-004 D2 |
| 21 | Y3-X10 | `Y3` §9.3 B | a | INV-165 states both budgets: the page bucket plus the render-view budget. A decrease from either lowers both. The combined bound (≈ 5.8 req/s at defaults) is published in HostPolicy. REQ-C4-08 gains the render term | ADR-004 D1 |
| 22 | CF-064 | conflicts (`19_C5` cf5) | a | Live escalation uses CT-103: remaining ≥ `p75_service(interactive)` + 0.5 s and a free slot. This replaces `render_p50` = 6 s | ADR-004 D5 |
| 23 | Y3-X9 | `Y3` §9.3 B | a | C6 consumes CT-100 (template policy) and CT-103, not a classifier verdict. `never` templates are never rendered live | ADR-004 D5 |
| 24 | OQ-108 | open-questions (`21_D1` OQ-D1-7) | a | C5 accepts CT-111 (CT-D1-03) as advisory likelihood-ratio evidence for its per-template posterior. D1 never requests a render, and there is no trained classifier (HD-9) | ADR-004 D4 |
| 25 | CF-023 | conflicts (`07_A2` F7) | a | Contract: a `0` result has `t_fetch ≥ t_req − 60 s`, and a copy fetched within 60 s may be reused. Coalescing is C6's mechanism and is not promised. CL-020 is reworded to "reused within 60 s" | ADR-005 D1 |
| 26 | OQ-098 | open-questions (`20_C6` OQ 3) | a | A 304 satisfies `0` only on hosts with validator reliability ≥ 0.99. It commits a validation observation with `t_fetch` = the validation instant. Low-stakes G2 confirmation | ADR-005 D2 |
| 27 | Y3-X12 | `Y3` §9.3 B | a | `user_rate_max = min(0.5 × cap_rate, 1/crawl_delay_user)` adopted. C6's numbers restated: about 5–6 live subpages per default host at `T` = 10 s (was about 10). In a ten-URL same-host request, URLs past about the fifth fail fast and are disclosed | ADR-005 D3 |
| 28 | OQ-099 | open-questions (`20_C6` OQ 4) | a | Partition floor ≤ 25% of the host's user limit and ≤ 1 outstanding request per host per read region, stated in advance. K2 reports floor-mode time. Low-stakes G2 confirmation | ADR-005 D4 |
| 29 | Y3-X8 | `Y3` §9.3 B | a | One per-actor dedup table for CT-092 and CT-074: crawler `(url_key, profile, g)`, user `(url_key, profile, flight_id)` with `g` for order only, read region none | ADR-005 D5 |
| 30 | CF-031 | conflicts (`08_A6` vs `04_A4` F18) | a | The home owner cell stays the host-budget authority. Read regions lease `user_region` sub-budgets (CT-334) and egress locally. The register alias OQ-034 closes with it | ADR-005 D4 |
| 31 | X1-G-03 | `58_X1` §3.3 (X1a-G-1) | a | First-fetch priority `V₀ = µ_prior/Δ_prior` from priors, with a deterministic tie-break. Every first fetch is `discovery_new`. Fast-path classes add `lane_hint = fresh` and draw the fresh headroom charged to discovery. The register alias OQ-393 closes with it | ADR-006 D1 |
| 32 | Y3-X14 | `Y3` §9.3 B | a | `robots` is a named discovery sub-class: 5×10⁷/day ≈ 579/s = 2% of discovery, with a floor equal to its due work and borrowing up to about 3,472/s in cold starts. Ranked-new goes from 70% to 68% | ADR-006 D2 |
| 33 | Y3-X13 | `Y3` §9.3 B | a | One closed `miss_reason` enum (`host_blocked`, `host_unavailable`, `host_backoff`, `robots_unknown`, `crawl_delay`, `capacity_limited`) for INV-29, C3 health and C4 non-attempt outcomes | ADR-006 D3 |
| 34 | OQ-083 | open-questions (`16_C2`) | a | CT-074 stays a pointer. `crawl_class`, `sched_reason`, `lane_hint`, validators, digest, `dedup_of` and the admission record are observation-row metadata. Validators are also projected into the representation head. The materiality verdict is a downstream derived value (ADR-009) | ADR-006 D4 |
| 35 | OQ-073 | open-questions (`15_C1`) | a | Demand-derived URLs enter the frontier at ≥ 3 distinct non-ZDR, non-pinned teams (or on independent discovery), after the capability-URL heuristic and a deny check (`54_K3` D5; REQ-K3-33) | ADR-006 D5 |
| 36 | OQ-119 | open-questions (`23_D3` OQ-D3-1) | a | Allowed at k ≥ 3, excluding ZDR and pinned teams, with no query text (`54_K3` D6). It is realised as CT-088's hourly projection, not a separate feed | ADR-006 D5 |
| 37 | OQ-308 | open-questions (`51_J2` OQ-J2-3) | a | The loss of demand signal from ZDR, pinned and below-k traffic is accepted. C2 uses priors and topic gaps, and RK-J2-4 stays tracked | ADR-006 D5 |
| 38 | Y4-N3 | `Y4` §9.3 N3 | a | `DocUtilityAggregate` merged into CT-088. One producer (CT-245 → regional aggregator), one gate, 90-day retention. CT-088 gains `tier_searched_mask` and `exposures_bucket`. C2 reads the daily rollup and D3 the hourly partials | ADR-006 D5 |
| 39 | OQ-074 | open-questions (`15_C1`) | a | CT-083 stays a C1-tier, receive-only, verified-hint intake, IndexNow-shaped. Nothing at C0. Cross-engine sharing is out of C1 pending a K3 review | ADR-006 D6 |
| 40 | OQ-015 | open-questions (`04_A4`) | b | Q-32: Snapshot at full design depth as a C2 extension tier. ADR-007 D1 records the realised window | Q-32; ADR-007 D1 |
| 41 | OQ-058 | open-questions (`13_B2`) | b | Q-38 froze 180-day history. The Snapshot window = the retained-payload horizon (180 days plus imported archives), and stubs never serve content | Q-38; ADR-007 D1 |
| 42 | OQ-133 | open-questions (`24_E1`) | d | **Recommended default:** no cross-region DR copy of raw payload history at C0. DR covers metadata and the served set's content packs (≈ 1 PB). Avoids ≈ 48.9 PB and ≈ $165k/month | ADR-007 D3 (records the default) |
| 43 | OQ-134 | open-questions (`24_E1`) | d | **Recommended default:** Snapshot is home-region only at C2. A read-region request is refused before metering with the region-capability error | ADR-007 D2 (records the default) |
| 44 | OQ-347 | open-questions (`39_G5` OQ-G5-5) | a | EU pins (RM-P, C2) are in scope whatever OQ-134's answer. They are region-scoped, read the region's content store, and register 7-day roots there | ADR-007 D2 |
| 45 | Y5-X1 | `Y5` §9.3 X-1 | a | Two ids, two populations. `history_growth_per_day` is the total (payload + metadata of every kind: HLD v1's 271.5 TB/day = 268.4 + 3.1). `payload_ingest_per_day` is E1's static-payload 268 TB/day | ADR-007 D4 |
| 46 | Y5-X12 | `Y5` §9.3 X-12 | a | Rendered observations counted as their own population: 9.17×10⁸ rows/day × 71.4 KB ≈ +65.5 TB/day, ≈ +11.8 PB at 180 days | ADR-007 D4 |
| 47 | CF-002 | conflicts (S-003 abstract vs transcript) | a | Role specified: a write-region, NVMe-resident, ×3, rebuildable low-latency KV with batched exact lookups, conditional writes and ordered range reads. The product is chosen by X3 (Q-7) | ADR-007 D5 |
| 48 | CF-052 | conflicts (`15_C1` cf3) | DI | `url_index_bytes_per_url` = 24 B → KV 121.9 TB per copy, 18 nodes | ADR-007 D5 → ADR-054 (§3 row 1) |
| 49 | CF-055 | conflicts (`16_C2` cf2) | DI | Wording only: the tier periods (T0 daily, T1 weekly, T2 45 days) are envelope definitions, with value-optimal per-URL intervals inside (`16_C2` D1). No number changes | §3 row 2 → ADR-054 |
| 50 | CF-056 | conflicts (`18_C4` cf1) | DI | The ledger C4 row text "10⁸–10⁹/day" becomes the B2 design point, 9.93×10⁹ attempts/day at 1.30 (Q-23). The text is owned by the coordinator, and this worker does not edit the ledger | §3 row 3 → ADR-054 / coordinator |
| 51 | CF-058 | conflicts (`18_C4` cf3) | DI | `outcome_rows_nopayload_per_day` ≤ `attempts_per_day` − `success_per_day`, at ≈ 200 B each | ADR-007 D4 → ADR-054 (§3 row 4) |
| 52 | CF-063 | conflicts (`19_C5` cf4) | DI | `render_service_s` 3.5 s for planning and 6 s for provisioning until K2 confirms. `render_ctx_mem_gib` 0.6 | ADR-004 D6 → ADR-054 (§3 row 5) |
| 53 | CF-207 | conflicts | DI | `attempts_per_success` = **1.30** (E4: Common Crawl CC-MAIN-2026-47, `18_C4` N1), replacing 1.25 (E5; its source S-B2-21 was INACCESSIBLE) | §3 row 6 → ADR-054 |
| 54 | Y3-X5 | `Y3` §9.3 B | DI | HLD v2 §6.2 names both counts: `fetch_nodes` 11 (B2 floor) vs `fetch_nodes_provisioned` 15 (N+1 per zone); new `gateway_subresource_nodes`; render provisioned vs measured basis; KV 18 | §3 row 7 → ADR-054 |

**Tally:** a = 42, b = 3, c = 0, d = 2, DI = 7. Total 54.

**Register aliases of the X1 items (update together):** X1-G-03 = OQ-393; X1-G-22 = OQ-404. **Other aliases closed with their items:** OQ-091 (CF-061), OQ-090 (CF-060), OQ-034 (CF-031).

## 2. Ratify or close (not counted)

| Id | Register status before | X2 action | Where |
|---|---|---|---|
| CF-049 | resolved by `24_E1`; X2 to ratify the INV-1 text | **ratified.** Two permitted changes: a purge leaving a tombstone, and policy expiry of an unrooted observation leaving a provenance stub retained 400 days | ADR-001 D6 |
| CF-066 | resolved (`flight_id`); B3/X2 to ratify | **ratified.** The user-fetch dedup key is `(url_key, profile, flight_id)` | ADR-005 D5 |
| CF-179 | resolved by C3; C2/X2 to ratify | **ratified.** `crawler_rate_max`, per-host `policy_epoch` | ADR-003 D4 |
| CF-180 | resolved (CT-334); C4/X2 to ratify | **ratified.** Group-budget leases subsume C4's IP-budget service | ADR-003 D4 |
| CF-181 | resolved; C4 to ratify | **ratified.** Gateway reflex on 429/503, reconciled through CT-093 | ADR-003 D4 |
| CF-182 | resolved; C4/K3 to ratify | **ratified.** Cache-bounded key removal (≤ ≈ 10 min), four identities | ADR-003 D4 |
| CF-184 | resolved; C5/X2 to ratify | **ratified,** and the per-host bound it creates is stated | ADR-003 D4; ADR-004 D1 |
| CF-185 | resolved (C3 owns the mapping) | **ratified.** 429 → `unreachable_hold`; HTML 200 → `suspect` | ADR-003 D4 |
| CF-186 | resolved; C6 to ratify | **ratified,** with C6's numbers restated | ADR-003 D4; ADR-005 D3 |
| OQ-079 | answered by `17_C3` D8; X2 to close | **closed.** Shared-hosting and operator groups are leased, and CDN anycast is exempt | ADR-003 D4 |
| OQ-082 | answered by `17_C3` §12; X2 to close | **closed.** HostPolicy CT-332 is the one record | ADR-003 D4 |
| CF-187 | resolved by Q-39(a); X2 applies | **applied** | ADR-003 D1 (job-originated case: D2) |
| CF-198 | resolved by Q-39(a); X2 applies | **applied** | ADR-003 D1 |
| OQ-348 | ruled Q-39(a); X2 applies | **applied.** REQ-K3-15 becomes MUST | ADR-003 D1 |

Also confirmed by ADR-003 (counted in other clusters or already resolved): OQ-097 and CF-065 (user-identity semantics; `54_K3` D5), and OQ-092 (402: never pay at C0).

## 3. DI deltas handed to ADR-054

Rows 1–7 are this cluster's counted DI items. Rows 8–12 are deltas that this cluster's ADRs create. ADR-054 regenerates the worksheet and HLD v2 §6.2 from them, and ADR-055 prices them.

| # | Item | Worksheet id(s) | Value now → proposed | Population and unit | Source |
|---|---|---|---|---|---|
| 1 | CF-052 | `url_index_bytes_per_url` (new); `kv_state_bytes`; `kv_nodes` | — → 24 B/URL; 73.9 → 121.9 TB per copy; 12 → 18 nodes (×3) | tracked URLs (2×10¹²); bytes per copy | `15_C1` N10; ADR-007 D5 |
| 2 | CF-055 | tier periods (`13_B2` D2) | wording: "refresh period" → "envelope definition; per-URL intervals value-optimal inside" | — | `16_C2` D1, D6 |
| 3 | CF-056 | ledger row C4 text (coordinator) | "10⁸–10⁹/day" → "the B2 design point: 9.93×10⁹ attempts/day (at 1.30 attempts per success)" | fetch attempts/day | Q-23; row 6 |
| 4 | CF-058 | `outcome_rows_nopayload_per_day` (new) | — → ≤ `attempts_per_day` − `success_per_day` (≤ 2.29×10⁹/day at 1.30), ≈ 200 B each → ≤ 0.46 TB/day | payload-free outcome observations (one per checkout; retries stay in the attempt log) | `18_C4` D10, N18; ADR-007 D4 |
| 5 | CF-063 | `render_service_s`; `render_service_s_provision` (new); `render_ctx_mem_gib` | 6 → 3.5 s (planning); 6 s (provisioning, until K2); 0.5 → 0.6 GiB | per render; per concurrent context | `19_C5` F9, N10, N12, N14; ADR-004 D6 |
| 6 | CF-207 | `attempts_per_success` | 1.25 (E5, source INACCESSIBLE) → **1.30** (E4 measured anchor): `attempts_per_day` 9.55 → 9.93×10⁹; `attempts_per_s` 110,574 → 114,954; peak ≈ 1.44 → 1.49×10⁵/s, still within 15 fetch nodes | attempts ÷ successful fetches | `18_C4` N1, N2, §1 |
| 7 | Y3-X5 | `fetch_nodes`; `fetch_nodes_provisioned` (new); `gateway_subresource_nodes` (new); `render_nodes`; `kv_nodes` | HLD v2 states the B2 floor (11) **and** the provisioned count (15); adds the subresource gateway line (≈ 11 before N+1); render: provisioned at 6 s vs the measured basis (≈ 115); KV 18 | nodes | `18_C4` N8; `19_C5` N14; ADR-004 D3 |
| 8 | (ADR-004) | `subresource_attempts_per_s` (new); `subresource_cpu_ms` (new) | 5×10⁵/s (measured range 4.2–9.9×10⁵); 4 ms (range 3–8) | network requests made by renders | `19_C5` N17, N18, OQ 1 hedge |
| 9 | (ADR-006) | `robots_fetch_per_day` (new); discovery split (DI-185) | 5×10⁷/day ≈ 579/s (bound ≈ 3,472/s); ranked new 70% → 68%, robots 2% | robots fetches; share of discovery attempts | `17_C3` N1–N3; `15_C1` D9 |
| 10 | (ADR-007) | `payload_ingest_per_day` (new name); `render_obs_rows_per_day` (new); `rendered_dom_bytes` (new); `history_growth_per_day`; `history_bytes` | 268 TB/day static payload; 9.17×10⁸ rows/day; 71,400 B; 271.5 → ≈ 338 TB/day; 48.9 → ≈ 60.8 PB at 180 days | crawl history by observation kind | `24_E1` §0; `19_C5` N20, N21; ADR-007 D4 |
| 11 | (ADR-005) | `subpages_per_req` (proposed by `20_C6`), effective cap | ≈ 10 → ≈ 5–6 per default host at `T` = 10 s | live subpages per host per request | `17_C3` D5; ADR-005 D3 |
| 12 | (ADR-004) | `host_render_view_bound` (new, reported) | ≈ 5.8 requests/s on a continuously rendered default host (1 + 0.2 × 24) | requests per host | `17_C3` D5, D9, N11; ADR-004 D1 |

## 4. Single-owner interface table (48 contracts)

**Status legend:**
- **confirmed**: the register row stands, with the owner named.
- **amended (ADR)**: X2 changes semantics or text.
- **merged**: one contract under two ids.

Register status stays `proposed` until G2 ratifies the ADRs. "Owner row" is the one producer-owner (Part III contracts map). Where several services emit into a contract, the owner is the service that owns the schema and admits it.

| CT | Interface | Producer | Consumers | Owner row | Status |
|---|---|---|---|---|---|
| CT-017 | Version index `(url_key, t_fetch desc)` → payload ref, removal-filtered, applied-version watermark | observation layer (E1), derived from `obs` | Snapshot (H2/H5 RM-S), K1 replay | E1 | amended (ADR-007 D1: content of the primary representation, retained payloads only; ADR-001 D4: rendered observations indexed as their own versions) |
| CT-018 | Demand aggregate feed family (`DemandGap`, `RequestedUrlAggregate`, CT-088, J1 counters, CT-348) | gateway/serving regional aggregator; J1 supplies ZDR content-free counters | C2, C1, D3, K1, vertical planning | H2 (placed by seam: gateway/serving producer, C2 consumer) | amended (ADR-006 D5: one gate for every part; ADR-002 D1: no read-region contributions) |
| CT-021 | `ObservationCommitted` / `HeadAdvanced` | observation layer | data platform | E1 | merged into CT-074 (ADR-001; one contract) |
| CT-038 | Snapshot read mode (C2) | serving read mode RM-S over the version index (CT-017) | clients | H2 (placed by seam: serving plus the version index; E1 owns CT-017) | amended (ADR-007 D1, D2: home-only at C2 pending OQ-134; refusal before metering elsewhere) |
| CT-074 | `ObservationCommitted` (+ head advance), a pointer to the committed version range plus `lane_mix` | observation layer | docs pipeline (D1–D3, E2, E4), KE (F2), version index, C2, K2 | E1 | amended (ADR-001: digest, head rule, render own `obs_id`; ADR-005 D5: per-actor dedup; ADR-006 D4: field placement) |
| CT-077 | `UrlCandidate` | D1, C5, C1 pollers, push intake, bootstrap, partner ingest, KE, demand aggregator, C3 (CT-339) | C1 | C1 | confirmed (transport as an E4 keyed feed is ruled in ADR-010, X1-G-05) |
| CT-078 | URL registry + change feed | C1 | C2, C3, C4, D2/D3, E5, K2 | C1 | confirmed (the `lifted` transition is ADR-050's, X1-G-14) |
| CT-079 | Frontier dispatch `GetReady` + checkout TTL | C1 | C4 (C3 readiness) | C1 | amended (ADR-006 D1: items carry the first-fetch `crawl_class`, `sched_reason` and `lane_hint`) |
| CT-080 | Alias / equivalence edges | C1 | D2/D3, G5, Contents lookup, E5, C2 | C1 | confirmed |
| CT-081 | Normalisation policy artefact | C1 | gateway, C6, C4, D1, I3, C3 matcher | C1 | confirmed |
| CT-082 | Host/domain discovery record | C1 | C2, C3, D3, K2 | C1 | confirmed (field ownership across CT-082, CT-118 and CT-124 is ADR-012's) |
| CT-083 | Owner push intake (extension tier C1) | C1 (site owners submit) | C1 | C1 | amended (ADR-006 D6: receive-only verified hints; no cross-engine sharing) |
| CT-084 | Schedule fields in the registry | C2 | C1, C4, K2 | C2 | amended (ADR-006 D1: first-fetch `V₀`; D3: `miss_reason`) |
| CT-085 | Change-and-value model | C2 | D3, K1, K2, F-stream | C2 | confirmed (pooled priors feed `V₀`, ADR-006 D1) |
| CT-086 | `RecrawlRequest` | clients: K3, F4, F6, K1, D3, C1, I5 | C2 | C2 | confirmed |
| CT-087 | Budget plan and class ledger | C2 | C4, C1, K2, K4 | C2 | amended (ADR-006 D2: `robots` row, ranked-new 68%; ADR-004 D2: INV-28 population) |
| CT-088 | `ServedDocAggregate` (refines CT-018) | H5 impression feed (CT-245) into the regional aggregator | C2, D3, K1 | H5 | amended (ADR-006 D5: hourly projection = `DocUtilityAggregate`; adds `tier_searched_mask`, `exposures_bucket`) |
| CT-089 | `crawl_class`, `sched_reason`, `lane_hint` | C2 | C4, E4, K2 | C2 | amended (ADR-006 D1 class rule; D4 placement in observation metadata) |
| CT-090 | Fetch permit | cell fetch controller (C6 admission mints user permits through it) | egress gateway | C4 | amended (ADR-003 D2, D6: robots mode and `url_provenance` on user permits) |
| CT-091 | Gateway fetch API | egress gateway | fetch controller, C6, C5 | C4 | amended (ADR-003 D5: allow-list and outcome classes; ADR-004 D3: sized for subresources) |
| CT-092 | `FetchOutcome` | C4 (C6 user flights through the same record) | E1 ingest | C4 | amended (ADR-005 D5: per-actor dedup; ADR-003 D5: enum) |
| CT-093 | Host/address feedback | C4 | C3, C2, K2 | C4 | confirmed (CF-181 ratified, ADR-003 D4) |
| CT-094 | Identity registry + public artefacts | C4 (mechanism), published with K3 | gateway, public | C4 | confirmed (CF-182 ratified; CT-338 is the semantic half) |
| CT-095 | Attempt log | C4 | K2, K4, C3 | C4 | amended (ADR-002 D2: ZDR records content-free, no `url_key` or path) |
| CT-096 | vbucket assignment table | cell coordinator | cells, C1, C6 router, gateways | C4 | confirmed |
| CT-097 | `RenderRequest` | C5 escalation, C1/C2, C6, K1, D3 | render queues | C5 | confirmed |
| CT-098 | `RenderGrant` | minted in-cell by the fetch controller | render agent → gateway | C5 | amended (ADR-004 D1: `render_view_token`, first-party concurrency 6, 150-request cap) |
| CT-099 | `RenderOutcome` | C5 | E1 (CT-074) | C5 | amended (ADR-001 D4: its own `obs_id`, `base_obs_id` link, DOM digest) |
| CT-100 | Render policy per host template | C5 | C2 (`r_i`), C6, K2 | C5 | amended (ADR-004 D5: C6's live-escalation policy input) |
| CT-101 | Paired comparison record | C5 (with D1) | K1, C1 | C5 | confirmed |
| CT-102 | Render budget ledger | C5 | C2, J1/C6, K4 | C5 | confirmed (live renders reserve here, ADR-004 D5) |
| CT-103 | Render capacity/latency record | C5 | C6, C2, K2 | C5 | amended (ADR-004 D5: `p75_service(interactive)` + 0.5 s gate) |
| CT-104 | `Resolve` | C6 | Contents front, H2 `LiveFetch`, I4 tools | C6 | amended (ADR-005 D1, D2: the `0` reuse contract and 304; ADR-003 D2: `url_provenance` → mode) |
| CT-105 | Flight protocol | C6 fronts | owner shard | C6 | confirmed |
| CT-106 | Head-admission record | C6 | E1 heads, docs pipeline, C1, K2 | C6 | amended (ADR-002 D3: the single predicate) |
| CT-107 | Live-fetch signals | C6 | C2, C1 demand gate, K2 | C6 | amended (ADR-002 D1, D2: none from ZDR or read-region executions) |
| CT-108 | Live quota config | J1/J2 key directory | C6 | J2 (placed by seam: key directory → C6) | confirmed (defaults set by K4/J2) |
| CT-129 | Blob read `get(ref)` | E1 | H5, C6, E2, D1, Snapshot, K1 | E1 | amended (ADR-001 D2: one digest definition) |
| CT-130 | Table cut record | E1 | G5, E2, E4, D3, F2, K1 | E1 | confirmed |
| CT-131 | Table commit operation | E1 | E2, E4, E5 | E1 | confirmed (the `expire` op realises ADR-001 D6) |
| CT-132 | Retention root registration | G5, H2/J, F5/I3, K3, K1 | E1 | E1 | amended (ADR-007 D2: pin roots registered with the serving region's content store) |
| CT-332 | `HostPolicy` | C3 | C2, C4, C5, C6, K2 | C3 | amended (ADR-003 D4 ratified; ADR-004 D1: coupled decreases, published combined bound) |
| CT-333 | `RobotsVerdict` | C3 | C4 controller, C6 admission, C5, C1 | C3 | amended (ADR-003 D1: `most_restrictive_with_star`; D2: job-selected → `subpage`; D6: unknown-state provenance) |
| CT-334 | Group budget lease | C3 group-budget service | egress gateways | C3 | confirmed (ADR-003 D4; `user_region` kind used by ADR-005 D4) |
| CT-335 | Host readiness | C3 | C1 workbench, C4 controller | C3 | confirmed |
| CT-336 | Policy artefacts | C3 distributes; content owners K3 (`major_engine_tokens`, usage mapping), K2 (`cdn_networks`), C3 (`platform_operators`) | all cells | C3 | amended (ADR-003 D1: the precedence-mode artefact; widening needs two reviewers) |
| CT-338 | Identity policy (semantic half of CT-094) | C3 | C4, public pages, K3 | C3 | amended (ADR-003 D1, D2: publishes the deviation and the `subpage`/job rule) |
| CT-339 | Robots sitemap hints (via CT-077) | C3 | C1 | C3 | confirmed |

**Count:** 48 (CT-017, 018, 021, 038, 074; CT-077…CT-108; CT-129…CT-132; CT-332…CT-336; CT-338, CT-339). Confirmed 20, amended 27, merged 1.

**Seam contracts this cluster needs from other clusters:**
- CT-272 (I4 tool-call envelope) and CT-221 (H2 `ExecContext`) must carry `url_provenance` (ADR-003 D2). These are owned by `agentic-shell` and `serving-runtime`.
- CT-337 `UsagePreference` composition is ruled with ADR-050 (`removal-compliance`).

## 5. Invariant table (22)

"Holds end to end" means: **yes** (held on every walk that exercised it, per `58_X1` §4), **yes with ADR** (holds once the named ADR lands), or **no**.

| INV | Statement (short) | Holds end to end | Evidence |
|---|---|---|---|
| INV-1 | Immutable observations | yes with ADR | Held on walks (a) and (d) (`58_X1` §4). At risk on (b) only through the synthetic page observation's scope (X1-G-01; E1 `source_class` adds `ke`, ADR-026). ADR-001 D6 ratifies the two-change text (CF-049). D2 fixes the digest that the sweep recomputes. D4 keeps one `obs_id` per byte sequence |
| INV-26 | No silent URL loss | yes with ADR | Held on walk (a) at discovery (named rejection counters, exact seen-test; `15_C1` D3). At risk under RED where outlinks have no buffering rule (X1-G-05), ruled in ADR-010 (`dataflow-index-publication`). ADR-007 D5 keeps exactness in the crawl-state store role |
| INV-27 | Policy-versioned URL identity | yes | Walk (a): `norm(norm(u)) = norm(u)`, `p` pinned per release (CT-081). C3 verdicts use the normalised URL (`17_C3` D3). The CF-051 `norm_url` rename (ADR-008) is naming only |
| INV-28 | Budget conservation per class and window | yes with ADR | Walk (a) at the scheduling hop. As written it is exceeded by construction if subresources count (Y3-X3). ADR-004 D2 names the population, ADR-006 D2 adds the robots row, and CF-207 moves `attempts_per_s_peak` to ≈ 1.49×10⁵/s |
| INV-29 | Bounded staleness of served docs | yes with ADR | Walk (a) (LR1, `t_signal`). At risk on walk (d) for the lift case (X1-G-14; ADR-050's companion rule). ADR-006 D3 gives it one counted-reason enum, and an uncounted miss raises an alarm |
| INV-30 | Aggregate-only demand | yes with ADR | Walk (a) (k-gate, 16× cap; `16_C2` D5, D8). ADR-006 D5 puts every CT-018 part, including `DocUtilityAggregate`, behind one gate. ADR-002 D1 excludes read-region executions |
| INV-31 | Fenced, single-gateway egress | yes | Walk (a): permits checked per request against assignment epochs, with a handover quiet period (`18_C4` D2) |
| INV-32 | Identity bound at egress | yes | Walk (a) (`18_C4` D4). ADR-003 D2 keeps the wire identity equal to the chain applied for job-originated fetches |
| INV-33 | Validated, pinned destinations | yes | Walk (a) (guard at every hop and fallback; REQ-C4-05). Live fetch re-checks every redirect hop (REQ-B1-40) |
| INV-34 | Fail-closed renderer egress | yes | Walk (a) variant V3 (`19_C5` D4; REQ-C5-09) |
| INV-35 | A render is an observation | yes with ADR | Walk (a) V3. `24_E1` D2's wording ("a second record under the same `obs_id`") contradicted it. ADR-001 D4 corrects it |
| INV-36 | Renders reserved before start | yes | Walk (a) V3 (CT-102). ADR-004 D5 names the live-render reservation explicitly, and no gap was found |
| INV-37 | Honest identity, no evasion | yes with ADR | Walk (a). C4's closed enum had no `challenge(kind)` or `payment_required_402` (CF-062), so the "never work around" rule had no outcome to key on. ADR-003 D5 adds them |
| INV-38 | One flight | yes | Walk (a) V5 (owner-routed flight shards; `20_C6` D1, D2). ADR-005 D5 aligns the dedup text so a flight commits exactly once |
| INV-39 | Freshness modes hold | yes with ADR | Walk (a) V5. ADR-005 D1 states the `0` contract as a reuse bound (CF-023). D2 sets `t_fetch` to the validation instant when a 304 satisfies `0` |
| INV-40 | Gated write-back | yes with ADR | Walk (a) V5 (CT-106 with the crawler-robots condition). HLD v1 O2 was looser (Y3-X2). ADR-002 makes the predicate the single text and adds the ZDR and read-region clauses |
| INV-51 | Physical addresses stay local | yes with ADR | Walk (a) at the commit and hydration hops (X1a §2 lists INV-51 held). ADR-001 D5 ratifies it as the formal text of HLD v1's identity rule |
| INV-165 | Politeness bound | yes with ADR | Held on walks (a) and (d). Y3-X10's arithmetic (≈ 5.8 requests/s on a continuously rendered default host) is not covered by the one-budget text. ADR-004 D1 states both budgets with coupled decreases |
| INV-166 | Fail-closed robots for automation | yes with ADR | Walk (a) V2 (a new host is not ready until robots arrives) and walk (d). Job-originated fetches had no mode (X1-G-22). ADR-003 D2 puts them in fail-closed `subpage` mode |
| INV-167 | Verdict provenance | yes with ADR | Walks (a) and (d). A `named`-mode fetch admitted on an unknown verdict had no governing `robots_obs_id`. ADR-003 D6 records `robots_state = unknown`, the mode and the provenance |
| INV-168 | Monotone-down signals | yes | Walk (a) (the reflex halves on 429/503; CF-181). ADR-004 D1 makes render-request signals lower both budgets, which is consistent with the invariant |
| INV-187 | Most-restrictive composition | yes with ADR | Held on walks (a), (b) and (d) under Q-39(a). At risk on walk (c) (X1-G-22). ADR-003 D1 applies Q-39(a), and D2 extends it to job-originated fetches. The usage-preference half (CT-337) is ruled with ADR-050. Licence and dataset terms (CT-363, CT-370) are unchanged |

**Count:** 22. yes 8, yes with ADR 14, no 0.

## 6. Amendments to frozen text (applied in the spec Parts, never by editing notes)

| Frozen text | Amendment | ADR |
|---|---|---|
| HLD v1 `Y2` §7 "Heads"; RM-C row | content head = newest admissible by `t_fetch` within the policy-designated primary representation | ADR-001 D1 |
| HLD v1 `Y2` §4.3 hop W3 | P-OBS = create-only pack (or pointer on head-digest equality) → one fenced shard commit → ack | ADR-001 D3 |
| HLD v1 `Y2` §4.3 hop W1 | tier periods read as envelopes (CF-055) | §3 row 2 |
| HLD v1 `Y2` §4.3 hop O1; REQ-B1-19 | "`0` ⇒ `t_fetch ≥ t_req − 60 s`; reuse permitted"; coalescing is a mechanism | ADR-005 D1 |
| HLD v1 `Y2` §4.3 hop O2 | the single eight-condition predicate; home-region execution only; ZDR writes nothing | ADR-002 D3 |
| HLD v1 `Y2` §6.2 Acquisition, Frontier & KV, and Observation rows | DI rows 1, 4–10 | §3 |
| `14_B3` D1 | content-body digest over the decoded body; user-fetch dedup key `flight_id` | ADR-001 D2; ADR-005 D5 |
| `14_B3` D7 | P-OBS step 1, P-HEAD, the live-fetch write-back paragraph | ADR-001; ADR-002 |
| `14_B3` D14 | delete "writes observations back to the home region" for region-local egress | ADR-002 D1 |
| INV-1, INV-28, INV-40, INV-165, INV-167 texts | as stated in §5 | ADR-001, ADR-004, ADR-002, ADR-004, ADR-003 |
| REQ-K3-15 | SHOULD → MUST | ADR-003 D1 |
| REQ-C4-08, REQ-C4-20 | the render term; the allow-list adds `Content-Usage` and `cf-mitigated` | ADR-004 D1; ADR-003 D5 |
| `21_D1` §7.7, OQ-D1-3 | the head rule; the 64 MiB PDF cap | ADR-001 D1, D7 |
| `24_E1` D2 | a `rendered_dom` record under the rendered observation's own `obs_id` | ADR-001 D4 |
| `16_C2` §7.2; D9, INV-C2-b, REQ-C2-03 | the live-fetch bound's premise; `miss_reason` names | ADR-002 D4; ADR-006 D3 |
| `20_C6` D4, N9, N10 | the render-escalation rule; the restated subpage and ten-URL numbers | ADR-004 D5; ADR-005 D3 |
| `15_C1` D9 split (DI-185) | ranked new 68%, robots 2% | ADR-006 D2 |

## 7. Operator questions for G2 (recommended defaults; drafting proceeds on them, Q-26)

1. **OQ-133:** a cross-region DR copy of raw crawl history? **Recommended: no** at C0, with metadata and the served set's packs only (ADR-007 D3). Cost avoided ≈ $165k/month and ≈ 48.9 PB. Risk accepted: Snapshot and history are lost or paused on a home-region loss.
2. **OQ-134:** Snapshot in read regions? **Recommended: home-region only at C2**, with a refusal before metering elsewhere (ADR-007 D2). EU pins stay in scope regardless (OQ-347).
3. **Low-stakes confirmations** (decided under Q-25, listed so G2 can overrule cheaply):
   - X1-G-22: the job-originated subpage rule (ADR-003 D2);
   - OQ-307: pinned tenants have no home write-back (ADR-002 D1);
   - OQ-098: 304 satisfies `0` on reliable hosts only (ADR-005 D2);
   - OQ-099: the 25% partition floor (ADR-005 D4).

## 8. Cross-cluster dependencies

| This cluster's ADR | Depends on or feeds | Why |
|---|---|---|
| ADR-001 D1 | ADR-016, ADR-034 (binding rules) | unaffected: Search hydrates the indexed observation, not the head |
| ADR-001 D6 | ADR-026 (X1-G-01) | INV-1's scope for KE-rendered pages (`source_class = ke`) |
| ADR-002 D1, ADR-007 D3 | ADR-056 (region-loss posture) | spillover traffic writes nothing back home; DR posture sits beside ADR-056 |
| ADR-003 D2 | `agentic-shell` (CT-272), `serving-runtime` (CT-221) | `url_provenance` must be carried and set by I2, I3 and I4 |
| ADR-003 D5, ADR-006 D3 | ADR-050 (suppression lifecycle, usage preferences) | the INV-29 lift companion and the INV-187 usage half; CF-054's `suppressed(noindex)` |
| ADR-004, ADR-006, ADR-007 | ADR-054, ADR-055 | DI rows (§3); pricing |
| ADR-006 D1 | ADR-011, ADR-019 | the E4 class register consumes `lane_hint` and `crawl_class` |
| ADR-006 D4 | ADR-009 | the materiality verdict is a downstream derived value |
| ADR-006 (frontier) | ADR-010 | outlinks → C1 transport (X1-G-05) for INV-26 under RED |
| ADR-006, ADR-003 | ADR-059 (lane and clock registry) | LD1, LD2, LR1, `t_disc`, `t_signal` (Y3-X4); drill-id prefixes (Y3-X7) |

## 9. Additional ADRs needed

None. The one unregistered contradiction found here (`24_E1` D2 "a second record under the same `obs_id`" vs `19_C5` D2 and INV-35) is a payload-identity question, and ADR-001 D4 rules it. It is listed for registration in the register deltas below.

---

## Open questions

1. **Gateway CPU per subresource** is the largest unmeasured acquisition number (ADR-004 D3). The spec hedges at 4 ms and 5×10⁵/s until K2 measures (Y3 §6.4).
2. **`rendered_dom_bytes` on the real mix** (OQ-130). 71.4 KB is from 106 pages on a top-site sample, and it moves history by about 24% (ADR-007 D4).
3. **Validator reliability threshold.** Is 0.99 the right gate for `0`? ADR-005 D2's revisit trigger measures it.
4. **§Q candidates:** OQ-133 and OQ-134 (§7, with recommended defaults). No new candidate arises. No item here contradicts a ruled HD or §Q entry, so there is no Q-25 interrupt.

## Spec requirements emitted

The cluster-qualified ids avoid collisions with other X2 clusters, and the coordinator may renumber them.

1. **REQ-X2AS-01 (MUST)** The content head is chosen within the policy-designated primary representation, then by W1. *Acceptance:* a fixture whose static re-fetch is an empty shell after a good render keeps the rendered head; K2's `head_mode_flip` counter is exported.
2. **REQ-X2AS-02 (MUST)** Every digest is SHA-256 over the decoded body. *Acceptance:* the same page delivered gzip-encoded and identity-encoded yields one payload and one pointer observation.
3. **REQ-X2AS-03 (MUST)** A render commits its own `obs_id`. *Acceptance:* a render-direct fixture yields two observations that share `g` and differ in profile and `obs_id`.
4. **REQ-X2AS-04 (MUST)** Live-fetch write-back follows ADR-002: nothing from ZDR, nothing home-bound from read-region execution, and the shared head only through the predicate. *Acceptance:* FD-C6-9's ZDR canary is absent everywhere; a read-region write attempt to the home table is refused.
5. **REQ-X2AS-05 (MUST)** Robots precedence and modes follow ADR-003. *Acceptance:* the three D1 fixtures; `job_selected` and missing provenance map to `subpage`; UNKNOWN in `subpage` admits nothing.
6. **REQ-X2AS-06 (MUST)** The outcome enum carries `challenge(kind)` and `payment_required_402`, and the header allow-list carries `Content-Usage` and `cf-mitigated`. *Acceptance:* a challenge fixture and a 402 fixture map to their classes with no retry or render.
7. **REQ-X2AS-07 (MUST)** Per-host accounting applies both INV-165 budgets with coupled decreases. *Acceptance:* a 429 on a render request lowers both `cap_rate` and `render_view_rate`.
8. **REQ-X2AS-08 (MUST)** The gateway is provisioned for page, user and subresource attempts, and K2 measures subresource attempts per render and CPU per subresource. *Acceptance:* the capacity report shows three populations.
9. **REQ-X2AS-09 (MUST)** C6 live escalation follows ADR-004 D5 (CT-100 policy, CT-103 p75 + 0.5 s and a free slot). *Acceptance:* a `never` template is never rendered live; a short-deadline fixture returns `LIVE_RENDER_SKIPPED`.
10. **REQ-X2AS-10 (MUST)** Observation dedup follows ADR-005 D5's per-actor table. *Acceptance:* a replayed flight commits once; a crawler retry and a user flight on one URL never collide.
11. **REQ-X2AS-11 (MUST)** Never-fetched URLs have a prior-based priority and a deterministic order. Fast-path first fetches carry `lane_hint = fresh`. *Acceptance:* X1a's 10⁴-candidate fixture; LD2 p50 ≤ 2 min for canary news-sitemap URLs.
12. **REQ-X2AS-12 (MUST)** `robots` is a named CT-087 class with a floor equal to its due work, and T_max misses carry a `miss_reason`. *Acceptance:* a cold-start drill stays within the 2% per-cell robots cap; an uncounted miss raises an alarm.
13. **REQ-X2AS-13 (MUST)** Every CT-018 part passes one gate, and `DocUtilityAggregate` is CT-088's hourly projection. *Acceptance:* a below-k, ZDR, pinned and read-region fixture contributes nothing per document.
14. **REQ-X2AS-14 (MUST, C2; pending OQ-134)** Snapshot is refused before metering outside the home region, and EU pins register their roots with the EU content store. *Acceptance:* a read-region Snapshot fixture is refused unmetered; an EU pin survives home-region GC.

## Register deltas

- **Sources:** none new (E5 over program files).
- **Claims:** none new.
- **Glossary:**
  - *primary representation*: the render mode whose newest admissible observation is the content head (ADR-001);
  - *`url_provenance`*: `customer_named`, `request_result` or `job_selected` (ADR-003);
  - *`miss_reason`*: the counted T_max-miss enum (ADR-006);
  - *`payload_ingest_per_day`*: static payload bytes only, as distinct from `history_growth_per_day` (ADR-007);
  - *refused-head live fetch* (ADR-002).
- **Contracts:** apply §4's owner and status column to CT-017…CT-339 as listed. Mark CT-021 as an alias of CT-074. Add `url_provenance` to CT-272 and CT-221, coordinated with the owning clusters.
- **Invariants:**
  - amend INV-1 (two permitted changes), INV-28 (population), INV-40 (ZDR and read-region clauses), INV-165 (two budgets) and INV-167 (unknown-state provenance) per the ADRs;
  - set INV-51 and INV-35 to "ratified (ADR-001)";
  - set the other §5 rows to "X2: holds end to end".
- **Conflicts:**
  - set CF-002, CF-023, CF-031, CF-050, CF-057, CF-059, CF-060, CF-061, CF-062, CF-064, CF-069 and CF-183 to "resolved by ADR-00n (Proposed)";
  - set CF-052, CF-055, CF-056, CF-058, CF-063 and CF-207 to "DI delta → ADR-054";
  - CF-049, CF-066 and CF-179…CF-186 → "ratified (ADR)"; CF-187 and CF-198 → "applied (ADR-003)";
  - **new row:** `24_E1` D2 ("a `rendered_dom` record under the same `obs_id`") vs `19_C5` D2 and INV-35 (a render is its own observation), resolved by ADR-001 D4.
- **Open questions:**
  - close OQ-015 and OQ-058 (Q-32, Q-38);
  - close OQ-072, OQ-073, OQ-074, OQ-083, OQ-098, OQ-099, OQ-108, OQ-119, OQ-307, OQ-308, OQ-347, OQ-350, OQ-393 and OQ-404 by their ADRs;
  - close OQ-079 and OQ-082 (ADR-003); close the aliases OQ-034, OQ-090 and OQ-091 with their conflicts;
  - keep OQ-133 and OQ-134 open as G2 questions, with the recommended defaults recorded in ADR-007.
- **Risks:** RK-J2-4 (EU and ZDR demand starvation) stays open, and ADR-006 D5 accepts it. A new candidate: *gateway subresource CPU unmeasured* (ADR-004 D3).
- **Design inputs:** §3 rows 1–12 to ADR-054.
