# 29_F1 — Knowledge representation: entity types, ontology strategy, the claim schema, entity revisions, storage and schema evolution

**Stream:** F
**Ledger rows covered:** F1 (HD-6). Discharges the work 14_B3 delegates to F1: D8 ("F1 owns MVCC storage"), D13 ("F1 and F5 own bitemporal storage and queries"; "F1 sizes the horizon"). Refines 14_B3 D1 (claim identity) and the 13_B2 KE populations. Dispositions DI-070, DI-081, DI-098, DI-099, DI-100, DI-110, DI-111.
**Researched:** 2026-11-29
**Author:** claude-opus-5-5 (row worker, common brief v3, effort xhigh)
**Depends on notes:** 14_B3 (the `dep:` row; D1, D2, D8–D13, §4, read in full where cited); Y2 (HLD v1 §4, §6, §7, §10); 11_B1 (D13, §4.10, §4.15, §6); 13_B2 (§3, §4.8, D9) with `docs/design/capacity/`; 12_B4 (D7, D8); 01_A7 (F1–F11); 03_A3 (F10, F11); 04_A4 (F11); 09_A8 (F10); 08_A6 (A6-060, -061, -073…-075, -080…-082, -085, -086); the registers (contracts, invariants, design inputs, claims, open questions, scope). F1 has no F-stream upstream note.
**Confidence overall:** **high** for the logical model, because it composes well-documented E4 patterns (Wikibase statements and ranks, PROV derivation, bitemporal tables, id-based schema evolution) and fits every B1 and B3 contract. **Medium** for the sizes, which are E5 over B2 rows plus six new E5 assumptions. Exa's own KE representation is **unknown** beyond E3 role text and E2 payload schemas (CL-046).

> **How to read this note.** §0 requirements and numbers · §1 findings F1–F10 (fresh evidence) · §2 interfaces · §3 the data model · §4 decisions D1–D10 (the deep dives) · §5 a worked example and the vertical schemas · §6 alternatives compared · §7 failure drills · §8 evolution · §9 invariants upheld. Decisions are DECIDED (F1) for the spec's Part VII unless marked PROVISIONAL. Values marked PROPOSED are design inputs that B2 sizes and that F2–F6 may tune without reopening a decision.

## Verdict

1. **Seven record families, and claims never name entities.** Mention → claim → evidence on the source side; membership (resolution, owned by F3) as data in the middle; statement → entity revision on the entity side; plus versioned registries (types, predicates, datatypes, source mappings, schema views). A claim's subject and object are **source-scoped mentions**, never entity ids, so a merge or split rewrites memberships and statements and never touches a claim (D1; A6-073 confirmed).
2. **Claim identity is source-keyed, not observation-keyed** (D4). It refines 14_B3 D1: `claim_id` hashes the *source key* (URL key or vendor record key) instead of the `obs_id`, and each observation that re-asserts a claim adds an **evidence** row. Re-crawls that repeat a fact change no statement and no revision. At the design point this cuts claim-level mutations from ≈ 10⁵/s to ≈ 2×10⁴/s (E5, §0).
3. **Open-world semantics are in the value, not in the query** (D4). Every claim has a value kind: `VALUE`, `SOME_VALUE` (exists, unknown) or `NO_VALUE` (asserted absence, only under a declared closed-world scope). A source that *stops* saying something produces a **retraction**, which is not a negation (INV-15).
4. **Four times, each on its own record** (D7): valid time (stated, on claims and statements; never derived from crawl time), witness time (when a source presented the fact as current, on evidence), observation time (on observations, unchanged) and KE transaction time (the commit timestamp of 14_B3 D8, on every KE row).
5. **Three confidences, never conflated** (D5): extraction confidence (fidelity of reading, on evidence), source trust (F4) and statement truth probability (on statements).
6. **Ontology: a governed closed core plus a versioned registry** (D2, D3). Core types are organization, person, publication and place, with supporting types (venue, administrative area, event). Predicates are typed, versioned and declare cardinality, temporal kind, qualifiers, units, inverse, sensitivity and projection flags. Open-IE relation strings are never queryable predicates; they are kept in a quarantine namespace that proposes new predicates.
7. **Public payloads are versioned views over statements** (D6). B1's closed `entities[].properties` at `version` N is a declarative render of best-rank statements. Internal ontology changes therefore never break the wire contract (INV-18). `rev` (content) and `version` (schema) stay distinct.
8. **Storage: versioned columnar claim tables on the shared substrate are the system of record; graph, attribute, full-text, vector, series and geo indexes are rebuildable projections** that publish watermarks (D8; HD-1, HD-2; CT-067). A triple store or property-graph database as the system of record fails at this scale: Wikidata's 16-billion-triple query service needs 1–2 months to reload and was split in 2025 (F4), and our claims would be ≈ 6×10¹² triples once reified.
9. **Schema evolution follows column-id discipline** (D9). Ids are never reused. Additive changes are compatible. A semantic change mints a new predicate version with a declared mapping, executed as a derived-column backfill. Historical claims keep the meaning of their version.
10. **Sizes.** KE tables ≈ 190 TB (+ 66 TB for an entity-clustered claim projection) against B2's 86.7 TB. That is +$3.5k/month, about 0.04% of the $8.25M design-point total, so **bytes do not decide the representation; churn and correctness do**. The query hot set is unchanged at 13.1 TB per replica (`ke_hot_bytes`), plus a 24 TB per-replica NVMe support index for citations.
11. **Two `q_candidates`.** Whether shared person entities may carry personal contact predicates (email, phone); and, for the coordinator, adoption of the source-keyed claim identity as a refinement of 14_B3 D1.

---

## 0. Requirements and the numbers that drive the design

**Functional requirements** (what the representation must make possible):

- **R1. Typed, provenance-bearing facts.** "extraction that turns pages and records into ontology-shaped claims, each carrying its provenance, timestamp and confidence" into "one typed graph" (KE–DI posting, E3; F1). Every returned field resolves to observations and transformation versions (INV-5).
- **R2. One evidence-backed record per real-world entity, with reversible identity.** "one evidence-backed record each" for every company and person (E3; F1). Entity ids are stable, fetchable and never reused, and merges resolve to the survivor (INV-9; 11_B1 D13).
- **R3. Conflicting and changing values are first-class.** Truth discovery "weighs source reliability, recency and corroboration to reconcile conflicting claims" (E3). The representation keeps every source's value, and the chosen value and its alternatives (F4, INV-5).
- **R4. Time.** Facts hold over intervals in the world. Knowledge changes as observations arrive late, out of order and corrected. As-of reads name both coordinates (14_B3 D13; RM-KA, C2).
- **R5. Typed predicates are evaluable exactly.** Typed attribute predicates, relations, completeness and provenance-bearing values route to the KE, and a typed predicate is never evaluated by text matching alone (12_B4 D8). The schema must carry types, units, cardinality and ranges.
- **R6. The public payload is exact.** `company`, `person`, `publication` at exact fidelity with closed property sets; `place` extended; a generic extensible schema at C2 (11_B1 D13; Q-13).
- **R7. Convergence and removal.** Idempotent, replay-safe derivation (CL-053; INV-2, INV-16); per-key ordered visibility (INV-13); removal dominates every read (INV-4).
- **R8. The schema evolves without rewriting history.** "versioned, append-only history with schema evolution, late-arriving and corrected records" (E3; F1).

**Numbers** (design point, Q-23; worksheet ids from `docs/design/capacity/`, CT-064):

| # | Quantity | Value | Unit · population | Kind | Source | Decision it drives |
|---|---|---|---|---|---|---|
| N1 | Canonical entities | 3×10⁹ | entities | E5 on E1 vertical counts | `entities` | ids need ≥ 64 bits and a put-if-absent registry (D6) |
| N2 | Statements (distinct entity facts) | 3×10¹¹ | statements | E5 inside E3 "hundreds of billions" | `ke_claims` (relabelled, CF-F1-2) | the query index unit; the hot set (D8) |
| N3 | Per-source claims | 6×10¹¹ | claims | E5 | `ke_evidence_rows` population (relabelled) | claims, not statements, carry provenance (D4) |
| N4 | Claim emissions | 8.64×10⁹/day = 100,033/s | claim rows emitted by extraction and vendor mapping, before dedup | E5 | `ke_claims_written_per_day`, `stage_claims_per_s` | most emissions re-assert known claims, so identity must absorb re-observation (D4) |
| N5 | Docs to model extraction · vendor rows | 7.64×10⁸/day · 2×10⁸/day (× 5 claims each) | docs · vendor rows | E5 | `ke_docs_per_day`, `vendor_rows_per_day`, `claims_per_vendor_row` | two source families share one claim shape (D4) |
| N6 | Relations | 20% of statements → 6×10¹⁰ edges, 1.2×10¹¹ adjacency entries both ways, mean degree 40 | edges | E5 | `relation_fraction` | adjacency is a projection; hub handling is F5's (D8) |
| N7 | Entity revisions | 3×10⁷/day ≈ 347/s; stock 1.09×10¹⁰ at 365 days | revisions | E5 | `entities` × `entity_change_fraction_day`; `ke_revisions`; `revision_retention_days` | FC-2 rate; the as-of horizon (D7) |
| N8 | KE tables (B2 baseline) · hot set | 86.7 TB · 13.1 TB per replica | bytes | E5 | `ke_table_bytes`, `ke_hot_bytes` | bytes are cheap; RAM is the hot-set constraint |
| N9 | KE queries | 3,000 mean / 7,500 peak | queries/s | E3-anchored E5 | `ke_qps`, `ke_qps_peak` | read-time removal probes (D10) |
| N10 | Fact freshness · onboarding | "a fact that changes on the web reaches it in minutes" · "first delivery to queryable entities in days" | per changed fact · per dataset | posting targets (E3; F1) | A5 | incremental statement rebuild, not batch recompute; mapping-driven onboarding (D9) |
| N11 | External anchors | Wikidata query service > 16×10⁹ triples, +10⁹/year, reload 1–2 months (F4); Knowledge Vault 1.6×10⁹ triples, 4,469 relation types, 1,100 entity types (F7); TAO 10⁹ reads/s, 6,000-edge query cap (F6) | triples · reads | E4 | F4, F6, F7 | a reified triple store is the wrong system of record at 6×10¹¹ claims (D8) |

**New E5 assumptions this row proposes for `assumptions.csv`** (a B2 delta, per Y2 §10 C7 and REQ-B2-16; the worksheet is not edited here):

| Proposed id | Value | Unit | Rationale |
|---|---|---|---|
| `claim_change_fraction` | 0.2 | fraction of emitted claims that are new or changed per extraction | most re-extractions of changed pages repeat most facts; to be measured by F2 (K1 slice) |
| `claim_row_bytes` | 110 | bytes per per-source claim (columnar, compressed) | mention key 16 + predicate 4 + typed value ≈ 24 + qualifiers ≈ 16 + valid interval ≈ 10 + source key 16 + dictionary-coded extractor and mapping ≈ 4 + lifecycle and scope ≈ 8 + commit ts 8 |
| `statement_bytes` | 64 | bytes per statement version | entity 8, predicate 4, value key 16, separator key 8, status/rank 2, probability 2, interval 10, support digest 8, commit ts 8 |
| `evidence_full_days` | 30 | days every witness row is kept before compaction to first/last per claim | matches `history_hot_days` |
| `mentions_per_claim` | 0.2 | distinct source-scoped mentions per claim | page-subject and record-subject mentions dominate |
| `support_index_bytes` | 40 | bytes per cited support in the NVMe support index | claim ref 16 + obs ref 16 + locator 8 |

**Derived (E5, from the rows above):** claims 6×10¹¹ × 110 B = 66 TB · statements 3×10¹¹ × 64 B = 19.2 TB · evidence (30 days full = 2.6×10¹¹ rows, plus first/last for 6×10¹¹ claims) ≈ 1.46×10¹² × 48 B = 70 TB · revisions 21.8 TB · mentions 1.2×10¹¹ × 64 B = 7.7 TB · memberships 1.2×10¹¹ × 40 B = 4.8 TB. **Total ≈ 190 TB**, or **≈ 256 TB** with the entity-clustered claim projection (D8). At `s3_standard_usd_gb_mo` = $0.021 that is ≈ $5.4k/month against B2's ≈ $1.8k, so **+$3.5k/month ≈ 0.04%** of `cost_total` ($8.25M). Keeping every witness for 365 days instead would cost 151 TB for evidence alone, which is still cheap. The 30-day rule exists for scan cost, not storage cost.

---

## 1. Findings (fresh evidence read in this row)

Every source was fetched in this row with `curl` (PDFs converted locally with PDFKit). Quotations are from the fetched text.

### F1 — Exa's KE posting fixes the representation's obligations, not its form

