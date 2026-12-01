# ADR-066: One glossary with a lint: homonyms (projection, window, statement, KE claim, attempt, held, verify) and shared worksheet names

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-076 (Q-44, review-gate amendments)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-B2-01, REQ-B2-02; Q-38 (G1 B2, brand-neutral names with Exa aliases); INV-23
- **Spec:** App. D (glossary); Part 0 (how to read: qualified terms); Part III (contracts map field names); App. H (worksheet ids)

## Context

**Reconciles:** CF-121, CF-134, CF-150, X1-G-39 (facet of CF-150), CF-151, CF-226 (= X1-G-40), Y9-X17, Y9-X2, CF-149. Cluster `frame-capacity-cost`. It runs after the naming ADRs have fixed their terms: ADR-008 (`doc_key`), ADR-021 (KE populations), ADR-027 (link roles), ADR-040 (key states) and ADR-045 (job identities).

The glossary register (`docs/research/registers/glossary.md`, which becomes App. D) was folded note by note. These terms have more than one sense:

- **projection** (CF-121) has three senses. In `21_D1` it is a versioned, hashed view of the IR. In `29_F1` it is a rebuildable, watermarked index built from KE tables. In `40_H1` it is the lexical or dense form of a query.
- **window** (CF-134) is the fused prefix admitted to the light reranker in `42_H3`, and a contiguous run of passage units in `44_H5`.
- **statement** (CF-150) is the entity-level group of claims with one value in the KE, and a sentence of synthesis output in `46_I1`. A third sense comes from X1-G-39: "KE claim" in `12_B4`, `42_H3`, `43_H4` and `44_H5` denotes an F1 *statement* (CT-170) at `K_R`, not a per-source claim (CT-167).
- **attempt** (CF-151) is a network try in `18_C4`, and one dispatch of a job step in `45_I4`.
- **held** (CF-226, X1-G-40) is an *active* reservation in J1's `Reservation.state ∈ held, settled, released`. In I4's ledger kinds (`pending | posted | voided | held`; INV-139) it is an uncertain attempt's COGS frozen until reconciliation.
- **verify** (Y9-X2) has four senses: E5's migration state; I1's read-pool `verify` role (a 0.4B NLI cross-encoder); I4's self-hosted `verify-small` lane (an 8B LLM, Websets Stage 1); and I2's `verifier` role and I3's Stage 2 (LLM classes routed by the gateway).
- **Worksheet names collide** (CF-149). `46_I1` and `45_I4` both propose `verify_model_params` and `verify_mfu`, for different workloads: 4×10⁸ / 0.25 for Answer's NLI and 8×10⁹ / 0.30 for the bulk job lane.

## Decision

1. **Qualified names.** The bare word is not used in normative text (REQs, contract fields, INVs) where a homonym exists.

   | Bare term | Qualified terms (owner) | Notes |
   |---|---|---|
   | projection | **IR projection** (`21_D1`); **KE projection** (`29_F1`); **query projection (lexical / dense)** (`40_H1`) | "current-value projection" stays as registered (a KE projection) |
   | window | **fusion window W** (`42_H3`); **passage window** (`44_H5`) | MVCC window, focus window, hold window, call window and Monitor window are already qualified |
   | statement | **KE statement** (`29_F1`; worksheet `ke_statements`, ADR-021); **synthesis statement** (`46_I1`) | — |
   | KE claim (as used in B4/H3/H4/H5) | **KE statement item**: a result or ContextPack item carrying one KE statement read at `K_R` | "claim" means only the per-source claim (CT-167; worksheet `ke_claim_rows`, ADR-021) |
   | attempt | **fetch attempt** (`18_C4`); **job attempt** (`45_I4`) | "uncertain attempt" and "orphan attempt" are job attempts |
   | held | Reservation states on CT-271: **`pending → posted \| voided`**; **`held`** only for an uncertain job attempt's COGS reservation (`45_I4`, INV-139) | J1's `held, settled, released` becomes `pending, posted, voided`; J1 reads totals only |
   | verify | **migration verify** (E5 state); **`verify-nli`** (I1 read-pool model role on CT-016); **`screen-small`** (I4 self-hosted job-lane class, Websets Stage 1, on CT-016/CT-275); **`verify-large`** (gateway class for I3 Stage 2 and the ER escalation band, class M per ADR-055); **verifier role** (I2, mapped to a gateway class per effort profile) | `extract-small` is unchanged |

2. **Worksheet names (CF-149).** These are renamed per role, following CT-064's rename rule (a removed id is renamed with a note): `verify_model_params` / `verify_mfu` (I1) → `verify_nli_params` / `verify_nli_mfu`; and (I4) → `screen_small_params` / `screen_small_mfu`. `verify_small_usd_per_mtok` and `verify_large_usd_per_mtok` are retired by ADR-055, which prices them from the price book.
3. **One glossary, a lint, and the spec build.**
   - **The glossary.** The glossary register is the only glossary, and it becomes App. D. Every homonym row names its qualified siblings and its CF id.
   - **The lint**, run at spec build (Q-16), checks three things. (a) A homonym's bare form in normative text fails. (b) Every worksheet id is unique and maps to exactly one glossary population or unit (INV-23). (c) A register delta whose term collides with an existing term opens a CF row instead of being folded silently.
   - **Exa aliases.** Exa names remain input aliases of our brand-neutral names (Q-38 B2), for example ACU → compute unit (ADR-055).
4. **Language-neutral.** The lint is specified as rules over the glossary and spec sources. The tool is X3's choice (Q-7).

## Consequences

- A reader of Part III or a REQ never meets a bare homonym. Walk (b)'s "KE claim" ambiguity and walk (c)'s `held` mismatch cannot recur in normative text.
- Some contract fields and worksheet ids are renamed (CT-271 states; CT-016/CT-275 classes; four worksheet ids). Frozen notes keep the old words, and App. D maps them.
- The lint adds a build step, and its false positives (a bare word in prose) are allowed in reference-product notes, which are non-normative.

## Alternatives considered

- **Rename one sense of each homonym everywhere, notes included.** Rejected: notes are frozen (CONVENTIONS), so qualifying in normative text and mapping in App. D is the only edit-free path.
- **Keep homonyms and rely on context.** Rejected: X1 found real cross-plane misreadings (X1-G-39, X1-G-40) caused by exactly that.
- **`answer_verify_*` / `job_verify_*` for the worksheet (CF-149's proposal).** Rejected in favour of role-aligned names, so that one role has one name across CT-016, the gateway and the worksheet.

## Revisit trigger

- A new homonym is detected by the lint.
- A naming ADR renames a term after this ADR.
- The lint fails builds on the same term in two consecutive releases, which is a sign that the qualified names do not work in practice.
