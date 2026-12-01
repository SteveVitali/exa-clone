# Part XIII — End-to-end walkthroughs and failure drills

<!-- owner: O2; brief: docs/research/_meta/briefs/O2.md; plan: docs/spec_src/_plan/PLAN.md -->

## §XIII.0 How the walkthroughs work

**What a walk is.** A walk follows one concrete object through the composed system, hop by hop, against HLD v2 (§III.1). At each hop it names:
- the owning plane section that implements the hop;
- the contracts (CT) the hop produces and consumes;
- the invariants (INV) the hop has to keep;
- the freshness lanes (§III.5) the hop starts or ends.

Five walks cover the system's three paths and its removal path (§III.3). A sixth, walk (f), added at G4 (Q-47(16); ADR-080 item 24), covers the tenant-private corpus path (C3, §XI.3):

| Walk | Object | Paths exercised | Golden-test stages (REQ-X4-24, §XV.8) |
|---|---|---|---|
| (a) §XIII.1 | one URL, from discovery to a cited search result | write, read, Answer | S0 through Search, then S2 |
| (b) §XIII.2 | one entity, from a vendor row and a web page to an entity answer | KE write, read, Answer | S1, then S2 |
| (c) §XIII.3 | one Websets job, cancelled mid-flight | agentic | S3 |
| (d) §XIII.4 | one correction and one takedown | write, KE, removal | S0, S1, then S3 |
| (e) §XIII.5 | one embedding-model migration under live traffic | write, publication, read | (e1) MG-C0; (e2) S5 |
| (f) §XIII.9 | one tenant-private corpus document, from ingest to delete, with a cross-tenant canary | tenant write, read, tenant delete | S7 |

**Method** (`58_X1` §0.2).
- **Sources.** The walks were composed over the HLD v1 frame (Q-38). The convergence row X2 then dispositioned every item they found (65 consolidated items: 2 blockers, 34 majors, 29 minors), and HLD v2 carries the result.
- **Severity.** A *blocker* means the walk cannot complete as specified. A *major* means wrong money, wrong wire behaviour or a violated invariant would likely be built. A *minor* is wording, naming or a rare path.
- **Each walk section below gives:**
  - the scenario;
  - a hop table at phase granularity, with each hop's implementing section;
  - the items the walk found and the ADR that closed each;
  - the walk's REQs.
- **Ownership of the REQs.** They are end-to-end obligations, defined here and cited by the plane sections whose item 12 they exercise (§0.3 row 9). Where a walk REQ restates a component obligation, that component's section implements it and this Part asserts it end to end.

**As golden tests.** Each walk is an L5 golden-walk test (§XV.5) over the golden corpora (§XV.7):
- it emits a propagation stamp (CT-156) at every hop;
- it asserts each lane's start and end events against the lane targets;
- on failure, it reports the first blocking stage of the URL dossier (CT-355; §XII.2).

- **REQ-X1-01 (MUST)** `stage: S0` — stage derived: each walk runs at the stages REQ-X4-24 gives; walk (a) starts at S0. The five walks run as golden end-to-end tests in X4's harness. Each test emits propagation stamps (CT-156) at every hop and asserts the per-lane start and end events and targets given in its walk file:
   - (a) a canary URL in a controlled news sitemap, searched and cited;
   - (b) a fictional company from one vendor delivery plus one crawled page, with an Answer whose lineage reaches both observations;
   - (c) a Webset cancelled with ≥ 30 calls in flight;
   - (d) one two-token correction and one takedown with counter-notice;
   - (e) a reduced-scale embedding migration rehearsal through soak and rollback.

   It subsumes REQ-X1a-08, REQ-X1b-01, REQ-X1c-01 and REQ-X1d-11, and adds (e). *Acceptance:* the harness reports pass or fail per walk, lane timings, and on failure the dossier's first blocking stage (CT-355). *(source: `58_X1`)*
   - *Amended by ADR-080 item 24 (Q-47(16)):* walk (f) (§XIII.9) joins the golden walks at S7: (f) a canary document in a canary corpus (`X9-FX-3`), ingested, searched, deleted with a legal hold live, then searched for by other canary teams and public-only requests. Its report adds LT1, LT2, RM1 and LT3 per run, and the canary's hit count.

**Timings.** Lane sums in this Part are sums of per-lane targets. They are an upper bound, not a composed percentile, because per-segment quantiles are never added (ADR-059 item 4). Lane targets are §III.5's. Worksheet values are cited as `H:<line id>` (Appendix H).

## §XIII.1 Walk (a): one URL from discovery to a cited search result

**Scenario.** A news article arrives twice: as a news-sitemap entry (the fast path) and as a hub outlink. The two merge into one registry row. The article is fetched under a reserved generation, becomes an immutable observation, is derived on CPU, admitted to T0, embedded, built into a release and activated. An agent's `auto` Search (QC-07) returns it, and a `standard` Answer cites it.
- **Discovery to searchable.** LD2 plus L1i on the news fast path. The L1i fresh target is `H:slo_l1_fresh_p50_s` = 120 s p50 and `H:slo_l1_fresh_p99_s` = 300 s p99 (design point). Release cadence dominates the publication segment (§XIII.6, F5).
- **Read side.** `auto` allocates `H:bud_auto_sum` = 525 ms against a 1,000 ms p50 target (`H:slo_auto_p50`). Answer `standard` targets `H:slo_answer_p50` = 2,000 ms p50 (all scenarios, server-side).
- **Dossier coverage.** K2's URL dossier (CT-355) maps onto all 30 hops without residue (`58_X1` §1.1).

| Phase · hops | What happens | Contracts | INV | Lanes | Implemented in |
|---|---|---|---|---|---|
| Discovery and frontier · 1–5 | candidate → normalise, key, seen-test, admit → schedule → host readiness and robots verdict, never more permissive than `*` (Q-39(a)) → dispatch | CT-077, CT-078, CT-084, CT-089, CT-332, CT-333, CT-335, CT-079 | INV-187, INV-26 | LD2 starts | §IV.1, §IV.2, §IV.3 |
| Fetch and observation · 6–10 | permit under generation `g` → one outcome per checkout → P-OBS commit, ack after commit → outcome applied to the frontier | CT-090, CT-092, CT-074 | INV-12, INV-16, INV-1 | LD2 ends | §IV.4, §VI.1, §III.7 |
| Processing · 11–15 | doorbell and work descriptor → G-CPU derivations → docs append, content head, FC-1 → selection verdict (T0) → embed only admitted rows | CT-149, CT-135, CT-122, CT-016, CT-306 | INV-2, INV-24 | L1c | §VI.2, §V.1–§V.3, §VI.3, §VIII.2 |
| Publication · 16–19 | completion and cut → segments → manifest under fenced CAS → stage, release self-test, activate | CT-066, CT-075 | INV-12, INV-11 | L1i | §VIII.1, §VIII.3, §VIII.5, §III.7 |
| Read · 20–27 | gateway → result cache, then bind one read set `{region, R, K_R, C, E, M}` → classify → scatter with the deny filter before top-k → fuse → rerank → hydrate, highlights, entities → respond with the release token | CT-287, CT-290, CT-065, CT-222 | INV-11, INV-4, INV-10 | read budget | §XI.1, §IX.2, §IX.1, §IX.3–§IX.5 |
| Citation · 28–30 | ContextPack → synthesis with grounding verification per synthesis statement → impression feed and served-document aggregate | CT-242, CT-246, CT-247, CT-245, CT-088 | INV-5 | — | §IX.5, §X.1, §XII.2 |

**Items found and their dispositions.**
- Six majors and one minor (X1-G-03, -04, -05, -06, -07, -37, -42), all closed by convergence ADRs:
  - X1-G-03, the first fetch of never-fetched URLs: ADR-006;
  - X1-G-04 and -05, the `selection → doc_vec` edge and the outlinks edge: ADR-010;
  - X1-G-06, the meta `noindex` emission: ADR-049;
  - X1-G-07, one `doc_key`: ADR-008;
  - X1-G-42, the Q-39(d) warm tier: ADR-030.
- About 75 registered items were met and cited, not re-logged.
- Variants V1–V10 cover T2 landing, a new host, render, the second-region (us-east4) reader, `maxAgeHours: 0`, a syndicated duplicate, `noindex`, `ai-use=n`, home-region loss and a product primary subject.
  - *Amended by ADR-076 item 1 (Q-44(a)), with the cap lifted by ADR-080 item 1 (Q-46(a); `76_X14` A7):* in the syndicated-duplicate variant, collapse still runs before rank assignment, so the copy takes no rerank-window slot. `compat` then returns the cross-host copy as a separate result after its representative, with no per-key cap (Q-46(a); ADR-080), and `extended` returns one result with the copy in `alternates[]`. No response repeats a `doc_key` (INV-116 as amended).

- **REQ-X1a-01 (MUST)** `stage: S0` C2 defines the first-fetch value and order for never-fetched URLs within the discovery class, and the class and `lane_hint` rule for fast-path new URLs (X1a-G-1). *Acceptance:* a fixture of 10⁴ new candidates with known priors yields a deterministic dispatch order. Canary news-sitemap URLs meet LD2 p50 ≤ 2 min in a soak. *(source: `58_X1` walk `X1a`)*
- **REQ-X1a-02 (MUST)** `stage: S0` The E2 DAG carries the edge `selection → doc_vec`. E4's L1i hop budget includes a select hop with an allocation (`bud_l1_select`). G-EMB embeds only rows admitted at the current `verdict_gen` (X1a-G-2). *Acceptance:* in a replay, the embedded-docs rate equals admitted ∧ changed docs (± 1%). The L1i component metrics show the select hop. *(source: `58_X1` walk `X1a`; ADR-010)*
- **REQ-X1a-03 (MUST)** `stage: S0` E4's edge register includes `docs.outlinks → C1 intake` with transport, consumer class, effect key, partitioning by target vbucket, retention ≥ 7 days and a backpressure rule. CT-077 and CT-109 name it (X1a-G-3). *Acceptance:* a replayed outlinks batch has no second effect on the registry. Under RED, accepted link candidates are buffered, not dropped (INV-26, INV-63). *(source: `58_X1` walk `X1a`; ADR-010)*
- **REQ-X1a-04 (MUST)** `stage: S0` One definition of `doc_key` (per document URL after URL-level canonicalisation, immutable), with `cluster.canonical_doc_key` as the serving representative. `14_B3` D1 is amended (X1a-G-4). *Acceptance:* the identity-table lint finds one definition. A canonical re-election re-keys no `docs` row. *(source: `58_X1` walk `X1a`; ADR-008)*
   - *Subsumed by REQ-X1-06 (§XIII.6).*
