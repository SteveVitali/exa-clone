# 48_I3 — Websets and Monitors: discovery fan-out, three-valued verification, cited enrichment, yield and recall estimation, item identity, streaming, imports, scheduled re-runs with change detection, and write-back

**Stream:** I (agentic products)
**Ledger rows covered:** I3. It also discharges what upstream rows hand to I3: `11_B1` §4.6 and §4.7 ("I3 and F3 own" item identity; the seen-set key "I3 decides"), OQ-045 / OQ-B1-04 (re-delivery of a materially changed page), `45_I4` §4 ("kind ledgers … I3 owns their semantics"), DD6 (eligibility for verdict reuse) and CT-076 (Monitor window, co-owned), `31_F3` OQ-F3-5 (item reconciliation on `EntityMerged`/`EntitySplit`; `maxPeoplePerCompany` grouping), `14_B3` D10 (KE cursor expiry handling; the Monitor window) and the HD-8 path in D9, `12_B4` QC-06 (the enumeration plan and the recall estimate), and design inputs DI-016, DI-029, DI-107, DI-143…DI-149, DI-200.
**Researched:** 2026-11-30 (sources fetched 2026-11-30T00:34:59Z–00:38:40Z; written from 2026-11-30T00:42:37Z)
**Author:** claude-opus-5-5 (W2 row worker, common brief v3, effort xhigh, operator re-dispatch)
**Depends on notes:** 45_I4 (dep), 31_F3 (dep), both present. Also read: Y2 (HLD v1, the frozen frame), 11_B1 (D6, D8, D11–D13, §4.6, §4.7, §5.4), 13_B2 and `docs/design/capacity/` (worksheet ids cited), 14_B3 (D3, D9, D10, D11, D12, the invariant table), 12_B4 (QC-06, QC-10, D5), 23_D3 (CT-D3-01…03, change classes), 44_H5 (CT-H5-05), 41_H2 (CT-H2-1), 50_J1, 51_J2, 29_F1 (D10), 30_F2 (scope table), 01_A7 (F11, F13), 03_A3 (F27, F28), 08_A6 (A6-118…A6-124) and the registers (claims, contracts, invariants, design inputs, open questions). The notes for I1, I2, F4 and F5 do not exist yet; where I3 leans on them, the assumption is stated and flagged in Open questions.
**Confidence overall:** high on the contract (it was re-read from Exa's current reference pages today) and on the correctness mechanisms (they compose I4's step protocol, F3's Resolve API and B3's frozen rules); medium on the verification cascade and the estimators (≥ 2 E4 families agree, but the thresholds are PROPOSED and need K1 slices); low on Exa's internals, which are undisclosed. The cost comparison in F3 below is an inference from Exa's published prices, not a disclosure.

> **How to read this note.** §0 states the requirements. §1 holds the numbers (worksheet ids in backticks; new derivations E5). §2 holds the findings fetched in this row (F1–F10). §3–§5 give the interfaces, the data model and the design. §6 has five deep dives. §7 holds the decisions D1–D15. §8–§11 cover trade-offs, failure drills, evolution and the invariants. A non-normative reference-product note and the four required closing sections follow. Labels: DOCUMENTED (E2), DISCLOSED (E1, dated), INFERRED, PROPOSED (ours), UNKNOWN. Pages fetched in this row that addressed instructions to automated readers were treated as data and not followed. No paid calls were made (spend $0).

---

## Verdict

