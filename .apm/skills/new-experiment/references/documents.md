# The documents of a strategy — what each holds and when it may change

`new-experiment` points here before a document is written, and `blueprint`, `challenge` and the step
skills cite it. The strategy's own `AGENTS.md` carries the rules and wins where they differ. The
order of work, from the objective to the gate, is *My process* in the owner's `RESEARCHER.md`, and
*Starting your own strategy* in the strategy template's `README.md`.

Code in English — function names, docstrings and comments — and so are file names and the headings
the skills read; the notebook's narrative and the documents in the owner's language, unless the
strategy's `AGENTS.md` names one language for its team.

## The control documents

Four files at the root carry the whole state. Everything else is code, or a note feeding one of
them.

| Document | Holds | Changes when |
| --- | --- | --- |
| `OBJECTIVE.md` | the main idea, the objective, the claims inside it with their status | the idea and the claims' wording almost never — a change there is a different strategy; each claim's evidence and status move as notes arrive (B) and as findings report (H), each `FINDINGS_N.md` naming the claim it moved |
| `RESULTS.md` | the executive summary of every experiment, **compiled from the `FINDINGS_N.md` files and citing each**, each experiment's row naming the claim it moved | a `FINDINGS_N.md` changes |
| `CHANGELOG.md` | every version, newest first, in the form `release-rules` section 3 gives: `## X.Y.Z (YYYY-MM-DD)` and its five headings | any change-set lands |
| `AGENTS.md` | how work is done: workflow, who writes each document, restrictions, the bar, the five ways a backtest lies | the process changes |

`CLAUDE.md` is one line, `@AGENTS.md`. `README.md` says what the repository is and where each kind
of logic goes. `Paper_Trading/BITACORA.md` is the graduation gate — a contract, deliberately not
named `JOURNAL`, because a journal here is an append-only dated log.

**Written to be read by someone who was not there.** `OBJECTIVE.md`, `README.md` and `RESULTS.md`
open with the answer in plain words — what the strategy does, why it should work, whether it did —
before a table or a term, and each technical section of `RESULTS.md` opens with one line, *In
short*. `RESULTS.md` then says the uncomfortable part before the good one. A drawing carries what a
paragraph cannot: the idea, one real month, what each piece added. Drawings are SVG text in
`.assets/`, committed, each with a title and a description, and a figure in one is copied from a
findings file and changes with it.

**When a number changes, change it in `FINDINGS_N.md` first, then `RESULTS.md`.** One exception:
findings from step 3 go straight into `RESULTS.md`, because a marimo notebook saves no output and
a measurement seen only on the screen of a run does not survive it.

## The three files in every experiment

Each `Experiments/Experiment_N/` is one idea: three markdown files, a notebook, and three gitignored
output folders (`Portfolio/`, `Backtest/`, `Attribution/`, each kept by a `.gitkeep`).

| File | Holds | Who writes it | Changes when | Template |
| --- | --- | --- | --- | --- |
| `BLUEPRINT_N.md` | **the hypothesis** — thesis, the claim it moves, rules with the control, predictions, success criteria, the one condition that would falsify it and the changes that may not rescue it, risks | a person, or with the AI | **never, once its iteration runs**; a new iteration rewrites it, as *An experiment iterates* says | `blueprint-template.md` |
| `JOURNAL_N.md` | **the running log**, dated, oldest first, the thinking before a blueprint included | the AI, as work proceeds | append only; a correction is a new entry | `journal-template.md` |
| `FINDINGS_N.md` | **the latest results worth keeping**, and the claim they moved | the AI, from the journal | rewritten when a result changes; feeds `RESULTS.md` | `findings-template.md` |

`BLUEPRINT` is fixed so a result cannot reshape the question it was meant to answer. `JOURNAL` is
append-only so the path is recoverable, and each entry's open threads look forward, so planning is
never mistaken for history. `FINDINGS` is rewritten so there is one current answer. **Every
prediction in a blueprint cites where it comes from** — a note in `Bibliotheca/` or a section of
the analyzer — and a prediction with no source is a lead to read first, not a prediction.

