# 58_X1e — Walkthrough (e): one embedding-model migration under live traffic

**Stream:** X (cross-stream convergence, W4)
**Ledger rows covered:** X1, walkthrough (e) of five: "one embedding-model migration under live traffic"
**Researched:** 2026-11-30 (composition over repository notes only; inputs read 2026-11-30T05:07Z–05:23Z; written from 2026-11-30T05:23:46Z)
**Author:** claude-opus-5-5 (W4 X1 walkthrough worker (e), common brief v3, effort xhigh per Q-24)
**Depends on notes:**
- syntheses: `Y2` §4, §7, §11 (HLD v1, frozen by Q-38); `Y5` §4–§9 (data platform); `Y7` §4–§9 (indexing); `Y8` (grep: H1/H3 migration rows); `Y11` (grep: K1/K4 rows);
- plane notes, by section: `28_E5` (header, Verdict, §0, §2, §3, D1–D5, §7, §9, Open questions, REQs); `36_G2` (§2, §3, §6.7, §6.8, D2, D5, D7–D12); `39_G5` (§1.4, §2, §3, §6.2, §6.6, §6.7, D3, D6, D7, D11, REQ-G5-20…23); `26_E3` (D3, D6, D7, D8); `25_E2` (D5, impact-plan lines); `27_E4` (line on write-pool sharing, D6 via `Y5`); `37_G3` (D7, D8, D11 via `Y7`); `40_H1` (Verdict 3, §2 numbers, D3, D4, D11, DD-2, REQ-H1-05, REQ-H1-20); `41_H2` (CT-H2-2, rule 3); `42_H3` (D3, D10, failure row 7, REQ-H3-22); `43_H4` (§6.3); `33_F5` (§7.7, D5, D11, F5-F11); `52_K1` (D2, D3, D11, INV-K1-e, §7); `53_K2` (D6, REQ-K2-16); `55_K4` (F4, D9, REQ-K4-17/18); `13_B2` (§4.7); `14_B3` (FS-05, FS-20); `48_I3` (grep: release stamps, KE cursors); `11_B1` (grep: `score`, REQ-B1-13); `50_J1` (grep: regions);
- registers: `conflicts.md` (all rows scanned), `open-questions.md`, `invariants.md`, `contracts.md`, `docs/design/capacity/assumptions.csv` and `capacity_output.md`; ledger §Q (Q-1…Q-41).

**Confidence overall:** medium-high. Every number is taken from a cited note or is E5 arithmetic over cited numbers (shown). Confidence is lower on the intended semantics of three under-specified hops (the T2 swap transition, publication during the regional soak, and the post-cutover state of the old generation), which is exactly why they are logged.

> **How to read.** §0 frame and rulings; §1 the cast and the identifiers carried; §2 the walk W0–W15 in time order, each hop with component and owner, contract, identifiers, invariants, numbers, the most likely failure and its handling, and the gaps it raises; §3 a sequence diagram; §4 the timeline and cost ledger; §5 the invariant trace; §6 the gap log (new items `X1e-G-1…19`, then items already registered or ruled, cited by id); then the required closing sections. Evidence class is **E5** (our composition) throughout. No web research, no paid calls (spend $0). Technologies are named only where a note names them as compared options (Q-7).

---

## Verdict

1. **The notes carry one embedding migration end to end, and most hops compose.** A single fenced controller (CT-157, `28_E5` D1) drives one state machine, `proposed → expanding → backfilling → verifying → cutting_over → baking → contracting`, across E2 (generations, binding), E3 (GPUs, certificates, model sets), G3/G5 (codebooks, segments, publication), K1 (gates) and H1/H2 (read path). At the design point the lifecycle is ≈ 197 h (≈ 8.2 days) from cut C0 to contract and ≈ $1.55M at list (`28_E5` D3), ≈ $1.37M at price-book rates (CF-092, resolved by `55_K4` F4, D9).
2. **The streaming half and the fences hold.** Dual-write from C0, a resumable backfill keyed by `artifact_key = H(space_id, input_digest)`, the binding condition (a)–(d) (`25_E2` D5), runtime certificates (CT-308), canary rows, and the manifest's space and codebook closure checks guard FS-05 and FS-20 at every hop where they can fire. H2's typed `Embedding<encoder_gen=g>` makes an encoder/view mismatch a type error (`41_H2` rule 3).
3. **The cutover hop does not compose as written.**
   - **T0 cannot stage space B in place** (blocker, X1e-G-1). A space change also replaces T0's RAM-resident int8 rescoring vectors, 4,096 B of T0's 7,726 B per document (`13_B2` §4.7). With the codes, B's T0 views are ≈ 60% of T0 node RAM, not the 6.6–7% that `28_E5` D3 and `39_G5` §6.6 count. That is above both G5's ≈ 15% in-place threshold and the 30% headroom.
   - **T2's per-replica rolling swap** (`28_E5` D3) passes through states where neither space has h_min = 2 in-sync replicas, and swapped replicas cannot serve the 15-minute hot window (INV-164) (X1e-G-2, extends CF-205/OQ-389).
   - **No note says what releases look like while home serves B and the EU serves A for the 24 h soak**, given one region-independent release lineage (`39_G5` D8, D11 (d)) (X1e-G-3).
4. **The old generation's life after cutover is under-specified in the data platform.**
   - E2's register `{serving, building?}` retires A at cutover, so A's dual-write outputs fail binding condition (a) during the soak and bake (X1e-G-4).
   - The pre-cutover "priority flip" demotes A to `dual-write` while the EU still serves A for 24 h (X1e-G-5).
   - No pool owns the ≈ 170 mean (≈ 221 peak) GPUs of dual-write outside the block, which ends at 96 h of a 197 h lifecycle, and K4 forbids planning migration capacity at on-demand list (X1e-G-6).
5. **The gates are not budgeted or framed.**
   - E5's timeline gives the staged gates G-T0 and G-T1 no wall time and the verify state 12 h, while K1's M class needs ≤ 48 h with human-labelled diffs (X1e-G-7).
   - No frame is defined for a paired A-vs-B replay, because K1's open frames are month-old releases in space A (X1e-G-8).
   - E5's dark reads on ≤ 1% of non-ZDR traffic contradict K1's opted-in-only shadow rule and the Q-41(f) opt-in default (X1e-G-9).
6. **The read path mostly holds, with two contradictions.** H1 still plans tier-mixed, two-encode migrations that G2 and E5 forbid (X1e-G-10). K2 requires every model change to roll out one failure domain at a time, which the atomic per-region switch does not do (X1e-G-11).
7. **Count:** 19 new items (1 blocker, 10 major, 8 minor). About 25 registered or ruled items are cited instead of re-logged (§6.2). The most important are CF-090, CF-205/OQ-389, OQ-155, OQ-161, CF-096/OQ-159/CF-114, CF-188, CF-190 and Y5 X-4/X-5.
8. **Rulings applied.**
   - Q-39(c): T2 dense index-recall floor 0.90 under K1 per-slice gates, at W7.
   - Q-39(d): product entities outside the KE hot set, at W12 (X1e-G-15).
   - Q-41(f): opt-in eval logs as the working default, at W8 (X1e-G-9).
   - Q-41(c): worksheet values lead, K4 values beside, in §4.
   - Q-39(a) robots precedence and Q-39(b) leaked keys are not touched by this walk.

---

## 0. Frame, rulings and the scenario

**Frame.** HLD v1 (`Y2`, frozen by Q-38) supplies the frame. Its read set is `{region, R, K, C, E, S, M}`, bound once at admission (`Y2` §7). M is the model set, which the read set carries (CT-144, `26_E3` D3).

Q-38 rulings this walk relies on:
- C5: E3 owns the shared model-serving plane.
- C2: G5 decides cross-region transport. `39_G5` D8 decided to replicate segments.
- B13: pins last ≤ 7 days.
- B15: fitting scalars is tuning, not training.

HD-9 rules out query-side adapters and compatible-space training, so the move from A to B is a full re-embed (`36_G2` D10 (d); `28_E5` D3 (b)). Q-30 and Q-31 make every model self-hosted and off the shelf, with a tracked quality gap.

**Scenario** (design point, Q-23). The serving space A is replaced by a candidate space B, for example `36_G2` D1's registered challenger or a new revision. Every space-dependent artifact changes:
- doc vectors, T0 passage vectors and KE entity vectors (`36_G2` D2);
- int8 rescoring vectors and binary codes (`36_G2` D5);
- IVF codebooks (`37_G3` D7);
- the query encoder configuration.

Live load during the migration:
- **Corpus:** 10¹¹ served documents (T0 2×10⁹, T1 8×10⁹, T2 9×10¹⁰), holding 1.06×10¹¹ vectors (`28_E5` §0).
- **Regions:** two, home (primary) and EU.
- **Interactive load:** 10,439 retrieval executions/s at peak (`docs/design/capacity/capacity_output.md`).
- **Crawl:** 70,602 payload-bearing observations/s into G-CPU (`25_E2` §0).
- **Embedding:** 1.79×10⁹ documents embedded per day per space (`28_E5` §0).
- **Freshness lanes keep their targets:** L1i p50 ≤ 5 min and p99 ≤ 30 min (`Y2` §7).

**Method.** The L2 syntheses and registers were read first. Plane notes were opened only for the sections listed in the header. Every hop names its owning note and decision ids.

---

## 1. The cast and the identifiers carried

