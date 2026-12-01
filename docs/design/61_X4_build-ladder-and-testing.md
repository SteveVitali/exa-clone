# 61_X4 — Build ladder, repo and testing strategy: ten stages on two tracks, hooks proven in simulation, merge gated by determinism, activation gated by evaluation

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X4
**Amended:** 2026-11-30 under Q-43(b): §5.12 item 10 and REQ-X4-34 are withdrawn; the OQ-388 routing is closed.
**Researched:** 2026-11-30
**Author:** X4 row worker (Opus 5.5, fresh context). It resumes after an interruption that left no draft, so this pass started from the inputs.
**Depends on notes:** `59_X2` (the contract register, ADR index, invariant verdicts, §7 HLD v2 changes and REQ-X2-01…90); `docs/synthesis/Y2_contracts-and-hld-v1.md` (§4 shape, §5 contracts and tiers, §6 numbers, §9.3 R1); the syntheses Y3–Y11, used through their headings and X4 references; `52_K1`; `53_K2`; `58_X1` (the five walks, REQ-X1-01); `11_B1` (D16, §6 scope tiers, REQ-B1-59); `13_B2` and `docs/design/capacity/` (the v0 column); `54_K3` (F10, the bootstrap basis); the "Evolution" sections of every plane note `15_C1`…`55_K4`; ADR-006, ADR-022, ADR-032, ADR-062, ADR-063 and ADR-070; ledger §Q. **`60_X3` does not exist yet.** The ladder is kept technology-neutral, and every step that waits on X3 is marked `[X3-…]` (§0.3).
**Confidence overall:** medium-high. The stage order, tiers, contracts and invariants come from ratified or Proposed program decisions, and the testing mechanisms rest on read E4 sources. The numbers are E5. CI budgets, corpus sizes and ticket counts are PROPOSED, to be measured at MG-S0.

**Evidence class:** E5 over the program's own files, plus E4 sources fetched in this row (§2). **Retrieved:** 2026-11-30T08:29:52Z–08:38:39Z.

**Rulings applied:**
- Q-2: design-first, with production-hardening hooks per subsystem (§5.5).
- Q-7: language-neutral; technologies appear only as compared options.
- Q-15: deferred to this row (§5.9, D8).
- Q-23: the design point is Exa scale, and the v0 reference build stays small.
- Q-26: X3 runs in parallel and G2 does not block.
- Q-37 and Q-40: no local absolute paths, and no third-party content in the repository (D7).
- Q-38: HLD v1 is the frame, including C1, under which B4's order becomes X4's internal C0 stages.
- Q-39: (a) robots precedence is never more permissive than `*`, in the MG-LIVE suite; (b) the leaked-key clamp, then revocation at 1 h, in S0-B's state machine; (c) the T2 recall floor of 0.90, wired at S0 and binding at S8; (d) `product` entities go to the warm tier at S7.
- Q-41: (b) superseded by Q-43(b); (f) the working defaults are honoured through their ADRs.

---

## Verdict

1. **The ladder has ten stages on two tracks.** It forms a DAG with one gate per stage (§5.1).
   - **Round 1, the C0 reference build:** S0 Search + Contents → S1 Entities → S2 Synthesis, Answer and the deep tiers → S3 Agent + Websets → **MG-C0**. This is B1 D16's internal staging of C0, ratified at G1 (Q-38 C1). The ledger row's example order ("S1 contents/highlights, S2 knowledge") is superseded, because Contents and highlights are C0 Search plumbing and belong in S0.
   - **Round 2, extension tiers at reference scale:** S4 (C1) and S5 (a read region at reference scale) both fork from MG-C0. S6 (C2) needs both, and S7 (C3) follows S6.
   - **Round 3, hardening:** S8 (scale-out in one region) and S9 (the design-point topology). They are specified as deltas and emitted as skeleton tickets until the operator's MG-PROD go/no-go (Q-2).
