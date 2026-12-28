---
description: Draft a strategy's OBJECTIVE.md, the main idea and its claims, first from the owner's words before any paper is read, then fine-tuned as the notes for each claim come in. Only when the owner runs it by name, on a strategy they name or are working in. Plan first, their go, then write. It does NOT write the rule or its predictions (use `blueprint`) or read a paper (use `read`).
input:
  - strategy: "Optional: path to the strategy repository, if not the one the session is in"
# layer: investing
---

# Draft the objective

Every path below is relative to the researcher's home — the folder that holds `RESEARCHER.md`. Find
it first and read its `RESEARCHER.md` and `AGENTS.md`. In a strategy — the session is open in a
repository with a `Bibliotheca/`, or the owner named one by path — *Working in a strategy* in
`AGENTS.md` says where each of these paths lands. With no home in the session, work from the
strategy alone, with no library contrast, and say so.

`OBJECTIVE.md` is the first thing a reader reads and the last thing that changes, and A, the first
part of *The order of work* in `AGENTS.md`: **the objective comes before any paper**. This command
runs on the same file in two kinds of pass — the first before anything is read, the fine-tuning
ones as the notes for each claim arrive — so every claim ends up pointing back to a source without
having been written to fit one. `${input:strategy}` is the strategy's path, left out when the
session is open in it.

**Never in the worked example.** When the folder is the worked example — its `README.md` or
`AGENTS.md` holds a line reading `<!-- example: begin -->`, the test `next` uses — say so and stop:
the example is for reading and running, never built on; a strategy of the owner's own is
`new-strategy <name>`.

## Step 1: Read the strategy's own material, and name the pass

- `OBJECTIVE.md` as it stands: the slots, and anything the owner already wrote. **The template says
  a person writes this file first.** If nothing in it is theirs yet, ask for the main idea in their
  words before drafting anything; the researcher's part is the claims, the questions that would
  settle them and, later, their sources.
- Every note in `Bibliotheca/Papers/` and `Bibliotheca/Books/`, and `BIBLIOGRAPHY.md` — which
  sources have notes, which claim each serves, and which are only leads.
- `AGENTS.md` in that repository, for the bar any new signal must clear.
- `RESULTS.md`, section *Before any experiment*, for what the analyzer has already measured about a
  claim's column, and, once an experiment has reported, the `FINDINGS_N.md` that moved a claim. A
  claim the analyzer has measured is not an untested one.

**The first pass** is the one where the claims table is empty or no note serves a claim yet: the
claims come from the owner's idea, never from a source. **A fine-tuning pass** is any later one: the
evidence under each claim is rewritten from the notes that serve it, or from `RESULTS.md` and the
findings where it has been measured. A claim the reading sharpened is proposed as a change for the
owner to take or leave — never changed silently. Once a blueprint is written, a change to a claim's
wording is not fine-tuning but a different strategy or a new experiment; say so rather than draft
it.

## Step 2: Contrast with the researcher's library

Walk `Knowledge/INDEX.md` at home and the links for the domains the strategy touches. Read *How I
invest* in the home's `RESEARCHER.md`, cited as the owner's view, by section. Where the home library
or a note says something the strategy's `Bibliotheca/` does not, that is either a lead or a warning
for the claim — never a citation, because links stay inside the strategy. In the first pass this is
where the questions come from: what the home library already holds on each claim, and what argues
against it, names what the strategy should read for.

## Step 3: Draft, in the file's own shape

Fill the template's headings — the main idea in one sentence somebody outside the team could repeat;
the objective as a capability, not a number; the claims table; what is not claimed. Each claim's
status is taken from the vocabulary the template's own `OBJECTIVE.md` lists — **untested** for a
claim this strategy will test, **true by construction** for one the rules make true and that earns
nothing by itself, and the rest of that list as the reading and the runs move a claim along. Never
invent a status word, and never write **untested** over a status the template or the owner already
set. Rules:

- **Every claim cites its evidence**, of one of three kinds, as the template's `OBJECTIVE.md` and
  the worked example use them: a note in the strategy's `Bibliotheca/`, by relative path; once
  something is measured, `RESULTS.md` or the `FINDINGS_N.md` that moved the claim; or nothing, for
  a claim that is **true by construction**. A later pass leaves a measured citation standing rather
  than swapping it for a note.
  **In the first pass there are none, and that is the order working, not a gap:** each claim's
  evidence is the question that would settle it — *does the effect survive inside the screened
  universe?* — marked as a lead, with the sources worth reading for it named as leads. A claim
  that rests only on a home note is written with no link **and marked as a lead**: *write the note
  for X before this claim stands.*
- **Name the columns.** Each claim says which `c_*` or `r_*` column will carry it, if the owner
  already knows; otherwise a slot.
- **Offer each claim its anatomy, never require it.** The reading map, `references/reading-map.md`
  in the `read` skill's folder, gives an idea's anatomy: beside the claim, its
  **source of edge** — which of the five, and why that door is still open; **the other side** — who
  sells, and what keeps them selling; **the test** — the measurement that would settle it, chosen
  before looking; and **the kill switch** — the result that would end the idea rather than send it
  back for tuning. In the first pass, ask them in chat, once for all the claims, as questions the
  owner may answer, skip or refuse. The five sources may be offered as options, and a claim may be
  proposed in the anatomy's shape — one sentence, present tense, about something measurable — for
  them to edit or refuse. What they answer goes in the claim's short section, in their words; what
  they skip is left out, never filled in for them, and is not a gap. In a fine-tuning pass, an
  answer the reading bears on is proposed as a change, as a claim is.
- **Include the source that argues against the idea** if the library holds one — in the first pass
  as a lead to read, in a fine-tuning pass as a note. An objective that cites only agreement is a
  pitch.
- **The README and the status line move with it**, so show both in the draft. While `README.md` is
  still the template's, first line `# KaxaNuk Strategy Template`, it becomes the block in *Step 5*
  of the strategy's `SETUP.md`, the title the strategy's name, the folder's unless the owner gave
  another. Its sentence on the idea is the main idea, filled where it is empty or still says that
  the objective is not written. The status line replaces the whole status note in `README.md` and
  at the top of `AGENTS.md`, the template's banner included; after a first pass it is
  `> **Status: step 1 of 8, the objective is written; next, the reading.** Nothing measured yet.` A
  later pass moves it only when it is behind. A *Next:* that names `OBJECTIVE.md`, in a README from
  before this, goes. Every other line of both files stays. When `pyproject.toml` still says
  `kn-strategy-template`, say in one line that the rest of that step is still to do.
- Replace the italic guidance in the body with the draft; the template's blockquote stays until
  the go.

## Step 4: Show, wait, then write

Show the draft in chat and list the leads it depends on — the questions to read for, the notes to
write with `read` — and the claims the owner should sharpen, with any part of a claim's anatomy
they skipped and may still want to answer. After a first pass, say what comes next
in the order of work: `read` for those questions, then this command again, then the investable
universe. Wait for the go, described as *sign it, write it and save a version*: it is the owner's
signature, what makes the objective theirs. On it, write the draft into the strategy's
`OBJECTIVE.md`, keeping every line the owner wrote, and remove the template's blockquote, if it is
still there; and `README.md`'s title and idea, and the status line in both files, as shown.

**Then save it as a version of its own**, in the strategy's folder, on the same go, with no second
question and no `CHANGELOG.md` entry, version bump or ruff gate — the next change-set's entry names
it. Every git command, the `backup` skill's send included, runs as `git -C "<that folder>"` when
the session is open elsewhere: `git add OBJECTIVE.md README.md AGENTS.md` and
`git commit -m "Objective: <first pass, or the claims it moved>" -- <those files>`, in both only the
ones this pass changed; to the owner,
*Saved*, in one plain line, never the commands. When `git config --get kaxanuk.autosend` prints
`true`, it also goes to the owner's copy on GitHub, as the `backup` skill says. If git wants a name,
ask in one open message, with no options, *What's your name, or what would you like me to call
you?*, never invented, and no e-mail; set it in that folder only, with `user.email` as `"<>"`, an
empty address, and save again; with no `.git/`, say in one line that the strategy keeps no versions
yet. This replaces the owner's own commit an older home's `AGENTS.md` asks for.

Never write into the researcher's home from here. Never compute or promise a number. The objective
is a capability and a set of claims; the numbers arrive later, from the engines the project names.
