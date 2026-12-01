# ADR-050: Suppression lifecycle at acquisition and per-surface usage preferences

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-C1-13, REQ-C2-09, REQ-X1d-04, REQ-K3-02, REQ-K3-16, REQ-K3-11; INV-4, INV-13, INV-181, INV-187 (INV-K3-g), INV-5
- **Spec:** Part IV (acquisition: C1 registry lifecycle, C2 scheduling, C3 usage preferences); Part IX (H5 hydration gate); Part X (I1, I2, I3 generative inputs); Part VII (F2 extraction gate); Part XII (K3 basis policy table and usage mapping)

## Context

**The frontier cannot let a suppressed URL back in.** C1 makes `suppressed` an absorbing state with monotone transitions (`15_C1` D9; INV-13). Two later notes contradict that:

- **C2 keeps a hygiene recheck for basis-`noindex` URLs**, so that a lifted noindex can be observed (`16_C2` D9; CF-054).
- **K3 and E5 lift a takedown by "lift, then re-fetch"** (`54_K3` D2/D3; `28_E5` D11). But `do_not_fetch` has no specified exit, and C2's `RecrawlRequest` (CT-086) has no lift reason. A page restored by a counter-notice is therefore never re-fetched (X1-G-14 = CF-215; X1d-G-10).

**The `ai-use=n` preference has no consumer.** C3 records AI-usage preferences per observation (CT-337) and maps them (`17_C3` D11):
- `search=n` becomes the suppression basis `usage_pref`;
- `ai-use=n` excludes the page from generative inputs but keeps it in Search.

`ai-use=n` is a **per-surface** exclusion. INV-4 and B3's suppression model cannot express it (Y3-X11). K3 widened the mapping to KE claim extraction and gave rules for Contents (`54_K3` D5; OQ-349). Yet no serving note reads it: a search of every note finds `ai-use` only in C3, K3, 58_X1 and the syntheses (58_X1 confirms this on OQ-349).

## Decision

### 1. C1 registry: sub-states of `suppressed` (CF-054)

`suppressed` stays absorbing **for discovery**: re-discovery never re-admits a URL (REQ-C1-13). It splits into two sub-states, keyed by the basis's lift rule in CT-363:

- **`suppressed(recheck, basis ∈ {noindex, usage_pref}, recheck_due)`** is for the bases an observation can lift.
  - C2 schedules a hygiene recheck at the tier's `T_max` (3 / 21 / 120 d PROPOSED, `16_C2` D9).
  - If a newer observation lacks the directive, the removal service lifts the suppression. It is a machine-basis lift, issued by the quorum leader by id (ADR-048).
  - The URL then returns to `fetched_ok`, and only the newer observation becomes servable (`14_B3` D11 §7).
- **`suppressed(do_not_fetch, basis ∈ {owner_request, legal_takedown, erasure, court_order, blocking policy classes})`** is never scheduled (REQ-C2-09).

### 2. The lift path (X1-G-14; CF-215)

- **The transition.** CT-078 gains `suppressed(do_not_fetch) → lifted → admitted`. A CT-071 record whose `state` becomes `lifted` drives it.
- **Ordering.** The transition is ordered by the deny epoch that carries the lift. A later add, at a higher epoch, re-suppresses the URL.
- **INV-13.** It stays monotone per key, with the epoch as the order.
- **The recrawl.** CT-086 gains the reason `suppression_lift`, with `deadline = t_lift + lift_refetch_deadline(basis)`.
  - `lift_refetch_deadline` is a new CT-363 column: owner_request 24 h; legal_takedown (counter-notice or withdrawal) 72 h; court_order per the order; policy per class. All values PROPOSED (E5).
  - The re-fetch passes the normal politeness, robots (Q-39(a)) and D3 admission gates.
- **No un-purge.** Purged bytes are re-acquired and re-derived through the normal path, never restored (`28_E5` D11).
- **Erasure.** It lifts only by administrative reversal (`54_K3` D2). Its do-not-resurrect keys (ADR-053) are dropped with the lift.
- **Companion invariant.** This adopts 58_X1 inv-x1d-c as INV-4's companion: "a lifted suppression restores reachability: its URL re-enters the frontier within the basis' lift deadline" (register delta; the coordinator numbers it).

### 3. Per-surface usage preferences (Y3-X11; OQ-349)