2. **Every stage is a valid DAG node.** Each has entry criteria, a pre-registered exit gate, the SC rows, contracts and REQ families it implements, the invariants its harness must assert, the golden walks it must pass, its X3 dependencies and its human prerequisites (§5.2).
3. **One ADR moves one dependency.** ADR-032 puts the deep-lite and deep loops in serving (H2 `Expand` with H4's loop policy). So SC-B1-02 depends on the LLM gateway, not on the durable job runtime, and lands in S2 rather than S3.
4. **A hook is only real if it runs.** A production-hardening hook is three things: a contract that is already the design-point one, a configured-off implementation path, and a **deterministic-simulation scenario that runs it at N ≥ 2 at least nightly** ("two of everything in simulation"). Sharding, replicas, fencing epochs, leases, regions and quorums are all exercised in-process from S0, even though the reference host runs N = 1 (D3, §5.5).
5. **The test pyramid rests on deterministic simulation.** The program's invariants are mostly about orderings, retries, fencing and convergence, and for those a seeded, single-process, virtual-clock simulation is the cheapest exact test. It is a *small* test by Google's size definition (one process, no I/O, no sleep). The target mix is ≈ 80% small, 15% medium and 5% large by count (D5, §5.7).
6. **Merge is gated by determinism, activation by evaluation.**
   - **The rule.** On frozen frames, a code change that alters any output without bumping the version of the definition, policy or runtime that produced it is an *unversioned behaviour change*, and it blocks the merge (INV-X4-b, which extends INV-2 from data to code).
   - **Versioned changes.** A versioned change merges dark. It activates only through K1's gate of its class (REQ-K1-01), so CI never has to make a statistical quality call at merge time.
   - **At v0.** The blocking quality signals are census checks, the determinism canary and public-qrel tripwires. Judge-based slices stay monitors until a judge is calibrated (REQ-K1-15) and a slice reaches min_n (D6, D9).
7. **Q-15 recommendation: both, layered on a fixture web (D8).**
   - **GC-0, the fixture web.** Synthetic, hermetic sites that cover every C- and D-plane fixture a REQ names.
   - **GC-2, the bootstrap corpus.** A **host-clustered, hash-selected 5×10⁶-document sample of one pinned open-crawl archive**, ≈ 0.23% of CC-MAIN-2026-47's 2.20×10⁹ pages and ≈ 220 GB of WARC (E5). It is addressed by record locators, so nothing third-party is committed, and it carries `acquisition_basis = bootstrap:<terms_id>`.
   - **The live crawl.** A **small live polite crawl of an approved seed set of ≤ 10⁴ hosts**, plus operator-owned canary hosts. It is budgeted at the v0 worksheet's 321,429 attempts/day, and it is enabled only after the MG-LIVE politeness gate.
   - **Why the sample cannot stand alone.** It cannot exercise live acquisition, the freshness lanes or live fetch. It also cannot feed person extraction, which `54_K3` F10 bars on bootstrap data (REQ-K3-14).
   - **Why the live crawl cannot stand alone.** It is neither reproducible nor fast to reach 5×10⁶ documents, and it carries real-world exposure from day one.
8. **One repository, contracts first.**
   - **Where the code lives.** The build lives in this repository beside the spec, ADRs and build memory.
   - **Layout.** The code tree mirrors the owner rows, under a `contracts/` package that is the single source of every CT schema. Generated bindings and a one-version rule for dependencies keep implicit decisions from forking across tickets.
   - **Why it matters for decomposition.** This is decompose-spec's first failure mode (fragmented decisions), solved structurally: S0-A owns every shared decision, and later tickets consume it (D4).
9. **Decompose-spec handle.** Part XV carries the following, all as data so the decomposition lints can check it:
   - the stage registry and each REQ's `stage:` tag;
   - 12 milestone gates (`GATE-G<k>` markers) with thresholds quoted from the spec;
   - 11 human prerequisites (`HUMAN-H<k>`);
   - the shared-decision owners, the cross-cutting invariants and the out-of-scope list;
   - three rounds.

   Rough size (E5): C0 ≈ 85–115 tickets, extensions ≈ 40–60, hardening ≈ 40–60 skeletons (§5.12).
10. **What is left for the operator at G2.**
    - Ratify Q-15 (both).
    - Authorise the live crawl and its seed-set bound.
    - Set a label budget for the reference build.
    - Decide whether Round 3 is ever funded (MG-PROD) or stays a specified skeleton.
    - Confirm one repository for spec and code.

    Each has a recommended default, and none blocks drafting (Q-26).

---

## 0. Inputs, method and assumptions

### 0.1 Method

1. **Stage scope.** Stage scope was derived from B1's scope register (`11_B1` §6, SC-B1-01…38 plus NG1–NG5) and B1 D16's tier rules.
2. **Contracts and invariants.** Contract ids come from X2's register of 379 rows, and invariant ids from register v2 (`59_X2` §4; ADR-070).
3. **Plane shapes.** Each plane's v0 shape and its "what deliberately does not change" line were read from its Evolution section. Those lines are the hooks, and §5.5 makes them testable.
4. **The test strategy** was built to discharge the requirements routed to X4:
   - REQ-A6-13 (schedule-independence harness) and REQ-B3-33 (no resurrection under replay and restore);
   - REQ-X1-01 (the five walks as golden tests);
   - REQ-X2-80 (the harness asserts every unmerged invariant);
   - REQ-B1-59 (tier-order lint);
   - REQ-B2-02 (`capacity.py --check` in CI);
   - ADR-022 (per-table schedule-independence scopes);
   - DI-036, DI-096, DI-142, DI-192, DI-204, DI-399 and DI-488.

### 0.2 Register items routed to X4, and where each is answered

| Item | Ask | Answered in |
|---|---|---|
| RK-026 / RK-B1-05 | "C0 is too large for the first ladder stages" | §5.2 (S0–S3, 10–11 WPs in S0) |
| DI-036 | practical first version, then specialise on measured bottlenecks | D1, D11 |
| DI-096, DI-142, DI-204; REQ-A6-13; REQ-B3-33; ADR-022 | the update harness and its properties | §5.8 |
| DI-192 | the v0 column as the single-host envelope | §1.3, §5.11 |
| DI-399 | the Exa plan/class table seeds `LimitPolicy` defaults | S0-B fixture |
| DI-488; REQ-X1-01 | the five walks as golden tests | §5.9 GC-7, §5.2 |
| OQ-388 | closed by Q-43(b) | — (§5.12 item 10 removed) |
| ADR-006 | owner push (C1) scheduled by the ladder | S4 |
| REQ-X2-80 | harness inventory = the register's unmerged rows | §5.8, REQ-X4-10 |
| Q-15 | S0 corpus | D8 |

### 0.3 X3 is absent: the assumptions and the marked steps

X3 has not landed (Q-26 runs it alongside this row). The ladder names technology **roles** only. Each role below is an X3 decision that one or more work packages wait on. No stage order, gate or test level depends on how it is decided.

| Mark | X3 decision the step waits on | First WP that needs it |
|---|---|---|
| X3-a | implementation language(s) per plane; the schema IDL and code generator | S0-A |
| X3-b | build system: hermetic, cacheable, one-version (D4); the CI runner fleet, including one GPU runner | S0-A |
| X3-c | table and storage engine for E1/E2 (open table format vs. custom); object store and its local emulator | S0-D |
| X3-d | embedded ordered KV; coordination service (CT-358) and its local single- or three-voter mode | S0-C, S0-F |
| X3-e | lexical and vector index engines, custom vs. library (HD-4) | S0-I |
| X3-f | job store and durable-workflow runtime, build vs. buy (HD-7) | S3-A |
| X3-g | browser engine and its sandbox for C5 | S0-F |
| X3-h | inference server and the off-the-shelf model picks (the embedding bake-off is G2 D11's, run in S0-H) | S0-H |
| X3-i | LLM providers behind I4's gateway (Q-30) | S2-A |
| X3-j | telemetry stack (CT-351) | S0-C |
| X3-k | local-environment substrate (process supervisor or containers) and the multi-node deploy target for S8 | S0-A, S8 |

**Assumption A-X4-1.** X3 picks at most two implementation languages, one for the hot data and serving planes and possibly a second for the control and agentic planes, and its build tool can express hermetic, cacheable actions (F7). If X3 picks more, S0-A grows by one binding generator per extra language, and nothing else changes.

---

## 1. Requirements (what X4 owes)

### 1.1 Functional

1. A stage ladder that is a DAG, staged inside C0 and then across C1–C3 (B1's tiers are commitment, not depth). Each stage is independently demonstrable and lists its contracts and REQs.
2. Production-hardening hooks per subsystem (Q-2), each testable at the reference scale.
3. A repository layout whose seams are the owner rows, so decompose-spec cuts along real boundaries.
4. A test pyramid that can prove the program's invariants. Most of them are about concurrency, replay and failure, not single-function logic.
5. Golden corpora, with the S0 corpus recommendation (Q-15).
6. The K1 evaluation plane as a CI gate, without turning merge into a statistics problem.
7. A local development environment that fits one machine, reproducibly.
8. A shape that decompose-spec can consume directly: phases, human prerequisites, milestone gates, deterministic vs. agentic acceptance, fixtures at SETUP, rounds.

### 1.2 Non-functional

- **No stage needs design-point hardware.** S0–S7 run on the worksheet's v0 envelope, with two hosts for S5.
- **Feedback.** PR feedback in ≤ 20 min (PROPOSED). Zero flaky small tests by construction, and a ≤ 0.15% flake budget elsewhere (F3).
- **Public-readiness (Q-37, Q-40).** No crawled, benchmark or vendor content and no secrets in the repository or its history.
- **Ticket fit.** Every WP splits into tickets that fit decompose-spec's subagent ceiling (well under half a fresh context).

### 1.3 Numbers (v0 envelope; worksheet v1, `docs/design/capacity/capacity_output.md`)

| Quantity | v0 | Worksheet id | What it sizes here |
|---|---|---|---|
| Served docs / tracked URLs | 5×10⁶ / 10⁷ | `served_docs`, `tracked_urls` | GC-2 sample size; frontier size |
| Fetch attempts/day (mean /s) | 321,429 (3.72/s) | `attempts_per_day`, `attempts_per_s` | the live-crawl budget ceiling |
| External req/s mean / peak | 5 / 15 | `ext_req_per_s`, `ext_peak` | MG-S0 and MG-C0 load tests |
| Index RAM / NVMe per replica | 2.31 GB / 9.5 GB | `index_ram_per_replica`; `13_B2` §6 | the ref host |
| Crawl history (30-day v0 retention) | 260.5 GB | `history_bytes`, `history_retention_days` | ref-host storage |
| Content store | 17.5 GB | `content_store_region` | ref-host storage |
| Entities / KE claims / KE hot set | 10⁴ / 10⁶ / 43.6 MB | `entities`, `ke_claims`, `ke_hot_bytes` | S1 scale |
| Write GPU-h/day; read GPUs | 0.38; 1 | `write_gpu_h_day`; `read_gpus_provisioned` | one small GPU (`26_E3` §10) |
| One full re-embed | 9.07 GPU-h | `backfill_gpu_h` | walk (e) rehearsal at MG-C0 |
| LLM tokens/day at sustained v0 load | 9.49×10⁸ | `llm_tokens_per_day` | load tests are time-boxed; the ref env is not run at sustained v0 load |
| Infra $/month (list; one-node-per-function artefact) | $5.25k | `cost_total_ex_llm` | upper bound; one host plus one L40S-class GPU is ≈ $1.86/h (`55_K4` §10) |

**Corpus arithmetic (E5 on E4).**
- **Sample fraction.** CC-MAIN-2026-47 has 2.20×10⁹ pages from 41.2M hosts and 34.2M registered domains, with 87.78 TiB of WARC (`13_B2` F1; CL-B2-1). A 5×10⁶-document sample is ≈ 0.23% of it.
- **Size.** At ≈ 43.9 KB of gzip WARC per capture (CL-745), the sample is ≈ 220 GB.
- **Domains.** The mean is ≈ 64 pages per registered domain. A host-clustered sample with a per-domain cap of 100 pages therefore spans **≈ 10⁵ registered domains**, a figure the sampler's count query fixes exactly.

**Ticket arithmetic (E5).**
- **Per WP.** S0 has 11 work packages of 2–6 tickets each. S1 has 6, S2 4 and S3 4.
- **C0 total:** ≈ 85–115 tickets at decompose-spec's balanced granularity.

---

## 2. Findings (fresh evidence read in this row)

### F1 — The open-crawl archive is addressable per record, queryable as Parquet, and ships robots.txt and non-200 subsets

**Claim:**
- Common Crawl offers WARC ("the raw data from the crawl"), WAT (metadata) and WET ("only contain extracted plaintext") files, hosted on `s3://commoncrawl/` and over `https://data.commoncrawl.org/`.
- Its columnar URL index has the fields `url_host_name`, `url_host_registered_domain`, `content_languages`, `fetch_status`, `content_mime_detected`, `warc_filename`, `warc_record_offset` and `warc_record_length`. It is partitioned by `crawl` and `subset`, and can be queried with SQL engines locally or in the cloud.
- The official example queries select `subset = 'robotstxt'` ("Select robots.txt records for a given list of domains") and add `subset = 'crawldiagnostics'` to include "404s, redirects, etc.".
- The 2016 announcement describes the two subsets as "robots.txt files (or what servers return in response to a GET request /robots.txt)" and "server responses with HTTP status code other than 200 (404s, redirects, etc.)", delivered as WARC.
- One example samples with `TABLESAMPLE BERNOULLI (.5)`.

**Status:** VERIFIED
**Evidence class:** E4 (dataset documentation and official example code)
**Evidence:** `https://commoncrawl.org/get-started`; `https://commoncrawl.org/columnar-index`; `https://github.com/commoncrawl/cc-index-table` (README); `https://raw.githubusercontent.com/commoncrawl/cc-index-table/main/src/sql/examples/cc-index/get-records-robotstxt.sql`; `…/random-sample-urls.sql`; `https://commoncrawl.org/blog/robotstxt-and-404-redirect-data-sets` (dated 2016-09-16). Also `24_E1` F6.
**Retrieved:** 2026-11-30T08:29:52Z–08:31:38Z
**Implication for the spec:**
- **Locators, not copies.** A golden corpus can be a manifest of `(crawl, warc_filename, offset, length, digest)` locators and materialised by range reads. Nothing third-party is committed (D7).
- **Offline fixtures.** The robots.txt and diagnostics subsets give C3 robots parsing, C1 redirect and alias handling, and D3 soft-404 logic real-web fixtures with no live fetching.
- **Reproducibility.** BERNOULLI sampling is not reproducible across runs, so the sampler uses a salted hash over the registered domain (D8).

**Outline delta:** EXTENDS `24_E1` F6 (the subsets and the sampling method); answers Q-15's feasibility question.

### F2 — Open-crawl terms forbid separate harvesting of personal information; the crawler identity is a robots token and dedicated IP ranges

**Claim:**
- The terms bind on use, and crawled content "may be subject to separate terms". They prohibit "collecting or harvesting any personally identifiable information or personal information for use separately from the Crawled Content" (read and verified by `54_K3` F10, 2026-11-30T04:06:52Z).
- The crawler identifies as "CCBot/2.0". Site owners opt out with `User-agent: CCBot Disallow: /`. It "is now run on dedicated IP address ranges with reverse DNS", and the page warns of impersonators.

**Status:** VERIFIED (terms via `54_K3` F10; identity page fetched here)
**Evidence class:** E4
**Evidence:** `https://commoncrawl.org/ccbot`; `https://commoncrawl.org/terms-of-use` (through `54_K3` F10)
**Retrieved:** 2026-11-30T08:29:52Z (ccbot page)
**Implication for the spec:**
- **Person entities.** GC-2 observations carry `bootstrap:<terms_id>` with `no_pii_harvest` (CT-370, REQ-K3-14), so S1's person entities must come from own-crawl or vendor observations. This is a hard reason the live crawl exists (D8).
- **Opt-out coverage.** Pages whose owners opted out of CCBot are simply absent from the sample. They do not prove consent for our own token: our live crawl evaluates robots for its own token per ADR-003.

**Outline delta:** CONFIRMS `54_K3` F10; EXTENDS it to the ladder.

### F3 — Test sizes are defined by resources, the recommended mix is ≈ 80/15/5, and flakiness destroys value near 1%

**Claim:**
- "Small tests run in a single process, medium tests run on a single machine, and large tests run wherever they want." Small tests "aren't allowed to sleep, perform I/O operations", and medium tests make no network calls beyond localhost.
- Google aims for "around 80% … narrow-scoped unit tests", "15% medium-scoped integration tests" and "5% end-to-end tests".
- "As you approach 1% flakiness, the tests begin to lose value". Google's flaky rate "hovers around 0.15%".
- "All tests should strive to be hermetic."

**Status:** VERIFIED
**Evidence class:** E4 (engineering book)
**Evidence:** `https://abseil.io/resources/swe-book/html/ch11.html` ("Test Size", "Test Scope", "Case Study: Flaky Tests Are Expensive")
**Retrieved:** 2026-11-30T08:29:52Z–08:31:38Z
**Implication for the spec:** Test levels are classified by resources, not by intent. A deterministic simulation of many components in one process with a virtual clock is a **small** test, which is what lets the simulation layer carry most of the invariant load (D5). The flake budget is 0.15%.
**Outline delta:** NEW (X4 owns the test strategy).

### F4 — The pyramid's two rules, and consumer-driven contracts

**Claim:**
- The pyramid's essence is "Write tests with different granularity" and "The more high-level you get the fewer tests you should have".
- "If a higher-level test spots an error and there's no lower-level test failing, you need to write a lower-level test". "Push your tests as far down the test pyramid as you can".
- With consumer-driven contracts, the consumers of an interface write tests that check it for all the data they need from it. Pact describes contract testing as checking each application in isolation against "a shared understanding" of the messages it sends or receives, with the contract generated while the consumer tests run. Without it, Pact argues, the only option is "expensive and brittle integration tests".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://martinfowler.com/articles/practical-test-pyramid.html` (Ham Vocke, 2018-02-26); `https://docs.pact.io/`
**Retrieved:** 2026-11-30T08:29:52Z–08:31:38Z
**Implication for the spec:** Every CT with a producer and a consumer in different planes gets consumer-written expectations, verified in the producer's CI (REQ-X4-12). A walk failure that no lower test catches must produce one (the "push down" rule as a process REQ).
**Outline delta:** NEW.

### F5 — Deterministic simulation finds distributed bugs at scale and speed

**Claim:**
- FoundationDB runs "a deterministic simulation of an entire FoundationDB cluster within a single-threaded process"; determinism gives perfect repeatability. It simulates failures at the network, machine and datacenter levels and runs tens of thousands of simulations every night, and the authors doubt they could have built FoundationDB without it.
- TigerBeetle runs "an entire cluster, running real code" under "network, storage and process faults, at 1000x speed", "24/7 on 1024 cores".

**Status:** VERIFIED (vendor self-reports; the effectiveness figures are not reproduced)
**Evidence class:** E4 (engineering documentation)
**Evidence:** `https://apple.github.io/foundationdb/testing.html`; `https://docs.tigerbeetle.com/concepts/safety/`
**Retrieved:** 2026-11-30T08:29:52Z–08:31:38Z
**Implication for the spec:**
- **Injected nondeterminism.** Core logic must take time, randomness, scheduling and I/O through injected interfaces (sans-I/O; REQ-X4-07), so the real code runs under the simulator.
- **Volume.** Nightly runs are ≥ 10⁴ seed-runs, and stage gates ≥ 10⁵ (PROPOSED).

**Outline delta:** NEW; realises DI-096 and REQ-A6-13 as a mechanism.

### F6 — Stateful property testing: rules, preconditions and per-step invariants

**Claim:**
- Rule-based state machines define operations with `rule()`, guard them with `precondition`, and run an `invariant` "after every step".
- A failure is reported as "a very short program that will demonstrate the problem".

**Status:** VERIFIED
**Evidence class:** E4 (library documentation)
**Evidence:** `https://hypothesis.readthedocs.io/en/latest/stateful.html`
**Retrieved:** 2026-11-30T08:29:52Z–08:31:38Z
**Implication for the spec:** The state machines of the design (freshness's 19 rows, the job state machine, the migration controller, the key lifecycle, the robots ladder) are tested as rule machines with invariants checked after every step. The DST harness keeps the minimal failing trace (CT-X4-4).
**Outline delta:** NEW.

### F7 — Hermetic builds and the one-version rule

**Claim:**
- A hermetic build "always returns the same output by isolating the build from changes to the host system". Its outputs can be cached, and it is reproducible. Sources of non-hermeticity include timestamps and build ids, host binaries and absolute paths.
- The one-version rule: "Developers must never have a choice of 'What version of this component should I depend upon?'". A monorepo makes that "trivial", but "no, we don't think the monorepo approach … is the perfect answer for everyone". What matters is to "adhere to the One-Version principle".

**Status:** VERIFIED. The CACM monorepo paper was INACCESSIBLE (HTTP 403 at `https://cacm.acm.org/research/why-google-stores-billions-of-lines-of-code-in-a-single-repository/`), and this note does not rely on it.
**Evidence class:** E4
**Evidence:** `https://bazel.build/basics/hermeticity`; `https://abseil.io/resources/swe-book/html/ch16.html`
**Retrieved:** 2026-11-30T08:29:52Z–08:31:38Z
**Implication for the spec:** One repository with one dependency version (D4). The build's derived artifacts are cached by input digest, exactly as INV-2 caches derived data, so CI and dev share one artifact cache keyed by `artifact_key` (REQ-X4-17).
**Outline delta:** NEW.

### F8 — Production tests are not hermetic; a canary is "structured user acceptance"; failing tests prove the absence of reliability

**Claim:**
- Configuration tests "are inherently not hermetic".
- "A canary test isn't really a test; rather, it's structured user acceptance."
- "Passing a test … doesn't necessarily prove reliability", but "tests that are failing generally prove the absence of reliability".
- Stress tests find limits, because components "catastrophically fail" past a point.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://sre.google/sre-book/testing-reliability/`
**Retrieved:** 2026-11-30T08:29:52Z–08:31:38Z
**Implication for the spec:** K2's canaries and K1's online plane are monitors and rollback triggers, never merge gates (consistent with REQ-K1-29). Stress and load tests sit at the stage gates.
**Outline delta:** CONFIRMS `53_K2` D3 and `52_K1` D11.

### F9 — Small public retrieval benchmarks exist with human relevance labels, and their licences are the user's responsibility

**Claim:** BEIR lists:

| Dataset | Queries | Corpus |
|---|---|---|
| SciFact | 300 | 5K |
| NFCorpus | 323 | 3.6K |
| ArguAna | 1,406 | 8.67K |
| SCIDOCS | 1,000 | 25K |
| FiQA-2018 | 648 | 57K |
| TREC-COVID | 50 | 171K |

It states that "It remains the user's responsibility to determine whether you as a user have permission to use the dataset".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://github.com/beir-cellar/beir` (README dataset table)
**Retrieved:** 2026-11-30T08:29:52Z–08:31:38Z
**Implication for the spec:**
- **Fast tripwires.** SciFact and NFCorpus (≈ 8.6K documents, ≈ 620 queries) are small enough to rebuild and replay in the PR tier, so they serve as human-labelled tripwires at v0 (D9).
- **Licences.** Each benchmark needs a dataset-terms entry (CT-370) before use (HP-8).
- **Limits.** Public sets are memorised and unlike agent traffic (RK-030; `52_K1` D4), so they are tripwires, never quality claims.

**Outline delta:** EXTENDS `52_K1` D4 (a) with sizes.

### F10 — Not verified in this row

- **The "walking skeleton" definition** (`https://wiki.c2.com/?WalkingSkeleton`): **INACCESSIBLE**, a JavaScript shell with no content. The concept is used in this note only as E5 vocabulary.
- **"Just Say No to More End-to-End Tests"** (Google Testing Blog, 2015-04-22): the post body was not in the fetched page, so its split is **UNVERIFIED** and is not cited.

---

## 3. Interfaces (contracts produced and consumed)

### 3.1 Produced (provisional ids; the coordinator assigns CT numbers)

| Id | Contract | Consumers | Key semantics |
|---|---|---|---|
| CT-X4-1 | `StageRegistry` (Part XV as data) | decompose-spec lints; the build manifest; O4 | per stage: `{stage_id, round, tier, depends_on[], entry[], exit_gate_id, sc_rows[], req_families[], ct_ids[], inv_ids[], walks[], x3_deps[], human_prereqs[], acceptance_class ∈ {deterministic, agentic, mixed}}`; acyclic; every non-NG SC row in exactly one stage |
| CT-X4-2 | `CorpusManifest@v` | E1 importer; K1 frames; CI | `{corpus_id, kind ∈ GC-0…GC-7, source{crawl_id, subset}, selection{rule, salt, cap_per_domain, strata}, records[{locator, digest_sha256, bytes}], acquisition_basis, terms_id (CT-370), counts_by_stratum, created_at}`; content never inline (INV-X4-d) |
| CT-X4-3 | `FixtureCatalogue@v` | C-, D-, H- and K3-plane tests; walk scripts | fixture id → generator version, seed, scenario, the REQ id(s) whose acceptance names it, expected outcome |
| CT-X4-4 | `SimScenario` + `SimRun` | DST harness; nightly and stage gates | scenario: `{family, components×N, fault_menu, workload, invariants[]}`; run: `{seed, fault_schedule_digest, steps, verdict, minimal_trace_ref}`; replay from seed is exact |
| CT-X4-5 | `InvariantHarnessInventory` | REQ-X2-80 lint; stage gates | per INV id: `{level ∈ L1…L7, mechanism ∈ {property, sim, census, contract, walk, drill}, test_ids[], owner_stage}`; equals the register's unmerged rows by MG-C0 for C0-owned invariants |
| CT-X4-6 | `ReplayDiffReport` (adopts K1's diff classes) | merge gate; K1 runner | per (frame, query): `identical \| removal \| model_set \| content \| unexplained`, plus `versions_bumped[]`; an `unexplained` row blocks the merge |
| CT-X4-7 | `LlmCassette` entry | I1, I2, I3, H4 `LlmSelect` and K1 judges under test | key = digest of the CT-270 call (route, pinned model id, prompt digest, parameters); value = the recorded stream; scrubbed of secrets and tenant text; refresh under budget owner `ci` |
| CT-X4-8 | `EnvProfile` | local dev; CI; ref hosts | `sim \| dev \| ref \| ref2 \| scale`: data, models, LLM mode, egress allow-list (CT-365), resource envelope |
| CT-X4-9 | `HookRegister` | Part XV; S8 and S9 skeletons | per subsystem: `{hook, contract ids, flag (default off at v0), sim_scenario_id, hardening_stage}` |

### 3.2 Consumed

- **Spec build and capacity:** CT-064 (worksheet; `--check` in CI); CT-041 error registry and CT-291 OpenAPI source (contract conformance).
- **Telemetry and dossier:** CT-156 propagation stamps (walk assertions); CT-225 node spans; CT-355 URL dossier (walk failure diagnosis).
- **K1 plane:** CT-340…CT-350 (suites, query sets, frames, judgments, evaluation requests, gate records, judges, calibration, comparison runs, measurement reports); CT-308 `EquivalenceCertificate` (CPU-runtime certification); CT-314 `AnnRecallReport`.
- **K2:** CT-358 coordination API; CT-360 drill catalogue.
- **K3:** CT-071 suppression record and deny epoch; CT-363 basis policy; CT-365 egress register; CT-367 secret custody; CT-370 dataset-terms registry.
- **Observation and publication:** CT-074 `ObservationCommitted` (bootstrap import goes through P-OBS); CT-132 retention roots (frames); CT-066 manifest; CT-065 read-set token; CT-143 runtime descriptor.
- **Model gateway calls:** CT-270 (cassette key).
- **Frontier and scheduling:** CT-077, CT-084 and CT-087 (bootstrap URLs registered as crawl class `bootstrap`).

---

## 4. Data model

```
stage            (stage_id S0…S9, round 1…3, tier C0|C1|C2|C3|H, depends_on[], entry[], exit_gate, round_banner)
work_package     (wp_id "S0-A"…, stage_id, owner_rows[], sc_rows[], ct_ids[], req_families[], x3_deps[],
                  acceptance_class, fixtures_at_setup[], est_tickets{lo,hi})
milestone_gate   (gate_id MG-*, build_marker GATE-G<k>, criteria[verbatim from Part XV], thresholds{…},
                  pre_registered_at, readout_path)
human_prereq     (hp_id HP-*, build_marker HUMAN-H<k>, owner=operator, trigger_wp, checklist[], withheld_claims[])
corpus_manifest  (CT-X4-2)       fixture          (CT-X4-3)       sim_scenario / sim_run (CT-X4-4)
harness_row      (CT-X4-5)       hook             (CT-X4-9)       env_profile    (CT-X4-8)
req_stage_tag    (req_id, stage_id, source ∈ {default_rule, override}, rationale)
```

**Keys and identity.**
- Stage and WP ids are stable and append-only; a split adds a suffix (`S0-F2`).
- Gate thresholds are recorded before the stage starts, and they are never edited. A change is a new gate version with an ADR.
- Corpus manifests are content-addressed by the digest of their sorted record list.

---

## 5. Design

### 5.1 The ladder on one page

```
   entry: spec canonical (G4) · X3 ruled · HP-1 ref host
   ROUND 1 — C0 reference build (one host, worksheet v0 column)
   ┌────────────────────┐   ┌────────────┐   ┌──────────────────────────┐   ┌──────────────────┐
   │ S0 Search+Contents │──▶│ S1 Entities│──▶│ S2 Synthesis·Answer·deep │──▶│ S3 Agent+Websets │──▶ MG-C0
   │  S0-A…S0-K (11 WPs)│   │  S1-A…F    │   │  S2-A…D                  │   │  S3-A…D          │
   └─────────┬──────────┘   └────────────┘   └──────────────────────────┘   └──────────────────┘
             └─ MG-LIVE (live polite crawl on; HP-3, HP-4)             each gate replays all earlier frames + walks
   ROUND 2 — extension tiers (reference scale)            ROUND 3 — hardening (skeleton tickets until MG-PROD)
   MG-C0 ─▶ S4 C1 ───────────────┐                         MG-C0 + MG-PROD ─▶ S8 scale-out, one region
   MG-C0 ─▶ S5 read region (ref2)┼─▶ S6 C2 ─▶ S7 C3                                   │
            (+SC-025 residency)  └──────────────────────────────────────────────────▶ S9 design-point topology
```

Edges: S0→S1→S2→S3→MG-C0; MG-C0→S4; MG-C0→S5; {S4, S5}→S6→S7; {MG-C0, MG-PROD}→S8; {S8, S5}→S9. There are no cycles. Every C2 or C3 item depends only on its own tier or an earlier one, which satisfies REQ-B1-59.

### 5.2 The stage cards

The pre-registered gate thresholds are in §5.10 for MG-S0 and MG-C0. Other gates reuse that template with the stage's own scope.

**S0 — Search + Contents vertical slice (C0; SC-001, SC-004, SC-005, SC-010, SC-011).**
- **Goal.** One URL travels fixture web, bootstrap or live crawl → observation → derived columns → selection → index → release → `/search` (`lite`, `auto`) and `/contents` (cached and live), with removal dominating from the first release (INV-4 is C0 by Q-38 C6).
- **Entry.** G4 passed; X3 ruled; HP-1 (ref host and CI runners); HP-2 (the bootstrap terms entry).
- **Work packages** (owner rows; key contracts; X3 marks):

| WP | Scope | Key CTs | X3 | Acceptance |
|---|---|---|---|---|
| **S0-A** Foundations (owns every shared decision) | repo skeleton (§5.6); `contracts/` + generated bindings; ids and hashes (`url_key`, `doc_key` per ADR-008, `artifact_key` per INV-2, SHA-256 over the decoded body per REQ-X2-02); sans-I/O runtime interfaces; DST harness core; fixture-web generator v1; CI tiers; `sim` and `dev` profiles; lints (ownership REQ-X2-77/78, glossary REQ-X2-75/88, stage tags, tier order REQ-B1-59, `capacity.py --check` REQ-B2-02) | CT-041, CT-048, CT-291, CT-X4-1…9 | a, b, k | deterministic |
| **S0-B** Shell minimal (J1, J2) | gateway edge order (ADR-041, minimal stages); admission (per-class QPS, queue before reject); request id; error registry; metering events; response profiles; keys with the lifecycle `active → exposed → revoked → deleted` (Q-39(b), ADR-040: clamp to min(plan floor, $5/day) at once, revoke at 1 h, tested on the virtual clock); `TenantContext`; the lease API in degenerate single-holder form (CT-379); `LimitPolicy` defaults seeded from DI-399 | CT-041…046, CT-052, CT-058, CT-287, CT-290, CT-379 | a | deterministic |
| **S0-C** Control, removal, telemetry (K3, K2) | removal service v0 (a table, machine bases, the deny epoch and ack protocol); intake records; basis policy; egress register; dataset-terms registry; coordination service in one- or three-voter local mode with fencing semantics; telemetry envelope, spans and stamps libraries | CT-071, CT-361…363, CT-365, CT-370, CT-358, CT-351, CT-225, CT-156 | d, j | deterministic |
| **S0-D** Observation layer (E1) | P-OBS (create-only pack or pointer, ADR-001); content heads per primary representation; table cuts; retention roots; internal version index; **bootstrap importer** (WARC locator → observation with `acquisition_basis = bootstrap:<terms_id>`, `t_fetch` = the archive's fetch time); GC-2 sampler | CT-074, CT-129…132, CT-017 | c | deterministic |
| **S0-E** Dataflow (E2, E4, E5) | derived-column registry and an in-process planner; doorbells as a version-log poll; FC-1 as a local feed; migration record and controller skeleton; copy-class registry; synchronous purge; **canary purge in CI** | CT-068, CT-134…140, CT-149…156, CT-157, CT-160…163 | c | deterministic |
| **S0-F** Acquisition (C1–C6) | frontier (embedded KV, per-host queues); scheduler v0 (intervals, `crawl_class`, `miss_reason`); politeness (robots per ADR-003, never more permissive than `*`; r₀ = 1/s, one outstanding; the 429/503 reflex); fetch (one cell, all 4,096 vbuckets, epoch 1, a separate gateway process with the full SSRF guard); render (one node, static policy); live fetch (one process, flight map) — all against the fixture web | CT-077…081, CT-084…093, CT-096…107, CT-332…339 | d, g | deterministic |
| **S0-G** Processing (D1–D3) | rule-core extraction + IR; metadata (JSON-LD, OG, dates, language id); exact + Simhash dedup in RAM; static quantile tiers; the selection verdict | CT-109…128 | a | deterministic + one X-class gate |
| **S0-H** Model plane and embeddings (E3, G2) | one GPU co-hosting query encode, light and heavy rerank, highlights and embedding; registry; model sets; certificates; the class register including `resolve` (REQ-X2-89); the embedding bake-off on the closed corpus (`36_G2` D11) | CT-016, CT-141…148, CT-305…309 | h | deterministic + an M-class report |
| **S0-I** Index and publication (G1, G3, G4, G5) | one lexical tier in RAM; flat exact int8 vector scan; filter view; manifest, registry, fenced CAS, Δ, checker, self-test, directory; one replica, one shard per tier | CT-066, CT-075, CT-268, CT-297…304, CT-310…319, CT-325…331, CT-356 | e | deterministic |
| **S0-J** Serving (H1–H5) | S0 rules + CPU encoder; executor, read-set binding, deadlines, `PARTIAL_RESULTS`, result cache keyed per ADR-033; RRF k = 60 over lexical + dense; light 50 → heavy 15; hydration, highlights and the usage gate (ai-use; REQ-X2-63, REQ-X2-87 at H5); the Search and Contents APIs | CT-027, CT-029, CT-061, CT-062, CT-065, CT-218, CT-221…234, CT-237…241, CT-244, CT-245, CT-018, CT-088 | a | deterministic + P-class gates |
| **S0-K** Evaluation and operations (K1, K2, K4) | K1 harness v0 (frames over GC-2 as the closed corpus; replay and diff; census checks; slices as monitors; tripwires); online aggregates; SLO registry; dossier; the freshness and suppression canaries; class-A store restore test in CI; the price book as a file and COGS attribution; load-test kit (K1 D13) | CT-340…348, CT-350, CT-352…357, CT-360, CT-372…374 | j | mixed |

- **Walks.** (a) through Search, with the fixture canary sitemap, and later the controlled live canary. (d) part B, the takedown on the Search and Contents enforcement points.
- **Invariants.**
  - The B3 core: INV-1…8, INV-10…13, INV-15…18.
  - The C, D, E, G, H, J, K3 and K4 families owned by S0's rows: INV-20, 21, 24…69, 107…120, 122…126, 146…168, 176…193, minus the region-only clauses deferred to S5.
  - The K1 meta-invariants INV-169…175.

**S1 — Entities (C0; SC-006).** Depends on S0 (and MG-LIVE for person entities).

| WP | Scope | Key CTs |
|---|---|---|
| S1-A Representation and registries (F1; F6 definitions) | types, predicates, views, projection specs; the bitemporal store from day one; KE gate definitions and the label store | CT-166, CT-172, CT-211…217 |
| S1-B Claims and vendor ingest (F2) | FC-1 consumer; identifier and structured-data rules; a grounded small-model extractor through CT-016; vendor file drops with manifests and the shrink guard (GC-4 synthetic deliveries); **basis gate** (no person claims from `bootstrap:*`, REQ-K3-14) | CT-068, CT-167, CT-168, CT-173…180 |
| S1-C Identity (F3) | blocking, rules + EM, decision log, locks, Resolve API; review queue as a CLI; prominent-person review from C0 (ADR-063 §5) | CT-169, CT-181…190 |
| S1-D Truth (F4) | `authority_first`, `accu_vote` with fixed priors, `per_source`; materialised explanations | CT-170, CT-171, CT-191…200 |
| S1-E KE serving (F5) | commit oracle, per-partition watermarks, `t_safe(scope)` (ADR-028), `K = (ts, D)`, KQ IR v1, three-valued semantics, keyset cursor | CT-067, CT-072, CT-201…207, CT-321…324 |
| S1-F Entity surfacing (G5, H1, H5, K3) | the entity-page renderer emitting CT-378 with `support_sources` and `render_deny_epoch`; FC-2; view (d) dedicated indexes; category routing; `entities[]` at `K_R`; the field-level removal filter, with whole-page fallback (REQ-X2-61) | CT-039, CT-069, CT-187, CT-378 |

- **Walks.** (b) up to the entity page, `entities[]` and Contents by id; (d) part A (the correction) through F5.
- **Invariants.** INV-9, INV-14 (first asserted on the KE cursor) and INV-70…106, with ER and truth schedule independence per ADR-022's scopes.

**S2 — Synthesis, Answer and deep tiers (C0; SC-002, SC-003, SC-007).** Depends on S1.

| WP | Scope | Key CTs |
|---|---|---|
| S2-A LLM gateway (the I4 gateway half) | provider adapters (X3-i); model-class routing; reserve, then settle on the budget ledger against J1 leases; **cassette record and replay** (CT-X4-7); the daily canary prompts (REQ-E3-23) | CT-270, CT-271, CT-275 |
| S2-B Shared synthesis engine (I1, H5) | `ContextPack`; synthesize, then verify per statement; Search `outputSchema` + SSE with at most one `stream-reset`; Answer `standard`, `fast`, then `pro` and `research` | CT-028, CT-031, CT-242, CT-246…251 |
| S2-C Deep tiers (H2, H4) | `Expand` + loop policy + `LlmSelect`; pool-then-rerank (ADR-036); the tier is fixed by `type` (ADR-032) | CT-235, CT-236 |
| S2-D Answer evaluation (K1) | grounding, nugget and abstention slices; judge v1 (gating only after HP-6 calibration) | CT-343, CT-346, CT-347 |

- **Walks.** (a) complete (the Answer citation) and (b) complete (lineage reaches both observations).
- **Invariants.** INV-121, INV-127…129, and INV-58 v2 in all three scopes (REQ-X2-81).

**S3 — Agent + Websets (C0; SC-008, SC-009).** Depends on S2.

| WP | Scope | Key CTs |
|---|---|---|
| S3-A Durable job runtime (I4) | one job store and one worker process; the step protocol; two ledgers; gap-free events and replay; the cancel fence (ADR-044); `Idempotency-Key`; the citation index (CT-376) | CT-045, CT-047, CT-272…274, CT-276, CT-277, CT-376 |
| S3-B Agent runs (I2) | **every C0 effort**, `minimal`…`ultra` and `auto` (`max` is C2); the stop ladder; schema compilation; evidence ledger | CT-032, CT-252…259 |
| S3-C Websets core (I3) | the façade over the runtime; web and KE routes (F5 cursor); Resolve keys; the three-stage cascade; verdicts; enrichments; pull events; ceilings (ADR-043) | CT-033, CT-035, CT-260…268, CT-375 |
| S3-D Agentic evaluation (K1 D12) | reference loop + product agent; ≥ 3 seeds per task; per-effort cost–quality; the comparison adapter wired but run only under HP-7 (ADR-062) | CT-259, CT-349 |

- **Walks.** (c) (a Websets cancel with ≥ 30 calls in flight, using a fixture provider with controllable latency); (d) complete (redaction in job outputs); (e1) a single-region embedding-migration rehearsal (dual-write, backfill ≈ 9 GPU-h, gate, cutover, rollback).
- **Invariants.** INV-19, INV-22 and INV-130…142, with INV-14 re-asserted on job and Webset cursors.
- **A reconciliation.** `47_I2` §10 and `48_I3` §10 put high, xhigh and ultra and the KE routes after "v0". Those labels were about **scale**. The surfaces are C0 (SC-B1-08, SC-B1-09), so S3 ships them on one host. See CF-X4-4.

**MG-C0 — the reference build is accepted.**
- Every SC row in SC-001…011 is delivered.
- C0 REQ coverage is 100%: each REQ maps to a merged ticket, or to a deferral with an ADR.
- The harness inventory equals every invariant owned by C0 surfaces.
- Walks (a)–(d) and (e1) pass.
- The latency and determinism thresholds of §5.10 hold, and the ratchet holds on all earlier frames.

**S4 — C1 extensions (SC-012…022).** Depends on MG-C0.
- Monitors (scheduler, single-flight, seen-set; INV-136), signed webhooks (CT-060), Websets imports, scope and exclude, Dynamic Highlights, Find Similar.
- Places: view (c) and geo routing.
- Code context, via I5's catalogue of ≈ 10³ packages and S-QC09 (INV-143…145).
- ZDR with the sink registry and the canary (REQ-X2-04), MCP (45 s hold), SDKs.
- Agent `follow`, `moderation` and `context`.
- Owner push intake (CT-083; ADR-006), leaked-key intake, content-policy escalation.

**S5 — A read region at reference scale (HD-10; SC-025).** Depends on MG-C0. It runs on two ref-sized hosts in two regions (`ref2`).
- Replication stream and replicated cut (CT-154); segment replication (ADR-015).
- Region bundles, with refusal before metering (INV-10).
- The removal quorum, 2 + 2 + witness at small size (ADR-048), with the heartbeat `D_max` proof (REQ-X2-59, 60).
- Region state and FROZEN mode (CT-359; drill K2-1).
- C6 read-region shards with leases; the residency surface.
- **Walk (e2):** home on M_B and the EU on M_A, with releases every Δ (REQ-X1-07, REQ-X2-30…32).

**S6 — C2 extensions (SC-023, 024, 026…030, 037, 038).** Depends on S4 and S5. Snapshot (the version index made public; EU pins, REQ-X2-14), Batch, Connect (with one demo provider), live-feed view (b), release pinning (the pin pool), `numResults` > 100 and MCP OAuth, the `custom` schema, Agent Monitors, `effort: max`.

**S7 — C3 extensions (SC-031…034, SC-036).** Depends on S6. Tenant-private corpora, the HIPAA-like profile (REQ-X2-85), HD-8 write-back as `agent_job`, the OpenAI-compatible façades, and `product` entities on the KE **warm tier** (Q-39(d); REQ-X1-05's C3 fixture). SC-035 stays C3/NG pending B5 and gets no ticket unless ratified.

**S8 — Scale-out, one region (hardening; skeleton until MG-PROD).** It cashes in every hook in §5.5 whose stage is S8:
- vbuckets across nodes and the coordinator;
- multi-shard and multi-replica tiers with hedging, ARS and the limiter;
- object-store segments; the streaming executor; the doorbell broker; S = 64 shards;
- isolated GPU pools with lending;
- sharded job store; stateless gateway nodes with lease brokers;
- KE partition servers; IVF + codes, with the T2 recall floor of 0.90 now binding (REQ-X2-26).

Its target scenario is chosen at MG-PROD: a "mid" scale, or the worksheet's prior column, 10⁹ served.

**S9 — Design-point topology (hardening; skeleton).** Depends on S8 and S5.
- The full design-point topology: 55 shards × 5 replicas, 2 regions, three failure domains for the GPU pools, the drill programme (K2 D12) and the K4 portfolio.
- **Acceptance.** Topology-complete at a sampled scale, the quarterly game day passed, and worksheet v2's lines reproduced by measurement where measurable.

### 5.3 Core vs. extension tiers, and the REQ stage-tag rule

- **Core.** C0 = S0–S3.
- **Extensions.** C1 = S4. C2 = S6, plus SC-025 in S5. C3 = S7.
- **Hardening.** H = S8 and S9. These carry no new surface.
- **Non-goals.** SC-NG1…NG5 get no tickets (REQ-B1-59). The 410 behaviour of removed endpoints is part of SC-010's conventions (CT-055), not a non-goal ticket.

Every normative REQ carries `stage:`. The default comes from its owner row and tier. A REQ overrides it only by stating a stage and a reason.

| Owner rows | Default stage |
|---|---|
| C1–C6, D1–D3, E1–E5, G1–G5, H1–H5 (except `Expand`, `LlmSelect`, `ContextPack`), J1, J2, K1–K4 | S0 |
| F1–F6; the entity renderer (G5, CT-378); entity joins (H5) | S1 |
| I1; the I4 LLM gateway; H2 `Expand`; H4 `LlmSelect`; H5 `ContextPack` | S2 |
| I2, I3, the I4 runtime | S3 |
| any REQ scoped C1; I5 | S4 |
| any REQ about a second region or the removal quorum | S5 (functional); S9 (at scale) |
| any REQ scoped C2 | S6 |
| any REQ scoped C3 | S7 |
| any REQ about a mechanism that exists only with N > 1 nodes, shards, replicas or pools (hedging, ARS, brokers, lending, partition servers) | S8; its **simulation** test is due at the owner's functional stage (D3) |

### 5.4 Stage-label aliases (the plane notes used local labels)

Several plane notes wrote "S1" for a scale step, which collides with B1 D16's "S1 = entities". These aliases are normative for Part XV and the glossary. The notes stay frozen.

| Label in a plane note | Meaning | X4 stage |
|---|---|---|
| "v0", "X4 S0" (`23_D3`, `21_D1`, `39_G5`, `41_H2`, `50_J1`, `51_J2`, `54_K3`, `26_E3`, `40_H1`) | one host, v0 column | S0 (or the owner's functional stage) |
| "X4 S1 'entities'" (`29_F1`, `30_F2`, `31_F3`, `32_F4`, `33_F5`) | B1 D16 S1 | S1 |
| "S2 (X4 stage: synthesis + Answer)" (`46_I1`) | B1 D16 S2 | S2 |
| "X4 S3" (`45_I4`, `47_I2`) | B1 D16 S3 | S3 |
| "S1 (one region, multi-node)" (`41_H2`, `45_I4`, `47_I2`); "S1 (10⁹ served)" (`15_C1`, `16_C2`); "S-scale-out" (`39_G5`); "Mid" (`18_C4`, `19_C5`, `20_C6`); "prior (10⁹)" (`26_E3`, `36_G2`, `37_G3`, `38_G4`); "C0 at scale" (`24_E1`, `25_E2`, `27_E4`, `28_E5`); "C0 build (one region)" (`50_J1`) | scale-out, one region | **S8** |
| "C0 design point", "Design point" | full topology | **S9** (regions: S5 functional) |

### 5.5 Production-hardening hooks per subsystem (Q-2)

**Column key.**
- **Day-one hook:** the seam that exists at S0 in its design-point form.
- **Configured off:** what v0 leaves disabled.
- **Simulation proof:** the DST scenario that runs the off path at N ≥ 2 (D3).
- **Cashed in:** the stage that enables it in production.

Sources are each note's Evolution section.

| Subsystem | Day-one hook (contract unchanged) | Configured off at v0 | Simulation proof (N ≥ 2) | Cashed in |
|---|---|---|---|---|
| C1 frontier | CT-077…081; 4,096-vbucket key space in ids; exact seen-test with named rejections | multi-node registry; push intake; bootstrap priors | two cells on disjoint vbucket ranges, plus a hand-off; no silent URL loss (INV-26) | S4 (push), S8, S9 |
| C2 scheduling | `crawl_class`, `lane_hint`, budget ledger, `miss_reason` | D4 estimator; demand feed; LR1 | budget conservation with floors across classes (INV-28) | S8, S9 |
| C3 politeness | `HostPolicy`, `Verdict`, group-budget lease API (one holder) | AIMD; group service; read-region sub-budgets | two cells contend for a shared-hosting group under fenced leases (INV-165) | S8, S5 |
| C4 fetch | permits with generation `g`; epoch check at the gateway; attempt log | coordinator; resolver tier; IP-budget service | a zombie cell after reassignment is rejected by epoch (INV-31, K2-6 pattern) | S8, S9 |
| C5 render | grant and outcome; Λ_render; fail-closed network | posteriors; zonal cache; interactive pool | render-budget exhaustion; the coupled 429 decrease (REQ-X2-07) | S8 |
| C6 live fetch | flight key; head-admission record; SSRF guard per hop | flight shards; EU shards; DRR | coalescing within a region and never across two simulated regions (REQ-B1-19) | S5, S8 |
| D1–D3 | versioned extractor, metadata and selection definitions; `SelectionVerdict`; tier exclusivity | layout router; template profiles; streaming selection; TrustRank | two concurrent cuts never double-tier a document (INV-17); determinism canary | S8, S9 |
| E1 storage | P-OBS order; catalogue-fenced commit API; retention roots | S = 64; group commit; lifecycle tiering | S = 2 shards with a zombie writer, fenced (INV-12) | S8 |
| E2 dataflow | `artifact_key`; binding condition; CT-134…140 | streaming executor; per-shard authority; impact-plan approvals | replay with duplicates, reordering, missing partitions and worker loss ⇒ the same state (REQ-A6-13) | S8 |
| E3 model plane | CT-016 envelope; model sets; certificates; class register | isolated pools; lending; capacity blocks | two pools with lending; `repair` ≥ 10% protected (REQ-X2-42) | S8, S9 |
| E4 propagation | doorbells, keyed feed, apply-if-newer, `RESYNC_REQUIRED` | broker; leased queues; pressure wiring; replication stream | doorbell loss; consumer restart beyond retention ⇒ RESYNC (INV-61, 62) | S8, S5 |
| E5 migration and removal | migration record states; copy-class registry; PurgeLog | staged gates; tiered bake; batched purge | crash at each migration state; Rule T at 2 and 3 replicas (REQ-X2-31) | S3 (e1), S5 (e2), S8 |
| F1–F5 KE | KQ IR v1; three-valued semantics; `K = (ts, D)`; keyset cursor; bitemporal tables | partition servers; alias and geo services; base + delta; replication | two partitions with their own watermarks; `t_safe` = min over partitions (ADR-028); ER and truth schedule independence (ADR-022) | S8, S9; warm tier S7 |
| G1 lexical | stats-as-weights travelling with the query (REQ-X2-25) | T2 paging; prefixes; daily stats | two shards with a `stats_gen` mismatch ⇒ `BAD_QUERY` | S8 |
| G3 vector | shard RPC CT-312; codebook closure; `AnnRecallReport` (R_idx = 1.0 at exact scan) | IVF + codes; filtered IVF; compaction | IVF on synthetic vectors at two shards; the 0.90 floor alarm path (Q-39(c)) | S8 |
| G4 filters | canonical `FilterSpec`; host-ordered ordinals; exact or bounded counts | inline tags with filtered IVF | property tests for count soundness (INV-158) | S8 |
| G5 publication | manifest; registry; fenced CAS; Δ; checker; self-test; directory | multi-replica; object-store segments; pins; EU replication | three replicas with `h_min` binding; a zombie publisher (K2-6); a lost CAS response | S5, S6, S8 |
| H1 routing | `RouterRelease` artifact behind its gate | multilingual exemplars; filter statistics per tier | routing determinism (INV-107) | S9 |
| H2 runtime | `ExecContext`; read-set binding; deadlines; `PARTIAL_RESULTS`; spans | scatter; hedging; ARS; EU limiter | 47 shard RPCs with tail injection; hedge budget (INV-113); partial results | S8 |
| H3–H5 | fusion, rerank and hydration contracts | weighted RRF; features; the L pool | property test on eligibility and collapse ordering (REQ-X2-49) | S9 |
| I1 | engine and verifier contracts | `pro` and `research` judges; constrained decoding | cassette replay ⇒ a deterministic verifier and citation assembly | S9 |
| I2, I3 | ledgers; stop reasons; events; verdict model | self-hosted verify lanes; recall certification | controller determinism under fake tools (INV-142) | S8, S6 |
| I4 runtime | CT-047; step protocol; two ledgers; cancel fence | sharded job store; broker; per-region stores | worker crash mid-step; cancel with ≥ 30 in flight; billing by commit order (INV-138) | S8, S9 |
| J1 | lease API (single holder) | stateless nodes; limiter shards; real leases | three gateway nodes with leases; overshoot bound (INV-146) | S8, S5 |
| J2 | key lifecycle including `exposed`; content-class field; OpenAPI source | directory replication; organisations and SSO | `exposed` clamp, then revocation at 1 h on the virtual clock (Q-39(b)) | S4, S5, S7 |
| K1 | gate records; activation CAS; frames; judge registry | retained open frames on the pin pool; PPI; top-up | neutral-release simulation: ≥ 90% pass over 1,000 runs (REQ-K1-04) | S8, S9 |
| K2 | coordination API with fencing (1 or 3 voters); spans, stamps, dossier; PITR restore in CI | three AZs; the drill programme | five voters with partitions behind CT-358; restore with the deny set first (INV-178) | S5, S9 |
| K3 | CT-071; deny epoch; basis table; egress register | cross-region quorum; owner console | deny-epoch propagation; fail-closed at `D_max` (INV-4) | S5, S4 |
| K4 | price book as a file; COGS attribution | commitment portfolio | every metered unit attributed (INV-189) | S9 |

### 5.6 Repository layout (D4)

```
contracts/          CT schemas (IDL), error and notice registries, glossary, lane/clock registry, stage registry,
                    invariant mirror; generators → bindings per language (X3-a). Owner: S0-A; changes need the CT owner.
libs/core/          ids and hashes, clocks (named), read-set token, fencing client, budget client, telemetry, sans-I/O
                    runtime interfaces (time, rng, net, disk, scheduler)
libs/sim/           deterministic simulation harness, fault menu, scenario catalogue (CT-X4-4), minimal-trace store
planes/acquisition/{frontier,scheduler,politeness,fetch,render,livefetch}        C1…C6
planes/observation/                                                             E1
planes/dataflow/{registry,planner,propagation,migration}                        E2, E4, E5
planes/processing/{extraction,metadata,selection}                               D1…D3
planes/models/{gateway,registry,runtimes}                                       E3 (+ G2 definitions)
planes/index/{lexical,vector,filter,publish,render-entity}                      G1, G3, G4, G5
planes/ke/{schema,claims,identity,truth,serving}                                F1…F5
planes/serving/{route,runtime,fuse,rerank,hydrate}                              H1…H5
planes/agentic/{llm-gateway,runtime,answer,agent,websets,code}                  I4, I1, I2, I3, I5
planes/shell/{gateway,tenancy}                                                  J1, J2
planes/policy/{removal,egress,terms}                                            K3
eval/{runner,frames,judges,stats,suites,ke-defs}                                K1 (+ F6 definitions)
ops/{slo,alerts,dossier,drills,cost}                                            K2, K4
fixtures/{web-gen,vendor-gen,manifests,cassettes}                               GC-0, GC-4 generators; GC-1…7 manifests
deploy/profiles/{sim,dev,ref,ref2,scale}                                        CT-X4-8 (X3-k)
tools/{lints,corpus-sampler,codegen,loadgen}
docs/               spec (spec_src/ + built), adr/, tickets/, build/ (build-memory committed layout), research/, design/
```

**Rules.**
- A plane may import `contracts/` and `libs/` only, never another plane's internals. Cross-plane calls go through generated clients of declared CTs. This is enforced by a dependency lint.
- An owner map (CODEOWNERS-style) assigns each directory to its ledger row, so a ticket's file set predicts its reviewer and its gap-analysis scope.

### 5.7 The test pyramid

| Level | Size (F3) | What it is | What it asserts | Budget (PROPOSED) |
|---|---|---|---|---|
| **L0 static** | — | schema and IDL compatibility; ownership and ADR-citation lints (REQ-X2-77, 78); glossary; tier order; stage tags; egress register; copy-class static check (REQ-X2-62); HD-9 artifact class (REQ-X2-69); dependency lint; `capacity.py --check` | structural invariants of the spec and code | every PR, ≤ 2 min |
| **L1 unit + property** | small | pure functions and state machines as rule machines (F6): normaliser test vectors (CT-081), robots against RFC 9309 vectors and ADR-003's three fixtures, Simhash, fusion, filters, budgets, the freshness table's 19 rows, the job, key and migration state machines | per-function invariants; permutation, duplicate and plan independence | ≈ 70% of tests by count |
| **L2 contract** | small | consumer-driven expectations per cross-plane CT, verified in the producer's CI (F4); OpenAPI conformance for `compat` and `extended` | wire compatibility (INV-18); envelope and error registry | every CT with two planes |
| **L3 simulation (DST)** | small (one process, virtual clock) | real component code, N ≥ 2 instances, seeded scheduler, fault menu (crash, pause, partition, reorder, duplicate, delay, disk full, bounded clock skew) | schedule independence (REQ-A6-13, scoped per ADR-022); no resurrection after a tombstone or suppression (REQ-B3-33); fenced monotone publication (INV-12); exactly-once effects (INV-16); one read set per request (INV-11); budget conservation; the hook proofs (§5.5) | PR: ≈ 200 seeds per family; nightly ≥ 10⁴ seed-runs; gate ≥ 10⁵ |
| **L4 hermetic integration** | medium | the `dev` profile on one machine: real storage, coordination and model runtimes, fixture web, cassettes | component interplay on real dependencies; restore and purge paths | ≈ 15% of tests |
| **L5 golden walks** | large | X1 walks (a)–(e) as scripts over GC-0, GC-1, GC-4 and GC-7, asserting CT-156 stamps per hop and lane targets; on failure, the dossier's first blocking stage (CT-355) | the composition (REQ-X1-01) | PR: the walks available at the stage, on micro data; stage gates: full |
| **L6 evaluation** | large | K1 frames, replay, diff, census, tripwires, judged slices, certificates, recall reports | quality and the label-free component instruments | nightly; on activation; at stage gates |
| **L7 load, stress, drills** | large | K1 D13 load at the v0 mix; stress to breakage (F8); K2 drills on `ref` and `ref2` | SLO targets; degradation is declared, never silent (INV-8, INV-112) | stage gates; weekly once on `ref` |

- **Mix.** The mix is ≈ 80/15/5 by count (L0–L3 / L4 / L5–L7; F3).
- **Push-down rule.** A failure found at L4–L7 with no lower-level failure produces a lower-level test before the fix merges (F4).
- **Flakiness.** L1–L3 tests are deterministic by construction. Elsewhere a test above a 0.15% flake rate is quarantined with an owner and a deadline, **except** invariant, census and walk tests: a flaky invariant test is treated as a system bug and blocks.

### 5.8 The invariant harness (owned by X4: REQ-A6-13, REQ-B3-33, REQ-X2-80, ADR-022)

**Properties asserted** (DI-096, DI-142, DI-204):
1. **Schedule independence.** Replaying the same authoritative inputs under duplicates, reordering, delays, missing partitions, schema changes and worker failure yields the same final semantic state.
   - This holds unscoped for claims and every derivation.
   - For ER and truth tables it holds with ADR-022's scoped clauses (i)–(iii), which are asserted separately.
2. **No stale overwrite, no resurrection** after a tombstone or a suppression, under replay **and restore** (REQ-B3-33; INV-178: the deny set is applied first).
3. **Reproducible artifacts.** The same `artifact_key` gives the same bytes. This is checked by recomputing a sample of cached artifacts on every PR (the "cache audit", D6).
4. **Consistent read-set reads.** One release per trace (DI-204; INV-11), with `h_min` binding under replica loss (REQ-X2-48).
5. **The operational correctness list (DI-142):**
   - promotion with one backend unready;
   - cursor reuse after compaction (`VERSION_EXPIRED`, INV-14);
   - an abandoned shared dependency;
   - worker failure after a paid request (the hold stays until it is reconciled; INV-139);
   - tenant budget exhaustion under concurrency (two $1 reservations against $1).

**Inventory.** CT-X4-5 maps every unmerged invariant (INV-1…INV-193 except INV-140 and INV-182, plus INV-X4-a…g) to at least one mechanism and level. At each gate, the inventory must cover every invariant whose owner stage is reached. At MG-C0 it covers all invariants owned by C0 surfaces (REQ-X2-80 as an invariant: INV-X4-g).

### 5.9 Golden corpora and the S0 corpus (Q-15, D7, D8)

| Id | Corpus | Size (PROPOSED) | Source and basis | Used by |
|---|---|---|---|---|
| **GC-0** fixture web | ≈ 200 synthetic hosts, ≈ 5×10³ pages; robots variants (ADR-003's three precedence fixtures, `suspect`, 5xx, unreachable), redirects, 429/503, challenge and `402`, render-required pages, an empty shell after render, gzip vs. identity, `noindex`, `ai-use`, near-duplicates and mirrors, versioned docs, news sitemaps, PDFs, multilingual, an entity-host outlink | generated from a seed; served by the fixture server under the virtual or wall clock | own (synthetic) | L1–L5; every REQ acceptance that names a fixture (CT-X4-3 lint) |
| **GC-1** micro | ≈ 10⁴ docs: GC-0 plus a locator subset of GC-2; ≈ 1,000 queries (synthetic from topic templates, plus fixture queries) | manifest only | `bootstrap:<terms_id>` / own | PR replay frames; PR walks |
| **GC-2** bootstrap | 5×10⁶ docs; host-clustered hash sample of CC-MAIN-2026-47 (`subset = 'warc'`, salted hash on `url_host_registered_domain`, ≤ 100 pages per domain, ≈ 10⁵ domains), plus each sampled host's `robotstxt` and `crawldiagnostics` records | ≈ 220 GB WARC (E5) | `bootstrap:<terms_id>` (`no_pii_harvest`) | `ref`; K1 closed-corpus frames at v0 (the whole index); load tests |
| **GC-3** public benchmarks | BEIR SciFact + NFCorpus (PR tier); SCIDOCS, ArguAna, FiQA and the K1 D4 (a) list (nightly) | ≈ 8.6K docs / ≈ 620 queries (PR) | per-dataset terms (HP-8) | tripwires (D9) in an eval-only index |
| **GC-4** KE golden | synthetic vendor deliveries (fictional companies, including walk (b)'s), synthetic person pages on canary hosts, F6 known-positive suites (CT-216) from eval-partition statements | ≈ 10⁴ entities (`entities` v0) | own (synthetic); `vendor:<synthetic>` | S1 gates; F6 |
| **GC-5** agentic | I2's ≈ 20 real-usage tasks (`47_I2` v0); Websets criteria sets; public agentic suites at pinned revisions (nightly) | — | own / public | S3 gates (agentic) |
| **GC-6** code | ≈ 10³-package catalogue and S-QC09 (`49_I5` v0) | — | registry metadata | S4 |
| **GC-7** walk fixtures | scenario scripts for X1 (a)–(e) over GC-0, GC-1, GC-4 and the canary hosts | — | own | L5 |

**The Q-15 recommendation: both, on a fixture web (D8).**
- **Bootstrap sample.** GC-2 gives a reproducible, realistic, structurally intact web (whole sites, so templates, near-duplicates and internal links survive) for S0's index, serving and evaluation work.
- **Live crawl, and what only it can do.** The live polite crawl of ≤ 10⁴ approved hosts, a subset of GC-2's hosts plus operator-owned canary hosts, exercises the things a static archive cannot:
  - live acquisition, politeness against real servers and rendering;
  - the freshness lanes (LD2, L1i on real hosts);
  - Contents live fetch under the user-fetch identity;
  - own-crawl observations, the only legal source of person claims besides vendors (F2).
- **Refresh scope.** Bootstrap URLs register in the frontier as crawl class `bootstrap`. The live crawl refreshes them only on seed hosts. Every other bootstrap document counts an INV-29 miss with reason `bootstrap_out_of_scope` (a CT-087 enum addition; CF-X4-5), so the invariant stays honest without crawling millions of hosts.

### 5.10 The evaluation harness as a CI gate (D6, D9)

| Tier | Trigger | Budget (PROPOSED) | Runs | Gates |
|---|---|---|---|---|
| **T-PR** | every PR | ≤ 20 min wall; no GPU; no egress except the artifact cache | L0–L4 at PR scope; DST smoke; the stage's walks on GC-1; **determinism canary**; **replay diff vs. the base** on GC-1 and GC-3-PR frames; cache audit; census checks | **merge** |
| **T-NIGHTLY** | merge to main; nightly | ≤ 6 h; one GPU runner | DST ≥ 10⁴ seed-runs; GC-2 incremental rebuild and frames; K1 nightly audits (CT-308 certificates, CT-314 recall, the lexical pruning identity); judged monitors under budget; cassette refresh; restore and canary purge; live canaries after MG-LIVE | a red main triggers a revert |
| **T-ACTIVATE** | artifact registration (CT-344) | K1 SLAs: N minutes; P ≤ 2 h; X ≤ 24 h; M and A ≤ 48 h | the K1 gate runner for the artifact's class | **activation CAS** (REQ-K1-01, REQ-X2-72) |
| **T-STAGE** | MG-* | ≤ 48 h plus a human readout | everything above at stage scope; load (K1 D13); drills; the ratchet; REQ coverage | the next stage |

**The merge rule (INV-X4-b).**
1. The determinism canary (the base replayed twice) must show an empty diff.
2. The PR's replay diff on frozen PR frames must classify every changed list.
   - `identical` passes.
   - Any change accompanied by a version bump of the producing definition, policy or runtime (INV-2's digest; RouterRelease, FusionPolicy or RerankPolicy digests; CT-143) passes as **dark**: registered, not activated.
   - Anything else is `unexplained` and blocks.
3. The cache audit recomputes a seeded sample of cached derived artifacts. A byte mismatch under an unchanged key is an unversioned change and blocks.

**The activation rule.** Only T-ACTIVATE flips a registry pointer. CI's promote job is a client of the activation CAS, and it needs a PASS gate record or an unexpired waiver (`34_F6` D10.9; REQ-K1-34).

**Tripwires and monitors at v0 (D9).**
- **What blocks.** Census checks (REQ-K1-05) and the determinism canary, and on GC-3 a paired per-query non-inferiority bound on human-qrel nDCG@10 (δ = 2 points, one-sided 95%; PROPOSED). Unjudged top-k pairs are filled from the judgment cache, or the run is left unscored (REQ-K1-10). A PR never calls a judge: it uses cache hits only, and a new pair waits for nightly.
- **What only reports.** Judge-based slices are reported as monitors until HP-6's labels calibrate a judge (REQ-K1-15) and each slice reaches min_n.

**The ratchet.** Every stage gate replays all earlier stages' frozen frames and walks. Any earlier gated or tripwire slice below its recorded bound blocks (INV-X4-e).

**MG-S0 thresholds (pre-registered; the spec values are quoted from Y2 §6.3 and the REQs named).**
1. `compat` conformance for Search (`lite`, `auto`) and Contents is 100%.
2. Walk (a) through Search on GC-1 with a fixture canary: CT-156 stamps at every hop, and L1i ≤ 300 s p50 and ≤ 1,800 s p99 in wall-clock mode (`slo_l1_*`).
3. Walk (d), the takedown: RM1 p99 ≤ 15 min at the Search and Contents enforcement points, with the suppression canary passing at each one.
4. Load on `ref` at 5 req/s mean and 15 peak, with the v0 mix, server-side, salted:
   - `lite`: p50 ≤ 200 ms and p99 ≤ 600 ms;
   - `auto`: p50 ≤ 1.0 s and p99 ≤ 2.5 s;
   - Contents cached (≤ 10 URLs): p50 ≤ 150 ms and p99 ≤ 600 ms.
5. DST: ≥ 10⁵ seed-runs over S0's scenario families with zero invariant violations, and the inventory covering S0's invariants.
6. The determinism canary is empty, and census violations are zero on the GC-0, GC-1 and GC-2 frames.
7. The class-A restore test and the canary purge pass.
8. The first gate record exists as the **baseline**, with monitors and CIs, the tripwire baselines, and the D14 priority-1 reports that need only S0 (OQ-055 hybrid gain per class; reranker input; the embedding bake-off).
9. Every metered unit on the load-test day is attributed (INV-189).

**MG-C0 thresholds.**
- MG-S0's items 1 and 4–9, re-run with the ratchet.
- Walks (a)–(d) complete, and (e1).
- Answer: p50 ≤ 2 s and p99 ≤ 6 s with TTFT ≤ 1.2 s p50 (`slo_answer_*`), reported with provider latency separated.
- Deep-lite p50 ≤ 4 s and deep p50 ≤ 10 s, with `PARTIAL_RESULTS` at the deadline.
- Job invariants INV-138, 139 and 142 hold under DST; agentic reports for every effort (REQ-K1-27, 28).
- C0 REQ coverage is 100%, and the harness inventory is complete for C0.

### 5.11 The local development environment (D10)

| Profile | Purpose | Envelope (PROPOSED) | Data | Models | LLM | Egress (CT-365) |
|---|---|---|---|---|---|---|
| `sim` | L1–L3 | one process | generated | hash-based stub encoders | cassettes | none |
| `dev` | features; T-PR | one machine, ≤ 16 GB RAM, no GPU | GC-0, GC-1, GC-3-PR, GC-4 | a CPU runtime only if certified against the reference runtime (CT-308), otherwise the artifact cache | cassettes; record mode needs a key under HP-5 and the `ci` budget | fixture web only |
| `ref` | the v0 reference build | worksheet v0 column on one host + one small GPU | GC-2; the live crawl after MG-LIVE | GPU runtimes | provider, under a budget cap | fixture web + registered live egress |
| `ref2` | S5 | two `ref`-like hosts in two regions | as `ref` | as `ref` | as `ref` | as `ref`, region-confined |
| `scale` | S8, S9 | X3-k deploy target | as chosen at MG-PROD | pools | pools | registered |

- **Bring-up.** One command brings up `dev` from a clean checkout, with pinned toolchains and hermetic actions (F7). The artifact cache is keyed by `artifact_key`, so a fresh machine downloads derived columns instead of recomputing them.
- **Secrets.** Secrets come only from the custody register (CT-367). Cassettes are scrubbed of keys and tenant text (INV-K1-e).

### 5.12 Shaping for decompose-spec

**What Part XV hands the decomposer** (it cites the spec; it never restates it):
1. **Phases = stages** (S0…S9), with WPs as suggested ticket groups. Rounds: Round 1 = S0–S3 + MG-C0; Round 2 = S4–S7; Round 3 = S8–S9, as `Kind: skeleton` tickets behind MG-PROD (BM-TICKET-03).
2. **Shared-decision owners.** S0-A owns every id, hash, clock, envelope, glossary term and runtime interface, and every later ticket consumes them. Each plane's first ticket owns that plane's internal conventions. A ticket that needs a new shared symbol amends `contracts/` in its own PR and cites the CT owner.
3. **Human prerequisites** (become `HUMAN-H<k>`; owner: the operator):
   - **HP-1** the ref host with one small GPU, object storage, CI runners and one GPU runner (S0);
   - **HP-2** the CC terms entry in CT-370 (S0-D);
   - **HP-3** the crawler identity: token, public identity and opt-out page, monitored abuse contact, published ranges with reverse DNS (MG-LIVE);
   - **HP-4** an approved seed list of ≤ 10⁴ hosts, and operator-owned canary hosts (MG-LIVE);
   - **HP-5** LLM provider accounts and a spend cap (S2-A);
   - **HP-6** label capacity for v0 census slices and the first judge calibration (S0-K and later; ADR-063);
   - **HP-7** the Q-12 grant for the comparison adapter (optional; ADR-062);
   - **HP-8** benchmark terms checks (S0-K);
   - **HP-9** a real vendor dataset (optional; synthetic by default);
   - **HP-10** a second host in another region (S5);
   - **HP-11** infrastructure budget and approval for Round 3 (MG-PROD).
4. **Milestone gates** (become `GATE-G<k>`): MG-LIVE, MG-S0, MG-S1, MG-S2, MG-C0, MG-S4, MG-S5, MG-S6, MG-S7, MG-PROD, MG-S8, MG-S9. Thresholds are quoted verbatim from Part XV, recorded before the stage starts, and never answered by the decomposition.
5. **Acceptance classes.** Each WP is deterministic, agentic or mixed (§5.2). Agentic and mixed tickets name their benchmark fixtures, which S0-A and S0-K create **at SETUP**: GC-1, GC-3-PR and the frozen frames.
6. **Cross-cutting invariants for the manifest:**
   - INV-1…18;
   - INV-X4-a…g;
   - REQ-B1-59 (tier order; no NG tickets);
   - Q-7 (only X3's technologies);
   - Q-37 (no third-party content, secrets or local paths);
   - HD-9 (no training).
7. **Out of scope:**
   - SC-NG1…NG5;
   - model training and fine-tuning;
   - a consumer UI and ads;
   - billing beyond the metering boundary;
   - labelling staffing and UI (ADR-063);
   - procuring design-point capacity (a business action, HP-11);
   - Exa-internal mechanisms (Q-5);
   - personal data (Q-10).
8. **Recommended parameters:**
   - `build_name: exa-clone` (Q-17);
   - `dispatch_target: subagent` (a hard ceiling; the spec is 0.5–1 MB, so a ticket may load only its slice);
   - `granularity: balanced`;
   - `tail: full`, because REC rows read live state such as BACKLOG and integration;
   - `sequence_prefix: true`;
   - `tickets_dir: docs/tickets` (committed mode);
   - `req_id_pattern: REQ-[A-Z][A-Z0-9]*[a-z]?(-[A-Za-z]+)?-[0-9]+`. It covers REQ-B1-59, REQ-X1a-02 and REQ-X2-26, and the ladder's own REQ-X4-nn.
9. **Size (E5).** S0 ≈ 45–60, S1 ≈ 18–25, S2 ≈ 8–12, S3 ≈ 12–18, S4 ≈ 14–20, S5 ≈ 6–10, S6 ≈ 12–18, S7 ≈ 6–10, S8 ≈ 25–35, S9 ≈ 15–25 tickets. The plan is revisable at run time (orchestrate-build may split or merge).
10. **Removed (Q-43(b)).**

---

## 6. Decisions

### D1 — C0 is staged S0 → S1 → S2 → S3; after MG-C0 the ladder forks into an extension track and a hardening track

**Decision.**
- **C0.** C0 follows B1 D16's internal order (ratified at G1, Q-38 C1). Contents and highlights join S0, because Search hydrates through them.
- **Extension track.** S4 C1 ∥ S5 read region → S6 C2 → S7 C3.
- **Hardening track.** S8 scale-out → S9 design point.
- **Deep tiers.** SC-B1-02 is placed in S2 per ADR-032.

**Options considered:**
- (a) the ledger row's example: S1 contents and highlights, S2 knowledge;
- (b) one linear ladder through C3, then scale;
- (c) scale-out right after S0;
- (d) the two-track fork (chosen).

**Why not the others:**
- (a) contradicts the ratified Q-38 C1, and splits Search from its own hydration.
- (b) makes C1 product work wait for nothing, and delays region correctness (INV-10, the removal quorum) behind C2 features that themselves need the region.
- (c) spends production money before the reference build has proven the contracts, the opposite of DI-036's "practical first version, then specialise on measured bottlenecks".

**Invariant:** The tier graph is acyclic (REQ-B1-59), and every stage's dependencies are earlier stages (CT-X4-1 lint).
**Failure mode:** S0 is too large. *Mitigation:* 11 WPs with an S0-A foundation that owns shared decisions. MG-LIVE splits off the riskiest real-world action, and decompose-spec may split any WP.
**Evidence class:** E5 on `11_B1` D16, ADR-032 and DI-036.

### D2 — Stage ids are global, and the plane notes' local stage labels resolve through one alias table

**Decision.** S0–S9 are the only stage ids, and §5.4 maps every local label. The glossary gains "stage", and REQ-X2-75's homonym lint gains "S1" (bare "S1" in normative text must be the X4 stage).
**Options considered:**
- (a) renumber the scale steps as S4, S5 per the ledger's example;
- (b) separate namespaces for function and scale (chosen: S8 and S9 are hardening stages);
- (c) leave the labels as written.

**Why not the others:**
- (a) collides with the C1–C3 extension stages.
- (c) lets "S1" mean three things (entities, 10⁹ served, multi-node), which is exactly the homonym class ADR-066 forbids.

**Invariant:** INV-X4-a, applied to vocabulary: one name, one meaning.
**Failure mode:** a REQ tagged "S1" in the old scale sense lands in the entity stage. *Mitigation:* the stage-tag lint rejects a REQ whose owner is a scale mechanism tagged S1–S3 without an override reason.
**Evidence class:** E5.

### D3 — A production-hardening hook is a design-point contract plus a configured-off path plus a nightly N ≥ 2 simulation

**Decision.** Every row of §5.5 meets all three conditions. A hook without a simulation scenario fails the hook-register lint (INV-X4-c).
**Options considered:**
- (a) interfaces only ("we can add sharding later");
- (b) build the multi-node paths at S0 and run them for real;
- (c) contract + flag + simulation (chosen).

**Why not the others:**
- (a) produces hooks that rot: unexercised code paths and hidden single-node assumptions. Q-2's "a later round adds rather than rewrites" is then false.
- (b) costs production infrastructure before MG-PROD and slows S0.
- (c) is cheap, because DST is a small test (F3, F5), and it keeps the scale paths honest. FoundationDB's experience is the strongest public evidence for the technique (F5).

**Invariant:** INV-X4-c. Hooks also underwrite INV-12 (fencing), INV-11 (binding) and INV-16 (exactly-once), all asserted at N ≥ 2 before any production scale exists.
**Failure mode:** the simulation diverges from real behaviour (simulated network semantics too kind). *Mitigation:* the fault menu is calibrated against L4 integration runs on real dependencies, and the S8 skeleton tickets each carry "real-run parity with sim scenario X" as an acceptance criterion.
**Evidence class:** E4 (F5, F3) + E5.

### D4 — One repository, contracts first, one version of every dependency

**Decision.**
- **Location.** The build lives in this repository beside the spec, ADRs and build memory (§5.6). `contracts/` is the single source of CT schemas with generated bindings, and planes talk only through them. One version of each third-party dependency, hermetic builds (F7).
- **Which tools.** X3-a/b/k pick the tools.

**Options considered:**
- (a) one repository per plane;
- (b) a separate code repository from the spec;
- (c) one repository (chosen).

**Why not the others:**
- (a) multiplies version choices, which is what the one-version rule exists to prevent (F7), and turns every cross-plane change into a multi-repo dance. decompose-spec also treats other repositories as out-of-chain.
- (b) separates tickets from the spec and ADRs they cite, and doubles the public-readiness scrub (Q-40). The F7 caveat, that a monorepo fits when secrecy, legal and security needs match, holds here: one owner, one licence decision.

**Invariant:** INV-X4-a (contract-first: no cross-plane interface outside `contracts/`).
**Failure mode:** `contracts/` becomes a merge-conflict hotspot. *Mitigation:* CT owners review only their rows, schema changes are additive by default (INV-18), and S0-A front-loads the shared types.
**Evidence class:** E4 (F7) + E5.

### D5 — The test pyramid is classified by resources, and deterministic simulation carries the invariants

**Decision.** Adopt L0–L7 (§5.7) at an ≈ 80/15/5 mix by count, with a flake budget of 0.15% and no quarantine for invariant, census or walk tests. Core code is sans-I/O so the simulator can host it (REQ-X4-07).
**Options considered:**
- (a) an integration- and e2e-heavy suite (the "ice cream cone");
- (b) unit tests plus a few e2e tests;
- (c) unit + contract + DST + a thin top (chosen).

**Why not the others:**
- (a) is slow and flaky, and it localises failures poorly (F3, F4).
- (b) cannot see interleavings: most program invariants (INV-2, 11, 12, 13, 16, 138) fail only under particular orderings or faults, which unit tests never generate.

**Invariant:** Every INV has a lowest-level assertion (INV-X4-g). The push-down rule (F4) keeps that true as bugs are found.
**Failure mode:** sans-I/O is violated by a convenience call to wall time or a thread pool, so the simulation silently stops covering that code. *Mitigation:* an L0 lint bans direct time, randomness, socket and thread APIs in `planes/*/core`. The DST harness also fails a run that observes an uninjected effect.
**Evidence class:** E4 (F3–F6) + E5.

### D6 — Merge is gated by determinism; activation is gated by evaluation

**Decision.** §5.10's merge rule (canary, replay diff, cache audit) and activation rule (the K1 class gate via the activation CAS). A behaviour change must be a version bump, and a version bump merges dark.
**Options considered:**
- (a) run K1 slice gates on every PR;
- (b) no quality gate in CI, evaluation only before releases;
- (c) the determinism/activation split (chosen).

**Why not the others:**
- (a) is unpowered at PR scale (K1 D7's multiplicity arithmetic: 25 slices at 80% power pass a neutral release 0.4% of the time). It is slow, because M- and A-class gates take ≤ 48 h, and judge calls make it nondeterministic.
- (b) lets unversioned behaviour drift in through "refactors", which breaks INV-2's caching (a stale artifact under an unchanged key) and makes every later gate's attribution wrong.

**Invariant:** INV-X4-b (no unversioned behaviour change); INV-2, INV-3, INV-12, INV-169 (kind-matched gate class).
**Failure mode:** a legitimately nondeterministic component (an external LLM) makes replays differ. *Mitigation:* such calls go through cassettes keyed on CT-270 digests, and a generative stage's own outputs are excluded from identity diffs ("generative stages promise nothing", `11_B1` D9). Its deterministic downstream (the verifier and citation assembly) is still diffed.
**Evidence class:** E5 on `52_K1` D2, D7, D10 and F8.

### D7 — Golden corpora are layered, addressed by manifest, and never committed

**Decision.** GC-0…GC-7 (§5.9). Third-party content is referenced by locator and digest (CT-X4-2) and materialised by a fetch tool. Only synthetic fixtures, generators, manifests and scrubbed cassettes are committed. Every manifest carries `acquisition_basis` and `terms_id`.
**Options considered:**
- (a) commit a small real-page corpus for convenience;
- (b) keep everything in an external bucket with no manifests;
- (c) manifests plus generators (chosen).

**Why not the others:**
- (a) puts third-party copyrighted bytes into a repository that may go public, against Q-37 and Q-40.
- (b) is unreproducible: the bytes behind a frame could change silently.

**Invariant:** INV-X4-d. Also INV-5: frames trace to digests.
**Failure mode:** the upstream archive moves or withdraws records. *Mitigation:* the digest check fails loudly, the materialised cache is retained as a retention root (CT-132), and a re-sample under a new salt is a new manifest version with a new gate baseline.
**Evidence class:** E4 (F1) + E5.

### D8 — Q-15: both, an open-crawl sample plus a bounded live polite crawl, on top of the fixture web, with the live crawl behind MG-LIVE

**Decision.** §5.9. GC-2 is CC-MAIN-2026-47: a host-clustered salted-hash sample of ≈ 5×10⁶ docs, ≤ 100 per registered domain, with its `robotstxt` and `crawldiagnostics` records. The live crawl:
- covers ≤ 10⁴ approved seed hosts plus canary hosts;
- runs at ≤ `attempts_per_day` (v0) = 321,429/day, with r₀ = 1/s and one outstanding request per host;
- starts only when **MG-LIVE** passes:
  - the politeness conformance suite (ADR-003 precedence fixtures per REQ-X2-05; fail-closed robots INV-166; the 429/503 reflex; SSRF and redirect-hop checks; `challenge` and `402` mapping per REQ-X2-06);
  - a tested kill switch;
  - an egress-register lint;
  - HP-3 and HP-4 complete.

**Options considered:**
- (a) the open-crawl sample only;
- (b) the live crawl only;
- (c) both (chosen);
- (d) a cleaned derivative dataset of extracted text.

**Why not the others:**
- (a) cannot test live acquisition, freshness lanes, live fetch or rendering against current pages, and cannot feed person entities (F2; REQ-K3-14).
- (b) is unreproducible. At v0 rates it needs ≈ 19 days to reach 5×10⁶ docs (`sweep_days` v0 = 19.4). Covering a realistic host breadth means touching far more hosts than an approved seed set, and every test run depends on the live web.
- (d) discards the HTTP headers, raw HTML and diagnostics that C3, D1, D2 and D3 need.

**Invariant:** INV-165 (politeness bound), INV-166, INV-183 (registered egress only), INV-29 (misses counted with a reason), INV-X4-f (non-live profiles reach only the fixture web).
**Failure mode:**
- **A site owner complains about the live crawl.** *Mitigation:* the published identity and opt-out page, the robots token honoured per ADR-003, a host-level kill switch, and the seed set kept small and operator-approved.
- **The bootstrap sample's skew misleads quality numbers.** *Mitigation:* frames are labelled with their population (INV-K1-c), and Q-31's gap is not claimed from GC-2 alone.

**Evidence class:** E4 (F1, F2) + E5.

### D9 — At v0, quality gates are census checks, determinism and public-qrel tripwires; judged slices are monitors until powered; and stages ratchet

**Decision.** §5.10. The first gate record at MG-S0 is the baseline. Every later gate replays earlier frames (INV-X4-e). Judged slices start gating when a judge is calibrated (HP-6; REQ-K1-15) and the slice reaches min_n (`52_K1` D4.5).
**Options considered:**
- (a) gate on judged slices from S0;
- (b) no quality gating until production;
- (c) tripwires + census + ratchet (chosen).

**Why not the others:**
- (a) gates on uncalibrated predictions, which K1 forbids (INV-101). It would block on noise at ≈ 200 queries per slice.
- (b) lets each stage silently degrade earlier stages' retrieval. S1's entity joins and S2's packs both touch the ranking path.

**Invariant:** INV-171…175; INV-X4-e.
**Failure mode:** tripwire overfitting, where tuning to BEIR moves agent-traffic quality the wrong way. *Mitigation:* tripwires block only regressions and never justify an activation. Tuning reads the `dev` partition only (REQ-K1-20).
**Evidence class:** E4 (F9) + E5 on `52_K1` D4, D6 and D7.

### D10 — Local development is profile-based and hermetic; models run from a certified runtime or the artifact cache; LLMs from cassettes

**Decision.** §5.11. A CPU runtime may stand in for the GPU runtime in `dev` or CI only with an `EquivalenceCertificate` (CT-308; cos p01 and top-k overlap per `36_G2` D8). Otherwise derived artifacts come from the shared cache keyed by `artifact_key`.
**Options considered:**
- (a) stub models everywhere in dev;
- (b) a GPU required for development;
- (c) certified CPU runtime or cache (chosen).

**Why not the others:**
- (a) makes every dev and PR ranking test meaningless for quality diffs.
- (b) excludes most contributors and CI runners.

**Invariant:** INV-58 v2 (no silent model substitution: an uncertified runtime is refused); INV-2.
**Failure mode:** cache poisoning by a nondeterministic producer. *Mitigation:* the cache audit (§5.10) and the determinism canary.
**Evidence class:** E5 on `26_E3` and `52_K1` D2 (N class).

### D11 — Round 3 (S8, S9) is specified fully but emitted as skeleton tickets behind the operator's MG-PROD

**Decision.**
- **Skeletons.** S8 and S9 tickets carry their scope line, spec sections and REQ coverage only (BM-TICKET-03), plus the hook-register rows they cash in.
- **MG-PROD** records the operator's go/no-go, the target scenario (a "mid" scale or the prior 10⁹) and the budget (HP-11).

**Options considered:**
- (a) full execute-grade tickets now;
- (b) omit scale from Part XV;
- (c) skeletons behind a gate (chosen).

**Why not the others:**
- (a) writes contracts against an unknown target scale and an unchosen deploy substrate (X3-k), and would pre-answer a business gate.
- (b) breaks Q-2's "expandable into production" promise and G4's "every subsystem has … hardening hooks".

**Invariant:** INV-X4-c (every hook already has a simulation proof, so a skeleton never introduces an untested seam).
**Failure mode:** skeletons rot as the code evolves. *Mitigation:* the hook register lint runs on every PR, and an S8 ticket body is written in `mode=extend` from the then-current code.
**Evidence class:** E5.

### D12 — The decompose-spec parameters and rounds

**Decision.** §5.12, items 1–10.
**Options considered:** `dispatch_target: headless` (softer ceiling) vs. `subagent` (chosen); `tail: minimal` vs. `full` (chosen).
**Why not the others:**
- `headless` would allow larger tickets that compact, which trades gap-analysis fidelity for fewer tickets. On a 0.5–1 MB spec, the subagent ceiling's discipline (load one slice) is the safer default.
- `minimal` lacks the REC rows (backlog, spec reconciliation, integration plan) that a ten-stage, three-round build needs between rounds.

**Invariant:** REQ-B1-59; every in-scope REQ maps to exactly one ticket or a deferral.
**Failure mode:** the C0 ticket count exceeds the operator's appetite. *Mitigation:* `granularity: coarse` for S0-F and S0-G (many small adapters), never for S0-A (shared decisions).
**Evidence class:** E5 on the decompose-spec skill (read 2026-11-30).

---

## 7. Trade-offs and alternatives (by mechanism)

| Concern | Chosen | Alternatives (mechanism) | Switch when | Exa |
|---|---|---|---|---|
| First build | C0 on one host (v0 column) | cloud-native from day one | never for the reference build; S8 does it | **UNKNOWN** (no disclosure of how Exa staged its build) |
| Scale-path testing | DST at N ≥ 2 | multi-node staging clusters only; formal models only | a protocol needs liveness proofs beyond simulation (add a model check for that protocol only) | **UNKNOWN** |
| Repository | one repo, contracts-first | per-plane repos; a separate code repo | a plane needs a different access or licence policy (F7) | **UNKNOWN** |
| Quality in CI | determinism at merge, evaluation at activation | per-PR judged slices; release-only evaluation | judge cost and variance fall enough to power PR-scale slices (they do not at 25 slices) | **DISCLOSED** (2025-05-30, `52_K1` F1): open evals with an LLM judge over the top 5, ≈ 5,000 de-identified real queries. E1 code (`52_K1` F2): task-level bootstrap, no paired test |
| S0 corpus | open-crawl sample + bounded live crawl + fixture web | either alone; cleaned text datasets | the operator declines the live crawl → "minimal live mode" (canary hosts only; §Open questions 2) | **DISCLOSED** (2026-11-05 talk, `28_E5` F1): Exa backfills, validates, then switches, "all kinds of additional checks before we actually commit". Its corpus bootstrapping is **UNKNOWN** |
| Agentic testing | cassettes + reference loop + product agent | live providers in CI | never in T-PR; nightly refresh only | **DISCLOSED** (E1 code, `09_A8` F17): Scout holds the agent fixed and swaps the search API |
| Latency method | server-side per stage, salted, pinned client | reuse a public latency bench as is | — | **DISCLOSED** (E1 code, `09_A8` F19): wall time and `searchTime` with an unpinned SDK |

---

## 8. Failure modes and drills (of the build and test programme itself)

| # | Inject or observe | A naïve programme shows | Detect | Recover | Invariant |
|---|---|---|---|---|---|
| X4-FD-1 | a refactor changes fusion tie-breaking without a version bump | quality drift attributed to the next model swap | the PR replay diff is `unexplained` | block; bump the FusionPolicy version or fix | INV-X4-b |
| X4-FD-2 | a hook's sharded path breaks while v0 runs one shard | discovered at S8 under production load | the nightly N ≥ 2 scenario fails | fix before MG-PROD | INV-X4-c |
| X4-FD-3 | a core module calls wall time directly | simulation passes but production races | the L0 lint; the DST uninjected-effect trap | refactor to the injected clock | D5 |
| X4-FD-4 | an upstream archive record changes or vanishes | a frame silently changes and gates compare different corpora | a digest mismatch at materialisation | keep the cached bytes as a retention root; a new manifest version is a new baseline | INV-X4-d, INV-5 |
| X4-FD-5 | a site owner asks the live crawl to stop | an incident, reputational risk | an abuse-contact SLA; robots changes | the host kill switch within minutes; the seed list amended | INV-165, INV-168 |
| X4-FD-6 | the label budget is short at MG-S2 | gates pass on judge-only evidence | the gate record's label counts | the gate waits; capacity lengthens, never weakens (ADR-063 §4) | INV-101, INV-174 |
| X4-FD-7 | cassettes go stale after a provider model update | the verifier passes on old outputs | nightly canary prompts (REQ-E3-23); cassette age | re-record under budget; re-run S2-D monitors | INV-58 |
| X4-FD-8 | a test flakes in L3 | quarantined, hiding a real race | flake rate on an L1–L3 test > 0 | treat as a system bug: no quarantine for invariant tests | D5 |
| X4-FD-9 | the PR tier exceeds 20 min | developers bypass CI | the tier-duration SLI | move work to nightly; shrink GC-1; cache | REQ-X4-15 |
| X4-FD-10 | a skeleton ticket's cited hook no longer exists | an S8 ticket fails at SETUP | the hook-register lint per PR | update the register (ADR if the hook changes) | INV-X4-c |
| X4-FD-11 | a bootstrap document yields a person claim | a terms breach (F2) | the extraction basis-gate test (REQ-K3-14) | purge via the E5 closure; fix the gate | INV-X4-d (basis), INV-4 |
| X4-FD-12 | a canary page takes a special path at an enforcement point | the suppression canary passes while real items leak | canaries rotate over ordinary hosts and shards (`53_K2` D3) | fix the path | INV-4 |

---

## 9. Evolution (how the ladder itself changes)

| Phase | What the ladder is | What deliberately does not change |
|---|---|---|
| Round 1 (C0, one host) | ≈ 85–115 tickets; tripwires + census; DST nightly; GC-0…GC-5 | contracts are the design-point ones; sans-I/O; merge/activation split |
| Round 2 (extensions; `ref2`) | C1–C3 surfaces; region correctness at small scale; walk (e2) | the same gates and ratchet |
| Round 3 (hardening) | S8/S9 bodies written by `mode=extend` after MG-PROD; real multi-node runs checked against their simulation scenarios; K1 open frames on the pin pool | no stage redesigns a contract; scale changes configuration and deployment, plus the code paths already simulated |
| Beyond (10×) | per `39_G5`, `41_H2` and `37_G3`'s 10× rows, as new ADR-gated rounds | the hook rule, determinism at merge, evaluation at activation |

---

## 10. Invariants upheld, and proposed

**Upheld.** X4 makes the existing invariants *testable* rather than adding mechanisms:
- INV-2: the cache audit and the version-bump rule;
- INV-3, INV-12, INV-169: activation only via gate records;
- INV-4: suppression canaries, census leaks, restore with the deny set first;
- INV-11, INV-16: DST;
- INV-18: L2 contract tests;
- INV-29: counted bootstrap misses;
- INV-165, INV-166, INV-183: MG-LIVE;
- INV-171…175: frames, census, the canary.

**Proposed:**
- **INV-X4-a Contract-first.** No cross-plane interface exists outside `contracts/`. Bindings are generated, and each CT row has exactly one owner (extends REQ-X2-77 to code).
- **INV-X4-b No unversioned behaviour change.** On a frozen frame, any output difference implies a changed version of the definition, policy or runtime that produced it (extends INV-2 from data to code).
- **INV-X4-c Every hook runs.** Every configured-off scale or region path in the hook register has a simulation scenario at N ≥ 2 that runs at least nightly.
- **INV-X4-d No third-party content in the repository.** Corpora are manifests of locators, digests, basis and terms. Secrets and tenant text never enter fixtures or cassettes.
- **INV-X4-e Stage ratchet.** No stage gate passes while an earlier stage's gated or tripwire slice, or golden walk, is below its recorded bound.
- **INV-X4-f Fixture-only egress outside live profiles.** In `sim`, `dev` and CI, the egress register admits only the fixture web and the artifact cache (refines INV-183).
- **INV-X4-g Inventory completeness.** At each gate, every invariant whose owner stage has been reached has at least one harness assertion (REQ-X2-80 as an invariant).

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (Exa blog, 2025-05-30; `52_K1` F1): open evals with an LLM judge over the top 5 results.
> - **DISCLOSED** (talk, 2026-11-05; `28_E5` F1): embedding changes are dual-written, backfilled, validated, then switched.
> - **UNKNOWN:** repository layout, test pyramid, simulation use, staging history.

---

## Open questions

1. **Q-15 ruling (q-candidate 1).**
   - **Recommendation:** both, on the fixture web (D8).
   - **Hedge:** S0's WPs build against GC-0 and GC-1 either way. Only S0-D's importer and MG-LIVE depend on the ruling.
2. **Live-crawl authorisation and its bound (q-candidate 2).** The live crawl is a real-world action carrying the operator's identity.
   - **Recommendation:** ≤ 10⁴ approved hosts, ≤ 321,429 attempts/day, and operator-owned canary hosts.
   - **If declined: "minimal live mode".** Canary hosts and C6 live fetch only, under the user-fetch identity, against the operator's own domains.
   - **What is lost if declined:** S1's person entities from the web (vendor-synthetic only), and the real-web freshness measurements in K1 D14.
3. **Label budget for the reference build (q-candidate 3).**
   - **The cost.** v0 census slices and one judge calibration are each hundreds of annotator-hours (`52_K1` D15: ≈ 420 h per judge version at design-point slice counts; fewer at v0).
   - **Recommendation:** a minimum of ≈ 5 slices × 100 queries × top-10 ≈ 5,000 labels (≈ 83 h at 60 s per label; E5) before MG-S2. Judge-based gating waits for it (ADR-063 §4).
4. **Round 3 funding (q-candidate 4).** Should MG-PROD ever open S8 and S9, or should they stay a specified skeleton? *Default:* skeleton, which keeps Q-2's expandability.
5. **One repository for spec and code (q-candidate 5).** *Default:* yes (D4). It interacts with Q-40's pre-publication scrub, which should then run once over both.
6. **Non-operator questions.**
   - **X3 marks.** X3-a…k must be resolved at G2. If X3 picks more than two languages, S0-A grows (A-X4-1).
   - **Worksheet v1 vs. v2.** This note uses the worksheet v1 v0 column. ADR-054's v2 may change v0 lines (e.g. `result_cache_hit` ≈ 5%). §1.3's figures follow v2 once it lands.
   - **The ≈ 10⁵-domain estimate** for GC-2 needs the sampler's count query on the columnar index (cheap, no fetch).
   - **The CPU-runtime certificate** (D10) may fail for rerankers at the CT-308 thresholds. The fallback is the artifact cache plus GPU-only nightly runs.
   - **CF-X4-5's enum value** `bootstrap_out_of_scope` needs C2's owner (ADR-006, REQ-X2-12) to accept it.
7. **New §Q candidates.** Items 1–5, each with a default. None is an interrupt under Q-25: item 2 is a real-world action the operator should own, and it is listed rather than assumed.

## Spec requirements emitted

1. **REQ-X4-01 (MUST)** Part XV carries the stage registry (CT-X4-1) for S0–S9 with the gates MG-* and the prerequisites HP-*. *Acceptance:* a lint confirms the DAG is acyclic, C0 stages precede every extension (REQ-B1-59), every non-NG SC row maps to exactly one stage, and NG rows map to none.
2. **REQ-X4-02 (MUST)** Every normative REQ carries a `stage:` tag, derived by §5.3's default rule unless the REQ states an override with a reason. *Acceptance:* the stage-tag lint finds no untagged REQ and no scale-mechanism REQ tagged S1–S3 without an override.
3. **REQ-X4-03 (MUST)** Every milestone gate's criteria and thresholds are recorded in Part XV before its stage starts, and are never edited. A change is a new gate version with an ADR. *Acceptance:* the gate registry's `pre_registered_at` precedes the stage's first ticket; any edit diff fails the lint.
4. **REQ-X4-04 (MUST)** C0 is built in the order S0 → S1 → S2 → S3 (B1 D16; Q-38 C1), with SC-B1-02 in S2 (ADR-032). *Acceptance:* the manifest's chain order matches; SC-002's tickets depend on the LLM-gateway ticket, not the job runtime.
5. **REQ-X4-05 (MUST)** Every stage gate replays all earlier stages' frozen frames and golden walks, and passes only if no earlier gated or tripwire slice is below its recorded bound (INV-X4-e). *Acceptance:* each gate readout lists the earlier frames replayed and their bounds.
6. **REQ-X4-06 (MUST)** `contracts/` is the single source of every CT schema. Cross-plane calls use generated bindings only, and a plane never imports another plane's internals. *Acceptance:* the dependency lint and the ownership lint (REQ-X2-77) pass; a fixture cross-plane import fails.
7. **REQ-X4-07 (MUST)** Core logic receives time, randomness, scheduling, network and storage through injected interfaces (sans-I/O). *Acceptance:* an L0 lint bans the direct APIs in `planes/*/core`; the DST harness fails a run that observes an uninjected effect.
8. **REQ-X4-08 (MUST)** Every hook in the hook register (CT-X4-9) has a design-point contract, a configured-off flag and a simulation scenario at N ≥ 2 that runs at least nightly. *Acceptance:* the register lint fails a hook without a scenario; the nightly report lists each scenario's last pass.
9. **REQ-X4-09 (MUST)** The DST harness is seeded, single-process and virtual-clocked, with the fault menu of §5.7 L3. It retains a minimal failing trace per failure and asserts §5.8's properties, including REQ-A6-13, REQ-B3-33 and ADR-022's scoped clauses. *Acceptance:* replaying a failing seed reproduces the identical trace; a planted resurrection bug is found within the nightly budget.
10. **REQ-X4-10 (MUST)** The invariant harness inventory (CT-X4-5) covers, at each gate, every invariant whose owner stage has been reached, and at MG-C0 every invariant owned by C0 surfaces (REQ-X2-80). *Acceptance:* the inventory diff against the register's unmerged rows is empty for the reached stages.
11. **REQ-X4-11 (MUST)** Tests are classified small, medium or large by resources. The mix SHOULD be ≈ 80/15/5 by count. Medium and large tests above a 0.15% flake rate are quarantined with an owner and a deadline. Invariant, census and walk tests are never quarantined. *Acceptance:* the CI report shows the mix and flake rates; the quarantine list contains no invariant test.
12. **REQ-X4-12 (MUST)** Every CT whose producer and consumer are in different planes has consumer-written contract tests, verified in the producer's CI. *Acceptance:* the contract-test inventory equals the set of cross-plane CT rows.
13. **REQ-X4-13 (MUST)** The merge gate runs the determinism canary, the replay diff on frozen PR frames and the cache audit. An output change without a version bump of its producer blocks (INV-X4-b). *Acceptance:* a fixture PR that changes tie-breaking without a version bump is blocked; the same change with a bump merges dark.
14. **REQ-X4-14 (MUST)** A versioned behaviour change activates only through the K1 gate of its artifact's class, via the activation CAS. CI's promote job holds no other path. *Acceptance:* a promote attempt without a PASS record or unexpired waiver is refused (REQ-K1-01, REQ-X2-72).
15. **REQ-X4-15 (MUST)** CI has four tiers (T-PR, T-NIGHTLY, T-ACTIVATE, T-STAGE) with §5.10's contents. T-PR SHOULD finish in ≤ 20 min without a GPU. *Acceptance:* the tier-duration SLI is reported; a T-PR over budget opens a ticket.
16. **REQ-X4-16 (MUST)** T-PR makes no external LLM, judge or Exa call. LLM-dependent tests replay cassettes keyed on the CT-270 call digest, refreshed nightly under budget owner `ci`. *Acceptance:* T-PR egress logs show only the artifact cache; cassette entries carry their key digest and age.
17. **REQ-X4-17 (MUST)** CI and dev share an artifact cache keyed by `artifact_key`. A CPU runtime substitutes for the reference runtime only with a passing `EquivalenceCertificate` (CT-308). *Acceptance:* an uncertified runtime is refused; the cache audit recomputes a seeded sample per PR.
18. **REQ-X4-18 (MUST)** Golden corpora GC-0…GC-7 are defined by `CorpusManifest@v` (CT-X4-2) with `acquisition_basis` and `terms_id`. No third-party page, benchmark or vendor content, secret or tenant text is committed (INV-X4-d). *Acceptance:* a repository scan finds no content outside synthetic generators and manifests; every manifest resolves its terms entry in CT-370.
19. **REQ-X4-19 (MUST)** GC-2 is selected by a salted hash over `url_host_registered_domain` from one pinned crawl's `warc` subset, with a per-domain cap, plus each selected host's `robotstxt` and `crawldiagnostics` records. *Acceptance:* re-running the sampler with the same salt yields a byte-identical manifest.
20. **REQ-X4-20 (MUST)** Bootstrap records enter through P-OBS as observations with `acquisition_basis = bootstrap:<terms_id>` and their archive fetch time. They register in the frontier as crawl class `bootstrap`; their INV-29 misses count under a named reason; person-claim extraction refuses them (REQ-K3-14). *Acceptance:* an import fixture shows all four properties.
21. **REQ-X4-21 (MUST)** The live crawl runs only after MG-LIVE passes: the politeness conformance suite (ADR-003 fixtures per REQ-X2-05, INV-166, the 429/503 reflex, SSRF per hop, REQ-X2-06 mappings), a tested host and global kill switch, the egress-register lint, and HP-3 and HP-4. Its budget is ≤ `attempts_per_day` (v0). *Acceptance:* the MG-LIVE readout; the crawl's daily attempts ≤ the budget.
22. **REQ-X4-22 (MUST)** In the `sim` and `dev` profiles and in CI, egress reaches only the fixture web and the artifact cache (INV-X4-f). *Acceptance:* an egress canary to any other destination is refused and alarmed.
23. **REQ-X4-23 (MUST)** Every REQ whose acceptance names a fixture has a fixture id in CT-X4-3. *Acceptance:* the fixture-catalogue lint finds no named fixture without an id.
24. **REQ-X4-24 (MUST)** The X1 walks run as golden tests at their stages: (a) S0 through Search, then S2; (b) S1, then S2; (c) S3; (d) S0, S1, then S3; (e1) MG-C0; (e2) S5. *Acceptance:* each gate readout reports per-walk pass or fail, lane timings, and on failure the dossier's first blocking stage (REQ-X1-01).
25. **REQ-X4-25 (MUST)** The environment profiles `sim`, `dev`, `ref`, `ref2` and `scale` are declared (CT-X4-8). `dev` comes up with one command from a clean checkout and SHOULD fit ≤ 16 GB RAM without a GPU. `ref` is sized by the worksheet's v0 column. *Acceptance:* a clean-machine bring-up test per profile.
26. **REQ-X4-26 (MUST)** From S0, CI nightly runs the class-A restore test (deny set first; INV-178) and the canary purge (`28_E5` v0). *Acceptance:* the nightly report shows both.
27. **REQ-X4-27 (MUST)** MG-S0 and MG-C0 include a load test per K1 D13 at the v0 envelope, with Y2 §6.3's targets as pre-registered thresholds. *Acceptance:* the latency report (REQ-K1-30) in each readout.
28. **REQ-X4-28 (MUST)** At v0, census checks, the determinism canary and public-qrel tripwires block. Judge-based slices are monitors until their judge is calibrated (REQ-K1-15) and the slice reaches min_n. *Acceptance:* gate records label each slice `gate`, `tripwire` or `monitor` with the reason.
29. **REQ-X4-29 (SHOULD)** The K1 D14 priority-1 measurements that need only a stage's scope are filed as CT-K1-11 reports at that stage's gate and submitted to `assumptions.csv` (REQ-B2-16). *Acceptance:* each report names its worksheet row.
30. **REQ-X4-30 (MUST)** The build lives in this repository under §5.6's layout, with an owner map from directories to ledger rows and the committed build-memory layout under `docs/`. *Acceptance:* the owner-map lint finds no unowned directory.
31. **REQ-X4-31 (MUST)** Third-party dependencies follow the one-version rule, and builds are hermetic with pinned toolchains (tools per X3). *Acceptance:* a dependency-graph check finds one version per dependency; two clean builds produce identical outputs.
32. **REQ-X4-32 (MUST)** S8 and S9 tickets are skeletons until MG-PROD records the operator's go/no-go, target scenario and budget. Each skeleton cites the hook-register rows it cashes in. *Acceptance:* the validator refuses a run line on an S8 or S9 skeleton; each skeleton lists its hooks.
33. **REQ-X4-33 (SHOULD)** decompose-spec runs with §5.12 item 8's parameters and the three rounds of item 1. *Acceptance:* the manifest's round banners and parameters match.
34. **REQ-X4-34** — removed (Q-43(b))
35. **REQ-X4-35 (MUST)** The glossary carries §5.4's stage aliases, and the homonym lint (REQ-X2-75) treats a bare "S1"…"S9" in normative text as the X4 stage. *Acceptance:* a fixture REQ using "S1" to mean multi-node fails the lint.
36. **REQ-X4-36 (MUST)** Every C2 or C3 item that needs a plane capability names the stage that builds it (S5 for the read region, the removal quorum and residency; S6 for the version index made public and the pin pool). *Acceptance:* the stage registry's dependency check passes for SC-023…038.
37. **REQ-X4-37 (MUST)** The comparison adapter runs only under an explicit operator grant (ADR-062; REQ-X2-74). No CI tier schedules it. *Acceptance:* a scheduled run without a grant id is refused before dispatch.
38. **REQ-X4-38 (MUST)** A failure found at L4–L7 with no failing lower-level test adds a lower-level test before its fix merges (F4). *Acceptance:* the fix PR template's "pushed-down test" field is non-empty for L4–L7-found bugs.

## Register deltas

### Sources

- Common Crawl "Get Started" · docs · open web data · E4 · rolling · 2026-11-30T08:29:52Z · https://commoncrawl.org/get-started · read (WARC/WAT/WET; S3 and HTTPS access)
- Common Crawl "CCBot" · docs · crawler identity · E4 · rolling · 2026-11-30T08:29:52Z · https://commoncrawl.org/ccbot · read
- Common Crawl columnar URL index · docs · open web data · E4 · rolling · 2026-11-30T08:29:52Z · https://commoncrawl.org/columnar-index · read
- cc-index-table README · OSS code · open web data · E4 · rolling · 2026-11-30T08:29:52Z · https://github.com/commoncrawl/cc-index-table · read
- cc-index-table `get-records-robotstxt.sql` · OSS code · E4 · rolling · 2026-11-30T08:31:38Z · https://raw.githubusercontent.com/commoncrawl/cc-index-table/main/src/sql/examples/cc-index/get-records-robotstxt.sql · read
- cc-index-table `random-sample-urls.sql` · OSS code · E4 · rolling · 2026-11-30T08:31:38Z · https://raw.githubusercontent.com/commoncrawl/cc-index-table/main/src/sql/examples/cc-index/random-sample-urls.sql · read
- Common Crawl, "robots.txt and 404/redirect data sets" · blog · E4 · 2016-09-16 · 2026-11-30T08:31:38Z · https://commoncrawl.org/blog/robotstxt-and-404-redirect-data-sets · read
- *Software Engineering at Google*, ch. 11 "Testing Overview" · book · testing · E4 · 2020 · 2026-11-30T08:31:38Z · https://abseil.io/resources/swe-book/html/ch11.html · read
- *Software Engineering at Google*, ch. 16 "Version Control and Branch Management" · book · E4 · 2020 · 2026-11-30T08:31:38Z · https://abseil.io/resources/swe-book/html/ch16.html · read
- FoundationDB "Simulation and Testing" · docs · distributed systems testing · E4 · rolling · 2026-11-30T08:31:38Z · https://apple.github.io/foundationdb/testing.html · read
- TigerBeetle "Safety" · docs · E4 · rolling · 2026-11-30T08:31:38Z · https://docs.tigerbeetle.com/concepts/safety/ · read
- Vocke, "The Practical Test Pyramid" · article · E4 · 2018-02-26 · 2026-11-30T08:31:38Z · https://martinfowler.com/articles/practical-test-pyramid.html · read
- Pact docs (introduction) · docs · contract testing · E4 · rolling · 2026-11-30T08:31:38Z · https://docs.pact.io/ · read
- Hypothesis "Stateful tests" · docs · property testing · E4 · rolling · 2026-11-30T08:31:38Z · https://hypothesis.readthedocs.io/en/latest/stateful.html · read
- Bazel "Hermeticity" · docs · builds · E4 · rolling · 2026-11-30T08:31:38Z · https://bazel.build/basics/hermeticity · read
- Google SRE book, "Testing for Reliability" · book · E4 · 2016 · 2026-11-30T08:31:38Z · https://sre.google/sre-book/testing-reliability/ · read
- BEIR README · OSS · IR benchmarks · E4 · rolling · 2026-11-30T08:31:38Z · https://github.com/beir-cellar/beir · read
- CACM, "Why Google Stores Billions of Lines of Code in a Single Repository" · paper · E4 · — · 2026-11-30T08:31:38Z · https://cacm.acm.org/research/why-google-stores-billions-of-lines-of-code-in-a-single-repository/ · **INACCESSIBLE (HTTP 403)**
- c2 wiki "WalkingSkeleton" · wiki · E4 · — · 2026-11-30T08:31:38Z · https://wiki.c2.com/?WalkingSkeleton · **INACCESSIBLE (JavaScript shell, no content)**
- Google Testing Blog, "Just Say No to More End-to-End Tests" · blog · E4 · 2015-04-22 · 2026-11-30T08:31:38Z · https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html · read, partial (the post body was not in the fetched page; not cited)

### Claims

- CL-X4-1 · The open-crawl columnar index exposes `warc_filename`, `warc_record_offset` and `warc_record_length` with `url_host_registered_domain`, partitioned by `crawl` and `subset`; the `robotstxt` and `crawldiagnostics` subsets exist and are queryable · E4 · acquisition / test corpora · 2026-11 · VERIFIED · Common Crawl docs, official SQL
- CL-X4-2 · CCBot identifies as `CCBot/2.0`, is blocked by `User-agent: CCBot Disallow: /`, and runs on dedicated IP ranges with reverse DNS · E4 · crawler identity · VERIFIED
- CL-X4-3 · Test sizes: small = one process with no sleep or I/O; medium = one machine; large = any. Target mix ≈ 80/15/5; flakiness destroys value near 1%; Google ≈ 0.15% · E4 · testing · VERIFIED
- CL-X4-4 · FoundationDB simulates whole clusters deterministically in one thread and runs tens of thousands of simulations nightly; TigerBeetle simulates real code under faults at 1000× speed on 1,024 cores · E4 · testing · VERIFIED (vendor self-report)
- CL-X4-5 · BEIR SciFact has 300 queries over a 5K corpus and NFCorpus 323 over 3.6K; dataset licences are the user's responsibility · E4 · evaluation · VERIFIED
- CL-X4-6 · Hermetic builds give cacheable, reproducible outputs; the one-version rule matters more than the monorepo form · E4 · build · VERIFIED
- CL-X4-7 · A 5×10⁶-doc host-clustered sample of CC-MAIN-2026-47 is ≈ 0.23% of pages, ≈ 220 GB of WARC and ≈ 10⁵ registered domains · E5 · test corpora · derived

### Glossary

- **build ladder / stage (S0…S9):** the DAG of build stages; S0–S3 = C0, S4 = C1, S5 = read region, S6 = C2, S7 = C3, S8 = scale-out in one region, S9 = design-point topology. Plane-note aliases are in §5.4.
- **work package (WP, `S0-A`…):** a suggested ticket group inside a stage; not a ticket id.
- **milestone gate (MG-*):** a stage-exit gate with pre-registered thresholds; becomes a build `GATE-G<k>` marker.
- **human prerequisite (HP-*):** operator work the chain depends on; becomes `HUMAN-H<k>`.
- **production-hardening hook:** a design-point contract + a configured-off path + a nightly N ≥ 2 simulation scenario (D3).
- **two of everything in simulation:** the hook-proof practice.
- **deterministic simulation test (DST):** real code in one process, seeded scheduler, virtual clock, fault menu; a small test.
- **sans-I/O core:** core logic that receives time, randomness, scheduling and I/O through injected interfaces.
- **fixture web (GC-0):** synthetic, hermetic sites served by a fixture server.
- **bootstrap corpus (GC-2):** a manifest-addressed open-crawl sample, `acquisition_basis = bootstrap:<terms_id>`.
- **golden corpus (GC-0…GC-7):** a manifest-defined evaluation or test corpus.
- **tripwire slice:** a public human-qrel slice that blocks regressions only and never justifies an activation.
- **quality ratchet:** every stage gate replays all earlier frames and walks.
- **unversioned behaviour change:** an output difference on a frozen frame without a version bump of its producer.
- **merge dark:** a versioned change merged but not activated.
- **cache audit:** recomputing a sample of cached artifacts to detect key collisions.
- **cassette:** a recorded LLM gateway call keyed on its CT-270 digest.
- **environment profile:** `sim | dev | ref | ref2 | scale`.
- **MG-LIVE:** the gate that enables the live polite crawl.
- **minimal live mode:** the fallback if the live crawl is declined.

### Contracts

- CT-X4-1 `StageRegistry` · X4 (owner) → decompose-spec lints, build manifest, O4 · new
- CT-X4-2 `CorpusManifest@v` · X4 → E1 importer, K1 frames, CI · new
- CT-X4-3 `FixtureCatalogue@v` · X4 → every plane's tests, walk scripts · new
- CT-X4-4 `SimScenario` / `SimRun` · X4 → DST harness, gates · new
- CT-X4-5 `InvariantHarnessInventory` · X4 → REQ-X2-80 lint, gates · new
- CT-X4-6 `ReplayDiffReport` · X4 (adopts K1's diff classes, CT-345 fields) → merge gate · new
- CT-X4-7 `LlmCassette` · X4 → I1, I2, I3, H4, K1 tests · new; keyed on CT-270
- CT-X4-8 `EnvProfile` · X4 → dev, CI, ref hosts · new; egress per CT-365
- CT-X4-9 `HookRegister` · X4 → Part XV, S8/S9 skeletons · new
- CT-087 (C2): `miss_reason` gains `bootstrap_out_of_scope` (CF-X4-5) · amendment proposed to the owner

### Invariants

- New (proposed): INV-X4-a contract-first; INV-X4-b no unversioned behaviour change; INV-X4-c every hook runs; INV-X4-d no third-party content in the repository; INV-X4-e stage ratchet; INV-X4-f fixture-only egress outside live profiles; INV-X4-g inventory completeness (§10).
- Confirmed as testable, with mechanisms named:
  - INV-2 (cache audit, version-bump rule);
  - INV-4 (canaries, census, restore with the deny set first);
  - INV-11, 12, 16 (DST);
  - INV-29 (counted bootstrap misses);
  - INV-165, 166, 183 (MG-LIVE);
  - INV-169…175 (CI tiers).

### Conflicts

- **CF-X4-1 · stage-label collision.** "S1" means entities in B1 D16 and the F notes, multi-node in one region in `41_H2`, `45_I4` and `47_I2`, and 10⁹ served in `15_C1` and `16_C2`. Resolved by §5.4 and REQ-X4-35 (proposed).
- **CF-X4-2 · SC-B1-02's dependency on SC-B1-08 vs. ADR-032.** The deep loops are serving, not the job runtime. Resolved: SC-002 depends on SC-001 plus the I4 LLM gateway, placed in S2 (REQ-X4-04).
- **CF-X4-3 · the ledger row X4 example order vs. B1 D16 and Q-38 C1.** Resolved by Q-38: Contents and highlights are S0.
- **CF-X4-4 · scale labels vs. C0 surface completeness.** `47_I2` §10 and `48_I3` §10 put C0 surface features (efforts high, xhigh, ultra and auto; KE routes) after v0, at "S1" or the "C0 design point". Resolved: the surfaces are C0 (SC-B1-08, 09) and ship in S3 on one host; scale features stay at S8.
- **CF-X4-5 · INV-29 vs. never-refreshed bootstrap documents.** Resolved by a counted `bootstrap_out_of_scope` miss reason. Owner C2 to accept (ADR-006, REQ-X2-12).

### Open questions

- OQ-X4-1 · Q-15 ruling (recommend both, on the fixture web) · operator · G2 · §Q candidate
- OQ-X4-2 · authorise the live crawl and its bound (≤ 10⁴ hosts, ≤ 321,429 attempts/day; else minimal live mode) · operator · G2 · §Q candidate
- OQ-X4-3 · label budget for the reference build (≈ 5,000 labels before MG-S2) · operator · G2 · §Q candidate
- OQ-X4-4 · fund Round 3 (MG-PROD) or keep it a skeleton · operator · G2 · §Q candidate
- OQ-X4-5 · one repository for spec and code · operator · G2 · §Q candidate
- OQ-X4-6 · the X3-a…k marks resolved by X3 · X3 / G2 · no
- OQ-X4-7 · the GC-2 domain count from the sampler's count query · X4 build (S0-D) · no
- OQ-X4-8 · CPU-runtime certificate feasibility for rerankers · E3 / K1 at S0-H · no
- OQ-388 · closed by Q-43(b) (REQ-X4-34 withdrawn)
- RK-026 · answered: C0 staged internally, with 11 WPs in S0

### Risks

- RK-X4-1 · simulation optimism (fault semantics kinder than reality) · likelihood medium · impact high · control: calibrate against L4; sim–real parity ACs in S8 (D3)
- RK-X4-2 · the live crawl draws a complaint or legal exposure · likelihood low · impact medium · control: MG-LIVE, identity page, kill switch, small approved seed set (D8)
- RK-X4-3 · label scarcity keeps judged slices as monitors, so quality evidence stays thin · likelihood high · impact medium · control: tripwires + ratchet; OQ-X4-3
- RK-X4-4 · S0 overflows the decomposition (≈ 45–60 tickets) · likelihood medium · impact medium · control: S0-A owns shared decisions; coarse granularity for adapters; run-time splits
- RK-X4-5 · upstream archive or benchmark terms change · likelihood low · impact medium · control: the CT-370 terms registry; manifests by digest; the re-sample protocol (D7)

### Design inputs

- DI-X4-1 · the v0 column (DI-192) sizes `ref`; `dev` targets ≤ 16 GB RAM without a GPU → X3-k, S0-A
- DI-X4-2 · the GC-2 sampling rule (salted hash on registered domain, ≤ 100 per domain, one pinned crawl) → S0-D
- DI-X4-3 · CI tier budgets: T-PR ≤ 20 min; nightly ≤ 6 h; DST 200 / 10⁴ / 10⁵ seeds → S0-A
- DI-X4-4 · tripwire margin δ = 2 nDCG@10 points, one-sided 95% (PROPOSED) → K1 at S0-K
- Applied: DI-036, DI-096, DI-142, DI-192, DI-204, DI-399, DI-488 (§0.2)

### Scope

- SC rows gain a `stage` column per §5.3: SC-001, 004, 005, 010, 011 → S0; SC-006 → S1; SC-002, 003, 007 → S2; SC-008, 009 → S3; SC-012…022 → S4; SC-025 → S5; SC-023, 024, 026…030, 037, 038 → S6; SC-031…034, 036 → S7; SC-035 → no ticket unless ratified; NG1…NG5 → none.
