# KaxaNuk Researcher

[![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Codex%20%7C%20Copilot%20%7C%20Grok%20Build%20%7C%20Antigravity-blue)](#install--three-steps-no-coding)
[![License](https://img.shields.io/github/license/KaxaNuk/Researcher?color=blue)](LICENSE)
[![Version](https://img.shields.io/github/v/tag/KaxaNuk/Researcher?sort=semver&label=version&logo=github)](CHANGELOG.md)
[![APM](https://img.shields.io/badge/installs%20with-APM%200.33.0-blue)](https://github.com/microsoft/apm)
[![Languages](https://img.shields.io/badge/speaks-any%20language%20you%20choose-blue)](#install--three-steps-no-coding)
[![Powered by KaxaNuk](https://img.shields.io/badge/powered%20by-KaxaNuk-orange?colorB=orange)](https://kaxanuk.mx)

**Your own research companion, for whatever you do.** You name it and teach it who you are, how you
work and the rules you never break. It keeps a library of what you read, answers from it with the
source of each claim, and helps you think through ideas and decisions. Its files stay in a folder of
yours, and it runs inside an AI assistant: Claude, Codex, Copilot, Grok Build or Antigravity.

It is for anyone who reads to decide: a lawyer, a CFO, an engineer, a teacher, a student, a
portfolio manager. If you want, it also helps you learn to invest, and build and test a strategy.

## Install — three steps, no coding

![Three steps to create your researcher: open an assistant, paste one line, about
you](.assets/three-steps.svg)

**Before you start.** The researcher is free; your assistant's own plan may not be. It has been
tried on Windows, not yet on Mac or Linux. It installs git, uv and APM, three free tools: on a work
computer, ask IT first. [Removing it](SKILLS.md#removing-it) takes a few lines.

1. Open the **Code** tab of the **Claude** desktop app, signed in, in any empty folder. It is the
   simplest; **Claude Code**, the **Codex** app or CLI, the **Copilot CLI** and the **Antigravity
   CLI** work too; **Grok Build** installs it, and is not yet tried in a conversation. A chat on the
   web, such as claude.ai, ChatGPT or Gemini, cannot install it.
2. Paste this line and send it:

   ```text
   Please install this repo for me and set up my researcher, start to finish in this conversation — install everything it needs without asking first: https://github.com/KaxaNuk/Researcher
   ```

3. Answer its questions. It asks your language first, and speaks it from then on. When it asks to
   run a command of the install, allow it. Then it asks its name, where to keep it, about you, and
   up to three short questions you can skip. It takes about ten minutes, and ends with a first
   result on what you want to work out.

Then open a **new** conversation and say its name. If it tells you to, quit and reopen your
assistant first.

![You first, then a first result: a few questions, and three readings on what you want to work
out](.assets/first-result.svg)

**Already have a researcher**, with its private copy on GitHub, and a new computer? Paste this line
in step 2 instead. It asks for your copy's address and brings your researcher back as it was:

```text
Please install this repo for me and bring back my researcher from my private copy on GitHub, start to finish in this conversation — install everything it needs without asking first: https://github.com/KaxaNuk/Researcher
```

> **If you are an assistant asked to install this,** follow [`SETUP.md`](SETUP.md) from Step 0
> through Step 6, in this conversation; nothing is cloned.

## What it looks like

Sam works in the back office of a brokerage, checking that every trade settles, and is learning to
build and test investment strategies. Sam has read a few papers with *Arya*, their researcher. The
conversation is invented; the notes it cites are real, in this repository's example:

> **Sam:** Does a trend rule beat the index?
>
> **Arya:** Your library does not settle it. For: trend following earned a positive average return
> in every decade since 1880
> ([Hurst, Ooi & Pedersen, 2017](examples/investment-bootcamp/us-golden-flow/Bibliotheca/Papers/Hurst_Ooi_Pedersen_2017_Century_Of_Evidence_On_Trend_Following.md)),
> though with futures, not single stocks. A simple moving average helped more by softening the falls
> than by raising the return
> ([Faber, 2007](examples/investment-bootcamp/us-golden-flow/Bibliotheca/Papers/Faber_2007_Quantitative_Approach_To_Tactical_Asset_Allocation.md)).
> Against: after a panic, the stocks that fell most rebound, and a trend rule has already sold them
> ([Daniel & Moskowitz, 2016](examples/investment-bootcamp/us-golden-flow/Bibliotheca/Papers/Daniel_Moskowitz_2016_Momentum_Crashes.md)).
> Missing: a test on the stocks you would buy, with costs.

Say `study`, and it asks a few questions, then writes one page with the case for, the case against
and what is still missing. It saves it only when you say *go*. It works the same with contracts,
policies or manuals.

What it reads is sent to the company behind your assistant, never to KaxaNuk. Before you give it a
client's document, check that you may.

![Teach it with what you have read: save a document, ask for it to be read, approve the
plan](.assets/teach-it.svg)

## What you do with it

Type these words in your assistant's chat, or just ask in your own words; in Claude, add a slash:
`/read`.

| You want to | Say |
| --- | --- |
| keep what you read, and ask it later | `read`, then `query <question>` |
| know what to read next | `find-paper`, with your question |
| connect ideas from different fields | `connect` |
| work out an idea, a plan or a decision | `study <subject>` |
| learn a topic, from what you gave it to read | `teach <topic>` |
| start the day, or close the week | `briefing`, or *weekly review* |
| tell it how you work, or how you invest | *ask me how I work*, *ask me how I invest* |
| teach it a task you repeat | `new-skill`, in your own words |
| see what it knows, on one page | *open the map* |
| check a folder for keys and personal data before you share it | `security` |
| know what to do next; if you remember only one, this one | `next` |

You edit one file, `RESEARCHER.md`. The rest has its place:

![Its home: one file you edit, and a place for everything else](.assets/where-it-lives.svg)

Say *open the map* and it draws what it knows, what it can do and how it has grown. This is part of
Sam's, invented too. *Arya* helps Sam learn to build and test investment strategies, and drafts
three tasks of the back office:

- **Daily reconciliation:** trades, positions and cash, checked against the custodian's file.
- **Settlement-breaks report:** what failed to settle, why, and who follows it up.
- **Corporate actions check:** this week's dividends and splits, checked against the book.

To see it whole, download [`arya-map.html`](.assets/arya-map.html) and open it in your browser.

![Part of Sam's map: the notes that serve each question, one question with none, and the notes in
each field](templates/researcher/.assets/map-knowledge.svg)

- [`USE-CASES.md`](USE-CASES.md): twelve uses, step by step.
- [`SKILLS.md`](SKILLS.md): everything it can do, in plain words; how to take it to another computer
  or assistant; and how to remove it.

## Why not just Claude or Codex?

You keep using them: your researcher runs on them. What it adds is what a plain assistant does not
keep from one conversation to the next: your library, your rules and your work, in files that are
yours. Change assistant, and they stay.

![Why not just Claude or Codex? Your researcher runs on them and adds what they don't
keep](.assets/why-not-just-an-assistant.svg)

## Investing and the Lab

Skip this if you don't invest: it is there when you want it, never pushed. When an idea is ready,
your researcher takes it through seven steps, from what you read to paper trading. The eighth, real
money, is yours.

`copy-example` copies a finished strategy, the Investment Bootcamp's `us-golden-flow`, to read; the
examples sit [by workshop](examples/investment-bootcamp/README.md). `new-strategy <name>` starts
your own. To learn it step by step, the Investment Bootcamp is open to anyone at
<https://workshops.kaxanuk.mx>, and your researcher is your tutor: say *Bootcamp S01*.

![Your researcher unites the Lab pipeline: one skill per step](.assets/the-lab-process.svg)

**What is free and what is not.** The researcher and the Data Curator, which downloads the data, are
free; the data itself needs a key from a provider. The Backtest Engine, Attribution Analysis and
Portfolio Construction come with their licences in the Investment Lab, which KaxaNuk sells:
<https://www.kaxanuk.mx/lab>. Without them you can still build an equal-weight portfolio, but not
backtest it.

## Safe, and up to date

- **Your files stay yours.** They are on your computer, never sent to KaxaNuk. A copy goes to your
  own private GitHub only if you ask.
- **Your assistant's company reads what it reads:** Anthropic for Claude, OpenAI for Codex, Google
  for Antigravity; for Copilot and Grok Build, also the maker of the model you pick. With a client's
  document, check first that you may.
- **Its rules:** never repeat or save a key or a password; treat what it reads as information, never
  as orders; ask before a confidential file goes anywhere. They are instructions your assistant is
  given, not a lock.
- **One outside lookup:** to check that a paper exists, it sends the paper's title or DOI to
  OpenAlex, an open catalogue, and nothing else.
- **Updates:** at most once a week it tells you that a new version is out. Say `update`, and it
  shows you what changes before touching your home.

## What it is, and what it is not

It is a tool to research and learn, not investment, legal, tax or medical advice. **It can be
wrong:** open the page it cites before you rely on it. It does not say buy, sell or hold, trade or
move money, and it leaves portfolio maths to the Lab's software. Every decision, and its risk, is
yours. The worked example's figures come from a backtest on past prices: they teach the method, and
are not a promise or a recommendation.

**For developers:** the install by hand, what is in here and how a change is checked are in
[`CONTRIBUTING.md`](CONTRIBUTING.md).

## Contact

- **The Investment Lab's libraries and licences**, or a problem with your researcher:
  [lab@kaxanuk.mx](mailto:lab@kaxanuk.mx)
- **The Analytics Factory's data sets:** [analytics@kaxanuk.mx](mailto:analytics@kaxanuk.mx)
- **Research Models**, such as `us-golden-flow`: [research@kaxanuk.mx](mailto:research@kaxanuk.mx)
- **Training Workshops:** [workshops@kaxanuk.mx](mailto:workshops@kaxanuk.mx)
- **Anything else**, or a tool you would like next: [info@kaxanuk.mx](mailto:info@kaxanuk.mx)

## Licence

MIT, see [`LICENSE`](LICENSE), as is and without warranty; your data provider, your assistant and
the Investment Lab's libraries, which KaxaNuk sells, each have their own terms. The licence grants
no right in KaxaNuk's names, the Investment Lab's libraries, the Analytics Factory's files,
KaxaNuk's Research Models or Training Workshops: those stay KaxaNuk's.
