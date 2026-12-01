# ADR-042: API conventions and developer-surface fidelity

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-076 (Q-44, review-gate amendments)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-B1-04, REQ-B1-63, REQ-J1-27, REQ-J1-28, REQ-J2-05, REQ-J2-06, REQ-J2-10, REQ-J2-11; INV-18, INV-19, INV-149
- **Spec:** Part I (charter: product surfaces and contracts, scope tiers); Part XI (platform shell: SDKs and MCP); Appendix F (Exa disclosure crosswalk: the dated, non-normative observations)

## Context

Most of this cluster's developer-surface questions were already answered at G1 or by a §Q ruling. The registers still show them as open, because no note recorded the closure.

- **Documented contract vs observed behaviour (OQ-011).** Q-38 accepted G1 B1, the documented E2 contract (`Y2` §10). `11_B1` D1 is the precedence rule: the OpenAPI, then the docs prose, then E1 posts. Behaviour that is observed but undocumented enters only as `extended`.
- **Prior interface shapes (CF-030).** Exa's prior public interfaces (`/v1/entities`, `/v1/research-jobs`, Search cursors) differ from the 2026-11-29 contract, which has entities as payloads, the Agent API, and no Search pagination (`03_A3`; meta-plan §3.1.1). B1 gave no explicit disposition, although its D1, D11, D13 and D14 bear on the question.
- **Error envelopes (CF-042).** 09_A8 F4 reports that Exa's SDKs see two envelopes, and attribute the structured one to Agent and monitors. The OpenAPI shows four shapes, with the core envelope on `/monitors` (`11_B1` F1). The register proposed a probe.
- **SDK retry and strictness (OQ-039, OQ-042).**
  - Exa's SDKs do not retry. Its MCP server retries 5xx twice, and its benchmark harness retries five times (09_A8 F2).
  - Exa's SDKs parse leniently (09_A8 F14). The question left open is whether strict third-party clients justify keeping `compat` as the default.
  - Q-38 accepted G1 A4, the cross-surface conventions `11_B1` D1–D16, including D3 (profiles) and D8 (retry classes). It also accepted G1 B3, the scope tiers, including SC-021 (SDKs at C1).
- **The MCP free tier (CF-034).** Exa's MCP code defaults to 2 QPS and 50 requests a day per IP. Its changelog says 3 QPS and 150 a day. The clone ships no keyless tier: SC-040 is NG (Q-38 B3) and `51_J2` D10.
- **MCP revisions (OQ-312).** MCP 2026-07-28 removed protocol sessions and resumable SSE. Older initialise-era revisions are served through a backward-compatibility fallback (`51_J2` F6, E4). No note says how many revisions to support, or for how long. CF-155 (the session header becomes optional metadata) is resolved but still marked proposed.
- **HLD wording (Y10 X-12).** `Y2` §5 says "an interrupted call is not a cancellation". `51_J2` D4 states the same thing in the two-lifetime form, which is consistent with MCP 2026-07-28 (CL-641).
- **Private corpora (OQ-014).** Q-33 ruled them in scope as a C3 extension, with tenant-aware contracts.

**Items disposed here:** OQ-011, CF-030, CF-042, OQ-039, OQ-042, CF-034, OQ-312, Y10-X12, OQ-014. **Ratified, not counted:** CF-153, CF-154, CF-155.

Evidence class: E5 over E2 (`11_B1` F1, F14; `50_J1` F3, F4), E1 code (09_A8 via `11_B1` F14), and E4 (`51_J2` F6, F7).

## Decision

**1. The clone target is the documented contract (OQ-011: closed against Q-38, G1 B1).**
- The clone targets Exa's contract as documented on 2026-11-29 (Q-20), with `11_B1` D1's precedence: OpenAPI, then docs prose, then E1 posts.
- Behaviour that is observed but undocumented is adopted only where it is consistent with the documented semantics, and only as `extended`.
- Conformance tests are generated from the pinned OpenAPI and B1's §5 delta list, never from probe transcripts.
- OQ-011 changes to *ruled (Q-38 B1)*.

**2. Prior interface shapes are not cloned (CF-030).**

