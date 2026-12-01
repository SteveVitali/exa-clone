# 13_B2 — Workload and capacity model at Exa scale (parameterised worksheet)

**Stream:** B
**Ledger rows covered:** B2. Also satisfies REQ-A7-05 (separate populations), REQ-A6-11 (A6 templates re-based), REQ-B1-35 (latency targets carried with a measured-at column), REQ-A8-05 (SDK/MCP workload mix) and REQ-A2-05 (no E6 figure as an input); sizes the items B1 D7, D8, D9 and RK-B1-02 hand to B2.
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, common brief v2)
**Depends on notes:** 11_B1 (contracts, tiers, latency targets), 01_A7 (F18–F22 populations and freshness; REQ-A7-05), 03_A3 (prices, limits), 04_A4 (disclosed numbers), 12_B4 (query classes, routing table), 08_A6 (arithmetic templates), 09_A8 (default workload mix); meta-plan §3.2, §3.2.1, §3.5, §3.6.1; §Q Q-23, Q-30…Q-33, HD-9, HD-10, HD-12.
**Confidence overall:** medium. The arithmetic is mechanical and reproducible. Hardware, storage and price constants are E4, fetched today and dated. The Exa scale anchors are E1. The workload mix, the per-stage CPU costs, the achieved GPU efficiency (MFU) and several per-document byte counts are E5 assumptions: each is labelled, and the sensitivity sweep shows how far it moves the totals.

> **How to read this note.**
> - §1 is the worksheet: its files, how to run it, and its conventions. **The worksheet is the source; this note explains it.** Every number below carries its worksheet id in backticks, e.g. `index_ram_all`.
> - §2 holds the E4 constants this row fetched (F1–F10).
> - §3 lists the populations, each with its unit. §4 gives the derivations with the arithmetic shown, in the order of the brief's sizing list.
> - §5 holds the decisions the numbers force (D1–D10). §6 compares the scenarios, §7 covers sensitivity and §8 cross-checks against Exa's disclosures (comparison only).
> - §9 is the headline-numbers list. §10 is a short reference-product note. The required closing sections follow.
> - §11 is the worksheet's generated output, pasted verbatim (a draft of the spec's Appendix H).
>
> **Scenarios.** **v0** is the small reference build. **prior (A6)** is the imported prior design's scenario (A6-135: 10⁹ hot docs, 10⁸ attempts/day, 2k/10k QPS, 20k entity lookups/s), kept as REQ-A6-11 requires. **design point** is Exa scale (Q-23).
>
> **Pending coordinator assumptions this note depends on.**
> - **Q-30 (self-hosted models):** load-bearing. The read-path and write-path GPU fleets (§4.5) assume off-the-shelf embedding, reranker, highlight and extraction models self-hosted on the shared GPU plane. LLM calls for agentic products go through the gateway. They are therefore counted as **tokens**, not GPUs, and left to K4 to price.
> - **Q-31 (accepted quality gap):** the light cross-encoder and the 1024-bit binary codes are quality risks that K1 must measure (RK-B2-2, RK-B2-3).
> - **Q-32 (Snapshot at full depth):** sets the version-index rows and the crawl-history retention (D6).
> - **Q-33 (private corpora):** not sized; C3 adds a per-tenant scenario later.
>
> **No paid calls.** The brief grants no API key. Spend: $0.

## Verdict

1. **The design point is self-consistent at Exa's disclosed scale.**
   - The served set is 10¹¹ docs in three value tiers: T0 2×10⁹, T1 8×10⁹ and T2 9×10¹⁰ (HD-12).
   - A tiered refresh portfolio plus a discovery budget gives **7.64×10⁹ successful fetches/day**. With retries and errors that is **9.55×10⁹ attempts/day**, or about 110k/s.
   - That sits inside §3.5's 10⁹–10¹⁰ band and next to Exa's "10 billion pages a day" pipeline target (E1). No single number had to be forced to fit.
2. **Serving memory is set by bytes per document per tier, not by QPS.**
   - A full replica needs **46.1 TB of RAM and 190 TB of NVMe**. That averages 461 B of RAM and 1.9 KB of NVMe per served doc.
   - We run five replicas (3 in the primary region, 2 in the EU), so the totals are **230 TB of RAM and 947 TB of NVMe**, on 275 nodes.
   - The two levers that keep this affordable are both decisions (D3, D4): candidate codes stay in RAM while rescoring vectors stay off it, and tail postings live on NVMe. Putting the tail's postings in RAM would add **+193% RAM and +56% total cost**.
3. **Where the cost goes (≈ $8.25M/month on-demand list, excluding LLM tokens):**
   - the serving-index fleet, 28%;
   - claim-extraction GPUs, 17%;
   - read-path GPUs, 16%;
   - the render fleet, 13%;
   - embedding GPUs, 10%;
   - the KE query fleet, 7%.

   That is **$0.79 per 1,000 external requests**, against list prices of $4–15 per 1,000 searches (03_A3). The **LLM tokens of the agentic products (≈ 8×10¹¹ tokens/day)** are left unpriced on purpose. They are the most likely single largest cost, and K4 must price them on the Q-30 provider stance (RK-B2-1).
4. **Bytes and dollars rank differently.**
   - The crawl history holds **48.9 PB: 95% of all stored bytes, but about 4% of cost**. That holds only because it moves to a cold class after 30 days and stores byte-identical refreshes as pointers (D6).
   - Retention is therefore a bytes lever (365 days doubles the bytes) but a weak cost lever (+3%).
