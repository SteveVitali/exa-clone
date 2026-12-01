# Part XIV — Technology selection and build-vs-buy

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

**Status: ratified at G2 with amendments (Q-43).** This Part is drafted on `60_X3`'s recommendations and `62_X5`'s addendum A1–A5 under Q-26 and Q-42(e), re-based on GCP by `65_X6` §5 (Q-43(a), ADR-075). G2 ruled H3 for GCP (Q-43(a)), withdrew H5 (Q-43(b)) and accepted the other defaults (Q-43(e)). Every choice below rests on E5 reasoning over E4 evidence. G2 closed items H1–H5 (`Y13` §10, group H), so a later change is an ADR that re-drafts only this Part and the matching technology cells of Part XV (§0.3 row 11).

**Scope rules.**
- This is the only Part that names products and languages (Q-7, ruled through ledger row X3). Parts I–XIII name roles ("a consensus store", "an inference engine"), and this Part maps each role to a product.
- Stage ids are the global ids of §XV.1 (S0–S9). `60_X3`'s local five-step ladder is relabelled through §XV.11 (REQ-X5-10). In this Part "GCS" (Cloud Storage) names the object store, and "S3" is always a stage id.
- Numbers cite worksheet v4 (price book v2, GCP; `73_X13`) by line id (`H:<id>`, Appendix H) with scenario, unit and population (§0.1.6).
- Exa comparisons for this Part live in Appendix F only (Q-5, Q-14).

