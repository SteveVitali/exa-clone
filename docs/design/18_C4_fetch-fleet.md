# 18_C4 — Fetch fleet: cells, fenced egress, protocol policy, destination safety and non-HTML types

**Stream:** C (Acquisition)
**Ledger rows covered:** C4
**Researched:** 2026-11-29
**Author:** W2 row worker (fresh context) / Claude Opus 5.5 (`claude-opus-5-5`)
**Depends on notes:** 15_C1 (`dep:`; vbuckets, `GetReady` CT-C1-03, normaliser CT-C1-05, outcome apply in `g` order), 17_C3 (`dep:`; **absent at writing**, so its interface is assumed and flagged in Open questions), 13_B2 + `docs/design/capacity/` (numbers), 14_B3 (D1 identities, D2 clocks, D7 P-OBS, D12 fencing, INV-1…18), 11_B1 (§4.2 Contents URL safety rules, D10 live fetch), Y2 (HLD v1, the frozen frame), 24_E1 (pack writer and group commit that C4 hands bodies to), 21_D1 (body caps it expects from C4), 01_A7, 04_A4 (F16, F18), 08_A6 (A6-013…A6-031).
**Confidence overall:** high for the mechanisms (four IETF RFCs plus the RFC 9309 robots standard, the OWASP SSRF sheet, the IANA registries, two open-source crawler configurations, a crawler paper and a comparable engine's crawler docs agree); medium for the numbers (B2's design point plus new E4 anchors from Common Crawl's November 2026 crawler logs; per-attempt CPU and latency are still E5 and must be measured); Exa's fetch-fleet internals are **unknown** (04_A4 F16).

---

## Verdict

1. **The fetch fleet is a set of crawl cells, each owning whole vbuckets.** A cell holds C1's workbench for its vbuckets, C3's readiness state, a fetch controller and an **egress gateway**. The gateway is a separate process and the only thing with a route to the internet. C1's vbucket function (registrable domain → 4,096 buckets) is also the fetch-ownership unit, so per-host politeness is enforced in one place without cross-node coordination (D1). Home-region live fetches (C6) are routed to the cell that owns the URL's vbucket. That puts background and user fetches through one per-host counter, which is HD-11's "shared admission accounting" realised by routing rather than by a distributed counter (D1).
2. **Ownership is a node session lease plus a per-vbucket assignment epoch, and the fence sits at egress.** A gateway admits a request only with a single-use permit whose epoch equals the current assignment epoch, and only while its view of the assignment table is fresh. A new owner waits out a **handover quiet period** (view validity + the maximum fetch duration, ≈ 33 s) before it sends to a moved host. So a split brain never doubles an origin's concurrency, under stated clock and pause bounds. Beyond those bounds the overshoot is capped by the outstanding permits (D2; A6-022; REQ-A6-04).
3. **The acquisition generation is `g = (assignment epoch, sequence)`.** It is reserved before dispatch with no durable write per attempt. It is monotone per vbucket and so per representation, because epochs are durable and unique per owner and the sequence is monotone within one epoch (D3; B3 D1; A6-015).
4. **Every egress passes one destination guard, for both identities, at every hop.** The URL is parsed with the pinned parser (CT-C1-05), schemes and ports are allow-listed, every A/AAAA answer is resolved by our own resolver, IPv4-mapped, NAT64 and 6to4 forms are unmapped, the address is checked against the IANA special-purpose registries, and the socket is **pinned** to the validated address with the original name in Host/SNI. Then a network layer that cannot route to private space backs the check up (D5). The background crawler needs this as much as user fetch does: a public page can link to `http://169.254.169.254/` or to a public name that resolves to `10.0.0.5`.
5. **A managed NAT is the wrong egress at this scale.** At $0.045 per GB processed, 703 TB/day of inbound fetch bytes would cost ≈ $0.96M/month, about 14× the fetch fleet's own compute. Gateways therefore egress from their own public addresses, drawn from per-identity, published ranges. Addresses are never rotated to evade a block (D11).
6. **DNS is a tier, not a library call.** The worst case is ≈ 2.9×10⁵ queries/s at peak (A + AAAA per attempt). That is about 280× a cloud resolver's documented 1,024 packets/s link-local limit, which "cannot be increased". Mercator measured DNS at 70% of each thread's elapsed time before it replaced the system resolver. So the fleet runs its own caching recursive resolvers, with negative caching and bounded serve-stale (D7).
7. **Protocol policy follows the measured web.** In Common Crawl's November 2026 crawl, 80% of fetches with a recorded protocol used HTTP/2, 85% used TLS 1.3 and 33% went over IPv6. We negotiate h2 or HTTP/1.1 by ALPN, verify certificates, resume TLS sessions (tickets last ≤ 7 days, which covers T0 and T1 revisits), use Happy Eyeballs, and ship **no HTTP/3 and no 0-RTT at C0** (D6). Concurrency is counted per logical request, never per connection.
8. **Bytes are capped by type, after decoding.** HTML, text, XML and feeds are capped at 16 MiB, office files at 32 MiB and PDFs at 64 MiB, all measured on decoded bytes, plus a decompression-ratio guard. A truncated body is kept and flagged. Unsupported types are aborted after sniffing their first bytes. Conditional GET (`If-None-Match` beats `If-Modified-Since`) turns an unchanged refresh into a validation observation with no body (D8, D12).
9. **Every checkout ends in exactly one outcome observation; retries are attempts, not observations.** Background redirects are recorded and re-enqueued under the target's own policy, except same-host hops, which are followed inline up to 5. User fetch follows up to 5 hops inline with the guard re-run at each (D9, D10).
10. **Numbers:** 1.1×10⁵ attempts/s mean and 1.44×10⁵ peak; 1.46×10⁵ concurrent connections at peak; 65 Gbit/s mean and 85 peak inbound; **15 provisioned nodes** against B2's 11-node floor (N+1 per zone across 3 zones), ≈ 9,600 attempts/s and 5.6 Gbit/s per node at peak. Common Crawl's own logs give 1.30 network attempts per success, against B2's assumed 1.25 (§1).

---

## 0. Requirements

**Functional.** C4 must:
- (R1) take ready work from C1's `GetReady` (CT-C1-03) for the vbuckets it owns, under C3's eligibility, and fetch it;
- (R2) reserve the acquisition generation `g` before dispatch (B3 D1, A6-015) and stamp `t_fetch` from a fenced clock (B3 D2 W3);
- (R3) enforce origin budgets at the network edge, per logical HTTP request, including retries, redirect hops, robots, sitemap and feed fetches, and renderer subresources (A6-021…A6-023);
- (R4) present the right identity for each actor (background crawler or user-triggered fetch), with verifiable signatures (HD-11; 04_A4 F16);
- (R5) refuse destinations that are not public internet, for user-supplied and discovered URLs alike, re-checked at every hop (REQ-B1-40; B1 §4.2);
- (R6) fetch HTML, XHTML, text, XML, feeds, sitemaps, robots files, PDFs and office documents within type-specific limits, and hand decoded bodies plus headers to E1 (24_E1 D2);
- (R7) use conditional requests and compression to save origin and our bytes;
- (R8) commit each outcome through P-OBS and only then acknowledge the checkout (B3 D7);
- (R9) give C6 a fetch primitive with a deadline, and C5 an interception primitive, through the same gateway.

**Non-functional.**
- Sustain the B2 design point at peak: 1.44×10⁵ attempts/s (`attempts_per_s_peak`).
- No split brain may raise an origin's concurrency past its limit (politeness beats availability; A6-022).
- Every effect is idempotent under at-least-once delivery (INV-16).
- Cell loss costs no state and at most one handover quiet period of throughput for the moved vbuckets.
- The gateway is the identity boundary: a worker cannot choose its own user agent or key.

**Boundaries.**
- **C1** decides *what* is fetchable and hands it out.
- **C2** decides *when* and *how important*.
- **C3** decides *whether and how fast*: robots verdicts, host and IP rates and concurrency, and backoff. C4 enforces those numbers at egress and feeds signals back.
- **C4** decides *who fetches, through which path and how*.
- **C5** renders, and its every request goes through C4's gateway.
- **C6** owns the live-fetch request semantics (deadline, coalescing, write-back) and calls C4's gateway.
- **D1** extracts content and never fetches.
- **E1** stores the payload and commits observations.
- **K3** owns legal posture and the removal basis.

---

## 1. Numbers (worksheet rows cited by id; new inputs labelled)

**From the B2 worksheet (`docs/design/capacity/`, design point):**

| Quantity | Value | Worksheet id | Kind |
|---|---|---|---|
| Successful fetches | 7.64×10⁹/day = 88,459/s | `success_per_day`, `success_per_s` | E5 |
| Fetch attempts (errors, retries, redirect hops included) | 9.55×10⁹/day = 110,574/s; peak 143,746/s | `attempts_per_day`, `attempts_per_s`, `attempts_per_s_peak` | E5 |
| Attempts per success | 1.25 | `attempts_per_success` | E5 (S-B2-21 INACCESSIBLE) |
| Concurrent connections at peak | 146,471 | `fetch_concurrency_peak` | E5 (Little's law at `fetch_latency_s` = 1.0 s) |
| Fetch nodes (floor) | 11 | `fetch_nodes` | E5 (CPU-bound: 8 ms/attempt, 192 vCPU) |
| Inbound bandwidth | 65.1 Gbit/s mean, 84.6 peak; 703.1 TB/day | `fetch_gbps`, `fetch_gbps_peak`, `fetch_bytes_per_day` | E5 on E4 |
| Mean HTML transfer | 44,000 B | `html_transfer_bytes` | E4 (S-B2-01) |
| Active hosts (lower bound) | ≥ 110,574 at 1 fetch/s/host | `active_hosts_min` | E5 |
| Live fetches (user identity) | 1,090/s mean; 5,450 concurrent at peak | `live_fetch_per_s`, `live_fetch_concurrency_peak` | E5 |
| Renders | 9.17×10⁸/day = 10,615/s | `rendered_per_day` | E5 |

**New in this note (E5 unless stated; proposed worksheet rows in Register deltas):**

| # | Quantity | Arithmetic | Value | Kind · source | Decision it drives |
|---|---|---|---|---|---|
| N1 | Network attempts per success, Common Crawl CC-MAIN-2026-47 | (fetch total − skipped) ÷ (success + not-modified) = (3.475×10⁹ − 5.67×10⁸) ÷ (2.222×10⁹ + 1.44×10⁷) | **1.30** | E4 measurement of a different crawler (F9) | B2's 1.25 is plausible; sensitivity +4% on attempts |
| N2 | Same ratio, Mercator (December 2000) | 847M HTTP requests ÷ 725M 200s; 891M processed ÷ 725M | 1.17; 1.23 | E4, 2001 (F8) | two crawlers 25 years apart bracket 1.25 |
| N3 | CC outcome mix | success 63.9%, redirect 8.2%, denied (403 or robots) 5.7%, failed 5.4%, skipped 16.3%, 304 0.41% of fetch total | — | E4 (F9) | outcome taxonomy (D10); 304s are rare in a sampled crawl, so the conditional-GET gain must be measured on our refresh mix |
| N4 | Protocol mix, CC-MAIN-2026-47 | of fetches with a recorded protocol | h2 79.9%, HTTP/1.1 20.0%; TLS 1.3 84.6%, TLS 1.2 8.0%, no TLS 7.4%; IPv6 33.3% | E4 (F9) | h2 + HTTP/1.1 by ALPN; IPv6 first-class (D6) |
| N5 | Managed-NAT processing cost | 703.1×10³ GB/day × $0.045/GB × 30.44 | **≈ $0.96M/month** | E5 on E4 price (F12) | no managed NAT on the crawl path (D11) |
| N6 | Fetch fleet compute for comparison | 11 × $8.568/h × 730 h; 15 × … | $68.8k; $93.8k /month | E5 on `cpu_node_usd_h` | NAT would be ≈ 14× the fleet |
| N7 | Public IPv4 addresses | 15 nodes × 16 addresses × $0.005/h × 730 | ≈ $0.9k/month | E5 on E4 price (F12) | address supply is not a cost constraint |
| N8 | Provisioned fetch nodes | ⌈11 ÷ 3⌉ + 1 per zone × 3 zones | **15** | E5 (failure-domain rule; B2 gives the floor) | 9,583 attempts/s, 9,765 connections, 5.6 Gbit/s per node at peak |
| N9 | vbuckets per node | 4,096 ÷ 15 | ≈ 273 | E5 | losing one node moves 1/15 of crawl through one quiet period |
| N10 | DNS queries, worst case | 143,746 × 2 (A + AAAA), no cache hits | **2.9×10⁵/s** | E5 | own resolver tier (D7) |
| N11 | DNS queries at a 90% host-cache hit rate | N10 × 0.1 | 2.9×10⁴/s | hypothetical hit rate | resolver sizing to measure (REQ-C4-15) |
| N12 | Cloud resolver limit | 1,024 packets/s for link-local services; "cannot be increased" | 11 nodes ≈ 1.1×10⁴ pps | E4 (F11) | N10 is ≈ 26× the whole 11-node fleet's allowance |
| N13 | Ephemeral ports per (source IP, destination IP, port) | 60,999 − 32,768 + 1 = 28,232; TIME_WAIT 60 s | ≤ 470 new connections/s per source IP to one destination IP | E4 (F13) | source-address pools per node; reuse; per-destination alarms |
| N14 | TIME_WAIT sockets per node | 9,583/s × 0.7 new-connection share (hypothetical) × 60 s | ≈ 4.0×10⁵ | E5 | kernel memory is fine; the constraint is per destination (N13) |
| N15 | CDN concentration | Cloudflare fronts 30.5% of websites | websites in the W3Techs sample, not fetches | E4 (F13) | a few anycast addresses can receive a large share of attempts; per-destination monitoring |
| N16 | Handover quiet period | view validity 3 s + max background fetch 30 s | ≈ 33 s | E5 (PROPOSED values) | zero-overshoot handover (D2) |
| N17 | Moved capacity per node loss | 9,583 attempts/s × 33 s | ≈ 3.2×10⁵ attempts deferred | E5 | < 0.004% of a day's attempts |
| N18 | Outcome observations without payload | attempts − successes ≤ 1.91×10⁹/day | ≤ +24% rows over `obs_rows_per_day`, ≈ 200 B each → ≤ 0.4 TB/day | E5 | outcome rows are small; B2 row count delta |
| N19 | PDF bytes, sensitivity | 884 PDFs/s (21_D1 E-4) × 1 MB mean (hypothetical) × 8 | ≈ 7 Gbit/s | hypothetical mean | +11% on `fetch_gbps` if the mean is 1 MB; measure (OQ) |
| N20 | Request signing | 1.44×10⁵/s × ≈ 20 µs per Ed25519 signature (hypothetical) | ≈ 3 cores fleet-wide | hypothetical | sign every request at the gateway (D4) |

**Sensitivity.**
- `attempts_per_success` moves attempts linearly. At CC's 1.30, peak attempts become 1.49×10⁵/s, still inside 15 nodes.
- `fetch_latency_s` (1.0 s, E5) sets the connection count by Little's law. At 2 s, concurrent connections double to ≈ 2.9×10⁵. The fleet then becomes connection-bound at 20,000 connections/node (15 nodes), not CPU-bound. This is the first number K2 must measure.
- `fetch_cpu_ms` (8 ms) is E5. It covers TLS, HTTP parsing, decoding, hashing and signing. If it is 2× high, the floor halves, but the 15-node failure-domain floor does not move.

---

## 2. Findings

### F1 — Exa documents three fetch identities, each signing every request with RFC 9421 Web Bot Auth; verification is independent of IP

**Claim:**
- ExaSearchBot (background) sends `Mozilla/5.0 (compatible; ExaSearchBot/1.0; +https://crawler.exa.ai/)`. "Every ExaSearchBot request is cryptographically signed using HTTP Message Signatures (RFC 9421), following the Web Bot Auth scheme", with `Signature`, `Signature-Input` and `Signature-Agent`. The Ed25519 keys are at `/.well-known/http-message-signatures-directory`. "Because verification is cryptographic, it holds regardless of the request's IP address."
- The crawler "respects the Robots Exclusion Protocol" (own group, then major-engine rules, then `*`), is "rate-limited per site", "does not attempt to bypass logins, paywalls, or CAPTCHAs, and submits no forms".
- ExaUser fetches "a page live when a user, or an application built on the Exa API, asks for its current content". It is signed the same way, with its own key directory. "Because fetches are initiated by a user, robots.txt rules may not apply." It does "no scheduled or background crawling".

**Status:** VERIFIED (re-fetch of 04_A4 F16's sources)
**Evidence class:** E2
**Evidence:** `https://crawler.exa.ai/` ("Last Updated: November 13, 2026"); `https://exauser.crawler.exa.ai/` ("Last Updated: November 2, 2026").
**Retrieved:** 2026-11-29T23:28:48Z
**Implication for the spec:**
- The identity is a property of the **egress path**, not of the worker: user agent, signing key set and key directory per identity (D4).
- IP ranges are not part of Exa's documented verification. Publishing ours is an additive choice (D11).
- No forms, no logins and no CAPTCHA solving is a behavioural contract the gateway enforces: GET and HEAD only, and no credentials.

**Outline delta:** CONFIRMS HD-11 and 04_A4 F16; EXTENDS them with "the identity is bound at the gateway".

### F2 — The Web Bot Auth protocol: required covered components, ≤ 24 h expiry, and a signature over `@authority` alone is replayable against that origin

**Claim:**
- The WG draft `draft-ietf-webbotauth-httpsig-protocol-01` (published 2026-10-29, Standards Track, expires 2027-05-02) requires agents to cover "at least one of" `@authority` or `@target-uri`, plus `created`, `expires`, a `keyid` that is a JWK SHA-256 thumbprint, and `tag` = `web-bot-auth`. It recommends "that expires be no more than 24 hours after created".
- A signature covering `@authority` alone verifies against any method, path or body sent to that authority until it expires, so anyone who observes one request "can reuse it against the same origin until then". Agents "that want to narrow the scope of their signature SHOULD also cover" `@method`, `@path` or `@target-uri`.
- The individual draft it replaced (`draft-meunier-web-bot-auth-architecture-05`, 2026-03-02) is expired.
- RFC 9421 (February 2024) defines the signature format and includes Ed25519 test keys.

**Status:** VERIFIED
**Evidence class:** E4 (IETF drafts and RFC)
**Evidence:** `https://datatracker.ietf.org/doc/html/draft-ietf-webbotauth-httpsig-protocol-01`; `https://datatracker.ietf.org/wg/webbotauth/documents/`; `https://datatracker.ietf.org/doc/html/draft-meunier-web-bot-auth-architecture`; `https://www.rfc-editor.org/rfc/rfc9421.txt`.
**Retrieved:** 2026-11-29T23:31:29Z (WG documents and -01); 2026-11-29T23:28:48Z (architecture -05; RFC 9421)
**Implication for the spec:**
- Sign every request.
- Cover `@authority`, `@target-uri` and `signature-agent`, with `expires` ≤ 300 s, so that a signature leaked from one request cannot be replayed on another path (D4).
- The protocol is a draft, so the signature profile is versioned and lives in the identity registry (CT-C4-05).

**Outline delta:** EXTENDS 04_A4 F16 (from "signs" to a stated signature profile).

### F3 — RFC 9110: conditional GET semantics; If-None-Match dominates If-Modified-Since; GET is idempotent

**Claim:**
- `If-None-Match` is "primarily used in conditional GET requests to enable efficient updates of cached information with a minimum amount of transaction overhead". A recipient "MUST use the weak comparison function".
- "A recipient MUST ignore If-Modified-Since if the request contains an If-None-Match header field", and must interpret its timestamp "in terms of the origin server's clock".
- A 304 "indicates that a conditional GET … would have resulted in a 200 (OK) response if it were not for the fact that the condition evaluated to false". The server must still send `ETag`, `Date`, `Vary`, `Cache-Control` and `Expires` as it would on a 200.
- GET is safe and therefore idempotent: "the intended effect on the server of multiple identical requests … is the same as the effect for a single such request". `Retry-After` on 503 "indicates how long the service is expected to be unavailable".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.rfc-editor.org/rfc/rfc9110.txt` §9.2.2, §10.2.3, §13.1.2, §13.1.3, §15.4.5.
**Retrieved:** 2026-11-29T23:28:48Z
**Implication for the spec:**
- Send both validators, with the stored ETag treated as opaque (A6-015).
- A 304 becomes a validation observation that references the prior body digest (A6-025; INV-B2-b).
- `Last-Modified` is the origin's clock, so it never orders observations (B3 D2 W1).
- Idempotency of GET makes retries *safe for the origin's state*, not free: every retry is charged to the host budget (A6-017).

**Outline delta:** CONFIRMS A6-025; EXTENDS B3 D2 (origin dates are hints, never orderings).

### F4 — HTTP/2 connection rules: one connection per host and port, cross-origin reuse needs a valid certificate, `421` refuses it, and ≥ 100 streams are recommended

**Claim:**
- "Clients SHOULD NOT open more than one HTTP/2 connection to a given host and port pair."
- Connections "MAY be reused for requests with multiple different URI authority components" when the server is authoritative. For `https` this needs "a certificate that is valid for the host in the URI". A server can refuse reuse with "a 421 (Misdirected Request)".
- `SETTINGS_MAX_CONCURRENT_STREAMS` should be "no smaller than 100".
- HTTP/2 over TLS "MUST use TLS version 1.2 … or higher" and send SNI.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.rfc-editor.org/rfc/rfc9113.txt` §6.5.2, §9.1, §9.1.1, §9.2.
**Retrieved:** 2026-11-29T23:28:48Z
**Implication for the spec:**
- A crawler's per-host concurrency (1–2 outstanding requests) is far below the stream limit. So h2's gain for us is fewer handshakes and compressed headers, not parallelism.
- The politeness unit must be the **logical request**. A single h2 connection can carry 100 concurrent requests (A6-022).
- Coalescing across origins is allowed only within one certificate's names and one validated address, and each coalesced request is charged to its own host (D6).

**Outline delta:** CONFIRMS A6-022 (per-request enforcement).

### F5 — HTTP/3 is discovered by Alt-Svc and carries a 0-RTT replay exposure

**Claim:**
- An origin "can advertise the availability of an equivalent HTTP/3 endpoint via the Alt-Svc HTTP response header field", for example `Alt-Svc: h3=":50781"`. A client "MAY attempt to establish a QUIC connection to the indicated host and port".
- "The use of 0-RTT with HTTP/3 creates an exposure to replay attack."

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.rfc-editor.org/rfc/rfc9114.txt` §3.1.1, §10.9.
**Retrieved:** 2026-11-29T23:28:48Z
**Implication for the spec:**
- No HTTP/3 and no 0-RTT at C0.
- An Alt-Svc value is attacker-supplied input that names a host and port. If HTTP/3 is ever enabled, its target must pass the destination guard exactly like a redirect (D5, D6).

**Outline delta:** EXTENDS REQ-B1-40 (Alt-Svc and DNS HTTPS-record hints are hops).

### F6 — Happy Eyeballs v2, TLS 1.3 tickets, and DNS serve-stale give concrete timers

**Claim:**
- RFC 8305 recommends a "Resolution Delay" of 50 ms for the AAAA answer and a "Connection Attempt Delay" of 250 ms between address attempts.
- RFC 8446: servers "MUST NOT use any value greater than 604800 seconds (7 days)" for `ticket_lifetime`, and "Clients MUST NOT cache tickets for longer than 7 days".
- RFC 8767 (serve-stale): stale answers carry a TTL "with a RECOMMENDED value of 30 seconds", a client response timer of "1.8 seconds as being just under a common timeout value of 2 seconds", and a maximum stale timer the RFC suggests "is between 1 and 3 days".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.rfc-editor.org/rfc/rfc8305.txt` §3, §5; `https://www.rfc-editor.org/rfc/rfc8446.txt` §4.6.1; `https://www.rfc-editor.org/rfc/rfc8767.txt` §4, §5.
**Retrieved:** 2026-11-29T23:28:48Z (8305); 2026-11-29T23:32:44Z (8446, 8767)
**Implication for the spec:**
- Gateway timers come from these RFCs (D6, D7).
- A ticket cache keyed by host makes revisits within 7 days resumptions. T0 is daily and T1 weekly (`13_B2` D2), so the head of the corpus is mostly resumed.

**Outline delta:** new E4 anchors for C4 timers.

### F7 — RFC 9309 bounds the robots fetch: ≥ 5 redirects, 4xx = allow, 5xx/unreachable = disallow, ≤ 24 h cache, ≥ 500 KiB parse limit

**Claim:**
- Crawlers "SHOULD follow at least five consecutive redirects, even across authorities", and the rules apply "in the context of the initial authority".
- On a 4xx "the crawler MAY access any resources". If unreachable (5xx or network) the crawler "MUST assume complete disallow", and after "a reasonably long period … (for example, 30 days)" may treat it as unavailable.
- Crawlers "SHOULD NOT use the cached version for more than 24 hours, unless the robots.txt file is unreachable". The parsing limit "MUST be at least 500 kibibytes".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.rfc-editor.org/rfc/rfc9309.txt` §2.3.1.2–§2.5.
**Retrieved:** 2026-11-29T23:28:48Z
**Implication for the spec:**
- The robots fetch is a C4 fetch class with its own cap (512 KiB) and redirect rule (5 hops, cross-authority allowed).
- Its outcome classes map to C3's states. A **network** error must be distinguishable from a 4xx in the outcome record, because they mean the opposite (D10).
- C3 owns the semantics. This finding fixes only what C4 must report.

**Outline delta:** CONFIRMS Y2 §7 ("robots ≤ 24 h"); EXTENDS the C3 interface (assumed).

### F8 — Mercator: DNS was 70% of elapsed thread time until a custom parallel resolver cut it to 14%; outcome mix of 847M requests

**Claim:**
- "DNS name resolution is a well-documented bottleneck of most web crawlers." Caching was "only partially effective", because the system resolver interfaces were synchronized. Before the change, DNS lookups took 70% of each thread's elapsed time; the custom resolver cut that to 14%.
- In a December 2000 crawl, 35 million of 891 million processed URLs were excluded by robots.txt and 9 million referred to a nonexistent web server; the crawler made 847 million HTTP requests, of which 725 million returned 200. Outcomes: 200 81.36%, 404 5.94%, 302 3.04%, robots-excluded 3.92%, TCP error 3.12%, DNS error 1.02%.
- Content types: text/html 65.34%, application/pdf 1.04%.
- Distributed Mercator partitions state "fully" by host, "the DNS cache" included.

**Status:** VERIFIED
**Evidence class:** E4 (technical report, 2001-09-26)
**Evidence:** Najork & Heydon, SRC RR-173, `https://www.cs.cornell.edu/courses/cs685/2002fa/mercator.pdf` §3.3, §4 (text extracted from the PDF's content streams).
**Retrieved:** 2026-11-29T23:28:48Z
**Implication for the spec:**
- An asynchronous, parallel resolver tier with a per-cell cache (D7).
- The ratio 891/725 = 1.23 is a second anchor for `attempts_per_success` (N2).
- DNS and TCP errors are distinct outcome classes (D10).

**Outline delta:** EXTENDS 15_C1 F9 (same report, fetch side).

### F9 — Common Crawl's November 2026 crawler logs: outcome funnel, protocols, TLS, IPv6, exponential backoff, and MIME mix

**Claim:**
- Metrics are "extracted from the crawler log files": success, notmodified (304), redirect, denied ("HTTP 403 or robots.txt"), failed ("404, host not found and other errors") and skipped ("not fetched because of time limits or per-host thresholds"). "Fetch total ≈ fetch list + followed redirects", because "the targets of redirects are queued and fetched in addition".
- CC-MAIN-2026-47: fetch total 3,474,646,120; success 2,221,861,231; notmodified 14,357,704; redirect 285,029,265; denied 197,938,303; failed 188,041,094; skipped 567,418,523.
- The success rate "climbed … to around 80%, and has declined again", because "more sites disallow crawling via robots.txt or deny it with HTTP 403, and the exponential backoff introduced in 2022 increases the number of skipped URLs".
- HTTP protocol versions are tracked "since the crawler started to support HTTP/2 during the July 2024 crawl". CCBot added IPv6 in December 2024, "since March 2026 using the Happy Eyeballs RFC". 2026-47 counts: h2 2,104,654,943, http/1.1 527,624,149, http/1.0 1,223,186; TLS 1.3 2,229,148,680, TLS 1.2 209,410,856, none 194,942,742; IPv4 1,756,651,434, IPv6 876,850,844.
- MIME (Content-Type header): text/html 98.37%, application/pdf 0.9461%, application/atom+xml 0.1449%, application/rss+xml 0.0431%, DOCX 0.0031%, XLSX 0.0017%, PPTX 0.0002%.

**Status:** VERIFIED
**Evidence class:** E4 (measurement of another crawler; its population is CC's sampled fetch list, not ours)
**Evidence:** `https://commoncrawl.github.io/cc-crawl-statistics/plots/crawlermetrics`; `…/plots/crawler/metrics.csv`; `…/plots/crawler/http_protocol_version.csv`; `…/plots/crawler/tls_protocol_version.csv`; `…/plots/crawler/ip_address_version.csv`; `https://commoncrawl.github.io/cc-crawl-statistics/plots/mimetypes`.
**Retrieved:** 2026-11-29T23:32:03Z (page); 2026-11-29T23:32:17Z (CSVs); 2026-11-29T23:28:48Z (MIME page)
**Implication for the spec:**
- The outcome taxonomy D10 mirrors this funnel. "Skipped" is a scheduling outcome, never a network attempt.
- The ratios N1 and N4 replace guesses.
- CC queues redirect targets instead of following them inline. That is the same choice as D9.
- 304s are 0.4% of CC's fetches. CC fetches mostly unseen URLs, so this rate says nothing about our refresh-heavy mix (67% of our successes are refreshes: 5.14×10⁹ ÷ 7.64×10⁹). Measure it.

**Outline delta:** CORRECTS `13_B2` F10 ("no fetched fetch-success-rate figure") by supplying an E4 anchor; CONFIRMS `attempts_per_success` ≈ 1.25.

### F10 — Comparable-engine practice: HTTP/1.1 by default with HTTP/2 when it helps; gzip, deflate and br; 15 MB default with 2 MB HTML and 64 MB PDF for search; validators; 10 redirect hops; 5xx and 429 slow the crawl

**Claim:**
- Google's crawlers "support HTTP/1.1 and HTTP/2" and "may switch protocols between crawling sessions depending on previous crawling statistics". The default is HTTP/1.1. HTTP/2 "may save computing resources".
- They support the content encodings "gzip, deflate, and Brotli (br)", advertised in `Accept-Encoding`.
- By default, Google's crawlers and fetchers crawl only the first 15 MB of a file; Googlebot for Search crawls the first 2 MB of a supported file type and the first 64 MB of a PDF. At the cutoff it stops the fetch and sends "only … the already downloaded part", and the limit "is applied on the uncompressed data".
- Caching uses ETag/`If-None-Match` and Last-Modified/`If-Modified-Since`. With both present, "Google's crawlers use the ETag value as required by the HTTP standard".
- "By default, Google's crawlers follow up to 10 redirect hops."
- "5xx and 429 server errors prompt Google's crawlers to temporarily slow down." On many 500/503/429s, Google "reduces your site's crawl rate across the whole hostname". "All 4xx errors, except 429, are treated the same."
- Encoded file types it indexes include PDF, PostScript, EPUB, XLS/XLSX, PPT/PPTX, DOC/DOCX, ODP/ODS/ODT and RTF.

**Status:** VERIFIED
**Evidence class:** E4 (comparable-product docs)
**Evidence:** `https://developers.google.com/crawling/docs/crawlers-fetchers/overview-google-crawlers` (last updated 2026-06-12); `https://developers.google.com/search/docs/crawling-indexing/googlebot` (2026-02-03); `https://developers.google.com/search/docs/crawling-indexing/http-network-errors` (2026-02-04); `https://developers.google.com/crawling/docs/crawlers-fetchers/reduce-crawl-rate` (2026-10-06); `https://developers.google.com/search/docs/crawling-indexing/indexable-file-types`.
**Retrieved:** 2026-11-29T23:28:48Z; 2026-11-29T23:30:12Z
**Implication for the spec:**
- Caps are per type and on decoded bytes, and truncation keeps the prefix (D8).
- Host-level slowdown on 5xx/429 is C3's policy. C4 must report the signal per host with the status class (CT-C4-04).
- The redirect hop cap is ours to choose. B1 proposes 5 for user fetch; Google uses 10 for the web.

**Outline delta:** EXTENDS 21_D1 OQ-D1-3 (PDF cap above the HTML cap; anchors 64 MB).

### F11 — SSRF practice: no allowlist is possible for arbitrary external URLs; block special-purpose ranges after normalising mapped forms; pin the validated address; network-layer isolation; IMDSv2 hop limit 1; resolver limits

**Claim:**
- When "a user can control a URL to an External resource … Allow lists cannot be used", and a block-list is "the best solution in this scenario" despite not being "an impenetrable wall".
- "Domain allowlisting alone does not prevent DNS rebinding." Validate the resolved destination IPs and make the HTTP client connect only to those addresses, since a second, unchecked DNS lookup between validation and connection can bypass the check. The client should connect to the validated IP while keeping the original hostname for the Host header, TLS SNI and certificate verification, and the destination policy applies to retries and fallback connections too.
- "Disable the support for the following of the redirection" in the client, so that validation cannot be bypassed.
- Minimum deny ranges include `169.254.169.254`, `fd00:ec2::254`, `metadata.google.internal`, 127/8, 0/8, `::1`, RFC 1918, 169.254/16, `fc00::/7`, `fe80::/10`, multicast, `::ffff:0:0/96` and NAT64 `64:ff9b::/96`, `64:ff9b:1::/48`. "Normalize before you compare … An IPv4-mapped address (`::ffff:169.254.169.254`) reaches the same host as its IPv4 form."
- The IANA special-purpose registries list, among others, 100.64.0.0/10 (shared address space), 192.0.0.0/24, 198.18.0.0/15 (benchmarking), 240.0.0.0/4, TEST-NETs, `2001::/32` (Teredo), `2002::/16` (6to4) and `100::/64`.
- AWS IMDSv2 "uses session-oriented requests". By default the response to the token PUT "has a response hop limit (time to live) of 1", and PUTs with `X-Forwarded-For` are rejected.
- AWS documents "a 1024 packet per second (PPS) limit to services that use link-local addresses", which includes "Route 53 Resolver DNS queries" and IMDS, and "cannot be increased".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** OWASP SSRF Prevention Cheat Sheet (source Markdown), `https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.md`; IANA `https://www.iana.org/assignments/iana-ipv4-special-registry/iana-ipv4-special-registry-1.csv` and `…/iana-ipv6-special-registry/iana-ipv6-special-registry-1.csv`; `https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html`; `https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html`.
**Retrieved:** 2026-11-29T23:28:48Z (OWASP, IANA, IMDS); 2026-11-29T23:36:05Z (VPC DNS)
**Implication for the spec:**
- D5's guard is resolve, normalise, check every answer and pin, at every hop and on every fallback (Happy Eyeballs alternates included).
- Range data is loaded from the IANA registries as a versioned artefact, not hand-typed.
- Network isolation backs up the code: no route to private space, IMDS disabled or hop-limited.
- Our own resolvers are needed regardless of SSRF (N12).

**Outline delta:** CONFIRMS REQ-B1-40 and B1 §4.2; EXTENDS them to the background crawler and to fallbacks.

### F12 — Egress prices: NAT data processing $0.045/GB; public IPv4 $0.005/h

**Claim:** In AWS's worked example (US East, Ohio), the NAT gateway costs "$0.045 per hour" and "1 GB … through the NAT gateway … will result in a charge of $0.045". Data processing applies "for each gigabyte processed through the NAT gateway regardless of the traffic's source or destination". The "Hourly charge for In-use Public IPv4 Address" is "$0.005".
**Status:** VERIFIED
**Evidence class:** E4 (price list, dated reference point)
**Evidence:** `https://aws.amazon.com/vpc/pricing/`.
**Retrieved:** 2026-11-29T23:33:33Z
**Implication for the spec:** N5 and N7. Managed NAT is excluded from the crawl path. This answers part of OQ-B2-6. Internet ingress transfer pricing was not read and stays open.
**Outline delta:** EXTENDS `13_B2` OQ-B2-6 (NAT price read).

### F13 — Socket limits and server keep-alive defaults: 28,232 ephemeral ports, 60 s TIME_WAIT, Apache 5 s and nginx 75 s idle; CDN concentration

**Claim:**
- Linux `ip_local_port_range` defaults to "32768 and 60999". `TCP_TIMEWAIT_LEN` is `(60*HZ)`. `tcp_tw_reuse` defaults to 2 (loopback only), and the kernel doc warns that it "should not be changed without advice/request of technical experts".
- Apache httpd's `KeepAliveTimeout` defaults to 5 s. nginx's `keepalive_timeout` defaults to 75 s, `keepalive_requests` to 1000 and `keepalive_time` to 1 h.
- W3Techs: "Cloudflare is used by 30.5% of all the websites"; 64.8% use none of the monitored reverse proxies.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/ip-sysctl.rst`; `https://raw.githubusercontent.com/torvalds/linux/master/include/net/tcp.h`; `https://httpd.apache.org/docs/2.4/mod/core.html`; `https://nginx.org/en/docs/http/ngx_http_core_module.html`; `https://w3techs.com/technologies/overview/proxy`.
**Retrieved:** 2026-11-29T23:34:06Z (kernel, W3Techs); 2026-11-29T23:32:31Z (Apache, nginx)
**Implication for the spec:**
- Keep-alive helps only when the per-host interval is shorter than the server's idle timeout. At ≤ 1 request/s/host, Apache-default servers close the connection between visits, so TLS resumption (F6) is the bigger lever (D6).
- A destination address that receives more than ≈ 470 new connections/s from one source address runs out of ports (N13). CDN anycast concentration (W3Techs counts websites, not fetches) makes that plausible, so each gateway gets a pool of source addresses and per-destination monitoring (D11).

**Outline delta:** new E4 anchors.

### F14 — Open-source crawlers default to not following redirects inline, one thread per host queue, 10 s timeouts and a 1 MiB (Nutch) or unlimited (StormCrawler) body

**Claim:**
- Apache Nutch `nutch-default.xml` (master, latest commit e29a1d46, 2026-10-30): `http.redirect.max` = 0, meaning "fetcher won't immediately follow redirected URLs, instead it will record them for later fetching". `http.content.limit` = 1048576. `http.timeout` = 10000. `fetcher.threads.per.queue` = 1. `fetcher.server.delay` = 5.0. `fetcher.queue.mode` = `byHost` (also `byDomain`, `byIP`). `fetcher.max.crawl.delay` = 30. `fetcher.max.exceptions.per.queue` = 5: once reached, "any remaining entries from this queue are purged".
- Apache StormCrawler `crawler-default.yaml` (main, latest commit 5452c1c0, 2026-10-31): `http.allow.redirects: false`, `http.allow.redirects.max: 5`, `http.content.limit: -1`, `http.timeout: 10000`, `fetcher.server.delay: 1.0`, `fetcher.threads.per.queue: 1`, `fetcher.queue.mode: "byHost"`. A followed redirect "never carries" credentials "to another scheme, host or port". Cross-origin robots redirects are off by default.

**Status:** VERIFIED
**Evidence class:** E4 (OSS code)
**Evidence:** `https://raw.githubusercontent.com/apache/nutch/master/conf/nutch-default.xml`; `https://raw.githubusercontent.com/apache/stormcrawler/main/core/src/main/resources/crawler-default.yaml`; commit ids from the GitHub API at retrieval.
**Retrieved:** 2026-11-29T23:28:48Z
**Implication for the spec:**
- Record-and-enqueue for redirects is mainstream practice (D9).
- A queue-level circuit breaker on consecutive exceptions is standard. Ours lives in C3, fed by CT-C4-04.
- Nutch's 1 MiB cap is too small for our 5,000,000-character contract ceiling (21_D1 §7.6). StormCrawler's unlimited default is unsafe. So we set our own caps (D8).

**Outline delta:** CONFIRMS A6-023 (re-admit a redirect under the destination's policy).

### F15 — Exa Contents: PDFs and JS pages "automatically", a 10 s default fetch deadline, 100 URLs of ≤ 2,048 characters per request, and `subpages` ≤ 100

**Claim:**
- Contents "returns clean page content from URLs, handling JavaScript-rendered pages, PDFs, and complex layouts automatically".
- "A fresh fetch … waits up to `livecrawlTimeout` milliseconds (default 10000)". The OpenAPI caps it at 90,000. `maxAgeHours` ranges from −1 to 720, and "`0` returns live content, fetched within the last 60 seconds".
- `urls` and `ids` are each 1–100 items of 1–2,048 characters. `subpages` is 0–100, and "the actual number crawled may be limited by system constraints".
- The FAQ says the crawler "limits request rates per site".

**Status:** VERIFIED (consistent with 03_A3 F14/F15 and 11_B1 D10)
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/contents/quickstart.md`; `https://exa.ai/docs/reference/get-contents.md`; `https://exa.ai/docs/admin/faqs.md` (via `https://exa.ai/docs/llms.txt`).
**Retrieved:** 2026-11-29T23:33:02Z
**Implication for the spec:**
- The gateway must serve a deadline-bound fetch, with the deadline inherited from `T`, for PDFs as well as HTML.
- 2,048 characters bounds user URLs (C1 accepts up to 8 KiB for discovered URLs).
- `subpages` is a bounded crawl on the user identity through the same per-host counters (B1 §4.2).

**Outline delta:** CONFIRMS B1 D10 inputs used by C6.

### F16 — Sources fetched but not used

- BUbiNG (arXiv 1601.06919) was re-fetched, but its PDF text could not be extracted locally (no PDF tool available). BUbiNG is cited only through 15_C1 F11.
- The SafeDocs untruncated-PDF corpus stays INACCESSIBLE (21_D1 F20). No web PDF size distribution was read, so N19 is labelled hypothetical.

---

## 3. Interfaces (contracts produced and consumed)

**Produced by C4** (provisional ids; X2 assigns final `CT-`):

| id | Interface (kind) | Consumers | Key semantics |
|---|---|---|---|
| **CT-C4-01** | Fetch permit (internal token) | egress gateway (minted by the cell's fetch controller for background work, and by C6 admission for user work) | `{permit_id, attempt_id, g, vbucket, assignment_epoch, identity_id, fetch_class ∈ {page, robots, sitemap, feed, subresource, user_page, user_subpage}, url (normalised under p), host_key, budget_refs{host, ip?}, caps_profile, validators{etag?, last_modified?}, deadline, not_after}`. Single-use. The gateway rejects a stale epoch, an expired or reused permit, or an identity not allowed for the class |
| **CT-C4-02** | Gateway fetch API (RPC/stream, cell-local) | fetch controller, C6 (live fetch), C5 (renderer request interception) | `Fetch(permit, request_overrides{method ∈ {GET, HEAD}, accept, range?}) → {outcome_class, status, headers (allow-listed), body stream or spool ref, decoded_len, wire_len, truncated, digest, remote_ip, protocol, tls{version, resumed}, timings{dns, connect, tls, ttfb, total}, hop_chain[]}`. Streams with backpressure. Never follows a cross-host redirect for `page`. Follows ≤ 5 same-host hops for `page`, and ≤ 5 hops on any host for `user_page` and `robots`, re-running the guard at each |
| **CT-C4-03** | `FetchOutcome` (record handed to E1's observation ingest, i.e. the producer side of CT-B3-10) | E1 pack writer + committer → `ObservationCommitted` | One per checkout. `{dedup_key = (url_key, profile, g), profile{actor, region, render_mode, tenant_scope}, identity_id, t_fetch (fenced clock), outcome_class, status, header_block, decoded body (if any), digest, validation_of? (prior digest on 304), redirect_to (raw + norm), truncated, attempts[] summary, remote_ip, protocol}`. The checkout is acknowledged only after E1 confirms the commit (B3 D7) |
| **CT-C4-04** | Host and address feedback (event stream) | C3 (rate adaptation, robots state), C2 (error history), K2 | `{host_key, domain_key, remote_ip, t, class ∈ {429, 503, other_5xx, timeout, connect_refused, reset, tls_fail, dns_nxdomain, dns_fail, bytes_cap, slow_body, 403_burst}, retry_after?, latency, bytes}`. Aggregated per host per 10 s window. Advisory: C3 decides |
| **CT-C4-05** | Identity registry and public verification artefacts | gateway (consumer), the public (key directory, IP ranges), K3 | Per identity: `{identity_id, user_agent, robots_token, signature_profile_version, signing key set (current + next), key_directory_url, egress_pool_id, ip_ranges_url, rdns_suffix, allowed_fetch_classes}` |
| **CT-C4-06** | Attempt log (append-only table) | K2 ("why wasn't X fetched?"), K4 (cost per attempt), C3 (audit) | Every network attempt, including retries and hops: `{attempt_id, permit_id, url_key, host_key, identity_id, cell, epoch, t_start, timings, outcome_class, bytes}`. Not an observation (INV-1 covers outcomes, not attempts) |
| **CT-C4-07** | vbucket assignment table (coordination store) | cells, C1 (workbench placement), C6 router, gateways | `{vbucket, owner_node, assignment_epoch, t_assigned, quiet_until}`. Epochs are monotone per vbucket. Changed only by CAS through the coordinator |

**Consumed by C4:**
- CT-C1-03 `GetReady` (batches per host; checkout TTL 120 s).
- CT-C1-05 normaliser (one parser for check and connect).
- C3's per-host and per-IP policy. This is **assumed**, since the C3 note is absent: `{robots verdict for (identity, url), host_rate, host_concurrency, ip_rate?, ip_concurrency?, backoff_until, crawl_delay}`.
- E1 observation ingest (24_E1 D2–D3).
- B3's clock registry (`t_fetch` stamping rules W3).
- The IANA special-purpose registries as a versioned artefact.
- The removal service's `do_not_fetch` flags through C1's registry (C1 data model).

**Contract consequence for C6** (C6 owns the semantics): a live fetch in the home region is a `user_page` permit minted by C6 admission and routed to the owning cell's gateway. In another region it uses that region's gateway, with a per-host sub-budget leased from the home cell (D1, D2).

---

## 4. Data model

**Assignment (coordination store; one row per vbucket; 4,096 rows).** `vbucket`, `owner_node`, `assignment_epoch` (u32, monotone), `t_assigned`, `quiet_until`, `op_id`. Node session leases: `node_id → {session_epoch, lease_ttl = 10 s}`, renewed every 1 s.

**Generation.** `g = (assignment_epoch:32 | seq:32)` per vbucket. `seq` lives in memory and resets per epoch. A restart of the same node acquires a new epoch. Profiles that are not vbucket-owned (live fetch in a non-home region) draw `g` from the issuing gateway's own epoch domain, `(region, gateway_epoch, seq)`. C6 confirms this (OQ 5).

**Permit (in memory at the gateway; never persisted).** As in CT-C4-01. There is a used-set of `permit_id` for ≥ `not_after` + 1 s, and at most P outstanding permits per cell (PROPOSED P = host_concurrency × active hosts in the cell, an explicit, monitored number).

**Gateway host state (RAM, per host_key).** `outstanding_bg`, `outstanding_user`, `reserved_user_share`, `last_request_at`, connection pool (≤ 1 h2 connection or ≤ `host_concurrency` HTTP/1.1 connections), TLS ticket (≤ 7 days), `alt_svc` (ignored at C0), and error counters for CT-C4-04. A host object costs ≈ 1 KB, plus ≈ 60 KB per live TLS connection (hypothetical). At ≈ 9,800 live connections per node that is ≈ 0.6 GB.

**DNS cache entry (per cell, RAM).** `{name, A[], AAAA[], ttl_expiry (TTL clamped to [30 s, 3,600 s]), negative (NXDOMAIN, until SOA-min, capped at 1 h), stale_until (≤ 24 h, serve-stale for background only), validated_public: bool per address, resolver_id}`.

**Outcome classes (closed enum; CT-C4-03).**
- `ok_200`, `not_modified_304`, `redirect_3xx`, `client_4xx(status)`, `rate_limited_429`, `server_5xx(status)`;
- `dns_nxdomain`, `dns_fail`, `connect_fail`, `tls_fail(reason)`, `timeout(phase)`, `reset`;
- `guard_refused(reason ∈ {scheme, port, private_address, mixed_answers, hop_cap, alt_svc})`;
- `robots_disallowed` (from C3, no network), `policy_skipped` (not a network attempt);
- `unsupported_type(mime)`, `cap_truncated(kind)`, `decode_fail`.

**Header allow-list stored in the observation.** `Content-Type`, `Content-Length`, `Content-Encoding`, `Content-Language`, `ETag`, `Last-Modified`, `Date`, `Cache-Control`, `Expires`, `Vary`, `Location`, `Link` (canonical, alternate), `X-Robots-Tag`, `Retry-After`, `Refresh`, `Content-Disposition`. `Set-Cookie` and every header that echoes request credentials are dropped (privacy; K3).

**Caps profile (per fetch class and type; decoded bytes).**

| Class / type | Cap | Rationale |
|---|---|---|
| HTML, XHTML, text, XML, JSON-LD, feeds | 16 MiB | ≥ the 5M-character contract ceiling (21_D1); Google's infra default 15 MB (F10) |
| PDF | 64 MiB | Google Search's PDF limit (F10); D1 asked for > HTML (OQ-D1-3) |
| Office (DOC/DOCX/XLS/XLSX/PPT/PPTX/ODF/RTF/EPUB) | 32 MiB | between the two; D1 converts them to the same IR |
| Sitemaps | 50 MiB decoded | sitemaps protocol limit (15_C1 F6) |
| robots.txt | 512 KiB | ≥ RFC 9309's 500 KiB minimum (F7) |
| Unsupported (image, audio, video, archive, binary) | headers + first 64 KiB, then abort | sniff only. Images belong to an image identity, outside C0 |
| Any type | wire bytes ≤ cap; decoded ÷ wire ≤ 100 after the first 1 MiB | decompression-bomb guard |

---

## 5. Design

```
                       COORDINATION (assignment table CT-C4-07; node session leases)
                                   │ watch (epochs, quiet_until)
   ┌───────────────────────────────┼───────────────────────────────────────────────────────────────┐
   │ CRAWL CELL (one node; owns ≈ 273 vbuckets)                                                     │
   │                                                                                                │
   │  C1 workbench (lib) ◀─GetReady─┐      C3 policy cache (robots verdicts, host/IP limits)        │
   │                                ▼                         │                                     │
   │  FETCH CONTROLLER: checkout → g=(epoch,seq) → permit ────┼──▶ EGRESS GATEWAY (own process,     │
   │   retries/backoff per class · outcome assembly           │     own netns, ONLY internet route) │
   │   spool (local NVMe) → E1 ingest → ack checkout ◀────────┼──── ① permit check (epoch, fresh   │
   │                                                          │       view, single-use, identity)   │
   │  C6 live fetch (home region) ──user_page permit──────────┘   ② per-host / per-IP outstanding   │
   │  C5 renderer (interception) ──subresource permits─────────▶  ③ destination guard: parse(p) →  │
   │                                                               resolve (cell resolver) → unmap │
   │                                                               → special-purpose check → PIN   │
   │                                                             ④ connect (Happy Eyeballs, ALPN   │
   │                                                               h2|http/1.1, TLS verify+resume) │
   │                                                             ⑤ sign (Web Bot Auth, identity    │
   │                                                               from permit) → send GET         │
   │                                                             ⑥ stream body: sniff → caps →     │
   │                                                               decode guard → digest           │
   │                                                             ⑦ feedback CT-C4-04; attempt log  │
   └──────────────────────────────────────────────────────────────────────┬─────────────────────────┘
                                                                          │ public source addresses
   RESOLVER TIER (caching recursive; per zone) ◀── DNS ───────────────────┤ (per-identity pools;
                                                                          ▼  no managed NAT)
                                                                       INTERNET
```

**One background fetch, step by step.**
1. The controller calls `GetReady` for an owned vbucket. A host batch arrives, already gated by C3 readiness.
2. For each URL it assigns `g = (e_v, seq++)` and mints a permit (identity = crawler, class `page`, caps by the URL's type hint, validators from the head).
3. The gateway checks the permit (D2), then the host's outstanding count. Over the limit, the request waits in the gateway's per-host queue, and that wait never extends the permit's validity.
4. Guard → connect → sign → send → stream (D5, D6, D8).
5. The outcome is assembled. A same-host 3xx is followed inline under a fresh permit (≤ 5 hops). A cross-host 3xx becomes `redirect_3xx` with the raw and normalised `Location`.
6. The controller spools the outcome locally, hands it to E1, waits for the commit, then acknowledges the checkout. C1 applies the outcome via CT-B3-10 in `g` order.
7. Feedback goes to C3 every 10 s per host.

**One live fetch (home region).**
1. C6 admission checks tenancy, the deny set and coalescing.
2. It routes to the cell that owns `vbucket(url)` (the C6 router reads CT-C4-07) with a `user_page` permit carrying deadline `T`.
3. The gateway runs the same steps, using the host's **reserved user share**: user work may jump the host queue but never exceeds the host limit (A6-021).
4. Redirects are followed inline (≤ 5 hops, guard per hop, the destination host's counters).
5. The result streams back to C6 and the outcome is committed on the user-fetch representation (B3 D7).

---

## 6. Decisions

### D1 — Crawl cells own whole vbuckets; scheduler, controller and gateway are co-located; home-region live fetch routes to the owning cell

**Decision:**
- A **crawl cell** is one node that owns a set of vbuckets (C1's `vbucket = H(domain_key) mod 4,096`).
- It runs C1's workbench as a library, a C3 policy cache, the fetch controller and the egress gateway (a separate process in its own network namespace).
- Every request to a host is admitted by exactly one gateway: the owner cell's. That holds for background pages, robots, sitemaps, feeds, render subresources whose top-level page the cell owns, and home-region live fetches.
- Cross-vbucket per-IP budgets, needed for shared hosting where many registrable domains sit on one address, use leased tokens from a small IP-budget service. It covers only addresses that C3 flags as shared and non-CDN (OQ 3).

**Options considered:**
- (a) a stateless fetcher pool behind a central rate-limit service (a token per request);
- (b) gateways sharded by host_key on separate nodes, with schedulers elsewhere;
- (c) cells owning vbuckets (chosen);
- (d) one gateway per region with all fetchers behind it.

**Why not the others:**
- (a) puts a network round trip and a hot shared counter on every one of 1.44×10⁵ requests/s. Its rate limits are only as fresh as the counter, and it still needs fencing.
- (b) moves 65 Gbit/s of bodies, or 1.44×10⁵ RPCs/s, across the network between tiers for no politeness gain over (c).
- (d) is a single failure domain and a NAT-shaped choke point (N5).
- (c) is Mercator's and BUbiNG's shape: state fully partitioned by host, the DNS cache included (F8; 15_C1 F11). It makes HD-11's shared accounting a local counter.

**Evidence class:** E4 (F8; 15_C1 F9, F11), E5
**Invariant:** INV-C4-a (every egress passes one owner's gateway with a current permit); INV-6 (every attempt is charged to its host budget and has a durable owner).
**Failure mode:** **A mega-domain overloads one cell** (a platform before its PSL entry exists). *Detect:* per-cell attempts or connections > 2× the median. *Recover:* C1 D4's salt sub-partitions spread hosts across cells while the domain's budget owner stays one. C4 then needs a cross-cell domain budget lease, the same mechanism as the IP budget.
**Implication for the spec:** C1 places workbench slices by CT-C4-07. C6's router reads CT-C4-07. C5 sends subresources through the owning cell's gateway (REQ-C4-12).
**Outline delta:** CONFIRMS A6-020 and 15_C1 D4 ("co-locate scheduling and fetch ownership"); REALISES HD-11's shared accounting.

### D2 — Ownership: node session leases plus per-vbucket assignment epochs; the gateway fences per request; a handover quiet period makes split brain overshoot-free within stated bounds

**Decision:**
- **Leases.** Each node holds a session lease (TTL 10 s, renewed every 1 s). The coordinator reassigns a vbucket only after the owner's session has expired. It writes `assignment_epoch + 1` and `quiet_until = now + Q` by CAS.
- **Gateway admission (per request).** The gateway admits a permit only if:
  1. `permit.epoch` equals the epoch in its view;
  2. its view is **fresh**, renewed by the coordinator watch within `V` = 3 s on its own monotonic clock;
  3. the permit is unexpired and unused;
  4. `now ≥ quiet_until` for that vbucket.
- When the view goes stale, the gateway stops admitting. It self-fences before the coordinator can reassign, because `V` (3 s) is far less than the lease TTL (10 s).
- **Quiet period `Q` = `V` + the longest background request (30 s) ≈ 33 s** (N16). Every request the old owner had in flight has ended or been cut before the new owner sends to the same host.
- **Overshoot bound.** Within the bounds (clock drift < 1 s per 10 s; process pause < 7 s, the lease-minus-view margin), overshoot is zero. Outside them, it is at most the permits the old gateway had admitted before the pause, which is ≤ P per cell and ≤ `host_concurrency` per host (REQ-A6-04's bound).
- **Live fetch across regions.** A non-home gateway leases a per-host user sub-budget from the home cell (tokens with an expiry). The overshoot is bounded by the outstanding lease.

**Options considered:**
- (a) fence at the storage side only (head CAS on `g`);
- (b) fence at the egress gateway with no quiet period;
- (c) a consensus round per request;
- (d) the chosen epochs + fresh view + quiet period.

**Why not the others:**
- (a) stops a zombie's *writes* but not its *sockets*. The origin cannot check our tokens (14_B3 F11; A6-022).
- (b) lets in-flight requests from the old owner overlap the new owner's, briefly doubling an origin's concurrency at every failover.
- (c) costs a coordinator write per request (1.44×10⁵/s) to protect against an event that happens a few times a day.
- (d) costs ≈ 3.2×10⁵ deferred attempts per node loss (N17), which is < 0.004% of a day, and keeps the politeness promise.

**Evidence class:** E4 (14_B3 F11), E5
**Invariant:** INV-12 (forward-only, fenced), INV-C4-a, and politeness as a safety property (A6-022: "admission pauses when authority is unknown").
**Failure mode:** **A network partition leaves the old cell connected to the internet but not to the coordinator.** *Detect:* view age > `V`; the coordinator sees lease expiry. *Recover:* the old gateway self-fences at 3 s, the coordinator reassigns at 10 s, and the new owner sends at 10 s + Q. *Residual:* a process paused for > 7 s *after* the per-request check could send stale requests. That is bounded by its admitted permits and detected by attempt-log epochs that are older than the assignment (K2 alarm).
**Implication for the spec:** the coordinator is a small linearizable store (4,096 rows, ≈ 15 session renewals/s). X3 picks the technology.
**Outline delta:** REFINES A6-022 (states the bound and the quiet period); CONFIRMS 14_B3 D12 row "network egress".

### D3 — `g = (assignment epoch, sequence)`: reserved before dispatch without a durable write per attempt

**Decision:** The acquisition generation for crawler-profile representations is the 64-bit pair `(e_v, seq)` for the URL's vbucket. It is reserved when the permit is minted, before any byte leaves.

**Options considered:**
- (a) a durable counter per `(url_key, profile)`, incremented by CAS before dispatch;
- (b) a batched durable reservation at checkout;
- (c) epoch + in-memory sequence (chosen);
- (d) a timestamp.

**Why not the others:**
- (a) is 1.1×10⁵ KV writes/s on the critical path.
- (b) is cheaper but still a write per batch, and it is only needed if epochs are not unique.
- (d) is a wall clock. B3 W1/W3 forbid ordering by it.
- (c) is monotone because epochs only grow (CAS) and a node never reuses an epoch after restart. So every new owner's generations exceed every old owner's for the same URL.

**Evidence class:** E5 over B3 D1 and A6-015
**Invariant:** INV-13 (per-key versions become visible in order; a late lower `g` is stored but never becomes the head); INV-16 (dedup key `(url_key, profile, g)`).
**Failure mode:** **A zombie commits an observation with an older `g` after the new owner's newer one.** *Effect:* it is appended to history, and the head CAS rejects it (`g` lower). C1's outcome mirror ignores it (`g ≤ applied_g`). Nothing visible changes.
**Implication for the spec:** C1 and E1 compare `g` as an unsigned 64-bit integer. C6 defines `g` for non-vbucket profiles (OQ 5).
**Outline delta:** REFINES B3 D1's "reserved before dispatch" (no per-attempt write is needed).

### D4 — The gateway is the identity boundary: identity from the permit, signing at egress, keys never on workers

**Decision:**
- The gateway attaches the user agent, `Signature-Agent`, `Signature-Input` and `Signature` from the identity registry (CT-C4-05), keyed by `permit.identity_id`.
- Fetch classes are bound to identities: crawler classes are never minted for the user identity, and vice versa. The admission authority for each identity applies that identity's robots semantics (C3).
- Signature profile: Ed25519; covered components `@authority`, `@target-uri` and `signature-agent`; `created`; `expires` = `created` + 300 s; `keyid` = JWK thumbprint; `tag="web-bot-auth"`; a fresh signature on every request and every redirect hop.
- Keys are loaded into gateway memory from a sealed secret store and rotated monthly. The directory publishes both the current and the next key during the overlap.
- The gateway sends GET and HEAD only, never sends cookies or credentials across requests, keeps a per-redirect-chain cookie jar for user fetch only (same host, discarded at the end), and submits no forms (F1).

**Options considered:**
- (a) workers set headers themselves;
- (b) sign at the gateway with `@authority` only, cached per origin;
- (c) per-request signing with path coverage (chosen).

**Why not the others:**
- (a) lets one bug send crawler traffic as ExaUser, which would bypass robots: a compliance failure that HD-11 exists to prevent.
- (b) makes one observed request a replayable credential for that origin for its whole validity (F2).
- (c) costs ≈ 3 cores fleet-wide (N20, hypothetical).

**Evidence class:** E2 (F1), E4 (F2), E5
**Invariant:** INV-C4-b (the identity on the wire equals the identity the admission authority approved).
**Failure mode:** **A signing-key leak.** *Detect:* partner reports, or signatures seen from foreign source addresses. *Recover:* remove the key from the directory, which ends verification at the edge immediately, and promote the next key. Old signatures expire within 300 s.
**Implication for the spec:** K3 owns key custody. The public directory and the IP-range files are a C1-tier surface (REQ-C4-07).
**Outline delta:** EXTENDS HD-11 (identity bound at egress).

### D5 — One destination guard for all egress, at every hop and every fallback, backed by network isolation

**Decision.** For every connection the gateway opens, for any identity and any fetch class:
1. **Parse** with the pinned WHATWG parser and normaliser `p` (CT-C1-05). The string checked is the string connected. Reject userinfo in URLs.
2. **Scheme and port:** `http`/`https` only. Ports 80, 443 and 1024–65535; other ports below 1024 are refused. User URLs are ≤ 2,048 characters (F15).
3. **Resolve** through the cell's resolver only, never the host OS's or a user-supplied one. Fetch A and AAAA.
4. **Normalise each address:** unmap `::ffff:0:0/96`, decode NAT64 (`64:ff9b::/96`, `64:ff9b:1::/48`), 6to4 (`2002::/16`) and Teredo (`2001::/32`) to the embedded IPv4.
5. **Check** each address against the IANA special-purpose registries (versioned artefact; anything not "globally reachable" is refused), plus the cloud metadata names and addresses (F11), plus our own address space.
6. **Mixed answers:** if any answer is non-public, refuse the whole name (`guard_refused(mixed_answers)`). Mixed answers are a rebinding tell, and the cost of refusal is negligible.
7. **Pin.** Connect only to validated addresses, Happy Eyeballs alternates included, with the original name in Host and SNI and verified against the certificate.
8. **Hops.** Every redirect hop, every retry, every Alt-Svc or DNS HTTPS-record alternative (unused at C0) and every renderer subresource re-runs steps 1–7.
9. **Network layer.** Gateways sit in an egress network with no routes to internal or peered networks. There is a host firewall denying all special-purpose ranges and our own space. IMDS is disabled on gateway nodes, or IMDSv2 is required with hop limit 1. Workers that parse content have no internet route at all.

**User-facing mapping:**
- A non-http(s) scheme → `UNSUPPORTED_URL`.
- A private or metadata target → `SOURCE_NOT_AVAILABLE` (B1 §4.2).
- A hop-cap excess → `CRAWL_HTTP_{last 3xx}`.
- In the background crawl the outcome is `guard_refused(reason)`, and C1 marks the URL excluded with that reason.

**Options considered:**
- (a) validate the URL string only;
- (b) validate the resolved address, then let the HTTP client resolve again;
- (c) an allowlist;
- (d) network isolation only;
- (e) the chosen layered guard.

**Why not the others:**
- (a) misses rebinding, decimal and octal hosts and mapped IPv6.
- (b) is the TOCTOU hole OWASP names (F11).
- (c) is impossible for arbitrary web URLs (F11).
- (d) alone fails open on a routing mistake and cannot give a user a typed error.

**Evidence class:** E4 (F11, F5), E2 (B1 §4.2)
**Invariant:** INV-C4-c (every connected address was validated for that connection).
**Failure mode:** **DNS rebinding.** A name answers public at check time and `127.0.0.1` a moment later. *Effect:* none. The socket is pinned to the checked address, and the second lookup never happens. *Drill:* the SSRF corpus (REQ-C4-05).
**Implication for the spec:** K3 owns the policy text. C5 must route subresources through the gateway (REQ-C4-12). Webhook delivery (B1 CT-B1-34) reuses the same guard library (REQ-C4-06).
**Outline delta:** EXTENDS REQ-B1-40 to background crawling, renderer subresources, Happy Eyeballs fallbacks and Alt-Svc.

### D6 — Protocol policy: ALPN h2 or HTTP/1.1, certificate verification on, TLS resumption, Happy Eyeballs, no HTTP/3 or 0-RTT at C0, politeness per logical request

**Decision:**
- Offer ALPN `h2` and `http/1.1`. Use one h2 connection per host when offered (F4), otherwise ≤ `host_concurrency` HTTP/1.1 connections.
- `host_concurrency` (from C3) counts **outstanding logical requests** across all connections and identities.
- Cross-origin h2 coalescing is allowed only to an address already validated for the second host, under a certificate valid for it. Every coalesced request is charged to its own host, and a `421` is retried uncoalesced.
- TLS ≥ 1.2. Certificates are verified, and a failure is the outcome `tls_fail(reason)` with no body admitted (OQ 1).
- A per-host session-ticket cache (≤ 7 days, F6).
- Idle connections are kept up to min(60 s, the server's observed close), on host-affine cells (D1). Many servers close after 5 s (Apache default) or 75 s (nginx default) (F13).
- Happy Eyeballs v2 with 50 ms and 250 ms timers (F6). IPv6 is first-class (33% of CC fetches, N4).
- `Accept-Encoding: gzip, deflate, br` (F10). zstd may be added once measured.
- **No HTTP/3 and no 0-RTT at C0** (F5).
- Timers for the background crawl: DNS 2 s; connect 5 s; TLS 5 s; time to first byte 15 s; total 30 s; slow body < 2 KB/s for 10 s → abort. User fetch uses `min(timer, T − elapsed)`.

**Options considered:**
- (a) HTTP/1.1 only (Google's default, F10);
- (b) h2 when offered (chosen);
- (c) h3 when advertised.

**Why not the others:**
- (a) gives up header compression and single-connection reuse on the 80% of fetches that offer h2 (N4).
- (c) adds a UDP stack and a second congestion controller. Its gain is mostly handshake RTT on cold connections, which matters for user fetch latency, not for background throughput. It also adds an Alt-Svc hop to guard (F5).
- (b) is the measured web, with the politeness unit kept per request.

**Evidence class:** E4 (F4–F6, F9, F10, F13)
**Invariant:** INV-C4-a (concurrency per logical request); INV-7 (`t_fetch` stamped only when the cell's clock is within 1 s; B3 W3).
**Failure mode:** **An h2 server sets `MAX_CONCURRENT_STREAMS` = 0 or resets streams** (a rapid-reset defence). *Detect:* the stream refusal rate per host. *Recover:* fall back to HTTP/1.1 for that host for a day, and report the signal to C3.
**Implication for the spec:** the gateway's protocol stack is an X3 choice. The timers are config with these defaults (REQ-C4-09).
**Outline delta:** CONFIRMS A6-022 (per-request enforcement), with HTTP/2 specifics.

### D7 — DNS is its own tier: caching recursive resolvers per zone, a cell-local cache, negative caching, bounded serve-stale

**Decision:**
- Each zone runs ≥ 2 caching recursive resolver nodes. Cells query them over the internal network, never the cloud's link-local resolver (N12).
- Each cell keeps a host cache (TTL clamped to [30 s, 1 h]).
- NXDOMAIN is cached negatively (capped at 1 h).
- SERVFAIL or timeout → `dns_fail`, with host-level backoff via C3.
- Serve-stale (RFC 8767) for the **background** crawl only, ≤ 24 h, and every stale address still passes D5.
- User fetch never uses a stale answer older than its TTL plus 30 s.
- Resolver query timeout 1.8 s (F6). Sizing is measured (N11), with the worst case at 2.9×10⁵ queries/s (N10).

**Options considered:**
- (a) the OS stub resolver plus the cloud resolver;
- (b) a public resolver service;
- (c) our own recursive tier (chosen).

**Why not the others:**
- (a) hits a fixed 1,024 pps limit that "cannot be increased" (F11), and Mercator's synchronized-resolver trap (F8).
- (b) adds an external dependency, rate limits we don't control, and query disclosure.
- (c) is what both Mercator (F8) and the scale require.

**Evidence class:** E4 (F6, F8, F11), E5
**Invariant:** INV-C4-c (resolution feeds only the guard; no second lookup).
**Failure mode:** **An authoritative provider outage takes 10⁵ hosts dark at once.** *Detect:* a `dns_fail` spike, correlated by nameserver. *Recover:* serve-stale keeps the background crawl going for hosts whose servers are up, and C3 backs off the rest without marking URLs gone. A DNS failure is never a 404 (D10).
**Implication for the spec:** K4 prices the resolver tier. K2 measures the cache hit rate.
**Outline delta:** new (not in HLD v1 numbers).

### D8 — Conditional GET always; type caps on decoded bytes; sniff-and-abort for unsupported types; truncation kept and flagged

**Decision:**
- Every refresh sends `If-None-Match` (stored ETag, opaque) and `If-Modified-Since` (stored Last-Modified).
- A 304 yields a `not_modified_304` outcome with `validation_of` = the prior digest. E1 records a validation observation and D1 skips re-derivation (INV-B2-b).
- Caps are as in §4, applied to decoded bytes, with the 100:1 ratio guard. On a cap, the prefix is kept with `truncated = true`, the same as Google's practice (F10).
- The first 512 bytes are sniffed: magic numbers for PDF, ZIP-based office files and HTML or BOM. The Content-Type header is a hint (21_D1 §6). An unsupported type aborts after headers plus 64 KiB as `unsupported_type`.
- HEAD is used only for sitemaps and feeds when the source class says so (C1).

**Options considered:**
- (a) one cap for everything (Nutch 1 MiB, F14);
- (b) no cap (StormCrawler default, F14);
- (c) caps per type on decoded bytes (chosen).

**Why not the others:**
- (a) truncates long docs and most PDFs below the 5M-character contract.
- (b) is a memory and decompression-bomb hazard.
- (c) matches the contract ceiling and the measured practice.

**Evidence class:** E4 (F3, F10, F14), E2 (21_D1, B1)
**Invariant:** INV-1 (truncation is recorded, never silent); INV-8 (fail loud: `truncated` and `cap_truncated` reach D1 and the `extended` profile).
**Failure mode:** **A decompression bomb** (1 MB of gzip to 10 GB). *Effect:* the ratio guard trips after 1 MiB of input → `cap_truncated(ratio)`, the host is flagged to C3, and no worker dies (21_D1 FD-4).
**Implication for the spec:** D1 reads `truncated`. B2 adds a PDF byte row once measured (N19).
**Outline delta:** RESOLVES 21_D1 OQ-D1-3's cap question (64 MiB, not the 50 MB it assumed).

### D9 — Redirects: background records and re-enqueues cross-host hops; same-host hops inline ≤ 5; user fetch inline ≤ 5; every hop is a new permit

**Decision:**
- **Background `page`:** a 3xx to another host (`host_key` differs) is an outcome with `redirect_to`. C1 records an alias edge (`redirect_observed`, CT-C1-04) and admits the target under its own vbucket, robots and budget. C1's fast path makes high-trust targets due at once.
- **Same-host hops** (`http → https`, a trailing slash, a locale prefix) are followed inline, up to 5, each under a fresh permit charged to the host.
- **`user_page` and `user_subpage`:** inline, ≤ 5 hops (B1 §4.2), with the guard and the destination host's counters at each hop. A cross-host hop routes to the destination's cell gateway in the home region, or uses the region gateway's sub-budget.
- **`robots`:** ≤ 5 hops, cross-authority allowed, rules applied to the initial authority (F7).

**Options considered:**
- (a) follow everything inline (Google: 10 hops, F10);
- (b) record everything, like Nutch and StormCrawler defaults and CC (F9, F14);
- (c) the chosen split.

**Why not the others:**
- (a) admits a request to the target host under the *source* host's budget and robots decision. That is the "redirect bypass" A6-023 forbids.
- (b) adds a full scheduling round trip to `http → https` hops that are almost always same-site.
- (c) keeps each origin's budget whole.

**Evidence class:** E4 (F7, F9, F10, F14), E2 (B1 §4.2), E5
**Invariant:** INV-C4-a (each hop is a separately admitted logical request); INV-C4-c.
**Failure mode:** **A redirect loop or chain to an internal address.** *Effect:* the hop cap stops the loop, and the guard refuses the internal hop with `SOURCE_NOT_AVAILABLE` / `guard_refused`.
**Implication for the spec:** C1 consumes `redirect_to` through CT-B3-10. C6 owns the user-facing hop errors.
**Outline delta:** CONFIRMS A6-023.

### D10 — Error taxonomy, retries and outcome recording: one outcome observation per checkout; attempts are logged, not observed

**Decision:**
- **Within one checkout** the controller retries only transient classes: `timeout(connect)`, `connect_fail`, `reset`, `dns_fail` and `server_5xx` without Retry-After. It retries at most 2 times, with jittered exponential backoff of 2 s × 2ⁿ, and only while the host's backoff state allows.
- `429` and `503` with `Retry-After` are **not** retried within the checkout. They become outcomes and signals, and C3 sets `backoff_until` from `Retry-After` (F3, F10).
- **Definitive classes** are never retried in the checkout: 2xx, 304, 3xx, 4xx except 408 and 429, `dns_nxdomain`, `guard_refused`, `unsupported_type`, `tls_fail(cert)`.
- **One outcome per checkout.** It is the final attempt's result, committed through P-OBS as an observation, with or without a payload. Intermediate attempts go to the attempt log (CT-C4-06).
- Every attempt is charged to host budgets (A6-017). A lease or checkout expiry does not mean the request did not happen.
- **Semantics C1 and C3 rely on:**
  - a network failure or 5xx never means "gone";
  - a robots 5xx or unreachable result means disallow (F7);
  - a 404/410 is definitive but confirmed by C2's rescheduling policy;
  - `policy_skipped` is not an attempt (CC's "skipped", F9).

**Options considered:**
- (a) every attempt is an observation;
- (b) only successes are observations;
- (c) one outcome per checkout (chosen).

**Why not the others:**
- (a) adds ≤ 1.9×10⁹ rows/day of retry noise to the history that INV-1 keeps forever (N18).
- (b) hides 404, 410, redirect and gone, which are the events C1 and D3 must apply (A6-015: "a failed newer attempt does not block an older admissible success" requires failures to be *recorded*).
- (c) records every state change once and keeps retries auditable.

**Evidence class:** E4 (F3, F7–F10, F14), E5
**Invariant:** INV-1, INV-6, INV-16 (dedup key `(url_key, profile, g)`; the final attempt's `g` is the checkout's).
**Failure mode:** **The controller crashes after the gateway got a 200 and before commit.** *Effect:* the checkout TTL (120 s) returns the URL. A new owner re-fetches with a higher `g`. The origin sees one extra GET, which is charged and logged. No duplicate observation, because the first was never committed.
**Implication for the spec:** C1 applies outcome classes. B2 adds outcome rows (N18).
**Outline delta:** REFINES A6-017 (task vs attempt) and B3 D12's observation-acceptance key.

### D11 — Egress addressing: public addresses on the gateways, per-identity published pools, rDNS, never evasive rotation, source-address pools against port exhaustion

**Decision:**
- Gateways egress from addresses assigned to them directly, never through a managed NAT (N5).
- Separate pools per identity (crawler, user; images reserved), from stable, owned ranges. Their address lists are published as machine-readable files with reverse DNS names under an identity suffix (CT-C4-05).
- Signatures remain the primary verification, the same as Exa's (F1). Ranges and rDNS help operators who allowlist by address.
- Each gateway has ≥ 16 IPv4 addresses (≈ $0.9k/month fleet-wide, N7) and an IPv6 /64. The source address is chosen by hashing the destination address, with spill-over when a (source, destination, port) tuple nears 80% of 28,232 ports (N13).
- Per-destination new-connection rates are monitored. A destination over 400/s from one source address triggers a K2 alert and widens the address spread.
- **Never rotate addresses to evade a block.** A block (a 403 burst across a host, or a CDN challenge page) is a policy signal to C3, not a routing problem (F1: no CAPTCHA bypass).
- User-fetch egress is region-local (04_A4 F18). The background crawl egresses from the home region.

**Options considered:**
- (a) managed NAT;
- (b) a third-party proxy or residential network;
- (c) owned addresses on the gateways (chosen).

**Why not the others:**
- (a) costs ≈ $0.96M/month (N5) and is a shared choke point.
- (b) defeats verifiable identity and Exa-style site-owner controls, breaks the published-range promise, and is the anti-bot evasion F1 rules out.
- (c) is cheap, attributable and controllable.

**Evidence class:** E2 (F1), E4 (F12, F13), E5
**Invariant:** INV-10 (user-fetch egress region-confined); INV-C4-b.
**Failure mode:** **A CDN starts challenging our crawler addresses.** *Detect:* the `403_burst` or challenge-page rate per CDN ASN. *Recover:* C3 lowers rates for that CDN's hosts. K3 reaches out with the signature verification details. Addresses are not changed.
**Implication for the spec:** K4 prices the ranges. K3 owns the publication text. X3 picks the IP-transit setup.
**Outline delta:** EXTENDS HD-11 (identity-separated address pools) and B2 OQ-B2-6.

### D12 — Non-HTML types and fetch classes: PDFs, office documents, feeds, sitemaps and robots are first-class classes with their own caps and accounting

**Decision:**
- **Fetch classes:** `page`, `robots`, `sitemap`, `feed`, `subresource` (C5), `user_page` and `user_subpage`. Every class is charged to the host's budget. Robots, sitemap and feed polls draw on C1's discovery budget (15_C1 N14).
- **PDFs and office files** are fetched whole up to their caps, with no Range requests at C0, and handed to D1 with the sniffed type.
- **Feeds and sitemaps** use conditional GET, and their outcomes go to C1 as hints, never as page observations.
- **Images** belong to a separate image identity. At C0, image bytes are not fetched by the page crawler.

**Options considered:**
- (a) HTML only, others via a separate fetcher;
- (b) one generic fetch with type-agnostic limits;
- (c) typed classes and caps in one fleet (chosen).

**Why not the others:**
- (a) duplicates politeness accounting, so two fetchers hit one host.
- (b) cannot meet D1's PDF need or RFC 9309's robots rules.
- (c) keeps one counter per host.

**Evidence class:** E2 (F15), E4 (F7, F9, F10)
**Invariant:** INV-6 (all classes are charged).
**Failure mode:** **A feed endpoint that returns 50 MB every minute.** *Effect:* the feed cap and conditional GET hold. C1 sees the yield and lowers the poll rate.
**Implication for the spec:** D1 owns parsing. C1 owns the poll cadence.
**Outline delta:** CONFIRMS 21_D1 (C4 delivers bytes, D1 never fetches).

### D13 — Commit handoff and backpressure: spool locally, hand to E1, acknowledge after commit; dispatch slows when the spool fills

**Decision:**
- The controller writes each outcome to a local NVMe spool (bounded to 10 minutes of the cell's peak inbound bytes: 5.6 Gbit/s × 600 s ≈ 420 GB per node). It then hands it to E1's pack writer for its shard.
- It acknowledges the checkout only after E1's group commit confirms (≈ 1 s commits, 24_E1 D3).
- When the spool passes 50%, the controller asks `GetReady` for fewer hosts. At 90%, it stops minting background permits. User permits continue within their reserved share, and their payloads go straight to C6.
- A crash leaves the spool on disk. On restart, the node gets a new epoch, replays its spool to E1 (dedup by `(url_key, profile, g)`), and only then resumes.

**Options considered:**
- (a) synchronous write per fetch;
- (b) fire-and-forget to a queue;
- (c) spool + group commit + ack after commit (chosen).

**Why not the others:**
- (a) costs a PUT per page, which E1 rejects at ≈ $0.93M/month (24_E1 D2).
- (b) puts payloads in a queue, which HD-2 forbids (queues carry pointers), and acknowledges before durability.
- (c) is P-OBS with batching.

**Evidence class:** E2/E5 (14_B3 D7, 24_E1 D2–D3)
**Invariant:** INV-1, INV-16, and B3 D7's "ack only after commit".
**Failure mode:** **An E1 shard committer stalls.** *Effect:* the spool grows and dispatch slows (backpressure, not loss). Checkouts beyond their TTL return to C1 and are re-fetched with higher `g` later. The spooled outcomes still commit, and the head keeps the higher `g`.
**Implication for the spec:** E1 exposes an ingest call with an acknowledgement per batch. K2 alarms on spool depth.
**Outline delta:** CONFIRMS 24_E1 D3 from the producer side.

---

## 7. Deep dives (mechanism → invariant → decision)

### 7.1 Split brain at the network edge

*Mechanism.* Leases expire on the coordinator's clock, while a paused process acts on its own. A database fence stops a stale writer at the database. A stale fetcher's damage, though, is a GET to an origin that cannot check tokens. So the enforcement point must be the last component we control before the wire: the gateway. It must check *per request*, because one h2 connection carries many requests (F4).

*Invariant.* For each vbucket and instant, at most one epoch is admitted by any gateway, given view freshness V < lease TTL − pause margin. The handover quiet period Q removes the in-flight overlap.

*Decision.* D2. The cost is ≈ 33 s of deferred work per moved vbucket. The bound is stated (zero within assumptions; ≤ P outstanding permits outside them), as REQ-A6-04 asks.

### 7.2 Why routing, not a distributed counter, gives shared admission accounting

*Mechanism.* HD-11 wants two identities with different robots semantics but one per-host load budget. A shared counter across nodes must be either strongly consistent, which means a round trip per request, or eventually consistent, which permits overshoot. Routing every request for host h to h's owner makes the counter local and exact.

*Invariant.* INV-6 for host budgets: user work may jump the queue but never exceeds the host limit (A6-021).

*Decision.* D1. Only the cases where routing cannot help use leased tokens with bounded overshoot: cross-region live fetch, shared-hosting IPs, and salted mega-domains.

### 7.3 The destination guard's hard parts

*Mechanism.*
- Parser differentials: the check and the connection must use one parser.
- TOCTOU between check and connect: pin the address.
- Alternative encodings of private addresses: unmap and decode before the comparison.
- Fallback paths: Happy Eyeballs alternates, retries and redirects must all be guarded.
- Out-of-band steering: Alt-Svc and DNS HTTPS records name other endpoints.
- The background crawler is exposed too: discovered links are attacker-controlled input at 3.5×10⁶ links/s (15_C1 N2).

*Invariant.* INV-C4-c.

*Decision.* D5, with a corpus test as the acceptance (REQ-C4-05).

### 7.4 Where connection reuse actually comes from

*Mechanism.* Per-host politeness at ≈ 1 request/s or slower means that, for most hosts, consecutive requests are separated by more than Apache's 5 s idle timeout (F13). So keep-alive reuse is limited to the busiest hosts and to nginx-like servers (75 s). TLS 1.3 resumption tickets last up to 7 days (F6) and survive the TCP close. For T0 (daily) and T1 (weekly) refresh, most head hosts are revisited within a ticket's life.

*Invariant.* None is affected. This is a cost lever.

*Decision.* D6: a host-affine ticket cache per cell. Measure the resumption rate and the per-attempt CPU (REQ-C4-15) before believing the 8 ms in B2.

### 7.5 The cost cliff: NAT and per-object writes

*Mechanism.* Two managed-service unit prices scale with bytes or objects, not with nodes:
- NAT processing at $0.045/GB → $0.96M/month (N5);
- one object per payload → $0.93M/month in PUTs (24_E1).

Each is larger than the entire fetch fleet's compute (N6).

*Decision.* D11 (own addresses) and D13 (spool to packs).

---

## 8. Trade-offs and alternatives (by mechanism)

| Mechanism | Alternatives compared | Chosen and why | Exa (labelled) |
|---|---|---|---|
| Ownership & fencing | storage-side fence only · central token service · per-request consensus · epochs + fresh view + quiet period | the last: politeness is safe within stated bounds, with no per-request coordination (D2) | **UNKNOWN** (04_A4 F16: leases and egress undisclosed) |
| Politeness unit | per connection · per request | per logical request, because h2 multiplexes (F4) | **DOCUMENTED** "rate-limited per site" (F1); mechanism unknown |
| Identity | UA string · reverse DNS + IP ranges (Google-style) · RFC 9421 signatures | signatures + published ranges + rDNS (D4, D11) | **DOCUMENTED**: Web Bot Auth, Ed25519, "regardless of the request's IP address" (F1, 2026-11-13) |
| Protocols | HTTP/1.1 only · h2 when offered · h3 | h2 when offered, no h3 or 0-RTT at C0 (D6) | **UNKNOWN** |
| Redirects | inline everywhere · record everywhere · split | split by same-host vs cross-host; user inline ≤ 5 (D9) | **UNKNOWN** (B1 proposes 5 hops for Contents) |
| Body caps | one cap · none · per type, decoded | per type, decoded (D8) | **DOCUMENTED**: PDFs handled "automatically"; `maxCharacters` ≤ 5,000,000 (F15) |
| DNS | stub + cloud resolver · public resolver · own recursive tier | own tier (D7) | **UNKNOWN** |
| Egress | managed NAT · proxy networks · own addresses | own addresses, per-identity pools (D11) | **DISCLOSED** regional user-fetch egress in the EU (04_A4 F18, 2026-11-13); topology unknown |
| SSRF | string checks · resolve-then-reresolve · allowlist · isolation only · layered | layered, pinned, every hop (D5) | **UNKNOWN** (no SSRF statement in Exa's docs; B1 marks the guard extended) |
| Commit | sync per page · queue payloads · spool + group commit | spool + group commit (D13) | **DISCLOSED** the crawler drops files into an S3 location that the streaming engine reads (01_A7 F14/F15, Skeleton talk, 2026-11-05) |

---

## 9. Invariants upheld

- **INV-1:** every checkout's outcome is appended to history through P-OBS. Truncation and validation are recorded, never silent (D8, D10, D13).
- **INV-6:** every attempt, including retries, hops, robots, feeds and subresources, is charged to its host budget and owned by a leased cell (D1, D10).
- **INV-7:** `t_fetch` is stamped by the gateway only while its clock is within 1 s (B3 W3). Origin `Last-Modified`/`Date` are stored as hints, never used for ordering (F3).
- **INV-10:** user-fetch egress is region-local, with sub-budgets leased across regions (D2, D11).
- **INV-12:** assignment epochs are forward-only by CAS. Gateways reject stale epochs per request (D2).
- **INV-13:** `g = (epoch, seq)` is monotone, so a late lower `g` never becomes the head (D3).
- **INV-16:** dedup key `(url_key, profile, g)`. A redelivered outcome is a no-op (D10, D13).
- **INV-8:** guard refusals, truncation and caps reach the consumer as typed outcomes (D5, D8).
- **Proposed INV-C4-a:** no byte leaves our network for the web except through a gateway, under a single-use permit of the current assignment epoch, counted per logical request against its host.
- **Proposed INV-C4-b:** the identity on the wire (user agent, signature key, source pool) is the one the admission authority approved for that fetch class. A worker cannot choose it.
- **Proposed INV-C4-c:** every address we connect to was validated, for that connection, against the destination policy, at every hop and fallback, and the socket was pinned to it.

---

## 10. Failure modes and drills

| # | Inject | Detect | Recover | Invariant |
|---|---|---|---|---|
| FD-1 | Partition one cell from the coordinator but not from the internet | view age > 3 s; lease expiry; attempt-log epochs older than the assignment | the gateway self-fences at 3 s; reassignment at 10 s; new owner sends after Q | INV-C4-a, INV-12 |
| FD-2 | Pause a gateway process for 15 s mid-flight (beyond the margin) | attempt-log rows with an epoch older than the assignment | bounded by its admitted permits; K2 integrity alarm; tune V | INV-C4-a (bounded breach) |
| FD-3 | SSRF corpus: `127.0.0.1`, `0x7f.1`, `2130706433`, `[::ffff:169.254.169.254]`, `64:ff9b::a9fe:a9fe`, rebinding with TTL 0, a 302 to `http://10.0.0.5/`, `metadata.google.internal`, mixed A records | every case refused with the right class; no packet reaches private space (the firewall log is empty) | n/a (a test) | INV-C4-c |
| FD-4 | Gzip bomb (1 MB → 10 GB); a 1 byte/s slow body; an infinite chunked stream | `cap_truncated(ratio)`, `timeout(slow_body)` | abort; host flagged to C3; worker survives | INV-8 |
| FD-5 | Resolver zone outage | `dns_fail` spike per resolver | cells fail over to the other zone's resolvers; serve-stale for background; C3 backs off | INV-6 |
| FD-6 | One CDN address receives 1,000 new connections/s from one source address | per-destination rate alarm; `connect_fail(EADDRNOTAVAIL)` | widen the source spread; h2 reuse; lower that CDN's rate in C3 | INV-6 |
| FD-7 | E1 shard committer stalls for 5 min | spool depth; commit latency | backpressure: fewer hosts, then no background permits; drain | INV-1, INV-16 |
| FD-8 | Signing key leaked | foreign-address signatures reported | remove from the directory; promote the next key; 300 s expiry ends replay | INV-C4-b |
| FD-9 | A bug mints a user permit for a crawler class | identity–class check at the gateway rejects it; counter | fix; no request leaves | INV-C4-b |
| FD-10 | Gateway clock skews +2 s | NTP offset > 1 s | the gateway stops stamping `t_fetch` and stops admitting until in bounds (B3 W3) | INV-7 |
| FD-11 | A mega-domain lands in one cell | per-cell skew > 2× median | C1 salt sub-partitions; a cross-cell domain budget lease | INV-6 |

---

## 11. Evolution (v0 → design point → 10×)

- **v0** (B2 v0: 321k attempts/day ≈ 3.7/s).
  - One process and one cell owning all 4,096 vbuckets.
  - The gateway is still a separate process with its own network namespace and the full guard, because the guard is a security property, not a scale feature.
  - No coordinator: a single static assignment with epoch 1, bumped on restart.
  - The OS resolver is acceptable, but the cell cache and pinning are not optional.
  - Same CT-C4-01…07 and the same outcome enum.
- **Mid** (10⁸ attempts/day ≈ 1,158/s). One or two nodes, a coordinator, the resolver pair and published ranges.
- **Design point** (9.55×10⁹/day). 15 cells across 3 zones, the resolver tier, per-identity pools, the IP-budget service for shared-hosting addresses, and user sub-budget leases for the EU region.
- **10×** (≈ 1.4×10⁶ attempts/s peak).
  - ≈ 150 cells, or smaller nodes with more cells. The assignment table is unchanged (4,096 rows; raise V to 16,384 with a split migration if a cell owns < 16 vbuckets).
  - The resolver tier scales out.
  - HTTP/3 for user fetch, if measured latency gains justify the extra guard surface.
  - What does **not** change: per-request permits, the guard, one outcome per checkout and identity at egress.

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (crawler.exa.ai, 2026-11-13; exauser.crawler.exa.ai, 2026-11-02): separate ExaSearchBot and ExaUser identities, each signing every request with RFC 9421 Web Bot Auth and Ed25519 keys, verification "regardless of the request's IP address", rate limits per site, no forms or CAPTCHAs.
> - **DISCLOSED** (04_A4 F18, 2026-11-13): EU contents are "fetched via EU endpoints".
> - **E3 role text** (01_A7 F2): a "100k docs/s web crawl", consistent with our 8.8×10⁴ successes/s.
> - **UNKNOWN** (04_A4 F16): fetch leases, egress topology, DNS, redirect policy, body caps, SSRF mechanism.

---

## Open questions

1. **Invalid TLS certificates in the background crawl (q-candidate).** D6 verifies and records `tls_fail` with no content admitted. Some crawlers accept invalid certificates for coverage. *Hedge:* verify, and record the outcome so C2 can measure the coverage loss. K3 rules.
2. **Publishing address ranges and rDNS (q-candidate).** Exa documents signature-only verification (F1). D11 adds published per-identity ranges for operators who allowlist by address. That is a public commitment to stable ranges. *Hedge:* build the pools per identity regardless; publish behind a flag.
3. **C3 note absent.** The policy interface (`host_rate`, `host_concurrency`, per-IP limits, robots verdict and cache, `backoff_until`) is assumed. Also assumed: CDN anycast addresses are exempt from per-IP budgets, while shared-hosting addresses are budgeted cross-vbucket by leased tokens. X2 reconciles with 17_C3.
4. **Ledger scale text.** Row C4 says "10⁸–10⁹/day". The frozen design point (B2, Q-23) is 9.55×10⁹ attempts/day. This note designs for the design point and keeps v0/mid as scenarios. The coordinator may amend the row text.
5. **`g` for profiles not owned by a vbucket.** For EU live fetch, D3 proposes `(region, gateway_epoch, seq)`. C6 must confirm, and B3 must confirm that user-fetch observations order only within their own profile.
6. **Measurements that move the fleet:** `fetch_latency_s` (connection-bound at 2 s), `fetch_cpu_ms`, the TLS resumption rate, the DNS cache hit rate, the 304 rate on our refresh mix, and mean PDF and office bytes (N19). K2 owns them (REQ-C4-15).
7. **ZDR and live-fetch write-back** (raised by 15_C1 OQ 1). C4 carries `tenant_scope` and the ZDR flag in the permit and the outcome. The admission rule is X2's.
8. **Authenticated fetch for tenant-private corpora (Q-33, C3 tier).** It is out of C0 scope. It would need per-tenant credential custody at the gateway and a representation profile that never enters shared caches. Deferred to the C3-tier design.
9. **Internet ingress transfer pricing** was not read (F12). OQ-B2-6 stays partly open.

## Spec requirements emitted

1. **REQ-C4-01 (MUST)** Every egress to the web goes through a cell's egress gateway, which is the HTTP client. No other process has an internet route. *Acceptance:* a network-policy test from worker, renderer and parser namespaces shows no route; only gateway sockets appear in flow logs.
2. **REQ-C4-02 (MUST)** The gateway admits a request only with an unexpired, unused permit whose `assignment_epoch` equals its current view, while that view is ≤ V (3 s) old on its monotonic clock and `now ≥ quiet_until`. *Acceptance:* a zombie test (FD-1) sends zero requests under an old epoch after V. A partition test shows no host above its concurrency limit across handover.
3. **REQ-C4-03 (MUST)** The handover quiet period Q ≥ V + the maximum background request duration. The spec states the overshoot bound outside the assumptions (≤ admitted permits). *Acceptance:* config lint; drill FD-2 report (REQ-A6-04).
4. **REQ-C4-04 (MUST)** `g = (assignment_epoch, seq)` is reserved at permit minting, compared as unsigned 64-bit, and never reused after a restart (a new epoch). *Acceptance:* the A6-015 concurrent-generation test with 41/42 in either order, plus a restart test.
5. **REQ-C4-05 (MUST)** The destination guard (D5 steps 1–9) runs on every connection for every identity and class, including redirects, retries, Happy Eyeballs alternates and renderer subresources, with address pinning. *Acceptance:* the FD-3 SSRF corpus passes for crawler and user identities; the firewall log shows no packet to special-purpose ranges.
6. **REQ-C4-06 (MUST)** The guard is one library with the IANA special-purpose registries as a versioned artefact, shared by the gateway and the webhook dispatcher (CT-B1-34). *Acceptance:* both report the same guard version per release.
7. **REQ-C4-07 (MUST)** Identity (user agent, signature key, source pool) is attached by the gateway from `permit.identity_id`. The identity–class binding is enforced. Each request and each hop is signed (Web Bot Auth: `@authority`, `@target-uri`, `signature-agent`, `expires` ≤ 300 s). *Acceptance:* FD-9 (wrong identity rejected); a verifier test against the published directory.
8. **REQ-C4-08 (MUST)** Concurrency and rate are counted per logical request, per host, across identities and connections, with a reserved user share that never raises the host limit. *Acceptance:* an h2 test with `MAX_CONCURRENT_STREAMS` = 100 and `host_concurrency` = 2 shows ≤ 2 outstanding requests.
9. **REQ-C4-09 (SHOULD)** Protocol defaults: ALPN h2/HTTP/1.1, TLS ≥ 1.2 with verification, a session-ticket cache ≤ 7 days, Happy Eyeballs (50 ms / 250 ms), `Accept-Encoding: gzip, deflate, br`, no HTTP/3 or 0-RTT at C0, and the D6 timers. *Acceptance:* a config snapshot; protocol-mix metrics.
10. **REQ-C4-10 (MUST)** Type caps apply to decoded bytes (16 MiB text, 32 MiB office, 64 MiB PDF, 50 MiB sitemap, 512 KiB robots), plus the 100:1 ratio guard. Truncation keeps the prefix and sets `truncated`. Unsupported types abort after sniffing. *Acceptance:* the FD-4 fixtures; D1 receives `truncated` for an oversized fixture.
11. **REQ-C4-11 (MUST)** Refreshes send `If-None-Match` and `If-Modified-Since` from the head. A 304 produces a validation outcome that references the prior digest, with no body. *Acceptance:* a fixture server shows 304 handling and no re-derivation downstream.
12. **REQ-C4-12 (MUST)** C5 renderers fetch every subresource through the owning cell's gateway by request interception, under `subresource` permits with their own budget. *Acceptance:* a render of a fixture page with cross-origin subresources shows every request in the gateway attempt log.
13. **REQ-C4-13 (MUST)** Background cross-host redirects are recorded (`redirect_to`), not followed. Same-host hops are followed inline ≤ 5. User fetch follows ≤ 5 hops with the guard and the destination's counters per hop. *Acceptance:* redirect-chain fixtures per class.
14. **REQ-C4-14 (MUST)** Each checkout produces exactly one outcome observation (closed enum, §4) committed through P-OBS before the checkout is acknowledged. Retries are attempts in CT-C4-06, and every attempt is charged to host budgets. *Acceptance:* a crash-before-commit test (D10 failure mode) shows no duplicate observation and an attempt log with both attempts.
15. **REQ-C4-15 (MUST)** K2 measures per cell: attempts per success, mean fetch latency, CPU per attempt, TLS resumption rate, DNS cache hit rate, the 304 rate by refresh tier, bytes by type, and per-destination new-connection rates. The worksheet rows are updated from them. *Acceptance:* a dashboard exists, and B2 rows cite the measurements at X1.
16. **REQ-C4-16 (MUST)** DNS goes through the fleet's own caching recursive resolvers, with negative caching and background-only serve-stale ≤ 24 h. User fetch never uses an answer older than TTL + 30 s. *Acceptance:* a resolver-outage drill (FD-5).
17. **REQ-C4-17 (MUST)** The crawl path uses no managed NAT. Gateways egress from per-identity pools of owned addresses, and addresses are never rotated in response to blocks. *Acceptance:* a network diagram review; a block-response runbook routes to C3/K3, not to address changes.
18. **REQ-C4-18 (SHOULD)** Per-identity address ranges and reverse DNS names are published alongside the signature key directories (flagged; OQ 2). *Acceptance:* the published files validate against the live pools.
19. **REQ-C4-19 (MUST)** Outcomes are spooled locally and handed to E1's group commit. Background dispatch slows at 50% spool and stops at 90%, and the spool is replayed with dedup on restart. *Acceptance:* FD-7.
20. **REQ-C4-20 (MUST)** Stored headers follow the §4 allow-list. `Set-Cookie` and credential echoes are never stored. User-fetch cookies live only for one redirect chain on one host. *Acceptance:* a header-store test with a cookie-setting fixture.
21. **REQ-C4-21 (MUST)** The gateway stamps `t_fetch` only while its clock offset is ≤ 1 s, and otherwise stops admitting (B3 W3). *Acceptance:* FD-10.
22. **REQ-C4-22 (MUST, v0)** v0 runs the same gateway process boundary, guard, permits, outcome enum and CT-C4-01…07 with one cell. *Acceptance:* the X4 v0 stage runs REQ-C4-02, 05, 10 and 14 tests.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)
- s1 · Exa Search Crawler (ExaSearchBot) · vendor docs · exa/acquisition · E2 · updated 2026-11-13 · 2026-11-29T23:28:48Z · https://crawler.exa.ai/ · read (re-read of S-026)
- s2 · ExaUser · vendor docs · exa/acquisition · E2 · updated 2026-11-02 · 2026-11-29T23:28:48Z · https://exauser.crawler.exa.ai/ · read
- s3 · draft-ietf-webbotauth-httpsig-protocol-01 · IETF draft · identity · E4 · 2026-10-29 · 2026-11-29T23:31:29Z · https://datatracker.ietf.org/doc/html/draft-ietf-webbotauth-httpsig-protocol-01 · read
- s4 · IETF webbotauth WG documents list · WG page · identity · E4 · rolling · 2026-11-29T23:31:29Z · https://datatracker.ietf.org/wg/webbotauth/documents/ · read
- s5 · draft-meunier-web-bot-auth-architecture-05 (replaced, expired) · IETF draft · identity · E4 · 2026-03-02 · 2026-11-29T23:28:48Z · https://datatracker.ietf.org/doc/html/draft-meunier-web-bot-auth-architecture · read
- s6 · RFC 9421 HTTP Message Signatures · standard · identity · E4 · 2024-02 · 2026-11-29T23:28:48Z · https://www.rfc-editor.org/rfc/rfc9421.txt · read (scope, Ed25519 test keys)
- s7 · RFC 9110 HTTP Semantics · standard · HTTP · E4 · 2022-06 · 2026-11-29T23:28:48Z · https://www.rfc-editor.org/rfc/rfc9110.txt · read (§9.2.2, §10.2.3, §13.1.2–3, §15.4.5)
- s8 · RFC 9113 HTTP/2 · standard · HTTP · E4 · 2022-06 · 2026-11-29T23:28:48Z · https://www.rfc-editor.org/rfc/rfc9113.txt · read (§6.5.2, §9.1–9.2)
- s9 · RFC 9114 HTTP/3 · standard · HTTP · E4 · 2022-06 · 2026-11-29T23:28:48Z · https://www.rfc-editor.org/rfc/rfc9114.txt · read (§3.1.1, §10.9)
- s10 · RFC 8305 Happy Eyeballs v2 · standard · networking · E4 · 2017-12 · 2026-11-29T23:28:48Z · https://www.rfc-editor.org/rfc/rfc8305.txt · read
- s11 · RFC 8446 TLS 1.3 · standard · TLS · E4 · 2018-08 · 2026-11-29T23:32:44Z · https://www.rfc-editor.org/rfc/rfc8446.txt · read (§4.6.1)
- s12 · RFC 8767 Serving Stale Data to Improve DNS Resiliency · standard · DNS · E4 · 2020-03 · 2026-11-29T23:32:44Z · https://www.rfc-editor.org/rfc/rfc8767.txt · read
- s13 · RFC 9309 Robots Exclusion Protocol · standard · crawling · E4 · 2022-09 · 2026-11-29T23:28:48Z · https://www.rfc-editor.org/rfc/rfc9309.txt · read (§2.3.1.2–2.5; re-read of S-246)
- s14 · OWASP SSRF Prevention Cheat Sheet (source Markdown, master) · security guidance · security · E4 · rolling · 2026-11-29T23:28:48Z · https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.md · read
- s15 · IANA IPv4 Special-Purpose Address Registry (CSV) · registry · networking · E4 · rolling · 2026-11-29T23:28:48Z · https://www.iana.org/assignments/iana-ipv4-special-registry/iana-ipv4-special-registry-1.csv · read
- s16 · IANA IPv6 Special-Purpose Address Registry (CSV) · registry · networking · E4 · rolling · 2026-11-29T23:28:48Z · https://www.iana.org/assignments/iana-ipv6-special-registry/iana-ipv6-special-registry-1.csv · read
- s17 · AWS EC2: Use the Instance Metadata Service (IMDSv2) · vendor docs · security · E4 · undated · 2026-11-29T23:28:48Z · https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html · read
- s18 · AWS VPC: Amazon DNS server concepts (DNS quotas) · vendor docs · DNS · E4 · undated · 2026-11-29T23:36:05Z · https://docs.aws.amazon.com/vpc/latest/userguide/AmazonDNS-concepts.html · read
- s19 · AWS VPC pricing (NAT gateway; public IPv4) · price list · cost · E4 · dated reference point · 2026-11-29T23:33:33Z · https://aws.amazon.com/vpc/pricing/ · read
- s20 · Najork & Heydon, High-Performance Web Crawling (Mercator), SRC RR-173 · technical report · crawling · E4 · 2001-09-26 · 2026-11-29T23:28:48Z · https://www.cs.cornell.edu/courses/cs685/2002fa/mercator.pdf · read (§3.3, §4; re-read of 15_C1 s13)
- s21 · Common Crawl crawler-related metrics page · measurement · crawling · E4 · rolling (CC-MAIN-2026-47) · 2026-11-29T23:32:03Z · https://commoncrawl.github.io/cc-crawl-statistics/plots/crawlermetrics · read
- s22 · Common Crawl crawler CSVs (metrics, http_protocol_version, tls_protocol_version, ip_address_version) · dataset · crawling · E4 · rolling · 2026-11-29T23:32:17Z · https://commoncrawl.github.io/cc-crawl-statistics/plots/crawler/ · read
- s23 · Common Crawl MIME types statistics · measurement · crawling · E4 · rolling · 2026-11-29T23:28:48Z · https://commoncrawl.github.io/cc-crawl-statistics/plots/mimetypes · read
- s24 · Google: Overview of Google crawlers and fetchers (technical properties) · comparable-product docs · crawling · E4 · updated 2026-06-12 · 2026-11-29T23:30:12Z · https://developers.google.com/crawling/docs/crawlers-fetchers/overview-google-crawlers · read
- s25 · Google: Googlebot · comparable-product docs · crawling · E4 · updated 2026-02-03 · 2026-11-29T23:28:48Z · https://developers.google.com/search/docs/crawling-indexing/googlebot · read
- s26 · Google: How HTTP status codes and network errors affect Google's crawlers · comparable-product docs · crawling · E4 · updated 2026-02-04 · 2026-11-29T23:28:48Z · https://developers.google.com/search/docs/crawling-indexing/http-network-errors · read
- s27 · Google: Reduce the crawl rate · comparable-product docs · crawling · E4 · updated 2026-10-06 · 2026-11-29T23:30:12Z · https://developers.google.com/crawling/docs/crawlers-fetchers/reduce-crawl-rate · read
- s28 · Google: File types indexable by Google · comparable-product docs · crawling · E4 · undated · 2026-11-29T23:28:48Z · https://developers.google.com/search/docs/crawling-indexing/indexable-file-types · read
- s29 · Apache Nutch `nutch-default.xml` (master @ e29a1d46, 2026-10-30) · OSS · crawling · E4 · 2026-10-30 · 2026-11-29T23:28:48Z · https://raw.githubusercontent.com/apache/nutch/master/conf/nutch-default.xml · read
- s30 · Apache StormCrawler `crawler-default.yaml` (main @ 5452c1c0, 2026-10-31) · OSS · crawling · E4 · 2026-10-31 · 2026-11-29T23:28:48Z · https://raw.githubusercontent.com/apache/stormcrawler/main/core/src/main/resources/crawler-default.yaml · read
- s31 · Linux `ip-sysctl.rst` and `include/net/tcp.h` (master) · OSS docs/code · networking · E4 · rolling · 2026-11-29T23:34:06Z · https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/ip-sysctl.rst ; https://raw.githubusercontent.com/torvalds/linux/master/include/net/tcp.h · read
- s32 · Apache httpd 2.4 core directives (KeepAliveTimeout) · OSS docs · HTTP servers · E4 · rolling · 2026-11-29T23:32:31Z · https://httpd.apache.org/docs/2.4/mod/core.html · read
- s33 · nginx `ngx_http_core_module` (keepalive_*) · OSS docs · HTTP servers · E4 · rolling · 2026-11-29T23:32:31Z · https://nginx.org/en/docs/http/ngx_http_core_module.html · read
- s34 · W3Techs: Usage statistics of reverse proxy services · measurement · web · E4 · daily · 2026-11-29T23:34:06Z · https://w3techs.com/technologies/overview/proxy · read
- s35 · Exa Contents quickstart · vendor docs · exa/contents · E2 · undated · 2026-11-29T23:33:02Z · https://exa.ai/docs/contents/quickstart.md · read
- s36 · Exa Contents API reference (OpenAPI) · vendor docs · exa/contents · E2 · undated · 2026-11-29T23:33:02Z · https://exa.ai/docs/reference/get-contents.md · read
- s37 · Exa FAQs · vendor docs · exa · E2 · undated · 2026-11-29T23:33:02Z · https://exa.ai/docs/admin/faqs.md · read (re-read of S-033)
- s38 · Exa docs index · vendor docs · exa · E2 · rolling · 2026-11-29T23:32:56Z · https://exa.ai/docs/llms.txt · read
- Fetched, not cited: BUbiNG arXiv 1601.06919 (PDF fetched at 2026-11-29T23:28:48Z; text not extractable locally; cited only via 15_C1 F11); Common Crawl get-started page (no truncation statement found).

### Claims (load-bearing)
- c1 · ExaSearchBot and ExaUser sign every request (RFC 9421 Web Bot Auth, Ed25519 directories); verification is independent of IP; ExaUser "robots.txt rules may not apply" · E2 · acquisition · 2026-11 · VERIFIED · s1, s2
- c2 · A Web Bot Auth signature covering `@authority` alone is replayable against that origin until it expires; expiry ≤ 24 h recommended · E4 · identity · 2026-10-29 · VERIFIED · s3
- c3 · CC-MAIN-2026-47: 1.30 network attempts per success; h2 79.9%; TLS 1.3 84.6%; IPv6 33.3%; 304 = 0.41% of fetch total · E4 · fetch · 2026-11 · VERIFIED · s21, s22
- c4 · Mercator: DNS 70% → 14% of thread time with a custom resolver; 891M processed / 847M requests / 725M 200s · E4 · fetch · 2001 · VERIFIED · s20
- c5 · Managed NAT processes at $0.045/GB (example region) → ≈ $0.96M/month at 703 TB/day · E4 price + E5 · cost · 2026-11 · VERIFIED (price) · s19
- c6 · Cloud link-local DNS limit is 1,024 pps and cannot be increased · E4 · DNS · undated · VERIFIED · s18
- c7 · Google crawls up to 15 MB by default; Googlebot Search 2 MB HTML and 64 MB PDF on uncompressed data; 10 redirect hops; 5xx and 429 slow the crawl per hostname · E4 · fetch · 2026 · VERIFIED · s24–s27
- c8 · Nutch and StormCrawler do not follow redirects inline by default; Nutch caps bodies at 1 MiB · E4 · fetch · 2026-10 · VERIFIED · s29, s30
- c9 · SSRF defence for arbitrary external URLs must block special-purpose ranges after unmapping, pin the validated address, and re-check retries and fallbacks · E4 · security · rolling · VERIFIED · s14–s16

### Glossary
- **Crawl cell:** a node that owns whole vbuckets and runs the workbench, the policy cache, the fetch controller and the egress gateway.
- **Egress gateway:** the only process with an internet route. It is the HTTP client, checks permits per logical request, guards destinations and signs.
- **Fetch permit:** a single-use token binding (attempt, `g`, vbucket epoch, identity, class, caps, deadline).
- **Assignment epoch:** a monotone per-vbucket ownership counter (CT-C4-07).
- **Handover quiet period (Q):** the wait before a new owner sends to a moved host (≈ 33 s).
- **View freshness (V):** the maximum age of a gateway's assignment view before it self-fences (3 s).
- **Destination guard:** the parse → resolve → unmap → special-purpose check → pin pipeline, run per connection.
- **Outcome class:** the closed enum of checkout results (§4).
- **Attempt vs checkout vs outcome:** a network try; a unit of dispatched work; the one committed observation per checkout.
- **Fetch class:** page, robots, sitemap, feed, subresource, user_page, user_subpage.

### Contracts
- CT-C4-01 Fetch permit · controller / C6 admission → gateway · single-use, epoch-fenced, identity-bound.
- CT-C4-02 Gateway fetch API · gateway → controller, C6, C5 · per-request admission, guard, caps, redirect rules per class.
- CT-C4-03 FetchOutcome · C4 → E1 ingest (producer side of CT-B3-10) · one per checkout; dedup `(url_key, profile, g)`; ack after commit.
- CT-C4-04 Host/address feedback · C4 → C3, C2, K2 · per-host signal classes with `Retry-After`.
- CT-C4-05 Identity registry + public artefacts (key directories, address ranges, rDNS) · C4/K3 → gateway, public.
- CT-C4-06 Attempt log · C4 → K2, K4, C3 · every network attempt.
- CT-C4-07 vbucket assignment table · coordinator → cells, C1, C6 router, gateways · monotone epochs, `quiet_until`.
- Consumed, refined: CT-C1-03 (checkout TTL vs quiet period: TTL 120 s > Q 33 s, so consistent); CT-B3-10 (adds outcome classes without payload).

### Invariants
- Proposed **INV-C4-a** (fenced, per-request, single-gateway egress), **INV-C4-b** (identity bound at egress), **INV-C4-c** (every connected address validated and pinned for that connection, every hop and fallback).
- Confirmed: INV-1, INV-6, INV-7 (W3 at the gateway), INV-8, INV-10, INV-12, INV-13 (via `g` = epoch‖seq), INV-16.

### Conflicts
- cf1 · Ledger row C4 text "10⁸–10⁹/day" vs the B2 design point 9.55×10⁹ attempts/day · designed for B2 (Q-23) · coordinator to amend the row text.
- cf2 · 14_B3 D1 digest "SHA-256(raw bytes)" vs 24_E1 "SHA-256(decoded body)" · C4 hands decoded bodies and follows E1's refinement · X2 to record it.
- cf3 · 13_B2 `obs_rows_per_day` counts successes + vendor rows only. D10 adds ≤ 1.91×10⁹/day small outcome rows without payload (N18) · worksheet delta.
- cf4 · 21_D1 OQ-D1-3 assumed a 50 MB PDF cap · C4 sets 64 MiB (F10) · D1 to adopt.

### Open questions
- oq1 TLS-invalid policy (q-candidate) · K3.
- oq2 Publish address ranges and rDNS (q-candidate) · K3, J2.
- oq3 C3 interface and CDN vs shared-hosting per-IP budgets (C3 absent) · X2.
- oq4 `g` for non-vbucket profiles (EU live fetch) · C6, B3.
- oq5 Measurements: latency, CPU/attempt, resumption, DNS hit rate, 304 rate, PDF/office bytes · K2, K4.
- oq6 Internet ingress transfer price not read · K4.

### Risks
- rk1 · `fetch_latency_s` at 2 s makes the fleet connection-bound (≈ 2.9×10⁵ connections) · measure early (REQ-C4-15).
- rk2 · CDN concentration causes per-destination port exhaustion or blanket challenges · source pools, monitoring, C3 policy (D11).
- rk3 · Web Bot Auth is a draft and may change its profile · a versioned signature profile in the identity registry (D4).
- rk4 · Pauses beyond the 7 s margin can still overshoot (bounded by permits) · K2 epoch-mismatch alarm (FD-2).

### Design inputs (dispositions)
- A6-015 → realised as D3 (epoch‖seq). A6-016 → D13. A6-017 → D10. A6-020/021 → D1. A6-022 → D2 (bound stated). A6-023 → D9, REQ-C4-12. A6-025 (conditional GET) → D8. A6-030/031 → C6/E1 (unchanged).
- DI for B2 (worksheet rows, proposed): `fetch_nodes_provisioned` = 15; `attempts_per_success` anchor 1.30 (E4, CC); `dns_qps_peak_worst` = 2.9×10⁵; `nat_cost_avoided_usd_month` = 9.6×10⁵; `outcome_rows_nopayload_per_day` ≤ 1.91×10⁹; `pdf_mean_bytes` (unmeasured).
