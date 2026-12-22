---
name: lab-view
description: Get a result into the KaxaNuk Lab, to look at it there — which file the Lab imports for each kind of result, which library writes it, how to check it, and where to import it. Use after a backtest or an attribution has run, to ask the owner whether they want to see it in the Lab, and when they say "I want to see it in the Lab", "import this in the Lab", "quiero verlo en el Lab", "what format does the Lab need?". One table holds every kind the Lab reads, and gains a row when it learns another. It does NOT run the strategy's backtest or attribution (their own skills do), upload anything, or decide a result.
metadata:
  version: 1.0.0
  layer: investing
---

# Lab view — see a result in the KaxaNuk Lab

**Ask, once per run.** When a backtest or an attribution has finished and its figures were checked,
ask: *Do you want to see it in the Lab?* — *Yes*, *Not now*. Ask only an owner who uses the Lab: a
line in their `RESEARCHER.md` says so, or they have asked before; otherwise wait to be asked.

## What the Lab reads

| Result | The file | Who writes it | Import it in the Lab |
| --- | --- | --- | --- |
| Backtest | `…_backtest_results.xlsx`, one per book | the Backtest Engine, on a **single run** of one book. Its batch mode returns tables and writes no workbook, so a notebook's batch does not leave one; the worked example's `Experiments/app_workbooks.py` prices those books again, one by one, to write them | *Backtest → Parameters → Import results* |
| Attribution | `<name>_<UTC time>_attribution_results.xlsx`, one per book | Attribution Analysis, `write_excel_report(result, output_directory, name=…, benchmark_name=…)`, from the same result the findings quote | the menu path is not written down yet: say so, and look for it with the owner |

**What was seen, and when.** Backtest: workbooks of a real strategy, one book a run, imported in
December 2026. Attribution: format 1.1.0 of library 0.8.0, checked by running it on 2026-11-30. A
newer version may change either: read its changelog first, and correct the row.

`backtest-engine-runs` and `attribution-analysis-runs` say how each library is run. What neither
they, the documentation nor a run says is not known: say so, and never look in a library's code.

## On *yes*

1. **Which books.** Only what the verdict reads: the rule, its control and the arms the blueprint
   names. Never every trial, and never the benchmark as a book of its own.
2. **Make the files**, with the run's own settings, dates and costs, into the experiment's
   `Backtest/` or `Attribution/`. Pricing a book again needs the library's licence, and adds no
   trial: it is the same book.
3. **Check each one against the run that wrote it**: it exists and opens, and its dates are the
   run's. A backtest's CAGR and Sharpe are the ones in the backtest's summary; an attribution's
   figures are the ones in the attribution's own tables, never the backtest's. A file that disagrees
   with its own run is not handed over: say which figure. **One book can show two Sharpes in the
   Lab, and neither is wrong**: an attribution may be run before costs, or on returns above the cash
   rate. Read which from its *notes* sheet and the strategy's notebook, and tell the owner in one
   line before they import both.
4. **Say where they are**, by full path, and where to import them. Uploading is the owner's.

## A new kind of result

A kind with no row, or a blank in one, is not guessed. What the owner says about it, or a run shows,
is offered as a line of the step it belongs to in *My process*, where this skill reads it first, and
as a row for the package: the file, who writes it, how to import it, and the date and version it was
seen working.

## Never

- Upload a file, sign in to the Lab, or save a workbook as a version.
- Quote a figure from the Lab in the findings: the findings quote the run.
- Read, quote or copy a library's code.