- **REQ-X1a-05 (MUST)** `stage: S0` A parse-time robots directive (meta `noindex`, and `X-Robots-Tag` from the stored headers) writes a machine-basis `RemovalRequest` in the same commit as the docs append. D3 treats `noindex` as ineligible (X1a-G-5). *Acceptance:* a canary page with only a meta `noindex` never appears in any release's membership log (CT-356) as `add`, and RM1 is measured from `t_accept`. *(source: `58_X1` walk `X1a`; ADR-049)*
- **REQ-X1a-06 (SHOULD)** `stage: S0` One allocation of the publish segment: `bud_l1_commit` (cut wait), `bud_l1_publish` (P1 + build + manifest + CAS) and `bud_l1_activate` (P6), with one activation p50. REQ-G5-04 is restated (X1a-G-6). *Acceptance:* the worksheet's L1i allocation sums to ≤ 300 s with each hop in exactly one line. *(source: `58_X1` walk `X1a`; ADR-010)*
   - *Restates REQ-G5-04 (§VIII.5); the level is REQ-G5-04's (MUST), and one ticket discharges both (§0.2 subsumption).*
- **REQ-X1a-07 (SHOULD)** `stage: S7` — override: its acceptance needs `product` entities, which are C3 (SC-036, §I.8; C3 = S7); F5 may stub the warm-tier mechanism from S1; subsumed by REQ-X1-05. F5 specifies the warm tier that Q-39(d) introduces (placement, latency, `K_R` behaviour), and H5's `entities[]` join budget names it (X1a-G-7). *Acceptance:* a C3 fixture with product primary subjects reports join latency and `ke_partial` rate per tier. *(source: `58_X1` walk `X1a`; ADR-030)*
   - *Subsumed by REQ-X1-05 (§XIII.6).*
- **REQ-X1a-08 (MUST)** `stage: S0 (Answer clause at S2)` — override: Answer is S2 (REQ-X4-24: through Search at S0, then Answer at S2). An end-to-end **canary URL** test runs this walk continuously at v0 and at the design point: a controlled page is published and listed in a controlled news sitemap. Propagation stamps (CT-156) are recorded at every hop, and an agent query must return it and an Answer must cite it. *Acceptance:* LD2, L1c, L1i, the read-path budget and the Answer citation are reported per run. A miss returns the dossier's first blocking stage. *(source: `58_X1` walk `X1a`)*
   - *Subsumed by REQ-X1-01 (§XIII.0).*
- **REQ-X1a-09 (SHOULD)** `stage: S2` — override: CT-250 exists from the Answer stage (S2). K2's URL dossier gains a stage 13 "Citation" reading CT-250 (`SynthesisRecord`): cited or not, under which `cite_id`, with which verifier verdict. *Acceptance:* the dossier explains a dropped citation with a closed reason code. *(source: `58_X1` walk `X1a`)*
- **REQ-X1a-10 (MUST)** `stage: spec` — override: a constraint on HLD v2, a document (§0.1.4). X2 folds the HLD v1 R1–R3 reordering (Y8 X-2) and the lane additions (Y3-X4) into HLD v2, so that this walk's order is the canonical one. *Acceptance:* HLD v2 §4.3 [§III.1] matches §2 [§XIII.1] of this note hop for hop. *(source: `58_X1` walk `X1a`)*

## §XIII.2 Walk (b): one entity from a vendor row and a web page to an entity answer

**Scenario.** A firmographics vendor row (a fictional company: employee count, headquarters, a display-with-attribution licence) and the company's own "about" page meet **at entity resolution and nowhere earlier**, because claims never name entities.
- **The flow.** Truth discovery builds KE statements. KE serving commits a revision. FC-2 drives the entity-page renderer (CT-378; §VIII.5, ADR-026) into the document table. A web release records `ke_cut`. An Answer then cites the entity page and the source page under one read set, with lineage to both observations.
- **What the walk established.** KE-native callers (Resolve, Contents by id, Websets, Agent Monitors) see a fact after L8 + L9 + L10 + L6. Search and Answer bind `K_R = ke_cut`, so **every KE read inside Search and Answer adds L7 and activation**, not only the entity-page text (`58_X1` §1.2).

| Phase · hops | What happens | Contracts | INV | Lanes | Implemented in |
|---|---|---|---|---|---|
| Vendor leg · V1–V4 | delivery → acceptance and observation commit → record-subject mention and claims → group commit | CT-074 | INV-1, INV-16 | L8 (vendor class, ADR-059) | §VII.2, §VI.1 |
| Web leg · W1–W3 | page fetched → derived columns and FC-1 → claim extraction | CT-068 (FC-1) | INV-2, INV-24 | L8 | §IV.4, §VI.2, §III.8, §VII.2 |
| KE · K1–K3 | resolution joins both mentions to one entity → KE statements → commit, revision, `t_safe` | CT-187 (link roles) | INV-82, INV-91 | L9, L10, L6 | §VII.3, §VII.4, §VII.5 |
| Publication · P1–P3 | FC-2 → entity-page renderer → document table → read-side identity artefacts at `K_n` → the release records `ke_cut` and activates | CT-069, CT-378, CT-066 | INV-11, INV-17 | L7 | §VIII.5, §III.7 |
| Query · Q1–Q9 | gateway → bind `{R, K_R, E_min, M}` → QC-03 with an entity facet → web scatter in parallel with the KE branch at `K_R` → fuse and collapse → rerank within bands → hydrate, `entities[]`, ContextPack → synthesise and verify → response, billing, lineage | CT-065, CT-242 | INV-11, INV-5, INV-128 | read budget | §XI.1, §IX.1–§IX.5, §VII.5, §X.1 |
| Epilogue · R1 | the vendor licence lapses six months later | CT-071 | INV-4 | RM1 | §III.10, §XII.3 |

**Items found and their dispositions.**
- One blocker, X1-G-01 (the renderer had no owner). It is closed by ADR-026, which names G5 the renderer's owner and gives it CT-378.
- X1-G-09 (`ke_cut` frozen under a paced backfill): ADR-026.
- X1-G-08, -10, -11 and -12 (link roles, the attribute detector, the band-0 representative, the KE item kind in the ContextPack): ADR-027.
- X1-G-13 (removal reach into entity pages): ADR-049, using reconciliation D-R1 (§XIII.6).
- X1-G-43 and -65 (lane definitions and SLIs): ADR-059.
- X1-G-39 (naming): ADR-066.

- **REQ-X1b-01 (MUST)** `stage: S1` An end-to-end fixture: a vendor delivery plus a crawled page for one fictional company produce one entity. An Answer about it cites the entity page and the page, and its lineage resolves to both source observations. *Acceptance:* a golden-corpus test at the KE ladder stage, with a lineage query from the read-set token down to O-vendor and O4. *(source: `58_X1` walk `X1b`)*
   - *Subsumed by REQ-X1-01 (§XIII.0).*
- **REQ-X1b-02 (MUST)** `stage: S1` The entity-page renderer is a named component with an owner, a template registry (`render_version`), licence and dispute rules, a synthetic observation class, segmentation and embedding, a tier rule, and the progress rows from which `ke_cut` is computed (X1b-G-1). *Acceptance:* the X2 contract map lists CT-069's consumer with an owner, and a B2 row for the view (a) population exists. *(source: `58_X1` walk `X1b`; ADR-026)*
- **REQ-X1b-03 (MUST)** `stage: S1` A promotion whose FC-2 backfill takes days does not stop `ke_cut` from advancing for live revisions (X1b-G-2). *Acceptance:* a ρ = 0.1% replay keeps `now − K_R` under its alarm, and live L7 stays within target. *(source: `58_X1` walk `X1b`; ADR-026)*
- **REQ-X1b-04 (MUST)** `stage: S1` QC-03 on `lite` and `auto` detects (entity, attribute) pairs with a registry-bound, CPU-only attribute lexicon, or the routing table drops the KE branch there (X1b-G-3). *Acceptance:* the S-QC03 slice reports the band-0 rate and the wrong-predicate rate. *(source: `58_X1` walk `X1b`; ADR-027)*
- **REQ-X1b-05 (MUST)** `stage: S1` A band-0 KE item is a result whose `url`, `id`, `obs_id` and text all come from the entity page (X1b-G-4). *Acceptance:* a QC-03 fixture shows every returned result's text, highlights and `url` from one observation. *(source: `58_X1` walk `X1b`; ADR-027)*
- **REQ-X1b-06 (MUST)** `stage: S1` CT-242 carries a KE statement item kind with supports, licence flags and attribution. Answer citations honour `attribution_required` and REQ-F4-24 (X1b-G-5). *Acceptance:* a licensed-vendor fixture shows the attribution in citations and in `extended`, and no non-displayable support is cited. *(source: `58_X1` walk `X1b`; ADR-027)*
- **REQ-X1b-07 (MUST)** `stage: S1` One entity-link role vocabulary runs from F3 through G5 to H3 and H5, with `represents` emitted for the entity page and for at most one primary page per entity (X1b-G-6). *Acceptance:* a multi-page company fixture returns one collapsed result, and the other pages keep their own results with `entities[]`. *(source: `58_X1` walk `X1b`; ADR-027)*
   - *Subsumed by REQ-X1-06 (§XIII.6).*
- **REQ-X1b-08 (MUST)** `stage: S1` After a `vendor_withdrawal` (or noindex or policy) suppression, no entity-page text, highlight or pack segment quotes the withdrawn support once RM1 is acknowledged (X1b-G-7). *Acceptance:* a licence-lapse drill finds zero quotes of withdrawn values after `t_rm_eff`. *(source: `58_X1` walk `X1b`)*
- **REQ-X1b-09 (SHOULD)** `stage: S1` K2 measures L8, L9 and L10, and one vendor-lane definition (X1b-G-9). *Acceptance:* the lane dashboard lists them per region. *(source: `58_X1` walk `X1b`)*
   - *Subsumed by REQ-X1-08 (§XIII.6).*
