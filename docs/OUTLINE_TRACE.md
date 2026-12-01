# Outline trace: brief obligations → spec

Superset proof (synthesize-spec, `outline_trace` on). Each `OL-*` obligation from [brief.md](brief.md) §2 must be
discharged by a spec section, or consciously de-scoped with a reason at ratification (O7). Status:
`open` → `planned` (rows assigned) → `planned (O1)` (spec anchors assigned at O1; the sections exist as stubs in `docs/spec_src/`) → `discharged` (spec section written and cited; OAPP checked every anchor, 2026-11-30) | `de-scoped (reason)`. Appendix G (`docs/spec_src/96_appendix-G_outline-trace.md`) is generated from this table.

| OL | Obligation (brief key point) | Planned by (rows) | Discharged in (spec §) | Status |
|---|---|---|---|---|
| OL-1 | Comprehensive, rigorous, production-grade, agent-ready canonical design + implementation spec of the end-to-end Exa product (K1) | all streams; O2 | Parts I–XV as a whole; §0.1; §III.1 (HLD v2); §III.2 (component register); §III.15 (contracts map); §XIII.1–§XIII.8 (end-to-end walkthroughs and drills) | discharged |
| OL-2 | Covers crawl (K1) | C1–C6 | Part IV: §IV.0–§IV.6; §XIII.1 (walk (a)) | discharged |
| OL-3 | Covers ingestion (K1) | D1–D3, E1–E5, F2 | Part V: §V.0–§V.3; Part VI: §VI.0–§VI.5; §VII.2 | discharged |
| OL-4 | Covers indexing (K1) | G1–G5 | Part VIII: §VIII.0–§VIII.5 | discharged |
| OL-5 | Covers hybrid search & retrieval (K1) | H1–H5, G3, G4 | Part IX: §IX.0–§IX.5; §VIII.3; §VIII.4; §II.4 | discharged |
| OL-6 | Covers research agents (K1) | I1–I5 | Part X: §X.0–§X.5; §XIII.3 (walk (c)) | discharged |
| OL-7 | Covers the "etc.": knowledge representation (K11) and the rest of the product surface | F1–F6, J1–J2, A3, B1 | Part VII: §VII.0–§VII.6; Part I: §I.6.1–§I.6.15; Part XI: §XI.0–§XI.2; §XIII.2 (walk (b)) | discharged |
| OL-8 | Consumable by the agent-skills pipeline: decomposable, REQ ids, ACs, build ladder (K2) | X4, O1, O7 | §0.1.4; §0.2; every §<P>.n.12; Part XV: §XV.1–§XV.11; Appendix A: §A.2 | discharged |
| OL-9 | Own hand-curated research & synthesis store in exa-clone (K9) | A1, A2, M4 | Appendix C: §C.1–§C.4 | discharged |
| OL-10 | Agreed high-level design before deep research (K5) | M3 (G0), B1–B4 (G1) | §III.1 (HLD v2 and its v1 → v2 delta, §III.1.2); Appendix B: §B.1–§B.2 (G0/G1 rulings) | discharged |
| OL-13 | Expandable into a fully production-build-ready spec by later passes (Q-2) | X4; hardening hooks in every section | §0.1.5; §XV.3; every §<P>.n.12 | discharged |

OL-11 and OL-12: *(omitted from the public edition)*. Their ids are kept here so the OL sequence is not
renumbered.
