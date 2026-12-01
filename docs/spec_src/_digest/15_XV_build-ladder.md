# Digest: Part XV — Build ladder, repository and testing strategy

Digest of [Part XV](../../exa-clone-spec.md#part-xv--build-ladder-repository-and-testing-strategy) (ledger row O8, Q-43(d)). It adds no facts, and where it differs from the spec, the spec governs. Numbers are worksheet v4 · price book v2 (GCP list, us-central1) and resolve in [§H.3](../../exa-clone-spec.md#h3-derived-quantities-by-line-id). This Part mostly cites the **v0** column.

## What this Part owns

Part XV is the handle that `decompose-spec` uses. It turns the spec into a dependency-ordered build. It defines ten stages on two tracks, with one pre-registered gate per stage and the human prerequisites ([§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites)). It assigns each REQ its `stage:` tag ([§XV.2](../../exa-clone-spec.md#xv2-core-and-extension-tiers-and-the-req-stage-tag-rule)) and holds the production-hardening hook register ([§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks)). It also owns the one-repository, contracts-first layout ([§XV.4](../../exa-clone-spec.md#xv4-repository-layout-and-dependency-rules)), the test pyramid carried by deterministic simulation ([§XV.5](../../exa-clone-spec.md#xv5-the-test-pyramid-and-deterministic-simulation)), the invariant harness ([§XV.6](../../exa-clone-spec.md#xv6-the-invariant-harness)), the golden corpora and the S0 corpus ([§XV.7](../../exa-clone-spec.md#xv7-golden-corpora-and-the-s0-corpus)), evaluation as a CI gate ([§XV.8](../../exa-clone-spec.md#xv8-the-evaluation-harness-as-a-ci-gate)) and the local development profiles ([§XV.9](../../exa-clone-spec.md#xv9-the-local-development-environment)). Round 1 (S0–S3, MG-C0) is the C0 reference build on one host. Round 2 (S4–S7) adds the extension tiers at reference scale. Round 3 (S8–S9) is emitted as skeleton tickets until the operator's MG-PROD go/no-go.

## Contracts

The owner is ledger row X4. Rows are defined in the contracts map ([§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398)).

| CT | Interface | Defined in |
|---|---|---|
| CT-381 | `StageRegistry`: stages as DAG nodes with entry criteria, gate, SC rows, WPs, walks, invariants and prerequisites | [§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites) |
| CT-382 | `CorpusManifest@v`: locators, digests, `acquisition_basis`, `terms_id` | [§XV.7](../../exa-clone-spec.md#xv7-golden-corpora-and-the-s0-corpus) |
| CT-383 | `FixtureCatalogue@v` | [§XV.7](../../exa-clone-spec.md#xv7-golden-corpora-and-the-s0-corpus) |
| CT-384 | `SimScenario` / `SimRun`: a failing seed replays to the identical trace | [§XV.5](../../exa-clone-spec.md#xv5-the-test-pyramid-and-deterministic-simulation) |
| CT-385 | `InvariantHarnessInventory`: every unmerged invariant → mechanism and test level | [§XV.6](../../exa-clone-spec.md#xv6-the-invariant-harness) |
| CT-386 | `ReplayDiffReport`: `identical`, dark (versioned) or `unexplained` | [§XV.8](../../exa-clone-spec.md#xv8-the-evaluation-harness-as-a-ci-gate) |
| CT-387 | `LlmCassette`, keyed on the CT-270 call digest | [§XV.8](../../exa-clone-spec.md#xv8-the-evaluation-harness-as-a-ci-gate) |
| CT-388 | `EnvProfile`: `sim`, `dev`, `ref`, `ref2`, `scale` | [§XV.9](../../exa-clone-spec.md#xv9-the-local-development-environment) |
| CT-389 | `HookRegister`: day-one hook, off path, simulation proof, cash-in stage | [§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks) |

## Invariants

The one-line texts are from the register ([§III.14.3](../../exa-clone-spec.md#iii143-the-register-inv-1--inv-210)).

- **INV-197** Contract-first: a plane imports only `contracts/` and `libs/`, enforced by a dependency lint.
- **INV-198** No unversioned behaviour change: a changed output without a version bump blocks the merge.
- **INV-199** Every hook runs: each off path has a nightly simulation at N ≥ 2.
- **INV-200** No third-party content in the repository: corpora are manifests, never committed bytes.
- **INV-201** Stage ratchet: every gate replays all earlier frames and walks.
- **INV-202** Fixture-only egress outside live profiles (refines INV-183).
- **INV-203** Inventory completeness.

## Key decisions

| Decision | Alternative rejected | Anchor |
|---|---|---|
| Ten stages on two tracks, one gate each. Thresholds are fixed before a stage starts and change only through a new gate version with an ADR | changing a threshold after its stage starts | [§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites) |
| Round 3 (S8, S9) as skeleton tickets until MG-PROD | full tickets now (fixes contracts against an unknown scale and pre-answers a business gate); omitting them | [§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites) |
| A hook is real only if it runs. Each has a contract that is the design-point one at S0, a configured-off path, and a nightly DST scenario at N ≥ 2 ("two of everything in simulation") | a hook whose off path never runs | [§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks) |
| An `S8 (simulation at Sk)` tag means two tickets: the off path plus its `SimScenario` at Sk, then the turn-on skeleton at S8 | — | [§XV.2](../../exa-clone-spec.md#xv2-core-and-extension-tiers-and-the-req-stage-tag-rule) |
| One repository with code beside the spec, `contracts/` as the single source of every CT schema, sans-I/O core logic, and the one-version rule | planes importing another plane's internals | [§XV.4](../../exa-clone-spec.md#xv4-repository-layout-and-dependency-rules) |
| Tests are classified by resources (≈ 80/15/5) and carried by deterministic simulation. A failure found high in the pyramid is pushed down to a lower-level test first | quarantining invariant, census or walk tests | [§XV.5](../../exa-clone-spec.md#xv5-the-test-pyramid-and-deterministic-simulation) |
| Merge is gated by determinism, activation by evaluation. CI makes no statistical call at merge time, and versioned changes merge dark | a statistical quality call at merge time; a PR that calls a judge | [§XV.8](../../exa-clone-spec.md#xv8-the-evaluation-harness-as-a-ci-gate) |
| S7 grows from ≈ 6–10 to ≈ 14–20 tickets for SC-031 at full depth and SC-034's per-endpoint conformance; S0 stays one stage, not split into gated sub-stages (Q-44(e)) | splitting S0 into gated sub-stages | ADR-077 item 13 · [§XV.10](../../exa-clone-spec.md#xv10-shaping-for-decompose-spec) |
| Q-15 is answered "both": a reproducible archive sample (GC-2) plus a live polite crawl of ≤ 10⁴ approved hosts behind MG-LIVE | either one alone (no live acquisition, or no reproducibility) | [§XV.7](../../exa-clone-spec.md#xv7-golden-corpora-and-the-s0-corpus) |

## Numbers

| Quantity | Value | Line |
|---|---|---|
| `ref` envelope: served docs · tracked URLs (v0) | 5.00×10⁶ · 1.00×10⁷ | `H:served_docs`, `H:tracked_urls` |
| Index RAM per replica · crawl history (v0) | 2.31 GB · 327.4 GB | `H:index_ram_per_replica`, `H:history_bytes` |
| Live-crawl budget (v0) | 334,286 fetch attempts/day | `H:attempts_per_day` |
| MG-S0 load (v0) | 5.00 req/s mean · 15.0 req/s peak | `H:ext_req_per_s`, `H:ext_peak` |
| MG-S0 crawl → retrievable | ≤ 300.0 s p50 · ≤ 1,800 s p99 | `H:slo_l1_p50_s`, `H:slo_l1_p99_s` |
| MG-S0 `lite` · `auto` | p50 200.0 / p99 600.0 ms · p50 1,000 / p99 2,500 ms | `H:slo_lite_p50`, `H:slo_lite_p99`, `H:slo_auto_p50`, `H:slo_auto_p99` |
| MG-C0 / MG-S2 Answer · deep-lite · deep | p50 2,000 / p99 6,000 ms · p50 4,000 ms · p50 10,000 ms | `H:slo_answer_p50`, `H:slo_answer_p99`, `H:slo_deeplite_p50`, `H:slo_deep_p50` |
| One full re-embed, walk (e1) (v0) | 9.07 GPU-h | `H:backfill_gpu_h` |
| `ref` infrastructure upper bound (v0) | $4.78k/month list | `H:cost_total_ex_llm` |
| S9 topology: index nodes (design point) | 225.0 | `H:index_nodes_all` |
| S7 `ref` corpus envelope (v0): corpus docs · corpus RAM per copy | 3.74×10⁶ · 9.37 GB | `H:corpus_docs_total`, `H:corpus_ram_bytes_per_copy` |

DST budgets are ≈ 200 seeds per family per PR, ≥ 10⁴ seed-runs nightly and ≥ 10⁵ at a gate ([§XV.5](../../exa-clone-spec.md#xv5-the-test-pyramid-and-deterministic-simulation)).

## Build

- **Stages** ([§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites)): S0 Search + Contents (WPs S0-A…S0-K; S0-A owns every shared decision) → S1 Entities → S2 Synthesis, Answer, deep → S3 Agent + Websets → MG-C0. MG-LIVE gates the live crawl and S1-B's person claims. After MG-C0 come S4 (C1, now including the deprecated-compatible `/context`), S5 (read region, `ref2`), S6 (C2) and S7 (C3: SC-031 at full depth in work packages S7-A…S7-G, plus SC-034's façades and the HIPAA-like profile). S5 feeds S6 and S7 only for their second-region clauses (the new edge S5 → S7; see REQ-X9-30). With MG-PROD come S8 (scale-out, one region) and S9 (design-point topology).
- **Hardening hooks:** this Part owns the register ([§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks), CT-389), one row per subsystem. Drill X4-FD-2 catches a sharded path that breaks while v0 runs one shard. Drill X4-FD-10 catches a skeleton whose cited hook no longer exists. Round 2 adds rows for F6, G2 and I5, closing the round-1 hook gaps (see REQ-X10-12; ADR-078 item 7), and an X9 row for tenant-private corpora (ADR-077). Fixture ids take the form `<ROW>-FX-<n>` in CT-383 (see REQ-X10-11); round 3 adds `H3-FX-2` (the 8-copy syndicated fixture), `H3-FX-3` (the mobile-copy Find Similar fixture) and `X2-FX-1` (the reserved-page Websets fixture) (ADR-080 items 1, 9 and 31).
- **Round 3** (ADR-080, Accepted at G4 with ADR-076…ADR-079 under Q-47(17)): walk (f), the tenant-corpus walk ([§XIII.9](../../exa-clone-spec.md#xiii9-walk-f-one-tenant-private-corpus-document-from-ingest-to-delete-with-a-cross-tenant-canary)), runs as a golden test at S7 over fixture `X9-FX-3`, and MG-S7's readout reports it (REQ-X4-24 as amended by ADR-080 item 24; [§XV.8](../../exa-clone-spec.md#xv8-the-evaluation-harness-as-a-ci-gate), [§XV.7](../../exa-clone-spec.md#xv7-golden-corpora-and-the-s0-corpus)). The golden walks are now (a)–(f).

## Where to read next

- [§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites): the ladder diagram, the stage registry, the gate thresholds and the HP table.
- [§XV.2](../../exa-clone-spec.md#xv2-core-and-extension-tiers-and-the-req-stage-tag-rule): tiers and the default-stage rule by owner row.
- [§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks): the hook register.
- [§XV.8](../../exa-clone-spec.md#xv8-the-evaluation-harness-as-a-ci-gate): the merge rule, the activation rule and the ratchet.
- [§XV.10](../../exa-clone-spec.md#xv10-shaping-for-decompose-spec): what the decomposer receives.
