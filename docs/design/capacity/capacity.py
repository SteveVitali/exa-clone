#!/usr/bin/env python3
"""B2 capacity worksheet (v4) for the exa-clone spec program.

Docs tooling, not a stack decision (Q-7). Dependency-free: Python 3.8+ standard library only.

Reads `assumptions.csv` and `di_dispositions.csv` next to this file. Every parameter has a value per scenario
(v0 reference build, the prior A6 scenario, the Exa-scale design point), a unit, an evidence class, a
source and, for v2 changes, the DI ids and ADR that disposed of it. This script derives every sizing and cost
figure, runs a one-at-a-time sensitivity sweep on the design point, and writes `capacity_output.md`.

    python3 capacity.py            # write capacity_output.md and print it
    python3 capacity.py --quiet    # write only
    python3 capacity.py --check    # exit 1 if capacity_output.md is stale

v2 (ADR-054) was the single post-X2 regeneration; v3 (ADR-075, row X6) re-bases it on GCP price book v2; v4 (row
X13, the O6 regeneration) adds the capacity lines the O4/O5 review deferred and the X9-X11 hand-offs (ADR-077,
ADR-078, ADR-079) on the same price book. The frozen outputs are `capacity_output_v1.md`, `capacity_output_v2_aws.md`
and `capacity_output_v3.md`; the report reads the previous version's design-point column (v3 for v4) to show it beside
the current one. Later changes regenerate v5 the same way, never by hand.

Conventions: bytes are decimal (1 TB = 1e12 B); node RAM is given in GiB and converted; "/s" figures are means
unless the id ends in _peak; money is priced at the pinned price-book version (`price_book_version`), on-demand
list (GCP us-central1) per 730-hour month unless the id ends in _committed. Object storage, Bigtable storage and
transfer are billed per GiB (2^30 B), as GCP bills them. Derived ids are stable: plane notes and the
spec cite them (e.g. `index_ram_all`, `embed_gpu_h_day`). Retired ids are listed in di_dispositions.csv.
"""
import csv
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCEN = ("v0", "prior", "design")
LABEL = {"v0": "v0", "prior": "prior (A6)", "design": "design point"}
DAY = 86400.0
GIB = 2.0 ** 30
TIERS = ("t0", "t1", "t2")
LN2 = math.log(2.0)
DISPLAY_GROUPS = ("slo", "anchor", "param", "meta", "list_price")  # rows shown, never read as design values


# --------------------------------------------------------------------------- loading
def load_assumptions(path):
    rows, params = [], {s: {} for s in SCEN}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rid = (r.get("id") or "").strip()
            if not rid:
                continue
            rows.append(r)
            for s in SCEN:
                try:
                    params[s][rid] = float(r[s])
                except (TypeError, ValueError):
                    raise SystemExit("assumptions.csv: %s has a non-numeric %s value %r" % (rid, s, r[s]))
    return rows, params


def load_dispositions(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if (r.get("item") or "").strip()]


def load_v1_design(path):
    """Design-point column of the frozen v1 output, by derived id (strings as printed)."""
    out = {}
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                m = re.match(r"^\| `([a-z0-9_]+)` \| [^|]+ \| [^|]+ \| [^|]+ \| [^|]+ \| ([^|]+) \|", line)
                if m and m.group(1) not in out:
                    out[m.group(1)] = m.group(2).strip()
    except OSError:
        pass
    return out


# --------------------------------------------------------------------------- model helpers
def decoder_nonemb_params(x, p="emb"):
    """Non-embedding parameters of a GQA transformer block stack (Qwen3-style)."""
    h, L = x[p + "_hidden"], x[p + "_layers"]
    qw = x[p + "_heads"] * x[p + "_head_dim"]
    kvw = x[p + "_kv_heads"] * x[p + "_head_dim"]
    return L * (h * qw + 2 * h * kvw + qw * h + 3 * h * x[p + "_inter"])


def decoder_fpt(x, seq):
    """Forward FLOPs per token: 2 x non-embedding params + attention scores (QK^T and AV)."""
    qw = x["emb_heads"] * x["emb_head_dim"]
    seq = min(seq, x["emb_max_seq"])
    return 2 * x["emb_params"] + 4 * x["emb_layers"] * seq * qw


def bert_nonemb_params(x, layers=None):
    h, L = x["light_hidden"], (x["light_layers"] if layers is None else layers)
    return L * (4 * h * h + 2 * h * x["light_inter"])


def bert_fpt(x, seq, layers=None):
    L = x["light_layers"] if layers is None else layers
    return 2 * bert_nonemb_params(x, L) + 4 * L * seq * x["light_hidden"]


def tier_nodes(x, t):
    """Nodes per replica for one value tier: RAM-only tiers use RAM nodes; tiers with NVMe use NVMe nodes."""
    ram, ssd = x["ram_tier_" + t], x["ssd_tier_" + t]
    if ram <= 0 and ssd <= 0:
        return 0
    if ssd <= 0:
        return math.ceil(ram / (x["ram_node_gib"] * GIB * x["node_ram_usable"]))
    return max(math.ceil(ram / (x["ssd_node_gib"] * GIB * x["node_ram_usable"])),
               math.ceil(ssd / (x["ssd_node_tb"] * 1e12 * x["node_ssd_usable"])))


def node_attr(x, t, attr):
    kind = "ssd" if x["ssd_tier_" + t] > 0 else "ram"
    return x["%s_node_%s" % (kind, attr)]


def prefix_sum(x, prefix):
    """Sum the assumptions whose id starts with prefix (derived *_sum / *_slack ids excluded)."""
    keys = [k for k in list(dict.keys(x)) if k.startswith(prefix) and not k.endswith(("_sum", "_slack"))]
    return sum(x[k] for k in keys)


def secondary(x):
    return x["regions_read"] >= 2


def round_fd(x, n):
    """Round a positive GPU count up to a multiple of the failure domains (E3 D4 rule)."""
    fd = max(1, int(x["failure_domains"]))
    return int(math.ceil(n / fd) * fd)


def subpool(x, busy, share, floor_per_fd=1):
    """E3 D4: max(1 per failure domain, ⌈busy × peak × share ÷ headroom⌉ rounded to a multiple of the domains)."""
    if share <= 0:
        return 0
    need = math.ceil(busy * x["peak_factor"] * share / x["read_gpu_headroom"] - 1e-9)
    return max(floor_per_fd * int(x["failure_domains"]), round_fd(x, need))


def n_plus_one(x, floor_nodes):
    """Provisioned nodes: ⌈floor ÷ domains⌉ + spare, per domain (18_C4 N8)."""
    fd = max(1, int(x["failure_domains"]))
    return (math.ceil(floor_nodes / fd) + int(x["n_plus_one"])) * fd


def commit_mult(x, fleet, node):
    """Effective commitment multiplier of a fleet's portfolio on one node class (55_K4 D2; ADR-057)."""
    r3, r1, sp = x["commit_%s_r3" % fleet], x["commit_%s_r1" % fleet], x["commit_%s_spot" % fleet]
    od = 1 - r3 - r1 - sp
    if node == "gpu":
        return r3 * x["gpu_r3_mult"] + r1 * x["gpu_r1_mult"] + sp * x["gpu_spot_mult"] + od  # A3 lists a 1-year CUD (ADR-075)
    return r3 * x[node + "_r3_mult"] + r1 * x[node + "_r1_mult"] + sp * x[node + "_spot_mult"] + od


def llm_rate(x, cls, o, c, mult=1.0):
    """USD per 10⁶ tokens for one class at output share o and cache-read share c (55_K4 §5.2 item 3)."""
    return ((1 - o) * ((1 - c) * x["llm_%s_in_usd_mtok" % cls] + c * x["llm_%s_cache_usd_mtok" % cls])
            + o * x["llm_%s_out_usd_mtok" % cls]) * mult


def sh_gpu_s_per_token(x, o, c):
    """Self-hosted lane GPU-seconds per token at output share o and cache-read share c (ADR-054 §4)."""
    pin = 2 * x["screen_small_params"] / (x["gpu_peak_flops"] * x["screen_small_mfu"])
    pout = 2 * x["screen_small_params"] / (x["gpu_peak_flops"] * x["sh_mfu_out"])
    return (1 - o) * ((1 - c) + c * x["sh_cache_cost_frac"]) * pin + o * pout


# --------------------------------------------------------------------------- derived registry
DERIVED = []  # (id, group, description, unit, formula, fn)


def D(did, group, desc, unit, formula, fn):
    DERIVED.append((did, group, desc, unit, formula, fn))


# 1 Populations --------------------------------------------------------------------------------
G = "1 Populations"
D("t2_share", G, "Share of served docs in T2 (tail)", "fraction", "1 − t0_share − t1_share",
  lambda x: 1 - x["t0_share"] - x["t1_share"])
D("tokens_per_doc", G, "Model tokens per served doc", "tokens", "text_bytes_per_doc ÷ bytes_per_token",
  lambda x: x["text_bytes_per_doc"] / x["bytes_per_token"])
for _t in TIERS:
    D("served_" + _t, G, "Served docs in " + _t.upper(), "docs", "served_docs × %s_share" % _t,
      lambda x, t=_t: x["served_docs"] * x[t + "_share"])
D("entity_page_share", G, "Entity pages (view a) as a share of served docs (inside served_docs)", "fraction",
  "entity_pages ÷ served_docs", lambda x: x["entity_pages"] / x["served_docs"])
for _t in TIERS:
    D("refresh_" + _t, G, "Refresh fetches/day of " + _t.upper(), "fetches/day",
      "served_%s ÷ refresh_days_%s" % (_t, _t), lambda x, t=_t: x["served_" + t] / x["refresh_days_" + t])
D("refresh_per_day", G, "Refresh fetches/day of the served set", "fetches/day", "Σ refresh_tN",
  lambda x: sum(x["refresh_" + t] for t in TIERS))
D("success_per_day", G, "Successful fetches/day (= web documents processed/day)", "fetches/day",
  "refresh_per_day + discovery_fetch_per_day", lambda x: x["refresh_per_day"] + x["discovery_fetch_per_day"])
D("attempts_per_day", G, "Fetch attempts/day incl. errors, retries, redirect hops", "attempts/day",
  "success_per_day × attempts_per_success", lambda x: x["success_per_day"] * x["attempts_per_success"])
D("rendered_per_day", G, "Rendered fetches/day", "renders/day", "success_per_day × render_fraction",
  lambda x: x["success_per_day"] * x["render_fraction"])
D("sweep_days", G, "Days to re-fetch the whole served set once at the total success rate (refresh and discovery; A6-026)", "days",
  "served_docs ÷ success_per_day", lambda x: x["served_docs"] / x["success_per_day"])
D("daily_full_refresh_attempts_per_s", G, "Attempts/s needed to refresh every served doc daily (A6-026)",
  "attempts/s", "served_docs × attempts_per_success ÷ 86,400",
  lambda x: x["served_docs"] * x["attempts_per_success"] / DAY)
D("new_admits_per_day", G, "New docs admitted to the served set per day", "docs/day",
  "discovery_fetch_per_day × admit_rate", lambda x: x["discovery_fetch_per_day"] * x["admit_rate"])
D("changed_per_day", G, "Refreshed served docs that changed materially (re-embed)", "docs/day",
  "refresh_per_day × change_fraction", lambda x: x["refresh_per_day"] * x["change_fraction"])
D("pointer_refresh_per_day", G, "Byte-identical refreshes (pointer observations; no row version)", "refreshes/day",
  "refresh_per_day × identical_refresh_fraction", lambda x: x["refresh_per_day"] * x["identical_refresh_fraction"])
D("cosmetic_refresh_per_day", G, "Cosmetic refreshes (payload changed, not materially)", "refreshes/day",
  "refresh_per_day × (1 − identical_refresh_fraction − change_fraction)",
  lambda x: x["refresh_per_day"] * (1 - x["identical_refresh_fraction"] - x["change_fraction"]))
D("docs_embedded_per_day", G, "Docs (re-)embedded per day", "docs/day", "new_admits + changed",
  lambda x: x["new_admits_per_day"] + x["changed_per_day"])
D("obs_rows_per_day", G, "Fetch and vendor observation rows/day (successful fetches + vendor rows)", "rows/day",
  "success_per_day + vendor_rows_per_day", lambda x: x["success_per_day"] + x["vendor_rows_per_day"])
D("render_obs_rows_per_day", G, "Rendered observations/day, their own rows (INV-35; ADR-007 D4)", "rows/day",
  "= rendered_per_day", lambda x: x["rendered_per_day"])
D("outcome_rows_nopayload_per_day", G, "Payload-free outcome observations/day (CF-058; ADR-007 D4)", "rows/day",
  "attempts_per_day − success_per_day", lambda x: x["attempts_per_day"] - x["success_per_day"])
D("obs_table_rows_per_day", G, "Observation-table rows/day, every kind (ADR-007 D4)", "rows/day",
  "obs_rows + render_obs_rows + outcome_rows_nopayload",
  lambda x: x["obs_rows_per_day"] + x["render_obs_rows_per_day"] + x["outcome_rows_nopayload_per_day"])
D("payload_rows_per_day", G, "Payload-bearing static history rows/day (byte-identical refreshes stored as pointers)",
  "rows/day", "discovery + refresh_per_day × (1 − identical_refresh_fraction)",
  lambda x: x["discovery_fetch_per_day"] + x["refresh_per_day"] * (1 - x["identical_refresh_fraction"]))
D("history_fetch_rows", G, "Crawl-history fetch and vendor observation rows retained (v1's history_rows population)", "rows",
  "obs_rows_per_day × history_retention_days", lambda x: x["obs_rows_per_day"] * x["history_retention_days"])
D("history_rows", G, "Crawl-history observation rows retained, every kind (fetch, vendor, rendered, outcome)", "rows",
  "obs_table_rows_per_day × history_retention_days", lambda x: x["obs_table_rows_per_day"] * x["history_retention_days"])
D("history_payload_rows", G, "Crawl-history payload-bearing static rows retained (= Snapshot versions)", "versions",
  "payload_rows_per_day × history_retention_days + external_archive_versions",
  lambda x: x["payload_rows_per_day"] * x["history_retention_days"] + x["external_archive_versions"])
for _t in TIERS:
    D("vectors_" + _t, G, "Indexed vectors in " + _t.upper(), "vectors", "served_%s × vectors_per_doc_%s" % (_t, _t),
      lambda x, t=_t: x["served_" + t] * x["vectors_per_doc_" + t])
D("vectors_total", G, "Indexed vectors, all tiers", "vectors", "Σ vectors_tN", lambda x: sum(x["vectors_" + t] for t in TIERS))
D("postings_total", G, "Postings in the lexical index", "postings", "served_docs × unique_terms_per_doc",
  lambda x: x["served_docs"] * x["unique_terms_per_doc"])
D("frontier_hot_urls", G, "Hot frontier URLs (due within the horizon)", "URLs",
  "min(tracked_urls, attempts_per_day × frontier_hot_horizon_days)",
  lambda x: min(x["tracked_urls"], x["attempts_per_day"] * x["frontier_hot_horizon_days"]))
D("feature_rows", G, "Feature-store rows (served URLs + hot frontier URLs + hosts)", "rows",
  "served_docs + frontier_hot_urls + host_rows", lambda x: x["served_docs"] + x["frontier_hot_urls"] + x["host_rows"])
D("ke_statements", G, "KE statements: entity-side facts (renamed from ke_claims; ADR-021)", "statements",
  "entities × claims_per_entity", lambda x: x["entities"] * x["claims_per_entity"])
D("ke_claim_rows", G, "KE per-source claims (renamed from ke_evidence_rows; ADR-021)", "claims",
  "ke_statements × evidence_per_claim", lambda x: x["ke_statements"] * x["evidence_per_claim"])
D("ke_mentions", G, "KE source-scoped mentions (= memberships)", "mentions", "ke_claim_rows × mentions_per_claim",
  lambda x: x["ke_claim_rows"] * x["mentions_per_claim"])
D("ke_revisions", G, "KE entity revisions retained", "revisions",
  "entities × entity_change_fraction_day × revision_retention_days",
  lambda x: x["entities"] * x["entity_change_fraction_day"] * x["revision_retention_days"])
D("ke_eligible_per_day", G, "Extraction-eligible docs/day: new + claim-projection-changed (N2; X5-CR1)", "docs/day",
  "discovery_fetch_per_day + refresh_per_day × claim_projection_change_fraction",
  lambda x: x["discovery_fetch_per_day"] + x["refresh_per_day"] * x["claim_projection_change_fraction"])
D("new_or_changed_per_day", G, "New + materially changed docs/day (ADR-025's lower bound of N2)", "docs/day",
  "discovery_fetch_per_day + changed_per_day", lambda x: x["discovery_fetch_per_day"] + x["changed_per_day"])
D("ke_docs_per_day", G, "Docs sent to model-based claim extraction per day (ADR-025 cap)", "docs/day",
  "min(ke_extract_share_nc × ke_eligible_per_day, ke_extract_fraction × success_per_day)",
  lambda x: min(x["ke_extract_share_nc"] * x["ke_eligible_per_day"], x["ke_extract_fraction"] * x["success_per_day"]))
D("ke_claim_emissions_per_day", G, "Claim emissions/day before dedup: model + vendor + markup + wrapper (ADR-021, ADR-025)",
  "claims/day",
  "ke_docs × claims_per_doc + vendor_rows × claims_per_vendor_row + N2 × sd_entity_doc_fraction × sd_claims_per_doc + N2 × wrapper_coverage × (company + person share) × wrapper_claims_per_doc",
  lambda x: x["ke_docs_per_day"] * x["claims_per_doc"] + x["vendor_rows_per_day"] * x["claims_per_vendor_row"]
  + x["ke_eligible_per_day"] * x["sd_entity_doc_fraction"] * x["sd_claims_per_doc"]
  + x["ke_eligible_per_day"] * x["wrapper_coverage"] * (x["entity_primary_share_company"] + x["entity_primary_share_person"])
  * x["wrapper_claims_per_doc"])
D("ke_witness_rows", G, "KE witness (evidence) rows: full for evidence_full_days, then first/last per claim (ADR-021)", "rows",
  "ke_claim_emissions_per_day × evidence_full_days + 2 × ke_claim_rows",
  lambda x: x["ke_claim_emissions_per_day"] * x["evidence_full_days"] + 2 * x["ke_claim_rows"])
D("ke_hot_entities", G, "Entities in the KE hot set (C0–C2 types; product is warm, Q-39(d))", "entities",
  "entities × (1 − ke_warm_share)", lambda x: x["entities"] * (1 - x["ke_warm_share"]))
D("ke_warm_entities", G, "Entities in the KE warm tier (product)", "entities", "entities × ke_warm_share",
  lambda x: x["entities"] * x["ke_warm_share"])

# 2 Load ---------------------------------------------------------------------------------------
G = "2 Load by surface and tier"
D("ext_peak", G, "External requests/s at peak", "req/s", "ext_req_per_s × peak_factor",
  lambda x: x["ext_req_per_s"] * x["peak_factor"])
D("mix_other", G, "Share: other calls (lists, gets, keys)", "fraction", "1 − Σ mix_* (surfaces)",
  lambda x: 1 - sum(x[k] for k in x if k.startswith("mix_") and k != "mix_other"))
for _s in ("lite", "auto", "deep_lite", "deep", "answer", "contents", "find_similar", "websets", "monitors_api"):
    D("req_" + _s, G, "Requests/s: " + _s, "req/s", "ext_req_per_s × mix_" + _s,
      lambda x, s=_s: x["ext_req_per_s"] * x["mix_" + s])
D("answer_exec_per_req", G, "Retrieval executions per Answer request, alias-weighted (ADR-045 §7)", "executions",
  "Σ_alias answer_alias_mix × answer_exec", lambda x: sum(x["answer_alias_mix_" + a] * x["answer_exec_" + a]
                                                          for a in ("fast", "standard", "pro", "research")))
D("answer_tokens_mean", G, "LLM tokens per Answer request, alias-weighted (ADR-045 §7)", "tokens",
  "Σ_alias answer_alias_mix × answer_tokens", lambda x: sum(x["answer_alias_mix_" + a] * x["answer_tokens_" + a]
                                                            for a in ("fast", "standard", "pro", "research")))
D("agent_runs_per_s", G, "Agent runs started/s", "runs/s", "ext_req_per_s × mix_agent_start",
  lambda x: x["ext_req_per_s"] * x["mix_agent_start"])
D("agent_concurrent", G, "Concurrent Agent runs (Little's law; B2 capacity value)", "runs", "agent_runs_per_s × agent_duration_s",
  lambda x: x["agent_runs_per_s"] * x["agent_duration_s"])
D("agent_exec_per_s", G, "Agent retrieval executions/s (B2 capacity value)", "exec/s", "agent_runs × agent_searches_per_run",
  lambda x: x["agent_runs_per_s"] * x["agent_searches_per_run"])
D("agent_exec_per_s_i2", G, "Agent retrieval executions/s on I2's derived value (shown beside)", "exec/s",
  "agent_runs × agent_searches_per_run_i2", lambda x: x["agent_runs_per_s"] * x["agent_searches_per_run_i2"])
D("agent_llm_calls_per_s", G, "Agent LLM calls/s (B2 capacity value; I2's derived value beside)", "calls/s",
  "agent_runs × agent_llm_calls_per_run", lambda x: x["agent_runs_per_s"] * x["agent_llm_calls_per_run"])
D("agent_llm_calls_per_s_i2", G, "Agent LLM calls/s on I2's derived value", "calls/s",
  "agent_runs × agent_llm_calls_per_run_i2", lambda x: x["agent_runs_per_s"] * x["agent_llm_calls_per_run_i2"])
D("monitor_runs_per_s", G, "Monitor runs/s", "runs/s", "monitors_active ÷ (monitor_period_h × 3,600)",
  lambda x: x["monitors_active"] / (x["monitor_period_h"] * 3600))
D("monitor_llm_calls_per_s", G, "Monitor LLM calls/s (empty runs make none)", "calls/s",
  "monitor_runs × monitor_nonempty_fraction × monitor_llm_calls_per_nonempty_run",
  lambda x: x["monitor_runs_per_s"] * x["monitor_nonempty_fraction"] * x["monitor_llm_calls_per_nonempty_run"])
D("websets_candidates_per_s", G, "Websets candidates evaluated/s", "candidates/s",
  "websets_active × websets_candidates_per_s_each", lambda x: x["websets_active"] * x["websets_candidates_per_s_each"])
D("exec_lite", G, "Retrieval executions/s: lite", "exec/s", "req_lite × (1 − result_cache_hit)",
  lambda x: x["req_lite"] * (1 - x["result_cache_hit"]))
D("exec_auto", G, "Retrieval executions/s: auto", "exec/s", "req_auto × (1 − result_cache_hit)",
  lambda x: x["req_auto"] * (1 - x["result_cache_hit"]))
D("exec_answer", G, "Retrieval executions/s: Answer (alias mix)", "exec/s", "req_answer × answer_exec_per_req × (1 − result_cache_hit)",
  lambda x: x["req_answer"] * x["answer_exec_per_req"] * (1 - x["result_cache_hit"]))
D("exec_deep_lite", G, "Retrieval executions/s: deep-lite", "exec/s", "req_deep_lite × searches_deep_lite",
  lambda x: x["req_deep_lite"] * x["searches_deep_lite"])
D("exec_deep", G, "Retrieval executions/s: deep", "exec/s", "req_deep × searches_deep",
  lambda x: x["req_deep"] * x["searches_deep"])
D("exec_jobs", G, "Retrieval executions/s: Agent + Websets + Monitors", "exec/s",
  "agent_exec_per_s + websets_active × websets_searches_per_s_each + monitor_runs",
  lambda x: x["agent_exec_per_s"] + x["websets_active"] * x["websets_searches_per_s_each"] + x["monitor_runs_per_s"])
D("exec_full", G, "Executions/s with the full cascade (all but lite and Find Similar)", "exec/s",
  "exec_auto + exec_answer + exec_deep_lite + exec_deep + exec_jobs",
  lambda x: x["exec_auto"] + x["exec_answer"] + x["exec_deep_lite"] + x["exec_deep"] + x["exec_jobs"])
D("exec_total", G, "Retrieval executions/s, all surfaces", "exec/s", "exec_lite + exec_full + req_find_similar",
  lambda x: x["exec_lite"] + x["exec_full"] + x["req_find_similar"])
D("exec_peak", G, "Retrieval executions/s at peak", "exec/s", "exec_total × peak_factor",
  lambda x: x["exec_total"] * x["peak_factor"])
D("contents_urls_per_s", G, "Contents URLs/s", "URLs/s", "req_contents × contents_urls_per_req",
  lambda x: x["req_contents"] * x["contents_urls_per_req"])
D("live_fetch_per_s", G, "User-triggered live fetches/s (user-fetch identity)", "fetches/s",
  "contents_urls × (1 − contents_cache_hit) + (req_auto + req_deep_lite + req_deep) × live_search_fraction × live_results_per_search",
  lambda x: x["contents_urls_per_s"] * (1 - x["contents_cache_hit"])
  + (x["req_auto"] + x["req_deep_lite"] + x["req_deep"]) * x["live_search_fraction"] * x["live_results_per_search"])
