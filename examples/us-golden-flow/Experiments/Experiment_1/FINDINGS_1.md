# Findings — Experiment 1

> **Latest valuable results only.** This file is rewritten when a result changes, not appended to —
> the running history is in [`JOURNAL_1.md`](JOURNAL_1.md), and the hypothesis this tested is in
> [`BLUEPRINT_1.md`](BLUEPRINT_1.md).
>
> **[`../../RESULTS.md`](../../RESULTS.md) is compiled from this file.** When a finding here
> changes, change it here first, then update the summary.

<!-- example: begin -->

> The current answer, rewritten whenever the result changes. How it was reached is
> [`JOURNAL_1.md`](JOURNAL_1.md). Every figure comes from the KaxaNuk Backtest Engine 0.68.0 and
> KaxaNuk Attribution Analysis 0.8.0, through `experiment_1_marimo.py`, run 2026-12-14 on the
> Curator's files of 2026-12-10, from empty output folders with no cache. Verify passed 64 checks;
> 4 engine runs read, none excluded. **Run three times that day, the
> last on the code as committed**: the 23 tables hold the same numbers to the last digit.
>
> **Hypothetical:** a backtest on the past prices the rule was designed on, one of 524 portfolios
> tested in this repository; past returns do not guarantee future returns.

> **Reproduced from a clean clone on 2026-12-15, on a new download: it stays falsified.** Commit
> `e5861cb` was cloned into an empty folder and every stage ran there; this notebook passed its 64
> checks, 4 engine runs read, none excluded. What moved:
>
> | Book | Sharpe, here → new download | CAGR | Worst fall |
> | --- | --- | --- | --- |
> | The rule | 0.2071 → 0.2072 | 7.16%, the same | −76.37% → −76.40% |
> | `no_cross` | 0.1262, the same | 5.59% | −89.85% |
> | `equal_weight` | 0.1476 → 0.1477 | 5.35% → 5.36% | −71.08% → −71.04% |
> | `no_sector_cap` | 0.1986 → 0.1991 | 7.23% → 7.25% | −79.25% → −79.18% |
>
> Sharadar had corrected the splits, prices or volume of seven companies before 2010: ADM, APA, ASB,
> ATI, DHI, FHN and FNF1. It had also moved the first day of CELH to 2010, dropped ANSS from its
> catalogue and revised the 2026 volume of 23 others, by at most 0.5%. The figures below stay those
> of the files of 2026-12-10, which this repository holds.

**Where the tags and commits are.** Tags such as `experiment-1-two-cost-rows` and commits such as
`e5861cb` live in the owner's own repository, which is private; this copy has none of them.

<!-- example: end -->

## Status

**Until the first run, *Not yet run*.** After it: one line saying whether the rule beat the
benchmark and its control by what the blueprint required, and which outcome of the gate below it
reads as — a success is necessary for graduation, not sufficient. Then **the claim it moved**: the
claim of `OBJECTIVE.md` the blueprint named, and the status it reached — or why it reached none.

<!-- example: begin -->

- **The rule**: once a month, at the close, own the index members in a golden cross, the 50-day
  average above the 200-day, the most traded first, 1% to 20% a name and no sector above half.
- **It stays falsified.** The golden cross beats the same book without it over the window, 0.207 of
  Sharpe against 0.126, but the limb that failed before, two of three sub-periods, was not priced
  again and its last reading stands.
- **It loses to the KN US Equity Core**, 0.207 against 0.306, with a worst fall of −76.4% against
  −54.0%.
- **What it left**: Experiment 2 kept the cross and the ranking and added the recent high. This rule
  stays the yardstick.

**The hypothesis is [`BLUEPRINT_1.md`](BLUEPRINT_1.md)** (commit `ea1905b`, before the code): the
same rule as the version it replaces, at the tag `experiment-1-two-cost-rows`, bought at the close
with a cost of \$0.0075 a share, \$0.005 of commission and \$0.0025 for slippage, so both
experiments are priced alike.

<!-- example: end -->

## The gate

**Two layers, read in order, each row with its evidence: a row without evidence does not hold.**
The gate is `Paper_Trading/BITACORA.md`'s; this section reads it for this experiment, at each
pricing the blueprint or the owner named, and says which pricing the reading stands on.

**Soundness — is the experiment done correctly?**

| # | Soundness criterion | Evidenced by | Holds? | The evidence here |
| --- | --- | --- | --- | --- |
| S1 | **No survivorship bias** | the point-in-time universe: departed names kept in the seed, the security master, the usable date | holds, or does not | the figure, file or section that shows it |
| S2 | **No look-ahead** | signals lagged, next-open fills, the blueprint's rule and predictions registered before any result | | |
| S3 | **No overfitting** | the trial count published, the sweep read as a curve, the control and the random books priced, the sealed period kept or opened once | | |
| S4 | **Costs and capacity stated** | turnover, commission, slippage, cash, and every assumption the engine does not model | | |
| S5 | **Reproducible** | the pipeline ran from a working copy whose data folders were emptied first, every Verify passing | | |

