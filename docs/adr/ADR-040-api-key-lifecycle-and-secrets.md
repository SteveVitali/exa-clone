# ADR-040: API-key lifecycle and secrets (applies Q-39(b))

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-J1-04, REQ-J1-05, REQ-J1-06, REQ-J1-07 (amended here), REQ-J2-03 (amended here), REQ-J2-04 (amended here), REQ-J2-17 (amended here), REQ-X1c-03, REQ-X1-11 (the Q-39(b) rows); INV-6, INV-146, INV-147, INV-149, INV-10
- **Spec:** Part XI (platform shell: keys, admission, spend); Part XII (cross-cutting: security and secret custody); Part III (contracts map: CT-052, CT-293)

## Context

**The ruling.** Q-39(b) adopted `54_K3` D9 for leaked keys. A data-plane key enters `exposed`. Its spend is clamped at once to min(plan floor, $5/day), and it is revoked at 1 h. A service key, or a spend spike, revokes immediately. CT-052 states the machine `active → exposed → revoked → deleted`. The ruling closes CF-158 and OQ-310. X2 applies it and records its enforcement point on every path the walks exercised (REQ-X1-11).

**What the walks found.** 58_X1 walk c found one case that no note covers (X1-G-21 = OQ-403; X1c-G-2). "Spend clamped at once" acts on new requests only. J2's per-step revalidation of running jobs specifies only the `revoked` outcome (`51_J2` D1, FD-2). A job whose envelope was leased before the key became `exposed` keeps spending up to that envelope. A finder could start `maxConcurrent` Websets searches, and each would lease up to its ceiling (58_X1 F7, Verdict 7).

**The parallel-written notes.** `50_J1` and `51_J2` were written in parallel and disagree on four parameters of the same key contract (Y10 §9.3):
- **Revocation bound (CF-156, Y10 X-2).**
  - J1: ≤ 10 s p99, using a separately replicated deny list of lookup hashes that gateways poll every ≤ 2 s (`50_J1` D2; REQ-J1-05).
  - J2: ≤ 60 s p99, using a monotone directory epoch with push, plus pull at 30 s (`51_J2` D1, §6.1; REQ-J2-04).
- **Key format and entropy (CF-157, Y10 X-7).**
  - J1: `<P>_<env>_<publicIdShort>_<secret>`, with ≥ 128 random bits and no checksum.
  - J2: `<p>_<r>_<base62(≥ 160 bits)>_<base62(crc32)>` (DI-405).
- **Leaked-key handling (CF-158, Y10 X-3).** J1 revoked at once (FM-10). J2 quarantined for 1 h, then revoked (D9). Q-39(b) has ruled this.
- **Secret storage and secrets in URLs (Y10 X-4, CF-152, OQ-302).**
  - J1 keeps a recoverable sealed secret, because Exa's `compat` read-back fields return it (`50_J1` D2; REQ-J1-07).
  - J2 stores only an HMAC, says the secret is "shown once", and makes a secret in a URL a 400 (`51_J2` §4, D8; REQ-J2-03).

Y10 warns that these ship as contradictory REQs unless X2 reconciles them first. The pairs are REQ-J1-05 vs REQ-J2-04, and REQ-J1-07 vs REQ-J2-03.

**Evidence.**
- **Exa's key contract (`50_J1` F3, E2).**
  - A key has a stable `publicId` and at most one previous secret.
  - Re-rotating during the grace period returns `409 previous_secret_active`.
  - Usage is reported per price, over at most 180 days.
  - Two fields return the key's secret "for backward compatibility": `id` on Get API key and `api_key_id` on usage.
  - The admin path parameter `id` also accepts the secret (CL-638).
- **Exa's own secrets (`51_J2` F3, E2).** Its admin spec types them as UUIDs.
- **Secret-scanning practice (`51_J2` F9, E4).** Scanner partners recommend a unique prefix, high-entropy random strings and a 32-bit checksum.
- **Custody (`54_K3` D9).** K3 keeps one custody register. Roots are regional and HSM-backed. Its leaked-key reconciliation is the one Q-39(b) adopted.

**Items disposed here:** Q-39b, X1-G-21 (OQ-403), Y10-X3, CF-156, Y10-X2, CF-157, Y10-X7, CF-152, OQ-302, Y10-X4. **Ratified, not counted:** CF-158 and OQ-310 (ruled by Q-39(b)).

Evidence class: E5 (our analysis), over E2 (`50_J1` F3; `51_J2` F3) and E4 (`51_J2` F9).

## Decision

