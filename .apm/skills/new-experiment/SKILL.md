---
name: new-experiment
description: Open an experiment in a strategy, or the next attempt of one — the folder with its blank blueprint, journal, findings and notebook; or the tag on the attempt before, its outputs moved aside and clean folders to run in — and keep the list of trials, each with the Sharpe the engine wrote. Use when the owner says "new experiment", "let's try another version of the rule", "next iteration", "nuevo experimento", "otro intento", "how many trials do we have?", or "does it give the same result twice?". Only the owner opens one. It does NOT write the blueprint (use `blueprint`), run a backtest, compute a figure, or suggest a new experiment because one failed.
metadata:
  version: 1.1.0
  layer: investing
---

# New experiment — a clean start, and nothing lost of the one before

Read the strategy's own `AGENTS.md`, *An experiment iterates until its owner says otherwise*, which
governs there, and *My process* in the home's `RESEARCHER.md` where it has one. An experiment is one
aim with as many attempts as the owner wants. A failed attempt is never a reason to propose a new
experiment.

## Step 1: Which one

Ask one thing, unless they said it: **a new experiment, or the next attempt of this one?** A new
idea is a new experiment; a change to the same idea's rule is an attempt. The owner decides.

Every script call below prints its plan first and changes nothing until `--write`:

```bash
uv run --no-project python -I "<this skill's folder>/scripts/experiment.py" <command> ...
```

## Step 2a: A new experiment

`new "<strategy>" <N>` writes `Experiments/Experiment_N/`: the three documents, the notebook and the
empty output folders. Experiment 1 comes with the template. On the go, run it with `--write`, then
rewrite the lines it prints, which still speak of Experiment 1, and in the blanks the lines about
choosing the benchmark, which only Experiment 1 does. Next is `blueprint N`, before any
rule is coded.

## Step 2b: The next attempt

**An attempt has one name**, short and in lowercase, such as `recent-high`, chosen when it opens and
written in `JOURNAL_N.md`. The trials and the tag both use it; the first attempt gets one too.

1. Everything saved first, the trials and the attempt's findings included: the tag must hold the
   attempt as it stood, and `blueprint` asks for its findings before it drafts over it.
2. `attempt "<strategy>" <N> --name <the name of the attempt being closed>` tags that version, and
   moves what is in `Portfolio/`, `Backtest/` and `Attribution/` to `Data/Curator/_history/`, which
   git ignores. Nothing is deleted.
3. Then, in order: the new attempt's name, its rule read back and the owner's yes in
   `JOURNAL_N.md`; `blueprint N`, which says what of the earlier results had been seen; the notebook
   edited, not copied; the run, from empty folders; the findings, then `RESULTS.md`.

## The trials

Every book priced is a trial, whether it was kept or not. A cost row, a sub-period or a run repeated
with the same result adds none, in this attempt or a later one; the same book with another result,
after new data or a fix, does.

- After each run: `add "<strategy>" <N> --attempt <name> --from <file> --row "<cost row>"`. The
  file, by its full path, is the table of engine results the notebook writes in `Backtest/`, usually
  `summary.csv`: one book a row, its label first, *book, cost row*, and one column named `Sharpe`.
  `--row` keeps the cost row the blueprint's gate reads. Each book and **the Sharpe its run wrote**
  go into `Experiments/trials.csv`, saved with the strategy; the plan prints every row not counted,
  and why. Without every trial's Sharpe the deflated Sharpe cannot be computed later.
- `trials "<strategy>"` gives the count. An older strategy whose first trials were not kept says so
  beside it: the list never pretends to be whole.
- When the count changes, `mentions "<strategy>" <old count>` lists the lines of the strategy's
  documents and code that state it in figures, not in words. Read each and change the ones that mean
  *today*; journals and a table's earlier rows are history.

## Does it repeat?

Before the attempt is closed: copy its three output folders to a temporary folder outside the
strategy, empty them but for `.gitkeep`, on the owner's go, and run again. Then
`compare <the copy> <Experiment_N>`: the `.csv` files, byte for byte, and each one that differs.

## What it writes

In the strategy only, on the owner's go: the new folder, the tag, the moved outputs, `trials.csv`.
Then a saved version, files added by name. Before results are read, `notebook-critic`.

## References

- `references/documents.md` — each document of a strategy, who writes it and when it may change; *An
  experiment iterates*; the trial count and the sealed period.
- `references/notebook.md` — the notebook's sections, the shared modules, and which stage owns a
  column by its prefix: `m_*`, `c_*`, `r_*`, `current_*`.
- `references/structure.md` — the strategy template's tree, and the steps to fill it in.
- `references/blueprint-template.md`, `journal-template.md`, `findings-template.md` and
  `experiment-notebook_marimo.py` — the blanks the script copies.

## Never

- Open or close an experiment the owner did not ask for.
- Type a Sharpe by hand, or fill a missing one.
- Delete an output, move a tag, or change a blueprint whose attempt has run.