This ratifies `54_K3` D5's mapping. The mapping is a signed, K3-owned policy artefact, `usage_pref_mapping` (CT-368), read through CT-337. Preferences compose most-restrictively (INV-187 / INV-K3-g).

| Preference | Kind | Effect | Consumers that must enforce it |
|---|---|---|---|
| `search=n` | suppression, basis `usage_pref` (ADR-048 enum) | INV-4 on every read path. The crawler may still fetch if robots allows. It lifts by a newer observation or a mapping version | every `14_B3` D11 §3 enforcement point; D3 admission (ineligible) |
| `ai-use=n`; `Content-Signal ai-input=no`; an express machine-readable TDM reservation (all honoured as product policy, ADR-074) | **usage gate**, not a suppression | The page is never an input to a generative stage or to KE claim extraction. It stays in Search results with links, extractive highlights and snippets | **H5** (ContextPack segments for generative consumers, CT-242); **I1** (Answer inputs and citations); **I2** (research synthesis); **I3** (Websets enrichment and verification inputs); **Contents `summary`** (generative, so omitted for that result); **F2** (skips claim extraction for observations carrying the reservation, and retracts that lineage's claims on the first observation that carries it); D3 records it |
| `train-ai=n` | recorded only | none (HD-9: we train no models) | — |
| unknown | none | allowed | — |

- **Contents.** Index-served text follows the `search` category. A caller-named URL is treated as user-provided, but its text still passes the generative gate whenever it feeds our own Answer or Research (`54_K3` D5).
- **Where the gate runs.** The gate reads the observation's `UsagePreference` (CT-337 on CT-074 metadata), so the preference travels with the observation (INV-5).
  - A mapping change is a new artefact version, applied at serving and extraction time, with no re-crawl.
  - Nothing is disclosed per item (`14_B3` D11 §10). K2 counts exclusions by basis and surface.
- **Proposed invariant** (register delta; unnumbered): "a page whose usage preference reserves AI use is never an input to a generative stage or to KE claim extraction, on any path".

### 4. Evidence for machine bases (INV-181)

The evidence for a `usage_pref` or `noindex` suppression is the `obs_id` of the observation that carries the directive. A lift's evidence is the newer observation's `obs_id`, or the mapping version.

## Consequences

**Good:**
- The documented recovery from a fraudulent takedown runs end to end (X1d B8).
- A lifted noindex is eventually observed, within `T_max` + RM1.
- `ai-use=n` gets named enforcement points and a test (REQ-K3-16, the mapping-matrix test), so the K3 posture is no longer dead text.

**Bad:**
- C1's state machine gains two sub-states and one transition. These are a C1 and CT-078 amendment for Y13.
- Five serving and agentic consumers must read CT-337 at hydration or input assembly.
- F2 loses KE coverage on reserving sites. K1 measures the loss (`54_K3` §7.4).

**Dependencies:**
- ADR-048 (the `usage_pref` and `court_order` enum values);
- ADR-003 (robots precedence on the re-fetch);
- ADR-037 (hydration and excerpt policy) must place the gate before generative packing.

## Alternatives considered

- **Keep `suppressed` fully absorbing and lift by re-discovery.** Rejected: re-discovery never re-admits a suppressed URL (REQ-C1-13), so a lifted URL would never return.
- **Un-purge from backups on lift.** Rejected: `28_E5` D11 forbids it, and backups expire inside RM2.
- **Treat `ai-use=n` as a suppression.** Rejected: it over-removes, because it would drop the page from Search, which the vocabulary keeps separate (`17_C3` D11 (b)).
- **Ignore usage signals.** Rejected: they are machine-readable reservations (`17_C3` F7/F8; `54_K3` F7).
- **Gate only Answer.** Rejected: research synthesis, Websets enrichment, Contents summaries and KE extraction are the same "generative input" use.

## Revisit trigger

Reopen this decision if any of the following happens:
- The IETF usage vocabulary or `Content-Signal` changes its categories.
- The product decides to treat AI-use reservations as search exclusions (OQ-376, re-based by ADR-074; see ADR-053), which a mapping version implements.
- A lift-reachability drill misses its deadline.
- K1 measures KE coverage loss on reserving sites above the slice gates.

- **Amended by:** ADR-080 (item 9; Q-47(1)): item 3's `ai-use=n` row: a usage-reserved page never becomes a Websets item, because an item must be model-verified; the candidate is dropped as unverifiable and counted by K2.
