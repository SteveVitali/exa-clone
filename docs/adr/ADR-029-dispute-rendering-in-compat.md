# ADR-029: Dispute rendering in `compat` (Y6 Q-E): omit a disputed single-valued field unless it leans

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-F1-10 (acceptance restated), REQ-F4-20, REQ-F4-24, REQ-F5-02; INV-8, INV-15, INV-18, INV-79, INV-92
- **Spec:** Part VII (Knowledge Engine: truth status and public schema views); Part I (product contracts: `compat` / `extended` entity payloads); Part IX (H5 entity attachment)

## Context

The notes give three rules for a single-valued property whose truth is contested:

- **`44_H5` D14 and `29_F1` D5:** "a disputed value renders its preferred value"; alternatives go to `extended`.
- **`32_F4` D6.8:** `compat` renders a disputed single-valued field only if it **leans** (P ≥ 0.6 and margin ≥ 0.2); otherwise it is omitted, and the alternatives go to `extended` (CF-107; OQ-199). This is consistent with Exa's documented "null when evidence does not support a field" (`32_F4` F2).
- **58_X1** adds that the entity-page renderer must apply the same rule (CF-107 status note; X1-G-01).

A second inconsistency sits underneath (Y6-X3, `Y6` §9.4 X-3):
- `29_F1` D5 and REQ-F1-10 define a dispute as "two preferred values at one valid time".
- Under `32_F4` D6, *preferred* means accepted with a margin ≥ 0.15, so two preferred single-valued statements cannot coexist. In F4 a dispute is `truth_status = disputed`: ≥ 2 values with P ≥ 0.25 and none accepted.
- `33_F5` §7.2 lists both forms as unknown.

`Y6` §9.1 records this as operator-question candidate Q-E, with the hedge "adopt". The W2 digest did not raise it (Q-39 named OQ-211 only, of Y6's candidates). The X2 plan therefore records the notes' working default as an ADR for G2, and Q-26 lets drafting proceed on it.

The forces:
- `compat` is a closed schema with no dispute marker (INV-18), so a rendered value there reads as a fact.
- Agents consume `compat` programmatically, so a coin-flip value is silently wrong about half the time.
- Omitting values lowers field coverage (RK-131).

## Decision

**1. One definition of a dispute.** A dispute is F4's `truth_status = disputed`: ≥ 2 values with P ≥ 0.25 and none accepted (`32_F4` D6).
- REQ-F1-10's acceptance test is restated against it.
- `29_F1` D5's "two preferred values at one valid time" is withdrawn as a definition.
- F5 maps a dispute to `unknown(reason = disputed)` (`33_F5` §7.2 lists one form, not two).

**2. A dispute *leans* when its top value has P ≥ 0.6 and a margin ≥ 0.2 over the next value** (`32_F4` D6.8; PROPOSED thresholds, fitted as configuration under Q-38's "scalar fitting = tuning").

**3. Rendering per surface.**

| Status of a single-valued field | `compat` `entities[]` and Contents by entity id | `extended` | Entity page text (ADR-026) | KE statement item in the pack (ADR-027) |
|---|---|---|---|---|
| accepted | the value | the value + `lastCorroborated` | the value with its displayable citation | yes (band 0 is eligible) |
| disputed, leaning | the leading value | the value + `disputes[{path, values[{value, confidence, citations}]}]` | the leading value, with an "other reported values" line | no (band 0 is yes-only: a dispute is unknown in F5's algebra) |
| disputed, not leaning | **omitted** | `disputes[…]` only | a **"reported values differ"** block: each value with P ≥ 0.25, its date and a displayable citation, never one bare value | no |
| unknown or below threshold | omitted | omitted (or `disputes[]` if F4 holds candidates) | omitted | no |

- The entity page is a document, not a closed schema. Showing a non-leaning dispute there as an explicitly plural block keeps the page honest and lets Answer state both values with dates (`46_I1` REQ-I1-16, `SOURCES_CONFLICT`). It never presents one value as the fact, which is the intent of the `compat` rule.
- Grounding confidence buckets follow `32_F4` D6: `high` if accepted and `P_now ≥ 0.9`; `medium` if accepted below 0.9, or a leaning dispute; `low` otherwise.
- Licence flags apply first (INV-79). A value with no displayable support is never rendered or listed, whatever its dispute status.

**4. Surface owners apply it.**
- `44_H5` D14's "A disputed value renders its preferred value" is replaced by points 2 and 3.
- The renderer applies the "Entity page text" column (`render_version` includes `dispute_rule@v`).
- The `extended` shapes `disputes[]` and `lastCorroborated` are the ones `32_F4` D6 proposes. Their wire details stay with H5 and B1 (OQ-206).

## Consequences

- **Good.**
  - `compat` never hands an agent a coin flip.
  - Every surface tells one story: `compat` is silent, `extended` and the entity page show the dispute, and Answer can present both values.
  - The dispute definition is single, so F1, F4 and F5 tests agree.
- **Bad.**
  - `compat` field coverage falls for contested predicates (RK-131). The cost is visible in `extended` and in K1's per-predicate coverage.
  - The entity page carries a second rendering form (the "values differ" block), which the renderer's golden-render tests must cover (INV-18 applies to schema views, not page text).
- If G2 overrules toward "render the preferred value", only the `compat` column changes. The `extended`, page and pack columns stand.

## Alternatives considered

- **(a) Render the preferred value (`44_H5` D14 as written).** Rejected. It silently hands agents a coin flip in a closed schema with no dispute marker (`32_F4` D6).
- **(c) Always omit disputed fields, leaning or not.** Rejected. It discards clearly leaning values, for example 0.75 against 0.2 on a person's location (`32_F4` D6).
- **Omit non-leaning disputes from the entity page too** (the literal reading of "the renderer applies the same rule"). Rejected. Answer would then have no displayable source for the conflict except scattered web pages, and the page would hide what `extended` shows.
- **A dispute marker in `compat`.** Rejected. A closed enum or schema is never widened in `compat` (INV-18).

## Revisit trigger

- G2 (or the operator, asynchronously under Q-26) rules on Q-E differently. This is a low-stakes confirmation, carried in the X2 q-candidate list.
- K1 shows `compat` coverage loss above 5 points on a C0 predicate family because of non-leaning disputes.
- Exa's documented entity behaviour on contested values is observed to differ (for example, a dispute marker appears in its public schema).
