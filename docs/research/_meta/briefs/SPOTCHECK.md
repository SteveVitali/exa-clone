# Brief: in-line citation spot-check (effort: medium)

You verify one research note of the exa-clone program. Repo: `.`.
The note path is given in your prompt. **Do not edit any file.** Return only the structured result.

1. Read the note. Choose the **3 most load-bearing findings** that cite fetched web sources (prefer `VERIFIED`
   findings that a design decision or a number would rely on; prefer direct quotes).
2. For each, **re-fetch** the cited URL (WebFetch, or `curl` for JSON/HTML APIs) and check that the source
   actually says what the finding claims: the quote is present (or the paraphrase is faithful), the date and the
   numbers match, and the scope is not overstated.
3. **Verdict** per check: `pass`, `fail` (contradicted or overstated, with details) or `unreachable` (the fetch
   failed; record the error). A paraphrase that overstates certainty is a `fail`.

Never use the Exa API key. Never print secrets.
