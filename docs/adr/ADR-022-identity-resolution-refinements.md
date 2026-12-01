# ADR-022: Identity-resolution refinements: attribution through one-hop redirects, keyed minting, the scope of ER schedule independence, the alias dictionary contract

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-F1-01, REQ-F3-14, REQ-F3-17, REQ-F3-18, REQ-F3-19, REQ-F3-23, REQ-F3-28, REQ-F3-31, REQ-F6-18, REQ-A6-13, REQ-B1-28, REQ-B1-29, REQ-D2-23
- **Spec:** Part VII (Knowledge Engine: entity resolution); Part III (the identities table, `14_B3` D12 effects and schedule independence, the contracts map)

## Context

**Reconciles:** CF-103, CF-104, CF-105, OQ-188, OQ-114. Y6 §9.2 lists "redirect closure in the F1 join; keyed minting bits; scope REQ-A6-13 for ER; add lane L9" as one coordinator adoption (OQ-188).

1. **Attribution (CF-103).** `29_F1` D1/§3.4 computes attribution as claim ⋈ membership@T and has a merge rewrite memberships. `31_F3` D6 keeps each membership pointing at the id the mention was attached to, and makes a merge one redirect row. That gives O(1), reversible merges, against O(mentions of the loser), which is 10⁶+ for hubs. Attribution then becomes claim ⋈ membership ⋈ redirect* at one T. CF-103 adopts this on one condition: X2 must confirm that F4 and F5 apply the closure.
2. **Minting (CF-104).** `29_F1` D6 mints `<opaque>` from ≥ 64 *random* bits. `31_F3` D7 keys the bits on the mint key, in the same format, so a replayed decision or a rebuilt base mints the same id (INV-2, INV-9). `31_F3` D7 says "base62 of the first 66 bits" in 11 characters. That does not fit: 2⁶⁶ ≈ 7.4×10¹⁹ is more than 62¹¹ ≈ 5.2×10¹⁹ (≈ 65.5 bits), and `29_F1` D6 already states 11 characters ≈ 65.5 bits.
3. **Schedule independence (CF-105).** REQ-A6-13 and `14_B3` D12 item 7 read: "Under any legal delivery schedule … the final logical state is identical." Incremental clustering depends on order (`31_F3` F8). `31_F3` D8 states that schedule independence holds for effects and at base promotion, with a measured bound between promotions. `32_F4` D8.6 adopts the same scope for truth discovery.
4. **Lane L9 (OQ-188).** No registered lane measures mention → resolution (`31_F3` D8.6; Y6 §9.4 X-2).
5. **The alias dictionary (OQ-114).** D2's gazetteer consumes it as an *assumed* contract (CT-119 = CT-D2-05: "size, selectivity and version cadence must be agreed", `22_D2` OQ-D2-5). `31_F3` D12 produces it as CT-186. The register still holds two rows for one contract. 58_X1 annotates OQ-219: with a daily dictionary and ≈ 60 s releases, "a new entity can be undetectable on `lite`/`auto` for up to a day".
6. **Evidence on the walks.** Walk (b) exercised the keyed mint, the read-only Resolve path and one-hop redirects (INV-9, INV-84, INV-86 held: `58_X1_walkthroughs/X1b_entity-answer.md` §7).

## Decision

1. **Attribution through one-hop redirects (refines `29_F1` D1 and §3.4).**
   - The effective entity is `effective(mention, T) = redirect*(membership(mention).entity_id) at T`.
   - Entity attribution is `claim ⋈ membership ⋈ redirect*` evaluated at **one KE timestamp**.
   - Redirects stay one hop and acyclic: when B merges into C, every X → B is rewritten to X → C in the same transaction, which also checks for cycles (INV-86; REQ-F3-14).
   - INV-70 is unchanged: no claim or mention row holds an entity id.
   - **Every reader of attribution applies the closure.** This ADR fixes the semantics F5 must implement:
     - F4 statement builds and the in-transaction rebuild for structural operations (`32_F4` D8.2–D8.3; CT-195);
     - inbound relation statements, canonicalised at build and at read, with the lazy rewrite after a 7-day cool-down (`31_F3` D6.5);
     - the alias dictionary and the entity-link rows (survivors only; item 5);
     - every F5 plan and projection.
   - Where F5 keeps the redirect table, and how `Traverse` and projections apply it, is ADR-028's (Y6 §9.4 X-4; OQ-190). ADR-028 (d) replicates a versioned table `(loser_id, ts_merge, survivor_id)` to every KE router in a region and applies the closure in four places: `Ids`, after every `Traverse` round, in projection outputs, and to inbound references. That matches the semantics fixed here.
