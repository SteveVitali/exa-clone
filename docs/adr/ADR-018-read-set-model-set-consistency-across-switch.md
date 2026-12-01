# ADR-018: Read-set model-set consistency across a switch: one encode, space-keyed router and fusion, Find Similar scores, KE entity vectors

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1e-10; REQ-X1e-11 (raised to MUST here); REQ-H1-05 and REQ-H1-20 (amended here); REQ-H3-20, REQ-H3-22; REQ-B1-13, REQ-B1-42; REQ-B4-05; REQ-E5-04; REQ-E3-07; REQ-F5-24; INV-11, INV-108, INV-154
- **Spec:** Part IX (Retrieval and serving: H1 routing, H3 fusion, Find Similar); Part VII (Knowledge Engine: entity vectors and the definition set); Part I (the Find Similar contract)

## Context

ADR-016 lets one release carry two spaces' vector views while each request binds exactly one model set M. That leaves four places where the read path can still mix spaces, or silently lose quality, across a switch:

- **X1-G-31 / CF-221: tier-mixed, two-encode plans.** `40_H1` (Verdict 3, D3, DD-2, REQ-H1-05, REQ-H1-20, DI-317) lets R carry "T0 views on model A and T1/T2 views on model B, or both generations of a tier", with one encode per named model (≈ 2.4–4 GPUs at peak). `36_G2` D2 and D10 (c), `28_E5` D2 and D3 (d) and REQ-E5-04 forbid mixed spaces in a read set: scores become incomparable, and lite's 12 ms of slack cannot absorb a second encode (X1e W10).
- **X1-G-57 / OQ-425: router and fusion artifacts are missing from the runbook.** H1 needs B's exemplar vectors and recalibrated kNN scalars in the `RouterRelease` (CT-218, part of M; `40_H1` D3, D4). At C1, H3 needs a `FusionPolicy` α keyed to `(space_id, lexical scoring version)` (CT-228; REQ-H3-22). Without them, H1 abstains to the generic baseline (`40_H1` D11) and H3 falls back to RRF (`42_H3` D3). The M gate never measured that quality step.
- **X1-G-64 / OQ-431: Find Similar's score.** The client-visible `score` is the calibrated stage-C cosine (REQ-H3-20; REQ-B1-42), and its scale changes when M switches. No B1 text covers score comparability across model sets. The surface is C1 and deprecated.
- **CF-096, OQ-159, Y6-X13, Y7-X18: KE entity vectors.** `36_G2` D2 makes one space serve documents, passages, entities and queries. `28_E5` D3 assumed the KE backend "dual-maintains A and B entity vectors and selects by M" (`28_E5` OQ 5, written before F5 existed). `33_F5` (§7.7, D11, REQ-F5-24) instead makes an encoder change a new definition set D, with K = (ts, D) and blue/green by replica. It also says the KE "serves both generations until the web release no longer binds the old one". Y6 §9.4 X-13 asks X2 to record that F5 and F4 now specify what E5 offered. The KE replica is 94.6% full of hot data (`33_F5` N3; RK-F5-3).

INV-108 ("every dense probe uses a query vector from the probed view's model") holds on walk (e) (`58_X1` §4). The risk lies in the H1 text that plans two encodes.

## Decision

**1. One encode per execution (X1-G-31; CF-221).**
- A read set binds exactly one M (ADR-016 point 3), and therefore one `EmbeddingSpace` (CT-305) and one `QueryEncoderConfig` (CT-309).
- H1 encodes the query **once** per execution with M's encoder (CT-307). That one vector feeds exemplar kNN classification, every tier's dense generator and entity search (`36_G2` D2; REQ-B4-05).
- A dual-view release exposes only the bound M's views to the plan (INV-11, INV-154).
- **REQ-H1-05 is amended** to: "Every dense probe uses a query vector from the probed view's `(model_id, instruction_id, dims)`. A read set binds one model set, so H1 encodes once per execution."
- **REQ-H1-20 is amended:** the instruction tokens stay in `query_tokens`, and the dual-encode migration factor is deleted. DI-317's dual-encode factor is retired, which is a DI delta to ADR-054.
- `40_H1` DD-2 is superseded. A `RouterRelease` carries exemplar vectors for one space only.
- Dark reads and synthetic replays are separate executions outside the response path (REQ-X1e-10; ADR-017 point 5).
- The text of INV-108 is unchanged. Its check becomes the plan audit "one encode per execution trace, encoder = M's".

