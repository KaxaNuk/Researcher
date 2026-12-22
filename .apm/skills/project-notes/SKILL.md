---
name: project-notes
description: Keep the library's copies of the owner's own projects' documents current and single — each project's README and CHANGELOG, in `Sources/Projects/`, one file per document, the newest only, with one note for it in `Knowledge/`. The projects are those of the table in `RESEARCHER.md`. Use when the owner asks "are my project notes current?", "update what you know about <project>", "actualiza las notas de mis proyectos", after a project releases a version, or when `audit` reports a stale clipping. A script compares; the skill shows what changed and, on the owner's go, replaces the copy and updates its note in place. It does NOT read, quote or copy a project's code, follow a client's project, add a project not followed yet without asking, or write anything without the go.
metadata:
  version: 1.0.0
  layer: base
---

# Project notes — what your projects say about themselves, kept current

Read the home's `RESEARCHER.md` and `AGENTS.md` first. `Sources/Projects/`, or the folder *What I am
building* gives instead, holds what the owner's projects say about themselves, with one rule: **one
file per document, the newest only**.

## What it reads

- The projects table in `RESEARCHER.md`, for the folders the projects live in. Its rows are the
  whole list, and nothing is searched for elsewhere. Leave out a client's row, any row the table
  says is *kept apart*, and folders of documents rather than projects.
- Of each project, **its `README.md` and `CHANGELOG.md`, and nothing else**: at its root, and the
  `README.md` of a subfolder already followed. Never its code, tests or notebooks.
- The folder of copies and the notes whose `local_copy` is there.

## Step 1: Compare, by the script

```bash
uv run --no-project python -I "<this skill's folder>/scripts/project_status.py" "<the home>" <each folder of projects from the table>
```

`--notes <folder>` when the copies live elsewhere than `Sources/Projects/`. It prints, for every
document the home follows: the project's version, the copies held and the version each is at, and
one of three actions — *current*, *bring the new copy*, *fold* several copies into one. It also
lists the copies that match no project under the folders given: say so, never guess where they came
from.

## Step 2: Show the plan

One table: document, version held, version there, action. For a changelog that moved, quote the
headings of the new entries, so the owner sees what the update brings. Ask: *Go*, *Change something*
— fewer documents — or *Stop*.

## Step 3: On the go, per document

1. **The copy.** The project's file replaces the home's as
   `Sources/Projects/<Org>_<Year>_<Project>_<DOCUMENT>.<ext>`: no version or date in the name, since
   the version is inside the file. `<Project>` is the project's folder name, with `_` for `-`, then
   the subfolder's for a subfolder's README: the script matches on it. A project not followed yet
   starts the same way, when the owner asks. Older copies of the same document move out of the home,
   to `<the home's folder>-Removed/<date>/`, as `clean-library` does, with a line in its list.
2. **The note.** One note per document, named as the copy, updated **in place**: its `read` field
   says the version and the date; new entries are added under the headings they belong to; a
   statement the new version made false is corrected, and where a concept page leaned on it, that
   page is updated through the `read` skill's `update_concept_pages.py`. Notes on older copies of
   the same document are folded into it: what they alone recorded is kept, and links to them point
   at the one note.
3. **The record.** One entry in `Knowledge/LOG.md`, `## [YYYY-MM-DD] project-notes | <what>`, with
   `updated:`, `renamed:` and `removed:` lines, then a saved version.

Run the script again: every document it touched reads *current*, and a second run changes nothing.

## Never

- Open a project's code, or describe how a tool works from anything but its documents and runs.
- Keep two copies of one document, or put a version in a file name.
- Write a note from memory: every statement comes from the copy.
- Send any of it outside the computer.
