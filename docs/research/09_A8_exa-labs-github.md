# 09_A8 — exa-labs GitHub audit: SDKs, MCP, benchmarks and fork signals (as of 2026-11-29)

**Stream:** A
**Ledger rows covered:** A8
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, common brief v2)
**Depends on notes:** 01_A7 (macro-architecture), 03_A3 (current product contracts: the comparison baseline), 04_A4 (F21 repo inventory; rows 56–58 of the chronology). Cited, not redone.
**Confidence overall:** high for what the code says (every code claim is pinned to a commit SHA and was read, not executed); medium for what the code implies about Exa's production systems (clients, adapters and forks are indirect evidence); low for anything inferred from forks (E6).

> **As-of rule.** Inventory fetched 2026-11-29T20:32:16Z via authenticated `gh api` (read-only; authenticated only for API rate limits, with no exa-labs membership; every repository listed is public). Clones (`git clone --depth 1`) at 2026-11-29T20:32:33Z into the scratchpad. The OpenAPI JSON and `llms.txt` re-fetched 2026-11-29T20:33:53Z for the diff. Fork comparisons 2026-11-29T20:37:53Z–20:39:12Z. Agent quickstart re-fetched 2026-11-29T20:39:57Z. No code was executed. No API key was used.
>
> **Scratchpad root** (abbreviated below as `$GH`): `<scratchpad>`.
>
> **Quotations.** Short excerpts from MIT-licensed exa-labs repositories (each repository's licence is in the inventory below) are quoted for commentary. The unlicensed `openapi-spec` repository is read as documentation and quoted only for field names.

## Headline: what the code shows that the docs and blog do not

1. **There is a whole undocumented beta surface in the SDKs.** Both SDKs ship an **Agent Monitors** API (`/agent/monitors`, beta `agent-monitors-2026-08-04`). It keeps an *entity × field* table fresh on a cadence, with per-cell citations, a versioned change feed, backtests over past news windows and an `Idempotency-Key`. They also ship a **`max`** Agent effort level (beta `agent-max-effort-2026-07-27`). Neither appears in the published OpenAPI (42 paths, 64 operations), the `openapi-spec` repo or the docs index (F9, F10). This is the most Knowledge-Engine-shaped contract Exa has exposed anywhere.
2. **At the pinned v2.29.0 SHAs, neither SDK retries.** A whole-repo grep at those SHAs finds no retry logic in either SDK. Retries exist only in Exa's MCP server (2 retries on 5xx, *not* on 429) and in its benchmark harness (5 attempts on 429 and 5xx). Those are three different policies (F2). This promotes 03_A3 F34's "not found" to VERIFIED.
3. **The error contract has two envelopes.** The legacy one is `{error: string, requestId, tag}`. The structured one, `{error: {type, code, message, detail}, requestId}`, is used by the Agent and monitors surfaces. The Python SDK parses neither: it raises a bare `ValueError("Request failed with status code N: <body>")` (F4). 03_A3 F3 documents only the legacy envelope.
4. **Client defaults are not wire defaults.** Both SDKs add `contents.text.maxCharacters = 10,000` by default to every `search()`/`get_contents()`/`find_similar()` call that sets no content option. The MCP server uses 3,000 characters, and the Vercel AI SDK tool uses 1,000 characters plus the deprecated `livecrawl: "fallback"` (F5). The wire default is "no contents" (INFERRED from the SDK code; 03_A3 F11).
5. **The MCP server is the reference agent-facing contract.** It has three default tools (`web_search_exa`, `web_fetch_exa`, `agent_run`), one opt-in tool and nine deprecated ones (F13). Its `agent_run` implements a resumable long-running tool protocol: a 45 s call window, 15 s heartbeats, resume by `runId`, and "an interrupted tool call is not cancellation". Its code also names an open duplicate-run hazard (F15).
6. **Exa now steers builders off Websets.** Its official agent skill says "Do not start new collection-building work on Websets; new work goes directly to `/agent`", and it ships a Websets→Agent migration guide (F22). This bears directly on how deep the clone's Websets design should go (q-candidate).
7. **The benchmark harness is a reusable evaluation design** (F17, F18): a fixed agent loop with swappable search adapters, deterministic graders where possible, two-axis LLM judging (correctness × groundedness), three-level table F1, and task-level bootstrap CIs.
8. **Still no engine code.** No crawler, index, data-platform, Knowledge Engine or Websets-backend source is public (re-confirms 04_A4 F21). The forks with Exa commits add weak (E6) signals: Flyte (workflow orchestration, with 2026 Exa commits, which **corrects** 04_A4 F21), a multi-region AWS cloud-provider patch, a GPU-cloud virtual kubelet, vLLM-on-Neuron, a Nix build toolchain and an in-browser fastText (F21).

## Repository inventory (108 public repos: 51 originals, 57 forks)

Inventory source: `gh api --paginate 'orgs/exa-labs/repos?per_page=100&type=all'`, retrieved 2026-11-29T20:32:16Z. "Active" means pushed on or after 2026-08-31 (≤ 90 days before retrieval). 13 of 51 originals and 10 of 57 forks are active. 5 originals and 2 forks are archived. Stars are a popularity signal only. Purposes come from the repo description; ✱ marks repos whose code was read in this row.

### Originals (51)

| Repo | Purpose (class) | Lang | Last push | ★ | Licence | Active |
|---|---|---|---|---:|---|---|
| ✱ agent-skills | Official agent skills for the Exa API (usage guidance) | — | 2026-11-23 | 77 | MIT | yes |
| ✱ exa-mcp-server | Hosted + local MCP server (contract) | TS | 2026-11-21 | 5,279 | MIT | yes |
| n8n-integration | n8n node (integration) | TS | 2026-11-20 | 4 | MIT | yes |
| ✱ exa-py | Python SDK (contract) | Py | 2026-11-19 | 240 | MIT | yes |
| ✱ exa-js | JS/TS SDK (contract) | TS | 2026-11-19 | 134 | MIT | yes |
| ✱ benchmarks | Open search-API benchmarks and harness (eval) | Py | 2026-11-02 | 19 | MIT | yes |
| exa-antigravity-plugin | Antigravity / Gemini CLI plugin, "no API key needed" (integration) | — | 2026-11-02 | 1 | MIT | yes |
| ✱ openapi-spec | Raw OpenAPI spec (contract; no licence, so read as documentation and never vendored, 03_A3 F1) | TS | 2026-11-02 | 6 | — | yes |
| exa-cursor-plugin | Cursor plugin (integration) | Shell | 2026-10-28 | 10 | MIT | yes |
| ✱ company-researcher | Company research demo (usage pattern) | TS | 2026-09-27 | 1,545 | MIT | yes |
| exa-for-sheets | Google Sheets extension (integration) | JS | 2026-09-23 | 10 | — | no |
| zed-exa-mcp-extension | Zed MCP extension (integration) | Rust | 2026-09-21 | 29 | MIT | no |
| ✱ websets-mcp-server | Websets MCP server (contract) | TS | 2026-09-21 | 7 | MIT | no |
| exa-convex | Convex component (integration) | TS | 2026-08-04 | 2 | — | no |
| exa-grok-plugin | Grok Build plugin (integration) | — | 2026-07-27 | 5 | — | no |
| kiro-power-exa | Kiro power (integration) | — | 2026-07-16 | 3 | MIT | no |
| exa-apify-actor | Apify actor (integration) | Py | 2026-07-10 | 0 | — | no |
| ✱ ai-sdk | Vercel AI SDK search tool (integration) | TS | 2026-06-25 | 41 | — | no |
| obsidian-exa-search | Obsidian plugin (integration) | TS | 2026-06-24 | 0 | MIT | no |
| ✱ vdp-fingerprints | Vulnerability-disclosure duplicate fingerprints (security process) | Py | 2026-05-31 | 0 | — | no |
| exa-nextjs-search-template | Next.js starter (demo) | TS | 2026-05-26 | 1 | — | no |
| ibm-exa | WatsonX notebook (integration) | Jupyter | 2026-05-21 | 4 | — | no |
| ✱ integrations-dashboard | Integration-health dashboard (public repo described as internal-use tooling; tree listed only) | TS | 2026-05-07 | 1 | — | no |
| company-enrichment-demo | Enrichment via Answer (demo) | TS | 2026-04-07 | 3 | — | no |
| exa-airtable | Airtable (integration) | JS | 2026-03-26 | 1 | MIT-0 | no |
| chatbot-demo | Chatbot (demo) | JS | 2026-03-25 | 0 | — | no |
| film-tracker-sf | (no description; demo) | TS | 2026-03-24 | 0 | — | no |
| exa-haystack | Haystack (integration) | Py | 2026-03-12 | 1 | Apache-2.0 | no |
| exa-dspy | DSPy tools (integration) | Py | 2026-02-24 | 1 | — | no |
| dify-exa | Dify plugin, incl. find similar and answer (integration) | Py | 2026-02-09 | 0 | — | no |
| opus-v-oai | Reaction-analysis demo (demo) | TS | 2026-02-06 | 3 | — | no |
| ✱ search-latency-bench | Search-API latency utility (eval) | Py | 2026-02-05 | 1 | — | no |
| demo-moltbook-search | Moltbook search (demo) | TS | 2026-02-02 | 1 | — | no |
| startup-idea-validator | Company-search demo (demo) | TS | 2026-01-29 | 3 | — | no |
| Demos | Demo collection (demo) | JS | 2026-01-22 | 0 | — | no |
| pnpm2nix | Load pnpm lockfiles into Nix (build tooling) | Nix | 2026-01-13 | 0 | MIT | no |
| exa-writing-assist | Writing/citation assistant (demo) | JS | 2025-12-21 | 39 | — | no |
| gemini3-exa | (no description; demo) | TS | 2025-11-18 | 2 | — | no |
| ✱ exa-hallucination-detector | Claim-verification demo (usage pattern) | TS | 2025-11-12 | 335 | — | no |
| exa-deepseek-chat | Chat + search demo | TS | 2025-10-10 | 733 | — | no |
| substack-exa-search | Substack search demo | TS | 2025-09-16 | 6 | — | no |
| roast-my-website | Demo | TS | 2025-08-22 | 10 | — | no |
| gpt-oss-exa-chat | Chat demo | TS | 2025-08-07 | 8 | — | no |
| ✱ websets-news-monitor | Websets news-monitor demo (usage pattern) | TS | 2025-07-22 | 38 | — | no |
| research-paper-app | Paper Q&A demo | TS | 2025-06-18 | 26 | — | no |
| exa-o3mini-chat | Chat demo | TS | 2025-06-04 | 43 | — | archived |
| answer-chat-app | Answer-endpoint chat demo | TS | 2025-06-04 | 28 | — | no |
| jfk-files-app | Document-chat demo | TS | 2025-03-19 | 43 | — | archived |
| (one archived 2024 repository, unrelated to the product; name omitted under Q-37) | (not read: out of scope) | TS | 2024-08-07 | 2 | — | archived |
| exa_node | (empty; legacy) | — | 2024-01-22 | 0 | — | archived |
| test | test | — | 2024-01-21 | 0 | — | archived |

**Class totals (originals):** contracts 5 (two SDKs, two MCP servers, the OpenAPI spec) · evaluation 2 · agent-usage guidance 1 · integrations/plugins 17 · demos 21 · build, security and internal-use tooling (public repos) 3 · empty/legacy 2. **No original repo contains crawler, index, data-platform, Knowledge Engine or job-runtime code.**

### Forks (57), with Exa-side commits

"Ahead" is `ahead_by` from `GET repos/<upstream>/compare/<upstream-default>...exa-labs:<fork-default>`. It is an **upper bound** on Exa-authored commits, because a fork whose default branch differs from upstream's can carry old upstream commits. Rows marked † are cited from 04_A4 F21 and were not re-compared here.

| Fork (upstream) | Domain | Ahead | Last push | Signal (E6 unless noted) |
|---|---|---:|---|---|
| flytekit (flyteorg) | Workflow orchestration SDK | 142 | 2026-09-10 | 2026 commits: AWS STS presigned-URL auth, gRPC metadata, ImageSpec changes |
| flyte (flyteorg) | Workflow orchestration platform | 44 | 2026-09-11 | 2026 Exa merges: single-binary ordered shutdown, webhook certs, **kfoperators stale-CR/gang-wait** (corrects 04_A4 F21 "no Exa commits") |
| flyteconsole (flyteorg) | Flyte UI | 7 | 2026-01-16 | default filters; "create flyteconsole ecr repo" (AWS ECR) |
| kuberay † | Ray on Kubernetes | +34 | 2026-04-28 | per 04_A4 F21 |
| cloud-provider-aws (kubernetes) | K8s AWS cloud provider | 5 | 2026-06-03 | "feat(multi-region): actively manage cross-region nodes + ignore foreign clouds" |
| k8s-runpod-kubelet (gpuconduit) | Virtual kubelet for GPU jobs on RunPod | 12 | 2025-08-25 | pod/port lifecycle fixes (burst GPU capacity from a GPU cloud) |
| vllm-neuron (vllm-project) | vLLM on AWS Neuron | n/a (no common ancestor; branch `release-0.5.0`) | 2026-10-01 | tracks Neuron inference |
| neuronx-distributed-inference, aws-neuron-sdk (aws-neuron) | Neuron inference | 0 | 2026-08-31 / 2026-06-09 | no Exa commits |
| volcano †, franz-go †, librdkafka †, lopdf † | batch scheduler, Kafka clients, PDF | 0 | 2026 | per 04_A4 F21: no Exa commits |
| fastText † (facebookresearch) | short-text classifier | +19 | 2026-02-10 | per 04_A4 F21 ("--no-eos option for short text performance") |
| fastText.wasm (DreamOfIce) | fastText in WASM | 4 | 2026-02-04 | renamed `@exa-labs/fasttext-wasm`, ships built `dist/` (classifier in JS runtimes) |
| htmldate † | publication-date extraction | +3 | 2025-05-16 | per 04_A4 F21 |
| milvus-sdk-rust † | vector-DB client | +3 | 2025-09-26 | per 04_A4 F21 |
| prom-client (prometheus) | Node metrics | 12 | 2025-12-06 | worker-thread metric serialisation |
| nix2container, tilt, determinate, nix-auto-follow, pnpm2nix (orig.) | Nix build/deploy toolchain | 22 / 25 / 6 / 4 | 2026 | eval-performance and build fixes; Nix is the build substrate |
| nix-src (DeterminateSystems) | Nix | INACCESSIBLE: compare returned 404 (`main...exa-labs:main`) | 2026-11-29 | — |
| nix, old-upstream-nix-fork, nixpkgs, hydra, colmena, crate2nix, gobuild.nix | Nix ecosystem | 0 | 2026 | no Exa commits |
| simple-evals (openai), hle (cais) | public eval harnesses | 4 / 4 | 2025 | "Enable Samplers", async fixes |
| openclaw, opencoded (opencode), superset, background-agents | coding/assistant agents | 11 / 5 / 0 / 0 | 2026 | Slack mute command; Postgres migration (public repos described as internal-use agent tooling) |
| Megatron-DeepSpeed (deepspeedai) | LM training | 4 | 2022-06-20 (commits 2021-10) | "added ccnews training script" (pre-2022 training experiments; HD-9 makes this lens-only) |
| DeepSpeed | training | 0 | 2025-09-02 | — |
| dify-plugins (+5), haystack-integrations, crewAI, dspy, line, cookbook-fireworks-exa | partner-ecosystem listings | 0–5 | 2026 | integration PR scaffolding |
| flagger (+5), tilt, oauth2-proxy (0), cacheable (0), markdown-oxide (0), zed (0), quick-protobuf (0), ngrok-api-python (+1), terraform-aws-vpc (+1: "increased nat timeout to 15m"), LibreChat (0), BetterChatGPT (+15), next-auth (+1) | infra/dev tooling, old UI forks | — | 2021–2026 | weak or none |
| exa-py-beta, exa-js-beta | public, archived forks of a 2024 private-beta SDK | 0 | 2024-07-25 | archived |


## Findings

### Cluster 1: SDK clients (`exa-py@cc3fbfd6`, `exa-js@caa21af5`)

### F1 — Both SDKs are at 2.29.0 and expose the same namespaces, including a client for the retired (410) Research endpoint and an SDK-only beta namespace

**Claim:** `exa-py` 2.29.0 (`cc3fbfd6cd5930b1270c91362ce136cae6ce3e61`, committed 2026-11-19) and `exa-js` 2.29.0 (`caa21af54f74ad11f494cc0560b1d07e062bf51c`, 2026-11-19) expose the same surfaces:
- top-level `search`, `stream_search`, `get_contents`, `find_similar` (deprecated decorator), `answer`/`stream_answer`;
- `monitors` → `/monitors`, `websets` → `/websets/v0/...`, `research` → `/research/v1` (the endpoint is retired with HTTP 410, per 03_A3 F25), `agent.runs` → `/agent/runs`;
- `beta.agent.monitors` → `/agent/monitors` (F9);
- tool helpers for the OpenAI (Chat and Responses) and Anthropic SDKs.

The two SDKs differ in transport: the sync Python client uses Requests and the async one uses HTTPX; JS uses `fetch`. The User-Agent is `exa-py/<version>` and `exa-node <version>` respectively. The base URL comes from `base_url` / `baseURL`, then `EXA_BASE_URL`, then `https://api.exa.ai`. The docstring example for the EU region is `https://api.eu.exa.ai`. `api_key` may be a function that is called before each request, which supports key rotation.
**Status:** VERIFIED
**Evidence class:** E1 (Exa-authored code); E2 where it encodes the public contract
**Evidence:** `$GH/exa-py/pyproject.toml` (L3 `version = "2.29.0"`); `exa_py/api.py` L79–86, L2501–2590 (constructor, namespaces, User-Agent, base URL); `exa_py/research/base.py` L41 (`/research/v1`); `exa_py/agent/base.py` L20 (`/agent/runs`); `exa_py/agent/monitors/base.py` L21 (`/agent/monitors`); `exa-js/package.json` (`"version": "2.29.0"`); `exa-js/src/index.ts` L50–70, L1577, L1591.
**Retrieved:** 2026-11-29T20:32:33Z (clone)
**Implication for the spec:** The clone's SDK surface (thin, Q-4) mirrors these namespaces. It should drop the research client (the endpoint is retired) and expose a key-provider callback for rotation (REQ-A8-07).
**Outline delta:** CONFIRMS 03_A3 F34; EXTENDS it (beta namespace, key provider, EU base URL).

### F2 — Neither SDK retries; Exa's MCP server and its benchmark harness each retry differently

**Claim:** A whole-repository grep of `exa_py/` and `exa-js/src/` for `retry|retries|backoff|Retry-After|429` finds **no retry logic**. The only loops are the polling helpers (F3). Two other Exa-authored components do retry:
- **`exa-mcp-server`** retries `ExaError`s with status ∈ {500, 502, 503, 504}, at most twice, with delays of 1 s and then 2 s (`retryOnTransient`, `baseDelayMs * 2 ** attempt`). It does **not** retry 429. Instead it turns a free-tier 429 into an upgrade message flagged with `_meta["ai.exa/rateLimited"]`.
- **`benchmarks`** (the Exa searcher adapter) retries {429, 500, 502, 503, 504} and timeouts, up to 5 attempts, sleeping `2**attempt` s.

**Status:** VERIFIED. This **promotes** 03_A3 F34's "no retries found in five files" to VERIFIED for the whole SDK at these SHAs.
**Evidence class:** E1
**Evidence:** grep over `$GH/exa-py/exa_py` and `$GH/exa-js/src` (matches only `time.sleep(poll_interval…)` in the websets, imports, agent and agent-monitor clients); `$GH/exa-mcp-server/src/utils/errorHandler.ts` L21 (`TRANSIENT_STATUS_CODES = new Set([500, 502, 503, 504])`), L32–49, L84–107; `$GH/benchmarks/harness/searchers/exa.py` L18 (`_RETRYABLE_STATUS = frozenset({429, 500, 502, 503, 504})`), L143–164.
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:** Retry ownership is with the client, and Exa's own clients disagree about the policy. The clone's server contract must make every retry safe:
- reads are idempotent;
- 503 is unbilled (03_A3 F3);
- every job-creating POST takes an idempotency key (F15).

The clone's reference SDK should ship **one** documented policy: retry 429 honouring `Retry-After`, retry 503/504 with jittered backoff, never retry other 4xx (REQ-A8-01, REQ-A8-02).
**Outline delta:** EXTENDS INV-2 (idempotent effects at the API edge) and 03_A3 F34.

### F3 — Timeouts and polling defaults differ between SDKs, and timeouts never bound an open stream

**Claim:**
- **Python:** the default per-request timeout is **600 s** (`DEFAULT_REQUEST_TIMEOUT = 600.0`). It bounds the connect and each wait for data. Once a successful stream has started, the stream is read **with no timeout**. Transport timeouts are re-typed as `ExaTimeoutError`, which is also an instance of the underlying `requests`/`httpx` class. A connect timeout hidden by urllib3's multi-address failover is detected from the elapsed time and re-raised as a timeout.
- **JS:** there is **no default timeout** ("Unset by default, in which case the SDK imposes no timeout of its own"). `ExaTimeoutError` has `statusCode` 408, and an `AbortSignal` cancellation raises `ExaAbortError`.
- **Polling helpers** raise the builtin `TimeoutError`, which is distinct from `ExaTimeoutError`:
  - Agent `poll_until_finished`: 1,000 ms interval, 3,600,000 ms (1 h) timeout; `create_and_wait` defaults to 120,000 ms.
  - Websets `wait_until_idle`: 5 s interval, 3,600 s timeout.
  - Terminal Agent statuses: `{completed, failed, cancelled}`. `create_and_wait` raises `AgentRunFailedError`/`AgentRunCancelledError`.

**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** `$GH/exa-py/exa_py/api.py` L82, L94–109, L2406–2470; `exa_py/errors.py` L27–51, L148–193; `exa_py/agent/client.py` L45–48, L411–451, L58–63; `exa_py/websets/client.py` L190–220; `$GH/exa-js/src/index.ts` L270–274, L1538; `exa-js/src/errors.ts` (`ExaAbortError`, `ExaTimeoutError`).
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:** Long-running work is client-polled with coarse intervals (1–5 s). A deep-search or synthesis stream has no client-side idle bound. The server must therefore enforce its own stream idle and keep-alive timeouts, and must not depend on the client to close (REQ-A8-03). Polling GETs are free of QPS (03_A3 F4), which is consistent with 1 s polling.
**Outline delta:** EXTENDS HD-7 (client polling cadence is a capacity input for the job-status read path).

### F4 — Two error envelopes exist; the Python SDK surfaces neither as a typed error

**Claim:** The JS SDK's `exaErrorFromResponse` parses three shapes:
- **structured:** `{error: {type, code, message, detail}, requestId}` (e.g. type `NOT_FOUND`/`INVALID_REQUEST`/`CONFLICT`, code `MONITOR_NOT_FOUND`);
- **legacy:** `{error: "...", message?, requestId?, tag?}` (e.g. tag `INVALID_REQUEST_BODY`);
- **non-JSON:** gateway HTML or text, which yields the status plus a 500-character snippet.

These become an `ExaError {statusCode, timestamp, path, type, code, detail, requestId, tag}`.

The Python SDK raises `ValueError(f"Request failed with status code {status}: {body}")` for every HTTP status ≥ 400, on the sync, async and streaming paths alike. It has no status, tag or request-id fields.

Agent run errors carry `AgentError {type, code, message, path, keyword, expected, actual}`. These are JSON-Schema-validation details. Exa's skill quotes the Agent API's strict-schema 400 as `{"error": {"type": "INVALID_REQUEST", ..., "detail": "[{\"code\": \"unrecognized_keys\", \"keys\": [\"count\"], ...}]"}}` (F22).
**Status:** VERIFIED (code). Which endpoints emit which envelope is PARTIALLY VERIFIED: the JS docstring and the skill attribute the structured envelope to monitors and Agent. Not probed (no key grant).
**Evidence class:** E1, E2 (the SDK encodes the public error contract)
**Evidence:** `$GH/exa-js/src/errors.ts` L1–100 (`ExaErrorEnvelope`, `ExaError`); `exa-js/src/error-response.ts` L85–176; `$GH/exa-py/exa_py/api.py` L1808, L1902, L2439, L2464, L2799; `exa_py/agent/types.py` L114–125; `$GH/agent-skills/skills/build-with-exa/references/migrate-websets-to-agent.md` ("The Strict-Schema Warning").
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:**
- The clone has **one** error envelope on every surface: `{requestId, error: {type, code, message, detail}, tag}`. The tag set and the code set are both open.
- The legacy string form can be emitted alongside for compatibility.
- Unknown request fields: Search/Contents stay *lenient*, returning an `IGNORED_FIELD` warning (03_A3 F7). Job-creating endpoints stay *strict*, returning a 400 that names the keys. That matches Exa, and the asymmetry must be stated explicitly (REQ-A8-04).

**Outline delta:** CORRECTS 03_A3 F3 (one envelope → two); EXTENDS the contracts register.

### F5 — Client-side content defaults differ from the wire default and from each other

**Claim:**
- **Both SDKs:** when `search()`, `get_contents()` or `find_similar()` is called with no `text`/`summary`/`extras`/`highlights`/`contents`, the SDK adds `contents.text = {maxCharacters: 10,000}` (`DEFAULT_MAX_CHARACTERS = 10_000`). `contents=False` suppresses this.
- **MCP server:** `web_search_exa` sends `contents.highlights: true` (or `{dynamic: true}`) and **no** text. `web_fetch_exa` sends `text.maxCharacters` 3,000 by default.
- **Vercel AI SDK tool:** defaults to text with 1,000 characters plus `livecrawl: "fallback"` (a deprecated field).
- **Wire:** INFERRED from the SDK code: a bare request returns no contents, which is why the clients add text (03_A3 F11).

**Status:** VERIFIED. This **refines** 03_A3 F11 ("JS SDK defaults to `text: true`"): both SDKs now default to `text.maxCharacters` 10,000.
**Evidence class:** E1
**Evidence:** `$GH/exa-py/exa_py/api.py` L79, L2946–2956 (search), L3076 (stream_search), L3345–3351 (get_contents), L3454 (find_similar); `$GH/exa-js/src/index.ts` L50, L414, L1515; `$GH/exa-mcp-server/src/tools/webSearch.ts` (`contents: { highlights: … }`), `src/tools/webFetch.ts`, `src/tools/config.ts` (`DEFAULT_MAX_CHARACTERS: 3000`); `$GH/ai-sdk/src/index.ts` L86–110 (`ai-sdk@a7c4761f`).
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:**
- The *effective* default workload is "search + up to 10 k characters of text per result" for SDK users, and "search + highlights" for MCP and agent users.
- B2's capacity model must weight content hydration accordingly, rather than taking the bare wire default as representative.
- The clone spec states its wire default and its SDK default separately (REQ-A8-05).
- Latency comparisons made through an SDK (F19) include hydration.

**Outline delta:** EXTENDS §3.5 (workload mix) and HD-5 (the hydrate node is on the default path for most traffic).

### F6 — SDK enums and limits drift from the OpenAPI contract

**Claim:** The SDKs disagree with `exa-spec.json` (fetched 2026-11-29T20:33:53Z) in several places. See the contract-diff table below for the full list. The material drifts are:
- Search `type`: Python adds `neural`; JS adds `keyword`, `neural` and `hybrid`.
- Answer `model`: the SDKs type `exa | exa-pro`, while the spec enum is `exa | exa-pro | exa-research | exa-fast`.
- `additionalQueries`: the SDK comments say "max 5", while the spec says 1–10.
- `includeText`: the SDK comment says "One string, up to 5 words", while the spec allows ≤ 50 strings of ≤ 4,096 chars, deprecated and word-level approximate.
- `livecrawl`: the SDK enum includes `auto`.
- `flags`: an experimental array, absent from the spec, that is passed through.
- MCP advanced `category`: includes the deprecated `pdf` and `github`.

Both SDKs keep unknown server enum values as strings (`Known… | str`, e.g. `AgentRunStatus`, `AgentStopReason`), and Pydantic models use `extra: "allow"`.
**Status:** VERIFIED (each value read at the pinned SHA and in the spec)
**Evidence class:** E1 (SDK) vs E2 (spec)
**Evidence:** `$GH/exa-py/exa_py/api.py` L506–515 (`SearchType`), L645–690 (`SEARCH_OPTIONS_TYPES` comments), L713–725 (`LIVECRAWL_OPTIONS`, contents options), L3873 (`model: Literal["exa", "exa-pro"]`); `$GH/exa-js/src/index.ts` L560–600, L654–663, L2379; `exa_py/agent/types.py` L13–35; `$GH/exa-mcp-server/src/tools/webSearchAdvanced.ts` L165–176; `exa-spec.json` (`SearchRequest.additionalQueries` maxItems 10, `includeText` maxItems 50, `AnswerRequest.model` enum).
**Retrieved:** 2026-11-29T20:32:33Z (code); 2026-11-29T20:33:53Z (spec)
**Implication for the spec:**
- B1 takes the **OpenAPI** as the contract source (03_A3 F1), not the SDKs.
- The clone accepts legacy type names (`neural`, `keyword`, `hybrid`, `fast`, `instant`, `deep-reasoning`) as aliases, with an `IGNORED_FIELD`-style or alias warning.
- Every enum on the wire is open on the client side (REQ-A8-06).
- An experimental `flags` channel is a useful pattern for the clone: a server-side feature-flag passthrough that is never part of the stable contract.

**Outline delta:** EXTENDS 03_A3 F7/F9/F23 (alias set; open enums).

### F7 — The Python SDK validates a closed option allow-list client-side, with escape hatches and warning plumbing

**Claim:** `validate_search_options` raises `ValueError("Invalid option: '<key>'")` for any keyword argument not in the per-endpoint type table. Every method also accepts `extra_body`, `extra_query` and `extra_headers` for fields the SDK does not yet type:
- `stream` is never taken from the extras;
- header merging is case-insensitive;
- an extra `Accept` cannot switch a call to streaming.

API `warnings` (`{code, path (JSON Pointer), message}`) are re-issued as Python `ExaWarning`s, attributed to the caller's line. Deprecated request fields (`startCrawlDate`, `endCrawlDate`, `numSentences`, `highlightsPerUrl`, `livecrawl`) trigger a `DeprecationWarning` before the request is sent. Search `notices` are model-facing. The SDK tool helpers put one `Note: <message>` line per notice ahead of the results, "the format agent evals measured".
**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** `$GH/exa-py/exa_py/api.py` L758–791; `exa_py/request_options.py` (whole file); `exa_py/api_warnings.py` L1–80; `exa_py/tools.py` L11–36; `exa-spec.json` `SearchWarningOutput`, `SearchNoticeOutput`.
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:** The warning and notice split is a deliberate two-audience contract:
- `warnings` go to the developer and are never shown to the model;
- `notices` go to the model and are always shown.

The clone emits both, with JSON-Pointer paths and open code sets (REQ-A8-08). Tool-output formatting is an evaluated artifact (K1), not cosmetics.
**Outline delta:** EXTENDS 03_A3 F6.

### F8 — Pagination is a cursor envelope; the SDK does not reconnect SSE streams

**Claim:**
- **List envelope:** every list is `{object?, data[], hasMore, nextCursor}`, with `cursor` and `limit` query parameters. The `paginate` helper drops a caller-supplied `cursor` after the first page, so it cannot loop forever.
- **Agent events:** the SDK exposes them as a cursor-paged list (`GET /agent/runs/{id}/events`).
- **Agent streams:** the stream is plain SSE (`Accept: text/event-stream`). The parser reads the `id`, `event` and `data` fields. It does **not** send `Last-Event-ID` or reconnect. A dropped stream is recovered by `get`/poll, or by listing events.
- **Agent Monitors:** the list responses add a `version` integer, documented as "Latest change version of the monitor … Not a cursor".

**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** `$GH/exa-py/exa_py/request_options.py` (`options_for_next_page`, `paginate`); `exa_py/agent/types.py` (`ListAgentRunsResponse`, `ListAgentRunEventsResponse`); `exa_py/agent/utils.py` L15–96; `exa_py/agent/client.py` L106–137; `exa_py/agent/monitors/types.py` (`ListAgentMonitorEntitiesResponse.version`); grep for `last-event-id|lastEventId|reconnect` over both SDKs (no matches).
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:**
- Replay with `Last-Event-ID` (03_A3 F24) is a server feature that Exa's own clients do not use. The clone must still support it, because the MCP adapter pattern needs it (F15).
- The durable event log must be readable both as a list (cursor) and as a stream (event id).
- These are two views of one monotonic sequence (REQ-A8-09).

**Outline delta:** CONFIRMS HD-7 (event-sourced run state).

### F9 — Undocumented beta surfaces exist only in the SDKs: Agent Monitors and `max` effort

**Claim:** Both SDKs define three beta identifiers, sent as `Exa-Beta: <comma-separated list>`:
- `AGENT_BETA_HEADER = "agent-2026-05-07"`;
- `AGENT_MAX_EFFORT_BETA = "agent-max-effort-2026-07-27"`. The effort literal adds **`max`** after `ultra`, and the beta runs client's `stop` defaults to this header;
- `AGENT_MONITORS_BETA_HEADER = "agent-monitors-2026-08-04"`. The client refuses any Agent Monitors call whose `betas` lacks it.

None of these appears in the public contract:
- `exa-spec.json` has 42 paths and 64 operations, has no `/agent/monitors` path, and its `AgentEffort` enum stops at `ultra`. Its only `x-exa-beta-flag` values are `batches-2026-06-06` and `dynamic-highlights-2026-08-28`.
- The `openapi-spec` repo (`ebdf275f`) has no `agent/monitors` path.
- `llms.txt` and `agent/quickstart.md` do not mention monitors-for-agents, `max` or these headers.

**Status:** VERIFIED (presence in code; absence from the published spec, the spec repo and the two docs pages read). Whether the server serves these surfaces is UNVERIFIED (not probed; no key grant).
**Evidence class:** E1 (code). The absence is checked against E2.
**Evidence:** `$GH/exa-py/exa_py/agent/types.py` L10–35; `exa_py/agent/betas.py`; `exa_py/agent/client.py` L686–692; `exa_py/agent/monitors/types.py` L14; `exa_py/agent/monitors/base.py` L21–41; `$GH/exa-js/src/agent/types.ts` L10–12, L66; `exa-js/src/agent/monitors/types.ts` L9; `exa-js/src/agent/monitors/base.ts` L33–47; `exa-spec.json` (path list and `AgentEffort`, parsed with `python3 -I`); `$GH/openapi-spec/exa-openapi-spec.yaml` (path list); `https://exa.ai/docs/llms.txt`; `https://exa.ai/docs/agent/quickstart.md` (HTTP 200).
**Retrieved:** 2026-11-29T20:32:33Z (code); 2026-11-29T20:33:53Z (spec, llms.txt); 2026-11-29T20:39:57Z (quickstart)
**Implication for the spec:**
- Exa runs a **dated beta-header protocol**: a feature is gated by a date-stamped token, and several tokens can be combined.
- SDKs ship betas ahead of the docs. The clone adopts the same lifecycle mechanism: dated beta tokens in a header, plus an OpenAPI lifecycle annotation (03_A3 F1) (REQ-A8-10). *(Editor's note: the clone emits brand-neutral names, `<P>-Beta` and its own extension prefix; `Exa-Beta` is accepted only as an input alias, REQ-B1-02.)*
- Agent Monitors is a candidate surface (F10, q-candidate).

**Outline delta:** EXTENDS §3.1 (a new, unpublished surface) and 03_A3 F1 (lifecycle vocabulary includes header-gated betas).

### F10 — Agent Monitors: an entity × field table with cited cells, a versioned change feed and backtests

**Claim:** The SDK types define the following contract (beta, undocumented). In outline, paraphrased from the MIT-licensed SDK source:
- **Create:** `POST /agent/monitors {cadence, entities[], fields[]}`, with an optional `Idempotency-Key` header that makes a retried create return the first attempt's monitor.
  - `cadence` is a duration such as `"12h"` or `"7d"` (minimum 6 h), which also sets each refresh's news lookback window.
  - An entity is `{name, domain, description?}`; each name and domain pair is unique, and `description` disambiguates ambiguous names for entity resolution.
  - A field is `{name, description, type}` with seven value types (string, number, boolean, date, url, email, phone); values are converted where possible. The deprecated `mode` is rejected.
- **Monitor object:** an id, a status (`creating`, `pending_first_refresh`, `active`), the cadence and fields, an entity count, a `version`, timestamps, the current refresh's progress, ACU usage and an optional `sourceRunId`. Creation is asynchronous: the monitor turns `active` after its first refresh.
- **Entities view:** each entity carries a `canonicalEntityId`, and each field cell carries a value, citations and `updatedAt`.
- **Change feed:** a cursor-paged list of `content.upserted` items (an open type set), each with a `version` and the change's commit time; a cursor resumes the feed.
- **Backtests:** a job that evaluates the same fields over a past time window, returning per-entity values, failed entities and caveats, and expiring afterwards. Fields answered from news use "only news published between `start_time` and `end_time`", and no monitor is created.

**Status:** VERIFIED (as SDK contract); served behaviour UNVERIFIED.
**Evidence class:** E1 (code defining an unpublished contract)
**Evidence:** `$GH/exa-py/exa_py/agent/monitors/types.py` L1–330; `exa_py/agent/monitors/client.py` L56–138 (entities), L225–270 (changes), L360–442 (backtests), L560–656 (create/get), L775 (delete); `$GH/exa-js/src/agent/monitors/types.ts` L9, L192–197; `exa-js/src/agent/monitors/client.ts` L62–378.
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:** INFERRED (E5): this is the clearest public view of what a Knowledge-Engine-backed product may look like. It also maps one to one onto our design:
- **Entity identity:** entities are resolved from `(name, domain, description)` to a `canonicalEntityId` (HD-6 entity resolution with a disambiguation hint).
- **Cell state:** each cell is a typed claim with citations and `updatedAt` (HD-6 claim → entity revision; INV-5).
- **Change log:** the change feed is a per-monitor monotonic `version` with commit time (INV-7: commit clock ≠ observation clock), which makes it an ordered log consumers can resume (01_A7's KE consistency contract: ordered live updates, stable pagination).
- **Time-bounded evidence:** backtest is "evaluate the same fields with evidence restricted to a publication-time window", i.e. bitemporal querying over news (HD-6 bitemporality; Q-32 Snapshot reuse).
- **Billing:** usage is in ACUs, the same unit as Agent runs, which suggests (INFERRED) that the Agent runtime executes the refresh (HD-7). `sourceRunId` says a monitor can be spawned from an Agent run.

Whether the clone builds this is a q-candidate. Either way, F-stream and the KE query-engine design should use this shape as the external read contract for entity facts (REQ-A8-11).
**Outline delta:** EXTENDS HD-6 and HD-7, and §3.3's entity path (an externally visible entity × attribute product with a change feed). EXTENDS 01_A7 F1–F5 (first code-level evidence of a KE-shaped product).

### F11 — The Websets client sends an undocumented priority header and accepts `externalId` as an id

**Claim:** The Python Websets core client maps `options.priority ∈ {low, medium, high}` to the header `x-exa-websets-priority`. That header string does not occur anywhere in `exa-spec.json` or either spec file in `openapi-spec`. `wait_until_idle(id)` accepts "The id or externalId of the Webset".
**Status:** VERIFIED (code). Server semantics UNVERIFIED.
**Evidence class:** E1
**Evidence:** `$GH/exa-py/exa_py/websets/core/base.py` L95–133; `exa_py/websets/types.py` L25; `exa_py/websets/client.py` L190–220; grep `websets-priority` over `exa-spec.json` and `$GH/openapi-spec/*.yaml` (0 matches).
**Retrieved:** 2026-11-29T20:32:33Z; 2026-11-29T20:33:53Z
**Implication for the spec:** INFERRED (E5): the Websets job scheduler has (or had) a per-request priority class. That supports HD-7's need for priority-aware admission across durable jobs. The clone's job API should accept a priority hint bounded by tenant policy (REQ-A8-12). A client-chosen `externalId` that is accepted wherever an id is accepted is a clean idempotency and lookup pattern to reuse for Agent runs.
**Outline delta:** EXTENDS HD-7 (priority classes).

### F12 — The Agent run types add fields beyond the published schema

**Claim:**
- `AgentGroundingEntry` carries an optional `score: float` alongside `confidence`. The SDK's `AgentBudget` describes `maxDurationSeconds` as a "**Soft** wall-clock ceiling".
- `AgentUsage` documents the over-budget scaling: "each quantity except `data_sources` is scaled down in proportion, so quantities can be fractional".
- `AgentCostDollars` breaks cost into `{total, agentCompute, search, emails, phoneNumbers, dataSources{provider: $}}`.
- A follow-up run (`previousRunId`) that omits `userIdentifier` "inherits the identifier of the run it continues".

**Status:** VERIFIED (code). Whether `score` is emitted is UNVERIFIED.
**Evidence class:** E1
**Evidence:** `$GH/exa-py/exa_py/agent/types.py` L59–140; `exa_py/agent/client.py` L186–256 (docstring).
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:** The clone's run object should carry:
- a per-component cost breakdown (INV-6);
- a soft deadline, as distinct from the hard budget;
- inheritance rules for continued runs: attribution identifiers carry forward.

The clone exposes grounding confidence as an enum. A numeric score stays internal unless calibrated (K1).
**Outline delta:** EXTENDS 03_A3 F24.

### Cluster 2: MCP servers (`exa-mcp-server@81d687e7`, v3.5.1; `websets-mcp-server@14b7478a`)

### F13 — The MCP tool catalogue: 3 default tools, 1 opt-in, 9 deprecated (see the catalogue table)

**Claim:** `TOOL_REGISTRY` defines 13 tool ids in two groups (`search`, `agent`).
- **Enabled by default:** `web_search_exa`, `web_fetch_exa` and `agent_run`. `agent_run` requires a user-provided API key or OAuth token.
- **Opt-in:** `web_search_advanced_exa`.
- **Deprecated and disabled:** `get_code_context_exa`, `company_research_exa`, `deep_researcher_start`, `deep_researcher_check`, `people_search_exa`, `linkedin_search_exa`, `deep_search_exa` and `crawling_exa`.
- **Selection:** `?tools=` selects tools. `agent_tools` is an alias. The legacy agent tool names (`agent_create_run`, `agent_run_stream`, `agent_wait_for_run`, `agent_get_run_output`, `agent_cancel_run`) are forwarded to `agent_run`.
- **Prompts and resources:** the server also registers two prompts (`web_search_help`, and `agent_research_help` when agent tools are enabled) and three resources: `exa://tools/list`, `exa://agent/skill` (markdown) and `exa://agent/schema-templates` (JSON).
- **Websets server:** `websets-mcp-server` (v1.0.1, last push 2026-09-21) exposes 23 Websets CRUD tools and no monitor tools.

**Status:** VERIFIED
**Evidence class:** E2 (the MCP server is a published product surface; 03_A3 F33), E1 (code)
**Evidence:** `$GH/exa-mcp-server/src/toolRegistry.ts` L1–167; `src/tools/*.ts`; `src/mcp-handler.ts` L150–262; `package.json` (`"version": "3.5.1"`); `$GH/websets-mcp-server/src/tools/` (25 files, 23 registered tool names).
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:** J2's MCP contract is the catalogue table below. The deprecation pattern shows Exa collapsing vertical-specific tools (people, company, code, deep, research) into one advanced search plus one agent tool. That mirrors the API's move from endpoints to query classes (03_A3 F29). The clone's MCP surface ships the three default tools and the advanced tool (REQ-A8-13).
**Outline delta:** CONFIRMS 03_A3 F33 (four tools); EXTENDS it (full schemas, deprecated aliases, prompts and resources).

### F14 — MCP adapter mechanics: integration attribution headers, a free tier per IP, sensitive-field stripping and a model-facing format

**Claim:**
- **Attribution headers:** each tool call sends `x-exa-integration: <tool>[:<source>]`, plus `x-exa-mcp-session-id` and `x-exa-mcp-client` (serialised client metadata) when known. OAuth calls send `Authorization: Bearer` and remove `x-api-key`.
- **Free tier:** a keyless call is rate-limited per client IP (`x-vercel-forwarded-for`) by two Upstash limiters, applied only to `tools/call`: a sliding window of `RATE_LIMIT_QPS` (default **2**) per second and a fixed window of `RATE_LIMIT_DAILY` (default **50**) per day.
- **Timeouts:** 60 s for search, 60 s for fetch and 300 s for advanced search, implemented as `Promise.race`.
- **Response handling:**
  - responses are sanitised, and `requestTags` is stripped as a "sensitive" key. That field appears nowhere in `exa-spec.json`;
  - `warnings` are logged and never shown to the model;
  - `notices` are shown as `Note:` lines.
- **Query parsing:** `web_search_exa` parses `category:(company|publication|news|personal site|people)` out of the query string.
- **Dynamic highlights:** `?dynamicHighlights=true` on the server URL turns on dynamic highlights with `Exa-Beta: dynamic-highlights-2026-08-28`. That makes it a connector-owner setting, not a tool parameter.
- **Default search type:** `?defaultSearchType=` accepts only `auto|lite|fast|instant`.

**Status:** VERIFIED (code). The 2/50 values are **code defaults**: the deployed values are environment-configured, and the changelog cited by 03_A3 F33 says "3 QPS and 150 calls/day". So the two are CONFLICTING-OR-OVERRIDDEN. Treat production as unknown.
**Evidence class:** E1
**Evidence:** `$GH/exa-mcp-server/src/tools/config.ts` L1–98; `api/mcp.ts` L49–60, L130–200, L373–520; `src/utils/errorHandler.ts` L14–30; `src/utils/exaResponseSanitizer.ts` L9, L214; `src/tools/searchNotes.ts` L1–40; `src/tools/highlights.ts`; `src/tools/searchType.ts`; `src/tools/webSearch.ts`.
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:**
- INFERRED (E5): integration attribution is a first-class request dimension (`integration`, `session`, `client`) that feeds metering and demand analytics. In the clone it must stay ZDR-safe and aggregate-only (§3.2.1 demand plane).
- A keyless tier needs per-IP sliding-plus-daily limits at the adapter, not at the core API.
- The MCP sanitizer strips a `requestTags` key that it treats as sensitive. Whether the core API returns that key is UNVERIFIED: this is an inference from the sanitizer's code, not an observation. Either way, the clone never emits internal tags on the public wire (REQ-A8-14).

**Outline delta:** EXTENDS 03_A3 F2/F33; conflict on free-tier numbers recorded (CF candidate).

### F15 — `agent_run` defines a resumable long-running tool protocol on top of SSE and polling

**Claim:**
- **Input schema:** `{query | runId (exactly one), systemPrompt, outputSchema, input{data[], exclusion[]}, dataSources[≤ 5]{provider}, previousRunId (/^agent_run_/), effort (minimal|low|medium|high|xhigh|ultra|auto; **MCP default `low`**), budget{maxCostDollars, maxDurationSeconds}}`. A `runId` resume call "accepts only runId".
- **Execution:**
  1. A new run is created with `stream: true` (SSE).
  2. The tool holds the call for a **call window** of `min(45 s, 800 s platform max − 50 s headroom)`.
  3. It sends MCP `notifications/progress` heartbeats every 15 s.
  4. When the window ends, it returns `status: "running"` with the id.
  5. A resume polls `GET /agent/runs/{id}` every 4 s within a new window.
- **Output:** a flat object `{success, id, status: completed|running|failed|cancelled, outputReady, stopReason, …}`.
- **Semantics in the description:** "An interrupted tool call is not an explicit cancellation request", and "do not create a replacement run or cancel it unless the user explicitly requests cancellation".
- **Failure mode named in code:** `unrecoverable_stream`: "the live stream ended before a run ID or terminal result was received. Upstream state is unknown, so retrying may start a duplicate run."

**Status:** VERIFIED
**Evidence class:** E1, E2
**Evidence:** `$GH/exa-mcp-server/src/tools/agentRun.ts` L20–167, L196–218, L331–510, L545–640, L690–780; `src/tools/agentProgress.ts`.
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:**
- The clone's Agent API must return the run id **before** any long-running work begins. The SSE `agent_run.created` event must be the first event, carrying the id.
- `POST /agent/runs` must accept an `Idempotency-Key`, which Exa's Agent Monitors create already does (F10). That closes the duplicate-run hazard Exa's own adapter documents. It turns 03_A3 REQ-A3-12 into an evidenced requirement (REQ-A8-15).
- The MCP default effort (`low`) differs from the API default (`auto`). The clone documents adapter defaults as product policy, separate from API defaults.

**Outline delta:** EXTENDS HD-7 (run-id-first, idempotent creation, heartbeat-and-resume) and 03_A3 F33.

### Cluster 3: The spec repo, and the benchmark and latency harnesses (`openapi-spec@ebdf275f`, `benchmarks@a6a9590b`, `search-latency-bench@54c8dfd0`)

### F16 — The `openapi-spec` repo lags the docs-hosted spec

**Claim:** `openapi-spec@ebdf275f` (2026-11-02) contains `exa-openapi-spec.yaml` (11,469 lines, version 2.0.0) and `exa-websets-spec.yaml` (5,534 lines, version "0"), plus a validator script. Neither contains `/agent/monitors`. The docs-hosted `exa-spec.json` (552,612 bytes) is the larger, current artifact. 03_A3 F1 recorded 62 operations; the fetch in this row counts 64 operations in 42 paths.
**Status:** VERIFIED (the counts are mechanical). The cause of 62 vs 64 is UNVERIFIED: either the spec changed or the counting method differed.
**Evidence class:** E2
**Evidence:** `$GH/openapi-spec/` (tree; `grep '^  /'`); `exa-spec.json` (parsed: 42 paths, 64 get/post/put/patch/delete operations).
**Retrieved:** 2026-11-29T20:32:33Z; 2026-11-29T20:33:53Z
**Implication for the spec:** B1 pins the docs-hosted JSON by sha256 at a date, not the GitHub repo (REQ-A8-16).
**Outline delta:** EXTENDS 03_A3 F1.

### F17 — The Scout harness holds the agent fixed and swaps the search API; budgets force a degraded synthesis

**Claim:** Scout (`harness/scout.py`) gives one model a search tool and a terminal `submit_final_result` tool.
- **Turn rules:** sibling tool calls in a turn run concurrently. A turn with no tool call gets a nudge.
- **Budgets:** `max_rounds` 25, `timeout_s` 3,600, `max_no_tool_nudges` 3, `max_output_tokens` 32,000 per call, `reasoning_effort` medium and 10 results per search. `max_searches` and `max_cost_usd` are optional.
- **Budget exhaustion:** a warning at 75% of any budget. Exhausting a budget forces one tools-disabled synthesis turn, and the result is marked **degraded** with a stop reason (`submitted | max_rounds | timeout | max_no_tool_nudges | max_searches | max_cost`).
- **Context overflow:** the oldest completed exchange is dropped and the turn is retried.
- **Search tool:** every provider gets the same `search({query})` schema, except Parallel (objective plus three queries). The tool returns a numbered plain-text list of title, URL and evidence, highlights first.
- **Modes:** RAG (one search, then answer), Search (grade the ranked list) and Extract+RAG (answer from a supplied URL).
- **Exa presets:** `exa-instant-highlights`, `exa-fast-highlights` and `exa-auto-highlights`. These use the **legacy** types `instant` and `fast`, not `lite`/`deep` (03_A3 F9).
- **Cost:** taken from `costDollars.total`, falling back to list prices ($0.007 per request plus $0.001 per extra result).
- **Default models:** the judge and Scout models are configured in `harness/llm/__init__.py`.
- **Out of scope:** "End-to-end agentic search products like Exa Agent are out of scope".

**Status:** VERIFIED. This extends 04_A4 rows 56–57 with the loop and budget detail.
**Evidence class:** E1
**Evidence:** `$GH/benchmarks/README.md`; `systems.toml` (`[defaults.scout]`, the searcher presets); `harness/scout.py` L1–20, L60–135; `harness/tools.py` L1–60; `harness/searchers/exa.py` L1–80, L143–164.
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:** K1's evaluation design adopts this structure:
1. a fixed reference agent loop, versioned;
2. a swappable retrieval adapter (our tiers as presets);
3. explicit budgets with degraded-result marking;
4. per-task cost capture.

The clone's eval harness must be able to run **Exa as a comparison adapter** on the same suites (REQ-A8-17), only with the reference provider's written permission (ADR-062, ADR-081). Under the HD-9 risk (Q-31), measuring our gap to Exa is a tracked metric.
**Outline delta:** EXTENDS §3.2.1 (evaluation plane) and K1 inputs.

### F18 — Grading: deterministic where possible, two-axis LLM judging, three-level table F1 and task-level bootstrap CIs

**Claim:**
- **Retrieval metrics (per query):** R@1, R@5, R@10, MRR and precision (= matches / returned). An **empty result set scores 0**, "so providers cannot improve recall by returning nothing".
- **People and company judges:** binary LLM judges with explicit rubrics.
  - People rubric: role-equivalence rules ("Head of X" ≈ "Director of X"), auto-0 for job listings and company pages, and "lean toward 1" when uncertain.
  - Company rubric: all constraints must hold, employee count within ±20%, and a deterministic homepage URL match when a gold homepage exists.
- **Publication grader:** **deterministic**. A DOI match (explicit field, URL or text) is tried first, then normalised-title word-Jaccard ≥ 0.70.
- **Grounded RAG:** two axes:
  - correctness ∈ {CORRECT, INCORRECT, NOT_ATTEMPTED};
  - groundedness ∈ {GROUNDED, PARTIAL, UNGROUNDED}, where "if even ONE specific fact … from the gold target is absent from the sources" the verdict is UNGROUNDED, and a non-UNGROUNDED verdict with no cited source indices is forced to UNGROUNDED;
  - plus citation precision = matching cited URLs / cited URLs.
- **Company-fact RAG:** static facts by exact match, dynamic facts within ±20%.
- **ATLAS:** row-, item- and discovery-level P/R/F1, with row F1 primary and `complete_pass`.
  - Optional gold rows are ignored in both directions, and ungraded cells are excluded.
  - Each side keeps one row per entity.
  - An ambiguous alias stays unmatched rather than being guessed. An LLM maps columns only when names differ.
- **CIs:** task-level percentile bootstrap: 10,000 resamples, seed 0, 95%. "Resample whole tasks, never individual retrieved documents or judge calls … not variation across repeated model executions."
- **Runs:** resumable (a task with a `grade.json` is skipped).
- **Datasets:**
  - WebCode: 840 queries, of which 557 runnable QA; the 250 Contents records lack licensed golden markdown and the 33 E2E tasks lack an executor.
  - People 1,400; Company 839; Publication 1,866; ATLAS 547 (gated on Hugging Face).
  - Public suites at pinned revisions: BrowseComp 1,266, FRAMES 824, DeepSearchQA 900, WideSearch 200.
- **Historical tables:** the README tables are "historical measurements with earlier adapters … no CIs".

**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** `$GH/benchmarks/benchmarks/exa.py` L1–36; `benchmarks/graders/retrieval.py`; `graders/people.py`; `graders/paper.py` L1–96; `graders/rag.py` L11–287; `graders/atlas/README.md`; `harness/statistics.py`; `harness/runner.py` L14, L169–206; `data/*.jsonl` (first records); `README.md`.
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:** K1 adopts:
- deterministic identity graders for entity verticals (DOI/URL/canonical id) before any LLM judge;
- the correctness × groundedness split, which maps to thesis consequence 1 ("precision and evidence") and to INV-5;
- empty-result = 0;
- task-level bootstrap CIs on every reported metric.

Websets and Agent-list evaluation uses ATLAS-style row/item/discovery F1 with optional and ungraded gold. That is the natural metric for HD-7 list-building jobs and for Agent Monitors cells (REQ-A8-18).
**Outline delta:** EXTENDS K1 inputs; CONFIRMS 04_A4 (Q58–Q60).

### F19 — The latency bench measures wall time and server `searchTime` percentiles, with an unpinned SDK

**Claim:** `search-latency-bench` measures each query with `time.time()` around the call, and records the server latency from the response's `searchTime`.
- **Summary statistics:** min, p50, p90, p95, p99, max and mean, using `statistics.quantiles(n=100, method="inclusive")`.
- **Exa engine:** uses `AsyncExa.search(query, num_results, type)`, with type `fast` by default (`auto`, `fast` and `instant` are available) and an optional `flags` list.
- **Query sources:** 250 MS MARCO sample queries, GPT-generated queries, Hugging Face datasets, and SealQA `seal_0` with dates and numbers randomised "to reduce cache hits".
- **Concurrency:** a `--parallel --max-workers` flag.
- **Not found:** grep found no warm-up phase and no region or host capture.
- **Unpinned SDK:** the dependency is `exa-py>=1.15.6` with no lockfile in the repo. With the current SDK, `search()` adds `contents.text.maxCharacters` 10,000 by default (F5). A fresh install therefore measures search **plus text hydration**, not bare search.

**Status:** VERIFIED (code). The hydration effect is our inference from F5 plus the unpinned dependency (E5).
**Evidence class:** E1, E5
**Evidence:** `$GH/search-latency-bench/README.md`; `search_latency_bench/engines/exa.py`; `search_latency_bench/benchmark.py` L4, L25–57, L140–193; `search_latency_bench/cli.py` L48–95, L315–357; `pyproject.toml` (dependencies).
**Retrieved:** 2026-11-29T20:32:33Z
**Implication for the spec:** The K1 latency methodology must:
- pin the client and the request body;
- report client and server latency separately;
- de-cache with query salting;
- record the region and host;
- include a warm-up phase;
- label results as "median/p99 of n requests from one host".

Exa's tier claims (03_A3 F9) cannot be reproduced from this tool without pinning the request body (REQ-A8-19).
**Outline delta:** EXTENDS K1; CONFIRMS 03_A3 F9's caveat (Exa's numbers are not p99s from a controlled harness).

### Cluster 4: Infrastructure signals and intended usage patterns

### F20 — No engine, crawler, index, data-platform or job-runtime source is public

**Claim:** Classifying all 51 original repos (inventory table) finds only clients, integrations, demos, evaluation harnesses, agent guidance, build tooling and one security artifact. `vdp-fingerprints` publishes a Merkle-root commitment (`fingerprint.json`, `prove.py`) so that vulnerability reporters can verify duplicate decisions. There is no source for exa-d, Skeleton, Canon, the vector DB, BM25, the Knowledge Engine or the Websets/Agent backends.
**Status:** VERIFIED (for public repos at retrieval time). Absence of public code is not absence of the system.
**Evidence class:** E1 (inventory)
**Evidence:** inventory (`gh api orgs/exa-labs/repos`); `$GH/vdp-fingerprints/README.md`; 04_A4 F21.
**Retrieved:** 2026-11-29T20:32:16Z
**Implication for the spec:** All component internals remain first-principles (Q-5/Q-21). The audit adds contract and evaluation evidence, not internals.
**Outline delta:** CONFIRMS 04_A4 F21.

### F21 — Fork commits suggest K8s on AWS across regions, Flyte-orchestrated batch work, burst GPUs and Neuron inference (weak signals)

**Claim:** The forks with Exa-side commits (inventory, forks table) point to five areas. A fork is not proof of production use.
1. **Flyte** workflow orchestration, with 2026 commits to `flyte`, `flytekit` (+142) and `flyteconsole` (+7): AWS STS auth, an ECR repository and Kubeflow-operator gang-wait fixes. This **corrects** 04_A4 F21, which listed `flyte` among forks with no Exa commits.
2. **Kubernetes across AWS regions:** `cloud-provider-aws` "multi-region: actively manage cross-region nodes".
3. **Burst GPU capacity** from a GPU cloud through a virtual kubelet (`k8s-runpod-kubelet`, +12).
4. **Inference on AWS Neuron** (`vllm-neuron` `release-0.5.0`; Neuron SDK forks without commits).
5. **A Nix-based build and deploy toolchain** (`nix2container` +22, `tilt` +25, `determinate` +6, the original `pnpm2nix`), plus a WASM build of fastText published as `@exa-labs/fasttext-wasm`.

`Megatron-DeepSpeed` carries 2021 commits adding a CC-News training script.
**Status:** VERIFIED (that the commits exist). Any production use is UNVERIFIED.
**Evidence class:** E6 (inference from forks)
**Evidence:** `GET repos/<upstream>/compare/<base>...exa-labs:<branch>` for 49 forks (48 in one batch plus `flyte`; results in the forks table; `nix-src` returned 404); commit lists for `flyte`, `flytekit`, `vllm-neuron`, `k8s-runpod-kubelet` and `Megatron-DeepSpeed`.
**Retrieved:** 2026-11-29T20:37:53Z–20:39:12Z
**Implication for the spec:**
- These are reference-product material only: "Exa's forks are consistent with Flyte-style orchestration for batch derivations and a multi-region Kubernetes footprint".
- They are consistent with §3.2.1 (a shared GPU model-serving plane, possibly heterogeneous accelerators) and HD-10 (multi-region).
- They do not justify choosing Flyte, Neuron or RunPod (Q-7). X3 may list them as compared options.

**Outline delta:** CORRECTS 04_A4 F21 (flyte); EXTENDS it (new forks).

### F22 — Exa's official agent skills define the intended usage pattern, and steer new list-building work from Websets to Agent

**Claim:** `agent-skills@53c2b039` (2026-11-23) prescribes the following.
- **Recommended search request:** "`query`, `type: "auto"`, plus `contents: {"highlights": true}` and nothing else", with `objective` on every search that is one step of a larger task, using a fixed verbatim tool-parameter description.
- **Anti-patterns:**
  - inferring `category` from task nouns;
  - converting source preferences into domain filters;
  - `summary` by default;
  - date filters for "recent";
  - `deep` just because a schema is present;
  - `category: people|company` for list-building, which should go to the Agent API.
- **Websets:** "Do not start new collection-building work on Websets; new work goes directly to `/agent`". The skill maps Websets concepts onto Agent runs:
  - `count` → `maxItems` in `outputSchema`;
  - criteria → constraints in `query`;
  - enrichments → schema fields, with contact fields as JSON Schema formats;
  - imports → `input.data`;
  - exclusions → `input.exclusion`;
  - webhooks → polling or SSE, because "the Agent API has no webhooks";
  - Websets monitors → `/monitors`.
- **Strict Agent schema:** `/agent/runs` "rejects ANY unrecognized field with HTTP 400".

Demo apps show two further patterns:
- **Claim verification:** extract claims → one search per claim with `livecrawl: 'always'` → an LLM verdict (`exa-hallucination-detector@2e526651`).
- **Site-scoped lexical fan-out:** many `type: "keyword"` searches with `includeDomains`/`includeText` per source (`company-researcher@8a59fbc1`).

**Status:** VERIFIED (text and code read). "Websets is legacy" is Exa's guidance to builders, not a deprecation flag in the OpenAPI (03_A3 F27 shows it as live).
**Evidence class:** E1 (Exa-authored guidance); E2-adjacent (the docs index links the skill as official)
**Evidence:** `$GH/agent-skills/README.md`; `skills/build-with-exa/references/migrate-websets-to-agent.md`; `references/common-mistakes.md` L1–60; `references/models-and-modes.md`; `references/prompting-and-patterns.md` L126–147; `$GH/exa-hallucination-detector/app/api/{extractclaims,exasearch,verifyclaims}`; `$GH/company-researcher/app/api/*/route.ts`; `$GH/websets-news-monitor/src/app/api/webhook/route.ts`; `https://exa.ai/docs/llms.txt` (L8 links the skill).
**Retrieved:** 2026-11-29T20:32:33Z; 2026-11-29T20:33:53Z
**Implication for the spec:**
- The dominant agent workload is highlights-first `auto` search with an `objective`. B2 should weight it accordingly, and H-stream ranking must consume `objective` (03_A3 F7).
- Verification loops drive live fetches (`maxAgeHours` 0 or low), which matters for E-stream fetch capacity.
- Exa is converging list-building onto the Agent runtime. The clone should implement Websets as a **compatibility façade over the Agent runtime** (one durable-job engine; HD-7), not as a second engine (q-candidate; REQ-A8-20).

**Outline delta:** EXTENDS HD-7 (one job engine behind Websets and Agent); CONFIRMS 03_A3 F7 (`objective`).

## SDK vs. docs contract-diff table

Baseline: `exa-spec.json` (docs-hosted, fetched 2026-11-29T20:33:53Z) and 03_A3. "SDK" means both SDKs unless one is named.

| # | Area | Docs / OpenAPI (03_A3) | SDK / MCP code (this row) | Kind | Spec action |
|---|---|---|---|---|---|
| D1 | Content default on `/search` | No contents unless requested (F11; INFERRED from the SDK code) | SDKs add `text.maxCharacters` 10,000; MCP highlights only; ai-sdk 1,000 + `livecrawl: fallback` | client default ≠ wire | State both (REQ-A8-05) |
| D2 | Content default on `/contents` | Options optional | SDKs add `text.maxCharacters` 10,000; MCP fetch 3,000 | client default | same |
| D3 | Error envelope | `{requestId, error, tag}` (F3) | + structured `{error{type, code, message, detail}, requestId}`; Python raises bare `ValueError` | undocumented shape | One envelope (REQ-A8-04) |
| D4 | Retries | "retry with backoff" on 503; honour `Retry-After` on 429 | SDKs: none. MCP: 5xx ×2 (1 s, 2 s), no 429. Bench: 429+5xx ×5, 2ⁿ s | policy gap | REQ-A8-01/02 |
| D5 | Default timeout | not specified | Python 600 s per request, streams untimed after start; JS none | client | Server-side stream bounds (REQ-A8-03) |
| D6 | Search `type` enum | `lite`, `auto`, `deep-lite`, `deep` + legacy `instant`, `fast`, `deep-reasoning` (open enum) | + `neural` (py, js), `keyword`, `hybrid` (js) | legacy aliases | Accept as aliases with warning |
| D7 | Answer `model` | `exa`, `exa-pro`, `exa-research`, `exa-fast` | SDKs type `exa`, `exa-pro` only | SDK lags | OpenAPI wins |
| D8 | `additionalQueries` | 1–10, deep types only | SDK comments "max 5"; MCP deep tool "Limited to 5" | SDK lags/older | OpenAPI wins |
| D9 | `includeText` | ≤ 50 strings × ≤ 4,096 chars, deprecated, word-level approximate | SDK comment "One string, up to 5 words" | the comment differs from the spec | OpenAPI wins |
| D10 | `livecrawl` enum | `always`/`never`/`fallback`/`preferred` (deprecated) | + `auto` | undocumented value | Alias → omit |
| D11 | `flags` | absent | `flags: string[]` "Experimental flags" on search, contents, findSimilar; used by latency bench | undocumented field | Pattern: feature-flag passthrough, non-contract |
| D12 | Agent `effort` | 7 levels to `ultra` | + `max` behind `Exa-Beta: agent-max-effort-2026-07-27` | undocumented beta | q-candidate |
| D13 | Agent beta header | none | `agent-2026-05-07` constant exported | undocumented beta | Lifecycle mechanism (REQ-A8-10) |
| D14 | Agent Monitors | absent from spec, spec repo, docs index | `/agent/monitors` (+ `/entities`, `/changes`, `/backtest`), beta `agent-monitors-2026-08-04` | undocumented surface | q-candidate; REQ-A8-11 |
| D15 | Idempotency | `externalId` on Websets only; none on Agent (03_A3 F34) | `Idempotency-Key` header on Agent Monitors create | undocumented header | Extend to all job creates (REQ-A8-15) |
| D16 | Websets priority | absent | `x-exa-websets-priority: low|medium|high` | undocumented header | REQ-A8-12 |
| D17 | Grounding entry | `{field, citations, confidence}` | + optional `score: float` | undocumented field | Internal unless calibrated |
| D18 | `maxDurationSeconds` | 300–10,800, ultra only | described as "Soft" ceiling; MCP "returns what it has found as it nears the limit" | semantics detail | Soft deadline ≠ budget |
| D19 | Search response | `warnings`, `notices` documented | MCP strips undocumented `requestTags` as sensitive | undocumented field (the adapter strips it; whether the API returns it is UNVERIFIED) | Never emit internal tags (REQ-A8-14) |
| D20 | SSE replay | `Last-Event-ID` replay (F24) | SDK parsers never send it; events listed by cursor | unused server feature | Keep both views (REQ-A8-09) |
| D21 | Lite allow-list | includes `metadata` (03_A3 F8) | `SearchRequest` in the spec has no `metadata` property | spec inconsistency | B1 resolves (open question) |
| D22 | MCP advanced `category` | deprecated `pdf`, `github` (04_A4 chronology #37) | MCP enum still lists `pdf`, `github` | adapter lags | Adapter follows API |
| D23 | MCP `agent_run` effort default | API default `auto` | MCP default `low` | adapter policy | Document adapter defaults |
| D24 | Free MCP tier | changelog: 3 QPS, 150/day (03_A3 F33) | code defaults 2 QPS sliding, 50/day fixed per IP (env-overridable) | conflict or override | CF candidate |
| D25 | Python validation | open wire (unknown → `IGNORED_FIELD` warning on search) | SDK rejects unknown kwargs client-side (`Invalid option`), `extra_body` escape hatch | client strictness | — |

## MCP tool catalogue (`exa-mcp-server@81d687e7`, v3.5.1)

| Tool id | Default | Auth | API surface | Input schema (exact names) | Output / notes |
|---|---|---|---|---|---|
| `web_search_exa` | **on** | keyless OK | `POST /search` `{type: defaultSearchType∣"auto", numResults (default 10), category?, contents.highlights: true∣{dynamic: true}}` | `query` (string; "describe the ideal page, not keywords"; optional inline `category:company∣people`), `numResults?` | Text blocks `Title/URL/Published/Author/Highlights` (or `Text`), joined by `---`; leading `Note:` lines for notices; `_meta.searchTime`; annotations readOnly, idempotent, openWorld; 60 s timeout; 5xx retry ×2 |
| `web_fetch_exa` | **on** | keyless OK | `POST /contents` `{urls, text.maxCharacters}` | `urls` (string[] or JSON-string or single string), `maxCharacters?` (default 3,000) | Markdown per URL plus `Error fetching <id>: <tag>` lines from `statuses[]`; `isError` only if every URL failed; 60 s |
| `web_search_advanced_exa` | opt-in | keyless OK | `POST /search` (full) | about 31 flat parameters: `query`, `numResults` (1–100), `type` (four values), `category` (eight values, including deprecated ones), the domain, date and text filters (including the ignored crawl dates), `userLocation`, `moderation`, `additionalQueries`, and flattened text, summary, highlights, freshness and subpage options | 300 s timeout; "Page text is the full page by default … omitted when highlights or summaries are enabled unless textMaxCharacters is set" |
| `agent_run` | **on** (needs key/OAuth) | key or OAuth | `POST /agent/runs` (SSE) then `GET /agent/runs/{id}` | `query` ∣ `runId` (exactly one), `systemPrompt`, `outputSchema`, `input{data[], exclusion[]}`, `dataSources[≤ 5]{provider}`, `previousRunId`, `effort` (default **low**), `budget{maxCostDollars, maxDurationSeconds}` | `{success, id, status, outputReady, stopReason, output…}`; 45 s call window, 15 s progress heartbeats, 4 s resume polling; "interrupted ≠ cancel" (F15) |
| `get_code_context_exa` | deprecated, off | keyless | `POST /search {type: "lite", contents{highlights{query}, text{maxCharacters: 300}}}` | `query`, `numResults` | confirms code context = lite search + highlights (03_A3 F29) |
| `company_research_exa`, `people_search_exa`, `linkedin_search_exa` | deprecated, off | keyless | `/search` with `category` | — | "Use web_search_advanced_exa instead" |
| `deep_search_exa` | deprecated, off | key | `/search {type: deep, outputSchema{type: object}}` | `objective`, `search_queries` (≤ 5) | "Use web_search_advanced_exa" |
| `deep_researcher_start` / `_check` | deprecated, off | key | `/research/v1` (retired) | — | retired endpoint (410) |
| `crawling_exa` | deprecated, off | keyless | `/contents` | — | "Use web_fetch_exa" |
| legacy `agent_create_run`, `agent_run_stream`, `agent_wait_for_run`, `agent_get_run_output`, `agent_cancel_run` | aliases | — | forwarded to `agent_run` | — | URL compatibility |
| Prompts / resources | — | — | — | `web_search_help`, `agent_research_help`; `exa://tools/list`, `exa://agent/skill`, `exa://agent/schema-templates` | guidance shipped in-protocol |

Server configuration (URL query or headers): `x-api-key` header → `Authorization: Bearer` (OAuth) → `?exaApiKey=` (fallback), plus `?tools=`, `?debug=`, `?defaultSearchType=` and `?dynamicHighlights=`. Keyless calls are limited per IP (F14).

## Benchmark methodology summary (for K1)

| Aspect | `benchmarks@a6a9590b` | `search-latency-bench@54c8dfd0` |
|---|---|---|
| Unit of evaluation | Task (query + gold); empty retrieval = 0 | Query → one timed call |
| Systems | Scout (fixed agent loop), RAG (1 search + answer), Search (ranked list), Extract+RAG (given URL); native hosted search presets | Exa (fast default), Brave, Perplexity, Tavily, Serper, Parallel |
| Exa config | `instant`/`fast`/`auto` + `highlights: true`; verticals via `category`; WebCode `fast` + `max_age_hours: 0`; extract `highlights`, 4,000 chars, `max_age_hours: 0` | `AsyncExa.search(type, num_results=10, flags?)`, SDK unpinned (`exa-py>=1.15.6`) |
| Datasets | WebCode 840 (557 runnable); People 1,400; Company 839; Publication 1,866; ATLAS 547; BrowseComp 1,266; FRAMES 824; DeepSearchQA 900; WideSearch 200 | MS MARCO 250 sample; generated; HF datasets; SealQA seal_0 with randomised dates/numbers |
| Metrics | R@1/5/10, MRR, precision; correctness; groundedness; citation precision; company-fact accuracy; ATLAS row/item/discovery P/R/F1, `complete_pass`; cost; mean latency ± SEM (publication) | min, p50, p90, p95, p99, max, mean of client wall time and server `searchTime`; success/failure counts |
| Grading | Deterministic first (homepage URL, DOI, title Jaccard ≥ 0.70, ATLAS name/alias); LLM binary judges with rubrics; two-axis grounded-RAG judge | none (latency only) |
| Statistics | Task-level percentile bootstrap, 10,000 resamples, seed 0, 95% | `statistics.quantiles(n=100, inclusive)`; no CI |
| Budgets / controls | Scout: 25 rounds, 3,600 s, 3 nudges, 32k output tokens per call, warning at 75%, forced degraded synthesis; optional search and USD caps | concurrency via `--max-workers`; no warm-up phase found; no region capture |
| Retries | Exa adapter: 429/5xx/timeouts, 5 attempts, 2ⁿ s | none found (SDK has none) |
| Reproducibility | Pinned dataset revisions; resumable run dirs; `uv.lock` present | unpinned SDK; no lockfile; `time.time()` wall clock |
| Known gaps | WebCode Contents gold not exported; E2E has no executor; README tables historical, no CIs | measured body includes SDK default text hydration (F19) |

## Open questions

1. **Agent Monitors in scope?** It is a beta, undocumented, SDK-only surface (F9, F10). Its shape is the best public analogue of a KE-backed product. Hedge: model its contract in F-stream as the external read view of entity facts. Defer the build decision to the operator. **q-candidate.**
2. **Websets depth.** Exa tells builders not to start new list-building work on Websets (F22), but the API is live (03_A3 F27). Should Websets stay "Full" (Q-4), or become a compatibility façade over the Agent runtime? Hedge: one durable-job engine with two API shapes. **q-candidate.**
3. **`max` effort** (F9). Should the clone's effort ladder include an eighth level? Hedge: keep the effort enum open, and spec seven levels plus an extension slot. **q-candidate (minor).**
4. **Reference SDK retry policy.** At the pinned SHAs Exa's SDKs do not retry, while its adapters do (F2). The clone's reference SDK retrying 429/503/504 is a deliberate divergence from Exa. **q-candidate.**
5. **Lite allow-list `metadata` (D21).** The lite description lists `metadata`, but `SearchRequest` has no such property. B1 should probe or rule.
6. **Free MCP tier numbers (D24):** code defaults of 2 QPS/50 per day vs. the changelog's 3 QPS/150 per day. Production is unknown. Record as CF.
7. **Operation count 62 vs 64 (F16).** A delta-round re-count should pin the sha256 of `exa-spec.json`.
8. **`nix-src` fork compare** returned 404 (INACCESSIBLE). It is low value, so it is not retried.

## Spec requirements emitted

1. **REQ-A8-01** (MUST) Every job-creating POST (`/agent/runs`, Websets create, monitors create, batches) accepts an `Idempotency-Key` header. A retry with the same key and body within a retention window returns the original resource, not a duplicate. *Acceptance:* two identical creates with one key yield one run id and one billing record.
2. **REQ-A8-02** (SHOULD) The reference SDK retries only 429 (honouring `Retry-After`), 503 and 504, with jittered exponential backoff and a bounded number of attempts. It never retries any other 4xx, and never retries a job create without an idempotency key. *Acceptance:* SDK unit tests over a fault-injecting double.
3. **REQ-A8-03** (MUST) Streaming responses (Search synthesis, Answer, Agent SSE) send keep-alive comments within a bounded interval and are closed by the server on an idle or overall deadline. Server correctness never depends on client timeouts. *Acceptance:* a client that never reads still frees server resources by the deadline.
4. **REQ-A8-04** (MUST) All endpoints share one error envelope `{requestId, error: {type, code, message, detail}, tag}` with open `type`/`code`/`tag` sets. Read endpoints ignore unknown fields with an `IGNORED_FIELD` warning. Job-creation endpoints reject unknown fields with a 400 that names them. *Acceptance:* a contract test per endpoint class.
5. **REQ-A8-05** (MUST) The spec states the wire default for content retrieval (none) separately from any SDK or adapter default. B2's workload model uses the measured SDK and adapter mix, not the wire default. *Acceptance:* the B2 capacity table cites the default mix.
6. **REQ-A8-06** (MUST) The clone accepts the legacy search types (`instant`, `fast`, `neural`, `keyword`, `hybrid`, `deep-reasoning`) as aliases mapped to current tiers, with an alias warning. Its SDKs treat every server enum as open. *Acceptance:* alias table plus tests that unknown enum values round-trip.
7. **REQ-A8-07** (SHOULD) The reference SDK accepts an API-key provider function, called per request, to support rotation without restarting the client. *Acceptance:* rotation test.
8. **REQ-A8-08** (MUST) Search responses carry `warnings[{code, path (JSON Pointer), message}]` for developers and `notices[{code, path, message}]` for models, with open code sets. Adapters (MCP, tool helpers) never show warnings to the model and always show notices. *Acceptance:* adapter golden tests.
9. **REQ-A8-09** (MUST) A durable run's event log is readable both as a cursor-paged list and as an SSE stream resumable with `Last-Event-ID`. Both are views of one monotonic per-run sequence. *Acceptance:* list(cursor) ∪ stream(after id) = the full log, with no gaps or duplicates.
10. **REQ-A8-10** (SHOULD) Pre-GA features are gated by dated beta tokens in a request header (comma-separated, combinable) and annotated in the OpenAPI with a lifecycle value. A request for a gated feature without its token fails with a named error. *Acceptance:* gate test per beta.
11. **REQ-A8-11** (SHOULD) The F-stream design exposes an external entity-fact read contract shaped as an entity × field table:
    - entities resolved from `(name, domain, description?)` to a canonical id;
    - typed cells with citations and `updatedAt`;
    - a per-collection change feed with a monotonic `version`, commit time, `cursor` and `since`;
    - a backtest mode over a publication-time window.

    *Acceptance:* the F-stream design note maps each field to a KE object.
12. **REQ-A8-12** (MAY) Durable-job creation accepts a priority hint (`low|medium|high`) bounded by tenant policy and honoured by admission. *Acceptance:* the scheduler test shows ordering under contention.
13. **REQ-A8-13** (MUST) The clone's MCP surface provides `web_search`, `web_fetch` and `agent_run` by default and an opt-in advanced search, with the read-only/idempotent annotations and the input schemas in the catalogue table. Tool selection is by URL parameter, and legacy names are accepted as aliases. *Acceptance:* `tools/list` golden.
14. **REQ-A8-14** (MUST) Public responses never contain internal routing or tagging fields. Attribution headers (`integration`, `session`, `client`) are accepted and used only in aggregate, ZDR-safe analytics. *Acceptance:* a response-schema allow-list test.
15. **REQ-A8-15** (MUST) `POST /agent/runs` returns or streams the run id before any long-running work. The first SSE event is `agent_run.created` with the id. Interrupting a client connection never cancels a run. Only an explicit cancel or stop does. *Acceptance:* a kill-the-connection test leaves the run running and resumable.
16. **REQ-A8-16** (MUST) B1 pins the contract source as the docs-hosted OpenAPI JSON, identified by sha256 and fetch date, not the GitHub spec repo. *Acceptance:* the B1 header records the hash.
17. **REQ-A8-17** (MUST) The K1 harness runs a fixed, versioned reference agent loop with swappable retrieval adapters, including an Exa comparison adapter. It applies explicit budgets with degraded-result marking and per-task cost capture. *Acceptance:* one suite runs against both the clone and Exa, which needs the reference provider's written permission (ADR-062, ADR-081); without it, against the clone only, with the adapter's contract tested on recorded documentation.
18. **REQ-A8-18** (MUST) K1 metrics:
    - deterministic identity graders before LLM judges;
    - correctness × groundedness × citation precision for grounded answers;
    - row/item/discovery P/R/F1, with optional and ungraded gold, for list and table outputs;
    - empty retrieval = 0;
    - task-level bootstrap 95% CIs on every reported metric.

    *Acceptance:* the metric spec in K1.
19. **REQ-A8-19** (MUST) The latency methodology pins the client and request body, reports client and server latency separately, salts queries against caches, runs a warm-up, records region and host, and reports p50 and p99 with n. *Acceptance:* the latency report template.
20. **REQ-A8-20** (SHOULD) Websets and Agent list-building run on one durable-job engine. Websets is an API façade (criteria → constraints, count → `maxItems`, enrichments → schema fields, imports → `input.data`) that keeps webhooks and events. *Acceptance:* the HD-7 design shows one engine and two API mappings.

## Register deltas

### Sources (provisional ids; all read 2026-11-29)

- exa-labs org repo inventory (108 repos) · repo listing · exa/platform · E1 · — · 2026-11-29T20:32:16Z · https://api.github.com/orgs/exa-labs/repos · read
- exa-labs/exa-py @ cc3fbfd6cd5930b1270c91362ce136cae6ce3e61 (v2.29.0) · repo · exa/sdk · E1/E2 · commit 2026-11-19 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/exa-py · read (api.py, errors.py, request_options.py, api_warnings.py, tools.py, agent/*, agent/monitors/*, websets/client.py, websets/core/base.py, research/base.py, monitors/base.py)
- exa-labs/exa-js @ caa21af54f74ad11f494cc0560b1d07e062bf51c (v2.29.0) · repo · exa/sdk · E1/E2 · commit 2026-11-19 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/exa-js · read (index.ts parts, errors.ts, error-response.ts, agent/types.ts, agent/monitors/*)
- exa-labs/exa-mcp-server @ 81d687e7669b3769007ad46b4fd6839f7c2b6414 (v3.5.1) · repo · exa/mcp · E1/E2 · commit 2026-11-21 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/exa-mcp-server · read (toolRegistry.ts, tools/*, utils/errorHandler.ts, utils/exaResponseSanitizer.ts, api/mcp.ts, mcp-handler.ts)
- exa-labs/websets-mcp-server @ 14b7478ae2c82534be892ded446d0efb4b53f850 (v1.0.1) · repo · exa/mcp · E1 · commit 2026-09-21 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/websets-mcp-server · read (tool list, createWebset.ts)
- exa-labs/benchmarks @ a6a9590b1634fd4bf6f6ea7fd80b0084489c8e2b · repo · eval · E1 · commit 2026-11-02 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/benchmarks · read (README, systems.toml, harness/scout.py, tools.py, statistics.py, runner.py, searchers/exa.py, benchmarks/exa.py, graders/*, graders/atlas/README.md, data samples) [extends the 04_A4 source entry]
- exa-labs/search-latency-bench @ 54c8dfd06f2f91ec38c79198a8acb819ae17c3e4 · repo · eval · E1 · commit 2026-02-05 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/search-latency-bench · read (README, benchmark.py, cli.py, engines/exa.py, pyproject.toml) [extends the 04_A4 entry]
- exa-labs/openapi-spec @ ebdf275f7272274a8d8592d62c80f7dd0196e6aa · repo · exa/contract · E2 · commit 2026-11-02 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/openapi-spec · read (path lists of both YAML files) [04_A4 had "contents not read"]
- exa-labs/agent-skills @ 53c2b03941c619606d9d4c2d619bce5c3d15a380 · repo · exa/usage-guidance · E1 · commit 2026-11-23 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/agent-skills · read (README, build-with-exa references: migrate-websets-to-agent, common-mistakes, models-and-modes, prompting-and-patterns)
- exa-labs/ai-sdk @ a7c4761fe6bcc96682f5c46bb0a47d204b0d2628 · repo · exa/integration · E1 · commit 2026-06-05 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/ai-sdk · read (src/index.ts, src/types.ts)
- exa-labs/company-researcher @ 8a59fbc1975f840df4ddf1347b0b55990cc3345d · repo · exa/demo · E1 · commit 2026-09-27 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/company-researcher · read (app/api routes, grep)
- exa-labs/exa-hallucination-detector @ 2e526651ade7d5f59c483ec9365fe777d057e64b · repo · exa/demo · E1 · commit 2025-11-13 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/exa-hallucination-detector · read (app/api/exasearch)
- exa-labs/websets-news-monitor @ 471fa2cdf59f3a00eab615fd2d71d52a09fa7253 · repo · exa/demo · E1 · commit 2025-07-22 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/websets-news-monitor · read (grep of API calls)
- exa-labs/vdp-fingerprints @ defb5f1f9dbaca4c7cd462ec977c854824b21df7 · repo · exa/security · E1 · commit 2026-05-31 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/vdp-fingerprints · read (README)
- exa-labs/integrations-dashboard @ 0094e9c32fecc5fdad5744e308fb22b720910cab · repo · exa (public repo, internal-use tooling) · E1 · commit 2026-05-07 · 2026-11-29T20:32:33Z · https://github.com/exa-labs/integrations-dashboard · tree listed only
- Exa OpenAPI JSON (docs-hosted, 552,612 bytes; 42 paths / 64 operations) · docs · exa/contract · E2 · — · 2026-11-29T20:33:53Z · https://exa.ai/docs/exa-spec.json · read (re-fetch; parsed)
- Exa docs index `llms.txt` · docs · exa · E2 · — · 2026-11-29T20:33:53Z · https://exa.ai/docs/llms.txt · read (re-fetch)
- Exa Agent quickstart (markdown) · docs · exa/agent · E2 · — · 2026-11-29T20:39:57Z · https://exa.ai/docs/agent/quickstart.md · read (grep for `max`, beta, idempotency: none)
- Fork comparisons for 49 exa-labs forks vs upstream · repo API · exa/infra · E6 · — · 2026-11-29T20:37:53Z–20:39:12Z · https://api.github.com/repos/<upstream>/compare/... · read (`nix-src`: INACCESSIBLE, 404)

### Claims (load-bearing; provisional)

- CL-A8-1 · Exa's SDKs (exa-py/exa-js 2.29.0) contain no automatic retry logic; retries are the client's responsibility · E1 · sdk · 2026-11-19 · VERIFIED · exa-py@cc3fbfd6, exa-js@caa21af5
- CL-A8-2 · The Exa API uses two error envelopes (legacy `{error: string, tag}` and structured `{error{type, code, message, detail}}`) · E1/E2 · platform · 2026-11 · VERIFIED (code), PARTIALLY VERIFIED (per-endpoint mapping) · exa-js errors.ts
- CL-A8-3 · An undocumented beta Agent Monitors API (`/agent/monitors`, `agent-monitors-2026-08-04`) defines an entity × field table with cited cells, a versioned change feed, backtests and `Idempotency-Key` · E1 · agentic/KE · 2026-08 → 2026-11 · VERIFIED (code), UNVERIFIED (served) · exa-py agent/monitors
- CL-A8-4 · An undocumented `max` Agent effort exists behind `agent-max-effort-2026-07-27` · E1 · agentic · 2026-07 · VERIFIED (code) · exa-py agent/types.py
- CL-A8-5 · SDKs default content retrieval to `text.maxCharacters` 10,000; the MCP defaults to highlights (search) and 3,000 chars (fetch) · E1 · serving workload · 2026-11 · VERIFIED · SDKs, MCP
- CL-A8-6 · The MCP `agent_run` uses a 45 s call window, 15 s heartbeats, resume by run id, "interrupted ≠ cancellation", and documents a duplicate-run risk when the stream fails before an id · E1 · agentic · 2026-11-21 · VERIFIED · exa-mcp-server agentRun.ts
- CL-A8-7 · Exa guidance: no new collection-building on Websets; use the Agent API; the Agent API has no webhooks and rejects unknown fields · E1 · agentic · 2026-11-23 · VERIFIED · agent-skills
- CL-A8-8 · The benchmark harness uses a fixed agent loop, deterministic-first grading, correctness × groundedness, ATLAS row/item/discovery F1 and task-level bootstrap CIs (10,000 resamples) · E1 · eval · 2026-11-02 · VERIFIED · benchmarks@a6a9590b
- CL-A8-9 · Exa's forks show 2026 commits to Flyte, multi-region AWS cloud-provider, a RunPod virtual kubelet and vLLM-Neuron · E6 · infra · 2025–2026 · VERIFIED (commits), UNVERIFIED (production use) · GitHub compare API
- CL-A8-10 · No crawler, index, data-platform, KE or job-runtime source is public · E1 · infra · 2026-11-29 · VERIFIED · inventory

### Glossary

- **Agent Monitor:** a beta Exa object that keeps an entity × field table fresh on a cadence (≥ 6 h); cells are typed, cited values; changes appear in a versioned feed.
- **Backtest (Agent Monitors):** a one-shot job that fills fields for entities using only news published within a past window; it expires.
- **ACU (agent compute unit):** the billing unit of Agent runs, also used by Agent Monitors (`totalAcus`).
- **`Exa-Beta` token:** a dated identifier (e.g. `agent-monitors-2026-08-04`) sent in a comma-separated header to enable a pre-GA feature.
- **Notice vs. warning:** a notice describes how results were produced and is shown to the model; a warning describes the request (e.g. `IGNORED_FIELD`) and is for the developer.
- **Call window (MCP):** the bounded time a long-running tool call holds before returning `running` + id for resumption.
- **Scout:** Exa's fixed, model-agnostic research loop used to compare search APIs under identical budgets.
- **Degraded result (Scout):** an answer produced by a forced synthesis turn after a budget was exhausted, labelled with its stop reason.
- **Aliases:** `neural`, `keyword`, `hybrid` (legacy search types still in the SDKs); `crawling_exa` → `web_fetch_exa`; `agent_create_run` etc. → `agent_run`.

### Contracts

- CT candidate · `POST /agent/monitors` (+ `GET/DELETE /{id}`, `/{id}/entities`, `/{id}/changes`, `/backtest`, `/backtest/{id}`) · producer: agentic plane over KE · consumers: tenants, MCP (none yet) · entity × field cells with citations; change feed `version` + `cursor` + `since`; `Idempotency-Key`; beta header required.
- CT change · Error envelope (all endpoints): add the structured `{error{type, code, message, detail}, requestId}` form alongside the legacy `{error, tag}`.
- CT change · Job-creation endpoints: `Idempotency-Key` header (proposed for `/agent/runs`, observed on Agent Monitors).
- CT candidate · MCP tool contract (`web_search`, `web_fetch`, `agent_run`, advanced search; schemas per the catalogue) · producer: MCP adapter · consumers: agent clients.
- CT detail · Beta-gating header `Exa-Beta` (comma-separated, dated tokens) · all surfaces. *(Editor's note: the clone emits `<P>-Beta` and accepts `Exa-Beta` only as an input alias, REQ-B1-02.)*
- CT detail · Websets `x-exa-websets-priority` header (undocumented; low|medium|high).

### Invariants

- INV-2 (refined): idempotent effects extend to the API edge: every job-creating request is deduplicated by a client idempotency key (F2, F10, F15).
- INV-7 (confirmed at the product edge): Agent Monitors distinguish the change commit time (`createdAt` of a change) from the evidence publication window (backtest `startTime`/`endTime`) (F10).
- INV-new candidate: **run-id-first.** A durable job's id is durable and returned before any work that can outlive the request (F15).

### Conflicts

- CF candidate · Free MCP tier limits: code defaults 2 QPS / 50 per day per IP (`exa-mcp-server@81d687e7`) vs. changelog 3 QPS / 150 per day (03_A3 F33). Likely an environment override; production unknown.
- CF candidate · 04_A4 F21 lists `flyte` among forks with no Exa commits; this row finds 2026 Exa-merged commits on `exa-labs/flyte` master (F21). Resolution: A8 supersedes for this fork.
- CF candidate · 03_A3 F11 "JS SDK defaults to `text: true`" vs. both SDKs now defaulting to `text.maxCharacters` 10,000 (F5). Refinement, not contradiction.
- CF candidate · Lite allow-list names `metadata`, but `SearchRequest` defines no `metadata` property (D21).

### Open questions (for the OQ register)

- OQ candidate · Is Agent Monitors in clone scope (as KE read contract and/or product)? (F10)
- OQ candidate · Websets as a façade over the Agent runtime, or a separate engine? (F22)
- OQ candidate · Add `max` effort? (F9)
- OQ candidate · Reference SDK retry policy diverging from Exa's no-retry SDKs? (F2)

### Risks

- RK candidate · Fidelity drift: SDKs and adapters lag or lead the OpenAPI (D6–D12, D22). Mitigation: B1 binds to the hashed docs-hosted spec (REQ-A8-16).
- RK candidate · Duplicate expensive runs on client retry without idempotency keys (F15). Mitigation: REQ-A8-01/15.
- RK candidate · Latency comparisons through SDKs include content hydration by default (F5, F19). Mitigation: REQ-A8-19.

### Design inputs

- DI candidate · Default workload mix: SDK users → search + 10 k chars of text per result; MCP/agents → `auto` + highlights + `objective`; verification loops → live fetch (F5, F22). Feeds B2 and the HD-5 hydrate node.
- DI candidate · Client polling cadence: Agent 1 s, Websets 5 s, MCP resume 4 s; polls are free of QPS. Feeds the job-status read-path capacity model (F3).
- DI candidate · The eval harness design (F17, F18) as K1's starting structure, including an Exa comparison adapter.
- DI candidate · The Agent Monitors shape (F10) as the F-stream external entity-fact contract.