| Prior shape | Clone behaviour | Basis |
|---|---|---|
| `/v1/entities` (an entity endpoint) | Entities are payloads on Search results and entity pages. There is no entity endpoint. Agent Monitors is the KE-backed public surface at C2 (ADR-047) | `11_B1` D13; Q-38 B5 |
| `/v1/research-jobs` | Replaced by the Agent API (`/agent/runs`). `/research` is removed (`11_B1` §4.12) | `11_B1` §4.5, D14 |
| Search cursors | Search has no pagination. Lists elsewhere use CT-046 cursors | `11_B1` D11 |

- **Removed surfaces.** A surface that Exa's as-of documentation lists as removed answers `410 ENDPOINT_REMOVED` (CT-055). A shape that was never in the as-of contract answers `404`.
- **Where prior shapes appear.** Only in dated, evidence-labelled reference-product notes, the "How Exa appears to do it" material (Q-14), and in Appendix F.

**3. Error envelopes are set per route by the OpenAPI (CF-042).**
- **Server.** `compat` emits each route's documented envelope (`11_B1` F1):
  - the core `ErrorResponse` on `/search`, `/contents`, `/answer`, `/findSimilar`, `/monitors*` and `/batches*`;
  - `AgentErrorResponse` on `/agent/runs*`, except 402 (`AgentApiKeyBudgetExceededResponse`) and 403 (core);
  - the team-management body on the admin host;
  - the core envelope on the Websets `/v0/*` routes, which document none (`11_B1` §4.6).
- **Clients.** Our SDKs parse all four shapes into one typed error (`11_B1` §4.12).
- **No probe is needed.** 09_A8 F4's attribution of the structured shape to monitors describes what the SDK tolerates, not what the server promises. Under point 1 the documentation decides, so no probe can change the build. A delta-round observation that contradicts the OpenAPI is logged (Q-20). The serialiser changes only if the OpenAPI changes.

**4. SDK retry and validation (OQ-039, OQ-042: closed against Q-38 G1 A4 and B3).**
- **Retry.** The reference SDK implements `11_B1` D8's retry classes:
  - 429 after `Retry-After`;
  - 503 with backoff;
  - 500 and 504 for reads, or for job creates that carry an `Idempotency-Key`;
  - at most 3 attempts, with full-jitter exponential backoff (base 0.5 s, cap 8 s).

  This is a documented divergence from Exa's SDKs, which do not retry (09_A8 F2). Every job create sends an automatic `Idempotency-Key`, so a retried create is safe (INV-19).
- **Validation.**
  - Our SDKs parse leniently, as Exa's do: unknown fields are kept, and unknown enum values decode as `unknown(value)` (09_A8 F14; `11_B1` §4.12).
  - `compat` stays the **wire default**, because strict third-party validators exist and `compat` is the only profile that validates against Exa's pinned schema (`11_B1` D3; INV-18).
  - Our SDKs and MCP adapter send `<P>-Profile: extended`.

**5. MCP tiers and revisions (OQ-312, CF-034, CF-155, Y10 X-12).**
- **Tiers** (`11_B1` §4.11; `51_J2` §5.4):
  - API-key header at C1;
  - OAuth 2.1 with PKCE at C2, with audience binding and no token passthrough (INV-149);
  - enterprise-managed authorisation at C3;
  - **keyless is NG** (SC-040, ratified by Q-38 B3; `51_J2` D10).
- **The free-tier numbers (CF-034).** Exa's two sets of numbers are not clone parameters. They stay a dated reference-product observation (an E1 code default vs an E2 changelog value, probably an environment override). CF-034 closes as *not cloned*.
- **Revision support (OQ-312).**
  - The adapter speaks the current revision (2026-07-28). It serves clients on initialise-era revisions through the protocol's backward-compatibility fallback (`51_J2` F6).
  - A revision stays supported while it carries ≥ 1% of adapter calls over a trailing 30 days. K2 keys that metric by the `MCP-Protocol-Version` header.
  - Support never drops below the current revision plus the one immediately before it.
  - Retirement follows `11_B1` D14's notice of at least 90 days.