**2. A model set is complete only with its space-keyed router and fusion artifacts (X1-G-57; OQ-425; REQ-X1e-11 → MUST).**
- A model set whose encoder role is in space S must also name:
  - a `RouterRelease` (CT-218) whose exemplar vectors and kNN calibration scalars (temperature, τ_abs, τ_u) are fitted in S;
  - wherever CC fusion is enabled for any class (C1), a `FusionPolicy` (CT-228) whose α is keyed to `(S, lexical scoring version)`.
- M_A and M_B therefore differ in exactly three things: the encoder role, the `RouterRelease` and the `FusionPolicy`. Every other role (`light`, `light_ml`, `heavy`, `verify`, highlights) keeps the same digest across an embedding migration. This is what lets ADR-017 point 6 keep M_A's floor at its encoder only.
- **Gating.**
  - Both artifacts are P-class (`52_K1` D2: diff-first paired gate, ≤ 2 h).
  - They are fitted after G-T1 and gated on ADR-017's live-cut frame in space B before the M-class gate opens.
  - The M-class candidate bundle (CT-344) contains them, so the M gate measures what will serve.
  - Fitting them is tuning (Q-38 B15), not training (HD-9).
- **Enforcement.** The manifest checker refuses a structural release whose bindable M_B lacks either artifact.
  - A declared fallback is allowed only when the M gate's candidate bundle was that fallback configuration, so that the measured quality is the served quality. The fallbacks are H1's generic baseline (`40_H1` D11) and H3's RRF (`42_H3` D3).
  - The fallback is logged with its reason (INV-8).
- M_A keeps its own `RouterRelease` and `FusionPolicy` for rollback. The `28_E5` D3 runbook gains this step after G-T1. Its cost is negligible: the exemplar set is small, and α is a scalar fit.

