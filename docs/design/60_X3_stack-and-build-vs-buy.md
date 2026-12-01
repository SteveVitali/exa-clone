# 60_X3 — Stack and build-vs-buy selection: languages, products, custom engines and the reference-build path

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X3 (Q-7 stack ruling; HD-4 custom vs. off-the-shelf per index and engine; the prototype path for the reference build)
**Amended:** 2026-11-30 under Q-43(b): D16 and REQ-X3-18 are withdrawn, REQ-X3-05 is rewritten, and one language item leaves the verdict, the q-candidates and the source tree.
**Researched:** 2026-11-30
**Author:** X3 row worker (Opus 5.5, fresh context; W4 under Q-25, xhigh per Q-24)
**Depends on notes:** `59_X2` (contracts now stable; ADR-001…073, all Proposed), `docs/synthesis/Y2_contracts-and-hld-v1.md` §4 (component register), Y3–Y11 (navigation), `55_K4` (price book, DD7, D2), `45_I4` D1/D7/§8 (hand-rolled job runtime), `29_F1` D8/§6 (KE representation), `24_E1` D6/D7/F1/F2/F4, `25_E2` D1/D7/D8, `26_E3` D1–D3/D9/D14/§10, `27_E4` §6, `33_F5` D3/§9/§11, `35_G1` §8/§10, `37_G3` D3/D11/§8/§10, `38_G4` §9, `39_G5` D2/§8, `41_H2` D1/§8, `18_C4` D1/D2/D7, `19_C5` D4/D14, `21_D1` §9/REQ-D1-21, `50_J1` §8, `51_J2` D2, `53_K2` D9/D11/N8, `13_B2` §6, `01_A7` F14–F16/F20/F21, `04_A4` F4/F6/F17, `09_A8` (SDK and MCP repositories), ADR-007, ADR-011, ADR-020, ADR-067; registers (open-questions, conflicts, design-inputs, claims, risks, contracts).
**Confidence overall:** medium-high. The licence and maintenance facts were fetched today and are mechanical. The per-component picks follow from stable contracts and measured numbers already in the program. Agent-buildability rests on two benchmarks that measure issue resolution in existing repositories, not greenfield builds, so it is weighted as a tie-breaker, not a driver.

**Rulings applied:** Q-7 (this row is exempt from the language-neutral rule; it is where the program names technologies), HD-4, Q-21 (system shape fixed; technology is internals), Q-26 (G2 is non-blocking; one recommendation per component, with runner-up and switch condition), Q-30/Q-31 (self-hosted off-the-shelf models; HD-9), Q-38 (HLD v1 frame), Q-39 (a: robots precedence and b: leaked-key clamp sit in custom code paths this row assigns to Rust services; c: the T2 recall floor 0.90 is an acceptance gate on the vector-engine pick; d: product entities stay out of the KE hot set, so the KE engine sizing is unchanged), Q-41 (b: superseded by Q-43(b), see D16; f: working defaults untouched), ADR-020 §2 (permissive-licence policy for models, extended here to software), Q-37 (repository-relative paths only).

---

## Verdict

1. **Language portfolio: Rust for every service and engine, Python for the model plane and the evaluation plane, TypeScript only at three edges.** The edges are the render worker (Playwright), the TypeScript SDK and the MCP adapter. Three facts drive the choice:
   - the hot path is memory-bound and byte-priced (serving RAM costs $8,031 per TB-month; 1% overhead on the 230.5 TB all-replica index is ≈ $18.5k a month);
   - parsing must be native (a 25 ms budget against a measured 121 ms for a Python cascade; CF-070);
   - Exa's own engines are Rust (E1).

   Rust also has the best agent resolution rate among the non-Python languages on one of two multilingual benchmarks (F4).
   - **Runner-up:** Go for the control-plane services only.
   - **Switch when:** at S1 the Rust tickets' first-pass CI-green rate is below 0.7× that of the Python tickets, and the failures trace to the language.
2. **Build the engines the contracts describe, and buy every commodity underneath them (HD-4).**
   - **Build:** the lexical, vector, filter and publication engines; the request runtime; the derivation control layer; the KE query engine; the durable job runtime; the LLM gateway; the fetch gateway; and the extraction core.
   - **Buy:** object storage, the table format, coordination, the relational store, the crawl-state KV, the inference engine, the browser, the DNS resolver, observability and infrastructure.
   - **Why the engines are built:** no off-the-shelf engine offers the required set together: integer-deterministic scoring, read-set binding, deny-before-top-k, per-document release agreement, and T2 NVMe paging with certified prefixes. The same crates serve both the web index and the KE projections.
3. **The picks (§5.2 has all 31 rows):**
   - **Lance** for the tables (OQ-131). It is the only format with two-dimensional fragments today; Iceberg v4 column files are still not adopted (F3).
   - **etcd** for CT-358 and for the removal quorum.
   - **PostgreSQL** for the job store, ledgers, registries, metering and work queues.
   - **TiKV** for the crawl-state KV (CF-002). It is replicated ×3, ordered and has compare-and-swap. FoundationDB is tested only to 100 TB against our 121.9 TB per copy (F7). DynamoDB is the managed runner-up at ≈ 2.9× the self-run fleet's list cost.
   - **vLLM** as the single inference engine for embedding, both rerankers, extraction and the self-hosted LLM lanes (F6).
   - **Playwright with Chromium** for rendering.
   - **DataFusion** for in-process relational batch work: aggregates, ER blocking joins and side tables (OQ-194). No Spark, Flink or Ray in the C0 default stack (CF-032, ADR-011).
4. **Every bought stateful component sits behind a narrow adapter trait.** Each trait has a conformance suite that runs against every backend, including an embedded or in-memory fake (D1). This makes the v0 build hermetic and makes swaps testable. It also turns DI-139 ("technologies don't promise") into executable checks.
5. **A licence and maintenance gate governs every dependency (D2).** It is the ADR-020 model policy extended to software.
   - **Allowed:** OSI-permissive licences.
   - **Allowed with conditions:** weak copyleft, as unmodified tooling.
   - **Out of process only:** strong copyleft.
   - **Excluded:** source-available licences.
   - **Excluded today:** ScyllaDB, Redis 8+, CockroachDB, Elasticsearch, Redpanda and Terraform under their current licences. MinIO, Kuzu and LocalStack because their repositories are archived (F1, F2).
6. **The prototype path (D15).**
   - **v0** is one Rust workspace and one multi-role binary on one host. The only external processes are PostgreSQL and etcd, plus an optional single-GPU vLLM or a deterministic fake model server in CI.
   - **v0 runs the design-point contracts.** Lance tables sit on a local-filesystem object store. Each custom engine runs in an *oracle mode* (exhaustive scoring or flat exact search) that later stages test against.
   - **Distributed products enter at S4 scale-out**: TiKV, multi-node etcd, S3, sharded PostgreSQL, Kubernetes and KEDA.
7. **Removed (Q-43(b)).**
8. **What G2 should rule (q-candidates):**
   - language preference;
   - self-run TiKV vs managed DynamoDB;
   - AWS as the reference cloud;
   - the licence policy.

   Drafting proceeds on the recommendations above (Q-26). Overruling one changes only the matching row of Part XIV and the matching technology-entry cell of X4's ladder.

---

## 0. Requirements

### 0.1 The problem

X2 froze 379 cross-plane contracts with one owner each. Every plane note specified mechanisms and compared technologies only as options (Q-7). This row turns those mechanisms into a buildable stack. For each component it names:
- a language;
- build or buy, and if buy, which product;
- a runner-up;
- a measurable switch condition.

It also names the order in which a coding agent builds them. It resolves the register rows routed to X3:
- **Open questions:** OQ-131, OQ-168, OQ-182, OQ-194, OQ-217, OQ-233 (OQ-388 is now closed by Q-43(b));
- **Conflicts:** CF-002, CF-032, and the CF-070 constraint;
- **Contract:** the CT-358 technology;
- **Design inputs:** DI-065, DI-095, DI-110, DI-137, DI-138, DI-139, DI-377, DI-393;
- **Claims:** CL-129, CL-155, CL-162, CL-168, CL-177, CL-184, CL-199, CL-210, CL-228, CL-241;
- **Rulings:** Q-41(b), superseded by Q-43(b).

### 0.2 Criteria (stated, weighted)

| Criterion | What is measured | Weight | Why this weight |
|---|---|---|---|
| **Performance and cost at the design point** | bytes per document in RAM, CPU per page and query, tail-latency risk, priced against `55_K4` | high | K4 DD7: RAM bytes per served doc and render and extraction are where design effort pays. Storage, KV and the content store are ≤ 4% each |
| **Contract fit** | does the product's semantics meet the contract unaided (fencing, determinism, read-at-t, deny-before-top-k)? | high (gating) | a product that needs its contract re-implemented around it is a build in disguise |
| **Agent-buildability** | hermetic local tests, a deterministic fake, compiler and type feedback, ecosystem familiarity (proxy: downloads), measured agent resolution rates (F4) | medium-high | Q-2: the spec must drive agent-built implementation |
| **Operational cost** | processes to run, consensus groups, upgrade churn, managed price premium | medium | people costs are outside K4, and every extra product is an on-call surface |
| **Ecosystem and maintenance** | licence (D2), last release, archived status, client maturity | gating plus medium | F1 and F2 show four products changing licence or being archived |
| **Operator preference** | no stated language or product preference is on record (brief, meta-plan, §Q) | tie-breaker; q-candidate | the purpose context favours Exa-relevant technology (K11): E1 shows Rust and Python, E3 role text adds Go, C++ and TypeScript |

### 0.3 Non-functional requirements this row must not break

- **Same contracts at every stage.** v0, scale-out and the design point run the same contracts (E1 §8, E2 §8, G1 §10, G3 §10, H2 §10, I4 §10).
- **Invariants.** INV-1 (bytes never change), INV-3 (reads only through cut and manifest records), INV-4 (deny everywhere, fail closed), INV-10 (region confinement), INV-11 (one indexed observation per read set) and INV-12 (forward-only, fenced) must each map onto a mechanism in the chosen product, never onto hope (§11).
- **Hermetic v0.** v0 must run without a cloud account.

---

## 1. Numbers that select technologies (design point Q-23 unless stated; worksheet ids from `13_B2`)

| # | Quantity | Value | Selects | Source |
|---|---|---|---|---|
| N1 | Serving-index RAM, all replicas | 230.5 TB; RAM $8,031 per TB-month. **1% overhead ≈ $18.5k/month** | a language without a tracing GC on the index path; byte-exact layouts | `13_B2` §6; `55_K4` §1.2 (E5 arithmetic) |
| N2 | Parse CPU budget vs measured | 25 ms/page budget; Python rule cascade 121 ms mean; native Resiliparse 7.7 ms mean | a native extraction core | `21_D1` F11, REQ-D1-21; CF-070 |
| N3 | Coordination writes | ≈ 2–3×10² linearizable writes/s, home region | one small consensus store, not a database | `53_K2` N8 |
| N4 | Crawl-state KV | 121.9 TB per copy, ×3; ≈ 3.5×10⁵ exact lookups/s (7×10⁵ at the p75 link count); ≈ 2×10⁵ writes/s (E5: 1.1×10⁵ attempt-state updates plus 4.5×10⁴ metadata touches plus inserts) | an ordered, replicated, NVMe-resident KV with batch and compare-and-swap | ADR-007 D5; `15_C1` N4, N10; `24_E1` D6(6) |
| N5 | Derivation work messages | 7.64×10⁹ docs/day ≈ 8.8×10⁴ docs/s ÷ 1,000-row batches ≈ 90 messages/s per stage class; ≈ 700/s at 2× peak over four classes | a queue table, not a broker (pointers only, HD-2) | `13_B2` `success_per_day`; `27_E4` D5 |
| N6 | Job steps | ≈ 1,500 steps/s; a few writes each | a sharded relational store | `45_I4` §10 |
| N7 | Suppression records | 96 B each; 10⁶/month on the human path; up to 10⁸ deny keys | etcd's 8 GiB suggested ceiling ≈ 9×10⁷ records | `14_B3` N8; `54_K3` N6; F7 |
| N8 | Managed-KV alternative (E5, on-demand list) | reads 9.2×10¹¹ × 0.5 RRU ≈ $57.5k; writes 5.3×10¹¹ ≈ $329k; storage 121.9 TB ≈ $30.5k; **≈ $0.42M/month vs ≈ $0.144M for the 18-node self-run fleet** | self-run unless operations capacity binds | F8 prices; `13_B2` `cost_kv_fleet` × 18/12 |
| N9 | v0 (reference build) | 5×10⁶ docs, 2.3 GB index RAM, 9.5 GB NVMe, 5 req/s, 1 GPU (or none in CI), 9.5×10⁸ LLM tokens/day | one host and one binary; providers for LLM tokens | `13_B2` §6 |

---

## 2. Findings (fresh evidence read in this row)

### F1 — Several storage and streaming products moved to source-available licences; permissive alternatives exist for each role

**Claim:** As of 2026-11-30, the products below are not OSI-licensed for our use. Each role has a permissively licensed alternative.

| Product | Licence | Notable terms |
|---|---|---|
| ScyllaDB | "ScyllaDB Software License Agreement" v1.1 (2026-04-12) | Restricted to "Never Customers". Modified versions become "the sole property of the Licensor" |
| Redis 8+ | tri-licence: RSALv2, SSPLv1 or AGPLv3 | Redis 7.2 and earlier remain BSD-3 |
| CockroachDB | "CockroachDB Software License" (source-available) | — |
| Elasticsearch | default triple licence: AGPLv3, SSPLv1 or Elastic License 2.0 | `x-pack` is ELv2 only |
| Redpanda | "Redpanda Community Edition License" | the GitHub repository is archived |
| Terraform | Business Source License | — |

