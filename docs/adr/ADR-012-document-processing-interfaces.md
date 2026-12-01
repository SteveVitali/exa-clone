# ADR-012: Document-processing interfaces: one owner per host-record field, the D2 ↔ D3 interface (hreflang), content-store and CPU sizing, Simhash tables

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-D1-22, REQ-D2-18, REQ-D2-24, REQ-D3-06, REQ-B2-02, REQ-B2-16
- **Spec:** Part V (D1–D3 interfaces); Part IV (C1 host records); App. H (worksheet)

## Context

Reconciles Y4-N4, Y4-N9, OQ-126, Y4-N5, CF-071, CF-075 and CF-076. Evidence class E5, from the D-stream notes as synthesised in Y4 §9.3 and from the registers.

- **Y4-N4: three host-level records with overlapping fields.**
  - CT-082 is C1's host discovery record: `wildcard_200`, lastmod accuracy, push and sitemap facts. 23_D3's annotation adds D3 feedback to it: `y_d`, soft-404 rate, mirrors, alias evidence.
  - CT-118 `HostProfile` is D2's: host type, template dates, title affixes, favicon, author diversity.
  - CT-124 `HostQuality` is D3's: trust, spam, mirror, soft-404 rate, value prior.
  - `23_D3` §4 does not list CT-118 among its inputs, although D2 names D3 as a consumer.
- **Y4-N9 / OQ-126: the D2 ↔ D3 interface mostly holds.**
  - `22_D2` delivers language and confidence, `t_pub`, category and canonical evidence, with "D3 selects".
  - Gap one is hreflang. `23_D3` §1 lists "`rel=canonical` / hreflang interpretation" as D2's job, but D2 uses `hreflang` only to invalidate canonical annotations, and D1 merely records `head.hreflang[]`.
  - Gap two is that CT-118 has no consumer.
  - OQ-126 lists the upstream notes `23_D3` assumed while they were absent: D2, C2, C4/C5 and G5. They are now folded.
- **Y4-N5: `content_extras_bytes` may be double-counted.**
  - B2's content line is 3,500 B/doc: 6 KB ÷ 3 + 1.5 KB extras.
  - `22_D2` M-13 puts `DocMetadata` (≈ 0.5 KB, ≈ 50 TB/region) inside the same 1.5 KB extras line, which D1's extras already use.
  - D1's IR overhead is ×1.16 at the median and ×1.57 at p75.
- **CF-071.** B2's 6 KB `text_bytes_per_doc` disagrees with the ≈ 9.5k-character type-weighted mean of the WCXB benchmark mix (`21_D1`).
- **CF-075.** B2's 5 ms `classify_cpu_ms` is shared by D2 and D3 with no split. D2 claims ≤ 3 ms, and D3 proposes `select_cpu_ms` = 2 (hypothetical).
- **CF-076.** 4 Simhash tables need ≈ 6×10⁶ checks per k = 3 query at 10¹¹. `23_D3` §7.2 sizes 20 permuted tables (6 blocks choose 3) at ≈ 470 checks, ≈ 41 TB per copy × 2. That changes HLD v1's KV-state line: "simhash 3.2 TB; all KV state 73.9 TB per copy" (`Y2` §6.2).

## Decision

1. **Host records: one key and one owner per field** (closes Y4-N4).
   - The feature-store key is C1's `host_key` (host identity under policy `p`). C1's `domain_key` (registrable domain) is the roll-up key.
   - Each table is versioned per cut. A consumer records the cut it read (INV-2).

| Field family | Owner | Table |
|---|---|---|
| Discovery facts: `wildcard_200`, lastmod accuracy, push and sitemap facts, alias-rule evidence and learned alias rules | C1 | CT-082 |
| Document-derived host features: host type, template dates and template-date share, title affixes, favicon, author diversity | D2 | CT-118 `HostProfile` |
| Quality and selection: trust and distrust, spam, mirror flags, soft-404 rate, value prior, duplicate yield `y_d` | D3 | CT-124 `HostQuality` |

   - CT-082 drops the D3 feedback fields. C1 reads them from CT-124 by `host_key`, as a consumer join rather than a copy.
   - D3 adds CT-118 to its inputs, which closes Y4-N9's second gap.
2. **The D2 ↔ D3 interface** (closes Y4-N9 and OQ-126).
   - The interface `22_D2` D7 ↔ `23_D3` D5 is ratified. D2 delivers language and confidence, `t_pub`, category, and canonical evidence (`rel_canonical`; redirects as evidence) (REQ-D2-18). D3 selects.
   - **hreflang:**
     - D1 records `head.hreflang[]`.
     - **D2 owns its interpretation.** D2 validates reciprocity and uses it to invalidate cross-language `rel=canonical`, as it already does. It exposes `hreflang_alternates[{lang, doc_key}]` in CT-116 (an `extended` field).
     - **D3 does not use hreflang in election at C0.** Same-language regional alternates that are near-duplicates cluster normally, and D3's ranked signals elect one canonical (`23_D3` §7.3). Cross-language alternates are rarely near-duplicates.
     - Language- and region-aware election is a C1 option.
   - **OQ-126 is closed against the folded notes:**
     - D2: `22_D2` as above;
     - C2: consumes CT-122 and CT-123 for refresh class and for crawling duplicates less (`16_C2`);
     - C4/C5: final status is recorded by C4, and `19_C5` keeps `challenge(fingerprint)` triage samples, which feed D3's challenge check (`23_D3` §6 step 2);
     - G5: P1 reads verdicts and records `selection{policy_version, plan_id, verdict_gen range}` in the manifest (`39_G5` §2, CT-066).
