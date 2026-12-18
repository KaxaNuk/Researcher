# Paper Trading — step 7 of 8

**In plain words:** a dress rehearsal on data nobody has seen yet. **It produces** out-of-sample
evidence and an operations checklist. **It prevents** finding the plumbing problems on day one of
funding.

A backtest tells you what a rule *would* have done; paper trading tells you what it *does* — on live
prices, with live universe changes, and with the delistings and corporate actions a historical file
has already tidied up.

This is the last step inside this repository. Step 8, Production, is not here: a strategy leaves
when it is funded — real capital, real monitoring, a real drawdown policy — and where it goes
depends on whose desk it is.

> **This file is the gate, not a log.** A `JOURNAL_N.md` is an append-only dated record inside an
> experiment folder. This file is a contract — what graduation means and what has to be true
> before it happens — and its different name keeps the two apart.

## What graduation means

An experiment is **promoted**, not copied, and only one its owner signed, below, to put on paper:
graduating, on probation, or at the owner's discretion.
`Paper_Trading/Paper_Trading_N/` mirrors the `Experiment_N` it came from, so the lineage of a
paper-traded book is never in question. The experiment notebook stays where it is, as the record of
how the rule was chosen.

## The gate

Strong backtest results are necessary and **not sufficient**, and they are read second. The gate
has two layers, read in order: **is the experiment done correctly**, and only then **does it earn
its place**. Every criterion is evidenced from the experiment's `FINDINGS_N.md` and from
[`../RESULTS.md`](../RESULTS.md).

### Soundness — is the experiment done correctly?

Each row cites its evidence; a row without evidence does not hold.

| # | Soundness criterion | Evidenced by |
| --- | --- | --- |
| S1 | **No survivorship bias** | the point-in-time universe: departed names kept in the seed, the security master, the usable date |
| S2 | **No look-ahead** | signals lagged, next-open fills, the blueprint's rule and predictions registered before any result |
| S3 | **No overfitting** | the trial count published, the sweep read as a curve, the control and the random books priced, the sealed period kept or opened once |
| S4 | **Costs and capacity stated** | turnover, commission, slippage, cash, and every assumption the engine does not model |
| S5 | **Reproducible** | the pipeline ran from a working copy whose data folders were emptied first, every Verify passing |

They are the five ways a backtest lies in [`../AGENTS.md`](../AGENTS.md), turned into what a reader
can check. A performance figure from an experiment that fails one of them means nothing: a
survivor-biased universe or a rule that saw the future beats its benchmark by construction.
Publishing the trial count is the minimum of S3, and the sign-off states whether the deflated
figure was also computed.

### Performance — does it earn its place?

| # | Performance criterion | Why it is on the list |
| --- | --- | --- |
| P1 | **Beats the benchmarks and its control on risk-adjusted return, over the whole window** — above every benchmark it reports against, *and* above its own control row. The control is the one its blueprint names: the same rule with one ingredient removed, trading on the rule's own rebalance dates | A strategy that only beats the index on raw return is usually just carrying more risk, and one that beats only a control trading on other dates has been compared on two things at once |
| P2 | **Attribution shows idiosyncratic alpha in both layers** — selection in the Brinson-Fachler cut, a residual the factor model cannot explain, and a selection story that survives the third pass on residual returns | If the return decomposes entirely into known factors, the honest product is a cheaper factor fund, not this |
| P3 | **Conclusions survive parameter perturbation** | A result that appears at one threshold and vanishes at the next is a sweep artefact. Read the direction across a sweep, never the single best cell |

### The outcomes

- **Graduates** — every soundness and performance criterion holds, and the owner signs it off in
  this file: the book is frozen and paper traded.
- **Sound and regime-dependent** — every soundness criterion holds; performance fails over the
  whole window but holds in named periods. The findings name the periods where it earned and where
  it failed, and the condition that tells them apart as far as the evidence goes. It may go to
  paper **on probation**, on the owner's sign-off: frozen unchanged, with its regime prediction, a
  period of at least 12 months and its review date registered in this file before day one, and
  read at the review against its index and its control — continue, stop, or a new experiment.
  **Paper alone never sends it to production.** Otherwise it may be paired with another signal in
  a later experiment, or used at a portfolio manager's discretion — the decision, and its risk, are
  theirs. Never a recommendation.
