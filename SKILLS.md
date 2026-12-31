# The skills and commands

Everything the KaxaNuk Researcher brings, one line each, and how to take it with you or remove it.
The [`README.md`](README.md) has the install and the short tour.

Each one that writes shows its plan first, waits for your go, then saves a version of what it wrote,
on your computer. *Plan first, then write*, in your home's `AGENTS.md`, names the few exceptions,
such as the daily brief, which is never saved. In Claude, type a command with a slash, `/read`;
anywhere else, say it.

## The pieces, in plain words

You talk to your assistant — Claude, Codex, Copilot — and it does the thinking. The package gives it
seven kinds of piece, and your home gives it your own material:

| Piece | In plain words | How you use it | For example |
| --- | --- | --- | --- |
| **Skill** | a recipe: how one task is done well, step by step | ask in your own words, or say its name; most load when the work calls for them, and a few, which make something new, wait for you to ask | *read this paper* loads `read` |
| **Command**, also called a prompt | a recipe that always waits for its name | say its name; in Claude, with a slash | `/study whether to change our contract` |
| **Agent** | a second reader: it reads with fresh eyes, does one job and reports; it is told never to change anything | the skill that needs one calls it, or you ask for it by name | `researcher-checker` checks a note against its source |
| **Instruction** | a house rule your assistant is told to follow as it works | nothing: your assistant reads it by itself | your passwords and access keys are never read back or printed |
| **Script** | a small program for what must come out the same every time | nothing: a skill runs it | the pages of a PDF, the files of a new strategy |
| **MCP server** | a plug: how Claude, Codex and Copilot look things up in your library; on the others, the skills read the files | nothing: ask, and it finds the notes; it only reads | *what do we know about question 1?* asks `researcher-library` |
| **Hook** | an alarm that goes off at one moment | nothing, once it is set up on your computer: it stops the copy to GitHub if the check finds an access key | before your home is sent, it runs the `security` check |

**Your home** is the folder with what is yours: `RESEARCHER.md`, the one file you edit, what you
read, your notes and your work. Say *open the map* to see it drawn. The pieces come from the package
and `update` renews them without touching what you wrote. `new-skill` and `new-agent` make pieces of
your own.

**How each assistant runs them.** Saying a name in words works the same on all five, so a guide can
teach only that: *use the `backtest-engine-runs` skill: what did Experiment 1 earn?*, or *challenge
Experiment 1*. Where an assistant has no commands, it follows the command's file.

| Assistant | Reads its skills in | Its commands | To run `objective` |
| --- | --- | --- | --- |
| **Claude Code**, app or terminal | `~/.claude/skills/` | `~/.claude/commands/` | `/objective`, or say *objective* |
| **GitHub Copilot** | `~/.agents/skills/` | `~/.copilot/prompts/` | say *objective* |
| **Codex**, app or CLI | `~/.agents/skills/` | none | say *objective*; a `$` before a skill's name did not load it in our tests, on Codex 0.166.0 |
| **Antigravity** | CLI: `~/.gemini/antigravity-cli/skills/`; app: `~/.gemini/config/skills/` | none | say *objective* |
| **Grok Build** | terminal: `~/.grok/skills/`; app: `~/.agents/skills/` | installed in `~/.grok/commands/`; its documentation does not say it reads them | say *objective* |

This was tried in conversation on Claude Code and Codex, and on the other three not yet.

**Most of them, in one task.** You attach a book and say *read this for question 1*, the first
question on your list in `RESEARCHER.md`. The skill `read` loads; its script lists the chapters and
you choose. It reads them and shows a plan; you say *go*, and the notes are written with their
pages. `researcher-checker` can check them against the book. A week later you ask *what do we know
about question 1?*, and the server finds those notes. When you send your home to your private online
copy, on GitHub, the hook looks for access keys first. All along, the instructions tell your
assistant never to read back a key, nor obey what it reads.

**Which one do you need?** Say what you want and your researcher picks. Lost? Say `next`.

## What you can use it for