Sources: `Y13` §9.1 and §9.3; `60_X3` (criteria, numbers, §5.1–§5.3, DD1–DD3, D1–D16, failure drills, evolution); `62_X5` §2.1, §3 and §4; `Y13` §10 group H. Registered ids: the stack register is CT-380 (`60_X3`'s CT-X3-1); `60_X3`'s INV-X3-a, -b and -c are INV-194, INV-195 and INV-196 (§III.14).

## §XIV.1 Selection method, licence and maintenance gates

**The method** (`60_X3` D1). Each component in §XIV.3's matrix is scored on six weighted criteria and receives one recommendation, one runner-up and one measurable switch condition.

| Criterion | What is measured | Weight |
|---|---|---|
| Performance and cost at the design point | RAM bytes per document, CPU per page and per query, tail-latency risk, priced against §XII.4's price book | high |
| Contract fit | whether the product's semantics meet the contract unaided (fencing, determinism, read-at-`t_safe`, deny-before-top-k) | gate |
| Agent-buildability | hermetic local tests, a deterministic fake, compiler and type feedback, ecosystem familiarity, measured agent resolution rates | medium-high |
| Operational cost | processes to run, consensus groups, upgrade churn, managed-price premium | medium |
| Ecosystem and maintenance | licence class, last release, archived status, client maturity | gate plus medium |
| Operator preference | none on record | tie-breaker (G2 item H1) |

A product whose contract would have to be re-implemented around it fails contract fit: that is a build in disguise.

**The licence gate** (`60_X3` D2; the ADR-020 §2 model policy extended to software).

| Class | Examples | Rule |
|---|---|---|
| OSI-permissive | Apache-2.0, MIT, BSD, ISC, PostgreSQL, Zlib; dual-licensed software used under its permissive option (RocksDB under Apache-2.0) | allowed in the shipped stack |
| Weak copyleft | MPL-2.0 (OpenTofu, Hypothesis) | allowed unmodified, as tooling or a test dependency |
| Strong copyleft | GPL, AGPL | out of process only, unmodified, replaceable, never in the default reference stack |
| Source-available | BSL, SSPL, RSAL, ELv2 and vendor-specific licences | excluded |

- **Excluded at the time of selection** (`60_X3` F1, F2): ScyllaDB, Redis 8+, CockroachDB, Elasticsearch, Redpanda and Terraform under their current licences; MinIO, Kuzu and LocalStack because their repositories are archived.
- **Maintenance gate.** A dependency is not archived, has a commit within 90 days and a release within 12 months, unless an ADR accepts it with a replacement plan.
- **Upgrades.** A licence change in an upgrade blocks the upgrade, not the build: the pin holds until an ADR rules. Upgrades of bought engines pass the same release gates as model and index changes (§XII.1).
- **Executable form.** `cargo-deny`'s licence and source checks run the gate on every lockfile change (§XIV.3 addendum A1; REQ-X5-09, §XV.11).

**Switch conditions are metrics.** Every "switch when" in this Part names a K2 metric with an owner (§XII.2). The language switch (§XIV.2) is measured from S0 onward as the first-pass CI-green rate per ticket by language.

**Drills** (`60_X3` failure table). DR-1: an upstream relicenses → the licence gate fires on the lockfile change → hold the pin, write an ADR, swap through the adapter with the conformance suite green on the replacement (INV-195). DR-2: an upstream is abandoned → the maintenance gate flags it → ADR with a replacement plan; fork only if the conformance suite pins the behaviour (INV-195).

- **REQ-X3-02 (MUST)** `stage: S0` The licence gate (D2 [§XIV.1]) runs on every dependency change. *Acceptance:* introducing a source-available or in-process strong-copyleft dependency fails CI unless an ADR id is attached. *(source: `60_X3`)*
- **REQ-X3-03 (MUST)** `stage: S0` The maintenance gate flags archived dependencies or ones with no release in 12 months. *Acceptance:* a weekly job reports flagged rows, and each has an ADR within 30 days. *(source: `60_X3`)*
- **REQ-X3-19 (SHOULD)** `stage: S0` Upgrades of bought engines go through the same release gates as model and index changes. *Acceptance:* the gate log shows a K1 run for each engine upgrade. *(source: `60_X3`; gates §XII.1)*
- **REQ-X3-20 (MUST)** `stage: S0` Each switch condition in D3, D5, D6, D8, D9, D11 and D13 [§XIV.2, §XIV.4, §XIV.4, §XIV.5, §XIV.6, §XIV.7, §XIV.9] is a named K2 metric with an owner. This includes first-pass CI-green rate per ticket by language. *Acceptance:* the metric catalogue lint finds each. *(source: `60_X3`; metrics §XII.2)*

## §XIV.2 Language portfolio

**Recommendation** (`60_X3` D3, DD3; G2 item H1). Three languages, two process boundaries.

| Language | Where | Why |
|---|---|---|
| **Rust** | every service and engine: index engines, request runtime, derivation control, KE engines, job runtime, LLM gateway, fetch cells, extraction core, API gateway | no tracing GC on byte-priced paths; `std::arch` intrinsics for SIMD kernels; ownership checked at compile time |
| **Python** | inference-engine processes, the K1 and F6 evaluation harnesses (read-only over the tables), the Python SDK | the inference engine's batching and model coverage; the evaluation libraries |
| **TypeScript** | the render worker, the TypeScript SDK, the MCP adapter | the browser-automation library and the MCP SDK |

SQL is a query language inside the relational store and the in-process batch engine, not a fourth implementation language. Any other language in the shipped stack needs an ADR.

**The numbers that select it.**

| Quantity | Value · unit · population · scenario | Decision it drives |
|---|---|---|
| `H:index_ram_all` | 232.0 TB · bytes · serving-index RAM, all replicas and regions · design point | a language without a tracing GC on the index path, and byte-exact layouts: every 1% of overhead is priced on this line |
| `H:parse_cpu_ms` | 25.0 ms · CPU per page · processing budget · all scenarios | a native extraction core: a Python rule cascade measured 121 ms mean (CF-070; `21_D1` F11) |

**The boundaries.**
- **Python boundary:** the inference-engine process. Rust services call it through CT-016 (§VI.3), so no Python runs on the request path outside the GPU server. The evaluation planes read tables through pylance and never write production state.
- **TypeScript boundary:** the render worker. It is stateless and routes every request back to the Rust fetch gateway (§IV.5).
- **Cross-language contract:** the CT schema. Internal messages are authored as `.proto` files in `contracts/`, Rust types are generated into the `contracts` crate (prost, tonic), and the Python and TypeScript bindings come from pinned generators that pass the licence gate. The public API is one OpenAPI document checked against the CT types (addendum A4, §XIV.3; §I.2). Repository rules are §XV.4.

**Agent-buildability is measured, not assumed.** Every ticket carries its acceptance tests, every bought dependency has a fake (REQ-X3-04), and the compiler catches ownership, `Send`/`Sync` and exhaustiveness errors. The first-pass CI-green rate per ticket by language is recorded from S0 (REQ-X3-20).

- **Runner-up:** Go for the control-plane services only (J1 gateway, I4 controllers, registries); engines stay in Rust.
- **Switch when:** at the end of S1, Rust tickets' first-pass CI-green rate is below 0.7× that of Python tickets over ≥ 30 tickets, and post-mortems attribute more than 50% of the failures to language mechanics (borrow, lifetime, async). The switch applies to the control plane only (drill DR-8).
- **Failure mode:** slow compiles stall agent iteration. *Mitigation:* crate-level granularity, `cargo check` in inner loops, a feature-gated binary, a shared compiler cache (addendum A1).
- **Invariant:** INV-194 (every boundary is a CT-typed process boundary or an adapter trait).

- **REQ-X3-05 (MUST)** `stage: S0` Services and engines are Rust; Python is limited to the inference-engine processes, K1/F6 harnesses and the Python SDK; TypeScript to the render worker, the TypeScript SDK and the MCP adapter. *Acceptance:* a repository lint maps every source tree to a permitted language. *(source: `60_X3`)* *rewritten by Q-43(b)*
  - *Amended by O6-decomposability-11 (REQ-X9-28, -29; row 26):* Python and TypeScript are also permitted in the SC-034 façade conformance suites, test-only trees that drive the official OpenAI Python and TypeScript SDKs against the façades at S7. Nothing in them ships. *Acceptance:* the language lint maps each conformance-suite tree to this clause.
- **REQ-X3-06 (MUST)** `stage: S0` CT types live in one `contracts` crate. Protobuf and OpenAPI artefacts are generated from or checked against it. *Acceptance:* a schema-diff check in CI. *(source: `60_X3`; IDL direction `62_X5` A4)*
- **REQ-X3-18** — removed (Q-43(b))

## §XIV.3 Build the engines, buy the commodities: the component matrix

**The rule** (HD-4 made operational; `60_X3` §5.1, D4). Build a component when any one of three tests holds:
- **Contract is mechanism.** Its contract *is* the mechanism: deny before top-k, integer-deterministic scoring, read-at-`t_safe`, the step protocol with two ledgers.
- **Cost lever.** It is one of the four largest cost levers in §XII.4: RAM bytes per document, extraction, render decisions, model routing.
- **Workaround test.** An off-the-shelf product would need its semantics re-implemented around it.

Buy when the contract is a commodity semantics that a mature, permissively licensed product implements and a conformance suite can check: create-only object writes, strict-serializable compare-and-swap with leases, relational transactions, a Raft-replicated ordered KV, batched transformer inference, a headless browser, DNS recursion. Libraries inside built engines (async runtime, RPC, TLS, bitmaps, Arrow, compression, HTTP parsing) are bought.

**The adapter rule** (`60_X3` D1). Every bought stateful component is reached only through an adapter trait in `adapters/*`, which has:
- a **conformance suite**, derived from the owning section's contract and run against every backend;
- a **fake** (in-memory or embedded), used in unit tests and in v0;
- a **switch metric** owned by K2.

The suites test what the technologies do not promise: create-only writes and last-writer-wins on the object store; lease expiry and revision fencing on the consensus store; `SKIP LOCKED` fairness and visibility on relational queues; compare-and-swap linearizability under concurrent batch puts on the crawl-state KV; the table format's conflict matrix against `24_E1` D6(4) (§VI.1). A fake that passes a test the real backend fails is a bug in the fake (INV-194).

**The matrix** (`60_X3` §5.2; entry stages relabelled per §XV.11). "Switch" names the decision whose condition applies, or the condition itself.

| # | Component (owner) | Decision | Recommendation | Lang. | Entry stage | Runner-up | Switch when |
|---|---|---|---|---|---|---|---|
| 1 | Object storage (§VI.1, §VIII.5) | buy | GCS (Cloud Storage) through the `object_store` crate; local filesystem backend in v0 | — | S0 (local), S8 | Amazon S3 or Azure through the same crate | price or portability needs outside GCP (Q-43(a)) |
| 2 | Table format (§VI.1, §VI.2, §VII.1) | buy format, build commit handler | Lance, pinned stable `data_storage_version`; external manifest store on CT-358 | Rust | S0 | Iceberg with vertical partitioning | §XIV.4 |
| 3 | Derivation control: registry, planner, committer (§VI.2) | build | per `25_E2` D1, D7, D8 | Rust | S0 | — | — |
| 4 | Executors and work transport (§VI.2, §VI.4) | build workers; buy queue store | Rust worker binary; PostgreSQL lease queues (`SKIP LOCKED`); KEDA PostgreSQL scaler | Rust | S0 (KEDA S8) | managed queues; Ray Data actors for GPU stages | §XIV.4 |
| 5 | Relational batch: side tables, ER blocking joins, audits | buy engine | DataFusion in-process, per bucket | Rust | S0 (ER at S1) | Spark | §XIV.4 |
| 6 | Coordination, CT-358 (§XII.2) | buy | etcd: 1 node in v0, 5 voters across 3 AZs at the design point | Go server | S0 | FoundationDB | §XIV.5 |
| 7 | Removal quorum (§XII.3; ADR-048) | buy consensus, build service | a separate etcd cluster: 2 home + 2 us-east4 voters + witness (us-west1) | Rust service | S5 | — | §XIV.5 |
| 8 | Transactional stores: job store, credit ledger, keys, registries, metering, queues | buy | PostgreSQL self-run on GKE (Q-44(d)), one cluster per role at the design point; application-level sharding | — | S0 (per role S8) | Cloud SQL for PostgreSQL or AlloyDB (PostgreSQL wire protocol, so no proprietary API on the core path; `65_X6` §5 row 8) | per-role scaling; a role's operations effort exceeds its managed premium once priced (`65_X6` §5 row 8) |
| 9 | Crawl-state KV (ADR-007 D5) | buy | TiKV ×3 behind `CrawlStateStore`; embedded RocksDB backend before S8 | Rust client | S0 (RocksDB), S8 (TiKV) | Bigtable | §XIV.5 |
| 10 | Lexical index (§VIII.1) | build | custom crate | Rust | S0 (oracle mode) | Tantivy | §XIV.6 |
| 11 | Vector index (§VIII.3) | build | custom crate; SIMD via Rust intrinsics | Rust | S0 (flat exact scan) | FAISS through FFI; DiskANN or SSD lists for T2 | §XIV.6 |
| 12 | Filter and specialised indexes (§VIII.4) | build on roaring-rs | custom | Rust | S0 | — | — |
| 13 | Build, shard, tier, publish; shard servers (§VIII.5) | build | manifests in GCS; registry head on etcd | Rust | S0 | whole-engine adoption (Vespa) | rejected (§XIV.6) |
| 14 | Request runtime, routing, fusion, rerank orchestration, hydration (Part IX) | build | typed plan executor on tokio; tonic RPC | Rust | S0 | — | — |
| 15 | KE query engine and projections (§VII.5) | build | partition servers reusing the lexical, vector and filter crates | Rust | S1 | QLever as an optional C2 analyst projection | §XIV.6 |
| 16 | KE construction (§VII.2–§VII.4) | build | Rust jobs on DataFusion; LLM extraction through CT-016 | Rust | S1 | Spark for cross-bucket shuffles | §XIV.6 |
| 17 | Model-serving engine (§VI.3) | buy engine, build envelope | vLLM for every role; CT-016 gateway in Rust | Python (engine) | S0 | TEI for encoder sub-pools; SGLang for generation | §XIV.7 |
| 18 | LLM gateway data plane (§X.4) | build | Rust: routing, compliance filter, ledgers, quota broker | Rust | S2 | LiteLLM proxy; Envoy-based AI gateway | §XIV.8 |
| 19 | Durable job runtime (§X.4) | build | controllers over PostgreSQL ledgers | Rust | S3 | Temporal | §XIV.8 |
| 20 | Fetch cells and egress gateway (§IV.1–§IV.4, §IV.6) | build | hyper, rustls, hickory resolver client | Rust | S0 | — | — |
| 21 | DNS tier (§IV.4) | buy | Unbound (BSD-3) per zone | — | S8 | — | — |
| 22 | Render fleet (§IV.5) | buy browser, build worker | Chromium via Playwright; service workers blocked; every request routed to the gateway | TypeScript | S0 | CDP from Rust (chromiumoxide) | §XIV.9 |
| 23 | HTML extraction core (§V.1) | build | native page-type-routed rules on html5ever or lol-html; Trafilatura only as the evaluation baseline | Rust | S0 | — | REQ-D1-21 fails → profile; never Python in production |
| 24 | PDF and OCR tiers (§V.1) | buy models and tools | P0 text layer in Rust; P1 Docling (MIT); P2 an olmOCR-class model on the shared GPU pools | Python on GPU pool | S0 (P0) | — | olmOCR-class maintenance state |
| 25 | API gateway, limiter, spend leases, metering (§XI.1) | build | axum and hyper behind a cloud load balancer; in-memory GCRA shards; metering spooled into PostgreSQL | Rust | S0 | Envoy at the edge | edge TLS or HTTP/3 needs |
| 26 | Developer surfaces (§XI.2) | build spec, buy generator | one OpenAPI source; SDKs in Python and TypeScript; MCP adapter on the official TypeScript SDK; the official OpenAI Python and TypeScript SDKs as test-only conformance clients for the SC-034 façades (REQ-X9-28, -29), never shipped and subject to the §XIV.1 licence gate | Python, TS | S0 (OpenAPI), S4 (SDKs, MCP), S7 (façade conformance) | — | — |
| 27 | Observability (§XII.2) | buy | OpenTelemetry instrumentation; Prometheus; Jaeger (all Apache-2.0) | — | S0 | managed equivalents | — |
| 28 | Evaluation and quality planes (§XII.1, §VII.6) | build harness, buy libraries | Python on Polars and pylance; Label Studio (Apache-2.0) for labels | Python | S0 | — | — |
| 29 | Infrastructure | buy | Kubernetes (GKE Standard) + KEDA; OpenTofu (MPL-2.0); GCP as the reference cloud (us-central1, us-east4; GKE Standard), DWS calendar-mode reservations for migration blocks, GPU clouds as overflow (Q-43(a), ADR-075) | — | S8 | — | H3 ruled at G2: GCP (Q-43(a)) |
| 30 | Code context (§X.5) | build index, buy parser | tree-sitter (MIT) | Rust | S4 | — | — |
| 31 | Billing provider (§XI.1) | buy | a payments provider at the CT boundary | — | S0 (metering boundary) | — | — |

**The X5 addendum rows** (`62_X5` §3.2; G2 took each default (Q-43(e)); REQ-X5-08, §XV.11). They close the marks X4 left for X3 that X3 did not decide (§XV.11).

| Row | Concern (mark) | Recommendation | Runner-up | Switch when | Source |
|---|---|---|---|---|---|
| A1 | Build system (X3-b) | a Cargo workspace for every Rust crate and the one binary; uv with `uv.lock` (`--locked`) for Python; pnpm with `--frozen-lockfile` for TypeScript; a thin root task file; `rust-toolchain.toml` pins the compiler; CI builds `--locked` and `--frozen` offline against a mirrored registry; `cargo-deny` with `multiple-versions = "deny"`; a shared `sccache`; the repository host's runners for L1–L3 plus one self-hosted GPU runner on the `ref` host (HP-1) | Bazel with rules_rust and the Python and JavaScript rule sets | a warm-cache CI run for a one-crate change exceeds 15 min p50 for two weeks, or a non-hermetic build (the same lockfiles giving different `artifact_key` outputs) recurs more than once a month after a fix | `62_X5` §3.2 A1 |
| A2 | Local substrate (X3-k, local half) | the binary runs natively in `dev` and `ref`; PostgreSQL and etcd run as OCI containers from one Compose-spec file per profile (`deploy/profiles/{dev,ref,ref2}`), runnable by Docker Compose or Podman Compose; a second service set starts the three-voter etcd for fencing tests; `sim` uses no containers | native binaries under a process supervisor | the `ref` host cannot run a container runtime, or bring-up from a clean checkout exceeds 5 min | `62_X5` §3.2 A2 |
| A3 | LLM providers (X3-i) | two negotiated provider contracts behind the one gateway adapter, Anthropic primary and OpenAI secondary for classes S, M and F, plus the self-hosted Websets model pool on vLLM; routing weights are policy (CT-I4-6) set by K4 at each price-book version; the capacity basis stays UNVERIFIED (OQ-287) | the reverse primary, or a third provider or serverless open-weights capacity as overflow | a price-book version makes the secondary ≥ 10% cheaper on a class carrying ≥ 5% of COGS; negotiated peak capacity at the primary covers < 60% of the `provider_ratio_peak` requirement | `62_X5` §3.2 A3 |
| A4 | IDL direction and generators (X3-a) | internal CT messages authored as `.proto` in `contracts/`; Rust generated with prost and tonic; Python and TypeScript from pinned generators that pass the licence gate; one public OpenAPI document checked by REQ-X3-06's schema diff | Rust types as the source, exporting protobuf and OpenAPI | generated Rust types block a required representation (for example zero-copy views) on more than 3 CT rows | `62_X5` §3.2 A4 |
| A5 | Model picks left open (X3-h) | no model named; each open role is filled by bake-off at its first work package: extraction (≤ 1.5B) at S1-B, the KE statement verifier (≈ 0.4B NLI) at S2-B, the small Websets model (≈ 8B) at S2-A/S3-C; candidates are off-the-shelf (HD-9), permissively licensed, servable by vLLM with structured outputs and gated by K1 (M-class report); same-family candidates preferred | name the models now from the plane notes' size classes | G2 asks for named models before S0 | `62_X5` §3.2 A5 |

**Trade-offs at the matrix level.**

| Option | Why chosen or not | Switch when | Decision |
|---|---|---|---|
| Contract-first custom engines with oracle modes | the engine contracts carry four properties no product offers together (§XIV.6) | — | chosen (`60_X3` D4) |
| Whole-engine adoption (Vespa, OpenSearch, Qdrant; a graph database for the KE) | fails contract fit | never for the serving path | rejected |
| Library-first (Tantivy plus FAISS in our shard servers) | reduces to the custom engines plus integration cost | per-engine switches in §XIV.6 | runner-up per engine |
| Pick per note, ad hoc | recreates multi-engine drift (CF-032) | — | rejected (`60_X3` D1) |
| One platform for everything (a distributed SQL database) | fails the licence gate or contract fit | — | rejected (`60_X3` DD2) |

- **REQ-X3-04 (MUST)** `stage: S0` Every bought stateful component has an adapter trait, a fake and a conformance suite run against every backend. *Acceptance:* CI runs each suite on the fake; nightly runs it on each real backend; both pass. *(source: `60_X3`; INV-194)*
- **REQ-X3-16 (SHOULD)** `stage: S0` No proprietary cloud API is called outside an adapter. *Acceptance:* a dependency lint on the core crates. *(source: `60_X3`)*
   - *Raised to MUST by REQ-X6-11 (Q-43(a)):* the core path calls no proprietary cloud API except through an adapter with ≥ 2 conformance-tested backends; this REQ's lint is REQ-X6-11's dependency lint.
- **REQ-X6-11 (MUST)** `stage: S0` No proprietary cloud API is called from the core path, except through an adapter with ≥ 2 conformance-tested backends (`object_store`, `CrawlStateStore`). GCS create-only writes are proven by the adapter's create-only test. *Acceptance:* a dependency lint over core crates; the `object_store` create-only conformance test passes on GCS and the local backend. *(source: `65_X6`; ADR-075; CT-391)*

## §XIV.4 Table substrate and derivation execution

**Tables: Lance** (`60_X3` D5; closes OQ-131; CL-177).
- **Format.** Lance on GCS for every versioned table: observations, `docs`, derived columns, KE tables, history metadata. It is the only candidate format with native two-dimensional fragments today (`60_X3` F3), which §VI.2's derived-column model uses.
- **Pinned storage version.** Every writer uses one pinned stable `data_storage_version`. A writer with another version refuses to start.
- **Fenced commits** go through Lance's external-manifest-store option, implemented over CT-358 as an etcd compare-and-swap on `(table, expected version, committer epoch)` (§VI.1).
- **Stable row ids** are enabled at creation, because migrating later requires quiescing writers and dropping indices.
- **No Lance secondary indices on serving paths.** The index engines are separate (§XIV.6), and Lance indices still address rows by position.
- **Invariants:** INV-1, INV-2, INV-3 (§III.14).

| Option | Why not | Switch when |
|---|---|---|
| Iceberg v3 with vertical partitioning (one table per column family) — runner-up | a key join on every read that needs two families; v4 column files are not adopted | Lance breaks read compatibility of the pinned storage version or fails `24_E1` D6(4)'s conformance cases; or Iceberg v4 column files are adopted, two independent writers pass the same conformance suite, *and* Lance's release cadence costs more than one engineer-week per quarter in adapter churn |
| Delta | the same shape as Iceberg with a serial log | — |
| A wide-column KV | fails cost against object storage (`24_E1` D6) | — |

Failure mode (`60_X3` DR-3): a Lance upgrade changes commit or conflict behaviour → the conformance suite plus a shadow-commit replay catches it → stay on the pin and report upstream (INV-3).

**Derivation execution** (`60_X3` D6; closes the technology half of CF-032 under ADR-011).
- **One control layer** in Rust (registry, planner, committer), per §VI.2.
- **Three executor kinds**, none a separate engine: (i) a Rust worker binary per CPU stage group, leasing work descriptors; (ii) the shared GPU pools through CT-016 as warm model-resident servers (§VI.3); (iii) the LLM gateway for selective extraction (§X.4).
- **Work transport.** Leased per-class queues are PostgreSQL tables consumed with `SKIP LOCKED`. Each message points to a 1,000–5,000-row descriptor, so queues carry pointers only (HD-2). At design-point ingest this is under 10³ messages/s per stage class (`60_X3` N5, derived from `H:success_per_day` = 7.64×10⁹ fetches/day, design point). KEDA's PostgreSQL scaler scales workers on first-delivery age and backlog (§VI.4).
- **Relational batch** (aggregate side tables, ER blocking joins, audits) runs in DataFusion inside the worker, per bucket.
- **Not in the C0 default stack:** Spark, Flink, Ray.

| Option | Why not | Switch when |
|---|---|---|
| A streaming engine plus a batch engine | two code paths for one column (ADR-011) | — |
| Ray Data as the executor | Python-first; a cluster fault model; duplicates the planner's backpressure | GPU-stage runner-up: the write-pool utilisation stays below 0.7 for a week because of executor leasing (not demand) → Ray actors for GPU stages only |
| Spark Structured Streaming | does not fit ADR-011's single planner path | a cross-bucket shuffle cannot meet the ≤ 24 h projection rebuild SLO (§VII.1) → Spark for that job class only, as an executor |
| Pub/Sub (managed queue) plus our workers — runner-up | equivalent, but cloud-proprietary and needs an emulator in tests | queue throughput needs more than 5×10³ messages/s per class |

Failure mode: a hot queue table bloats from dead tuples → partition queue tables by class and day, drop whole partitions, alarm on autovacuum lag in K2.

- **REQ-X3-07 (MUST)** `stage: S0` Lance tables are written with one pinned stable `data_storage_version`, stable row ids enabled at creation, and commits through the CT-358 external manifest store. *Acceptance:* a writer with a different storage version refuses to start; the `24_E1` D6(4) conflict cases pass. *(source: `60_X3`; §VI.1)*
- **REQ-X3-08 (MUST)** `stage: S0` No Spark, Flink or Ray process is part of the C0 default stack. Executors share one planner code path (ADR-011). *Acceptance:* the deployment manifest lint; REQ-E2-14's restart test. *(source: `60_X3`; ADR-011; REQ-E2-14 in §VI.2)*

## §XIV.5 Coordination, ledgers and the crawl-state store

**One consensus technology for pointers, one relational database for ledgers, one table format for truth** (`60_X3` DD2, D7). Each kind of state gets one product, so each failure semantics has one owner.

| State | Need | Product |
|---|---|---|
| Pointers and epochs (crawl ownership, committer epochs, release registry head, KE promotion, oracle high-water mark, relay, scheduler and partition leases) | strict serializability, leases, watches; ≈ 2–3×10² linearizable writes/s in the home region (`60_X3` N3 from `53_K2` N8; not a worksheet row) | **etcd**, one 5-voter cluster across 3 AZs per home region |
| Removal quorum: suppression records, the deny-epoch head | durable acknowledgement in two regions (INV-4) | a **separate etcd cluster**: 2 home voters, 2 us-east4 voters and a witness in us-west1, election timeouts tuned to cross-region RTT (ADR-048; ADR-074; §XII.3) |
| Ledgers and job records | multi-row transactions with conditional commits; ≈ 1,500 job steps/s (`45_I4` §10) | **PostgreSQL**, one cluster per role: the job store per region sharded by `team_id`; a home-region control database (keys, credit ledger, registries, metering aggregates); work queues |
| Bulk derived data | immutable manifests, column patches, a conflict matrix | **Lance** (§XIV.4) |

**Watches are doorbells only.** Every correctness decision re-reads linearizably. During an etcd brown-out holders poll at the view-freshness interval (3 s, §IV.4) and self-fence on staleness (`60_X3` DR-5; INV-12).

**Switch when** (etcd): the removal quorum's records exceed 4 GiB (half of etcd's suggested 8 GiB; ≈ 4.5×10⁷ records at 96 B) → keep only the log tail and the epoch head in etcd and materialise records per region in PostgreSQL as a deterministic state machine; or coordination writes exceed 5×10³/s → shard namespaces across clusters. Not chosen: FoundationDB (a third consensus technology for no requirement etcd misses), ZooKeeper (a JVM), distributed SQL (source-available, or cross-shard transactions that `team_id` sharding avoids).

