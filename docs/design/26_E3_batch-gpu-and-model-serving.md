# 26_E3 — Batch GPU compute and the shared model-serving plane: pools, the model gateway (CT-016), the model registry, scheduling, backpressure and preemption

**Stream:** E (data platform & incremental computation), owner of the shared model-serving plane (Q-38 C5)
**Ledger rows covered:** E3 (including the G1 C5 amendment: write/read pool isolation, regional replication, model registry, CT-016)
**Researched:** 2026-11-29 (fetches 2026-11-29T23:51:06Z–23:52:53Z; written from 2026-11-29T23:57:16Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, effort xhigh as re-dispatched)
**Depends on notes:** `25_E2` (dep, read: work descriptors, candidate outputs, priority classes, determinism classes, D9 streaming lane); `36_G2` (dep, read: encode profile CT-G2-03, certificates CT-G2-04, space identity, migration D10); frame `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1, frozen by Q-38); `13_B2` + `docs/design/capacity/` (numbers); `14_B3` (INV-1…18, read set incl. `M`); `01_A7`; `04_A4` (F6, F8, row 3, 12, 49, 50, 58); sibling W2 notes read for consumer requirements: `41_H2` (F11, CT-H2-1, REQ-H2-19/20), `40_H1` (F16, query-encode profile), `21_D1`, `22_D2`, `23_D3`, `29_F1`, `24_E1`, `51_J2`
**Confidence overall:** medium. The serving and scheduling mechanisms are VERIFIED E4 across four source families (inference-server docs, LLM-serving papers, scheduler and cloud-capacity docs, Exa first-party posts) and agree with each other. Every throughput and cost figure is E5 arithmetic over worksheet rows at an *assumed* MFU, so docs/s/GPU are planning values until the bake-offs measure them (RK-B2-4). Exa's serving internals beyond the disclosures below are **unknown**.

---

## Verdict

1. **One plane, two pool families, GPU-granular ownership.** The plane is a control layer (model registry, placement, admission, certificates, metering) over two families of pools. **Read pools** run per serving region and hold query encode, light rerank, heavy rerank and highlights. **Write pools** run in the home region only and hold document embedding, claim extraction, classifiers and backfills. A whole GPU belongs to exactly one pool at any instant. That is the isolation unit, because batch work and interactive work never share a batch, a CUDA context in use, or a queue (D1, INV-E3-a).
2. **CT-016 is one envelope with typed profiles,** not one RPC per model: `encode`, `score` (pairs), `highlight`, `classify`, `generate`. Every call names a model digest, a serving profile and a runtime class. It carries H2's `ExecContext` (remaining deadline → queue timeout, criticality → priority, cost owner). The gateway executes **exactly** the named model on a certified runtime, or it fails loudly. It never substitutes another model (INV-E3-b; D2).
3. **The read path is latency-bound, so the read pool is sized by peak ÷ headroom and spread over three failure domains.** Per execution, the GPU work is ≈ 0.19 ms of query encode, 3.05 ms of light rerank, 14.6 ms of heavy rerank and ≈ 3.2 ms of highlights. Mean busy is 64.8 GPUs. At peak 2.5× and headroom 0.6, the sub-pools are Q 3, H 171 and L 60 GPUs in the primary region and 3 / 30 / 12 in the EU, so **279 provisioned** against B2's 270 (+3.3%). The 0.6 headroom is no longer a bare assumption: with three failure domains, losing one leaves utilisation at 0.9 (D4).
4. **Idle read capacity is lent, never shared.** At mean load the primary read pool needs about 115 GPUs in rotation, so about **114 GPUs (≈ 2,740 GPU-h/day ≈ $0.57M/month of list capacity)** are idle on average. They are lent at whole-GPU granularity to evictable write classes (repair, shadow, backfill), with reclaim bounded by one write batch (≤ 300 ms). Fresh write work never depends on lent capacity (D7).
5. **The write pool is throughput-bound and shaped by backpressure, not by peak.** Embedding is ≈ 156 docs/s/GPU (one pass, H100 at MFU 0.25), so $12.3 per 10⁶ docs per pass and $15.7 per 10⁶ embedded docs at the worksheet's pass mix. Claim extraction is ≈ 32 docs/s/GPU, so $59 per 10⁶ docs. The pool is provisioned at ≈ **540 GPUs** on B2's basis (388–479 with E2's claim gating), with reserved shares per class. Queue age feeds back to the E2 planner and then to the crawl scheduler (C2). Accepted observations are never dropped (D6, D10).
6. **Claim extraction is LLM-shaped batch inference.** It uses continuous (iteration-level) batching, chunked prefill and **prefix caching**. The B2 line counts no instruction prefix; an uncached 400-token prefix would add ≈ 1,718 GPU-h/day (≈ $0.36M/month). Disaggregating prefill and decode is rejected for batch, because there is no TTFT objective, and kept for interactive self-hosted LLMs (D9).
7. **Migrations buy time with capacity blocks, not with a 4,000-GPU fleet we cannot reserve.** Capacity Blocks for ML allow at most 256 instances across blocks, i.e. **2,048 H100s**. A full re-embed (181,309 GPU-h) then takes ≈ 88.5 h (a 4-day block) at ≈ $1.35M list-proxy. Its dual-write overhead is ≈ $0.10M, against $0.41M of dual-write over the 512-GPU steady fleet's 14.8 days. Spot (≈ 57% savings, < 5% monthly interruption frequency for p5 in us-east-1, data dated 2026-03-20) tops it up. Work items finish in ≤ 60 s, inside the 2-minute spot notice (D8).
8. **Every model set bound by a live read set is served in region.** `M` is part of the read set (`14_B3` D4). The plane keeps each bound `M` deployed for the 900 s hot window at full capacity, and for pins (C2) on a minimal archive deployment without a latency guarantee. G5's readiness step P3 checks a per-region readiness report from E3 before a manifest can name a model set (D3, INV-E3-c).
9. **Correctness never depends on the GPU.** Outputs carry row ids (INV-E2-b). Each write batch carries an in-band canary row whose output must match its certified value. Runtime, engine or hardware changes expire certificates (G2 D8). A GPU that fails a canary is quarantined, and its batch is rejected rather than bound (D13, INV-E3-d).

**Invariants upheld:** INV-2, INV-4, INV-5, INV-6, INV-7, INV-8, INV-10, INV-11, INV-12, INV-16, INV-24, INV-E2-b. Proposed here: INV-E3-a (read isolation), INV-E3-b (no silent model substitution), INV-E3-c (bound model sets are served), INV-E3-d (canary-verified batch outputs) (§9).

---

## 0. Requirements and the numbers that drive the design

**Functional requirements** (frame: HLD v1 §4.1 model-serving box; Q-30; Q-38 C5; consumers H1, H4, H5, F2, I4, D1–D3, G2):
- **Serve every off-the-shelf model the system uses** (HD-9): the embedding encoder (documents, passages, entities, queries; `36_G2` D2), the light cross-encoder and heavy reranker (`13_B2` D5), the highlights scorer (REQ-B1-41), released classifiers (D2 format, D3 quality and safety), D1's C1/C2 model tiers (layout and OCR), F2's claim extractor, and self-hosted LLMs where I4 routes to them (Q-30).
- **Two workload shapes.** Interactive calls are deadline-bound, on the critical path of H1/H4/H5 in every serving region. Batch calls are throughput-bound, driven by E2 work descriptors (CT-E2-2) in the home region, in streaming and backfill modes through one code path (HD-2).
- **Isolation.** Write load must never move read-path latency (DI-B2-5 / DI-187).
- **Regional replication.** The EU runs "inference, rerankers and highlights … on our own GPUs" with "the same models" (Exa, F4). Region-pinned requests never leave their region (INV-10).
- **A model registry** that gives every model an immutable identity, a licence gate and a mirrored copy (REQ-G2-04, REQ-G2-21). It also records which runtimes are certified for which spaces (CT-G2-04), and which model sets a release may name (`M`).
- **Scheduling and backpressure** across priority classes (`25_E2` D7: fresh, meta, repair, backfill, shadow), spot and preemption tolerance, and budget ownership of every GPU-second (INV-6).

**Non-functional requirements** (worksheet ids in `docs/design/capacity/`):
- Query encode within `bud_auto_qembed` 15 ms and `bud_lite_qembed` 10 ms (`36_G2`).
- Light rerank within `bud_auto_light` 40 ms and heavy within `bud_auto_heavy` 120 ms. Hydration plus highlights within `bud_auto_hydrate` 100 ms. Exa's highlights complete in "under 100ms" and are "not cached" (F3).
- Embedding within the L1i allocation `bud_l1_embed` 60 s p50 (`25_E2` D9).
- KE extraction keeps claims "current within minutes" (posting target, E3; `29_F1` N10).
- A model migration finishes within a window the operator accepts (PROPOSED ≤ 7 days, `36_G2` OQ 4).

**Numbers** (design point unless stated; E5 unless marked):

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| H100 dense BF16 peak · price | 9.89×10¹⁴ FLOP/s · $6.88 | per GPU · per GPU-hour on-demand (p5.48xlarge ÷ 8) | E4 | `gpu_peak_flops`, `gpu_usd_h`; F12 |
| Retrieval executions | 4,176 mean · 10,439 peak | executions/s, all surfaces | E5 | `exec_total`, `exec_peak` |
| Full-cascade executions | 3,256 | executions/s | E5 | `exec_full` |
| Light pairs · heavy pairs | 180,779 · 48,834 | (query, passage) pairs/s | E5 | `light_pairs_per_s`, `heavy_pairs_per_s` |
| Highlight requests · tokens | 1,726 · 2.30×10⁷ | requests/s · tokens/s | E5 | `highlight_requests_per_s`, `highlight_tokens_per_s` |
| Read GPUs busy (mean) | light 16.5 · heavy + encode 48.0 | GPUs | E5 | `read_gpu_light`, `read_gpu_heavy` |
| Read GPUs provisioned (B2) | 229 primary + 41 EU = 270 | GPUs | E5 | `read_gpus_*` |
| Docs embedded | 20,668 | docs/s (new + changed) | E5 | `stage_embed_docs_per_s` |
| Embedding tokens | 3.06×10¹² | tokens/day (all passes; mean 1,709 tokens per embedded doc) | E5 | `embed_tokens_per_day` |
| Embedding GPU | 4,081 GPU-h/day ≈ 170 GPUs | GPU-h · MFU 0.25 | E5 | `embed_gpu_h_day` |
| Claim extraction | 7.64×10⁸ docs/day; 6,583 GPU-h/day ≈ 274 GPUs | docs · GPU-h · MFU 0.15 | E5 | `ke_docs_per_day`, `ke_gpu_h_day` |
| — with E2's claim-projection gating | 3,261–5,256 GPU-h/day | GPU-h | E5 | `25_E2` §0 |
| D3 classifiers · D2 format classifier (C1) | ≈ 170 GPU-h/day · ≈ 6 GPUs | GPU-h · GPUs | E5 | `23_D3` N-13; `22_D2` M-6b |
| Full re-embed | 1.36×10¹⁴ tokens · 181,309 GPU-h · $1.25M | served set | E5 | `backfill_*` |
| Exa's disclosed burst | "up to 4,000 GPUs" | GPUs (lens) | E1 | `backfill_fleet_a`; 04_A4 F8 |

**Derived numbers that force decisions** (this note, E5 over the rows above):
- **Per-call GPU time on one H100** (B2's FLOP formula):
  - query encode at 52 tokens (instruction included, `36_G2` §1): **0.19 ms**;
  - light rerank of 50 pairs × 256 tokens: **3.05 ms**;
  - heavy rerank of 15 pairs × 256 tokens: **14.6 ms**;
  - highlights over 10 results × 1,333 tokens with the light model: **3.2 ms**.

  The heavy stage is 83% of a full execution's GPU time and 73% of the read pool's busy time, so the heavy batch policy sets the read pool.
- **The read pool is 3.7× its busy time.** Busy cost is $0.034 per 10³ full executions (17.6 GPU-ms), and provisioned cost is $0.124 per 10³ executions. The gap comes from peak 2.5 ÷ headroom 0.6 plus floors, and is what lending recovers (D7).
- **Sub-pool split** (mean busy): query encode 0.78, heavy 47.5, light 16.5 (rerank 11.0 + highlights 5.5).
- **Write throughput per GPU:**
  - embedding ≈ **156 docs/s** (2.08×10⁵ tokens/s) per pass;
  - extraction ≈ **32 docs/s** (4.6×10¹² FLOP per doc at 1,333 + 200 tokens, MFU 0.15).

  A 60-second work item is therefore ≈ 9,350 docs to embed or ≈ 1,935 to extract (D6).
- **$ per 10⁶ docs** at list price:
  - embedding $12.3 per pass, $15.7 at the worksheet mix;
  - extraction $59.2;
  - an L40S-class GPU at the same MFU would embed for $9.06 per 10⁶ (F14; D15).
- **Dynamic (cross-document) highlights** run one forward pass over the concatenated results (Exa, F3). A 0.6B model over 13,330 tokens is ≈ 5.25×10¹³ FLOP, ≈ **0.13–0.21 s of one H100** per request (causal-halved vs B2's formula). That is 40–67× the per-passage scorer, and ≈ 1,530 provisioned GPUs if every highlight request used it. It is a different product tier, not a tuning knob (D4; DI to H5).
- **Self-hosted agentic LLMs** at the worksheet's 8.0×10¹¹ tokens/day would need ≈ 500 H100s for an 8B model or ≈ 4,370 for a 70B model at MFU 0.3. That is bigger than the whole write pool, so it is I4/K4's routing decision, sized here (D14).

---

## 1. Findings (fresh evidence read in this row)

### F1 — Exa's GPU estate: owned clusters for embedding and training, Kubernetes priority classes, and cloud burst to "thousands of spot GPUs"

**Claim:** Exa runs two owned clusters: 80 A100s since 2021 and 144 H200s since 2025, with 350 TB of NVMe in total. The H200 cluster runs "nearly 24/7", "simultaneously embedding billions of pages, training a reranker". Its scheduler is Flyte with KubeRay for "large batch jobs … to hundreds of nodes", with Kubernetes priority classes and resource quotas so that urgent inference fine-tunes preempt batch preprocessing. Cloud burst to thousands of spot GPUs is described as "a configuration flag". An Alluxio NVMe cache sits over S3 as the "single source of truth". The GPU Operator "handles MIG partitioning and publishes DCGM metrics".
**Status:** VERIFIED (re-fetch; promotes 04_A4 F8 / row 12 for these specifics)
**Evidence class:** E1 (first-party post, 2025-05-15)
**Evidence:** https://exa.ai/blog/meet-the-exacluster, which reads: "144 H200s 3,456 CPUs 270 TB NVMe SSD"; "Cluster 1: 80 A100s"; "Priority queues & quotas … urgent inference fine-tunes preempt batch preprocessing"; "Cloud burst … scaling to thousands of spot GPUs is a configuration flag, not a rewrite"; "Rebuild the entire cluster … in under one hour".
**Retrieved:** 2026-11-29T23:51:06Z
**Implication for the spec:** This is the shape Exa discloses for a *training and batch* cluster. It is a lens for our write pool (owned or reserved base, priority classes, spot burst), not evidence about Exa's serving pools. Exa's 2026-11 dual-write ran on "up to 4,000 GPUs" (04_A4 F8). F12 shows why that number should not be assumed reservable.
**Outline delta:** CONFIRMS meta-plan §3.2.1 (shared model plane); EXTENDS 04_A4 F8 (scheduler and preemption specifics).

### F2 — Exa's 2024 highlights server: CPU pre-processing starved the GPUs until the serving process left Python

**Claim:** Highlights "chunk and embed the full content of each result and find the top chunks" in real time. The target was serving production "on one 8xA100 node". The pipeline mixes "hefty CPU text pre-processing and GPU model inference". The GIL capped use at "1 CPU on a 128-CPU node" while "our A100s would sit idle". A Rust rewrite quadrupled throughput. Then parallel CUDA calls across GPUs from one thread pool caused OOM, and "serial iterators worked just as well, due to async CUDA".
**Status:** VERIFIED (re-fetch of 04_A4 row 3)
**Evidence class:** E1 (2024-02-21)
**Evidence:** https://exa.ai/blog/scaling-our-highlights-server ("We wanted to optimize our throughput to serve production on one 8xA100 node"; "our throughput quadrupled"; "CUDA out of memory error?!").
**Retrieved:** 2026-11-29T23:51:19Z
**Implication for the spec:**
- The CPU side of a GPU server (tokenisation, chunking, pre- and post-processing) is a first-class capacity line.
- Low GPU utilisation with idle CPUs points to a serialisation bottleneck. The spec therefore requires per-stage utilisation metrics (REQ-E3-21), not GPU utilisation alone.
- This is a dated (2024) internal. It is lens only (Q-5).

**Outline delta:** EXTENDS `13_B2` §4.5 (the read path has a CPU line).

### F3 — Exa's 2026 highlights: per-request, uncached, under 100 ms, the substrate of every agentic product; Dynamic Highlights is one forward pass over all results

**Claim:**
- Highlights "run for every request to maximize relevance to the query (not cached!) and complete in under 100ms". They are "the retrieval substrate inside Exa's own agentic endpoints: /answer, Deep, and Websets" (2026-04-22).
- Dynamic Highlights (research preview, 2026-08-28) "uses one forward pass rather than many parallel ones, concatenating all retrieved documents into a single unified document", allocating tokens across results.

**Status:** VERIFIED
**Evidence class:** E1
**Evidence:** https://exa.ai/blog/highlights-for-agents ; https://exa.ai/blog/dynamic-highlights
**Retrieved:** 2026-11-29T23:51:19Z
**Implication for the spec:**
- Per-passage highlights are a short-sequence read profile (light model, ≈ 3.2 ms/request here).
- A cross-document single pass is a **long-context** read profile. At ≈ 13k tokens it is attention-dominated: 78% of FLOPs per token at 13,330 tokens under B2's formula. Its per-request cost is 40–67× the per-passage scorer (§0).
- So the plane needs a separate long-context sub-pool if H5 adopts it, and B1/H5 must treat it as an extension tier (D4).

**Outline delta:** EXTENDS 04_A4 F6 (a second highlights shape with a different cost class).

### F4 — Exa's EU region runs its own inference, rerankers and highlights on its own GPUs, with the same models and no silent fallback

**Claim:**
- "API routers, vector databases, inference, rerankers and highlights services all run on our own GPUs in Stockholm", "with the same models our US customers use".
- "Requests that can't be served in the EU are refused, with no silent fallback to the US."
- EU vs US benchmark differences were "no more than three percentage points".

**Status:** VERIFIED (re-fetch of 04_A4 row 50)
**Evidence class:** E1 (2026-11-13)
**Evidence:** https://exa.ai/blog/eu-data-residency
**Retrieved:** 2026-11-29T23:51:06Z
**Implication for the spec:**
- Read pools are per region, with identical model digests.
- Model calls never cross regions for pinned tenants (INV-10).
- A ≤ 3 pp quality gap between regions is a measurable equivalence target. Our certificates (CT-G2-04) are the mechanism that makes the same digest produce the same space in each region (D11).

**Outline delta:** CONFIRMS HLD v1 §4.1 (read pool per region).

### F5 — Triton: dynamic batching with a bounded delay, priority levels, per-request queue timeouts, cross-model rate limiting and instance groups

**Claim:**
- The dynamic batcher delays a request at most `max_queue_delay_microseconds` to form a batch.
- `priority_levels` let "requests with higher priority … bypass requests with lower priority".
- A `ModelQueuePolicy` bounds `max_queue_size` and rejects or defers requests whose "time in the queue exceeds a specified timeout", overridable per request (`allow_timeout_override`).
- The rate limiter "operates across all models loaded in Triton to allow cross-model prioritization", gating instances on named resources.
- `instance_group` sets how many execution instances of a model run on which devices.

**Status:** VERIFIED
**Evidence class:** E4 (OSS documentation)
**Evidence:** https://raw.githubusercontent.com/triton-inference-server/server/main/docs/user_guide/batcher.md (§Delayed Batching, §Priority Levels, §Queue Policy); …/rate_limiter.md; …/model_configuration.md (§Instance Groups). This re-reads `41_H2` F11 and extends it.
**Retrieved:** 2026-11-29T23:51:06Z
**Implication for the spec:** Every mechanism CT-016 needs on the read side exists in at least one off-the-shelf server, so the gateway's semantics can be stated as requirements (Q-7):
- bounded batching delay;
- priority from criticality;
- deadline as queue timeout;
- reject-at-dequeue;
- cross-model prioritisation on one device (v0 co-residence).

**Outline delta:** CONFIRMS `41_H2` F11.

### F6 — Embedding servers batch on a token budget and refuse rather than queue when saturated

**Claim:**
- text-embeddings-inference offers "Token based dynamic batching".
- `--max-batch-tokens` is "the total amount of potential tokens within a batch" ("10 queries of total_tokens=100 or a single query of 1000 tokens").
- `--max-concurrent-requests`: "Having a low limit will refuse clients requests instead of having them wait for too long and is usually good to handle backpressure correctly".
- Pooling is configurable (`cls`, `mean`, `splade`, `last-token`), re-ranking models are served, and tokenisation runs on configurable CPU workers.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://raw.githubusercontent.com/huggingface/text-embeddings-inference/main/README.md (Features; CLI help for `--max-batch-tokens`, `--max-concurrent-requests`, `--pooling`, `--tokenization-workers`). This re-reads `40_H1` F16.
**Retrieved:** 2026-11-29T23:51:06Z
**Implication for the spec:**
- Batch limits for encoder profiles are expressed in **tokens**, not requests.
- Bounded concurrency with fast refusal is the backpressure primitive for interactive pools.
- Pooling and padding side are runtime configuration, which is why they sit inside the space identity (`36_G2` D8) and inside `RuntimeDescriptor` here.

**Outline delta:** CONFIRMS `40_H1` F16; EXTENDS `36_G2` FM-2 (pooling is server-side configuration).

### F7 — Generative serving: iteration-level scheduling (Orca) and paged KV memory (vLLM) are what make batched decoding efficient

**Claim:**
- Orca (OSDI '22) proposes "iteration-level scheduling … at the granularity of iteration (instead of request)", plus "selective batching". It reports "36.9× throughput improvement at the same level of latency" over FasterTransformer on GPT-3 175B.
- vLLM's PagedAttention gives "near-zero waste in KV cache memory" and sharing "within and across requests", and "improves the throughput … by 2-4×" versus FasterTransformer and Orca.

**Status:** VERIFIED (abstracts)
**Evidence class:** E4 (peer-reviewed papers)
**Evidence:** https://www.usenix.org/conference/osdi22/presentation/yu (abstract); arXiv API `2309.06180` (published 2023-09-12).
**Retrieved:** 2026-11-29T23:51:06Z
**Implication for the spec:**
- Claim extraction (1,333 tokens in, ≈ 200 out) is a decoding workload.
- Request-level static batching would hold finished sequences until the longest one ends.
- B2's MFU 0.15 for extraction is plausible only with continuous batching and paged KV memory, so the spec requires that engine class for `generate` profiles (D9).

**Outline delta:** EXTENDS `13_B2` D9 (an engine class behind `mfu_extract`).

### F8 — Prefill and decode interfere; chunked prefill trades TTFT for inter-token latency, and disaggregation separates them when both have SLOs

**Claim:**
- Sarathi-Serve: prefill "saturate[s] GPU compute" while decode has "low compute utilization". Chunked prefills give "stall-free schedules" and 2.6× capacity for Mistral-7B on one A100 versus vLLM.
- DistServe assigns prefill and decode "to different GPUs", reporting "7.4x more requests or 12.6x tighter SLO" within TTFT/TPOT constraints.
- vLLM V1 enables chunked prefill by default and "prioritizes decode requests". It recommends `max_num_batched_tokens > 8192` "for optimal throughput … for smaller models on large GPUs". Preemption defaults to `RECOMPUTE` "when there is not enough KV cache space".

**Status:** VERIFIED
**Evidence class:** E4 (papers; OSS documentation)
**Evidence:** arXiv API `2403.02310` (2024-03-04); arXiv API `2401.09670` (2024-01-18); https://raw.githubusercontent.com/vllm-project/vllm/main/docs/configuration/optimization.md (§Preemption, §Chunked Prefill).
**Retrieved:** 2026-11-29T23:51:06Z (papers), 2026-11-29T23:51:19Z (vLLM docs)
**Implication for the spec:**
- Batch extraction has a throughput objective only. The engine should run large token budgets with chunked prefill and needs no disaggregation.
- Interactive self-hosted LLM routes (I4) have TTFT and TPOT objectives. There, disaggregation is the compared option (D9, D14).
- KV preemption counts must be a K2 metric, because recompute silently burns GPU time.

**Outline delta:** NEW (the plane's LLM profile).

### F9 — Prefix caching: KV blocks keyed by a hash chain over block tokens and prefix, with per-tenant salts

**Claim:**
- vLLM hashes "each kv-cache block by the tokens in the block and the tokens in the prefix before the block". Extra hashes include "cache salts to isolate caches in multi-tenant environments".
- It "won't change model outputs".
- "We only cache full blocks".
- The default `sha256` (pickle) hash "may not be reproducible across different Python or vLLM versions"; `sha256_cbor` is recommended "for deterministic caching across environments".
- Non-cryptographic hashing "theoretically increases the risk of hash collisions, which can … leak private information in multi-tenant environments".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://raw.githubusercontent.com/vllm-project/vllm/main/docs/design/prefix_caching.md
**Retrieved:** 2026-11-29T23:51:19Z
**Implication for the spec:**
- Extraction prompts share one instruction-and-schema prefix across 7.64×10⁸ docs/day. Caching it keeps B2's extraction line valid; without it the line grows by prefix ÷ (1,333 + 200) (§0).
- On shared LLM pools, the cache must be salted per tenant and per compliance profile (ZDR, C3 private corpora), with a cryptographic hash.
- Purge (RM2) must be able to drop salted entries (D9, D12).

**Outline delta:** EXTENDS INV-4 (removal reaches KV caches); EXTENDS INV-10.

### F10 — Batch executors keep models warm in actor pools; serving autoscalers track ongoing requests per replica

**Claim:**
- Ray Data batch inference initialises the model "just once in `__init__` and reuse[s] it for inference across multiple batches", using `ActorPoolStrategy(size=…)` with `num_gpus=1` per actor and a `batch_size`. Its vLLM processor exposes `enable_chunked_prefill` and `max_num_batched_tokens`.
- Ray Serve's autoscaler targets `target_ongoing_requests` per replica: "the longer the requests, the smaller this number should be". It recommends `max_replicas` "~20% higher than what you think you need for peak traffic". `min_replicas: 0` is acceptable only if "extra tail latency during upscale is acceptable".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://docs.ray.io/en/latest/data/batch_inference.html ; https://docs.ray.io/en/latest/serve/autoscaling-guide.html
**Retrieved:** 2026-11-29T23:51:06Z
**Implication for the spec:**
- Write workers are long-lived, model-resident actors that pull work. A work item never loads a model.
- Read pools autoscale on in-flight concurrency per replica, never from zero, and keep a floor (D4, D6).
- Exa ran exa-d on Ray Data actors that "keep models warm" (04_A4 row 23), which is the same pattern (lens).

**Outline delta:** CONFIRMS `25_E2` F8; CONFIRMS A6-065.

### F11 — Spot: a two-minute notice, polled every 5 s; GPU spot interruption frequency is low but dated

**Claim:**
- A Spot interruption notice "is issued two minutes before Amazon EC2 stops or terminates your Spot Instance". AWS recommends checking "every 5 seconds".
- The Spot Instance Advisor data file (Last-Modified 2026-03-20) lists p5.48xlarge with savings 57% and interruption-frequency band 0 ("<5%") in us-east-1, and savings 85%, band 0 in eu-north-1. g6e.xlarge is band 4 (">20%") in us-east-1.
- The public spot-price feed `spot.js` was last modified 2024-05-13, so its prices are stale and are not used.

**Status:** VERIFIED (advisor data as dated)
**Evidence class:** E4 (official docs and published data)
**Evidence:** https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-instance-termination-notices.html ; https://spot-bid-advisor.s3.amazonaws.com/spot-advisor-data.json (`ranges`, `spot_advisor[region].Linux[type]` = `{s, r}`; `instance_types["p5.48xlarge"]` = 192 cores, 2,048 GB); https://website.spot.ec2.aws.a2z.com/spot.js (HTTP `last-modified: Mon, 13 May 2024`).
**Retrieved:** 2026-11-29T23:52:53Z
**Implication for the spec:**
- A batch work item that completes in ≤ 60 s fits inside the notice. A drain stops pulling and finishes the item, so spot loss costs at most one item per instance.
- The 57% figure is a planning value for K4, not a price. Availability at the 10³-GPU scale is **unknown**, so spot is a top-up, never the plan of record for a migration (D8).

**Outline delta:** NEW (preemption tolerance).

### F12 — Capacity Blocks: 1–14 days or multiples of 7 up to 182; at most 256 instances across blocks; fixed price; termination 30 minutes before the end

**Claim:**
- Capacity Blocks "reserve GPU-based accelerated computing instances on a future date", "up to eight weeks in the future", for "a reservation duration of one to 14 days or a multiple of 7 days, up to 182".
- "Each Capacity Block can have up to 64 instances, and you can have up to 256 instances across Capacity Blocks."
- "The price … depends on available supply and demand"; "After you reserve a Capacity Block, the price doesn't change."
- Instances "begin terminating" with 30 minutes left, and an EventBridge event comes "10 minutes before".
- p5.48xlarge is a supported type.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-capacity-blocks.html ; https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/capacity-blocks-how.html
**Retrieved:** 2026-11-29T23:51:06Z; 2026-11-29T23:52:35Z
**Implication for the spec:**
- 256 × 8 = **2,048 H100-class GPUs** is the documented ceiling on reservable burst capacity in this mechanism. Exa's "up to 4,000 GPUs" (F1, E1) used something else (owned capacity, spot, other clouds), which is **unknown**.
- A migration plan of record is a 4-day block of 2,048 GPUs, and the drain must finish before T − 30 min (D8).
- Block prices were not read (they are quoted per offering), so cost is a list-price proxy.

**Outline delta:** CORRECTS `13_B2` `backfill_fleet_a` as a planning value (lens only; not reservable through this mechanism).

### F13 — Kubernetes priority and preemption: priority classes, non-preempting priorities, and graceful termination for victims

**Claim:**
- "Pods can have priority … If a Pod cannot be scheduled, the scheduler tries to preempt (evict) lower priority Pods".
- "After victim Pods are preempted, they get their graceful termination period".
- Pods with `preemptionPolicy: Never` "will be placed in the scheduling queue ahead of lower-priority pods, but they cannot preempt other pods".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/
**Retrieved:** 2026-11-29T23:51:06Z
**Implication for the spec:**
- Cluster-level preemption is coarse (pods, with a grace period). It suits moving whole GPUs between classes, and the grace period must cover one work item.
- Fine-grained priority (between batches) belongs in the plane's own scheduler, not the cluster's.
- Shadow and backfill map to non-preempting, low-priority classes (D6).

**Outline delta:** NEW.

### F14 — Hardware classes: H100 partitions into up to 7 MIG slices; L40S has more dense BF16 per on-demand dollar but a quarter of the memory bandwidth

**Claim:**
- The H100 SXM lists "BFLOAT16 Tensor Core* 1,979 teraFLOPS" (* with sparsity), "GPU Memory 80GB", "3.35TB/s", and "Multi-Instance GPUs: Up to 7 MIGS @ 10GB each".
- The L40S lists "BFLOAT16 Tensor Core TFLOPS 362.05 | 733*", "48GB GDDR6", "864GB/s".
- With B2's prices (p5.48xlarge ÷ 8 = $6.88/GPU-h; g6e.xlarge = $1.861/h, S-B2-16/17), dense BF16 per dollar-hour is 144 TFLOPS for the H100 and 195 for the L40S.

**Status:** VERIFIED (specs); the per-dollar ratio is E5 arithmetic
**Evidence class:** E4 (vendor specifications); E5
**Evidence:** https://www.nvidia.com/en-us/data-center/h100/ ; https://www.nvidia.com/en-us/data-center/l40s/ . The MIG user guide (https://docs.nvidia.com/datacenter/tesla/mig-user-guide/index.html) returned a JavaScript shell of 177 words: **INACCESSIBLE** for content.
**Retrieved:** 2026-11-29T23:51:06Z (L40S), 2026-11-29T23:51:19Z (H100)
**Implication for the spec:**
- Compute-bound small-model work (batch embedding at 1–2k tokens, the light cross-encoder) may be ≈ 26% cheaper on an L40S-class part *if* it reaches the same MFU, which is unmeasured.
- Memory-bound decode (extraction) favours H100-class bandwidth.
- Hardware class is a `RuntimeDescriptor` field with its own certificate (D15).
- MIG slices are the v0/prior-scale tool for co-locating tiny models with isolation (D4, §8).
- Exa forks AWS Neuron and vLLM-Neuron repositories (04_A4 row 58, E6: existence only), which signals interest in non-NVIDIA accelerators. It is not evidence of production use.

**Outline delta:** EXTENDS `13_B2` F4 (a second hardware class).

### F15 — Interposed prediction serving: caching, batching and model selection belong in a layer between applications and frameworks

**Claim:** Clipper is "a general-purpose low-latency prediction serving system" "interposing between end-user applications and a wide range of machine learning frameworks". It introduces "caching, batching, and adaptive model selection techniques" "without modifying the underlying machine learning frameworks".
**Status:** VERIFIED (abstract)
**Evidence class:** E4 (paper, NSDI 2017; arXiv 1612.03079, published 2016-12-09)
**Evidence:** arXiv API `1612.03079`
**Retrieved:** 2026-11-29T23:51:06Z
**Implication for the spec:** This supports a gateway that owns batching, caching and admission above interchangeable engines (D2). **Contrast:** Clipper's *adaptive model selection* is exactly what INV-E3-b forbids on our read path. Per-request model substitution would break the read set's `M` and the space agreement (INV-11). Selection happens only at release time, through manifests.
**Outline delta:** CONFIRMS HLD v1 (a model gateway box); CONTRASTS adaptive per-request selection.

---

## 2. Interfaces (CT ids produced and consumed)

**Produced:**

| Contract | Direction | Semantics owned here |
|---|---|---|
| **CT-016 Model gateway** (owner now E3; was candidate, 04_A4) | E3 → H1 (encode), H4 (score), H5 (highlight), C6/Find Similar (encode), D1/D2/D3 (classify), E2 workers (batch encode, classify, generate), F2 (generate), I4 LLM gateway (generate) | One envelope, typed profiles (D2). Request `{call_id, profile_id, model_digest, space_id?, runtime_class?, inputs[], ExecContext (CT-H2-1) | BatchContext (CT-E2-2 ref)}` → `{outputs[], model_digest, runtime_id, runtime_cert_id?, gpu_ms, queue_ms, status}`. Status ∈ `OK`, `DEADLINE_UNMEETABLE` (rejected at dequeue), `OVERLOADED_DONT_RETRY`, `MODEL_NOT_SERVED_IN_REGION`, `UNCERTIFIED_RUNTIME`, `INPUT_REJECTED(reason)`. Never a silent substitute (INV-E3-b) |
| **CT-E3-1 Model registry entry** (`ModelArtifact`) | E3 control plane → G2 (`EmbeddingSpace.model`), H4, H5, F2, D1–D3 definition registries (CT-D1-04, CT-D3-07), E2 definition digests (REQ-E2-04), K1, K3 | Immutable `model_id = H(weights_digest, tokenizer_digest, config_digest)`. Mirrored in each region's object storage; licence field and gate; source repo + revision; lifecycle `registered → certified(runtime) → deployable(region) → retired` |
| **CT-E3-2 Serving profile** | E3 → consumers (profile ids in calls), K4 | `{profile_id, model_id, task ∈ {encode, score, highlight, classify, generate}, template_ref?, max_seq, truncation, batching {token_budget, max_delay_ms, max_requests}, priority map, dtype, engine_class, hardware_classes[]}` |
| **CT-E3-3 Runtime descriptor** | E3 → G2 certificates (CT-G2-04 `runtime_id`), E2 bindings (`runtime_cert_id`), K1 | `runtime_id = H(engine name+version, kernel set, dtype, hardware class, driver/CUDA version, pooling + padding config)`. Any component change is a new runtime, so the certificate expires (`25_E2` D11) |
| **CT-E3-4 Model set** (`M`) | E3 (registry) + G2/H4/H5 (choices) → G5 manifest `models` field (CT-066), H2 read set (CT-065), K1 replays | `model_set_id = H(sorted {role → profile_id, model_id})`. Roles: `query_encoder[view]`, `light`, `heavy`, `highlight`, optional `long_highlight`. Query-encoder roles must match the views' `space_id` (REQ-G2-06) |
| **CT-E3-5 Regional readiness report** | E3 → G5 P3 readiness, H2 binding, K2 | Per region and `model_set_id`: `{servable, certified runtimes, capacity_gpus_in_rotation, floor_met, since}`. A manifest naming `M` may activate in region r only if `servable ∧ floor_met` (D3) |
| **CT-E3-6 Batch execution contract** | E3 worker pool ↔ E2 (CT-E2-2 in, CT-E2-3 out) | Workers lease descriptors by class. They execute with row-id-keyed outputs, a canary row and a runtime certificate, and write create-only candidates with `{runtime_cert_id, canary_ok}`. Leases expire; drain on notice (D6, D8, D13) |
| **CT-E3-7 Pool pressure signal** | E3 → E2 planner (token buckets per class), C2 scheduler (crawl admission), K2 | Per pool and class, every ≤ 10 s: `{oldest_queued_age_s, queued_gpu_s, in_rotation, lent, admitted_rate}`. A monotone pressure level `GREEN | AMBER | RED` with hysteresis (D10) |
| **CT-E3-8 GPU usage record** | E3 → I4 budget ledger (INV-6), K4 cost model, K2 | Idempotent on `call_id` or `(work_id, attempt_id)`: `{owner, class, profile_id, region, gpu_ms, tokens_in, tokens_out, hardware_class, t}`. Internal cost accounting, never customer billing (J1 owns metering CT-B1-17) |

**Consumed:**
- **CT-H2-1 ExecContext**: remaining deadline → queue timeout; criticality `{LITE, INTERACTIVE, DEEP, JOB, BATCH}` → priority level; cost owner → usage record; region and compliance profile → routing; cancel id → drop queued work (REQ-H2-19).
- **CT-G2-01 / CT-G2-03 / CT-G2-04 / CT-G2-05**: space descriptor, encode profile, equivalence certificate, query-encoder config. The gateway refuses `(space_id, runtime_id)` pairs without a passing certificate (REQ-G2-05).
- **CT-E2-2 work descriptor, CT-E2-3 candidate output, CT-E2-6 impact plan**: priority class, budget owner, expected input keys. The impact plan bounds GPU spend (REQ-E2-16).
- **CT-066 release manifest** (`models` / model set), **CT-065 read set**: which `M` must stay servable.
- **CT-071 deny set / RM2 purge**: purges reach query-embedding caches (REQ-G2-18) and salted KV prefix caches (F9).
- **CT-053 compliance and region profiles** (CT-B1-27): ZDR (no payload logging, no persistent caches beyond the request), region pinning.
- **CT-064 capacity worksheet**: every pool size here names its rows (REQ-B2-01).

---

## 3. Data model

```
ModelArtifact {                                  // CT-E3-1; immutable
  model_id = H(weights_digest, tokenizer_digest, config_digest)
  source: { repo, revision, retrieved_at }       // mirrored; never resolved by name at runtime (REQ-G2-04)
  license: { spdx, gate_result, reviewed_at }    // permissive-only pending operator ruling (REQ-G2-21)
  arch: { params_non_embedding, layers, hidden, heads, kv_heads, head_dim, max_seq }   // feeds FLOP formulas
  mirrors: { region -> object_uri }              // per region (D11)
  lifecycle: registered | retired
}