2. **Keyed minting (refines `29_F1` D6, and the source of `<opaque id>` in `11_B1` D13).**
   - **The bits.** `<opaque> = base62( H(namespace, mint key, registry epoch) mod 62¹¹ )`: 11 characters, ≈ 65.5 bits. This corrects the "first 66 bits" of `31_F3` D7. Expected colliding pairs at 3×10⁹ entities are ≈ 0.09, against 0.24 at 64 bits.
   - **The mint key** is the sorted anchor mention keys of the new cluster.
   - **The id registry** is put-if-absent, records the minting `decision_id`, and **never deletes an entry**. Merged-away, suppressed and purged ids stay reserved (INV-9). Three outcomes follow:
     - a replay of the same decision finds its own entry and is a no-op (INV-16);
     - a *different* decision that hits an existing entry takes the recorded counter path to a fresh id. It never reuses the entry;
     - a mint whose keys match a live strong key (`31_F3` D2) or a do-not-resurrect tombstone (`31_F3` D13; INV-85) becomes an attach. It never becomes a fresh id.
   - **The registry epoch** changes only through an explicit, gated migration.
   - **Unchanged from `31_F3` D7:** the format, the frozen namespace (ADR-028), the oldest-minted survivor rule, the split primary by anchor weight, plurality inheritance on re-runs, and the id-move gate.
   - **The public contract does not change.** `11_B1` D13 promises a format and stability, not randomness, and REQ-B1-28/-29 stay satisfied.
3. **The scope of schedule independence (amends `14_B3` D12 item 7 for ER; scopes REQ-A6-13). It applies to identity and, by `32_F4` D8.6, to truth discovery.**
   - (i) **Effects are exactly-once under every legal schedule.** This comes from deterministic `decision_id`s (INV-82), keyed ids (item 2) and the outbox (INV-16).
   - (ii) **The logical state at each base promotion is identical under every legal schedule.** The base build runs the batch algorithm on the cut, with keyed ids and plurality inheritance (`31_F3` D9).
   - (iii) **Between promotions, the live clustering may depend on arrival order**, by at most the measured **incremental-vs-batch disagreement**: ≤ 0.5% of mentions (PROPOSED; `34_F6` D6.8). The disagreement is:
     - gated on every ER policy activation (REQ-F6-18);
     - monitored daily against the latest base;
     - held down by re-clustering any component that accumulates k = 5 decisions, and by a full base every 7 days (PROPOSED; `31_F3` D8.5).
   - Claims (ADR-021 item 5) and every other derivation keep the unscoped property.
   - The X4 schedule-independence harness asserts (i)–(iii) separately for ER and truth tables.
   - **Cross-cluster note.** INV-2's last clause ("the same under every legal schedule") carries the same scope for ER and truth tables. The INV-2 owner (`dataflow-index-publication`) records the scoped wording.
4. **Lane L9 semantics** (the lane id, SLI and drills are registered by ADR-059).
   - **Start:** `t_ke_commit` of the trigger. That is the assertion set that first commits a new mention, or a change to a mention's identity digest, an identity-evidence withdrawal, a lock or a type correction (CT-190 triggers).
   - **End:** `t_ke_commit` of the decision that resolves it: `attach`, `mint` or `nil`. `pending` is not an end event. Pending items are counted with their age until resolved or expired to NIL (REQ-F3-26).
   - **Population:** ER work items, labelled by band (automatic, verifier, structural); review is counted but has no SLO.
   - **Targets** (PROPOSED, `31_F3` D8.6; REQ-F3-23): automatic p50 ≤ 30 s, p99 ≤ 5 min; verifier p99 ≤ 30 min; structural p99 ≤ 60 min.
   - Claims of already-attached mentions skip L9. The KE fact chain is L8 → (L9) → L10 → L6 (→ L7) (Y6 §6.7).