D("live_fetch_concurrency_peak", G, "Concurrent live fetches at peak (Little's law)", "fetches",
  "live_fetch_per_s × peak_factor × live_fetch_latency_s",
  lambda x: x["live_fetch_per_s"] * x["peak_factor"] * x["live_fetch_latency_s"])
D("ke_qps_total", G, "KE queries/s incl. Resolve calls (ADR-030)", "queries/s", "ke_qps + ke_resolve_qps",
  lambda x: x["ke_qps"] + x["ke_resolve_qps"])
D("ke_qps_peak", G, "KE queries/s at peak", "queries/s", "ke_qps_total × peak_factor", lambda x: x["ke_qps_total"] * x["peak_factor"])
D("lite_content_reads_per_s", G, "lite light-rerank window content reads/s, cache-only (inside content_reads_per_s; ADR-078 item 10)", "reads/s",
  "exec_lite × cands_light_lite × fuse_window_factor", lambda x: x["exec_lite"] * x["cands_light_lite"] * x["fuse_window_factor"])
D("qc09_exec_per_s", G, "QC-09 (code) retrieval executions/s (A-I5-3; DI-394)", "exec/s", "exec_total × qc09_share",
  lambda x: x["exec_total"] * x["qc09_share"])
D("qc09_exec_peak", G, "QC-09 retrieval executions/s at peak", "exec/s", "exec_peak × qc09_share",
  lambda x: x["exec_peak"] * x["qc09_share"])

# 3 Acquisition --------------------------------------------------------------------------------
G = "3 Acquisition"
D("attempts_per_s", G, "Fetch attempts/s", "attempts/s", "attempts_per_day ÷ 86,400", lambda x: x["attempts_per_day"] / DAY)
D("attempts_per_s_peak", G, "Fetch attempts/s at peak", "attempts/s", "attempts_per_s × fetch_peak_factor",
  lambda x: x["attempts_per_s"] * x["fetch_peak_factor"])
D("success_per_s", G, "Successful fetches/s", "fetches/s", "success_per_day ÷ 86,400", lambda x: x["success_per_day"] / DAY)
D("robots_fetch_per_s", G, "Robots fetches/s (inside the discovery budget; ADR-006)", "fetches/s", "robots_fetch_per_day ÷ 86,400",
  lambda x: x["robots_fetch_per_day"] / DAY)
D("robots_share_of_attempts", G, "Robots share of fetch attempts", "fraction", "robots_fetch_per_day ÷ attempts_per_day",
  lambda x: x["robots_fetch_per_day"] / x["attempts_per_day"])
D("active_hosts_min", G, "Lower bound on concurrently active hosts", "hosts", "attempts_per_s ÷ per_host_max_rate",
  lambda x: x["attempts_per_s"] / x["per_host_max_rate"])
D("fetch_concurrency_peak", G, "Open fetch connections at peak (Little's law)", "connections",
  "(attempts_per_s_peak + live_fetch_per_s × peak_factor) × fetch_latency_s",
  lambda x: (x["attempts_per_s_peak"] + x["live_fetch_per_s"] * x["peak_factor"]) * x["fetch_latency_s"])
D("fetch_nodes", G, "Fetch-fleet nodes, page and user attempts (B2 floor; CPU or connection bound)", "nodes",
  "max(⌈peak attempts × fetch_cpu_ms ÷ 1000 ÷ (cpu_node_vcpu × cpu_util)⌉, ⌈fetch_concurrency_peak ÷ fetch_conns_per_node⌉)",
  lambda x: max(math.ceil((x["attempts_per_s_peak"] + x["live_fetch_per_s"] * x["peak_factor"]) * x["fetch_cpu_ms"] / 1000
                          / (x["cpu_node_vcpu"] * x["cpu_util"])),
                math.ceil(x["fetch_concurrency_peak"] / x["fetch_conns_per_node"])))
D("fetch_nodes_provisioned", G, "Fetch-fleet nodes provisioned over fetch_nodes (page and user attempts, no subresources; N+1 per failure domain; a CPU floor, not the crawl-cell count)", "nodes",
  "(⌈fetch_nodes ÷ failure_domains⌉ + n_plus_one) × failure_domains", lambda x: n_plus_one(x, x["fetch_nodes"]))
D("render_per_s", G, "Renders/s", "renders/s", "rendered_per_day ÷ 86,400", lambda x: x["rendered_per_day"] / DAY)
D("subresource_attempts_per_s", G, "Gateway subresource attempts/s (ADR-004 D3)", "attempts/s",
  "render_per_s × subresource_attempts_per_render", lambda x: x["render_per_s"] * x["subresource_attempts_per_render"])
D("gateway_subresource_nodes", G, "Egress-gateway nodes for subresources (floor, at fetch peak)", "nodes",
  "⌈subresource_attempts_per_s × fetch_peak_factor × subresource_cpu_ms ÷ 1000 ÷ (cpu_node_vcpu × cpu_util)⌉",
  lambda x: math.ceil(x["subresource_attempts_per_s"] * x["fetch_peak_factor"] * x["subresource_cpu_ms"] / 1000
                      / (x["cpu_node_vcpu"] * x["cpu_util"])))
D("egress_gateway_nodes_provisioned", G, "Egress-gateway nodes provisioned for page, user and subresource attempts (N+1)", "nodes",
  "(⌈(fetch_nodes + gateway_subresource_nodes) ÷ failure_domains⌉ + n_plus_one) × failure_domains",
  lambda x: n_plus_one(x, x["fetch_nodes"] + x["gateway_subresource_nodes"]))
D("render_ctx_per_node", G, "Browser contexts per render node", "contexts/node",
  "min(cpu_node_gib × render_node_mem_usable ÷ render_ctx_mem_gib, cpu_node_vcpu ÷ render_ctx_vcpu)",
  lambda x: min(x["cpu_node_gib"] * x["render_node_mem_usable"] / x["render_ctx_mem_gib"],
                x["cpu_node_vcpu"] / x["render_ctx_vcpu"]))
D("render_concurrency", G, "Concurrent renders at the provisioning service time (Little's law, mean)", "contexts",
  "render_per_s × render_service_s_provision", lambda x: x["render_per_s"] * x["render_service_s_provision"])
D("render_concurrency_peak", G, "Concurrent renders provisioned", "contexts", "render_concurrency × render_burst_factor",
  lambda x: x["render_concurrency"] * x["render_burst_factor"])
D("render_nodes", G, "Render-fleet nodes provisioned (at render_service_s_provision until K2 measures)", "nodes",
  "⌈render_concurrency_peak ÷ render_ctx_per_node⌉", lambda x: math.ceil(x["render_concurrency_peak"] / x["render_ctx_per_node"]))
D("render_nodes_measured_basis", G, "Render-fleet nodes on the measured planning basis (render_service_s)", "nodes",
  "⌈render_per_s × render_service_s × render_burst_factor ÷ render_ctx_per_node⌉",
  lambda x: math.ceil(x["render_per_s"] * x["render_service_s"] * x["render_burst_factor"] / x["render_ctx_per_node"]))
D("fetch_bytes_per_s", G, "Inbound fetch bytes/s", "bytes/s",
  "success_per_s × html_transfer_bytes + render_per_s × render_extra_bytes × (1 − render_subresource_cache_hit)",
  lambda x: x["success_per_s"] * x["html_transfer_bytes"]
  + x["render_per_s"] * x["render_extra_bytes"] * (1 - x["render_subresource_cache_hit"]))
D("fetch_gbps", G, "Inbound fetch bandwidth, mean", "Gbit/s", "fetch_bytes_per_s × 8 ÷ 10⁹",
  lambda x: x["fetch_bytes_per_s"] * 8 / 1e9)
D("fetch_gbps_peak", G, "Inbound fetch bandwidth, peak", "Gbit/s", "fetch_gbps × fetch_peak_factor",
  lambda x: x["fetch_gbps"] * x["fetch_peak_factor"])
D("fetch_bytes_per_day", G, "Inbound fetch bytes/day", "bytes", "fetch_bytes_per_s × 86,400", lambda x: x["fetch_bytes_per_s"] * DAY)
# crawl cells: one cell per egress-gateway node (ADR-078 item 1; 70_X10 D1, D2)
D("crawl_cells_provisioned", G, "Crawl cells provisioned (one node and one egress gateway each)", "cells",
  "= egress_gateway_nodes_provisioned", lambda x: x["egress_gateway_nodes_provisioned"])
D("crawl_cells_active", G, "Crawl cells active (provisioned less the N+1 spares)", "cells",
  "crawl_cells_provisioned − n_plus_one × failure_domains",
  lambda x: x["crawl_cells_provisioned"] - x["n_plus_one"] * x["failure_domains"])
D("vbuckets_per_cell", G, "Crawl-state vbuckets owned per active cell", "vbuckets", "crawl_vbuckets ÷ crawl_cells_active",
  lambda x: x["crawl_vbuckets"] / x["crawl_cells_active"])
D("cell_gateway_cpu_util_peak", G, "Gateway CPU utilisation per active cell at peak (page, user and subresource attempts)", "fraction",
  "((attempts_per_s_peak + live_fetch_per_s × peak_factor) × fetch_cpu_ms + subresource_attempts_per_s × fetch_peak_factor × subresource_cpu_ms) ÷ 1000 ÷ (crawl_cells_active × cpu_node_vcpu)",
  lambda x: ((x["attempts_per_s_peak"] + x["live_fetch_per_s"] * x["peak_factor"]) * x["fetch_cpu_ms"]
             + x["subresource_attempts_per_s"] * x["fetch_peak_factor"] * x["subresource_cpu_ms"]) / 1000
  / (x["crawl_cells_active"] * x["cpu_node_vcpu"]))
D("cell_loss_deferred_attempts", G, "Attempts deferred by one cell's loss during the handover quiet period", "attempts",
  "attempts_per_s ÷ crawl_cells_active × handover_quiet_s",
  lambda x: x["attempts_per_s"] / x["crawl_cells_active"] * x["handover_quiet_s"])
D("cell_spool_bytes", G, "Fetch spool per cell at peak bandwidth", "bytes", "fetch_gbps_peak × 10⁹ ÷ 8 ÷ crawl_cells_active × cell_spool_s",
  lambda x: x["fetch_gbps_peak"] * 1e9 / 8 / x["crawl_cells_active"] * x["cell_spool_s"])
D("user_conn_reserve_per_cell", G, "Connection slots reserved for the user class per cell (ADR-078 item 2)", "slots",
  "⌈user_conn_reserve_factor × live_fetch_concurrency_peak ÷ crawl_cells_active⌉",
  lambda x: math.ceil(x["user_conn_reserve_factor"] * x["live_fetch_concurrency_peak"] / x["crawl_cells_active"]))
D("template_shape_rows", G, "TemplateShapeIndex rows (URL shapes per host template; ADR-078 item 3)", "rows",
  "host_templates × template_shapes_per_host", lambda x: x["host_templates"] * x["template_shapes_per_host"])
D("template_shape_bytes", G, "TemplateShapeIndex bytes", "bytes", "template_shape_rows × template_shape_row_bytes",
  lambda x: x["template_shape_rows"] * x["template_shape_row_bytes"])
D("frontier_hot_bytes", G, "Hot frontier bytes (A6-019 template)", "bytes", "frontier_hot_urls × frontier_hot_bytes_per_url",
  lambda x: x["frontier_hot_urls"] * x["frontier_hot_bytes_per_url"])
D("frontier_all_hot_bytes", G, "Frontier bytes if every tracked URL were hot (A6-019, re-based)", "bytes",
  "tracked_urls × frontier_hot_bytes_per_url", lambda x: x["tracked_urls"] * x["frontier_hot_bytes_per_url"])
D("frontier_cold_bytes", G, "Cold frontier bytes (object storage)", "bytes", "tracked_urls × frontier_cold_bytes_per_url",
  lambda x: x["tracked_urls"] * x["frontier_cold_bytes_per_url"])
D("bloom_bytes", G, "URL seen-set Bloom filter (pre-filter only)", "bytes", "tracked_urls × (−ln bloom_fpr ÷ (ln 2)²) ÷ 8",
  lambda x: x["tracked_urls"] * (-math.log(x["bloom_fpr"]) / LN2 ** 2) / 8)
D("url_index_bytes", G, "Exact URL-seen key index (ADR-007 D5)", "bytes", "tracked_urls × url_index_bytes_per_url",
  lambda x: x["tracked_urls"] * x["url_index_bytes_per_url"])

# 4 Ingest -------------------------------------------------------------------------------------
G = "4 Ingest throughput per stage"
D("stage_observation_commits_per_s", G, "Observation-table row commits/s, every kind", "rows/s", "obs_table_rows_per_day ÷ 86,400",
  lambda x: x["obs_table_rows_per_day"] / DAY)
D("stage_parse_per_s", G, "Parse + extract + classify, docs/s (payload-bearing; DI-243)", "docs/s", "payload_rows_per_day ÷ 86,400",
  lambda x: x["payload_rows_per_day"] / DAY)
D("cosmetic_records_per_s", G, "FC-1 cosmetic records routed through F2's block gate", "records/s", "cosmetic_refresh_per_day ÷ 86,400",
  lambda x: x["cosmetic_refresh_per_day"] / DAY)
D("entity_render_vcpu", G, "Entity-page render + parse vCPU (ADR-026 §11)", "vCPU", "entity_page_render_rate × entity_render_cpu_ms ÷ 1000",
  lambda x: x["entity_page_render_rate"] * x["entity_render_cpu_ms"] / 1000)
D("proc_vcpu", G, "Processing vCPUs busy (mean)", "vCPU",
  "stage_parse × (parse_cpu_ms + d2_cpu_ms + select_cpu_ms) ÷ 1000 + cosmetic_records × f2_gate_cpu_ms ÷ 1000 + entity_render_vcpu",
  lambda x: x["stage_parse_per_s"] * (x["parse_cpu_ms"] + x["d2_cpu_ms"] + x["select_cpu_ms"]) / 1000
  + x["cosmetic_records_per_s"] * x["f2_gate_cpu_ms"] / 1000 + x["entity_render_vcpu"])
D("proc_nodes", G, "Processing-fleet nodes", "nodes", "⌈proc_vcpu × fetch_peak_factor ÷ (cpu_node_vcpu × cpu_util)⌉",
  lambda x: math.ceil(x["proc_vcpu"] * x["fetch_peak_factor"] / (x["cpu_node_vcpu"] * x["cpu_util"])))
D("stage_embed_docs_per_s", G, "Embedding, docs/s", "docs/s", "docs_embedded_per_day ÷ 86,400",
  lambda x: x["docs_embedded_per_day"] / DAY)
for _t in TIERS:
    D("embed_tokens_" + _t, G, "Embedding tokens/day, " + _t.upper(), "tokens/day",
      "(refresh_%s × change_fraction + new_admits × %s_share) × tokens_per_doc × %s_embed_passes" % (_t, _t, _t),
      lambda x, t=_t: (x["refresh_" + t] * x["change_fraction"] + x["new_admits_per_day"] * x[t + "_share"])
      * x["tokens_per_doc"] * x[t + "_embed_passes"])
D("embed_tokens_per_day", G, "Embedding tokens/day", "tokens/day", "Σ embed_tokens_tN",
  lambda x: sum(x["embed_tokens_" + t] for t in TIERS))
D("stage_embed_tokens_per_s", G, "Embedding, tokens/s", "tokens/s", "embed_tokens_per_day ÷ 86,400",
  lambda x: x["embed_tokens_per_day"] / DAY)
D("stage_ke_extract_per_s", G, "Model-based claim extraction, docs/s", "docs/s", "ke_docs_per_day ÷ 86,400",
  lambda x: x["ke_docs_per_day"] / DAY)
D("stage_claim_emissions_per_s", G, "Claim emissions/s (renamed from stage_claims_per_s; ADR-021)", "claims/s",
  "ke_claim_emissions_per_day ÷ 86,400", lambda x: x["ke_claim_emissions_per_day"] / DAY)
D("ke_claim_versions_per_s", G, "Claim-lifecycle mutations/s", "claims/s", "stage_claim_emissions_per_s × claim_change_fraction",
  lambda x: x["stage_claim_emissions_per_s"] * x["claim_change_fraction"])
D("stage_index_upserts_per_s", G, "Serving-index document upserts/s: new + changed + lexical re-inserts (ADR-015)", "docs/s",
  "stage_embed_docs_per_s + cosmetic_records_per_s × lex_gate_reinsert_share",
  lambda x: x["stage_embed_docs_per_s"] + x["cosmetic_records_per_s"] * x["lex_gate_reinsert_share"])
D("stage_scalar_touch_per_s", G, "Scalar touches/s: pointer refreshes (tier and score changes not counted; ADR-009)", "docs/s",
  "pointer_refresh_per_day ÷ 86,400", lambda x: x["pointer_refresh_per_day"] / DAY)
D("stage_docobs_overlay_per_s", G, "doc→obs overlay moves/s: cosmetic refreshes with unchanged view keys (ADR-009)", "docs/s",
  "cosmetic_records_per_s × (1 − lex_gate_reinsert_share)",
  lambda x: x["cosmetic_records_per_s"] * (1 - x["lex_gate_reinsert_share"]))
D("fc1_upserts_per_s", G, "FC-1 upserts/s (bound; ADR-031 §2)", "records/s", "= stage_parse_per_s", lambda x: x["stage_parse_per_s"])
D("fc1_reobserve_per_s", G, "FC-1 re-observe records/s (consumed by F2; ADR-031 §2)", "records/s", "pointer_refresh_per_day ÷ 86,400",
  lambda x: x["pointer_refresh_per_day"] / DAY)
# near-duplicate lookups (ADR-078 item 11; 70_X10 D5; 23_D3 N-4, N-7)
D("near_dup_lookups_per_s", G, "Near-duplicate lookups/s: one per new or materially changed doc", "lookups/s",
  "new_or_changed_per_day ÷ 86,400", lambda x: x["new_or_changed_per_day"] / DAY)
D("near_dup_lookups_peak", G, "Near-duplicate lookups/s at peak", "lookups/s", "near_dup_lookups_per_s × fetch_peak_factor",
  lambda x: x["near_dup_lookups_per_s"] * x["fetch_peak_factor"])
D("near_dup_probes_peak", G, "Near-duplicate table probes/s at peak (every Simhash table)", "probes/s",
  "near_dup_lookups_peak × simhash_tables", lambda x: x["near_dup_lookups_peak"] * x["simhash_tables"])
D("near_dup_iops_share", G, "Near-duplicate probes at peak as a share of one storage-dense node's read IOPS", "fraction",
  "near_dup_probes_peak ÷ dense_node_iops", lambda x: x["near_dup_probes_peak"] / x["dense_node_iops"])
D("near_dup_table_inserts_per_s", G, "Near-duplicate table entries written/s (admitted or materially changed docs)", "entries/s",
  "(new_admits_per_day + changed_per_day) × simhash_tables ÷ 86,400",
  lambda x: (x["new_admits_per_day"] + x["changed_per_day"]) * x["simhash_tables"] / DAY)
# ER structural decisions and the KE delta log (ADR-079 item 15; 71_X11 D10)
D("er_structural_per_s", G, "ER structural decisions/s: merges + splits + unmerges (hypothetical rates)", "decisions/s",
  "(er_merges_per_day + er_splits_per_day + er_unmerges_per_day) ÷ 86,400",
  lambda x: (x["er_merges_per_day"] + x["er_splits_per_day"] + x["er_unmerges_per_day"]) / DAY)
D("er_stmt_versions_per_s", G, "Statement versions rebuilt/s by ER structural decisions", "versions/s",
  "er_structural_per_s × er_stmt_versions_per_structural",
  lambda x: x["er_structural_per_s"] * x["er_stmt_versions_per_structural"])
D("er_stmt_version_share", G, "ER rebuilds as a share of claim-lifecycle mutations", "fraction",
  "er_stmt_versions_per_s ÷ ke_claim_versions_per_s",
  lambda x: x["er_stmt_versions_per_s"] / x["ke_claim_versions_per_s"] if x["ke_claim_versions_per_s"] else 0.0)
D("ke_delta_versions_per_s", G, "KE delta-log versions/s (statement and projection versions per claim mutation)", "versions/s",
  "ke_claim_versions_per_s × ke_delta_per_claim_version",
  lambda x: x["ke_claim_versions_per_s"] * x["ke_delta_per_claim_version"])

# 5 GPU ----------------------------------------------------------------------------------------
G = "5 GPU work and pools"
D("emb_params", G, "Embedding/heavy-reranker non-embedding params (from config.json)", "params",
  "layers × (h·q + 2h·kv + q·h + 3h·inter)", lambda x: decoder_nonemb_params(x))
D("emb_fpt_doc", G, "Embedding FLOPs per token at doc length", "FLOP/token",
  "2 × emb_params + 4 × layers × min(tokens_per_doc, max_seq) × heads × head_dim",
  lambda x: decoder_fpt(x, x["tokens_per_doc"]))
D("embed_gpu_h_day", G, "Embedding GPU-hours/day (write path)", "GPU-h/day",
  "embed_tokens_per_day × emb_fpt_doc ÷ (gpu_peak_flops × mfu_write) ÷ 3,600",
  lambda x: x["embed_tokens_per_day"] * x["emb_fpt_doc"] / (x["gpu_peak_flops"] * x["mfu_write"]) / 3600)
D("ke_tokens_per_extract", G, "Model tokens per extracted doc (focus + uncached prefix + output)", "tokens",
  "ke_focus_tokens + ke_prompt_prefix_tokens × (1 − ke_prefix_cache_hit) + ke_output_tokens",
  lambda x: x["ke_focus_tokens"] + x["ke_prompt_prefix_tokens"] * (1 - x["ke_prefix_cache_hit"]) + x["ke_output_tokens"])
D("ke_gpu_h_day", G, "Claim-extraction GPU-hours/day (write path; focus windows)", "GPU-h/day",
  "ke_docs_per_day × 2 × ke_extract_params × ke_tokens_per_extract ÷ (gpu_peak_flops × mfu_extract) ÷ 3,600",
  lambda x: x["ke_docs_per_day"] * 2 * x["ke_extract_params"] * x["ke_tokens_per_extract"]
  / (x["gpu_peak_flops"] * x["mfu_extract"]) / 3600)
D("write_emb_mean", G, "Write pool EMB (embed), mean GPUs", "GPUs", "embed_gpu_h_day ÷ 24", lambda x: x["embed_gpu_h_day"] / 24)
D("write_ext_mean", G, "Write pool EXT (extract), mean GPUs", "GPUs", "ke_gpu_h_day ÷ 24", lambda x: x["ke_gpu_h_day"] / 24)
D("write_cls_mean", G, "Write pool CLS (fresh-path classifiers), mean GPUs", "GPUs", "stage_parse_per_s × cls_gpu_s_per_doc",
  lambda x: x["stage_parse_per_s"] * x["cls_gpu_s_per_doc"])
D("write_resolve_mean", G, "Write pool `resolve` (ER verifier; ADR-073 §2), mean GPUs", "GPUs", "er_items_per_s × er_verify_gpu_s_per_item",
  lambda x: x["er_items_per_s"] * x["er_verify_gpu_s_per_item"])


def _prov(x, mean, factor):
    v = mean * x[factor]
    return math.ceil(v - 1e-9) if x["subpool_split"] >= 1 else v


D("write_emb_provisioned", G, "EMB provisioned", "GPUs", "⌈write_emb_mean × write_factor_embed⌉", lambda x: _prov(x, x["write_emb_mean"], "write_factor_embed"))
D("write_ext_provisioned", G, "EXT provisioned", "GPUs", "⌈write_ext_mean × write_factor_extract⌉", lambda x: _prov(x, x["write_ext_mean"], "write_factor_extract"))
D("write_cls_provisioned", G, "CLS provisioned", "GPUs", "⌈write_cls_mean × write_factor_classify⌉", lambda x: _prov(x, x["write_cls_mean"], "write_factor_classify"))
D("write_resolve_provisioned", G, "`resolve` provisioned", "GPUs", "⌈write_resolve_mean × write_factor_resolve⌉",
  lambda x: _prov(x, x["write_resolve_mean"], "write_factor_resolve"))
D("write_gpus_continuous", G, "Write-path GPUs, mean, C0 (EMB + EXT + CLS + resolve)", "GPUs", "Σ write_*_mean",
  lambda x: x["write_emb_mean"] + x["write_ext_mean"] + x["write_cls_mean"] + x["write_resolve_mean"])
D("write_gpus_provisioned", G, "Write-path GPUs provisioned, C0 (ADR-019 §3)", "GPUs", "Σ write_*_provisioned",
  lambda x: x["write_emb_provisioned"] + x["write_ext_provisioned"] + x["write_cls_provisioned"] + x["write_resolve_provisioned"])
D("write_c1_extra_provisioned", G, "C1 additions: D2 format + D3 selection (H100) and D1 template labelling (A100-class, at mean)", "GPUs",
  "⌈parse × d2_fmt × 1.3⌉ + ⌈parse × d3_select × 1.3⌉ + parse × d1_template_a100",
  lambda x: _prov(x, x["stage_parse_per_s"] * x["d2_fmt_gpu_s_per_doc"], "write_factor_classify")
  + _prov(x, x["stage_parse_per_s"] * x["d3_select_gpu_s_per_doc"], "write_factor_classify")
  + x["stage_parse_per_s"] * x["d1_template_gpu_s_per_doc_a100"])