- **REQ-X1b-10 (SHOULD)** `stage: spec` — override: a naming rule checked by the glossary lint (§0.1.4). The serving notes call the pinned KE item a "KE statement item" (X1b-G-8). *Acceptance:* a glossary lint. *(source: `58_X1` walk `X1b`; ADR-027)*
   - *Subsumed by REQ-X1-06 (§XIII.6).*

## §XIII.3 Walk (c): one Websets job with cancellation

**Scenario.** A team creates a Webset (`count: 100`, three criteria, one enrichment) and cancels it at t ≈ 120 s, with up to 48 calls in flight: 32 verifications plus 16 tool calls, the per-kind caps of ADR-045 item 1.
- **The contract chain.** The cancel path closes over twelve contracts, every hop owned (`58_X1` §1.3): CT-033 → CT-287 → CT-047 → CT-270/221/016 → CT-273/271 → CT-277 → CT-043 → CT-274/060.
- **The mechanism** (ADR-044):
  - the cancel event commits before the acknowledgement;
  - every later step commit is fenced on `state ∈ {queued, running}` at the expected `state_version`;
  - in-flight external streams are aborted;
  - late results become unbilled orphan verdicts;
  - the invoice is the set of steps whose commit preceded the cancel `seq` (INV-138).
- **What survives.** Items, their events, committed verdicts and `unclear` candidates.

| Phase · hops | What happens | Contracts | INV | Clock and SLIs | Implemented in |
|---|---|---|---|---|---|
| Create · A1–A2 | edge admission in `websets` class → adapter → create transaction (`Idempotency-Key`, the first envelope chunk from the lease broker) | CT-287, CT-290, CT-045, CT-047, CT-379 | INV-6, INV-146, INV-16 | — | §XI.1, §X.4, §X.3 |
| Run · A3–A7 | claim and plan → discover (H2 at job criticality, KE cursors, Resolve) → criteria verification (cascade, ContextPack, `generate`, live fetch under Q-39(a)) → accept, stream, deliver → enrich | CT-221, CT-270, CT-016, CT-072, CT-242 | INV-133, INV-187 | first item p50 ≤ 30 s | §X.3, §IX.2, §VII.5, §VI.3, §IV.6 |
| Cancel · B1–B3 | cancel admitted in `jobs-control` → one team-shard cancel transaction appends `cancel_requested` to every non-terminal child → acknowledgement → fence | CT-033, CT-037, CT-047 | INV-12, INV-16 | cancel ack p99 ≤ 1 s (`t_job`) | §XI.1, §X.4 |
| Propagate and settle · B4–B5 | abort the gateway's streams, H2 work, child jobs, KE cursors and C6 fetches by cancel id → late results become orphans; an uncertain job attempt's reservation is `held` | CT-016, CT-072, CT-271 | INV-135, INV-139 | abort p99 ≤ 5 s; zero dispatches after cancel | §X.4, §VII.5, §IV.6, §VI.3 |
| Terminal · B6–B7 | terminal state, slot freed → envelope settled → step metering → terminal webhooks, at least once | CT-043, CT-271, CT-273, CT-274, CT-060 | INV-138, INV-16, INV-6 | terminal p99 ≤ 6 s | §X.4, §XI.1, §XII.4 |
| After · C1–C2 | what persists and keeps acting on it; retention, reconciliation, DR restore | CT-047, CT-035 | INV-4, INV-12 | — | §X.3, §XII.2 |

**Items found and their dispositions.** Nineteen walker items: no blocker, seven majors and twelve minors. Money and wire are the weak edges.
- **ADR-043 (Websets money)** closes X1-G-20, -23, -24 and -48. Its decisions:
  - the envelope is min(per-search ceiling, key budget remaining, team available), leased in rolling ≤ 60 s chunks;
  - one billed unit, `websets.search`: one discovery sub-query;
  - one stop-cause table;
  - the `HOME_OUTAGE` allowance.
- **ADR-040** closes X1-G-21, the `exposed` clamp on running jobs.
- **ADR-044 (cancellation)** closes X1-G-25, -26, -49 … -56.
- **ADR-045** closes X1-G-41 (the step metering id).
- **ADR-003** closes X1-G-22 (job-originated live fetches under Q-39(a)).

- **REQ-X1c-01 (MUST)** `stage: S3` The end-to-end cancel test passes. Cancel a Webset at t ≈ 120 s with ≥ 30 calls in flight: ack ≤ 1 s p99; zero dispatches after the cancel `seq`; invoice = the steps with `seq` < the cancel `seq`; items, verdicts and `unclear` candidates retained; envelope settled; `maxConcurrent` slot freed at p99 ≤ 6 s; terminal webhooks delivered at least once. *Acceptance:* an X4 golden scenario built on this walk (§1, §6 [§XIII.3]). *(source: `58_X1` walk `X1c`; ADR-044)*
   - *Subsumed by REQ-X1-01 (§XIII.0).*
- **REQ-X1c-02 (MUST)** `stage: S3` A Websets job's envelope is `min(per-search ceiling, key budget remaining, team available)`, leased in rolling chunks of ≤ 60 s of spend, with the ceiling priced by K4 (CT-372). Reaching the ceiling is a typed stop distinct from `out_of_credits` (X1c-G-1). *Acceptance:* two concurrent hard searches plus synchronous traffic on one balance; none is refused while the balance is positive. *(source: `58_X1` walk `X1c`; ADR-043)*
- **REQ-X1c-03 (MUST)** `stage: S3` Per-step key revalidation enforces CT-052's state machine on running jobs. On `exposed`, the job's remaining envelope is capped at the clamp's remaining daily allowance within one step or 60 s. On `revoked`, the job stops with log-ordered billing (X1c-G-2; Q-39(b)). *Acceptance:* mark the creating key `exposed` during a 30-minute search; spend after the mark ≤ the clamp. *(source: `58_X1` walk `X1c`; ADR-040)*
   - *Amended by ADR-040 item 2 (Q-39(b)):* "the clamp's remaining daily allowance" reads "the remaining clamp allowance, `min(plan_floor_usd, $5)` counted from `t_exposed`"; the allowance is one total for the exposure window, not a daily amount (§XII.3.2 REQ-K3-26).
