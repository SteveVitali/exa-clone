# ADR-051: Corrections contract (58_X1 DC-6)

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1d-02, REQ-X1d-08, REQ-X1d-09, REQ-X1d-01 (owned by ADR-031), REQ-K3-01; INV-91, INV-72, INV-136, INV-5, INV-15
- **Spec:** Part VII (Knowledge Engine: F1 basis vocabulary, F2 erratum signal, F4 truth rules); Part X (I3 Monitors re-delivery; I4 stored outputs); Part XII (K3 intake)

## Context

The correction walk has no contract of its own. It rides the ordinary change path (58_X1d Verdict 1). Walk d found five gaps on it (58_X1 §3.5 DC-6):

- **A cosmetic correction may never reach the KE** (X1-G-17; CF-216). This one is decided by ADR-031, on ADR-009's materiality vocabulary. This ADR depends on it but does not own it.
- **An erratum looks like a real-world change** (X1-G-18 = OQ-400). If a source retracts v_old and asserts v_new, F4's `temporal_state` rule (`32_F4` D5) keeps v_old as a `normal` historical statement with an `INFERRED_TRANSITION` interval. As-of reads, `extended` history and Agent Monitors history then assert a fact that was never true. OQ-166 covers retractions, and this is the erratum case it leaves open.
- **No value-correction intake exists** (X1-G-19 = OQ-401). `31_F3` D11's owner-correction queue yields identity locks only. F4 has no human value outcome, K3 has no correction basis, and no contract carries the request. CT-377 was registered without a scope. Its data-subject half is OQ-196.
- **A structural copy group's vote is unspecified after the origin corrects** (X1-G-46 = OQ-415). D3 cluster members join the origin's group (`32_F4` D2(i)), so the origin's uncorrected copies keep witnessing v_old inside the same group.
- **`redeliverMaterialUpdates` never re-delivers a corrected article** (X1-G-47 = OQ-416). It keys on `last_material_release`, which a cosmetic correction never moves (`48_I3` D12).

Separately, E5 asks whether corrections propagate into tenants' stored outputs (OQ-158; `28_E5` OQ 4). Its hedge is "enumerate, never rewrite", and walk d met that on stored outputs.

## Decision

### 1. The change path carries small edits

**Precondition (not owned here).** ADR-031 makes F2's block-level gate run on every FC-1 upsert whose text artifact changed, including the cosmetic class (REQ-X1d-01). ADR-009 fixes the materiality vocabulary. Everything below assumes both.

### 2. Erratum ≠ change (X1-G-18; OQ-400)

**Rule.** F4 classifies a same-source replacement as an **erratum** when F2 reports that one `source_key` retracted v_old and asserted v_new for one slot within one block lineage, **and** one of these holds:
- **(i) explicit correction signal.** The source carries a correction for that block: schema.org `correction` or `CorrectionComment` markup, or a correction notice that F2 detects in the block. F2 emits `erratum_signal`.
- **(ii) time-invariant predicate.** The slot's predicate is `temporal = invariant` in F1's predicate registry (for example a founding date or a birth date), so it cannot "change".
- **(iii) typo distance.** A string-valued slot whose normalised values differ by at most 2 characters (PROPOSED; F6 audits its precision).

**Effect.**
- v_old from that source gets `rank = deprecated` with `rule = correction`: CT-191 gains that rule value, and F1 adds `correction` to the basis vocabulary.
- That source contributes no inferred historical interval for v_old (INV-x1d-b, refining INV-91).
- Otherwise, F4's `temporal_state` rule applies unchanged.
- For a time-varying predicate with no signal, an in-place replacement remains a transition. That is the conservative reading, because it never deletes a real change.

**As-of semantics in the erratum window** (adopting X1d OQ 4):
- transaction-time reads before the correction's commit return v_old, as recorded;
- valid-time reads at the current transaction time return v_new or `unknown`, never v_old;
- `extended` history shows v_old only as a deprecated, corrected assertion, never as a past truth.

### 3. Copy-group voting after a correction (X1-G-46; OQ-415)

Inside a structural copy group (`32_F4` D2; group definition per ADR-023), the group votes with **its origin's latest version**.
- A member whose content copies an older origin version gets no separate vote.
- A member counts independently only if its own latest observation is newer than the origin's correction and it asserts a value on its own (it is no longer a near-duplicate member).
- An uncorrected mirror therefore cannot keep v_old alive.