| Component | Owning note | Role in the walk | Identifiers it carries or mints |
|---|---|---|---|
| Migration controller | `28_E5` D1–D5 | orchestrates; never executes | `migration_id`, `state_version`, `controller_epoch`, `op_id`, `cut_C0`, `impact_plan_id`, `reservation_id` |
| Embedding space, query config | `36_G2` D8 (CT-305, CT-309) | defines A and B | `space_id = H(doc_side_digest)`; `qcfg_id = H(space_id, instruction_set_version, query_template_version)`; `profile_id` |
| Certificates | `36_G2` D8, K1 harness (CT-308) | runtime equivalence per (space, runtime) | `runtime_cert_id`, `probe_set_id` |
| Model registry, model sets, readiness | `26_E3` D3 (CT-141, CT-144, CT-145) | what is servable where | `model_id`, `model_set_id` (M_A, M_B) |
| Column registry, planner, commit authority | `25_E2` D5–D8 (CT-134…CT-140) | generations, work, binding | generations `g_A`, `g_B`; `artifact_key`; `work_id`, `attempt_id`; stable row id |
| Write pool, capacity block, lending | `26_E3` D6–D8 (CT-146, CT-148) | GPUs and their owners | work class (`fresh-embed`, `dual-write`, `backfill`, …), usage record per `(work_id, attempt_id)` |
| Transport and pressure | `27_E4` (CT-149, CT-151, CT-152) | doorbells, leased queues, the ladder | `(v_prev, v_now)`, pressure level per (stage, class, region) |
| Codebooks | `37_G3` D7 (CT-310) | IVF per (tier, space, generation) | `codebook_id` |
| Coordinator, builders, manifests, directory | `39_G5` (CT-066, CT-325, CT-327, CT-075) | build, publication, activation | release id `n`, `segment_id`, `R_bind` per shard group |
| Gate runner | `52_K1` (CT-342, CT-344, CT-345, CT-314, CT-348) | evidence for every activation | frame id, gate record id, `AnnRecallReport` |
| Router, runtime, fusion | `40_H1` (CT-218), `41_H2` (CT-065, CT-222), `42_H3` (CT-228) | the read path | read-set token `{R, K, C, E, M}`, `RouterRelease` id |
| KE serving | `33_F5` D5, D11 (CT-202) | entity vectors | KE version `K = (ts, D)` |
| Cost and approval | `55_K4` D9 (CT-372) | price book, approval tiers | price-book version |
| Reliability | `53_K2` D6 (CT-352, CT-353) | SLOs, rollout domains, burn halts | — |
| Removal | `14_B3` D11, `28_E5` D13 (CT-071, CT-160, CT-162, CT-163) | removal dominates every generation | deny epoch `E`, `purge_id` |

---

## 2. The walk, hop by hop