**1. One state machine on CT-052 (applies Q-39(b)).** The machine runs per *credential*, meaning one secret generation under a stable `publicId`. The key's displayed state is the state of its current secret. A flag marks a key whose previous secret is `exposed`.

| From → to | Trigger | Effect |
|---|---|---|
| `active → exposed` | a verified leak report on a **data-plane** key. The report is a signed scanner intake whose token hits the directory (REQ-J2-17), or a K3 or owner declaration | Spend is clamped at once (point 2). The owner is notified. `revoke_deadline = t_exposed + 1 h` is written into the credential record |
| `active → revoked`, `exposed → revoked` | Any of: owner revoke; revoke-previous; the end of a rotation grace period; `TEAM_BLOCKED`; the revoke deadline; a spend spike while `exposed`; a leak of a **service** key (straight from `active`, with no `exposed` state) | The gateway refuses the credential. Running jobs created with it stop at their next step (point 2) |
| `revoked → deleted` | owner delete or retention | The record is removed. The audit trail and the lookup hash's tombstone stay for the deny-channel horizon |

- **Revocation cause.** Every `revoked` records its cause: `rotated | owner | exposed | spike | service_key | team_blocked | deleted`.
- **Running jobs and rotation.** A job created with a credential retired only by `rotated` (a normal grace expiry) keeps running. Every other cause stops it at its next step. A routine rotation therefore never kills a 3-hour Agent run, and a leak always stops it.
- **Spend spike.** K3 owns this rule (`exposed_spike_rule`). The working default revokes at once in either case:
  - the exposed credential consumes ≥ 50% of its clamp allowance within 10 minutes of exposure; or
  - the match came from a public package registry (`51_J2` §6.6).
- **Rotating out of exposure.** The owner rotates the key. The new secret starts `active`. The exposed secret becomes the previous secret with `prevExpiresAt = min(requested grace, revoke_deadline)`. A longer requested grace is clamped, and the response shows the clamped expiry. The `publicId`, name, limits, budget and usage history stay (exact, `50_J1` F3).
- **Where the state is visible.** `compat` admin responses stay schema-exact. `state` (including `exposed`) appears in `extended` admin responses and on the dashboard (`51_J2` §5.5).

**2. The clamp at every enforcement point (REQ-X1-11, Q-39(b) rows).**

- **The allowance.** `clamp_allowance = min(plan_floor_usd, $5)` of billable spend, counted from `t_exposed`.
  - Revocation follows by `t_exposed + 1 h`, so the allowance is a total for the exposure window.
  - `plan_floor_usd` is a per-plan price-book parameter (CT-372). Its placeholder value goes to ADR-055.
- **One counter.** The allowance is a single ledger counter per credential. Synchronous spend leases and job envelope chunks both draw on it.

| Path (walk) | Enforcement point | Mechanism | Bound |
|---|---|---|---|
| Synchronous Search, Contents, Answer, Find Similar (walks a, b) | J1 S8 spend gate | The lease broker carves the credential's spend leases from the clamp allowance. When it is exhausted, the request gets `402 API_KEY_BUDGET_EXCEEDED` (exact tag), with `detail.reason: key_exposed` in `extended` | Visible ≤ 10 s p99 via the deny channel (point 3). Overshoot ≤ outstanding leases (INV-146) |
| Job create: Agent, Websets, Monitors, Batch (walk c) | I4 create transaction | The envelope's first chunk is leased from the clamp allowance (ADR-043, rolling chunks) | as above |
| **Running job created by the credential** (walk c; X1-G-21) | per-step revalidation (`51_J2` D1). The job stores `credential_ref = (publicId, generation)` (CT-047, CT-290) | Revalidation reads the credential's state, not just whether it is revoked. See the sub-list below the table | Spend after exposure ≤ the allowance, plus the reservations in flight when the job saw the state. Those are bounded by the per-kind in-flight caps (ADR-045) × the per-step reservation. Detection: within one step or one ≤ 60 s chunk renewal, whichever comes first |
| MCP adapter (C1 key header; C2 OAuth) | the adapter's directory check, and the internal principal | The derived TenantContext inherits the credential's state. Principal lifetime is ≤ 5 min (`51_J2` D5) | ≤ 5 min, plus the deny-channel bound |
| Admin host (service keys) | admin authentication | A service-key leak revokes at once | ≤ 10 s p99 |
| Walks d and e | — | No customer key acts on these paths (corrections and takedowns, embedding migration) | n/a |

What revalidation does on a running job:
- **On `exposed`:**
  - truncate the job's unconsumed envelope chunk to the remaining allowance;
  - draw every later chunk from the same allowance, which the key's synchronous spend shares;
  - a step whose reservation exceeds the remaining chunk does not dispatch (REQ-I4-07). The job enters its finish phase and stops with cause `key_exposed_clamp`. The wire mapping is ADR-043's table.
