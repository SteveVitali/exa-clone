# exa-clone — Web search, retrieval and knowledge platform: design specification

- **Status:** **canonical**, version 1.0, frozen 2026-12-01. Ratified by the operator (ledger §Q through Q-49; ADR-080 is the ratification record). The public edition adds two operator rulings, Q-50 (legal preservation survives a tenant's own delete) and Q-51 (no published live-API observations), recorded by ADR-081 (§0.3 row 17). This is the **public edition**: it omits companion material produced alongside the spec and withdraws the 51 `stage: spec` requirement ids that governed it, with no change to any build requirement (§0.2.1). It is decomposed by `decompose-spec` per `docs/decomposition-prompt.md`; a later change is a spec amendment under the build's amendment protocol, not an edit.
- **Digest:** a companion digest of this spec (ledger row O8, Q-43(d)) gives, per Part, the contracts, invariants, key decisions and numbers, each linked to its anchor. It is regenerated whenever the spec is rebuilt, and this document governs where they differ.
- **Revision history:** three synthesis and review rounds and four operator gates (2026-11-29 … 2026-12-01). The round-by-round deltas and gate outcomes are in `docs/CHANGELOG.md`; the review record is Appendix E.
- **Build name:** `exa-clone` (§Q Q-17). The name describes the reference product the design is compatible with; the project is not affiliated with or endorsed by Exa, and "Exa" names that product only descriptively.
- **Synthesized from:**
  - the research and design notes under `docs/research/` and `docs/design/` (every note is listed in Appendix C), including the five walk files under `docs/design/58_X1_walkthroughs/`;
  - the stream syntheses `docs/synthesis/Y1_ground-truth.md` … `Y11_cross-cutting.md` and the system synthesis `docs/synthesis/Y13_system-synthesis.md` (HLD v2, the invariant set and the contract map);
  - the registers under `docs/research/registers/` (sources, claims, glossary, contracts, invariants, conflicts, open questions, risks, design inputs, scope);
  - the architecture decision records `docs/adr/ADR-001` … `ADR-080`;
  - the capacity worksheet `docs/design/capacity/` (worksheet v4 · price book v2, GCP; Appendix H);
  - the founding brief `docs/brief.md`.

  The **binding inputs** are the brief and the operator decisions register (`docs/research-ledger.md` §Q: Q-1 … Q-47 and HD-1 … HD-12).
- **Supersedes:** every research note, design note and synthesis, on any point where they disagree with this document.

# Part 0 — Front matter

## §0.1 How to read this document

This is one self-contained specification of the exa-clone system: a clone of Exa's public product surfaces (Search, Contents, Answer, Agent research runs, Websets, Monitors, code context and the entity surfaces), at Exa's scale (Q-23), with its design reasoning carried inline: the numbers, deep dives, trade-offs and failure drills behind each decision. It is written so that a later agent pass can expand it into a production build without rewriting it (Q-2).

### §0.1.1 Two audiences, one artifact

The spec has two readers, kept apart on the page so that neither degrades the other (meta-plan §4.1):

- **Build agents.** They read the normative text: requirement definitions (`REQ-…`), the capitalised keywords MUST, SHOULD and MAY in normative prose, acceptance-criteria hooks, build-stage tags, contracts (`CT-…`) and invariants (`INV-…`). `decompose-spec` turns this text, and only this text, into tickets.
- **Engineers reading the design.** They read the same sections for the reasoning behind each decision: the numbers, the deep dives, the trade-offs, the failure drills and the evolution path. Each subsystem section ends with a reference-product note (item 13, §0.1.7) that sets the reference product's public, dated approach beside ours. The notes are non-normative. They never add to what must be built.

### §0.1.2 Normative text and the reference-product notes

**What is normative.** Parts I–XV, outside the reference-product notes and outside Appendix F. In those Parts, every requirement is a REQ definition (§0.2), and every acceptance hook, stage tag, CT row and INV row is binding.

**What is not normative.**
- Every blockquote whose first line begins `> **Reference product**` (a reference-product note).
- Appendix F (the Exa disclosure crosswalk).
- The records in Appendices C, E and G.

**How `decompose-spec` treats this document.** It MUST skip every blockquote whose first line begins `> **Reference product**`, and Appendix F. It tickets only REQs whose stage tag is a build stage (`S0` … `S9`), and it treats `stage: spec` REQs as already discharged by `docs/spec_src/tools/check_spec.py` where the checker implements the REQ's check, and otherwise by a dispositioned review record (Appendix E, fed by `docs/spec_src/_review/`) that carries the O4 or scenario-review evidence for that REQ (O4-separation-5). The reference-product notes may compare our design with Exa's disclosed approach. That comparison is evidence-labelled and never becomes a requirement (Q-5, Q-14).

**The reference-product note.** Item 13 of each subsystem section is one note in this form:

```markdown
> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **<DOCUMENTED | DISCLOSED | INFERRED | UNKNOWN>** (<source id>, <event or publication date>): <what is stated, scoped to component and date>
```

The rules for the notes:
- A note is non-normative. It carries no `REQ-` id and no capitalised RFC 2119 keyword, and `decompose-spec` skips it (`check_spec.py` checks both).
- Every entry carries a label in {DOCUMENTED, DISCLOSED, INFERRED, UNKNOWN}, a date and a register source id (§0.1.3). An INFERRED or UNKNOWN item is never stated at the DISCLOSED or DOCUMENTED tier, and an item about 2024–2025 internals names its disclosure date.
- A note cites only public sources and the system itself. It carries no confidential information and no personal data (Q-10, Q-37).

These requirements, folded here in earlier editions, are withdrawn in the public edition (§0.2.1):

- **REQ-L1-01** — removed (omitted from the public edition)
- **REQ-L1-02** — removed (omitted from the public edition)
- **REQ-L1-03** — removed (omitted from the public edition)
- **REQ-L1-04** — removed (omitted from the public edition)
- **REQ-L1-05** — removed (omitted from the public edition)
- **REQ-L1-06** — removed (omitted from the public edition)
- **REQ-L1-12** — removed (omitted from the public edition)
- **REQ-A5-10** — removed (omitted from the public edition)

### §0.1.3 Evidence classes and labels

Every factual statement rests on a source of one of six classes (meta-plan §5.1):

| Class | Meaning | May support |
|---|---|---|
| **E1** First-party engineering disclosure (Exa post, talk, repo) | What Exa says it built, scoped to component and date | **System shape** (stack boundaries, data-flow topology, product → stack mapping) under Q-21; the reference-product notes; alternatives. **Not** a default for component internals (Q-5) |
| **E2** Official docs and API reference | The public behavioural contract | **Product contracts** (Part I). The clone target |
| **E3** Official role description (a public job posting, dated by its `publishedAt`) | Responsibilities and stated scale | Scale *ranges*, labelled as role targets (REQ-A5-02); never telemetry |
| **E4** Upstream technology docs, peer-reviewed papers | That technology's guarantees and mechanisms | Mechanism design, trade-offs |
| **E5** Our analysis, calculation or proposal | Design reasoning | Design, labelled PROPOSED |
| **E6** Secondary anecdotes (forums, third-party summaries) | Weak signal | Context only, labelled as such |

**Mechanism labels.** Normative sections label mechanisms **DOCUMENTED** (an E2 contract), **DISCLOSED** (E1, dated), **INFERRED** or **PROPOSED** (ours). The reference-product notes and Appendix F add **UNKNOWN**. A performance number from E1 or E6 is never load-bearing for a design commitment without an E4 mechanism argument.

**Fidelity (Q-5 as amended by Q-21).**
- Exa's documented public contracts are the clone target (Part I).
- The system's *shape* follows Exa's architecture as its public disclosures and job postings describe it, inferred where they are silent: which stacks exist and how they connect (Part III).
- Component *internals* are designed from first principles, and Exa's specific mechanisms appear only as compared alternatives.
- Facts about Exa are as of 2026-11-29 (Q-20). Later changes become a delta round.

**Identifiers cited.** Sources `S-…`, claims `CL-…`, conflicts `CF-…`, open questions `OQ-…`, risks `RK-…`, design inputs `DI-…`, scope items `SC-…`, contracts `CT-…`, invariants `INV-…`, drills `<ROW>-FD-<n>`, and decisions `Q-…`, `HD-…` and `ADR-…`. Each resolves in the registers (Appendix C) or in the decision register (Appendix B). Nothing is cited that was not read.

The evidence requirements, folded verbatim:

- **REQ-A2-01 (MUST)** `stage: spec` Every citation of an imported claim uses a prefixed, globally unique id (`dr:`, `ho16:`, `r1120:`, …). *Acceptance:* a grep of `docs/` finds no bare `C01`/`E1`-style prior-corpus id. *(source: `07_A2`)*
- **REQ-A2-02 (MUST)** `stage: spec` No spec section relies on an A2 row whose status is `LEAD` unless the owning row has re-verified it (status changed in `claims.md`) or the spec labels it `UNVERIFIED`. *Acceptance:* the O4 adversarial review checks every cited CL-id against the register. *(source: `07_A2`)*
- **REQ-A2-03 (MUST)** `stage: spec` Each owning row in the P1 worklist closes its rows (VERIFIED, CONTRADICTED, re-derived or dropped) in its note's `## Register deltas` before its design decision uses them. *Acceptance:* at the W2 wave close, no P1 row in the worklist is still `LEAD`. *(source: `07_A2`)*
- **REQ-A2-04 (MUST)** `stage: spec` `LEAD (E5)` rows are re-derived in the owning note from requirements and E4 sources, and appear in the spec as INFERRED or PROPOSED, never as DISCLOSED. *Acceptance:* spec label audit. *(source: `07_A2`)*
- **REQ-A2-07 (MUST)** `stage: spec` SUPERSEDED rows with a qualifier (CORRECTED, CONTRADICTED, PARTIAL, date corrected) use the fresh value in the spec, not the prior one. *Acceptance:* spec values for C09–C11, C22, C26, C27/Q43 and Q38 match 03_A3/04_A4. *(source: `07_A2`)*
- **REQ-A6-01 (MUST)** `stage: spec` Every spec or plane-note use of a harvested prior-design item cites its A6 id and is labelled PROPOSED (E5). None is attributed to Exa. *Acceptance:* a lint over notes and the spec finds no A6-derived mechanism with an E1 label or without an A6 id. *(source: `08_A6`)*
- **REQ-X7-04 (MUST)** `stage: spec` The spec carries no EU region, EU data residency, region-pinned tenancy or EU-law requirement. Exa's EU replica appears only as an Appendix F evidence row marked "not adopted (Q-43(c))". *Acceptance:* a lint over the built spec for EU-region, tenant-residency, region-pinned, `REGION_MISMATCH`, GDPR, DSM, AI Act and CNIL terms finds hits only in Appendix F's row, Appendix C's research index and change-history text. The execution-unit abbreviation is whitelisted or renamed. *(source: `66_X7`; ADR-074; Q-43(c). Stage `spec`: it constrains the spec, not the system, §0.1.4)*

### §0.1.4 Build-stage tags

Every normative REQ carries a `stage:` tag (REQ-X4-02, §XV.2). The stages are global ids from `61_X4`, and the full registry is §XV.1.

| Stage | Content | Tier |
|---|---|---|
| S0 | Search and Contents on one host (work packages S0-A … S0-K) | C0 core |
| S1 | Entities (the Knowledge Engine path, the entity renderer, entity joins) | C0 core |
| S2 | Synthesis, Answer, and `deep-lite` / `deep` Search | C0 core |
| S3 | Agent runs and Websets on the durable job runtime; gate MG-C0 closes the core | C0 core |
| S4 | C1 extensions | C1 |
| S5 | A read region (reference scale) and the removal quorum | Round 2 extension (reference scale; `61_X4` §1) |
| S6 | C2 extensions | C2 |
| S7 | C3 extensions | C3 |
| S8 | Scale-out in one region (skeleton tickets until gate MG-PROD) | hardening |
| S9 | The design-point topology (skeleton tickets until gate MG-PROD) | hardening |

**Gates.** MG-C0 closes the core. MG-LIVE enables the live polite crawl. MG-PROD is the operator's go/no-go for Round 3.

**The default rule** (`61_X4` §5.3).
- The default is set by the owner row:
  - C, D, E, G, H (except `Expand`, `LlmSelect` and `ContextPack`), J and K → S0;
  - F, the entity renderer and the entity joins → S1;
  - I1, the I4 LLM gateway, and the three H exceptions → S2;
  - I2, I3 and the I4 runtime → S3;
  - I5 → S4.
- A tier scope overrides the owner default: C1 → S4, C2 → S6, C3 → S7.
- A REQ about a second region or the removal quorum → S5 (functional) and S9 (at scale).
- A mechanism that exists only with N > 1 nodes, shards, replicas or pools → S8, with its simulation due at the owner's functional stage.
- **Two obligations per `S8 (simulation at Sk)` tag** (`61_X4` D3, option (c)). Such a REQ yields (1) at Sk, the configured-off implementation path and its CT-384 `SimScenario`, accepted when the scenario passes nightly at N ≥ 2 with the flag defaulting off; and (2) at S8, the skeleton ticket that turns the path on, accepted on real-run parity with that scenario. The off path is therefore written before MG-PROD (O4-decomposability-2).

A REQ that departs from the default states its stage and the reason.

**`stage: spec`.** A REQ that constrains the spec or the research programme, not the system, carries `stage: spec`. `decompose-spec` does not ticket it (§0.1.2). The `spec` REQs are marked in `docs/spec_src/_plan/req-allocation.csv` (`stage_default`).

**Format.** The tag follows the bold id and level: `` `stage: S1` ``, `` `stage: S8 (simulation at S0)` `` or `` `stage: spec` ``.

### §0.1.5 Production-hardening hooks

The spec is design-first and can be expanded into a production build by later agent passes (Q-2). Every subsystem section names its **production-hardening hook** in item 12. A hook has three parts (`61_X4` D3):
- a design-point contract that exists at S0 in its final form;
- a configured-off path that v0 leaves disabled;
- a deterministic-simulation scenario that runs the off path at N ≥ 2 nightly.

The stage that turns the hook on in production is named. The hook register is CT-X4-9 (§XV.3). A hook without a simulation scenario fails the hook-register lint (INV-X4-c).

### §0.1.6 Numbers and worksheet line ids

Every back-of-envelope number in the spec names:
- its capacity-worksheet line id, written `H:<line id>` (for example `H:t2_share`, Appendix H);
- its scenario: `v0` (the reference build), `prior (A6)` or `design point` (Q-23: about 10¹¹ served documents, about 2×10¹² tracked URLs (`H:tracked_urls`; Q-23's order of magnitude, 10¹²), 10⁹–10¹⁰ pages a day processed);
- its unit and its population.

REQ-B2-01 and REQ-B2-02 (§II.8) are the binding rules. Populations are never ratioed against one another (REQ-A7-05, §II.2).

The worksheet is generated (`docs/design/capacity/capacity.py` from `assumptions.csv`) and never edited by hand. The spec cites **worksheet v4 · price book v2** (`73_X13`; REQ-X13-01): worksheet v3 (`65_X6`; ADR-075), which re-priced worksheet v2 (the single regeneration called for by ADR-054, ledger row X5) at GCP list prices in us-central1, regenerated by row X13 with the lines ADR-077, ADR-078 and ADR-079 dispose of. A value a regeneration changes is updated at the line id. The frozen outputs `capacity_output_v1.md`, `capacity_output_v2_aws.md` and `capacity_output_v3.md` are history and are never cited as current. Worksheet v4 is the current output, and the measured-mix regeneration is v5 (ADR-080 item 34; OQ-495). A hardware or price constant carries its retrieval date.

### §0.1.7 The subsystem section skeleton

Every subsystem section of Parts IV–XII (`§<Part>.<n>`, n ≥ 1) has the thirteen items of meta-plan §4.2, in this order, with the six amendments A1–A6 adopted at O1. Item `k` of section `§<Part>.<n>` has the stable anchor `§<Part>.<n>.<k>`.

| # | Item | Content rule (with the O1 amendment) |
|---|---|---|
| 1 | Problem & product contract | What the component owes its callers and which surface(s) it serves. **A1:** three lines (in scope, out of scope, assumptions), and the **hard part** in one sentence |
| 2 | Requirements | Every REQ allocated to the section is defined here, functional first (top three first), then non-functional. **A2:** each non-functional requirement is quantified and links forward to its deep dive, drill and metric |
| 3 | Back-of-envelope | **A3:** each number carries unit · population · kind (hypothetical, role target (E3), measurement (E1), derived (E5) or literature (E4)) · the decision it drives · `H:` line id. A number that drives no decision stays in Appendix H |
| 4 | Interfaces / API | **A4a:** opens with a 3–5-line core-entities list. Then the request, response, events, errors, idempotency and versioning, citing CT ids from §III.15 |
| 5 | Data model | Records, keys, partitioning, retention, and the logical vs. physical layout |
| 6 | High-level design | **A4b:** a numbered data-flow list (write / read / on-demand) before the diagram. One whiteboard diagram (ASCII) and the same in Mermaid. The simplest design that meets the functional requirements |
| 7 | Deep dives (2–4) | **A5:** each names the non-functional requirement(s) it discharges, its invariant and the decision taken ("chose X; switch when Y") |
| 8 | Trade-offs & alternatives | A table: option · why chosen or not · **switch when** · ADR |
| 9 | Failure modes & drills | Fault · detection (an item-11 metric) · recovery · invariant preserved · drill id |
| 10 | Evolution | v0 → design point → 100×. **A6:** what deliberately does not scale or is not built, and why |
| 11 | Observability & evaluation | The metrics that prove it works and catch regressions; the K1 gates it passes |
| 12 | Acceptance criteria, build stage & hardening hooks | The acceptance hook per REQ, the stage, the walkthrough REQs of Part XIII that exercise the section, and the production-hardening hook (§0.1.5) |
| 13 | Reference product (non-normative) | One reference-product note (§0.1.2): the reference product's public, dated approach to the same component |

**The trace rule** (amendment A2). Each subsystem's non-functional requirements trace to at least one deep dive (item 7), one failure drill (item 9) and one metric (item 11) in the same section.

Sections that are not subsystems use a lighter shape. These are Parts I–III, XIII–XV and the `§<Part>.0` plane overviews. `docs/spec_src/_plan/PLAN.md` gives each one's shape.

These requirements, folded here in earlier editions, are withdrawn in the public edition (§0.2.1); the table and the trace rule above carry their structural content:

- **REQ-L1-10** — removed (omitted from the public edition)
- **REQ-L1-11** — removed (omitted from the public edition)

### §0.1.8 Contracts adopted by reference, the section map and diagram conventions

**Adopted by reference as normative.**
- **Exa's documented public contract as of 2026-11-29** is the clone target: the Exa public API OpenAPI 3.1 document (S-046) and the team-management OpenAPI (S-047). Precedence is the OpenAPI document, then the docs prose, then E1 posts (`11_B1` D1). The contract source is pinned by sha256 and fetch date (REQ-A8-16, §I.2). Our deliberate deltas are the fidelity matrix (§I.7). Behaviour the reference does not document enters only as the `extended` profile, except as §I.2 allows.
- **The contracts map** (§III.15, CT-001 … CT-398) is normative. Plane Parts cite CT ids and do not redefine them.
- **Upstream standards** (for example RFC 9309 for robots exclusion, §IV.3) are adopted to the extent that the REQ citing them states.

**The section map.**

| Parts | Role |
|---|---|
| 0 | How to read; conventions; decision summary; table of contents |
| I–III | The frame: product contracts and scope tiers (I); requirements, workload and capacity (II); architecture, consistency, invariants and the contracts map (III) |
| IV–XII | The planes, one subsystem section per major component: acquisition (IV), processing (V), data platform (VI), Knowledge Engine (VII), indexing (VIII), retrieval and serving (IX), agentic products (X), platform shell (XI), cross-cutting (XII) |
| XIII | End-to-end walkthroughs as golden tests, and the whole-system drill catalogue |
| XIV–XV | Technology and build-vs-buy (XIV); build ladder, repository and testing (XV): the `decompose-spec` handle |
| A–H | Requirement index · decision register · research index · glossary · review dispositions · Exa crosswalk · outline trace · capacity worksheet |

**Diagram conventions.** Each subsystem's whiteboard diagram is ASCII. The same diagram also appears in Mermaid (mermaid 10, top-down). Trade-offs, failure modes and numbers are tables. Wire examples are JSON in fenced blocks.

### §0.1.9 Naming, the glossary and homonyms

- **Brand-neutral names.** The clone emits brand-neutral names and accepts Exa-named inputs as aliases (Q-38, `11_B1` D2). `<P>` in a header or field name stands for our product prefix.
- **One glossary.** The glossary register is the only glossary, and it is published as Appendix D (ADR-066).
- **Qualified homonyms.** A homonym is not used bare in normative text (ADR-066 item 1). The qualified forms are:
  - *projection* → IR projection, KE projection, or query projection;
  - *window* → fusion window, or passage window;
  - *statement* → KE statement, or synthesis statement;
  - "KE claim" (as a result item) → **KE statement item**; "claim" alone means the per-source claim;
  - *attempt* → fetch attempt, or job attempt;
  - *held* → reservation states `pending → posted | voided`, with `held` only for an uncertain job attempt's reservation;
  - *verify* → migration verify, `verify-nli`, `screen-small`, `verify-large`, or verifier role;
  - *lane* (ADR-073 (b)) → a bare "lane" means only a registered freshness lane with its id (§III.5). The other senses are **gateway lane** (`self-hosted`, `provider`; I4's LLM capacity paths), **job lane** (I4's per-kind execution path), the **bulk-load path** (F2's bulk vendor load; the live vendor path is lane L2) and the **render backfill path** (G5's paced re-render, ADR-026);
  - *witness* (ADR-073 (c)) → never bare: **witness voter** (the removal quorum's third site, ADR-048), **re-observation witness** and **delivery witness** (FC-1, ADR-031), **source-level witness** (ADR-023), or **witness time** (`29_F1`).
- **Section-scoped defaults** (ADR-076 item 10; `72_X12` D10). In Part VII a bare *statement* reads as KE statement, and in §X.1 as synthesis statement; everywhere else the qualified forms above apply. The homonym lint covers the normative prose of Parts I–XV outside reference-product notes, code and REQ definition lines (verbatim per §0.2); sub-bullets under a definition are written by the spec writers and are linted. It warns until its count reaches 0 and then fails by default.
- **Stage aliases.** A bare "S1" … "S9" in normative text means the `61_X4` stage (REQ-X4-35, §XV.2). The plane notes' local stage labels resolve through the alias table in Appendix D §D.3.
- **Other short-id families** (O4-consistency-4). Three families reuse the stage, tier and lane letters, and normative text prefixes them: the gateway's edge stages are written "edge stage S4" (§XI.0); acquisition ledger rows are written "row C1", and a bare `C0`…`C3` is a scope tier; test levels are written "test level L0"…"L7" (§XV.5), and an LSM level is a "level-0 segment". A bare `L`-id is a freshness lane (§III.5).

- **REQ-X2-75 (SHOULD)** `stage: spec` Normative text uses qualified forms of registered homonyms, and the spec build lint fails on a bare homonym. *Acceptance:* the lint fixture with "statement" in a REQ fails. *(source: `59_X2`, was REQ-X2-fcc-10; `check_spec.py --homonyms` reports candidates)*
  - *Amended by ADR-076 item 10 (`72_X12` D10; O4-separation-11):* the lint covers normative prose outside REQ definitions; a verbatim REQ definition is exempt. *Acceptance:* a fixture paragraph with a bare "statement" outside Part VII and §X.1 fails; the same word inside a REQ definition passes.
  - *Amended by O6-consistency-separation-14:* "fails" reads as the bullet on section-scoped defaults above states it: the lint warns until its count reaches 0, and then `HOMONYMS_ENFORCED` is set and it fails by default. The fixture acceptance runs from that switch; until then it is a warn-level fixture.
- **REQ-X2-88 (SHOULD)** `stage: spec` The glossary lint covers "lane" and "witness". *Acceptance:* a fixture REQ with a bare "lane" that names no registered lane id, or a bare "witness", fails the lint. *(source: `59_X2`, ADR-073 §6)*
  - *Amended by ADR-076 item 10 (`72_X12` D10):* the fixture is a normative paragraph, not a REQ.

## §0.2 Requirement-ID convention

Every requirement has a stable identifier **`REQ-<FAMILY>-<n>`**.
- **Append-only.** An id is never renumbered and never reused. A requirement added later takes the next free number in its family.
- **Families.** A family is the ledger row whose note emitted the id.
- **Verbatim.** The spec folds every emitted id with its text verbatim. A definition is written:

```markdown
- **REQ-C3-04 (MUST)** `stage: S0` <the note's text, verbatim> *Acceptance:* <the note's hook, verbatim> *(source: `17_C3`; ADR-003)*
```

**Defined once.** Each id is defined exactly once, in the section that `docs/spec_src/_plan/req-allocation.csv` allocates it to. Everywhere else it is cited by id.

**Amendments.** A later ruling never edits a folded text silently. It takes one of three forms:
- an *Amended by …:* sub-bullet under the verbatim definition, stating the change (the default form);
- for the Q-43 re-scope only, an in-place rewrite of the changed clause, as ADR-074 item 7 and ADR-075 direct. The definition then ends with the tag *Amended by ADR-074* or *Amended by ADR-075* (or *rewritten by Q-43(b)*), the ADR's REQ table states the clause that changed, and the source note keeps the original text (O4-consistency-14);
- for the public edition only, an in-place rewrite of a clause that named the omitted material (§0.2.1), for example a reference to the former Part XVI or to a former comparison box, which now names the reference-product notes. The definition then ends with the tag *Amended for the public edition*. No build obligation changes.

**What is ticketed** (O4-decomposability-11). MUST and SHOULD REQs are ticketed at their stage. A SHOULD may be deferred with a recorded reason (the build's deferral register), as RFC 2119 allows; a MUST is deferred only by an ADR. A MAY is ticketed only when its stage's work package lists it. A triggered REQ ("adopted only if", "only after a K1 slice shows gain", "when … falls below its gate") is ticketed as its measurement or trigger, and the triggered work becomes a backlog row. MG-C0's coverage clause reads with this rule.

| Family | Source row and note | Ids |
|---|---|---|
| `A2` … `A8` | ground truth (`07_A2`, `04_A4`, `03_A3`, the A5 reading of the public job postings (S-001; its note is omitted, §0.2.1), `08_A6`, `01_A7`, `09_A8`) | 88 (11 withdrawn) |
| `B1` · `B2` · `B3` · `B4` | product contracts, capacity, consistency, query taxonomy (`11_B1`, `13_B2`, `14_B3`, `12_B4`) | 64 (1 withdrawn) · 17 (1 withdrawn) · 36 · 20 |
| `C1` … `C6` | acquisition (`15_C1` … `20_C6`) | 134 |
| `D1` … `D3` | document processing (`21_D1`, `22_D2`, `23_D3`) | 76 |
| `E1` … `E5` | data platform (`24_E1` … `28_E5`) | 133 |
| `F1` … `F6` | Knowledge Engine (`29_F1` … `34_F6`) | 186 |
| `G1` … `G5` | indexing (`35_G1` … `39_G5`) | 125 |
| `H1` … `H5` | retrieval and serving (`40_H1` … `44_H5`) | 126 |
| `I1` … `I5` | agentic products (`46_I1`, `47_I2`, `48_I3`, `45_I4`, `49_I5`) | 157 (1 withdrawn) |
| `J1` · `J2` | platform shell (`50_J1`, `51_J2`) | 54 (2 withdrawn) |
| `K1` … `K4` | cross-cutting (`52_K1` … `55_K4`) | 121 (1 withdrawn) |
| `L1` … `L4` | omitted from the public edition (§0.2.1) | 46 (all withdrawn) |
| `X1`, `X1a` … `X1e` | end-to-end walkthroughs (`58_X1` and its five walk files) | 12 + 63 |
| `X2` | contract reconciliation (`59_X2`) | 90 (1 withdrawn) |
| `X3` · `X4` | stack and build-vs-buy (`60_X3`); build ladder and testing (`61_X4`) | 20 (1 withdrawn) · 38 (1 withdrawn) |
| `X5` | worksheet v2 and post-convergence seams (`62_X5`) | 12 |
| `X6` · `X7` · `X8` | GCP re-base (`65_X6`); EU de-scope (`66_X7`); G2 fidelity defaults (`67_X8` *(omitted from the public edition)*; Q-51) | 13 · 4 · 3 |
| `X9` · `X10` · `X11` | round 2: tenant-private corpora and the OpenAI-compatible façades (`69_X9`); review gaps in crawl and platform (`70_X10`); review gaps in the Knowledge Engine and serving (`71_X11`) | 30 · 15 · 15 |
| `X12` · `X13` | round 2: review-gate amendments (`72_X12`; none emitted, its rulings amend existing REQs by ADR-076); worksheet v4 (`73_X13`) | 0 · 3 |
| `X14` · `X15` · `X16` | round 3: compat parity sweep (`76_X14`); ratification checks (`75_X15` *(omitted from the public edition)*; Q-51); ratification ADR (`77_X16`; ADR-080). None emitted: their changes amend existing REQs by ADR-080 | 0 · 0 · 0 |

After round 2 (row O6) there were 1,704 ids: 1,689 live and 15 withdrawn. Round 1 (the Q-43 patch and the O4/O5 fold-backs) left 1,639 ids, 1,624 of them live (the fold-back REQ-O4-301 is the 1,624th live id). Round 2 adds the 63 ids of families X9, X10, X11 and X13, and the delta review's two fold-backs REQ-O6-201 (§XI.3.2) and REQ-O6-202 (§VII.5.2). Rows A1 and X12 emitted none. Round 3 (row O9) adds no id: rows X14, X15 and X16 emitted none, because ADR-080 carries every testable change as an amendment to an existing REQ (`77_X16` §Spec requirements emitted), so the counts stood at 1,704 ids, 1,689 live. The public edition withdraws 51 of them (all `stage: spec`; §0.2.1) and adds none: **1,704 ids, 1,638 live and 66 withdrawn**. The 20 ids of families X6, X7 and X8 are folded verbatim in these sections (the allocation of O4-coverage-1): REQ-X6-02, -04 and -12 → §II.8; REQ-X6-01, -06 and -07 → §XII.4; REQ-X6-03 and -13 → §XIV.9; REQ-X6-05 → §VI.5; REQ-X6-08 → §VIII.5; REQ-X6-09 → §XIV.5; REQ-X6-10, REQ-X7-01 and REQ-X7-02 → §III.13; REQ-X6-11 → §XIV.3; REQ-X7-03 → §XII.3; REQ-X7-04 → §0.1.3; REQ-X8-1 → §XII.1; REQ-X8-2 and -3 → §X.1. `docs/spec_src/_plan/req-allocation.csv` takes the same homes through `FAMILY_RULES` in `docs/spec_src/tools/req_inventory.py`.

The 63 round-2 ids are folded verbatim at the homes their notes' *Spec allocation* sections give, which the regenerated `req-allocation.csv` carries: REQ-X9-01 … REQ-X9-27 → §XI.3.2; REQ-X9-28 and -29 → §XI.2.2; REQ-X9-30 → §I.8; REQ-X10-01 → §IV.4.2; REQ-X10-02 and -03 → §IV.6.2; REQ-X10-04 → §IV.5.2; REQ-X10-05 and -06 → §IV.3.2; REQ-X10-07 → §V.3.2; REQ-X10-08 → §IV.1.2; REQ-X10-09 → §VI.5.2; REQ-X10-10 → §XI.1.2; REQ-X10-11 → §XV.10; REQ-X10-12 → §XV.3; REQ-X10-13 → §X.5.2; REQ-X10-14 → §IX.2.2; REQ-X10-15 → §VI.1.2; REQ-X11-01 and -02 → §III.7; REQ-X11-06 and -11 → §III.9; REQ-X11-03, -04, -05, -07, -08, -13, -14 and -15 → §VII.5.2; REQ-X11-09 and -10 → §VII.2.2; REQ-X11-12 → §VII.1.2; REQ-X13-01 and -03 → §II.8; REQ-X13-02 → §II.7.

**Withdrawn ids.** Sixty-six ids are withdrawn. They are reserved and never defined or reused:
- **REQ-A5-03, REQ-A5-04, REQ-A5-05 and REQ-A5-11**: their source row (A5) marks them removed as out of scope, and ADR-067 item 4 confirms REQ-A5-05.
- **REQ-A3-18, REQ-A4-05, REQ-B1-56, REQ-I1-31, REQ-J2-12, REQ-J2-13 and REQ-K4-06**: removed by the EU de-scope (Q-43(c); `66_X7` §4; ADR-074 item 7). REQ-A4-05's topology half is re-emitted as REQ-X7-01.
- **REQ-L3-02, REQ-L3-07, REQ-X3-18 and REQ-X4-34**: removed by the G2 ruling Q-43(b).
- **The 51 ids of the public edition**: withdrawn with the omitted material. §0.2.1 lists them.

**Aliases.** `59_X2`'s clusters first emitted cluster-local ids (for example `X2AS-01` and `X2-RC-05`, written here without their `REQ-` prefix). These were renumbered into REQ-X2-01 … REQ-X2-76. The cluster-local ids are aliases listed in Appendix A §A.4, and they are never requirement ids. The spec writes an alias without the `REQ-` prefix ("was `X2AS-11`"), because the pattern below matches the prefixed `X2AS`, `X2MM` and `X2SR` forms.

**Subsumption.** Where a note says that one REQ subsumes others (for example REQ-X1-01 subsumes REQ-X1a-08, REQ-X1b-01, REQ-X1c-01 and REQ-X1d-11), every id is still defined. The subsumed definition says "subsumed by REQ-…".

**The machine-readable pattern** used by `decompose-spec` and by the validators:

```
req_id_pattern: REQ-[A-Z][A-Z0-9]*[a-z]?-[0-9]+
```

The pattern matches every live and withdrawn id, the walk-local `X1a` … `X1e` included. It does not match the hyphenated cluster-local aliases (`X2-RC-05`), and the unhyphenated ones (`X2AS-01`) are written without the prefix (§0.3 row 4).

### §0.2.1 Withdrawn in the public edition

This public edition omits companion material that the program produced alongside the spec and that is not part of the system design: a former Part XVI, all but one field of each subsystem section's former comparison box (item 13 keeps only the reference-product note, §0.1.2), and the requirements that governed them. No build requirement changes: every id withdrawn here carried `stage: spec`. Each id is reserved, never defined and never reused (§0.2).

Withdrawn here, because the section that defined them was in the omitted Part XVI:
- **REQ-A2-06, REQ-A4-09, REQ-A5-01, REQ-A6-12, REQ-B2-17 and REQ-X2-67** — removed (omitted from the public edition)
- **REQ-L1-07, REQ-L1-08, REQ-L1-09 and REQ-L1-13** — removed (omitted from the public edition)
- **REQ-L2-01, REQ-L2-02, REQ-L2-03, REQ-L2-04, REQ-L2-05, REQ-L2-06, REQ-L2-07, REQ-L2-08, REQ-L2-09 and REQ-L2-10** — removed (omitted from the public edition)
- **REQ-L3-01, REQ-L3-03, REQ-L3-04, REQ-L3-05, REQ-L3-06, REQ-L3-08, REQ-L3-09, REQ-L3-10, REQ-L3-11 and REQ-L3-12** — removed (omitted from the public edition)
- **REQ-L4-01, REQ-L4-02, REQ-L4-03, REQ-L4-04, REQ-L4-05, REQ-L4-06, REQ-L4-07, REQ-L4-08, REQ-L4-09 and REQ-L4-10** — removed (omitted from the public edition)

Withdrawn in place, in the sections that defined them: REQ-L1-01 … REQ-L1-06, REQ-L1-12 and REQ-A5-10 (§0.1.2); REQ-L1-10 and REQ-L1-11 (§0.1.7); REQ-L1-14 (§V.3). REQ-L3-02 and REQ-L3-07 were already withdrawn (§0.2). That makes 51 ids: 40 listed here, 11 in place.

**The public job postings.** Row A5 read the reference product's public job postings as evidence about its architecture and scale. Its note is omitted, and its live requirements (REQ-A5-02 in §II.2, REQ-A5-06 in §VII.5, REQ-A5-07 in §VII.0, REQ-A5-08 in §IV.0 and REQ-A5-09 in §V.3) cite the postings themselves: S-001, each posting dated by its `publishedAt`, retrieved 2026-11-29. The scale statements that REQ-A5-02's acceptance checks are 100M+ pages a day for the crawler, a 100k docs/s crawl feeding knowledge construction, hundreds of billions of claims, and thousands of knowledge queries a second. They count different populations in different units and are never ratioed. The numbered crosswalk rows that the acceptance hooks of REQ-A5-06, REQ-A5-07 and REQ-A5-08 cite (#1–#6 crawl, #11–#19 knowledge construction, #20–#29 knowledge query) map public posting phrases to requirements. The spec carries each mapping where the requirement is defined: §IV.0, §VII.0 and §VII.5.12.

## §0.3 Decision register summary

These are the synthesis rulings that resolved conflicts between notes, syntheses and the O1 brief while the spec was being set up (O1, 2026-11-30). The full register is in Appendix B:
- §B.1: the operator decisions Q-1 … Q-51;
- §B.2: HD-1 … HD-12;
- §B.3: ADR-001 … ADR-076, the other round-2 ADRs (ADR-077 … ADR-079), the ratification ADR-080 and ADR-081, which records the public-edition rulings Q-50 and Q-51. ADR-001 … ADR-075 are Accepted (Q-43(e), Q-45(d), Q-44); ADR-076 … ADR-080 are Accepted at G4 (Q-47(17); ADR-080 item 25); ADR-081 is Accepted with Q-50 and Q-51 (ADR-067 is withdrawn in the public edition);
- §B.4: these rulings and the Part writers' rulings.

| # | Conflict or gap | Ruling |
|---|---|---|
| 1 | Where a requirement is defined, when the syntheses list several Parts per REQ | **Home-section rule.** A plane REQ (families C–K) is defined in the subsystem section of the row that emitted it, because that is the section its build ticket reads. Component metrics, worksheet measurements and v0 profiles sit in items 11, 3 and 12 of that section. The syntheses' other Parts cite the id. Four REQs that name a different implementer move to it: REQ-D2-25 → §VIII.4; REQ-D3-26 and REQ-E4-18 → §VIII.5; REQ-E3-23 → §X.4 |
| 2 | `Y2` §14 targets B-stream REQs to the plane Parts; `Y13` §14 places them in the frame Parts | `Y13` governs. B1 → Part I, B2 and B4 → Part II, B3 → Part III; plane sections cite them. REQ-B2-17 is withdrawn in the public edition (§0.2.1) |
| 3 | `Y1` §10 lists REQ-A5-05 as a live SHOULD, and `Y13` §14 counts three withdrawn ids | Row A5's note and ADR-067 item 4 govern. The four A5 ids are withdrawn (§0.2) |
| 4 | `61_X4` §5.12 item 8 gives `REQ-[A-Z][A-Z0-9]*[a-z]?(-[A-Za-z]+)?-[0-9]+`, which also matches the X2 cluster-local aliases | The pattern drops the optional `(-[A-Za-z]+)` group, so the hyphenated cluster aliases (`X2-DIP-nn`, `X2-RC-nn`, `X2-fcc-nn`) can never match it. The unhyphenated aliases (`X2AS-nn`, `X2MM-nn`, `X2SR-nn`) **would** match if they carried the `REQ-` prefix. They are therefore never written with it: Appendix A §A.4 prints every alias without the prefix, and prose writes "was `X2AS-11`". A prefixed form of one of these three aliases is a defect that names no requirement. The pattern still matches every live and withdrawn id (§0.2; Q-45(h); `72_X12` D9) |
| 5 | REQ-L1-01 and meta-plan §4.2 apply the 13-item skeleton to Parts IV–XI; the O1 brief applies it to IV–XII | The four cross-cutting subsystems of Part XII (evaluation, observability and reliability, security and compliance, cost) follow the skeleton, item 13 included |
| 6 | *(omitted from the public edition)* | *(omitted from the public edition)* |
| 7 | REQs that constrain documents, not the system, would become build tickets | A `stage: spec` tag (§0.1.4); `decompose-spec` skips them |
| 8 | Syntheses target some REQs at Appendices C and H, which are generated | Appendices carry no REQ definitions. REQ-A2-01 and REQ-A2-07 are defined in §0.1.3. REQ-A2-05, REQ-A6-11, REQ-B2-01, REQ-B2-02 and REQ-B2-16 are defined in §II.8 |
| 9 | Walk REQs (X1, X1a–e) restate obligations of plane components | They stay in Part XIII as golden end-to-end requirements (`Y13` §14; REQ-X4-24 sets their stages). Each plane section's item 12 lists the Part XIII REQs that exercise it. REQ-X1-03 (edge completeness) is defined in §III.15 |
| 10 | X2's reconciled REQs span planes by cluster | Each is allocated to the section whose component implements it (topic over cluster). Part totals stay close to `Y13` §14 |
| 11 | The stack and ladder were drafted before G2 ruled | G2 ratified `60_X3` and `61_X4` with two amendments (Q-43(a), (b)): GCP replaces AWS (`65_X6` §5, the X3 addendum), and the Q-43(b) items are withdrawn (§0.2). X5 resolves the remaining seams (§XV.11) |
| 12 | Worksheet v1, v2, v3 and v4 numbers coexist in the notes | The spec cites worksheet v4 · price book v2 by line id (§0.1.6; REQ-X13-01). v1, v2 (AWS) and v3 are frozen history |
| 13 | The first draft predates Q-43 (GCP, the Q-43(b) withdrawals, no EU) | The W5b patch applies `65_X6` §6, `66_X7` §6, the Q-43(b) withdrawals and row X8's corrected defaults (ADR-076 item 6) to every Part. A removed section keeps its heading and reads "Withdrawn (Q-43(x))". the reference's regional replica appears only in Appendix F, marked not adopted (REQ-X7-04) |
| 14 | The review gate (Q-44) settled items that round-1 text labelled PROPOSED or pending | ADR-076 records the rulings: `compat` returns cross-host syndicated copies as separate results (after the rerank; the ≤ 5 cap was lifted by Q-46(a), ADR-080) and `extended` keeps `alternates[]` (Q-44(a)); rule (vii)'s zero-priced empty Search, the compat highlight shape and legacy `type` values at the `instant` row (Q-44(e)); `/context` is served deprecated-compatible (§I.6.8); and undocumented behaviour enters `compat` only under the parity precedence rule (§I.2; ADR-076 item 7, as amended by ADR-081 item 2); the same rule covers documented behaviour, so a recorded divergence from the documented contract stands only with an ADR safety or correctness reason (Q-44, last sentence; §I.2; O6-consistency-separation-8). Q-44(b)–(d) confirm text already in the spec (ADR-076 item 9). The labels Q-44 settles are dropped (`72_X12` §4); the §0.1.3 mechanism label "PROPOSED (ours, E5)" on design values stays |
| 15 | Round-1 deferrals and GAP markers that needed no operator ruling (Q-45) | Q-45(f): SC-031 gets full depth as C3 (§XI.3; ADR-077) and SC-034 a thin per-endpoint conformance requirement (REQ-X9-28, REQ-X9-29). Q-45(g): the review's GAP markers and unstated KE serving behaviours go to rows X10 and X11 (ADR-078, ADR-079), and the `/context` re-check to X12. Q-45(h): appendix size targets are re-baselined and row 4 is reworded. Each round-2 action is recorded in Appendix E |
| 16 | The round-2 items left open, PROPOSED pending a ruling or labelled "for G4" (Q-46, Q-47) | **G4 ratification (ADR-080).** Q-46: (a) `compat` returns every cross-host copy, uncapped, and `extended` keeps `alternates[]`; (b) compat parity is a general rule: a divergence stays only with an ADR safety or correctness reason, and the `76_X14` sweep flips three (ADR-080 items 30–32) and records the keep-reasons no ADR stated (item 33); (c) new open-set warning and notice codes appear in `compat` (INV-18 reworded); (d) a batch of ratification checks ran (`75_X15`; the public edition omits its results, Q-51); (e) a tenant's own document delete purges its bytes ≤ 24 h, and a corpus or team delete also destroys the corpus key ≤ 24 h, whatever legal or put-back holds exist (counsel review OQ-497; RK-312), narrowed by Q-50 (row 17); (f) ZDR teams may hold corpora; (g) only `policy`, `legal_takedown` and `court_order` reach tenant uploads (counsel confirmation open, OQ-478); (h) per-key default corpora apply in `compat`. Q-47 (1)–(17): among them a reserved page never becomes a Websets item, tenant KE scope takes timestamp pins only, long KE jobs re-pin until a base reader exists (OQ-496), `lite` reads no corpora (`CORPORA_SKIPPED`), OQ-493 … OQ-496 are minted, and ADR-076 … ADR-079 are Accepted. Items 26–29 keep `/context` in its archived shape, lift the copy cap, bill the empty-gate Answer `answer.request{model}` and fix the `[n]` marker map. Thresholds that still wait for a K2 or K4 measurement stay PROPOSED (Q-47(9)) |
| 17 | The public edition: two operator rulings after ratification (Q-50, Q-51) | **ADR-081.** **Q-50** (legal preservation, the minimum the law requires; item 1): a tenant's own delete of its document, corpus or team hides the content from every read path at once, purges every copy and destroys the corpus key ≤ 24 h after acceptance, except a copy under a legal preservation obligation (a court order, subpoena or other legal process; 18 U.S.C. §2258A(h) for reported apparent CSAM, or a governmental preservation request under 18 U.S.C. §2703(f); a litigation hold the operator is legally obliged to keep). Such a copy moves to the sealed legal-records store (CT-364), re-encrypted under that store's key at seal time, is never served, is accessed only under restriction and audit (INV-186) and is destroyed when the obligation ends; the §512(g) put-back hold and any voluntary or policy hold still lose to the delete. Q-50 replaces Q-48 and the absolute form of Q-46(e) (ADR-080 items 5 and 35, ADR-077 item 7, ADR-053 item 1, INV-186's scope); RK-312 is mitigated, and counsel review (OQ-497) stays open. **Q-51** (no published live-API observations; item 2): the public edition carries no result of a live call to the reference API. A decision that cited one keeps its decision, re-grounded on the reference's public documentation or stated as a design choice under the parity rulings; REQ-X8-1, REQ-A8-17's comparison, REQ-G4-03 and MG-S0 item 10 call the reference API only with the reference provider's written permission, the gate ADR-062 already set for its comparison adapter |

## §0.4 Table of contents

<!-- TOC -->