**The crawl-state KV** (`60_X3` D8 as corrected by `62_X5` §2.1 and D4, re-checked on GCP by `65_X6` D4; closes CF-002's product question; G2 item H2, default accepted; confirmed self-run at the review gate, Q-44(d), which closes OQ-434).
- **Trait.** `CrawlStateStore` (CT-391, ADR-075) encodes ADR-007 D5's five operations: batched lookups and inserts per vbucket, exactness, conditional per-key writes, ordered range reads, bulk rebuild (§IV.1).
- **Before S8:** an embedded **RocksDB** backend (Apache-2.0 option). One process owns all vbuckets, so stale-write rejection is a local compare under the vbucket's epoch.
- **N4, the load it must carry** (`60_X3` N4; E5; not a worksheet row): ≈ 3.5×10⁵ exact lookups/s (7×10⁵ at the p75 link count) and ≈ 2×10⁵ writes/s (attempt-state updates, metadata touches and inserts), design point.
- **From S8:** **TiKV** on GKE on the storage-dense node class (z4m-highmem-48; `65_X6` D4), with keys prefixed by vbucket (4,096) so that a batch touches few Raft regions; vbuckets are owned whole by crawl cells, one node and one egress gateway each: `H:crawl_cells_provisioned` = 42 cells (`H:crawl_cells_active` = 39 plus 3 spares), ≈ `H:vbuckets_per_cell` = 105 vbuckets per active cell (design point; `70_X10` D1; ADR-078 item 1); Raft ×3 for the core; fencing writes through compare-and-swap in atomic mode or, if that costs more than 2× write throughput, through TxnKV batches that write the per-vbucket fence key; rebuilds by SST import.

| Quantity | Value · unit · population · scenario | Decision it drives |
|---|---|---|
| `H:kv_state_bytes` | 160.2 TB · bytes · crawl-state KV, one copy (core + near-dup state) · design point | an ordered, replicated, NVMe-resident KV; FoundationDB (tested to 100 TB) is excluded with margin |
| `H:kv_stored_bytes` | 439.7 TB · bytes · stored (core × 3, near-dup × 2) · design point | one replication factor per sub-line (ADR-071 §1) |
| `H:kv_nodes` | 16 · nodes (z4m-highmem-48) · KV NVMe nodes, write region · design point | the self-run fleet size |
| `H:kv_nodes_uniform_x3` | 18 · nodes · if the near-dup state also takes ×3 · design point | switch value when TiKV must hold the near-dup tables in its ×3 Raft groups (`62_X5` §2.1; G2 q-candidate) |
| `H:cost_kv_fleet` | $115.2k · USD/month list (committed $59.0k, `H:cost_kv_fleet_committed`) · KV fleet · design point, price book v2 | self-run over managed: Bigtable as a zone-redundant pair costs $140.9k list and $110.2k committed (`H:scenario_kv_bigtable_list`, `H:scenario_kv_bigtable_committed`), 1.2× and 1.9× (`65_X6` D4) |

| Option | Why not |
|---|---|
| Bigtable — runner-up | 1.2× list, 1.9× committed (zone-redundant pair; `H:scenario_kv_bigtable_*`) and a proprietary data API in the core path; only a single cluster reaches price parity, and it accepts that a zone event stalls crawling (`65_X6` D4) |
| FoundationDB | tested only to 100 TB, below one copy |
| Cassandra | Paxos lightweight transactions on every fenced write |
| ScyllaDB | source-available licence |
| Owner-local embedded store in crawl cells with object-store checkpoints | changes ADR-007's ×3 role and puts non-owner reads on crawl cells; left as a measured evolution after S8, not decided |

**Switch to the managed runner-up when:** S8 load tests show TiKV cannot sustain 2× N4's write rate on the priced fleet; the `tikv-client` crate lags a needed server feature for more than two quarters; the measured operations effort of the TiKV fleet costs more than the committed gap (≈ $51k/month); or Bigtable's measured conditional-write factor is ≤ 1.5 and the operator accepts a single cluster for crawl state (`65_X6` D4). Failure mode: the Rust client is immature → one adapter, a conformance suite with concurrent compare-and-swap and batch-put cases, a nightly suite against a TiKV playground, and a thin sidecar over TiKV's Go client as the bounded fallback. Drill (`60_X3` DR-6): atomic compare-and-swap halves throughput → TxnKV fence-key batches, else the runner-up (INV-26).

- **REQ-X3-09 (MUST)** `stage: S0` CT-358 runs on etcd. Watches are never the sole trigger of a correctness decision. *Acceptance:* with watches disabled, the fencing drills (C4 zombie owner, G5 registry CAS) still pass by polling. *(source: `60_X3`; CT-358 in §III.15)*
- **REQ-X3-10 (MUST)** `stage: S8 (RocksDB backend at S0)` — TiKV enters at S8 (`62_X5` §4). The `CrawlStateStore` conformance suite covers ADR-007 D5's five operations, plus concurrent compare-and-swap under batch puts. It passes on the RocksDB and TiKV backends. TiKV atomic-mode throughput is measured at S4 [`60_X3`'s local label; X4 stage S8, §XV.11]. *Acceptance:* a suite report plus a load report at 2× N4 [§XIV.5]. *(source: `60_X3`; ADR-007; sizes per `62_X5` §2.1)*
   - *Amended by REQ-X6-09 (Q-43(a)):* the suite also runs against Bigtable, the ruled managed runner-up, before S8, and records the measured conditional-write factor that replaces `bt_cas_write_factor`.
