# Brief: O9PATCH, apply the ratification (W7 / round 3; effort high)

The operator ratified the spec's open items (ledger §Q **Q-46** and **Q-47**; read both rows in full). This round
applies them. Your prompt names the Part files you own; edit **only those files** under `docs/spec_src/`.

## Inputs

- `docs/design/77_X16_ratification-adr.md` (its spec-impact table is your work list) and ADR-080.
- `docs/design/76_X14_compat-parity-sweep.md` (per-row flips and replacement text).
- The X15 probe note (the four probe findings; *omitted from the public edition, Q-51*).
- `docs/design/capacity/capacity_output.md` (worksheet v4 · price book v2): the only source for numbers.
- `docs/spec_src/_plan/req-allocation.csv` and `docs/spec_src/tools/check_spec.py`.

## Tasks

1. **Apply every impact-table row that names your files**, citing ADR-080's item. Drop the "open", "PROPOSED
   pending a ruling" and "working default for G4" labels that Q-46 and Q-47 settle; keep PROPOSED on values that
   still wait for a K2 or K4 measurement, and say so.
2. **Q-46(e) tenant delete always wins.** Wherever round 2 wrote that a legal or put-back hold defers a tenant
   corpus purge or key destruction (REQ-K3-09, REQ-K3-21 scope notes, §XII.3.7.4, INV-186, LT3, §XI.3), replace it
   with the ruling: the tenant's own delete purges and shreds within 24 h; holds do not reach it. *(Public edition:
   Q-50 replaces this absolute form; copies under a legal preservation obligation survive the delete, ADR-081.)*
3. **Specific items** (only if your files hold the anchor):
   - Part XIII: a tenant-private corpus walk for MG-S7 (ingest → search → delete → cross-tenant canary), in the
     form of the existing walks, citing §XI.3 and REQ-X9 ids.
   - Part XII §XII.4 (OQ-374): recompute the us-east4 spillover at home loss on worksheet v4 (the secondary read
     sub-pools, `read_gpus_*_secondary`, against the home peak), with the method of `53_K2` N14, labelled
     "derived from v4 lines"; close OQ-374 if the sources suffice, else say what is missing.
   - Part I §I.7 and §I.3.9: X14's flips and the lifted cap; `/context` served deprecated-compatible with the
     archived response keys (ADR-076 item 8).
4. **Hold the contract.** Reference-product boxes stay non-normative; anchors stay stable; REQ ids are append-only; withdrawn
   ids are never defined; a new REQ-X14-*/X16-* id allocated to your files is defined verbatim with its stage tag
   and an item-12 row. Run `python3 docs/spec_src/tools/check_spec.py` and leave your files with no violations.
5. **Record.** Write `docs/spec_src/_review/o9-<group>.md`: `| item (Q-46/Q-47/X14/X15 id) | anchor | change |
   status (done / not applicable / blocked: reason) |`.

Return the structured result. q_candidates only for a conflict the rulings do not settle.