**3. Find Similar `score` is comparable within a model set only (X1-G-64; OQ-431).**
- B1 adds this to the Find Similar contract (REQ-B1-42, C1 and deprecated): `score` is comparable within one response and across responses that share a model set. It is not comparable across model sets.
- The read-set token (CT-065) exposes `model_set_id`, so a client can detect a change. The migration window is announced (ADR-016 point 5). REQ-B1-13's determinism scope ("within one release and model set") already covers ordering.
- Calibration stays per space: a fitted per-space scalar map, which is tuning. The spec makes no cross-space normalisation promise.
- A seed vector always comes from the bound M's space:
  - read from the stored doc vectors of that space (both exist in a dual-view release; GetVector selects M's);
  - or encoded live with M's encoder on the C6 path (CT-307).
- The suppressed-seed case is X1-G-44 and is ruled elsewhere.

**4. KE entity vectors follow the request's model set (CF-096; OQ-159; Y6-X13; Y7-X18).**
- **F5's mechanism is adopted** (`33_F5` §7.7, D11, REQ-F5-24):
  - an encoder change mints a new definition set D, and K = (ts, D);
  - D+1 is built on a blue/green replica;
  - the region's KE routing pointer moves by fenced CAS with an `op_id` (INV-12).

  `28_E5` D3's in-replica dual maintenance is superseded, because two entity-vector sets do not fit in a 94.6%-full replica (RK-F5-3).
- **Binding.** A web request bound to M binds the KE version K = (ts, D(M)). D(M) is the definition set whose encoder generation equals M's space.
  - The KE's type check on `Similar` (`33_F5` F5-F11) refuses a mismatch, so a request never compares its query vector with entity vectors of another space (INV-11, INV-154).
  - The KE serves D_A and D_B until the last web binding of M_A closes at contract (ADR-017 point 7).
  - CT-207 (FC-4(d)) carries entity-vector artifact keys per space, so the web stack never re-embeds entities.
- **The match is recorded.**
  - `36_G2` D2's "one space per release serves documents, passages, entities and queries" holds **per request**: one encode feeds both stacks. This closes Y7-X18 and CF-096.
  - Y6-X13 and the KE half of Y5-X14 are recorded as matched. E5's entity-vector offer is realised by F5's blue/green, and E5's "statement recompute after support loss" by `32_F4` D11 (Y6 §9.4 X-13).
- **Dependencies.**
  - How (ts, D) is carried in CT-065 and CT-066 is CF-114, which ADR-028 rules. Whatever form it takes, the read set must carry D(M) consistently with M.
  - Warm-tier `product` entity vectors (Q-39(d)) obey the same D(M) rule. The mechanism is ADR-030's (X1-G-42; REQ-X1-05).

## Consequences

- **INV-11, INV-108 and INV-154 hold for every request across a switch.** There is one encoder and one space per execution, and the KE binds D(M). The audit is one encode per trace and one `space_id` per trace (REQ-E5-04).
- **Read GPUs.** `40_H1`'s ≈ 2.4–4 GPUs of second encodes during migrations disappear, and the dual-encode factor leaves the worksheet. This feeds ADR-019's read-pool restatement.
- **The cutover's quality step is measured, not silent.** If B's router or fusion artifacts are not ready, the cutover waits, or ships the fallback that the M gate measured.
- **One more P-class gate per migration** (≤ 2 h). It sits in ADR-017's gate list and runs inside the T2 backfill window, so it adds no wall time.
- **Find Similar clients get a contract statement instead of a silent scale change.** Thresholds that a client persists across a model-set change are the client's risk, and the change is visible in the token.
- **The KE needs a temporary fourth replica**, priced in ADR-017. It does not need double RAM in every replica.
- **Text deltas for their owners:** `40_H1` D3, DD-2, REQ-H1-05 and REQ-H1-20 (H1); `42_H3` REQ-H3-22 (H3); `11_B1` REQ-B1-42 (B1); `28_E5` D3 (E5); CT-144 role list (E3); CT-218, CT-228 and CT-344 notes.

## Alternatives considered

- **Encoding:** (a) H1's tier-mixed reads with two encodes. Lite's 12 ms of slack cannot absorb the second encode, scores become incomparable across tiers, and `36_G2` D10 (c) and REQ-E5-04 already reject it. (b) **One encode per execution (chosen).**
- **Router and fusion:**
  - (a) Let H1 abstain and H3 fall back to RRF at cutover. This is an unmeasured quality step (X1-G-57).
  - (b) Reuse A's `RouterRelease`. A's exemplar vectors cannot be compared with B query vectors (FS-20).
  - (c) **A complete, P-gated M_B (chosen).**
- **Find Similar:**
  - (a) Normalise scores across spaces to a common calibrated scale. A fitted scalar map is tuning, but it would promise comparability on a deprecated C1 surface and need its own gate at every switch.
  - (b) Keep Find Similar on the old space after cutover. That contradicts one M per request and keeps M_A alive indefinitely.
  - (c) **Disclose per-model-set comparability (chosen).**
- **KE:**
  - (a) `28_E5`'s in-replica dual maintenance. It doubles entity-vector RAM in a 94.6%-full replica.
  - (b) A separate entity space with its own encoder. It adds a second encode for entity classes and splits migrations (`36_G2` D2 (b)).
  - (c) **F5's blue/green with D(M) binding (chosen).**

## Revisit trigger

Reopen this decision if any of the following happens:
- An off-the-shelf model pair with a documented compatible space appears, which would make a two-space read meaningful without training (HD-9).
- Find Similar leaves deprecation or C1.
- CC fusion becomes C0.
- KE RAM headroom grows enough to dual-maintain entity vectors in place.
- ADR-028 adopts a K carriage that cannot express D(M).
- A plan audit finds a trace with two encodes or two `space_id`s.
