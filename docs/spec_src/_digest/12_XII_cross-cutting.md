# Digest: Part XII — Cross-cutting

Digest of [Part XII](../../exa-clone-spec.md#part-xii--cross-cutting-evaluation-observability-reliability-security-and-compliance-cost) (ledger row O8, Q-43(d)). It adds no facts, and where it differs from the spec, the spec governs. Numbers are worksheet v4 · price book v2 (GCP list, us-central1), design point unless marked, and they resolve in [§H.3](../../exa-clone-spec.md#h3-derived-quantities-by-line-id).

## What this Part owns

Part XII owns four boxes that sit beneath the planes. None of them is a data path, and none adds a stack. Each owns **a gate, a register or a book** that every plane consumes ([§XII.0](../../exa-clone-spec.md#xii0-overview-the-cross-cutting-planes)). The evaluation plane ([§XII.1](../../exa-clone-spec.md#xii1-evaluation-science-and-the-evaluation-plane)) owns the gate record that every activation CAS checks, together with frozen frames, judges and the statistics. Observability and reliability ([§XII.2](../../exa-clone-spec.md#xii2-observability-and-reliability)) owns the SLO, data-quality, authoritative-state and drill registers, the coordination service with fencing, and region state. Removal, security and compliance ([§XII.3](../../exa-clone-spec.md#xii3-security-legal-and-compliance-and-the-removal-service)) owns the removal service and its cross-region quorum, the basis table, legal holds and four security registers. The cost model ([§XII.4](../../exa-clone-spec.md#xii4-cost-model)) owns the price book, unit costs, the COGS roll-up and cost ceilings. K3 owns the one cross-cutting path, removal. K1 sits on the publication edge of every write, K2 measures all four paths and K4 prices them.

Round 2 extends the four boxes to tenant-private corpora (C3, ADR-077): the cross-tenant canary runs on K2's harness as a second population, K3's basis table says which public removal bases reach a tenant's uploads, and K4 prices corpora as a storage-dominated class ([§XII.3.7.4](../../exa-clone-spec.md#xii374-legal-bases-us-law-and-product-policy), [§XII.4.7.5](../../exa-clone-spec.md#xii475-tenant-private-corpora-a-storage-dominated-price-class)). CT-360 registers the round-2 drills of ADR-078 and ADR-079, and K2 holds the new KE alarms.

## Contracts

The owner is a ledger row. Rows are defined in the contracts map ([§III.15.5](../../exa-clone-spec.md#iii155-the-map-ct-001--ct-398)), and each section's item 4 is its interface ([§XII.1.4](../../exa-clone-spec.md#xii14-interfaces--api), [§XII.2.4](../../exa-clone-spec.md#xii24-interfaces--api), [§XII.3.4](../../exa-clone-spec.md#xii34-interfaces--api), [§XII.4.4](../../exa-clone-spec.md#xii44-interfaces--api)).

| Section (row) | CT · interface |
|---|---|
| [§XII.1](../../exa-clone-spec.md#xii1-evaluation-science-and-the-evaluation-plane) Evaluation (K1) | CT-308 `EquivalenceCertificate` · CT-314 `AnnRecallReport` · CT-340 `EvalSuite@v` + slice registry · CT-341 `QuerySet@v` with provenance and partitions · CT-342 `EvalFrame` · CT-343 `Judgment` · CT-344 `EvaluationRequest` · CT-345 gate record fields · CT-346 judge registry entry · CT-347 calibration report · CT-348 online quality aggregates · CT-349 comparison run record · CT-350 measurement report |
| [§XII.2](../../exa-clone-spec.md#xii2-observability-and-reliability) Observability and reliability (K2) | CT-351 telemetry envelope and metric schema · CT-352 SLO registry · CT-353 alert contract · CT-354 data-quality check registry and verdicts · CT-355 URL dossier query · CT-357 authoritative-state register · CT-358 coordination service API · CT-359 region state record · CT-360 drill catalogue and results |
| [§XII.3](../../exa-clone-spec.md#xii3-security-legal-and-compliance-and-the-removal-service) Removal, security, compliance (K3) | CT-071 suppression record and deny epoch · CT-361 `RemovalRequest` · CT-362 `RemovalDecision` · CT-363 basis policy table · CT-364 `LegalHold` · CT-365 egress register · CT-366 untrusted-input isolation register · CT-367 secret-custody register · CT-368 artefact-attestation policy · CT-369 content-policy categories · CT-370 dataset-terms registry · CT-371 requester notice · CT-377 `CorrectionRequest` |
| [§XII.4](../../exa-clone-spec.md#xii4-cost-model) Cost model (K4) | CT-372 price book · CT-373 unit-cost table · CT-374 COGS roll-up · CT-375 cost ceilings |

Cited, not restated: the suppression reach and the `D_max` rule (§III.10), purges and copy classes (§VI.5), lanes and clocks (§III.5), region topology (§III.13).

## Invariants

The one-line texts are from the register ([§III.14.3](../../exa-clone-spec.md#iii143-the-register-inv-1--inv-210)).

- **INV-4** Removal dominates on every read path. **INV-10** Region-bound execution. **INV-12** Monotone, fenced publication (through CT-358).
- **INV-169** Kind-matched gate class at activation. **INV-170** Judge and gold independence. **INV-171** Named evaluation numbers. **INV-172** Census for zero tolerance. **INV-173** No tenant text in evaluation data except opt-in. **INV-174** Per-slice gating, worst slice reported. **INV-175** Determinism canary.
- **INV-176** Named measurement: quantiles merged, never averaged. **INV-177** Telemetry is subordinate, with sink content classes. **INV-178** Tested restores, deny set first. **INV-179** No authority from time alone (epochs, self-fence).
- **INV-180** One home, fenced, and one cross-region quorum (absorbs INV-182: adds commute, lifts single-writer). **INV-181** Every suppression has a basis and evidence. **INV-183** Registered egress only. **INV-184** Untrusted bytes without secrets or routes. **INV-185** Attested, non-executable artefacts only. **INV-186** Legal hold is the only override, scoped by ADR-080 items 5 and 35 (Q-46(e), Q-48) so that no hold defers a tenant's own delete of its uploads, a §2258A preservation capture included. **INV-187** Most-restrictive composition (through CT-363). **INV-192** A lift restores reachability. **INV-193** AI-use reservation.
- **INV-188** Cost and price never mix. **INV-189** Every dollar attributed (≥ 99.9%). **INV-190** Forward-only repricing; commitments ≤ the 12-month floor. **INV-191** Unit costs reproducible from the worksheet version.

## Key decisions

| Decision | Alternative rejected | ADR · anchor |
|---|---|---|
| Gates use paired per-query non-inferiority per slice, and the worst slice is reported | per-system intervals and the t-test; a weighted mean that hides small-slice regressions | [§XII.1.8](../../exa-clone-spec.md#xii18-trade-offs--alternatives), [§XII.1.7](../../exa-clone-spec.md#xii17-deep-dives) |
| Judges give breadth and humans are the anchors | human-only pools (bias at scale); judge-only (collapses at the top) | ADR-061, ADR-065 · [§XII.1.8](../../exa-clone-spec.md#xii18-trade-offs--alternatives) |
| Canaries, shadow and ε-exploration are used instead of online A/B | A/B (breaks ZDR, needs clicks agents never give) | ADR-064 · [§XII.1.8](../../exa-clone-spec.md#xii18-trade-offs--alternatives) |
| Retained frames over a closed corpus, read as-of | a live index as a moving baseline | ADR-065 · [§XII.1.8](../../exa-clone-spec.md#xii18-trade-offs--alternatives) |
| A tenant's own delete of a document, corpus or team outranks every hold that carries no legal preservation obligation (the §512(g) put-back hold, a voluntary or policy hold): bytes purged ≤ 24 h after acceptance (and the corpus key destroyed for a corpus or team), reaching class 35, class 21's quotes and a class-27 export. A copy under a legal preservation obligation (a court order or other legal process, the §2258A capture of a reported upload, a §2703(f) request, a litigation hold the operator must keep) moves to the sealed legal-records store, re-encrypted under that store's key, is never served and is destroyed when the obligation ends; holds keep every other reach, such as a `legal_takedown` purge of a document the tenant keeps. The residual risk is logged for counsel | holds deferring the tenant's purge and shred (the W6 working default); purging the statutory capture (Q-48, replaced by Q-50) | Q-46(e); Q-50; ADR-080 items 5 and 13; ADR-081 item 1; RK-312; OQ-497 · [§XII.3.2](../../exa-clone-spec.md#xii32-requirements), [§XII.3.7.4](../../exa-clone-spec.md#xii374-legal-bases-us-law-and-product-policy) |
| A usage-reserved page never becomes a Websets item: it cannot be a model input, so the candidate is dropped as unverifiable and K2 counts the drop by basis and surface | admitting reserved pages unverified | Q-47(1); ADR-080 item 9 (fixture `X2-FX-1`) · [§XII.3.2](../../exa-clone-spec.md#xii32-requirements) |
| 99.9% availability with us-east4 spillover | 99.99%, which needs us-east4 sized to home peak | ADR-056 · [§XII.2.8](../../exa-clone-spec.md#xii28-trade-offs--alternatives) |
| One fenced home plus the removal quorum. Promotion is operator-initiated and fenced | multi-master; automatic promotion (forks epochs) | ADR-048, ADR-056 · [§XII.2.8](../../exa-clone-spec.md#xii28-trade-offs--alternatives) |
| One removal quorum: adds land anywhere, and only the leader lifts | a home-only writer (blocks removal in an outage); multi-writer (lifts race adds) | ADR-048 · [§XII.3.8](../../exa-clone-spec.md#xii38-trade-offs--alternatives) |
| Erasure is global by default under US law and product policy, and the notice is `SOURCE_NOT_AVAILABLE`, never 451 | per-jurisdiction erasure (both regions are in one jurisdiction); 451 (discloses a demand) | ADR-052, ADR-074 · [§XII.3.8](../../exa-clone-spec.md#xii38-trade-offs--alternatives) |
| Robots is never more permissive than `*` (most-restrictive composition) | any composition that yields a group more permissive than `*` | ADR-003 · [§XII.3.8](../../exa-clone-spec.md#xii38-trade-offs--alternatives) |
| A commitment portfolio of 3-year CUDs, Spot and DWS calendar-mode blocks. Class S runs under ceilings, with no premium SKU at C0 | on-demand list; owned hardware; a mid-class Answer that costs more than its price | ADR-057, ADR-058 · [§XII.4.8](../../exa-clone-spec.md#xii48-trade-offs--alternatives) |
| Public removal bases reach a tenant's uploads only for `policy`, `legal_takedown` and `court_order`; other requests about corpus content go to the tenant as the data's owner; ruled by Q-46(g) as product policy (counsel confirmation open, OQ-478) | every public basis reaching corpus content | ADR-077 item 7; ADR-080 item 7 · [§XII.3.7.4](../../exa-clone-spec.md#xii374-legal-bases-us-law-and-product-policy) |
| Corpora are priced by storage and ingest units (`corpus.document_month{profile}`, `corpus.ingest_tokens`, `corpus.ke_extract_doc`); reads bill their ordinary units | a per-query surcharge (charges for a cost that does not move); flat per-corpus fees (ignore a 10⁴× size range) | ADR-077 item 11 · [§XII.4.7.5](../../exa-clone-spec.md#xii475-tenant-private-corpora-a-storage-dominated-price-class) |

## Numbers

| Quantity | Value | Line |
|---|---|---|
| Gated slices · queries per slice | 25.0 · 1,000 | `H:k1_gated_slices`, `H:k1_queries_per_slice` |
| Judge cost per incremental gate | $2.26 (class S) · $76.4 (class F) | `H:k1_judge_usd_per_gate_s`, `H:k1_judge_usd_per_gate_f` |
| Availability, 30 days | 0.999 interactive · 0.995 deep and Answer | `H:slo_avail_interactive`, `H:slo_avail_deep` |
| Replication to each secondary | 76.6 TB/day | `H:repl_bytes_per_day` |
| us-east4 spillover at home loss, recomputed on worksheet v4 (derived, design point; closes OQ-374) | ≈ 12% of home peak (≈ 1,140 of 9,478 exec/s) · ≈ 57% of home mean; the H sub-pool binds (27.0 us-east4 GPUs against `H:read_busy_h` 42.8 at 4,460 exec/s mean, 11,151 at peak) | `H:read_gpus_h_secondary`, `H:read_busy_h`, `H:exec_total`, `H:exec_peak`, `H:region_share_primary` (0.85) |
| Reverse direction (us-east4 loss): home at full peak | sub-pools ≈ 70% busy (H 107.0 of 153 GPUs); T0 replicas ≈ 84% of rated (11,151 of 13,200 exec/s); KE CPU ≈ 2.8%; us-east4 KE CPU with all traffic 4.2% | `H:read_gpus_h_primary`, `H:shard_capacity_t0`, `H:ke_cpu_util_peak`, `H:ke_cpu_util_secondary_all` |
| Price of 99.99% (size us-east4 to the home read side) | +$2.37M list · +$1.28M committed per month | `H:scenario_secondary_home_peak_list`, `H:scenario_secondary_home_peak_committed` |
| Deny-epoch cadence · quorum voters · RM0 bound | 10.0 s · 5.00 · 5.00 business days | `H:deny_epoch_s`, `H:removal_quorum_voters`, `H:rm0_business_days` |
| Infrastructure excl. LLM | $11.6M list · $5.95M committed per month | `H:cost_total_ex_llm`, `H:cost_total_ex_llm_committed` |
| Total COGS · LLM share of list | $14.8M list · $9.18M committed · 21.8% | `H:cost_total_with_llm`, `H:cost_total_with_llm_committed`, `H:llm_share_of_total` |
| Per 1,000 external requests | $1.41 list · $0.873 committed | `H:cost_per_1k_requests_with_llm`, `H:cost_per_1k_requests_committed` |
| `deep` LLM layer vs p50 ceiling | 5.44 vs 4.80 USD per 10³ | `H:unit_req_deep_llm`, `H:ceiling_deep_p50_per_1k` |
| Telemetry ceiling | $227.2k per month list | `H:cost_telemetry` |
| Tenant-private corpora (scenario, outside the base) | $253.9k list · $128.4k committed · 2.2% of infrastructure | `H:scenario_corpus_list`, `H:scenario_corpus_committed`, `H:scenario_corpus_share_of_infra` |
| Corpus index COGS per 10⁶ doc-months, T0 · T1 layout | $248.8 · $48.4 | `H:corpus_cogs_ram_per_mdoc_month`, `H:corpus_cogs_nvme_per_mdoc_month` |

The removal clocks are RM1 p99 ≤ 15 min, with a hard bound of about 10 min 10 s at `D_max`. The back-of-envelope tables are [§XII.1.3](../../exa-clone-spec.md#xii13-back-of-envelope), [§XII.2.3](../../exa-clone-spec.md#xii23-back-of-envelope), [§XII.3.3](../../exa-clone-spec.md#xii33-back-of-envelope) and [§XII.4.3](../../exa-clone-spec.md#xii43-back-of-envelope).

## Build

- **Stages** ([§XV.1](../../exa-clone-spec.md#xv1-the-ladder-stages-gates-and-prerequisites)): most of Part XII lands at S0. WP S0-C holds the removal service v0, the basis policy, the egress register, the dataset-terms registry, coordination in one- or three-voter mode with fencing, and the telemetry libraries. WP S0-K holds the K1 harness over the closed corpus, the SLO registry, the dossier, the restore test, the price book and COGS attribution. S5 adds the cross-region removal quorum and region state. The pin-pool frames land at S6, and the commitment portfolio at S9.
- **Round 2.** The cross-tenant canary, the corpus basis rows and the corpus metering units are `S7` with SC-031 (see REQ-X9-10, REQ-X9-15, REQ-X9-25); the KE alarms K2 holds follow their ADR-079 requirements (see REQ-X11-14, REQ-X11-15).
- **Round 3.** The tenant-delete clauses of REQ-K3-09 and -21 (ADR-080 item 5) are `S7`, the Websets reserved-page clause of REQ-X2-63 (ADR-080 item 9) is `S3`, and K3-FD-8 gains a tenant-upload case; the spillover recompute stays an estimate until K2's region-loss drills measure it ([§XII.2.3](../../exa-clone-spec.md#xii23-back-of-envelope)).
- **Hardening hooks** ([§XV.3](../../exa-clone-spec.md#xv3-production-hardening-hooks)): K1 has gate records, the activation CAS, frames and the judge registry from day one. Retained open frames, PPI and top-up are off, and the proof is a neutral-release simulation that passes ≥ 90% of 1,000 runs, cashed in at S8 and S9. K2 has the coordination API with fencing, spans, stamps and the dossier, with three AZs and the drill programme off. Its proof is five voters under partitions and a restore with the deny set first (INV-178), cashed in at S5 and S9. K3 has CT-071, the deny epoch, the basis table and the egress register, with the cross-region quorum off. Its proof is deny-epoch propagation that fails closed at `D_max` (INV-4), cashed in at S5 and S4. K4 has the price book as a file and COGS attribution, with the portfolio off. Its proof is that every metered unit is attributed (INV-189), cashed in at S9.

## Where to read next

- [§XII.0](../../exa-clone-spec.md#xii0-overview-the-cross-cutting-planes): the four boxes and how they connect.
- [§XII.1.7](../../exa-clone-spec.md#xii17-deep-dives): gate classes, statistics for multiplicity, judges and frozen frames.
- [§XII.2.7](../../exa-clone-spec.md#xii27-deep-dives): failure domains, fencing and regional failover with the one quorum.
- [§XII.3.7](../../exa-clone-spec.md#xii37-deep-dives): commuting adds, the security registers and the US legal bases.
- [§XII.4.7](../../exa-clone-spec.md#xii47-deep-dives): the price book, ceilings and price-feasible routing, and commitments.
- [§XII.3.3](../../exa-clone-spec.md#xii33-back-of-envelope): the RM1 budget and the hard bound.