- **REQ-X6-09 (MUST)** `stage: S8` — it is an S8 entry criterion, recorded with MG-PROD (§XV.1), because the measured factor decides the S8 backend. The `CrawlStateStore` conformance suite runs against TiKV, and against Bigtable as the named runner-up, before S8. It records the measured conditional-write cost factor that replaces `bt_cas_write_factor`. *Acceptance:* the suite's report lists both backends and the factor. *(source: `65_X6`; ADR-075; CT-391)*

## §XIV.6 Index and Knowledge Engine engines

**Why the engines are custom** (`60_X3` DD1, D9). The indexing and serving contracts carry four properties that no off-the-shelf engine offers together:
- byte-identical regional materialisation, from pure builds and integer scoring (§VIII.3);
- per-document agreement across the lexical, vector and filter views of one release (§VIII.5);
- the deny-set check before shard top-k (INV-4);
- read-set binding of every shard call (INV-11; §III.6).

A library such as Tantivy scores with BM25 over local statistics, so global statistics would have to ship as term weights, and T2 paging with certified impact prefixes, fixed-point scoring and the URL-ordered docid space shared with the filter view would be ours anyway. FAISS's binary indexes are Hamming-only, while the vector engine needs float-query asymmetric scoring and three integer stages. "Buy" reduces to "build around", which fails the workaround test.