ServingProfile {                                 // CT-E3-2
  profile_id, model_id, task: encode | score | highlight | classify | generate
  template_ref?, max_seq, truncation: { strategy, max_tokens }      // deterministic, recorded (not silent)
  batching: { token_budget, max_delay_ms, max_requests, length_buckets[] }
  priorities: { criticality -> level }, queue: { max_queue, timeout_from_deadline: true }
  generate?: { max_new_tokens, structured_output_schema_ref, prefix_cache: on, cache_salt_scope: tenant|profile }
  dtype, engine_class: encoder_batched | decoder_continuous | long_context, hardware_classes[]
}

RuntimeDescriptor {                              // CT-E3-3
  runtime_id = H(engine, engine_version, kernel_set, dtype, hardware_class, driver, pooling, padding_side)
}
Certification { space_id | model_id, runtime_id, cert_id (CT-G2-04), passed, t_issued, expires_on_change: true }

ModelSet {                                       // CT-E3-4, the read set's M
  model_set_id = H(sorted roles)
  roles: { query_encoder[view_id] -> (profile_id, space_id), light, heavy, highlight, long_highlight? }
  retention: { hot_s: 900, pin_days: 7 }         // from 14_B3 D4 read-set retention classes
}

Deployment {                                     // per region x pool x profile
  deployment_id, region, pool: read | write | burst | archive, sub_pool: Q | L | H | LC | EMB | EXT | CLS | BF
  profile_id, runtime_id, failure_domains[3], replicas: { floor, target, max }, state: warming | in_rotation | lent | draining
}

