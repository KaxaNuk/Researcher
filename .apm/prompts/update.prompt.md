---
description: Bring a new version of the researcher into this home, its skills, commands and agents and the home's own files, keeping everything the owner wrote; or set up a new computer, account or assistant from settings.yml. Only when the owner runs it by name. Plan first, their go, then update. It does NOT write in a strategy, or keep a copy online (use `backup`).
input:
  - mode: "Optional: check, to report what is new without changing anything; or undo, to put back the folders of before 2.0"
# layer: base
---

# Update the researcher

Every path below is relative to the researcher's home — the folder that holds `RESEARCHER.md`, the
one the researcher's skill names when the session is elsewhere. Every git command runs there, as
`git -C "<absolute path to the home>"` when the session is open elsewhere. Find it first and read
its `RESEARCHER.md` and `AGENTS.md`. `<package>` is `$HOME/.apm/apm_modules/KaxaNuk/Researcher`;
`KaxaNuk/KaxaNuk-Researcher` beside it for an install from before 1.25.0.

**From a strategy, the package only.** `update` writes nothing in a strategy. Run there, it brings
the package — *Step 1* item 2, *Step 2*'s first item and *Step 4* item 1, with *Step 3*'s plan and
go between — and reports the Lab libraries the strategy runs on as `next`'s *Step 4* item 5 does,
whatever its weekly date says; each upgrade is the owner's, between experiments.

The researcher arrives in two parts, and each updates its own way:

- **The skills, commands and agents** are one package, `KaxaNuk/Researcher`, installed once for the
  user. `apm update -g` brings its next version to every folder at once.
- **The home's own files** — `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `LICENSE`,
  `apm.yml`, `.gitignore`, `.gitattributes`, `draw_map.py` and `.githooks/` — were copied from the
  package's `templates/researcher/`. What changed there is shown as a diff and brought across on the
  go, never merged silently.

**What the owner wrote is never changed**: `RESEARCHER.md`, `Knowledge/`, `Sources/`, `Work/`, the
agent, their own pieces in `.apm/`, and in a home of before 2.0 `Studies/`, `Lessons/`,
`Philosophy/`, `Briefs/` and `Portfolio/`. The exceptions, each shown in the plan and written on the
go only: the move of *Step 2*, and with it the sections `RESEARCHER.md` lacks; the researcher's
skill, when it is missing, behind or names another folder; the agent's name and path;
`settings.yml`'s `assistants:`; and a piece of the home's own that has the name of one of the
package's.

`${input:mode}` set to `check` reports what is new and stops, changing nothing. Set to `undo`, go to
*Taking the move back*.

## Step 1: Pre-flight

1. **Everything must be saved first.** `git status --short`. Name anything unsaved in plain words,
   file by file, and ask `Save?` (`¿Guardo?`): *Save this version*, *Stop*. On *Save this version*,
   `git add` each file by name, never `--all`, and `git commit`. In `check` mode, report it as one
   line and go on. A home with no `.git/` keeps no versions yet: the update stops, and `next` offers
   to start them.
2. **APM is 0.33.0**, the version this package is installed with, so every command below names
   `apm-cli==0.33.0` itself. When `apm --version` says another, the plan puts
   `uv tool install apm-cli==0.33.0` first. Never `apm self-update`.

## Step 2: What is new

