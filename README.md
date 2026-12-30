# exa-clone

**A build-ready design specification for a web-scale search engine for AI agents, from the crawl frontier to a
cited answer. Its public API follows Exa's documented contract. This is a spec only: no code has been written and
nothing has been measured yet.**

> **Not affiliated with Exa.** This is an independent design exercise. It is not affiliated with, endorsed by or
> derived from any non-public information of Exa Labs, Inc. "Exa" names only the public API this design is
> compatible with. Statements about how Exa works are inferences from public sources (documentation, blog posts,
> talks and job postings), each labelled and dated, and they may be wrong or out of date. The system's overall
> shape and scale follow those public disclosures; every component's internals are a first-principles design, not
> a description of Exa's. This edition publishes no results from Exa's API.

- **Scale:** 10¹¹ served pages and 2×10¹² tracked URLs, the corpus size Exa has described publicly. The load is an
  assumption: 4,000 requests/s on average and 10,000 at peak, about 5× Exa's publicly stated ~2B requests a month.
- **Bottom line:** about $14.8M a month at GCP list prices ($9.2M with committed-use discounts), or about $1.41 per
  1,000 requests all-in, excluding people. That buys 828 GPUs and 232 TB of serving-index RAM.
- **Size:** about 414,000 words in 16 Parts and 8 appendices. It has 1,638 live requirements, each with an acceptance
  check and a build stage, 81 architecture decision records (one withdrawn), and a capacity model that regenerates
  every capacity and cost figure from one CSV.
- **How it was made:** it began as the author's own systems-design study. An agent pipeline wrote it between
  2026-11-29 and 2026-12-01, and the author, as operator, set the scope and made the load-bearing decisions at five
  review gates; the rulings are recorded in the ledger. The study companion produced alongside it (a playbook, study
  packs and practice material) stays private, and the ids it used are withdrawn in this edition. Three
  rounds of adversarial agent review checked it for consistency, coverage and buildability. Read it as a rigorous
  first draft that needs review from people who have built crawlers, indexes and agent runtimes.

## The design at a glance

<a href="docs/overview/system-dark.svg?raw=true"><img alt="The exa-clone contract and system map. Contract: the product surfaces, the design point, the invariants, the read set and clocks, the proposed service levels, and the regions. The exa-clone system, after spec Part III. Query path, top down: clients (agents, apps, Python and TypeScript SDKs, the MCP adapter) call the gateway, which assigns a request id, geo-blocks and routes, sheds overload, checks the API key, checks team standing and content policy, applies GCRA rate limits and a spend lease, dispatches and meters. Serving runs sixteen steps: admit, normalise, an exact result cache, bind one read set (index release, Knowledge Engine version, models), classify and route, plan, fan out to about 39 shards, merge keyword, vector, entity, geo and live candidates, apply removals and filters before any top-k, collapse and fuse, light and heavy rerank, hydrate the text that was ranked, add highlights, apply the usage gate and respond with the release id. The agentic products (Answer, Agent runs, Websets and Monitors, Code context) own no index; jobs run on a durable runtime with an LLM gateway and call search as a tool. Reads go to five stores: the web index (100 billion documents, 232 TB of RAM), the content store, tenant corpora, the Knowledge Engine and live stores. Indexing path, bottom up: the web, sitemaps and RSS feed acquisition (frontier, scheduling, politeness, fetch, render, and live fetch for missing or stale copies); every crawl fetch and render becomes an immutable observation; vendor data and live feeds go straight to the Knowledge Engine; the table substrate parses, extracts, classifies, selects (dedup, eligibility, value, tier target) and embeds; the web-index build makes keyword, embedding, vector and filter views and publishes a release every 60 seconds; Knowledge Engine construction extracts claims, resolves entities, reconciles sources, commits, gates and promotes. A shared plane of 828 GPUs on vLLM serves both paths, and cross-cutting planes for removal, evaluation, observability, regions and cost span every layer." src="docs/overview/system-dark.svg"></a>

