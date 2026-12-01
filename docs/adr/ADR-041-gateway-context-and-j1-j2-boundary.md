# ADR-041: Gateway context and the J1/J2 boundary

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-J1-01, REQ-J1-02, REQ-J1-23, REQ-J1-25, REQ-J1-26, REQ-J2-01, REQ-J2-02, REQ-J2-12, REQ-J2-15, REQ-J2-16 (amended here); INV-147, INV-149, INV-10, INV-8, INV-6
- **Spec:** Part XI (platform shell); Part III (contracts map: CT-041, CT-287, CT-290, CT-295 and the seams in point 8)

## Context

J2 was written before J1 existed, so it *assumed* a split of ownership (OQ-306 = OQ-J2-1):
- J1 owns key verification at runtime, admission, metering and the runtime side of the error registry;
- J2 owns the tenant model, the definition of the context object, and the directory feed.

J1 was folded in the same pass, and its D2 is consistent with that assumption. What remains are the overlaps and gaps Y10 §9.3 lists:

- **Two context objects (Y10 X-5).** CT-287 `AdmissionContext` (J1) and CT-290 `TenantContext` (J2) overlap on team, key, region, data class and profile. Both are handed to H2, I4 and C6.
- **Error-registry coverage (Y10 X-8).** J2 introduces refusals that J1's gateway-owned tag table (`50_J1` D9) does not list. J2 also places a geo-block and a key checksum *before* J1's S0, while REQ-J1-01 assigns the request id "before any other stage".
- **Two usage stores (Y10 X-9).** J1's `UsageAggregate` and J2's CT-295 both serve `/api-keys/{id}/usage`, and their residency rules differ. J1 keeps per-key aggregates in their region of origin and sends only team totals home. J2 lets hourly aggregates cross.
- **Two cardinalities (Y10 X-6).** Key counts are 10⁶ (DI-402) vs 3×10⁵ (DI-404). J1 sizes the fleet in nodes (≈ 6 busy nodes, `50_J1` §2), and J2 counts processes (~1,000, A-J2-4).
- **Dashboard scope (Y10 X-10).** J2 adds a credits screen and a team screen. The SC-041 text does not name either.
- **Unowned seams (Y10 X-11).** CT-226 (H2 shed vs J1 S2 shed), CT-271 (envelope lease), CT-108 (live quota config), CT-155 and CT-153 (instances unnamed), CT-252, CT-277, CT-285, RK-048, RK-102, OQ-086 and OQ-100.

ADR-040 fixes the key contract. This ADR fixes the boundary around it.

**Items disposed here:** OQ-306, Y10-X5, Y10-X8, Y10-X9, Y10-X6, Y10-X10, Y10-X11.

Evidence class: E5, over the notes `50_J1` (§6.1, D1, D3, D6, D7, D9) and `51_J2` (§3, §5.1, §5.5, §5.7–§5.9, D1, D3, D7), and over Exa's EU residency disclosure (`51_J2` F4, E1), which is evidence only after Q-43(c) (ADR-074).

## Decision

**1. The boundary (OQ-306, confirmed as J2 assumed).**

| Owner | Owns (contracts) |
|---|---|
| **J1** (gateway runtime) | Stages S0–S11. Key verification at runtime: the lookup and the deny-channel check (ADR-040). Admission: GCRA cells, queue-before-reject, synchronous concurrency leases. Spend leases and the credit ledger. The metering pipeline and the usage store. The billing boundary. The runtime of the error registry: tags, serialisers, retry classes. Contracts: CT-012/CT-041, CT-013/CT-042, CT-026, CT-043, CT-044, CT-049, CT-055, CT-058, CT-287, CT-288, CT-289, CT-295 |
| **J2** (developer surfaces and tenancy) | The tenant model (team, keys, standing). The CT-290 schema. The key directory feed and both of its channels (CT-293, ADR-040). The key format and lifecycle (CT-014/CT-052, with K3 custody). Data-handling classes (CT-292). The OpenAPI source (CT-291). SDKs, MCP, the admin API and the dashboard: CT-015/CT-050, CT-051, CT-296, CT-046. Team standing (CT-294) |
| **K3** | the secret-custody register, the leak policy and the spike rule (`54_K3` D9) |