**Performance — does it earn its place?**

| # | Performance criterion | Holds? | The evidence here |
| --- | --- | --- | --- |
| P1 | Beats the benchmarks and its control on risk-adjusted return, over the whole window | | |
| P2 | Attribution shows idiosyncratic alpha in both layers | | |
| P3 | Conclusions survive parameter perturbation | | |

A criterion that needs a run excluded by name reads *not evidenced*, which is not *holds*.

**The outcome, one of four:**

- **Graduates** — every soundness and performance criterion holds, and the owner signs it off in
  `BITACORA.md`: the book is frozen and paper traded.
- **Sound and regime-dependent** — every soundness criterion holds; performance fails over the
  whole window but holds in named periods. Name the periods where it earned and where it failed,
  against its control and its benchmarks, and the condition that tells them apart as far as the
  evidence goes. It may go to paper on probation, on the owner's sign-off, as `BITACORA.md` says;
  paper alone never sends it to production. Otherwise it may be paired with another signal in a
  later experiment, or used at a portfolio manager's discretion — the decision, and its risk, are
  theirs. Never a recommendation.
- **On paper at the owner's discretion** — a performance criterion does not hold, and the owner puts
  the book on paper anyway, the rows that do not hold and their reasons written in `BITACORA.md`.
- **Not sound** — a soundness criterion fails: no conclusion is drawn; fix it and run again.

The sign-off stays a person's name and date. The assistant never decides a gate: it reads each row
from its evidence and says which outcome the rows describe.

<!-- example: begin -->

| | Criterion | Reading |
| --- | --- | --- |
| P1 | Beats the benchmarks and its control | **fails**: under both benchmarks |
| P2 | Idiosyncratic alpha in both layers | **fails**: selection −105.16 |
| P3 | Survives perturbation | not evidenced: no sweep in this version |
| 4 | Costs and capacity stated | yes |

**No sign-off is sought for this book.**

<!-- example: end -->

## The predictions, evaluated

**Every prediction in the blueprint gets a row, including the ones that were wrong.** A falsified
prediction is worth more than a correct one: it says something about the strategy that nobody knew,
and it cost one run to find out.

| # | Prediction | Outcome | What it changed |
| --- | --- | --- | --- |
| 1 | as written in the blueprint | confirmed or falsified, with the number | what is now understood differently |

<!-- example: begin -->

| # | Prediction | Result | Holds? |
| --- | --- | --- | --- |
| **1** | **The cross earns its keep**: 0.03 of Sharpe and 0.5 points of CAGR over the control | +0.081 and +1.57 points over the window; the sub-period limb not priced | **over the window, yes; the experiment stays falsified** |
| 2 | The cross controls the drawdown | −76.4% against −89.8%; volatility 24.64% against 27.98% | **yes** |
| 3 | Traded value does not beat equal weight by more than 0.03 | it does, by 0.059 | **no** |
| 4 | The sector cap is a risk limit: volatility and drawdown lower, Sharpe within 0.03 | 24.64% against 26.05%; −76.4% against −79.3%; +0.008 | **yes** |
| 5 | Lead: beats both benchmarks on Sharpe | 0.207 against 0.306 and 0.303 | **no** |

The rule beat its control in 54.0% of months, and the two share 63.0% of their weight on the mean
date.

<!-- example: end -->

## The book, priced by the engine

Record the date of the last full re-run from a wiped working copy, the engine version, and the
window. Then the book against every benchmark it reports against, and against the control its
blueprint names, on the rule's own rebalance dates: CAGR, volatility, Sharpe, Sortino, maximum
drawdown — at every cost row the blueprint names, with the commission, the slippage and the cash
interest the engine charged and paid, and every sub-period, each priced from its first rebalance
date. **Say what the cost holds and what it comes to in basis points**, commissions over dollars
traded, and what the book earns under a dearer one. Name the runs excluded by name, and the cash
rate Sharpe ratios are measured in excess of.

<!-- example: begin -->

| Book, 1999-12-31 to 2026-10-30, \$0.0075 a share, slippage included | CAGR | Volatility | Sharpe | Max DD |
| --- | ---: | ---: | ---: | ---: |
| **The rule, `golden_cross_50_200`** | **7.16%** | 24.64% | **0.207** | **−76.4%** |
| The control, `no_cross` | 5.59% | 27.98% | 0.126 | −89.8% |
| `equal_weight`, the rule's names | 5.35% | 22.32% | 0.148 | −71.1% |
| `no_sector_cap` | 7.23% | 26.05% | 0.199 | −79.3% |
| KN US Equity Core | 7.93% | 19.19% | 0.306 | −54.0% |
| `SPY` | 7.89% | 19.22% | 0.303 | −55.2% |

`Backtest/summary.csv`, `Backtest/benchmarks.csv`. Every CAGR and Sharpe is the engine's, and
reads slightly low, the index's with the book's, so the comparisons stand.