D("write_c2_extra_provisioned", G, "C2 addition: D1 PDF VLM OCR (OQ-103 default)", "GPUs", "⌈parse × d1_pdf_vlm × write_factor_extract⌉",
  lambda x: _prov(x, x["stage_parse_per_s"] * x["d1_pdf_vlm_gpu_s_per_doc"], "write_factor_extract"))
D("write_gpus_provisioned_c1", G, "Write-path GPUs provisioned through C1 (mixed hardware classes)", "GPUs",
  "write_gpus_provisioned + write_c1_extra_provisioned", lambda x: x["write_gpus_provisioned"] + x["write_c1_extra_provisioned"])
D("write_gpus_provisioned_c2", G, "Write-path GPUs provisioned through C2 (mixed hardware classes)", "GPUs",
  "write_gpus_provisioned_c1 + write_c2_extra_provisioned", lambda x: x["write_gpus_provisioned_c1"] + x["write_c2_extra_provisioned"])
D("write_gpu_h_day", G, "Write-path GPU-hours/day used (C0 mean)", "GPU-h/day", "write_gpus_continuous × 24",
  lambda x: x["write_gpus_continuous"] * 24)
D("write_troughs_gpus", G, "Write-pool troughs (provisioned − mean) that carry dual-write and deferrable work", "GPUs",
  "write_gpus_provisioned − write_gpus_continuous", lambda x: x["write_gpus_provisioned"] - x["write_gpus_continuous"])
D("light_params", G, "Light cross-encoder non-embedding params", "params", "layers × (4h² + 2h·inter)", lambda x: bert_nonemb_params(x))
D("light_fpt", G, "Light model FLOPs per token at tokens_light_pair", "FLOP/token", "2 × light_params + 4 × layers × seq × h",
  lambda x: bert_fpt(x, x["tokens_light_pair"]))
D("light_ml_fpt", G, "Multilingual light model FLOPs per token at tokens_light_pair (DI-339)", "FLOP/token",
  "bert_fpt(tokens_light_pair, light_ml_layers)", lambda x: bert_fpt(x, x["tokens_light_pair"], x["light_ml_layers"]))
D("heavy_fpt", G, "Heavy reranker FLOPs per token at tokens_heavy_pair", "FLOP/token", "decoder_fpt(tokens_heavy_pair)",
  lambda x: decoder_fpt(x, x["tokens_heavy_pair"]))
D("qemb_fpt", G, "Query-encoder FLOPs per token", "FLOP/token", "decoder_fpt(query_tokens)", lambda x: decoder_fpt(x, x["query_tokens"]))
D("light_pairs_per_s", G, "Light-rerank pairs/s (window over-fetch; DI-332)", "pairs/s",
  "(exec_lite × cands_light_lite + exec_full × cands_light_auto) × fuse_window_factor",
  lambda x: (x["exec_lite"] * x["cands_light_lite"] + x["exec_full"] * x["cands_light_auto"]) * x["fuse_window_factor"])
D("heavy_pairs_per_s", G, "Heavy-rerank pairs/s (deep tiers pool-then-rerank; DI-337)", "pairs/s",
  "(exec_auto + exec_answer + exec_jobs) × cands_heavy_auto + req_deep_lite × deep_rounds_lite × deep_pool_heavy + req_deep × deep_rounds × deep_pool_heavy",
  lambda x: (x["exec_auto"] + x["exec_answer"] + x["exec_jobs"]) * x["cands_heavy_auto"]
  + x["req_deep_lite"] * x["deep_rounds_lite"] * x["deep_pool_heavy"] + x["req_deep"] * x["deep_rounds"] * x["deep_pool_heavy"])
D("highlight_requests_per_s", G, "Requests/s with highlights", "req/s",
  "Σ surface requests × (1 − cache hit where cached) × highlight_frac",
  lambda x: (x["req_lite"] * x["highlight_frac_lite"] + x["req_auto"] * x["highlight_frac_auto"]
             + x["req_answer"] * x["highlight_frac_answer"]) * (1 - x["result_cache_hit"])
  + (x["req_deep_lite"] + x["req_deep"]) * x["highlight_frac_deep"])
D("highlight_tokens_per_s", G, "Highlight-scoring pair positions/s (windows × 256; incl. Contents; DI-347 basis)", "tokens/s",
  "(highlight_requests × results_per_search + contents_urls × contents_highlight_frac) × hl_windows_per_doc × tokens_light_pair",
  lambda x: (x["highlight_requests_per_s"] * x["results_per_search"] + x["contents_urls_per_s"] * x["contents_highlight_frac"])
  * x["hl_windows_per_doc"] * x["tokens_light_pair"])
D("synth_calls_per_s", G, "Synthesis calls/s checked by the statement verifier", "calls/s",
  "req_answer × (1 + synth_repair_rate) + req_auto × schema_fraction_auto + req_deep_lite + req_deep + monitor_runs × monitor_nonempty_fraction",
  lambda x: x["req_answer"] * (1 + x["synth_repair_rate"]) + x["req_auto"] * x["schema_fraction_auto"] + x["req_deep_lite"]
  + x["req_deep"] + x["monitor_runs_per_s"] * x["monitor_nonempty_fraction"])
D("verify_nli_pairs_per_s", G, "Statement–evidence pair checks/s (46_I1 §1.3)", "pairs/s", "synth_calls_per_s × verify_nli_pairs_per_call",
  lambda x: x["synth_calls_per_s"] * x["verify_nli_pairs_per_call"])
D("read_busy_q", G, "Busy GPUs, Q (query encode)", "GPUs", "exec_total × query_tokens × qemb_fpt ÷ (gpu_peak_flops × read_mfu_heavy)",
  lambda x: x["exec_total"] * x["query_tokens"] * x["qemb_fpt"] / (x["gpu_peak_flops"] * x["read_mfu_heavy"]))
D("read_busy_h", G, "Busy GPUs, H (heavy rerank)", "GPUs", "heavy_pairs × tokens_heavy_pair × heavy_fpt ÷ (gpu_peak_flops × read_mfu_heavy)",
  lambda x: x["heavy_pairs_per_s"] * x["tokens_heavy_pair"] * x["heavy_fpt"] / (x["gpu_peak_flops"] * x["read_mfu_heavy"]))
D("read_busy_l", G, "Busy GPUs, L (light rerank incl. light_ml share, and highlights)", "GPUs",
  "(light_pairs × tokens_light_pair × (light_fpt + light_ml_share × (light_ml_fpt − light_fpt)) + highlight_tokens × light_fpt) ÷ (gpu_peak_flops × read_mfu_light)",
  lambda x: (x["light_pairs_per_s"] * x["tokens_light_pair"] * (x["light_fpt"] + x["light_ml_share"] * (x["light_ml_fpt"] - x["light_fpt"]))
             + x["highlight_tokens_per_s"] * x["light_fpt"]) / (x["gpu_peak_flops"] * x["read_mfu_light"]))
D("read_busy_v", G, "Busy GPUs, V (statement verifier)", "GPUs",
  "verify_nli_pairs × verify_nli_pair_tokens × 2 × verify_nli_params ÷ (gpu_peak_flops × verify_nli_mfu)",
  lambda x: x["verify_nli_pairs_per_s"] * x["verify_nli_pair_tokens"] * 2 * x["verify_nli_params"]
  / (x["gpu_peak_flops"] * x["verify_nli_mfu"]))
D("read_gpus_avg", G, "Read-path GPUs busy (mean)", "GPUs", "Σ read_busy_*",
  lambda x: x["read_busy_q"] + x["read_busy_h"] + x["read_busy_l"] + x["read_busy_v"])


def _read_region(x, share, gpu_min):
    if share <= 0:
        return 0
    if x["subpool_split"] < 1:
        return max(gpu_min, math.ceil(x["read_gpus_avg"] * x["peak_factor"] * share / x["read_gpu_headroom"] - 1e-9))
    pools = sum(subpool(x, x["read_busy_" + p], share) for p in ("q", "h", "l", "v"))
    return max(gpu_min, pools + x["archive_gpus_per_region"])


for _p, _n in (("q", "Q"), ("h", "H"), ("l", "L"), ("v", "V")):
    D("read_gpus_%s_primary" % _p, G, "Read sub-pool %s, primary region" % _n, "GPUs", "E3 D4 rule (× peak × share ÷ headroom, multiple of domains)",
      lambda x, p=_p: subpool(x, x["read_busy_" + p], x["region_share_primary"]) if x["subpool_split"] >= 1 else 0)
    D("read_gpus_%s_secondary" % _p, G, "Read sub-pool %s, secondary region" % _n, "GPUs", "as primary with (1 − share), if regions_read ≥ 2",
      lambda x, p=_p: subpool(x, x["read_busy_" + p], 1 - x["region_share_primary"]) if (x["subpool_split"] >= 1 and secondary(x)) else 0)
D("read_gpus_primary", G, "Read-path GPUs provisioned, primary region (sub-pools + archive)", "GPUs",
  "max(gpu_min_primary, Σ sub-pools + archive_gpus_per_region); v0: one shared device",
  lambda x: _read_region(x, x["region_share_primary"], x["gpu_min_primary"]))
D("read_gpus_secondary", G, "Read-path GPUs provisioned, secondary region", "GPUs", "as primary with (1 − share), if regions_read ≥ 2",
  lambda x: _read_region(x, 1 - x["region_share_primary"], x["gpu_min_secondary"]) if secondary(x) else 0)
D("read_gpus_provisioned", G, "Read-path GPUs provisioned, all regions", "GPUs", "primary + secondary",
  lambda x: x["read_gpus_primary"] + x["read_gpus_secondary"])
D("read_gpu_s_per_full_exec", G, "GPU-seconds per auto execution (light + heavy, excl. highlights)", "GPU-s",
  "(cands_light_auto × fuse_window_factor × tokens_light_pair × light_fpt ÷ mfu_light + cands_heavy_auto × tokens_heavy_pair × heavy_fpt ÷ mfu_heavy) ÷ gpu_peak_flops",
  lambda x: (x["cands_light_auto"] * x["fuse_window_factor"] * x["tokens_light_pair"] * x["light_fpt"] / x["read_mfu_light"]
             + x["cands_heavy_auto"] * x["tokens_heavy_pair"] * x["heavy_fpt"] / x["read_mfu_heavy"]) / x["gpu_peak_flops"])
D("gpu_h_day_total", G, "GPU-hours/day, write (used) + provisioned read", "GPU-h/day", "write_gpu_h_day + read_gpus_provisioned × 24",
  lambda x: x["write_gpu_h_day"] + x["read_gpus_provisioned"] * 24)
# KE catch-up drain and re-extraction admission (ADR-079 items 9-10; 71_X11 D6)
D("ke_drain_days_per_outage_day", G, "Core-type backlog drain days per F2 outage day (reserve + lent long-tail share)", "days/day",
  "extract_core_share ÷ (extract_backfill_reserve + extract_longtail_share)",
  lambda x: x["extract_core_share"] / (x["extract_backfill_reserve"] + x["extract_longtail_share"]))
D("ke_drain_days_per_outage_day_reserve", G, "Core-type backlog drain days per outage day on the reserve alone (rejected)", "days/day",
  "extract_core_share ÷ extract_backfill_reserve", lambda x: x["extract_core_share"] / x["extract_backfill_reserve"])
D("ke_model_extracted_docs", G, "Model-extracted population P, upper bound (F2 measures)", "docs", "served_docs × ke_extract_fraction",
  lambda x: x["served_docs"] * x["ke_extract_fraction"])
D("ke_full_reextract_days_reserve", G, "Full re-extraction of P on the reserve", "days",
  "ke_model_extracted_docs ÷ (extract_backfill_reserve × ke_docs_per_day)",
  lambda x: x["ke_model_extracted_docs"] / (x["extract_backfill_reserve"] * x["ke_docs_per_day"]))
D("ke_full_reextract_days_campaign", G, "Full re-extraction of P as a declared campaign (reserve + long-tail share)", "days",
  "ke_model_extracted_docs ÷ ((extract_backfill_reserve + extract_longtail_share) × ke_docs_per_day)",
  lambda x: x["ke_model_extracted_docs"] / ((x["extract_backfill_reserve"] + x["extract_longtail_share"]) * x["ke_docs_per_day"]))
D("ke_full_reextract_days_cap", G, "Full re-extraction of P on the whole extraction cap", "days", "ke_model_extracted_docs ÷ ke_docs_per_day",
  lambda x: x["ke_model_extracted_docs"] / x["ke_docs_per_day"])
D("ke_reextract_scope_max_docs", G, "Largest extractor-change scope admitted without a campaign (drains on the reserve)", "docs",
  "extract_backfill_reserve × ke_docs_per_day × ke_reextract_drain_max_days",
  lambda x: x["extract_backfill_reserve"] * x["ke_docs_per_day"] * x["ke_reextract_drain_max_days"])
D("ke_drain_cpu_vcpu_h_per_outage_day", G, "CPU-extractor drain per outage day, upper bound (the whole D-stage CPU per doc)", "vCPU-h",
  "ke_eligible_per_day × (proc_vcpu ÷ stage_parse_per_s) ÷ 3,600",
  lambda x: x["ke_eligible_per_day"] * (x["proc_vcpu"] / x["stage_parse_per_s"]) / 3600 if x["stage_parse_per_s"] else 0.0)
D("ke_drain_cpu_usd_per_outage_day", G, "CPU-extractor drain cost per outage day on CPU Spot, upper bound", "USD",
  "ke_drain_cpu_vcpu_h_per_outage_day × cpu_node_usd_h ÷ cpu_node_vcpu × cpu_spot_mult",
  lambda x: x["ke_drain_cpu_vcpu_h_per_outage_day"] * x["cpu_node_usd_h"] / x["cpu_node_vcpu"] * x["cpu_spot_mult"])
# QC-09 heavy example rerank: the rejected alternative, in read-GPU units (DI-394; 49_I5 §1.3; 70_X10 D14)
D("qc09_heavy_rerank_gpu_ms", G, "Rejected alternative: heavy rerank of QC-09 examples, GPU-ms per execution", "ms",
  "qc09_rerank_pairs × tokens_heavy_pair × heavy_fpt ÷ (gpu_peak_flops × read_mfu_heavy) × 1000",
  lambda x: x["qc09_rerank_pairs"] * x["tokens_heavy_pair"] * x["heavy_fpt"] / (x["gpu_peak_flops"] * x["read_mfu_heavy"]) * 1000)
D("qc09_heavy_rerank_gpus_busy_peak", G, "Rejected alternative: busy GPUs at QC-09 peak", "GPUs",
  "qc09_exec_peak × qc09_heavy_rerank_gpu_ms ÷ 1000", lambda x: x["qc09_exec_peak"] * x["qc09_heavy_rerank_gpu_ms"] / 1000)
D("qc09_heavy_rerank_gpus_provisioned", G, "Rejected alternative: GPUs provisioned by the E3 D4 sub-pool rule, both regions", "GPUs",
  "subpool(qc09_exec_per_s × gpu_ms ÷ 1000, region_share_primary) + subpool(…, 1 − share) if regions_read ≥ 2",
  lambda x: subpool(x, x["qc09_exec_per_s"] * x["qc09_heavy_rerank_gpu_ms"] / 1000, x["region_share_primary"])
  + (subpool(x, x["qc09_exec_per_s"] * x["qc09_heavy_rerank_gpu_ms"] / 1000, 1 - x["region_share_primary"]) if secondary(x) else 0))

# 6 Serving indexes ----------------------------------------------------------------------------
G = "6 Serving indexes (per tier, per replica)"
for _t in TIERS:
    D("lex_bytes_" + _t, G, "Lexical bytes per doc, " + _t.upper(), "bytes/doc",
      "unique_terms × bytes_per_posting × lex_dict_overhead + positions_%s × tokens_per_doc × position_bytes_per_token" % _t,
      lambda x, t=_t: x["unique_terms_per_doc"] * x["bytes_per_posting"] * x["lex_dict_overhead"]
      + x["positions_" + t] * x["tokens_per_doc"] * x["position_bytes_per_token"])
    D("code_bytes_" + _t, G, "Candidate-code bytes per doc (RAM), " + _t.upper(), "bytes/doc",
      "vectors_per_doc_%s × (code_bits ÷ 8 + vec_overhead_bytes)" % _t,
      lambda x, t=_t: x["vectors_per_doc_" + t] * (x["code_bits"] / 8 + x["vec_overhead_bytes"]))
    D("rescore_bytes_" + _t, G, "Rescoring-vector bytes per doc, " + _t.upper(), "bytes/doc",
      "vectors_per_doc_%s × rescore_dims × rescore_bytes_per_dim" % _t,
      lambda x, t=_t: x["vectors_per_doc_" + t] * x["rescore_dims"] * x["rescore_bytes_per_dim"])
    D("ram_per_doc_" + _t, G, "RAM bytes per doc, " + _t.upper(), "bytes/doc",
      "metadata + code + lex × lex_ram + rescore × rescore_ram + views × view_ram + features × feature_ram + lex_ram_meta",
      lambda x, t=_t: x["metadata_ram_bytes"] + x["code_bytes_" + t] + x["lex_bytes_" + t] * x["lex_ram_" + t]
      + x["rescore_bytes_" + t] * x["rescore_ram_" + t] + x["meta_view_bytes_per_doc"] * x["meta_view_ram_" + t]
      + x["rank_feature_bytes_per_doc"] * x["rank_feature_ram_" + t] + x.get("lex_ram_meta_" + t, 0.0))
    D("ssd_per_doc_" + _t, G, "NVMe bytes per doc, " + _t.upper(), "bytes/doc",
      "lex × (1 − lex_ram) + rescore × (1 − rescore_ram) + views × (1 − view_ram) + features × (1 − feature_ram)",
      lambda x, t=_t: x["lex_bytes_" + t] * (1 - x["lex_ram_" + t]) + x["rescore_bytes_" + t] * (1 - x["rescore_ram_" + t])
      + x["meta_view_bytes_per_doc"] * (1 - x["meta_view_ram_" + t]) + x["rank_feature_bytes_per_doc"] * (1 - x["rank_feature_ram_" + t]))
    D("ram_tier_" + _t, G, "RAM per replica, " + _t.upper(), "bytes", "served_%s × ram_per_doc_%s" % (_t, _t),
      lambda x, t=_t: x["served_" + t] * x["ram_per_doc_" + t])
    D("ssd_tier_" + _t, G, "NVMe per replica, " + _t.upper(), "bytes", "served_%s × ssd_per_doc_%s" % (_t, _t),
      lambda x, t=_t: x["served_" + t] * x["ssd_per_doc_" + t])
    D("nodes_" + _t, G, "Shards (= nodes) per replica, " + _t.upper(), "nodes",
      "RAM tier: ⌈ram ÷ (ram_node × usable)⌉; NVMe tier: max(⌈ram ÷ ssd_node RAM⌉, ⌈ssd ÷ ssd_node NVMe⌉)",
      lambda x, t=_t: tier_nodes(x, t))
    D("cpu_ms_shard_vec_" + _t, G, "Vector + filter share of cpu_ms_shard (by subtraction), " + _t.upper(), "ms",
      "cpu_ms_shard_%s − cpu_ms_shard_lex_%s" % (_t, _t), lambda x, t=_t: x["cpu_ms_shard_" + t] - x["cpu_ms_shard_lex_" + t])
    D("shard_capacity_" + _t, G, "Shard-queries/s one node sustains, " + _t.upper(), "shard-q/s",
      "node_vcpu × shard_cpu_util × 1000 ÷ cpu_ms_shard_%s" % _t,
      lambda x, t=_t: node_attr(x, t, "vcpu") * x["shard_cpu_util"] * 1000 / x["cpu_ms_shard_" + t])
    D("replicas_primary_" + _t, G, "Replicas in the primary region, " + _t.upper(), "replicas",
      "max(min_replicas_primary, ⌈exec_peak × region_share_primary × tier_touch_%s ÷ shard_capacity_%s⌉)" % (_t, _t),
      lambda x, t=_t: max(x["min_replicas_primary"], math.ceil(x["exec_peak"] * x["region_share_primary"]
                                                                * x["tier_touch_" + t] / x["shard_capacity_" + t])))
    D("replicas_secondary_" + _t, G, "Replicas in a secondary region, " + _t.upper(), "replicas",
      "max(min_replicas_secondary, ⌈exec_peak × (1 − share) × touch ÷ capacity⌉) if regions_read ≥ 2",
      lambda x, t=_t: max(x["min_replicas_secondary"], math.ceil(x["exec_peak"] * (1 - x["region_share_primary"])
                                                                  * x["tier_touch_" + t] / x["shard_capacity_" + t]))
      if secondary(x) else 0)
    D("nodes_all_" + _t, G, "Nodes, all replicas and regions, " + _t.upper(), "nodes",
      "nodes_%s × (replicas_primary_%s + replicas_secondary_%s)" % (_t, _t, _t),
      lambda x, t=_t: x["nodes_" + t] * (x["replicas_primary_" + t] + x["replicas_secondary_" + t]))
    D("ssd_iops_util_" + _t, G, "NVMe IOPS utilisation per node at primary peak, " + _t.upper(), "fraction",
      "(exec_peak × share × touch ÷ replicas_primary) × (rescore_reads × (1 − rescore_ram) + lex_ssd_reads × (1 − lex_ram)) ÷ ssd_node_iops",
      lambda x, t=_t: (x["exec_peak"] * x["region_share_primary"] * x["tier_touch_" + t] / x["replicas_primary_" + t])
      * (x["rescore_reads_per_shard_query"] * (1 - x["rescore_ram_" + t])
         + x["lex_ssd_reads_per_shard_query"] * (1 - x["lex_ram_" + t])) / x["ssd_node_iops"]
      if x["ssd_tier_" + t] > 0 else 0.0)
D("t2_node_ram_gib", G, "T2 per-node RAM tally inside usable RAM (ADR-014 §4; one shard per node)", "GiB",
  "served_t2 ÷ nodes_t2 × ram_per_doc_t2 ÷ GiB + t2_filter_cache_gb_per_node × 10⁹ ÷ GiB",
  lambda x: (x["served_t2"] / x["nodes_t2"] * x["ram_per_doc_t2"] + x["t2_filter_cache_gb_per_node"] * 1e9) / GIB if x["nodes_t2"] else 0.0)
D("t2_node_ram_usable_gib", G, "T2 node usable RAM", "GiB", "ssd_node_gib × node_ram_usable", lambda x: x["ssd_node_gib"] * x["node_ram_usable"])
D("t2_node_ram_fill", G, "T2 usable-RAM fill (alarm at t2_ram_alarm_fill; block at 100%)", "fraction",
  "t2_node_ram_gib ÷ t2_node_ram_usable_gib", lambda x: x["t2_node_ram_gib"] / x["t2_node_ram_usable_gib"])
D("t2_alarm_headroom_gib", G, "T2 headroom to the alarm, per node", "GiB", "t2_ram_alarm_fill × usable − tally",
  lambda x: x["t2_ram_alarm_fill"] * x["t2_node_ram_usable_gib"] - x["t2_node_ram_gib"])
D("t0_space_bytes_per_doc", G, "T0 space bytes per doc in the structural-release headroom check (DI-482)", "bytes/doc",
  "code_bytes_t0 + rescore_bytes_t0", lambda x: x["code_bytes_t0"] + x["rescore_bytes_t0"])
D("index_ram_per_replica", G, "Serving-index RAM per full replica", "bytes", "Σ ram_tier_tN",
  lambda x: sum(x["ram_tier_" + t] for t in TIERS))
D("index_ssd_per_replica", G, "Serving-index NVMe per full replica", "bytes", "Σ ssd_tier_tN",
  lambda x: sum(x["ssd_tier_" + t] for t in TIERS))
D("index_ram_all", G, "Serving-index RAM, all replicas and regions", "bytes",
  "Σ_tier ram_tier_tN × (replicas_primary_tN + replicas_secondary_tN)",
  lambda x: sum(x["ram_tier_" + t] * (x["replicas_primary_" + t] + x["replicas_secondary_" + t]) for t in TIERS))
D("index_ssd_all", G, "Serving-index NVMe, all replicas and regions", "bytes",
  "Σ_tier ssd_tier_tN × (replicas_primary_tN + replicas_secondary_tN)",
  lambda x: sum(x["ssd_tier_" + t] * (x["replicas_primary_" + t] + x["replicas_secondary_" + t]) for t in TIERS))
D("index_nodes_all", G, "Serving-index nodes, all tiers, replicas and regions", "nodes", "Σ nodes_all_tN",
  lambda x: sum(x["nodes_all_" + t] for t in TIERS))
D("fanout_per_exec", G, "Shard RPCs per retrieval execution (one replica)", "shards", "Σ nodes_tN × tier_touch_tN",
  lambda x: sum(x["nodes_" + t] * x["tier_touch_" + t] for t in TIERS))
D("shard_rpcs_peak", G, "Shard RPCs/s at peak, all regions", "RPC/s", "exec_peak × fanout_per_exec",
  lambda x: x["exec_peak"] * x["fanout_per_exec"])
D("p_all_shards_on_time", G, "P(every touched shard answers within its own p99) (A6-106 template)", "probability",
  "shard_on_time_p ^ fanout_per_exec", lambda x: x["shard_on_time_p"] ** x["fanout_per_exec"])