- **REQ-X1c-04 (MUST)** `stage: S3` A job-originated live fetch (a URL not named in the customer's request) obeys the user-token group if present, otherwise `*`, and is never more permissive than `*` (X1c-G-3; Q-39(a)). *Acceptance:* a Stage 2 fetch on a C3-FD-3 host (`* Disallow /`) is not made. *(source: `58_X1` walk `X1c`)*
- **REQ-X1c-05 (MUST)** `stage: S3` Cancel, stop and delete on every job surface are admitted in J1's `jobs-control` class, which creates cannot exhaust (X1c-G-4). *Acceptance:* saturate Websets creates at the team limit; the cancel is admitted. *(source: `58_X1` walk `X1c`; ADR-043)*
- **REQ-X1c-06 (MUST)** `stage: S3` A Webset cancel is one team-shard transaction that appends `cancel_requested{op_id, reason}` to every non-terminal child before the acknowledgement. A concurrent create commits strictly before (and is cancelled) or after (and runs). CT-037 states that monitors keep firing (X1c-G-5). *Acceptance:* a create-vs-cancel race test; a cancel with five children acknowledged ≤ 1 s p99. *(source: `58_X1` walk `X1c`; ADR-044)*
- **REQ-X1c-07 (MUST)** `stage: S3` One table maps every internal Websets stop cause (user search cancel, Webset cancel, delete, out of credits, ceiling, credential revoked, service-side failure) to the compat wire (status, `canceledReason` or its absence, `costDollars`) and to an extended reason, with B1 D6(iv)'s billing (X1c-G-7). *Acceptance:* a table-driven lifecycle test per cause; compat schema validation (INV-18). *(source: `58_X1` walk `X1c`; ADR-043)*
- **REQ-X1c-08 (MUST)** `stage: S3` P1 and P3 are conditional on `state ∈ {queued, running}` at the expected `state_version`, not merely a non-terminal state (X1c-G-8). *Acceptance:* inject a P1 during `cancelling`; it is refused. *(source: `58_X1` walk `X1c`; ADR-044)*
- **REQ-X1c-09 (SHOULD)** `stage: S3` CT-016 `generate` honours the ExecContext cancel id between decode steps, and I4 declares outstanding attempts held at cancel + 5 s and goes terminal (X1c-G-9). *Acceptance:* `cancelling → cancelled` p99 ≤ 6 s with self-hosted Stage 2 calls in flight. *(source: `58_X1` walk `X1c`; ADR-044)*
- **REQ-X1c-10 (SHOULD)** `stage: S3` CT-072 gains `release(cursor)`. I4's cancel propagation releases the job's open KE cursors and cancels its C6 fetches by cancel id (X1c-G-10). *Acceptance:* a job's open cursors fall to zero ≤ 5 s after terminal. *(source: `58_X1` walk `X1c`; ADR-044)*
- **REQ-X1c-11 (SHOULD)** `stage: S3` Completed orphan verdicts enter the Webset's verdict ledger as unbilled, reusable verdicts, and never create items (X1c-G-11). *Acceptance:* cancel, then append with identical criteria; no verification calls for orphan-verified candidates; the invoice is unchanged. *(source: `58_X1` walk `X1c`; ADR-044)*
- **REQ-X1c-12 (MUST)** `stage: S3` The billable `websets.search` unit is defined (a discovery sub-query, not every H2 execution) and priced so that Exa's two documented usage examples replay within their published search counts (X1c-G-13). *Acceptance:* replay 454 → 100 and > 6,000 → 19; billed searches ≈ 3 and ≈ 71. *(source: `58_X1` walk `X1c`; ADR-043)*
   - *Amended (O4 review, Appendix E):* "Exa's two documented usage examples" reads "two reference fixtures, 454 candidates → 100 items and > 6,000 candidates → 19 items, labelled DISCLOSED (E1; S-014, 2026-11-17; CL-104)". The source is a vendor blog post, not documentation, so the fixtures calibrate the unit and are not a performance commitment (§0.1.3).
- **REQ-X1c-13 (MUST)** `stage: S3` Enrichment cancel keeps completed cells and marks unfinished ones `canceled`. Enrichment delete removes all results. REQ-I3-01's acceptance is reworded to delete (X1c-G-16). *Acceptance:* the enrichment lifecycle suite under both operations. *(source: `58_X1` walk `X1c`; ADR-044)*
- **REQ-X1c-14 (MUST)** `stage: S3` An `override` search stages membership changes as an epoch committed atomically at completion and discarded on cancel, so INV-133 is evaluated against exactly one criteria set (X1c-G-17). *Acceptance:* cancel at any point mid-override; every live item satisfies exactly one criteria set, the previous one before the switch and the new one after it. *(acceptance as amended by ADR-044 item 8)* *(source: `58_X1` walk `X1c`; ADR-044)*
- **REQ-X1c-15 (SHOULD)** `stage: S3` K2 carries cancel SLIs (ack p99, abort p99, dispatches after the cancel = 0, work-after-cancel tokens) and the I4 cancel drill in CT-360 (X1c-G-15). *Acceptance:* the SLIs are on the job dashboard; the drill has run once per quarter. *(source: `58_X1` walk `X1c`)*
   - *Subsumed by REQ-X1-08 (§XIII.6).*
- **REQ-X1c-16 (SHOULD)** `stage: S3` A DR restore of a job store brings every restored non-terminal job back held, not resumed, until it is reconciled (X1c-G-18). *Acceptance:* restore with a cancel acknowledged in the last 5 min; no spend after the restore. *(source: `58_X1` walk `X1c`; ADR-044)*
- **REQ-X1c-17 (SHOULD)** `stage: S3` CT-035 names the events emitted at search cancel, Webset idle and Webset deletion, with their compat payloads, from the reference's documented 19-type enum (X1c-G-14; as amended by ADR-081 item 2). *Acceptance:* an event-type conformance test. *(source: `58_X1` walk `X1c`; ADR-044)*
   - *Discharged from the reference's event-types documentation (S-061, S-1036, retrieved 2026-11-30; ADR-044 §9 contradicted; ADR-076 item 6):* compat emits Exa's `webset.search.canceled` (`data` = `WebsetSearch`), `webset.idle` and `webset.deleted` (`data` = Webset), each carrying the full resource; CT-035 lists all 19 event names.
- **REQ-X1c-18 (SHOULD)** `stage: S3` CT-271 uses one reservation-state vocabulary shared by J1 and I4 (`pending → posted | voided`; `held` only for uncertain COGS) (X1c-G-12). *Acceptance:* the hourly J1–I4 reconciliation compares like with like. *(source: `58_X1` walk `X1c`)*
   - *Subsumed by REQ-X1-06 (§XIII.6).*
- **REQ-X1c-19 (MUST)** `stage: S3` A job step's metering event id is `H(I4, jobId, stepId, unit)`. J1's highest-stage-per-request collapsing applies to synchronous requests only (X1c-G-19). *Acceptance:* a 200-step job meters 200 distinct events; a re-emitted step's event dedupes; a cancel mid-job meters exactly the steps before the cancel `seq`. *(source: `58_X1` walk `X1c`; ADR-045)*
   - *Subsumed by REQ-X1-06 (§XIII.6).*

## §XIII.4 Walk (d): one correction and one takedown

**Scenario.**
- **Correction (walk A).** A first-party page corrects its chief executive's name, an edit of a few tokens, so a *cosmetic* change by near-duplicate hashing. It rides the ordinary change path, because no contract owns "a correction". When each surface shows the fix is the per-surface freshness table (§XIII.6.1).
- **Takedown (walk B).** A copyright notice names one URL, the canonical of a 40-mirror cluster. The notice runs RM0 (decision), RM1 (suppressed at every enforcement point, about 19 of them) and RM2 (purged and verified). Capacity is never the constraint; human review is (`58_X1` §1.4).

| Phase · hops | What happens | Contracts | INV | Lanes | Implemented in |
|---|---|---|---|---|---|
| A1–A3 | change signal → frontier and scheduler → fetch → observation commit | CT-086, CT-074 | INV-1, INV-12 | LR1 | §IV.1, §IV.2, §IV.4, §VI.1 |
| A4–A6 | processing and content head (cosmetic class) → web publication (lexical carry; the observation pointer moves) → reads during the correction interval | CT-068, CT-066 | INV-2, INV-153 | L1c, L1i | §VI.2, §V.3, §VIII.1, §VIII.5, §IX.2 |
| A7–A11 | FC-1 → extraction with the block-level change gate on every text change → resolution → truth (erratum rule) → KE commit | CT-068, CT-191 | INV-24, INV-91, INV-72 | L8, L9, L10, L6 | §III.8, §VII.2–§VII.5 |
| A12–A14 | entity page and dedicated index (FC-2, FC-4) → jobs, Websets, Monitors → observability | CT-378, CT-268 | INV-5 | L7 | §VIII.5, §X.3, §XII.2 |
| B1–B3 | intake → review and decision → suppression record and deny epoch | CT-361, CT-362, CT-071 | INV-181 | RM0 | §XII.3, §III.10 |
| B4 | fan-out to every enforcement point, including derived copies (entity pages, ContextPack segments, stored job outputs, novelty memory, seed vectors) | CT-071, CT-155 | INV-4 | RM1 | §III.10, §VI.4, §IX.2–§IX.5, §VIII.5, §X.4 |
| B5–B7 | purge planning over the copy-class registry → execution → verification, with the citation-index watermark | CT-160, CT-161, CT-162, CT-163, CT-376 | INV-52, INV-68 | RM2 | §VI.5, §X.4 |
| B8–B10 | counter-notice → lift → re-fetch within the basis' deadline → long tail; basis variants | CT-071, CT-086 | INV-29, INV-4 | L1i | §XII.3, §IV.1 |

**Items found and their dispositions.**
- No blocker. The items are X1-G-13 (merged with walk b), X1-G-14 … -19, -38, -42, and -44 … -47.
- **Removal reach into derived copies** (X1-G-13, -15, -16, -38, -44, -45): ADR-049. The rule:
  - field-level filtering by `support_sources` where provenance exists, otherwise whole-artifact suppression;
  - copy classes 31–34 registered in the copy-class registry (CT-161, §VI.5.5), which enumerates every class REQ-X1d-05's receipt and RM2 verification range over;
  - the I4 citation index (CT-376, §X.4) gives the class-21 purge receipt its watermark.
- **The lift path** (X1-G-14): ADR-050.
- **Corrections** (X1-G-18, -19, -46, -47): ADR-051. Its rules:
  - an erratum rule in truth discovery;
  - origin-latest voting in copy groups;
  - a value-correction intake (CT-377) limited to a recrawl and a review item;
  - re-delivery keyed on a content-key change.
- **The block-gate precondition** (X1-G-17): ADR-031.

- **REQ-X1d-01 (MUST)** `stage: S1` — override: F2 is S1. F2 evaluates its block-level change gate on every FC-1 upsert whose text artifact key changed, whatever D3's change class. Claim extraction runs for every changed relevant block. *Acceptance:* a two-token correction fixture (cosmetic class) yields a committed retraction and a new claim within L8. *(source: `58_X1` walk `X1d`; ADR-031, ADR-051)*
- **REQ-X1d-02 (MUST)** `stage: S1` — override: F4 is S1. F4 has an erratum rule. When the same `source_key` retracts v_old and asserts v_new for one slot within one block lineage, v_old from that source is ranked `deprecated` with `rule = correction` and gets no inferred historical interval. *Acceptance:* the as-of fixture — a valid-time read for last month at current transaction time returns v_new or `unknown`, never v_old; a transaction-time read before the commit still returns v_old. *(source: `58_X1` walk `X1d`; ADR-051)*
- **REQ-X1d-03 (MUST)** `stage: S1` — override: KE-rendered documents are S1. KE-rendered documents (view a, view d) never serve a citation, or a value whose only supports are suppressed, beyond RM1. *Acceptance:* suppress a source cited on an entity page; within RM1 p99 the page carries neither the citation nor a source-only value. *(source: `58_X1` walk `X1d`; ADR-049)*
- **REQ-X1d-04 (MUST)** `stage: S0` A lifted suppression returns the URL to the frontier. C1 has a `lifted → admitted` transition driven by the CT-071 lift, and a `RecrawlRequest` reason carries the basis' lift deadline. *Acceptance:* a counter-notice fixture is re-fetched within its deadline and re-served after L1i, with no un-purged bytes. *(source: `58_X1` walk `X1d`; ADR-050)*
- **REQ-X1d-05 (MUST)** `stage: S3` — override: the I4 runtime is S3. I4 owns a citation index `(doc_key | entity_id) → (team, job_id, item_id)` with a published watermark, under its own CT. The class-21 purge receipt requires `watermark ≥ t_rm_accept`. *Acceptance:* a purge of a cited source completes its class-21 receipt, and the enumeration matches a brute-force scan of a test job store. *(source: `58_X1` walk `X1d`; ADR-049)*
- **REQ-X1d-06 (MUST)** `stage: S3` — override: I3 is S3. I3's novelty memory (summary vectors and stored summaries) is a registered copy class with a purge mechanism keyed by `(monitor_id, doc_key)`. *Acceptance:* the weekly canary purge proves the canary absent from monitor stores by day 30. *(source: `58_X1` walk `X1d`; ADR-049)*
- **REQ-X1d-07 (SHOULD)** `stage: S3` — override: stored job outputs exist from S3. Redaction in stored job outputs is defined per basis:
   - takedown removes quotes and citations;
   - erasure also hides derived fields whose only support is the erased source.

   *Acceptance:* paraphrase and derived-field fixtures under both bases. *(source: `58_X1` walk `X1d`; ADR-049, ADR-052)*
- **REQ-X1d-08 (SHOULD)** `stage: S1` — override: the outcome is an F4 review item (S1). A value-correction intake exists (CT to be assigned). Its outcomes are limited to a `RecrawlRequest` of the named sources and an F4 review item. *Acceptance:* an owner report on an unchanged page produces one recrawl and one review item, and no statement version is written without new evidence. *(source: `58_X1` walk `X1d`; ADR-051)*
- **REQ-X1d-09 (SHOULD)** `stage: S3` — override: I3 Monitors are S3. Monitor re-delivery under `redeliverMaterialUpdates` keys on a content-key change that passes the story-novelty check, not on D3's material class. *Acceptance:* a cosmetic correction fixture is re-delivered with the option on, and never with it off. *(source: `58_X1` walk `X1d`; ADR-051)*
- **REQ-X1d-10 (SHOULD)** `stage: S0` Find Similar with a suppressed seed returns a request-level `SOURCE_NOT_AVAILABLE` and never reads the seed's stored vector. *Acceptance:* the response-shape diff matches an unreachable seed. *(source: `58_X1` walk `X1d`; ADR-049)*
- **REQ-X1d-11 (MUST)** `stage: S0` Both walks run as end-to-end golden tests in X4's harness, with per-lane timings asserted against §1.3 and §2.2 B4 [§XIII.4]. *Acceptance:* the harness reports each lane's start and end events for one correction and one takedown. *(source: `58_X1` walk `X1d`)*
   - *Subsumed by REQ-X1-01 (§XIII.0).*

## §XIII.5 Walk (e): one embedding-model migration under live traffic

**Scenario.** Space A is replaced by space B over `H:served_docs` = 10¹¹ served documents (`H:vectors_total` = 1.06×10¹¹ vectors) and two regions, at `H:exec_peak` = 11,151 executions/s peak (design point). The freshness lanes keep their targets throughout.
- **The controller.** One fenced migration controller (CT-157) drives `proposed → expanding → backfilling → verifying → cutting_over → baking → contracting` (§VI.5).
- **Cost and duration.** On ADR-017's schedule the lifecycle is `H:migration_lifecycle_h` = 247 h, at `H:migration_lifecycle_usd` = $1.32M at price book v2 (GCP, ADR-075; design point). The walk's own ≈ 197 h and ≈ $1.55M predate ADR-017 and ADR-071 item 4, and the worksheet (v3, both lines unchanged in v4) supersedes them.
- **What kept its invariants.** The streaming half and the fences: dual-write from C0, keyed backfill, the binding condition, runtime certificates, closure checks, and the typed encoder generation on the read path.
- **What did not compose as walked.** The cutover hop. T0 in place does not fit in RAM: B's T0 views take `H:t0_space_bytes_per_doc` = 4,640 bytes per document, the blocker X1-G-02. The T2 rolling swap broke `h_min`. Publication while the regions serve different spaces was unspecified.

| Hop | t (relative) | What happens | Contracts | INV | Implemented in |
|---|---|---|---|---|---|
| W0–W1 | −weeks | bake-off; impact plan naming the dual-write pool and rate; approval; capacity booking | CT-157, CT-372 | INV-6 | §VI.5, §VI.3, §XII.4 |
| W2–W3 | from 0 | expanding; streaming dual-write keyed by `H(space_id, input_digest)`; a changed page is embedded in both spaces | CT-016, CT-306 | INV-2, INV-66, INV-67 | §VI.3, §VI.4, §VIII.2 |
| W4–W7 | backfill | codebooks; T0 backfill and gate; T1; T2; shadow build and staging of B's segments | CT-345, CT-066 | INV-59, INV-161 | §VIII.3, §VIII.5, §XII.1 |
| W8 | verifying | dark reads outside the response path; parity; the K1 suite on the space-change frame | CT-345 | INV-173, INV-108 | §XII.1, §IX.1 |
| W9–W10 | home cutover | a structural release carrying both generations' vector views; per-replica residency before activation; the first query on B binds one model set | CT-066, CT-134, CT-065 | INV-11, INV-164, INV-154 | §VIII.5, §IX.2, §III.6 |
| W11–W12 | soak, second-region cutover | the regions bind different model sets while data releases continue every Δ; KE entity vectors follow | CT-066, CT-134 | INV-10, INV-11 | §VIII.5, §III.13, §VII.5 |
| W13–W15 | bake → contract | 72 h bake with a warm rollback target; contract and retire; removal across generations | CT-134, CT-071 | INV-12, INV-4, INV-68 | §VI.5, §III.10 |

**Items found and their dispositions.** Nineteen walker items, including blocker X1-G-02.
- **ADR-016 (cutover per region, tier and replica)** closes X1-G-02, -27 … -30, -32 and -63. Its rules:
  - releases carry both generations' views;
  - T0 stages on a temporary replica group;
  - T2 swaps under an explicit transition binding rule, or declares a `degraded` period;
  - CT-134 gains a post-cutover slot.
- **ADR-017 (capacity, gate time and evaluation frames)** closes X1-G-33 … -36 and -58 … -61.
- **ADR-018 (read-set model-set consistency)** closes X1-G-31, -57 and -64.

- **REQ-X1e-01 (MUST)** `stage: S3` The structural-release headroom check (REQ-G5-22) counts every space-dependent byte of a vector view per tier: codes, rescoring vectors and passage vectors. *Acceptance:* the T0 encoder-switch plan selects a non-in-place strategy at 4,640 of 7,726 B/doc. *(source: `58_X1` walk `X1e`; ADR-016)*
   - *Subsumed by REQ-X1-07 (§XIII.6) as its acceptance set.*
- **REQ-X1e-02 (MUST)** `stage: S3` Every switch strategy that removes the old generation from a replica states the binding rule for the transition: h_min per generation, hot-window servability (INV-164) and hedge targets. Otherwise it declares and alarms a `degraded` window. *Acceptance:* 3-replica and 2-replica rolling-swap drills never bind below h_min undisclosed. *(source: `58_X1` walk `X1e`; ADR-016, ADR-034)*
   - *Subsumed by REQ-X1-07 (§XIII.6) as its acceptance set.*
- **REQ-X1e-03 (MUST)** `stage: S5` — override: two regions binding different model sets is walk (e2), S5 (REQ-X4-24). CT-066 specifies how a release carries two generations of a vector view while regions bind different model sets (soak, bake, rollback set), including residency per region and per bindable view. *Acceptance:* a soak fixture in which home binds M_B, the second region binds M_A, data releases continue every Δ, and no replica activates a release whose bindable views are not resident. *(source: `58_X1` walk `X1e`; ADR-016)* *Amended by ADR-074*
   - *Subsumed by REQ-X1-07 (§XIII.6) as its acceptance set.*
- **REQ-X1e-04 (MUST)** `stage: S5` — override: the second region's cutover is walk (e2), S5 (REQ-X4-24). CT-134 expresses a post-cutover, dual-maintained old generation, scoped by tier, whose outputs pass the binding condition until the bake closes. *Acceptance:* a bake fixture binds A's T0 vectors after cutover and rejects A's T2 vectors after the second region's cutover. *(source: `58_X1` walk `X1e`; ADR-016)* *Amended by ADR-074*
   - *Subsumed by REQ-X1-07 (§XIII.6) as its acceptance set.*
- **REQ-X1e-05 (MUST)** `stage: S5` — override: "last regional cutover" needs a second region, S5 (REQ-X4-24). A generation that serves any region keeps fresh-class write priority until its last regional cutover. *Acceptance:* a GPU-backlog drill during the soak keeps second-region T0 update holds within steady-state bounds. *(source: `58_X1` walk `X1e`; ADR-016)* *Amended by ADR-074*
   - *Subsumed by REQ-X1-07 (§XIII.6) as its acceptance set.*
- **REQ-X1e-06 (MUST)** `stage: S3` The impact plan's capacity plan (REQ-E3-22) names the pool and price-book rate for dual-write in every hour from C0 to contract (REQ-K4-18). *Acceptance:* the impact-plan schema check rejects a plan with an unowned dual-write interval. *(source: `58_X1` walk `X1e`; ADR-017)*
- **REQ-X1e-07 (MUST)** `stage: S3` The migration timeline budgets K1 gate wall time, including human-labelled diffs, for each staged gate and for `verifying`. The capacity booking either covers those hours or records an explicit idle or speculative policy. *Acceptance:* a runbook rehearsal records gate wall times against the plan. *(source: `58_X1` walk `X1e`; ADR-017)*
- **REQ-X1e-08 (MUST)** `stage: S3` K1 names the frame used for space-change gates and its cost. *Acceptance:* each gate record (CT-345) lists frames with their `space_id`s, and the staged gates compare A and B over the same document versions. *(source: `58_X1` walk `X1e`; ADR-017)*
- **REQ-X1e-09 (MUST)** `stage: S3` Dark reads and shadow execution follow one eligibility rule and one serving path. *Acceptance:* the eligibility lint finds no dark read on traffic that K1's shadow rule excludes. *(source: `58_X1` walk `X1e`; ADR-017)*
- **REQ-X1e-10 (MUST)** `stage: S3` No retrieval execution encodes the query in two spaces for one response. Dark reads run outside the response path (amends REQ-H1-05, REQ-H1-20 and DI-317). *Acceptance:* a plan audit across a migration window finds one encode per execution. *(source: `58_X1` walk `X1e`; ADR-018)*
- **REQ-X1e-11 (MUST)** `stage: S3` M_B's `RouterRelease` (B exemplars, recalibrated scalars) and, at C1, B's `FusionPolicy` α each carry a P-class gate record before the cutover release. *Acceptance:* the manifest checker refuses M_B without them, or records the declared fallback. *(source: `58_X1` walk `X1e`; ADR-018)*
   - *Level raised from SHOULD to MUST by ADR-018 (item 2).*
- **REQ-X1e-12 (MUST)** `stage: S3` A model set named by a rollback target inside an open bake stays `servable ∧ floor_met` in every region until the bake closes. *Acceptance:* a rollback drill at hour 70 of the bake activates without warm-up. *(source: `58_X1` walk `X1e`; ADR-017)*
- **REQ-X1e-13 (SHOULD)** `stage: S8 (simulation at S3)` — override: failure-domain staging exists only with N > 1 domains (§0.1.4). Model-set switches reconcile REQ-K2-16 (failure-domain staging) with INV-11, for example by binding a per-request fraction under OQ-161. *Acceptance:* a staged-switch fixture halts at the first domain on an injected 6× burn. *(source: `58_X1` walk `X1e`; ADR-016)*
   - *Subsumed by REQ-X1-07 (§XIII.6) as its acceptance set.*

## §XIII.6 What only the composition shows: cross-walk findings and dispositions

The eight findings below appear only when the walks are read together (`58_X1` §2). HLD v2 keeps HLD v1's shape. The work was reconciliation, not redesign.

| # | Finding | Consequence in this spec |
|---|---|---|
| F1 | The shape composes. Every hop has an owner and a contract, except the edges in F3. INV-2 was kept on all five walks | HLD v2 = HLD v1's shape plus row amendments (§III.1) |
| F2 | INV-4 fails through what the deny set never sees: derived or rendered copies probed on their own key, a parse-time directive with no emission edge, an unowned index on the purge path. It never fails through the deny set itself | one removal-reach rule (REQ-X1-04; ADR-049) |
| F3 | Unowned edges are the dominant gap class: the renderer, `docs.outlinks → C1`, `noindex → removal`, `selection → doc_vec`, the citation index, the FC-1 `withdraw` emitter, the dual-write pool | edge completeness (REQ-X1-03, §III.15) |
| F4 | `doc_key` drift splits the walkers, and the takedown's literal scope depends on its resolution | one `doc_key` per member document (ADR-008; §III.4) |
| F5 | The release lineage is the composition's spine. Δ, `ke_cut` and one lineage bound walks a, b, d and e | a change to CT-066 is a five-walk change (§VIII.5) |
| F6 | KE freshness inside Search rests on the renderer, and `K_floor` is squeezed by a frozen `ke_cut` and by unreleased cursors | the renderer is owned (ADR-026); one `K_floor` budget (REQ-X1-09) |
| F7 | Each Q-39 ruling applies on the walks, and (a), (b) and (d) each had one uncovered case | enforcement points per path (REQ-X1-11; ADR-003, ADR-040, ADR-030) |
| F8 | The admission gate's position sizes the migration's dual-write. Embedding before admission would multiply both the steady line and the dual-write | embedding follows admission (REQ-X1a-02; ADR-010) |

**Decision clusters** (`58_X1` §3.5) **and their closing ADRs.**

| Cluster | Items | Closed by |
|---|---|---|
| DC-1 Migration cutover | X1-G-02, -27, -28, -29, -30, -32 | ADR-016 |
| DC-2 Removal reach into derived copies | X1-G-06, -13, -15, -16, -38, -44, -45 | ADR-049 |
| DC-3 KE → web seam | X1-G-01, -08, -09, -11, -12 | ADR-026, ADR-027 |
| DC-4 Identity and vocabulary | X1-G-07, -08, -39, -40, -41 | ADR-008, ADR-066, ADR-045 |
| DC-5 Websets money | X1-G-20, -21, -23, -24 | ADR-043, ADR-040 |
| DC-6 Corrections | X1-G-17, -18, -19, -46, -47 | ADR-031, ADR-051 |
| DC-7 Migration capacity and gates | X1-G-33 … -36, -04 | ADR-017, ADR-010 |

**Reconciled walker proposals.**
- **D-R1, removal reach for KE-rendered documents.** The field-level hydration filter is the authority wherever the renderer records per-field `support_sources`. Whole-page suppression is the fallback where provenance is absent. A priority re-render inside RM1 is hygiene.
- **D-R2, `doc_key`.** The reading of REQ-X1a-04 is adopted.
- **D-R3, measurement.** The SLI requests of walks b and c merge into REQ-X1-08. The lane-definition half goes to §III.5 (ADR-059).

**Requirements.**

- **REQ-X1-02 (MUST)** `stage: spec` X2 dispositions every X1-G item. Blockers and majors get an ADR or a register resolution before Y13 carries HLD v2. Minors get at least an owner-assigned register row with a status. *Acceptance:* each of the 65 ids appears in X2's output with an owner and a status other than "open, unowned". Y13 cites the ADRs for X1-G-01 and X1-G-02. *(source: `58_X1`)*
- **REQ-X1-04 (MUST)** `stage: S1` — stage derived: each derived class at the stage that creates it (entity pages S1, ContextPack S2, stored job outputs and novelty memory S3). Removal reach for derived copies (DC-2; D-R1):
   - every artifact that renders, quotes, summarises or embeds another document's content records its `support_sources`. This covers entity pages, view (d) documents, ContextPack segments, stored job outputs, novelty memory and stored seed vectors;
   - the artifact is filtered against the current deny epoch at read time, field by field where per-field provenance exists;
   - an artifact without per-field provenance is suppressed whole while any support is suppressed.

   It reconciles REQ-X1b-08 with REQ-X1d-03 and frames REQ-X1a-05, REQ-X1d-05, REQ-X1d-06, REQ-X1d-07 and REQ-X1d-10. *Acceptance:* a suppression canary per derived class (REQ-K2-08 extended) resurfaces zero times after RM1 p99 ≤ 15 min, and no derived artifact class is missing from the copy-class registry (CT-161). *(source: `58_X1`; ADR-026, ADR-049)*
- **REQ-X1-05 (MUST)** `stage: S7` — override: its acceptance needs `product` primary subjects, which are C3 (SC-036, §I.8; C3 = S7), as §VII.5.10 and the §XV.1 S7 row already place the `product` warm tier; F5 may stub the warm-tier mechanism from S1. The Q-39(d) warm tier is specified once: placement, read latency per caller class, `K_R` and `t_safe` behaviour with a visibility lane, and behaviour across an encoder-generation switch (X1-G-42). It subsumes REQ-X1a-07. *Acceptance:* a C3 fixture with product primary subjects reports join latency, the `ke_partial` rate and the warm-tier visibility lag per region. A migration rehearsal shows no product-entity vector bound to the wrong generation. *(source: `58_X1`; ADR-017, ADR-030)*
- **REQ-X1-06 (MUST)** `stage: spec` — stage derived: a glossary and contracts-map table, checked by lint (§0.1.4). One identity and vocabulary table covers `doc_key`, entity-link roles, "KE statement item", reservation and ledger states, and the job-step metering event id. Each term has one definition in the glossary and names the contract that carries it (DC-4). It subsumes REQ-X1a-04, REQ-X1b-07, REQ-X1b-10, REQ-X1c-18 and REQ-X1c-19. *Acceptance:* a glossary lint finds each term defined once. CT-187's roles, CT-271's states and CT-043's id formula match the table. *(source: `58_X1`; ADR-008, ADR-027)*
- **REQ-X1-07 (MUST)** `stage: spec` The migration cutover is one ADR covering X1-G-02, -27, -28, -29, -30 and -32, with OQ-161 and OQ-389 (DC-1). It subsumes REQ-X1e-01…05 and REQ-X1e-13 as its acceptance set. *Acceptance:* a reduced-scale rehearsal in which home binds M_B and the second region binds M_A, data releases continue every Δ, no request binds below h_min without disclosure, and no replica activates a release whose bindable views are not resident. *(source: `58_X1`; ADR-016, ADR-034)* *Amended by ADR-074*
- **REQ-X1-08 (SHOULD)** `stage: S0` — stage derived: K2 owns the SLIs (S0); each lane SLI lands with the stage that builds the lane. Every lane on a walk's critical path has a K2 SLI with a named start event, end event, population and region: LD1, LD2, LR1, L1c, L1i, L2 (one definition), L6–L10, RM0–RM2, cancel ack and abort, and migration state durations (X1-G-43, -65). It subsumes REQ-X1b-09 and REQ-X1c-15. *Acceptance:* K2's catalogue lists each SLI, and a per-region lane dashboard exists. *(source: `58_X1`; ADR-059)*
- **REQ-X1-09 (SHOULD)** `stage: S1` — stage derived: F5 owns `K_floor` (S1). F5 states one `K_floor` budget covering release `ke_cut` lag, open cursor pins and job pins, with an alarm before KE joins fail loud (F6; X1-G-09, -53). *Acceptance:* a replay with a frozen `ke_cut` and 10⁴ open cursors raises the alarm before the KE fails loud, and a cancelled job's cursors are released ≤ 5 s after terminal. *(source: `58_X1`; ADR-026, ADR-028)*
- **REQ-X1-10 (SHOULD)** `stage: spec` — stage derived: the table is spec content (§XIII.6.1); walk (d) asserts it at its REQ-X4-24 stages. The spec publishes one per-surface freshness table, surface × source family. It covers Contents, Search, `entities[]`, the entity page, KE-native reads, Agent Monitors, Websets cells, Search Monitor deliveries, stored outputs and Snapshot. For each it gives the lanes summed, the clock disclosed, and whether that surface ever reflects a correction (merging X1b §2 and X1d §1.3 [§XIII.6.1]). *Acceptance:* the table exists in the spec, and REQ-X1-01's walk (d) asserts it. *(source: `58_X1`)*
- **REQ-X1-11 (SHOULD)** `stage: spec` For each Q-39 ruling, X2 records its enforcement point on every path the walks exercised, including the three uncovered cases:
    - (a) job-originated live fetches (X1-G-22);
    - (b) running jobs' envelopes (X1-G-21);
    - (d) the warm tier (X1-G-42).

    *Acceptance:* an ADR table with one row per ruling × path, and no row empty. *(source: `58_X1`; ADR-030, ADR-040)*
- **REQ-X1-12 (SHOULD)** `stage: spec` After X2 folds its rulings, Y13 re-walks (a)–(e) against HLD v2 and logs any surviving or new item with an X1-G-style id. *Acceptance:* a re-walk delta per walk with zero blockers. *(source: `58_X1`)*

REQ-X1-03 (edge completeness) is defined in §III.15 (§0.3 row 9).

### §XIII.6.1 The per-surface freshness table (REQ-X1-10)

For each surface and source family, the table gives the lanes whose targets sum to the time at which the surface reflects a change, the clock the surface discloses, and whether the surface ever reflects a correction. Lane ids are §III.5's and their targets are not restated. The table merges walk (b)'s timeline with walk (d)'s per-surface table. Its rows are as amended by ADR-031 (the block gate runs on every text change) and ADR-051 (corrections).

| Surface | Source family | Lanes summed (from the change signal or acceptance) | Clock disclosed | Reflects a correction? |
|---|---|---|---|---|
| Contents by URL | web page | LR1 + L1c | `observedAt` (fetch time) | yes |
| Search results, snippets and highlights | web page | LR1 + L1i | release token | yes, at the next activated release. A common-term lexical match may carry until the next segment rewrite (INV-153 covers rare terms only) |
| Contents by entity id; KE-native reads (Resolve) | web page · vendor row | (LR1 + L1c +) L8 + L9 + L10 + L6 · L8 (vendor class) + L9 + L10 + L6 | revision transaction time | yes |
| Search `entities[]`; the entity page | web page · vendor row | the KE-native sum + L7 + activation | release token (`K_R = ke_cut`) | yes |
| Agent Monitors (C2) | KE change feed | as KE-native reads | `updatedAt` | yes |
| Websets enrichment cells | stored cells | not refreshed in place | stored time | only on an explicit re-run or enrichment refresh (ADR-051 item 6) |
| Search Monitor deliveries | delivered set | — | delivery time | only with `redeliverMaterialUpdates` on, keyed on a content-key change that passes the novelty check (REQ-X1d-09; ADR-051 item 5) |
| Stored Agent and job outputs | point-in-time | — | read-set tokens | never rewritten by a correction; enumerable through CT-376. A removal does reach them, by redaction (ADR-049) |
| Snapshot at a time before the change | history | — | `snapshotAsOf` | no, which is correct for history |
| KE as-of read, valid time in the past | KE history | — | transaction and valid time | an erratum is never returned as past truth (REQ-X1d-02; ADR-051 item 2) |

## §XIII.7 Invariants exercised per walkthrough

"Kept" means the walk traced the mechanism that keeps the invariant on its path (`58_X1` §4). "At risk" names the item that threatened it on the v1 frame. The last column gives the ADR that closed the item for HLD v2. The invariant texts are §III.14's.

| INV | (a) URL | (b) entity | (c) Websets cancel | (d) correction and takedown | (e) migration | Closed by |
|---|---|---|---|---|---|---|
| INV-2 keyed derivation | kept | kept | kept | kept | kept | — |
| INV-4 removal dominates | at risk: X1-G-06 | at risk: X1-G-13 | kept | at risk: X1-G-13, -15, -16, -44, -45 | kept | ADR-049 |
| INV-5 lineage | kept | at risk: X1-G-11, -12 | kept | at risk: X1-G-17 | kept | ADR-027, ADR-031 |
| INV-6 budget ownership | kept | kept | caveat: X1-G-20, -21 | kept | at risk: X1-G-33 | ADR-043, ADR-040, ADR-017 |
| INV-8 fail loud | at risk: X1-G-42 | kept | caveat: X1-G-23 | kept | at risk: X1-G-57 | ADR-030, ADR-043, ADR-018 |
| INV-10 region confinement | kept | kept | kept | — | wording: X1-G-63 | ADR-016 |
| INV-11 one read set | kept | at risk: X1-G-09, -11 | kept | carried entries (CF-165) | at risk: X1-G-27, -28, -31 | ADR-026, ADR-027, ADR-016, ADR-018, ADR-015 |
| INV-12 fenced publication | kept | kept | wording: X1-G-51 | kept | at risk: X1-G-29 | ADR-044, ADR-016 |
| INV-16 exactly-once effects | kept | kept | caveat: X1-G-41 | kept | kept | ADR-045 |
| INV-24 no wasted expensive work | at risk: X1-G-04 | kept | — | at risk: X1-G-17 | — | ADR-010, ADR-031 |
| INV-187 most-restrictive robots | kept | kept | at risk: X1-G-22 | kept | — | ADR-003 |

**Walk-specific invariants.**
- **(a)** INV-26 and INV-63 (outlinks under backpressure; X1-G-05 → ADR-010). INV-116 and INV-17 (depend on `doc_key`; X1-G-07 → ADR-008). INV-180 and INV-182 under home loss (CF-191 → ADR-048).
- **(b)** INV-1 and INV-17 (the synthetic page observation and its tier; X1-G-01 → ADR-026). INV-7 (X1-G-43 → ADR-059). INV-20 and INV-21 (a registry-bound attribute detector; X1-G-10 → ADR-027). INV-70, INV-78, INV-79, INV-81, INV-82 and INV-116 (X1-G-08, -12, -13 → ADR-027, ADR-049).
- **(c)** INV-133 (X1-G-26), INV-135 (X1-G-54) and INV-137 (X1-G-25), all → ADR-044. INV-138, INV-139, INV-140, INV-141 and INV-142 were kept. INV-146 is ratified with ADR-043's `HOME_OUTAGE` amendment.
- **(d)** INV-91 (X1-G-18 → ADR-051), INV-68 (X1-G-45 → ADR-049), INV-136 (X1-G-47 → ADR-051), INV-29 (the lift; X1-G-14 → ADR-050), INV-180, INV-181 and INV-182 under home loss (ADR-048). INV-72 (retraction ≠ negation) was kept.
- **(e)** INV-3 (X1-G-28), INV-65, INV-161 and INV-164 (X1-G-02, -27, -28), all → ADR-016. INV-59 (X1-G-58, -59) and INV-173 (X1-G-36), → ADR-017. INV-66, INV-67 and INV-68 were kept.
- **(f)** INV-205, INV-206 and INV-207 (corpus-derived data stays in scope, tenant deletes dominate, one-way statistics; `69_X9`), INV-147, and INV-186 as Q-50 scopes it: no hold defers a tenant's own delete, and only a legal preservation obligation keeps a copy, sealed in the legal-records store (ADR-081 item 1, amending ADR-080 item 5). Walk (f) was added at G4, so it has no column in the table above.

INV-2 is the only invariant kept on all five walks with no caveat. INV-4 and INV-11 carried the most risk: INV-4 through derived copies (F2), INV-11 through cross-stack seams.

## §XIII.8 The whole-system failure-drill catalogue

This section composes the drills that the plane sections define in their item 9. It defines no new drill.
- **Drill ids** are global, `<ROW>-FD-<n>` (REQ-X2-71, §XII.2; ADR-059 item 6). K2's own catalogue ids `K2-n` are aliased `K2-FD-n`.
- **The catalogue** (CT-360) and its cadences are §XII.2's (REQ-K2-29). Continuous drills run daily in production at minimal blast radius, the shard-group N−1 drill runs weekly, AZ evacuation and restore tests run monthly, and the home-region-loss game day runs quarterly.

**Twelve whole-system fault scenarios, read against HLD v2** (`Y13` §11; ADR-067 item 4). Each composes plane drills; none is a new drill id.

| # | Inject | Mechanism that must hold | INV | Owning section |
|---|---|---|---|---|
| 1 | lexical index on release n+1, vector index on n | binding to one manifest per (region, model set) | INV-11 | §IX.2, §VIII.5 |
| 2 | partition the old committer, start a new one | fencing at the resource | INV-12, INV-179 | §III.11, §XII.2 |
| 3 | a removal while a pin, cursor or cache entry is live | read-time deny on every path, every copy class | INV-4 | §III.10, §IX.2 |
| 4 | one of the shards slow | hedge only to bindable replicas, sub-deadline, partial | — | §IX.2 |
| 5 | a news spike while write GPUs are out for 1 h | publication never waits on GPUs | — | §VI.3, §VIII.5 |
| 6 | an extractor release strips bodies on one CMS | recompute from observations | INV-1, INV-2 | §V.1, §VI.2 |
| 7 | a CDN challenges every crawler request | never evade; a `challenge(kind)` outcome | INV-37 | §IV.3, §IV.4 |
| 8 | a hot `maxAgeHours: 0` URL behind a slow origin | one flight (coalescing) | INV-38 | §IV.6 |
| 9 | a bad merge bridge | reversible identity | INV-82, INV-83 | §VII.3 |
| 10 | a stalled KE partition watermark | one read timestamp; bounded wait, then `backend_lag` | — | §VII.5 |
| 11 | a worker killed mid-LLM call (and 64 steps racing for the last $1) | two ledgers, no double bill; envelope chunks | INV-6, INV-138 | §X.4, §XI.1 |
| 12 | a provider reprices overnight | forward-only price book | INV-190 | §XII.4 (K4-FD-1) |

**Drills that convergence added** (`Y13` §11; ADR-043, ADR-044, ADR-048, ADR-056, ADR-073 item 5).

| Drill | Inject | Expected behaviour | Owning section |
|---|---|---|---|
| Home-region loss | home unreachable from us-east4 for 30 min | us-east4 serves in FROZEN mode; removal continues through the quorum and fails closed only on heartbeat age; spend continues on the `HOME_OUTAGE` journal | §XII.2, §XII.3, §XI.1 |
| DR restore with a recent cancel | restore a job store within its RPO | the restore fails closed for cancels; no cancelled job resumes (REQ-X1c-16) | §X.4, §XII.2 |
| Home loss during a Websets run | the lease broker loses the home ledger mid-run | journal, then reconciliation; envelope bounds hold | §XI.1, §X.4 |
| I4-FD-6 cancel drill | cancel with ≥ 30 calls in flight | ack p99 ≤ 1 s, abort p99 ≤ 5 s, zero dispatches after the cancel | §X.4 (walk (c)) |
| Embedding cutover under traffic | home on model B, us-east4 on A for a day | per-(region, model set) binding; dual-view releases; residency before activation | §VIII.5, §VI.5 (walk (e)) |
| Takedown on a mirrored canonical | a takedown names the canonical of 40 mirrors | probes on source keys across copy classes; field-level filter on entity pages | §III.10, §XII.3 (walk (d)) |
| T2 RAM pressure | a new per-document feature lands on T2 | the tally alarms at 99% and blocks at 100% | §VIII.5 |

**K2's catalogue** (`53_K2` §9; aliases per ADR-059 item 6). Each row is defined in §XII.2.9.

| Id | Inject | INV |
|---|---|---|
| K2-FD-1 | home unreachable from us-east4 for 30 min | INV-4, INV-8, INV-10 |
| K2-FD-2 | home region destroyed | INV-12 |
| K2-FD-3 | the old home returns after promotion | INV-12 |
| K2-FD-4 | one home availability zone lost at peak | INV-11, INV-12 |
| K2-FD-5 | the coordination service is unavailable for 60 s | INV-12 |
| K2-FD-6 | a zombie publisher resumes after a pause | INV-12 |
| K2-FD-7 | a job store restored from a 10-day-old backup | INV-4 |
| K2-FD-8 | the telemetry store is down for 1 h | — |
| K2-FD-9 | a parser regression empties main texts on one template | INV-2, INV-3 |
| K2-FD-10 | a suppression canary resurfaces in a us-east4 result cache | INV-4 |
| K2-FD-11 | the witness and us-east4 are lost together | INV-4 |
| K2-FD-12 | Withdrawn (Q-43(c); ADR-074) | — |
| K2-FD-13 | a stage record ages out during an investigation | INV-15, INV-8 |
| K2-FD-14 | an untested class-B rebuild | — |

**The walks as composition drills.** The walks (a)–(f) are the composition drills, and they run as golden tests (REQ-X1-01). Walk (d) also yields seven walk-local drills, X1d-D1 … X1d-D7 (`58_X1` walk `X1d` §4):
- the KE misses a cosmetic correction (§VII.2);
- an erratum is returned as history (§VII.4);
- a takedown on a source cited by an entity page (§VIII.5, §IX.5);
- a counter-notice lift (§IV.1);
- a canary purge of novelty memory (§X.3);
- erasure of paraphrased output (§X.4);
- home loss during a takedown decision, which rehearses K3-FD-1 (§XII.3).

Synthesis ruling: their global ids follow ADR-059 item 6, under the owning row, and K2 assigns them in CT-360. Until then they are cited by their walk-local ids.

**Plane drills.** Every plane section lists its drills under its own global ids in item 9 (for example §XI.1.9 and §XI.2.9 for `J1-FD-n` and `J2-FD-n`), and CT-360 keys on them. A plane drill that names an INV is part of this catalogue by reference. Its steady-state SLI, abort condition and cadence are recorded in CT-360, not here.

## §XIII.9 Walk (f): one tenant-private corpus document, from ingest to delete, with a cross-tenant canary

*Added at G4 (Q-47(16); ADR-080 item 24; OQ-481 closes).* The walk follows the C3 tenant-private corpus path of §XI.3 (SC-031, S7) in the form of walks (a)–(e). It is composed on HLD v2 and on §XI.3 as the ratification amends it (ADR-077 as amended by ADR-080), so it found no new item. Every hop is a REQ-X9 obligation already homed in §XI.3.2.

**Scenario.** Canary team T creates corpus `c` and upserts one document carrying a unique token. T's key names `c` in its `defaultCorpora`.
- **Ingest to searchable.** The document is acknowledged with a `corpusVersionToken`, then extracted, embedded at the tenant-ingest class, built into a corpus version and activated in both regions. LT1 targets p50 ≤ 10 s and p99 ≤ 60 s at home, p99 ≤ 120 s in us-east4 (REQ-X9-16, PROPOSED).
- **Search.** T's `auto` Search finds it twice: in `compat` through the key's `defaultCorpora` (Q-46(h); ADR-080 item 8), and in `extended` with explicit `corpora: [c]`. Including the corpus adds ≤ 50 ms to the tier's server-side p99 (REQ-X9-23, PROPOSED).
- **Delete.** T deletes the document (LT2 p99 ≤ 30 s, PROPOSED; REQ-X9-13), then the corpus (RM1 p99 ≤ 15 min to unbind; LT3 ≤ 24 h to the destroyed key; REQ-X9-14). A CT-364 hold naming `c` is live throughout and changes neither clock: a hold with no legal obligation behind it loses to the delete, and if the hold records a legal preservation obligation, the copies it covers move to the sealed legal-records store, re-encrypted under that store's key, before the corpus key is destroyed (Q-50; ADR-081 item 1).
- **Cross-tenant canary.** Other canary teams and public-only requests query for the token on every read surface and façade, and every registered shared store is scanned, before and after the delete. Zero hits is the pass (REQ-X9-10, on fixture `X9-FX-3`).

| Phase · hops | What happens | Contracts | INV | Lanes | Implemented in |
|---|---|---|---|---|---|
| Intake · f1–f3 | corpus create → document upsert, routed home (corpus writes are home-only; REQ-X9-20) → CT-290 grant check, payload written to the corpus prefix under the per-corpus DEK (REQ-X9-11), document row and IntakeLog entry in one transaction → `corpusVersionToken` (REQ-X9-01) | CT-392 (CT-X9-1), CT-290 | INV-147, INV-205 | LT1 starts | §XI.3.4, §XI.3.6 |
| Processing · f4–f6 | D1 extraction → embedding on the write pool at the tenant-ingest class → with `keExtraction: on`, F2 extraction in tenant scope into tenant KE partitions (REQ-X9-17) | CT-109 | INV-205 | LT1 | §XI.3.6, §XI.3.7 |
| Publication · f7–f9 | corpus builder: segments and corpus-local statistics (REQ-X9-07) → readiness at an IntakeLog cut, fenced forward-only CAS of the `TenantCorpusManifest` (REQ-X9-04) → the region's pool node loads it (one per region at S7; REQ-X9-03), segments replicate to us-east4, which activates on its own | CT-393 (CT-X9-2) | INV-12, INV-207 | LT1 ends | §XI.3.6, §XI.3.7 |
| Read · f10–f15 | gateway binds CT-290 with `corpus_grants` (REQ-X9-02) → H1 adds a lexical and a dense corpus generator → H2 binds `{R, M, K, TC}` once at admission (REQ-X9-05) → scatter over public and corpus shards → H3 fusion with corpora as separate inputs and reserved slots (REQ-X9-06) → hydration under the DEK with the tombstone check → H4 rerank; private results validate against the pinned schema in `compat` (INV-18) | CT-290, CT-065 | INV-11, INV-147, INV-18 | read budget | §XI.1, §IX.2, §IX.3, §XI.3.7 |
| Document delete · f16–f18 | IntakeLog `delete` → corpus tombstone log → live deletion bitmaps at every pool node in both regions, the hydration gate, the result-cache re-check, job-output readers and tenant KE reads (REQ-X9-13) → bytes purged at the next corpus compaction ≤ 24 h, with a byte-absence audit record per store and a class-35 receipt; quotes in stored job outputs purged ≤ 24 h (class 21); no hold defers either (ADR-080 items 5 and 13) | CT-394 (CT-X9-3), CT-161 | INV-4, INV-206, INV-186 | LT2 | §XI.3.7, §VI.5 |
| Corpus delete · f19–f21 | CT-071 add `{scope: tenant_corpus, basis: tenant_delete}` through the quorum (REQ-X9-14) → every enforcement point stops binding `c` within RM1 → the pool node unloads → the DEK is destroyed ≤ 24 h after acceptance, the live hold notwithstanding (a legally preserved copy is sealed under the legal-records store's key first); the corpus id is reserved | CT-071, CT-364 | INV-4, INV-186, INV-206 | RM1, LT3 | §XI.3.7, §XII.3 |
| Cross-tenant canary · f22–f23 | canary teams and public-only requests search the token on Search, Contents, Answer and the façades; every registered shared store is scanned; a foreign corpus id answers `404 CORPUS_NOT_FOUND` (REQ-X9-02) → zero hits, before and after the delete; any hit pages K3 and fails the release gate (REQ-X9-10) | CT-292 | INV-205, INV-147 | — | §XI.3.11, §XII.2 |

**Variants.** Each one exercises a ratified rule. The hop table above is unchanged.
- **V1 `lite`.** T's `defaultCorpora` are skipped, and the response carries `CORPORA_SKIPPED`; an explicit `corpora` is `400 INVALID_REQUEST_BODY` (Q-47(8); ADR-080 item 16).
- **V2 corpus warnings in `compat`.** `CORPUS_BEHIND` (a `corpus-after` token not yet bindable) and `CORPUS_PARTIAL` appear in `compat` as new values of the open warning set (Q-46(c); ADR-080 item 3).
- **V3 home loss at f16.** The document delete is accepted in us-east4 as a region-originated tombstone and is invisible there within LT2. At heal it is merged into home's log, and home applies it before it serves `c` again. Intake gets `503` with `Retry-After` meanwhile (Q-47(4); ADR-080 item 12; drill X9-FD-6).
- **V4 holds.** A §512(g) put-back hold from a `legal_takedown` of the document also ends on T's delete. A `legal_takedown` of a document T keeps still waits out the put-back hold window (REQ-K3-09 scope note; ADR-080 item 5). The put-back hold carries no legal preservation obligation, so Q-50 leaves this unchanged (ADR-081 item 1). Counsel review of this reach is open (OQ-497).
- **V5 a cited document.** An Agent run cited the document before f16. The stored output redacts the citation at read, and its quotes are purged ≤ 24 h (class 21; ADR-080 item 13). Drill X9-FD-4 rehearses the corpus-delete case.
- **V6 KE on.** A `scope.tenant` read binds a timestamp pin only, and tenant partitions keep no retained bases, so LT3 shreds no tenant base (Q-47(2); ADR-080 item 10).
- **V7 `documents:fetch`.** The tenant-profile flight writes no public observation or admission record, and may read a fresh public copy instead of fetching (Q-47(6); ADR-080 item 14; REQ-X9-26).
- **V8 a ZDR team.** T holds `c` under an explicit retention contract; queries over it keep no result cache and no stored events (Q-46(f); REQ-X9-19).

**Items found and their dispositions.** None new. The walk re-traces the round-2 findings that the ratification closed:
- O6-consistency-separation-1, holds against a tenant's delete: reversed by Q-46(e) (ADR-080 item 5) and narrowed by Q-50, which keeps copies under a legal preservation obligation in the sealed legal-records store (ADR-081 item 1);
- O6-e2e-crawl-2, the quote purge and the corpus copy class: Q-47(5) (item 13);
- O6-e2e-crawl-5, deletes during a home loss: Q-47(4) (item 12);
- O6-e2e-crawl-1, the tenant fetch: Q-47(6) (item 14);
- O6-ke-hybrid-1, tenant KE pins: Q-47(2) (item 10);
- O6-consistency-separation-3, `lite` and corpora: Q-47(8) (item 16).

**The walk's REQs.** It defines none. It asserts end to end REQ-X9-01, -02, -04, -05, -06, -10, -11, -13, -14, -16, -20 and -23, and the C3 corpus clauses of REQ-K3-09 and REQ-K3-21 (§XII.3.2), as their sections define them. It runs as a golden test at S7 (REQ-X1-01 and REQ-X4-24 as amended by ADR-080 item 24), over the canary corpora and teams of `X9-FX-3`.
