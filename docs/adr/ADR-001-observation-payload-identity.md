# ADR-001: Observation payload identity: the content head per representation (amends HLD v1 rule W1), the decoded-body digest, P-OBS as create-only pack plus head-digest equality, and payload caps

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** INV-1, INV-35, INV-51; REQ-B3-15; REQ-E1-01, REQ-E1-02, REQ-E1-03, REQ-E1-06, REQ-E1-11, REQ-E1-13; REQ-C5-05, REQ-C5-06; REQ-C4-10, REQ-C4-11; REQ-D1-13. Items: CF-061 (alias OQ-091), Y3-X1, CF-057, Y5-X8, Y5-X7, CF-059. Ratifies CF-049 (INV-1 text).
- **Spec:** Part III (consistency and freshness model, invariants, contracts map); Part VI (E1 corpus storage); Part IV (C4, C5 hand-off to the observation layer)

## Context

HLD v1 froze four statements about what an observation is and how its bytes are named. Later notes refined each one in a different place, and the frozen text no longer matches the notes that build against it.

1. **Which observation is the content head.** HLD v1 (`Y2` §7, "Heads") and `14_B3` D7 (P-HEAD) say the content head is "the newest admissible observation by `t_fetch`" (clock rule W1). `21_D1` §7.7 repeats that for render modes ("the content head (rule W1) picks the newest admissible one"). `19_C5` D2 shows that this rule lets tomorrow's static re-fetch of a script shell, which is newest but empty, displace yesterday's good render. That is a silent quality regression (INV-8). C5 proposes a policy-designated primary representation (CF-061, OQ-091). Y3-X1 notes that the frozen HLD text and `14_B3` D7 carry the same rule, so a D1 fix alone is not enough.
2. **What the digest covers.** `14_B3` D1 defines the content-body identity as `SHA-256(raw bytes)`. `24_E1` D2 records `SHA-256` of the **decoded** body in every pack record, and `18_C4` hands E1 decoded bodies (CF-057).
3. **What "put-if-absent" means.** HLD v1 hop W3 and `14_B3` D7 step 1 say "payload put-if-absent by digest". `24_E1` D2 and D4 realise it as create-only 64 MiB packs (no object is ever overwritten) plus per-representation digest equality against the head, with no global digest index (Y5 §9.3 X-8).
4. **Physical addresses.** HLD v1 §7 says "physical addresses are valid inside one version only". `24_E1` makes that INV-51, with the logical-key carriage rule (Y5 §9.3 X-7).

Two further facts bear on payload identity:
- `21_D1` OQ-D1-3 assumed a 50 MB PDF cap. `18_C4` §4 and REQ-C4-10 set 64 MiB of decoded bytes (CF-059).
- `24_E1` D2 says "a render produces a second record (`rendered_dom`) under the same `obs_id`". `19_C5` D2, D3, REQ-C5-05 and INV-35 make a render **its own observation** of `(url_key, profile{render_mode = rendered})`, with its own dedup key and `g`. Two observations cannot share one `obs_id` without breaking INV-1's one-to-one mapping from `obs_id` to bytes. This contradiction was not registered. It is ruled here because it is a payload-identity question.

INV-1's permitted-change text was left to X2 (CF-049, resolved by `24_E1` D5/D9; "X2 to ratify").

## Decision

**D1. Content head per representation (amends HLD v1 `Y2` §7 "Heads" and RM-C; `14_B3` D7 P-HEAD; `21_D1` §7.7).** The content head is chosen in two steps.
1. **Choose the primary representation** of the URL among its render modes (`static`, `rendered`), following `19_C5` D2. The primary is `rendered` when the host template's render policy (CT-100) is `always`, or when the newest static observation is `empty_suspected_client_rendered` and an admissible rendered observation younger than the URL's tier `T_max` exists. Otherwise it is `static`.
2. **Within the primary representation, apply W1:** the newest admissible observation by `t_fetch`.

Admissible means: not suppressed, not noindex, not a requester-only result, and, for a user-fetch observation, `shared_head = true` under ADR-002. A user-fetch observation competes inside its own render mode. The actor is not a separate head candidate set.

The **representation head** stays as `14_B3` D7 defines it: one per `(url_key, profile)`, advanced by CAS on generation, forward-only (INV-12). W1 stays the one sanctioned wall-clock order. This decision only names the set that W1 orders. `Y2` §7 should read: "content head: the newest admissible observation by `t_fetch` **within the policy-designated primary representation** (ADR-001)". RM-C reads "newest admissible stored copy of the primary representation". A `head_mode_flip` counter per template goes to K2 (`19_C5` D2).

Search hydration is unchanged. It reads the observation the bound release indexed (`14_B3` D7; REQ-B3-14), so a head flip never changes what a release shows.

**D2. One digest definition (amends `14_B3` D1 "Content body").** `digest = SHA-256 over the decoded body`: the entity body after every Content-Encoding and Transfer-Encoding is removed, before any charset transcoding or extraction. A rendered observation's digest is SHA-256 over its serialised flattened DOM record (`rendered_dom`, `19_C5` D9). Vendor and feed records use SHA-256 over their decoded record bytes (`24_E1` D2). The INV-1 re-verification sweep, CT-129's digest check (REQ-E1-02), pointer-observation equality (D3 below) and C2/C6 `live_changed` comparisons all use this one definition. C4 and C6 hand E1 decoded bodies plus the allow-listed headers (`18_C4` D8; `24_E1` D2).