The permissive alternatives:
- Valkey: BSD-3-Clause;
- Cassandra, Kafka, OpenSearch, TiKV, etcd, FoundationDB: Apache-2.0;
- PostgreSQL: the PostgreSQL licence (BSD-style);
- OpenTofu: MPL-2.0;
- RocksDB: dual GPLv2 or Apache-2.0, at the user's option.

**Status:** VERIFIED
**Evidence class:** E4 (licence texts and repository metadata)
**Evidence:**
- Licence files read through the GitHub contents API:
  - `scylladb/scylladb` `LICENSE-ScyllaDB-Source-Available.md`;
  - `redis/redis` `LICENSE.txt`;
  - `cockroachdb/cockroach` `LICENSE`;
  - `elastic/elasticsearch` `LICENSE.txt`;
  - `redpanda-data/redpanda` `README.md`;
  - `hashicorp/terraform` `LICENSE`;
  - `meta/rocksdb` `README.md` (§License);
  - `postgres/postgres` `COPYRIGHT`.
- SPDX ids from `api.github.com/repos/<owner>/<repo>` for every other row.

**Retrieved:** 2026-11-30T08:30:17Z (metadata); 2026-11-30T08:30:27Z–08:30:39Z (licence texts); 2026-11-30T08:37:16Z (Terraform)
**Implication for the spec:** D2's gate excludes source-available products from the default stack. CF-002's two product names (ScyllaDB in the talk abstract, DynamoDB plus Valkey in the transcript) stay a comparison. ScyllaDB is additionally excluded by its licence.
**Outline delta:** EXTENDS ADR-020 §2 (licence policy) from models to software.

### F2 — Maintenance status: three relevant projects are archived; every recommended component but one had a commit within 14 days and a release within 12 months

**Claim:**
- **Archived:**
  - **MinIO** (`minio/minio`, AGPL-3.0): archived. The README says "THIS REPOSITORY IS NO LONGER MAINTAINED" and points to commercial editions.
  - **Kuzu** (`kuzudb/kuzu`): archived 2025-10-10, last release v0.11.3.
  - **LocalStack** (`localstack/localstack`): archived 2026-03 and "consolidat[ed] into a single, unified image".
  - The **Redpanda** repository is archived as well.
- **Recommended components, latest release as of 2026-11-30 (no repository archived):**
  - Lance v15.0.0 (2026-11-30); DataFusion crate 56.0.0 (2026-11-24);
  - etcd v3.7.4 (2026-11-19); TiKV v7.5.8 (2026-09-17); Kubernetes v1.37.3 (2026-11-25);
  - vLLM v0.34.0 (2026-11-16); Playwright v1.65.1 (2026-11-13); FAISS v1.16.0 (2026-11-10);
  - Tantivy 0.26.1 (GitHub, 2026-05-10; crate 0.27.0, 2026-10-17); Unbound 1.26.2 (2026-10-21); PostgreSQL 19.0 (2026-11-19);
  - html5ever crate 0.40.1 (2026-09-14; its last GitHub release, 2025-07, lags the crate).
- **The one exception among the recommendations:** olmOCR's last commit was 2026-03-25, which fails the 90-day commit gate. It is flagged in §5.2 row 24.
- **Client maturity differs** (crates.io):
  - `tikv-client` 0.4.0 (updated 2026-02-07; 0.64M downloads);
  - `etcd-client` 0.21.1 (12.9M); `rocksdb` 0.25.0 (61.7M); `object_store` 0.14.2 (117M); `tonic` 0.14.9 (497M).
- **Moved repositories:** Lance (`lance-format/lance`), tonic (`grpc/grpc-rust`), sqlx (`transact-rs/sqlx`). Envoy AI Gateway now resolves to `theagentrouter/agent-router` (Apache-2.0).

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- `api.github.com/repos/<owner>/<repo>` and `/releases/latest` for 69 repositories (Sources list);
- README texts for `minio/minio`, `kuzudb/kuzu` and `localstack/localstack`;
- `crates.io/api/v1/crates/<name>` for 18 crates;
- `https://www.postgresql.org/support/versioning/`.

**Retrieved:** 2026-11-30T08:30:17Z; 08:30:46Z; 08:34:57Z; 08:35:09Z; 08:37:03Z; 08:48:22Z–08:48:35Z
**Implication for the spec:**
- D2's maintenance gate.
- The local S3 stand-in is the `object_store` crate's local-filesystem backend, not MinIO or LocalStack (D15).
- Kuzu is not an option for any KE projection (D10).
- `tikv-client` maturity is a named risk with a mitigation (D8).

**Outline delta:** none (new evidence).

### F3 — Lance: Apache-2.0, frequent major versions with a separate stable storage version; stable row ids are opt-in and still not used by secondary indices; Iceberg v4 is still not adopted

**Claim:**
- **Release policy.** Lance releases frequently and separates SDK versions from the file format's `data_storage_version`. "Once a dataset is written with a stable `data_storage_version`, future Lance releases will continue to support reading that storage version". The README also warns: "If you run mixed Lance versions, pin `data_storage_version`".
- **Stable row ids** are a dataset-level, opt-in feature: "When disabled (default mode), it is exactly equal to the row address". Ids are assigned from a manifest counter with rebase on conflict. Secondary indices still reference row addresses: "Work to support stable row IDs in indices is in progress". That is unchanged since `24_E1` F1.
- **Iceberg.** The spec still says "Version 4 is under active development and has not been formally adopted".

