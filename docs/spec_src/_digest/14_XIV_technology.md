# Digest: Part XIV — Technology selection and build-vs-buy

Digest of [Part XIV](../../exa-clone-spec.md#part-xiv--technology-selection-and-build-vs-buy) (ledger row O8, Q-43(d)). It adds no facts, and where it differs from the spec, the spec governs. Numbers are worksheet v4 · price book v2 (GCP list, us-central1), design point unless marked, and they resolve in [§H.3](../../exa-clone-spec.md#h3-derived-quantities-by-line-id).

## What this Part owns

Part XIV is the only Part that names products and languages. Parts I–XIII name roles, and this Part maps each role to a product ([Part XIV](../../exa-clone-spec.md#part-xiv--technology-selection-and-build-vs-buy)). It owns the selection method and the licence and maintenance gates ([§XIV.1](../../exa-clone-spec.md#xiv1-selection-method-licence-and-maintenance-gates)), the language portfolio ([§XIV.2](../../exa-clone-spec.md#xiv2-language-portfolio)), and the build-or-buy matrix of 31 components with addendum rows A1–A5 ([§XIV.3](../../exa-clone-spec.md#xiv3-build-the-engines-buy-the-commodities-the-component-matrix)). It also owns the product choices for tables and derivation, coordination and the crawl-state store, the engines, the model plane and the agentic runtime ([§XIV.4](../../exa-clone-spec.md#xiv4-table-substrate-and-derivation-execution)–[§XIV.9](../../exa-clone-spec.md#xiv9-acquisition-processing-platform-and-cross-cutting-technologies)). It ends with the prototype path that says which technology enters at which stage ([§XIV.10](../../exa-clone-spec.md#xiv10-the-prototype-path-for-the-reference-build)) and the stack register ([§XIV.11](../../exa-clone-spec.md#xiv11-the-stack-register)). The rule throughout is: build the engines, buy the commodities, and reach every bought stateful component only through an adapter trait. Each adapter has a conformance suite, a fake and a K2 switch metric. The reference cloud is GCP (Q-43(a); ADR-075).

## Contracts

The owner is ledger row X3. Rows are defined in the contracts map ([§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398)).

| CT | Interface | Defined in |
|---|---|---|
| CT-380 | Stack register (manifest): one `StackRow` per runtime dependency, checked in CI on every lockfile change | [§XIV.11](../../exa-clone-spec.md#xiv11-the-stack-register) |
| CT-391 | `CrawlStateStore` adapter: ADR-007 D5's five operations, with TiKV and Bigtable backends | [§XIV.5](../../exa-clone-spec.md#xiv5-coordination-ledgers-and-the-crawl-state-store) |

## Invariants

The one-line texts are from the register ([§III.14.3](../../exa-clone-spec.md#iii143-the-register-inv-1--inv-210)). How the chosen products uphold the frame invariants (INV-1, 3, 4, 10, 11, 12, 26) is tabled in [§XIV.11](../../exa-clone-spec.md#xiv11-the-stack-register).

- **INV-194** Adapters only: every bought component is reached through its adapter trait, whose conformance suite passes on every backend.
- **INV-195** The stack register is complete and gated: every dependency has a row that passes the licence and maintenance gates, or names an ADR.
- **INV-196** Oracle equality: an optimised engine path ships only with equality to its oracle mode.

## Key decisions

| Decision | Alternative rejected | ADR · anchor |
|---|---|---|
| Three languages and two process boundaries. Rust for every service and engine, Python for inference processes and the evaluation harnesses, TypeScript for render and the SDK/MCP | other languages in the shipped stack without an ADR | [§XIV.2](../../exa-clone-spec.md#xiv2-language-portfolio) |
| Build when the contract is the mechanism, when the component is a top-four cost lever, or when a product would need its semantics re-implemented around it. Buy commodities behind adapters | whole-engine adoption (Vespa, OpenSearch, Qdrant, a graph DB); one distributed-SQL platform | [§XIV.3](../../exa-clone-spec.md#xiv3-build-the-engines-buy-the-commodities-the-component-matrix) |
| The licence gate admits permissive licences, and weak copyleft only as unmodified tooling. Strong copyleft runs only out of process. Source-available licences are excluded | adopting ScyllaDB, Redis 8+, CockroachDB, Elasticsearch, Redpanda or Terraform under their current licences | ADR-020 · [§XIV.1](../../exa-clone-spec.md#xiv1-selection-method-licence-and-maintenance-gates) |
| Lance on GCS for every versioned table, at a pinned storage version, with fenced commits over etcd | Iceberg v3 with vertical partitioning (runner-up); Delta; a wide-column KV | ADR-011 · [§XIV.4](../../exa-clone-spec.md#xiv4-table-substrate-and-derivation-execution) |
| One Rust control layer with PostgreSQL `SKIP LOCKED` queues and DataFusion in-process. Spark, Flink and Ray are not in the C0 stack | a streaming engine plus a batch engine; Pub/Sub (runner-up, proprietary) | ADR-011 · [§XIV.4](../../exa-clone-spec.md#xiv4-table-substrate-and-derivation-execution) |
| One consensus technology (etcd) for pointers, a separate etcd cluster for the removal quorum, and PostgreSQL per role for ledgers, self-run on GKE (Q-44(d)) | FoundationDB; ZooKeeper; distributed SQL; Cloud SQL or AlloyDB (the managed alternative, same wire protocol) | ADR-048, ADR-074 · [§XIV.5](../../exa-clone-spec.md#xiv5-coordination-ledgers-and-the-crawl-state-store), [§XIV.3](../../exa-clone-spec.md#xiv3-build-the-engines-buy-the-commodities-the-component-matrix) row 8 |
| Self-run TiKV ×3 for crawl state from S8, with embedded RocksDB before S8; confirmed at the review gate (Q-44(d), closing OQ-434) | Bigtable (runner-up: 1.2× list, 1.9× committed, a proprietary API on the core path); FoundationDB; Cassandra | ADR-007, ADR-075 · [§XIV.5](../../exa-clone-spec.md#xiv5-coordination-ledgers-and-the-crawl-state-store) |
| Custom lexical, vector and filter engines, each with an exact oracle mode. v0 runs the oracle in production | Tantivy or FAISS as dependencies (kept as test oracles) | [§XIV.6](../../exa-clone-spec.md#xiv6-index-and-knowledge-engine-engines) |
| vLLM for every model role, behind the Rust CT-016 envelope | TEI plus vLLM (runner-up for embeddings); Triton; in-process Candle | [§XIV.7](../../exa-clone-spec.md#xiv7-the-model-plane) |
| A hand-rolled job runtime and LLM gateway, with no agent framework in the product path | a Temporal-class engine (history caps); LiteLLM or an Envoy-based gateway (no two ledgers) | [§XIV.8](../../exa-clone-spec.md#xiv8-agentic-runtime-and-llm-gateway) |

## Numbers

| Quantity | Value | Line |
|---|---|---|
| Serving-index RAM, all replicas and regions (the GC-free, byte-exact language choice is priced on this line) | 232.0 TB | `H:index_ram_all` |
| CPU per page, processing budget (a native extraction core) | 25.0 ms | `H:parse_cpu_ms` |
| Crawl-state KV, one copy · stored | 160.2 TB · 439.7 TB | `H:kv_state_bytes`, `H:kv_stored_bytes` |
| KV nodes · if near-dup state also takes ×3 | 16.0 · 18.0 | `H:kv_nodes`, `H:kv_nodes_uniform_x3` |
| KV fleet, self-run | $115.2k list · $59.0k committed per month | `H:cost_kv_fleet`, `H:cost_kv_fleet_committed` |
| KV on Bigtable (scenario) | $140.9k list · $110.2k committed per month | `H:scenario_kv_bigtable_list`, `H:scenario_kv_bigtable_committed` |
| Crawl cells that own vbuckets whole (one node and one egress gateway each): provisioned · active · vbuckets per active cell | 42.0 · 39.0 · 105.0 | `H:crawl_cells_provisioned`, `H:crawl_cells_active`, `H:vbuckets_per_cell` |
| GPU pools: write (C0) · read (all regions) · self-hosted Websets lane | 448.0 · 335.0 · 45.0 GPUs | `H:write_gpus_provisioned`, `H:read_gpus_provisioned`, `H:llm_lane_gpus` |
| v0 index size, so the oracle mode is S0's production mode | 5.00×10⁶ docs · 2.31 GB per replica (v0) | `H:served_docs`, `H:index_ram_per_replica` |

## Build

- **Stages** ([§XIV.10](../../exa-clone-spec.md#xiv10-the-prototype-path-for-the-reference-build)): S0 is one binary on one host, with single-node PostgreSQL and etcd in containers, `object_store` on the local filesystem, local Lance, embedded RocksDB, vLLM on one GPU or the fake, and the custom engines in oracle mode. S1 adds the KE engine and DataFusion ER, S2 the LLM gateway and S3 the job runtime. S5 adds the removal-quorum etcd. S8 brings in Kubernetes, KEDA, GCS, TiKV, multi-node etcd and PostgreSQL, and the optimised engine paths gated on oracle equality and budget. S9 is two regions with DWS calendar-mode reservations. Each matrix row names its entry stage ([§XIV.3](../../exa-clone-spec.md#xiv3-build-the-engines-buy-the-commodities-the-component-matrix)).
- **Hardening hooks:** every adapter keeps its contract and its fake from S0, and its conformance suite runs against every backend. REQ-X6-09 adds Bigtable to the `CrawlStateStore` suite before S8, and MG-PROD records the measured conditional-write factor ([§XIV.5](../../exa-clone-spec.md#xiv5-coordination-ledgers-and-the-crawl-state-store), [§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites)). Switch conditions are named K2 metrics ([§XIV.1](../../exa-clone-spec.md#xiv1-selection-method-licence-and-maintenance-gates)).
- **Round 2.** The official OpenAI Python and TypeScript SDKs enter as test-only conformance clients for the SC-034 façades at S7, never shipped and subject to the licence gate ([§XIV.3](../../exa-clone-spec.md#xiv3-build-the-engines-buy-the-commodities-the-component-matrix) row 26; see REQ-X9-28, REQ-X9-29).

## Where to read next

- [§XIV.3](../../exa-clone-spec.md#xiv3-build-the-engines-buy-the-commodities-the-component-matrix): the component matrix and the build/buy rule.
- [§XIV.5](../../exa-clone-spec.md#xiv5-coordination-ledgers-and-the-crawl-state-store): coordination, ledgers and the crawl-state store, with the Bigtable comparison.
- [§XIV.6](../../exa-clone-spec.md#xiv6-index-and-knowledge-engine-engines): why the engines are custom, and oracle modes.
- [§XIV.10](../../exa-clone-spec.md#xiv10-the-prototype-path-for-the-reference-build): the prototype path by stage.
- [§XIV.11](../../exa-clone-spec.md#xiv11-the-stack-register): the stack register and the invariant mapping.
