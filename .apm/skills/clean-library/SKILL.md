---
name: clean-library
description: Keep the library small enough to think with — propose what stays, moves, is renamed or leaves, a folder or a domain at a time, against what the owner says they are building, and on their go carry it out so that a source, its note, its extract, its links and the index move together. Use when the owner asks to "curate", "clean the library", "limpia", "what can we remove?", "rename the sources", after a batch of reads, or when `audit` reports duplicates or stale notes. A script scores each note; the skill shows a table naming each file and writes nothing without the go. It decides what deserves to stay; what is broken is `audit`'s. It does NOT delete a source for good (it moves out of the home, and emptying that folder is the owner's), remove a note in a real contradiction, or curate a strategy's `Bibliotheca/`.
metadata:
  version: 1.1.0
  layer: base
---

# Clean the library — what stays adds value, and every name says what it is

Read the home's `RESEARCHER.md` and `AGENTS.md` first: *What I am building* says what belongs in
each folder of `Sources/`, and *The library* in `AGENTS.md` is the contract this skill carries out.
With that section still holding only its example, ask the owner in one question what the reading is
for, and write it on their go, before judging anything. Home only. One folder or one domain a run.

## Step 1: Score, with the script

```bash
uv run --no-project python -I "<this skill's folder>/scripts/note_value.py" "<the home>" <Domain>
```

It reads and writes nothing. For each note of the domain it prints how many pages and pieces of
`Work/` link it, the numbered questions it names and whether each still exists, whether it stands in
a contradiction, whether its source is on disk and its name says what it is, and a starting verdict:
*keep*, *review* or *candidate*. `--csv FILE`, outside the home, keeps the table.

The verdict is a starting point, never the decision. Little use alone is no reason to remove a note.

## Step 2: Judge against what the owner is building

For each *review* or *candidate*, and every source of the folder, answer from the files:

- does the source fit a line of *What I am building*, and is it in that folder;
- does its note serve a question that still exists;
- is it held twice, or replaced by a newer note on the same thing;
- is it openly published, where the owner asks for that;
- does its name read `Author_Year_Title` (`Org_Year_Title` for a law, a methodology or a project's
  document).

Where the assistant has agents, hand this step to `researcher-curator`, with the script's scores,
and check its table before showing it.

**Never proposed:** a note in a real contradiction between sources; its `> [!WARNING]` is the
record. A project's document in `Sources/Projects/` is `project-notes`' to keep current, not this
skill's to remove.

## Step 3: The table, then the go

One table, a row per file: its path; *stay*, *move to*, *rename to* or *leave*; the line or question
that decides it; and **what leans on it** — the pages and pieces of `Work/` that link its note,
counted, and the claims that rest on it alone, which leave with it. Show that cost before the go.
Ask through the question tool: *Go*, *Change something* — fewer rows, a row kept, another name — or
*Stop*.

## Step 4: Carry it out, as one batch

First as a dry run that prints what would change; then for real. Together, so nothing is left
pointing at nothing:

- **A rename or a move:** the source; its extract folder in `.extracts/`, named as `read`'s scripts
  name it; `local_copy` in its note; every path to it in `Knowledge/` and `Work/`. Past `LOG.md`
  entries keep the old name.
- **A removal:** the note, by `git rm`; its line in `INDEX.md`; every claim on a concept page that
  cites it alone, and its cite where others remain; its link in `Work/`, replaced by plain words
  saying its note was removed, with the date. Its source and extract folder move to
  `<the home's folder>-Removed/<date>/`, beside the home, with a `LIST.txt` of what left. Never a
  delete.
- **A page left with no source** is listed for the owner, never emptied silently.
- A table row linking a removed note is dropped; a `sources:` line naming it is taken out.

## Step 5: Check, log, save

- `check_library.py`, in the `read` skill's `scripts/`: no broken link, no index mismatch, no
  missing copy that was there before. Every link in `Work/` resolves.
- One entry in `Knowledge/LOG.md`: `## [YYYY-MM-DD] clean-library | <what>`, with `renamed:` and
  `removed:` lines.
- A saved version, the batch's files added by name; then, when versions are sent on their own, the
  `security` check and the send, as the home's rules say.

If a step fails partway, restore this batch's files, and only those, from the last saved version
before trying again; never leave a half-applied batch.
