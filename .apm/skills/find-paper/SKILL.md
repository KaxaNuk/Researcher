---
name: find-paper
description: Find what to read next on a question, and check that a published work exists — what the library lacks on it, the works that would fill the gap, and what each cites and is cited by, from OpenAlex's open catalogue. Use when the owner asks "what should I read next on question 5?", "what are we missing on X?", "qué leo ahora sobre…", "does this paper exist?", "what cites Fama-French 1993?", "find the DOI", and before a work is named as a lead. A script asks the catalogue; it sends only the title or the DOI. It does NOT download a paper (the owner fetches it and attaches it), read one, write a note, or prove a work does not exist.
metadata:
  version: 1.0.0
  layer: base
---

# Find a paper — what to read next, and does it exist

Read the home's `RESEARCHER.md` and `AGENTS.md` first.

## What to read next

1. **The question**, by number under *What you are reading for*, or in the owner's words. With none,
   offer the questions with no notes, then those with the longest *Open* lists.
2. **The gaps.** Where the assistant has agents, `researcher-explorer`, asking for gaps, on a
   smaller model than the session's; otherwise the same steps here: the notes and pages on the
   question, what rests on one source, what no source argues.
3. **Check each work named** in the catalogue, below. One not found keeps *not found* beside it.
4. **Answer with three**, not a list: the work, the gap it fills, why it comes first, and the folder
   it would go in. Say whether the catalogue lists an open copy. The
   rest on request. The ones the owner picks go, on their go, on the **Find first** line of
   `RESEARCHER.md`, each with the question it serves, saved as one version.

## Does it exist, and what is around it

A work named from memory is marked
*from memory, not checked*; this skill is how it becomes *found in OpenAlex*, with its authors,
year, venue and DOI as the catalogue gives them; a venue that plainly is not the work's is left
   out, since the catalogue has some wrong.

```bash
uv run --no-project python -I "<this skill's folder>/scripts/find_paper.py" "<title or DOI>"
uv run --no-project python -I "<this skill's folder>/scripts/find_paper.py" "<title or DOI>" --references
uv run --no-project python -I "<this skill's folder>/scripts/find_paper.py" "<title or DOI>" --cited-by 10
```

- **What leaves the computer:** the title or the DOI, and nothing else — never a note, a claim, a
  question of the owner's, a client's name or anything from a `confidential` note or a company
  document. No key and no e-mail are sent; the request carries Python's own default user agent.
- **`--references` and `--cited-by` follow the first match**, so confirm the work first and run them
  with its DOI.
- **A title returns up to five candidates.** Compare the authors and the year with what was
  meant before calling the work found; a near title by other authors is not it.
- **What it proves.** That the catalogue lists the work, and its links to other works as the
  catalogue has them: older papers often list no references there. *Nothing found* is not proof
  a work does not exist. A citation count is the catalogue's, dated today, and is never evidence
  for a claim.
- **What comes next.** A found work is still a lead: it enters the library as a file in
  `Sources/`, which the owner downloads and attaches, and then `read`. Its metadata may fill a
  note's `source` and `citation`, with the date checked.
- **If the service refuses** (exit 2), say so in one line and stop: no retry through another
  address, a key or a changed user agent.

Nothing else is written by this skill; its answer is in chat.
