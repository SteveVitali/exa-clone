# ADR-003: Politeness and robots policy: ratify the C3 interface (CT-332, CT-334; CF-179…186) and apply Q-39(a), including job-originated live fetches, the header allow-list and outcome classes

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-078 (O6 review gaps: domain-scoped 429 signal and CDN raise-freeze detector beside CF-181)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** INV-37, INV-165, INV-166, INV-167, INV-168, INV-187; REQ-C3-04, REQ-C3-05, REQ-C3-08, REQ-C3-10, REQ-C3-11, REQ-C3-12, REQ-C3-14, REQ-C3-17; REQ-K3-15 (promoted to MUST), REQ-K3-29; REQ-C4-20; REQ-C5-18; REQ-C6-15. Items: Q-39(a), X1-G-22 (alias OQ-404), Y3-X6, CF-062, CF-183, OQ-350. Ratifies or closes CF-179…CF-186, OQ-079, OQ-082; applies the Q-39(a) closures CF-187, CF-198, OQ-348.
- **Spec:** Part IV (C3 politeness, policy and identity; C4 gateway outcome enum; C6 robots modes); Part XII (K3 acquisition posture)

## Context

- **Q-39(a)** (ledger §Q, 2026-11-30) ruled robots precedence for the crawler as `54_K3` D5 states it. The own-token group governs if present. Otherwise `*` governs, plus any stricter restriction from the first major-engine group. The verdict is never more permissive than `*` (INV-187, INV-K3-g). This is a registered one-line deviation from Exa's documented chain (`17_C3` D3, F1), and K3 owns `major_engine_tokens`. The ruling closes CF-187, CF-198 and OQ-348, and X2 must apply it.
- **58_X1 F7 and X1c-G-3** (X1-G-22) found the case the ruling does not cover. Websets Stage 2 and other durable jobs fetch, through C6's user-fetch identity, URLs that the controller chose and the customer never named. `20_C6` D7 and `54_K3` D5 let only a *user-named* URL bypass generic groups. 58_X1 proposes the subpage rule as a low-stakes q-candidate.
- **The C3 interface.** `17_C3` §12 makes one record (CT-332 `HostPolicy`, plus CT-333 `Verdict`) serve the shapes that `16_C2`, `18_C4`, `19_C5` and `20_C6` had assumed while C3 was absent (OQ-082, Y3-X6). It registers eight deltas (CF-179…CF-186), each resolved from C3's side and awaiting downstream ratification. OQ-079 (cross-vbucket address budgets) was answered by `17_C3` D8.
- **Headers and outcomes.** `18_C4` §4's stored-header allow-list lacks `Content-Usage` (CF-183), which C3 needs to build CT-337, and `cf-mitigated` (CF-062), which C5 needs for challenge detection. C4's closed outcome enum lacks `payment_required_402` and `challenge(kind)` (CF-062; `19_C5` D11; REQ-C5-18).
- **Crawl-delay.** `17_C3` D7 honours crawl-delay up to one day. OQ-350 asked whether that is right.

## Decision

**D1. Crawler precedence (applies Q-39(a)).** For the crawler identity in modes `background`, `subresource` and `admission`:
1. if the file has a group for our crawler token, that group governs alone (RFC 9309 semantics inside the token: merge every group naming it, most-octets match, allow on ties; `17_C3` D3);
2. otherwise the effective verdict is the `*` verdict (no `*` group means allow), **AND** the verdict of the first token in `major_engine_tokens` that the file names, when that group is more restrictive for the path.

