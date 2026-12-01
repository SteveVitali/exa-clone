# ADR-077: Tenant-private corpora (SC-031) at full depth: a pooled corpus serving tier with a segment set per corpus, per-corpus publication and a `TC` read-set field, rank fusion with reserved slots and one-way statistics, a leak-channel registry with a cross-tenant canary, two deletion paths, an opt-in tenant KE scope, and thin per-endpoint conformance for the OpenAI-compatible façades (SC-034)

- **Status:** Accepted (G4 ratification, Q-47(17), 2026-12-01; open defaults ruled by Q-46 and Q-47, ADR-080)
- **Date:** 2026-11-30
- **Ticket:** X9
- **Requirement ids:** REQ-X9-01 … REQ-X9-30; INV-X9-a, INV-X9-b, INV-X9-c (proposed); refines INV-4, INV-7, INV-11, INV-147, INV-173
- **Spec:** Part XI (new §XI.3; §XI.2.1, §XI.2.2, §XI.2.8, §XI.2.10, §XI.2.12, §XI.2.13); Part I (new §I.6.16; §I.3.3, §I.6.1, §I.6.2, §I.6.4–§I.6.6, §I.6.13, §I.6.14, §I.7, §I.8); Part III (§III.1.1, §III.4.2, §III.5, §III.6.1, §III.6.3, §III.10.1, §III.10.2, §III.14.3, §III.15.5); Parts IV–X and XII (one-line hooks, `69_X9` §Spec allocation); Part XV (§XV.1 S7 row and edge, §XV.3, §XV.10); Appendices B, D, E, F and H
- **Amends:** ADR-016, ADR-033, ADR-034, ADR-041, ADR-042, ADR-045, ADR-049, ADR-059, ADR-064 (each carries an appended `Amended by: ADR-077` line)

## Context

**Reconciles:** Q-33 ("Tenant-scoped private corpora get full design depth as a C3 extension"), Q-45(f) (O6 opens a design unit for SC-031; SC-034 gets a thin per-endpoint conformance requirement), and Appendix E rows O4-decomposability-8 and O5-end-to-end-6. Row X9; evidence and arithmetic are in `docs/design/69_X9_tenant-private-corpora.md`.

- **The spec stated SC-031 thinly.** §I.8 said "design later". The only design was `51_J2` D3's bridge ("silo segments in a pooled engine", a tenant overlay manifest, a read set extended with the overlay id, a separate DEK) plus scattered hooks:
  - the KQ `scope.tenant?` field (`33_F5`);
  - F1's scope column and F3's tenancy rule;
  - the fetch profile's tenant scope (REQ-C6-03);
  - CT-071's `tenant_delete` basis;
  - G4's tenant-scope row.
- **SC-034 had no REQ.** §I.6.14 named the façades, but none had a REQ or a conformance acceptance.
- **The reference** says it searches "select private data sources" and on Enterprise plans indexes "proprietary, private, or domain-specific sources alongside the public web". It documents no API for it (`69_X9` F1, F2). Its OpenAI-compatibility page documents two endpoints, two models and their modes (F3).
- **Constraints:**
  - Q-5/Q-21: contracts are the reference's, internals first-principles.
  - HD-9: no training.
  - Q-43(c), ADR-074: no residency or pinning; two US regions; SC-025 withdrawn.
  - Q-44: compat parity where the reference documents behaviour.
  - ADR-076 item 7: the parity precedence rule.

## Decision

1. **Intake (D1).** A push API (`/corpora`, documents by tenant `docId`, batch ingest as a CT-047 job) plus a one-shot public-URL fetch through C6 under the tenant fetch profile. Tenant documents are not observations, and never pass the frontier or the observation layer. No credential-holding connectors and no authenticated crawling at C3.
2. **Placement (D2).**
   - A **corpus serving pool**, separate from the public shard fleet, runs the public engine and formats with one segment set per corpus.
   - It has 2 replicas per region and a 1 GiB-per-replica floor. The profile is `ram` (T0 layout) below 10⁷ docs and `nvme` (T1 layout) at or above.
   - A corpus above 256 GiB per copy, or under contract, gets dedicated nodes.
   - No public manifest, statistic or process references a corpus.
   - This refines `51_J2` D3 and §8.6.
3. **Publication and binding (D3).**
   - Each corpus publishes a `TenantCorpusManifest` (CT-X9-2) by fenced, forward-only CAS. There is a micro-release every ≤ 10 s while there is work.
   - The read set (CT-065) gains `TC: {corpus_id → v}`, bound at admission per corpus by ADR-034's rule. It is not pinnable beyond the 900 s hot window.
   - A `corpusVersionToken` and the header `x-<P>-corpus-after` give read-your-writes, waiting ≤ 2 s and then warning `CORPUS_BEHIND`.
4. **Ranking (D4).**
   - Each corpus's lexical and dense lists are separate RRF inputs (`scores_comparable = corpus_local`) under a per-class weight budget `w_corpus` split across corpora.
   - ⌈W/5⌉ rerank-window slots are reserved for corpus candidates when any exist.
   - H4 reranks the union, with absent features at their neutral value.
   - Corpus BM25 statistics are corpus-local, smoothed toward the public df with N₀ = 10⁴ pseudo-documents. Public → tenant only.
   - No cross-scope near-dup collapse in `compat`. In `extended`, collapse with `alternates[]`, private first.
