# ADR-033: Result and generative caching: one cache key, tenant scope, a release-bound TTL, bounded staleness, the semantic-cache deferral and prompt-keyed gateway caches

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-H1-03, REQ-H1-04, REQ-H2-16, REQ-B4-15, REQ-B1-13, REQ-B1-14, REQ-I1-30, REQ-I4-24; DI-133, DI-319, DI-320; items CF-124, CF-125, CF-126, CF-127, OQ-240, Y8-X8, CF-135, Y9-X9; ratifies and closes CF-123
- **Spec:** Part IX (H2 result cache and coalescing; H5 caches); Part X (Answer caching; I4 gateway caches); Part II (worksheet rows `result_cache_ttl_s`, `result_cache_hit`); Part III (the HLD v2 serving line)

## Context

Four notes specify caching, and HLD v1 states the hit rate.

- **Two keys (Y8-X8).**
  - REQ-H1-03 defines `normalizedRequestKey = H(normalised text, hard parameters, type, profile, contents options, region)`.
  - REQ-H2-16 keys on "the canonical request with every option and profile, the tenant, the policy class, the freshness policy, the template version and the bound `R`".
  - `11_B1` D9 keys on the tenant *policy class*. A6-108 and DI-133 require tenant scope (CF-124).
- **The deny epoch.**
  - `12_B4` D10b and REQ-B4-15 key caches on the removal epoch.
  - HLD v1 Y2 C4, accepted under Q-38, says removal is filtered at read and the epoch is never part of a key.
  - `40_H1` D2 follows C4 (CF-123, resolved).
- **TTL and hit rate (CF-126).** The worksheet has `result_cache_ttl_s` = 3,600 and `result_cache_hit` = 0.10, and HLD v1 §6.2 quotes 10%. `41_H2` DD5 shows that a cache bound to `R` lives only 60–120 s under Δ ≈ 60 s, so the realisable hit rate is ≈ 3–5%.
- **Bounded staleness (CF-127, OQ-240).** The reference's cache lifetime is undocumented (`41_H2` F12). H2 left a bounded-staleness variant to X2, because it amends RM-F.
- **Semantic cache (CF-125).** HLD v1 §8 D10 and REQ-B4-15 (SHOULD at C0) add a session-scoped semantic cache. `41_H2` DD5 shows that it breaks `11_B1` D9's ranking stability, and that it would be a silent mode change (INV-8).
- **Generative caching (CF-135, alias Y9-X9).**
  - `45_I4` D9: "no generative response cache at C0".
  - `46_I1` D11 lets exact Answer repeats hit H2's tenant- and release-scoped cache.
  - `44_H5` D9 and D10 already send summary repeats there.

## Decision

1. **One result-cache key.** H1 owns the projection and H2 owns the scope fields:

   `ResultCacheKey = H( normText, FilterSpec digest (CT-316; every hard parameter verbatim), type → tier profile, response profile, contents options, freshness policy class, userLocation, region, tenant_id, tenant policy class {compliance profile, moderation}, R, M )`

   - **Surface extensions.** Search with `outputSchema` adds the schema digest and the stream flag. Answer adds the alias, the `systemPrompt` digest, the `outputSchema` digest and the `text` flag (`46_I1` D11).
   - **`M` is explicit.** One release may carry two bindable model sets during an embedding cutover, so `R` alone no longer separates spaces. ADR-016 item 3 makes this a delta for the result-cache owner.
   - **Never in the key:** the deny epoch (Y2 C4; **CF-123 is closed** on this text), the wall clock, `requestId`, and the router release as a separate field (the manifest names it, ADR-032 item 8, so `R` covers it).
   - **Coverage property.** The key never omits a request field that can change the response (`11_B1` D9). A per-parameter key-coverage test is part of REQ-H1-03's acceptance.
   - **Which `(R, M)`.** The lookup takes `M` from the region's `model_set_target` cohort pointer and evaluates `R` by the binding rule (ADR-034, ADR-016). Both are reads of the in-memory serving directory. A miss proceeds to bind with that same `(R, M)`. A hit is therefore a read of exactly one read set (INV-11).
   - REQ-H1-03 and REQ-H2-16 both cite this definition instead of restating it. The coalescing table uses the same key.
2. **Tenant scope.** `tenant_id` is in the key (CF-124; DI-133; A6-108). `11_B1` D9's key text reads "the tenant id and the tenant policy class". There is no wire change. ZDR tenants never populate or hit the result cache or the coalescing table; they get the request-scope memo only. This is the working default, and its ruling (OQ-241) belongs to J2 and K3.
3. **A release-bound TTL.**
   - An entry is reachable only by requests whose lookup evaluates the same `(R, M)`.
   - Its lifetime is ≤ min(hot retention of `R`, `result_cache_ttl_s`), and the effective lifetime is 60–120 s.
   - DI deltas to ADR-054: DI-319 (`result_cache_ttl_s` 3,600 → 600, a cap) and DI-320 (`result_cache_hit` 0.10 → 0.05, which K1 measures).
   - Consequences for the numbers: HLD v2's serving line reads "result-cache hit ≈ 5% (K1 measures)"; executions rise by ≈ 148/s mean (+3.5% of `exec_total`), ≈ 370/s at peak; cache RAM falls to ≈ 7 GB per region; H1's encoder saving halves, from ≈ 470 to ≈ 235 encodes/s (synthesis arithmetic on `40_H1` DD-1).
   - Caching reduces mean cost, not p99.