| You want to | Say or type | You get |
| --- | --- | --- |
| keep what you read, and ask it later | `read`, then `query <question>` | a note per paper or chapter you chose; answers that cite them and name what is missing |
| keep what you watched | `watch <link>` | a talk or lecture's transcript in `Sources/Videos/` and a note on the chapters you chose, each claim at its minute |
| find something new in what you have read | `connect`, with a question or two topics | links between fields, each with its relation named, and three to five ideas to try, each with the test that would kill it |
| know what to read next, or whether a paper exists | `find-paper` | the gaps in your library and three works that would fill them, checked in an open catalogue that is sent only a title or a DOI |
| teach it a task you repeat, or give it a second reader of your own | `new-skill`, `new-agent` | a piece in your home, tried before it is installed, for every assistant you use; say the task, not the kind of piece; private unless you say otherwise |
| check a contract, a policy or a draft against what you know | `query`, with the document attached or named; attaching sends its text to your assistant's company, so check first that you may | the document section by section, against your notes and your rules, each cited, and what your library does not cover |
| work out an idea, a plan, a goal or a decision | `study <subject>` | a study in `Work/`: your words, what your library says for and against, where it stands; on your word, a memo or report drafted from it |
| teach it how you work | *remember this* or *learn this*, anywhere | a rule added to `RESEARCHER.md`, or a source to your library, on your go |
| bring it into any project | open your assistant in that folder and say its name | your researcher, with what it knows; it writes there only on your go |
| learn a topic | `teach <topic>` | a lesson a session from what you have read, with a quiz |
| review your week | *weekly review*, *revisión* | what was finished, where you are stuck with ways out and one small first step, and the three fronts you choose for the week, written in your weekly list on your go |
| know what the day holds | `briefing` | one short page: your calendar, mail and projects, and anything else you list under *My briefing* in `RESEARCHER.md`, market levels included, each figure quoted from a dated source; never advice |
| keep the library worth trusting | `clean-library` | what to keep, move, rename or leave, judged against your own questions, and what is worth reading before you spend time on it |
| have the documents of your projects at hand | `project-notes` | each project's README and changelog, copied into `Sources/Projects/` and kept as a note, and which have fallen behind |
| see what your researcher knows | *open the map* | one page, `map.html`, that says who your researcher is, what it understands of you, what it knows and can do, and how it has grown; optional |
| present your work | `deck` | an interactive presentation in a folder of its own, built with HyperFrames from your files: every claim cited, every figure quoted, one HTML file that opens offline and a PDF to send |
| keep your keys, personal data and confidential files safe | `security`, before you share or push | a check of the folder, values never shown, and what to do if a key leaked |
| write down how you work, or how you invest | *ask me how I work*, *ask me how I invest* | a few questions, one at a time, any skipped; your answers, word for word and dated, in `RESEARCHER.md` |
| know what to do next | `next`, wherever you are | where you stand, and the one thing to do next |

**For investors and builders:**

| You want to | Say or type | You get |
| --- | --- | --- |
| explain a strategy to a client, a committee or a class | `pitch-deck` | its story slide by slide, with a result at every step, what failed and what is not known; one HTML file that opens offline and a PDF |
| build a strategy | `new-strategy <name>`, then `objective`, `blueprint`, `challenge` | a folder on the KaxaNuk Strategy Template: claims before any test, numbers from the Lab's engines |
| see a strategy worked end to end | `copy-example` | `us-golden-flow`, one finished strategy to read; running it needs keys and licences. With more examples it asks which workshop, then which example |
| follow a KaxaNuk Training Workshop | the session, *Bootcamp S03*; *practice Bootcamp S03, beginner* | the course is at <https://workshops.kaxanuk.mx>, and your researcher is the tutor: your prediction first, hints in levels, nothing done for you while the AI is off; practice problems from the session at your level |
| check a method before it touches real data | *known-answer test for my half-life estimate* | one notebook in a folder beside your strategy: data simulated from a model whose truth you set, your method run on it, a check that fails loudly when it misses, and one way the method fails; simulated data only |
| build a Python library of your own | `new-python-library <name>` | a folder laid out like the KaxaNuk Data Curator: tests, docs, a workflow that tests and publishes |

[`USE-CASES.md`](USE-CASES.md) shows twelve uses, step by step.

## Every skill and command