- **On `revoked`** (any cause except `rotated`): the job stops with `credential_revoked`, and billing is log-ordered (INV-138).

**3. Revocation bounds: two channels of CT-293 (CF-156, Y10 X-2).**
- **The deny channel (fast path).** It carries every refusal-class change: revoke, revoke-previous, delete, `TEAM_BLOCKED`, and the `exposed` transition with its allowance and `revoke_deadline`.
  - Entries are keyed by lookup hash.
  - It is replicated separately, and every gateway polls it every ≤ 2 s and checks it after the index lookup (`50_J1` D2).
  - Bound: refused, or clamped, in every region ≤ 10 s p99. **REQ-J1-05 stands.**
- **The epoch channel.** It carries everything else: create, rotation, metadata, `rateLimit`, `budgetCents`, plan and quotas.
  - It uses a monotone epoch with push, plus pull at 30 s. Bound: ≤ 60 s p99.
  - It is also the backstop for the deny channel.
  - **REQ-J2-04 is amended** to these changes. Its revocation clause moves to REQ-J1-05's 10 s bound.
- **Partition rule (J1 does not state one).** Deny-channel entries are **add-only in any region**:
  - the abuse service and each region's exposure-deadline timer may add an entry;
  - only the home control plane may remove one;
  - adds merge by union on heal.

  This is the same add/lift asymmetry as K3's removal adds (`54_K3` D1), and it rides CT-155's region-originated add stream. The `revoke_deadline` is data on the entry, so every gateway refuses the credential at `t_exposed + 1 h` from its local copy, even while home is unreachable.
- **Staleness.** A gateway whose deny channel is more than 10 s old raises an alarm. At more than 60 s it keeps serving existing keys (`51_J2` NFR-6) and refuses admin writes (`51_J2` §6.1). Revocations written at home during a partition apply on heal, and their lag is reported (`51_J2` FD-1).
- **Mechanism and ownership.** Both channels are instances of CT-155 (broadcast table). J2's directory feed produces them, and J1's gateway enforces them.

**4. One key format (CF-157, Y10 X-7).**
- **Data-plane keys:** `<p>_<r>_<base62(secret)>_<base62(crc32)>`. **Service keys:** `<p>_svc_<r>_<base62(secret)>_<base62(crc32)>`.
- **The fields:**
  - `secret` is ≥ 160 random bits from a cryptographically secure generator.
  - `<r>` is a region *hint*, used for routing and error text only. The directory record is the authority (`51_J2` D7).
  - `crc32` covers everything before it.
- **What the checksum is for.** It lets the edge refuse typos and random guesses without a lookup, and it gives scanner partners precision (`51_J2` F9). It is **not** a security control, because anyone can compute it. Authentication is the HMAC lookup.
- **What is dropped.**
  - J1's `<env>` is dropped: the product contract has no test environment.
  - J1's `publicIdShort` is dropped: a leak report must hit the directory anyway (`51_J2` D9), so a public-id fragment adds nothing and lengthens the token.
  - Exa-format keys are not imported (`50_J1` D2).
- **One HMAC key.** It is named `k_lookup_v`, which is J1's `k_lookup` and J2's `pepper_v` under one name. It lives in the regional KMS, is versioned, and rotates yearly by dual indexing (`54_K3` D9 custody register).
- **Checksum failures.** A checksum failure is `401 INVALID_API_KEY`, the same tag as an unknown key, so the tag gives an attacker no oracle.

**5. Secret storage, read-back and secrets in URLs (CF-152, OQ-302, Y10 X-4).** This decides both halves together.
- **Hot path.** The directory and every gateway hold only `lookupHash = HMAC(k_lookup_v, secret)`. The serving fleet never holds a plaintext secret or the permission to unseal one. **REQ-J1-04 stands.**
- **Read-back in `compat`.** This is a working default, which G2 ratifies (OQ-302). It adopts `54_K3` D9's recommendation:
  - `compat` keeps Exa's read-back fields, `id` on Get API key and `api_key_id` on usage.
  - They are served from a **sealed** secret, envelope-encrypted under the team key.
  - Only the admin host can unseal it, authenticated by a service key, with an audit record per unseal and the `team-admin` rate class (`50_J1` D2).
  - A per-team **opt-out** deletes the sealed copy. Both fields then carry the `publicId`, a documented compatible delta.
  - `extended` omits both fields.