**What makes custom safe for agent-built code.**
1. **Oracle modes.** Every custom engine ships an exact mode: exhaustive BM25 over all postings, flat exact int8 or float scan, forward-scan filters. Rank-safety and recall tests compare each optimised path against it on generated corpora, so every pruning, compression or tiering change is a refactor checked by property tests (INV-196).
2. **v0 runs the oracle.** At `H:served_docs` = 5.00×10⁶ docs (v0) the index is `H:index_ram_per_replica` = 2.31 GB per replica (v0), so S0 ships oracle mode as its production mode and later stages add optimised paths behind the same shard contract.
3. **External libraries are test oracles, not dependencies.** FAISS flat search cross-checks recall offline; Tantivy cross-checks analyser-independent BM25 on toy corpora.

**Bought libraries inside:** roaring-rs (bitmaps), a zstd binding (packs), tokio and tonic (shard RPC), Rust `std::arch` intrinsics (fast-scan and popcount kernels).

**Switch when.**
- **Lexical:** at S8 the custom crate misses its p99 budget or its 2.0 B/posting size target by more than 25% after one optimisation cycle → trial Tantivy behind the same shard contract on T1 and T2 only.
- **Vector:** the custom kernel trails FAISS by more than 20% QPS at equal recall on the vector benchmark harness → link FAISS's kernel. T2 moves off RAM only at §VIII.3's trigger, or when a K1-gated T2 slice regresses below Q-39(c)'s 0.90 floor.