**Status:** VERIFIED (re-fetch; confirms `24_E1` F1, F2 and CL-177's licence)
**Evidence class:** E4
**Evidence:**
- `https://raw.githubusercontent.com/lance-format/lance/main/README.md` (§File format stability);
- `https://lance.org/format/table/row_id_lineage/` (§Row ID, §Stable Row ID, §Enabling Stable Row IDs);
- `https://iceberg.apache.org/spec/`;
- GitHub metadata (Apache-2.0).

**Retrieved:** 2026-11-30T08:31:25Z (Lance); 2026-11-30T08:34:30Z (Iceberg)
**Implication for the spec:**
- **D5 picks Lance on contract fit.** It has native two-dimensional fragments (`24_E1` D6 O2), the conflict matrix and stable row ids.
- **Wrap and pin.** Version churn is handled by an adapter, a pinned storage version and a single-writer-version rule (REQ-X3-07).
- **E1 D7 switch stays closed.** Its "content as a column" switch condition (stable row ids in indices) is still unmet.

**Outline delta:** CONFIRMS `24_E1` D6 and D7 as written.

### F4 — Agent resolution rates by language: Python leads everywhere; Rust is the strongest non-Python language on one benchmark and second only to Java on the other; C and C++ are weak

**Claim:**
- **Multi-SWE-bench (2025)**, Claude-3.7-Sonnet with MopenHands, resolved rate in %:

  | Python | Java | Rust | C++ | C | Go | JS | TS |
  |---|---|---|---|---|---|---|---|
  | 52.20 | 21.88 | 15.90 | 14.73 | 8.59 | 7.48 | 5.06 | 2.23 |

  - The authors: "Go and Rust exhibit inconsistent performance across models, generally outperforming TS and JS but falling behind Java".
  - They attribute part of the Python gap to benchmark difficulty (77.1% medium or hard issues vs 61.2% in SWE-Bench-Verified) and to methods "initially optimized for Python".
- **SWE-bench Multilingual** (300 tasks, 9 languages):
  - Claude 3.7 Sonnet with SWE-agent resolves 43%, against 63% on SWE-bench Verified;
  - "Rust having the highest resolution rate and C/C++ the lowest".

**Status:** VERIFIED (the figures as published). The inference to greenfield builds is E5.
**Evidence class:** E4 (paper; benchmark write-up)
**Evidence:**
- `https://arxiv.org/abs/2504.02605` and `https://arxiv.org/html/2504.02605` (Table 4; §Limited generalization beyond Python);
- `https://www.swebench.com/multilingual.html` (§Summary, §Results).

**Retrieved:** 2026-11-30T08:31:25Z; 08:33:05Z; 08:33:24Z
**Implication for the spec:**
- **Python is the easiest language for agents.** That is why Python owns the evaluation plane.
- **Rust is a defensible systems language for agent builds.** It is better than Go, TypeScript or C++ on SWE-bench Multilingual and close to C++ on Multi-SWE-bench.
- **The measures are issue fixes in other people's repositories,** so D3 adds a measured switch condition rather than trusting them.

**Outline delta:** none (new evidence).

### F5 — Exa's disclosed and advertised languages and products (E1, E3; through the program's verified notes)

**Claim:**
- **Engines (E1).** The vector and lexical engines are Rust: "All in Rust" (Exa 2.0, 2025-10-10). The vector hot kernel is C++ "instead of Rust" (2024-12-17). A Rust highlights server served a Torch model (2024-02).
- **Data platform (E1).**
  - Skeleton compiles Python graphs into Kubernetes deployments, SQS queues and S3 buffers.
  - Transforms are written in Python or Rust using Polars.
  - Lance on S3 holds the data. DynamoDB indexes the Lance tables and holds simhashes. Valkey holds in-flight state and idempotency.
  - exa-d ran on Ray Data.
- **Public job postings (E3, dated)** name:
  - "C++, Rust" (backend);
  - "a systems language (Go, Rust or C++)" (KE query);
  - "Python and at least one systems language" plus Spark (KE data);
  - "TypeScript, Playwright, … CDP" (crawl);
  - TypeScript (developer surfaces);
  - Python and Rust (evals);
  - PyTorch (content understanding).
- **Public repositories.** The Python SDK, the JS/TS SDK and the MCP server are MIT-licensed; the MCP server is TypeScript.

**Status:** VERIFIED (each through its program note)
**Evidence class:** E1, E3, E2
**Evidence:**
- `01_A7` F14, F15, F16, F21;
- `04_A4` F4, F6, F17;
- A5 (public job-posting rows; technical text only, Q-37);
- `09_A8` (repository table: `exa-py`, `exa-js`, `exa-mcp-server`).

**Retrieved:** as stamped in those notes (2026-11-29)
**Implication for the spec:**
- The language portfolio of D3 matches Exa's disclosed one: Rust engines, Python pipelines and ML, TypeScript render tooling and SDKs. This is a useful comparison, but it is not the reason for any pick (Q-21: internals stay first-principles).
- The claims routed to X3 are disposed of in the Register deltas.

**Outline delta:** none.

### F6 — One inference engine covers all four model-plane roles; the encoder-specialised engine does not cover the heavy reranker

**Claim:**
- **vLLM covers every role** (Apache-2.0, v0.34.0). Its pooling runner serves:
  - `embed`, listing `Qwen/Qwen3-Embedding-0.6B`;
  - cross-encoder `classify` and `score`, listing `cross-encoder/ms-marco-MiniLM-L-6-v2` under `BertForSequenceClassification`;
  - `Qwen/Qwen3-Reranker-0.6B`, with a documented `--hf-overrides` recipe (`"is_original_qwen3_reranker": true`).

  It also offers automatic prefix caching (reuse of "the longest run of full blocks at the start of the prompt") and structured outputs through `xgrammar` or `guidance`.
- **vLLM's API churns.** `guided_*` fields were removed in v0.12.0, and a structured-output backend is removed in v0.35.0.
- **Text Embeddings Inference** (Apache-2.0, Rust on Candle) has "token based dynamic batching", CPU images and Qwen3-Embedding support. Its re-rankers are limited to XLM-RoBERTa, GTE and ModernBERT sequence-classification models, so it cannot serve Qwen3-Reranker.
- **Triton** (BSD-3) and **SGLang** (Apache-2.0) are maintained alternatives.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- `https://docs.vllm.ai/en/latest/models/pooling_models.html`;
- `…/models/pooling_models/classify/`, `…/embed/`, `…/scoring/`;
- `…/features/automatic_prefix_caching.html`;
- `…/features/structured_outputs.html`;
- `https://raw.githubusercontent.com/huggingface/text-embeddings-inference/main/README.md`;
- GitHub metadata.

**Retrieved:** 2026-11-30T08:31:25Z; 08:32:03Z–08:32:15Z; 08:37:41Z
**Implication for the spec:**
- D11 picks one engine family for every model set: `36_G2` D1 (embedding) and `43_H4` D2 (light and heavy rerankers).
- Engine version becomes part of the model-set certificate (`26_E3` D3, D13) because of the churn.

**Outline delta:** CONFIRMS `26_E3` D9 (continuous batching, prefix caching) as available off the shelf.

### F7 — Coordination and large-KV limits: etcd fits CT-358; FoundationDB's tested size excludes it as the crawl-state KV

**Claim:**
- **etcd v3.6 guarantees:**
  - "durability and strict serializability for all KV api calls";
  - leases attach a TTL to a key;
  - watches return "with some unbounded delay", typically about 10 ms, and in unhealthy clusters events "might never arrive".
- **etcd limits:** requests ≤ 1.5 MiB by default; storage 2 GiB by default, with "8 GiB … a suggested maximum".
- **FoundationDB:**
  - "has been tested with databases up to 100 TB (total size of key-value pairs …)";
  - transactions are limited to 10,000,000 bytes and five seconds.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- `https://etcd.io/docs/v3.6/learning/api_guarantees/`;
- `https://etcd.io/docs/v3.6/dev-guide/limit/`;
- `https://apple.github.io/foundationdb/known-limitations.html`.

**Retrieved:** 2026-11-30T08:31:25Z; 2026-11-30T08:34:30Z
**Implication for the spec:**
- **etcd matches CT-358's semantics.** Lease, epoch (revision), compare-and-swap (Txn) and "watches as doorbells" are exactly the K2 contract, and N3's load is tiny.
- **The removal quorum fits under the 8 GiB ceiling** up to ≈ 9×10⁷ records (N7).
- **FoundationDB is out as the crawl-state KV.** 121.9 TB per copy exceeds its tested 100 TB before replication.

**Outline delta:** CONFIRMS `53_K2` D11 ("one small service"); realises CT-358.

### F8 — Crawl-state KV candidates: TiKV's compare-and-swap costs atomic mode; DynamoDB's on-demand price shape

**Claim:**
- **TiKV RawKV** offers Scan, TTL and compare-and-swap. "You must set conf.setEnableAtomicForCAS(true) to ensure linearizability of CAS when using with put, delete, batch_put, or batch_delete", and "write operations like put or delete in atomic mode are more expensive" (unquantified).
- **DynamoDB on-demand (US East):**
  - $0.625 per million write request units, with standard writes at 1 WRU per KB;
  - $0.125 per million read request units, with eventually consistent reads at ½ RRU per 4 KB;
  - storage $0.25 per GB-month (Standard class).

  Reserved provisioned capacity saves "up to 77% (three-year term)".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- `https://tikv.org/docs/latest/develop/rawkv/cas/`;
- `https://tikv.org/docs/latest/develop/rawkv/introduction/`;
- `https://aws.amazon.com/dynamodb/pricing/on-demand/`.

**Retrieved:** 2026-11-30T08:31:25Z; 08:34:30Z; 08:36:12Z
**Implication for the spec:** D8 uses N8's E5 arithmetic. The atomic-mode cost is measured at S4 before the design-point commitment (REQ-X3-10).
**Outline delta:** none.

### F9 — Queues, scaling and portability primitives exist off the shelf in permissively licensed form

**Claim:**
- **PostgreSQL.** `FOR UPDATE … SKIP LOCKED` "can be used to avoid lock contention with multiple consumers accessing a queue-like table".
- **KEDA** (Apache-2.0) has a PostgreSQL scaler that "scale[s] based on a PostgreSQL query". It is community-maintained.
- **The Rust `object_store` crate** (Apache-2.0) lets "the same binary and code … run in multiple clouds and local test environments". It supports S3, Azure, GCS, local files and memory.
- **DataFusion** is "an extensible query engine written in Rust that uses Apache Arrow", for "domain-specific query engines … and data pipelines".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- `https://www.postgresql.org/docs/current/sql-select.html` (§The Locking Clause);
- `https://keda.sh/docs/latest/scalers/postgresql/`;
- `https://raw.githubusercontent.com/apache/arrow-rs-object-store/main/README.md`;
- `https://raw.githubusercontent.com/apache/datafusion/main/README.md`.

**Retrieved:** 2026-11-30T08:31:25Z; 08:34:30Z
**Implication for the spec:** D6 and D7 (work queues and workers), and D15 (hermetic v0).
**Outline delta:** none.

### F10 — Off-the-shelf index engines and libraries: what they are and are not

**Claim:**
- **Tantivy** (MIT) is "closer to Apache Lucene than to Elasticsearch". It is "a crate that can be used to build such a search engine" with "BM25 scoring (the same as Lucene)". "Distributed search is out of the scope of Tantivy".
- **FAISS** (MIT) binary indexes cover Hamming-distance search: IndexBinaryFlat, IndexBinaryIVF (clustering through a binary quantizer, "equivalent to the IndexIVFFlat") and IndexBinaryHNSW.
- **Maintained engines under permissive licences:**
  - Lucene 10.6.0, Vespa and OpenSearch (Apache-2.0);
  - Qdrant (Apache-2.0, Rust);
  - DiskANN (MIT, now Rust).

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- `https://raw.githubusercontent.com/quickwit-oss/tantivy/main/README.md`;
- `https://github.com/facebookresearch/faiss/wiki/Binary-indexes`;
- GitHub metadata.

**Retrieved:** 2026-11-30T08:31:25Z; 08:30:17Z
**Implication for the spec:**
- **No library provides G3's pipeline.** Float-query asymmetric scoring over binary codes needs a prefix fast-scan → full code → int8 rescoring, then MaxP, then a deny check before k_s (`37_G3` D3).
- **No library provides G1's T2 paging with certified impact prefixes** (`35_G1` D6).
- **Libraries become oracles and runners-up** (D9).

**Outline delta:** CONFIRMS HD-4 ("specify at the contract level, then compare").

### F11 — A tracing GC's cost scales with the live heap and its mark phase affects latency

**Claim:** Go's GC guide models the CPU time per cycle as "Fixed CPU time cost per cycle + average CPU time cost per byte * live heap memory". It states that "reducing GC frequency may also lead to latency improvements". Pauses are not proportional to heap size, but "most of the costs for the GC are incurred while the mark phase is active".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://go.dev/doc/gc-guide` (§GC cost model, §Latency)
**Retrieved:** 2026-11-30T08:31:25Z
**Implication for the spec:**
- **Go would push the index off-heap.** A RAM-resident index (46.1 TB per replica) in a garbage-collected language must live off-heap (mmap or arenas) to avoid marking it.
- **That gives back the simplicity Go was chosen for**, in exactly the components that set the cost (N1). D3 keeps Go as the runner-up for control-plane services only.

**Outline delta:** none.

### F12 — Playwright intercepts every context request, including service-worker-owned ones, and can block service workers

**Claim:**
- **Interception.** `browserContext.route()` intercepts requests and can `fulfill`, `abort` or `continue` them. It "will apply to popup windows and opened links".
- **WebSockets.** They can be inspected and mocked.
- **Service workers.** They can be disabled with `serviceWorkers: 'block'`. When they are enabled, "Only the Service Worker-owned request for the resource was routable via browserContext.route()".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- `https://playwright.dev/docs/network`;
- `https://playwright.dev/docs/service-workers`.

**Retrieved:** 2026-11-30T08:31:25Z; 08:32:38Z
**Implication for the spec:**
- **The render worker blocks service workers** and routes every request to the owning cell's gateway (`19_C5` D4).
- **The browser's network namespace still has no route,** so a miss fails closed (REQ-X3-15).

**Outline delta:** none.

### F13 — Durable-execution and LLM-gateway products: maintained, permissive, and still not a fit for the hot ledgers

**Claim:**
- **Temporal** (MIT, v1.32.2) and **DBOS** (MIT) are maintained.
- **LiteLLM**: content outside `litellm/enterprise/` is MIT, and that directory is separately licensed.
- **Envoy AI Gateway** (Apache-2.0) is maintained under a new repository name.
- **Temporal-class history limits** (51,200 events or 50 MB) bind on Websets payloads of ≈ 60 MB (`45_I4` F1, D1).

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- GitHub metadata;
- `BerriAI/litellm` `LICENSE`;
- `45_I4` F1 (history limits, fetched in that row).

**Retrieved:** 2026-11-30T08:30:17Z; 08:30:39Z
**Implication for the spec:** D12 confirms `45_I4` D1 (hand-rolled) and keeps Temporal and LiteLLM as runners-up with I4's own switch conditions.
**Outline delta:** CONFIRMS `45_I4` D1, D7.

---

## 3. Interfaces

X3 introduces no cross-plane runtime interface. It introduces one control artefact, and it binds products underneath existing contracts.

| Id | Interface | Producer → consumers | Semantics |
|---|---|---|---|
| **CT-X3-1** (new, provisional) | **Stack register** | X3 (owner; later the build's platform owner) → X4, K2, K3, O-rows, every ticket | one row per runtime dependency: component, product, pinned version, SPDX licence, maintenance state, adapter trait, conformance suite, fake, switch metric. CI checks it (REQ-X3-01…03) |
| CT-358 | Coordination service API | K2 → C1/C4, E1, E2, E4, F5, G5, I4, K3 | realised on **etcd** (D7). Revision = epoch, Txn = compare-and-swap, lease = TTL; watches are doorbells only |
| CT-016 | Model gateway envelope | E3 → H1, H4, H5, D, E, F, I4 | envelope, admission, priorities and certificates are **custom Rust**; backends are **vLLM** processes (D11) |
| CT-047 / CT-B1-21 | Canonical job model and store | I4 → I1–I3, J1 | **PostgreSQL** per region, sharded by `team_id` (`45_I4` D13; D7) |
| CT-017 / ADR-007 D5 | Crawl-state store (URL-seen, hot frontier, simhash, features, version index) | E1/C1 → C2, C4, D3, Snapshot | **TiKV** at scale-out, behind the `CrawlStateStore` trait; embedded RocksDB backend in v0 (D8) |
| CT-B3-02 / CT-E1-2 | Release manifests, cut records | G5, E1 → H2, F5 | immutable objects in **S3** written create-only; registry heads by CAS on **etcd** (D7) |
| CT-357 | Authoritative-state register | K2 → K2, K3, E5, X3 | each class-A store maps to one product: etcd (pointers, suppression), PostgreSQL (jobs, ledgers), S3 plus Lance (tables, packs). TiKV is class B (rebuildable) |

---

## 4. Data model: the stack-register row (CT-X3-1)

```
StackRow {
  component        : ComponentId        // e.g. "crawl_state_store", one per §5.2 row
  owner_rows       : [LedgerRow]        // C1, E1 …
  decision         : BUILD | BUY | BUY_ENGINE_BUILD_SHELL
  product          : String?            // "tikv", "lance", "etcd" …; null when BUILD
  version_pin      : SemVer + storage/protocol version (e.g. lance data_storage_version)
  licence_spdx     : String             // gate D2
  licence_class    : PERMISSIVE | WEAK_COPYLEFT_TOOL | STRONG_COPYLEFT_OOP | EXCLUDED
  maintenance      : {last_release: Date, last_commit: Date, archived: Bool, checked_at: Timestamp}
  adapter_trait    : RustPath           // e.g. crates/state/src/lib.rs::CrawlStateStore
  conformance_suite: TestTarget         // runs against every backend
  fake_backend     : RustPath           // in-memory or embedded; used in unit tests and v0
  entry_stage      : S0 | S1 | S2 | S3 | S4   // X4 ladder
  runner_up        : String
  switch_metric    : K2MetricId + threshold
  adr              : ADR id when the row deviates from D2/D3
}
```

---

## 5. Design

### 5.1 The rule (HD-4 made operational)

**Build** a component when it meets one of three tests:
- **Contract is mechanism.** Its contract *is* the mechanism (e.g. deny before top-k, integer-deterministic scoring, read-at-`t_safe`, the step protocol with two ledgers).
- **Cost lever.** It is a top-four cost lever in K4 DD7 (RAM bytes per document, extraction, render decisions, model routing).
- **Workaround test.** An off-the-shelf product would need its semantics re-implemented around it.

**Buy** when the contract is a commodity semantics that a mature, permissively licensed product implements and a conformance suite can verify. Examples: create-only object writes, strict-serializable compare-and-swap with leases, relational transactions, Raft-replicated ordered KV, batched transformer inference, a headless browser, DNS recursion.

**Libraries inside built engines are bought.** Async runtime, RPC, TLS, bitmaps, Arrow, compression and HTTP parsing are libraries, not engines.

### 5.2 The component matrix (recommendation · runner-up · switch)

| # | Component (owner rows) | Decision | Recommendation | Lang. | Runner-up | Switch when (K2-measured) |
|---|---|---|---|---|---|---|
| 1 | Object storage (E1, G5) | buy | S3 (reference cloud AWS) through `object_store`; local filesystem in v0 | — | GCS or Azure through the same crate | residency or price outside AWS (q-candidate) |
| 2 | Table format (E1, E2, F1) | buy format, build commit handler | **Lance**, pinned stable `data_storage_version`; external manifest store on CT-358 | Rust | Iceberg with vertical partitioning (`24_E1` D6 O3) | D5 |
| 3 | Derivation control: registry, planner, committer (E2) | build | per `25_E2` D1, D7, D8 | Rust | — | — |
| 4 | Executors and work transport (E2, E4) | build workers; buy queue store | Rust worker binary; PostgreSQL lease queues (`SKIP LOCKED`); KEDA PostgreSQL scaler | Rust | SQS-class managed queues; Ray Data actors for GPU stages | D6 |
| 5 | Relational batch: side tables, ER blocking joins, audits (E2 D10, F3, F6) | buy engine | **DataFusion** in-process, per bucket | Rust | Spark | D6 |
| 6 | Coordination (K2 D11, CT-358) | buy | **etcd**, 5 voters across 3 AZs | (Go server) | FoundationDB | write load > 5×10³/s or data > 4 GiB |
| 7 | Removal quorum (K2 D9, ADR-048) | buy consensus, build service | a separate **etcd** cluster: 2 home + 2 EU + witness | Rust service | — | records > 4 GiB → log-only in etcd, materialised per region in PostgreSQL |
| 8 | Transactional stores: job store, credit ledger, keys, registries, metering, queues (I4, J1, E2) | buy | **PostgreSQL**, one cluster per role; application-level sharding | — | — | — (per-role scaling only) |
| 9 | Crawl-state KV (ADR-007 D5) | buy | **TiKV** ×3 behind `CrawlStateStore`; embedded RocksDB backend at S0–S3 | Rust client | DynamoDB-class managed KV | D8 |
| 10 | Lexical index (G1) | **build** | custom crate per `35_G1` | Rust | Tantivy | D9 |
| 11 | Vector index (G3) | **build** | custom crate per `37_G3`; SIMD via Rust intrinsics | Rust | FAISS through FFI; DiskANN or SSD lists for T2 | D9 |
| 12 | Filter and specialised indexes (G4) | **build** on roaring-rs | custom per `38_G4` | Rust | — | — |
| 13 | Build, shard, tier, publish and shard servers (G5) | **build** | manifests in S3; registry head on etcd | Rust | a whole-engine adoption (Vespa) | rejected (D9) |
| 14 | Request runtime, routing, fusion, rerank orchestration, hydration (H1–H5) | **build** | typed plan executor on tokio; tonic RPC | Rust | — | — |
| 15 | KE query engine and projections (F5) | **build** | partition servers that reuse the G1, G3 and G4 crates | Rust | QLever as an optional C2 analyst projection | D10 |
| 16 | KE construction (F2–F4) | **build** | Rust jobs on DataFusion; LLM extraction through CT-016 | Rust | Spark for cross-bucket shuffles | D10 |
| 17 | Model-serving engine (E3) | buy engine, build envelope | **vLLM** for every role; CT-016 gateway in Rust | Python (engine) | TEI (encoder sub-pools); SGLang (generative) | D11 |
| 18 | LLM gateway data plane (I4 D7, E3 D14) | **build** | Rust: routing, compliance filter, ledgers, quota broker | Rust | LiteLLM proxy; Envoy-based AI gateway | `45_I4` §8 switch |
| 19 | Durable job runtime (I4 D1) | **build** | controllers over PostgreSQL ledgers | Rust | Temporal | `45_I4` §8 switch |
| 20 | Fetch cells and egress gateway (C1–C4, C6) | **build** | hyper, rustls, hickory resolver client | Rust | — | — |
| 21 | DNS tier (C4 D7) | buy | **Unbound** (BSD-3) per zone | — | — | — |
| 22 | Render fleet (C5) | buy browser, build worker | **Chromium via Playwright**, service workers blocked, all requests routed to the gateway | TypeScript | CDP from Rust (chromiumoxide) | D13 |
| 23 | HTML extraction core (D1) | **build** | native page-type-routed rules on html5ever or lol-html; Trafilatura only as the eval baseline | Rust | — | REQ-D1-21 fails → profile; never Python in production |
| 24 | PDF and OCR tiers (D1, C2 tier) | buy models and tools | P0 text layer in Rust; P1 Docling (MIT); P2 olmOCR-class on E3 | Python on GPU pool | — | olmOCR maintenance (F2: last push 2026-03) |
| 25 | API gateway, limiter, spend leases, metering (J1) | **build** | axum and hyper behind a cloud L4/L7 balancer; in-memory GCRA shards; metering spooled into PostgreSQL | Rust | Envoy at the edge | edge TLS or HTTP/3 needs |
| 26 | Developer surfaces (J2) | build spec, buy generator | one OpenAPI source; SDKs in Python and TypeScript; MCP adapter on the official TypeScript SDK | Python, TS | — | — |
| 27 | Observability (K2) | buy | OpenTelemetry instrumentation; Prometheus; Jaeger (all Apache-2.0) | — | managed equivalents | — |
| 28 | Evaluation and quality planes (K1, F6) | build harness, buy libraries | Python on Polars and pylance; Label Studio (Apache-2.0) for labels | Python | — | — |
| 29 | Infrastructure | buy | Kubernetes + KEDA; OpenTofu (MPL-2.0); AWS as the reference cloud, with GPU clouds for blocks (`55_K4` D2) | — | — | q-candidate |
| 30 | Code context (I5) | build index, buy parser | tree-sitter (MIT) | Rust | — | — |
| 31 | Billing provider (J1 D8) | buy | a Stripe-class provider at the CT boundary (Exa DOCUMENTS Stripe, S-053) | — | — | — |

### 5.3 The workspace shape this implies (X4 owns the layout)

There is one Rust workspace. The crates are:
- `contracts`: CT types, shared by every service;
- `adapters/*`: one crate per bought component, each with a trait, a fake and a conformance suite;
- `engines/{lexical, vector, filter, publish}`: used by both G5 and F5;
- `runtime`: H2;
- `dataflow`: E2 plus workers;
- `jobs`: I4;
- `acquire`: C1–C4, C6;
- `extract`: D1;
- `gateway`: J1;
- `ke`: F2–F5.

They build into **one binary with role flags**, so v0 is one process.

Two non-Rust trees sit beside it: `python/` (model-server configs, K1 and F6 harness, SDK) and `ts/` (render worker, SDK, MCP adapter).

---

## 6. Deep dives (mechanism → invariant → decision)

### DD1 — Why the engines are custom, and why that is safe for agents

**Mechanism.** The G-stream contracts carry four properties that no off-the-shelf engine offers together:
- **Byte-identical regional materialisation**: pure builds and integer scoring (`37_G3` D9).
- **Per-document agreement** across lexical, vector and filter views in one release (`39_G5` D1).
- **Deny-set check before shard top-k** (INV-4, `37_G3` D10).
- **Read-set binding** of every shard call (INV-11, `41_H2` D3).

Tantivy is a library and could host parts of G1. But its scoring is Lucene's BM25 over local statistics, and global statistics would have to be shipped as term weights (`35_G1` D9). T2 paging with certified impact prefixes, fixed-point scoring and the URL-ordered docid space shared with G4 would all be ours anyway (F10). FAISS's binary indexes are Hamming-only, while G3 needs float-query asymmetric scoring and three integer stages. In both cases "buy" reduces to "build around", which fails §5.1's test.

**What makes custom agent-safe:**
1. **Exact oracles.** Every custom engine ships an *oracle mode*: exhaustive BM25 over all postings, flat exact int8 or float scan, forward-scan filters. Rank-safety and recall tests compare the optimised path against it on generated corpora, so every pruning, compression or tiering change is a pure refactor checked by property tests.
2. **The v0 scale makes oracle mode the production mode.** At 5×10⁶ docs, 2.3 GB of index fits in RAM (N9), so S0 can ship oracle mode while later stages add the optimised paths behind the same shard contract.
3. **External libraries become test oracles, not dependencies.** FAISS flat search cross-checks recall offline, and Tantivy cross-checks analyser-independent BM25 behaviour on toy corpora.

**Invariant:** INV-11 and INV-25 (no candidate is returned on its compressed-code score alone); INV-X3-c (proposed: an optimised path never ships without equality to its oracle on the conformance corpus).
**Decision:** D9.

### DD2 — One consensus technology for pointers, one relational database for ledgers, one table format for truth

**Mechanism.** HD-2 makes versioned tables the truth, and queues carry pointers. Three kinds of state remain, each with a different consistency need:
- **Pointers and epochs** (≈ 2–3×10² writes/s, N3) need strict serializability, leases and watches. etcd provides exactly these (F7).
- **Ledgers and job records** (≈ 1,500 steps/s, N6) need multi-row transactions with conditional commits (`45_I4` D2 P3). PostgreSQL provides these.
- **Bulk derived data** needs immutable manifests, column patches and a conflict matrix. Lance provides these (F3).

Using one product per kind, never two, gives each failure semantics one owner (`53_K2` D11's rationale against per-team stores).

**Why not one product for all three:**
- etcd caps at 8 GiB.
- PostgreSQL is not an object-store table format.
- A distributed SQL database for everything would sit on a source-available licence (F1: CockroachDB) or add Raft-per-row cost to pointer traffic that is a few hundred writes a second.

**Invariant:** INV-12 (fencing through etcd revisions and PostgreSQL conditional updates); INV-3 (Lance manifests are immutable versions, and cuts name them).
**Decision:** D5, D7.

### DD3 — Language boundaries, and agent-buildability as an engineering property

**Mechanism: three languages, two process boundaries.**
- **The Python boundary is the inference-engine process.** Rust services call vLLM through CT-016, so no Python runs on the request path outside the GPU server. Python also owns the offline planes (K1, F6), which read Lance through pylance and never write production state.
- **The TypeScript boundary is the render worker.** It is stateless and routes every request back to the Rust gateway (`19_C5` D4).
- **The cross-language contract is the CT schema:** protobuf internally and OpenAPI publicly (`51_J2` D2).

**Agent-buildability.** F4 measures fixes in unfamiliar repositories. A greenfield build from this spec differs in three ways the design controls:
- every ticket carries its acceptance tests;
- every bought dependency has a fake, so tests are hermetic (REQ-X3-04, REQ-X3-17);
- the compiler catches the class of error (ownership, `Send` and `Sync`, exhaustiveness) that F4's authors cite as a difficulty for Rust.

The program still does not assume the effect. It measures the first-pass CI-green rate per ticket by language from S0 onwards (REQ-X3-20) and keeps a pre-declared switch (D3).

**Invariant:** INV-X3-a (every boundary is a CT-typed process boundary or an adapter trait).
**Decision:** D1, D3, D15.

---

## 7. Decisions

### D1 — Selection method: weighted criteria, one recommendation per component, and the adapter-plus-conformance rule

**Decision:**
- **Weighting.** Each component is scored on §0.2's criteria. Contract fit and licence are gates; performance and cost weigh high; agent-buildability medium-high; operations medium; preference breaks ties.
- **Adapter rule.** Every **bought stateful component** is reached only through an adapter trait in `adapters/*`, with three parts:
  - a **conformance suite**, derived from the owning note's contract and run against every backend;
  - a **fake** (in-memory or embedded) used in unit tests and v0;
  - a **switch metric** owned by K2.
- **The suites test what technologies don't promise** (DI-139):
  - create-only writes and last-writer-wins for S3;
  - lease expiry and revision fencing for etcd;
  - `SKIP LOCKED` fairness and visibility for PostgreSQL queues;
  - compare-and-swap linearizability under concurrent batch puts for TiKV;
  - Lance's conflict matrix against `24_E1` D6(4).

**Options considered:**
- (a) pick per note, ad hoc;
- (b) one platform for everything (e.g. a single distributed SQL engine);
- (c) weighted criteria plus adapters and conformance suites (chosen).

**Why not the others:**
- (a) recreates the multi-engine drift CF-032 warns about.
- (b) fails licence (F1) or contract fit (DD2).

**Invariant:** INV-X3-a (no bought component is called except through its adapter); INV-X3-b (the stack register is complete and passes the gate).
**Failure mode:** **A fake drifts from the real backend,** so tests pass on the fake and fail in production. *Mitigation:* the same conformance suite runs on the fake and on every real backend in CI (nightly for cloud backends). A fake that passes a test the real backend fails is a bug in the fake.
**Evidence:** E5 on F1–F3, F7–F9; DI-139.

### D2 — Licence and maintenance gate for every dependency

**Decision:**
- **Allowed** in the shipped stack: OSI-permissive licences (Apache-2.0, MIT, BSD, ISC, PostgreSQL, Zlib), and dual-licensed software used under its permissive option (RocksDB under Apache-2.0).
- **Weak copyleft** (MPL-2.0: OpenTofu, Hypothesis) is allowed unmodified as tooling or as a test dependency.
- **Strong copyleft** (GPL, AGPL) is allowed only out of process, unmodified, replaceable, and never in the default reference stack.
- **Excluded:** source-available licences (BSL, SSPL, RSAL, ELv2, ScyllaDB's agreement, CockroachDB's, Redpanda CE).
- **Maintenance gate.** A dependency must not be archived, must have a commit within 90 days and a release within 12 months, unless an ADR accepts it with a replacement plan.
- **Upgrades.** A licence change in an upgrade blocks the upgrade, not the build: the pin holds until an ADR rules.

**Options considered:**
- (a) no policy;
- (b) permissive only, with no exceptions (this would exclude OpenTofu and Hypothesis);
- (c) the tiered policy (chosen, mirroring ADR-020 §2 for models).

**Why not the others:**
- (a) Q-37 expects a public release, and F1 shows four relicensings in the candidate set.
- (b) costs useful tooling for no distribution risk.

**Invariant:** INV-X3-b.
**Failure mode:** **an upstream relicensing after adoption** (the ScyllaDB and Redis pattern). *Mitigation:* the gate runs on every lockfile change; the adapter makes a fork or swap a bounded change; drill DR-1 (§9).
**Evidence:** F1, F2 (E4); ADR-020 §2.

### D3 — Language portfolio: Rust services and engines; Python model plane, evaluation and SDK; TypeScript render worker, SDK and MCP adapter

**Decision:** as in Verdict 1 and DD3. Any other language in the shipped stack needs an ADR. SQL is a query language inside PostgreSQL and DataFusion, not a fourth implementation language. A second systems language would halve the value of the shared `contracts` crate. Rust's `std::arch` intrinsics cover the SIMD kernels that Exa wrote in C++ (F5).

**Options considered:**
- (a) Rust everywhere, including ML (Candle in-process);
- (b) **Rust plus Python plus TypeScript at the edges** (chosen);
- (c) Go services, a C++ or Rust engine core, Python ML;
- (d) a JVM stack (Lucene, Spark, Java services);
- (e) Python services with native extensions.

**Why not the others:**
- (a) gives up vLLM's continuous batching, prefix caching and model coverage (F6). Candle-only serving would be a build.
- (c) puts a GC and a second systems language on the cost-setting paths (F11, N1) for a modest gain in agent success. Go is *below* Rust on SWE-bench Multilingual and below it on Multi-SWE-bench for the reported model (F4).
- (d) brings a GC on index RAM, Spark contradicts ADR-011's single code path, and the JVM is a second runtime.
- (e) fails N2 (parse 121 ms vs 25 ms) and the per-request CPU budgets.

**Runner-up:** (c), restricted to the control-plane services (J1 gateway, I4 controllers, registries), with engines staying in Rust.
**Switch when:** at the end of S1 (X4), Rust tickets' first-pass CI-green rate is < 0.7× that of Python tickets over ≥ 30 tickets, and the post-mortems attribute > 50% of the failures to language mechanics (borrow, lifetime, async). The switch applies to the control plane only.
**Invariant:** INV-X3-a.
**Failure mode:** **slow compile times stall agent iteration.** *Mitigation:* crate-level granularity, `cargo check` in inner loops, a feature-gated binary, and a shared target cache in CI (X4 sizes it).
**Evidence:** N1, N2; F4, F5, F11 (E4, E1, E3); E5.

### D4 — HD-4: build the engines, buy the commodities (§5.1, §5.2)

**Decision:** §5.1 is the rule and §5.2 is the result. The KE projections reuse the web-index crates: alias FTS from G1, entity vectors from G3, and attribute, geo and series projections from G4. **One custom engine family serves both stacks.** HD-1's separate serving engines are separate *deployments* of shared code.

**Options considered:**
- (a) whole-engine adoption (Vespa, OpenSearch or Qdrant; a graph database for the KE);
- (b) library-first (Tantivy plus FAISS inside our shard servers);
- (c) contract-first custom engines with oracle modes (chosen).

**Why not the others:**
- (a) fails contract fit on DD1's four properties.
- (b) reduces to (c) plus integration cost (F10).

**Invariant:** INV-4, INV-11, INV-25, INV-X3-c.
**Failure mode:** **custom-engine defects hide behind performance work.** *Mitigation:* the oracle gate (REQ-X3-11) and K1 per-slice recall gates, including Q-39(c)'s T2 floor of 0.90.
**Evidence:** F10 (E4); `35_G1` §8, `37_G3` §8, `33_F5` §9 (E5); `04_A4` F4 (E1: Exa built custom).

### D5 — The table substrate is Lance (closes OQ-131; CL-177 verified)

**Decision:**
- **Format.** Lance on S3 for every versioned table: observations, `docs`, derived columns, KE tables, history metadata.
- **Pinned storage version.** Every writer uses one pinned stable `data_storage_version`, and a mixed-version writer is refused at startup (REQ-X3-07).
- **Fenced commits.** Commits go through Lance's external-manifest-store option (`24_E1` F1), implemented over CT-358 (etcd compare-and-swap on `(table, expected version, committer epoch)`, `24_E1` D3).
- **Stable row ids** are enabled at creation (F3), because migrating later requires quiescing writers and dropping indices.
- **Secondary indices.** We build no Lance secondary indices on serving paths: our engines are separate (D9), and Lance indices still use row addresses (F3).
- **Scans.** DataFusion or pylance where a planner is needed.

**Options considered:**
- (a) **Lance** (chosen): native two-dimensional fragments, published conflict matrix, deletion files, opt-in stable row ids, Rust core;
- (b) Iceberg v3 with vertical partitioning (`24_E1` D6 O3): one table per column family, merge-joined by `doc_key`;
- (c) Delta;
- (d) a wide-column KV.

**Why not the others:**
- (b) pays a key join on every read that needs two families. Its column files are v4, which is not adopted (F3).
- (c) has the same shape as (b), with a serial log.
- (d) fails cost (`24_E1` D6: ≈ $0.48M/month vs object storage).

**Runner-up:** (b).
**Switch when:** either of two triggers fires:
- Lance breaks read compatibility of our pinned stable storage version, or its conflict matrix fails `24_E1` D6(4)'s conformance cases;
- Iceberg v4 column files are formally adopted and two independent writer implementations pass the same conformance suite, *and* Lance's release cadence costs > 1 engineer-week per quarter in adapter churn.

**Invariant:** INV-1, INV-2, INV-3, INV-E1-a.
**Failure mode:** **a major Lance upgrade changes commit semantics.** *Mitigation:* the adapter pins the version; upgrades run the conformance suite plus a shadow-commit replay before rollout.
**Evidence:** F3, F9 (E4); `24_E1` D6 (E5); `01_A7` F14, F20 (E1, comparison only).

### D6 — Derivation execution and transport (closes CF-032's technology half under ADR-011)

**Decision:**
- **Control layer.** One Rust control layer (registry, planner, committer) per `25_E2` D1, D7, D8.
- **Executors** under the planner are of three kinds, none of them a separate engine:
  - **(i)** a Rust worker binary per CPU stage group, which leases E2 work descriptors;
  - **(ii)** E3's GPU pools through CT-016, as warm model-resident vLLM servers (`26_E3` D6);
  - **(iii)** the LLM gateway, for selective extraction.
- **Work transport.** Leased per-class queues are PostgreSQL tables consumed with `SKIP LOCKED` (F9). Each message is a pointer to a 1,000–5,000-row descriptor (N5: < 10³ messages/s). KEDA's PostgreSQL scaler scales workers on first-attempt age and backlog (`27_E4` D5).
- **Relational batch.** Aggregate side tables, ER blocking joins and audit queries run in **DataFusion** inside the worker, per bucket.
- **Not in the C0 default stack:** Spark, Flink, Ray.

**Options considered:**
- (a) a streaming engine plus a batch engine (CF-032's prior design);
- (b) Ray Data as the executor (exa-d's choice, `01_A7` F14);
- (c) Spark Structured Streaming;
- (d) a managed queue (SQS-class) plus our workers;
- (e) PostgreSQL queues plus our workers plus DataFusion (chosen).

**Why not the others:**
- (a) is two code paths for one column (ADR-011).
- (b) is Python-first, its fault model is a cluster's, and it duplicates the planner's backpressure (`25_E2` D2). It stays the runner-up for GPU stages if our leasing cannot hold E3's utilisation targets.
- (c) Exa's own talk reports it "didn't scale linearly" (`01_A7` F15).
- (d) is equivalent and is the runner-up. It is cloud-proprietary and needs LocalStack-class emulation in tests, and LocalStack is archived (F2).

**Switch when:** any of three triggers fires:
- queue throughput needs > 5×10³ messages/s per class: go to (d) or a broker;
- E3 write-pool utilisation stays < 0.7 for a week because of executor leasing (not demand): adopt Ray actors for GPU stages only;
- a cross-bucket shuffle cannot meet the ≤ 24 h projection rebuild SLO (`29_F1` D8): add Spark for that job class, under ADR-011's "executors, not engines".

**Invariant:** ADR-011 (one planner code path, REQ-E2-14); INV-2; INV-12 (committer epochs).
**Failure mode:** **a hot queue table bloats** from dead tuples under high churn. *Mitigation:* partition queue tables by class and day, drop whole partitions, autovacuum alarms in K2.
**Evidence:** F9 (E4); N5 (E5); `01_A7` F15 (E1, comparison only).

### D7 — Coordination on etcd; ledgers and jobs on PostgreSQL; the removal quorum on its own etcd cluster (realises CT-358)

**Decision:**
- **(a) Home-region coordination.** One etcd cluster (5 voters, 3 AZs) per home region carries every CT-358 namespace: crawl ownership, committer epochs, the release registry head, KE promotion and the oracle high-water mark, and relay, scheduler and partition leases. Watches are doorbells only, and every correctness decision re-reads linearizably (F7).
- **(b) Removal quorum.** A **separate** etcd cluster spans 2 home voters, 2 EU voters and a witness (`53_K2` D9, ADR-048). It holds suppression records and the deny-epoch head, with election timeouts tuned to cross-region RTT.
- **(c) PostgreSQL, one cluster per role:**
  - the job store per region, sharded by `team_id` (`45_I4` D13);
  - a control database in the home region (keys, credit ledger, registries, metering aggregates; `50_J1` D2, D6, D7);
  - work queues (D6).

  These are never one shared instance at the design point.

**Options considered:**
- coordination on (i) etcd, (ii) FoundationDB, (iii) ZooKeeper;
- ledgers on (i) PostgreSQL, (ii) a distributed SQL database, (iii) FoundationDB.

**Why not the others:**
- FoundationDB is an excellent substrate, but it would be a third consensus technology for no requirement etcd misses at N3's load.
- ZooKeeper is a JVM.
- Distributed SQL candidates are source-available (F1) or add cross-shard transactions that `45_I4` D13 avoids by sharding on `team_id`.

**Switch when:** either of two triggers fires:
- the removal quorum's records exceed 4 GiB (half of etcd's suggested 8 GiB; ≈ 4.5×10⁷ records at 96 B): keep only the log tail and the epoch head in etcd, and materialise records per region in PostgreSQL as a deterministic state machine;
- coordination writes exceed 5×10³/s: shard namespaces across clusters.

**Invariant:** INV-12, INV-4 (removal acknowledgements durable in two regions), INV-10.
**Failure mode:** **a watch never fires during an etcd brown-out** (F7). *Mitigation:* holders poll at the view-freshness interval (`18_C4` D2 `V` = 3 s) and self-fence on staleness. Watches only shorten latency.
**Evidence:** F7, F9 (E4); N3, N6, N7 (E5).

### D8 — The crawl-state KV is TiKV at scale-out, with an embedded RocksDB backend until then (closes CF-002's product question)

**Decision:**
- **Trait.** `CrawlStateStore` encodes ADR-007 D5's five operations: batched lookups and inserts per vbucket, exactness, conditional per-key writes, ordered range reads, bulk rebuild.
- **S0–S3.** An embedded **RocksDB** backend (Apache-2.0 option). One process owns all vbuckets, so `REQ-C2-01`'s stale-write rejection is a local compare under the vbucket's epoch.
- **S4 and the design point.** **TiKV**:
  - keys prefixed by vbucket (4,096), so a batch touches few Raft regions;
  - Raft ×3 (`kv_replicas` = 3, unchanged);
  - fencing writes through compare-and-swap in atomic mode, or, if that costs > 2× write throughput, through TxnKV batches that write the per-vbucket fence key;
  - rebuilds by SST import.

**Options considered:**
- (a) TiKV;
- (b) DynamoDB-class managed KV (Exa's disclosed choice, `01_A7` F16);
- (c) FoundationDB;
- (d) Cassandra;
- (e) ScyllaDB;
- (f) an owner-local embedded store inside crawl cells with object-store checkpoints.

**Why not the others:**
- (b) ≈ $0.42M/month on demand vs ≈ $0.144M self-run (N8), and it is the only cloud-proprietary API that would enter the core path. It is the runner-up.
- (c) is tested only to 100 TB, below 121.9 TB per copy (F7).
- (d) has Paxos lightweight transactions on every fenced write.
- (e) has a source-available licence (F1).
- (f) changes ADR-007's ×3 role and puts non-owner reads (Snapshot's version index, D3's simhash) on crawl cells. It is recorded as an open question, not decided here.

**Switch to (b) when:** S4 load tests show TiKV cannot sustain 2× N4's write rate on the priced 18-node fleet, or the `tikv-client` crate lags a needed server feature for more than two quarters, or the operator prefers managed services at G2.
**Invariant:** INV-26 (no silent URL loss; exact seen-test), INV-12 (owner epochs), ADR-007's "never durable truth".
**Failure mode:** **the Rust client is immature** (F2: 0.4.0). *Mitigation:* one adapter, a conformance suite with concurrent compare-and-swap and batch-put cases, and a nightly suite against a TiKV playground. If the client blocks, a thin sidecar over TiKV's Go client is the bounded fallback.
**Evidence:** F2, F7, F8 (E4); N4, N8 (E5).

### D9 — The web-index engines are custom Rust crates with oracle modes (HD-4 for G1, G3, G4, G5)

**Decision:**
- **What is built.** The four G-stream designs exactly as specified (`35_G1` D1–D13, `37_G3` D1–D11, `38_G4` D1–D12, `39_G5` D1–D12), as crates shared with F5 (D4), with no engine adopted whole.
- **Bought libraries inside:**
  - roaring-rs for bitmaps;
  - a zstd binding for packs;
  - tokio and tonic for shard RPC;
  - Rust `std::arch` intrinsics for the fast-scan and popcount kernels.
- **Oracles in tests:** flat search in FAISS (offline recall cross-check) and Tantivy (toy-corpus BM25 sanity). Neither is a runtime dependency.
- **Runners-up:**
  - G1: Tantivy as the in-shard posting engine behind CT-G1;
  - G3: FAISS through FFI for stage A and B kernels, or DiskANN or SSD lists for T2 at `37_G3` D11's trigger.

**Switch when:**
- **G1:** at S4, the custom lexical crate misses its p99 budget or its 2.0 B/posting size target by > 25% after one optimisation cycle. Then trial Tantivy behind the same shard contract on T1 and T2 only.
- **G3:** the custom kernel trails FAISS by > 20% QPS at equal recall on the D8 harness. Then link FAISS's kernel. T2 moves off RAM only at G3 D11's trigger or when a K1-gated T2 slice regresses below Q-39(c)'s 0.90 floor.

**Why not the others:** DD1 and D4.
**Invariant:** INV-4 (deny before top-k), INV-11, INV-25, INV-X3-c.
**Failure mode:** **an optimised path diverges from its oracle in a rare case** (e.g. block-max bounds with negative IDF). *Mitigation:* property tests over generated corpora; the release gate requires oracle equality on the conformance corpus; K1's live slices catch the rest.
**Evidence:** F10 (E4); DD1 (E5); `04_A4` F4, F5 (E1, comparison only).

### D10 — KE engines: custom partition servers on the shared crates; no graph database; DataFusion for ER batch; QLever only as an optional analyst projection (closes OQ-168, OQ-194, OQ-217)

**Decision:**
- **F5 serving.** F5's partition servers (`33_F5` D3) are Rust services. They hold the projections built from Lance tables (`29_F1` D8): adjacency and attribute postings on roaring-rs, alias FTS on the G1 crate, entity vectors on the G3 crate, and geo and series on the G4 crate.
- **The plan IR and planner are custom** (`33_F5` D1, D7). Worst-case-optimal joins are not built (`33_F5` §11).
- **ER batch** (F3): blocking joins and candidate generation run on DataFusion per bucket. The ANN blocking route uses the G3 crate. MCL clustering is a custom batch job (OQ-194).
- **Analyst access (OQ-168).** An optional SPARQL projection on QLever (Apache-2.0, maintained) is a C2 extension built from the same tables. It is never truth and never on the serving path.
- **Model class per extraction template (OQ-182)** is not a technology choice. F6's per-predicate bake-off decides it under ADR-020's licence policy. vLLM serves every candidate class (F6), so the choice does not constrain the stack.

**Options considered:**
- (a) a property-graph database as the KE engine;
- (b) an RDF store as the engine;
- (c) composed OSS engines, one per projection (a vector database, a search engine, a TSDB, a geo database);
- (d) custom partition servers on shared crates (chosen).

**Why not the others:**
- (a) and (b) are rejected as the system of record by `29_F1` D8. As serving engines they break the single `t_safe` watermark per partition (`33_F5` D4).
- Kuzu is archived (F2), and Neo4j's community edition is GPL-3.0 (strong copyleft in process).
- (c) creates five consistency domains, which `38_G4` D12 and `33_F5` §9 reject (one watermark protocol).

**Runner-up:** for ER only, Spark if a single bucket's join exceeds one node (D6 switch).
**Invariant:** INV-3 (`t_safe` reads), INV-F1-f (projections rebuildable), INV-13.
**Failure mode:** **projection rebuild exceeds the 7-day base window** (`29_F1` D8). *Mitigation:* parallel per-bucket DataFusion rebuilds, with a K2 rebuild-time SLO ≤ 24 h.
**Evidence:** F2, F10 (E4); `29_F1` D8, §6; `33_F5` §9 (E5).

### D11 — The model plane runs vLLM behind a custom CT-016 envelope

**Decision:**
- **Engine.** vLLM processes serve every model set: the `embed` runner (Qwen3-Embedding-0.6B), the `classify`/`score` runner (MiniLM light reranker; Qwen3-Reranker-0.6B heavy), and the generative runner (claim extraction, the self-hosted verification lane, `verify-small`). Prefix caching and structured outputs are on where `26_E3` D9 and `45_I4` D9 call for them.
- **Envelope.** CT-016's envelope, admission, priorities, lending and certificates are Rust (`26_E3` D1–D3).
- **Certificates.** Each model-set certificate records the vLLM version, the attention backend and the GPU class (`26_E3` D15). An engine upgrade is a model-set change that passes K1 gates (REQ-X3-12).
- **CI.** A deterministic **fake model server** implements CT-016 (hash-seeded vectors, fixed logits), so contract tests need no GPU. A nightly job runs the real small models.

**Options considered:**
- (a) one engine (vLLM);
- (b) TEI for encoders plus vLLM for generation;
- (c) Triton with compiled backends;
- (d) in-process Candle in Rust.

**Why not the others:**
- (b) adds a second engine, and TEI cannot serve the heavy reranker (F6).
- (c) costs a compilation step per model and adds operational surface.
- (d) means building batching and paging (F6).

**Runner-up:** (b) for the embedding sub-pool only.
**Switch when:** TEI beats vLLM by > 20% tokens/s per GPU at equal p99 on the E3 benchmark for the embedding profile.
**Invariant:** INV-11 (model set in the read set), HD-9 (off-the-shelf weights only).
**Failure mode:** **an engine upgrade silently changes scores** (numerics, kernels). *Mitigation:* certificates and canaries (`26_E3` D13); upgrades are migrations under `36_G2` D10's rules.
**Evidence:** F6 (E4); `36_G2` D1, `43_H4` D2 (model picks).

### D12 — Agentic runtime: confirm the hand-rolled job runtime and LLM gateway; no agent framework in the product path (DI-377, DI-393; RK-179)

**Decision:**
- **Job runtime.** I4's controllers, step protocol and two ledgers (`45_I4` D1–D3) are Rust over the PostgreSQL job store (D7).
- **LLM gateway.** The data plane is a Rust HTTP client pool with I4 D7's routing and D8's quota broker. Providers sit behind one adapter, so RK-179's multi-provider capacity is configuration, not code.
- **Structured outputs** use provider JSON-schema modes, or vLLM's `structured_outputs` for self-hosted lanes (F6).
- **No agent framework.** Graph and state-machine frameworks and multi-agent chat frameworks are not in the product path: the controllers *are* the state machine (`45_I4` D1). They may be used in offline K1 experiments.

**Options considered:**
- (a) Temporal-class engine plus a framework;
- (b) DBOS-style checkpoints;
- (c) hand-rolled (chosen in `45_I4` D1);
- (d) an OSS LLM proxy (LiteLLM, Envoy-based) as the gateway.

**Why not the others:** as `45_I4` §8 argues.
- (a) history caps vs ≈ 60 MB payloads (F13).
- (d) lacks the two ledgers and deadline and criticality routing. It is the runner-up data plane if it accepts our policy and ledger hooks (I4's own switch).

**Invariant:** INV-16, INV-12, INV-6.
**Failure mode:** **an agent-built controller loses determinism across deploys.** *Mitigation:* `controller_version` pinning and replay tests (`45_I4` D1, REQ-I4-34).
**Evidence:** F13 (E4); `45_I4` D1, D7, §8.

### D13 — Acquisition and processing technologies

**Decision:**
- **(a) Fetch cells and egress gateway.** Rust on hyper with rustls (certificate verification on), h2 by ALPN, and hickory as the stub resolver client.
- **(b) DNS tier.** Unbound caching recursors per zone (`18_C4` D7).
- **(c) Render.** Chromium driven by **Playwright** in a TypeScript worker:
  - one browser per sandbox, single-use contexts (`19_C5` D6);
  - `serviceWorkers: 'block'`;
  - `context.route('**/*')` forwards every request to the owning cell's gateway and fulfils from its response;
  - WebSockets are refused unless the gateway proxies them (F12);
  - the namespace has no route, so misses fail closed.
  - **Eval pool and v0:** a managed browser service is allowed under `19_C5` D14's INV-C5-a condition.
- **(d) Extraction.** A native Rust core (html5ever DOM; lol-html for streaming pre-passes) meets REQ-D1-21. Trafilatura (Apache-2.0) runs only in the K1 extraction harness as a baseline.
- **(e) PDF.** The P0 text layer is a Rust binding to a PDFium-class library, chosen by X4 under D2's gate. P1 and P2 run on E3 GPU pools in Python: Docling (MIT); an olmOCR-class VLM (Apache-2.0) under ADR-019 §4's C2 budget.

**Options considered (render):**
- (i) Playwright (TypeScript);
- (ii) raw CDP from Rust (chromiumoxide);
- (iii) a managed browser everywhere.

**Why not the others:**
- (ii) has a slower release cadence (F2: last push 2026-04) and is less familiar to agents. It is the runner-up.
- (iii) costs 4.5× at the design point (`19_C5` D14).

**Switch (render) when:** Playwright's per-context overhead adds > 10% to C5's measured cost per render, or an interception gap appears that the conformance page set cannot close.
**Invariant:** INV-C5-a (every browser request passes the gateway), INV-C4-a, INV-6.
**Failure mode:** **a browser request escapes interception.** *Mitigation:* defence in depth (no route in the namespace) plus a conformance page set (service worker, WebSocket, prefetch, beacon, popup) asserting zero un-gatewayed egress (REQ-X3-15).
**Evidence:** F12, F2 (E4); N2; `21_D1` §9.

### D14 — Platform and cross-cutting technologies

**Decision:**
- **J1 gateway.** Rust (axum, hyper) behind a cloud load balancer. The GCRA limiter is a sharded in-memory Rust service (`50_J1` D3; "one timestamp per cell"). Metering is spooled locally and group-committed into PostgreSQL with deterministic event ids (`50_J1` D7). Idempotency lives in the I4 job store (`50_J1` §1).
- **J2.** One OpenAPI source generates the Python and TypeScript SDKs (`51_J2` D2). The generator is pinned by X4 under D2. The MCP adapter uses the official MCP TypeScript SDK; its licence is in transition from MIT to Apache-2.0, and both are permissive.
- **K2.** OpenTelemetry instrumentation, Prometheus metrics, Jaeger traces. Tail-based retention per `41_H2` D12.
- **K1 and F6.** A Python harness on Polars and pylance. Label Studio handles annotation (OQ-233). Tier-1 data-quality guards are hand-written checks in the CT-211 registry, run in DataFusion, not a Spark-based constraint library (Deequ). Great Expectations is the runner-up for analyst-authored checks.
- **Infrastructure.** Kubernetes and KEDA; OpenTofu for infrastructure as code; AWS as the reference cloud (the `55_K4` price-book basis), with GPU clouds and capacity blocks per `55_K4` D2.
- **I5.** tree-sitter for error-tolerant parsing.

**Options considered:** Envoy as the gateway; Terraform (excluded, BSL); Grafana Tempo (AGPL; allowed out of process, not the default).
**Why not the others:** `50_J1` §8 (the semantics are ours); D2.
**Invariant:** INV-10 (per-region deployments), INV-18 (wire compatibility from one API source).
**Failure mode:** **a managed equivalent replaces a K2 backend** and drops the ZDR sink registration. *Mitigation:* `53_K2` D1's sink registry is part of the adapter conformance suite.
**Evidence:** F1, F2, F9 (E4).

### D15 — The prototype path for the reference build

**Decision.** X4 owns the ladder. X3 fixes *which technology enters at which stage* and *what replaces it*. The rule: **v0 runs the design-point contracts with the smallest real backends, and every distributed product enters only at S4.**

| Stage (X4) | What runs | Bought backends | Custom engines | Hermetic CI |
|---|---|---|---|---|
| **S0** vertical slice (bounded corpus, Q-15 → X4) | one binary (`--roles all`) | PostgreSQL 1 node and etcd 1 node (containers); `object_store` local filesystem; Lance local; embedded RocksDB state store; vLLM on one GPU *or* the fake model server; external LLM provider | lexical, vector, filter and publish in **oracle mode**; H2 executor; E2 planner in-process; J1 minimal | yes: fakes for all bought components; no network |
| **S1** contents and highlights | + rerank models, highlights; Playwright worker (one browser) or a managed browser | same | content packs, H5 | yes |
| **S2** knowledge and entities | + KE tables; F5 in one process; DataFusion ER | same | KE projections on shared crates | yes |
| **S3** agentic jobs | + I4 controllers; LLM gateway (one provider plus one self-hosted small model) | same | job runtime | yes (provider fake) |
| **S4** scale-out | multiple nodes per role | Kubernetes + KEDA; S3; etcd 5 nodes; PostgreSQL per role; **TiKV**; Unbound | optimised paths (codecs, IVF, T2 paging, block-max) gated by oracle equality | nightly against real backends |

**Options considered:**
- (a) a commodity prototype first (Elasticsearch or Vespa plus a vector database), replaced later (CL-241's "commodity engines as prototypes");
- (b) design-point contracts on oracle-mode custom engines (chosen);
- (c) full distributed stack from S0.

**Why not the others:**
- (a) throws away every integration, and its semantics (local BM25 statistics, no deny-before-top-k, no read-set binding) would leak into tests that later break.
- (c) makes S0 unbuildable on one host and slow to test.

**Invariant:** the same contracts at every stage (§0.3); INV-X3-c.
**Failure mode:** **oracle mode hides performance debt until S4.** *Mitigation:* S0 records per-stage CPU and bytes per document against the worksheet's v0 column, and S4 gates the optimised paths on both oracle equality and budget.
**Evidence:** N9 (E5); F2, F9 (E4).

### D16 — removed (Q-43(b))

*(omitted from the public edition)* The decision is withdrawn and OQ-388 closes under Q-43(b). The id is kept so that references stay stable.

---

## 8. Trade-offs and alternatives (by mechanism; Exa labelled)

| Concern | Chosen | Alternatives (mechanism) | Switch when | Exa (labelled) |
|---|---|---|---|---|
| Systems language | Rust: no tracing GC, `std::arch`, ownership checked at compile time | Go (GC cost ∝ live heap, F11); C++ (weakest agent rates, F4); JVM (GC plus a second build) | D3 | **DISCLOSED** "All in Rust" engines; C++ hot kernel (2024) (F5) |
| Index engines | custom crates with oracle modes | whole engines (Vespa, OpenSearch, Qdrant); libraries (Tantivy, FAISS) | D9 | **DISCLOSED** custom vector and BM25 engines (`04_A4` F4, F5) |
| Table format | Lance (two-dimensional fragments) | Iceberg v3 plus vertical partitions; Delta; wide-column KV | D5 | **DISCLOSED** Lance on S3 (`01_A7` F14, F15) |
| Derivation execution | one planner; Rust workers; PostgreSQL queues; DataFusion | Ray Data actors; Spark streaming; managed queues | D6 | **DISCLOSED** Ray Data → Spark → Skeleton on K8s, SQS, KEDA (`01_A7` F15) |
| Crawl-state KV | TiKV ×3 (S4); RocksDB (S0–S3) | DynamoDB (managed, ≈ 2.9×); FoundationDB (≤ 100 TB tested); ScyllaDB (licence) | D8 | **DISCLOSED** DynamoDB plus Valkey (transcript) vs ScyllaDB (abstract), CF-002 |
| Coordination | etcd | FoundationDB; ZooKeeper | D7 | **UNKNOWN** |
| Inference engine | vLLM, every role | TEI plus vLLM; Triton; in-process Candle | D11 | **DISCLOSED** a Rust server serving Torch (2024); current engine **UNKNOWN** |
| Job runtime | hand-rolled over PostgreSQL | Temporal; DBOS; agent frameworks | `45_I4` §8 | **UNKNOWN** (`45_I4` §8) |
| Render | Playwright worker | raw CDP from Rust; managed browsers | D13 | **E3** role text names TypeScript, Playwright, CDP (F5) |
| Prototype | oracle-mode custom engines | commodity prototype, replaced later | D15 | n/a |

**Where we deliberately differ from a naive reading:**
- "Use Elasticsearch" fails deny-before-top-k, read-set binding and the licence.
- "Use a graph database for the KE" breaks the one-watermark rule.
- "Use Temporal" hits history caps.
- "Rust is too hard for agents" is a measurable claim, so D3 measures it.

---

## 9. Failure modes and drills

| Id | Failure | Detect | Recover | Invariant kept |
|---|---|---|---|---|
| DR-1 | An upstream relicenses (the ScyllaDB and Redis pattern) | the licence gate on a lockfile change (REQ-X3-02) | hold the pin; ADR; swap through the adapter, conformance suite green on the replacement | INV-X3-b |
| DR-2 | An upstream is abandoned (MinIO, Kuzu, LocalStack) | the maintenance gate (archived, or no release in 12 months) | ADR with a replacement plan; fork only if the conformance suite pins behaviour | INV-X3-b |
| DR-3 | A Lance upgrade changes commit or conflict behaviour | conformance suite plus shadow-commit replay | stay on the pin; report upstream | INV-3 |
| DR-4 | A vLLM upgrade shifts scores | certificate mismatch; K1 canaries | roll back the model set; upgrade as a migration | INV-11 |
| DR-5 | An etcd watch stalls | view age > `V` | poll and self-fence; restore the cluster | INV-12 |
| DR-6 | TiKV atomic compare-and-swap halves throughput | S4 load test (REQ-X3-10) | TxnKV fence-key batches; else D8's runner-up | INV-26 |
| DR-7 | An optimised index path diverges from its oracle | oracle-equality gate | block the release; property-test minimisation | INV-X3-c |
| DR-8 | Agent build throughput stalls in Rust | first-pass CI-green rate (REQ-X3-20) | D3's control-plane switch to Go | — |
| DR-9 | A render request escapes interception | the conformance page set | quarantine the render profile (`19_C5` D13) | INV-C5-a |

---

## 10. Evolution (v0 → design point → 10×)

| Stage | Technology changes | What deliberately stays |
|---|---|---|
| v0 (S0–S3) | one host; fakes in CI; embedded RocksDB; local filesystem object store; single-node PostgreSQL and etcd | every contract; every adapter trait; the Lance storage version |
| S4 scale-out | Kubernetes, KEDA, S3, TiKV, multi-node etcd and PostgreSQL; optimised engine paths | crates and binaries (roles split by flag) |
| Design point | two regions; the removal quorum cluster; GPU pools per `26_E3`; capacity blocks | one language per tier; one inference engine |
| 10× | T2 lists to NVMe or DiskANN at G3 D11; per-tier brokers (`39_G5` §10); more PostgreSQL shards for jobs; TiKV region count | no new consensus technology; no second table format |

---

## 11. Invariants upheld, and how

| Invariant | How the chosen technology upholds it |
|---|---|
| INV-1 (bytes never change) | S3 create-only writes (`If-None-Match: *`, `24_E1` F4) through `object_store`; Lance immutable fragments |
| INV-3 (reads through cuts and manifests) | Lance versions are immutable manifests; release manifests are S3 objects named by CAS'd registry heads in etcd |
| INV-4 (deny everywhere, fail closed) | the removal quorum on its own etcd cluster (D7b); deny-before-top-k inside custom shard servers (D9) |
| INV-10 (region confinement) | per-region deployments; adapters refuse cross-region endpoints by configuration lint |
| INV-11 (one read set) | read-set types in the `contracts` crate; model-set certificates include the engine version (D11) |
| INV-12 (forward-only, fenced) | etcd revisions and leases; PostgreSQL conditional updates; TiKV compare-and-swap or fence-key transactions |
| INV-26 (no silent URL loss) | the KV is the exact authority; Bloom filters only accelerate (conformance case) |
| **INV-X3-a** (proposed) | every bought component is reached only through its adapter trait, whose conformance suite passes on every backend |
| **INV-X3-b** (proposed) | the stack register is complete and every row passes D2's gate, or names an ADR |
| **INV-X3-c** (proposed) | an optimised engine path ships only with equality to its oracle mode on the conformance corpus |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (E1, 2024–2026): Rust engines with a C++ kernel; Lance on S3; Ray Data, then Spark, then Skeleton (Python graphs on K8s, SQS, KEDA); DynamoDB and Valkey for state.
> - **E3** role text: Rust, C++ and Go for engines; Python and Spark for KE data; TypeScript and Playwright for crawling.
> - **UNKNOWN:** Exa's coordination store, inference engine and job runtime.

---

## Open questions

1. **Language preference (q-candidate 1).** No operator preference is recorded. *Hedge:* drafting proceeds on D3. Overruling to Go for services changes Part XIV rows 3–4, 14 and 18–20 and X4's toolchain. Engines stay Rust under any ruling short of a full reversal.
2. **Self-run TiKV vs managed DynamoDB for crawl state (q-candidate 2).** About $0.28M/month at on-demand list (N8) against an operations surface. *Hedge:* the trait makes it an S4 decision. The cost would be lower with reserved capacity, which is not priced here.
3. **Reference cloud = AWS (q-candidate 3).** This is consistent with the `55_K4` price book and Exa's disclosed stack. The core path uses no proprietary API under D8's recommendation.
4. **Licence policy (q-candidate 4).** Confirm the exclusion of source-available products and the strong-copyleft out-of-process rule (D2). This is an extension of ADR-020 §2 to software.
5. **Closed by Q-43(b).** *(omitted from the public edition)*
6. **Owner-local crawl state (not decided).** Embedding the state store in crawl cells with object-store checkpoints (D8 option f) could drop the KV fleet, but changes ADR-007's ×3 role and the non-owner read paths. It goes to C1/E1 owners as a measured evolution after S4.
7. **PDF P0 library.** The licence of the PDFium-class binding is to be confirmed by X4 under D2.
8. **Not priced here.** TiKV placement-driver nodes, etcd clusters and per-role PostgreSQL clusters are small, but they enter worksheet v2 (ADR-054) as rows.

## Spec requirements emitted

1. **REQ-X3-01 (MUST)** The stack register (CT-X3-1) lists every runtime dependency with its pinned version, SPDX licence, maintenance state, adapter trait, conformance suite, fake and switch metric. *Acceptance:* a CI check fails on any lockfile entry missing from the register.
2. **REQ-X3-02 (MUST)** The licence gate (D2) runs on every dependency change. *Acceptance:* introducing a source-available or in-process strong-copyleft dependency fails CI unless an ADR id is attached.
3. **REQ-X3-03 (MUST)** The maintenance gate flags archived dependencies or ones with no release in 12 months. *Acceptance:* a weekly job reports flagged rows, and each has an ADR within 30 days.
4. **REQ-X3-04 (MUST)** Every bought stateful component has an adapter trait, a fake and a conformance suite run against every backend. *Acceptance:* CI runs each suite on the fake; nightly runs it on each real backend; both pass.
5. **REQ-X3-05 (MUST)** Services and engines are Rust; Python is limited to the inference-engine processes, K1/F6 harnesses and the Python SDK *(rewritten by Q-43(b))*; TypeScript to the render worker, the TypeScript SDK and the MCP adapter. *Acceptance:* a repository lint maps every source tree to a permitted language.
6. **REQ-X3-06 (MUST)** CT types live in one `contracts` crate. Protobuf and OpenAPI artefacts are generated from or checked against it. *Acceptance:* a schema-diff check in CI.
7. **REQ-X3-07 (MUST)** Lance tables are written with one pinned stable `data_storage_version`, stable row ids enabled at creation, and commits through the CT-358 external manifest store. *Acceptance:* a writer with a different storage version refuses to start; the `24_E1` D6(4) conflict cases pass.
8. **REQ-X3-08 (MUST)** No Spark, Flink or Ray process is part of the C0 default stack. Executors share one planner code path (ADR-011). *Acceptance:* the deployment manifest lint; REQ-E2-14's restart test.
9. **REQ-X3-09 (MUST)** CT-358 runs on etcd. Watches are never the sole trigger of a correctness decision. *Acceptance:* with watches disabled, the fencing drills (C4 zombie owner, G5 registry CAS) still pass by polling.
10. **REQ-X3-10 (MUST)** The `CrawlStateStore` conformance suite covers ADR-007 D5's five operations, plus concurrent compare-and-swap under batch puts. It passes on the RocksDB and TiKV backends. TiKV atomic-mode throughput is measured at S4. *Acceptance:* a suite report plus a load report at 2× N4.
11. **REQ-X3-11 (MUST)** Each custom index engine has an oracle mode. Optimised paths ship only with oracle equality on the conformance corpus. *Acceptance:* a release-gate check.
12. **REQ-X3-12 (MUST)** The model-set certificate records the vLLM version, attention backend and GPU class. An engine upgrade is a model-set change through K1 gates. *Acceptance:* a certificate-schema check; the upgrade drill DR-4.
13. **REQ-X3-13 (MUST)** The job runtime and LLM gateway are in-house per `45_I4` D1 and D7. No agent framework is a runtime dependency of the product path. *Acceptance:* the stack-register lint.
14. **REQ-X3-14 (MUST)** The production HTML extractor is native and meets REQ-D1-21. *Acceptance:* the K4 benchmark at ≤ 25 ms mean CPU per document.
15. **REQ-X3-15 (MUST)** The render worker blocks service workers and routes every request to the owning cell's gateway, with no network route from the browser namespace. *Acceptance:* the conformance page set (service worker, WebSocket, prefetch, beacon, popup) produces zero un-gatewayed egress.
16. **REQ-X3-16 (SHOULD)** No proprietary cloud API is called outside an adapter. *Acceptance:* a dependency lint on the core crates.
17. **REQ-X3-17 (MUST)** S0 builds and passes its tests on one host without cloud credentials or network access. PostgreSQL and etcd are the only external processes, plus an optional GPU model server. *Acceptance:* a clean-room CI job.
18. **REQ-X3-18** — removed (Q-43(b))
19. **REQ-X3-19 (SHOULD)** Upgrades of bought engines go through the same release gates as model and index changes. *Acceptance:* the gate log shows a K1 run for each engine upgrade.
20. **REQ-X3-20 (MUST)** Each switch condition in D3, D5, D6, D8, D9, D11 and D13 is a named K2 metric with an owner. This includes first-pass CI-green rate per ticket by language. *Acceptance:* the metric catalogue lint finds each.

## Register deltas

### Sources

All retrieved 2026-11-30 (UTC times as stamped in the findings). Status `read` unless noted.

- Multi-SWE-bench (abstract and full HTML) · paper · agent-buildability · E4 · 2025-04-03 · 08:31:25Z, 08:33:05Z · https://arxiv.org/abs/2504.02605, https://arxiv.org/html/2504.02605 · read
- SWE-bench Multilingual · benchmark write-up · agent-buildability · E4 · undated page · 08:33:24Z · https://www.swebench.com/multilingual.html · read
- Lance README · OSS docs · data platform · E4 · rolling · 08:31:25Z · https://raw.githubusercontent.com/lance-format/lance/main/README.md · read
- Lance row-id lineage spec · OSS docs · data platform · E4 · rolling · 08:31:25Z · https://lance.org/format/table/row_id_lineage/ · read
- Lance index format page · OSS docs · data platform · E4 · — · 08:31:25Z · https://lance.org/format/table/index/ · INACCESSIBLE (HTTP 404)
- Iceberg table spec · spec · data platform · E4 · rolling · 08:34:30Z · https://iceberg.apache.org/spec/ · read
- etcd API guarantees v3.6 · docs · coordination · E4 · rolling · 08:31:25Z · https://etcd.io/docs/v3.6/learning/api_guarantees/ · read
- etcd system limits v3.6 · docs · coordination · E4 · 2023-04-20 (last modified) · 08:31:25Z · https://etcd.io/docs/v3.6/dev-guide/limit/ · read
- FoundationDB known limitations · docs · storage · E4 · rolling · 08:34:30Z · https://apple.github.io/foundationdb/known-limitations.html · read
- TiKV RawKV CAS · docs · storage · E4 · rolling · 08:31:25Z · https://tikv.org/docs/latest/develop/rawkv/cas/ · read
- TiKV RawKV introduction · docs · storage · E4 · rolling · 08:34:30Z · https://tikv.org/docs/latest/develop/rawkv/introduction/ · read
- DynamoDB on-demand pricing · vendor pricing · storage · E4 · rolling · 08:36:12Z · https://aws.amazon.com/dynamodb/pricing/on-demand/ · read
- PostgreSQL SELECT (locking clause) · docs · relational · E4 · current · 08:31:25Z · https://www.postgresql.org/docs/current/sql-select.html · read
- KEDA PostgreSQL scaler · docs · infra · E4 · latest · 08:34:30Z · https://keda.sh/docs/latest/scalers/postgresql/ · read
- Rust object_store README · OSS docs · storage · E4 · rolling · 08:34:30Z · https://raw.githubusercontent.com/apache/arrow-rs-object-store/main/README.md · read
- DataFusion README · OSS docs · query engine · E4 · rolling · 08:34:30Z · https://raw.githubusercontent.com/apache/datafusion/main/README.md · read
- Tantivy README · OSS docs · lexical · E4 · rolling · 08:31:25Z · https://raw.githubusercontent.com/quickwit-oss/tantivy/main/README.md · read
- FAISS wiki, Binary indexes · OSS docs · vector · E4 · rolling · 08:31:25Z · https://github.com/facebookresearch/faiss/wiki/Binary-indexes · read
- TEI README · OSS docs · model serving · E4 · rolling · 08:31:25Z · https://raw.githubusercontent.com/huggingface/text-embeddings-inference/main/README.md · read
- vLLM pooling models (overview, classify, embed, scoring) · docs · model serving · E4 · latest · 08:31:25Z, 08:32:15Z · https://docs.vllm.ai/en/latest/models/pooling_models.html (and `/classify/`, `/embed/`, `/scoring/`) · read
- vLLM supported models · docs · model serving · E4 · latest · 08:32:03Z · https://docs.vllm.ai/en/latest/models/supported_models.html · read
- vLLM automatic prefix caching · docs · model serving · E4 · latest · 08:31:25Z · https://docs.vllm.ai/en/latest/features/automatic_prefix_caching.html · read
- vLLM structured outputs · docs · model serving · E4 · latest · 08:37:41Z · https://docs.vllm.ai/en/latest/features/structured_outputs.html · read
- Playwright network · docs · render · E4 · rolling · 08:31:25Z · https://playwright.dev/docs/network · read
- Playwright service workers · docs · render · E4 · rolling · 08:32:38Z · https://playwright.dev/docs/service-workers · read
- Go GC guide · docs · language · E4 · rolling · 08:31:25Z · https://go.dev/doc/gc-guide · read
- Licence texts: ScyllaDB, Redis, CockroachDB, Elasticsearch, LiteLLM, RocksDB README, PostgreSQL COPYRIGHT, Redpanda README, Terraform, MCP TypeScript SDK, Hypothesis, LocalStack, MinIO README, Kuzu README · OSS licence files · licensing · E4 · as committed · 08:30:27Z–08:37:16Z · `https://api.github.com/repos/<owner>/<repo>/contents/<file>` · read
- GitHub repository and release metadata (69 repositories, listed below) · API · maintenance and licensing · E4 · live · 08:30:17Z, 08:34:57Z, 08:37:03Z, 08:40:40Z · `https://api.github.com/repos/<owner>/<repo>` · read. The repositories:
  - lance-format/lance, apache/iceberg, apache/datafusion, apache/datafusion-ballista, quickwit-oss/tantivy, apache/lucene;
  - facebookresearch/faiss, microsoft/DiskANN, vespa-engine/vespa, qdrant/qdrant;
  - vllm-project/vllm, huggingface/text-embeddings-inference, triton-inference-server/server, sgl-project/sglang, ray-project/ray, apache/spark;
  - temporalio/temporal, dbos-inc/dbos-transact-py, etcd-io/etcd, apple/foundationdb, tikv/tikv, tikv/client-rust, tikv/pd;
  - meta/rocksdb, rust-rocksdb/rust-rocksdb, scylladb/scylladb, apache/cassandra, valkey-io/valkey, redis/redis, postgres/postgres;
  - apache/kafka, redpanda-data/redpanda, nats-io/nats-server, microsoft/playwright, mattsse/chromiumoxide;
  - servo/html5ever, cloudflare/lol-html, adbar/trafilatura, docling-project/docling, allenai/olmocr;
  - tokio-rs/tokio, grpc/grpc-rust, hyperium/hyper, rustls/rustls, hickory-dns/hickory-dns, NLnetLabs/unbound, RoaringBitmap/roaring-rs;
  - apache/arrow-rs, apache/arrow-rs-object-store, pola-rs/polars, BerriAI/litellm, envoyproxy/envoy, theagentrouter/agent-router;
  - open-telemetry/opentelemetry-rust, kubernetes/kubernetes, kedacore/keda, ad-freiburg/qlever, kuzudb/kuzu, neo4j/neo4j, minio/minio;
  - huggingface/candle, google/s2geometry, duckdb/duckdb, cockroachdb/cockroach, elastic/elasticsearch, opensearch-project/OpenSearch;
  - PyO3/pyo3, transact-rs/sqlx, tokio-rs/axum, pgvector/pgvector;
  - prometheus/prometheus, jaegertracing/jaeger, grafana/tempo, hashicorp/terraform, opentofu/opentofu;
  - modelcontextprotocol/typescript-sdk, modelcontextprotocol/python-sdk, tokio-rs/prost, awslabs/aws-sdk-rust, localstack/localstack, OpenAPITools/openapi-generator;
  - pydantic/pydantic, astral-sh/uv, proptest-rs/proptest, HypothesisWorks/hypothesis;
  - tree-sitter/tree-sitter, HumanSignal/label-studio, awslabs/deequ, fivetran/great_expectations;
  - etcd-io/jetcd, etcdv3/etcd-client, deadpool-rs/deadpool, lance-format/lance-ray, elastic/elasticsearch-rs.
- `microsoft/onnxruntime` metadata · API · — · E4 · — · 08:30:17Z · `api.github.com/repos/microsoft/onnxruntime` · INACCESSIBLE (HTTP 404; not used)
- crates.io crate metadata (tikv-client, etcd-client, rocksdb, lance, tantivy, object_store, datafusion, tonic, foundationdb) · registry API · ecosystem · E4 · live · 08:35:09Z · `https://crates.io/api/v1/crates/<name>` · read
- Program notes read as inputs: listed in the header (E1–E5 as labelled there).

### Claims

- **CL-X3-1:** ScyllaDB, Redis 8+, CockroachDB, Elasticsearch, Redpanda CE and Terraform are under source-available or non-OSI licences as of 2026-11-30. E4 · licensing · VERIFIED · F1.
- **CL-X3-2:** MinIO, Kuzu and LocalStack repositories are archived. E4 · maintenance · VERIFIED · F2.
- **CL-X3-3:** Lance stable row ids are opt-in, and secondary indices still use row addresses. E4 · data platform · VERIFIED · F3 (re-confirms `24_E1` F1).
- **CL-X3-4:** Iceberg v4 is "under active development and has not been formally adopted" (2026-11-30). E4 · VERIFIED · F3.
- **CL-X3-5:** Multi-SWE-bench, Claude-3.7-Sonnet with MopenHands: Rust 15.90%, Go 7.48%, TS 2.23%, Python 52.20%. SWE-bench Multilingual: Rust highest, C/C++ lowest. E4 · agent-buildability · VERIFIED · F4.
- **CL-X3-6:** vLLM serves Qwen3-Embedding-0.6B, ms-marco-MiniLM-L-6-v2 and Qwen3-Reranker-0.6B. TEI's re-rankers exclude Qwen3-Reranker. E4 · model serving · VERIFIED · F6.
- **CL-X3-7:** etcd suggests ≤ 8 GiB storage. FoundationDB is tested to 100 TB. E4 · VERIFIED · F7.
- **CL-X3-8:** TiKV compare-and-swap linearizability with puts requires atomic mode, which makes writes more expensive. E4 · VERIFIED · F8.
- **CL-X3-9:** DynamoDB on-demand costs $0.625 per million writes, $0.125 per million reads and $0.25 per GB-month (US East). E4 · VERIFIED · F8.
- **Routed claims, dispositions:**
  - **CL-177** (Lance Apache-2.0) → VERIFIED by fresh fetch (F2, F3).
  - **CL-168** (LanceDB is a retrieval database on Lance) → stays LEAD; not load-bearing for X3.
  - **CL-129, CL-184, CL-199** (absence of named crawler stack, versions, Canon language) → remain UNKNOWN as of 2026-11-30; comparison only.
  - **CL-155, CL-162, CL-210, CL-228** → as superseded in the register; used as comparison via `01_A7` and `04_A4` (F5).
  - **CL-241** ("commodity engines as prototypes") → **CONTRADICTED as a build recommendation** by D15. Commodity engines are oracles and runners-up, not prototypes.

### Glossary

- **Adapter trait:** the only code path to a bought component; it has a fake and a conformance suite.
- **Conformance suite:** backend-agnostic tests derived from the owning contract, run on every backend.
- **Fake (backend):** an in-memory or embedded implementation of an adapter trait, used in unit tests and v0.
- **Oracle mode:** an engine's exhaustive or exact execution path, used as ground truth for its optimised paths.
- **Stack register:** CT-X3-1.
- **Licence gate / maintenance gate:** D2's CI checks.
- **Technology entry stage:** the X4 ladder stage where a product first runs.

### Contracts

- **CT-X3-1 Stack register** (new): X3 → X4, K2, K3, O-rows; semantics as §4.
- **CT-358:** realised on etcd (technology binding; no semantic change).
- **CT-016:** backends bound to vLLM. Certificate fields gain the engine version, attention backend and GPU class (delta to `26_E3` D3; REQ-X3-12).
- **CT-017 / ADR-007 D5:** backend bound to TiKV at S4, with RocksDB before (no semantic change).
- **CT-047:** bound to PostgreSQL (no semantic change).

### Invariants

- **INV-X3-a** (proposed): bought components only through adapters with passing conformance suites.
- **INV-X3-b** (proposed): the stack register is complete and gated.
- **INV-X3-c** (proposed): optimised engine paths ship only with oracle equality.
- **Confirmed by technology binding** (§11): INV-1, INV-3, INV-4, INV-10, INV-11, INV-12, INV-26.

### Conflicts

- **CF-002** → product chosen: TiKV (S4), RocksDB (S0–S3); DynamoDB runner-up; ScyllaDB excluded by licence (D8). Status: resolved by X3 (Proposed until G2).
- **CF-032** → technology half closed: one Rust planner, Rust workers, PostgreSQL queues, DataFusion; no Spark, Flink or Ray at C0 (D6).
- **CF-070** → constraint honoured: native Rust extractor (D13, REQ-X3-14).
- No new conflicts.

### Open questions

- **OQ-131** → closed by D5 (Lance).
- **OQ-168** → closed by D10 (QLever optional analyst projection at C2; never truth).
- **OQ-182** → not a technology question. F6's bake-off decides under ADR-020; vLLM serves every class (D10, D11).
- **OQ-194** → closed by D10 (DataFusion per bucket; G3 crate for the ANN route; custom MCL batch).
- **OQ-217** → closed by D10 (custom partition servers; no worst-case-optimal joins).
- **OQ-233** → closed by D14 (hand-written guard registry; Label Studio; GX runner-up).
- **OQ-388** → closed by Q-43(b) (D16 withdrawn).
- **New q-candidates:** language preference; TiKV vs DynamoDB; AWS reference cloud; licence policy (Open questions 1–4; open question 5 is closed by Q-43(b)).
- **New open questions:** owner-local crawl state (Open questions 6); PDF P0 binding licence (Open questions 7).

### Risks

- **RK-X3-1:** Rust agent-build throughput below plan. Mitigation: DD3; D3 switch.
- **RK-X3-2:** `tikv-client` maturity (0.4.0). Mitigation: D8 adapter, sidecar fallback, DynamoDB runner-up.
- **RK-X3-3:** Lance and vLLM API churn (v15 majors; removed fields). Mitigation: pins, adapters, certificates.
- **RK-X3-4:** upstream relicensing or abandonment. Mitigation: D2, DR-1, DR-2.
- **RK-179** (provider capacity) → the mitigation is now configuration in the D12 gateway adapter. Status unchanged (capacity remains a contract matter).
- **RK-116** → not a technology risk; stays with F2 and F6.

### Design inputs

- **DI-065** (crawl technology alternatives) → dispositioned by D8 and D13.
- **DI-095** (format comparison by bytes and metadata operations) → applied in D5 via `24_E1` D6's table.
- **DI-110** ("the graph is a data model") → confirmed by D10.
- **DI-137** (multi-engine lakehouse) → rejected by D6.
- **DI-138** (Exa-oriented reference stack: S3 + Lance, K8s workers, a commit service, custom serving, PostgreSQL for job and release pointers) → largely adopted. SQS-style delivery becomes PostgreSQL queues (D6), and release pointers move to etcd (D7).
- **DI-139** ("technologies don't promise") → realised as conformance suites (D1).
- **DI-377** (agent frameworks, constrained decoding) → D12 (no framework in the product path; engine and provider structured outputs).
- **DI-393** (durable-execution engines, gateway data planes) → D12.
- **DI-213, DI-280, DI-281** → implementation language Rust for rule cores (D13); the LLM extraction protocol runs through CT-016 on vLLM (D11).