**2. One context object: CT-290 ⊂ CT-287 (Y10 X-5).**
- **CT-290 `TenantContext`** is the identity-and-policy part. It is bound once, at the end of S4, after authentication (S3) and the team and region checks (S4) succeed. Its fields:
  - `team_id`, `key_public_id`, `credential_generation` (ADR-040);
  - `principal_kind ∈ {api_key, service_key, oauth_grant, dashboard_session}`;
  - `region`, `data_class`, `plan`, `standing`, `profile`, `integration{tool, client}`.

  It is immutable and never carries the secret.
- **CT-287 `AdmissionContext`** is CT-290 plus the admission-time fields, attached at S9:
  - `requestId`, endpoint class, criticality, remaining deadline, `queueMs`;
  - `spendLeaseId` (synchronous) or `envelopeLeaseId` (jobs);
  - `priceVersion`.
- **The rules apply to both objects.**
  - A context is signed whenever it crosses a process boundary, by a region key or by mTLS-attested metadata.
  - Services accept a context only from the gateway or from the job runtime (REQ-J2-01).
  - H2, I4 and C6 take CT-287. Emit libraries and tenant-scoped stores take the embedded CT-290 (INV-147; REQ-J2-02).
- **Jobs.** The job runtime persists CT-290, as of job creation, with the job. It revalidates the context at every step against the credential state and the team's standing (ADR-040).

**3. Stage order around S0 (Y10 X-8).** S0 always runs first, so every response carries `x-request-id`, including edge refusals (REQ-J1-01 stands). J2's edge stages are placed inside J1's pipeline:

| Stage | Check | Refusal |
|---|---|---|
| S0 | request id, `t_req`, size caps; path redaction (ADR-040) | — |
| S0a | geo-block (sanctions) | `403 REGION_BLOCKED` |
| S1 | route match | `404` / `410 ENDPOINT_REMOVED` |
| S2 | overload gate (point 7) | `503 SERVICE_OVERLOADED` |
| S3a | credential format and checksum, with no lookup. J2's "per-IP limiter on 401s" is J1's network cell, charged here at a 401-weighted cost | `401 INVALID_API_KEY`; `429` from the network cell |
| S3 | lookup, then the deny channel | `401 INVALID_API_KEY` |
| S4 | team standing | `403 TEAM_BLOCKED` (`REGION_MISMATCH` is withdrawn with region-pinned keys, ADR-074) |
| S5 | parse, validate, profile and beta tokens; then the data-class profile (`51_J2` §5.1) | `400`; `403 FEATURE_DISABLED` (plan or data class); `403 FEATURE_NOT_IN_REGION` (region bundle); `400 SECRET_IN_URL` |
| S6–S11 | unchanged (`50_J1` §6.1) | — |

A block enforced by a network layer in front of the gateway, which cannot run S0, is outside the API contract and emits no registry tag. Exa's non-JSON WAF page is the precedent (`51_J2` §5.9). REQ-J1-02's ordering rule ("S4 before parsing and metering") is unchanged.

**4. Error-registry additions to CT-041 (Y10 X-8).**

