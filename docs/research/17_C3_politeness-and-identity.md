# 17_C3 — Politeness, policy and crawler identity: robots per identity, host and group capacity, adaptive back-off, signed identities and site-owner controls

**Stream:** C (Acquisition)
**Ledger rows covered:** C3
**Researched:** 2026-11-30
**Author:** W2 row worker (fresh context) / Claude Opus 5.5 (`claude-opus-5-5`), common brief v3, ROW brief
**Depends on notes:** none as `dep:` rows. Read as inputs: Y2 (HLD v1, the frozen frame: §4 acquisition band, §7 removal anchors, §10 G1 item B12), Y3 §1.2, §2.5 and §4.6 (the assumed C3 interface, OQ-082), 16_C2 (D3, D9, assumed host capacity record), 18_C4 (F1, F2, F7, F10, §3, §4, D1, D2, D4, D6, D10, D11, D12, CT-C4-04/05/06, OQ 3), 19_C5 (F11, D5, D11, §3), 20_C6 (F3, §1, §3, D4, D6, D7, D8, D10), 15_C1 (F9, F11, D8, OQ 9), 14_B3 (F10, D11, REQ-B3-29), 13_B2 + `docs/design/capacity/` (numbers), 08_A6 (A6-020…A6-023 via DI-045…048). The four downstream notes were written without this one; §12 reconciles their assumptions.
**Confidence overall:** high for robots semantics, identity and verification mechanics (the RFC, two IETF WG drafts, Exa's own pages and key directories, three comparable vendors' docs and two OSS implementations agree on the mechanisms); medium for the capacity numbers (B2's 1 fetch/s per host is kept as the starting point; the AIMD constants, class ceilings and group limits are PROPOSED E5); low for the legal posture of AI-usage preferences, which rests on drafts and on one CDN's policy text (the EU directive text was INACCESSIBLE). Exa's politeness internals remain **unknown** beyond "rate-limited per site" and the robots precedence.

---

## Verdict

1. **C3 is policy, not a fleet.** It decides *whether* a URL may be fetched by an identity, and *how fast* a host or a group of hosts may be fetched. It runs as a library inside each crawl cell, beside C1's workbench and C4's gateway, so it needs no network hop. Three small shared services back it: a robots store, a group-budget lease service and a policy-artefact registry. C4 enforces C3's numbers per logical request at egress. C3 never sends a byte (D1).
2. **Robots is fetched once per authority and evaluated per identity.** One cached snapshot per `(scheme, host, port)`, fetched by the owning cell under the crawler identity, serves every identity and mode. The cache lives ≤ 24 h, and refresh-ahead at 80% of the TTL means dispatch never waits on robots for active hosts. At the design point that is **≈ 580 robots fetches/s (≈ 0.5% of attempts)**, bounded above by ≈ 3,500/s if every host row were touched daily (D2, N1–N3).
3. **Failure handling follows RFC 9309, with two deliberate deviations from the letter.** A 4xx means "no rules" and a 5xx or network failure means "complete disallow" (F3). We stop for 12 h, then use the last good copy for ≤ 30 days, as Google does (F4). The deviations are **429 on robots.txt is "unreachable", not "allow all"**, and **a 200 whose body is HTML with no parseable rule is "suspect"**. Each keeps a misbehaving server from turning into an "allow everything" signal (D2).
4. **Group selection is a chain, not a union.** The crawler identity follows Exa's documented precedence: its own token, then the groups of major search engines, then `*` (F1). Apple documents the same Googlebot fallback (F5). The chain stops at the first token that has a group. Google's open-source matcher, given several agents at once, answers "allowed if *any* is allowed" (F11). Using it that way would be a silent permissiveness bug. The user identity has two modes. A URL the user names obeys only a group that names the user token. Subpages fall back to `*` (20_C6 D7, confirmed; D3).
5. **Robots controls crawling, not indexing (G1 B12, Exa-exact).** A Disallow stops background fetches within ≤ 24 h. URLs become `robots_disallowed` outcomes with no network attempt, and nothing is de-indexed. noindex and owner requests remain the removal paths (14_B3 D11). `Sitemap:` records go to C1 (D4).
6. **Capacity is one budget per host, shared by every identity and class.** It is a token bucket (`cap_rate`, `burst`) plus a cap on outstanding logical requests. Inside it, the crawler gets `crawler_rate_max`, which is lowered by any applicable crawl-delay. The user identity gets a **reserved token** it may take ahead of background work, and never more than half the host's rate. Starting values are B2's 1 fetch/s and 2 outstanding. Class ceilings (4, 20, up to 200/s by reviewed allow-list) let large hosts be refreshed (D5).
7. **Adaptation is AIMD, increase only when demand needs it, with a reflex at egress.** On a clean 60 s window, a demand-bound host gains +0.1 fetch/s. A 429 or 503, or more than 5% 5xx or timeouts, halves the rate. Latency inflation multiplies it by 0.75. A 403 burst or a challenge moves the host to `blocked`, probed once per hour, and never evaded. The **gateway applies the halving and the `Retry-After` pause at once**, and C3 reconciles within one 10 s window. A signal can only lower a rate. Only C3 raises it (D6).
8. **Crawl-delay is honoured, although it is not in RFC 9309.** Google and Apple ignore it. Heritrix honours it up to 300 s by default (F4, F5, F10). We honour it from the selected group, for the identity that group governs, as a minimum interval with one outstanding request, capped at 1 day (D7).
9. **Shared infrastructure gets a group budget, which C3 owns** (OQ-079). Addresses that serve ≥ 20 registrable domains outside known CDN networks are `shared_hosting` groups. Operators of PSL private-suffix platforms form `operator` groups. Both draw expiring tokens from a group-budget lease service, and the overshoot is bounded by the outstanding lease. CDN anycast addresses are exempt from address budgets, but never from host budgets (D8).
10. **Renders are budgeted as page views, not as page fetches.** At 1 fetch/s, a render's ≈ 24 first-party subresources would take ≈ 24 s, longer than C5's 10 s settle cap. So a host has a `render_view_rate` (default 0.2 renders/s) and a per-render concurrency of 6. Every subresource is still counted in the host's accounting and its AIMD signals. Third-party asset hosts get a `static_asset_cdn` class with a leased subresource budget, and zonal cache hits cost nothing (D9; refines 19_C5 D5).
11. **Identity mirrors Exa's four documented tokens.** These are a crawler, a crawler-images identity (reserved), a user fetcher and a user-images identity (reserved). Each has its own product token, user agent, **Signature-Agent URL and key directory**. Under Web Bot Auth the URL *is* the identifier origins rate-limit or block, so identities must not share one (F9). Directory responses are cached for 300 s, as Exa's are (F2). **Removing a key stops verification only when verifiers' caches expire**, not immediately (F9; corrects 18_C4 D4) (D10).
12. **Site-owner controls are a published matrix, and AI-usage preferences are recorded, not guessed.** robots groups, noindex, the user-token group, owner requests and `do_not_fetch` are enforced. IETF `Content-Usage` (robots rule or HTTP header) and the CDN `Content-Signal` line are parsed into a per-observation **usage-preference record**. The default mapping is ours and goes to K3: `train-ai` is not applicable (HD-9), `search=n` is a suppression basis, and `ai-use=n` excludes the page from generative inputs. A 402 is never paid at C0 (D11).

---

## 0. Requirements

**Functional.** C3 must:
- (R1) fetch, parse, cache and evaluate robots.txt per authority under RFC 9309, and answer `robots_verdict(identity, mode, url)` for the crawler and user identities. The modes are background, subresource, named, subpage and head-admission (20_C6 D6 condition 6; D7);
- (R2) apply Exa's documented group precedence for the crawler (own token → major engines → `*`), and the user identity's posture (named URLs exempt from generic groups; an explicit user-token group honoured) (F1; 20_C6 D7);
- (R3) implement G1 B12: a Disallow stops crawling within 24 h and never de-indexes; a 5xx robots.txt halts background crawling (REQ-B3-29);
- (R4) publish one versioned per-host capacity record that serves C2 (λ_host), C4 (egress enforcement), C5 (subresource admission) and C6 (user share, subpage clamp) (OQ-082; Y3 §4.6);
- (R5) adapt host and group rates to server signals (CT-093 feedback, `Retry-After`, latency) and to robots crawl-delay;
- (R6) own the cross-vbucket group budget for shared-hosting addresses and multi-domain operators (OQ-079; 15_C1 OQ 9; 18_C4 OQ 3);
- (R7) define the identity semantics (tokens, user agents, robots chains, purpose statements, verification artefacts) that C4's identity registry carries (CT-094; HD-11);
- (R8) turn site-owner controls into enforced policy: robots, noindex (via B3 RM1), the user-token group, `do_not_fetch`, AI-usage preferences, challenges and 402;
- (R9) hand robots `Sitemap:` records to C1 as discovery hints (CT-077).

**Non-functional.**
- **Politeness is a safety property.** No host or group exceeds its admitted rate or concurrency across all identities and classes. Any degraded-mode overshoot is stated in advance (A6-022; DI-047).
- **Fail closed for automation.** No background or subresource fetch is admitted without a fresh ALLOW verdict. Only a user-named fetch may proceed on an unknown verdict, as 20_C6 D7 decided.
- **Zero network on the decision path.** Verdicts and capacity come from cell-local memory. A decision costs microseconds, not a round trip, at 1.44×10⁵ attempts/s peak.
- **Auditability.** Every admitted fetch records which robots snapshot and policy version admitted it (INV-5), so "why did you fetch my page on date D" has an answer.
- **Bounded robots freshness.** A robots.txt change is honoured within 24 h on active hosts (14_B3 F10).

**Boundaries.**
- **C1** decides what is tracked. It holds C3's per-host state in its workbench and drops `do_not_fetch` URLs.
- **C2** decides *when* by value, using C3's `crawler_rate_max` in λ_host.
- **C3** decides *whether and how fast*.
- **C4** decides *who fetches* and enforces C3's numbers at egress.
- **C5** asks C3 about subresource hosts.
- **C6** asks C3 about user-identity verdicts and the reserved share.
- **K3** owns legal ratification, the published text and key custody.
- **B3/E5** own removal bases.

---

## 1. Numbers (worksheet rows cited by id; new inputs labelled)

**From the B2 worksheet (`docs/design/capacity/`, design point):**

| Quantity | Value | Worksheet id | Kind |
|---|---|---|---|
| Fetch attempts | 110,574/s mean; 143,746/s peak | `attempts_per_s`, `attempts_per_s_peak` | E5 |
| Successful fetches | 7.64×10⁹/day | `success_per_day` | E5 |
| Politeness rate per host | 1 fetch/s (hypothetical; "C3 sets it") | `per_host_max_rate` | E5 |
| Concurrently active hosts (lower bound) | ≥ 110,574 | `active_hosts_min` | E5 |
| Host rows in the feature store | 3×10⁸ | `host_rows` | E5 on E4 (Common Crawl saw 41.2M hosts in one 2.2B-page crawl) |
| Bytes per host row | 1,000 B ("politeness and quality state") | `host_feature_bytes` | E5 |
| Fetch bytes | 703.1 TB/day | `fetch_bytes_per_day` | E5 on E4 |
| Live fetches | 1,090/s mean | `live_fetch_per_s` | E5 |
| Renders | 10,615/s | `rendered_per_day` ÷ 86,400 | E5 |

**New in this note** (E5 unless stated; proposed worksheet rows in Register deltas):

| # | Quantity | Arithmetic | Value | Kind | Decision it drives |
|---|---|---|---|---|---|
| N1 | Distinct authorities touched per day | between CC's 41.2M hosts per crawl and `host_rows` 3×10⁸ | **5×10⁷/day** | hypothetical | robots fetch load (D2) |
| N2 | Robots fetches | N1 × 1 per 24 h TTL ÷ 86,400 | **≈ 579/s ≈ 0.52%** of `attempts_per_s` | E5 on N1 | robots is a small fetch class (18_C4 D12) |
| N3 | Robots fetches, upper bound | 3×10⁸ ÷ 86,400 | ≈ 3,472/s ≈ 3.1% of attempts | E5 | bounded even if every host is touched daily |
| N4 | Robots bytes | N1 × 2 KB mean transfer (hypothetical) | ≈ 100 GB/day ≈ 0.014% of fetch bytes | hypothetical mean | robots bytes are noise |
| N5 | Compiled robots cache | N1 × ≈ 1 KB (only groups our chains can select, compiled) ÷ 15 nodes | ≈ 50 GB fleet; **≈ 3.3 GB RAM per node** | hypothetical size | RAM-resident per owner cell; object-store backup (D2) |
| N6 | Hot host policy records | ≈ 10⁶ workbench hosts × 256 B | ≈ 256 MB fleet | E5 (C1 workbench size, 15_C1 D4) | in RAM beside the gateway |
| N7 | Cold host policy records | 3×10⁸ × 256 B | ≈ 77 GB, within `host_feature_bytes` | E5 | persisted with C1's host record |
| N8 | Feedback events | 10⁶ hosts × 1 window per 10 s | ≤ 10⁵/s fleet; ≈ 6,700/s per node | E5 (CT-093 window) | in-cell controller; no central bus (D1) |
| N9 | A large host's demand | 10⁷ served docs × weekly (T1) ÷ 604,800 s; daily (T0) | **16.5/s**; 115.7/s | E5 (13_B2 D2 tiers) | class ceilings above 1/s are needed (D5) |
| N10 | AIMD ramp, 1 → 20 fetch/s | (20 − 1) ÷ 0.1 per clean 60 s | 190 min | E5 (PROPOSED constants) | a large host earns its rate in ≈ 3 h, not instantly (D6) |
| N11 | First-party requests per render | ≈ 40 allowed requests (hypothetical) × 59% first party (19_C5 D5: 41% third party) | ≈ 24 | hypothetical | at 1 fetch/s, ≈ 24 s > 10 s settle cap (19_C5 D7) → render-view budget (D9) |
| N12 | Concurrency needed for a rate | `c = ⌈r × p90_latency⌉ + 1`; at r = 20/s, p90 = 1.5 s | 31 | E5 (Little's law) | concurrency caps derived from rate (D5) |
| N13 | Directory kill-switch window | verifier cache `max-age` 300 s + request signature `expires` 300 s | **≤ 10 min** for a removed key | E2 (F2) + E4 (F9) | key-leak recovery (D10) |
| N14 | Robots stop window after a Disallow | TTL ≤ 24 h | ≤ 24 h + one dispatch cycle | E4 (F3) | B12 clock |
| N15 | Shared-hosting address at default host rate | 5,000 domains on one address × 1 fetch/s | 5,000 fetches/s to one server | E5 | group budget, default 10/s (D8) |

**Sensitivity.**
- N1 is the only number that moves robots load, and it moves linearly: 0.5% at 5×10⁷, 3.1% at the 3×10⁸ ceiling. Neither changes the fleet (C4's 15 nodes).
- The default rate matters more. Lowering `per_host_max_rate` to Heritrix's effective default, 1 request per 3 s (F10), triples the number of hosts that must be active, to ≥ 3.3×10⁵. That fits C1's ≈ 10⁶-host workbench, but it lengthens T0 refresh for mid-sized hosts. So r₀ = 1/s stays, and the AIMD lowers it per host on evidence.

---

## 2. Findings

### F1 — Exa documents four fetch tokens, a three-step robots precedence for its crawler, signature-only verification, and "robots.txt controls crawling, not indexing"

**Claim:**
- ExaSearchBot (page "Last Updated: November 13, 2026") fetches pages on the public web. Pages fetched on a user's request, rather than by crawling, go out as ExaUser, and images are crawled as ExaSearchBot-Images. The user agent is `Mozilla/5.0 (compatible; ExaSearchBot/1.0; +https://crawler.exa.ai/)` and the product token is `ExaSearchBot`.
- **Precedence:** a group addressed to ExaSearchBot first; failing that, the rules set for major search engines; otherwise the `*` group. Robots is "Checked before fetch".
- "robots.txt controls crawling, not indexing." To remove an indexed page, the page says to use a `noindex` robots meta tag or an `X-Robots-Tag: noindex` header; the bot drops the page at its next re-fetch.
- It is rate-limited per site, and it does not attempt to bypass logins, paywalls or CAPTCHAs, and submits no forms (paraphrased).
- Verification: every request is signed (RFC 9421, Web Bot Auth). Providers that support Web Bot Auth validate the bot automatically at the edge, and because verification is cryptographic it "holds regardless of the request's IP address". The contact is an email address, ideally sent from the domain concerned.
- ExaUser (page "Last Updated: November 2, 2026"): it fetches live when a user, or an application built on the Exa API, asks; images go out as ExaUser-Images. ExaUser does not decide what may appear in search (search opt-outs use ExaSearchBot in robots.txt), and because its fetches are user-initiated, "robots.txt rules may not apply". It has its own key directory under `exauser.crawler.exa.ai`.

**Status:** VERIFIED (re-fetch of 18_C4 F1 and 20_C6 F3's sources)
**Evidence class:** E2
**Evidence:** `https://crawler.exa.ai/`; `https://exauser.crawler.exa.ai/` (HTML, text extracted locally).
**Retrieved:** 2026-11-30T01:46:54Z
**Implication for the spec:**
- Four identities, not two. Images are reserved at C0 (18_C4 D12), but their tokens are part of the public contract we mirror (D10).
- The crawler's precedence is a three-step chain (D3). RFC 9309 says a crawler with no matching group "MUST obey" `*` (F3), so Exa's middle step is a deliberate, documented departure. We follow Exa (Q-5) and flag it (OQ 1).
- "Rate-limited per site" is the only politeness disclosure. The mechanism is ours (Q-21).
- No owner-facing rate control is documented beyond robots and email, so owner rate settings are an extension (D11).

**Outline delta:** CORRECTS 18_C4 F1 ("three identities": Exa documents four tokens); CONFIRMS HD-11, G1 B12 and 14_B3 F10.

### F2 — Exa's live key directories: one Ed25519 key each, cached 300 s, and a self-signed directory response with a 300 s lifetime

**Claim:**
- `https://crawler.exa.ai/.well-known/http-message-signatures-directory` returns HTTP/2 200 with `content-type: application/http-message-signatures-directory+json` and `cache-control: max-age=300`. The body has one key: `{"kty":"OKP","crv":"Ed25519", …}`.
- The response carries `signature-input: binding0=("@authority";req);created=1796003225;…;alg="ed25519";expires=1796003525;tag="http-message-signatures-directory"`, so `expires − created` = **300 s**.
- The ExaUser directory has the same shape, a different key id, and its own 300 s response signature.
- `https://crawler.exa.ai/robots.txt` returned "not found".

**Status:** VERIFIED (observed artefacts at retrieval time; they change on rotation)
**Evidence class:** E2 (a live, documented public artefact)
**Evidence:** `curl -D -` of both directory URLs.
**Retrieved:** 2026-11-30T01:47:05Z
**Implication for the spec:**
- Separate key sets per identity are observable fact, not inference (D10).
- A 300 s verifier cache bounds how long a removed key keeps verifying. That is the operative revocation lever (F9; N13).
- One key per directory at retrieval means rotation overlap is not visible right now. Our directory publishes current + next during the overlap (18_C4 D4).

**Outline delta:** EXTENDS 18_C4 F1 (directory cache and response-signature parameters).

### F3 — RFC 9309: product-token group matching with merge, `*` fallback, longest match with allow on ties, 4xx = allow, unreachable = disallow, ≤ 24 h cache, ≥ 500 KiB, and no crawl-delay

**Claim:**
- **Token.** A product token "MUST contain only uppercase and lowercase letters …, underscores … and hyphens" and "SHOULD be a substring" of the User-Agent. Matching is case-insensitive. "If there is more than one group matching the user-agent, the matching groups' rules MUST be combined into one group". "If no matching group exists, crawlers MUST obey the group with a user-agent line with the "*" value". With neither, "no rules apply".
- **Match.** "The most specific match found MUST be used. The most specific match is the match that has the most octets." "If an "allow" rule and a "disallow" rule are equivalent, then the "allow" rule SHOULD be used." With no match, "the URI is allowed". "The /robots.txt URI is implicitly allowed." `$` and `*` MUST be supported, with percent-encoding normalisation rules (§2.2.2–§2.2.3).
- **Other records** (e.g. Sitemaps) MAY be interpreted. Their parsing "MUST NOT interfere": a "Sitemaps" record "MUST NOT terminate a group".
- **Access.** Follow "at least five consecutive redirects, even across authorities", and apply the rules "in the context of the initial authority". 4xx ("Unavailable"): "the crawler MAY access any resources". 5xx or network ("Unreachable"): "MUST assume complete disallow". After "a reasonably long period of time (for example, 30 days)", the crawler MAY treat the file as unavailable "or continue to use a cached copy".
- **Cache.** "SHOULD NOT use the cached version for more than 24 hours, unless the robots.txt file is unreachable." The parsing limit "MUST be at least 500 kibibytes".
- **Security.** REP "is not a substitute for valid content security measures", and robots content is "untrusted content".
- The text has **no crawl-delay** and **no special case for 429**: a 429 is a 4xx and so falls under "MAY access any resources".

**Status:** VERIFIED
**Evidence class:** E4 (standard, September 2022)
**Evidence:** `https://www.rfc-editor.org/rfc/rfc9309.txt` §2.2.1–§2.5, §3.
**Retrieved:** 2026-11-30T01:46:17Z
**Implication for the spec:**
- The parser, the matcher and the access-result state machine are RFC-exact (D2, D3).
- The letter of the RFC lets a rate-limiting server (429) unlock everything. Our 429 rule follows Google's exception (F4).
- Rules that are not in any group are ignored. Our own records (`Content-Usage`, `Content-Signal`) are parsed without terminating groups (D11).

**Outline delta:** CONFIRMS 18_C4 F7 and 14_B3 F10; EXTENDS them with group selection and the 429 gap.

### F4 — Google: 4xx except 429 = no robots; 5xx = stop 12 h, then last good copy for 30 days; one group per crawler, not merged with `*`; crawl-delay unsupported; errors slow crawling hostname-wide

**Claim:**
- **Robots spec page.** Google treats every 4xx except 429 as if no valid robots.txt existed. 401 and 403 do not limit crawl rate.
  - On 5xx: for the first 12 hours Google stops crawling the site while it keeps retrying the robots fetch; if no new version arrives, it uses the last good version for the next 30 days. After 30 days, a generally reachable site is treated as having no robots.txt; otherwise crawling pauses. If no cached copy exists during the 5xx phase, Google assumes no crawl restrictions (added after the W2 spot-check, 2026-11-30T03:02Z).
  - Caching: generally up to 24 hours, longer when a refresh is impossible, and `max-age` can change the lifetime. The size limit is 500 KiB, and content past it is ignored. Redirects: at least 5 hops, then treated as a 404.
  - "Only one group is valid for a particular crawler": the most specific matching group. Several specific groups are combined, but not with `*`. Crawl-delay is not supported. Rules apply to the exact host, protocol and port.
- **HTTP errors page.** Crawlers read 429 as a sign of overload, and 5xx and 429 errors make them slow down temporarily. URLs that keep returning server errors are "eventually dropped".
- **Reduce-crawl-rate page.** It tells sites to return 500, 503 or 429, optionally with `Retry-After`, for a short period (a couple of hours, or 1–2 days). Errors reduce the crawl rate "across the whole hostname", and the rate recovers automatically once errors fall (paraphrased).

**Status:** VERIFIED (the pages showed no last-updated date in the extracted text)
**Evidence class:** E4 (comparable-engine official docs)
**Evidence:** `https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec`; `https://developers.google.com/search/docs/crawling-indexing/http-network-errors`; `https://developers.google.com/crawling/docs/crawlers-fetchers/reduce-crawl-rate`.
**Retrieved:** 2026-11-30T01:46Z (between the 01:46:17Z and 01:46:54Z stamps); reduce-crawl-rate 2026-11-30T01:49Z (between 01:49:27Z and 01:50:00Z)
**Implication for the spec:**
- The 12 h → 30 days ladder is a stricter, concrete refinement of the RFC's MAY. We adopt it (D2).
- We do not adopt Google's no-cached-copy rule ("no crawl restrictions" during a 5xx with nothing cached). RFC 9309 says an unreachable robots.txt MUST be treated as complete disallow, so with no last good copy we hold (D2).
- Hostname-wide slow-down on 5xx and 429 is the comparable-engine norm. It fixes the scope of our AIMD at the host (D6).
- Unlike Google, we never drop URLs for persistent 5xx. A failure "never means gone" (18_C4 D10).

**Outline delta:** EXTENDS 18_C4 F10 (robots-specific failure ladder); CONFIRMS 16_C2 F9.

### F5 — Apple: Applebot follows Googlebot's group when not named; it ignores crawl-delay and adapts automatically; Applebot-Extended is a control-only token

**Claim (Apple support page, "Published Date: September 04, 2026"):**
- "If robots instructions don't mention Applebot but mention Googlebot, the Apple robot will follow Googlebot instructions."
- "Applebot does not follow crawl-delay". Its "crawl rate adjusts automatically when a site slows down or returns errors".
- "Applebot-Extended does not crawl webpages." It "is only used to determine how to use the data crawled by the Applebot user agent". Pages that disallow it "can still be included in search results".
- Verification is by reverse DNS under `*.applebot.apple.com` with forward confirmation, or a published JSON list of CIDR prefixes.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://support.apple.com/en-us/119829`
**Retrieved:** 2026-11-30T01:47Z (between 01:47:05Z and 01:47:38Z)
**Implication for the spec:**
- A "fall back to a major engine's group" precedence has an industry precedent besides Exa's (D3).
- Control-only tokens (robots groups that govern *use*, not crawling) are an established owner control (D11).

**Outline delta:** EXTENDS F1 (precedent for Exa's precedence chain).

### F6 — Usage-control tokens and per-purpose bots: Google-Extended, OpenAI's three independent bots, published IP lists

**Claim:**
- **Google-Extended** "doesn't have a separate HTTP request user agent string". Crawling uses existing Google agents, and "the robots.txt user-agent token is used in a control capacity" for Gemini training and grounding. It "does not impact a site's inclusion in Google Search". Google's common crawlers use published IP ranges (`common-crawlers.json`) and reverse DNS under `googlebot.com`.
- **OpenAI** documents OAI-SearchBot ("to surface websites in search results"), GPTBot ("Disallowing GPTBot indicates a site's content should not be used in training") and ChatGPT-User ("robots.txt rules may not apply"). "Each setting is independent of the others". A robots update takes "~24 hours". Each bot has a published IP JSON file.
- **Common Crawl** says CCBot runs "on dedicated IP address ranges with reverse DNS", with ranges "provided as JSON". It warns of crawlers "falsely identifying themselves as CCBot". The page says nothing about crawl-delay or back-off.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers`; `https://developers.openai.com/api/docs/bots` (redirected from `platform.openai.com/docs/bots`); `https://commoncrawl.org/ccbot`.
**Retrieved:** 2026-11-30T01:47Z (between 01:47:05Z and 01:47:38Z); CCBot 2026-11-30T01:48Z (between 01:48:09Z and 01:48:46Z)
**Implication for the spec:**
- The norm is one token per purpose, independently controllable.
- Our crawler's purpose statement must say "search and retrieval", as Exa's does (F1), and must not ask for training rights (HD-9).
- Address lists plus rDNS are what every other major operator publishes. Exa publishes signatures only. This supports 18_C4 OQ 2's flag (D10).

**Outline delta:** EXTENDS 20_C6 F3 (purpose separation, beyond user fetchers).

### F7 — IETF AI Preferences: a three-category vocabulary (`train-ai`, `ai-use`, `search`) attached by a robots `Content-Usage` rule or an HTTP header, with acquisition and usage kept separate

**Claim:**
- **WG documents.** `draft-ietf-aipref-vocab-08` (2026-09-14, Standards Track, expires 2027-03-18) and `draft-ietf-aipref-attach-05` (2026-08-19, "Updates: 9309 (if approved)").
- **Vocab.**
  - **AI Training** is "Using an asset to modify the learned parameters of a generative AI model".
  - **AI Use** is "Using an asset as input to a generative AI model, where the asset is not directly provided by the user". Issue 249 is open on whether "direct" includes referencing by URL.
  - **Search** is use "where the primary purpose … is to select assets and direct users to the location of those assets". The output must link to the origin, and excerpts must "assist users in evaluating the relevance". It "does not include the use of assets to generate summaries". It "overrides" the other categories, and allowing it permits internal processing, including model training, used exclusively for search.
  - Absent a statement, each category is "unknown". Combining statements follows "the most restrictive preference": disallow wins.
  - Contracts "likely apply despite" machine-readable preferences.
  - The encoding is a structured-field dictionary, e.g. `train-ai=y, search=n`.
- **Attach.**
  - Adds `Content-Usage` as an HTTP header and as a robots rule inside groups.
  - "This creates a two-stage arrangement that distinguishes acquisition and usage. Acquisition relies on Allow/Disallow rules; usage preference relies on Content-Usage rules."
  - Paths use Allow/Disallow longest-match rules, and "no preferences are implied for resources that are disallowed".
  - Rule order "carries no semantics". Conflicting identical paths combine by the vocab's process, "the more restrictive", unlike Allow/Disallow ties.
  - Preferences updated while robots is cached "might not be visible".

**Status:** VERIFIED (drafts: the semantics can still change)
**Evidence class:** E4 (IETF WG drafts)
**Evidence:** `https://datatracker.ietf.org/wg/aipref/documents/`; `https://www.ietf.org/archive/id/draft-ietf-aipref-vocab-08.txt` §3–§6.1; `https://www.ietf.org/archive/id/draft-ietf-aipref-attach-05.txt` §2–§3.2.
**Retrieved:** 2026-11-30T01:47:38Z
**Implication for the spec:**
- Our parser must accept `Content-Usage` lines inside groups, and C4 must keep the `Content-Usage` response header (D11; conflict delta to 18_C4 §4).
- Exa's surfaces fall into different categories. Search results with links and highlights are `search`. Answer, summary and research synthesis are generative inputs (`ai-use`). So one site can permit Search and refuse Answer, and the mapping is per surface (D11; OQ 2).

**Outline delta:** new (no earlier note covers AI usage preferences).

### F8 — A large CDN's managed robots.txt: Content Signals (`search`, `ai-input`, `ai-train`), default Disallow for eight AI crawlers, and an EU DSM Article 4 reservation

**Claim (Cloudflare managed robots.txt docs, last updated 2026-11-02):**
- The policy text opens "As a condition of accessing this website, you agree to abide by the following content signals". `search` = "building a search index and providing search results". `ai-input` = "inputting content into one or more AI models". `ai-train` = "training or fine-tuning AI models". Absence means the operator "neither grants nor restricts permission".
- An example line is `Content-signal: search=yes, ai-train=no, use=reference`.
- The managed file disallows Amazonbot, Applebot-Extended, Bytespider, CCBot, ClaudeBot, Google-Extended, GPTBot and meta-externalagent by default.
- "ANY RESTRICTIONS EXPRESSED VIA CONTENT SIGNALS ARE EXPRESS RESERVATIONS OF RIGHTS UNDER ARTICLE 4 OF THE EUROPEAN UNION DIRECTIVE 2019/790".

**Status:** VERIFIED for the CDN text. The directive's own text is **INACCESSIBLE**: EUR-Lex returned HTTP 202 with an empty body for the HTML and PDF renditions, so the legal effect is not established here. The `contentsignals.org` page returned a JavaScript shell with no body text.
**Evidence class:** E4 (vendor docs)
**Evidence:** `https://developers.cloudflare.com/bots/additional-configurations/managed-robots-txt/`; `https://contentsignals.org/` (shell); `https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32019L0790` and `/TXT/PDF/` (HTTP 202, 0 bytes).
**Retrieved:** 2026-11-30T01:48Z (between 01:48:09Z and 01:48:46Z); EUR-Lex 2026-11-30T01:49:05Z and 01:49:15Z
**Implication for the spec:**
- A large CDN (fronting 30.5% of websites, 18_C4 F13) ships a robots file that separates search crawlers from AI-training crawlers by default. A crawler whose token or purpose reads as "AI training" risks default exclusion from about a third of sites. Our token must read as search (D10).
- `Content-Signal` is a second usage syntax to parse into the same record as F7's (D11). Its legal force is a K3 question.
- 19_C5 F11 already covers challenge detection (`cf-mitigated`), signed-agent verification and 402 pay-per-crawl.

**Outline delta:** EXTENDS 19_C5 F11 (from challenges to usage signals).

### F9 — Web Bot Auth (WG draft -01): the Signature-Agent URL is the identifier origins act on; rotation keeps the URL; removing a key is bounded by verifier caches and is not revocation

**Claim (`draft-ietf-webbotauth-httpsig-protocol-01`, 2026-10-29, expires 2027-05-02; the only WG document):**
- §4.1: "An Agent identifies itself with the HTTPS URL it publishes its keys at, carried in Signature-Agent". "Origins can log, rate limit, allowlist, or block the URL the way they do IP addresses and User-Agent today." An unresolved Signature-Agent "is a claim rather than an identity", and verifiers "MUST NOT attach policy to it". A valid signature "says nothing about who operates the Agent, whether the Agent is benign, or whether the request is authorized".
- §4.2 and §5.5.2: "Because the identifier is the URL and not the key, an Agent can rotate keys without losing continuity". Rotate by adding the new key "before its intended use date", keeping the old one "until its expiration date", then removing it. "Removing a key from the directory deactivates it. Verifiers stop accepting it once their cached copy expires". "It is not a revocation mechanism".
- App. C.4: verifiers use HTTP caching for directories, "should not fetch the directory for every request", and refresh with jitter.
- App. C.8: for redistributed key sets, "a short expires on a directory response signature … buys nothing and costs availability: at expiry every consumer drops that operator's keys to unverified at once". "The lever for faster revocation is publishing more often, not signing shorter."

**Status:** VERIFIED
**Evidence class:** E4 (IETF WG draft)
**Evidence:** `https://datatracker.ietf.org/wg/webbotauth/documents/`; `https://www.ietf.org/archive/id/draft-ietf-webbotauth-httpsig-protocol-01.txt` §4.1–§4.4, §5.5.2, App. C.4, C.8.
**Retrieved:** 2026-11-30T01:49:27Z
**Implication for the spec:**
- **One Signature-Agent URL per identity** is what lets an origin block our user fetcher without blocking our crawler. HD-11 needs this at the verification layer, not only in robots (D10).
- A leaked key stays valid until verifier caches expire, plus our request-signature lifetime. 18_C4 D4's "ends verification at the edge immediately" is too strong (conflict delta).
- Exa signs its directory responses for 300 s (F2). C.8 argues for longer response-signature lifetimes, with a short cache `max-age` as the revocation lever (D10).

**Outline delta:** CORRECTS 18_C4 D4's failure-mode text; EXTENDS 18_C4 F2.

### F10 — Heritrix (OSS): politeness delay = 5 × the last fetch duration, clamped to [3 s, 30 s], extended to robots crawl-delay up to 300 s; an optional per-host bandwidth cap

**Claim:** In `DispositionProcessor.politenessDelayFor`, `durationToWait = delayFactor × (fetchCompleted − fetchBegan)`, raised to `minDelayMs`, lowered to `maxDelayMs`. If the result is below `respectCrawlDelayUpToSeconds × 1000`, it is raised to the robots crawl-delay for the user agent, itself capped at that threshold. An optional `maxPerHostBandwidthUsageKbSec` sets the host's earliest next emit time from the bytes processed. The defaults are `delayFactor` 5.0, `minDelayMs` 3,000, `maxDelayMs` 30,000, `respectCrawlDelayUpToSeconds` 300 and bandwidth 0 (off).
**Status:** VERIFIED
**Evidence class:** E4 (OSS code, the Internet Archive's crawler)
**Evidence:** `https://raw.githubusercontent.com/internetarchive/heritrix3/master/engine/src/main/java/org/archive/crawler/postprocessor/DispositionProcessor.java` (295 lines read; the `modules/…` path returned an empty body).
**Retrieved:** 2026-11-30T01:48:09Z
**Implication for the spec:**
- A latency-proportional delay is a mature, simple adaptive mechanism: a slow server gets a slower crawl. Our AIMD keeps that idea as its latency-inflation signal (D6).
- An archival crawler's defaults (≤ 1 request per 3 s) are ≈ 3× more conservative than B2's 1/s, and crawl-delay is honoured in OSS practice (D7).

**Outline delta:** new E4 anchor for host-rate defaults and crawl-delay handling.

### F11 — Google's open-source robots matcher: production code; a multi-agent query means "allowed if any agent is allowed"; separate global and specific match scores

**Claim:**
- The README says the library is "slightly modified … production code used by Googlebot".
- `robots.h`: `AllowedByRobots(robots_body, user_agents, url)` "Returns true iff 'url' is allowed to be fetched by any member of the "user_agents" vector". `disallow_ignore_global()` "Ignores any rules specified for the default user agent". `ever_seen_specific_agent()` reports whether the file "referred explicitly to one of the specified user agents". Valid agents to obey "only contain the characters [a-zA-Z_-]". Matching keeps `global` (for `*`) and `specific` scores separately.

**Status:** VERIFIED
**Evidence class:** E4 (OSS code)
**Evidence:** `https://raw.githubusercontent.com/google/robotstxt/master/README.md`; `https://raw.githubusercontent.com/google/robotstxt/master/robots.h`.
**Retrieved:** 2026-11-30T01:50:09Z
**Implication for the spec:**
- Exa's precedence chain must be evaluated **one token at a time, stopping at the first token the file names** (`ever_seen_specific_agent`). Passing `[own, Googlebot, Bingbot]` as one query is a union: a page disallowed for our token but allowed for Googlebot would be fetched (D3).
- The user identity's named mode is exactly `disallow_ignore_global` for the user token (D3).

**Outline delta:** new (implementation trap for the precedence in F1).

### F12 — Rate-limit signals: 429 "MAY include" Retry-After and does not define how requests are counted; Retry-After is a date or seconds; multiplicative decrease is the transport precedent

**Claim:**
- RFC 6585 §4: 429 "indicates that the user has sent too many requests in a given amount of time", "MAY include a Retry-After header", and "this specification does not define how the origin server identifies the user, nor how it counts requests".
- RFC 9110 §10.2.3: on a 503, Retry-After says "how long the service is expected to be unavailable". Its value is "either an HTTP-date or a number of seconds".
- RFC 5681 eq. (4): on loss, `ssthresh = max (FlightSize / 2, 2*SMSS)`, the halving at the core of TCP's AIMD.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.rfc-editor.org/rfc/rfc6585.html` §4; `https://www.rfc-editor.org/rfc/rfc9110.txt` §10.2.3; `https://www.rfc-editor.org/rfc/rfc5681.txt` §3.1.
**Retrieved:** 2026-11-30T01:49Z (RFC 6585, between 01:49:27Z and 01:50:00Z); 2026-11-30T01:50:00Z (9110, 5681)
**Implication for the spec:**
- A server may count us per address, per user agent or per Signature-Agent. That is unknown to us, so host-level back-off must not assume per-identity counting: one identity's 429 lowers the shared host budget (D6).
- Retry-After parsing handles both forms, and a date in the past means "now".

**Outline delta:** EXTENDS 18_C4 D10 (429/503 handling).

### F13 — Classic crawlers dequeue a host only when both host and IP politeness allow

**Claim:**
- Mercator's back-end holds per-host FIFOs and a heap "indexed by a timestamp indicating when the web server … may be contacted again" (15_C1 F9).
- BUbiNG's workbench is "a priority queue of priority queues of FIFO queues" (IP entry → host → URLs). It dequeues a host "if and only if" both host and IP politeness allow. Its memory grows with hosts, not URLs (15_C1 F11).

**Status:** VERIFIED (via 15_C1, which read the primary sources on 2026-11-29; not re-fetched here)
**Evidence class:** E4 (technical report 2001; arXiv 2016)
**Evidence:** 15_C1 F9 (`https://www.cs.cornell.edu/courses/cs685/2002fa/mercator.pdf`), 15_C1 F11 (`https://arxiv.org/pdf/1601.06919`).
**Retrieved:** 2026-11-29T23:07:06Z and 23:08:26Z (by 15_C1)
**Implication for the spec:**
- Two-level politeness (host and address) is the textbook shape.
- Our twist: the address level must exempt CDN anycast, because in 2026 a third of sites share a few anycast addresses (18_C4 F13). Address budgets therefore apply only where many domains share a real server (D8).

**Outline delta:** CONFIRMS DI-045/DI-046; EXTENDS them with the CDN exemption.

### F14 — Sources fetched but unusable

- Bing Webmaster robots help (`https://www.bing.com/webmasters/help/how-to-create-a-robots-txt-file-cb7c31ec`): **INACCESSIBLE**. The page is a JavaScript shell, and only the title was returned (2026-11-30T01:47Z). Bing's crawl-delay semantics are therefore **unknown** here. Search snippets were not used as evidence.
- `contentsignals.org`: **INACCESSIBLE** (a shell, 2026-11-30T01:48:46Z). The policy text came from the Cloudflare docs instead (F8).
- EUR-Lex, Directive 2019/790: **INACCESSIBLE** (HTTP 202, empty body, twice).
- Heritrix `modules/…/postprocessor/DispositionProcessor.java`: empty body. The `engine/…` path was read instead (F10).

---

## 3. Interfaces (contracts produced and consumed)

**Produced by C3** (provisional ids; X2 assigns final `CT-`):

| id | Interface (kind) | Consumers | Key semantics |
|---|---|---|---|
| **CT-C3-01** | `HostPolicy` record (versioned, per `host_key`; in-cell memory, persisted with C1's host record) | C2 (λ_host), C4 gateway and controller, C5 (subresource and render-view limits), C6 (user share, subpage clamp, predicted wait), K2 | `{host_key, domain_key, vbucket, policy_epoch (u64, monotone per host), owner_epoch, valid_until, robots{authority_key, state, robots_obs_id, t_robots, expires_at, ruleset_digest, crawl_delay_s{crawler?, user?}}, capacity{cap_rate, burst, cap_concurrency, crawler_rate_max, user_reserve_tokens, user_rate_max, render_view_rate, render_concurrency, subresource_rate, subresource_concurrency}, health{state ∈ healthy/degraded/backoff/unavailable/blocked, backoff_until?, reason, since}, groups{ip_group_key?, ip_class ∈ dedicated/shared_hosting/cdn_anycast/unknown, operator_group_key?}, cdn_class ∈ none/origin_behind_cdn/static_asset_cdn, host_class ∈ default/large/platform, limit_reasons[]}`. Single writer: the cell's C3 controller. Readers ignore a lower `policy_epoch` |
| **CT-C3-02** | `RobotsVerdict` (in-process call; RPC read-through for non-owners) | C4 controller and C6 admission (at permit minting, every hop), C5 (subresources), C6 D6 head admission, C1 (dispatch filter) | `Verdict(identity_id, mode ∈ {background, subresource, named, subpage, admission}, url@p) → {result ∈ ALLOW, DISALLOW(rule_id), UNKNOWN, BLOCKED_UNREACHABLE, BLOCKED_SUSPECT, matched_token, robots_obs_id, policy_version, valid_until}`. `admission` evaluates the crawler chain whatever the caller's identity |
| **CT-C3-03** | Group budget lease (RPC, group-budget service) | C4 gateways (all cells, home and read regions), C5 via the gateway | `Lease(group_key{kind ∈ ip/operator/subresource_host/user_region, key}, cell, want) → {tokens, rate, concurrency_slots, lease_id, expires_at (≤ 10 s)}`; `Return(lease_id, used, signals)`. The overshoot is bounded by outstanding leased tokens. Also serves 20_C6 D10's regional user sub-budgets and 19_C5 D5's third-party subresource budgets |
| **CT-C3-04** | Host readiness (in-cell, C3 → C1 workbench) | C1 `GetReady` (CT-079), C4 controller | `next_eligible_at(host, class)` from the token bucket, backoff, robots freshness and group leases. A host whose robots is UNKNOWN or BLOCKED is not ready for background classes |
| **CT-C3-05** | Policy artefacts (versioned, registry) | all cells, C6 fronts, K2, K3 | `major_engine_tokens` (ordered), `cdn_networks` (ASN list), `platform_operators` (PSL private-suffix owners), `host_class_ceilings`, `aimd_constants`, `usage_pref_mapping`, `challenge_fingerprints`. The version is recorded in every verdict |
| **CT-C3-06** | `UsagePreference` record (metadata on observations; CT-074) | D3 (corpus selection), K3, serving (H5/I1 generative gates), B3 removal (suppression basis `usage_pref`) | `{scope ∈ robots_group/http_header/content_signal, path_rule?, prefs{train-ai, ai-use, search ∈ y/n/unknown}, raw, vocab_version, source_obs_id}`. Combined most-restrictive (F7) |
| **CT-C3-07** | Identity policy (semantic half of CT-094) | C4 identity registry and gateway, public identity pages, K3 | Per identity: `{identity_id, product_token, user_agent, purpose_statement, robots_chain (ordered tokens + modes), allowed_fetch_classes, signature_agent_url, directory_cache_max_age_s, request_sig_ttl_s, directory_sig_ttl_s, ip_ranges_published: bool}`. C4 owns the keys, pools and signing (18_C4 D4) |
| **CT-C3-08** | Robots sitemap hints | C1 (CT-077 with `source = robots_sitemap`) | `{authority_key, sitemap_url (raw), robots_obs_id}`. Hints only (15_C1 D5) |

**Consumed by C3:**
- CT-093 host and address feedback (C4, per host per 10 s), extended here with a gateway reflex (D6).
- CT-095 attempt log (C4; audit, latency baselines).
- CT-092 `FetchOutcome` for the `robots` class (status, content type, body, redirect chain).
- CT-082 host and domain discovery record (C1; host class hints, trap flags).
- CT-084 schedule fields: `demanded_rate` per host (C2; gates additive increase).
- CT-071 deny set, via C1's `do_not_fetch` flags (host- and URL-level).
- CT-096 vbucket assignment table (placement of C3 state).
- C4's resolver tier: `{host → addresses}` and the distinct registrable domains seen per address (for `ip_class`).
- CT-100 render policy and CT-102 render budget (C5; render-view accounting).

---

## 4. Data model

**Robots snapshot (per authority = `(scheme, host, port)`; durable).** A robots fetch commits an **observation** through P-OBS under profile `{actor: crawler, fetch_class: robots}` (INV-1), so the bytes that governed any past decision are recoverable. A 304 or an unchanged digest commits a validation observation. The compiled form, `CompiledRobots{authority_key, robots_obs_id, t_robots, http_status_class, state, groups_for_tokens: {token → rule trie (allow/disallow, longest-match with `*`/`$`), crawl_delay?, content_usage[]}, global_group (`*`), sitemaps[], content_signals[], parse_warnings[], size_truncated}`, keeps only the groups our chains can select: our four tokens, the `major_engine_tokens` and `*`. It is ≈ 1 KB mean (N5). The authority's owner cell holds it in RAM and also writes it to the object store for cold start.

**Robots state machine (per authority).**

| State | Entered on | Background crawler verdict | User named | Exit |
|---|---|---|---|---|
| `unknown` | first sight; cache lost and not reloadable | UNKNOWN (not ready) | proceed (20_C6 D7) | fetch completes |
| `fresh` | 2xx with ≥ 1 parsed rule or no rules on a text body | evaluate rules | evaluate user-token group | TTL → refresh |
| `unavailable` | 4xx except 429; > 5 redirects | ALLOW all | ALLOW (no rules) | TTL (24 h) |
| `unreachable_hold` | 5xx, 429, timeout, DNS or connect failure | BLOCKED_UNREACHABLE for 12 h | proceed (named); subpages blocked | success → `fresh`; 12 h → `stale_last_good` or stay |
| `stale_last_good` | unreachable for 12 h with a last good copy ≤ 30 days old | evaluate the last good copy | evaluate the last good copy | success; age > 30 days → `unreachable_hold` (no copy) |
| `suspect` | 2xx `text/html` body with zero parsed rule lines, or a challenge marker | last good copy if ≤ 30 days old, else ALLOW at r₀ with flag | as `fresh` with no rules | next fetch |

**Host policy (per `host_key`).** As CT-C3-01, ≈ 256 B (N6). Mutable state lives in the cell and is persisted with C1's host row, inside B2's 1 KB host budget: AIMD rate, baseline latency (24 h min-filtered EWMA of TTFB), window counters, backoff timers, probe schedule.

**Group budgets (group-budget service; sharded by `group_key`).** `{group_key, kind, cap_rate, cap_concurrency, aimd_state, members_seen (count), leases[{lease_id, cell, tokens, expires_at}]}`. Hot groups number ≈ 10⁵ at most (hypothetical). Lease traffic is one RPC per group per cell per 10 s.

**Clocks (INV-7).** `t_robots` is the robots observation's `t_fetch`. `robots_expires_at = t_robots + TTL`. `policy_epoch` is a logical clock, not a time. `backoff_until` is on the gateway's monotonic clock, translated from Retry-After against the response `Date`.

**Outcome classes added or confirmed (CT-092 enum).** `robots_disallowed(token, rule_id)` and `robots_unreachable_hold` (no network attempt), `host_backoff(reason)` and `group_budget_wait` (not attempts; counted), `usage_pref_suppressed` (a serving-side basis, not a fetch outcome).

---

## 5. Design

```
                POLICY REGISTRY (CT-C3-05: engine-token list, CDN ASNs, platform operators, ceilings, AIMD constants, usage mapping)
                         │ versioned pull
 ┌───────────────────────┼──────────────────────────────────────────────────────────────────────────────────┐
 │ CRAWL CELL (owns ≈ 273 vbuckets)                                                                          │
 │                                                                                                           │
 │  C1 workbench ◀── readiness (CT-C3-04) ──┐                                                                │
 │                                          │                                                                │
 │  C3 POLICY MODULE (library)              │                                                                │
 │   ROBOTS: CompiledRobots per authority (RAM; object-store backup) · state machine · refresh-ahead at 80%  │
 │           Verdict(identity, mode, url) — chain evaluation, one token at a time                            │
 │   CAPACITY: HostPolicy per host (policy_epoch++) ◀── AIMD controller ◀── CT-093 windows (10 s)           │
 │   GROUPS: ip/operator group membership; lease client ───────────────────────────┐                        │
 │                                          │ HostPolicy push (on change)           │                        │
 │  FETCH CONTROLLER / C6 ADMISSION ── Verdict at permit minting (every hop) ──▶ EGRESS GATEWAY (C4)        │
 │                                                                              token bucket + outstanding   │
 │                                                                              per host · user reserve      │
 │                                                                              group tokens at connect      │
 │                                                                              REFLEX: 429/503 → pause +    │
 │                                                                              halve locally ─── CT-093 ───▶ │
 └───────────────────────────────────────────────────────────────────────────────┼────────────────────────────┘
                                                                                 ▼
                                    GROUP-BUDGET SERVICE (CT-C3-03; sharded; leases ≤ 10 s) ◀── read-region gateways (C6 D10)
                                    ROBOTS STORE (P-OBS observations + compiled snapshots; replicated to read regions)
```

**One background fetch, the C3 view.**
1. C1's workbench asks readiness. The host is ready if its bucket has a token above the user reserve, it is not in backoff, its robots state allows background verdicts, and any group lease has tokens.
2. The controller calls `Verdict(crawler, background, url)`. DISALLOW → outcome `robots_disallowed`, with no permit and no network. UNKNOWN → the host is not ready, and C3 schedules the robots fetch (a `robots` permit, which never itself needs a verdict).
3. A permit is minted carrying `policy_epoch` and the verdict's `robots_obs_id`. The gateway admits it against the host bucket, the outstanding count and, at connect, the pinned address's group lease.
4. The response's status class goes into the 10 s window. A 429 or 503 triggers the gateway reflex at once.
5. At window close, the C3 controller applies AIMD, bumps `policy_epoch` if a number changed and pushes the new HostPolicy to the gateway. C2 reads `crawler_rate_max` at its next reschedule.

**One live fetch (C6), the C3 view.**
1. C6 admission calls `Verdict(user, named, url)`. Only a group naming the user token can refuse it. A cached DISALLOW → `SOURCE_NOT_AVAILABLE`. UNKNOWN → proceed, and request a robots refresh.
2. The gateway lets the user permit take the reserved token ahead of background work. The user's rate never exceeds `user_rate_max` (≤ 50% of `cap_rate`) and the total never exceeds `cap_rate`.
3. At write-back, C6 calls `Verdict(*, admission, url)`, which evaluates the crawler chain, for condition 6 of its head-admission predicate.

---

## 6. Decisions

### D1 — C3 is an in-cell policy library with three small shared services; C3 decides, C4 enforces, nothing on the hot path crosses the network

**Decision:**
- The C3 policy module runs inside every crawl cell, alongside C1's workbench and C4's controller and gateway. It owns robots snapshots, HostPolicy and group membership for the cell's vbuckets. This is the same ownership unit as everything else in the plane (Y3 §4.3 principle 1).
- **Shared services**, none on a per-request path:
  - the **robots store**: P-OBS observations plus compiled snapshots in the object store, replicated read-only to read regions;
  - the **group-budget service**: leases, ≤ 10 s TTL, sharded by group key;
  - the **policy registry**: versioned artefacts.
- **Split of duties.** C3 computes verdicts and numbers. Verdicts are enforced at permit minting, for every hop, because 18_C4 D9 mints a permit per hop. Rate and concurrency are enforced by the C4 gateway per logical request (18_C4 D6). C2 uses the same numbers as a planning constraint, but C2's plan is never trusted as the enforcement (16_C2 D3: "C3 enforces it again at dispatch").
- **Non-owner reads.** C5 third-party subresource hosts and read-region C6 call a read-through `Verdict` RPC on the owner cell and cache the answer until `valid_until` (≤ the snapshot's expiry). Robots is public, so replicating it across regions does not engage INV-10.

**Options considered:** (a) a central politeness service called per request; (b) policy computed centrally, pushed to stateless fetchers; (c) in-cell library + small shared services (chosen).
**Why not the others:**
- (a) puts a round trip and a hot counter on 1.44×10⁵ requests/s, which 18_C4 D1 already rejected for the same reason.
- (b) moves the 10 s feedback loop through a central tier and makes host state eventually consistent with the fetcher that acts on it.
- (c) keeps the feedback loop and the enforcement in one process boundary, so AIMD reacts within one window.

**Evidence class:** E4 (F13; 18_C4 D1), E5
**Invariant:** INV-31 (fenced, single-gateway egress); proposed **INV-C3-a** (politeness bound, §9).
**Failure mode:** **A cell fails over.** *Effect:* the new owner reloads compiled robots and HostPolicy from the object store and C1's host rows. For ≤ Q ≈ 33 s nothing is sent (18_C4 D2). *Residual:* AIMD state that was never persisted restarts from the persisted rate, which is at most one window old, never from a higher one.
**Implication for the spec:** the cell image includes the C3 library. The robots store and group-budget service are X3 technology choices.
**Outline delta:** REALISES Y3 §4.1's C3 box; CONFIRMS 18_C4 §5 ("C3 policy cache" in the cell).

### D2 — Robots retrieval, caching and failure ladder: one fetch per authority, TTL ≤ 24 h, refresh-ahead, Google's 12 h / 30-day ladder, 429 and HTML treated as non-permissive

**Decision:**
- **Unit.** One snapshot per authority `(scheme, host, port)`, matching F3 and F4. `http://a` and `https://a` are different authorities.
- **Who fetches.** The authority's owner cell, always under the **crawler** identity, with C4's `robots` class: 512 KiB decoded cap, ≤ 5 redirects across authorities, guard per hop, rules applied to the initial authority. One snapshot serves every identity. The user fetcher never fetches robots: a user-driven robots fetch is still automated traffic, and RFC 9309 makes `/robots.txt` implicitly allowed.
- **TTL.** `clamp(Cache-Control max-age, 1 h, 24 h)`, default 24 h. `Expires` is ignored unless `max-age` is absent.
- **Refresh-ahead.** At 80% of the TTL (≈ 19 h 12 min by default), for authorities with due work in C2's next 24 h. Others refresh lazily on the next dispatch. Conditional GET is always used (ETag first).
- **Status → state.** See the §4 table. The rules beyond the RFC's letter:
  - **429 → `unreachable_hold`**, with the host's backoff set from Retry-After. A rate-limited server is not saying "no rules" (F4, F12).
  - **401/403 → `unavailable` (ALLOW)**, as both RFC and Google say. A site-wide WAF block will show as page-level 403 bursts and move the host to `blocked` (D6).
  - **5xx and network → 12 h `unreachable_hold`, then the last good copy ≤ 30 days old, then hold.** With no last good copy we hold from the start, where Google crawls without restrictions (F4); RFC 9309's complete-disallow rule wins. We never use the RFC's MAY to treat a long-unreachable robots as "unavailable". Coverage loss on dead hosts is acceptable, and politeness wins.
  - **`suspect`**: a 200 `text/html` body with zero parsed rule lines, or a challenge marker (`cf-mitigated`, 19_C5 F11). The last good copy is used if it exists. Otherwise ALLOW at r₀ with the flag `robots_suspect` set for K2.
- **Parse.** A UTF-8 RFC parser, tolerant of other records (`Sitemap`, `Content-Usage`, `Content-Signal`) that never terminate groups. `crawl-delay` is accepted as a non-standard record (D7). Content beyond 512 KiB is ignored (`size_truncated`).
- **Durability.** Every robots fetch commits an observation. The compiled snapshot is written to the object store keyed by `(authority_key, robots_obs_id)`.

**Options considered:**
- (a) fetch robots per identity;
- (b) RFC letter only (429 = allow; unreachable → MAY unavailable after 30 days);
- (c) no cache, re-fetch per dispatch batch;
- (d) the chosen ladder with one fetch per authority.

**Why not the others:**
- (a) doubles robots load for no information. Robots is one file; group selection is ours.
- (b) turns an overloaded server's 429 into permission to crawl everything, and eventually crawls hosts that may be blocking us at the network edge.
- (c) costs a request per batch, at least 30× the 24 h rate on active hosts, against the RFC's own allowance to cache.
- (d) costs ≈ 0.5% of attempts (N2) and matches the stricter of the RFC and Google at each step.

**Evidence class:** E4 (F3, F4, F11), E5 (N1–N5)
**Invariant:** proposed **INV-C3-b** (fail-closed robots for automation); INV-1 (robots observations); INV-7 (`t_robots`).
**Failure mode:** **A major host's robots.txt returns 503 for six hours during an incident.** *Effect:* background crawling of that authority stops at once. The host's pages are not marked gone (18_C4 D10). User-named live fetches continue under the host budget. *Recover:* the first success resets the state. *Detect:* the `robots_unreachable` share of the top-10⁴ hosts (a K2 alarm).
**Implication for the spec:** 18_C4 D12's `robots` class reports status, content type, the redirect chain and truncation. C1 shows `robots_unreachable_hold` as a host state.
**Outline delta:** REFINES 18_C4 F7's mapping (429 and suspect bodies); CONFIRMS Y2's "robots ≤ 24 h".

### D3 — Group selection per identity and mode: an ordered chain evaluated one token at a time; RFC-exact matching; one reference matcher

**Decision:**

| Identity · mode | Chain (stop at the first token that has a group) | Notes |
|---|---|---|
| crawler · `background`, `subresource`, `admission` | own crawler token → `major_engine_tokens` in order (PROPOSED: `Googlebot`, `Bingbot`) → `*` → no rules | Exa's precedence (F1); Apple's precedent (F5) |
| crawler-images (reserved) | own image token → the crawler chain | inherits; not at C0 (18_C4 D12) |
| user · `named` | own user token → **no rules** | Exa "may not apply" (F1); `disallow_ignore_global` (F11); 20_C6 D7 |
| user · `subpage` | own user token → `*` → no rules | 20_C6 D7 (automated link-following obeys robots) |

- **Within the chosen token** we follow RFC 9309 exactly: all groups naming the token are merged, never merged with `*`; the most-octets match wins; allow wins ties; `$` and `*` are supported; percent-encoding is normalised; `/robots.txt` is always allowed.
- **Chain, not union.** The matcher is asked about one token at a time, in chain order. The first token the file names (`ever_seen_specific_agent`) decides wholesale (F11).
- **URL form.** Verdicts are computed on the URL normalised under C1's policy `p` (CT-081), path and query percent-encoded per RFC 3986. A URL whose normalised and raw paths would match different rules is evaluated on the **raw** path, the form actually requested.
- **One matcher** is used in the cell, in the C6 front and in the K2 replay tool. It is validated against the RFC's examples and a differential corpus checked against a reference implementation (F11's library is one candidate; X3 rules). The matcher version is part of `policy_version`.
- **`major_engine_tokens` is a policy artefact**, never an inline constant, so that changing it is auditable.

**Options considered:**
- (a) RFC-strict: own token → `*`;
- (b) Exa's chain evaluated as a union (allowed if any token is allowed);
- (c) Exa's chain evaluated in order (chosen);
- (d) the most restrictive across the chain.

**Why not the others:**
- (a) is RFC-pure but diverges from Exa's published owner contract. Owners who wrote rules only for Googlebot get different behaviour from us than from Exa (OQ 1 keeps it for the operator).
- (b) is the trap. `User-agent: <ours> Disallow: /` plus `User-agent: Googlebot Allow: /` would let us crawl, defeating the owner's explicit block.
- (d) misreads owners who allow Googlebot and restrict `*` precisely to admit search engines. It is also not what Exa says.
- (c) is exactly Exa's text, with the RFC's own semantics inside each step.

**Evidence class:** E2 (F1), E4 (F3, F5, F11)
**Invariant:** INV-32 and INV-37 (the identity on the wire is the identity whose chain was applied); INV-C3-b.
**Failure mode:** **The chain is implemented as a multi-agent query.** *Effect:* over-permissive verdicts on every host that blocks our token but allows Googlebot. *Detect:* the conformance test "own Disallow + Googlebot Allow → DISALLOW"; K2 replays verdicts on sampled hosts with the reference tool. *Recover:* fix, then replay attempt logs (CT-095) to list affected fetches. Their observations stay (INV-1), but D3 corpus selection can drop them under a `policy_error` basis.
**Implication for the spec:** C6 D7 is implemented as rows 3–4. The identity page publishes the chain (D10).
**Outline delta:** CONFIRMS 20_C6 D7; REALISES Exa's documented precedence (F1).

### D4 — Robots changes: crawling stops within 24 h, nothing is de-indexed, every block is a typed outcome, and Sitemap records become hints

**Decision:**
- A Disallow takes effect at the next snapshot (≤ 24 h, N14). Affected URLs that reach dispatch become `robots_disallowed(token, rule_id)` outcomes with **no network attempt**, counted per host. C1 applies them as outcome rows (18_C4 D10's non-attempt class).
- **No de-indexing** on Disallow (G1 B12; REQ-B3-29). Already-indexed pages age out under D3 corpus policy or are removed by noindex (seen on a refetch the owner allows), owner request or legal basis (14_B3 D11).
- C2 counts a blocked host's T_max misses as `host_blocked`, not as scheduler faults (16_C2 D9; INV-29's counted reason).
- An Allow restored later lifts the block at the next snapshot. A robots flip never deletes anything.
- `Sitemap:` records become CT-077 candidates (`source = robots_sitemap`), deduplicated per snapshot digest (15_C1 D5).

**Options considered:** (a) proactive suppression on Disallow; (b) Exa-exact (chosen; G1 B12).
**Why not the others:** (a) breaks fidelity and over-removes on transient or mistaken robots edits (14_B3 OQ-B3-02, ruled at G1).
**Evidence class:** E2 (F1), E4 (F3); G1 B12
**Invariant:** INV-8 (every block typed and counted); INV-26 (no silent URL loss: blocked URLs stay recorded).
**Failure mode:** **A site publishes `Disallow: /` by mistake for a day.** *Effect:* crawling stops for ≤ 24 h plus the next refresh. Served pages stay. *Recover:* the next snapshot resumes crawling. C2's overdue backlog drains in value order (16_C2 D3).
**Implication for the spec:** the identity page says so in plain words (D10).
**Outline delta:** CONFIRMS G1 B12, 14_B3 D11 and 16_C2 D9.

### D5 — Host capacity: one token bucket plus an outstanding-request cap per host, shared by every identity and class, with a reserved user token and class ceilings

**Decision:**
- **Shared budget.** `cap_rate` (tokens/s), `burst` (default 2) and `cap_concurrency` (outstanding logical requests) per `host_key`. Every class (`page`, `robots`, `sitemap`, `feed`, `user_page`, `user_subpage`) draws on it. Renders draw on D9's render-view budget instead.
- **Initial values.** `cap_rate` = r₀ = 1 fetch/s (`per_host_max_rate`, kept), `cap_concurrency` = 2.
- **Crawler share.** `crawler_rate_max = min(cap_rate, 1 / crawl_delay_crawler)` (D7). Background may take a token only while the bucket holds more than `user_reserve_tokens` (default 1). Background therefore uses the full rate when users are idle, and a user request always finds a token at once.
- **User share.** `user_rate_max = min(0.5 × cap_rate, 1 / crawl_delay_user)`, where `crawl_delay_user` comes only from a user-token group (D7). The floor is 0.1/s on hosts whose `cap_rate` allows it. The user may jump the queue but never raises `cap_rate` or `cap_concurrency` (REQ-C4-08; DI-046).
- **Class ceilings** (`host_class`, PROPOSED):
  - `default` ≤ 4/s and ≤ 4 outstanding;
  - `large` ≤ 20/s, earned automatically after 7 clean days at ≥ 80% of the current rate while demand-bound;
  - `platform` ≤ 200/s, through a reviewed allow-list with K2 evidence (sustained clean latency) or an owner agreement.
  Concurrency is derived as `cap_concurrency = min(class cap, ⌈cap_rate × p90_latency⌉ + 1)` (N12).
- **Owner-declared limits** (extension tier C1): a verified owner rate setting, if built, is one more `min` term. Lower is always honoured; higher only within the class ceiling.
- `limit_reasons[]` records which term binds (`learned`, `crawl_delay`, `class_ceiling`, `owner`, `group`) for K2 and owner support.

**Options considered:**
- (a) a minimum interval only (Mercator, Heritrix);
- (b) per-identity budgets;
- (c) one shared bucket + concurrency + reserve (chosen);
- (d) concurrency only.

**Why not the others:**
- (a) is simple but cannot express bursts or the user reserve, and it couples rate to the last fetch's latency alone.
- (b) lets the host see the sum of both identities, which breaks HD-11's "shared admission accounting".
- (d) lets a fast host absorb unbounded request rates at low concurrency.
- (c) states both limits that matter (A6-021 asks that "token bucket vs minimum interval" be explicit), and the reserve gives C6 a token without a second budget.

**Evidence class:** E4 (F10, F13), E5 (N9, N12); DI-046
**Invariant:** INV-C3-a; INV-6 (every attempt charged to its host).
**Failure mode:** **A large site's demand (N9: 16.5/s) far exceeds the default 4/s.** *Effect:* λ_host rises, and intervals lengthen for its low-value pages (16_C2 D3). *Recover:* the `large` class is earned in ≈ 7 days plus a ≈ 3 h ramp (N10). Faster needs an allow-list entry. *Detect:* `limit_reasons = class_ceiling` on hosts with overdue T0 work.
**Implication for the spec:** C4's gateway host state already carries `outstanding_bg`, `outstanding_user` and `reserved_user_share` (18_C4 §4). C3 supplies the numbers.
**Outline delta:** REALISES DI-046/A6-021; REFINES the B2 `per_host_max_rate` from a constant into a starting value.

### D6 — Adaptive control: AIMD with demand-bound increase, a fixed signal → action table, a reflex at the gateway, and states that never mean "gone"

**Decision:**

| Signal (per host, CT-093 10 s windows) | Action | Owner |
|---|---|---|
| clean 60 s (no 429/503, 5xx + timeouts ≤ 1%, TTFB EWMA ≤ 1.5× baseline) **and** demand-bound (`demanded_rate > crawler_rate_max`, from CT-084) | `cap_rate += 0.1/s`, up to the class ceiling | C3 |
| clean but not demand-bound | hold (no probing for unneeded capacity) | C3 |
| 429 or 503 (any identity) | **immediately:** pause until `Retry-After` (clamped to [1 s, 24 h]; default 60 s if absent) and `cap_rate ÷= 2` | **gateway reflex**, then C3 confirms |
| 5xx + timeouts + resets > 5% of the window's attempts (≥ 3 events) | `cap_rate ÷= 2`; jittered exponential pause from 30 s, doubling to ≤ 6 h while it repeats | C3 |
| TTFB EWMA > 2× baseline (≥ 20 samples) | `cap_rate ×= 0.75` | C3 |
| `403_burst` (≥ 5 403s and > 50% of the window), a challenge (`cf-mitigated`, interstitial fingerprint) or 402 | `health = blocked`: rate → 1 per hour, static probe only, K3 outreach queue; **never** change identity, address or fingerprint | C3 (19_C5 D11; 18_C4 D11) |
| `dns_fail`, `connect_refused` or `tls_fail` bursts | `health = unavailable`: pause with exponential probes (1 min → 6 h); rate unchanged (the server is not overloaded) | C3 |
| `dns_nxdomain` | host `unavailable`; C2 ladders the URLs; never "gone" from one window | C3, C2 |

- **Floors.** `cap_rate ≥ 1/60 s` while `healthy` or `degraded`. Below that, the host is in a timed state with probes.
- **Monotone safety.** Gateway reflexes only lower or pause. Only the C3 controller raises, and only by the additive step. A HostPolicy with a stale `policy_epoch` cannot raise a gateway's rate.
- **Scope.** The host is the unit, across identities (F4: "across the whole hostname"; F12: we cannot know how the server counts us). A 429 seen by a user fetch lowers the crawler's rate too.
- **Group signals.** Correlated failures across ≥ 3 member hosts of a group in one window apply the same AIMD to the group budget (D8).

**Options considered:**
- (a) a fixed rate with error pauses only;
- (b) a latency-proportional delay (Heritrix, F10);
- (c) AIMD with demand gating and a latency signal (chosen);
- (d) a learned per-host rate model.

**Why not the others:**
- (a) under-crawls fast large hosts forever and over-crawls slow ones until they error.
- (b) adapts well to slowness but does not climb for hosts that need more than 1/s.
- (d) is a model nobody can audit, and adds training (HD-9; Q-38's "scalar fitting" rule allows only the EWMA baselines).
- (c) is transport's proven loop (F12): its halving gives fast relief, and gating the increase on demand stops idle hosts drifting to their ceilings.

**Evidence class:** E4 (F4, F5, F10, F12), E5 (N10)
**Invariant:** proposed **INV-C3-d** (signals only lower; only C3 raises); INV-8 (every pause and block a typed state).
**Failure mode:** **AIMD oscillates on a host whose latency is bimodal** (a cache hit or miss origin). *Detect:* the rate's variance and the cut count per day. *Recover:* the baseline is the 24 h min-filter, not the mean. After 3 latency cuts in an hour, the latency rule needs 2.5× for the rest of the day.
**Implication for the spec:** CT-093 stays C4's. The gateway reflex is a new C4 obligation (§12, delta Δ3).
**Outline delta:** REFINES 18_C4 CT-C4-04 ("Advisory: C3 decides" → reflex + reconcile); CONFIRMS 16_C2 D3's capacity-collapse path.

### D7 — Crawl-delay: honoured from the selected group, for the identity that group governs, as a minimum interval with one outstanding request, capped at one day

**Decision:**
- `Crawl-delay: d` (decimal seconds) in the group chosen by D3 for an identity sets that identity's `rate ≤ 1/d` and `concurrency = 1` on the host.
- Values are clamped to [0.1 s, 86,400 s]. Unparseable values are ignored with a parse warning.
- A crawl-delay in a generic group (`*` or a major engine's) governs the crawler, never the user-named mode, consistent with D3's chain.
- A crawl-delay in a user-token group governs the user identity.
- The host's `cap_rate` is unchanged. Crawl-delay is a share limit, and the shared bucket still caps the sum.

**Options considered:** (a) ignore it (Google, Apple; F4, F5); (b) honour up to a cap of 300 s (Heritrix, F10); (c) honour fully up to one day (chosen).
**Why not the others:**
- (a) is defensible for engines with leverage and adaptive limits, but crawl-delay is the one rate an owner can state in robots. A new entrant ignoring it invites blocks.
- (b) honours 300 s when the owner asked for 3,600 s, so we fetch 12× faster than requested.
- (c) costs freshness only on hosts that ask for it. That cost is visible as `limit_reasons = crawl_delay` and in T_max counts.

**Evidence class:** E4 (F3–F5, F10), E5
**Invariant:** INV-C3-a.
**Failure mode:** **`Crawl-delay: 3600` on a news site whose stories agents ask for.** *Effect:* background crawling gets 24 fetches/day, while user-named live fetches still work at ≤ 0.5 × `cap_rate` and keep `0`/N requests servable. *Detect:* T0 overdue with `limit_reasons = crawl_delay`. *Recover:* none automatic. This is the owner's choice. K3 can contact the owner.
**Implication for the spec:** C6 D8's per-host subpage clamp uses `user_rate_max`. Subpages are user mode `subpage`, so they also obey a `*` crawl-delay. Subpage counts on crawl-delayed hosts are therefore lower than N10's ≈ 10 (§12, delta Δ8).
**Outline delta:** new (no earlier note decided crawl-delay); EXTENDS 16_C2's assumed `crawl_delay` field.

### D8 — Group budgets: shared-hosting addresses and multi-domain operators get leased budgets from one C3 service; CDN anycast is exempt from address budgets

**Decision:**
- **Classification** (per address; IPv4 /32, IPv6 /64):
  - `cdn_anycast` if the origin ASN is on the `cdn_networks` artefact;
  - `shared_hosting` if C4's resolver tier has seen ≥ 20 distinct registrable domains on the address in 7 days and it is not a CDN;
  - `dedicated` if only one domain has been seen;
  - `unknown` otherwise.
- **Operator groups.** Hosts under a PSL private suffix whose operator is on `platform_operators` (one company serving many registrable domains from shared infrastructure) form an `operator` group, so salted and spread vbuckets still share one budget.
- **Budgets** (PROPOSED): `shared_hosting` 10/s with 8 outstanding; `operator` 200/s with 64 outstanding (both under AIMD); `cdn_anycast` none; `dedicated` none beyond the host.
- **Mechanism.** The group-budget service leases tokens (≤ 10 s TTL) to every cell with member hosts in its vbuckets, in proportion to recent demand. The gateway checks the lease for the **pinned** address's group at connect time (18_C4 D5 pins the address), so a host that moved addresses is charged to its new group. The overshoot is bounded by the outstanding leased tokens.
- **Partition.** A cell that cannot reach the service uses the last lease until it expires, then a floor of 1 outstanding request per group. That is stated, as in 20_C6 D10.
- The same service serves `subresource_host` budgets (D9) and `user_region` sub-budgets (20_C6 D10), so there is one lease implementation.

**Options considered:**
- (a) no address budgets (host only);
- (b) address budgets for every address (BUbiNG-style);
- (c) classified groups with CDN exemption and leases (chosen);
- (d) route by address instead of by domain.

**Why not the others:**
- (a) lets 5,000 shared-hosting domains draw 5,000/s from one server (N15).
- (b) throttles a third of the web to one CDN edge's budget (18_C4 F13).
- (d) breaks vbucket ownership for everything else (C1–C6 all partition by registrable domain).
- (c) keeps the common case local and pays a lease RPC only for the minority of hosts in groups.

**Evidence class:** E4 (F13; 18_C4 F13), E5 (N15)
**Invariant:** INV-C3-a at group level; INV-6.
**Failure mode:** **A shared host's address is misclassified as `dedicated`** (few domains seen yet). *Effect:* up to `k × cap_rate` until the domain count crosses 20. *Detect:* correlated 5xx across member hosts, which triggers group formation from signals, not only from counts. *Recover:* group AIMD at once.
**Implication for the spec:** C4's resolver tier exports `(address → domains seen)` counts. The group-budget service is small (≈ 10⁴ lease RPCs/s fleet-wide at most).
**Outline delta:** answers OQ-079, 15_C1 OQ 9 and 18_C4 OQ 3 (C3 owns the group budget); CONFIRMS 18_C4 D1's "leased tokens" pattern.

### D9 — Render and subresource politeness: a render-view budget per host, a per-render concurrency cap, third-party `static_asset_cdn` budgets, robots per subresource host, cache hits free

**Decision:**
- **First-party** requests of a render (the page's registrable domain) are admitted by the host's **render-view budget**:
  - `render_view_rate` defaults to 0.2 renders/s (one render per 5 s per host) under AIMD;
  - each admitted render may have ≤ 6 outstanding first-party requests (browser-like, hypothetical) inside C5's grant (≤ 150 requests, ≤ 8 MiB);
  - every request is still **recorded** in the host's window counters and attempt log, so its 429s and latency drive D6.
- **Third-party** requests draw on the subresource host's `subresource_rate`, leased from its owner cell via CT-C3-03.
  - `cdn_class = static_asset_cdn` (curated list, plus hosts whose responses carry long `Cache-Control` and high shared-cache reuse in C5's zonal cache) gets a high leased budget (PROPOSED 500/s per host fleet-wide, under AIMD);
  - other third parties get the default host budget.
- **Zonal cache hits** (19_C5 D5) make no network request and cost nothing.
- **Robots:** each subresource is evaluated with `Verdict(crawler, subresource, url)` for **its own** host. DISALLOW → failed and counted (`robots_blocked`), as 19_C5 D5 decided. A live render under the user identity uses mode `subpage` for third-party hosts and `named` only for the navigation URL.

**Options considered:** (a) charge every subresource to the page token bucket (19_C5 D5's literal text); (b) no politeness for subresources; (c) render-view budget + subresource budgets (chosen).
**Why not the others:**
- (a) at 1/s makes a render take ≈ 24 s of first-party requests (N11), past the 10 s settle cap (19_C5 D7). Renders would fail by construction.
- (b) multiplies origin load uncounted (A6-023).
- (c) treats a render as one page view, which is what servers are provisioned for, while keeping every request visible to the feedback loop.

**Evidence class:** E5 (N11), DI-048/A6-023, 19_C5 D5
**Invariant:** INV-6 (every subresource charged); INV-C3-a (render views bounded per host).
**Failure mode:** **A site behind a JavaScript framework issues 120 first-party XHRs per render.** *Effect:* the grant caps it at 150 and concurrency at 6. AIMD sees the latency and lowers `render_view_rate`. *Detect:* first-party requests per render > 100 for a template (C5 CT-101). *Recover:* C5 template policy `never` if the gain is low (19_C5 D1).
**Implication for the spec:** CT-098 `RenderGrant` carries `render_view_token` and the first-party concurrency cap (§12, delta Δ6).
**Outline delta:** REFINES 19_C5 D5's accounting; REALISES DI-048's "separate budgets for navigations and subresources".

### D10 — Identities: four tokens with separate Signature-Agent URLs and directories, honest purpose statements, short directory caches, longer directory signatures, address lists behind a flag

**Decision:**

| identity_id | Product token (placeholder) | User agent | Classes | robots chain | C0 |
|---|---|---|---|---|---|
| `crawler` | `<P>SearchBot` | `Mozilla/5.0 (compatible; <P>SearchBot/1.0; +https://crawler.<domain>/)`; the renderer uses a Chrome string + token (19_C5 D11) | page, robots, sitemap, feed, subresource | D3 row 1 | yes |
| `crawler_images` | `<P>SearchBot-Images` | as above with the image token | image | D3 row 2 | reserved |
| `user` | `<P>User` | `Mozilla/5.0 (compatible; <P>User/1.0; +https://user.crawler.<domain>)` | user_page, user_subpage | D3 rows 3–4 | yes |
| `user_images` | `<P>User-Images` | as above | user image | user chain | reserved |

- **Tokens** use only `[A-Za-z_-]` and appear as substrings of the UA (F3; F11).
- **One Signature-Agent URL and key directory per identity** on distinct hosts, so origins can rate-limit or block each separately (F9).
- **Directory responses** are served with `Cache-Control: max-age=300` (as Exa's are, F2) and **self-signed with `expires` = 24 h**, following App. C.8: revocation comes from the short cache and from republishing, not from signature expiry. Request signatures keep `expires` ≤ 300 s (18_C4 D4). A removed key therefore stops verifying within ≈ 10 min (N13).
- **Rotation:** monthly. Add the next key ≥ 7 days before use, keep the old key until its last signature expires, then remove it (F9 §5.5.2).
- **Purpose statements** (published, K3 owns the text):
  - crawler: "search and retrieval; links users to your content";
  - user: "fetches only when a user or an application asks; not used to decide search inclusion".
  - Both: no logins, paywalls, CAPTCHAs or forms. The chains of D3, the controls of D11 and contact channels, ideally from the domain concerned (F1).
  - No identity claims or seeks AI-training use (HD-9; F8's default Disallow list).
- **Address lists and rDNS:** pools per identity are built regardless (18_C4 D11). Publication is behind 18_C4 OQ 2's flag. Every other major operator publishes them (F5, F6), Exa does not (F1).

**Options considered:**
- (a) one identity for both actors;
- (b) two identities sharing one Signature-Agent URL;
- (c) separate identities end to end (chosen);
- (d) 300 s directory signatures as Exa does.

**Why not the others:**
- (a) makes user fetches bypass robots under the crawler's name, which HD-11 forbids.
- (b) lets owners block only both identities or neither at the verification layer, the layer CDNs act on (F1: validated at the edge).
- (d) is Exa's choice and works when verifiers fetch directly. Redistributors that republish keys lose verification at each expiry (F9 C.8). It is an internal parameter; either value keeps the public behaviour.

**Evidence class:** E2 (F1, F2), E4 (F3, F6, F8, F9)
**Invariant:** INV-32 (identity bound at egress); INV-37 (honest identity); proposed **INV-C3-c** (verdict provenance per admitted fetch).
**Failure mode:** **A signing key leaks.** *Effect:* signatures made with it verify until verifiers' cached directories expire (≤ 300 s after removal) and the stolen signatures' own `expires` passes (≤ 300 s). *Recover:* remove the key, promote the next one, republish at once. *Detect:* signatures seen from foreign source addresses (18_C4 D4).
**Implication for the spec:** CT-094 adds `directory_cache_max_age_s` and `directory_sig_ttl_s`. 18_C4 D4's failure text is corrected (§12, delta Δ4).
**Outline delta:** CORRECTS 18_C4 F1 (four tokens) and D4 (revocation latency); CONFIRMS HD-11.

### D11 — Site-owner controls and usage preferences: an enforced control matrix, AI-usage preferences recorded per observation, a default mapping K3 can change, no payment at C0

**Decision:**

| Owner control | Effect | Clock | Enforced by |
|---|---|---|---|
| `User-agent: <P>SearchBot` Disallow (or the chain's fallback group) | stop background crawling; no de-index (D4) | ≤ 24 h | C3 verdict at permit minting |
| noindex (meta or `X-Robots-Tag`) | suppression (RM1) on the next fetch that sees it | T_max + RM1 (16_C2 D9) | B3 D11; inline on live fetch (20_C6 D6) |
| `User-agent: <P>User` Disallow | refuse user live fetch (`SOURCE_NOT_AVAILABLE`) | ≤ 24 h (cached); not applied on an unknown verdict | C6 D7 via C3 |
| Crawl-delay | rate share (D7) | ≤ 24 h | gateway |
| 429/503/`Retry-After` | pause + halve (D6) | immediate | gateway reflex |
| Owner request, legal takedown, erasure | `do_not_fetch` + suppression | RM1 ≤ 15 min | B3 D11; C1 flags; checked at readiness |
| `Content-Usage` (robots rule or HTTP header) and `Content-Signal` | `UsagePreference` record per observation (CT-C3-06), mapped below | ≤ 24 h (robots); per fetch (header) | serving gates, D3, B3 |
| challenge, 402 | `blocked`; never pay, never evade (D6) | immediate | C3, C4, C5 |

- **Parsing.** `Content-Usage` lines are attached to the group they appear in and path-scoped by longest match (F7). Conflicts combine most-restrictive. `Content-Signal` keys map as `search` → `search`, `ai-input` → `ai-use`, `ai-train` → `train-ai`; unknown keys are kept raw. C4 must store the `Content-Usage` response header (§12, delta Δ5).
- **Default mapping** (a policy artefact; K3 ratifies; OQ 2):
  - `train-ai` → not applicable. We train no models (HD-9). Recorded only.
  - `search=n` → suppression basis `usage_pref`. The page is not served in Search or Contents results, though the crawler may fetch it if robots allows. That is the vocabulary's own split between acquisition and usage (F7).
  - `ai-use=n` → the page is excluded as **input to generative stages**: Answer, summaries, research synthesis, Websets enrichment. It stays in Search results with links and highlights, because excerpts "assist users in evaluating the relevance" (F7 §4.3).
  - `unknown` → allowed (no assumed restriction).
- **Contents raw text** returned to a customer's own model is a grey zone (F7: issue 249 on "directly provided"). The default treats Contents as the `search` category when results come from our index, and the request as user-provided when the caller named the URL. Both are flagged (OQ 2).
- **What C3 enforces from ToS.** Nothing automatically: terms of service are not machine-readable. Owners use the control channels above, and K3 handles complaints by `do_not_fetch`. The behavioural constraints (GET/HEAD only, no credentials, forms, CAPTCHA solving or paywall bypass; F1) are gateway rules (18_C4 D4).

**Options considered:**
- (a) ignore usage signals (they are drafts);
- (b) treat any usage restriction as a crawl block;
- (c) record everything; map per surface by policy (chosen).

**Why not the others:**
- (a) ignores machine-readable statements that a major CDN frames as express legal reservations (F8). Recording costs almost nothing.
- (b) conflates acquisition and usage, which both the IETF draft and the CDN separate explicitly (F7, F8). It would also over-remove.
- (c) keeps the evidence with each observation (INV-5) and lets K3 change the mapping without re-crawling.

**Evidence class:** E4 (F7, F8), E2 (F1), E5
**Invariant:** INV-4 (removal dominates, including the `usage_pref` basis); INV-5 (preferences travel with observations).
**Failure mode:** **A site sets `ai-use=n` in robots, and an agent's Answer request cites its page.** *Effect:* the page can be a Search result but not an Answer input. The Answer cites only admissible sources and discloses nothing about the exclusion. *Detect:* K2 counts exclusions by basis. *Recover:* a mapping change is a policy-artefact version, applied at serving time, with no re-crawl.
**Implication for the spec:** H5/I1 read `usage_pref` at hydration. D3 and B3 add the basis.
**Outline delta:** EXTENDS 14_B3 D11 (a new suppression basis) and HD-9 (training preference recorded, not applicable).

### D12 — Policy freshness and failure safety: monotone policy epochs, verdict validity, and fail-safe clamps when C3's state is stale

**Decision:**
- Every HostPolicy carries a `policy_epoch` (monotone per host, persisted) and `valid_until` = now + 60 s. The gateway ignores a lower epoch (INV-12 discipline).
- **Stale policy.** If no fresh HostPolicy arrives within 60 s, the gateway keeps the last one but **cannot raise**. Past 10 min stale, it clamps the host to `min(current, r₀)`, so a stuck controller drifts toward politeness, never away from it.
- **Verdict validity.** A verdict's `valid_until` is ≤ the snapshot's `expires_at`. A permit minted with an expired verdict is refused, and the URL returns to readiness.
- **Failover.** A new owner reloads snapshots and HostPolicy from durable copies (D1). A missing snapshot means `unknown` (not ready). Robots re-fetches for missing snapshots are rate-limited to a per-cell robots budget (PROPOSED 2% of the cell's attempts), so a cold start cannot become a robots storm.
- **Every admitted permit carries `(robots_obs_id, policy_version, policy_epoch)` into the observation's metadata** (CT-092 → CT-074), and the attempt log records the same.

**Options considered:** (a) trust the last policy indefinitely; (b) stop all fetching when C3 is stale; (c) freeze then clamp (chosen).
**Why not the others:**
- (a) keeps raising-capable state alive after its controller died.
- (b) turns a C3 bug into a crawl outage.
- (c) degrades toward the safe side at a stated rate.

**Evidence class:** E5; DI-047 ("admission pauses when authority is unknown")
**Invariant:** INV-12; INV-C3-c; INV-C3-d.
**Failure mode:** **The C3 controller thread deadlocks in one cell.** *Effect:* rates freeze for 10 min, then fall to r₀. Robots refresh stops, so verdicts expire after ≤ 24 h and hosts go not-ready. *Detect:* `policy_epoch` progress per cell (a K2 alarm at 2 min). *Recover:* a restart that reloads persisted state.
**Implication for the spec:** C4's gateway enforces `valid_until` and the clamp (§12, delta Δ3).
**Outline delta:** REFINES DI-047 for policy state (not only ownership).

---

## 7. Deep dives (mechanism → invariant → decision)

### 7.1 Why the robots chain must not be a union

*Mechanism.* Exa's precedence names three steps (F1). RFC 9309 merges groups only for the **same** token (F3). Google's matcher, asked about several tokens, answers "allowed if any is allowed" (F11). Take a robots file with `User-agent: <ours> / Disallow: /` and `User-agent: Googlebot / Allow: /`. Asking the matcher about `[<ours>, Googlebot]` returns ALLOW. Evaluating our token alone, then stopping because the file names it, returns DISALLOW.
*Invariant.* INV-C3-b and owner intent. An explicit group for our token is final.
*Decision.* D3: one token per query, stop at the first token named. Conformance test 1 in REQ-C3-04.

### 7.2 Why the user reserve is a token, not a separate budget

*Mechanism.* HD-11 wants different robots semantics but shared load accounting. With two buckets the server sees their sum. With one bucket and no reserve, background work at full rate leaves the user queue waiting up to `1/cap_rate` per queued fetch. C6's fail-fast admission (20_C6 D4) would then refuse URLs it could have served. A reserve of one token, which background may not take, gives the user an immediate token. Background still uses the whole rate when users are idle, because the reserve refills from the same stream.
*Invariant.* INV-C3-a: the total stays ≤ `cap_rate × t + burst`.
*Decision.* D5. The arithmetic for 20_C6 N10 still holds: `burst + rate × (T − fetch)` with the user rate.

### 7.3 Signals are shared, raises are earned

*Mechanism.* A server's rate limiter counts us however it likes: per address, per agent, per signature URL (F12). If a user fetch's 429 lowered only the user share, the crawler would keep sending into an overloaded limiter. AIMD's halving relieves the server within one round trip at the gateway. The additive step, applied only when demand needs capacity, climbs to a big host's need in hours (N10) without ever probing hosts that need nothing.
*Invariant.* INV-C3-d.
*Decision.* D6.

### 7.4 Address budgets in a CDN-concentrated web

*Mechanism.* BUbiNG's IP politeness assumed one address ≈ one server (F13). In 2026 one CDN fronts 30.5% of sites (18_C4 F13) behind a few anycast addresses, so address budgets would serialise a third of the web. The real shared resource is a shared-hosting server or a platform's infrastructure. We detect the first by counting domains per non-CDN address, and the second by operator lists.
*Invariant.* INV-C3-a at group level.
*Decision.* D8: group kinds, CDN exemption, leases.

### 7.5 Revocation is a cache, not a signature

*Mechanism.* Web Bot Auth has no revocation (F9). A removed key keeps verifying until each verifier's cached directory expires. Exa caches for 300 s and signs its directory response for 300 s (F2). Short response signatures hurt redistributors and add nothing (F9 C.8).
*Invariant.* INV-32.
*Decision.* D10: `max-age` 300 s, response signature 24 h, request signature ≤ 300 s, so a removed key is dead in ≈ 10 min.

---

## 8. Trade-offs and alternatives (by mechanism)

| Concern | Option | Mechanism | Pro | Con | Our choice |
|---|---|---|---|---|---|
| Group selection | RFC-strict (own → `*`) | per-token merge | standard-pure | diverges from Exa's owner contract | flagged alternative (OQ 1) |
| | Exa chain, in order (**Exa DOCUMENTED**, F1; Apple precedent, F5) | first named token wins | fidelity; owners' Googlebot rules carry over | not RFC's letter | **chosen** (D3) |
| | chain as union | "any allowed" | trivial with a multi-agent matcher (F11) | over-permissive | rejected (7.1) |
| Rate shape | min interval × latency (Heritrix, F10; Mercator, F13) | delay = k × duration | simple, self-slowing | no burst, no reserve, no climb | latency signal only |
| | capacity × demand with hostname-wide slow-down (Google, F4, 16_C2 F9) | adaptive limit | proven at scale | internals undisclosed | the shape we follow |
| | token bucket + concurrency + AIMD | KKT-friendly (16_C2 D3) | explicit, auditable | constants to tune | **chosen** (D5, D6) |
| Crawl-delay | ignore (Google, Apple) | — | engines with leverage | owners' one rate knob lost | rejected |
| | ≤ 300 s (Heritrix) | clamp | bounds pathologies | faster than asked | rejected |
| | ≤ 1 day | min interval | owner intent | freshness on those hosts | **chosen** (D7) |
| Shared hosting | no address level | — | simple | N15 overload | rejected |
| | every address (BUbiNG, F13) | per-IP queue | classic | throttles CDNs | rejected |
| | classified groups + leases | lease service | exact where it matters | a service to run | **chosen** (D8) |
| Verification | UA string only | header | universal | spoofable (F1, F6) | never alone |
| | IP lists + rDNS (Google, OpenAI, Apple, CCBot; F5, F6) | address ownership | WAF-friendly | ties identity to egress | flagged (18_C4 OQ 2) |
| | Web Bot Auth signatures (**Exa DOCUMENTED**, F1, F2) | Ed25519 per request | address-independent, per-identity URL | draft protocol | **chosen** (D10) |
| Usage controls | control-only tokens (Google-Extended, Applebot-Extended; F5, F6) | robots groups for use | deployed widely | one token per vendor | we honour our own tokens' groups |
| | IETF `Content-Usage` (F7) | vocab + robots/header | vendor-neutral | draft | **parsed** (D11) |
| | `Content-Signal` (F8) | robots line | deployed by a large CDN | vendor-defined | **parsed** (D11) |

---

## 9. Invariants upheld

| Invariant | How C3 upholds it |
|---|---|
| **INV-C3-a (new) Politeness bound** | For every host and group, admitted logical requests across all identities and classes in any interval t are ≤ `cap_rate × t + burst`, and outstanding ≤ `cap_concurrency`. Degraded modes (leases, partitions) have stated overshoot (D5, D8). Test: a gateway trace replay checker per host |
| **INV-C3-b (new) Fail-closed robots for automation** | A crawler-identity background or subresource fetch, or a user-identity subpage fetch, is admitted only on ALLOW from a snapshot that is within TTL, or within the unreachable-exception rules. UNKNOWN never admits (D2, D3). Test: cold-cache drill |
| **INV-C3-c (new) Verdict provenance** | Every observation from an admitted fetch records `robots_obs_id`, `policy_version` and `policy_epoch` (D12). Refines INV-5. Test: the audit query "why was URL u fetched at t" |
| **INV-C3-d (new) Signals only lower** | No gateway reflex or stale policy raises a host's or group's admitted rate. Only the C3 controller raises, by the additive step (D6, D12). Test: a stale-epoch injection |
| INV-1 | Robots fetches are observations (D2) |
| INV-4 | `do_not_fetch` checked at readiness. `usage_pref` is a suppression basis (D11) |
| INV-6 | Every class, render and subresource is charged to a host or group budget (D5, D9) |
| INV-7 | `t_robots`, `robots_expires_at`; `backoff_until` on the monotonic clock (§4) |
| INV-8 | `robots_disallowed`, `host_backoff`, `group_budget_wait` and `blocked` are typed and counted (D4, D6) |
| INV-10 | User sub-budgets for read regions are leased. Robots replication carries no tenant data (D1, D8) |
| INV-12 | `policy_epoch` is monotone. Stale policy cannot raise (D12) |
| INV-26 | Blocked URLs stay recorded with a reason (D4) |
| INV-29 | Blocked or unavailable hosts are counted reasons for T_max misses (D4) |
| INV-31 / INV-32 / INV-37 | Verdicts at permit minting per hop; per-identity chains; never evade (D3, D6, D10) |

---

## 10. Failure modes and drills

| Drill | Inject | Detect | Expected response | Invariant |
|---|---|---|---|---|
| FD-1 | robots.txt 503 on a top host for 6 h | `robots_unreachable` share | background stops at once; user named continues within budget; no URL marked gone; resumes on success | INV-C3-b |
| FD-2 | robots.txt 200 with an HTML login page | `robots_suspect` count | last good copy used; else ALLOW at r₀ with flag | INV-C3-b |
| FD-3 | robots `own Disallow /` + `Googlebot Allow /` | conformance test | DISALLOW for the crawler; user named unaffected | INV-C3-b |
| FD-4 | 5,000 domains on one non-CDN address | group formation, per-address rate | group budget 10/s; overshoot ≤ outstanding leases | INV-C3-a |
| FD-5 | a CDN challenges every crawler request | `403_burst` and challenge rate per CDN ASN | hosts `blocked`; probes 1/h; K3 queue; no identity or address change | INV-37 |
| FD-6 | 429 with `Retry-After: 31536000` | clamp counter | pause 24 h, then one probe; URLs not dropped | INV-C3-d |
| FD-7 | C3 controller stall in one cell | `policy_epoch` progress | freeze 60 s → clamp to r₀ at 10 min; verdicts expire → not ready | INV-C3-d |
| FD-8 | signing-key leak | foreign-source signatures | remove key; verification ends ≤ ≈ 10 min (N13) | INV-32 |
| FD-9 | matcher regression (union semantics) | K2 differential replay | fix; list affected fetches from attempt logs; D3 `policy_error` basis | INV-C3-c |
| FD-10 | cell failover with 273 vbuckets | robots re-fetch rate | snapshots reloaded; re-fetch ≤ 2% of the cell's attempts | INV-C3-a |
| FD-11 | `Crawl-delay: 3600` on a T0 host | `limit_reasons` | 24 fetches/day background; live fetch still served | INV-C3-a |
| FD-12 | group-budget service partition | lease expiry | last lease then floor of 1 outstanding per group | INV-C3-a |

---

## 11. Evolution (v0 → design point → 10×)

- **v0** (one cell; Q-15's small corpus):
  - the same `HostPolicy`, `Verdict` and identity contracts;
  - robots fetched inline when the host is first dispatched (dispatch waits), 24 h TTL, the full failure ladder;
  - fixed r₀ = 1/s and 1 outstanding;
  - 429/503 reflex and pause only, with no AIMD climb and no group service (one cell sees every host);
  - the crawler and user identities signed, the directories published.
- **Design point:** everything above. AIMD and class ceilings; group budgets for shared hosting and operators; usage preferences recorded and mapped; read-region user sub-budgets through the same lease service.
- **10×:**
  - robots fetches rise toward N3's 3.1% if the touched-host count grows. Still a small class;
  - the compiled robots RAM per node stays ≈ constant, because cells scale with hosts;
  - the group-budget service shards further;
  - owner-verified rate settings (extension C1) and per-tenant authenticated identities (Q-33, C3 tier: per-tenant credentials need their own identity, never shared with the public crawler).

---

## 12. Reconciliation with the downstream assumptions (OQ-082; Y3 §4.6, Y3-X6)

**One record serves all four notes.** CT-C3-01 `HostPolicy` plus CT-C3-02 `Verdict` covers every assumed field:

| Assumed by | Assumed field or behaviour | C3 answer | Status |
|---|---|---|---|
| 16_C2 (Register deltas; D3) | `{host_key, ip_group, max_rate, crawl_delay, health, epoch}` | `host_key` ✓; `ip_group` → `groups.ip_group_key` ✓; `max_rate` → **`crawler_rate_max`** (Δ1); `crawl_delay` → `robots.crawl_delay_s.crawler` ✓; `health` ✓ (5 states); `epoch` → **`policy_epoch`** (Δ1) | satisfied, with Δ1 |
| 16_C2 D3 | IP-group multiplier from C3's cross-partition budget | the group-budget service (D8) gives the group rate. C2 computes a group multiplier the same way as λ_host | satisfied |
| 18_C4 §3 | `{robots verdict(identity, url), host_rate, host_concurrency, ip_rate?, ip_concurrency?, backoff_until, crawl_delay}` | verdict → CT-C3-02 (adds `mode`); `host_rate` → `cap_rate`; `host_concurrency` → `cap_concurrency`; `ip_*` → **group lease** (Δ2); `backoff_until` ✓; `crawl_delay` ✓ | satisfied, with Δ2 |
| 18_C4 OQ 3 | CDN anycast exempt from per-IP budgets; shared hosting budgeted by leased tokens | confirmed, plus `operator` groups (D8) | satisfied, extended |
| 18_C4 CT-C4-04 | "Advisory: C3 decides" | C3 decides, except an **immediate gateway reflex** on 429/503 (Δ3) | differs (Δ3) |
| 18_C4 D4 | key leak: "remove from the directory, which ends verification at the edge immediately" | bounded by verifier caches (≤ 300 s) + request-signature expiry (≤ 300 s) (Δ4) | differs (Δ4) |
| 18_C4 §4 | header allow-list | add `Content-Usage` (and `cf-mitigated`, already requested by 19_C5) (Δ5) | differs (Δ5) |
| 18_C4 F7 | robots outcome: 4xx = allow | 429 → unreachable; HTML-200 → suspect (D2) | differs (Δ7) |
| 19_C5 §3 / D5 | robots verdict per subresource host and identity; `subresource_capacity`; `cdn_class` | `Verdict(crawler, subresource, url)` ✓; `subresource_rate/concurrency` ✓; `cdn_class` ✓ (3 values) | satisfied |
| 19_C5 D5 | first-party requests "charged to the page host's counters … (exact, as for fetches)" | counted in the host's accounting, but **admitted by `render_view_rate` + a per-render concurrency cap**, not the page token bucket (Δ6) | differs (Δ6) |
| 20_C6 §3 / D7 | robots verdicts per identity and mode; host rate and concurrency; reserved user share; backoff | modes `named`, `subpage`, `admission` ✓; `user_reserve_tokens` + `user_rate_max` ✓; backoff ✓ | satisfied |
| 20_C6 D6 cond. 6 | crawler identity's robots verdict from C3's cache; unknown → admit nothing | `Verdict(·, admission, url)` evaluates the crawler chain; UNKNOWN → C3 schedules an async fetch | satisfied |
| 20_C6 D7 | named URLs exempt from generic groups; user-token group honoured; subpages user → `*`; no wait on robots for named URLs | D3 rows 3–4; D2 (the user never fetches robots; the crawler identity does) | satisfied |
| 20_C6 N9–N10, D8 | `per_host_max_rate` 1/s for the subpage clamp | r₀ = 1/s kept as the starting value; the actual `user_rate_max` varies and is lower on crawl-delayed hosts (Δ8) | differs (Δ8) |
| 20_C6 D10 | leased per-host user sub-budgets; 25% floor on partition | served by CT-C3-03 (`user_region` kind); floor unchanged | satisfied |
| B2 worksheet | `per_host_max_rate` = 1 | kept as r₀; the class ceilings and AIMD are new rows | satisfied, extended |
| 15_C1 §3 | `Sitemap:` records from parsed robots | CT-C3-08 | satisfied |

**Conflict deltas** (each names the downstream decision it affects; downstream notes are not edited):
- **Δ1 → 16_C2 D3 / REQ-C2-15.** C2's single `max_rate` becomes two fields. C2 must plan against `crawler_rate_max`, the crawler's share after the user reserve and crawl-delay, not `cap_rate`. Its `epoch` is `policy_epoch` (per host), distinct from the vbucket `owner_epoch` it already fences on.
- **Δ2 → 18_C4 §3 and D1.** Per-IP limits are not inline fields. They live on a group record leased from C3's group-budget service, which subsumes C4 D1's "small IP-budget service". Group kinds include `operator`. The gateway checks the lease for the **pinned** address at connect time.
- **Δ3 → 18_C4 CT-C4-04 / D10 and REQ-C4-08.** The gateway must apply an immediate reflex on 429/503: pause until `Retry-After`, halve the host rate. It must also enforce HostPolicy `valid_until` with D12's freeze-then-clamp. CT-093 remains the reconciling feed.
- **Δ4 → 18_C4 D4 failure mode and REQ-C4-07; CT-094.** Key removal stops verification within verifier cache lifetimes (≤ ≈ 10 min end to end), not immediately. CT-094 gains `directory_cache_max_age_s` (300) and `directory_sig_ttl_s` (24 h). Identities are four, not three (F1).
- **Δ5 → 18_C4 §4 header allow-list and REQ-C4-20.** Add `Content-Usage`, so CT-C3-06 can be built from the observation.
- **Δ6 → 19_C5 D5 and CT-098.** First-party subresources are admitted by the render-view budget (default 0.2 renders/s per host, ≤ 6 outstanding per render), not one token each from the page bucket. `RenderGrant` carries a `render_view_token`. At 1/s per request, renders could not finish inside 19_C5 D7's 10 s cap (N11).
- **Δ7 → 18_C4 F7 mapping and D12.** A robots 429 maps to `unreachable_hold`, and an HTML body with no rules maps to `suspect`. C4 reports status, content type and parse-relevant flags. C3 owns the mapping.
- **Δ8 → 20_C6 D8 and N10.** The subpage clamp uses `user_rate_max`, and subpage mode obeys a `*` crawl-delay. So the ≈ 10 live subpages per host at default T holds only where the user rate is ≥ 1/s. On crawl-delayed hosts the clamp is lower and is disclosed by the existing `CLAMPED_VALUE` notice.

---

## Reference product

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (crawler page, 2026-11-13): ExaSearchBot; own group → major engines → `*`; "rate-limited per site"; signed with Web Bot Auth, verification "regardless of the request's IP address"; noindex removes after re-fetch; ExaSearchBot-Images.
> - **DOCUMENTED** (ExaUser page, 2026-11-02): ExaUser, its own key directory; "robots.txt rules may not apply"; not used for search inclusion; ExaUser-Images.
> - **OBSERVED** (key directories, 2026-11-30): one Ed25519 key each, `max-age=300`, self-signed responses with 300 s lifetimes.
> - **UNKNOWN:** the rate mechanism, back-off, crawl-delay handling, shared-hosting budgets and usage-preference handling.

---

## Open questions

1. **Robots precedence: Exa's chain vs RFC-strict (q-candidate).** D3 follows Exa's documented "own → major engines → `*`" (F1), which departs from RFC 9309's MUST to obey `*` when no group matches (F3). The engine list (`Googlebot`, `Bingbot`) is our guess, because Exa does not name it. *Hedge:* the chain is a policy artefact. RFC-strict is a one-line change.
2. **Usage-preference mapping (q-candidate).** D11 defaults to: `search=n` → a suppression basis; `ai-use=n` → excluded from generative inputs; `train-ai` → recorded only; Contents treated as `search` for index-served results and as user-provided for named URLs. The drafts can change (F7), the EU text was INACCESSIBLE (F8), and Exa's handling is unknown. *Hedge:* mapping is versioned and applied at serving time, so no re-crawl is needed. K3 and the operator rule.
3. **Crawl-delay honoured up to one day (q-candidate).** D7 is stricter than Google and Apple (ignore) and Heritrix (≤ 300 s). *Hedge:* the cap is config. K2 measures freshness loss on crawl-delayed hosts.
4. **Class ceilings and AIMD constants** (r₀ = 1/s, +0.1/s per clean minute, halving, 4/20/200 ceilings) are PROPOSED. K2 must measure per-host error responses against rate before X1 freezes them.
5. **`major_engine_tokens` and `cdn_networks` artefacts** need an owner and a review cadence (K3 for the tokens, K2 for the ASN list).
6. **Owner-verified rate controls** (a webmaster-tools-style setting) are an extension (C1 tier). Exa documents only email contact (F1).
7. **Image identities** are reserved. Their chains (D3 row 2) need confirming when images enter scope.
8. **Robots for tenant-private corpora (Q-33, C3 tier).** Authenticated fetches for a tenant likely need their own identity and robots posture. Deferred with 18_C4 OQ 8.
9. **X2 must ratify Δ1–Δ8** against 16_C2, 18_C4, 19_C5 and 20_C6, and close OQ-082 and OQ-079.

## Spec requirements emitted

1. **REQ-C3-01 (MUST)** Robots is fetched once per authority `(scheme, host, port)` by the owner cell under the crawler identity, cached ≤ 24 h (`clamp(max-age, 1 h, 24 h)`), refreshed ahead at 80% of TTL for hosts with due work, and committed as an observation. *Acceptance:* a fixture with `max-age` 2 h refreshes at ≈ 1 h 36 min; the robots observation exists with `t_robots`.
2. **REQ-C3-02 (MUST)** The robots state machine is §4's: 4xx except 429 → ALLOW all; 5xx, 429 or network → 12 h hold, then the last good copy ≤ 30 days old; HTML-200 with no rules → suspect. *Acceptance:* fixtures for 404, 403, 429, 503 and an HTML login page, plus a 31-day unreachable simulation.
3. **REQ-C3-03 (MUST)** The parser follows RFC 9309 (merge per token, most-octets match, allow on ties, `$`/`*`, percent-encoding, ≥ 500 KiB, other records never terminate groups) and accepts `crawl-delay`, `Sitemap`, `Content-Usage` and `Content-Signal`. *Acceptance:* the RFC's §2.2 and §5 examples, plus a differential corpus against a reference implementation.
4. **REQ-C3-04 (MUST)** Group selection follows D3's table, evaluated as an ordered chain, one token at a time. *Acceptance:* test 1, "own `Disallow: /` + `Googlebot Allow: /` → crawler DISALLOW"; test 2, "only `*` Disallow → user named ALLOW, user subpage DISALLOW"; test 3, "user-token Disallow → user named DISALLOW".
5. **REQ-C3-05 (MUST)** No background, subresource or subpage fetch is admitted without an ALLOW verdict valid at permit minting. Verdicts are evaluated at every redirect hop (INV-C3-b). *Acceptance:* a cold-cache drill shows zero page attempts before the robots outcome.
6. **REQ-C3-06 (MUST)** A Disallow stops background fetching within 24 h + one dispatch cycle and never de-indexes. Blocked URLs yield `robots_disallowed` with no network attempt (G1 B12). *Acceptance:* a robots flip fixture plus a served-set diff showing no removal.
7. **REQ-C3-07 (MUST)** One token bucket (`cap_rate`, `burst`) and one outstanding-request cap per host are shared across all identities and non-render classes. Background never takes the `user_reserve_tokens`. The user never exceeds `user_rate_max` ≤ 0.5 × `cap_rate`. *Acceptance:* a mixed-load trace replay shows total ≤ `cap_rate × t + burst` and a user wait ≤ 1 token interval at steady state.
8. **REQ-C3-08 (MUST)** The gateway applies an immediate reflex on 429/503 (pause until Retry-After, clamped to [1 s, 24 h], default 60 s; halve the host rate) regardless of identity. *Acceptance:* a fixture server returns 429 with Retry-After 30; the next request to the host is ≥ 30 s later from either identity.
9. **REQ-C3-09 (MUST)** AIMD follows D6's table. Increase happens only while the host is demand-bound. No signal path raises a rate (INV-C3-d). *Acceptance:* a simulated host with capacity 5/s and demand 10/s converges to [2.5, 5]/s and never exceeds 5/s for more than one window. A non-demand-bound host stays at its rate.
10. **REQ-C3-10 (MUST)** 403 bursts, challenges and 402 move a host to `blocked` (1 probe per hour) and never change identity, address, UA or fingerprint. *Acceptance:* FD-5; a config lint shows no rotation path.
11. **REQ-C3-11 (SHOULD)** Crawl-delay from the selected group sets that identity's minimum interval (concurrency 1), clamped to [0.1 s, 86,400 s]. *Acceptance:* a `Crawl-delay: 10` fixture shows ≥ 10 s spacing for the crawler, while user named is unaffected.
12. **REQ-C3-12 (MUST)** Shared-hosting (≥ 20 domains per non-CDN address in 7 days) and operator groups are budgeted through the group-budget lease service (≤ 10 s leases). The check uses the pinned address at connect time. CDN anycast is exempt from address budgets. *Acceptance:* FD-4 and FD-12.
13. **REQ-C3-13 (MUST)** Renders are admitted per host by `render_view_rate` with ≤ 6 outstanding first-party requests per render. Every subresource is counted in host accounting. Third-party subresources draw on their host's leased subresource budget, and zonal cache hits are free. *Acceptance:* a fixture render with 40 first-party requests completes within the settle cap at default rates and appears in the attempt log.
14. **REQ-C3-14 (MUST)** Every observation from an admitted fetch records `robots_obs_id`, `policy_version` and `policy_epoch` (INV-C3-c). *Acceptance:* the audit query returns the governing robots bytes for a sampled observation.
15. **REQ-C3-15 (MUST)** HostPolicy is versioned by a monotone `policy_epoch` with `valid_until` 60 s. Gateways freeze on staleness and clamp to r₀ after 10 min. *Acceptance:* FD-7.
16. **REQ-C3-16 (MUST)** Four identities are defined as in D10, each with a distinct Signature-Agent URL and key directory. Directories are served with `max-age` 300 s and self-signed responses valid 24 h. Request signatures expire ≤ 300 s. *Acceptance:* a verifier test per identity; FD-8 shows rejection ≤ 10 min after key removal.
17. **REQ-C3-17 (MUST)** Each identity has a published page stating its token, user agent, purpose, robots chain, verification and the control matrix of D11. No identity claims AI-training use. *Acceptance:* a K3 review of the pages; a lint that the token appears in the UA.
18. **REQ-C3-18 (MUST)** `Content-Usage` (robots rule and HTTP header) and `Content-Signal` are parsed into a `UsagePreference` record on each observation, combined most-restrictive. *Acceptance:* fixtures with conflicting rules yield `n`; the header survives C4's allow-list.
19. **REQ-C3-19 (SHOULD)** The default usage mapping of D11 is applied at serving time as a versioned policy artefact. *Acceptance:* an `ai-use=n` fixture page appears in Search with highlights and is absent from Answer citations.
20. **REQ-C3-20 (MUST)** `do_not_fetch` (host or URL) blocks readiness for every identity, before any verdict. *Acceptance:* an owner-request fixture shows zero attempts after RM1.
21. **REQ-C3-21 (MUST)** Robots `Sitemap:` records are emitted as CT-077 hints, never as observations. *Acceptance:* a fixture robots with two sitemaps yields two candidates with `source = robots_sitemap`.
22. **REQ-C3-22 (MUST)** On cell failover, robots snapshots and HostPolicy are reloaded from durable copies. Robots re-fetches are capped at 2% of the cell's attempts. *Acceptance:* FD-10.
23. **REQ-C3-23 (MUST, v0)** v0 implements REQ-C3-01…08, 10, 14 and 16 with a fixed r₀ = 1/s and 1 outstanding, and no AIMD increase. *Acceptance:* the X4 v0 stage runs those tests.
24. **REQ-C3-24 (MUST)** K2 exports per host: `limit_reasons`, rate, health state, robots state, cuts per day and the `robots_suspect`/`robots_unreachable` shares among the top 10⁴ hosts. *Acceptance:* a dashboard exists; X1 cites the measured AIMD behaviour.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)
- RFC 9309 Robots Exclusion Protocol · standard · crawling · E4 · 2022-09 · 2026-11-30T01:46:17Z · https://www.rfc-editor.org/rfc/rfc9309.txt · read
- Google robots.txt specification · vendor docs · developers.google.com · E4 · undated · 2026-11-30T01:46Z · https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec · read
- Google HTTP status and network errors · vendor docs · developers.google.com · E4 · undated · 2026-11-30T01:46Z · https://developers.google.com/search/docs/crawling-indexing/http-network-errors · read
- Google reduce crawl rate · vendor docs · developers.google.com · E4 · undated · 2026-11-30T01:49Z · https://developers.google.com/crawling/docs/crawlers-fetchers/reduce-crawl-rate · read
- Exa Search Crawler (ExaSearchBot) · docs · crawler.exa.ai · E2 · 2026-11-13 · 2026-11-30T01:46:54Z · https://crawler.exa.ai/ · read
- ExaUser · docs · exauser.crawler.exa.ai · E2 · 2026-11-02 · 2026-11-30T01:46:54Z · https://exauser.crawler.exa.ai/ · read
- ExaSearchBot key directory · live artefact · crawler.exa.ai · E2 · live · 2026-11-30T01:47:05Z · https://crawler.exa.ai/.well-known/http-message-signatures-directory · read
- ExaUser key directory · live artefact · exauser.crawler.exa.ai · E2 · live · 2026-11-30T01:47:05Z · https://exauser.crawler.exa.ai/.well-known/http-message-signatures-directory · read
- Exa crawler robots.txt · live artefact · crawler.exa.ai · E2 · live · 2026-11-30T01:47:05Z · https://crawler.exa.ai/robots.txt · read ("not found")
- About Applebot · vendor docs · support.apple.com · E4 · 2026-09-04 · 2026-11-30T01:47Z · https://support.apple.com/en-us/119829 · read
- OpenAI crawlers overview · vendor docs · developers.openai.com · E4 · undated · 2026-11-30T01:47Z · https://developers.openai.com/api/docs/bots · read
- Google common crawlers (Google-Extended) · vendor docs · developers.google.com · E4 · undated · 2026-11-30T01:47Z · https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers · read
- IETF aipref WG documents · registry · datatracker.ietf.org · E4 · rolling · 2026-11-30T01:47Z · https://datatracker.ietf.org/wg/aipref/documents/ · read
- draft-ietf-aipref-vocab-08 · IETF draft · ietf.org · E4 · 2026-09-14 · 2026-11-30T01:47:38Z · https://www.ietf.org/archive/id/draft-ietf-aipref-vocab-08.txt · read
- draft-ietf-aipref-attach-05 · IETF draft · ietf.org · E4 · 2026-08-19 · 2026-11-30T01:47:38Z · https://www.ietf.org/archive/id/draft-ietf-aipref-attach-05.txt · read
- Bing Webmaster robots.txt help · vendor docs · bing.com · — · — · 2026-11-30T01:47Z · https://www.bing.com/webmasters/help/how-to-create-a-robots-txt-file-cb7c31ec · INACCESSIBLE (JavaScript shell; title only)
- Heritrix DispositionProcessor.java · OSS code · github.com/internetarchive · E4 · master · 2026-11-30T01:48:09Z · https://raw.githubusercontent.com/internetarchive/heritrix3/master/engine/src/main/java/org/archive/crawler/postprocessor/DispositionProcessor.java · read
- Common Crawl CCBot · vendor docs · commoncrawl.org · E4 · undated · 2026-11-30T01:48Z · https://commoncrawl.org/ccbot · read (no politeness content)
- Cloudflare managed robots.txt (Content Signals) · vendor docs · developers.cloudflare.com · E4 · 2026-11-02 · 2026-11-30T01:48Z · https://developers.cloudflare.com/bots/additional-configurations/managed-robots-txt/ · read
- Content Signals site · vendor site · contentsignals.org · — · — · 2026-11-30T01:48:46Z · https://contentsignals.org/ · INACCESSIBLE (shell, no body text)
- Directive (EU) 2019/790 (DSM) · law · eur-lex.europa.eu · — · 2019 · 2026-11-30T01:49:05Z, 01:49:15Z · https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32019L0790 · INACCESSIBLE (HTTP 202, empty body; PDF the same)
- IETF webbotauth WG documents · registry · datatracker.ietf.org · E4 · rolling · 2026-11-30T01:49:27Z · https://datatracker.ietf.org/wg/webbotauth/documents/ · read
- draft-ietf-webbotauth-httpsig-protocol-01 · IETF draft · ietf.org · E4 · 2026-10-29 · 2026-11-30T01:49:27Z · https://www.ietf.org/archive/id/draft-ietf-webbotauth-httpsig-protocol-01.txt · read
- RFC 6585 Additional HTTP Status Codes · standard · IETF · E4 · 2012-04 · 2026-11-30T01:49Z · https://www.rfc-editor.org/rfc/rfc6585.html · read
- RFC 9110 HTTP Semantics (Retry-After) · standard · IETF · E4 · 2022-06 · 2026-11-30T01:50:00Z · https://www.rfc-editor.org/rfc/rfc9110.txt · read
- RFC 5681 TCP Congestion Control · standard · IETF · E4 · 2009-09 · 2026-11-30T01:50:00Z · https://www.rfc-editor.org/rfc/rfc5681.txt · read
- google/robotstxt README and robots.h · OSS code · github.com/google · E4 · master · 2026-11-30T01:50:09Z · https://raw.githubusercontent.com/google/robotstxt/master/README.md; …/robots.h · read

### Claims (load-bearing)
- cl-c3-1 · Exa documents four tokens (ExaSearchBot, ExaSearchBot-Images, ExaUser, ExaUser-Images) and the crawler precedence own → major engines → `*` · E2 · acquisition · 2026-11-13/11-02 · VERIFIED · crawler.exa.ai, exauser.crawler.exa.ai (refines CL-066…073, CL-337, CL-358)
- cl-c3-2 · Exa's key directories carry one Ed25519 key each, `Cache-Control: max-age=300`, and self-signed responses with a 300 s lifetime · E2 · acquisition · 2026-11-30 · VERIFIED · directory URLs
- cl-c3-3 · RFC 9309: 4xx = allow, unreachable = complete disallow, ≤ 24 h cache, no crawl-delay, no 429 exception; with no matching group, crawlers MUST obey `*` · E4 · crawling · 2022 · VERIFIED · RFC 9309 (extends CL-B3-11)
- cl-c3-4 · Google: 4xx except 429 = no robots; 5xx → 12 h stop, last good 30 days; crawl-delay unsupported; errors slow crawling hostname-wide · E4 · crawling · 2026 · VERIFIED · Google robots spec, HTTP errors, reduce-crawl-rate
- cl-c3-5 · Applebot follows Googlebot's group when not named, ignores crawl-delay and adapts automatically · E4 · crawling · 2026-09-04 · VERIFIED · Apple
- cl-c3-6 · IETF aipref: `train-ai`, `ai-use`, `search` categories; search excludes summaries; preferences attach via a robots `Content-Usage` rule or HTTP header; acquisition and usage are separate; the most restrictive combination applies · E4 · policy · 2026-08/09 · VERIFIED (draft) · aipref vocab-08, attach-05
- cl-c3-7 · A large CDN's managed robots.txt defaults to disallowing eight AI crawlers and frames Content-Signal restrictions as DSM Art. 4 reservations · E4 · policy · 2026-11-02 · VERIFIED (CDN text; directive INACCESSIBLE) · Cloudflare docs
- cl-c3-8 · Web Bot Auth: the Signature-Agent URL is the identifier origins act on; key removal is bounded by verifier caches; there is no revocation · E4 · identity · 2026-10-29 · VERIFIED · webbotauth-httpsig-protocol-01
- cl-c3-9 · Heritrix politeness: 5 × fetch duration clamped to [3 s, 30 s]; crawl-delay honoured up to 300 s · E4 · crawling · master · VERIFIED · Heritrix source
- cl-c3-10 · Google's OSS robots matcher treats a multi-agent query as "allowed if any agent is allowed" · E4 · crawling · master · VERIFIED · google/robotstxt robots.h
- cl-c3-11 · Robots fetches ≈ 0.5% of fetch attempts at the design point (≤ 3.1% bound) · E5 · C3 · 2026-11-30 · PROPOSED · this note N1–N3

### Glossary
- **Authority (robots):** `(scheme, host, port)`, the unit a robots.txt governs.
- **Robots chain:** the ordered list of product tokens an identity evaluates. The first token named in the file decides.
- **Verdict mode:** `background`, `subresource`, `named`, `subpage` or `admission`, the context that selects a chain.
- **HostPolicy:** C3's versioned per-host record of robots state, capacity, health and groups.
- **User reserve token:** bucket capacity that background work may not consume, so a user fetch is admitted at once.
- **Demand-bound:** a host whose scheduled demand exceeds its current crawler rate, the only condition under which AIMD increases.
- **Gateway reflex:** the immediate pause and halving the gateway applies on 429/503 before C3 reconciles.
- **Group budget:** a leased budget shared by hosts on one shared-hosting address or one platform operator.
- **Render view:** one render's admission against a host, carrying a bounded number of first-party subresource requests.
- **Usage preference:** a machine-readable statement about use (`train-ai`, `ai-use`, `search`), distinct from access (Allow/Disallow).
- **Aliases:** "crawl capacity limit" (Google) ≈ `cap_rate`; "product token" = robots user-agent token.

### Contracts
- CT-C3-01 `HostPolicy` · C3 → C2, C4, C5, C6, K2 · versioned per host (`policy_epoch`), capacity, robots state, health, groups. Supersedes the assumed shapes in 16_C2, 18_C4 §3, 19_C5 §3 and 20_C6 §3.
- CT-C3-02 `RobotsVerdict` · C3 → C4 controller, C6 admission, C5, C1 · `Verdict(identity, mode, url)` with provenance.
- CT-C3-03 Group budget lease · C3 service → gateways · kinds ip/operator/subresource_host/user_region; ≤ 10 s.
- CT-C3-04 Host readiness · C3 → C1 workbench, C4 controller.
- CT-C3-05 Policy artefacts · C3/K3/K2 → all cells.
- CT-C3-06 `UsagePreference` (on CT-074 metadata) · C3 → D3, K3, H5/I1, B3.
- CT-C3-07 Identity policy (semantic half of CT-094) · C3 → C4, public pages, K3.
- CT-C3-08 Robots sitemap hints · C3 → C1 (CT-077).
- **Changed:** CT-093 gains a gateway reflex (Δ3); CT-094 gains `directory_cache_max_age_s` and `directory_sig_ttl_s` and four identities (Δ4); CT-092/C4 §4 header allow-list adds `Content-Usage` (Δ5); CT-098 gains `render_view_token` (Δ6); CT-092 adds `robots_unreachable_hold`, `host_backoff` and `group_budget_wait`.

### Invariants
- INV-C3-a (new) · politeness bound per host and group across identities and classes; degraded overshoot stated.
- INV-C3-b (new) · fail-closed robots for automation; UNKNOWN never admits a background, subresource or subpage fetch.
- INV-C3-c (new) · verdict provenance on every observation from an admitted fetch (refines INV-5).
- INV-C3-d (new) · signals and stale policy only lower rates; only the C3 controller raises.
- INV-1, INV-4, INV-6, INV-7, INV-8, INV-10, INV-12, INV-26, INV-29, INV-31, INV-32, INV-37: confirmed for C3 (§9). INV-4 gains the suppression basis `usage_pref`.

### Conflicts
- CF-C3-1 (Δ1) · 16_C2's `max_rate`/`epoch` vs `crawler_rate_max`/`policy_epoch` · resolved here; owner C2/X2.
- CF-C3-2 (Δ2) · 18_C4 §3 inline `ip_rate?/ip_concurrency?` and D1's IP-budget service vs C3's group-budget leases (with operator groups) · resolved here; owner C4/X2.
- CF-C3-3 (Δ3) · 18_C4 CT-C4-04 "Advisory: C3 decides" vs the immediate gateway reflex · resolved here; owner C4.
- CF-C3-4 (Δ4) · 18_C4 D4 "ends verification at the edge immediately" and F1 "three identities" vs F9's cache-bounded removal and Exa's four tokens · resolved here; owner C4/K3.
- CF-C3-5 (Δ5) · 18_C4 §4 header allow-list lacks `Content-Usage` · owner C4.
- CF-C3-6 (Δ6) · 19_C5 D5 first-party subresources on the page host counters vs the render-view budget · resolved here; owner C5/X2.
- CF-C3-7 (Δ7) · 18_C4 F7 "4xx = allow" vs the 429 and suspect-body rules · resolved here; owner C3.
- CF-C3-8 (Δ8) · 20_C6 N10 / D8 at a fixed 1/s vs a variable `user_rate_max` and `*` crawl-delay for subpages · resolved here; owner C6.
- CF-C3-9 · Exa's precedence (F1) vs RFC 9309's MUST-obey-`*` (F3) · Exa's chain adopted; operator question (OQ 1).
- Y3-X6 · closed from C3's side by §12; X2 ratifies.

### Open questions
- oq-c3-1 robots precedence: Exa chain vs RFC-strict; the engine-token list · operator (q-candidate).
- oq-c3-2 usage-preference mapping per surface, incl. Contents · K3, operator (q-candidate).
- oq-c3-3 crawl-delay honoured up to one day · operator (q-candidate).
- oq-c3-4 AIMD constants and class ceilings · K2, X1.
- oq-c3-5 owners of `major_engine_tokens`, `cdn_networks` and `platform_operators` · K3, K2.
- oq-c3-6 owner-verified rate controls (extension C1) · B1, K3.
- oq-c3-7 image identities' chains · when images enter scope.
- oq-c3-8 tenant-private authenticated identities (Q-33, C3 tier) · with 18_C4 OQ 8.
- OQ-082 and OQ-079 · answered by §12 and D8; X2 to close.

### Risks
- rk-c3-1 · A matcher implemented as a multi-agent union silently over-permits · conformance tests and K2 differential replay (D3).
- rk-c3-2 · Usage-preference drafts change semantics after adoption · versioned mapping applied at serving time (D11).
- rk-c3-3 · Class ceilings too low for platform hosts delay T0 refresh · K2 `limit_reasons` monitoring; allow-list path (D5).
- rk-c3-4 · A CDN's default AI-crawler block list grows to include search-purpose agents · honest purpose statements, signed identity, K3 outreach (D10; F8).
- rk-c3-5 · Shared-hosting misclassification during the first days of a domain · signal-triggered group formation (D8).

### Design inputs (dispositions)
- A6-020 / DI-045 · confirmed (readiness feeds the host-then-page workbench; CT-C3-04).
- A6-021 / DI-046 · realised by D5 (token bucket + concurrency stated explicitly; user reserve; never above the host limit).
- A6-022 / DI-047 · extended by D12 (policy staleness freezes, then clamps).
- A6-023 / DI-048 · realised by D9 (render-view vs subresource budgets; redirect hops re-verdicted per hop).

### Proposed worksheet rows (`assumptions.csv`, for B2/X1)
- `robots_authorities_per_day` 5e7 (hypothetical) → derived `robots_fetch_per_s` (≈ 579).
- `robots_transfer_bytes` 2,000 (hypothetical); `robots_compiled_bytes` 1,000 (hypothetical) → derived `robots_cache_bytes_per_node`.
- `host_policy_bytes` 256 (E5).
- `host_rate_ceiling_default` 4, `host_rate_ceiling_large` 20, `host_rate_ceiling_platform` 200 (PROPOSED).
- `aimd_increase_per_min` 0.1; `aimd_decrease_factor` 0.5; `latency_decrease_factor` 0.75 (PROPOSED).
- `render_view_rate_default` 0.2; `render_first_party_concurrency` 6 (PROPOSED); `render_first_party_requests` 24 (hypothetical).
- `shared_hosting_domain_threshold` 20; `group_rate_shared_hosting` 10; `group_rate_operator` 200 (PROPOSED).
- `directory_cache_max_age_s` 300 (E2); `directory_sig_ttl_s` 86,400 (PROPOSED).
