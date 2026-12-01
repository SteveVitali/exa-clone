# ADR-073: Cross-cluster hand-offs that no ADR carried: C1's entity-host exclusion, the ER verifier's pool class, the usage gate's position and cache bound, four K2 catalogue entries, glossary intake with two more homonyms (lane, witness), and five price-book rows

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2 (consolidation)
- **Requirement ids:** REQ-X2-86, REQ-X2-87, REQ-X2-88, REQ-X2-89; REQ-X2-75 (glossary lint); INV-26, INV-193 (ADR-070), INV-23, INV-191
- **Spec:** Part IV (C1 intake); Part VI (E3 class register); Part IX (H5 packing; H2 caches); Part XIII (K2 SLO and drill catalogues); App. D (glossary); `docs/design/59_X2_contract-reconciliation.md` §3.6

## Context

**Reconciles:** the cross-cluster hand-offs in the nine cluster files that the receiving ADR does not contain. Consolidator decision: the clusters ran in parallel, so each hand-off names an ADR that was written without it. 59_X2 §3.6 checks all 95 hand-off rows against the receiving ADR's text. Most have landed, are consistent by construction, or are folded by ADR-069 (contract deltas), ADR-070 (invariant texts) or ADR-071 (figures). Seven have not:

1. **The entity-host exclusion.** ADR-026 §5 says "C1 excludes `{entityHost}` from discovery (handed to ADR-006)", so that the KE never re-crawls its own rendered pages. ADR-006 does not mention it.
2. **The ER verifier's GPU class.** ADR-025 §5 hands "the verifier's GPU class in the write pool" (≈ 14 GPUs, `ke-internal` §6) to ADR-019. ADR-019's class register has the resource stages `embed`, `extract`, `classify` and `doc-model`, and no line for entity-resolution verification. Worksheet v2 would either drop the line or put it under the wrong stage.
3. **The usage gate's position.** ADR-050 §3 says the `ai-use` gate applies at H5 for generative inputs, and that "ADR-037 must place the gate before generative packing". ADR-037 never mentions the gate.
4. **The cache bound for usage changes.** `removal-compliance` §6 item 8 says ADR-033's generative-cache TTL bounds how long a usage-mapping change takes to reach cached outputs. ADR-033 item 6(b) re-checks a cached generated output against the deny set only, and a usage preference is a gate, not a suppression (ADR-050 §3). Neither ADR states the bound.
5. **Four K2 catalogue entries** from `agentic-shell` §9 have no home in ADR-059 or ADR-065: the drills "DR restore with a recent cancel" (ADR-044 §10) and "home loss during a Websets run" (ADR-043 §5), the MCP revision-share metric (ADR-042 §5) and a deny-channel age alarm (ADR-040 §3). ADR-059 already carries the cancel SLIs and `I4-FD-6`.
6. **Glossary intake.** Five clusters hand ADR-066 the terms their ADRs fixed. ADR-066 holds none of these newly handed terms, because it was written in parallel. ADR-066's own lint rule (c) says a term that collides with an existing one opens a conflict instead of being folded silently. Two collisions show up in the cluster ADRs (a word count over ADR-001…ADR-068):
   - **lane:** the registered freshness lanes (L0…L10, RM1, RM2, LD1, LD2, LR1; ADR-059) vs the LLM gateway's "self-hosted lane" (nine uses in ADR-045, ADR-054 and ADR-055), the job runtime's "job lane" (ADR-044, ADR-055), F2's "bulk lane" (ADR-054) and the renderer's "backfill lane" (ADR-026, ADR-027);
   - **witness:** the third-site **witness voter** of the removal quorum (ADR-048; `53_K2`) vs FC-1's **re-observation witness** and **delivery witness** (ADR-031) and ADR-023's **source-level witness**. The glossary already separates "witness voter" from "witness time" (`29_F1`).

