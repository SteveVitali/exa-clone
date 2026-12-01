# 55_K4 — Cost model: price book, unit economics and where optimisation pays

**Stream:** K (cross-cutting)
**Ledger rows covered:** K4. It also answers the K4 items handed over by B2 (REQ-B2-15, OQ-B2-6 in part, RK-B2-1 / RK-031, RK-035), E3 (OQ-143, OQ-145, X-3 / DI-249), E2 (OQ-136, CF-092), I2 (OQ-269), I3 (OQ-280, RK-175), I4 (OQ-288, CF-144), J1 (OQ-304), Y8 (X-13 read-pool repricing) and Y9 (X-14 price placeholders). It tests theses T3 and T9.
**Researched:** 2026-11-30 (sources fetched 2026-11-30T04:03:50Z–04:05:02Z; written from 2026-11-30T04:14:54Z)
**Author:** claude-opus-5-5 (W3 row worker, common brief v3, effort high)
**Depends on notes:** 13_B2 + `docs/design/capacity/` (`assumptions.csv`, `capacity.py`, `capacity_output.md`; worksheet ids cited throughout), 19_C5 (N1, N2, N10–N14, N24), 26_E3 (§0, D4, D6–D9, D14), 45_I4 (§1, F7–F9, CT-I4-8); also read: Y2 (§4.2, §6), Y3 §6, Y5 §6, Y6 §6.8, Y8 §6 (X-12, X-13, CF-131), Y9 §6 and §9.4 (X-3, X-14, X-15), Y10 §6.4, the ledger theses (§0) and rulings Q-23, Q-30, Q-34, HD-12, and the registers (open questions, conflicts, risks, invariants).
**Confidence overall:** **medium.** The prices are fresh and come from two or more source families for every class of resource (Exa's own docs, two LLM providers, a cloud provider plus a price aggregator, two GPU clouds). The arithmetic reuses the B2 worksheet exactly. The usage shapes (output share, cache share, commitment mix, model-class routing) are PROPOSED E5 assumptions that K2 and K1 must measure. Exa's own costs are UNKNOWN. Every comparison with Exa's list prices is an upper bound on revenue, not a claim about Exa's margin.

> **Labels.** DOCUMENTED (E2) · DISCLOSED (E1, dated) · INFERRED · PROPOSED (ours) · UNKNOWN. Provisional ids introduced here: `F1…F8`, `D1…D9`, `DD1…DD7`, `CT-K4-1…4`, `INV-K4-a…d`, `REQ-K4-01…24`. The coordinator assigns final ids at fold. Facts about prices are as of 2026-11-30 and change often (§9 FM-1).

---

## Verdict

1. **Two numbers set the cost of the design point. At list prices, infrastructure is ≈ $8.7M/month. Model-class routing then sets the LLM bill anywhere between $2.1M and $41M/month.** The B2 worksheet's $8.25M (`cost_total_ex_llm`) reconciles to ≈ $8.68M once the stream deltas are applied (§1.4). The 8.0×10¹¹ LLM tokens/day (`llm_tokens_per_day`) cost **$2.54M/month on the price-feasible routing (D3)**: small-class models for every synchronous product, self-hosted lanes for Websets verification, and a frontier share only inside metered Agent runs. The same tokens cost $5.4M with a "premium" mid-class share in Answer and deep, $41.5M on mid-class models and $82.9M on frontier models. **Model class is the largest single cost lever in the system, ahead of any architectural choice.**
2. **Commitments halve the infrastructure bill.** Floor-sized fleets go on 3-year commitments and interruptible work goes on spot (D2). Effective multipliers are 0.43–0.46 for 3-year terms and 0.26–0.54 for spot (F3, F4). On the B2 basis, list $8.25M → **$4.13M committed (×0.50)**. Under committed prices, **LLM tokens become the largest single line (≈ 38% of $6.7M)**, even on all-small routing.
3. **Unit costs (design point, list, fully loaded; D4 three-layer method).** Per 10³ requests: `lite` **$0.34** · `auto` **$0.49** · `deep-lite` **$4.35** · `deep` **$13.0** · Answer **$1.09** · Contents **$0.29 per 10³ pages** · Monitor runs **$0.79**. Exa's list prices are $4 / $7 / $12 / $12 / $5 / $1 / $2 (F1). Margins at list are **91% / 93% / 64% / −8% / 78% / 71% / 61%**. **`deep` is the only product under water**: 15 full-cascade executions plus 60k tokens. Pool-then-rerank (CF-131, DI-337) and a ≤ 50k small-class token cap make it positive (DD3).
4. **Per 10⁶ pages (list → committed):**
   - fetched: $0.32 per 10⁶ attempts (≈ $0.40 per 10⁶ successes) → ≈ $0.14;
   - stored as history: $1.78 per 10⁶ payload rows over 180 days;
   - parsed and classified: $0.62–0.81;
   - rendered: **$37 (B2) / $26 (C5 measured)** → $12;
   - embedded: **$15.7** → $6.8;
   - claim-extracted: **$59** → $26;
   - all-in: **≈ $17 per 10⁶ processed pages**.

   Rendering is ≈ 115× a fetch attempt. Extraction is ≈ 3.8× an embedding.
5. **Storage $/TB-month (usable):**
   - serving RAM **$8,031** ($3,643 on a 3-year term);
   - serving NVMe **$382** ($177);
   - express object storage **$110**;
   - standard object storage **$21**;
   - cold instant-access storage **$4**.

   RAM : NVMe : standard : cold ≈ 2,000 : 95 : 5 : 1. **One T0 doc costs ≈ 38× one T2 doc per month** ($0.90 vs $0.023 per 10³ doc-months, serving + refresh). D3's tier plan is therefore a cost instrument as much as a quality one (D7).
6. **LLM cost per unit (list, price-feasible routing):**
   - Answer: **$0.0006** (small class; $0.012 on mid class);
   - Agent run, mean: **$0.137 LLM, $0.16 all-in**; ultra mean ≈ $3.6;
   - Websets item: **$0.0013 at acceptance 0.22, $0.003 at 0.1, ≈ $0.096 at 0.003** on I3's PROPOSED cascade (≈ $0.028 on its target cascade).

   On the hard example (≈ 6,000 candidates → 19 matches) Exa's documented retail is ≈ $0.835 per search (F2). Our cost is $1.5–1.7 on the PROPOSED cascade and $0.52–0.57 on the target cascade (RK-175 stands until Stage 0 coverage is measured).
7. **The self-hosting decision (CF-144) is about capacity and utilisation, not price, at today's small-model prices.** Small-class tokens list at $0.10 input / $0.01 cache read / $0.50 output at two providers (F5). That is 10× below the $1/MTok basis of I4's comparison. The Websets verification lane costs ≈ $361k/month external, ≈ $378k self-hosted at list GPU prices and ≈ $163k self-hosted on 3-year GPUs at job-level utilisation 0.8. Self-hosting interactive loops loses: deep and deep-lite would cost ≈ $1.69M self-hosted at interactive utilisation 0.24 vs $1.14M external. **Self-host flat load on committed GPUs; buy bursty interactive load** (D3).
8. **T9 is only partly confirmed.** Rendering, ingest-time inference and agentic LLM calls are ≈ 39% of list COGS (≈ 54% counting all LLM tokens). At list prices with D3 routing (total ≈ $10.8M), the lines are:
   - serving index 21%;
   - LLM 24%, of which synchronous Answer, deep and summaries ≈ 65% and agentic jobs ≈ 35%;
   - ingest-time inference (embed + extract) 21%;
   - read GPUs 13%;
   - render 10%;
   - KE query 5%.

   Serving search is cheap **per request** ($0.09–0.22 per 10³ executions, marginal). Its **fixed RAM fleet is the largest infrastructure line**, though. Design effort therefore pays in four places, in this order: model-class routing; RAM bytes per served doc (T0 share, vectors per doc, code bits); extraction model and fraction; render decisions. Storage, replication, KV and the content-store class are each ≤ 4% and deliberately get no new complexity (DD7).
9. **T3 is confirmed.** Refreshing every served doc daily would cost **≈ $54.7M/month (6.6×)** against the tiered portfolio's $8.25M.
10. **Unit economics at list revenue are fixed-cost economics.** The design-point mix at Exa's list prices yields ≤ $71.5M/month (an upper bound; enterprise discounts are UNKNOWN). Gross margin is then ≈ 85% (list infrastructure) to ≈ 91% (committed). Corpus maintenance is ≈ $6.0M/month whatever the traffic, so break-even is ≈ 360 mean req/s at list infrastructure (≈ 200 committed). That is about half of Exa's disclosed ≈ 770 req/s (CL-042). **Volume, not per-request margin, decides viability** (DD6).

---

## 0. Requirements

### 0.1 Problem, contract and scope

K4 owes the spec a **cost model that can change a decision**:
- a priced version of the B2 worksheet, with list prices replaced by the prices we would actually pay (REQ-B2-15);
- the LLM tokens priced on the Q-30 stance;
- unit costs per product, per pipeline stage and per storage tier;
- a sanity check against Exa's public price book;
- a ranked list of the levers worth design complexity (T9).

It also owes **a versioned price book** (CT-K4-1), which the budget ledgers (INV-6), effort profiles (I2), cascade economics (I3), impact plans (E2) and the render shadow price (C5) consume.

**Out of scope:** customer pricing and the rate card (J1 owns billing; K4 provides COGS only, INV-K4-a); people, office and support costs; data-licensing fees for vendor feeds (UNKNOWN, OQ-K4-5); tax.

### 0.2 Functional requirements (prioritised)

1. **FR1** Price every `cost_*` line and every `tok_*` line of the worksheet at list *and* at the committed portfolio, keeping the worksheet ids.
2. **FR2** Publish unit costs:
   - $ per 10³ requests and per 10³ executions by search type and value tier;
   - $ per 10⁶ pages per stage (fetch, render, parse, embed, extract, store);
   - $ per TB-month per storage tier;
   - $ per Answer, Agent run, Websets candidate and Websets item, and Monitor run.
3. **FR3** A unit-economics check against Exa's documented prices, with margins and a break-even volume.
4. **FR4** A ranked lever table: $/month at stake per assumption change, plus "deliberately not" items.
5. **FR5** A versioned price book, and a COGS roll-up that reconciles attributed usage (CT-E3-8, CT-I4-8, CT-C5-06, CT-C4-06) to the cloud and provider invoices.

### 0.3 Non-functional requirements (each → deep dive · drill · metric)

| NFR | Target | Deep dive | Drill | Metric |
|---|---|---|---|---|
| Attribution completeness | ≥ 99.9% of monthly cloud + provider dollars mapped to (product, owner, resource class) | DD1, D8 | FM-6 | `cogs_unattributed_ratio` |
| Price freshness | every provider rate re-read ≤ 7 days; every cloud rate ≤ 30 days; a change > 5% opens a new price-book version | D1 | FM-1 | `price_book_age_days`, `price_delta_max` |
| Forward-only repricing | in-flight reservations settle under the price version they were made with | D1 | FM-1 | `settle_version_mismatch` = 0 |
| Cap safety | no fixed-price product's p50 COGS exceeds 0.4 × list price, or its p99 exceeds 0.6 × (ρ, D5) | DD3, DD5 | FM-2 | `cogs_over_ceiling_rate` |
| Reproducibility | every published unit cost is recomputable from the worksheet version + price-book version | D4 | — | CI check |

---

## 1. Numbers (design point Q-23; worksheet ids from `13_B2`; K4 derivations E5)

### 1.1 What the worksheet already says (B2, list, us-east-1, 730 h)

| Quantity | Value | Worksheet id |
|---|---|---|
| Infrastructure excl. LLM | **$8.25M/month**; $0.785 per 10³ external requests | `cost_total_ex_llm`, `cost_per_1k_requests` |
| Ranked lines | index fleet $2.29M · claim-extraction GPUs $1.38M · read GPUs $1.36M · render $1.04M · embedding GPUs $0.85M · KE query $0.56M · history $0.33M · CPU fleets $0.26M · KV $0.10M · content $0.07M · replication $7k · other storage $5k | `cost_*` |
| LLM tokens | 8.00×10¹¹/day = 9.26×10⁶ tok/s (Answer 1.04M · schema 0.45M · deep-lite 2.40M · deep 2.40M · Agent 0.50M · Websets 2.00M · Monitors 0.07M · summaries 0.40M) | `tok_*`, `llm_tokens_per_day` |
| Volumes | 4,000 req/s mean (10,000 peak); 4,176 retrieval executions/s; 4,000 Contents URLs/s; 7.64×10⁹ successful fetches/day; 9.17×10⁸ renders/day; 1.79×10⁹ docs embedded/day; 7.64×10⁸ docs extracted/day | `ext_req_per_s`, `exec_total`, `contents_urls_per_s`, `success_per_day`, `rendered_per_day`, `docs_embedded_per_day`, `ke_docs_per_day` |
| GPU price basis | $6.88 per H100-hour (p5.48xlarge on-demand ÷ 8) | `gpu_usd_h` |

### 1.2 The K4 price book v1 (2026-11-30; every rate read in this row, §2)

**Compute: effective multiplier against on-demand list** (us-east-1, Linux; aggregator default purchase option, F3; AWS block page, F4):

| Class (worksheet node) | 1-year | 3-year | Spot | Other |
|---|---|---|---|---|
| CPU (`cpu_node`, c7i.48xlarge $8.568/h) | 0.662 | **0.440** | **0.287** | — |
| RAM (`ram_node`, r7i.48xlarge $12.701/h) | 0.662 | **0.454** | 0.353 | — |
| NVMe (`ssd_node`, i4i.32xlarge $10.982/h) | 0.649 | **0.463** | 0.256 | — |
| GPU (`gpu_usd_h`, p5.48xlarge $55.04/h = $6.88/GPU-h) | not listed | **0.432** ($2.97/GPU-h) | **0.541** ($3.72) | Capacity Block **$5.970/GPU-h** (0.868) |
| GPU market cross-check (F6) | Lambda on-demand $4.59/GPU-h (8×) · Lambda clusters $5.54–6.16 (2 weeks–1 year) · Together on-demand $5.49, clusters $3.45 (91+ days), preemptible $2.00 | | | |

**Commitment portfolio (PROPOSED, D2):**

| Fleet | Commitment mix | Effective multiplier |
|---|---|---|
| index fleet | 70% 3-year + 30% 1-year | 0.518 |
| KE query fleet | same | 0.516 |
| KV fleet | same | 0.518 |
| read GPUs | 80% 3-year + 20% on-demand | 0.546 |
| write GPUs (embed, extract) | 80% 3-year + 20% spot | 0.454 |
| render fleet | 30% 3-year + 70% spot | 0.333 |
| fetch + processing + gateway | 50% 3-year + 50% spot | 0.364 |
| storage, transfer | list | 1.0 |

**LLM classes (USD per 10⁶ tokens; F5, F7, F8):**

| Class | Uncached input | Cache read | Output | Read at | Batch | EU / US-only residency |
|---|---|---|---|---|---|---|
| **S** small external | 0.10 | 0.01 | 0.50 | Claude Haiku 5.5 (≤ 100k-token prompts); gpt-6-luna | ×0.5 | ×1.1 (F7) |
| **M** mid external | 2.00 | 0.10 | 10.00 | Claude Sonnet 5.5; gpt-6.2-sol | ×0.5 | ×1.1 |
| **F** frontier external | 4.00 | 0.20 | 20.00 | Claude Opus 5.5 (gpt-6.2-astra is $8/$40) | ×0.5 | ×1.1 |
| **SH-8B** self-hosted, H100, util 1 | 0.103 list · 0.045 3-year | 5% of input | 0.309 list · 0.134 3-year | E5: 2 × 8×10⁹ FLOP/token; prefill MFU 0.30, decode MFU 0.10 | — | in-region by construction |
| SH-8B, job lane (util 0.8, 3-year) | 0.056 | 0.003 | 0.167 | E5 | — | — |
| SH-8B, interactive (util 0.24 = headroom 0.6 ÷ peak 2.5, 3-year) | 0.186 | 0.009 | 0.557 | E5 | — | — |
| Open-weights serverless cross-check (F8) | Qwen3.5 9B $0.17 in / $0.25 out · gpt-oss-120B $0.15 / $0.60 | | | | | |

**Usage shapes (PROPOSED; K2 measures):**

| Product | Output share of tokens | Cache-read share of input | Class (D3) |
|---|---|---|---|
| Answer | 0.05 | 0.30 | S |
| auto + schema | 0.05 | 0.30 | S |
| deep-lite | 0.08 | 0.50 | S |
| deep | 0.08 | 0.50 | S |
| Agent | 0.08 | 0.60 | S 85% / F 15% (I2 ultra: 5.1M small, 0.9M frontier) |
| Websets verification | 0.05 | 0.60 | SH-8B job lane |
| Monitors | 0.05 | 0.30 | S, batch |
| summaries | 0.075 | 0 | S |

Blended rates: S ≈ $0.082–0.13 per 10⁶ tokens; F ≈ $3.18 at 8% output and 60% cache.

**Exa list prices (F1, F2; DOCUMENTED, undated pages read 2026-11-30):**
- Search: `lite` $4, `auto` $7, `deep-lite` / `deep` $12, `deep-reasoning` $15 per 10³ requests, each covering ≤ 10 results, plus $1 per 10³ extra results.
- Contents: $1 per 10³ pages per content type. AI summaries: $1 per 10³ pages. Answer: $5 per 10³. Monitors: $2 per 10³.
- Agent: fixed efforts $0.012 / $0.025 / $0.10 / $0.50 / $1.00 per run; metered runs at $0.10 per ACU plus $0.005 per search (`auto` cap $5, `ultra` cap $20).
- Websets: $0.10 per ACU plus $5 per 10³ searches.

### 1.3 K4 headline derivations (E5; reproducible from §1.1–§1.2)

| Quantity | List | Committed | Note |
|---|---|---|---|
| Infra, B2 basis | $8.25M | **$4.13M** | ×0.501 (§1.2 portfolio) |
| Infra, reconciled (§1.4) | **$8.68M** | ≈ $4.35M | contingent render −$0.32M not applied |
| LLM, D3 routing | **$2.54M** | $2.54M | 2.43×10¹³ tokens/month at a blended **$0.104 per 10⁶** |
| **Total COGS** | **≈ $11.2M/month** | **≈ $6.9M/month** | LLM share 23% list / 37% committed |
| Per 10³ external requests | $1.07 | $0.66 | vs B2's $0.785 excl. LLM |
| Corpus-maintenance (fixed) share | $6.01M | ≈ $3.0M | everything except read GPUs, gateway, GETs and the shard-CPU share of the index fleet (D4) |
| Read-path variable | $1.39M (read GPUs + GETs) + $0.84M shard-CPU share | — | $0.127 per 10³ executions busy-allocated |

### 1.4 Reconciliation: B2's $8.25M against the stream deltas (list)

| Line | Δ $/month | Source |
|---|---|---|
| Write pool provisioned 540 GPUs vs 444 continuous (DI-249; X-3) | **+$0.48M** | `26_E3` D6; Y5 §6.4 |
| Extraction focus windows ($1.38M → ≈ $0.87M) | **−$0.51M** | Y6 §6.8 (`30_F2` N5) |
| Read pool restated: 279 vs 270 (+$45k); heavy sub-pool −35 GPUs (−$175k, DI-337); highlights +11–12 (+$60k, DI-347); `verify` role +37 (+$0.19M, RK-169) | **+$0.12M** | `26_E3` D4; Y8 §6; Y9 §6.4 |
| Fetch fleet 15 vs 11 nodes | +$25k | `18_C4` N8 (Y3 §6.2) |
| KV fleet 18 vs 12 nodes (exact URL index, CF-052) | +$48k | `15_C1` N10 (Y3 §6.2) |
| KE lines new to B2: entity resolution $90–115k, truth $21k, evaluation ≈ $90k | **+$0.20–0.23M** | Y6 §6.8 |
| History tier sizing (standard ≈ 10.4 PB ≈ $0.22M + cold $163k + read fees) vs $335k | ≈ +$0.05M | Y5 §6.2 (`24_E1` D8) |
| **Reconciled list** | **≈ $8.68M (+5%)** | synthesis arithmetic |
| Contingent: render at C5's measured 3.46 s and 0.6 GiB (115 nodes) | −$0.32M | `19_C5` N14 (provision at 6 s until K2 measures) |
| Not priced: job store, event log, metering store, egress to customers, NAT (avoided by design, ≈ $0.96M/month if it were used) | small; UNVERIFIED | `45_I4` §1; Y10 §6.4; `18_C4` N5 |

---

## 2. Findings (fresh evidence read in this row)

### F1 — Exa's price book charges a flat price per request for Search, Contents, Answer and Monitors, and meters compute for agentic products

**Claim:** Exa documents per-request prices for Search, Contents, Answer and Monitors, with a base price covering up to 10 results. Its agentic products are metered:
- Search: `lite` $4, `auto`/`fast` $7, `deep-lite`/`deep` $12 and `deep-reasoning` $15 per 10³ requests, plus $1 per 10³ results above 10.
- Contents: $1 per 10³ pages *per content type* (text, highlights and summary each count). AI page summaries: $1 per 10³ pages on any endpoint. Answer: $5 per 10³. Monitors: $2 per 10³.
- Agent: fixed efforts at $0.012–$1.00 per run, or metered runs at $0.10 per Agent Compute Unit (ACU) plus $0.005 per search tool call, with default caps of $5 (`auto`) and $20 (`ultra`).
- Plans: Starter 10 QPS, Developer 25 (up to 50), Growth 50, Enterprise custom with "volume discounts".
**Status:** VERIFIED (list prices at retrieval)
**Evidence class:** E2
**Evidence:** https://exa.ai/docs/admin/pricing.md (tables "Search, Contents, Answer, and Monitors", "Agent", "Deep Search", "Cost glossary"); https://exa.ai/docs/admin/billing.md (plan table: QPS and Agent concurrency); https://exa.ai/docs/llms.txt (index).
**Retrieved:** 2026-11-30T04:03:55Z (pricing, billing); 2026-11-30T04:03:50Z (index)
**Implication for the spec:** These are the denominators of the unit-economics check (DD6). INFERRED (E5, about the clone, not about Exa's costs): their structure matches our cost structure: per-request marginal cost is tiny and predictable for search (DD3), while LLM cost is variable and heavy-tailed for agents (DD5). Enterprise discounts are UNKNOWN, so revenue at list is an upper bound.
**Outline delta:** CONFIRMS 03_A3 F9 / CL-018 (search prices); EXTENDS them with Contents, Answer, Monitors and Agent prices (dated 2026-11-30).

### F2 — Websets bill $0.10 per ACU plus $5 per 10³ searches, and Exa publishes per-match costs from $0.001 to $0.044

**Claim:** Websets usage pricing is $0.10 per ACU plus $0.005 per search, with no fixed price per match. Exa's own examples:

| Example | Matches | ACUs | Searches | $ per match |
|---|---|---|---|---|
| Investment professionals at Vanguard | 100 | 0.9 | 3 | $0.001 |
| Independent search engines | 100 | 2.0 | 74 | $0.006 |
| Semiconductor equity analysts at major investment firms | 100 | 5.3 | 127 | $0.012 |
| US climate tech startups whose founder published a paper since 2023 | 19 | 4.8 | 71 | **$0.044** (≈ $0.835 per search) |

Legacy Pro charged $0.045 per match.
**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** https://exa.ai/docs/websets/pricing.md ("How usage-based pricing works", the example table, "Compared with legacy pricing").
**Retrieved:** 2026-11-30T04:03:55Z
**Implication for the spec:** The hard example is the retail anchor for RK-175 and DD5 (≈ $0.835 per search, 19 items). The Vanguard example (100 matches from 3 searches) implies that candidates came mostly from stored entities, not from fresh web search. That is consistent with T6 (the knowledge layer caches verified claims) and with I3's Stage 0 (INFERRED).
**Outline delta:** CONFIRMS `48_I3` F3 (implied retail per candidate); EXTENDS it with Exa's per-match range.

### F3 — Committed and spot prices for the worksheet's node classes are 0.26–0.66 × on-demand

**Claim:** For us-east-1 Linux, the aggregator lists:

| Instance | On-demand | 1-year | 3-year | Spot |
|---|---|---|---|---|
| c7i.48xlarge | $8.568 | $5.668 | $3.772 | $2.461 |
| r7i.48xlarge | $12.701 | $8.402 | $5.761 | $4.484 |
| i4i.32xlarge | $10.982 | $7.127 | $5.080 | $2.810 |
| p5.48xlarge | $55.04 | N/A | $23.777 | $29.789 |
| g6e.xlarge | $1.861 | $1.172 | $0.804 | $1.684 |

The on-demand figures equal B2's S-B2-17 values.
**Status:** PARTIALLY VERIFIED: an aggregator of the cloud's price list (E4, secondary). The page offers several purchase options (no / partial / all upfront; savings plan vs reserved instance), and the default shown was not identified. Spot is a point-in-time price.
**Evidence class:** E4
**Evidence:** https://instances.vantage.sh/aws/ec2/p5.48xlarge, …/r7i.48xlarge, …/i4i.32xlarge, …/c7i.48xlarge, …/g6e.xlarge ("Pricing" header: On Demand · Spot · 1-Year Reserved · 3-Year Reserved).
**Retrieved:** 2026-11-30T04:04:10Z (p5); 2026-11-30T04:05:01Z–04:05:02Z (others)
**Implication for the spec:** Commitments roughly halve infrastructure cost (D2). The 3-year GPU rate ($2.97 per H100-hour) is 43% of B2's basis. B2's on-demand prices are the top of the range and are kept only as the list reference (RK-035).
**Outline delta:** CORRECTS `13_B2` §4.12 (list prices overstate cost by ≈ 2×), as RK-035 anticipated.

### F4 — Capacity Blocks price an H100 at $5.97 per GPU-hour in every listed region

**Claim:** Capacity Blocks list p5.48xlarge at $47.757 per instance-hour ($5.970 per accelerator) and p5.4xlarge at $5.970, in US East (N. Virginia, Ohio, Atlanta Local Zone), US West, Tokyo, Mumbai, Sydney, London, Stockholm, São Paulo and Jakarta. p5e is $6.866 per accelerator and p6-b200 $14.208. The page's worked example says the "effective instance hourly rate" is fixed at purchase.
**Status:** VERIFIED (at retrieval; block rates are dynamic)
**Evidence class:** E4
**Evidence:** https://aws.amazon.com/ec2/capacityblocks/pricing/ ("P5 Pricing" table; worked example).
**Retrieved:** 2026-11-30T04:04:10Z
**Implication for the spec:** E3 D8's 2,048-GPU, 96-hour block for a full re-embed costs **$1.17M**, not $1.35M at $6.88. The lifecycle figure (CF-092, `28_E5` D3) falls from ≈ $1.55M to ≈ $1.37M. This closes X-11 / OQ-143's price half. The reservation-posture half is an operator question (q-candidate).
**Outline delta:** CORRECTS `26_E3` D8 (block price was a list proxy, `26_E3` F12).

### F5 — Small-class LLM tokens list at $0.10 in / $0.01 cached / $0.50 out at two providers; mid at $2 / $0.10–0.20 / $10; frontier $4–8 / $20–40

**Claim:**
- **Anthropic** lists:
  - Claude Haiku 5.5 (prompts ≤ 100k tokens) at $0.10 input, $0.01 cache hit and $0.50 output per MTok; $0.50 / $0.05 / $2.50 above 100k tokens;
  - Sonnet 5.5 at $2 / $0.10 / $10;
  - Opus 5.5 at $4 / $0.20 / $20.
  
  The Batch API gives "a 50 percent discount on both input and output tokens". Cache writes cost 1.25× base input (5 minutes) or 2× (1 hour).
- **OpenAI** lists:
  - gpt-6-luna at $0.10 input / $0.01 cached / $0.50 output (standard);
  - gpt-6.2-sol at $2 / $0.10 / $10;
  - gpt-6.2-astra at $8 / $0.40 / $40.
  
  Batch is half price. Background requests are 30% (2 h) and 40% (8 h) below standard.
**Status:** VERIFIED (at retrieval)
**Evidence class:** E4
**Evidence:** https://docs.claude.com/en/docs/about-claude/pricing.md ("Model pricing", "Prompt caching", "Batch processing"); https://platform.openai.com/docs/pricing (flagship standard, batch, flex and fast tables; "All models" JSON in the page; the background-request note).
**Retrieved:** 2026-11-30T04:04:10Z
**Implication for the spec:** I4's self-hosting comparison was made against $1/MTok small-model input (Haiku 4.5, `45_I4` F8). At today's small class, the external Websets lane is ≈ $0.36M/month, not $2.4–5.3M (DD2). The decision moves from price to capacity (RK-179) and utilisation. The two providers' tables agree class by class, so the K4 classes are provider-neutral price points, not model choices (Q-7).
**Outline delta:** CORRECTS `45_I4` §1 (the $2.4–5.3M/month external figure); CORRECTS `47_I2` §1.1 placeholders (small $0.30 → ≈ $0.08 blended; frontier $4.00 → ≈ $3.18 blended).

### F6 — The H100-hour market spans ≈ $2.0–6.9 by commitment and provider

**Claim:**
- **Lambda** lists 8× HGX H100 instances at $4.59 per GPU-hour on demand (1× $4.79), and 1-Click Clusters at $6.16 / $5.85 / $5.54 per GPU-hour for 16 / 64 / 256 GPUs over 2 weeks–1 year.
- **Together** lists HGX H100 dedicated inference at $5.49 per GPU-hour on demand, and GPU clusters at $3.99 on demand, $3.69 (31–90 days), $3.45 (91+ days) and $2.00 preemptible.
**Status:** VERIFIED (at retrieval)
**Evidence class:** E4
**Evidence:** https://lambda.ai/pricing ("NVIDIA H100 systems", "Instances pricing"); https://www.together.ai/pricing (dedicated endpoints hardware table; GPU clusters table).
**Retrieved:** 2026-11-30T04:04:11Z (Lambda); 2026-11-30T04:04:12Z (Together)
**Implication for the spec:** A second source family brackets the cloud figures in F3/F4. The K4 design rate is $2.97 (3-year), with a sensitivity band of $2.00–6.88. Any GPU line priced at $6.88 is a list upper bound.
**Outline delta:** EXTENDS `13_B2` S-B2-16/17 (adds a market band).

### F7 — Data residency adds 10% to LLM token prices at both providers

**Claim:**
- **Anthropic:** specifying US-only inference through `inference_geo` "incurs a 1.1x multiplier on all token pricing categories" on the first-party API, on Claude Platform on AWS and on Anthropic-managed Google Cloud. Partner-operated platforms price regions independently.
- **OpenAI:** "Regional processing (data residency) endpoints are charged a 10% uplift for models released on or after March 5, 2026."
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://docs.claude.com/en/docs/about-claude/pricing.md ("Data residency pricing"); https://platform.openai.com/docs/pricing (footnote under the flagship tables).
**Retrieved:** 2026-11-30T04:04:10Z
**Implication for the spec:** EU-pinned tenants and ZDR routes (INV-10) pay ≈ 1.1× on external tokens. The price book carries a region multiplier per class (REQ-K4-06). This answers OQ-062's "EU-region deltas" for LLMs. Compute EU deltas remain unread.
**Outline delta:** EXTENDS OQ-062 / `13_B2` OQ-B2-6 (partially answered).

### F8 — Open-weights models are sold serverless at small-class prices

**Claim:** Together lists serverless Qwen3.5 9B at $0.17 input / $0.25 output per MTok and gpt-oss-120B at $0.15 / $0.60.
**Status:** VERIFIED (at retrieval)
**Evidence class:** E4
**Evidence:** https://www.together.ai/pricing (serverless model table).
**Retrieved:** 2026-11-30T04:04:12Z
**Implication for the spec:** A third market point for class S confirms that external small-class tokens cost ≈ $0.1–0.2 per 10⁶ input tokens. Our self-hosted 8B estimate (≈ $0.045–0.10 per 10⁶ input at utilisation 1) is plausible but cheaper only on committed GPUs at high utilisation (DD2).
**Outline delta:** CONFIRMS `26_E3` D14 sizing logic; EXTENDS Q-30 (the gateway may admit an open-weights host as a pool).

---

## 3. Interfaces

| Id | Contract | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-K4-1** | **Price book** (versioned) | K4 → I4 (COGS attribution, quota pools), I2 (EffortProfile caps), I3 (cascade economics), E2 (impact plans), E3 (lending, reservation posture), E5 (migration plans), C2/C5 (render and refresh shadow prices), D3 (TierPlan costs), J1 (spend-lease sizing only), K2 | Forward-only versions; each rate has `resource_class`, `unit`, `commitment`, `region`, `lane`, `list_rate`, `effective_rate`, `source_id`, `retrieved_at`. Reservations are made and settled under one version (INV-K4-c). **Never a customer rate card** (INV-K4-a) |
| **CT-K4-2** | **Unit-cost table** (derived per (worksheet version, price-book version)) | K4 → D3, C2, C5, H1/H2 (cost weights such as `eu_deep`), I1/I2/I3 (ceilings), K1 (cost-quality frontier), product/pricing review | Layered (`llm`, `serving_var`, `corpus`), with an explicit allocation rule per row (D4); marginal and fully-loaded published separately |
| **CT-K4-3** | **COGS roll-up** (hourly → monthly fact table) | K4 ← CT-E3-8 GPU usage (CT-148), CT-I4-8 COGS attribution (CT-277), CT-C5-06 render ledger (CT-102), CT-C4-06 attempt log (CT-095), CT-C2-04 budget plan (CT-087), cloud billing export, provider usage reports → K2 dashboards, finance | Attributed dollars per (hour, product, owner, resource class, price version); `unattributed` is a first-class row (INV-K4-b) |
| **CT-K4-4** | **Cost ceilings** per fixed-price product | K4 → I1 (Answer), H2 (deep, deep-lite token and execution budgets), I2 (fixed efforts), I3 (per-candidate target), C6 (live quotas) | `ceiling_p50 = ρ_mean × list_price`, `ceiling_p99 = ρ_cap × list_price` (ρ = 0.4 / 0.6, D5), recorded with both the price-book and rate-card versions |
| consumed | CT-B2-1 worksheet | B2 → K4 | stable ids; K4 adds price rows only through `assumptions.csv` deltas (§ Register deltas) |
| consumed | CT-252 `EffortProfile`, CT-139 impact plan, CT-157 migration record | I2, E2, E5 → K4 | K4 prices caps, plans and migrations |

---

## 4. Data model

```
PriceBook {                                  // CT-K4-1
  version, effective_from, supersedes, currency = USD,
  compute[]:  { resource_class ∈ {cpu_vcpu_h, ram_node_h, ssd_node_h, gpu_h:<hw>}, region,
                commitment ∈ {od, r1, r3, spot, block}, list_rate, effective_rate, source_id, retrieved_at },
  storage[]:  { tier ∈ {ram, nvme, obj_express, obj_standard, obj_cold}, usd_per_tb_month,
                request_fees{get, put, retrieval_per_gb}, min_duration_days },
  transfer[]: { kind ∈ {inter_region, internet_egress, nat}, usd_per_gb },
  llm[]:      { class ∈ {S, M, F, SH-<size>}, pool_key, usage ∈ {input, cache_read, cache_write_5m,
                cache_write_1h, output}, lane ∈ {standard, batch, background, fast},
                region_mult, usd_per_mtok, source_id, retrieved_at },
  portfolio[]:{ fleet_id → {commitment: share}, term_end }     // D2
}
UnitCost {                                   // CT-K4-2
  worksheet_version, price_version, unit (e.g. "per 1e3 exec:auto", "per 1e6 pages:render",
  "per 1e9 doc-months:T0"), layer ∈ {llm, serving_var, corpus}, basis ∈ {list, committed},
  allocation_rule, value, inputs[] (worksheet ids)
}
CogsFact {                                   // CT-K4-3, hourly
  hour, product, owner (tenant | crawl class | job | eval | migration), resource_class,
  quantity, unit, usd, price_version, source ∈ {E3-8, I4-8, C5-06, C4-06, invoice}, adjustment_of?
}
CostCeiling { product, price_rate_card_version, price_book_version, list_price, rho_mean, rho_cap,
              ceiling_p50, ceiling_p99, token_cap_by_class{S,M,F}, exec_cap }   // CT-K4-4
```

The roll-up stays small: ≈ 10³ products×owner classes × 20 resource classes × 730 hours ≈ 1.5×10⁷ rows/month before tenant fan-out. Tenant-level rows come from J1's hourly aggregates (≈ 4×10⁵ rows/h, Y10 §6.4).

---

## 5. Design

### 5.1 Diagram

```
   price sources (F1–F8) ──► price-book builder ──► CT-K4-1 PriceBook vN (forward-only)
          ▲ weekly/monthly re-read                       │
          │                                              ├──► budget ledgers (INV-6): I4, I2, I3, C5, E2, E5
   capacity worksheet (CT-B2-1) ─► unit-cost engine ─────┼──► CT-K4-2 UnitCost (llm | serving_var | corpus)
                                                         ├──► CT-K4-4 CostCeiling (ρ = 0.4 / 0.6) → H2, I1, I2, I3, C6
   usage records: CT-E3-8 (GPU ms), CT-I4-8 (tokens, cache),                  │
   CT-C5-06 (browser-s), CT-C4-06 (attempts), J1 hourly meters ──► COGS roll-up CT-K4-3 ◄── invoices
                                                         │                     (cloud export, provider usage)
                                                         └──► K2: unattributed ratio, COGS/price by product, drift
```

### 5.2 How the model is computed

1. **Quantities come only from the worksheet.** K4 adds no traffic numbers of its own: no new QPS, bytes or GPU-hours. Every unit cost cites the `cost_*`, `tok_*` and volume ids it divides.
2. **Price each line twice.** At list (the B2 reference) and at the D2 portfolio. The portfolio multiplier is Σ share × commitment multiplier per fleet (§1.2).
3. **Price tokens per product.** `$/month = tok_p × seconds/month ÷ 10⁶ × Σ_class share × [(1 − o)((1 − c)·p_in + c·p_cache) + o·p_out] × lane multiplier`, with `o` the output share and `c` the cache-read share of input (§1.2). Cache-write premiums (1.25–2×, F5) are ignored. That is accurate where prefix reuse is ≥ 10× (Websets criteria reuse ≈ 300×, `45_I4` DD6) and optimistic for short deep loops (REQ-K4-08 measures it).
4. **Allocate in three layers (D4):**
   - **LLM:** the product's own tokens;
   - **serving-variable:** read-GPU seconds × the provisioned-to-busy ratio (4.19 at the design point: 270 provisioned ÷ 64.5 busy), shard CPU at peak-provisioning equivalence, gateway CPU and content GETs;
   - **corpus amortisation:** all remaining fixed cost (acquisition, processing, write GPUs, storage, KV, KE fleet, index RAM) ÷ access units. One access unit is one retrieval execution or one Contents page.
5. **Per-tier corpus cost** (D7) is computed bottom-up per 10⁹ docs:
   - serving: tier nodes × node price;
   - refresh: refreshes per month × (fetch + parse + render share + history + extraction share + change fraction × embed passes × tokens × embed $/token);
   - content store: 3.5 KB × regions × the standard rate.

### 5.3 Per-search-type unit costs (design point, list, per 10³ requests)

| Type | Executions per request | Serving-variable | LLM | Corpus | **Total** | Exa list | Margin at list |
|---|---|---|---|---|---|---|---|
| `lite` | 0.9 (cache hit 10%) | 0.091 | 0 | 0.252 | **0.34** | 4.00 | 91% |
| `auto` | 0.9 | 0.215 (incl. highlights, live fetch) | 0.024 (5% schema) | 0.252 | **0.49** | 7.00 | 93% |
| `deep-lite` | 5 | 1.14 | 1.81 (20k S tokens) | 1.40 | **4.35** | 12.00 | 64% |
| `deep` | 15 | 3.37 | 5.44 (60k S tokens) | 4.20 | **13.0** | 12.00 | **−8%** |
| Answer | 0.9 | 0.22 | 0.61 (6.5k S tokens) | 0.25 | **1.09** | 5.00 | 78% |
| Contents, per 10³ pages | — | 0.001 (85% cache) | 0.013 (5% summaries) | 0.28 | **0.29** | 1.00 per content type | 71% |
| Monitor run | 1 | 0.22 | 0.28 (judge every run) → 0.085 at 30% non-empty | 0.28 | **0.79 → 0.59** | 2.00 | 61% → 71% |
| Extra result beyond 10 | — | 0.0032 per 10³ results | — | — | **0.003** | 1.00 | ≈ 100% |

Per execution: a **lite** execution costs $0.089 per 10³ (GPU 0.011, shard CPU 0.076, content 0.002, gateway 0.0003). A **full-cascade** execution costs $0.223 per 10³ (GPU 0.142, shard CPU 0.076, content 0.004). Shard CPU by value tier is T0 $0.026, T1 $0.016 and T2 $0.035 per 10³ executions (T2 touched with p = 0.7). **A `lite` that skips T2 (RK-B2-6) saves ≈ 40% of its serving-variable cost.** These match E3's $0.034 (busy) / $0.124 (provisioned) per 10³ full executions for the GPU part (`26_E3` §0); our GPU figure is the provisioned one plus the query encoder.

---

## 6. Deep dives (mechanism → invariant → decision)

### DD1 — Commitments: buy the floor, rent the burst, interrupt the batch

**Mechanism.** Each fleet has a load shape. The index, KE and KV fleets are floor-sized by bytes (replicas at `min_replicas_*` floors; T0/T1/T2 shards from RAM, `13_B2` D3–D4), so they run flat 24/7. That is exactly what a 3-year commitment prices at 0.45 × list (F3). Read GPUs are provisioned at peak ÷ headroom (270 for 64.5 busy). The floor (≈ 80%) is committed and the rest stays on demand for elasticity. A bigger lever than renting the burst is E3 D7's **lending**: ≈ 114 primary GPUs at the mean, ≈ $0.57M/month of list capacity, go to the write pool. Embedding, extraction, render and processing are throughput work with queues (`26_E3` D6, D10; `19_C5` D7). A killed unit is retried from an idempotent step, so 20–70% of it can run on spot (0.26–0.54). Migrations (full re-embed 181k GPU-h) are bursts: a Capacity Block at $5.97 per GPU-hour, or idle committed capacity at $2.97 when the write pool's troughs allow (E3 D8).

**Result.** $8.25M → $4.13M on the B2 basis (×0.50). The largest absolute savings are:
- index fleet: −$1.11M;
- write GPUs: −$1.22M;
- render: −$0.69M;
- read GPUs: −$0.62M.

**Invariant.** INV-K4-c: a commitment is a price-book fact with a term end, and the portfolio never commits more than the 12-month floor forecast of the fleet it covers (stranding risk, FM-4).

**Decision.** D2. Exa's approach is DISCLOSED only in shape: own GPU fleets and burst backfills on up to 4,000 GPUs (CL-039, 2026-11-05); multi-region AWS appears only as E6 fork signals (Y1 §4). Its commitment posture is UNKNOWN.

### DD2 — LLM routing economics: class choice dominates, and self-hosting wins only on flat load

**Mechanism.** Token cost is `tokens × [input/cache/output blend] × class price`. Class prices span ≈ 40× (S → F) at equal tokens (F5). Self-hosting turns tokens into GPU-seconds. At prefill MFU 0.30, an 8B model ingests ≈ 18.5k tokens/s per H100, which is $0.103 per 10⁶ at list and $0.045 at 3-year rates. Decode at effective MFU 0.10 is ≈ 6.2k tokens/s ($0.31 / $0.13). But a self-hosted pool must be provisioned for its own peak. Job lanes are concurrency-bound and run flat (I4 `job_peak_factor` 1 for tokens), so utilisation 0.8 is realistic. Interactive lanes inherit H2's peak 2.5 and headroom 0.6, which gives utilisation 0.24 and multiplies the self-hosted price by ≈ 4.

| Route | Websets verification lane (2.0×10⁶ tok/s) | deep + deep-lite loops (4.8×10⁶ tok/s) |
|---|---|---|
| External S | $361k/month | **$1.14M** |
| Self-hosted, list GPUs, util 0.8 | $378k | — |
| Self-hosted, 3-year GPUs, job util 0.8 | **$163k** | $0.41M only at util 1 (not achievable) |
| Self-hosted, 3-year GPUs, interactive util 0.24 | $545k | $1.69M |
| External M | $6.92M | — |
| I4's basis ($1 in / $5 out, 60% cache) | $3.61M | — |

Routing scenarios for all 8.0×10¹¹ tokens/day:

| Scenario | $/month |
|---|---|
| all S external | $2.13M |
| **D3 (S; SH job lane for Websets; Agent 15% F)** | **$2.54M** |
| Agent all S | $1.93M |
| premium (Answer 15% M, deep 20% M) | $5.38M |
| all M | $41.5M |
| all F | $82.9M |
| all on self-hosted 8B at utilisation 1 (≈ 359 3-year GPU-equivalents) | $0.78M (a lower bound E3 D14 cannot reach; its 500-GPU sizing ≈ $1.08M/month on 3-year terms) |

**Invariant.** INV-E3-b / INV-8: no silent substitution. A cost-driven route change is a new route version behind I4 D7's eval-gated equivalence class, never a silent model swap. K4 publishes prices, I4 routes, K1 gates quality.

**Decision.** D3. Self-hosting is still right for the Websets lane at ≈ 2.2× cheaper on committed GPUs. The stronger reasons are capacity (the design point needs ≈ 56× one top self-serve tier, RK-179), ZDR (no data-retaining lane, `45_I4` D10) and quota isolation.

### DD3 — Fixed-price search: where the dollars of a request go, and why `deep` is the problem child

**Mechanism.** §5.3. For `lite` and `auto`, corpus amortisation is 50–74% of the fully-loaded cost and serving-variable is ≤ 0.22 per 10³. Per-request marginal cost is ≈ 2–3.5% of price. For `deep`, three costs stack:
- 15 full cascades (heavy rerank in each, $0.142 per 10³ executions of GPU);
- 60k LLM tokens ($0.0054 even on class S);
- corpus amortisation charged per execution ($0.0042).

That totals $0.0130 against a $0.012 price. Three corrections exist, each owned elsewhere:
1. **Pool-then-rerank** (`43_H4` D11; CF-131, DI-337): one heavy rerank on the pooled set instead of 15. Serving-variable falls from $3.37 to ≈ $1.7 per 10³, total ≈ $11.4 (+5% margin).
2. **A token ceiling.** At ρ_mean 0.4, `deep` affords ≈ 53k S-class tokens but only ≈ 2.7k M-class tokens (D5). A mid-class `deep` at 60k tokens would cost ≈ $0.11 per request, 9× the price.
3. **Allocation convention.** Charged per request instead of per execution, corpus is $0.28 per 10³, not $4.20, and the margin (with pool-then-rerank) is ≈ 38%. D4 keeps per-execution allocation because executions are what load the index. The convention is stated, not hidden.

**Answer's ceiling** at ρ_mean 0.4 is ≈ 21k S-class tokens (≈ 1.1k M-class). I1's aliases on class S cost $0.0003 (`fast`), $0.0006 (`standard`), $0.0013 (`pro`) and $0.0032 (`research`). On M they cost $0.006 / $0.012 / $0.027 / $0.062: **every mid-class Answer alias costs more than the $0.005 price.**

**Invariant.** INV-6 and INV-121: budgets are reserved per round, and a deep loop terminates with one typed stop reason. The CT-K4-4 ceilings become those reservations in dollars and tokens.

**Decision.** D5 (ceilings) and D3 (class S for every fixed-price synchronous product). Premium aliases need either a self-hosted mid class (≈ $0.12 per 10⁶ blended for a ≈ 30B model on a 3-year job lane, E5) or a separately priced SKU (q-candidate).

### DD4 — Per-page stage costs and per-tier economics

**$ per 10⁶ pages, list → committed (E5 over the worksheet):**

| Stage | Population | List | Committed | Source |
|---|---|---|---|---|
| Fetch | attempts (15 nodes) | $0.32 | $0.14 | `18_C4` N8; `19_C5` N2 |
| Fetch | successes | $0.40 | $0.18 | `attempts_per_success` 1.25 |
| History payload storage | payload rows, 180 days (30 standard + 150 cold) | $1.78 | $1.78 | `raw_payload_bytes`, `history_*` |
| Parse + classify | processed docs (30 ms vCPU at util 0.6; provisioned fleet $0.81) | $0.62 | $0.23 | `parse_cpu_ms`, `classify_cpu_ms` |
| **Render** | renders | **$37.2 (B2, 6 s) · $25.8 (C5, 3.46 s)** | $12.4 | `19_C5` N1, N14 |
| **Embed** | embedded docs (pass mix) | **$15.7** | $6.8 | `26_E3` §0 |
| **Claim extraction** | extracted docs | **$59.3** | $25.6 | `26_E3` §0 |
| All-in ingest | processed pages | **≈ $16.5–17.1** | ≈ $8 | ingest-side $3.98M ÷ 2.32×10¹¹ pages |
| Content store | served doc-months, 2 regions | $0.15 | $0.15 | `content_bytes_per_doc` |

Two things stand out:
- **Storing a fetched page for 180 days costs ≈ 5× fetching it.** History is still only 4% of the total because only bytes, not compute, scale with it (`13_B2` D6).
- **Rendering costs ≈ 115× a fetch attempt** (C5 N2). The render decision (C5 D1: `p_gain × V_i ≥ Λ_render × E[service_s]`) is the right mechanism, and K4 supplies Λ_render in dollars per browser-second: ≈ $6.2×10⁻⁶ list, ≈ $2.1×10⁻⁶ committed (render fleet $ ÷ mean busy context-seconds, 63,690 contexts; ≈ $4.1×10⁻⁶ list per provisioned context-second).

**$ per TB-month by storage tier (usable; list → 3-year):**

| Tier | Medium | List | Committed | × standard |
|---|---|---|---|---|
| Serving RAM | r7i.48xlarge, 70% usable | **$8,031** | $3,643 | 382× |
| Serving NVMe | i4i.32xlarge, 70% usable | **$382** | $177 | 18× |
| Object, express (single-zone) | S-B2-18 | $110 | — | 5.2× |
| Object, standard (> 500 TB) | S-B2-18 | $21 | — | 1× |
| Object, cold instant access | S-B2-18 (+ ≈ $30/TB retrieval in the GIR basis, Y5 §6.2) | $4 | — | 0.19× |
| Index fleet, effective (RAM + NVMe, all replicas) | `cost_index_fleet` ÷ bytes | $1,946 | ≈ $1,008 | — |

**Per value tier, per 10⁹ served docs per month (list):**

| Tier | Serving | Refresh | Content | **Total** | Per doc-month | Tier total |
|---|---|---|---|---|---|---|
| T0 (2%, daily) | $325k | $571k | $0.1k | **$896k** | $0.00090 | $1.79M |
| T1 (8%, weekly) | $65k | $68k | $0.1k | **$134k** | $0.00013 | $1.07M |
| T2 (90%, 45 days) | $12.5k | $10.6k | $0.1k | **$23k** | $0.000023 | $2.09M |

**A T0 doc costs ≈ 38.5× a T2 doc**:
- ≈ 26× from serving (7,726 vs 232 B of RAM per doc, `ram_per_doc_tN`, plus NVMe);
- ≈ 54× from refresh (30.4 vs 0.68 refreshes per month, two embedding passes vs one).

This is the price D3's TierPlan quotas trade against value (D7). Promoting 10⁹ docs from T2 to T0 costs ≈ $0.87M/month, which is the `t0_share` lever (−$0.89M per −1 point).

**Invariant.** INV-49 (quota adherence: tiers stay within plan ± 1%) and INV-36 (renders are reserved before start). K4 prices both.

### DD5 — Agentic units: Answer, research and Websets items

**Answer.** $0.0006 of LLM (6.5k S tokens), $0.0011 fully loaded (§5.3). I1's mix (≈ 7.7k tokens) adds ≈ 15%.

**Research.**
- `deep` (synchronous) costs $0.0054 of LLM per request (60k S tokens).
- A **mean Agent run** costs $0.137 of LLM (250k tokens: 85% S, 15% F; the frontier share is $0.119, i.e. 87% of the run's LLM cost) plus $0.020 of retrieval (40 full executions + corpus) = **$0.16**.
- The **ultra mean run** (I2: 5.1M small + 0.9M frontier tokens, 600 searches) costs **≈ $3.61** at K4 prices, against I2's $5.73 COGS estimate and ≈ $10.05 billed. I2's placeholders were conservative ($0.30 → $0.082 small; $4.00 → $3.18 frontier, F5).
- `auto`-effort mean ≈ $0.31 (I2) stays inside the $5 cap.
- **Frontier share is the Agent lever:** Agent all-S saves $0.61M/month.

**Websets** (I3's cascade; retrieval at 0.2 executions per 1.5 candidates):

| Cascade | Per candidate (LLM) | Per item at p = 0.22 | p = 0.1 | p = 0.003 | Hard search (6,000 candidates → 19 items) |
|---|---|---|---|---|---|
| PROPOSED (780 small + 126 large tokens), small SH job lane, large M | $1.85×10⁻⁴ | $0.0013 | $0.0029 | $0.096 | **$1.51** (LLM $1.11, retrieval $0.18, corpus $0.22) |
| PROPOSED, small S external, large M | $2.20×10⁻⁴ | — | — | — | $1.72 |
| Target (390 small + 8 large), SH + M | $2.0×10⁻⁵ | — | — | $0.028 | **$0.52** |
| Target, S + S | $2.7×10⁻⁵ | — | — | — | $0.57 |
| Exa retail (F2) | — | $0.001–0.006 | $0.012 | $0.044 | **$0.835** |

Two corrections to I3's figures:
- I3's own estimate was ≈ $0.90 on the PROPOSED cascade (`48_I3` §1). It priced the large verifier at $0.70 per 10⁶; external class M blends to ≈ $1.32 at 5% output and 60% cache. A self-hosted ≈ 30B class on a 3-year job lane would blend to ≈ $0.12. **The large-class route decides whether hard Websets searches are profitable** (OQ-280).
- At the target cascade, retrieval plus corpus per candidate (≈ $6.7×10⁻⁵) exceeds the LLM cost per candidate ($2.0×10⁻⁵). Stage 0 coverage (KE answers without search) then saves more than a cheaper model would.

**Monitors.** ≈ $0.0006 per run with 70% empty runs at zero LLM calls (I3 DD4) and batch-lane judging, against $0.002.

**Invariant.** INV-135: no repeated paid verification for an unchanged digest within a Webset. INV-138: log-ordered billing. K4's COGS facts follow the same log order (CT-K4-3 rows are keyed by attempt ids from CT-I4-8).

### DD6 — Unit economics against public pricing

**Revenue at list (upper bound) for the design-point mix:**
- per month: lite $10.5M · auto $33.1M · Contents $16.3M (assuming 1.5 content types per page, PROPOSED) · deep-lite $3.8M · Websets $3.2M · Answer $2.1M · deep $1.3M · Agent $0.8M (mean $0.15 per run, PROPOSED) · Find Similar $0.4M · Monitors $0.06M;
- total **≈ $71.5M/month = $6.80 per 10³ requests**.

**Gross margin at list revenue:** ≈ 84.9% with list infrastructure and ≈ 90.7% committed (D3 routing).

**Break-even.**
- Contribution per external request ≈ $0.0064: list revenue minus serving-variable and LLM cost, which together are $3.94M/month.
- Corpus maintenance is ≈ $6.0M/month (list) whatever the traffic.
- Break-even is therefore **≈ 356 mean req/s on list infrastructure** and ≈ 201 on committed prices.
- A clone serving Exa's disclosed ≈ 770 req/s (CL-042, E1 anchor) at the reference's list prices would earn ≤ $13.8M/month against ≈ $6.9M of its own cost. This is not an estimate of Exa's revenue or costs.

**In short.** The clone is a **fixed-cost corpus business with near-zero marginal cost per search, and LLM cost that is variable and heavy-tailed**. Exa's price book (F1) has the matching shape: flat per-request prices for search and Contents, metered ACUs for agents, a per-result surcharge where depth costs (marginally) more. Our cost per extra result is $0.003 per 10³ against a $1 price.

**INFERRED (non-normative; not an estimate of Exa's costs).** At $5 per 10³ Answers and $12 per 10³ deep requests, a clone cannot run those products on a mid-class external model at our token budgets. One reading is that either Exa's synthesis runs on small or self-hosted models, or its token budgets are far smaller than our worksheet's. Exa's actual costs, discounts and margins are UNKNOWN.

### DD7 — Where optimisation pays (T9 tested) and what deliberately does not get complexity

**Lever table** (one assumption at a time, Δ total infra $/month at list; the LLM rows from DD2):

| Rank | Lever | Change | Δ $/month | Owner | Trade |
|---|---|---|---|---|---|
| 1 | LLM class routing | premium → D3; all-M avoided | −$2.8M vs premium; −$39M vs all-M | I4, K1 | quality gates per class |
| 2 | Commitments (D2) | list → portfolio | **−$4.1M** | K4, operator | stranding risk |
| 3 | `t0_share` | 0.02 → 0.01 | −$0.89M | D3 | head recall and freshness |
| 4 | `ke_extract_params` | 1.5B → 0.6B | −$0.83M | F2, K1 | claim quality |
| 5 | `ke_extract_fraction` | 0.10 → 0.05 (focus windows: −$0.51M) | −$0.69M | F2, E2 | coverage |
| 6 | Agent frontier share | 15% → 0 | −$0.61M | I2 | hard-task quality |
| 7 | `min_replicas_secondary` | 2 → 1 | −$0.57M | G5, K2 | EU availability |
| 8 | `render_fraction` | 0.12 → 0.06 | −$0.52M | C5 | JS-page coverage |
| 9 | `refresh_days_t2` | 45 → 90 | −$0.48M | C2 | tail freshness |
| 10 | `cands_heavy_auto` | 15 → 8 | −$0.47M | H4 | precision@k |
| 11 | `render_service_s` | 6 → 3.5 (measured) | −$0.43M | C5, K2 | settle rule |
| 12 | `code_bits` | 1024 → 512 | −$0.37M | G3 | recall |
| 13 | `read_mfu_heavy` | 0.25 → 0.35 | −$0.29M | E3 | engine work |
| 14 | `vectors_per_doc_t0` | 4 → 1 | −$0.28M | G2, H5 | passage recall |
| 15 | `read_gpu_headroom` | 0.6 → 0.75 (plus lending) | −$0.27M | E3 | tail latency |
| 16 | `change_fraction` | 0.25 → 0.15 (change-gating) | −$0.27M | E2 | staleness of derived columns |
| 17 | `mfu_write` | 0.25 → 0.35 | −$0.24M | E3 | — |

**Deliberately not** (each ≤ 2% of total; no new mechanism is justified on cost):
- `history_retention_days` 180 → 90 (−$0.12M);
- the result cache from 10% to 30% (−$0.18M; correctness risk under freshness, B1 D9);
- the content-store class ($69k total);
- cross-region transfer ($7k);
- KV ($96k);
- other storage ($5k).

**T9 verdict.**
- Rendering, ingest-time inference and *all* LLM tokens together are ≈ 54% of list COGS with D3 routing. With only the *agentic* LLM calls that T9 names, the three come to ≈ 39%. **T9 is partly confirmed**.
- Two corrections:
  - (a) the **serving-index RAM fleet is the largest infrastructure line** (21% of list COGS; 18% committed), so "serving search is comparatively cheap" holds per request but not in total;
  - (b) **synchronous synthesis (deep, deep-lite, Answer, summaries) costs ≈ 1.9× the agentic jobs** under D3 routing ($1.65M vs $0.89M), because the Websets lane is self-hosted and cheap.
- Design effort, in order: model class and token caps; RAM bytes per served doc; extraction; renders.

**T3 verdict: confirmed.** With `refresh_days_t1 = refresh_days_t2 = 1`, the worksheet costs $54.7M/month (6.6×). The portfolio of daily head, weekly torso and 45-day tail, plus a demand-driven fresh lane, is the reason the corpus is affordable.

---

## 7. Decisions

### D1 — A versioned internal price book (CT-K4-1), separate from the customer rate card, with forward-only versions

**Options considered:** (a) keep list prices inside `assumptions.csv` (B2 today); (b) one price table shared by COGS and billing; (c) **a versioned internal price book with list and effective rates, per resource class, commitment, region and lane, read from dated sources, consumed by the budget ledgers and unit-cost engine.**
**Why not the others:** (a) cannot express commitments, lanes, region multipliers or cache tiers, and silently ages (RK-170). (b) Mixing cost and price lets a rate-card change move COGS caps, or a commitment purchase move customer prices. J1 and K4 have different owners and cadences.
**Invariant:** INV-K4-a (cost and price never mix) and INV-K4-c (forward-only; reservations settle under the version they were made with).
**Failure mode:** a stale book under-reserves after a provider price rise. Detection: `price_book_age_days` and `price_delta_max` (§0.3); FM-1.

### D2 — Commitment portfolio by load shape: 3-year for floor-sized fleets, spot for retryable throughput, blocks for migrations

**Options considered:** (a) all on-demand; (b) all 3-year; (c) **per-fleet mix from load shape (§1.2)**; (d) own hardware.
**Why not the others:** (a) costs 2× (F3). (b) strands capacity when a fleet shrinks: render may fall 30% when measured (C5 N14); extraction falls 37% with focus windows; a GPU generation turns over in ≈ 2–3 years. (d) is Exa-consistent for GPUs (CL-039) but needs a capex and operations decision outside the spec (q-candidate). Market rates (F6) bracket its value.
**Choice:**
- floor fleets 70% 3-year + 30% 1-year;
- read GPUs 80% 3-year;
- write GPUs 80% 3-year + 20% spot;
- render 70% spot;
- processing 50% spot;
- migrations via Capacity Blocks ($5.97) or idle committed capacity.

**Invariant:** never commit beyond the 12-month floor forecast (INV-K4-c's portfolio rule). Spot only for work with idempotent retry (INV-6 reservations survive reclaim).
**Failure mode:** a spot reclaim storm (FM-3) or stranded reservations (FM-4).

### D3 — Price-feasible model routing: class S for fixed-price synchronous products, a self-hosted job lane for flat verification load, M/F only inside metered products

**Options considered:** (a) the best model everywhere; (b) all external S; (c) **class by product economics: S for Answer, `auto` schema, deep-lite, deep and summaries; S on batch for Monitors; a self-hosted 8B job lane for Websets Stage 1, with external S overflow; M for the Websets large verifier and the ER escalation band; Agent S with ≤ 15% F under metered caps**; (d) self-host everything.
**Why not the others:** (a) costs $41–83M/month, and every mid-class Answer or deep request costs more than its price (DD3). (b) has no capacity at the design point (≈ 56× a top self-serve tier, RK-179) and is 2.2× dearer than (c) for the Websets lane. (d) loses on interactive load at utilisation 0.24 (DD2).
**Invariant:** INV-8 / INV-E3-b (no silent substitution): routing changes are versioned through I4 D7's eval-gated classes. INV-10: in-region and ZDR eligibility are filtered before price.
**Failure mode:** K1 finds S-class quality insufficient for `deep` or Answer `pro`. The fix is a priced SKU or a self-hosted mid class, never a silent upgrade that breaks the ceiling (q-candidate).

### D4 — Activity-based unit costing in three layers, with the allocation rule published

**Options considered:** (a) total ÷ requests (B2's $0.785 per 10³); (b) revenue-weighted allocation; (c) **three layers: LLM (own tokens); serving-variable (GPU-seconds at the provisioned ratio, shard CPU at peak equivalence, content GETs); corpus (remaining fixed cost ÷ access units, one access unit being a retrieval execution or a Contents page).**
**Why not the others:** (a) hides that a `deep` request uses 15 executions and 60k tokens. (b) is circular when the purpose is to test prices.
**Invariant:** reproducibility. Every UnitCost row lists its inputs and allocation rule, and marginal and fully-loaded values are separate rows.
**Failure mode:** a reader treats fully-loaded as marginal and kills a product that covers its variable cost. Here that product is `deep`: contribution before corpus is +27%. Mitigation: dashboards show contribution margin first.

### D5 — Cost ceilings for fixed-price products at ρ_mean = 0.4 (p50) and ρ_cap = 0.6 (p99) of list price

**Options considered:** (a) no ceilings (budgets in tokens only); (b) I2's single ρ = 0.6 per run; (c) **two ratios: a mean target that keeps ≥ 60% contribution, and a hard cap at I2's 0.6**.
**Why not the others:** (a) lets a model-price change silently move margin. (b) caps the tail but not the mean.
**Resulting caps on class S:**

| Product | S-class tokens at ρ_mean | p50 cost ceiling |
|---|---|---|
| Answer | 21k | — |
| `deep` / `deep-lite` | 53k | ≤ $0.0048 |
| `auto` schema | 30k | — |
| summaries | 3.1k | — |
| Monitors | 8.5k | — |

On class M the same ceilings are ≈ 20× smaller.

**Invariant:** INV-6 / INV-110: the ceiling is the reservation. A step that cannot finish within it stops with a typed reason (INV-121). It is never truncated silently (INV-8).
**Failure mode:** ceilings too tight degrade quality silently. Mitigation: K1 tracks `stop_reason = budget` per profile (RK-170).

### D6 — Self-hosted LLM lanes only where load is flat: utilisation ≥ 0.7 and a committed GPU price

**Options considered:** (a) price comparison at utilisation 1 (I4 §1); (b) **break-even including the provisioned-to-busy ratio of the lane**.
**Rule:** self-host a class when `effective_GPU_rate ÷ (tokens/s per GPU × utilisation) < external blended rate × (1 − 0.2 margin of safety)`, *and* the lane's load is concurrency-bound or batchable.
- Today the rule admits **Websets Stage 1** ($163k vs $361k) and the extraction-adjacent ER verifier band.
- It rejects interactive deep loops ($1.69M vs $1.14M).
- It rejects Monitors (too small; batch lane at 0.5× instead).

**Invariant:** INV-10. **Failure mode:** lane utilisation falls (Websets demand dips) and the lane costs more than external. Detection: `sh_lane_util` < 0.6 for 7 days triggers a review. Recovery: lend the lane's GPUs to the write pool (E3 D7).

### D7 — Tier economics as a TierPlan input: a doc earns T0 only if its value per doc-month exceeds ≈ $0.0009

**Options considered:** (a) tiers by quality score only (D3 today); (b) **quality × demand value against the per-tier marginal cost per doc-month (DD4), recomputed per price-book version**.
**Why not the others:** (a) ignores that T0 costs 38× T2. A 1-point `t0_share` error is ±$0.9M/month.
**Invariant:** INV-49 (quota adherence). **Failure mode:** cost-driven demotion of head docs reduces head recall. K1's head-query slices gate the TierPlan change.

### D8 — The COGS roll-up reconciles attributed usage to invoices hourly, with "unattributed" as a first-class row

**Options considered:** (a) monthly invoice split by fixed ratios; (b) **an hourly join of CT-E3-8, CT-I4-8, CT-C5-06 and CT-C4-06 with cloud and provider exports, plus adjustment rows**.
**Invariant:** INV-K4-b (≥ 99.9% attributed; `45_I4` REQ-I4-26 for the LLM half).
**Failure mode:** FM-6 (a new fleet without owner tags).

### D9 — Migration and impact-plan approvals in price-book dollars

**Choice (answers OQ-136, adopts CF-092):** auto-approve ≤ $10k (≈ 1% of a month's committed write pool); team approval ≤ $150k (covers a T0 + T1 re-embed: 21.3k GPU-h ≈ $63k committed, ≈ $147k list); operator approval above that. A full re-embed is ≈ $0.54M from idle committed capacity, $1.08M on Capacity Blocks and ≈ $1.37M lifecycle (CF-092 adopted, re-priced with F4).
**Invariant:** INV-6 (reserve before dispatch); RK-088's 1.5× pause stays.
**Failure mode:** an under-estimated plan overruns. The pause at 1.5× of the reserved dollars triggers re-approval.

---

## 8. Trade-offs and alternatives (by mechanism)

| Question | Options | Mechanism compared | Choice |
|---|---|---|---|
| GPU acquisition | on-demand $6.88 · Capacity Block $5.97 · 3-year $2.97 · spot $3.72 · GPU cloud on-demand $4.59–5.49 · cluster $3.45 (91+ days) · preemptible $2.00 · own hardware (Exa-consistent, CL-039) | price vs availability guarantee vs term vs interruption | D2 portfolio; own hardware is a q-candidate |
| LLM serving | external S/M/F · open-weights serverless (F8) · self-hosted 8B/30B | per-token price vs provisioned utilisation vs quota vs ZDR | D3 + D6 |
| Deadline-tolerant LLM work | standard · batch (0.5×) · background (0.6–0.7×) | price vs latency vs retention (background stores data even under ZDR, `45_I4` F9) | batch for Monitors and enrichment refresh; never ZDR (I4 D10) |
| Cost allocation | per request · per execution · revenue-weighted | causality vs simplicity | D4 per execution / access unit |
| Index residency | RAM $8,031 · NVMe $382 per TB-month | 21× price vs IOPS headroom (7.4% at peak, `ssd_iops_util_t2`) | B2 D3/D4 confirmed: only T0 rescoring vectors and T0/T1 postings in RAM |
| Content-store class | standard $21 + GETs vs express $110 | storage vs request fees vs latency | standard + NVMe cache (B2 D10 confirmed: $53k vs $80k) |
| History cold class | instant-archive $4 vs standard-IA vs standard | storage vs retrieval fees vs Snapshot QPS | `24_E1` D8 (crossover ≈ 320 Snapshot QPS) confirmed; K4 adds the alarm price |
| Exa's approach (comparison only) | own GPU fleets; burst backfills on up to 4,000 GPUs (DISCLOSED, CL-039, 2026-11-05); a per-request and ACU price book (DOCUMENTED, F1, F2) | — | its cost structure and commitments are UNKNOWN |

---

## 9. Failure modes and drills

| FM | Inject | Detect | Recover | Invariant kept |
|---|---|---|---|---|
| FM-1 Provider repricing | small-class output price doubles overnight | weekly re-read shows `price_delta_max` > 5%; `cogs_over_ceiling_rate` rises | new price-book version; recompute CT-K4-4; I2/I3 re-certify caps; reservations made under vN settle under vN | INV-K4-c, INV-6 |
| FM-2 Cache-hit collapse | a prompt template change breaks the shared prefix | `cache_read_share` per pool falls (S `deep` blended $0.091 → $0.132, +46%) | roll back the template; prefix lint in CI (REQ-K4-08) | INV-6 |
| FM-3 Spot reclaim storm | 70% of the render pool reclaimed in 10 minutes | render queue age; Λ_render rises; `spot_reclaim_rate` | fall back to on-demand under a budget; shed discovery renders first (C5 D7); idempotent retries | INV-36 |
| FM-4 Stranded commitment | measured render time cuts the fleet 30% after a 3-year purchase | `commit_utilisation` < 0.8 | re-home: render → processing (same CPU class); GPU → lending (E3 D7) | INV-K4-c portfolio rule |
| FM-5 Runaway agent spend | a prompt loop drives 20× tokens on ultra runs | per-run reservation exhaustion; `stop_reason = budget` | caps hold (I2 D-caps); spend leases bound overshoot to ≈ 6 s of max spend rate (INV-146) | INV-6, INV-146 |
| FM-6 Unattributed spend | a new fleet launched without owner tags | `cogs_unattributed_ratio` > 0.1% | tag policy blocks untagged launches; adjustment rows | INV-K4-b |
| FM-7 Provider spend cap | a provider's monthly spend cap trips (top self-serve tier $200k/month, `45_I4` F7) | 429s without `retry-after` | treat as a pool outage; fail over to the other provider or the self-hosted lane; custom tier pre-negotiated | INV-8 (no silent substitution: failover only within the eval-gated class) |

---

## 10. Evolution

| Stage | Cost model |
|---|---|
| **v0** (reference build, 5×10⁶ docs, 5 req/s) | B2's v0 column at list ($5.3k/month); LLM on external S only; a price book as a file with three classes; no commitments. One small GPU is cheaper as an L40S-class instance at $1.86/h ($0.80 3-year, F3) than as an H100 |
| **C1** (first production) | price book v1 (this note); COGS roll-up from CT-E3-8 and CT-I4-8; ceilings D5 enforced on Answer and deep; spot for processing and render |
| **Design point** | the D2 portfolio; D6 self-hosted job lanes; D7 tier economics inside TierPlan; hourly reconciliation (D8); lever table re-run per release |
| **10×** (10⁵ req/s) | serving-variable and LLM grow 10×, corpus does not: LLM becomes > 60% of COGS on D3 routing. The next lever is a self-hosted interactive class with lending to fill troughs. Corpus amortisation per request falls 10×. **What deliberately does not change:** the three-layer method and the cost/price separation |

---

## 11. Invariants upheld, and how

| Invariant | How K4 upholds it |
|---|---|
| **INV-6** budget ownership; reserve before dispatch | CT-K4-1 gives every reservation a dollar rate per resource class and lane. CT-K4-4 gives fixed-price products their caps |
| **INV-36** renders reserved before start | Λ_render in $/browser-second from the price book (DD4) |
| **INV-49** tier quota adherence | per-tier cost per doc-month feeds TierPlan (D7) |
| **INV-110 / INV-121** deadline safety; terminating deep loop | ceilings become per-round token and execution budgets (D5) |
| **INV-135 / INV-138 / INV-139** no repeated paid verification; log-ordered billing; holds resolve on evidence | COGS facts are keyed by attempt and follow the event-log order (D8) |
| **INV-146** bounded spend | spend-lease sizing for the largest plausible tenant: ≈ 25% of design-point list revenue at peak ≈ $17/s → lease ≈ $17 per node, overshoot ≤ ≈ $100 (answers OQ-304) |
| **INV-8 / INV-E3-b** no silent substitution | price-driven routing goes through versioned, eval-gated classes (D3) |
| **INV-10** in-region model calls; ZDR eligibility | the region multiplier (F7) is applied only to eligible routes; data-retaining lanes are excluded for ZDR (I4 D10) |
| **INV-K4-a (new)** cost and price never mix | the internal price book (K4) and the customer rate card (J1) are separate versioned artifacts. A COGS cap derived from a price records both versions |
| **INV-K4-b (new)** every dollar attributed | ≥ 99.9% of monthly cloud and provider spend maps to (product, owner, resource class); "unattributed" is reported and alarmed |
| **INV-K4-c (new)** forward-only repricing | price-book versions never rewrite history. A reservation settles under its own version. Commitments never exceed the 12-month floor forecast |
| **INV-K4-d (new)** reproducible unit costs | every UnitCost row is recomputable from (worksheet version, price-book version) |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (F1, F2; pages read 2026-11-30): flat per-request prices for search and Contents, an extra-results surcharge, metered ACUs ($0.10) plus $0.005 searches for Agent and Websets.
> - **DISCLOSED** (CL-039, 2026-11-05): own GPU fleets; backfills on up to 4,000 GPUs.
> - **UNKNOWN:** Exa's costs, discounts and commitments.

---

## Open questions

1. **OQ-K4-1 (q-candidate) — Commitment posture.** Adopt the D2 portfolio, with 3-year terms on floor fleets and ≈ 80% of GPUs, or limit commitments to 1-year (0.65× instead of 0.45×)? Owning the GPU floor is a further option (Exa-consistent, CL-039). *Hedge:* the spec carries both multipliers; the default is D2. This also answers OQ-143's posture half.
2. **OQ-K4-2 (q-candidate) — Premium synthesis.** Price-feasible routing puts Answer `pro`/`research` and `deep` on class S. Should quality-premium variants exist as separately priced SKUs (mid class at ≈ $0.012–0.062 per Answer, ≈ $0.11 per deep), or should they stay on S / self-hosted mid within Exa-like prices? *Hedge:* D3 default; K1 measures the quality gap.
3. **OQ-K4-3 — ρ values.** ρ_mean 0.4 / ρ_cap 0.6 are PROPOSED (D5). I2's ρ = 0.6 is kept as the cap (answers OQ-269).
4. **OQ-K4-4 — Unread prices.** Compute EU-region deltas, internet egress to customers, internet ingress (OQ-089), NAT/egress proxy and Intelligent-Tiering monitoring (OQ-062), and the CF-080 proration line. None is load-bearing at ≤ 1% each by bytes (egress ≈ 10² TB/month at Contents volumes), but they stay UNVERIFIED.
5. **OQ-K4-5 — Vendor-data licensing** (`vendor_rows_per_day` 2×10⁸) is unpriced and may be material for KE products.
6. **OQ-K4-6 — Usage shapes** (output share, cache share, Contents types per page, Agent mean price) are PROPOSED. K2 must measure them per pool before the unit costs are quoted externally.
7. **OQ-K4-7 — Purchase option behind F3's reserved figures** (no / partial / all upfront; savings plan vs reserved instance) was not identified; ±10% on committed lines.
8. **OQ-280 answered in part.** Our ACU stand-in is "$0.10 billed per compute unit, target COGS ≤ $0.04 per unit (ρ_mean)". The large verifier class is ≈ $1.32 per 10⁶ external M or ≈ $0.12 self-hosted ≈ 30B on a job lane. I3's $0.70 sits between them.

## Spec requirements emitted

1. **REQ-K4-01 (MUST)** The price book (CT-K4-1) is a versioned, forward-only artifact with list and effective rates per resource class, commitment, region and lane, each rate carrying `source_id` and `retrieved_at`. *Acceptance:* schema check; a new version never edits an old one.
2. **REQ-K4-02 (MUST)** The internal price book and the customer rate card (J1) are separate artifacts; every CostCeiling records both versions (INV-K4-a). *Acceptance:* a rate-card change does not alter any COGS rate; ceilings are recomputed and diffed.
3. **REQ-K4-03 (MUST)** Reservations made under price-book version vN settle under vN (INV-K4-c). *Acceptance:* injected mid-flight repricing gives `settle_version_mismatch` = 0.
4. **REQ-K4-04 (MUST)** Provider LLM rates are re-read at least every 7 days and cloud rates every 30 days; a change > 5% opens a new version and recomputes CT-K4-2 and CT-K4-4. *Acceptance:* staleness alarm in K2; replay test.
5. **REQ-K4-05 (MUST)** LLM rates are carried per usage type (uncached input, cache read, cache write 5 m / 1 h, output) and lane (standard, batch, background, fast). *Acceptance:* the gateway's CT-I4-8 records price each usage type separately.
6. **REQ-K4-06** — removed (Q-43(c), EU de-scope)
7. **REQ-K4-07 (MUST)** Unit costs (CT-K4-2) are published in three layers (LLM, serving-variable, corpus) with the allocation rule; marginal and fully-loaded are separate rows; each row is reproducible from (worksheet version, price-book version) (INV-K4-d). *Acceptance:* CI recomputes and matches.
8. **REQ-K4-08 (SHOULD)** K2 measures per pool: output share, cache-read share, cache-write share and achieved prefix reuse; a template change that lowers `cache_read_share` by > 20% fails CI or alerts. *Acceptance:* prefix-lint test; dashboard.
9. **REQ-K4-09 (MUST)** Every fixed-price product has a CostCeiling at ρ_mean = 0.4 (p50) and ρ_cap = 0.6 (p99) of list price, converted into token and execution caps per model class (D5). *Acceptance:* H2/I1/I2 budgets read CT-K4-4; an over-cap step stops with a typed reason.
10. **REQ-K4-10 (MUST)** Fixed-price synchronous products (Answer, `auto` schema, `deep-lite`, `deep`, summaries) route to a class whose blended cost keeps p50 COGS ≤ the ceiling; a route whose class breaks the ceiling is rejected at configuration time (D3). *Acceptance:* config validator.
11. **REQ-K4-11 (SHOULD)** `deep` uses pool-then-rerank (one heavy rerank per request on the pooled set) and an S-class token cap ≤ 50k at price-book v1 (DD3). *Acceptance:* K1 eval plus COGS per deep ≤ $0.0072 p99.
12. **REQ-K4-12 (MUST)** A self-hosted LLM lane is admitted only if its effective cost at measured utilisation is ≤ 0.8 × the external blended cost for the same eval-gated class, and its load is concurrency-bound or batchable (D6). *Acceptance:* lane review artifact; `sh_lane_util` monitored, < 0.6 for 7 days triggers review.
13. **REQ-K4-13 (MUST)** The commitment portfolio never commits a fleet beyond its 12-month floor forecast; spot is used only for work with idempotent retry (D2). *Acceptance:* portfolio check at purchase; `commit_utilisation` ≥ 0.8.
14. **REQ-K4-14 (MUST)** The COGS roll-up (CT-K4-3) joins CT-E3-8, CT-I4-8, CT-C5-06 and CT-C4-06 to cloud and provider exports hourly, with adjustment rows; ≥ 99.9% of monthly dollars are attributed (INV-K4-b). *Acceptance:* untagged-fleet injection appears as `unattributed` and alarms.
15. **REQ-K4-15 (SHOULD)** C5 receives Λ_render in dollars per browser-second from the price book (≈ $6.2×10⁻⁶ list, ≈ $2.1×10⁻⁶ committed at v1). *Acceptance:* C5's escalation test reads CT-K4-2.
16. **REQ-K4-16 (SHOULD)** D3's TierPlan receives per-tier marginal cost per doc-month (T0 ≈ $0.00090, T1 ≈ $0.00013, T2 ≈ $0.000023 at v1 list) and recomputes quotas per price-book version (D7). *Acceptance:* TierPlan cites the UnitCost version.
17. **REQ-K4-17 (MUST)** Impact plans and migrations are approved in price-book dollars: auto ≤ $10k, team ≤ $150k, operator above; the 1.5× overrun pause stays (D9). *Acceptance:* E2/E5 approval records.
18. **REQ-K4-18 (SHOULD)** Migration capacity is planned against Capacity Block or idle committed rates (v1: $5.97 and $2.97 per H100-hour), never on-demand list (F4). *Acceptance:* E5 plan cites the rate id.
19. **REQ-K4-19 (SHOULD)** The worksheet gains the price, portfolio, LLM-class and usage-shape rows listed under Design inputs, and `capacity_output.md` reports list, committed and with-LLM totals. *Acceptance:* the K4 tables cite worksheet ids (REQ-B2-15).
20. **REQ-K4-20 (SHOULD)** A lever table (one assumption at a time; Δ $/month) is regenerated per release with the sensitivity block, including the LLM routing scenarios (DD7). *Acceptance:* generated section present.
21. **REQ-K4-21 (SHOULD)** The unit-economics check (cost per product vs documented list prices, contribution margin, break-even mean req/s) is regenerated per price-book version, labels revenue at list as an upper bound, and shows contribution margin before fully-loaded margin (DD6, D4). *Acceptance:* dashboard.
22. **REQ-K4-22 (MUST)** Price-driven route changes go through I4's eval-gated class versions; no silent model substitution (INV-8, INV-E3-b). *Acceptance:* route-change audit log.
23. **REQ-K4-23 (SHOULD)** Spend leases (J1 D6) are sized from the largest tenant's peak spend rate in list-price dollars (v1 ≈ $17/s → overshoot ≤ ≈ $100) and re-sized per rate-card version (INV-146). *Acceptance:* J1 config cites the K4 sizing row.
24. **REQ-K4-24 (MAY)** A v0 price book may hold three LLM classes and list prices only. *Acceptance:* v0 build uses CT-K4-1 schema with defaults.

## Register deltas

### Sources

- Exa pricing · docs · exa.ai · E2 · undated page · 2026-11-30T04:03:55Z · https://exa.ai/docs/admin/pricing.md · VERIFIED
- Exa Websets pricing · docs · exa.ai · E2 · undated · 2026-11-30T04:03:55Z · https://exa.ai/docs/websets/pricing.md · VERIFIED
- Exa billing and rate limits · docs · exa.ai · E2 · undated · 2026-11-30T04:03:55Z · https://exa.ai/docs/admin/billing.md · VERIFIED
- Exa docs index · docs · exa.ai · E2 · undated · 2026-11-30T04:03:50Z · https://exa.ai/docs/llms.txt · VERIFIED
- Anthropic pricing · provider docs · docs.claude.com · E4 · undated · 2026-11-30T04:04:10Z · https://docs.claude.com/en/docs/about-claude/pricing.md · VERIFIED
- OpenAI API pricing · provider docs · platform.openai.com · E4 · undated · 2026-11-30T04:04:10Z · https://platform.openai.com/docs/pricing · VERIFIED
- EC2 Capacity Blocks pricing · cloud docs · aws.amazon.com · E4 · undated · 2026-11-30T04:04:10Z · https://aws.amazon.com/ec2/capacityblocks/pricing/ · VERIFIED
- p5.48xlarge pricing (aggregator) · price aggregator · instances.vantage.sh · E4 (secondary) · undated · 2026-11-30T04:04:10Z · https://instances.vantage.sh/aws/ec2/p5.48xlarge · PARTIALLY VERIFIED (purchase option default unidentified)
- r7i.48xlarge, i4i.32xlarge, c7i.48xlarge, g6e.xlarge pricing (aggregator) · price aggregator · instances.vantage.sh · E4 (secondary) · undated · 2026-11-30T04:05:01Z–04:05:02Z · https://instances.vantage.sh/aws/ec2/{r7i.48xlarge,i4i.32xlarge,c7i.48xlarge,g6e.xlarge} · PARTIALLY VERIFIED
- Lambda GPU cloud pricing · GPU cloud · lambda.ai · E4 · undated · 2026-11-30T04:04:11Z · https://lambda.ai/pricing · VERIFIED
- Together AI pricing · GPU cloud / inference · together.ai · E4 · undated · 2026-11-30T04:04:12Z · https://www.together.ai/pricing · VERIFIED

### Claims

- CL-K4-1 · Exa list prices: lite $4, auto $7, deep-lite/deep $12, deep-reasoning $15 per 10³; Contents $1 per 10³ pages per content type; Answer $5; Monitors $2; summaries $1; extra results $1 per 10³ · E2 · pricing · 2026-11-30 · VERIFIED · S Exa pricing
- CL-K4-2 · Agent fixed efforts $0.012–$1.00; metered $0.10/ACU + $0.005/search; caps $5/$20; Websets $0.10/ACU + $5 per 10³ searches; per-match examples $0.001–$0.044 · E2 · agentic · 2026-11-30 · VERIFIED · S Exa pricing, Websets pricing
- CL-K4-3 · Small-class LLM tokens $0.10 in / $0.01 cache / $0.50 out at two providers; mid $2/$0.10/$10; frontier $4–8/$0.20–0.40/$20–40; batch ×0.5; residency ×1.1 · E4 · LLM gateway · 2026-11-30 · VERIFIED · S Anthropic, OpenAI pricing
- CL-K4-4 · H100 market: on-demand $6.88 (cloud) / $4.59–5.49 (GPU clouds); Capacity Block $5.97; 3-year $2.97; spot $3.72; cluster $3.45 (91+ days); preemptible $2.00 per GPU-hour · E4 · model plane · 2026-11-30 · VERIFIED / PARTIALLY VERIFIED · S Capacity Blocks, Vantage, Lambda, Together
- CL-K4-5 · Committed multipliers for CPU/RAM/NVMe nodes: 1-year ≈ 0.65–0.66, 3-year ≈ 0.44–0.46, spot ≈ 0.26–0.35 · E4 · all fleets · 2026-11-30 · PARTIALLY VERIFIED · S Vantage
- CL-K4-6 · Design-point COGS: infra $8.68M list (reconciled) / ≈ $4.35M committed; LLM $2.54M on D3 routing ($2.13M all-S; $41.5M all-M) · E5 · cost · 2026-11-30 · derived · this note §1
- CL-K4-7 · Fully loaded per 10³: lite $0.34, auto $0.49, deep-lite $4.35, deep $13.0, Answer $1.09, Contents $0.29 per 10³ pages · E5 · cost · derived · §5.3
- CL-K4-8 · Per 10⁶ pages: render $37 (B2) / $26 (C5), embed $15.7, extract $59, fetch $0.32 per 10⁶ attempts, history storage $1.78 per 10⁶ payload rows, all-in ≈ $17 per 10⁶ processed pages · E5 · cost · derived · DD4
- CL-K4-9 · Storage per TB-month usable: RAM $8,031, NVMe $382, express $110, standard $21, cold $4 · E5 on E4 · storage · derived · DD4
- CL-K4-10 · T0 doc ≈ 38× a T2 doc per doc-month ($0.00090 vs $0.000023) · E5 · corpus selection · derived · DD4
- CL-K4-11 · Self-hosted Websets lane $163k vs external S $361k per month; interactive self-hosting loses at utilisation 0.24 ($1.69M vs $1.14M) · E5 · LLM gateway · derived · DD2
- CL-K4-12 · Daily full refresh costs 6.6× the tiered portfolio ($54.7M vs $8.25M per month) · E5 · acquisition · derived · DD7
- CL-K4-13 · Break-even ≈ 356 mean req/s (list infra) / ≈ 201 (committed) at the design-point mix and list revenue · E5 · unit economics · derived · DD6

### Glossary

- **Price book** — K4's versioned internal cost rates (not customer prices).
- **Rate card** — J1's customer prices (alias: price list, tariff).
- **Commitment portfolio** — per-fleet shares of on-demand / 1-year / 3-year / spot / block capacity.
- **Effective multiplier** — effective rate ÷ on-demand list.
- **Class S / M / F / SH** — LLM price classes (small / mid / frontier external; self-hosted), provider-neutral.
- **Serving-variable layer**, **corpus layer**, **access unit** — D4 allocation terms. An access unit is one retrieval execution or one Contents page.
- **ρ_mean / ρ_cap** — the COGS-to-list-price ratios at p50 / p99 (D5).
- **Λ_render** — the render shadow price, here in $ per browser-second.
- **Contribution margin** — price minus LLM and serving-variable cost (before corpus).

### Contracts

- CT-K4-1 Price book · K4 → I4, I2, I3, E2, E3, E5, C2, C5, D3, J1 (lease sizing only), K2 · versioned, forward-only; list and effective rates; never a rate card · new
- CT-K4-2 Unit-cost table · K4 → D3, C2, C5, H1/H2, I1/I2/I3, K1 · three layers with an allocation rule; reproducible · new
- CT-K4-3 COGS roll-up · K4 ← CT-148 (CT-E3-8), CT-277 (CT-I4-8), CT-102 (CT-C5-06), CT-095 (CT-C4-06), CT-087, invoices → K2, finance · hourly; `unattributed` row · new
- CT-K4-4 Cost ceilings · K4 → I1, H2, I2, I3, C6 · ρ_mean 0.4 / ρ_cap 0.6 × list price; token and execution caps per class · new
- CT-252 `EffortProfile` (refined) · its COGS caps read CT-K4-4; placeholder prices replaced by CT-K4-1 classes (Y9 X-14 closed)
- CT-B2-1 worksheet (refined) · adds the K4 price rows (Design inputs)

### Invariants

- INV-K4-a (new) · cost and price never mix · K4, J1 · CT-K4-1 vs rate card · a rate-card change moves COGS caps, or a commitment purchase moves customer prices
- INV-K4-b (new) · ≥ 99.9% of monthly spend attributed; `unattributed` alarmed · K4, I4, E3 · CT-K4-3 · invisible cost growth
- INV-K4-c (new) · forward-only repricing; reservations settle under their version; commitments ≤ the 12-month floor · K4 · CT-K4-1 · retroactive repricing; stranded capacity
- INV-K4-d (new) · unit costs reproducible from (worksheet version, price-book version) · K4 · CT-K4-2 · untraceable numbers
- INV-6, INV-36, INV-49, INV-110, INV-121, INV-146, INV-8 / INV-E3-b, INV-10 · confirmed (§11)

### Conflicts

- CF-144 · resolved (proposed): self-host only flat, concurrency-bound lanes on committed GPUs (Websets Stage 1); B2's "tokens, not GPUs" holds for interactive classes (D3, D6)
- CF-092 · resolved: adopt the lifecycle figure, re-priced with the fetched Capacity Block rate (≈ $1.37M) (F4, D9)
- CF-080 · noted, not load-bearing (OQ-K4-4)
- CF-K4-1 (new) · `45_I4` §1 external Websets lane ≈ $2.4–5.3M/month vs K4 ≈ $0.36M at current small-class prices (F5) · resolved by re-pricing; I4's decision stands for capacity reasons
- CF-K4-2 (new) · `47_I2` §1.1 placeholders (small $0.30, frontier $4.00) vs K4 blended ($0.082, $3.18) · resolved: I2 adopts CT-K4-1; Y9 X-14 closed
- CF-K4-3 (new) · `48_I3` `verify_large_usd_per_mtok` 0.7 vs external M blended ≈ 1.32 / self-hosted 30B ≈ 0.12 · open: the route decides hard-Websets profitability (OQ-280)
- CF-K4-4 (new) · thesis T9 ("serving search is comparatively cheap") vs the serving-index fleet being the largest infra line · partly confirmed (DD7)

### Open questions

- OQ-K4-1 (q-candidate) commitment posture (3-year vs 1-year; owning the GPU floor) · answers OQ-143's posture half
- OQ-K4-2 (q-candidate) premium synthesis SKUs vs price-feasible routing
- OQ-K4-3 ρ values (answers OQ-269: ρ_cap = 0.6 kept)
- OQ-K4-4 unread prices (EU compute deltas, egress, ingress OQ-089, NAT and monitoring OQ-062, CF-080)
- OQ-K4-5 vendor-data licensing
- OQ-K4-6 usage shapes measured by K2 (closes OQ-060 on measurement)
- OQ-K4-7 purchase option behind F3
- Answered or closed here: OQ-060 (priced on the Q-30 stance), OQ-136 (D9), OQ-143 price half (F4), OQ-145 / OQ-288 (D3, D6), OQ-269 (D5), OQ-280 in part, OQ-304 (§11 INV-146 row)

### Risks

- RK-031 / RK-B2-1 · downgraded: LLM priced at $2.54M/month on D3 routing; remains high-impact if routing drifts to mid class (×16)
- RK-035 · resolved: committed prices applied (×0.50)
- RK-175 · stands: hard Websets searches cost $1.5–1.7 on the PROPOSED cascade vs $0.835 retail; $0.52–0.57 on the target cascade
- RK-K4-1 (new) · stranded commitments after measured fleet reductions (render −30%, extraction −37%) · medium / medium · D2 portfolio rule, re-homing (FM-4)
- RK-K4-2 (new) · S-class quality insufficient for deep or Answer premium aliases, forcing a ceiling-breaking class · medium / high · K1 gates; separate SKUs (OQ-K4-2)
- RK-K4-3 (new) · provider repricing or cache-hit collapse silently erodes fixed-price margins · medium / medium · weekly re-read; prefix lint; ceilings recomputed (FM-1, FM-2)
- RK-K4-4 (new) · `deep` negative fully-loaded margin at worksheet tokens and per-execution allocation · high / medium · pool-then-rerank; token cap (REQ-K4-11)

### Design inputs (proposed `assumptions.csv` rows; REQ-B2-02 / REQ-B2-15; the worksheet is not edited here)

- **Commitment multipliers** (group `price`, E4, F3/F4): `cpu_r1_mult` 0.662, `cpu_r3_mult` 0.440, `cpu_spot_mult` 0.287; `ram_r1_mult` 0.662, `ram_r3_mult` 0.454, `ram_spot_mult` 0.353; `ssd_r1_mult` 0.649, `ssd_r3_mult` 0.463, `ssd_spot_mult` 0.256; `gpu_r3_mult` 0.432, `gpu_spot_mult` 0.541, `gpu_block_usd_h` 5.970.
- **Portfolio shares** (group `commit`, E5, D2): `commit_<fleet>_{r3,r1,od,spot}` for index, KE, KV (0.7/0.3/0/0), read GPU (0.8/0/0.2/0), write GPU (0.8/0/0/0.2), render (0.3/0/0/0.7), CPU fleets (0.5/0/0/0.5). New derived ids `cost_<line>_committed`, `cost_total_committed`.
- **LLM classes** (group `llm_price`, E4, F5/F7): `llm_{s,m,f}_in_usd_mtok` 0.10 / 2.00 / 4.00; `llm_{s,m,f}_cache_usd_mtok` 0.01 / 0.10 / 0.20; `llm_{s,m,f}_out_usd_mtok` 0.50 / 10.00 / 20.00; `llm_batch_mult` 0.5; `llm_residency_mult` 1.1; self-hosted `sh_params` 8e9, `sh_mfu_in` 0.30, `sh_mfu_out` 0.10, `sh_util_jobs` 0.8, `sh_util_interactive` 0.24.
- **Usage shapes** (group `llm`, E5, §1.2): `llm_out_share_<product>` (answer 0.05, schema 0.05, deep_lite 0.08, deep 0.08, agent 0.08, websets 0.05, monitors 0.05, summaries 0.075); `llm_cache_share_<product>` (0.30, 0.30, 0.50, 0.50, 0.60, 0.60, 0.30, 0); `llm_class_<product>` shares per D3 (Agent F share 0.15). New derived ids `llm_cost_<product>`, `cost_llm_month`, `cost_total_with_llm`.
- **Exa list prices** (group `list_price`, E2, F1/F2, dated 2026-11-30): `list_lite` 4, `list_auto` 7, `list_deep_lite` 12, `list_deep` 12, `list_deep_reasoning` 15, `list_answer` 5, `list_contents_page_type` 1, `list_summary` 1, `list_monitor` 2, `list_extra_result` 1 (all per 10³), `list_acu` 0.10, `list_agent_search` 0.005; `contents_types_per_page` 1.5 (PROPOSED), `agent_mean_price` 0.15 (PROPOSED).
- **Ceilings** (group `cogs`, E5, D5): `rho_mean` 0.4, `rho_cap` 0.6.
- **Derived unit-cost ids** (CT-K4-2): `unit_exec_lite`, `unit_exec_full`, `unit_req_<type>_{var,llm,corpus,total}`, `unit_page_{fetch,render,parse,embed,extract,history}`, `unit_tb_month_<tier>`, `unit_doc_month_t{0,1,2}`, `corpus_cost_per_access`, `breakeven_req_per_s`, `lambda_render_usd_per_browser_s`.
- **Reconciliation rows** (§1.4; cross-referenced to DI-249, DI-337, DI-347, DI-360, CF-052, `18_C4` N8, Y6 §6.8): `write_gpus_provisioned` 540 priced; `read_gpus_provisioned` restated with sub-pools; KE new lines (ER, truth, eval).
- **Sensitivity additions** (REQ-K4-20): `gpu_usd_h` 2.00 / 6.88; `llm_class_deep` S → M; `llm_cache_share_deep` 0.5 → 0; Agent F share 0.15 → 0.