3. **Content-store sizing** (closes Y4-N5; sets the CF-071 hedge).
   - Per-document content record = `text_bytes_per_doc` × `ir_overhead_ratio` ÷ `content_compression` + `content_extras_bytes`.
     - The extras are D1's only: links, images, code, raw structured data.
     - **`doc_meta_bytes` (D2 `DocMetadata`, ≈ 500 B) is a separate line** (DI-225), never inside extras.
   - Planning values: text 6 KB (B2), overhead 1.16 (`21_D1` E-5b), compression 3 (B2), extras 1.5 KB, metadata 0.5 KB. That gives ≈ 4.3 KB/doc against B2's 3.5 KB, ≈ 430 TB per region against 350 TB (E5 arithmetic over 10¹¹ served documents).
   - **Sensitivity band (CF-071).** If the served mean is near WCXB's ≈ 9.5k characters (at ≈ 1 byte per character), a record is ≈ 5.7 KB/doc, ≈ 570 TB per region.
   - The worksheet keeps the 6 KB value until v0 measures `text_bytes_per_doc`, `ir_overhead_ratio` and `doc_meta_bytes` on the served population (REQ-D1-22, REQ-D2-24). ADR-054 regenerates from the measured values (REQ-B2-02, REQ-B2-16).
4. **CPU split** (closes CF-075). `classify_cpu_ms` = 5 ms is replaced by `d2_cpu_ms` = 3 (DI-225) + `select_cpu_ms` = 2 (DI-234, hypothetical). The total is unchanged. Parse stays on 70,602 payload-bearing docs/s (ADR-009).
5. **Simhash tables** (closes CF-076).
   - `simhash_copies` = 4 is replaced by `simhash_tables` = 20: NVMe-resident sorted tables with an in-RAM block index, plus the exact index, the fingerprint map and the 128 B MinHash sketches. That is ≈ 41 TB per copy, with `dup_state_replicas` = 2 (DI-234; REQ-D3-06).
   - HLD v2's KV-state line becomes ≈ 112 TB per copy (synthesis arithmetic: 73.9 − 3.2 + 41). ADR-054 restates the node count.
   - *(omitted from the public edition)*

## Consequences

- **Good.**
  - Every host field has one writer. C1, D2 and D3 can each re-run their builds without overwriting one another.
  - D3 finally consumes D2's host profile.
  - The content line stops double-counting metadata and states its uncertainty band.
  - Near-dup lookups at 10¹¹ fit the select hop (ADR-010).
- **Costs.**
  - The content store grows ≈ +23% per region at planning values, and up to ≈ +62% at the band's top. HLD v2's KV-state line grows ≈ +38 TB per copy.
  - Regional alternates in one language collapse to one served canonical at C0, so a user wanting the en-GB page may get en-US. The K1 multilingual slice watches for this.
  - Amended text: CT-082 fields, CT-116 (alternates), CT-118 consumers, `23_D3` §4 inputs, and the worksheet rows above.

## Alternatives considered

- **Host records:**
  - (a) One merged host table with three writers, which brings write conflicts and coupled cadences.
  - (b) C1 copies D3's feedback into CT-082, the status quo, which leaves two sources for the soft-404 rate and mirror flags.
- **hreflang:** D3 language-aware election at C0. It adds an election dimension before any slice shows a miss. Cross-language pages rarely cluster anyway.
- **Content store:**
  - Keep 3,500 B with metadata hidden inside extras, which undercounts by ≈ 0.8 KB/doc.
  - Size at the WCXB mean now. That benchmark mix is not the served population (CF-071).
- **Simhash:**
  - 4 tables: ≈ 6×10⁶ checks per query.
  - 35 tables (7 blocks choose 4): ≈ 34 checks per query "at 28 TB" (`23_D3` §7.2), past the knee that 20 tables sit at.
  - MinHash-LSH everywhere. It is kept only as the switch for templated hosts (`23_D3` §7.2).

## Revisit trigger

Reopen this decision if any of the following happens:
- v0's measured content record exceeds 1.3× the 4.3 KB planning value, or `doc_meta_bytes` exceeds 1 KB;
- K1's multilingual slice shows regional-alternate misses above its margin;
- K1's near-dup slice shows Simhash recall loss on templated hosts (`23_D3` §7.2 switch);
- a new host field is claimed by two planes.