**Claim:** The KE–DI posting asks for "one typed graph" built by extraction that turns pages and records into "ontology-shaped claims", each with provenance, timestamp and confidence. Its foundational decisions are how claims are represented and resolved, how trust is assigned and how the graph evolves over time, and it asks for a versioned, append-only history with schema evolution and late or corrected records, so that every claim traces back to the delivery that produced it. The KE–Query posting places "a distributed graph database" among several retrieval backends next to vector, full-text, time-series and geospatial indexes.
**Status:** VERIFIED (re-fetched; text unchanged against A5)
**Evidence class:** E3
**Evidence:** `https://api.ashbyhq.com/posting-api/job-board/exa`, postings `1f90ebb9-0f74-4a52-822a-d0ea6acdef4f` (KE–DI, SF, publishedAt 2026-06-14) and `d785f622-9b1c-4e27-9cb6-686546028576` (KE–Query, SF, 2026-10-22); S-001; CL-001…003, CL-053.
**Retrieved:** 2026-11-29T23:08:15Z
**Implication for the spec:** The claim schema must carry provenance to the delivery, a timestamp (we split it into four clocks, D7) and a confidence (we split it into three numbers, D5). "Typed" and "ontology-shaped" rule out open-IE predicates as the query vocabulary (D2). The graph database is a backend, which supports projections over a claim store (D8). Nothing here says how Exa stores claims (CF-001 stays open).
**Outline delta:** CONFIRMS HD-6; EXTENDS A5 (the "timestamp" is ambiguous and must be split).

### F2 — Exa's public entity schemas: per-type schema versions, closed nested properties, references "when available", ordered lists and monthly series

**Claim:** In Exa's OpenAPI spec, each entity output has `id` ("Stable … entity identifier"), `type` (a const discriminator), `version` (integer ≥ 1, "Entity schema version") and a closed `properties` object.
- Person: `workHistory[]{title, location, dates{from, to}, company{id, name}}` and `educationHistory[]{degree, dates, institution{id, name}}`.
- Company: nested composites (`headquarters{address, city, postalCode, country}`, `financials{revenueAnnual, fundingTotal, fundingLatestRound{name, date, amount}}`), a monthly series (`webTraffic.history[]{value, dateFrom, dateTo}` "formatted as YYYY-MM") and research aggregates (`research{worksCount, citationCount, areas[], notableWorks[]{…, id}, topResearchers[]{person{name, id}, …}}`).
- Publication: `authors[]{name, id}` is an "Ordered list of authors" whose `id` is the "Resolved person entity identifier, when available", plus `citationCount` (incoming) and `referenceCount` (outgoing).
- The Websets `CustomEntity` type is defined by a free-text `description` of 2–200 characters.

**Status:** VERIFIED
**Evidence class:** E2
**Evidence:** `https://exa.ai/docs/exa-spec.json` (552,612 bytes; `SearchCompanyEntityOutput`, `SearchPersonEntityOutput`, `SearchPublicationEntityOutput`, `CustomEntity`, parsed with `python3 -I`); S-046. Context: 03_A3 F11; 01_A7 F7–F9 (Library pages); 09_A8 F10 (Agent Monitors field types `string|number|boolean|date|url|email|phone`, "converted to this type where possible").
**Retrieved:** 2026-11-29T23:08:57Z
**Implication for the spec:**
- The payload needs relations to other entities with an **unresolved fallback** (name only). That matches mention-keyed claims, where an object mention may not yet have a membership (D1).
- It needs order-preserving multi-valued relations (author position as a qualifier), composite datatypes (postal address, money), series-valued predicates (D3) and **derived aggregates** (counts, h-index) that are computed, not extracted (D5).
- `version` is a schema version. Content changes need their own counter (`rev`, D6).
- The URL namespace (`organization`) differs from the discriminator (`company`), so the id's path segment is a namespace, not a type assertion (D6).

**Outline delta:** EXTENDS 11_B1 D13 (the property sets imply the internal predicates of §5).

### F3 — Wikibase separates a claim from its references, ranks statements, and distinguishes "some value" and "no value" from absence

**Claim:**
- A Statement "consists of two parts: a *claim* that something is the case … and a list of *references* for that claim". It has a subject, a main snak, "zero or more additional PropertySnaks" called qualifiers that "store additional information that does not directly refer to the subject (e.g., the time at which the main part of the statement was valid)", and a rank.
- Snaks are `PropertyValueSnak`, `PropertySomeValueSnak` ("has some value … if the value of a property is unknown") and `PropertyNoValueSnak` ("has no values"). The last is "relevant to distinguish it from the (common) case that the property has simply not been entered", and is to be used "only … in cases where one could otherwise expect an incompleteness".
- Ranks are preferred (multiple preferred values may "imply a multi-valued property … or a disagreement"), normal and deprecated (a deprecated statement records that "the historic document … really made the erroneous claim").
- The model deliberately does "not [require] strict typing for Properties in Snaks", because a datatype change cannot rewrite stored data at once.
- Time values carry `precision`, `before`/`after` uncertainty and a `timezone`. Quantities carry `lowerBound`, `upperBound` and a unit IRI.
- The single-value constraint allows a "separator" qualifier ("allows multiple values when using such qualifiers"). A violation may mean "the item conflates multiple topics. Split the item".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.mediawiki.org/w/index.php?title=Wikibase/DataModel&action=raw` (sections Snaks, Statements, Ranks, ReferenceRecords, QuantityValue, TimeValue); `https://www.wikidata.org/w/index.php?title=Help:Property_constraints_portal/Single_value&action=raw`.
**Retrieved:** 2026-11-29T23:08:48Z (data model); 2026-11-29T23:12:22Z (constraint)
**Implication for the spec:**
- Adopt the three value kinds (D4).
- Ranks are the projection selector for "current value" (D5).
- Qualifiers carry role, position and point-in-time data, and cardinality can be scoped by separator qualifiers (D3).
- Time and quantity values carry precision and bounds (D3).
- Stored claims keep their own predicate version, so a datatype change never invalidates history (D9).
- Constraint violations are ER signals (handed to F3).

**Outline delta:** CONFIRMS DI-099 (assertion schema), DI-107 (open world); EXTENDS INV-15 with the value-kind encoding.

### F4 — Wikidata publishes two projections ("truthy" and full statements), and its 16-billion-triple query service was split because reloads take 1–2 months

**Claim:**
- The RDF dump has "truthy statements" ("the best non-deprecated rank for a given property"; "The qualifiers are ignored") and "full statements", each "represented as separate node" with rank, qualifiers (`pq:`) and references linked by `prov:wasDerivedFrom`.
- The query service "runs on top of Blazegraph" and holds over 16 billion triples, growing by about 1 billion triples a year. Rebuilding the graph from the Wikidata dumps takes 1–2 months, and the ability to reload it is "a critical function in order to ensure data consistency".
- The split into a main and a scholarly graph "happened on 9 May 2025", and cross-graph queries need federation.

