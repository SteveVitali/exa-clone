# ADR-070: Invariant register v2: ratify every candidate, merge two duplicate pairs, add two invariants, and fix the cross-cluster texts of INV-2 and INV-164

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2 (consolidation)
- **Requirement ids:** REQ-X2-80, REQ-X2-81; REQ-A6-13 (scoped by ADR-022 §3); X2 ledger row ("confirm the INV-* invariants hold end to end")
- **Spec:** Part III (invariants); `docs/design/59_X2_contract-reconciliation.md` §4

## Context

**Reconciles:** the end-to-end verdicts that the nine cluster files return for INV-1…INV-191; the walker refinements in `58_X1` (Register deltas → Invariants: inv-x1-a, inv-x1d-b, inv-x1d-c, the INV-24 rider, INV-65, INV-133, INV-135, INV-138, INV-161, INV-164); the two invariants `removal-compliance` proposed "for the coordinator to number"; and the text hand-offs that one cluster asked another to record. Consolidator decision: no cluster listed it as an additional ADR.

Merging the nine invariant tables found (E5):

1. **Every INV id is checked exactly once.** No invariant fails end to end except INV-191, which fails today (`frame-capacity-cost` §4: K4's ≈ $8.68M is synthesis arithmetic outside the worksheet) and holds once ADR-054 and ADR-055 land. 91 hold as written (by walk or by mechanism); 99 hold once a named ADR lands.
2. **Two candidate pairs state one property under two ids.**
   - INV-58 (`26_E3`: "the gateway executes exactly the named model on a certified runtime, or fails loudly") and INV-140 (`45_I4`: "fallback only inside the declared equivalence set, recorded"). Both are titled "No silent model substitution". `model-migration` ratified INV-58 and `agentic-shell` ratified INV-140, each without seeing the other. Read literally, they conflict: one forbids any fallback, and the other permits a declared one.
   - INV-180 and INV-182. ADR-048 §7 already combines them.
3. **Two hand-offs were not recorded by the receiving owner.**
   - `ke-internal` §3.5 asked the INV-2 owner (`dataflow-index-publication`) to carry ADR-022 §3's scope for entity-resolution and truth tables. ADR-011 §1 ratified only INV-2's key clause.
   - `model-migration` §3 proposed INV-164's text under structural releases (Rule T). `dataflow-index-publication` §4 defers the risk to ADR-016 but records no text.
4. **Two invariants are proposed without ids** (`removal-compliance`, Register deltas): the lift companion (walker inv-x1d-c, which `58_X1` filed against INV-29 and INV-4), and the usage-preference rule that ADR-050 §3 enforces.

## Decision

1. **Ratify every candidate.** Each row whose status is `candidate` becomes `proposed (X2-confirmed end to end)`, with the cluster's evidence cell. That covers INV-19…INV-191, except the two merged rows below, and includes INV-114, whose status lacked "X2 to ratify". The rows already `proposed` or `refined` (INV-1…INV-18) are marked "X2-confirmed". G2 ratifies the set with the ADRs (Q-26).
2. **INV-58 v2 absorbs INV-140** (reject INV-140 as a separate row; its status becomes "merged into INV-58 (b) (ADR-070)"):

   > **INV-58. No silent model substitution.**
   > - (a) **Model-serving plane** (CT-016): the gateway executes exactly the named model on a runtime with a valid certificate, or refuses with a typed code. A revoked model is refused (ADR-020 §1).
   > - (b) **LLM gateway** (CT-275): a substitution happens only inside the declared, K1-gated equivalence set of the model-class routing policy. It is recorded per step and disclosed in `extended` (CT-251 `MODEL_FALLBACK`; `fallbacks{count, classes}` on jobs; ADR-045 §4). It never leaves that set.
   > - (c) A serving fallback configuration (H1's generic baseline, H3's RRF) is a declared configuration that the M gate measured, not a substitution (ADR-018 §2).

   Enforced by CT-016 refusal codes, runtime descriptors (CT-143), CT-275 and ADR-045 §4. Tests: `26_E3`'s uncertified-runtime refusal; REQ-I4-19.
3. **INV-182 → "merged into INV-180 (ADR-048)".** INV-180 takes ADR-048 §7's combined text. This records ADR-048 and adds nothing to it.
4. **INV-2 v2** joins ADR-011 §1 and ADR-022 §3:

   > **INV-2. Versioned, idempotent derivation.** `artifact_key = H(definition digest, identities of the immediate input values read, H(declared context))`. An input identity is the value's own artifact key or payload digest, never `obs_id`. At most one output per key is ever selected, and replays and duplicate executions reuse it. Each derived table's logical content is a function of (inputs ≤ cut, active definitions) only, the same under every legal schedule. **For entity-resolution and truth tables the last clause is scoped:** effects are exactly once; the logical state at each KE base promotion is identical under every legal schedule; and between promotions, live clustering may differ from the batch result at the same cut by at most the gated incremental-vs-batch disagreement (≤ 0.5% of mentions, PROPOSED).

5. **INV-164 v2** adopts `model-migration`'s text with ADR-016's Rule T:

   > **INV-164. Bounded residency window.** Every release newer than (newest − 15 min) is servable, **for every model set that a request admitted in that window may be bound to**, on ≥ h_min(r) in-sync replicas holding that set's views, in every shard group it covers. Outside a model-set transition this is every in-sync replica, as before.

   ADR-034's binding predicate is its serving-side form. The two ADRs are ratified together (X2 plan §4 item 4).
6. **Two new invariants** (provisional ids INV-192 and INV-193; the coordinator assigns the final ids):
   - **INV-192. Lift restores reachability.** A lifted suppression restores the URL's reachability, through `lifted → admitted` and a `suppression_lift` recrawl, within the basis's `lift_refetch_deadline`. A later add at a higher deny epoch re-suppresses (ADR-050 §2; walker inv-x1d-c). It is INV-29's and INV-4's companion, filed separately because neither text can carry it.
   - **INV-193. AI-use reservation.** A page whose recorded usage preference reserves AI use (`ai-use=n`) is never an input to a generative stage (Answer, summaries, research, enrichment) or to KE claim extraction, and it stays eligible for Search with links and highlights (ADR-050 §3; CT-337).
7. **Other text amendments are the owning ADR's,** and the register takes them as stated: INV-1 (ADR-001 D6), INV-6 and INV-146 (ADR-043), INV-7 (ADR-059 §7), INV-11 (ADR-015 §2), INV-15 v2 (ADR-038, with `ke-boundary`'s concurrence), INV-20 v2 and INV-109 v2 (ADR-038), INV-24 rider (ADR-009, ADR-010), INV-28 (ADR-004 D2), INV-40 (ADR-002), INV-45 (ADR-009), INV-50 and INV-116 (ADR-035, ADR-027), INV-65 and INV-161 (ADR-016), INV-81 (ADR-023), INV-91 (ADR-051 §2), INV-127 (ADR-046), INV-133 and INV-135 (ADR-044), INV-136 (ADR-051 §5), INV-165 (ADR-004 D1) and INV-167 (ADR-003). INV-4's frozen text is unchanged (Q-38 C6). The inv-x1-a mechanism refinement goes into its enforcement cell (ADR-049).
8. **INV-191's status** reads "fails today; holds once ADR-054's worksheet v2 pins the price-book version (ADR-055)".