- **The package.** Installed: the `version:` of its entry in `~/.apm/apm.lock.yaml`, read with the
  file tool — `repo_url` or `materialization_repo_url` `kaxanuk/researcher`, or
  `kaxanuk/kaxanuk-researcher`, in any case, never a `source: local` one. Newest: the first tag this
  prints.

  ```bash
  git -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=10 ls-remote --tags --refs --sort=-v:refname https://github.com/KaxaNuk/Researcher
  ```

  What is new is read on GitHub, since the copy here stays old until *Step 4*. The first command
  below prints a changelog's entries above a version; the second, one file of the package. In
  PowerShell 5.1 put `[Console]::OutputEncoding = [Text.Encoding]::UTF8;` before them.

  ```bash
  uv run --no-project python -X utf8 -c "import sys,urllib.request as u;f,v=sys.argv[1:3];t=u.urlopen('https://raw.githubusercontent.com/KaxaNuk/Researcher/main/'+f,timeout=10).read().decode().splitlines();h=[i for i,l in enumerate(t) if l[:3]=='## '];e=[i for i in h if t[i].split()[1:2] in ([v],['['+v+']'])];print('\n'.join(t[h[0]:e[0]]) if e else 'No entry for '+v+' in '+f)" CHANGELOG.md <installed version>
  uv run --no-project python -X utf8 -c "import sys,urllib.request as u;sys.stdout.write(u.urlopen('https://raw.githubusercontent.com/KaxaNuk/Researcher/main/'+sys.argv[1],timeout=10).read().decode())" templates/researcher/AGENTS.md
  ```

  Offline, or a command that fails: say so in one line and stop.
- **The home's files.** The home's `CHANGELOG.md` names the template it is at, in its newest
  *Brought to template* entry, or else the newest template version in it. The first command, with
  `templates/researcher/CHANGELOG.md` and that version, prints what came after. Compare each of the
  home's own files with the template's, in both directions and in substance: the owner's renaming of
  *the researcher* is not a change, and the README's opening paragraph is theirs. `LICENSE` is
  compared without its copyright line. In `apm.yml` compare the comments, `includes`, `dependencies`
  and the assistants `targets:` lacks; `name`, `version`, `description` and `author` are the
  owner's, and the `researcher-library` entry is written by the script of *Step 4* item 4. A home at
  or ahead of the template is current: nothing it has is proposed for removal.
- **The move to `Work/`, for a home of before 2.0** — one with `Studies/`, `Lessons/`,
  `Philosophy/`, `Briefs/` or `Projects/`. The script plans it and changes nothing:

  ```bash
  uv run --no-project python -I "<package>/.apm/skills/new-researcher/scripts/migrate_home.py" "<the home>"
  ```

  An installed package older than 2.0.0 has no such script: this run brings the package only, and
  the move is offered by a second `update`, in a new session. Offer the move whole, on its own
  question: *Go*, *Change something*, *Not now*. **On *Not now* the home keeps working with its old
  folders**, every skill reads them, and the date goes in the home's git config, `kaxanuk.movenext`,
  three months on; the owner can say *move my home* any day. With the move come, as lines of the
  same plan:
  - `AGENTS.md` and `README.md` from the template, since they name the new folders; each line of
    theirs that no template gave is quoted, and kept under the section it belongs to;
  - the sections `RESEARCHER.md` lacks — *What I am building*, *My process*, *My briefing* — each
    with the template's example, for the owner to fill. When *Here for* names investing, or the
    table lists a strategy, *My process* is offered already written, from
    `references/investing-process.md` in the `interview` skill's folder. An older *What you believe*
    is offered for removal once its lines are under *How I invest*; nothing else there changes;
  - `brief:` in `settings.yml` as lines of *My briefing*, and the words of its scheduled task;
  - the holdings part of the old brief, which is gone: `Portfolio/` is left where it is, unread.
- **Pieces with the same name.** A skill, command or agent in the home's `.apm/` named like one of
  the package's would replace it in every folder. For each, compare the two and say in a line what
  only the home's does. Ask: *Use the package's* — the home's copy is taken out with `git rm`, and
  stays in its earlier versions; *Keep mine* — renamed `<name>-mine`, folder and `name:` both. A
  server of the home's own called `researcher-library`, in `.apm/mcp/`, is one of them: it leaves
  together with the home's older `map.py`, which reads it. **A home's `map.py`**, the marimo page of
  before 1.2.0, is replaced by the template's `draw_map.py`: propose taking it out with `git rm`; it
  stays in the earlier versions. A
  piece of the home's own that the package does now under another name — `convert-document`, which
  is part of `read` — is named, and stays unless the owner says otherwise.
- **Retired pieces.** The package no longer has `working-philosophy`, `investing-philosophy`,
  `refine`, `refresh-index`, `experiment-lifecycle`, `init-example` and `brief`, and eight skills
  took a new name in 2.1: `init-strategy`, `init-python-library`, `init-researcher`,
  `create-example`, `known-answer`, `bring-home`, `curate` and `how-we-work`. *Older names* in
  the template's `AGENTS.md` says what each is now: quote the ones the home's own files or pieces
  name.
