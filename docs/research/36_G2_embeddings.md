# 36_G2 — Embeddings: off-the-shelf bi-encoders, representations, compression, versioning and evaluation

**Stream:** G
**Ledger rows covered:** G2
**Researched:** 2026-11-29
**Author:** W2 row worker (Claude Opus 5.5, fresh context)
**Depends on notes:** `12_B4` (dep: B4, read); `13_B2` + `docs/design/capacity/` (numbers); `14_B3` (INV-1…18, manifest, FS-05/06/20); `docs/synthesis/Y2_contracts-and-hld-v1.md` (HLD v1 frame); `01_A7`; `04_A4`; `11_B1` (§4.3 Find Similar)
**Confidence overall:** medium. The frame, numbers and mechanisms are solid. The model choice rests on vendor-reported benchmarks, and the chosen model's behaviour under truncation and binarization is **unpublished**, so this note specifies a measurement protocol rather than claiming results.

---

## Verdict

1. **One embedding space per release, one query encode per execution.** A single off-the-shelf bi-encoder produces web document vectors, T0 passage vectors, KE entity vectors and query vectors. The query is encoded once and that vector serves the classifier's exemplar kNN (`12_B4` D2), the dense generator in every tier, and entity-vector search. This honours REQ-B4-05 (no extra model call in lite/auto) and keeps scores comparable across tiers.
2. **Design-point model: Qwen3-Embedding-0.6B** (Apache-2.0, 1024-d, MRL 32–1024, 32k context, instruction-aware). **Registered challenger: Snowflake Arctic-embed-l-v2.0** (Apache-2.0, 1024-d, 0.62× the FLOPs, and the only candidate with *published* compressed-quality claims). The choice is settled by a bake-off on our own slices (D11), not by leaderboards. The 4B and 8B siblings fail the cost envelope: 6.8× FLOPs puts write-path embedding at about $5.8M/month, against a whole-system list cost of $8.25M/month (D1).
3. **A four-rung representation ladder with stated residence:**
   - fp16 1024-d is the stored source of truth, a derived column on object storage: 217 TB, about $4.6k/month.
   - int8 1024-d is the calibrated rescoring vector: RAM in T0, NVMe in T1 and T2 (`13_B2` D3).
   - A binary code of the first *k* MRL dimensions is the RAM-resident candidate code. It is k = 1024 at the design point, which is B2's byte budget. K1 may lower k to 512 or 256 only on evidence.
   - Scoring is asymmetric: a float query against the binary code, then an int8 rescore.
   So changing dimensions or the quantizer is a **CPU re-derivation from fp16**: about 29 CPU-hours, no GPU. Changing the model is a **GPU re-embed**: 181k GPU-hours (D5, D10).
