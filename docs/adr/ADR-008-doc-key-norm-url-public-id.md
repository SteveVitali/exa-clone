# ADR-008: One `doc_key` per member document, the `norm_url` rename, and the public `id`

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-X1a-04, REQ-X1-06, REQ-D3-07, REQ-D3-09, REQ-D3-10, REQ-D3-11, REQ-E2-19, REQ-E4-13
- **Spec:** Part III (identities, contracts map); Part V (D3 selection); Part VIII (G5 doc→obs and membership); App. D (glossary)

## Context

Reconciles X1-G-07 (= CF-210), CF-051 and CF-074 (with OQ-115). Evidence class E5 over the notes and registers named here.

- **Two definitions of `doc_key`.**
  - `14_B3` D1 has one key per *served canonical*: "`doc_key = url_key` of the canonical URL selected for serving". It is "not stable across canonical re-selection".
  - `23_D3`, `24_E1` and `25_E2` have one key per *member document*:
    - `23_D3` CT-D3-02 is `DupCluster{cluster_id@gen, canonical_doc_key, members[{doc_key, role}]}`;
    - `25_E2` D10 says a cluster "is identified by its canonical `doc_key`";
    - `24_E1` D6 sizes the primary-key KV at ≈ 1.75×10¹¹ keys, more than the 10¹¹ served documents.
- **B3's reading cannot be applied.** G-CPU appends `(doc_key, obs_id)` before D3 elects anything (`25_E2` D9; 58_X1 X1a-G-4).
- **Indexed secondaries need their own keys.** `23_D3` §7.4 D6 indexes cross-domain members above a trust threshold as secondaries with their own postings, because hard domain filters must still find the syndicated copy (INV-20).
- **Walk d depends on the reading.** Its takedown fan-out is consistent only under the per-member reading: literal scope lets "a mirror m become the representative for this request" (58_X1 F4, which reads X1d §0.4 and §2.2 B4 side by side). INV-116, INV-17, Monitor seen-sets (OQ-125), ADR-049's enforcement table and ADR-015's carry-forward keys all key on `doc_key` (58_X1 F4; X2 plan §4 item 2).
- **CF-051.** `14_B3` D1 calls the normalised URL `canonical_url`, which collides with D3's canonical election. The glossary row `norm_url` (15_C1) is proposed and waits for this ruling.
- **CF-074 / OQ-115.**
  - `11_B1` D9 says "the Search `id` … for a web document … equals the canonical URL".
  - `23_D3` §7.3 places election in D3 with an incumbency margin, because "the canonical URL *is* the public Search `id`".
  - B1 has to ratify the id's semantics and stability.

## Decision

1. **Identity chain** (web documents): `raw_url → norm_url@p → url_key = H128(norm_url@p) → doc_key`.
   - `p` is C1's normalisation-policy version (`14_B3` D1, URL row).
   - In that row, `canonical_url` is renamed `norm_url` (closes CF-051).
   - The word *canonical* is reserved for D3's election (`canonical_doc_key`, role `canonical`). The declared-canonical evidence column keeps the name `rel_canonical` (22_D2 REQ-D2-18).
2. **`doc_key` := the `url_key` of the document's own URL.** There is one key per member document.
   - It is minted at the document's first `docs` append and is **immutable**.
   - It changes only through a normalisation-policy migration (an alias table `old_key → new_key`, `14_B3` D1 failure mode).
   - Canonical election, clustering, redirects, `rel=canonical` and C1's alias edges never change a `doc_key`. They are observations or evidence (`14_B3` D1: "Redirects and `rel=canonical` are observations, not identity").
   - This refines X1a's proposal, which said "after URL-level canonicalisation (C1 alias edges)". Alias rules are learned and versioned (15_C1), and identity must not move with them. Same-host aliases keep their own `doc_key` and are made ineligible by D3 (`23_D3` §7.4 D6).
3. **Clusters.**
   - `DupCluster{cluster_id@gen, canonical_doc_key, members[{doc_key, role ∈ canonical | secondary | member | ineligible}]}` stays as `23_D3` CT-D3-02 defines it.
   - The cluster's **serving representative** is `cluster.canonical_doc_key`.
   - The per-row projected value that E2 publishes is the canonical `doc_key` (`25_E2` D10: stable identity, so a recompute with unchanged clusters patches nothing).
   - `cluster_id@gen` is generation-scoped. It is a per-release collapse key and is never a public key or a cross-release join key.
4. **Keyed rules downstream** (one key, applied everywhere):
   - `docs` rows are `(doc_key, obs_id)`. The doc→obs view, deletion overlays and release stamps (ADR-015) are per `doc_key`.
   - **INV-17:** every *served* `doc_key` (each canonical and each indexed secondary) is in exactly one tier per release.
   - **INV-116:** fusion collapses by `cluster_id` after hard filters (`23_D3` D6, REQ-D3-11), so a response returns one result per cluster.
   - **Removal:** the deny set and literal-scope takedowns match the literal URL's `url_key` / `doc_key`. Mirrors keep their own keys and stay eligible unless covered. Suppressing a canonical triggers re-election at the next cut (`23_D3` §7.3, INV-4).
   - **Monitors:** seen-sets key on `doc_key`. I3 aliases seen entries on the `canonical_changed{old, new}` feed (CT-123). OQ-125 stays with I3, and aliasing is the recommended default.
