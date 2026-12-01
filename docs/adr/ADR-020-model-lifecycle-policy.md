# ADR-020: Model lifecycle policy: the `revoked` state, the embedding-model licence policy, migration budget and cadence

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30; the licence policy and the budget and cadence record the OQ-321 and OQ-322 working defaults; ratified at G2)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-E5-13; REQ-A6-02 (test (ii) extended here); REQ-G2-14, REQ-G2-21; REQ-E3-05, REQ-E3-06, REQ-E3-08; REQ-K4-18; INV-69, INV-12, INV-5, INV-66
- **Spec:** Part VI (Data platform: the E2 register, the E3 registry, the E5 controller and repair); Part VIII (Indexing: G2 embedding spaces and the licence gate); Part XII (Cross-cutting: the K4 migration budget line)

## Context

Three lifecycle questions remain after ADR-016…ADR-019:

- **CF-093: there is no `revoked` state.** `25_E2` D5's rollback mints a new generation bound to an old digest. It then reuses, by key, any artifact that was *selected* under an earlier generation, and its lifecycle (`draft → shadow → building → serving → retired`) has no `revoked` state. A defect rollback could therefore re-adopt the defect. `28_E5` adds `revoked` (REQ-E5-13: definitions, runtimes and models; INV-69 / INV-E5-e) and makes it the containment step of a repair (`28_E5` D6). E2 has not folded it. On walk (e), INV-69 applies if B is rolled back for a defect (X1e W13).
- **OQ-321: the licence policy beyond permissive OSI licences** (operator q-candidate). `36_G2` F4 and REQ-G2-21 admit permissive OSI licences only (Apache-2.0, MIT, BSD), pending a ruling. Non-commercial licences exist among the candidates: one is CC BY-NC 4.0 (`36_G2` F4). One gated, use-restricted candidate's card was INACCESSIBLE (`36_G2` OQ 3). The design-point model and its registered challenger are both Apache-2.0 (`36_G2` F1, F3, D1). A licence change "triggers a legal review, not a runtime failure", because weights are mirrored by digest (`36_G2` FM-9). The registry's licence gate is plane-wide (`26_E3` D3; REQ-E3-05).
- **OQ-322: migration budget and cadence** (operator q-candidate). `36_G2` OQ 4 defaults to at most 2 full re-embeds a year, each ≈ $1.25M of GPU (v1 list proxy; $2.01M on price book v2), with a backfill window of ≤ 7 days. `28_E5` D5 says "at most about one per month is practical" because of the block lead time and the ≈ 8-day lifecycle. 58_X1 reads these as a budget and a capacity ceiling, not a contradiction, and leaves the ruling to the operator (X1e §6.2).

ADR-017 re-derives the lifecycle at ≈ 246 h and ≈ $1.40–1.41M at mixed rates (price book v1); worksheet v3 gives ≈ $1.32M on price book v2 (`migration_lifecycle_usd`, ADR-075). ADR-055 owns the headline convention.

## Decision

**1. Revocation is id-level, terminal and checked at every boundary (CF-093; REQ-E5-13; INV-69).**
- **What can be revoked:** a column definition digest (CT-134), a runtime descriptor (CT-143), a model digest (CT-141), an `EmbeddingSpace` (CT-305), or any combination.
  - `revoked` means "known to produce wrong or unusable outputs": a defect, a numerics bug, a licence loss (point 2) or a security fix.
  - `retired` means "superseded and still valid". Only retired, never revoked, generations are reused by a later rollback (`25_E2` D5).
- **Where it is recorded.** One revocation list holds an entry per id: id, kind, reason, `effective_at`, `op_id`. It moves forward only, by fenced CAS (INV-12).
  - E5 writes it at a repair order's containment step (CT-159; `28_E5` D6).
  - E3 writes it for runtimes and models.
  - It is replicated with the regional registry mirrors (`26_E3` D3, D11).
- **Where it is checked:**
  - (a) **Binding.** E2's binding condition gains clause (e): no id in the candidate's lineage (definition digest, runtime of its `runtime_cert_id`, model digest, space) is revoked.
  - (b) **Reuse.** A rollback never reuses by key an artifact whose lineage contains a revoked id, even one selected earlier. REQ-A6-02 test (ii) is extended: roll back to a pre-defect digest, and assert that no artifact selected under the revoked digest is bound.
  - (c) **Publication.** G5's manifest checker refuses a release that names a view produced under a revoked id.
  - (d) **Readiness.** CT-145 reports a model set that contains a revoked model or runtime as not servable, and E3 refuses calls to it (INV-58).
  - (e) **Evaluation.** K1 marks gate records whose candidate lineage contains a revoked id as void.
- **Already-served rows** under a revoked id are the repair's business. The repair order decides containment (serve until replaced, or hide), scope and materiality, and proves zero residue (`28_E5` D6). Revocation itself stops new bindings, reuse and publication.
- **Migrations.**
  - A migration rolled back for quality leaves B `retired`, and a later migration may retry it.
  - A migration rolled back for a defect in B's artifacts or runtime leaves the defective id `revoked`.
  - Neither case adds a live generation (INV-66).
- **History is never reprocessed.** Revocation acts on bindings and publication, never on observations (`28_E5` D6).