### 4. Value-correction intake (X1-G-19; OQ-401; CT-377)

- **Channel.** At C0 this is an internal channel run by K3's intake adapters. It covers entity-owner reports from `31_F3` D11's queue and requests taken by the owner console.
- **Record.** `CorrectionRequest` (CT-377) = `{request_id, channel, entity_id?, slot?, urls[], evidence_refs, requester_ref (sealed)}`. It is idempotent on `request_id` (X1d contracts).
- **Outcomes, and only these:**
  - a `RecrawlRequest` (CT-086, reason `correction_report`, priority class) for each named source;
  - an F4 review item on the slot.
- **No editorial value write.** No outcome writes a statement value without new evidence (an observation). A reviewer may set F3 identity locks, as today.
- **Data-subject requests.** For a verified data subject asserting that a personal-data value is inaccurate (OQ-196; a product-policy path after ADR-074 withdrew the GDPR Art. 16 basis. The CCPA right to correct concerns personal information, which excludes publicly available information), the reviewer may also route the request to the erasure/objection path with **claim scope**. CT-071's existing `claim` scope applies, with basis `erasure:objection`. The KE then stops asserting the contested value. It never asserts the requester's value without evidence.
- **Public surface.** A public correction surface is `extended`, at C1 or later.
- **G2.** This scope is a working default for G2 (58_X1 q-candidate 2: Exa documents no correction channel, status UNKNOWN).

### 5. Material-update re-delivery (X1-G-47; OQ-416)

- **The key.** `redeliverMaterialUpdates` re-admits a seen document when its `content_key` has changed since the delivered version **and** the change passes the story-novelty check (REQ-X1d-09). D3's material class is no longer the key.
- **Defaults.** The default stays off (Exa-exact: seen pages are dropped, `48_I3` D12). With the option off, nothing is re-delivered.
- **Dependency.** The per-document release stamps come from CT-268's producer, which ADR-015 assigns. This rule needs the `content_key` stamp beside `last_material_release`.

### 6. Propagation into tenant outputs (OQ-158)

- **Corrections never rewrite stored job outputs.** Outputs are point-in-time with their read tokens (`11_B1` D9; `28_E5` D6 step 8).
- **Enumeration.** Affected items are enumerable through the I4 citation index (CT-376, ADR-049) for support and audit.
- **Monitors** re-deliver only under point 5.
- **Websets items** refresh only on an explicit re-run or enrichment refresh.
- **Removal differs.** A removal *does* reach stored outputs, by redaction (ADR-049 §5). A correction is not a removal.

## Consequences

**Good:**
- A two-token fix reaches the KE (through ADR-031).
- An erratum does not manufacture history.
- Mirrors do not outvote their corrected origin.
- Owners have a channel whose outcomes cannot be abused to write values.
- Opt-in Monitor subscribers receive corrections.

**Bad:**
- F2 gains an erratum signal, F1 a `temporal` attribute on predicates, and CT-191 a rule value.
- The typo-distance rule (iii) can misread a real rename that happens to be a short edit. F6 audits it, and it can be disabled by policy version.
- Stored outputs keep the old value until the tenant re-runs.

**Dependencies:**
- ADR-009 (materiality);
- ADR-031 (the FC-1 emission predicate);
- ADR-023 (copy-group definition);
- ADR-015 (the CT-268 producer);
- ADR-049 (CT-376).

## Alternatives considered

- **Keep F4's `temporal_state` rule for every same-source replacement.** Rejected: it invents history for errata (X1-G-18).
- **Treat every same-source replacement as an erratum.** Rejected: it erases real-world changes seen through in-place page edits, such as an officer change.
- **An editorial value-write outcome for owner reports.** Rejected: it turns the channel into an unreviewed write path, and it breaks attribution (INV-5). Values change only with evidence.
- **Rewrite stored outputs on correction.** Rejected: outputs are point-in-time artefacts bound to read tokens. A rewrite would break reproducibility and metering.
- **Key re-delivery on D3's material class.** Rejected: a cosmetic correction never moves it (X1-G-47).

## Revisit trigger

Reopen this decision if any of the following happens:
- F6's audit finds erratum precision below the truth-policy floor, or recall below it on the correction fixtures.
- G2 rules on the correction channel's scope (OQ-401) or on data-subject rectification (OQ-196).
- Exa documents a correction channel (a Q-20 delta round).
- ADR-031 declines to run the block gate on cosmetic upserts.
