# Part XV — Build ladder, repository and testing strategy

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

**Status: ratified at G2 with Q-43 amendments.** This Part is drafted on `61_X4` (D1–D12) and `62_X5` §3–§4 under Q-26 and Q-42(e). G2 took the defaults for its group I (`Y13` §10; Q-43(e)): I1 Q-15 answered "both" (§XV.7); I2 the live-crawl authorisation (§XV.7); I3 a label budget of ≈ 5,000 labels before MG-S2 (HP-6); I4 Round 3 kept as skeletons until MG-PROD (§XV.1); I5 one repository for spec and code (§XV.4). The decision record for the ladder is Q-43(e) with this Part's stage registry (CT-381) and gate records, and for the stack Q-43(a) with Part XIV's stack register (CT-380); no ADR restates `61_X4` D1–D12 or `60_X3`'s picks. ADR-001…073 are Accepted (Q-43(e), Q-45(d)) and ADR-074 and ADR-075 were accepted at the review gate (Q-44); round 2's ADR-077 (S7's scope and its second-region edge) and ADR-078 (the F6, G2 and I5 hook rows and the fixture-id form) amend this Part and are Accepted at G4 (Q-47(17); ADR-080 item 25). ADR-080 (the G4 ratification, Q-46 and Q-47) amends this Part at REQ-X4-24 (walk (f) as an S7 golden test, reported at MG-S7; item 24) and at REQ-X10-11's round-3 fixture ids. A later change is a new gate version or an ADR (REQ-X4-03) and re-drafts only this Part and Part XIV (§0.3 row 11).

**This Part is the `decompose-spec` handle.** The inputs the decomposer partitions against are data here:
- the stage registry (CT-381, `61_X4`'s CT-X4-1) with its gates (MG-*) and human prerequisites (HP-*), §XV.1;
- each REQ's `stage:` tag and the rule that derives it, §XV.2;
- the hook register (CT-389, CT-X4-9), §XV.3;
- the shared-decision owners, cross-cutting invariants, out-of-scope list and run parameters, §XV.10.

Registered ids used here: CT-381…389 are `61_X4`'s CT-X4-1…9; INV-197…203 are its INV-X4-a…g (§III.14). Tooling named in this Part is the stack of Part XIV (Q-7). Numbers cite worksheet v4 (price book v2, GCP; `H:<id>`, Appendix H; `73_X13`). Mechanisms are PROPOSED (E5) unless labelled otherwise.

## §XV.1 The ladder: stages, gates and prerequisites

**Ten stages on two tracks, one gate per stage** (`61_X4` D1, D11; Verdict 1). Round 1 is the C0 reference build on one host (B1 D16's internal staging of C0, ratified at G1 as Q-38 C1). Round 2 adds the extension tiers at reference scale. Round 3 hardens for scale and is emitted as skeleton tickets until the operator's MG-PROD go/no-go (Q-2).

```
 entry: spec canonical (G4) · Part XIV ruled · HP-1 ref host
 ROUND 1 — C0 reference build (one host, worksheet v0 column)
 ┌────────────────────┐  ┌────────────┐  ┌──────────────────────────┐  ┌──────────────────┐
 │ S0 Search+Contents │─▶│ S1 Entities│─▶│ S2 Synthesis·Answer·deep │─▶│ S3 Agent+Websets │─▶ MG-C0
 │  S0-A…S0-K (11 WPs)│  │  S1-A…F    │  │  S2-A…D                  │  │  S3-A…D          │
 └─────────┬──────────┘  └────────────┘  └──────────────────────────┘  └──────────────────┘
           └─ MG-LIVE (live polite crawl on; HP-3, HP-4) ─▶ S1-B person claims   every gate replays all earlier frames + walks
 ROUND 2 — extension tiers (reference scale)          ROUND 3 — hardening (skeletons until MG-PROD)
 MG-C0 ─▶ S4 C1 ───────────────┐                       MG-C0 + MG-PROD ─▶ S8 scale-out, one region
 MG-C0 ─▶ S5 read region (ref2)┼─▶ S6 C2 ─▶ S7 C3                               │
                               └──────────────────────────────────────────────▶ S9 design-point topology
 (S5 feeds S6 and S7 only for their second-region clauses; otherwise S4 gates C2 and S6 gates C3)
```

```mermaid
flowchart TD
  S0["S0 Search + Contents"] --> S1["S1 Entities"] --> S2["S2 Synthesis, Answer, deep"] --> S3["S3 Agent + Websets"] --> MGC0{{"MG-C0"}}
  S0 -.-> MGLIVE{{"MG-LIVE"}}
  MGLIVE -.->|"person claims (S1-B)"| S1
  MGC0 --> S4["S4 C1 extensions"]
  MGC0 --> S5["S5 read region (ref2)"]
  S4 --> S6["S6 C2 extensions"]
  S5 -.->|"second-region clauses only"| S6
  S6 --> S7["S7 C3 extensions"]
  S5 -.->|"second-region clauses only"| S7
  MGC0 --> S8["S8 scale-out, one region"]
  MGPROD{{"MG-PROD"}} --> S8
  S8 --> S9["S9 design-point topology"]
  S5 --> S9
```

**Edges:** S0→S1→S2→S3→MG-C0; S0→MG-LIVE→S1-B (person claims only, so MG-C0 waits on HP-3 and HP-4 through SC-006); MG-C0→S4; MG-C0→S5; S4→S6→S7; S5→S6 for S6's second-region clauses only (REQ-X2-14's read-region fixtures; second-region pins), never for the rest of C2; S5→S7 for S7's second-region clauses only (REQ-X9-20's us-east4 clause), never for the rest of C3 (`69_X9` D13; ADR-077 item 13); {MG-C0, MG-PROD}→S8; {S8, S5}→S9. Each HP edge is the HP table's "Needed by" cell. The MG-LIVE edges stand as applied (Q-44(e)). There are no cycles, and every C2 or C3 item depends only on its own tier or an earlier one (REQ-B1-59, §I.8). ADR-032 moves one dependency: the deep-lite and deep loops live in serving, so SC-002 (B1's SC-B1-02) depends on the LLM gateway, not the job runtime, and lands in S2.

**The stage registry (CT-381).** Each stage is a DAG node with entry criteria, a pre-registered exit gate, its SC rows, work packages (WPs, suggested ticket groups), golden walks, invariants and prerequisites.

| Stage | Tier | Depends on | Scope (SC rows) | Work packages | Walks (§XIII) | Invariants the harness asserts | Gate |
|---|---|---|---|---|---|---|---|
| **S0** Search + Contents | C0 | entry; HP-1, HP-2; HP-6 and HP-8 (S0-K) | SC-001, 004, 005, 010, 011 | S0-A…S0-K (below) | (a) through Search; (d) part B, the takedown on Search and Contents | INV-1…8, 10…13, 15…18; S0 rows' families INV-20, 21, 24…69, 107…120, 122…126, 146…168, 176…193 minus region-only clauses (S5); K1 meta-invariants INV-169…175; INV-23; INV-194…196 (Part XIV) | MG-S0 |
| **S1** Entities | C0 | S0; MG-LIVE for S1-B's person claims (HP-3, HP-4) | SC-006 | S1-A representation and registries; S1-B claims and vendor ingest (the basis gate: no person claims from `bootstrap:*`); S1-C identity; S1-D truth; S1-E KE serving; S1-F entity surfacing (renderer, CT-378) | (b) to the entity page; (d) part A, the correction | INV-9, INV-14, INV-70…106, with ER and truth schedule independence per ADR-022 | MG-S1 |
| **S2** Synthesis, Answer, deep tiers | C0 | S1; HP-5 (S2-A) | SC-002, 003, 007 | S2-A LLM gateway (provider adapters, budget reserve and settle, cassettes, daily canary prompts); S2-B shared synthesis engine; S2-C deep tiers (`Expand`, `LlmSelect`); S2-D Answer evaluation | (a) and (b) complete | INV-121, 127…129, INV-58 v2 in all three scopes, INV-204 | MG-S2 |
| **S3** Agent + Websets | C0 | S2 | SC-008, 009 | S3-A durable job runtime (citation index CT-376); S3-B Agent runs, every C0 effort; S3-C Websets core; S3-D agentic evaluation (comparison adapter wired, run only under HP-7) | (c); (d) complete; (e1) single-region migration rehearsal | INV-19, 22, 130…139, 141, 142 (INV-140 is merged into INV-58); INV-14 on job and Webset cursors | MG-C0 |
| **S4** C1 extensions | C1 | MG-C0 | SC-012…022 · SC-039 (`/context` half; ADR-076 item 8) | Monitors; signed webhooks; Websets imports; Dynamic Highlights; Find Similar; Places; code context (the recipe, and the deprecated `POST /context` façade over it, ADR-076 item 8); ZDR; MCP; SDKs; Agent `follow`, `moderation`, `context`; owner push intake | — | INV-136, INV-143…145 | MG-S4 |
| **S5** read region (ref2) | H | MG-C0; HP-10 | — (SC-025 withdrawn, Q-43(c)) | replication stream and replicated cut; team-affinity routing with request-level failover (ADR-074); the removal quorum at small size with the `D_max` proof; region state and FROZEN mode; read-region live-fetch shards | (e2) | region clauses deferred from S0 | MG-S5 |
| **S6** C2 extensions | C2 | S4 (S5 only for its second-region clauses) | SC-023, 024, 026…030, 037, 038 | Snapshot (the version index public; second-region pins after S5); Batch; Connect; live-feed view; release pinning (pin pool); `numResults` > 100; MCP OAuth; `custom` schema; Agent Monitors; `effort: max`; the C2-scoped REQs outside those surfaces: REQ-X2-73 (opt-in evaluation logs), REQ-K3-32 (deletion-list ingest), REQ-H5-13, REQ-I3-30, REQ-I4-33, and the triggered REQ-G1-22 and REQ-I5-26 (§0.2 "What is ticketed") | — | the C2 rows | MG-S6 |
| **S7** C3 extensions | C3 | S6 (S5 only for its second-region clauses) | SC-031…034, 036 (SC-035 superseded by SC-037, Q-38 B5, §I.8; no ticket). SC-031 is specified at full depth (REQ-X9-01…27, `69_X9` §1; ADR-077) and depends on SC-006, SC-008 and SC-019; SC-034 is thin (REQ-X9-28, -29, per-endpoint conformance) | S7-A corpus and document intake (CT-X9-1, batch ingest as a CT-047 job); S7-B the corpus serving pool and per-corpus publication, one pool node per region at reference scale (`ref`, `ref2`; pool replicas, multi-shard corpora and dedicated placement are configured off until S8, §XV.3 row X9); S7-C rank fusion with reserved slots; S7-D deletion (the tenant tombstone log, `tenant_corpus` on CT-071) and keys (per-corpus DEKs, optional CMEK); S7-E KE tenant scope (tenant partitions, overlay reads); S7-F the OpenAI-compatible façades; S7-G the job surfaces, `corpora` on Agent runs, Websets and Search Monitors as §XI.3.1's contract table states (O6-decomposability-4); plus the HIPAA-like profile; HD-8 write-back; `product` entities on the KE warm tier (Q-39(d)) | (f) the tenant-corpus walk (§XIII.9; ADR-080 item 24) | the C3 rows, including `69_X9`'s INV-X9-a…c | MG-S7 |
| **S8** scale-out, one region | H | MG-C0, MG-PROD | no new surface | cashes in every §XV.3 hook marked S8: vbuckets across nodes; multi-shard, multi-replica tiers with hedging and ARS; object-store segments; the streaming executor; the doorbell broker; S = 64 shards; isolated GPU pools with lending; sharded job store; stateless gateway nodes; KE partition servers; IVF + codes with the T2 floor of 0.90 binding | — | every hook scenario, now on real nodes | MG-S8 |
| **S9** design-point topology | H | S8, S5 | no new surface | 45 shards (T0 15, T1 9, T2 21) × 5 replicas = `H:index_nodes_all` = 225 index nodes, 2 regions, three GPU failure domains, the drill programme, the commitment portfolio | — | all | MG-S9 |

**S0's work packages** (`61_X4` stage card S0; key CTs in §III.15). S0-A owns every shared decision (§XV.10).

