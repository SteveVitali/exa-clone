# Common brief: standing rules for every row worker

**Mode:** frozen per version. A row brief says which version it uses. **Version:** 1 (2026-11-29, sub-wave 0a).

You are a fresh-context worker executing **one row** of the research ledger of the `exa-clone` spec program.
Repo: `.`. The program designs a clone of Exa
(exa.ai, "the search engine for AIs") and produces an agent-ready canonical design and implementation spec.

## Read first

1. `docs/research/CONVENTIONS.md`: the **binding** note format (header, finding format, the required closing
   sections, including `## Register deltas`).
2. `docs/1_meta_plan.md` §2 (thesis), §3 (the agreed high-level design: §3.2 system shape, §3.6/§3.6.1
   decisions) and §5 (evidence classes, corpus reuse, memory hierarchy).
3. Your row's text in `docs/research-ledger.md`, and the §Q rulings it cites.
4. `docs/research/01_A7_exa-macro-architecture.md`: already-established findings about Exa's macro-architecture.
   Cite them (e.g. `01_A7 F15`) instead of redoing them.

## Binding rules

- **Write only what your brief names**: your note, plus any files your brief explicitly assigns. Never edit
  the ledger, the registers, the meta-plan, other notes, or the imported prior private research corpus (not
  redistributed; only A1 wrote it). The coordinator folds your `## Register deltas` into the registers.
- **Nothing cited that was not read.** Every material claim carries the URL or file path you actually read,
  plus a `Retrieved` stamp from `date -u +%FT%TZ`. A failed fetch is `INACCESSIBLE` with the exact failure.
- **Evidence classes** E1–E6, per meta-plan §5.1. Keep the publication, event and retrieval dates distinct.
  Absence of evidence is "unknown", never "absent".
- **Imported/prior claims are LEAD** until you re-fetch their primary source. When you promote one, cite both
  the prior id and your fresh fetch.
- **Fidelity (Q-5 as amended by Q-21):** Exa's product contracts are the clone target. The *system shape* (which
  stacks exist and how they connect) follows Exa's likely architecture. Component *internals* are first-principles;
  Exa's specific mechanisms are compared alternatives and non-normative reference-product material.
- **Off-the-shelf models only (HD-9).** No training or fine-tuning designs.
- **Language-neutral (Q-7).** Name technologies only as compared options.
- **Units and populations are explicit** (pages vs. URLs vs. crawls vs. claims; median vs. p99; posted targets
  vs. measurements).
- **Design reasoning order:** requirements → numbers → interfaces → data model → design → trade-offs →
  failures → evolution.
- **Privacy (Q-10 ⚑):** never write personal data into the repo, and do not research private individuals.
- **Secrets:** the Exa API key at `.exa-api-key` may be used **only** by a row
  whose brief grants it. Never print, log or write the key anywhere. Pass it inline only, e.g.
  `-H "x-api-key: $(cat .exa-api-key)"`.

## Practical source tips (from `_meta/LESSONS.md`)

- Exa's public postings (dated architecture evidence): `https://api.ashbyhq.com/posting-api/job-board/exa` returns full posting text as JSON
  (`jobs.ashbyhq.com` pages are JavaScript shells).
- Exa docs pages have Markdown variants (e.g. `https://exa.ai/docs/reference/search.md`). Check
  `https://exa.ai/docs/llms.txt` or a sitemap for a full index.
- LanceDB Reverie talk pages embed full transcripts in their HTML.
- A prior private research corpus (not redistributed; **LEAD**). Use only its technical content.

## If you need an operator decision

You cannot ask. Proceed on the most defensible assumption, state it explicitly in the note, and return the
question in `q_candidates`. Do not block.

## Return value

Your final output is the structured result requested by the schema: row, note path, status, counts, a summary of
at most 200 words, operator-question candidates, and spend (if you made paid calls). The note file is the durable
output.
