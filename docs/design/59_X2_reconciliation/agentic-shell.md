# 59_X2 — Reconciliation cluster `agentic-shell`: Agentic runtime ↔ API shell (jobs, Websets, Answer and Agent, keys, metering and tenancy)

**Stream:** X (cross-stream convergence, wave W4)
**Ledger rows covered:** X2, cluster 7 of 9 (`agentic-shell`; `docs/research/_meta/X2_plan.md` §3.7)
**Researched:** 2026-11-30
**Author:** X2 cluster worker `agentic-shell` (Opus 5.5, fresh context)
**Depends on notes:**
- product contracts and the frame: `11_B1` (F1, F14, D1, D3, D6, D8, D11–D14, §4.4–§4.6, §4.11–§4.15), `14_B3` (D5, D12), `Y2` §5 and §10 (the G1 decision list);
- the agentic notes: `45_I4` (§1, DD3, D4–D13, OQ 1–8, REQ-I4-*), `46_I1` (§1.2–§1.3, D4, D7–D9, OQ 1–9), `47_I2` (§1.2–§1.3, §5.6, D8, D10, OQ 1–11), `48_I3` (§5.2, D1, D8, D9, D14, D15, OQ-I3-1…9, REQ-I3-*);
- the shell notes: `50_J1` (F3, §5, §6.1, D1–D11, REQ-J1-*), `51_J2` (§2–§6, D1–D10, F3, F4, F6, F9, REQ-J2-*);
- cross-cutting notes: `53_K2` (D7, D8, D10, OQ 3), `54_K3` (D1, D6, D9), `55_K4` (DD5, F2), `41_H2` (D7, D10, D11);
- walkthroughs: `58_X1` (Verdict, §3.2–§3.5, §4, REQ-X1-*), `58_X1_walkthroughs/X1c_websets-cancellation.md` (in full: §0–§9, REQ-X1c-*);
- syntheses: `Y9` §4.6, §5.3, §6.8–§6.9, §9; `Y10` §5.3, §6, §9;
- the registers (conflicts, open questions, contracts, invariants, design inputs, scope) and ledger §Q;
- ADRs published in parallel by other clusters, read for consistency: ADR-003, ADR-027, ADR-051, ADR-054, ADR-055, ADR-066.

**Confidence overall:** high for the shell and runtime decisions. Each reconciles two parallel-written notes whose mechanisms already agree, and only their parameters differ. Medium for the four wire-fidelity defaults that wait on a Q-12 probe (X1-G-23, X1-G-55, OQ-263, OQ-264).
**Rulings applied:** Q-39(b) (as ADR-040), Q-38 (the HLD v1 frame; G1 A4, B1, B3, B5), Q-33, Q-41(c) (ADR-054 is the single worksheet writer), Q-41(f) (working defaults stand), Q-12 (no key granted to this row), Q-20 (as-of date), Q-25 and Q-26 (G2 is non-blocking), Q-7 (language-neutral: only roles and algorithms are named), Q-37 (no local absolute paths).
**Evidence class:** E5 (our analysis over the notes, registers and syntheses named above; no new external facts). **Retrieved:** 2026-11-30T06:45:12Z (register and note snapshot).

---

## Verdict

1. **All 76 items are disposed of:**
   - **(a) 53** are resolved by this cluster's eight ADRs (ADR-040…ADR-047);
   - **(b) 10** are closed against rulings already made: Q-39(b); Q-38 G1 B1, A4, B3 and B5; Q-33;
   - **(c) 0** are deferred, because every item can change the build;
   - **(d) 13** need the operator at G2. They are nine questions in total: eight operator questions, plus one Q-12 probe grant that covers four items. Each has its recommended default recorded in an ADR (§10).
2. **Q-39(b) now reaches running jobs** (ADR-040).
   - `exposed` clamps spend to min(plan floor, $5), counted from the exposure instant.
   - Every running job created with the exposed credential sees the state within one step or one ≤ 60 s envelope chunk. Its unconsumed chunk is truncated to the remaining allowance.
   - The 1 h revoke deadline is data on the deny-channel entry, so every region enforces it, even while home is unreachable.
   - The enforcement-point table required by REQ-X1-11 is ADR-040 point 2.
3. **The four J1/J2 parameter conflicts are reconciled before any REQ ships** (ADR-040):
   - **revocation bound:** 10 s through a deny channel for refusal-class changes, and 60 s through the epoch channel for everything else;
   - **one key format:** prefix, region hint, ≥ 160 bits and a crc32, plus a `svc` marker for service keys;
   - **leaked keys:** Q-39(b);
   - **storage:** an HMAC hot path, plus a sealed `compat` read-back with a per-team opt-out (G2 confirms OQ-302).

   REQ-J1-05 and REQ-J2-04, and REQ-J1-07 and REQ-J2-03, no longer contradict each other.
4. **Websets money and cancellation are one ledger story and one state machine** (ADR-043, ADR-044):
   - **envelope** = min(ceiling, key budget remaining, team available), leased in rolling ≤ 60 s chunks;
   - **one billed unit:** a planner discovery sub-query, which replays Exa's two documented examples at ≈ 3 and ≈ 71 searches;
   - **one stop-cause table** that never widens a compat enum;
   - **cancels** are admitted in `jobs-control`;
   - a **`HOME_OUTAGE`** lease mode is bounded by `T_promote`;
   - the **fence** is `state ∈ {queued, running}` at the expected `state_version`;
   - the job goes **terminal** at p99 ≤ 6 s;
   - **orphan verdicts** are promoted, not re-paid;
   - **cancel keeps cells** and delete removes them;
   - **`override` switches membership epochs** atomically at the end of re-evaluation;
   - a **DR restore fails closed**.
5. **One context object, one boundary and one usage store** (ADR-041).
   - CT-290 ⊂ CT-287. J2's edge stages run *after* S0, so every refusal carries `x-request-id`.
   - Four registry tags are added or extended.
   - Per-key usage of pinned teams stays in-region.
   - A request is shed once.
6. **One collection engine, owned by I3, with one verdict basis and one meaning of `confidence`** (ADR-046). INV-127 holds at every Agent effort. A full grounding check costs about 2% of `minimal`'s COGS cap.
7. **The invariants hold.** All 24 hold end to end:
   - 12 as "yes";
   - 12 as "yes with ADR". Ten of those rest on this cluster's ADRs; INV-128 rests on ADR-027 and INV-136 on ADR-051.

   None fails. Every walk-c caveat in 58_X1 §4 is closed (INV-6, INV-12 via INV-138, INV-16 via ADR-045, INV-18, INV-133, INV-135, INV-137).
8. **Operator exposure is one batch** (§10): eight product and privacy defaults, plus one probe grant that is expected to cost well under $1 of the Q-12 cap. No item contradicts a ruled HD or §Q, so no Q-25 interrupt arises.

---

## 1. Disposition table (76 items)

Legend:
- **(a)** resolved by an `agentic-shell` ADR;
- **(b)** already resolved by a note decision or a §Q ruling (cited);
- **(c)** deferred to a named spec Part;
- **(d)** needs the operator at G2, with the recommended default recorded.

"Alias" gives the register twin that is updated together with the item (X2 plan §3.7).

