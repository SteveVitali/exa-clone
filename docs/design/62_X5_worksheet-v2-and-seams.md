# 62_X5 — Post-convergence numbers and seams: capacity worksheet v2, the crawl-state KV, X4's X3 marks, stage labels

**Stream:** X
**Ledger rows covered:** X5 (Q-42(d))
**Researched:** 2026-11-30
**Author:** X5 row worker (Claude Opus 5.5)
**Depends on notes:** `59_X2` (§7.5, §7.10; cluster files in `docs/design/59_X2_reconciliation/`), ADR-004, ADR-007, ADR-009, ADR-010, ADR-012, ADR-014…ADR-021, ADR-025, ADR-026, ADR-030, ADR-033, ADR-036…ADR-038, ADR-041, ADR-045, ADR-054…ADR-057, ADR-063, ADR-066, ADR-071, ADR-073; `13_B2` worksheet v1 (`docs/design/capacity/`); `55_K4`; `60_X3`; `61_X4`; `46_I1`, `44_H5`, `29_F1`, `30_F2`, `23_D3`, `19_C5`, `18_C4`, `26_E3`, `48_I3`, `45_I4`, `52_K1`; `Y9` §6.8, `Y11` §6.6, `Y13` §8
**Confidence overall:** medium-high. Every v2 value is a regenerated formula over cited rows, and the script reproduces K4's $2.54M LLM figure exactly on v1 tokens. Everything stays E5 until v0 measures it, and one cross-cluster combination (X5-CR1) is this row's own call.

---

## Verdict

1. **Worksheet v2 exists and is current.** `docs/design/capacity/` now holds `assumptions.csv` (v2, 525 rows, two new columns `di_adr` and `v1_design`), `capacity.py` (v2), `capacity_output.md` (v2), the frozen `capacity_output_v1.md`, and a new disposition ledger `di_dispositions.csv`. `python3 capacity.py --check` passes. It now also fails on any unused non-display assumption.
2. **INV-191 holds.** v2 pins **worksheet v2 · price book v1** (`55_K4` §1.2, 2026-11-30) in its header. Every cost row is priced at that version, at list or at the ADR-057 portfolio (`_committed`). The v1 row "$8.25M … LLM unpriced" is superseded.
3. **Every B2-targeted DI row is dispositioned.** All 118 are covered, plus 43 hand-offs and ADR deltas:
   - applied 42 · applied in part 25 · applied as amended 6 · registered as parameters 3 · superseded 4 · not a worksheet row 3 · **unapplied 35**.
   - The unapplied ones are listed by id in the output, as ADR-054 §1 requires.
   - Three material deltas stay out because no ADR disposes of them: DI-345's search-summary row (the rest of DI-345 is applied) (≈ +720k LLM tokens/s), DI-361's Answer judge tokens (≈ +192k tokens/s) and DI-242's KV additions (≈ +12.6 TB per copy).
4. **The headline moves.**

   | Headline | v1 | v2 (list) | v2 (committed) |
   |---|---|---|---|
   | Infrastructure excluding LLM | $8.25M/month | **$9.25M/month** | **$4.65M/month** |
   | LLM tokens, D3 routing | unpriced | **$3.17M/month** | $3.17M/month |
   | Total COGS | — | **$12.4M/month** | **$7.82M/month** |

   - LLM tokens are 7.57×10¹¹/day, and LLM is 26% of list COGS.
   - K4's synthesis arithmetic ($8.68M, $2.54M, $11.2M / $6.9M) is now history.
   - **Four combinations no single ADR saw produce most of the difference from K4:**
     - the read pool is **335** GPUs, not ADR-019's 301–302, because cache 5%, the Answer alias mix, the window over-fetch and the corrected highlight load compound;
     - the write pool is **448** GPUs provisioned at C0, not ≈ 540, because ADR-025's focus windows apply in the same regeneration as ADR-019's provisioning rule;
     - the render fleet is **200** nodes at 6 s and 0.6 GiB, not 166;
     - Websets escalations are priced at **class M external**, ≈ $0.65M/month (ADR-055 §4).
5. **Crawl-state KV: the spec uses v2's 160.2 TB per copy.** That is ≈ 440 TB stored with the near-dup state at ×2 and the core at ×3, on 22 NVMe nodes.
   - `60_X3`'s 121.9 TB counts ADR-007's exact URL index only.
   - ADR-071's ≈ 159.7 TB is the same sum on the v1 base. v2 adds +0.6 TB from fetch attempts at 1.30, and the near-dup state is 40.8 TB rather than a rounded 41 TB.
   - If TiKV holds the near-dup state at Raft ×3 (X3 D8), the KV is ≈ 480 TB on 24 nodes, +$16k/month (§2.1).
