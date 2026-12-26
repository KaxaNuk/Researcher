---
name: new-skill
description: >
  Make a new skill or command for a task the owner repeats, kept in the home for every assistant.
  Use for "new skill", "make a skill for…", "I keep doing X", "automate this", "add a tool for…",
  "nuevo skill", "crea un skill", or how to teach the researcher a task. It does NOT make an agent
  (use `new-agent`), install an outside package unapproved, or edit the package's pieces.
metadata:
  version: 1.0.2
  layer: base
---

# New skill — teach the researcher a task once

Read the home's `RESEARCHER.md` and `AGENTS.md` first. Everything made here lives in the home's
own `.apm/`, under a name the package does not use, and is installed for the user with
`uvx --from apm-cli==0.33.0 apm install -g "<the home>"`. It is never written into an assistant's
own folder (`.claude/`, `.agents/`), where one assistant alone would have it.

## Step 1: The task, in the owner's words

Ask in one round, with options drawn from what they said:

1. **What is the task**, and what does done look like — one thing produced, or know-how to apply?
2. **How often**, and who starts it: the owner by name, or the assistant when the work calls for it?
3. **What must it never do** — write where, send what, read what?
4. **What does it read and write**, by folder.
5. **Who is it for?** *Only me, my team or a client* (recommended) or *Anyone*. See *The layer*,
   below.

Then look for a piece that already does it: the package's skills and commands, the tools the
assistant offers, the home's own. Extending one beats adding one: a piece stays only while it does
something no other does. Say so when that is the answer.

## The layer: who it is for

Each piece says it in its own file, as `metadata.layer`:

| Layer | For | May be shared |
| --- | --- | --- |
| `own` | the owner, their team, a client or an internal project | never |
| `base` | anyone, in any field | yes |
| `investing` | who follows the KaxaNuk process or their version of it | yes |

**It is `own` until the owner says otherwise**, so forgetting never shares anything. A piece for a
client or a project names in its description the folder where it works, *Use only in `<folder>`*,
and says to stay silent elsewhere; it holds the way of working, never the client's data, code or
documents, which stay in that folder. Moving a piece to `base` or `investing` is the owner's word,
and it first loses every private name:

```bash
uv run --no-project python -I "<this skill's folder>/scripts/check_layers.py" "<the home>"
```

It finds a piece with no layer, and a shared piece that names the owner, a private piece, a project
of the table or a name in `private_names` of `settings.yml`; a project of the table anyone may name,
such as an open tool, goes under `public_names` there. A git hook in `.githooks/` stays in the home
and is never shared, so it carries no layer. Nothing is shared while it finds anything.

## Step 2: Is a skill enough?

From `references/pieces.md` — the need each piece answers, and what each assistant receives. The
rules that decide most cases:

- **Logic goes in a script or the MCP server, not in prose.** If two engines could do it
  differently, it is a script the skill calls.
- **Know-how applied when the work calls for it** is a skill. **One thing produced when asked by
  name** is a command, with the same steps in a skill for assistants that have no commands.
- **A second opinion** is an agent: `new-agent` makes it.
- **A rule that must hold even when nobody remembers it** is a hook; **a rule for certain files** an
  instruction.
- **Something every assistant must be able to look up or do the same way** is an MCP tool: add it
  to a server the home already has before starting a new one.

Most tasks need one skill, some a script or an agent beside it. Say which and
why in two lines.

## Step 3: Draft, show, wait

Copy the template from `references/templates/`, fill it, and show the draft in chat with its path.
A description says **when to use it and what it does not do**: it is the only part every assistant
reads before loading the rest. **At most 400 characters.** The first 200 say what it is for and when
to use it, in the owner's words, since some assistants cut there; then what it does not do, naming
the piece to use instead. Longer ones fill the assistant's list, which then drops descriptions
whole. The rest goes in the piece's own text. Ask for the go: *Go*, *Change something*, *Stop*.

## Step 4: Install and try

On the go: write the files and install the home; with Antigravity, then run `sync-antigravity`, in
`user_targets.py` of the `new-researcher` skill, or its app keeps the older copy. A hook or a
server of the home's own starts running with that install, on every assistant listed, so its draft
says in plain words what it runs, when, and what it can read — the go covers exactly that. One
that comes from an outside package is never installed here: the owner approves it themselves, with
`uvx --from apm-cli==0.33.0 apm approve <package>`. Give the one line to try in a **new** session,
and see it work there. Run `check_layers.py`; then save a version. At the next review, a piece
that does what another does is proposed to leave. Little use alone is no reason.

## Never

- Write a piece that sends library, company or personal content to an outside service.
- Put a key, a token or a password in a piece: it is read by its name from the environment.
- Copy a KaxaNuk tool's code into a piece, or read it to write one.
- Approve an executable for the owner, or install a third-party package without showing what it
  brings and what it can touch.
