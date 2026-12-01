# exa-clone — decomposition hand-off

Frozen at ratification (ledger row O7; §Q Q-46 … Q-49). This file is the committed record of how to decompose the
canonical spec. It is written once and never edited; a later re-planning round runs `decompose-spec mode=extend`
and records its own decisions under `docs/build/planning/`. The one exception is the public edition, which updated
it for the material it omits (spec §0.2.1) and for the operator's two public-edition rulings, Q-50 and Q-51
(ADR-081); no requirement id changed.

## 1. The invocation

In a fresh session at the repo root:

```
decompose-spec spec=docs/exa-clone-spec.md build_name=exa-clone dispatch_target=subagent granularity=balanced tail=full sequence_prefix=true tickets_dir=docs/tickets
```

These are the parameters of spec §XV.10 item 8, with the reasons it gives (`61_X4` D12):

- **`dispatch_target=subagent`** sets a hard context ceiling, so each ticket loads only its slice of the spec.
- **`granularity=balanced`** is the default. `coarse` is allowed for S0-F and S0-G only, never for S0-A. S0 stays one stage (Q-44(e)).
- **`tail=full`** is needed because the REC rows read live state between the three rounds.
- **`tickets_dir=docs/tickets`** puts the build in committed mode, with build memory under `docs/build/`.

Set the manifest's `req_id_pattern:` to `REQ-[A-Z][A-Z0-9]*[a-z]?-[0-9]+` (§0.2). It matches every requirement id. It deliberately does not match the X2 cluster-local aliases (`REQ-X2AS-nn`, `REQ-X2MM-nn`, `REQ-X2SR-nn`), which are not requirements (§0.3 row 4).

## 2. What the decomposer reads

- **The spec:** `docs/exa-clone-spec.md`, status `canonical`, built from `docs/spec_src/` by `docs/spec_src/BUILD.sh`.
  - Part 0 explains how to read the spec (§0.1.2, "How `decompose-spec` treats this document").
  - Part XV is the build ladder, and §XV.10 is the decomposer's brief. The spec ends at Part XV and the appendices.
  - **Skip** every blockquote whose first line begins `> **Reference product**` (the non-normative, dated comparison with the reference product that closes each subsystem section, item 13), and Appendix F (§0.1.2; §XV.10 item 12).
  - It holds 1,704 requirement ids: 1,638 live and 66 withdrawn. A withdrawn id is reserved and is never defined or ticketed. The public edition withdrew 51 of them, all `stage: spec`, whose subject is omitted material (§0.2.1).
- **The digest:** `docs/exa-clone-spec-digest.md`. It is an orientation aid only and is never a source of requirements.
- **Decisions:** `docs/adr/` holds ADR-001 to ADR-081, all Accepted except ADR-067, which is withdrawn in the public edition. Appendix B lists them with the §Q rulings (Q-1 to Q-51).
- **Research index:** Appendix C of the spec lists every note under `docs/research/` and `docs/design/`, and the registers are in `docs/research/registers/`.
- **Outline trace:** `docs/OUTLINE_TRACE.md`.
- **Numbers:** Appendix H, worksheet v4 on price book v2 (GCP). Source: `docs/design/capacity/`.
- **Review record:** Appendix E.
  - §E.1–§E.4 cover round 1 and §E.5 covers round 2.
  - §E.6 covers round 3, the ratification apply.
  - Every finding is dispositioned. Each item deferred past ratification names an open-question id, a K2 drill or a build-time measurement (§E.5.4, §E.6).

## 3. Binding constraints for every ticket

Each ticket inherits these constraints, and none of them is reopened at ticket time. Reopening one needs a §Q ruling.

- **Cross-cutting invariants for the manifest:** spec §XV.10 item 6 lists them: INV-1 to INV-18, INV-23 and INV-194 to INV-203; REQ-B1-59 (tier order, and no NG tickets); Q-7; Q-37; HD-9. The invariants the ratification refined (INV-18, INV-116 and INV-186, per ADR-080; INV-186 as narrowed by ADR-081 item 1) carry their ratified text.
- **Fidelity (Q-5, as amended by Q-21; Q-44, Q-46(b)):**
  - Exa's public contracts are the target. `compat` matches the reference except where an ADR records a safety or correctness reason (§I.7 lists every kept divergence with its reason, `76_X14`).
  - Component internals come from first principles; Exa mechanisms are compared alternatives, never requirements.