The image opens with the contract (the API surfaces, the design point, the invariants, the read set, the proposed
service levels and the regions), then maps the system; select it to open it full size. Read the mint zones top down
for a query and the dark-green zones bottom up for a page. Numbers mark the order of steps inside a zone. A request
passes the gateway, binds one read set (an index release, a Knowledge Engine cut and a model set) and reads only what
that set pins; the agentic products own no index and call search as a tool. A fetched page becomes an immutable
observation, flows through versioned tables into the web index and the Knowledge Engine, and goes live only when a
release is published; vendor data and live feeds skip the crawler and go straight to the Knowledge Engine. One GPU
plane serves both paths, and removal spans every layer: it applies before any ranking cut and again at hydration.
Pills mark what arrives after the core (C1 to C3), and each zone names the Part of the spec that specifies it. The
layers are the spec's HLD v2 ([§III.1](docs/spec_src/03_III_architecture.md#iii1-system-shape-hld-v2)).

**The full design** continues in [seven more sections](docs/overview/design.md): the distributed crawl, the table
platform, the Knowledge Engine, indexing, serving and the agentic products, the technology matrix, and the failure
drills, build ladder and principles. Each section has the same style and lays out its mechanisms as cards and flows
(owner fencing, robots, publish P1 to P7, entity resolution, cited answers), with every label also given as text.
The whole design is also [one image](docs/overview/design-dark.svg?raw=true). The original hand-drawn board is kept
beside it ([light](docs/overview/board-light.svg?raw=true), [dark](docs/overview/board-dark.svg?raw=true),
[source](docs/overview/systems-design.excalidraw)) but is no longer maintained. Everything is rendered from
`docs/overview/design_content.py` by `docs/overview/build_svgs.py`; where it differs from the spec, the spec wins.

## Ten design decisions worth arguing with