- **"Shown once."** REQ-J2-03's phrase stays the dashboard's behaviour: the secret is displayed once, at create and at rotate, and the dashboard never reads it back. Read-back exists only on the `compat` admin API.
- **Secrets in URLs.**
  - On the data plane and on every `extended` request, a credential-shaped token in a path or query gets `400 SECRET_IN_URL` (the tag is registered by ADR-041). S0 redacts the path before any log or trace.
  - The `compat` admin host keeps accepting the documented secret-valued `id` path parameter (CL-638). It is resolved through the lookup hash, so it needs no sealed copy. It is redacted at S0 and audited.
- **REQ amendments.**
  - **REQ-J2-03** reads: "secrets use the point 4 format. They are stored for authentication only as an HMAC, with a sealed copy for `compat` read-back unless the team opted out. They are never accepted in a URL, except the `compat` admin `id` parameter."
  - **REQ-J1-07** gains the opt-out.
  - **REQ-J2-17** gains point 1's spike and service-key rules.

## Consequences

**Good.**
- One state machine and one pair of bounds for the key contract. REQ-J1-05 and REQ-J2-04 no longer contradict each other, and neither do REQ-J1-07 and REQ-J2-03.
- A leaked data-plane key can spend at most min(plan floor, $5), plus its in-flight reservations, and it lives at most 1 h. That now holds for jobs already running when the leak is found, which closes X1-G-21. INV-6 and INV-146 hold on the leak path.
- An owner who leaked a key that still runs in production keeps serving, at a low cap, for up to an hour, which gives them time to rotate without an outage. This is K3's reason for option (c).
- Add-only regional denies and the deadline-as-data rule keep revocation working through a home-region outage. J1 left this unstated.
- One format serves both the edge filter and scanner precision, and one HMAC key name serves the custody register.

**Costs and risks.**
- The deny channel is a second replicated feed per region. It is small: hashes only, and only the entries inside the channel's horizon.
- An exposed key that serves more than about $5 of production traffic in the hour gets a 402 before revocation. That is the trade Q-39(b) chose.
- The sealed `compat` secret remains a custody liability (RK-191). Admin-host-only unsealing, audit, the rate class and the opt-out bound it.
- Per-credential state means jobs record `credential_ref` at creation. That is one more field on CT-047, and CT-290 carries the generation.

**Hand-offs.**
- ADR-041 registers `SECRET_IN_URL` and the `detail.reason: key_exposed` value.
- ADR-043 maps the stop causes `key_exposed_clamp` and `credential_revoked` onto the wire.
- ADR-055 sets `plan_floor_usd`.
- ADR-066 defines `exposed` and "credential generation" in the glossary.
- K3 owns the spike rule and the custody register.

## Alternatives considered

- **Leak handling.** Immediate revocation (J1 FM-10) and a 1 h quarantine with spend left open (J2 D9) were both rejected by `54_K3` D9, and Q-39(b) ruled. The first takes down owners still running the leaked key in production. The second leaves an hour of uncapped spend open to the finder.
- **Clamp new requests only** (the status quo). This leaves X1-G-21 open: a finder starts long jobs before the mark, and they keep spending to their envelopes.
- **Stop every running job at exposure.** This kills the owner's legitimate jobs, which the ruling's one-hour grace is meant to spare.
- **One channel at 60 s** (J2). This misses REQ-J1-05 and leaves an exposed key unclamped for up to a minute.
- **One channel at 10 s for everything.** Every change would then propagate on a 2 s poll at 10⁶ keys, which buys nothing for non-refusal changes.
- **J1's format** (no checksum, 128 bits). It has no cheap edge filter and gives scanners less precision.
- **UUIDs** (Exa's current format). Scanners cannot attribute them (`51_J2` F3, F9).
- **Hash-only storage** (J2). It breaks two documented `compat` behaviours, including Exa's own recovery recipe of reading the secret back from `id` (`50_J1` F3).
- **Plaintext readable by the fleet.** Any serving compromise would leak every key.
- **Refusing secrets in URLs everywhere** (REQ-J2-03 as written). It breaks the documented `compat` admin path parameter (CL-638).

## Revisit trigger

- G2 rules OQ-302 the other way, for example a deliberate `compat` deviation that returns the `publicId` for every team. Only point 5 changes, as a serialiser change.
- A delta round (Q-20) finds that Exa changed its key contract: read-back fields removed, a new key format, or a new leak policy.
- Drill FD-6, or REQ-X1c-03's acceptance, measures spend after the `exposed` mark above the clamp plus in-flight reservations.
- The deny channel's p99 exceeds 10 s in any region for 7 consecutive days.
- A scanner partner reports more than 1% false-positive matches on the checksum format.