- **The researcher's skill**, `.apm/skills/<slug>/SKILL.md`, `<slug>` made from the researcher's
  name as `interview`'s *Step 4* says. It is written, as that step gives it, when the home has an
  agent and no skill; and written again when it names another folder, when its `metadata.version` is
  below the one that step gives — read on GitHub by the second command — or when its slug breaks the
  rule, in which case the agent's file and `name:` move with it. Shown as a diff; a line no template
  gave is the owner's and is kept. An agent whose *on this machine* path is another folder is set to
  this one. An agent file deployed inside the home, `.claude/agents/<slug>.md`, is to be deleted: it
  goes stale.
- **`Extracts/`** in the home, with no `.extracts/`, is to be renamed `.extracts/`, a cache git
  ignores. With both, say so and touch neither.
- **This place, against `settings.yml`.** A home without the file gets it from the template, filled
  from this computer: `assistants:` from `~/.apm/apm.yml` — `agent-skills` there is Grok Build's
  app, not an assistant — `versions:` from the home's git config. The assistant in use, missing from
  `assistants:`, is to be added; each one listed whose files are missing here —
  `user_targets.py check` exits 1 — is to be installed for, among `claude`, `codex`, `copilot`,
  `grok-build` and `antigravity`; any other is named in one line. Where the home's own git config,
  `git config --local`, lacks `user.email` or `kaxanuk.autosend` and `versions:` has one, it is to
  be set. A connector *My briefing* names and this session lacks is said with its fix: in claude.ai,
  *Settings → Connectors*.

**Report in chat:** both versions, installed and new, of the package and of the template; the
versions crossed, newest first, a line each; and every **What to do differently** that applies here,
in full.

## Step 3: The plan

Short, in the owner's language, in this order: the package, from and to; the home's files, what
comes across; the move, when there is one, folder by folder as the script printed it; the sections
to add; the pieces with the same name; the researcher's skill and agent; what is set up on this
computer; and what is left for the owner to do by hand. When a strategy of the table has a blueprint
saved and no findings yet, one line: *Experiment N was drafted with X.Y.Z: update now, or after its
findings.* Then the go, through the question tool: *Go*, *Change something*, and *Not now* or
*Stop*; only *Go* writes.

## Step 4: Update

1. **The package.** The assistant in use goes on APM's list first, since while that list lacks it
   every update deletes its files:

   ```bash
   uv run --no-project python "<package>/.apm/skills/new-researcher/scripts/user_targets.py" add <the assistant in use>
   uvx --from apm-cli==0.33.0 apm update -g --yes
   ```

   The go of *Step 3* is the confirmation `--yes` gives. One installed under its former address
   moves: `add` as above, then `apm uninstall -g KaxaNuk/KaxaNuk-Researcher` and
   `apm install -g KaxaNuk/Researcher`, each through `uvx --from apm-cli==0.33.0`. Check with
   `uvx --from apm-cli==0.33.0 apm deps list -g`. Then, for each assistant on the list,
   `agent-skills` aside, the script's `clashes <the assistant>`: when it exits 1, ask the
   `Same name` question of `SETUP.md`'s step 2; on *Rename mine*, its `keep-mine <the assistant>`,
   the package installed again, and `clashes` once more. With `antigravity`, `sync-antigravity` too.
   Last, move the weekly check a week on:
   `git -C "<home>" config kaxanuk.updatenext <today + 7 days, YYYY-MM-DD>`.
2. **The move**, when approved, before any other change in the home, with the updated package's
   script:

   ```bash
   uv run --no-project python -I "<package>/.apm/skills/new-researcher/scripts/migrate_home.py" "<the home>" --write
   ```

   It tags the version before as `before-2.0`, compares every file after, and puts the home back
   when one is missing: then say so, and stop there. Run `check_library.py`, in the `read` skill's
   folder: no finding that was not there before. Save the move alone, `git add` on the paths it
   printed, as *Move to Work*.