4. **Passage vectors only in T0** (mean 3 per doc + 1 doc vector = B2's 4 vectors/doc). Passages run as a separate encoder pass. Late chunking is not available for a last-token-pooled causal encoder without a measured loss. MaxP aggregation happens at the doc level, and documents are deduplicated by `doc_key` before fusion (D4).
5. **An embedding space is an identity**, digested over weights, tokenizer, pooling, normalisation, input template, truncation, dimensions, dtype and quantizer. Every runtime that encodes into that space must first hold a **numerical-equivalence certificate** against a probe set: the write pool, the read pool, the EU region, and every kernel or engine upgrade. A wrong padding side with last-token pooling is a silent garbage generator, and only a probe test catches it (D8; FM-2).
6. **Change-gated carry-forward is explicit lineage.** The artifact key hashes the *rendered embedding input*, not the `obs_id`. A Simhash-unchanged refresh records a carry-forward decision rather than silently reusing a vector. This needs a small refinement of INV-11's per-result agreement, flagged to X2 (D9).
7. **Exa's disclosed approach is a lens, not a default.** Exa uses 4096-d trained Matryoshka vectors cut to 256-d and binarized, a float query against binary documents through a register-resident lookup table, uncompressed rerank, and dual-write backfills on up to 4,000 GPUs (F11). Under HD-9 we cannot train for truncation, so our default is the conservative 1024 bits. The aggressive 256 bits is a measured option.

---

## Requirements framing

**Functional.**
- Encode documents and queries into a shared space for first-stage dense candidate generation in every value tier (H3).
- Provide doc-to-doc similarity from the stored document vector (QC-12, `/findSimilar` C1; `11_B1` §4.3).
- Provide passage-level dense candidates for factual lookup in the head (QC-03; `13_B2` D3).
- Provide entity-vector search on the KE side (QC-05/QC-10; `12_B4` routing table).
- Provide query vectors for the classifier's exemplar kNN (`12_B4` D2).
- Off-the-shelf models only: no training and no fine-tuning (HD-9). Configuration (instructions, truncation, dimensions) and scalar calibration are allowed (Q-38 B15: "scalar fitting = tuning").

**Non-functional.**
- Fit B2's byte budgets per tier (REQ-B2-04): 136 B/vector of RAM code, 1 KiB int8 rescoring, 4 vectors per T0 doc and 1 per T1/T2 doc.
- Fit the write-path GPU envelope: about 4,081 GPU-h/day at the design point (`embed_gpu_h_day`).
- Fit the query-encode latency budget: 15 ms in auto, 10 ms in lite (`bud_auto_qembed`, `bud_lite_qembed`).
- Fit the L1 freshness allocation of 60 s for embedding (`bud_l1_embed`).
- A model change is a dual-write backfill, never an in-place rewrite (01_A7 F15; 04_A4 F8).
- Multilingual and code coverage, because Exa serves both (04_A4 timeline #34).
- Removal dominates (INV-4). Vectors are content (F10).

**Out of scope here.** The ANN structure, partitioning, filtered ANN and recall measurement of the index belong to G3. Serving technology, pools and the CT-016 gateway belong to E3 (Q-38 C5). Fusion and reranking belong to H3 and H4. Lexical and learned-sparse retrieval belong to G1. Release mechanics belong to G5.

---

## 1. Numbers (design point unless stated; worksheet rows cited)

| Quantity | Value | Unit · population | Kind | Source |
|---|---|---|---|---|
| Served docs | 5×10⁶ / 10⁹ / 10¹¹ | docs (v0 / prior / design) | E5 / E1-anchored | `served_docs` |
| Indexed vectors | 1.06×10¹¹ | vectors (T0 8×10⁹ at 4/doc; T1 8×10⁹; T2 9×10¹⁰) | E5 | `vectors_total`, `vectors_t0` |
| Tokens per served doc | 1,333 | model tokens, mean (gpt2-style tokenizer basis) | E5 on E4 | `tokens_per_doc` |
| Docs (re-)embedded | 1.79×10⁹/day ≈ 20,668/s | docs, new + changed | E5 | `docs_embedded_per_day`, `stage_embed_docs_per_s` |
| Embedding tokens | 3.06×10¹²/day ≈ 3.54×10⁷/s | tokens, all passes | E5 | `embed_tokens_per_day` |
| FLOPs per token (0.6B) | 1.19×10⁹ | at 1,333-token docs | E5 on E4 | `emb_fpt_doc` |
| Write GPU | 4,081 GPU-h/day ≈ 170 GPUs ≈ $854k/month | H100 at MFU 0.25 | E5 | `embed_gpu_h_day`, `cost_embed_gpu` |
| Per-GPU write throughput | ≈ 2.08×10⁵ tokens/s ≈ 156 docs/s | H100, MFU 0.25 | E5 (this note) | 9.89×10¹⁴ × 0.25 ÷ 1.19×10⁹ |
| Full re-embed | 1.36×10¹⁴ tokens; 181,309 GPU-h; 45 h on 4,000 GPUs; 354 h on 512; $1.25M | whole served set | E5 | `backfill_*` |
| Query encodes | 4,176 executions/s × ~52 tokens (32 query + ~20 instruction) | executions | E5 (B2 used 32 tokens) | `query_tokens`; this note |
| Query-encode compute | ≈ 0.77 GPU busy at MFU 0.25 | mean | E5 (this note) | 4,176 × 52 × 2 × 4.40×10⁸ ÷ 2.47×10¹⁴ |

**Representation sizes over 1.06×10¹¹ vectors** (our arithmetic; per copy):

| Representation | Bytes/vector | Total | Residence (design point) |
|---|---|---|---|
| fp32 1024-d | 4,096 | 434 TB | never stored |
| **fp16 1024-d (source of truth)** | 2,048 | **217 TB** ≈ **$4.6k/month** standard, $0.87k cold (`s3_standard_usd_gb_mo`, `s3_cold_usd_gb_mo`) | object storage, document table (D5) |
| **int8 1024-d (rescoring)** | 1,024 | 108.5 TB | RAM in T0 (8.2 TB), NVMe in T1/T2 (`13_B2` D3) |
| int8 512-d (MRL prefix) | 512 | 54.3 TB | option: halves T0 RAM rescoring to 4.1 TB |
| 2-bit × 1024 + 8 B | 264 | 28.0 TB | fallback (+29% RAM, `13_B2` D3) |
| **binary 1024 + 8 B** | **136** | **14.4 TB** | **RAM, all tiers (design default)** |
| binary 512 + 8 B | 72 | 7.6 TB | option: −6.8 TB/copy ≈ −15% of 46.1 TB replica RAM |
| binary 256 + 8 B | 40 | 4.2 TB | option (Exa's width): −10.2 TB/copy ≈ −22% RAM, −7% cost (`13_B2` D3) |
| late interaction (ColBERTv2, 20–36 B/token) | 26.7–48 KB/doc | 2.7–4.8 PB (all docs); 53–96 TB (T0 docs only) | rejected (F7, D-alt) |

**Model cost comparison** (B2's formula applied to fetched `config.json` files; E5 on E4):

| Model | Non-embedding params | FLOPs/token at 1,333 | × 0.6B | Write GPU-h/day | $/month (write) | Full re-embed |
|---|---|---|---|---|---|---|
| Qwen3-Embedding-0.6B | 4.40×10⁸ | 1.19×10⁹ | 1.00 | 4,081 | $854k | 181k GPU-h · $1.25M · 45 h on 4,000 |
| Arctic-embed-l-v2.0 | 3.02×10⁸ | 7.35×10⁸ | 0.62 | ≈ 2,530 | ≈ $529k | ≈ 112k GPU-h · $0.77M · 28 h on 4,000 |
| Qwen3-Embedding-4B | 3.63×10⁹ | 8.05×10⁹ | 6.79 | ≈ 27,700 | ≈ $5.79M | ≈ 1.23M GPU-h · $8.5M · 308 h on 4,000 |

Caveat: the Arctic row assumes the same token count per doc. Its XLM-R tokenizer (250k vocabulary) differs from Qwen's, so the bake-off measures tokens/doc for each candidate (REQ-G2-14).

---

## 2. Interfaces (contracts produced and consumed)

**Produced (provisional ids; coordinator assigns):**

| id | Contract | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-G2-01** | `EmbeddingSpace` descriptor (a model-registry entry under CT-016) | G2 (definition) / model registry (storage) → G3, G5, H1, H3, F5, K1, E3, E5 | immutable; `space_id = H(doc_side_digest)`; names weights, tokenizer, pooling, normalisation, template, truncation, dims, dtype; quantizer profiles keyed separately |
| **CT-G2-02** | `DocEmbedding` derived-column row (and `PassageEmbedding` rows for T0) | data platform (E1/E2 engine; G2 definition) → G3 index build, F5 entity vectors, K1, E5 purges | `artifact_key = H(space_id, input_digest)`; fp16 vector; `carry_forward_of` lineage (D9) |
| **CT-G2-03** | Encode profile on the model gateway: `encode(texts[], space_id, role ∈ {query, document, passage}, instruction_id?) → {vectors[], space_id, runtime_cert_id}` | E3 serving plane → data platform (write pool), H1/H3 (read pool), C6 Find Similar live path | the gateway refuses a `space_id` for which the runtime has no valid certificate; `role` selects the template; `instruction_id` applies only to `query` |
| **CT-G2-04** | `EquivalenceCertificate` | K1 harness (G2 definition) → E3 admission, G5 publication check | `{space_id, runtime_id, probe_set_id, cos_p01, topk_overlap, passed, t_issued}`; a runtime without a passing certificate never encodes into the space |
| **CT-G2-05** | `QueryEncoderConfig` (query-side config) | G2 → G5 manifest `models` field, H1, H3 | `{space_id, instruction_set_version, query_template_version}`; changeable without re-embedding documents; passes the K1 slice gate before entering a manifest |

**Consumed:**
- **CT-016** model gateway (E3).
- **CT-B3-10** observation-commit consumers and the derived-column substrate (E1/E2).
- **CT-B3-02** release manifest, `models: { query encoder per vector view, … }`. `14_B3` D6 already pairs encoders and views, and this note fills the pair with CT-G2-01/05.
- **CT-B4-1** `QueryClassification`: instruction selection from stages 1–2 only.
- **CT-B3-07** deny set (removal).
- The change signal (Simhash, REQ-B2-08), owned by the D stream.

---

## 3. Data model

```
EmbeddingSpace {                         // CT-G2-01; immutable, content-addressed
  space_id            = H(doc_side_digest)
  model:      { weights_digest, tokenizer_digest, source_repo, revision, license }   // mirrored; never fetched by name at runtime
  pooling:    last_token | cls | mean;   padding_side: left | right
  normalize:  l2 (after any truncation)
  dims_native: 1024;  dtype_infer: bf16
  doc_template:     { version, fields: [title, site_name, description, main_text], separators }
  passage_template: { version, header: [title, nearest_heading], window_tokens: 448, header_cap: 48, max_passages: 8 }
  truncation: { doc_max_tokens: 2048, strategy: head }
  stored: fp16 x dims_native              // the source of truth (D5)
  doc_side_digest = H(all of the above)
}

QuantizerProfile {                       // derived from fp16 on CPU; keyed per (space, profile)
  profile_id = H(space_id, k_dims, code_kind, calib_sample_id, thresholds[], int8_scale[], int8_zero[])
  k_dims: 1024 | 512 | 256;  code_kind: binary | 2bit;  rescore: int8 x {1024 | 512}
}

DocEmbedding {                           // CT-G2-02; one per (doc observation, space)
  artifact_key = H(space_id, input_digest)       // input_digest = H(rendered doc_template text)
  doc_key, obs_id, space_id, input_digest, vec_fp16[1024],
  carry_forward_of: artifact_key?   carry_reason: simhash_unchanged?   // D9
  runtime_cert_id, op_id
}
PassageEmbedding { artifact_key, doc_key, obs_id, passage_ord, token_span, vec_fp16[1024], ... }   // T0 only

QueryEncoderConfig { qcfg_id = H(space_id, instruction_set_version, query_template_version), instructions: {class -> text} }

EquivalenceCertificate { space_id, runtime_id (engine+kernel+dtype+hardware class), probe_set_id, cos_p01, topk_overlap@100, passed, t_issued }
```

Two notes on the model:
- `obs_id` is recorded but is **not** part of `artifact_key`. Two observations with byte-identical rendered input share one artifact, which is content addressing. This makes the REQ-B2-08 gate automatic for identical text and explicit (`carry_forward_of`) for near-identical text.
- Codes and int8 vectors are **not** rows in the document table. They are per-`QuantizerProfile` derived artifacts that G3 materialises into segments, so a profile change is a G3 rebuild plus a CPU re-derivation (D10).

---

## 4. Findings (research)

### F1 — Qwen3-Embedding-0.6B: permissive, MRL-capable, instruction-aware, last-token pooled

**Claim:**
- Qwen3-Embedding-0.6B is Apache-2.0, has 0.6B parameters and 28 layers, and supports "user-defined output dimensions ranging from 32 to 1024" (MRL: Yes), a 32k context and 100+ languages including programming languages.
- Query-side instructions typically add "1% to 5%". Without one, "a drop in retrieval performance by approximately 1% to 5%".
- "No need to add instruction for retrieval documents."
- Pooling is the hidden state of an appended `[EOS]` token ("last token"), and the card recommends `padding_side="left"`.
- The vendor reports MTEB Multilingual 64.33 (Retrieval 64.64) and MTEB English v2 70.70 (Retrieval 61.83).

**Status:** VERIFIED (card and paper). The benchmark figures are the **vendor's own runs**. Competitor scores were copied from the MTEB leaderboard (card: 2025-05-24; paper: 2025-06-04).
**Evidence class:** E4
**Evidence:**
- https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/raw/main/README.md: the license front-matter `apache-2.0`; the model-list table; "using instructions (instruct) typically yields an improvement of 1% to 5%"; `get_detailed_instruct` = `Instruct: {task}\nQuery:{query}`; `last_token_pool`; the evaluation tables.
- https://arxiv.org/html/2506.05176v3 (Table 3 / Table 4 text): "we utilize LLMs with causal attention, appending an [EOS] token … The final embedding is derived from the hidden state of the last layer corresponding to this [EOS] token". The 0.6B embedding row in the retrieval table reads "MTEB-R 61.82 … MMTEB-R 64.64 MLDR 50.26 MTEB-Code 75.41".
- arXiv API abstract 2506.05176 (published 2025-06-05): "publicly available under the Apache 2.0 license".

**Retrieved:** 2026-11-29T23:06:03Z (card); 2026-11-29T23:07:14Z (paper HTML); 2026-11-29T23:06:37Z (abstract)
**Implication for the spec:**
- (a) Its 1024-d output matches B2's byte budgets exactly.
- (b) The instruction is a **query-side** configuration, so it can change without re-embedding documents (D7).
- (c) Last-token pooling with a causal encoder makes padding side and EOS handling correctness-critical. A runtime bug produces plausible-looking vectors (FM-2, D8).
- (d) The same family's Qwen3-Reranker-0.6B is B2's heavy-reranker example, which simplifies E3's serving.

**Outline delta:** CONFIRMS `13_B2` F5 (example model). EXTENDS it with pooling, instruction and benchmark detail.

### F2 — The larger Qwen3 siblings buy retrieval quality at about 7× the FLOPs; MRL quality at reduced dimensions is not published

**Claim:**
- The vendor reports MTEB English v2 retrieval 61.83 → 68.46 → 69.44 for 0.6B → 4B → 8B, and MMTEB retrieval 64.64 → 69.60 → 70.88.
- The 4B config (36 layers, hidden 2560, intermediate 9728, 32 × 128 query heads, 8 KV heads) gives 3.63×10⁹ non-embedding parameters and 8.05×10⁹ FLOPs/token at 1,333 tokens, **6.79×** the 0.6B.
- Neither the card nor the paper reports quality at truncated dimensions. The paper text contains no "Matryoshka" or truncation result. It mentions only "flexible dimension representation" as a feature.

**Status:** VERIFIED (figures and config). The absence of MRL ablations is **UNKNOWN**: it is not published in the two sources read, which is not the same as "no loss".
**Evidence class:** E4 (figures); E5 (FLOP arithmetic)
**Evidence:** The Qwen card tables (as F1); https://huggingface.co/Qwen/Qwen3-Embedding-4B/raw/main/config.json; https://huggingface.co/Qwen/Qwen3-Embedding-8B/raw/main/README.md (series table: 8B is 4096-d); the paper HTML searched for "Matryoshka", "truncat" and "flexible dimension" (one hit, a feature statement).
**Retrieved:** 2026-11-29T23:09:44Z (4B config); 2026-11-29T23:06:03Z (8B card); 2026-11-29T23:07:14Z (paper)
**Implication for the spec:**
- The 4B at the design point costs about 27,700 GPU-h/day ($5.79M/month) for write-path embedding alone, and about 1.23M GPU-h ($8.5M) per migration. That breaks the B2 envelope (§1; D1).
- Dimension truncation of the chosen model must be **measured** by K1 before `k_dims < 1024` is adopted (D5, REQ-G2-08).

**Outline delta:** EXTENDS `13_B2` D3 (the "−22% RAM at 256 bits" option is unmeasured for this model; RK-032).

### F3 — Arctic-embed-l-v2.0 is the only shortlisted model with published compressed quality, and its MRL floor is 256 dimensions

**Claim:**
- Arctic-embed-l-v2.0 is Apache-2.0, has 568M parameters (303M non-embedding) and 1024 dimensions, and builds on bge-m3-retromae with a context "up to 8192 via the use of RoPE".
- It uses CLS pooling and a `query: ` prefix on queries only.
- It is "Compression-friendly", achieving "embeddings as small as 128 bytes/vector using Matryoshka Representation Learning (MRL) and quantization-aware embedding training". The "MRL for this model is 256 dimensions", and 128 bytes comes "via 4-bit quantization".
- Reported BEIR(15) nDCG@10 is 55.6 at 1024 and 54.3 at 256. MIRACL is 55.8 → 54.3.

**Status:** VERIFIED (card), with one **internal inconsistency**. The card labels the 256-d BEIR drop "−0.18%", but 54.3/55.6 is −2.3% by our arithmetic. The card's prose says "less than 3% degredation". We use −2.3%.
**Evidence class:** E4
**Evidence:**
- https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0/raw/main/README.md (Key Features 3–5; the quality and compression tables; the Transformers usage with `query_prefix = 'query: '` and CLS `[:, 0]`; the License section).
- https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0/raw/main/config.json (24 layers, hidden 1024, intermediate 4096, vocabulary 250,002).
- arXiv abstract 2412.04506 (2024-12-03): "supports Matryoshka Representation Learning (MRL) for efficient embedding storage with significantly lower compressed quality degradation compared to alternatives".

**Retrieved:** 2026-11-29T23:06:03Z (card); 2026-11-29T23:09:44Z (config); 2026-11-29T23:06:37Z (abstract)
**Implication for the spec:**
- Arctic is the challenger (D1). It is cheaper (0.62× FLOPs), and its vendor trained it for compression, which bears directly on the binary/MRL rungs of D5.
- Its BEIR figures and Qwen3's MTEB figures are on **different benchmark suites**, so they cannot be compared directly. That is one more reason for the in-house bake-off (D11).

**Outline delta:** EXTENDS `13_B2` D3 option (d): an off-the-shelf model trained for truncation and quantization exists.

### F4 — The rest of the field: BGE-M3 is multi-functional but not MRL; other candidates fail on context length or licence

**Claim:**
- **BGE-M3** (MIT) "can simultaneously perform … dense retrieval, multi-vector retrieval, and sparse retrieval", covers 100+ languages and takes inputs "up to 8192 tokens". Its card claims no MRL support.
- **nomic-embed-text-v2-moe** (Apache-2.0) has 305M active of 475M parameters and MRL "from 768 to 256", but a "Maximum Sequence Length: 512 tokens". It requires `search_query: ` / `search_document: ` prefixes.
- **jina-embeddings-v3** is "licensed under CC BY-NC 4.0".
- The **EmbeddingGemma-300m** card could not be read.

**Status:** VERIFIED for BGE-M3, nomic and jina. **INACCESSIBLE** for EmbeddingGemma: `https://huggingface.co/google/embeddinggemma-300m/raw/main/README.md` returned HTTP 401, a gated repository, at 2026-11-29T23:06:03Z.
**Evidence class:** E4
**Evidence:** https://huggingface.co/BAAI/bge-m3/raw/main/README.md; arXiv abstract 2402.03216 ("dense retrieval, multi-vector retrieval, and sparse retrieval … up to 8,192 tokens"); https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe/raw/main/README.md; https://huggingface.co/jinaai/jina-embeddings-v3/raw/main/README.md (front-matter `license: cc-by-nc-4.0` and the License section).
**Retrieved:** 2026-11-29T23:06:03Z; 2026-11-29T23:06:37Z
**Implication for the spec:** a **licence gate** comes before any quality gate. We admit permissive OSI licences only (Apache-2.0, MIT, BSD). Non-commercial and gated or use-restricted licences need an operator ruling (q-candidate).
- Nomic's 512-token cap is below our mean doc length of 1,333 tokens, so it is excluded for doc vectors.
- BGE-M3's sparse and multi-vector heads are G1 and future options. Its dense head lacks MRL, which forfeits the D5 dimension lever.

**Outline delta:** none (new).

### F5 — Truncation works because of how a model is trained; an untrained model degrades faster

**Claim:**
- MRL "encodes information at different granularities and allows a single embedding to adapt", with "up to 14x smaller embedding size … at the same level of accuracy".
- In Sentence Transformers' controlled comparison of two mpnet models trained on the same data, "at 8.3% of the embedding size, the Matryoshka model preserves 98.37% of the performance, much higher than the 96.46% by the standard model". This was measured on STSB, an STS task, not retrieval.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** arXiv abstract 2205.13147 (Kusupati et al., 2022-05-26); https://sbert.net/examples/sentence_transformer/training/matryoshka/README.html ("Results" section).
**Retrieved:** 2026-11-29T23:06:37Z; 2026-11-29T23:07:14Z
**Implication for the spec:**
- Truncate only models whose card declares MRL support. Both shortlisted models do.
- **Re-normalise after truncation**, because the cosine of a prefix is not the prefix of a cosine.
- The STS-task evidence does not transfer to retrieval at 10¹¹ documents, where small score shifts reorder a long tail. K1 measures recall at our candidate depth (D11).

**Outline delta:** CONFIRMS the meta-plan's MRL framing as a configuration lever compatible with HD-9.

### F6 — Binary-quantization retention depends on the model: 75% to 96% across off-the-shelf models

**Claim:**
- In Hugging Face's MTEB-retrieval study (15 datasets, top-100 with a rescore multiplier of 4), binary quantization retained:
  - **96.45%** for mxbai-embed-large-v1 (1024-d);
  - **74.77%** for e5-base-v2 (768-d);
  - **87.7%** for nomic-embed-text-v1.5;
  - **93.79%** for all-MiniLM-L6-v2;
  - **94.6%** for Cohere-embed-english-v3.0 (binary).
- int8 retained 90.79–100% (all-MiniLM-L6-v2 90.79%, e5-base-v2 94.68%, mxbai 97%, Cohere 100%; range corrected after the W2 spot-check, 2026-11-30).
- Rescoring compares the float query with binary or int8 documents, and the study states "preserve up to ~96%", "roughly ~92.5%" without rescoring.
- A combined pipeline searched a binary index for the top 40, then "rescored using the float32 query and the int8 embeddings".
- Vespa reports that a model trained for both MRL and binary quantization (mixedbread) "retains 90% accuracy (on MTEB Retrieval task) using … 512 bits".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** https://huggingface.co/blog/embedding-quantization (2024-03-22; the "Quantization Experiments" table, "Binary Rescoring" and the demo pipeline); https://blog.vespa.ai/combining-matryoshka-with-binary-quantization-using-embedder/ (2024-04-22; its 1B-vector memory table: float 4,096 B, int8 1,024 B, binary 128 B, binary+MRL 64 B).
**Retrieved:** 2026-11-29T23:06:03Z (HF); 2026-11-29T23:07:14Z (Vespa)
**Implication for the spec:**
- Binary-code retention is a **per-model, per-slice measurement**, not a constant. B2's "~96%" (`13_B2` F6) holds for one model.
- The design keeps codes as a recall stage only, with int8 rescoring and the reranker behind them (INV-B2-c).
- K1 gates the retention ratio per slice (REQ-G2-09).
- The asymmetric float-query × binary-document dot product is the published way to recover part of the loss at no storage cost (D5).

**Outline delta:** CORRECTS a reading of `13_B2` F6: the "~96%" is model-specific (range 74.8–96.5%). RK-032's likelihood should be judged per model.

### F7 — Late interaction costs 20–36 bytes per token, which is two to three orders of magnitude above a single binary code at web scale

**Claim:**
- ColBERTv2's residual compression uses "four bytes to capture up to 2³² centroids and 16 or 32 bytes … to encode the residual. This total of 20 or 36 bytes per vector", one vector per token.
- On MS MARCO the index takes "16 GiB or 25 GiB" against vanilla ColBERT's 154 GiB.
- PLAID reaches "tens of milliseconds on a GPU" at "the largest scales we evaluate with 140M passages".
- BEIR found late interaction among the best zero-shot methods "at high computational costs" (`12_B4` F4).

**Status:** VERIFIED (paper text via ar5iv; abstracts)
**Evidence class:** E4; E5 for our arithmetic
**Evidence:** https://ar5iv.labs.arxiv.org/html/2112.01488 (§3 residual compression; §5.3 Efficiency); arXiv abstracts 2112.01488, 2004.12832 and 2205.09707.
**Retrieved:** 2026-11-29T23:08:13Z; 2026-11-29T23:06:37Z
**Implication for the spec:**
- At 1,333 tokens/doc a multi-vector document costs 26.7–48 KB, against 136 B of code. That is 2.7–4.8 PB over 10¹¹ docs, and 53–96 TB even for T0's 2×10⁹ docs.
- The largest published evaluation is about 700× smaller than our T0.
- Late interaction is therefore **not** a first-stage representation at the design point. The rerank stage already gets token-level interaction from the cross-encoder, which reads content-store text (`12_B4` R-3; `13_B2` D5).

**Outline delta:** none (new). Answers the ledger's "multi-vector/late interaction as an option": it remains an option only for a small dedicated component.

### F8 — Retrieval granularity matters, and chunk embeddings lose context unless pooled late

**Claim:**
- *Dense X Retrieval*: "the retrieval unit choice significantly impacts the performance of both retrieval and downstream tasks", and finer units (propositions) outperform passages.
- *Late chunking*: dense retrievers "often perform better with shorter text segments, as the semantics are less likely to be over-compressed", but separately encoded chunks "lose contextual information". Late chunking applies chunking "after the transformer model and just before mean pooling", and "works without additional training".
- Luan et al. (via `12_B4` F4) give the limited capacity of fixed-length encodings for long documents.

**Status:** VERIFIED (abstracts)
**Evidence class:** E4
**Evidence:** arXiv abstracts 2312.06648 (2023-12-11) and 2409.04701 (2024-09-07); `12_B4` F4.
**Retrieved:** 2026-11-29T23:06:37Z
**Implication for the spec:**
- One vector per long document is a recall risk for factual lookup (QC-03). The head tier carries passage vectors (D4).
- Late chunking is defined over **mean pooling**, while both shortlisted models pool a single token (EOS or CLS). Applying it to them is off-distribution and unmeasured, so v0 uses a separate passage pass with a context header. A late-chunking variant is a K1-measurable option, not a default.
- Propositions would multiply vector counts (T5 memory) and need an LLM to extract them, so they are out at the design point.

**Outline delta:** EXTENDS `13_B2` D3 (gives the mechanism behind "doc + passages" in T0).

### F9 — Dense single vectors fail on rare entities and cannot express every top-k set

**Claim:** "dense retrievers drastically underperform sparse methods" on entity-rich questions and "can only generalize to common entities" (EntityQuestions). "The number of top-k subsets of documents capable of being returned as the result of some query is limited by the dimension of the embedding" (LIMIT).
**Status:** VERIFIED (abstracts re-fetched; first established in `12_B4` F4)
**Evidence class:** E4
**Evidence:** arXiv abstracts 2109.08535 and 2508.21038.
**Retrieved:** 2026-11-29T23:09:44Z
**Implication for the spec:**
- Embedding choice cannot fix rare-literal or enumeration classes. The lexical generator (G1) and KE predicates (`12_B4` D8) carry them.
- Dimension truncation *lowers* the LIMIT capacity, so the K1 slices that guard truncation must include enumeration-like and rare-entity queries (REQ-G2-09).

**Outline delta:** CONFIRMS `12_B4` F4, D6.

### F10 — Embeddings are invertible enough to count as content

**Claim:** Vec2Text recovers "92% of 32-token text inputs exactly" from text embeddings and "can recover important personal information (full names)".
**Status:** VERIFIED (abstract)
**Evidence class:** E4
**Evidence:** arXiv abstract 2310.06816 (Morris et al., 2023-10-10).
**Retrieved:** 2026-11-29T23:09:44Z
**Implication for the spec:**
- A stored document vector of a removed or purged page is removable content (INV-4, RM2).
- A stored **query** vector is request content under ZDR and region pinning (INV-10).
- Purges delete every representation rung, and query-embedding caches are region-bound with a TTL (D12).

**Outline delta:** EXTENDS INV-4 reach (vectors named explicitly) and INV-10.

### F11 — Exa's disclosed approach (lens; E1)

**Claim:**
- In December 2024 Exa took 4096-d embeddings from a model "trained … using Matryoshka", cut them to "the first 256 elements", and binarized them ("greater than 0, set it to 1; else … -1").
- It kept "the query embedding … uncompressed floating-points" and scored with dot products through a 16-entry lookup table per 4-d query subvector held in CPU registers. It probed about 100,000 clusters, and after the initial search it fetched extra results to "rerank them with the uncompressed data".
- Later disclosures:
  - preprocessing into "an embedding or set of embeddings" (2025-03);
  - in-house trained and fine-tuned embedding models (2.0, 3.0 "larger", and code-specific);
  - dual-write embedding backfills "over our whole index" on up to 4,000 GPUs (2026-11);
  - a per-page Simhash deciding whether to re-embed (2026-11).

**Status:** VERIFIED (vector-DB post re-fetched here; the rest via 04_A4 F2, F4, F8, F16 and 01_A7 F15, F21)
**Evidence class:** E1
**Evidence:** https://exa.ai/blog/building-web-scale-vector-db (dated "Dec 17, 2024", re-fetched); `04_A4` F2 (how-to-build-nextgen-search, 2025-03-11), F8, F16; `01_A7` F15 (Skeleton, event 2026-11-05).
**Retrieved:** 2026-11-29T23:06:03Z (vector-DB post)
**Implication for the spec:**
- **System shape is confirmed** (Q-21). There is a GPU embedding plane at ingest, an embedding derived column with dual-write migration, a change-gated re-embed, a float query against compressed documents, and uncompressed rescoring.
- **The internals are a lens only** (Q-5). Exa's 256-bit width depends on a model trained for truncation. Our default is therefore 1024 bits until K1 measures our model (D5).
- The post's "20x" memory figure does not match its own arithmetic (4096/256 = 16×), as `04_A4` F4 already noted.

**Outline delta:** CONFIRMS HLD v1 (write-pool doc embedding; FS-20 pairing). Lens for D5 and D10.

### F12 — Benchmarks are a coarse filter: leaderboards move, suites differ, and vendors self-report

**Claim:**
- MMTEB covers "over 500 quality-controlled evaluation tasks across 250+ languages".
- At its publication, "the best-performing publicly available model is multilingual-e5-large-instruct with only 560 million parameters". Within four months, Qwen3's card shows 0.6B to 8B models above it on the same benchmark.
- The Qwen3 tables mix vendor runs with leaderboard copies taken on a stated date.

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** arXiv abstract 2502.13595 (2025-02-19); the Qwen3 card notes ("scores are retrieved from MTEB online leaderboard on May 24th, 2025").
**Retrieved:** 2026-11-29T23:06:37Z; 2026-11-29T23:06:03Z
**Implication for the spec:**
- Public benchmarks shortlist. Our slices decide (D11).
- The model registry records the benchmark snapshot date that justified the shortlist, and K1 re-runs the bake-off at least once a year or when a credible challenger appears (REQ-G2-15).

**Outline delta:** CONFIRMS REQ-B4-12 (per-slice gates).

---

## 5. Design: the embedding plane on one page

```
 WRITE PATH (home region, write GPU pool via CT-016)
 ObservationCommitted ─▶ parse/extract (D) ─▶ render doc_template ─▶ input_digest
        │                                          │
        │          change gate (REQ-B2-08): identical input_digest → reuse artifact (content address)
        │                                   simhash-unchanged       → carry_forward record (D9)
        │                                   changed / new           → encode(role=document)  [+ role=passage, T0 only]
        ▼                                          ▼
 DocEmbedding / PassageEmbedding rows (fp16, artifact_key = H(space_id, input_digest))   ── document table (E1/E2)
        ▼  CPU, per QuantizerProfile (calibrated, D6)
 int8 rescoring vectors + binary codes of the first k dims  ─▶ G3 segments per tier ─▶ G5 manifest
                                                                (vector@space_id view + QueryEncoderConfig)

 READ PATH (per region, read GPU pool)
 query ─▶ H1 stages 1–2 (explicit params, detectors) pick instruction_id ─▶ ONE encode(role=query)   [cache: qcfg_id + normalised text]
        ├─▶ H1 stage 3: exemplar kNN on that vector (classification)
        ├─▶ H3 dense generator per tier: float query · binary code → over-fetch → int8 rescore → candidates
        └─▶ KE entity-vector search (same space)  ─▶ fusion (H3) ─▶ rerank cascade (H4, reads text)
 QC-12 similarity: stored doc vector of the source URL as the query (no encode); unknown URL → live fetch (C6) → encode(role=document)

 CONTROL: EmbeddingSpace registry · QuantizerProfiles · EquivalenceCertificates (K1 harness) · migration controller (E5)
```

---

## 6. Deep dives (mechanism → invariant → decision)

### 6.1 What text becomes the document vector

**Mechanism.** A bi-encoder compresses its whole input into one vector, so what you feed it decides what it can match.
- Exa's founding framing ("describe the page you want", link prediction; 04_A4 F1) and its migration advice for `/findSimilar` ("search with a query that describes the source page"; `12_B4` F14) both treat the document vector as a **description of the page as a whole**.
- Titles and site names carry most navigational and topical signal at low token cost.
- The tail of a long page adds little to one vector (F8 over-compression) but costs attention FLOPs.

**Invariant.** The rendered input is a deterministic function of the observation and the template version. Its digest is the artifact identity (INV-2).

**Decision (D3).** The document template is `title ⏎ site_name/host ⏎ meta description ⏎ main_text`, head-truncated to `doc_max_tokens` = 2,048 (PROPOSED). K1 tunes it over {512, 1024, 2048, 4096}. Documents get no instruction prefix, per both cards (F1, F3).

**Numbers.** B2's mean of 1,333 tokens already counts whole documents, so truncation can only lower embedding cost below `embed_gpu_h_day`. The B2 figure is an upper bound.

### 6.2 Passage vs document representations

**Mechanism.** Factual lookup (QC-03) needs the paragraph that answers. Descriptive search (QC-04) and similarity (QC-12) need the page's gist. One vector cannot do both for a long page (F8, F9).
- Separately encoded chunks lose context, so each passage carries a short **context header**: the title plus the nearest heading.
- Late chunking would fix context for free, but it is defined over mean pooling, and our candidates pool one token (F8).

**Invariant.**
- A passage hit is a candidate for its **document**. Fusion and results are per `doc_key`, never per passage, so a page cannot occupy several result slots through its passages.
- Passage vectors and the document vector of one `doc_key` always come from the same observation (INV-11 per-document agreement; `14_B3` D6).

**Decision (D4).**
- **T0 only:** windows of 448 text tokens plus a header of at most 48 tokens, non-overlapping, at most 8 per doc, which covers about 3,600 tokens. The mean is 1,333/448 ≈ 3 passages + 1 doc vector = 4 vectors/doc, which matches `vectors_per_doc_t0`.
- It is a second encoder pass, which matches `t0_embed_passes` = 2. The headers add 3 × 48 tokens per T0 doc, about +2.4% of total embedding tokens/day (7.3×10¹⁰ of 3.06×10¹²), and the worksheet should absorb this (register delta).
- Doc-level score = max over the doc vector and its passages (MaxP). Doc-to-doc similarity (QC-12) searches **doc vectors only**.
- T1 and T2 carry the doc vector only (`13_B2` D3).
- Highlights are **not** derived from these vectors. H5 scores 256-token passages with the light cross-encoder per request (`13_B2` D5). Vector-passage granularity and highlight granularity are independent parameters.

### 6.3 The representation ladder: dimensions, bits, residence

**Mechanism.** Recall is recovered in stages:
1. A cheap code finds a superset.
2. A better representation rescores the superset.
3. A cross-encoder reorders the finalists.

The binary code only has to keep the true neighbours inside the over-fetched superset. The asymmetric float-query × binary-document dot product (F6, F11) preserves more ranking information than Hamming distance at no extra storage. int8 with calibrated per-dimension ranges retains 95–100% (F6).

**The storage hierarchy** (D5):

| Rung | Representation | Where | Why |
|---|---|---|---|
| 0 | fp16 × 1024 | document table on object storage (217 TB; ≈ $4.6k/month) | **source of truth.** Every lower rung can be re-derived on CPU without the GPU, and quantizer recalibration is lossless |
| 1 | int8 × 1024 (or a 512 MRL prefix) | T0 RAM; T1/T2 NVMe | rescoring after code search (`13_B2` D3; ~50 NVMe reads per shard-query, `rescore_reads_per_shard_query`) |
| 2 | sign code over the first k dims, k = 1024 by default | RAM, every tier | candidate generation (G3) |
| 3 | float query vector | per request | asymmetric scoring and rescoring |

**Invariant.** A candidate is never returned on its code score alone (INV-B2-c; `13_B2` D3). Every rung of one document derives from the same fp16 row (INV-2).

**Why fp16 is stored when B2 did not budget it:** $4.6k/month is about 0.06% of the $8.25M/month system cost. Without it, any change of `k_dims`, threshold or int8 scaling needs a 181k GPU-h re-embed. With it, the change costs 1.06×10¹¹ vectors × about 1 µs, roughly 29 CPU-hours, plus a G3 segment rebuild.

### 6.4 Truncation and calibration under HD-9

**Mechanism.**
- MRL prefixes carry coarse-to-fine information only in models trained for it (F5). Both shortlisted models are.
- Sign-binarisation at zero assumes zero-centred dimensions. An off-the-shelf model's dimensions need not be. Thresholding each dimension at its median over a calibration sample gives each bit about 1 bit of entropy.
- int8 needs per-dimension scale and zero-point from a calibration sample. The HF study notes "the calibration dataset greatly influences performance".

**Invariant.** Calibration parameters are part of the `QuantizerProfile` digest. A code built with profile P is only scored with queries processed under P.

**Decision (D6).** Per-dimension thresholds and int8 ranges are fitted on a stratified sample of about 10⁶ vectors per space, stratified by tier, language and class of page. This is *scalar fitting*, which Q-38 (B15) rules is tuning, not training. **Rotations** (PCA, ITQ, OPQ-style learned matrices) are *not* used at v0. Whether they count as training is a q-candidate. G3 may propose them as index construction.

### 6.5 Query instructions without breaking the latency budget

**Mechanism.**
- The instruction is part of the query encoder's input, so a per-class instruction changes the query vector, and the card reports gains of 1–5% (F1).
- The classifier's stage 3 needs the query vector (exemplar kNN; `12_B4` D2), so choosing the instruction *after* stage 3 would need a second encode. REQ-B4-05 forbids that in lite and auto.

**Decision (D7).**
- v0 uses **one generic web-retrieval instruction** for every query.
- A per-class instruction is admitted only when (a) the class is decided **before encoding**, by explicit parameters or by stage-2 lexical detectors (code shapes, quoted identifiers, a `category` parameter), and (b) that class's K1 slice shows a gain beyond tolerance with no other slice regressing.
- Deep tiers and jobs may encode twice. They have budget for it.
- The instruction set is versioned in `QueryEncoderConfig` (CT-G2-05). Changing it needs a manifest update and a K1 gate, but no document re-embed.
- **The query-embedding cache** is keyed by `(qcfg_id, normalised query text)`, held in-region, with a TTL. Agent traffic repeats heavily (`12_B4` F2).

### 6.6 Change gate and carry-forward

**Mechanism.** About 75% of refreshed served docs are unchanged enough to skip (`change_fraction` = 0.25; REQ-B2-08). Exa gates re-embedding with Simhash (F11).
- If the key were `H(definition, obs_id)`, every refresh would create a new key and the gate would be a special case.
- Keying on `input_digest` makes the identical-text case automatic.
- A near-identical case still needs an explicit decision: the Simhash distance is below threshold, but the bytes differ.

**Invariant.** INV-2 holds (one output per key). **INV-11's per-result agreement** says a result's ranking inputs and text come from one observation. A carried-forward vector was computed from an *earlier* observation's text. This is an approximation the change gate accepts by definition, not a violation hidden by accident.

**Decision (D9).** A carry-forward writes a `DocEmbedding` row for the new observation, with `carry_forward_of = <prior artifact_key>`, `carry_reason = simhash_unchanged(d ≤ τ)` and the gate's definition version. Lineage (INV-5) therefore shows exactly which text produced the vector. The note proposes an INV-11 refinement: "…from one observation, **or from a recorded carry-forward whose source observation passed the change gate for it**" (Register deltas → Invariants; X2 reconciles).

### 6.7 Space identity, compatibility and numerical equivalence

**Mechanism.** Query and document vectors are comparable only if they come from the same function. "The same function" covers more than the weights file:
- pooling token and padding side;
- normalisation order (normalise after truncation);
- tokenizer revision;
- the input template;
- dtype;
- the inference engine's kernels.

GPU inference is not bitwise deterministic across batch shapes, kernels or hardware. A runtime upgrade can drift vectors slightly, which is usually harmless, or catastrophically: a right-padded batch with last-token pooling pools a pad token.

**Invariants.** INV-11 (one read set; the encoder and view are matched), INV-3 (publication only of output-complete views), INV-12 (fenced activation).

**Decision (D8).**
- `EmbeddingSpace` is immutable and content-addressed (CT-G2-01).
- Every runtime that may encode into a space must hold a passing `EquivalenceCertificate` (CT-G2-04). The runtime is the engine, kernel and dtype on a hardware class, in each pool and each region. To pass, encode a fixed probe set of 10,000 texts spanning languages, lengths, code and edge cases (empty, max-length, emoji, RTL) in both roles, and compare with the space's reference vectors: **p01 cosine ≥ 0.999** and **top-100 overlap ≥ 0.99** on a probe retrieval task (PROPOSED thresholds).
- The CT-016 gateway refuses encode calls for a space on an uncertified runtime.
- G5's publication check (`14_B3` D6 P3/P4) verifies that the manifest's `QueryEncoderConfig.space_id` equals each vector view's `space_id`. This is the FS-20 guard.
- Model weights are **mirrored by digest** in the model registry and never resolved by name or "latest" at runtime.

### 6.8 Migration: re-derive vs re-embed

| Change | Class | Cost (design point) | Path |
|---|---|---|---|
| Instruction set; query template | query-side | ~0 GPU; one K1 gate | new `QueryEncoderConfig` → manifest (no document work) |
| `k_dims`, code kind, thresholds, int8 scaling | **re-derive** | ≈ 29 CPU-h + G3 rebuild | new `QuantizerProfile` from fp16 → G3 segments → release |
| Inference engine or kernel (certificate passes) | none | probe set only | new certificate; same space |
| Inference engine (certificate fails); weights; tokenizer; pooling; doc template; truncation | **re-embed** | 181k GPU-h, $1.25M, plus about 4,081 GPU-h/day of dual-write | new `EmbeddingSpace`; dual-write + backfill + switch |

**Re-embed protocol** (D10; E5 owns migrations, E3 the fleet, G5 the publication):
1. Register space B and certify its write and read runtimes.
2. **Dual-write.** Every new or changed doc is embedded in A and B. The write pool's priority is fresh A ≥ fresh B > backfill B, so backfill never starves freshness lanes (L1i).
3. **Backfill** B fragment by fragment, with resumable work keyed by `artifact_key`, so preemption only loses the in-flight batch. The burst fleet is sized for a window of **≤ 7 days**: 181,309 GPU-h ÷ 168 h ≈ 1,080 GPUs. That is spot-tolerant at E3's discretion. 4,000 GPUs gives about 45 h, Exa's reference (F11).
4. K1 runs the full slice suite on B (D11) **before** the switch.
5. **Switch** in one release per region. Every tier's vector views move to B together, and the manifest pairs them with B's `QueryEncoderConfig`. No tier-staged switch: mixing spaces across tiers in one request would need two query encodes and incomparable scores. Replicas swap per shard during activation (P6). The transient RAM is one shard's codes, about 0.26 TB per replica (14.4 TB ÷ 55 shards).
6. **Rollback window:** A's fp16 rows are retained for ≥ 30 days, and A's segments stay on NVMe. A rollback is a forward release that re-activates A (INV-12). Old-generation late writes are stored but never activated (FS-05).
7. **Retire** A: stop dual-write and garbage-collect A's segments and codes. E5 decides whether A's fp16 rows are purged after the window.

### 6.9 Evaluation and selection

**Mechanism.** Public suites rank models on short passages, while our documents are long, multilingual web pages served in binary codes (F6, F12). The gate must be measured *in the deployed representation* at our over-fetch depth.

**Decision (D11).** A bake-off and a per-release gate, run on K1's plane (REQ-B4-12):
- **Corpus:** a stratified sample of 10⁷ served docs, keeping tier proportions plus oversampled languages, code and long docs.
- **Queries:** at least 10⁴ per class slice from the demand aggregate CT-018 (no raw queries; ZDR-safe), plus synthetic description-style queries.
- **Judgments:** pooled top-k across candidates, graded by an LLM judge with human audit on a 1% sample. Exa uses LLM-graded evals (04_A4 timeline #9, lens).

**Metrics per slice** (class, language, tier, length bucket, code):
- (i) dense-only recall@1000 and recall@100 at fp16;
- (ii) the **retention ratio** ρ = recall@k(binary code + int8 rescore at the production over-fetch) ÷ recall@k(fp16);
- (iii) end-to-end nDCG@10 after the full cascade;
- (iv) tokens/doc and measured docs/s/GPU;
- (v) the hybrid ablation (REQ-B4-10).

**Selection rule:** choose the cheapest candidate whose worst gated slice is within tolerance of the best candidate on (iii), and whose ρ ≥ 0.97 on every gated slice.

**Gates per release:**
- space certificate (D8);
- ρ per slice;
- no slice regresses on (iii) beyond tolerance;
- a cost-per-doc check against `embed_gpu_h_day`.

---

## 7. Decisions

### D1 — Model selection: Qwen3-Embedding-0.6B at the design point, Arctic-embed-l-v2.0 as the registered challenger

**Decision:** The design point uses Qwen3-Embedding-0.6B. Arctic-embed-l-v2.0 runs alongside in the D11 bake-off. The winner is the cheaper model that passes the selection rule. The licence gate (permissive OSI only) applies first.
**Evidence class:** E5 on E4 (F1–F4, F12)
**Options considered:**
- (a) Qwen3-0.6B;
- (b) Arctic-embed-l-v2.0;
- (c) Qwen3-4B or 8B;
- (d) BGE-M3 dense;
- (e) nomic-embed-text-v2-moe;
- (f) jina-embeddings-v3;
- (g) EmbeddingGemma;
- (h) multilingual-e5-large-instruct;
- (i) a commercial embedding API.

**Why not the others:**
- (c) is 6.8× FLOPs: about $5.8M/month write and $8.5M per migration (§1).
- (d) has no declared MRL, which forfeits the D5 lever. Its sparse and multi-vector heads belong to G1 or later.
- (e) has a 512-token cap.
- (f) is CC BY-NC.
- (g) is inaccessible (gated) and its licence is unruled.
- (h) has a 512-token context (not re-read here; flagged), and its public rank has already been overtaken (F12).
- (i) violates Q-30 (self-host) and makes the 1.36×10¹⁴-token backfill a vendor bill.
- (a) over (b) as the default: higher vendor-reported multilingual and code retrieval (MMTEB-R 64.64, MTEB-Code 75.41), a 32k context, instruction-awareness (D7), and the same family as the B2 example reranker.
- (b) stays because it is 38% cheaper and is the only candidate with published compressed quality (F3).

**Invariant:** The model is a pinned, digest-mirrored artifact (HD-9; D8). No weights change without a new `EmbeddingSpace`.
**Failure mode:** The default loses the bake-off on a gated slice, for example binary retention in Thai. *Mitigation:* the challenger is already integrated. If both fail a slice, raise `k_dims` or code bits for the whole space (D5), and record the gap under Q-31/RK-004.

### D2 — One space per release serves documents, passages, entities and queries

**Decision:** Web doc vectors, T0 passage vectors and KE entity vectors share one `EmbeddingSpace`. One query encode per execution feeds classification, every tier's dense generator and entity search.
**Evidence class:** E5 (REQ-B4-05; `13_B2` §4.5 read-GPU budget)
**Options considered:**
- (a) one shared space;
- (b) separate document and entity models;
- (c) separate models per tier (a bigger model for T0).

**Why not the others:**
- (b) doubles query encodes on entity classes and splits migrations.
- (c) makes cross-tier dense scores incomparable and violates one-encode-per-execution.

**Invariant:** Every dense score inside one request comes from the same space (INV-11).
**Failure mode:** Entity-card text (F-stream rendering) is out of distribution for a web-page model. *Mitigation:* the entity-vector slice (QC-10) is gated. F5 may render entity cards in the doc template's shape (open question to F5).

### D3 — The document input template and truncation

**Decision:** The template is `title ⏎ site_name/host ⏎ description ⏎ main_text`. Documents get no instruction. Head truncation at `doc_max_tokens` = 2,048 is PROPOSED and K1-tuned. The template version is part of the space digest.
**Evidence class:** E5 on E4 (F1, F3, F8)
**Options considered:**
- (a) main text only;
- (b) title + text;
- (c) the full template with head truncation;
- (d) the full template with head-and-tail or summary input;
- (e) the full 32k context.

**Why not the others:**
- (a) loses navigational and topical anchors.
- (d) needs an LLM summary per doc, which is a new GPU line.
- (e) pays quadratic attention for over-compressed tails (F8). The T0 passages cover depth where it matters.

**Invariant:** The rendered input is deterministic for (observation, template version). `input_digest` identifies it (INV-2).
**Failure mode:** Pages whose content starts after a long nav block. *Mitigation:* the template takes D-stream's *main text* after boilerplate removal. A length-bucket slice watches it.

### D4 — Passage vectors only in T0, as a separate pass, aggregated by MaxP

**Decision:** As §6.2: windows of 448 + 48 tokens, at most 8, a mean of about 3, so 4 vectors/doc. Hits are aggregated per `doc_key` before fusion. QC-12 uses doc vectors only.
**Evidence class:** E5 on E4 (F8; `13_B2` D3)
**Options considered:**
- (a) doc vector only everywhere;
- (b) passages in every tier;
- (c) passages in T0 only;
- (d) late chunking;
- (e) propositions.

**Why not the others:**
- (a) hurts QC-03 in the head, where factual lookups concentrate.
- (b) would make about 4.24×10¹¹ vectors (×4 codes RAM: +43 TB per replica).
- (d) is unmeasured for single-token pooling (F8), and is kept as a K1 option.
- (e) needs LLM extraction and multiplies vectors.

**Invariant:** Results are per document. All vectors of a `doc_key` in a release come from one observation (INV-11; `14_B3` D6).
**Failure mode:** One long page floods the candidate list with its own passages. *Mitigation:* per-`doc_key` aggregation at the shard (G3), keeping the best passage id as a hint for H5.

### D5 — The representation ladder and its residence

**Decision:** As §6.3:
- fp16 is the stored truth on object storage;
- int8 rescoring sits in RAM for T0 and on NVMe otherwise;
- binary codes over the first k dims sit in RAM, with **k = 1024 by default**;
- scoring is float query × code, then int8 rescore;
- k may drop to 512 or 256, or the code may rise to 2 bits, only through a new `QuantizerProfile` that passes D11.

**Evidence class:** E5 on E4 (F5, F6, F11; `13_B2` D3)
**Options considered:**
- (a) the B2 ladder without fp16;
- (b) the ladder with fp16 truth;
- (c) Exa-style 256-bit codes by default;
- (d) PQ/IVF-PQ codes (G3's call);
- (e) fp16 in RAM.

**Why not the others:**
- (a) makes every quantizer change a GPU re-embed.
- (c) relies on truncation quality that is unpublished for our default model (F2), while Exa's model was trained for it (F11).
- (d) is a G3 index-structure option at similar bytes, and it consumes the same int8 or fp16 rungs.
- (e) is 217 TB of RAM per copy.

**Invariant:** INV-B2-c: no result on code score alone. Every rung derives from one fp16 row (INV-2).
**Failure mode:** Retention collapses on a slice after a profile change. *Mitigation:* ρ-gate per slice (REQ-G2-09). Fall back to the previous profile, which is a re-derivation (hours) not a re-embed. Raising over-fetch is G3's lever.

### D6 — Calibration is tuning; rotations wait for a ruling

**Decision:** Per-dimension thresholds and int8 scale/zero are fitted on a stratified sample of about 10⁶ vectors per space. They are recorded in the `QuantizerProfile`. No learned rotations at v0.
**Evidence class:** E5 (Q-38 B15; F6 "calibration dataset greatly influences performance")
**Options considered:**
- (a) a fixed zero threshold and global int8 range;
- (b) per-dimension calibration;
- (c) per-dimension calibration plus a learned rotation (ITQ, PCA, OPQ).

**Why not the others:**
- (a) wastes bits on non-centred dimensions.
- (c) fits a matrix on frozen embeddings, which is a possible HD-9 grey zone (q-candidate). Until it is ruled, G3 may only propose it as index construction.

**Invariant:** The quantizer parameters are part of the code's identity. A code is scored only under its own profile (INV-11).
**Failure mode:** The calibration sample is skewed to English, and bits lose entropy on CJK pages. *Mitigation:* a stratified sample, and the language slice in D11.

### D7 — Query instructions, one encode, and the query cache

**Decision:** As §6.5: one generic instruction at v0, and per-class instructions only for classes decided before encoding and gated by K1. One encode per execution in lite and auto. The cache is keyed by `(qcfg_id, normalised text)`, is region-bound, and has a TTL. PROPOSED TTL ≤ 24 h, never past a `qcfg_id` change.
**Evidence class:** E5 on E4 (F1; REQ-B4-05; `12_B4` F2)
**Options considered:**
- (a) no instruction;
- (b) one generic instruction;
- (c) a per-class instruction after full classification, with two encodes;
- (d) a per-class instruction from pre-encode signals only.

**Why not the others:**
- (a) leaves the card's 1–5% on the table.
- (c) breaks REQ-B4-05 and the 10–15 ms budget.
- (d) is admitted per class by evidence, on top of (b).

**Invariant:** A query vector and the view it scores belong to the same `QueryEncoderConfig` pinned in the bound release (INV-11). Cache entries never cross `qcfg_id`s or regions (INV-10).
**Failure mode:** A per-class instruction helps its class but harms others through misrouting. *Mitigation:* the admission rule requires no other slice to regress. The class-confusion matrix comes from H1.

### D8 — Space identity, the certificate and the publication check

**Decision:** As §6.7, with CT-G2-01, CT-G2-04 and CT-G2-05.
**Evidence class:** E5 (F1 pooling; `14_B3` FS-20, D6)
**Options considered:**
- (a) a model name and version string;
- (b) a weights digest only;
- (c) a full space digest plus a per-runtime certificate.

**Why not the others:**
- (a) and (b) miss pooling, padding, template and kernel drift, which are the realistic silent failures.

**Invariant:** INV-11 (matched encoder and view), INV-3 (only certified, output-complete views publish), INV-12 (fenced, forward-only activation).
**Failure mode:** The probe set misses a pathological input class. *Mitigation:* the probe set is versioned and grows from every incident. Online drift monitors watch the vector-norm and centroid-similarity distributions of fresh embeddings (FM-2).

### D9 — Change gate by input digest, with carry-forward as lineage

**Decision:** As §6.6.
**Evidence class:** E5 on E1 (F11 Simhash gate; REQ-B2-08; INV-2)
**Options considered:**
- (a) key on `obs_id` and re-embed every refresh;
- (b) key on `obs_id` and silently reuse the old vector when Simhash is unchanged;
- (c) key on `input_digest` and record a carry-forward.

**Why not the others:**
- (a) about quadruples embedding work. Only 25% of refreshes change (`change_fraction`).
- (b) hides which text produced the vector, which breaks INV-5 lineage.

**Invariant:** INV-2 (one output per key), INV-5 (lineage resolves to the source text), and INV-11 as refined (Register deltas).
**Failure mode:** A carry-forward chain drifts. Many small edits each stay below τ, while the cumulative change is large. *Mitigation:* the gate compares against the **embedded** source observation's Simhash, not the previous observation's, so drift accumulates against a fixed reference and eventually triggers a re-embed. Add a maximum carry-forward age (PROPOSED 90 days).

### D10 — Migrations: re-derive on CPU, re-embed by dual-write and backfill, switch atomically per region

**Decision:** As §6.8.
**Evidence class:** E5 on E1 (F11; 01_A7 F15; 04_A4 F8; `13_B2` §4.5)
**Options considered:**
- (a) stop-the-world rebuild;
- (b) dual-write + backfill + atomic switch;
- (c) a tier-staged switch with two query encodes;
- (d) query-side adapters that map the new query space onto old document vectors.

**Why not the others:**
- (a) loses freshness for days.
- (c) breaks D2 and REQ-B4-05.
- (d) is a trained mapping, which HD-9 excludes.

**Invariant:** INV-12 (forward-only; late old-generation artifacts are inactive, FS-05), INV-3 (no switch before B is output-complete in every tier), INV-11.
**Failure mode:** The backfill stalls at 80% (spot loss, a bug). *Mitigation:* resumable by `artifact_key`. A stays fully served, and the switch simply waits. The cost of waiting is only dual-write GPU (about 4,081 GPU-h/day).

### D11 — Evaluation gates and the bake-off protocol

**Decision:** As §6.9.
**Evidence class:** E5 on E4 (F6, F12; REQ-B4-10/12)
**Options considered:**
- (a) choose by public leaderboard;
- (b) in-house slices in fp16 only;
- (c) in-house slices in the *deployed* representation, plus the retention ratio ρ.

**Why not the others:**
- (a) gives the wrong population (F12).
- (b) misses the model-specific binary loss (F6).

**Invariant:** No embedding, quantizer or instruction change reaches a manifest without a passing gate log (REQ-B4-12).
**Failure mode:** LLM-judge bias toward one model's style. *Mitigation:* pooled judging blind to the model, plus a 1% human audit.

### D12 — Vectors are content: removal, purge and privacy

**Decision:**
- Suppression is enforced on vector candidates before top-k (CT-B3-07, `14_B3` D11) and by deletion bitmaps at build (FS-06).
- A purge (RM2) deletes the fp16 row, the int8 and code entries, any passage rows, any carried-forward references, and cached query vectors derived from purged tenant content.
- Query vectors are never persisted outside the region-bound cache, and never under ZDR beyond the request.

**Evidence class:** E5 on E4 (F10; INV-4, INV-10)
**Options considered:**
- (a) treat vectors as derived data that is non-sensitive;
- (b) treat vectors as content.

**Why not the others:** (a) is contradicted by F10.
**Invariant:** INV-4 (removal dominates every representation rung), INV-10.
**Failure mode:** A carried-forward row references a purged artifact. *Mitigation:* the purge walks the `carry_forward_of` edges (E5) and forces a re-embed of any live successor.

---

## 8. Trade-offs and alternatives (by mechanism)

| Axis | Options | Mechanism difference | Our pick and why |
|---|---|---|---|
| Encoder family | causal LLM with EOS pooling (Qwen3) vs bidirectional encoder with CLS pooling (Arctic, BGE-M3) | LLM backbones bring multilingual, code and instruction following, at more FLOPs per token. Encoders are cheaper and support late chunking with mean pooling | Qwen3 by default, Arctic as challenger. The bake-off decides (D1) |
| Representation | single vector · multi-vector (ColBERT) · learned sparse (SPLADE, BGE-M3 sparse) | single vector: one dot product. Late interaction: MaxSim over token vectors at 20–36 B/token. Sparse: inverted-index postings | single vector for dense. Late interaction is rejected on bytes (F7). Learned sparse is G1's option |
| Granularity | doc · passage · proposition · late-chunked | recall on specific facts against vector count | doc everywhere + passages in T0 (D4) |
| Compression | MRL truncation · binary · int8 · PQ · RaBitQ | truncation drops dims (needs MRL training). Binary keeps dims at 1 bit. PQ learns codebooks. RaBitQ is a randomised binary code with error bounds | binary + int8 rescoring on fp16 truth. PQ and RaBitQ are G3's (`13_B2` F6) |
| Query side | float (asymmetric) vs quantised (symmetric Hamming) | asymmetric keeps query precision at the cost of a lookup or dot product instead of a popcount | asymmetric, as published by Exa and HF (F6, F11) |
| Migration | dual-write + backfill vs stop-the-world vs adapters | availability against cost against HD-9 | dual-write (D10) |
| **Exa's disclosed approach (E1, lens)** | trained 4096-d MRL → 256-d binary; LUT kernel; 100k clusters; uncompressed rerank; in-house trained models; 4,000-GPU backfills | depends on owning training | the shape is adopted. The width is measured, not assumed. Training is out (HD-9) |

---

## 9. Failure modes and drills

| # | Fault | Detect | Recover | Invariant |
|---|---|---|---|---|
| FM-1 | Query encoder upgraded before the vector view (FS-20) | G5 publication check: `qcfg.space_id ≠ view.space_id` | the publish is refused; the manifest pairs them | INV-11, INV-3 |
| FM-2 | A new inference runtime right-pads with last-token pooling, so vectors are plausible but wrong | the certificate fails (cos_p01 ≪ 0.999); online norm and centroid-similarity drift alarm | the runtime is refused admission. If it was already used, quarantine artifacts by `runtime_cert_id` and re-embed from fp16 inputs | INV-2, INV-3 |
| FM-3 | Binary retention collapses on one language after a profile change | ρ-gate per slice; online dense-candidate overlap with lexical drops | revert to the previous `QuantizerProfile` (re-derive, hours) | INV-B2-c |
| FM-4 | Write-GPU backlog: a news spike doubles changed docs | embedding-lag lane over its 60 s allocation; queue depth | shed backfill first, then T2 fresh, never T0 fresh. The optional vector view drops stale versions (bounded recall dip, `14_B3` D6) | INV-11 (no split versions) |
| FM-5 | A late old-generation embedding commits after the migration switch (FS-05) | activation fence | stored, never activated | INV-12, INV-2 |
| FM-6 | An embedding of a removed URL is computed after its removal (FS-06) | deny-set check at build and at read | deletion bitmap; filtered before top-k | INV-4 |
| FM-7 | The backfill stalls (spot reclaim; a poisoned fragment) | migration controller progress per fragment | resume by `artifact_key`; quarantine the poisoned fragment; the switch waits | INV-3 |
| FM-8 | A query-cache entry survives an instruction change | the cache key includes `qcfg_id` | by construction | INV-11 |
| FM-9 | Upstream weights are withdrawn or the licence changes | registry audit | weights are mirrored by digest. A licence change triggers a legal review, not a runtime failure | HD-9 (pinned artifacts) |
| FM-10 | Carry-forward drift (many sub-τ edits) | carry-forward age histogram | compare against the embedded source; the max age forces a re-embed | INV-5 |
| FM-11 | A cross-lingual query misses same-language-only docs | cross-lingual slice in K1 | the lexical path, then a model change through D11 | — |

**Drill (advanced).** *Inject:* deploy a read-pool runtime upgrade that changes the attention kernel and passes unit tests. *Detect:* certificate p01 cosine 0.996 against the 0.999 threshold, and top-100 overlap 0.97. *Recover:* the gateway refuses the runtime for the space. Either the old runtime stays, or the change is reclassified as a re-embed (new space). *Invariant kept:* INV-11 (query and documents stay in one function).

---

## 10. Evolution (v0 → design point)

| Stage | Docs | Representation | Model ops |
|---|---|---|---|
| v0 (5×10⁶) | 5×10⁶ docs, ~2×10⁷ vectors (passages everywhere is affordable: 2×10⁷ × 2 KiB fp16 ≈ 41 GB) | fp16 + int8. Codes optional, since exact or flat search over int8 is fine at this size | one model; the bake-off runs here first, on the 10⁷-doc sample; certificates from day one |
| prior (10⁹) | 1.06×10⁹ vectors | binary codes introduced; int8 on NVMe outside T0 | the first dual-write migration is rehearsed: 1,813 GPU-h (`backfill_gpu_h` prior) |
| design (10¹¹) | 1.06×10¹¹ vectors | the full ladder; `k_dims` lowered only on evidence | migrations sized for ≤ 7 days on about 1,100 burst GPUs |

At 10× beyond the design point, the RAM code line grows linearly, so `k_dims` = 512 becomes worth the measurement, and T2 codes might move to NVMe with a RAM-resident IVF coarse layer, which is G3's call. The space, certificate and carry-forward contracts deliberately do not change.

---

## 11. Invariants upheld

| Invariant | How this design upholds it |
|---|---|
| INV-2 | `artifact_key = H(space_id, input_digest)`; one output per key; nondeterministic GPU outputs are persisted, never recomputed silently (D8, D9) |
| INV-3 | a new space's views publish only when output-complete in every tier; uncertified runtimes cannot produce publishable artifacts (D8, D10) |
| INV-4 | vectors at every rung are removable content; enforced before top-k and at build; purges cover fp16, int8, codes, passages and the carry-forward graph (D12) |
| INV-5 | lineage resolves vector → `input_digest` → observation, including carry-forward (D9) |
| INV-10 | query vectors and caches are region-bound; ZDR-safe (D7, D12) |
| INV-11 | one space per request; manifest pairs encoder and view; per-document agreement across doc and passage vectors (D2, D4, D8). A refinement is proposed for carry-forward (D9) |
| INV-12 | migration switch and rollback are forward-only releases; old-generation late writes are inactive (D10) |
| INV-B2-c | no result on code score alone (D5) |

---

## 12. Reference product

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DISCLOSED** (blog, 2024-12-17; F11): 4096-d Matryoshka-trained vectors cut to 256 and binarized, a float query through a register-resident lookup table, about 100k clusters, rerank with uncompressed vectors.
> - **DISCLOSED** (Skeleton talk, event 2026-11-05; 01_A7 F15, 04_A4 F8): dual-write embedding backfills on up to 4,000 GPUs; Simhash-gated re-embedding.
> - **UNKNOWN:** current dimensions and bits after the 3.0 "larger embedding model"; whether passages are embedded at serve scale.

---

## Open questions

1. **INV-11 carry-forward refinement** (X2). D9 proposes: per-result agreement admits "a recorded carry-forward whose source observation passed the change gate". Without it, REQ-B2-08 and a strict reading of INV-11 conflict.
2. **Rotations under HD-9** (operator q-candidate). Does fitting an unsupervised rotation (PCA, ITQ, OPQ) over frozen embeddings count as training? Default here: not used at v0. If ruled allowed, G3 may adopt it as index construction.
3. **Licence policy** (operator q-candidate). Permissive OSI only, or may use-restricted or gated licences (for example the Gemma terms) be admitted after review? Default: permissive only. EmbeddingGemma's card was INACCESSIBLE.
4. **Migration budget** (operator q-candidate). Is about $1.25M per model change and a ≤ 7-day window acceptable, and how many migrations per year? Default: at most 2 per year, window ≤ 7 days.
5. **Entity-card rendering** (F5). Entity vectors share the space (D2). F5 should render entity cards in the document template's shape, with title, type and description. Unassessed.
6. **multilingual-e5-large-instruct context.** It was excluded for a 512-token context recalled from prior knowledge and not re-read in this row. The bake-off may re-admit it as a third candidate if its card shows otherwise. Hedge: it changes nothing structural.
7. **Worksheet deltas for B2/K4:**
   - fp16 truth storage, 217 TB ≈ $4.6k/month;
   - T0 passage headers, about +2.4% of embedding tokens;
   - query encodes at about 52 tokens (instruction included);
   - a dual-write GPU line during migrations (+4,081 GPU-h/day for the window).
8. **Late chunking for single-token-pooled models.** K1 option. Unmeasured.
9. **Certificate thresholds** (cos p01 ≥ 0.999; top-100 overlap ≥ 0.99) are PROPOSED. K1 calibrates them from observed run-to-run variance on a fixed runtime.

---

## Spec requirements emitted

1. **REQ-G2-01 (MUST)** Exactly one `EmbeddingSpace` is active per release and region for all dense views (web doc, T0 passage, KE entity) and the query encoder. *Acceptance:* the manifest checker finds one `space_id` across every vector view plus `QueryEncoderConfig` per release.
2. **REQ-G2-02 (MUST)** Lite and auto executions perform exactly one query-encode call, reused by classifier stage 3 and every dense generator. *Acceptance:* the trace shows ≤ 1 encode span per execution (REQ-B4-05).
3. **REQ-G2-03 (MUST)** `EmbeddingSpace` is immutable and content-addressed over weights digest, tokenizer digest, pooling, padding side, normalisation order, templates, truncation, native dims and inference dtype. *Acceptance:* changing any field yields a new `space_id` (unit test over the descriptor).
4. **REQ-G2-04 (MUST)** Model weights are served only from the registry's digest-mirrored copy, never resolved by name or "latest". *Acceptance:* a registry audit finds no runtime pulling from an external hub.
5. **REQ-G2-05 (MUST)** A runtime encodes into a space only with a passing `EquivalenceCertificate`, and the gateway refuses uncertified `(space, runtime)` pairs. *Acceptance:* an uncertified runtime's encode call fails closed in an integration test. A right-padding injection fails certification.
6. **REQ-G2-06 (MUST)** The publication check rejects a manifest whose `QueryEncoderConfig.space_id` differs from any vector view's `space_id`. *Acceptance:* the FS-20 test (`14_B3`).
7. **REQ-G2-07 (MUST)** fp16 document and passage vectors are stored as the source of truth in the document table. int8 and code artifacts are derived from them per `QuantizerProfile`. *Acceptance:* deleting the code segments and re-deriving them from fp16 reproduces them bit-exactly for the same profile.
8. **REQ-G2-08 (MUST)** A `QuantizerProfile` with `k_dims` < native or a coarser code enters a release only with a passing D11 gate. Truncation re-normalises before quantization. *Acceptance:* the gate log is attached to the release record; unit test on the normalisation order.
9. **REQ-G2-09 (MUST)** K1 reports the retention ratio ρ (recall@k code + int8 rescore ÷ recall@k fp16, at the production over-fetch) for every gated slice, including language, code, long-doc, rare-entity and enumeration-like slices. A release requires ρ ≥ 0.97 (PROPOSED) on each. *Acceptance:* the gate log.
10. **REQ-G2-10 (MUST)** No candidate is returned on its code score alone. Each is rescored with int8 or reranked. *Acceptance:* trace audit (INV-B2-c).
11. **REQ-G2-11 (MUST)** The document input is rendered from a versioned template (title, site name, description, main text), head-truncated at `doc_max_tokens` (PROPOSED 2,048), with no document-side instruction. *Acceptance:* the golden-render test per template version.
12. **REQ-G2-12 (MUST)** T0 documents carry passage vectors per the passage template (≤ 8 windows of 448 text tokens + ≤ 48 header tokens). Passage hits are aggregated per `doc_key` before fusion, and doc-to-doc similarity searches doc vectors only. *Acceptance:* no `doc_key` appears twice in a fused list; the vectors-per-T0-doc mean is within 4 ± 0.5.
13. **REQ-G2-13 (MUST)** The embedding `artifact_key` = `H(space_id, input_digest)`. A Simhash-gated reuse writes a carry-forward row with its source key, reason and gate version, and is compared against the embedded source observation. *Acceptance:* the lineage audit resolves every vector to its source text; the drift test triggers a re-embed after cumulative change.
14. **REQ-G2-14 (MUST)** Model selection and every model change run the D11 bake-off. That covers tokens/doc and docs/s/GPU measured per candidate, slice metrics in the deployed representation, and the licence gate first. *Acceptance:* the bake-off report is attached to the `EmbeddingSpace` registration.
15. **REQ-G2-15 (SHOULD)** The bake-off is re-run at least yearly or when a shortlisted challenger appears, and the registry records the benchmark snapshot date that motivated each shortlist. *Acceptance:* the registry fields are present.
16. **REQ-G2-16 (MUST)** A model change follows D10: dual-write, resumable backfill keyed by `artifact_key`, write-pool priority (fresh ≥ dual-write > backfill), an atomic per-region switch across all tiers, ≥ 30-day retention of the prior space for forward rollback, and inactive late old-generation writes. *Acceptance:* migration rehearsal at prior scale; the FS-05 test; a rollback drill.
17. **REQ-G2-17 (MUST)** Query instructions belong to a versioned `QueryEncoderConfig`. A per-class instruction is admitted only for classes decided before encoding, and only with a passing slice gate where no other slice regresses. *Acceptance:* gate log per instruction set version.
18. **REQ-G2-18 (MUST)** Query-embedding cache entries are keyed by `(qcfg_id, normalised text)`, are region-bound, expire by TTL (PROPOSED ≤ 24 h), and are never written for ZDR requests beyond the request. *Acceptance:* cross-region and ZDR cache tests.
19. **REQ-G2-19 (MUST)** Purge removes every representation rung of the affected documents (fp16, int8, codes, passages) and walks `carry_forward_of` edges. Suppression applies to vector candidates before top-k. *Acceptance:* the remove-then-read matrix extended with vector-only retrieval (dense-only query hits the removed doc pre-removal and not post-removal); purge verification.
20. **REQ-G2-20 (SHOULD)** Online drift monitors track the fresh-embedding norm and centroid-similarity distributions per runtime and alarm on shift. *Acceptance:* an injected runtime fault raises the alarm within one hour of traffic.
21. **REQ-G2-21 (MUST)** Embedding models admitted to the registry carry a permissive OSI licence (Apache-2.0, MIT, BSD), pending an operator ruling on others. *Acceptance:* a licence field check at registration.

---

## Register deltas

### Sources
- Qwen3-Embedding-0.6B model card · model card · huggingface.co · E4 · 2025-06 · 2026-11-29T23:06:03Z · https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/raw/main/README.md · read
- Qwen3-Embedding-8B model card (series table) · model card · huggingface.co · E4 · 2025-06 · 2026-11-29T23:06:03Z · https://huggingface.co/Qwen/Qwen3-Embedding-8B/raw/main/README.md · read
- Qwen3-Embedding-4B config · config · huggingface.co · E4 · 2025-06 · 2026-11-29T23:09:44Z · https://huggingface.co/Qwen/Qwen3-Embedding-4B/raw/main/config.json · read
- Qwen3-Embedding-0.6B config · config · huggingface.co · E4 · 2025-06 · 2026-11-29T23:09:44Z · https://huggingface.co/Qwen/Qwen3-Embedding-0.6B/raw/main/config.json · read
- Qwen3 Embedding paper (HTML v3) · paper · arxiv.org · E4 · 2025-06-05 · 2026-11-29T23:07:14Z · https://arxiv.org/html/2506.05176v3 · read
- Arctic-embed-l-v2.0 model card · model card · huggingface.co · E4 · 2024-12-04 · 2026-11-29T23:06:03Z · https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0/raw/main/README.md · read (internal inconsistency noted)
- Arctic-embed-l-v2.0 config · config · huggingface.co · E4 · 2024-12 · 2026-11-29T23:09:44Z · https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0/raw/main/config.json · read
- Arctic-Embed 2.0 abstract · paper · arxiv.org · E4 · 2024-12-03 · 2026-11-29T23:06:37Z · arXiv 2412.04506 · read
- BGE-M3 model card · model card · huggingface.co · E4 · 2024 · 2026-11-29T23:06:03Z · https://huggingface.co/BAAI/bge-m3/raw/main/README.md · read
- M3-Embedding abstract · paper · arxiv.org · E4 · 2024-02-05 · 2026-11-29T23:06:37Z · arXiv 2402.03216 · read
- jina-embeddings-v3 model card (licence) · model card · huggingface.co · E4 · 2024 · 2026-11-29T23:06:03Z · https://huggingface.co/jinaai/jina-embeddings-v3/raw/main/README.md · read
- nomic-embed-text-v2-moe model card · model card · huggingface.co · E4 · 2025 · 2026-11-29T23:06:03Z · https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe/raw/main/README.md · read
- EmbeddingGemma-300m model card · model card · huggingface.co · E4 · — · 2026-11-29T23:06:03Z · https://huggingface.co/google/embeddinggemma-300m/raw/main/README.md · **INACCESSIBLE (HTTP 401, gated)**
- Binary and Scalar Embedding Quantization · engineering blog · huggingface.co · E4 · 2024-03-22 · 2026-11-29T23:06:03Z · https://huggingface.co/blog/embedding-quantization · read
- Matryoshka 🤝 Binary vectors · engineering blog · blog.vespa.ai · E4 · 2024-04-22 · 2026-11-29T23:07:14Z · https://blog.vespa.ai/combining-matryoshka-with-binary-quantization-using-embedder/ · read
- Sentence Transformers: Matryoshka Embeddings · OSS docs · sbert.net · E4 · — · 2026-11-29T23:07:14Z · https://sbert.net/examples/sentence_transformer/training/matryoshka/README.html · read
- Sentence Transformers: Embedding Quantization · OSS docs · sbert.net · E4 · — · 2026-11-29T23:07:14Z · https://sbert.net/examples/sentence_transformer/applications/embedding-quantization/README.html · fetched (not cited beyond F6 context)
- Matryoshka Representation Learning abstract · paper · arxiv.org · E4 · 2022-05-26 · 2026-11-29T23:06:37Z · arXiv 2205.13147 · read
- ColBERT abstract · paper · arxiv.org · E4 · 2020-04-27 · 2026-11-29T23:06:37Z · arXiv 2004.12832 · read
- ColBERTv2 (full text via ar5iv) · paper · ar5iv.labs.arxiv.org · E4 · 2021-12-02 · 2026-11-29T23:08:13Z · https://ar5iv.labs.arxiv.org/html/2112.01488 · read
- PLAID abstract · paper · arxiv.org · E4 · 2022-05-19 · 2026-11-29T23:06:37Z · arXiv 2205.09707 · read
- MMTEB abstract · paper · arxiv.org · E4 · 2025-02-19 · 2026-11-29T23:06:37Z · arXiv 2502.13595 · read
- Late Chunking abstract · paper · arxiv.org · E4 · 2024-09-07 · 2026-11-29T23:06:37Z · arXiv 2409.04701 · read
- Dense X Retrieval abstract · paper · arxiv.org · E4 · 2023-12-11 · 2026-11-29T23:06:37Z · arXiv 2312.06648 · read
- Text Embeddings Reveal (Almost) As Much As Text abstract · paper · arxiv.org · E4 · 2023-10-10 · 2026-11-29T23:09:44Z · arXiv 2310.06816 · read
- EntityQuestions abstract · paper · arxiv.org · E4 · 2021-09-17 · 2026-11-29T23:09:44Z · arXiv 2109.08535 · read (re-fetch of 12_B4 source)
- LIMIT abstract · paper · arxiv.org · E4 · 2025-08-28 · 2026-11-29T23:09:44Z · arXiv 2508.21038 · read (re-fetch of 12_B4 source)
- How we built a web-scale vector database · first-party blog · exa.ai · E1 · 2024-12-17 · 2026-11-29T23:06:03Z · https://exa.ai/blog/building-web-scale-vector-db · read (re-fetch)
- ColBERTv2 PDF · paper · arxiv.org · E4 · 2021 · 2026-11-29T23:07:56Z · https://arxiv.org/pdf/2112.01488v3 · fetched, not parsed (no PDF tool); superseded by the ar5iv read

### Claims
- G2-CL-1 · Qwen3-Embedding-0.6B: Apache-2.0, 1024-d, MRL 32–1024, 32k context, last-token (EOS) pooling, query-side instructions worth 1–5% · E4 · embeddings: model · 2025-06 · VERIFIED · Qwen card, paper
- G2-CL-2 · The Qwen3 4B embedding model costs 6.79× the 0.6B FLOPs/token at 1,333 tokens (8.05×10⁹ vs 1.19×10⁹) · E5 on E4 · embeddings: cost · 2026-11-29 · VERIFIED (arithmetic on configs)
- G2-CL-3 · Qwen3 publishes no quality figures at truncated dimensions · E4 · embeddings: MRL · 2025-06 · UNKNOWN (absent from card and paper)
- G2-CL-4 · Arctic-embed-l-v2.0: Apache-2.0, 303M non-embedding parameters, MRL floor 256, 128 B/vector via int4; BEIR 55.6 → 54.3 at 256-d (−2.3%; card prints −0.18%) · E4 · embeddings: model · 2024-12 · VERIFIED with inconsistency
- G2-CL-5 · Binary-quantization retention on MTEB retrieval ranges 74.77–96.45% across off-the-shelf models (rescore ×4) · E4 · embeddings: quantization · 2024-03-22 · VERIFIED · HF blog
- G2-CL-6 · ColBERTv2 stores 20 or 36 bytes per token vector; MS MARCO 16/25 GiB vs 154 GiB · E4 · embeddings: multi-vector · 2021-12 · VERIFIED · ar5iv
- G2-CL-7 · Text embeddings are invertible: 92% of 32-token inputs recovered exactly · E4 · embeddings: privacy · 2023-10 · VERIFIED · arXiv 2310.06816
- G2-CL-8 · jina-embeddings-v3 is CC BY-NC 4.0 · E4 · embeddings: licence · 2024 · VERIFIED
- G2-CL-9 · (E1 lens) Exa: 4096-d Matryoshka-trained → 256-d binary; float query; uncompressed rerank · E1 · vector DB · 2024-12-17 · VERIFIED (re-fetch; supersedes nothing; aligns with CL-202 → 04_A4 F4)

### Glossary
- **Embedding space:** the immutable identity (weights, tokenizer, pooling, normalisation, template, truncation, dims, dtype) within which query and document vectors are comparable.
- **QuantizerProfile:** the calibrated parameters (k dims, code kind, thresholds, int8 scale/zero) that derive codes and rescoring vectors from fp16.
- **Retention ratio ρ:** recall@k in the deployed representation (code + rescore) ÷ recall@k at fp16, per slice.
- **Equivalence certificate:** the probe-set proof that a runtime reproduces a space's reference vectors.
- **Carry-forward:** a recorded reuse of a prior observation's embedding for a new observation that passed the change gate.
- **Re-derive vs re-embed:** a CPU recomputation of codes from stored fp16, vs a GPU re-encoding of documents into a new space.
- **Asymmetric scoring:** a float query scored against binary or int8 document codes.
- **MaxP aggregation:** doc score = max over its doc and passage vector scores.

### Contracts
- CT-G2-01 `EmbeddingSpace` descriptor · G2 / model registry → G3, G5, H1, H3, F5, K1, E3, E5 · immutable, content-addressed (new)
- CT-G2-02 `DocEmbedding` / `PassageEmbedding` derived-column rows · data platform → G3, F5, K1, E5 · `artifact_key = H(space_id, input_digest)`; `carry_forward_of` (new)
- CT-G2-03 encode profile on CT-016 · E3 → write pool, H1/H3, C6 path · roles query/document/passage; refuses uncertified runtimes (refines CT-016)
- CT-G2-04 `EquivalenceCertificate` · K1 harness → E3 admission, G5 publication check (new)
- CT-G2-05 `QueryEncoderConfig` · G2 → G5 manifest `models`, H1, H3 · changeable without re-embedding (refines CT-B3-02 `models`)
- CT-016 · refined: "a model version is part of derived-artifact identity" becomes "a space digest is part of the artifact key, and a runtime certificate gates encoding"

### Invariants
- INV-11 · **refinement proposed:** per-result agreement admits a recorded carry-forward whose source observation passed the change gate (D9). For X2.
- INV-4 · refined reach: every vector representation rung and query-vector caches are removable content (D12).
- INV-2 · confirmed: embedding artifact key over the rendered-input digest; GPU outputs persisted, not recomputed.
- INV-G2-a (new, proposed) · **Space closure:** every dense score in a request is computed between a query vector and document codes or vectors of the same `EmbeddingSpace` and `QuantizerProfile`, produced by certified runtimes.

### Conflicts
- G2-CF-1 · REQ-B2-08 (reuse unchanged embeddings) vs INV-11 per-result agreement (strict reading) · resolution proposed in D9; X2 to ratify.
- G2-CF-2 · `13_B2` F6 "~96% retained" vs HF table range 74.8–96.5% · resolution: model-specific; ρ gate (F6).
- G2-CF-3 · Arctic card: "−0.18%" label vs 54.3/55.6 = −2.3% · use −2.3% (F3).

### Open questions
- G2-OQ-1 · rotations (PCA/ITQ/OPQ) under HD-9 · operator q-candidate.
- G2-OQ-2 · licence policy beyond permissive OSI · operator q-candidate.
- G2-OQ-3 · migration budget and cadence · operator q-candidate.
- G2-OQ-4 · entity-card rendering for the shared space · F5.
- G2-OQ-5 · late chunking for single-token-pooled models · K1.
- G2-OQ-6 · certificate thresholds calibration · K1.

### Risks
- RK-032 · refined: retention is model-specific (F6). Likelihood depends on the D11 winner. The mitigation adds a profile revert as a re-derive (hours).
- G2-RK-1 (new) · a silent runtime numerics or pooling drift corrupts vectors (FM-2) · likelihood medium, impact high · certificates, drift monitors, quarantine by `runtime_cert_id`.
- G2-RK-2 (new) · an upstream model licence change or withdrawal · low / medium · digest mirror, licence field, challenger ready.
- RK-004 / Q-31 · unchanged; D11 measures the gap per slice.

### Design inputs
- G2-DI-1 · capacity worksheet: add the fp16 truth column (217 TB; `s3_standard_usd_gb_mo`), T0 passage headers (+2.4% embed tokens), query tokens 32 → ~52, and a migration dual-write GPU line · B2/K4.
- G2-DI-2 · G3: candidate codes are binary over the first `k_dims` (default 1024) with per-dimension thresholds; scoring is float query × code; int8 rescoring; per-`doc_key` MaxP aggregation at the shard; code width is a `QuantizerProfile` parameter, rebuildable from fp16.
- G2-DI-3 · G5: the publication check compares `QueryEncoderConfig.space_id` with every vector view; atomic per-region space switch; a rollback window ≥ 30 days.
- G2-DI-4 · E3: certificate admission at the gateway; write-pool priority fresh ≥ dual-write > backfill; burst fleet ≈ 1,100 GPUs for a 7-day re-embed.
- G2-DI-5 · H1: instruction selection from pre-encode stages only; one encode per execution; the query cache keyed by `qcfg_id`.
- G2-DI-6 · F5: entity vectors in the shared space; entity-card text in the doc-template shape.
- G2-DI-7 · K1: the D11 bake-off and per-release gates (ρ per slice, certificate, cost per doc).