D("lexical_bytes_all_docs", G, "Lexical postings bytes, all served docs (one copy)", "bytes",
  "Σ served_tN × lex_bytes_tN", lambda x: sum(x["served_" + t] * x["lex_bytes_" + t] for t in TIERS))
D("vector_code_bytes", G, "Candidate codes, all vectors (one copy) (A6-096 template)", "bytes", "Σ served_tN × code_bytes_tN",
  lambda x: sum(x["served_" + t] * x["code_bytes_" + t] for t in TIERS))
D("vector_rescore_bytes", G, "Rescoring vectors, all vectors (one copy)", "bytes", "Σ served_tN × rescore_bytes_tN",
  lambda x: sum(x["served_" + t] * x["rescore_bytes_" + t] for t in TIERS))
D("vector_fp32_bytes", G, "Same vectors at float32 (comparison only)", "bytes", "vectors_total × rescore_dims × 4",
  lambda x: x["vectors_total"] * x["rescore_dims"] * 4)
D("hnsw_ram_bytes", G, "Same vectors in an HNSW float32 index (FAISS formula; comparison only)", "bytes",
  "vectors_total × (rescore_dims × 4 + hnsw_m × 2 × 4)", lambda x: x["vectors_total"] * (x["rescore_dims"] * 4 + x["hnsw_m"] * 2 * 4))
D("simhash_bytes_total", G, "Simhash tables (part of the near-dup state)", "bytes", "served_docs × simhash_bytes × simhash_tables",
  lambda x: x["served_docs"] * x["simhash_bytes"] * x["simhash_tables"])
D("near_dup_state_bytes", G, "Near-dup state per copy: tables + projection index + fp map + MinHash + cluster records (ADR-012 §5)", "bytes",
  "simhash_bytes_total + served_docs × (proj_hash_index + fp_map + minhash_sketch + dup_cluster_record)",
  lambda x: x["simhash_bytes_total"] + x["served_docs"] * (x["proj_hash_index_bytes"] + x["fp_map_bytes"] + x["minhash_sketch_bytes"]
                                                           + x["dup_cluster_record_bytes"]))

# 7 Storage ------------------------------------------------------------------------------------
G = "7 Storage: content store, crawl history, KE, state"
D("content_bytes_per_doc", G, "Content record per served doc: IR + extras + DocMetadata + units (ADR-071 §2)", "bytes/doc",
  "text_bytes_per_doc × ir_overhead_ratio ÷ content_compression + content_extras_bytes + doc_meta_bytes + units_bytes_per_doc",
  lambda x: x["text_bytes_per_doc"] * x["ir_overhead_ratio"] / x["content_compression"] + x["content_extras_bytes"]
  + x["doc_meta_bytes"] + x["units_bytes_per_doc"])
D("content_store_region", G, "Content store per region", "bytes", "served_docs × content_bytes_per_doc",
  lambda x: x["served_docs"] * x["content_bytes_per_doc"])
D("content_store_all", G, "Content store, all regions", "bytes", "content_store_region × regions_read",
  lambda x: x["content_store_region"] * x["regions_read"])
D("content_write_home_bytes_per_s", G, "Content writes at home (every payload-bearing version; ADR-009 §7)", "bytes/s",
  "stage_parse_per_s × content_bytes_per_doc", lambda x: x["stage_parse_per_s"] * x["content_bytes_per_doc"])
D("content_write_region_bytes_per_s", G, "Content writes per read region (served-set changes)", "bytes/s",
  "(stage_embed_docs_per_s + cosmetic_records_per_s) × content_bytes_per_doc",
  lambda x: (x["stage_embed_docs_per_s"] + x["cosmetic_records_per_s"]) * x["content_bytes_per_doc"])
D("content_reads_per_s", G, "Content-store reads/s (light-stage window + Contents hits)", "reads/s",
  "(exec_lite × cands_light_lite + exec_full × cands_light_auto) × fuse_window_factor + contents_urls × contents_cache_hit",
  lambda x: (x["exec_lite"] * x["cands_light_lite"] + x["exec_full"] * x["cands_light_auto"]) * x["fuse_window_factor"]
  + x["contents_urls_per_s"] * x["contents_cache_hit"])
D("content_gets_per_s", G, "Object-store GETs/s behind the cache", "GET/s", "content_reads_per_s × (1 − content_cache_hit)",
  lambda x: x["content_reads_per_s"] * (1 - x["content_cache_hit"]))
D("content_cache_region", G, "Content cache per region", "bytes", "content_store_region × content_cache_fraction",
  lambda x: x["content_store_region"] * x["content_cache_fraction"])
D("content_cache_t0_pin_bytes", G, "T0 content pinned in the regional content cache (ADR-078 item 10)", "bytes",
  "served_t0 × content_bytes_per_doc", lambda x: x["served_t0"] * x["content_bytes_per_doc"])
D("content_cache_t0_pin_fill", G, "T0 pin as a share of the regional content cache", "fraction",
  "content_cache_t0_pin_bytes ÷ content_cache_region", lambda x: x["content_cache_t0_pin_bytes"] / x["content_cache_region"])
# code context storage (DI-394, DI-395; 49_I5 §1.1-§1.2; 70_X10 D14)
D("code_docs", G, "Code-bearing served docs (A-I5-1)", "docs", "served_docs × code_doc_share",
  lambda x: x["served_docs"] * x["code_doc_share"])
D("code_examples", G, "Code example records (A-I5-2)", "examples", "code_docs × examples_per_code_doc",
  lambda x: x["code_docs"] * x["examples_per_code_doc"])
D("code_facets_bytes", G, "code_facets records per region", "bytes", "code_docs × code_facet_bytes",
  lambda x: x["code_docs"] * x["code_facet_bytes"])
D("code_examples_bytes", G, "code_examples records per region", "bytes", "code_examples × code_example_bytes",
  lambda x: x["code_examples"] * x["code_example_bytes"])
D("code_catalogue_bytes_node", G, "PackageCatalogue per serving node (RAM; A-I5-4 upper bound)", "bytes",
  "packages_max × package_row_bytes + releases_max × release_row_bytes",
  lambda x: x["packages_max"] * x["package_row_bytes"] + x["releases_max"] * x["release_row_bytes"])
D("code_example_index_ram", G, "C2 dedicated example index, demand-scoped, RAM per replica", "bytes",
  "code_index_packages × code_index_pages_per_package × examples_per_code_doc × (code_bits ÷ 8 + code_example_index_overhead_bytes)",
  lambda x: x["code_index_packages"] * x["code_index_pages_per_package"] * x["examples_per_code_doc"]
  * (x["code_bits"] / 8 + x["code_example_index_overhead_bytes"]))
D("payload_ingest_per_day", G, "Static payload bytes/day (renamed; 24_E1 §0's 268 TB/day)", "bytes/day",
  "payload_rows_per_day × raw_payload_bytes", lambda x: x["payload_rows_per_day"] * x["raw_payload_bytes"])
D("history_payload_bytes", G, "Crawl-history static payload bytes (own crawl; external archive versions excluded)", "bytes",
  "(history_payload_rows − external_archive_versions) × raw_payload_bytes",
  lambda x: (x["history_payload_rows"] - x["external_archive_versions"]) * x["raw_payload_bytes"])
D("history_render_bytes", G, "Crawl-history rendered-DOM bytes (ADR-007 D4)", "bytes",
  "render_obs_rows_per_day × history_retention_days × rendered_dom_bytes",
  lambda x: x["render_obs_rows_per_day"] * x["history_retention_days"] * x["rendered_dom_bytes"])
D("history_meta_bytes", G, "Crawl-history metadata bytes (fetch, vendor and rendered rows) + outcome rows", "bytes",
  "(history_fetch_rows + render rows retained) × obs_meta_bytes + outcome rows retained × outcome_row_bytes",
  lambda x: (x["history_fetch_rows"] + x["render_obs_rows_per_day"] * x["history_retention_days"]) * x["obs_meta_bytes"]
  + x["outcome_rows_nopayload_per_day"] * x["history_retention_days"] * x["outcome_row_bytes"])
D("history_bytes", G, "Crawl history, total", "bytes", "static payload + rendered DOM + metadata",
  lambda x: x["history_payload_bytes"] + x["history_render_bytes"] + x["history_meta_bytes"])
D("history_growth_per_day", G, "Crawl-history growth/day before expiry, every observation kind (ADR-007 D4)", "bytes/day",
  "payload_ingest + render rows × rendered_dom_bytes + (obs + render rows) × obs_meta_bytes + outcome rows × outcome_row_bytes",
  lambda x: x["payload_ingest_per_day"] + x["render_obs_rows_per_day"] * x["rendered_dom_bytes"]
  + (x["obs_rows_per_day"] + x["render_obs_rows_per_day"]) * x["obs_meta_bytes"]
  + x["outcome_rows_nopayload_per_day"] * x["outcome_row_bytes"])
D("history_hot_bytes", G, "Crawl history in the standard class", "bytes", "history_bytes × min(1, history_hot_days ÷ retention)",
  lambda x: x["history_bytes"] * min(1.0, x["history_hot_days"] / x["history_retention_days"]))
D("history_cold_bytes", G, "Crawl history in the cold class (GCS Coldline; lifecycle after 30 days)", "bytes",
  "history_bytes − history_hot_bytes", lambda x: x["history_bytes"] - x["history_hot_bytes"])
D("vendor_raw_bytes", G, "Vendor delivery raw bytes retained", "bytes", "vendor_rows_per_day × vendor_row_bytes × retention",
  lambda x: x["vendor_rows_per_day"] * x["vendor_row_bytes"] * x["history_retention_days"])
D("snapshot_index_bytes_total", G, "Snapshot version index", "bytes", "history_payload_rows × snapshot_index_bytes",
  lambda x: x["history_payload_rows"] * x["snapshot_index_bytes"])
# Snapshot reads on the cold class (DI-235, DI-236 on GCP; ADR-078 items 11-12; 70_X10 D15; 24_E1 D8)
D("snapshot_cold_read_share", G, "Share of Snapshot payload reads that hit the cold class (snapshotAsOf uniform over retention)", "fraction",
  "1 − min(1, history_hot_days ÷ history_retention_days)",
  lambda x: 1 - min(1.0, x["history_hot_days"] / x["history_retention_days"]))
D("snapshot_cold_reads_per_month", G, "Snapshot payload reads on the cold class per month", "reads/month",
  "snapshot_qps × snapshot_reads_per_query × snapshot_cold_read_share × hours × 3,600",
  lambda x: x["snapshot_qps"] * x["snapshot_reads_per_query"] * x["snapshot_cold_read_share"] * x["hours_per_month"] * 3600)
D("snapshot_nearline_reads_usd_month", G, "Alternative: the same reads with the cold class on Nearline (read fees only)", "USD/month",
  "snapshot_cold_reads_per_month × (nearline Class B ÷ 1,000 + snapshot_read_bytes ÷ GiB × nearline retrieval)",
  lambda x: x["snapshot_cold_reads_per_month"] * (x["obj_nearline_classb_usd_per_1k"] / 1000
                                                  + x["snapshot_read_bytes"] / GIB * x["obj_nearline_retrieval_usd_gib"]))
D("snapshot_cold_crossover_qps", G, "Snapshot QPS above which Nearline is cheaper than Coldline for the cold class (ADR-007 trigger)", "queries/s",
  "history_cold_bytes ÷ GiB × (nearline − cold storage) ÷ ((cold − nearline read fees) per Snapshot QPS-month)",
  lambda x: (x["history_cold_bytes"] / GIB * (x["obj_nearline_usd_gib_mo"] - x["obj_cold_usd_gib_mo"])
             / (x["snapshot_reads_per_query"] * x["snapshot_cold_read_share"] * x["hours_per_month"] * 3600
                * ((x["obj_cold_classb_usd_per_1k"] - x["obj_nearline_classb_usd_per_1k"]) / 1000
                   + x["snapshot_read_bytes"] / GIB * (x["obj_cold_retrieval_usd_gib"] - x["obj_nearline_retrieval_usd_gib"]))))
  if x["snapshot_cold_read_share"] > 0 else 0.0)
D("cost_snapshot_cold_reads", G, "Snapshot payload reads on the cold class: Class B + retrieval (inside cost_history; REQ-E1-14)", "USD/month",
  "snapshot_cold_reads_per_month × (cold Class B ÷ 1,000 + snapshot_read_bytes ÷ GiB × cold retrieval)",
  lambda x: x["snapshot_cold_reads_per_month"] * (x["obj_cold_classb_usd_per_1k"] / 1000
                                                  + x["snapshot_read_bytes"] / GIB * x["obj_cold_retrieval_usd_gib"]))
D("ke_table_bytes", G, "KE tables: claims + statements + witnesses + revisions + mentions + memberships + claims_by_entity", "bytes",
  "ke_claim_rows × claim_row_bytes × 2 + ke_statements × statement_bytes + ke_witness_rows × evidence_bytes + ke_revisions × revision_bytes + ke_mentions × (mention_bytes + membership_bytes)",
  lambda x: x["ke_claim_rows"] * x["claim_row_bytes"] * 2 + x["ke_statements"] * x["statement_bytes"]
  + x["ke_witness_rows"] * x["evidence_bytes"] + x["ke_revisions"] * x["revision_bytes"]
  + x["ke_mentions"] * (x["mention_bytes"] + x["membership_bytes"]))
D("ke_support_index_bytes", G, "KE support index per replica (node-attached Hyperdisk Balanced, co-located per bucket; ADR-079 item 13)", "bytes",
  "ke_claim_rows × support_index_bytes", lambda x: x["ke_claim_rows"] * x["support_index_bytes"])
# the hot-set terms printed separately (O5-ke-query-9; ke_hot_bytes keeps its v3 formula)
D("ke_hot_entity_vector_bytes", G, "KE hot set per replica: entity vectors (hot types)", "bytes",
  "entities × entity_vector_bytes × (1 − ke_warm_share)",
  lambda x: x["entities"] * x["entity_vector_bytes"] * (1 - x["ke_warm_share"]))
D("ke_hot_entity_fts_bytes", G, "KE hot set per replica: entity name and alias full text (hot types)", "bytes",
  "entities × entity_fts_bytes × (1 − ke_warm_share)", lambda x: x["entities"] * x["entity_fts_bytes"] * (1 - x["ke_warm_share"]))
D("ke_hot_adjacency_bytes", G, "KE hot set per replica: adjacency, both directions (hot types)", "bytes",
  "ke_statements × relation_fraction × 2 × edge_bytes × (1 − ke_warm_share)",
  lambda x: x["ke_statements"] * x["relation_fraction"] * 2 * x["edge_bytes"] * (1 - x["ke_warm_share"]))
D("ke_hot_stmt_index_bytes", G, "KE hot set per replica: statement (predicate and value) index (hot types)", "bytes",
  "ke_statements × claim_index_bytes × (1 − ke_warm_share)",
  lambda x: x["ke_statements"] * x["claim_index_bytes"] * (1 - x["ke_warm_share"]))
D("ke_hot_bytes", G, "KE query-engine hot set per replica: hot types (entity vectors + FTS + adjacency + statement index) + ER rows", "bytes",
  "(entities × (entity_vector + entity_fts) + ke_statements × (relation_fraction × 2 × edge_bytes + claim_index_bytes)) × (1 − ke_warm_share) + er_hot_bytes",
  lambda x: (x["entities"] * (x["entity_vector_bytes"] + x["entity_fts_bytes"])
             + x["ke_statements"] * (x["relation_fraction"] * 2 * x["edge_bytes"] + x["claim_index_bytes"])) * (1 - x["ke_warm_share"])
  + x["er_hot_bytes"])
D("ke_nodes_per_replica", G, "KE query nodes per replica (fill ≤ ke_fill_max)", "nodes",
  "⌈ke_hot_bytes ÷ (ram_node_gib × GiB × node_ram_usable × ke_fill_max)⌉",
  lambda x: math.ceil(x["ke_hot_bytes"] / (x["ram_node_gib"] * GIB * x["node_ram_usable"] * x["ke_fill_max"])))
D("ke_node_fill", G, "KE hot-set fill per node", "fraction", "ke_hot_bytes ÷ (nodes × ram_node_gib × GiB × node_ram_usable)",
  lambda x: x["ke_hot_bytes"] / (x["ke_nodes_per_replica"] * x["ram_node_gib"] * GIB * x["node_ram_usable"]))
# KE partition RPCs per plan class (replace ke_subrequests_peak; ADR-079 items 7-8, 15; 71_X11 D5, D10)
KP = ("kp1", "kp2", "kp3", "kp4", "kp5", "kp6")
D("ke_rpcs_per_plan_mean", G, "Partition RPCs per non-Resolve KE plan, plan-class mix mean", "RPCs/plan",
  "Σ ke_plan_mix_kpN × ke_rpcs_kpN", lambda x: sum(x["ke_plan_mix_" + k] * x["ke_rpcs_" + k] for k in KP))
D("ke_rpcs_per_ke_query", G, "Partition RPCs per KE query, Resolve calls included", "RPCs/query",
  "(ke_qps × ke_rpcs_per_plan_mean + ke_resolve_qps × ke_rpcs_resolve) ÷ ke_qps_total",
  lambda x: (x["ke_qps"] * x["ke_rpcs_per_plan_mean"] + x["ke_resolve_qps"] * x["ke_rpcs_resolve"]) / x["ke_qps_total"]
  if x["ke_qps_total"] else 0.0)
D("ke_partition_rpcs_peak", G, "KE partition RPCs/s at peak, before hedges (replaces ke_subrequests_peak)", "RPCs/s",
  "ke_qps_peak × ke_rpcs_per_ke_query", lambda x: x["ke_qps_peak"] * x["ke_rpcs_per_ke_query"])
D("ke_partition_rpcs_peak_hedged", G, "KE partition RPCs/s at peak with the ≤ 5% hedge budget", "RPCs/s",
  "ke_partition_rpcs_peak × (1 + ke_hedge_frac)", lambda x: x["ke_partition_rpcs_peak"] * (1 + x["ke_hedge_frac"]))
D("ke_cpu_vcpu_peak", G, "KE CPU at peak, all regions: partition RPCs (hedged) + planning + validation", "vCPU",
  "(ke_partition_rpcs_peak_hedged × ke_cpu_ms + ke_qps_peak × (ke_plan_cpu_ms + ke_validate_cpu_ms)) ÷ 1000",
  lambda x: (x["ke_partition_rpcs_peak_hedged"] * x["ke_cpu_ms"] + x["ke_qps_peak"] * (x["ke_plan_cpu_ms"] + x["ke_validate_cpu_ms"])) / 1000)
D("ke_replicas_primary", G, "KE replicas, primary region", "replicas",
  "max(min_replicas_primary, ⌈ke_cpu_vcpu_peak × share ÷ (nodes × vcpu × shard_cpu_util)⌉)",
  lambda x: max(x["min_replicas_primary"], math.ceil(x["ke_cpu_vcpu_peak"] * x["region_share_primary"]
                                                      / (x["ke_nodes_per_replica"] * x["ram_node_vcpu"] * x["shard_cpu_util"]))))
D("ke_replicas_secondary", G, "KE replicas, secondary region", "replicas", "as primary with (1 − share), if regions_read ≥ 2",
  lambda x: max(x["min_replicas_secondary"], math.ceil(x["ke_cpu_vcpu_peak"] * (1 - x["region_share_primary"])
                                                        / (x["ke_nodes_per_replica"] * x["ram_node_vcpu"] * x["shard_cpu_util"])))
  if secondary(x) else 0)
D("ke_cpu_util_peak", G, "KE CPU utilisation at peak, primary region (all primary replicas)", "fraction",
  "ke_cpu_vcpu_peak × region_share_primary ÷ (ke_replicas_primary × ke_nodes_per_replica × ram_node_vcpu)",
  lambda x: x["ke_cpu_vcpu_peak"] * x["region_share_primary"] / (x["ke_replicas_primary"] * x["ke_nodes_per_replica"] * x["ram_node_vcpu"]))
D("ke_cpu_util_one_replica", G, "KE CPU utilisation at peak with one primary replica left", "fraction",
  "ke_cpu_vcpu_peak × region_share_primary ÷ (ke_nodes_per_replica × ram_node_vcpu)",
  lambda x: x["ke_cpu_vcpu_peak"] * x["region_share_primary"] / (x["ke_nodes_per_replica"] * x["ram_node_vcpu"]))
D("ke_cpu_util_secondary_all", G, "KE CPU utilisation at peak if the second region takes all traffic", "fraction",
  "ke_cpu_vcpu_peak ÷ (ke_replicas_secondary × ke_nodes_per_replica × ram_node_vcpu), if regions_read ≥ 2",
  lambda x: x["ke_cpu_vcpu_peak"] / (x["ke_replicas_secondary"] * x["ke_nodes_per_replica"] * x["ram_node_vcpu"])
  if secondary(x) and x["ke_replicas_secondary"] else 0.0)
D("ke_shadow_plans_peak", G, "KE shadow plans/s at peak (ke_shadow_fraction; REQ-F5-28)", "plans/s", "ke_qps_peak × ke_shadow_fraction",
  lambda x: x["ke_qps_peak"] * x["ke_shadow_fraction"])
D("ke_nodes_all", G, "KE query nodes, all replicas and regions", "nodes", "ke_nodes_per_replica × (primary + secondary)",
  lambda x: x["ke_nodes_per_replica"] * (x["ke_replicas_primary"] + x["ke_replicas_secondary"]))
D("ke_warm_nodes_all", G, "KE warm-tier NVMe nodes (one per warm replica)", "nodes",
  "ke_warm_replicas_primary + ke_warm_replicas_secondary × (regions_read ≥ 2)",
  lambda x: x["ke_warm_replicas_primary"] + (x["ke_warm_replicas_secondary"] if secondary(x) else 0))
# support-index placement (ADR-079 item 13; 71_X11 D8)
D("ke_support_bytes_all", G, "KE support index, all hot and warm replicas (both regions)", "bytes",
  "ke_support_index_bytes × ((1 − ke_warm_share) × (ke_replicas_primary + ke_replicas_secondary) + ke_warm_share × ke_warm_nodes_all)",
  lambda x: x["ke_support_index_bytes"] * ((1 - x["ke_warm_share"]) * (x["ke_replicas_primary"] + x["ke_replicas_secondary"])
                                           + x["ke_warm_share"] * x["ke_warm_nodes_all"]))
D("ke_support_provisioned_gib", G, "Hyperdisk Balanced provisioned for the support index at node_ssd_usable fill", "GiB",
  "ke_support_bytes_all ÷ node_ssd_usable ÷ GiB", lambda x: x["ke_support_bytes_all"] / x["node_ssd_usable"] / GIB)
# retained bases and the delta budget (DI-205; ADR-079 items 11, 15; 71_X11 D2, D10)
D("ke_bases_retained", G, "KE bases retained per region, worst case (no early collection)", "bases",
  "⌈24 ÷ ke_base_interval_h × ke_base_retention_days⌉",
  lambda x: math.ceil(24 / x["ke_base_interval_h"] * x["ke_base_retention_days"] - 1e-9))
D("ke_base_bytes_retained", G, "KE retained-base bytes, all regions, worst case (no file sharing; object store)", "bytes",
  "ke_bases_retained × (ke_hot_bytes + ke_support_index_bytes) × regions_read",
  lambda x: x["ke_bases_retained"] * (x["ke_hot_bytes"] + x["ke_support_index_bytes"]) * x["regions_read"])
D("ke_delta_fine_bytes_per_h", G, "KE fine-grained delta bytes per replica-hour", "bytes",
  "ke_delta_versions_per_s × ke_delta_version_bytes × 3,600",
  lambda x: x["ke_delta_versions_per_s"] * x["ke_delta_version_bytes"] * 3600)
D("ke_delta_budget_bytes", G, "KE delta budget per replica (base interval + MVCC window + stall tolerance)", "bytes",
  "ke_delta_fine_bytes_per_h × (ke_base_interval_h + ke_mvcc_window_h + ke_stall_tolerance_h)",
  lambda x: x["ke_delta_fine_bytes_per_h"] * (x["ke_base_interval_h"] + x["ke_mvcc_window_h"] + x["ke_stall_tolerance_h"]))
D("ke_delta_headroom_bytes", G, "KE RAM per replica under the ke_fill_max cap not used by the hot set", "bytes",
  "ke_nodes_per_replica × ram_node_gib × GiB × node_ram_usable × ke_fill_max − ke_hot_bytes",
  lambda x: x["ke_nodes_per_replica"] * x["ram_node_gib"] * GIB * x["node_ram_usable"] * x["ke_fill_max"] - x["ke_hot_bytes"])
D("ke_delta_budget_fill", G, "KE delta budget as a share of that headroom (must be ≤ 1)", "fraction",
  "ke_delta_budget_bytes ÷ ke_delta_headroom_bytes",
  lambda x: x["ke_delta_budget_bytes"] / x["ke_delta_headroom_bytes"] if x["ke_delta_headroom_bytes"] > 0 else float("inf"))
# the commit oracle (ADR-079 item 14; 71_X11 D9; 14_B3 N6)
D("ke_entity_buckets", G, "KE entity buckets per replica", "buckets", "ke_buckets_per_node × ke_nodes_per_replica",
  lambda x: x["ke_buckets_per_node"] * x["ke_nodes_per_replica"])