### Against the replaced versions

Same rule, other fills and costs. At a flat 15 bp a side and the open the rule gave 0.186, 6.64% and
−78.0%, its control 0.120; at the two earlier cost rows, 0.141 and 0.205. The reading is the same in
each: above its control, under the index.

<!-- example: end -->

## What the book is, structurally — and can a person trade it?

Rebalance frequency, orders and turnover, holdings, concentration, invested share, and any
structural tilt — each with a reading of what a bad value would have meant, and whether a person
could follow the book by hand at a broker.

<!-- example: begin -->

| | The rule | Its control |
| --- | ---: | ---: |
| One-way turnover a year | 2.27 | 0.81 |
| Orders a year | 364 | 202 |
| Median order | \$5,696 | \$2,416 |
| Commission over the window | \$18,330 | \$4,577 |

18 to 58 names, median 43; the 20% cap binds on 17.0% of the dates and the sector cap on 17.6%. Cash
averages 1.63% a day, 3.49% at most, on 2008-09-29. **Capacity** at 1% of a name's 63-day traded
value: \$6.3 million for the worst trade, \$71.3 million for the 1st percentile. The rule sold 35
names on their last priced day, all acquisitions or mergers; the control also sold two bankruptcies
there, WCOEQ and LEHMQ, which the day of hindsight may have helped.

`Backtest/tradeability.csv`, `Backtest/exits.csv`, and the run's log.

<!-- example: end -->

## The trial count

How many variants were ranked to reach the book above, and every run excluded by name with its
reason, as `Backtest/excluded_runs.csv` lists them. `RESULTS.md` compiles this: a reader cannot
discount a best-of-N result without knowing N, and soundness criterion S3 says whether the deflated
figure was also computed.

<!-- example: begin -->

**370 in this experiment and 524 in the repository.** `RESULTS.md` has the chain.

<!-- example: end -->

## The sealed period

Whether this rule was confirmed on the sealed period, and what it showed there beside the
development period's figure; or that the period stayed sealed, or that the strategy keeps none,
and why. `RESULTS.md` keeps every opening: a second look at the same dates is a trial, not a
confirmation.

<!-- example: begin -->

**None.** Experiment 1 ran over the whole window before the template kept a sealed period, at
example 2.1.0. Its evidence out of sample is paper trading.

<!-- example: end -->

## Attribution — is this the signal, or a factor exposure wearing its name?

Brinson-Fachler: allocation, selection, interaction. The factor model: factor against idiosyncratic.
State the window, which is bound by the supplied files' coverage and is usually shorter than the
backtest.

**What it settles**, and **what it does not** — naming the counterfactual book that would settle
what is left: the same holdings with the signal off, positions equalised, a random draw at the same
sizes, entry dates shifted.

**When this experiment improves on another**, put both rules and both controls in one table, over
the same window and factor files, and say where the gain landed: in factors or in the residual.

**Where in the market cycle it earned**, if the owner asks: from the daily values already priced,
with the number of cuts looked at, and said to be a description chosen after the results.

<!-- example: begin -->

Linked, in points of compounded return over the bill; the factor model covers 98.4% of each book and
is provisional.

| Layer | The rule | Its control | `equal_weight` | `no_sector_cap` |
| --- | ---: | ---: | ---: | ---: |
| Total excess return | 318.92 | 173.37 | 162.08 | 326.53 |
| Factors | 256.99 | 144.34 | 188.99 | 239.37 |
| **Idiosyncratic** | **+61.94** | +29.03 | −26.91 | +87.16 |
| First cut: allocation | −55.60 | −111.02 | −62.74 | −112.38 |
| — selection | **−105.16** | −85.53 | −171.47 | −86.22 |
| — interaction | +78.06 | −31.70 | −5.33 | +123.52 |
| Third pass, on the residual: selection | −1.73 | +15.01 | −19.60 | +2.37 |

`Attribution/`. Four fifths of the rule's excess is factors. It loses to the Core both in the
sectors it leans into and in the names it picks inside them. The first cut's benchmark reconciles,
7.90 against 7.83 points a year.

<!-- example: end -->

## What is open, ranked

The single highest-value run outstanding, and what it would settle.

<!-- example: begin -->

Nothing here: this rule stays the yardstick, and Experiment 2 took its open question, a faster exit.

<!-- example: end -->

## Caveats

| # | Caveat | Effect |
| --- | --- | --- |
| 1 | what a reader must know before quoting a number above | what it does to that number |

<!-- example: begin -->

1. **The sector map is today's**, used for every date: a small look-ahead the blueprint names.
2. **The fill and the cost row were chosen after earlier results were seen**, and the slippage
   charged, \$0.0025 a share, is small; every order fills at the official close.
3. **The commission is slightly overstated**, against the book.
4. **The signal is slow**: the book fell three quarters from its peak.

<!-- example: end -->