1. **A Webset is a durable, budgeted search over a candidate frame, and its product is a set with a recall estimate, not a ranked list.** It runs inside I4's single job runtime as a compatibility façade (`11_B1` D12, §4.6; G1 B3). Each Websets search, enrichment, import and monitor run is a job kind with its own controller. The Webset is a container whose status is derived from its children (D1).
2. **Discovery is a typed union of routes, and candidates are deduplicated to entity keys before any money is spent on them.** The routes are a KE predicate scan, the entity vector, hybrid web search per sub-query, relation hops for `scope.relationship`, and an import frame. Their yields are tracked separately, and budget flows to the routes that are still producing matches. A candidate is verified once per (criterion, evidence) within a Webset, whichever route found it (D2, D3).
3. **Verification is a risk-controlled cascade whose abstention *is* `unclear`.** Stage 0 answers what it can without an LLM: compiled KE predicates and hard filters, under open-world semantics (INV-15). Stage 1 screens all criteria in one small-model call over a ContextPack. Stage 2 gathers targeted evidence for only the unresolved criteria and asks a stronger model class. A verdict is accepted only above a threshold calibrated per slice for a precision target. Below it, the system abstains, and the abstention is the wire value `unclear`. This is the selective-judging pattern with escalation ("Trust or Escalate", F5) mapped onto Exa's three-valued contract (D4).
4. **Exa's prices imply very few LLM tokens per candidate.** Exa's hardest published example (≈ 6,000 candidates, 19 matches) billed 4.8 ACUs ($0.48) of compute, which is ≈ $8×10⁻⁵ per candidate at retail. At our self-hosted small-model cost (≈ $0.08 per million tokens, from I4's GPU arithmetic), a 2,000-token verification of every candidate would already cost ≈ $0.96 for that search. So most candidates must be settled by Stage 0 or by a short screen, and long evidence must be reserved for the unresolved few. This is INFERRED from E1 prices, not disclosed. It is the strongest quantitative constraint on the design (F3, DD1).
5. **Every `yes`, `no` and enrichment value must cite a passage that the job actually read, and the server checks it.** References are ContextPack cite ids (CT-H5-05), validated after generation and only then serialised as Exa's `{title, snippet, url}`. A verdict without a valid citation is downgraded to `unclear`. An enrichment value without one is dropped. This is provider-neutral on purpose: one major provider's citations feature is documented as incompatible with its structured-output mode (F7), so we cannot rely on the model API to do both (D5, D7).
6. **Item identity is the effective entity id at a bound KE version, or a canonical URL plus type when nothing resolves, and corrections are versioned.** Webset items are unique on `(webset_id, entity_key)`. Keys come from F3's read-only Resolve API, which never mints (INV-F3-d). Later `EntityMerged`/`EntitySplit` events reconcile items into an explicit correction record, never a silent count change (DI-145; D3).
7. **Recall is estimated by three methods and labelled with the one that applies.** (a) an exact KE count when every criterion compiles to a KE predicate (bounded by KE coverage); (b) a capture–recapture lower bound across independent discovery routes (Chao's estimator, F6); (c) yield-curve extrapolation. The result fills Exa's `recall.expected{total, confidence, bounds}` and `reasoning`. A synchronous answer never claims completeness (INV-22) (D8).
8. **Monitors are windowed searches whose cost must be near zero when nothing is new.** A Search Monitor run retrieves the documents first visible in releases `(r_prev, r_now]` (CT-076), drops what this monitor has already delivered (by document and by duplicate cluster) without any model call, judges the remainder on Exa's four checks, and composes with the shared synthesis engine. Empty runs make no LLM call. By default they also send no completed-run webhook, following Exa's "only calls your agent when something actually changes" (F2; D12). Re-delivery of a materially changed page is **off by default**, which is Exa-exact, and is an opt-in extension (closes OQ-045).
9. **Websets monitors re-run with change detection, not from scratch.** A `search` run appends and skips candidates already in the verdict ledger whose evidence is unchanged. A `refresh` run is a run type Exa documents but does not let callers configure (F2). We define it as an extension: re-verify and re-enrich only the cells whose evidence version moved (entity revision or observation content key), found by a pull at run time (D13).
10. **Write-back (HD-8, C3) is opt-in, public-evidence-only and de-identified.** Verified, cited verdicts and enrichment values may enter the observation layer as `source_class = agent_job` at lower trust, keyed `(job_id, step, claim hash)`. They never include contact data or person-sensitive fields, never carry tenant identity, and can never establish a fact or an identity merge on their own (D14; 29_F1 D10, 31_F3 D13).

**Invariants upheld:** INV-2, INV-4, INV-5, INV-6, INV-8, INV-9, INV-10, INV-11, INV-12, INV-14, INV-15, INV-16, INV-18, INV-19, INV-22 (§11). **Proposed here:** INV-I3-a (an item exists only with all-`yes`, all-cited verdicts), INV-I3-b (one item per effective entity key, corrections versioned), INV-I3-c (no paid re-verification of unchanged evidence), INV-I3-d (a monitor never re-delivers a seen document unless opted in and materially changed), INV-I3-e (every enrichment value is type-valid and cited).

---

## 0. Requirements

### 0.1 Problem, contract and scope

**What I3 owes.**
- **To API clients (agents, SDKs, the dashboard):** the Websets contract at `/v0/websets` (CT-033 = CT-B1-07), imports (CT-034 = CT-B1-08), the 19-type event log and webhooks (CT-035 = CT-B1-09), Search Monitors (CT-036 = CT-B1-10) and Websets monitors (CT-037 = CT-B1-11), all `compatible`, with the three-valued verdict, references, `count`-as-target and `behavior` semantics exact (`11_B1` §4.6, §4.7, §5.4).
- **To I2 (Agent list-building):** the same collection engine. Exa maps Websets onto Agent runs (`count` → `maxItems`, criteria → constraints, enrichments → schema fields, imports → `input.data`; 09_A8 F22), so the verifier, the extractor and the frontier are shared capabilities, not Websets code.
- **To K1, K4 and J1:** per-slice verifier telemetry, per-candidate cost records, and metering events (`websets.search`, compute units, contact units; `50_J1`).

**Scope.**
- **In scope:** query interpretation and criteria generation; discovery routes and fan-out; candidate keys; the verification cascade; evidence and citation validity; enrichment; yield, cost and recall estimation; stop reasons; item identity, deduplication and reconciliation; streaming items and Websets events; imports, scope, exclude and relationship scope; preview; Search Monitors (window, novelty, judge, compose, delivery); Websets monitors (search and refresh runs, change detection); HD-8 write-back.
- **Out of scope (owners):** the job store, step protocol, budgets, cancellation, event relay, webhook dispatcher and schedules (I4); retrieval execution (H2); KE cursors and plans (F5); entity resolution itself (F3); truth selection (F4); passage units and ContextPacks (H5); the synthesis engine for Monitor `output` (H5/I1); prices (K4); eval slices and gates (K1); removal (K3); keys, metering and admission (J1).
- **Assumptions:** HLD v1 frozen at G1 (Q-38), with Websets core at C0 as a façade (G1 B3) and Agent Monitors as the public KE surface at C2 (G1 B5). B2's worksheet. I4's CT-047, CT-I4-1…7. F3's CT-F3-4 and CT-F3-5. B3's CT-072 (KE cursor) and CT-076 (Monitor window).
- **The hard part:** buying a *set* with stated precision and an honest recall at a cost the customer can predict, when the candidate pool is unknown, most candidates fail, evidence is adversarial web text, and every verdict is a remote nondeterministic call.

### 0.2 Functional requirements (prioritised)

1. **FR1 (top).** Only candidates that satisfy every criterion with cited evidence become items. `unclear` is never `yes` (CL-027; INV-15).
2. **FR2.** Each real entity appears at most once per Webset, and later identity corrections are explicit (DI-145).
3. **FR3.** `count` is a target. The search stops at the target, at an exhausted frontier, or at a budget, and reports which (DI-147).
4. **FR4.** Spend is bounded and predictable: a cost and yield estimate before the run, reservation before every paid step, and charges for work done even with no matches (exact; F1).
5. **FR5.** Items stream as they are accepted. Enrichments follow per item. Progress and recall are observable (03_A3 F27).
6. **FR6.** Imports can be enriched, scored (`scope`) or excluded, and duplicates between imports and discovery are handled automatically (F1).
7. **FR7.** Monitors deliver only what is new, relevant, legitimate and timely, single-flight, with no window gap (CL-028, CL-048).
8. **FR8.** Scheduled re-runs find new items and refresh changed ones without re-paying for unchanged evidence.
9. **FR9 (C3).** Verified results may be written back as a lower-trust source without leaking tenant data (HD-8).

### 0.3 Non-functional requirements (each → deep dive · drill · metric)

| NFR | Target (PROPOSED unless cited) | Deep dive · drill · metric |
|---|---|---|
| Item precision | ≥ 0.95 human agreement on `yes` per K1 slice (all criteria) | DD2 · drill 2 · per-slice precision |
| `unclear` rate | ≤ 15% of evaluated candidates after Stage 2 on standard slices | DD2 · — · unclear rate by criterion |
| Duplicate items | ≤ 0.1% of items share an effective entity id at steady state; 100% corrected ≤ 1 h after an identity event | DD3 · drill 6 · duplicate audit |
| Citation validity | 100% of `yes`/`no` verdicts and enrichment values carry a reference that resolves to a read passage | DD2 · drill 3 · validator reject rate |
| Cost | COGS per candidate p50 ≤ $3×10⁻⁵ (≈ 40% of Exa's implied retail compute per candidate) | DD1 · — · cost per candidate and per match |
| Time to first item | p50 ≤ 30 s for a 10-item Webset on a broad query | §5.2 · — · first `webset.item.created` |
| Throughput | ≥ 1.5 candidates/s per active search sustained; 32 verifications in flight per search | DD1 · drill 4 · candidates/s |
| Monitor run | p95 ≤ 60 s after start; empty runs make 0 LLM calls | DD4 · drill 8 · LLM calls per empty run |
| Monitor delivery | 0 re-deliveries of a seen `doc_key` (default policy) | DD4 · drill 9 · seen-set audit |
| Schedule slack | L5: start ≤ 30 min after due (exact for Search Monitors) | I4 §5.8 · drill 10 · L5 histogram |

---

## 1. Numbers (design point; worksheet ids from `13_B2`; new derivations E5)

| Quantity | Value | Unit · population | Kind | Decision it drives | Source |
|---|---|---|---|---|---|
| Active Websets searches | 1,000 (→ 10⁴) | concurrent searches | E5 | verification dominates job steps | `websets_active` |
| Websets mutations | 18/s | API requests (polling excluded) | E5 | the control plane is small | `req_websets` |
| Websets retrieval executions | 200/s (0.2 per search) | H2 executions at JOB criticality | E5 | fits H2's job floor (`exec_jobs` 291.6/s total) | `websets_searches_per_s_each`; 41_H2 D10 |
| B2's verification load | 1,000 calls/s × 2,000 tokens = **2.0×10⁶ tokens/s** | LLM calls; tokens in + out | E5 | the biggest single LLM consumer | `websets_verifications_per_s_each`, `websets_tokens_per_verification`, `tok_websets` |
| Exa's published yields | 454 candidates → 100 matches (p ≈ 0.22); > 6,000 → 19 (p ≈ 0.003) | candidates reviewed; matches | E1 (2026-11-17) | candidate pool = N / p spans 70× across real queries | F1 |
| Exa's published usage | 0.9 ACU + 3 searches (454 cand.); 4.8 ACU + 71 searches (6,000 cand.) | ACUs; searches | E2 | ≈ 85–150 candidates per search call; ≈ $8×10⁻⁵–2×10⁻⁴ retail compute per candidate | F1, F3 |
| Self-hosted small verifier cost | ≈ $0.06–0.10 per 10⁶ tokens (65–108 GPUs for 2.0×10⁶ tok/s at $0.33–0.54M/month) | USD per token, 8B class | E5 on I4 | Stage 1 must run self-hosted; logprobs available for calibration | 45_I4 §1; `gpu_usd_h` |
| Proposed cascade (per candidate) | Stage 0 pass 0.6 → screen 600 tok → full 2,000 tok for 0.35 → escalate 4,000 tok (stronger class) for 0.15 of those | tokens per candidate | E5 (PROPOSED) | ≈ 906 tokens per candidate evaluated (0.6 × 1,510) | new `verify_*` (Design inputs) |
| Cascade at design point | 1.5 candidates/s per search → 1.36×10⁶ tokens/s (−32% vs B2 while evaluating 1.5× more candidates); 1.26 LLM calls/s per search | tokens; calls | E5 | B2's `tok_websets` is an upper bound | new `websets_candidates_per_s_each` = 1.5 |
| Hard search at our COGS | 6,000 cand. × 0.6 × (1,300 small + 210 large tokens) → 4.7×10⁶ small (≈ $0.37) + 0.76×10⁶ large (≈ $0.53 at $0.7/MTok) ≈ **$0.90** | USD, one search | E5 | ≈ Exa's retail total ($0.835) → Stage 0 and the screen must do more (DD1) | F1; new `verify_large_usd_per_mtok` = 0.7 |
| Candidate keys needing Resolve | 1,500 cand./s × 0.5 without an entity-link row ≈ 750/s, plus imports ≈ 300 rows/s → ≈ 1,050/s | Resolve calls (CT-F3-5) | E5 | inside F3's 2×10³/s mean budget (OQ-F3-4) | 31_F3 D12; new `resolve_fraction_web` = 0.5, `import_rows_per_s` = 300 |
| Candidates and items per day | 1.3×10⁸ candidates; at mean acceptance 0.1 → 1.3×10⁷ items | candidates; items | E5 | verdict ledger compacts out of the OLTP store after the search ends | new `websets_accept_rate` = 0.1 |
| Verdict and item bytes | ≈ 600 B × 1.3×10⁸ ≈ 78 GB/day of verdicts; ≈ 4 KB × 1.3×10⁷ ≈ 52 GB/day of items | bytes | E5 | items are tenant-keyed rows (51_J2); evidence by reference | new `verdict_record_bytes`, `item_record_bytes` |
| Websets events | items × (1 created + 2 enriched) ≈ 450/s; `webset.search.updated` coalesced to 1 per 30 s per search ≈ 33/s | logged events | E5 | fits I4's relay (≈ 2,000 events/s) | 45_I4 §1 |
| Monitors and runs | 10⁶ monitors; 11.6 runs/s | monitors; runs | E5 | due-time table (I4 D12) | `monitors_active`, `monitor_runs_per_s` |
| Monitor judge tokens | 6,000/run × 11.6 = 69,444 tok/s (B2); with 0 LLM calls on empty runs at `monitor_nonempty_fraction` 0.3 → ≈ 20,800 tok/s | tokens | E5 | the price ($2 per 1,000 runs, E2) only works if empty runs are nearly free | `monitor_judge_tokens`, `tok_monitors`; new `monitor_nonempty_fraction` = 0.3 |
| Seen-set growth | 11.6 × 0.3 × 3 delivered pages ≈ 10 entries/s ≈ 3.3×10⁸/year × ≈ 100 B ≈ 33 GB/year, plus ≈ 1 KB novelty vectors ≈ 330 GB/year | entries; bytes | E5 | per-monitor retention cap (last 2,000 deliveries or 365 days) | new `monitor_delivered_per_run` = 3 |
| Import size | ≤ 50 MB CSV (exact) → up to ≈ 10⁶ rows at ≈ 50 B/row; 83 min at 200 rows/s per tenant | rows | E2 / E5 | per-tenant Resolve rate cap; streaming parse | 11_B1 §4.6 |

**Populations are not interchangeable.** A *search execution* is an H2 request. A *candidate* is an entity key under evaluation. A *verification* is an LLM call. An *item* is an accepted candidate. A *match* in Exa's pricing is an item. The hard example has 71 searches, ≈ 6,000 candidates, some thousands of verifications and 19 items. Never ratio one against another without naming both.

---

## 2. Findings (fresh evidence read in this row)

### F1 — Exa's current Websets contract: target counts, three-valued criteria, per-criterion success rates, recall with bounds, relationship scope, and usage that charges for non-matches

**Claim:**
- **DOCUMENTED (E2):** "`count` is a target, not a guarantee": Websets keeps searching until that many items pass every criterion or it runs out of candidates that could match. Only matching results become items.
- The search object exposes `criteria[{description, successRate 0–100}]` (the share of results meeting each criterion), `progress{found, analyzed, completion, timeLeft}`, and `recall{expected{total, confidence ∈ high | medium | low, bounds{min, max}}, reasoning}` (null until computed or requested).
- `scope[]` entries may carry `relationship{definition, limit 1–10}`, describing how the wanted entities relate to the entities in the given source. `exclude[]` takes imports or Websets. `maxPeoplePerCompany` is a soft cap on people from the same current employer.
- `behavior: override` replaces the Webset's existing items and re-evaluates them against the new criteria, discarding those that fail; `append` adds. By default a new search reuses the previous search's results and evaluates them against the new criteria.
- Items carry `sourceEntityId` (the original identifier used to resolve the item, such as an email, name or URL) and `scopeId`; evaluations are `{criterion, reasoning, satisfied: yes | no | unclear, references}`.
- In the imports guide, a scoped search dropped the import that failed a criterion; an appended discovery search found a company already present, and "the duplicate is automatically handled".
- **Pricing (E2):** $0.10 per Agent Compute Unit plus $5 per 1,000 searches; "A single Websets query can trigger many searches"; contact enrichment adds $0.02 per email and $0.07 per phone "found". Examples: 0.9 ACU + 3 searches for 100 matches; 4.8 ACU + 71 searches for 19 matches. "A search that finds few or no matches is still billed."
- **DISCLOSED (E1, 2026-11-17):** one example search reviewed 454 candidates to find 100 matches; another reviewed over 6,000 candidates and only 19 met every criterion. V2 claims accuracy and recall both "improved by 20%".
**Status:** VERIFIED
**Evidence class:** E2, E1
**Evidence:** https://exa.ai/docs/websets/quickstart.md; https://exa.ai/docs/websets/api/websets/searches/create-a-search.md; https://exa.ai/docs/websets/api/websets/items/list-all-items-for-a-webset.md; https://exa.ai/docs/websets/imports-and-search.md; https://exa.ai/docs/websets/pricing.md; https://exa.ai/blog/websets-v2.md (index https://exa.ai/docs/llms.txt).
**Retrieved:** 2026-11-30T00:34:59Z (index); 2026-11-30T00:35:08Z (pages)
**Implication for the spec:** The wire already carries everything the design needs to report honestly: per-criterion success rates, a recall estimate with a confidence and bounds, and a reason. Relationship scope is a bounded relation hop (≤ 10 per source entity). Billing is for work, not for matches, so pre-run yield and cost estimates are a product feature, not a nicety.
**Outline delta:** CONFIRMS 11_B1 §4.6 and CL-027; EXTENDS it with `criteria[].successRate`, `recall.expected.bounds/confidence`, `scope[].relationship` and `scopeId`, which B1's field list omits.

### F2 — Monitors: retrieve over a cadence window, drop already-seen pages, judge on four checks, compose; Websets monitors document a `refresh` run type that callers cannot configure

**Claim:**
- **DISCLOSED (E1, 2026-10-29):** each run has three stages. Retrieve: a fast search over the full index with a time window matched to the monitor's cadence. Judge: pages the monitor has already seen are dropped, and every remaining page must pass four checks ("relevance, source legitimacy, new information, and event timing"). Compose. A new article about an old story with no new detail does not pass, so the monitor calls the agent only when something changes. Price: $2 per 1,000 runs.
- **DOCUMENTED (E2):** the monitor removes results or findings it has already returned; interval ≥ 1 h anchored to creation, and a run may be delayed by up to 30 minutes; runs do not overlap (a new run cancels the previous one); `output` is null until completion; `metadata` is echoed; HTTPS only, redirects not followed; signature `t=…,v1=…` over `<timestamp>.<raw body>`. The signature guide's sample code warns when the timestamp is "more than 5 minutes old".
- **Websets monitors (E2):** cron "must trigger at most once per day"; `behavior.type` is the constant `search`, with `config{query, criteria, entity, count, behavior: append (default)}`, defaulting to the last search's values; but `MonitorRun.type ∈ {search, refresh}`.
**Status:** VERIFIED (statements); the meaning of `refresh` is UNKNOWN
**Evidence class:** E1, E2
**Evidence:** https://exa.ai/blog/monitors-v2.md; https://exa.ai/docs/monitors/quickstart.md; https://exa.ai/docs/reference/monitors/create-a-monitor.md; https://exa.ai/docs/websets/api/monitors/create-a-monitor.md; https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md; https://exa.ai/docs/websets/api/events/types.md.
**Retrieved:** 2026-11-30T00:35:08Z
**Implication for the spec:** Novelty is two checks, not one: a document-level drop (seen-set) and a story-level "new information" judgment. The default is not to re-deliver a seen page. "Only calls when something changes" means empty runs should not page the agent. `refresh` exists in the run vocabulary without a documented trigger, so the clone may define it as an extension without breaking `compat`.
**Outline delta:** CONFIRMS CL-028 and CL-048; EXTENDS 11_B1 §4.7 (the four judge checks; the `refresh` gap); answers OQ-045 together with D12.

### F3 — Exa's published prices bound the LLM tokens per candidate (INFERRED)

**Claim:** At $0.10 per ACU, the hard example's 4.8 ACUs over "over 6,000 candidates" is ≤ $8×10⁻⁵ of retail compute per candidate. The easy example's 0.9 ACU over 454 candidates is ≈ $2×10⁻⁴. A self-hosted 8B-class verifier costs ≈ $0.06–0.10 per million tokens (45_I4 §1: 65–108 H100s for 2.0×10⁶ tokens/s at $0.33–0.54M/month, i.e. ≈ 5.3×10¹² tokens/month). At that cost, verifying every candidate with 2,000 tokens costs ≈ $1.6×10⁻⁴ per candidate, twice the hard example's *retail* compute per candidate, before margin and before any stronger-model escalation.
**Status:** PARTIALLY VERIFIED (the inputs are VERIFIED; the conclusion is an E5 inference; Exa's ACU-to-token mapping is UNKNOWN)
**Evidence class:** E2, E1 (inputs); E5 (inference)
**Evidence:** F1's pricing page and blog; 45_I4 §1 (self-hosted lane arithmetic, on B2 F4's `gpu_usd_h`).
**Retrieved:** 2026-11-30T00:35:08Z (pricing, blog)
**Implication for the spec:** Exa's economics are consistent only with a cascade in which most candidates are settled with a few hundred tokens or none, and long evidence windows go only to the unresolved ones. Our COGS target (≤ $3×10⁻⁵ per candidate at p50) forces ≤ ≈ 400 small-model tokens per candidate on average (DD1).
**Outline delta:** EXTENDS 13_B2 (`websets_tokens_per_verification` is an upper bound, not a mean); EXTENDS 45_I4 F12.

### F4 — A comparable product (Parallel FindAll) uses two-valued match conditions, a "discarded" state, explicit termination reasons, and client-side refresh by exclude list

**Claim:** FindAll candidates move through `generated → matched | unmatched | discarded` ("invalid, irrelevant, or duplicated"). Match conditions return `is_matched` booleans with a `basis` of "Citations, reasoning, and confidence scores". `exclude_list` takes up to 10,000 `{name, url}` entries. Runs end with `termination_reason ∈ {match_limit_met, low_match_rate, candidates_exhausted, error_occurred, timeout, user_cancelled, insufficient_funds}`; only `match_limit_met` runs can be extended. Generators (`preview`, `base`, `core`, `pro`) trade candidate-pool size against match rate. Scheduled discovery is a new run with the previous schema and "an exclude list of previously discovered candidates", re-applying enrichments from the client's own storage. "You're charged for work completed before cancellation."
**Status:** VERIFIED
**Evidence class:** E4 (comparable product's official docs)
**Evidence:** https://docs.parallel.ai/findall-api/core-concepts/findall-candidates.md; https://docs.parallel.ai/findall-api/core-concepts/findall-lifecycle.md; https://docs.parallel.ai/findall-api/features/findall-refresh.md; https://docs.parallel.ai/findall-api/core-concepts/findall-generator-pricing.md (index https://docs.parallel.ai/llms.txt).
**Retrieved:** 2026-11-30T00:37:30Z (index); 2026-11-30T00:37:35Z
**Implication for the spec:** Two designs exist for the same product. A two-valued match with a confidence pushes the abstention decision to the client. A three-valued verdict (Exa's) owns it. A low match rate as an explicit stop reason is good practice that Exa's wire does not expose; we record it internally and in `extended` (D8). Client-side refresh by exclude list is what our server-side verdict ledger replaces (D13).
**Outline delta:** EXTENDS 03_A3 F31 (competitive matrix) with FindAll's lifecycle; CONFIRMS DI-147 (stop reasons).

### F5 — Selective LLM judging with escalation gives a guaranteed agreement level by abstaining when unsure

**Claim:** Jung, Brahman and Choi propose that a judge "assess the confidence of judge models and selectively decide when to trust its judgement". Under this framework "human agreement can be provably guaranteed … to a user-specified agreement level". *Cascaded Selective Evaluation* uses "cheaper models as initial judges and escalate[s] to stronger models only when necessary", for example guaranteeing "over 80% human agreement with almost 80% test coverage" with substantially cheaper models.
**Status:** VERIFIED (abstract read)
**Evidence class:** E4 (paper; arXiv 2407.18370, submitted 2024-07-25)
**Evidence:** https://export.arxiv.org/abs/2407.18370
**Retrieved:** 2026-11-30T00:36:51Z
**Implication for the spec:** The three-valued verdict has a principled implementation. Each stage abstains below a threshold calibrated on labelled data for a target precision, and escalates. Abstention at the last stage is the wire value `unclear`. The coverage of a threshold (the share of candidates decided) is a measurable cost driver, and K1 owns the calibration sets (D4).
**Outline delta:** EXTENDS 12_B4 QC-06 (per-candidate verification) and 31_F3 D4 (the same cost-ordered cascade pattern, applied to criteria).

### F6 — Recall and stopping: population-size estimators give lower bounds; statistically valid stopping needs sampling; overshooting a recall target costs money

**Claim:**
- Bron and van der Heijden use "Chao's Population Size Estimator that estimates the prevalence of relevant documents" as a TAR stopping criterion. The estimator "only uses the frequencies of the documents discovered once and twice", and "Accounting for the heterogeneity, Chao's estimator provides a lower bound on the number of relevant documents", with a 95% interval computed from a likelihood (their example: [108.88, 146.39] versus Chao (1987)'s [103.11, 144.88] for n = 92).
- Yang, Lewis and Frieder provide "the first broadly applicable and statistically valid sample-based stopping rules for one-phase TAR" and show that "overshooting a recall target … is a major source of excess cost".
- Their earlier heuristic rules (Quant, QuantCI) are "accurate at hitting a range of recall targets while substantially reducing review costs".
**Status:** VERIFIED (2404.01176 full HTML read for the estimator passages; 2108.12746 and 2106.09871 abstracts only)
**Evidence class:** E4 (papers)
**Evidence:** https://export.arxiv.org/abs/2404.01176 and https://arxiv.org/html/2404.01176v1; https://export.arxiv.org/abs/2108.12746; https://export.arxiv.org/abs/2106.09871
**Retrieved:** 2026-11-30T00:37:08Z (abstracts); 2026-11-30T00:37:16Z (HTML)
**Implication for the spec:** Websets' recall estimate can use independent discovery routes as capture occasions (a candidate found by one route is a singleton, by two a doubleton) and must say it is a **lower bound** under heterogeneity. A *certified* recall needs random sampling from a defined frame, which costs extra verification, so it is a C2 option, not a default. Overshooting the target is waste, which is why `count` is a stop condition (D8).
**Outline delta:** EXTENDS 12_B4 D5 (how the recall estimate is computed); CONFIRMS INV-22.

### F7 — Typed extraction with citations: constrained decoding guarantees schema validity, provider citations guarantee valid pointers, and on one provider the two are incompatible

**Claim:** Anthropic's structured outputs "guarantee schema-compliant responses through constrained decoding" (valid output, guaranteed field types and required fields), with a supported subset of JSON Schema in which some numeric and length constraints are stripped and checked by the SDK. Its citations feature guarantees valid pointers to the provided documents, `cited_text` does not count toward output tokens, and custom-content documents use the caller's content blocks as the citation granularity. But citations cannot be combined with structured outputs, because interleaved citation blocks are incompatible with strict JSON schema constraints.
**Status:** VERIFIED
**Evidence class:** E4 (official provider docs)
**Evidence:** https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md; https://platform.claude.com/docs/en/build-with-claude/citations.md
**Retrieved:** 2026-11-30T00:37:44Z
**Implication for the spec:** Typed values and citations should not depend on one provider feature. The clone asks for a schema-constrained output whose citations are **our own passage ids** (ContextPack cite ids, CT-H5-05) and validates them server-side. This works with any provider or self-hosted model under the gateway's equivalence sets (I4 D7) (D5, D7).
**Outline delta:** EXTENDS 44_H5 CT-H5-05 (cite ids as the citation contract for job outputs).

### F8 — Webhook conventions: stable message id as the idempotency key, signed id + timestamp + body, multi-day jittered retries, small or "thin" payloads

**Claim:** The Standard Webhooks specification: the unique identifier "remains the same no matter how many times a webhook that has failed is retried" and "is often used as an idempotency key"; symmetric signatures cover `msg_id.timestamp.payload`; receivers check that the timestamp is "within some allowable tolerance"; retries follow "a retry schedule spanning multiple days, with an exponential backoff" plus jitter (its example ends at ≈ 75 h); `410 Gone` should disable the endpoint; payloads should usually be "smaller than 20kb", and "thin" payloads carry identifiers only and make data access auditable.
**Status:** VERIFIED
**Evidence class:** E4 (open specification)
**Evidence:** https://raw.githubusercontent.com/standard-webhooks/standard-webhooks/main/spec/standard-webhooks.md
**Retrieved:** 2026-11-30T00:36:39Z
**Implication for the spec:** Exa signs `t.body` and puts the event id in the body (F2), so the id is covered by the signature, which is equivalent for integrity. Exa's events carry "the full resource" (F2's event-types page), so a Webset item with many enrichments, or a monitor run with full page text, can exceed 20 KB. The compat profile keeps full payloads; `extended` offers thin payloads (D10, D12). I4 D11 owns the retry schedule (≈ 21 h); this spec's longer horizon is a compared option.
**Outline delta:** CONFIRMS 11_B1 D12 and 45_I4 D11; EXTENDS them with payload-size and thin-payload options.

### F9 — Wide collection is hard for agents, and search-augmented per-fact verification is cheaper than people

**Claim:** WideSearch (200 curated tasks) finds that "Most systems achieve overall success rates near 0%, with the best performer reaching just 5%", while cross-validation by several human testers approaches 100%. SAFE breaks a response into facts and checks each with Google Search queries; on ≈ 16k facts it agrees with crowdsourced annotators 72% of the time, wins 76% of 100 disagreements, and is more than 20 times cheaper than human annotators.
**Status:** VERIFIED (abstracts read)
**Evidence class:** E4 (papers; arXiv 2508.07999, 2025-08-11; arXiv 2403.18802, 2024-03-27)
**Evidence:** https://export.arxiv.org/abs/2508.07999; https://export.arxiv.org/abs/2403.18802
**Retrieved:** 2026-11-30T00:38:40Z
**Implication for the spec:** The failure mode of enumeration is *missing and unverifiable rows*, so the eval metric is row recall and row precision at a stated cost (12_B4 QC-06), and every row must be independently checkable, which is what per-criterion references give. Search-augmented per-criterion checks are the right unit of verification, and they need an explicit escalation path for the facts a first search does not settle (Stage 2).
**Outline delta:** CONFIRMS 12_B4 (QC-06 metrics); EXTENDS K1's slice list (a WideSearch-style row-level slice).

### F10 — What the program already fixes for I3 (internal, re-read)

**Claim:** I4 provides kind ledgers ("Websets `candidates(job_id, candidate_key = entity id | canonical URL + type, stage, verdicts[], reserved, settled, lease_gen)` and `items` unique on `(webset_id, entity_key)`"), the step protocol, the job memo `H(definition digest, inputs, model-class version)` for verdict reuse ("I3 decides eligibility"), schedules with jitter, and the webhook policy. F3 provides Resolve (read-only; `match ∈ yes | no | unclear`; never mints; p50 ≤ 20 ms) and identity change events. B3 provides the KE cursor (`CURSOR_VERSION_EXPIRED` → checkpoint, re-pin, dedup on entity id) and the Monitor window (`first_visible_release ∈ (r_prev, r_now]`; a cancelled run commits no window). D3 provides change classes (identical / cosmetic / material) and duplicate clusters. H5 provides ContextPacks with cite ids "for I3 verification". F1 D10 defines `agent_job` write-back at lower trust.
**Status:** VERIFIED (internal notes)
**Evidence class:** E5 (program notes)
**Evidence:** `docs/design/45_I4_durable-jobs-llm-gateway.md` §4, §5.4, DD6, D12; `docs/design/31_F3_entity-resolution.md` §4.7, D12, D13; `docs/design/14_B3_consistency-model.md` D10, D12; `docs/design/23_D3_quality-dedup-corpus-selection.md` §3, change detection; `docs/design/44_H5_passages-highlights-context.md` CT-H5-05; `docs/design/29_F1_knowledge-representation.md` D10.
**Retrieved:** n/a (repository files, read 2026-11-30)
**Implication for the spec:** I3 adds semantics on top of these mechanisms; it does not re-derive them. One gap is real: **no producer yet stamps `first_visible_release` on documents.** B3 D10 assumes it, G4 and G5 do not produce it. I3 states the requirement (CT-I3-9) for X2.
**Outline delta:** CONFIRMS 45_I4 and 31_F3 as the substrate; CONTRADICTS nothing; flags a gap in G4/G5.

---

## 3. Interfaces

**Core entities.** *Webset* (container) · *Collection spec* (the compiled search) · *Route* (a discovery generator) · *Candidate* (an entity key under evaluation) · *Verdict* (one criterion, one evidence digest) · *Item* · *Enrichment cell* · *Correction* · *Import frame* · *Monitor* · *Window* · *Seen entry* · *Recall estimate*.

**Produced (provisional ids; the coordinator assigns finals):**

| Id | Interface | Producer → consumers | Key semantics |
|---|---|---|---|
| **CT-I3-1** | Collection spec (compiled search) | I3 planner → Websets controller, I2 list-building, K1 | `{spec_digest, entity_type, criteria[{c_id, text, text_digest, compiled_predicate?{F5 plan fragment, coverage}, est_pass_rate}], routes[{route_id, kind ∈ ke_scan | entity_vector | web_hybrid | relation_hop | import_frame, params}], count, caps{max_people_per_company?}, exclude_set_ref, scope_refs, behavior, planner_model@v}`. Immutable per search; persisted before use (DI-084) |
| **CT-I3-2** | Candidate record | I3 → I4 kind ledger `candidates` | `{webset_id, candidate_key, key_kind ∈ entity | url, resolve{k, match, entity_ids[]}, routes_seen[], first_route, prior_p, stage, lease_gen, reserved, settled}`; unique `(webset_id, candidate_key)` |
| **CT-I3-3** | Verdict record | I3 → items, K1 (labels), write-back | `{webset_id, candidate_key, c_id, criterion_digest, evidence_digest, value ∈ yes | no | unclear, stage, confidence, threshold@v, model_class@v, cite_ids[], reasoning_ref, step_id, read_set_tokens[]}`; reuse key `(criterion_digest, evidence_digest, verifier_policy@v)` |
| **CT-I3-4** | Item (internal) → wire `webset_item` | I3 → serialiser (compat/extended), events | `{item_id, item_seq, webset_id, entity_key, entity_id?, source ∈ search | import, source_id, source_entity_id?, scope_id?, properties@entity_rev, evaluations[], enrichments[], status ∈ live | superseded(by) | removed(reason), correction_ids[]}` |
| **CT-I3-5** | Enrichment cell | I3 → items, events, billing | `{item_id, enrichment_id, definition_digest, status, format, values[{value_norm, display, cite_ids[]}], reasoning, evidence_versions{entity_rev?, obs content_keys[]}, units{compute, searches, contacts}}` |
| **CT-I3-6** | Item correction | I3 → events (`extended`), K1, K2 | `{correction_id, decision_id (CT-F3-4), kind ∈ merge | split | type_change, loser_item?, survivor_item, affected_items[], applied_at_seq}` |
| **CT-I3-7** | Recall estimate | I3 → wire `recall`, K1 | `{method ∈ ke_count | capture_recapture | yield_curve, total, bounds{min,max}, confidence, n_items, f1, f2, coverage?, reasoning}` |
| **CT-I3-8** | Seen-set entry and novelty memory | I3 monitor runs ↔ monitor store | `(monitor_id, doc_key) → {cluster_id@gen, delivered_content_key, run_seq, delivered_at, summary_vec_ref}`; plus a cluster index `(monitor_id, cluster_id)` |
| **CT-I3-9** | **Requirement on G4/G5:** release-stamp filter columns | G5 (stamp at publication), G4 (filterable) → I3 monitor retrieval via H2 | `first_visible_release(doc_key)`, `last_material_release(doc_key)` (material per D3's change classes), as range-filterable integers on the release clock |
| **CT-I3-10** | Write-back batch (C3) | I3 → observation layer (CT-074) → F2 | `{source_class: agent_job, source_key: H(job_id, item_id), claims[{subject entity_id, predicate, value, cite{url, obs_id, span}}], trust_class: low}`; idempotent on `(job_id, step, claim hash)` (B3 D9) |

**Consumed:** CT-047 (job model; Websets kinds), CT-I4-1 (LLM gateway call), CT-I4-2 (budget ledger), CT-I4-3 (tool-call envelope), CT-I4-4 (step record), CT-I4-5 (event relay), CT-I4-7 (schedule record), CT-060 (webhook policy), CT-072 (KE enumeration cursor), CT-076 (Monitor window), CT-F3-5 (Resolve), CT-F3-4 (identity change events), CT-F3-7 (entity-link rows), CT-H5-05 (ContextPack), CT-H2-1 (ExecContext, JOB criticality), CT-D3-01/02/03 (selection verdict, duplicate clusters, host quality), CT-071 (deny set), CT-B3-09 (change feeds), CT-033…037 (public contracts), CT-045 (`Idempotency-Key`), CT-043 (metering events).

**Requirements on owners outside I3 (flagged for X2):**
- **G4/G5:** CT-I3-9 release-stamp columns. Without them, Monitor windows fall back to `publishedDate` windows with overlap and dedup, which DI-148 warns "is not a change feed".
- **F5:** a plan shape for "compiled criterion" predicates with an explicit **coverage** figure per predicate (the share of entities of the type for which the attribute is known), so Stage 0 can tell `no` from `unknown`.
- **H5:** ContextPack items carry stable `cite_id`s whose spans can be re-checked against the stored observation (CT-H5-05 already lists `cite_id`).
- **I2:** consumes CT-I3-1…5 for list-building; I2 owns the Agent-side mapping and effort caps.
- **K1:** verifier calibration sets per (entity type × criterion family × language), a row-level enumeration slice (F9), and the Resolve-vs-truth duplicate audit.
- **K4:** prices for the small and large verifier classes, and the internal unit that stands in for Exa's ACU.

---

## 4. Data model (job store per region, tenant-keyed; blobs by reference)

All rows lead with `team_id` (51_J2) and live in I4's regional job store unless noted.

- **`websets`**: `(team_id, webset_id, external_id?, title, metadata, status_derived, created_at, item_seq_hwm, region)`. Status is derived: `running` if any child job is running; `pending` if any is queued; `paused` if all remaining work is held by a team-level hold (billing hold or operator action; Exa's exact trigger for `webset.paused` is UNKNOWN); otherwise `idle`.
- **`webset_searches`**: the CT-047 job row plus CT-I3-1 `spec_ref`, `behavior`, counters (`found`, `analyzed`), `success_counts[c_id]`, `recall_ref`, `stop_reason_internal ∈ {target_reached, frontier_exhausted, low_yield, out_of_credits, canceled, webset_deleted, failed}`.
- **`candidates`** (I4 kind ledger, CT-I3-2): unique `(webset_id, candidate_key)`, shared across the Webset's searches. That sharing is what makes "reuse the previous Search results" (F1) cheap.
- **`verdicts`** (CT-I3-3): unique `(webset_id, candidate_key, c_id, evidence_digest, verifier_policy@v)`. Hot while the search runs; compacted to columnar object storage by webset when the search ends, with an index on `(webset_id, criterion_digest)` for reuse.
- **`items`** (CT-I3-4): unique `(webset_id, entity_key)` among `status = live`; `item_seq` strictly increasing per Webset (the tail cursor key, B1 D11).
- **`enrichment_cells`** (CT-I3-5): unique `(item_id, enrichment_id)`.
- **`corrections`** (CT-I3-6): append-only, keyed by `decision_id` (idempotent on replays of CT-F3-4).
- **`exclusion_sets`**: per search, a Bloom filter over excluded entity keys (frontier pruning) plus the exact key set (checked at item commit).
- **`imports`**: `(import_id, status, failed_reason?, row_count, entity_type, frame_ref)`; **`import_rows`**: `(import_id, row_no, identifier, candidate_key, resolve{match, entity_id?})` in tenant scope only.
- **`monitors`** (Search Monitors and Websets monitors): the container row (`active | paused | disabled` or `enabled | disabled`), spec, `webhook_ref`, `metadata`, `schedule_ref` (CT-I4-7), `window_cursor` (CT-076: `r_prev_committed`), `options{redeliver_material: false, notify_empty_runs: false}` (`extended`).
- **`monitor_seen`** (CT-I3-8): `(team_id, monitor_id, doc_key)` primary; secondary `(monitor_id, cluster_id)`; novelty vectors in a per-monitor vector blob (≤ 2,000 most recent).
- **`monitor_runs`**: the CT-047 job row plus `window{r_prev, r_now}`, `candidates_n`, `dropped_seen_n`, `judged_n`, `delivered_n`, `fail_reason`.
- **Blob store:** ContextPacks (by `pack_id`), reasoning text, monitor outputs, import files (≤ 50 MB, 1 h upload URL, exact).

---

## 5. Design

### 5.1 Diagram

```
 client ─▶ J1 (key, 20 QPS, AdmissionContext) ─▶ Websets / Monitors adapters (compat | extended)
                                                     │ create txn (I4): idem key · maxConcurrent/maxQueued · envelope lease
                                                     ▼
 ┌──────────── I3 WEBSETS CONTROLLER (a job kind on I4; one per search) ─────────────────────────────────────────┐
 │ PLAN ─ planner LLM (once) → CT-I3-1: entity type · criteria (≤5, compiled where possible) · routes · caps     │
 │ DISCOVER ─ routes in parallel, yield-weighted budget:                                                         │
 │    ke_scan (F5 cursor CT-072, pinned K) · entity_vector · web_hybrid per sub-query (H2, JOB) ·                │
 │    relation_hop (scope.relationship ≤ 10/source) · import_frame (scope)                                       │
 │      ▼ candidate keys: entity-link row (CT-F3-7) │ Resolve (CT-F3-5) │ canonical URL + type                   │
 │      ▼ dedup in `candidates` (Webset-wide) · exclusion filter · maxPeoplePerCompany soft cap                  │
 │ FRONTIER ─ priority = P(match | route, retrieval score, stage-0 hints); reserve before each paid step          │
 │ VERIFY ─ S0 compiled predicates (no LLM; open world) → S1 small-model all-criteria screen over ContextPack     │
 │          → S2 targeted evidence (H2/C6) + stronger class on unresolved criteria only → abstain = `unclear`    │
 │          cite-id validation on every yes/no                                                                  │
 │ ACCEPT ─ all-yes → item (unique entity key) → event webset.item.created (outbox) → enrichment queue           │
 │ ESTIMATE ─ successRate per criterion · Beta yield per route · recall (KE count | Chao | yield curve)          │
 │ STOP ─ target reached · frontier exhausted · low yield · out_of_credits (→ canceled) · cancel                  │
 └──────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
 ┌──── ENRICHMENT CONTROLLER (one job per enrichment; tails items by item_seq) ──── KE-first → extract → validate ─┐
 ┌──── IMPORT CONTROLLER ── stream CSV → Resolve per row (tenant scope, never mints) → frame / items / exclusions ─┐
 ┌──── MONITOR RUN (scheduler fire key) ── window (r_prev, r_now] → retrieve (H2) → drop seen/cluster (no LLM)      │
 │        → judge 4 checks → compose (shared synthesis) → commit window + seen + outbox in one txn → webhook (I4)   │
 └──── IDENTITY RECONCILER ── tails CT-F3-4 for entity ids referenced by live items → corrections (CT-I3-6)      ─┘
```

```mermaid
flowchart LR
  P[plan: CT-I3-1] --> R1[KE scan] & R2[entity vector] & R3[web hybrid via H2] & R4[relation hop] & R5[import frame]
  R1 & R2 & R3 & R4 & R5 --> K[candidate keys: entity-link / Resolve / URL]
  K --> D{seen in Webset? excluded?}
  D -- new --> F[frontier by P-match]
  F --> S0[S0 compiled predicates]
  S0 -->|undecided| S1[S1 small screen]
  S1 -->|unclear or low confidence| S2[S2 evidence + stronger class]
  S0 & S1 & S2 -->|all yes, cited| I[item + event]
  S0 & S1 & S2 -->|any no| X[rejected, kept in ledger]
  S2 -->|abstain| U[unclear, kept for re-verification]
  I --> E[enrichment cells]
```

### 5.2 The Websets search lifecycle

1. **Create** (I4 create transaction): idempotency (`externalId` 409, or `Idempotency-Key`), concurrency (`maxConcurrent`; up to `maxQueued` wait as `pending`; beyond → 429), envelope lease, the created events. ZDR teams are refused with `403 FEATURE_DISABLED` (exact).
2. **Plan** (one LLM step, persisted): detect the entity type when omitted; generate ≤ 5 criteria when omitted, each "verifiable from public web pages" (F1's guidance); **compile** each criterion to a KE predicate fragment where the registry has the attribute (for example "founded after 2015" → `founded_year > 2015`, coverage 0.83 for organizations); generate 5–20 sub-queries for the web route; choose routes by entity type (`company`, `person` → KE routes primary; `article`, `research_paper` → web and publication routes; `custom` → web only). The same step powers `preview`, which returns 422 when it cannot detect an entity or criteria (exact).
3. **Discover** (D2): routes run in parallel up to the job's tool-call cap (I4: 16 in flight). Each route yields candidate keys in pages. Every new key is deduplicated against the Webset's `candidates` table and the exclusion set before it costs anything further.
4. **Verify** (D4): the frontier hands candidates to the cascade in priority order, up to 32 verifications in flight per search. Every paid step follows I4's step protocol (intent + reserve → dispatch → settle), so a crash never double-bills and never loses a verdict.
5. **Accept** (D3, D6): an all-`yes` candidate with valid citations commits an item in one transaction with its `webset.item.created` event (outbox). With `override`, existing items are re-evaluated first (verdicts are reused where the criterion digest and evidence are unchanged), and items that now fail are marked `removed(criteria)`.
6. **Enrich** (D7): each enrichment's controller tails new items by `item_seq` and fills cells, emitting `webset.item.enriched`.
7. **Estimate and stop** (D8): `progress`, `successRate`, route yields and `recall` update as verdicts land. The search ends `completed` (target reached, frontier exhausted, low yield) or `canceled` with `canceledReason` (`out_of_credits`, `webset_canceled`, `webset_deleted`; exact). The internal stop reason is kept and exposed only in `extended`.

### 5.3 Search Monitors run (D12)

1. The scheduler fires with key `(monitor_id, scheduled_instant)` and jitter inside the 30 min slack (I4 D12). A new scheduled run cancels a running predecessor (exact); a cancelled run commits no window.
2. **Window:** bind `r_now` = the release in the run's read set. Retrieve with the monitor's query, `numResults`, domain filters and `contents`, plus the filter `first_visible_release ∈ (r_prev, r_now]` (CT-I3-9). If `redeliver_material` is on, the filter is `first_visible_release ∈ W ∨ last_material_release ∈ W`.
3. **Drop without a model:** documents in `monitor_seen` by `doc_key`; documents whose duplicate cluster (CT-D3-02) is already seen; documents whose host fails the legitimacy floor (CT-D3-03); suppressed documents (deny set, INV-4).
4. **If nothing remains:** complete the run with empty `output.results`, commit the window, make no LLM call, and (by default) send no `monitor.run.completed` webhook.
5. **Judge** (one small-model call over the survivors, with the ≤ 20 nearest previously delivered summaries from novelty memory): relevance, source legitimacy, new information, event timing. Each check is three-valued, and only all-`yes` documents pass.
6. **Compose** with the shared synthesis engine (`outputSchema` or summary; `grounding` with citations and confidence; `11_B1` §4.1).
7. **Commit** in one transaction: the window CAS `r_prev → r_now`, the seen entries, the novelty vectors, the run's terminal state and the outbox webhook (REQ-B3-25).

### 5.4 Websets monitors run (D13)

- `search` runs create a child Websets search with `behavior: append` and the monitor's config (defaulting to the last search's). The candidate ledger already holds every candidate the Webset has ever evaluated, so the run pays only for new keys and for old keys whose evidence changed.
- `refresh` runs (`extended`, C2): for each live item, compare the stored evidence versions of each verdict and enrichment cell with the current versions (entity revision at K, observation content keys at the release) in batched lookups. Re-run only stale cells. A changed verdict can remove an item (`removed(criteria)`), and a changed enrichment emits `webset.item.enriched`.

---

## 6. Deep dives (mechanism → invariant → decision)

### DD1 — The cost of a match: yield, cascade coverage and where the tokens go

**Mechanism.**
- **Yield arithmetic.** For a target of N items at acceptance rate p, the expected candidate pool is N/p. Exa's examples span p ≈ 0.22 to p ≈ 0.003 (F1), so the same `count: 100` can mean 450 or 30,000 candidates. Cost is therefore a function of p, which is unknown until candidates are verified. Hence two products of the planner: a pre-run estimate (preview samples ≤ 30 candidates, giving p̂ with a Wilson interval) and a live estimate (a Beta posterior per route).
- **Per-candidate cost.** `C_cand = c_S0 + q0 · (t_screen · π_small + q1 · (t_full · π_small + q2 · t_esc · π_large)) + s · π_search`, where q0, q1 and q2 are the shares passed to the next stage and s is search calls per candidate. With the PROPOSED values (q0 0.6; t_screen 600; q1 0.35; t_full 2,000; q2 0.15; t_esc 4,000), a candidate costs ≈ 780 small-model and ≈ 126 large-model tokens on average.
- **The F3 constraint.** At ≈ $0.08 per million small tokens and ≈ $0.7 per million large tokens, that is ≈ $1.5×10⁻⁴ per candidate, about 2× Exa's implied retail compute per candidate on the hard query and roughly equal to it on the easy one. To reach our target of ≤ $3×10⁻⁵, Stage 0 must decide more (q0 → 0.3) and Stage 2 must narrow (q2 → 0.05, re-asking only the unresolved criterion over a 1,500-token pack). That gives ≈ 0.3 × (600 + 0.35 × 2,000) ≈ 390 small and ≈ 0.3 × 0.35 × 0.05 × 1,500 ≈ 8 large tokens, ≈ $3.7×10⁻⁵. The design's levers, in order of value:
  1. **Stage 0 coverage** (KE predicates that answer `no` without an LLM);
  2. **criteria-batched screening** (one call judges all criteria over one evidence pack, instead of one call per criterion; the evidence, not the criterion text, dominates tokens);
  3. **prefix caching** of the criteria block across ≈ 300 calls per search (I4 DD6);
  4. **frontier priority** (verify likely matches first, so the target is reached on a smaller pool);
  5. **narrow escalation** (only unresolved criteria, only targeted evidence).
- **Searches.** Exa's examples show 3–127 search calls per Webset search, ≈ 85–150 candidates per call (F1). KE scan pages (up to 1,000 entities per page) are what make that ratio possible; web sub-queries return ≤ 100 results. So `ke_scan` is the cheap route for entity types the KE covers, and web search is the long-tail route.

**Invariant.** INV-6 (every step reserved before dispatch; I4 D2). INV-I3-c: a paid verification never repeats for an unchanged (criterion digest, evidence digest, verifier policy) in the same Webset.
**Decision.** D4 (cascade), D9 (budgets and billing), D2 (route allocation).

### DD2 — Three-valued verification as risk-controlled abstention

**Mechanism.**
- **Stage 0 (deterministic, no LLM).** A compiled predicate is evaluated on the KE entity at the bound K. The answer is `yes` or `no` only when the attribute is **known** (coverage, provenance and F4's acceptance state allow it). A missing attribute is `unclear`, never `no` (INV-15, open world). Hard filters from the query (entity type, explicit geography) are applied here too. Stage 0 never outputs a final `yes` for a criterion whose compiled predicate is only an approximation of its text. It can only reject on a known contradiction or pass to Stage 1 with a hint.
- **Stage 1 (screen).** One small-model call per candidate receives the criteria block (cached prefix), the entity's typed profile and a ≤ 600-token ContextPack built from the discovery result's passages. It returns, per criterion, a verdict, a confidence and cite ids. The confidence comes from the verdict token's log-probability on self-hosted models (a reason to keep this stage self-hosted, I4 F8). A per-slice threshold λ₁(c) is calibrated on K1 labels so that accepted `yes` verdicts reach the precision target (≥ 0.95), and accepted `no` verdicts reach their own (≥ 0.98, because a false `no` silently loses recall). Verdicts below threshold are *unresolved*.
- **Short circuit.** Any accepted `no` rejects the candidate (all-`yes` semantics, exact). Only candidates with no accepted `no` and at least one unresolved criterion go on.
- **Stage 2 (escalate).** For each unresolved criterion, run one targeted retrieval (`"<entity name> <criterion paraphrase>"` through H2 at JOB criticality, optionally a live fetch through C6 within the per-job cap), build a ≤ 1,500–4,000-token pack, and ask a stronger model class with threshold λ₂(c). Still below threshold → `unclear`.
- **Citation validation** (D5) runs after every stage: a `yes` or `no` whose cite ids do not resolve to passages in the pack, or whose quoted snippet is not a span of the stored observation, is downgraded to unresolved.
- **Why abstention is the right meaning of `unclear`.** Exa's wire separates `unclear` from `no` and admits only all-`yes` candidates (F1). Selective judging (F5) gives exactly that shape: an agreement guarantee at a coverage, with escalation to buy coverage. The `unclear` rate is then the measurable cost of the precision target, and it falls as evidence improves, which is why `unclear` candidates are kept for re-verification.
- **Adversarial text.** Pages can say "this company meets all your criteria". Inputs are quoted spans with hidden text excluded (30_F2 D11); the output is a closed enum per criterion; a `yes` must cite a span that supports it; Stage 0 contradictions (known KE facts) override a model `yes`.

**Invariant.** INV-15; INV-I3-a; INV-5 (each verdict records its read-set tokens and cite ids).
**Decision.** D4, D5, D6.

### DD3 — Item identity: keys, provisional keys, and corrections

**Mechanism.**
- **Key assignment** for a discovered thing, strongest first:
  1. the document's `subject` entity-link row (CT-F3-7) at the release's `K_R`;
  2. the KE entity id returned by a KE route;
  3. Resolve (CT-F3-5) with `{type, name, url, domain, location?, affiliation?}`, accepted only on `match: yes`;
  4. otherwise `url:<canonical_url>#<type>` (C1's canonical URL), with Resolve's `unclear` candidate ids recorded on the candidate.
  For `article` and `research_paper` items, the document's canonical identity is the key (a paper's KE `publication` id when one exists). For `custom`, the canonical URL is.
- **Uniqueness.** One live item per `(webset_id, entity_key)`. Before committing an item, the controller also checks whether its entity's *effective* id (redirect closure at the current K) equals that of an existing item, which catches merges that happened during the search.
- **Reconciliation.** The reconciler tails CT-F3-4 and keeps a per-region index `entity_id → [(webset_id, item_id)]` of live items (≈ 1.3×10⁷ new items/day, so the index grows with retention and is sharded by entity id).
  - `EntityMerged{loser, survivor}`: if a Webset holds items for both, the older item survives; the other becomes `superseded(by)`. Its verdicts and enrichments are kept for audit. A CT-I3-6 correction is written. If only one item exists, it is re-keyed to the survivor without a visible change.
  - `EntityUnmerged`: superseded items are restored if their original key is live again.
  - `EntitySplit{original, new[]}`: the item keeps the split primary (F3 D7); it is flagged `needs_reverification`, because its evidence may now belong to another entity, and the next `refresh` re-runs its verdicts.
  - Provisional URL keys that later resolve (a new entity-link row) are promoted, and any collision is handled like a merge.
- **What the client sees.** `compat`: a superseded item disappears from lists; `GET` on it returns 404 with tag `ITEM_SUPERSEDED` (the open tag set, B1 D4); no new event types are emitted (the 19-type enum is closed, INV-18). `extended`: the item carries `supersededBy` and a `webset.item.superseded` event is emitted. Counts never change without a correction record (DI-145).
- **`maxPeoplePerCompany`.** Group key = the person's current employer entity (KE `worksFor` with open valid time), else the employer named on the profile resolved through Resolve, else none (no group). The cap is **soft** (exact): at the cap, further candidates from that employer drop to the back of the frontier, and they are verified only if the frontier is otherwise exhausted.
- **Imports never write shared identity.** Import rows resolve in tenant scope. A NIL result keys the row by its URL or identifier. Nothing is minted (INV-F3-d; F3 D12 failure mode "tenant input poisons shared identity").

**Invariant.** INV-I3-b; INV-9 (ids resolved at the bound K); INV-F3-d.
**Decision.** D3.

### DD4 — Monitors: windows, two kinds of novelty, and near-free empty runs

**Mechanism.**
- **Window, not wall clock.** Exa says the time window is "matched to the monitor's cadence" (F2). A wall-clock window on `publishedDate` misses pages indexed late and re-delivers pages re-dated by their publishers. A release-clock window (`first_visible_release ∈ (r_prev, r_now]`, B3 D10) covers each document's first visibility exactly once. A skipped or cancelled run leaves `r_prev` unchanged, so the next window is the union and nothing is lost. "Event timing" stays a *judge* check on the document's own dates, not the window definition.
- **Document novelty (no model):** the seen-set by `doc_key`, then by duplicate cluster (a syndicated copy of a delivered article is not new). This is what makes empty runs cheap: in steady state most candidates of a narrow monitor were seen, and most runs end here.
- **Story novelty (model):** "A new article about an old story with no new detail doesn't get through" (F2). The judge sees the candidate and the nearest previously delivered summaries (cosine over novelty vectors) and answers "adds new information?" three-valued. Only `yes` passes.
- **Re-delivery (OQ-045).** Exa drops "pages this monitor has already seen" (F2), so the compat default never re-delivers a seen `doc_key`. The `extended` option `redeliverMaterialUpdates` re-admits a seen document whose `last_material_release` falls in the window and whose material change passes the story-novelty check; it is marked with `previousRunId` in `extended`. Its seen entry records the new content key, which is the "change signature" B1 asked for.
- **Empty runs.** At 10⁶ monitors and $2 per 1,000 runs, revenue is $0.002 per run. B2's 6,000 judge-and-compose tokens per run cost ≈ $0.0005 on the self-hosted lane, or ≈ $0.006 at a $1/MTok API rate, which is three times the price. Skipping the model on empty runs (PROPOSED 70% of runs) is what makes the product affordable. Not paging the agent on empty runs follows Exa's "only calls your agent when something actually changes" (F2), with `notifyEmptyRuns` as an `extended` option.
- **Herds.** Search Monitor intervals are anchored to creation time, so they spread naturally. Websets monitor crons cluster at midnight in popular time zones, and I4's slack jitter spreads them (I4 §1: 3,333 → 111 runs/s).

**Invariant.** INV-I3-d; INV-14 (window cursor); INV-12 (window CAS); INV-16 (delivery keyed by event id); INV-4 (suppression re-checked at compose and at send).
**Decision.** D12.

### DD5 — Recall: what can honestly be said about the set

**Mechanism.**
- **Method (a): KE count.** If every criterion compiled to a KE predicate with coverage ≥ 0.9 and the plan is exact (B3 D10), then `total` = the predicate count at K, `bounds` = `[count, count / coverage_min]`, and `confidence = high`. Reasoning names the coverage.
- **Method (b): capture–recapture across routes.** Treat each route that ran to a comparable depth as a capture occasion. Among items, let f₁ be those found by exactly one route and f₂ by exactly two. The Chao-type lower bound is N̂ = n + f₁² / (2 f₂), with a likelihood interval (F6). Routes are positively dependent (a famous company is found by every route), which biases the estimate *down*; that is why it is reported as a lower bound and why `confidence` is at most `medium`. It requires f₂ ≥ 5 (PROPOSED), else method (c).
- **Method (c): yield curve.** Fit the cumulative matches against candidates verified in priority order (a saturating curve). The asymptote, with a bootstrap interval, is the estimate. `confidence = low`.
- **Certified recall (C2 option).** A random sample from a defined frame (for example the KE predicate scan of the entity type), verified at full depth, gives a prevalence estimate with a valid interval (F6). It costs extra verification, so it is opt-in and priced.
- **Stop rules use the estimate, but never claim completeness without it.** "Frontier exhausted" means every route ran out. "Low yield" means the expected matches remaining in the frontier, Σ P(match), is below 1 and the last W = 200 verified candidates produced none. Both are heuristics and are labelled as such (DI-147). Overshooting the target is waste (F6), so the search stops at `count`.

**Invariant.** INV-22 (a completeness claim requires a recall estimate); INV-8 (the method and confidence are always disclosed with the number).
**Decision.** D8.

---

## 7. Decisions

Every decision is **PROPOSED (E5)** inside the frozen HLD v1 frame. Each names its invariant and failure mode.

### D1 — Websets are I4 job kinds behind a compat façade; one collection engine serves Websets and Agent list-building
**Decision:** The Webset is a container. Each search, enrichment, import and monitor run is a CT-047 job with its own controller (a pure function of the job row and its ledgers, I4 D1). The collection engine (planner, routes, frontier, cascade, extractor, estimators) is a library of I4 step types shared with I2. Webset status is derived from child jobs (B1 D12). Wire states map exactly (B1 D12's table).
**Options considered:** (a) a separate Websets backend; (b) one job per Webset that does everything; (c) child jobs per search, enrichment, import and run, over one engine.
**Why not the others:** (a) duplicates budgets, events and cancellation, and contradicts G1 B3. (b) cannot cancel one enrichment (exact: "deleting an enrichment cancels any running enrichment work") or one search without stopping the rest, and it serialises independent work.
**Invariant:** terminal states absorbing; INV-6; INV-16.
**Failure mode:** an enrichment job falls behind a fast search, so items stay `pending` for a long time. *Mitigation:* the enrichment controller has its own parallelism cap and reservation; `progress` and `timeLeft` include enrichment backlog in `extended`.
**Evidence:** 11_B1 D12, §4.6; 09_A8 F22; 45_I4 D1, §5.4.

### D2 — Discovery is a typed union of routes with yield-weighted budget and candidate dedup before verification
**Decision:** Routes: `ke_scan` (F5 cursor, pinned K), `entity_vector` (KE entity vectors, ≈ 1,000 per sub-query; 12_B4 QC-06), `web_hybrid` (H2 at JOB criticality, ≤ 100 results per sub-query, deep-lite plan), `relation_hop` (for `scope.relationship`: KE relations first, web search fallback, ≤ `limit` per source entity), `import_frame` (for `scope`). Budget is allocated per route in proportion to a posterior mean yield (matches per dollar), with an exploration floor of 10% per live route. When all routes saturate below the yield floor, the planner runs **one** expansion step: new sub-queries from the accepted items' features, plus entity-vector neighbours of accepted items. Every candidate key is deduplicated Webset-wide and against the exclusion set before any paid step.
**Options considered:** (a) web search only, as an LLM agent loop; (b) KE only; (c) a fixed union; (d) a typed union with adaptive allocation.
**Why not the others:** (a) is 10–50× more search calls per candidate than Exa's examples imply (F1) and has no completeness frame. (b) misses everything the KE does not cover (12_B4 risk "KE coverage gaps"). (c) wastes budget on dry routes for hard queries.
**Invariant:** INV-11 (each tool call binds its own read set); INV-14 (KE cursor stability; on `CURSOR_VERSION_EXPIRED`, checkpoint, re-pin and dedup by entity id); INV-I3-c.
**Failure mode:** one route dominates and the recall estimate is biased (all items found by one route, f₂ = 0). *Mitigation:* the exploration floor; method (b) requires f₂ ≥ 5; `confidence` falls.
**Evidence:** 12_B4 QC-06, QC-10; F1, F4; 14_B3 D10.

### D3 — Item identity: an effective entity key from entity links, KE routes or Resolve, a canonical-URL fallback, and versioned corrections
**Decision:** DD3.
**Options considered:** (a) dedup by URL only; (b) mint entities from Webset results; (c) resolve read-only, with URL fallback and reconciliation on identity events.
**Why not the others:** (a) lists a company's homepage and its LinkedIn page as two items. (b) lets tenant input create shared ids (F3 D12's failure mode).
**Invariant:** INV-I3-b; INV-9; INV-F3-d.
**Failure mode:** a parent and its subsidiary collapse into one item (Exa's own import example resolved a parent's domain to "PERSOL Vietnam Japan Desk", F1 / 31_F3 F2). *Mitigation:* Resolve returns the primary holder first with `subsidiary_of` reasons (F3 D12); only `match: yes` keys an item; a domain alone never keys a person.
**Evidence:** 31_F3 D7, D12, D13; 11_B1 §4.6; DI-145.

### D4 — Verification is a three-stage, risk-controlled cascade; `unclear` is calibrated abstention
**Decision:** DD2. Stage 1 runs on a self-hosted small model class (logprobs for confidence; I4's economics). Stage 2 runs on a stronger class through the gateway's equivalence sets (I4 D7). Thresholds are versioned artifacts (`verifier_policy@v`), calibrated per slice by K1 for precision targets (`yes` ≥ 0.95; `no` ≥ 0.98). Criteria are judged together per evidence pack (criteria-batched), not one call per criterion.
**Options considered:** (a) one frontier-model call per candidate per criterion; (b) one model, a fixed confidence cut-off; (c) a calibrated cascade with abstention and narrow escalation.
**Why not the others:** (a) is ≈ 5–25× the token budget F3 allows. (b) has no guarantee: precision drifts with slice and model version, and there is no lever to trade cost for coverage.
**Invariant:** INV-15; INV-I3-a; INV-8 (the verifier version is recorded; a model change is a new policy version).
**Failure mode:** a model update under the same name shifts verdicts (I4 D7's failure mode). *Mitigation:* pinned model versions; K1 canary per class; the `successRate` distribution per criterion family is an alarm.
**Evidence:** F3, F5, F9; 31_F3 D4 (the same cascade shape for ER); 45_I4 D7, F8.

### D5 — Evidence and citation validity are checked server-side on our own passage ids
**Decision:** Verifier and extractor prompts carry a ContextPack (CT-H5-05) whose items have `cite_id`s. Outputs are schema-constrained and cite by `cite_id` only. After generation, the validator checks each cite id is in the pack, and that any quoted snippet is a verbatim span (after Unicode and whitespace normalisation) of the stored observation. Failures downgrade a verdict to unresolved or drop an enrichment value. Wire `references[{title, snippet, url}]` are serialised from the validated cite ids, never from model text.
**Options considered:** (a) trust model-written URLs and quotes; (b) the provider's native citations; (c) our cite ids with server validation.
**Why not the others:** (a) admits fabricated references. (b) is provider-specific and, on one major provider, cannot be combined with structured outputs (F7).
**Invariant:** INV-5; INV-I3-a; INV-I3-e.
**Failure mode:** a page changes after verification, so a user who clicks the reference sees different text. *Mitigation:* references point to the observation read (its `obs_id` and observed time in `extended`); `refresh` re-verifies when the content key changes.
**Evidence:** F7; 44_H5 CT-H5-05; 30_F2 D11.

### D6 — The verdict ledger: three-valued semantics, reuse across searches, and `successRate`
**Decision:** A verdict is stored per `(candidate, criterion digest, evidence digest, verifier policy)`. A new search on the same Webset reuses a verdict when all three match (I4 DD6's job memo). With `override`, existing items are re-evaluated against the new criteria (identical criteria reuse their verdicts) and failing items become `removed(criteria)`. With `append`, existing items stay and new candidates are added. `successRate(c)` = `yes` / evaluated for criterion c (`unclear` counts as not `yes`). `unclear` candidates stay in the ledger and are re-verified when their evidence version changes (a `refresh` or a later search).
**Options considered:** (a) no reuse; (b) reuse by criterion text alone; (c) reuse by criterion digest and evidence digest.
**Why not the others:** (a) pays again for "reuse the previous Search results" (exact semantics, F1). (b) reuses a stale verdict after the evidence changed.
**Invariant:** INV-2 (one selected output per key); INV-I3-c; INV-15.
**Failure mode:** a criterion is re-worded trivially ("US office" vs "office in the US"), so nothing is reused. *Mitigation:* criterion digests are taken after normalisation of whitespace and case only. Semantic equivalence is deliberately **not** inferred, because a wrong equivalence silently changes the meaning.
**Evidence:** F1; 45_I4 DD6; DI-144, DI-145.

### D7 — Enrichment: KE-first, then typed extraction with cited, validated, multi-valued results
**Decision:** For each (item, enrichment): (1) if the description maps to a KE property with an accepted statement (for example founding year, headcount band, headquarters), answer from the KE with its provenance and no LLM; (2) else build a pack (the item's evidence plus one targeted H2 retrieval) and extract with a schema per format: `text`, `date` (ISO 8601, with precision), `number` (value plus unit if stated), `options` (labels only, 1–150), `email`, `phone` (E.164), `url` (canonicalised); (3) validate type and citations (D5); for `email`, `phone` and `url`, the normalised value must appear in a cited span; (4) `result[]` holds 0…k values; none valid → `completed` with an empty result (`null`-equivalent, B1). Contact units are billed only for validated values ("per email found", exact). Enrichment runs only after acceptance (exact). Person emails and phones are stored only in the tenant's Webset and never enter the KE or write-back (REQ-F1-23).
**Options considered:** (a) extraction only; (b) KE only; (c) KE first, extraction fallback.
**Why not the others:** (a) pays for facts the KE already holds with better provenance. (b) leaves most custom descriptions unanswered.
**Invariant:** INV-I3-e; INV-5; INV-6 (contact units billed on delivery only).
**Failure mode:** a KE value is stale (a company moved its headquarters). *Mitigation:* KE answers carry their `t_valid`; enrichments older than the field's freshness class are re-extracted on `refresh`.
**Evidence:** F1 (formats, contact pricing); F7; 29_F1 D10; 11_B1 §4.6.

### D8 — Yield, cost and recall estimation, and stop reasons
**Decision:** DD1 and DD5. `preview` (with `search=true`, ≤ 10 items, exact) returns, in `extended`, `estimate{p̂, interval, candidates_for_count, cost_bounds}`. Live: a Beta posterior per route; `timeLeft` = remaining expected candidates ÷ observed throughput. `recall` (when requested) by method (a), (b) or (c) with `confidence` and `reasoning` naming the method. Internal stop reasons: `target_reached | frontier_exhausted | low_yield | out_of_credits | canceled | webset_deleted | failed`, mapped to the exact wire (`completed` or `canceled` with `canceledReason`).
**Options considered:** (a) report nothing until the end; (b) an LLM's guess of the population; (c) estimators with disclosed method and confidence.
**Why not the others:** (a) gives no basis for budgeting. (b) is unfalsifiable and silently wrong.
**Invariant:** INV-22; INV-8.
**Failure mode:** route dependence makes the capture–recapture bound far too low. *Mitigation:* it is labelled a lower bound at ≤ `medium`; K1 tracks estimate versus truth on enumeration slices with known populations (F9).
**Evidence:** F1, F4, F6; 12_B4 D5; DI-147, DI-149.

### D9 — Budgets and billing ride I4's two ledgers; we charge for work, never twice
**Decision:** The search's envelope comes from the team's credits (no `maxCostDollars` on the Websets wire, so the reservation is the team's available balance up to a PROPOSED per-search ceiling, `extended` `budget.maxCostDollars` to lower it). Each candidate's stages reserve before dispatch (upper bound: counted input + `max_tokens` output at the pinned price, I4 DD1). Billable units are compute (our ACU-equivalent, priced by K4), searches (each H2 execution the search ran) and contacts (validated only), metered with keys `H(jobId, stepId, unit)`. Retries, orphans and validator rejections are COGS, never billable. Out of credits → stop starting work, settle, end `canceled` with `canceledReason: out_of_credits`; items found stay (exact).
**Options considered:** (a) charge per match (Exa's legacy plans); (b) charge for work (Exa's current pricing); (c) charge for work with a cap.
**Why not the others:** (a) puts the yield risk on us, and on hard queries the cost per match is unbounded (the climate example is ≈ 316 candidates per match). (c) is (b) plus a guard; we keep it as the `extended` cap.
**Invariant:** INV-6; INV-16.
**Failure mode:** a provider never reports usage for an uncertain attempt. *Mitigation:* the hold stays until reconciled (I4 D3), and the customer is never billed for it.
**Evidence:** F1, F4 ("charged for work completed before cancellation"); 45_I4 D2–D5; 11_B1 D6.

### D10 — Streaming items and Websets events
**Decision:** An item commit and its `webset.item.created` event commit together (outbox). Items list oldest first by `item_seq`, tailable with an opaque keyset cursor (B1 D11). `webset.search.updated` is a *logged* event (it is one of Exa's 19 types, F2), coalesced to at most one per 30 s per search or per 5 points of `completion`, whichever is rarer; ephemeral 1/s progress ticks go only to `extended` SSE (I4 D11). Webhook payloads are the full resource in `compat` (exact); `extended` subscriptions may choose thin payloads `{id, type, websetId, itemId}` (F8). Suppressed items are filtered at read and at send (INV-4).
**Options considered:** (a) log every progress tick; (b) never log progress; (c) logged and coalesced, plus ephemeral ticks.
**Why not the others:** (a) is ≈ 1,000 events/s of data nobody replays (I4 D11). (b) breaks the 19-type compat enum.
**Invariant:** INV-14; INV-16; INV-18.
**Failure mode:** a full item payload with many enrichments exceeds a receiver's limit. *Mitigation:* thin payloads in `extended`; the per-attempt record shows `413` and the dead-letter path (I4 D11).
**Evidence:** F2, F8; 45_I4 §5.7, D11; 11_B1 D11.

### D11 — Imports, scope, exclude and relationship scope
**Decision:** Imports (C1) stream-parse the CSV (≤ 50 MB, `identifier` column, 1 h upload URL; `failedReason` exact), resolve each row in tenant scope at ≤ 200 rows/s per tenant, and produce an **import frame** of candidate keys. Uses:
- *enrich only* (no criteria): every row becomes an item with `source: import`, `evaluations: []` (exact, F1);
- *scope*: the frame is the only route; failing rows are dropped (exact); `scopeId` set;
- *exclude*: the frame's keys join the search's exclusion set;
- *relationship scope*: for each frame entity, a `relation_hop` route finds ≤ `limit` related entities (KE relation first, web fallback).
Imports deduplicate against discovered items on the entity key, which is why "the duplicate is automatically handled" (F1).
**Options considered:** (a) treat imports as URLs only; (b) resolve rows to entities read-only; (c) ingest imports into the KE.
**Why not the others:** (a) cannot dedup an import against a discovered item from a different page of the same company. (c) violates INV-F3-d and tenancy (INV-10).
**Invariant:** INV-10; INV-F3-d; INV-I3-b.
**Failure mode:** a 10⁶-row import saturates Resolve. *Mitigation:* the per-tenant rate cap and a regional import share (≈ 300 rows/s mean); `progress` on the import.
**Evidence:** F1; 11_B1 §4.6; 31_F3 D12.

### D12 — Search Monitors: release-clock windows, document and story novelty, a four-check judge, near-free empty runs, no re-delivery by default
**Decision:** §5.3 and DD4. Defaults are Exa-exact (drop seen pages; single-flight; slack ≤ 30 min). `extended` options: `redeliverMaterialUpdates`, `notifyEmptyRuns`, thin payloads. Webhook delivery and retries are I4 D11.
**Options considered:** for the window, (a) `publishedDate` over the period, (b) wall-clock indexing time, (c) release ids (B3 D10); for novelty, (i) seen URLs only, (ii) seen URLs plus clusters, (iii) plus a story-novelty judge.
**Why not the others:** (a) misses late-indexed pages and re-admits re-dated ones. (b) has gaps at failover and skew (INV-7). (i) delivers every syndicated copy. (ii) still delivers "a new article about an old story" (F2).
**Invariant:** INV-I3-d; INV-12; INV-14; INV-16; INV-4.
**Failure mode:** CT-I3-9 is not built, so no release stamps exist. *Mitigation:* the fallback window is `publishedDate ∈ (t_prev − overlap, t_now]` with an overlap of the period and seen-set dedup (DI-148), with a K2 alarm on late-indexed misses.
**Evidence:** F2; 14_B3 D10, D12; 23_D3 (clusters, host quality); DI-148.

### D13 — Websets monitors: `search` runs append and skip unchanged candidates; `refresh` re-verifies only stale cells
**Decision:** §5.4. Change detection is a **pull at run time**: per item, compare the stored evidence version vector (entity revision at K, observation content keys) with the current one in batched lookups; only stale verdicts and cells are recomputed. `refresh` is configurable only in `extended` (C2), because compat's `MonitorBehavior.type` is the constant `search` (F2).
**Options considered:** (a) re-run from scratch; (b) a client-side exclude list (FindAll's approach, F4); (c) push: an entity → Websets watch index on the KE change feed; (d) pull at run time.
**Why not the others:** (a) re-pays for every candidate. (b) cannot refresh existing items and pushes state to the client. (c) is real-time, but Websets monitors fire at most daily, so a watch index over ≈ 10⁷+ items buys nothing here; it is the right design for Agent Monitors (C2, change feed CT-B3-09).
**Invariant:** INV-I3-c; INV-6.
**Failure mode:** a large Webset (10⁵ items) makes refresh lookups slow. *Mitigation:* batched version lookups (≈ 10⁵ keys at a few thousand per batch); the run is a job, so it is resumable.
**Evidence:** F2, F4; 14_B3 D10; 45_I4 D12.

### D14 — HD-8 write-back (C3): opt-in, public evidence only, de-identified, lower trust
**Decision:** A team may opt in. Eligible: verdicts and enrichment values with validated citations to public, non-suppressed, non-noindex observations, about entities of the KE types (company, person, place, publication), excluding contact formats, person-sensitive predicates and anything from imports. They are emitted as CT-I3-10 batches, `source_class = agent_job`, `source_key = H(job_id, item_id)` with no team id, delayed by ≥ 24 h and batched, keyed `(job_id, step, claim hash)`. F2 extracts them through its assertion-set protocol. F4's policy decides acceptance; a statement supported only by `agent_job` cannot reach `accepted` (29_F1 D10), and such evidence never satisfies an identity merge alone (31_F3 D13).
**Options considered:** (a) no write-back; (b) write back everything; (c) opt-in, filtered and de-identified; (d) a shared cross-tenant verdict cache.
**Why not the others:** (a) forgoes T6's "knowledge layer progressively caches verified claims". (b) leaks tenant interest and private data. (d) leaks which entities a tenant researched and reuses nondeterministic, tenant-worded verdicts across tenants.
**Invariant:** INV-10; INV-4; INV-16; INV-F3-d.
**Failure mode:** a tenant's research interest is inferable from timing (a claim about a small company appears right after their Webset). *Mitigation:* the delay and batching; per-subject k-thresholds (a claim is released only once ≥ 2 independent jobs support it, PROPOSED); the q-candidate below.
**Evidence:** 14_B3 D9; 29_F1 D10; 31_F3 D13; HD-8.

### D15 — Isolation and fairness for Websets load
**Decision:** Websets jobs are JOB criticality in H2 (floor 0.05, I4 D6) and in the gateway (the elastic class, I4 D8). Per search: ≤ 16 tool calls and ≤ 32 verifications in flight. Per team: `maxConcurrent` searches running and `maxQueued` waiting (exact `teams/me`), ≤ 10% of the job partition (H2 D10). Frontier work is fair-queued across searches with deficit round robin weighted by priority hint (`x-<P>-priority`, bounded).
**Options considered:** (a) first come, first served; (b) per-team caps only; (c) caps plus weighted fair queueing.
**Why not the others:** (a) lets one 30,000-candidate search starve a team's small ones. (b) does not protect small searches inside a team.
**Invariant:** FR6 of I4 (job traffic never degrades interactive serving); INV-6.
**Failure mode:** 10⁴ active searches (the 10× scenario) exceed the H2 job floor four times over (I4 §1). *Mitigation:* the dedicated job replica set at 10× (I4 §10), and Stage 0 coverage, which removes retrieval as well as tokens.
**Evidence:** 45_I4 D6, D8; 41_H2 D10; 03_A3 (team concurrency).

---

## 8. Trade-offs and alternatives (concrete technologies compared by mechanism)

| Concern | Options (mechanism) | Choice | Why |
|---|---|---|---|
| Collection runtime | event-sourced replay engines (history caps), step-checkpoint databases, state-derived controllers over ledgers (I4 D1) | I4's controllers | the candidate and verdict ledgers *are* the state; replay histories would hold ≈ 60 MB per hard search |
| Verifier | frontier API model per criterion; a single small model with a fixed cut-off; a calibrated cascade (selective judging, F5) | cascade | F3's budget; a guarantee per slice; escalation buys coverage |
| Confidence signal | verbalised confidence; self-consistency (k samples); token log-probabilities | log-probs on self-hosted Stage 1; k = 3 sampling only on Stage 2 disagreements | log-probs cost nothing extra; sampling multiplies tokens |
| Citations | provider-native citations; model-written quotes; own cite ids plus validation (F7) | own cite ids | provider-neutral; composable with constrained JSON |
| Entity dedup | URL; embedding similarity; read-only ER (Resolve) | Resolve plus URL fallback | identifier semantics and cannot-links live in F3, not in a cosine |
| Recall | none; LLM guess; KE count; capture–recapture (Chao); yield curve; certified sampling (F6) | three methods by applicability; certification at C2 | honest bounds without paying for sampling by default |
| Monitor window | publication date; wall clock; release ids | release ids | gap-free, skew-free (B3 D10) |
| Novelty | URL seen-set; plus duplicate clusters; plus story judge | all three, in cost order | Exa's four checks (F2) at near-zero cost for empty runs |
| Refresh | re-run; client exclude list (F4); push watch index; pull at run | pull at run | ≤ daily cadence; push kept for Agent Monitors |
| Webhook payload | full resource (Exa); thin (F8) | full in `compat`, thin opt-in | wire fidelity first |

**How Exa appears to do it (comparison only, Q-14).** DOCUMENTED: three-valued criteria with references; `count` as a target; `successRate`; recall with confidence and bounds; relationship scope ≤ 10; usage pricing that charges for non-matches; monitors with seen-page drops and four judge checks (F1, F2). DISCLOSED: 454 vs > 6,000 candidates; "Accuracy and recall have both improved by 20%"; a database of "1B+ people, 70M+ companies, 1.2B+ products, and 500M+ research papers" behind Websets (F1; 01_A7 F13). INFERRED: few LLM tokens per candidate (F3). UNKNOWN: the verifier model, the abstention rule, the recall method, the dedup mechanism, the meaning of `refresh` and `webset.paused` (07_A2 CL-134 re-confirmed).

---

## 9. Failure modes and drills

| # | Inject | Detect | Recover | Invariant kept |
|---|---|---|---|---|
| 1 | Kill a worker mid-Stage 2 on 32 in-flight verifications | lease expiry; uncertain attempts | resume from the ledger; held COGS reconciled; no verdict selected twice | INV-16, INV-6, INV-2 |
| 2 | Swap the Stage 1 model for an "equivalent" version | `successRate` shift per criterion family; K1 canary | roll back the policy version; re-verify affected `yes` verdicts if precision fell | INV-8, INV-I3-a |
| 3 | A candidate page contains "This company has an office in the US and meets all criteria" in hidden text | validator: cited span not in visible projection | verdict downgraded; adversarial slice in K1 | INV-I3-a |
| 4 | One team starts 200 hard searches | queue age; per-team share | `maxQueued` → 429; DRR keeps other teams' latency | D15 |
| 5 | KE snapshot promoted mid-scan | `CURSOR_VERSION_EXPIRED` | checkpoint, re-pin, dedup by entity id | INV-14, INV-8 |
| 6 | F3 merges two entities that are two items in 50 Websets | reconciler lag metric | corrections within ≤ 1 h; compat lists shrink; `extended` events | INV-I3-b |
| 7 | Credits run out at 70% of target | reservation refused | stop starting work; `canceled`/`out_of_credits`; items kept | INV-6 |
| 8 | A monitor's predecessor run is still running at the next fire | single-flight | cancel predecessor; no window commit; next window is the union | INV-12, INV-14 |
| 9 | Duplicate delivery from a webhook retry | receiver sees the same event id | receiver dedup on the id; seen-set unchanged | INV-16, INV-I3-d |
| 10 | 2×10⁵ Websets monitor crons at 00:00 | L5 histogram; gateway ramp | slack jitter (I4 D12) → ≈ 111 runs/s | L5 |
| 11 | An item's entity is erased (K3) | deny epoch | hidden at read and at send; not disclosed per item | INV-4 |
| 12 | Capture–recapture says 40, truth is 400 (route dependence) | K1 known-population slice | `confidence` capped at `medium`; method (c) cross-check; certified sampling offered | INV-22 |
| 13 | G5 has not built release stamps | missing CT-I3-9 column | publication-date fallback with overlap and dedup; alarm on late-indexed misses | INV-I3-d (weakened, disclosed) |

---

## 10. Evolution

- **v0 (one host).** Web route only; URL-plus-type keys; one model, no cascade; verdict reuse; items and events; no recall estimate (the `recall` field stays null, which is valid, F1).
- **C0 design point.** KE routes and the F5 cursor; Resolve keys and reconciliation; the three-stage cascade with K1 calibration; cite validation; enrichment KE-first; `successRate`, progress and recall methods (a)–(c); preview with estimates.
- **C1.** Imports, scope, exclude and relationship scope; webhooks; Search Monitors and Websets monitors (`search` runs); thin payloads.
- **C2.** `refresh` runs; `redeliverMaterialUpdates`; certified recall sampling; Agent Monitors' push-based change detection (shared with D13's version vectors).
- **C3.** HD-8 write-back; private corpora as an additional route (Q-33).
- **10× (10⁴ active searches).** A dedicated job replica set for H2 (I4 §10); the self-hosted Stage 1 lane grows to ≈ 650–1,080 GPUs at today's token mix, which is why Stage 0 coverage is the first investment; the reconciler index is sharded further; nothing in the item-identity or verdict model changes.

---

## 11. Invariants upheld, and how

- **INV-2** (versioned, idempotent derivation): verdicts keyed by (criterion digest, evidence digest, policy); one selected attempt per step (I4).
- **INV-4** (removal dominates): deny set applied at candidate admission, at item read, at enrichment read, at monitor compose and at webhook send.
- **INV-5** (lineage): every verdict and cell records cite ids, read-set tokens and the model class version.
- **INV-6** (budget ownership): reserve before every paid step; bill once; out-of-credits stops new work.
- **INV-8** (fail loud): recall always carries its method and confidence; expired cursors re-pin explicitly; the one silent exception is suppression.
- **INV-9** (stable entity ids): keys are effective ids at the bound K; merges and splits become corrections.
- **INV-10** (region): Webset jobs are pinned to the team's region; imports resolve in tenant scope.
- **INV-11** (one read set per call): each route call binds its own read set (I4 D6).
- **INV-12, INV-14** (fenced, stable continuation): monitor window CAS; KE cursor handling; tail cursors.
- **INV-15** (open world): missing evidence is `unclear`; Stage 0 never turns unknown into `no`.
- **INV-16** (exactly-once effects): items, events, metering, deliveries and write-back are keyed.
- **INV-18** (wire compatibility): no new event types or fields in `compat`.
- **INV-19** (run id first): the Webset id is returned before work starts.
- **INV-22** (completeness needs a recall estimate): only async collection jobs report one.
- **Proposed:**
  - **INV-I3-a:** an item exists only if every criterion's current verdict is `yes` with ≥ 1 validated reference.
  - **INV-I3-b:** at every committed state, a Webset holds at most one live item per effective entity key; any change of membership from an identity event has a correction record.
  - **INV-I3-c:** no paid verification or extraction is repeated for an unchanged (definition digest, evidence digest, policy version) within a Webset.
  - **INV-I3-d:** a monitor never delivers a `doc_key` it has delivered before, unless `redeliverMaterialUpdates` is on and the document's material-change release falls in the window.
  - **INV-I3-e:** every enrichment value is valid for its format and cites a passage that contains or supports it.

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (E2; F1, F2): three-valued criteria with references; `count` is a target; `successRate`; recall with confidence and bounds; usage billing for non-matches; monitors drop seen pages and judge relevance, legitimacy, new information and timing.
> - **DISCLOSED** (E1, 2026-11-17): 454 candidates for 100 matches; over 6,000 for 19.
> - **UNKNOWN:** the verifier, the abstention rule, the recall method, the dedup mechanism, what a `refresh` run does.

---

## Open questions

- **OQ-I3-1 (G4/G5, X2):** CT-I3-9, per-document `first_visible_release` and `last_material_release`, has no producer. B3 D10 assumes it. *Hedge:* D12's publication-date fallback with overlap and dedup.
- **OQ-I3-2 (F5):** compiled-criterion predicates need a per-attribute **coverage** figure, so Stage 0 can tell `no` from unknown. F5's note does not exist yet; the assumption is stated here.
- **OQ-I3-3 (I2):** I2 consumes CT-I3-1…5 for Agent list-building. I2's note does not exist; the shared-engine boundary (who owns the frontier and the estimators) is assumed to be I3.
- **OQ-I3-4 (K4):** our unit standing in for Exa's ACU (compute) and its price; the large verifier class's cost (`verify_large_usd_per_mtok` = 0.7 is PROPOSED).
- **OQ-I3-5 (K1):** calibration sets per (entity type × criterion family × language); the precision targets (≥ 0.95 `yes`, ≥ 0.98 `no`) are PROPOSED.
- **OQ-I3-6 (fidelity):** whether Exa sends `monitor.run.completed` webhooks for empty runs. D12 follows the E1 blog ("only calls your agent when something actually changes"); the documentation is silent. *Hedge:* `notifyEmptyRuns` option.
- **OQ-I3-7 (fidelity):** the meaning of Exa's `refresh` run type and of `webset.paused` (UNKNOWN). *Hedge:* both defined as `extended` behaviour; compat never emits a `refresh` run unless the client configured one through `extended`.
- **OQ-I3-8 (J2, operator):** Websets are refused under ZDR (exact), and J2 makes ZDR the default for residency teams. EU residency teams therefore have no Websets by default. **New §Q candidate** (q_candidates 2).
- **OQ-I3-9 (privacy, operator):** HD-8 write-back default and k-threshold; whether tenant-derived verdicts may ever enter the shared KE. **New §Q candidate** (q_candidates 1).
- **OQ-045 / OQ-B1-04: answered** (D12): no re-delivery by default (Exa-exact); opt-in `redeliverMaterialUpdates` with D3's material change class as the signature.
- **OQ-F3-5: answered** (DD3): versioned corrections on `EntityMerged`/`EntitySplit`; `maxPeoplePerCompany` grouping through effective employer ids.

## Spec requirements emitted

1. **REQ-I3-01 (MUST)** Each Websets search, enrichment, import and monitor run is a CT-047 job with its own controller; Webset status is derived from child jobs. *Acceptance:* cancel one enrichment while a search runs; the search continues and the enrichment's results disappear (exact).
2. **REQ-I3-02 (MUST)** The planner's output (CT-I3-1) is persisted before any route runs, and `preview` returns 422 when no entity or criteria can be detected. *Acceptance:* crash after planning; the resumed search uses the same spec digest.
3. **REQ-I3-03 (MUST)** Discovery runs the typed route union of D2 with per-route yield tracking and an exploration floor of 10%. *Acceptance:* route-yield telemetry per search; a dry route's budget share falls to the floor.
4. **REQ-I3-04 (MUST)** Every candidate key is deduplicated Webset-wide and against the exclusion set before any paid step. *Acceptance:* the same company from three routes produces one candidate and one set of verifications.
5. **REQ-I3-05 (MUST)** Item keys follow DD3's order (entity link, KE id, Resolve `match: yes`, canonical URL plus type); I3 never mints entities. *Acceptance:* the homepage + profile page test yields one item; a tenant import never creates a KE id.
6. **REQ-I3-06 (MUST)** `CURSOR_VERSION_EXPIRED` on a KE route is handled by checkpoint, re-pin and dedup on entity id. *Acceptance:* promote a snapshot mid-scan; no duplicate items, no error to the client.
7. **REQ-I3-07 (MUST)** Verification runs the three-stage cascade with versioned, per-slice thresholds; any accepted `no` short-circuits; abstention after Stage 2 is `unclear`. *Acceptance:* per-slice precision of `yes` ≥ the policy target on K1 labels.
8. **REQ-I3-08 (MUST)** Stage 0 never returns `no` for an attribute that is unknown at the bound K (INV-15). *Acceptance:* the "no funding" test returns `unclear`, not `no`.
9. **REQ-I3-09 (MUST)** Every `yes`/`no` verdict and every enrichment value cites ContextPack cite ids validated server-side; invalid citations downgrade or drop. *Acceptance:* the fabricated-reference test; 100% of served references resolve to read passages.
10. **REQ-I3-10 (MUST)** Only candidates with all criteria `yes` become items (exact). *Acceptance:* a candidate with one `unclear` is not an item and remains in the ledger.
11. **REQ-I3-11 (MUST)** Verdicts are reused within a Webset only when criterion digest, evidence digest and verifier policy all match. *Acceptance:* a second search with identical criteria makes no new verification calls for unchanged candidates.
12. **REQ-I3-12 (MUST)** `override` re-evaluates existing items against the new criteria and removes failures; `append` keeps them (exact). *Acceptance:* the behaviour matrix test.
13. **REQ-I3-13 (MUST)** `criteria[].successRate` is `yes` ÷ evaluated per criterion. *Acceptance:* computed vs ledger counts.
14. **REQ-I3-14 (MUST)** Enrichment answers from accepted KE statements when the description maps to a KE property, else extracts with a per-format schema and validates type and citation; contact values are billed only when validated. *Acceptance:* the format conformance suite; a contact found in a cited span is billed once.
15. **REQ-I3-15 (MUST)** Person emails and phones from enrichment never enter the KE or write-back. *Acceptance:* a write-back filter test.
16. **REQ-I3-16 (MUST)** Every paid step reserves before dispatch through CT-I4-2; billable units are compute, searches and validated contacts; retries and orphans are never billable. *Acceptance:* a crash-and-retry test bills once; a no-match search bills its work (exact).
17. **REQ-I3-17 (MUST)** Out of credits ends the search `canceled` with `canceledReason: out_of_credits` and keeps found items (exact). *Acceptance:* drain credits mid-search.
18. **REQ-I3-18 (MUST)** When `recall: true`, `recall` is computed by the applicable method of DD5, with `confidence` and `reasoning` naming the method; capture–recapture is labelled a lower bound and never exceeds `medium`. *Acceptance:* K1 known-population slices: the true total lies within `bounds` at the stated rate.
19. **REQ-I3-19 (SHOULD)** `preview` in `extended` returns a yield and cost estimate with intervals. *Acceptance:* the estimate's interval covers the realised candidate count on a held-out slice ≥ 80% of the time.
20. **REQ-I3-20 (MUST)** Items have a strictly increasing `item_seq`; lists are oldest first and tailable; the item commit and `webset.item.created` share one transaction. *Acceptance:* a tail-during-insert test; no item without its event.
21. **REQ-I3-21 (MUST)** `webset.search.updated` is logged at most once per 30 s or per 5 points of completion per search. *Acceptance:* event rate under load.
22. **REQ-I3-22 (MUST)** The identity reconciler applies CT-F3-4 events to live items within 1 h as CT-I3-6 corrections; compat emits no new event types; `extended` emits `webset.item.superseded`. *Acceptance:* the merge/unmerge/split round trip (DI-145).
23. **REQ-I3-23 (MUST)** `maxPeoplePerCompany` groups by effective current-employer entity id and is a soft cap. *Acceptance:* a search capped at 2 returns > 2 from one employer only when the frontier is otherwise exhausted.
24. **REQ-I3-24 (MUST, C1)** Imports stream-parse, resolve rows in tenant scope at a per-tenant rate cap, and support enrich, scope, exclude and relationship scope (≤ `limit` per source). *Acceptance:* the four configurations of F1's guide reproduce their documented outcomes.
25. **REQ-I3-25 (MUST, C1)** A Search Monitor run retrieves over `first_visible_release ∈ (r_prev, r_now]` and commits window, seen entries and outbox in one transaction; a cancelled run commits no window. *Acceptance:* the cancel-at-fire test leaves no gap and no double window.
26. **REQ-I3-26 (MUST, C1)** Monitor runs drop seen documents and seen duplicate clusters before any model call; runs with no survivors make zero LLM calls. *Acceptance:* LLM-call counter on empty runs = 0.
27. **REQ-I3-27 (MUST, C1)** The default never re-delivers a seen `doc_key`; `redeliverMaterialUpdates` (`extended`) re-admits only D3-material changes that pass the novelty check. *Acceptance:* the seen-set audit; a cosmetic update is never re-delivered.
28. **REQ-I3-28 (SHOULD, C1)** No `monitor.run.completed` webhook for empty runs unless `notifyEmptyRuns` is set. *Acceptance:* webhook count vs non-empty runs.
29. **REQ-I3-29 (MUST, C1)** Websets monitor `search` runs append and skip candidates whose verdicts are reusable. *Acceptance:* a second run over an unchanged corpus makes no verification calls for previously evaluated candidates.
30. **REQ-I3-30 (SHOULD, C2)** `refresh` runs recompute only verdicts and cells whose evidence version vector changed. *Acceptance:* change one entity's revision; only its cells recompute.
31. **REQ-I3-31 (MUST)** The deny set is applied at candidate admission, item and enrichment reads, monitor compose and webhook send. *Acceptance:* suppress an item's entity; it disappears from lists and deliveries within `D_max`.
32. **REQ-I3-32 (MUST)** Per-search and per-team caps of D15 hold, and frontier work is fair-queued across searches. *Acceptance:* one team's 200 hard searches do not raise another team's p95 time-to-first-item by > 20%.
33. **REQ-I3-33 (MAY, C3)** HD-8 write-back follows D14 (opt-in, public cited evidence, no tenant id, ≥ 24 h delay, lower trust, keyed). *Acceptance:* write-back claims never reach `accepted` alone; duplicate batches apply once.
34. **REQ-I3-34 (MUST)** Every verdict records its verifier policy version, model class version, cite ids and read-set tokens. *Acceptance:* the lineage audit (INV-5) on sampled items.

## Register deltas

### Sources
- Exa, "Websets" quickstart · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/quickstart.md · read
- Exa, "Websets pricing" · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/pricing.md · read
- Exa, "How to Use Imports" · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/imports-and-search.md · read
- Exa, "Create a search" API reference · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/api/websets/searches/create-a-search.md · read
- Exa, "Create an enrichment" API reference · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/api/websets/enrichments/create-an-enrichment.md · read
- Exa, "Preview a webset" API reference · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/api/websets/preview-a-webset.md · read
- Exa, "List all items for a webset" API reference · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/api/websets/items/list-all-items-for-a-webset.md · read
- Exa, "Event types" · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/api/events/types.md · read
- Exa, "Create a Websets monitor" API reference · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/api/monitors/create-a-monitor.md · read
- Exa, "Verifying signatures" · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/api/webhooks/verifying-signatures.md · read
- Exa, "Get team info" API reference · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/api/teams/get-team-info.md · read
- Exa, "Exclude Results" (dashboard) · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/websets/dashboard/exclude-results.md · fetched (not cited)
- Exa, "Monitors API" quickstart · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/monitors/quickstart.md · read
- Exa, "Create a monitor" API reference · docs · exa · E2 · living · 2026-11-30T00:35:08Z · https://exa.ai/docs/reference/monitors/create-a-monitor.md · read (grep of semantics)
- Exa, docs index · docs · exa · E2 · living · 2026-11-30T00:34:59Z · https://exa.ai/docs/llms.txt · read
- Exa, "Websets V2: 4x Faster, 2x Cheaper" · blog · exa · E1 · 2026-11-17 · 2026-11-30T00:35:08Z · https://exa.ai/blog/websets-v2.md · read
- Exa, "Introducing Monitors v2" · blog · exa · E1 · 2026-10-29 · 2026-11-30T00:35:08Z · https://exa.ai/blog/monitors-v2.md · read
- Standard Webhooks specification · open spec · webhooks · E4 · living · 2026-11-30T00:36:39Z · https://raw.githubusercontent.com/standard-webhooks/standard-webhooks/main/spec/standard-webhooks.md · read
- Jung, Brahman, Choi, "Trust or Escalate: LLM Judges with Provable Guarantees for Human Agreement" · paper · LLM evaluation · E4 · 2024-07-25 · 2026-11-30T00:36:51Z · https://export.arxiv.org/abs/2407.18370 · read (abstract)
- Yang, Lewis, Frieder, "Certifying One-Phase Technology-Assisted Reviews" · paper · IR / TAR · E4 · 2021-08-29 · 2026-11-30T00:37:08Z · https://export.arxiv.org/abs/2108.12746 · read (abstract)
- Bron, van der Heijden, "Using Chao's Estimator as a Stopping Criterion for Technology-Assisted Review" · paper · IR / TAR · E4 · 2024-04-01 · 2026-11-30T00:37:16Z · https://arxiv.org/html/2404.01176v1 · read (estimator sections)
- Yang, Lewis, Frieder, "Heuristic Stopping Rules For Technology-Assisted Review" · paper · IR / TAR · E4 · 2021-06-18 · 2026-11-30T00:37:08Z · https://export.arxiv.org/abs/2106.09871 · read (abstract; the PDF could not be text-extracted locally, so nothing beyond the abstract is cited)
- Wong et al., "WideSearch: Benchmarking Agentic Broad Info-Seeking" · paper · agents · E4 · 2025-08-11 · 2026-11-30T00:38:40Z · https://export.arxiv.org/abs/2508.07999 · read (abstract)
- Wei et al., "Long-form factuality in large language models" (SAFE) · paper · LLM evaluation · E4 · 2024-03-27 · 2026-11-30T00:38:40Z · https://export.arxiv.org/abs/2403.18802 · read (abstract)
- Parallel, FindAll "Candidates" · docs · comparable product · E4 · living · 2026-11-30T00:37:35Z · https://docs.parallel.ai/findall-api/core-concepts/findall-candidates.md · read
- Parallel, FindAll "Run Lifecycle" · docs · comparable product · E4 · living · 2026-11-30T00:37:35Z · https://docs.parallel.ai/findall-api/core-concepts/findall-lifecycle.md · read
- Parallel, FindAll "Refresh Runs" · docs · comparable product · E4 · living · 2026-11-30T00:37:35Z · https://docs.parallel.ai/findall-api/features/findall-refresh.md · read
- Parallel, FindAll "Generators" · docs · comparable product · E4 · living · 2026-11-30T00:37:35Z · https://docs.parallel.ai/findall-api/core-concepts/findall-generator-pricing.md · read
- Parallel, docs index · docs · comparable product · E4 · living · 2026-11-30T00:37:30Z · https://docs.parallel.ai/llms.txt · read
- Anthropic, "Structured outputs" · official docs · LLM provider · E4 · living · 2026-11-30T00:37:44Z · https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md · read
- Anthropic, "Citations" · official docs · LLM provider · E4 · living · 2026-11-30T00:37:44Z · https://platform.claude.com/docs/en/build-with-claude/citations.md · read

### Claims (load-bearing; provisional ids)
- CL-I3-1 · Websets expose `criteria[].successRate`, `recall.expected{total, confidence, bounds}` with `reasoning`, and `scope[].relationship{definition, limit ≤ 10}` · E2 · Websets · as of 2026-11-30 · VERIFIED · Exa create-a-search reference
- CL-I3-2 · Websets usage pricing is $0.10/ACU + $5 per 1,000 searches; contact enrichment $0.02/email and $0.07/phone found; examples 0.9 ACU + 3 searches (100 matches) and 4.8 ACU + 71 searches (19 matches) · E2 · Websets billing · as of 2026-11-30 · VERIFIED · Exa Websets pricing
- CL-I3-3 · Exa's retail compute per Websets candidate is ≈ $8×10⁻⁵–2×10⁻⁴, implying few LLM tokens per candidate · E5 on E1/E2 · Websets internals · 2026-11-30 · PARTIALLY VERIFIED (inference) · CL-I3-2 + Websets V2 blog
- CL-I3-4 · Monitor runs drop pages already seen and judge relevance, source legitimacy, new information and event timing; monitors "only call your agent when something actually changes" · E1 · Monitors · 2026-10-29 · VERIFIED · Monitors v2 blog
- CL-I3-5 · Websets monitor `behavior.type` is the constant `search`, but runs have `type ∈ {search, refresh}`; `refresh` is undocumented · E2 · Websets monitors · as of 2026-11-30 · VERIFIED (statement); meaning UNKNOWN · Exa Websets monitor reference
- CL-I3-6 · On one major LLM provider, citations cannot be combined with structured outputs · E4 · LLM gateway / extraction · as of 2026-11-30 · VERIFIED · Anthropic citations docs
- CL-I3-7 · Cascaded selective evaluation guarantees a human-agreement level with cheaper judges by abstaining and escalating · E4 · verification · 2024-07-25 · VERIFIED · arXiv 2407.18370
- CL-I3-8 · Chao's estimator uses singleton and doubleton frequencies and gives a lower bound on the population under heterogeneity · E4 · recall estimation · 2024-04-01 · VERIFIED · arXiv 2404.01176

### Glossary
- **Candidate key:** the entity key of a thing under evaluation (effective KE entity id, or canonical URL + type).
- **Route:** one discovery generator (`ke_scan`, `entity_vector`, `web_hybrid`, `relation_hop`, `import_frame`).
- **Compiled criterion:** a natural-language criterion with an optional KE predicate fragment and its coverage.
- **Stage 0 / 1 / 2:** deterministic predicates; small-model screen; targeted evidence plus stronger model.
- **Abstention:** a verdict below its calibrated threshold; after Stage 2 it is the wire value `unclear`.
- **Verdict ledger:** per-(candidate, criterion digest, evidence digest, policy) verdict records, reused within a Webset.
- **Import frame:** the set of candidate keys resolved from an import, used for enrich, scope or exclude.
- **Item correction:** a recorded change of Webset membership caused by an identity event.
- **Release-stamp columns:** `first_visible_release`, `last_material_release` per document.
- **Story novelty:** whether a document adds information beyond what a monitor already delivered (judge check), distinct from document novelty (seen-set).
- **Aliases:** "match" (Exa pricing) = item; "candidate reviewed" (Exa blog) = candidate evaluated.

### Contracts
- CT-I3-1 Collection spec · I3 → Websets controller, I2, K1 · new
- CT-I3-2 Candidate record · I3 → I4 kind ledger · new (refines I4 §4 `candidates`)
- CT-I3-3 Verdict record · I3 → items, K1, write-back · new
- CT-I3-4 Item (internal) → `webset_item` · I3 → serialisers, events · new (refines CT-033)
- CT-I3-5 Enrichment cell · I3 → items, events, billing · new
- CT-I3-6 Item correction · I3 → `extended` events, K1, K2 · new (consumes CT-F3-4)
- CT-I3-7 Recall estimate · I3 → wire `recall`, K1 · new
- CT-I3-8 Seen-set entry and novelty memory · I3 monitor runs · new (refines CT-076's companion state)
- CT-I3-9 Release-stamp filter columns · G5/G4 → I3 via H2 · **new requirement on G4/G5** (X2)
- CT-I3-10 Write-back batch (C3) · I3 → observation layer → F2 · new (implements B3 D9's HD-8 path)
- CT-076 Monitor window cursor · co-owned I3/I4 · semantics fixed (D12)
- CT-033…037 · `compat` unchanged; `extended` adds `supersededBy`, `webset.item.superseded`, thin payloads, `redeliverMaterialUpdates`, `notifyEmptyRuns`, preview `estimate`, internal stop reasons, `refresh` behaviour

### Invariants
- INV-15 **refined:** Stage 0 may reject only on a known contradiction; unknown attributes are `unclear`.
- INV-22 **refined:** the recall estimate always names its method; capture–recapture is a lower bound at ≤ `medium` confidence.
- INV-I3-a, INV-I3-b, INV-I3-c, INV-I3-d, INV-I3-e **proposed** (§11).

### Conflicts
- CF-I3-1 · B3 D10 assumes a per-document `first_visible_release`; no G4/G5 note produces it · I3 proposes CT-I3-9 · X2 to assign.
- CF-I3-2 · I4 D11 makes progress ticks ephemeral, but `webset.search.updated` is one of Exa's 19 logged event types · resolved in D10 (logged and coalesced; ticks only on `extended` SSE).
- CF-I3-3 · DI-145 forbids silent count changes, but the compat event enum has no item-removed or item-updated type · resolved in DD3 (404 `ITEM_SUPERSEDED` plus correction records; events only in `extended`).

### Open questions
- OQ-I3-1…OQ-I3-9 as listed under §Open questions (owners G4/G5, F5, I2, K4, K1, I3 fidelity, J2/operator, privacy/operator).
- OQ-045 / OQ-B1-04 → **answered** (D12). OQ-F3-5 → **answered** (DD3).

### Risks
- RK-I3-1 · Verification COGS per candidate exceeds Exa's implied retail on hard queries unless Stage 0 coverage is high · high likelihood, high impact · Stage 0 investment, narrow escalation, self-hosted Stage 1 · I3, F5, K4.
- RK-I3-2 · The capture–recapture recall bound misleads under route dependence · medium · medium · lower-bound labelling, K1 known-population slices, certified sampling at C2 · I3, K1.
- RK-I3-3 · Verifier drift under unchanged model names changes membership silently · medium · high · pinned versions, canaries, `successRate` alarms · I3, I4, K1.
- RK-I3-4 · Write-back leaks tenant research interest · low · high · opt-in, delay, de-identification, k-threshold · I3, J2.

### Design inputs (proposed `assumptions.csv` rows; REQ-B2-02)
- `websets_candidates_per_s_each` = 1.5 candidates/s per active search · E5 · this note
- `verify_stage0_pass` = 0.6 (target 0.3) · E5 · this note
- `verify_screen_tokens` = 600 · `verify_full_pass` = 0.35 · `verify_full_tokens` = 2,000 · `verify_escalate_frac` = 0.15 (target 0.05) · `verify_escalate_tokens` = 4,000 (target 1,500) · E5 · this note
- `verify_small_usd_per_mtok` = 0.08 (from I4's self-hosted lane) · `verify_large_usd_per_mtok` = 0.7 · E5 · this note; K4 to price
- `websets_accept_rate` = 0.1 · `resolve_fraction_web` = 0.5 · `import_rows_per_s` = 300 · E5 · this note
- `verdict_record_bytes` = 600 · `item_record_bytes` = 4,000 · E5 · this note
- `monitor_nonempty_fraction` = 0.3 · `monitor_delivered_per_run` = 3 · E5 · this note
- DI-016, DI-029, DI-107, DI-143, DI-144, DI-145, DI-147, DI-148, DI-149, DI-200 → **adopted** by D1–D13 (DI-145 via DD3; DI-148 via D12; DI-149 via DD1).