- **On paper at the owner's discretion** — every soundness criterion holds, or the one that does
  not is partial and named; a performance criterion fails or is not evidenced, and the owner puts
  the book on paper anyway, for reasons written beside the sign-off. It asks for what probation
  asks — frozen unchanged, the regime prediction, at least 12 months, the review date, the bands
  and the kill switch, registered before day one — and two things more: **the blocking items**,
  each row that does not hold, and **the reasons**, the owner's. **Paper alone never sends it to
  production**, and at the review it is read as a book on probation is.
- **Not sound** — a soundness criterion fails: no conclusion is drawn; fix it and run again.

The sign-off stays a person's name and date. **Graduation is a decision, not a threshold that trips
automatically**, and the assistant never decides a gate. A named period is one the blueprint fixed
before the run, such as the sub-periods it judges the book on, never one cut afterwards around
where the book did well.

### P2 is evaluable here, and that is not universal

This stack has a real attribution stage, so "is this selection, or a factor tilt?" has an answer,
not an admission. A repository on a stack without step 6 has to substitute a beta-matched control
book or an explicit regression on the market, and name the substitute in the sign-off. **Here
there is no substitute to name, and so no excuse.**

Expect a *pass with a qualification* rather than a clean pass. A book whose excess return is
roughly half factor exposure and half idiosyncratic has passed P2, and has been told exactly how
much of it is not the idea. Surfacing that is what the criterion is for, not a reason to soften it.

## What a paper-trading run is

Unlike an experiment, this stage is **not** a notebook. It is a script that runs on a schedule and
asks what the book holds today, and how it is doing.

**A graduated book is the strategy, frozen.** `promote.py N` runs once, after the sign-off. From
the commit that graduated, it copies byte for byte into `Paper_Trading_N/`, in the strategy's own
layout, every file the book needs to go from raw prices to a priced book, and writes `FREEZE.json`
with the commit, the date and the hash of each file. The security master is the one file not taken
from the commit: it is the provider's data, so it is copied from disk, hashed like the rest and
kept out of git by `.gitignore`, as the one in `Universe/` is. The rule itself goes into
`paper_trading_N.py`, copied from the experiment's cells and committed first. Every module resolves
its paths from its own folder, so the copies read and write only inside the book's folder:
experiments under construction can change the shared modules, and a graduated book never moves. A
repository can hold several books on paper and several experiments under construction at once.

**`daily_update.py` runs every graduated book once a day**, after the market closes:

- refreshes the shared raw prices once, or reads them from a database another machine published;
- checks the newest day before any book reads it, and stops every book on a close with no fill
  price or a move no price can make: a book on broken data is worse than none. It checks that day
  only, so a security's file that ends before it, or a bad bar between two runs, passes unflagged;
- runs each frozen book — its frozen refinery, its frozen rule from the experiment's first day, and
  the engine — over the whole history, over the days after the experiment's window, and since the
  day it was frozen;
- writes the record — the book in force, the engine's daily values and statistics, what the book
  looked like that day — to local files, a DuckDB database, or both, as `Config/.env` says;
- flags every diagnostic outside the band registered below, every failed check, an input that
  lags the day, and a **restatement**: a past value the engine now prices differently, never
  overwritten;
- exits 0, 1 or 2 — clean, flagged, failed — so a scheduler can tell; a step that raises is a
  failed day, with its traceback in the day's log.

**A paper-trading script re-fits nothing**, and that is the whole point of the stage. A run that
tunes anything is a backtest wearing a costume, and it re-introduces exactly the search that
produces negative out-of-sample performance. The freeze makes the rule checkable: a book that
changed on paper has restarted its paper record.

**Months on paper cannot show skill.** Proving a good information ratio takes years, not a
quarter, so the daily record is read for whether the book behaves like its backtest — turnover,
holdings, exposure, costs — and never for a good month. What months can show is the plumbing,
which this step exists to find before money does.

## Running it daily

Once `Paper_Trading/promote.py N` has frozen a book, try `Paper_Trading/daily_update.py` by hand
first, from the strategy's folder:

```bash
uv run python Paper_Trading/daily_update.py --dry-run
uv run python Paper_Trading/daily_update.py
```

The first refreshes the prices, unless `--skip-refresh` is given, then checks, runs and prices
everything but writes no record. The second writes the record; running the same day twice replaces
that day's rows instead of adding to them.

**Where it reads and writes** is set in `Config/.env`:

| Line | Values | What it does |
| --- | --- | --- |
| `PAPER_TRADING_INPUT` | `provider` or `database` | `provider` downloads the day's prices here, with the data key; `database` reads the prices another machine published, with no download and no data key |
| `PAPER_TRADING_SINKS` | `local`, `database`, `local,database` | `local` writes the record as CSV files in `Paper_Trading/Record/`; `database` writes the same tables to the database |
| `PAPER_TRADING_DATABASE` | a file, or `postgres:<connection string>` | a DuckDB file, by default `Paper_Trading/paper_trading.duckdb`; or a PostgreSQL server, reached through DuckDB |
| `PAPER_TRADING_PUBLISH_DATA` | `true` or `false` | with the database sink, also writes the refreshed prices there, for the machines that read them |

`--input` and `--sinks` override the first two lines for one run; `--as-of` runs a past day, and
`--book` one book. **A local record is not a backup**: the provider restates its history, so a
day's inputs cannot be fetched again as they were. Keep the database sink on, or back the folder
up.

**A book's frozen security master travels by hand.** Kept out of git, it stays on the machine that
froze the book. Back it up with the record, and bring it across before the first run anywhere
else: the run checks every frozen file against its hash in `FREEZE.json`, and stops a book whose
files are missing or changed.

**Schedule it** after the US close, once the provider has the day. On Windows, run this once in
Command Prompt; in PowerShell, start it with `schtasks --%`, and in Git Bash with
`MSYS_NO_PATHCONV=1 schtasks`:

```bat
schtasks /Create /SC WEEKLY /D "MON,TUE,WED,THU,FRI" /ST 19:00 /TN "<strategy-name> daily update" /TR "cmd /c uv run --directory \"<full path of this folder>\" python Paper_Trading/daily_update.py >> \"<full path of this folder>\Paper_Trading\Logs\scheduled.log\" 2>&1"
```

On macOS or Linux, add one line with `crontab -e`, in the machine's own time zone. `cron` does not
read your shell's `PATH`, so give uv by its full path, which `command -v uv` prints.

```bash 0 19 * * 1-5 cd "<full path of this folder>" && "<full path of uv>" run python
Paper_Trading/daily_update.py >> Paper_Trading/Logs/scheduled.log 2>&1 ```

The run's log is in `Paper_Trading/Logs/`, one file per day. A day whose log does not end in
`done, exit code` is one to read. The redirect keeps in `scheduled.log` what the run prints outside
that log: the download, and an error raised before the log opens. The folder exists once the run
has been tried by hand, as above.

The licensed engine checks its licence online. Without the network, a saved check stands in for 3
days from Backtest Engine 0.67.0, or 7 on 0.66.0, so the machine needs the network that often, and
for its first run on 0.67.0, which does not read the older saved check.

> **For the agent.** Registering a scheduled task changes the machine: give the command and let
> the user run it. Never read the record's figures back as your own: they are the engine's, and
> you quote them with the file they came from.

## Before a book's first day

Each book going to paper gets a section in *Current status*, written and committed before
`daily_update.py` first runs it, and never edited afterwards: a later observation is a new line
under it, dated. It holds:

- the experiment it mirrors, the variant, the commit and the freeze date;
- the gate, row by row, both layers, and the sign-off: a person's name and date, in one line,
  `Signed off by <name> on <YYYY-MM-DD>, as <outcome>`, the outcome *graduating*, *sound and
  regime-dependent, on paper on probation* or *on paper at the owner's discretion*: `promote.py`
  freezes no book without it. The owner sees the line and its terms before saying yes;
- **the bands**: for each diagnostic `daily_update.py` reads, the range `FINDINGS_N.md` measured
  over the backtest, which the book's `BANDS` carries too;
- **the kill switch**: the result that retires the book instead of tuning it;
- for a book at the owner's discretion, **the blocking items** and **the reasons**, as *The
  outcomes* says;
- for a book on probation or at the owner's discretion, **the regime prediction** — where it should
  earn and where it should lag, from its findings — and **the probation**: its length, at least 12
  months, its review date and the benchmarks it is read against, its index and its control.
  `promote.py` looks for each, the bands and the kill switch too, as a bold label in the section;
- the review dates, and the period it has to be watched before anyone proposes production;
- **the index's files it starts on**, with their last date: they arrive later than prices, and until
  a newer one is dropped in, the book holds the last membership they wrote and every day is flagged;
- what the record cannot show, said before anyone is tempted to read it there.

## Current status

**In a new strategy, nothing has graduated and nothing has been tested.** The first reading
arrives when an experiment's `FINDINGS_N.md` reports.

<!-- example: begin -->

