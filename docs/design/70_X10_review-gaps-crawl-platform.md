# 70_X10 — Review gaps in crawl and platform (O6): gateway topology, live-permit priority, the template before a first fetch, 429 signals beyond one host, capability URLs, fixture and drill ids, hook rows, an unknown package, the KE cursor cap, and the deferred capacity lines

**Stream:** X
**Ledger rows covered:** X10 (wave W6, round 2 of O6; rulings Q-44 and Q-45(g))
**Researched:** 2026-11-30
**Author:** X10 row worker (Claude Opus 5.5)
**Depends on notes:** `18_C4` (D1, D2, D13), `17_C3` (D5, D6, D8, D9), `15_C1` (D7, F15), `19_C5` (CT-C5-04), `21_D1` (CT-D1-03, CT-D1-06, F5), `20_C6` (via §IV.6), `23_D3` (N-1…N-8, §7.2, F4), `24_E1` (D8, D10), `28_E5` (§0, D11), `33_F5` (N17, D10), `41_H2` (§5.4), `44_H5` (§1.4), `49_I5` (§1.2, §1.3), `61_X4` (§5.5, CT-X4-3), `65_X6` (F2, F3, F4), ADR-003, ADR-004, ADR-007, ADR-059, ADR-076; the spec anchors named in each D-section; worksheet v3 (`docs/design/capacity/capacity_output.md`, price book v2); Appendix E and the group files under `docs/spec_src/_review/`.
**Confidence overall:** medium-high. Every gap gets a ruled answer with its rejected alternatives. Most answers are E5 design decisions built on the spec's own contracts and on worksheet v3 lines. Practice sources (E4) were read in this row where one exists. Three numbers are hypothetical until K2 measures them: the lite content-read latency, the CDN-detector thresholds and the per-tenant cursor default.

## Verdict