GpuSlot {                                        // one physical GPU; the isolation unit
  gpu_id, host, region, failure_domain, hardware_class, owner_pool, state: in_rotation | lent(to_class, lease_id) | draining | quarantined
  health: { xid_errors, ecc_dbe, canary_failures, last_probe_t }
}

Reservation {                                    // batch budgets (INV-6)
  reservation_id, owner (impact plan id | crawl class | tenant job), class, gpu_s_reserved, gpu_s_used, cap_factor: 1.5, expires_at
}
UsageRecord { call_id | (work_id, attempt_id), owner, class, profile_id, region, gpu_ms, tokens_in, tokens_out, hardware_class, t }   // CT-E3-8
PoolPressure { pool, class, oldest_queued_age_s, queued_gpu_s, in_rotation, lent, level, t }                                       // CT-E3-7
```

Two notes on the model:
- `model_id` excludes the serving configuration. Pooling, padding side, dtype and kernels live in the runtime and the profile. Changing one never forks the artifact, but it does change `runtime_id`, which expires every certificate that names it. This is how "same weights, different numerics" is caught (`36_G2` FM-2).
- `ModelSet` is the only object the read path binds. A release names one `model_set_id`. A request binds it at admission inside `M`. No call on that request may use a model outside the set (INV-11, INV-E3-b).

---

## 4. Design: the plane on one page

```
                         CONTROL (global, home region; replicated read-only to every region)
  ┌─────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
  │ model registry CT-E3-1 · profiles CT-E3-2 · runtimes CT-E3-3 + certificates (CT-G2-04) · model sets CT-E3-4 │
  │ placement & autoscaler · lending controller · reservation ledger (→ I4/INV-6) · usage CT-E3-8 → K4         │
  └──────────────┬───────────────────────────────────────────────────────────────┬──────────────────────────────┘
                 │ readiness CT-E3-5 → G5 P3, H2                                  │ pressure CT-E3-7 → E2 planner, C2
  READ POOL, per region (primary + EU)                               WRITE POOL, home region only
  ┌──────────────────────────────────────────────────────────┐       ┌──────────────────────────────────────────────┐
  │ gateway: admit by criticality · deadline→queue timeout · │       │ worker actors (model-resident) lease CT-E2-2 │
  │ reject doomed at dequeue · per-tenant fair share ·       │       │ classes: fresh-embed > fresh-extract > meta  │
  │ token-budget batching per profile                        │       │   > dual-write > repair > backfill > shadow  │
  │ Q  query encode   3 GPU  (EU 3)   ◀── H1 (one per exec)  │ lend  │ EMB embed     ≈ 221 GPU (fresh, peak 1.3)    │
  │ H  heavy rerank 171 GPU  (EU 30)  ◀── H4 (15 pairs)      │ ────▶ │ EXT extract   ≈ 302 GPU (continuous batching)│
  │ L  light + hl    60 GPU  (EU 12)  ◀── H4 (50) · H5       │ (evict│ CLS classify  ≈  17 GPU                      │
  │ LC long-context (C1, only if H5 adopts; F3)              │ ≤ 1   │ outputs: create-only candidates + row ids +  │
  │ 3 failure domains each · floors · no write work in a     │ batch)│   canary → E2 commit authority (CT-E2-3)     │
  │ GPU that is in rotation (INV-E3-a)                       │       │ BURST: capacity block ≤ 2,048 + spot top-up  │
  └──────────────────────────────────────────────────────────┘       └──────────────────────────────────────────────┘
  ARCHIVE: 1 GPU/region per retired M still pinned (C2, no latency SLO)    LLM GATEWAY (I4 policy) ─▶ CT-016 generate:
                                                                            self-hosted LLM pool | external adapters