5. **The alias dictionary contract.** CT-119 and CT-186 are one contract. **F3 is the single producer-owner** (`31_F3` D12). The consumers are D2's gazetteer, H1's lexical detectors and F3's own reference linking.
   - **Shape.** `{dict_version, ke_cut, tier ∈ {hot, long_tail}, aliases[{alias_norm, type, entity_ids[≤ k], prior, ambiguity}]}`, with k = 8 (PROPOSED).
   - **Content rules.**
     - Survivors only, with the redirect closure applied, so no merged-away id ever appears (REQ-F3-28 acceptance).
     - Public scope only: no tenant-scoped aliases (INV-10).
     - No suppressed or erased entity (INV-85).
     - No email or phone forms (REQ-F1-23).
     - `prior` = P(entity | alias), counted from resolved mentions **by CT-193 structural group** (ADR-023), so one copied host cannot set a prior.
     - `ambiguity` = the number of entities whose prior is ≥ 0.05 (PROPOSED).
   - **Selectivity and size.**
     - The **hot tier** admits aliases with `ambiguity` ≤ 3 (PROPOSED). They are ordered by expected match value (prior × observed alias frequency), up to the per-worker cap of ≤ 10⁷ aliases. At ≈ 350 B per alias that is ≈ 3.5 GB (`22_D2` F19, M-5b; REQ-D2-23).
     - The **long tail** holds the rest. It is applied only to F2-selected documents and sharded by alias prefix.
     - A build above the hot cap is rejected (`22_D2` FD-6).
     - The total alias count (≈ entities × aliases per entity) is a v0 measurement (REQ-F3-35). The binding constraint is the hot cap, not the total.
   - **Cadence.**
     - One full version per day on a KE cut, plus after any structural batch (base promotion, large merges or splits).
     - Additive **delta versions at most hourly** (PROPOSED). A delta adds new survivors' labels and strong-key aliases, and removes merged-away and newly suppressed ids.
     - The deltas bound the "new entity undetectable for up to a day" gap (OQ-219 annotation) to ≤ 1 h.
     - Each version names its `ke_cut`, so a consumer can pin it. H1's pin to a release's `K_R` is ADR-028's (OQ-219).
   - **Consumers' obligations.**
     - Every emitted mention records the `dict_version` it was matched against (INV-5).
     - A version bump never rescans the corpus. New aliases are back-filled by lexical-index queries over the live release (REQ-D2-23).
     - The dictionary is **not** a removal authority. Consumers' outputs are deny-checked at read (INV-4).

## Consequences

- **Good.**
  - Merges and unmerges are O(1) identity rows plus the survivor's statement rebuild. Hubs no longer make a merge cost 10⁶ membership rewrites.
  - Ids become reproducible across replays and rebuilt bases. Two builds of the same base give identical ids (REQ-F3-17).
  - The schedule-independence promise is now one that can be tested: three separate assertions, each with an owner and a gate.
  - The alias dictionary has one owner, one row and a bounded per-worker memory.
- **Bad.**
  - Every attribution path pays a redirect lookup. The table is small (≈ 12 GB, `31_F3` §1), but it sits on every KE router (ADR-028 (d)), and ADR-030 counts it in the KE RAM budget.
  - Keyed ids mean a mint key that recurs (an erased person re-crawled) deterministically reproduces an old id. The never-delete registry, the tombstone attach and the counter path make that a refusal or a fresh id, never a reuse, but the registry grows without bound (≈ 3×10⁹ entries plus history).
  - Between promotions, a reader may see a clustering that a different arrival order would not have produced. The disagreement bound and the 7-day base cap that window, but they do not close it.
  - Hourly dictionary deltas add a small publish path and a version for every consumer to record.

## Alternatives considered

- **Merges:**
  - (a) rewrite every membership of the loser (F1 §3.4 read literally). O(mentions of the loser), repeated on every unmerge.
  - (b) one-hop redirects (chosen).
  - (c) union-find parent pointers without a decision log. A merge cannot be undone, and attribution is lost (INV-5).
- **Id bits:**
  - random bits (`29_F1` D6). A replay or a rebuilt base mints different ids, so one entity has two ids across replays.
  - keyed bits on a never-delete registry (chosen).
- **Schedule independence:**
  - (a) keep the unscoped text and use batch-only ER. That misses "minutes".
  - (b) unscoped text with incremental ER. That is a false promise, and the harness would fail.
  - (c) scope it to effects, promotion and a gated bound (chosen).
- **Dictionary cadence:**
  - daily only (`31_F3` D12). Leaves a gap of up to a day for new entities.
  - per-release. ≈ 60 s churn on every D2 worker's automaton.
  - daily full plus hourly additive deltas (chosen).

## Revisit trigger

Reopen this decision if any of these happens:
- The measured incremental-vs-batch disagreement exceeds 0.5% of mentions on two consecutive weekly bases.
- A redirect lookup shows up above 5% of KE plan latency at p99 (KP-1).
- The id registry's collision-counter path is taken more than 10 times in a year, which would point to a hash or mint-key defect.
- The hot dictionary reaches 80% of its per-worker cap.
- A v0 measurement shows that hourly deltas still leave more than 1% of new entities undetected on `lite`/`auto` beyond 1 h.
- ADR-053's ruling on do-not-resurrect hashes (Q-D) forbids keeping hashed tombstone keys. That removes the tombstone attach, so keyed minting's behaviour on re-crawled erased persons must be re-derived.