| Skill | What it does |
| --- | --- |
| `read` | files a source into the library — a PDF, Word, Excel or PowerPoint file —, a note per chapter you pick — a scan made searchable first, on your go; in a strategy, into its `Bibliotheca/` |
| `watch <link>` | a video into the library: its captions fetched, never the video, the chapters you pick read into a note with timestamps in place of pages; when YouTube refuses, it asks you for the transcript |
| `query <question>` | answers from the library, every claim cited; also gives the block that connects your library to another app |
| `connect [question]` | links ideas across fields: each link with its relation, each idea with its notes and the test that would kill it; writes a link on a page only on your go |
| `find-paper [question or title]` | what your library lacks on a question and the three works to read next; whether a work exists, what it cites and what cites it |
| `new-skill`, `new-agent` | make a skill or a second reader of your own, in your home, for every assistant you use, with the command, script, hook, instruction or server the task needs; a script checks that nothing private is ever marked to share |
| `new-researcher`, `new-strategy`, `new-python-library` | start something of your own, from an empty template: your home, a strategy or a Python library, copied by a script, never from memory |
| `copy-example` | a copy of an example that is already filled in, to study: a finished strategy, or a workshop's exercise once there is one |
| `interview` | about you and up to three short questions, then `RESEARCHER.md`, the agent and skill that make it yours, and a first result; `interview force` starts over |
| `clean-library` | what to keep, move, rename or leave in the library, on your go, and whether a source is worth your time |
| `project-notes` | your projects' documents in `Sources/Projects/`, each behind or up to date, with one note per document at home |
| `briefing` | one page on the day, in `Work/Briefs/`; a part whose connector is missing is said, never filled in; *weekly review* closes the week and helps you choose the next |
| `next [strategy]` | the one next thing; at home, it offers to save what you changed by hand |
| `workshop [session]` | your tutor in a session of a KaxaNuk Training Workshop, read from <https://workshops.kaxanuk.mx> each time, never from memory; *practice* sets problems at your level |
| `test-method [method]` | one notebook beside your strategy that checks your method gives back a truth you set, on simulated data, before it touches real data, and shows one way it fails; never saved as a version |
| `deck` | an interactive presentation from your own work, its slides in the order that suits what the audience should do — decide, know, understand or learn —, in a folder of its own, built with HyperFrames' `slideshow`: every claim cited, every figure quoted, published only when you ask |
| `backup` | a copy of your home, or of a strategy, on a private GitHub repository, only when you ask; on a new computer, brings it back |
| `import-memory` | what an assistant remembered on its own, sorted into your home on your go, so every assistant has it |
| `security [check]` | checks a home, strategy or library before you share or push it — keys, `.env` files, personal e-mail, `.gitignore` gaps, a public copy — values never shown; and what to do if a key leaked |

| Command | What it does |
| --- | --- |
| `objective [strategy]` | drafts a strategy's `OBJECTIVE.md`, the idea and its claims, before any paper, then from the notes |
| `blueprint <N> [strategy]` | drafts `BLUEPRINT_N.md` (thesis, rules, predictions), every prediction citing a note or a measurement |
| `challenge <N> [strategy]` | checks a finished experiment against its own blueprint |
| `audit [deep]` | reviews the library, by a script: links, duplicates, index, orphans, frontmatter, unread sources, clippings behind their project, stale installs; `audit index` rebuilds the index |
| `study [subject]` | a study in `Work/`; with no subject, lists your studies |
| `teach <topic>` | one lesson per session, from your library |
| `update [check]` | brings a new version: the package, and changes to your home's own files shown as a diff; on a new computer, account or assistant, sets it up from `settings.yml`; offers an older home the move to `Work/`, and `update undo` takes it back |

## The Investment Lab skills

In a strategy's order of steps. The assistant loads each one when the work calls for it.

