# 54_K3 — Security, legal and compliance: what the design must enforce

**Stream:** K (cross-cutting)
**Ledger rows covered:** K3
**Researched:** 2026-11-30
**Author:** W3 row worker (Opus 5.5)
**Depends on notes:** `17_C3` (politeness and identity), `28_E5` (backfill, migration and removal; the prompt's "27_E5" resolves to this file, because `27_E4` is the E4 note), `50_J1`, `51_J2` (gateway, tenancy, ZDR), `14_B3` D11 (removal model, frozen at G1 as CT-B3-07 + INV-4), `18_C4` D4–D5 (identity and destination guard), `19_C5` D4/D6 (renderer isolation), `45_I4` D13 (job retention, ZDR), the syntheses Y2, Y3, Y5, Y6, Y9 and Y10, and the registers (invariants, contracts, open questions).
**Confidence overall:** medium-high. The mechanisms are high: they compose decisions the plane notes already made, and they rest on primary statute text, an RFC and specifications read in this row. The legal positions are medium: they come from the text of the statutes, not from counsel. Nothing here is legal advice. Every legal clock and hold is a PROPOSED parameter that counsel ratifies.

---

## Verdict

1. **K3 is mostly a ratifier.** The plane notes already enforce almost everything the row asks for. B3 and E5 cover removal, C3 and C4 cover robots and identity, C4 the destination guard, C5 renderer isolation, J2 ZDR, and I1, I2 and H5 prompt injection. K3 adds four things:
   - **the removal service itself:** intake, validation, decision and the requester lifecycle in front of CT-B3-07;
   - **legal holds:** the one sanctioned override of purge;
   - **four registers**, each checked statically and by a drill: an egress register, an untrusted-input isolation register, a secret-custody register and an artefact-attestation policy;
   - **positions on ~20 open questions** that the plane notes routed to K3.

   K3 adds no new stack. The removal service sits where HLD v1 draws it (Y2 §4.1, §4.2).
2. **Removal intake is the hard part, and it splits by trust.** Machine-detected bases (noindex, `search=n`, policy, vendor withdrawal, tenant delete and E5's derived suppressions) are decided automatically with a zero intake delay. Owner requests are self-service once the requester proves control of the host. Legal takedowns and erasure requests go to a review queue, which has its own clock (**RM0**: receipt → decision, ≤ 5 business days target, ≤ one month hard, from GDPR Art. 12(3); F5). The RM0 queue is what stops the removal channel from becoming an attack. RM1 (≤ 15 min) starts only at the decision (D1, D2).
3. **Suppressions commute, lifts do not.** A suppression is an add to a grow-only set, idempotent on `(scope, basis, request_id)`. Adds therefore merge in any order, and **any region may insert an emergency suppression while the home region is down**. Lifting is removal *from* the set, so lifts stay with the home-region single writer and its fenced epoch. Removal keeps working through a home outage and no lift can be lost or reordered. This is the one place K3 refines HD-10's single write region (D1; proposed INV-K3-b).
4. **Erasure is global by default, because an API cannot geo-block.** Google v CNIL requires de-referencing across all Member State versions, using measures that "effectively prevent or, at the very least, seriously discourage" access (F6). Our caller is an application, not an end user, so the end user's location is unknown at the API. An EU-only suppression could not be enforced, so an erasure suppression is `region_scope: global`. Region-scoped suppressions exist only for orders that name a jurisdiction we can map to a serving region (D2).
5. **The design's working legal reading (counsel to confirm): a copyright takedown of crawled content is a location-tool notice, not hosted material.** Because Contents serves cached full text, §512(b) or §512(c) may apply as well as §512(d). §512(d) asks an information location tool to "remove, or disable access to" the *reference or link*. §512(g) put-back applies to material residing at a subscriber's direction (F4). So for crawled pages:
   - read-time suppression satisfies the takedown;
   - there is **no purge hold** (this resolves CF-094 and CF-E5-5);
   - a put-back is a lift followed by a re-fetch.

   Only tenant-uploaded private corpora (Q-33, C3 tier) are hosted material. They get the 10–14 business-day put-back hold (D3).
6. **Personal data is enforced in the schema.** On shared person entities, Art. 9 special-category predicates are refused by a schema lint and contact predicates are excluded (resolves OQ-163). An erased person keeps only salted, hashed do-not-resurrect keys (resolves OQ-187). Every observation carries an `acquisition_basis`, so bootstrap datasets whose terms forbid harvesting personal information (Common Crawl ToU (l), F10) never feed person extraction (D4; resolves OQ-078).
7. **ZDR's terminal hold is Exa-exact at 10 minutes, a newly found contract.** Exa's Agent docs (retrieved 2026-11-30) state that ZDR "run data is available while the run executes and for up to 10 minutes after it reaches a terminal state" (F2). That **contradicts** `45_I4` D13's "outputs 24 h (exact)" and `51_J2`'s "≤ 1 h or first retrieval". It also resolves OQ-311.

   ZDR overrides everything except a legal preservation duty. Only the CSAM class can carry one (18 U.S.C. §2258A(h): preserve one year after a report; F9). That class has a sealed legal-hold capture. Every other category keeps J2's hash-plus-verdict evidence (resolves OQ-309) (D6).
8. **Every egress point is registered.** Only two kinds of component open a socket to a host chosen by untrusted input: the C4 gateway, which also carries the renderer's traffic, and the I4 webhook dispatcher. Both run C4's guard library. Every other egress (LLM providers, vendor feeds, Connect providers, the DROP-style lists, the secret-scanning intake) goes to an **allow-list** of named endpoints. Default-deny network policy is checked against the register (D7; INV-K3-c). A TLS failure on an `https` URL is a typed fetch failure, never retried insecurely (resolves OQ-085).
9. **Untrusted bytes are parsed only where no secret and no route exist** (INV-K3-d). There are three isolation tiers:
   - microVM-class for the renderer and active-content converters;
   - process sandboxes for parsers;
   - data-flow isolation for LLM readers (INV-129).

   There is no code-execution tool at C0 (D8).
10. **Secrets live in one custody register** (D9). Root keys sit in an HSM-backed regional KMS. Purpose-bound keys follow the hierarchy: crawler signing (monthly), the API-key pepper (dual-indexed rotation), per-team envelope keys (shredded on tenant delete), webhook secrets and provider credentials. No secret reaches a worker that parses untrusted content.

    On a verified leak, a data-plane key is set to `exposed`: spend is clamped at once and the key is revoked at 1 h. A service key is revoked immediately. That reconciles CF-158 and OQ-310.
11. **Supply chain** (D10):
    - **C0:** SLSA Build L2, with signed provenance from a hosted build.
    - **Design point:** L3.
    - **Deploy:** signature-verifying deploy admission.
    - **Models:** content-addressed and in non-executable formats only (no pickle; F12), with the licence gate.
    - **Policy artefacts:** signed and reviewed (IANA registries, PSL, robots matcher, CDN ASN lists, usage mapping).
    - **Browser patching:** critical renderer CVEs patched within 72 h.
12. **Robots posture is never more permissive than `*`.** Exa's documented chain is own token → major engines → `*`. On C3-FD-3 (`* Disallow /` + `Googlebot Allow /`), that chain would crawl a site that has excluded everyone except Google. K3 keeps Exa's chain when it is at least as restrictive as `*`. Where a major-engine group is *more permissive* than `*`, `*` governs. This is a q-candidate, because it departs from Exa's documented behaviour (D5; OQ-348).

**Invariants upheld:** INV-4, INV-5, INV-8 (with its one exception), INV-9, INV-10, INV-12, INV-15, INV-16, INV-32, INV-33, INV-34, INV-37, INV-52, INV-67, INV-68, INV-79, INV-85, INV-100, INV-129, INV-147, INV-148, INV-149, INV-165, INV-166, INV-167. **Proposed here:** INV-K3-a (every suppression has a basis and evidence), INV-K3-b (adds commute, lifts are single-writer), INV-K3-c (registered egress only), INV-K3-d (untrusted bytes parsed without secrets or routes), INV-K3-e (only attested, non-executable artefacts load), INV-K3-f (legal hold is the only override of purge, and it is scoped, dated and audited), INV-K3-g (policy signals compose most-restrictively) (§11).

---

## 0. Requirements

**Functional.** The design must:
- (R1) accept removal requests on every basis CT-B3-07 names. That means machine directives plus owner, legal, erasure, policy, vendor and tenant requests. Validate them, decide them, and drive them to RM1 suppression and RM2 purge with receipts. Answer the requester (ledger row: "takedown/DMCA, privacy (RTBF propagation)").
- (R2) make erasure reach every copy: index, heads, KE, job outputs, caches, backups and external processors. This is E5's closure, plus the external-processor class this note adds.
- (R3) hold what the law requires to be preserved (legal hold) without weakening INV-4.
- (R4) enforce the acquisition posture: robots, no circumvention of access controls, honest identity (C3, C4, C5), usage preferences and TDM reservations, dataset terms.
- (R5) enforce data-handling classes (ZDR, `hipaa_like`, residency) on every sink (J2), including the parts the plane notes left open.
- (R6) prevent SSRF from any surface that takes a URL, and contain hostile content: renderer, parsers, LLM readers.
- (R7) keep every secret in a registered custody with rotation, detection of leaks and revocation.
- (R8) ensure that only attested code, models and policy artefacts run.

**Non-functional.**
- **Removal is a safety property, but the removal channel is an attack surface.** Over-removal (a competitor's fake takedown) and under-removal (a missed copy) are both failures.
- **Never disclose suppression per item** (`14_B3` D11 §10; the one INV-8 exception). That includes the status code: no 451 (F11).
- **The hot path is unchanged.** K3 adds no RPC to serving. Enforcement stays in-memory deny-set probes (B3 N8).
- **Every legal parameter is a parameter.** Clocks, holds and region scopes are config in a versioned basis-policy table (CT-K3-3), so counsel can change them without redesign.
- **Proportionality (the ledger's "no compliance ocean-boiling").** No certification programme, no DPIA template, no policy prose. Only mechanisms that a test can check.

**Boundaries (who enforces what).**
- **B3:** the record and its semantics (frozen).
- **E5:** closure, purge and receipts.
- **H2, G5, F5, I4, C6 and J2's region-local cache:** read-time enforcement.
- **C3:** the policy artefacts.
- **C4:** guard and signing.
- **C5:** the sandbox.
- **J1/J2:** keys, ZDR and abuse.
- **K2:** measures and drills.
- **K3:** intake, bases and clocks, holds, the four registers and the legal-facing text.

---

## 1. Numbers (worksheet rows cited; new inputs labelled)

| # | Quantity | Value | Unit · population | Kind | Source / derivation | Decision it drives |
|---|---|---|---|---|---|---|
| N1 | Removal volume | 10⁶ URLs/month ≈ 0.39 URL/s; 10⁷ observation records/month | URLs; records | hypothetical (E5) | `28_E5` §0 (from `24_E1`) | the removal service's write rate is trivial; its cost is human review |
| N2 | Deny set | 10⁷–10⁹ keys; 10⁸ keys ≈ 125 MB as a ~1% FPR filter, ≈ 1.6 GB exact | keys | derived (E5) | `14_B3` N8 | read-time authority is affordable; no new tier |
| N3 | Deny probes | 10⁶–10⁷ /s per region | probes | derived (E5) | `14_B3` N8 | probes stay in memory; K3 adds none |
| N4 | Intake mix (new, PROPOSED) | ≥ 90% of suppressed URLs arrive by machine bases (noindex, policy, dead pages are not removals); human-reviewed requests ≈ 10⁴/month, each naming ≈ 10 URLs (≈ 10⁵ URLs) | requests; URLs | hypothetical (E5) | no public per-engine figure was readable (F14: Google's Transparency Report is a JavaScript shell) | the review queue is sized as a parameter |
| N5 | Review effort (new) | ≈ 5 reviewer-minutes per request → ≈ 830 h/month ≈ 5 FTE at 10⁴ requests | reviewer-hours | hypothetical (E5) | N4 × 5 min | staffing is a parameter (like Y6 Q-F); lower capacity lengthens RM0, never weakens validation |
| N6 | Suppression record size | ≈ 96 B on the wire (hashed scope 16 B, ids, basis, epoch, region, times) | bytes/record | derived (E5) | §4 | 10⁶ records/month ≈ 96 MB/month in the broadcast log |
| N7 | Epoch cadence (new) | one epoch per 10 s when non-empty, plus an immediate epoch on an expedited basis | epochs | PROPOSED | D1 | broadcast p99 ≤ 2 min leaves ≥ 10 min of the 15 min RM1 for caches and acks |
| N8 | RM1 budget split (new) | decision → epoch ≤ 10 s; epoch → every enforcement point applied p99 ≤ 2 min; result-cache residue ≤ 10 min (TTL, E5 class 18) but filtered at read time; slack ≈ 3 min | seconds | PROPOSED | `14_B3` D11 (RM1 p99 ≤ 15 min), `28_E5` D9 | every term fits; D_max = 10 min is the fail-closed edge |
| N9 | RM2 | ≤ 30 days, D_force = day 20 | days | PROPOSED (E5) | `28_E5` D11 | ratified (D2) |
| N10 | RM0 (new) | automated bases: 0; verified owner: ≤ 1 h; legal and erasure: ≤ 5 business days target, ≤ one month hard (+ two with notice) | time from receipt to decision | PROPOSED; anchored on GDPR Art. 12(3) | F5 | separates the review clock from RM1 |
| N11 | Expedited lane | court order or a deadline < RM2: decision ≤ 24 h, purge ≤ 72 h | hours | PROPOSED | `28_E5` D11 expedited path | the forced-compaction cost is accepted only here |
| N12 | Gateway connections guarded | ≈ 1.44×10⁵ attempts/s at peak, plus ≈ 93 gateway requests per render | connections | derived | `17_C3` §1, Y3 | the guard is a library on the gateway, not a service |
| N13 | Key-removal verification bound | ≈ 10 min (directory cache 300 s + signature expiry 300 s) | seconds | derived | `17_C3` D10 (N13) | the leaked-signing-key drill target |
| N14 | API-key revocation | ≤ 10 s p99 fast-path deny list; epoch ≤ 60 s for everything else | seconds | PROPOSED (J1/J2, Y10 X-2) | `50_J1` D2, `51_J2` D1 | adopted |
| N15 | ZDR terminal hold | 10 min after terminal | minutes | **E2, Exa-exact** | F2 | replaces 24 h and 1 h |
| N16 | CSAM preservation | 1 year after a report | days | E4 (statute) | F9 | the only legal-hold capture that overrides ZDR |
| N17 | Breach notification | ≤ 72 h to the authority where feasible | hours | E4 (statute) | F5 (Art. 33) | the sink registry and citation index must enumerate affected data within hours |
| N18 | Crawler key rotation | monthly; next key ≥ 7 days before use | days | PROPOSED (C3) | `17_C3` D10 | custody register row |

**Worksheet deltas proposed** (for B2/X1 under REQ-B2-16): `removal_requests_reviewed_month` = 10⁴; `review_min_per_request` = 5; `rm0_business_days` = 5; `deny_epoch_s` = 10; `zdr_terminal_hold_min` = 10; `csam_preserve_days` = 365. Each one is labelled hypothetical or E2/E4 as above.

---

## 2. Findings (fresh evidence read in this row)

### F1 — Exa's security surface: SOC 2 Type II, plan-gated ZDR and HIPAA, a sanctions block at the WAF, and Websets excluded from ZDR

**Claim:**
- The Security Overview states "SOC 2 Type II certified". ZDR is available on Growth and Enterprise plans and HIPAA on Enterprise only. A Trust Center holds SOC 2 reports and a DPA.
- Exa "blocks API access from sanctioned or otherwise restricted countries and regions, including Crimea, Cuba, Iran, North Korea, Russia, Syria, Ukraine, and Venezuela". Those requests "may be blocked by Cloudflare before they reach Exa", and the response may be "a Cloudflare WAF block page with a Ray ID instead of the standard Exa API error JSON".
- The ZDR page has a per-product table: Search, Contents, Agent and Answer are available; **Websets is "Not currently supported"**. ZDR is "enabled per team".
- The HIPAA page:
  - the mode is selected per request with `"compliance": "hipaa"`, and on a team without it the API returns `403 FEATURE_DISABLED`;
  - the mode is recognised only on `/search` and `/contents`, and other endpoints reject the field;
  - it supports "cached retrieval only": `lite`, `fast` or `instant`, `text` or `highlights`, no `summary`, and no live-fetch freshness;
  - incompatible requests return `400 INVALID_REQUEST_BODY`;
  - "Exa does not persist PHI".

**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/admin/security/overview.md`, `https://exa.ai/docs/admin/security/zero-data-retention.md`, `https://exa.ai/docs/admin/security/hipaa.md`, all found via `https://exa.ai/docs/llms.txt`.
**Retrieved:** 2026-11-30T04:04:02Z (overview, ZDR), 2026-11-30T04:04:03Z (HIPAA), 2026-11-30T04:03:57Z (llms.txt)
**Implication for the spec:**
- J2's data classes (`standard`, `zdr`, `hipaa_like`) and its edge geo-block are Exa-consistent.
- The HIPAA-like profile is *feature removal on shared infrastructure*: cached retrieval only, no live fetch, no generative summary. That is the same shape as ZDR (J2 D6). K3 adds no stack for it.
- The ZDR × Websets refusal is Exa-exact (OQ-284 stays an operator question about residency defaults).

**Outline delta:** CONFIRMS `51_J2` D6, D7 and §5.9; CONFIRMS Y10 §4.1 S5 matrix.

### F2 — Exa Agent under ZDR: run data is retrievable for up to 10 minutes after a terminal state, `previousRunId` is refused, and only four Connect providers are eligible

**Claim:** The Agent quickstart's "Zero Data Retention" section states:
- "Run data is available while the run executes and for up to 10 minutes after it reaches a terminal state. After that window, the run cannot be retrieved."
- Callers should stream (`Accept: text/event-stream`) "or poll asynchronous runs within the retention window".
- "`previousRunId` is not available; requests that include it return a `400` error".
- `dataSources` can include only ZDR-eligible Connect providers. Four are named (`fiber`, `baselayer`, `macrobond`, `jinko`), and any other provider returns "a `400` error that names it".

**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/agent/quickstart.md` (section "Zero Data Retention").
**Retrieved:** 2026-11-30T04:08:14Z
**Implication for the spec:**
- The ZDR terminal job-output hold is **10 minutes, Exa-exact**. OQ-311 and OQ-J2-6 are closed.
- REQ-I4-32's "outputs 24 h" and REQ-J2-07's "until first retrieval or ≤ 1 h" both change to 10 min. A conflict is registered: `45_I4` D13 labelled its 24 h "exact", which this fetch contradicts. The text may have changed after I4's read. Under Q-20 that makes this a delta, and X2 records it.
- The eligible-provider list is data. It belongs in CT-056's provider registry, flagged `zdr_eligible`.

**Outline delta:** CONTRADICTS `45_I4` D13 and REQ-I4-32 (24 h); CORRECTS `51_J2` REQ-J2-07 (1 h); CONFIRMS I4's no-replay and `previousRunId` refusal.

### F3 — Exa's removal and privacy texts: noindex at re-fetch, email contact "from the domain", a processor carve-out, and a Delete Act disclosure; the terms of service are a PDF this row could not read

**Claim:**
- **Crawler page** ("Last Updated: November 13, 2026"):
  - "robots.txt controls crawling, not indexing"; a `noindex` page is dropped after its next re-fetch.
  - Public content only: no bypassing of logins, paywalls or CAPTCHAs, and no form submission (paraphrased).
  - Contact is `support@` email, ideally sent from the domain concerned, which eases verification (paraphrased).
- **Privacy Policy** ("Last updated: June 29, 2026"):
  - it does not apply to content processed on behalf of business customers, where Exa acts "as a processor or service provider";
  - it describes "publicly available data" (such as names, job titles and company affiliations) used to provide and improve the products, including training and fine-tuning models (paraphrased);
  - it offers a California Delete Act disclosure of the previous calendar year's consumer data requests (paraphrased).
- **The terms of service:** `https://exa.ai/terms` returned a PDF (8 pages) whose fonts use a custom subset encoding. Text extraction produced cipher text, and no PDF renderer was available. INACCESSIBLE. *Public-edition note (2026-12-01): the terms were read after this note was written. The operator's ruling Q-51 (ADR-081) follows from them: the public edition publishes no result of a live call to the reference API, and any build-time call to it needs the reference provider's written permission.*

**Status:** VERIFIED (crawler page, privacy policy); INACCESSIBLE (terms: "PDF document, version 1.3, 8 pages"; stream text in a subset font encoding; `pdftotext`/`pdftoppm` not installed)
**Evidence class:** E2
**Evidence:** `https://crawler.exa.ai/`; `https://exa.ai/privacy-policy`; `https://exa.ai/terms`
**Retrieved:** 2026-11-30T04:04:19Z (crawler), 2026-11-30T04:04:17Z (privacy), 2026-11-30T04:04:18Z (terms)
**Implication for the spec:**
- Exa's documented *owner* channel is email with domain-based verification. Our owner console with DNS or file proof (D3) is a mechanised version of the same idea, at the C1 tier. Exa documents no takedown form, erasure form or clock: **unknown, not absent**.
- The processor carve-out matches our split. For tenant data (jobs, private corpora) we act for the customer, so tenant-delete is crypto-shredding (J2 D3). For public-web data we are the controller, so we run the erasure intake.
- The training use of public data is Exa's. We train nothing (HD-9), so our privacy text must not claim it.
- The Delete Act line suggests that Exa treats California data-broker obligations as relevant to it. Whether Exa is a registered broker is **unknown**. D4 keeps a DROP-style list ingest as an extension.

**Outline delta:** CONFIRMS `14_B3` F10 and `28_E5` F9; EXTENDS with the processor/controller split.

### F4 — 17 U.S.C. §512: location tools "remove, or disable access to" the reference; notices must identify the link; caching has its own removal condition; put-back is for subscriber-hosted material; eligibility needs a repeat-infringer policy and "standard technical measures"

**Claim:**
- **§512(d)** (information location tools: "a directory, index, reference, pointer, or hypertext link"):
  - no liability if the provider, on knowledge or notice, "acts expeditiously to remove, or disable access to, the material";
  - for a notice, the identification is "of the reference or link … that is to be removed or access to which is to be disabled, and information reasonably sufficient to permit the service provider to locate that reference or link".
- **§512(c)(3)(A)** lists the elements a notice must contain "substantially". §512(c)(2) requires a **designated agent** whose contact details are made available on the service and provided to the Copyright Office. A notice that fails some elements but substantially complies with clauses (ii)–(iv) obliges the provider to "promptly attempt to contact" the sender.
- **§512(b)(2)(E)** (caching): remove or disable access to cached material "expeditiously" on notice, but only if the material has already been removed from the originating site or a court has ordered that, and the notice says so. **§512(b)(2)(D)**: if the origin conditions access (a fee, a password), the cache permits access "only to users … that have met those conditions".
- **§512(g)(2)(C)**: after a counter-notice, the provider "replaces the removed material … not less than 10, nor more than 14, business days" later, unless suit is filed. This sits in the subscriber-material provisions of §512(g).
- **§512(i)(1)**: eligibility requires a reasonably implemented policy "for the termination in appropriate circumstances of … repeat infringers". The provider must also accommodate and not interfere with "standard technical measures".

**Status:** VERIFIED (statutory text; not legal advice)
**Evidence class:** E4
**Evidence:** `https://www.law.cornell.edu/uscode/text/17/512` (re-fetched; `28_E5` F8 read it earlier)
**Retrieved:** 2026-11-30T04:05:27Z
**Implication for the spec:**
- The removal service validates the (c)(3) elements at intake. If clauses (ii)–(iv) are present and others are missing, it asks for more (D3).
- Working legal reading (counsel to confirm): crawled pages are location-tool and cache material, so suppression is the remedy and the scope is exactly the listed references (E5 D10's never-expand rule is confirmed). A §512(b)(2)(E)-style notice ("the origin removed it") is satisfied by suppression plus a refetch-confirm.
- Put-back holds apply to **tenant-hosted** material only (D3).
- The repeat-infringer duty applies to **tenants who upload** (private corpora). It becomes a strike counter on team standing (CT-294), reusing J2's abuse machinery.
- Our crawler does not interfere with paywalls (F3, C4 D4), which keeps (b)(2)(D)'s condition by construction.

**Outline delta:** CONFIRMS `28_E5` F8; RESOLVES CF-094 / CF-E5-5 (no hold for crawled content).

### F5 — GDPR: erasure without undue delay, reasonable steps for copies, recipient notification, a one-month clock, objection, special categories, security of processing and a 72 h breach clock

**Claim:**
- **Art. 17(1):** erasure "without undue delay". **Art. 17(2):** where data were made public, take "reasonable steps, including technical measures" to inform controllers processing "any links to, or copy or replication of" them. **Art. 17(3)(a):** an exemption "for exercising the right of freedom of expression and information".
- **Art. 12(3):** act "without undue delay and in any event within one month", extendable "by two further months". **Art. 12(5):** for "manifestly unfounded or excessive" requests, the controller may charge a fee or refuse, and "shall bear the burden of demonstrating" that character.
- **Art. 19:** communicate erasure "to each recipient to whom the personal data have been disclosed, unless this proves impossible or involves disproportionate effort".
- **Art. 21(1):** the right to object to processing based on Art. 6(1)(e) or (f). The controller stops "unless the controller demonstrates compelling legitimate grounds".
- **Art. 9(1):** processing data "revealing racial or ethnic origin, political opinions, religious or philosophical beliefs, or trade union membership", genetic data, biometric identification data, health data, and "sex life or sexual orientation" is prohibited. **Art. 9(2)(e)** exempts data "manifestly made public by the data subject".
- **Art. 32(1)** lists "pseudonymisation and encryption", "the ability to restore … in a timely manner", and "a process for regularly testing".
- **Art. 33(1):** notify a breach "without undue delay and, where feasible, not later than 72 hours".

**Status:** VERIFIED (regulation text; not legal advice)
**Evidence class:** E4
**Evidence:** `https://gdpr-info.eu/art-17-gdpr/`, `…/art-12-gdpr/`, `…/art-19-gdpr/`, `…/art-21-gdpr/`, `…/art-9-gdpr/`, `…/art-32-gdpr/`, `…/art-33-gdpr/`
**Retrieved:** 2026-11-30T04:05:28Z (17), 04:05:29Z (12, 19), 04:05:30Z (33), 04:05:31Z (32, 21), 04:10:30Z (9)
**Implication for the spec:**
- **Clocks:** RM0 ≤ one month as a hard bound (D2).
- **Refusals:** an erasure decision records the 17(3)(a) balancing outcome as a reason code. An excessive-request refusal records its evidence, because the burden of proof is ours.
- **Objection:** Art. 21 objection is an `erasure` sub-basis (`objection`) with the same reach.
- **Special categories:** Art. 9 categories become a schema-level `sensitivity` flag that keeps such predicates off shared person entities (D4). The "manifestly made public" exemption is not something a crawler can verify, so we do not rely on it.
- **Recipients:** Art. 19 recipients are the tenants holding job outputs that quote the person. The citation index keeps them enumerable, and notice is a q-candidate (OQ-064; D6).
- **Security:** Art. 32/33 make restore drills and enumeration-within-hours design requirements (D9, §9).

**Outline delta:** CONFIRMS `14_B3` F10 and `28_E5` F8; EXTENDS with Arts. 9, 21, 32 and 33.

### F6 — Google v CNIL (C-507/17): de-referencing need not be worldwide, but must cover the versions for all Member States, with measures that effectively prevent or seriously discourage access

**Claim:** The Grand Chamber ruled that a search engine operator granting de-referencing under GDPR Art. 17(1) need not de-reference on all versions of its search engine, only on the versions corresponding to all the Member States. Where necessary it must use measures that "effectively prevent or, at the very least, seriously discourage" a search from a Member State on the data subject's name from reaching the links. The judgment also records that CNIL regarded Google's IP-based geo-blocking proposal as insufficient.
**Status:** VERIFIED (judgment text; not legal advice)
**Evidence class:** E4
**Evidence:** `https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62017CJ0507` (operative part; paragraphs on geo-blocking)
**Retrieved:** 2026-11-30T04:05:32Z
**Implication for the spec:**
- **Why we cannot scope to the EU.** Our "version" is an API region, and our caller is an application whose end users can be anywhere. Our "measures" cannot see an end user's location, so a jurisdiction-scoped suppression is unenforceable.
- **What erasure looks like.** Erasure suppressions are global (D2). Name-query scoping (de-referencing only for searches on the person's name) cannot be expressed over agent queries. Erasure therefore suppresses the listed URLs for every query, which is stricter than Google's de-referencing. The extra cost is over-suppression: a URL is hidden from unrelated queries too.
- **The trade-off:** this over-suppression is a q-candidate.

**Outline delta:** EXTENDS `14_B3` D11 (`region_scope` default for erasure).

### F7 — EU text and data mining: the Art. 4 exception holds only if rights are not "expressly reserved … by machine-readable means"; GPAI providers must honour Art. 4(3) reservations

**Claim:**
- Directive (EU) 2019/790 **Art. 2(2)** defines "text and data mining" as "any automated analytical technique aimed at analysing text and data in digital form in order to generate information which includes but is not limited to patterns, trends and correlations".
- **Art. 4(1)** grants an exception for "reproductions and extractions of lawfully accessible works … for the purposes of text and data mining". **Art. 4(2)** allows retention "for as long as is necessary". **Art. 4(3)** applies the exception only if use "has not been expressly reserved by their rightholders in an appropriate manner, such as machine-readable means in the case of content made publicly available online".
- AI Act **Art. 53(1)(c)** requires providers of general-purpose AI models to "put in place a policy to comply with Union law on copyright … and in particular to identify and comply with, including through state-of-the-art technologies, a reservation of rights expressed pursuant to Article 4(3)". **Art. 53(1)(d)** adds a public "sufficiently detailed summary about the content used for training".

**Status:** VERIFIED (legal text; not legal advice). This closes `17_C3` F8's INACCESSIBLE EU text.
**Evidence class:** E4
**Evidence:** `https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32019L0790` (Arts. 2, 4); `https://artificialintelligenceact.eu/article/53/`
**Retrieved:** 2026-11-30T04:05:32Z (DSM), 2026-11-30T04:05:33Z (AI Act)
**Implication for the spec:**
- KE claim extraction (F2) is "automated analytical technique … to generate information" on its face. Indexing for retrieval arguably is too.
- C3 already records reservations per observation (CT-337, `UsagePreference`).
- **What K3 changes.** K3 widens C3 D11's mapping so that an **express machine-readable reservation** excludes the page from KE claim extraction and from generative inputs, while leaving search indexing as the vocabulary's `search` category allows. A reservation counts as express when it is `ai-use=n` in IETF `Content-Usage`, `ai-input=no` in `Content-Signal`, or the CDN's Art. 4 reservation text.
- **Whether indexing is TDM** is a legal question for the operator (q-candidate). The mapping is a policy artefact, so ruling either way needs no re-crawl.
- **AI Act Art. 53** binds GPAI *model providers*. We train nothing (HD-9). Our external LLM providers are bound, and we are not. That is one more reason never to train (and to say so in the purpose statements, C3 D10).

**Outline delta:** CLOSES `17_C3` F8 INACCESSIBLE; EXTENDS `17_C3` D11 mapping (KE extraction joins generative inputs).

### F8 — California Delete Act: from 1 August 2026, data brokers must pull the DROP deletion lists at least every 45 days

**Claim:** The CPPA's data-broker page states:
- "Under the Delete Act, beginning August 1, 2026, data brokers must access the 'accessible deletion mechanism' at least once every 45 days and process consumer deletion requests, subject to limited exceptions (Cal. Civ. Code 1798.99.86(c))".
- The platform is "the Delete Request and Opt-Out Platform (DROP)", and lists can be downloaded "manually or via API".
- A data broker is a business that "knowingly collect[s] and sell[s] to 'third parties the personal information of a consumer with whom the business does not have a direct relationship'".

`https://privacy.ca.gov/data-brokers/` returned 403 and is INACCESSIBLE, so the list format (for example, hashed identifiers) is unread.
**Status:** VERIFIED (CPPA page); INACCESSIBLE (privacy.ca.gov: HTTP 403)
**Evidence class:** E4
**Evidence:** `https://cppa.ca.gov/data_brokers/`; `https://privacy.ca.gov/data-brokers/`
**Retrieved:** 2026-11-30T04:05:33Z (CPPA), 2026-11-30T04:06:25Z (403)
**Implication for the spec:**
- **Applicability.** Whether a people-search API is a "data broker" is a legal question. The Websets/people vertical (person enrichment returned to tenants) is the closest fit.
- **The cost of supporting it is one adapter.** A list-ingest channel matches list identifiers against the KE person strong-key index (CT-183) and emits `erasure` suppressions with entity scope on a ≤ 45-day cadence.
- **Tier.** Extension, C2, off by default (D4).
- **The format is unread**, so the matching key is an assumption.

**Outline delta:** NEW (no plane note covers data-broker list deletion).

### F9 — 18 U.S.C. §2258A: report apparent CSAM after actual knowledge, with no duty to scan; preserve the reported contents for one year

**Claim:**
- A provider "shall, as soon as reasonably possible after obtaining actual knowledge" of apparent violations, report to the CyberTipline (§2258A(a)(1)).
- "Nothing in this section shall be construed to require a provider to … affirmatively search, screen, or scan" (§2258A(f)(3)).
- A completed report "shall be treated as a request to preserve the contents provided in the report for 1 year". Pub. L. 118–59 "substituted '1 year' for '90 days'".
- Preserved materials must be kept "in a manner that is consistent with the most recent version of the Cybersecurity Framework" from NIST (§2258A(h)).

**Status:** VERIFIED (statutory text; whether a search API is a "provider" under §2258's definitions is a legal question this row does not answer)
**Evidence class:** E4
**Evidence:** `https://www.law.cornell.edu/uscode/text/18/2258A`
**Retrieved:** 2026-11-30T04:07:29Z
**Implication for the spec:** This is the one category where preservation can legally override both purge and ZDR. The design must therefore provide:
- a `policy:csam` suppression basis with reach "suppress everywhere" and **purge deferred by a sealed legal hold**;
- a preservation store that is access-controlled, audited and not readable by serving (D6, D11);
- no extra derived copies: J2's content-policy hook (S6) refuses and records hash plus verdict, as for every class.

What the design does not require is scanning beyond the classifiers the plane notes already run. Running them is a policy choice, not a statutory duty (F9 (f)(3)).
**Outline delta:** RESOLVES OQ-309 (hash plus verdict suffices except where a preservation duty attaches).

### F10 — Common Crawl's terms: crawled content may carry the owners' separate terms; harvesting personal information "for use separately from the Crawled Content" is prohibited

**Claim:**
- The Terms of Use ("LAST UPDATED: March 7, 2024") state that "your use of the Crawled Content signifies your binding acceptance of the ToU". Materials in the crawl "may be subject to separate terms of use or terms of service from the owners of such Crawled Content".
- Users agree not to use it for "(l) collecting or harvesting any personally identifiable information or personal information for use separately from the Crawled Content", or for "(k) violating any applicable … law".

**Status:** VERIFIED
**Evidence class:** E4 (third-party dataset terms)
**Evidence:** `https://commoncrawl.org/terms-of-use`
**Retrieved:** 2026-11-30T04:06:52Z
**Implication for the spec:**
- A bootstrap dataset (Q-15's public open-crawl sample for S0) brings terms with it.
- KE person extraction builds person entities: personal information extracted for use separately from the crawl. That is the use clause (l) names.
- So an observation carries `acquisition_basis = bootstrap:<terms_id>`. A dataset-terms registry compiles each terms id into the same `license_class` machinery F2 uses (CT-178), and a `no_pii_harvest` class bars person-claim extraction.
- Re-fetching the URL under our own crawler gives a fresh observation with basis `own_crawl`. That observation is unaffected (D4; resolves OQ-078).

**Outline delta:** NEW; EXTENDS `30_F2` D9 (licence classes) to dataset terms.

### F11 — RFC 7725: HTTP 451 should explain the legal demand, and "implies neither the existence nor nonexistence" of the resource

**Claim:** "This status code indicates that the server is denying access to the resource as a consequence of a legal demand". Responses "SHOULD include an explanation … of the details of the legal demand: the party making it, the applicable legislation or regulation". "The use of the 451 status code implies neither the existence nor nonexistence of the resource". A 451 "is cacheable by default".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.rfc-editor.org/rfc/rfc7725.txt`
**Retrieved:** 2026-11-30T04:05:34Z
**Implication for the spec:** 451 discloses that a legal demand exists and invites detail, which is what `14_B3` D11 §10 forbids per item. A named-URL Contents request against a legally suppressed URL therefore returns B1's `SOURCE_NOT_AVAILABLE`, the same tag as an unreachable page. That keeps erasure indistinguishable from failure (D2). 451 is rejected.
**Outline delta:** CONFIRMS `14_B3` D11 §10.

### F12 — Supply chain: SLSA build levels, keyless signing with a transparency log, and a tensor format that cannot execute code

**Claim:**
- **SLSA v1.0 build track:** "Build L1: Provenance exists"; "Build L2: … Signed provenance, generated by a hosted build platform", against "Tampering after the build"; "Build L3: Hardened build platform", against "Tampering during the build".
- **Sigstore:** an artifact is "Signed" (Cosign), "Associated … with an identity" (Fulcio) and "Witnessed … in a permanent transparency log" (Rekor). The certificate authority "issues a short-lived certificate bound to the provided identity". "You don't have to manage signing keys."
- **Safetensors** is "a new simple format for storing tensors safely (as opposed to pickle)".

**Status:** VERIFIED
**Evidence class:** E4 (specification; OSS docs)
**Evidence:** `https://slsa.dev/spec/v1.0/levels`; `https://docs.sigstore.dev/about/overview/`; `https://huggingface.co/docs/safetensors/index`
**Retrieved:** 2026-11-30T04:05:34Z (SLSA), 2026-11-30T04:06:53Z (Sigstore), 2026-11-30T04:06:52Z (safetensors)
**Implication for the spec:** Deploy admission verifies signed provenance (L2 at C0). Model weights load only from non-executable formats, extending E3's content-addressed, licence-gated registry (CT-141). Policy artefacts get the same signing (D10).
**Outline delta:** EXTENDS `26_E3` (CT-141) and `17_C3` CT-C3-05.

### F13 — OWASP LLM01: indirect prompt injection comes from external content such as websites; the mitigations are least privilege, human approval for high-risk actions, and segregated external content

**Claim:** "Indirect prompt injections occur when an LLM accepts input from external sources, such as websites or files". Listed mitigations include "Enforce privilege control and least privilege access", "Require human approval for high-risk actions" and "Segregate and identify external content".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://genai.owasp.org/llmrisk/llm01-prompt-injection/`
**Retrieved:** 2026-11-30T04:05:34Z
**Implication for the spec:**
- The plane notes already implement all three mitigations:
  - H1 D7: no filter field in the LLM schema;
  - H5: packs delimit page text as data;
  - I2 D9: fixed tool sets and URL provenance;
  - I1 D10: precedence and an independent verifier (INV-129).
- Our agents take no high-risk actions. There are no writes outside the job store, and no code execution at C0 (OQ-270).
- K3 makes these one register row per model-reading site (CT-K3-6) and adds the cross-tenant rule: no page content reaches a model call whose output is written to a shared store without the verifier (D8).

**Outline delta:** CONFIRMS Y8 §4 rule 6 and Y9 D9.

### F14 — Sources fetched but unusable

- **Google Transparency Report** (`https://transparencyreport.google.com/copyright/overview?hl=en`, `…/eu-privacy/overview?hl=en`): HTTP 200, 7,932 B each, a JavaScript shell with no figures. INACCESSIBLE. Retrieved 2026-11-30T04:07:48Z. No public per-engine removal volume is cited, so N4 stays hypothetical.
- **Exa terms of service:** INACCESSIBLE (F3). *Public-edition note (2026-12-01): the terms were read after this note was written. The operator's ruling Q-51 (ADR-081) follows from them: the public edition publishes no result of a live call to the reference API, and any build-time call to it needs the reference provider's written permission.*
- **CA privacy portal:** INACCESSIBLE (F8).

---

## 3. Interfaces (contracts produced and consumed)

**Produced (provisional ids; the coordinator assigns final ids):**

| Contract | Producer → consumers | Semantics owned here |
|---|---|---|
| **CT-K3-1 `RemovalRequest`** (intake record) | intake adapters (owner console, legal form, erasure form, list ingest, machine directives) → removal service | `{request_id, channel, basis_claimed, scopes[] (clear text sealed), requester_ref (sealed), evidence_refs, jurisdiction?, received_at, state}`; idempotent on `request_id`; states in §4 |
| **CT-K3-2 `RemovalDecision`** | removal service → CT-071 writer, E5, requester notice | `{decision_id, request_id, basis, sub_basis, scopes (hashed), region_scope, reach (from CT-K3-3), hold_id?, reviewer_ref?, reason_code, related_scopes_considered[], decided_at = t_rm_accept}`; one decision per request version |
| **CT-K3-3 Basis policy table** (versioned artefact) | K3 → B3 enforcement points, E5 purge scheduler, C1 (`do_not_fetch`), C6 | per `(basis, sub_basis)`: reach matrix (B3 D11 §2), RM0 bound, hold rule, region default, lift rule, disclosure (always none per item) |
| **CT-K3-4 `LegalHold`** | K3 (legal) → E5 purge (CT-162 `hold_until`), E1 exports (class 27), preservation store | `{hold_id, matter_ref, scope_keys, copy_classes[], until, custodian_role, created_at}`; holds only *delay purge*, never suppression |
| **CT-K3-5 Egress register** | K3 → network policy, deploy lint, K2 | per workload: `{egress_kind ∈ guarded_arbitrary \| allow_list \| none, endpoints[], guard_version}` |
| **CT-K3-6 Untrusted-input isolation register** | K3 → C4, C5, D1, D2, F2, H5, I1–I5, K2 | per parser or model-reading site: `{input_class, isolation_tier ∈ VM \| PROC \| DATAFLOW, secrets: none, route: none \| gateway, caps}` |
| **CT-K3-7 Secret-custody register** | K3 → every key holder, K2 | per key class: `{purpose, root (regional KMS/HSM), holders[], rotation, revocation bound, leak response, audit}` |
| **CT-K3-8 Artefact-attestation policy** | K3 → deploy admission, E3 model registry, C3 policy registry | per artefact kind: required provenance level, signer identities, allowed formats |
| **CT-K3-9 Content-policy categories** | K3 → J1 S6 hook, D3 policy suppression (CT-127), J2 abuse (CT-294) | `{category, mandatory, fail mode, evidence kept (hash + verdict \| sealed hold), suppression basis}` |
| **CT-K3-10 Dataset-terms registry** | K3 → C1/E1 (`acquisition_basis` on observations), F2 (`license_class`), D3 | `terms_id → {permissions, prohibitions (e.g. `no_pii_harvest`), source URL, retrieved}` |
| **CT-K3-11 Requester notice** | removal service → requester | receipt at intake, decision (with refusal reason where lawful), completion at RM2; never sent to tenants per item |

**Consumed:**
- **B3/E5:** CT-071 (CT-B3-07, frozen), CT-164 (derived suppressions), CT-127 (D3 policy suppressions), CT-160/161/162 (closure, copy-class registry, purge plan and receipt), CT-E5-7 (PurgeLog).
- **E4:** CT-155 broadcast table (the deny epoch rides it), CT-153 outbox relay.
- **C3/C4:** CT-336 (policy artefacts), CT-337 (`UsagePreference`), CT-338 / CT-094 (identity policy and registry).
- **E3/F2/F3:** CT-141 (model registry), CT-178 (licence policy), CT-183 (identity tables; strong-key index).
- **J1/J2:** CT-290 (TenantContext), CT-292 (data-handling policy and sink registry), CT-293 (key-directory feed), CT-294 (standing and abuse actions).
- **I4:** the citation index (`28_E5` D10 step 7) and CT-056's provider registry (`zdr_eligible`, `retention_days`).

---

## 4. Data model

```
RemovalRequest            (home region; append-only versions; sealed fields envelope-encrypted under a legal KEK)
  request_id              H(channel, requester_ref, canonical scopes, received_day)   -- idempotency
  channel                 machine | owner_console | legal_form | erasure_form | court_order | list_ingest | internal
  basis_claimed           noindex | usage_pref | owner_request | legal_takedown | erasure(objection?) | court_order
                          | policy(<category>) | vendor_withdrawal | tenant_delete | derived
  scopes[]                {kind ∈ url | url_prefix | host | content_digest | entity | source | claim | tenant,
                           scope_key = H128(canonical), clear_text: SEALED (dropped at close for erasure)}
  requester_ref           SEALED contact + verification artefacts (DNS TXT / file token / identity proof ref)
  evidence_refs           (c)(3) elements present[], court-order ref, identity-proof ref (never the document body in serving stores)
  jurisdiction?           ISO code(s) named by an order
  state                   received → needs_info → validated → decided(accept | partial | refuse) → suppressed(RM1)
                          → purged(RM2) → closed ;  any → lifted (new version)
  clocks                  t_received, t_validated, t_rm_accept (= decided), t_suppressed_all_regions, t_purged

RemovalDecision           (see CT-K3-2)  → writes Suppression records (CT-B3-07, unchanged) with request_id

LegalHold                 hold_id, matter_ref, scope_keys[], copy_classes[], until, custodian_role, audit[]
PreservationItem          (CSAM class only) hold_id, sealed bytes, digest, t_captured; NIST-CSF-aligned store; no serving read path

BasisPolicy (CT-K3-3, versioned)
  (basis, sub_basis) → {reach row (B3 D11 §2), rm0_bound, hold_rule, region_default, lift_rule, notice_rule}

Registers (CT-K3-5…8, 10): versioned rows, each with an owner row, a static check and a drill id
```

**What is never stored:**
- requester identity or scope clear text in any serving, index or KE store;
- the clear text of an erasure scope after the request closes (only `scope_key` hashes remain; `28_E5` D8 keeps derive-before-move with no escrow);
- the body of an identity document. Only a verification outcome and a reference into the sealed legal store are kept, with a retention parameter (default: until close + 90 days, PROPOSED).

---

## 5. Design on one page

```
INTAKE (trust-split)                                   DECIDE                     ENFORCE (unchanged, B3/E5)
 machine directives ── noindex (D1/D2 parse, C4 header) ─┐
                     ── usage_pref search=n (C3)          │ auto: t_rm_accept = t_received
                     ── policy (D3 CT-127; S6 hook)       ├──────────────┐
                     ── vendor_withdrawal (F2)            │              │
                     ── tenant_delete (J2)                │              ▼
                     ── derived (E5 CT-164)              ─┘     RemovalDecision ──▶ Suppression (CT-B3-07)
 owner console (DNS/file proof of host control) ── auto ─────▶  (home writer)        │ outbox (CT-153)
 legal form (§512(c)(3) elements) ──┐                                                 ▼
 erasure form (identity proof)  ────┼─▶ review queue (RM0) ─▶ decision ───▶ epoch cutter (10 s | expedited)
 court order (expedited) ───────────┘                                                 │ broadcast (CT-155)
 list ingest (DROP-style, C2 ext.) ─▶ match vs CT-183 ─▶ auto (entity scope)          ▼
                                                              every enforcement point applies epoch, acks (RM1 ≤ 15 min)
 REGION EMERGENCY ADD (home down): any region inserts add-only suppressions; home merges on recovery
                                                                                       │
 LEGAL HOLD (CT-K3-4) ─────────────── delays ──────────────▶ E5 purge plan (RM2 ≤ 30 d) ─▶ receipts ─▶ requester notice
 PRESERVATION STORE (CSAM only; sealed; 1 y) ◀── capture at decision, before purge

REGISTERS (static checks + drills): egress (CT-K3-5) · isolation (CT-K3-6) · secrets (CT-K3-7) · attestation (CT-K3-8)
POLICY TABLES: basis policy (CT-K3-3) · content-policy categories (CT-K3-9) · dataset terms (CT-K3-10) · usage mapping (CT-336)
```

---

## 6. Decisions

### D1 — The removal service: trust-split intake, one home writer for decisions and lifts, add-only emergency suppression in any region

**Decision:**
- **Intake adapters** write `RemovalRequest`s, idempotent on `request_id`. Machine bases bypass review: their evidence *is* the observation (noindex), the policy artefact (`usage_pref`), the classifier verdict (policy), the vendor record or the tenant API call. For those, `t_rm_accept = t_received`.
- **One home-region writer** turns decisions into Suppression records (CT-B3-07, unchanged) through the outbox. An **epoch cutter** seals a new deny epoch every 10 s when it has work, and immediately for the expedited lane. The deny epoch rides the E4 broadcast table (CT-155), and enforcement points ack. RM1 is measured from `t_rm_accept` to the last regional ack.
- **Emergency add path.** When the home writer is unreachable for more than 2 min, an on-call or automated machine-basis intake in any region may insert a **region-originated add**: `epoch = (region, local_seq)`, broadcast region-locally and to peers. The home writer merges region-originated adds on recovery into the global order. Because suppressions are a grow-only set keyed by `(scope, basis, request_id)`, merge is a union and is order-independent. **Lifts are only issued by the home writer**, under its fenced epoch (INV-12), and a lift names the exact suppression ids it removes. A lift can therefore never race an add it has not seen.
- **Enforcement points** apply the union of the home epoch and any region-originated adds. `D_max` (10 min) is measured against the home epoch when home is healthy, and against the newest region-originated add otherwise. A home outage alone does not trip fail-closed, because the regional adds keep flowing.

**Options considered:**
- (a) Every request reviewed by a human.
- (b) A single global writer, with no emergency path (B3 D11 as written).
- (c) Multi-writer suppression and lifts with a CRDT that supports removal (OR-set).
- (d) **Trust-split intake, a single writer for decisions and lifts, add-only emergency suppression (chosen).**

**Why not the others:**
- (a) puts a human on the noindex fast path, which `14_B3` D11 §8 forbids. It also misses RM1 for the ≥ 90% machine share (N4).
- (b) stalls removal for the length of a home outage. RM1 would then be bounded by home availability, which HD-10 accepts for keys (`51_J2` NFR-6) but INV-4 should not.
- (c) makes lifts concurrent. A legal lift racing a fresh erasure of the same URL could resurrect it, and the tombstone bookkeeping is the complexity (d) avoids by observing that adds commute.

**Evidence class:** E5 on `14_B3` D11, D12 and `27_E4` (CT-155); E2 (F3: Exa's channel is email, so no mechanism is documented).
**Invariant:** INV-4, INV-12, INV-16; **proposed INV-K3-a** (every active suppression links to a decision with a basis and evidence, or to a machine directive's observation id); **proposed INV-K3-b** (suppression adds are order-independent and may originate in any region; lifts are issued only by the fenced home writer and name the ids they lift).
**Failure mode:** **A region-originated add is lost before the home merge** (for example, the region's log is lost with the region). *Effect:* none while that region is down, because it serves nothing. On recovery the home writer replays its intake log, and an add is re-derived from the machine directive or the request record that caused it. *Detect:* K2 diffs regional add logs against home after every outage.
**Implication for the spec:**
- E4 adds a region-originated stream to CT-155.
- B3's `D_max` rule gains the "newest of home and regional" reading.
- K2 adds the merge-diff drill.

**Outline delta:** REFINES `14_B3` D11 §4 (fail-closed during a home outage) and HD-10 (removal adds are multi-origin).

### D2 — Bases, reach, clocks and region scope: ratify B3 and E5, add RM0, `objection`, `court_order` and `policy:<category>`, make erasure global

**Decision (the basis policy table, CT-K3-3, v1):**

| Basis (sub-basis) | Reach | RM0 (receipt → decision) | Hold before purge | Region default | Lift |
|---|---|---|---|---|---|
| noindex | B3 row (S; live user fetch allowed, not admitted to shared heads) | 0 | n/a (no purge) | global | a newer observation without noindex |
| usage_pref (`search=n`) | as noindex | 0 | n/a | global | a newer observation or a mapping version |
| owner_request (host verified) | B3 row; `do_not_fetch` | ≤ 1 h | 0 | global | the owner, verified again |
| legal_takedown (crawled) | B3 row; scope = listed references only | ≤ 5 business days target | **0** (D3) | global | a counter-notice or a withdrawal → lift + re-fetch |
| legal_takedown (tenant-hosted, C3 tier) | tenant scope | ≤ 5 business days target | **put-back window** (D3) | the tenant's region | §512(g) put-back |
| erasure (incl. `objection`) | B3 row + entity reach; do-not-resurrect keys (D4) | ≤ 5 business days target, ≤ 1 month hard | 0 | **global** | administrative reversal only |
| court_order | as ordered, minimum B3 legal row | ≤ 24 h (expedited) | per order | as ordered, mapped to serving regions, else global | per order |
| policy (`csam`) | everything S; no live fetch | 0 (classifier) or ≤ 24 h (report) | **legal hold** (D6) | global | never automatic |
| policy (`spam`, `malware`, other) | per D3 class | 0 | per class | global | per class |
| vendor_withdrawal | B3 row | 0 | per contract | global | contract |
| tenant_delete | tenant scope | 0 | 0, crypto-shred | the tenant's region | n/a |
| derived (E5) | inherits the parent | 0 | inherits | inherits | with the parent |

- **Clocks ratified:** RM1 p99 ≤ 15 min and RM2 ≤ 30 days (`14_B3` D11 §8, `28_E5` D11). D_force = 20 days. The expedited lane is ≤ 72 h. **RM0 is new.** It is measured from `t_received` to `t_rm_accept` and reported per basis as a mergeable histogram (K2).
- **Erasure is global by default** (F6). An API sees neither the end user's location nor a name-query. A jurisdiction-scoped erasure would be unenforceable, and a name-query-scoped one cannot be expressed over agent queries.
- **Disclosure** is none per item, on every basis (`14_B3` D11 §10). A named URL that is suppressed returns `SOURCE_NOT_AVAILABLE`, never 451 (F11). Aggregate counts per basis per quarter go to an internal report. Publishing them is a q-candidate.
- **Published clocks (OQ-080).** In `compat` docs we publish only Exa's sentence (noindex at next re-fetch). The numeric RM1/RM2 stay internal SLOs, and `extended` documentation may state them later.

**Options considered:**
- (a) B3's table unchanged.
- (b) Region-scoped erasure by default, following Google v CNIL.
- (c) Name-query de-referencing.
- (d) **The ratified table, with RM0, new sub-bases and global erasure (chosen).**

**Why not the others:**
- (a) has no review clock, and it does not separate tenant-hosted takedowns.
- (b) cannot be enforced at an API. A caller's region is not the end user's region, and an EU-region suppression that a US-region call bypasses is not "effectively prevent or … seriously discourage" (F6).
- (c) has no "name query" in a 30-word agent query. A suppression that triggers only on query-time name matching would be probabilistic, which INV-4 forbids.

**Evidence class:** E4 (F4, F5, F6, F11); E5.
**Invariant:** INV-4, INV-8 (exception), INV-10 (region-scoped tenant bases stay in-region).
**Failure mode:** **Over-suppression from global erasure.** A news article about a public figure is suppressed for every query. *Mitigation:* the Art. 17(3)(a) balancing at review (a reason code) refuses erasure of material in the public interest. K1 tracks suppressed share per host class.
**Implication for the spec:** the basis policy table becomes a spec artefact. CT-B3-07's `basis` enum gains `court_order` and the `objection` and `<category>` sub-bases. This is an additive enum change, so CT-B3-07's semantics are unchanged.
**Outline delta:** RATIFIES `14_B3` D11 §2 and §8 and `28_E5` D11 holds; EXTENDS with RM0.

### D3 — Validating the channel: §512(c)(3) elements, verified host control, identity proof, never-expand scope, and the put-back split

**Decision:**
- **Legal form.** Structured fields for each §512(c)(3)(A) element: signature, the work, the reference or link, contact, good-faith and accuracy statements. Missing elements (i), (v) or (vi) with (ii)–(iv) present → `needs_info`, and the service contacts the sender (F4). A designated-agent address is published (§512(c)(2)).
- **Scope = the listed references only.** E5 returns mirrors and digest-siblings as `related_scopes[]` suggestions. A reviewer may add them only if the notice's identification covers them (`28_E5` D10).
- **Owner console** (C1 tier; Exa's channel is email, F3). Host control is proven by a DNS TXT record or a file token, re-verified at every request. A verified owner may suppress any URL, prefix or the whole host, and set `do_not_fetch`, without review. A lift needs re-verification.
- **Erasure form.** Identity proof is attached by reference. The URLs must be named, because we never search for the person ourselves to expand the scope. Entity scope is used only when the request names a KE entity id or a page, and the reviewer confirms that the entity is the requester. The reviewer records an Art. 17(3)(a) reason code on refusal.
- **Abuse of the channel.**
  - Per-requester rate limits.
  - Duplicate detection on `request_id`.
  - A `sender_reliability` record per legal sender, kept in the sealed store.
  - A requester whose notices are repeatedly invalid is routed to manual review only.
- **Put-back split.**
  - **Crawled content:** no hold. Purge runs on RM2, and a lift re-acquires through the normal path (`28_E5` D11).
  - **Tenant-hosted material (C3 private corpora):** suppressed at once. Purge is held for 14 business days + 2 days. A counter-notice lifts it after 10–14 business days unless suit is filed, and the repeat-infringer strike goes on the team (CT-294).
  - That hold (≈ 22 calendar days) exceeds `D_force − 7 d` (13 days). Tenant-hosted bytes are crypto-shreddable per team, so their purge does not ride segment compaction. RM2 for this sub-basis starts at hold expiry. This is a stated exception, not a breach of RM2.

**Options considered:**
- (a) Accept every notice automatically.
- (b) Accept and auto-expand scope to near-duplicates.
- (c) **Validate elements, keep the literal scope, review legal and erasure, self-serve verified owners (chosen).**

**Why not the others:**
- (a) turns takedowns into a cheap way to delete a competitor's pages.
- (b) over-removes against §512(d)'s "reference or link" and against Art. 17(2)'s "reasonable steps" (`28_E5` F8).

**Evidence class:** E4 (F4, F5), E2 (F3), E5.
**Invariant:** INV-K3-a; INV-4; INV-147 (a tenant-hosted takedown touches only that tenant's scope).
**Failure mode:** **A fraudulent takedown of a competitor's pricing page passes review.** *Effect:* the page is suppressed. *Recover:* the counter-notice or owner console lifts it, and the page is re-fetched. *Detect:* the sender-reliability record, plus K1's suppressed-share-by-host alert.
**Implication for the spec:** the owner console is a C1 surface (J2's admin host pattern), and the legal and erasure forms are C0 because a channel must exist (REQ-K3-03).
**Outline delta:** RESOLVES CF-094 / CF-E5-5 (no hold for crawled takedowns); NEW intake validation.

### D4 — Personal data enforced in the schema: no special categories or contact data on shared persons, minimal do-not-resurrect keys, acquisition basis on every observation, a list-ingest extension

**Decision:**
- **The predicate registry** (F1's schema) gains `sensitivity ∈ {none, personal, special}`. The schema lint **rejects** any `special` predicate on a shared person type. These are the Art. 9 categories: health, religion, political opinion, sexual orientation, ethnicity, trade-union membership, and biometric or genetic data (F5). Extraction prompts for persons carry a refusal list for the same categories. The F6 audit samples person claims for leakage.
- **Contact data (OQ-163, adopted).** No email or phone predicates on shared person entities. Organisations may carry public contact points. Personal contact data is allowed only in tenant-scoped (C3) or job-scoped fields. Those fields inherit the tenant's data class and are never written back to the KE (HD-8 write-back filters them).
- **Do-not-resurrect keys (OQ-187, adopted with limits).**
  - The keys are salted hashes of the strong identifiers and name-plus-qualifier keys F3 already uses, under a per-region salt held in the KMS.
  - Their only purpose is blocking re-minting (INV-85).
  - They are kept while the suppression is active, and they are inaccessible to analytics, Resolve features and every export.
  - Rotating the salt is an E5 migration, using derive-before-move (INV-67).
- **Acquisition basis.**
  - Every observation records `acquisition_basis ∈ {own_crawl, user_fetch, vendor:<contract>, bootstrap:<terms_id>}`.
  - CT-K3-10 compiles `terms_id` into F2's `license_class`, adding a `no_pii_harvest` prohibition that bars person-claim extraction (F10).
  - Bootstrap observations of the same URL are superseded at the content head by an `own_crawl` observation when one exists (W1).
- **Objection (Art. 21) and erasure** use the entity scope of D2. Hashed mention keys are retained per `28_E5` D10 step 6.
- **List ingest (C2, off by default):** a DROP-style deletion list is pulled at least every 45 days (F8) and matched against CT-183's strong-key index. A match emits `erasure` with entity scope. The list format is unread (F8), so the match key is an assumption.

**Options considered:**
- (a) Rely on review at removal time only.
- (b) **Schema-level exclusion plus minimal hashed keys plus acquisition basis (chosen).**
- (c) Exclude person entities entirely at C0.

**Why not the others:**
- (a) produces the harm first and removes it later.
- (c) drops a Q-13 vertical. The operator ruled persons at full depth (Q-13, Q-22).

**Evidence class:** E4 (F5, F8, F10), E5 on Y6 Q-D, `31_F3` D13.
**Invariant:** INV-85, INV-67, INV-79 (licence class now covers dataset terms), proposed **INV-K3-g** (policy signals compose most-restrictively: dataset terms, licence classes, usage preferences, robots fallbacks).
**Failure mode:** **An extractor emits "religion: X" as a free-text `description` claim**, which escapes the predicate lint. *Detect:* the F6 audit's sensitive-category probe over person `description` text. *Recover:* an E5 repair with basis `extractor_defect`, plus a prompt-version revocation.
**Implication for the spec:**
- F1 adds `sensitivity`.
- F2 adds the person refusal list and honours `no_pii_harvest`.
- C1/E1 add `acquisition_basis` to CT-074 metadata.
- F3's tombstones follow the key rules above.

**Outline delta:** RESOLVES OQ-163, OQ-187, OQ-078; EXTENDS `30_F2` D9.

### D5 — Acquisition and usage posture: never more permissive than `*`, a widened usage mapping, no payment, published identity artefacts, demand-derived URLs only at k ≥ 3

**Decision:**
- **Robots precedence (OQ-348, q-candidate).** For the crawler identity:
  - the own-token group governs if present;
  - otherwise `*` governs, **unless** the first major-engine group in C3's chain is *more restrictive* for that path, in which case that group's restriction also applies.

  The effective verdict is never more permissive than `*` (INV-K3-g). On C3-FD-3, the crawler therefore does not crawl. Exa's documented chain would crawl. The departure is one policy-artefact line (`17_C3` OQ 1 hedge).
- **The user identity (OQ-097)** is confirmed as `20_C6` D7 and `17_C3` D3 define it: a URL the user names obeys only a user-token group, and subpages obey `*`.
- **Usage mapping (OQ-349; ratifies `17_C3` D11 with one extension):**
  - `search=n` → the `usage_pref` suppression basis.
  - An express AI or TDM reservation (`ai-use=n`, `Content-Signal ai-input=no`, an Art. 4(3) reservation) → excluded from generative inputs **and from KE claim extraction** (F7).
  - `train-ai` → recorded only (HD-9).
  - Contents: index-served results follow `search`. Caller-named URLs are treated as user-provided, but their text still passes the generative gate when it feeds our own Answer or Research.
- **No access-control circumvention.** The gateway rules stand (C4 D4): GET and HEAD only, no credentials, forms, CAPTCHA solving or paywall bypass. That keeps §512(b)(2)(D)'s condition by construction (F4).
- **HTTP 402 / pay-per-crawl (OQ-092).** Never pay at C0. The host goes `blocked`. Paying is a C2 commercial decision, not a protocol change.
- **Published identity artefacts (OQ-086).** Publish per-identity egress ranges and rDNS at C1, behind C4's flag (default on at C1). That supports verification by owners and CDNs (`17_C3` F5, F6) and costs little. Exa does not publish them, and this is a registered deviation.
- **Demand-derived URL admission (OQ-073):**
  - a URL learned only from tenant requests enters the shared frontier when **k ≥ 3 distinct non-ZDR, non-pinned teams** named it;
  - the capability-URL entropy heuristic must pass (RK-047);
  - it must not be in the deny set.

  ZDR live fetches never write back to shared heads (OQ-072, confirming `20_C6`).
- **ToS.** Terms of service are not machine-readable and are never parsed. A complaint becomes an owner request with `do_not_fetch` (`17_C3` D11).
- **Artefact owners (OQ-352).** K3 owns `major_engine_tokens`, `usage_pref_mapping`, CT-K3-3 and CT-K3-9. K2 owns `cdn_networks`. C3 owns `platform_operators`. Each is reviewed quarterly and signed (D10).

**Options considered (precedence):**
- (a) Exa's chain exactly.
- (b) RFC-strict: own → `*`.
- (c) **Never more permissive than `*` (chosen).**

**Why not the others:**
- (a) crawls sites that excluded everyone except a named engine. That is a legal and reputational risk the ledger row names ("robots posture"). Fidelity covers product contracts and system shape (Q-21), not third-party-facing permissiveness.
- (b) ignores a major-engine group that is *stricter* than `*`. That is rare, but a stricter group is still an expressed preference. (c) is (b) plus that.

**Evidence class:** E2 (`17_C3` F1), E4 (`17_C3` F3; F4, F7).
**Invariant:** INV-165, INV-166, INV-37, INV-K3-g.
**Failure mode:** **Coverage loss on hosts with `* Disallow /` and a permissive Googlebot group.** *Detect:* C3 counts verdicts where (a) and (c) differ. *Recover:* none needed, because it is a policy choice. K1 measures the coverage effect, and the operator can switch to (a) by artefact.
**Implication for the spec:** C3's precedence artefact gains a `compose: most_restrictive_with_star` mode. H5, I1 and F2 read the extended mapping.
**Outline delta:** DEPARTS from `17_C3` D3 (Exa's chain) pending the operator; EXTENDS `17_C3` D11.

### D6 — ZDR and data handling: a 10-minute terminal hold, text-free records with no document ids, external processors as a copy class, and CSAM preservation as the only override

**Decision:**
- **Terminal hold (OQ-311).** A ZDR job's run data is readable while it runs and for **10 minutes** after it reaches a terminal state, then crypto-shredded (F2, Exa-exact). This replaces 24 h (I4) and 1 h (J2). Intermediate state stays encrypted per job, as `45_I4` D13 proposes (OQ-286), and is shredded at terminal + 10 min.
- **`SynthesisRecord` under ZDR (OQ-267).** Numeric fields only: counts, verdict tallies and latencies, folded into mergeable histograms. **No `doc_key`s, URLs, cite ids or character ranges**, because a list of documents a tenant's model read reveals the request. Non-ZDR records are unchanged.
- **`DocUtilityAggregate` (OQ-119).** Allowed with k ≥ 3 teams, excluding ZDR and region-pinned teams, with no query text. On by default after K3 review.
- **External processors become copy class 31** in E5's registry (CT-161):
  - each LLM provider and Connect provider deployment carries `retention_days` and `zdr_eligible` in CT-056;
  - non-ZDR traffic may go only to deployments with `retention_days ≤ RM2 − 2 d` (28 days), or to deployments that support deletion on request;
  - ZDR traffic may go only to `zdr_eligible` deployments (REQ-I4-20);
  - the purge receipt for class 31 is "aged out by contract" at `t_rm_accept + retention_days`.
- **Content-policy evidence (OQ-309):**
  - every category keeps hash + verdict + timestamp (J2 D10);
  - **only `csam`** triggers a **sealed preservation capture** into the preservation store (F9), under a `LegalHold` of one year from any report;
  - that capture is the single exception to ZDR and to purge;
  - access is limited to a named custodian role with dual control and an audit trail;
  - the store has no serving read path and is region-local.
- **Mandatory categories fail closed** at S6 (`50_J1` D1). CT-K3-9 marks only `csam` as mandatory at C0, and adds a malware-distribution category at C1.

**Options considered (terminal hold):** 24 h; ≤ 1 h or first retrieval; **10 min (chosen)**. **Options considered (OQ-309):** hash only; capture every refusal; **capture only where a preservation duty exists (chosen)**.
**Why not the others:**
- The 24 h and 1 h holds both contradict Exa's documented contract (F2).
- Capturing every refusal breaks ZDR for the many categories with no preservation duty.
- Hash-only fails §2258A(h), if that section applies.

**Evidence class:** E2 (F1, F2), E4 (F9), E5.
**Invariant:** INV-148, INV-10, INV-K3-f (a legal hold is the only override of purge or ZDR; it is scoped, dated, custodian-bound and audited).
**Failure mode:** **A provider changes its retention terms to 90 days.** *Effect:* class 31's bound breaks. *Detect:* the provider-registry review (quarterly), plus a contract-change intake. *Recover:* the deployment is marked ineligible for non-ZDR traffic, and I4's gateway reroutes in-class (`45_I4` D9). Bytes already sent stay under the old contract, and the receipt records the actual bound.
**Implication for the spec:**
- REQ-I4-32 and REQ-J2-07 change to 10 minutes.
- E5 adds class 31.
- I4's CT-056 adds `retention_days` and `zdr_eligible`.
- I1 makes `SynthesisRecord` numeric-only under ZDR.

**Outline delta:** CORRECTS `45_I4` D13 and `51_J2` REQ-J2-07; RESOLVES OQ-311, OQ-267, OQ-309, OQ-119; EXTENDS `28_E5` D9 (class 31).

### D7 — Egress: one guard library for arbitrary destinations, allow-lists for everything else, default-deny network policy checked against a register, and TLS failure as a typed outcome

**Decision:**
- **The egress register (CT-K3-5):**

| Workload | Egress kind | Mechanism |
|---|---|---|
| C4 gateway (crawler and user identities; robots, sitemaps, feeds) | guarded arbitrary | C4 D5 guard, steps 1–9, every hop |
| C5 renderer | none (no route) | every request intercepted to the C4 gateway (C5 D4; INV-34) |
| I4 webhook dispatcher | guarded arbitrary | the same guard library (C4 REQ-C4-06); HTTPS only; no redirects; a re-check per attempt (I4 D11) |
| I4 LLM gateway | allow-list | provider endpoints from CT-056; mTLS or a pinned CA bundle |
| F2 vendor feeds; Connect providers | allow-list | contracted endpoints |
| J2 secret-scanning intake; list ingest (C2) | allow-list (outbound pulls) / inbound signed | signature verification over the raw body |
| D1–D3, E2, F2 extraction and parsing workers | none | INV-K3-d |
| serving (H2, G-tier, F5) | none to the internet | internal only |

- **Network policy is default-deny egress for every workload.** A deploy lint fails any workload whose network policy permits egress not in its register row. K2 runs a quarterly **egress canary**: from each workload class it attempts a connection to a sinkhole address outside the register, and the attempt must fail.
- **MCP adapter:** inbound only. It validates `Origin` (J2) and makes no outbound fetch of its own. URLs in tool arguments go to the public API and so through C6/C4.
- **TLS (OQ-085).**
  - For `https` URLs, certificate verification is always on (C4 D6). A verification failure is outcome `tls_invalid`: no insecure retry and no `http` downgrade.
  - The crawler records it, and C1 retries on schedule.
  - A user fetch returns `SOURCE_NOT_AVAILABLE`.
  - `http` URLs are fetched as `http` and served without any integrity claim.
  - Rationale: a page we cannot attribute to its named host breaks INV-5 attribution.

**Options considered (TLS):** fetch and flag; skip silently; **typed failure (chosen)**. **Options considered (egress):** per-service guards; a forward proxy for all egress; **a register plus one guard library plus default-deny (chosen)**.
**Why not the others:**
- "Fetch and flag" serves content that a network attacker may have substituted, under the original host's name, to agents that cite it.
- A forward proxy for everything adds a hop to the LLM gateway's latency-critical calls, and it duplicates the C4 gateway's per-request fencing.

**Evidence class:** E4 (`18_C4` F11, OWASP via C4), E5.
**Invariant:** INV-33, INV-34, **proposed INV-K3-c** (no workload opens a connection outside its registered egress kind; arbitrary destinations only through the guard library).
**Failure mode:** **A new enrichment step fetches a URL directly with a stock HTTP client.** *Effect:* SSRF to metadata or internal ranges. *Detect:* the deploy lint, because the network policy lacks the egress; the egress canary. *Recover:* blocked by default-deny before any packet leaves.
**Implication for the spec:** I2/I3/I5 tools that read URLs call the public Contents path (C6). They never call a fetch library.
**Outline delta:** CONSOLIDATES `18_C4` D5, `19_C5` D4, `51_J2` §5.9 and `45_I4` D11; RESOLVES OQ-085.

### D8 — Hostile content: three isolation tiers, no secrets where bytes are parsed, and one injection rule wherever a model reads page text

**Decision (CT-K3-6):**
- **Tier VM** (microVM-class sandbox, no route, no secrets, per-browser recycling): the renderer (C5 D6) and any converter that runs active content. That covers office documents with macros, PDF with JavaScript, and archive expansion.
- **Tier PROC** (seccomp-class process sandbox, read-only filesystem, CPU, memory and wall caps, no network): HTML parsing, text extraction, PDF text extraction without scripts, image decoding (reserved), feed and sitemap parsing.
- **Tier DATAFLOW** (model readers):
  - page text enters prompts only inside delimited data blocks (H5);
  - an LLM schema never contains filter, tool-choice or write fields derived from page text (H1 D7, I2 D9);
  - no tool set grows during a run;
  - the independent verifier gates every claim written to a shared store (F2 extraction, HD-8 write-back) (INV-129).
- **No code execution at C0** (OQ-270). Any C2 calculator is Tier VM, network-less, and fed only typed arguments.
- **Patching.** The browser and parser libraries are pinned (D10). Critical CVEs in Tier VM or PROC components are patched fleet-wide in ≤ 72 h (PROPOSED), and C5 drains pools by version.

**Options considered:** (a) containers everywhere; (b) a VM for every parser; (c) **tiers by attack surface (chosen)**.
**Why not the others:**
- (a) gives no kernel boundary ("containers are not a sandbox", `19_C5` F4).
- (b) multiplies boot and overhead across ≈ 10⁵ parses/s at the design point, for parsers that execute no guest code.

**Evidence class:** E4 (`19_C5` F3, F4; F13), E5.
**Invariant:** INV-34, INV-125, INV-129, **proposed INV-K3-d** (bytes from untrusted sources are parsed or rendered only in workloads holding no secret and having no route except the gateway).
**Failure mode:** **A PDF parser zero-day gives code execution in a Tier PROC worker.** *Effect:* the attacker holds a process with no network, no secrets and a read-only filesystem, inside a cap-limited, short-lived worker. *Detect:* sandbox violation counters and anomalous worker exits. *Recover:* patch, drain and re-parse the affected observations (E5 repair).
**Implication for the spec:** D1/D2 name the tier per parser. K2 alarms on sandbox violations.
**Outline delta:** CONFIRMS `19_C5` D6; EXTENDS isolation to parsers; CONFIRMS Y8 rule 6 and Y9 D9.

### D9 — Secret custody: one register, regional HSM-backed roots, purpose-bound keys, no secret where untrusted bytes are parsed, and the `exposed` state that clamps spend at once

**Decision (CT-K3-7):**

| Key class | Holders | Rotation | Revocation bound | On leak |
|---|---|---|---|---|
| crawler/user signing (Ed25519) | C4 gateway memory only | monthly; next key ≥ 7 d ahead | ≈ 10 min (N13) | remove, promote, republish (`17_C3` D10) |
| API-key pepper (`k_lookup`/`pepper_v`) | gateway (in memory), control plane | yearly by dual-indexing | n/a | rotate by dual index; re-HMAC on next use |
| data-plane API keys | hashes only in the directory | owner-driven | ≤ 10 s p99 fast path | **`exposed`: spend clamped to `min(plan floor, $5/day)` at once; revoked at 1 h** |
| service keys (`<p>_svc_`) | the admin host | owner-driven | ≤ 10 s | immediate revocation |
| team envelope KEKs | KMS; DEKs wrapped per team | yearly | n/a | re-wrap; tenant delete = shred |
| webhook signing secrets | I4 dispatcher | owner-driven, overlap 24 h | per endpoint | rotate; notify |
| provider credentials (LLM, vendors, Connect) | I4/F2 gateways only | ≤ 90 d | provider-bound | rotate; audit usage by pool |
| legal KEK (sealed requests, preservation) | removal service, custodian role | yearly | n/a | re-wrap, with dual control |

- **Roots** live in a regional HSM-backed KMS, with no cross-region key export (INV-10).
- **Break-glass** access needs two people, is time-boxed and is audited.
- **Hygiene:**
  - secret scanning runs in CI and over the repository history;
  - the emit libraries drop secret-typed fields (J2 D6);
  - no secret is ever accepted in a URL on `extended`;
  - the `compat` path-id behaviour (CL-638) stays an operator ruling (OQ-302, Y10 X-4), with K3's recommendation below.
- **OQ-302 recommendation.** Keep `compat` read-back only as a sealed secret (J1 D2), unsealable only on the admin host, with per-unseal audit and a rate limit. Offer a per-team opt-out that deletes the sealed copy. In `extended`, omit it.
- **OQ-310 / CF-158 reconciliation.** Combine J1's immediacy with J2's grace period. `exposed` clamps spend at once and revokes at 1 h, and a spend spike or a service key revokes immediately.

**Options considered (leak):** (a) immediate revocation (J1); (b) a 1 h quarantine with spend open (J2); (c) **clamp now, revoke at 1 h (chosen)**.
**Why not the others:**
- (a) takes down owners who leaked a key into a public repository but still run it in production.
- (b) leaves an hour of uncapped spend open to the finder.

**Evidence class:** E4 (`17_C3` F9, `51_J2` F9 via the notes), E5.
**Invariant:** INV-32, INV-6, INV-149, **INV-K3-d** (no secret in parser workloads).
**Failure mode:** **The regional KMS is unavailable.** *Effect:* new DEK unwraps fail, so job blob reads fail closed. Gateway signing continues on keys already in memory until rotation. *Detect:* KMS error rate. *Recover:* a cached DEK lease (≤ 1 h) for active jobs only. Serving is unaffected, because the public index is not envelope-encrypted per tenant.
**Implication for the spec:** J1 and J2 take the `exposed` semantics above. CT-052 gets one state machine: `active → exposed → revoked → deleted`.
**Outline delta:** RECONCILES CF-158 and part of CF-152; NEW custody register.

### D10 — Supply chain: signed provenance at deploy, models in non-executable formats from a content-addressed registry, signed policy artefacts, pinned and fast-patched browsers

**Decision (CT-K3-8):**
- **Code and images.**
  - Hermetic, lockfile-pinned dependency resolution; an SBOM per artifact.
  - **SLSA Build L2 at C0** (signed provenance from a hosted build platform), **L3 at the design point** (F12).
  - Deploy admission verifies the signature and the provenance's source repository and builder identity. Unsigned images do not start.
  - Keyless signing with a transparency log, or KMS-held keys, are compared options; the choice is X3's.
- **Models.**
  - Only weights in non-executable tensor formats load. Pickle-class formats are refused at registry intake (F12).
  - Registration takes the content address `model_id = H(weights, tokenizer, config)` (CT-141), the licence gate (permissive only, OQ-321) and a provenance record (source, digest, retrieved).
  - Mirrors are per region.
- **Policy artefacts** (IANA special-purpose registries, PSL, the robots matcher version, CDN ASN lists, major-engine tokens, usage mapping, the basis policy table, content-policy categories) are versioned, signed, reviewed by their owner (D5) and rolled out by epoch (C3 D12). A change that *widens* permissiveness needs two reviewers.
- **Browser and parser libraries:** pinned versions, a ≤ 72 h critical-patch SLA, and canary pools before fleet rollout (C5 D14).

**Options considered:** (a) best-effort pinning; (b) L3 everywhere at C0; (c) **L2 at C0, L3 at the design point, plus format and artefact rules (chosen)**.
**Why not the others:**
- (a) gives no tamper evidence.
- (b) delays C0 for a hardened build platform before there is anything to protect.

**Evidence class:** E4 (F12), E5.
**Invariant:** **proposed INV-K3-e** (only artefacts with verified provenance and a permitted format are loaded or deployed).
**Failure mode:** **An upstream package is compromised (a malicious minor release).** *Effect:* blocked by the lockfile. If it is adopted, provenance shows the source but not intent. *Detect:* SBOM diff review on dependency bumps; vulnerability feeds. *Recover:* revoke the artefact digest (E5's `revoked` state for model artifacts, extended to images); roll forward.
**Implication for the spec:** E3's registry adds the format check. C3's policy registry adds signing.
**Outline delta:** EXTENDS `26_E3` CT-141 and `17_C3` CT-C3-05.

### D11 — Legal holds and the legal-records store: holds delay purge only, are scoped and dated, and live in a sealed store with no serving path

**Decision:**
- **A `LegalHold` (CT-K3-4)** names scope keys, copy classes and an end date. It is created only by the legal role and audited. E5's purge plan reads holds and sets `hold_until`, while suppression proceeds regardless. **A hold never delays RM1.**
- **Allowed holds:**
  - preservation duties (CSAM, F9);
  - litigation holds on specific scopes;
  - the tenant-hosted put-back window (D3).

  A hold is capped at its legal basis. Expiry triggers the purge, and the receipt records the delay.
- **The legal-records store** holds sealed `RemovalRequest` fields, notices and counter-notices, sender reliability, identity-proof references and preservation items. It is region-local, envelope-encrypted under the legal KEK, has no serving read path, and is access-audited.
- **Retention.** Request records are kept until close + 3 years (PROPOSED; counsel sets it). Erasure scope clear text is dropped at close. Hashed scope keys are kept for as long as the suppression is.
- **Restore paths** (E1 DR, G5 rebuild, KE resync) replay the PurgeLog and the deny set before serving (`28_E5` D11). They never restore the legal store into a serving region.

**Options considered:** (a) no holds (purge always); (b) holds that also delay suppression; (c) **holds that delay purge only (chosen)**.
**Why not the others:**
- (a) cannot meet a preservation duty.
- (b) re-exposes the content during the hold, which no legal basis requires.

**Evidence class:** E4 (F4, F9), E5 on `28_E5` D11.
**Invariant:** INV-4, INV-68 (a hold is an explicit, receipted exception), **INV-K3-f**.
**Failure mode:** **A hold is created with no end date.** *Effect:* bytes would persist indefinitely. *Prevent:* the schema requires `until`, and K2 alerts on holds within 30 days of expiry and on any hold older than its basis cap.
**Implication for the spec:** E5's CT-162 consumes `hold_id`. E1 class 27 (exports) references holds.
**Outline delta:** EXTENDS `28_E5` D11 holds; NEW store.

### D12 — Stored tenant outputs and recipients: redact and purge, keep recipients enumerable, send no per-item notice at C0

**Decision:**
- Erasure and legal bases reach tenants' stored job outputs by **read-time redaction** (I4, REQ-I4-31) plus a purge rewrite (E5 class 21). The citation index keeps the affected `(team, job_id, item_id)` set enumerable (`28_E5` D10 step 7).
- **No per-item notice is sent to tenants at C0.** A notice would disclose the erasure to a third party (`14_B3` D11 §10). Art. 19's "disproportionate effort" carve-out is not relied on, and the question is flagged (q-candidate).
- **The design keeps notification switchable.** An `extended` webhook event `removal.applied {job_id, item_ids[]}`, with no scope or basis, can be enabled per legal ruling, because the recipient set is already computed.

**Options considered:** (a) notify each tenant per item; (b) never notify, without the enumeration; (c) **enumerate always, notify off by default (chosen)**.
**Why not the others:**
- (a) leaks erasures.
- (b) makes a later legal ruling expensive to implement.

**Evidence class:** E4 (F5 Art. 19), E5.
**Invariant:** INV-4, INV-8 (exception), INV-147.
**Failure mode:** **The citation index lags its watermark.** *Mitigation:* read-time redaction is the authority. The class-21 receipt waits for the watermark (`28_E5` D10).
**Implication for the spec:** I4 holds the event type in reserve. OQ-064 narrows to "is notice required?".
**Outline delta:** NARROWS OQ-064; CONFIRMS `28_E5` OQ 2's hedge.

---

## 7. Deep dives (mechanism → invariant → decision)

### 7.1 Why suppression adds commute and lifts do not

**Mechanism.**
- The deny set is a set of records keyed by `(scope, basis, request_id)`. An add is idempotent: inserting the same key twice is one record.
- Enforcement asks "is any active record covering this key?". The answer is monotone in the set of adds, so applying adds in any order or with duplicates converges (a grow-only set).
- A lift is not monotone. "Remove record r" applied before r arrives is lost, and applied after a newer add for the same scope it must not remove the newer one.

**Invariant.** INV-K3-b: lifts name exact record ids and are issued only by the fenced home writer, and adds may come from anywhere.

**Decision.** D1's emergency path is safe because it only adds. The home writer's epoch orders lifts relative to every add it has merged. A lift cannot remove an add it has not seen, because it names ids, not scopes. This is the same reasoning that lets J1 fail open on rate limits but never on revocation.

### 7.2 Why erasure must be global at an API

**Mechanism.** Google v CNIL ties the reach of de-referencing to the *versions of the search engine* and to measures that act on the *searcher's* location (F6). An API's "version" is its serving region. An agent in the EU may call a US-region key, and a US application may serve EU users. No measure available to us observes the end user.

**Invariant.** INV-4 says that removal dominates on every read path. A region-scoped erasure would hold on some paths and fail on others for the same end user.

**Decision.** Global by default (D2). The cost is over-suppression outside the EU. The Art. 17(3)(a) balancing at review limits it, and the operator may choose region scoping knowing it cannot be enforced (q-candidate).

### 7.3 Why the review queue, not RM1, is the bottleneck, and why that is fine

**Mechanism.** At the hypothetical volumes (N1, N4):
- the broadcast log grows ≈ 96 MB/month (N6), so the write rate is not the constraint;
- review is ≈ 830 reviewer-hours/month (N5), so review effort is the constraint;
- RM1 is minutes and purge is days, but review is days by design. It is the only stage where a fraudulent request is stopped.

**Invariant.** INV-K3-a: no suppression without a basis and evidence.

**Decision.** RM0 is a separate lane with its own target. Capacity is a parameter: fewer reviewers lengthen RM0, never weaken validation (as in Y6 Q-F). The expedited lane jumps the queue only for court orders.

### 7.4 Why a TDM reservation removes a page from KE extraction but not from search

**Mechanism.** Art. 4(3) conditions the TDM exception on the absence of an express machine-readable reservation (F7). KE claim extraction analyses text "to generate information", which is the definition on its face. Search indexing serves the vocabulary's `search` category, which the IETF draft and the CDN signal keep separate from AI use (`17_C3` F7, F8).

**Invariant.** INV-K3-g (most-restrictive composition) and INV-5 (the preference travels with the observation).

**Decision.**
- The mapping excludes extraction and generative use, and keeps indexing (D5).
- The cost is KE coverage on reserving sites, which K1 measures.
- Whether indexing itself is TDM goes to the operator. Either answer is a mapping version applied at serving and extraction time, with no re-crawl.

### 7.5 Why ZDR's override list has exactly one entry

**Mechanism.** ZDR promises no content retention beyond the request (J2 D6), with a 10-minute terminal window (F2). A legal-hold capture keeps content. Only a preservation *duty* justifies breaking the promise. Among the categories in CT-K3-9, only CSAM carries a statutory preservation rule in the sources read (F9). Every other category is served by hash plus verdict, which keeps ZDR intact and escalation auditable (J2 D10).

**Invariant.** INV-148 and INV-K3-f.

**Decision.** D6: one override, sealed, custodian-bound, one year.

---

## 8. Trade-offs and alternatives (by mechanism; Exa labelled)

| Concern | Options compared | Ours | Exa (as of 2026-11-30) |
|---|---|---|---|
| Removal intake | email inbox · web forms with review · self-serve verified owners · automated directives | all four, trust-split (D1, D3) | **DOCUMENTED:** noindex at re-fetch; `support@` email from the domain (F3). Forms, takedown and erasure processes **UNKNOWN** |
| Decision writer | single global · multi-writer OR-set · single writer + add-only regional | single writer for lifts, add-only regional (D1) | UNKNOWN |
| Erasure reach | name-query de-referencing · per-region · global | global (D2) | UNKNOWN |
| Legal status code | 451 · `SOURCE_NOT_AVAILABLE` · silent omission | silent in lists; `SOURCE_NOT_AVAILABLE` on named URLs (F11) | UNKNOWN |
| Takedown purge | none · immediate · held for put-back | none for crawled (suppress, then RM2); a hold for tenant-hosted (D3) | UNKNOWN |
| Robots fallback | own → engines → `*` (Exa) · RFC-strict · never more permissive than `*` | the last (D5) | **DOCUMENTED:** own → major engines → `*` (`17_C3` F1) |
| ZDR terminal hold | 24 h · 1 h · 10 min | 10 min (D6) | **DOCUMENTED:** 10 min (F2) |
| ZDR scope | separate stack · feature removal | feature removal (J2 D6) | **DOCUMENTED:** a per-product availability table; Websets excluded (F1) |
| HIPAA-like | separate stack · cached-retrieval-only mode | the mode (J2) | **DOCUMENTED:** cached-retrieval-only per-request mode (F1) |
| Sanctions block | at the WAF (non-JSON) · at the edge (JSON) | JSON at the edge where possible (J2 §5.9) | **DOCUMENTED:** Cloudflare WAF, may be non-JSON (F1) |
| SSRF | per-service checks · a forward proxy · guard library + register + default-deny | the last (D7) | UNKNOWN (`18_C4` §8) |
| Parser isolation | containers · VM per parse · tiers | tiers (D8) | UNKNOWN |
| Leak response | revoke · quarantine · clamp then revoke | clamp then revoke (D9) | UNKNOWN |
| Build integrity | pinning · SLSA L2 · SLSA L3 | L2 → L3 (D10) | **DOCUMENTED:** SOC 2 Type II (F1); build practice UNKNOWN |
| Model formats | any · non-executable only | non-executable only (D10) | UNKNOWN |

---

## 9. Failure modes and drills

| # | Inject | Expected | Detect | Invariant |
|---|---|---|---|---|
| K3-FD-1 | Home region down for 2 h; 300 noindex directives and one erasure arrive | noindex adds originate regionally and are applied in every region within RM1. The erasure waits in RM0 (it needs review). No lift is possible. Home merges on recovery, and the diff is empty | RM1 histogram; merge diff | INV-4, INV-K3-b |
| K3-FD-2 | A lift and a fresh erasure of the same URL race | the lift names an old record id, the new record stays, and the URL remains suppressed | a resurrection fixture (E5 FD) | INV-K3-b |
| K3-FD-3 | A forged takedown with fields (ii)–(iv) and no signature | `needs_info`; no suppression | intake state counts | INV-K3-a |
| K3-FD-4 | A takedown naming one URL whose 40 mirrors exist | one URL suppressed; mirrors returned as suggestions only | a scope diff test | `28_E5` D10 |
| K3-FD-5 | An erasure from an EU requester, then a US-region key queries the URL | suppressed in the US region too | a cross-region leak test | INV-4 (D2) |
| K3-FD-6 | A named-URL Contents request for an erased URL | `SOURCE_NOT_AVAILABLE`, byte-identical in tag and shape to an unreachable host | a response-shape diff | INV-8 exception |
| K3-FD-7 | A ZDR Agent run finishes; poll at +9 min and +11 min | 200, then not found; blobs shredded | a shred audit; the canary-token audit | INV-148 |
| K3-FD-8 | A CSAM classifier hit on a crawled page | suppressed everywhere at RM1; sealed capture; purge of every other copy held only where the hold names it; no serving read of the capture | the preservation-store audit | INV-K3-f |
| K3-FD-9 | A new extraction step calls a stock HTTP client to `169.254.169.254` | the deploy lint fails; at runtime default-deny drops it with no packet out | the lint; the egress canary; the firewall log | INV-K3-c |
| K3-FD-10 | An `https` URL presents an expired certificate | `tls_invalid`; no downgrade; the user fetch gets `SOURCE_NOT_AVAILABLE` | outcome counts by class | INV-5 |
| K3-FD-11 | A Tier PROC parser crash with a sandbox violation | the worker is killed; the observation is quarantined; an E5 repair after the patch | violation counter | INV-K3-d |
| K3-FD-12 | A data-plane key appears in a public repository | `exposed` within seconds of the verified hit; spend clamped; revoked at 1 h; the owner notified | the scanner intake log | INV-6 |
| K3-FD-13 | An unsigned image or a pickle-format model is submitted | deploy admission or registry intake refuses it | admission logs | INV-K3-e |
| K3-FD-14 | An LLM provider's retention terms move to 90 days | the deployment is ineligible for non-ZDR traffic; rerouted in-class; the receipt notes the bound | the provider-registry review | class 31 (D6) |
| K3-FD-15 | Breach tabletop: one sink leaked a day of non-ZDR request metadata | the sink registry plus the citation index enumerate affected teams and data classes within 24 h, inside Art. 33's 72 h | a tabletop timing | Art. 32/33 (F5) |

---

## 10. Evolution (v0 → design point → 10×)

- **v0 (S0 reference build):**
  - the removal service is a table with the machine bases and an email-backed legal intake;
  - the basis policy table and the egress register are config files with a lint;
  - Tier PROC uses a stock process sandbox;
  - SLSA L1 (provenance exists);
  - a bootstrap corpus carries `acquisition_basis = bootstrap:<terms_id>`, and person extraction is disabled for it (F10).
- **C0/C1:**
  - all intake channels except list ingest;
  - the owner console at C1;
  - the epoch cutter on CT-155;
  - the emergency add path;
  - SLSA L2;
  - the custody register in a regional KMS;
  - the canary egress test;
  - the CSAM preservation store.
- **Design point (Q-23):**
  - the review queue sized by N5;
  - SLSA L3;
  - list ingest (C2) if counsel rules that it applies;
  - published egress ranges;
  - quarterly provider-retention reviews.
- **At 10×:** removal volume grows roughly linearly with the corpus. The deny set stays in memory (≈ 1.25 GB filter at 10⁹ keys), and review staffing is the only linear cost. Nothing structural changes. If the review queue backs up, the lever is better requester tooling (bulk verified owners), never weaker validation.

---

## 11. Invariants upheld (and how)

| INV | How |
|---|---|
| INV-4 | intake feeds the frozen CT-B3-07. The emergency add path keeps RM1 during a home outage (D1). Holds never delay suppression (D11) |
| INV-5 | the acquisition basis, verdict provenance and usage preference travel with observations (D4, D5); TLS failures are not attributed (D7) |
| INV-8 | every refusal is typed; per-item suppression stays the one undisclosed exception, with no 451 (D2, F11) |
| INV-9, INV-85 | entity ids reserved; do-not-resurrect keys minimal and purpose-bound (D4) |
| INV-10 | tenant-scoped bases and the legal store stay in-region; KMS roots are regional (D2, D9, D11) |
| INV-12 | lifts only by the fenced home writer (D1) |
| INV-32, INV-37 | identity and signing custody (D9); honest identity, no circumvention (D5) |
| INV-33, INV-34 | one guard library; renderer has no route; a register plus default-deny (D7) |
| INV-52, INV-68 | class 31 added; holds are receipted exceptions (D6, D11) |
| INV-67 | salt rotation is a derive-before-move migration (D4) |
| INV-79 | licence class extended to dataset terms (D4) |
| INV-129, INV-125 | the DATAFLOW tier (D8) |
| INV-147, INV-148, INV-149 | tenant-scoped takedowns; the ZDR 10 min hold and numeric-only records; no credential passthrough (D3, D6, D9) |
| INV-165, INV-166 | robots never more permissive than `*`; fail-closed robots unchanged (D5) |
| **INV-K3-a** | every active suppression links to a decision (basis + evidence) or to a machine directive's observation |
| **INV-K3-b** | suppression adds are order-independent and multi-origin; lifts are single-writer and name ids |
| **INV-K3-c** | no workload opens a connection outside its registered egress kind |
| **INV-K3-d** | untrusted bytes are parsed or rendered only where no secret and no route exist |
| **INV-K3-e** | only provenance-verified artefacts in permitted formats load or deploy |
| **INV-K3-f** | a legal hold is the only override of purge or ZDR; it is scoped, dated, custodian-bound and audited |
| **INV-K3-g** | robots fallbacks, usage preferences, licence classes and dataset terms compose most-restrictively |

---

## Reference product

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (crawler page 2026-11-13; FAQ): noindex removes at the next re-fetch; robots controls crawling only; contact by email from the domain (F3).
> - **DOCUMENTED** (Agent docs, retrieved 2026-11-30): ZDR run data retrievable up to 10 minutes after a terminal state (F2).
> - **DOCUMENTED:** SOC 2 Type II; ZDR (Growth, Enterprise; not Websets); HIPAA cached-retrieval-only mode; a sanctions block at the WAF (F1).
> - **UNKNOWN:** takedown and erasure processes, clocks, holds, SSRF and isolation mechanics.

---

## Open questions

1. **Robots precedence (q-candidate; OQ-348).** D5 departs from Exa's documented chain so that we are never more permissive than `*`. *Hedge:* one policy-artefact line, so the operator can choose Exa-exact.
2. **Global erasure (q-candidate).** D2 makes erasure global because an API cannot geolocate end users (F6). The alternative is region-scoped erasure, accepted as unenforceable. *Hedge:* `region_scope` already exists in CT-B3-07.
3. **Is search indexing TDM under Art. 4? (q-candidate).** D5 treats KE extraction and generative use as TDM, and indexing as `search`. *Hedge:* a mapping version, with no re-crawl.
4. **Recipient notification (q-candidate; OQ-064, Art. 19).** No per-item notice at C0. The recipient set is enumerable and the `extended` event is reserved (D12).
5. **Data-broker status and list ingest (q-candidate; F8).** Is the people/Websets vertical a "data broker" activity? The list format is unread (privacy.ca.gov 403). *Hedge:* C2 extension, off.
6. **§2258A applicability** (counsel). Whether a search API is a "provider" for §2258A. *Hedge:* the preservation store exists and is used only on a reported item.
7. **ZDR 10-minute hold (CF with `45_I4` D13).** F2 contradicts I4's "24 h (exact)". If Exa's page changed after I4's read, X2 records the change under Q-20 as a delta. Either way the current Exa text governs.
8. **Retention of legal records** (3 years after close) and identity-proof references (close + 90 days) are PROPOSED for counsel.
9. **Publishing aggregate removal counts** (a transparency report). Internal at C0, and Exa publishes Delete Act metrics only (F3). Operator choice.
10. **Exa's terms of service** were INACCESSIBLE (F3). A later row with a PDF tool should read them for any customer-facing removal or acceptable-use terms we should mirror in `compat` docs. *Public-edition note (2026-12-01): the terms were read after this note was written. The operator's ruling Q-51 (ADR-081) follows from them: the public edition publishes no result of a live call to the reference API, and any build-time call to it needs the reference provider's written permission.*
11. **The `exposed` spend clamp value** (`min(plan floor, $5/day)`) waits on K4 prices.
12. **X2 items:** CF-158 (D9), part of CF-152 (D9 recommendation), CT-B3-07 enum additions (D2), the CT-155 region-originated stream (D1), E5 class 31 (D6), REQ-I4-32 and REQ-J2-07 (10 min).

## Spec requirements emitted

1. **REQ-K3-01 (MUST)** The removal service accepts requests on every CT-B3-07 basis through the channels of D1. Requests are idempotent on `request_id`, and records follow the §4 state machine. *Acceptance:* a replayed intake produces one request. Each state transition is audited.
2. **REQ-K3-02 (MUST)** Machine bases (noindex, `usage_pref`, policy, vendor_withdrawal, tenant_delete, derived) are decided with zero intake delay (`t_rm_accept = t_received`). *Acceptance:* RM0 histogram = 0 for these bases.
3. **REQ-K3-03 (MUST, C0)** A legal-takedown channel validates §512(c)(3)(A) elements, moves to `needs_info` when (ii)–(iv) are present but others are missing, and publishes a designated-agent contact. *Acceptance:* the K3-FD-3 fixture.
4. **REQ-K3-04 (MUST)** A takedown suppresses only the references it lists. Related scopes are suggestions and are never auto-suppressed. *Acceptance:* K3-FD-4.
5. **REQ-K3-05 (MUST)** RM0 for legal and erasure requests is ≤ one month (hard) and measured per basis. RM1 p99 ≤ 15 min from `t_rm_accept`. RM2 ≤ 30 days, or hold expiry + 30 days for held sub-bases. *Acceptance:* K2 lane histograms; RM1 drill.
6. **REQ-K3-06 (MUST)** Suppression adds may originate in any region while the home writer is unavailable. Lifts are issued only by the fenced home writer and name the record ids they lift. *Acceptance:* K3-FD-1, K3-FD-2.
7. **REQ-K3-07 (MUST)** Erasure suppressions default to `region_scope: global`. Region scope is used only for orders naming a jurisdiction that maps to serving regions. *Acceptance:* K3-FD-5.
8. **REQ-K3-08 (MUST)** No response discloses suppression per item. A suppressed named URL returns `SOURCE_NOT_AVAILABLE`, identical to an unreachable source, and HTTP 451 is never emitted. *Acceptance:* K3-FD-6 response-shape diff.
9. **REQ-K3-09 (MUST)** Crawled-content takedowns carry no purge hold. Tenant-hosted takedowns (C3 tier) hold purge through the §512(g) put-back window and record a repeat-infringer strike on CT-294. *Acceptance:* a basis-table test per sub-basis.
10. **REQ-K3-10 (MUST)** The owner console (C1) verifies host control by DNS TXT or file token on every request and on every lift. *Acceptance:* the verification fixtures.
11. **REQ-K3-11 (MUST)** The basis policy table (CT-K3-3) is a versioned, signed artefact read by every enforcement point and by E5. Changing a clock or a hold needs no code change. *Acceptance:* a config-only change test.
12. **REQ-K3-12 (MUST)** Shared person entities carry no `special`-sensitivity predicates and no personal email or phone predicates. The schema lint rejects them. *Acceptance:* schema lint; F6 audit probe.
13. **REQ-K3-13 (MUST)** Do-not-resurrect keys are salted hashes under a regional KMS salt. They are used only for re-mint blocking, excluded from analytics and exports, and rotated by derive-before-move. *Acceptance:* access-policy test; INV-85 resurrection fixture.
14. **REQ-K3-14 (MUST)** Every observation records `acquisition_basis`. Bootstrap observations whose terms carry `no_pii_harvest` never feed person-claim extraction. *Acceptance:* an extraction-gate test on a bootstrap sample.
15. **REQ-K3-15 (SHOULD, q-candidate)** Crawler robots evaluation is never more permissive than the `*` group when the site has no group for our token. *Acceptance:* C3-FD-3 → no crawl.
16. **REQ-K3-16 (MUST)** An express AI/TDM reservation excludes the page from generative inputs and from KE claim extraction, and leaves search indexing as the mapping states. *Acceptance:* the mapping matrix test.
17. **REQ-K3-17 (MUST)** ZDR job run data is retrievable for ≤ 10 minutes after a terminal state, then crypto-shredded. Intermediate state is shredded at the same time. *Acceptance:* K3-FD-7.
18. **REQ-K3-18 (MUST)** Under ZDR, `SynthesisRecord`s and every other diagnostic record contain no `doc_key`, URL, cite id or character range. *Acceptance:* the canary-token audit.
19. **REQ-K3-19 (MUST)** External LLM and Connect deployments carry `retention_days` and `zdr_eligible`. Non-ZDR traffic goes only to deployments with retention ≤ 28 days or deletion support; ZDR traffic only to eligible ones. Copy class 31 is registered. *Acceptance:* routing tests; class-31 receipt.
20. **REQ-K3-20 (MUST)** Only the `csam` content-policy category triggers a sealed preservation capture, under a one-year `LegalHold`. Every other category keeps hash, verdict and timestamp only. *Acceptance:* K3-FD-8; the ZDR audit.
21. **REQ-K3-21 (MUST)** Legal holds delay purge only, never suppression. They require an end date and a custodian role, are audited, and alert before expiry. *Acceptance:* schema test; the hold-expiry alert.
22. **REQ-K3-22 (MUST)** Every workload has an egress-register row. Network policy is default-deny and lint-checked against the register. Arbitrary destinations are reachable only through the C4 guard library. *Acceptance:* deploy lint; K3-FD-9; quarterly egress canary.
23. **REQ-K3-23 (MUST)** `https` certificate failures are typed `tls_invalid` outcomes, with no insecure retry and no downgrade. *Acceptance:* K3-FD-10.
24. **REQ-K3-24 (MUST)** Every parser and model-reading site has an isolation-register row (VM, PROC or DATAFLOW), and no secret is present in VM or PROC workloads. *Acceptance:* register lint; K3-FD-11; a secret-presence scan of parser images.
25. **REQ-K3-25 (MUST)** Every key class has a custody-register row with root, holders, rotation, revocation bound and leak response. *Acceptance:* a register-completeness check; the rotation drills.
26. **REQ-K3-26 (MUST)** A verified data-plane key leak sets `exposed`, clamps spend at once and revokes at 1 h. A service-key leak, or a spend spike, revokes immediately. *Acceptance:* K3-FD-12.
27. **REQ-K3-27 (MUST)** Deploy admission requires signed provenance (SLSA Build L2 at C0, L3 at the design point). *Acceptance:* K3-FD-13 (unsigned image refused).
28. **REQ-K3-28 (MUST)** Model weights load only from non-executable tensor formats, are content-addressed and licence-gated. *Acceptance:* K3-FD-13 (pickle refused).
29. **REQ-K3-29 (MUST)** Policy artefacts are signed, owner-reviewed and rolled out by epoch, and a permissiveness-widening change needs two reviewers. *Acceptance:* artefact registry checks.
30. **REQ-K3-30 (SHOULD)** Critical CVEs in VM- or PROC-tier components are patched fleet-wide within 72 h. *Acceptance:* the patch-SLA report.
31. **REQ-K3-31 (MUST)** The sink registry plus the citation index can enumerate the affected teams, data classes and items for any sink or scope within 24 h. *Acceptance:* K3-FD-15 tabletop.
32. **REQ-K3-32 (MAY, C2)** A data-broker deletion-list ingest matches lists against the strong-key index at least every 45 days and emits entity-scoped erasures. *Acceptance:* a list fixture → suppression.
33. **REQ-K3-33 (SHOULD)** Demand-derived URLs enter the shared frontier only at k ≥ 3 distinct non-ZDR, non-pinned teams, after the capability-URL heuristic and a deny-set check. *Acceptance:* admission tests.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)
- k3-s1 · Exa Security Overview · docs · security · E2 · undated · 2026-11-30T04:04:02Z · https://exa.ai/docs/admin/security/overview.md · read
- k3-s2 · Exa Zero Data Retention · docs · security · E2 · undated · 2026-11-30T04:04:02Z · https://exa.ai/docs/admin/security/zero-data-retention.md · read
- k3-s3 · Exa HIPAA · docs · security · E2 · undated · 2026-11-30T04:04:03Z · https://exa.ai/docs/admin/security/hipaa.md · read
- k3-s4 · Exa FAQs · docs · product · E2 · undated · 2026-11-30T04:04:03Z · https://exa.ai/docs/admin/faqs.md · read
- k3-s5 · Exa docs index (llms.txt) · docs · product · E2 · rolling · 2026-11-30T04:03:57Z · https://exa.ai/docs/llms.txt · read
- k3-s6 · Exa Agent quickstart (ZDR section) · docs · agentic · E2 · undated · 2026-11-30T04:08:14Z · https://exa.ai/docs/agent/quickstart.md · read
- k3-s7 · Exa Search Crawler page · docs · acquisition · E2 · 2026-11-13 · 2026-11-30T04:04:19Z · https://crawler.exa.ai/ · read (re-fetch of S-026)
- k3-s8 · Exa Privacy Policy · policy · legal · E2 · 2026-06-29 · 2026-11-30T04:04:17Z · https://exa.ai/privacy-policy · read
- k3-s9 · Exa Terms of Service (PDF) · policy · legal · E2 · unknown · 2026-11-30T04:04:18Z · https://exa.ai/terms · INACCESSIBLE (subset-font PDF; no text tool)
- k3-s10 · 17 U.S.C. §512 · statute · legal · E4 · current · 2026-11-30T04:05:27Z · https://www.law.cornell.edu/uscode/text/17/512 · read
- k3-s11 · GDPR Art. 17 · regulation · privacy · E4 · 2016 · 2026-11-30T04:05:28Z · https://gdpr-info.eu/art-17-gdpr/ · read
- k3-s12 · GDPR Art. 12 · regulation · privacy · E4 · 2016 · 2026-11-30T04:05:29Z · https://gdpr-info.eu/art-12-gdpr/ · read
- k3-s13 · GDPR Art. 19 · regulation · privacy · E4 · 2016 · 2026-11-30T04:05:29Z · https://gdpr-info.eu/art-19-gdpr/ · read
- k3-s14 · GDPR Art. 33 · regulation · security · E4 · 2016 · 2026-11-30T04:05:30Z · https://gdpr-info.eu/art-33-gdpr/ · read
- k3-s15 · GDPR Art. 32 · regulation · security · E4 · 2016 · 2026-11-30T04:05:31Z · https://gdpr-info.eu/art-32-gdpr/ · read
- k3-s16 · GDPR Art. 21 · regulation · privacy · E4 · 2016 · 2026-11-30T04:05:31Z · https://gdpr-info.eu/art-21-gdpr/ · read
- k3-s17 · GDPR Art. 9 · regulation · privacy · E4 · 2016 · 2026-11-30T04:10:30Z · https://gdpr-info.eu/art-9-gdpr/ · read
- k3-s18 · CJEU C-507/17 Google v CNIL · judgment · privacy · E4 · 2019-09-24 · 2026-11-30T04:05:32Z · https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:62017CJ0507 · read
- k3-s19 · Directive (EU) 2019/790 (DSM), Arts. 2, 4 · directive · copyright · E4 · 2019 · 2026-11-30T04:05:32Z · https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32019L0790 · read
- k3-s20 · EU AI Act Art. 53 · regulation · copyright/AI · E4 · 2024 · 2026-11-30T04:05:33Z · https://artificialintelligenceact.eu/article/53/ · read
- k3-s21 · CPPA data brokers / DROP · regulator page · privacy · E4 · 2026 · 2026-11-30T04:05:33Z · https://cppa.ca.gov/data_brokers/ · read
- k3-s22 · CA privacy portal, data brokers · regulator page · privacy · E4 · — · 2026-11-30T04:06:25Z · https://privacy.ca.gov/data-brokers/ · INACCESSIBLE (HTTP 403)
- k3-s23 · 18 U.S.C. §2258A · statute · trust & safety · E4 · current · 2026-11-30T04:07:29Z · https://www.law.cornell.edu/uscode/text/18/2258A · read
- k3-s24 · Common Crawl Terms of Use · dataset terms · acquisition · E4 · 2024-03-07 · 2026-11-30T04:06:52Z · https://commoncrawl.org/terms-of-use · read
- k3-s25 · RFC 7725 (HTTP 451) · RFC · protocol · E4 · 2016-02 · 2026-11-30T04:05:34Z · https://www.rfc-editor.org/rfc/rfc7725.txt · read
- k3-s26 · SLSA v1.0 levels · specification · supply chain · E4 · 2023 · 2026-11-30T04:05:34Z · https://slsa.dev/spec/v1.0/levels · read
- k3-s27 · Sigstore overview · OSS docs · supply chain · E4 · rolling · 2026-11-30T04:06:53Z · https://docs.sigstore.dev/about/overview/ · read
- k3-s28 · Safetensors docs · OSS docs · supply chain · E4 · rolling · 2026-11-30T04:06:52Z · https://huggingface.co/docs/safetensors/index · read
- k3-s29 · OWASP LLM01 Prompt Injection · security guidance · security · E4 · 2025 · 2026-11-30T04:05:34Z · https://genai.owasp.org/llmrisk/llm01-prompt-injection/ · read
- k3-s30 · Google Transparency Report (copyright; EU privacy) · transparency · legal · E1-like · rolling · 2026-11-30T04:07:48Z · https://transparencyreport.google.com/copyright/overview?hl=en · INACCESSIBLE (JavaScript shell, no figures)

### Claims (load-bearing)
- k3-c1 · Exa ZDR Agent run data is retrievable up to 10 min after a terminal state; `previousRunId` → 400; four eligible Connect providers · E2 · agentic/ZDR · 2026-11-30 · VERIFIED · k3-s6
- k3-c2 · Exa: SOC 2 Type II; ZDR on Growth/Enterprise; Websets not supported under ZDR; HIPAA mode is cached retrieval only on /search and /contents · E2 · security · 2026-11-30 · VERIFIED · k3-s1–s3
- k3-c3 · Exa blocks sanctioned regions at a Cloudflare WAF, possibly non-JSON · E2 · platform · 2026-11-30 · VERIFIED · k3-s1
- k3-c4 · Exa's owner contact is email from the domain; no takedown, erasure process or clock is documented · E2 · removal · 2026-11-30 · VERIFIED (absence = unknown) · k3-s7, k3-s8
- k3-c5 · §512(d): location tools remove or disable access to the reference; the notice identifies the link · E4 · legal · VERIFIED · k3-s10
- k3-c6 · §512(g) put-back (10–14 business days) is for subscriber-hosted material · E4 · legal · VERIFIED · k3-s10
- k3-c7 · Google v CNIL: de-referencing across all Member State versions, not worldwide, with measures that effectively prevent or seriously discourage · E4 · privacy · VERIFIED · k3-s18
- k3-c8 · DSM Art. 4(3): the TDM exception yields to an express machine-readable reservation; AI Act Art. 53(1)(c) obliges GPAI providers to honour it · E4 · copyright · VERIFIED · k3-s19, k3-s20
- k3-c9 · Delete Act: from 2026-08-01 data brokers process DROP deletion lists at least every 45 days · E4 · privacy · VERIFIED · k3-s21
- k3-c10 · §2258A: report after actual knowledge; no duty to scan; preserve one year after a report · E4 · trust & safety · VERIFIED · k3-s23
- k3-c11 · Common Crawl ToU prohibits harvesting personal information for use separately from the crawled content · E4 · acquisition · VERIFIED · k3-s24
- k3-c12 · HTTP 451 should explain the legal demand · E4 · protocol · VERIFIED · k3-s25

### Glossary
- **RM0:** the removal-intake lane, receipt → decision (`t_received` → `t_rm_accept`).
- **Region-originated add:** a suppression inserted by a non-home region while the home writer is unavailable; add-only.
- **Basis policy table (CT-K3-3):** a versioned map from basis to reach, clocks, holds, region default and lift rule.
- **Legal hold:** a scoped, dated, audited delay of purge (never of suppression).
- **Preservation store:** the sealed, region-local store for statutory preservation (CSAM class only).
- **Egress register / isolation register / custody register / attestation policy:** K3's four checked registers (CT-K3-5…8).
- **`acquisition_basis`:** an observation field: `own_crawl`, `user_fetch`, `vendor:<contract>` or `bootstrap:<terms_id>`.
- **`exposed` (key state):** a verified leak; spend clamped at once, revoked at 1 h.
- **Copy class 31 (external processor):** bytes sent to an external LLM or Connect provider, bounded by contract retention.
- **Tier VM / PROC / DATAFLOW:** the isolation tiers for untrusted input.

### Contracts
- CT-K3-1 `RemovalRequest` · intake adapters → removal service · idempotent on `request_id`; sealed fields.
- CT-K3-2 `RemovalDecision` · removal service → CT-071 writer, E5, requester notice · `t_rm_accept`; reason codes.
- CT-K3-3 Basis policy table · K3 → B3 enforcement points, E5, C1, C6 · versioned, signed.
- CT-K3-4 `LegalHold` · K3 → E5 (CT-162 `hold_until`), E1 exports, preservation store · purge delay only.
- CT-K3-5 Egress register · K3 → network policy, deploy lint, K2.
- CT-K3-6 Untrusted-input isolation register · K3 → C4, C5, D1, D2, F2, H5, I1–I5, K2.
- CT-K3-7 Secret-custody register · K3 → all key holders, K2.
- CT-K3-8 Artefact-attestation policy · K3 → deploy admission, E3 registry, C3 policy registry.
- CT-K3-9 Content-policy categories · K3 → J1 S6, D3 (CT-127), J2 (CT-294).
- CT-K3-10 Dataset-terms registry · K3 → C1/E1 (CT-074 `acquisition_basis`), F2 (`license_class`), D3.
- CT-K3-11 Requester notice · removal service → requester.
- **Changed:** CT-071 / CT-B3-07 basis enum + `court_order` and the sub-bases `objection` and `policy:<category>` (additive). CT-155 + a region-originated add stream. CT-161 + class 31. CT-056 + `retention_days` and `zdr_eligible`. CT-052 key state machine `active → exposed → revoked → deleted`. CT-074 + `acquisition_basis`. F1 predicate registry + `sensitivity`.

### Invariants
- Proposed: **INV-K3-a** (basis and evidence for every suppression), **INV-K3-b** (adds commute, multi-origin; lifts single-writer by id), **INV-K3-c** (registered egress only), **INV-K3-d** (untrusted bytes parsed without secrets or routes), **INV-K3-e** (attested, non-executable artefacts only), **INV-K3-f** (legal hold is the only override of purge or ZDR; scoped, dated, audited), **INV-K3-g** (most-restrictive composition of robots fallbacks, usage preferences, licence classes and dataset terms).
- Refined: INV-4 (`D_max` measured against the newest of the home epoch and regional adds during a home outage); INV-52/INV-68 (class 31).
- Confirmed: INV-5, 8, 9, 10, 12, 32, 33, 34, 37, 67, 79, 85, 100, 125, 129, 147, 148, 149, 165, 166.

### Conflicts
- k3-cf1 · `45_I4` D13 / REQ-I4-32 "ZDR outputs 24 h (exact)" vs Exa Agent docs "up to 10 minutes after a terminal state" (F2) · resolved here in favour of 10 min; X2 to record whether the source changed (Q-20).
- k3-cf2 · `51_J2` REQ-J2-07 "≤ 1 h or first retrieval" vs F2 · resolved: 10 min.
- k3-cf3 · `17_C3` D3 (Exa's robots chain) vs D5 (never more permissive than `*`) · open; operator q-candidate.
- CF-094 / CF-E5-5 · takedown purge hold vs §512(g) · **resolved**: no hold for crawled content; the put-back hold only for tenant-hosted material (D3).
- CF-158 · leaked-key handling · **resolved** (proposed): clamp at once, revoke at 1 h; service keys immediately (D9).
- CF-152 / Y10 X-4 · K3 recommendation recorded (D9); operator ruling OQ-302 still stands.

### Open questions
- Closed by this note (proposed): OQ-311, OQ-J2-6 (10 min); OQ-309 (hash + verdict, except CSAM preservation); OQ-267 (numeric-only under ZDR); OQ-119 (allowed, k ≥ 3); OQ-163 (adopted); OQ-187 (adopted with limits); OQ-078 (acquisition basis + dataset terms); OQ-085 (typed failure); OQ-092 (never pay at C0); OQ-086 (publish at C1); OQ-073 (k ≥ 3 + heuristic); OQ-072 (no ZDR write-back); OQ-080 (publish Exa's sentence only); OQ-097 (confirmed); OQ-352 (owners named); OQ-B3-06 (`D_max` = 10 min with the regional-add reading).
- Remaining or new q-candidates: OQ-348 (robots precedence, D5); global erasure (D2); is indexing TDM (D5); OQ-064 narrowed to Art. 19 notice (D12); data-broker status (F8); §2258A applicability (F9); aggregate transparency counts.

### Risks
- k3-rk1 · Global erasure over-suppresses public-interest material outside the EU · medium / medium · Art. 17(3)(a) balancing at review; K1 suppressed-share alerts · K3, K1.
- k3-rk2 · The review queue backs up and RM0 breaches one month · medium / high · staffing parameter; bulk verified-owner tooling; expedited lane only for orders · K3, K2.
- k3-rk3 · A provider retention change silently exceeds class 31's bound · low / medium · quarterly registry review; contract-change intake · K3, I4.
- k3-rk4 · Removal-channel abuse (fraudulent takedowns) · medium / medium · element validation, literal scope, sender reliability, owner console · K3.
- k3-rk5 · The robots departure (D5) reduces coverage versus Exa · medium / low · measured; one artefact line to revert · K3, K1.
- k3-rk6 · A free-text claim leaks an Art. 9 category past the predicate lint · medium / high · F6 probe; E5 repair · F2, F6, K3.

### Design inputs
- Worksheet rows proposed: `removal_requests_reviewed_month` = 1e4 (E5 hyp.), `review_min_per_request` = 5 (E5 hyp.), `rm0_business_days` = 5 (PROPOSED), `deny_epoch_s` = 10 (PROPOSED), `zdr_terminal_hold_min` = 10 (E2, k3-s6), `csam_preserve_days` = 365 (E4, k3-s23), `secret_patch_sla_h` = 72 (PROPOSED).