**D3. P-OBS rewritten (amends HLD v1 hop W3 and `14_B3` D7 step 1; REQ-B3-15).** The observation commit is:
1. Write the payload as a record of a **create-only pack**. Every pack key is written once (`24_E1` D2), and a rewrite produces a new `pack_id`.
2. If the decoded-body digest **equals the representation head's digest**, write no payload record. Commit a **pointer observation** with `dedup_of = head obs_id` (`24_E1` D4; REQ-E1-06). A 304 commits a validation observation with `validation_of` = the head (`18_C4` D8; `16_C2` D9). Content addressing is scoped to the representation `(url_key, profile)`. There is no global `digest → payload` index at C0. It switches on when cross-URL exact duplicates exceed about 10% of payload bytes (`24_E1` D4).
3. Commit the observation metadata in **one shard group commit**. The table's version log is the outbox (`24_E1` D3).
4. Acknowledge the work item only after that commit.

HLD v2 hop W3 reads: "P-OBS: create-only pack record (or a pointer observation on head-digest equality), then metadata in one fenced shard commit whose version log is the outbox, then ack".

**D4. A render is its own observation (corrects `24_E1` D2 wording; confirms INV-35).** A render commits a separate observation with its own `obs_id`, dedup key `(url_key, profile{render_mode = rendered}, g)` and payload kind `rendered_dom`. It links to its base through `base_obs_id` (`19_C5` D3). Where render-direct also yields a static observation, that observation has the same `g` but a different profile, so it is a different observation. `24_E1` D2's "a second record under the same `obs_id`" becomes "a `rendered_dom` record under the rendered observation's own `obs_id`". History counts rendered observations as their own population (ADR-007).

**D5. INV-51 ratified** as the formal text of HLD v1's rule "physical addresses are valid inside one version only". A physical address (table, version, fragment, offset; or pack, offset) is never carried or resolved outside the version or pack generation that minted it, and it always travels with the logical key that re-resolves it (`24_E1`; REQ-E1-11). Queue messages and CT-074 carry pointers plus logical keys (`14_B3` D1, D12).

**D6. INV-1 text ratified (closes CF-049).** A committed observation's `obs_id`, metadata and digest never change. Exactly **two** changes to its payload reference are permitted:
- (i) a **purge** (INV-4), which deletes the payload and sensitive metadata and leaves a purge tombstone `{obs_id, hashed scope key, basis, t_purged}`;
- (ii) **policy expiry** of an observation no retention root holds (CT-132), which drops the payload and compacts the row to a provenance stub `{obs_id, url_key, t_fetch, digest, source_class, status, basis = expiry}`, retained ≥ `obs_stub_retention_days` (400) ≥ the longest dependent retention (`24_E1` D5, D9; REQ-E1-13).

Pointer and validation observations are distinct immutable observations (`24_E1` D4).

**D7. Payload caps (closes CF-059).** Caps apply to decoded bytes, as `18_C4` §4 and REQ-C4-10 set them:

| Type | Cap |
|---|---|
| HTML, text, XML, JSON-LD, feeds | 16 MiB |
| Office files | 32 MiB |
| PDF | **64 MiB** |
| Sitemaps | 50 MiB |
| robots.txt | 512 KiB |
| Any type | wire ÷ decoded ratio guard of 100 after the first 1 MiB |

On a cap, the prefix is kept with `truncated = true`. `21_D1` adopts 64 MiB for PDFs in place of its assumed 50 MB. Render grants keep ≤ 150 requests and ≤ 8 MiB of decoded subresource bytes per render (`19_C5` D5). Payload caps are part of the observation's `policy_version`, so a cap change never rewrites a stored observation.

## Consequences

- A static re-fetch of a shell can no longer empty the served text. The cost is one extra branch in the head service and a per-template policy read (CT-100) at head advance.
- HLD v2 text changes in four places: `Y2` §7 Heads, RM-C, hop W3, and `14_B3` D1/D7. `21_D1` §7.7 is superseded by D1. No contract shape changes except CT-099 (own `obs_id`) and CT-129 (the digest definition, stated once).
- Decoded-body digests make a gzip-versus-identity re-delivery of the same page a pointer observation, not a new payload. Identical bytes always yield identical digests, whatever the wire encoding.
- Rendered observations become a separate history population. ADR-007 hands the resulting rows and bytes (`rendered_dom_bytes`, `render_obs_rows_per_day`) to ADR-054. Under `24_E1` D2's wording they were hidden inside the static rows.
- INV-1 now has two named deletion classes. Every enforcement point and the E5 copy-class registry must treat a stub differently from a tombstone: a stub still resolves KE evidence, and a tombstone does not.

## Alternatives considered

- **Newest admissible across render modes** (HLD v1's literal W1; `19_C5` D2 option (c)). Lost because a newer empty shell displaces a good render.
- **Always prefer `rendered` when one exists.** Lost because it pins stale renders after a site stops needing JavaScript, and it ignores the template posterior that already prices renders (`19_C5` D1).
- **Digest over raw wire bytes** (`14_B3` D1 as written). Lost because the same content under two encodings would yield two payloads, and the C4 → E1 hand-off is decoded bytes.
- **A global digest index** (`24_E1` D4 option (b)). Lost at C0: about 53 TB of KV and about $41k a month on price book v2's storage-dense nodes (≈ $69k on v1; ADR-075) to save an unmeasured cross-URL duplicate share. The switch rule is kept.
- **A render as a second record under the static `obs_id`** (`24_E1` D2's wording). Lost because one `obs_id` would name two byte sequences, which contradicts INV-1 and INV-35.

## Revisit trigger

- `head_mode_flip` events exceed 1% of head advances on any template class per week. The primary-representation rule is then mis-tuned.
- K4 measures cross-URL exact duplicates above about 10% of payload bytes. Add the global digest index.
- A product contract starts exposing raw wire bytes. The digest then needs a second, raw-byte field.
- Measured web PDFs truncate at 64 MiB on more than 0.5% of PDF fetches (`21_D1` OQ-D1-3).