| WP | Scope | Acceptance class |
|---|---|---|
| S0-A Foundations | repo skeleton (§XV.4); `contracts/` and generated bindings; ids and hashes (`url_key`, `doc_key`, `artifact_key`, SHA-256 over the decoded body); sans-I/O runtime interfaces; DST harness core; fixture-web generator v1; CI tiers; `sim` and `dev` profiles; the lints (ownership, glossary, stage tags, tier order, `capacity.py --check`, REQ-X6-11's no-proprietary-API dependency lint); `adapters/` with each adapter's fake and conformance suite (REQ-X3-04) | deterministic |
| S0-B Shell minimal (§XI.1, §XI.2) | gateway edge order; admission; request id; error registry; metering events; response profiles; the key lifecycle `active → exposed → revoked → deleted` tested on the virtual clock (Q-39(b)); `TenantContext`; the single-holder lease API (CT-379) | deterministic |
| S0-C Control, removal, telemetry (§XII.3, §XII.2) | removal service v0; intake records; basis policy; egress register; dataset-terms registry; coordination in one- or three-voter local mode with fencing; telemetry libraries | deterministic |
| S0-D Observation layer (§VI.1) | P-OBS; content heads; table cuts; retention roots; version index; the bootstrap importer; the GC-2 sampler | deterministic |
| S0-E Dataflow (§VI.2, §VI.4, §VI.5) | registry and in-process planner; doorbells as a version-log poll; FC-1 local feed; migration skeleton; copy-class registry; synchronous purge; the canary purge in CI | deterministic |
| S0-F Acquisition (Part IV) | frontier on the embedded KV; scheduler v0; politeness (robots per ADR-003; r₀ = 1/s, one outstanding; the 429/503 reflex); one fetch cell with all 4,096 vbuckets at epoch 1 and a separate gateway with the full SSRF guard; render (one node); live fetch — all against the fixture web | deterministic |
| S0-G Processing (Part V) | rule-core extraction; metadata; exact and Simhash dedup in RAM; static quantile tiers; the selection verdict | deterministic + one X-class gate |
| S0-H Model plane and embeddings (§VI.3, §VIII.2) | one GPU co-hosting query encode, light and heavy rerank, highlights and embedding; registry, model sets, certificates; the class register; the embedding bake-off on the closed corpus | deterministic + an M-class report |
| S0-I Index and publication (§VIII.1, §VIII.3–§VIII.5) | one lexical tier in RAM; flat exact int8 vector scan; filter view; manifest, registry, fenced CAS, Δ, checker, self-test, directory; one replica, one shard per tier | deterministic |
| S0-J Serving (Part IX) | S0 routing rules and CPU encoder; executor, read-set binding, deadlines, `PARTIAL_RESULTS`, the result cache; RRF k = 60 over lexical and dense; light 50 → heavy 15; hydration, highlights, the usage gate; the Search and Contents APIs | deterministic + P-class gates |
| S0-K Evaluation and operations (§XII.1, §XII.2, §XII.4) | K1 harness v0 over GC-2 as the closed corpus; online aggregates; SLO registry; dossier; freshness and suppression canaries; the class-A restore test in CI; the price book and COGS attribution; the load-test kit | mixed |

**Milestone gates.** Twelve gates: MG-LIVE, MG-S0, MG-S1, MG-S2, MG-C0, MG-S4, MG-S5, MG-S6, MG-S7, MG-PROD, MG-S8, MG-S9. They become `GATE-G<k>` markers. This section is their record: thresholds are fixed here before the stage starts and are changed only by a new gate version with an ADR (REQ-X4-03). Every gate also applies the ratchet (REQ-X4-05, §XV.8).

**MG-S0 thresholds** (pre-registered; `61_X4` §5.10). Latencies are server-side, gateway ingress to last byte (REQ-A4-10), salted, on the `ref` profile.
1. `compat` conformance for Search (`lite`, `auto`) and Contents is 100% (§I.7).
2. Walk (a) through Search on GC-1 with a fixture canary: CT-156 stamps at every hop; L1i ≤ `H:slo_l1_p50_s` = 300 s p50 and ≤ `H:slo_l1_p99_s` = 1,800 s p99 (crawl → retrievable), wall-clock mode.
3. Walk (d), the takedown: RM1 p99 ≤ 15 min at the Search and Contents enforcement points (§III.10), with the suppression canary passing at each.
4. Load at `H:ext_req_per_s` = 5 req/s mean and `H:ext_peak` = 15 req/s peak (v0, external requests), with the v0 mix: `lite` p50 ≤ `H:slo_lite_p50` = 200 ms and p99 ≤ `H:slo_lite_p99` = 600 ms; `auto` p50 ≤ `H:slo_auto_p50` = 1,000 ms and p99 ≤ `H:slo_auto_p99` = 2,500 ms; Contents cached (≤ 10 URLs) p50 ≤ `H:slo_contents_p50` = 150 ms and p99 ≤ `H:slo_contents_p99` = 600 ms.
5. DST: ≥ 10⁵ seed-runs over S0's scenario families with zero invariant violations, and the inventory covering S0's invariants.
6. The determinism canary is empty; census violations are zero on the GC-0, GC-1 and GC-2 frames.
7. The class-A restore test and the canary purge pass.
8. The first gate record exists as the baseline (monitors with CIs, tripwire baselines), with the K1 priority-1 reports that need only S0 (hybrid gain per query class; reranker input; the embedding bake-off).
9. Every metered unit on the load-test day is attributed (INV-189).
10. REQ-X8-1's contract-fidelity checks have run against the recorded documentation, and against the live reference API only with the reference provider's written permission (read-only within $1; ADR-081 item 2), with a dated check log, and every contradicted default has an ADR amendment.

**MG-C0 thresholds** (the reference build is accepted).
- MG-S0 items 1 and 4–9, re-run with the ratchet, and item 10 (REQ-X8-1's checks at this C-stage sign-off).
- Walks (a)–(d) complete, and (e1).
- Answer p50 ≤ `H:slo_answer_p50` = 2,000 ms and p99 ≤ `H:slo_answer_p99` = 6,000 ms, with time to first token ≤ 1.2 s p50 (PROPOSED, `61_X4` §5.10), reported with provider latency separated.
- Deep-lite p50 ≤ `H:slo_deeplite_p50` = 4,000 ms and deep p50 ≤ `H:slo_deep_p50` = 10,000 ms, with `PARTIAL_RESULTS` at the deadline.
- Job invariants INV-138, 139 and 142 hold under DST; agentic reports exist for every effort (§XII.1).
- Every SC row in SC-001…011 is delivered; C0 REQ coverage is 100% under §0.2's "What is ticketed" rule: each MUST maps to a merged ticket or to a deferral with an ADR, each SHOULD to a merged ticket or a DEFERRALS entry with a reason, and each MAY or triggered REQ as that rule states; the harness inventory equals every invariant owned by C0 surfaces.

**MG-LIVE** (enables the live polite crawl): the politeness conformance suite, a tested host and global kill switch, the egress-register lint, and HP-3 and HP-4 (REQ-X4-21, §XV.7).

**MG-PROD** records the operator's go/no-go for Round 3, the target scenario (a "mid" scale, or the worksheet's prior column at 10⁹ served) and the budget (HP-11). It also records S8's entry criterion REQ-X6-09: the `CrawlStateStore` conformance report on TiKV and Bigtable with the measured conditional-write factor (§XIV.5).

**MG-S1 thresholds** (pre-registered; each value is cited from its owning section, not restated).
1. Walk (b) to the entity page and walk (d) part A, the correction, pass on GC-4 (§XIII.2, §XIII.4).
2. The KE release gates of §VII.6 pass on GC-4's F6 known-positive suites at their recorded bounds (REQ-F6-18, REQ-F6-26, REQ-F6-27).
3. KE query latency per plan class meets REQ-F5-34's targets (§VII.5) at the v0 load on `ref`.
4. DST: ≥ 10⁵ seed-runs over the ER and truth families with zero violations, asserting ADR-022's three scoped clauses (§XV.6 item 1).
5. The inventory covers INV-9, INV-14 and INV-70…106; MG-S0 items 1 and 4–9 re-run with the ratchet.

**MG-S2 thresholds** (pre-registered).
1. Walks (a) and (b) complete through Answer.
2. MG-C0's Answer, deep-lite and deep latency values (below) at the v0 load on `ref`, with provider latency reported separately.
3. REQ-I1-27's Answer and synthesis slices (statement citation recall and precision) are recorded as the baseline the ratchet then guards.
4. At least HP-6's ≈ 5,000 labels (G2 item I3) exist for the slices this gate reads.
5. The inventory covers INV-121, 127…129, INV-58 v2 and INV-204; MG-S0 items 1 and 4–9 re-run with the ratchet.

**Other stage gates** (MG-S4…S9) use the MG-S0 template with the stage's own scope (its SC rows' conformance, its walks, its DST families and inventory, its evaluation slices) plus the ratchet. MG-S4, MG-S6 and MG-S7 are C-stage sign-offs and also re-run MG-S0 item 10 (REQ-X8-1). MG-S7's SC-row conformance includes SC-031's acceptance set (REQ-X9-01…27 and every later fold-back REQ homed in §XI.3.2, among them the job and monitor `corpora` behaviours of S7-G; with the cross-tenant canary audit as a release gate, REQ-X9-10) and SC-034's per-endpoint conformance suites (REQ-X9-28, -29). MG-S9's acceptance is topology-complete at a sampled scale, the quarterly game day passed, and the worksheet's lines (v4 at this writing) reproduced by measurement where measurable. Each gate's numeric thresholds are recorded here before its stage's first ticket; until they are, §XV.10 item 4 applies.

**Human prerequisites** (become `HUMAN-H<k>`; owner: the operator).

| HP | Prerequisite | Needed by |
|---|---|---|
| HP-1 | the `ref` host with one small GPU, object storage, CI runners and one GPU runner | S0 |
| HP-2 | the open-crawl terms entry in CT-370 | S0-D |
| HP-3 | the crawler identity: token, public identity and opt-out page, monitored abuse contact, published ranges with reverse DNS | MG-LIVE |
| HP-4 | an approved seed list of ≤ 10⁴ hosts, and operator-owned canary hosts | MG-LIVE |
| HP-5 | LLM provider accounts and a spend cap | S2-A |
| HP-6 | label capacity for v0 census slices and the first judge calibration (ADR-063) | S0-K onward |
| HP-7 | the operator's grant and the reference provider's written permission for the comparison adapter (optional; ADR-062; ADR-081 item 2) | S3-D |
| HP-8 | benchmark terms checks | S0-K |
| HP-9 | a real vendor dataset (optional; synthetic by default) | S1-B |
| HP-10 | a second host in another region, plus a small witness VM in a third region for the removal quorum's witness voter (REQ-K2-22) | S5 |
| HP-11 | infrastructure budget and approval for Round 3 | MG-PROD |

**Round 3 skeletons** (`61_X4` D11). S8 and S9 tickets carry their scope line, spec sections, REQ coverage and the hook-register rows they cash in. Their bodies are written in `mode=extend` from the then-current code after MG-PROD. Writing them as full tickets now would fix contracts against an unknown target scale and pre-answer a business gate; omitting them would break Q-2.

- **REQ-X4-01 (MUST)** `stage: spec` Part XV carries the stage registry (CT-X4-1) for S0–S9 with the gates MG-* and the prerequisites HP-*. *Acceptance:* a lint confirms the DAG is acyclic, C0 stages precede every extension (REQ-B1-59), every non-NG SC row maps to exactly one stage, and NG rows map to none. *(source: `61_X4`; registered as CT-381)*
   - *Amended (O4 review, Appendix E):* the lint has a third class, withdrawn or superseded SC rows (SC-025; SC-035, superseded by SC-037), which map to no stage; and it reads HP and gate predecessors (the MG-LIVE → S1-B edge) as edges.
   - *Amended by O6-decomposability-8 (ADR-076 item 8):* the lint has a fourth class, split SC rows, whose in-scope half maps to exactly one stage and whose non-goal half maps to none: SC-039's `/context` half → S4 (C1), its `/research/*` half → none. If §I.8 gives a half its own id, the lint reads that id as an ordinary row instead.
- **REQ-X4-03 (MUST)** `stage: spec` Every milestone gate's criteria and thresholds are recorded in Part XV before its stage starts, and are never edited. A change is a new gate version with an ADR. *Acceptance:* the gate registry's `pre_registered_at` precedes the stage's first ticket; any edit diff fails the lint. *(source: `61_X4`)*
- **REQ-X4-04 (MUST)** `stage: spec` — it orders the ticket manifest, not the system. C0 is built in the order S0 → S1 → S2 → S3 (B1 D16; Q-38 C1), with SC-B1-02 in S2 (ADR-032). *Acceptance:* the manifest's chain order matches; SC-002's tickets depend on the LLM-gateway ticket, not the job runtime. *(source: `61_X4`; ADR-032)*
   - *Id note:* SC-B1-02 is §I.8's SC-002.