5. **GPU work is about 17k GPU-hours/day.** That is roughly 445 H100s busy continuously on the write path, plus 270 provisioned on the read path.
   - **Model-based claim extraction (6.6k GPU-h/day) costs more than embedding (4.1k GPU-h/day).** That makes KE extraction selectivity and model size first-class design decisions (D9).
   - **A full re-embed of the served set** takes 1.36×10¹⁴ tokens, or **181k GPU-hours**: about 45 h on 4,000 GPUs or 15 days on 512, roughly $1.25M. A model change is therefore a dual-write backfill, never a rebuild-then-switch (consistent with Exa's disclosed practice, 04_A4 F8).
6. **The read path must be a cascade, and the shard tail is real.**
   - A heavy 0.6B reranker over 50 candidates costs about 49 ms of GPU per query. Over 15 candidates it costs 14.6 ms, and a light cross-encoder over 50 costs 3 ms (D5).
   - One execution fans out to **about 47 shards**, so P(all of them answer within their own p99) = 0.99⁴⁷ ≈ **63%**. Per-shard deadlines, hedging and `PARTIAL_RESULTS` are therefore load-bearing (D7).
7. **Five assumptions move the totals most** (§7):
   - the served-set size;
   - the residence of tail postings (RAM vs NVMe);
   - tokens per document (that is, text bytes per doc);
   - extraction model size;
   - the T0 share.

   For stored bytes, the movers are history retention and raw payload size. For LLM tokens, they are Websets concurrency and QPS.
8. **The worksheet is reproducible and complete.** Every one of the 255 parameters carries its value per scenario, unit, E-class and source. A usage check shows that every non-display parameter is read by a formula. `python3 capacity.py --check` fails when the generated output is stale.

## Requirements framing

**What this model is for.** It serves three consumers, and each one cites worksheet ids:
- every plane row's "back-of-envelope" step (meta-plan §4.2 item 3);
- K4, which replaces list prices with committed prices and prices the LLM tokens;
- X4, the build ladder, whose v0 stage is sized here.

**What it must not do:**
- It must not turn distinct populations into ratios of one another (01_A7 F22).
- It must not use E6 or vendor figures as inputs (REQ-A2-05).
- It must not present Exa figures as our targets (§5.1). Exa's E1 numbers enter only as the design-point scale (Q-23) or as cross-checks (§8).

**The design questions the numbers answer** (every number names the decision it drives):

| Question | Decision it drives | Answer here |
|---|---|---|
| Can a uniform refresh keep 10¹¹ docs fresh? | Refresh portfolio by value tier (C2) | No. A daily full refresh needs 1.45M attempts/s; our budget sweeps the served set once per 13 days (`sweep_days`) |
| Does the served set fit in RAM? | Tier residence (G1, G3, G5) | Only with tiering: 46 TB/replica tiered vs ~103 TB of postings alone if all in RAM |
| Which GPU work dominates? | Model choice and selectivity (E3, F2, H4) | Write path: claim extraction > embedding. Read path: heavy rerank |
| What dominates storage? | Retention and tiering (E1, E5) | The crawl history: 95% of bytes |
| What does the read path cost per query? | Cascade depths (H3, H4, H5) | ~18 ms GPU per full execution, plus highlights |
| How bad is the fan-out tail? | Shard count, hedging, deadlines (H2) | ~47 shard RPCs per execution; 63% all on time |

## 1. The worksheet

**Files** (under `docs/design/capacity/`):

| File | Role |
|---|---|
| `assumptions.csv` | Every parameter: `id, group, description, unit, v0, prior, design, e_class, source, rationale`. 255 rows. **Edit this file to change the model** |
| `capacity.py` | Dependency-free Python 3 (standard library only). It computes 238 derived quantities per scenario, validates the inputs (shares ≤ 1; fractions in [0, 1]), runs the sensitivity sweep and proves every assumption is used. It writes `capacity_output.md` |
| `capacity_output.md` | Generated, never hand-edited. It contains the headline, every derived quantity with its formula and three scenario values, ranked cost drivers, sensitivity, the B1 latency targets, the A6 template crosswalk, the usage check and the assumptions as read |

**Run.** `python3 docs/design/capacity/capacity.py` writes the output and prints it. `--quiet` writes only. `--check` exits 1 if the output is stale, so a CI hook can enforce regeneration (REQ-B2-02).

**Conventions** (also in the script header):
- Bytes are decimal (1 TB = 10¹² B). Node RAM is given in GiB and converted.
- `/s` values are means unless the id ends in `_peak`.
- Money is AWS us-east-1 on-demand list price over a 730-hour month. It excludes LLM tokens, people, support and egress to customers.
- AWS appears only as a dated, public, priced reference point for E4 constants. It is not a provider choice (Q-7; X3 decides).

**Stable ids.** Assumption ids and derived ids are a contract (CT-B2-1). Plane notes cite them, e.g. "`render_nodes` = 166 at the design point (B2)". When a plane row measures a better value, it proposes an `assumptions.csv` change through its register deltas. It never restates a different number in prose.

## 2. Findings: constants fetched in this row (E4)

### F1 — Web page bytes: Common Crawl's November 2026 crawl

**Claim:** The latest Common Crawl archive (CC-MAIN-2026-47) holds 2.20 billion pages, or 382.14 TiB of uncompressed content. Its WARC files are 87.78 TiB compressed and its WET (extracted text) files 6.03 TiB compressed. The pages come from 41.2 million hosts and 34.2 million registered domains.
**Status:** VERIFIED
**Evidence class:** E4 (an open crawl's published statistics)
**Evidence:** https://commoncrawl.org/blog/november-2026-crawl-archive-now-available: "contains 2.20 billion web pages (or 382.14 TiB of uncompressed content). Page captures are from 41.2 million hosts or 34.2 million registered domains"; the file table gives "WARC … 87.78", "WET … 6.03" (TiB, compressed). The post also says the fetch truncation limit is 5 MiB from March 2025. https://index.commoncrawl.org/collinfo.json gives the crawl window 2026-11-06T12:17:38 → 2026-11-19T07:53:09. Derived (E5):
- 87.78 TiB × 1.0995×10¹² ÷ 2.20×10⁹ = **43.9 KB per capture, compressed**. We use it as `html_transfer_bytes` and `raw_payload_bytes`.
- 382.14 TiB ÷ 2.20×10⁹ = **191 KB per capture, uncompressed** (a mean, including headers).
- 6.03 TiB ÷ 2.20×10⁹ = **3.0 KB of compressed extracted text per page**.

**Retrieved:** 2026-11-29T21:10:53Z (post); 2026-11-29T21:10:35Z (collinfo)
**Implication for the spec:** The raw payload per stored observation is ~44 KB compressed, so 10¹² stored versions ≈ 44 PB (§4.10). The mean uncompressed size (191 KB) and the median HTML transfer (22 KB, F2) are different statistics and must not be compared as if they were one.
**Outline delta:** EXTENDS meta-plan §3.5 (bytes per observation, which §3.5 lacked).

### F2 — Page weight and render time: HTTP Archive Web Almanac 2025

**Claim:** In 2025 the median mobile home page used 22 KB of HTML, 77 KB of CSS, 122 KB of fonts, 632 KB of JavaScript and 911 KB of images. The median mobile home page weighed 2.6 MB in total. 74% of desktop sites and 62% of phone sites have a "good" LCP (under 2.5 s), and 7% and 13% respectively are "poor" (over 4 s).
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- https://almanac.httparchive.org/en/2025/page-weight (chapter dated 2026/01/15): the median mobile home page used 22 KB of HTML, 77 KB of CSS, 122 KB of fonts, 632 KB of JavaScript and 911 KB of images; "The median mobile home page is 2.6 MB"; the chapter's percentile table gives p50 2,412 KB desktop / 2,164 KB mobile and p90 9,179 / 8,337 KB.
- https://almanac.httparchive.org/en/2025/performance: "For desktop websites, 74% achieve a good LCP, 18% need improvement, and 7% perform poorly. On phone devices, 62% … 25% … 13%".

**Retrieved:** 2026-11-29T21:11:19Z (page weight); 2026-11-29T21:15:10Z (performance)
**Implication for the spec:**
- A rendered fetch moves ~0.8 MB of non-image subresources (`render_extra_bytes`; images, fonts and media are blocked) against ~44 KB for a plain fetch.
- At a 12% render fraction, renders carry **52% of inbound bytes** (§4.2).
- LCP is a user-side metric. It anchors, but does not measure, a crawler's 6 s render service time (`render_service_s`, E5).

**Outline delta:** EXTENDS A6-027 (the render template gains a byte cost).

### F3 — Text and tokens per web document: FineWeb

**Claim:** FineWeb's `sample-10BT` subset has 14,868,862 rows for "around 10B gpt2 tokens" and 50.2 GB in memory. That is ~672 tokens and ~3.4 KB per row, metadata columns included. The full dataset is "more than 18.5T tokens" of cleaned, deduplicated English web text from Common Crawl.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- https://huggingface.co/datasets/HuggingFaceFW/fineweb/raw/main/README.md: "`sample-10BT`: a subset randomly sampled from the whole dataset of around 10B gpt2 tokens (27.6GB)"; "more than **18.5T tokens** (originally 15T tokens)".
- https://datasets-server.huggingface.co/size?dataset=HuggingFaceFW/fineweb: `sample-10BT` num_rows 14,868,862 and num_bytes_memory 50,181,099,480; `default` 25,886,364,489 rows.

**Retrieved:** 2026-11-29T21:11:19Z (card); 2026-11-29T21:11:45Z (size API)
**Implication for the spec:**
- FineWeb is *main text after aggressive filtering*. Our served Markdown keeps structure and links, so we size it above FineWeb: `text_bytes_per_doc` = 6 KB, which at 4.5 bytes/token is ≈ 1,333 tokens/doc (E5 on E4).
- This is the third-largest cost sensitivity (§7): halving or doubling it moves total cost −15% / +34% and GPU-hours −32% / +73%.

**Outline delta:** none (new input).

### F4 — GPU throughput and price: H100

**Claim:** An H100 SXM delivers 1,979 TFLOPS of BF16 *with sparsity*, so about 989 TFLOPS dense. It has 80 GB of memory at 3.35 TB/s. An AWS p5.48xlarge (8 × H100, 640 GiB GPU memory, 3,200 Gbit networking) lists at $55.04/h in us-east-1, i.e. $6.88 per GPU-hour.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- https://www.nvidia.com/en-us/data-center/h100/: "BFLOAT16 Tensor Core * 1,979 teraFLOPS", "FP8 Tensor Core * 3,958 teraFLOPS", "GPU Memory 80GB", "3.35TB/s", "* With sparsity".
- https://docs.aws.amazon.com/ec2/latest/instancetypes/ac.html: p5.48xlarge "8 x NVIDIA H100 GPU 640 GiB (8 x 80 GiB)", "3200 Gigabit".
- The AWS on-demand price map: p5.48xlarge $55.0400/h; g6e.xlarge (1 × L40S) $1.861/h.

**Retrieved:** 2026-11-29T21:12:35Z (NVIDIA, AWS specs); 2026-11-29T21:13:31Z (price map, `hawkFilePublicationDate` 2026-11-24T23:14:17Z)
**Implication for the spec:** GPU work is computed as FLOPs ÷ (989 TFLOPS × MFU). MFU (the achieved fraction of peak) is E5 per workload: 0.25 for batch embedding, 0.15 for extraction, 0.25 for the heavy reranker and 0.10 for the tiny light model. FP8 would double the peak and is an optimisation lever for K4, not a baseline.
**Outline delta:** EXTENDS §3.2.1 (the model-serving plane gains a sizing basis).

### F5 — Off-the-shelf model shapes (HD-9)

**Claim:** Qwen3-Embedding-0.6B is a 0.6B-parameter, 28-layer model with a 32k context and "user-defined output dimensions ranging from 32 to 1024" (MRL support), released under Apache-2.0. Qwen3-Reranker-0.6B has the same block configuration. The cross-encoder ms-marco-MiniLM-L6-v2 is a 6-layer, 384-hidden BERT, and its card reports 1,800 docs/s on a V100.
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/raw/main/README.md: "Number of Parameters: 0.6B", "Context Length: 32k", "Embedding Dimension: Up to 1024, supports user-defined output dimensions ranging from 32 to 1024"; the table marks "MRL Support: Yes".
- `config.json` for both models (https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/raw/main/config.json; https://huggingface.co/Qwen/Qwen3-Reranker-0.6B/raw/main/config.json): hidden 1024, 28 layers, 16 heads × 128, 8 KV heads, intermediate 3072.
- https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2/raw/main/config.json: 6 layers, hidden 384, intermediate 1536, 512 positions. Its README: "cross-encoder/ms-marco-MiniLM-L6-v2 | 74.30 | 39.01 | 1800", "Runtime was computed on a V100 GPU".
- Our arithmetic (E5) from the configs:
  - 28 × (1024·2048 + 2·1024·1024 + 2048·1024 + 3·1024·3072) = **4.40×10⁸** non-embedding parameters (`emb_params`);
  - 6 × (4·384² + 2·384·1536) = **1.06×10⁷** (`light_params`).

**Retrieved:** 2026-11-29T21:12:35Z (Qwen3 embedding card and config); 2026-11-29T21:21:19Z (Qwen3 reranker config; MiniLM config and card)
**Implication for the spec:**
- FLOPs per token = 2 × non-embedding params + attention (4 × layers × sequence × attention width): **1.19×10⁹ at 1,333 tokens** for embedding and 9.4×10⁸ at 256 tokens for the heavy reranker.
- The MiniLM card's V100 figure is the same order as our light-model estimate (16k pairs/s on an H100 at MFU 0.10), *if* an H100 is ~8× a V100. That ratio is an E5 assumption we did not read.
- These are example models that make the arithmetic concrete. H4/H5/G2 choose models, and X3 chooses serving technology.

**Outline delta:** CONFIRMS HD-9 (the arithmetic needs no trained model).

### F6 — Vector quantization and index memory formulas

**Claim:**
- Binary quantization converts float32 embeddings to 1 bit per dimension, "a 32x reduction in memory", and with rescoring preserves "up to ~96%" of retrieval performance (about 92% without). int8 scalar quantization is the rescoring representation.
- FAISS gives HNSW memory as (d × 4 + M × 2 × 4) bytes per vector with 4 ≤ M ≤ 64, gives RaBitQ as (d/8 + 8) bytes per vector, and notes that "all Faiss indexes are stored in RAM".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:**
- https://huggingface.co/blog/embedding-quantization (2024-03-22): "binary quantization refers to the conversion of the float32 values in an embedding to 1-bit values, resulting in a 32x reduction in memory"; "we are able to preserve up to ~96% of the total retrieval performance".
- https://raw.githubusercontent.com/wiki/facebookresearch/faiss/Guidelines-to-choose-an-index.md: "The memory usage is (_d_ * 4 + _M_ * 2 * 4) bytes per vector"; "yielding (_d_/8 + 8) bytes per vector".

**Retrieved:** 2026-11-29T21:12:35Z
**Implication for the spec:** At 1.06×10¹¹ vectors, the representations compare as follows (§4.7):

| Representation | Size |
|---|---|
| 1024-bit codes + 8 B overhead | 14.4 TB |
| int8 rescoring vectors | 108.5 TB |
| float32 | 434 TB |
| HNSW (M = 32) float32 | 461 TB |

The design keeps codes in RAM and rescoring vectors on NVMe outside T0 (D3). The HF figure was measured on full-dimension models. Binary at our 1024 dims needs a K1 recall check (RK-B2-2).
**Outline delta:** EXTENDS A6-096 (re-based, with the HNSW comparison).

### F7 — Machine shapes and prices (dated reference points)

**Claim:** AWS publishes the following shapes and us-east-1 on-demand Linux prices (price map published 2026-11-24):

| Instance | RAM | vCPU | Local NVMe | Read / write IOPS | Network | Price |
|---|---|---|---|---|---|---|
| r7i.48xlarge | 1,536 GiB | 192 | — | — | 50 Gbit | $12.7008/h |
| i4i.32xlarge | 1,024 GiB | 128 | 8 × 3,750 GB | 3.2M / 1.76M | 75 Gbit | $10.9824/h |
| i7ie.48xlarge | 1,536 GiB | 192 | 16 × 7,500 GB | 5.2M / 4.16M | 200 Gbit | $24.9504/h |
| c7i.48xlarge | 384 GiB | 192 | — | — | — | $8.568/h |
| x8g.48xlarge | 3,072 GiB | 192 | — | — | — | $18.7584/h |

The small shapes priced for v0 are r7i.2xlarge ($0.5292/h), i4i.2xlarge ($0.686/h, 1 × 1,875 GB), c7i.2xlarge ($0.357/h) and g6e.xlarge ($1.861/h).
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://docs.aws.amazon.com/ec2/latest/instancetypes/mo.html (r7i, x8g); https://docs.aws.amazon.com/ec2/latest/instancetypes/so.html (i4i: "8 x 3750 GB NVMe SSD 3,200,000 / 1,760,000"; i7ie: "16 x 7500 GB NVMe SSD 5,200,000 / 4,160,000"); the price map at https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/US%20East%20(N.%20Virginia)/Linux/index.json (gzip JSON; fields `price`, `Memory`, `vCPU`).
**Retrieved:** 2026-11-29T21:12:35Z (spec pages); 2026-11-29T21:13:31Z (price map)
**Implication for the spec:**
- Serving RAM costs ≈ **$6.04 per GiB-month** on r7i (12.7008 × 730 ÷ 1,536), CPU included, or $4.46 on x8g.
- Every byte per document across 10¹¹ docs is 100 GB per replica. At five replicas that is 0.5 TB, or ≈ $3k/month of RAM per byte per doc.
- NVMe IOPS are not binding at the design point (≤ 8% utilisation, §4.7).

**Outline delta:** none (reference prices; K4 replaces them with committed prices).

### F8 — Object storage, request and transfer prices

**Claim:**
- **Storage, standard class:** $0.023 / $0.022 / $0.021 per GB-month (first 50 TB / next 450 TB / over 500 TB).
- **Storage, other classes:** Standard-IA $0.0125; Intelligent-Tiering Archive Instant Access $0.004; Express One Zone $0.11.
- **Requests, standard class:** PUT $0.005 per 1,000; GET $0.004 per 10,000.
- **Express One Zone requests and data:** GET $0.00003 per 1,000; PUT $0.00113 per 1,000; upload $0.0032/GB; retrieval $0.0006/GB.
- **Transfer:** inter-region us-east-1 → EU (Ireland) $0.02/GB; inbound inter-region $0.00/GB; internet egress $0.09 → $0.05/GB by volume tier.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** The AWS Price List bulk offers https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-east-1/index.json (publicationDate 2026-11-29T21:06:59Z) and https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/us-east-1/index.json (publicationDate 2026-11-19T10:58:41Z), parsed mechanically. The price descriptions give S3 Standard storage at $0.021 per GB-month over 500 TB; GET and other requests at $0.004 per 10,000; Express One Zone storage at $0.11 per GB-month; Intelligent-Tiering Archive Instant Access storage at $0.004 per GB-month; and data transfer from US East (Northern Virginia) to EU (Ireland) at $0.02 per GB.
**Retrieved:** 2026-11-29T21:13:59Z (S3); 2026-11-29T21:14:20Z (data transfer)
**Implication for the spec:**
- **Content store:** at 36.8k GET/s the monthly request bill ($38.7k) is **2.6× the storage bill** ($14.7k). Cache hit rate and object packing matter more than storage class (D10).
- **Crawl history:** a cold class after 30 days cuts its cost by ~4× (D6).
- **Not read:** the per-object monitoring fees of Intelligent-Tiering. Packing makes them small (RK-B2-5).

**Outline delta:** none.

### F9 — Little's law

**Claim:** In a stationary system, the long-term average number of customers (L) equals the long-term average effective arrival rate (λ) times the average time a customer spends in the system (W): L = λW. The relation is "not influenced by the arrival process distribution, the service distribution, the service order".
**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://en.wikipedia.org/wiki/Little%27s_law (lead section).
**Retrieved:** 2026-11-29T21:12:35Z
**Implication for the spec:** Concurrency figures are computed as λ × W and then multiplied by an explicit burst factor: render contexts, fetch connections, live fetches, concurrent Agent runs. L = λW gives the *mean*. Peaks need the factor, and machine counts need memory and CPU per unit (A6-027's caveat).
**Outline delta:** CONFIRMS A6-027 (the method).

### F10 — No fetched fetch-success-rate figure

**Claim:** No source read in this row gives the ratio of fetch attempts to successful fetches.
**Status:** INACCESSIBLE
**Evidence class:** E4 (attempted)
**Evidence:** https://commoncrawl.github.io/cc-crawl-statistics/plots/crawlmetrics returned **HTTP 404** ("Page not found · GitHub Pages").
**Retrieved:** 2026-11-29T21:18:36Z
**Implication for the spec:** `attempts_per_success` = 1.25 stays an E5 assumption (errors, timeouts, retries, robots denials and redirect hops). C4 must measure it.
**Outline delta:** none.

## 3. Populations (separate, with units; REQ-A7-05)

These are **different populations**. None is derived from another by ratio. The only relations between them are the explicit flows in §4 (for example, a refresh fetch is a fetch *of* a served doc).

| Population | Unit | v0 | prior (A6) | design point | Kind | Worksheet id |
|---|---|---|---|---|---|---|
| Tracked URLs (frontier) | URLs | 10⁷ | 2×10¹⁰ | **2×10¹²** | E1 (Exa "2T", 2026-10; 01_A7 F22) | `tracked_urls` |
| Fetch attempts/day (incl. retries, errors, redirect hops) | attempts/day | 3.2×10⁵ | 1.0×10⁸ | **9.55×10⁹** (110,574/s) | E5 | `attempts_per_day` |
| Successful fetches/day (= web docs processed/day) | fetches/day | 2.6×10⁵ | 8.0×10⁷ | **7.64×10⁹** (88,459/s) | E5 | `success_per_day` |
| … of which refreshes of served docs | fetches/day | 2.1×10⁵ | 5.1×10⁷ | 5.14×10⁹ | E5 | `refresh_per_day` |
| … of which discovery (outside the served set) | fetches/day | 5.0×10⁴ | 2.9×10⁷ | 2.50×10⁹ | E5 | `discovery_fetch_per_day` |
| Rendered fetches/day | renders/day | 3.1×10⁴ | 9.6×10⁶ | **9.17×10⁸** (10,615/s) | E5 | `rendered_per_day` |
| Observation rows/day (fetches + vendor rows) | rows/day | 2.6×10⁵ | 1.0×10⁸ | 7.84×10⁹ | E5 | `obs_rows_per_day` |
| Crawl-history rows retained | rows | 7.7×10⁶ | 1.8×10¹⁰ | **1.41×10¹²** | E5 | `history_rows` |
| Payload-bearing versions retained (= Snapshot versions) | versions | 5.9×10⁶ | 1.2×10¹⁰ | **1.10×10¹²** | E5 | `history_payload_rows` |
| Served docs, by value tier | docs | 1×10⁵ / 4×10⁵ / 4.5×10⁶ | 2×10⁷ / 8×10⁷ / 9×10⁸ | **2×10⁹ / 8×10⁹ / 9×10¹⁰** (T0/T1/T2) | E1 total (CL-008); E5 split | `served_t0…t2` |
| Docs (re-)embedded/day | docs/day | 6.2×10⁴ | 1.9×10⁷ | 1.79×10⁹ | E5 | `docs_embedded_per_day` |
| Tokens per doc | tokens | 1,333 | 1,333 | 1,333 | E5 on E4 (F3) | `tokens_per_doc` |
| Passages per doc (content-level) | passages | 5.2 | 5.2 | 5.2 | E5 | `passages_per_doc` |
| Indexed vectors (T0 4/doc; T1, T2 1/doc) | vectors | 5.3×10⁶ | 1.06×10⁹ | **1.06×10¹¹** | E5 | `vectors_total` |
| Bytes per vector | bytes | 136 code + 1,024 rescore | same | same | E4 formats (F5, F6) | `code_bytes_*`, `rescore_bytes_*` |
| Postings | postings | 2.3×10⁹ | 4.5×10¹¹ | **4.5×10¹³** | E5 | `postings_total` |
| Content store (per region) | bytes | 17.5 GB | 3.5 TB | **350 TB** | E5 | `content_store_region` |
| Feature-store rows (URLs + hot frontier + hosts) | rows | 7.3×10⁶ | 1.7×10⁹ | 1.67×10¹¹ | E5 | `feature_rows` |
| KE entities | entities | 10⁴ | 3×10⁸ | **3×10⁹** | E5 on E1 vertical counts | `entities` |
| KE claims (stock) | claims | 10⁶ | 3×10¹⁰ | **3×10¹¹** | E5 inside E3 "hundreds of billions" | `ke_claims` |
| KE evidence rows | rows | 2×10⁶ | 6×10¹⁰ | 6×10¹¹ | E5 | `ke_evidence_rows` |
| KE entity revisions retained | revisions | 3.7×10⁴ | 1.1×10⁹ | 1.1×10¹⁰ | E5 | `ke_revisions` |
| KE claim rows written/day | claims/day | 2.6×10⁵ | 1.8×10⁸ | 8.64×10⁹ (100k/s) | E5 | `ke_claims_written_per_day` |
| External API requests/s (mean / peak) | req/s | 5 / 15 | 2,000 / 10,000 | **4,000 / 10,000** | E5 anchored on E1 (≈770 req/s, 2026-10) | `ext_req_per_s`, `ext_peak` |
| Retrieval executions/s (mean / peak) | exec/s | 5.2 / 15.5 | 2,183 / 10,916 | **4,176 / 10,439** | E5 | `exec_total`, `exec_peak` |
| KE queries/s (mean / peak) | queries/s | 1 / 3 | 20,000 / 100,000 | 3,000 / 7,500 | E3 "thousands" (CL-003); prior A6-135 | `ke_qps` |
| Concurrent Agent runs | runs | 0.45 | 180 | 360 | E5 (Little's law) | `agent_concurrent` |
| Active Websets searches | searches | 1 | 1,000 | 1,000 | E5 (meta-plan §3.5) | `websets_active` |
| Active monitors / runs per second | monitors; runs/s | 10 / 1.2×10⁻⁴ | 10⁵ / 1.16 | 10⁶ / 11.6 | E5 | `monitors_active`, `monitor_runs_per_s` |
| LLM tokens/day (agentic + synthesis) | tokens/day | 9.5×10⁸ | 4.8×10¹¹ | **8.0×10¹¹** | E5 | `llm_tokens_per_day` |

**Requests and executions are different populations.**
- A *request* is one external API call. A *retrieval execution* is one pass of candidate generation over the served indexes.
- A deep request runs 5–15 executions. An Agent run runs ~40.
- A result-cache hit runs none.

At the design point, 4,000 req/s become 4,176 executions/s: deep loops and jobs add executions, and the cache removes some. The executions are what the serving indexes see (§4.9).

**QPS by tier and surface** (design point, mean; peak = ×2.5):

| Surface / tier | Requests/s | Executions/s | Cascade | Notes |
|---|---|---|---|---|
| Search `lite` (+ legacy instant/fast) | 1,000 | 900 | light 20 | cache-only, no live fetch (E2) |
| Search `auto` (+ legacy neural/keyword/hybrid) | 1,800 | 1,620 | light 50 → heavy 15 | the dominant agent workload: highlights + `objective` (09_A8) |
| Search `deep-lite` | 120 | 600 | full, ×5 | 5 executions per request |
| Search `deep` (+ deep-reasoning) | 40 | 600 | full, ×15 | 15 executions per request |
| Answer | 160 | 144 | full | plus synthesis tokens |
| Contents | 800 (4,000 URLs/s) | — | — | 85% from the store; 15% live fetch |
| Find Similar | 20 | 20 | none | stored-vector kNN |
| Agent (starts) | 2 | 80 | full | 360 concurrent runs |
| Websets (active searches) | 18 mutations/s | 200 | full | 1,000 active |
| Monitors | 2 API calls/s | 11.6 | full | 10⁶ active, daily |
| Other calls (lists, gets, keys) | 38 | — | — | `mix_other` = 0.95%; no retrieval |
| **Total** | **4,000** | **4,176** | | |

## 4. Derivations (arithmetic shown; design point unless stated)

### 4.1 Frontier storage (A6-019, re-based)

- **All tracked URLs at the hot byte rate:** 2×10¹² URLs × 200 B = **400 TB** (`frontier_all_hot_bytes`). That is why the frontier is tiered.
- **Hot tier** (URLs due within a 7-day horizon): 9.55×10⁹ attempts/day × 7 = 6.69×10¹⁰ URLs; × 200 B = **13.4 TB** (`frontier_hot_bytes`), in the KV tier.
- **Cold tier:** 2×10¹² × 60 B = **120 TB** (`frontier_cold_bytes`), columnar on object storage.
- **Seen-set Bloom filter at 1% FPR:** 2×10¹² × (−ln 0.01 ÷ (ln 2)²) bits ÷ 8 = 2×10¹² × 9.59 ÷ 8 = **2.40 TB** (`bloom_bytes`). It is a pre-filter only; an exact store decides.
- **Simhash tables:** 10¹¹ × 8 B × 4 permuted copies = **3.2 TB** (`simhash_bytes_total`).
- **Feature store:** (10¹¹ + 6.69×10¹⁰) × 64 B + 3×10⁸ hosts × 1 KB = **11.0 TB** (`feature_store_bytes`).
- **Lower bound on active hosts:** 110,574 attempts/s ÷ 1 fetch/s/host = **≥ 1.1×10⁵ hosts** active at once (`active_hosts_min`). For scale, Common Crawl's 2.2B-page crawl touched 41.2M hosts (F1). Throughput comes from host breadth, so the scheduler keeps 10⁵+ host queues hot.

### 4.2 Fetch bandwidth

- **Plain fetches:** 88,459 successful fetches/s × 44 KB = 3.89 GB/s.
- **Renders:** 10,615 renders/s × 800 KB × (1 − 0.5 cache) = 4.25 GB/s.
- **Total:** **8.14 GB/s = 65.1 Gbit/s mean; 84.6 Gbit/s peak** (×1.3), or **703 TB/day** (`fetch_gbps`, `fetch_bytes_per_day`).
- **Renders are 12% of fetches but 52% of inbound bytes.**
- **Fleet:** the fetch fleet itself is small. CPU bound: (143,746 background + 2,725 live) attempts/s at peak × 8 ms ÷ (192 × 0.6) = 10.2, so **11 nodes**. Connection bound: 146k open connections (Little's law at 1 s) ÷ 20k per node = 8 (`fetch_nodes`).
- **Cost:** inbound transfer is free in F8's price list. NAT and egress-proxy processing charges were not read (open question 6).

### 4.3 Render-fleet concurrency (Little's law; A6-027 re-based)

- **Rate:** 7.64×10⁹ × 0.12 = 9.17×10⁸ renders/day = **10,615 renders/s**.
- **Concurrency:** L = λW = 10,615 × 6 s = **63,690** concurrent browser contexts. With ×1.5 burst headroom, **95,536** are provisioned (`render_concurrency_peak`).
- **Contexts per node:** min(384 GiB × 0.75 ÷ 0.5 GiB, 192 vCPU ÷ 0.3) = min(576, 640) = 576.
- **Nodes:** 95,536 ÷ 576 = **166 render nodes**, $1.04M/month: 13% of cost, and the largest CPU line.
- **Lever:** halving the render fraction saves 6% of total cost (§7). Render escalation therefore needs a budget and an alarm (REQ-B2-07).

### 4.4 Ingest throughput per stage (docs/s, mean)

| Stage | Rate | Basis | Sizing consequence |
|---|---|---|---|
| Fetch attempts | 110,574/s | attempts ÷ 86,400 | 11 fetch nodes |
| Successful fetches → observation commits | 88,459/s (+2,315/s vendor rows = 90,774 rows/s) | INV-1: every observation is committed | Commit path must take ~10⁵ rows/s with batching. At 64 MiB packs this is ~47 object PUTs/s |
| Parse, extract, classify | 88,459 docs/s | × (25 + 5) ms CPU = 2,654 vCPU | **30 processing nodes** at peak |
| Change detection (simhash) | 88,459 lookups/s | KV, 3.2 TB of tables | Batched lookups, never one RPC per fetch |
| Embedding | **20,668 docs/s = 3.54×10⁷ tokens/s** | (5×10⁸ admits + 1.29×10⁹ changed)/day | §4.5 |
| Model-based claim extraction | 8,846 docs/s | 10% of processed | §4.5 |
| Claim rows written | 100,033/s | 8,846 × 10 + vendor rows × 5 | KE commit path (F-stream) |
| Serving-index upserts (new + changed) | 20,668 docs/s | = embedding rate | G5 publication |
| Metadata-only index touches (unchanged refreshes) | 44,643 docs/s | `observedAt`, freshness fields | A cheap update path that rewrites no vectors |

**L1 freshness budget** (crawl → retrievable, p50 target ≤ 300 s, against Exa's ≈ 3 min, E1):
- the allocation is queue 20 s + parse 30 s + embed batch window 60 s + commit 30 s + publish 60 s = **200 s, leaving 100 s of slack** (`bud_l1_*`);
- the p99 target is ≤ 30 min;
- these replace A6-006's illustrative split, and they are critical-path allocations, not additive percentiles.

### 4.5 GPU-hours/day for embedding and passage work

**Write path: embedding** (`embed_gpu_h_day`).
- **Tokens/day** = Σ_tier (refresh × change fraction + admits × tier share) × 1,333 tokens × passes:
  - T0: (2×10⁹ × 0.25 + 5×10⁸ × 0.02) × 1,333 × 2 = 1.36×10¹²;
  - T1: (1.14×10⁹ × 0.25 + 4×10⁷) × 1,333 = 4.34×10¹¹;
  - T2: (2×10⁹ × 0.25 + 4.5×10⁸) × 1,333 = 1.27×10¹²;
  - total **3.06×10¹² tokens/day**.
- **FLOPs/token** = 2 × 4.40×10⁸ + 4 × 28 × 1,333 × 2,048 = 8.81×10⁸ + 3.06×10⁸ = **1.19×10⁹**.
- **GPU time** = 3.06×10¹² × 1.19×10⁹ ÷ (9.89×10¹⁴ × 0.25) = 1.47×10⁷ GPU-s = **4,081 GPU-h/day** (≈ 170 GPUs continuously; $854k/month).

**Write path: claim extraction** (`ke_gpu_h_day`).
- 7.64×10⁸ docs/day × 2 × 1.5×10⁹ params × (1,333 + 200) tokens = 3.51×10²¹ FLOPs.
- ÷ (9.89×10¹⁴ × 0.15) = 2.37×10⁷ GPU-s = **6,583 GPU-h/day** (≈ 274 GPUs; $1.38M/month).
- This is the **single largest GPU line**.

**Full re-embed** (model migration; A6-066 template).
- Tokens: 2×10⁹ × 1,333 × 2 + 8×10⁹ × 1,333 + 9×10¹⁰ × 1,333 = **1.36×10¹⁴**.
- × 1.19×10⁹ FLOPs/token ÷ 2.47×10¹⁴ FLOP/s per GPU ÷ 3,600 s/h = **181,309 GPU-h** (the worksheet uses unrounded inputs): **45 h on 4,000 GPUs**, **354 h (14.8 days) on 512**, **$1.25M** at list price (`backfill_*`).

**Read path: passage work and reranking** (`read_gpu_*`).
- **Light cross-encoder** (1.06×10⁷ params; 2.36×10⁷ FLOPs/token at 256 tokens):
  - 180,779 pairs/s × 256 tokens;
  - plus highlight scoring of every passage of each returned result: 1,726 highlight requests/s × 10 results × 1,333 tokens = 2.30×10⁷ tokens/s;
  - at MFU 0.10 that is **16.5 GPUs busy**.
- **Heavy reranker** (0.6B; 9.40×10⁸ FLOPs/token at 256 tokens) over 48,834 pairs/s, plus query encoding of 4,176 executions/s × 32 tokens, at MFU 0.25: **48.0 GPUs busy**.
- **Mean busy:** 64.5 GPUs. × 2.5 peak ÷ 0.6 headroom gives **229 GPUs in the primary region + 41 in the EU = 270 provisioned** ($1.36M/month).
- **Per full-cascade execution:** 3.05 ms light + 14.6 ms heavy = **17.6 ms of GPU**. This fits the auto budget's 40 ms + 120 ms allocations (`bud_auto_light`, `bud_auto_heavy`). Running the heavy model over all 50 candidates would cost 48.6 ms/execution and ~3× the heavy GPU fleet.

**Total:** 10,664 GPU-h/day on the write path + 270 × 24 on the read path = **17,144 GPU-h/day** (`gpu_h_day_total`).

### 4.6 Content store: size and request rate

- **Bytes per doc:** 6,000 B ÷ 3 + 1,500 B of extras = **3.5 KB/doc**.
- **Size:** × 10¹¹ = **350 TB per region**, 700 TB for two regions (`content_store_region`).
- **Reads** (`content_reads_per_s`): 900 × 20 (lite) + 3,256 × 50 (full cascade) + 4,000 Contents URLs × 0.85 = **184,179 reads/s**. The rerankers read content from the store, never from postings (04_A4 F3; 12_B4 R-3).
- **Behind an 80%-hit cache** (17.5 TB of NVMe per region, 5% of the store): **36,836 GET/s** (`content_gets_per_s`).
- **Cost:**
  - standard class: $14.7k of storage + 36,836 × 2.628×10⁶ s ÷ 1,000 × $0.0004 = $38.7k of GETs, so **$53.4k/month**;
  - express class: $77k + $2.9k + $0.2k = **$80.1k/month**.

  Express buys first-byte latency, not savings (D10).

### 4.7 Index memory per tier (lexical + vector + metadata), plus replicas

**Per-doc bytes** (`lex_bytes_*`, `code_bytes_*`, `rescore_bytes_*`):
- Lexical: 450 postings × 2 B × 1.1 = 990 B. T0 adds positions: 1,333 × 1.5 B = 2,000 B, for **2,990 B**.
- Codes: (1024 bits ÷ 8 + 8 B) = 136 B per vector. T0 has 4 vectors, so 544 B.
- Rescoring: 1,024 int8 bytes per vector. T0 has 4 vectors, so 4,096 B.
- Metadata and filter columns: 96 B.

| Tier | Docs | RAM bytes/doc | NVMe bytes/doc | RAM per replica | NVMe per replica | Node type | Shards per replica |
|---|---|---|---|---|---|---|---|
| T0 (head: positions; passage vectors; rescoring in RAM) | 2×10⁹ | 7,726 | 0 | 15.5 TB | 0 | r7i.48xlarge | 14 |
| T1 (torso: rescoring on NVMe) | 8×10⁹ | 1,222 | 1,024 | 9.78 TB | 8.19 TB | i4i.32xlarge | 13 |
| T2 (tail: postings and rescoring on NVMe) | 9×10¹⁰ | 232 | 2,014 | 20.9 TB | 181.3 TB | i4i.32xlarge | 28 |
| **Replica** | 10¹¹ | 461 avg | 1,895 avg | **46.1 TB** | **189.5 TB** | | **55** |

- **Replicas:** 3 primary + 2 EU per tier. These are availability minimums; CPU needs only 2 (§4.9).
- **All replicas:** **230.5 TB RAM, 947 TB NVMe, 275 nodes, $2.29M/month** (`index_*_all`, `cost_index_fleet`).
- **NVMe IOPS utilisation at peak:** 4.6% (T1) and 7.4% (T2) of i4i's 3.2M read IOPS. NVMe residence is capacity-bound, not IOPS-bound.

**Comparisons** (one copy, 10¹¹ docs or 1.06×10¹¹ vectors):

| Structure | Size | Note |
|---|---|---|
| All postings | 103 TB | Exa's halved BM25 figure of 0.9 TB per 10⁹ docs gives ≈ 90 TB (E1 comparison, 01_A7 F21) |
| 1024-bit codes | 14.4 TB | |
| int8 rescoring vectors | 108.5 TB | |
| float32 vectors | 434 TB | |
| HNSW (M = 32) | 461 TB | |

### 4.8 KE storage

- **Tables** (`ke_table_bytes`): 3×10¹¹ claims × 120 B = 36 TB; 6×10¹¹ evidence × 48 B = 28.8 TB; 1.09×10¹⁰ revisions × 2 KB = 21.9 TB. Total **86.7 TB** of columnar tables, $1.8k/month of storage.
- **Query-engine hot set per replica** (`ke_hot_bytes`): 3×10⁹ entities × (1,024 + 300) B = 3.97 TB, plus 3×10¹¹ claims × (0.2 × 2 × 16 + 24) B = 9.12 TB. Total **13.1 TB**, which means **12 nodes per replica**.
- **Load:** 7,500 KE queries/s at peak × 3 backends × 4 shards = 90,000 sub-requests/s × 2 ms = 180 vCPU-s/s. One replica can absorb 1,152 vCPU-s/s, so the KE fleet is RAM-bound: **60 nodes** across 3 + 2 replicas, **$556k/month**.
- **The prior scenario** (20k entity lookups/s, ×5 peak) is CPU-bound instead: 11 primary replicas. The KE query engine's cost scales with QPS × fan-out, and partition pruning (`ke_shards_touched`) is the lever.

### 4.9 Serving shards and replicas for target QPS and latency

- **Shard capacity** (`shard_capacity_*`): 192 vCPU × 0.5 × 1000 ÷ 20 ms = 4,800 shard-queries/s for a T0 node; 6,400 for T1; 4,267 for T2 (128 vCPU, 15 ms).
- **Primary peak per tier:** 10,439 executions/s × 0.85 × touch probability (T2 0.7). For T0 that is 8,873 ÷ 4,800, so **2 replicas for CPU and 3 for availability**. CPU first binds at ≈ 1.6× the design-point QPS, and adding replicas then scales linearly.
- **Fan-out:** 14 + 13 + 28 × 0.7 = **46.6 shard RPCs per execution**; 486k shard RPCs/s at peak (`shard_rpcs_peak`).
- **Tail:** P(all touched shards answer within their own p99) = 0.99^46.6 = **62.6%** (`p_all_shards_on_time`; A6-106 template). Without mitigation, one execution in three waits on at least one straggler. Each shard therefore gets a sub-deadline inside the 150 ms retrieval allocation, plus hedged requests to a second replica after the shard's p95 and fusion without late shards under `PARTIAL_RESULTS` (D7; B1 §4.1).
- **Latency budgets** (p50 critical-path allocations, server-side):
  - **auto:** admit 10 + route 5 + query embed 15 + retrieve 150 + fuse 5 + content reads 60 + light rerank 40 + heavy rerank 120 + hydrate/highlights 100 + serialize 20 = **525 ms**, against a 1,000 ms target (475 ms of slack for queueing, synthesis hand-off and variance).
  - **lite:** **188 ms against 200 ms**, only 12 ms of slack. Lite therefore cannot wait for NVMe-resident T2 by default: it queries T0+T1 first and touches T2 only when they under-fill (`tier_touch_t2` = 0.7 overall; RK-B2-6).

### 4.10 Crawl history, Snapshot versions and other storage

- **Growth:** payload rows/day = 2.5×10⁹ discovery + 5.14×10⁹ refreshes × (1 − 0.3 byte-identical) = **6.10×10⁹**. × 44 KB = 268 TB/day, plus 7.84×10⁹ rows × 400 B of metadata = 3.1 TB/day, for **271.5 TB/day** (`history_growth_per_day`).
- **Stock at 180-day retention:** **1.10×10¹² payload-bearing versions and 1.41×10¹² observation rows = 48.9 PB** (`history_bytes`).
  - Hot (30 days): 8.15 PB × $0.021/GB = $171k/month.
  - Cold: 40.7 PB × $0.004/GB = $163k/month.
  - PUTs of 64 MiB packs: $0.6k.
  - Total **$335k/month** (`cost_history`).
- **Snapshot version index:** 1.10×10¹² × 40 B = **43.9 TB** (KV).
- **Lazy re-parse for Snapshot** (D6): a snapshot read re-parses the stored raw payload instead of storing parsed text per version. Re-parsing 50 candidates per snapshot query at 25 ms costs 1.25 vCPU-s per query, ~60 vCPUs at 50 snapshot QPS. Storing parsed text per version would cost +3.9 PB.
- **KV state:** one copy totals **73.9 TB** (frontier hot + Bloom + simhash + features + version index). × 3 replicas on i4i nodes = **12 nodes**, $96k/month.
- **Object storage, all classes and regions:** **49.8 PB** (`object_storage_bytes`). All stored bytes including serving copies: **51.2 PB** (`storage_total_bytes`).

### 4.11 Cross-region replication volume

- **Daily volume** per secondary region (`repl_bytes_per_day`): 1.79×10⁹ new + changed docs/day × (3.5 KB content + 2.36 KB of index rows) = 10.5 TB, plus 8.64×10⁹ claim rows × 120 B = 1.0 TB. Total **11.5 TB/day = 1.06 Gbit/s mean**, $7.0k/month at $0.02/GB.
- **Rows or segments:** shipping built segments at a 2.5× merge amplification would cost ~$17k/month. The choice is therefore made on consistency and compute (D8), not on transfer price.
- **Seeding a new read region:** 350 TB content + 46 TB RAM image + 190 TB NVMe image + 13 TB KE = **599 TB**. That is **13.3 h at 100 Gbit/s** and ≈ $12k one-time. Exa's "Petabytes of data, maintained in real time" (04_A4 F18) is the same order (E1, comparison only).

### 4.12 Headline cost drivers (K4 refines)

| Rank | Driver | $/month | Share | Lever (sensitivity, §7) |
|---|---|---|---|---|
| 1 | Serving-index fleet (275 nodes) | $2.29M | 28% | tier residence (`lex_ram_t2` +56% if in RAM); replicas; `code_bits` |
| 2 | Claim-extraction GPUs | $1.38M | 17% | `ke_extract_params` (−10% / +28%); `ke_extract_fraction` (−8% / +17%) |
| 3 | Read-path GPUs (270) | $1.36M | 16% | `cands_heavy_auto` (−6% / +20%); peak factor; QPS |
| 4 | Render fleet (166 nodes) | $1.04M | 13% | `render_fraction` (−6% / +13%) |
| 5 | Embedding GPUs | $854k | 10% | tokens per doc; `change_fraction`; MFU |
| 6 | KE query fleet (60 nodes) | $556k | 7% | hot-set bytes; replicas |
| 7 | Crawl history (48.9 PB) | $335k | 4% | cold class; retention; byte-identical dedup |
| 8 | Fetch + processing + gateway (42 nodes) | $263k | 3% | parse CPU |
| 9 | KV state (12 nodes) | $96k | 1% | version-index bytes |
| 10 | Content store + cache | $70k | 1% | cache hit rate; packing |
| 11 | Cross-region transfer | $7k | 0% | rows, not segments |
| 12 | Other storage | $5k | 0% | — |
| | **Total (excl. LLM tokens)** | **$8.25M** | | **$0.79 per 1k requests** |
| | **LLM tokens** | **8.0×10¹¹ tokens/day** | unpriced | Websets verification (2.0×10⁶ tok/s) and deep loops (4.8×10⁶ tok/s) dominate |

## 5. Decisions the numbers force

Every decision below is **PROPOSED (E5)**. Plane rows may revise the parameters it rests on through `assumptions.csv` without reopening the decision itself.

### D1 — The design-point workload: 4,000 req/s mean and 10,000 peak, with an explicit surface mix

**Decision:** The design point serves 4,000 external requests/s on average with a 2.5× peak, using the §3 surface mix. Retrieval executions (4,176/s mean, 10,439/s peak) are the load unit the serving indexes are sized for.
**Status:** PROVISIONAL (q-candidate 1)
**Evidence class:** E5 anchored on E1 and E3
**Evidence:**
- Exa: ~2×10⁹ requests/month ≈ 770 req/s mean over all endpoints (2026-10; 04_A4 F9; CL-042).
- KE–Query posting: "thousands of queries per second" (E3; CL-003).
- No Exa class or surface mix exists (12_B4 OQ-B4-1). The SDK default is text and the MCP default is highlights (09_A8 F5; REQ-A8-05).

**Options considered:**
- (a) Exa's current mean (770/s);
- (b) ~5× growth headroom (4,000/s);
- (c) the top of §3.5 (10⁴/s sustained).

**Why not the others:**
- (a) leaves no growth room at the design point.
- (c) with a 2.5× peak means 25k/s. That moves read GPUs and LLM tokens by 2–3× on an assumption with no evidence.
- (b) sits inside §3.5 and keeps the peak at A6's 10k.

**Invariant:** Capacity is sized on executions, not requests. A surface that adds internal executions (deep, jobs) declares how many.
**Failure mode:** The real mix is deep-heavy. Each deep request costs 15 executions, so 3% more deep traffic adds ~12% executions. *Mitigation:* the B1 D7 per-class buckets cap it, and K1 measures the real mix.
**Implication for the spec:** H2 and J1 size admission on per-class executions, and requests and executions are quoted as separate numbers.
**Outline delta:** EXTENDS meta-plan §3.5 (the QPS row becomes requests vs executions per surface).

### D2 — A refresh portfolio by value tier, plus an explicit discovery budget

**Decision:**
- T0 (2% of served docs) is refreshed daily, T1 (8%) weekly and T2 (90%) every 45 days.
- Discovery fetches outside the served set get 2.5×10⁹/day.
- Total: 7.64×10⁹ successful fetches/day.

**Evidence class:** E5 (A6-026 template) over E1 scale
**Evidence:**
- A daily refresh of 10¹¹ docs would need 1.45M attempts/s (`daily_full_refresh_attempts_per_s`). At our budget one sweep of the whole set takes 13 days (`sweep_days`).
- Exa's pipeline target is 10¹⁰ pages/day (E1; 01_A7 F15). The KE input is "100k docs/s" ≈ 8.6×10⁹/day (E3).

**Options considered:**
- (a) uniform refresh;
- (b) the value-tiered portfolio;
- (c) change-rate-only scheduling with no tiers.

**Why not the others:**
- (a) is infeasible: it needs 13× more fetches.
- (c) ignores value. HD-12 and C2 combine value × change rate. The tiers here are the capacity envelope that C2's scheduler must fit inside.

**Invariant:** The scheduler's total attempt rate stays within `attempts_per_s × fetch_peak_factor`. Per-tier refresh quotas are configuration.
**Failure mode:** A news surge exhausts T0's quota. *Mitigation:* the fresh lane borrows from the discovery budget first and from T2 refresh second.
**Implication for the spec:** C2 owns per-URL priority inside these quotas. B3's freshness lanes name their clock.
**Outline delta:** CONFIRMS meta-plan §2.1 consequence 3 (freshness is a portfolio).

### D3 — Dense vectors: 1024-bit codes in RAM everywhere; rescoring vectors in RAM only for the head

**Decision:**
- Every indexed vector keeps a 1024-bit binary code plus 8 B of overhead (136 B) in RAM for candidate generation.
- An int8 1,024-d rescoring vector is kept in RAM for T0 and on NVMe for T1 and T2.
- T0 indexes 4 vectors per doc (doc + passages, for factual lookup, 12_B4 QC-03). T1 and T2 index 1.

**Evidence class:** E5 on E4 (F5, F6)
**Evidence:**
- Codes cost 14.4 TB per copy, rescoring vectors 108.5 TB, float32 434 TB and HNSW 461 TB (§4.7).
- Rescoring preserves up to ~96% of retrieval quality (F6).
- Moving T1's rescoring vectors into RAM costs +18% RAM and +3% total (§7).

**Options considered:**
- (a) HNSW over float32;
- (b) IVF/PQ codes;
- (c) binary codes + rescoring, with residence by tier;
- (d) Exa's 256-d binary Matryoshka codes (E1 comparison, 04_A4 F4).

**Why not the others:**
- (a) needs 461 TB of RAM per copy.
- (b) remains a G3 option at similar bytes.
- (d) cuts code RAM by 75% (`code_bits` = 256: −22% RAM, −7% cost), but it relies on a model trained for truncation. Under HD-9, truncating an off-the-shelf MRL model to 256 dims is allowed (F5), yet unmeasured (RK-B2-2).

**Invariant:** A candidate is never returned on its binary score alone. It is rescored with the rescoring vector or reranked.
**Failure mode:** Binary-code recall collapses on some slice. *Mitigation:* raise the over-fetch, or raise the code to 2 bits per dimension (+29% RAM, +9% cost). The K1 slice gate catches it.
**Implication for the spec:** G2 and G3 adopt these byte budgets as upper bounds (REQ-B2-04).
**Outline delta:** EXTENDS A6-096.

### D4 — Lexical postings: head and torso in RAM, tail on NVMe

**Decision:** T0 and T1 postings are RAM-resident; T0 also indexes positions. T2 postings live on NVMe with block-max metadata in RAM.
**Evidence class:** E5
**Evidence:** All postings in RAM would take 103 TB per copy. T2-in-RAM costs **+193% RAM and +56% total** (§7 rank 2). NVMe IOPS sit at 7.4% at peak (§4.7).
**Options considered:**
- (a) all in RAM (Exa's BM25 is in-memory, E1 comparison);
- (b) tiered residence;
- (c) all on NVMe.

**Why not the others:**
- (a) is the most expensive line in the model.
- (c) breaks lite's 200 ms p50 on exact-identifier classes (QC-02), whose rare terms live in the head.

**Invariant:** Every served doc is lexically retrievable. Residence changes latency, never recall.
**Failure mode:** A lite query whose answer is only in T2 misses its deadline. *Mitigation:* lite queries T2 only when T0+T1 under-fill, and the cache absorbs repeats. If the lite p99 slice fails, T2's head terms are promoted to RAM.
**Implication for the spec:** G1 designs NVMe-resident postings with RAM-resident skip data. H1 routes lite tier-first.
**Outline delta:** none (new).

### D5 — The read path is a two-model cascade; highlights use the light model

**Decision:**
- Full executions run a light cross-encoder over 50 candidates (the content-store read set), then a heavy 0.6B reranker over the top 15.
- lite runs the light model over 20 candidates.
- Highlights score every passage of the returned results with the light model, per request (REQ-A4-02).

**Evidence class:** E5 on E4 (F4, F5), with E1 as comparison
**Evidence:**
- GPU time per full execution: 17.6 ms with the cascade. A heavy model over all 50 candidates would cost 48.6 ms of heavy compute alone.
- `cands_heavy_auto` 8 → 40 moves total cost −6% / +20%.
- Exa reranks "50 candidates … which 10" with "different transformer sizes" at different depths (04_A4 F3, E1 comparison).

**Options considered:**
- (a) a heavy model over all candidates;
- (b) the cascade;
- (c) an LLM reranker on the interactive path.

**Why not the others:**
- (a) needs ~3× the heavy GPU fleet.
- (c) is reserved for deep tiers and jobs (12_B4 R-4).

**Invariant:** The heavy stage never sees more than `cands_heavy_auto` candidates per execution on interactive tiers.
**Failure mode:** The light model is English-only (MS MARCO), so multilingual quality drops. *Mitigation:* a multilingual light model, measured by K1 (RK-B2-3).
**Implication for the spec:** H3/H4/H5 adopt the cascade depths as starting values. The model-serving plane isolates light and heavy pools.
**Outline delta:** EXTENDS 12_B4 D4 (sizes its rerank depths).

### D6 — Crawl history: 180-day payload retention, byte-identical dedup, cold class after 30 days, lazy re-parse for Snapshot

**Decision:**
- Payload-bearing history rows are retained 180 days.
- A refresh whose payload is byte-identical stores a pointer, not a copy.
- Rows move to an instant-access cold class after 30 days.
- Snapshot reads re-parse the raw payload on demand instead of storing parsed text per version.

**Status:** PROVISIONAL (q-candidate 2; ties to Q-32)
**Evidence class:** E5 on E4 (F1, F8); E1 as comparison
**Evidence:**
- The history is 48.9 PB, 95% of stored bytes. It costs $335k/month tiered; standard class throughout would cost ~$1.0M (48.9 PB × $0.021).
- Retention at 90 → 365 days moves stored bytes −48% / +98% but total cost only −1% / +3%.
- Exa's Cosmos holds ~700B rows from ~2026-04 and has begun pruning (01_A7 F20, E1).

**Options considered:**
- (a) keep everything, standard class;
- (b) tiered retention;
- (c) keep only the latest version.

**Why not the others:**
- (a) triples the history cost.
- (c) kills Snapshot (Q-32), replay and evaluation reproducibility (§3.2.1).

**Invariant:** INV-1 (an accepted observation keeps a durable payload reference until it expires by policy) and INV-4 (removal dominates history reads).
**Failure mode:** Expiry stops, and the history grows 271.5 TB/day unbounded. *Mitigation:* a byte budget with an alarm (REQ-B2-03).
**Implication for the spec:** E1 owns the layout. E5 owns expiry and removal. The Snapshot window cannot exceed retention unless an external archive is imported (`external_archive_versions`).
**Outline delta:** EXTENDS meta-plan §3.5 (crawl history becomes a retained population with a byte budget).

### D7 — Replica floors, per-shard deadlines and hedging

**Decision:**
- Each tier keeps at least 3 replicas in the primary region and 2 per secondary region.
- More replicas are added when peak executions × touch probability exceed per-node capacity.
- Every shard RPC gets a sub-deadline, is hedged to another replica after its p95, and is dropped from fusion when late, with `PARTIAL_RESULTS`.

**Evidence class:** E5 (A6-106 method)
**Evidence:** Fan-out is 46.6 shards, so P(all on time) = 62.6% (§4.9). CPU needs only 2 replicas at the design point.
**Options considered:**
- (a) fewer, larger shards, i.e. bigger-memory nodes (x8g at 3 TiB halves the shard count);
- (b) hedging plus partial results;
- (c) both.

**Why not the others:** (a) alone halves only the RAM-tier shards: fan-out falls from ~47 to ~40, so P(all on time) rises only from 63% to ~67%, and each node's blast radius grows. We adopt (c): G5 may choose x8g-class nodes (−26% $/GiB, F7).
**Invariant:** A late shard never extends the response past the tier deadline (B1 REQ-B1-35).
**Failure mode:** Correlated slowness, such as a cold start after a deploy. *Mitigation:* rolling restarts gated on warm-up (Exa's "Faster cold starts" benefit is an E1 comparison, 04_A4 F5).
**Implication for the spec:** H2 owns hedging and deadlines. G5 owns the replica floor and rebuild windows.
**Outline delta:** CONFIRMS HD-5 and HD-10.

### D8 — Cross-region replication ships rows, and secondaries rebuild segments

**Decision:** The write region ships committed content rows, index rows and claim rows to each read region. Read regions build their own segments and publish them under the same release manifest identity.
**Evidence class:** E5
**Evidence:** Rows cost 11.5 TB/day ($7k/month); segments at 2.5× amplification would be ~29 TB/day, still small (§4.11).
**Options considered:**
- (a) ship built segments;
- (b) ship rows and rebuild.

**Why not (a):** Transfer price does not decide this. (b) keeps one publication protocol (INV-3) and avoids regional skew from shipping partial merges. Its cost is duplicate build compute in each region, which is small next to serving.
**Invariant:** A read region serves only a release whose manifest names inputs already replicated to it.
**Failure mode:** A replication lag stalls the region on an older release. *Mitigation:* serve the declared older release and report its lag (A6-130).
**Implication for the spec:** E4 and G5 define the replicated feed. K2 defines the regional RPO/RTO.
**Outline delta:** EXTENDS HD-10.

### D9 — Knowledge Engine extraction is selective and model-capped

**Decision:** At most 10% of processed docs reach model-based claim extraction, using an off-the-shelf model of ≤ 1.5B parameters. The other 90% are gated on CPU (entity-type and novelty filters). Vendor rows bypass model extraction entirely.
**Evidence class:** E5
**Evidence:**
- Extraction is the largest GPU line: 6,583 GPU-h/day, $1.38M/month.
- `ke_extract_params` 0.6B → 4B moves total cost −10% / +28%. `ke_extract_fraction` 5% → 20% moves it −8% / +17%.

**Options considered:**
- (a) an LLM on every doc;
- (b) selective extraction with a small model;
- (c) rules and NER only.

**Why not the others:**
- (a) at 100% coverage with a 1.5B model would need ~66k GPU-h/day (10× the line).
- (c) misses relations and attributes the KE needs (12_B4 D8).

**Invariant:** Every claim records its extractor version and its input observation (INV-2, INV-5). Changing the extractor is a backfill with a cost estimate from this worksheet.
**Failure mode:** The gating filters miss a newly important entity type, and recall stalls. *Mitigation:* demand-driven re-extraction (§3.2.1, demand → corpus) and per-type coverage metrics (F6).
**Implication for the spec:** F2 designs the gate and the extractor budget. E3 schedules extraction on the write-path GPU pool.
**Outline delta:** EXTENDS 01_A7 F2 (the KE consumes the shared crawl, but not every doc reaches a model).

### D10 — Content store: standard object storage behind a 5% NVMe cache; express class only for latency

**Decision:** The content store lives on standard object storage, in packed fragments, behind an NVMe/RAM cache of 5% of its size (80% hit rate). An express single-zone class is a latency option for G5/H2, not a cost decision.
**Evidence class:** E5 on E4 (F8)
**Evidence:** Standard costs $53.4k/month and express $80.1k (§4.6). At 37k GET/s, requests outweigh storage. The reranker → content-store read is on the critical path (§3.2.1).
**Options considered:**
- (a) standard class plus a cache;
- (b) express class;
- (c) the whole store on serving NVMe.

**Why not the others:**
- (b) costs 1.5× for a latency gain that the cache already delivers to 80% of reads.
- (c) needs ~350 TB more NVMe per replica set.

**Invariant:** The cache is keyed by content-version identity. A removal invalidates the entry before the next read (INV-4).
**Failure mode:** A cold cache after failover multiplies GETs by up to 5×, which is +$155k/month at the extreme and a latency spike. *Mitigation:* warm standby caches, and a GET rate alarm.
**Implication for the spec:** E1 and G5 own packing and the cache. H2's 60 ms content-read allocation assumes a cache hit.
**Outline delta:** EXTENDS §3.2.1 (the reranker → content-store edge gains a request budget).

## 6. Scenario tables

| Quantity | v0 | prior (A6) | design point |
|---|---|---|---|
| Served docs | 5×10⁶ | 10⁹ | 10¹¹ |
| Tracked URLs | 10⁷ | 2×10¹⁰ | 2×10¹² |
| Fetch attempts/s | 3.7 | 1,158 | 110,574 |
| External req/s, mean / peak | 5 / 15 | 2,000 / 10,000 | 4,000 / 10,000 |
| Retrieval executions/s at peak | 15.5 | 10,916 | 10,439 |
| Index RAM per replica / all replicas | 2.3 GB / 2.3 GB | 461 GB / 2.31 TB | 46.1 TB / 230.5 TB |
| Index NVMe per replica | 9.5 GB | 1.89 TB | 189.5 TB |
| Index nodes | 3 | 15 | 275 |
| Crawl history | 260 GB | 519 TB | 48.9 PB |
| Content store per region | 17.5 GB | 3.5 TB | 350 TB |
| KE claims / hot set per replica | 10⁶ / 44 MB | 3×10¹⁰ / 1.31 TB | 3×10¹¹ / 13.1 TB |
| Write GPU-h/day | 0.38 | 111 | 10,664 |
| Read GPUs provisioned | 1 (minimum) | 284 | 270 |
| Render nodes | 1 | 2 | 166 |
| LLM tokens/day | 9.5×10⁸ | 4.8×10¹¹ | 8.0×10¹¹ |
| Infrastructure $/month (excl. LLM) | $5.3k | $1.91M | $8.25M |

**Reading the scenarios.**
- **v0** fits on one machine: 2.3 GB of RAM and 9.5 GB of NVMe of index. Its $5.3k/month is an artefact of one-node-per-function minimums at list price. X4's v0 stage should run every function on a single host plus one small GPU, and this worksheet's v0 column sizes that host.
- **The prior scenario** shows that **read-path GPU cost scales with QPS and peak factor, not with corpus size**. With 100× fewer docs, it needs more read GPUs than the design point, because it has a 5× peak and 20k KE QPS. Keep corpus-driven costs (RAM, storage, write GPUs) separate from load-driven costs (read GPUs, KE CPU, LLM tokens).

## 7. Sensitivity (which assumptions move the totals)

The full table is in §11. It holds 26 assumptions, each swept one at a time over a low/high pair on the design point.

**Top movers of total infrastructure $/month:**
1. **`served_docs`** (5×10¹⁰ → 2×10¹¹): −30% / +60%. It moves RAM ±100% and storage ±60%. The corpus is the first-order driver.
2. **`lex_ram_t2`** (NVMe → RAM): +56% total, +193% RAM. It is the most expensive single design choice. D4 keeps it at NVMe.
3. **`text_bytes_per_doc`** (3 → 12 KB, i.e. tokens per doc): −15% / +34% total; GPU-hours −32% / +73%. Every GPU line scales with tokens per doc. G2/D1 should measure the served Markdown's token length early.
4. **`ke_extract_params`** (0.6B → 4B): −10% / +28%.
5. **`t0_share`** (1% → 4%): −11% / +21%. The head tier's rich representation (positions, passages, rescoring in RAM) costs ~7.7 KB/doc against 232 B in the tail.

Close behind: `cands_heavy_auto` (+20%), `peak_factor` (+18%), `ext_req_per_s` (+17%) and `ke_extract_fraction` (+17%).

**Other headlines:**
- **Stored bytes:** `history_retention_days` (−48% / +98%), `raw_payload_bytes` (−47% / +94%) and `discovery_fetch_per_day` (±20–39%). Each is a weak cost lever (≤ 4%) because the history sits in the cold class.
- **LLM tokens:** `websets_active` (1,000 → 10,000: +194%) and `ext_req_per_s` (−39% / +78%). LLM tokens are invariant to every corpus parameter.
- **Insensitive:** content-cache hit rate (< 1%), cross-region transfer, and other storage. These are not worth optimising at the design point.

## 8. Cross-checks against Exa's disclosures (non-normative comparison; E1)

None of these is an input. They test whether the model lands in a plausible place.

| Exa figure (E1) | Our design point | Reading |
|---|---|---|
| ~100B served pages; 2T tracked URLs (01_A7 F22) | inputs (Q-23) | — |
| "10 billion pages a day" pipeline target; Spark phase ~1B/day (01_A7 F15) | 7.64×10⁹ successful fetches/day | Within 1.3× of the target |
| Cosmos ~700B rows "roughly from April 2026" (01_A7 F20) | 1.41×10¹² rows at 180-day retention | If the 700B accumulated uniformly over ~218 days, that implies ~3.2×10⁹ rows/day. Our 7.84×10⁹ rows/day is 2.4× that. The start date and any import are uncertain (E5, low confidence) |
| ~35 PB of Lance data (01_A7 F22) | 49.8 PB object storage | Same order. Ours keeps raw payloads for 180 days |
| BM25 > 1.8 TB per 10⁹ docs, then −50% (01_A7 F21) | 990 B/doc without positions; 2,990 B in T0 with positions | Ours ≈ Exa's halved ~900 B/doc |
| Binary 256-d vectors in memory (04_A4 F4) | 1024-bit codes (136 B) | Ours are 4× larger because the model is not trained for truncation (HD-9) |
| Rerank ~50 candidates → 10, from the content cache (04_A4 F3) | light 50 → heavy 15 → 10 | Same shape |
| Embedding backfill on "up to 4,000 GPUs" (04_A4 F8) | 45 h on 4,000 H100s for our 0.6B model | Exa's 3.0 model is "larger", so its backfill would take longer |
| ~2×10⁹ requests/month ≈ 770 req/s (04_A4 F9) | 4,000 req/s mean | 5.2× growth headroom (D1) |
| Crawl→retrievable p50 ≈ 3 min (CL-012) | L1 p50 allocation 200 s; target ≤ 300 s | Consistent |
| EU replica "Petabytes of data" (04_A4 F18) | 599 TB seed + 350 TB content | Same order |

## 9. Headline numbers

Each line gives value · unit and population · kind · decision it drives. Design point unless stated. Kinds:
- **E1** disclosure;
- **E3** role target;
- **E4** published constant;
- **E5** our derivation over E5 assumptions.

1. **10¹¹ served · 2×10¹² tracked · 1.4×10¹² history rows retained.** Three populations; never ratio them. Admission and retention are first-class (E1 / E1 / E5).
2. **~110k fetch attempts/s; 88k successes/s; 7.6×10⁹ docs processed/day.** Host breadth: ≥ 10⁵ active hosts at ≤ 1 fetch/s/host (E5).
3. **A daily refresh of 10¹¹ docs needs 1.45M attempts/s; our budget sweeps the set every ~13 days.** This is why refresh is a value-tiered portfolio (E5).
4. **Renders: 12% of fetches, 52% of inbound bytes, 64k concurrent (L = λW: 10.6k/s × 6 s); 166 nodes ≈ 13% of cost.** Render escalation needs a budget (E5).
5. **Inbound fetch ≈ 65 Gbit/s mean, 700 TB/day.** Bandwidth is not the bottleneck: CPU for rendering is (E5 on E4).
6. **Bytes per web page: ~44 KB gzip raw, ~6 KB Markdown, ~1.3k tokens.** These size history, content and GPU respectively (E4 / E5).
7. **Every per-doc byte = 100 GB per replica at 10¹¹ docs; ×5 replicas = 0.5 TB ≈ $3k/month of RAM.** Budget bytes per doc per tier (E5 on E4).
8. **Serving index: 46 TB RAM + 190 TB NVMe per replica (avg 461 B RAM/doc); 230 TB RAM across 5 replicas; 275 nodes.** Tiered residence (E5).
9. **Vectors at 10¹¹: binary 1024-bit codes 14 TB · int8 109 TB · float32 434 TB · HNSW 461 TB.** Codes in RAM, rescore elsewhere (E5 on E4).
10. **All postings in RAM ≈ 100 TB per copy (Exa's halved BM25 ≈ 90 TB, E1).** Tail postings go on NVMe. Putting them in RAM costs +56% total (E5).
11. **Fan-out ≈ 47 shards per execution → 0.99⁴⁷ ≈ 63% all on time.** Per-shard deadlines, hedging and partial results (E5).
12. **4,000 req/s mean → 4,176 executions/s; 10.4k peak.** Requests ≠ executions: deep ×5/×15, Agent ×40, cache −10% (E5).
13. **Read GPU: ~18 ms per full execution (light 50 = 3 ms; heavy 15 = 14.6 ms; heavy 50 would be 49 ms); 270 GPUs provisioned.** A rerank cascade (E5 on E4).
14. **Rerank reads ~184k content items/s; 37k GET/s behind an 80% cache; GET cost is 2.6× storage cost.** Cache and pack the content store (E5 on E4).
15. **Content store 3.5 KB/doc → 350 TB per region.** Content is warm on object storage, not hot (E5).
16. **Embedding: 3×10¹² tokens/day → 4.1k H100-h/day (~170 GPUs).** Simhash-gated re-embedding (E5 on E4).
17. **Full re-embed: 1.36×10¹⁴ tokens → 181k H100-h: 45 h on 4,000 GPUs, 15 days on 512, ~$1.25M.** Model change = dual-write + backfill (E5; Exa's 4,000 GPUs are an E1 comparison).
18. **Claim extraction: 10% of docs, 1.5B model → 6.6k GPU-h/day: the largest GPU line.** Extraction must be selective (E5).
19. **KE: 3×10⁹ entities · 3×10¹¹ claims · 6×10¹¹ evidence rows · 87 TB of tables · 13 TB hot per replica · 100k claim rows/s written.** Columnar truth plus a small hot serving set (E5 inside E3 "hundreds of billions").
20. **KE load: 7.5k queries/s at peak × 3 backends × 4 shards = 90k sub-requests/s.** Partition pruning is a planner output (E5 over E3 "thousands of QPS").
21. **Crawl history: +271 TB/day; 48.9 PB at 180 days = 95% of bytes but 4% of cost (cold class $0.004 vs $0.021/GB-month).** Retention and tiering policy (E5 on E4).
22. **Cross-region: 11.5 TB/day ≈ 1 Gbit/s ≈ $7k/month; seeding a region ≈ 600 TB ≈ 13 h at 100 Gbit/s.** Ship rows, rebuild segments (E5 on E4).
23. **L1 crawl→retrievable: 200 s allocated of a 300 s p50 target (Exa ≈ 3 min p50, E1).** A queue → table → index path suffices (E5).
24. **Latency targets (server-side, PROPOSED): lite 200/600 ms, auto 1.0/2.5 s, deep-lite 4/8 s, deep 10/30 s (p50/p99).** Exa's figures are mostly client p50s (B1 / E5).
25. **Infra ≈ $8.25M/month ≈ $0.79 per 1k requests (list, excl. LLM); LLM ≈ 8×10¹¹ tokens/day unpriced.** The agentic token bill is the likely top cost (E5).
26. **Exa today: ~770 req/s mean (2×10⁹/month, 2026-10).** Our design point is 5× that (E1 + E5).

## 10. Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5; E1):
> - in-memory compressed BM25 (2025-05);
> - binary 256-d vectors with uncompressed rerank (2024-12);
> - 50 → 10 reranking from a content cache on object storage (2026-11);
> - two value-tiered indexes (2026-11);
> - backfills on up to 4,000 GPUs (2026-11).
>
> Our numbers reproduce the same shape from off-the-shelf parts.

## 11. Worksheet output, verbatim (draft of spec Appendix H)

Generated by `python3 docs/design/capacity/capacity.py` at 2026-11-29T21:43:09Z from `docs/design/capacity/assumptions.csv`. The final "Assumptions as read" section of `capacity_output.md` is omitted here, because it restates the CSV. Headings are demoted one level and the content is otherwise verbatim. Bytes are decimal, money is on-demand list price excluding LLM tokens, and every value is E5 unless the assumption row says otherwise.

### Headline (design point)

- **Served docs:** 1.00×10¹¹ docs
- **Successful fetches/day:** 7.64×10⁹ fetches/day
- **Fetch attempts/s (mean):** 110,574 attempts/s
- **Retrieval executions/s (peak):** 10,439 exec/s
- **Serving-index RAM, all replicas:** 230.5 TB 
- **Serving-index NVMe, all replicas:** 947.3 TB 
- **Crawl history:** 48.9 PB 
- **Content store per region:** 350.0 TB 
- **GPU-hours/day (write + provisioned read):** 17,144 GPU-h/day
- **LLM tokens/day (unpriced):** 8.00×10¹¹ tokens/day
- **Infrastructure $/month (excl. LLM):** $8.25M 
- **Infrastructure $ per 1k requests:** 0.785 USD/1k req

### Derived quantities

#### 1 Populations

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `t2_share` | Share of served docs in T2 (tail) | fraction | 90.0% | 90.0% | 90.0% | 1 − t0_share − t1_share |
| `tokens_per_doc` | Model tokens per served doc | tokens | 1,333 | 1,333 | 1,333 | text_bytes_per_doc ÷ bytes_per_token |
| `passages_per_doc` | Passages per doc (content-level; for highlights) | passages | 5.21 | 5.21 | 5.21 | tokens_per_doc ÷ passage_tokens |
| `served_t0` | Served docs in T0 | docs | 100,000 | 2.00×10⁷ | 2.00×10⁹ | served_docs × t0_share |
| `served_t1` | Served docs in T1 | docs | 400,000 | 8.00×10⁷ | 8.00×10⁹ | served_docs × t1_share |
| `served_t2` | Served docs in T2 | docs | 4.50×10⁶ | 9.00×10⁸ | 9.00×10¹⁰ | served_docs × t2_share |
| `refresh_t0` | Refresh fetches/day of T0 | fetches/day | 100,000 | 2.00×10⁷ | 2.00×10⁹ | served_t0 ÷ refresh_days_t0 |
| `refresh_t1` | Refresh fetches/day of T1 | fetches/day | 57,143 | 1.14×10⁷ | 1.14×10⁹ | served_t1 ÷ refresh_days_t1 |
| `refresh_t2` | Refresh fetches/day of T2 | fetches/day | 50,000 | 2.00×10⁷ | 2.00×10⁹ | served_t2 ÷ refresh_days_t2 |
| `refresh_per_day` | Refresh fetches/day of the served set | fetches/day | 207,143 | 5.14×10⁷ | 5.14×10⁹ | Σ refresh_tN |
| `success_per_day` | Successful fetches/day (= web documents processed/day) | fetches/day | 257,143 | 8.00×10⁷ | 7.64×10⁹ | refresh_per_day + discovery_fetch_per_day |
| `attempts_per_day` | Fetch attempts/day incl. errors, retries, redirect hops | attempts/day | 321,429 | 1.00×10⁸ | 9.55×10⁹ | success_per_day × attempts_per_success |
| `rendered_per_day` | Rendered fetches/day | renders/day | 30,857 | 9.60×10⁶ | 9.17×10⁸ | success_per_day × render_fraction |
| `sweep_days` | Days to re-fetch the whole served set once at the success rate (A6-026) | days | 19.4 | 12.5 | 13.1 | served_docs ÷ success_per_day |
| `daily_full_refresh_attempts_per_s` | Attempts/s needed to refresh every served doc daily (A6-026) | attempts/s | 72.3 | 14,468 | 1.45×10⁶ | served_docs × attempts_per_success ÷ 86,400 |
| `new_admits_per_day` | New docs admitted to the served set per day | docs/day | 10,000 | 5.72×10⁶ | 5.00×10⁸ | discovery_fetch_per_day × admit_rate |
| `changed_per_day` | Refreshed served docs that changed (re-embed, re-extract) | docs/day | 51,786 | 1.29×10⁷ | 1.29×10⁹ | refresh_per_day × change_fraction |
| `docs_embedded_per_day` | Docs (re-)embedded per day | docs/day | 61,786 | 1.86×10⁷ | 1.79×10⁹ | new_admits + changed |
| `obs_rows_per_day` | Observation rows/day (successful fetches + vendor rows) | rows/day | 258,143 | 1.00×10⁸ | 7.84×10⁹ | success_per_day + vendor_rows_per_day |
| `payload_rows_per_day` | Payload-bearing history rows/day (byte-identical refreshes stored as pointers) | rows/day | 195,000 | 6.46×10⁷ | 6.10×10⁹ | discovery + refresh_per_day × (1 − identical_refresh_fraction) |
| `history_rows` | Crawl-history observation rows retained | rows | 7.74×10⁶ | 1.80×10¹⁰ | 1.41×10¹² | obs_rows_per_day × history_retention_days |
| `history_payload_rows` | Crawl-history payload-bearing rows retained (= Snapshot versions) | versions | 5.85×10⁶ | 1.16×10¹⁰ | 1.10×10¹² | payload_rows_per_day × history_retention_days + external_archive_versions |
| `vectors_t0` | Indexed vectors in T0 | vectors | 400,000 | 8.00×10⁷ | 8.00×10⁹ | served_t0 × vectors_per_doc_t0 |
| `vectors_t1` | Indexed vectors in T1 | vectors | 400,000 | 8.00×10⁷ | 8.00×10⁹ | served_t1 × vectors_per_doc_t1 |
| `vectors_t2` | Indexed vectors in T2 | vectors | 4.50×10⁶ | 9.00×10⁸ | 9.00×10¹⁰ | served_t2 × vectors_per_doc_t2 |
| `vectors_total` | Indexed vectors, all tiers | vectors | 5.30×10⁶ | 1.06×10⁹ | 1.06×10¹¹ | Σ vectors_tN |
| `postings_total` | Postings in the lexical index | postings | 2.25×10⁹ | 4.50×10¹¹ | 4.50×10¹³ | served_docs × unique_terms_per_doc |
| `frontier_hot_urls` | Hot frontier URLs (due within the horizon) | URLs | 2.25×10⁶ | 7.00×10⁸ | 6.69×10¹⁰ | min(tracked_urls, attempts_per_day × frontier_hot_horizon_days) |
| `feature_rows` | Feature-store rows (served URLs + hot frontier URLs + hosts) | rows | 7.26×10⁶ | 1.73×10⁹ | 1.67×10¹¹ | served_docs + frontier_hot_urls + host_rows |
| `ke_claims` | KE claims (stock) | claims | 1.00×10⁶ | 3.00×10¹⁰ | 3.00×10¹¹ | entities × claims_per_entity |
| `ke_evidence_rows` | KE evidence rows | rows | 2.00×10⁶ | 6.00×10¹⁰ | 6.00×10¹¹ | ke_claims × evidence_per_claim |
| `ke_revisions` | KE entity revisions retained | revisions | 36,500 | 1.09×10⁹ | 1.09×10¹⁰ | entities × entity_change_fraction_day × revision_retention_days |
| `ke_docs_per_day` | Docs sent to model-based claim extraction per day | docs/day | 25,714 | 8.00×10⁶ | 7.64×10⁸ | success_per_day × ke_extract_fraction |
| `ke_claims_written_per_day` | Claim rows written per day (before dedup into the stock) | claims/day | 262,143 | 1.80×10⁸ | 8.64×10⁹ | ke_docs × claims_per_doc + vendor_rows × claims_per_vendor_row |

#### 2 Load by surface and tier

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `ext_peak` | External requests/s at peak | req/s | 15.0 | 10,000 | 10,000 | ext_req_per_s × peak_factor |
| `mix_other` | Share: other calls (lists, gets, keys) | fraction | 0.9% | 0.9% | 0.9% | 1 − Σ mix_* |
| `req_lite` | Requests/s: lite | req/s | 1.25 | 500.0 | 1,000 | ext_req_per_s × mix_lite |
| `req_auto` | Requests/s: auto | req/s | 2.25 | 900.0 | 1,800 | ext_req_per_s × mix_auto |
| `req_deep_lite` | Requests/s: deep_lite | req/s | 0.15 | 60.0 | 120.0 | ext_req_per_s × mix_deep_lite |
| `req_deep` | Requests/s: deep | req/s | 0.05 | 20.0 | 40.0 | ext_req_per_s × mix_deep |
| `req_answer` | Requests/s: answer | req/s | 0.2 | 80.0 | 160.0 | ext_req_per_s × mix_answer |
| `req_contents` | Requests/s: contents | req/s | 1.00 | 400.0 | 800.0 | ext_req_per_s × mix_contents |
| `req_find_similar` | Requests/s: find_similar | req/s | 0.025 | 10.0 | 20.0 | ext_req_per_s × mix_find_similar |
| `req_websets` | Requests/s: websets | req/s | 0.0225 | 9.00 | 18.0 | ext_req_per_s × mix_websets |
| `req_monitors_api` | Requests/s: monitors_api | req/s | 0.0025 | 1.00 | 2.00 | ext_req_per_s × mix_monitors_api |
| `agent_runs_per_s` | Agent runs started/s | runs/s | 0.0025 | 1.00 | 2.00 | ext_req_per_s × mix_agent_start |
| `agent_concurrent` | Concurrent Agent runs (Little's law) | runs | 0.45 | 180.0 | 360.0 | agent_runs_per_s × agent_duration_s |
| `monitor_runs_per_s` | Monitor runs/s | runs/s | 1.16×10⁻⁴ | 1.16 | 11.6 | monitors_active ÷ (monitor_period_h × 3,600) |
| `exec_lite` | Retrieval executions/s: lite | exec/s | 1.12 | 450.0 | 900.0 | req_lite × (1 − result_cache_hit) |
| `exec_auto` | Retrieval executions/s: auto | exec/s | 2.02 | 810.0 | 1,620 | req_auto × (1 − result_cache_hit) |
| `exec_answer` | Retrieval executions/s: Answer | exec/s | 0.18 | 72.0 | 144.0 | req_answer × (1 − result_cache_hit) |
| `exec_deep_lite` | Retrieval executions/s: deep-lite | exec/s | 0.75 | 300.0 | 600.0 | req_deep_lite × searches_deep_lite |
| `exec_deep` | Retrieval executions/s: deep | exec/s | 0.75 | 300.0 | 600.0 | req_deep × searches_deep |
| `exec_jobs` | Retrieval executions/s: Agent + Websets + Monitors | exec/s | 0.3 | 241.2 | 291.6 | agent_runs × agent_searches_per_run + websets_active × websets_searches_per_s_each + monitor_runs |
| `exec_full` | Executions/s with the full cascade (all but lite and Find Similar) | exec/s | 4.01 | 1,723 | 3,256 | exec_auto + exec_answer + exec_deep_lite + exec_deep + exec_jobs |
| `exec_total` | Retrieval executions/s, all surfaces | exec/s | 5.16 | 2,183 | 4,176 | exec_lite + exec_full + req_find_similar |
| `exec_peak` | Retrieval executions/s at peak | exec/s | 15.5 | 10,916 | 10,439 | exec_total × peak_factor |
| `contents_urls_per_s` | Contents URLs/s | URLs/s | 5.00 | 2,000 | 4,000 | req_contents × contents_urls_per_req |
| `live_fetch_per_s` | User-triggered live fetches/s (user-fetch identity) | fetches/s | 1.36 | 545.0 | 1,090 | contents_urls × (1 − contents_cache_hit) + (req_auto + req_deep_lite + req_deep) × live_search_fraction × live_results_per_search |
| `live_fetch_concurrency_peak` | Concurrent live fetches at peak (Little's law) | fetches | 8.18 | 5,450 | 5,450 | live_fetch_per_s × peak_factor × live_fetch_latency_s |
| `ke_qps_peak` | KE queries/s at peak | queries/s | 3.00 | 100,000 | 7,500 | ke_qps × peak_factor |

#### 3 Acquisition

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `attempts_per_s` | Fetch attempts/s | attempts/s | 3.72 | 1,158 | 110,574 | attempts_per_day ÷ 86,400 |
| `attempts_per_s_peak` | Fetch attempts/s at peak | attempts/s | 4.84 | 1,505 | 143,746 | attempts_per_s × fetch_peak_factor |
| `success_per_s` | Successful fetches/s | fetches/s | 2.98 | 926.3 | 88,459 | success_per_day ÷ 86,400 |
| `active_hosts_min` | Lower bound on concurrently active hosts | hosts | 3.72 | 1,158 | 110,574 | attempts_per_s ÷ per_host_max_rate |
| `fetch_concurrency_peak` | Open fetch connections at peak (Little's law) | connections | 8.92 | 4,230 | 146,471 | (attempts_per_s_peak + live_fetch_per_s × peak_factor) × fetch_latency_s |
| `fetch_nodes` | Fetch-fleet nodes (CPU or connection bound) | nodes | 1.00 | 1.00 | 11.0 | max(⌈peak attempts × fetch_cpu_ms ÷ 1000 ÷ (cpu_node_vcpu × cpu_util)⌉, ⌈fetch_concurrency_peak ÷ fetch_conns_per_node⌉) |
| `render_per_s` | Renders/s | renders/s | 0.357 | 111.2 | 10,615 | rendered_per_day ÷ 86,400 |
| `render_concurrency` | Concurrent renders (Little's law, mean) | contexts | 2.14 | 666.9 | 63,690 | render_per_s × render_service_s |
| `render_concurrency_peak` | Concurrent renders provisioned | contexts | 3.21 | 1,000 | 95,536 | render_concurrency × render_burst_factor |
| `render_ctx_per_node` | Browser contexts per render node | contexts/node | 24.0 | 576.0 | 576.0 | min(cpu_node_gib × render_node_mem_usable ÷ render_ctx_mem_gib, cpu_node_vcpu ÷ render_ctx_vcpu) |
| `render_nodes` | Render-fleet nodes | nodes | 1.00 | 2.00 | 166.0 | ⌈render_concurrency_peak ÷ render_ctx_per_node⌉ |
| `fetch_bytes_per_s` | Inbound fetch bytes/s | bytes/s | 273.8 KB/s | 85.2 MB/s | 8.14 GB/s | success_per_s × html_transfer_bytes + render_per_s × render_extra_bytes × (1 − render_subresource_cache_hit) |
| `fetch_gbps` | Inbound fetch bandwidth, mean | Gbit/s | 0.00219 | 0.682 | 65.1 | fetch_bytes_per_s × 8 ÷ 10⁹ |
| `fetch_gbps_peak` | Inbound fetch bandwidth, peak | Gbit/s | 0.00285 | 0.886 | 84.6 | fetch_gbps × fetch_peak_factor |
| `fetch_bytes_per_day` | Inbound fetch bytes/day | bytes | 23.7 GB | 7.36 TB | 703.1 TB | fetch_bytes_per_s × 86,400 |
| `frontier_hot_bytes` | Hot frontier bytes (A6-019 template) | bytes | 450.0 MB | 140.1 GB | 13.4 TB | frontier_hot_urls × frontier_hot_bytes_per_url |
| `frontier_all_hot_bytes` | Frontier bytes if every tracked URL were hot (A6-019, re-based) | bytes | 2.00 GB | 4.00 TB | 400.0 TB | tracked_urls × frontier_hot_bytes_per_url |
| `frontier_cold_bytes` | Cold frontier bytes (object storage) | bytes | 600.0 MB | 1.20 TB | 120.0 TB | tracked_urls × frontier_cold_bytes_per_url |
| `bloom_bytes` | URL seen-set Bloom filter | bytes | 12.0 MB | 24.0 GB | 2.40 TB | tracked_urls × (−ln bloom_fpr ÷ (ln 2)²) ÷ 8 |

#### 4 Ingest throughput per stage

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `stage_observation_commits_per_s` | Observation commits/s (history rows) | rows/s | 2.99 | 1,158 | 90,774 | obs_rows_per_day ÷ 86,400 |
| `stage_parse_per_s` | Parse + extract + classify, docs/s | docs/s | 2.98 | 926.3 | 88,459 | = success_per_s |
| `proc_vcpu` | Processing vCPUs busy (mean) | vCPU | 0.0893 | 27.8 | 2,654 | success_per_s × (parse_cpu_ms + classify_cpu_ms) ÷ 1000 |
| `proc_nodes` | Processing-fleet nodes | nodes | 1.00 | 1.00 | 30.0 | ⌈proc_vcpu × fetch_peak_factor ÷ (cpu_node_vcpu × cpu_util)⌉ |
| `stage_embed_docs_per_s` | Embedding, docs/s | docs/s | 0.715 | 215.0 | 20,668 | docs_embedded_per_day ÷ 86,400 |
| `embed_tokens_per_day` | Embedding tokens/day | tokens/day | 1.16×10⁸ | 3.16×10¹⁰ | 3.06×10¹² | Σ_tier (refresh_tN × change_fraction + new_admits × tN_share) × tokens_per_doc × tN_embed_passes |
| `stage_embed_tokens_per_s` | Embedding, tokens/s | tokens/s | 1,342 | 365,610 | 3.54×10⁷ | embed_tokens_per_day ÷ 86,400 |
| `stage_ke_extract_per_s` | Model-based claim extraction, docs/s | docs/s | 0.298 | 92.6 | 8,846 | ke_docs_per_day ÷ 86,400 |
| `stage_claims_per_s` | Claim rows written/s | claims/s | 3.03 | 2,084 | 100,033 | ke_claims_written_per_day ÷ 86,400 |
| `stage_index_upserts_per_s` | Serving-index document upserts/s (new + changed) | docs/s | 0.715 | 215.0 | 20,668 | = stage_embed_docs_per_s |
| `stage_index_touch_per_s` | Metadata-only index updates/s (unchanged refreshes: observedAt etc.) | docs/s | 1.80 | 446.4 | 44,643 | refresh_per_day × (1 − change_fraction) ÷ 86,400 |

#### 5 GPU work

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `emb_params` | Embedding/heavy-reranker non-embedding params (from config.json) | params | 4.40×10⁸ | 4.40×10⁸ | 4.40×10⁸ | layers × (h·q + 2h·kv + q·h + 3h·inter) |
| `emb_fpt_doc` | Embedding FLOPs per token at doc length | FLOP/token | 1.19×10⁹ | 1.19×10⁹ | 1.19×10⁹ | 2 × emb_params + 4 × layers × min(tokens_per_doc, max_seq) × heads × head_dim |
| `embed_gpu_h_day` | Embedding GPU-hours/day (write path) | GPU-h/day | 0.155 | 42.1 | 4,081 | embed_tokens_per_day × emb_fpt_doc ÷ (gpu_peak_flops × mfu_write) ÷ 3,600 |
| `ke_gpu_h_day` | Claim-extraction GPU-hours/day (write path) | GPU-h/day | 0.221 | 68.9 | 6,583 | ke_docs_per_day × 2 × ke_extract_params × (tokens_per_doc + ke_output_tokens) ÷ (gpu_peak_flops × mfu_extract) ÷ 3,600 |
| `write_gpu_h_day` | Write-path GPU-hours/day | GPU-h/day | 0.376 | 111.0 | 10,664 | embed_gpu_h_day + ke_gpu_h_day |
| `write_gpus_continuous` | Write-path GPUs if run continuously | GPUs | 0.0157 | 4.63 | 444.3 | write_gpu_h_day ÷ 24 |
| `backfill_tokens` | Tokens to re-embed the whole served set (model migration) | tokens | 6.80×10⁹ | 1.36×10¹² | 1.36×10¹⁴ | Σ_tier served_tN × tokens_per_doc × tN_embed_passes |
| `backfill_gpu_h` | GPU-hours for one full re-embed (A6-066 template) | GPU-h | 9.07 | 1,813 | 181,309 | backfill_tokens × emb_fpt_doc ÷ (gpu_peak_flops × mfu_write) ÷ 3,600 |
| `backfill_hours_fleet_a` | Full re-embed wall time on fleet A | h | 0.00227 | 0.453 | 45.3 | backfill_gpu_h ÷ backfill_fleet_a |
| `backfill_hours_fleet_b` | Full re-embed wall time on fleet B | h | 0.0177 | 3.54 | 354.1 | backfill_gpu_h ÷ backfill_fleet_b |
| `backfill_cost` | Full re-embed GPU cost | USD | $16.9 | $12.5k | $1.25M | backfill_gpu_h × gpu_usd_h |
| `light_params` | Light cross-encoder non-embedding params | params | 1.06×10⁷ | 1.06×10⁷ | 1.06×10⁷ | layers × (4h² + 2h·inter) |
| `light_fpt` | Light model FLOPs per token at tokens_light_pair | FLOP/token | 2.36×10⁷ | 2.36×10⁷ | 2.36×10⁷ | 2 × light_params + 4 × layers × seq × h |
| `heavy_fpt` | Heavy reranker FLOPs per token at tokens_heavy_pair | FLOP/token | 9.40×10⁸ | 9.40×10⁸ | 9.40×10⁸ | decoder_fpt(tokens_heavy_pair) |
| `qemb_fpt` | Query-encoder FLOPs per token | FLOP/token | 8.88×10⁸ | 8.88×10⁸ | 8.88×10⁸ | decoder_fpt(query_tokens) |
| `light_pairs_per_s` | Light-rerank pairs/s | pairs/s | 222.8 | 95,158 | 180,779 | exec_lite × cands_light_lite + exec_full × cands_light_auto |
| `heavy_pairs_per_s` | Heavy-rerank pairs/s | pairs/s | 60.1 | 25,847 | 48,834 | exec_full × cands_heavy_auto |
| `highlight_requests_per_s` | Requests/s with highlights | req/s | 2.16 | 863.0 | 1,726 | Σ surface requests × (1 − cache hit where cached) × highlight_frac |
| `highlight_tokens_per_s` | Highlight-scoring tokens/s (light model over every passage of each result) | tokens/s | 28,767 | 1.15×10⁷ | 2.30×10⁷ | highlight_requests × results_per_search × tokens_per_doc |
| `read_gpu_light` | Read-path GPUs busy, light model (mean) | GPUs | 0.0205 | 8.56 | 16.5 | (light_pairs × tokens_light_pair × light_fpt + highlight_tokens × light_fpt(passage)) ÷ (gpu_peak_flops × read_mfu_light) |
| `read_gpu_heavy` | Read-path GPUs busy, heavy reranker + query encoder (mean) | GPUs | 0.059 | 25.4 | 48.0 | (heavy_pairs × tokens_heavy_pair × heavy_fpt + exec_total × query_tokens × qemb_fpt) ÷ (gpu_peak_flops × read_mfu_heavy) |
| `read_gpus_avg` | Read-path GPUs busy (mean) | GPUs | 0.0795 | 34.0 | 64.5 | read_gpu_light + read_gpu_heavy |
| `read_gpu_s_per_full_exec` | GPU-seconds per full-cascade execution (excl. highlights) | GPU-s | 0.0176 | 0.0176 | 0.0176 | (cands_light_auto × tokens_light_pair × light_fpt ÷ mfu_light + cands_heavy_auto × tokens_heavy_pair × heavy_fpt ÷ mfu_heavy) ÷ gpu_peak_flops |
| `read_gpus_primary` | Read-path GPUs provisioned, primary region | GPUs | 1.00 | 241.0 | 229.0 | max(gpu_min_primary, ⌈read_gpus_avg × peak_factor × region_share_primary ÷ read_gpu_headroom⌉) |
| `read_gpus_secondary` | Read-path GPUs provisioned, secondary region | GPUs | 0 | 43.0 | 41.0 | max(gpu_min_secondary, ⌈read_gpus_avg × peak_factor × (1 − share) ÷ headroom⌉) if regions_read ≥ 2 |
| `read_gpus_provisioned` | Read-path GPUs provisioned, all regions | GPUs | 1.00 | 284.0 | 270.0 | primary + secondary |
| `gpu_h_day_total` | GPU-hours/day, write + provisioned read | GPU-h/day | 24.4 | 6,927 | 17,144 | write_gpu_h_day + read_gpus_provisioned × 24 |

#### 6 Serving indexes (per tier, per replica)

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `lex_bytes_t0` | Lexical bytes per doc, T0 | bytes/doc | 2,990 | 2,990 | 2,990 | unique_terms × bytes_per_posting × lex_dict_overhead + positions_t0 × tokens_per_doc × position_bytes_per_token |
| `code_bytes_t0` | Candidate-code bytes per doc (RAM), T0 | bytes/doc | 544.0 | 544.0 | 544.0 | vectors_per_doc_t0 × (code_bits ÷ 8 + vec_overhead_bytes) |
| `rescore_bytes_t0` | Rescoring-vector bytes per doc, T0 | bytes/doc | 4,096 | 4,096 | 4,096 | vectors_per_doc_t0 × rescore_dims × rescore_bytes_per_dim |
| `ram_per_doc_t0` | RAM bytes per doc, T0 | bytes/doc | 7,726 | 7,726 | 7,726 | metadata + code + lex × lex_ram_t0 + rescore × rescore_ram_t0 |
| `ssd_per_doc_t0` | NVMe bytes per doc, T0 | bytes/doc | 0 | 0 | 0 | lex × (1 − lex_ram_t0) + rescore × (1 − rescore_ram_t0) |
| `ram_tier_t0` | RAM per replica, T0 | bytes | 772.6 MB | 154.5 GB | 15.5 TB | served_t0 × ram_per_doc_t0 |
| `ssd_tier_t0` | NVMe per replica, T0 | bytes | 0 B | 0 B | 0 B | served_t0 × ssd_per_doc_t0 |
| `nodes_t0` | Shards (= nodes) per replica, T0 | nodes | 1.00 | 1.00 | 14.0 | RAM tier: ⌈ram ÷ (ram_node × usable)⌉; NVMe tier: max(⌈ram ÷ ssd_node RAM⌉, ⌈ssd ÷ ssd_node NVMe⌉) |
| `shard_capacity_t0` | Shard-queries/s one node sustains, T0 | shard-q/s | 200.0 | 4,800 | 4,800 | node_vcpu × shard_cpu_util × 1000 ÷ cpu_ms_shard_t0 |
| `replicas_primary_t0` | Replicas in the primary region, T0 | replicas | 1.00 | 3.00 | 3.00 | max(min_replicas_primary, ⌈exec_peak × region_share_primary × tier_touch_t0 ÷ shard_capacity_t0⌉) |
| `replicas_secondary_t0` | Replicas in a secondary region, T0 | replicas | 0 | 2.00 | 2.00 | max(min_replicas_secondary, ⌈exec_peak × (1 − share) × touch ÷ capacity⌉) if regions_read ≥ 2 |
| `nodes_all_t0` | Nodes, all replicas and regions, T0 | nodes | 1.00 | 5.00 | 70.0 | nodes_t0 × (replicas_primary_t0 + replicas_secondary_t0) |
| `ssd_iops_util_t0` | NVMe IOPS utilisation per node at primary peak, T0 | fraction | 0 | 0 | 0 | (exec_peak × share × touch ÷ replicas_primary) × (rescore_reads × (1 − rescore_ram) + lex_ssd_reads × (1 − lex_ram)) ÷ ssd_node_iops |
| `lex_bytes_t1` | Lexical bytes per doc, T1 | bytes/doc | 990.0 | 990.0 | 990.0 | unique_terms × bytes_per_posting × lex_dict_overhead + positions_t1 × tokens_per_doc × position_bytes_per_token |
| `code_bytes_t1` | Candidate-code bytes per doc (RAM), T1 | bytes/doc | 136.0 | 136.0 | 136.0 | vectors_per_doc_t1 × (code_bits ÷ 8 + vec_overhead_bytes) |
| `rescore_bytes_t1` | Rescoring-vector bytes per doc, T1 | bytes/doc | 1,024 | 1,024 | 1,024 | vectors_per_doc_t1 × rescore_dims × rescore_bytes_per_dim |
| `ram_per_doc_t1` | RAM bytes per doc, T1 | bytes/doc | 1,222 | 1,222 | 1,222 | metadata + code + lex × lex_ram_t1 + rescore × rescore_ram_t1 |
| `ssd_per_doc_t1` | NVMe bytes per doc, T1 | bytes/doc | 1,024 | 1,024 | 1,024 | lex × (1 − lex_ram_t1) + rescore × (1 − rescore_ram_t1) |
| `ram_tier_t1` | RAM per replica, T1 | bytes | 488.8 MB | 97.8 GB | 9.78 TB | served_t1 × ram_per_doc_t1 |
| `ssd_tier_t1` | NVMe per replica, T1 | bytes | 409.6 MB | 81.9 GB | 8.19 TB | served_t1 × ssd_per_doc_t1 |
| `nodes_t1` | Shards (= nodes) per replica, T1 | nodes | 1.00 | 1.00 | 13.0 | RAM tier: ⌈ram ÷ (ram_node × usable)⌉; NVMe tier: max(⌈ram ÷ ssd_node RAM⌉, ⌈ssd ÷ ssd_node NVMe⌉) |
| `shard_capacity_t1` | Shard-queries/s one node sustains, T1 | shard-q/s | 400.0 | 6,400 | 6,400 | node_vcpu × shard_cpu_util × 1000 ÷ cpu_ms_shard_t1 |
| `replicas_primary_t1` | Replicas in the primary region, T1 | replicas | 1.00 | 3.00 | 3.00 | max(min_replicas_primary, ⌈exec_peak × region_share_primary × tier_touch_t1 ÷ shard_capacity_t1⌉) |
| `replicas_secondary_t1` | Replicas in a secondary region, T1 | replicas | 0 | 2.00 | 2.00 | max(min_replicas_secondary, ⌈exec_peak × (1 − share) × touch ÷ capacity⌉) if regions_read ≥ 2 |
| `nodes_all_t1` | Nodes, all replicas and regions, T1 | nodes | 1.00 | 5.00 | 65.0 | nodes_t1 × (replicas_primary_t1 + replicas_secondary_t1) |
| `ssd_iops_util_t1` | NVMe IOPS utilisation per node at primary peak, T1 | fraction | 0.2% | 4.8% | 4.6% | (exec_peak × share × touch ÷ replicas_primary) × (rescore_reads × (1 − rescore_ram) + lex_ssd_reads × (1 − lex_ram)) ÷ ssd_node_iops |
| `lex_bytes_t2` | Lexical bytes per doc, T2 | bytes/doc | 990.0 | 990.0 | 990.0 | unique_terms × bytes_per_posting × lex_dict_overhead + positions_t2 × tokens_per_doc × position_bytes_per_token |
| `code_bytes_t2` | Candidate-code bytes per doc (RAM), T2 | bytes/doc | 136.0 | 136.0 | 136.0 | vectors_per_doc_t2 × (code_bits ÷ 8 + vec_overhead_bytes) |
| `rescore_bytes_t2` | Rescoring-vector bytes per doc, T2 | bytes/doc | 1,024 | 1,024 | 1,024 | vectors_per_doc_t2 × rescore_dims × rescore_bytes_per_dim |
| `ram_per_doc_t2` | RAM bytes per doc, T2 | bytes/doc | 232.0 | 232.0 | 232.0 | metadata + code + lex × lex_ram_t2 + rescore × rescore_ram_t2 |
| `ssd_per_doc_t2` | NVMe bytes per doc, T2 | bytes/doc | 2,014 | 2,014 | 2,014 | lex × (1 − lex_ram_t2) + rescore × (1 − rescore_ram_t2) |
| `ram_tier_t2` | RAM per replica, T2 | bytes | 1.04 GB | 208.8 GB | 20.9 TB | served_t2 × ram_per_doc_t2 |
| `ssd_tier_t2` | NVMe per replica, T2 | bytes | 9.06 GB | 1.81 TB | 181.3 TB | served_t2 × ssd_per_doc_t2 |
| `nodes_t2` | Shards (= nodes) per replica, T2 | nodes | 1.00 | 1.00 | 28.0 | RAM tier: ⌈ram ÷ (ram_node × usable)⌉; NVMe tier: max(⌈ram ÷ ssd_node RAM⌉, ⌈ssd ÷ ssd_node NVMe⌉) |
| `shard_capacity_t2` | Shard-queries/s one node sustains, T2 | shard-q/s | 266.7 | 4,267 | 4,267 | node_vcpu × shard_cpu_util × 1000 ÷ cpu_ms_shard_t2 |
| `replicas_primary_t2` | Replicas in the primary region, T2 | replicas | 1.00 | 3.00 | 3.00 | max(min_replicas_primary, ⌈exec_peak × region_share_primary × tier_touch_t2 ÷ shard_capacity_t2⌉) |
| `replicas_secondary_t2` | Replicas in a secondary region, T2 | replicas | 0 | 2.00 | 2.00 | max(min_replicas_secondary, ⌈exec_peak × (1 − share) × touch ÷ capacity⌉) if regions_read ≥ 2 |
| `nodes_all_t2` | Nodes, all replicas and regions, T2 | nodes | 1.00 | 5.00 | 140.0 | nodes_t2 × (replicas_primary_t2 + replicas_secondary_t2) |
| `ssd_iops_util_t2` | NVMe IOPS utilisation per node at primary peak, T2 | fraction | 0.3% | 7.7% | 7.4% | (exec_peak × share × touch ÷ replicas_primary) × (rescore_reads × (1 − rescore_ram) + lex_ssd_reads × (1 − lex_ram)) ÷ ssd_node_iops |
| `index_ram_per_replica` | Serving-index RAM per full replica | bytes | 2.31 GB | 461.1 GB | 46.1 TB | Σ ram_tier_tN |
| `index_ssd_per_replica` | Serving-index NVMe per full replica | bytes | 9.47 GB | 1.89 TB | 189.5 TB | Σ ssd_tier_tN |
| `index_ram_all` | Serving-index RAM, all replicas and regions | bytes | 2.31 GB | 2.31 TB | 230.5 TB | Σ_tier ram_tier_tN × (replicas_primary_tN + replicas_secondary_tN) |
| `index_ssd_all` | Serving-index NVMe, all replicas and regions | bytes | 9.47 GB | 9.47 TB | 947.3 TB | Σ_tier ssd_tier_tN × (replicas_primary_tN + replicas_secondary_tN) |
| `index_nodes_all` | Serving-index nodes, all tiers, replicas and regions | nodes | 3.00 | 15.0 | 275.0 | Σ nodes_all_tN |
| `fanout_per_exec` | Shard RPCs per retrieval execution (one replica) | shards | 2.70 | 2.70 | 46.6 | Σ nodes_tN × tier_touch_tN |
| `shard_rpcs_peak` | Shard RPCs/s at peak, all regions | RPC/s | 41.8 | 29,473 | 486,454 | exec_peak × fanout_per_exec |
| `p_all_shards_on_time` | P(every touched shard answers within its own p99) (A6-106 template) | probability | 97.3% | 97.3% | 62.6% | shard_on_time_p ^ fanout_per_exec |
| `lexical_bytes_all_docs` | Lexical postings bytes, all served docs (one copy) | bytes | 5.15 GB | 1.03 TB | 103.0 TB | Σ served_tN × lex_bytes_tN |
| `vector_code_bytes` | Candidate codes, all vectors (one copy) (A6-096 template) | bytes | 720.8 MB | 144.2 GB | 14.4 TB | Σ served_tN × code_bytes_tN |
| `vector_rescore_bytes` | Rescoring vectors, all vectors (one copy) | bytes | 5.43 GB | 1.09 TB | 108.5 TB | Σ served_tN × rescore_bytes_tN |
| `vector_fp32_bytes` | Same vectors at float32 (comparison only) | bytes | 21.7 GB | 4.34 TB | 434.2 TB | vectors_total × rescore_dims × 4 |
| `hnsw_ram_bytes` | Same vectors in an HNSW float32 index (FAISS formula; comparison only) | bytes | 23.1 GB | 4.61 TB | 461.3 TB | vectors_total × (rescore_dims × 4 + hnsw_m × 2 × 4) |
| `simhash_bytes_total` | Simhash tables | bytes | 160.0 MB | 32.0 GB | 3.20 TB | served_docs × simhash_bytes × simhash_copies |

#### 7 Storage: content store, crawl history, KE, state

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `content_bytes_per_doc` | Content-store bytes per served doc | bytes/doc | 3,500 | 3,500 | 3,500 | text_bytes_per_doc ÷ content_compression + content_extras_bytes |
| `content_store_region` | Content store per region | bytes | 17.5 GB | 3.50 TB | 350.0 TB | served_docs × content_bytes_per_doc |
| `content_store_all` | Content store, all regions | bytes | 17.5 GB | 7.00 TB | 700.0 TB | content_store_region × regions_read |
| `content_reads_per_s` | Content-store reads/s (rerank candidates + Contents hits) | reads/s | 227.0 | 96,858 | 184,179 | exec_lite × cands_light_lite + exec_full × cands_light_auto + contents_urls × contents_cache_hit |
| `content_gets_per_s` | Object-store GETs/s behind the cache | GET/s | 45.4 | 19,372 | 36,836 | content_reads_per_s × (1 − content_cache_hit) |
| `content_cache_region` | Content cache per region | bytes | 875.0 MB | 175.0 GB | 17.5 TB | content_store_region × content_cache_fraction |
| `history_payload_bytes` | Crawl-history payload bytes (own crawl; external archive versions excluded) | bytes | 257.4 GB | 511.6 TB | 48.3 PB | (history_payload_rows − external_archive_versions) × raw_payload_bytes |
| `history_meta_bytes` | Crawl-history metadata bytes | bytes | 3.10 GB | 7.20 TB | 564.7 TB | history_rows × obs_meta_bytes |
| `history_bytes` | Crawl history, total | bytes | 260.5 GB | 518.8 TB | 48.9 PB | payload + metadata |
| `history_growth_per_day` | Crawl-history growth/day before expiry | bytes/day | 8.68 GB/day | 2.88 TB/day | 271.5 TB/day | payload_rows_per_day × raw_payload_bytes + obs_rows_per_day × obs_meta_bytes |
| `history_hot_bytes` | Crawl history in the standard class | bytes | 260.5 GB | 86.5 TB | 8.15 PB | history_bytes × min(1, history_hot_days ÷ retention) |
| `history_cold_bytes` | Crawl history in the cold class | bytes | 0 B | 432.4 TB | 40.7 PB | history_bytes − history_hot_bytes |
| `vendor_raw_bytes` | Vendor delivery raw bytes retained | bytes | 30.0 MB | 3.60 TB | 36.0 TB | vendor_rows_per_day × vendor_row_bytes × retention |
| `snapshot_index_bytes_total` | Snapshot version index | bytes | 234.0 MB | 465.1 GB | 43.9 TB | history_payload_rows × snapshot_index_bytes |
| `ke_table_bytes` | KE tables (claims + evidence + revisions) | bytes | 289.0 MB | 8.67 TB | 86.7 TB | ke_claims × claim_bytes + ke_evidence_rows × evidence_bytes + ke_revisions × revision_bytes |
| `ke_hot_bytes` | KE query-engine hot set per replica (entity vectors + FTS + adjacency + claim index) | bytes | 43.6 MB | 1.31 TB | 13.1 TB | entities × (entity_vector + entity_fts) + ke_claims × (relation_fraction × 2 × edge_bytes + claim_index_bytes) |
| `ke_nodes_per_replica` | KE query nodes per replica | nodes | 1.00 | 2.00 | 12.0 | ⌈ke_hot_bytes ÷ (ram_node_gib × GiB × node_ram_usable)⌉ |
| `ke_subrequests_peak` | KE sub-requests/s at peak | sub-req/s | 36.0 | 1.20×10⁶ | 90,000 | ke_qps_peak × ke_backends_touched × ke_shards_touched |
| `ke_replicas_primary` | KE replicas, primary region | replicas | 1.00 | 11.0 | 3.00 | max(min_replicas_primary, ⌈sub-req × share × ke_cpu_ms ÷ 1000 ÷ (nodes × vcpu × shard_cpu_util)⌉) |
| `ke_replicas_secondary` | KE replicas, secondary region | replicas | 0 | 2.00 | 2.00 | as primary with (1 − share), if regions_read ≥ 2 |
| `ke_nodes_all` | KE query nodes, all replicas and regions | nodes | 1.00 | 26.0 | 60.0 | ke_nodes_per_replica × (primary + secondary) |
| `feature_store_bytes` | Feature store | bytes | 474.0 MB | 138.8 GB | 11.0 TB | (served_docs + frontier_hot_urls) × url_feature_bytes + host_rows × host_feature_bytes |
| `kv_state_bytes` | KV state (hot frontier + Bloom + simhash + features + version index), one copy | bytes | 1.33 GB | 799.9 GB | 73.9 TB | frontier_hot + bloom + simhash + feature_store + snapshot_index |
| `kv_nodes` | KV-state nodes (NVMe nodes; write region) | nodes | 1.00 | 3.00 | 12.0 | ⌈kv_state_bytes ÷ (ssd_node_tb × 10¹² × node_ssd_usable)⌉ × kv_replicas |
| `object_storage_bytes` | Object storage, all classes and regions | bytes | 278.9 GB | 539.3 TB | 49.8 PB | history + content_store_all + frontier_cold + ke_tables + vendor_raw |
| `storage_total_bytes` | All stored bytes (object storage + serving RAM/NVMe copies + KV copies) | bytes | 292.0 GB | 553.5 TB | 51.2 PB | object_storage + index_ram_all + index_ssd_all + kv_state × kv_replicas |

#### 8 Cross-region replication and platform state

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `index_bytes_per_doc_avg` | Serving-index bytes per doc, served-share weighted | bytes/doc | 2,356 | 2,356 | 2,356 | Σ tN_share × (ram_per_doc_tN + ssd_per_doc_tN) |
| `repl_bytes_per_day` | Cross-region bytes/day to each secondary region | bytes/day | 393.2 MB/day | 130.4 GB/day | 11.5 TB/day | docs_embedded × (content_bytes_per_doc + index_bytes_per_doc_avg) × repl_amplification + ke_claims_written × claim_bytes |
| `repl_gbps` | Cross-region bandwidth per secondary, mean | Gbit/s | 3.64×10⁻⁵ | 0.0121 | 1.06 | repl_bytes_per_day × 8 ÷ 86,400 ÷ 10⁹ |
| `region_seed_bytes` | Bytes to seed a new read region | bytes | 29.3 GB | 7.16 TB | 598.7 TB | content_store_region + index_ram_per_replica + index_ssd_per_replica + ke_hot_bytes |
| `region_seed_hours_100g` | Seeding time at 100 Gbit/s | h | 6.52×10⁻⁴ | 0.159 | 13.3 | region_seed_bytes × 8 ÷ 10¹¹ ÷ 3,600 |
| `queue_bytes_peak` | Admission-queue memory at peak (B1 D7) | bytes | 6.14 KB | 4.10 MB | 4.10 MB | ext_peak × queued_fraction × max_queue_s × request_bytes |
| `idempotency_bytes` | Idempotency store (B1 D8) | bytes | 2.43 MB | 973.2 MB | 1.95 GB | (agent_runs + req_websets + req_monitors_api) × idem_retention_h × 3,600 × idem_record_bytes |
| `result_cache_bytes` | Result cache per region (B1 D9) | bytes | 266.4 MB | 106.6 GB | 213.1 GB | (req_lite + req_auto + req_answer) × result_cache_ttl_s × result_entry_bytes |

#### 9 LLM tokens (priced by K4; gateway may use external providers, Q-30)

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `tok_answer` | LLM tokens/s: Answer synthesis | tokens/s | 1,300 | 520,000 | 1.04×10⁶ | req_answer × answer_tokens |
| `tok_auto_schema` | LLM tokens/s: auto with outputSchema | tokens/s | 562.5 | 225,000 | 450,000 | req_auto × schema_fraction_auto × schema_tokens |
| `tok_deep_lite` | LLM tokens/s: deep-lite loops | tokens/s | 3,000 | 1.20×10⁶ | 2.40×10⁶ | req_deep_lite × deep_lite_tokens |
| `tok_deep` | LLM tokens/s: deep loops | tokens/s | 3,000 | 1.20×10⁶ | 2.40×10⁶ | req_deep × deep_tokens |
| `tok_agent` | LLM tokens/s: Agent runs | tokens/s | 625.0 | 250,000 | 500,000 | agent_runs × agent_tokens_per_run |
| `tok_websets` | LLM tokens/s: Websets verification | tokens/s | 2,000 | 2.00×10⁶ | 2.00×10⁶ | websets_active × verifications/s × tokens/verification |
| `tok_monitors` | LLM tokens/s: Monitor judge + compose | tokens/s | 0.694 | 6,944 | 69,444 | monitor_runs × monitor_judge_tokens |
| `tok_summaries` | LLM tokens/s: Contents summaries | tokens/s | 500.0 | 200,000 | 400,000 | contents_urls × summary_fraction × summary_tokens |
| `llm_tokens_per_day` | LLM tokens/day, all products | tokens/day | 9.49×10⁸ | 4.84×10¹¹ | 8.00×10¹¹ | Σ tok_* × 86,400 |

#### 10 Headline cost drivers (on-demand list, per month; K4 refines)

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `cost_index_fleet` | Serving-index fleet | USD/month | $1.39k | $126.5k | $2.29M | Σ_tier nodes_all_tN × node price × hours |
| `cost_ke_fleet` | KE query fleet | USD/month | $386.3 | $241.1k | $556.3k | ke_nodes_all × ram_node_usd_h × hours |
| `cost_read_gpu` | Read-path GPUs (rerank, highlights, query encode) | USD/month | $1.36k | $1.43M | $1.36M | read_gpus_provisioned × gpu_usd_h × hours |
| `cost_embed_gpu` | Write-path embedding GPUs | USD/month | $8.75 | $8.81k | $854.0k | embed_gpu_h_day × hours ÷ 24 × gpu_usd_h |
| `cost_ke_gpu` | Write-path claim-extraction GPUs | USD/month | $12.5 | $14.4k | $1.38M | ke_gpu_h_day × hours ÷ 24 × gpu_usd_h |
| `cost_render_fleet` | Render fleet | USD/month | $260.6 | $12.5k | $1.04M | render_nodes × cpu_node_usd_h × hours |
| `cost_cpu_fleets` | Fetch + processing + gateway fleets | USD/month | $781.8 | $18.8k | $262.7k | (fetch_nodes + proc_nodes + ⌈exec_peak × gateway_cpu_ms ÷ 1000 ÷ (vcpu × util)⌉) × cpu_node_usd_h × hours |
| `cost_kv_fleet` | KV-state fleet | USD/month | $500.8 | $24.1k | $96.2k | kv_nodes × ssd_node_usd_h × hours |
| `cost_history` | Crawl-history storage (+ PUTs) | USD/month | $5.49 | $3.55k | $334.6k | hot ÷ 10⁹ × standard + cold ÷ 10⁹ × cold + growth ÷ pack × 30.4 × PUT price |
| `cost_content_storage_std` | Content store, standard class: storage + GETs | USD/month | $48.1 | $20.5k | $53.4k | content_store_all ÷ 10⁹ × standard + content_gets × s/month ÷ 1000 × GET price |
| `cost_content_storage_express` | Content store, express class: storage + GETs + retrieval | USD/month | $5.75 | $2.40k | $80.1k | content_store_all ÷ 10⁹ × express + GETs × express GET + GET bytes × retrieval |
| `cost_content` | Content store (chosen class) + cache nodes | USD/month | $548.9 | $36.5k | $69.5k | chosen class + ⌈content_cache_region ÷ NVMe⌉ × regions × ssd price × hours |
| `cost_other_storage` | Frontier cold + KE tables + vendor raw (standard class) | USD/month | $0.0193 | $282.9 | $5.10k | (frontier_cold + ke_tables + vendor_raw) ÷ 10⁹ × standard |
| `cost_replication` | Cross-region transfer | USD/month | $0 | $79.3 | $6.99k | repl_bytes_per_day × days ÷ 10⁹ × price × (regions_read − 1) |
| `cost_total_ex_llm` | Total, excluding LLM tokens and people | USD/month | $5.25k | $1.91M | $8.25M | Σ cost_* above |
| `cost_per_1k_requests` | Infrastructure cost per 1,000 external requests (excl. LLM) | USD/1k req | 0.4 | 0.364 | 0.785 | cost_total_ex_llm ÷ (ext_req_per_s × hours × 3,600) × 1,000 |

#### 11 Latency and freshness budget checks (critical-path p50 allocations; percentiles do not add)

| id | quantity | unit | v0 | prior (A6) | design point | formula |
|---|---|---|---|---|---|---|
| `bud_auto_sum` | auto p50 critical-path allocation, total | ms | 525.0 | 525.0 | 525.0 | Σ bud_auto_* |
| `bud_auto_slack` | auto p50 slack against slo_auto_p50 | ms | 475.0 | 475.0 | 475.0 | slo_auto_p50 − bud_auto_sum |
| `bud_lite_sum` | lite p50 critical-path allocation, total | ms | 188.0 | 188.0 | 188.0 | Σ bud_lite_* |
| `bud_lite_slack` | lite p50 slack against slo_lite_p50 | ms | 12.0 | 12.0 | 12.0 | slo_lite_p50 − bud_lite_sum |
| `bud_l1_sum` | L1 crawl→retrievable p50 allocation, total | s | 200.0 | 200.0 | 200.0 | Σ bud_l1_* |
| `bud_l1_slack` | L1 p50 slack against slo_l1_p50_s | s | 100.0 | 100.0 | 100.0 | slo_l1_p50_s − bud_l1_sum |
| `heavy_rerank_gpu_ms` | Heavy-rerank GPU compute per auto execution (one GPU) | ms | 14.6 | 14.6 | 14.6 | cands_heavy_auto × tokens_heavy_pair × heavy_fpt ÷ (gpu_peak_flops × read_mfu_heavy) × 1000 |
| `light_rerank_gpu_ms` | Light-rerank GPU compute per auto execution (one GPU) | ms | 3.05 | 3.05 | 3.05 | cands_light_auto × tokens_light_pair × light_fpt ÷ (gpu_peak_flops × read_mfu_light) × 1000 |

### Cost drivers at the design point (ranked)

| rank | driver | $/month | share |
|---|---|---|---|
| 1 | Serving-index fleet (`cost_index_fleet`) | $2.29M | 28% |
| 2 | Write-path claim-extraction GPUs (`cost_ke_gpu`) | $1.38M | 17% |
| 3 | Read-path GPUs (rerank, highlights, query encode) (`cost_read_gpu`) | $1.36M | 16% |
| 4 | Render fleet (`cost_render_fleet`) | $1.04M | 13% |
| 5 | Write-path embedding GPUs (`cost_embed_gpu`) | $854.0k | 10% |
| 6 | KE query fleet (`cost_ke_fleet`) | $556.3k | 7% |
| 7 | Crawl-history storage (+ PUTs) (`cost_history`) | $334.6k | 4% |
| 8 | Fetch + processing + gateway fleets (`cost_cpu_fleets`) | $262.7k | 3% |
| 9 | KV-state fleet (`cost_kv_fleet`) | $96.2k | 1% |
| 10 | Content store (chosen class) + cache nodes (`cost_content`) | $69.5k | 1% |
| 11 | Cross-region transfer (`cost_replication`) | $6.99k | 0% |
| 12 | Frontier cold + KE tables + vendor raw (standard class) (`cost_other_storage`) | $5.10k | 0% |
| — | **Total (excl. LLM tokens)** | **$8.25M** | 100% |
| — | LLM tokens (`llm_tokens_per_day`), unpriced here | 8.00×10¹¹ tokens/day | — |

### Sensitivity (design point; one assumption at a time)

Ranked by the larger swing in total $/month. Cells give the change against the design point.

| rank | assumption | base | low → Δ | high → Δ | Δ total $/mo (lo / hi) | Δ index RAM | Δ GPU-h/day | Δ stored bytes | Δ LLM tok/day |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `served_docs` | 1.00×10¹¹ | 5.00×10¹⁰ | 2.00×10¹¹ | -30% / +60% | -50% / +100% | -22% / +44% | -30% / +60% | +0% / +0% |
| 2 | `lex_ram_t2` | 0 | 0 | 1.00 | +0% / +56% | +0% / +193% | +0% / +0% | +0% / +0% | +0% / +0% |
| 3 | `text_bytes_per_doc` | 6,000 | 3,000 | 12,000 | -15% / +34% | -4% / +9% | -32% / +73% | -0% / +1% | +0% / +0% |
| 4 | `ke_extract_params` | 1.50×10⁹ | 6.00×10⁸ | 4.00×10⁹ | -10% / +28% | +0% / +0% | -23% / +64% | +0% / +0% | +0% / +0% |
| 5 | `t0_share` | 0.02 | 0.01 | 0.04 | -11% / +21% | -16% / +33% | -10% / +20% | -11% / +22% | +0% / +0% |
| 6 | `cands_heavy_auto` | 15.0 | 8.00 | 40.0 | -6% / +20% | +0% / +0% | -13% / +46% | +0% / +0% | +0% / +0% |
| 7 | `peak_factor` | 2.50 | 1.50 | 5.00 | -7% / +18% | +0% / +7% | -15% / +38% | +0% / +0% | +0% / +0% |
| 8 | `ext_req_per_s` | 4,000 | 2,000 | 8,000 | -8% / +17% | +0% / +7% | -18% / +35% | +0% / +0% | -39% / +78% |
| 9 | `ke_extract_fraction` | 0.1 | 0.05 | 0.2 | -8% / +17% | +0% / +0% | -19% / +38% | +0% / +0% | +0% / +0% |
| 10 | `discovery_fetch_per_day` | 2.50×10⁹ | 1.25×10⁹ | 5.00×10⁹ | -8% / +15% | +0% / +0% | -9% / +18% | -20% / +39% | +0% / +0% |
| 11 | `render_fraction` | 0.12 | 0.06 | 0.24 | -6% / +13% | +0% / +0% | +0% / +0% | +0% / +0% | +0% / +0% |
| 12 | `refresh_days_t2` | 45.0 | 22.5 | 90.0 | +12% / -6% | +0% / +0% | +15% / -8% | +22% / -11% | +0% / +0% |
| 13 | `mfu_write` | 0.25 | 0.125 | 0.5 | +10% / -5% | +0% / +0% | +24% / -12% | +0% / +0% | +0% / +0% |
| 14 | `code_bits` | 1,024 | 256.0 | 2,048 | -7% / +9% | -22% / +29% | +0% / +0% | -0% / +0% | +0% / +0% |
| 15 | `websets_active` | 1,000 | 500.0 | 10,000 | -0% / +8% | +0% / +0% | -1% / +19% | +0% / +0% | -11% / +194% |
| 16 | `change_fraction` | 0.25 | 0.125 | 0.5 | -4% / +8% | +0% / +0% | -9% / +19% | +0% / +0% | +0% / +0% |
| 17 | `min_replicas_primary` | 3.00 | 2.00 | 4.00 | -7% / +7% | -20% / +20% | +0% / +0% | -0% / +0% | +0% / +0% |
| 18 | `vectors_per_doc_t0` | 4.00 | 1.00 | 8.00 | -3% / +4% | -15% / +20% | +0% / +0% | -0% / +0% | +0% / +0% |
| 19 | `s3_cold_usd_gb_mo` | 0.004 | 0.002 | 0.0125 | -1% / +4% | +0% / +0% | +0% / +0% | +0% / +0% | +0% / +0% |
| 20 | `raw_payload_bytes` | 44,000 | 22,000 | 88,000 | -2% / +4% | +0% / +0% | +0% / +0% | -47% / +94% | +0% / +0% |
| 21 | `history_retention_days` | 180.0 | 90.0 | 365.0 | -1% / +3% | +0% / +0% | +0% / +0% | -48% / +98% | +0% / +0% |
| 22 | `cands_light_auto` | 50.0 | 25.0 | 100.0 | -1% / +3% | +0% / +0% | -3% / +6% | +0% / +0% | +0% / +0% |
| 23 | `rescore_ram_t1` | 0 | 0 | 1.00 | +0% / +3% | +0% / +18% | +0% / +0% | +0% / +0% | +0% / +0% |
| 24 | `identical_refresh_fraction` | 0.3 | 0.15 | 0.6 | +1% / -1% | +0% / +0% | +0% / +0% | +12% / -24% | +0% / +0% |
| 25 | `content_cache_hit` | 0.8 | 0.6 | 0.95 | +0% / -0% | +0% / +0% | +0% / +0% | +0% / +0% | +0% / +0% |
| 26 | `agent_tokens_per_run` | 250,000 | 100,000 | 1.00×10⁶ | +0% / +0% | +0% / +0% | +0% / +0% | +0% / +0% | -3% / +16% |

### Latency targets carried from B1 (REQ-B1-35)

All are server-side, measured from gateway ingress to the last byte (REQ-A4-10), and PROPOSED (E5).

| target | value | unit | measured at |
|---|---|---|---|
| lite p50 target (server-side) (`slo_lite_p50`) | 200.0 | ms | server: gateway ingress → last byte |
| lite p99 target (`slo_lite_p99`) | 600.0 | ms | server: gateway ingress → last byte |
| lite server deadline (`slo_lite_deadline`) | 1,000 | ms | server: gateway ingress → last byte |
| auto p50 target (no synthesis) (`slo_auto_p50`) | 1,000 | ms | server: gateway ingress → last byte |
| auto p99 target (`slo_auto_p99`) | 2,500 | ms | server: gateway ingress → last byte |
| auto server deadline (no live fetch) (`slo_auto_deadline`) | 5,000 | ms | server: gateway ingress → last byte |
| deep-lite p50 target (`slo_deeplite_p50`) | 4,000 | ms | server: gateway ingress → last byte |
| deep-lite p99 target (`slo_deeplite_p99`) | 8,000 | ms | server: gateway ingress → last byte |
| deep p50 target (`slo_deep_p50`) | 10,000 | ms | server: gateway ingress → last byte |
| deep p99 target (`slo_deep_p99`) | 30,000 | ms | server: gateway ingress → last byte |
| Contents cached (<= 10 URLs; no highlights) p50 (`slo_contents_p50`) | 150.0 | ms | server: gateway ingress → last byte |
| Contents cached p99 (`slo_contents_p99`) | 600.0 | ms | server: gateway ingress → last byte |
| Answer p50 (`slo_answer_p50`) | 2,000 | ms | server: gateway ingress → last byte |
| Answer p99 (`slo_answer_p99`) | 6,000 | ms | server: gateway ingress → last byte |
| Lane L1 crawl->retrievable p50 (`slo_l1_p50_s`) | 300.0 | s | index publication − observation (INV-7) |
| Lane L1 crawl->retrievable p99 (`slo_l1_p99_s`) | 1,800 | s | index publication − observation (INV-7) |

### A6 arithmetic templates, re-based (REQ-A6-11)

| A6 id | template | worksheet id | prior (A6) | design point |
|---|---|---|---|---|
| A6-019 | Frontier bytes | `frontier_all_hot_bytes` | 4.00 TB | 400.0 TB |
| A6-026 | Refresh feasibility: one sweep of the served set | `sweep_days` | 12.5 | 13.1 |
| A6-026 | Refresh feasibility: attempts/s for a daily full refresh | `daily_full_refresh_attempts_per_s` | 14,468 | 1.45×10⁶ |
| A6-027 | Little's law for renders (provisioned contexts) | `render_concurrency_peak` | 1,000 | 95,536 |
| A6-066 | Backfill: one full re-embed on fleet B | `backfill_hours_fleet_b` | 3.54 | 354.1 |
| A6-084 | KE ingest: claim rows written/s | `stage_claims_per_s` | 2,084 | 100,033 |
| A6-096 | Vector bytes: candidate codes (one copy) | `vector_code_bytes` | 144.2 GB | 14.4 TB |
| A6-096 | Vector bytes: same vectors at float32 | `vector_fp32_bytes` | 4.34 TB | 434.2 TB |
| A6-106 | Shard fan-out tail: P(all touched shards on time) | `p_all_shards_on_time` | 97.3% | 62.6% |

### Assumption usage check

Every assumption is read by a formula, except the SLO targets that are only displayed above: `slo_answer_p50`, `slo_answer_p99`, `slo_auto_deadline`, `slo_auto_p99`, `slo_contents_p50`, `slo_contents_p99`, `slo_deep_p50`, `slo_deep_p99`, `slo_deeplite_p50`, `slo_deeplite_p99`, `slo_l1_p99_s`, `slo_lite_deadline`, `slo_lite_p99`.
Unused non-SLO assumptions: **none**.

## Open questions

1. **Design-point load (q-candidate 1).** Is 4,000 req/s mean / 10,000 peak (≈ 5× Exa's 2026-10 average), with the §3 surface mix, the right design point until K1 measures a mix? *Hedge:* every load-driven line is linear in `ext_req_per_s`. The sensitivity table gives the slope (+17% total per doubling).
2. **Crawl-history retention (q-candidate 2; Q-32).** Is 180 days of payload retention right? It gives a ~6-month Snapshot window over our own crawl at 48.9 PB. 365 days doubles the bytes for +3% cost. Importing an external archive (Exa's "two decades", 04_A4 F15) is a separate decision.
3. **KE extraction budget (q-candidate 3).** Should model-based extraction be capped at ~10% of docs with a ≤ 1.5B model (≈ 274 GPUs)? Or should the KE get broader coverage at +17–28% total cost? F2 must state per-type coverage targets.
4. **The LLM cost basis (q-candidate 4; Q-30).** ~8×10¹¹ tokens/day are unpriced. K4 needs the gateway stance (external providers vs self-hosted open models) to price them, and it is likely the largest cost. *Hedge:* the worksheet emits tokens per product, so K4 multiplies by a dated price list.
5. **Tail postings on NVMe (q-candidate 5).** Accept the lite-tier p99 risk of NVMe-resident tail postings (D4), given that all-RAM costs +56%?
6. **Unread prices.** NAT and egress-proxy processing for crawling, Intelligent-Tiering monitoring fees, and EU-region price deltas were not read. K4 must read them (RK-B2-5).
7. **Unmeasured per-stage costs.** Parse CPU, shard-query CPU, render memory, MFU per model and the attempts-per-success ratio are E5. C4, C5, D1, G1, G3 and E3 each own a measurement and update `assumptions.csv`.
8. **Exa's tier-touch behaviour** (01_A7 open question 3) remains unknown. Our 0.7 T2 touch probability is a routing proposal (H1).

## Spec requirements emitted

1. **REQ-B2-01 (MUST)** Every back-of-envelope number in the spec names its worksheet id, scenario, unit and population. *Acceptance:* a lint finds a worksheet id on every capacity figure in Parts II and IV–XII.
2. **REQ-B2-02 (MUST)** The worksheet is the single source of capacity numbers. Changes go through `assumptions.csv` (value, unit, E-class, source, rationale), and `capacity_output.md` is regenerated. *Acceptance:* `python3 docs/design/capacity/capacity.py --check` passes in CI, and the usage check reports no unused non-display assumption.
3. **REQ-B2-03 (MUST)** The crawl history has a retention policy and a byte budget. Payload rows expire at `history_retention_days`, move to a cold class after `history_hot_days`, and byte-identical refreshes store pointers. *Acceptance:* a storage-growth alarm fires when daily growth exceeds `history_growth_per_day` × 1.2, and an expiry job's lag is monitored.
4. **REQ-B2-04 (MUST)** Each value tier has a published RAM and NVMe byte budget per doc (`ram_per_doc_tN`, `ssd_per_doc_tN`). An index build that exceeds a budget fails its release gate. *Acceptance:* the G5 release check compares measured bytes per doc with the budget.
5. **REQ-B2-05 (MUST)** A candidate is never returned on its compressed-code score alone. It is rescored or reranked. *Acceptance:* a trace shows a rescoring or rerank span for every returned candidate.
6. **REQ-B2-06 (MUST)** Interactive tiers rerank through a cascade whose heavy stage sees at most `cands_heavy_auto` candidates per execution. *Acceptance:* the trace counts heavy-stage pairs, and the GPU-seconds per execution stay at or below 1.2 × `read_gpu_s_per_full_exec`.
7. **REQ-B2-07 (SHOULD)** Render escalation is budgeted at `render_fraction` of successful background fetches, with an alarm at 1.25× and per-host attribution. *Acceptance:* a dashboard metric and an alarm test.
8. **REQ-B2-08 (MUST)** Re-embedding and re-extraction run only for new docs and for refreshes whose change signal exceeds the threshold. Byte-identical and simhash-unchanged refreshes update metadata only. *Acceptance:* the ratio of embedded docs to refreshes stays at or below `change_fraction` + 0.05 over a day.
9. **REQ-B2-09 (MUST)** Each serving tier keeps at least `min_replicas_primary` replicas in the primary region and `min_replicas_secondary` per secondary. Replicas are added when the peak per-node shard-query load exceeds `shard_capacity_tN`. *Acceptance:* the capacity planner's output matches the worksheet rule.
10. **REQ-B2-10 (MUST)** Every shard RPC has a sub-deadline within its tier's retrieval allocation, is hedged after its p95, and late shards are excluded from fusion with `PARTIAL_RESULTS`. *Acceptance:* a fault-injection test delays one shard and the response meets the tier deadline.
11. **REQ-B2-11 (MUST)** Model-based claim extraction is budgeted: at most `ke_extract_fraction` of processed docs, with a model of at most `ke_extract_params` parameters, unless the worksheet changes. *Acceptance:* the extraction queue's admission metric, and a GPU-hours/day alarm against `ke_gpu_h_day` × 1.2.
12. **REQ-B2-12 (SHOULD)** The content store is fronted by a cache that sustains a hit rate of at least `content_cache_hit`. Object GETs stay at or below `content_gets_per_s` × 1.25 at peak. *Acceptance:* cache-hit and GET-rate metrics with alarms.
13. **REQ-B2-13 (SHOULD)** Cross-region replication ships committed rows, and read regions build their own segments under the write region's release manifest. *Acceptance:* a release in a read region references only manifests whose inputs were replicated.
14. **REQ-B2-14 (MUST)** The latency targets in the worksheet's SLO table are measured server-side (gateway ingress → last byte), with the critical-path allocations of `bud_*`. *Acceptance:* per-span tracing shows each stage's p50 within its allocation on the K1 load test.
15. **REQ-B2-15 (MUST)** K4 prices the LLM tokens per product from the `tok_*` rows and replaces list prices with committed prices, keeping the worksheet ids. *Acceptance:* the K4 tables cite `tok_*` and `cost_*` ids.
16. **REQ-B2-16 (SHOULD)** Plane rows that measure an E5 assumption (`parse_cpu_ms`, `cpu_ms_shard_tN`, `render_ctx_mem_gib`, `mfu_*`, `attempts_per_success`, `text_bytes_per_doc`) submit the measurement as an `assumptions.csv` change with an E4 or E5-measured label. *Acceptance:* the register-delta review finds no measured value restated outside the worksheet.
17. **REQ-B2-17** *(omitted from the public edition)*

## Register deltas

### Sources

- S-B2-01 · Common Crawl, "November 2026 crawl archive now available" · dataset announcement · web crawling · E4 · published 2026-11 (crawl 2026-11-06…19) · retrieved 2026-11-29T21:10:53Z · https://commoncrawl.org/blog/november-2026-crawl-archive-now-available · read
- S-B2-02 · Common Crawl index collection list · dataset index · web crawling · E4 · rolling · 2026-11-29T21:10:35Z · https://index.commoncrawl.org/collinfo.json · read
- S-B2-03 · HTTP Archive Web Almanac 2025, Page Weight · measurement report · web · E4 · 2026-01-15 · 2026-11-29T21:11:19Z · https://almanac.httparchive.org/en/2025/page-weight · read
- S-B2-04 · HTTP Archive Web Almanac 2025, Performance · measurement report · web · E4 · 2026 · 2026-11-29T21:15:10Z · https://almanac.httparchive.org/en/2025/performance · read
- S-B2-05 · FineWeb dataset card · dataset docs · NLP data · E4 · v1.3+ · 2026-11-29T21:11:19Z · https://huggingface.co/datasets/HuggingFaceFW/fineweb/raw/main/README.md · read
- S-B2-06 · HF datasets-server size API for FineWeb · dataset statistics · NLP data · E4 · rolling · 2026-11-29T21:11:45Z · https://datasets-server.huggingface.co/size?dataset=HuggingFaceFW/fineweb · read
- S-B2-07 · NVIDIA H100 product page (specifications) · vendor spec · GPU · E4 · rolling · 2026-11-29T21:12:35Z · https://www.nvidia.com/en-us/data-center/h100/ · read
- S-B2-08 · Qwen3-Embedding-0.6B model card · model docs · embeddings · E4 · 2025 · 2026-11-29T21:12:35Z · https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/raw/main/README.md · read
- S-B2-09 · Qwen3-Embedding-0.6B config.json · model config · embeddings · E4 · 2025 · 2026-11-29T21:12:35Z · https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/raw/main/config.json · read
- S-B2-10 · Qwen3-Reranker-0.6B config.json · model config · reranking · E4 · 2025 · 2026-11-29T21:21:19Z · https://huggingface.co/Qwen/Qwen3-Reranker-0.6B/raw/main/config.json · read
- S-B2-11 · cross-encoder/ms-marco-MiniLM-L6-v2 config.json and README · model config and card · reranking · E4 · rolling · 2026-11-29T21:21:19Z · https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2/raw/main/config.json ; …/README.md · read
- S-B2-12 · HF blog, "Binary and Scalar Embedding Quantization for Significantly Faster & Cheaper Retrieval" · technical blog · vector retrieval · E4 · 2024-03-22 · 2026-11-29T21:12:35Z · https://huggingface.co/blog/embedding-quantization · read
- S-B2-13 · FAISS wiki, "Guidelines to choose an index" · upstream docs · ANN · E4 · rolling · 2026-11-29T21:12:35Z · https://raw.githubusercontent.com/wiki/facebookresearch/faiss/Guidelines-to-choose-an-index.md · read
- S-B2-14 · AWS EC2 memory-optimized instance specifications · vendor docs · compute · E4 · rolling · 2026-11-29T21:12:35Z · https://docs.aws.amazon.com/ec2/latest/instancetypes/mo.html · read
- S-B2-15 · AWS EC2 storage-optimized instance specifications · vendor docs · compute/storage · E4 · rolling · 2026-11-29T21:12:35Z · https://docs.aws.amazon.com/ec2/latest/instancetypes/so.html · read
- S-B2-16 · AWS EC2 accelerated-computing instance specifications · vendor docs · GPU · E4 · rolling · 2026-11-29T21:12:35Z · https://docs.aws.amazon.com/ec2/latest/instancetypes/ac.html · read
- S-B2-17 · AWS EC2 on-demand price map, us-east-1 Linux · price list · compute · E4 · published 2026-11-24T23:14:17Z · 2026-11-29T21:13:31Z · https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/US%20East%20(N.%20Virginia)/Linux/index.json · read
- S-B2-18 · AWS Price List, AmazonS3 us-east-1 offer · price list · object storage · E4 · published 2026-11-29T21:06:59Z · 2026-11-29T21:13:59Z · https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/us-east-1/index.json · read
- S-B2-19 · AWS Price List, AWSDataTransfer us-east-1 offer · price list · network · E4 · published 2026-11-19T10:58:41Z · 2026-11-29T21:14:20Z · https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/us-east-1/index.json · read
- S-B2-20 · Wikipedia, "Little's law" · reference · queueing theory · E4 · rolling · 2026-11-29T21:12:35Z · https://en.wikipedia.org/wiki/Little%27s_law · read
- S-B2-21 · Common Crawl crawl statistics, crawl metrics · statistics page · web crawling · E4 · — · 2026-11-29T21:18:36Z · https://commoncrawl.github.io/cc-crawl-statistics/plots/crawlmetrics · **INACCESSIBLE (HTTP 404)**

### Claims (load-bearing; provisional ids)

*Disclosed and role figures used (existing ids, re-used, not re-fetched here):* CL-007 (value tiers, content cache, Cosmos ~700B), CL-008 (~100B served vs ~700B crawls), CL-012 (p50 ≈ 3 min), CL-018 (tier prices and latencies), CL-031 (rate limits), CL-037 (50 → 10 rerank from the content cache), CL-038 (highlights < 100 ms per request), CL-039 (up to 4,000-GPU backfill), CL-042 (≈ 2×10⁹ req/month ≈ 770 req/s), CL-002/CL-003 (E3 KE input "100k docs/s" and "thousands of QPS"), plus 01_A7 F21 (BM25 > 1.8 TB per 10⁹ docs, then −50%) and F22 (2T tracked; 35 PB Lance).

*New:*
- CL-B2-1 · Common Crawl CC-MAIN-2026-47: 2.20×10⁹ pages; 382.14 TiB uncompressed; WARC 87.78 TiB gzip (≈ 43.9 KB/capture); WET 6.03 TiB gzip (≈ 3.0 KB/page); 41.2M hosts · E4 · acquisition/storage · 2026-11 · VERIFIED · S-B2-01
- CL-B2-2 · Web Almanac 2025: median mobile home page 22 KB HTML / 77 KB CSS / 632 KB JS / 911 KB images; 2.6 MB total; LCP good for 74% desktop / 62% phone sites · E4 · rendering · 2026-01-15 · VERIFIED · S-B2-03, S-B2-04
- CL-B2-3 · FineWeb sample-10BT: 14,868,862 rows, ~10B gpt2 tokens (≈ 672 tokens/row), 50.2 GB in memory · E4 · text sizing · rolling · VERIFIED · S-B2-05, S-B2-06
- CL-B2-4 · H100 SXM: 1,979 TFLOPS BF16 with sparsity (≈ 989 dense), 80 GB, 3.35 TB/s; p5.48xlarge $55.04/h for 8 GPUs · E4 · model plane · 2026-11-24 prices · VERIFIED · S-B2-07, S-B2-16, S-B2-17
- CL-B2-5 · Qwen3-Embedding-0.6B: 0.6B params, 28 layers, 32k context, MRL output dims 32–1024, Apache-2.0; 4.40×10⁸ non-embedding params by config arithmetic · E4 (+E5 arithmetic) · embeddings · 2025 · VERIFIED · S-B2-08, S-B2-09
- CL-B2-6 · Binary quantization: 32× memory reduction; up to ~96% retrieval quality with rescoring · E4 · ANN · 2024-03-22 · VERIFIED · S-B2-12
- CL-B2-7 · FAISS: HNSW (d×4 + M×2×4) B/vector; RaBitQ (d/8 + 8) B/vector · E4 · ANN · rolling · VERIFIED · S-B2-13
- CL-B2-8 · S3 standard $0.021/GB-month over 500 TB; GET $0.004/10k; Archive Instant Access $0.004/GB-month; Express One Zone $0.11/GB-month, GET $0.00003/1k; inter-region us-east-1→EU (Ireland) $0.02/GB · E4 · storage/network · 2026-11-19 / 2026-11-29 · VERIFIED · S-B2-18, S-B2-19
- CL-B2-9 · r7i.48xlarge 1,536 GiB $12.7008/h; i4i.32xlarge 1,024 GiB + 30 TB NVMe (3.2M read IOPS) $10.9824/h; c7i.48xlarge 384 GiB/192 vCPU $8.568/h · E4 · compute · 2026-11-24 · VERIFIED · S-B2-14, S-B2-15, S-B2-17
- CL-B2-10 · Design point (E5): 7.64×10⁹ successful fetches/day (9.55×10⁹ attempts); 46.1 TB RAM + 189.5 TB NVMe per index replica; 48.9 PB crawl history at 180 days; 17.1k GPU-h/day; $8.25M/month list excl. LLM; 8×10¹¹ LLM tokens/day · E5 · whole system · 2026-11-29 · PROPOSED · `docs/design/capacity/`
- CL-B2-11 · Read-path GPU per full-cascade execution ≈ 17.6 ms (light 50 + heavy 15) vs 48.6 ms heavy-only over 50 · E5 on E4 · serving · 2026-11-29 · PROPOSED · worksheet
- CL-B2-12 · Fan-out ≈ 46.6 shards per execution → P(all within shard p99) ≈ 62.6% · E5 · serving · 2026-11-29 · PROPOSED · worksheet

### Glossary

- **Retrieval execution:** one pass of candidate generation over the served indexes. Distinct from an external *request*. Deep requests and jobs issue many; a result-cache hit issues none.
- **Shard-query:** one execution's work on one shard (node). Capacity is shard-queries/s per node.
- **Full-cascade execution:** an execution that runs light rerank → heavy rerank (every surface but lite and Find Similar).
- **Payload-bearing row:** a crawl-history row holding a raw payload, as opposed to a pointer to a byte-identical earlier payload. These rows are the Snapshot versions.
- **Value tier T0/T1/T2:** a mutually exclusive partition of the served set with its own representation, residence and refresh quota (HD-12). Not a latency tier.
- **Candidate code / rescoring vector:** the compressed in-RAM vector used for candidate generation, and the higher-precision vector used to rescore candidates.
- **MFU:** achieved fraction of a GPU's peak FLOPs for a workload.
- **Sweep time:** served docs ÷ successful fetches per day; the time one full pass of the served set would take.
- **Worksheet id:** a stable assumption or derived id in `docs/design/capacity/`.

### Contracts

- **CT-B2-1 · Capacity worksheet.** Producer: B2. Consumers: every plane row (C–K), K4, X4.
  - **Files:** `assumptions.csv`, `capacity.py`, `capacity_output.md`.
  - **Semantics:** assumption and derived ids are stable. Every change goes through `assumptions.csv` with a source and an E-class, and the output is regenerated (`--check`).
  - **Additivity:** new ids are additive; a removed id is renamed with a note in the rationale.

### Invariants

- **INV-B2-a (proposed):** every capacity figure in the spec names its population, unit, scenario and worksheet id (REQ-B2-01).
- **INV-B2-b (proposed):** expensive per-doc derived work (embedding, model extraction) never runs for a byte-identical or below-threshold refresh (REQ-B2-08). This refines INV-2.
- **INV-B2-c (proposed):** a candidate is never returned on its compressed-code score alone (REQ-B2-05).
- **INV-1 refined:** "durable payload reference" holds until policy expiry. Expiry is explicit, budgeted and removal-safe (D6).

### Conflicts

- No new conflict.
- The Cosmos-implied ingest rate (~3.2×10⁹ rows/day, our E5 reading of 01_A7 F20) is 2.4× below our design point. This is a design-point choice, not a contradiction.
- Common Crawl's mean uncompressed 191 KB/capture and the Almanac's median 22 KB HTML are different statistics (mean vs median; uncompressed vs transfer). Both are recorded with their definitions.

### Open questions

- OQ-B2-1 · Design-point load and surface mix (q-candidate 1) · resolver: operator, then K1 · not blocking.
- OQ-B2-2 · Crawl-history retention and Snapshot window (q-candidate 2; Q-32) · resolver: operator, E1, E5.
- OQ-B2-3 · KE extraction coverage vs cost (q-candidate 3) · resolver: operator, F2.
- OQ-B2-4 · LLM token pricing basis (q-candidate 4; Q-30) · resolver: K4.
- OQ-B2-5 · NVMe-resident tail postings vs lite p99 (q-candidate 5) · resolver: operator, G1, H2.
- OQ-B2-6 · Unread prices (NAT and egress proxy, Intelligent-Tiering monitoring, EU-region deltas) · resolver: K4.
- OQ-B2-7 · Unmeasured E5 per-stage costs (parse and shard CPU, render memory, MFU, attempts per success) · resolvers: C4, C5, D1, G1, G3, E3.

### Risks

| id | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| RK-B2-1 | LLM token cost, unpriced here, dominates total cost (~8×10¹¹ tokens/day) | high | high | K4 prices `tok_*` per product; per-effort budgets (B1 §4.5) and Websets concurrency limits (B1 D7) cap it | K4, I4 |
| RK-B2-2 | 1024-bit binary codes from an off-the-shelf MRL model lose recall on some slices (Q-31) | medium | medium | Rescoring (INV-B2-c), over-fetch, a 2-bit fallback (+9% cost), K1 slice gate | G2, G3, K1 |
| RK-B2-3 | The example light cross-encoder is English-only | high | medium | A multilingual light model; K1 language slices | H4, H5 |
| RK-B2-4 | E5 per-stage costs and MFU are off by ~2×; GPU and CPU lines swing ±20–70% | medium | medium | Measurements replace them (REQ-B2-16); the sensitivity table bounds them | C4, C5, D1, E3, G1, G3 |
| RK-B2-5 | On-demand list prices overstate cost; unread fees (NAT, monitoring, EU deltas) understate it | high | low | K4 applies committed prices and reads the missing fees | K4 |
| RK-B2-6 | NVMe-resident T2 postings push the lite p99 past 600 ms on tail-only queries | medium | medium | Tier-first routing, cache, head-term promotion; the lite p99 slice gate | G1, H1, H2 |
| RK-B2-7 | Crawl-history expiry stalls and storage grows 271 TB/day | low | medium | Byte budget and alarm (REQ-B2-03) | E1, E5 |
| RK-B2-8 | The real query mix is deep- or job-heavy, multiplying executions | medium | medium | Per-class buckets (B1 D7); K1 measures the mix | J1, H2, K1 |

### Design inputs

- DI-B2-1 · worksheet ids and the §9 headline list → every plane row, K4, X4.
- DI-B2-2 · per-tier byte budgets (`ram_per_doc_tN`, `ssd_per_doc_tN`), tier residence (D3, D4) → G1, G2, G3, G5.
- DI-B2-3 · refresh portfolio and discovery budget (D2) → C1, C2.
- DI-B2-4 · render budget (`render_fraction`, `render_nodes`) → C5.
- DI-B2-5 · GPU split: write (embedding 4.1k + extraction 6.6k GPU-h/day) vs read (270 provisioned), isolated pools → E3, H4, H5, model-serving plane.
- DI-B2-6 · crawl-history retention, tiering and lazy re-parse for Snapshot (D6) → E1, E5, C2 (Snapshot), K1.
- DI-B2-7 · cascade depths (light 50 → heavy 15; lite light 20) → H3, H4, H5.
- DI-B2-8 · replica floors, hedging and per-shard deadlines (D7) → G5, H2.
- DI-B2-9 · cost lines and LLM token rows → K4.
- DI-B2-10 · v0 column as the single-host build envelope → X4.
- DI-B2-11 · L1 freshness allocation (`bud_l1_*`) → B3, E4.