4. **Bounded staleness is not adopted (CF-127, OQ-240).** Hits stay strict-`R` at C0 and C1. A hit bound to `R_{n−1}` while admission would bind `R_n` changes RM-F's "newest activated release" guarantee (`14_B3` D5). Recovering ≈ 5 points of hit rate does not justify that change before K1 has measured the exact-repeat gap distribution. Exa's ≈ 100 s hits stay a dated, lens-only comparison (Q-14). Any later adoption is a new ADR amending RM-F, with `s_max` ≤ 2Δ and the older `R` named in the token.
5. **No semantic answer cache; candidate reuse at C1 (CF-125; a G2 candidate).**
   - REQ-B4-15 is amended to: *the service keeps an exact-normalised result cache (SHOULD, C0) keyed per item 1, without the removal epoch*.
   - The session-scoped semantic part moves to **C1 as opt-in candidate reuse** (`41_H2` DD5). A near-duplicate query in the same tenant, the same session and the same `(R, M)`, with an identical `FilterSpec` digest, may reuse the cached **candidate ids**. Rerank, filters, deny and hydration then run for the current query.
   - Candidate reuse is never used for QC-02, QC-07 or QC-08. It is labelled in `extended`, and it is off unless the tenant opts in.
   - HLD v1 §8 D10 ("an exact-normalised cache plus a session-scoped semantic cache") is amended to match.
6. **Generative caches: two scopes, two owners (CF-135, Y9-X9).**
   - **(a) Prompt-keyed caches at the LLM gateway** are governed by `45_I4` D9. Prefix and KV caching within tenant boundaries are allowed; there is no generative response cache at the gateway at C0; the template lint and the cache-salt test apply (REQ-I4-24).
   - **(b) H2's request-level cache** may store a generated output (Answer, summaries, `outputSchema` synthesis) for non-ZDR tenants, under item 1's key (`46_I1` D11). A hit re-checks every result and every cited result against the current deny set, and any suppressed member turns it into a miss. It replays streamed text as deltas and is billed in full (`11_B1` D6). Generative stages carry no stability guarantee (`11_B1` D9), so a hit is a cost optimisation and never a promise of identical text. The entry dies with `R`.
7. **Removal is enforced at read time for every cache.** That covers the result cache, generated entries and H5's query-less highlight cache (REQ-H5-24). The epoch is never keyed (INV-4).

## Consequences

- **Good.**
  - There is one key that every surface extends additively, and one set of rules for every cache.
  - No cache can serve a removed item, serve another tenant's ranking, or serve a ranking from a release the request did not bind (INV-4, INV-11, DI-133).
  - The I4/I1 conflict dissolves, because the two notes were describing different caches.
- **Bad.**
  - The hit rate stays low, at ≈ +3.5% executions.
  - Agents that rephrase within a session get no reuse until C1's opt-in.
- **Worksheet and HLD deltas go to ADR-054:** DI-319, DI-320, the serving line, and the halved H1 encoder saving.
- **Text amended (the coordinator folds):** `11_B1` D9 key text; REQ-B4-15; HLD v1 §8 D10; REQ-H1-03 and REQ-H2-16 (cite item 1); HLD v1 §4.1, which moves "exact-repeat result cache" from the H5 line to the H2 line.

## Alternatives considered

- **A TTL-only cache keyed without `R`.** Rejected: it serves rankings from an unbound release (INV-11) and breaks `11_B1` D9.
- **Keying on the deny epoch (`12_B4` D10b).** Rejected under Y2 C4: it flushes the cache on every suppression, and read-time filtering is already exact.
- **Policy-class scope only (`11_B1` D9 as written).** Rejected: a shared entry's timing reveals another tenant's query, and ZDR handling becomes complex.
- **Bounded-staleness hits now (`41_H2` DD5 option c).** Deferred. It amends RM-F for an unmeasured gain.
- **A semantic answer cache at C0.** Rejected: RK-029 (a different question gets the same answer), and it breaks ranking stability.
- **No caching of generated outputs at all** (a strict reading of `45_I4` D9). Rejected: I4's reasons (cross-tenant leakage, nondeterminism, silent behaviour change) apply to prompt-keyed gateway caches, not to a tenant- and release-scoped exact repeat.

## Revisit trigger

- K1 measures the exact-repeat hit rate below 2% or above 8%. ADR-054's value is then corrected.
- K1's gap distribution shows that ≥ 50% of exact repeats arrive after one Δ but within 2Δ. A bounded-staleness ADR is then considered.
- G2 rules CF-125 differently from this ADR's default.
- J2 or K3 rules that ZDR tenants may use the in-memory cache (OQ-241).
- A provider-side or self-hosted gateway feature makes a prompt-keyed response cache tenant-safe and deterministic.

- **Amended by:** ADR-077 (X9, tenant-private corpora): item 1 key gains the read-set field `TC` (corpus versions); item 6(b)'s read-time re-check also drops a hit whose private members include a document past the corpus tombstone watermark.

- **Amended by:** ADR-081 (item 2; Q-51): the Context's bounded-staleness bullet and the Consequences no longer cite a live-API observation; the decision is unchanged.