5. **Public `id` (refines `11_B1` D9; closes CF-074 / OQ-115).**
   - For a web result, `id` (and `url`) is the `norm_url` of the `doc_key` that represents the result's cluster **in that response**.
     - By default that is the canonical.
     - It is an indexed secondary when a hard filter (domain, date) or a removal scope excludes the canonical (`23_D3` §7.4; 58_X1 F4).
   - For an entity-backed result, `id` is the entity-page URL (unchanged from B1 D9).
   - `/contents` resolves an `id` to its own `doc_key`.
6. **Stability promise** (stated publicly in `extended` docs):
   - (i) A returned `id` keeps resolving through `/contents` to the same document for as long as that document's content is retained, even after its cluster elects another canonical. This follows from the immutability in item 2.
   - (ii) Which `id` represents a cluster is stable across releases while the election holds. The incumbency margin protects it: a higher rank class, or ≥ 2 positions within the same class (`23_D3` §7.3, PROPOSED).
   - (iii) Nothing more is promised across releases (`11_B1` D9, "across releases nothing is guaranteed"). A release pin reproduces a response (B1 D9).
7. **Glossary and lint.**
   - The two-reading `doc_key` row is retired for one definition. `norm_url` is accepted, `canonical_doc_key` is added, and `cluster_id@gen` is marked derived and unstable.
   - ADR-066's glossary lint checks that only one definition exists (58_X1 DC-4).
   - Because `doc_key = url_key`, `obs` and `docs` *can* share one shard function of the identity key (REQ-E4-13). Whether they do is left to E1 (OQ-149).

**Amended text, `14_B3` D1, Document row:**

| Field | New text |
|---|---|
| Identity | Document (web-index unit) |
| Key | `doc_key = url_key` of the document's URL (`norm_url@p`) |
| Minted by | the docs pipeline, at first append |
| Stable across | releases, clustering, canonical re-election, model and definition changes |
| Not stable across | a normalisation-policy migration (alias table) |
| Notes | The cluster representative is `DupCluster.canonical_doc_key` (D3). `cluster_id@gen` is derived and unstable. The public Search `id` is the URL of the representing `doc_key` (ADR-008) |

## Consequences

- **Good.**
  - Walk d's takedown fan-out and literal scope become consistent (58_X1 F4), and ADR-049 can cite one key.
  - A canonical re-election re-keys no `docs` row, which is REQ-X1a-04's acceptance test. B3's own row/fragment rule ("logical keys: forever") now holds for documents too.
  - Secondaries can be indexed and filtered on their own URLs (INV-20). Attribution cites the URL that satisfied the request.
  - E2's diff publication of cluster values is unchanged (REQ-E2-19).
- **Costs and obligations.**
  - Each result carries two keys: its own `doc_key` (identity, hydration, removal) and the per-release `cluster_id` (collapse). H3 already collapses by `cluster_id` (`42_H3` D6, via INV-116).
  - I3 must alias seen-sets on `canonical_changed`. Without that, a re-election re-notifies Monitors (OQ-125).
  - The public `id` that represents a cluster can change across releases. This is disclosed, and the incumbency margin bounds it.
  - Amended text: `14_B3` D1 (URL and Document rows), `11_B1` D9 (`id` wording), the HLD v2 identity table and the glossary. CT-123 states per-member keys explicitly.

## Alternatives considered

- **(a) One key per served canonical (`14_B3` D1 as written).**
  - It cannot be applied when G-CPU appends the row, because the row exists before any election.
  - It re-keys rows on every re-election.
  - It cannot index secondaries or apply literal-scope takedowns.
  - It contradicts B3's own "logical keys: forever".
- **(b) A per-member key that folds C1 alias edges into identity (X1a's wording).** A change to a learned alias rule would then re-key documents. Aliases are better handled as evidence plus D3 ineligibility.
- **(c) Opaque minted document ids, independent of the URL.** This adds a mutable id-mapping table on the hot path and on every join, the objection `14_B3` D1 raised against option (b) for URL keys. It gains nothing, because `url_key` is already 128 bits (`14_B3` N1).
- **(d) A cluster-stable opaque public `id`.** It breaks the documented compatibility in which ids and URLs are interchangeable (`11_B1` D9, citing 03_A3 F14 and F18). It would also need a durable cluster identity, which `23_D3` deliberately does not provide, since cluster ids are generation-scoped.

## Revisit trigger

Reopen this decision if any of the following happens:
- a normalisation-policy migration (an alias-table cutover) is scheduled;
- K2 measures public-`id` churn, meaning clusters whose representing `doc_key` changed between consecutive daily releases, above 0.1% of served clusters per day (PROPOSED threshold);
- a product surface needs a cluster-stable public identifier that I3's aliasing cannot provide;
- C3 tenant-scoped corpora need a per-tenant document namespace.