The effective verdict is therefore never more permissive than `*` (INV-187).
- `major_engine_tokens` is a K3-owned, signed policy artefact (CT-336; PROPOSED order `Googlebot`, `Bingbot`). Widening it needs two reviewers (REQ-K3-29).
- C3's precedence artefact gains the mode `compose: most_restrictive_with_star` (`54_K3` D5). The matcher is still asked about one token at a time (chain, never union; `17_C3` D3, §7.1).
- REQ-K3-15 becomes **MUST**.
- Conformance fixtures:
  - own `Disallow: /` plus `Googlebot Allow: /` → DISALLOW;
  - no own group, `* Disallow: /`, `Googlebot Allow: /` → DISALLOW (C3-FD-3, where Exa's chain would crawl);
  - no own group, `*` allows, `Googlebot Disallow: /x` → DISALLOW on `/x`.
- C3 counts verdicts where Exa's chain and this rule differ (`54_K3` D5 detect). The identity page (CT-338) publishes the chain and the deviation.

**D2. User identity: two modes, chosen by URL provenance (extends Q-39(a) to job-originated fetches; closes X1-G-22).**

| Mode | Chain | Applies to |
|---|---|---|
| `named` | own user token → no rules | (i) URLs literally present in the customer's request (Contents `urls`/`ids`, Websets import rows, Agent input URLs); (ii) results of the customer's own synchronous Search request that the request asked to fetch live (`20_C6` D7, confirmed by `54_K3` D5), and, by this ADR, the same for the retrieval step of a synchronous Answer request, which is bounded by its own result count in the same way |
| `subpage` | own user token → `*` → no rules | C6 subpage expansion (`20_C6` D8), and **every job-originated URL**: any URL a durable job, agent loop or controller step chose, including URLs taken from search results inside a job (I2 Research and Agent, I3 Websets stages, I4 tool calls) |

- **Carriage.** The I4 tool-call envelope (CT-272) and H2's `ExecContext` (CT-221) carry `url_provenance ∈ {customer_named, request_result, job_selected}`. `47_I2` D9's URL-provenance rule is the producer side. C6 `Resolve` (CT-104) maps `customer_named` and `request_result` to `named`, and `job_selected` to `subpage`. A missing provenance maps to `subpage` (fail safe).
- **UNKNOWN robots state.**
  - `named` proceeds without waiting (`20_C6` D7). Its observation records `robots_state = unknown`, with no `robots_obs_id` (D6).
  - `subpage`, and so every job-originated URL, is **fail-closed** (INV-166). C3 schedules the crawler's robots fetch for the authority at admission priority. The user identity never fetches robots (`17_C3` D2). A job step receives a typed retryable outcome and retries after the verdict lands. A synchronous subpage expansion skips the URL under its existing disclosure.
- A `*` crawl-delay governs `subpage` mode (`17_C3` D7, Δ8).

**D3. Crawl-delay (closes OQ-350).** Crawl-delay from the group D1 or D2 selects is honoured for the identity that group governs:
- as a minimum interval with one outstanding request;
- clamped to [0.1 s, 86,400 s];
- as a share limit inside the host's shared bucket, so `cap_rate` is unchanged (`17_C3` D7; REQ-C3-11).

`limit_reasons = crawl_delay` is exported, and T_max misses it causes are counted (ADR-006). This is the more polite reading, consistent with Q-39(a)'s principle that we never take the more permissive option when an owner has expressed a preference.

**D4. The C3 interface is ratified (closes Y3-X6 and OQ-082; ratifies CF-179…CF-186; closes OQ-079).**
- CT-332 `HostPolicy` is the single per-host record for C2, C4, C5, C6 and K2.
- **CF-179:** C2 plans against `crawler_rate_max`, not `cap_rate`, and fences on the per-host `policy_epoch`, distinct from the vbucket `owner_epoch`.
- **CF-180, OQ-079:** per-address and operator limits are group-budget leases (CT-334). The kinds are `ip`, `operator`, `subresource_host` and `user_region`, with leases ≤ 10 s. Shared-hosting and operator groups are budgeted, and CDN anycast is exempt from address budgets (`17_C3` D8). C4 D1's IP-budget service is subsumed.
- **CF-181:** the gateway reflex on 429/503 pauses until `Retry-After` and halves the host rate. C3 reconciles within one 10 s window through CT-093. Stale HostPolicy freezes, then clamps to `r₀` past 10 min (`17_C3` D12; INV-168).
- **CF-182:** key removal is bounded by verifier caches (≤ ≈ 10 min end to end), and there are four identities (CT-094 mechanism; CT-338 semantics).
- **CF-184:** first-party render requests are admitted by the render-view budget (CT-098 `render_view_token`). ADR-004 states the per-host bound that results.
- **CF-185:** a robots-fetch 429 maps to `unreachable_hold`, and an HTML 200 with no rules maps to `suspect`. C3 owns the mapping, and C4 reports status, content type and parse flags.
- **CF-186:** `user_rate_max = min(0.5 × cap_rate, 1 / crawl_delay_user)`, and subpages obey a `*` crawl-delay. ADR-005 restates C6's numbers.

**D5. Header allow-list and the outcome enum (closes CF-062 and CF-183).**
- **Stored-header allow-list.** `18_C4` §4 and REQ-C4-20 add `Content-Usage` (the AI-preferences header, parsed into CT-337) and `cf-mitigated` (challenge detection, `19_C5` D11). Every other rule of the allow-list stands (`Set-Cookie` and credential echoes are never stored).
- **Outcome classes.** The closed outcome enum of CT-091 and CT-092 adds:
  - `challenge(kind)`, where `kind` is the class C5 detected: a header-declared challenge or an interstitial fingerprint;
  - `payment_required_402`, never paid at C0 (`54_K3` D5). The host moves to `blocked` (REQ-C3-10).

  Both are definitive: there is no retry, no render to work around them, and no change of identity, address or fingerprint (INV-37).
- **Typed non-attempt outcomes.** C3's admission holds `robots_unreachable_hold`, `host_backoff` and `group_budget_wait` (CT-092 as refined by `17_C3`) are non-attempt outcomes in the `policy_skipped` family (`18_C4` D10). They cost no host budget, and they feed ADR-006's counted-reason enum.

**D6. Verdict provenance (refines INV-167).** Every observation from an admitted fetch records `robots_state`, `robots_obs_id` (null only when `robots_state = unknown`, which only `named` mode can admit), `policy_version` and `policy_epoch` (REQ-C3-14). The robots mode (`background`, `subresource`, `admission`, `named`, `subpage`) and `url_provenance` are recorded alongside, so every verdict can be replayed with the reference matcher (`17_C3` D3).

## Consequences

- **Coverage loss on hosts with `* Disallow /` and a permissive engine group.** It is a policy choice, measured by C3's divergence counter and by K1 on gated slices. The operator can switch modes by artefact, with no code change.
- **Job-originated fetches respect `*`.** A Websets or Research job cannot crawl thousands of `*`-disallowed URLs under the user identity, which `20_C6` F3 says the user identity is not for. A job's first touch of a new host waits for one robots fetch. That costs seconds, against job deadlines measured in minutes.
- INV-166 and INV-187 hold on walk (c) once this lands. Every user-identity fetch carries its provenance, which K2 can audit.
- Two new header fields and two new outcome classes go into C4's closed enum. Consumers that switch exhaustively on the enum (C2's status ladders, C3's signal table, D1, K2) must add the cases.
- Honouring crawl-delays of up to a day makes T0 refresh impossible on a few hosts. The misses are counted, not hidden.

## Alternatives considered

- **Exa's chain exactly** (`17_C3` D3 option (c)). Ruled out by Q-39(a): it crawls sites that excluded everyone except a named engine.
- **RFC-strict** (own → `*`). Lost because it ignores a major-engine group that is stricter than `*` (`54_K3` D5).
- **Job-originated URLs as `named`.** Lost because it automates generic-group bypass at job scale, against the user identity's documented purpose and Q-39(a)'s principle.
- **Job-originated URLs under the crawler identity.** Lost because job fetches egress in the caller's region on the user identity's budget and reserve (HD-11), and the wire identity must match the chain applied (INV-32, INV-37).
- **Crawl-delay capped at 300 s** (Heritrix). Lost because it fetches 12× faster than an owner who asked for 3,600 s (`17_C3` D7).
- **Separate per-identity budgets instead of leases.** Lost because the host would see the sum of identities (HD-11; `17_C3` D5).

## Revisit trigger

- The operator overrules Q-39(a), or the X1-G-22 extension, at G2 or later. Switch the precedence artefact's mode, and keep D2's provenance plumbing.
- K1 attributes a gated-slice regression to precedence-divergent hosts, or C3's divergence counter exceeds 1% of T0 hosts.
- Exa changes its documented user-fetch robots posture, or a standard user-agent token convention for AI agents' user-triggered fetches is published.
- A new header carrying a usage or anti-bot signal becomes common enough that the allow-list must grow (C5's challenge-detection miss rate is above 1%).