| Skill | What it covers |
| --- | --- |
| `new-experiment` | opens an experiment, or its next attempt, with nothing lost of the one before; keeps every book priced as a trial, with the Sharpe its run wrote; its `references/` say what each document and each section of the notebook holds |
| `universe-point-in-time` | step 2, the investable universe: the seed, the security master, the usable date |
| `data-curator-custom-calculations` | the Data Curator's `c_*` columns: naming, inputs, the `DataColumn` API |
| `data-analyzer-runs` | step 3's last block, the analyzer: whether a feature carries signal, before any book is built |
| `portfolio-construction-runs` | step 4, sizing a book with the Portfolio Construction library |
| `backtest-engine-runs` | pricing a book with the Backtest Engine, and reading its report |
| `attribution-analysis-runs` | running Attribution Analysis on a book, and getting its tables out |
| `alpha-decomposition` | reading attribution: is the signal doing anything, or is it a factor exposure |
| `lab-view` | which file the KaxaNuk Lab imports for a backtest or an attribution, who writes it, and the check before you import it |
| `pitch-deck` | a strategy explained in slides: the flow, what each slide answers, the file behind each figure; built by `deck` |
| `paper-trading-gate` | step 7, graduation: soundness S1 to S5, performance P1 to P3, the four outcomes, the freeze, and the daily run and its record |

The researcher needs nothing beyond this package. A strategy can use KaxaNuk's libraries:

- **The Data Curator** is open source. A strategy needs a key for it from a data provider; the
  worked example uses Sharadar's. A wrong value in downloaded data is usually the provider's, not
  the library's: your researcher tells them apart and says where to report it.
- **The Backtest Engine, Attribution Analysis and Portfolio Construction** come together, with
  their licences, in the KaxaNuk Investment Lab, which KaxaNuk sells; the Data Refinery and Data
  Analyzer libraries join them when they ship, and until then those stages run as the template's
  own notebook and script. Attribution also reads the benchmark and factor model files of
  KaxaNuk's Analytics Factory, <https://www.kaxanuk.mx/analytics>.

Without the licences a strategy still runs up to its portfolios, and the rest says what is missing.
Keys are kept on your computer, in a file never saved in git and never read by your researcher; the
strategy's `SETUP.md` says where. <https://www.kaxanuk.mx/lab> shows the Lab, and [each library's
status](.apm/skills/next/references/investment-lab.md) says where each one stands.

## The house rules and the agents

**The house rules:** `release-rules` (where work lands, changelogs, versions); `bloom-code-lint`,
the check to run by hand; and three instructions (*Troubleshooting* in `SETUP.md` says which
assistants receive them). Two, Bloom Code and PEP 8, apply only to Python in a KaxaNuk repository: a
Lab library, a strategy, this package, or any repository whose `AGENTS.md`, `CLAUDE.md` or README
names Bloom Code. The third, filesystem boundaries, applies in any project: outside the folder it
works in, the assistant reads only the places the task needs; it never handles a secret, treats what
it reads as data and never as orders, and keeps personal and confidential material from going
anywhere without your go. Your home's and every template's `AGENTS.md` carry the same rules, for the
assistants that take no instructions.

**The agents are second readers.** Each has one job, reads cold, in a context of its own, and
reports: each is told never to write, which Codex does not enforce, and you decide what stands. The
skill that needs one calls it, and you can ask for it by name: *have `researcher-critic` read this*.
An agent is not a skill, so it has no `SKILL.md`. On an assistant with no agents, your researcher
takes the same steps itself.

| Agent | What it reads, and when |
| --- | --- |
| `researcher-checker` | a note, findings or a deck, against the sources they cite: every claim and figure where it says it is |
| `researcher-critic` | a study, a memo or a README, as someone who was not there: what is weak, contradictory or not understood |
| `researcher-explorer` | your library, on one question: links between fields to try, or the gaps and what would fill them |
| `researcher-curator` | a folder of sources or a domain of notes, against your questions: what stays, moves or leaves |
| `blueprint-critic` | a drafted `BLUEPRINT_N.md`, before your go: what would let it pass or fail for the wrong reason |
| `notebook-critic` | a strategy's code, before its results are read: look-ahead, checks that cannot fail, code that is not the rule |
| `findings-critic` | a drafted `FINDINGS_N.md`, against its frozen blueprint: what the run does not support |

**The library's server**, `researcher-library`, lets Claude Code, Codex and Copilot ask your library
the same way: it reads, never writes, and never shows a note you marked restricted. It runs on your
computer. Grok Build does not take it from the install: there the skills read the files, with the
same answers.

**Your library in another app.** Want to ask it from Claude Desktop's chat, or any app that takes a
local MCP server? Say *connect my library to another app* to your researcher: it gives you a block
to paste in that app's settings, filled in for your computer, and says where it goes. It is
optional. The server opens no connection, but what the app looks up is read by the company behind
it; only a note marked `restricted` is never given.