- **Brand neutrality:** the clone emits brand-neutral names and accepts Exa-named inputs as aliases. `<P>` in a header or field name stands for the product prefix (§0.3).
- **Stack (Q-7, X3):** only the technologies in Part XIV. The reference cloud is GCP, with us-central1 as home and us-east4 as the second region (Q-43(a), ADR-074, ADR-075).
- **Out of scope:**
  - no EU region, residency, pinning or EU-law requirement (Q-43(c), REQ-X7-04);
  - no model training (HD-9: models are versioned, pluggable, off-the-shelf artifacts);
  - everything in §XV.10 item 7.
- **Scale (Q-23):** the design point is Exa scale, with separate populations (REQ-A7-05). A build stage proves mechanisms at its own stage scale. Procuring design-point capacity is a business action (HP-11), not a ticket.
- **Tenant-private corpora (Q-33, Q-46(e)–(h), Q-47, Q-50):**
  - C3 at stage S7 (§XI.3).
  - A tenant's own delete hides its content at once and purges every copy and the corpus key within 24 h, whatever §512(g) put-back, voluntary or policy hold exists. The one exception is a copy under a legal preservation obligation (a court order or other legal process; 18 U.S.C. §2258A(h), which covers the sealed preservation capture of REQ-K3-20, or §2703(f); a litigation hold the operator must keep): it is moved to the sealed legal-records store and re-encrypted under that store's key before the corpus key is destroyed, never served, and destroyed when the obligation ends (Q-50, which replaces Q-48; ADR-081 item 1). Counsel review stays open in OQ-497 (RK-312, mitigated by Q-50).
- **Public readiness (Q-37, Q-10):**
  - no third-party content beyond what the cited sources allow;
  - no secrets and no local absolute paths;
  - no personal data.
- **Secrets (Q-12):**
  - The Exa API key is never placed in a ticket, a fixture, a log or a commit.
  - Tickets do not call the reference API. REQ-X8-1's checks, REQ-A8-17's comparison, REQ-G4-03 and MG-S0 item 10 run against the reference's recorded documentation; a call to the live reference API needs the reference provider's written permission as well as an operator grant (Q-51; ADR-081 item 2; ADR-062), and no result of such a call is committed to this repository.
- **Shared-decision owners (§XV.10 item 2):**
  - S0-A owns every id, hash, clock, envelope, glossary term and runtime interface.
  - Each plane's first ticket owns that plane's conventions.
  - A ticket that needs a new shared symbol amends `contracts/` in its own PR and cites the CT owner.

## 4. Shape of the plan (spec §XV.10)

- **Stages:** S0 to S9 are the stages, and their work packages are the suggested ticket groups.
  - Round 1 is S0–S3 plus MG-C0.
  - Round 2 is S4–S7.
  - Round 3 is S8–S9, as `Kind: skeleton` tickets behind MG-PROD.
- **Human prerequisites and gates:**
  - Human prerequisites HP-1 to HP-11 become `HUMAN-H<k>`.
  - Milestone gates become `GATE-G<k>`, with their thresholds quoted from §XV.1.
  - A gate with no recorded thresholds is emitted as a blocking `HUMAN-H<k>` ("record MG-Sk's thresholds").
- **Acceptance:**
  - Each work package is deterministic, agentic or mixed.
  - Agentic and mixed tickets name their benchmark corpora (GC-1, GC-3-PR and the frozen frames).
  - Fixtures use the `<ROW>-FX-<n>` form (CT-383).
- **Size estimate (§XV.10 item 9):**
  - About 85–115 tickets for C0, about 46–68 for round 2, and about 40–60 hardening skeletons.
  - S0 is about 60–80 once the off-path hook tickets are counted (§0.1.4's two-obligation rule).
  - orchestrate-build may split or merge at run time.
- **Ticketing by level (§0.2 "What is ticketed"):**
  - MUSTs are deferrable only by an ADR, and SHOULDs only with a recorded reason.
  - MAYs are ticketed only when a work package lists them.
  - Triggered requirements are ticketed as their trigger, with a backlog row.

## 5. After decomposition

`decompose-spec` seeds build memory (`build-memory init`, the manifest and the state-only ledger) and then prints
the run line for `orchestrate-build`. The research ledger (`docs/research-ledger.md`) is frozen and historical. New
operator decisions go to the build's own records (`docs/build/`), and spec amendments follow the amendment protocol
that the manifest names.
