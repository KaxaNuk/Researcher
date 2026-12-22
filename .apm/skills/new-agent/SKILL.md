---
name: new-agent
description: Make a new agent for the researcher — a second reader with one job, in a clean context, that reports and never writes — as an APM piece in the home's `.apm/agents/`, so every assistant that has agents gets it. Use when the owner says "new agent", "I want someone who reviews…", "a second pair of eyes on…", "nuevo agente", "crea un agente", or when the same review is being improvised again and again. It checks that no agent does it already, drafts it, tries it on a planted fault and installs it on the owner's go. It does NOT make a skill or a command (use `new-skill`), or an agent that writes, sends or decides.
metadata:
  version: 1.0.0
  layer: base
---

# New agent — a second reader with one job

Read the home's `RESEARCHER.md` and `AGENTS.md` first. An agent is worth having for
one reason: it **was not there**. It reads cold what someone else made, or sweeps widely so that the
conversation does not have to. Work that needs the owner's answers, or writes, is a skill.

## Step 1: The job

Ask in one round, with options drawn from what the owner said:

1. **What does it read, and what does it look for?** One job. Two jobs are two agents.
2. **When is it called**, and by which skill or by whom?
3. **What does it return** — faults with their line, a table, a verdict?
4. **What must it never open** — results, a folder, a kind of note?
5. **Who is it for?** *Only me, my team or a client* (recommended) or *Anyone*: its layer, as
   `new-skill` explains it.

Then read the agents there are: the home's `.apm/agents/` and the package's, in its `SKILLS.md`. If
one nearly does it, widen that one and say so.

## Step 2: Draft, and show

Fill `references/agent-template.md`, as `.apm/agents/<name>.agent.md`. Its limits go in its body as
well as in `tools`, because some assistants drop that field. Choose the model by the job, a smaller
one for a mechanical check, and say it where the agent is called. Show the draft and ask: *Go*,
*Change something*, *Stop*.

## Step 3: Try it before trusting it

On a temporary copy, never the original, **plant a fault it should find**, and hand the draft to a
fresh agent with no hint of it. Say what it found, what it missed and what it cost. A miss goes back
to step 2. An agent nobody has seen find anything is not installed.

## Step 4: Install

On the go, as step 4 of `new-skill`: write it, install the home, run `check_layers.py`, save a
version. Then name it in the skill that calls it: an agent no skill or person calls is not used. An
assistant with no agents gets the same steps from that skill.

## Never

- Give an agent a tool that writes, sends or runs a program.
- Take its report as proof: what it says is checked before the owner is told it is so.
- Let it see the answer it is meant to find.