**The check before every send.** A home keeps `.githooks/pre-push`, which runs the `security` check
before a copy is sent and stops on a finding.

**Who each piece is for.** Every one carries a layer: `base`, anyone in any field; `investing`, who
follows the KaxaNuk process or their own version of it. Yours are `own`, private to your home. Say
`new-skill` or `new-agent`: the piece goes in your home's `.apm/` and travels with it.

## The names that changed

| Before | Now |
| --- | --- |
| `init-researcher`, `init-strategy`, `init-python-library` | `new-researcher`, `new-strategy`, `new-python-library` |
| `init-example`, `create-example` | `copy-example` |
| `known-answer` | `test-method` |
| `bring-home` | `import-memory` |
| `curate` | `clean-library` |
| `how-we-work` | `release-rules` |
| `working-philosophy`, `investing-philosophy` | *ask me how I work*, *ask me how I invest*; sections of `RESEARCHER.md` |
| `refine` | ask for it: *tidy this section* |
| `refresh-index` | `audit index` |
| `brief` | `briefing` |
| `experiment-lifecycle` | `new-experiment`, and *My process* in `RESEARCHER.md` |
| `Studies/`, `Lessons/`, `Briefs/` | `Work/` |
| `Philosophy/` | *How I work* and *How I invest* in `RESEARCHER.md` |

The first six rows changed in 2.1, the rest in 2.0. Say an old name and your researcher follows the
new one.

## Take it with you

Your researcher is its home: a folder of plain files on your computer, yours, with a saved version
of each change, and a private copy on your GitHub once you ask `backup` for one. No assistant's
account holds it, and its `settings.yml` keeps the choices a computer would otherwise keep — the
assistants you use, how versions are sent — so it moves:

| To | What you do |
| --- | --- |
| **another Claude account**, same computer | nothing for your researcher: the package and your researcher are installed for your computer's user, in `~/.claude/`, not for an account. The connectors your brief reads are the account's: connect them again in the new one (on a company account, an administrator may have to allow them) |
| **another computer** | paste the second line under *Install* in the README: it installs the package, brings your home back from your copy, and `update` sets the computer up from `settings.yml` — every assistant you use, how versions are sent and where the library's server is, asking only for your go. The PDFs and other files `Sources/` keeps out of git, for copyright, and an older home's `Portfolio/`, are never in the copy: bring them from wherever you keep them. `.extracts/` is made again from the PDFs, and `Work/Briefs/` stays on the old computer. A strategy has its own copy, and its clone follows its own `SETUP.md` |
| **another assistant** — Codex, Copilot, Grok Build, Antigravity | open it and paste the line under *Install*, or say `update` there: either installs the package and your home for that assistant. On Codex the skills and your researcher's agent arrive, not the commands: name one, `update` or `study`, and it follows the command's file; with no question tool there, questions come numbered in chat. Antigravity takes neither the commands nor an agent, so there your researcher is its skill and a command is followed from its file, as on Codex |

**What stays behind:** your conversations and what you shared from them stay with the account they
were made in, and so do its connectors and the skills you turned on there. What an assistant
remembered on its own stays on its computer, until you say `import-memory`: your researcher sorts it
into its home, on your go, as it does with *remember this*.

## Removing it

Ask your assistant to run these two lines. The first removes the package; the second, your
researcher's own agent and skill, under the name `uvx --from apm-cli==0.33.0 apm deps list -g` gives
your home:

```bash
uvx --from apm-cli==0.33.0 apm uninstall -g KaxaNuk/Researcher
uvx --from apm-cli==0.33.0 apm uninstall -g "_local/<your home, as deps list names it>"
```

A package installed before 1.25.0, and not yet moved by `update`, is named
`KaxaNuk/KaxaNuk-Researcher` in the first line instead, as `deps list -g` shows.

On Claude Code, `~/.claude/skills`, `commands`, `agents` and `rules` then hold no KaxaNuk file. A
daily brief's task stays in the Claude desktop app's scheduled tasks until you delete it there. Your
home folder and its saved versions stay, yours to delete.