D("ke_oracle_demand_f2", G, "Commit-oracle demand, F2 (assertion-set group commits, blind writes)", "timestamps/s",
  "ke_f2_source_buckets × ke_group_commit_hz × ke_f2_ts_per_commit",
  lambda x: x["ke_f2_source_buckets"] * x["ke_group_commit_hz"] * x["ke_f2_ts_per_commit"])
D("ke_oracle_demand_f3", G, "Commit-oracle demand, F3 (attach group commits + structural 2PC)", "timestamps/s",
  "ke_f3_attach_tx_s + er_structural_per_s × ke_ts_per_structural",
  lambda x: x["ke_f3_attach_tx_s"] + x["er_structural_per_s"] * x["ke_ts_per_structural"])
D("ke_oracle_demand_f4", G, "Commit-oracle demand, F4 (write-if-changed group commits per entity bucket)", "timestamps/s",
  "ke_entity_buckets × ke_group_commit_hz × ke_f4_ts_per_commit",
  lambda x: x["ke_entity_buckets"] * x["ke_group_commit_hz"] * x["ke_f4_ts_per_commit"])
D("ke_oracle_demand_ts_s", G, "Commit-oracle demand, all planes (promotions ≈ 0; peak ≈ mean under group commit)", "timestamps/s",
  "f2 + f3 + f4", lambda x: x["ke_oracle_demand_f2"] + x["ke_oracle_demand_f3"] + x["ke_oracle_demand_f4"])
D("ke_oracle_util", G, "Commit-oracle utilisation against its rating (alarm 0.5; switch 0.7)", "fraction",
  "ke_oracle_demand_ts_s ÷ ke_oracle_rating_ts_s", lambda x: x["ke_oracle_demand_ts_s"] / x["ke_oracle_rating_ts_s"])
# KE cursor caps (ADR-078 item 9; 70_X10 D9; 33_F5 N17)
D("ke_cursors_per_tenant_default", G, "KE cursors per tenant at the default plan (4 × job concurrency)", "cursors",
  "ke_cursors_per_job_max × agent_active_runs_default", lambda x: x["ke_cursors_per_job_max"] * x["agent_active_runs_default"])
D("ke_cursor_tenant_share", G, "One tenant's cursor cap as a share of the design cursor population", "fraction",
  "ke_cursors_per_tenant_default ÷ (ke_cursor_jobs_design × ke_cursors_per_job_max)",
  lambda x: x["ke_cursors_per_tenant_default"] / (x["ke_cursor_jobs_design"] * x["ke_cursors_per_job_max"]))
D("er_cpu_nodes", G, "ER online CPU nodes (≥ one per failure domain)", "nodes",
  "max(failure_domains, ⌈er_items × er_peak_factor × er_cpu_ms ÷ 1000 ÷ (cpu_node_vcpu × cpu_util)⌉)",
  lambda x: max(x["failure_domains"], math.ceil(x["er_items_per_s"] * x["er_peak_factor"] * x["er_cpu_ms_per_item"] / 1000
                                                 / (x["cpu_node_vcpu"] * x["cpu_util"]))))
D("feature_store_bytes", G, "Feature store", "bytes",
  "(served_docs + frontier_hot_urls) × url_feature_bytes + host_rows × host_feature_bytes",
  lambda x: (x["served_docs"] + x["frontier_hot_urls"]) * x["url_feature_bytes"] + x["host_rows"] * x["host_feature_bytes"])
D("kv_core_bytes", G, "Crawl-state KV core, one copy: exact URL index + hot frontier + Bloom + features + version index", "bytes",
  "url_index + frontier_hot + bloom + feature_store + snapshot_index",
  lambda x: x["url_index_bytes"] + x["frontier_hot_bytes"] + x["bloom_bytes"] + x["feature_store_bytes"] + x["snapshot_index_bytes_total"])
D("kv_state_bytes", G, "Crawl-state KV, one copy: core + near-dup state (ADR-071 §1)", "bytes", "kv_core_bytes + near_dup_state_bytes",
  lambda x: x["kv_core_bytes"] + x["near_dup_state_bytes"])
D("kv_stored_bytes", G, "Crawl-state KV stored: core × kv_replicas + near-dup × dup_state_replicas", "bytes",
  "kv_core_bytes × kv_replicas + near_dup_state_bytes × dup_state_replicas",
  lambda x: x["kv_core_bytes"] * x["kv_replicas"] + x["near_dup_state_bytes"] * x["dup_state_replicas"])
D("kv_nodes", G, "KV-state nodes (storage-dense NVMe nodes; write region), one replication factor per sub-line", "nodes",
  "⌈core ÷ dense node NVMe⌉ × kv_replicas + ⌈near-dup ÷ dense node NVMe⌉ × dup_state_replicas",
  lambda x: (math.ceil(x["kv_state_bytes"] / (x["dense_node_tb"] * 1e12 * x["node_ssd_usable"])) * x["kv_replicas"]
             if x["kv_replicas"] == x["dup_state_replicas"] else
             math.ceil(x["kv_core_bytes"] / (x["dense_node_tb"] * 1e12 * x["node_ssd_usable"])) * x["kv_replicas"]
             + math.ceil(x["near_dup_state_bytes"] / (x["dense_node_tb"] * 1e12 * x["node_ssd_usable"])) * x["dup_state_replicas"]))
D("kv_nodes_uniform_x3", G, "KV-state nodes if the near-dup state also takes kv_replicas (switch condition)", "nodes",
  "⌈kv_state_bytes ÷ dense node NVMe⌉ × kv_replicas",
  lambda x: math.ceil(x["kv_state_bytes"] / (x["dense_node_tb"] * 1e12 * x["node_ssd_usable"])) * x["kv_replicas"])
D("object_storage_bytes", G, "Object storage, all classes and regions", "bytes",
  "history + content_store_all + frontier_cold + ke_tables + vendor_raw + ke_base_bytes_retained (v4)",
  lambda x: x["history_bytes"] + x["content_store_all"] + x["frontier_cold_bytes"] + x["ke_table_bytes"] + x["vendor_raw_bytes"]
  + x["ke_base_bytes_retained"])
D("storage_total_bytes", G, "All stored bytes (object storage + serving RAM/NVMe copies + KV copies)", "bytes",
  "object_storage + index_ram_all + index_ssd_all + kv_stored_bytes",
  lambda x: x["object_storage_bytes"] + x["index_ram_all"] + x["index_ssd_all"] + x["kv_stored_bytes"])

# 8 Replication --------------------------------------------------------------------------------
G = "8 Cross-region replication and platform state"
D("index_bytes_per_doc_avg", G, "Serving-index bytes per doc, served-share weighted", "bytes/doc",
  "Σ tN_share × (ram_per_doc_tN + ssd_per_doc_tN)",
  lambda x: sum(x[t + "_share"] * (x["ram_per_doc_" + t] + x["ssd_per_doc_" + t]) for t in TIERS))
D("seg_new_bytes_per_day", G, "New segment bytes/day per copy (ADR-015 §1)", "bytes/day",
  "docs_embedded × seg_bytes_per_upsert + cosmetic_refresh × lex_gate_reinsert_share × seg_bytes_per_reinsert",
  lambda x: x["docs_embedded_per_day"] * x["seg_bytes_per_upsert"]
  + x["cosmetic_refresh_per_day"] * x["lex_gate_reinsert_share"] * x["seg_bytes_per_reinsert"])
D("seg_written_bytes_per_day", G, "Segment bytes written/day per copy after merges", "bytes/day", "seg_new_bytes_per_day × seg_write_amp",
  lambda x: x["seg_new_bytes_per_day"] * x["seg_write_amp"])
D("repl_bytes_per_day", G, "Cross-region bytes/day to each secondary: segments + content packs + claim rows", "bytes/day",
  "seg_written_bytes_per_day + content_write_region × 86,400 + ke_claim_emissions × claim_row_bytes",
  lambda x: x["seg_written_bytes_per_day"] + x["content_write_region_bytes_per_s"] * DAY
  + x["ke_claim_emissions_per_day"] * x["claim_row_bytes"])
D("repl_gbps", G, "Cross-region bandwidth per secondary, mean", "Gbit/s", "repl_bytes_per_day × 8 ÷ 86,400 ÷ 10⁹",
  lambda x: x["repl_bytes_per_day"] * 8 / DAY / 1e9)
D("region_seed_bytes", G, "Bytes to seed a new read region", "bytes",
  "content_store_region + index_ram_per_replica + index_ssd_per_replica + ke_hot_bytes",
  lambda x: x["content_store_region"] + x["index_ram_per_replica"] + x["index_ssd_per_replica"] + x["ke_hot_bytes"])
D("region_seed_hours_100g", G, "Seeding time at 100 Gbit/s", "h", "region_seed_bytes × 8 ÷ 10¹¹ ÷ 3,600",
  lambda x: x["region_seed_bytes"] * 8 / 1e11 / 3600)
D("queue_bytes_peak", G, "Admission-queue memory at peak (B1 D7)", "bytes",
  "ext_peak × queued_fraction × max_queue_s × request_bytes",
  lambda x: x["ext_peak"] * x["queued_fraction"] * x["max_queue_s"] * x["request_bytes"])
D("idempotency_bytes", G, "Idempotency store (B1 D8)", "bytes",
  "(agent_runs + req_websets + req_monitors_api) × idem_retention_h × 3,600 × idem_record_bytes",
  lambda x: (x["agent_runs_per_s"] + x["req_websets"] + x["req_monitors_api"]) * x["idem_retention_h"] * 3600 * x["idem_record_bytes"])
D("result_cache_bytes", G, "Result cache per region (B1 D9)", "bytes",
  "(req_lite + req_auto + req_answer) × result_cache_ttl_s × result_entry_bytes",
  lambda x: (x["req_lite"] + x["req_auto"] + x["req_answer"]) * x["result_cache_ttl_s"] * x["result_entry_bytes"])

# 9 LLM ---------------------------------------------------------------------------------------
G = "9 LLM tokens, the self-hosted lane and provider capacity (ADR-054 §4)"
LLM = [
    ("tok_answer", "Answer synthesis (alias mix)", "req_answer × answer_tokens_mean", lambda x: x["req_answer"] * x["answer_tokens_mean"]),
    ("tok_auto_schema", "auto with outputSchema", "req_auto × schema_fraction_auto × schema_tokens",
     lambda x: x["req_auto"] * x["schema_fraction_auto"] * x["schema_tokens"]),
    ("tok_deep_lite", "deep-lite loops", "req_deep_lite × deep_lite_tokens", lambda x: x["req_deep_lite"] * x["deep_lite_tokens"]),
    ("tok_deep", "deep loops", "req_deep × deep_tokens", lambda x: x["req_deep"] * x["deep_tokens"]),
    ("tok_agent", "Agent runs", "agent_runs × agent_tokens_per_run", lambda x: x["agent_runs_per_s"] * x["agent_tokens_per_run"]),
    ("tok_websets_small", "Websets screen + full verification (small class; the self-hosted lane)",
     "websets_candidates × stage0_pass × (screen_tokens + full_pass × full_tokens)",
     lambda x: x["websets_candidates_per_s"] * x["verify_stage0_pass"] * (x["verify_screen_tokens"] + x["verify_full_pass"] * x["verify_full_tokens"])),
    ("tok_websets_large", "Websets escalations (large class; class M external)",
     "websets_candidates × stage0_pass × full_pass × escalate_frac × escalate_tokens",
     lambda x: x["websets_candidates_per_s"] * x["verify_stage0_pass"] * x["verify_full_pass"] * x["verify_escalate_frac"] * x["verify_escalate_tokens"]),
    ("tok_monitors", "Monitor judge + compose (non-empty runs only)", "monitor_runs × monitor_nonempty_fraction × monitor_judge_tokens",
     lambda x: x["monitor_runs_per_s"] * x["monitor_nonempty_fraction"] * x["monitor_judge_tokens"]),
    ("tok_summaries", "Contents summaries", "contents_urls × summary_fraction × summary_tokens",
     lambda x: x["contents_urls_per_s"] * x["summary_fraction"] * x["summary_tokens"]),
]
for _id, _d, _f, _fn in LLM:
    D(_id, G, "LLM tokens/s: " + _d, "tokens/s", _f, _fn)
D("tok_websets", G, "LLM tokens/s: Websets verification, total", "tokens/s", "tok_websets_small + tok_websets_large",
  lambda x: x["tok_websets_small"] + x["tok_websets_large"])
D("llm_tokens_per_s", G, "LLM tokens/s, all products", "tokens/s", "Σ tok_* (Websets once)", lambda x: sum(x[i] for i, _, _, _ in LLM))
D("llm_tokens_per_day", G, "LLM tokens/day, all products", "tokens/day", "llm_tokens_per_s × 86,400", lambda x: x["llm_tokens_per_s"] * DAY)
D("llm_sync_share", G, "Synchronous token share (derived output; I4's interactive floor is set at or below it)", "fraction",
  "(tok_answer + tok_auto_schema + tok_deep_lite + tok_deep + tok_summaries) ÷ llm_tokens_per_s",
  lambda x: (x["tok_answer"] + x["tok_auto_schema"] + x["tok_deep_lite"] + x["tok_deep"] + x["tok_summaries"]) / x["llm_tokens_per_s"]
  if x["llm_tokens_per_s"] else 0.0)
D("llm_lane_busy_gpus", G, "Self-hosted Websets lane, busy GPUs (≈ 8B small model)", "GPUs",
  "tok_websets_small × sh_gpu_s_per_token(o, c)",
  lambda x: x["tok_websets_small"] * sh_gpu_s_per_token(x, x["llm_out_share_websets"], x["llm_cache_share_websets"]))
D("llm_lane_gpus", G, "Self-hosted Websets lane, provisioned GPUs (flat load at sh_util_jobs)", "GPUs",
  "⌈llm_lane_busy_gpus ÷ sh_util_jobs⌉", lambda x: math.ceil(x["llm_lane_busy_gpus"] / x["sh_util_jobs"] - 1e-9) if x["llm_lane_busy_gpus"] else 0)
D("llm_external_tok_per_min", G, "External LLM tokens/min, mean (all but the lane's small tokens)", "tokens/min",
  "(llm_tokens_per_s − tok_websets_small) × 60", lambda x: (x["llm_tokens_per_s"] - x["tok_websets_small"]) * 60)
D("provider_ratio_mean", G, "External mean tokens/min ÷ one provider's top tier (check row; UNVERIFIED basis)", "ratio",
  "llm_external_tok_per_min ÷ provider_tier_tok_per_min", lambda x: x["llm_external_tok_per_min"] / x["provider_tier_tok_per_min"])
D("provider_ratio_peak", G, "External peak tokens/min ÷ one provider's top tier", "ratio", "provider_ratio_mean × peak_factor",
  lambda x: x["provider_ratio_mean"] * x["peak_factor"])

D("gpus_provisioned_total", "9 LLM tokens, the self-hosted lane and provider capacity (ADR-054 §4)", "GPUs provisioned, C0: write + read + self-hosted LLM lane", "GPUs",
  "write_gpus_provisioned + read_gpus_provisioned + llm_lane_gpus", lambda x: x["write_gpus_provisioned"] + x["read_gpus_provisioned"]
  + x["llm_lane_gpus"])

# 10 Migration ----------------------------------------------------------------------------------
G = "10 Embedding migration (ADR-016, ADR-017, ADR-055, ADR-071)"
D("backfill_tokens", G, "Tokens to re-embed the whole served set (model migration)", "tokens",
  "Σ_tier served_tN × tokens_per_doc × tN_embed_passes",
  lambda x: sum(x["served_" + t] * x["tokens_per_doc"] * x[t + "_embed_passes"] for t in TIERS))
D("backfill_gpu_h", G, "GPU-hours used for one full re-embed (gpu_h_used; A6-066 template)", "GPU-h",
  "backfill_tokens × emb_fpt_doc ÷ (gpu_peak_flops × mfu_write) ÷ 3,600",
  lambda x: x["backfill_tokens"] * x["emb_fpt_doc"] / (x["gpu_peak_flops"] * x["mfu_write"]) / 3600)
D("backfill_hours_fleet_a", G, "Full re-embed wall time on fleet A (lens)", "h", "backfill_gpu_h ÷ backfill_fleet_a",
  lambda x: x["backfill_gpu_h"] / x["backfill_fleet_a"])
D("backfill_hours_fleet_b", G, "Full re-embed wall time on fleet B", "h", "backfill_gpu_h ÷ backfill_fleet_b",
  lambda x: x["backfill_gpu_h"] / x["backfill_fleet_b"])
D("backfill_cost", G, "Full re-embed at on-demand list (list proxy; superseded by the ADR-055 triple)", "USD",
  "backfill_gpu_h × gpu_usd_h", lambda x: x["backfill_gpu_h"] * x["gpu_usd_h"])
D("ke_entity_embed_gpu_h", G, "KE D+1 entity-vector GPU-hours (inside the block)", "GPU-h",
  "entities × entity_embed_tokens × decoder_fpt(entity_embed_tokens) ÷ (gpu_peak_flops × mfu_write) ÷ 3,600",
  lambda x: x["entities"] * x["entity_embed_tokens"] * decoder_fpt(x, x["entity_embed_tokens"]) / (x["gpu_peak_flops"] * x["mfu_write"]) / 3600)
D("reembed_block_booked_gpu_h", G, "Reserved block GPU-hours booked (gpu_h_booked)", "GPU-h", "backfill_fleet_block × migration_block_h",
  lambda x: x["backfill_fleet_block"] * x["migration_block_h"])
D("reembed_block_slack_gpu_h", G, "Block slack after backfill and entity vectors (absorbs dual-write peaks)", "GPU-h",
  "booked − backfill_gpu_h − ke_entity_embed_gpu_h", lambda x: x["reembed_block_booked_gpu_h"] - x["backfill_gpu_h"] - x["ke_entity_embed_gpu_h"])
D("reembed_cost_idle_committed", G, "Re-embed on idle committed capacity (used hours × 3-year rate)", "USD",
  "backfill_gpu_h × gpu_usd_h × gpu_r3_mult", lambda x: x["backfill_gpu_h"] * x["gpu_usd_h"] * x["gpu_r3_mult"])
D("reembed_cost_block_booked", G, "Re-embed reserved block on booked hours (the headline convention)", "USD",
  "reembed_block_booked_gpu_h × gpu_block_usd_h", lambda x: x["reembed_block_booked_gpu_h"] * x["gpu_block_usd_h"])
D("reembed_cost_block_used", G, "Re-embed block, of which used hours", "USD", "backfill_gpu_h × gpu_block_usd_h",
  lambda x: x["backfill_gpu_h"] * x["gpu_block_usd_h"])
D("embed_share_t0t1", G, "T0 + T1 share of streaming embedding (bake dual-write share; DI-268)", "fraction",
  "(embed_tokens_t0 + embed_tokens_t1) ÷ embed_tokens_per_day",
  lambda x: (x["embed_tokens_t0"] + x["embed_tokens_t1"]) / x["embed_tokens_per_day"] if x["embed_tokens_per_day"] else 0)
D("dual_write_gpus_mean", G, "Dual-write GPUs, mean (= streaming embedding of the staged generation)", "GPUs", "= write_emb_mean",
  lambda x: x["write_emb_mean"])
D("dual_write_gpus_provisioned", G, "Dual-write GPUs at peak (DI-483; pool by bindability)", "GPUs", "⌈dual_write_gpus_mean × write_factor_embed⌉",
  lambda x: _prov(x, x["dual_write_gpus_mean"], "write_factor_embed"))
D("dual_write_gpu_h", G, "Dual-write GPU-hours on troughs and lending (block + verifying + bake)", "GPU-h",
  "dual_write_gpus_mean × (migration_block_h + migration_verify_h + embed_share_t0t1 × migration_bake_h)",
  lambda x: x["dual_write_gpus_mean"] * (x["migration_block_h"] + x["migration_verify_h"] + x["embed_share_t0t1"] * x["migration_bake_h"]))
D("wboth_booked_gpu_h", G, "W_both follow-on reservation, booked", "GPU-h", "migration_wboth_gpus × migration_wboth_booked_h",
  lambda x: x["migration_wboth_gpus"] * x["migration_wboth_booked_h"])
D("surge_groups_primary", G, "Rule T surge groups, primary region", "groups", "max(0, 2·h_min_primary − min_replicas_primary)",
  lambda x: max(0, 2 * x["h_min_primary"] - x["min_replicas_primary"]))
D("surge_groups_secondary", G, "Rule T surge groups, secondary region", "groups", "max(0, 2·h_min_secondary − min_replicas_secondary)",
  lambda x: max(0, 2 * x["h_min_secondary"] - x["min_replicas_secondary"]) if secondary(x) else 0)
D("migration_surge_node_days", G, "Index surge node-days per migration (T0 and T2 groups)", "node-days",
  "(nodes_t0 × (s_p × hold_t0_p + s_s × hold_t0_s) + nodes_t2 × (s_p + s_s) × hold_t2) ÷ 24",
  lambda x: (x["nodes_t0"] * (x["surge_groups_primary"] * x["surge_hold_h_t0_primary"] + x["surge_groups_secondary"] * x["surge_hold_h_t0_secondary"])
             + x["nodes_t2"] * (x["surge_groups_primary"] + x["surge_groups_secondary"]) * x["surge_hold_h_t2"]) / 24)
D("migration_index_surge_usd", G, "Index surge cost per migration at on-demand node list (surge rate is a placeholder; ADR-073 §7)", "USD",
  "node-hours × the tier's node price",
  lambda x: x["nodes_t0"] * node_attr(x, "t0", "usd_h") * (x["surge_groups_primary"] * x["surge_hold_h_t0_primary"]
                                                           + x["surge_groups_secondary"] * x["surge_hold_h_t0_secondary"])
  + x["nodes_t2"] * node_attr(x, "t2", "usd_h") * (x["surge_groups_primary"] + x["surge_groups_secondary"]) * x["surge_hold_h_t2"])
D("ke_bluegreen_usd", G, "KE blue/green D+1 replica per migration, all KE regions (ADR-071 §3)", "USD",
  "(ke_nodes_per_replica × ram_node_usd_h + ke_warm_bluegreen_nodes × ssd_node_usd_h) × ke_bluegreen_h × regions_read",
  lambda x: (x["ke_nodes_per_replica"] * x["ram_node_usd_h"] + x["ke_warm_bluegreen_nodes"] * x["ssd_node_usd_h"])
  * x["ke_bluegreen_h"] * x["regions_read"])
D("migration_lifecycle_h", G, "Migration lifecycle wall time (block → verifying → W_both → bake)", "h",
  "migration_block_h + migration_verify_h + migration_wboth_used_h + migration_bake_h",
  lambda x: x["migration_block_h"] + x["migration_verify_h"] + x["migration_wboth_used_h"] + x["migration_bake_h"])
D("migration_lifecycle_usd", G, "Migration lifecycle cost on ADR-017's schedule at the pinned price book", "USD",
  "block booked + dual_write_gpu_h × gpu_usd_h × gpu_r3_mult + wboth_booked × gpu_block_usd_h + index surge + KE blue/green",
  lambda x: x["reembed_cost_block_booked"] + x["dual_write_gpu_h"] * x["gpu_usd_h"] * x["gpu_r3_mult"]
  + x["wboth_booked_gpu_h"] * x["gpu_block_usd_h"] + x["migration_index_surge_usd"] + x["ke_bluegreen_usd"])
D("migration_annual_budget_usd", G, "Annual migration budget = migrations_per_year_budget × quoted lifecycle (ADR-020; ADR-071 §4)", "USD",
  "migrations_per_year_budget × migration_lifecycle_usd", lambda x: x["migrations_per_year_budget"] * x["migration_lifecycle_usd"])

# 11 Cost --------------------------------------------------------------------------------------
G = "11 Cost at the pinned price book (GCP list, us-central1, per 730 h month; committed where marked)"
SMON = lambda x: x["hours_per_month"] * 3600


def _llm_usd(x, tok, cls, o, c, mult=1.0):
    return x[tok] * SMON(x) / 1e6 * llm_rate(x, cls, o, c, mult)


D("sh_in_usd_mtok", G, "Self-hosted lane uncached input per 10⁶ tokens (3-year GPU, at sh_util_jobs)", "USD/10⁶ tok",
  "1e6 × 2P ÷ (peak × mfu_in) ÷ 3,600 × gpu_usd_h × gpu_r3_mult ÷ sh_util_jobs",
  lambda x: 1e6 * 2 * x["screen_small_params"] / (x["gpu_peak_flops"] * x["screen_small_mfu"]) / 3600 * x["gpu_usd_h"] * x["gpu_r3_mult"] / x["sh_util_jobs"])
D("sh_out_usd_mtok", G, "Self-hosted lane output per 10⁶ tokens", "USD/10⁶ tok", "as input at sh_mfu_out",
  lambda x: 1e6 * 2 * x["screen_small_params"] / (x["gpu_peak_flops"] * x["sh_mfu_out"]) / 3600 * x["gpu_usd_h"] * x["gpu_r3_mult"] / x["sh_util_jobs"])