## Consequences

- The register gains one statement per property. The glossary lint (ADR-066) no longer meets two invariants with one name.
- The LLM gateway's declared fallback and the model plane's refusal rule are visibly different scopes of one guarantee, so a reviewer cannot read either one as a contradiction of the other.
- The ER and truth planes get a schedule-independence guarantee they can meet. Without the scope clause, INV-2 as written would fail on the live clustering that `31_F3` deliberately lets depend on arrival order.
- INV-164 becomes true during a T2 per-replica swap (X1-G-27), at the price of ADR-016's surge groups.
- Two new rows, each with its enforcing ADR and an acceptance fixture (REQ-X1d-03; REQ-X2-63, formerly REQ-X2-RC-05).

## Alternatives considered

- **Keep INV-58 and INV-140 as two rows.** Rejected: one name for two texts that read as contradictory, which is exactly what ADR-066's homonym lint forbids.
- **Fold INV-192 into INV-29.** Rejected: INV-29 bounds staleness of served documents, and a lifted URL is not served. It would need a second population clause.
- **Leave INV-2's scope to REQ-A6-13 alone.** Rejected: the invariant is what the X4 harness asserts, and an unscoped invariant would make that harness fail by design.

## Revisit trigger

- K1 measures the incremental-vs-batch ER disagreement above 0.5% (INV-2's scope bound).
- A model-class equivalence set is ever used outside a K1 gate (INV-58 (b)).
- `ai-use` semantics change in the C3 mapping (CT-337), or the product treats AI-use reservations as search exclusions (OQ-376, re-based by ADR-074), which would move INV-193's boundary.
