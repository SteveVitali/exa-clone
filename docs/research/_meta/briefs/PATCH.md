# Brief: PATCH, apply the Q-43 re-scope to the drafted spec Parts (W5b; effort high)

The first full draft in `docs/spec_src/` was written before the operator's post-W4 ruling, Q-43 in the ledger:
GCP instead of AWS and the EU dropped (its Q-43(b) item is omitted from the public edition). Your prompt names the Part files you own. Edit
**only those files**; other agents are patching the other Parts at the same time.

## Inputs (read the impact tables first)

- `docs/design/66_X7_eu-descope.md`: the EU de-scope, its spec impact table, the withdrawn REQ ids and ADR-074.
- `docs/design/65_X6_gcp-rebase.md`: GCP re-pricing, its downstream-impact table (line id, old value → new value, anchors, AWS → GCP names), ADR-075 and the X3 addendum.
- The X8 probe note (the contradicted defaults and their anchors; *omitted from the public edition, Q-51*).
- `docs/design/capacity/capacity_output.md`: the re-priced worksheet. It is the only source for numbers.
- `docs/spec_src/_plan/req-allocation.csv`: re-generated, so withdrawn ids now show status `withdrawn`.
- `docs/spec_src/tools/check_spec.py`.

## Tasks

1. **EU.**
   - Remove every EU requirement, region, residency, pinning, voter and spillover from normative text and from the non-normative reference-product boxes.
   - Re-base topology text onto the US second region (us-east4), and erasure and takedown onto US law and product policy, as X7 specifies.
   - Exa's EU replica may remain only in Appendix F, marked not adopted.
2. **Withdrawn REQs.** Delete the definition of every withdrawn REQ id from your files. A withdrawn id is listed in Part 0 §0.2 and never defined. The owner of `00_front-matter.md` updates §0.2's withdrawn list and counts from `req-allocation.csv`.
3. **GCP.** Replace every AWS product, region and price with its GCP counterpart, and every quoted cost number with the re-priced worksheet value, keeping the `H:` line ids. The headline cost figures must match the worksheet exactly. Re-check any sentence whose conclusion depended on a number: for example, which product runs under water, or the TiKV vs Bigtable verdict.
4. *(omitted from the public edition)*
5. **Probes.** Apply each contradicted default from X8 to its anchors.
6. **New REQs.** Fold any new REQ ids from these notes (REQ-X6-*, REQ-X7-*, REQ-X8-*) allocated to your files in `req-allocation.csv` into normative text, verbatim.
7. **Hold the contract.**
   - Reference-product boxes stay non-normative.
   - Anchors stay stable. A removed section keeps its heading, with one line: "Withdrawn (Q-43(x))".
   - Run `python3 docs/spec_src/tools/check_spec.py`, and leave your files with no violations.

Return the structured result. The summary gives the counts of edits per task and per file, and any anchor you
could not resolve.
