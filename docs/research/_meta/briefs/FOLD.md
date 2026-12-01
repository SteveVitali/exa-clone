# Brief: register fold (coordinator delegate; effort: medium)

You act as the **coordinator's delegate** for one task: fold the `## Register deltas` of the listed notes into the
living registers. The workflow guarantees you are the **only** writer of the registers while you run. Repo:
`.`. The note list is given in your prompt.

## Do

1. Read `docs/research/README.md` and every register under `docs/research/registers/` (the header lines define
   each register's columns and id prefix). Note the **highest existing id** per register.
2. **Skip notes that are already folded.** A note is already folded if its row in `docs/research/README.md` starts with
   `done (folded` or its provisional ids (for example `CT-H2-2`) already appear in brackets in the registers.
   Report it as `already folded` and add nothing. A re-run after an interruption must not duplicate rows (L-011).
3. For each remaining note, in the order given, read its `## Register deltas` section (and, for `07_A2`, its full
   triage table; for `08_A6`, its design-inputs table). Append rows to the matching registers:
   - assign the **next sequential ids** (`S-`, `CL-`, `CT-`, `CF-`, `OQ-`, `RK-`, `DI-`, `SC-`; glossary rows have no
     id);
   - put the note id in the "used by" / "origin" / "owner note" column;
   - **deduplicate:** a source URL already registered gets its "used by" cell extended, not a new row. A glossary
     term already present gets its aliases merged. Two notes giving conflicting values become a new `CF-` row
     (never silently pick one);
   - invariants: B3's refined set **supersedes** the `proposed` INV-1…INV-7 text. Replace those rows' statement
     and status only if your list includes `14_B3`; keep the ids stable.
4. Update `docs/research/README.md`: one row per note (rows covered, stream, findings count, REQ count, status),
   and the register row counts.
5. **Never edit** notes, briefs, the ledger, the meta-plan or imported files.

## Return

The structured result: the rows added per register, the id ranges assigned, the conflicts created, and anything
you could not fold (with the reason).