- **The session header (CF-155: ratified).** `x-<P>-mcp-session-id` is optional client metadata. It is never used for authorisation, and attribution comes from each request's `_meta` (`51_J2` §5.4).
- **HLD v2 wording (Y10 X-12).** `Y2` §5's "an interrupted call is not a cancellation" becomes: "an MCP request and an Agent run are separate lifetimes. Closing a request's stream cancels only that request's wait. The run is durable, and only an explicit cancel (`action: "cancel"`) cancels it" (`51_J2` D4).

**6. Scope closures by §Q.**
- **OQ-014** is ruled by Q-33: tenant-scoped private corpora are a C3 extension at full design depth. Contracts stay tenant-aware, with silo segments in a shared engine (`51_J2` D3).
- **OQ-011** is ruled by Q-38 B1, and **OQ-039 and OQ-042** by Q-38 A4 (with B3 for SC-021).
- **CF-034** is closed by SC-040 (Q-38 B3).

**7. Ratified (not counted).**
- **CF-153.** `compat` sends the boolean form `Deprecation: true` (a design choice). `extended` sends the RFC 9745 form, plus `Sunset` once a removal date exists (`50_J1` D10; REQ-J1-28).
- **CF-154.** A missing key is `401 INVALID_API_KEY`, a documented compatible delta from Exa's keyless `402 X402_PAYMENT_REQUIRED`, because keyless payment is NG (`50_J1` D9; REQ-J1-27).
- **CF-155** (point 5).

## Consequences

**Good.**
- Nine register rows close with a citation instead of new design work, and none of them reopens a G1 ruling.
- The fidelity rule is one sentence that every surface applies the same way, and its tests come from one source (`51_J2` D2).
- The MCP revision policy is data-driven, so it needs no operator decision per revision.

**Costs and risks.**
- Clients written against Exa's prior interfaces get 404 or 410. That is the documented cost of targeting the current contract.
- An SDK that retries charges each retried synchronous attempt, as `11_B1` D8 states. Idempotent replay of synchronous POSTs stays a C2 option (SC-029).
- If Exa's server really emits a different envelope on `/monitors` than its OpenAPI documents, `compat` follows the documentation. A strict client tuned to the observed shape would then see a difference, and that is logged in the delta round.

## Alternatives considered

- **Clone observed behaviour** (`11_B1` D1 option (b)). It rests on single live calls that a result cache confounds, and it inherits observed, undocumented quirks as obligations.
- **Clone the prior interfaces as aliases.** This multiplies surfaces and tests for clients that Exa itself has moved off (meta-plan §3.1.1).
- **Run a Q-12 probe for `/monitors` envelopes now.** Under point 1 the result cannot change the build, so the spend is not worth it.
- **Mirror Exa's no-retry SDKs.** Then every client must re-implement the retry classes, and job creates lose their automatic idempotency key, the duplicate-run hazard 09_A8 F15 documents.
- **Make `extended` the wire default.** It breaks strict validators written against Exa's schema (`11_B1` F13).
- **Support every MCP revision indefinitely.** The fallback cost grows without bound.
- **Support only the current revision.** Clients still on initialise-era revisions would break the day a new revision ships.
- **A keyless free tier.** It is an abuse surface outside INV-6 (`51_J2` D10).

## Revisit trigger

- A delta round (Q-20) finds that Exa changed its documented envelopes, retry guidance or MCP tiers, or that it documented a previously observed-only behaviour.
- MCP publishes a revision that breaks the stateless-adapter shape of `51_J2` D4.
- A K1 probe, run under a Q-12 grant, shows that clients fail on the documented `/monitors` envelope while Exa's server emits another one.
- The operator revisits Q-33 or SC-040.

- **Amended by:** ADR-077 (X9, OpenAI-compatible facades): item 3's route list gains `/chat/completions` and `/responses*`, which emit the OpenAI error envelope `{error: {message, type, param, code}}`.

- **Amended by:** ADR-080 (item 2; Q-46(b)): item 1's precedence rule, as amended by ADR-076 item 7, is general: a recorded `compat` divergence stays only while an ADR states a safety or correctness reason for it, and otherwise `compat` takes the reference's documented or observed behaviour.

- **Amended by:** ADR-081 (item 2; Q-51): CF-153 no longer cites a live-API observation; ADR-080's "documented or observed behaviour" reads as documented behaviour, or behaviour recorded by a check made with the reference provider's written permission; the K1 probe in the revisit trigger needs that permission too.
