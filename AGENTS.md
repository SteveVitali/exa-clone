# AGENTS.md: exa-clone

This repo is a design specification, not code. It specifies an Exa-class search and retrieval system for AI agents:
crawl, document processing, data platform, knowledge engine, indexing, hybrid retrieval and ranking, agentic
products and a thin platform shell. It also keeps the spec's evidence trail (research and design notes, syntheses,
registers, ADRs, the capacity worksheet) and the process records of the program that produced it. There is no
source code yet. The project is not affiliated with Exa (see `README.md`).

## What is canonical

- **`docs/exa-clone-spec.md` is canonical** (ratified 2026-12-01). When it disagrees with a note, a synthesis or a
  register, the spec wins. `docs/exa-clone-spec-digest.md` is an orientation aid only and is never a source of
  requirements.
- The spec is generated. Edit the Part files in `docs/spec_src/` (`NN_*.md`) or the digest sources in
  `docs/spec_src/_digest/`, then rebuild. Never edit the two generated files by hand.
- Decisions live in `docs/adr/` (append-only). The research and design notes are frozen. `docs/research-ledger.md`
  and `docs/1_meta_plan.md` are the historical record of how the spec was made, frozen at ratification.

## Rebuild and check

```
bash docs/spec_src/BUILD.sh           # regenerate the spec and the digest
bash docs/spec_src/BUILD.sh --check   # exit 1 if either generated file is stale
bash docs/spec_src/BUILD.sh --lint    # build, then run tools/check_spec.py (REQ ids, anchors)
python3 docs/overview/build_svgs.py --check   # exit 1 if the README diagrams are stale
```

Run `--check` and `--lint` before you commit a change to `docs/spec_src/`. After editing the board
(`docs/overview/systems-design.excalidraw`) or the overview layout in `build_svgs.py`, run the script and commit its SVGs.

## Working with the spec

- Read Part 0 first: it says how to read the spec (§0.1) and how requirement ids work (`REQ-<ROW>-<n>`, §0.2).
  Part XV is the build ladder, and §XV.10 is the decomposer's brief.
- Cite requirements by id and sections by anchor. Never renumber or reuse an id (REQ, ADR, CT, INV, OQ, CL, S).
  A withdrawn id stays reserved.
- A change to a load-bearing decision needs an ADR that amends the earlier one. Spec text alone is not enough.
- Statements about the reference product are dated, evidence-labelled and non-normative ("Reference product"
  notes, Appendix F). Normative design comes from the requirements, not from guesses about Exa's internals.
- No live calls to the reference API: the public edition publishes no result of one, and any build-time check
  against it needs the reference provider's written permission (ADR-081). An API key file, if one exists, is
  `.exa-api-key`; it is gitignored and must never be committed, echoed or copied into notes, logs or fixtures.

## Next step

Decompose the spec into build tickets with `decompose-spec` from
[agent-skills](https://github.com/SteveVitali/agent-skills), run exactly as `docs/decomposition-prompt.md` says.
After that, `docs/build/` (build memory) governs the build, and `orchestrate-build` runs the tickets.
