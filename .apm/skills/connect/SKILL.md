---
name: connect
description: Connect ideas across the domains of the library into something new to try — links between concept pages, each with its relation named, and three to five conjectures, each anchored in notes from different domains with the test that would kill it. Use when the owner asks "what connects X and Y?", "connect", "conecta", "give me ideas from what we have read", "what could we try on question 3?", or wants something new out of the library rather than what one source says. It answers in chat; links the owner keeps are written on the pages by a script, on their go. It does NOT answer what the library says on a topic (use `query`), write a study (use `study`), state a conjecture as a finding, compute a number or give advice.
metadata:
  version: 1.0.0
  layer: base
---

# Connect — from what was read to something new to try

Read the home's `RESEARCHER.md` and `AGENTS.md` first. `query` says what the library holds;
`connect` proposes what follows from holding two things at once. Everything it returns is a
**lead**: a conjecture is never a claim, never cited, and becomes knowledge only through a source
in `Sources/` and `read`, or through a test in a strategy.

## Step 1: The question

One of the numbered questions under *What you are reading for*, by number, or a topic in the
owner's words. With none, offer the questions as options, the ones with the longest *Open* lists
on their concept pages first. One question a run.

## Step 2: Gather, lean

Search before reading, and stop when the picture is clear; the resources a run spends are part of
the job.

1. Where the assistant offers the `researcher-library` server, ask it: `question` for the notes that
   serve the question, `search` for the topic, `related` from each page found. Otherwise read
   `Knowledge/INDEX.md` and grep the concept pages.
2. Keep only pages from **at least two domains**; with one, say in a line that there is nothing to
   connect yet and which reading from another field would start it, and stop. Read those pages, and
   of their notes only the claims the pages cite.
3. Read the owner's own view where it bears on the question: *How I work* and *How I invest* in
   `RESEARCHER.md`, or `Philosophy/` in an older home.

Where the assistant has agents, hand this step and the next to `researcher-explorer`, asking for
links, on a smaller model than the session's, and check what it returns: every link opened, every
cited claim found on its note. A link or a conjecture that does not check is dropped, and said so.

## Step 3: Links, with the relation named

At most ten. Each is page A — relation — page B, with the claim on each side and its note. The
relation is one of six:

| Relation | When |
| --- | --- |
| supports | B's evidence makes A's claim more likely |
| contradicts | both cannot hold as stated; neither is smoothed |
| supersedes | B is a later or better-identified result on the same thing |
| part of | A is a component of B |
| example of | A is a case of the general idea B |
| same mechanism, other domain | the two describe one mechanism under two names |

The last is where new ideas come from: say what the shared mechanism is in one sentence.

## Step 4: Conjectures

Three to five. Each has all of:

- **The conjecture**, one sentence no single source states.
- **Anchors**: the notes it rests on, linked, from at least two domains.
- **The simpler rival** it has to beat.
- **What would kill it**: the reading, the analyzer measurement or the experiment whose result
  would end it, named before anything is run. One with no kill test is not written.
- **Against the owner's view**: where it agrees or disagrees with *How I work* or *How I invest*,
  cited as theirs.
- **Where it would go next**: `read <source>` for a lead, `study` to work it out, or a strategy's
  `objective`, where it is the owner's words for a first pass.

Never a return, a Sharpe or any figure of its own; never buy, sell, trim, add or hold.

## Step 5: Answer, and stop

In chat: the links as a table, the conjectures as a short list, and what the library lacked. Ask
which, if any, the owner wants to take further, with the commands from step 4 as options. A
conjecture they keep is a study's, through `study`, on its own go.

**Links they keep** are written on the pages, on their go, by the script and never by hand:

```bash
uv run --no-project python -I "<this skill's folder>/scripts/write_relations.py" "<the home>" <relations.tsv>
```

The file, outside the home, has one link a line: page A, the relation, page B, the reason. Without
`--write` it prints what would change, which is the plan. Each link goes under `## Related` on page
A, and on page B too for *contradicts* and *same mechanism*. Before it is written, a link is checked
by `researcher-checker`, which opens both pages; one that fails is dropped. Then one entry in
`Knowledge/LOG.md`, `## [YYYY-MM-DD] connect | <what>`, and a saved version.

## Never

- Write a link on a page by hand, or any link without the owner's go and the checker's pass.
- Use a note whose `sensitivity` is `restricted`, or carry a `confidential` note's claim into a
  conjecture without naming it as such.
- Connect through a client's or an employer's material: it stays apart unless the owner says so.
- Present a conjecture as something the library says.
