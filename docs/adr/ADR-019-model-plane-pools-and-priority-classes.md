# ADR-019: Model-plane pools and priority classes: one class register, the read and write pools restated once, D-stream GPU lines, the component register

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30; the OQ-103 PDF/OCR budget is recorded as a working default; ratified at G2)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-E3-09, REQ-E3-10, REQ-E3-16, REQ-E3-20, REQ-E3-22; REQ-E3-12 (amended here); REQ-B2-02, REQ-B2-16 (worksheet submissions); DI-248, DI-249, DI-217, DI-225, DI-234, DI-337, DI-339, DI-347; INV-6, INV-57, INV-58, INV-60
- **Spec:** Part VI (Data platform: E3 batch GPU and the model-serving plane); Part II (Requirements and capacity: the model-plane lines of the worksheet); Part III (Architecture: the component register and the contracts map)

## Context

Q-38 C5 made E3 the owner of the shared model-serving plane. The plane's numbers and vocabularies were written by several notes at different times, and HLD v1 predates most of them:

- **Y5-X4: three class vocabularies and four orders.**
  - `25_E2` D7: `fresh`, `meta`, `repair`, `backfill`, `shadow`.
  - `26_E3` D6: `fresh-embed` > `fresh-extract` > `meta` > `dual-write` > `repair` > `backfill` > `shadow`.
  - `27_E4` D5: `fresh`, `refresh`, `discovery`, `repair`, `backfill`, `shadow`, with weighted fair share 60/30/10 among `refresh`, `discovery` and `repair`.
  - `28_E5` D5: `fresh` > `dual-write` > `repair` > `backfill` > `shadow`.
  - `36_G2` §6.8 step 2 adds a fourth order, "fresh A ≥ fresh B > backfill B".

  E2's `meta` means KV touches (a CPU stage). E3's `meta` means fresh-path classifiers (a GPU stage). X1-G-30 showed that one global order cannot express "serving somewhere" (ADR-016 point 6).
- **Y5-X2 and Y8-X13: the read pool is stated four ways.**
  - HLD v1 §6.2: 270 (229 + 41).
  - `26_E3` D4: 279 = primary Q 3 · H 171 · L 60, plus secondary 3 · 30 · 12 (DI-248; us-east4 after ADR-074).
  - Deltas since then: heavy 171 → 141 primary and 30 → 25 secondary (DI-337); L +≈ 11–12 including the second region's share (DI-347); `light_ml` +≈ 3.3 GPUs mean busy with no provisioned figure (DI-339).
  - `46_I1` §1.3 adds a `verify` role (a 0.4B-class NLI cross-encoder) on the read pool, ≈ 37 GPUs, which `13_B2` does not have (`46_I1` open question 5).
- **Y5-X3: the write pool states means only.** HLD v1 gives ≈ 170 embedding + ≈ 274 extraction GPUs. `26_E3` D6 provisions the fresh classes at peak: EMB ≈ 221, EXT ≈ 302, CLS ≈ 17, so ≈ 540 (388–479 with claim gating; DI-249).
- **Y4-N1: the D-stream GPU lines are missing from the write pool.** They add ≈ 170 GPUs, ≈ 38% of the 444-GPU line at C2 (Y4 §9.3 N1):
  - template-distilled labelling, ≈ 115 A100-class (C1; `21_D1` E-3b, D4);
  - PDF VLM OCR, ≈ 42 H100-class at a 2% page budget (C2; `21_D1` E-4e, D7);
  - the format classifier, ≈ 6 (C1; `22_D2` M-6b);
  - D3's selection model, ≈ 6–8 (≈ 170 GPU-h/day; C1; `23_D3` N-13; DI-234).
- **OQ-103 (operator q-candidate):** adopt `pdf_vlm_page_fraction` = 2% and a one-off publication OCR backfill of ≈ 278k H100-h, ≈ $0.74M as registered (v1)? The note assumes yes, at C2.
- **Y5-X10:** HLD v1 lists the model plane's owner as "unassigned". Q-38 C5 and `26_E3` settle it, but the component register was never updated.
- **Y5-X14:** `26_E3` and `28_E5` were written before F2, F3–F5, H4, H5 and I4. E3's `generate`, `score` and `highlight` profiles and E5's KE assumptions are offers, not agreements.

