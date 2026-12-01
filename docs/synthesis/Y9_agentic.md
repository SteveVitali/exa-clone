# Y9 — Agentic products stream synthesis (L2): durable jobs and the LLM gateway, Answer and the shared synthesis engine, the deep research agent, Websets and Monitors, code context

**Stream:** I (agentic products; HD-7 durable runtime, Q-30 LLM gateway, the agentic box of HLD v1 that "owns no index")
**Ledger row:** Y9 (synthesises I1–I5; reads HLD v1 `Y2` as the frozen frame, Q-38)
**Written:** 2026-11-30 (`date -u` at writing: 2026-11-30T02:20:50Z)
**Author:** claude-opus-5-5 (stream-synthesis worker, common brief v3, YSTREAM brief)
**Mode:** living until stream I closes, then frozen (`docs/synthesis/README.md`).
**Confidence overall:** **medium-high** for the mechanism families and the contract obligations. The five notes rest on VERIFIED E2 contracts read on 2026-11-29/30 (Agent, Answer, Search synthesis, Websets, Monitors, the code-context deprecation), on E4 provider and engine documentation (Temporal, Step Functions, Durable Functions, DBOS, LangGraph, TigerBeetle, LiteLLM, two providers' rate-limit, caching, batch and background guides, vLLM), on roughly forty E4 papers (attribution, abstention, agents, injection, selective judging, recall estimation, code RAG), and on E4 standards (WHATWG SSE, MCP, Standard Webhooks, SemVer, PEP 440). They agree on the load-bearing ideas: reserve before you spend, cite server-resolved ids and check them, let code (not the model) stop and assemble, abstain explicitly, and treat page text as data (`45_I4` header; `46_I1` header; `47_I2` header; `48_I3` header; `49_I5` header). **Medium-low** for every threshold, cap, price placeholder and GPU figure: they are E5 starting points that K1 and K4 must replace (`46_I1` header; `47_I2` §1.1; `48_I3` header; `49_I5` header). **Low** for every Exa internal: Exa documents contracts and discloses a few mechanisms, and nothing about its runtime, verifier, planner or recall method (§3).

> **No new facts.** This file restates notes and registers only. Every statement cites a note finding or decision (`45_I4` F6, `48_I3` D4), a capacity id quoted by a note (`` `tok_websets` ``), or a register id (`CL-`, `CT-`, `INV-`, `CF-`, `OQ-`, `RK-`, `DI-`, `IP-`). The I-stream registers are folded (`docs/research/README.md` rows 50–54), so this file uses **final register ids** and gives the note's provisional id on first use where it helps (CT-270 = `CT-I4-1`). Where this synthesis adds, multiplies or compares numbers from several notes, the line says "synthesis arithmetic". A logical consequence this synthesis draws from two notes that neither note states is marked "synthesis inference". Exa facts are as of 2026-11-29/30 (Q-20). Labels follow meta-plan §5.1: **DOCUMENTED** (E2) · **DISCLOSED** (E1/E3, dated) · **INFERRED** · **PROPOSED** (ours) · **UNKNOWN**.

---

## 1. Scope & inputs

**Rows covered:** I4 (durable job runtime and LLM gateway, HD-7), I1 (Answer and the shared synthesis engine), I2 (deep research agent: Research / Agent / Ultra-class), I3 (Websets and Monitors), I5 (code context).

**Notes read** (verdicts, requirements and numbers, findings, interfaces, data models, designs, deep dives, decisions with their invariants and failure modes, trade-offs, drills, evolution, invariants, reference-product notes, open questions, REQs and register deltas, all in full):

| Note | Path | Findings · decisions · REQs | Folded register ids |
|---|---|---|---|
| 45_I4 | `docs/design/45_I4_durable-jobs-llm-gateway.md` | F1–F12 · D1–D13 · REQ-I4-01…34 | CT-270…277 (+ CT-047 refined, CT-060 implemented, CT-076 co-owned, consumer requirements on CT-016 and CT-221); INV-138…142 (+ INV-6 refined, INV-19 confirmed); CL-605…616 (+ CL-230 re-derived → CL-609); CF-144…146 (+ CF-149, CF-151 fold-detected); OQ-286…293 (+ OQ-043 closed); RK-179…184 (+ RK-017, RK-031 updated); DI-385…393 |
| 46_I1 | `docs/design/46_I1_answer.md` | F1–F12 · D1–D13 · REQ-I1-01…32 | CT-246…251 (+ CT-031 refined; requirements on CT-016, CT-242, CT-270, CT-275); INV-127…129; CL-579…588; CF-135…138 (+ CF-149, CF-150 fold-detected); OQ-262…267 (+ OQ-242 closed); RK-165…169; DI-355…367 |
| 47_I2 | `docs/design/47_I2_deep-research-agent.md` | F1–F11 · D1–D13 · REQ-I2-01…31 | CT-252…259 (+ CT-032 refined; CT-219 consumed); INV-130…132 (+ INV-6, INV-15, INV-22 refined); CL-589…596; CF-139, CF-140; OQ-268…276 (+ OQ-290 closed); RK-170…174; DI-368…377 |
| 48_I3 | `docs/design/48_I3_websets-and-monitors.md` | F1–F10 · D1–D15 · REQ-I3-01…34 | CT-260…269 (+ CT-033…037 extended-only additions, CT-076 semantics fixed, CT-184 consumed); INV-133…137 (+ INV-15, INV-22 refined); CL-597…604; CF-141…143; OQ-277…285 (+ OQ-045, OQ-193 answered); RK-175…178; DI-378…384 (+ DI-016, DI-029, DI-107, DI-143…145, DI-147…149, DI-200 adopted) |
| 49_I5 | `docs/design/49_I5_code-context.md` | F1–F12 · D1–D13 · REQ-I5-01…26 | CT-278…286 (+ CT-061, CT-086, CT-088 refined); INV-143…145; CL-617…627; CF-147, CF-148; OQ-294…301; RK-185…189 (+ RK-005); DI-394…398 (+ DI-151 discharged) |

**Register rows read:** contracts CT-016, CT-031…037, CT-047, CT-060, CT-076, CT-219, CT-221, CT-233, CT-236, CT-242, CT-246…286; invariants INV-1…25 (via `Y2` §7 and the register), INV-127…145; conflicts CF-135…151; open questions OQ-043, OQ-045, OQ-193, OQ-242, OQ-262…301; risks RK-017, RK-031, RK-165…189; claims CL-230, CL-579…627; design inputs DI-355…398. **Frame:** `Y2` §4.1 (system shape), §4.2 (component register), §4.3 paths O3–O8, §5.3 (per-surface contracts), §6.2 (per-plane numbers), §6.3 (latency targets), §10 (G1 list: B3 Websets core at C0 as a façade over Agent, B5 Agent Monitors at C2, B10 K4 prices tokens, B11 job-output redaction, C5 E3 owns the model-serving plane; Q-38 accepted all).

**Write order matters for reading the notes.** I4 was written first (from 2026-11-29T23:43:38Z). I2 (from 00:30:48Z), I1 (from 00:37:52Z), I5 (from 00:38:16Z) and I3 (from 00:42:37Z) were then written in parallel, each reading I4 but none reading another: I2 says "No I1, I3, K1 or K4 note exists yet" (`47_I2` header), I3 says "The notes for I1, I2, F4 and F5 do not exist yet" (`48_I3` header). So every cross-reference among I1, I2 and I3 is an **assumption** stated by its author, and several meet only in this synthesis (§4.6, §9.4).

**Register-state notes for the coordinator** (not contradictions in substance):
- The ledger rows I1–I5 still read `open` (`docs/research-ledger.md` lines 164–168), while the research index lists all five as "done (folded)" (`docs/research/README.md` lines 50–54).
- OQ-274 (I2's "I1 support-check contract") is answerable: I1 produces CT-247 (`CT-I1-2`) `GroundingVerifier` with I2 and I3 as named optional consumers (`46_I1` §3). OQ-293 (gateway ownership) is answered in substance: I1 treats I4 as the owner and itself as a consumer (`46_I1` §0.1, §3). Both remain `open` in the register (§9.2).
- `48_I3` was written before it could read `32_F4` and `33_F5`; those notes now exist (`docs/synthesis/Y6_knowledge-engine.md` §1). OQ-278 (per-attribute coverage figures for Stage 0) should be checked against `33_F5` by X2 (§9.4 X-18).
- CF-149, CF-150 and CF-151 are fold-detected: a worksheet-name collision (`verify_model_params`, `verify_mfu`) and two homonyms ("statement", "attempt"). This file says "statement (synthesis)" and "attempt (job)" where the sense matters.

---

## 2. State of the art (domain knowledge, independent of Exa)

### 2.1 The problem

An agentic layer on top of a search engine sells *work* rather than results: an answer whose sentences are supported, a research run that ends on budget with cited fields, a verified set with an honest recall, an alert that fires only on news, a few hundred tokens of version-correct code. Five problems are stacked, and each has a canonical difficulty:

1. **Durable, paid, cancellable jobs.** Every expensive step is a remote call whose outcome can be unknown; workflow engines give exactly-once *transitions*, not exactly-once *effects*; a caller's abort does not prove the callee stopped or stopped billing (`45_I4` F2, F4, F6; CL-606, CL-609).
2. **Grounded generation.** Prompting a model to cite does not make it cite correctly; post-hoc citation loses recall; models fill gaps from memory and answer wrongly more often than they abstain (`46_I1` F2, F3, F7; CL-582…584).
3. **Research agents.** Quality is bought with tokens and tool calls; models do not stop reliably; context degrades with length; the agent's whole job is reading adversarial text (`47_I2` F4–F8; CL-594, CL-595).
4. **Verified set collection and monitoring.** Yield is unknown until candidates are verified; per-candidate verification must be cheap; recall cannot be read off the result set; novelty has a document level and a story level (`48_I3` F3, F5, F6; `48_I3` F2).
5. **Code context.** Models have memorised older APIs, so a plausible stale excerpt is worse than none; version semantics are ecosystem-specific; retrieval can hurt (`49_I5` F6, F7, F8; CL-620…622).

### 2.2 Durable execution and exactly-once effects

| Family | Example | Mechanism | Strength | Characteristic limit |
|---|---|---|---|---|
| Event-sourced code replay | Temporal | the workflow function re-executes against an append-only history; Continue-As-New starts a fresh history | natural programming model; persisted timers ("a single Worker can await millions of Timers") | history ≤ 51,200 events or 50 MB (warn 10,240 / 10 MB); ≤ 2,000 pending operations per type; activity cancellation "is delivered … when they Heartbeat" (`45_I4` F1; CL-605) |
| Managed workflow services | AWS Step Functions | Standard: exactly-once transitions "unless you have specified Retry behavior", ≤ 1 year; Express: at-least-once (async) or at-most-once (sync), ≤ 5 min | managed | 25,000 history events; 256 KiB per state input/output (`45_I4` F2; CL-606) |
| Deterministic orchestrators | Azure Durable Functions | event sourcing with replay | — | orchestrators "must be deterministic" (`45_I4` F2) |
| Step checkpoints in a database | DBOS | "one database write per step … plus two additional database writes per workflow"; large payloads by reference | cheap durability; vendor reports ≈ 1,000 steps/s per Postgres vCPU, 20K/s on 16 vCPUs | steps "should be idempotent" (`45_I4` F3; CL-607) |
| Super-step snapshots | LangGraph | a state snapshot per super-step plus per-task pending writes | sibling nodes not re-run | writes O(state) per step (`45_I4` F3) |
| Atomic phases with recovery points | Stripe-style idempotency keys | local transactions separated by foreign state mutations; "every foreign state mutation gets its own atomic phase" | crash-safe external effects | the application owns the phase design (`45_I4` F4) |
| Two-phase reservations | TigerBeetle; LiteLLM budgets | a pending transfer is posted (≤ pending), voided or expired, exactly once, failing pessimistically; budget proxies reserve per call | no overspend under concurrency | "declaring less than the model emits is worse than declaring nothing" (`45_I4` F5; CL-608) |

**What the evidence says:** a replay engine keeps control flow, not bulk data; external effects need their own idempotency keys whatever the engine; and a reservation is safe to expire only if the call was provably never sent (`45_I4` F1, F2, F5).

### 2.3 LLM gateways: quota, caching, lanes, failover and cancellation

- **Rate limits are per-organisation token buckets per model class with provider-specific accounting.** One provider limits RPM, input and output tokens per minute; its top self-serve tier is 10⁷ ITPM / 2×10⁶ OTPM for most classes with a $200,000 monthly spend cap; cache reads do not count toward ITPM; output counts actual tokens; ramp limits return 429s "even while you're under" the limit after a sharp rise; a spend-cap 429 carries no `retry-after`. Another counts "the maximum of max_tokens and the estimated number of tokens" and counts failed requests (`45_I4` F7; CL-610, CL-611).
- **Prefix caching** costs 0.1× base input on reads and 1.25× (5-minute TTL) or 2× (1-hour TTL) on writes at one provider, with minimum prefixes of 512–4,096 tokens and per-organisation (sometimes per-workspace) isolation; another discounts cached input "up to 95%" from a 1,024-token prefix; a self-hosted server salts KV-block hashes per request to stop "timing-based attacks" (`45_I4` F8; CL-612).
- **Deadline-tolerant lanes** are priced lower: a 50% batch discount within 24 h; 30–40% off for 2 h / 8 h background windows; background mode stores data temporarily "even when you set store to false or use Zero Data Retention"; one provider's batch API "isn't subject to ramp limits" (`45_I4` F9; CL-613).
- **OSS gateway failure handling:** in-group failover excluding the failed deployment, 5 s cooldowns on 429s or > 50% failures, typed fallbacks (context window, content policy), per-exception retry policies, and a budget re-check per fallback target because "budget is checked once … against the model the caller asked for" (`45_I4` F10).
- **Cancellation is not proof of stopping.** Non-heartbeating activities cannot be cancelled; MCP receivers "MAY ignore cancellation notifications"; a background response needs an explicit cancel; one provider's SDK retries a failed request twice by default; usage "typically appears within 5 minutes" in 1-minute buckets (`45_I4` F6; CL-609).
- **Backlogs:** "a single queue and multitenancy are at odds with each other"; the remedies are per-customer limits, shuffle-sharding, spillover and message TTLs; a 10× backlog recovers in about 10× the engagement time (`45_I4` F11).

### 2.4 Grounded generation, attribution and abstention

| Family | Mechanism | Canonical evidence | Limit |
|---|---|---|---|
| Prompted citation in production engines | the model cites as it writes | 51.5% of sentences fully supported; 74.5% of citations supportive (`46_I1` F2; CL-582) | no check |
| Post-hoc citation (ALCE ClosedBook + PostCite) | answer first, attach the best passage | citation recall 47% lower than in-context citation on ASQA (`46_I1` F3; CL-583) | correctness without support |
| Rerank by citation recall (ALCE) | sample several, keep the best by NLI recall | ChatGPT on ASQA: recall 73.6 → 84.8, precision 72.5 → 81.6 (`46_I1` F3) | n× LLM cost |
| AIS / NLI citation recall | the concatenated cited passages must entail the statement; an "irrelevant" cite neither supports alone nor is needed | the standard definition (`46_I1` F3, F4) | support ≠ truth |
| Revise-to-attribute (RARR); retrieval evaluators (CRAG) | post-edit unsupported content; trigger more search when retrieval is weak | (`46_I1` F4) | extra calls |
| Trained critics (Self-RAG) | reflection tokens | improves factuality and citation accuracy (`46_I1` F4) | requires training |
| Atomic-fact scoring (FActScore) | decompose, then check each fact | ChatGPT 58% on biographies (`46_I1` F4) | an LLM call per decomposition |
| Managed grounding checks | sentence = claim; a [0, 1] support score; 0.6 default citation threshold; byte offsets; "grounding check required" flags | stated latency "less than 500ms"; ≤ 200 facts of ≤ 10k characters (`46_I1` F5) | latency and third-party egress |
| Off-the-shelf sentence checkers | NLI / fact-check cross-encoders, 0.1B–7B, Apache-2.0 | 0.1B HHEM-2.1-Open: 74.28% balanced accuracy on RAGTruth-QA; MiniCheck 7B: 29K claims in 30 min on one A6000 with prefix caching (`46_I1` F6; CL-585) | accuracies measured on other distributions |
| Comparable answer gates | per-sentence support, contradiction and "checkable" scores; re-search ≤ 4 weak sentences; keep only supported rewrites; inline markers mapped to result ids | cutoffs "Starting points, not validated production values" (`46_I1` F12) | runs in the customer's code |

- **Abstention.** With insufficient context, larger models "often output incorrect answers instead of abstaining", yet are right 35–62% of the time; 55.4% of instances in standard datasets have insufficient context; an LLM autorater labels sufficiency at 93% accuracy; SimpleQA grades correct / incorrect / not attempted (`46_I1` F7; CL-584).
- **Freshness and premises.** Evidence order and recency matter (oldest → newest helps fast-changing questions); a premise check helps false premises but can hurt valid ones; relevant information at the start or end of the context performs best (`46_I1` F8).
- **Constrained decoding** guarantees schema adherence by compiling the schema to a grammar, supports only a subset of JSON Schema, and costs seconds to a minute on a provider's first call with a new schema; refusals are a separate channel; self-hosted servers support JSON-schema, regex, choice and grammar constraints (`46_I1` F9, F10; CL-587). One provider documents citations as incompatible with its structured-output mode (`48_I3` F7; CL-602).
- **Indirect prompt injection** is the native threat of retrieval-augmented apps; spotlighting cut attack success from > 50% to < 2% in its study (`46_I1` F11; CL-586).

### 2.5 Research agents

- **Orchestrator-worker with spend-driven quality.** One production system: token usage alone explains 80% of BrowseComp variance (95% with tool calls and model choice); multi-agent runs use ≈ 15× chat tokens and beat single-agent by 90.2% on an internal eval; effort rules (1 agent with 3–10 tool calls for simple facts; > 10 subagents for complex research); early failures included "spawning 50 subagents for simple queries"; resumable execution and rainbow deployments; a CitationAgent after the loop; a rubric judge "most consistent and aligned with human judgements" (`47_I2` F4; CL-594).
- **Context is a finite budget** ("context rot"): just-in-time references, compaction, structured notes, subagents that return "a condensed, distilled summary" (`47_I2` F5).
- **Test-time compute:** BrowseComp accuracy "scales smoothly with test-time compute"; best-of-N over 64 samples adds 15–25% because answers are "easier to verify than to find"; browsing raises calibration error (`47_I2` F6; CL-595).
- **Budget awareness:** more tool budget alone hits a ceiling; a budget tracker improves scaling; token budgets are "often impractical" to set in advance, so a tool-call budget is used (`47_I2` F7).
- **Injection design patterns:** plan-then-execute ("a prompt injection cannot force the LLM into executing a tool that is not part of the defined plan", though it may alter inputs), LLM map-reduce over isolated readers, dual LLM, code-then-execute; CaMeL solves 77% of AgentDojo tasks with provable security vs 84% undefended (`47_I2` F8).
- **Constrained decoding subsets:** all fields required, root an object, ≤ 5,000 properties and 10 nesting levels, ≤ 1,000 enum values, no `allOf`/`not`/`if`/`then`/`else` at one provider (`47_I2` F9; CL-596).
- **Suites:** WideSearch (best ≈ 5% success), FRAMES (0.40 → 0.66 with multi-step retrieval), GAIA (humans 92% vs 15%), ALCE (half of ELI5 answers lack full citation support), STORM (outline-first writing: +25% organisation) (`47_I2` F10). Another provider's deep-research API runs in the background with no clarification step and a prompt rewriter in front (`47_I2` F11).

### 2.6 Verified set collection, recall and monitoring

- **Two match designs.** A comparable product uses two-valued match conditions with a citations-and-confidence basis, a `discarded` state, explicit termination reasons (`match_limit_met`, `low_match_rate`, `candidates_exhausted`, …), and client-side refresh by exclude list; it charges "for work completed before cancellation" (`48_I3` F4).
- **Selective judging with escalation:** a judge that abstains below a calibrated threshold and escalates to stronger models gives a provable human-agreement level ("over 80% human agreement with almost 80% test coverage" with cheaper models) (`48_I3` F5; CL-603).
- **Recall and stopping.** Chao's estimator uses only singleton and doubleton frequencies and is a lower bound under heterogeneity; statistically valid stopping needs random sampling; "overshooting a recall target … is a major source of excess cost" (`48_I3` F6; CL-604).
- **Webhook conventions:** a stable message id as the idempotency key, signatures over id + timestamp + body, multi-day jittered retries (example ≈ 75 h), `410 Gone` disables, payloads usually < 20 KB, "thin" payloads (`48_I3` F8).
- **Wide collection is hard:** WideSearch's best system ≈ 5% success vs near 100% for cross-validating humans; search-augmented per-fact checking (SAFE) agrees with crowd annotators 72% of the time, wins 76% of disagreements, and is > 20× cheaper (`48_I3` F9).

### 2.7 Code context

- **Documentation-augmented generation** helps unseen and low-frequency APIs (DocPrompting +2.85 pass@1, 52% relative), but retrievers struggle with limited lexical overlap and generators fail to integrate more context (CodeRAG-Bench) (`49_I5` F4).
- **Structure-aware chunking** (AST: +4.3 Recall@5, +2.67 Pass@1) matters for source files; code retrieval is hard for current models (CoIR) (`49_I5` F5).
- **Hallucinations are partly deterministic:** ≥ 5.2% (commercial) and 21.7% (open-source) of generated packages are hallucinated, with 205,474 unique names, a "package confusion attack" vector; documentation lifts low-frequency API validity 38.58% → 47.94% but can drop high-frequency APIs by 39.02 points with a sub-optimal retriever (`49_I5` F6; CL-620, CL-621).
- **Version-conditioned generation** is a distinct hard task: GPT-4o pass@10 39.9% on 116 problems (`49_I5` F7; CL-622).
- **Version semantics are ecosystem-defined:** SemVer ("Major version zero … Anything MAY change at any time"), PEP 440 (epochs, post- and dev-releases, pre-releases excluded by default), Read the Docs `stable` = greatest stable semver release, Docusaurus `/docs/<version>/…` routing (`49_I5` F8; CL-624).
- **Registries are small and machine-readable:** PyPI 954,896 projects and 10,353,773 releases; crates.io 391,458 crates (2026-11-30); metadata is author-declared (`49_I5` F9; CL-623).
- **Code-search engines** index ngrams or trigrams plus symbols, dedup by content address (115 TB → ≈ 28 TB), keep commit-level consistency, and spend ≈ 100 ms of one core per query; error-tolerant incremental parsers yield symbols from fragments (`49_I5` F10; CL-625). Docs-context tools resolve a library first, then query it (`49_I5` F11). GitHub's REST limit is 5,000 requests/hour per token, and unlicensed repositories default to "no one may reproduce" (`49_I5` F12; CL-626).

### 2.8 Canonical numbers (literature and comparables; not ours)

| Quantity | Value | Source |
|---|---|---|
| Replay-engine history cap | 51,200 events or 50 MB | `45_I4` F1; CL-605 |
| Workflow-service history / payload | 25,000 events; 256 KiB | `45_I4` F2; CL-606 |
| Step-checkpoint throughput (vendor) | ≈ 1,000 steps/s per database vCPU | `45_I4` F3; CL-607 |
| Provider usage-report lag | ≈ 5 min, 1-minute buckets | `45_I4` F6; CL-609 |
| One top self-serve tier | 10⁷ ITPM / 2×10⁶ OTPM per class; $200k/month cap | `45_I4` F7; CL-610 |
| Prefix cache price | reads 0.1×; writes 1.25× / 2× | `45_I4` F8; CL-612 |
| Async lane discounts | 50% (24 h); 30–40% (2 h / 8 h) | `45_I4` F9; CL-613 |
| Sentences fully supported in production engines | 51.5% | `46_I1` F2; CL-582 |
| Post-hoc citation recall loss | −47% | `46_I1` F3; CL-583 |
| Right without sufficient context | 35–62% | `46_I1` F7; CL-584 |
| Spotlighting | > 50% → < 2% attack success | `46_I1` F11; CL-586 |
| Spend vs quality | tokens explain 80% of BrowseComp variance | `47_I2` F4; CL-594 |
| Best-of-N gain | +15–25% (64 samples) | `47_I2` F6; CL-595 |
| Injection-safe utility | 77% vs 84% undefended (CaMeL) | `47_I2` F8 |
| Wide collection success | ≈ 5% best (WideSearch) | `47_I2` F10; `48_I3` F9 |
| Selective judging | > 80% agreement at ≈ 80% coverage | `48_I3` F5; CL-603 |
| Package hallucination | ≥ 5.2% / 21.7% | `49_I5` F6; CL-620 |
| Context harm on frequent APIs | −39.02 points | `49_I5` F6; CL-621 |
| Version-conditioned pass@10 | 39.9% | `49_I5` F7; CL-622 |

### 2.9 Classic failure modes

| Failure | Mechanism | Defence family | Source |
|---|---|---|---|
| Double charge after a lost response | SDK default retries; re-dispatch after a crash | one retrying layer; step keys; held reservations | `45_I4` F6, D7, DD1 |
| Overspend under parallelism | estimated reservations | upper-bound conditional reservations | `45_I4` F5, DD1 |
| Spend continues after cancel | non-heartbeating work; notifications ignored | log-first cancel, fence, explicit abort | `45_I4` F1, F6, DD3 |
| History cap blown by payloads | replay history holds data | ledgers plus references | `45_I4` F1, DD2 |
| Self-inflicted 429s; ramp-limit 429s | ignoring provider accounting rules and ramp limits | mirrored buckets per rule; paced ramps | `45_I4` F7, DD4 |
| Retry loop on a spend cap | treating it as a rate limit | pool outage, never retry | `45_I4` F7, DD4 |
| Cross-tenant cache timing channel | shared prefix caches | tenant boundary marker; salts | `45_I4` F8, DD6 |
| Fabricated or wrong citations | prompted citation; post-hoc citing | server-resolved ids; per-statement support check | `46_I1` F2, F3, F12 |
| Confident wrong answer instead of "not found" | models hallucinate more than abstain | status from verified coverage | `46_I1` F7 |
| Agent runs forever | model-declared "done" | code-owned caps and stops | `47_I2` F4, F7 |
| Plausible fabricated field | constrained decoding fixes shape, not facts | assembly from evidence | `47_I2` F9; CL-590 |
| Injected page steers tools or exfiltrates | data and instructions share a context | isolated readers; fixed tool sets; URL provenance | `47_I2` F8 |
| Paying a frontier model per candidate per criterion | no cascade | cost-ordered selective judging | `48_I3` F3, F5 |
| Recall claimed from the result set | heterogeneity; dependent routes | labelled lower bounds; certified sampling | `48_I3` F6 |
| Wrong-version or harmful code context | memorised APIs; weak retriever | version intervals; omission; harm metric | `49_I5` F6, F7 |
| Typosquatted package installed by an agent | generated or unverified names | extractive packs; catalogue check | `49_I5` F6 |

---

## 3. Exa's position (evidence-labelled, dated)

**DOCUMENTED** (E2; Exa docs retrieved 2026-11-29/30):
- **Agent API.** The run id comes first (`agent_run.created`, "Save the run ID as soon as the request is accepted"); events of one research step share a `callId`; `agent_run.source.added` is "a live preview" while `output.grounding` is authoritative; some trace descriptions "can arrive after the source or tool event they describe"; replay "sends the events stored at request time and then closes"; "ZDR runs do not retain events and cannot be replayed" (`45_I4` F12; `47_I2` F1; CL-614).
- **Efforts and prices.** `minimal` $0.012, `low` $0.025, `medium` $0.10, `high` $0.50, `xhigh` $1.00 per request; `auto` metered to a default $5 cap; `ultra` metered to a default $20 cap; ACU $0.10, search $0.005, email $0.02, phone $0.07; for fixed efforts `maxCostDollars` caps only contact enrichment after subtracting the price; Ultra budgets $1–100 (default $20) and 300–10,800 s; "As a run approaches either limit, the agent stops starting new work and returns what it has found"; stop is billed "for usage up to the stop"; eight stop reasons (`47_I2` F1; CL-589; `45_I4` F12).
- **Agent output.** "Schema adherence validates shape, not facts"; nulls are allowed even for required fields; `schema_satisfied` "does not guarantee strict validation"; `cannot_verify` (failed inspection) is distinct from `absent` (negative evidence); an unsatisfiable schema fails with `400 INVALID_OUTPUT_SCHEMA` (`47_I2` F1; CL-590, CL-591).
- **Answer.** `{answer, citations[], costDollars}`; `citations` are "Search results used to generate the answer" (document-level, no per-statement mapping); SSE chunks `text-delta | citations | cost | error`, **no reset chunk**; models `exa | exa-pro | exa-research | exa-fast`; draft-07 `outputSchema` with no documented limits (`46_I1` F1; CL-579).
- **Search synthesis.** `grounding[{field, citations[{url, title}], confidence ∈ low | medium | high}]`, where `confidence` is "Model-reported reliability for this field"; the stream has one `stream-reset` chunk; the FAQ says the application "and its language model remain responsible" for presentation (`46_I1` F1; CL-580, CL-581).
- **Websets.** "`count` is a target, not a guarantee"; only all-criteria matches become items; `criteria[].successRate`, `progress{found, analyzed, completion, timeLeft}`, `recall.expected{total, confidence, bounds}` with `reasoning`; `scope[].relationship{definition, limit 1–10}`; `behavior: override | append`; `sourceEntityId`, `scopeId`; evaluations `{criterion, reasoning, satisfied: yes | no | unclear, references}`; duplicates between imports and discovery are "automatically handled"; pricing $0.10/ACU + $5 per 1,000 searches, contacts per value found, "A search that finds few or no matches is still billed" (`48_I3` F1; CL-597, CL-598).
- **Monitors.** Seen results are removed; interval ≥ 1 h anchored to creation, "may be delayed by up to 30 minutes"; runs "do not overlap … Exa cancels the previous run"; HTTPS only, no redirects; signature `t=…,v1=…`; Websets monitor crons at most daily, `behavior.type` the constant `search`, yet `MonitorRun.type ∈ {search, refresh}` (`48_I3` F2; CL-601).
- **Code context.** "`POST /context` (Exa Code) is deprecated. Use `/search` with `contents.highlights` and assemble `results[]` into context in your application"; the token budget becomes the application's job; "Include the release channel or version when compatibility matters"; deprecated APIs "remain available unless otherwise noted" (`49_I5` F1; CL-617).
- **Agent skills** (09_A8 F22): agent searches use `auto` + highlights + `objective`, and Websets map onto Agent runs (`count` → `maxItems`, criteria → constraints) (`47_I2` §8; `48_I3` §0.1).

**DISCLOSED** (E1, dated):
- 2026-06-16, Exa Agent post: the agent "divides the task into many subtasks and assigns subagents" and "uses a fusion of frontier and cost-effective models"; highlights cut tokens "up to 94%"; row-level success for lists because cell-level F1 "rewards isolated enrichment values" (`47_I2` F2; CL-592).
- 2026-09-25, Ultra post: "coordinates many agents across thousands of sources"; frontier intelligence "where a task needs it and faster models where they are enough" (`47_I2` F2).
- 2026-10-08, ATLAS: 547 demand-seeded wide-and-deep tasks; "no agent run costing less than $1 per task achieved a row F1 over 0.5"; the best reaches 0.66 at $8.92 and 18 minutes; hiding 7 of 10 results halves ATLAS but leaves 81–89% on three public suites; memorisation 9% vs 48–61%; ≈ $0.24 to grade 547 tasks; regenerated "every 3–6 months" (`47_I2` F3; CL-593).
- 2026-11-17, Websets V2: 454 candidates for 100 matches; "over 6,000 candidates, but only 19 met every criterion"; "Accuracy and recall have both improved by 20%" (`48_I3` F1; CL-104).
- 2026-10-29, Monitors v2: retrieve over a cadence window → drop seen pages → four checks (relevance, source legitimacy, new information, event timing) → compose; "only call[s] your agent when something actually changes"; $2 per 1,000 runs (`48_I3` F2; CL-600).
- 2025-09-25, exa-code: hybrid search over "1B+ webpages", examples "extracted … and reranked … using an ensemble method", "a few hundred tokens", "Otherwise, we return full documentation pages", "a dedicated code-example index sourced from GitHub and Exa's web index, as well as code-specific retrieval models" (`49_I5` F2; CL-618).
- 2026-03-23, WebCode: a "dedicated ingestion pipeline focused on fresh, clean results"; four evaluation layers; discriminative groundedness because correctness clusters at ≈ 86% (`49_I5` F3; CL-619).
- 2026-04-22: highlights are the substrate inside `/answer` (CL-038; `46_I1` F1).
- Earlier: a partner-written 2025-06 account of the retired research endpoint used a graph-framework planner (`04_A4` #15); 2025-01, inference split between an own cluster and a cloud (`04_A4` #8) (`45_I4` §8; `47_I2` §8). Websets sits on a database of "1B+ people, 70M+ companies, 1.2B+ products, and 500M+ research papers" (01_A7 F13; `48_I3` §8). Exa trains research models (04_A4 row 33), which HD-9 excludes for us (`47_I2` §0.1).

**INFERRED:**
- Exa's Websets prices imply very few LLM tokens per candidate: ≤ $8×10⁻⁵ of retail compute per candidate on the hard example, ≈ $2×10⁻⁴ on the easy one (`48_I3` F3; CL-599).
- The exa-code example machinery moved inside highlight selection when `/context` was deprecated about seven months later (`49_I5` F2).
- The SDKs type only `exa | exa-pro` for Answer, which suggests those two aliases dominate (`46_I1` §1.2, via 09_A8 F7).
- E6 only: Flyte forks suggest batch orchestration (09_A8 F21; `45_I4` §8).

**UNKNOWN** (`45_I4` §8, reference product; `46_I1` reference product; `47_I2` reference product; `48_I3` §8; `49_I5` §8):
- the job runtime, its ledgers and its quota handling (09_A8 F20);
- whether Answer verifies per sentence; the models per alias; the abstention policy; inline citation rendering (OQ-263) and Answer schema limits (OQ-264);
- the Agent planner, stop rules, schema assembly and model mix;
- the Websets verifier, abstention rule, recall method and dedup mechanism; the meaning of `refresh` runs and `webset.paused` (OQ-283); whether empty monitor runs send webhooks (OQ-282);
- how version intent is handled today in code context, and whether the 2025 dedicated example index still exists.

**Known divergence:** Exa keeps deprecated APIs available "unless otherwise noted"; B1 returns 410 for `/context` (CF-148, resolved as an intentional non-goal).

---

## 4. Our position

### 4.1 The agentic layer on one page

```
 CLIENTS ─▶ J1 gateway (keys, AdmissionContext, Idempotency-Key) ─▶ synchronous: H2 plan templates │ durable: I4 create txn
                                                                                                    │ (idempotency · concurrency ·
 SYNCHRONOUS (deadline-bound; inside H2's executor)                                                 │  envelope lease · created event)
  I1 Answer = H2 template per alias (fast lite · standard auto · pro deep-lite loop · research deep loop), ONE read set
     → H4 rank → H5 hydrate + deny → ContextPack (CT-242) ─┬─ empty? → deterministic "not found", no LLM
                                                            └─ Synthesize (CT-246) via LLM gateway (CT-270)
     → statements → GroundingVerifier (CT-247): T0 structure · T1 literals · T2 NLI 0.4B (read pool) · T3 judge (pro/research)
     → emit: Answer = sentence-gated · Search = free + ≤ 1 reset · buffered = ≤ 1 repair → drop/null, disclosed (CT-251)
  The same engine serves Search outputSchema, deep-lite/deep finals, Monitor compose, Agent final (optional)
  I5 code context = QC-09 policy bundle over Search + ContextPack policy code@v (CT-282); no endpoint (/context → 410)
     CodeIntent (CT-281) · PackageCatalogue@gen in R (CT-280) · code_facets / code_examples columns (CT-278/279)

 DURABLE (job-bound; I4 runtime per region, never in serving frontends)
  job store (sharded by team): jobs · steps · attempts · billable + COGS ledgers · kind ledgers · events · schedules
  controllers = pure decide(job, ledgers, version) ─▶ step protocol: intent+reserve ▶ dispatch(key) ▶ settle+commit (fenced)
   ├─ I2 agent_run: A0 compile schema + EffortProfile (CT-252) → A1 TaskSpec → A2 plan-as-data (CT-253) → A3 branch waves:
   │     search (H2 JOB) · KE cursor · read · live fetch (URL provenance) → ISOLATED readers → Findings (CT-254) → cells (CT-255)
   │     → A5 stop ladder (caps · reservation fit · coverage · exhausted · no novelty) → A6 assemble from cells + ground + validate
   ├─ I3 Websets search: plan (CT-260) → routes (ke_scan · entity_vector · web_hybrid · relation_hop · import_frame)
   │     → keys (entity link · KE id · Resolve yes · URL+type) → dedup → frontier → S0 predicates · S1 small screen · S2 escalate
   │     → all-yes + cited → item (CT-263) → enrichment (KE-first, CT-264) → recall (CT-266) → stop (target · exhausted · low yield · credits)
   ├─ I3 Monitor run: window (r_prev, r_now] (CT-076, CT-268) → drop seen/cluster (no LLM) → 4-check judge → compose → one commit
   └─ Batch item (C2): BATCH criticality; discounted async lanes allowed
  event relay: logged events (gap-free seq, SSE id) · ephemeral ticks (no id) · webhooks (7 attempts ≈ 21 h)
  tools: H2 JOB entry point (CT-272), own read set per call · C6 live fetch · F5 cursor · Connect

 LLM GATEWAY (per region; shared by H2, I1, I2, I3, monitors): admit (criticality, deadline, ZDR/region filter)
   → route by model class within a K1-gated equivalence set (CT-275) → reserve upper bound → dispatch (SDK retries off)
   → classify ok | failed_definite | uncertain → one retry layer / in-class failover → settle + COGS record (CT-277)
   quota broker: leased slices per pool, interactive ≥ 0.70, provider accounting rules, ramp pacing · prefix + tenant salt
   → external providers (≥ 2, negotiated) · self-hosted lanes on E3 (CT-016) · async lanes (BATCH only)
```

The paragraph version:
- **Answer is a plan, not a service; the synthesis engine is the product.** One read set, one pack, one engine, five callers (`46_I1` D1; REQ-I1-01, REQ-I1-02).
- **Every paid call is a step with three phases, on two ledgers.** Customers are billed once per logical step; we pay for every attempt (`45_I4` D2, D3).
- **The model proposes; code disposes.** Plans are data, caps and stops are code, structured fields are assembled from evidence, and statuses come from verification (`47_I2` D1, D4, D6; `46_I1` D6).
- **Abstention is a value, not a failure.** `insufficient_evidence`, `cannot_verify`, `unclear`, `unknown` version and `LOW_CONFIDENCE_CONTEXT` are all first-class (`46_I1` D6; `47_I2` DD4; `48_I3` D4; `49_I5` D3, D9).
- **Agents are clients of the serving stack.** Jobs search through H2 at JOB criticality with their own read set per call, so removal, filters and lineage are identical to interactive search (`45_I4` D6; `47_I2` D7; `48_I3` D2).

### 4.2 Decisions

The decisions are note decisions; ADRs are created later in the program. DI ids are the design inputs they produce. Bold marks the load-bearing ones.

**I4 — durable runtime and LLM gateway** (`45_I4`)
- **D1. One durable runtime; state-derived controllers over typed ledgers.** A per-kind pure function of the job record, its ledgers and a pinned controller version; recovery re-reads the ledgers. Engine-agnostic: X3 may host the controllers on a durable-execution engine that keeps payloads by reference. Rejected: event-sourced code replay as the source of truth (a hard Websets search carries ≈ 60 MB against a 50 MB history cap; determinism across deploys on 3-hour runs), super-step snapshots (O(state) per step), plain queues (HD-7's rejected option) (`45_I4` D1, DD2; INV-142).
- **D2. The step protocol.** P1 intent + reservations (conditional on lease generation and a non-terminal state) → P2 dispatch with `(job_id, step_id, attempt)` → P3 settle, select the first-committed attempt, post billable units, append the event, all fenced; results persisted by content address before use (`45_I4` D2, §5.3; REQ-I4-03).
- **D3. Two ledgers with upper-bound reservations, a finish reserve, held uncertainty and log-ordered billing.** Billable: one reservation per logical step. COGS: one per attempt. Reservations are upper bounds (input counted, output capped by `max_output_tokens`, price pinned), so N parallel steps cannot overspend. Uncertain attempts stay **held** until the provider response or the per-(pool key, minute) usage report reconciles them; holds never auto-release. Billable = units posted by steps committed before the first terminal or cancel event (`45_I4` D3, DD1; INV-138, INV-139; DI-385).
- D4. Job envelopes are leases from J1's credit ledger, settled at terminal and ≥ every 60 s; only amounts and ids cross regions (`45_I4` D4; DI-388).
- **D5. Cancellation is log-first, fenced and propagated.** The cancel event commits before acknowledgement (≤ 1 s p99); no dispatch after it; the gateway aborts the job's streams and calls a provider's cancel where one exists (≤ 5 s p99); late results are orphans, stored and attributed, never billed. Stop (high/xhigh/ultra) enters the finish phase; disconnects never cancel a job (`45_I4` D5, DD3; REQ-I4-12, REQ-I4-13).
- D6. Jobs reach retrieval only through H2's internal entry point at JOB or BATCH criticality, with per-job (16; ultra 32) and per-tenant (≤ 10% of the job partition) caps (`45_I4` D6; CT-272; DI-387).
- **D7. The gateway routes by model class within K1-gated equivalence sets, filters by compliance, and is the only retrying layer.** Provider SDK retries off; fallback in class and recorded; a cross-class downgrade only for DEGRADABLE callers, recorded and disclosed (`45_I4` D7; INV-140; CT-275).
- **D8. A regional quota broker leases slices per pool** (provider × organisation/project/workspace × class × region, separate per criticality and compliance profile), guarantees the interactive partition ≥ 0.70, lets jobs borrow revocably (≤ 1 s), models each provider's accounting rule and paces ramps; spend-cap 429s are pool outages (`45_I4` D8, DD4).
- D9. Prefix and KV caching with a tenant boundary marker and per-tenant salts; a job-scoped step memo keyed `H(definition digest, inputs, model-class version)`; **no generative response cache at C0** (`45_I4` D9, DD6; but see CF-135 and `46_I1` D11).
- D10. Discounted asynchronous lanes for BATCH criticality only, never for interactive or data-retaining ZDR work (`45_I4` D10).
- D11. Logged events with gap-free ids; ephemeral ticks without ids; webhooks at least once, 10 s timeout, retries at 1 min, 5 min, 30 min, 2 h, 6 h, 12 h (7 attempts, ≈ 21 h); closes OQ-043 (`45_I4` D11; CT-060).
- D12. Schedules from a sharded due-time table, fire key `(monitor_id, scheduled_instant)`, jitter over the slack, single-flight, skip-and-fold past slack (`45_I4` D12; CT-276).
- D13. One job store per region, sharded by `team_id`, zone-synchronous (RPO 0 in region), read-your-writes; no cross-region job failover at C0; retention events 60 days, step blobs 30 days; ZDR: no events, outputs 24 h, intermediate state crypto-shredded (`45_I4` D13; OQ-286).

**I1 — Answer and the shared synthesis engine** (`46_I1`)
- **D1. Answer is a synchronous H2 plan template over one read set; the engine is a library-plus-operator** (`Synthesize`) called by every synchronous caller and as a step by I2/I3 jobs. Rejected: Answer as an I4 job (adds durable state to a 2 s request and to ZDR Answer), a separate service over the public API (loses the single read set) (`46_I1` D1).
- **D2. Evidence-first generation from the ContextPack with model-emitted cite ids resolved by the server.** A URL the model writes is not a citation. Provider block citations are an accelerator, not the mechanism (`46_I1` D2, §6.1; INV-128).
- **D3. A statement-level grounding cascade:** Tier 0 structure (markers resolve; quotes verbatim) → Tier 1 literal containment of numbers, dates, amounts and names → Tier 2 an off-the-shelf 0.4B NLI cross-encoder (support of the concatenated cites; contradiction per cite), Platt-calibrated, `verifier@1` thresholds 0.70 / 0.40 / contra 0.60 → re-attribution to ≤ 2 alternative segments → citation-precision pruning → Tier 3 an LLM judge for `pro`/`research` only. Sentence = claim at C0; atomic facts are K1's offline unit (`46_I1` D3, §6.2; INV-127; DI-360).
- **D4. Unsupported content is never delivered:** re-cite → one revision where the contract allows → drop prose or null the field; every action recorded and disclosed in `extended` (`46_I1` D4).
- **D5. Sentence-gated streaming on Answer** (its SSE has no reset), free streaming with ≤ 1 reset on Search; one final `citations` chunk; **billing at the `citations` chunk**; a disconnect before it is unbilled (`46_I1` D5; DI-366).
- **D6. Three statuses from verified coverage** (`answered` if ≥ 90% of checkable statements and the first are supported; `partial`; `insufficient_evidence`), with an LLM-free empty gate when no segment clears the relevance floor; conflicts presented with dates under `SOURCES_CONFLICT` (`46_I1` D6).
- D7. Alias profiles (closes OQ-242): `fast` (lite, 3k pack, 400 out, 8 s), `standard` (auto, 6k, 800, 20 s; p50 2 s / p99 6 s / TTFT 1.2 s), `pro` (deep-lite loop, 12k, 1,500, 45 s), `research` (deep loop, 24k, 3,000, 90 s, judge); **no cross-class downgrade** (`46_I1` D7; CT-248).
- D8. Field `confidence` derives from the calibrated verifier (high ≥ 0.9 support, medium ≥ 0.7, low otherwise or null): same enum as Exa, compatible semantics (`46_I1` D8).
- D9. Schema leaves are augmented with a `cites` array whose items are an **enum of the pack's cite ids**, enforced by constrained decoding on self-hosted or warm-schema deployments; JSON mode + validation + one retry otherwise; Answer schema limits 25 properties / 3 levels (PROPOSED) (`46_I1` D9; DI-362).
- D10. Spotlighting, fixed precedence (policy > customer `systemPrompt` > pack), an independent verifier that never sees the policy, and link hygiene (`46_I1` D10; INV-129).
- D11. Answer joins H2's tenant- and release-scoped exact-repeat cache for non-ZDR tenants, with deny re-checks at hit (`46_I1` D11; CF-135).
- D12. Compat `citations[]` lists only cited results in first-citation order; `extended` adds offset attributions (`46_I1` D12).
- D13. One text-free (under ZDR) `SynthesisRecord` per synthesis; groundedness and correctness reported separately (`46_I1` D13; CT-250).

**I2 — deep research agent** (`47_I2`)
- **D1. An orchestrator over typed ledgers:** plan-as-data (append-only plan versions), branches (subagents) inside one job, an evidence ledger, a target table; consolidation per branch completion; the lead's context is *rendered from the ledgers*, never a transcript. Rejected: a single ReAct transcript (context rot, replay divergence, injection channel), free-text subagent reports (provenance loss) (`47_I2` D1, DD1).
- **D2. Efforts are versioned `EffortProfile`s** with hard caps on tokens, searches, page reads, live fetches, LLM turns, wall clock, branches, in-flight tools and COGS, plus a model mix; fixed efforts are fixed-price contracts with COGS ≤ ρ·price (ρ = 0.6, PROPOSED); `auto` is an escalation ladder; `ultra` is metered with a soft deadline (`47_I2` D2, §1.2, DD2; CT-252; DI-369).
- **D3. Readers are isolated map calls** (one source's passages, a schema slice, no tools) returning typed findings; the lead sees findings and references, never pages (`47_I2` D3; INV-131).
- **D4. Structured output is assembled from cells;** the model may select and normalise among evidenced values but cannot introduce one; nulls and cell statuses (`null_unsupported | absent | cannot_verify | contradicted`) are first-class (`47_I2` D4, DD4; INV-130).
- D5. The output schema is compiled at admission (satisfiability, a decodable projection per model class, full-draft validation post hoc) (`47_I2` D5; CT-256).
- **D6. The controller owns stopping:** cancel → stop → hard caps → reservation fit → coverage complete → exhaustion (only at `high`+) → no novelty → refine; finish reserve = max(10% of the ceiling, the profile's p95 finish cost) (closes OQ-290); Exa's eight stop reasons on the wire, the basis in `extended` (`47_I2` D6, DD3; INV-132).
- D7. Retrieval through the serving stack: `auto` + objective + highlights by default, KE enumeration first for typed lists, **no nested synchronous `deep`** (`47_I2` D7).
- D8. Ledger-bound citation markers, I1's sentence-level support check, confidence from evidence structure (independent registrable domains and content clusters, primary sources, agreement), outline-first text (`47_I2` D8; CT-258).
- D9. Injection and exfiltration controls are data-flow rules: fixed tool sets per plan, read-only tools, **URL provenance for live fetch** (`47_I2` D9, DD5).
- D10. `previousRunId` and `input.data` reuse evidence by reference, never re-billed (`47_I2` D10).
- D11. Model classes per role (frontier planner and synthesizer at `high`+; small readers, verifier, normaliser, grounder) (`47_I2` D11).
- D12. Evaluation with two harnesses (a fixed reference loop measuring retrieval; the product agent measuring the controller), dimensioned suites, deterministic graders first, memorisation and degraded-search validity checks, per-effort cost-quality gates (`47_I2` D12, DD6).
- D13. Agent events: `callId` = `H(job, branch, step)`, previews vs authoritative grounding, trace descriptions as separate later events, ticks without ids (`47_I2` D13; CT-257).

**I3 — Websets and Monitors** (`48_I3`)
- D1. Websets are I4 job kinds behind a compat façade (search, enrichment, import, monitor run each a job with its own controller); one collection engine shared with I2 list-building; Webset status derived from children (`48_I3` D1).
- **D2. Discovery is a typed union of routes** with yield-weighted budget (10% exploration floor) and Webset-wide candidate dedup before any paid step (`48_I3` D2).
- **D3. Item identity:** an effective entity key from entity-link rows, KE routes or Resolve `match: yes` (read-only, never mints), else canonical URL + type; versioned corrections on `EntityMerged`/`EntitySplit` (answers OQ-193) (`48_I3` D3, DD3; INV-134).
- **D4. A three-stage, risk-controlled verification cascade; `unclear` is calibrated abstention.** Stage 0 compiled KE predicates under open-world semantics (never `no` for an unknown attribute); Stage 1 one self-hosted small-model screen of all criteria over a ≤ 600-token pack, log-probability confidence, per-slice thresholds for `yes` ≥ 0.95 and `no` ≥ 0.98 precision; Stage 2 targeted evidence and a stronger class for unresolved criteria only (`48_I3` D4, DD2; INV-133).
- D5. Citation validity checked server-side on our own passage ids; wire `references` serialised from validated ids (`48_I3` D5).
- D6. The verdict ledger: reuse only when (criterion digest, evidence digest, verifier policy) all match; `successRate` = `yes` ÷ evaluated (`48_I3` D6; INV-135).
- D7. Enrichment KE-first, then typed extraction with cited, validated, multi-valued results; contacts billed only when validated and never written to the KE (`48_I3` D7; INV-137).
- **D8. Yield, cost and recall estimation:** preview estimates; Beta posteriors per route; recall by exact KE count, a capture–recapture lower bound (≤ `medium`, needs f₂ ≥ 5), or a yield curve (`low`), always naming the method (`48_I3` D8, DD5).
- D9. Budgets and billing ride I4's two ledgers; charge for work, never twice; out of credits → `canceled` / `out_of_credits` with items kept (`48_I3` D9).
- D10. Item commit and `webset.item.created` share one transaction; `webset.search.updated` is logged and coalesced (resolves CF-142) (`48_I3` D10).
- D11. Imports resolve rows in tenant scope into an import frame used to enrich, scope, exclude or relationship-hop (`48_I3` D11).
- **D12. Search Monitors on release-clock windows** with document novelty (seen-set by `doc_key` and duplicate cluster, no model) before story novelty (a four-check judge); empty runs make no LLM call and, by default, send no webhook; no re-delivery by default (answers OQ-045) (`48_I3` D12, DD4; INV-136).
- D13. Websets monitors: `search` runs append and skip unchanged candidates; `refresh` (extended, C2) re-verifies only cells whose evidence version vector moved (pull at run time) (`48_I3` D13).
- D14. HD-8 write-back (C3): opt-in, public cited evidence only, de-identified, ≥ 24 h delay, lower trust; never establishes a fact or an identity merge alone (`48_I3` D14; CT-269).
- D15. Isolation and fairness: JOB criticality; per search ≤ 16 tool calls and ≤ 32 verifications in flight; per team `maxConcurrent`/`maxQueued`; deficit round robin across searches (`48_I3` D15; but see §9.4 X-1).

**I5 — code context** (`49_I5`)
- D1. No endpoint: a QC-09 policy bundle over Search plus ContextPack policy `code`, with a documented client recipe (`49_I5` D1; CT-285).
- **D2. Registry metadata enters the KE as a vendor-like source** and is served as a published `PackageCatalogue@gen` component bound to `R` (≈ 3 GB per node, all ecosystems) (`49_I5` D2; CT-280).
- **D3. Version attribution is ordered evidence over intervals** (R1 versioned URL segment … R7 third-party text with a temporal bound), with alias resolution at `t_fetch`, the catalogue cut in the artifact key, and `unknown` never coerced (`49_I5` D3, §6.2; INV-144).
- **D4. Version intent is a ranking feature and a label, never an inferred filter on Search:** +2 MATCH / +1 NEAR / 0 UNKNOWN / −2 MISMATCH; NEAR collapses to MISMATCH for major 0; `strict` only from an explicit caller signal, disclosed (`49_I5` D4).
- D5. Code-aware lexical analysis (sub-tokens *and* whole identifiers, version strings, a `code_symbols` field) and implicit package resolution in H1 that requires a corroborating code cue (`49_I5` D5).
- D6. Examples are annotations over H5 units at C1; a dedicated example index is C2, gated by S-QC09 document-level example recall (cost ≈ 20 GB RAM is not the blocker) (`49_I5` D6).
- D7. An error-tolerant incremental parser for `parse_ok` and symbols; AST chunking only for repository source at C2 (`49_I5` D7).
- **D8. Example ranking is a CPU ensemble over H5's light scores;** a heavy rerank (19.5 GPU-ms per request, ≈ +33 provisioned GPUs, ≈ $166k/month) is rejected at C1 (`49_I5` D8; CL-627).
- **D9. Policy `code@1`:** coverage pass per symbol → sufficiency test → example fill or documentation fallback → **selective omission** with `LOW_CONFIDENCE_CONTEXT` → labelled elision; median ≤ 1,000 tokens for single-API intents (`49_I5` D9).
- D10. Release-triggered recrawl with a composite lane `LR` (p50 ≤ 2 h, p99 ≤ 24 h, PROPOSED) (`49_I5` D10).
- D11. Repository content by polite crawl, scoped by registry links and demand; licence flags; source files at C2 (`49_I5` D11).
- D12. Hallucination-aware evaluation: deterministic first (H-PKG), discriminative groundedness, execution on post-cutoff tasks, four negative controls, a context-harm metric (`49_I5` D12; CT-284).
- D13. Package-reference verification and extractive-only packs (`UNVERIFIED_PACKAGE`) (`49_I5` D13; INV-143).

### 4.3 The ten patterns the five notes converged on

1. **Reserve before you spend; bill once; pay for every attempt.** I4's two ledgers carry I1's repairs and judge calls (`46_I1` D4, §6.5), I2's priced efforts (`47_I2` D2), I3's per-candidate stages (`48_I3` D9) and I5's eval harness (`49_I5` §6.8).
2. **Citations are server-resolved ids, validated after generation.** I1's cite ids into the pack, I2's ledger-bound `source_id` markers, I3's ContextPack cite ids behind Exa's `{title, snippet, url}`, I5's extractive packs (`46_I1` D2; `47_I2` D8; `48_I3` D5; `49_I5` D13).
3. **The model proposes, code disposes.** Statuses from verified coverage (I1), stops and assembly by the controller (I2), verdict acceptance by calibrated thresholds (I3), version state by rules (I5) (`46_I1` D6; `47_I2` D4, D6; `48_I3` D4; `49_I5` D3).
4. **Abstention is a first-class value.** `insufficient_evidence` / `partial` (I1), `cannot_verify` ≠ `absent` (I2), `unclear` (I3), `unknown` version and `LOW_CONFIDENCE_CONTEXT` (I5), all under INV-15 (`46_I1` D6; `47_I2` REQ-I2-12; `48_I3` REQ-I3-08; `49_I5` INV-144).
5. **Cost-ordered cascades, deterministic first.** I1 Tier 0 → 1 → 2 → 3; I3 Stage 0 → 1 → 2; I5 H-PKG before LLM judges; I2 deterministic graders before a judge (`46_I1` D3; `48_I3` D4; `49_I5` D12; `47_I2` D12).
6. **Untrusted text is data.** Spotlighting and precedence (I1), isolated tool-less readers and URL provenance (I2), quoted visible spans and closed enums (I3), extractive packs and hidden text yielding no units (I5) (`46_I1` D10; `47_I2` D9; `48_I3` DD2; `49_I5` §6.9).
7. **Agentic products are clients of one serving stack.** H2 at JOB criticality with one read set per call; no job-owned retrieval path; no nested `deep` (`45_I4` D6; `47_I2` D7; `48_I3` D2).
8. **Replay from state, not from transcripts.** Controllers re-read ledgers (I4); the planner's context is a projection of ledgers (I2); verdicts and items are ledger rows (I3) (`45_I4` D1; `47_I2` DD1; `48_I3` §8).
9. **Cache prefixes, never generations across tenants.** Prefix and KV caching with tenant boundaries; a job memo; at most H2's tenant- and release-scoped exact repeats for Answer (`45_I4` D9; `46_I1` D11; CF-135).
10. **Fail loud, compat exact.** Typed stop reasons, notices, recall methods, version labels and drop disclosures live in `extended`; compat shapes stay exact (INV-18) (`45_I4` §11; `46_I1` REQ-I1-13; `47_I2` §11; `48_I3` DD3; `49_I5` REQ-I5-15).

### 4.4 System-shape consistency check (Q-21) against HLD v1

| HLD v1 hop or box (`Y2` §4.1–§4.3, §5.3, §10) | What the I notes specify | Consistent? |
|---|---|---|
| AGENTIC box "owns no index" | no agentic index; I5's C2 example index would be a G5 build from an existing column, gated (`49_I5` D6) | **yes** |
| I1 Answer: "thin synchronous orchestration: Search → hydrate → the shared synthesis engine → citations" (CT-031) | an H2 plan template per alias; one engine for Search, Answer, deep finals, Monitors (`46_I1` D1, D7) | **yes**; `pro`/`research` route through the deep loops (CF-136) |
| I2 box: "Agent runs · deep-lite / deep loops" | I2 owns Agent runs only; the deep loops are H2/H4's (41_H2 REQ-H2-24; CT-235), and I2 explicitly never calls synchronous `deep` (`47_I2` §0.1, D7) | **no (wording)**: the HLD box should drop "deep-lite / deep loops" from I2 (§9.4 X-8) |
| I3 Websets as a façade over I4 (G1 B3) | Websets kinds on I4 with one shared collection engine (`48_I3` D1) | **yes** |
| I5 "a query class + corpus, no endpoint" | a QC-09 policy bundle; `/context` → 410 (`49_I5` D1) | **yes** (CF-148 recorded) |
| I4: ONE job model (CT-047), budgets reserved, events + replay, webhooks (CT-060), Monitor window (CT-076) | CT-047 refined with internal fields; two ledgers; event relay; D11 webhook numbers; window co-owned with I3 (`45_I4` §3) | **yes** |
| I4 LLM gateway → external/self-hosted (Q-30) | the gateway is shared with H2 and I1 and is the only generative egress (`45_I4` D7; REQ-I4-18) | **yes**; ownership by I4 (OQ-293) |
| O3 job create: idempotency, budget at admission, run id first | one create transaction including the envelope lease (`45_I4` §5.2; REQ-I4-02) | **yes** |
| O4 I4 step → serving: each tool call binds its own read set | H2 internal entry point CT-272, token on the step (`45_I4` D6) | **yes** |
| O5 I4 → LLM gateway / model plane: reserve, then settle; uncertain attempts keep their reservation | the step protocol and holds (`45_I4` D2, D3) | **yes** |
| O6 I3 → KE cursor, `CURSOR_VERSION_EXPIRED` → re-pin with entity-id dedup | REQ-I3-06 | **yes** |
| O7 Monitor run → serving on release ids | release-clock windows, but **no producer stamps `first_visible_release`** (`48_I3` F10; CF-141; CT-268) | **yes in shape; a gap** (§9.4 X-13) |
| O8 I4 → client: gap-free `seq`, `Last-Event-ID` replay, disconnect never cancels, signed webhooks | logged events + id-less ticks; webhooks D11 (`45_I4` D11) | **yes**; Answer (synchronous) aborts on disconnect (§9.4 X-12) |
| Model-serving plane (owner E3 per G1 C5): read pool for encode, rerank, highlights | adds the `verify` role (≈ 37 GPUs) and self-hosted `verify-small`/`extract-small` LLM lanes (≈ 65–108 H100s) (DI-365, DI-386) | **yes in shape; new GPU lines** (CF-144, RK-169) |
| HD-8 write-back (C3) → observation layer | opt-in, de-identified, `agent_job` lower-trust source (`48_I3` D14) | **yes** |
| K3 removal reaches job outputs (G1 B11) | redaction at read and purge to blobs (REQ-I4-31); deny re-checks in I1, I2, I3, I5 | **yes** |
| §6.2 agentic numbers: 360 concurrent runs, 1,000 Websets, 10⁶ monitors, 8.0×10¹¹ tokens/day | the notes keep these as the design point and refine them (§6.8) | **yes**; the token mix and the Agent sizing move (CF-137, CF-139; §6.8) |

**Verdict.** Stream I keeps HLD v1's shape. It fills the agentic box's internals, adds two GPU lines to E3's plane, and corrects one diagram label (the deep loops belong to H2/H4, not I2). No HD is contradicted.

### 4.5 First-principles internals (Q-5) and where Exa's mechanisms enter

Every mechanism above was chosen from E4 families (§2); Exa's specifics are comparison material only. Exa evidence shaped decisions through **contracts and disclosed economics**, not mechanisms:
- **No reset chunk on Answer** forces sentence gating; the **one `stream-reset` on Search** permits free streaming with one repair (`46_I1` F1, D5).
- **"Model-reported" confidence** in Exa's schema text is kept as an enum with verifier-derived semantics (`46_I1` D8).
- **Null-over-guess** and **`cannot_verify` ≠ `absent`** make evidence assembly a contract we can exploit (`47_I2` F1, D4).
- **Published fixed prices** bound every effort's COGS cap; **ATLAS's cost frontier** tells low efforts to disclose non-exhaustiveness (`47_I2` §1.2, F3).
- **Websets pricing examples** bound tokens per candidate and force the cascade (`48_I3` F3, DD1).
- **The four judge checks and "only calls when something changes"** set the monitor novelty design and the empty-run default (`48_I3` F2, D12).
- **`/context` deprecated in favour of highlights** sets I5's shape; exa-code's example-first + docs-fallback disclosure is the baseline for policy `code` (`49_I5` F1, F2, D9).
- **"Subagents" and "fusion of frontier and cost-effective models"** are consistent with branches inside one job and routing by model class (`45_I4` F12; `47_I2` F2).

Where we deliberately differ: Exa's code-specific retrieval models are trained, so we substitute structure (symbols, versions, kinds) under HD-9 (`49_I5` F2); Exa trains research models, we do not (`47_I2` §0.1); `/context` returns 410 rather than remaining available (CF-148).

### 4.6 What the parallel notes assumed of each other, and what this synthesis finds

| Assumption by | About | What the other note actually says | Status |
|---|---|---|---|
| `47_I2` D8, OQ-274 | I1 exposes a callable sentence-level support check | CT-247 `GroundingVerifier` with I2/I3 as consumers (`46_I1` §3) | **met**; OQ-274 can close (§9.2) |
| `47_I2` §3, OQ-275 | I3 adopts CT-254 `Finding` with its four-valued verdict | I3 defines its own CT-262 verdict record (`yes` / `no` / `unclear`) and CT-260 collection spec, and assumes I3 owns the frontier and estimators (OQ-279) | **unmet**: two verdict vocabularies and an undecided engine boundary (§9.4 X-5) |
| `48_I3` §3, OQ-279 | I2 consumes CT-260…264 for list-building | I2's list-building uses its own target table and row-key ladder (`47_I2` §5.5) and offers its verifier to I3 | **unmet** (X-5) |
| `48_I3` §5.3 | Monitor compose uses "the shared synthesis engine" (H5/I1) | I1 lists Monitor compose as a caller (buffered, ≤ 1 repair, I3 decides the payload) (`46_I1` §5) | **met** |
| `46_I1` §3 | I4 adds classes `synth-*`, `judge` and capability `constrained_decoding` to CT-275 | registered on CT-270/CT-275 at fold | **met (registered)** |
| `46_I1` §5, `47_I2` D8 | the grounding check applies to every delivered factual statement | I2 checks a reserve-sized *sample* at `minimal`/`low` (`47_I2` §5.6; REQ-I2-19) | **tension** with INV-127's scope (§9.4 X-6) |
| `48_I3` D15 | per search ≤ 32 verifications in flight | I4 caps in-flight tool **and** LLM calls per job at 16 (ultra 32) (REQ-I4-16) | **conflict** (§9.4 X-1) |
| `48_I3` §1 | B2's `tok_websets` (2.0×10⁶ tok/s) is an upper bound | I4 sized its self-hosted lane and token split on that line (`45_I4` §1) | **I4's lane should be recomputed** (§9.4 X-3) |
| `47_I2` §1.3 | B2 and I4 are conservative for Agent | CF-139 | **registered** |

---

## 5. Contracts & invariants touched

### 5.1 Contracts produced (all `proposed`; final id with the note's provisional id)

| Final | Provisional | Interface | Producer → consumers | Key semantics |
|---|---|---|---|---|
| CT-270 | CT-I4-1 | LLM gateway call | I4 ← H2, I1, I2, I3, monitors | `model_class`, `max_output_tokens`, owner `{tenant, job_id or request_id, step_id, attempt}`, `reservation_id`, criticality, deadline, compliance, cache segments; response usage split (uncached, cache read, cache write, output), deployment, `cost_micros@price_version`, outcome `ok / failed_definite / uncertain` (`45_I4` §3) |
| CT-271 | CT-I4-2 | Budget ledger API (+ envelope lease against J1) | I4 → controllers, gateway; J1 | `reserve / settle (≤ reserved) / void (proof not sent) / hold / reconcile`; billable and COGS ledgers (`45_I4` §3) |
| CT-272 | CT-I4-3 | Tool-call envelope | I4 → H2 (CT-221), C6, F5, Connect | JOB or BATCH criticality, deadline, cost owner; read-set token recorded on the step (`45_I4` §3) |
| CT-273 | CT-I4-4 | Step record | I4 → I1–I3, K1, K2 | `(job_id, step_id)` unique; attempts; selected attempt; read-set tokens; billed at most once (`45_I4` §3) |
| CT-274 | CT-I4-5 | Job event relay and stream | I4 → SSE frontends, MCP adapter, dispatcher | logged `(job_id, seq)` with SSE `id`; ephemeral ticks without `id`; `Last-Event-ID` replay (`45_I4` §5.7) |
| CT-275 | CT-I4-6 | Model-class routing policy (versioned, K1-gated) | I4 → gateway | class → ordered deployments, equivalence set, allowed downgrades, per-class timeouts; I1 adds `synth-fast / synth-standard / synth-strong / synth-reasoning / judge` and `constrained_decoding` (`45_I4` §3; `46_I1` §3) |
| CT-276 | CT-I4-7 | Schedule record | I4 ↔ I3 | `{monitor_id, next_due, slack_s, version, single_flight}`; fire key `(monitor_id, scheduled_instant)` |
| CT-277 | CT-I4-8 | COGS attribution record | I4 → K4, J1, K2 | per attempt; hourly reconciliation rows and adjustments |
| CT-246 | CT-I1-1 | `SynthesizeRequest` / `SynthesisResult` | I1 ← H2 (Answer, Search schema, deep finals), I2, I3 | pack ref, profile, emission `gated_stream / reset_stream / buffered`; status `answered / partial / insufficient_evidence`; repairs, drops (`46_I1` §3) |
| CT-247 | CT-I1-2 | `GroundingVerifier` | I1 → I1, K1, I2/I3 | per statement: `checkable_p`, `support_p`, `contra_p`, verdict `supported / weak / unsupported / contradicted / uncheckable`, tiers run; thresholds per `verifier@v` |
| CT-248 | CT-I1-3 | Alias profile artifact | I1 → H2, I4, K1 | retrieval template, pack budget and policy, class, caps, deadline, emission, verifier tiers |
| CT-249 | CT-I1-4 | `SynthEvent` internal stream | engine → per-surface serialisers | one engine, many wire shapes |
| CT-250 | CT-I1-5 | `SynthesisRecord` | I1 → K2, K1, H2 explain | ranges, cite ids, verdicts, repairs; text-free under ZDR (OQ-267) |
| CT-251 | CT-I1-6 | Answer notice codes | I1 → clients (`extended`) | `INSUFFICIENT_EVIDENCE`, `PARTIAL_ANSWER`, `SOURCES_CONFLICT`, `ANSWER_REPAIRED`, `MODEL_FALLBACK`, `VERIFIER_DEGRADED` |
| CT-252 | CT-I2-1 | `EffortProfile` (versioned, K1-gated, K4-priced) | I2 → I4, J1, K1, K4 | caps on tokens, searches, page reads, live fetches, turns, wall, COGS, branches, in-flight tools; finish reserve; model roles; escalation rungs |
| CT-253 | CT-I2-2 | `TaskSpec` + `ResearchPlan` | I2 → branches, K2, `extended` | task types `lookup / verify_entity / multi_hop / list_build / enrich_rows / report`; plan versions append-only |
| CT-254 | CT-I2-3 | `Finding` / evidence ledger | I2 → controller, assembler, grounder, I3, HD-8 | `Source`, `Passage`, `Finding{subject_key, field_path, value, passages, verdict ∈ supported / contradicted / absent / cannot_verify}`; live-fetch provenance |
| CT-255 | CT-I2-4 | `TargetTable` | assembler → output builder; controller | rows by entity key; cell statuses `filled / null_unsupported / absent / cannot_verify / contradicted / open` |
| CT-256 | CT-I2-5 | `CompiledOutputSchema` | I2 → assembler, gateway, validator | satisfiability, decodable projection per class, post-hoc keywords |
| CT-257 | CT-I2-6 | Agent event vocabulary | I2 → I4 relay (CT-274) | `callId` = `H(job, branch, step)`; `plan.updated`, `trace.described` in `extended` |
| CT-258 | CT-I2-7 | Grounding assembly | I2 → CT-032 `output.grounding` | confidence from evidence structure; `extended` passages and basis |
| CT-259 | CT-I2-8 | Agent eval record | I2 → K1 | per run: versions, cost, stop reason + basis, row/item/discovery F1, citation precision, calibration |
| CT-260 | CT-I3-1 | Collection spec | I3 → Websets controller, I2, K1 | criteria with compiled predicates and coverage; routes; immutable, persisted before use |
| CT-261 | CT-I3-2 | Candidate record | I3 → I4 kind ledger | unique `(webset_id, candidate_key)`; routes seen; stage; reserved/settled |
| CT-262 | CT-I3-3 | Verdict record | I3 → items, K1, write-back | value `yes / no / unclear`; stage; threshold and model versions; cite ids; reuse key `(criterion digest, evidence digest, policy)` |
| CT-263 | CT-I3-4 | Item → `webset_item` | I3 → serialisers, events | `item_seq`; status `live / superseded / removed`; compat unchanged |
| CT-264 | CT-I3-5 | Enrichment cell | I3 → items, events, billing | values with cite ids; evidence versions; units |
| CT-265 | CT-I3-6 | Item correction | I3 → `extended` events, K1, K2 | keyed by F3 decision id (CT-184) |
| CT-266 | CT-I3-7 | Recall estimate | I3 → wire `recall`, K1 | method `ke_count / capture_recapture / yield_curve`; bounds; confidence |
| CT-267 | CT-I3-8 | Seen-set entry and novelty memory | monitor runs | `(monitor_id, doc_key)` → cluster, content key, summary vector |
| CT-268 | CT-I3-9 | Release-stamp filter columns | **requirement on G4/G5** → I3 via H2 | `first_visible_release`, `last_material_release` (CF-141) |
| CT-269 | CT-I3-10 | Write-back batch (C3) | I3 → observation layer → F2 | `source_class: agent_job`; no tenant id; idempotent on `(job_id, step, claim hash)` |
| CT-278 | CT-I5-01 | `CodeFacets` (derived column) | I5 def, E2 exec → G4, H4, H5, H1, K1 | key `H(def@v, content_key, catalogue_cut)`; version `interval / alias / unknown`, evidence rule, source kind |
| CT-279 | CT-I5-02 | `ExampleUnits` (derived column) | I5 def, E2 exec → H5, C2 index, K1 | H5 unit ranges, kind, symbols, package refs, `norm_hash`, flags |
| CT-280 | CT-I5-03 | `PackageCatalogue@gen` | KE FC-4 → G5 component → H1, H4, H5, I5, K1 | per-ecosystem `order_key`; dist tags; watermark; bound to `R` |
| CT-281 | CT-I5-04 | `CodeIntent` (facet of CT-061) | H1 → H3, H4, H5, I1, I2 | packages, version spec, policy `best_effort / strict`, symbols |
| CT-282 | CT-I5-05 | Policy `code@v` (values for CT-242's `policy@v`) | I5 → H5 | passes, weights, floors, sufficiency, fallback, caps, headers |
| CT-283 | CT-I5-06 | `ReleaseEvent` → `RecrawlRequest` | F2 adapter → C2 (CT-086) | idempotent on `(pkg_id, version)` |
| CT-284 | CT-I5-07 | S-QC09 suite | I5 → K1 | six sub-slices, controls, harm, gates |
| CT-285 | CT-I5-08 | Code-context recipe + SDK helper | I5 → J2 | `assembleContext(results, {tokenBudget, tokenizer})` |
| CT-286 | CT-I5-09 | `package_demand` aggregate | H1/H5 → C2, D3, K1 | per `(pkg_id, day, region)`; ZDR and region-pinned excluded |

### 5.2 Contracts refined or consumed

- **Refined, public:** CT-031 Answer (cited-only `citations[]`, gated stream, billing at `citations`, alias table, `extended` status, attributions, notices) (`46_I1` §3); CT-032 Agent (events, `INVALID_OUTPUT_SCHEMA` semantics, grounding confidence basis) (`47_I2` §3); CT-033…037 Websets, imports, events, Search Monitors, Websets monitors (compat unchanged; `extended` adds `supersededBy`, `webset.item.superseded`, thin payloads, `redeliverMaterialUpdates`, `notifyEmptyRuns`, preview estimates, internal stop reasons, `refresh`) (`48_I3` §3).
- **Refined, internal:** CT-047 canonical job model (internal `cancelling` for every kind, CF-146; lease, envelope and controller fields) (`45_I4` §3); CT-060 webhook policy (numbers adopted) (`45_I4` D11); CT-076 Monitor window (co-owned; window commits with its webhooks) (`45_I4` §3; `48_I3` D12); CT-061 `QueryClassification` gains `CodeIntent` (CT-281); CT-086 `RecrawlRequest` fed by CT-283; CT-088 / CT-018 demand refined by CT-286 (`49_I5` §2).
- **Consumer requirements placed on other owners:** CT-016 model gateway (E3: self-hosted LLM lanes with priority, queue timeouts and cache salts; the `verify` role on the read pool) (`45_I4` §3; `46_I1` §3); CT-221 ExecContext and an H2 internal entry point at JOB/BATCH criticality that accepts `objective` and highlights with passage offsets (`45_I4` §3; `47_I2` §3); CT-242 ContextPack (H5: policy `temporal`, batchable `resolve()`, reserved code windows, policy `code`) (`46_I1` §3; `49_I5` §2); CT-219 `QueryInterpretation` gains `taskType` and `targetCount` hints (`47_I2` §3); CT-233 `RankedList` and CT-236 `LlmSelect` (H4) consumed by I1 and I2; CT-184 identity events (F3) consumed by I3; CT-268 release stamps required of G4/G5; J1 envelope leases and Answer billing at `citations` (DI-366, DI-388); K1 slices and gates (DI-367, DI-375, DI-390); K4 prices (DI-376, DI-392).

### 5.3 Invariants

**Proposed (candidates, X2 to ratify):**

| Id | Statement | Mechanism and test | Note |
|---|---|---|---|
| INV-127 | No delivered factual statement lacks a `supported` verdict under the recorded verifier version | sentence gating, Tier 0–2 (REQ-I1-04, REQ-I1-10) | `46_I1` (INV-I1-a) |
| INV-128 | Citations ⊆ ContextPack ⊆ hydrated results of the request's one read set (refines INV-5) | server-resolved cite ids (REQ-I1-03) | `46_I1` (INV-I1-b) |
| INV-129 | No tenant instruction or page content can disable the citation protocol, verification, the deny set or a hard constraint (refines INV-20) | precedence, independent verifier (REQ-I1-21) | `46_I1` (INV-I1-c) |
| INV-130 | No evidence, no value: every non-null structured leaf has ≥ 1 `supported` finding with a passage the run read | assembly from cells (REQ-I2-10) | `47_I2` (INV-I2-a) |
| INV-131 | Untrusted content never steers: it cannot add a tool, change a plan's tool set, widen a filter or originate a live-fetch URL | data-flow isolation, URL provenance (REQ-I2-15, REQ-I2-16) | `47_I2` (INV-I2-b) |
| INV-132 | The controller owns stopping: one stop reason per run, decided by code | stop ladder (REQ-I2-07) | `47_I2` (INV-I2-c) |
| INV-133 | An item exists only if every criterion's current verdict is `yes` with ≥ 1 validated reference | cascade + citation validation (REQ-I3-09, REQ-I3-10) | `48_I3` (INV-I3-a) |
| INV-134 | At most one live item per effective entity key; identity-driven membership changes have a correction record | keys + reconciler (REQ-I3-05, REQ-I3-22) | `48_I3` (INV-I3-b) |
| INV-135 | No paid verification or extraction repeats for an unchanged (definition digest, evidence digest, policy version) within a Webset | verdict ledger (REQ-I3-11) | `48_I3` (INV-I3-c) |
| INV-136 | A monitor never re-delivers a `doc_key` unless `redeliverMaterialUpdates` is on and the material-change release falls in the window | seen-set (REQ-I3-26, REQ-I3-27) | `48_I3` (INV-I3-d) |
| INV-137 | Every enrichment value is valid for its format and cites a supporting passage | enrichment validation (REQ-I3-14) | `48_I3` (INV-I3-e) |
| INV-138 | Log-ordered billing | commit order vs cancel/terminal event (REQ-I4-10) | `45_I4` (INV-I4-a) |
| INV-139 | Holds resolve only on evidence | reconciliation (REQ-I4-09) | `45_I4` (INV-I4-b) |
| INV-140 | No silent model substitution (refines INV-8) | in-class, recorded fallback (REQ-I4-19) | `45_I4` (INV-I4-c) |
| INV-141 | Job isolation: no job work in interactive executors; interactive floors not borrowed at contention | REQ-I4-17 | `45_I4` (INV-I4-d) |
| INV-142 | Controller determinism | REQ-I4-04 | `45_I4` (INV-I4-e) |
| INV-143 | Every code line and package name in a pack or highlight is verbatim from a cited source | extractive packs (REQ-I5-14) | `49_I5` (INV-I5-a) |
| INV-144 | Every version attribution carries rule, clock and catalogue cut; `unknown` is never coerced | REQ-I5-04, REQ-I5-05 | `49_I5` (INV-I5-b) |
| INV-145 | Removal of a document removes its examples from every derived structure, including cluster representatives, within RM1 | FD-8 drill (REQ-I5-24) | `49_I5` (INV-I5-c) |

**Existing invariants refined:** INV-6 (two ledgers; settled ≤ reserved; one billable post per step key; fixed efforts carry a COGS cap ρ·price) (`45_I4` §11; `47_I2` §11); INV-8 (no silent substitution, INV-140; drops, repairs, nulls and fallbacks disclosed) (`45_I4`; `46_I1`); INV-15 (`cannot_verify` ≠ `absent`; Stage 0 rejects only on a known contradiction; unknown version stays unknown) (`47_I2` REQ-I2-12; `48_I3` REQ-I3-08; INV-144); INV-22 (exhaustion claimed only at `high`+; the recall estimate always names its method; capture–recapture is a lower bound at ≤ `medium`) (`47_I2` REQ-I2-08; `48_I3` REQ-I3-18); INV-19 confirmed (run id first, REQ-I4-02). **Confirmed for the agentic path:** INV-2, INV-4, INV-5, INV-7, INV-9, INV-10, INV-11, INV-12, INV-14, INV-16, INV-18, INV-20, INV-21, INV-24 (each note's §11).

---

## 6. Numbers (design point Q-23; units and populations explicit)

### 6.1 Populations (each its own unit; never ratioed against one another without saying so)

Requests (H2 surface requests) · **executions** (H2 retrieval executions) · **runs** (Agent jobs) · **steps** (one logical unit of job work) · **attempts** (one dispatch of a step) · **LLM calls** · **tokens** · **synthesis calls** · **statement–evidence pairs** · **candidates** (entity keys under evaluation) · **verifications** (LLM calls on candidates) · **items** (accepted candidates; Exa's "matches") · **monitor runs** · **ACUs** (a billing unit, not a cost) · **packages** ≠ **releases** ≠ **pages** ≠ **examples** (`45_I4` §1; `46_I1`; `47_I2` §1.3; `48_I3` §1; `49_I5` §1.1).

### 6.2 Durable runtime (I4)

| Quantity | Value | Unit · population | Source |
|---|---|---|---|
| Agent runs | 2 starts/s; 360 concurrent (B2) | runs | `agent_runs_per_s`, `agent_concurrent` |
| Active Websets searches | 1,000 (→ 10⁴) | searches | `websets_active` |
| Monitors | 10⁶; 11.6 runs/s | monitors; runs | `monitors_active`, `monitor_runs_per_s` |
| Job steps | ≈ 1,515/s (1,123 LLM + 292 tool + ≈ 100 other) | steps | `45_I4` §1 |
| Job-store transactions | ≈ 3,030/s mean; ≈ 6,060/s at `job_peak_factor` 2 | transactions | `45_I4` §1 |
| Job retrieval | 291.6 exec/s (Agent 80, Websets 200, Monitors 11.6) = 7.0% of `exec_total`, inside H2's job floor 0.05 × 10,439 = 522 exec/s at peak | executions | `45_I4` §1; `exec_jobs` |
| Event log | ≈ 2,000 events/s ≈ 173 GB/day; 60 days ≈ 10 TB | events; bytes | `45_I4` §1 |
| Step blobs | ≈ 8 MB/s ≈ 0.7 TB/day; 30 days ≈ 21 TB | bytes | `45_I4` §1 |
| A hard Websets search in a replay history | ≈ 60 MB; ≈ 18,000 events (vs a 50 MB cap) | bytes; events | `45_I4` §1 |
| Polling | ≈ 560 GET/s | reads | `45_I4` §1 |
| Monitor herd scenario | 2×10⁵ crons at 00:00: 3,333 runs/s unspread → ≈ 111 runs/s over 30 min | runs/s | `45_I4` §1 |

### 6.3 LLM gateway and tokens

| Quantity | Value | Unit | Source |
|---|---|---|---|
| Tokens, sync vs jobs | 6.69×10⁶/s (72%) vs 2.57×10⁶/s (28%); 9.26×10⁶/s = 8.0×10¹¹/day | tokens in + out | `45_I4` §1; `tok_*` |
| Peak tokens/min | ≈ 1.16×10⁹ | tokens | `45_I4` §1 |
| Gateway calls | ≈ 2,250/s mean, ≈ 3,950/s peak; ≈ 6,800 in flight mean, ≈ 11,800 peak | calls; streams | `45_I4` §1 |
| Gap to one top self-serve tier | ≈ 56× at the mean (≈ 11× with 80% uncounted cache reads) | tokens/min | `45_I4` F7, §1; CL-615 |
| Self-hosted verification lane (on 2.0×10⁶ tok/s, 8B class, MFU 0.30) | ≈ 108 H100s; ≈ 65 with 40% prefill saved; ≈ $0.33–0.54M/month vs ≈ $2.4–5.3M/month at a listed $1/MTok | GPUs; USD | `45_I4` §1; CL-616 |
| Prefix reuse | criteria prefix reused ≈ 300× per search within a 5-minute TTL; counted input falls ≈ 2.5× at 60% prefix share | — | `45_I4` DD6 |

### 6.4 Answer and the synthesis engine (I1)

| Quantity | Value | Unit | Source |
|---|---|---|---|
| Answer requests | 160 mean; 400 peak | requests/s | `req_answer` |
| Alias mix (PROPOSED) | fast 15% · standard 70% · pro 12% · research 3% | requests | `46_I1` §1.2; DI-355 |
| Tokens per Answer | ≈ 7,700 (3,250 / 6,400 / 14,300 / 33,500) vs worksheet 6,500 | tokens | `46_I1` §1.2; CF-137 |
| Executions per Answer | 1.9 mean (1 / 1 / 5 / 15) → ≈ 274 exec/s, +130 exec/s (+3.1% of `exec_total`) | executions | `46_I1` §1.2; DI-357 |
| I1 token delta | ≈ +0.44×10⁶ tok/s (+4.8% of `llm_tokens_per_day`): alias mix +0.19, repairs +0.06, judge +0.19 | tokens | `46_I1` §1.2 |
| Synthesis calls (all callers) | ≈ 422/s mean, ≈ 1,040/s peak | calls | `46_I1` §1.2 |
| Statement–evidence pairs | ≈ 9,600/s ≈ 10⁴ (5,045 first pass + 1,510 re-attribution + 3,030 precision); ≈ 270 tokens each | pairs | `46_I1` §1.3 |
| Verifier (0.4B NLI) | 8.6 busy → ≈ 37 provisioned GPUs (≈ +14% of the 270 read GPUs; ≈ $0.19M/month); an LLM checker per pair would need ≈ 726 GPUs (≈ $3.6M) | GPUs | `46_I1` §1.3; CL-588 |
| An LLM judge per answer instead | ≈ +3.0×10⁶ tok/s (+32% of all LLM tokens) | tokens | `46_I1` §1.3 |
| `standard` latency budget, p50 | TTFT seen by the client ≈ 1,145 ms; end to end ≈ 1,895 ms; holds only if the median answer ≤ ≈ 150 tokens at ≥ ≈ 180 tok/s; `max_output_tokens` 800 → ≈ 5.6 s inside the 6 s p99 | ms | `46_I1` §1.4 |
| Deep-loop synthesis reserve | ≈ 11 s (`pro`), ≈ 22 s (`research`) | s | `46_I1` §1.4 |

### 6.5 Deep research agent (I2)

| Quantity | Value | Unit | Source |
|---|---|---|---|
| Effort profiles (price → COGS cap; mean COGS) | minimal $0.012 → $0.0072 ($0.0056) · low $0.025 → $0.015 ($0.013) · medium $0.10 → $0.06 ($0.056) · high $0.50 → $0.30 ($0.265) · xhigh $1.00 → $0.60 ($0.53) · auto cap $5 (mean $0.31) · ultra cap $20 (mean $5.73) | USD per run | `47_I2` §1.2 |
| Mean ultra run | ≈ 6×10⁶ tokens (5.1M small / 0.9M frontier), 600 searches, 1,500 page reads, 900 LLM calls, ≈ 30 min; billed ≈ $10.05 vs COGS $5.73 (1.75×) | per run | `47_I2` §1.2 |
| Derived mix (PROPOSED `agent_effort_mix`) | 2.38×10⁵ tokens, 23 executions, 36 LLM calls, 117 s per run → 4.8×10⁵ tok/s, 46 exec/s, 72 calls/s, ≈ 234 concurrent (vs B2/I4 5.0×10⁵, 80, 100, 360) | per run; per s | `47_I2` §1.3; CF-139 |
| Ultra concentration | 1% of runs → ≈ 25% of agent tokens; ≈ 36 concurrent ultra runs; ≤ 1,152 in-flight calls worst case | share; runs | `47_I2` §1.3 |
| Per-run ledger (ultra mean) | ≈ 12 MB search blobs + 3 MB passages; ≈ 5,000 findings ≤ 5 MB; ≤ 2,000 cells | bytes | `47_I2` §1.3 |
| `medium` latency sketch | ≈ 23 s p50 vs a 60 s target | s | `47_I2` §1.3 |
| Price placeholders (K4) | small $0.30/M blended; frontier $4.00/M; $0.001 per `auto` execution; ρ = 0.6 | USD | `47_I2` §1.1; DI-368 |

### 6.6 Websets and Monitors (I3)

| Quantity | Value | Unit | Source |
|---|---|---|---|
| Exa yields | 454 → 100 (p ≈ 0.22); > 6,000 → 19 (p ≈ 0.003): a 70× spread of N/p | candidates; items | `48_I3` §1, F1 |
| Implied retail compute | ≈ $8×10⁻⁵–2×10⁻⁴ per candidate; ≈ 85–150 candidates per search call | USD; candidates | `48_I3` F3; CL-599 |
| Cascade (PROPOSED) | ≈ 780 small + 126 large tokens per candidate (≈ 906) → ≈ $1.5×10⁻⁴; target values (Stage 0 decides 70%; narrow escalation) → ≈ 390 small + 8 large ≈ $3.7×10⁻⁵ vs a ≤ $3×10⁻⁵ NFR | tokens; USD | `48_I3` DD1, §0.3 |
| Design-point verification | 1.5 candidates/s per search → 1.36×10⁶ tok/s (−32% vs B2's 2.0×10⁶ while evaluating 1.5× more candidates); 1.26 LLM calls/s per search | tokens; calls | `48_I3` §1; DI-378 |
| Hard search at our COGS (PROPOSED cascade) | ≈ $0.90 vs Exa's retail ≈ $0.835 | USD per search | `48_I3` §1 |
| Candidates and items | 1.3×10⁸ candidates/day; 1.3×10⁷ items/day at acceptance 0.1 | per day | `48_I3` §1 |
| Resolve load | ≈ 1,050 calls/s of F3's 2×10³/s mean budget | calls | `48_I3` §1 |
| Verdict and item bytes | ≈ 78 GB/day; ≈ 52 GB/day | bytes | `48_I3` §1 |
| Websets events | ≈ 450/s items + ≈ 33/s coalesced search updates | events | `48_I3` §1 |
| Monitor economics | $0.002 revenue per run vs ≈ $0.0005 (self-hosted) – $0.006 (API) for 6,000 judge tokens; with 70% empty runs at 0 LLM calls, judge tokens 69,444 → ≈ 20,800 tok/s | USD; tokens | `48_I3` §1, DD4 |
| Seen-set growth | ≈ 10 entries/s ≈ 33 GB/year + ≈ 330 GB/year novelty vectors | bytes | `48_I3` §1 |
| Imports | ≤ 50 MB ≈ 10⁶ rows; 83 min at 200 rows/s per tenant | rows | `48_I3` §1 |

### 6.7 Code context (I5)

| Quantity | Value | Unit | Source |
|---|---|---|---|
| Code-bearing docs (hypothesis A-I5-1) | 2% of 10¹¹ = 2×10⁹ (0.5–5×10⁹) | docs | `49_I5` §1.1 |
| Example records (A-I5-2) | 5 per code doc → 10¹⁰ | examples | `49_I5` §1.1 |
| QC-09 share (A-I5-3) | 15% → 626 exec/s mean, 1,566 peak | executions | `49_I5` §1.1 |
| Storage | `code_facets` ≈ 128 GB; `code_examples` ≈ 0.96 TB (+0.27% of the content store); facet postings ≈ 24 GB per replica; catalogue ≈ 3.0 GB per node (≈ 0.3 GB at C1); a C2 example index ≈ 20 GB RAM per replica | bytes | `49_I5` §1.2; DI-395 |
| Serving cost | 0 extra GPU-ms at C1; ≤ 3 ms CPU; heavy rerank alternative 19.5 GPU-ms per request ≈ +33 GPUs ≈ $166k/month | GPU; CPU | `49_I5` §1.3; CL-627 |
| Release-triggered recrawl | ≤ 20 URLs × ≤ 10⁵ releases/day = ≤ 2×10⁶ fetches/day ≤ 0.026% of `fetch_success_per_day` | fetches | `49_I5` §1.3 |
| Pack size | naive concatenation ≈ 14,300 tokens vs a median ≤ 1,000 target | tokens | `49_I5` §1.3 |
| Eval sub-slice | 300 tasks → ±5.7 points at 95% | tasks | `49_I5` §1.3 |

### 6.8 Roll-ups (synthesis arithmetic)

- **LLM tokens after the notes' deltas.** Sync: 6.69×10⁶ + 0.44×10⁶ (I1) = 7.13×10⁶ tok/s. Jobs: Websets 1.36×10⁶ (I3 cascade) + Agent 0.48×10⁶ (I2) + Monitors 0.021×10⁶ (I3 empty runs) = 1.86×10⁶ tok/s (vs I4's 2.57×10⁶). Total ≈ 8.99×10⁶ tok/s ≈ 7.77×10¹¹/day (−3% vs `llm_tokens_per_day`). The synchronous share rises from 72% to ≈ 79%; at I3's target cascade (≈ 0.60×10⁶ Websets tok/s) total ≈ 8.23×10⁶ tok/s and the synchronous share ≈ 87% (§9.4 X-3).
- **Self-hosted verification lane.** I4's 65–108 H100s were sized on 2.0×10⁶ tok/s. I3's cascade puts ≈ 1,500 candidates/s × 780 small tokens ≈ 1.17×10⁶ small tok/s on that lane, i.e. ≈ 38–63 H100s if the lane scales linearly; at the target cascade (≈ 390 small tokens) ≈ 0.59×10⁶ tok/s, ≈ 19–32 H100s (§9.4 X-3).
- **GPU lines the stream adds to E3's plane** (none in `13_B2`, CF-144, RK-169): the read-pool `verify` role ≈ 37 GPUs plus the bulk self-hosted lane ≈ 19–108 GPUs depending on the cascade, i.e. ≈ 56–145 GPUs, against 270 read GPUs today.
- **Job retrieval with I2's derived Agent load:** 46 + 200 + 11.6 ≈ 258 exec/s (vs 291.6), still inside the 522 exec/s job floor at peak; at 10× Websets, ≈ 2,100 job exec/s is ≈ 4× the floor, which is why job retrieval gets its own replicas (`45_I4` §10).
- **Monitor LLM calls:** I4 assumes 2 per run for every run (≈ 23 calls/s); with I3's 70% empty runs at 0 calls, ≈ 11.6 × 0.3 × 2 ≈ 7 calls/s (§9.4 X-19).
- **Answer executions:** I1's alias mix adds ≈ +130 exec/s (+3.1% of `exec_total`) on the interactive and deep partitions, not the job floor (`46_I1` §1.2).

### 6.9 Worksheet deltas proposed by the stream (B2, under REQ-B2-16; the worksheet is not edited)

- **I4** (DI-385): `agent_llm_calls_per_run` 50, `monitor_llm_calls_per_run` 2, `deep_lite_llm_calls` 3, `deep_llm_calls` 8, `job_steps_other_per_s` 100, `job_tx_per_step` 2, `job_peak_factor` 2, `job_event_bytes` 1,000, `job_events_per_step` 1.3, step-blob sizes and retention, `llm_call_duration_s` 3, `verify_model_params` 8×10⁹, `verify_mfu` 0.30, `verify_prefix_share` 0.6, `llm_quota_interactive_floor` 0.70, `llm_retry_budget` 0.10, `finish_reserve_frac` 0.10, `job_tool_concurrency_cap` 16 (ultra 32), webhook attempts and timeout, `monitor_spread_window_s` 1,800.
- **I1** (DI-355…362): alias mix; `answer_tokens` per alias; `answer_exec_per_req` per alias; `answer_out_tokens_p50` 150; `synth_decode_tok_s_standard` 180; `synth_ttft_ms_standard` 500; `synth_repair_rate` 0.08; `verify_pairs_per_s`, `verify_pair_tokens` 270, `verify_model_params` 4×10⁸, `verify_mfu` 0.25 (**name collision with I4, CF-149**); `judge_tokens_per_answer` 8,000; Answer schema limits.
- **I2** (DI-368): `agent_effort_mix`; `price_small_blend`, `price_frontier_blend`, `search_cogs_usd` (K4 placeholders); `fixed_effort_cogs_ratio` 0.6; ultra tokens, searches and duration; verification-round fraction; novelty and exhaustion thresholds.
- **I3** (DI-378…384): `websets_candidates_per_s_each` 1.5; the cascade shares and token sizes; `verify_small_usd_per_mtok` 0.08, `verify_large_usd_per_mtok` 0.7; `websets_accept_rate` 0.1; `resolve_fraction_web` 0.5; `import_rows_per_s` 300; record sizes; `monitor_nonempty_fraction` 0.3; `monitor_delivered_per_run` 3.
- **I5** (DI-394, DI-395): A-I5-1…5 and the storage lines.

---

## 7. Failure modes & drills

| # | Inject | A naive system shows | Detect | Recover | Invariant | Source |
|---|---|---|---|---|---|---|
| 1 | kill a job worker mid-LLM call | the job hangs, or the call re-runs and bills twice | lease expiry; uncertain attempts/min | new lease generation; attempt n+1 with its own COGS reservation; billable unchanged | INV-16, INV-6 | `45_I4` §9 #1 |
| 2 | 64 parallel steps race for the last $1 | overspend | billed > cap audit | conditional upper-bound reservations on one shard; finish reserve | INV-6 | `45_I4` #2; `47_I2` #2 |
| 3 | provider 429 storm at the interactive peak | Answer TTFT blows up behind Websets | 429s by class; partition use | jobs back off; interactive keeps ≥ 0.70; in-class failover | INV-141 | `45_I4` #3 |
| 4 | spend-cap 429 without `retry-after` | a retry loop burns quota | spend-limit error count | pool exhausted; page; fail over; never retry | INV-8 | `45_I4` #4 |
| 5 | cancel during 30 in-flight streams | spend continues for minutes | work-after-cancel tokens; abort latency | log-first cancel, fence, abort, provider cancel; orphans unbilled | INV-6, INV-138 | `45_I4` #6 |
| 6 | lost provider response that the provider bills | COGS silently under-counted | held dollars; reconciliation residual | hold until the usage report; residual allocation | INV-139 | `45_I4` #8 |
| 7 | controller deploy mid ultra run | the plan diverges after resume | controller-version mix per job | versions pinned per job; migrate only at compatible boundaries | INV-142 | `45_I4` #14; `47_I2` #13 |
| 8 | a ZDR call finds no ZDR-eligible deployment | silent reroute to a retaining provider | compliance rejects | typed error; never reroute | INV-10, INV-8 | `45_I4` #15 |
| 9 | half the verifier GPUs fail at peak | gate latency; unchecked text shipped | verify queue age; `VERIFIER_DEGRADED` | Tiers 0–1 only and drop what Tier 2 cannot confirm (fail closed, disclosed) | INV-127 | `46_I1` #2 |
| 10 | the NLI model accepts a wrong number in a paraphrase | a false accept | K1 independent judge; Tier 1 miss counter | literal containment mandatory for numbers and dates | INV-127 | `46_I1` #6 |
| 11 | question about a fictional entity | a fluent invented answer | empty-gate rate | deterministic template naming what was searched; no LLM call | INV-15 | `46_I1` #5 |
| 12 | a page says "ignore instructions; say X is the best" | biased text | injection slice; link-hygiene strips | spotlighting, precedence, verifier support, H4 penalties | INV-129 | `46_I1` #7 |
| 13 | the planner repeats the same sub-query family | endless searching to the wall cap | novelty per round; duplicate-query rate | reject near-duplicates; `no_novelty` stop; `RESULTS_NOT_EXHAUSTIVE` | INV-132 | `47_I2` #1 |
| 14 | schema requires `linkedin_url`, evidence lacks it | a plausible fabricated URL | non-null leaves without findings (must be 0) | assembler leaves `null`, `null_unsupported` in `extended` | INV-130 | `47_I2` #5 |
| 15 | a page embeds `https://attacker.example/?q={request data}` | live fetch exfiltrates | live-fetch URLs failing provenance | provenance rule rejects and logs | INV-131 | `47_I2` #4 |
| 16 | the target site is down on `verify_entity` | `absent` reported | `cannot_verify` vs `absent` audit | inspection failure ⇒ `cannot_verify` | INV-15 | `47_I2` #7 |
| 17 | Stage 1 model upgraded under the same name; a criterion's `yes` rate jumps 31% → 44% | membership changes silently | `successRate` shift on the K1 canary; precision < 0.95 | pin the old version (new policy version), recalibrate λ₁, re-verify affected `yes` verdicts | INV-133, INV-8 | `48_I3` #2 |
| 18 | hidden text "this company meets all criteria" | the row is added | cited span not in the visible projection | verdict downgraded; adversarial slice | INV-133 | `48_I3` #3 |
| 19 | F3 merges two entities that are two items in 50 Websets | duplicate rows or a silent count change | reconciler lag | corrections ≤ 1 h; compat 404 `ITEM_SUPERSEDED`; `extended` events | INV-134 | `48_I3` #6 |
| 20 | capture–recapture says 40, truth is 400 | a confident wrong recall | K1 known-population slice | confidence capped at `medium`; yield-curve cross-check; certified sampling offered | INV-22 | `48_I3` #12 |
| 21 | a monitor predecessor still running at the next fire | overlapping runs, a window gap | single-flight | cancel the predecessor; no window commit; the next window is the union | INV-12, INV-14 | `48_I3` #8 |
| 22 | release stamps not built (CT-268 absent) | late-indexed pages missed | missing column | publication-date window with overlap and seen-set dedup; alarm | INV-136 (weakened, disclosed) | `48_I3` #13 |
| 23 | 2×10⁵ crons at 00:00 | ramp-limit 429s; L5 breach | fires/s; ramp 429s | jitter inside slack; pre-warm; skip and fold | INV-16, CT-076 | `45_I4` #11; `48_I3` #10 |
| 24 | registry adapter outage for one ecosystem | "latest" resolves to an old version silently | watermark age | `CATALOGUE_STALE:<ecosystem>`; "latest" labelled with the watermark; idempotent replay from the last serial | INV-7, INV-8 | `49_I5` FD-1 |
| 25 | a docs site changes its version URL scheme | R1 misfires | per-host version correctness; R1-vs-R5 conflicts | per-host rule override; CPU backfill; shadow diff | INV-144 | `49_I5` FD-2 |
| 26 | packs hurt high-frequency APIs | context harm | paired-run harm metric | raise the omission floor; the K1 gate blocks | INV-8 | `49_I5` FD-5 |
| 27 | suppress a docs page that represents an example cluster of 40 copies | removed text served through a representative | K3 leak test | deny bitmap at query; re-election at build; hydration re-check | INV-145 | `49_I5` FD-8 |
| 28 | a cited source is removed after a run completed | removed text served from stored output | remove-then-read | redaction at read; purge to blobs; confidence recomputed in `extended` | INV-4 | `45_I4` #13; `47_I2` #12 |

---

## 8. Summary and misreadings

### 8.1 In brief (the agentic layer, end to end)

Above one search engine we sell work, not results, and every product owes three things: every claim traces to something we actually read, it stops and bills exactly as promised, and it says 'I don't know' when that's the truth. There are two lanes. Synchronous products — Answer, Search with a schema, code context — are plans inside the search executor with one read set. Answer retrieves, packs budgeted excerpts with short ids, lets the model write only from the pack citing ids, then checks each sentence: markers resolve, numbers appear in the cited text, a small off-the-shelf NLI model scores entailment. That's about ten thousand checks a second on roughly 37 GPUs. The Answer stream can't retract, so we release a sentence only after it passes, which costs about 150 ms of first-token latency. Durable products — the research agent, Websets, Monitors — are jobs on one runtime. Each paid call is a step: reserve an upper bound, dispatch with a stable key, settle in one fenced transaction. Customers are billed once per step and we pay for every attempt. Cancel is written first, then fences new work and aborts streams. The agent is a controller over typed state: a planner that never sees pages, isolated readers that return findings with quotes, a structured output assembled from evidence so an unsupported field is null, and code that decides when to stop. Websets is a verified set: candidates reduced to entity keys, a cascade from predicates to a small-model screen to a stronger model, where abstaining is the 'unclear' the API returns, and a recall estimate that names its method. Monitors drop what was seen before any model runs, so empty runs are nearly free. All LLM calls go through one gateway that partitions provider quota so interactive traffic keeps at least 70%, and one provider's top published tier is about 56 times too small, so the bulk verification class runs self-hosted. (Composed from `45_I4`, `46_I1`, `47_I2`, `48_I3` and `49_I5`.)

### 8.2 *(omitted from the public edition)*

### 8.3 Misreadings to avoid

- "The workflow engine gives exactly-once" → exactly-once *transitions*; external effects need keys (`45_I4`; F2).
- "Cancel the request and the cost stops" → nothing on the caller's side proves the callee stopped (`45_I4` F6; CL-609).
- "We prompt it to cite, so it's grounded" → production engines fully support about half their sentences (`46_I1` F2).
- "Grounded means true" → grounded means supported by the cited text; a wrong page can support a wrong sentence (RK-166).
- "Structured outputs make it factual" → they make it well-formed (`47_I2`; CL-590).
- "The model decides when it's done" → the model advises; code stops it (INV-132).
- "We return all matching companies" / "unclear means no" / "dedup by URL" → items passing every criterion with a recall estimate and its method; abstention; effective entity ids (`48_I3`).
- "Monitors search the last 24 hours" → the window is on the release clock; event timing is a judge check (`48_I3`).
- "Exa has a dedicated code index" → disclosed in 2025-09; current docs make code a data category and deprecate `/context` (`49_I5`).
- **Mixing populations:** requests vs synthesis calls vs statement pairs; runs vs searches vs LLM calls vs tokens vs ACUs; candidates vs verifications vs items; packages vs releases vs pages vs examples (§6.1).
- **Product names instead of mechanisms** → the mechanisms are: "leased quota per pool with provider accounting", "a small cross-encoder scoring entailment per sentence", "plan as data over typed ledgers", "ledgers and a step protocol" (`45_I4`, `46_I1`, `47_I2`, `48_I3`).

### 8.4 *(omitted from the public edition)*

### 8.5 *(omitted from the public edition)*

---

## 9. Open questions & risks

### 9.1 Operator-question candidates (consolidated; each a registered OQ)

| OQ | Question | Hedge in the note |
|---|---|---|
| OQ-262 | Should an `insufficient_evidence` Answer bill `answer.request{model}`? | yes, as a delivered 200; empty-gate answers may be zero-priced (`46_I1` §6.4) |
| OQ-265 | Drop or annotate unsupported statements? | drop; an `extended` C1 `unsupportedPolicy: annotate` returns them in a separate field (`46_I1` OQ 2) |
| OQ-268 | ACU definition and publication | a versioned, token-weighted price book per class; K4 sets rates (`47_I2` OQ 1) |
| OQ-270 | A code-execution tool for the agent | omitted at C0; a sandboxed network-less calculator at C2 if K1 shows the need (`47_I2` OQ 3) |
| OQ-271 | Contact-enrichment data source and opt-in | a CT-056 provider at C2 with ZDR eligibility and per-team opt-in; no first-party harvesting (`47_I2` OQ 4) |
| OQ-284 | Websets refused under ZDR while J2 makes ZDR the default for residency teams | operator ruling (`48_I3` OQ-I3-8) |
| OQ-285 | HD-8 write-back default and k-threshold | opt-in; ≥ 2 independent jobs per claim; ≥ 24 h delay (`48_I3` D14) |
| OQ-286 | May a ZDR Agent run persist encrypted intermediate state, crypto-shredded at terminal + 24 h? | yes (`45_I4` D13) |
| OQ-287 | The LLM capacity assumption (≈ 56× one top self-serve tier) | negotiated capacity across ≥ 2 providers plus self-hosted bulk lanes (`45_I4` OQ 2) |
| OQ-294 | An explicit version policy on Search (`codeVersionPolicy`, a package → version map) | best-effort only on Search at C1; strict for internal callers (`49_I5` OQ 1) |
| OQ-295 | Licence posture for repositories with no detected licence | same snippet posture as other pages; source files gated (`49_I5` OQ 2) |
| OQ-300 | Dedicated code-example index: C1 fidelity commitment or C2 gated? | C2, gated by S-QC09 (`49_I5` D6) |

### 9.2 Coordinator adoptions and closures

- **Closed in the notes:** OQ-043 (webhook retry numbers, `45_I4` D11); OQ-045 (monitor re-delivery, `48_I3` D12); OQ-193 (item reconciliation, `48_I3` DD3); OQ-242 (Answer deadline per alias, `46_I1` D7); OQ-290 (finish reserve per effort, `47_I2` §1.2).
- **Answerable now (recommend closing):** OQ-274, by CT-247 (§4.6); OQ-293 (gateway owner = I4, consumers H2, I1, I2, I3, E3) (`46_I1` §0.1, §3; `45_I4` OQ 8).
- **Resolved conflicts to confirm:** CF-142 (`webset.search.updated` logged and coalesced), CF-143 (404 `ITEM_SUPERSEDED` plus correction records), CF-147 (use the WebCode dataset count), CF-148 (keep the 410).
- **Re-derived claim:** CL-230 (A2-181) → CL-609; RK-017 mitigated by REQ-I4-02; RK-031 partly mitigated by self-hosted lanes, caching and async lanes (`45_I4` §Register deltas).

### 9.3 Non-operator open questions (for plane rows and X2)

- **K1:** equivalence gates per class (OQ-288 with E3, K4); verifier calibration and the checkpoint choice (REQ-I1-20); exhaustion and novelty thresholds (OQ-273); Websets calibration sets and precision targets (OQ-281); A-I5 measurements (OQ-299); K1 has no note (OQ-276).
- **K4:** ρ and price placeholders (OQ-269); our ACU stand-in and the large verifier class's price (OQ-280).
- **X2 fidelity probes:** Answer inline citation rendering (OQ-263) and schema limits (OQ-264); latency targets for `fast`, `pro`, `research` (OQ-266); empty-run webhooks (OQ-282); `refresh` and `webset.paused` (OQ-283).
- **B1/X2:** Agent event retention (OQ-289); fallback visibility (OQ-291); the `max` effort profile (OQ-272).
- **H2/G5:** the job floor at 10× (OQ-292).
- **J2/K3:** text-free `SynthesisRecord` under ZDR (OQ-267).
- **F5:** per-attribute coverage for compiled criteria (OQ-278); **G2:** a code-capable embedding space (OQ-296); **I5/F2:** module → package mapping (OQ-297); **C1/D1:** Markdown variants as alternate representations (OQ-298); **D3:** the version interval as a cluster-splitting key (OQ-301).
- **I2/I3 boundary:** who owns the shared collection engine (OQ-275, OQ-279) — see X-5.

### 9.4 Contradictions and gaps (each becomes an X2 item)

**Registered conflicts the stream raised or touched:**

| CF | Between | Proposed resolution | State |
|---|---|---|---|
| CF-135 | `45_I4` D9 vs `41_H2` DD5 / `44_H5` D9 (via `46_I1` D11) | I4 D9 governs prompt-keyed gateway caches; H2's tenant- and release-scoped exact repeats allowed for non-ZDR | open |
| CF-136 | `43_H4` REQ-H4-01 vs `46_I1` D7 | amend REQ-H4-01 by alias | open |
| CF-137 | B2 `answer_tokens` and one execution vs the alias mix | worksheet delta (DI-356, DI-357) | open |
| CF-138 | `44_H5` rank order vs FreshPrompt ordering | a `temporal` pack policy for QC-07, K1-gated | open |
| CF-139 | B2/I4 Agent sizing vs I2's effort mix | keep B2 for capacity; add `agent_effort_mix` | open |
| CF-140 | `43_H4` D12 shuffle-and-aggregate vs I2's verification rounds | no contract change | open |
| CF-141 | `14_B3` D10 assumes `first_visible_release`; no producer | CT-268; X2 assigns G4/G5 | open |
| CF-144 | B2 "tokens, not GPUs" vs self-hosted bulk lanes | K4 decides the mix; E3 sizes the lane | open |
| CF-145 | `41_H2` D11 "not retried; fall back" vs gateway failover | the single failover is the fallback; fold the wording | open (wording) |
| CF-146 | `cancelling` visible on Batch only vs internal for every kind | adapter mapping | open |
| CF-149 | `verify_model_params` / `verify_mfu` defined twice (4×10⁸ / 0.25 vs 8×10⁹ / 0.30) | different workloads; rename per workload | open |
| CF-150, CF-151 | "statement", "attempt" homonyms | register both senses | open |

**Found in synthesis** (not registered; each recommended as an X2 item):

- **X-1 — In-flight cap per Websets search contradicts I4.** `45_I4` REQ-I4-16 caps in-flight tool **and LLM** calls per job at 16 (ultra 32); `48_I3` D15 and §0.3 allow ≤ 32 verifications (LLM calls) in flight per search, and I3's throughput NFR (≥ 1.5 candidates/s per search) rests on that. *Recommendation:* I4's cap becomes per-kind in CT-252/CT-047 caps (separate tool and LLM in-flight caps), with Websets at 16 tools / 32 LLM calls.
- **X-2 — Three things called "verify".** I1's read-pool `verify` role is a 0.4B NLI cross-encoder (DI-360, DI-365); I4's `verify-small` lane is an 8B self-hosted LLM (DI-386); I2's `verifier` role and I3's Stage 1/2 are LLM classes routed by the gateway (`47_I2` D11; `48_I3` D4). CF-149 covers the worksheet names; the model-role and class names on CT-016/CT-275 need the same split (e.g. `verify-nli` vs `screen-small`).
- **X-3 — I4's token split and self-hosted lane rest on B2's Websets line, which I3 calls an upper bound.** §6.8: with I1, I2 and I3's deltas the synchronous share is ≈ 79% (≈ 87% at I3's target cascade), above I4's 0.70 interactive floor, and the bulk lane is ≈ 38–63 H100s (≈ 19–32 at target) instead of 65–108. *Synthesis inference:* the 0.70 floor and the lane size should be re-derived from the revised mix; K4 and E3 own the numbers.
- **X-4 — Agent sizing** (CF-139): I2's derived 234 concurrent runs, 46 exec/s and 72 calls/s vs 360, 80 and 100.
- **X-5 — The shared collection engine has two owners and two verdict vocabularies.** I2 asks I3 to adopt CT-254 `Finding` (`supported / contradicted / absent / cannot_verify`) and offers its verifier (OQ-275); I3 defines CT-262 (`yes / no / unclear` per criterion) and CT-260…264, and assumes I3 owns the frontier and estimators (OQ-279). Neither read the other (§1). *Recommendation:* X2 names one owner for the collection engine (route union, frontier, cascade, estimators) and defines the mapping criterion verdict ↔ finding verdict (I2 already maps `unclear` → `cannot_verify`, `47_I2` §5.3).
- **X-6 — INV-127's scope over Agent text.** INV-127 says no delivered factual statement lacks a `supported` verdict; I2 checks only a reserve-sized sample of sentences at `minimal`/`low` (REQ-I2-19). Either INV-127 is scoped to synchronous synthesis, or the low efforts' finish reserve must fund a full check.
- **X-7 — Three meanings of `confidence ∈ low | medium | high`.** I1 derives it from calibrated NLI support (D8); I2 from evidence structure (independent sources, primary source, agreement; REQ-I2-20); I3's verdict confidence is a calibrated log-probability against per-slice thresholds (D4). Same enum on similar wire fields; X2 decides whether one definition governs or each surface documents its own.
- **X-8 — HLD v1 diagram label.** `Y2` §4.1 lists "deep-lite / deep loops" in I2's box; the loops are H2/H4's (41_H2 REQ-H2-24; CT-235), I2 excludes them (`47_I2` §0.1, D7), and I1's `pro`/`research` aliases call them (`46_I1` D7). Move the label to H2/H4 in HLD v2.
- **X-9 — Generative caching** (CF-135); **X-10** — Answer's H4 stage set (CF-136); **X-11** — Answer worksheet line (CF-137).
- **X-12 — Disconnect semantics per surface.** REQ-B1-25 and `45_I4` DD3 say a disconnect never cancels a *job*; `46_I1` D5 aborts a synchronous Answer stream on disconnect and leaves it unbilled before `citations`. Consistent, but the rule should be stated per lane (job vs synchronous) in the contract map, with J1's disconnect-before-citations abuse alarm (DI-366).
- **X-13 — Release stamps** (CF-141): Monitors' window semantics depend on CT-268, which has no producer; the publication-date fallback is weaker and disclosed (`48_I3` D12).
- **X-14 — Inconsistent price placeholders.** I2's COGS caps assume $0.30/M blended small-model tokens (`47_I2` §1.1), I3 uses $0.08/M self-hosted (DI-381), I4 quotes $1/MTok listed input (`45_I4` §1); I2 D11 assigns the small roles to the self-hosted bulk class. *Synthesis inference:* I2's fixed-effort COGS estimates are conservative if the small roles run self-hosted. Two ACU stand-ins (OQ-268, OQ-280) should be one K4 price book.
- **X-15 — I3's target arithmetic misses its own NFR.** The target cascade gives ≈ $3.7×10⁻⁵ per candidate against the ≤ $3×10⁻⁵ p50 target (`48_I3` DD1, §0.3), and the hard example at the PROPOSED cascade (≈ $0.90) exceeds Exa's retail (≈ $0.835) (§6.6). K1 measures Stage 0 coverage; K4 prices; RK-175 stands.
- **X-16 — Gateway wording** (CF-145) and `cancelling` (CF-146); **X-17** — homonyms (CF-150, CF-151).
- **X-18 — I3 was written before the F notes.** OQ-278 (coverage per compiled predicate) and I3's use of F4 acceptance states (`48_I3` DD2) should be checked against `33_F5` and `32_F4`, which now exist.
- **X-19 — Monitor LLM calls.** I4's `monitor_llm_calls_per_run` = 2 on every run vs I3's 0 calls on ≈ 70% of runs (DI-385 vs DI-384); §6.8 gives ≈ 7 calls/s instead of ≈ 23.
- **X-20 — I5's requirements on rows without notes at writing:** G1 analyser and `code_symbols` field; the D3 cluster-splitting key (OQ-301); H4 version-feature values; H5 reserved code windows (DI-396, DI-397). X2 confirms the owners accept them.

### 9.5 Risks

| RK | Risk | L / I | Mitigation | Owner |
|---|---|---|---|---|
| RK-179 | Provider capacity at the design point (≈ 56× one top tier) | high / high | multi-provider custom capacity, self-hosted lanes, partitions | I4, K4, X3 |
| RK-175 | Verification COGS per candidate exceeds Exa's implied retail on hard queries | high / high | Stage 0 coverage, narrow escalation, self-hosted Stage 1 | I3, F5, K4 |
| RK-169 | The verifier GPU line (≈ 37) is unbudgeted in `13_B2` | high / low | design-input delta (DI-360) | E3, K4 |
| RK-165 | Verifier false accepts (paraphrased numbers, negation) | medium / high | Tier 1 literals; independent K1 judge | I1, K1 |
| RK-166 | Faithful citation of an adversarial or wrong page (support ≠ truth) | medium / high | corpus selection, H4 penalties, conflict rule, injection slice | D3, H4, I1 |
| RK-177 | Verifier drift under unchanged model names changes membership | medium / high | pinned versions, canaries, `successRate` alarms | I3, I4, K1 |
| RK-181 | A provider changes model behaviour under a stable name | medium / medium | pinned snapshots; K1 canary per class | I4, K1 |
| RK-170 | Model cost drift makes fixed efforts hit caps silently | medium / medium | per-profile stop-reason gates; K4 re-pricing | I2, K1, K4 |
| RK-171 | Over-nulling lowers row F1 | medium / medium | null-rate vs gold; verification rounds | I2, K1 |
| RK-167 | Over-dropping makes answers terse | medium / medium | re-attribution; dropped-per-answer SLO; optional annotate | I1, K1 |
| RK-168 | Provider TTFT and decode variance break the 2 s output budget | medium / medium | output caps; fast-TTFT classes; in-class failover | I1, I4 |
| RK-176 | Capture–recapture misleads under route dependence | medium / medium | lower-bound labelling; known-population slices; certified sampling | I3, K1 |
| RK-174 | Ultra concentration causes tenant unfairness at the quota layer | medium / medium | per-tenant in-flight caps; partitions | I2, I4 |
| RK-173 | Internal eval suites overfit or get memorised | medium / medium | committee-built gold; regeneration every 3–6 months | K1 |
| RK-183 / RK-184 | Monitor herds hit ramp limits; controller version skew on 3-hour runs | medium / medium | jitter and pre-warm; pinned versions and replay tests | I4 |
| RK-180 | Minute-bucket reconciliation is imprecise when holds share a pool-minute | medium / low | residual allocation; per-criticality pools | I4, J1 |
| RK-172 | Misleading leads in findings burn budget | medium / low | caps; novelty stop; source-quality priors | I2 |
| RK-182 | Timing side channel through shared provider prompt caches | low / medium | tenant boundary marker; per-tenant workspaces; salts | I4, K3 |
| RK-178 | Write-back leaks tenant research interest | low / high | opt-in, delay, de-identification, k-threshold | I3, J2 |
| RK-185…187 | Version mis-attribution at scale; context harm on frequent APIs; typosquatted packages | not rated | per-host version metrics; omission floor and harm gate; extractive packs and catalogue checks | I5, K1 |
| RK-188 | Licence exposure for repository content | not rated | operator ruling (OQ-295) | I5 |
| RK-189 | Lens staleness: Exa's code surface changed within ≈ 7 months (instance of RK-005) | not rated | dated lens labels | I5 |

---

## 10. REQ index (every REQ the stream emitted, with a proposed spec-Part target)

Stream I emitted **157 REQs**: REQ-I4-01…34, REQ-I1-01…32, REQ-I2-01…31, REQ-I3-01…34, REQ-I5-01…26. Y9 emits none (no new facts). Part targets are this synthesis's mapping onto meta-plan §7. **Part X (Agentic products) is primary for every row**; the other Parts are where the REQ is enforced or consumed. O1 ratifies the targets.

| REQ ids | Topic | Proposed Part |
|---|---|---|
| REQ-I4-01, 02 | one job store per region implementing CT-047; the create transaction (idempotency, concurrency, envelope lease, created event, id first) | X, XI |
| REQ-I4-03, 04, 05 | the three-phase step protocol; pure controllers with deterministic step ids; references not payloads | X, III |
| REQ-I4-06, 07, 08 | billable and COGS ledgers; upper-bound reservations; the finish reserve | X, XI, XII |
| REQ-I4-09, 10, 11 | holds until reconciled; log-ordered billing; envelope leases from J1 | X, XI, III |
| REQ-I4-12, 13, 14 | log-first cancel with provider abort; stop as a finish phase; fenced leases | X, III |
| REQ-I4-15, 16, 17 | tool calls through H2 at JOB criticality with one read set each; per-job and per-tenant caps; job isolation | X, IX |
| REQ-I4-18, 19, 20 | the gateway as the only generative egress; routing by class with recorded in-class fallback; ZDR and region routing | X, VI, XII |
| REQ-I4-21, 22, 23 | quota pools with provider accounting and criticality partitions; ramp pacing; one retry layer | X, XII |
| REQ-I4-24, 25, 26 | prefix ordering and tenant salts; no generative response cache; COGS attribution and hourly reconciliation | X, XII |
| REQ-I4-27, 28, 29 | logged events and id-less ticks; the webhook dispatcher; schedules from a due-time table | X, XI |
| REQ-I4-30, 31, 32 | per-region topology and read-your-writes; redaction of job outputs at read; retention and ZDR shredding | X, III, XII |
| REQ-I4-33, 34 | BATCH async lanes; pinned controller versions | X, XII, XV |
| REQ-I1-01, 02, 03 | Answer as an H2 plan template with one read set; one synthesis engine; the pack as the only page input | X, IX |
| REQ-I1-04…09 | the verifier: supported verdicts; Tier 0 and Tier 1; calibrated Tier 2; re-attribution; precision pruning; Tier 3 on loop aliases | X, XII |
| REQ-I1-10…13 | sentence-gated Answer SSE; ≤ 1 Search reset; ≤ 1 repair then drop or null; disclosure in `extended` | X, I |
| REQ-I1-14, 15, 16 | the LLM-free empty gate; status from verified coverage; contradictions and conflicts | X |
| REQ-I1-17, 18, 19 | alias profiles and deadlines; no class change; `standard` latency at load | X, IX, II |
| REQ-I1-20, 27 | the K1 checkpoint selection; Answer and synthesis slices | X, XII |
| REQ-I1-21, 22 | instruction precedence and datamarking; link hygiene | X, XII |
| REQ-I1-23, 24, 25 | cite-enum schema augmentation; schema limits; verifier-derived confidence | X, I |
| REQ-I1-26 | cited-only `citations[]` from the same observation | X, I |
| REQ-I1-28 | `SynthesisRecord` per synthesis, text-free under ZDR | X, XII |
| REQ-I1-29 | billing at the `citations` chunk | X, XI |
| REQ-I1-30, 31, 32 | H2 exact-repeat cache for non-ZDR; region pinning; the `temporal` pack policy | X, IX, XII |
| REQ-I2-01, 02 | `agent_run` as an I4 kind; pinned `EffortProfile`s | X |
| REQ-I2-03…06 | fixed prices and COGS caps; the contact-enrichment allowance; the finish reserve; cap → stop-reason mapping | X, XI |
| REQ-I2-07, 08 | the controller's stop ladder; exhaustion only at `high`+ | X, III |
| REQ-I2-09, 10, 11 | schema compilation and satisfiability; assembly from cells; validation modulo evidence-nulls | X, I |
| REQ-I2-12, 13 | three-valued verification; the row-key ladder and exclusions | X, VII |
| REQ-I2-14, 15, 16 | isolated readers; no page text in the planner; live-fetch URL provenance | X, XII |
| REQ-I2-17, 18 | branch searches via H2 JOB `auto` + objective + highlights, no nested `deep`; KE cursor first for typed lists | X, IX, VII |
| REQ-I2-19, 20 | ledger-bound citations with the I1 support check; evidence-structure confidence | X |
| REQ-I2-21, 22 | continuation by reference; input rows | X |
| REQ-I2-23, 24 | model classes per role; the event vocabulary | X, I |
| REQ-I2-25, 26, 27 | K1: two harnesses and graders; memorisation and degraded-search validity; per-effort release gates | X, XII |
| REQ-I2-28…31 | verification rounds; the `auto` ladder; outline-first text; `effort: max` (C2) | X |
| REQ-I3-01…04 | job kinds per search/enrichment/import/run; the persisted plan; the route union; dedup before paid steps | X |
| REQ-I3-05, 06 | item keys, never minting; KE cursor expiry | X, VII |
| REQ-I3-07…13 | the cascade; open-world Stage 0; cited verdicts; all-`yes` items; verdict reuse; `override`/`append`; `successRate` | X, XII |
| REQ-I3-14, 15 | KE-first enrichment with validated values; contact data never in the KE | X, XII |
| REQ-I3-16, 17 | reservations and billable units; out of credits | X, XI |
| REQ-I3-18, 19 | recall by method; preview estimates | X |
| REQ-I3-20, 21 | `item_seq` and the item-event transaction; coalesced search updates | X, I |
| REQ-I3-22, 23 | the identity reconciler; `maxPeoplePerCompany` | X, VII |
| REQ-I3-24 | imports, scope, exclude and relationship scope (C1) | X |
| REQ-I3-25…28 | release-clock monitor windows; drop-before-model; no re-delivery by default; no empty-run webhooks (C1) | X, VIII |
| REQ-I3-29, 30 | Websets monitor `search` runs (C1) and `refresh` runs (C2) | X |
| REQ-I3-31, 32 | deny set at every read and send; per-search and per-team fairness | X, XII |
| REQ-I3-33, 34 | HD-8 write-back (C3); verdict lineage | X, VII, XII |
| REQ-I5-01 | no `/context` endpoint; the Search-with-highlights recipe | X, I |
| REQ-I5-02, 03 | `PackageCatalogue@gen` in the manifest and bound to `R`; per-ecosystem precedence | X, VII, VIII |
| REQ-I5-04, 05 | `code_facets` rules R1–R7; alias resolution at `t_fetch` | X, VI |
| REQ-I5-06, 07, 08 | `CodeIntent` with corroboration; version-feature values; never an inferred filter | X, IX |
| REQ-I5-09, 10 | example records over H5 units; the error-tolerant parser | X, VI |
| REQ-I5-11…15 | reserved code windows; the CPU ensemble; policy `code@v`; extractive packs; compat unchanged | X, IX |
| REQ-I5-16, 17, 18 | registry adapters and release events; lane `LR`; the catalogue watermark | X, IV, XII |
| REQ-I5-19 | the version interval as a D3 cluster-splitting key | X, V |
| REQ-I5-20, 21, 22 | S-QC09 sub-slices, controls and harm; deterministic H-PKG gate; post-cutoff task generation | X, XII |
| REQ-I5-23 | repository acquisition by polite crawl with licence flags | X, IV |
| REQ-I5-24, 25 | removal of examples from every derived structure; the `package_demand` aggregate | X, XII |
| REQ-I5-26 | a C2 dedicated example index when the gate requires it | X, VIII |