3. **The home's files**, as approved. One the home has is edited in place; one it lacks is brought
   by the script, which never overwrites, and never written from memory:

   ```bash
   uv run --no-project python "<the new-strategy skill's directory>/scripts/scaffold.py" researcher . --only <path>
   ```

   A home of before 2.0 that chose *Not now* gets none of the new `AGENTS.md`, `README.md` or
   `draw_map.py`: they name folders it does not have. Then the sections of `RESEARCHER.md`, the
   pieces with the same name, and `Extracts/` renamed.
4. **What depends on this computer.** The library's server and the check before a push:

   ```bash
   uv run --no-project python -I "<package>/.apm/skills/new-researcher/scripts/place_home.py" "<the home>" --write
   ```

   It writes in `apm.yml` where this computer keeps the server and the home, and turns on the home's
   `.githooks/`. Run it on every update: after a move or on a new computer, the path is another.
5. **The researcher's skill and agent**, as approved, then the home installed for the user, and
   checked:

   ```bash
   uvx --from apm-cli==0.33.0 apm install -g "<absolute path to the home>"
   uv run --no-project python "<package>/.apm/skills/new-researcher/scripts/user_targets.py" check <the assistant in use> <slug>
   ```

   **When this update added an assistant to `targets:` in the home's `apm.yml`, run that install
   twice, then `check` for each one added.** APM 0.33.0 reads the assistants from the copy of the
   home it kept at the last install, and renews that copy only afterwards, so the first run leaves
   the new one out with no error.

   With `antigravity` on the list, run the script's `sync-antigravity` after every install of the
   home, or its app keeps the older skills.

   The install copies the whole home into `~/.apm/apm_modules/_local/` on this computer and deploys
   only its `.apm/`; nothing leaves it. On Windows a path past 260 characters fails it: a shorter
   home path, or fewer deep extracts, is the fix.
6. **This place, from `settings.yml`**: the file or its line; for each assistant to install for,
   `apm install -g KaxaNuk/Researcher --target <assistant>`, `add <assistant>`, the home installed
   after the last, twice when item 5 says so, and only then `check`, which fails while the home is
   not installed; then the git settings, in the home only.
7. **The record.** One entry at the top of the home's `CHANGELOG.md`: the date, *Brought to template
   X.Y.Z*, or, for a home that stays with its old folders, *Package X.Y.Z; the move to 2.0 not
   made*, and a line for each thing brought across, moved or declined.
8. **Save a version**, on the plan's go: `git add` every file written, by name, never `--all`, and
   `git commit -m "Update: brought to template X.Y.Z"`; to the owner, *Saved*. When `git config
   --get kaxanuk.autosend` prints `true`, it is sent too, as `backup` says, the tag `before-2.0`
   left here. If git wants a name, ask *What's your name, or what would you like me to call you?*,
   and no e-mail; set it in the home only, with `user.email` as `"<>"`, and save again.

## Step 5: Report

In chat and nowhere else: the versions before and after; what moved, and that *update undo* takes it
back; every **What to do differently** left to the owner; what they declined; the pieces renamed or
taken out; what was set up on this computer and what was not; and that the new skills appear in a
**new** session, not this one. The home's own version in `apm.yml` is theirs, and `update` never
reads it. When `settings.yml` names a `gold_set` and the package moved, one line: *A new version:
your gold set is due — <the folder>; its* `README.md` *says how.* Never run it: a session that holds
the library opens neither its questions nor its key.

Nothing is appended to `Knowledge/LOG.md`, which records the library.

## Taking the move back

*update undo*, or *put my old folders back*. With everything saved, show what it does and wait for
the go: the script's `--undo` puts every moved file back and names what was written since, which
stays. Then save a version. The old skills come back only with the old package, for who asks: `uvx
--from apm-cli==0.33.0 apm install -g KaxaNuk/Researcher#v1.53.0`.

## Never

- Delete a file of the owner's, or write over one.
- Run `apm install` inside the home, or make the move without its own *Go*.
- Call the home updated when a check failed: say which, and offer to try again.