**The code goes to its critic before its results are read.** When the rule is coded or changed,
hand the strategy's path and the experiment number to the `notebook-critic` agent, where the
assistant has agents: it looks for look-ahead, checks that cannot fail and code that is not the
blueprint's rule, and never opens a result. Where there is none, look for the same yourself first.

**A drafted `FINDINGS_N.md` goes to its critic before the owner's go**, as a blueprint does.
Where the assistant can call a subagent and the `findings-critic` agent is installed, hand it the
draft, the experiment number and the strategy's path, and show its objections beside the draft; it
reads the frozen blueprint, the trial count, the sealed period and the gate, and writes nothing.
Where it cannot, review the draft against the same ground yourself and say that you did.

Repository-level history — the benchmark and the choice of it, the data step, the architecture —
belongs in `JOURNAL_1.md`, Experiment 1 being the first rule tested against that benchmark and the
yardstick for every later one. Later journals point there. Two of its entries come before
`BLUEPRINT_1.md`. One chooses the benchmark — the blueprint states what "beat" means, so the
benchmark cannot wait for it. The other is *the rule read back*, the owner's yes that the rule
written is the rule meant, given to one plain sentence and one worked date's book; every later
blueprint has its own, in `JOURNAL_N.md`. A strategy made from a template before 0.13.2 may keep
the benchmark's choice in `BRAINSTORMING_1.md`, which the Researcher's commands still read.
Experiment 1 can graduate like any other; its rules freeze once its findings report, and a rewrite
the owner decides is written down as one, as the strategy's `AGENTS.md` says. A rule with a band
reads the band back beside the rule, on two consecutive dates: the held names left as they drifted,
the orders let through and the cash left over.

### An experiment iterates

**An experiment is one aim, and it takes as many attempts as its owner wants**: a new signal, a
band, a window, each the next iteration of the same experiment. Only the owner opens a new
experiment or closes one; a failed attempt is no reason to propose either. The worked example's
Experiment 2 took twenty-two. Each iteration, in this order:

1. **The one before is tagged**, `experiment-N-<short-name>`, with its blueprint, notebook and
   findings as they stood, and keeps a row of `RESULTS.md`. Nothing of it is lost by a rewrite.
2. **The new rule is read back** and the owner's yes entered in the same `JOURNAL_N.md`.
3. **`BLUEPRINT_N.md` is rewritten and committed alone**, before any code. It names the iteration
   it replaces, its tag, and **what of the earlier results had been seen when this was written**: a
   setting chosen after a result is said to be one.
4. **The notebook is edited, not copied**, the earlier outputs deleted, and the run starts from
   empty output folders.
5. **`FINDINGS_N.md` is rewritten**, then `RESULTS.md`: one current answer, every earlier one a row
   and a tag.

**Every book priced is a trial, and the count only rises**: an iteration's, a quick look's, a
rejected one's. `RESULTS.md` publishes the total beside the winner and how it was reached.
`new-experiment` keeps each trial, with the Sharpe its run wrote, in `Experiments/trials.csv`, from
the first one on: without them the deflated Sharpe cannot be computed later, which is where the
worked example stands.

**The sealed period stays sealed while the experiment iterates.** Chosen at step 2 and written to
`Universe/Window.csv` as `sealed_from`, it is the part of the history kept back to confirm a rule
once it is frozen, so a strategy has evidence out of sample before months of paper trading. There
is no default share: the universe notebook prints the facts the choice rests on — the window's
length, the rebalances a candidate period holds, the regimes it covers — and the owner chooses a
final block of time, a holdout of names, walk-forward or purged cross-validation, or none, with the
reason in `RESULTS.md`. Every iteration runs on the development period. Opening the sealed period
is a blueprint's decision of its own, its *The sealed period* line and the notebook's setup saying
so; each opening is a line in `RESULTS.md` beside the trial count, and a second look at the same
dates is a trial, not a confirmation. The worked example keeps none, and says why.

**`RESULTS.md` keeps a list of what is closed**, each idea with the figure that rejected it, so no
later session proposes it again without a new argument.
