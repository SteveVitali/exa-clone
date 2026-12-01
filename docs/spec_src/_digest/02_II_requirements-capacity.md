# Digest — Part II: Requirements and capacity model

*Companion digest (ledger row O8, Q-43(d)). It restates nothing new and the full spec governs wherever the two differ. Links point at headings of the assembled full spec, `docs/exa-clone-spec.md`. Every value below is worksheet v4 · price book v2 (GCP list, us-central1), design point unless marked.*

## What this Part owns

Part II owns the budgets: the design point and its three scenarios ([§II.1](../../exa-clone-spec.md#ii1-design-point-and-scenarios)), the populations and their units ([§II.2](../../exa-clone-spec.md#ii2-populations-and-units)), the surface mix sized in retrieval executions ([§II.3](../../exa-clone-spec.md#ii3-workload-and-surface-mix)), the query taxonomy QC-01…QC-14 and the routing policy ([§II.4](../../exa-clone-spec.md#ii4-query-taxonomy-and-routing-policy)), one decision-driving capacity line per plane ([§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane)), the latency, freshness and availability targets ([§II.6](../../exa-clone-spec.md#ii6-latency-freshness-and-availability-targets)) and the cost envelope ([§II.7](../../exa-clone-spec.md#ii7-cost-envelope)). It also fixes the rule that every number comes from one generated worksheet and changes only by regeneration ([§II.8](../../exa-clone-spec.md#ii8-the-capacity-worksheet-appendix-h-and-its-regeneration)). The mechanisms belong to the plane sections it points at; §IX.1 implements the classifier and router against [§II.4](../../exa-clone-spec.md#ii4-query-taxonomy-and-routing-policy).

## Contracts

| CT | Interface (one line) | Owner | Anchor |
|---|---|---|---|
| CT-064 | the capacity worksheet: `assumptions.csv` → `capacity.py` → generated output; additive, one writer, forward-only versions | B2 | [§II.8](../../exa-clone-spec.md#ii8-the-capacity-worksheet-appendix-h-and-its-regeneration); map row in [§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398) |
| CT-372 (cited) | the price book the worksheet is pinned to (price book v2, GCP) | K4 | [§II.7](../../exa-clone-spec.md#ii7-cost-envelope); defined in [§XII.4](../../exa-clone-spec.md#xii4-cost-model) |

The query classes (QC-01…QC-14), facets and the routing table are defined here as policy, not as CT rows ([§II.4](../../exa-clone-spec.md#ii4-query-taxonomy-and-routing-policy)).

## Invariants

- **INV-23:** every capacity figure names its population and unit; populations are never ratioed against one another ([§II.2](../../exa-clone-spec.md#ii2-populations-and-units); see REQ-A7-05).
- **INV-191:** unit costs are reproducible from the worksheet version and the price book it is pinned to; it holds under worksheet v4 pinned to price book v2 ([§II.8](../../exa-clone-spec.md#ii8-the-capacity-worksheet-appendix-h-and-its-regeneration), [§III.14.1](../../exa-clone-spec.md#iii141-status-verdicts-and-v2-texts)).
- **INV-25 (exposure):** T2 node RAM fill is held by ADR-014's admission rule, with alarm at 99% and block at 100% ([§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane), [§III.14.1](../../exa-clone-spec.md#iii141-status-verdicts-and-v2-texts)).
- **INV-7:** the time facet's kinds (`window`, `recency`, `copyAge`, `asOf`, `live`) each map to their own mechanism and named clock ([§II.4](../../exa-clone-spec.md#ii4-query-taxonomy-and-routing-policy); see REQ-B4-13).
- **Measurement rule:** percentiles do not add; per-stage budgets are p50 critical-path allocations ([§II.6](../../exa-clone-spec.md#ii6-latency-freshness-and-availability-targets)). The invariant behind it is INV-176, quantiles merged and never averaged ([§III.5](../../exa-clone-spec.md#iii5-freshness-lanes)).

## Key decisions

| Decision | Alternative rejected | Basis |
|---|---|---|
| Size capacity on retrieval executions, not requests; each surface declares its internal executions | sizing on external requests | `13_B2` D1; Q-38 B6; [§II.3](../../exa-clone-spec.md#ii3-workload-and-surface-mix) |
| Quote corpus-driven costs (RAM, storage, write GPUs) and load-driven costs (read GPUs, KE CPU, LLM tokens) separately, because read GPU cost scales with load and peak, not corpus size | one blended per-document cost | `13_B2` §6; [§II.1](../../exa-clone-spec.md#ii1-design-point-and-scenarios) |
| Classes add, never subtract: every plan keeps the baseline lexical and dense generators and every hard filter | class-specific plans that drop baseline generators or constraints | `12_B4` D3; ADR-032; [§II.4](../../exa-clone-spec.md#ii4-query-taxonomy-and-routing-policy) |
| Off-the-shelf classifier cascade within the `lite` budget; an LLM stage only on the deep tiers | an LLM classifier on every request | `12_B4` D2; [§II.4](../../exa-clone-spec.md#ii4-query-taxonomy-and-routing-policy) |
| Lexical head and torso in RAM, T2 postings on NVMe; dense codes in RAM everywhere, rescoring vectors in RAM only for the head | T2 postings in RAM (the most expensive single choice) | `13_B2` D3, D4; [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane), [§II.7](../../exa-clone-spec.md#ii7-cost-envelope) |
| `product` entities out of the design-point KE hot set, served from a warm tier | keeping them in the hot set | Q-39(d); ADR-030; [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane) |
| Selective, model-capped KE extraction: at most 10% of processed docs, model ≤ 1.5×10⁹ params | extracting from every processed document | `13_B2` D9; [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane) |
| Content store on standard object storage behind an NVMe cache | not stated in this Part (see ADR-071 item 2) | `13_B2` D10; ADR-071 item 2; [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane) |
| One generated worksheet (v4: v3's GCP re-pricing regenerated by row X13 with the lines ADR-077, ADR-078 and ADR-079 dispose of); a changed number is a changed `assumptions.csv` row plus a regeneration, cited by line id; v1, v2 (AWS) and v3 are frozen | hand-edited values in notes or spec text | ADR-054; ADR-075; see REQ-X13-01; [§II.8](../../exa-clone-spec.md#ii8-the-capacity-worksheet-appendix-h-and-its-regeneration) |
| Tenant-private corpus capacity and cost stay a scenario column outside the base total until K1 or a market signal replaces the hypothetical populations; ratified at G4, which closes OQ-489 | folding the corpus lines into `H:cost_total_ex_llm` | ADR-077; Q-47(11); ADR-080 item 19; see REQ-X13-02; [§II.7](../../exa-clone-spec.md#ii7-cost-envelope) |
| `lite` gets its own content-read and fusion stages in the p50 allocation, so the per-tier content budget has a `lite` line as `auto` does | an unbudgeted content read on `lite` | ADR-078 item 10; see REQ-X10-14; [§II.6](../../exa-clone-spec.md#ii6-latency-freshness-and-availability-targets) |
| Server-side latency targets with named quantiles; published reference figures are context only | adopting the reference's published figures as targets | see REQ-A4-10 and REQ-B2-14; [§II.6](../../exa-clone-spec.md#ii6-latency-freshness-and-availability-targets) |

## Numbers

| Quantity | Value | Line id | Anchor |
|---|---|---|---|
| Served docs · tracked URLs | 1.00×10¹¹ · 2.00×10¹² | `H:served_docs` · `H:tracked_urls` | [§II.1](../../exa-clone-spec.md#ii1-design-point-and-scenarios) |
| External requests, mean · peak (peak factor 2.50) | 4,000 · 10,000 req/s | `H:ext_req_per_s` · `H:ext_peak` · `H:peak_factor` | [§II.3](../../exa-clone-spec.md#ii3-workload-and-surface-mix) |
| Retrieval executions, mean · peak | 4,460 · 11,151 exec/s | `H:exec_total` · `H:exec_peak` | [§II.3](../../exa-clone-spec.md#ii3-workload-and-surface-mix) |
| Fetch attempts | 9.94×10⁹ attempts/day | `H:attempts_per_day` | [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane) |
| Serving index: RAM · nodes | 232.0 TB · 225 nodes | `H:index_ram_all` · `H:index_nodes_all` | [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane) |
| T2 node RAM fill | 937.3 GiB, 90.0% | `H:t2_node_ram_gib` · `H:t2_node_ram_fill` | [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane) |
| GPUs: write provisioned (C0) · read provisioned | 448 · 335 | `H:write_gpus_provisioned` · `H:read_gpus_provisioned` | [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane) |
| KE hot set per replica · nodes per replica | 8.03 TB · 9 | `H:ke_hot_bytes` · `H:ke_nodes_per_replica` | [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane) |
| Shard fan-out · all shards on time | 38.7 RPCs · 67.8% | `H:fanout_per_exec` · `H:p_all_shards_on_time` | [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane) |
| `auto` p50 critical path allocated | 525 ms against 1,000 ms | `H:bud_auto_sum` · `H:slo_auto_p50` | [§II.6](../../exa-clone-spec.md#ii6-latency-freshness-and-availability-targets) |
| `lite` p50 allocated · slack (with content 8 ms and fusion 1 ms; the 3 ms slack ratified as a default by Q-47(9), PROPOSED until K2 measures it) | 197 ms · 3 ms | `H:bud_lite_sum` · `H:bud_lite_slack` · `H:bud_lite_content` · `H:bud_lite_fuse` | [§II.6](../../exa-clone-spec.md#ii6-latency-freshness-and-availability-targets) |
| Total COGS, list · committed | $14.8M · $9.18M per month | `H:cost_total_with_llm` · `H:cost_total_with_llm_committed` | [§II.7](../../exa-clone-spec.md#ii7-cost-envelope) |
| LLM tokens · their cost | 7.57×10¹¹ tokens/day · $3.23M/month | `H:llm_tokens_per_day` · `H:cost_llm_month` | [§II.7](../../exa-clone-spec.md#ii7-cost-envelope) |
| Per 1,000 external requests: infrastructure · total | $1.10 · $1.41 | `H:cost_per_1k_requests` · `H:cost_per_1k_requests_with_llm` | [§II.7](../../exa-clone-spec.md#ii7-cost-envelope) |

The largest infrastructure line is read-path GPUs (`H:cost_read_gpu` $2.71M/month), ahead of the serving-index fleet (`H:cost_index_fleet` $2.30M/month) ([§II.7](../../exa-clone-spec.md#ii7-cost-envelope)). Worksheet v4 moved the design-point infrastructure total from $11.5M to $11.6M list (`H:cost_total_ex_llm`) ([§II.8](../../exa-clone-spec.md#ii8-the-capacity-worksheet-appendix-h-and-its-regeneration)).

Scenarios outside the base ([§II.7](../../exa-clone-spec.md#ii7-cost-envelope)): the us-east4 read side sized to home (`H:scenario_secondary_home_peak_list` $2.37M list); crawl-state KV on Bigtable (`H:scenario_kv_bigtable_list` $140.9k list; Q-44(d) keeps the self-run fleet); tenant-private corpora (`H:scenario_corpus_list` $253.9k list, `H:scenario_corpus_share_of_infra` 2.2% of the base, on `H:corpus_pool_nodes_all` 22 pool nodes across both read regions).

## Build

- **Stages.** Most Part II REQs are `S0` (the worksheet, budgets, routing policy) or `stage: spec` (number-citation rules such as REQ-B2-01); a few are `S1`, `S2`, `S4` and `S5` (see REQ-B2-13 on cross-region replication).
- **Hardening hooks.** REQ-B2-09 (replica floors) and REQ-B2-10 (per-shard sub-deadlines, hedging, `PARTIAL_RESULTS`) are `S8 (simulation at S0)`: the off path and its `SimScenario` exist at S0 and are turned on at S8 ([§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane); the two-obligation rule in [§0.1.4](../../exa-clone-spec.md#014-build-stage-tags); H2's row in [§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks)).
- **Worksheet v5.** Worksheet v4 is the current output and the measured-mix regeneration is v5 (ADR-080 item 34). OQ-495 (minted by Q-47(13)) puts the non-`standard` Answer alias targets and the non-L1i lane targets on v5 lines; until then they have no `H:` id ([§II.6](../../exa-clone-spec.md#ii6-latency-freshness-and-availability-targets)).
- **Regeneration triggers** for v5 (K1's measured mix, unapplied DIs, K4's rates) are REQ-X5-12 in [§XV.11](../../exa-clone-spec.md#xv11-seams-resolved-after-convergence-x5); the KE support-index placement is now settled in v4 (ADR-079 item 13). The worksheet's own consistency checks (the KE delta budget against RAM headroom; mixes and shares summing to 1) are wired into S0-A's lints (see REQ-X13-03).

## Where to read next

[§II.1](../../exa-clone-spec.md#ii1-design-point-and-scenarios) · [§II.4](../../exa-clone-spec.md#ii4-query-taxonomy-and-routing-policy) · [§II.5](../../exa-clone-spec.md#ii5-capacity-by-plane) · [§II.7](../../exa-clone-spec.md#ii7-cost-envelope) · [§II.8](../../exa-clone-spec.md#ii8-the-capacity-worksheet-appendix-h-and-its-regeneration)