**Status:** VERIFIED
**Evidence class:** E4 (the operator's own documentation of a production system)
**Evidence:** `https://www.mediawiki.org/w/index.php?title=Wikibase/Indexing/RDF_Dump_Format&action=raw`; `https://www.wikidata.org/w/index.php?title=Wikidata:SPARQL_query_service/WDQS_graph_split&action=raw`.
**Retrieved:** 2026-11-29T23:11:53Z (dump format); 2026-11-29T23:08:49Z (split)
**Implication for the spec:**
- Two read shapes are standard practice: a cheap best-rank projection for most queries, and full statements with qualifiers and references. We make the first a projection and the second the store (D5, D8).
- Reified statements cost several triples each. At 6×10¹¹ per-source claims and ≈ 10 triples per claim (statement node, value, rank, types, qualifiers, reference node and fields), a triple store would hold ≈ 6×10¹² triples, about 375× the service that already could not reload in under a month.
- **Rebuildability is a correctness property** (Wikidata's own words). Our projections must rebuild from tables in hours, which argues for many partitioned projections over one monolithic graph store (D8).

**Outline delta:** EXTENDS DI-110 ("the graph is a data model, not an engine") with production numbers.

### F5 — RDF 1.2 makes statement-level annotation standard (triple terms and reifiers); RDF is atemporal; PROV-O gives the provenance vocabulary

**Claim:**
- RDF 1.2 (W3C Candidate Recommendation Draft, 2026-11-16) "introduces the ability to use an RDF triple as a triple term, in the object position of another triple". "A reifying triple is a triple where the predicate is `rdf:reifies` and the object is a triple term … It is expected that the reifiers (rather than the triple terms) will be used in further statements". Its example describes a reifier "as a claim, made by :Bob".
- "The RDF abstract data model is atemporal: RDF graphs are static snapshots of information". "An IRI, once minted, should never change its intended referent". RDF datasets hold "a default graph and zero or more named graphs".
- PROV-O (W3C Recommendation, 2013-04-30) defines Entity, Activity and Agent. "A derivation is a transformation of one entity into another". "Generation is the completion of production of a new entity by an activity". "Invalidation is the start of the destruction, cessation, or expiry of an existing entity".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://www.w3.org/TR/rdf12-concepts/` (§1.5, §1.6); `https://www.w3.org/TR/rdf11-concepts/` (abstract: datasets and named graphs); `https://www.w3.org/TR/prov-o/` (§3.1 and term definitions).
**Retrieved:** 2026-11-29T23:08:49Z
**Implication for the spec:**
- A claim is a reified statement with an asserting agent. Our claim row is exactly a reifier with typed columns (D4).
- Time must be modelled explicitly, because neither RDF nor a property graph gives it (D7).
- Id permanence is the standard expectation (D6).
- Our provenance chain (claim → evidence → artifact → observation) maps onto `wasDerivedFrom`/`wasGeneratedBy`, which gives X2 a standard export vocabulary. It is an option, not a dependency (Q-7).

**Outline delta:** CONFIRMS INV-5's lineage shape; EXTENDS HD-6 (claims are reifiers).

### F6 — Property-graph models type their edges but give an edge no identity of its own; TAO serves objects and associations at a billion reads per second without atomic inverses or history

**Claim:**
- Neo4j's property graph: "Relationships always have a direction", "must have a type (one type)", and "Nodes and relationships can have properties (key-value pairs)".
- TAO's model is "Object: (id) → (otype, (key value)*)" and "Assoc.: (id1, atype, id2) → (time, (key value)*)". At most one association of a given type exists between two objects, and a per-type schema lists the possible keys, their value types and defaults. The schemas do not restrict which edge types may connect to a node type.
- Inverse edges: "TAO does not provide atomicity between the two updates … hanging associations are scheduled for repair by an asynchronous job".
- Queries cap at "a per-atype upper bound (typically 6,000)". TAO "can process a billion reads and millions of writes each second" with eventual consistency ("Replication lag is usually less than one second").

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://neo4j.com/docs/getting-started/appendix/graphdb-concepts/`; Bronson et al., "TAO: Facebook's Distributed Data Store for the Social Graph", USENIX ATC 2013, `https://www.usenix.org/system/files/conference/atc13/atc13-bronson.pdf` (§3.1–§3.3, §4.4, §5, §6).
**Retrieved:** 2026-11-29T23:11:53Z (Neo4j); 2026-11-29T23:08:49Z (TAO)
**Implication for the spec:**
- "At most one association of a given type" between two objects cannot hold two sources' versions of one relation with different qualifiers or intervals, so per-source provenance needs intermediate claim nodes (reification). Property-graph and objects/associations models are **serving projections**, not the claim store (D8).
- We keep TAO's good ideas in the adjacency projection: per-type schemas, inverse edges declared on the predicate, per-(entity, predicate) counts for high-degree planning.
- We reject TAO's non-atomic inverse: both directions land in one KE transaction at one commit timestamp (14_B3 D8 step 2).

**Outline delta:** EXTENDS GAP-L2-1 (hub handling starts with degree counts in the projection).

### F7 — Knowledge Vault: a fixed ontology, per-extractor scores that are not probabilities, and a local closed-world assumption for functional predicates

**Claim:**
- "Entity types and predicates come from a fixed ontology", in contrast to open information extraction (Open IE), which works at the lexical level. KV extracted "about 1.6B candidate triples, covering 4469 different types of relations and 1100 different types of entities", of which "about 271M" have estimated probability above 0.9.
- Confidence scores from each extractor (or the fused system) are not on a common scale and "cannot necessarily be interpreted as probabilities". KV fits Platt scaling "on a separate validation set".
- The local closed-world assumption uses O(s,p), a singleton for functional predicates such as place of birth but possibly multi-valued for relations such as children. Treating every missing triple as false would be dangerous because Freebase "is very incomplete" (71% of Freebase people had no place of birth, October 2013).
- Freebase counts exclude "'lazy' triples derived from flattening CVTs (complex value types)".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** Dong et al., "Knowledge Vault: A Web-Scale Approach to Probabilistic Knowledge Fusion", KDD 2014, `https://www.cs.ubc.ca/~murphyk/Papers/kv-kdd14.pdf` (§1, §2.2, §3.3, Table 1).
**Retrieved:** 2026-11-29T23:08:56Z
**Implication for the spec:**
- A fixed, governed ontology (D2).
- Extraction scores are stored raw, plus a calibrated value with a versioned calibrator per (extractor, predicate). They are never truth (D5).
- Cardinality is declared per predicate, because F4's conflict logic depends on it (D3).
- Incompleteness is the norm, so open-world semantics are not optional (INV-15).
- Compound values (CVTs) are either composite datatypes or event entities, never flattened silently (D3).

Truth fusion itself is F4's row; F1 only fixes where its inputs and outputs live.
**Outline delta:** CONFIRMS DI-106's "no universal numeric truth score without calibration".

### F8 — Bitemporal tables: system (transaction) time is maintained by the database, valid time by the application; "as of" and "with effect from" name valid time

**Claim:**
- XTDB: "Users (rightly) have no control over system-time"; a version is current from `_system_from` to `_system_to`, and system time is also called transaction or processing time. Valid time is the period in which the facts hold in the real world; a requirement phrased "as of" or "with effect from" usually means valid time.
- MariaDB bitemporal tables combine `PERIOD FOR application_time(...)` with `PERIOD FOR system_time(...) WITH SYSTEM VERSIONING`. System time "cannot be used in DELETE FOR PORTION or UPDATE FOR PORTION statements".
- Fowler (re-fetched) separates "actual history" from "record history".

**Status:** VERIFIED. The SQL:2011 temporal-features paper (Kulkarni & Michels) is **INACCESSIBLE**: `sigmodrecord.org` returned HTTP 404 for both `…/1209/pdfs/07.industry.kulkarni.pdf` and `…/1203/pdfs/10.industry.kulkarni.pdf`, and a mirror at `cs.ulb.ac.be` failed TLS verification ("no alternative certificate subject name matches"). It is not relied on.
**Evidence class:** E4
**Evidence:** `https://docs.xtdb.com/about/time-in-xtdb.html`; `https://mariadb.com/docs/server/reference/sql-structure/temporal-tables/bitemporal-tables`; `https://martinfowler.com/articles/bitemporal-history.html` (S-235).
**Retrieved:** 2026-11-29T23:11:29Z–23:11:30Z; failed fetches at 23:08:51Z, 23:09:03Z and 23:11:29Z
**Implication for the spec:**
- Transaction time is the KE commit timestamp. It is never user-settable and never back-dated (D7).
- Valid time is set only from stated evidence.
- Back-dated corrections are new transaction-time versions with earlier valid intervals, which is exactly the late-vendor-correction case (K-F3; A6-062).

**Outline delta:** CONFIRMS 14_B3 F9/D13 and DI-100.

### F9 — Schema evolution: id-tracked columns make add, drop and rename side-effect free; registries enforce compatibility classes

**Claim:**
- Iceberg: schema updates "are metadata changes, so no data files need to be rewritten". Each column is tracked by a unique ID, and a new column gets a new ID so existing data is never misread; formats that track columns by name can un-delete a column when a name is reused. With partition evolution, data written under an earlier spec stays unchanged and queries get "split planning".
- Confluent Schema Registry: the "default compatibility type is BACKWARD"; "FULL compatibility means schemas are both backward and forward compatible"; the transitive variants check "against all previous versions, not just the last one"; deleting a field compatibly "requires that the field was either specified as optional or provided a default value".

**Status:** VERIFIED
**Evidence class:** E4
**Evidence:** `https://iceberg.apache.org/docs/latest/evolution/` (S-225 is the spec, read by 14_B3); `https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html`.
**Retrieved:** 2026-11-29T23:08:50Z
**Implication for the spec:**
- Predicate and type ids are never reused, and renames keep the id (D9).
- Additive changes are metadata-only.
- Semantic changes mint new ids or versions, so old data cannot be misread.
- The predicate registry runs a transitive compatibility check for internal consumers (F2–F6, H5, the schema views) in CI.
- KE tables may change their partition spec without rewriting (D8).

**Outline delta:** CONFIRMS DI-081.

### F10 — schema.org is explicitly not a universal ontology, uses multiple inheritance and lax ranges, and promotes extensions through a "pending" stage; QLever shows triple stores scale for read-mostly bulk loads

**Claim:**
- schema.org's data model has types in "a multiple inheritance hierarchy" and properties with one or more domain and range types, and "is not intended as a universal ontology". On conformance, a text string may appear where a Person is expected, on the principle that "some data is better than none". Its extension page says new terms enter through "Pending" and are later "incorporated into the core or … dropped" (V30.1, 2026-09-16).
- The QLever README says it "can efficiently load and query very large datasets, even with hundreds of billions of triples, on a single commodity PC", with demos up to "over one trillion triples".

**Status:** VERIFIED. QLever's sustained update throughput is **unknown** (not read).
**Evidence class:** E4
**Evidence:** `https://schema.org/docs/datamodel.html` (re-fetched decompressed), `https://schema.org/docs/extension.html`; `https://raw.githubusercontent.com/ad-freiburg/qlever/master/README.md`.
**Retrieved:** 2026-11-29T23:10:20Z (data model); 2026-11-29T23:08:49Z (extension); 2026-11-29T23:11:53Z (QLever)
**Implication for the spec:**
- Harvested JSON-LD (D2's structured data) arrives untyped or mis-typed. Source mappings must tolerate strings where entities are expected, and turn them into mentions (D1, D9).
- Our registry uses the same pending → active → deprecated lifecycle (D2).
- Static-scale triple stores are viable as an **optional analyst projection** rebuilt from tables. They are not the system of record for continuous 10⁴–10⁵/s updates with MVCC and removal (D8).

**Outline delta:** EXTENDS D8's option set (a SPARQL-style projection is an X3 option).

---

## 2. Interfaces (contracts consumed and produced)

| Contract | Direction | What F1 fixes |
|---|---|---|
| CT-068 FC-1 docs → KE | consumed | Records carry `mentions` artifact keys; F1 defines the mention record those artifacts materialise (CT-F1-3) |
| CT-074 `ObservationCommitted` | consumed | Vendor and live-feed observations enter the KE directly (REQ-A7-01); F1's source keys derive from their dedup keys (14_B3 D1) |
| CT-016 model gateway | consumed | Extractor and calibrator definition digests include model ids (INV-2) |
| CT-071 suppression record / deny epoch | consumed | Claims, statements and entities carry the keys the deny set matches (D10) |
| CT-067 KE commit ts, watermarks, `t_safe`, promotion | constrained | F1's tables are MVCC at commit ts; projections publish watermarks (D7, D8) |
| CT-069 FC-2 `EntityRevisionCommitted` | refined | `rev`, `changed_fields` and `render_inputs_ref` content defined by D6 |
| CT-039 entity payload · CT-040/CT-070 view declaration | refined | Schema views are versioned renders over statements (D6) |
| CT-072 KE cursor · CT-073 change feed · CT-025 Agent Monitors | supported | Statement and revision versions give the monotone `version` per cell (D5, D6) |
| **CT-F1-1** type and predicate registry (incl. datatypes, vocabularies, lifecycle) | **produced** (control plane, owner F1) | §3.7, D2, D3, D9; consumers F2–F6, H1 (facet vocabulary), I3 (enrichment field mapping), B1 views |
| **CT-F1-2** claim and evidence tables | **produced** (schema F1; writer F2) | §3.2–§3.3, D4; consumers F3, F4, F5, F6, E5 (purge), K3 |
| **CT-F1-3** mention table | produced (schema F1; writer F2) | §3.1; consumer F3 |
| **CT-F1-4** membership and resolution-decision tables | shape F1; content F3 | §3.4; consumers F4, F5 |
| **CT-F1-5** statement table and current-value projection | shape F1; writer F4 | §3.5, D5; consumers F5, FC-2 renderer, H5 joins |
| **CT-F1-6** entity revision record | shape F1; writer F4/F5 commit | §3.6, D6; refines CT-069 |
| **CT-F1-7** projection spec | F1 declares; F5 builds | D8: which predicates feed which backend, the encoding, the watermark |
| **CT-F1-8** source mapping (external schema@v → predicates@v) | F1 format; F2 authors | D9; vendor and structured-data onboarding |

---

## 3. The data model

```
 SOURCE SIDE (immutable, per source)                  RESOLUTION (F3)          ENTITY SIDE (derived, versioned)
 observation (E1) ──▶ extraction artifact (INV-2) ─┐
                                                   ├─▶ mention ──▶ membership ──┐
                     evidence ◀── claim ───────────┘  (source-scoped) (tx-time)  ├─▶ statement ──▶ entity revision ──▶ FC-2 pages,
                     (per witness) (per source;                                  │   (value group;  (per entity,      schema views,
                                    lifecycle versions)                          │   support set,   rev)              Agent Monitors
                                                                                 │   rank, truth)
                     derived statements (aggregates over a KE cut) ──────────────┘
 REGISTRIES (versioned, replicated): types · predicates · datatypes · vocabularies · source mappings · schema views · calibrators
 PROJECTIONS (rebuildable, watermarked): adjacency · attribute postings · name/alias FTS · entity vectors · series · geo · support index
```

Every KE row carries `t_ke_commit` (the transaction time, 14_B3 D8), `scope` (`public` | `tenant:<id>`, C3) and the logical key it versions (INV-13).

### 3.1 Mention (CT-F1-3; written by F2, consumed by F3)

| Field | Type / rule |
|---|---|
| `mention_key` | `H128(source_key, signature, sigver)`. Stable across observations of one source while the signature holds |
| `source_key` | web: the observation's `url_key` (14_B3 D1) · vendor: `(vendor, dataset, record_key)` · live feed: `(feed, entity key)` · agent job: `(job_id, item_id)` |
| `signature` | `{role, normalised surface form, type hint}`. `role` ∈ `page_subject`, `record_subject`, `field:<path>`, `inline` (with the predicate role, e.g. `author#2`) |
| `sigver` | version of the signature normaliser (a registry artifact) |
| `blocking_keys` | identifiers (domain, registry numbers, DOI, ORCID), name tokens, geo cell (F3's input) |
| `first_obs_id`, `last_obs_id`, `t_ke_commit` | witness bounds |

### 3.2 Claim (CT-F1-2; one source's assertion; immutable content, versioned lifecycle)

| Field | Type / rule |
|---|---|
| `claim_id` | `H128(subject mention_key, predicate_id@version, value_kind, value_key, object mention_key?, qualifier identity, stated valid interval, source_key, extractor definition digest)` (D4) |
| `subject` · `object` | mention keys; `object` only for relation predicates. **Never an entity id** (D1) |
| `predicate` | `predicate_id@version` (registry) |
| `value_kind` | `VALUE` · `SOME_VALUE` · `NO_VALUE` (F3; D4) |
| `polarity` | `affirm` · `deny` (an explicit denial of a specific value; rare) |
| `value` | typed union per the datatype registry (D3). `value_key` is the normalised equality key at the predicate's declared semantics |
| `qualifiers` | `[(qualifier_predicate@v, typed value)]`: role title, ordinal, point in time, scope, determination method |
| `valid` | `[from, to)`, half-open, with per-bound precision and before/after; `valid_basis` ∈ `STATED` · `SOURCE_DATED` · `UNKNOWN` (D7) |
| `source_class` | `crawl` · `user_fetch` · `vendor` · `api` · `live_feed` · `agent_job` (HD-8, C3) |
| `method` | `structured_markup` · `wrapper` · `llm` · `rule` · `vendor_mapping` |
| `extractor` | definition digest (code, model id, prompt, schema, parameters; 14_B3 D1 artifact rule) · `mapping@version` for vendor and markup rows |
| `assertion_scope` | `(source_key, extractor digest, declared predicate set)` for scoped replacement (A6-086) |
| lifecycle versions `(claim_id, ts)` | `state` ∈ `active` · `retracted` · `withdrawn` · `purged`, plus `basis` and `t_witness` (D4) |

### 3.3 Evidence (one row per observation run that asserted the claim)

`(claim_id, obs_id, artifact_key, locator {text artifact + [start, end) | record field path}, quote_hash, t_witness, witness_basis ∈ {t_pub, t_fetch, t_deliver, t_event}, extraction_score, extraction_confidence, calibrator@v, t_ke_commit)`. Full rows are kept 30 days (`evidence_full_days`, proposed). After that, compaction keeps the first and last witness per claim plus a count.

### 3.4 Membership and resolution decision (CT-F1-4; F3 owns the content)

`membership(mention_key → entity_id, tx [ts_from, ts_to), decision_id)`. `decision(decision_id, kind ∈ {mint, match, merge, split, unmerge, type_correction}, inputs (membership revisions read), evidence, policy@v, t_ke_commit)`. Redirects for merged-away ids are decision outputs (11_B1 D13; A6-080).

### 3.5 Statement (CT-F1-5; F4 writes it, F1 fixes its shape)

| Field | Type / rule |
|---|---|
| `statement_key` | `H128(entity_id, predicate@v, value_kind, value_key, separator-qualifier key)`; for relations, `value_key` = the object's entity id |
| `support` | the claim ids, grouped by F4's provenance groups (copies are one group); top-k cited supports go to the support index |
| `support_sources` | a digest of ≤ 8 source keys (host hash, vendor id) plus an overflow flag, for read-time removal (D10) |
| `valid` | the consensus interval(s) |
| `truth_status` | `accepted` · `disputed` · `unknown` · `withdrawn` (DI-106) |
| `rank` | `preferred` · `normal` · `deprecated` (F3) |
| `truth_probability` | calibrated, or null if the policy does not calibrate |
| `policy@v` · `explanation_ref` | F4 |
| versions `(statement_key, ts)` | INV-13 |

**Derived statements** have the same shape with `source_class = derived` and provenance `(derivation artifact key, input KE cut)`. Examples are `citationCount`, `hIndex`, `worksCount` and `topResearchers`.

### 3.6 Entity revision (CT-F1-6; refines CT-069)

`(entity_id, rev, ke_commit_ts, status ∈ {live, merged_into(survivor), split(new ids), suppressed, deleted}, primary_type, types[], labels{lang → name}, aliases[], statement_vector_digest, membership_version, policy@v, changed_fields[predicate ids and view paths], renders[(view, view_version, render_version, digest)], inputs_cut)`. FC-2's `render_inputs_ref` points at `renders` and `inputs_cut`.

### 3.7 Registries (CT-F1-1)

- **Types:** id, name, parents (multiple), public namespace, expected predicates, lifecycle.
- **Predicates:** D3.
- **Datatypes and vocabularies:** enumerations with versions.
- **Source mappings:** D9.
- **Schema views:** `(public type, version) → render rules`.
- **Calibrators:** `(extractor digest, predicate) → calibration function@v`.

Every registry is small (≤ 10⁶ rows), append-only with lifecycle states, replicated to every KE replica and pipeline worker, and released through the K1 gate.

---

## 4. Decisions

### D1 — The representation spine: seven record families, and claims never name entities

**Decision.**
- The KE stores mentions, claims, evidence, memberships, statements, entity revisions and derived statements, plus registries (§3).
- **A claim's subject and object are source-scoped mentions.** Only memberships map mentions to entities. Statements are built by joining claims with the memberships current at the transaction time.
- A merge, split or unmerge therefore writes membership versions and statement versions, never claims.

**Evidence class:** E4 (F3, F5: claims and references are separable, and a claim is a reified statement), E5 (A6-073, DI-098; A6-085, DI-110), E2 (F2: relations with "id, when available").
**Options considered:**
- (a) claims keyed directly by entity id;
- (b) claims keyed by mention, with resolution as a separate versioned mapping;
- (c) no claims: mutable entity records with field-level sources.

**Why not the others:**
- (a) makes every merge rewrite all claims of the losing entity (≈ 100 claims × 2 sources per entity, N2–N3). It makes splits require re-attributing claims whose original mention is no longer known. And it makes an as-of read at `T_tx` before the merge impossible without the old claim versions.
- (c) is HD-6's rejected alternative (last-writer-wins). It loses alternatives and history (R3, R4).

**Invariant:** INV-9 (resolution at the bound K; 14_B3 INV-9 addition); **INV-F1-a** (proposed): no claim or mention row contains an entity id, and entity attribution is always `claim ⋈ membership@T_tx`.
**Failure mode:** **A statement build reads memberships at a different timestamp than the claims**, so a merged-away entity shows a fact from the survivor. *Mitigation:* statement builds are KE transactions that read memberships and claims at one snapshot and commit at one `ts_c`, the 14_B3 D8 single-timestamp rule. ER decisions are conditional on the membership revisions they read (14_B3 D12).
**Implication for the spec:** F2 writes mentions and claims. F3 writes memberships and decisions. F4 writes statements. Part VII documents the join as the only path from source to entity.
**Outline delta:** CONFIRMS HD-6 and DI-098; EXTENDS 14_B3 D1 ("subject ref" is a mention key).

### D2 — Ontology strategy: a governed closed core plus a versioned extension registry

**Decision.**
- **Core types** (C0 internal), with multiple inheritance (schema.org-style, F10):
  - `agent` → `person`, `organization` (→ `company`, `educational_institution`, `research_institution`, `government_body`, `nonprofit`);
  - `creative_work` → `publication` (→ article, preprint, book, dataset, …), `venue`;
  - `place` → `administrative_area` (country, region, city), `point_of_interest`;
  - `event` → `funding_round`, `acquisition`.
- Each entity has one **primary type**, which fixes its public namespace at minting (D6). Other types are `instance_of` statements.
- **Public exposure** follows 11_B1 D13: `company`, `person`, `publication` C0; `place` C1; `custom` C2; flight-style C2; `product` C3. Extension examples (Q-13): `podcast`, `podcast_episode`, and `flight_service` with its live state in a live store (§5).
- **Lifecycle:** `proposed → pending → active → deprecated → retired`.
  - Pending terms are extracted and evaluated but not served.
  - Activation needs a definition, a datatype, a cardinality, a temporal kind, a truth policy and an F6 eval slice.
  - Retired ids stay reserved forever.
- **Open-IE strings never become queryable predicates.** Unmapped relation phrases are kept as `raw:` claims in a quarantine namespace. They are excluded from statements, statistically mined to propose predicates (demand-driven, meta-plan §3.2.1), and never matched by typed predicates (12_B4 D8 invariant).
- **Tenant custom types** (Websets `custom`, Agent Monitors fields; C2/C3) live in a `t:<tenant>:` namespace. They use the same datatypes (Agent Monitors' seven types map onto D3) and never mix into shared statements (Q-33).
- **Alignment.** External vocabularies (schema.org JSON-LD from D2, Wikidata ids, vendor schemas) enter through versioned source mappings (D9). External ids are identifier predicates that feed F3 blocking.

**Evidence class:** E4 (F7: a fixed ontology vs Open IE; F10: schema.org lifecycle and lax ranges), E3 (F1: "ontology-shaped"), E2 (F2; 11_B1 D13), E5.
**Options considered:**
- (a) open IE (lexical relations);
- (b) adopt an external ontology wholesale (schema.org or Wikidata properties);
- (c) a small governed core with registry extension and mapped alignment.

**Why not the others:**
- (a) cannot evaluate typed predicates or cardinality (R5).
- (b) imports thousands of properties we cannot evaluate or render. Wikidata has rich but community-defined semantics that change by consensus, and schema.org "is not intended as a universal ontology" (F10). An imported term would need our own datatype, cardinality and truth policy anyway.

**Invariant:** INV-20 (inference never relaxes a hard constraint: an unmapped phrase never satisfies a typed filter); INV-15.
**Failure mode:** **Ontology sprawl.** Predicates proliferate with overlapping meanings, and recall splits across them. *Mitigation:* activation requires an eval slice and a reviewer; a near-duplicate predicate check runs on labels, domain and range; usage metrics retire dead predicates (RK-F1-2).
**Implication for the spec:** CT-F1-1 owner F1. F6 owns the activation gate. H1 reads the registry as its facet vocabulary.
**Outline delta:** CONFIRMS Q-13 and Q-22; EXTENDS HD-6 ("core types + an extensible schema").

### D3 — The predicate registry: what every predicate declares

**Decision.** A predicate is `predicate_id@version` with:

| Declaration | Values | Why |
|---|---|---|
| domain types · range | types; or a datatype from the registry | R5 |
| datatype (fixed, versioned set) | `entity_ref(types)`, `string`, `monolingual_text(lang)`, `identifier(scheme)`, `url`, `email`, `phone`, `boolean`, `quantity(decimal, unit, lower, upper)`, `money(amount, currency)`, `time(instant, precision, before, after, tz)`, `interval`, `geo_point`, `geo_shape`, `postal_address`, `opening_hours` (with exception calendars, A6-074), `enum(vocab@v)`, `series_chunk` | a small fixed set, as in Wikibase (F3); Agent Monitors' seven types map onto it (F2) |
| cardinality | `single` · `multi` · `single_per(separator qualifiers)` · `single_at_valid_time` | F4 conflict logic (F7's functional predicates; F3's separator) |
| temporal kind | `static` (founded year) · `state` (headquarters, employer) · `event` (a funding round's date) · `series` (monthly visits) · `identifier` | sets the valid-time rules (D7) and the projection target |
| qualifiers allowed | e.g. `employer`: `title`, `location`; `author`: `ordinal` | order and roles (F2) |
| unit dimension · normaliser@v | e.g. currency, count | prevents unit errors |
| inverse · symmetric · transitive | e.g. `subsidiary` ⇄ `parent_organization`; `located_in` transitive | adjacency projection, containment queries (F5); never materialised as claims |
| closed-world scopes | `(source class or source, predicate)` pairs that may emit `NO_VALUE` (e.g. an official registry's officer list) | INV-15; A6-082 |
| sensitivity | `public` · `personal` · `sensitive` (sensitive predicates are not stored) | D10; K3 |
| projection flags | graph, attribute index (eq / range / geo), FTS, entity-vector text, series, geo | CT-F1-7 |
| truth policy | `policy_id` (F4) | R3 |
| public view refs | `(type, view version, path)` | D6 |
| lifecycle | D2 | D9 |

**Composite values.** A compound fact with no identity of its own (a postal address, money, opening hours) is a composite datatype. A compound fact that has its own claims, dates and participants is an **event entity**, for example a funding round with amount, date, lead investor and participants. Nothing is flattened into "lazy" triples (F7, CVTs). Employment and education are relation statements with qualifiers plus a valid interval, matching Exa's `workHistory` (F2).

**Series.** Predicates with `temporal kind = series` store one claim per **(source, entity, predicate, delivery window)** whose value is a `series_chunk`: an array of `(interval, value)` points. A series of monthly visits from one vendor delivery is one claim, not 24. This keeps per-source provenance at chunk granularity and the claim count bounded. The series projection explodes chunks into the time-series backend (D8).

**Evidence class:** E4 (F3, F6, F7, F9), E2 (F2), E5.
**Options considered:**
- (a) schema-less key/value attributes per type (TAO-style per-type key lists, F6);
- (b) a typed predicate registry with declared semantics;
- (c) types inferred from data.

**Why not the others:**
- (a) lacks cardinality, temporal kind and closed-world scope, which are the three things truth and querying depend on.
- (c) makes every query plan's semantics drift with the data.

**Invariant:** **INV-F1-b** (proposed): every claim, statement and projection row names `predicate_id@version`, and a predicate id is never reused.
**Failure mode:** **A unit or scale error** (revenue in thousands parsed as units). *Mitigation:* the unit dimension is declared; source mappings declare units; a per-source distribution-shift alarm runs (F6); the offending mapping is quarantined and its claims withdrawn by `mapping@v`, which is lineage-addressable (INV-5).
**Implication for the spec:** CT-F1-1. F2 validates every claim against the registry at write. F5 compiles operators from the declarations.
**Outline delta:** EXTENDS 12_B4 D8 (the KE's typed predicates have a declared home).

### D4 — The claim schema, source-keyed claim identity, value kinds and the claim lifecycle

**Decision.**

1. **Schema** as §3.2. Each claim is one source's assertion, with its value kind, polarity, typed value, qualifiers, stated valid interval and provenance. Evidence rows (§3.3) record every observation run that asserted it.
2. **Identity (refines 14_B3 D1).**
   - `claim_id` hashes the **source key** and the subject mention key instead of the `obs_id`. The full formula is in §3.2.
   - What 14_B3 D1 guaranteed is kept: one source's assertion; the same fact from two sources is two claims; a re-run of the same extractor version on the same input reproduces the same claim; a new extractor version replaces the assertion set within its declared scope (A6-086).
   - What is added: **re-observing the same source asserting the same thing is the same claim** plus one evidence row.
   - The INV-2 artifact is still per observation (`artifact_key = H(extractor digest, obs_id)`). Claims are the deduplicated logical keys that evidence rows attach to that artifact.
3. **Value kinds** (F3):
   - `VALUE`.
   - `SOME_VALUE`: the source says a value exists and does not give it ("a CEO, undisclosed").
   - `NO_VALUE`: the source asserts absence. It is accepted only from a declared closed-world scope (D3); from any other source it is stored with `value_kind = NO_VALUE` and `scope_status = undeclared`, and F4 ignores it.
   - **A missing claim is unknown** (INV-15).
4. **Lifecycle** (versions keyed `(claim_id, ts)`, INV-13):
   - `active`: first witnessed, or re-asserted.
   - `retracted(t_witness)`: a **scope-complete** assertion set from the same source and extractor omits it. Only complete sets count: a full page extraction, or a vendor snapshot declared complete for its partition (A6-061). A truncated delivery or a failed extraction proves nothing.
   - `withdrawn(basis)`: source suppression, vendor withdrawal, or replacement by a new extractor version's scope.
   - `purged`: a tombstone after RM2.
   - A retraction is **evidence of change, never a negation**. F4 may use it to close a valid interval or to lower recency weight. It never emits `NO_VALUE`.

**Numbers.** Under observation-keyed ids, every re-extraction mints new ids for every repeated fact. That is 8.64×10⁹ claim mutations a day (N4), each changing a statement's support set and so producing a statement version. Under source keys with `claim_change_fraction` 0.2, there are 1.73×10⁹/day ≈ **2.0×10⁴/s** claim-lifecycle versions, and 10⁵/s cheap evidence appends that are append-only, partitioned by source and not MVCC-versioned. 14_B3 N7 sized the MVCC window at 10⁵–10⁶ updates/s. This decision puts the KE near the bottom of that band: ≈ 5×10⁴/s once statements, memberships and revisions are included.

**Evidence class:** E4 (F3, F5), E3 (F1: "provenance, timestamp and confidence"; "every claim traces back to the exact delivery"), E5 (A6-061, A6-074, A6-086; arithmetic over N4).
**Options considered:**
- (a) observation-keyed claims (14_B3 D1 as written);
- (b) source-keyed claims plus evidence rows;
- (c) statement-only storage with source lists (no per-source claim).

**Why not the others:**
- (a) is correct but makes every recrawl a support-set rewrite: churn of about 5×, and a statement version for every witness.
- (c) loses per-source values and qualifiers, so F4 cannot weigh disagreeing sources, and withdrawal of one source cannot be applied precisely.

**Invariant:** INV-2, INV-13, INV-15, INV-16 (keys: `claim_id`; `(claim_id, obs_id)` for evidence); **INV-F1-c** (proposed): a retraction never produces a `NO_VALUE`, and `NO_VALUE` counts only under a declared scope.
**Failure mode:** **Mention-signature churn.** A site redesign changes its name rendering, so every claim on 10⁶ pages gets a new subject mention key and therefore a new claim id: claim mutations spike and F3 sees a wave of new mentions. *Mitigation:* `page_subject` and `record_subject` roles carry no surface form; `sigver` normalisation; a per-source claim-churn alarm (churn above 3× its 7-day median); and the old claims retract only on a scope-complete set, so statements keep their support until the new mentions resolve (RK-F1-1).
**Implication for the spec:**
- F2 implements extraction into this shape and the scope-complete rule.
- F4 consumes lifecycles.
- E4's FC-1 consumer applies assertion sets idempotently.
- X2 records the 14_B3 D1 refinement (CF-F1-1).

**Outline delta:** REFINES 14_B3 D1 (claim identity); CONFIRMS DI-099, DI-111; EXTENDS INV-15 (encoding) and DI-086 (the scope-complete retraction rule).

### D5 — Statements, ranks, the current-value projection, derived values and the three confidences

**Decision.**
- A **statement** groups the claims that, under current memberships, say the same thing about one entity (§3.5). F4 assigns `truth_status`, `rank` and an optional `truth_probability`.
- The **current-value projection** (Wikidata's "truthy", F4) is computed at read time from the stored statement versions. For each `(entity, predicate, separator key)` it takes the best-rank, non-deprecated statements whose valid interval contains the query's valid time, by default "now". A `single` or `single_at_valid_time` predicate with two preferred values at one valid time is a **dispute**, returned with both values and their citations (R3).
- **Derived statements** (aggregates over the graph) are recomputed from a KE cut by declared derivations. They are never independent evidence for F4: a derived `citationCount` and a vendor's `citationCount` are separate inputs to the field's policy.
- **Three confidences** live on three different records:
  - `extraction_confidence` (evidence; a calibrated reading fidelity per extractor and predicate; F7's Platt-style calibrator, versioned);
  - source trust (F4's tables; per source × predicate);
  - `truth_probability` (statement).

  The public `grounding[].confidence` (11_B1 §4.1) is statement-level.

**Evidence class:** E4 (F3, F4, F7), E2 (11_B1 §4.1 grounding), E5 (DI-106).
**Options considered:**
- (a) materialise only the current value;
- (b) statements with ranks, current value at read time;
- (c) one confidence number per claim.

**Why not the others:**
- (a) cannot answer "what else did sources say" (INV-5), and it loses valid-time history.
- (c) conflates reading errors with source errors. KV shows extractor scores "cannot necessarily be interpreted as probabilities" (F7).

**Invariant:** INV-5; **INV-F1-d** (proposed): extraction confidence, source trust and truth probability are distinct stored quantities, and only the last is exposed as a fact's confidence.
**Failure mode:** **A derived aggregate counted as corroboration** (a derived `worksCount` agreeing with a vendor's inflates confidence). *Mitigation:* `source_class = derived` is excluded from F4's evidence sets by type (K-F6 analogue).
**Implication for the spec:** CT-F1-5. F4 owns the policy. F5 implements the read-time projection. H5 renders disputes into payloads as preferred value plus alternatives in `extended`.
**Outline delta:** EXTENDS DI-106 (where truth outputs live) and 11_B1 D13 (dispute rendering).

### D6 — Entity identity, entity revisions and public schema views

**Decision.**

1. **Id format.** `{entityHost}/<ns>/<opaque>`.
   - `<opaque>` is ≥ 64 random bits, encoded as 11 base62 characters (≈ 65.5 bits; a design choice, Q-51; ADR-081), and minted put-if-absent in an id registry. At 3×10⁹ entities a 64-bit space has ≈ 0.24 expected colliding pairs, so the registry check is required, not optional.
   - `<ns>` is the public namespace of the primary type at minting (`organization`, `person`, `publication`, `place`, …) and **never changes**. A type correction is a revision (`instance_of`, `primary_type`), not a new id. The id keeps resolving; the namespace is a routing hint, as Exa's `organization` path versus its `company` discriminator shows (F2).
   - A true conflation (one id that was two things) is an F3 split, not a type change.
2. **Revisions** (§3.6).
   - `rev` increments when the statement set or any active public render changes, never on witness-only evidence. At `entity_change_fraction_day` 0.01 that is ≈ 347 revisions/s (N7).
   - `changed_fields` lists predicate ids and view paths, which Agent Monitors' change feed and Monitors' change detection consume.
   - `status` follows FC-2 (CT-069).
3. **Schema views.**
   - A view `(public type, version)` is a declarative render from best-rank statements to Exa's closed `properties`, with selection, composition, ordering, reference rendering and derived-field rules:
     - selection: best rank at valid time "now";
     - composition: `headquarters` from a `postal_address` statement plus `located_in` references;
     - ordering: `authors` by the `ordinal` qualifier;
     - references: `company.id` when the object mention has a membership, otherwise the name only;
     - derived fields: research aggregates.
   - The payload's `version` is the view version, never `rev` (11_B1 D13).
   - Renders are stored per revision as `render_version` (the FC-2 backfill unit) and validated against the pinned schema (INV-18).
   - A new view version runs dual renders for B1's 90-day window as a column backfill.

**Evidence class:** E2 (F2; 11_B1 D13), E4 (F5: IRI permanence), E5 (birthday arithmetic).
**Options considered for the namespace:**
- (a) type in the path, re-minted on a type change;
- (b) type in the path, frozen at minting;
- (c) no type in the path.

**Why not the others:**
- (a) breaks INV-9 on every type correction.
- (c) diverges from Exa's URL form and B1's exact entity-page namespace, which is filterable by path (`includeDomains: ["{entityHost}/person"]`, 11_B1 §4.10). (b) keeps it.

**Invariant:** INV-9, INV-18, INV-13 (`rev` order).
**Failure mode:** **A view change ships without a version bump**, so strict `compat` clients reject the new field. *Mitigation:* CI renders a golden entity set under every active view and diffs it against the pinned schema (INV-18). An added property in `compat` requires a version (11_B1 D13).
**Implication for the spec:**
- F3 mints ids.
- F4/F5 commit revisions.
- The web stack's renderer consumes FC-2.
- B1's `{entityHost}` rule gains "namespace frozen at minting" (CF-F1-3).

**Outline delta:** REFINES 11_B1 D13 (namespace semantics; `rev` vs `version`); CONFIRMS INV-9.

### D7 — Time: bitemporal claims and statements, witness time, MVCC storage and the history horizon

**Decision.**

1. **Four times.**
   - **Valid time**: on claims (stated) and statements (consensus).
   - **Witness time**: on evidence; `t_pub` when the source dates its assertion, otherwise `t_fetch`/`t_deliver`, with the basis recorded.
   - **Observation clocks**: on observations, as today.
   - **KE transaction time** `t_ke_commit`: on every KE row (14_B3 D2, D8).
2. **No valid time from crawl time.**
   - `valid_basis = STATED` only when the source states the interval or instant.
   - `SOURCE_DATED` only for event predicates whose occurrence the source dates by its own publication, e.g. "announced today" with `t_pub` known.
   - Otherwise the basis is `UNKNOWN`. The witness time still bounds the fact ("held at some time ≤ `t_witness`"), which F4 uses for recency.
3. **Corrections** are new transaction-time versions that may carry earlier valid intervals (F8). A vendor's back-dated correction becomes visible at its commit and never rewrites earlier transaction time (K-F3).
4. **As-of** (RM-KA, C2): memberships and statements as of `T_tx`, filtered by `T_v`; removal dominates (14_B3 D13).
5. **MVCC storage** (14_B3 D8 delegates it to F1).
   - Every versioned key (claim lifecycle, membership, statement, revision) is stored as `(key, ts, op, payload)` version rows, with a latest-version index per key.
   - Fine-grained versions are retained for the MVCC window (≈ 1 h, PROPOSED in 14_B3). Promoted bases are cut every 6–24 h and retained 7 days.
   - Beyond the window, **a compacted history keeps statement, membership and revision versions for 365 days** (`revision_retention_days`). Claims and their lifecycles are kept while servable, because they are the evidence. Evidence rows are full for 30 days, then first/last.
   - **The as-of horizon is 365 days.**
6. **Payload retention interaction** (G1 B7: 180 days).
   - An as-of read between 180 and 365 days back cites at URL and observation level: `obs_id`, URL and `t_fetch` survive policy expiry under the R3 amendment to INV-1.
   - Span-level quotes beyond 180 days are not re-hydratable. Only `quote_hash` remains, to verify a quote someone holds.

**Evidence class:** E4 (F8, F5), E5 (DI-100, A6-062; 14_B3 N7; B2 rows).
**Options considered:**
- (a) unitemporal (transaction time only);
- (b) bitemporal with valid time inferred from `t_pub` or `t_fetch` when not stated;
- (c) bitemporal with stated valid time, recorded witness time and an explicit `UNKNOWN` basis.

**Why not the others:**
- (a) cannot answer "who was CEO in 2024" (R4).
- (b) invents history: a page crawled in 2026 saying "CEO X" does not mean X became CEO in 2026 (DI-100's "never infer valid time from crawl time").

**Invariant:** INV-7; **INV-F1-e** (proposed): valid time never derives from an observation or transaction clock, and `valid_basis` is always set.
**Failure mode:** **A mapping bug stamps `valid_from = t_fetch` for a vendor feed**, and "as of 2025" answers drop real facts. *Mitigation:* a per-source and per-predicate `valid_basis` histogram alarm (a sudden `STATED` share with `valid_from ≈ t_fetch`); the mapping version is quarantined and its claims withdrawn by `mapping@v`; a re-map backfill follows (D9).
**Implication for the spec:**
- F1 owns MVCC layout and the horizon.
- F5 implements as-of operators.
- B2 adds the proposed rows.
- K1 uses as-of cuts for frozen evaluations (14_B3 D13).

**Outline delta:** DISCHARGES 14_B3 D8 ("F1 owns MVCC storage") and D13 ("F1 sizes the horizon"); CONFIRMS DI-100.

### D8 — Storage: versioned columnar tables on the shared substrate as the system of record; per-backend projections

**Decision.**

1. **Tables are the truth** (HD-2), on the one table substrate (HD-1).
   - `ke_claims` and `ke_evidence` are clustered by `source_key` bucket. Ingest, scoped replacement and source withdrawal are then bucket-local appends.
   - `ke_mentions` and `ke_membership` are clustered by mention bucket, with an entity-keyed index.
   - `ke_claims_by_entity` is a **derived, rebuildable projection** of claims joined to current memberships, clustered by entity bucket. It is the input to statement builds, citation hydration and entity-scoped erasure (66 TB, §0).
   - `ke_statements`, `ke_revisions` and derived statements are clustered by `(primary type, H(entity_id) mod N)`. That co-locates an entity's whole entity-side state, so most KE transactions are single-partition (14_B3 D8 "single owner per resolution cluster"). Cross-bucket merges use the primary-record two-phase commit.
   - Registries are small replicated tables.
   - Partition specs may evolve without rewriting (F9).
2. **Projections** (CT-F1-7; F5 builds and serves them):
   - **adjacency**: both directions per relation statement, with predicate, `statement_key`, valid interval and rank, plus per-`(entity, predicate)` counts for hub planning (F6);
   - **attribute postings** (eq, range and geo encodings per the predicate's flags);
   - **name and alias FTS** (12_B4 D7b);
   - **entity vectors** (rendered profile text through CT-016, model-versioned);
   - **series** (exploded chunks);
   - **geo**;
   - **support index** on NVMe (statement → top cited supports, ≈ 24 TB per replica).

   Each projection consumes the KE commit log in `ts` order per partition, applies idempotently on `(key, ts)`, publishes an applied watermark (CT-067), and is **rebuildable from the tables at a cut** (base promotion, 14_B3 D8 step 5). Both directions of an edge come from one statement version at one `ts`, so there are no hanging inverses (contrast TAO, F6).
3. **The RAM hot set** stays B2's formula (`ke_hot_bytes`: entity vectors + FTS + adjacency + claim postings = 13.1 TB per replica). Provenance and citations come from the NVMe support index and the warm tables.

**Evidence class:** E4 (F4, F5, F6, F9, F10), E3 (F1: several backends; A5), E5 (§0 arithmetic; A6-085).
**Options considered:** see §6. They are (a) a property-graph database; (b) an RDF quad or triple-term store; (c) one document per entity; (d) a TAO-style objects-and-associations store; (e) columnar claims plus projections (chosen).
**Why not the others:** in short (§6 has the full comparison):
- (a) and (d) cannot hold per-source qualified versions of one edge without reification, and give no history.
- (b) costs ≈ 6×10¹² triples and month-scale reloads (F4).
- (c) rewrites documents on every merge and duplicates history.

**Invariant:** INV-3 (projections are readable only through `t_safe` and promotions), INV-11, INV-13, INV-16; **INV-F1-f** (proposed): every projection is a pure function of the KE tables at a cut plus versioned definitions, so it can be dropped and rebuilt.
**Failure mode:** **A projection rebuild is slower than the base-retention window** (7 days), so a corrupted projection cannot be replaced before its predecessor base expires. *Mitigation:* projections are partitioned by entity bucket and rebuilt in parallel. The rebuild time per projection is a K2 SLO (PROPOSED ≤ 24 h at the design point, so 1–2 months, Wikidata's figure, is the explicit anti-target). A projection failing validation stays on its previous base, and the watermark stall is handled by 14_B3 D8's `t_safe` rule.
**Implication for the spec:**
- F1 owns the table layouts and CT-F1-7.
- F5 owns the engines (HD-4; X3 compares concrete engines).
- E1 and E2 own the substrate.
- G4 aligns encodings for geo and range postings.

**Outline delta:** CONFIRMS HD-1, HD-2, DI-110; RESOLVES the ledger's storage-options question for F1; feeds GAP-L2-1 (degree counts).

### D9 — Schema evolution and source onboarding

**Decision.**

1. **Ids are never reused** (types, predicates, qualifiers, vocabulary codes, views). Renames keep ids (F9).
2. **Compatible (metadata-only) changes:** a new type or predicate; a new optional qualifier; a new code in an open vocabulary; wider precision; new projection flags. These need no backfill.
3. **Semantic changes** mint `predicate@v+1`: a unit or meaning change, a cardinality change, datatype narrowing, a domain or range change, or an equality-semantics change.
   - The registry records a mapping `@v → @v+1`, either *deterministic* (a pure transform of stored claims, run as a derived-column backfill, E2) or *re-extract* (a new extractor scope, run as an FC-1 backfill).
   - Both versions coexist until the new one is output-complete at a cut. Then statements switch in one KE transaction per bucket, and the old version is `deprecated`.
   - Claims under `@v` keep `@v`'s meaning for as-of reads (DI-081).
4. **Views** pin predicate versions and bump their own version only when the payload changes (D6).
5. **Compatibility gate.** Registry changes pass a transitive check against every registered internal consumer (F2 extractors, F4 policies, F5 plans, views, H1 facets) before activation (F9).
6. **Source mappings** (CT-F1-8): `(source schema@v) → predicates@v` with units, a date and time-zone policy and a completeness declaration (is a delivery partition-complete?).
   - Records that fail validation stay in the observation layer and are quarantined with a per-source alert (DI-081).
   - Onboarding a new dataset means writing a mapping, a dry run into a shadow scope, F6 sampling, and activation. That process is how "first delivery to queryable entities in days" (N10) becomes a mapping problem, not a pipeline problem. At ≈ 3.9×10³ rows/s for 10⁹ rows in 3 days, ingest bandwidth is not the constraint.

**Evidence class:** E4 (F9, F3), E3 (F1), E5 (DI-081, DI-083).
**Options considered:**
- (a) in-place schema edits;
- (b) versioned predicates with mappings and backfills;
- (c) never change a predicate, only add new ones.

**Why not the others:**
- (a) silently re-interprets history: the "name reuse un-deletes" hazard (F9).
- (c) accumulates zombie predicates and splits recall.

**Invariant:** INV-F1-b, INV-2 (backfills are keyed derivations), INV-3 (the switch happens at an output-complete cut).
**Failure mode:** **A semantic change is shipped as "compatible"** (e.g. `employees` redefined from headcount to headcount band). *Mitigation:* the compatibility gate classifies by declared semantics, not by datatype alone, and requires a reviewer; F6 distribution diffs on a golden set block activation.
**Implication for the spec:** F1 owns the rules. E2/E5 run backfills. F2 owns mappings. F6 gates.
**Outline delta:** CONFIRMS DI-081, DI-083; EXTENDS E5 (KE schema migrations).

### D10 — Removal, tenancy, sensitivity and agent write-back in the representation

**Decision.**
- **Read-time removal keys** (CT-071; INV-4).
  - Claims carry `source_key`, and statements carry `support_sources`. A KE exact operator drops a statement whose supports are all suppressed, and drops suppressed citations from the rest (14_B3 D8 step 8). Construction then withdraws the claims and F4 recomputes.
  - Probe budget: 7,500 queries/s × ≈ 100 statements × 2 sources ≈ 1.5×10⁶ probes/s, inside 14_B3 N8's ≤ 10⁷/s per region.
- **Entity-scoped erasure.** Suppress the `entity_id` (reserved forever, INV-9). Find its claims through `ke_claims_by_entity` and memberships, and hand them to E5's purge. Tombstones keep hashed mention keys, so a re-crawl's mentions are re-suppressed at resolution.
- **Vendor withdrawal** withdraws that vendor's claims (support, not the entity; A6-060).
- **Scope column.** Tenant-private (C3) claims and statements carry `tenant:<id>`. Shared statements never include tenant support. A tenant's view is an overlay (public ∪ own scope) at query time.
- **Sensitivity.** `sensitive` predicates (health, sexual orientation, government ids of persons) are never stored. `personal` predicates are stored under K3's retention and erasure rules. **Personal contact details on shared person entities are excluded by default** (Exa's person schema has none, F2) pending the operator (`q_candidate` 1).
- **HD-8 write-back** (C3): `source_class = agent_job`, `source_key = (job_id, item_id)`. Evidence carries the job step's read-set tokens and cited URLs (INV-5). The trust prior is lower, and a statement whose only support is `agent_job` cannot reach `accepted` unless F4's policy allows it.

**Evidence class:** E5 (14_B3 D9, D11; A6-060), E2 (F2).
**Options considered:**
- (a) removal by recomputation only;
- (b) read-time source digests plus asynchronous withdrawal;
- (c) per-statement deny lists.

**Why not the others:**
- (a) ties RM1 to F4 rebuild latency.
- (c) duplicates the deny set into 3×10¹¹ rows.

**Invariant:** INV-4, INV-10 (tenant scope), INV-5.
**Failure mode:** **A statement's `support_sources` digest overflows** (> 8 sources), so a suppressed source hidden in the overflow is not checked at read. *Mitigation:* the overflow flag forces a support-index lookup for that statement at hydration. Overflowed statements are a small share (supports ≈ 2 per statement on average, `evidence_per_claim`).
**Implication for the spec:** K3 and E5 own removal mechanics; F1 owns the keys. I3/I4 own write-back. J2 owns tenancy.
**Outline delta:** CONFIRMS 14_B3 D11's KE reach; EXTENDS HD-8.

---

## 5. Worked example and the vertical schemas

**One fact through the layers** (fictional company "Northwind Labs"; the Juniper-style walkthrough of DI-108, applied to an organization):

1. **Crawl.** The homepage `url_key U` is crawled (obs O1). The extractor E@v3 emits a page-subject mention M1 = `H(U, page_subject/organization)` and a claim C1 `(M1, headquarters@1, postal_address "1 Main St, Springfield", valid UNKNOWN, source U, E@v3)` with evidence `(C1, O1, span, t_witness = t_fetch)`.
2. **Vendor delivery.** A vendor delivery (record R, version 7) maps through `vendorX@v2` to mention M2 = `H(vendorX/ds/R, record_subject)` and claim C2 (same predicate and value, source = the vendor record, `valid_from` 2023-04 `STATED`).
3. **Resolution.** F3 resolves M1 and M2 to entity `org/7Hq…` (memberships at ts₁). The statement build groups C1 and C2 into statement S, with two independent provenance groups, so it is `accepted` and `preferred`. Revision 1 renders `company@1.headquarters` (FC-2, L7).
4. **Recrawl, unchanged.** U is recrawled (O2) and E@v3 re-emits C1. Only an evidence row is added: no statement version, no revision.
5. **The company moves.** The homepage now says "500 Oak Ave" (O3). C3 is new. C1 is **retracted** at O3's witness time, because the page extraction is scope-complete. F4 sees a `single_at_valid_time` predicate, new evidence and a retraction, so S′ (Oak Ave) becomes `preferred` with `valid_from ≤ t_witness(O3)` and basis `UNKNOWN`. S keeps its history.
6. **Back-dated correction.** Vendor record R version 8 arrives three weeks later with `valid_from` = last month. It is a new transaction-time version with an earlier valid interval, and "as of last month" answers change only for reads with `T_tx` after its commit (F8).
7. **False merge undone.** A later false merge is undone by F3. Memberships change and the statements rebuild in one KE transaction. Claims C1–C3 are untouched (D1).

**Vertical schemas** (internal predicates; public `properties` are D6 views):

| Type (public, tier) | Predicates (datatype · cardinality · temporal kind) | Renders Exa's field (F2) |
|---|---|---|
| organization (`company`, C0) | `name`, `legal_name`, `alias` (string · multi · state); `domain`, `registry_id(scheme)`, `wikidata_id` (identifier · single_per(scheme) · identifier); `founded` (time · single · static); `description` (monolingual text · multi · state; LLM summary claims carry `method = llm`); `headquarters` (postal_address · single_at_valid_time · state) + `located_in` (entity_ref place); `employee_count` (quantity · single_at_valid_time · state, series-capable); `revenue_annual` (money · single_per(fiscal_year) · state); `funding_round` (entity_ref event · multi · event) with the event's `amount`, `date`, `round_name`, `investor`; `parent_organization` ⇄ `subsidiary`; `founder` (entity_ref person · multi · static); `web_visits` (series_chunk · series); `industry` (enum · multi · state) | `name`, `foundedYear`, `description`, `workforce.total`, `headquarters{…}`, `financials{revenueAnnual, fundingTotal (derived Σ rounds or vendor claim), fundingLatestRound (derived: the latest round event)}`, `webTraffic{…, history[]}`, `research{…}` (derived) |
| person (`person`, C0) | `name`, `given_name`, `family_name`, `alias`; `location` (entity_ref place or string · single_at_valid_time · state); `employer` (entity_ref organization · multi · state; qualifiers `title`, `location`; valid interval); `educated_at` (entity_ref organization · multi · state; qualifier `degree`); `orcid`, `profile_url` (identifier); `authored` ⇄ `author` | `name`, `firstName`, `lastName`, `location`, `workHistory[]{title, location, dates, company{id, name}}`, `educationHistory[]`, `research{worksCount, hIndex, …}` (derived) |
| publication (`publication`, C0) | `title`; `publication_date` (time with precision · single · static) → `year`, `date`; `pub_type` (enum); `language`; `author` (entity_ref person · multi; qualifier `ordinal`); `doi` (identifier); `abstract`; `published_in` (entity_ref venue); `cites` (entity_ref publication · multi) | `title`, `year`, `date`, `type`, `language`, `authors[]` ordered by `ordinal` with `id` when resolved, `doi`, `abstract`, `citationCount`/`referenceCount` (derived from `cites` in-/out-degree, or vendor claims) |
| place (`place`, C1) | `name`; `category` (enum · multi); `address` (postal_address); `location` (geo_point · single_at_valid_time); `phone`, `website`; `operating_status` (enum · single_at_valid_time · state); `opening_hours` (opening_hours · single_at_valid_time); `rating` (quantity with count · vendor-scoped, single_per(source)); `price_level` (enum); `located_in` (transitive) | the reference's `place` entity type is undocumented; this property set is a design choice (Q-51; ADR-081) |
| `custom` (C2) | tenant- or job-defined fields on the seven Agent Monitors datatypes, in the `t:` namespace (D2) | Websets `custom` (description 2–200 chars, F2); Agent Monitors cells |
| podcast, episode (extension example) | `podcast` ⇄ `has_episode`; `release_date` (time · event); `host`, `guest` (entity_ref person) | Exa Podcasts (01_A7 F12) |
| flight-style (extension example, C2) | identity and schedule only: `carrier`, `flight_number`, `scheduled_route` (static or state). **Live status is not a claim.** It lives in a live store (view b, Q-22), because 4M daily statuses changing within a minute (01_A7 F8) are state, not knowledge | Exa Flights (render-on-request) |

---

## 6. Trade-offs and alternatives (storage compared by mechanism)

| Option | Mechanism | Per-source provenance and qualifiers | History (valid × transaction) | Merge/split cost | Rebuild at 6×10¹¹ claims | Live update and consistency | Verdict |
|---|---|---|---|---|---|---|---|
| **(a) Labeled property-graph DB** as system of record | nodes and typed edges with key-value properties; index-free adjacency (F6) | edge properties cannot hold several sources' qualified versions; needs claim nodes (reification) | not native; version nodes or edges by hand | edges re-pointed on merge | graph partitioning of 10¹¹ edges is hard; bulk loads | engine-specific | **Projection only** (an adjacency backend, D8) |
| **(b) RDF quad / triple-term store** (named graph per source; RDF 1.2 reifiers, F5) | triples; statement annotation via reifiers | yes, at ≈ 10 triples per claim (F4) | atemporal by design (F5); time is modelled by hand | owl:sameAs-style or rewrite | ≈ 6×10¹² triples; WDQS reloads 16×10⁹ in 1–2 months (F4); QLever loads 10¹¹–10¹² read-mostly on one machine (F10; update rate unknown) | weak MVCC story at 10⁴–10⁵/s | **Optional analyst/SPARQL projection** (X3); not truth |
| **(c) One document per entity** (the payload shape) | JSON per entity, field-level sources | lossy (arrays of sources per field) | copies per revision (2 KB × rev, `revision_bytes`) | rewrite both documents and all referrers | cheap | simple | **Kept as the revision/render layer** (D6), derived |
| **(d) TAO-style objects and associations** on sharded KV/SQL | `(id1, atype, id2) → (time, kv)`; one association per type and pair (F6) | no (one association per pair and type) | no | re-point associations | — | eventual; non-atomic inverses (F6) | **Ideas reused** in adjacency (inverse declaration, counts) |
| **(e) Columnar claim tables + projections** (chosen) | append-only versioned tables, clustered by source and entity; projections fed by the commit log with watermarks | yes (rows per claim, evidence per witness) | yes (D7) | memberships + statements only (D1) | parallel per bucket; projections rebuild from tables | one commit ts; `t_safe` reads (14_B3 D8) | **System of record** |

**How Exa appears to do it** (comparison only; Q-14):
- **DOCUMENTED** (E2, OpenAPI as of 2026-11-29): per-type schema versions, closed property sets, "id when available" references, ordered authors (F2).
- **DISCLOSED in role text** (E3, 2026-06-14 / 2026-10-22): typed, ontology-shaped claims with provenance, timestamp and confidence; "a distributed graph database" as one of several backends (F1).
- **UNKNOWN:** the claim store, its identity rules, its time model and its substrate. The substrate is CF-001: Lance consolidation vs a "Spark over a lakehouse" posting.

**Where we deliberately differ from a naive reading:** we do not make the graph the store, we do not let entity ids into claims, and we do not let crawl time masquerade as valid time.

---

## 7. Failure modes and drills

| Drill | Inject | Detect | Recover | Invariant kept |
|---|---|---|---|---|
| F1-F1 Mention-signature churn | a site redesign renames inline mentions on 10⁶ pages | per-source claim churn > 3× its 7-day median; F3 new-mention spike | page-subject roles carry no surface form; retract only on scope-complete sets; bump `sigver` and re-key if the normaliser was at fault (backfill) | INV-13, INV-F1-c |
| F1-F2 Semantic change shipped as compatible | `employee_count` redefined to bands under the same version | F6 golden-set distribution diff; compatibility gate | revert the registry release; mint `@v+1` with a mapping; backfill | INV-F1-b |
| F1-F3 Valid time from crawl time | a mapping sets `valid_from = t_fetch` | `valid_basis` histogram alarm (`STATED` ≈ `t_fetch`) | quarantine `mapping@v`; withdraw its claims by lineage; re-map | INV-F1-e, INV-5 |
| F1-F4 Retraction read as negation | a page stops listing a board member for layout reasons | `NO_VALUE` emitted without a declared scope (lint); a Websets "no" verdict rises | retractions never emit `NO_VALUE`; F4 treats them as weak change evidence | INV-15, INV-F1-c |
| F1-F5 Torn merge | the statement build reads memberships at `ts₂` and claims at `ts₁` | a property test (merge during build) | one snapshot and one commit ts per build transaction (14_B3 D8) | INV-11, INV-F1-a |
| F1-F6 Derived value as corroboration | derived `worksCount` agrees with the vendor and inflates truth | the policy audit shows `derived` in evidence sets | exclude `source_class = derived` by type | INV-F1-d |
| F1-F7 Hub inverse explosion | a 10⁶-employee company's `employer` inverse edges | per-(entity, predicate) degree count > the cap | degree-aware projection pages and planner caps (F5); counts precomputed | bounded cost |
| F1-F8 View drift | a new property appears in `compat` without a version | the golden-render schema diff in CI | block the release; add as `extended` or bump the view | INV-18 |
| F1-F9 Unit error from a vendor | revenue in thousands | per-source distribution shift | quarantine the mapping; withdraw by `mapping@v`; re-map | INV-5 |
| F1-F10 Source removed | a host takedown | deny-set match on `support_sources` | read-time hide; withdraw the claims; F4 recompute; purge within RM2 | INV-4 |
| F1-F11 Projection corrupt | a geo projection build bug | validation at promotion; recall eval | stay on the previous base; rebuild from tables | INV-3, INV-F1-f |

---

## 8. Evolution: v0 → design point

- **v0 (X4 S1 "entities", single host).**
  - Tables live in one local columnar store with the same schemas.
  - Projections run in-process: an adjacency map, FTS and an attribute index over a few 10⁴ entities (`entities` v0 = 10⁴).
  - Registries are files.
  - The core types are `company`, `person`, `publication` with their C0 views. Vendor and markup mappings run; model extraction is optional.
  - Transaction time and valid time are stored from day one, so C2 as-of needs no migration.
- **Design point.** Partitioned tables on the shared substrate; projections as separate engines with watermarks; registries replicated; `place` at C1; `custom`, Agent Monitors and as-of at C2; tenant scope and write-back at C3.
- **What changes at 10× claims:** more buckets, more projection shards, and evidence compaction earlier.
- **What deliberately does not change:** the claim shape, identity rules or the four times.
- **Deliberately not built:** automatic ontology induction, reasoning or materialised inference (transitive closure is a query-time operator), and a global SPARQL endpoint.

---

## 9. Invariants upheld and proposed

| INV | How F1 upholds it |
|---|---|
| INV-1 | Claims and evidence reference observations by `obs_id` and never copy or mutate them |
| INV-2 | Extraction outputs are artifacts keyed per observation; claim ids are deterministic functions of content and definition |
| INV-3 | KE rows are visible only through `t_safe` and promotions; projections are watermarked |
| INV-4 | `source_key`, `support_sources`, entity suppression and hashed tombstones make read-time removal cheap (D10) |
| INV-5 | Field → statement → claims → evidence → artifact → observation, plus `policy@v`, `decision_id`, `mapping@v` and `extractor` digests |
| INV-7 | Four named times; `valid_basis` (D7) |
| INV-9 | Ids minted put-if-absent; namespace frozen; merges in memberships (D6) |
| INV-11 | Statement builds and reads at one KE timestamp |
| INV-13 | Every versioned key (claim lifecycle, membership, statement, revision) is ordered by `ts` |
| INV-15 | Value kinds and declared closed-world scopes (D4) |
| INV-16 | Idempotent keys: `claim_id`, `(claim_id, obs_id)`, `(statement_key, ts)`, `(entity_id, rev)` |
| INV-18 | Schema views validated against pinned schemas (D6) |
| **INV-F1-a…f** (proposed) | a: no entity ids in claims or mentions · b: predicate ids never reused and every row names `@version` · c: retraction ≠ negation; `NO_VALUE` only under a declared scope · d: three confidences stay distinct · e: valid time never from an observation or transaction clock · f: projections are rebuildable functions of tables at a cut |

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (OpenAPI, as of 2026-11-29; F2): per-type entity schema versions, closed nested properties, references with ids "when available", ordered authors.
> - **DISCLOSED in role text** (E3, 2026-06-14 / 2026-10-22; F1): ontology-shaped claims with provenance, timestamp and confidence; a graph database among several backends.
> - **UNKNOWN:** the claim store, the identity rules and the time model (CL-046).

---

## Open questions

**Returned as `q_candidates`:**
1. **Personal contact data on shared person entities.** Email and phone are Agent Monitors field types (09_A8 F10), but Exa's public person schema has neither (F2).
   - *Hedge used here:* exclude them from shared person entities; allow them only in tenant-scoped (C3) or job-scoped fields under K3 rules; organizations may carry public contact points.
2. **(Coordinator)** Adopt D4's source-keyed claim identity as a refinement of 14_B3 D1 (CF-F1-1). *Recommendation:* adopt. Every 14_B3 D1 property holds, and churn drops about 5×. X2 checks FC-1 consumer idempotency.

**For plane rows (not §Q):**
- **OQ-F1-1 (F2, K1):** measure `claim_change_fraction` and the mention-signature stability per source class.
- **OQ-F1-2 (F4):** the policy for disputes on `single_at_valid_time` predicates, and how retractions close intervals.
- **OQ-F1-3 (F5, GAP-L2-1):** hub degree caps and the paging semantics of the adjacency projection, plus planner statistics from the per-(entity, predicate) counts.
- **OQ-F1-4 (X3):** whether to build an optional SPARQL-style analyst projection (F10), and which engine classes fit each projection.
- **OQ-F1-5 (B2):** fold the six proposed assumption rows; relabel `ke_claims` as statements and `ke_evidence_rows` as per-source claims; add evidence-witness rows (CF-F1-2).
- **OQ-F1-6 (B1, X2):** fold "namespace frozen at minting" into 11_B1 D13 (CF-F1-3).
- **OQ-F1-7 (K3):** the sensitivity classes and which `personal` predicates exist at C0.

## Spec requirements emitted

1. **REQ-F1-01 (MUST)** Claims and mentions never contain entity ids. Entity attribution is computed only as claim ⋈ membership at one KE timestamp. *Acceptance:* a schema lint finds no entity-id column in `ke_claims`/`ke_mentions`; a merge-and-unmerge test leaves claim rows byte-identical.
2. **REQ-F1-02 (MUST)** `claim_id` = `H128(subject mention_key, predicate@v, value_kind, value_key, object mention_key, qualifier identity, stated valid interval, source_key, extractor digest)`. Re-observation of the same source adds an evidence row only. *Acceptance:* recrawling an unchanged page yields zero new claim ids and zero statement versions.
3. **REQ-F1-03 (MUST)** Every claim has `value_kind` ∈ {VALUE, SOME_VALUE, NO_VALUE}. `NO_VALUE` affects truth only from a declared closed-world scope. *Acceptance:* the "no funding" test returns unknown unless a scoped source asserts absence (with REQ-A6-08).
4. **REQ-F1-04 (MUST)** A claim is retracted only by a scope-complete assertion set from the same source and extractor, and a retraction never creates `NO_VALUE`. *Acceptance:* a truncated vendor delivery and a failed extraction retract nothing; a lint finds no `NO_VALUE` derived from a retraction.
5. **REQ-F1-05 (MUST)** Every claim, statement and projection row names `predicate_id@version`. Predicate, type, qualifier, vocabulary and view ids are never reused. *Acceptance:* a registry uniqueness check over history; a row lint.
6. **REQ-F1-06 (MUST)** The predicate registry declares, per predicate: domain, range or datatype, cardinality (incl. `single_per` and `single_at_valid_time`), temporal kind, allowed qualifiers, unit and normaliser, inverse/symmetric/transitive, closed-world scopes, sensitivity, projection flags, truth policy and lifecycle. *Acceptance:* activation is refused for a predicate missing any declaration.
7. **REQ-F1-07 (MUST)** Valid time is set only from stated evidence (`STATED`, `SOURCE_DATED`), and otherwise `valid_basis = UNKNOWN`. It is never computed from `t_fetch`, `t_accept` or `t_ke_commit`. *Acceptance:* a lint plus the `valid_basis` histogram alarm; the F1-F3 drill passes.
8. **REQ-F1-08 (MUST)** Every KE row carries `t_ke_commit`. Corrections are new transaction-time versions, and earlier transaction time is never rewritten. *Acceptance:* an as-of read at `T_tx` before a back-dated correction is unchanged after it commits.
9. **REQ-F1-09 (MUST)** Extraction confidence (evidence), source trust (F4) and truth probability (statement) are stored separately, and only the last is exposed as a fact's confidence. *Acceptance:* a schema review; the payload's `grounding.confidence` traces to the statement.
10. **REQ-F1-10 (MUST)** Statements carry `truth_status`, `rank`, the support set grouped by provenance group, and `support_sources`. The current value is computed at read time from best-rank statements valid at the query's valid time. *Acceptance:* the dispute test returns both preferred values for a `single_at_valid_time` predicate.
11. **REQ-F1-11 (MUST)** Derived statements carry `source_class = derived` and `(derivation artifact, input cut)`, and are excluded from F4 evidence sets. *Acceptance:* a policy audit.
12. **REQ-F1-12 (MUST)** Entity ids are `{entityHost}/<ns>/<opaque ≥ 64 bits>`, minted put-if-absent, with `<ns>` frozen at minting. A type correction is a revision. *Acceptance:* a type-correction test keeps the id; the id registry rejects duplicates.
13. **REQ-F1-13 (MUST)** `rev` increments exactly when the statement set or an active public render changes, and never on witness-only evidence. The payload's `version` is the schema-view version. *Acceptance:* a recrawl test (no `rev` change); a view-bump test (no `rev` change).
14. **REQ-F1-14 (MUST)** Public `entities[].properties` are rendered from statements by versioned schema views and validated against the pinned schema (INV-18). *Acceptance:* the CI golden-render diff.
15. **REQ-F1-15 (MUST)** KE tables are versioned columnar tables on the shared substrate. Every query backend is a projection that applies the commit log in `ts` order idempotently, publishes an applied watermark, and is rebuildable from the tables at a cut. *Acceptance:* drop-and-rebuild of each projection reproduces query results at the same `t_safe`; rebuild time ≤ 24 h at the design point (PROPOSED K2 SLO).
16. **REQ-F1-16 (MUST)** Both directions of a relation are written from one statement version at one commit timestamp. *Acceptance:* a property test finds no hanging inverse at any `t_safe`.
17. **REQ-F1-17 (MUST)** MVCC storage keeps fine-grained versions ≥ the MVCC window, promoted bases for 7 days, and compacted statement, membership and revision history for 365 days. Full evidence rows are kept 30 days, then compacted to first/last per claim. *Acceptance:* as-of reads succeed across the 365-day horizon; citations beyond 180 days are URL- and observation-level.
18. **REQ-F1-18 (MUST)** A semantic predicate change mints `@v+1` with a declared mapping, executed as a backfill. Both versions coexist until an output-complete cut, then switch per bucket in one KE transaction. Registry changes pass a transitive compatibility check against registered consumers. *Acceptance:* the F1-F2 drill; the CI compatibility gate.
19. **REQ-F1-19 (MUST)** Source mappings are versioned, declare units, time policy and partition completeness, and quarantine non-conforming records with a per-source alert. *Acceptance:* a malformed delivery is quarantined, and the observation is retained.
20. **REQ-F1-20 (MUST)** Statements expose `support_sources` (≤ 8 plus an overflow flag) so that exact KE operators enforce the deny set at read time, and overflow forces a support-index check. *Acceptance:* the remove-then-read matrix row for KE facts (INV-4).
21. **REQ-F1-21 (SHOULD)** Series predicates store one claim per (source, entity, predicate, delivery window) with a `series_chunk` value. *Acceptance:* a 24-month series from one delivery is one claim.
22. **REQ-F1-22 (SHOULD)** Unmapped relation phrases are kept in a quarantine `raw:` namespace, excluded from statements and typed predicates, and reported as predicate proposals. *Acceptance:* a typed filter never matches a `raw:` claim.
23. **REQ-F1-23 (MUST)** `sensitive` predicates are never stored. Shared person entities carry no personal contact predicates unless the operator rules otherwise (`q_candidate` 1). *Acceptance:* a registry lint; an F2 extraction filter test.
24. **REQ-F1-24 (MAY)** An analyst SPARQL-style projection, rebuilt from tables, as an X3 option. *Acceptance:* none at C0.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)

- Exa job board JSON (KE–DI `1f90ebb9…`, KE–Query `d785f622…`) · role postings · exa · E3 · 2026-06-14 / 2026-10-22 · 2026-11-29T23:08:15Z · https://api.ashbyhq.com/posting-api/job-board/exa · read (re-fetch of S-001)
- Exa OpenAPI 3.1 spec (entity schemas, `CustomEntity`) · spec · exa · E2 · rolling · 2026-11-29T23:08:57Z · https://exa.ai/docs/exa-spec.json · read (re-fetch of S-046)
- Wikibase data model · spec · knowledge graphs · E4 · living · 2026-11-29T23:08:48Z · https://www.mediawiki.org/wiki/Wikibase/DataModel · read
- Wikibase RDF dump format · spec · knowledge graphs · E4 · living · 2026-11-29T23:11:53Z · https://www.mediawiki.org/wiki/Wikibase/Indexing/RDF_Dump_Format · read
- Wikidata: WDQS graph split · production write-up · knowledge graphs · E4 · split 2025-05-09 (living page) · 2026-11-29T23:08:49Z · https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service/WDQS_graph_split · read
- Wikidata: Help:Property constraints portal/Single value · docs · knowledge graphs · E4 · living · 2026-11-29T23:12:22Z · https://www.wikidata.org/wiki/Help:Property_constraints_portal/Single_value · read
- RDF 1.2 Concepts and Abstract Data Model (CR Draft) · standard · semantic web · E4 · 2026-11-16 · 2026-11-29T23:08:49Z · https://www.w3.org/TR/rdf12-concepts/ · read
- RDF 1.1 Concepts and Abstract Syntax · standard · semantic web · E4 · 2014-02-25 · 2026-11-29T23:08:49Z · https://www.w3.org/TR/rdf11-concepts/ · read (abstract)
- PROV-O: The PROV Ontology · standard · provenance · E4 · 2013-04-30 · 2026-11-29T23:08:49Z · https://www.w3.org/TR/prov-o/ · read
- schema.org data model · docs · ontologies · E4 · V30.1 (2026-09-16) · 2026-11-29T23:10:20Z · https://schema.org/docs/datamodel.html · read
- schema.org extensions · docs · ontologies · E4 · V30.1 · 2026-11-29T23:08:49Z · https://schema.org/docs/extension.html · read
- TAO: Facebook's Distributed Data Store for the Social Graph (Bronson et al.) · paper · graph stores · E4 · USENIX ATC 2013 · 2026-11-29T23:08:49Z · https://www.usenix.org/system/files/conference/atc13/atc13-bronson.pdf · read
- Neo4j: Graph database concepts · docs · graph stores · E4 · living · 2026-11-29T23:11:53Z · https://neo4j.com/docs/getting-started/appendix/graphdb-concepts/ · read
- Knowledge Vault (Dong et al.) · paper · knowledge base construction · E4 · KDD 2014 · 2026-11-29T23:08:56Z · https://www.cs.ubc.ca/~murphyk/Papers/kv-kdd14.pdf · read
- XTDB: Time in XTDB · docs · temporal databases · E4 · living · 2026-11-29T23:11:29Z · https://docs.xtdb.com/about/time-in-xtdb.html · read
- MariaDB: Bitemporal tables · docs · temporal databases · E4 · living · 2026-11-29T23:11:29Z · https://mariadb.com/docs/server/reference/sql-structure/temporal-tables/bitemporal-tables · read
- Fowler, "Bitemporal History" · article · data modelling · E4 · 2021-04-07 · 2026-11-29T23:11:30Z · https://martinfowler.com/articles/bitemporal-history.html · read (re-fetch of S-235)
- Apache Iceberg: Evolution · docs · table formats · E4 · living · 2026-11-29T23:08:50Z · https://iceberg.apache.org/docs/latest/evolution/ · read
- Confluent Schema Registry: schema evolution and compatibility · docs · schema registries · E4 · living · 2026-11-29T23:08:50Z · https://docs.confluent.io/platform/current/schema-registry/fundamentals/schema-evolution.html · read
- QLever README · OSS docs · triple stores · E4 · living · 2026-11-29T23:11:53Z · https://raw.githubusercontent.com/ad-freiburg/qlever/master/README.md · read
- Kulkarni & Michels, "Temporal features in SQL:2011" · paper · temporal databases · E4 · 2012 · attempted 2026-11-29T23:08:51Z, 23:09:03Z, 23:11:29Z · sigmodrecord.org (two paths, HTTP 404); cs.ulb.ac.be mirror (TLS name mismatch) · **INACCESSIBLE**

### Claims (load-bearing)

- CL-F1-1 · Exa's KE–DI posting requires typed, ontology-shaped claims carrying provenance, timestamp and confidence, and versioned append-only history with schema evolution · E3 · knowledge construction · 2026-06-14 · VERIFIED · Ashby (S-001)
- CL-F1-2 · Exa's entity payloads have per-type schema versions, closed nested properties, entity references with ids "when available", ordered authors and monthly series · E2 · entities · 2026-11-29 · VERIFIED · S-046
- CL-F1-3 · Wikidata's query service holds > 16×10⁹ triples, grows 10⁹/year, reloads in 1–2 months, and was split on 2025-05-09 · E4 · knowledge graphs · 2025 · VERIFIED · WDQS graph-split page
- CL-F1-4 · Wikibase distinguishes value, some-value and no-value snaks, and ranks statements preferred/normal/deprecated; truthy projections keep the best rank · E4 · knowledge representation · living · VERIFIED · Wikibase data model, RDF dump format
- CL-F1-5 · TAO allows at most one association per type between two objects, writes inverses non-atomically, and caps association queries at ~6,000 · E4 · graph stores · 2013 · VERIFIED · TAO
- CL-F1-6 · Knowledge Vault extractor scores are not on one scale and are calibrated by Platt scaling; KV used a fixed ontology (4,469 relation types, 1,100 entity types) · E4 · KB construction · 2014 · VERIFIED · KV
- CL-F1-7 · Iceberg tracks columns by unique ids, so schema changes are metadata-only and name reuse cannot un-delete data · E4 · table formats · living · VERIFIED · Iceberg docs

### Glossary

- **Mention:** a source-scoped reference to a would-be entity (`mention_key`), stable across observations of one source.
- **Claim:** one source's assertion about a mention (refines 14_B3's "claim" to source-keyed identity).
- **Evidence (witness):** one observation run's support for a claim, with locator and witness time.
- **Statement:** the entity-level group of claims with the same value; carries truth status, rank and probability (B2's `ke_claims` population).
- **Value kind:** VALUE / SOME_VALUE / NO_VALUE.
- **Retraction:** a source stops asserting a claim (scope-complete set); distinct from **withdrawal** (source suppressed or replaced).
- **Witness time:** when a source presented a fact as current (`t_pub` or `t_fetch` with basis).
- **Separator qualifier:** a qualifier under which a single-valued predicate may take several values.
- **Current-value projection ("truthy"):** best-rank statements valid at the query's valid time.
- **Schema view:** a versioned render from statements to a public type's closed `properties`.
- **Primary type / namespace:** the type fixed at minting that sets an entity id's path segment.
- **Derived statement:** an aggregate computed from a KE cut; never corroboration.
- **Projection:** a rebuildable, watermarked index built from KE tables.

### Contracts

- CT-F1-1 type, predicate, datatype, vocabulary and view registry · F1 (control plane) → F2–F6, H1, I3, B1 views · id never reused; lifecycle; transitive compatibility gate · new
- CT-F1-2 claim + evidence tables · schema F1, writer F2 → F3, F4, F5, F6, E5, K3 · source-keyed `claim_id`; lifecycle versions; `(claim_id, obs_id)` evidence key · new; refines 14_B3 D1 (CT-068 consumer side)
- CT-F1-3 mention table · F2 → F3 · `mention_key = H(source_key, signature, sigver)` · new
- CT-F1-4 membership + resolution decision tables · shape F1, content F3 → F4, F5 · transaction-time intervals; `decision_id` · new
- CT-F1-5 statement table + current-value projection · shape F1, writer F4 → F5, FC-2 renderer, H5 · ranks, truth status, `support_sources` · new
- CT-F1-6 entity revision record · F4/F5 commit → FC-2 (refines CT-069 `render_inputs_ref`, `changed_fields`) · `rev` vs `version` · refines CT-069, CT-039
- CT-F1-7 projection spec · F1 declares, F5 builds → F5 backends · predicate flags → backend encodings; watermark per projection (CT-067) · new
- CT-F1-8 source mapping · F1 format, F2 authors → F2 ingest · units, time policy, partition completeness, version · new

### Invariants

- Confirmed: INV-1, -2, -3, -4, -5, -7, -9, -11, -13, -15, -16, -18 (mechanisms in §9).
- Proposed: **INV-F1-a** no entity ids in claims or mentions · **INV-F1-b** predicate ids never reused, and every row names `@version` · **INV-F1-c** retraction ≠ negation; `NO_VALUE` only under a declared scope · **INV-F1-d** three confidences stay distinct · **INV-F1-e** valid time never from an observation or transaction clock; `valid_basis` always set · **INV-F1-f** every KE projection is a rebuildable function of tables at a cut.

### Conflicts

- **CF-F1-1** · 14_B3 D1 `claim_id` includes the source `obs_id` vs F1 D4 source-keyed `claim_id` plus evidence rows · recommended: adopt F1 D4 (every D1 property kept; ≈ 5× less claim churn); X2 confirms; coordinator may rule (`q_candidate` 2).
- **CF-F1-2** · 13_B2 labels: `ke_claims` (3×10¹¹, 120 B) is the statement population, `ke_evidence_rows` (6×10¹¹, 48 B) is the per-source claim population, and witness rows are unmodelled · recommended: relabel and add the six proposed rows (B2 delta; §0).
- **CF-F1-3** · 11_B1 D13 `{entityHost}/<type>/<opaque id>` implies the type is in the id, but types can be corrected; Exa's `organization` path differs from its `company` discriminator · recommended: "namespace frozen at minting; a type correction is a revision" (D6).

### Open questions

- OQ-F1-1…OQ-F1-7 as listed under §Open questions (owners F2/K1, F4, F5, X3, B2, B1/X2, K3).
- `q_candidates`: personal contact predicates on person entities (operator); source-keyed claim identity (coordinator).

### Risks

- **RK-F1-1** mention-signature instability drives claim churn and ER load · mitigated by roles, `sigver`, the churn alarm (D4) · owner F2/F3.
- **RK-F1-2** ontology sprawl splits recall across overlapping predicates · mitigated by the activation gate, duplicate checks and retirement (D2) · owner F1/F6.
- **RK-F1-3** closed-world misuse (a non-authoritative source's "none" treated as false) · mitigated by declared scopes (D4) · owner F4.
- **RK-F1-4** hub entities make inverse adjacency unbounded · mitigated by degree counts and F5 caps (D8; GAP-L2-1) · owner F5.
- **RK-F1-5** citation quality beyond 180 days degrades to URL level · accepted (D7) · owner K1.

### Design inputs

- DI-070 (four logical layers) **confirmed**, as source / resolution / entity sides plus projections (D1, D8).
- DI-081 (schema evolution) **confirmed and specified** (D9).
- DI-098 (knowledge records; assertions keyed by mention) **confirmed** (D1); extended with evidence rows and source keys (D4).
- DI-099 (assertion schema) **confirmed** (D4): polarity, valid-time precision, extraction score ≠ truth.
- DI-100 (bitemporal semantics) **confirmed** (D7), plus witness time and `valid_basis`.
- DI-110 ("the graph is a data model, not an engine") **confirmed with numbers** (D8; F4).
- DI-111 (assertion-set replacement within a scope) **confirmed**, plus the scope-complete retraction rule (D4).
- DI-205 (KE commit timestamps, MVCC window) **discharged for F1's part** (D7 MVCC storage and horizon).