D("llm_cost_answer", G, "LLM: Answer (class S)", "USD/month", "tok × s/month ÷ 10⁶ × rate_S(o, c)",
  lambda x: _llm_usd(x, "tok_answer", "s", x["llm_out_share_answer"], x["llm_cache_share_answer"]))
D("llm_cost_auto_schema", G, "LLM: auto + outputSchema (class S)", "USD/month", "as above",
  lambda x: _llm_usd(x, "tok_auto_schema", "s", x["llm_out_share_schema"], x["llm_cache_share_schema"]))
D("llm_cost_deep_lite", G, "LLM: deep-lite (class S)", "USD/month", "as above",
  lambda x: _llm_usd(x, "tok_deep_lite", "s", x["llm_out_share_deep_lite"], x["llm_cache_share_deep_lite"]))
D("llm_cost_deep", G, "LLM: deep (class S; llm_m_share_deep on class M)", "USD/month", "(1 − m) × S + m × M",
  lambda x: (1 - x["llm_m_share_deep"]) * _llm_usd(x, "tok_deep", "s", x["llm_out_share_deep"], x["llm_cache_share_deep"])
  + x["llm_m_share_deep"] * _llm_usd(x, "tok_deep", "m", x["llm_out_share_deep"], x["llm_cache_share_deep"]))
D("llm_cost_agent", G, "LLM: Agent (S, F share on class F)", "USD/month", "(1 − f) × S + f × F",
  lambda x: (1 - x["llm_f_share_agent"]) * _llm_usd(x, "tok_agent", "s", x["llm_out_share_agent"], x["llm_cache_share_agent"])
  + x["llm_f_share_agent"] * _llm_usd(x, "tok_agent", "f", x["llm_out_share_agent"], x["llm_cache_share_agent"]))
D("llm_cost_websets", G, "LLM: Websets (small on the self-hosted lane; escalations on class M external)", "USD/month",
  "tok_small × s/month ÷ 10⁶ × SH rate + tok_large × … × rate_M",
  lambda x: x["tok_websets_small"] * SMON(x) / 1e6 * ((1 - x["llm_out_share_websets"]) * ((1 - x["llm_cache_share_websets"])
                                                                                          + x["llm_cache_share_websets"] * x["sh_cache_cost_frac"]) * x["sh_in_usd_mtok"]
                                                      + x["llm_out_share_websets"] * x["sh_out_usd_mtok"])
  + _llm_usd(x, "tok_websets_large", "m", x["llm_out_share_websets"], x["llm_cache_share_websets"]))
D("llm_cost_monitors", G, "LLM: Monitors (class S, batch)", "USD/month", "rate_S × llm_batch_mult",
  lambda x: _llm_usd(x, "tok_monitors", "s", x["llm_out_share_monitors"], x["llm_cache_share_monitors"], x["llm_batch_mult"]))
D("llm_cost_summaries", G, "LLM: Contents summaries (class S)", "USD/month", "as above",
  lambda x: _llm_usd(x, "tok_summaries", "s", x["llm_out_share_summaries"], x["llm_cache_share_summaries"]))
LLMC = ("llm_cost_answer", "llm_cost_auto_schema", "llm_cost_deep_lite", "llm_cost_deep", "llm_cost_agent", "llm_cost_websets",
        "llm_cost_monitors", "llm_cost_summaries")
D("cost_llm_month", G, "LLM tokens, D3 routing (pinned price book)", "USD/month", "Σ llm_cost_*", lambda x: sum(x[c] for c in LLMC))
D("llm_usd_per_mtok_blended", G, "Blended LLM price per 10⁶ tokens", "USD/10⁶ tok", "cost_llm_month ÷ (tokens/month ÷ 10⁶)",
  lambda x: x["cost_llm_month"] / (x["llm_tokens_per_s"] * SMON(x) / 1e6) if x["llm_tokens_per_s"] else 0.0)

# infrastructure lines: (id, description, formula, list fn, committed multiplier fn)
INFRA = [
    ("cost_index_fleet", "Serving-index fleet", "Σ_tier nodes_all_tN × node price × hours",
     lambda x: sum(x["nodes_all_" + t] * node_attr(x, t, "usd_h") for t in TIERS) * x["hours_per_month"],
     lambda x: sum(x["nodes_all_" + t] * node_attr(x, t, "usd_h") * commit_mult(x, "index", "ssd" if x["ssd_tier_" + t] > 0 else "ram")
                   for t in TIERS) * x["hours_per_month"]),
    ("cost_ke_fleet", "KE query fleet (hot set)", "ke_nodes_all × ram_node_usd_h × hours",
     lambda x: x["ke_nodes_all"] * x["ram_node_usd_h"] * x["hours_per_month"], lambda x: commit_mult(x, "ke", "ram")),
    ("cost_ke_warm", "KE warm tier (product; NVMe nodes)", "ke_warm_nodes_all × ssd_node_usd_h × hours",
     lambda x: x["ke_warm_nodes_all"] * x["ssd_node_usd_h"] * x["hours_per_month"], lambda x: commit_mult(x, "ke", "ssd")),
    ("cost_ke_batch", "KE ER + truth CPU nodes, weekly runs and evaluation compute", "(er_cpu_nodes + truth_cpu_nodes) × cpu price × hours + runs + eval",
     lambda x: (x["er_cpu_nodes"] + x["truth_cpu_nodes"]) * x["cpu_node_usd_h"] * x["hours_per_month"] + x["ke_batch_runs_usd_month"]
     + x["ke_eval_compute_usd_month"], lambda x: commit_mult(x, "ke", "cpu")),
    ("cost_ke_support", "KE support index on node-attached Hyperdisk Balanced (ADR-079 item 13)",
     "ke_support_provisioned_gib × hd_balanced_usd_gib_mo",
     lambda x: x["ke_support_provisioned_gib"] * x["hd_balanced_usd_gib_mo"], lambda x: 1.0),
    ("cost_ke_bases", "KE retained bases, worst case (object store standard class; DI-205)", "ke_base_bytes_retained ÷ GiB × standard",
     lambda x: x["ke_base_bytes_retained"] / GIB * x["obj_standard_usd_gib_mo"], lambda x: 1.0),
    ("cost_read_gpu", "Read-path GPUs (Q, H, L, V sub-pools + archive)", "read_gpus_provisioned × gpu_usd_h × hours",
     lambda x: x["read_gpus_provisioned"] * x["gpu_usd_h"] * x["hours_per_month"], lambda x: commit_mult(x, "read_gpu", "gpu")),
    ("cost_embed_gpu", "Write pool EMB, provisioned", "write_emb_provisioned × gpu_usd_h × hours",
     lambda x: x["write_emb_provisioned"] * x["gpu_usd_h"] * x["hours_per_month"], lambda x: commit_mult(x, "write_gpu", "gpu")),
    ("cost_ke_gpu", "Write pool EXT (claim extraction), provisioned", "write_ext_provisioned × gpu_usd_h × hours",
     lambda x: x["write_ext_provisioned"] * x["gpu_usd_h"] * x["hours_per_month"], lambda x: commit_mult(x, "write_gpu", "gpu")),
    ("cost_other_write_gpu", "Write pool CLS + resolve, provisioned", "(write_cls + write_resolve) × gpu_usd_h × hours",
     lambda x: (x["write_cls_provisioned"] + x["write_resolve_provisioned"]) * x["gpu_usd_h"] * x["hours_per_month"],
     lambda x: commit_mult(x, "write_gpu", "gpu")),
    ("cost_render_fleet", "Render fleet", "render_nodes × cpu_node_usd_h × hours",
     lambda x: x["render_nodes"] * x["cpu_node_usd_h"] * x["hours_per_month"], lambda x: commit_mult(x, "render", "cpu")),
    ("cost_cpu_fleets", "Egress gateway (page, user, subresource) + processing + API gateway fleets", "(egress + proc + API gateway nodes) × cpu price × hours",
     lambda x: (x["egress_gateway_nodes_provisioned"] + x["proc_nodes"]
                + math.ceil(x["exec_peak"] * x["gateway_cpu_ms"] / 1000 / (x["cpu_node_vcpu"] * x["cpu_util"])))
     * x["cpu_node_usd_h"] * x["hours_per_month"], lambda x: commit_mult(x, "cpu", "cpu")),
    ("cost_kv_fleet", "Crawl-state KV fleet (storage-dense NVMe nodes)", "kv_nodes × dense_node_usd_h × hours",
     lambda x: x["kv_nodes"] * x["dense_node_usd_h"] * x["hours_per_month"], lambda x: commit_mult(x, "kv", "dense")),
    ("cost_history", "Crawl-history storage (+ PUTs + Snapshot cold-class read fees, v4; REQ-E1-14)",
     "hot ÷ GiB × standard + cold ÷ GiB × cold × max(1, cold_min_days ÷ cold residency) + growth ÷ pack × 30.4 × PUT price + cost_snapshot_cold_reads",
     lambda x: x["history_hot_bytes"] / GIB * x["obj_standard_usd_gib_mo"]
     + x["history_cold_bytes"] / GIB * x["obj_cold_usd_gib_mo"] * _cold_proration(x)
     + x["history_growth_per_day"] / x["object_pack_bytes"] * (x["hours_per_month"] / 24) * x["obj_put_usd_per_1k"] / 1000
     + x["cost_snapshot_cold_reads"], lambda x: 1.0),
    ("cost_content", "Content store (chosen class) + cache nodes", "chosen class + ⌈content_cache_region ÷ dense NVMe⌉ × regions × dense price × hours",
     lambda x: (x["cost_content_storage_zonal"] if x["content_class_zonal"] >= 1 else x["cost_content_storage_std"])
     + math.ceil(x["content_cache_region"] / (x["dense_node_tb"] * 1e12 * x["node_ssd_usable"])) * x["regions_read"]
     * x["dense_node_usd_h"] * x["hours_per_month"], None),
    ("cost_other_storage", "Frontier cold + KE tables + vendor raw (standard class)", "(frontier_cold + ke_tables + vendor_raw) ÷ GiB × standard",
     lambda x: (x["frontier_cold_bytes"] + x["ke_table_bytes"] + x["vendor_raw_bytes"]) / GIB * x["obj_standard_usd_gib_mo"], lambda x: 1.0),
    ("cost_replication", "Cross-region transfer (segments + content + claims)", "repl_bytes_per_day × days ÷ GiB × price × (regions_read − 1)",
     lambda x: x["repl_bytes_per_day"] * (x["hours_per_month"] / 24) / GIB * x["inter_region_usd_gib"] * max(0, x["regions_read"] - 1), lambda x: 1.0),
    ("cost_platform_fees", "Managed Kubernetes cluster fees (GKE Standard)", "gke_cluster_usd_h × gke_clusters_per_region × regions_read × hours",
     lambda x: x["gke_cluster_usd_h"] * x["gke_clusters_per_region"] * x["regions_read"] * x["hours_per_month"], lambda x: 1.0),
]
D("cost_content_storage_std", G, "Content store, standard class: storage + GETs", "USD/month",
  "content_store_all ÷ GiB × standard + content_gets × s/month ÷ 1000 × GET price",
  lambda x: x["content_store_all"] / GIB * x["obj_standard_usd_gib_mo"]
  + x["content_gets_per_s"] * x["hours_per_month"] * 3600 / 1000 * x["obj_get_usd_per_1k"])
D("cost_content_storage_zonal", G, "Content store, zonal high-performance class: storage + GETs + retrieval", "USD/month",
  "content_store_all ÷ GiB × zonal + GETs × zonal GET + GET bytes ÷ GiB × retrieval",
  lambda x: x["content_store_all"] / GIB * x["obj_zonal_usd_gib_mo"]
  + x["content_gets_per_s"] * x["hours_per_month"] * 3600 / 1000 * x["obj_zonal_get_usd_per_1k"]
  + x["content_gets_per_s"] * x["hours_per_month"] * 3600 * x["content_bytes_per_doc"] / GIB * x["obj_zonal_retrieval_usd_gib"])


def _cold_proration(x):
    """ADR-055 §7: bytes deleted before the cold class's minimum duration are billed to it."""
    residency = x["history_retention_days"] - x["history_hot_days"]
    return max(1.0, x["obj_cold_min_days"] / residency) if residency > 0 else 1.0


def _content_committed(x):
    nodes = math.ceil(x["content_cache_region"] / (x["dense_node_tb"] * 1e12 * x["node_ssd_usable"])) * x["regions_read"]
    cache = nodes * x["dense_node_usd_h"] * x["hours_per_month"]
    store = x["cost_content"] - cache
    return store + cache * commit_mult(x, "kv", "dense")


for _id, _d, _f, _fn, _cm in INFRA:
    D(_id, G, _d, "USD/month", _f, _fn)
COSTS = tuple(i for i, _, _, _, _ in INFRA)
D("cost_infra_base", G, "Infrastructure before the telemetry ceiling (list)", "USD/month", "Σ infrastructure lines",
  lambda x: sum(x[c] for c in COSTS))
D("cost_telemetry", G, "Telemetry compute, budgeted at its ceiling (53_K2 NFR3)", "USD/month", "telemetry_share_max × cost_infra_base",
  lambda x: x["telemetry_share_max"] * x["cost_infra_base"])
D("cost_total_ex_llm", G, "Infrastructure total, excluding LLM tokens and people (list)", "USD/month", "cost_infra_base + cost_telemetry",
  lambda x: x["cost_infra_base"] + x["cost_telemetry"])
for _id, _d, _f, _fn, _cm in INFRA:
    if _id == "cost_content":
        D(_id + "_committed", G, _d + " (committed)", "USD/month", "storage at list; cache nodes at the KV portfolio", _content_committed)
    elif _id == "cost_index_fleet":
        D(_id + "_committed", G, _d + " (committed)", "USD/month", "per node class at the index portfolio", _cm)
    else:
        D(_id + "_committed", G, _d + " (committed)", "USD/month", "%s × portfolio multiplier" % _id, lambda x, i=_id, m=_cm: x[i] * m(x))
D("cost_total_ex_llm_committed", G, "Infrastructure total at the ADR-057 portfolio (telemetry ceiling on the committed base)", "USD/month",
  "Σ *_committed × (1 + telemetry_share_max)", lambda x: sum(x[c + "_committed"] for c in COSTS) * (1 + x["telemetry_share_max"]))
D("cost_total_ex_llm_1yr", G, "Infrastructure total if every non-GPU fleet were 1-year only (ADR-057 §4 sensitivity)", "USD/month",
  "non-GPU node lines × 1-year multiplier + GPU lines at the D2 mix + storage/transfer at list",
  lambda x: (sum(x["nodes_all_" + t] * node_attr(x, t, "usd_h") * x[("ssd" if x["ssd_tier_" + t] > 0 else "ram") + "_r1_mult"] for t in TIERS)
             * x["hours_per_month"] + x["cost_ke_fleet"] * x["ram_r1_mult"] + x["cost_ke_warm"] * x["ssd_r1_mult"]
             + x["cost_ke_batch"] * x["cpu_r1_mult"] + x["cost_render_fleet"] * x["cpu_r1_mult"] + x["cost_cpu_fleets"] * x["cpu_r1_mult"]
             + x["cost_kv_fleet"] * x["dense_r1_mult"] + x["cost_read_gpu_committed"] + x["cost_embed_gpu_committed"] + x["cost_ke_gpu_committed"]
             + x["cost_other_write_gpu_committed"] + x["cost_history"] + x["cost_content"] + x["cost_other_storage"] + x["cost_replication"]
             + x["cost_platform_fees"] + x["cost_ke_support"] + x["cost_ke_bases"])
  * (1 + x["telemetry_share_max"]))


def _flex_total(x):
    """The ADR-057 portfolio with compute flexible (spend-based) CUD rates on every non-GPU class (A3 is not eligible)."""
    y = dict(x)
    for n in ("cpu", "ram", "ssd", "dense"):
        y[n + "_r1_mult"], y[n + "_r3_mult"] = x["flex_r1_mult"], x["flex_r3_mult"]
    tot = 0.0
    for _id, _d, _f, _fn, _cm in INFRA:
        tot += _content_committed(y) if _id == "cost_content" else _cm(y) if _id == "cost_index_fleet" else y[_id] * _cm(y)
    return tot * (1 + x["telemetry_share_max"])


D("cost_total_ex_llm_flex", G, "Infrastructure total at the ADR-057 shares on compute flexible (spend-based) CUDs (scenario)", "USD/month",
  "as cost_total_ex_llm_committed with flex_r1_mult / flex_r3_mult on CPU, RAM and NVMe classes; GPUs resource-based", _flex_total)
D("cost_total_with_llm", G, "Total COGS, list (infrastructure + LLM; excludes people)", "USD/month", "cost_total_ex_llm + cost_llm_month",
  lambda x: x["cost_total_ex_llm"] + x["cost_llm_month"])
D("cost_total_with_llm_committed", G, "Total COGS, committed", "USD/month", "cost_total_ex_llm_committed + cost_llm_month",
  lambda x: x["cost_total_ex_llm_committed"] + x["cost_llm_month"])
D("llm_share_of_total", G, "LLM share of total COGS, list", "fraction", "cost_llm_month ÷ cost_total_with_llm",
  lambda x: x["cost_llm_month"] / x["cost_total_with_llm"])
D("cost_per_1k_requests", G, "Infrastructure cost per 1,000 external requests (excl. LLM; list)", "USD/1k req",
  "cost_total_ex_llm ÷ (ext_req_per_s × hours × 3,600) × 1,000",
  lambda x: x["cost_total_ex_llm"] / (x["ext_req_per_s"] * SMON(x)) * 1000)
D("cost_per_1k_requests_with_llm", G, "Total COGS per 1,000 external requests, list", "USD/1k req",
  "cost_total_with_llm ÷ requests/month × 1,000", lambda x: x["cost_total_with_llm"] / (x["ext_req_per_s"] * SMON(x)) * 1000)
D("cost_per_1k_requests_committed", G, "Total COGS per 1,000 external requests, committed", "USD/1k req",
  "cost_total_with_llm_committed ÷ requests/month × 1,000",
  lambda x: x["cost_total_with_llm_committed"] / (x["ext_req_per_s"] * SMON(x)) * 1000)
D("ke_cost_per_1k_queries", G, "KE serving cost per 1,000 KE queries, list (hot fleet + warm tier + support index; REQ-A5-06)", "USD/1k queries",
  "(cost_ke_fleet + cost_ke_warm + cost_ke_support) ÷ (ke_qps_total × hours × 3,600) × 1,000",
  lambda x: (x["cost_ke_fleet"] + x["cost_ke_warm"] + x["cost_ke_support"]) / (x["ke_qps_total"] * SMON(x)) * 1000
  if x["ke_qps_total"] else 0.0)
D("ke_cost_per_1k_queries_hot", G, "KE hot fleet alone per 1,000 KE queries, list", "USD/1k queries",
  "cost_ke_fleet ÷ (ke_qps_total × hours × 3,600) × 1,000",
  lambda x: x["cost_ke_fleet"] / (x["ke_qps_total"] * SMON(x)) * 1000 if x["ke_qps_total"] else 0.0)
for _k, _m in (("answer", "answer"), ("deep_lite", "deep_lite"), ("deep", "deep")):
    D("unit_req_%s_llm" % _k, G, "LLM cost per 10³ %s requests (CT-373 LLM layer)" % _k, "USD/10³", "llm_cost ÷ requests/month × 1,000",
      lambda x, k=_k: x["llm_cost_" + k] / (x["req_" + k] * SMON(x)) * 1000 if x["req_" + k] else 0.0)
for _k in ("lite", "auto", "deep_lite", "deep", "answer", "contents_page_type", "monitor"):
    D("ceiling_%s_p50_per_1k" % _k, G, "COGS ceiling p50 per 10³, %s (CT-375 = list × rho_mean)" % _k, "USD/10³",
      "list_%s_per_1k × rho_mean" % _k, lambda x, k=_k: x["list_%s_per_1k" % k] * x["rho_mean"])
    D("ceiling_%s_p99_per_1k" % _k, G, "COGS ceiling p99 per 10³, %s (list × rho_cap)" % _k, "USD/10³",
      "list_%s_per_1k × rho_cap" % _k, lambda x, k=_k: x["list_%s_per_1k" % k] * x["rho_cap"])

# 12 Hand-offs and scenario columns ------------------------------------------------------------
G = "12 K-stream hand-offs, human effort and the US standby scenario (ADR-054 §6; ADR-056; ADR-063)"
D("k1_judge_tokens_per_gate", G, "Judge tokens per incremental gate", "tokens",
  "k1_gated_slices × k1_queries_per_slice × k1_new_doc_frac × k1_new_docs_per_query × k1_judge_tokens_per_pair",
  lambda x: x["k1_gated_slices"] * x["k1_queries_per_slice"] * x["k1_new_doc_frac"] * x["k1_new_docs_per_query"] * x["k1_judge_tokens_per_pair"])
D("k1_judge_usd_per_gate_s", G, "Judge cost per incremental gate on class S (o = 0.05, c = 0.3)", "USD", "tokens ÷ 10⁶ × rate_S",
  lambda x: x["k1_judge_tokens_per_gate"] / 1e6 * llm_rate(x, "s", 0.05, 0.3))
D("k1_judge_usd_per_gate_f", G, "Judge cost per incremental gate on class F (o = 0.08, c = 0.6)", "USD", "tokens ÷ 10⁶ × rate_F",
  lambda x: x["k1_judge_tokens_per_gate"] / 1e6 * llm_rate(x, "f", 0.08, 0.6))
D("k1_frames_usd_month", G, "Retained evaluation frames, cold", "USD/month", "k1_frames_retained × k1_frame_usd_month",
  lambda x: x["k1_frames_retained"] * x["k1_frame_usd_month"])
D("adapter_usd_month", G, "Comparison adapter (0 runs by default; ADR-062)", "USD/month", "adapter_runs_per_month × 0 (unpriced; zero by default)",
  lambda x: x["adapter_runs_per_month"] * 0.0)
D("human_hours_per_day_total", G, "Human effort, steady state: K1 + F6 + F3 reviews + K3 removal review (ADR-063)", "h/day",
  "k1 + f6 + f3_reviews × f3_review_min ÷ 60 + removal_requests × review_min ÷ 60 ÷ 30.4",
  lambda x: x["k1_label_hours_per_day"] + x["f6_label_hours_per_day"] + x["f3_reviews_per_day"] * x["f3_review_min"] / 60
  + x["removal_requests_reviewed_month"] * x["review_min_per_request"] / 60 / (x["hours_per_month"] / 24))


def _ke_support_usd(x, hot_replicas, warm_replicas):
    """v4 (ADR-079 item 13): Hyperdisk Balanced for the support index of extra KE replicas; no commitment applies."""
    b = x["ke_support_index_bytes"] * ((1 - x["ke_warm_share"]) * hot_replicas + x["ke_warm_share"] * warm_replicas)
    return b / x["node_ssd_usable"] / GIB * x["hd_balanced_usd_gib_mo"]


def _standby(x, committed):
    def m(fleet, node):
        return commit_mult(x, fleet, node) if committed else 1.0
    idx = sum(x["nodes_" + t] * x["min_replicas_secondary"] * node_attr(x, t, "usd_h")
              * m("index", "ssd" if x["ssd_tier_" + t] > 0 else "ram") for t in TIERS)
    ke = x["ke_nodes_per_replica"] * x["min_replicas_secondary"] * x["ram_node_usd_h"] * m("ke", "ram") \
        + x["ke_warm_replicas_secondary"] * x["ssd_node_usd_h"] * m("ke", "ssd")
    gpu = _read_region(x, 1 - x["region_share_primary"], x["gpu_min_secondary"]) * x["gpu_usd_h"] * m("read_gpu", "gpu")
    cache = math.ceil(x["content_cache_region"] / (x["dense_node_tb"] * 1e12 * x["node_ssd_usable"])) * x["dense_node_usd_h"] * m("kv", "dense")
    hourly = (idx + ke + gpu + cache) * x["hours_per_month"]
    store = x["content_store_region"] / GIB * x["obj_standard_usd_gib_mo"]
    xfer = x["repl_bytes_per_day"] * (x["hours_per_month"] / 24) / GIB * x["inter_region_usd_gib"]
    ke_v4 = _ke_support_usd(x, x["min_replicas_secondary"], x["ke_warm_replicas_secondary"]) \
        + x["ke_bases_retained"] * (x["ke_hot_bytes"] + x["ke_support_index_bytes"]) / GIB * x["obj_standard_usd_gib_mo"]
    return hourly + store + xfer + ke_v4


D("scenario_us_standby_list", G, "Scenario column (outside the base): one more US read region at second-region sizing, list", "USD/month",
  "secondary-region index replicas + KE + warm + read GPUs + content region + cache + transfer + KE support volumes and one region's bases (v4)",
  lambda x: _standby(x, False) if secondary(x) else 0.0)
D("scenario_us_standby_committed", G, "Scenario column: one more US read region at second-region sizing, committed", "USD/month", "as above at the portfolio",
  lambda x: _standby(x, True) if secondary(x) else 0.0)


