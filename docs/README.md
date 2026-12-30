# `docs/`: a map

| Entry | What it is |
|---|---|
| `exa-clone-spec.md` | **The spec**, assembled from `spec_src/` by `spec_src/BUILD.sh` (about 2.9 MB; read it locally, or Part by Part in `spec_src/`). Do not edit it by hand. |
| `exa-clone-spec-digest.md` | **The digest**: per Part, the contracts, invariants, decisions and numbers, each linked to its section. Start here. |
| `spec_src/` | The spec sources: one file per Part (`00_` … `15_`) and appendix (`90_` … `97_`), the digest sources (`_digest/`), the generators (`tools/`) and the build script. |
| `adr/` | Architecture decision records ADR-001 … ADR-081. `adr/README.md` is the generated index. |
| `design/` | Design notes, one per research and design row; the review records (`63_O4_review/`, `74_O6_delta-review/`, `78_O9_verify.md`); the capacity worksheet (`capacity/`). |
| `research/` | Research notes, the registers (`registers/`: sources, claims, contracts, invariants, conflicts, open questions, risks, design inputs, scope, glossary) and the agents' briefs (`_meta/`). Index: `research/README.md`. |
| `synthesis/` | Stream syntheses (Y1–Y11) and the system synthesis (Y13). Index: `synthesis/README.md`. |
| `CHANGELOG.md` | Revision history. |
| `overview/` | The design in nine sections, shown in the README and in `design.md`: one image per section (`design/`), the whole design as one image (`design-dark.svg`), drawn from `design_content.py` by `build_svgs.py`. Also the original hand-drawn board (`systems-design.excalidraw`, opens at excalidraw.com) and its renders, kept but no longer maintained. Orientation aids, not normative. |
| `decomposition-prompt.md` | The hand-off to the build pipeline (`decompose-spec`). |
| `research-ledger.md` · `1_meta_plan.md` · `brief.md` · `OUTLINE_TRACE.md` | Process records of the agent program that produced the spec: the work rows, the operator's rulings (§Q) and change log, the program plan, the founding brief and the trace from the brief's outline to the spec. They are history, not reading material. |

The spec governs wherever it and any other file disagree. Notes, syntheses and process records are frozen; the
registers and ADRs are append-only.