```

The paths through it:
- **R1 query encode.** H1 calls `encode(role=query)` once per execution (REQ-G2-02). The call is batched on a token budget with a ≤ 2 ms window. A region-bound LRU sits in front (REQ-G2-18).
- **R2 rerank.** H4 calls `score` twice: light over 50, then heavy over 15. These are separate sub-pools, so a heavy backlog never delays light calls.
- **R3 highlights.** H5 calls `highlight` over the returned results' passages on L, or on LC for a cross-document pass if adopted.
- **W1 streaming embed.** The E2 planner emits `fresh` descriptors. EMB workers lease them, read the embed projection pack-aligned (`25_E2` D9), and write candidates.
- **W2 extraction.** F2's selection produces `fresh-extract` descriptors. EXT workers run continuous batching with a cached prompt prefix.
- **W3 backfill.** An approved impact plan produces `backfill` descriptors. BF capacity (block + spot + lent read GPUs + write troughs) leases them.

---

## 5. Decisions

### D1 — One plane, two pool families, the GPU as the isolation unit

**Decision:**
- The model-serving plane is one control layer over **read pools** (one per serving region) and **write pools** (home region), plus **burst** and **archive** capacity.
- A physical GPU (or, at v0/prior scale only, a MIG slice) has exactly one owner pool at any instant.
- Interactive and batch work never share a batch, a queue or an active CUDA context.
- Movement between pools happens only through the lending protocol (D7).

**Options considered:**
- (a) one shared pool with priority scheduling at batch granularity;
- (b) **isolated pool families with GPU-granular ownership and lending (chosen)**;
- (c) fully static, separate fleets;
- (d) external model APIs for the read path (Q-30 working-default alternative).

**Why not the others:**
- (a) **Batch shapes collide.** A write batch at 32k–65k tokens takes 0.15–0.31 s on one H100, which is larger than the whole heavy-rerank p50 budget slice of 120 ms if a read call lands behind it. Co-residence also couples memory (KV caches, activations) and failure domains: an OOM from a poison document would take read capacity with it.
- (c) wastes the ≈ 114 idle read GPUs at mean load (D7).
- (d) Q-30 rules self-hosting for embedding, reranker and highlight models. External APIs also cannot give certificate-equivalent numerics across regions (F4), or confine data per region under our control (INV-10).

**Invariant:** INV-E3-a (read isolation), INV-10.
**Failure mode:** **pool starvation by mis-sized floors.** A sub-pool's floor is below one failure domain's share of peak. *Mitigation:* floors are computed per failure domain (D4), and the autoscaler alarms when in-rotation capacity falls below demand ÷ 0.6.
**Evidence class:** E5 on E4 (F5, F6, F10); E1 lens (F1, F4)
**Outline delta:** CONFIRMS DI-187 / DI-B2-5; EXTENDS HLD v1 §4.1 (lending, burst, archive).

### D2 — CT-016 is one envelope with typed profiles, deadline-aware admission and refusal semantics

**Decision:**
- Every model call in the system, interactive or batch, self-hosted or external, goes through CT-016. Calls are typed by **task**: `encode`, `score`, `highlight`, `classify`, `generate`.
- **Admission:**
  - Criticality maps to a priority level per profile: `LITE` and `INTERACTIVE` > `DEEP` > `JOB` > `BATCH`.
  - `deadline_remaining_ms` minus the profile's expected service time becomes the per-request **queue timeout**.
  - A request whose timeout has expired at dequeue is rejected with `DEADLINE_UNMEETABLE` and never computed (REQ-H2-19).
  - A saturated sub-pool returns `OVERLOADED_DONT_RETRY` without queueing (F6).
  - The gateway **never retries** internally. Only the SDK retries whole requests (REQ-H2-20).
- **Hedging:** H2 may hedge only `encode` calls, which cost ≈ 0.19 ms. `score`, `highlight` and `generate` are never hedged, because a hedge doubles GPU cost on the largest read line.
- **Fairness:** within a priority level, deficit round-robin per tenant on token cost, with per-tenant concurrency caps from J2's tenancy profile (`51_J2` §pool table).
- **Truncation:** inputs above the profile's `max_seq` are truncated by the profile's recorded strategy. Truncation is part of the space definition for `encode` (G2 D3). For other tasks it is reported in the response (`truncated_tokens`), never silent (INV-8).
- **Responses** report `model_digest`, `runtime_id`, `gpu_ms` and `queue_ms`, so traces and lineage resolve every model output (INV-5).

**Options considered:**
- (a) one RPC per model;
- (b) **one envelope with typed profiles (chosen)**;
- (c) a generic "invoke(model, bytes)" call.

**Why not the others:**
- (a) multiplies admission, metering and certificate checks by model count, and makes migrations change call sites.
- (c) loses token accounting, per-task batching and the template binding that space identity needs.

**Invariant:** INV-E3-b, INV-8, INV-6, INV-5.
**Failure mode:** **priority inversion through batching.** A `JOB` request rides in a batch with `INTERACTIVE` ones and then delays them. *Mitigation:* batches are formed per priority level. Lower levels fill only spare token budget in a batch that is already leaving.
**Evidence class:** E5 on E4 (F5, F6, F15; `41_H2` F6, F11)
**Outline delta:** RESOLVES CT-016 owner (Q-38 C5); EXTENDS `41_H2` consumer requirements; EXTENDS `40_H1` query-encode profile.

### D3 — Model registry, model sets, and "every bound model set is served"

**Decision:**
- **Identity.** Model artifacts are content-addressed (`model_id`) and mirrored per region before any deployment. Runtimes resolve weights only from the regional mirror (REQ-G2-04).
- **Licence.** Registration fails without a passing licence gate (REQ-G2-21). The gate result and reviewer are recorded.
- **Deployment ≠ activation** (`25_E2` D5 pattern). Making a model servable in a region (deploy, warm, certify) never changes what any request uses. Read-path activation happens only when a release manifest names a `model_set_id` (CT-E3-4) and that manifest activates (G5, INV-12). Write-path activation happens only through E2's desired generation.
- **The serve-what-is-bound rule (INV-E3-c).**
  - For every region r and every `M` named by a release inside r's hot binding window (900 s, `41_H2`), all roles of `M` have in-rotation capacity ≥ their floor.
  - For pinned releases (C2, 7 days), `M` has at least an **archive** deployment: one shared GPU per region running retired models with no latency SLO, matching B3's pin class.
  - G5's P3 readiness consumes CT-E3-5 and refuses to activate a manifest whose `M` is not `servable ∧ floor_met` in that region.
- **Retirement** of a model set from in-rotation capacity is allowed only after the newest manifest that names it is older than the hot window, plus a safety margin (PROPOSED 2× = 30 min).

**Options considered:**
- (a) models resolved by name and tag at runtime;
- (b) a registry without model sets, where each consumer names its own model;
- (c) **content-addressed artifacts + model sets bound in the read set + regional readiness gating publication (chosen)**.

**Why not the others:**
- (a) "latest" drift produces silent space changes (`36_G2` F12, FM-2).
- (b) lets H4 change rerankers mid-release. Then a request could mix two rerankers across hedges or retries, which breaks INV-11 replay and K1's "model set" replay class (`14_B3` DI-B3-10).

**Invariant:** INV-11 (the read set includes `M`), INV-12, INV-E3-c, INV-3.
**Failure mode:** **a region activates a release before its encoder is warm.** Every vector query would then fail or fall back to lexical. *Mitigation:* the P3 readiness gate, and warmup (load, canary probe, certificate check) before `in_rotation`.
**Evidence class:** E5 on E4 (F9's reproducibility caveat; `36_G2` D8); E1 lens (F4 "same models")
**Outline delta:** EXTENDS `14_B3` D4 (the `M` component gains a serving obligation); EXTENDS CT-066.

### D4 — Read pool: sub-pools per profile, batching policies, and provisioning with three failure domains

**Decision:**

| Sub-pool | Profile | Batch policy (PROPOSED) | Mean busy (GPUs) | Primary · EU provisioned | Sizing rule |
|---|---|---|---|---|---|
| **Q** query encode | encode, ≈ 52 tokens | token budget 8,192, ≤ 2 ms window | 0.78 | **3 · 3** | max(⌈busy × peak × share ÷ 0.6⌉, 1 per failure domain) |
| **H** heavy rerank | score, 15 × 256 tokens | ≤ 2 executions per batch (≤ 7,680 tokens ≈ 29 ms), ≤ 3 ms window | 47.5 | **171 · 30** | ⌈47.5 × 2.5 × share ÷ 0.6⌉, rounded to a multiple of 3 |
| **L** light rerank + highlights | score + highlight, 256-token windows | token budget 32,768, ≤ 3 ms window | 16.5 | **60 · 12** | as H |
| **LC** long-context highlights (C1, conditional) | one pass over ≈ 13k tokens | 1 request per batch per GPU | 0 at C0 | 0 | sized by H5's adoption rate if adopted: 0.13–0.21 GPU-s per request |
| **Total** | | | **64.8** | **234 · 45 = 279** | vs B2 229 + 41 = 270 |

- **Why three failure domains.** Each sub-pool spreads evenly over three failure domains (AZs). Losing one at peak raises utilisation from 0.6 to 0.9, which degrades tails but stays under saturation. With two domains the survivors would run at 1.2, so the headroom 0.6 in `read_gpu_headroom` is only safe at three. That turns an assumption into a derived requirement.
- **Why H batches are small.** One full execution is 14.6 ms of heavy compute. Eight executions per batch would take ≈ 117 ms, which by itself consumes the 120 ms `bud_auto_heavy`. Two executions per batch keep service ≤ 30 ms, and a 3,840-token GEMM still runs near the assumed MFU 0.25 on a 0.6B model (to be measured, REQ-E3-20).
- **Autoscaling.** Concurrency-based (F10), floor = the provisioned value above, ceiling ≈ 1.2× it. Scale-up never starts from zero, and new replicas enter rotation only after warmup and a canary.
- **CPU line.** Tokenisation and passage windowing run on the GPU hosts' CPUs. A p5.48xlarge has 192 vCPUs per 8 GPUs (F11 data), so 24 per GPU. Utilisation of CPU stages is a K2 metric (F2).

**Options considered:**
- (a) one read pool with all models on every GPU;
- (b) **sub-pools per profile (chosen)**;
- (c) MIG slices per model on shared GPUs at the design point.

**Why not the others:**
- (a) lets a heavy backlog delay light and encode calls, and every GPU holds every model's memory.
- (c) MIG gives isolation at 1/7 granularity (F14) but fixes the compute split, and H needs ≈ 171 whole GPUs anyway. It is the right tool at v0/prior scale, where floors dominate (§8).

**Invariant:** INV-E3-a; the heavy stage never sees more than `cands_heavy_auto` candidates per interactive execution (`13_B2` D5).
**Failure mode:** **heavy-pool brownout.** *Mitigation:* `OVERLOADED_DONT_RETRY` plus `DEADLINE_UNMEETABLE` reach H4, which falls back to light-only ordering with a notice (INV-8). The brownout rate is a K2 SLO.
**Evidence class:** E5 on E4 (F5, F6, F10, F14; worksheet rows)
**Outline delta:** REFINES `13_B2` §4.5 (`read_gpus_*` +9 GPUs: per-sub-pool rounding, three failure domains, 52-token queries).

### D5 — The read pool runs no write work while a GPU is in rotation, and never calls across regions

**Decision:**
- A read GPU in rotation runs only read profiles. Model calls are always served in the request's region.
- For region-pinned tenants, no fallback exists. The request fails with a residency refusal (F4; INV-10).
- For unpinned tenants, cross-region failover is a **request-level** decision of the gateway shell (J1), never a model-call hop. A US request whose encoder is down falls back to lexical plans in-region (`40_H1` §failure table), not to EU GPUs.

**Options considered:**
- (a) cross-region model calls on failure;
- (b) **in-region only, request-level failover (chosen)**.

**Why not the others:** (a) adds > 100 ms per hop (Exa measured > 100 ms saved by serving in-region, F4). It also breaks region confinement for pinned tenants, and splits one request's model set across two regions' certificates.

**Invariant:** INV-10, INV-11.
**Failure mode:** a whole sub-pool is lost in one region. *Mitigation:* H1/H4 contingency plans (lexical, light-only) with `PARTIAL_RESULTS` and notices. The autoscaler re-provisions in the other failure domains.
**Evidence class:** E1 (F4); E5
**Outline delta:** CONFIRMS `40_H1` (encoder failover stays in region).

### D6 — Write pool: classes, reserved shares, work-item sizing, token-budget batching and identity-keyed outputs

**Decision:**
- **Classes and order** (E2 tags them, E3 schedules them): `fresh-embed` > `fresh-extract` > `meta` (classifiers on the fresh path) > `dual-write` (the streaming half of a migration) > `repair` > `backfill` > `shadow`.
  - Fresh classes hold **reserved shares**: their provisioned GPUs are never lent or preempted.
  - Lower classes share the rest work-conservingly, by weighted fair share.
  - Preemption between classes happens **at work-item boundaries**, never mid-batch. Only spot loss interrupts a running item.
- **Provisioning** (home region, B2 basis):

  | Class group | Mean GPUs | Factor | Provisioned |
  |---|---|---|---|
  | EMB embed | 170 | `fetch_peak_factor` 1.3 (L1i-critical) | ≈ 221 |
  | EXT extract | 274 | 1.1 (lane minutes; smoothed by backpressure) | ≈ 302 |
  | CLS classifiers (D2 C1, D3) | 13 | 1.3 | ≈ 17 |
  | **Total** | **457** | | **≈ 540** (≈ 388–479 with E2's claim gating) |

  Trough capacity (≈ 83 GPUs on average) runs the standing deferrable queue, so effective utilisation targets ≥ 85%.
- **Work items** finish in ≤ 60 s on one GPU: ≈ 9,350 docs to embed, ≈ 1,935 to extract. E2 descriptors split fragments (≈ 2.9×10⁵ rows) into row ranges of that size (`25_E2` D7). Items lease with a 2× expected-duration expiry. A re-lease yields a new `attempt_id` under the same `work_id` (CT-E2-2).
- **Batching inside a worker:**
  - token budget per batch (embed PROPOSED 65,536 tokens on H100, ≈ 0.31 s; 32,768 on lent GPUs, D7);
  - length bucketing to cut padding;
  - an internal sort by length, with outputs **written back by stable row id** (INV-E2-b; REQ-E2-11);
  - a 1-row canary per batch (D13).
- **CPU/GPU heterogeneity:**
  - parse and extract stay on the CPU fleet (`25_E2` G-CPU);
  - the GPU worker reads the projection, tokenises on host CPUs (24 vCPU per GPU on p5), runs the model and writes candidate files;
  - one sequential pack read feeds a batch (`25_E2` D9), so input bytes are ≈ 1 MB/s per GPU and never bind.
- **Workers are model-resident actors** (F10). A model change is a new deployment, never a per-item load.

**Options considered:**
- (a) provision the write pool at mean and let backlogs absorb peaks;
- (b) **provision fresh classes at peak, smoothed by backpressure, with troughs filled by deferrable classes (chosen)**;
- (c) provision every class at peak.

**Why not the others:**
- (a) breaks `bud_l1_embed` 60 s at every crawl peak, because embed backlog at 1.3× arrival grows by 30% of 170 GPU-equivalents.
- (c) idles ≈ 30% of 540 GPUs off-peak.

**Invariant:** INV-16 (idempotent, create-only candidates; commit authority binds), INV-E2-b, INV-6, INV-24 (E2 never emits work for unchanged inputs).
**Failure mode:** **poison input** (a pathological document OOMs a batch). *Mitigation:*
- the batch splits in halves and retries, and after ⌈log₂ n⌉ splits the poison row is isolated;
- that row's binding becomes `FAILED_RETRYABLE` and then `FAILED_TERMINAL(exhausted)` (REQ-E2-07);
- the profile's `max_seq` and the token budget make the OOM bounded and rare.

**Evidence class:** E5 on E4 (F7, F10, F13; `25_E2` D7–D9)
**Outline delta:** EXTENDS `25_E2` D7 (E3 sizes the fresh reserved share); REFINES `13_B2` §4.5 (provisioned write GPUs ≠ mean).

### D7 — Lending: idle read capacity runs evictable write classes, reclaimed within one bounded batch

**Decision:**
- **The policy.** The read-pool controller keeps in-rotation capacity at `max(floor, demand_forecast(t + 10 min) ÷ 0.6 × 1.25)` per sub-pool. It lends the rest, whole GPUs only, to `repair`, `backfill` and `shadow`. Fresh classes and `dual-write` are never placed on lent GPUs.
- **The protocol:**
  1. Mark the GPU `lent` and remove it from the read load balancer.
  2. Start the write worker on it. Read weights may stay resident but idle.
  3. Write batches on lent GPUs are capped at 32,768 tokens (≈ 0.15 s).
  4. **Reclaim:** the worker stops leasing and finishes or abandons its current batch within 1 s. A hard kill follows at 2 s, and the abandoned item is re-leased by expiry. The GPU passes a read canary, then rejoins rotation.
- **Reclaim triggers:**
  - the forecast crossing (proactive);
  - in-rotation utilisation > 0.7 for 30 s (reactive);
  - any failure-domain loss (immediate: all lent GPUs in surviving domains are reclaimed).
- **Size.** At mean load the primary needs ≈ 115 in rotation, so ≈ **114 lendable GPUs, ≈ 2,740 GPU-h/day**. That is 67% of the embedding line in GPU-hours and ≈ $0.57M/month of list capacity, if deferrable demand exists. A full re-extraction of the KE-selected corpus (10¹⁰ docs) is ≈ 86k GPU-h. Repairs, shadows and D3/D2 refreshes are of the order of 10²–10³ GPU-h/day. So lending serves those, and the tail of migrations. It is too slow on its own for a migration window: 181k ÷ 114 ≈ 66 days (D8).
- The EU read pool lends only at C3 (D11).

**Options considered:**
- (a) scale read pools down off-peak and re-acquire on demand;
- (b) **lend to evictable classes (chosen)**;
- (c) no lending.

**Why not the others:**
- (a) depends on GPU availability at the moment of the daily peak. That is a capacity risk on the critical path, and on-demand GPU supply is not guaranteed (F12: even reserved burst is quota-limited).
- (c) leaves ≈ 40% of the read fleet idle on average.

**Invariant:** **INV-E3-a** — at every instant, each read sub-pool's in-rotation capacity is ≥ its floor and ≥ observed demand ÷ 0.6. Write work on a read-owned GPU is evictable within one bounded batch (≤ 1 s) and is never fresh.
**Failure mode:** **reclaim storm.** A sudden peak while 114 GPUs are lent. *Mitigation:*
- the 1.25 buffer plus reactive triggers;
- reclaim is parallel across GPUs (bounded by the slowest batch, ≈ 1 s);
- the lent fraction is capped (PROPOSED ≤ 60% of the sub-pool);
- the K2 SLO: lent-GPU reclaim p99 ≤ 2 s.

**Evidence class:** E5 (worksheet rows; demand-forecast buffer PROPOSED); E4 (F10 actor model, F13 preemption granularity)
**Outline delta:** NEW; REFINES DI-187 (isolation is temporal, not a fixed partition).

### D8 — Capacity strategy and migrations: reserved base, capacity-block bursts, spot top-ups, drain-on-notice

**Decision:**
- **Base capacity** (read floors + fresh write classes ≈ 279 + 540 GPUs at the design point) is owned or committed long-term. K4 prices the commitment; the worksheet keeps on-demand list as its proxy.
- **Burst for migrations** (plan of record):
  - a Capacity Block of **2,048 H100-class GPUs** (the documented 256-instance ceiling, F12) for **4 days**;
  - plus spot as a top-up where available (F11);
  - plus lent read capacity (D7) and write troughs.
  - The impact plan (CT-E2-6) carries the block's start date, at most 8 weeks ahead (F12).
- **Arithmetic** (181,309 GPU-h full re-embed; list-price proxy):

  | Plan | Wall time | Dual-write overhead | Re-embed $ | Total $ |
  |---|---|---|---|---|
  | 512 steady fleet (`backfill_fleet_b`) | 354 h (14.8 d) | 60.2k GPU-h ≈ $0.41M | $1.25M | ≈ $1.66M |
  | **2,048 capacity block, 96 h booked** | **88.5 h (3.7 d)** | **15.1k GPU-h ≈ $0.10M** | **≈ $1.35M** (booked hours, incl. tail) | **≈ $1.46M** |
  | 4,000 (Exa lens, `backfill_fleet_a`) | 45.3 h | 7.7k GPU-h ≈ $0.05M | $1.25M | ≈ $1.30M (not reservable via F12) |
  | all-spot (if available) | — | — | ≈ $0.54M at 57% savings | availability unknown |

  So **backfill speed is a cost lever and a risk lever**. The block saves ≈ $0.2M against 512 GPUs and cuts the window from 15 to 4 days.
- **Drain on notice.** Spot notice (2 min, F11), block end (T − 30 min, F12) and cluster preemption (grace period, F13) are all handled the same way: stop leasing, finish the current ≤ 60 s item, write the candidate, release. A lost item costs ≤ 60 s × its GPU. The backfill is resumable by `artifact_key` (`36_G2` D10), so a lost block or spot wave only delays the switch.
- **Fresh classes never run on spot or block capacity.**

**Options considered:**
- (a) a steady backfill fleet;
- (b) **block + spot + lending (chosen)**;
- (c) Exa-like 4,000-GPU bursts;
- (d) all-spot.

**Why not the others:**
- (a) costs more in dual-write and stretches the window to two weeks, during which a second definition change must wait.
- (c) cannot be reserved through the documented mechanism (F12). Exa's source of capacity is unknown.
- (d) has no availability guarantee at 10³ GPUs.

**Invariant:** INV-6 (the block is a reservation owned by the impact plan), INV-12 (the switch only moves forward after output-complete), INV-16.
**Failure mode:** **the block expires at 85% complete.** *Mitigation:* A stays served and the switch waits (`36_G2` D10). The planner re-prices the remainder (15% ≈ 27k GPU-h) onto lending, spot and troughs (≈ 2–4 days), or buys a 1-day block.
**Evidence class:** E4 (F11, F12, F13); E5 arithmetic; E1 lens (F1, 04_A4 F8)
**Outline delta:** CORRECTS `13_B2` `backfill_fleet_a` (lens, not a plan); EXTENDS `36_G2` D10 and `25_E2` §0 migration cost.

### D9 — LLM-shaped batch inference (claim extraction): continuous batching, chunked prefill, prefix caching, persisted outputs

**Decision:**
- `generate` profiles for batch (F2 extraction, D1 C2 tiers) run on a decoder engine class with:
  - **iteration-level (continuous) batching** and paged KV memory (F7);
  - **chunked prefill** with a large token budget (PROPOSED `max_num_batched_tokens` ≥ 16,384, F8);
  - **prefix caching** of the shared instruction-and-schema prefix, with a cryptographic, reproducible block hash (F9);
  - **structured output** to F2's claim schema.
- **Nondeterminism.** Outputs are `stochastic` (`25_E2` D11). The first selected output is final. Replays reuse it and never re-sample.
- **Throughput** is ≈ 32 docs/s/GPU at MFU 0.15 (§0). The engine reports KV-preemption counts and achieved MFU per profile. A preemption rate above a threshold (PROPOSED 1% of sequences) pages, because recompute silently inflates GPU-h (F8).
- **Prefix caching is load-bearing.** At a PROPOSED 400-token prompt prefix, uncached prefill adds 400 ÷ 1,533 = 26% of the extraction FLOPs: ≈ 1,718 GPU-h/day ≈ $0.36M/month. The worksheet should add `ke_prompt_prefix_tokens` with a cache-hit fraction (Register deltas).
- **No prefill/decode disaggregation for batch.** It optimises TTFT and TPOT goodput under SLOs (F8), and batch has none.

**Options considered:**
- (a) static request batching;
- (b) **continuous batching + chunked prefill + prefix cache (chosen)**;
- (c) disaggregated prefill/decode pools;
- (d) a non-generative NER + relation model instead of an LLM.

**Why not the others:**
- (a) idles decode slots behind the longest output (F7).
- (c) adds a KV transfer and a second pool for no batch objective.
- (d) is F2's choice (`13_B2` D9 option c). E3 serves either; the `classify` profile covers it.

**Invariant:** INV-2 (persisted stochastic outputs), INV-E2-c, INV-6.
**Failure mode:** **prefix-cache key drift.** A runtime upgrade changes the block hash, the hit rate drops to 0 and the extraction GPU-h rises 26% overnight. *Mitigation:* the hit rate is a K2 metric with an alarm. `sha256_cbor`-style reproducible hashing is required (F9). An engine upgrade is a new runtime and must be re-certified.
**Evidence class:** E4 (F7–F9); E5 arithmetic
**Outline delta:** EXTENDS `13_B2` D9 (engine class and prefix cost).

### D10 — Backpressure: queue age flows upstream; nothing accepted is dropped

**Decision:**
- Every write pool and class publishes CT-E3-7 every ≤ 10 s.
- The pressure level derives from the **oldest queued age** against the class's lane budget, with hysteresis:
  - `fresh-embed`: AMBER at 30 s, RED at 60 s (= `bud_l1_embed`);
  - `fresh-extract`: AMBER at 5 min, RED at 15 min.
- **Consumers:**
  - (1) The E2 planner throttles token buckets for lower classes first (backfill, shadow, repair), then pauses them.
  - (2) At RED on a fresh class sustained ≥ 5 min, the C2 scheduler reduces **discovery** fetch admission first, then refresh in T2, then T1. T0 refresh and user-triggered fetches (C6) are never throttled by GPU pressure.
  - (3) Vector-view publication continues to lag gracefully, because vector is an optional view (`25_E2` D9).
- **Drops.** Observations already accepted (P-OBS committed) are never dropped. Backpressure acts on *admission* upstream, never on accepted work (A6-065; `25_E2` D7).

**Options considered:**
- (a) queue without bound;
- (b) drop work under load;
- (c) **age-based pressure to planner and crawl admission (chosen)**;
- (d) autoscale the write pool on demand instead.

**Why not the others:**
- (a) hides overload until L1i blows up.
- (b) breaks INV-24/INV-2 convergence.
- (d) depends on GPU supply. It is used only within the reserved ceiling.

**Invariant:** INV-16, INV-7 (queue age is measured on a named clock: enqueue → lease).
**Failure mode:** **an oscillating crawl rate** (pressure on, crawl slows, pressure off, crawl surges). *Mitigation:* hysteresis plus a rate limiter on C2's admission changes (PROPOSED ±10% per 5 min).
**Evidence class:** E5 on E4 (F6 refuse-under-saturation; F10); E1 lens (Skeleton "KEDA scaling on queue pressure", 04_A4 row 49)
**Outline delta:** EXTENDS C2's admission inputs (a GPU-pressure signal beside CT-018 demand).

### D11 — Regional replication: same digests, per-region certificates, no write pool outside home until C3

**Decision:**
- Every serving region mirrors each model artifact of every servable `M`.
- Each region's runtimes hold their own certificates (CT-G2-04, `runtime_id` includes the hardware class).
- An EU release activates only with CT-E3-5 readiness in the EU (D3). Cross-region quality equivalence is K1's per-slice gate; Exa's disclosed ≤ 3 pp is a reference, not a target (F4).
- The EU has **no write pool**. Vectors and derived rows ship as rows (`13_B2` D8).
- At **C3** (tenant-private corpora, Q-33), EU-pinned tenants' documents must be embedded in the EU. That uses EU lent read capacity (D7) under the tenant's budget owner, plus a small EU write floor if demand exceeds the lendable capacity.

**Options considered:**
- (a) a full write pool per region;
- (b) **home-region write, per-region read (chosen)**, with C3 EU embedding on lent capacity.

**Why not the others:** (a) duplicates ≈ 540 GPUs to re-derive public-web vectors the home region already computed. Shipping fp16 rows costs ≈ 2 KB per doc.

**Invariant:** INV-10, INV-11, INV-E3-c.
**Failure mode:** **an EU runtime drifts** after a driver update. *Mitigation:* the runtime change expires certificates and the EU deployment leaves rotation until re-certified. EU vector reads then degrade to lexical with a notice. The fallback never goes to US GPUs for pinned tenants.
**Evidence class:** E1 (F4); E5
**Outline delta:** CONFIRMS HLD v1 regional shape; EXTENDS Q-33 (C3 needs in-region embedding).

### D12 — Budgets and metering: every GPU-second has an owner

**Decision:**
- **Interactive calls** charge the request's cost owner from `ExecContext`. Admission at J1/H2 already reserved the request, so per-call reservations are unnecessary below 100 ms.
- **Batch work** charges `budget_owner` from the descriptor:
  - impact-plan reservations hold `gpu_s_reserved`;
  - spend above 1.5× pauses the class for that plan (REQ-E2-16);
  - crawl-class owners (D1/D2/D3) hold standing daily reservations (`22_D2`, `23_D3` INV-6 rows).
- **LLM calls** follow I4's reserve-then-settle protocol. An uncertain attempt keeps its reservation (`14_B3` D12).
- **Usage records** (CT-E3-8) are idempotent on `call_id` or `(work_id, attempt_id)`. K4 prices them. They are not customer billing (J1).
- **ZDR:** usage records carry no payload, prompt or text.

**Options considered:**
- (a) charge pools, not owners;
- (b) **per-owner usage with reservations for batch (chosen)**.

**Why not the others:** (a) cannot stop a runaway backfill (INV-6), and cannot attribute the 3.7× read over-provisioning to the classes that need it.

**Invariant:** INV-6, INV-16.
**Failure mode:** **double-counted retries.** *Mitigation:* idempotency keys; an abandoned attempt's GPU time is recorded as `waste` against the same owner.
**Evidence class:** E5
**Outline delta:** CONFIRMS INV-6 coverage of "model inference at ingest or serve".

### D13 — Health and correctness: in-band canaries, quarantine, certificate expiry, drift monitors

**Decision:**
- **Canary rows.** Every write batch includes one canary row: a fixed probe input with a certified output per `(space or model, runtime)`.
  - A batch whose canary output deviates beyond the certificate tolerance (cos < 0.999 for `encode`, PROPOSED from `36_G2` OQ 9) is **rejected whole**. The candidate is not written and the item is re-leased elsewhere.
  - The GPU is quarantined after 2 canary failures in 10 min, or on any uncorrectable ECC or Xid fault from device telemetry.
  - A read replica runs a canary probe every 60 s and on entering rotation.
- **Certificates expire** on any `runtime_id` change (`25_E2` D11).
- **Drift monitors.** Online monitors watch the distributions of fresh embedding norms and centroid similarity, per runtime and per GPU (REQ-G2-20).
- **Audits.** A sampled cross-GPU recompute audit (PROPOSED 10⁻⁵ of bound vectors per day) compares outputs within tolerance.

**Options considered:**
- (a) trust device health checks only;
- (b) **in-band canary per batch + quarantine + certificates (chosen)**;
- (c) recompute everything twice.

**Why not the others:**
- (a) misses silent numeric corruption and misconfiguration (pooling, padding), which produce plausible vectors.
- (c) doubles the largest GPU lines.

The canary costs 1 row per batch: < 0.05% of a 65k-token embed batch.

**Invariant:** **INV-E3-d** — no batch output binds unless its batch canary passed on a certified runtime. INV-2, INV-5.
**Failure mode:** a canary that the fault does not affect (input-dependent corruption). *Mitigation:* canaries rotate through a versioned probe set that grows from every incident (`36_G2` D8), and drift monitors cover the rest.
**Evidence class:** E5 on E4 (F1: DCGM metrics; F6: pooling configuration); `36_G2` D8
**Outline delta:** EXTENDS `36_G2` D8 (from per-runtime to per-batch verification).

### D14 — The LLM gateway boundary: I4 owns routing policy; E3 owns the envelope, self-hosted backends and enforcement

**Decision:**
- Agentic LLM calls use CT-016 `generate`. I4's LLM gateway chooses a **route** per call from its policy: self-hosted pool or an external-provider adapter. It does so under the job's budget (O5).
- E3 owns:
  - (1) the envelope and its metering;
  - (2) enforcement of the call's compliance profile. An external route must be eligible for the tenant's ZDR and region (INV-10), and an ineligible route fails with a refusal, never a silent re-route;
  - (3) the self-hosted LLM pool, if any route uses it.
- An interactive self-hosted LLM pool, if adopted, uses chunked prefill or disaggregated prefill/decode by TTFT/TPOT objective (F8), and per-tenant KV-cache salts (F9).
- **Size.** At 8.0×10¹¹ tokens/day, self-hosting would need ≈ 500 H100s for an 8B-class model or ≈ 4,370 for a 70B-class model (MFU 0.3, E5). So the default stays as Q-30's working default: external providers, with self-hosting as a K4 decision per product.

**Options considered:**
- (a) I4 calls providers directly;
- (b) **one envelope, I4 policy, E3 enforcement (chosen)**;
- (c) E3 owns routing policy too.

**Why not the others:**
- (a) splits metering and compliance enforcement across two code paths.
- (c) puts job-budget logic outside the job runtime that owns budgets (I4).

**Invariant:** INV-6, INV-10, INV-8, INV-E3-b (a route names an exact provider model version; "latest" aliases are refused).
**Failure mode:** an external provider changes model behaviour behind a stable name. *Mitigation:* routes pin dated model versions where the provider offers them, and K1 runs canary prompts per route daily. Behaviour drift beyond tolerance triggers a policy alarm. Outputs are `stochastic` and persisted anyway.
**Evidence class:** E5 (Q-30); E4 (F8, F9)
**Outline delta:** RESOLVES the I4/E3 split left by Y2 R6.

### D15 — Hardware classes are a runtime field; a second class is adopted only on measured cost per output

**Decision:**
- The worksheet baseline is H100-class.
- A profile may list several `hardware_classes`. Each needs its own certificate (CT-E3-3).
- A second class (e.g., L40S-class for compute-bound small encoders and the light cross-encoder) is adopted only when a bake-off measures **$ per 10⁶ outputs** below the baseline at equal quality. The bake-off is G2's D11 harness extended with docs/s/GPU. On paper it is 195 vs 144 dense TFLOPS per $/h, i.e. $9.06 vs $12.26 per 10⁶ embeds at equal MFU (F14).
- Decode-heavy profiles stay on high-bandwidth parts. Spot availability differs by class: g6e has the ">20%" interruption band in us-east-1 (F11), so it suits evictable classes only.

**Options considered:**
- (a) one hardware class;
- (b) **classes per profile, gated on measured cost (chosen)**;
- (c) choose by list FLOPs alone.

**Why not the others:**
- (a) leaves a possible ≈ 26% saving on the embedding line unexamined.
- (c) ignores MFU and memory bandwidth, which are unmeasured here.

**Invariant:** INV-11 (a space's vectors are equivalent across certified hardware classes).
**Failure mode:** mixed-class numeric differences inside one space. *Mitigation:* per-class certificates and the canary (D13).
**Evidence class:** E4 (F14); E5
**Outline delta:** EXTENDS `13_B2` F4.

---

## 6. Deep dives (mechanism → invariant → decision)

**6.1 Why the read pool is three times its work.**
- *Mechanism.* Busy GPU time is set by FLOPs: 17.6 ms per full execution. Provisioned GPUs are set by the peak (2.5×), the headroom (0.6) and failure-domain floors.
- *Invariant.* In-rotation capacity ≥ demand ÷ 0.6, and a single failure-domain loss stays below saturation (INV-E3-a).
- *Decision.* Three failure domains make 0.6 the right headroom (D4). Lending recovers the trough (D7).
- *What changes it.* A peak factor of 2.5 is E5 and unknown for Exa. Every 0.5 of peak factor moves ≈ 54 provisioned GPUs across both regions (64.8 × 0.5 ÷ 0.6).

**6.2 Why the heavy batch is small.**
- *Mechanism.* Batching raises MFU but serialises latency. At 14.6 ms per execution, the batch size times the service time must stay well inside 120 ms at p50 and the p99 budget.
- *Decision.* ≤ 2 executions per batch, so ≈ 29 ms of service (D4).
- *Lever.* FP8 would roughly halve service time (F14: 3,958 vs 1,979 sparse-TFLOPS ratio). It is a new runtime with a new certificate, adopted only on K1 parity (K4 lever).

**6.3 Why lending is safe.**
- *Mechanism.* Write batches on lent GPUs are bounded at ≈ 0.15 s. Reclaim removes the GPU from write leasing, not from a shared queue, so the read path never waits behind a write batch. It only lacks a GPU it has not yet reclaimed.
- *Invariant.* INV-E3-a is checked against observed demand every 10 s.
- *Decision.* D7, with a lent cap of ≤ 60% and a forecast buffer of 1.25.

**6.4 Why claims, not embeddings, decide the write pool.**
- *Mechanism.* Extraction does 4.6×10¹² FLOP per document against 1.6×10¹² for one embed pass at 1,333 tokens. Extraction also runs at a lower MFU (decode is memory-bound).
- *Consequence.* 10% of documents cost 1.6× the embedding line.
- *Decision.* D9's prefix cache and E2's claim-projection key (−20…−50%) are the two biggest write-path levers. A larger extractor scales linearly: 4B params gives +28% total cost (`13_B2` sensitivity).

**6.5 Migration as capacity planning.**
- *Mechanism.* Dual-write overhead accrues per day of the window ($28k/day), while the re-embed itself is fixed (181k GPU-h).
- *Decision.* Buy the window (D8): the largest reservable block, with the drain on notice. The model-change budget per year (≤ 2 migrations, G2 OQ 4) is ≈ $2.9M at block pricing proxies.

---

## 7. Trade-offs and alternatives (by mechanism; Exa labelled)

| Axis | Options | Mechanism difference | Our pick and why | Exa (labelled) |
|---|---|---|---|---|
| Pool topology | shared priority pool · isolated + lending · static fleets | batch collision and memory coupling vs idle capacity | isolated + lending (D1, D7) | **DISCLOSED** shared plane used at ingest and serving (04_A4 F8); pool layout **UNKNOWN** |
| Read batching | request-count · token budget · per-priority batches | tokens bound latency for mixed lengths | token budget per priority (D2, D4; F6) | highlights served per request < 100 ms (F3) |
| LLM batch engine | static · continuous + paged KV · disaggregated | iteration-level scheduling vs TTFT/TPOT goodput | continuous + chunked prefill + prefix cache (D9; F7–F9) | **UNKNOWN** |
| Batch executor | stream engine with warm actors · per-item serverless · cluster jobs | model reload cost; backpressure | warm model-resident actors leasing E2 descriptors (D6; F10) | **DISCLOSED** Ray Data actors keep models warm (exa-d, 04_A4 row 23); Flyte + KubeRay batch (F1) |
| Burst capacity | steady fleet · capacity blocks · spot · owned cluster | reservable ceiling, price certainty, interruption | block (≤ 2,048) + spot + lending (D8; F11, F12) | **DISCLOSED** owned 224 GPUs + "thousands of spot GPUs" burst (F1); "up to 4,000 GPUs" re-embed (04_A4 F8) |
| Highlights shape | per-passage scoring · cross-document single pass | 3.2 ms vs 130–210 ms GPU per request | per-passage at C0; long-context sub-pool only if H5 adopts (D4) | **DISCLOSED** per-request model (F3) and Dynamic Highlights (F3) |
| Regionality | cross-region calls · in-region only | +100 ms and residency breach vs duplicate fleets | in-region only (D5, D11) | **DISCLOSED** own GPUs in Stockholm, no silent fallback (F4) |
| Model selection | per-request adaptive (Clipper) · per-release model sets | flexibility vs replayable read sets | per-release model sets (D3; F15 contrast) | **UNKNOWN** |
| Accelerators | one class · several, certified | per-$ FLOPs vs numeric equivalence | several, gated on measured cost (D15; F14) | owns A100 + H200 (F1); Neuron forks E6 only (04_A4 row 58) |

---

## 8. Failure modes and drills

| Fault | Detect | Contain | Recover | Invariant |
|---|---|---|---|---|
| Heavy sub-pool overload at peak | queue-age p99; `DEADLINE_UNMEETABLE` rate | reject at dequeue; H4 light-only fallback with notice | autoscaler adds replicas; lent GPUs reclaimed | INV-8, INV-E3-a |
| Failure-domain loss (1 of 3) | replica health; in-rotation drop | utilisation 0.6 → 0.9; all lent GPUs reclaimed at once | re-provision in surviving domains | INV-E3-a |
| Runtime upgrade drifts numerics | certificate fails; canary fails | deployment never enters rotation | fix config (pooling or padding) or register a new space | INV-11, INV-E3-d |
| Silent GPU corruption | batch canary mismatch; norm drift per GPU | batch rejected, GPU quarantined | items re-leased; audit window re-checked | INV-E3-d, INV-2 |
| Poison document OOMs a batch | worker OOM | batch bisection isolates the row | `FAILED_TERMINAL(exhausted)` after retries | INV-16 |
| Write-pool outage (2 h) | `fresh-embed` RED; `l1i.derive` p99 | vector view lags; lexical publishes (`25_E2` D9) | drain backlog via `late` patches; C2 throttles discovery | INV-3 |
| Spot wave reclaims 1,000 burst GPUs | notice events | drain ≤ 60 s items | backfill resumes by `artifact_key`; switch waits | INV-12 |
| Capacity block expires at 85% | progress vs plan | A keeps serving | re-plan remainder onto lending, spot or a 1-day block | INV-6, INV-12 |
| Release activates before EU encoder is warm | P3 readiness check | activation refused | warm, certify, retry activation | INV-E3-c |
| Prefix-cache hit rate collapses | hit-rate alarm; GPU-h per extracted doc | none needed for correctness | pin a reproducible hash; re-certify the runtime | INV-6 |
| Lent GPU will not yield | reclaim > 2 s | hard kill; item re-leased | worker bug triaged; lent cap lowered | INV-E3-a |
| External LLM route violates ZDR | route eligibility check | refused before dispatch | policy fix (I4) | INV-10, INV-8 |

**Drill A (reclaim storm).** *Inject:* a 3× traffic step while 60% of H is lent. *Pass:* in-rotation capacity ≥ demand ÷ 0.6 within 2 s, and the heavy p99 stays within budget.

**Drill B (zombie runtime).** *Inject:* flip the padding side on one EMB host. *Pass:* the first batch's canary fails, nothing binds, and the host is quarantined.

**Drill C (migration under spot loss).** *Inject:* revoke 50% of burst capacity at hour 40. *Pass:* no duplicate bindings, the switch waits, and the impact plan re-prices.

---

## 9. Invariants upheld (and how)

| Invariant | How E3 upholds it |
|---|---|
| INV-2 | persisted stochastic outputs; certificates for numeric-equivalent outputs; canaries (D9, D13) |
| INV-4 | purges reach the query-embedding cache and salted KV prefix caches; ZDR forbids persistent payload caches (D9, D12; REQ-G2-18) |
| INV-5 | responses carry `model_digest` and `runtime_id`; bindings carry `runtime_cert_id` (D2) |
| INV-6 | every GPU-second has an owner; batch reservations via impact plans; pause at 1.5× (D12) |
| INV-7 | queue age is enqueue → lease; GPU ms is measured per call; lane metrics name the clocks (D10) |
| INV-8 | explicit refusal codes; no silent truncation outside space definitions; no silent model substitution (D2, D14) |
| INV-10 | in-region model calls only; route eligibility for external LLMs (D5, D11, D14) |
| INV-11 | `M` bound in the read set and served; query encoders match the views' spaces (D3) |
| INV-12 | deployment ≠ activation; model sets activate only through manifests (D3) |
| INV-16 | create-only candidates, idempotent usage records, lease-based re-execution (D6, D12) |
| INV-24 | E3 executes only what E2 emits; it never invents re-embeds (D6) |
| **INV-E3-a** (new) | **Read isolation:** every read sub-pool's in-rotation capacity is ≥ its floor and ≥ observed demand ÷ 0.6; write work on a read-owned GPU is never fresh and is evictable within one bounded batch (D1, D7) |
| **INV-E3-b** (new) | **No silent substitution:** a call executes exactly the named model digest, profile and certified runtime (or the named external route version), or it fails with a reason (D2, D14) |
| **INV-E3-c** (new) | **Bound model sets are served:** for every region and every `M` named by a release inside the hot window, each role has in-rotation capacity ≥ floor; pinned `M` have an archive deployment (D3) |
| **INV-E3-d** (new) | **Canary-verified outputs:** no write-batch output binds unless its batch canary passed on a certified runtime (D13) |

---

## 10. Evolution (v0 → design point)

| Stage | Served docs | Read | Write | Plane shape |
|---|---|---|---|---|
| **v0** | 5×10⁶ | 0.08 GPU busy | 0.38 GPU-h/day | **one GPU** (L40S-class g6e.xlarge, $1.861/h): Q, L, H and EMB co-resident in one server process; cross-model priority by a rate limiter (F5); write work at the lowest priority; same CT-016, registry, model sets and certificates |
| **Prior (10⁹)** | 10⁹ | 34 GPUs busy, 284 provisioned (peak 5×) | 111 GPU-h/day ≈ 4.6 GPUs | sub-pools on MIG slices where floors dominate (F14); a small reserved write floor (≈ 8 GPUs); lending covers all deferrable work; backfill (1,813 GPU-h) fits overnight on lent capacity |
| **Design point (10¹¹)** | 10¹¹ | 64.8 busy, 279 provisioned | 10,664 GPU-h/day (B2) → ≈ 540 provisioned | isolated pools, three failure domains, lending, capacity-block migrations, continuous-batching extraction |
| **Beyond (10¹²)** | 10× | QPS-driven, not corpus-driven (`13_B2` §6) | ≈ 10× | write pool and migrations scale linearly. A full re-embed is ≈ 1.8M GPU-h, which no block can buy in a week, so migrations become **continuous rolling re-derivation by tier**: T0 first, T2 over a quarter |

What does not change: one envelope, content-addressed models, model sets in the read set, certificates and canaries, lending as the only cross-pool movement.

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (2025-05-15): owned clusters of 80 A100s + 144 H200s embedding billions of pages; Flyte + KubeRay; priority classes preempt batch; "thousands of spot GPUs" burst (F1).
> - **DISCLOSED** (2026-04-22 / 2026-08-28): per-request, uncached highlights under 100 ms; Dynamic Highlights in one forward pass over all results (F3).
> - **DISCLOSED** (2026-11-13): EU inference, rerankers and highlights on own GPUs, same models, no fallback (F4).
> - **DISCLOSED** (event 2026-11-05): a dual-write re-embed on up to 4,000 GPUs (04_A4 F8).
> - **UNKNOWN:** serving pool layout, batching policies, lending, the source of burst capacity.

---

## Open questions

1. **Peak factor and diurnal shape** (`peak_factor` 2.5, E5). The read pool and the lendable estimate (≈ 114 GPUs) depend on the demand curve, which is unmeasured. *Hedge:* lending is policy-driven by observed demand, so a wrong forecast only changes how much is lent, never safety. K2 measures the curve.
2. **MFU per profile** (0.10 / 0.25 / 0.15) and **tokenisation throughput per vCPU** are unmeasured (RK-B2-4). *Hedge:* REQ-E3-20 measures docs/s/GPU in the bake-offs; the worksheet takes the measurements.
3. **Capacity-block pricing and the reservation posture** (q-candidate 1). Block prices are per offering and were not read. Owned vs committed vs on-demand base is an operator and K4 decision.
4. **Dynamic (cross-document) highlights** (q-candidate 2). Is a long-context highlights tier in scope (C1/C2), and at what price? At 0.13–0.21 GPU-s per request, universal use would need ≈ 1,530 read GPUs (§0). H5 decides adoption; E3 sizes the LC pool.
5. **Self-hosted LLMs for agentic products** (q-candidate 3). The default is external providers through the gateway (Q-30). Self-hosting at current token volume is 500–4,370 GPUs. K4/I4 decide per product. ZDR/EU tenants may force self-hosting if no eligible external route exists in-region.
6. **C3 EU embedding** for EU-pinned tenant-private corpora (Q-33) needs EU write capacity. The default is EU lent read capacity plus a small EU write floor. Unsized until C3 demand exists.
7. **Prompt-prefix length for claim extraction** (PROPOSED 400 tokens). F2 owns the prompt. The worksheet should add `ke_prompt_prefix_tokens` and `ke_prefix_cache_hit`.
8. **Reclaim and lent-cap parameters** (1 s soft, 2 s hard, ≤ 60% lent, 1.25 forecast buffer) are PROPOSED. K2 calibrates them with drill A.
9. **Upstream dependencies.** F2, H4, H5 and I4 notes do not exist yet. Profiles for `generate` (F2, I4), `score` (H4) and `highlight` (H5) are stated as E3's offer; X2 reconciles.
10. **The 256-instance limit** (F12) is read as an account-level ceiling across blocks as documented. Whether it can be raised by request was not read (UNKNOWN).

## Spec requirements emitted

1. **REQ-E3-01 (MUST)** Every model call (encode, score, highlight, classify, generate; interactive or batch; self-hosted or external) goes through CT-016 with a profile id, a model digest or route version, and an ExecContext or BatchContext. *Acceptance:* a static check finds no model invocation outside the gateway client; an integration test calls each task type.
2. **REQ-E3-02 (MUST)** The gateway maps criticality to priority levels and remaining deadline to a per-request queue timeout. It rejects at dequeue with `DEADLINE_UNMEETABLE` when the remaining time is below the profile's expected service time, and returns `OVERLOADED_DONT_RETRY` at saturation. It never retries internally. *Acceptance:* a load test at 1.5× sub-pool capacity shows zero computed calls past their deadline and zero internal retries.
3. **REQ-E3-03 (MUST)** A call executes exactly the named model digest on a certified runtime, or fails with `MODEL_NOT_SERVED_IN_REGION` or `UNCERTIFIED_RUNTIME`. No call is served by a substitute model (INV-E3-b). *Acceptance:* removing a model's deployment makes its calls fail with the code; no response ever carries a different `model_digest` from the request.
4. **REQ-E3-04 (MUST)** Batches are formed per priority level; lower levels only fill spare token budget. *Acceptance:* a mixed-criticality test shows no `INTERACTIVE` call delayed by a `JOB` or `BATCH` call beyond one batch window.
5. **REQ-E3-05 (MUST)** Model artifacts are content-addressed (`model_id`), licence-gated at registration, mirrored per region before deployment, and resolved only from the regional mirror. *Acceptance:* a registry audit; a runtime with external network access denied starts and serves.
6. **REQ-E3-06 (MUST)** `runtime_id` covers engine and version, kernels, dtype, hardware class, driver, pooling and padding configuration. Any change creates a new runtime and expires its certificates. *Acceptance:* a perturbation test per component yields a new `runtime_id` and an uncertified state.
7. **REQ-E3-07 (MUST)** Release manifests name one `model_set_id` (CT-E3-4). The read path binds it in `M`, and every model call on a request uses only roles of its bound `M`. *Acceptance:* trace audit across hedges and partial retries; a mid-request model-set change has no effect on in-flight requests.
8. **REQ-E3-08 (MUST)** G5 activates a manifest in region r only if CT-E3-5 reports its `M` `servable ∧ floor_met` in r. A model set leaves in-rotation capacity only after the newest manifest naming it is older than 2× the hot window. Pinned model sets keep an archive deployment for the pin retention. *Acceptance:* activation with a cold EU encoder is refused; a pinned replay after 6 days succeeds without a latency SLO.
9. **REQ-E3-09 (MUST)** Each read sub-pool (Q, H, L; LC if adopted) is a separate deployment spread evenly over three failure domains per region. It is provisioned at `max(floor, ⌈busy × peak × share ÷ 0.6⌉)`, rounded to the domain count. *Acceptance:* the capacity worksheet reproduces 234 + 45 at the design point; a failure-domain-loss drill keeps utilisation ≤ 0.9.
10. **REQ-E3-10 (MUST)** No write work runs on a read GPU while it is in rotation. Lent GPUs run only `repair`, `backfill` or `shadow` classes, with batches capped at 32,768 tokens. Reclaim completes within 1 s soft and 2 s hard (INV-E3-a). *Acceptance:* drill A passes; a fresh-class item is never observed on a lent GPU.
11. **REQ-E3-11 (MUST)** Model calls are served only in the request's region. Pinned tenants never fall back cross-region, and unpinned failover is request-level at the gateway shell. *Acceptance:* the EU-encoder-down test refuses pinned requests and serves lexical contingencies with notices.
12. **REQ-E3-12 (MUST)** Write-pool classes are scheduled in the order `fresh-embed` > `fresh-extract` > `meta` > `dual-write` > `repair` > `backfill` > `shadow`. Fresh classes have reserved shares, and preemption between classes happens only at work-item boundaries. *Acceptance:* a backfill launched at full scale leaves `fresh-embed` queue age p50 within `bud_l1_embed`.
13. **REQ-E3-13 (MUST)** Batch work items are sized to finish within 60 s on one GPU of the target class. Leases expire at 2× expected duration. Drain on spot notice, block end or cluster preemption stops leasing and completes or abandons the current item. *Acceptance:* a spot-notice injection loses ≤ 1 item per instance and produces no duplicate bindings.
14. **REQ-E3-14 (MUST)** Batch outputs are written by stable row id regardless of internal batch order, and include `runtime_cert_id` and a canary result (CT-E3-6). *Acceptance:* a length-sorted batch binds correctly (REQ-E2-11); a missing canary field rejects the candidate.
15. **REQ-E3-15 (MUST)** Every write batch carries a canary row. A canary deviation beyond tolerance rejects the batch, and two failures in 10 min (or an uncorrectable device fault) quarantine the GPU. Read replicas probe every 60 s and before entering rotation (INV-E3-d). *Acceptance:* drill B.
16. **REQ-E3-16 (MUST)** Pools publish CT-E3-7 every ≤ 10 s. The E2 planner throttles lower classes first, and C2 reduces discovery, then T2, then T1 refresh admission on sustained RED of a fresh class. Accepted observations are never dropped. *Acceptance:* a 2 h write-pool outage drill shows C2 admission reduced and zero dropped observations.
17. **REQ-E3-17 (MUST)** `generate` batch profiles use continuous batching, chunked prefill, prefix caching with a cryptographic, reproducible block hash, and structured output. KV-preemption rate, prefix-hit rate and achieved MFU are exported per profile. *Acceptance:* the K2 metric catalogue lint; a 0% prefix-hit alarm test.
18. **REQ-E3-18 (MUST)** Shared LLM pools salt KV prefix caches per tenant and compliance profile. Purge and ZDR rules apply to query-embedding and prefix caches. *Acceptance:* a cross-tenant cache-hit test finds zero hits; the purge test drops salted entries.
19. **REQ-E3-19 (MUST)** Every GPU-second is recorded in an idempotent usage record (CT-E3-8) against an owner. Batch work debits an impact-plan or crawl-class reservation and pauses at 1.5× plan. *Acceptance:* the usage sum per owner reconciles with device-time telemetry within 2% daily; an over-budget backfill pauses.
20. **REQ-E3-20 (MUST)** The bake-offs (G2 D11, H4, F2) measure docs/s/GPU (or pairs/s, tokens/s) per profile and hardware class. They feed `mfu_*` and per-stage costs into the worksheet before any profile's design-point sizing is ratified. *Acceptance:* measured values are present in `assumptions.csv` with E-class E4/E5-measured.
21. **REQ-E3-21 (SHOULD)** K2 exposes per sub-pool and class: queue age, in-rotation, lent, reclaim latency, GPU and CPU-stage utilisation, brownout rate, canary failures, and preemption and prefix-hit rates. *Acceptance:* the metric-catalogue lint.
22. **REQ-E3-22 (MUST)** Migrations above a threshold (PROPOSED > 10⁴ GPU-h) carry a capacity plan in the impact plan: block size and dates (≤ 2,048 GPUs per the documented ceiling), spot top-up, lending, drain deadlines, and dual-write cost per day. *Acceptance:* the impact-plan schema check; a migration rehearsal at prior scale.
23. **REQ-E3-23 (MUST)** External LLM routes name an exact provider model version and carry ZDR and region eligibility. An ineligible route fails before dispatch, never re-routes silently, and runs daily K1 canary prompts. *Acceptance:* a ZDR tenant's call to an ineligible route is refused; canary drift raises an alarm.
24. **REQ-E3-24 (SHOULD)** A second hardware class enters a profile only with its own certificate and a bake-off showing lower $ per 10⁶ outputs at equal K1 quality. *Acceptance:* bake-off report attached to the profile change.
25. **REQ-E3-25 (MUST)** v0 implements the same CT-016, registry, model sets, certificates, canaries and usage records on a single GPU, with cross-model priority. *Acceptance:* the X4 v0 stage passes REQ-E3-01, -03, -07, -14, -15 and -19.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- Meet the Exacluster (Exa blog) · first-party post · exa.ai · E1 · 2025-05-15 · 2026-11-29T23:51:06Z · https://exa.ai/blog/meet-the-exacluster · read (re-fetch of 04_A4 row 12)
- Scaling our highlights server (Exa blog) · first-party post · exa.ai · E1 · 2024-02-21 · 2026-11-29T23:51:19Z · https://exa.ai/blog/scaling-our-highlights-server · read (re-fetch)
- Exa Highlights: Quality, Token-Efficient Search · first-party post · exa.ai · E1 · 2026-04-22 · 2026-11-29T23:51:19Z · https://exa.ai/blog/highlights-for-agents · read
- Dynamic Highlights · first-party post · exa.ai · E1 · 2026-08-28 · 2026-11-29T23:51:19Z · https://exa.ai/blog/dynamic-highlights · read
- Exa Search, now in the EU · first-party post · exa.ai · E1 · 2026-11-13 · 2026-11-29T23:51:06Z · https://exa.ai/blog/eu-data-residency · read (re-fetch)
- The world's fastest search API · first-party post · exa.ai · E1 · 2025-07-29 · 2026-11-29T23:51:19Z · https://exa.ai/blog/fastest-search-api · read (context only; not cited for a claim)
- Exa research index page (fetched at /blog/sota-reranking) · first-party listing · exa.ai · E1 · — · 2026-11-29T23:51:19Z · https://exa.ai/blog/sota-reranking · read (listing only; no reranking post content was returned)
- Triton dynamic batcher · OSS docs · inference serving · E4 · — · 2026-11-29T23:51:06Z · https://raw.githubusercontent.com/triton-inference-server/server/main/docs/user_guide/batcher.md · read
- Triton rate limiter · OSS docs · inference serving · E4 · — · 2026-11-29T23:51:06Z · https://raw.githubusercontent.com/triton-inference-server/server/main/docs/user_guide/rate_limiter.md · read
- Triton model configuration (instance groups) · OSS docs · inference serving · E4 · — · 2026-11-29T23:51:06Z · https://raw.githubusercontent.com/triton-inference-server/server/main/docs/user_guide/model_configuration.md · read
- text-embeddings-inference README · OSS docs · inference serving · E4 · — · 2026-11-29T23:51:06Z · https://raw.githubusercontent.com/huggingface/text-embeddings-inference/main/README.md · read
- Orca (OSDI '22) · paper abstract · LLM serving · E4 · 2022 · 2026-11-29T23:51:06Z · https://www.usenix.org/conference/osdi22/presentation/yu · read (abstract)
- vLLM / PagedAttention · paper abstract · LLM serving · E4 · 2023-09-12 · 2026-11-29T23:51:06Z · http://export.arxiv.org/api/query?id_list=2309.06180 · read (abstract)
- Sarathi-Serve · paper abstract · LLM serving · E4 · 2024-03-04 · 2026-11-29T23:51:06Z · http://export.arxiv.org/api/query?id_list=2403.02310 · read (abstract)
- DistServe · paper abstract · LLM serving · E4 · 2024-01-18 · 2026-11-29T23:51:06Z · http://export.arxiv.org/api/query?id_list=2401.09670 · read (abstract)
- Clipper · paper abstract · prediction serving · E4 · 2016-12-09 · 2026-11-29T23:51:06Z · http://export.arxiv.org/api/query?id_list=1612.03079 · read (abstract)
- vLLM optimization and tuning · OSS docs · LLM serving · E4 · — · 2026-11-29T23:51:19Z · https://raw.githubusercontent.com/vllm-project/vllm/main/docs/configuration/optimization.md · read
- vLLM automatic prefix caching · OSS docs · LLM serving · E4 · — · 2026-11-29T23:51:19Z · https://raw.githubusercontent.com/vllm-project/vllm/main/docs/design/prefix_caching.md · read
- Ray Data batch inference · OSS docs · batch compute · E4 · — · 2026-11-29T23:51:06Z · https://docs.ray.io/en/latest/data/batch_inference.html · read
- Ray Serve autoscaling guide · OSS docs · serving · E4 · — · 2026-11-29T23:51:06Z · https://docs.ray.io/en/latest/serve/autoscaling-guide.html · read
- EC2 Spot interruption notices · cloud docs · capacity · E4 · — · 2026-11-29T23:51:06Z · https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-instance-termination-notices.html · read
- Spot Instance Advisor data · published data · capacity · E4 · Last-Modified 2026-03-20 · 2026-11-29T23:52:53Z · https://spot-bid-advisor.s3.amazonaws.com/spot-advisor-data.json · read
- Public spot price feed · published data · capacity · E4 · Last-Modified 2024-05-13 · 2026-11-29T23:52:53Z · https://website.spot.ec2.aws.a2z.com/spot.js · read; **stale, not used for prices**
- Capacity Blocks for ML · cloud docs · capacity · E4 · — · 2026-11-29T23:51:06Z · https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-capacity-blocks.html · read
- How Capacity Blocks work · cloud docs · capacity · E4 · — · 2026-11-29T23:52:35Z · https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/capacity-blocks-how.html · read
- Kubernetes pod priority and preemption · OSS docs · scheduling · E4 · — · 2026-11-29T23:51:06Z · https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/ · read
- NVIDIA H100 · vendor spec · hardware · E4 · — · 2026-11-29T23:51:19Z · https://www.nvidia.com/en-us/data-center/h100/ · read
- NVIDIA L40S · vendor spec · hardware · E4 · — · 2026-11-29T23:51:06Z · https://www.nvidia.com/en-us/data-center/l40s/ · read
- NVIDIA MIG user guide · vendor docs · hardware · E4 · — · 2026-11-29T23:51:06Z · https://docs.nvidia.com/datacenter/tesla/mig-user-guide/index.html · **INACCESSIBLE** (JavaScript shell, 177 words of navigation)

### Claims (load-bearing; provisional ids)

- CL-E3-1 · Exa runs owned A100 (80) and H200 (144) clusters for embedding and training, with Kubernetes priority-class preemption and spot burst · E1 · model plane · 2025-05-15 · VERIFIED · Exacluster post
- CL-E3-2 · Exa's EU region runs inference, rerankers and highlights on own GPUs with the same models and no silent fallback · E1 · model plane · 2026-11-13 · VERIFIED · EU post
- CL-E3-3 · Exa's Dynamic Highlights runs one forward pass over concatenated results · E1 · read path · 2026-08-28 · VERIFIED · Dynamic Highlights post
- CL-E3-4 · Capacity Blocks allow ≤ 64 instances per block and ≤ 256 across blocks, durations 1–14 days or multiples of 7 to 182, terminate 30 min before end · E4 · capacity · — · VERIFIED · AWS docs
- CL-E3-5 · Spot interruption notice is 2 minutes; p5.48xlarge interruption band "<5%" with 57% savings (us-east-1, data dated 2026-03-20) · E4 · capacity · 2026-03-20 · VERIFIED · AWS docs + advisor data
- CL-E3-6 · Prefix caching keys KV blocks by a hash over block tokens and prefix, supports per-tenant salts, and doesn't change outputs · E4 · LLM serving · — · VERIFIED · vLLM docs
- CL-E3-7 · Chunked prefill prioritises decodes; prefill/decode disaggregation improves SLO-bound goodput up to 7.4× · E4 · LLM serving · 2024 · VERIFIED · vLLM docs, DistServe
- CL-E3-8 · Read pool: 64.8 GPUs busy, 279 provisioned (234 + 45) with three failure domains · E5 · model plane · — · derived · this note D4
- CL-E3-9 · ≈ 114 primary read GPUs are lendable at mean load (≈ 2,740 GPU-h/day) · E5 · model plane · — · derived (forecast buffer PROPOSED) · D7
- CL-E3-10 · Embedding ≈ 156 docs/s/GPU; extraction ≈ 32 docs/s/GPU; $12.3 / $59.2 per 10⁶ docs · E5 · model plane · — · derived · §0
- CL-E3-11 · A 400-token uncached extraction prefix adds ≈ 1,718 GPU-h/day · E5 · KE extraction · — · derived · D9
- CL-E3-12 · A 2,048-GPU, 4-day block re-embeds the corpus in 88.5 h for ≈ $1.46M including dual-write, vs ≈ $1.66M on 512 GPUs · E5 · migrations · — · derived (list-price proxy) · D8

### Glossary

- **Read pool / write pool / burst / archive**: the plane's capacity families (D1).
- **Sub-pool (Q, H, L, LC; EMB, EXT, CLS, BF)**: per-profile deployments inside a pool.
- **Lending**: the temporary assignment of an idle read GPU to an evictable write class, reclaimed within one bounded batch (D7).
- **Model set (`M`)**: the content-addressed set of model roles a release names and a read set binds (CT-E3-4).
- **Serving profile**: a model plus its task, template, truncation, batching and engine class (CT-E3-2).
- **Runtime descriptor**: the hash of everything below the weights that can change numerics (CT-E3-3).
- **Canary row**: a fixed probe input inside every write batch whose output must match its certified value (D13).
- **Pool pressure**: the age-based backpressure signal (CT-E3-7).

### Contracts

- **CT-016 Model gateway**: owner E3 (was unassigned, Q-38 C5); status candidate → proposed; semantics per §2 (typed profiles; deadline/criticality admission; refusal codes; no substitution).
- CT-E3-1 Model registry entry · E3 → G2, H4, H5, F2, D1–D3, E2, K1, K3 · content-addressed, licence-gated, mirrored.
- CT-E3-2 Serving profile · E3 → callers, K4.
- CT-E3-3 Runtime descriptor · E3 → G2 certificates, E2 bindings, K1.
- CT-E3-4 Model set (`M`) · E3 registry (+ G2/H4/H5 choices) → G5 manifest, H2 read set, K1.
- CT-E3-5 Regional readiness report · E3 → G5 P3, H2, K2.
- CT-E3-6 Batch execution contract · E3 workers ↔ E2 (CT-E2-2 → CT-E2-3 with `runtime_cert_id`, canary).
- CT-E3-7 Pool pressure · E3 → E2 planner, C2 scheduler, K2.
- CT-E3-8 GPU usage record · E3 → I4 ledger, K4, K2.
- Consumed changes: CT-066 gains a `model_set_id` (replacing a free-form `models` field); CT-H2-1 criticality vocabulary confirmed.

### Invariants

- **INV-E3-a** (read isolation), **INV-E3-b** (no silent model substitution), **INV-E3-c** (bound model sets are served in region), **INV-E3-d** (canary-verified batch outputs): proposed for X2.
- INV-6 confirmed for "model inference at ingest or serve" (D12). INV-10 refined: model calls never cross regions (D5). INV-4 refined: removal reaches KV prefix caches (F9, D9).

### Conflicts

- CF-E3-1 · `backfill_fleet_a` = 4,000 (B2, from Exa E1) vs the documented reservable ceiling of 2,048 via Capacity Blocks (F12) · resolution: keep 4,000 as lens only; plan with 2,048 (D8).
- CF-E3-2 · B2 sizes highlights with the per-passage light model; Exa's newer Dynamic Highlights is a single long-context pass with 40–67× the GPU per request (F3) · resolution: H5 chooses; E3 offers an LC sub-pool at C1.

### Open questions

- OQ-E3-1 · peak factor and diurnal curve (K2) · OQ-E3-2 · measured MFU and tokenisation throughput (bake-offs) · OQ-E3-3 · reservation posture and block pricing (operator, K4) · OQ-E3-4 · dynamic highlights tier (H5, B1) · OQ-E3-5 · self-hosted LLM per product (I4, K4) · OQ-E3-6 · C3 EU embedding capacity · OQ-E3-7 · extraction prompt prefix (F2).

### Risks

- RK-E3-1 · Lending forecast misses cause reclaim latency on the read path · mitigated by the 1.25 buffer, the lent cap and the reactive triggers (D7).
- RK-E3-2 · Burst capacity at 10³ GPUs may be unavailable when a migration is planned · mitigated by block reservation ≤ 8 weeks ahead and resumable backfills (D8).
- RK-E3-3 · Prefix-cache regressions inflate the largest GPU line silently · mitigated by the hit-rate alarm (D9).
- RK-E3-4 · Unmeasured MFU (0.10–0.25) off by ~2× moves read and write GPU counts proportionally (inherits RK-B2-4).

### Design inputs (worksheet deltas via REQ-B2-02 / REQ-B2-16)

- DI-E3-1 · `read_gpus_*`: per-sub-pool rounding with three failure domains and 52-token queries → 234 + 45 = 279 (from 229 + 41) → B2/K4.
- DI-E3-2 · new `write_gpus_provisioned` ≈ 540 (fresh at peak; E2 gating gives 388–479), distinct from `write_gpus_continuous` 444 → B2/K4.
- DI-E3-3 · new `lendable_read_gpus` ≈ 114 (forecast buffer 1.25) → K4 (offsets repair, shadow and backfill purchases).
- DI-E3-4 · new `ke_prompt_prefix_tokens` (PROPOSED 400) and `ke_prefix_cache_hit` (PROPOSED 0.95) → B2/F2.
- DI-E3-5 · `backfill_fleet_block` = 2,048 with a 96 h booking; keep `backfill_fleet_a` as lens → B2/K4.
- DI-E3-6 · new `spot_savings_p5` = 0.57 (dated 2026-03-20; planning value) → K4.
- DI-E3-7 · LC (long-context highlights) sub-pool sizing: 0.13–0.21 GPU-s per request → H5.
- DI-E3-8 · H4 fallback contract on `OVERLOADED_DONT_RETRY` / `DEADLINE_UNMEETABLE` (light-only with notice) → H4.
- DI-E3-9 · G5 P3 consumes CT-E3-5 readiness → G5.
- DI-E3-10 · C2 consumes CT-E3-7 pressure (discovery throttled first) → C2.
