# ADR-046: Shared collection engine and verdict vocabularies

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-I2-19 (amended here), REQ-I2-20, REQ-I1-04, REQ-I1-25, REQ-I3-07, REQ-I3-08, REQ-I3-10, REQ-I3-18; INV-127 (scope stated here), INV-15, INV-22, INV-130, INV-133
- **Spec:** Part X (agentic products: Answer, Agent, Websets); Part III (architecture: invariants and the contracts map for CT-247, CT-254, CT-260…CT-266)

## Context

I2 and I3 each designed list-building, and neither had read the other's note (Y9 §1, §4.6):

- **Two owners and two verdict vocabularies for the collection engine (Y9 X-5).**
  - I2 asks I3 to adopt CT-254 `Finding`, with the verdict `supported | contradicted | absent | cannot_verify`, and offers its verifier (OQ-275).
  - I3 defines CT-262 with the verdict `yes | no | unclear` per criterion, plus CT-260…CT-264. It assumes that I3 owns the frontier and the estimators (OQ-279).
  - I2 already maps `unclear` → `cannot_verify` (`47_I2` §5.3).
- **Three meanings of `confidence ∈ low | medium | high` (Y9 X-7).**
  - I1 derives it from calibrated NLI support (`46_I1` D8; REQ-I1-25).
  - I2 derives it from the structure of the evidence: independent sources, a primary-source match, agreement (REQ-I2-20).
  - I3's verdict confidence is a calibrated log-probability against per-slice thresholds (`48_I3` D4).

  The same enum sits on similar wire fields with three meanings.
- **INV-127's scope over Agent text (Y9 X-6).** INV-127 says that no delivered factual statement lacks a `supported` verdict. I2 checks only a sample, sized by the remaining reserve, at `minimal` and `low` (REQ-I2-19).
- **Self-consistency (CF-140).** H4 offers I2 its shuffle-and-aggregate primitive (permutation self-consistency, `43_H4` D12). I2 instead calls `LlmSelect` once per assessment, and spends the extra compute on cell-level verification rounds.
- **The Websets façade question (OQ-037).** Q-38 accepted G1 B3: Websets core at C0, as a compatibility façade over the Agent runtime (SC-009). `11_B1` §4.6 and `48_I3` D1 implement it as I4 job kinds over one collection engine.

**The fact that decides INV-127.** A grounding check is cheap. I1's Tier 2 verifier is a 0.4B NLI cross-encoder costing ≈ $0.19M a month for ≈ 9,600 pair checks/s (`46_I1` §1.3; ≈ $0.31M at price book v2's A3 rate, ADR-075). Over ≈ 2.6×10⁶ s a month that is ≈ $7.5×10⁻⁶ per pair (≈ $1.2×10⁻⁵ on v2), with ≈ 2 ms of compute for one gated sentence. Checking every sentence of a `minimal` run (≈ 20 pairs, a generous count for its short output) costs ≈ $1.5×10⁻⁴ (≈ $2.4×10⁻⁴ on v2), about 2% (≈ 3% on v2) of that effort's $0.0072 COGS cap (`47_I2` §1.2). At ≈ 2 Agent runs/s (`51_J2` §2), that is ≈ 40 pairs/s for all Agent text, ≈ 0.4% of the pair-check line.

**Items disposed here:** Y9-X5, Y9-X7, Y9-X6, CF-140, OQ-037.

Evidence class: E5, over the notes and the arithmetic above. The calibrators these definitions use are scalar fits, which Q-38 (G1 B15) rules to be configuration tuning under HD-9. ADR-060 rules that boundary across planes.

## Decision

**1. One owner for the collection engine (Y9 X-5).**
- **I3 owns the shared collection engine:**
  - the route union and its yield-weighted budget (`48_I3` D2);
  - the frontier and candidate deduplication;
  - the three-stage verification cascade (D4);
  - the yield, cost and recall estimators (D8, DD5).

  The engine is a library of I4 step types (`48_I3` D1). Its contracts are CT-260…CT-266.
- **I2 is a consumer.** Agent list-building calls the engine with a CT-260 collection spec, compiled from its `TargetTable` (CT-255). I2 keeps its own target-table assembly and its row-key ladder for output (`47_I2` §5.5).
- **I1 owns the statement-level `GroundingVerifier`** (CT-247). The engine's citation checks, and I2's grounding of output text, both call it.
- Neither I2 nor I3 builds a second frontier or a second estimator.

**2. One verdict, two projections (Y9 X-5).** The canonical verdict a verifier emits has a four-valued `basis` with I2's meanings. CT-262 gains `basis` beside the per-criterion `satisfied` value:

| Canonical `basis` (CT-254 meaning) | Criterion projection (CT-262 `satisfied`, Exa wire) | Rule |
|---|---|---|
| `supported` | `yes` | ≥ 1 validated reference (REQ-I3-09) |
| `contradicted` | `no` | the evidence states the opposite |
| `absent` | `no` | the evidence shows that the property does not hold or exist |
| `cannot_verify` | `unclear` | no decisive evidence. Never coerced to `no` or `absent` (INV-15; REQ-I3-08) |

- **The map is lossless in both directions**, because `basis` is stored. I2 reading an I3 verdict recovers `contradicted` vs `absent`. I3 reading an I2 finding projects it onto the criterion.
- **Compat** keeps `satisfied: yes | no | unclear` exactly. `basis` appears only in `extended`.
- **Membership.** INV-133 ("every criterion `yes` with ≥ 1 validated reference") reads the projection.