1. **There is no global transaction.** Correctness comes from immutable observations, versioned derivations,
   fenced publication per stack, one read set bound per request, read-time removal and exactly-once effects over
   at-least-once delivery. ([Part III](docs/spec_src/03_III_architecture.md#iii1-system-shape-hld-v2))
2. **A partition, not a graph, for 10¹¹ vectors.** Graph links (+256 B per vector) cost more than the 128-byte codes
   they would index. The tail tier is bound by memory bandwidth, so stage A scans only 256-bit prefixes to pick
   2,000 survivors for full-code rescoring.
   ([§VIII.3.7.1](docs/spec_src/08_VIII_indexing.md#viii371-a-partition-not-a-graph-staged-scoring-and-the-bandwidth-line))
3. **Filtered vector search without estimates.** Each shard reads the exact filter count per segment and picks a
   strategy from it. Every candidate is re-checked, so no strategy can return a hard-filter violation.
   ([§VIII.3.7.2](docs/spec_src/08_VIII_indexing.md#viii372-filtered-ann-without-estimates))
4. **Global BM25 statistics travel with the query, not the index.** Postings store statistics-independent bytes,
   so retuning rebuilds nothing, and integer scoring keeps replicas bit-identical, which is what makes hedged
   requests safe.
   ([§VIII.1.7.2](docs/spec_src/08_VIII_indexing.md#viii172-statistics-independent-bytes-and-global-statistics-as-query-weights))
5. **Tail latency, quantified.** A query fans out to about 39 shards, so only 67.8% of executions hear from every
   shard within its p99. Hedging at p95, and only to a replica that holds the same release, lifts that to about 96%
   for about 5% more RPCs. ([§IX.2.7](docs/spec_src/09_IX_retrieval-serving.md#ix27-deep-dives))
6. **A model name is not an embedding space.** The space id is a digest of everything that shapes the function.
   A runtime must pass a numerical-equivalence certificate, and publication refuses to mix spaces.
   ([§VIII.2.7.1](docs/spec_src/08_VIII_indexing.md#viii271-space-identity-and-numerical-equivalence))
7. **Re-index on meaning, not on bytes.** The lexical gate re-inserts a page only when it gains a new rare term or
   another material change. Following every cosmetic change would add about 10.1 TB of segments a day.
   ([§VIII.1.7.4](docs/spec_src/08_VIII_indexing.md#viii174-the-lexical-gate-and-the-filter-lead-rule))
8. **Agentic load, not corpus size, drives cost.** In the sensitivity sweep, 10× more concurrent Websets adds 58% to
   cost, while doubling the corpus adds 42%. Sending deep queries to the larger LLM class adds 71%.
   ([Appendix H §H.4](docs/spec_src/97_appendix-H_capacity-worksheet.md#h4-sensitivity))
9. **The knowledge graph is a projection, not the store.** Versioned columnar tables are the system of record.
   Entity merges are one-hop redirects that can be undone. A disputed single-valued fact is omitted rather than
   asserted. ([§VII.1.8](docs/spec_src/07_VII_knowledge-engine.md#vii18-trade-offs--alternatives),
   [§VII.4.7](docs/spec_src/07_VII_knowledge-engine.md#vii47-deep-dives))
10. **Removal is enforced at read time and fails closed.** The deny set applies before the top-k cut and again at
    hydration. Removal state is the only state held in a cross-region quorum, and a replica whose removal feed goes
    stale stops serving. ([§III.10](docs/spec_src/03_III_architecture.md#iii10-removal-and-suppression))

## Limitations, up front

- **Off-the-shelf models only.** Model training and fine-tuning are out of scope. Exa says it trains its own
  embedding and reranking models, so this design accepts, and tracks, a quality gap against them. "Exa-class" here
  means scale and API surface, not result quality.
- **Never built, never measured.** Many inputs are stated assumptions: the request mix, the peak factor (2.5),
  bytes per posting, the share of queries that touch the tail tier and others. About 200 questions remain open in
  [`docs/research/registers/open-questions.md`](docs/research/registers/open-questions.md), most of them to be
  settled by measurement at a build stage.
- **Costs exclude people.** They are GCP list or committed prices retrieved on 2026-11-30, for one home region
  (us-central1) plus one US read region (us-east4).
- **The reference product moves.** Facts about Exa are as of late 2026 and are dated where they are used.

## What's in the spec

| Part | Covers |
|---|---|
| [0 · Front matter](docs/spec_src/00_front-matter.md) | How to read the spec, the requirement-id convention, the decision summary |
| [I · Charter](docs/spec_src/01_I_charter.md) | Product surfaces and API contracts: Search, Contents, Find Similar, Answer, agent runs, Websets, Monitors, Snapshot, MCP; the fidelity matrix against the reference API |
| [II · Requirements and capacity](docs/spec_src/02_II_requirements-capacity.md) | Design point, populations, workload mix, latency, freshness and availability targets, cost envelope |
| [III · Architecture](docs/spec_src/03_III_architecture.md) | Planes and paths, identities and clocks, freshness lanes, read sets, publication, removal, regions, the invariant register, the contracts map |
| [IV · Acquisition](docs/spec_src/04_IV_acquisition.md) | Discovery and frontier, scheduling and refresh, politeness and crawler identity, fetch fleet, rendering, on-demand fetch |
| [V · Processing](docs/spec_src/05_V_processing.md) | Content extraction, metadata and classification, quality, near-duplicates and corpus selection |
| [VI · Data platform](docs/spec_src/06_VI_data-platform.md) | Corpus storage, derived-column dataflow, batch GPU and model serving, change propagation, backfills, migrations and removal |
| [VII · Knowledge Engine](docs/spec_src/07_VII_knowledge-engine.md) | Knowledge representation, claim extraction, entity resolution, truth discovery, the KE query engine, quality evaluation |
| [VIII · Indexing](docs/spec_src/08_VIII_indexing.md) | Lexical, vector and filter indexes; build, sharding, value tiers and publication |
| [IX · Retrieval and serving](docs/spec_src/09_IX_retrieval-serving.md) | Query understanding and routing, the request runtime, hybrid fusion, ranking and reranking, passages and highlights |
| [X · Agentic products](docs/spec_src/10_X_agentic-products.md) | Answer, the deep-research agent, Websets and Monitors, the durable job runtime and LLM gateway, code context |
| [XI · Platform shell](docs/spec_src/11_XI_platform-shell.md) | Gateway, auth, quotas and metering, developer surfaces, tenancy, tenant-private corpora |
| [XII · Cross-cutting](docs/spec_src/12_XII_cross-cutting.md) | Evaluation science, observability and reliability, security and legal compliance, the cost model |
| [XIII · Walkthroughs and drills](docs/spec_src/13_XIII_walkthroughs-drills.md) | Six end-to-end walkthroughs, for example one URL from discovery to a cited result, and the failure-drill catalogue |
| [XIV · Technology](docs/spec_src/14_XIV_technology.md) | Language portfolio, build-vs-buy per component, the stack register |
| [XV · Build ladder](docs/spec_src/15_XV_build-ladder.md) | Stages S0–S9, repository layout, testing strategy, milestone gates |
| Appendices [A](docs/spec_src/90_appendix-A_req-index.md) · [B](docs/spec_src/91_appendix-B_decisions.md) · [C](docs/spec_src/92_appendix-C_research-index.md) · [D](docs/spec_src/93_appendix-D_glossary.md) · [E](docs/spec_src/94_appendix-E_review-dispositions.md) · [F](docs/spec_src/95_appendix-F_exa-crosswalk.md) · [G](docs/spec_src/96_appendix-G_outline-trace.md) · [H](docs/spec_src/97_appendix-H_capacity-worksheet.md) | Requirement index, decision register, research index, glossary, review dispositions, reference-product crosswalk, outline trace, capacity worksheet |

**Where to start.**
- **For an overview,** read the [digest](docs/exa-clone-spec-digest.md) (about 250 KB). For each Part it gives the contracts, invariants, decisions and numbers, each linked to its section.
- **For the architecture,** read Part III.
- **For the numbers,** read Part II and Appendix H.
- **For the hardest subsystems,** read Parts VII, VIII and IX.
- **For how it breaks,** read Part XIII.

The assembled single-file spec, [`docs/exa-clone-spec.md`](docs/exa-clone-spec.md), is about 2.9 MB, too large for
GitHub to render. Read it locally, or read it Part by Part from the links above.

## The numbers

All figures come from the capacity worksheet ([Appendix H](docs/spec_src/97_appendix-H_capacity-worksheet.md);
[`docs/design/capacity/`](docs/design/capacity/)). They are priced at GCP prices retrieved on 2026-11-30 and exclude
people. They are this design's estimates, not the reference product's actual figures.

| Quantity | First build stage (v0) | Design point |
|---|---|---|
| Served documents | 5×10⁶ | 1.0×10¹¹ |
| Tracked URLs | 10⁷ | 2×10¹² |
| External requests, mean · peak | 5 · 15 per second | 4,000 · 10,000 per second |
| Peak retrieval executions | 16.5/s | about 11,150/s |
| Fetches per day | | 7.6×10⁹ successful, 9.9×10⁹ attempts (about 115,000/s) |
| Serving-index RAM, all replicas | a few GB | 232 TB (plus 956 TB NVMe) |
| Crawl history | | 60.8 PB |
| GPUs provisioned | one small GPU | 448 write-path, 335 read-path, 45 for self-hosted LLM lanes |
| LLM tokens | | about 7.6×10¹¹ a day |
| Cost per month, list (infrastructure + LLM) | about $8.5k | $11.6M + $3.23M = $14.8M ($9.2M committed) |
| All-in cost per 1,000 requests, list | | about $1.41 |

The first build stage fits on one machine. At the design point, serving search is cheap per request: GPUs are about
55% of infrastructure cost, and routing queries to the right model class is the largest cost lever.

### Check the numbers yourself

Every capacity and cost figure is a named line (`H:<id>`) that one dependency-free Python file computes from
[`docs/design/capacity/assumptions.csv`](docs/design/capacity/assumptions.csv). Each row of that CSV records its value,
unit, evidence class and source.

```bash
python3 docs/design/capacity/capacity.py --check   # re-derives every line; fails if the output is stale
```

This shows the arithmetic is reproducible and every figure traces to a stated input. It does not show the inputs
are right. The inputs that move cost most are listed in
[Appendix H §H.4](docs/spec_src/97_appendix-H_capacity-worksheet.md#h4-sensitivity).

## How the spec is organized

- **Fidelity rule.** The reference product's public API contracts are the target. In the `compat` profile the
  design matches the reference, except where an ADR records a safety or correctness reason; §I.7 lists every such
  divergence with its reason. An `extended` profile adds what the reference lacks. Internals are first-principles
  designs. The reference's apparent mechanisms appear only in dated, non-normative "Reference product" notes and in
  Appendix F.
- **Ids you will see.**
  - REQ: requirement, with a level (MUST, SHOULD or MAY), a build stage and an acceptance check.
  - CT: interface contract.
  - INV: invariant.
  - ADR: design decision.
  - Q and HD: the operator's rulings.
  - `H:<name>`: a capacity-worksheet line.
  - S0–S9: build stages.
  - CL and S: rows of the claim and source registers.

  Appendices A to H and the registers under [`docs/research/registers/`](docs/research/registers/) resolve them all.
- **Evidence.** Mechanisms are labelled DOCUMENTED (a public contract), DISCLOSED (said publicly by the reference
  company, dated), INFERRED or PROPOSED (this design). The comparison notes add UNKNOWN. The research and design
  notes under [`docs/research/`](docs/research/) and [`docs/design/`](docs/design/) carry the evidence. Nothing is
  cited that was not read. Claims that came from a prior private research corpus are marked LEAD: unverified leads,
  not facts, until a public source confirms them.
- **Review.** Three adversarial review rounds checked consistency, coverage, the separation of normative and
  comparison text, and whether the spec can be decomposed. Every finding and its disposition is in Appendix E.
- **Process records.** The [research ledger](docs/research-ledger.md) holds the rows, the operator's rulings (§Q) and
  the change log. The [meta-plan](docs/1_meta_plan.md) is the program plan, and [`docs/CHANGELOG.md`](docs/CHANGELOG.md)
  is the revision history. The pipeline was [agent-skills](https://github.com/SteveVitali/agent-skills)
  `synthesize-spec`.

## Status and next step

Version 1.0, frozen 2026-12-01. There is no code yet. The next step is to decompose the spec into implementation
tickets with `decompose-spec`, as [`docs/decomposition-prompt.md`](docs/decomposition-prompt.md) describes. Stage S0 is
a single-node vertical slice over a bounded corpus, and later stages scale it out.

## Repository layout

```
docs/
  exa-clone-spec.md            the assembled spec (generated; do not edit)
  exa-clone-spec-digest.md     the digest (generated)
  spec_src/                    the spec sources: one file per Part and appendix, plus tools/ and BUILD.sh
  adr/                         architecture decision records ADR-001 … ADR-081
  design/                      design notes, review records and the capacity worksheet (capacity/)
  research/                    research notes and the registers (registers/)
  synthesis/                   stream syntheses and the system synthesis
  research-ledger.md           the program ledger: rows, operator rulings (§Q), change log
  1_meta_plan.md · brief.md    the program plan and its founding brief
  OUTLINE_TRACE.md             the trace from the brief's outline to the spec
  CHANGELOG.md                 revision history
  decomposition-prompt.md      the hand-off to the build pipeline
  overview/                    the README diagrams, the design board (.excalidraw) and build_svgs.py
  README.md                    a map of docs/
```

## Rebuild and check

The spec is assembled from `docs/spec_src/`. Python 3.10+ and Bash are the only requirements.

```bash
bash docs/spec_src/BUILD.sh                      # assemble the spec and the digest
bash docs/spec_src/BUILD.sh --check              # verify the generated files are current
python3 docs/spec_src/tools/check_spec.py        # requirement coverage, anchors, separation lints
python3 docs/design/capacity/capacity.py --check # re-derive the capacity worksheet
python3 docs/overview/build_svgs.py --check      # verify the README diagrams match their sources
```

## Contributing

Corrections and critiques are welcome, especially from people who have built crawlers, search infrastructure or
agent runtimes. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to file them and where review is most wanted.

## License

- **Documentation:** the spec, notes, ADRs, registers and everything else not listed under Code, under
  [CC BY 4.0](LICENSE).
- **Code:** `docs/spec_src/BUILD.sh`, `docs/spec_src/tools/` and `docs/design/capacity/capacity.py`, under
  [MIT](LICENSE-CODE).

Quoted third-party material (short excerpts from public documentation and posts, cited inline) remains its authors'.

**Legal and compliance content.** Part XII §XII.3 (security, legal and compliance) is an engineering design, not
legal advice and not a compliance program; have counsel review it before implementing it. Two choices to know about:
a tenant's deletions are purged within 24 hours except where the law requires preservation (court orders, statutory
duties such as 18 U.S.C. §2258A, and legally required litigation holds), and the EU is out of the product's scope by
decision, which is not a conclusion that EU law could never apply.

## Citation

To cite this work, see [CITATION.cff](CITATION.cff).