- **REQ-X4-05 (MUST)** `stage: S0` Every stage gate replays all earlier stages' frozen frames and golden walks, and passes only if no earlier gated or tripwire slice is below its recorded bound (INV-X4-e). *Acceptance:* each gate readout lists the earlier frames replayed and their bounds. *(source: `61_X4`; INV-X4-e registered as INV-201)*
- **REQ-X4-32 (MUST)** `stage: spec` — it constrains the ticket manifest and its validator. S8 and S9 tickets are skeletons until MG-PROD records the operator's go/no-go, target scenario and budget. Each skeleton cites the hook-register rows it cashes in. *Acceptance:* the validator refuses a run line on an S8 or S9 skeleton; each skeleton lists its hooks. *(source: `61_X4`)*
- **REQ-X4-36 (MUST)** `stage: spec` — it constrains the stage registry. Every C2 or C3 item that needs a plane capability names the stage that builds it (S5 for the read region and the removal quorum; S6 for the version index made public and the pin pool). *Acceptance:* the stage registry's dependency check passes for SC-023…038. *(source: `61_X4`)* *Amended by ADR-074*
   - *Amended (O4 review, Appendix E):* the dependency check reads clause-level edges: S6 depends on S4, and only S6's second-region clauses (REQ-X2-14's read-region fixtures; second-region pins) also depend on S5.

## §XV.2 Core and extension tiers, and the REQ stage-tag rule

**Tiers** (`61_X4` §5.3). Core C0 = S0–S3. Extensions: C1 = S4; C2 = S6; C3 = S7 (SC-025 is withdrawn, Q-43(c)). Hardening H = S5, S8 and S9, which carry no new product surface: S5 is the read region at reference scale and runs in Round 2 (§XV.1), and S8 and S9 are Round 3. The non-goals SC-039 (its `/research/*` half) and SC-040…043 get no tickets (REQ-B1-59, §I.8); the 410 behaviour of removed endpoints belongs to SC-010's conventions (CT-055). SC-039's `/context` half is a C1 surface, served deprecated-compatible at S4 (ADR-076 item 8).