def _home_peak(x, committed):
    """ADR-056 / ADR-074 99.99% path: the increment that sizes the second region (us-east4) to the home region's read side."""
    def m(fleet, node):
        return commit_mult(x, fleet, node) if committed else 1.0
    idx = sum(x["nodes_" + t] * (x["replicas_primary_" + t] - x["replicas_secondary_" + t]) * node_attr(x, t, "usd_h")
              * m("index", "ssd" if x["ssd_tier_" + t] > 0 else "ram") for t in TIERS)
    ke = x["ke_nodes_per_replica"] * (x["ke_replicas_primary"] - x["ke_replicas_secondary"]) * x["ram_node_usd_h"] * m("ke", "ram") \
        + (x["ke_warm_replicas_primary"] - x["ke_warm_replicas_secondary"]) * x["ssd_node_usd_h"] * m("ke", "ssd")
    gpu = (x["read_gpus_primary"] - x["read_gpus_secondary"]) * x["gpu_usd_h"] * m("read_gpu", "gpu")
    ke_v4 = _ke_support_usd(x, x["ke_replicas_primary"] - x["ke_replicas_secondary"],
                            x["ke_warm_replicas_primary"] - x["ke_warm_replicas_secondary"])
    return (idx + ke + gpu) * x["hours_per_month"] + ke_v4


D("scenario_secondary_home_peak_list", G, "Scenario column (99.99% path): size us-east4 to the home read side, increment, list", "USD/month",
  "(index replicas, KE and warm replicas, read GPUs: primary − secondary) × prices × hours + their KE support volumes (v4)",
  lambda x: _home_peak(x, False) if secondary(x) else 0.0)
D("scenario_secondary_home_peak_committed", G, "Scenario column (99.99% path): the same increment, committed", "USD/month",
  "as above at the portfolio", lambda x: _home_peak(x, True) if secondary(x) else 0.0)
D("kv_lookups_per_s", G, "Crawl-state exact lookups/s (mean; 60_X3 N4 scaled by attempts)", "lookups/s", "attempts_per_s × kv_lookups_per_attempt",
  lambda x: x["attempts_per_s"] * x["kv_lookups_per_attempt"])
D("kv_writes_per_s", G, "Crawl-state writes/s (mean; 60_X3 N4 scaled by attempts)", "writes/s", "attempts_per_s × kv_writes_per_attempt",
  lambda x: x["attempts_per_s"] * x["kv_writes_per_attempt"])
D("kv_bt_nodes_storage", G, "Bigtable nodes per cluster for storage (H2)", "nodes", "⌈kv_state_bytes ÷ (bt_node_ssd_tib × 2⁴⁰ × bt_storage_target)⌉",
  lambda x: math.ceil(x["kv_state_bytes"] / (x["bt_node_ssd_tib"] * 2.0 ** 40 * x["bt_storage_target"])))
D("kv_bt_nodes_throughput", G, "Bigtable nodes per cluster for throughput at fetch peak (H2)", "nodes",
  "⌈(lookups ÷ bt_reads_per_node + writes × bt_cas_write_factor ÷ bt_writes_per_node) × fetch_peak_factor ÷ bt_cpu_target⌉",
  lambda x: math.ceil((x["kv_lookups_per_s"] / x["bt_reads_per_node"] + x["kv_writes_per_s"] * x["bt_cas_write_factor"] / x["bt_writes_per_node"])
                      * x["fetch_peak_factor"] / x["bt_cpu_target"]))
D("kv_bt_nodes", G, "Bigtable nodes per cluster (H2)", "nodes", "max(storage, throughput)",
  lambda x: max(x["kv_bt_nodes_storage"], x["kv_bt_nodes_throughput"]))
D("scenario_kv_bigtable_list", G, "Scenario (H2): crawl-state KV on Bigtable, list", "USD/month",
  "bt_clusters × (kv_bt_nodes × bt_node_usd_h × hours + kv_state_bytes ÷ GiB × bt_ssd_usd_gib_mo)",
  lambda x: x["bt_clusters"] * (x["kv_bt_nodes"] * x["bt_node_usd_h"] * x["hours_per_month"] + x["kv_state_bytes"] / GIB * x["bt_ssd_usd_gib_mo"]))
D("scenario_kv_bigtable_committed", G, "Scenario (H2): crawl-state KV on Bigtable, nodes at the KV fleet's 3-year/1-year shares", "USD/month",
  "bt_clusters × (nodes × price × hours × (r3 share × bt_node_r3_mult + r1 share × bt_node_r1_mult + rest) + storage at list)",
  lambda x: x["bt_clusters"] * (x["kv_bt_nodes"] * x["bt_node_usd_h"] * x["hours_per_month"]
                                * (x["commit_kv_r3"] * x["bt_node_r3_mult"] + x["commit_kv_r1"] * x["bt_node_r1_mult"]
                                   + (1 - x["commit_kv_r3"] - x["commit_kv_r1"]))
                                + x["kv_state_bytes"] / GIB * x["bt_ssd_usd_gib_mo"]))
D("scenario_write_gpu_flexstart", G, "Scenario: write-pool spot share on DWS flex-start instead of Spot (committed write GPUs)", "USD/month",
  "write GPU committed lines − write GPU-hours × commit_write_gpu_spot × (gpu_spot_mult × gpu_usd_h − gpu_flexstart_usd_h)",
  lambda x: x["cost_embed_gpu_committed"] + x["cost_ke_gpu_committed"] + x["cost_other_write_gpu_committed"]
  - (x["cost_embed_gpu"] + x["cost_ke_gpu"] + x["cost_other_write_gpu"]) / x["gpu_usd_h"] * x["commit_write_gpu_spot"]
  * (x["gpu_spot_mult"] * x["gpu_usd_h"] - x["gpu_flexstart_usd_h"]))

# 13 Budgets -----------------------------------------------------------------------------------
G = "13 Latency and freshness budget checks (critical-path p50 allocations; percentiles do not add)"
D("bud_auto_sum", G, "auto p50 critical-path allocation, total", "ms", "Σ bud_auto_*", lambda x: prefix_sum(x, "bud_auto_"))
D("bud_auto_slack", G, "auto p50 slack against slo_auto_p50", "ms", "slo_auto_p50 − bud_auto_sum", lambda x: x["slo_auto_p50"] - x["bud_auto_sum"])
D("bud_lite_sum", G, "lite p50 critical-path allocation, total", "ms", "Σ bud_lite_*", lambda x: prefix_sum(x, "bud_lite_"))
D("bud_lite_slack", G, "lite p50 slack against slo_lite_p50", "ms", "slo_lite_p50 − bud_lite_sum", lambda x: x["slo_lite_p50"] - x["bud_lite_sum"])
D("bud_l1_sum", G, "L1i crawl→retrievable p50 allocation incl. reserve, total (ADR-010)", "s", "Σ bud_l1_*", lambda x: prefix_sum(x, "bud_l1_"))
D("bud_l1_slack", G, "L1i p50 slack against slo_l1_p50_s (the reserve line is the explicit slack)", "s", "slo_l1_p50_s − bud_l1_sum",
  lambda x: x["slo_l1_p50_s"] - x["bud_l1_sum"])
D("heavy_rerank_gpu_ms", G, "Heavy-rerank GPU compute per auto execution (one GPU)", "ms",
  "cands_heavy_auto × tokens_heavy_pair × heavy_fpt ÷ (gpu_peak_flops × read_mfu_heavy) × 1000",
  lambda x: x["cands_heavy_auto"] * x["tokens_heavy_pair"] * x["heavy_fpt"] / (x["gpu_peak_flops"] * x["read_mfu_heavy"]) * 1000)
D("light_rerank_gpu_ms", G, "Light-rerank GPU compute per auto execution (one GPU; window over-fetch)", "ms",
  "cands_light_auto × fuse_window_factor × tokens_light_pair × light_fpt ÷ (gpu_peak_flops × read_mfu_light) × 1000",
  lambda x: x["cands_light_auto"] * x["fuse_window_factor"] * x["tokens_light_pair"] * x["light_fpt"]
  / (x["gpu_peak_flops"] * x["read_mfu_light"]) * 1000)
D("highlight_gpu_ms_per_request", G, "Highlight GPU compute per auto request (10 results × windows × 256)", "ms",
  "results_per_search × hl_windows_per_doc × tokens_light_pair × light_fpt ÷ (gpu_peak_flops × read_mfu_light) × 1000",
  lambda x: x["results_per_search"] * x["hl_windows_per_doc"] * x["tokens_light_pair"] * x["light_fpt"]
  / (x["gpu_peak_flops"] * x["read_mfu_light"]) * 1000)

# 14 Removal and purge (v4) --------------------------------------------------------------------
G = "14 Removal volume and purge rewrite (ADR-078 item 11; DI-272…276; 70_X10 D8; 28_E5 D11)"
MDAYS = lambda x: x["hours_per_month"] / 24  # days per 730 h month
D("removal_urls_per_cycle", G, "Removed URLs per purge cycle", "URLs", "removal_urls_per_month × purge_cycle_days ÷ (hours ÷ 24)",
  lambda x: x["removal_urls_per_month"] * x["purge_cycle_days"] / MDAYS(x))
D("removal_urls_per_week", G, "Removed URLs per week", "URLs", "removal_urls_per_month × 7 ÷ (hours ÷ 24)",
  lambda x: x["removal_urls_per_month"] * 7 / MDAYS(x))
D("t2_segment_docs", G, "Docs per T2 base segment at the G5 RAM cap", "docs", "t2_base_segment_ram_gb × 10⁹ ÷ ram_per_doc_t2",
  lambda x: x["t2_base_segment_ram_gb"] * 1e9 / x["ram_per_doc_t2"])
D("removals_per_t2_segment_week", G, "Removals landing in one T2 base segment per week (uniform over the served set)", "URLs",
  "removal_urls_per_week × t2_segment_docs ÷ served_docs", lambda x: x["removal_urls_per_week"] * x["t2_segment_docs"] / x["served_docs"])
D("purge_force_deadline_days", G, "Forced-compaction deadline D_force (replaces DI-272's literal 20)", "days",
  "rm2_days − pin_retention_days − purge_gc_delay_h ÷ 24 − purge_verify_days",
  lambda x: x["rm2_days"] - x["pin_retention_days"] - x["purge_gc_delay_h"] / 24 - x["purge_verify_days"])
D("t2_natural_compaction_days", G, "Natural T2 base compaction interval (dead-entry threshold ÷ growth)", "days",
  "t2_dead_threshold ÷ t2_dead_growth_per_day", lambda x: x["t2_dead_threshold"] / x["t2_dead_growth_per_day"])
D("docs_fragment_compaction_days", G, "Natural `docs` fragment compaction interval", "days",
  "docs_fragment_dead_threshold ÷ docs_fragment_churn_per_day",
  lambda x: x["docs_fragment_dead_threshold"] / x["docs_fragment_churn_per_day"])
D("purge_delete_lag_days_mean", G, "Logical-delete lag before a purge can ride a compaction, mean", "days",
  "purge_cycle_days ÷ 2 + purge_pack_rewrite_days", lambda x: x["purge_cycle_days"] / 2 + x["purge_pack_rewrite_days"])
D("purge_delete_lag_days_max", G, "Logical-delete lag, worst case", "days", "purge_cycle_days + purge_pack_rewrite_days",
  lambda x: x["purge_cycle_days"] + x["purge_pack_rewrite_days"])
D("purge_compaction_interval_days_mean", G, "Effective T2 base compaction interval under purge deadlines, mean lag", "days",
  "min(t2_natural_compaction_days, purge_force_deadline_days − purge_delete_lag_days_mean)",
  lambda x: min(x["t2_natural_compaction_days"], x["purge_force_deadline_days"] - x["purge_delete_lag_days_mean"]))
D("purge_compaction_interval_days_min", G, "Effective T2 base compaction interval, worst-case lag", "days",
  "min(t2_natural_compaction_days, purge_force_deadline_days − purge_delete_lag_days_max)",
  lambda x: min(x["t2_natural_compaction_days"], x["purge_force_deadline_days"] - x["purge_delete_lag_days_max"]))
D("purge_extra_rewrite_bytes_mean", G, "Deadline-advanced T2 rewrite bytes/day per copy, mean lag", "bytes/day",
  "(ram_tier_t2 + ssd_tier_t2) × (1 ÷ interval_mean − 1 ÷ t2_natural_compaction_days)",
  lambda x: (x["ram_tier_t2"] + x["ssd_tier_t2"]) * (1 / x["purge_compaction_interval_days_mean"] - 1 / x["t2_natural_compaction_days"]))
D("purge_extra_rewrite_bytes_max", G, "Deadline-advanced T2 rewrite bytes/day per copy, worst-case lag", "bytes/day",
  "(ram_tier_t2 + ssd_tier_t2) × (1 ÷ interval_min − 1 ÷ t2_natural_compaction_days)",
  lambda x: (x["ram_tier_t2"] + x["ssd_tier_t2"]) * (1 / x["purge_compaction_interval_days_min"] - 1 / x["t2_natural_compaction_days"]))
D("purge_extra_rewrite_share_max", G, "Worst-case advanced rewrite as a share of seg_written_bytes_per_day (alarm at 0.10)", "fraction",
  "purge_extra_rewrite_bytes_max ÷ seg_written_bytes_per_day",
  lambda x: x["purge_extra_rewrite_bytes_max"] / x["seg_written_bytes_per_day"] if x["seg_written_bytes_per_day"] else 0.0)
D("purge_forced_all_bytes_per_day", G, "Rejected alternative: force every touched segment each cycle (whole index image per copy)", "bytes/day",
  "served_docs × index_bytes_per_doc_avg ÷ purge_cycle_days",
  lambda x: x["served_docs"] * x["index_bytes_per_doc_avg"] / x["purge_cycle_days"])
D("purge_pack_rewrite_bytes_month", G, "History pack bytes copied server-side by purges per month, upper bound (one pack per record)", "bytes",
  "removal_urls_per_month × purge_obs_per_removed_url × object_pack_bytes",
  lambda x: x["removal_urls_per_month"] * x["purge_obs_per_removed_url"] * x["object_pack_bytes"])

# 15 Tenant-private corpora (v4 scenario) -------------------------------------------------------
G = "15 Tenant-private corpora: scenario column outside the base (ADR-077; DI-X9-1…17; hypothetical populations)"
CORPUS_CLASSES = ("small", "median", "large")


def _corpus_class(x, c):
    """(corpora in class c, mean docs, is_nvme) for one size class (DI-X9-2, DI-X9-7)."""
    mean = x["corpus_docs_" + c]
    return x["corpora_active"] * x["corpus_share_" + c], mean, mean >= x["corpus_profile_threshold_docs"]


def _corpus_alloc(x, nvme):
    """RAM allocated per copy for one profile: max(bytes, the per-replica floor) per corpus (DI-X9-13)."""
    tot = 0.0
    for c in CORPUS_CLASSES:
        n, mean, is_nvme = _corpus_class(x, c)
        if is_nvme == nvme:
            tot += n * max(mean * x["ram_per_doc_t1" if nvme else "ram_per_doc_t0"], x["corpus_min_alloc_gib"] * GIB)
    return tot


def _corpus_docs(x, nvme):
    return sum(n * mean for n, mean, v in (_corpus_class(x, c) for c in CORPUS_CLASSES) if v == nvme)


D("corpus_docs_total", G, "Tenant corpus docs, all tenants (DI-X9-3)", "docs", "corpora_active × Σ_class share × mean docs",
  lambda x: _corpus_docs(x, False) + _corpus_docs(x, True))
D("corpus_docs_ram_profile", G, "Corpus docs in classes below the profile threshold (T0 layout)", "docs",
  "Σ classes with mean < corpus_profile_threshold_docs", lambda x: _corpus_docs(x, False))
D("corpus_docs_nvme_profile", G, "Corpus docs in classes at or above the threshold (T1 layout)", "docs",
  "Σ classes with mean ≥ corpus_profile_threshold_docs", lambda x: _corpus_docs(x, True))
D("corpus_ram_bytes_per_copy", G, "Corpus index RAM per copy, bytes only (no floor)", "bytes",
  "docs_ram_profile × ram_per_doc_t0 + docs_nvme_profile × ram_per_doc_t1",
  lambda x: x["corpus_docs_ram_profile"] * x["ram_per_doc_t0"] + x["corpus_docs_nvme_profile"] * x["ram_per_doc_t1"])
D("corpus_ssd_bytes_per_copy", G, "Corpus index NVMe per copy (T1 layout classes)", "bytes", "docs_nvme_profile × ssd_per_doc_t1",
  lambda x: x["corpus_docs_nvme_profile"] * x["ssd_per_doc_t1"])
D("corpus_copies", G, "Corpus index copies (replicas per region × read regions)", "copies", "corpus_replicas_per_region × regions_read",
  lambda x: x["corpus_replicas_per_region"] * x["regions_read"])
D("corpus_ram_bytes_all", G, "Corpus index RAM, all copies, bytes only", "bytes", "corpus_ram_bytes_per_copy × corpus_copies",
  lambda x: x["corpus_ram_bytes_per_copy"] * x["corpus_copies"])
D("corpus_ram_alloc_ram_profile", G, "RAM allocated per copy, T0-layout classes, with the per-replica floor", "bytes",
  "Σ corpora × max(mean × ram_per_doc_t0, corpus_min_alloc_gib × GiB)", lambda x: _corpus_alloc(x, False))
D("corpus_ram_alloc_nvme_profile", G, "RAM allocated per copy, T1-layout classes, with the per-replica floor", "bytes",
  "Σ corpora × max(mean × ram_per_doc_t1, corpus_min_alloc_gib × GiB)", lambda x: _corpus_alloc(x, True))
D("corpus_pool_nodes_ram", G, "Corpus pool RAM-class nodes per region (replicas bin-packed with anti-affinity)", "nodes",
  "max(corpus_replicas_per_region, ⌈corpus_ram_alloc_ram_profile × corpus_replicas_per_region ÷ (ram_node_gib × GiB × node_ram_usable)⌉)",
  lambda x: max(x["corpus_replicas_per_region"],
                math.ceil(x["corpus_ram_alloc_ram_profile"] * x["corpus_replicas_per_region"] / (x["ram_node_gib"] * GIB * x["node_ram_usable"]))))
D("corpus_pool_nodes_nvme", G, "Corpus pool index-NVMe-class nodes per region (RAM or NVMe bound)", "nodes",
  "max(replicas, ⌈alloc_nvme_profile × replicas ÷ (ssd_node_gib × GiB × node_ram_usable)⌉, ⌈ssd bytes × replicas ÷ (ssd_node_tb × 10¹² × node_ssd_usable)⌉)",
  lambda x: max(x["corpus_replicas_per_region"],
                math.ceil(x["corpus_ram_alloc_nvme_profile"] * x["corpus_replicas_per_region"] / (x["ssd_node_gib"] * GIB * x["node_ram_usable"])),
                math.ceil(x["corpus_ssd_bytes_per_copy"] * x["corpus_replicas_per_region"] / (x["ssd_node_tb"] * 1e12 * x["node_ssd_usable"]))))
D("corpus_pool_nodes_all", G, "Corpus pool nodes, both read regions", "nodes", "(ram + nvme nodes per region) × regions_read",
  lambda x: (x["corpus_pool_nodes_ram"] + x["corpus_pool_nodes_nvme"]) * x["regions_read"])
D("corpus_max_gib_per_copy", G, "Largest corpus (corpus_docs_max, T1 layout) RAM per copy (dedicated above 256 GiB)", "GiB",
  "corpus_docs_max × ram_per_doc_t1 ÷ GiB", lambda x: x["corpus_docs_max"] * x["ram_per_doc_t1"] / GIB)
D("corpus_max_shards", G, "Shards of the largest corpus at the shard target", "shards", "⌈corpus_max_gib_per_copy ÷ corpus_shard_target_gib⌉",
  lambda x: math.ceil(x["corpus_max_gib_per_copy"] / x["corpus_shard_target_gib"]))
D("corpus_query_peak", G, "Requests/s that include corpora, at peak", "req/s", "corpus_query_share × ext_req_per_s × peak_factor",
  lambda x: x["corpus_query_share"] * x["ext_req_per_s"] * x["peak_factor"])
D("corpus_shard_rpcs_peak", G, "Corpus shard RPCs/s at peak", "RPCs/s", "corpus_query_peak × corpus_shards_per_query",
  lambda x: x["corpus_query_peak"] * x["corpus_shards_per_query"])
D("corpus_churn_docs_per_day", G, "Corpus docs changed per day", "docs/day", "corpus_docs_total × corpus_change_fraction_day",
  lambda x: x["corpus_docs_total"] * x["corpus_change_fraction_day"])
D("corpus_deletes_per_day", G, "Corpus docs deleted per day", "docs/day", "corpus_docs_total × corpus_delete_fraction_day",
  lambda x: x["corpus_docs_total"] * x["corpus_delete_fraction_day"])
D("corpus_embed_tokens_per_doc", G, "Embedding tokens per corpus doc (= the web mean; sensitivity ×3 for long docs; DI-X9-5)", "tokens",
  "embed_tokens_per_day ÷ docs_embedded_per_day", lambda x: x["embed_tokens_per_day"] / x["docs_embedded_per_day"])
D("corpus_embed_gpu_h_day", G, "Corpus embedding GPU-hours/day for churn (write-pool troughs)", "GPU-h/day",
  "corpus_churn_docs_per_day × corpus_embed_tokens_per_doc × embed_gpu_h_day ÷ embed_tokens_per_day",
  lambda x: x["corpus_churn_docs_per_day"] * x["corpus_embed_tokens_per_doc"] * x["embed_gpu_h_day"] / x["embed_tokens_per_day"])
D("corpus_ke_gpu_h_day", G, "Corpus KE extraction GPU-hours/day (opt-in share of churn; DI-X9-12)", "GPU-h/day",
  "corpus_churn_docs_per_day × corpus_ke_optin_share × ke_gpu_h_day ÷ ke_docs_per_day",
  lambda x: x["corpus_churn_docs_per_day"] * x["corpus_ke_optin_share"] * x["ke_gpu_h_day"] / x["ke_docs_per_day"])
D("corpus_onboard_max_h", G, "Onboarding the largest corpus at the per-team ingest cap", "h",
  "corpus_docs_max ÷ corpus_ingest_cap_docs_s_team ÷ 3,600", lambda x: x["corpus_docs_max"] / x["corpus_ingest_cap_docs_s_team"] / 3600)
D("corpus_onboard_max_gpu_h", G, "Embedding GPU-hours to onboard the largest corpus", "GPU-h",
  "corpus_docs_max × corpus_embed_tokens_per_doc × embed_gpu_h_day ÷ embed_tokens_per_day",
  lambda x: x["corpus_docs_max"] * x["corpus_embed_tokens_per_doc"] * x["embed_gpu_h_day"] / x["embed_tokens_per_day"])
D("ram_class_usd_per_usable_gib_mo", G, "RAM-class node list price per usable GiB-month", "USD/GiB-month",
  "ram_node_usd_h × hours ÷ (ram_node_gib × node_ram_usable)",
  lambda x: x["ram_node_usd_h"] * x["hours_per_month"] / (x["ram_node_gib"] * x["node_ram_usable"]))
D("ssd_class_usd_per_usable_ram_gib_mo", G, "Index-NVMe-class node list price per usable RAM GiB-month", "USD/GiB-month",
  "ssd_node_usd_h × hours ÷ (ssd_node_gib × node_ram_usable)",
  lambda x: x["ssd_node_usd_h"] * x["hours_per_month"] / (x["ssd_node_gib"] * x["node_ram_usable"]))
D("corpus_cogs_ram_per_mdoc_month", G, "Index COGS per 10⁶ doc-months, T0 layout, all copies (list)", "USD",
  "10⁶ × ram_per_doc_t0 × corpus_copies ÷ GiB × ram_class_usd_per_usable_gib_mo",
  lambda x: 1e6 * x["ram_per_doc_t0"] * x["corpus_copies"] / GIB * x["ram_class_usd_per_usable_gib_mo"])
D("corpus_cogs_nvme_per_mdoc_month", G, "Index COGS per 10⁶ doc-months, T1 layout, all copies (list; RAM-bound)", "USD",
  "10⁶ × ram_per_doc_t1 × corpus_copies ÷ GiB × ssd_class_usd_per_usable_ram_gib_mo",
  lambda x: 1e6 * x["ram_per_doc_t1"] * x["corpus_copies"] / GIB * x["ssd_class_usd_per_usable_ram_gib_mo"])
D("scenario_corpus_index_list", G, "Scenario: corpus serving pool, whole nodes, list", "USD/month",
  "(corpus_pool_nodes_ram × ram_node_usd_h + corpus_pool_nodes_nvme × ssd_node_usd_h) × regions_read × hours",
  lambda x: (x["corpus_pool_nodes_ram"] * x["ram_node_usd_h"] + x["corpus_pool_nodes_nvme"] * x["ssd_node_usd_h"])
  * x["regions_read"] * x["hours_per_month"])
D("scenario_corpus_storage_list", G, "Scenario: corpus payloads + content records, standard class, every read region", "USD/month",
  "corpus_docs_total × (corpus_payload_bytes_per_doc + content_bytes_per_doc) ÷ GiB × standard × regions_read",
  lambda x: x["corpus_docs_total"] * (x["corpus_payload_bytes_per_doc"] + x["content_bytes_per_doc"]) / GIB
  * x["obj_standard_usd_gib_mo"] * x["regions_read"])