7. **Price-book rows with no home in ADR-055.** `agentic-shell` §9 and `model-migration` §6 hand ADR-055 five rows it does not list: `plan_floor_usd` (ADR-040 §2, the clamp's plan floor), `websets_search_ceiling_usd` with the enrichment, import and monitor-run ceilings (ADR-043 §1), the zero-priced empty-gate Answer row (ADR-047 §1), the `max` effort ceiling (ADR-047 §8) and the index-node surge rate (ADR-016; ADR-017 §1). ADR-069 D4 folds the contract side (CT-372, CT-375), but no ADR names them as price-book rows.

## Decision

1. **C1 drops self-generated URLs at intake.** A `UrlCandidate` (CT-077) whose host is in the entity-page host set `{entityHost}` is dropped at C1 intake with the counted drop reason `ke_self_host`. The set is a G5 renderer configuration value (CT-378) that C1 reads. The drop is counted, so INV-26 (no silent URL loss) holds. Entity pages enter the index only through the renderer's synthetic observation (ADR-026).
2. **The ER verifier is a `resolve` stage in ADR-019's register.** ADR-019 point 1 gains the resource stage `resolve`: entity-resolution pair verification through CT-016 `score`. Its origin follows ADR-019's two axes:
   - verification of new or changed mentions (lane L9) carries the triggering observation's origin (`fresh`, `refresh` or `discovery`) and runs in the reserved tier;
   - re-resolution sweeps are `repair` or `backfill`.
   ADR-054 takes ≈ 14 GPUs (E5, PROPOSED; ADR-025 §5) as a write-pool DI delta under that stage. The LLM escalation band stays on the gateway, class M (ADR-060 §6).
3. **The usage gate sits upstream of packing.** ADR-050 §3's table is normative. H5 applies the gate when it selects ContextPack segments and summary inputs, before ADR-037 item 6's pack ordering and before any generative call. ADR-037's packing operates on gate-passed segments only. Extractive highlights and snippets on Search are not generative inputs, so they are unaffected, as ADR-050 states.
4. **A usage change reaches cached generated outputs within one result-cache lifetime.** H2's request-level cache stores generated outputs only under ADR-033 item 1's release-bound key. An entry lives at most min(hot retention of `R`, `result_cache_ttl_s`), which is ≤ 600 s after DI-319 and 60–120 s in effect. That is the bound for a usage-mapping change, and no flush is added. H2 must never extend a generative entry beyond that lifetime. Gateway prompt caches hold no generated response at C0 (`45_I4` D9), so they add nothing to the bound.
5. **K2's catalogues take the four entries.** CT-360 gains the drills "DR restore with a recent cancel" (the restore fails closed, ADR-044 §10) and "home loss during a Websets run" (`HOME_OUTAGE` journal and reconciliation, ADR-043 §5). Their ids follow ADR-059's `<ROW>-FD-<n>` rule, and K2 assigns them. CT-352 gains the MCP revision-share metric (ADR-042 §5), and CT-353 gains the deny-channel age alarm (ADR-040 §3). Each is `reported` until K2 sets a threshold from v0.
6. **Glossary intake.**
   - **(a)** Every term in 59_X2 Register deltas → Glossary enters App. D with its owner ADR.
   - **(b) lane.** In normative text the bare word means only a registered freshness lane, with its ADR-059 id. The other senses are qualified: **gateway lane** (`self-hosted`, `provider`; I4's LLM capacity paths, ADR-054's "self-hosted lane"), **job lane** stays I4's per-kind execution path, F2's bulk path is the **bulk-load path** (the live vendor path is lane L2), and the renderer's paced re-render path is the **render backfill path** (ADR-026).
   - **(c) witness.** The bare word is not used in normative text. The qualified forms are **witness voter** (K2, ADR-048), **re-observation witness** and **delivery witness** (FC-1, ADR-031), **source-level witness** (ADR-023) and **witness time** (`29_F1`).
   - **(d)** Both homonyms are registered as conflict rows, and each row is resolved by this ADR (the lint rule ADR-066 (c) requires a row).
   - **(e)** The recitation "3×10¹¹ claims" joins ADR-067 §4's superseded-answer list. It now reads "3×10¹¹ KE statements and 6×10¹¹ per-source claims" (ADR-021 §3). ADR-021 names that list as the carrier, but ADR-067 does not include the recitation.

7. **The five rows join K4's books.** The `max` effort ceiling and the four Websets ceiling rows are CT-375 (cost ceilings) rows. `plan_floor_usd`, the empty-gate Answer row (price 0) and the index-node surge rate are CT-372 (price book) rows. Each carries `placeholder` until K4 prices it, and ADR-054 lists any row still without a value under "unapplied deltas" (ADR-054 rule 1).

## Consequences

- The KE cannot feed on its own pages through discovery, and a dropped URL is still counted.
- Worksheet v2 gets the ER verifier line in the right pool and stage. Its cost was already in ADR-025's KE total, so no figure moves.
- `ai-use=n` content can reach a generative stage by no path, so INV-193 is enforceable at one point per surface.
- The stated bound for a usage change is short (≤ 600 s, typically ≤ 2 min) and needs no new invalidation machinery. The cost is that a just-changed page can feed a cached answer for up to that long.
- K2's catalogue grows by two drills, one metric and one alarm, none of them paging.
- Normative text uses the qualified forms of two more homonyms. Frozen notes keep their words, and App. D maps them.
- Five price-book and ceiling rows exist as placeholders, so ADR-054's "unapplied" list shows them until K4 prices them.

## Alternatives considered

- **Leave each hand-off to the receiving cluster's plane row.** Rejected: the receiving ADRs are already written and immutable, and O2 drafts the spec Parts from them. An unrecorded hand-off would be lost, as ADR-069 found for `url_provenance`.
- **Count the ER verifier under `classify`.** Rejected: `classify` is defined as the fresh-path document classifiers, and folding a KE stage into it hides the KE lane's share of the reserved tier.
- **Flush H2's cache on a usage-mapping change.** Rejected: the lifetime bound is already short, and a flush keyed on mapping versions would couple the cache key to CT-337, which ADR-033 rejected for the deny epoch for the same reason (Y2 C4).
- **Rename every non-freshness "lane" in the notes.** Rejected: notes are frozen. Qualifying normative text and mapping in App. D is the path ADR-066 already chose.

## Revisit trigger

- K1 or K2 shows `ke_self_host` drops above 1% of C1 intake, which would mean entity URLs are leaking into link extraction upstream.
- The ER verifier's measured GPU use differs from ≈ 14 GPUs by more than 50% at v0.
- `result_cache_ttl_s` is raised above 600 s, or the generative cache is given a key that outlives `R`. The usage bound in point 4 then no longer holds and needs an invalidation rule.
- The glossary lint finds a sense of "lane" or "witness" in normative text that none of the qualified forms covers.
- K4 prices any of the five rows of point 7 at a value that moves a Part X headline cost by more than 5%.