**3. One meaning of `confidence` (Y9 X-7).** On every wire field that carries `low | medium | high` (Answer and Search `grounding[].confidence`, Agent `output.grounding`, Websets verdict confidence in `extended`), the value is a **band of a calibrated probability that the value is correct, given its cited evidence**:
- `high` ≥ 0.9;
- `medium` ≥ 0.7;
- `low` otherwise, or null.

K1 calibrates per slice. Each surface keeps its own *estimator* and documents it, and the meaning is shared:
- **I1:** calibrated NLI support (REQ-I1-25, unchanged).
- **I2:** evidence-structure features mapped through a calibrator. REQ-I2-20's rule stays as a **ceiling**: a value without ≥ 2 independent sources (by registrable domain and content cluster) or a primary-source match cannot reach `high`.
- **I3:** the verifier's calibrated log-probability (`48_I3` D4).

**The one exception** is an *estimate*, not a value. `recall` confidence is about the population estimate, and keeps its method-capped rule: capture–recapture is a lower bound at ≤ `medium` (REQ-I3-18; INV-22).

The fidelity matrix records the semantics as a compatible delta against Exa's "model-reported" wording (`46_I1` D8).

**4. INV-127's scope: every surface, every effort (Y9 X-6).**
- **Where it applies:** every surface that delivers factual text:
  - Answer;
  - Search `outputSchema` and the deep-tier final synthesis;
  - Agent `output.text` at **every** effort;
  - Monitor compose.

  Structured Agent cells are covered by INV-130.
- **REQ-I2-19 is amended** from "all sentences at medium+, a reserve-sized sample below" to "all factual sentences at every effort, through I1's Tier 0–2 cascade". The Tier 3 judge stays reserved for `pro`/`research` Answer, and for Agent `high` and above at I2's discretion.
- **What happens to a sentence that fails** is unchanged: it is re-cited, rewritten once, or removed (`47_I2` §5.6; `46_I1` D4).
- **Cost:** as in the Context, about 2% of `minimal`'s COGS cap and less at every higher effort, inside each effort's finish-reserve headroom.

**5. Self-consistency (CF-140): no contract change.**
- H4's shuffle-and-aggregate primitive (`43_H4` D12) stays available to every caller.
- I2 keeps one `LlmSelect` per assessment, and spends its extra compute on cell-level verification rounds.
- I3 may use the primitive at Stage 2 escalation if a K1 slice shows a gain.
- CF-140 closes with no contract change.

**6. The Websets façade (OQ-037: closed against Q-38, G1 B3).**
- Websets keep their compat wire contract. Every search, enrichment, import and monitor run executes as its own I4 job kind, with its own controller, over the shared collection engine of point 1 (`48_I3` D1; `11_B1` §4.6).
- "Façade over the Agent runtime" means one durable runtime (I4) and one engine. It does not mean translating a Webset into Agent runs.
- Agent list-building and Websets share the verifier and the engine, and they differ in their controllers and their wire.

## Consequences

**Good.**
- One engine and one estimator set for list-building, with one owner. K1 calibrates one cascade, not two.
- I2 and I3 can read each other's verdicts without loss. `unclear` never collapses into `no` (INV-15).
- One meaning of `confidence` for clients, testable by one K1 calibration report per surface.
- INV-127 holds as stated, with no effort-level carve-out, at about 2% of the cheapest effort's COGS cap.

**Costs and risks.**
- CT-262 gains a field (`basis`), and I3's verifier must emit `absent` vs `contradicted` rather than a bare `no`. That is one more output category to calibrate per slice.
- I2's REQ-I2-20 evidence rules become a ceiling over a calibrator, rather than the definition itself. I2's acceptance test (a syndicated copy never reaches `high`) is unchanged.
- I3 owning the frontier ties I2's list-building releases to I3's engine versions. Controller-version pinning per job (REQ-I4-34) contains this.

**Hand-offs.** ADR-066 takes the names "verify" (Y9 X-2, CF-149) and "statement" (CF-150). ADR-060 takes the calibrator boundary under HD-9.

## Alternatives considered

- **I2 owns the engine.** I2 has no frontier or estimators designed for Websets' streaming, target-count semantics.
- **Two engines.** It duplicates budgets, cascades and calibration (Y9 X-5).
- **Adopt I2's four-valued verdict on the compat wire.** It violates INV-18. Exa's `satisfied` enum is exact.
- **Keep three-valued verdicts internally.** `contradicted` and `absent` merge, and I2 cannot recover the distinction (`47_I2` F1: cannot-verify vs absent).
- **Let each surface define `confidence` freely, and document it.** The same enum would mean different things to the same client across two calls.
- **One estimator for all surfaces.** I2's evidence structure and I3's verifier scores measure different things, and forcing one estimator loses information.
- **Scope INV-127 to synchronous synthesis.** It leaves unverified Agent text at the cheapest efforts, the ones most likely to be wrong, to save ≈ $10⁻⁴ a run (≈ $2×10⁻⁴ on price book v2).
- **Make shuffle-and-aggregate mandatory.** It adds model calls without a measured gain (CF-140).

## Revisit trigger

- K1 shows that the `absent` vs `contradicted` split is not separable at the policy's precision targets on some slice. Collapse that slice's `basis` to `no` with a disclosed reason.
- A K1 calibration report shows that one surface's `high` band is miscalibrated by more than 5 points against the shared definition.
- The Tier 2 verifier's cost per pair grows by more than 10×, which would put a full check at ≈ 20% of `minimal`'s COGS cap. Or Agent run volume grows by more than 25×, which would make Agent text ≈ 10% of the pair-check GPU line. Re-check INV-127's cost basis.
- The operator revisits Q-38 B3, for example by moving Websets to C1, or by separating the engines.