| Tag | Status | Stage | Envelope | Billed | Retry class |
|---|---|---|---|---|---|
| `REGION_BLOCKED` | 403 | S0a | core (Agent routes' 403s already use the core envelope, `11_B1` F1) | no | do not retry |
| `FEATURE_NOT_IN_REGION` | 403 | S5 | core | no | retry later: a home-only operation (Snapshot) reached another region, which happens only on misrouting or home loss (ADR-007 D2; ADR-074) |
| `SECRET_IN_URL` | 400 | S5 | core. Agent routes: `AgentErrorResponse` with `type`/`code` `INVALID_REQUEST`, and the tag in `extended` | no | fix the request |
| `API_KEY_BUDGET_EXCEEDED` (existing) | 402 | S8 | existing | no | after a budget change. Adds `extended` `detail.reason ∈ {budget, key_exposed}` |

- **Stop reasons are not error tags.** `credential_revoked`, `key_exposed_clamp`, `ceiling_reached` and the other stop reasons go to the stop-cause table (ADR-043) as `extended` `stopReason` values.
- **Each tag is a generated registry constant.** The core tag set is open (`11_B1` D4), so these additions are valid in `compat`. Closed Agent enums are never widened: a new tag maps onto an existing value (INV-18).

**5. One usage store, with one regional rule (Y10 X-9; the residency rule is withdrawn by ADR-074).**
- **The store.** J1's `UsageAggregate` is the only store. It is keyed `(team, key, unit, priceId, region, priceVersion, hour)` (`50_J1` §5). CT-295 is its *read model*: the projection `(team, key, price, hour)` that serves `/api-keys/{id}/usage` (180 days, by price id) and the dashboard. CT-295's producer-owner is J1. J2 owns the admin operation that exposes it.
- **Regional rule.** Raw metering events stay in their region of origin (REQ-J1-25, kept as data minimisation). Per-key hourly aggregates and per-team hourly totals replicate to the home region as ids and numbers, so the home region serves CT-295 for teams whose traffic the front door splits across both regions (ADR-074). The stricter rule for region-pinned teams is withdrawn with pinning (Q-43(c)).
  - Per-team totals are what the ledger and the billing boundary need. Per-key aggregates at home are what one read model needs once no team is pinned.
- **REQ-J2-16 amended:** its residency sentence is withdrawn (ADR-074). REQ-J1-25 stands.

**6. One value per cardinality (Y10 X-6).** These are DI deltas to ADR-054; this ADR does not edit the worksheet.
- `api_keys_total` = 10⁶ (DI-402). It is the upper of the two notes' values, so the directory sizes at ≈ 0.5 GB per replica, and both notes' "fits in memory" conclusion holds. DI-404's 3×10⁵ is withdrawn as a row.
- The gateway fleet becomes two rows: `gateway_nodes_region` (≥ 3; ≈ 6 busy 16-vCPU nodes at the design point, `50_J1` §2) and `gateway_procs_per_node` (hypothetical). `gateway_procs_total` is derived from them and replaces A-J2-4's ~1,000.
- Revocation fan-out is counted in processes. Batching by epoch is the right design at either scale (`51_J2` §2), so no decision changes.

**7. Shed layers (Y10 X-11, CT-226).**
- **Shed once.** A request is shed at most once, at the first layer that refuses it, with one tag: `503 SERVICE_OVERLOADED` plus `Retry-After`, unbilled.
- **J1 S2** sheds before authentication. It acts only on (i) gateway-local overload and (ii) **H2's published admission signal** (CT-226), in H2's criticality order (batch → deep → auto → lite). S2 never computes its own estimate of backend load.
- **H2's `admit()`** is authoritative over execution units for every request that passed S2 (`41_H2` D10).
- **Controls and jobs.** `jobs-control` traffic is shed after `lite` (ADR-043). Job tool calls reach H2 through I4 at JOB criticality, so they never pass S2.

**8. The unowned seams get owners (Y10 X-11).**
- **CT-271 envelope lease.** J1's lease broker serves job-scoped leases in ADR-043's rolling chunks. CT-271 stays I4's budget-ledger API. The J1 side needs its own contract row: requested from the consolidator in the cluster file (§6), not numbered here.
- **CT-108 live quota config.** The per-team live-fetch quota (C1, `51_J2` §5.9) is a field of J2's tenant model. It reaches each region on CT-293's epoch channel, and C6 consumes it. CT-108 itself is owned by the acquisition cluster.
- **CT-155 and CT-153.** ADR-040's deny channel and epoch channel are CT-155 broadcast-table instances. J1's billing outbox (`50_J1` D8) is a CT-153 outbox-relay instance.
- **CT-252 and CT-277.** J1 reads neither directly.
  - Effort prices reach J1 only through I4's reservations and metering lines.
  - COGS (CT-277) reaches J1 only in the hourly reconciliation report. Nothing is billed from COGS.
- **CT-285.** The code-context SDK helper is generated from CT-291 using I5's recipe. J2 packages it, and I5 owns the recipe.
- **RK-048.** The gateway uses the one URL normaliser that ADR-008 names. There is no gateway-local normaliser.
- **RK-102.** J2's sink registry and canary audit (CT-292; REQ-J2-08, REQ-J2-09) are registered as its mitigation.
- **OQ-086 and OQ-100.** J2's only part in either is CT-108's per-team quota field. The values stay with the rows the registers route them to.

**9. Dashboard scope (Y10 X-10).**
- **What it covers.** The minimal dashboard has these screens:
  - keys;
  - usage;
  - credits;
  - a read-only team screen: region, data class, the standing banner, and the ZDR toggle where the plan allows it.

  Each screen is a pure client of an admin operation that B1 §4.13 already lists: `/api-keys*`, `/usage`, `/credits`, `/team`.
- **SC-041's text** is clarified to "a dashboard beyond keys, usage, credits and team settings".
- **What stays NG:** members, roles, invitations, invoices and playgrounds.
- **No new operation** is added, so this is a clarification, not a scope change (Q-25).

## Consequences

**Good.**
- One context object to sign, validate and fuzz, carried by H2, I4 and C6 in one shape. INV-147 has one key-construction path.
- Every refusal the shell can emit carries `x-request-id` and exactly one registered tag (INV-8).
- One usage store and one regional rule.
- One worksheet value per cardinality. Both notes' arguments hold under it.
- No request is shed twice or shed by two layers with different tags.

**Costs and risks.**
- CT-287 grows: it now carries the full CT-290 and is signed. This adds roughly a kilobyte per internal hop, which is negligible at the design point.
- S2 depends on H2's signal. If the signal is stale, S2 falls back to gateway-local overload only, and H2's `admit()` remains the guard.
- The home region serves every team's usage read model, so the dashboard needs no regional routing (ADR-074).

**Hand-offs.**
- ADR-054 takes point 6's rows.
- ADR-066 takes the names `TenantContext`, `AdmissionContext` and `credential_generation`.
- The consolidator numbers the J1-side envelope-lease contract row.

## Alternatives considered

- **Keep two context objects** with a documented overlap. The fields drift, the signing rules diverge, and services must decide which object is authoritative for `region` and `data_class`.
- **Make CT-287 the only object.** Emit libraries and stores would then depend on admission-time fields they must not key on, such as `queueMs` and the lease ids.
- **Put J2's edge stages before S0** (J2 §5.1 as drawn). Refusals would lose `x-request-id`, which breaks REQ-J1-01 and makes edge refusals untraceable.
- **Keep per-key aggregates in their region of origin** (J1's rule, first adopted here for pinned teams). Not adopted after ADR-074: with no pinned teams a team's traffic may span both regions, and one home read model is simpler than a dashboard that merges two.
- **J2's 3×10⁵ keys.** It is a narrower margin for the same conclusion.
- **Independent shedding at S2 and H2.** It risks double-shedding, and two tags for one overload.
- **Leave the seams for later rows.** Y10 X-11 shows that no later row owns them.

## Revisit trigger

- A K1 probe or a delta round shows that Exa validates *after* admission, or puts geo-blocking inside its API envelope. Reorder S5 against S7 (`50_J1` open question 2), or move S0a.
- A region outside the US or a data-residency contract is added (ADR-074's revisit trigger). Restore a regional rule for the affected teams.
- H2's admission signal is stale on more than 1% of S2 decisions during an overload drill.
- The measured key count per team exceeds 10, which makes 10⁶ keys an undercount at 10⁵ teams.

- **Amended by:** ADR-077 (X9, tenant-private corpora): CT-290 `TenantContext` gains `corpus_grants`, resolved at bind time from key scopes `corpus:<id>:read|write`.

- **Amended by:** ADR-081 (item 2; Q-51): the K1 probe in the revisit trigger runs only with the reference provider's written permission.