| # | Item | Alias | Decision | Disp. | ADR / citation |
|---|---|---|---|---|---|
| 1 | Q-39b | CF-158, OQ-310 | Applied: `exposed` clamps at once, revokes at 1 h; service keys and spikes revoke immediately; one CT-052 machine | (b) | Q-39(b); applied in ADR-040 §1–§3 |
| 2 | X1-G-21 | OQ-403 | Per-step revalidation reads credential state; on `exposed` the unconsumed chunk is truncated to the clamp allowance and later chunks draw from it; on `revoked` the job stops log-ordered | (a) | ADR-040 §2; ADR-043 §1 |
| 3 | Y10-X3 | CF-158 | Leaked-key handling as ruled; J1's state set gains `exposed` | (b) | Q-39(b); ADR-040 §1 |
| 4 | CF-156 | Y10-X2 | Deny channel ≤ 10 s p99 for refusal-class changes (REQ-J1-05 stands); epoch channel ≤ 60 s for the rest (REQ-J2-04 amended); add-only regional denies under partition | (a) | ADR-040 §3 |
| 5 | Y10-X2 | CF-156 | As CF-156 | (a) | ADR-040 §3 |
| 6 | CF-157 | Y10-X7 | `<p>_<r>_<base62(≥160 bits)>_<base62(crc32)>`; `<p>_svc_…` for service keys; `env` and `publicIdShort` dropped; one HMAC key `k_lookup_v` | (a) | ADR-040 §4 |
| 7 | Y10-X7 | CF-157 | As CF-157 | (a) | ADR-040 §4 |
| 8 | CF-152 | OQ-302 | **G2.** Default: keep `compat` read-back from a sealed secret, admin host only, audited, rate-limited, per-team opt-out; `extended` omits (54_K3 D9) | (d) | ADR-040 §5 |
| 9 | OQ-302 | CF-152 | As CF-152 | (d) | ADR-040 §5 |
| 10 | Y10-X4 | CF-152 (linked) | Both halves decided together. Storage: HMAC hot path plus sealed copy unless opted out, with the dashboard showing the secret once. URLs: 400 `SECRET_IN_URL` on the data plane and in `extended`; the `compat` admin host keeps the documented secret-valued `id` (CL-638), redacted at S0. REQ-J2-03 and REQ-J1-07 amended | (a) | ADR-040 §5 (read-back half follows the OQ-302 default) |
| 11 | OQ-306 | — | Confirmed as J2 assumed. J1: runtime, verification, admission, spend, metering, registry runtime. J2: tenant model, CT-290 schema, directory feed, key lifecycle, OpenAPI, SDK, MCP, admin. K3: custody | (a) | ADR-041 §1 |
| 12 | Y10-X5 | OQ-306 | One object: CT-290 ⊂ CT-287. CT-290 is bound at S4, and CT-287 adds the admission fields at S9. Both are signed across hops and accepted only from the gateway or the job runtime | (a) | ADR-041 §2 |
| 13 | Y10-X8 | — | S0 first; geo-block at S0a; checksum at S3a. CT-041 gains `REGION_BLOCKED`, `FEATURE_NOT_IN_REGION`, `SECRET_IN_URL` and `detail.reason: key_exposed`. Stop reasons go to the stop-cause table | (a) | ADR-041 §3–§4 |
| 14 | Y10-X9 | — | One store (J1 `UsageAggregate`), with CT-295 as its read model. For pinned teams, raw events and per-key aggregates stay in-region; only per-team totals cross. REQ-J2-16 amended | (a) | ADR-041 §5 |
| 15 | Y10-X6 | — | `api_keys_total` = 10⁶; `gateway_nodes_region` and `gateway_procs_per_node` rows (DI deltas to ADR-054) | (a) | ADR-041 §6 |
| 16 | Y10-X10 | — | SC-041 text clarified: the dashboard covers keys, usage, credits and team settings, each a client of an existing B1 §4.13 admin operation. Not a scope change | (a) | ADR-041 §9 |
| 17 | Y10-X11 | — | Every seam owned: CT-226 shed (shed once, S2 uses H2's signal); CT-271 lease (J1 broker, new row requested); CT-108 quota rides CT-293; CT-155/153 instances named; CT-252/277/285; RK-048; RK-102; OQ-086/100 | (a) | ADR-041 §7–§8 |
| 18 | OQ-011 | — | The documented contract is the clone target; observed behaviour enters only as `extended` | (b) | Q-38 (G1 B1); `11_B1` D1; recorded in ADR-042 §1 |
| 19 | CF-030 | — | Prior shapes not cloned: entities as payloads, the Agent API, no Search pagination; 410 only for documented removals, otherwise 404; prior shapes in the reference-product notes only | (a) | ADR-042 §2 |
| 20 | CF-042 | — | `compat` envelope per route from the OpenAPI (core on `/monitors*`; core on `/v0/*`); the SDK parses all four; no probe needed, because D1 decides | (a) | ADR-042 §3 |
| 21 | OQ-039 | — | Reference SDK retries per `11_B1` D8: ≤ 3 attempts, full jitter, keyed creates only. A documented divergence from Exa | (b) | Q-38 (G1 A4, B3 SC-021); recorded in ADR-042 §4 |
| 22 | OQ-042 | — | SDKs lenient like Exa's (09_A8 F14); `compat` stays the wire default for strict validators | (b) | Q-38 (G1 A4: `11_B1` D3); recorded in ADR-042 §4 |
| 23 | CF-034 | — | Keyless MCP tier is NG, so Exa's 2 vs 3 QPS free-tier numbers are a dated reference-product observation, not a parameter | (b) | SC-040 (Q-38 G1 B3); `51_J2` D10; recorded in ADR-042 §5 |
| 24 | OQ-312 | — | Support the current MCP revision; keep initialise-era revisions while they carry ≥ 1% of calls over 30 days, never fewer than the one before current; ≥ 90-day notice (B1 D14) | (a) | ADR-042 §5 |
| 25 | Y10-X12 | — | HLD v2 wording: separate request and run lifetimes; a stream close cancels only the wait | (a) | ADR-042 §5 |
| 26 | OQ-014 | — | Private corpora are a C3 extension; contracts tenant-aware; silo segments | (b) | Q-33; recorded in ADR-042 §6 |
| 27 | X1-G-20 | OQ-402 | Envelope = min(ceiling, key budget remaining, team available), in rolling chunks of ≤ 60 s of spend (floor $0.05). Ceiling stop → `completed` plus `extended` `ceiling_reached`. Ceiling value → ADR-055 | (a) | ADR-043 §1, §3 |
| 28 | X1-G-24 | CF-217 | Billed `websets.search` = one planner discovery sub-query; evidence executions are COGS; K4 replay ≈ 3 and ≈ 71 searches | (a) | ADR-043 §2 |
| 29 | CF-217 | X1-G-24 | As X1-G-24 | (a) | ADR-043 §2 |
| 30 | X1-G-23 | OQ-405 | **G2 (Q-12 probe).** Default: the ADR-043 stop-cause table; compat values only from the existing enum; `canceledReason` absent for failure and revocation where the pinned schema allows, else `webset_canceled`; failures at `costDollars` = 0 | (d) | ADR-043 §3 |
| 31 | X1-G-48 | OQ-417 | Cancel, stop and delete on every job surface use J1 `jobs-control` (own cells; shed last) | (a) | ADR-043 §4 |
| 32 | CF-195 | OQ-370 | `HOME_OUTAGE` mode: regional outage allowance = min(cached balance, p95 hourly spend × `T_promote`), journalled before use and replayed at home; 402 only at a zero balance; job creates admitted | (a) | ADR-043 §5 |
| 33 | OQ-370 | CF-195 | As CF-195 | (a) | ADR-043 §5 |
| 34 | X1-G-25 | CF-218 | Enrichment cancel keeps completed cells (unfinished → `canceled`); delete removes all; REQ-I3-01's acceptance reworded to delete | (a) | ADR-044 §7 |
| 35 | CF-218 | X1-G-25 | As X1-G-25 | (a) | ADR-044 §7 |
| 36 | X1-G-26 | OQ-406 | `override` runs two phases: re-evaluation with staged membership, then an atomic epoch switch, then discovery. A cancel before the switch leaves the previous epoch | (a) | ADR-044 §8 |
| 37 | X1-G-49 | OQ-418 | Container cancel is one team-shard transaction fanning out `cancel_requested` to every non-terminal child; creates linearised on the container `state_version`; monitors stay `enabled`; ack ≤ 1 s p99 | (a) | ADR-044 §1 |
| 38 | X1-G-50 | CF-146 (facet) | A `cancelling` child counts as `canceled` and is excluded from `running`, so the Webset reads `idle` at the ack | (a) | ADR-044 §3 |
| 39 | CF-146 | X1-G-50 | Internal `cancelling` for every kind; wire mapping per surface; `compat` unchanged | (a) | ADR-044 §3 |
| 40 | X1-G-51 | OQ-419 | P1/P3 conditional on `state ∈ {queued, running}`, the expected `state_version` and the lease generation; REQ-I4-03 and DD3(2) amended | (a) | ADR-044 §2 |
| 41 | X1-G-52 | OQ-420 | CT-016 `generate` honours the cancel id between decode steps (E3 hand-off); attempts held at cancel + 5 s; terminal p99 ≤ 6 s; REQ-I4-12 amended | (a) | ADR-044 §4 |
| 42 | X1-G-53 | OQ-421 | Propagation adds C6 fetches by cancel id and F5 cursors via `release(cursor)` on CT-072 (F5 hand-off) | (a) | ADR-044 §5 |
| 43 | X1-G-54 | OQ-422 | Completed orphan verdicts are promoted (`origin = orphan`, unbilled, reusable, never items); INV-135 scope stated | (a) | ADR-044 §6 |
| 44 | X1-G-55 | OQ-423 | **G2 (Q-12 probe).** Default: no new compat event types; state changes ride `webset.search.updated` with the full resource; `extended` adds `webset.search.canceled`, `webset.idle`, `webset.deleted` | (d) | ADR-044 §9 |
| 45 | X1-G-56 | OQ-424 | DR restore: non-terminal jobs come back held, and are reconciled against the home ledger and the DR outbox copy; jobs with no terminal evidence end as a service-side failure; continuation via existing mechanisms | (a) | ADR-044 §10 |
| 46 | Y9-X12 | — | Disconnect rule per lane: job lane never cancels; synchronous lane aborts and bills per delivered stage; an MCP request cancels only its wait | (a) | ADR-044 §11 |
| 47 | CF-145 | Y9-X16 | H2 never retries model calls; the I4 gateway's at-most-one in-class failover inside the remaining deadline is H2's "fallback" | (a) | ADR-044 §12 |
| 48 | Y9-X16 | CF-145, CF-146 | As CF-145 and CF-146 | (a) | ADR-044 §3, §12 |
| 49 | Y9-X1 | — | Separate tool and LLM in-flight caps per kind: Agent 16/16 (ultra and max 32/32); Websets search 16/32; other Websets kinds 16/16; per tenant ≤ 10% of the job partition; REQ-I4-16 amended | (a) | ADR-045 §1 |
| 50 | X1-G-41 | CF-227 | Job steps: `H(I4, jobId, stepId, unit)`. Synchronous: `H(gateway, requestId, stage, seq)`. Stage collapse for synchronous only. REQ-J1-18 and CT-043 amended | (a) | ADR-045 §2 |
| 51 | CF-227 | X1-G-41 | As X1-G-41 | (a) | ADR-045 §2 |
| 52 | OQ-293 | — | I4 owns the LLM gateway (CT-270, CT-275); H2, I1, I2, I3 and the monitors are callers; E3's lanes are a backend | (a) | ADR-045 §3 |
| 53 | OQ-291 | — | Fallbacks always recorded; `extended` discloses them (CT-251 `MODEL_FALLBACK`; a job `fallbacks{count, classes}` field); `compat` shows nothing | (a) | ADR-045 §4 |
| 54 | OQ-289 | — | Agent events kept 60 days after terminal; runs until deleted; step blobs 30 days; ZDR: none | (a) | ADR-045 §5 |
| 55 | OQ-286 | — | **G2.** Default: a ZDR job may persist encrypted per-job intermediate state, crypto-shredded at terminal + 10 min (54_K3 D6) | (d) | ADR-045 §6 |
| 56 | CF-139 | Y9-X4 | Keep B2's Agent capacity values (40 exec, 50 calls, 360 runs); add `agent_effort_mix` (DI-368) with I2's derived values beside them (DI delta to ADR-054) | (a) | ADR-045 §7 |
| 57 | Y9-X4 | CF-139 | As CF-139 | (a) | ADR-045 §7 |
| 58 | Y9-X19 | — | `monitor_llm_calls_per_nonempty_run` = 2 × `monitor_nonempty_fraction` 0.3 → ≈ 7 calls/s (DI delta) | (a) | ADR-045 §7 |
| 59 | CF-137 | Y9-X11 | Adopt DI-356 and DI-357: per-alias Answer tokens (mean ≈ 7,700) and executions (mean 1.9) (DI delta) | (a) | ADR-045 §7 |
| 60 | Y9-X11 | CF-137 | As CF-137 | (a) | ADR-045 §7 |
| 61 | Y9-X5 | — | I3 owns the collection engine (route union, frontier, cascade, estimators); I2 consumes via CT-260; I1 owns CT-247; one four-valued `basis` with a lossless projection to `yes/no/unclear` | (a) | ADR-046 §1–§2 |
| 62 | Y9-X7 | — | `confidence` = band of a calibrated probability of correctness (high ≥ 0.9, medium ≥ 0.7); per-surface estimators; REQ-I2-20 as a ceiling; recall keeps its method cap | (a) | ADR-046 §3 |
| 63 | Y9-X6 | — | INV-127 applies at every effort; REQ-I2-19 amended to check every factual sentence (≈ 2% of `minimal`'s COGS cap) | (a) | ADR-046 §4 |
| 64 | CF-140 | — | No contract change; H4's primitive stays available; I3 may use it at Stage 2 if K1 shows a gain | (a) | ADR-046 §5 |
| 65 | OQ-037 | — | Websets core at C0 as a façade over one runtime and one engine: I4 job kinds, not translation into Agent runs | (b) | Q-38 (G1 B3, SC-009); recorded in ADR-046 §6 |
| 66 | OQ-262 | — | **G2.** Default: a delivered 200 `insufficient_evidence` after synthesis bills `answer.request{model}`; empty-gate answers (no LLM call) are zero-priced | (d) | ADR-047 §1 |
| 67 | OQ-265 | — | **G2.** Default: drop in both profiles; `extended` C1 `unsupportedPolicy: annotate` returns them in a separate `unverified[]` | (d) | ADR-047 §2 |
| 68 | OQ-263 | — | **G2 (Q-12 probe).** Default: no inline markers in `compat`; `citations[]` cited-only, in first-citation order | (d) | ADR-047 §3 |
| 69 | OQ-264 | — | **G2 (Q-12 probe).** Default: Answer `outputSchema` ≤ 25 properties and ≤ 3 levels | (d) | ADR-047 §3 |
| 70 | OQ-266 | — | `46_I1` D7 alias targets ratified as PROPOSED design inputs: `fast` 1/3 s, `standard` 2/6 s, `pro` 6/15 s, `research` 15/45 s | (a) | ADR-047 §4 |
| 71 | OQ-270 | — | **G2 (low stakes).** Default: no code-execution tool before C2; a sandboxed, network-less calculator at C2 behind K1 evidence | (d) | ADR-047 §5 |
| 72 | OQ-271 | — | **G2 (low stakes).** Default: contacts only via a CT-056 provider at C2; ZDR eligibility recorded; per-team opt-in; no first-party harvesting | (d) | ADR-047 §5 |
| 73 | OQ-284 | — | **G2.** Default: Exa-exact (ZDR refuses Websets; residency teams default to ZDR); a residency team may turn ZDR off where its plan allows and use Websets in-region | (d) | ADR-047 §6 |
| 74 | OQ-285 | — | **G2 (privacy).** Default: write-back opt-in at C3; public cited evidence only; de-identified; ≥ 24 h delay; k ≥ 2 independent jobs; never alone `accepted` | (d) | ADR-047 §7 |
| 75 | OQ-038 | — | `max` at C2 behind a beta token; `ultra`'s profile with a larger K4 ceiling | (b) | Q-38 (G1 B3, SC-038); recorded in ADR-047 §8 |
| 76 | OQ-036 | — | Agent Monitors is the public KE-backed surface at C2, `extended`, beta-gated; owned by I2 on I4; no bespoke API | (b) | Q-38 (G1 B5, SC-037); recorded in ADR-047 §9 |

**Counts:** (a) 53 · (b) 10 · (c) 0 · (d) 13 = 76.

**Register aliases of the X1 items** (update together): X1-G-20 = OQ-402; X1-G-21 = OQ-403; X1-G-23 = OQ-405; X1-G-24 = CF-217; X1-G-25 = CF-218; X1-G-26 = OQ-406; X1-G-41 = CF-227; X1-G-48 = OQ-417; X1-G-49 = OQ-418; X1-G-50 is a facet of CF-146; X1-G-51 = OQ-419; X1-G-52 = OQ-420; X1-G-53 = OQ-421; X1-G-54 = OQ-422; X1-G-55 = OQ-423; X1-G-56 = OQ-424.

## 2. The ADRs

| ADR | Title | Items | Key amendment |
|---|---|---|---|
| ADR-040 | API-key lifecycle and secrets (applies Q-39(b)) | 10 | CT-052 per-credential machine; the clamp reaches running jobs; deny and epoch channels; one format; sealed `compat` read-back |
| ADR-041 | Gateway context and the J1/J2 boundary | 7 | CT-290 ⊂ CT-287; S0 first; four registry tags; one usage store; shed once |
| ADR-042 | API conventions and developer-surface fidelity | 9 | documented-contract closures; per-route envelopes; MCP revision policy; HLD v2 MCP wording |
| ADR-043 | Websets money (58_X1 DC-5) | 7 | rolling-chunk envelope; one billed unit; stop-cause table; `jobs-control`; `HOME_OUTAGE` |
| ADR-044 | Cancellation across the job runtime | 15 | container fan-out; fence; terminal bound; orphan promotion; cancel vs delete; `override` epochs; DR fails closed; disconnect per lane |
| ADR-045 | Job-runtime limits, identities and sizing | 12 | per-kind caps; one step metering id; gateway owner; fallbacks; retention; ZDR 10 min; sizing rows |
| ADR-046 | Shared collection engine and verdict vocabularies | 5 | I3 owns the engine; `basis`; one `confidence`; INV-127 at every effort |
| ADR-047 | Agentic product defaults | 11 | Answer billing and drops; probe defaults; alias targets; tools; ZDR Websets; HD-8; efforts; Agent Monitors |

## 3. Q-39(b) enforcement points (REQ-X1-11)

ADR-040 point 2 holds the table required by REQ-X1-11's acceptance. It has one row per path the walks exercised:
- synchronous requests at S8 (walks a and b);
- job create in I4's create transaction (walk c);
- running jobs at per-step revalidation (walk c, the uncovered case X1-G-21);
- the MCP adapter;
- the admin host for service keys.

Walks d and e carry no customer key. No row is empty.

## 4. Ratified or closed (not counted)

| Row | State before | Action | Basis |
|---|---|---|---|
| CF-158 | resolved by Q-39(b); X2 applies | **ruled; applied** (ADR-040). The running-job consequence X1-G-21 is closed | Q-39(b); `54_K3` D9 |
| OQ-310 | ruled Q-39(b); X2 applies | **ruled; applied** (ADR-040) | Q-39(b) |
| CF-196 | resolved (proposed): 10 min | **ratified**: the ZDR terminal hold is 10 min. REQ-I4-32 is amended. Q-20 governs (the as-of text stands; a later change is a delta round) | `54_K3` D6; ADR-045 §6 |
| CF-197 | resolved (proposed): 10 min | **ratified**; REQ-J2-07 is amended | `54_K3` D6; ADR-045 §6 |
| CF-153 | resolved (proposed) | **ratified**: `Deprecation: true` in `compat`; RFC 9745 plus `Sunset` in `extended` | `50_J1` D10; ADR-042 §7 |
| CF-154 | resolved (proposed) | **ratified**: a missing key is `401 INVALID_API_KEY`, a documented compatible delta | `50_J1` D9; ADR-042 §7 |
| CF-155 | resolved (proposed) | **ratified**: the MCP session header is optional client metadata, never authorisation | `51_J2` F6, §5.4; ADR-042 §5 |

Also closed by this cluster's ADRs, outside the item list: OQ-049 (tier ratification), for SC-009, SC-021, SC-037, SC-038, SC-040 and SC-041 (Q-38 G1 B3, as clarified by ADR-041 §9).

## 5. Single-owner interface table (76 contracts)

"Owner row" names the row that owns the contract's semantics. That is the single producer-owner, taken from the register's producer column and owner note. "Status" is the state after this cluster's ADRs, all `Proposed` until G2. Two contracts are placed by seam: CT-025 (the agentic plane over the KE) and CT-269 (I3's write-back into the KE).

| CT | Interface | Producer (single owner) | Consumers | Owner row | Status |
|---|---|---|---|---|---|
| CT-006 | `POST /answer` (+SSE), observed Exa surface | **I1** (Answer plan template over H2) | clients | I1 (`46_I1`) | refined by CT-031; kept as the observed-surface record |
| CT-007 | Agent runs API, event stream and replay, observed | **I4** (job runtime; Agent adapter) | clients, MCP, Batch | I4 (`45_I4`) | refined by CT-032 |
| CT-008 | Websets API, observed | **I3** (Websets adapter over I4) | clients | I3 (`48_I3`) | refined by CT-033; Imports split out to CT-034 |
| CT-009 | Websets events and webhooks, observed | **I3** | clients | I3 | refined by CT-035 |
| CT-010 | Search Monitors API and webhook payloads, observed | **I3** (monitor controller on I4 schedules) | clients | I3 | refined by CT-036 |
| CT-011 | Batch API (beta), observed | **I4** | clients | I4 | refined by CT-054 |
| CT-012 | Error envelope and `x-request-id`, observed | **J1** (error-registry runtime) | all consumers | J1 (`50_J1` D9) | superseded by CT-041 |
| CT-013 | Admission and region headers, observed | **J1** (gateway) | clients | J1 | refined by CT-042 and CT-044 |
| CT-014 | Team keys API, observed | **J2** (admin API) | clients | J2 (`51_J2` D8) | refined by CT-052 |
| CT-015 | MCP tool surface, observed | **J2** (MCP adapter) | MCP clients | J2 | superseded by CT-050 |
| CT-025 | Agent Monitors API (`/agent/monitors` and sub-routes) | **I2** (an Agent-runtime product on I4; reads F5 via CT-072 and CT-F5-2) | tenants, clients | I2 (`11_B1` §4.15; ADR-047 §9) | confirmed at C2, `extended`, beta-gated (Q-38 B5); placed by seam |
| CT-026 | Beta-gating header `<P>-Beta` (alias `Exa-Beta`) | **J1** (checked at S5) | clients | J1 (`50_J1` D10) | confirmed |
| CT-031 | `POST /answer` plus SSE | **I1** | clients | I1 | amended: ADR-047 (billing, drops, probe defaults, alias targets) |
| CT-032 | Agent runs API plus events | **I4** | clients, MCP, Batch | I4 (with I2's refinements CT-256…CT-258) | amended: ADR-044 (fence, `cancelling` mapping, disconnect lane); ADR-045 (event retention, fallbacks) |
| CT-033 | Websets API | **I3** | clients | I3 | amended: ADR-043 (envelope, stop-cause table); ADR-044 (container cancel, cancel vs delete, `override` epochs) |
| CT-034 | Imports API (C1) | **I3** | clients | I3 | confirmed; envelope per ADR-043 §1 |
| CT-035 | Websets events and webhooks | **I3** (vocabulary; delivery via CT-060) | clients | I3 | amended: ADR-044 §9 (working default pending the probe) |
| CT-036 | Search Monitors API and webhook payloads (C1) | **I3** | clients | I3 | confirmed |
| CT-037 | Websets monitors API (C1) | **I3** | clients | I3 | amended: ADR-044 §1 (monitors stay `enabled` after a Webset cancel) |
| CT-041 | Error registry and per-surface serialisers | **J1** | all | J1 (`50_J1` D9; `11_B1` D4) | amended: ADR-041 §4 (four tags or reasons) |
| CT-042 | Request identity, tracing, timing and region headers | **J1** | clients, K2 | J1 | confirmed; S0 first (ADR-041 §3) |
| CT-043 | Metering event | **J1** (schema, dedup and aggregation; I4 emits job-step events under it) | billing boundary (J1) | J1 (`50_J1` D7) | amended: ADR-045 §2 (two id formulas, collapse scope); ADR-043 §2 (`websets.search{route}`) |
| CT-044 | Admission headers and limits | **J1** | clients | J1 (`50_J1` D3, D4) | amended: ADR-043 §4 (`jobs-control` for cancel, stop and delete) |
| CT-045 | `Idempotency-Key` | **I4** (job store, create transaction) | clients, MCP adapter | I4 (`11_B1` D8; `45_I4` REQ-I4-02) | confirmed; the synchronous option stays C2 (SC-029) |
| CT-046 | List envelope and cursor | **J2** (convention in CT-291; each list owner implements) | clients | J2 | confirmed (INV-14) |
| CT-047 | Canonical job model, state machine and event log | **I4** | Agent, Websets, Monitors and Batch adapters | I4 (`45_I4` D1, DD3) | amended: ADR-044 (fence, container cancel, `cancelling`, terminal bound, DR hold); ADR-045 §1 (per-kind caps); ADR-040 (`credential_ref`); ADR-043 §3 (stop causes) |
| CT-049 | Lifecycle, beta and deprecation annotations and headers | **J1** (headers, generated from CT-291 annotations) | clients | J1 (`50_J1` D10) | confirmed; CF-153 ratified |
| CT-050 | MCP tool surface (C1) | **J2** | MCP clients | J2 (`51_J2` §5.4) | amended: ADR-042 §5 (tiers, revision policy) |
| CT-051 | SDK surface (C1) | **J2** | developers | J2 (`51_J2` D2) | confirmed (ADR-042 §4) |
| CT-052 | Team keys API (thin) | **J2** (key lifecycle; K3 custody) | clients | J2 | amended: ADR-040 (state machine, format, read-back, URL rule) |
| CT-054 | Batch API (C2) | **I4** | clients | I4 | confirmed |
| CT-055 | Removed endpoints (`410 ENDPOINT_REMOVED`) | **J1** (S1) | clients | J1 | confirmed (ADR-042 §2) |
| CT-056 | Connect tool registry (C2) | **I4** (the gateway's provider registry) | I2 tools, providers, I4 compliance filter | I4 | confirmed; `retention_days` and `zdr_eligible` added (`54_K3` D6); contact sources (ADR-047 §5) |
| CT-058 | Response-profile header `<P>-Profile` | **J1** | clients | J1 (`50_J1` D10) | confirmed |
| CT-060 | Webhook delivery policy | **I4** (dispatcher) | receivers | I4 (`45_I4` D11) | confirmed |
| CT-076 | Monitor window cursor | **I3** (semantics; I4 commits windows with fires) | Monitor runs | I3 (`48_I3` D12) | confirmed; single owner I3 (was "co-owned I3/I4") |
| CT-246 | `SynthesizeRequest` / `SynthesisResult` | **I1** | H2, I2, I3 | I1 | confirmed |
| CT-247 | `GroundingVerifier` | **I1** | I1, K1, I2, I3 (collection engine) | I1 | amended: ADR-046 §4 (every effort; the engine calls it) |
| CT-248 | Alias profile artifact | **I1** | H2, I4, K1 | I1 | amended: ADR-047 §4 (targets ratified) |
| CT-249 | `SynthEvent` internal stream | **I1** | per-surface serialisers | I1 | confirmed |
| CT-250 | `SynthesisRecord` | **I1** | K2, K1, H2 explain | I1 | confirmed; numeric-only under ZDR (`54_K3` D6) |
| CT-251 | Notice codes (`INSUFFICIENT_EVIDENCE`, `MODEL_FALLBACK`, …) | **I1** | clients | I1 | confirmed; `MODEL_FALLBACK` used per ADR-045 §4 |
| CT-252 | `EffortProfile` | **I2** | I4, K1, K4; J1 only through I4 | I2 (`47_I2` D2) | amended: ADR-045 §1 (split caps); ADR-047 §8 (`max` at C2) |
| CT-253 | `TaskSpec` + `ResearchPlan` | **I2** | branches, K2, `extended` read API | I2 | confirmed |
| CT-254 | `Finding` / evidence ledger | **I2** | controller, assembler, grounder, I3, HD-8 (C3) | I2 | amended: ADR-046 §2 (canonical `basis`; projection) |
| CT-255 | `TargetTable` | **I2** | output builder; the collection engine via CT-260 | I2 | confirmed |
| CT-256 | `CompiledOutputSchema` | **I2** | assembler, I4 gateway, validator | I2 | confirmed |
| CT-257 | Agent event vocabulary | **I2** | I4 relay (CT-274) | I2 | confirmed |
| CT-258 | Grounding assembly | **I2** | CT-032 `output.grounding` | I2 | amended: ADR-046 §3 (one meaning of `confidence`) |
| CT-259 | Agent eval record | **I2** | K1 | I2 | confirmed |
| CT-260 | Collection spec | **I3** | Websets controller, I2, K1 | I3 | amended: ADR-046 §1 (I3 owns the engine; I2 is a consumer) |
| CT-261 | Candidate record | **I3** | I4 kind ledger | I3 | confirmed |
| CT-262 | Verdict record | **I3** | items, K1, write-back, I2 | I3 | amended: ADR-046 §2 (`basis`); ADR-044 §6 (orphan promotion) |
| CT-263 | Item (internal) → `webset_item` | **I3** | serialisers, events | I3 | amended: ADR-044 §8 (membership epochs) |
| CT-264 | Enrichment cell | **I3** | items, events, billing | I3 | amended: ADR-044 §7 (cancel keeps cells; delete removes) |
| CT-265 | Item correction | **I3** | `extended` events, K1, K2 | I3 | confirmed |
| CT-266 | Recall estimate | **I3** | wire `recall`, K1 | I3 | confirmed; method-capped confidence (ADR-046 §3) |
| CT-267 | Seen-set entry and novelty memory | **I3** (monitor runs) | I3 monitor runs | I3 | confirmed; its removal copy class is ADR-049's |
| CT-269 | Write-back batch (C3) | **I3** | observation layer → F2 | I3 (`48_I3` D14) | confirmed; defaults in ADR-047 §7; placed by seam |
| CT-270 | LLM gateway call | **I4** | H2, I1, I2, I3, monitors | I4 | confirmed; owner settled (ADR-045 §3) |
| CT-271 | Budget ledger API (+ envelope lease against J1's ledger) | **I4** | controllers, gateway; J1 | I4 | amended: ADR-043 §1 (rolling chunks). The J1-side lease operation is requested as a new row (§8) |
| CT-272 | Tool-call envelope | **I4** | H2 (CT-221), C6, F5, Connect | I4 | amended: ADR-044 §5 (the cancel id reaches C6 and F5) |
| CT-273 | Step record | **I4** | I1–I3, K1, K2 | I4 | amended: ADR-045 §2 (metering id) |
| CT-274 | Job event relay and stream | **I4** | SSE frontends, CT-050, dispatcher | I4 | confirmed; disconnect rule (ADR-044 §11) |
| CT-275 | Model-class routing policy artifact | **I4** (K1-gated) | gateway | I4 | confirmed; fallback visibility (ADR-045 §4) |
| CT-276 | Schedule record | **I4** | I3 | I4 (`45_I4` D12) | confirmed; single owner I4 (was "I4 ↔ I3") |
| CT-277 | COGS attribution record | **I4** | K4, K2; J1 for reconciliation only | I4 | confirmed (ADR-041 §8) |
| CT-287 | `AdmissionContext` (internal) | **J1** | H2, I4, C6 | J1 | amended: ADR-041 §2 (CT-290 ⊂ CT-287) |
| CT-288 | `UsageStatementLine` (billing export) | **J1** | external billing provider | J1 (`50_J1` D8) | confirmed |
| CT-289 | `CreditEvent`, `EntitlementChange` (inbound) | the external billing provider; contract defined by **J1** | J1 ledger and limiter config | J1 | confirmed |
| CT-290 | `TenantContext` | **J2** (schema; bound by J1's gateway at S4) | all services, the job runtime, emit libraries | J2 | amended: ADR-041 §2 (`credential_generation`; bound at S4); OQ-306 closed |
| CT-291 | OpenAPI source + generated bundles | **J2** | gateway, SDKs, MCP, docs, conformance | J2 (`51_J2` D2) | confirmed |
| CT-293 | Key directory replica feed | **J2** (home control plane) | regional gateways, MCP adapter, I4 per-step revalidation | J2 | amended: ADR-040 §3 (deny and epoch channels; add-only regional denies); CF-156 closed |
| CT-294 | Team standing + abuse actions | **J2** (abuse service) | gateway, dashboard | J2 | confirmed; leak intake feeds ADR-040 §1 |
| CT-295 | Usage read model | **J1** (metering aggregates) | dashboard; admin usage API (J2) | J1 | amended: ADR-041 §5 (one store, residency rule) |
| CT-296 | MCP adapter contract | **J2** | MCP clients; the core API as an internal principal | J2 (`51_J2` D4, D5) | amended: ADR-042 §5 (revision policy) |

**Counts:** 76 contracts. 10 are observed-surface rows refined or superseded by B1's rows (CT-006…CT-015). 28 are amended by this cluster's ADRs. 38 are confirmed as proposed. Producer-owners: I3 18, I4 16, J1 14, J2 11, I2 9, I1 8 rows. Two register rows that named two owners now name one: CT-076 (I3) and CT-276 (I4).

## 6. Invariant table (24 invariants)

"Holds end to end" checks each invariant against 58_X1 §4 (per walk) and X1c §7, after this cluster's ADRs and those named. "Register action" is the change to the invariants register. Candidates are ratified as `proposed`.

| INV | Holds end to end | Evidence | Register action |
|---|---|---|---|
| INV-6 budget ownership | **yes with ADR** (ADR-040, ADR-043, ADR-044) | Held on walks a, b and d. Walk c caveats close: X1-G-20 by the rolling-chunk envelope; X1-G-21 by the clamp on running jobs; the cancel stops spend at terminal p99 ≤ 6 s; a DR restore never resumes (ADR-044 §10). Walk e's caveat (X1-G-33) belongs to ADR-017 | refined: envelopes are rolling ledger leases; `HOME_OUTAGE` journal |
| INV-14 stable continuation | **yes** | Walk c (cursor re-pin, event replay ids, item tail cursor; X1c §7) and walk d held. Tokens never authorise (`51_J2` §5.6) | confirmed |
| INV-18 wire compatibility | **yes with ADR** (ADR-043, ADR-044, ADR-041) | Walk c caveats X1-G-23 and X1-G-55. Every stop cause maps onto existing compat values. There are no new compat event types until the probe. New tags sit in the open core tag set. Closed Agent enums are mapped, not widened | confirmed; probe pending (G2) |
| INV-19 run-id-first | **yes** | Walk c A2 held; MCP FD-5 (`51_J2`); REQ-I4-02; the adapter's idempotency key | **ratified** (candidate → proposed; text unchanged) |
| INV-22 completeness needs a recall estimate | **yes with ADR** (ADR-046) | Recall names its method (`48_I3` D8, REQ-I3-18; X1c §7, INV-8 row). Exhaustion only at `high`+ (REQ-I2-08). ADR-046 §3 keeps the method-capped confidence | **ratified** |
| INV-127 no unsupported delivered statement | **yes with ADR** (ADR-046) | Held on walks a and b. The Agent-text scope gap (Y9 X-6) is closed: every effort, all sentences | **ratified** with scope text: "on every surface and effort that delivers factual text" |
| INV-128 citations ⊆ pack ⊆ read set | **yes with ADR** (ADR-027, `ke-boundary`) | Held on walk a. At risk on walk b (X1-G-11, X1-G-12), closed by ADR-027's KE item kind and band-0 representative | **ratified** |
| INV-129 no instruction disables grounding | **yes** | Held on walks a and b (`46_I1` D10; REQ-I1-21) | **ratified** |
| INV-130 no evidence, no value | **yes** | Not exercised by a walk. Mechanism: assembly from cells (`47_I2` DD4; REQ-I2-10) | **ratified** |
| INV-131 untrusted content never steers | **yes** | Held on walk a. URL provenance (`47_I2` D9) is also the rule ADR-003 uses for job-originated fetches | **ratified** |
| INV-132 the controller owns stopping | **yes** | Not exercised by a walk. Stop ladder (`47_I2` DD3; REQ-I2-07). ADR-043's budget stops are controller finish phases | **ratified** |
| INV-133 item only if all criteria `yes` | **yes with ADR** (ADR-044) | Walk c caveat X1-G-26 closed by atomic membership epochs | **ratified** with amendment: "…against the criteria set of the Webset's current membership epoch" |
| INV-134 one live item per entity key | **yes** | Held on walks c and d (keys and the reconciler; CT-265) | **ratified** |
| INV-135 no repeated paid verification | **yes with ADR** (ADR-044) | Walk c caveat X1-G-54 closed by orphan promotion | **ratified** with scope: "committed and promoted orphan verdicts" |
| INV-136 no monitor re-delivery | **yes with ADR** (ADR-051, `removal-compliance`) | At risk on walk d (X1-G-47: material-update re-delivery after a correction), closed by ADR-051 | **ratified** |
| INV-137 valid, cited enrichments | **yes with ADR** (ADR-044) | Walk c caveat X1-G-25 closed: cancel keeps validated cells; delete removes | **ratified** |
| INV-138 log-ordered billing | **yes with ADR** (ADR-044) | Held on walk c (the cancel `seq` is the cut). Fence wording X1-G-51 closed: `state ∈ {queued, running}` at `state_version` | **ratified** |
| INV-139 holds resolve only on evidence | **yes** | Walk c B5 held. The `held` homonym (X1-G-40) is vocabulary only, and ADR-066 fixes it | **ratified** |
| INV-140 no silent model substitution | **yes** | Walk c held (in-class failover). Fallback visibility (ADR-045 §4) and the failover wording (ADR-044 §12) are consistent with it | **ratified** |
| INV-141 job isolation | **yes** | Walk c held (JOB criticality; interactive ≥ 0.70). ADR-045's caps keep the per-tenant ≤ 10% of the job partition | **ratified** |
| INV-142 controller determinism | **yes** | Walk c A3 and V8 held (REQ-I4-04) | **ratified** |
| INV-146 bounded spend | **yes with ADR** (ADR-043) | Held on walk a. Walk c: the envelope (X1-G-20) and home loss (CF-195) are closed by rolling chunks and the journalled `HOME_OUTAGE` allowance | **ratified** with amendment: "…recorded before use; in `HOME_OUTAGE` mode, in the regional outage journal the home ledger replays" |
| INV-147 tenant confinement | **yes with ADR** (ADR-041) | Held on walk a. One context object, so one key-construction path | **ratified** |
| INV-149 no credential passthrough | **yes** | Not exercised by a walk (MCP). Mechanism: `51_J2` D5; REQ-J2-11 | **ratified** |

**Counts:** 24 of 24 hold: 12 "yes" and 12 "yes with ADR". None is "no". Two of the twelve rest on other clusters' ADRs: INV-128 on ADR-027 and INV-136 on ADR-051.

## 7. Amendments to frozen or HLD text (for Y13, HLD v2)

**HLD v2 wording.**
- **`Y2` §5, MCP** (Y10 X-12): replace "an interrupted call is not a cancellation" with the two-lifetime sentence of ADR-042 §5.
- **`Y2` §4 and `41_H2` D11, gateway failover** (CF-145): ADR-044 §12's sentence.
- **`Y2` §4.1, shell box:** the S0 → S0a → … → S11 order (ADR-041 §3); one context object (CT-290 ⊂ CT-287).
- **The contracts map gets a disconnect column per lane** (ADR-044 §11).

**REQ amendments** (existing ids only; this cluster emits no new REQ ids, so ids cannot collide across clusters):

| REQ | Amendment | ADR |
|---|---|---|
| REQ-J2-03 | the ADR-040 format; HMAC for authentication; a sealed copy unless the team opts out; no secret in a URL except the `compat` admin `id` | ADR-040 §4–§5 |
| REQ-J2-04 | 60 s applies to epoch-channel changes; revocation-class changes move to REQ-J1-05's 10 s | ADR-040 §3 |
| REQ-J1-07 | adds the per-team opt-out | ADR-040 §5 |
| REQ-J2-17 | adds the spike and service-key rules; the revoke deadline is data | ADR-040 §1 |
| REQ-J2-16 | "per-request lines" → "raw events and per-key aggregates" stay in-region | ADR-041 §5 |
| REQ-I4-02, I4 D4 | Websets envelope rule; job creates admitted in `HOME_OUTAGE` | ADR-043 §1, §5 |
| REQ-I4-11 | "in rolling chunks" | ADR-043 §1 |
| REQ-J1-16 | names the `HOME_OUTAGE` mode | ADR-043 §5 |
| REQ-I4-03, I4 DD3(2) | fence on `state ∈ {queued, running}` at `state_version` | ADR-044 §2 |
| REQ-I4-12 | terminal at cancel + 5 s, slot freed at p99 ≤ 6 s; C6 and F5 in propagation | ADR-044 §4–§5 |
| REQ-I3-01 (acceptance) | reworded to *delete* | ADR-044 §7 |
| REQ-I3-12 | the two-phase `override` with an atomic epoch switch | ADR-044 §8 |
| REQ-X1c-14 (acceptance) | "exactly one criteria set: previous before the switch, new after" | ADR-044 §8 |
| REQ-I4-16 | separate tool and LLM caps per kind (table) | ADR-045 §1 |
| REQ-J1-18, CT-043 | two id formulas; stage collapse for synchronous requests only | ADR-045 §2 |
| REQ-I4-32, REQ-J2-07 | ZDR terminal hold of 10 min | ADR-045 §6 |
| REQ-I2-19 | every factual sentence at every effort | ADR-046 §4 |

## 8. Additional ADRs needed, and additional contract rows

**Additional ADRs needed:** none. Every item fits ADR-040…ADR-047.

**Additional contract rows needed** (the consolidator numbers them; no id is invented here):
1. **The J1 envelope- and spend-lease API.**
   - Producer: J1's regional lease broker.
   - Consumers: gateway nodes (synchronous `SpendLease`) and I4 (job-scoped chunks).
   - Semantics: `grant(scope ∈ {team, key, job}, amount, ttl) → leaseId`, `renew`, `settle(consumed)` and `release`. It is recorded in the ledger, or in `HOME_OUTAGE` mode in the regional outage journal, before use.
   - Basis: ADR-041 §8 and ADR-043 §1, §5. It is the J1 side of CT-271, which `Y10` X-11 found unowned.

## 9. Hand-offs to other clusters

| To | What | From |
|---|---|---|
| `model-migration` (E3, CT-016 owner) | `generate` honours the ExecContext cancel id between decode steps | ADR-044 §4 |
| `ke-boundary` (F5, CT-072 owner) | `release(cursor)` at cancel and at terminal; expiry stays the backstop (REQ-X1-09) | ADR-044 §5 |
| `frame-capacity-cost`: ADR-054 | DI deltas: `api_keys_total` 10⁶; gateway node and process rows; `agent_effort_mix`; Answer DI-356 and DI-357; `monitor_llm_calls_per_nonempty_run`; the billed-unit rate on the Websets line | ADR-041 §6; ADR-045 §7; ADR-043 §2 |
| `frame-capacity-cost`: ADR-055 | price placeholders: `plan_floor_usd`; `websets_search_ceiling_usd` and the enrichment, import and monitor-run ceilings (CT-375); the zero-priced empty-gate Answer row; the `max` effort ceiling | ADR-040 §2; ADR-043 §1; ADR-047 §1, §8 |
| `frame-capacity-cost`: ADR-066 | terms: `exposed`, credential generation, `TenantContext` / `AdmissionContext`, `HOME_OUTAGE`, the `basis` values. It already holds `held` (X1-G-40) and "verify" (CF-149) | ADR-040, ADR-041, ADR-043, ADR-046 |
| `frame-capacity-cost`: K2 catalogue | cancel SLIs (ack, abort, dispatches after the cancel, work-after-cancel tokens; REQ-X1c-15); drills "restore with a recent cancel" and "home loss during a Websets run"; the MCP revision-share metric; a deny-channel age alarm | ADR-044 §10; ADR-043 §5; ADR-042 §5; ADR-040 §3 |
| `acquisition-storage` | CT-108's per-team live-fetch quota rides CT-293's epoch channel. ADR-003 already takes job-originated URL provenance (X1-G-22) | ADR-041 §8 |
| `dataflow-index-publication` | the gateway uses ADR-008's single URL normaliser (RK-048) | ADR-041 §8 |
| `serving-runtime` | S2 consumes H2's CT-226 admission signal, with one shed per request and one tag | ADR-041 §7 |
| `removal-compliance` | CT-267 novelty memory is a registered copy class (ADR-049). INV-136 rests on ADR-051 | §5, §6 |

## 10. G2 batch (operator exposure)

Each item has its working default recorded in an ADR. Q-26 lets drafting proceed on these defaults, and overruling one changes at most one ADR point.

| # | Question | Items | Recommended default | ADR |
|---|---|---|---|---|
| 1 | Secret read-back in `compat` | OQ-302, CF-152 | keep it from a sealed secret (admin host only, audited, rate-limited), with a per-team opt-out; `extended` omits it | ADR-040 §5 |
| 2 | Durable ZDR intermediate state | OQ-286 | yes, encrypted per job, crypto-shredded at terminal + 10 min | ADR-045 §6 |
| 3 | Billing of `insufficient_evidence` Answers | OQ-262 | bill a delivered 200 after synthesis; zero-price empty-gate answers | ADR-047 §1 |
| 4 | Drop vs annotate unsupported statements | OQ-265 | drop; an `extended` annotate option at C1 | ADR-047 §2 |
| 5 | Code-execution tool | OQ-270 | none before C2; a sandboxed, network-less calculator at C2 behind K1 evidence | ADR-047 §5 |
| 6 | Contact-enrichment source | OQ-271 | a CT-056 provider at C2, ZDR eligibility recorded, per-team opt-in, no first-party harvesting | ADR-047 §5 |
| 7 | Websets for residency (ZDR-default) teams | OQ-284 | Exa-exact refusal under ZDR; opting out of ZDR enables Websets in-region | ADR-047 §6 |
| 8 | HD-8 write-back | OQ-285 | opt-in at C3; public cited evidence only; de-identified; ≥ 24 h delay; k ≥ 2 independent jobs | ADR-047 §7 |
| 9 | **One Q-12 probe grant** (read-only calls, expected well under $1 of the $10 cap) | X1-G-23, X1-G-55, OQ-263, OQ-264 | Websets: `canceledReason` on a search-only cancel and on a failure; the 19 event types and cancel-path payloads; whether monitors keep firing after a Webset cancel. Answer: inline citation rendering; `outputSchema` limits | ADR-043 §3; ADR-044 §1, §9; ADR-047 §3 |

---

## Open questions

1. **The G2 batch** (§10): nine questions, each with a default. Overruling one changes at most one ADR point.
2. **Price placeholders** (ADR-055): `plan_floor_usd`, the Websets ceilings, and the `max` ceiling. ADR-043's sizing rule bounds them, and the values are K4's.
3. **The `jobs-control` rate.** It is PROPOSED to equal each surface's create rate, in its own cell. K1 or K2 confirm once real cancel rates are seen.
4. **`HOME_OUTAGE` allowance parameters** (trailing p95 over 7 days × `T_promote`). These are PROPOSED. K2's drill should measure the actual overdraft against the bound.
5. **`override` latency.** The first new item arrives after re-evaluation (≈ 67 s for 100 items at 1.5 candidates/s). If K1 shows that customers need faster first items on large Websets, ADR-044's revisit trigger opens concurrent discovery into the staged epoch.
6. **No new §Q candidate.** Nothing here contradicts a ruled HD or §Q.

## Spec requirements emitted

No new REQ ids. The amended REQs are listed in §7, and each ADR's "Requirement ids" field lists the REQs it constrains. The walker requirements REQ-X1c-01…19 and REQ-X1-11 are satisfied by ADR-040…ADR-046 as cited in §1. REQ-X1c-14's acceptance is amended (ADR-044 §8).

## Register deltas

- **Conflicts.**
  - Mark these `resolved (ADR-0xx, Proposed)`:
    - ADR-040: CF-156, CF-157;
    - ADR-042: CF-030, CF-042; CF-034 closed by SC-040;
    - ADR-043: CF-195, CF-217;
    - ADR-044: CF-145, CF-146 (with the X1-G-50 facet), CF-218;
    - ADR-045: CF-137, CF-139, CF-227;
    - ADR-046: CF-140.
  - CF-152 → `resolved (proposed): ADR-040 §5 working default; OQ-302 at G2`.
  - CF-158 → `ruled (Q-39(b)); applied ADR-040`.
  - CF-196, CF-197 → `resolved (ratified X2, ADR-045 §6)`.
  - CF-153, CF-154, CF-155 → `resolved (ratified X2, ADR-042)`.
- **Open questions.**
  - Ruled or closed:
    - OQ-011 → Q-38 B1; OQ-014 → Q-33; OQ-036 → Q-38 B5; OQ-037 → Q-38 B3; OQ-038 → Q-38 B3; OQ-039, OQ-042 → Q-38 A4;
    - OQ-049 → Q-38 B3, for the SC rows in §4;
    - OQ-310 → applied (ADR-040).
  - Answered by ADRs: OQ-289, OQ-291, OQ-293, OQ-306, OQ-312, OQ-370, OQ-402, OQ-403, OQ-406, OQ-417…OQ-422, OQ-424, OQ-266.
  - G2 with defaults: OQ-262, OQ-265, OQ-270, OQ-271, OQ-284, OQ-285, OQ-286, OQ-302.
  - Q-12 probe (G2): OQ-263, OQ-264, OQ-405, OQ-423.
- **Contracts.** Apply §5's owner and status column: 28 amended, 38 confirmed, 10 refined or superseded. CT-076 and CT-276 move to single owners. Request one new row (§8).
- **Invariants.**
  - Ratify INV-19, INV-22, INV-127…INV-142, INV-146, INV-147 and INV-149 as `proposed`.
  - Amend the texts of INV-127 (scope), INV-133 (membership epoch), INV-135 (orphan scope), INV-146 (outage journal) and INV-6 (rolling-chunk envelopes).
  - Record walk-c closures for INV-6, INV-18, INV-133, INV-135, INV-137 and INV-138.
- **Design inputs** (to ADR-054, via Q-41(c)):
  - DI-402 `api_keys_total` 10⁶ is adopted, and DI-404's 3×10⁵ is withdrawn as a row;
  - new rows `gateway_nodes_region` and `gateway_procs_per_node`;
  - DI-368 `agent_effort_mix` is added beside B2's values;
  - DI-356 and DI-357 are adopted;
  - DI-385's `monitor_llm_calls_per_run` → `monitor_llm_calls_per_nonempty_run`, with DI-384.
- **Risks.**
  - RK-191: mitigation now includes the opt-out (ADR-040).
  - RK-194: the deny channel and add-only regional denies bound staleness to 10 s (ADR-040).
  - RK-102: mitigated by CT-292 and the canary audit (ADR-041).
  - RK-195: orphaned MCP runs are bounded by rolling envelopes (ADR-043).
  - RK-167 and RK-178 are unchanged and stay with G2 items 4 and 8.
- **Scope.** SC-041's text is clarified (ADR-041 §9). SC-009, SC-021, SC-037, SC-038 and SC-040 are confirmed as ratified by Q-38 B3.
- **Glossary** (via ADR-066): `exposed`, credential generation, deny channel, epoch channel, `TenantContext`, `AdmissionContext`, `HOME_OUTAGE`, membership epoch, orphan verdict, `basis`.