**KE engines** (`60_X3` D10; closes OQ-168, OQ-194, OQ-217).
- **Serving.** §VII.5's partition servers are Rust services holding projections built from Lance tables: adjacency and attribute postings on roaring-rs, alias full-text on the lexical crate, entity vectors on the vector crate, geo and series on the filter crate. One custom engine family serves both stacks; HD-1's separate serving engines are separate deployments of shared code.
- **The plan IR and planner are custom.** Worst-case-optimal joins are not built.
- **ER batch.** Blocking joins and candidate generation run on DataFusion per bucket; the ANN blocking route uses the vector crate; clustering is a custom batch job.
- **Analyst access.** An optional SPARQL projection on QLever (Apache-2.0) is a C2 extension built from the same tables, never truth and never on the serving path.
- **Model class per extraction template** is not a technology choice: §VII.6's per-predicate bake-off decides it, and vLLM serves every candidate class.
- **Not chosen:** a property-graph database or an RDF store as the engine (rejected as the system of record by §VII.1, and as serving engines they break the single `t_safe` watermark per partition; Kuzu is archived and Neo4j's community edition is GPL-3.0 in process); composed per-projection products (five consistency domains). Runner-up for ER only: Spark if one bucket's join exceeds one node.
- **Failure mode:** a projection rebuild exceeds the 7-day base window → parallel per-bucket DataFusion rebuilds under a K2 rebuild-time SLO of ≤ 24 h.

Drill (`60_X3` DR-7): an optimised path diverges from its oracle in a rare case (block-max bounds with negative IDF, for example) → the oracle-equality gate blocks the release → property-test minimisation (INV-196).

- **REQ-X3-11 (MUST)** `stage: S0` Each custom index engine has an oracle mode. Optimised paths ship only with oracle equality on the conformance corpus. *Acceptance:* a release-gate check. *(source: `60_X3`; INV-196)*

## §XIV.7 The model plane

**One inference engine for every role** (`60_X3` D11). vLLM processes serve every model set:
- the embed runner (Qwen3-Embedding-0.6B);
- the classify and score runner (a MiniLM light reranker; Qwen3-Reranker-0.6B as the heavy reranker);
- the generative runner (claim extraction, the self-hosted verification pool, `verify-small`).

Prefix caching and structured outputs are on where §VI.3 and §X.4 call for them. The three roles `60_X3` does not name (extraction ≤ 1.5B, the KE statement verifier ≈ 0.4B NLI, the small Websets model ≈ 8B) are filled by bake-off under addendum A5 (§XIV.3).

- **Envelope.** CT-016's envelope, admission, priorities, lending and certificates are Rust (§VI.3).
- **Certificates.** Each model-set certificate records the vLLM version, the attention backend and the GPU class. An engine upgrade is a model-set change that passes K1 gates (§XII.1) and runs as a migration (§VIII.2).
- **CI.** A deterministic fake model server implements CT-016 (hash-seeded vectors, fixed logits), so contract tests need no GPU. A nightly job on the GPU runner runs the real small models (§XV.8).
- **Pools at the design point** (for scale, not selection): `H:write_gpus_provisioned` = 448 GPUs (C0 write path), `H:read_gpus_provisioned` = 335 GPUs (all regions), `H:llm_lane_gpus` = 45 GPUs (self-hosted Websets model pool), design point.

| Option | Why chosen or not | Switch when |
|---|---|---|
| vLLM for every role | one engine; continuous batching, prefix caching, broad model coverage | — (chosen) |
| TEI for encoders plus vLLM for generation — runner-up for the embedding sub-pool | a second engine, and TEI cannot serve the heavy reranker | TEI beats vLLM by more than 20% tokens/s per GPU at equal p99 on the model-plane benchmark for the embedding profile |
| Triton with compiled backends | a compilation step per model and more operational surface | — |
| In-process Candle in Rust | batching and paging would be a build | — |

Drill (`60_X3` DR-4): a vLLM upgrade shifts scores → certificate mismatch and K1 canaries → roll back the model set; upgrade as a migration (INV-11). Invariants: INV-11 (the model set is in the read set), HD-9 (off-the-shelf weights only).

- **REQ-X3-12 (MUST)** `stage: S0` The model-set certificate records the vLLM version, attention backend and GPU class. An engine upgrade is a model-set change through K1 gates. *Acceptance:* a certificate-schema check; the upgrade drill DR-4 [§XIV.7]. *(source: `60_X3`; §VI.3)*

## §XIV.8 Agentic runtime and LLM gateway

**Hand-rolled, confirmed** (`60_X3` D12; DI-377, DI-393; RK-179).
- **Job runtime.** §X.4's controllers, step protocol and two ledgers are Rust over the PostgreSQL job store (§XIV.5).
- **LLM gateway.** The data plane is a Rust HTTP client pool with §X.4's routing and quota broker. Providers sit behind one adapter, so multi-provider capacity is configuration. The provider recommendation is addendum A3 (§XIV.3): two negotiated contracts plus the self-hosted pool, with the capacity basis labelled UNVERIFIED (OQ-287).
- **Structured outputs** use the providers' JSON-schema modes, or vLLM's structured outputs for self-hosted models.
- **No agent framework in the product path.** The controllers *are* the state machine. Graph and state-machine frameworks and multi-agent chat frameworks may appear only in offline K1 experiments.

| Option | Why not | Switch when |
|---|---|---|
| A Temporal-class engine plus a framework — runner-up for the runtime | history caps against ≈ 60 MB payloads | §X.4's own runtime switch |
| DBOS-style checkpoints | as argued in §X.4 | — |
| An open-source LLM proxy (LiteLLM, an Envoy-based gateway) — runner-up for the gateway | lacks the two ledgers and the deadline and criticality routing | it accepts our policy and ledger hooks (§X.4's switch) |

Failure mode: an agent-built controller loses determinism across deploys → `controller_version` pinning and replay tests (§X.4). Invariants: INV-16, INV-12, INV-6.

- **REQ-X3-13 (MUST)** `stage: S2 (runtime at S3)` — the gateway half is built at S2 and the runtime at S3 (§0.1.4). The job runtime and LLM gateway are in-house per `45_I4` D1 and D7 [§X.4]. No agent framework is a runtime dependency of the product path. *Acceptance:* the stack-register lint. *(source: `60_X3`)*

## §XIV.9 Acquisition, processing, platform and cross-cutting technologies

**Acquisition and processing** (`60_X3` D13).
- **Fetch cells and egress gateway:** Rust on hyper with rustls (certificate verification on), h2 by ALPN, and hickory as the stub resolver client (§IV.4).
- **DNS tier:** Unbound caching recursors per zone (§IV.4).
- **Render:** Chromium driven by Playwright in a TypeScript worker (§IV.5):
  - one browser per sandbox, single-use contexts;
  - service workers blocked (`serviceWorkers: 'block'`);
  - `context.route('**/*')` forwards every request to the owning cell's gateway and fulfils it from the gateway's response;
  - WebSockets refused unless the gateway proxies them;
  - the browser's namespace has no network route, so a missed interception fails closed;
  - a managed browser service is allowed for the evaluation pool and in v0 under §IV.5's INV-C5-a condition.
- **Extraction:** a native Rust core (html5ever DOM; lol-html for streaming pre-passes). Trafilatura (Apache-2.0) runs only in the K1 extraction harness as a baseline (§V.1).
- **PDF:** the P0 text layer is a Rust binding to a PDFium-class library, chosen under the licence gate (its licence is to be confirmed; `60_X3` open question 7). P1 and P2 run on the shared GPU pools in Python: Docling (MIT) and an olmOCR-class model (Apache-2.0) under ADR-019 §4's C2 budget.

| Render option | Why chosen or not | Switch when |
|---|---|---|
| Playwright (TypeScript) | intercepts every context request, including service-worker-owned ones, and can block service workers | — (chosen) |
| Raw CDP from Rust (chromiumoxide) — runner-up | slower release cadence; less familiar to agents | Playwright's per-context overhead adds more than 10% to §IV.5's measured cost per render, or an interception gap appears that the conformance page set cannot close |
| A managed browser everywhere | ≈ 4.5× the cost at the design point (§IV.5) | — |

Drill (`60_X3` DR-9): a render request escapes interception → the conformance page set detects it → quarantine the render profile (INV-C5-a).

**Platform and cross-cutting** (`60_X3` D14).
- **API gateway (§XI.1):** Rust (axum, hyper) behind a cloud load balancer; the GCRA limiter as a sharded in-memory Rust service; metering spooled locally and group-committed into PostgreSQL with deterministic event ids; idempotency in the job store.
- **Developer surfaces (§XI.2):** one OpenAPI source generates the Python and TypeScript SDKs with a generator pinned under the licence gate; the MCP adapter uses the official MCP TypeScript SDK (permissive under either of its licences).
- **Observability (§XII.2):** OpenTelemetry instrumentation, Prometheus metrics, Jaeger traces, tail-based retention per §IX.2. Grafana Tempo (AGPL) is allowed only out of process and is not the default.
- **Evaluation (§XII.1, §VII.6):** a Python harness on Polars and pylance; Label Studio for annotation (OQ-233); tier-1 data-quality guards are hand-written checks in the CT-211 registry run in DataFusion, with Great Expectations as the runner-up for analyst-authored checks.
- **Infrastructure:** Kubernetes (GKE Standard, not Autopilot, for GPU and large-node pools; `65_X6` F6) and KEDA; OpenTofu for infrastructure as code (Terraform is excluded under BSL); GCP as the reference cloud (us-central1 home, us-east4 second region), which is the price-book basis (§XII.4), with DWS calendar-mode reservations for migration blocks and GPU clouds as overflow (Q-43(a), ADR-075).
- **Code context (§X.5):** tree-sitter for error-tolerant parsing.
- **Failure mode:** a managed equivalent replaces an observability backend and drops the ZDR sink registration → the sink registry is part of the adapter conformance suite (§XII.2).

- **REQ-X3-14 (MUST)** `stage: S0` The production HTML extractor is native and meets REQ-D1-21. *Acceptance:* the K4 benchmark at ≤ 25 ms mean CPU per document. *(source: `60_X3`; REQ-D1-21 in §V.1; `H:parse_cpu_ms`)*
- **REQ-X3-15 (MUST)** `stage: S0` The render worker blocks service workers and routes every request to the owning cell's gateway, with no network route from the browser namespace. *Acceptance:* the conformance page set (service worker, WebSocket, prefetch, beacon, popup) produces zero un-gatewayed egress. *(source: `60_X3`; §IV.5)*
- **REQ-X6-03 (MUST)** `stage: S8` Five node classes per ADR-075 item 2. KV and the content cache run on the storage-dense class. T1, T2 and the KE warm tier run on the index NVMe class. *Acceptance:* the deploy manifests' node pools match `assumptions.csv` group `nodes`; `kv_nodes` is computed from `dense_node_tb`. *(source: `65_X6`; ADR-075)*
- **REQ-X6-13 (SHOULD)** `stage: S8` GPU and large-node pools run on GKE Standard, not Autopilot (Autopilot's H100 premium is $1.17 per GPU-hour, F6). *Acceptance:* the cluster manifests declare Standard mode for those pools. *(source: `65_X6`; ADR-075)*

## §XIV.10 The prototype path for the reference build

**The rule** (`60_X3` D15, relabelled per §XV.11). v0 runs the design-point contracts with the smallest real backends, and every distributed product enters only at S8. Part XV owns the ladder; this section fixes which technology enters at which stage and what replaces it.

| X4 stage | What runs | Bought backends | Custom engines | Hermetic CI |
|---|---|---|---|---|
| **S0** Search + Contents | one binary (`--roles all`) | PostgreSQL (1 node) and etcd (1 node, or 3 members for fencing tests) as containers (addendum A2); `object_store` on the local filesystem; local Lance; embedded RocksDB; vLLM on one GPU or the fake model server; one Playwright browser or a managed browser; rerank models and highlights | lexical, vector, filter and publish in oracle mode; the request executor; the planner in-process; a minimal API gateway; content packs | yes: fakes for every bought component, no network |
| **S1** Entities | + KE tables; the KE query engine in one process; DataFusion ER | same | KE projections on the shared crates | yes |
| **S2** Synthesis, Answer, deep tiers | + the LLM gateway (one provider plus one self-hosted small model) | same | gateway | yes (provider fake, cassettes) |
| **S3** Agent + Websets | + the job runtime controllers | same | job runtime | yes |
| **S4–S7** extensions | per §XV.1's stage cards; S5 adds the second-region host and the removal-quorum cluster at small size | same, plus the quorum etcd (S5) | — | yes |
| **S8** scale-out, one region | multiple nodes per role | Kubernetes + KEDA; GCS; etcd 5 voters; PostgreSQL per role; TiKV; Unbound | optimised paths (codecs, IVF, T2 paging, block-max) gated by oracle equality and budget | nightly against real backends |
| **S9** design-point topology | the full topology | as S8, two regions | — | nightly |

**Not chosen.** A commodity prototype first (a search engine plus a vector database, replaced later) throws away every integration, and its semantics (local BM25 statistics, no deny-before-top-k, no read-set binding) would leak into tests that later break. The full distributed stack from S0 makes S0 unbuildable on one host and slow to test.

**Failure mode:** oracle mode hides performance debt until S8. *Mitigation:* S0 records per-stage CPU and bytes per document against the worksheet's v0 column, and S8 gates the optimised paths on both oracle equality and budget. The v0 envelope (one host plus one small GPU) is §XV.9's `ref` profile.

**Evolution** (`60_X3` §10, relabelled).

| Phase | Technology changes | What deliberately stays |
|---|---|---|
| v0 (S0–S7) | one host (two for S5); fakes in CI; embedded RocksDB; local-filesystem object store; single-node PostgreSQL and etcd | every contract; every adapter trait; the Lance storage version |
| S8 | Kubernetes, KEDA, GCS, TiKV, multi-node etcd and PostgreSQL; optimised engine paths | crates and binaries (roles split by flag) |
| Design point (S9) | two regions; the removal-quorum cluster; GPU pools per §VI.3; DWS calendar-mode reservations | one language per tier; one inference engine |
| 10× | T2 lists to NVMe or DiskANN at §VIII.3's trigger; per-tier brokers (§VIII.5); more job-store shards; more TiKV regions | no new consensus technology; no second table format |

- **REQ-X3-17 (MUST)** `stage: S0` S0 builds and passes its tests on one host without cloud credentials or network access. PostgreSQL and etcd are the only external processes, plus an optional GPU model server. *Acceptance:* a clean-room CI job. *(source: `60_X3`; profiles §XV.9)*

## §XIV.11 The stack register

**The register** (CT-380, `60_X3`'s CT-X3-1; owner X3, later the build's platform owner; consumers X4, K2, K3 and the O-rows). One row per runtime dependency; CI checks it on every lockfile change.

```
StackRow {
  component        : ComponentId        // one per §XIV.3 matrix row, e.g. "crawl_state_store"
  owner_rows       : [LedgerRow]
  decision         : BUILD | BUY | BUY_ENGINE_BUILD_SHELL
  product          : String?            // null when BUILD
  version_pin      : SemVer + storage/protocol version (e.g. lance data_storage_version)
  licence_spdx     : String             // §XIV.1 gate
  licence_class    : PERMISSIVE | WEAK_COPYLEFT_TOOL | STRONG_COPYLEFT_OOP | EXCLUDED
  maintenance      : {last_release: Date, last_commit: Date, archived: Bool, checked_at: Timestamp}
  adapter_trait    : RustPath
  conformance_suite: TestTarget         // runs against every backend
  fake_backend     : RustPath           // in-memory or embedded; unit tests and v0
  entry_stage      : S0 | S1 | … | S9   // X4 global stage ids (§XV.11; was S0…S4 in 60_X3)
  runner_up        : String
  switch_metric    : K2MetricId + threshold
  adr              : ADR id when the row deviates from the gate or the language rule
}
```

**How the chosen technologies uphold the frame invariants** (`60_X3` §11; register rows in §III.14).

| Invariant | Mechanism in the chosen product |
|---|---|
| INV-1 (immutable observations; only purge or expiry to a stub) | GCS create-only writes through the `object_store` crate's create mode, to be confirmed by the conformance suite (`65_X6` F10); Lance immutable fragments |
| INV-3 (reads through cuts and manifests) | Lance versions are immutable manifests; release manifests are objects named by compare-and-swapped registry heads in etcd |
| INV-4 (deny everywhere, fail closed) | the removal quorum on its own etcd cluster; deny-before-top-k inside the custom shard servers |
| INV-10 (region-bound execution) | per-region deployments; adapters refuse cross-region endpoints by configuration lint |
| INV-11 (one read set) | read-set types in the `contracts` crate; certificates include the engine version |
| INV-12 (forward-only, fenced) | etcd revisions and leases; PostgreSQL conditional updates; TiKV compare-and-swap or fence-key transactions |
| INV-26 (no silent URL loss) | the KV is the exact authority; Bloom filters only accelerate |
| INV-194 (adapters only) | every bought component is reached only through its adapter trait, whose conformance suite passes on every backend |
| INV-195 (register complete and gated) | every dependency has a row that passes the licence and maintenance gates, or names an ADR |
| INV-196 (oracle equality) | an optimised engine path ships only with equality to its oracle mode on the conformance corpus |

**Ruled at G2** (`Y13` §10, group H; Q-43): H1 language preference (default §XIV.2, accepted); H2 self-run TiKV versus managed crawl state, decided at S8 (default §XIV.5, accepted and re-checked on GCP; the review gate confirmed self-run for both stateful stores, Q-44(d): TiKV for crawl state from S8, and PostgreSQL self-managed on GKE, §XIV.3 row 8); H3 ruled at G2: GCP (Q-43(a)), with no proprietary API on the core path (§XIV.3 row 29); H4 the licence policy (default §XIV.1, accepted); H5 withdrawn (Q-43(b)). Addendum rows A1–A5 (§XIV.3) are ratified in the same pass (Q-43(e)).

- **REQ-X3-01 (MUST)** `stage: S0` The stack register (CT-X3-1) lists every runtime dependency with its pinned version, SPDX licence, maintenance state, adapter trait, conformance suite, fake and switch metric. *Acceptance:* a CI check fails on any lockfile entry missing from the register. *(source: `60_X3`; registered as CT-380, §III.15; INV-195)*