5. **Isolation (D5).**
   - CT-292 gains a per-sink and per-store `corpus_rule` (the leak-channel registry) and the content class `tenant_corpus`, accepted only by corpus stores.
   - Derived-artifact keys include the corpus scope.
   - Each corpus has a DEK wrapped by the team key, optionally also by a tenant-held key (re-checked ≤ 5 min).
   - A continuous **cross-tenant canary audit** on the REQ-K2-09 harness is a release gate.
   - CT-290 gains `corpus_grants`, resolved from key scopes `corpus:<id>:read|write`. CT-052 gains `defaultCorpora` (both profiles).
6. **Knowledge Engine (D6).**
   - Extraction is opt-in (`keExtraction: on`) into tenant KE partitions.
   - F3 attaches tenant mentions to public entities only as overlay links, or mints tenant-scoped ids.
   - There is no truth fusion across scopes; entity pages never render tenant facts.
   - `scope.tenant` reads public ∪ own, with `t_safe` over both.
   - HD-8 write-back never carries private evidence into shared KE.
7. **Deletion (D7).**
   - **Per-document deletes** go through a tenant-local corpus tombstone log (CT-X9-3). It is enforced at read time against the current watermark on every path (pool bitmaps, hydration, result-cache re-check, job-output redaction, KE withdrawal). It is never pinnable.
     - LT2 p99 ≤ 30 s.
     - Fail closed at `D_max_corpus` = 5 min.
     - Purge ≤ 24 h; backups ≤ 30 days, filtered on restore.
   - **Corpus and team deletes** write CT-071 with the **additive scope `tenant_corpus`** and basis `tenant_delete` through the quorum. The corpus is unloaded and its DEK destroyed ≤ 24 h after acceptance (LT3). The id is reserved.
   - **Public bases:** corpus readers enforce `policy`, `legal_takedown` and `court_order` (on `content_digest`, and on URL keys for fetched documents). The other bases do not reach tenant uploads, and requests about corpus content are routed to the tenant (product policy; K3 review).
8. **ZDR and compliance profiles (D8).**
   - ZDR teams may hold corpora as an explicit retention contract (class `tenant_corpus`, until deleted). Queries over corpora stay ZDR.
   - Any LLM call carrying corpus content reaches only `zdr_eligible` deployments (CT-I4-6), never rerouted.
   - The HIPAA-like profile applies unchanged.
9. **Regions (D9).** Corpus writes are home-only operations (REQ-X7-02; refused elsewhere with `FEATURE_NOT_IN_REGION`). Segments replicate content-addressed, and both regions serve, binding `TC` locally (INV-10).
10. **Model cutover (D10).** Corpora are in the cutover gating set: a region may not retire `M_from` while an active corpus lacks new-`M` vectors. This extends ADR-016 Rule T. Corpus re-embeds run at BATCH class.
11. **Metering (D11).**
    - Units: `corpus.document_month{profile}`, `corpus.ingest_tokens`, `corpus.ke_extract_doc`, `corpus.fetch_page`.
    - Read surfaces bill their ordinary units, with no surcharge.
    - The price class is storage-dominated. COGS per 10⁶ document-months ≈ $249 (`ram`) and ≈ $48 (`nvme`), list, 4 copies.