D("scenario_corpus_gpu_list", G, "Scenario: corpus embedding + opt-in KE GPU-hours at list (troughs could absorb them)", "USD/month",
  "(corpus_embed_gpu_h_day + corpus_ke_gpu_h_day) × hours ÷ 24 × gpu_usd_h",
  lambda x: (x["corpus_embed_gpu_h_day"] + x["corpus_ke_gpu_h_day"]) * MDAYS(x) * x["gpu_usd_h"])
D("scenario_corpus_list", G, "Scenario column (outside the base): tenant-private corpora, list", "USD/month",
  "index + storage + GPU", lambda x: x["scenario_corpus_index_list"] + x["scenario_corpus_storage_list"] + x["scenario_corpus_gpu_list"])
D("scenario_corpus_committed", G, "Scenario column: tenant-private corpora at the index and write-GPU portfolios", "USD/month",
  "index nodes × index portfolio (per class) + storage at list + GPU × write-GPU portfolio",
  lambda x: (x["corpus_pool_nodes_ram"] * x["ram_node_usd_h"] * commit_mult(x, "index", "ram")
             + x["corpus_pool_nodes_nvme"] * x["ssd_node_usd_h"] * commit_mult(x, "index", "ssd")) * x["regions_read"] * x["hours_per_month"]
  + x["scenario_corpus_storage_list"] + x["scenario_corpus_gpu_list"] * commit_mult(x, "write_gpu", "gpu"))
D("scenario_corpus_share_of_infra", G, "Scenario as a share of the base infrastructure total (list)", "fraction",
  "scenario_corpus_list ÷ cost_total_ex_llm", lambda x: x["scenario_corpus_list"] / x["cost_total_ex_llm"])


class Tracked(dict):
    """A dict that records which keys were read, to prove every assumption is used."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.read = set()

    def __getitem__(self, key):
        self.read.add(key)
        return super().__getitem__(key)

    def get(self, key, default=None):
        if key in self:
            self.read.add(key)
        return super().get(key, default)


def validate(x):
    problems = []
    if x["t2_share"] < 0:
        problems.append("t0_share + t1_share exceed 1")
    if x["mix_other"] < -1e-9:
        problems.append("mix_* shares exceed 1 (mix_other = %.4f)" % x["mix_other"])
    if abs(sum(x["answer_alias_mix_" + a] for a in ("fast", "standard", "pro", "research")) - 1) > 1e-6:
        problems.append("answer_alias_mix_* must sum to 1")
    if x["identical_refresh_fraction"] + x["change_fraction"] > 1:
        problems.append("identical_refresh_fraction + change_fraction exceed 1")
    for f in ("index", "ke", "kv", "read_gpu", "write_gpu", "render", "cpu"):
        if x["commit_%s_r3" % f] + x["commit_%s_r1" % f] + x["commit_%s_spot" % f] > 1 + 1e-9:
            problems.append("commit_%s_* shares exceed 1" % f)
    if x["ke_node_fill"] > x["ke_fill_max"] + 1e-9:
        problems.append("KE node fill above ke_fill_max")
    # v4 checks (X13)
    if abs(sum(x["ke_plan_mix_" + k] for k in KP) - 1) > 1e-6:
        problems.append("ke_plan_mix_* must sum to 1")
    if x["extract_core_share"] + x["extract_longtail_share"] + x["extract_backfill_reserve"] > 1 + 1e-9:
        problems.append("extract_core_share + extract_longtail_share + extract_backfill_reserve exceed 1")
    if x["ke_delta_budget_bytes"] > x["ke_delta_headroom_bytes"]:
        problems.append("ke_delta_budget_bytes exceeds the RAM headroom under ke_fill_max")
    if abs(sum(x["corpus_share_" + c] for c in CORPUS_CLASSES) - 1) > 1e-6:
        problems.append("corpus_share_* must sum to 1")
    if x["purge_compaction_interval_days_min"] <= 0:
        problems.append("purge deadline leaves no compaction interval")
    for k in ("result_cache_hit", "content_cache_hit", "contents_cache_hit", "identical_refresh_fraction",
              "change_fraction", "admit_rate", "render_fraction", "ke_extract_fraction", "claim_projection_change_fraction",
              "ke_warm_share", "verify_stage0_pass", "verify_full_pass", "verify_escalate_frac", "lex_gate_reinsert_share",
              "qc09_share", "code_doc_share", "ke_hedge_frac", "ke_shadow_fraction", "corpus_query_share", "corpus_ke_optin_share"):
        if not 0 <= x[k] <= 1:
            problems.append("%s must be within [0, 1]" % k)
    if problems:
        raise SystemExit("assumptions.csv is inconsistent: " + "; ".join(problems))


def compute(params, track=False):
    x = Tracked(params) if track else dict(params)
    for did, _g, _d, _u, _f, fn in DERIVED:
        x[did] = fn(x)
    validate(x)
    return x


def unused_assumptions(params):
    x = compute(params, track=True)
    return sorted(k for k in params if k not in x.read)


# --------------------------------------------------------------------------- sensitivity
SENS = [  # (parameter, low, high)
    ("served_docs", 5e10, 2e11),
    ("ext_req_per_s", 2000, 8000),
    ("history_retention_days", 90, 365),
    ("raw_payload_bytes", 22000, 88000),
    ("text_bytes_per_doc", 3000, 12000),
    ("ir_overhead_ratio", 1.0, 1.57),
    ("discovery_fetch_per_day", 1.25e9, 5e9),
    ("refresh_days_t2", 22.5, 90),
    ("change_fraction", 0.125, 0.5),
    ("render_fraction", 0.06, 0.24),
    ("render_service_s_provision", 3.5, 8),
    ("ke_extract_fraction", 0.05, 0.2),
    ("claim_projection_change_fraction", 0.25, 0.70),
    ("ke_extract_params", 0.6e9, 4e9),
    ("ke_focus_tokens", 512, 1333),
    ("mfu_write", 0.125, 0.5),
    ("cands_heavy_auto", 8, 40),
    ("cands_light_auto", 25, 100),
    ("content_cache_hit", 0.6, 0.95),
    ("code_bits", 256, 2048),
    ("vectors_per_doc_t0", 1, 8),
    ("t0_share", 0.01, 0.04),
    ("lex_ram_t2", 0, 1),
    ("rescore_ram_t1", 0, 1),
    ("min_replicas_primary", 2, 4),
    ("identical_refresh_fraction", 0.15, 0.6),
    ("obj_cold_usd_gib_mo", 0.0012, 0.010),
    ("peak_factor", 1.5, 5),
    ("result_cache_hit", 0.02, 0.10),
    ("dup_state_replicas", 1, 3),
    ("websets_active", 500, 10000),
    ("verify_stage0_pass", 0.3, 0.6),
    ("verify_escalate_frac", 0.05, 0.15),
    ("agent_tokens_per_run", 100000, 1000000),
    ("gpu_usd_h", 4.79, 11.06125),
    ("llm_m_share_deep", 0, 1),
    ("llm_cache_share_deep", 0, 0.5),
    ("llm_f_share_agent", 0, 0.15),
]
HEAD = (("cost_total_with_llm", "total COGS $/mo"), ("cost_total_ex_llm", "infra $/mo"), ("index_ram_all", "index RAM"),
        ("gpus_provisioned_total", "GPUs provisioned"), ("storage_total_bytes", "stored bytes"), ("llm_tokens_per_day", "LLM tok/day"))


def sensitivity(base_params):
    base = compute(base_params)
    out = []
    for pid, lo, hi in SENS:
        res = {}
        for tag, val in (("lo", lo), ("hi", hi)):
            q = dict(base_params)
            q[pid] = val
            r = compute(q)
            res[tag] = {h: (r[h] / base[h] - 1.0) if base[h] else 0.0 for h, _ in HEAD}
        swing = max(abs(res["lo"]["cost_total_with_llm"]), abs(res["hi"]["cost_total_with_llm"]))
        out.append((swing, pid, lo, hi, res))
    out.sort(key=lambda r: -r[0])
    return base, out


# --------------------------------------------------------------------------- formatting
SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def sci(v):
    if v == 0:
        return "0"
    e = int(math.floor(math.log10(abs(v))))
    m = v / 10 ** e
    if round(abs(m), 2) >= 10:
        m, e = m / 10, e + 1
    return "%.2f×10%s" % (m, str(e).translate(SUP))


def plain(v):
    a = abs(v)
    if a == 0:
        return "0"
    if a >= 1e6 or a < 1e-3:
        return sci(v)
    if a >= 1000:
        return "{:,.0f}".format(v)
    if a >= 10:
        return "%.1f" % v
    if a >= 1:
        return "%.2f" % v
    return "%.3g" % v


def fmt(v, unit=""):
    if v is None:
        return "—"
    if unit in ("bytes", "bytes/day", "bytes/s"):
        suffix = {"bytes": "", "bytes/day": "/day", "bytes/s": "/s"}[unit]
        for p, name in ((1e18, "EB"), (1e15, "PB"), (1e12, "TB"), (1e9, "GB"), (1e6, "MB"), (1e3, "KB")):
            if abs(v) >= p:
                return "%s %s%s" % (plain(v / p), name, suffix)
        return "%s B%s" % (plain(v), suffix)
    if unit in ("USD/month", "USD"):
        for p, name in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
            if abs(v) >= p:
                return "$%s%s" % (plain(v / p), name)
        return "$%s" % plain(v)
    if unit in ("fraction", "probability"):
        return "%.3g" % v if abs(v) < 0.001 else ("%.1f%%" % (v * 100))
    return plain(v)


def pct(v):
    return "%+.0f%%" % (v * 100)


def esc(s):
    return (s or "").replace("|", "\\|")


# --------------------------------------------------------------------------- report
A6_ROWS = [
    ("A6-019", "Frontier bytes", "frontier_all_hot_bytes", "bytes"),
    ("A6-026", "Refresh feasibility: one sweep of the served set", "sweep_days", "days"),
    ("A6-026", "Refresh feasibility: attempts/s for a daily full refresh", "daily_full_refresh_attempts_per_s", "attempts/s"),
    ("A6-027", "Little's law for renders (provisioned contexts)", "render_concurrency_peak", "contexts"),
    ("A6-066", "Backfill: one full re-embed on fleet B", "backfill_hours_fleet_b", "h"),
    ("A6-084", "KE ingest: claim emissions/s", "stage_claim_emissions_per_s", "claims/s"),
    ("A6-096", "Vector bytes: candidate codes (one copy)", "vector_code_bytes", "bytes"),
    ("A6-096", "Vector bytes: same vectors at float32", "vector_fp32_bytes", "bytes"),
    ("A6-106", "Shard fan-out tail: P(all touched shards on time)", "p_all_shards_on_time", "probability"),
]

HEADLINE = (
    ("served_docs", "Served docs", "docs"), ("success_per_day", "Successful fetches/day", "fetches/day"),
    ("attempts_per_s", "Fetch attempts/s (mean)", "attempts/s"), ("exec_peak", "Retrieval executions/s (peak)", "exec/s"),
    ("index_ram_all", "Serving-index RAM, all replicas", "bytes"), ("index_ssd_all", "Serving-index NVMe, all replicas", "bytes"),
    ("history_bytes", "Crawl history", "bytes"), ("content_store_region", "Content store per region", "bytes"),
    ("kv_state_bytes", "Crawl-state KV per copy", "bytes"),
    ("write_gpus_provisioned", "Write GPUs provisioned (C0)", "GPUs"), ("read_gpus_provisioned", "Read GPUs provisioned", "GPUs"),
    ("llm_lane_gpus", "Self-hosted LLM lane GPUs", "GPUs"),
    ("gpu_h_day_total", "GPU-hours/day (write used + provisioned read)", "GPU-h/day"),
    ("llm_tokens_per_day", "LLM tokens/day", "tokens/day"),
    ("cost_total_ex_llm", "Infrastructure $/month excl. LLM (list)", "USD/month"),
    ("cost_total_ex_llm_committed", "Infrastructure $/month excl. LLM (committed)", "USD/month"),
    ("cost_llm_month", "LLM $/month (D3 routing)", "USD/month"),
    ("cost_total_with_llm", "Total COGS $/month (list)", "USD/month"),
    ("cost_total_with_llm_committed", "Total COGS $/month (committed)", "USD/month"),
    ("cost_per_1k_requests", "Infrastructure $ per 1k requests (list, excl. LLM)", "USD/1k req"),
    ("cost_per_1k_requests_with_llm", "Total $ per 1k requests (list)", "USD/1k req"),
    ("migration_lifecycle_usd", "Embedding-migration lifecycle", "USD"),
)


def prev_output(wv):
    """(file, label) of the frozen previous version whose design-point column the report shows beside this one."""
    if wv <= 3:
        return "capacity_output_v2_aws.md", "v2 (AWS)"
    return "capacity_output_v%d.md" % (wv - 1), "v%d" % (wv - 1)


def report(rows, P, dispositions, v1):
    res = {s: compute(P[s]) for s in SCEN}
    base, sens = sensitivity(P["design"])
    d = res["design"]
    pb, wv = int(d["price_book_version"]), int(d["worksheet_version"])
    prev_file, prev_label = prev_output(wv)
    L = []
    w = L.append
    w("# B2 capacity worksheet v%d — generated output" % wv)
    w("")
    w("Generated by `docs/design/capacity/capacity.py` from `assumptions.csv` and `di_dispositions.csv`. **Do not edit by")
    w("hand**: change an assumption and re-run (ADR-054). Bytes are decimal (1 TB = 10¹² B). `/s` values are means unless")
    w("marked peak. Scenarios: **v0** = small reference build; **prior (A6)** = the imported prior design's scenario")
    w("(A6-135), kept per REQ-A6-11; **design point** = Exa scale (Q-23). Frozen outputs: `capacity_output_v1.md` (v1),")
    w("`capacity_output_v2_aws.md` (v2, AWS price book v1) and `capacity_output_v3.md` (v3, the GCP re-base).")
    w("")
    w("**Provenance pin (INV-191).** Worksheet **v%d** · price book **v%d** (`65_X6` §2, GCP, retrieved 2026-11-30; ADR-075). Every cost" % (wv, pb))
    w("and unit-cost row below is priced at price book v%d: on-demand list (us-central1, 730 h/month; object storage and" % pb)
    w("transfer per GiB) unless the id ends in `_committed` (the ADR-057 portfolio on resource-based CUDs). Money excludes")
    w("people. Price book v1 (AWS us-east-1) is superseded by ADR-075; its output is `capacity_output_v2_aws.md`. v4 (row X13,")
    w("the O6 regeneration) keeps price book v2 and adds the lines ADR-077, ADR-078 and ADR-079 dispose of; the column")
    w("`%s` below is the frozen `%s` design point." % (prev_label, prev_file))
    w("")
    w("## Headline (design point; %s beside v%d)" % (prev_label, wv))
    w("")
    w("| quantity | %s | v%d | unit |" % (prev_label, wv))
    w("|---|---|---|---|")
    for k, label, unit in HEADLINE:
        w("| %s (`%s`) | %s | %s | %s |" % (label, k, v1.get(k, "—"), fmt(d[k], unit), "" if unit in ("bytes", "USD/month", "USD") else unit))
    w("")
    names0 = {did: desc for did, _g, desc, _u, _f, _fn in DERIVED}
    top, topc = max(COSTS, key=lambda c: d[c]), max(COSTS, key=lambda c: d[c + "_committed"])
    gpu_share = sum(d[c] for c in ("cost_read_gpu", "cost_embed_gpu", "cost_ke_gpu", "cost_other_write_gpu")) / d["cost_total_ex_llm"]
    w("**T9 (CF-202), partly confirmed.** Serving search is cheap per request. The largest infrastructure line is %s (`%s`) at" % (names0[top], top))
    w("list and %s (`%s`) committed; GPU lines are %.0f%% of list infrastructure; model-class routing is the largest single" % (
        names0[topc], topc, 100 * gpu_share))
    w("lever (`55_K4` DD7; ADR-054 §5; ADR-075).")
    w("")
    w("## Derived quantities")
    groups = []
    for did, g, desc, unit, formula, _fn in DERIVED:
        if g not in groups:
            groups.append(g)
    for g in groups:
        w("")
        w("### " + g)
        w("")
        w("| id | quantity | unit | v0 | prior (A6) | design point | %s design | formula |" % prev_label)
        w("|---|---|---|---|---|---|---|---|")
        for did, gg, desc, unit, formula, _fn in DERIVED:
            if gg != g:
                continue
            w("| `%s` | %s | %s | %s | %s | %s | %s | %s |" % (
                did, desc, unit, fmt(res["v0"][did], unit), fmt(res["prior"][did], unit), fmt(res["design"][did], unit),
                v1.get(did, "(new)"), esc(formula)))
    w("")
    w("## Cost drivers at the design point (ranked; price book v%d)" % pb)
    w("")
    w("| rank | driver | list $/month | committed $/month | share of list |")
    w("|---|---|---|---|---|")
    tot = d["cost_total_ex_llm"]
    names = {did: desc for did, _g, desc, _u, _f, _fn in DERIVED}
    lines = list(COSTS) + ["cost_telemetry"]
    for i, c in enumerate(sorted(lines, key=lambda c: -d[c]), 1):
        cm = d[c + "_committed"] if c + "_committed" in d else d["telemetry_share_max"] * sum(d[k + "_committed"] for k in COSTS)
        w("| %d | %s (`%s`) | %s | %s | %.1f%% |" % (i, names[c], c, fmt(d[c], "USD/month"), fmt(cm, "USD/month"), 100 * d[c] / tot))
    w("| — | **Infrastructure total (excl. LLM)** | **%s** | **%s** | 100%% |" % (fmt(tot, "USD/month"), fmt(d["cost_total_ex_llm_committed"], "USD/month")))
    w("| — | LLM tokens, D3 routing (`cost_llm_month`; %s tokens/day) | %s | %s | — |" % (
        fmt(d["llm_tokens_per_day"]), fmt(d["cost_llm_month"], "USD/month"), fmt(d["cost_llm_month"], "USD/month")))
    w("| — | **Total COGS** (`cost_total_with_llm`) | **%s** | **%s** | LLM %.0f%% of list |" % (
        fmt(d["cost_total_with_llm"], "USD/month"), fmt(d["cost_total_with_llm_committed"], "USD/month"), 100 * d["llm_share_of_total"]))
    w("| — | Scenario (ADR-056 99.99%% path): size us-east4 to the home read side, increment | %s | %s | — |" % (
        fmt(d["scenario_secondary_home_peak_list"], "USD/month"), fmt(d["scenario_secondary_home_peak_committed"], "USD/month")))
    w("| — | Scenario, outside the base: one more US read region at second-region sizing | %s | %s | — |" % (
        fmt(d["scenario_us_standby_list"], "USD/month"), fmt(d["scenario_us_standby_committed"], "USD/month")))
    w("| — | Scenario: crawl-state KV on Bigtable instead of the self-run fleet (H2; `cost_kv_fleet` above) | %s | %s | — |" % (
        fmt(d["scenario_kv_bigtable_list"], "USD/month"), fmt(d["scenario_kv_bigtable_committed"], "USD/month")))
    w("| — | Scenario: compute flexible (spend-based) CUDs instead of resource-based (`cost_total_ex_llm_flex`) | — | %s | — |" % (
        fmt(d["cost_total_ex_llm_flex"], "USD/month")))
    w("| — | Scenario, outside the base: tenant-private corpora on hypothetical populations (ADR-077; `scenario_corpus_*`) | %s | %s | — |" % (
        fmt(d["scenario_corpus_list"], "USD/month"), fmt(d["scenario_corpus_committed"], "USD/month")))
    w("")
    w("## Sensitivity (design point; one assumption at a time)")
    w("")
    w("Ranked by the larger swing in total COGS (list). Cells give the change against the design point.")
    w("")
    w("| rank | assumption | base | low → Δ | high → Δ | Δ total COGS (lo / hi) | Δ infra | Δ index RAM | Δ GPUs | Δ stored bytes | Δ LLM tok/day |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for i, (swing, pid, lo, hi, r) in enumerate(sens, 1):
        cell = lambda h: "%s / %s" % (pct(r["lo"][h]), pct(r["hi"][h]))
        w("| %d | `%s` | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            i, pid, plain(P["design"][pid]), plain(lo), plain(hi), cell("cost_total_with_llm"), cell("cost_total_ex_llm"),
            cell("index_ram_all"), cell("gpus_provisioned_total"), cell("storage_total_bytes"), cell("llm_tokens_per_day")))
    w("")
    w("## Latency, freshness and availability targets (REQ-B1-35; ADR-010; ADR-056)")
    w("")
    w("All are server-side, measured from gateway ingress to the last byte (REQ-A4-10) unless marked, and PROPOSED (E5).")
    w("")
    w("| target | value | unit | DI / ADR |")
    w("|---|---|---|---|")
    for r in rows:
        if r["group"] == "slo":
            w("| %s (`%s`) | %s | %s | %s |" % (r["description"], r["id"], plain(P["design"][r["id"]]), r["unit"], esc(r.get("di_adr") or "B1")))
    w("")
    w("## Exa anchors (ADR-054 §2; CF-005, CF-015)")
    w("")
    w("Each Exa figure is its own dated anchor. Anchors are never ratioed against each other, never merged and never used as")
    w("design-point values; a design-point row names the anchor it scales from in its source.")
    w("")
    w("| anchor | value | unit | E-class | source (event date) |")
    w("|---|---|---|---|---|")
    for r in rows:
        if r["group"] == "anchor":
            w("| %s (`%s`) | %s | %s | %s | %s |" % (r["description"], r["id"], plain(P["design"][r["id"]]), r["unit"], r["e_class"], esc(r["source"])))
    w("")
    w("## A6 arithmetic templates, re-based (REQ-A6-11)")
    w("")
    w("| A6 id | template | worksheet id | prior (A6) | design point |")
    w("|---|---|---|---|---|")
    for a6, label, did, unit in A6_ROWS:
        w("| %s | %s | `%s` | %s | %s |" % (a6, label, did, fmt(res["prior"][did], unit), fmt(res["design"][did], unit)))
    w("")
    w("## DI deltas: applied, registered, unapplied (ADR-054 §1)")
    w("")
    w("Every B2-targeted `proposed` DI row and every cluster hand-off, with its disposition in this regeneration. A delta that no")
    w("ADR or owning cluster disposes of is **not applied** and stays listed here until a later regeneration (v%d)." % (wv + 1))
    w("")
    counts = {}
    for r in dispositions:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    w("Counts: " + " · ".join("%s %d" % (k, counts[k]) for k in sorted(counts)) + ".")
    w("")
    w("| item | status | disposing ADR / cluster | worksheet ids | note |")
    w("|---|---|---|---|---|")
    for r in dispositions:
        w("| %s | %s | %s | %s | %s |" % (r["item"], r["status"], esc(r["disposed_by"]), esc(r["worksheet_ids"]), esc(r["note"])))
    w("")
    unused = unused_assumptions(P["design"])
    display_ids = {r["id"] for r in rows if r["group"] in DISPLAY_GROUPS}
    shown = [u for u in unused if u in display_ids]
    other = [u for u in unused if u not in display_ids]
    w("## Assumption usage check")
    w("")
    w("Every assumption is read by a formula, except the rows of the display groups (%s), which are shown above or registered" %
      ", ".join("`%s`" % g for g in DISPLAY_GROUPS))
    w("for other planes to cite: %d rows." % len(shown))
    w("Unused non-display assumptions: %s." % (", ".join("`%s`" % u for u in other) or "**none**"))
    w("")
    w("## Assumptions as read")
    w("")
    w("`v1 design` is the v1 value of a changed row, or `(new)` for a row added at v2 or v3; `(new v4)` marks a row added at v4 and")
    w("`v3: …` a row v4 changed. `DI / ADR` names what disposed of a changed or new row.")
    w("")
    w("| id | group | unit | v0 | prior (A6) | design point | v1 design | E-class | source | DI / ADR |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        w("| `%s` | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["id"], r["group"], r["unit"], plain(P["v0"][r["id"]]), plain(P["prior"][r["id"]]), plain(P["design"][r["id"]]),
            esc(r.get("v1_design") or ""), r["e_class"], esc(r["source"]), esc(r.get("di_adr") or "")))
    w("")
    return "\n".join(L)


def main(argv):
    rows, P = load_assumptions(os.path.join(HERE, "assumptions.csv"))
    dispositions = load_dispositions(os.path.join(HERE, "di_dispositions.csv"))
    v1 = load_v1_design(os.path.join(HERE, prev_output(int(P["design"]["worksheet_version"]))[0]))
    text = report(rows, P, dispositions, v1)
    out = os.path.join(HERE, "capacity_output.md")
    if "--check" in argv:
        unused = [u for u in unused_assumptions(P["design"]) if u not in {r["id"] for r in rows if r["group"] in DISPLAY_GROUPS}]
        if unused:
            print("unused non-display assumptions: " + ", ".join(unused))
            return 1
        try:
            with open(out, encoding="utf-8") as f:
                current = f.read()
        except OSError:
            current = ""
        if current != text:
            print("capacity_output.md is stale: re-run capacity.py")
            return 1
        print("capacity_output.md is current (worksheet v%d, price book v%d)" % (int(P["design"]["worksheet_version"]),
                                                                                  int(P["design"]["price_book_version"])))
        return 0
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    if "--quiet" not in argv:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
