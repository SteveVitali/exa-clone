# Synthesized memory (L2 stream syntheses, L3 system synthesis)

Meta-plan §5.4. Each synthesis is written by a fresh-context worker from the **notes and registers** of its
stream, never from raw sources or session context. It introduces **no new facts**. Every statement cites a note
finding (`01_A7 F15`), a register id (`CL-005`, `CF-001`) or an ADR. Mode: living until the stream closes,
then frozen; a later round supersedes it with a new version.

## Required shape of an L2 stream synthesis `Y<n>_<stream>_<slug>.md`

1. **Scope & inputs**: the stream, its rows, the notes and register ids read.
2. **State of the art** (domain knowledge, independent of Exa): the problem, the mechanism families, the
   options and their trade-offs, the canonical numbers, the classic failure modes.
3. **Exa's position** (evidence-labelled, dated): what is disclosed, what is inferred, what is unknown.
4. **Our position**: the decisions (with ADR ids), the system-shape consistency check (Q-21) and the
   first-principles internals (Q-5).
5. **Contracts & invariants touched**: CT-/INV- ids.
6. **Numbers**: the capacity rows this stream owns (with units and populations).
7. **Failure modes & drills.**
8. **Summary and misreadings**: a short summary of the stream and the claims not to make. (In the public
   edition, the subsections that held omitted material are kept as stubs so their numbers stay stable.)
9. **Open questions & risks**: OQ-/RK- ids.
10. **REQ index**: every REQ id the stream emitted, with its section target.

The L3 system synthesis (`Y13_system-synthesis.md`) has the same shape at whole-system scope. It carries
HLD v1 (after G1) and v2 (after G2), the invariant set and the contract map.

## Index

| Synthesis | Row | Inputs | Status |
|---|---|---|---|
| — | — | — | none yet (Y1 opens after stream A closes) |