1. **Gateway topology (O5-crawl-3): every egress-gateway node is a crawl cell.** The cell count follows gateway CPU, not page-attempt CPU. That gives 42 single-node cells (39 active plus 3 spares, N+1 per zone) of about 105 vbuckets each, at about 56% CPU at peak. Each cell keeps `18_C4` D1's shape (one node, one epoch view, one gateway process). Host_key sub-sharding inside a cell would add a second fencing protocol, and no GCP shape read in `65_X6` fits about 530 vCPU per cell, so both are rejected (D1).
2. **Live permits at a saturated gateway (O5-crawl-6): yes to class priority.** User permits get strict priority for dispatch, a reserved slice of connection slots (about 280 per cell) and a CPU lane, up to a user ceiling of 10%. Background is shed first: new background permits stop at 85% gateway CPU or when the reserve is threatened. The ≈ 1–2% live share alone is a mean and protects nothing at saturation. K2 gets an L4 gateway-wait SLI, an alarm (user-class wait p99 > 100 ms for 5 min) and a page on any priority inversion (D2).
3. **The template before a first fetch (O5-crawl-5): predicted from the URL shape, used only above support and purity thresholds.** C5 keeps a small URL-shape index learned from fetched URLs. A never-fetched URL inherits a template only when its shape (or a backed-off shape) maps to one template with ≥ 20 observed URLs and ≥ 95% purity. Otherwise it goes static-first, as now. The first observation always stamps the true template, and mispredictions above 5% suspend the shape (D3).
4. **429s beyond one host (O5-crawl-9): per-host AIMD stays the control loop, plus a cell-local registrable-domain signal and a CDN-scoped detector that only freezes raises.** CDN rate limits are configured per customer zone and keyed on characteristics such as the client address (Cloudflare docs, F2). So a 429 normally speaks for one customer, never for the CDN. A network-wide cut would throttle unrelated customers, as `17_C3` D8 already argued for address budgets (D4).
5. **Near-duplicate lookups (O5-crawl-17)** get worksheet lines: about 43,866 lookups/s mean, 57,025 at peak and 1.14×10⁶ table probes/s at peak (≈ 29% of one storage-dense node's read IOPS). The Simhash feature weighting is ruled: unigrams minus a pinned stop-list, plus all bigrams, weighted by sublinear tf, with no idf (D5).
6. **Capability URLs (§IV.1.7.5): `cap-entropy@1` and `share-patterns@1`** are stated as versioned configuration. The estimator is a deterministic alphabet-times-length rule with a word gate and a Shannon gate. A prototype of the rule misses < 1% of 96-bit random tokens and ≤ 0.3% of 128-bit ones, and it fires on none of the fixture negatives. The pattern set covers signed-URL families (GCS V4, Azure SAS, AWS's legacy presigned form; F4–F6), OAuth codes (F7), JWS-shaped values, share-marker paths and token-named keys. Loosening needs review; tightening does not (D6).
7. **The embed-backlog drill (§V.3.9) is `D3-FD-11`,** registered in K2's catalogue CT-360 beside `I4-FD-6` (D7).
8. **Removal volume and purge rewrite (O5-end-to-end-9)** get worksheet lines. One finding: once the 3–6.5-day logical-delete lag is counted, the 20-day forced deadline binds on every T2 base segment. The planner shortens T2 base compaction intervals from ≈ 16 days to ≈ 13.5–15.3 days, which adds ≈ 0.6–2.3 TB/day per copy (1–4% of segment writes). That is small, but it is not "the exception" (D8).
9. **KE cursors (O5-ke-query-16):** each job may hold at most 4 open cursors. A tenant may hold at most 4 × its job-concurrency entitlement (200 at the default plan). An over-cap open returns the internal, retryable `CURSOR_LIMIT_REACHED` on CT-072. The public surface reuses `429 CONCURRENCY_LIMIT_REACHED` at job start only, per Q-44's parity reading (D9).
10. **Fixture ids (§XI.2.12) follow `<ROW>-FX-<n>`,** mirroring ADR-059's drill ids. `J2-FX-1` is the refusal fixture, `J2-FX-2` the SSRF set, `J2-FX-3` the seeded leak and `C1-FX-1` the capability-URL vectors (D10).
11. **Hook rows (O4-separation-7)** are written for F6, G2 and I5 in the register's own columns (D11).
12. **A package the catalogue lacks (O5-hybrid-20):** the package is never substituted, and no package filter or boost is applied. In `extended` only, a `PACKAGE_UNKNOWN` notice distinguishes "not in a fresh catalogue" from `CATALOGUE_STALE`. Unknown names reach a registry check only through the k ≥ 3 non-ZDR demand gate (D12).
13. **Lite budget (O5-hybrid-4):** `bud_lite_content` = 8 ms is a cache-only, memoised read stage with a 15 ms soft cap, and `bud_lite_fuse` = 1 ms applies DI-330. Lite's slack drops to 3 ms. T0 content is pinned in the content cache (8.94 TB of 22.4 TB per region). Slots that miss keep their fused rank (D13).
14. **QC-09 and code storage (O5-hybrid-21):** DI-394 and DI-395 become worksheet lines. The +33-GPU heavy rerank stays a rejected-alternative line (D14).
15. **Sweep:** one more Part VI deferral belongs here. The cold-class read fees (DI-235 and DI-236, which had no GCP rows) and the Snapshot crossover are re-derived on price book v2: ≈ $59k/month at 50 Snapshot QPS on Coldline, and a Coldline-to-Nearline crossover at ≈ 275 QPS, against ADR-007's 320 on price book v1 (D15). Every other deferral in Parts IV, V, VI and XI belongs to X9, X11, X12 or the coordinator (§4).

## 1. Scope, inputs and method

- **Read for every gap:** its Appendix E row (`docs/spec_src/94_appendix-E_review-dispositions.md` §E.3, §E.4), the group file that dispositioned it (`docs/spec_src/_review/g1.md`, `g2.md`, `g3.md`, `g4.md`, `g5.md`, `appendices.md`), the O4 or O5 finding text, the spec anchor (grep and sed ranges only), and the notes and ADRs the anchor cites.
- **Rulings applied:**
  - Q-5 as amended by Q-21: internals are first-principles, and Exa's mechanisms are non-normative comparison material (the reference-product notes).
  - Q-37: no personal data, repo-relative paths only.
  - Q-38: HLD v1 is the frame.
  - Q-43: GCP and price book v2; no EU.
  - Q-44: working defaults, and compat parity where the reference documents a behaviour.
  - Q-45(g): these GAPs go to O6.
- **Numbers.** Every quantity comes from worksheet v3 lines (`H:` ids) or is a stated derivation from them. The derived values here are this row's arithmetic for X13 to confirm. They are not worksheet values until X13 regenerates (ADR-054).
- **Not done:**
  - No Exa API calls (none were needed, and the brief grants none).
  - No spec, register, ledger or worksheet edits.
  - The Manku et al. PDF text could not be extracted (F9).
  - The AWS SigV4 query-auth page rendered only its title (F10).

## 2. Findings (sources read in this row)

### F1 — Criticality-ordered shedding: reject lower criticality first, and sooner under local overload

**Claim:** Google's SRE practice labels each request with one of four criticalities (`CRITICAL_PLUS`, `CRITICAL`, `SHEDDABLE_PLUS`, `SHEDDABLE`). A backend "will only reject requests of a given criticality if it's already rejecting all requests of all lower criticalities", and "When a task is itself overloaded, it will reject requests of lower criticalities sooner."
**Status:** VERIFIED
**Evidence class:** E4 (practice book)
**Evidence:** `https://sre.google/sre-book/handling-overload/` (chapter "Handling Overload", criticality section).
**Retrieved:** 2026-11-30T21:33:39Z
**Implication for the spec:** a user permit is the higher criticality, and background crawling is sheddable. The gateway should shed background before refusing any user permit (D2).
**Outline delta:** EXTENDS `18_C4` D13 (spool backpressure that sheds background first) to gateway CPU, connections and dispatch.

### F2 — CDN rate limits are per customer zone and keyed on request characteristics

**Claim:** Cloudflare rate-limiting rules are created per zone, and some Enterprise customers can also deploy account-level rulesets to multiple Enterprise zones. The counting characteristics are "IP" on the Free plan, up to "IP, IP with NAT support, Query, Host, Headers, Cookie, ASN, Country, Path, JA3/JA4 Fingerprint, JSON field value, Body, Form input value, Custom" with Advanced Rate Limiting. The page names no HTTP status code (it points to "error 1015 documentation").
**Status:** VERIFIED (scope and characteristics); the status code is UNVERIFIED here
**Evidence class:** E4 (vendor docs)
**Evidence:** `https://developers.cloudflare.com/waf/rate-limiting-rules/`.
**Retrieved:** 2026-11-30T21:33:39Z
**Implication for the spec:** a 429 from a CDN edge normally reflects one customer's zone rule, counted on our address or other characteristics. A zone can span every host of a registrable domain. So the host is too narrow a unit, and the CDN network is too wide (D4).
**Outline delta:** EXTENDS `17_C3` D6 ("we cannot know how the server counts us") with a zone-scope reading; CONFIRMS `17_C3` D8's CDN exemption.

### F3 — Capability URLs: unguessable identifiers, expiry, and robots listing of the path

**Claim:** "Capability URLs must be unique, but they should also avoid being guessable." "Good unique URLs include an unguessable unique identifier such as a UUID." The draft gives "no guidance on randomness, entropy, or minimum length". "Capability URLs should expire." "The path under which capability URLs are found should be listed within `robots.txt`."
**Status:** VERIFIED (re-fetch of `15_C1` F15's source)
**Evidence class:** E4 (W3C TAG First Public Working Draft, 2014)
**Evidence:** `https://www.w3.org/TR/capability-urls/` §5.1, §5.2.
**Retrieved:** 2026-11-30T21:33:39Z
**Implication for the spec:** no external entropy threshold exists to adopt, so 96 bits stays `15_C1` D7's ruled value. A UUIDv4 (122 random bits) must fire, and sequential integers must not (D6).
**Outline delta:** CONFIRMS `15_C1` F15.

### F4 — GCS V4 signed URLs: `X-Goog-*` query parameters, usable by anyone who holds them, ≤ 7 days

**Claim:** "Anyone in possession of the signed URL can use it while it's active, regardless of whether they have a valid account." A V4 signed URL carries `X-Goog-Algorithm`, `X-Goog-Credential`, `X-Goog-Date`, `X-Goog-Expires`, `X-Goog-SignedHeaders` and `X-Goog-Signature`. "The longest expiration value is 604800 seconds (7 days)."
**Status:** VERIFIED
**Evidence class:** E4 (vendor docs)
**Evidence:** `https://cloud.google.com/storage/docs/access-control/signed-urls`, which 301-redirects to `https://docs.cloud.google.com/storage/docs/access-control/signed-urls` (fetched).
**Retrieved:** 2026-11-30T21:33:39Z – 21:34:59Z
**Implication for the spec:** `X-Goog-Signature` and `X-Goog-Credential` are pattern keys in `share-patterns@1` (D6).
**Outline delta:** new input.

### F5 — Azure service SAS: the token is the query string, `sig` is an HMAC-SHA256 in Base64, and "anyone who obtains the SAS can use it"

**Claim:**
- "The SAS token is the query string that includes all the information that's required to authorize a request."
- `sig` is "a hash-based message authentication code (HMAC) that you compute over the string-to-sign and key by using the SHA256 algorithm, and then encode by using Base64 encoding".
- The other fields are `sv`, `sr`, `st`, `se`, `sp`, `sip`, `spr`, `si` and `ses`.
- "Because a SAS URI is a URL, anyone who obtains the SAS can use it, regardless of who originally created it."

**Status:** VERIFIED
**Evidence class:** E4 (vendor docs, updated 2026-11-03)
**Evidence:** `https://learn.microsoft.com/en-us/rest/api/storageservices/create-service-sas`.
**Retrieved:** 2026-11-30T21:33:39Z – 21:34:59Z
**Implication for the spec:** a `sig` key together with `se` or `sv` is a pattern in `share-patterns@1` (D6).
**Outline delta:** new input.

### F6 — S3 presigned URLs grant time-limited access, and the SDK example uses `AWSAccessKeyId`, `Signature` and `Expires`

**Claim:** "A presigned URL uses security credentials to grant time-limited permission to download objects." The maximum is 12 hours from the console and 7 days from the CLI. The Python example prints `…?AWSAccessKeyId=…&Signature=…&Expires=…`.
**Status:** VERIFIED (for the parameters shown on this page)
**Evidence class:** E4 (vendor docs)
**Evidence:** `https://docs.aws.amazon.com/AmazonS3/latest/userguide/ShareObjectPreSignedURL.html`.
**Retrieved:** 2026-11-30T21:33:39Z – 21:34:59Z
**Implication for the spec:** `Signature` together with `Expires`, and `AWSAccessKeyId`, are pattern keys. The SigV4 `X-Amz-*` names are not cited, because their page was inaccessible (F10). The generic rule "a key ending in `signature` or `-signature`" covers them anyway (D6).
**Outline delta:** new input.

### F7 — OAuth 2.0: authorization codes travel in the redirect URI's query; implicit-grant tokens in its fragment

**Claim:** In §4.1.2 the server delivers the code "by adding the following parameters to the query component of the redirection URI" (parameter `code`). "A maximum authorization code lifetime of 10 minutes is RECOMMENDED." In §4.2.2 the implicit-grant token is added "to the fragment component of the redirection URI".
**Status:** VERIFIED (first 100,000 characters of the RFC read; both sections fall inside them)
**Evidence class:** E4 (RFC 6749)
**Evidence:** `https://www.rfc-editor.org/rfc/rfc6749.txt`.
**Retrieved:** 2026-11-30T21:34:59Z
**Implication for the spec:** `code` and `access_token` are token-named keys. The heuristic runs on the URL as supplied, before normalisation drops the fragment, so a fragment token still sets `capability_risk` (D6).
**Outline delta:** new input.

### F8 — Secret scanners use per-alphabet entropy limits (4.5 for base64, 3.0 for hex) but do not define the measure

**Claim:** detect-secrets' `--base64-limit` "defaults to 4.5" and `--hex-limit` "defaults to 3.0" ("Value must be between 0.0 and 8.0"). The README does not describe how entropy is computed.
**Status:** VERIFIED (limits); the measure is UNVERIFIED
**Evidence class:** E4 (OSS docs)
**Evidence:** `https://raw.githubusercontent.com/Yelp/detect-secrets/master/README.md`.
**Retrieved:** 2026-11-30T21:33:39Z – 21:34:59Z
**Implication for the spec:** per-alphabet gating is established practice. A fixed per-character limit cannot be reused for short URL tokens, though: the empirical Shannon entropy of an n-character token is ≤ log₂ n, which is 4.46 bits at n = 22, below a 4.5 limit. `cap-entropy@1` therefore scales its gate by min(n, |alphabet|) (D6).
**Outline delta:** new input.

### F9 — Manku et al.'s feature and weight recipe: INACCESSIBLE as text in this row

**Claim:** —
**Status:** INACCESSIBLE. The fetch of `https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/33026.pdf` returned the PDF binary, about 154 KB of compressed streams. Neither the fetch tool nor the local environment could extract its text: no PDF text extractor is installed, and page rendering needs a missing renderer.
**Evidence class:** —
**Retrieved:** 2026-11-30T21:33:39Z
**Implication for the spec:** the Simhash weighting in D5 is an E5 decision. `23_D3` F4's earlier read of the paper (table method, k = 3) still stands.

### F10 — AWS SigV4 query-string authentication page: INACCESSIBLE

**Claim:** —
**Status:** INACCESSIBLE. `https://docs.aws.amazon.com/AmazonS3/latest/API/sigv4-query-string-auth.html` returned only the title "Amazon S3". No parameter names are cited from it.
**Retrieved:** 2026-11-30T21:33:39Z – 21:34:59Z

### F11 — A JWS compact token's first segment starts with `eyJ` when the header's first key starts with a letter (computed)

**Claim:** The Base64 of `{"` is `eyI=`, and of `{"alg":"HS256"}` is `eyJhbGciOiJIUzI1NiJ9`. The first three characters encode the first 18 bits, so any JSON object that starts `{"` followed by a byte in 0x40–0x7F begins `eyJ`.
**Status:** VERIFIED (computed in this row with a shell `base64`)
**Evidence class:** E5
**Retrieved:** 2026-11-30T21:34:59Z
**Implication for the spec:** the JWS-shape pattern `eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*` is a structural fact, not a vendor claim (D6).

## 3. Decisions

### D1 — Every egress-gateway node is a crawl cell: 42 single-node cells, sized by gateway CPU (O5-crawl-3)

**Gap.**
- §IV.4.7.4's "*GAP (open topology)*": `H:egress_gateway_nodes_provisioned` = 42 nodes for 15 cells, but `18_C4` D1 makes a cell one node with its gateway as a process on it.
- ADR-004 D3 adds subresource nodes "on top of" the page-attempt nodes, "the C4 cell layout unchanged".
- The same tension appears in §IV.0 rule 2, the §IV.4.3 rows and the §IV.4.10 design-point bullet.

**Decision.**
- **A crawl cell is one node and one gateway.** The number of cells equals the number of provisioned egress-gateway nodes: `crawl_cells_provisioned` = `H:egress_gateway_nodes_provisioned` = 42, which is 39 active cells plus 3 spares (N+1 per zone over 3 zones).
- **4,096 vbuckets over 39 active cells** is ≈ 105 vbuckets per cell, well above §IV.4.10's split floor of 16.
- **Each cell is unchanged from `18_C4` D1 and D2.** It owns whole vbuckets, runs the workbench slice, the C3 policy cache, the controller and the gateway (a separate process in its own network namespace), and holds its own session lease and per-vbucket epoch view. It admits every request for its hosts: background, robots, sitemaps, feeds, live, and render subresources whose top-level page it owns (REQ-C4-12).
- **`H:fetch_nodes` (12) and `H:gateway_subresource_nodes` (25) remain CPU-floor lines.** They are not cell counts. `H:fetch_nodes_provisioned` (15) is relabelled "page-attempt CPU floor with N+1 (not the cell count)".
- **Load per cell at peak.** Gateway CPU is (149,496 + 1,090 × 2.5) × 8 ms + 499,970 × 1.3 × 4 ms ≈ 3,818 busy vCPU ÷ 39 cells ≈ 98 vCPU, or ≈ 56% of a 176-vCPU node, at the worksheet's 0.6 target. Connections are ≈ 152,221 ÷ 39 ≈ 3,900 per cell, against the 20,000-connection node limit. The cell is CPU-bound, as the worksheet assumes.
- **v0 is unchanged:** one cell owns all 4,096 vbuckets.

**Source or reasoning.** E5 on `18_C4` D1 (cells own whole vbuckets; options (b) and (c)) and D2 (fencing per request on the vbucket epoch), worksheet v3 §3 lines, and `65_X6` F2 (the CPU shapes read). §IV.4.10 already names "cells scale out" as the growth path. This decision applies that path at the design point.

**Options considered.**
- (a) Host_key-sharded gateway nodes inside a cell: a controller node plus k gateway nodes, each with its own epoch view.
- (b) Larger cell nodes: keep 15 cells, each on a node about three times bigger.
- (c) Every gateway node is a cell (chosen).
- (d) Keep 15 cells and send subresources through a separate shared gateway pool.

**Why not the others.**
- **(a)** needs a second ownership level, host_key shard → gateway node, with its own epoch, lease and quiet period inside the cell. That is two fencing protocols where `18_C4` D2 has one. It also puts the controller → gateway permit RPC on the network at ≈ 1.5×10⁵/s, the cost `18_C4` D1 option (b) was rejected for. Once each gateway node commits its own outcomes and holds its own counters, it is a cell minus the scheduler, so (c) dominates (a).
- **(b)** fails on shapes. With 12 active cells each needs ≈ 318 busy vCPU, or ≈ 530 vCPU at the 0.6 target. The largest high-CPU shape read in `65_X6` F2 is c4-highcpu-192. The largest shape read at all, c3d-highmem-360, has 360 vCPU and costs $22.04/h, or $0.061 per vCPU-hour against $0.043 for c3-highcpu-176, and it still does not fit. (b) also makes each node loss cost 1/12 of the crawl instead of 1/39, and makes spares 20% of the fleet instead of 7%.
- **(d)** breaks REQ-C4-12 (subresources go through the owning cell's gateway) and `17_C3` D9's first-party render-view accounting, which records every first-party subresource request in the host's window counters. HD-11's "one per-host load account" would then need a cross-pool counter.

**Invariant.** INV-31 (fenced, per-request, single-gateway egress), refined as INV-X10-a: one cell is one node, so every request for a host is admitted by one gateway process on the node that holds the vbucket's epoch view. INV-165 and INV-6 are unchanged.

**Failure mode.** A mega-domain overloads one cell sooner, because the median per-cell load is 3.25× lower.
- *Detect:* C4-FD-11's skew alarm. Per-cell attempts above 2× the median now means ≈ 5.9k attempts/s instead of ≈ 19k/s.
- *Recover:* C1 D4's salted sub-partitions with a cross-cell domain lease, as before.
- *Side effects:* third-party subresource hosts see connections from 39 cells instead of 12, so there are more TLS handshakes. ADR-004's revisit trigger (gateway CPU > 6 ms per subresource request) watches this. The per-zone resolver tier (`18_C4` D7) absorbs the duplicate DNS lookups.

**Drill or metric that keeps it honest.**
- A topology lint (REQ-X10-01): `crawl_cells_provisioned = egress_gateway_nodes_provisioned`, and every vbucket assigned to exactly one live node.
- Per-cell gateway CPU at peak against `cpu_util`.
- The existing C4 hook scenario (a zombie cell after reassignment, §XV.3), run with ≥ 3 cells.
- Deferred attempts per node loss fall from ≈ 3.2×10⁵ (`18_C4` N17) to ≈ 9.7×10⁴ (114,997 ÷ 39 × 33 s), and K2's handover report checks this.

**Implication for the spec.** §IV.0 rule 2 reads "the cell's egress gateway (one cell = one node)". The §IV.4.3 gateway row changes to "42 cells = 42 gateway nodes (39 active + 3 spares); `H:fetch_nodes` and `H:gateway_subresource_nodes` are CPU floors". The §IV.4.7.4 GAP paragraph is replaced by this decision. The §IV.4.10 design point becomes "42 single-node cells across 3 zones". Each cell's spool shrinks to ≈ 163 GB (84.6 Gbit/s ÷ 39 × 600 s), and its recent-live tier to ≈ 0.5 GB.
**Outline delta:** REFINES `18_C4` D1 (sizing rule); CORRECTS ADR-004 D3 ("cell layout unchanged" → the cell count follows the gateway node count); CONFIRMS §IV.4.10's scale-out path.

### D2 — User permits get class priority at the gateway; background is shed first; K2 watches L4's gateway wait (O5-crawl-6)

**Gap.** §IV.6.7.4's GAP: nothing gives user permits priority for gateway CPU, connections or dispatch when background saturates them, and no K2 alarm watches lane L4 against background load.

**Decision.** At each cell's gateway, two classes exist: `user` (`user_page`, `user_subpage`) and `background` (page, robots, sitemap, feed, and render subresources of background renders).
1. **Dispatch.** Admitted permits wait in two queues. The `user` queue is served first, with strict priority up to the user ceiling (item 4). Fairness across teams stays upstream, in host user queues with DRR (§IV.6.7.4).
2. **Connections.** `user_conn_reserve` slots per cell are reserved: ⌈2 × `H:live_fetch_concurrency_peak` ÷ cells⌉ = ⌈2 × 5,450 ÷ 39⌉ = 280 (1.4% of the 20,000-connection limit). Background may never take a reserved slot. User traffic may use free background slots.
3. **CPU.** User-class requests run on a priority lane of the gateway's worker pool. When gateway CPU passes `gateway_bg_stop_cpu` = 0.85, the controller stops minting background permits. It resumes at `gateway_bg_resume_cpu` = 0.75. This is the same mechanism as the 90% spool stop (`18_C4` D13). In-flight background requests are never aborted, because a sent request has already loaded the origin.
4. **User ceiling.** The user class may use at most `user_class_ceiling` = 10% of a cell's gateway CPU and connection slots. That is ≈ 5× the ≈ 1.8% peak live share of page attempts (2,725 ÷ 152,221). Above the ceiling, user permits queue among themselves, and C6 sheds in the D11 order (§IV.6.7.4). So a user surge cannot starve background.
5. **The host level is unchanged.** It keeps the reserved user token (`17_C3` D5; ADR-005 D3).

The K2 SLI is `gateway_wait_ms{class, cell}`, the time from gateway admission to the first byte sent. The **alarm** fires when user-class p99 > `gateway_user_wait_p99_alarm_ms` = 100 ms for 5 minutes on any cell (1% of the default `T` = 10 s). A **page** fires on any *priority inversion*: a user permit refused or expired at a gateway while that gateway admitted a background permit in the same 10 s window. C6's admission-time deadline prediction (§IV.6.7.2) reads the user-class gateway wait as an input.

**Source or reasoning.**
- **F1 (E4):** shed lower criticality first, and sooner under local overload.
- **Internal consistency:** the host-level reserve token (`17_C3` D5) and spool backpressure (`18_C4` D13) already put "user first, background sheds first" in two places. This extends the rule to the gateway's three shared resources.
- **The arithmetic (E5):** the user class is ≈ 0.34% of all gateway requests at peak, subresources included (2,725 ÷ 802,181), so priority costs background almost nothing.

**Options considered.**
- (a) Rely on the ≈ 1% mean share ("deliberately not").
- (b) A separate user-fetch gateway fleet.
- (c) Weighted fair queueing between the classes.
- (d) Strict priority with a ceiling, plus background-first shedding (chosen).

**Why not the others.**
- **(a)** A mean share says nothing about saturation. When background saturates a cell, a FIFO gateway queues the 1–2% user traffic behind it, and `T` = 10 s live fetches miss their deadline. That happens exactly when the crawl is busiest.
- **(b)** breaks INV-31's single gateway per host and HD-11's single per-host account. It would need the cross-gateway counter that `18_C4` D1 rejected.
- **(c)** works, but needs a weight that is tuned on nothing. With the user class bounded upstream (team quotas, the regional concurrency limit) and by the 10% ceiling, strict priority is simpler and gives the same protection.

**Invariant.** INV-X10-b (proposed): no priority inversion at a gateway. A user permit is never refused or left to expire while a background permit is admitted by the same gateway in the same window. INV-165 and INV-6 are unchanged.

**Failure mode.** A user surge, such as a viral URL across many teams, reaches the ceiling.
- *Effect:* user permits queue, C6 sheds subpages first, then the D11 order. Background keeps ≥ 90%.
- *Detect:* user-class share at ceiling, and the L4 SLI.
- *Recover:* the regional concurrency limit (§IV.6.7.4).

**Drill or metric that keeps it honest.** New drill **C6-FD-13**:
- *Scenario:* saturate one cell's gateway with background work at 1.3× peak while live fetches run at peak.
- *Pass:* user-class gateway wait p99 ≤ 100 ms; background permit minting stops at 85% CPU; zero priority inversions; and L4 p99 (`t_req` → `t_fetch`) within `T`.

Metrics: `gateway_wait_ms{class}`, `bg_mint_paused{reason ∈ cpu, conn_reserve, spool}`, `priority_inversions`.

**Implication for the spec.** The §IV.6.7.4 GAP is replaced by this rule. §IV.4.6 step 4 gains "class priority and the connection reserve". The drill goes in §IV.6.9 and the SLI and alarm in §IV.6.11. Lane L4's SLI row in K2's registry gains the gateway component.
**Outline delta:** EXTENDS `18_C4` D13 and `17_C3` D5; NEW INV-X10-b.

### D3 — A never-fetched URL gets a predicted template from its URL shape, only above support and purity thresholds (O5-crawl-5)

**Gap.** §IV.5.5's GAP: no note states how a never-fetched URL is assigned a template before its first fetch, which REQ-C5-01's `render_policy = always` render-direct path needs.

**Decision.**
- **URL shape.** `url_shape@1(url)` = (`host_key`, path depth, first path segment as a lowercased literal ≤ 32 characters, a class for each later segment, the sorted set of query keys with values dropped, the file extension). The segment classes are `num`, `hex`, `uuid`, `slug`, `word` and `token` (≥ 64 bits by `cap-entropy@1`, D6), plus `other`.
- **Index.** C5's policy job (the single writer of CT-C5-04) maintains **`TemplateShapeIndex`** (CT-X10-1): `(host_key, shape_key, level) → {template_id: count}`. It is learned from fetched URLs through CT-111/CT-D1-03 `host_template_id`, partitioned by vbucket, and holds ≈ 3×10⁶ rows of ≈ 48 B (≈ 144 MB fleet-wide; hypothetical, at ≈ 3 shapes per active host template, §IV.5.5's ≈ 10⁶ rows).
- **Prediction, with back-off.** Level 1 is the exact shape, level 2 is `(host_key, first segment)` and level 3 is `host_key`. A level predicts a template only when its support is ≥ `template_pred_support_min` = 20 fetched URLs and its purity (the top template's share) is ≥ `template_pred_purity_min` = 0.95. Otherwise the URL has no template, and REQ-C5-01's static-first path applies, as in the interim rule.
- **Use.** Only C5's render decision, C6's live escalation and C2's render-share planning read `template_id_pred`. A URL is rendered directly only when the predicted template's policy is `always`. D1 never uses a prediction: it derives `host_template_id` after the fetch, and the first observation always stamps the true template (CT-D1-06).
- **Misprediction guard.** A first observation whose template differs from the prediction increments `template_pred_miss{host_key, shape}`. A shape whose miss rate over its last 100 predictions exceeds `template_pred_miss_max` = 0.05 is suspended for 7 days and must then re-qualify on support and purity.

**Source or reasoning.** E5. Templates are clusters by subdomain and structure, derived after fetch (`21_D1` F5, CT-D1-06). Before a fetch, only the URL is known. Within one host, URL shape is the cheapest deterministic predictor of the page's structure. The thresholds trade a static attempt saved against a wasted render (≈ 47 subresource attempts, `H:subresource_attempts_per_s` ÷ `H:render_per_s`). That is why purity must be high.

**Options considered.**
- (a) No template before a first fetch: static-first for every new URL (the interim rule).
- (b) Inherit the template of the linking page.
- (c) Host-level policy only: render every new URL on a host with any `always` template.
- (d) URL-shape prediction with back-off and thresholds (chosen).

**Why not the others.**
- **(a)** wastes one static attempt per new URL on `always` templates, charged to the host budget, and adds a render hop to LD2's fast path. It stays as the fallback.
- **(b)** is wrong by construction: links cross templates (an article links to a category page).
- **(c)** over-renders hosts that mix SPA and static sections. That is the ≈ 47× subresource cost on pages that did not need a render.

**Invariant.** INV-X10-c (proposed): a predicted template never feeds extraction. It authorizes a render-direct navigation only above the support and purity thresholds, and the first observation overwrites it. REQ-C5-01's audit still holds, because the render-direct navigation is committed as the static observation.

**Failure mode.** A site redesign flips a shape's template, for example from SPA to server-rendered.
- *Effect:* mispredicted renders cost subresource attempts until the guard trips.
- *Detect and recover:* the miss rate per shape, suspension, and re-learning from new observations.

**Drill or metric that keeps it honest.**
- New drill **C5-FD-12**, a template-flip storm: on a GC-0 host whose shape flips at t₀, the guard suspends the shape within 100 predictions, and no D1 output references a predicted template.
- Metrics: `template_pred_hit_rate`, `render_direct_share_new_urls`, and static attempts saved per day.

**Implication for the spec.** The §IV.5.5 `template_id` GAP is replaced by this rule. CT-111's fields are as stated there. CT-X10-1 joins the §III.15 map (owner C5). REQ-X10-04 goes in §IV.5.2.
**Outline delta:** EXTENDS `19_C5` CT-C5-04 (a pre-fetch lookup beside the policy table); answers O5-crawl-5's "for example via C1's per-host pattern table" with a C5-owned index, because C5 already writes the policy table.

### D4 — 429s beyond one host: a cell-local registrable-domain signal and a CDN-scoped detector that only freezes raises (O5-crawl-9)

**Gap.** The §IV.3.8 trade-off row ("A per-network 429 signal for CDN anycast: not in the design … open question").

**Decision.**
1. **Per-host AIMD stays the control loop.** It keeps the gateway reflex (pause until `Retry-After`, halve) and C3's reconcile (§IV.3.7.3). `blocked` stays reserved for 403 bursts, challenges and 402.
2. **A registrable-domain signal, local to the cell.** When ≥ `domain_429_hosts_min` = 3 distinct hosts of one registrable domain receive a 429 or 503 in one CT-093 10 s window, C3 halves `cap_rate` for every host of that domain active in the window. Each host still pauses only on its own `Retry-After`. All hosts of a registrable domain share one vbucket, so this needs no lease and no cross-cell state. The exception is a salted mega-domain spread across cells (C1 D4); its signal rides the cross-cell domain lease that the salting already requires (§IV.4.7.2). It is `17_C3` D6's "group signal" with the domain as an implicit group.
3. **A CDN-scoped detector that never cuts.** K2 aggregates CT-093 windows by `(cdn_network, identity)`. CT-093 gains a `cdn_network` field, taken from the pinned address's ASN through C3's `cdn_networks` artefact. The detector trips when the 429 share across ≥ `cdn_429_domains_min` = 20 distinct registrable domains on one network over 10 minutes exceeds `cdn_429_baseline_mult` = 3× its 7-day baseline, and is ≥ 1%. Its only actions are lower-only or neutral:
   - a `raise_frozen{cdn_network}` flag on the HostPolicy of hosts on that network, valid for `cdn_raise_freeze_h` = 1 h and renewed while the condition holds, so AIMD may not raise any of them;
   - a K2 alarm;
   - a K3 outreach item, such as the CDN's verified-bot programme.

   It never cuts rates across the network and never changes identity, address or fingerprint (INV-37).

**Source or reasoning.** F2 (E4): CDN rate limits are per zone, configured by the customer and counted on characteristics such as the client address. So a CDN's 429 normally speaks for one customer, whose zone usually spans one registrable domain (hence item 2). A CDN-wide throttle of a bot identity would show up as correlated 429s across many unrelated domains, and that pattern is what item 3 detects. A network-wide cut would throttle "a large share of the web" for one customer's rule. That is `17_C3` D8's argument against CDN address budgets, which is why item 3 only freezes raises.

**Options considered.**
- (a) Per-host AIMD only.
- (b) A CDN-scoped group budget under AIMD, leased like the shared-hosting groups.
- (c) An address-scoped 429 signal.
- (d) The chosen trio: per-host control, a domain signal and a CDN detector that only freezes raises.

**Why not the others.**
- **(a)** misses a zone limit counted across many subdomains: each subdomain halves only after its own 429. It is also silent on a CDN-wide throttle.
- **(b)** halves unrelated customers on one customer's rule, and puts a lease on the hot path of a third of the web (`17_C3` D8, `18_C4` F13).
- **(c)** is meaningless on anycast, where one address fronts many customers.

**Invariant.** INV-168 (monotone-down signals) is extended as INV-X10-d: domain and CDN signals only lower or freeze, and only C3's additive step raises.

**Failure mode.**
- *The detector's baseline drifts upward during a long CDN campaign against crawlers.* Detect it with the absolute ≥ 1% floor. K3 reviews any freeze held longer than 24 h.
- *A false domain trigger on a host that shares a 503 burst.* Halving is reversible through AIMD's additive raise.

**Drill or metric that keeps it honest.** New drill **C3-FD-13**:
- (a) A GC-0 zone rule counting five subdomains: all five halve within one window.
- (b) A simulated CDN throttle across 25 fixture domains: raises are frozen, an alarm fires, there are no cuts beyond the per-host reflexes and no identity change.

Metrics: `domain_429_signals`, `cdn_raise_freezes{network}`, and freeze hours.

**Implication for the spec.** The §IV.3.8 row becomes two rows: "domain signal (chosen)" and "CDN-scoped group budget (rejected: throttles unrelated customers)". §IV.3.7.3 gains the domain signal, and §IV.3.7.4 the detector.
**Outline delta:** EXTENDS `17_C3` D6 (group signals) and D8 (the CDN exemption kept); NEW CT-093 field `cdn_network`.

### D5 — Near-duplicate lookup lines and the Simhash feature weighting (O5-crawl-17)

**Gap.** The §V.3.3 coordinator item ("the near-dup lookup rate … has no worksheet line"), and the §V.3.5 GAP (the Simhash weighting is not stated). The table sharding GAP was explicitly sent to REQ-D3-06's S8 ticket, and that deferral stands as a named owner, not a GAP.

**Decision.**
- **Lookups.** One near-dup lookup per new or materially changed document: `near_dup_lookups_per_s` = `H:new_or_changed_per_day` ÷ 86,400 = 43,866/s. Cosmetic refreshes keep their cluster (`23_D3` N-4).
  - At peak, × `H:fetch_peak_factor` = 57,025/s.
  - Each lookup probes the 20 tables, so probes at peak are 1.14×10⁶/s. That is ≈ 29% of one storage-dense node's read IOPS (z4m-highmem-48: 3.9×10⁶, `65_X6` F3), or ≈ 15% per replica across `H:dup_state_replicas` = 2.
- **Inserts.** Each admitted or materially changed document writes 20 table entries: (`new_admits_per_day` + `changed_per_day`) × 20 ÷ 86,400 ≈ 4.14×10⁵ entries/s, batched into the sorted tables.
- **Simhash features (`features@v` in CT-D3-07).**
  - Tokens come from the main-text projection after NFKC normalisation and case folding, with D1's tokenizer.
  - Unigrams exclude a pinned per-language stop-list.
  - Bigrams keep every token.
  - Weight w(f) = 1 + ln tf(f), with no idf.
  - Features are hashed to 64 bits with a fixed seed.

**Source or reasoning.**
- `23_D3` N-4 and N-7 for the method; worksheet v3 for the values.
- *Why no idf:* idf ties every fingerprint to corpus statistics, so a statistics refresh would change fingerprints and break INV-2's replayability, unless a global idf table of ≈ 10⁷ terms were pinned into the definition digest.
- *Why the unigram stop-list:* without it, frequent function words with similar tf push the same bits across unrelated documents, which inflates false candidates. MinHash verification removes those, at a cost.
- Manku et al.'s own recipe could not be read as text in this row (F9), so this is E5.

**Options considered.**
- (a) Unweighted features.
- (b) tf·idf with pinned statistics.
- (c) Sublinear tf with no idf and a unigram stop-list (chosen).

**Why not the others.**
- **(a)** lets one repeated boilerplate token dominate nothing and everything equally, and loses the signal that repeated content words carry.
- **(b)** adds a ≈ 10⁷-term artefact to every fingerprint's definition. A statistics change then forces a full re-fingerprint (10¹¹ documents).

**Invariant.** INV-2 (fingerprints are derived artifacts of a pinned definition).
**Failure mode.** Recall loss on heavily templated hosts. That is the existing switch to MinHash-LSH for those host classes (§V.3.7.1).
**Drill or metric that keeps it honest.** `nd_lookup_ms`, D3-FD-10 (index replica loss) and the K1 near-dup slice. The new lines let K2 alarm when measured probes exceed 1.2× `near_dup_probes_peak`.
**Implication for the spec.** §V.3.3's coordinator-item sentence cites the new `H:` lines. The §V.3.5 weighting GAP is replaced by the feature definition. The sharding sentence names REQ-D3-06's S8 ticket as owner, without a GAP label.
**Outline delta:** EXTENDS `23_D3` §4 (the weighting, which that note left unstated).

### D6 — Capability-URL configuration: `cap-entropy@1` and `share-patterns@1` (§IV.1.7.5 marker)

**Gap.** §IV.1.7.5: `15_C1` D7 names "known share-link patterns" without listing them and states no entropy estimator. The pattern list and the estimator are versioned configuration that ships with the fixture set, and REQ-K3-33 reads the same list.

**Decision.** One versioned artefact, **`CapabilityHeuristic@v`** (CT-X10-2; owner C1, reviewer K3), holds the estimator and the pattern set. C1's D7 gate and REQ-K3-33 read the same version. The heuristic runs on the URL as supplied, fragment included, before normalisation.

**Estimator `cap-entropy@1`** (deterministic; the result is a bit count per URL, and the URL fires at ≥ `cap_entropy_bits_min` = 96, `15_C1` D7):
1. **Tokens.** Every path segment and every query and fragment value, percent-decoded once. A trailing file extension of ≤ 5 alphanumerics is dropped from the last segment. Query keys are not tokens; the pattern set matches them.
2. **UUIDs.** A canonical UUID (8-4-4-4-12 hex) scores by version: v4 → 122 bits, v7 → 74, other versions → 0. They are time-, name- or node-derived.
3. **Pieces.** Split each token at characters outside `[A-Za-z0-9_-]`. If a piece splits at `-` or `_` into ≥ 2 word-like sub-pieces and those make up at least half of the sub-pieces, the sub-pieces are scored separately: it is a slug. Word-like means `[A-Z]?[a-z]{2,}`, `[A-Z]{2,5}` or all digits. Otherwise the piece is scored whole, so base64url and UUID-like tokens keep their separators.
4. **Score a piece of length n:**
   - all digits → 0 bits unless n ≥ 29, then n × log₂10;
   - letters only, with uppercase ≤ n/3 (a word or CamelCase), or all-uppercase with n ≤ 8 → 0 bits;
   - otherwise take the smallest alphabet A that contains the piece: hex (16; it must mix digits and letters), base36 (one case plus digits), base62, base64url. A mixed-case alphanumeric piece is credited 64, conservatively;
   - **Shannon gate:** if the piece's empirical Shannon entropy is < 0.70 × log₂ min(n, |A|), it scores 0 bits (`aaaa…1`). Otherwise it scores n × log₂|A|.
5. **URL score.** The URL's score is the maximum over its pieces. Pieces are never summed, because summing makes long slugs fire.

**Patterns `share-patterns@1`** (any match fires):

| id | Match | Source |
|---|---|---|
| SP-1 signed-URL keys | a query key, case-insensitive, equal to `x-goog-signature`, `x-goog-credential`, `sig` (with `se` or `sv` present), `signature` (with `expires` or `awsaccesskeyid` present), or ending in `-signature` | F4, F5, F6 (E4); the generic suffix rule is E5 |
| SP-2 OAuth artefacts | key `code` in a query that also carries `state`, or key `access_token`, `id_token` or `refresh_token` anywhere (query or fragment) | F7 (E4) |
| SP-3 JWS-shaped value | any token matching `eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*` | F11 (E5, computed) |
| SP-4 token-named keys | key ∈ {`token`, `auth`, `auth_token`, `key`, `apikey`, `api_key`, `secret`, `password`, `pwd`, `passwd`, `session`, `sessionid`, `sid`, `invite`, `invite_code`, `share_token`, `otp`, `reset_token`, `login_token`, `magic`} with a value scoring ≥ `cap_entropy_bits_key_min` = 32 bits | E5 (the key name already signals a secret) |
| SP-5 share-marker paths | a path segment ∈ {`s`, `share`, `shared`, `sharing`, `invite`, `join`, `d`, `f`, `file`, `folder`, `view`, `preview`, `dl`, `download`, `reset`, `verify`, `confirm`, `activate`, `unsubscribe`, `magic`, `login`, `auth`, `callback`, `oauth`} followed later in the path by a piece scoring ≥ `cap_entropy_bits_marker_min` = 64 bits | E5 |

Product-specific share-link shapes for named document or file-sharing services are **not** listed, because none was read in this row. They enter through the update rule.

**Update rule.**
- **Monotone-safe changes need no review:** adding a pattern, or lowering a threshold, makes the heuristic fire more.
- **Changes in the other direction need K3 review and a fixture update:** removing a pattern, or raising a threshold.
- **Incidents:** every C1-FD-7 incident (an owner removes a capability URL admitted through demand) adds a pattern and a fixture vector within 7 days.
- **Re-scoring:** a version change re-scores `capability_risk` on `demand_only` registry rows (`15_C1` D7's re-score path).

**Measured on a prototype of this rule in this row** (not committed; reproducible from the text above; 20,000 random tokens per row, two seeds):
- *Misses at 96 bits:* 0.6–0.7% for 16-character base64url and 0.02% for 24-character hex.
- *Misses at ≥ 128 bits:* ≤ 0.3% for 22-character base64url, 32-character hex, 22-character base62 and 25-character base36.
- *Negatives that do not fire:* numeric ids, slugs (including year digits), a 7-character hex id, UTM parameters, CamelCase titles, UUIDv7, image filenames such as `IMG_20231105_123456`, ISBNs, SKUs, version paths and 11-character video ids (66 bits).
- *Accepted false positives:* 24-hex ObjectIds and 40-hex commit hashes fire. A false positive only withholds demand-only admission; the URL can still enter through `link`, `sitemap` or `feed`.

**Source or reasoning.**
- F3: unguessable identifiers, UUIDs; no entropy number exists to adopt.
- F4–F7: the signed-URL and OAuth parameter names.
- F8: per-alphabet entropy gating is established practice, but fixed per-character limits do not fit short tokens.
- The asymmetry of costs: a miss is a cross-tenant disclosure (INV-147), and a false positive is a delayed admission.

**Options considered.**
- (a) Shannon entropy per character with a fixed limit (secret-scanner style).
- (b) Length × alphabet with no gates.
- (c) Length × alphabet with word, slug and Shannon gates, plus a pattern set (chosen).
- (d) A learned classifier.

**Why not the others.**
- **(a)** is capped by log₂ n, so a 22-character 128-bit token can never reach 4.5 bits per character (F8).
- **(b)** fires on every long slug and CamelCase title.
- **(d)** is ruled out by HD-9, and it is unauditable.

**Invariant.** INV-147 (tenant confinement) and INV-4. Proposed INV-X10-e: `CapabilityHeuristic@v` changes only toward firing more without K3 review.

**Failure mode.** A new share-link product whose tokens score below 96 bits, for example short tokens behind a share marker. SP-5's 64-bit marker rule catches some of these. The rest surface as C1-FD-7 incidents and enter the pattern set.

**Drill or metric that keeps it honest.**
- Fixture `C1-FX-1` (D10): REQ-C1-13's positives and negatives, plus one vector per pattern id and the prototype's random-token sets at fixed seeds.
- A K1 report of the firing share on a GC-2 URL sample (reported, not gated).
- The C1-FD-7 incident count.

**Implication for the spec.** The §IV.1.7.5 GAP is replaced by this specification, as configuration with ids. REQ-X10-08 goes in §IV.1.2. REQ-K3-33's text is unchanged; it reads CT-X10-2.
**Outline delta:** EXTENDS `15_C1` D7 (the heuristic made concrete); CONFIRMS `15_C1` F15.

### D7 — The embed-backlog drill is `D3-FD-11` in CT-360 (§V.3.9 marker)

**Gap.** §V.3.9: the embed-backlog drill named by REQ-D3-22's acceptance has no `23_D3` FD id, and the id is for K2's catalogue (§XII.2) to assign.
**Decision.**
- The drill is **`D3-FD-11`**. It is D3's drill, so it takes the next free number in D3's bank under ADR-059's global form `<ROW>-FD-<n>`.
- It is registered in CT-360 beside `I4-FD-6`, the precedent for a non-K2 drill in K2's catalogue (§XII.2.9).
- Fault: the embedding queue backs up after a pool outage. Detection: embedding queue age against budget. Recovery: θ_served rises, admission slows, and the queue stays bounded. INV-6.
- Cadence: monthly in staging, per K2's continuous-drill class.

**Source or reasoning.** ADR-059 item 6 (global drill ids; non-K2 drills enter CT-360 under their row prefix). No `D3-FD-11` exists anywhere in `docs/` (checked).
**Options considered:** `K2-FD-15` (rejected: K2-n ids are K2's own drills, and this one is D3's mechanism); leaving it unnumbered (rejected: REQ-D3-22's acceptance must name an id, REQ-K2-29).
**Invariant.** INV-6. **Failure mode:** none new. **Metric:** embedding queue age against `bud_l1_*` (§V.3.11).
**Implication for the spec.** The §V.3.9 row id becomes `D3-FD-11`, and the GAP sentence is deleted. REQ-D3-22's *Traces to* names `D3-FD-11`. §XII.2.9's "CT-360 also holds …" sentence adds `D3-FD-11`.
**Outline delta:** CONFIRMS ADR-059 item 6.

### D8 — Removal volume and purge rewrite: worksheet lines, and the deadline binds every T2 base segment (O5-end-to-end-9)

**Gap.** §VI.5.3: removal figures are note values, because DI-272…276 are unapplied, and the worksheet has no removal-volume or purge-rewrite line.

**Decision.** X13 applies DI-272…276 as assumptions and adds the derived lines in the capacity table. The numbers from this row's arithmetic on worksheet v3:
- **Volume.** 10⁶ removed URLs a month (hypothetical, DI-273) is ≈ 1.15×10⁵ per 3.5-day cycle and ≈ 2.3×10⁵ a week. A T2 base segment holds 37 GB ÷ `H:ram_per_doc_t2` 234.6 B ≈ 1.58×10⁸ documents, so each segment takes ≈ 363 removals a week. P(touched) ≈ 1, as `28_E5` §0 says.
- **Deadline.** D_force = `rm2_days` 30 − pin horizon 7 − GC delay 2 − verify 1 = 20 days.
  - Natural compaction takes 0.15 ÷ `t2_dead_growth_per_day` 0.0094 ≈ 15.96 days for T2 base segments, and 0.3 ÷ 0.018 ≈ 16.7 days for `docs` fragments.
  - The logical-delete lag (the wait for the next cycle, plus ≤ 3 days to rewrite packs) is 4.75 days on average and 6.5 at worst.
  - A segment's oldest unpurged removal therefore forces its next compaction ≤ 20 − lag after the previous one. With removals arriving continuously (≈ 52 per segment per day), the **effective T2 base compaction interval is min(15.96, 20 − lag) ≈ 13.5–15.25 days for every segment**.
- **Purge-rewrite load.** The extra rewrite is (`H:ram_tier_t2` + `H:ssd_tier_t2`) × (1 ÷ interval − 1 ÷ 15.96) ≈ **0.59 TB/day per copy at the mean lag, and 2.33 TB/day at the worst**. That is 1.0–4.1% of `H:seg_written_bytes_per_day` (56.8 TB/day).
- **Pack rewrites** (`24_E1` D10): at ≈ 10 observation records per removed URL (`24_E1` D10's 10⁷ records ÷ `28_E5`'s 10⁶ URLs), at most 10⁷ packs × 64 MiB ≈ 671 TB/month are copied server-side. That is an upper bound, one pack per record.
- **The rejected alternative, corrected.** Forcing every touched segment each cycle rewrites the whole index image: `H:served_docs` × `H:index_bytes_per_doc_avg` = 237.6 TB per copy per 3.5 days ≈ **67.9 TB/day**. `28_E5` §0's ≈ 33.7 TB/day is the once-a-week figure, which does not match D11's twice-weekly cycle (CF-X10-1). The correction strengthens the rejection.

**Source or reasoning.** E5 on `28_E5` §0 and D11, `24_E1` D10, DI-272…276, and worksheet v3.

**Options considered.**
- (a) Keep the note values.
- (b) Lines for volume only.
- (c) Volume, deadline, interval and rewrite lines, with mean and worst lag as bounds (chosen).

**Why not the others.** (a) and (b) hide that the deadline binds. The planner then needs headroom that no line sizes.

**Invariant.** INV-4, and `28_E5`'s note-local INV-E5-d.
**Failure mode.** Merge admission paused under RAM pressure (G5 FD-13) makes intervals slip past 20 − lag. The forced deadline is absolute, and the extra bytes above are the headroom to reserve.

**Drill or metric that keeps it honest.**
- K2 reports the advanced-compaction share and bytes per cycle.
- An alarm fires when purge-advanced rewrite bytes exceed 10% of `seg_written_bytes_per_day`, or when any purge passes D_force − 1 day without a scheduled compaction.
- The existing canary purges (DI-275) verify the receipts.

**Implication for the spec.** §VI.5.3's removal sentence cites the new `H:` lines. The "forced compactions are the exception" wording in §VI.5.7 becomes "T2 base compactions are advanced to ≈ 13.5–15.3 days by purge deadlines; the cost is `H:purge_extra_rewrite_bytes_*`". REQ-X10-09 goes in §VI.5.2.
**Outline delta:** CORRECTS `28_E5` §0 (33.7 → 67.9 TB/day for per-cycle forcing) and REFINES `28_E5` D11 (natural riding plus deadline-advanced intervals).

### D9 — KE cursors: a per-job cap of 4, a per-tenant cap of 4 × the team's job concurrency, an internal retryable refusal, and the public code reused (O5-ke-query-16)

**Gap.** §XI.1.7 DD1's GAP: no note sets the per-tenant cap value or its refusal code.

**Decision.**
1. **Per job.** At most `ke_cursors_per_job_max` = 4 open CT-072 cursors per job. `33_F5` N17's planning value becomes an enforced cap.
2. **Per tenant.** At most `ke_cursors_per_tenant_max` = `ke_cursors_per_job_max` × the team's concurrency entitlement summed over the job kinds that open cursors: Agent active runs, Websets `maxConcurrent` and Agent Monitor runs. At the default plan, with Agent active runs at 50 (§I.3.4), that is **200**.
   - *What counts:* cursors the router holds state for. These are frozen ranked lists in the cursor store, and timestamp-pinned cursors, which enter `K_floor`. A keyset cursor that is only a MAC'd token holds nothing and is not counted.
   - *Lifecycle:* a cursor is counted at `open` and released at cancel and at terminal (ADR-044 item 5).
   - *Backstop:* each cursor's own validity (`33_F5` D10): a 15-minute idle TTL for frozen lists, the MVCC window (≈ 1 h) for timestamp pins.
3. **Refusal.**
   - An `open` over either cap returns **`CURSOR_LIMIT_REACHED`** on CT-072. It is internal, retryable, and carries `retry_after` = the time until the tenant's oldest held cursor expires (≤ 15 min for a frozen list, ≤ the MVCC window for a timestamp pin).
   - The job runtime (I4) treats it as backpressure: the step backs off inside the job's deadline and is never a public error mid-job.
   - At job start, when a team is at its cursor cap and the job kind enumerates, admission queues the job under `maxQueued`. When the queue is full it returns **`429 CONCURRENCY_LIMIT_REACHED`** with `Retry-After`, the code the reference documents for concurrency (§I.3.4). No new public code is minted (Q-44's parity reading).
4. **Region.** The router's cursor store is sized by N17 (10⁴ open jobs × 4 cursors ≈ 6.4 GB per region). An alarm fires at 80% of it. One tenant at the default cap holds 0.5% of the store.

**Source or reasoning.**
- `33_F5` D10 ("J1 limits open cursors per tenant") and N17 (160 KB per frozen list; 10⁴ jobs × 4).
- §I.3.4's documented concurrency code; ADR-044 item 5 (release).
- *Why a per-tenant cap is still useful when job concurrency already bounds cursors:* it counts leaked cursors that have not yet expired, so a release bug cannot let one tenant fill the store or hold `K_floor`.

**Options considered.**
- (a) A flat cap per tenant (for example 2,000, 5% of the store).
- (b) A per-job cap only.
- (c) Per job plus a per-tenant cap derived from concurrency (chosen).
- (d) Reserving 4 cursors at every job admission.

**Why not the others.**
- **(a)** is unrelated to the plan a tenant bought, and is too loose for small plans.
- **(b)** does not bound leaks.
- **(d)** wastes slots on Agent runs that never enumerate the KE.

**Invariant.** INV-6 (every effect has a durable owner). `K_floor` includes the oldest timestamp-pinned cursor (`33_F5` §4).

**Failure mode.** A release bug leaks cursors at terminal.
- *Effect:* the tenant reaches its cap, and new enumerating jobs queue.
- *Detect:* open cursors with a terminal owner job, and `CURSOR_LIMIT_REACHED` rate per tenant.
- *Recover:* expiry within each cursor's validity bound; fix the release.

**Drill or metric that keeps it honest.**
- New drill **J1-FD-13**: inject a release failure for one tenant. Its jobs back off and then queue, other tenants are unaffected, and every leaked cursor is reclaimed by expiry within its validity bound.
- Metrics: `ke_cursors_open{tenant}`, `cursor_limit_refusals`, and cursor-store fill.

**Implication for the spec.** The §XI.1.7 DD1 GAP is replaced. CT-072's error set gains `CURSOR_LIMIT_REACHED` (§III.15.5, §VII.5.4). REQ-X10-10 goes in §XI.1.2. X11 owns the cursor-store semantics (frozen lists past 10⁴ ids, router loss), and this decision does not touch them.
**Outline delta:** REALISES `33_F5` D10's J1 hand-off.

### D10 — Fixture ids are `<ROW>-FX-<n>` in CT-383; four ids are assigned (§XI.2.12 marker)

**Gap.** §XI.2.12: fixture ids for the refusal, SSRF and seeded-leak fixtures are not yet assigned (CT-X4-3, REQ-X4-23).

**Decision.** The fixture-catalogue id form is **`<ROW>-FX-<n>`**: the ledger row that owns the fixture's generator, `FX`, and an append-only number. It mirrors ADR-059's `<ROW>-FD-<n>`. Each CT-383 row carries `{fixture_id, generator@v, seed, scenario, req_ids[], expected_outcome}` (`61_X4` CT-X4-3).

| Fixture id | Scenario | REQ ids whose acceptance names it | Expected outcome |
|---|---|---|---|
| `J2-FX-1` | refusal: a request whose content-policy classifier verdict is refuse, and a team in `TEAM_BLOCKED` standing; run under ZDR and non-ZDR | REQ-B1-57, REQ-J2-18 | `403 PROHIBITED_CONTENT` (never retried by the SDK) and `403 TEAM_BLOCKED`; every data class holds only verdict, content hash and timestamp |
| `J2-FX-2` | SSRF set: private and special-purpose ranges (IPv4, IPv6, mapped forms), cloud metadata addresses, a redirect from a public host to a private address, and a DNS answer mixing public and private addresses | REQ-J2-21 (and reusable by REQ-X2-08's guard tests) | every case refused at registration and at each delivery; no connection to a private address |
| `J2-FX-3` | seeded leak: a planted unique token in a ZDR request, deliberately written to one registered sink, one object-store prefix and one backup index | REQ-J2-08 | the canary audit reports all three hits and fails the release gate |
| `C1-FX-1` | capability-URL vectors (D6): REQ-C1-13's positives and negatives, one vector per `share-patterns@1` id, and fixed-seed random-token sets at 96 and 128 bits | REQ-C1-13, REQ-K3-33, REQ-X10-08 | each vector classifies as stated, and no positive yields a frontier candidate at k ≥ 3 |

**Source or reasoning.** `61_X4` CT-X4-3 (the fields), ADR-059 item 6 (the id form to mirror), and the REQ texts quoted at §XI.2.2 and §I.3. No `-FX-` id exists anywhere in `docs/` (checked).
**Options considered:** a flat `FX-<n>` (rejected: it carries no owner and would collide across rows' parallel work); a `GC-k/<name>` form (rejected: fixtures are not all corpus members).
**Invariant.** INV-X4-d (no third-party content; the fixtures are synthetic).
**Failure mode.** A REQ names a fixture with no id. REQ-X4-23's lint catches it.
**Implication for the spec.** The §XI.2.12 GAP is replaced by the three ids, and the table's REQ-J2-08, -18 and -21 rows name them. §IV.1.7.5's fixture paragraph names `C1-FX-1`. REQ-X10-11 goes in §XV.10, beside REQ-X4-23.
**Outline delta:** EXTENDS `61_X4` CT-X4-3 (the id form).

### D11 — Hook-register rows for F6, G2 and I5 (O4-separation-7)

**Gap.** §VII.6.12, §VIII.2.12 and §X.5.12 have no row in the hook register (CT-X4-9, registered as CT-389, §XV.3).

**Decision.** Three rows in the register's own columns:

| Subsystem | Day-one hook (contract unchanged) | Configured off at v0 | Simulation proof (N ≥ 2) | Cashed in |
|---|---|---|---|---|
| F6 knowledge quality (§VII.6) | CT-213 gate-definition registry (CT-F6-3); CT-211 immutable labels keyed `(unit, item_digest, rubric@v)` with the hash `fit`/`eval` partition (REQ-F6-10, -11); stored inclusion probabilities (REQ-F6-06); a gate-record id on every F1–F5 activation CAS (REQ-F6-28); frozen-cut replay (REQ-F6-26) | judge strata and PPI rectifiers (REQ-F6-14, -15); monthly re-verification `audit` fetches through CT-086 (REQ-F6-24) | two release candidates (an F3 policy and an F4 `trust@v`) gated concurrently on one GC-4 frozen cut with planted defect rates: each activation CAS succeeds only with PASS or an unexpired waiver; the planted regression (Δprecision lower bound < −0.5 point) is refused; a no-op re-run gives an empty diff; no `eval` unit appears in a `fit` export | S1 (gates at v0 scale), S2 (judge strata once the LLM gateway exists), S8, S9 |
| G2 embeddings (§VIII.2) | CT-305 `EmbeddingSpace` digest in every `artifact_key`; CT-308 `EquivalenceCertificate` checked at E3 admission and at publication; CT-309 `QueryEncoderConfig` paired with one space; a manifest names one `space_id` (FS-20 refusal) | the quantizer ladder beyond fp16/int8 (binary codes, NVMe int8 rescoring); a second certified runtime per space; the dual-write migration path | two spaces and two runtimes on synthetic vectors: an uncertified `(space, runtime)` pair fails closed; a manifest pairing space B's query encoder with space A's vectors is refused at publication; a backfill killed and resumed writes each `artifact_key` once | S3 (e1 rehearsal), S5 (e2), S8 |
| I5 code context (§X.5) | CT-280 `PackageCatalogue@gen` as a release component bound to `R`; CT-278 `code_facets` keyed `H(def@v, content_key, catalogue_cut)`; CT-281 `CodeIntent`; H-PKG checks | release-triggered recrawl (CT-283 → CT-086; v0 polls daily) and lane `LC1`; rules R2, R4, R5, R7 (v0 runs R1, R3, R6); the C2 example index | two serving nodes load the catalogue components of two consecutive releases: a request bound to `R` reads exactly `R`'s catalogue cut on either node; a facet replay at the same cut is byte-identical (INV-2), and a later release never rewrites an attribution; a registry-adapter outage ages the watermark to `CATALOGUE_STALE` (I5-FD-1) | S4, S6, S8 |

**Source or reasoning.** Each row is assembled from its section's own contracts and evolution bullets: §VII.6.4, §VII.6.6, §VII.6.10 and REQ-F6-*; §VIII.2.4 and §VIII.2.10; §X.5.4, §X.5.5 and §X.5.10. It follows the register's rule (§XV.3): the contract is design-point at S0, the off path is disabled at v0, and the scenario runs at N ≥ 2 nightly. The I5 row takes §X.5.12's own candidate.
**Options considered:** folding F6 into the K1 row and G2 into the E3 row (rejected: §VII.6.12 and §VIII.2.12 already say those rows cover neither the gate definitions nor the space contract).
**Invariant.** INV-199 (every hook has a running scenario).
**Failure mode.** X4-FD-2 (a hook's sharded path breaks while v0 runs one shard).
**Implication for the spec.** The three rows go in §XV.3. The §VII.6.12, §VIII.2.12 and §X.5.12 GAP sentences become citations of their rows. REQ-X10-12 goes in §XV.3. Per REQ-X4-08's amendment, each row will name its Sk ticket when decompose-spec runs.
**Outline delta:** EXTENDS `61_X4` §5.5.

### D12 — A package the catalogue lacks: no substitution, no filter, a disclosed `PACKAGE_UNKNOWN` in `extended`, and a gated registry check (O5-hybrid-20)

**Gap.** §X.5.7 DD2: no note says what happens when the query itself names a package that the registry catalogue does not list.

**Decision.** When H1's `CodeIntent` (CT-281) names a package that does not resolve in the catalogue (CT-280) under its name normaliser and aliases:
1. **No substitution and no rewrite.** The query is not corrected to a near name (INV-8).
2. **No package filter or boost.** The package-match feature is neutral for every candidate, so documents that contain the name verbatim still rank lexically. These include internal packages, packages newer than the catalogue, and discussions of a hallucinated name.
3. **Disclosure in `extended` only.** A **`PACKAGE_UNKNOWN`** notice (for the model) with `details{name, ecosystem?, catalogue_watermark}`. If the ecosystem's watermark is past its staleness threshold, `CATALOGUE_STALE:<ecosystem>` is emitted instead (REQ-I5-18), because the package may simply be too new. `compat` Search and the deprecated-compatible `/context` (ADR-076 item 8) emit nothing new, because the reference documents no such code (Q-44's parity reading).
4. **`strict`** (an internal tool argument) excludes nothing, since no item is a known MISMATCH, and it carries the same notice.
5. **Registry check, behind the demand gate.** Unknown names are aggregated into CT-286 `package_demand` as `unknown_name` rows, region-scoped, with ZDR excluded and no query text. A name reaches a registry-metadata fetch (CT-283 → CT-086) only after ≥ 3 distinct non-ZDR teams have named it, the same k as `15_C1` D7's demand gate. This bounds what a public registry learns about names our tenants ask for.

No close-match suggestions are offered at C1. A suggestion could steer an agent to a typosquatted name that is in the catalogue (I5-FD-7's class).

**Source or reasoning.** E5. INV-8 (fail loud), REQ-I5-08 (inferred intent is never a filter), §X.5.7 DD2 and DD3 (`UNVERIFIED_PACKAGE` covers names inside examples), `15_C1` D7 (the demand gate), and ADR-076 item 8 with Q-44 for compat. The reference deprecated `/context` and documents no unknown-package behaviour (`03_A3` F29; ADR-076 item 8), so there is nothing to match.

**Options considered.**
- (a) Silently drop the package term.
- (b) Return an error.
- (c) Suggest near names.
- (d) Neutral ranking plus a disclosed notice plus a gated registry check (chosen).

**Why not the others.**
- **(a)** violates INV-8.
- **(b)** fails agents that ask about internal or brand-new packages, which are legitimate.
- **(c)** creates a steering vector toward typosquats.

**Invariant.** INV-8, INV-143 (no package name in a pack that is not verbatim from a cited source), INV-147.

**Failure mode.** A burst of hallucinated names from one agent framework.
- *Effect:* `unknown_name` rows grow, but registry checks stay gated at k ≥ 3.
- *Detect:* the `PACKAGE_UNKNOWN` rate per ecosystem.
- *Open:* names that a registry later admits (a squatter registering a commonly hallucinated name) are an open question (OQ-X10-3).

**Drill or metric that keeps it honest.** A GC-6 fixture query naming an absent package, run in `extended` and in `compat`: `extended` carries `PACKAGE_UNKNOWN`, `compat` is byte-equal to a package-free baseline response shape, and no registry fetch occurs below k = 3. Metrics: `PACKAGE_UNKNOWN` rate and `unknown_name` gate crossings.
**Implication for the spec.** The §X.5.7 DD2 GAP bullet is replaced by this rule. §I.3.9's registry gains `PACKAGE_UNKNOWN` (notice, `extended`). REQ-X10-13 goes in §X.5.2.
**Outline delta:** EXTENDS `49_I5` (the query-side case its hallucination classes omit).

### D13 — The lite content-read and fusion budget: a cache-only memoised stage, T0 content pinned in the cache (O5-hybrid-4)

**Gap.** §II.6 GAP-II-2: lite's 188 ms p50 allocation has no content-read or fusion line, although its light rerank reads content for its 22-slot window (W = 1.1 × 20) and REQ-A4-03 asks for a per-tier content budget.

**Decision.**
- **New lines.** `bud_lite_content` = **8 ms** (PROPOSED) for the window's content reads, and `bud_lite_fuse` = **1 ms** (DI-330, applied). That makes `bud_lite_sum` 197 ms and `bud_lite_slack` **3 ms**.
- **The content stage is cache-only and memoised.**
  - Lite's light rerank reads its window from the regional content cache only.
  - The stage has a soft cap of 15 ms. On the cap, the light rerank scores the reads that arrived, and the other slots keep their fused rank with reason `content_partial` in the trace.
  - Misses are still fetched for hydration of the returned top k, inside `bud_lite_hydrate`. Hydration reuses the stage's reads (REQ-H2-14), as `44_H5` §1.4 shows for `auto` (memo hits).
- **T0 content is pinned in the content cache.** `served_t0` × `content_bytes_per_doc` = 2×10⁹ × 4,470 B ≈ 8.94 TB, or 40% of the 22.4 TB regional cache (`H:content_cache_region`). Lite retrieves T0 and T1 first, so its head-tier reads hit by construction. T1 reads are best-effort hits.
- **Load.** `lite_content_reads_per_s` = `exec_lite` × `cands_light_lite` × `fuse_window_factor` = 950 × 20 × 1.1 = 20,900 reads/s. These are already counted inside `H:content_reads_per_s`; the new line only splits them out.

**Source or reasoning.**
- *Why lite cannot afford a store miss:* lite's whole slack is 12 ms, and the light rerank needs its pairs. A 22-way read's p50 is near the 97th percentile of a single read (0.5^(1/22) ≈ 0.969), so lite can only wait on cache-hit latency, never on an object-store miss.
- *The 8 ms value:* a hypothetical allocation for the max over 22 cache hits on a regional RPC. K2 measures it at S0.
- *The T0 pin:* sized from worksheet lines. It turns most of lite's head-tier misses into hits.
- *Headroom:* `bud_lite_hydrate` (40 ms) sits above `44_H5` §1.4's 15–35 ms estimate, so the 3 ms slack is not the only margin.

**Options considered.**
- (a) Fold content into `bud_lite_retrieve`.
- (b) Lower `bud_lite_hydrate` to fund the stage.
- (c) A RAM-resident rerank head per document in the index tiers.
- (d) A cache-only content stage with a cap, plus the T0 pin (chosen).

**Why not the others.**
- **(a)** hides the stage that REQ-A4-03 asks to budget.
- **(b)** changes an existing v3 value that no new input forces (X13's rule 3). It is a fallback if K2 measures the content stage above 8 ms.
- **(c)** adds ≈ 256 B × 10¹⁰ T0+T1 documents ≈ 2.6 TB per replica of serving RAM (a hypothetical head size). It is kept as the switch option.

**Invariant.** INV-4 (the deny re-check still runs at hydration), INV-8 (`content_partial` is recorded; the response is unchanged), and REQ-H2-14.

**Failure mode.** The cache hit rate for T1 falls, for example after a cache restart.
- *Effect:* more slots keep their fused rank.
- *Detect:* `lite_content_partial_share`.
- *Switch when:* the K1 lite slice shows a loss beyond its non-inferiority bound against a full-content replay. Then build (c) for T0, or lower `bud_lite_hydrate`.

**Drill or metric that keeps it honest.** K2 metrics `lite_content_stage_ms` (p50 and p97 against 8 and 15 ms) and `lite_content_partial_share`, plus the K1 lite slice. A cache-restart scenario in the H2 hook simulation shows partial content, never a deadline miss.
**Implication for the spec.** GAP-II-2 is replaced by the two lines and the re-sum. The 41_H2 lite table in §IX.2 gains a "content reads (cache-only) 8 / cap 15 / on cap: fused order + `content_partial`" row and a fuse row. REQ-A4-03's per-tier budget is satisfied for lite. REQ-X10-14 goes in §IX.2.2.
**Outline delta:** CORRECTS `41_H2` §5.4 (the missing lite stages); applies DI-330.

### D14 — QC-09 load and code storage become worksheet lines (O5-hybrid-21)

**Gap.** §X.5.3: no worksheet line for QC-09 load or code storage, and DI-394 is unapplied.

**Decision.** X13 applies DI-394's assumptions (A-I5-1…5) and DI-395's storage lines as written, and derives:
- QC-09 executions: 15% of `H:exec_total` and `H:exec_peak`, ≈ 669/s mean and ≈ 1,673/s peak;
- `code_docs` = 2% of `served_docs` = 2×10⁹;
- `code_examples` = 5 per code document = 10¹⁰;
- `code_facets_bytes` = 64 B × 2×10⁹ ≈ 128 GB per region;
- `code_examples_bytes` = 96 B × 10¹⁰ ≈ 0.96 TB per region;
- the catalogue ≈ 3.0 GB per serving node (10⁷ × 64 B + 10⁸ × 24 B);
- the C2 example index ≈ 20 GB RAM per replica.

The heavy example rerank stays a rejected-alternative line: 19.5 GPU-ms × QC-09 peak ≈ 32.6 GPUs. X13 should state it in the worksheet's read-GPU units, not on a re-derived GPU type.

**Source or reasoning.** `49_I5` §1.1–§1.3; DI-394, DI-395; worksheet v3 `exec_total` and `exec_peak`.
**Options considered:** leaving them as note values (rejected: §X.5.3 must cite `H:` ids).
**Invariant.** None changed. **Failure mode:** none new. **Metric:** QC-09 stage CPU p99 ≤ 3 ms (§X.5.11).
**Implication for the spec.** §X.5.3's table cites the new lines, and its "note-derived (v2 basis)" labels are dropped where a line exists. The +33 GPUs row is re-labelled from the line.
**Outline delta:** applies DI-394 and DI-395.

### D15 — Sweep: cold-class read fees and the Snapshot crossover on price book v2 (§VI.1.2 GAP; DI-235, DI-236; O4-coverage-11, g2 share)

**Gap.**
- §VI.1.2 (the ADR-007 amendment under REQ-E1-14) says worksheet v3 leaves DI-235 (`snapshot_qps`) and DI-236 (cold-class request and retrieval prices) unapplied, so the read-fee line is missing.
- O4-coverage-11's g2 share defers the ≈ 320 QPS crossover, which rests on price book v1, to DI-235.
- g6's correction notes that `65_X6` §2 does list the Nearline prices. They are in `65_X6` F4.

**Decision.** X13 adds the lines below, with DI-236 re-mapped to GCP:
- **Inputs.**
  - `snapshot_qps` = 50 (hypothetical; DI-235);
  - 50 payload reads per Snapshot query, ⅚ of them cold for a `snapshotAsOf` uniform over 180 days (`24_E1` D8);
  - `snapshot_read_bytes` ≈ 42 KB (`24_E1` D8's retrieval fee ÷ rate ÷ reads);
  - Coldline Class B $0.01 per 1,000 and retrieval $0.02/GiB;
  - Nearline storage $0.010/GiB-month, Class B $0.001 per 1,000 and retrieval $0.01/GiB (`65_X6` F4; price book v2).
- **Results** (this row's arithmetic):
  - 5.48×10⁹ cold reads a month;
  - `cost_snapshot_cold_reads` ≈ **$59.0k/month** on Coldline, against ≈ $7.6k on Nearline;
  - the storage difference on `H:history_cold_bytes` (50.7 PB) is $0.006/GiB-month ≈ $283k/month;
  - so **`snapshot_cold_crossover_qps` ≈ 275 QPS**, where Nearline becomes cheaper. ADR-007's revisit trigger reads this line instead of "about 320 QPS".

**Source or reasoning.** E5 on `24_E1` D8's model, price book v2 (`65_X6` F4) and worksheet v3. The model is unchanged; only the prices and the cold-byte line moved.
**Options considered:** leaving DI-235/236 to S6 (rejected: the prices now exist, and the GAP asks for the line).
**Invariant.** INV-1 (tiering never changes bytes).
**Failure mode.** Snapshot QPS grows past the crossover. The K4 read-fee alarm per QPS band (`24_E1` D8) fires and the cold class switches.
**Drill or metric that keeps it honest.** The K4 read-fee alarm. REQ-X10-15 goes in §VI.1.2.
**Implication for the spec.** The §VI.1.2 GAP sentence is replaced by the `H:` lines. §VI.1.7.3 and §VI.1.8 cite `H:snapshot_cold_crossover_qps`. OQ-452 closes on the formula; `snapshot_qps` itself stays hypothetical until measured.
**Outline delta:** CORRECTS ADR-007's revisit trigger (≈ 320 → the v4 line, ≈ 275 by this row's arithmetic); applies DI-235 and DI-236 on GCP.

## 4. Sweep of Appendix E (Parts IV, V, VI, XI; the F6, G2 and I5 hooks)

| Finding / marker | Part | Its "when" | Disposition here |
|---|---|---|---|
| O5-crawl-3, -5, -6, -9, -17; O5-end-to-end-9; O5-ke-query-16; O5-hybrid-4, -20, -21; O4-separation-7; §IV.1.7.5, §V.3.9, §XI.2.12 markers | IV, V, VI, XI; hooks | G3/O6, next worksheet | resolved: D1–D14 |
| §VI.1.2 GAP (DI-235/236 read fees); O4-coverage-11 (g2 share) | VI | "q-candidate"; DI-235 before S6 | resolved as capacity inputs: D15 |
| O5-ke-data-11 (§VI.4.9 E4-FD-3 resync drain) | VI | G3, sized with §VII.2.3 | not this row: X11 owns "RESYNC drain and full re-extraction durations" |
| O5-end-to-end-5 (KE activation wait) | III, VII, VIII | O6 or later | not this row: X11 ("the KE stall that can freeze a read region") |
| O4-decomposability-8, O5-end-to-end-6 (§XI.2.1 SC-031/SC-034) | XI | G3 | not this row: X9 (Q-33, Q-45(f)) |
| O4-separation-6 (§V.3.7.2 collapse) | V | G3 | ruled by Q-44(a); X12 records it (ADR-076) |
| O4-coverage-1, O4-decomposability-1, O4-fidelity-5, O4-separation-1, -9 (g4 share) | X | coordinator allocation before G3 | done by Q-45(a); not this row |
| ADR-073 item 5's two drills ("DR restore with a recent cancel", "home loss during a Websets run") | XII (catalogue) | K2 assigns | not an Appendix E defer and not in Parts IV–VI or XI; listed as an open question for K2's owner |

## Capacity inputs for X13

New lines for worksheet v4. Values are this row's arithmetic on worksheet v3, for X13 to confirm. New DI ids are provisional (`DI-X10-n`).

| proposed line id | quantity | derivation | DI id |
|---|---|---|---|
| `crawl_cells_provisioned` | 42 cells | = `egress_gateway_nodes_provisioned` (one cell per gateway node; D1) | DI-X10-1 |
| `crawl_cells_active` | 39 cells | `crawl_cells_provisioned` − `n_plus_one` × `failure_domains` | DI-X10-1 |
| `vbuckets_per_cell` | ≈ 105 | 4,096 ÷ `crawl_cells_active` | DI-X10-1 |
| `cell_gateway_cpu_util_peak` | ≈ 0.56 | ((`attempts_per_s_peak` + `live_fetch_per_s` × `peak_factor`) × `fetch_cpu_ms` + `subresource_attempts_per_s` × `fetch_peak_factor` × `subresource_cpu_ms`) ÷ 1000 ÷ (`crawl_cells_active` × `cpu_node_vcpu`) | DI-X10-1 |
| `handover_quiet_s` (assumption) | 33 s | `18_C4` N16 (3 s view + 30 s longest request) | DI-X10-1 |
| `cell_loss_deferred_attempts` | ≈ 9.7×10⁴ attempts | `attempts_per_s` ÷ `crawl_cells_active` × `handover_quiet_s` | DI-X10-1 |
| `cell_spool_bytes` | ≈ 163 GB | `fetch_gbps_peak` × 10⁹ ÷ 8 ÷ `crawl_cells_active` × 600 s (`18_C4` D13) | DI-X10-1 |
| relabel `fetch_nodes_provisioned` | 15 (unchanged) | label: "page-attempt CPU floor with N+1 (not the cell count)" | DI-X10-1 |
| `user_conn_reserve_per_cell` | 280 slots | ⌈2 × `live_fetch_concurrency_peak` ÷ `crawl_cells_active`⌉ | DI-X10-2 |
| `user_class_ceiling`, `gateway_bg_stop_cpu`, `gateway_bg_resume_cpu`, `gateway_user_wait_p99_alarm_ms` (parameters) | 0.10; 0.85; 0.75; 100 ms | registered parameters (PROPOSED, D2) | DI-X10-2 |
| `template_pred_support_min`, `template_pred_purity_min`, `template_pred_miss_max` (parameters) | 20; 0.95; 0.05 | registered parameters (PROPOSED, D3) | DI-X10-3 |
| `template_shape_rows`, `template_shape_bytes` | ≈ 3×10⁶ rows; ≈ 144 MB | ≈ 10⁶ host templates (§IV.5.5) × 3 shapes (hypothetical) × 48 B | DI-X10-3 |
| `domain_429_hosts_min`, `cdn_429_domains_min`, `cdn_429_baseline_mult`, `cdn_raise_freeze_h` (parameters) | 3; 20; 3; 1 h | registered parameters (PROPOSED, D4) | DI-X10-4 |
| `near_dup_lookups_per_s` | 43,866/s | `new_or_changed_per_day` ÷ 86,400 (`23_D3` N-4) | DI-X10-5 |
| `near_dup_lookups_peak` | 57,025/s | `near_dup_lookups_per_s` × `fetch_peak_factor` | DI-X10-5 |
| `near_dup_probes_peak` | 1.14×10⁶ probes/s | `near_dup_lookups_peak` × `simhash_tables` (`23_D3` N-7) | DI-X10-5 |
| `dense_node_iops` (assumption) | 3.9×10⁶ read IOPS | z4m-highmem-48 (`65_X6` F3, S-X6-19) | DI-X10-5 |
| `near_dup_iops_share` | ≈ 0.29 of one dense node | `near_dup_probes_peak` ÷ `dense_node_iops` | DI-X10-5 |
| `near_dup_table_inserts_per_s` | ≈ 4.14×10⁵ entries/s | (`new_admits_per_day` + `changed_per_day`) × `simhash_tables` ÷ 86,400 | DI-X10-5 |
| `removal_urls_per_month` (assumption) | 10⁶ URLs | hypothetical (`24_E1` via `28_E5`) | DI-273 |
| `purge_cycle_days`, `rm2_days`, `purge_gc_delay_h`, `purge_verify_days` (assumptions) | 3.5; 30; 48 h; 1 | `28_E5` D11 | DI-272 |
| `pin_horizon_days` (assumption) | 7 | `28_E5` D11 (retained roots) | DI-X10-6 |
| `purge_force_deadline_days` | 20 days | `rm2_days` − `pin_horizon_days` − `purge_gc_delay_h` ÷ 24 − `purge_verify_days` (replaces DI-272's literal 20) | DI-272 |
| `removal_urls_per_cycle` | ≈ 1.15×10⁵ | `removal_urls_per_month` × `purge_cycle_days` ÷ 30.44 | DI-X10-6 |
| `t2_base_segment_ram_gb` (assumption) | 37 GB | `28_E5` §0 (G5's RAM cap per base segment) | DI-X10-6 |
| `removals_per_t2_segment_week` | ≈ 363 | `removal_urls_per_month` × 7 ÷ 30.44 ÷ (`served_docs` ÷ (`t2_base_segment_ram_gb` × 10⁹ ÷ `ram_per_doc_t2`)) | DI-X10-6 |
| `t2_dead_growth_per_day` (assumption), `t2_dead_threshold` (assumption) | 0.0094; 0.15 | `28_E5` D11 (K2 measures) | DI-276; DI-X10-6 |
| `t2_natural_compaction_days` | ≈ 15.96 days | `t2_dead_threshold` ÷ `t2_dead_growth_per_day` | DI-X10-6 |
| `docs_fragment_compaction_days` | ≈ 16.7 days | 0.3 dead ÷ 0.018 churn per day (`28_E5` §0) | DI-X10-6 |
| `purge_delete_lag_days_mean`, `_max` | 4.75; 6.5 days | `purge_cycle_days` ÷ 2 + 3; `purge_cycle_days` + 3 (`28_E5` D11 table) | DI-X10-6 |
| `purge_compaction_interval_days_mean`, `_min` | ≈ 15.25; 13.5 days | min(`t2_natural_compaction_days`, `purge_force_deadline_days` − lag) | DI-X10-6 |
| `purge_extra_rewrite_bytes_mean`, `_max` | ≈ 0.59; 2.33 TB/day per copy | (`ram_tier_t2` + `ssd_tier_t2`) × (1 ÷ interval − 1 ÷ `t2_natural_compaction_days`) | DI-X10-6 |
| `purge_forced_all_bytes_per_day` (rejected alternative) | ≈ 67.9 TB/day per copy | `served_docs` × `index_bytes_per_doc_avg` ÷ `purge_cycle_days` | DI-X10-6 |
| `purge_obs_per_removed_url` (assumption), `purge_pack_rewrite_bytes_month` | 10; ≈ 671 TB/month (upper bound) | `24_E1` D10 ÷ `28_E5`; × `object_pack_bytes` | DI-X10-6 |
| `content_ttl_max_days`, `inactive_candidate_ttl_days`, `canary_purge_period_days` (assumptions) | 28; 7; 7 | `28_E5` D9, D12 | DI-274; DI-275 |
| `ke_cursors_per_job_max` (parameter) | 4 | `33_F5` N17, enforced (D9) | DI-X10-7 |
| `ke_cursors_per_tenant_default` | 200 | `ke_cursors_per_job_max` × default Agent active runs 50 (§I.3.4) | DI-X10-7 |
| `ke_cursor_tenant_share` | 0.005 | `ke_cursors_per_tenant_default` ÷ (10⁴ jobs × 4) (`33_F5` N17; coordinate with X11 if X11 adds the store lines) | DI-X10-7 |
| `bud_lite_fuse` | 1 ms | DI-330 (`42_H3`) | DI-330 |
| `bud_lite_content` | 8 ms (PROPOSED) | cache-only memoised window reads (D13) | DI-X10-8 |
| `bud_lite_sum`, `bud_lite_slack` (recomputed) | 197 ms; 3 ms | Σ `bud_lite_*`; `slo_lite_p50` − sum | DI-X10-8 |
| `lite_content_reads_per_s` | 20,900 reads/s | `exec_lite` × `cands_light_lite` × `fuse_window_factor` (inside `content_reads_per_s`) | DI-X10-8 |
| `content_cache_t0_pin_bytes`, `content_cache_t0_pin_fill` | ≈ 8.94 TB; ≈ 0.40 | `served_t0` × `content_bytes_per_doc`; ÷ `content_cache_region` | DI-X10-8 |
| `code_doc_share`, `examples_per_code_doc`, `qc09_share`, `packages_max`, `releases_max`, `releases_per_day` (assumptions) | 0.02; 5; 0.15; 10⁷; 10⁸; 10⁴–10⁵ | A-I5-1…5 (`49_I5` §1.1) | DI-394 |
| `qc09_exec_per_s`, `qc09_exec_peak` | ≈ 669; ≈ 1,673 exec/s | `exec_total` × `qc09_share`; `exec_peak` × `qc09_share` | DI-394 |
| `code_docs`, `code_examples` | 2×10⁹; 10¹⁰ | `served_docs` × `code_doc_share`; × `examples_per_code_doc` | DI-394 |
| `code_facets_bytes`, `code_examples_bytes`, `code_catalogue_bytes_node`, `code_example_index_ram` | ≈ 128 GB; ≈ 0.96 TB; ≈ 3.0 GB; ≈ 20 GB per replica | `49_I5` §1.2 formulas | DI-395 |
| `qc09_heavy_rerank_gpus` (rejected alternative) | ≈ 32.6 | `qc09_exec_peak` × 19.5 GPU-ms ÷ 1000 | DI-394 |
| `snapshot_qps` (assumption) | 50 | hypothetical (`24_E1` D8) | DI-235 |
| `snapshot_reads_per_query`, `snapshot_cold_read_share`, `snapshot_read_bytes` (assumptions) | 50; ⅚; ≈ 42 KB | `24_E1` D8 | DI-235 |
| `obj_cold_classb_usd_per_1k`, `obj_cold_retrieval_usd_gib` | 0.01; 0.02 | Coldline (`65_X6` F4; S-X6-08) | DI-236 (re-mapped to GCP) |
| `obj_nearline_usd_gib_mo`, `obj_nearline_classb_usd_per_1k`, `obj_nearline_retrieval_usd_gib` | 0.010; 0.001; 0.01 | Nearline (`65_X6` F4) | DI-236 |
| `cost_snapshot_cold_reads` | ≈ $59.0k/month | `snapshot_qps` × reads × cold share × 730 h × 3,600 s × (Class B ÷ 1,000 + `snapshot_read_bytes` ÷ GiB × retrieval) | DI-235 |
| `snapshot_cold_crossover_qps` | ≈ 275 QPS | `history_cold_bytes` ÷ GiB × (Nearline − Coldline storage) ÷ (Coldline − Nearline read fees per QPS) | DI-235 |

## Spec allocation

**REQ homes.**

| REQ id | home anchor (§) | Part file |
|---|---|---|
| REQ-X10-01 | §IV.4.2 | `04_IV_acquisition.md` |
| REQ-X10-02 | §IV.6.2 | `04_IV_acquisition.md` |
| REQ-X10-03 | §IV.6.2 | `04_IV_acquisition.md` |
| REQ-X10-04 | §IV.5.2 | `04_IV_acquisition.md` |
| REQ-X10-05 | §IV.3.2 | `04_IV_acquisition.md` |
| REQ-X10-06 | §IV.3.2 | `04_IV_acquisition.md` |
| REQ-X10-07 | §V.3.2 | `05_V_processing.md` |
| REQ-X10-08 | §IV.1.2 | `04_IV_acquisition.md` |
| REQ-X10-09 | §VI.5.2 | `06_VI_data-platform.md` |
| REQ-X10-10 | §XI.1.2 | `11_XI_platform-shell.md` |
| REQ-X10-11 | §XV.10 | `15_XV_build-ladder.md` |
| REQ-X10-12 | §XV.3 | `15_XV_build-ladder.md` |
| REQ-X10-13 | §X.5.2 | `10_X_agentic-products.md` |
| REQ-X10-14 | §IX.2.2 | `09_IX_retrieval-serving.md` |
| REQ-X10-15 | §VI.1.2 | `06_VI_data-platform.md` |

**Spec impact (what replaces each GAP marker and each stale statement).**

| Part file | anchor | change |
|---|---|---|
| `04_IV_acquisition.md` | §IV.0 rule 2 | "The per-cell egress gateway" → "the cell's egress gateway (one cell = one node; 70_X10 D1)" |
| `04_IV_acquisition.md` | §IV.4.3, "Fetch nodes" and "Egress gateway nodes" rows | 42 cells = 42 gateway nodes (39 active + 3 spares); `H:fetch_nodes` and `H:gateway_subresource_nodes` are CPU floors; cite `H:crawl_cells_*`, `H:vbuckets_per_cell`, `H:cell_gateway_cpu_util_peak` |
| `04_IV_acquisition.md` | §IV.4.7.4 "*GAP (open topology)*" | replaced by D1's rule (cells follow the gateway; rejected (a), (b), (d)); ADR-078 item 1 |
| `04_IV_acquisition.md` | §IV.4.10 design point | "15 cells across 3 zones; 42 egress gateway nodes" → "42 single-node cells across 3 zones (39 active + 3 spares)" |
| `04_IV_acquisition.md` | §IV.4.2 | fold REQ-X10-01; item-12 row |
| `04_IV_acquisition.md` | §IV.4.6 step 4 | add "class priority and the user connection reserve (§IV.6.7.4)" |
| `04_IV_acquisition.md` | §IV.6.7.4 GAP | replaced by D2's rule; ADR-078 item 2 |
| `04_IV_acquisition.md` | §IV.6.2, §IV.6.9, §IV.6.11, §IV.6.12 | fold REQ-X10-02, -03; drill row C6-FD-13; SLI `gateway_wait_ms{class}`, alarm and page; item-12 rows |
| `04_IV_acquisition.md` | §IV.5.5 `template_id` GAP | replaced by D3's rule (CT-X10-1); ADR-078 item 3 |
| `04_IV_acquisition.md` | §IV.5.2, §IV.5.9, §IV.5.12 | fold REQ-X10-04; drill C5-FD-12; item-12 row |
| `04_IV_acquisition.md` | §IV.3.8 row "A per-network 429 signal …" | two rows: domain signal (chosen) and CDN-scoped group budget (rejected); the CDN freeze detector (chosen) |
| `04_IV_acquisition.md` | §IV.3.7.3, §IV.3.7.4 | add the domain signal and the CDN freeze detector (D4); ADR-078 item 4 |
| `04_IV_acquisition.md` | §IV.3.2, §IV.3.9, §IV.3.12 | fold REQ-X10-05, -06; drill C3-FD-13; item-12 rows |
| `04_IV_acquisition.md` | §IV.1.7.5 GAP | replaced by `cap-entropy@1`, `share-patterns@1` and the update rule (D6; CT-X10-2); fixture `C1-FX-1`; ADR-078 item 5 |
| `04_IV_acquisition.md` | §IV.1.2, §IV.1.12 | fold REQ-X10-08; item-12 row |
| `05_V_processing.md` | §V.3.3 coordinator-item sentence | cite `H:near_dup_lookups_per_s`, `H:near_dup_lookups_peak`, `H:near_dup_probes_peak`, `H:near_dup_iops_share` |
| `05_V_processing.md` | §V.3.5 `selection_features` weighting GAP | replaced by D5's feature definition; the sharding sentence names REQ-D3-06's S8 ticket without a GAP label |
| `05_V_processing.md` | §V.3.2, §V.3.12 | fold REQ-X10-07; item-12 row |
| `05_V_processing.md` | §V.3.9 "embed-backlog (unnumbered)" row and the GAP sentence | row id `D3-FD-11`; GAP sentence deleted; REQ-D3-22 *Traces to* names `D3-FD-11` |
| `06_VI_data-platform.md` | §VI.5.3 removal-figures sentence and GAP | cite the D8 lines (`H:removal_urls_per_cycle`, `H:removals_per_t2_segment_week`, `H:purge_force_deadline_days`, `H:purge_compaction_interval_days_*`, `H:purge_extra_rewrite_bytes_*`, `H:purge_forced_all_bytes_per_day`, `H:purge_pack_rewrite_bytes_month`) |
| `06_VI_data-platform.md` | §VI.5.7 ("forced compactions are the exception") | "T2 base compactions are advanced to ≈ 13.5–15.3 days by purge deadlines; cost `H:purge_extra_rewrite_bytes_*`" (D8) |
| `06_VI_data-platform.md` | §VI.5.2, §VI.5.12 | fold REQ-X10-09; item-12 row |
| `06_VI_data-platform.md` | §VI.1.2 (ADR-007 amendment bullet) GAP on DI-235/236 | replaced by `H:cost_snapshot_cold_reads` and `H:snapshot_cold_crossover_qps` (D15); fold REQ-X10-15 |
| `06_VI_data-platform.md` | §VI.1.7.3, §VI.1.8 crossover text | "≈ 320 QPS (price book v1)" → `H:snapshot_cold_crossover_qps` (Coldline → Nearline) |
| `11_XI_platform-shell.md` | §XI.1.7 DD1 "Open KE cursors" GAP | replaced by D9 (caps, `CURSOR_LIMIT_REACHED`, `429 CONCURRENCY_LIMIT_REACHED` at job start); ADR-078 item 9 |
| `11_XI_platform-shell.md` | §XI.1.2, §XI.1.9, §XI.1.12 | fold REQ-X10-10; drill J1-FD-13; item-12 row |
| `11_XI_platform-shell.md` | §XI.2.12 GAP sentence | replaced by `J2-FX-1` (refusal), `J2-FX-2` (SSRF), `J2-FX-3` (seeded leak); the REQ-J2-08, -18 and -21 rows name them |
| `15_XV_build-ladder.md` | §XV.3 hook register | add the F6, G2 and I5 rows (D11); fold REQ-X10-12 |
| `15_XV_build-ladder.md` | §XV.10 (beside REQ-X4-23) | fold REQ-X10-11 (the `<ROW>-FX-<n>` form) |
| `07_VII_knowledge-engine.md` | §VII.6.12 hook GAP | "See §XV.3, row F6 (70_X10 D11)" |
| `08_VIII_indexing.md` | §VIII.2.12 hook GAP | "See §XV.3, row G2 (70_X10 D11)" |
| `10_X_agentic-products.md` | §X.5.12 hook GAP | "See §XV.3, row I5 (70_X10 D11)" |
| `10_X_agentic-products.md` | §X.5.7 DD2 GAP bullet | replaced by D12's rule; fold REQ-X10-13 in §X.5.2; item-12 row |
| `10_X_agentic-products.md` | §X.5.3 lead paragraph and rows | cite DI-394/DI-395 lines; drop "note-derived (v2 basis)" where a line exists (D14) |
| `01_I_charter.md` | §I.3.9 registry table | add `PACKAGE_UNKNOWN` (notice, fidelity `extended`, "a query names a package the catalogue lacks; `details{name, ecosystem?, catalogue_watermark}`") |
| `02_II_requirements-capacity.md` | §II.6 Budgets, GAP-II-2 | replaced by `H:bud_lite_content` 8 ms and `H:bud_lite_fuse` 1 ms; `H:bud_lite_sum` 197 ms, `H:bud_lite_slack` 3 ms (D13) |
| `09_IX_retrieval-serving.md` | §IX.2 lite stage table and §IX.2.2 | add the content (cache-only) and fuse rows; fold REQ-X10-14; item-12 row |
| `03_III_architecture.md` | §III.15.5 contracts map | add CT-X10-1 (owner C5) and CT-X10-2 (owner C1); CT-072 errors gain `CURSOR_LIMIT_REACHED`; CT-093 gains `cdn_network` |
| `12_XII_cross-cutting.md` | §XII.2.9 "CT-360 also holds …" | add `D3-FD-11`, `C3-FD-13`, `C5-FD-12`, `C6-FD-13`, `J1-FD-13` |

## Open questions

1. **OQ-X10-1 (technical, K2):** the CDN detector's thresholds (20 domains, 3× baseline, ≥ 1%) are PROPOSED. K2 measures the 429 base rate per `(cdn_network, identity)` from the live crawl after MG-LIVE and re-sets them. *Hedge:* the detector only freezes raises, so a wrong threshold costs throughput, never politeness.
2. **OQ-X10-2 (technical, K2):** the content-cache hit latency behind `bud_lite_content` = 8 ms is unmeasured. *Hedge:* the 15 ms soft cap and `content_partial` keep lite within its deadline whatever the measurement says. If p50 > 8 ms, lower `bud_lite_hydrate` toward `44_H5` §1.4's 35 ms, the stated fallback.
3. **OQ-X10-3 (technical, I5 and K3):** a squatter may register a commonly hallucinated package name, which turns `PACKAGE_UNKNOWN` into a "known" but hostile package. Should young, low-demand packages carry a caution label? Not designed here.
4. **OQ-X10-4 (product, J1):** the per-tenant cursor cap scales with each plan's job concurrency. Only the default plan's value (200) is stated. Plan tables for higher tiers follow the same formula.
5. **ADR-073 item 5 (for K2's owner):** two drills ("DR restore with a recent cancel", "home loss during a Websets run") are still waiting for K2-assigned ids. They are outside this row's Parts, so they are left alone.
6. **§Q candidates for the coordinator** (judgement calls, per Q-43(f)):
   - (a) the gateway topology: 42 single-node cells instead of 15 cells plus 27 gateway nodes;
   - (b) whether the CDN detector may auto-freeze, or should only alarm;
   - (c) the breadth of SP-4's token-named keys, which trades demand-driven coverage for disclosure safety.

## Spec requirements emitted

1. **REQ-X10-01 (MUST)** `stage: S8 (simulation at S0)` A crawl cell is one node and one egress gateway. The cell count equals `H:egress_gateway_nodes_provisioned` (39 active and 3 spares at the design point), each cell owning whole vbuckets with its own session lease and epoch view. No cell's admission spans more than one node. *Acceptance:* a topology lint asserts `crawl_cells_provisioned = egress_gateway_nodes_provisioned` and every vbucket assigned to exactly one live node; the C4 hook scenario (a zombie cell rejected by epoch) passes with ≥ 3 cells. (Reason for the split tag: more than one cell exists only from S8; the simulation runs at S0.)
2. **REQ-X10-02 (MUST)** `stage: S0` The egress gateway serves `user` permits before `background` permits for dispatch, a reserved slice of connection slots (`user_conn_reserve_per_cell`) and a priority CPU lane, up to `user_class_ceiling` (10%). The controller stops minting background permits at `gateway_bg_stop_cpu` (0.85) and resumes at 0.75. In-flight background requests are never aborted. *Acceptance:* drill C6-FD-13. With background at 1.3× peak and live at peak, user-class gateway wait p99 ≤ 100 ms, background minting pauses at 85% CPU, and zero priority inversions are logged.
3. **REQ-X10-03 (MUST)** `stage: S0` K2 records `gateway_wait_ms{class, cell}` as the gateway component of lane L4. It alarms when user-class p99 exceeds `gateway_user_wait_p99_alarm_ms` (100 ms) for 5 minutes, and pages on any priority inversion (a user permit refused or expired while the same gateway admitted background work in the same 10 s window). *Acceptance:* an injected inversion pages within one window; the SLI appears in the SLO registry with lane L4.
4. **REQ-X10-04 (MUST)** `stage: S0` A never-fetched URL takes a predicted `template_id` from `TemplateShapeIndex` (CT-X10-1) only when its shape, at the first qualifying back-off level, has ≥ `template_pred_support_min` (20) fetched URLs and purity ≥ `template_pred_purity_min` (0.95). Otherwise it takes the static-first path. Predictions are read only by C5, C6 and C2, never by D1. The first observation stamps the true template, and a shape whose miss rate over its last 100 predictions exceeds 5% is suspended for 7 days. *Acceptance:* drill C5-FD-12; a trace audit finds no D1 output that references a predicted template; REQ-C5-01's audit still passes.
5. **REQ-X10-05 (MUST)** `stage: S0` When ≥ 3 distinct hosts of one registrable domain receive a 429 or 503 in one CT-093 window, C3 halves `cap_rate` for every host of that domain active in the window. Each host pauses only on its own `Retry-After`. The signal never raises a rate. *Acceptance:* drill C3-FD-13 (a): a GC-0 zone rule counted over five subdomains halves all five within one window.
6. **REQ-X10-06 (SHOULD)** `stage: S8` K2 runs a CDN-scoped 429 detector over CT-093 windows keyed `(cdn_network, identity)`. On a trip (≥ 20 registrable domains, > 3× the 7-day baseline and ≥ 1%), C3 sets `raise_frozen` on that network's hosts for 1 h, renewable, and opens a K2 alarm and a K3 outreach item. It never cuts rates across a network and never changes identity, address or fingerprint. *Acceptance:* drill C3-FD-13 (b): raises are frozen, the alarm fires, there are no cuts beyond per-host reflexes, and identity is unchanged. (Reason for the tag: cross-cell aggregation needs ≥ 2 cells, S8.)
7. **REQ-X10-07 (SHOULD)** `stage: S0` The Simhash features in `features@v` (CT-D3-07) are word unigrams minus a pinned per-language stop-list plus all bigrams, from the main-text projection after NFKC normalisation and case folding, weighted 1 + ln tf, with no idf, hashed with a fixed seed. *Acceptance:* a determinism test: the same projection and the same `features@v` give the same `simhash64` across runs and builds; a definition change bumps `features@v`.
8. **REQ-X10-08 (MUST)** `stage: S0` The capability-URL heuristic is `CapabilityHeuristic@v` (CT-X10-2), holding `cap-entropy@1` and `share-patterns@1` as specified in 70_X10 D6. It runs on the URL as supplied, fragment included. C1's demand gate and REQ-K3-33 read one version. Changes that make it fire less need K3 review and a fixture update. *Acceptance:* fixture `C1-FX-1`: every vector classifies as stated, misses on the fixed-seed 96-bit random sets are ≤ 1%, and no positive yields a frontier candidate at k ≥ 3.
9. **REQ-X10-09 (SHOULD)** `stage: S8` K2 reports, per purge cycle, the share of T2 base compactions advanced by purge deadlines and their rewrite bytes. It alarms when the advanced bytes exceed 10% of `H:seg_written_bytes_per_day`, or when any purge reaches D_force − 1 day without a scheduled compaction. *Acceptance:* a simulation with merge admission paused (G5 FD-13) raises the alarm before D_force, and the canary purge receipt still lands within RM2.
10. **REQ-X10-10 (MUST)** `stage: S3` A job holds ≤ `ke_cursors_per_job_max` (4) open CT-072 cursors, and a tenant holds ≤ 4 × its concurrency entitlement over cursor-opening job kinds (200 at the default plan). An over-cap `open` returns the internal, retryable `CURSOR_LIMIT_REACHED` with `retry_after`. I4 treats it as backpressure inside the job. At job start, a team at its cap is queued under `maxQueued`, and only a full queue returns `429 CONCURRENCY_LIMIT_REACHED` with `Retry-After`. Only cursors with router-held state (frozen lists, timestamp pins) count. *Acceptance:* drill J1-FD-13: a release failure for one tenant makes its jobs back off and queue, other tenants' p95 time-to-first-item moves by < 20%, and expiry reclaims every leaked cursor within its validity bound (15-minute idle TTL for frozen lists; the MVCC window for timestamp pins).
11. **REQ-X10-11 (MUST)** `stage: S0` Fixture ids in CT-383 have the form `<ROW>-FX-<n>` (owning ledger row, `FX`, append-only number). The assigned ids are `J2-FX-1` (refusal), `J2-FX-2` (SSRF), `J2-FX-3` (seeded leak) and `C1-FX-1` (capability-URL vectors), with the scenarios and expected outcomes of 70_X10 D10. *Acceptance:* the fixture-catalogue lint (REQ-X4-23) finds an id of this form for every fixture a REQ acceptance names.
12. **REQ-X10-12 (MUST)** `stage: S0` The hook register (CT-389, §XV.3) has rows for F6, G2 and I5, as 70_X10 D11 states: a day-one contract, a configured-off path and a nightly N ≥ 2 scenario each. *Acceptance:* the register lint finds a row for every plane section's item 12, and the nightly report lists the three scenarios' last pass.
13. **REQ-X10-13 (MUST)** `stage: S4` When a query's `CodeIntent` names a package the catalogue does not resolve, the package is not substituted, no package filter or boost applies, and the response carries `PACKAGE_UNKNOWN` (or `CATALOGUE_STALE:<ecosystem>` when the watermark is stale) in `extended` only. `compat` responses are unchanged. Unknown names reach a registry check only after ≥ 3 distinct non-ZDR teams named them. *Acceptance:* a GC-6 fixture query naming an absent package: `extended` carries the notice, the `compat` response shape equals a package-free baseline's, and no registry fetch is issued below k = 3.
14. **REQ-X10-14 (MUST)** `stage: S0` Lite's request plan has a content-read stage before the light rerank, budgeted `H:bud_lite_content`. It reads only from the regional content cache and has a 15 ms soft cap, after which unread slots keep their fused rank with reason `content_partial`. Hydration reuses the stage's reads (REQ-H2-14), and T0 content is pinned in the content cache. *Acceptance:* a plan lint shows the content edge and its budget for lite (REQ-A4-03); a cache-restart test shows `content_partial` slots and no lite deadline miss; trace content GETs ≤ distinct `obs_id`s.
15. **REQ-X10-15 (SHOULD)** `stage: S6` K4's Snapshot read-fee alarm reads `H:cost_snapshot_cold_reads` per QPS band, and the cold-class switch condition is `H:snapshot_cold_crossover_qps` (Coldline → Nearline at price book v2). *Acceptance:* the K4 alarm config cites both lines, and a synthetic QPS sweep crosses the alarm at the line's value ± 5%.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- S-X10-1 · Google SRE book, "Handling Overload" · book chapter · reliability · E4 · — · 2026-11-30T21:33:39Z · https://sre.google/sre-book/handling-overload/ · VERIFIED
- S-X10-2 · Cloudflare "Rate limiting rules" · vendor docs · CDN · E4 · — · 2026-11-30T21:33:39Z · https://developers.cloudflare.com/waf/rate-limiting-rules/ · VERIFIED (scope, characteristics); status code not on page
- S-X10-3 · W3C TAG "Good Practices for Capability URLs" (FPWD 2014) · spec draft · web security · E4 · 2014-02-18 · 2026-11-30T21:33:39Z · https://www.w3.org/TR/capability-urls/ · VERIFIED (re-fetch of `15_C1` F15's source)
- S-X10-4 · Google Cloud Storage "Signed URLs" · vendor docs · storage · E4 · — · 2026-11-30T21:33:39Z–21:34:59Z · https://docs.cloud.google.com/storage/docs/access-control/signed-urls (301 from cloud.google.com) · VERIFIED
- S-X10-5 · Microsoft Learn "Create a service SAS" · vendor docs · storage · E4 · 2026-11-03 (updated) · 2026-11-30T21:33:39Z–21:34:59Z · https://learn.microsoft.com/en-us/rest/api/storageservices/create-service-sas · VERIFIED
- S-X10-6 · Amazon S3 User Guide "Sharing objects with presigned URLs" · vendor docs · storage · E4 · — · 2026-11-30T21:33:39Z–21:34:59Z · https://docs.aws.amazon.com/AmazonS3/latest/userguide/ShareObjectPreSignedURL.html · VERIFIED
- S-X10-7 · RFC 6749 "The OAuth 2.0 Authorization Framework" · RFC · auth · E4 · 2012-10 · 2026-11-30T21:34:59Z · https://www.rfc-editor.org/rfc/rfc6749.txt · VERIFIED (§4.1.2, §4.2.2)
- S-X10-8 · Yelp detect-secrets README · OSS docs · secret scanning · E4 · — · 2026-11-30T21:33:39Z–21:34:59Z · https://raw.githubusercontent.com/Yelp/detect-secrets/master/README.md · VERIFIED (limits only)
- S-X10-9 · Manku, Jain, Das Sarma, "Detecting near-duplicates for web crawling" (WWW 2007) · paper · dedup · E4 · 2007 · 2026-11-30T21:33:39Z · https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/33026.pdf · INACCESSIBLE (binary returned; no local text extraction)
- S-X10-10 · AWS "Authenticating Requests: Using Query Parameters (AWS Signature Version 4)" · vendor docs · storage · E4 · — · 2026-11-30T21:33:39Z–21:34:59Z · https://docs.aws.amazon.com/AmazonS3/latest/API/sigv4-query-string-auth.html · INACCESSIBLE (title only)

### Claims (load-bearing)

- CL-X10-1 · Shed lower criticality first, and sooner when a task is locally overloaded · E4 · reliability · 2026-11-30 · VERIFIED · S-X10-1
- CL-X10-2 · CDN rate-limiting rules are configured per zone and counted on characteristics such as IP · E4 · politeness · 2026-11-30 · VERIFIED · S-X10-2
- CL-X10-3 · Signed URLs (GCS V4, Azure SAS, S3 presigned) grant access to whoever holds them; GCS and AWS cap expiry at 7 days via CLI/V4 · E4 · capability URLs · 2026-11-30 · VERIFIED · S-X10-4, -5, -6
- CL-X10-4 · OAuth codes travel in the redirect query, and implicit tokens in the fragment · E4 · capability URLs · 2026-11-30 · VERIFIED · S-X10-7
- CL-X10-5 · One gateway cell needs ≈ 530 vCPU at 60% if the design keeps 15 cells; with 42 cells each runs at ≈ 56% of a 176-vCPU node · E5 · fetch · 2026-11-30 · derived (worksheet v3)
- CL-X10-6 · Forcing every touched segment per 3.5-day cycle rewrites ≈ 67.9 TB/day per copy; deadline-advanced compaction costs ≈ 0.6–2.3 TB/day · E5 · removal · 2026-11-30 · derived
- CL-X10-7 · On price book v2 the Snapshot cold-class crossover (Coldline → Nearline) is ≈ 275 QPS · E5 · storage · 2026-11-30 · derived
- CL-X10-8 · `cap-entropy@1` misses ≤ 0.7% of random 96-bit tokens and ≤ 0.3% at ≥ 128 bits, with no fixture negative firing · E5 · capability URLs · 2026-11-30 · measured on a prototype (not committed)

### Glossary

- **crawl cell** (redefined): one node that owns whole vbuckets and runs the controller and the egress gateway. The cell count equals the gateway node count (D1).
- **user-class gateway wait**: time from gateway admission to the first byte sent, for `user_page` and `user_subpage` permits; the gateway component of lane L4.
- **priority inversion (gateway)**: a user permit refused or expired while the same gateway admitted background work in the same window.
- **URL shape** · **predicted template** (`template_id_pred`): D3's pre-fetch key, and the template it implies above the support and purity thresholds.
- **domain 429 signal** · **CDN raise freeze** (`raise_frozen{cdn_network}`): D4.
- **`cap-entropy@v`** · **`share-patterns@v`** · **`CapabilityHeuristic@v`**: D6.
- **fixture id** (`<ROW>-FX-<n>`): D10.
- **`PACKAGE_UNKNOWN`**: D12.
- **`CURSOR_LIMIT_REACHED`**: D9.
- **lite content stage**: D13.

### Contracts

- CT-X10-1 `TemplateShapeIndex` · C5 policy job → C5 render decision, C6 live escalation, C2 render-share planning · `(host_key, shape_key, level) → {template_id: count}`; vbucket-partitioned; never read by D1.
- CT-X10-2 `CapabilityHeuristic@v` · C1 (owner; K3 reviews changes that make it fire less) → C1 D7 gate, REQ-K3-33 admission · estimator plus pattern set; one version read by both.
- CT-093 (changed) · C4 → C3, K2 · gains `cdn_network` (from the pinned address's ASN through `cdn_networks`).
- CT-072 (changed) · F5 → I3, I4, Agent Monitors · error set gains `CURSOR_LIMIT_REACHED` (retryable, `retry_after`).
- CT-048 (changed) · notices registry gains `PACKAGE_UNKNOWN` (`extended`).
- CT-383 (rows) · four fixture rows; the id form `<ROW>-FX-<n>`.
- CT-389 (rows) · F6, G2 and I5 hook rows.
- CT-360 (rows) · drills `D3-FD-11`, `C3-FD-13`, `C5-FD-12`, `C6-FD-13`, `J1-FD-13`.

### Invariants

- INV-X10-a (refines INV-31): one cell is one node; every request for a host is admitted by one gateway process on the node that holds the vbucket's epoch view.
- INV-X10-b (new): no priority inversion at a gateway.
- INV-X10-c (new): a predicted template never feeds extraction, and authorizes render-direct only above the support and purity thresholds.
- INV-X10-d (extends INV-168): domain and CDN 429 signals only lower or freeze.
- INV-X10-e (new): `CapabilityHeuristic@v` changes toward firing less only with K3 review.

### Conflicts

- CF-X10-1 · `28_E5` §0 states per-cycle forcing as ≈ 33.7 TB/day, but D11's 3.5-day cycle gives ≈ 67.9 TB/day on worksheet v3. "Forced compactions are the exception" understates the deadline effect · resolved by D8.
- CF-X10-2 · `18_C4` D1 and ADR-004 D3 ("a cell is a node"; "cell layout unchanged") vs `H:egress_gateway_nodes_provisioned` = 42 for 15 cells · resolved by D1.
- CF-X10-3 · ADR-007's "about 320 QPS" crossover (price book v1) vs ≈ 275 QPS on price book v2 · resolved by D15 (the worksheet line governs).

### Open questions

- Closed (on fold-back): O5-crawl-3, -5, -6, -9, -17 (lookup line and weighting); O5-end-to-end-9; O5-ke-query-16; O5-hybrid-4, -20, -21; O4-separation-7; the §IV.1.7.5, §V.3.9 and §XI.2.12 markers; the §VI.1.2 DI-235/236 GAP. OQ-452 closes on the formula, with `snapshot_qps` still hypothetical. OQ-299 (OQ-I5-6) closes when X13 applies DI-394.
- Opened: OQ-X10-1 (CDN detector thresholds), OQ-X10-2 (content-cache hit latency for lite), OQ-X10-3 (hallucinated names later registered by squatters), OQ-X10-4 (cursor caps per plan tier).

### Risks

- RK-X10-1 · SP-4's breadth withholds demand-only admission from some benign URLs, so demand-driven coverage shrinks. *Mitigation:* the K1 firing-share report, and independent discovery still admits them.
- RK-X10-2 · Lite's light rerank runs on partial content when T1 cache hits fall. *Mitigation:* the T0 pin, `lite_content_partial_share` and the K1 lite slice switch.
- RK-X10-3 · 39 cells fragment connections to third-party subresource hosts, raising TLS work. *Mitigation:* ADR-004's 6 ms per-request revisit trigger.

### Design inputs

- DI-X10-1 (cells), DI-X10-2 (gateway priority), DI-X10-3 (template prediction), DI-X10-4 (429 signals), DI-X10-5 (near-dup lines), DI-X10-6 (removal and purge lines), DI-X10-7 (cursor caps), DI-X10-8 (lite budget and T0 pin): proposed; X13 applies them (§Capacity inputs for X13).
- To be applied by X13 (existing ids): DI-235, DI-236 (re-mapped to Coldline and Nearline), DI-272…276, DI-330, DI-394, DI-395.
