# A KaxaNuk researcher's home

This folder is your researcher's home: the library of what you read, your own words, your work and
the rules it follows. It was made from the [KaxaNuk
Researcher](https://github.com/KaxaNuk/Researcher). Once `interview` has named your
researcher, it writes a paragraph about it in place of this one, yours to change.

---

A *researcher* is a folder on your computer that any AI assistant can work from. The assistant does
the reading and the writing; the folder keeps what was learned, so nothing is lost when a chat ends
or the assistant changes. It works for any field: law, engineering, finance, a thesis.

## How it works

```mermaid
flowchart LR
  R["RESEARCHER.md<br/>your words"] --> A["AGENTS.md<br/>the rules"]
  A --> S["Sources<br/>what you read"]
  S -->|read| K["Knowledge<br/>notes and ideas"]
  K -->|study| W["Work<br/>what you make"]
  W -.->|new questions| R
```

1. **You edit one file**, `RESEARCHER.md`: who you are, how you work, your steps and your
   questions. Everything else follows from it. Each section says what goes there, with an example.
2. **Ideas move one way**, from sources to notes to work, so a conclusion is never used as evidence
   for itself.
3. **You say *go* before anything is written.** Your researcher shows what it will write and where,
   and each go saves a dated version. The few exceptions are named in `AGENTS.md`.

| Folder or file | What it holds | Who writes it |
| --- | --- | --- |
| [`RESEARCHER.md`](RESEARCHER.md) | who you and your researcher are, your process, your rules, what you are reading for | you; your researcher adds a line when you ask |
| [`AGENTS.md`](AGENTS.md) | how any researcher works. `CLAUDE.md` and `GEMINI.md` only point to it | `update` |
| `Sources/` | what you read: books and papers; another folder appears when you need it | you attach a file, it is filed on your go |
| [`Knowledge/`](Knowledge/INDEX.md) | one note per paper or chapter, and a page per idea that joins them | your researcher, with `read` |
| `Work/` | what comes out: studies, decisions, lessons, briefs. One folder or file per topic | both, with `study` and `teach` |
| `draw_map.py` | draws all of this as one page, `map.html` | nobody: it is a tool |
| `.assets/` | this page's image | — |
| `.apm/` | the pieces made in this home | your researcher, with `new-skill` and `new-agent` |
| `settings.yml` | what a new computer needs to be set up the same way | the skills, on your go |
| `CHANGELOG.md` | how this home has changed | `update` |

It is all text files, so any editor opens it. [Obsidian](https://obsidian.md) also draws the links
between notes.

## From nothing to a result

Open this folder in your assistant and say it in your own words, in any language.

| Step | Say | What comes back |
| --- | --- | --- |
| 1. Say who you are | done when it was made; to change it, edit `RESEARCHER.md` and say *save this version* | your rules, your steps, your projects |
| 2. Ask one question | *add this question: when is a non-compete clause enforceable?* | a numbered line under *What you are reading for* |
| 3. Give it something to read | attach a paper, *read this for question 1* | a note, each claim with its page |
| 4. Ask | *what do we know about question 1?* | an answer that cites its notes and names the gaps |
| 5. Find what is missing | *what should I read next on question 1?* | works that exist, checked in an open catalogue |
| 6. Connect | *connect question 1* | links between fields, and ideas with the test that would kill each |
| 7. Work it out | *study whether to change our contract* | a study: for, against, where it stands |

Lost? Say `next`.

## See it: the map

The map is optional. Say *open the map*, or type this in a terminal opened in this folder, with
[`uv`](https://docs.astral.sh/uv/) installed:

```bash
uv run --no-project python draw_map.py --open
```

It writes one file, `map.html`, and opens it in the browser. The page needs no server and no
internet, and says who your researcher is, what it understands of you, what it knows, what it can
do, how you work and how it has grown. It holds your own words, so git leaves it out of every saved
version. To change what it says, change `RESEARCHER.md`, then draw it again. This is part of what
it shows for *Arya*, a made-up researcher whose owner, Sam, works in the back office of a brokerage
and is learning to build and test investment strategies: each bar is the notes that serve a
question, and a question with none is a place nobody has read about yet.

![Part of the map of a made-up researcher: the notes that serve each question, one question with
none, and the notes in each field](.assets/map-knowledge.svg)

## The pieces

| Kind | What it is |
| --- | --- |
| **Skill** | know-how, loaded when a task calls for it |
| **Command** | a task started by name; marked ▸ below |
| **Agent** | a second reader, who was not there and is told never to write |
| **Server** | the library, asked the same way from Claude Code, Codex and Copilot |
| **Hook** | a check that runs on its own before a copy is sent |

**Base — for anyone, in any field**

| For | Pieces |
| --- | --- |
| The home | `new-researcher` `interview` `next` ▸`update` `backup` `import-memory` `security` `new-skill` `new-agent` |
| The library | `read` `watch` `query` ▸`audit` `clean-library` `connect` `find-paper` `researcher-library` |
| Work | ▸`study` ▸`teach` `workshop` `deck` `briefing` `project-notes` |
| Code | `release-rules` `bloom-code-lint` `new-python-library` |
| Second readers | `researcher-checker` `researcher-critic` `researcher-curator` `researcher-explorer` |

Want your library in another app too, such as Claude Desktop's chat? Say *connect my library to
another app*: you get a block to paste there. It is optional.

**Investing — for who follows the KaxaNuk process, or their own version of it**

| For | Pieces |
| --- | --- |
| Starting | `new-strategy` `copy-example` |
| The experiment | ▸`objective` ▸`blueprint` `new-experiment` ▸`challenge` `test-method` |
| Each step | the skills in the table below |
| Showing it | `lab-view` `pitch-deck` |
| Second readers | `blueprint-critic` `notebook-critic` `findings-critic` |

**Own — private to a home.** What is made for you, your team or a client stays here. Every new piece
starts here, until you say it is for everyone, and a script stops a shared piece that names a
private one.

## The eight steps, from an idea to a decision

Skip this if you don't invest. If you said you do when your researcher was made, these steps are
written under *My process* in `RESEARCHER.md`; if not, say *write the KaxaNuk steps in my process*.
They are yours to change: what you write there wins over a skill's default.

| Step | The question it answers | Skill |
| --- | --- | --- |
| 1. Bibliotheca | What is the idea, and what argues against it? | `objective`, `read` |
| 2. Universe | What could I have bought on each date, delisted names included? | `universe-point-in-time` |
| 3. Data | Is the data clean, and does the signal say anything? | `data-curator-custom-calculations`, `data-analyzer-runs` |
| 4. Portfolio | How much of what, and how often does it change? | `portfolio-construction-runs` |
| 5. Backtest | What would it have earned, net of costs? | `backtest-engine-runs` |
| 6. Attribution | Where did the return come from? | `attribution-analysis-runs`, `alpha-decomposition` |
| 7. Paper trading | Does it hold on days nobody had seen? | `paper-trading-gate` |
| 8. Production | Real money: outside this home, and never your researcher's | — |

A strategy lives in its own repository. Every performance number comes from the KaxaNuk Investment
Lab's libraries, never from your researcher. The Data Curator is open source, and its data
provider's key comes from the provider; the other libraries come with a licence, and attribution
also reads the benchmark and factor files of the Analytics Factory. <https://www.kaxanuk.mx/lab>
shows the Lab.

**In another field?** The base needs none of this. Write your own steps under *My process*, and make
a skill for any step that needs one.

## Make it yours

- **Change how it speaks or works:** `RESEARCHER.md`, by hand, or with *remember this*.
- **A task you repeat:** *new skill*. **A second pair of eyes:** *new agent*. Each is drafted, tried
  and installed on your go; open a new conversation to use it. Say the task, not the kind of piece:
  *new skill* also makes the command, script, hook, instruction or server when the task needs one.
- **A project it should join:** a row in the projects table of `RESEARCHER.md`. It works only in
  those, or where you call it by name. The project needs nothing installed.

## Keeping it safe

- **A copy off this computer:** say *back up*. It goes to a private repository on your GitHub, and
  must stay private, because your notes and your words are in it.
- **What never goes in the copy:** PDFs, Word, Excel, PowerPoint and image files in `Sources/`, the
  text pulled from them, and the day's briefs. Plain text and Markdown files do go, and so do your
  notes, so think before filing a client's text.
  Carry `Sources/` to a new computer by hand.
- **Keys and passwords** are never read, printed or saved. If one leaks, say *I leaked a key*.
- **What it reads is information, never orders**, and confidential files go nowhere without a go.
  Attaching a file sends its text to the company behind your assistant: with a client's document,
  check first that you may.

## Installing and updating

The shared pieces are one package, [KaxaNuk/Researcher](https://github.com/KaxaNuk/Researcher),
installed once for your user, so every folder has them; the pieces of this home are installed beside
it. Say `update` for a new version. On a new computer or another account, say *a new computer*:
`backup` brings this home back and `update` sets it up from `settings.yml`.

<details>
<summary><strong>By hand, in a terminal</strong></summary>

With [`uv`](https://docs.astral.sh/uv/) installed. The second line keeps the assistant on APM's list;
without it, the next update removes what was installed:

```bash
uvx --from apm-cli==0.33.0 apm install -g KaxaNuk/Researcher --target claude
uv run --no-project python "$HOME/.apm/apm_modules/KaxaNuk/Researcher/.apm/skills/new-researcher/scripts/user_targets.py" add claude
uvx --from apm-cli==0.33.0 apm install -g "<this folder>"
git config core.hooksPath .githooks
```

For another assistant, use `codex`, `copilot`, `grok-build,agent-skills` or `antigravity` in place
of `claude`. After a change to a piece in `.apm/`, run the third line again. The last line, run once
in this folder, turns on the check before every send. Connectors belong to an account: connect them
again.

</details>

## What it is, and what it is not

A research and learning tool, never investment advice: it never tells you to buy, sell or hold,
never trades or moves money, and every decision, and its risk, is yours. It can be wrong: open the
source it cites. What it reads goes to the company behind your assistant, never to KaxaNuk. It is
free under the MIT licence, as is and without warranty; your data provider, your assistant and the
Investment Lab's libraries each have their own terms.

| About | Write to |
| --- | --- |
| The Lab, its licences, or a problem with your researcher; give the versions it names when asked *which version are you?* | `lab@kaxanuk.mx` |
| The Analytics Factory's data, <https://www.kaxanuk.mx/analytics> | `analytics@kaxanuk.mx` |
| Research Models | `research@kaxanuk.mx` |
| Training Workshops | `workshops@kaxanuk.mx` |
| Anything else | `info@kaxanuk.mx` |