**Summary** (t in hours from C0; the clock is `28_E5` D3's):

| Hop | t | Component (owner) | Contract crossed | Most likely failure | Gaps |
|---|---|---|---|---|---|
| W0 | −weeks | G2 / E3 registry / K1 | CT-305, CT-141, CT-344 → CT-345 | B loses only after quantisation | — |
| W1 | −weeks | E2 → E5 → K4 → E3 | CT-139, CT-157, CT-372 | no block in the window | G-6, G-16, G-17 |
| W2 | 0 | E5, E2, E3, K3 | CT-134, CT-308, CT-307, CT-071, CT-130 | a mis-padded runtime | — |
| W3 | 0–197 | E2/E3/E4 streaming | CT-149, CT-135/151, CT-146, CT-136, CT-137/138 | write-pool backlog | G-5, G-6 |
| W4 | 0–0.5 | G3 | CT-310 | list imbalance | — |
| W5 | 0.5–4.0 | E2 backfill, E3 block, K1 | CT-135…138; CT-344 | B loses on T0 slices | G-7, G-8 |
| W6 | 4.0–89 | E2/E3, lending, spot | CT-151, CT-152, CT-148 | block expires at 85% | G-6 |
| W7 | continuous | G5 shadow build, G3 | CT-138 → CT-325/311, CT-314 | T0 staging does not fit | **G-1**, G-3 |
| W8 | 89–101 | E5, K1, E3, H2 | parity, CT-345, CT-145, CT-331 | parity stalls on a residue | G-7, G-9, G-12, G-5 |
| W9 | 101 | G5 P1–P6, H2 directory | CT-066, CT-145, CT-075, CT-327 | encoder-first release (FS-20) | **G-1**, G-2, G-11 |
| W10 | 101+ | J1 → H2 → H1 → shards → H3 | CT-065, CT-307, CT-313, CT-222/312, CT-228 | router without B exemplars | G-10, G-12, G-19 |
| W11 | 101–125 | E5, G5 D8, E3 EU | CT-154, CT-145 | controller crash between regions | G-2, G-3, G-4, G-5, G-18 |
| W12 | 101–197 | F5 | CT-202, `K = (ts, D)` | encoder generation mismatch | G-15 (CF-096) |
| W13 | 125–197 | E5, K1, K2 | CT-348, CT-066 rollback | B regresses on day 2 | G-4, G-13 |
| W14 | 197 → +30 d | E5, E1 GC, E3 archive | CT-134 retire, CT-132, CT-165 | purge misses A's fp16 rows | G-14 |
| W15 | any | K3 deny set, E5 closure | CT-071, CT-160, CT-162, CT-163 | a backfill re-materialises a removed row | — |

### W0 — Bake-off and registration (t = −weeks; state `proposed`)

- **Component (owner):** G2 defines space B (`36_G2` D1, D8, D11). E3's model registry stores it (`26_E3` D3). K1 runs the bake-off (`52_K1` D2, D3).
- **Contracts:**
  - CT-305 `EmbeddingSpace`: immutable. `space_id` hashes the weights, tokenizer, pooling, padding side, normalisation, template, truncation, dims and dtype.
  - CT-141 registry entry: content-addressed, licence-gated (REQ-G2-21), mirrored per region.
  - CT-344 `EvaluationRequest` → CT-345 gate record. The class is **M** (`52_K1` D2). It derives from the digest diff and cannot be chosen by the requester.
- **Identifiers:** `space_id_B`, `model_id_B`, `qcfg_id_B`, and B's `QuantizerProfile` (`profile_id`, fitted on ≈ 10⁶ stratified vectors, `36_G2` D6).
- **Invariants:** INV-58 (no silent substitution), INV-154 (space closure, armed for later hops), INV-K1-a (an activation needs a gate record of its kind's class).
- **Numbers:**
  - The closed-corpus frame is 10⁷ documents, ≈ 24 GB of index, with exact ground truth (`52_K1` D3).
  - Gates run in the **deployed** representation: ρ ≥ 0.97 on every gated slice, and the cheapest candidate within tolerance wins (`36_G2` D11).
- **Most likely failure:** B wins in fp16 but loses after binary quantisation on a language slice. Retention is model-specific, 75–96% (`36_G2` F6, FM-3; RK-032). *Handling:* the deployed-representation gate shows the loss before any GPU-hour is booked.
- **Gaps:** none new. CF-188 (LLM-judge labels vs human-labelled diffs for M-class changes) is open and affects how much human labelling this gate needs.

### W1 — Impact plan, approval and booking (t = −weeks to −days)

- **Component (owner):** the E2 planner (`25_E2` D6) → the E5 controller (`28_E5` D3, `proposed`) → K4 approval (`55_K4` D9) → an E3 capacity booking (`26_E3` D8).
- **Contracts:**
  - CT-139 impact plan, from an E2 shadow on 10⁵ rows per tier × slice: affected rows by tier, GPU-h, $, wall time per fleet option, and dual-write overhead.
  - CT-157 `Migration` record: kind `model_space`, mode `atomic` (`28_E5` D2), and targets `doc_vec`, `passage_vecs`, KE entity vectors and codebook generations. Its events (CT-158) flow out through the CT-153 outbox.
  - CT-372 price book.
  - REQ-E3-22: a capacity plan inside the impact plan.
- **Identifiers:** `migration_id`, `impact_plan_id`, budget owner, `reservation_id`, capacity booking.
- **Invariants:**
  - INV-6: reserve before spend, and pause at 1.5× the plan (`28_E5` D5).
  - INV-66: at most two live versions, so a third space waits.
  - INV-12, INV-16: the record moves by CAS on `(state_version, controller_epoch)` with an `op_id`.
- **Numbers:**
  - The work: 1.36×10¹⁴ tokens, 181,309 GPU-h (`backfill_gpu_h`).
  - The capacity: a 2,048-GPU block, 96 h booked ≤ 8 weeks ahead (`26_E3` D8, F12).
  - The approval: an operator above $150k, which a full re-embed always exceeds (`55_K4` D9; answers OQ-136).
- **Most likely failure:** no block is available in the window (RK-093). *Handling:* the migration waits. The plan re-prices on the 512-GPU steady fleet: 354 h, ≈ $1.66M at list (`26_E3` D8).
- **Gaps:**
  - X1e-G-6: the capacity plan has no line for dual-write after the block ends.
  - X1e-G-16: G2's sizing disagrees with the booked block.
  - X1e-G-17: K4 states the block cost two ways.

### W2 — Expanding (t = 0)

- **Component (owner):** the E5 controller drives the E2 register, E3 certification and deployment, and K3's deny-set hygiene (`28_E5` §3 `expanding`; `26_E3` D3).
- **Contracts:**
  - CT-134 register: `building := g_B`, by fenced CAS.
  - CT-308 certificate per runtime, per pool, per region. A runtime passes on a 10,000-text probe set with p01 cosine ≥ 0.999 and top-100 overlap ≥ 0.99 (PROPOSED; OQ-325, method by `52_K1` D9).
  - CT-016/CT-307: the encode profile refuses `space_id_B` on an uncertified runtime.
  - Deployment ≠ activation: B's query encoder is deployed warm but unroutable.
  - CT-071: the deny set reaches B before any B write.
  - CT-130: the cut C0 is recorded on the migration record.
- **Identifiers:** `g_B`, `runtime_cert_id`, C0 (one committed version per shard).
- **Invariants:** INV-12, INV-58, INV-60 (a canary row per batch), INV-67 and INV-68 (removal reaches B first).
- **Numbers:** dual-write must stay healthy for one planner cycle before C0 is recorded.
- **Most likely failure:** one pool's runtime pads on the wrong side under last-token pooling (`36_G2` FM-2; `Y5` §7 drill 7). *Handling:* the certificate fails and the gateway refuses B on that runtime. After certification, the batch canary fails, nothing binds, and the host is quarantined after 2 failures in 10 min (`26_E3` D13).
- **Gaps:** none new.

### W3 — The streaming half: a page that changes during the migration (t = 0 … 197 h)

- **Path:**
  1. Fetch, then the P-OBS group commit (`24_E1` D3, as summarised in `Y5` §4.2).
  2. CT-149 doorbell (a hint only, INV-61) and CT-074 version range.
  3. The E2 planner diffs desired against bound keys for **both** `g_A` and `g_B` (`25_E2` D6).
  4. G-CPU appends the row with its CPU columns (`25_E2` D9).
  5. CT-135 descriptors go onto CT-151 leased queues: A in `fresh-embed`, B in `dual-write` (`26_E3` D6).
  6. The E3 worker (CT-146) writes CT-136 candidate files, keyed by stable row id, with the `runtime_cert_id`.
  7. The shard commit authority applies the binding condition (a)–(d) (`25_E2` D5, D8) and writes CT-137 bindings.
  8. CT-138 completion reaches the G5 P1 cut. A's views enter the next 60 s data release (`39_G5` D2); B's views feed the shadow build (W7).
- **Identifiers:**
  - `doc_key`, `obs_id`, stable row id;
  - `artifact_key_A = H(space_A, input_digest)` and `artifact_key_B = H(space_B, input_digest)`; the same input digest means one artifact per space (`36_G2` §3);
  - `work_id`, `attempt_id`, and `op_id = H(work_id, generation, assembly digest)` (`25_E2` D8).
- **Invariants:**
  - INV-2, INV-53, INV-54 (identity alignment, never positional).
  - INV-11: a T0 update waits for the *serving* space's vector up to 30 min (`39_G5` D3).
  - INV-12 and FS-05: late outputs of an undesired generation are stored inactive.
  - INV-63: backpressure never drops accepted work.
- **Numbers:**
  - Dual-write costs +4,081 GPU-h/day ≈ 170 GPUs on average, ≈ 221 at the 1.3 `fetch_peak_factor`, $28.1k/day at list (`28_E5` §0; `26_E3` D6).
  - Work items take ≤ 60 s, ≈ 9,350 documents each.
  - The L1i hop budget is ≈ 115 s p50 (`27_E4` D6).
- **Most likely failure:** a write-pool backlog, from a news spike or a GPU outage. *Handling:*
  - backfill and shadow pause first (RED/BLACK on the CT-152 ladder, `28_E5` D5, `27_E4` D7);
  - T0 updates hold ≤ 30 min, then publish without the vector (`39_G5` D3);
  - B's dual-write lags without touching serving, until the priority flip in W8.
- **Gaps:**
  - X1e-G-5: the priority flip demotes a generation that still serves.
  - X1e-G-6: no pool runs dual-write.
  - Related: Y5 §9.3 X-4 (class vocabularies; G2 even puts "fresh B" at fresh priority, `36_G2` §6.8 step 2) and CF-089/Y5 X-5 (the T0 vector view on the L1i path).

### W4 — B's codebooks (t = 0–0.5 h)

- **Component (owner):** G3 (`37_G3` D7), running on block GPUs.
- **Contract:** CT-310 `Codebook`, one per (tier, space B, generation). nlist is 2¹⁸ for T0/T1 and 2²⁰ for T2. Fitting is deterministic, seeded k-means on a stratified sample of ≥ 30 × K per tier (`28_E5` D3).
- **Numbers:**
  - The T2 sample is ≥ 3.1×10⁷ vectors (30 × 2²⁰).
  - The T2 fit costs ≈ 0.5 GPU-h.
  - A whole-index re-assignment costs ≈ 8.4k vCPU-h ≈ $374 (`37_G3` §1.4).
- **Invariants:** INV-155 (codebook closure) and INV-2. Fitting is index construction (OQ-326, default allowed).
- **Most likely failure:** list skew (p99/mean list size > 4). *Handling:* refit before any B segment is built (`37_G3` D7 triggers).
- **Gaps:** none.

### W5 — T0 backfill and gate G-T0 (t = 0.5–4.0 h)

- **Component (owner):** the E2 planner in class `backfill`, over pack-aligned fragments (`28_E5` D3); the E3 block; K1.
- **Contracts:** CT-135/151/146/136/137 as in W3, plus G-T0 through CT-344 → CT-345 ("K1 T0-restricted slices, A vs B, at equal depth").
- **Numbers:**
  - T0 is 7,110 GPU-h, 3.92% of tokens, ≈ 3.5 h on 2,048 GPUs.
  - T0 churns 25% a day, so 64% of its backfill is re-embedded by dual-write before cutover (`28_E5` §0).
  - Aborting at G-T0 frees ≈ 160k GPU-h of booked block time, ≈ $1.1M at list.
- **Invariants:** INV-6, INV-16, INV-65 (A stays fully served).
- **Most likely failure:** B loses on T0 slices. *Handling:* abort. B stays inactive (never deleted to invalidate it), and the reserved capacity is redirected (REQ-E5-07).
- **Gaps:** X1e-G-7 (no gate wall time) and X1e-G-8 (no frame for an A-vs-B replay).

### W6 — T1, G-T1, then T2 (t = 4.0–89 h)

- **Component (owner):** E2 and E3 on the block, plus lending (`26_E3` D7), spot and write troughs (`26_E3` D8).
- **Contracts:** CT-151 queues; CT-152 pressure; CT-148 GPU usage records charged to the migration's owner.
- **Numbers:**
  - T1 is 14,220 GPU-h (6.9 h). T2 is 159,979 GPU-h (78.1 h). Together that is 88.5 h of the 96 h booked.
  - Lending offers ≈ 114 primary read GPUs, ≈ 2,740 GPU-h/day, only to `repair`, `backfill` and `shadow`. Reclaim takes ≤ 1 s soft and 2 s hard.
  - Drain on notice: the spot notice is 2 min and the block ends at T − 30 min. A lost item costs ≤ 60 s × one GPU.
- **Invariants:** INV-57 (read isolation), INV-63, INV-6.
- **Most likely failure:** the block expires at 85% (FD-1; `26_E3` D8). *Handling:*
  - A stays served and the switch waits.
  - The ≈ 27k GPU-h residue is re-priced onto lending, troughs and spot (≈ 2–4 days), or onto a 1-day block.
  - Dual-write accrues $28k/day while it waits, and the record shows it (INV-8).
- **Concurrency case:** an extractor repair lands mid-backfill. The affected-set fence makes B defer rows in the repair's affected set and embed them once, against the repaired projection. That saves ≤ 3.6k GPU-h for a 2% repair, and the result is order-independent (`28_E5` D5, FD-8).
- **Gaps:** X1e-G-6.

### W7 — Shadow build and staging of B's segments (continuous from the first T0 batch)

- **Component (owner):** the G5 coordinator and builders (`39_G5` D2, D11, §6.6), in the G3 segment format.
- **Contracts:**
  1. CT-138 completion of B's views feeds a shadow build, ≈ $1k of compute for the whole index (`39_G5` §6.6).
  2. The build produces CT-325 `SegmentRef` and CT-311 `VectorSegment` with readiness (`codebook_id`, `profile_id`).
  3. The build catches up the 60 s deltas.
  4. Staging follows REQ-G5-22: in place if the changed views are ≤ ≈ 15% of node RAM, otherwise a temporary replica group.
  5. K1 issues a CT-314 `AnnRecallReport` per tier.
- **Numbers:**
  - Recall floors: R_idx@100 ≥ 0.95 for T0/T1 and **≥ 0.90 for T2 (Q-39(c))**, guarded by K1's per-slice release gates on T2-served traffic. Filtered R_idx@10 ≥ 0.90 per bucket (`37_G3` D8).
  - A temporary 55-node replica group costs ≈ $15–20k per day (`39_G5` §6.6).
  - Space-dependent bytes per document (`13_B2` §4.7): T0 has codes 544 B (4 vectors × 136 B) plus int8 rescoring 4,096 B, both in RAM. T1 has codes 136 B in RAM plus int8 1,024 B on NVMe. T2 is the same as T1.
- **Invariants:** INV-161 (residency precedes activation), INV-155, INV-157 (deterministic shard responses), INV-2 (`segment_id` is pure).
- **Most likely failure:** T0's staging does not fit in place. B's T0 views are 4,640 of 7,726 B/doc ≈ 60% of T0 node RAM, ≈ 0.66 TB of a ≈ 1.1 TB T0 shard (E5 from `13_B2` §4.7, `39_G5` §1.4) (**X1e-G-1**).
  - T1 fits in place at ≈ 11% of RAM, and its int8 stays on NVMe.
  - T2's codes and int8, ≈ 3.7 TB per shard (3.21×10⁹ docs × 1,160 B), fit beside the ≈ 6.5 TB used of a T2 node's ≈ 30 TB of local NVMe (E5 from `13_B2` §4.7). That confirms CF-090's resolution for the staging half.
- **Gaps:**
  - **X1e-G-1.**
  - X1e-G-3: a shadow lineage that catches up every 60 s release is a second release lineage, which `39_G5` D11 (d) rejects.

### W8 — Verifying (t = 89–101 h)

- **Component (owner):** the E5 controller, K1, E3 readiness, H2 (dark reads) and the G5 pin pool (`28_E5` D3).
- **Contracts:**
  - **Parity:** |served docs lacking B| ≤ |served docs lacking A| + δ, with δ = 10⁻⁴ of the tier (PROPOSED; REQ-E5-06).
  - **K1:** the full slice suite in the deployed representation, with the worst slice reported (CT-345).
  - **Dark reads:** ≤ 1% of non-ZDR executions against B's staged release, through the pin pool (CT-331), aggregates only (REQ-E5-27).
  - **Readiness:** CT-145 `servable ∧ floor_met` for M_B per region.
  - **Priority flip:** at ≈ T − 1 h, B takes the fresh class and A drops to `dual-write`.
- **Identifiers:** gate record id, M_B, the staged release id.
- **Invariants:** INV-3 (output-complete at an admissible cut), INV-65, INV-59, INV-173 (INV-K1-e).
- **Numbers:**
  - Dark reads are ≈ 104 executions/s at the 10,439/s peak (E5).
  - The query encoder is ≈ 1.2 GPUs busy at peak (`40_H1` §2), so a second encoder is not a capacity problem.
- **Most likely failure:** parity stalls on a tail of `FAILED_TERMINAL` or quarantined rows. *Handling:* the residue metric, by reason, blocks cutover (INV-8; `28_E5` D1). The rows are redriven through the planner under a new attempt.
- **Gaps:**
  - X1e-G-7: verify gets 12 h, K1's M class needs up to 48 h.
  - X1e-G-9: dark-read eligibility and serving path.
  - X1e-G-12: B's router and fusion scalars must be gated here.
  - X1e-G-5: the flip.

### W9 — Home cutover: the structural release (t = 101 h)

- **Component (owner):** G5 P1–P6 and the manifest checker (`39_G5` §6.2), E3 readiness, the serving directory, and H2 binding (`41_H2` DD3).
- **Contracts:**
  - **CT-066 manifest:** `kind: structural`, `gate_evidence[]`. Every tier's vector views are at B, with `codebook_id`, `index_profile_id` and `space_id`. `models` names B's `QueryEncoderConfig` (CT-309), and `model_set_id = M_B` (CT-144).
  - **P3 readiness:** consumes CT-145.
  - **The checker** verifies codebook closure and that `QueryEncoderConfig.space_id` equals every vector view's `space_id` (the FS-20 guard, `36_G2` D8).
  - **P5:** a registry head CAS n−1 → n, with `op_id` and lease epoch.
  - **P6, per replica:** stage, verify checksums, self-test (each sampled document's own vector must come back top-1), flip, then report CT-075.
  - **CT-327:** `R_bind` = the newest release on ≥ h_min = 2 in-sync replicas per shard group.
  - **H2** binds the newest R with `R_bind ≥ R` on every shard group the plan may touch.
  - **Mechanics per `28_E5` D3:** T0/T1 swap in place. T2 swaps per replica: drain, load ≈ 0.41 TB of B codes per shard in ≈ 41 s from NVMe, verify, rejoin.
- **Identifiers:** release `n`, M_B, `segment_id`s, `R_bind`.
- **Numbers:**
  - Replicas per shard group: 3 in the primary region and 2 in the EU (`min_replicas_primary`, `min_replicas_secondary`: "N+1").
  - CPU needs only 2 replicas (`13_B2` §4.7).
  - The hot window is 15 min (`39_G5` D7; INV-164). Δ = 60 s.
- **Invariants:** INV-11, INV-12, INV-154, INV-155, INV-161, INV-164, INV-65.
- **Most likely failure:**
  - An encoder-first or mismatched release (FS-20, FD-2): the checker and P3 refuse it.
  - A replica stalls its activation: it becomes `lagging`, is excluded from binding, and `R_bind` proceeds (`39_G5` FD-6).
- **Gaps:**
  - **X1e-G-1:** the T0 in-place swap does not fit.
  - X1e-G-2: the T2 rolling-swap transition.
  - X1e-G-11: the rollout domain.

### W10 — The first query on space B (home region, t ≥ 101 h)

- **Path:**
  1. The J1 gateway admits the request.
  2. H2 binds the read set `{R = n, K, C, E, M_B}` as a MAC'd, region-scoped token (CT-065).
  3. H1 S0 normalises the query.
  4. The query-embedding cache, keyed `(qcfg_id_B, normalised text)`, misses. It is region-bound, its TTL is ≤ 24 h, and it never survives a `qcfg_id` change (`36_G2` D7).
  5. One encode runs on CT-307.
  6. H1 runs exemplar kNN with B's exemplar vectors from the `RouterRelease` (CT-218, part of M; `40_H1` D3, D4).
  7. One `CoarseProbe` per tier runs over B's codebook (CT-313).
  8. About 47 shard RPCs (CT-222) carry the typed `Embedding<encoder_gen = B>`.
  9. `DenseSearch` runs stages A → B → C (CT-312).
  10. H3 fuses: wRRF at C0, and CC with α keyed to `(space_id, lexical scoring version)` at C1 (CT-228; `42_H3` D3).
  11. H4 reranks, and the response returns the read-set token (`x-<P>-release`).
- **Numbers:**
  - One encode is ≈ 2.84×10¹⁰ FLOP per 32-token query, ≈ 0.115 ms on one accelerator at 25% MFU (`Y8` §6).
  - `lite` has 12 ms of slack (`bud_lite_slack`), which rules out a second encode (`36_G2` D7; `28_E5` D3 (d)).
- **Invariants:** INV-11, INV-108 and INV-154 (encoder/view agreement), INV-10, INV-25 (stage-C rescoring), INV-4 (deny before top-k).
- **Most likely failure:** the bound `RouterRelease` carries no B exemplars or calibration. *Handling:* kNN abstains and the generic baseline applies (`40_H1` D11). At C1, fusion falls back to RRF with a logged reason (`42_H3` D3, row 7). Pinned pre-cutover tokens (RM-P) still bind M_A through the archive deployment (INV-59).
- **Gaps:**
  - X1e-G-10: H1's dual-encode migration model.
  - X1e-G-12: B's router and fusion artifacts.
  - X1e-G-19: Find Similar's `score` changes scale.

### W11 — Soak, then EU cutover (t = 101–125 h)

- **Component (owner):** the E5 controller; G5's segment replication (`39_G5` D8, Q-38 C2; CT-154 sends objects before metadata); E3 readiness in the EU (CT-145).
- **Mechanics:**
  - The EU cuts over "by the same release identity (segments replicated, G5 D8)" after a 24 h soak (`28_E5` D3).
  - The EU's T2 rolling swap runs with 2 replicas per shard group.
  - Regions on different spaces are "allowed, since a tenant sees one region (INV-10)" (`28_E5` D1).
- **Numbers:** 24 h of dual-write ≈ $28k at list; EU replicas, 2 per shard group.
- **Invariants:** INV-10, INV-162 (one logical release, any byte-identical copy), INV-59.
- **Most likely failure:** the controller crashes between the two regions (FD-20). *Handling:* a new epoch resumes from the record. Per-region release ids are idempotent.
- **Gaps:**
  - X1e-G-3: what is published during the soak.
  - X1e-G-4: A cannot bind after cutover.
  - X1e-G-5: A is demoted while the EU serves it.
  - X1e-G-2: the EU's 2-replica swap.
  - X1e-G-18: "a tenant sees one region".

### W12 — KE entity vectors (cross-stack; aligned with W9 and W11)

- **Component (owner):** F5 (`33_F5` §7.7, D5, D11).
  - A definition change mints a new D, and the KE version becomes `K = (ts, D)`.
  - It runs blue/green by replica, and the region's routing pointer moves by fenced CAS.
  - "A web-stack encoder migration and the KE's D+1 switch are coordinated through M in the read set. The KE serves both generations until the web release no longer binds the old one."
  - `28_E5` D3 instead says the backend "dual-maintains A and B entity vectors and selects by the read set's M".
- **Contracts:** CT-202 `KEQuery` binds K. CT-065/CT-066 carry `(ts, D)` (the CF-114 change request). CT-207 (FC-4(d)) carries vector artifact keys, so the web stack never re-embeds entities.
- **Numbers:**
  - Entity vectors cost ≈ 2.1k GPU-h (3×10⁹ entities × 512 tokens, an E5 assumption).
  - The temporary fourth KE replica is +12 nodes, ≈ $111k/month, ≈ $11k per three days.
  - **Q-39(d):** product entities (≈ 1.27×10⁹, ≈ 42% of entities) are outside the hot set and are served from a warm tier.
- **Invariants:** INV-11 (a plan never mixes D values), INV-12.
- **Most likely failure:** a query vector of generation g+1 reaches a projection still at D_g (F5-F11). *Handling:* the type check routes it to the blue/green replica holding g+1, or reports `generator_skipped`.
- **Gaps:** CF-096, OQ-159 and CF-114 are registered. X1e-G-15 is new: the timeline slot and the warm tier.

### W13 — Baking and rollback (t = 125–197 h)

- **Component (owner):** E5 (`28_E5` D4), K1 online measurement (`52_K1` D11), K2 burn alerts.
- **Contracts:**
  - CT-348 online aggregates are monitors and rollback triggers, never gates.
  - A rollback is a forward structural release that re-pairs A's views with M_A (INV-12):
    - T0/T1 in minutes, reloading segments at ≈ 2–6 min per T0 shard (`39_G5` §6.6);
    - T2 dips: ≈ 1.05% of T2 per elapsed day lacks the A vector. A deletion overlay hides those documents (an optional view lacks the document; it never holds a stale version), and a `repair`-class catch-up re-embeds them at ≈ 1.7k GPU-h per elapsed day.
- **Numbers:**
  - The bake is ≈ $49k: T0 + T1 dual-write, 58–59% of the dual-write line, for 72 h at list.
  - Rollback after contract costs 3.8k / 10.5k / 21.3k / 36.9k / 67.7k GPU-h at 1 / 3 / 7 / 14 / 30 days.
- **Invariants:**
  - INV-12.
  - INV-11: per-document agreement holds through the T2 dip.
  - INV-65.
  - INV-4: a rollback carries the current deletion overlays.
  - INV-69: if B is rolled back for a defect, its artifacts are `revoked` (CF-093).
- **Most likely failure:** B regresses online on day 2 (FD-4). *Handling:* a rollback inside the bake. If the regression is found on day 10 (FD-5), the fix is a forward migration to A: ≈ 28k GPU-h (≈ $0.19M), ≈ 14 h on a block or ≈ 6 days on lending.
- **Gaps:**
  - X1e-G-4: A must stay bindable through the bake.
  - X1e-G-13: M_A may be retired from rotation too early.
  - Registered: OQ-155 (the bake window, stated three ways).

### W14 — Contracting and retirement (t = 197 h → +7 days → +30 days)

- **Component (owner):** E5's contract step (`28_E5` D3, D7), E1 GC by roots (CT-132; ≥ 48 h safety delay, `24_E1` D9 as summarised in `Y5` §4.2), and E3's archive deployment (`26_E3` D3).
- **Contracts and steps:**
  1. A's write path stops, and CT-134 moves A to `retired`.
  2. A's read path (query encoder, segments in the segment store) stays servable for the 7-day pin horizon through the archive deployment (INV-59; REQ-E5-10).
  3. A's fp16 rows are kept 30 days **as content**, inside purge reach, then collected by retention.
  4. CT-165 records the schema version.
  5. The record reaches `done` only with zero residue.
- **Numbers:** a space's fp16 rows are 217 TB ≈ $4.6k/month; pins cost ≈ $4–6k/month per region (`39_G5` D7).
- **Invariants:** INV-66, INV-68, INV-5 (lineage while servable).
- **Most likely failure:** a purge misses A's retired fp16 rows (FD-11). *Handling:* the removal closure lists every generation.
- **Gaps:** X1e-G-14 (eval frames outlive the 7-day archive).

### W15 — Removal across the migration (cross-check at any t)

- **Path:** an erasure accepted at t = 50 h.
  1. The CT-071 deny epoch advances, with RM1 p99 ≤ 15 min.
  2. A's and B's vector candidates are suppressed before top-k (`36_G2` D12; `37_G3` D10).
  3. B's backfill skips suppressed keys (FD-18).
  4. The closure (CT-160) covers both generations, inactive candidates, carried-forward rows, A's retained fp16 rows, segments of every lineage and region, and derived query-cache entries (`28_E5` D10, D13).
  5. Receipts come per class and region (CT-162). The PurgeLog (CT-163) is replayed before any restore serves.
  6. RM2 is ≤ 30 days, with D_force = 20 days.
- **Invariants:** INV-4, INV-67, INV-68.
- **Most likely failure:** a backfill planned from a C0 taken before the removal schedules the removed row. *Handling:* the planner's deny-set filter skips it (FD-18).
- **Gaps:** none new. The closure already names every generation.

---

## 3. Sequence diagram

```mermaid
sequenceDiagram
    autonumber
    participant OPS as "Operator and K4 approval"
    participant CTL as "E5 migration controller"
    participant REG as "E2 registry, planner, commit authority"
    participant GPU as "E3 write pool, block, lending"
    participant K1 as "K1 gate runner"
    participant G5 as "G5 coordinator and builders"
    participant HOME as "Home replicas T0 T1 T2"
    participant EU as "EU replicas"
    participant RD as "H1 H2 H3 read path"
    participant KE as "F5 KE replicas"

    Note over CTL: proposed (t = minus weeks)
    CTL->>REG: shadow on 1e5 rows per tier and slice, impact plan CT-139
    REG-->>CTL: GPU-h, dollars, wall time, dual-write overhead
    CTL->>K1: EvaluationRequest CT-344, class M, closed-corpus frame
    K1-->>CTL: gate record CT-345, rho at least 0.97 per slice
    CTL->>OPS: approval above 150k dollars (K4 D9)
    OPS-->>CTL: reservation, 2048-GPU block booked up to 8 weeks ahead
    Note over CTL: expanding (t = 0), CAS on state_version and epoch with op_id
    CTL->>REG: building = g_B in CT-134
    CTL->>GPU: certificates CT-308 per runtime, pool and region
    REG->>GPU: dual-write work CT-135 on CT-151, class dual-write
    Note over REG: C0 recorded (CT-130 cut)
    REG->>GPU: codebook sample, then T0 backfill (class backfill)
    GPU-->>REG: candidate files CT-136 keyed by stable row id
    REG->>G5: completion ranges CT-138 for B views
    G5->>G5: shadow build of B segments CT-311 under codebook CT-310
    CTL->>K1: gate G-T0 (wall time unbudgeted, X1e-G-7)
    alt B loses on T0 slices
        CTL->>REG: abort, B stays inactive, block hours redirected
    end
    REG->>GPU: T1, gate G-T1, then T2 backfill, resumable by artifact_key
    Note over GPU: 88.5 h used of 96 h booked, drain on notice
    CTL->>K1: verifying, parity, full M-class suite, dark reads (X1e-G-9)
    GPU-->>CTL: readiness CT-145 servable and floor_met for M_B
    Note over REG,GPU: priority flip at T minus 1 h (X1e-G-5)
    CTL->>G5: structural release request with M_B
    G5->>HOME: manifest CT-066 n, P3 checks space and codebook closure
    HOME-->>G5: CT-075 reports, T0 T1 in place (X1e-G-1), T2 rolling (X1e-G-2)
    G5->>RD: serving directory CT-327, R_bind on h_min replicas
    RD->>RD: bind read set with M_B, one encode CT-307, CoarseProbe CT-313
    KE->>KE: D plus 1 replica serves requests bound to M_B (CF-096)
    Note over HOME,EU: 24 h soak, home on B, EU on A (X1e-G-3, X1e-G-4)
    G5->>EU: same structural release identity, segments via CT-154
    EU-->>G5: CT-075 reports, EU T2 rolling with 2 replicas (X1e-G-2)
    Note over CTL: baking 72 h, T0 and T1 keep A dual-maintained
    alt online regression inside the bake
        CTL->>G5: forward rollback release to A views and M_A
    end
    CTL->>REG: contracting, A retired, dual-write stops
    Note over CTL: A read path 7 days for pins, A fp16 30 days inside purge reach
```

---

## 4. Timeline and cost ledger

Worksheet-derived values lead, and K4's reconciled values sit beside them (the Q-41(c) convention).

| t (h) | State | GPU work | $ list (`28_E5` D3; `26_E3` D8) | $ at price-book rates (`55_K4` F4, D9) |
|---|---|---|---|---|
| −weeks | `proposed` | E2 shadow sample; closed-corpus bake-off | small | small |
| 0 | `expanding` → C0 | certificates; dual-write on | — | — |
| 0–0.5 | codebooks | ≥ 30 × K sample per tier; T2 fit ≈ 0.5 GPU-h | on the block | on the block |
| 0.5–4.0 | `backfilling` T0 | 7,110 GPU-h | | |
| 4.0–10.9 | `backfilling` T1 | 14,220 GPU-h | | |
| 10.9–89 | `backfilling` T2 | 159,979 GPU-h | block (96 h booked) **$1.35M** at $6.88/GPU-h | **$1.17M** at $5.97/GPU-h (F4); D9 also states $1.08M (X1e-G-17) |
| 0–101 | dual-write before cutover | 101 h × ≈ 170 GPUs ≈ 17.2k GPU-h | **$118k** | kept at list inside the ≈ $1.37M (X1e-G-6) |
| 89–101 | `verifying` | dark reads, parity, K1 suite | (in dual-write) | (in dual-write) |
| 101 | `cutting_over`, home | structural release; T2 rolling swap | — | — |
| 101–125 | soak | dual-write 24 h | **$28k** | list |
| 125 | `cutting_over`, EU | same release identity | — | — |
| 125–197 | `baking` | T0 + T1 dual-write 72 h (≈ 99 GPUs mean) | **$49k** | list |
| 197 | `contracting` | stop A; A's read path kept 7 d; fp16 kept 30 d | +217 TB ≈ $4.6k/month while both spaces live | — |
| **total** | | ≈ 181k GPU-h + ≈ 28k GPU-h of dual-write | **≈ $1.55M**, ≈ 8.2 days | **≈ $1.37M** (CF-092 resolved) |

**Sensitivities** (E5 arithmetic over the cited rates):
- **Block idling:** each hour the block idles while a gate runs costs ≈ 2,048 × $5.97 ≈ **$12.2k** at the block rate.
- **Verify window:** stretching it from 12 h to K1's 48 h adds ≈ 36 h × 170 GPUs ≈ 6.1k GPU-h of dual-write, ≈ **$42k** at list (X1e-G-7).
- **Block shortfall:** an 85% block expiry adds the dual-write tail at **$28k/day** until the ≈ 27k GPU-h residue finishes (FD-1).

---

## 5. Invariant trace

| INV | Where the walk upholds it | At risk (gap) |
|---|---|---|
| INV-2 (keyed derivation) | `artifact_key = H(space_id, input_digest)`; codebook and segment ids are pure (W3, W4, W7) | — |
| INV-3 (explicit publication, output-complete) | parity plus readiness before cutover (W8); a partial generation is never labelled complete | G-3 (publication during the soak) |
| INV-4 (removal dominates) | deny before top-k in both spaces; backfill skips suppressed keys; rollback carries current overlays (W13, W15) | — |
| INV-6 (budget ownership) | impact plan, reservation, 1.5× pause, usage records (W1, W6) | G-6 (dual-write has no owning pool) |
| INV-8 (fail loud) | residue metric, refusal codes, `generator_skipped`, RRF fallback logged (W8, W10) | G-12 (a silent quality step at cutover) |
| INV-10 (region confinement) | per-region cutover; tokens, caches and certificates region-bound (W10, W11) | G-18 (wording) |
| INV-11 (one read set; per-document agreement) | M in the read set; one encode; T0 update hold (W3, W10) | G-2, G-3, G-10 |
| INV-12 (fenced, forward-only) | CAS on the controller, registry and register; rollback is forward (W1, W9, W13) | G-4 (A retired too early) |
| INV-59 (bound model sets served in region) | CT-145 gates P3; archive deployment for pins (W8, W14) | G-13, G-14 |
| INV-65 (serving completeness during change) | A fully served until parity; abort is forward (W5, W6) | G-1, G-2 |
| INV-66 (two live versions) | the view-family lock; a third space waits (W1) | — |
| INV-154 / INV-155 (space and codebook closure) | the manifest checker; `CODEBOOK_MISMATCH` (W9) | — |
| INV-161 (residency precedes activation) | P6 staging and self-test (W9) | G-1, G-3 (dual-view releases with region-specific residency) |
| INV-164 (bounded residency window) | the hot window (W9) | G-2 (swapped T2 replicas cannot serve A releases) |
| INV-173 / INV-K1-e (no tenant text in eval data without opt-in) | dark reads keep aggregates only | G-9 (eligibility differs from K1's shadow rule) |

---

## 6. Gap log

### 6.1 New items

Kinds: gap (no note specifies the hop), contradiction (two notes disagree), ambiguity (a note admits two readings). Owners are proposed rows. X2 rules.

| Id | Kind | Severity | Title and detail | Refs | Proposed owner |
|---|---|---|---|---|---|
| **X1e-G-1** | contradiction | **blocker** | **The T0 in-place switch does not fit.** A space change replaces T0's RAM-resident int8 rescoring vectors (4,096 B/doc) as well as its codes (544 B/doc). B's T0 views are 4,640 of 7,726 B/doc ≈ 60% of node RAM (≈ 0.66 TB of a ≈ 1.1 TB shard). That is above G5's ≈ 15% in-place threshold and the 30% headroom. `28_E5` D3 ("T0/T1 swap in place, codes 6.6%") and `39_G5` §6.6 ("544 B of 7,726 B (7%) … fits") count codes only. CF-090 resolved T2 only. Under REQ-G5-22, T0 needs a temporary replica group or a per-replica swap (which then meets X1e-G-2), and `13_B2` §4.7 books no NVMe for T0. The cost and the T0/T1 "rollback in minutes" claim (`28_E5` D4) must be re-derived. T1 (≈ 11%, int8 on NVMe) and T2 staging on NVMe (≈ 3.7 TB per shard beside ≈ 6.5 of ≈ 30 TB used) do fit | `13_B2` §4.7; `36_G2` D5, §6.8 step 5; `37_G3` D11; `39_G5` §6.6, D11, REQ-G5-22; `28_E5` §0, D3, D4; CF-090 | G5 (headroom rule), with E5 (runbook); X2 |
| **X1e-G-2** | gap | major | **The T2 per-replica rolling swap breaks h_min and the hot window.** With 3 primary replicas and h_min = 2, swapping the second replica leaves 1 replica on A and 1 on B, so no space has `R_bind` on 2 in-sync replicas. Serving falls below the N = 2 CPU floor, or to G5 D6's unspecified `degraded` binding with h = 1 and no hedge. In the EU (2 replicas) this happens from the first swap. Swapped replicas drop A ("no dual residency"), so for 15 min after cutover they cannot serve A-bound requests, their hedges or their retries, against INV-164. None of E5, G5 or H2 states the binding rule for the transition. The only mechanism that keeps capacity, binding some requests to n−1 and others to n, is OQ-161, which is open | `28_E5` D3, REQ-E5-08; `39_G5` D6, D7, INV-164; `41_H2` DD3; `assumptions.csv` `min_replicas_*`; `13_B2` §4.7 (CPU needs 2); CF-205, OQ-389, OQ-161 | G5 (X2, via OQ-389) |
| **X1e-G-3** | gap | major | **Publication while regions serve different spaces is unspecified.** For the 24 h soak, home serves B and the EU serves A. But G5 publishes one region-independent release lineage (D8, INV-162), rejects two concurrent lineages (D11 (d)), and the EU cuts over "by the same release identity" (`28_E5` D3). No note says whether: (i) releases n+k carry both spaces' vector views, with M chosen per region (`39_G5` §3 hints "+ second generation during a migration"; `25_E2` D5 "G5 can carry both during cutover"); (ii) the EU freezes on n−1 for 24 h, breaking EU L1i; or (iii) a second lineage runs. Option (i) conflicts with INV-161, because home T2 replicas no longer hold A's segments. The same question covers the T0/T1 bake's A lineage and the shadow lineage that catches up B from the first T0 batch (W7) | `28_E5` D3, D4; `39_G5` §3, D8, D11, INV-161, INV-162; `25_E2` D5; CT-066, CT-144, CT-065; OQ-161 | G5, with E5 |
| **X1e-G-4** | contradiction | major | **E2's register retires A at cutover, so A cannot be dual-maintained.** CT-134 holds `{serving, building?}`. At `building → serving` the old generation becomes `retired`, and binding condition (a) requires a desired generation. So A's outputs after home cutover cannot bind. Yet `28_E5` keeps A serving in the EU for 24 h and dual-maintained in T0/T1 for 72 h, and `28_E5` FD-3 itself says late A vectors after cutover are "stored, never bound". The register is per column, so it cannot say "A desired for T0/T1 rows only" or "serving per region" | `25_E2` D5; CT-134; `28_E5` D3, D4, FD-3, REQ-E5-09 | E2 (X2) |
| **X1e-G-5** | contradiction | major | **The priority flip demotes a generation that still serves.** At ≈ T − 1 h, B takes the fresh class and A drops to `dual-write` (`28_E5` D3). But A still serves both regions until 101 h, and the EU until 125 h. The write pool is home-only (`26_E3` D1, D11), so the EU's T0 vector view, required for updates up to 30 min (`39_G5` D3), runs at `dual-write` priority for ≈ 25 h. A GPU backlog then holds and dips EU T0 updates that steady state would protect. A single global class order cannot express "serving somewhere". `36_G2` §6.8 step 2 uses a third order ("fresh A ≥ fresh B > backfill B") | `28_E5` D3; `26_E3` D1, D6, D11; `39_G5` D3; `36_G2` §6.8; Y5 §9.3 X-4, X-5; CF-089 | E5, with E3 |
| **X1e-G-6** | gap | major | **No pool runs dual-write.** Dual-write needs ≈ 170 GPUs on average and ≈ 221 at the 1.3 peak factor; in the bake T0 + T1 need ≈ 99. None of the pools provides them:<br>• fresh classes hold reserved shares (`26_E3` D6);<br>• lent GPUs never run `dual-write` (D7);<br>• troughs average ≈ 83 GPUs and already serve the standing deferrable queue;<br>• the block is consumed by the backfill (2,048 × 88.5 h ≈ 181k GPU-h) and ends at 96 h of a 197 h lifecycle.<br>E3 and E5 price dual-write at on-demand list ($28.1k/day), which REQ-K4-18 forbids for migration capacity. `27_E4` says the write pool "is shared with dual-write", against E3's reserved shares | `26_E3` D6, D7, D8; `27_E4` (write-pool line); `28_E5` §0, D3; `55_K4` D2, REQ-K4-18; REQ-E3-22 | E3, with K4 |
| **X1e-G-7** | contradiction | major | **The timeline does not budget gate time.** `28_E5` D3 starts the T1 backfill at 4.0 h, the moment T0 ends, so G-T0 gets 0 h (and G-T1 likewise). Verifying gets 12 h. K1's M class needs the full slice suite on open and closed frames with human-labelled diffs on every gated slice, typically ≤ 48 h, and label hours are K1's binding constraint (`52_K1` D2, D15). Either the block idles (≈ $12.2k/h) or the backfill proceeds speculatively, which erodes the ≈ $1.1M abort option. A 48 h verify adds ≈ $42k of dual-write. CF-188 (judge vs human labels for M-class) sets how long the gate takes | `28_E5` D3, REQ-E5-06, REQ-E5-07; `52_K1` D2, D7, D15; CT-344, CT-345; CF-188 | E5, with K1 |
| **X1e-G-8** | gap | major | **There is no frame for an A-vs-B paired replay.** K1's open frames are monthly retained releases in space A, mounted on the pin pool (`52_K1` D3). A paired gate needs B vectors for the frame's own document versions, which the C0 backfill does not produce. Over 30 days, ≈ 100% of T0, ≈ 67% of T1 and ≈ 15% of T2 documents change: 1 − (1 − r)³⁰ at r = 0.25, 0.036 and 0.0056 per day. Embedding those versions would cost ≈ 41k GPU-h (E5). The alternatives are a fresh open frame registered at C0 (labels re-judged for changed documents) or closed-corpus-only staged gates. No note chooses, so "A vs B at equal depth" (`28_E5` D3) is undefined | `52_K1` D3; CT-342; `28_E5` §0, D3; CF-190 | K1 |
| **X1e-G-9** | contradiction | major | **Dark-read eligibility and serving path disagree.** `28_E5` D3 and REQ-E5-27 run dark reads on ≤ 1% of **non-ZDR** executions, ≈ 104 executions/s at peak. `52_K1` D11 and REQ-K1-29 allow shadow execution only on **opted-in** traffic, at 0.1%, and Q-41(f) keeps opt-in eval logs as the working default (OQ-071). Also: E5 routes dark reads through the pin pool (CT-331), which serves registered pinned releases with no latency guarantee and is sized for pins, while `39_G5` §6.6 runs gates against staged copies on replicas. A staged, unpublished structural release is not a pin | `28_E5` D3, REQ-E5-27; `52_K1` D11, INV-K1-e (INV-173), REQ-K1-29; `39_G5` §6.6, D7; CT-331; Q-41(f); OQ-071 | K1, with K3 and G5 |
| **X1e-G-10** | contradiction | major | **H1 still plans tier-mixed, two-encode migrations.** `40_H1` D3, DD-2, REQ-H1-05, REQ-H1-20 and DI-317 let R carry "T0 views on model A and T1/T2 views on model B, or both generations of a tier", with two encodes per execution (≈ 4 encoder GPUs). `36_G2` D10 (c) and `28_E5` D2 and D3 (d) reject tier-staged switches and mixed generations in a read set (REQ-E5-04), because scores become incomparable and lite's 12 ms slack cannot absorb a second encode. Not registered (checked against the full CF list) | `40_H1` Verdict 3, D3, DD-2, REQ-H1-05, REQ-H1-20; DI-317; `36_G2` D2, D10; `28_E5` D2, D3, REQ-E5-04; Y8 §7 drill 2 | H1 (X2) |
| **X1e-G-11** | contradiction | major | **The rollout domain contradicts K2.** `53_K2` D6 and REQ-K2-16 require every change type, models included, to roll out one failure domain at a time with bake and an automatic halt at 6× burn. The embedding switch is atomic per region: all replica groups (one per failure domain, `39_G5` D6) bind B together through H2. INV-11 forbids mixing within a request, not across requests, so per-domain or per-fraction binding is possible but is OQ-161 (open; default whole-region) | `53_K2` D6, REQ-K2-16; `28_E5` D3, REQ-E5-04; `36_G2` D10; `39_G5` D6; OQ-161 | K2, with E5 (X2) |
| **X1e-G-12** | gap | minor | **B's router and fusion artifacts are missing from the runbook.** H1 needs B exemplar vectors and recalibrated kNN scalars (temperature, τ_abs, τ_u) in the `RouterRelease` (CT-218, part of M). At C1, H3 needs α fitted for `(space_id_B, scoring version)` (CT-228). Each needs a P-class gate before the cutover release. `28_E5` D3 pairs only views and `QueryEncoderConfig`. Without them, H1 abstains to the generic baseline and H3 falls back to RRF at cutover, a quality step the M gate did not measure unless its candidate bundle (CT-344) included them | `40_H1` D3, D4, D11; `42_H3` D3, REQ-H3-22; CT-218, CT-228, CT-144, CT-344; `28_E5` D3 | E5 (runbook), with H1 and H3 |
| **X1e-G-13** | gap | minor | **M_A may leave rotation before the bake ends.** E3 lets a model set leave in-rotation capacity once the newest manifest naming it is older than the hot window plus 30 min (`26_E3` D3). A minutes-scale rollback during the 72 h bake (`28_E5` D4) needs M_A at `floor_met` in every region, or P3 refuses the rollback release until warm-up finishes | `26_E3` D3; CT-145; `28_E5` D4, REQ-E5-09 | E3 |
| **X1e-G-14** | gap | minor | **Eval frames outlive the 7-day archive.** INV-59's archive deployment covers 7-day pins, and E5 keeps A's read path for 7 days. K1 open frames last 30–60 days (CF-190, proposed) and frozen eval cuts are rooted in a pre-cutover release, so later gates replaying them need M_A's encoder, A's codebooks and segments after the 7-day horizon. E5 D4 roots only A's fp16 rows under frozen cuts | `26_E3` D3; `28_E5` D4, REQ-E5-10; `52_K1` D3; CF-190 | E3, with K1 |
| **X1e-G-15** | gap | minor | **The KE switch has no timeline slot, and the warm tier has no dual-generation rule.** E5 D3's timeline has no slot for the KE's D+1 build (≈ 2.1k GPU-h, an E5 assumption) or for its blue/green replica's readiness before home cutover. It also does not say how long the fourth replica stays: soak plus bake ≈ 96 h, ≈ $15k at F5's rate. Q-39(d) moves product entities (≈ 1.27×10⁹) to a warm tier that no note specifies, including its behaviour across D (the dual-generation question). The F5 vs E5 mechanism itself is registered (CF-096, OQ-159, CF-114) | `28_E5` D3; `33_F5` §7.7, D11; Q-39(d); CF-096, OQ-159, CF-114, OQ-211 | F5 |
| **X1e-G-16** | contradiction | minor | **G2's backfill sizing is stale.** `36_G2` D10 and §6.8 step 3 size the backfill at ≈ 1,080 GPUs for ≤ 7 days (plus 45 h on 4,000), echoed in `Y7` §6.5. `26_E3` D8 and `28_E5` D3 plan a 2,048-GPU, 4-day block. CF-083 settled 4,000 as lens-only, but not G2's figure | `36_G2` §6.8, D10; `26_E3` D8; `28_E5` D3; `Y7` §6.5; CF-083 | G2 (text alignment at X2) |
| **X1e-G-17** | ambiguity | minor | **K4 states the block cost two ways.** `55_K4` F4 gives $1.17M (96 h booked × 2,048 × $5.97), and D9 gives "$1.08M on capacity blocks" (181k GPU-h used × $5.97). The ≈ $1.37M lifecycle uses the booked figure. Headline figures need one convention | `55_K4` F4, D9; CF-092; `Y11` (re-embed row) | K4 |
| **X1e-G-18** | ambiguity | minor | **"A tenant sees one region" holds only for region-pinned tenants.** `28_E5` D1 justifies split regions during the soak with "a tenant sees one region (INV-10)". That is true for region-pinned tenants. An unpinned tenant served by either region, for example after a failover, can see both spaces on successive requests. Each request is still valid (INV-11), and REQ-B1-13 determinism is scoped "within one release and model set". The justification should cite those, and the spec should decide whether the soak is disclosed | `28_E5` D1; INV-10, INV-11; `11_B1` REQ-B1-13; `50_J1` (team `homeRegion`) | E5, with B1 |
| **X1e-G-19** | gap | minor | **Find Similar's `score` changes scale at the switch.** Find Similar's client-visible `score` is the calibrated stage-C cosine (`42_H3` D10; REQ-B1-42; `43_H4`: "the only client-visible score"), and its distribution changes when M switches from A to B. No note says whether clients are told, or whether scores are comparable across model sets. Find Similar is C1 and deprecated, so the stakes are low | `42_H3` D10, REQ-H3-20; `11_B1` REQ-B1-42, REQ-B1-13; `43_H4` §6.3/D-row | B1, with H3 |

### 6.2 Items already registered or ruled (cited, not re-logged)

| Id | What the walk met | Status | Effect on this walk |
|---|---|---|---|
| CF-090 | T2 codes ≈ 55% of node RAM; per-replica rolling swap instead of G5's headroom check | resolved (G5/X2 to confirm) | the walk confirms T2 staging fits on NVMe. X1e-G-1 shows the same omission for T0's int8, and X1e-G-2 the binding hole |
| CF-205 / OQ-389 | T2 per-replica rolling swap vs `36_G2` D10's atomic per-region switch | open (X2) | X1e-G-2 extends it: the transition violates h_min and INV-164 |
| CF-092 | E3 ≈ $1.46M vs E5 ≈ $1.55M lifecycle | resolved by `55_K4` F4, D9 (≈ $1.37M) | applied in §4; X1e-G-17 notes the two block figures |
| CF-083 | 4,000 GPUs as a plan vs the 2,048 reservable ceiling | resolved (lens only) | X1e-G-16 extends it to G2's 1,080-GPU sizing |
| OQ-155 | bake window and tiers | open (operator, K4, K1) | the walk finds three positions: ≥ 30-day rollback with A's segments on NVMe (`36_G2` D10 step 6; `39_G5` §6.6 "a dual-written encoder generation during G2's ≥ 30-day window"), 72 h on T0 + T1 (`28_E5` D4, which rejects 30 days at $842k), and a 24 h post-activation bake (`52_K1` D11 (5)). One ruling should align all three texts |
| OQ-161 | per-request canary binding for structural releases | open (X2, H2, G5; default whole-region) | it is the mechanism behind any fix for X1e-G-2, X1e-G-3 and X1e-G-11 |
| CF-096, OQ-159, CF-114 | entity vectors across a space switch; `K = (ts, D)`; blue/green by replica vs dual-maintain | open (X2 to confirm F5's proposal) | applied in W12; X1e-G-15 adds the timeline and the warm tier |
| CF-093 | E2's rollback has no `revoked` state | open (E2/X2) | applies if B is rolled back for a defect (INV-69) |
| CF-188 | LLM-judge labels vs human-labelled diffs for M-class gates | open | sets the human-label load behind X1e-G-7 |
| CF-190 | pins ≤ 7 days vs eval frames of 30–60 days | proposed | context for X1e-G-8 and X1e-G-14 |
| CF-089; Y5 §9.3 X-5 | the required T0 vector view puts GPU backlogs on the L1i path | open | X1e-G-5 is the migration-time instance |
| Y5 §9.3 X-4 | priority-class vocabularies differ; where `dual-write` sits | proposed X2 item | X1e-G-5 adds a third order (`36_G2` §6.8) and the per-region serving case |
| CF-165; Y7 §9.3 X-2, X-15 | carry-forward vs INV-11; the vector view key under carry | open | no new issue: B's backfill embeds the indexed observation's text, so B starts with no carries |
| OQ-322 | migration budget and cadence | open (operator) | `36_G2` says ≤ 2 per year (≈ $1.25M each) and `28_E5` D5 says "about one per month is practical". These are a budget and a capacity ceiling, not a contradiction; the operator rules |
| OQ-136 | impact-plan approval thresholds | answered by `55_K4` D9 | applied in W1: operator approval above $150k |
| OQ-143 | reservation posture and block pricing | price half answered (`55_K4` F4); posture is OQ-380 | applied in §4 |
| OQ-325 | certificate thresholds | open; method in `52_K1` D9 | applied as PROPOSED in W2 |
| OQ-326 | is fitting IVF centroids training under HD-9? | open; default allowed | applied in W4 |
| CF-141 | `first_visible_release` has no producer (Monitors) | open | not on this walk's path: a space switch creates no new observation, so Monitors windowed on release stamps see no false "new" items. Their fallback (`48_I3` D12) is unaffected |
| Q-38 (C2, C5, B13, B15) | frame rulings | ruled | applied throughout |
| Q-39(c) | T2 recall floor 0.90 under K1 slice gates | ruled | applied at W7 for B's T2 view |
| Q-39(d) | product entities out of the KE hot set | ruled | applied at W12 (X1e-G-15) |
| Q-41(c), Q-41(f) | worksheet-first numbers; opt-in eval logs as a working default | ruled (working defaults) | applied in §4 and X1e-G-9 |
| HD-9, Q-30, Q-31 | off-the-shelf only; self-hosted; tracked quality gap | ruled | no adapters or compatible training (W0, W10) |
| Q-39(a), Q-39(b) | robots precedence; leaked keys | ruled | not touched by this walk |

---

## Open questions

1. **X2 ruling on the cutover mechanism (X1e-G-1, G-2, G-3, G-11).** The four items are one decision. *Hedge, the most defensible assumption until X2 rules:*
   - releases from cutover to contract carry both generations' vector views per tier, with M chosen per region (option (i) of X1e-G-3);
   - T0 stages B on a temporary T0-only replica group (REQ-G5-22's existing fallback);
   - T2 swaps per replica under an explicit transition rule, either per-request binding by replica generation (OQ-161) or a declared `degraded` window with a K2 alarm;
   - INV-161 is read per region and per bindable view.

   This keeps "no mixed space inside one request" (INV-11, REQ-E5-04) intact.
2. **What the register means after cutover (X1e-G-4).** *Hedge:* CT-134 gains a `retiring` or `baking` slot with a tier predicate (`25_E2` D2 predicates → `NOT_REQUIRED`). It stays inside the two-live-versions rule (INV-66), because B has left `building`.
3. **Per-region serving priority (X1e-G-5).** *Hedge:* a generation keeps fresh-class priority until its last regional cutover. The flip moves to the EU cutover, and B's dual-write before then stays at `dual-write`.
4. **The dual-write capacity source (X1e-G-6).** *Hedge:* book the block for the backfill plus the dual-write while the block runs, by extending the booking. After the block, a committed write-pool increment covers the soak and bake, and REQ-E3-22's capacity plan names it.
5. **Gate time and frames (X1e-G-7, G-8).** *Hedge:* register a fresh open frame at C0 and run G-T0/G-T1 on closed-corpus frames plus a C0-frame T0/T1 subset with judge labels. The full human-labelled M gate goes in a ≤ 48 h verify window, and the block is sized to end with the T2 backfill.
6. **Dark reads (X1e-G-9).** *Hedge:* follow K1 (opted-in traffic only) until K1 and K3 amend REQ-K1-29, and serve dark reads from staged replicas, not the pin pool.
7. **No §Q candidate is raised.** Every item has a technical owner. OQ-155 (bake) and OQ-322 (cadence) are already operator questions.

## Spec requirements emitted

1. **REQ-X1e-01 (MUST)** The structural-release headroom check (REQ-G5-22) counts every space-dependent byte of a vector view per tier: codes, rescoring vectors and passage vectors. *Acceptance:* the T0 encoder-switch plan selects a non-in-place strategy at 4,640 of 7,726 B/doc.
2. **REQ-X1e-02 (MUST)** Every switch strategy that removes the old generation from a replica states the binding rule for the transition: h_min per generation, hot-window servability (INV-164) and hedge targets. Otherwise it declares and alarms a `degraded` window. *Acceptance:* 3-replica and 2-replica rolling-swap drills never bind below h_min undisclosed.
3. **REQ-X1e-03 (MUST)** CT-066 specifies how a release carries two generations of a vector view while regions bind different model sets (soak, bake, rollback set), including residency per region and per bindable view. *Acceptance:* a soak fixture in which home binds M_B, the EU binds M_A, data releases continue every Δ, and no replica activates a release whose bindable views are not resident.
4. **REQ-X1e-04 (MUST)** CT-134 expresses a post-cutover, dual-maintained old generation, scoped by tier, whose outputs pass the binding condition until the bake closes. *Acceptance:* a bake fixture binds A's T0 vectors after cutover and rejects A's T2 vectors after the EU cutover.
5. **REQ-X1e-05 (MUST)** A generation that serves any region keeps fresh-class write priority until its last regional cutover. *Acceptance:* a GPU-backlog drill during the soak keeps EU T0 update holds within steady-state bounds.
6. **REQ-X1e-06 (MUST)** The impact plan's capacity plan (REQ-E3-22) names the pool and price-book rate for dual-write in every hour from C0 to contract (REQ-K4-18). *Acceptance:* the impact-plan schema check rejects a plan with an unowned dual-write interval.
7. **REQ-X1e-07 (MUST)** The migration timeline budgets K1 gate wall time, including human-labelled diffs, for each staged gate and for `verifying`. The capacity booking either covers those hours or records an explicit idle or speculative policy. *Acceptance:* a runbook rehearsal records gate wall times against the plan.
8. **REQ-X1e-08 (MUST)** K1 names the frame used for space-change gates and its cost. *Acceptance:* each gate record (CT-345) lists frames with their `space_id`s, and the staged gates compare A and B over the same document versions.
9. **REQ-X1e-09 (MUST)** Dark reads and shadow execution follow one eligibility rule and one serving path. *Acceptance:* the eligibility lint finds no dark read on traffic that K1's shadow rule excludes.
10. **REQ-X1e-10 (MUST)** No retrieval execution encodes the query in two spaces for one response. Dark reads run outside the response path (amends REQ-H1-05, REQ-H1-20 and DI-317). *Acceptance:* a plan audit across a migration window finds one encode per execution.
11. **REQ-X1e-11 (SHOULD)** M_B's `RouterRelease` (B exemplars, recalibrated scalars) and, at C1, B's `FusionPolicy` α each carry a P-class gate record before the cutover release. *Acceptance:* the manifest checker refuses M_B without them, or records the declared fallback.
12. **REQ-X1e-12 (MUST)** A model set named by a rollback target inside an open bake stays `servable ∧ floor_met` in every region until the bake closes. *Acceptance:* a rollback drill at hour 70 of the bake activates without warm-up.
13. **REQ-X1e-13 (SHOULD)** Model-set switches reconcile REQ-K2-16 (failure-domain staging) with INV-11, for example by binding a per-request fraction under OQ-161. *Acceptance:* a staged-switch fixture halts at the first domain on an injected 6× burn.

## Register deltas

- **Sources:** none new. The inputs are repository notes and registers only.
- **Claims:**
  - CL-X1e-1 · a space change replaces T0's RAM-resident rescoring vectors; B's T0 views are ≈ 60% of T0 node RAM · E5 · indexing/publication · 2026-11-30 · derived from `13_B2` §4.7.
  - CL-X1e-2 · a T2 per-replica rolling swap with 3 (2) replicas and h_min = 2 passes a state with no space bindable on h_min replicas · E5 · serving · derived from `39_G5` D6 and `assumptions.csv`.
  - CL-X1e-3 · a month-old open frame differs from C0 in ≈ 100% / 67% / 15% of T0 / T1 / T2 document versions · E5 · evaluation · derived from `28_E5` §0.
- **Conflicts:** add X1e-G-1, G-4, G-5, G-7, G-9, G-10, G-11, G-16 as CF rows (between-note contradictions). Link X1e-G-2 to CF-205, X1e-G-15 to CF-096, and X1e-G-16 to CF-083.
- **Open questions:** add X1e-G-2, G-3, G-6, G-8, G-12, G-13, G-14, G-15, G-17, G-18, G-19 (gaps and ambiguities). Add X1e-G-11 and G-2 to OQ-161's reference list, and record the three rollback-horizon positions under OQ-155.
- **Invariants:**
  - INV-161: refine to "every segment of every view bindable in that region". It depends on X1e-G-3.
  - INV-164: state its interaction with structural releases. It depends on X1e-G-2.
  - INV-65: add "for every region's bound model set".
- **Contracts:**
  - CT-066: two generations per vector view with per-region M.
  - CT-134: a post-cutover dual-maintained slot.
  - CT-157: gate wall times and the frame id per gate.
  - CT-145: floor obligation during a bake.
  - CT-344: the candidate bundle includes the `RouterRelease` and `FusionPolicy` for the new space.
- **Risks:**
  - RK candidate: the cutover mechanism (X1e-G-1/2/3) re-prices the migration, because a T0 blue/green group or extra replicas are needed. Owner G5, K4.
- **Design inputs:**
  - DI candidate: a `dual_write_gpus_provisioned` worksheet row (≈ 221 at peak) with its pool.
  - DI candidate: a T0 rescoring-bytes term in the structural headroom check.
  - Retire DI-317's dual-encode factor if X1e-G-10 is ruled as proposed.