**2. Embedding-model licence policy (OQ-321 working default; G2 ratifies).**
- A self-hosted embedding model is admitted to the registry only under a **permissive OSI-approved licence** (Apache-2.0, MIT or BSD class). The licence must allow commercial use and self-hosting without field-of-use, user-count or revenue restrictions (REQ-G2-21, kept).
  - Non-commercial licences are excluded.
  - Gated or use-restricted licences are excluded at C0–C2. Admitting one would need an operator ruling for that model.
- **The gate runs first.** The registry's licence gate runs before any quality gate (`36_G2` F4; REQ-G2-14). It records the licence id and version, the evidence URL with its retrieval date, the reviewer and the date (`26_E3` D3; REQ-E3-05).
- **Re-checks.** The licence is re-checked at every registration and when each migration enters `proposed`.
- **A licence change** on a registered model triggers a legal review, not a runtime failure (`36_G2` FM-9). If the review finds that our rights are removed, the model enters `revoked` with the licence's `effective_at`. E5 then plans a **forced migration** to an admitted model that completes before that date (ADR-017 schema). Serving continues until then.
- **Scope.** OQ-321 asks about embedding models. The same registry gate and default apply to every self-hosted role: rerankers, classifiers, highlight and `verify` models. A released fine-tuned checkpoint used as is counts as off the shelf (HD-9; `22_D2` stage D) and passes the same gate.

**3. Migration budget and cadence (OQ-322 working default; G2 ratifies).**
- **Budget:** at most **2 planned full re-embeds a year** at the design point (`36_G2` OQ 4).
  - Each is ≈ $1.32M on price book v2 (≈ $1.40M at v1's mixed rates); ADR-055 sets the headline. That is ≈ $2.64M a year (`migration_annual_budget_usd`), or ≈ $0.22M a month amortised, as a planned K4 line.
  - Every full re-embed still needs operator approval at plan time, because it exceeds $150k (`55_K4` D9).
- **Window:** backfill ≤ 7 days (`36_G2` D10). The plan of record is the 4-day block, and C0 → contract is ≈ 10.3 days (ADR-017).
- **Ceiling:** at most **1 full re-embed a month** on one view family. This follows from the view-family lock (`28_E5` D5), the ≈ 10-day lifecycle and the ≤ 8-week block lead time (`26_E3` F12). It is a ceiling, not a target.
- **What does not count against the budget:**
  - query-side changes (a new `QueryEncoderConfig`, ≈ 0 GPU, one K1 gate);
  - re-derives (a new `QuantizerProfile`, ≈ 29 CPU-h plus a G3 rebuild);
  - runtime changes that pass their certificate (`36_G2` §6.8);
  - **forced migrations** after a revocation (point 1) or a licence loss (point 2). These go to the operator outside the budget.
- **What justifies a planned re-embed:** a bake-off winner that passes `36_G2` D11's selection rule. Between re-embeds, convergent repairs and predicate migrations run on lending and troughs (`28_E5` D5).

## Consequences

- **INV-69 holds end to end.** Revocation is checked at binding, reuse, publication, readiness and evaluation, so a defect rollback cannot re-adopt the defect. CT-134 (E2), CT-141 and CT-143 (E3), CT-305 (G2) and CT-159 (E5) gain the state. CT-145 and the G5 checker consume it.
- **The licence default keeps the design-point model and its challenger admissible.** It excludes known non-commercial candidates and defers gated licences to a per-model operator ruling.
- **K4 gets a planned migration line** (≈ $0.22M a month amortised on price book v2) instead of a surprise. A third planned re-embed in a year needs the operator.
- **Forced migrations are explicit.** A licence loss or a revoked runtime leads to a planned migration with a deadline, never a silent model swap (INV-58).
- **Register deltas:** CT-134's lifecycle gains `revoked` and REQ-E5-13 is folded into E2. REQ-A6-02 (ii) is extended. ADR-055 receives the annual migration budget line.

## Alternatives considered

- **Revocation:**
  - (a) No `revoked` state. Rollback reuse by key can re-adopt a defect (CF-093).
  - (b) Delete defective artifacts. This destroys lineage (INV-5) and the audit trail, and it races in-flight reads.
  - (c) Per-artifact defect flags. At 10¹¹ rows a flag write per artifact is a migration in itself, whereas the ids are few.
  - (d) **An id-level revocation list checked at each boundary (chosen).**
- **Licence:**
  - (a) **Permissive OSI only (chosen default).**
  - (b) Admit use-restricted or gated licences after legal review. This adds per-model acceptable-use obligations to a self-hosted serving plane, and the current candidates do not need it.
  - (c) Any licence. Non-commercial terms are incompatible with a paid API.
- **Budget:**
  - (a) **≤ 2 a year (chosen).**
  - (b) Monthly, the capacity ceiling. That would be ≈ $15.8M a year at ≈ $1.32M each (≈ $16.8M on v1), which is a ceiling and not a budget.
  - (c) No budget, only per-migration approval. K4 would then have no planning line, and quality-driven churn would go unbounded.

## Revisit trigger

Reopen this decision if any of the following happens:
- A bake-off shows a non-permissive or gated model with a measured gain on gated slices large enough that the operator wants to re-rule OQ-321.
- A registered model's licence changes.
- A third planned re-embed is requested within twelve months.
- The measured lifecycle cost differs by more than ±25% from ADR-055's headline.
- K1's tracked quality gap against trained models (Q-31) widens enough to justify a faster cadence.
- A revocation is found to have missed a boundary in a drill.