**Nothing is on paper in this copy.** Two experiments have reported. Experiment 1 is falsified and
seeks no sign-off ([`FINDINGS_1.md`](../Experiments/Experiment_1/FINDINGS_1.md)). Experiment 2's
iteration 22 is the final version: **it was signed for paper trading on 2026-12-15, in the owner's
own repository, and runs there.** Its gate and its terms are below, as a worked example of this
section. `BOOKS` in `daily_update.py` is empty.

<!-- example: end -->

When one does, record it here: which experiment, which variant, each criterion of both layers with
its evidence, and the outcome it reaches. Above all, record which criteria do not hold and why:
**the blocking items are the content of this section, not the passing ones.** A sound,
regime-dependent experiment names its periods and the condition between them, and its sign-off row
reads the owner's name and date when they put it on paper on probation, else *not sought*; one
that is not sound names the soundness row that failed and what will be
fixed.

**A frozen book's folder is named for the experiment it mirrors.** The template ships
`Paper_Trading_1/` as that contract: it becomes Experiment 1's frozen book if Experiment 1
graduates or goes on probation, a later experiment takes its own number, and until one does, the
folder holds the contract and nothing else.

<!-- example: begin -->

**In this example** the folder is `Paper_Trading_2/`, Experiment 2's book, because Experiment 1 is
falsified. `paper_trading_2.py` holds iteration 22's rule, copied from the notebook; the frozen
copies, `FREEZE.json` and the record are not here. What its daily run does beyond the text above: it
refuses a day the provider has not published, fewer than nine in ten of the listings still trading
ending on it; and it flags an index file more than seven days behind, and a membership held more
than 45 days past its last date.

### Experiment 2, iteration 22, read on 2026-12-14

`golden_cross_recent_high`, at \$0.0075 a share, \$0.005 of commission and \$0.0025 for slippage.
Figures from [`FINDINGS_2.md`](../Experiments/Experiment_2/FINDINGS_2.md).

S rows ask whether the work was done correctly, P rows whether the book earns its place. A *sweep*
runs the rule again at nearby settings; *random books* are books of the same shape picked by chance.

| # | Criterion | Reading | Evidence |
| --- | --- | --- | --- |
| S1 | No survivorship bias | **holds** | the seed keeps 1,148 delisted listings of 2,203; members priced are at least 99.87% of the index's weight (`RESULTS.md`, U1 to U7) |
| S2 | No look-ahead | **holds, with one day disclosed** | signals read the close before the fill; the blueprint committed alone, `ea9b1a7`, before the code; the last-day sale needs a day of hindsight, and its 42 exits were all acquisitions or mergers |
| S3 | No overfitting | **in part** | 524 trials published and a control on the same dates. **No sweep, no random books, and three settings chosen after results were seen** |
| S4 | Costs and capacity stated | **holds** | \$36,774 of commission and slippage, turnover 2.91 a year, capacity \$3.3 million for the worst trade at 1% of its traded value; the slippage charged, \$0.0025 a share, is about 0.4 bp, and impact is not modelled |
| S5 | Reproducible | **holds** | run three times from emptied folders with the same numbers; then from a clean clone on a new download, on 2026-12-15, every Verify passing and every conclusion the same: 0.3236 of Sharpe where 0.3233 is published (`RESULTS.md`, *Does it reproduce?*) |
| P1 | Beats the benchmarks and its control | **holds, narrowly** | 0.323 of Sharpe against 0.306, 0.303 and the control's 0.194; with 10 bp of slippage, 0.299, it would not |
| P2 | Idiosyncratic alpha in both layers | **holds on the attribution's limbs** | selection +244.33, idiosyncratic +208.99, residual selection +26.23; no random books |
| P3 | Survives perturbation | **not evidenced** | no sweep in this version; the ages priced earlier weaken on both sides of 63 days |

**The outcome these rows reach**: it does not *graduate*, because S3 holds in part and P3 is not
evidenced. It can go to paper *at the owner's discretion*, with the blocking items and the owner's
reasons written. That decision, and its risk, are the owner's.

### Paper_Trading_2 — Experiment 2, iteration 22, signed on 2026-12-15

> **Hypothetical:** every figure is a backtest's, one of 524 portfolios tested; past returns do not
> guarantee future returns. The assistant prepared this section; the decision is the owner's alone.

**The book**: `golden_cross_recent_high`. Its control, `golden_cross_50_200`, runs beside it every
day. The commit and the freeze date are in the `FREEZE.json` of the owner's repository.

**The outcome sought**: on paper at the owner's discretion.

**The blocking items**:

1. P3 is not evidenced: no sweep with a control at each setting, and 63 days is the best age priced.
2. S3 holds in part: no random books; the cost row, the 25% cap and the fill at the close were
   chosen after results were seen; the deflated Sharpe is not computed for 524 trials.
3. P1 rests on the cost: 10 bp of slippage puts the book under its index.
4. The lead over the index comes from 2020, 2024 and 2026; at the end of 2019 the book was a third
   poorer than it.

**The reasons**, given by the owner on 2026-12-15 and written up at their request:

1. **It teaches the Lab well.** It is a very good example of how to use the Investment Lab and the
   analytics, and that is the main reason to keep it.
2. **Its logic is easy to explain and transparent.**
3. **It shows how research improves an idea.** From Experiment 1 to Experiment 2, one signal that is
   very simple to add makes the drawdowns much smaller.
4. **Its attribution is easy to understand**, and the improvement from one experiment to the other
   is clear there too.
5. **It can be very useful in certain periods.**

**The regime prediction**: the book should earn when rises are broad and led by the most traded
names, as in 2020 (+90.4% against the index's +22.3%) and 2024 (+59.6% against +24.8%). It should
lag in the rebound after a crash, as in 2009 (+4.4% against +27.9%), and it can fall more than the
index in a long fall, as in 2002 (−24.6% against −21.7%) and 2008 (−41.1% against −36.9%). Not a
forecast of which comes.

**The probation**: 12 months from the freeze date; the review on the first trading day after that
anniversary; read against the KN US Equity Core and the control.

**The bands**: a day outside one is a flag, never a reason to tune.

| Diagnostic | Band | In the backtest |
| --- | --- | --- |
| Names held | 15 to 60 | 8 to 57, median 40; inside the band on 97.6% of the struck dates |
| Invested share | 97% to 100% | struck at 99.0% |
| Cash share | at most 5% | 3.71% at most |
| One-way turnover, last 252 days | at most 6 | 2.91 a year |
| Largest weight | at most 26.5%: the cap, the band and a point | above it on 3 struck dates, by drift on sale dates: 26.9% on 2001-10-09, 27.2% and 28.2% in December 2008 |

**The kill switch**, the result that retires the book instead of tuning it:

1. A frozen input that changed and cannot be restored from `FREEZE.json`.
2. A fall since the freeze deeper than the backtest's worst, −59.6%.
3. Ten struck dates in a row outside the names band. The backtest had nine, from 2008-12-01 to
   2009-03-26, when few names had a trend: a shorter run is a flag, not a retirement.

**What the record cannot show**: twelve months on paper say whether the book behaves like its
backtest — holdings, turnover, cash, costs — not whether it has skill; a good month is not evidence.
The fills are the engine's, at the official close, not a broker's.

**Rehearsed on 2026-12-14**, in a scratch clone frozen with a sign-off that existed only there: the
frozen book, run for 2026-10-30, gave 10.18% a year, 0.323 of Sharpe and −59.6%, its control 7.14%,
0.194 and −79.2%, the published figures; 35 names held, every band inside, no flag, the record
written and the viewer opened. **Rehearsed again on 2026-12-15 for 2026-12-14, a day after the
window**, in another such clone: prices downloaded to that day, none refused; 28 names, 99.0%
invested, last struck on 2026-12-01, no flag from the book. The run exits 1, flagged, for one
reason: the Core's file ends on 2026-11-06, 38 days behind. It was a dry run, so no record was
written. **Until a newer Core file is supplied, every real run will carry that flag**, from
2026-12-22 with a second one for a membership held more than 45 days, and the book holds the last
membership the file gives. The owner chose to start on this file, on 2026-12-15.

**Sign-off.** The owner was shown the sign-off line, what it accepts and that a freeze is final, and
asked whether to start paper trading or keep only the picture at 2026-10-31. They chose to start, on
2026-12-15, and the assistant wrote the line on that answer. In this copy it is told, not repeated,
so that `promote.py` finds no signature here to freeze a book on: the owner signed it on 2026-12-15,
at their discretion.

**The first real run**, in the owner's repository, for the close of 2026-12-15: 28 names, 99.0%
invested, last struck on 2026-12-01, every band inside, no flag from the book, the viewer's checks
passed. It exits 1 for the one reason expected, the Core's file that ends on 2026-11-06. **The
record keeps the weights as last struck and the cash of the day**, so the two do not sum to one
between strikes. The record, its returns included, stays in that repository.

<!-- example: end -->