6. **X4's eleven X3 marks are resolved (OQ-445 closes).**
   - X3 fully decides six of them: c, d, e, f, g and j.
   - It decides a, h and k only in part (k's deploy target is decided, its local substrate is not). It is silent on b, the build tool, and leaves the LLM providers (i) "behind one adapter".
   - **Addendum A1–A5 (§3.2), each Proposed for G2:**
     - A1: a Cargo workspace with per-language frozen lockfiles, `cargo-deny`, and a shared `sccache`; Bazel (rules_rust) is the runner-up;
     - A2: one Compose-spec file for the bought services, with the binary run natively;
     - A3: two negotiated providers behind the adapter, Anthropic as primary and OpenAI as secondary, plus the self-hosted lane;
     - A4: `.proto` files as the internal IDL;
     - A5: a model-pick rule, by bake-off under K1 gates, for the three roles X3 does not name.
7. **Stage labels.** In `60_X3` D15, "S0"–"S1" map to X4 **S0**, "S2" to **S1**, "S3" to **S2** (the gateway) plus **S3** (the runtime), and "S4" to **S8** (with S9 and S5 where named).
   - X3's "S4" is a homonym of X4's S4 (C1 extensions), which is exactly the class ADR-066 lints.
   - "S3" in X3 also means the object store. That use is not a stage label.
8. **Downstream impact.** §5 lists 32 numbers in `Y13` §8 that v2 changes. The coordinator applies them. The two-column "v1 + correction" presentation (Q-41(c); ADR-054 §7) ends, and v2 leads.

---

## 1. Worksheet v2

### 1.1 What was done (ADR-054 §1 procedure)

| Step | Done | Where |
|---|---|---|
| Keep v1 for traceability | `capacity_output.md` (v1) copied to `capacity_output_v1.md` before any edit. The v2 report reads v1's design column from it and shows "v1 design" beside every v2 value | `docs/design/capacity/capacity_output_v1.md` |
| Edit `assumptions.csv` | 247 v1 rows kept, of which 7 changed in value and 5 in description only; 8 retired (the CT-064 rename rule); 278 new rows, of which 29 are registered parameters (group `param`). The new columns are `di_adr` (the disposing DI and ADR) and `v1_design` | `assumptions.csv` |
| Order | populations → load mix → per-plane derivations → pools → LLM → migration → cost → hand-offs → budgets → sensitivity (REQ-K4-20 lever rows included) | `capacity.py` groups 1–13 |
| Unapplied deltas | every B2-targeted DI and every cluster hand-off, with its status, disposing ADR and worksheet ids. "Unapplied" means no ADR or owning cluster disposed of it | `di_dispositions.csv` → output §"DI deltas" |
| Pin (INV-191) | `worksheet_version` = 2 and `price_book_version` = 1 rows (group `meta`). The header states the pin. Price groups `price`, `commit`, `llm_price` and `list_price` come only from `55_K4` §1.2 | output header |
| `--check` | fails if the output is stale **or** if any non-display assumption is unused | `capacity.py` `main` |
| Regression | K4's LLM figure is reproduced exactly on v1 tokens (9.26×10⁶ tok/s): **$2.540M/month at $0.1044 per 10⁶**, against `55_K4` §1.3's $2.54M at $0.104. No residency multiplier is needed | run log, this row |

### 1.2 The v2 summary table (design point)

The v1 column is worksheet v1. "Beside" columns are the competing values that were in circulation (K4 = `55_K4` §1.4; X2 = the ADR's own figure). In "Reason", "compound" means v2 applies several disposed deltas together for the first time.

| Line (worksheet id) | v1 | K4 / X2 values in circulation | **v2** | Reason | DI / ADR |
|---|---|---|---|---|---|
| Fetch attempts/day (`attempts_per_day`) | 9.55×10⁹ (110,574/s) | 9.93×10⁹ at 1.30 | **9.94×10⁹ (114,997/s)** | 1.25 had an INACCESSIBLE source; 1.30 is measured (E4) | CF-207; DI-207 |
| Fetch nodes floor · provisioned | 11 · — | 15 (K4) | **11 · 15** (page attempts) | N+1 per failure domain | Y3-X5; 18_C4 N8 |
| Egress gateway incl. subresources (`egress_gateway_nodes_provisioned`) | — | "≈ 11 on top of 15, before peak and N+1" | **39** (23 subresource floor at fetch peak and `cpu_util` 0.6) | ADR-004 asked v2 to apply peak and N+1 | ADR-004 D3 |
| Render nodes provisioned · measured basis | 166 · — | 115 at 3.46 s (contingent) | **200 · 117** | provision at 6 s **with** the measured 0.6 GiB contexts (480 per node, not 576) | CF-063; ADR-004 D6 |
| Crawl-history rows (`history_rows`) | 1.41×10¹² | "rendered observations are their own population" | **1.99×10¹²** of every kind; `history_fetch_rows` 1.41×10¹² | fetch + vendor 1.41, rendered 0.165, outcome 0.41 (×10¹²) | ADR-007 D4; CF-058 |
| History bytes · growth/day | 48.9 PB · 271.5 TB/day | ≈ 60.8 PB · ≈ 338 TB/day | **60.8 PB · 337.8 TB/day** | rendered DOM 71.4 KB/render; outcome rows | ADR-007 D4 |
| Content record · store per region | 3,500 B · 350 TB | ≈ 4.3 KB (ADR-012) + units | **4,470 B · 447 TB** | 6,000 × 1.16 ÷ 3 + 1,500 + 500 + 150 (IR overhead once) | ADR-071 §2; ADR-012; ADR-037 |
| Content reads · GETs per s | 184,179 · 36,836 | — | **216,271 · 43,254** | window ×1.1; more executions | DI-332; ADR-036 §7 |
| Crawl-state KV per copy (`kv_state_bytes`) | 73.9 TB | 121.9 (ADR-007, K4, X3) · ≈ 112 (ADR-012) · ≈ 159.7 (ADR-071) | **160.2 TB** | §2.1 | ADR-071 §1 |
| KV stored · nodes | 221.7 TB · 12 | 18 (K4, X3) · ≈ 24 (ADR-071 uniform ×3) | **439.7 TB · 22** (24 if ×3 uniform) | one replication factor per sub-line | ADR-071 §1; ADR-012 §5 |
| Parse docs/s (`stage_parse_per_s`) | 88,459 | 70,602 | **70,602** | payload-bearing only | DI-243; ADR-009 |
| Processing vCPU · nodes | 2,654 · 30 | ≈ 2,118 | **2,189 · 25** | + F2 gate (≈ 35) + entity pages (≈ 36) | ADR-009; ADR-031; ADR-026 |
| Observation commits/s | 9.07×10⁴ | ≈ 9.1×10⁴ (ADR-010) | **1.28×10⁵** rows/s, every kind | ADR-007 D4's row definition | ADR-007; ADR-010 |
| Model extraction docs/day (`ke_docs_per_day`) | 7.64×10⁸ | 6.10×10⁸ (ADR-009) · 7.58×10⁸ (ADR-025) | **7.64×10⁸** (cap binds) | X5-CR1 (§2.2) | DI-244; ADR-025 §1 |
| Claim emissions/s (`stage_claim_emissions_per_s`, was `stage_claims_per_s`) | 1.00×10⁵ | ≈ 1.35×10⁵ (ADR-025) | **1.58×10⁵** (1.35×10⁵ at the 0.25 end) | markup + wrapper claims on the eligible population | ADR-021; ADR-025 §5 |
| Witness rows (`ke_witness_rows`) | — | ≈ 1.46×10¹² | **1.61×10¹²** | emissions × 30 days + first/last per claim | ADR-021 |
| KE tables | 86.7 TB | ≈ 190–256 TB | **262.8 TB** | `29_F1` §0 rows + `ke_claims_by_entity` | ADR-025 §5 |
| KE hot set per replica · nodes | 13.1 TB · 12 (60 total) | ≈ 8.1–8.3 TB · 8 (40) | **8.03 TB · 8 (40), fill 87%** | product warm; ER rows +0.48 TB; fill ≤ 90% | Q-39(d); ADR-030 |
| KE warm tier | — | 3 nodes ≈ $24.1k | **3 nodes · $24.1k** | — | ADR-030 §3 |
| Write GPUs mean, C0 (`write_gpus_continuous`) | 444 | 457 (ADR-019) | **374** (EMB 170 · EXT 177 · CLS 13 · resolve 14) | EXT on 768-token focus windows: 274 → 177 | ADR-025 §5; ADR-019 §3; ADR-073 §2 |
| Write GPUs provisioned, C0 | — | ≈ 540 (ADR-019, DI-249, K4) | **448** (222 · 195 · 17 · 14) | compound: 555 without focus windows | ADR-019 §3; ADR-025 |
| Write GPUs provisioned, C1 · C2 | — | ≈ 672 · ≈ 718 | **581 · 628** (mixed classes; D1 template labelling A100-class, not normalised) | as above | ADR-019 §3 |
| Read GPUs (`read_gpus_provisioned`) | 270 | 279 (K4) · ≈ 301–302 (ADR-019) | **335** = Q 3+3 · H 153+27 · L 93+18 · V 30+6 · archive 1+1 | compound: cache 5% and the Answer alias mix raise H; window ×1.1, `light_ml` and Contents highlights raise L | ADR-019 §2; DI-337/339/347/360 |
| Executions/s mean · peak | 4,176 · 10,439 | "+≈ 130 from the Answer alias mix" | **4,460 · 11,151** | Answer 144 → 289; cache 10% → 5% adds 140 | ADR-045 §7; ADR-033 |
| Result cache hit · TTL | 10% · 3,600 s | 5% · 600 s | **5% · 600 s** | — | DI-319/320; ADR-033 |
| Index RAM · NVMe per replica | 46.1 TB · 189.5 TB | — | **46.4 TB · 191.2 TB**; 55 shards, 275 nodes | T2 lexical meta, views, ranking features | ADR-014 §4; ADR-071 §5 |
| T2 per-node RAM tally | (232 B/doc) | 703.7 of 717 GiB (98.1%) | **703.2 GiB (98.1%)**; 6.4 GiB to the 99% alarm | — | ADR-014 §4 |
| T2 NVMe IOPS utilisation | 7.4% | ≈ 19% | **20.7%** | 250 reads per shard-query; more executions | DI-407; ADR-014 §6 |
| LLM tokens/day | 8.00×10¹¹ | ≈ 7.77×10¹¹ (Y9) | **7.57×10¹¹** | I3 cascade 1.36×10⁶; Answer alias +0.19×10⁶; monitors ×0.3 (Y9's +0.44×10⁶ for I1 included undisposed judge tokens) | ADR-054 §4; ADR-045 §7 |
| Self-hosted lane GPUs | — | 65–108 (I4) · ≈ 38–63 (ADR-054) | **45** (35 busy at util 0.8); 23 at the target cascade | sized on 1.17×10⁶ small tok/s from first principles | ADR-054 §4 |
| Synchronous token share | 0.72 | ≈ 0.79 | **0.785** (derived; I4's floor ≤ it) | — | ADR-054 §4 |
| External tokens ÷ one top tier | — | ≈ 56× (all tokens) | **45.5× mean, 114× peak** (external only) | lane tokens excluded | ADR-054 §4; 45_I4 F7 |
| LLM $/month | unpriced | $2.54M (K4) | **$3.17M** ($2.51M at the target cascade) | Websets escalations at class M ≈ $0.65M (ADR-055 §4); Answer +$47k | ADR-055 §4 |
| Infrastructure, list | $8.25M | $8.68M (K4) | **$9.25M** (incl. telemetry ceiling $181k) | read +$0.32M, write (provisioned) +$0.02M, render +$0.21M, CPU fleets +$0.14M, KV +$0.08M, history +$0.08M, replication +$0.04M, KE −$0.11M | ADR-054 §5 |
| Infrastructure, committed | — | $4.13M (B2 basis) · ≈ $4.35M | **$4.65M** | ADR-057 portfolio | ADR-057 |
| Total COGS list · committed | — | ≈ $11.2M · ≈ $6.9M | **$12.4M · $7.82M** | — | ADR-054 §5 |
| Per 10³ requests: infra list · total list · total committed | $0.785 · — · — | — · $1.07 · $0.66 | **$0.88 · $1.18 · $0.74** | — | DI-473 |
| Replication per secondary | 11.5 TB/day; $7k/month | segments ≈ 45–68 TB/day; ≈ $27–41k | **76.6 TB/day** (segments 56.8 + content 18.3 + claims 1.5) ≈ 7.1 Gbit/s; **$46.6k** | segments replace rows | ADR-015 §1; DI-448 |
| Region seed | 599 TB; 13.3 h at 100 Gbit/s | — | **693 TB; 15.4 h** | bigger content record | ADR-071 §2 |
| Re-embed triple | $1.25M (list proxy) | $0.54M · $1.08M/$1.17M · ≈ $1.37M (K4) / ≈ $1.39–1.41M (X2) | **$0.54M idle committed · $1.17M block booked ($1.08M used) · $1.42M lifecycle (247 h)** | KE blue/green ≈ $34k across 2 KE regions; surge $52k (175 node-days) | ADR-055 §3; ADR-017; ADR-071 §3–4 |
| Annual migration budget | — | ≈ $2.7–2.8M | **$2.84M** (2 × lifecycle) | — | ADR-020; ADR-071 §4 |
| Human effort | — | ≈ 296 h/day | **294 h/day** (unpriced) | — | ADR-063 |
| US standby read region (scenario) | — | ≈ $1.0M list (K2, Y11) | **$1.42M list · $0.77M committed** | includes EU-equivalent read GPUs, KE and content | ADR-056; ADR-054 §6 |
| Judge cost per incremental gate | — | ≈ $2–3 (S) | **$2.26 (S) · $76 (F)**; monthly line needs a gate cadence (none disposed) | — | ADR-054 §6; ADR-061 |
| v0 infra | $5.25k | — | **$5.90k** (+ $3.7k LLM) | ER CPU node, egress split, telemetry | — |

**T9 (CF-202)** stays "partly confirmed". The index fleet is still the largest line ($2.29M, 24.8%), and the sensitivity table's top rows are routing levers: `llm_m_share_deep` (+85%) and `websets_active`.

### 1.3 What v2 deliberately does not contain

- **Unapplied DI rows, the material ones:**
  - DI-345's `summary_frac_search` (≈ +720k tokens/s, ≈ +8% of tokens);
  - DI-361's judge tokens on `pro` and `research` (≈ +192k tokens/s);
  - DI-242's KV additions (≈ +12.6 TB per copy);
  - DI-321's hedge load (≈ +5% shard RPCs);
  - DI-235's `snapshot_qps` (≈ $62k/month of GIR read fees at 50 QPS);
  - DI-420's fp16 truth column (217 TB; ≈ $4.6k/month).

  Each needs an ADR disposition before v3.
- **The KE support index** (`29_F1` §0, 40 B per cited support, ≈ 24 TB per replica). It has no ruled placement and no price. v2 reports the bytes (`ke_support_index_bytes`) and lists the gap.
- **The CT-373 unit-cost layers.** v2 applies the LLM layer (`unit_req_*_llm`) and the per-request totals. K4's serving-variable and corpus allocation per search type (§5.3) stay K4 figures on the v1 basis until v3.
- **Placeholders** (ADR-073 §7): `plan_floor_usd`, the Websets ceilings, the empty-gate Answer row, the `max` ceiling. v2 prices the index-node surge at on-demand node list until K4 sets a surge rate. `annotator_usd_per_h` stays unpriced (ADR-063).
- **The measured mix** (CT-350). It is a v3 trigger (ADR-054 §3).

---

## 2. Reconciliations made inside v2

### 2.1 The crawl-state KV, from first principles (task 2)

Per copy, at the design point (decimal TB; `capacity_output.md` group 7):

| Sub-line | Worksheet id | Bytes per unit × population | v1 | **v2** | Replication |
|---|---|---|---|---|---|
| Exact URL-seen index | `url_index_bytes` | 24 B × 2×10¹² tracked URLs | — | **48.0** | `kv_replicas` 3 |
| Hot frontier | `frontier_hot_bytes` | 200 B × min(tracked, attempts/day × 7) | 13.4 | **13.9** (attempts at 1.30) | 3 |
| Bloom pre-filter | `bloom_bytes` | 9.59 bits × 2×10¹² | 2.4 | **2.4** | 3 |
| Feature store | `feature_store_bytes` | 64 B × (served + hot frontier) + 1 KB × hosts | 11.0 | **11.2** | 3 |
| Version index | `snapshot_index_bytes_total` | 40 B × 1.10×10¹² versions | 43.9 | **43.9** | 3 |
| **Core** | `kv_core_bytes` | | 70.7 | **119.4** | ×3 → 358.1 |
| Near-dup state: 20 tables 16.0 + projection index 3.2 + fp map 2.4 + MinHash 12.8 + cluster records 6.4 | `near_dup_state_bytes` | 408 B × 10¹¹ served | 3.2 (4 Simhash copies) | **40.8** | `dup_state_replicas` 2 → 81.6 |
| **Per copy** | `kv_state_bytes` | | **73.9** | **160.2** | **stored 439.7 TB; 22 nodes** |

- **The four figures in circulation, explained.**
  - `60_X3` (and K4's 18 nodes) carry **121.9** = 73.9 + 48: ADR-007's URL index only.
  - ADR-012's **≈ 112** = 73.9 − 3.2 + 41: the near-dup state only.
  - ADR-071's **≈ 159.7** = 73.9 + 48 + (41 − 3.2), both added on the v1 base.
  - v2's **160.2** = ADR-071's sum, plus +0.6 TB because the hot frontier and feature rows grow with 1.30 attempts per success, minus 0.2 TB because 23_D3 N-8's near-dup items sum to 40.8 TB, not 41.
- **The spec uses v2: 160.2 TB per copy, 439.7 TB stored, 22 KV nodes.** It never quotes 121.9 or ≈ 112 again (ADR-071 §1).
- **One replication factor per sub-line (ADR-071 §1).**
  - The core keeps ×3 (ADR-007 D5; X3 D8's Raft ×3).
  - The near-dup state keeps ADR-012's ×2. It is rebuildable from derived columns, and ADR-012 §5 adopted `dup_state_replicas` = 2.
  - **Switch condition:** if the X3 implementation cannot hold the near-dup tables at ×2 (for example, if they must live in TiKV's ×3 Raft groups), v3 sets `dup_state_replicas` = 3. That gives 480.5 TB stored on 24 nodes, +$16k/month at list (`kv_nodes_uniform_x3`; a sensitivity row). This is a G2 q-candidate (§Open questions 2).
- **What this does to X3 D8.**
  - FoundationDB's exclusion (tested to 100 TB) holds with more margin.
  - The self-run fleet is 22 nodes, not 18: $176k list, $92k committed.
  - The managed-KV comparison (`60_X3` N8) scales on storage, 121.9 → 160.2 TB, and the request lines are unchanged. The order of preference does not change.
- **Not included.** DI-242's ≈ 12.6 TB per copy (a primary-key index, dedup keys and head chains, `24_E1`) is outside ADR-007 D5's list of contents, so it is unapplied. If v3 admits it, the KV is ≈ 172.8 TB per copy: the core (≈ 132 TB) needs 7 nodes per copy, 21 at ×3, plus 4 near-dup nodes, so 25 nodes.

### 2.2 X5-CR1: one extraction base where two ADRs disagree

- **The pair.**
  - ADR-009 §6 (DI-244) sets `ke_docs_per_day = (discovery + refresh × claim_projection_change_fraction) × ke_extract_fraction`, which is 6.10×10⁸ at 0.70.
  - ADR-025 §1 sets `ke_docs_per_day = min(0.20 × new_or_changed, 0.10 × success)`, which is 7.58×10⁸. Its `new_or_changed` counts material changes only, and ADR-025 itself says the true eligible population is larger "by an unmeasured share".
  - ADR-071 has no rule for this pair, so applied literally the two ADRs give two values for one id.
- **Rule (Proposed; G2 ratifies), in ADR-071's style:** ADR-025's capped formula over ADR-009's eligible population.
  - `ke_eligible_per_day` = discovery + refresh × `claim_projection_change_fraction` (0.70).
  - `ke_docs_per_day` = min(0.20 × eligible, 0.10 × success).
  - ADR-025's markup and wrapper emissions use the same eligible population.
- **Result.** 7.64×10⁸ docs/day; the Q-38 ceiling binds. Across ADR-009's whole range (0.25–0.70) the value is 7.57–7.64×10⁸, so extraction GPUs move < 1%.
  - Emissions are 1.35–1.58×10⁵/s and witness rows 1.55–1.61×10¹². Both are E5, and the bytes cost ≈ 0.04%.
  - ADR-009's 6.10×10⁸ is not quoted. It mixed the Q-38 ceiling's 0.10 with the eligible population.
- **Invariant:** INV-24 (no extraction work on unchanged claim projections).
- **Failure mode:** v0 measures the claim-projection share above 0.70. The cap still binds, so cost is unchanged and only emissions grow.

---

## 3. X4's `[X3-a…k]` marks (task 3; closes OQ-445)

### 3.1 Resolution table

| Mark | X4 needs (`61_X4` §0.3) | Status | Resolution | Source |
|---|---|---|---|---|
| X3-a | languages per plane; schema IDL and code generator | **resolved** (languages, IDL); **addendum A4** (direction and generators) | Rust for services and engines, Python for the model and eval planes and the SDK, TypeScript for the render worker, SDK and MCP adapter. The CT schema is protobuf internally and OpenAPI publicly, and both are generated from or checked against one `contracts` crate (REQ-X3-06). The OpenAPI generator is pinned by X4 | `60_X3` D3, DD3, REQ-X3-06, D14 |
| X3-b | build system (hermetic, cacheable, one-version); CI runners incl. one GPU runner | **X3 silent → addendum A1** | Cargo workspace + frozen lockfiles per language + `cargo-deny` + `sccache`; CI on the repository host, with one self-hosted GPU runner on the `ref` host (HP-1) | §3.2 A1 |
| X3-c | table/storage engine; object store and local emulator | **resolved** | Lance (pinned stable storage version) on S3 through `object_store`. The local emulator is `object_store`'s local-filesystem backend; MinIO and LocalStack are archived | `60_X3` D5; §5.2 rows 1–2; F2 |
| X3-d | embedded ordered KV; coordination and its local 1- or 3-voter mode | **resolved** | RocksDB behind `CrawlStateStore` at S0–S7 (§4), TiKV from S8. etcd at 1 node through S3, 5 voters at the design point. The 3-voter local mode is three etcd members from the same Compose file (A2), used by the fencing tests | `60_X3` D7, D8, D15 |
| X3-e | lexical and vector engines | **resolved** | custom Rust crates with oracle modes; Tantivy, FAISS and DiskANN are runners-up | `60_X3` D9; §5.2 rows 10–13 |
| X3-f | job store and durable runtime | **resolved** | hand-rolled controllers over PostgreSQL ledgers; Temporal is the runner-up | `60_X3` D12, D7 |
| X3-g | browser engine and sandbox | **resolved** | Chromium via Playwright (TypeScript): one browser per sandbox, single-use contexts, service workers blocked, every request routed to the cell's gateway, no route in the namespace; chromiumoxide is the runner-up | `60_X3` D13 |
| X3-h | inference server; off-the-shelf model picks | **resolved** (engine; 3 of 6 roles named); **addendum A5** (the other 3) | vLLM for every role behind the CT-016 envelope, with a fake model server in CI. Named: Qwen3-Embedding-0.6B, the MiniLM light reranker, Qwen3-Reranker-0.6B. Extraction (≤ 1.5B), the lane small model (≈ 8B) and the statement verifier (≈ 0.4B NLI) are not named | `60_X3` D11 |
| X3-i | LLM providers behind I4's gateway | **X3 partial** ("providers sit behind one adapter") **→ addendum A3** | negotiated contracts with two providers plus the self-hosted lane | §3.2 A3 |
| X3-j | telemetry stack | **resolved** | OpenTelemetry instrumentation; Prometheus; Jaeger | `60_X3` D14; §5.2 row 27 |
| X3-k | local substrate; multi-node deploy target for S8 | **resolved** (deploy target); **addendum A2** (local substrate) | S8/S9 on Kubernetes + KEDA, AWS as the reference cloud, OpenTofu. Locally: containers for PostgreSQL and etcd (X3 D15), with the tool unspecified | `60_X3` D14, D15 |

A-X4-1 holds: X3 picks three languages, not "at most two". TypeScript is confined to three edges, so S0-A grows by one binding generator (`61_X4` §0.3). The ladder is otherwise unchanged.

### 3.2 Addendum to `60_X3` (X5; each Proposed, G2 ratifies under Q-42(e))

The criteria are X3 §0.2's: performance and cost at the design point; contract fit (gating); agent-buildability; operational cost; ecosystem and maintenance (D2 gate); and operator preference, which is a tie-breaker, with none on record.

**A1 — Build system (X3-b).**
- **Recommendation.**
  - A **Cargo workspace** builds every Rust crate, the one binary and its role flags.
  - Python uses **uv** with `uv.lock` (`--locked` in CI), and TypeScript uses **pnpm** with `--frozen-lockfile`.
  - A thin task file at the root drives the three trees.
  - **Hermetic:** `rust-toolchain.toml` pins the compiler; CI runs `cargo build --locked` and `--frozen` offline against a mirrored registry, so builds cannot re-resolve. Python and TypeScript use their frozen installs.
  - **One-version** (X4 D4/F7): `cargo-deny` with `[bans] multiple-versions = "deny"`. Its licence and source checks are X3 D2's gate in executable form.
  - **Cacheable:** `sccache`, shared, on the object store or the CI cache.
  - **CI:** the repository host's runners for the L1–L3 tiers, and **one self-hosted GPU runner** on the `ref` host for the nightly real-model and M-class jobs (HP-1).
- **Why on the criteria.**
  - Agent-buildability is highest: it is the native toolchain agents know, and `cargo check` gives inner-loop feedback (X3 DD3).
  - Operational cost is lowest: no second build graph to maintain.
  - All four tools are permissive (Apache-2.0 or dual MIT/Apache-2.0) and pass D2.
- **The gap, stated.** Cargo is not hermetic across languages or build scripts. Bazel is, through sandboxed actions and a remote cache (`61_X4` F7 reads Bazel's hermeticity definition).
- **Runner-up:** Bazel with rules_rust (Apache-2.0) and the Python and JavaScript rule sets.
- **Switch when** either fires:
  - a warm-cache CI run for a one-crate change exceeds 15 min p50 for two weeks;
  - a non-hermetic build (the same lockfiles giving different `artifact_key` outputs) recurs more than once a month after a fix.

**A2 — Local substrate (X3-k, local half).**
- **Recommendation.**
  - The one binary runs **natively** in `dev` and `ref`. This keeps the agents' edit-build-run loop short and avoids rebuilding images.
  - PostgreSQL and etcd run as **OCI containers from one Compose-spec file** per profile (`deploy/profiles/{dev,ref,ref2}`). That file can be run by Docker Compose, the reference implementation, or by Podman Compose.
  - A second service set in the same file starts the three-voter etcd for the fencing tests.
  - `sim` uses no containers.
- **Why.** X3 D15 already chooses containers for those two services, and the Compose specification is Apache-2.0 with several implementations, so it locks in no product.
- **Runner-up:** native binaries under a process supervisor, with no container runtime.
- **Switch when:** the `ref` host cannot run a container runtime, or bring-up from a clean checkout exceeds 5 min (`61_X4` §5.11 "one command").

**A3 — LLM providers (X3-i).**
- **Recommendation.**
  - **Two negotiated provider contracts behind the one adapter** (X3 D12): Anthropic as primary (classes S, M and F), OpenAI as secondary (the same classes). Add the **self-hosted lane** on vLLM for Websets Stage 1 (45 GPUs at v2; ADR-054 §4).
  - The routing weights are policy (CT-I4-6), set by K4 at each price-book version.
  - The basis stays "negotiated capacity across ≥ 2 providers plus the lane", labelled UNVERIFIED (OQ-287). v2's external load is 45.5× one top self-serve tier at the mean and 114× at peak, so self-serve tiers are not a basis.
- **Why on the criteria.**
  - *Cost:* at price book v1, class S lists the same at both ($0.10 / $0.01 / $0.50 per 10⁶), and class M has the same input and output prices ($2 / $10). Class F is half price at the primary: $4 / $20 against $8 / $40 (`55_K4` §1.2). Agent F share 0.15 makes class F ≈ $0.63M/month of v2's LLM line.
  - *Capacity:* the primary does not count cache reads toward its input-token limit (`45_I4` F7). With ≈ 60% prefix reuse on Websets and Agent, counted input falls ≈ 2.5× (`45_I4` DD6).
  - *Agent-buildability:* both offer JSON-schema structured outputs, which X3 D12 relies on.
  - *Operational cost:* two adapters, one conformance suite.
- **Runner-up:** the reverse primary, or a third provider or serverless open-weights capacity (`55_K4` F8) as overflow.
- **Switch when** any fires:
  - a price-book version makes the secondary ≥ 10% cheaper on a class carrying ≥ 5% of COGS (REQ-K4-04's threshold);
  - negotiated peak capacity at the primary covers < 60% of `provider_ratio_peak`'s requirement;
  - a residency requirement cannot be met at the primary (×1.1 residency pricing at both, `55_K4` F7).
- **Disclosure.** This note is written by a model from the primary provider. The recommendation rests only on the price-book and quota facts above, and the adapter makes it configuration (X3 D12).

**A4 — IDL direction and generators (X3-a, the open part).**
- **Recommendation.**
  - Internal CT messages are authored as **`.proto` files** in `contracts/`. Rust types are generated into the `contracts` crate with prost and tonic (already X3 picks), and the Python and TypeScript bindings come from pinned generators that pass the D2 gate (X4 D2).
  - The public API is **one OpenAPI document**, checked against the CT types by REQ-X3-06's schema-diff.
- **Why.** Agents add fields in one schema file. Generated bindings in three languages cannot drift, which is INV-18's wire compatibility. Rust-first types would need a custom exporter for two languages.
- **Runner-up:** Rust types as the source, with exported protobuf and OpenAPI.
- **Switch when:** generated Rust types block a required representation (for example zero-copy views) on > 3 CT rows.

**A5 — Model picks X3 leaves open (X3-h).**
- **The rule.** No model is named here, because no model card for these sizes was read in this program.
  - Each of the three roles is filled by **bake-off at its first work package**: extraction ≤ 1.5B at S1-B (Q-38 B8), the statement verifier ≈ 0.4B NLI at S2-B, and the lane small model ≈ 8B at S2-A/S3-C.
  - Candidates must be **off-the-shelf** (HD-9), **permissively licensed** (D2), **servable by vLLM** with structured outputs (D11), and **gated by K1** (the M-class report, `52_K1` D2).
  - A candidate from the same family as the D11 picks is preferred where a size fits the cap, because one tokenizer and family eases certificates.
- **Runner-up:** name the models now, from the plane notes' size classes.
- **Switch when:** G2 asks for named models before S0.

---

## 4. Stage labels: `60_X3` D15 and every other X3 stage reference → X4 global ids (task 4)

`61_X4` D2 makes S0–S9 the only stage ids. X3 was written in parallel and uses a five-step local ladder.

| Label in `60_X3` | Where | X3's meaning | **X4 stage id** | Note |
|---|---|---|---|---|
| "S0 vertical slice" | D15 table | one binary, PostgreSQL and etcd at 1 node, local Lance, RocksDB, oracle-mode engines | **S0** (S0-A…S0-K) | — |
| "S1 contents and highlights" | D15 table | + rerank models, highlights, one Playwright browser | **S0** (S0-F render, S0-H models, S0-J highlights) | X4's S0 already contains them; X4's S1 is Entities |
| "S2 knowledge and entities" | D15 table | + KE tables, F5 in one process, DataFusion ER | **S1** | — |
| "S3 agentic jobs" | D15 table | + I4 controllers; LLM gateway (one provider + one self-hosted model) | **S2** (S2-A, the gateway) and **S3** (S3-A, the runtime) | split across two X4 stages |
| "S4 scale-out" | D15 table; Verdict 6; D8; D9 (G1 switch); DR-6; §10 row; OQ 2 | multiple nodes per role: Kubernetes + KEDA, S3, etcd ×5, PostgreSQL per role, TiKV, Unbound | **S8** (scale-out, one region) and **S9** (design-point topology); the read region at reference scale is **S5** | **homonym:** X4's S4 is the C1 extensions |
| "S0–S3" | §5.2 row 9; D8; §10 row "v0 (S0–S3)"; §8 table | one host, RocksDB state store | **S0–S7** (every stage before S8; S5's `ref2` keeps crawl state on the home host) | TiKV enters at S8 |
| "S1" in the language switch | Verdict 1; D3 ("at the end of S1 (X4)") | the first checkpoint after the slice | **S1** (X4 Entities), as D3 already says | — |
| CT-X3-1 `entry_stage : S0 \| S1 \| S2 \| S3 \| S4` | §4 data model | stage at which a component enters | **enum S0…S9** | X3's "S4" rows become S8 |
| "S3" in `object_store`, "Lance on S3", "manifests in S3" | throughout | the object store, not a stage | — | the stage-tag lint needs an exception for the object-store name (`61_X4` D2) |

---

## 5. Downstream impact on `Y13` §8 (task 5; the coordinator applies; X5 does not edit it)

"Old" is the text as it stands. "New" is v2, design point, unless marked. For lines that presented two values, the new text gives the v2 value and drops the "beside" column (ADR-054 §7).

### 5.1 `Y13` §8

| # | Location | Old | New (v2) | Worksheet id |
|---|---|---|---|---|
| 1 | §8 preamble | "Until worksheet v2 is regenerated… v1 first, corrections beside" | v2 leads; the only corrections left are the unapplied deltas (§1.3) | ADR-054 §7 |
| 2 | §8.1 crawl-history rows | 1.41×10¹² (+ "rendered observations… own population") | 1.99×10¹² observation rows of every kind; 1.41×10¹² fetch and vendor rows | `history_rows`, `history_fetch_rows` |
| 3 | §8.1 witnesses | ≈ 1.46×10¹² | ≈ 1.61×10¹² | `ke_witness_rows` |
| 4 | §8.1 entity pages | "a new population row" | 1.5×10⁹ (inside the 10¹¹ served) | `entity_pages` |
| 5 | §8.1 executions mean / peak | 4,176 / 10,439 (+ ≈ 130) | 4,460 / 11,151 | `exec_total`, `exec_peak` |
| 6 | §8.2 Fetch | 9.55×10⁹/day = 110,574/s at 1.25; 11 nodes; K4 15; X2 9.93×10⁹ | 9.94×10⁹/day = 114,997/s at 1.30; 11 floor, 15 provisioned; egress gateway 39 incl. subresources | `attempts_per_*`, `fetch_nodes*`, `egress_gateway_nodes_provisioned` |
| 7 | §8.2 Render | 166 nodes; contingent 115 | 200 provisioned (6 s, 0.6 GiB); 117 on the measured basis | `render_nodes`, `render_nodes_measured_basis` |
| 8 | §8.2 Frontier and KV | 73.9 TB, 12 nodes; K4 18; X2 ≈ 159.7 TB, ≈ 24 nodes, 438/479 TB | 160.2 TB per copy; 439.7 TB stored; 22 nodes (24 if ×3) | `kv_*` |
| 9 | §8.2 History | 48.9 PB; $335k/month; K4 +$0.05M | 60.8 PB; 337.8 TB/day; $416k/month | `history_*`, `cost_history` |
| 10 | §8.2 Processing | 88,459 docs/s; ~10⁵ commits/s; X2 70,602/s and ≈ 9.1×10⁴ rows/s | 70,602 docs/s (91,782/s peak); 1.28×10⁵ observation rows/s, every kind; 2,189 vCPU, 25 nodes | `stage_parse_per_s`, `stage_observation_commits_per_s`, `proc_*` |
| 11 | §8.2 Content store | 3.5 KB/doc → 350 TB; 184,179 reads/s → 36,836 GETs/s | 4.47 KB/doc → 447 TB/region; 216,271 reads/s → 43,254 GETs/s; home writes ≈ 316 MB/s, ≈ 212 MB/s per read region | `content_*` |
| 12 | §8.2 Write GPUs | 444 continuous; 10,664 GPU-h/day; K4 540; X2 457 / ≈ 540 / 672 / 718 | 374 mean (8,970 GPU-h/day); 448 provisioned at C0 (EMB 222 · EXT 195 · CLS 17 · resolve 14); 581 at C1; 628 at C2 | `write_*` |
| 13 | §8.2 Read GPUs | 270; K4 279 (+$0.12M); X2 ≈ 301–302 | 335 = Q 6 · H 180 · L 111 · V 36 · archive 2; 77.3 busy | `read_gpus_*` |
| 14 | §8.2 Web-index serving | 46.1 TB RAM + 189.5 TB NVMe per replica; 230.5 TB RAM | 46.4 TB + 191.2 TB per replica; 232.0 TB RAM, 956 TB NVMe all replicas; 55 shards, 275 nodes; $2.29M | `index_*` |
| 15 | §8.2 T2 tally | ≈ 703.7 of 717 GiB (98.1%) | 703.2 of 716.8 GiB (98.1%); 6.4 GiB per node to the alarm | `t2_node_ram_*` |
| 16 | §8.2 Result cache | 10%; X2 ≈ 5% | 5% | `result_cache_hit` |
| 17 | §8.2 KE | 86.7 TB; 13.1 TB, 12 per replica, 60 nodes, $556k; K4 +$0.20–0.23M; X2 8 per replica, $370.9k, warm $24.1k | tables 262.8 TB; hot 8.03 TB, 8 per replica (87% fill), 40 nodes $370.9k; warm 3 nodes $24.1k; ER + truth + eval $48.0k | `ke_*`, `cost_ke_*` |
| 18 | §8.2 LLM tokens | 8.0×10¹¹/day unpriced; K4 $2.54M; X2 ≈ 7.77×10¹¹, lane 38–63, share ≈ 0.79, ≈ 56× | 7.57×10¹¹/day; $3.17M/month ($0.138 per 10⁶); lane 45 GPUs (23 at the target cascade); sync share 0.785; external 45.5× one top tier at the mean, 114× at peak | `llm_*`, `tok_*`, `provider_ratio_*` |
| 19 | §8.2 Regions | 11.5 TB/day ≈ 1.06 Gbit/s ≈ $7k; seeding ≈ 599 TB ≈ 13.3 h | 76.6 TB/day per secondary ≈ 7.1 Gbit/s ≈ $46.6k/month; seeding 693 TB ≈ 15.4 h | `repl_*`, `region_seed_*` |
| 20 | §8.2 Re-embed / migration | 1.36×10¹⁴ tokens, 181k GPU-h, 45 h / 15 days, ≈ $1.25M; K4 triple; X2 ≈ $1.39–1.41M, KE ≈ $17k per region, annual ≈ $2.7–2.8M | 181k GPU-h used; block 196,608 GPU-h booked; $0.54M idle committed · $1.17M booked ($1.08M used) · lifecycle $1.42M over 247 h; KE blue/green $34k over 2 KE regions; surge 175 node-days, $52k; annual budget $2.84M | `reembed_*`, `migration_*` |
| 21 | §8.2 Labels | ≈ 296 annotator-h/day | 294 h/day | `human_hours_per_day_total` |
| 22 | §8.4 Infrastructure | $8.25M; $0.785 per 10³; K4 $8.68M, $4.13M / $4.35M committed | $9.25M list; $4.65M committed; $0.88 per 10³ excluding LLM | `cost_total_ex_llm*`, `cost_per_1k_requests` |
| 23 | §8.4 LLM | unpriced; K4 $2.54M | $3.17M (Websets escalations at class M ≈ $0.65M) | `cost_llm_month` |
| 24 | §8.4 Total COGS | K4 ≈ $11.2M list / ≈ $6.9M committed; LLM 23% / 37%; "not recomputed here" | $12.4M list / $7.82M committed; LLM 26% / 41% | `cost_total_with_llm*` |
| 25 | §8.4 Per 10³ external requests | $0.785; K4 $1.07 / $0.66 | $1.18 list / $0.74 committed (with LLM) | `cost_per_1k_requests_*` |
| 26 | §8.4 Answer, LLM part of the per-tier cost | K4 $0.61 (6.5k tokens) | $0.73 per 10³ (7.7k tokens); the other layers stay K4's until v3 | `unit_req_answer_llm` |
| 27 | §8.4 Hand-offs nobody priced | Y11 §6.6 arithmetic | judge $2.26 (S) / $76 (F) per gate; frames $1.88k/month; telemetry $181k (list, in the total); adapter $0; US standby $1.42M list / $0.77M committed (scenario) | group 12 |
| 28 | §8.4 "X2 corrections no total includes" | KE −$185.4k; read 301–302 vs 279; KV 24 vs 18; tokens −3% | delete: all are inside v2 | — |
| 29 | §8.5 v0 index RAM per replica | 2.3 GB (9.5 GB NVMe) | 2.31 GB (9.56 GB NVMe) | `index_*_per_replica` (v0) |
| 30 | §8.5 v0 crawl history · design | 260 GB · 48.9 PB | 327 GB · 60.8 PB | `history_bytes` |
| 31 | §8.5 infra $/month v0 · design | $5.3k · $8.25M (v1) | $5.9k · $9.25M list | `cost_total_ex_llm` |
| 32 | §8.5 live crawl budget | 321,429 attempts/day (v0) | 334,286 attempts/day at 1.30 (G2 item I2 / OQ-441 caps it; §Open questions 6) | `attempts_per_day` (v0) |

### 5.2 *(omitted from the public edition)*

Rows 33–58: *(omitted from the public edition)*.

Unchanged on purpose: the populations (10¹¹ served, 2×10¹² tracked), the lite and auto budgets (188/200 ms, 525/1,000 ms), 62.6% all-on-time, the vector bytes (14.4 TB codes, 434 TB float32, 461 TB HNSW), 4.5 GPU-ms highlights, the bloom (2.40 TB), 13-day sweeps, the T9 verdict, and K4's per-tier unit costs (the corpus and serving layers are not recomputed).

---

## Decisions

### D1 — Worksheet v2 is the single source of capacity and cost numbers, pinned to price book v1

**Claim:** Every capacity and cost figure the spec cites comes from `capacity_output.md` v2, which records worksheet v2 and price book v1, so INV-191 holds.
**Status:** VERIFIED (generated and `--check`ed in this row)
**Evidence class:** E5 (arithmetic over cited rows)
**Evidence:** `docs/design/capacity/` (all five files); ADR-054 §1, §8; ADR-055 §1; `55_K4` §1.2
**Retrieved:** 2026-11-30T13:14:14Z (local run)
**Options considered:** (a) regenerate with every disposed delta (chosen); (b) regenerate with K-stream deltas only; (c) keep v1 plus K4's correction table.
**Why not the others:** (b) and (c) are rejected by ADR-054's alternatives: the spec would cite two versions, and INV-191 could never hold.
**Invariant:** INV-191; INV-23 (populations named; anchors never ratioed).
**Failure mode:** a plane restates a v1 or K4 number. *Mitigation:* REQ-X5-01's lint.
**Implication for the spec:** Parts II–XV cite v2 ids. Frozen notes keep their own figures as history.
**Outline delta:** EXTENDS ADR-054 — the realisation.

### D2 — Provisioned GPUs, not mean GPU-hours, price the write pool

**Claim:** v2 prices EMB, EXT, CLS and `resolve` at their provisioned counts (ADR-019 §3), not at the v1 continuous mean.
**Status:** VERIFIED
**Evidence class:** E5
**Evidence:** ADR-019 §3; `55_K4` §1.4 row 1 (K4 priced 540 provisioned)
**Retrieved:** 2026-11-30T12:40Z (file read)
**Options considered:** (a) provisioned (chosen); (b) mean GPU-hours (v1).
**Why not the others:** (b) understates the cash. The reserved tier is never lent or put on spot (ADR-019 §1).
**Invariant:** INV-6 (reserve before dispatch).
**Failure mode:** troughs (74 GPUs) are idle. *Mitigation:* they carry dual-write and deferrable work (ADR-017 §1).
**Implication for the spec:** the write-pool line is $2.25M/month list, $1.02M committed.
**Outline delta:** CONFIRMS ADR-019; CORRECTS `13_B2` D4's pricing basis.

### D3 — X5-CR1, the extraction base (§2.2)

**Claim:** `ke_docs_per_day` = min(`ke_extract_share_nc` × (discovery + refresh × `claim_projection_change_fraction`), `ke_extract_fraction` × success) = 7.64×10⁸ docs/day.
**Status:** PARTIALLY VERIFIED (formula combination is this row's; values E5)
**Evidence class:** E5
**Evidence:** ADR-009 §6; ADR-025 §1, §5; ADR-071 (method)
**Retrieved:** 2026-11-30T12:45Z (file read)
**Options considered:** (a) combine (chosen); (b) ADR-025 alone (7.58×10⁸); (c) ADR-009 alone (6.10×10⁸).
**Why not the others:** (b) ignores ADR-009's adopted population. (c) uses the ceiling fraction as a share, so the "≤ 10%" envelope is no longer literal.
**Invariant:** INV-24.
**Failure mode:** emissions are understated when the cosmetic share is measured high. The cap keeps the cost flat.
**Implication for the spec:** Part VII cites `ke_eligible_per_day` and `ke_docs_per_day`. G2 ratifies the rule.
**Outline delta:** EXTENDS ADR-071 (a sixth pair).

### D4 — The crawl-state KV value and its replication (§2.1)

**Claim:** 160.2 TB per copy, core ×3 and near-dup ×2, so 439.7 TB stored on 22 nodes.
**Status:** VERIFIED (arithmetic); the ×2 depends on the X3 implementation
**Evidence class:** E5
**Evidence:** ADR-007 D5; ADR-012 §5; ADR-071 §1; `23_D3` N-8; `60_X3` D8
**Retrieved:** 2026-11-30T12:50Z (file read)
**Options considered:** (a) per sub-line (chosen); (b) ×3 uniform (480.5 TB, 24 nodes); (c) 121.9 TB (X3).
**Why not the others:** (b) is the switch condition. (c) drops ADR-012's delta.
**Invariant:** INV-26 (exactness; filters only accelerate).
**Failure mode:** a near-dup table copy is lost. *Mitigation:* rebuild from derived columns (`23_D3` N-8).
**Implication for the spec:** Part IV and Part XIV quote 160.2 TB.
**Outline delta:** CORRECTS `60_X3` N4 and N8 (121.9 TB; 18 nodes).

### D5 — X3 addendum A1–A5 (§3.2)

**Claim:** The five recommendations close X4's remaining marks on X3's criteria.
**Status:** PARTIALLY VERIFIED (tool facts read; choices E5)
**Evidence class:** E4 (tool documentation, F1) + E5
**Evidence:** F1 below; `55_K4` §1.2; `45_I4` F7; `60_X3` D2, D3, D11–D15; `61_X4` F7, D2, D4
**Retrieved:** 2026-11-30T13:09Z–13:14Z
**Options considered:** listed per addendum item, each with a runner-up and a switch.
**Why not the others:** listed per addendum item.
**Invariant:** INV-X4-a (contract first); INV-18.
**Failure mode:** CI cannot reproduce a build. *Mitigation:* A1's switch to Bazel.
**Implication for the spec:** Part XIV gains five Proposed rows, and G2 ratifies them asynchronously (Q-26, Q-42(e)).
**Outline delta:** EXTENDS `60_X3`.

### D6 — One global stage vocabulary (§4)

**Claim:** X3's local ladder maps onto X4's S0–S9 as in §4. X3's "S4" is S8 (S9, S5).
**Status:** VERIFIED (both notes read)
**Evidence class:** E5
**Evidence:** `60_X3` D15, D8, Verdict 6; `61_X4` §5.1, §5.4, D2
**Retrieved:** 2026-11-30T13:00Z (file read)
**Options considered:** (a) relabel X3 in the spec's Parts (chosen); (b) keep X3's labels with a prefix.
**Why not the others:** (b) leaves "S4" meaning two things, which ADR-066's lint forbids.
**Invariant:** INV-X4-a (one name, one meaning).
**Failure mode:** a REQ tagged "S4" for TiKV lands in the C1 stage. *Mitigation:* `61_X4` D2's stage-tag lint.
**Implication for the spec:** Part XIV's entry stages use S0…S9.
**Outline delta:** EXTENDS `61_X4` §5.4.

## Findings

### F1 — The build and container tools A1–A2 name are permissive and provide the hermeticity, one-version and caching features claimed

**Claim:** The tools A1 and A2 rely on have the licences and features the addendum assumes.
- Cargo: `--locked` "asserts that the exact same dependencies and versions are used" and fails if the lock file would change; `--offline` "prevents Cargo from accessing the network"; `--frozen` is both.
- `cargo-deny` "detect[s] and handle[s] multiple versions of the same crate". Its `multiple-versions = "deny"` "emits an error for each crate with duplicates and fails the check". It is Apache-2.0 or MIT.
- `sccache` caches Rust compilation "on local disk or in one of several cloud storage backends" (S3, GitHub Actions and others). It is Apache-2.0.
- uv's `--locked` raises an error "if the lockfile is not up-to-date". uv is Apache-2.0 or MIT.
- pnpm's `--frozen-lockfile` "fails to install if the lockfile is out of sync". It is on by default in CI when a lockfile exists.
- rules_rust "provides rules for building Rust projects with Bazel". It is Apache-2.0.
- The Compose Specification describes multi-container applications. Docker Compose is the reference implementation and Podman Compose is another. It is Apache-2.0.

**Status:** VERIFIED (each page read; release dates not shown on the repository pages, so D2's "release within 12 months" check is left to X4's dependency gate)
**Evidence class:** E4
**Evidence:**
- `https://doc.rust-lang.org/cargo/commands/cargo-build.html`
- `https://embarkstudios.github.io/cargo-deny/checks/bans/cfg.html`
- `https://github.com/EmbarkStudios/cargo-deny`
- `https://github.com/mozilla/sccache`
- `https://docs.astral.sh/uv/concepts/projects/sync/`
- `https://github.com/astral-sh/uv`
- `https://pnpm.io/cli/install`
- `https://github.com/bazelbuild/rules_rust`
- `https://github.com/compose-spec/compose-spec`

**Retrieved:** 2026-11-30T13:09Z–13:14Z
**Implication for the spec:** A1 and A2 pass X3 D2's licence gate. X4's dependency gate still checks maintenance at pin time.
**Outline delta:** EXTENDS `60_X3` D2 (the gate applied to the build tools).

---

## Open questions

1. **X5-CR1 (§2.2).** It is a coordinator-level combination of two Proposed ADRs. *Hedge:* the value is insensitive across the range. *q-candidate:* ratify at G2 with ADR-071's five rules.
2. **Near-dup replication under the X3 KV (§2.1).** ×2 needs the near-dup tables outside TiKV's ×3 Raft groups, either as their own sorted-run store on the KV nodes or as a separate small node group. *Hedge:* v2 states both node counts (22 / 24). *q-candidate.*
3. **The headline moved by more than recited.** The difference between ADR-019's figures and v2 comes from combinations no ADR saw:
   - read 301–302 → 335;
   - write 540 → 448;
   - render 166 → 200;
   - LLM $2.54M → $3.17M.

   *Hedge:* each is reproducible from its rows, and the sensitivity table ranks them. *q-candidate:* accept v2 as the headline at G2, or ask for a targeted ADR on any line (for example whether provisioning should use the measured 3.5 s render basis now).
4. **Websets escalation pricing.** At class M external the escalation band is ≈ 21% of LLM cost at the PROPOSED cascade, and ≈ $41k at the target cascade. A self-hosted ≈ 30B lane (ADR-055 §4) would cut it ≈ 10×. *Route:* K4 and I3; RK-175.
5. **Unapplied but material deltas** (DI-345, DI-361, DI-242, DI-321, DI-235, DI-420; the KE support index). Each needs an owning ADR before v3. *Route:* the coordinator, as new §Q or ADR items.
6. **The live-crawl budget in G2 item I2** is 321,429 attempts/day, the v0 column at 1.25. v2's v0 column is 334,286/day at 1.30. *q-candidate:* restate the authorisation cap or keep 321,429 as a hard cap below the v0 envelope.
7. **The US standby scenario** is $1.42M list in v2, not ≈ $1.0M, because v2's scenario includes the read GPUs, KE and content of a full read region. ADR-056's 99.99% trade-off should be re-quoted on v2.

## Spec requirements emitted

1. **REQ-X5-01 (MUST)** Spec Parts II–XV cite worksheet v2 ids for every capacity, population and cost figure. No normative text restates a v1 or K4 figure as current. *Acceptance:* a lint over the assembled spec flags $8.25M, $8.68M, $2.54M, 270, 279, 301–302, ≈ 540 (write pool), 121.9 TB, 73.9 TB and 1.41×10¹² ("rows") outside reference-product or history contexts.
2. **REQ-X5-02 (MUST)** CI runs `python3 docs/design/capacity/capacity.py --check`. It fails on a stale output or an unused non-display assumption. *Acceptance:* a CI job that fails when an assumption is edited without regenerating.
3. **REQ-X5-03 (MUST)** `capacity_output.md` states the worksheet and price-book versions, and every cost row is priced only from the pinned price-book rows (INV-191). *Acceptance:* the header is present, and the groups `price`, `commit`, `llm_price` and `list_price` have no source other than the pinned `55_K4` §1.2 version.
4. **REQ-X5-04 (MUST)** Every changed or new assumption row carries `di_adr`, and every B2-targeted DI row appears in `di_dispositions.csv` with a status. *Acceptance:* 118 of 118 B2 DI ids present; no blank `di_adr` on rows whose `v1_design` is set.
5. **REQ-X5-05 (MUST)** The crawl-state KV is sized per sub-line (core × `kv_replicas`, near-dup × `dup_state_replicas`). Part IV quotes 160.2 TB per copy, 439.7 TB stored and 22 nodes, with 24 as the ×3 switch value. *Acceptance:* worksheet rows `kv_*`.
6. **REQ-X5-06 (MUST)** `ke_docs_per_day` follows X5-CR1. *Acceptance:* the formula row and the `claim_projection_change_fraction` sensitivity row.
7. **REQ-X5-07 (MUST)** I4's `llm_quota_interactive_floor` is configured at or below the worksheet's `llm_sync_share`. The self-hosted lane is sized from `tok_websets_small`. *Acceptance:* a config check against the worksheet at each price-book version.
8. **REQ-X5-08 (MUST)** Part XIV records X3 addendum A1–A5 as Proposed rows with runner-up and switch, ratified at G2. *Acceptance:* Part XIV has five rows citing this note.
9. **REQ-X5-09 (MUST)** CI enforces one version per dependency and frozen lockfiles: `cargo-deny` `multiple-versions = "deny"`, `cargo … --locked`, `uv … --locked`, `pnpm install --frozen-lockfile`. *Acceptance:* a PR that adds a duplicate crate version or edits a manifest without its lockfile fails.
10. **REQ-X5-10 (MUST)** Part XIV and Part XV use only X4 stage ids S0–S9, and X3's ladder is relabelled per §4. *Acceptance:* the stage-tag lint finds no "S4" meaning scale-out, and the object-store name is exempted.
11. **REQ-X5-11 (SHOULD)** The render fleet is provisioned at `render_service_s_provision` until K2 measures fleet service time. The switch to the measured basis is a v3 regeneration, not an edit. *Acceptance:* `render_nodes` and `render_nodes_measured_basis` are both reported.
12. **REQ-X5-12 (SHOULD)** v3 is triggered by any of:
    - K1's measured mix;
    - a disposition of DI-345, DI-361, DI-242, DI-321, DI-235 or DI-420;
    - a placement for the KE support index;
    - K4's surge rate or annotator rate.

    *Acceptance:* the unapplied-delta list in the output shrinks only through a regeneration.

## Register deltas

- **Sources** (all E4, docs or repositories, published undated, retrieved 2026-11-30T13:09Z–13:14Z, status read):
  - Cargo `cargo build` reference · doc · rust-lang · `https://doc.rust-lang.org/cargo/commands/cargo-build.html`
  - cargo-deny bans configuration · doc · `https://embarkstudios.github.io/cargo-deny/checks/bans/cfg.html`
  - cargo-deny repository · repo · `https://github.com/EmbarkStudios/cargo-deny`
  - sccache repository · repo · `https://github.com/mozilla/sccache`
  - uv project sync docs · doc · `https://docs.astral.sh/uv/concepts/projects/sync/`
  - uv repository · repo · `https://github.com/astral-sh/uv`
  - pnpm install CLI · doc · `https://pnpm.io/cli/install`
  - rules_rust repository · repo · `https://github.com/bazelbuild/rules_rust`
  - Compose Specification repository · repo · `https://github.com/compose-spec/compose-spec`
- **Claims:**
  - CL-X5-1 · v2 infrastructure $9.25M list / $4.65M committed; LLM $3.17M; COGS $12.4M / $7.82M at price book v1 · E5 · K4 · 2026-11-30 · VERIFIED (generated) · `capacity_output.md`
  - CL-X5-2 · crawl-state KV 160.2 TB per copy, 439.7 TB stored, 22 nodes · E5 · C1/E1 · VERIFIED (generated)
  - CL-X5-3 · read pool 335 and write pool 448 (C0) provisioned GPUs · E5 · E3 · VERIFIED (generated)
  - CL-X5-4 · K4's $2.54M LLM figure reproduces exactly on v1 tokens without the residency multiplier · E5 · K4 · VERIFIED
  - CL-X5-5 · the F1 tool facts (licences and flags) · E4 · X3 · VERIFIED
- **Glossary:**
  - **worksheet v2**: CT-064's second regeneration (ADR-054), pinned to price book v1.
  - **X5-CR1**: the extraction-base combination rule.
  - **provisioned basis**: GPUs priced at their provisioned count.
  - **egress-gateway nodes**: the page + user + subresource gateway fleet.
  - **display group**: an assumption group no formula reads (`slo`, `anchor`, `param`, `meta`, `list_price`).
  - Alias: `screen_small_params` = K4's `sh_params`.
- **Contracts:**
  - CT-064 (worksheet) v2 adds `di_dispositions.csv` and `capacity_output_v1.md`, and the CSV gains `di_adr` and `v1_design`. The retired ids are listed in `di_dispositions.csv`.
  - CT-372: the version pin is consumed by CT-064.
  - CT-X3-1: `entry_stage` enum becomes S0…S9.
- **Invariants:**
  - INV-191 → **holds** (worksheet v2 · price book v1).
  - INV-23 → holds for the worksheet (ten dated anchor rows; design rows name their anchor).
- **Conflicts:**
  - CF-X5-1 · ADR-009 vs ADR-025 on `ke_docs_per_day` · resolved by X5-CR1 (Proposed; G2).
  - CF-X5-2 · ADR-012's `dup_state_replicas` 2 vs `60_X3` D8's Raft ×3 · open (Open questions 2).
  - CF-X5-3 · `60_X3` "S4" vs `61_X4` S4 · resolved by §4.
  - CF-X5-4 · ADR-019's pool figures vs v2's compounded values · resolved by v2 (one writer).
  - CF-X5-5 · US standby ≈ $1.0M (ADR-056) vs v2's $1.42M · open (Open questions 7).
- **Open questions:**
  - **OQ-445 closed** (§3).
  - **OQ-390 closed** (v2 leads).
  - OQ-057 stays open (v3 trigger).
  - New: the six Open questions above (1–2 and 6 are q-candidates).
- **Risks:**
  - RK-X5-1 · Websets escalations at class M are ≈ 21% of LLM cost (ties to RK-175).
  - RK-X5-2 · unapplied DI-345 and DI-361 would add ≈ +10% LLM tokens.
  - RK-X5-3 · KE support index ≈ 24 TB per replica of NVMe, unplaced and unpriced (≈ 2 NVMe nodes per replica).
  - RK-X5-4 · T2 has 6.4 GiB per node to the 99% alarm (RK-209 restated).
  - RK-X5-5 · render fleet at 200 nodes until K2 measures; ≈ −$0.5M/month at the measured basis.
- **Design inputs:** the coordinator sets each DI row's disposition from `docs/design/capacity/di_dispositions.csv`.
  - **Applied by worksheet v2 (62_X5):** DI-214, 227, 237, 243, 247, 251, 252, 260, 264, 268, 270, 319, 320, 334, 337, 339, 340, 346, 355, 356, 357, 359, 360, 378, 379, 380, 407, 408, 412, 448, 464, 467, 468, 469, 470, 472, 475, 481, 482, 483, 485, 486; and the non-B2 rows DI-347 and DI-489.
  - **Applied in part:** DI-207, 208, 209, 217, 225, 234, 310, 321, 332, 344, 345, 368, 384, 385, 402, 420, 427, 436, 446, 447, 458, 465, 466, 471, 473; and DI-494.
  - **Applied as amended:** DI-244 (X5-CR1), 248, 249, 258, 266, 317.
  - **Registered as parameters:** DI-262, 271, 341.
  - **Superseded:** DI-166 (by Q-38 B6), 269, 381, 474.
  - **Not a worksheet row:** DI-172, 278, 463.
  - **Unapplied, listed in v2:** DI-167, 205, 206, 235, 236, 238, 239, 240, 241, 242, 245, 246, 259, 261, 263, 265, 267, 272, 273, 274, 275, 276, 330, 331, 333, 338, 342, 358, 361, 382, 383, 394, 409, 410, 411; and DI-484, 490, 491, 492, 493 (ADR-073 §7 placeholders).