**The default stage of a REQ** (applied by `docs/spec_src/_plan/req-allocation.csv`'s `stage_default` column; summarised in §0.1.4).

| Owner rows | Default stage |
|---|---|
| ledger rows C1–C6, D1–D3, E1–E5, G1–G5, H1–H5 (except `Expand`, `LlmSelect`, `ContextPack`), J1, J2, K1–K4 | S0 |
| F1–F6; the entity renderer (G5, CT-378); entity joins (H5) | S1 |
| I1; the I4 LLM gateway; H2 `Expand`; H4 `LlmSelect`; H5 `ContextPack` | S2 |
| I2, I3, the I4 runtime | S3 |
| any REQ scoped to tier C1; I5 | S4 |
| any REQ about a second region or the removal quorum | S5 (functional); S9 (at scale) |
| any REQ scoped to tier C2 | S6 |
| any REQ scoped to tier C3 | S7 |
| any REQ about a mechanism that exists only with N > 1 nodes, shards, replicas or pools (hedging, ARS, brokers, lending, partition servers) | S8; its simulation test is due at the owner's functional stage (§XV.3) |
| a REQ that constrains documents or the research programme | `spec` (not ticketed) |

A REQ that departs from its default states the stage and the reason after the tag (§0.1.4). A tag may also split one REQ by clause, for example `stage: S0 (Answer clause at S2)`: the main stage takes the REQ and the named clause is a second ticket at its own stage. The parenthesis names a stage, never a predecessor: "after Sk" is not a form, because a predecessor is an edge of §XV.1 (S5 → S7 already carries the second-region dependency), and "v0" inside a clause means the owner's functional stage, not S0 (O6-decomposability-7).

**Two obligations per `S8 (simulation at Sk)` tag** (§0.1.4; `61_X4` D3, option (c)). Such a REQ is two tickets: at Sk, the configured-off path and its CT-384 `SimScenario` (the scenario passes nightly at N ≥ 2 and the flag defaults off); at S8, the skeleton that turns it on (real-run parity with that scenario). Each S8 skeleton cites its Sk ticket and scenario.

**Stage aliases** (`61_X4` §5.4; `62_X5` §4). Several plane notes used local stage labels; the notes stay frozen, and these aliases are normative. The glossary carries them (Appendix D §D.3).

| Label in a source note | Meaning | Stage |
|---|---|---|
| "v0", "X4 S0" (`23_D3`, `21_D1`, `39_G5`, `41_H2`, `50_J1`, `51_J2`, `54_K3`, `26_E3`, `40_H1`) | one host, v0 column | S0 (or the owner's functional stage) |
| "X4 S1 'entities'" (`29_F1`…`33_F5`) | B1 D16's S1 | S1 |
| "S2 (X4 stage: synthesis + Answer)" (`46_I1`) | B1 D16's S2 | S2 |
| "X4 S3" (`45_I4`, `47_I2`) | B1 D16's S3 | S3 |
| "S1 (one region, multi-node)" (`41_H2`, `45_I4`, `47_I2`); "S1 (10⁹ served)" (`15_C1`, `16_C2`); "S-scale-out" (`39_G5`); "Mid" (`18_C4`, `19_C5`, `20_C6`); "prior (10⁹)" (`26_E3`, `36_G2`, `37_G3`, `38_G4`); "C0 at scale" (`24_E1`, `25_E2`, `27_E4`, `28_E5`); "C0 build (one region)" (`50_J1`) | scale-out, one region | **S8** |
| "C0 design point", "Design point" | full topology | **S9** (regions: S5 functional) |
| `60_X3`'s local ladder | see §XV.11 | §XV.11 |

`47_I2` §10 and `48_I3` §10 put the high, xhigh and ultra efforts and the KE routes "after v0"; those labels were about scale. The surfaces are C0 (B1's SC-B1-08 and SC-B1-09, §I.8's SC-008 and SC-009), so S3 ships them on one host (CF-X4-4).

- **REQ-X4-02 (MUST)** `stage: spec` Every normative REQ carries a `stage:` tag, derived by §5.3's [§XV.2] default rule unless the REQ states an override with a reason. *Acceptance:* the stage-tag lint finds no untagged REQ and no scale-mechanism REQ tagged S1–S3 without an override. *(source: `61_X4`; `check_spec.py` stage check)*
   - *Amended (O4 review, Appendix E):* the acceptance widens to: no scale-mechanism REQ and no acceptance at design-point load tagged S0–S3 without an override; every definition's tag equals its item-12 row; and every component an acceptance names is built at or before the REQ's stage (or in a clause split), read from this section's owner table and §XV.1.
- **REQ-X4-35 (MUST)** `stage: spec` The glossary carries §5.4's [§XV.2] stage aliases, and the homonym lint (REQ-X2-75) treats a bare "S1"…"S9" in normative text as the X4 stage. *Acceptance:* a fixture REQ using "S1" to mean multi-node fails the lint. *(source: `61_X4`; REQ-X2-75 in §0.1.9; Appendix D §D.3)*

## §XV.3 Production-hardening hooks

**A hook is real only if it runs** (`61_X4` D3; Q-2; §0.1.5). A production-hardening hook has three parts: a contract that is already the design-point one at S0; a configured-off implementation path that v0 leaves disabled; and a deterministic-simulation scenario that runs the off path at N ≥ 2 at least nightly ("two of everything in simulation"). Sharding, replicas, fencing epochs, leases, regions and quorums are exercised in-process from S0, although the reference host runs N = 1. The stage that turns the hook on in production cashes it in. INV-199 (every hook runs) is enforced by the register lint. The configured-off path is written at the owner's functional stage, not after MG-PROD: §0.1.4's two-obligation rule makes it a ticket of its own (§XV.2).

**The hook register (CT-389).** Each plane section's item 12 cites its row here. Scenarios are CT-384 `SimScenario` entries (§XV.5).

| Subsystem | Day-one hook (contract unchanged) | Configured off at v0 | Simulation proof (N ≥ 2) | Cashed in |
|---|---|---|---|---|
| C1 frontier (§IV.1) | CT-077…081; 4,096-vbucket key space in ids; exact seen-test with named rejections | multi-node registry; push intake; bootstrap priors | two cells on disjoint vbucket ranges plus a hand-off; no silent URL loss (INV-26) | S4 (push), S8, S9 |
| C2 scheduling (§IV.2) | `crawl_class`, `lane_hint`, budget ledger, `miss_reason` | D4 estimator; demand feed; LR1 | budget conservation with floors across classes (INV-28) | S8, S9 |
| C3 politeness (§IV.3) | `HostPolicy`, `Verdict`, group-budget lease API (one holder) | AIMD; group service; read-region sub-budgets | two cells contend for a shared-hosting group under fenced leases (INV-165) | S8, S5 |
| C4 fetch (§IV.4) | permits with generation `g`; epoch check at the gateway; fetch-attempt log | coordinator; resolver tier; IP-budget service | a zombie cell after reassignment is rejected by epoch (INV-31, K2-6 pattern) | S8, S9 |
| C5 render (§IV.5) | grant and outcome; Λ_render; fail-closed network | posteriors; zonal cache; interactive pool | render-budget exhaustion; the coupled 429 decrease (REQ-X2-07) | S8 |
| C6 live fetch (§IV.6) | flight key; head-admission record; SSRF guard per hop | flight shards; second-region shards; DRR | coalescing within a region and never across two simulated regions (REQ-B1-19) | S5, S8 |
| D1–D3 (Part V) | versioned extractor, metadata and selection definitions; `SelectionVerdict`; tier exclusivity | layout router; template profiles; streaming selection; TrustRank | two concurrent cuts never double-tier a document (INV-17); determinism canary | S8, S9 |
| E1 storage (§VI.1) | P-OBS order; catalogue-fenced commit API; retention roots | S = 64; group commit; lifecycle tiering | S = 2 shards with a zombie writer, fenced (INV-12) | S8 |
| E2 dataflow (§VI.2) | `artifact_key`; binding condition; CT-134…140 | streaming executor; per-shard authority; impact-plan approvals | replay with duplicates, reordering, missing partitions and worker loss gives the same state (REQ-A6-13) | S8 |
| E3 model plane (§VI.3) | CT-016 envelope; model sets; certificates; class register | isolated pools; lending; reserved GPU blocks (DWS calendar mode) | two pools with lending; `repair` ≥ 10% protected (REQ-X2-42) | S8, S9 |
| E4 propagation (§VI.4) | doorbells, keyed feed, apply-if-newer, `RESYNC_REQUIRED` | broker; leased queues; pressure wiring; replication stream | doorbell loss; consumer restart beyond retention gives RESYNC (INV-61, 62) | S8, S5 |
| E5 migration and removal (§VI.5) | migration record states; copy-class registry; PurgeLog | staged gates; tiered bake; batched purge | crash at each migration state; Rule T at 2 and 3 replicas (REQ-X2-31) | S3 (e1), S5 (e2), S8 |
| F1–F5 KE (Part VII) | KQ IR v1; three-valued semantics; `K = (ts, D)`; keyset cursor; bitemporal tables | partition servers; alias and geo services; base + delta; replication | two partitions with their own watermarks; `t_safe` = min over partitions (ADR-028); ER and truth schedule independence (ADR-022) | S8, S9; warm tier S7 |
| F6 knowledge quality (§VII.6) | CT-213 gate-definition registry (CT-F6-3); CT-211 immutable labels keyed `(unit, item_digest, rubric@v)` with the hash `fit`/`eval` partition (REQ-F6-10, -11); stored inclusion probabilities (REQ-F6-06); a gate-record id on every F1–F5 activation CAS (REQ-F6-28); frozen-cut replay (REQ-F6-26) | judge strata and PPI rectifiers as live estimator inputs, off until the LLM gateway exists at S2 (the S1 obligations of REQ-F6-14 and -15 are refusals, on from S1; REQ-F6-24's `audit` fetches are a plain S1 MUST and are not an off path, O6-decomposability-9) | two release candidates (an F3 policy and an F4 `trust@v`) gated concurrently on one GC-4 frozen cut with planted defect rates: each activation CAS succeeds only with PASS or an unexpired waiver; the planted regression (Δprecision lower bound < −0.5 point) is refused; a no-op re-run gives an empty diff; no `eval` unit appears in a `fit` export | S1 (gates at v0 scale), S2 (judge strata once the LLM gateway exists), S8, S9 |
| G1 lexical (§VIII.1) | statistics as weights travelling with the query (REQ-X2-25) | T2 paging; prefixes; daily statistics | two shards with a `stats_gen` mismatch give `BAD_QUERY` | S8 |
| G2 embeddings (§VIII.2) | CT-305 `EmbeddingSpace` digest in every `artifact_key`; CT-308 `EquivalenceCertificate` checked at E3 admission and at publication; CT-309 `QueryEncoderConfig` paired with one space; a manifest names one `space_id` (FS-20 refusal) | the quantizer ladder beyond fp16/int8 (binary codes, NVMe int8 rescoring); a second certified runtime per space; the dual-write migration path | two spaces and two runtimes on synthetic vectors: an uncertified `(space, runtime)` pair fails closed; a manifest pairing space B's query encoder with space A's vectors is refused at publication; a backfill killed and resumed writes each `artifact_key` once | S3 (e1 rehearsal), S5 (e2), S8 |
| G3 vector (§VIII.3) | shard RPC CT-312; codebook closure; `AnnRecallReport` (R_idx = 1.0 at exact scan) | IVF + codes; filtered IVF; compaction | IVF on synthetic vectors at two shards; the 0.90 floor alarm path (Q-39(c)) | S8 |
| G4 filters (§VIII.4) | canonical `FilterSpec`; host-ordered ordinals; exact or bounded counts | inline tags with filtered IVF | property tests for count soundness (INV-158) | S8 |
| G5 publication (§VIII.5) | manifest; registry; fenced CAS; Δ; checker; self-test; directory | multi-replica; object-store segments; pins; second-region replication | three replicas with `h_min` binding; a zombie publisher (K2-6); a lost CAS response | S5, S6, S8 |
| H1 routing (§IX.1) | `RouterRelease` artifact behind its gate | multilingual exemplars; filter statistics per tier | routing determinism (INV-107) | S9 |
| H2 runtime (§IX.2) | `ExecContext`; read-set binding; deadlines; `PARTIAL_RESULTS`; spans | scatter; hedging; ARS; execution-unit limiter | ≈ 39 shard RPCs (`H:fanout_per_exec` = 38.7, design point) with tail injection; hedge budget (INV-113); partial results | S8 |
| H3–H5 (§IX.3–§IX.5) | fusion, rerank and hydration contracts | weighted RRF; features; the L pool | property test on eligibility and collapse ordering (REQ-X2-49) | S9 |
| I1 (§X.1) | engine and verifier contracts | `pro` and `research` judges; constrained decoding | cassette replay gives a deterministic verifier and citation assembly | S9 |
| I2, I3 (§X.2, §X.3) | ledgers; stop reasons; events; verdict model | self-hosted verification pools; recall certification | controller determinism under fake tools (INV-142) | S8, S6 |
| I4 runtime (§X.4) | CT-047; step protocol; two ledgers; cancel fence | sharded job store; broker; per-region stores | worker crash mid-step; cancel with ≥ 30 in flight; billing by commit order (INV-138) | S8, S9 |
| I5 code context (§X.5) | CT-280 `PackageCatalogue@gen` as a release component bound to `R`; CT-278 `code_facets` keyed `H(def@v, content_key, catalogue_cut)`; CT-281 `CodeIntent`; H-PKG checks | release-triggered recrawl (CT-283 → CT-086; v0 polls daily) and lane `LC1`; rules R2, R4, R5, R7 (v0 runs R1, R3, R6). The C2 example index is not an off path: it is the triggered REQ-I5-26 (S6, §0.2) | two serving nodes load the catalogue components of two consecutive releases: a request bound to `R` reads exactly `R`'s catalogue cut on either node; a facet replay at the same cut is byte-identical (INV-2), and a later release never rewrites an attribution; a registry-adapter outage ages the watermark to `CATALOGUE_STALE` (I5-FD-1) | S4, S8 |
| J1 (§XI.1) | lease API (single holder) | stateless nodes; limiter shards; real leases | three gateway nodes with leases; overshoot bound (INV-146) | S8, S5 |
| J2 (§XI.2) | key lifecycle including `exposed`; content-class field; OpenAPI source | directory replication; organisations and SSO | `exposed` clamp, then revocation at 1 h on the virtual clock (Q-39(b)) | S4, S5, S7 |
| X9 tenant-private corpora (SC-031, Part XI) | present from S0: the TenantContext; `tenant_id` in the cache key; the KQ `scope.tenant?` field; the fetch profile's tenant scope (REQ-C6-03); the CT-071 basis `tenant_delete`; the content-class field; F1's scope column | pool replicas, multi-shard corpora and dedicated placement (the N > 1 clauses of REQ-X9-03, and X9-FD-2; §0.1.4); S7 runs one pool node per region (§XV.9) | two teams' corpora on one pool node, running the cross-tenant canary plus a delete-then-read; two replicas and a two-shard corpus with one stale-watermark replica, all on the virtual clock (O6-decomposability-1) | S7 (one node per region), S8, S9 |
| K1 (§XII.1) | gate records; activation CAS; frames; judge registry | retained open frames on the pin pool; PPI; top-up | neutral-release simulation: ≥ 90% pass over 1,000 runs (REQ-K1-04) | S8, S9 |
| K2 (§XII.2) | coordination API with fencing (1 or 3 voters); spans, stamps, dossier; PITR restore in CI | three AZs; the drill programme | five voters with partitions behind CT-358; restore with the deny set first (INV-178) | S5, S9 |
| K3 (§XII.3) | CT-071; deny epoch; basis table; egress register | cross-region quorum; owner console | deny-epoch propagation; fail closed at `D_max` (INV-4) | S5, S4 |
| K4 (§XII.4) | price book as a file; COGS attribution | commitment portfolio | every metered unit attributed (INV-189) | S9 |

The F6, G2 and I5 rows are `70_X10` D11's, assembled from their sections' own contracts and evolution bullets (ADR-078 item 7; they close O4-separation-7's hook gaps), and the X9 row is `69_X9` §1.12's hardening hook (ADR-077).

Drills: X4-FD-2 (a hook's sharded path breaks while v0 runs one shard → the nightly scenario fails → fix before MG-PROD; INV-199) and X4-FD-10 (a skeleton's cited hook no longer exists → the per-PR register lint → update the register, with an ADR if the hook changes).

- **REQ-X4-08 (MUST)** `stage: S0` Every hook in the hook register (CT-X4-9) has a design-point contract, a configured-off flag and a simulation scenario at N ≥ 2 that runs at least nightly. *Acceptance:* the register lint fails a hook without a scenario; the nightly report lists each scenario's last pass. *(source: `61_X4`; registered as CT-389; INV-199)*
   - *Amended (O4 review, Appendix E; §0.1.4 two-obligation rule):* the acceptance adds "each hook row names the Sk ticket that builds its off path".
- **REQ-X10-12 (MUST)** `stage: S0 (F6 scenario clause at S1; I5 scenario clause at S4)` — override: the register rows and the register lint are S0, but each nightly scenario runs components that its owner's functional stage builds (§XV.3; REQ-X4-02 as amended; O6-decomposability-3). The hook register (CT-389, §XV.3) has rows for F6, G2 and I5, as 70_X10 D11 states: a day-one contract, a configured-off path and a nightly N ≥ 2 scenario each. *Acceptance:* the register lint finds a row for every plane section's item 12, and the nightly report lists the three scenarios' last pass. *(source: `70_X10` D11; ADR-078 item 7; CT-389)*

## §XV.4 Repository layout and dependency rules

**One repository, contracts first** (`61_X4` D4; G2 item I5). The build lives in this repository beside the spec, the ADRs and the build memory. The code tree mirrors the owner rows under a `contracts/` package that is the single source of every CT schema. Generated bindings and the one-version rule keep implicit decisions from forking across tickets, which is decompose-spec's first failure mode (fragmented decisions) solved structurally.

```
contracts/          CT schemas (.proto IDL, §XIV.3 A4), error and notice registries, glossary, lane and clock
                    registry, stage registry, invariant mirror; generators → bindings per language. Owner: S0-A
libs/core/          ids and hashes, named clocks, read-set token, fencing client, budget client, telemetry,
                    sans-I/O runtime interfaces (time, rng, net, disk, scheduler)
libs/sim/           deterministic simulation harness, fault menu, scenario catalogue (CT-384), minimal-trace store
adapters/{object_store,crawl_state,…}   one adapter trait per bought stateful component (§XIV.3; CT-391), its fake, and
                    its conformance suite under adapters/*/conformance (REQ-X3-04, REQ-X6-11). Owner: S0-A
planes/acquisition/{frontier,scheduler,politeness,fetch,render,livefetch}        C1…C6
planes/observation/                                                             E1
planes/dataflow/{registry,planner,propagation,migration}                        E2, E4, E5
planes/processing/{extraction,metadata,selection}                               D1…D3
planes/models/{gateway,registry,runtimes}                                       E3 (+ G2 definitions)
planes/index/{lexical,vector,filter,publish,render-entity}                      G1, G3, G4, G5
planes/ke/{schema,claims,identity,truth,serving}                                F1…F5
planes/serving/{route,runtime,fuse,rerank,hydrate}                              H1…H5
planes/agentic/{llm-gateway,runtime,answer,agent,websets,code}                  I4, I1, I2, I3, I5
planes/shell/{gateway,tenancy}                                                  J1, J2
planes/policy/{removal,egress,terms}                                            K3
eval/{runner,frames,judges,stats,suites,ke-defs}                                K1 (+ F6 definitions)
ops/{slo,alerts,dossier,drills,cost}                                            K2, K4
fixtures/{web-gen,vendor-gen,manifests,cassettes}                               GC-0, GC-4 generators; GC-1…7 manifests
sdk/{python,ts}/                                                                 the Python and TypeScript SDKs (J2)
planes/shell/mcp/                                                                the MCP adapter, TypeScript (J2)
deploy/profiles/{sim,dev,ref,ref2,scale}                                        CT-388 (§XV.9)
tools/{lints,corpus-sampler,codegen,loadgen}
docs/               spec (spec_src/ and built), adr/, tickets/, build/ (committed build-memory layout), research/, design/
```

`60_X3` §5.3 leaves the layout to X4. Its crate list (`contracts`, `adapters/*`, engines shared by the index and the KE, one binary with role flags) lives in this tree as shown. Its `python/` and `ts/` trees (§XIV.2) are placed by role, not by language: the inference-engine processes under `planes/models/runtimes/`, the K1 and F6 harnesses under `eval/`, the SDKs under `sdk/`, the render worker under `planes/acquisition/render/`, and the MCP adapter under `planes/shell/mcp/`. The language lint (REQ-X3-05) maps each of these trees to its permitted language.

**Rules.**
- A plane imports `contracts/` and `libs/` only, never another plane's internals. Cross-plane calls go through generated clients of declared CTs, enforced by a dependency lint (INV-197).
- An owner map (CODEOWNERS-style) assigns each directory to its ledger row, so a ticket's file set predicts its reviewer and its gap-analysis scope.
- Core logic is sans-I/O: time, randomness, scheduling, network and storage arrive through injected interfaces, so the same code runs under the simulator and in production. Drill X4-FD-3: a core module calls wall time directly → the test-level L0 lint and the DST uninjected-effect trap → refactor to the injected clock.
- Third-party dependencies follow the one-version rule; builds are hermetic with pinned toolchains. The tools are §XIV.3 addendum A1 (Cargo workspace, `cargo-deny`, uv and pnpm frozen lockfiles, `sccache`), enforced by REQ-X5-09 (§XV.11).

| Option | Why chosen or not | Switch when |
|---|---|---|
| One repository, contracts first | one owner map; generated bindings cannot drift | — (chosen) |
| Per-plane repositories, or a separate code repository | duplicates shared decisions across repositories | a plane needs a different access or licence policy |

- **REQ-X4-06 (MUST)** `stage: S0` `contracts/` is the single source of every CT schema. Cross-plane calls use generated bindings only, and a plane never imports another plane's internals. *Acceptance:* the dependency lint and the ownership lint (REQ-X2-77) pass; a fixture cross-plane import fails. *(source: `61_X4`; INV-197; REQ-X2-77 in §III.15)*
- **REQ-X4-07 (MUST)** `stage: S0` Core logic receives time, randomness, scheduling, network and storage through injected interfaces (sans-I/O). *Acceptance:* an L0 lint bans the direct APIs in `planes/*/core`; the DST harness fails a run that observes an uninjected effect. *(source: `61_X4`)*
- **REQ-X4-30 (MUST)** `stage: S0` The build lives in this repository under §5.6's [§XV.4] layout, with an owner map from directories to ledger rows and the committed build-memory layout under `docs/`. *Acceptance:* the owner-map lint finds no unowned directory. *(source: `61_X4`)*
- **REQ-X4-31 (MUST)** `stage: S0` Third-party dependencies follow the one-version rule, and builds are hermetic with pinned toolchains (tools per X3). *Acceptance:* a dependency-graph check finds one version per dependency; two clean builds produce identical outputs. *(source: `61_X4`; tools §XIV.3 A1; REQ-X5-09 in §XV.11)*

## §XV.5 The test pyramid and deterministic simulation

**Classified by resources, carried by simulation** (`61_X4` D5). Sizes follow resource-based definitions: a small test is one process with no I/O and no sleep. The program's invariants are mostly about orderings, retries, fencing and convergence, and a seeded, single-process, virtual-clock simulation is the cheapest exact test for them, so deterministic simulation (DST) counts as small.

| Test level | Size | What it is | What it asserts | Budget (PROPOSED) |
|---|---|---|---|---|
| **L0 static** | — | schema and IDL compatibility; ownership and ADR-citation lints (REQ-X2-77, 78); glossary; tier order; stage tags; egress register; copy-class static check (REQ-X2-62); HD-9 artifact class (REQ-X2-69); dependency lint; `capacity.py --check` | structural invariants of the spec and code | every PR, ≤ 2 min |
| **L1 unit + property** | small | pure functions and state machines as rule machines: normaliser test vectors (CT-081), robots against RFC 9309 vectors and ADR-003's three fixtures, Simhash, fusion, filters, budgets, the freshness table's 19 rows, the job, key and migration state machines | per-function invariants; permutation, duplicate and plan independence | ≈ 70% of tests by count |
| **L2 contract** | small | consumer-driven expectations per cross-plane CT, run in the producer's CI; OpenAPI conformance for `compat` and `extended` | wire compatibility (INV-18); envelope and error registry | every CT spanning two planes |
| **L3 simulation (DST)** | small | real component code, N ≥ 2 instances, seeded scheduler, fault menu: crash, pause, partition, reorder, duplicate, delay, disk full, bounded clock skew | schedule independence (REQ-A6-13 as scoped by ADR-022); no resurrection after a tombstone or suppression (REQ-B3-33); fenced monotone publication (INV-12); exactly-once effects (INV-16); one read set per request (INV-11); budget conservation; the hook proofs (§XV.3) | PR ≈ 200 seeds per family; nightly ≥ 10⁴ seed-runs; gate ≥ 10⁵ |
| **L4 hermetic integration** | medium | the `dev` profile on one machine: real storage, coordination and model runtimes, fixture web, cassettes | component interplay on real dependencies; restore and purge paths | ≈ 15% of tests |
| **L5 golden walks** | large | the §XIII walks (a)–(f) as scripts over GC-0, GC-1, GC-4 and GC-7 (walk (f) also over `X9-FX-3`), asserting CT-156 stamps per hop and lane targets; on failure, the dossier's first blocking stage (CT-355) | the composition (REQ-X1-01) | PR: the walks available at the stage, on micro data; gates: full |
| **L6 evaluation** | large | K1 frames, replay, diff, census, tripwires, judged slices, certificates, recall reports | quality and the label-free component instruments | nightly; on activation; at gates |
| **L7 load, stress, drills** | large | K1 load at the v0 mix; stress to breakage; K2 drills on `ref` and `ref2` | SLO targets; degradation is declared, never silent (INV-8, INV-112) | gates; weekly on `ref` |

- **Mix.** ≈ 80/15/5 by count (test levels L0–L3 / L4 / L5–L7). Test levels are never freshness lanes (§III.5) or LSM level-0 segments (§VIII.1).
- **Push-down.** A failure found at test levels L4–L7 with no lower-level failing test produces a lower-level test before the fix merges.
- **Flakiness.** Test-level L1–L3 tests are deterministic by construction; a flaky test-level L3 test is a system bug (drill X4-FD-8). Elsewhere a test above a 0.15% flake rate is quarantined with an owner and a deadline, except invariant, census and walk tests, which are never quarantined.
- **Scenarios and runs** are CT-384 records; a failing seed replays to the identical trace.

| Option | Why chosen or not | Switch when |
|---|---|---|
| DST at N ≥ 2 for scale-path testing | exact, cheap, runs on one host | a protocol needs liveness proofs beyond simulation → add a model check for that protocol only |
| Multi-node staging clusters only | not reproducible; unavailable before S8 | — |
| Formal models only | do not run the real code | — |

- **REQ-X4-09 (MUST)** `stage: S0` The DST harness is seeded, single-process and virtual-clocked, with the fault menu of §5.7 [§XV.5] L3. It retains a minimal failing trace per failure and asserts §5.8's [§XV.6] properties, including REQ-A6-13, REQ-B3-33 and ADR-022's scoped clauses. *Acceptance:* replaying a failing seed reproduces the identical trace; a planted resurrection bug is found within the nightly budget. *(source: `61_X4`; REQ-B3-33 in §III.10; ADR-022)*
   - *Absorbs REQ-A6-13 (§XV.6):* this REQ is the schedule-independence harness's system obligation, at the L3 budgets above (PR ≈ 200 seeds per family; nightly ≥ 10⁴ seed-runs; gate ≥ 10⁵); INV-2's acceptance fixture and §XV.6 item 1 run on it.
- **REQ-X4-11 (MUST)** `stage: S0` Tests are classified small, medium or large by resources. The mix SHOULD be ≈ 80/15/5 by count. Medium and large tests above a 0.15% flake rate are quarantined with an owner and a deadline. Invariant, census and walk tests are never quarantined. *Acceptance:* the CI report shows the mix and flake rates; the quarantine list contains no invariant test. *(source: `61_X4`)*
- **REQ-X4-12 (MUST)** `stage: S0` Every CT whose producer and consumer are in different planes has consumer-written contract tests, verified in the producer's CI. *Acceptance:* the contract-test inventory equals the set of cross-plane CT rows. *(source: `61_X4`; CT rows §III.15)*
- **REQ-X4-38 (MUST)** `stage: S0` A failure found at L4–L7 with no failing lower-level test adds a lower-level test before its fix merges (F4). *Acceptance:* the fix PR template's "pushed-down test" field is non-empty for L4–L7-found bugs. *(source: `61_X4`)*

## §XV.6 The invariant harness

**What it asserts** (`61_X4` §5.8; DI-096, DI-142, DI-204). The harness runs at test level L3 (and test level L4 for restore paths) and is X4's to own.
1. **Schedule independence.** Replaying the same authoritative inputs under duplicates, reordering, delays, missing partitions, schema changes and worker failure yields the same final semantic state. It holds unscoped for claims and every derivation. For entity resolution and truth discovery it holds in ADR-022 §3's three scoped clauses, asserted separately: (i) effects are exactly-once; (ii) the logical state at each KE base promotion is identical under every legal schedule; (iii) between promotions the live clustering differs from the batch result at the same cut by at most the measured incremental-vs-batch disagreement (§VII.3, §VII.4).
2. **No stale overwrite, no resurrection** after a tombstone or a suppression, under replay and restore (REQ-B3-33; INV-178: the deny set is applied first).
3. **Reproducible artifacts.** The same `artifact_key` gives the same bytes, checked by the per-PR cache audit (§XV.8).
4. **Consistent read-set reads.** One release per trace (INV-11), with `h_min` binding under replica loss (REQ-X2-48).
5. **Operational correctness:** promotion with one backend unready; cursor reuse after compaction (`CURSOR_VERSION_EXPIRED{reason}`, §III.9.1; INV-14); an abandoned shared dependency; worker failure after a paid request (the reservation stays until reconciled, INV-139); tenant budget exhaustion under concurrency (two $1 reservations against $1).

**The inventory (CT-385).** It maps every unmerged invariant (INV-1…INV-204 except the merged INV-140 and INV-182; INV-194…196 are `60_X3`'s INV-X3-a…c, INV-197…203 are `61_X4`'s INV-X4-a…g, and INV-204 is row X8's INV-X8-a) to at least one mechanism and test level. At each gate it covers every invariant whose owner stage has been reached; at MG-C0 it covers all invariants owned by C0 surfaces. That completeness rule is INV-203 (REQ-X2-80 as an invariant). Which invariants each stage reaches is the stage registry's "invariants" column (§XV.1).

- **REQ-A6-13 (SHOULD)** `stage: spec` — override: its acceptance checks the spec ("X4 names the harness"); REQ-X4-09 (MUST, §XV.5) carries the system obligation. The test strategy includes a schedule-independence property harness. It replays the same authoritative inputs with duplicates, reordering, delays, missing partitions and worker failures, and asserts the same final semantic state with no stale overwrite or resurrection. *Acceptance:* X4 names the harness and its properties (A6-071, A6-117). *(source: `08_A6`; ADR-011; ADR-021)*
  - *Amended by ADR-022 (item 3):* for entity resolution and truth discovery the guarantee is scoped to (i) exactly-once effects, (ii) identical logical state at each KE base promotion, and (iii) between promotions, a bounded incremental-vs-batch disagreement; claims and every other derivation keep the unscoped property.
- **REQ-X4-10 (MUST)** `stage: S0` The invariant harness inventory (CT-X4-5) covers, at each gate, every invariant whose owner stage has been reached, and at MG-C0 every invariant owned by C0 surfaces (REQ-X2-80). *Acceptance:* the inventory diff against the register's unmerged rows is empty for the reached stages. *(source: `61_X4`; registered as CT-385; INV-203; REQ-X2-80 in §III.14)*
   - *Amended (O4 review, Appendix E):* "the register's unmerged rows" are INV-1…INV-204 except INV-140 and INV-182, the one set that REQ-X2-80 (§III.14) and the CT-385 paragraph above also name.

## §XV.7 Golden corpora and the S0 corpus

**Layered, addressed by manifest, never committed** (`61_X4` D7). Every corpus is a `CorpusManifest@v` (CT-382): locators, digests, `acquisition_basis` and `terms_id`. No third-party page, benchmark or vendor content, secret or tenant text enters the repository (INV-200; Q-37).

| Id | Corpus | Size (PROPOSED) | Basis | Used by |
|---|---|---|---|---|
| **GC-0** fixture web | ≈ 200 synthetic hosts, ≈ 5×10³ pages: robots variants (ADR-003's three precedence fixtures, `suspect`, 5xx, unreachable), redirects, 429/503, challenge and `402`, render-required pages, an empty shell after render, gzip vs identity, `noindex`, `ai-use`, near-duplicates and mirrors, versioned docs, news sitemaps, PDFs, multilingual pages, an entity-host outlink; generated from a seed and served under the virtual or wall clock | generated | own (synthetic) | L1–L5; every REQ acceptance that names a fixture (CT-383) |
| **GC-1** micro | ≈ 10⁴ docs (GC-0 plus a locator subset of GC-2); ≈ 1,000 queries (synthetic from topic templates, plus fixture queries) | manifest only | `bootstrap:<terms_id>` / own | PR replay frames; PR walks |
| **GC-2** bootstrap | `H:served_docs` = 5.00×10⁶ docs (v0); a host-clustered hash sample of CC-MAIN-2026-47 (`subset = 'warc'`, salted hash on `url_host_registered_domain`, ≤ 100 pages per domain, ≈ 10⁵ domains) plus each sampled host's `robotstxt` and `crawldiagnostics` records | ≈ 220 GB WARC (E5) | `bootstrap:<terms_id>` (`no_pii_harvest`) | `ref`; K1 closed-corpus frames at v0; load tests |
| **GC-3** public benchmarks | BEIR SciFact and NFCorpus (PR tier); SCIDOCS, ArguAna, FiQA and K1's public list (nightly) | ≈ 8.6K docs / ≈ 620 queries (PR) | per-dataset terms (HP-8) | tripwires in an evaluation-only index |
| **GC-4** KE golden | synthetic vendor deliveries (fictional companies, including walk (b)'s), synthetic person pages on canary hosts, F6 known-positive suites (CT-216) | ≈ 10⁴ entities (`H:entities`, v0) | own; `vendor:<synthetic>` | S1 gates; §VII.6 |
| **GC-5** agentic | ≈ 20 real-usage tasks (§X.2 v0); Websets criteria sets; public agentic suites at pinned revisions (nightly) | — | own / public | S3 gates |
| **GC-6** code | ≈ 10³-package catalogue and S-QC09 (§X.5 v0) | — | registry metadata | S4 |
| **GC-7** walk fixtures | scenario scripts for walks (a)–(f) over GC-0, GC-1, GC-4 and canary hosts; walk (f)'s canary corpora and teams are `X9-FX-3` | — | own | L5 |

**The sample's arithmetic** (E5 on E4; `61_X4` §1.3). CC-MAIN-2026-47 has 2.20×10⁹ pages from 41.2M hosts and 34.2M registered domains (CL-B2-1), so the sample is ≈ 0.23% of it; at ≈ 43.9 KB of gzip WARC per capture it is ≈ 220 GB; at ≈ 64 pages per registered domain and a cap of 100, it spans ≈ 10⁵ domains, a figure the sampler's count query fixes exactly.

**Q-15 answered: both, on a fixture web** (`61_X4` D8; G2 items I1, I2).
- **GC-2** gives a reproducible, realistic, structurally intact web (whole sites, so templates, near-duplicates and internal links survive) for S0's index, serving and evaluation work.
- **The live polite crawl** of ≤ 10⁴ approved hosts (a subset of GC-2's hosts, plus operator-owned canary hosts) exercises what an archive cannot: live acquisition, politeness against real servers and rendering; the freshness lanes LD2 and L1i on real hosts (§III.5); Contents live fetch under the user-fetch identity; and own-crawl observations, the only legal source of person claims besides vendors.
- **Its budget** is the worksheet's v0 fetch rate: `H:attempts_per_day` = 334,286 fetch attempts/day (v0, attempts including errors, retries and redirect hops). `61_X4` and `Y13` §10 item I2 quote 321,429/day, the v1 value; v2 applies 1.30 attempts per success (DI-207), and the worksheet governs.
- **Why neither alone.** The sample cannot exercise live acquisition, the freshness lanes or live fetch, and cannot feed person extraction, which is barred on bootstrap data (REQ-K3-14). The live crawl alone is neither reproducible nor fast to reach 5×10⁶ documents, and carries real-world exposure from day one.
- **If the operator declines the live crawl,** the fallback is "minimal live mode": canary hosts only.
- **Refresh scope.** Bootstrap URLs register in the frontier as crawl class `bootstrap`. The live crawl refreshes them only on seed hosts. Every other bootstrap document counts an INV-29 miss with reason `bootstrap_out_of_scope` (a CT-087 enum addition; CF-X4-5), so the freshness invariant stays honest without crawling millions of hosts.

**Drills.** X4-FD-4: an upstream archive record changes or vanishes → digest mismatch at materialisation → keep the cached bytes as a retention root; a new manifest version is a new baseline (INV-200, INV-5). X4-FD-5: a site owner asks the live crawl to stop → abuse-contact SLA, robots changes → the host kill switch within minutes; the seed list amended (INV-165, INV-168). X4-FD-11: a bootstrap document yields a person claim → the extraction basis-gate test → purge via §VI.5's closure; fix the gate (INV-4).

- **REQ-X4-18 (MUST)** `stage: S0` Golden corpora GC-0…GC-7 are defined by `CorpusManifest@v` (CT-X4-2) with `acquisition_basis` and `terms_id`. No third-party page, benchmark or vendor content, secret or tenant text is committed (INV-X4-d). *Acceptance:* a repository scan finds no content outside synthetic generators and manifests; every manifest resolves its terms entry in CT-370. *(source: `61_X4`; registered as CT-382; INV-X4-d registered as INV-200)*
- **REQ-X4-19 (MUST)** `stage: S0` GC-2 is selected by a salted hash over `url_host_registered_domain` from one pinned crawl's `warc` subset, with a per-domain cap, plus each selected host's `robotstxt` and `crawldiagnostics` records. *Acceptance:* re-running the sampler with the same salt yields a byte-identical manifest. *(source: `61_X4`)*
- **REQ-X4-20 (MUST)** `stage: S0` Bootstrap records enter through P-OBS as observations with `acquisition_basis = bootstrap:<terms_id>` and their archive fetch time. They register in the frontier as crawl class `bootstrap`; their INV-29 misses count under a named reason; person-claim extraction refuses them (REQ-K3-14). *Acceptance:* an import fixture shows all four properties. *(source: `61_X4`; P-OBS §III.7; REQ-K3-14 in §XII.3)*
- **REQ-X4-21 (MUST)** `stage: S0` The live crawl runs only after MG-LIVE passes: the politeness conformance suite (ADR-003 fixtures per REQ-X2-05, INV-166, the 429/503 reflex, SSRF per hop, REQ-X2-06 mappings), a tested host and global kill switch, the egress-register lint, and HP-3 and HP-4. Its budget is ≤ `attempts_per_day` (v0). *Acceptance:* the MG-LIVE readout; the crawl's daily attempts ≤ the budget. *(source: `61_X4`; `H:attempts_per_day`; politeness §IV.3)*

## §XV.8 The evaluation harness as a CI gate

**Merge is gated by determinism, activation by evaluation** (`61_X4` D6, D9). CI never makes a statistical quality call at merge time. A change that alters an output without bumping the version of the definition, policy or runtime that produced it is an unversioned behaviour change and blocks (INV-198, extending INV-2 from data to code). A versioned change merges dark and activates only through the K1 gate of its class (§XII.1).

| Tier | Trigger | Budget (PROPOSED) | Runs | Gates |
|---|---|---|---|---|
| **T-PR** | every PR | ≤ 20 min wall; no GPU; no egress except the artifact cache | L0–L4 at PR scope; DST smoke; the stage's walks on GC-1; the determinism canary; the replay diff against the base on GC-1 and GC-3-PR frames; the cache audit; census checks | merge |
| **T-NIGHTLY** | merge to main; nightly | ≤ 6 h; one GPU runner | DST ≥ 10⁴ seed-runs; GC-2 incremental rebuild and frames; K1 nightly audits (CT-308 certificates, CT-314 recall, the lexical pruning identity); judged monitors under budget; cassette refresh; restore and canary purge; live canaries after MG-LIVE; every hook scenario (§XV.3) | a red main triggers a revert |
| **T-ACTIVATE** | artifact registration (CT-344) | K1 SLAs: N minutes; P ≤ 2 h; X ≤ 24 h; M and A ≤ 48 h | the K1 gate runner for the artifact's class | the activation CAS |
| **T-STAGE** | MG-* | ≤ 48 h plus a human readout | everything above at stage scope; load (K1); drills; the ratchet; REQ coverage | the next stage |

**The merge rule.**
1. The determinism canary (the base replayed twice) shows an empty diff.
2. The PR's replay diff (CT-386) on frozen PR frames classifies every changed list: `identical` passes; a change accompanied by a version bump of the producing definition, policy or runtime (INV-2's digest; RouterRelease, FusionPolicy or RerankPolicy digests; CT-143) passes as **dark**, registered and not activated; anything else is `unexplained` and blocks.
3. The cache audit recomputes a seeded sample of cached derived artifacts; a byte mismatch under an unchanged key blocks.

**The activation rule.** Only T-ACTIVATE flips a registry pointer. CI's promote job is a client of the activation CAS and needs a PASS gate record or an unexpired waiver (§VII.6; §XII.1).

**What blocks at v0, and what only reports.** Census checks, the determinism canary and, on GC-3, a paired per-query non-inferiority bound on human-qrel nDCG@10 (δ = 2 points, one-sided 95%; PROPOSED) block. Unjudged top-k pairs come from the judgment cache, or the run is left unscored. A PR never calls a judge; new pairs wait for nightly. Judge-based slices are monitors until HP-6's labels calibrate a judge and each slice reaches its minimum sample size.

**The ratchet.** Every stage gate replays all earlier stages' frozen frames and walks; an earlier gated or tripwire slice below its recorded bound blocks (INV-201).

**LLM calls in CI.** T-PR replays cassettes (CT-387) keyed on the CT-270 call digest. Cassettes are re-recorded nightly under budget owner `ci`, scrubbed of keys and tenant text. Drill X4-FD-7: cassettes go stale after a provider model update → nightly canary prompts (REQ-E3-23) and cassette age → re-record under budget and re-run S2-D monitors (INV-58).

| Option | Why chosen or not | Switch when |
|---|---|---|
| Determinism at merge, evaluation at activation | no statistical call per PR; quality decisions take the K1 path | — (chosen) |
| Per-PR judged slices | judge cost and variance do not power PR-scale slices at 25 slices | judge cost and variance fall enough to power them |
| Release-only evaluation | regressions found late and attributed to the wrong change | — |
| Live providers in CI | non-deterministic, costly | never in T-PR; nightly refresh only |

**Drills of the build and test programme** (`61_X4` §8; detection is the named signal).

| Id | Inject or observe | Detect | Recover | Invariant |
|---|---|---|---|---|
| X4-FD-1 | a refactor changes fusion tie-breaking without a version bump | the PR replay diff is `unexplained` | block; bump the FusionPolicy version or fix | INV-198 |
| X4-FD-6 | the label budget is short at MG-S2 | the gate record's label counts | the gate waits; capacity lengthens gates, never weakens them (ADR-063 §4) | INV-101, INV-174 |
| X4-FD-9 | T-PR exceeds 20 min | the tier-duration SLI | move work to nightly; shrink GC-1; cache | — |
| X4-FD-12 | a canary page takes a special path at an enforcement point | canaries rotate over ordinary hosts and shards (§XII.2) | fix the path | INV-4 |

The other X4 drills sit with their topic: X4-FD-2 and 10 (§XV.3), X4-FD-3 (§XV.4), X4-FD-4, 5 and 11 (§XV.7), X4-FD-7 (above), X4-FD-8 (§XV.5). §XIII.8 composes them into the whole-system catalogue.

- **REQ-X4-13 (MUST)** `stage: S0` The merge gate runs the determinism canary, the replay diff on frozen PR frames and the cache audit. An output change without a version bump of its producer blocks (INV-X4-b). *Acceptance:* a fixture PR that changes tie-breaking without a version bump is blocked; the same change with a bump merges dark. *(source: `61_X4`; INV-X4-b registered as INV-198; CT-386)*
- **REQ-X4-14 (MUST)** `stage: S0` A versioned behaviour change activates only through the K1 gate of its artifact's class, via the activation CAS. CI's promote job holds no other path. *Acceptance:* a promote attempt without a PASS record or unexpired waiver is refused (REQ-K1-01, REQ-X2-72). *(source: `61_X4`; REQ-K1-01 in §XII.1)*
- **REQ-X4-15 (MUST)** `stage: S0` CI has four tiers (T-PR, T-NIGHTLY, T-ACTIVATE, T-STAGE) with §5.10's [§XV.8] contents. T-PR SHOULD finish in ≤ 20 min without a GPU. *Acceptance:* the tier-duration SLI is reported; a T-PR over budget opens a ticket. *(source: `61_X4`)*
- **REQ-X4-16 (MUST)** `stage: S0` T-PR makes no external LLM, judge or Exa call. LLM-dependent tests replay cassettes keyed on the CT-270 call digest, refreshed nightly under budget owner `ci`. *Acceptance:* T-PR egress logs show only the artifact cache; cassette entries carry their key digest and age. *(source: `61_X4`; CT-387)*
- **REQ-X4-24 (MUST)** `stage: S0` — the walk harness is built in S0-A and each walk runs from the stage the text names. The X1 walks run as golden tests at their stages: (a) S0 through Search, then S2; (b) S1, then S2; (c) S3; (d) S0, S1, then S3; (e1) MG-C0; (e2) S5. *Acceptance:* each gate readout reports per-walk pass or fail, lane timings, and on failure the dossier's first blocking stage (REQ-X1-01). *(source: `61_X4`; walks §XIII.1–§XIII.5)*
   - *Amended by ADR-080 item 24 (Q-47(16)):* walk (f), the tenant-corpus walk (§XIII.9), runs as a golden test at S7, and MG-S7's readout reports it.
- **REQ-X4-26 (MUST)** `stage: S0` From S0, CI nightly runs the class-A restore test (deny set first; INV-178) and the canary purge (`28_E5` v0). *Acceptance:* the nightly report shows both. *(source: `61_X4`; §VI.5, §XII.2)*
- **REQ-X4-27 (MUST)** `stage: S0` MG-S0 and MG-C0 include a load test per K1 D13 at the v0 envelope, with Y2 §6.3's targets as pre-registered thresholds. *Acceptance:* the latency report (REQ-K1-30) in each readout. *(source: `61_X4`; thresholds recorded in §XV.1; targets §II.6)*
- **REQ-X4-28 (MUST)** `stage: S0` At v0, census checks, the determinism canary and public-qrel tripwires block. Judge-based slices are monitors until their judge is calibrated (REQ-K1-15) and the slice reaches min_n. *Acceptance:* gate records label each slice `gate`, `tripwire` or `monitor` with the reason. *(source: `61_X4`; REQ-K1-15 in §XII.1)*
- **REQ-X4-29 (SHOULD)** `stage: S0` The K1 D14 priority-1 measurements that need only a stage's scope are filed as CT-K1-11 reports at that stage's gate and submitted to `assumptions.csv` (REQ-B2-16). *Acceptance:* each report names its worksheet row. *(source: `61_X4`; REQ-B2-16 in §II.8)*
- **REQ-X4-37 (MUST)** `stage: S3` — the comparison adapter is wired in S3-D. The comparison adapter runs only under an explicit operator grant and the reference provider's written permission (ADR-062; REQ-X2-74; ADR-081 item 2). No CI tier schedules it. *Acceptance:* a scheduled run without a grant id is refused before dispatch. *(source: `61_X4`; ADR-062)*

## §XV.9 The local development environment

**Profile-based and hermetic** (`61_X4` D10). Models run from a certified runtime or from the artifact cache; LLM calls replay from cassettes. The profiles are CT-388 `EnvProfile` records, and egress follows the egress register (CT-365).

| Profile | Purpose | Envelope (PROPOSED) | Data | Models | LLM | Egress |
|---|---|---|---|---|---|---|
| `sim` | test levels L1–L3 | one process, no containers | generated | hash-based stub encoders | cassettes | none |
| `dev` | features; T-PR | one machine, ≤ 16 GB RAM, no GPU | GC-0, GC-1, GC-3-PR, GC-4 | a CPU runtime only if certified against the reference runtime (CT-308), otherwise the artifact cache | cassettes; record mode needs a key under HP-5 and the `ci` budget | fixture web only |
| `ref` | the v0 reference build | the worksheet's v0 column on one host plus one small GPU | GC-2; the live crawl after MG-LIVE | GPU runtimes | provider, under a budget cap | fixture web + registered live egress |
| `ref2` | S5 | two `ref`-like hosts in two regions, plus a small witness VM in a third region (HP-10) | as `ref` | as `ref` | as `ref` | as `ref`, region-confined |
| `scale` | S8, S9 | the Part XIV deploy target (Kubernetes + KEDA on the reference cloud) | as chosen at MG-PROD | pools | pools | registered |

**The `ref` envelope** (worksheet v4, v0 column, whose values are unchanged from v3; the v0 values come from `docs/design/capacity/assumptions.csv`'s v0 column, which Appendix H §H.5 does not yet print): `H:served_docs` = 5.00×10⁶ docs; `H:tracked_urls` = 1.00×10⁷ URLs; `H:index_ram_per_replica` = 2.31 GB per replica; `H:history_bytes` = 327.4 GB of crawl history at `H:history_retention_days` = 30 days; `H:content_store_region` = 22.4 GB; `H:read_gpus_provisioned` = 1 GPU; `H:write_gpu_h_day` = 0.308 GPU-h/day used; `H:backfill_gpu_h` = 9.07 GPU-h for one full re-embed (walk (e1)'s rehearsal); `H:llm_tokens_per_day` = 9.14×10⁸ tokens/day at sustained v0 load, which `ref` does not run (load tests are time-boxed); `H:cost_total_ex_llm` = $4.78k/month list, an upper bound from the worksheet's one-node-per-function shape. These size HP-1's host and its storage.

**The `ref` corpus envelope** (S7 "reference scale" for SC-031; worksheet v4, v0 column of the tenant-corpus scenario: hypothetical populations, outside the base per REQ-X13-02; O6-decomposability-6): `corpora_active` = 2 corpora (assumption row, DI-X9-1); `H:corpus_docs_total` = 3.74×10⁶ docs; `H:corpus_ram_bytes_per_copy` = 9.37 GB and `H:corpus_ssd_bytes_per_copy` = 3.12 GB per copy; `H:corpus_copies` = 1; `H:corpus_query_peak` = 0.75 requests/s that include corpora (`corpus_query_share` = 5%); `H:corpus_pool_nodes_all` = 2 in the worksheet's one-node-per-function shape, which `ref` and `ref2` run as one pool node per host. S7 acceptances that say "reference scale" mean this envelope on `ref` (and on `ref2` for second-region clauses).

- **Bring-up.** One command brings up `dev` from a clean checkout with pinned toolchains (§XV.4). PostgreSQL and etcd come from one Compose-spec file per profile; a second service set starts the three-voter etcd for fencing tests (§XIV.3 addendum A2).
- **Artifact cache.** It is keyed by `artifact_key`, so a fresh machine downloads derived columns instead of recomputing them, and the per-PR cache audit keeps it honest (§XV.8).
- **Secrets** come only from the custody register (CT-367). Cassettes are scrubbed of keys and tenant text.
- **Egress.** INV-202 (fixture-only egress outside live profiles) refines INV-183.

- **REQ-X4-17 (MUST)** `stage: S0` CI and dev share an artifact cache keyed by `artifact_key`. A CPU runtime substitutes for the reference runtime only with a passing `EquivalenceCertificate` (CT-308). *Acceptance:* an uncertified runtime is refused; the cache audit recomputes a seeded sample per PR. *(source: `61_X4`; CT-308 in §III.15)*
- **REQ-X4-22 (MUST)** `stage: S0` In the `sim` and `dev` profiles and in CI, egress reaches only the fixture web and the artifact cache (INV-X4-f). *Acceptance:* an egress canary to any other destination is refused and alarmed. *(source: `61_X4`; INV-X4-f registered as INV-202)*
- **REQ-X4-25 (MUST)** `stage: S0 (ref2 clause at S5; scale clause at MG-PROD)` — override: `ref2` needs HP-10 (S5) and `scale` needs HP-11 (MG-PROD). The environment profiles `sim`, `dev`, `ref`, `ref2` and `scale` are declared (CT-X4-8). `dev` comes up with one command from a clean checkout and SHOULD fit ≤ 16 GB RAM without a GPU. `ref` is sized by the worksheet's v0 column. *Acceptance:* a clean-machine bring-up test per profile. *(source: `61_X4`; registered as CT-388)*

## §XV.10 Shaping for decompose-spec

**What this Part hands the decomposer** (`61_X4` §5.12, D12). It cites the spec and never restates it.
1. **Phases are stages** (S0…S9), with work packages as suggested ticket groups. Round 1 = S0–S3 + MG-C0; Round 2 = S4–S7; Round 3 = S8–S9 as `Kind: skeleton` tickets behind MG-PROD.
2. **Shared-decision owners.** S0-A owns every id, hash, clock, envelope, glossary term and runtime interface, and every later ticket consumes them. Each plane's first ticket owns that plane's internal conventions. A ticket that needs a new shared symbol amends `contracts/` in its own PR and cites the CT owner.
3. **Human prerequisites** HP-1…HP-11 become `HUMAN-H<k>` (§XV.1).
4. **Milestone gates** become `GATE-G<k>`. Their thresholds are quoted from §XV.1, recorded before the stage starts, and never answered by the decomposition. A gate whose numeric thresholds are not yet recorded in §XV.1 is emitted as a blocking `HUMAN-H<k>` marker ("record MG-Sk's thresholds"), not as a `GATE` marker.
5. **Acceptance classes.** Each work package is deterministic, agentic or mixed (§XV.1). Agentic and mixed tickets name their benchmark corpora, which S0-A and S0-K create at SETUP: GC-1, GC-3-PR and the frozen frames. Golden-corpus members (GC-n, §XV.7) and frozen frames are catalogued by their own ids and are outside the `-FX-` form. Every other fixture a REQ's acceptance names has an id in the fixture catalogue (CT-383), of the form `<ROW>-FX-<n>` (REQ-X10-11), and is built by the ticket that builds that REQ, at the REQ's stage.
6. **Cross-cutting invariants for the manifest:** INV-1…18; INV-23; INV-194…203; REQ-B1-59 (tier order; no NG tickets); Q-7 (only Part XIV's technologies); Q-37 (no third-party content, secrets or local paths); HD-9 (no training).
7. **Out of scope:** SC-039 (its `/research/*` half; the `/context` half is C1 at S4), SC-040…043; model training and fine-tuning; a consumer UI and ads; billing beyond the metering boundary; labelling staffing and UI (ADR-063); procuring design-point capacity (a business action, HP-11); Exa-internal mechanisms (Q-5); personal data (Q-10).
8. **Recommended parameters:** `build_name: exa-clone` (Q-17); `dispatch_target: subagent` (a hard ceiling: a ticket loads only its slice of the spec); `granularity: balanced` (`coarse` allowed for S0-F and S0-G, never for S0-A; S0 stays one stage, not split into gated sub-stages, Q-44(e)); `tail: full` (the REC rows read live state such as the backlog and the integration plan); `sequence_prefix: true`; `tickets_dir: docs/tickets` (committed mode); `req_id_pattern: REQ-[A-Z][A-Z0-9]*[a-z]?-[0-9]+`. The pattern is §0.2's: it drops `61_X4`'s optional `(-[A-Za-z]+)` group so the X2 cluster-local aliases are never read as requirements, and it still matches every id (§0.3 row 4).
9. **Size (E5).** S0 ≈ 45–60, S1 ≈ 18–25, S2 ≈ 8–12, S3 ≈ 12–18, S4 ≈ 14–20, S5 ≈ 6–10, S6 ≈ 12–18, S7 ≈ 14–20 (SC-031 at full depth and SC-034's façades, ADR-077 item 13; was ≈ 6–10), S8 ≈ 25–35, S9 ≈ 15–25 tickets: C0 ≈ 85–115, Round 2 (S4–S7) ≈ 46–68, hardening ≈ 40–60 skeletons. These counts exclude the off-path tickets of §0.1.4's two-obligation rule: add about one per hook-register row that cashes in at S8 (26 of 33 rows after round 2's F6, G2, I5 and X9 rows, recounted from §XV.3's table once the X9 row gained its S8 cash-in, O6-decomposability-1; the round-1 text said 21 of 28), most of them at S0, so S0 ≈ 60–80 (E5). The plan is revisable at run time (orchestrate-build may split or merge).
10. **The out-of-chain row.** Withdrawn (Q-43(b)).
11. **Ticketing by level** follows §0.2's "What is ticketed" rule: SHOULDs deferrable with a recorded reason, MUSTs only by an ADR, MAYs only when a work package lists them, and triggered REQs (e.g. REQ-G1-22, REQ-H5-13, REQ-I5-26, REQ-G3-30's PQ-4bit clause) ticketed as their trigger with a backlog row.
12. **What the decomposer skips** (§0.1.2). Every blockquote whose first line begins `> **Reference product**` (the dated, non-normative comparison with the reference product that closes each subsystem section, item 13) and Appendix F (the Exa crosswalk). Appendices C, E and G are records and define no REQ. The spec ends at Part XV and the appendices, so nothing else is skipped.

**Why these parameters** (`61_X4` D12). `headless` dispatch would allow larger tickets that compact, trading gap-analysis fidelity for fewer tickets; on a spec of this size the subagent ceiling's discipline is the safer default. `tail: minimal` lacks the REC rows that a ten-stage, three-round build needs between rounds. Failure mode: the C0 ticket count exceeds the operator's appetite → `granularity: coarse` for S0-F and S0-G only.

**Evolution of the ladder itself** (`61_X4` §9).

| Phase | What the ladder is | What deliberately does not change |
|---|---|---|
| Round 1 (C0, one host) | ≈ 85–115 tickets; tripwires and census; DST nightly; GC-0…GC-5 | contracts are the design-point ones; sans-I/O; the merge/activation split |
| Round 2 (extensions; `ref2`) | C1–C3 surfaces; region correctness at small scale; walk (e2) | the same gates and ratchet |
| Round 3 (hardening) | S8/S9 bodies written in `mode=extend` after MG-PROD; real multi-node runs checked against their simulation scenarios; K1 open frames on the pin pool | no stage redesigns a contract: scale changes configuration and deployment, plus the code paths already simulated |
| Beyond (10×) | the 10× rows of §VIII.3, §VIII.5 and §IX.2, as new ADR-gated rounds | the hook rule, determinism at merge, evaluation at activation |

- **REQ-L3-07** — removed (Q-43(b))
- **REQ-X4-23 (MUST)** `stage: S0` Every REQ whose acceptance names a fixture has a fixture id in CT-X4-3. *Acceptance:* the fixture-catalogue lint finds no named fixture without an id. *(source: `61_X4`; registered as CT-383)*
- **REQ-X10-11 (MUST)** `stage: S0` Fixture ids in CT-383 have the form `<ROW>-FX-<n>` (owning ledger row, `FX`, append-only number). The assigned ids are `J2-FX-1` (refusal), `J2-FX-2` (SSRF), `J2-FX-3` (seeded leak) and `C1-FX-1` (capability-URL vectors), with the scenarios and expected outcomes of 70_X10 D10. *Acceptance:* the fixture-catalogue lint (REQ-X4-23) finds an id of this form for every fixture a REQ acceptance names. *(source: `70_X10` D10; ADR-078 item 6; CT-383)*
  - *Scope and ids added in round 2 (O6-coverage-fidelity-10, O6-decomposability-5):* golden-corpus members (GC-n, §XV.7) and frozen frames are named by their own catalogue ids and are outside this form; GC-6 queries stay GC-6 members unless a REQ names a synthetic query of its own. The synthetic fixtures that round-2 acceptances name take these ids, each built by the work package that builds its REQ: `H3-FX-1` the syndicated-pair fixture (REQ-H3-08); `I1-FX-1` the 31×6 fixture and `I1-FX-2` the 151×11 fixture (REQ-X8-3, REQ-I1-24; row I1 owns them, because REQ-X8-3 is ticketed with REQ-I1-24, and §X.1 cites these ids; one id scheme, Q-49); `X11-FX-1` the Websets fixture (REQ-X11-11); `I5-FX-1` the query naming an absent package (REQ-X10-13); `C6-FX-1` the tenant-private isolation fixture (REQ-C6-03, REQ-X9-26); `X9-FX-1` the K1 mixed slice over a fixed synthetic corpus (REQ-X9-06; S7-C); `X9-FX-2` the ranking golden on a 10³-document corpus (REQ-X9-07; S7-C); `X9-FX-3` the canary corpora and canary teams on J2-FX-3's harness (REQ-X9-10; S7-D). The owning sections cite these ids in their item-12 rows. **Rule for fixtures named without an id:** such a fixture takes the next `<ROW>-FX-<n>` of its owning row when its owner stage registers it, before that stage's first ticket, and the fixture-catalogue lint (REQ-X4-23) fails only on REQs whose stage has started, so a later stage's fixture never fails the S0 lint.
  - *Ids added in round 3 (O9-9; ADR-080 items 1, 9 and 31):* `H3-FX-2` the 8-copy syndicated fixture, one story on 9 hosts (REQ-H3-08; ADR-080 item 1); `H3-FX-3` the mobile-copy fixture, a source whose indexed copy sits on another hostname (REQ-H3-20; ADR-080 item 31); `X2-FX-1` the reserved-page fixture, a usage-reserved page a Websets search would otherwise return as a candidate (REQ-X2-63's Websets clause; ADR-080 item 9; S3). Part XI's round-2 ids `X9-FX-4` (the batch-ingest set; REQ-X9-01) and `X9-FX-5` (two monitor runs; REQ-O6-201) are CT-383 rows of this form too (§XI.3.12).
- **REQ-X4-33 (SHOULD)** `stage: spec` decompose-spec runs with §5.12 item 8's parameters and the three rounds of item 1 [§XV.10]. *Acceptance:* the manifest's round banners and parameters match. *(source: `61_X4`; pattern per §0.3 row 4)*
- **REQ-X4-34** — removed (Q-43(b))

## §XV.11 Seams resolved after convergence (X5)

Ledger row X5 (`62_X5`) ran after X3 and X4 converged. It regenerated the capacity worksheet as v2 (re-priced on GCP as v3 by `65_X6` under Q-43(a)), resolved the eleven marks X4 left for X3 (closing OQ-445), added X3 addendum A1–A5, and mapped X3's local stage labels onto the global ids.

**X4's X3 marks, resolved** (`62_X5` §3.1).

| Mark | What the ladder needs | Status | Resolution |
|---|---|---|---|
| X3-a | languages per plane; schema IDL and generator | resolved; addendum A4 | Rust, Python, TypeScript (§XIV.2); `.proto` internally, OpenAPI publicly, both checked against the `contracts` crate |
| X3-b | hermetic, cacheable, one-version build; CI runners incl. one GPU runner | addendum A1 | Cargo workspace, frozen lockfiles per language, `cargo-deny`, `sccache`; one self-hosted GPU runner on `ref` (HP-1) |
| X3-c | table and storage engine; object store and local emulator | resolved | Lance on GCS through `object_store`; the local emulator is `object_store`'s filesystem backend (MinIO and LocalStack are archived) |
| X3-d | embedded ordered KV; coordination with a 1- or 3-voter local mode | resolved | RocksDB behind `CrawlStateStore` at S0–S7, TiKV from S8; etcd at 1 node through S3, 5 voters at the design point; the 3-voter local mode from the same Compose file (A2) |
| X3-e | lexical and vector engines | resolved | custom Rust crates with oracle modes (§XIV.6) |
| X3-f | job store and durable runtime | resolved | hand-rolled controllers over PostgreSQL ledgers (§XIV.8) |
| X3-g | browser engine and sandbox | resolved | Chromium via Playwright, service workers blocked, every request routed to the cell's gateway (§XIV.9) |
| X3-h | inference server; model picks | resolved (engine, 3 of 6 roles); addendum A5 | vLLM for every role behind CT-016, with a fake model server in CI; the other three roles by bake-off |
| X3-i | LLM providers behind the gateway | addendum A3 | two negotiated providers plus the self-hosted Websets pool |
| X3-j | telemetry stack | resolved | OpenTelemetry, Prometheus, Jaeger |
| X3-k | local substrate; multi-node deploy target | resolved (deploy target); addendum A2 | Kubernetes (GKE Standard) + KEDA on GCP with OpenTofu at S8/S9 (Q-43(a)); containers for PostgreSQL and etcd locally |

`60_X3` picks three languages, not "at most two" as X4 assumed, but TypeScript is confined to three edges, so S0-A grows by one binding generator and the ladder is otherwise unchanged.

**`60_X3`'s stage labels → global ids** (`62_X5` §4; D6). The X3 labels are local and appear here only as quoted aliases.

| Label in `60_X3` | X3's meaning | Global stage |
|---|---|---|
| "S0 vertical slice" | one binary; PostgreSQL and etcd at 1 node; local Lance; RocksDB; oracle-mode engines | S0 |
| "S1 contents and highlights" | + rerank models, highlights, one Playwright browser | S0 (S0-F render, S0-H models, S0-J highlights) |
| "S2 knowledge and entities" | + KE tables, the KE query engine in one process, DataFusion ER | S1 |
| "S3 agentic jobs" | + job runtime controllers; LLM gateway | S2 (S2-A, the gateway) and S3 (S3-A, the runtime) |
| "S4 scale-out" (D15, D8, D9, DR-6, Verdict 6, §10, open question 2) | multiple nodes per role: Kubernetes + KEDA, GCS, etcd ×5, PostgreSQL per role, TiKV, Unbound | S8 (one region) and S9 (design-point topology); the read region at reference scale is S5 |
| "S0–S3" (matrix row 9, D8, §10) | one host, RocksDB state store | S0–S7 (S5's `ref2` keeps crawl state on the home host); TiKV enters at S8 |
| "at the end of S1 (X4)" (the language switch) | the first checkpoint after the slice | S1 |
| CT-X3-1 `entry_stage : S0…S4` | the stage a component enters | enum S0…S9; X3's "S4" rows become S8 |

X3's "S4" is a homonym of the global S4 (C1 extensions), the class ADR-066's lint forbids; Part XIV therefore uses global ids throughout and writes "GCS" for the object store, so "S3" is only ever a stage id (Q-43(a)).

**Worksheet rules.** Worksheet v4 · price book v2 (`73_X13`, REQ-X13-01) is the single source of capacity and cost numbers (INV-191; §II.8 owns the regeneration rule, Appendix H the lines). It regenerates v3 (`65_X6`, ADR-075), which re-priced v2's model on price book v2 (GCP list, us-central1). REQ-X5-11 and REQ-X5-12 below were written at v2, so their "v3" reads as the next regeneration, now v5 (O6-coverage-fidelity-1). Two of v2's reconciliations, carried into v3 and v4, bind this Part's neighbours: X5-CR1 fixes one KE extraction base, `ke_docs_per_day` = min(0.20 × eligible, 0.10 × success) over the eligible population discovery + refresh × `claim_projection_change_fraction` (`62_X5` §2.2; §VII.2 uses it); and the crawl-state KV is sized per sub-line (§XIV.5). The render fleet is provisioned on a planning basis until K2 measures service time: `H:render_nodes` = 218 nodes against `H:render_nodes_measured_basis` = 127 nodes (design point, render-fleet nodes; §IV.5). Three material deltas stay unapplied because no ADR disposes of them (DI-345's search-summary row, DI-361's Answer judge tokens, DI-242's KV additions), which is why REQ-X5-12's triggers still stand for the next regeneration. Worksheet v4 (`73_X13`, row X13) keeps price book v2, applies the lines ADR-077…079 dispose of (the support-index placement and DI-235 among REQ-X5-12's triggers) and leaves DI-242, DI-361 and DI-345's summary row unapplied, so those triggers carry to v5, which also takes the measured mix (`73_X13` open question 1; `capacity_output.md` §"DI deltas").

- **REQ-X5-04 (MUST)** `stage: spec` Every changed or new assumption row carries `di_adr`, and every B2-targeted DI row appears in `di_dispositions.csv` with a status. *Acceptance:* 118 of 118 B2 DI ids present; no blank `di_adr` on rows whose `v1_design` is set. *(source: `62_X5`)*
- **REQ-X5-06 (MUST)** `stage: spec` `ke_docs_per_day` follows X5-CR1. *Acceptance:* the formula row and the `claim_projection_change_fraction` sensitivity row. *(source: `62_X5` §2.2)*
- **REQ-X5-08 (MUST)** `stage: spec` Part XIV records X3 addendum A1–A5 as Proposed rows with runner-up and switch, ratified at G2. *Acceptance:* Part XIV has five rows citing this note. *(source: `62_X5`; discharged by §XIV.3's addendum table)*
- **REQ-X5-09 (MUST)** `stage: S0` CI enforces one version per dependency and frozen lockfiles: `cargo-deny` `multiple-versions = "deny"`, `cargo … --locked`, `uv … --locked`, `pnpm install --frozen-lockfile`. *Acceptance:* a PR that adds a duplicate crate version or edits a manifest without its lockfile fails. *(source: `62_X5`; §XIV.3 A1; REQ-X4-31 in §XV.4)*
- **REQ-X5-10 (MUST)** `stage: spec` Part XIV and Part XV use only X4 stage ids S0–S9, and X3's ladder is relabelled per §4 [§XV.11]. *Acceptance:* the stage-tag lint finds no "S4" meaning scale-out, and the object-store name is exempted. *(source: `62_X5`)*
- **REQ-X5-11 (SHOULD)** `stage: spec` The render fleet is provisioned at `render_service_s_provision` until K2 measures fleet service time. The switch to the measured basis is a v3 regeneration, not an edit. *Acceptance:* `render_nodes` and `render_nodes_measured_basis` are both reported. *(source: `62_X5`; CF-063)*
- **REQ-X5-12 (SHOULD)** `stage: spec` v3 is triggered by any of:
  - K1's measured mix;
  - a disposition of DI-345, DI-361, DI-242, DI-321, DI-235 or DI-420;
  - a placement for the KE support index;
  - K4's surge rate or annotator rate.

  *Acceptance:* the unapplied-delta list in the output shrinks only through a regeneration. *(source: `62_X5`)*