12. **Façades (D12).**
    - `/chat/completions` → Answer, and `/responses` (+ `GET /responses/{id}`, `POST /responses/{id}/cancel`) → Agent, per `69_X9` §2's map, ignore and refuse lists.
    - Unknown fields are refused, naming the field. Ignored fields are listed in `x-<P>-ignored-fields`.
    - Documented reference behaviour is `compat` (F3). Undocumented choices are declared and governed by ADR-076 item 7.
    - Errors use the OpenAI envelope on the façade routes (amends ADR-042 item 3's route list).
13. **Stage (D13).**
    - SC-031 and SC-034 are S7 (C3, tier rule 3).
    - A new ladder edge "S5 → S7 for S7's second-region clauses only".
    - SC-031 depends on SC-006, SC-008 and SC-019 (SC-025 removed).
    - S7 grows to ≈ 14–20 tickets.

**The amendments, item by item** (each amended ADR gets an appended `Amended by: ADR-077` line; its text is not rewritten):

| ADR | Amended where | Change |
|---|---|---|
| ADR-016 | Rule T | Covers corpus segment sets (item 10) |
| ADR-033 | item 1 | The result-cache key gains `TC` |
| ADR-033 | item 6(b) | The re-check covers corpus tombstones |
| ADR-034 | — | Binding covers `TC` per corpus |
| ADR-041 | item 2 | CT-290 gains `corpus_grants` |
| ADR-042 | item 3 | The route list gains the façade routes with the OpenAI envelope |
| ADR-045 | §6 | The ZDR retention scope carves out `tenant_corpus` stores (item 8) |
| ADR-049 | §1–§4 | Corpus readers are enforcement points for the bases of item 7 |
| ADR-059 | — | Lanes LT1–LT3 and clocks `t_tenant_ack`, `t_corpus_act`, `t_tenant_del` |
| ADR-064 | item 1 | Corpus document text never enters evaluation data, even under `eval_logging` |

## Consequences

- **Good:**
  - Q-33 is discharged at subsystem depth, and O4-decomposability-8 and O5-end-to-end-6 close.
  - The public index, statistics and releases stay free of tenant data by construction.
  - Deletion is a key destruction for corpora and a read-time check for documents.
  - The rerank cost per query is unchanged.
  - The design-point cost is ≈ $0.2M/month list (≈ 1.7% of v3 infrastructure) for a hypothetical 1.87×10⁹ tenant documents.
- **Bad:**
  - A second serving tier (≈ 18 nodes at the design point) and a per-corpus floor.
  - A new contract surface (5 CTs) and three new invariants to test.
  - The KE gains tenant partitions.
  - The embedding cutover gains a gating dependency.
  - Two product-policy readings (ZDR × corpora; public bases' reach) await the operator and counsel.
- **Neutral:**
  - The populations are hypotheticals (DI-X9-1…17) until X13 and K1 replace them.
  - Every threshold is PROPOSED.

## Alternatives considered

- **Filtered shared shards** (tenant docs in the public tiers with a tenant tag). Rejected:
  - public release-global statistics would absorb tenant term frequencies;
  - mixed segments cannot be crypto-shredded per tenant;
  - each private query fans out to 15–45 shards;
  - one missed filter leaks;
  - tenant freshness couples to public releases.
- **An engine per tenant.** Rejected below the threshold: a ≈ $1,545/month floor per tenant against ≈ $35 pooled.
- **Segment sets inside public shard processes.** Rejected: public T2 nodes run at 90% RAM fill, and it breaks the structural isolation property.
- **Normalised score merging across scopes.** Rejected: no common scale (F7). A DFS pre-phase across one tenant's own corpora is the recorded switch-when.
- **CT-071 for every document delete.** Rejected: it would inflate the global deny set and the quorum, and expose tenant keys to every enforcement point.
- **Refusing corpora for ZDR teams.** Rejected under the working default; q-candidate 1.
- **Tenant evidence in shared truth discovery, or tenant claims in shared partitions.** Rejected: poisoning, disclosure and shredding.
- **Managed connectors and authenticated crawling at C3.** Rejected: credential custody and per-tenant crawler identity are out of C3's size (`18_C4` OQ 8).
- **Façades that ignore every unknown field, or refuse every unknown field.** Rejected: silent semantic loss, or breaking common clients.
- **Deferring SC-031 by ADR.** Rejected: Q-33 and Q-45(f) rule full depth.

## Revisit trigger

- The operator rules q-candidates 1–3 of `69_X9` (ZDR × corpora; public bases' reach and the tenant-as-owner framing; `defaultCorpora` in `compat`) differently from the defaults.
- K3 or counsel finds a duty that requires `erasure` or `owner_request` to reach tenant uploads.
- The K1 mixed slice shows reserved slots or neutral features degrading public-intent quality beyond tolerance, or multi-corpus requests exceed 20% with RRF dilution (switch to a per-tenant DFS phase).
- Measured tenant populations differ from DI-X9-1…17 by more than 2× in total corpus documents, or the pool floor dominates pool cost (offload cold corpora).
- A cutover's `M_from` retirement is delayed by a corpus re-embed by more than one bake window.
- A dated probe (REQ-X8-1) records façade behaviour that contradicts §2 (ADR-076 item 7 applies).
- An enterprise contract requires SC-031 before S7 (re-tier by the operator).
- ≥ 3 tenants need per-end-user document ACLs, or credential-holding connectors.

- **Amended by:** ADR-080 (items 5, 10, 12–16; Q-46(e); Q-47(2), (4)–(8)): item 7: no hold defers a tenant's own document, corpus or team delete (purge and key destruction ≤ 24 h), and a document purge also removes stored job-output quotes ≤ 24 h with REQ-E5-24 receipts (class 35); item 6: `scope.tenant` binds timestamp pins only and tenant partitions keep no retained bases; item 9: document deletes during a home loss are accepted in us-east4 and merged at heal; item 1: a tenant fetch commits no observation or admission record and may read a fresh public copy; items 2 and 13: one pool node per region at S7, replicas, shards and dedicated nodes at S8; item 5: `lite` skips `defaultCorpora` with `CORPORA_SKIPPED` and refuses explicit `corpora`. Items 6–8 and 19–20 record Q-46(f)–(h) and Q-47(11)–(12) against items 7, 8, 5, 11 and 12 without text change.

- **Amended by:** ADR-081 (item 1; Q-50): item 7 as amended by ADR-080: no hold defers the hide, the purge or the DEK destruction, except that a copy under a legal preservation obligation is moved to the sealed legal-records store and re-encrypted under that store's key at seal time, so the DEK is still destroyed ≤ 24 h; the copy is never served and is destroyed when the obligation ends. (Item 2; Q-51): the dated probe in the revisit trigger runs only with the reference provider's written permission.