ADR-016, ADR-017 and ADR-018 add migration-time lines: dual-write, the `W_both` reservation, M_A's floor and the removed dual encode. The X2 plan (§3.3) requires this ADR to restate the pools once. Every count goes to ADR-054 as a DI delta, and every cost to ADR-055.

## Decision

**1. One class register with two axes and one order (Y5-X4; REQ-E3-12 amended).**
- **Origin**, which says why the work exists, is taken from CT-074's `lane_hint` and `crawl_class` and from E5's migration state:
  - `fresh`: an L1-lane change on a bindable generation;
  - `refresh`: a scheduled recrawl change on a bindable generation;
  - `discovery`: a new URL on a bindable generation;
  - `dual-write`: streaming outputs of a generation that is bindable nowhere (staged, or only a rollback target; ADR-016 point 6);
  - `repair` (CT-159), `backfill` and `shadow`.
- **Resource stage**, which says which pool and profile run it: `embed`, `extract` (claim extraction), `classify` (fresh-path classifiers, including D2 stage D and D3 S3) and `doc-model` (D1 template labelling, D1 PDF VLM). CPU stages (`parse`, `meta-touch`) carry the same origin tag but are not E3 pools. E2's old `meta` becomes the CPU stage `meta-touch`.
- **The order of protection** is `fresh` > `refresh` > `discovery` > `dual-write` > `repair` > `backfill` > `shadow`. It works in three tiers:
  - **Reserved tier** (`fresh`, `refresh`, `discovery`): a per-stage reserved share provisioned at peak, never lent, preempted or put on spot (`26_E3` D6, D8). The only exception is ADR-017's `W_both` reservation. Inside the share, `fresh` runs strictly first up to its cap (`27_E4` D6), then `refresh` : `discovery` at 60 : 30. Under sustained RED, C2 sheds discovery first (REQ-E3-16).
  - **Migration tier** (`dual-write`): runs on non-reserved capacity, meaning troughs, blocks and follow-on reservations, and lent GPUs for a non-bindable generation (ADR-017 point 1).
  - **Deferrable tier:** `repair` is guaranteed ≥ 10% of non-reserved capacity (PROPOSED; this keeps E4's 10% weight, so a repair never starves behind dual-write), then `backfill`, then `shadow`, through E2's token buckets.
- **Old names map as follows:**
  - E3 `fresh-embed`, `fresh-extract` and `meta` → (fresh | refresh | discovery) × (embed, extract, classify);
  - E4's queues → one queue per (stage group, origin);
  - E5 D5's order and E3 D6's order are subsumed;
  - G2's "fresh A ≥ fresh B" is superseded by ADR-016 point 6.

  CT-151 queues, CT-147 and CT-152 pressure and CT-148 usage records carry `(origin, stage)`.

**2. The read pool, restated once (Y5-X2; Y8-X13).** These are provisioned GPUs at the design point (E5 arithmetic over the cited rows; PROPOSED until v0 measures):

| Sub-pool | Primary | Secondary (us-east4) | Total | Basis |
|---|---|---|---|---|
| Q: query encode, one encode per execution (ADR-018) | 3 | 3 | 6 | `26_E3` D4. M_A's encoder co-resides during a bake (ADR-017), so it adds 0 GPUs |
| H: heavy rerank | 141 | 25 | 166 | DI-337 |
| L: light rerank and highlights | ≈ 75–76 | ≈ 15 | ≈ 90–91 | `26_E3` D4 60 + 12; DI-347 +11–12, split by L's region ratio; DI-339 `light_ml` 3.3 busy ÷ 0.6 → ≈ 6–7, rounded per failure domain |
| V: `verify` (I1) | — | — | ≈ 37 | `46_I1` §1.3; the region split goes to ADR-054 |
| LC: Dynamic Highlights | 0 | 0 | 0 at C1 | DI-347; CF-084 (H5 chooses) |
| Archive deployment | 1 | 1 | 2 | `26_E3` D3 |
| **Total** | | | **≈ 301–302** | replaces HLD v1's 270 and DI-248's 279 |

- Every sub-pool keeps E3 D4's rule: three failure domains and `max(floor, ⌈busy × peak × share ÷ 0.6⌉)` (REQ-E3-09).
- Lending (≈ 114 primary GPUs, `26_E3` D7) is computed on this pool, and V is lendable on the same terms as L.
- `40_H1`'s ≈ 2.4–4 GPUs of migration-time second encodes are removed (ADR-018).

**3. The write pool, restated once, as two rows (Y5-X3; Y4-N1; DI-249 adopted).**

| Line | Stage | Classes | Mean | Factor | Provisioned | Scope tier | Basis |
|---|---|---|---|---|---|---|---|
| EMB embedding | embed | reserved | 170 | 1.3 | ≈ 221 | C0 | `26_E3` D6 |
| EXT claim extraction | extract | reserved | 274 | 1.1 | ≈ 302 | C0 | `26_E3` D6, D9 |
| CLS fresh-path classifiers | classify | reserved | 13 | 1.3 | ≈ 17 | C0 | `26_E3` D6 |
| D2 format classifier (stage D) | classify | reserved | ≈ 6 | 1.3 | ≈ 8 | C1 | `22_D2` M-6b |
| D3 selection model (S3) | classify | reserved | ≈ 7 (6–8) | 1.3 | ≈ 9–10 | C1 | `23_D3` N-13; DI-234 |
| D1 template labelling | doc-model | origin of the crawl class, not L1i-critical | ≈ 115 (A100-class) | 1.0 | ≈ 115 (A100-class), spot-eligible | C1 | `21_D1` E-3b, D4 |
| D1 PDF VLM OCR (P2) | doc-model | reserved, triggered | ≈ 42 | 1.1 | ≈ 46 | C2 | `21_D1` E-4e, D7; OQ-103 |

- `write_gpus_continuous` (mean): 457 at C0 (HLD v1's 444 plus CLS 13), ≈ 585 at C1 and ≈ 627 at C2.
- `write_gpus_provisioned`: ≈ 540 at C0 (388–479 with E2's claim gating), ≈ 672 at C1 and ≈ 718 at C2.
- The lines mix hardware classes. ADR-054 normalises A100-class to H100-equivalents through E3 D15's hardware-class field.
- Template labelling runs on representatives and drift samples (`21_D1` D4), not on the L1i critical path, so it is provisioned at mean and may use K4's 20% write spot share (`55_K4` D2).
- Troughs (≈ 83 GPUs) carry `dual-write` and deferrable work.
- **Per-migration capacity is not permanent provisioning.** It is booked per impact plan (ADR-017): the 2,048-GPU, 4-day block, the 224-GPU `W_both` reservation and the index surge node-days (ADR-016). The worksheet lists these under `migration_*`.

**4. OQ-103 working default (G2 ratifies).**
- Yes at C2: the 42-GPU PDF VLM line above.
- The publication OCR backfill is a planned E5 job of class `backfill` with its own impact plan (ADR-017 schema). It is approved by the operator at plan time, because it exceeds $150k (`55_K4` D9).
- At ≈ 278k H100-h it exceeds one 4-day block (196.6k booked), so it is planned as a longer block, or as a block plus lending and troughs. It is never planned at on-demand list (REQ-K4-18).
- Cost: ≈ $0.74M as registered, ≈ $0.83M at idle committed or ≈ $1.66M at the block rate (E5 arithmetic, price book v1). On price book v2 (ADR-075): ≈ $1.35M at idle committed ($4.86) or ≈ $1.45M at the DWS calendar-mode rate ($5.20). ADR-055 prices it.

**5. The component register (Y5-X10; Q-38 C5 recorded).** Part III carries these rows:
- **Model-serving plane**, owner E3. It produces CT-016, CT-141…CT-148 and CT-307, and enforces INV-57…INV-60. HLD v1 §4.2's "owner unassigned" is replaced.
- **Migration and repair controller**, owner E5. It produces CT-157, CT-158, CT-159 and CT-165 (CT-160…CT-163 are removal's), and enforces INV-65, INV-66 and INV-69 with E2.
- **Embedding spaces**, owner G2. It produces CT-305 and CT-309. CT-306 rows are E2 derived columns in G2's schema, and the K1 harness produces CT-308.

**6. E3 and E5 offers reconciled against the notes that now exist (Y5-X14).**

| Offer | Consumer now present | Outcome |
|---|---|---|
| `encode` profile: `(model_id, instruction_id, dims)`, micro-batching, in-region, certificate-gated (`26_E3` D2; CT-307) | `40_H1`, `36_G2`, C6 | agreed; one encode per execution (ADR-018) |
| `score` profile: light and heavy sub-pools, prefix sharing, drift certificate | `43_H4` (CT-234; `light_ml` role; DI-337) | agreed; `light_ml` provisioned (point 2) |
| `highlight` profile; optional LC sub-pool | `44_H5` (DI-347) | agreed; LC = 0 at C1, and CF-084 stays H5's |
| `generate` profile: continuous batching, prefix caching, salted caches (`26_E3` D9, D14) | `45_I4` (lanes with priority, queue timeout, cache salt), `46_I1` (`verify` role) | agreed; `verify` is placed in the read pool (point 2); cancel between decode steps is X1-G-52 (OQ-420), ruled by the `agentic-shell` cluster |
| `classify` profile | `21_D1`, `22_D2`, `23_D3` | agreed; D-stream lines placed (point 3) |
| `ExecContext` mapping: deadline → queue timeout, criticality → priority | `41_H2` | agreed (CT-016 register row) |
| E5: KE entity vectors dual-maintained | `33_F5` | superseded by F5's blue/green with D(M) binding (ADR-018) |
| E5: statement recompute after support loss | `32_F4` D11 | matched (Y6 §9.4 X-13) |
| E5: KE withdrawal basis `extractor_defect` (CT-159) | F2, F4 (CT-159 consumers) | agreed; containment is `revoked` (ADR-020) |

## Consequences

- **One order, everywhere.** No note can make a serving generation lose priority to a staged one, and repairs never starve behind a migration. E2, E3, E4 and E5 cite this register instead of their own lists.
- **HLD v2's model-plane line changes.** Read GPUs go from 270 to ≈ 301–302. Write GPUs become two rows (≈ 540 provisioned and 457 mean at C0), plus the D-stream lines by scope tier. K4 reprices the read share and both write rows (ADR-055). Heavy's −35 is roughly cancelled by `verify`'s +37, so the read-pool change comes mostly from L and archive.
- **DI deltas for ADR-054:**
  - `read_gpus_{q,h,l,v,lc,archive}_{primary,secondary}` as in point 2 (supersedes DI-248);
  - `write_gpus_continuous` and `write_gpus_provisioned` with the per-line rows (DI-249);
  - new `fmt_classifier_gpus`, `select_gpus`, `template_label_gpus_a100`, `pdf_vlm_gpus` (from DI-217, DI-225, DI-234);
  - `light_ml_gpus_provisioned` ≈ 6–7;
  - `verify_gpus` ≈ 37;
  - `repair_min_share` = 0.10;
  - retire DI-317's dual-encode factor (ADR-018).
- **INV-57** holds, because lending is unchanged apart from ADR-017's non-bindable dual-write. **INV-58** and **INV-60** are unaffected.
- The numbers are E5 arithmetic over rows computed on different bases. The bake-offs (REQ-E3-20) replace them with measured values.

## Alternatives considered

- **Class register:** (a) keep each note's vocabulary, which leaves four orders and the X1-G-30 failure; (b) one flat list, which cannot express origin shedding and stage pools at once; (c) **two axes with one protection order (chosen)**.
- **Read pool:** (a) HLD v1's 270 predates the sub-pools and every delta; (b) E3's 279 predates H4, H5 and I1; (c) **one restatement with each delta cited (chosen)**.
- **Write pool:** (a) means only, which breaks `bud_l1_embed` at every crawl peak (`26_E3` D6 (a)); (b) every line at peak, which idles ≈ 30%; (c) **two rows, with the factor set per line by L1i criticality (chosen)**.
- **D-stream lines:** (a) leave them to the D notes, which understates the write line by ≈ 38% at C2; (b) **place them by stage and scope tier (chosen)**.

## Revisit trigger

Reopen this decision if any of the following happens:
- ADR-010 adopts reading (b) of X1-G-04 (embedding before admission, ≈ 3.4× the embedding line).
- A bake-off (REQ-E3-20) moves any line by more than 20%.
- H5 adopts Dynamic Highlights broadly (CF-084: up to ≈ 1,530 GPUs for universal use).
- CF-081's ruling changes the extraction rate.
- A second hardware class enters a profile (REQ-E3-24).
- Write pools move outside home (C3).
- Measured repair latency shows the 10% minimum share is too small.
