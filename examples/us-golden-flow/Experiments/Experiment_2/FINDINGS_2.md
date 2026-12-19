# Findings — Experiment 2

> The current answer, rewritten whenever the result changes. How it was reached is
> [`JOURNAL_2.md`](JOURNAL_2.md). Every figure comes from the KaxaNuk Backtest Engine 0.68.0 and
> KaxaNuk Attribution Analysis 0.8.0, through `experiment_2_marimo.py`, run 2026-12-14 on the
> Curator's files of 2026-12-10, from empty output folders with no cache. Verify passed 123 checks;
> 4 engine runs read, none excluded. **Run three times that day, the
> last on the code as committed**: the 33 tables hold the same numbers to the last digit.
>
> **Hypothetical:** a backtest on the past prices the rule was designed on, one of 524 portfolios
> tested in this repository; past returns do not guarantee future returns.

> **Reproduced from a clean clone on 2026-12-15, on a new download: the conclusions hold.** Commit
> `e5861cb` was cloned into an empty folder and every stage ran there, from the seed to both
> experiments; this notebook passed its 123 checks, 4 engine runs read, none excluded. What moved:
>
> | Book | Sharpe, here → new download | CAGR | Worst fall |
> | --- | --- | --- | --- |
> | The rule | 0.3233 → 0.3236 | 10.18% → 10.19% | −59.59% → −59.67% |
> | Its control | 0.1945 → 0.1950 | 7.14% → 7.15% | −79.20% → −79.10% |
> | `equal_weight` | 0.2562 → 0.2551 | 7.83% → 7.81% | −58.25% → −58.58% |
> | `no_signal` | 0.0905, the same | 4.74% | −91.66% |
>
> The rule's weights moved on 35 of 374 dates, between 2001-02-01 and 2004-04-01, by at most 1.13
> points; after that the book is the same. Its selection reads +245.66 where +244.33 is published,
> its idiosyncratic return +210.51 where +208.99, its residual selection +26.37 where +26.23.
>
> Sharadar had corrected the splits, prices or volume of seven companies before 2010: ADM, APA, ASB,
> ATI, DHI, FHN and FNF1. It had also moved the first day of CELH to 2010, dropped ANSS from its
> catalogue and revised the 2026 volume of 23 others, by at most 0.5%. The figures below stay those
> of the files of 2026-12-10, which this repository holds.

**Where the tags and commits are.** Tags such as `experiment-2-e` and commits such as `e5861cb` live
in the owner's own repository, which is private; this copy has none of them.

## In short

- **The rule**: once a month, at the close, own the index members in a golden cross whose yearly
  high is 63 trading days old or less, the most traded first, 1% to 25% a name.
- **Its condition holds**: 0.323 of Sharpe against 0.194 for the same book with the golden cross
  alone, and a worst fall of −59.6% against −79.2%. It was known to be likely: a confirmation, not a
  test.
- **It beats the KN US Equity Core by little**: 10.18% a year against 7.93%, 0.323 of Sharpe against
  0.306. **Its worst fall is deeper**, −59.6% against −54.0%.
- **The lead is recent.** The book was behind the index at the end of every year from 2000 to 2019,
  and again at the end of 2021, 2022 and 2023. 2020, 2024 and 2026 make the difference.
- **The cost row decides it.** With 10 bp of slippage and 1 bp of commission the same book gave
  0.299, **under the index's 0.306**.
- **Three quarters of its excess return is known factors.** The rest, 209 points, is above zero in
  every pass and is not proof of skill.
- **What came next**: the gate in `Paper_Trading/BITACORA.md`, which its owner signed on 2026-12-15,
  at their discretion.

**The hypothesis is [`BLUEPRINT_2.md`](BLUEPRINT_2.md), iteration 22** (commit `ea9b1a7`, before the
code). It replaces iteration 21, at the tag `experiment-2-rising-average`.

## The books

| Book, 1999-12-31 to 2026-10-30, \$0.0075 a share, slippage included | CAGR | Volatility | Sharpe | Max DD |
| --- | ---: | ---: | ---: | ---: |
| **The rule, `golden_cross_recent_high`** | **10.18%** | 25.12% | **0.323** | **−59.6%** |
| The control, `golden_cross_50_200` | 7.14% | 26.11% | 0.194 | −79.2% |
| `equal_weight`, the rule's names | 7.83% | 22.54% | 0.256 | −58.2% |
| `no_signal`, the most traded members | 4.74% | 29.63% | 0.090 | −91.7% |
| KN US Equity Core | 7.93% | 19.19% | 0.306 | −54.0% |
| `SPY` | 7.89% | 19.22% | 0.303 | −55.2% |

`Backtest/summary.csv`, `Backtest/benchmarks.csv`. \$1,000,000 ends at \$14.78 million, the Core's
at \$8.33 million. Every CAGR and Sharpe is the engine's, and reads slightly low, the index's
with the book's, so the comparisons stand.

## Predictions

| # | Prediction | Result | Holds? |
| --- | --- | --- | --- |
| **1** | **The recent high earns its place**: (a) Sharpe at least 0.01 above the control; (b) a worst fall no more than a point deeper | (a) +0.129; (b) 19.6 points shallower | **yes** |
| 2 | Lead, the probe reproduced | 0.3233, 10.18%, −59.6% against 0.323, 10.18%, −59.6% | yes |
| 3 | Lead, the size: the rule against `equal_weight` | +0.067 of Sharpe, +2.35 points a year, 1.3 points deeper | ahead of equal weight |
| 4 | Lead, the falls | *The falls*, below | **better than the control in three of four; better than the index in one** |
| 5 | Lead, the attribution's three limbs above zero | +244.33, +208.99, +26.23 | yes |

`Backtest/condition.csv`, `predictions.csv`, `probe.csv`, `counterfactuals.csv`. **Prediction 1 says
the result survives the final settings, and no more**: the same pair had passed it twice at other
prices and costs. The rule beat the control in 52.2% of months: its edge is in how little it lost in
the falls and in a few strong years, not in winning often.

**On the claims**: claim 1, the trend filter, is Experiment 1's and does not move. Claim 2, the rank
by traded value, is confirmed against its own control only, at a 25% cap. Claim 3, the construction,
holds in part: this book has no sector limit and lets a name reach 25%.

## The falls, and when the lead was earned

| Year | The rule | The control | KN US Equity Core |
| --- | ---: | ---: | ---: |
| 2000 | −27.2% | −39.8% | −10.5% |
| 2002 | −24.6% | −38.9% | −21.7% |
| 2008 | −41.1% | −44.8% | −36.9% |
| **2009, the rebound** | **+4.4%** | +6.0% | **+27.9%** |
| 2022 | −16.2% | −25.0% | −20.0% |
| 2020 | +90.4% | +89.0% | +22.3% |
| 2024 | +59.6% | +48.0% | +24.8% |
| 2026, to October 30 | +60.6% | +25.9% | +11.6% |

`Backtest/calendar_years.csv` holds every year; 2002, 2008, 2009 and 2022 were named before the run.
**The rule beats the Core in 13 of the 27 calendar years**, 2026 counted to October 30.

**The value of the book over the Core's**, from `Backtest/daily_values.csv`: 0.80 at the end of
2002, 0.66 at the end of 2009, 0.60 at the end of 2012, 0.69 at the end of 2019, 1.08 at the end of
2020, 0.97 at the end of 2023, 1.24 at the end of 2024 and 1.77 at the end of the window. **Anyone
who had stopped in 2019 would have seen a book a third poorer than its index.** Its worst fall ran
from 2000-03-27 to 2002-07-23, and the peak before it was not passed again until 2014-11-12, more
than fourteen years later.

## Where each signal earned: the market cycle

Read on 2026-12-15 from `Backtest/daily_values.csv` and `Attribution/factor_model_by_year_*.csv`; no
new run. **These cuts were chosen after the results were seen, and a low is known only afterwards**:
they describe the book and are no rule to trade on.

A bear market is a close of the Core 20% or more under its last peak; it ends at its lowest close,
once the Core is 20% above it. There are seven. Days of each stage chained, as a yearly rate:

| Stage | Trading days | The rule | The control | KN US Equity Core | The rule ahead of the Core |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bear market, peak to low | 978 | −50.4% | −59.0% | −51.1% | 6 of 7 |
| First 6 months after the low | 691 | 63.4% | 66.7% | 85.9% | 2 of 7 |
| Months 7 to 12 | 499 | 43.8% | 37.7% | 28.5% | 3 of 4 |
| After the first year | 4,522 | 19.5% | 19.3% | 15.8% | — |

A stage is cut when the next bear market begins, so only four lows reach month 7. The 58 days before
March 2000 are left out.

- **It misses the first bounce.** After March 2009 it made 14.0% in six months and the Core 52.8%.
  March 2020 is the exception: 89.7% against 48.6%.
- **It leads once leaders are established**, from the seventh month on. Over the whole first year
  after each low, overlapping years included, it was ahead after 5 of the 7.
- **After a strong rally the answer depends on the ruler.** By the Core's return over the previous
  12 months, in quarters from the weakest to the strongest, its mean lead a month is −0.19, +0.78,
  +0.63 and +0.10 points: it fades once the Core has risen more than 20%. By the previous 36 months,
  in thirds, it is +0.06, +0.41 and +0.63, with no fading. Only one of those groups is two standard
  errors from zero, and seven such cuts were looked at.
- **The recent high is a brake.** It lost less than the golden cross alone in six of the seven bear
  markets, the seventh a tie, and 0.74 of its 0.78 log points over the control were earned there.
  The worst bear market for it was the first: −48.7% against the Core's −31.1%.
- **The lead is rare.** It beat the Core in 51% of 322 months. The monthly leads add to 91 points;
  without the best five months, 6.
- **It moves with the index but not only with it**: a monthly correlation of 0.76, and 0.11 between
  its lead and the Core's return. **No combination with another book has been priced.**

**By period**, the rule's yearly factor contributions added up, in points:

| Period | Total | Market and beta | Momentum | Technology | Other sectors | Size, value, residual volatility | Idiosyncratic |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2000 to 2002 | −70.7 | −60.8 | +9.3 | +3.7 | −2.6 | −4.4 | −16.0 |
| 2003 to 2007 | +65.6 | +49.3 | +12.5 | −2.3 | 0.0 | +2.4 | +3.7 |
| 2008 to 2009 | −36.9 | −8.5 | **−28.6** | −0.2 | +2.4 | −6.1 | +4.0 |
| 2010 to 2019 | +143.1 | +123.0 | +12.9 | +11.5 | −3.5 | −8.0 | +7.3 |
| 2020 to 2022 | +83.3 | +23.0 | +1.0 | +8.0 | +4.3 | +9.5 | **+37.6** |
| 2023 to 2026 | +137.0 | +55.5 | +24.1 | +18.6 | −9.6 | +0.5 | **+47.9** |

The missed rebound is momentum: −30.5 points in 2009 alone. Until 2019 the idiosyncratic part was
about nothing; since 2020 it is 85 of 220 points, and 2020, 2024 and 2026 hold all of it.

## The book

| | The rule | Its control |
| --- | ---: | ---: |
| One-way turnover a year | 2.91 | 2.20 |
| Orders a year | 413 | 353 |
| Median order | \$9,795 | \$5,154 |
| Commission over the window | \$36,774 | \$16,129 |
| Cash a day: mean, largest | 2.06%, 3.71% on 2000-03-15 | 2.13%, 4.31% on 2000-03-15 |

`Backtest/tradeability.csv`, `turnover_and_costs.csv`, `cash.csv`, and the run's log.

- **Names**: 323 target dates and 51 sale dates shared by the four books; 8 to 57 names held, median
  40; 15 to 60 on 97.6% of the dates; the cap binds on 12.7% of them.
- **Concentration**: the largest struck weight is 28.2%, on 2008-12-31, a sale date on which the
  name had drifted above the cap. The three largest names hold 26.9% on the median date and 65.3% on
  2009-01-05.
- **The thin book**: 8 names on 2009-01-05, the day UST1, 24.7% of the book, was sold for a merger.
- **Exits on a last priced day**: 42, every one an acquisition or a merger, so the day of hindsight
  the sale needs bought nothing a trader would not have known.
- **Capacity**, at 1% of a name's 63-day traded value: **\$3.3 million for the worst trade**, \$40.3
  million for the 1st percentile. At 5%, \$16.3 million for the worst.
- **Sectors**: technology is 51.4% of the book on average in 2025 and 64.5% in 2026, by today's
  labels.

## What attribution says

Linked, in points of compounded return over the bill, 2000-01-03 to 2026-10-30; the factor model
covers 97.9% of the rule's weight and is provisional.

| Layer | The rule | Its control | `equal_weight` | `no_signal` |
| --- | ---: | ---: | ---: | ---: |
| Total excess return | 812.87 | 316.37 | 403.21 | 118.92 |
| **Factors** | **603.88** | 229.07 | 387.86 | 101.56 |
| — market | 581.28 | 343.08 | 401.90 | 220.86 |
| — technology | 118.28 | 69.16 | 65.21 | 54.32 |
| — momentum | 106.84 | 54.00 | 57.83 | 46.92 |
| — size | 45.90 | 18.90 | 40.97 | 0.27 |
| — beta | −118.54 | −164.70 | −81.17 | −162.21 |
| — residual volatility | −58.19 | −32.29 | −46.02 | −11.56 |
| — value | −39.94 | −25.88 | −13.60 | −17.37 |
| **Idiosyncratic** | **+208.99** | +87.30 | +15.35 | +17.35 |
| First cut, Brinson-Fachler by KN sector: allocation | −14.23 | −124.14 | −47.87 | −183.18 |
| — selection | **+244.33** | −75.80 | +127.94 | −71.15 |
| — interaction | +181.14 | +114.70 | −78.48 | −28.37 |
| Third pass, on the residual: selection | **+26.23** | +3.98 | +11.97 | +19.84 |

`Attribution/factor_model.csv`, `brinson_fachler.csv`, `brinson_fachler_residual.csv`. The first
cut's benchmark reconciles with the Core's own returns, 7.90 against 7.83 points a year.

**What it says.** Three quarters of the book's excess is exposure to known factors, the market
first, then technology and momentum. **The sectors it leans into earn it nothing** (allocation
−14.23); the names inside them do. Of the idiosyncratic 209 points, most disappear when the same
names are held equally (15), so **the residual comes with the sizing by traded value**, and the
third pass's selection is small beside it.

**What it does not say.** No random books and no shifted entries were priced, so nothing here
separates picking from luck, and no t statistic is read against 524 trials. The deflated Sharpe is
not computed.

## The gate

| | Criterion | Reading |
| --- | --- | --- |
| P1 | Beats the benchmarks and its control | **passes**, by 0.017 of Sharpe over the Core and 0.129 over the control; a margin 10 bp of slippage erases |
| P2 | Idiosyncratic alpha in both layers | **passes on the attribution's limbs**: +244.33, +208.99, +26.23; no random books |
| P3 | Survives perturbation | **not evidenced**: no sweep in this version, and the ages priced earlier say the result weakens on both sides of 63 days |
| 4 | Costs and capacity stated | yes |

Soundness, S1 to S5, is read in `Paper_Trading/BITACORA.md`. The owner signed the outcome on
2026-12-15: on paper at their discretion.

## The trial count

**516 in this experiment and 524 in the repository.** 362 of the 516 are Experiment 1's earlier
versions, which this count has always carried. `RESULTS.md` has the chain.

**By idea, ten**: Experiment 1's golden cross and the nine of this experiment's 22 iterations, where
an iteration that only moves a setting is not a new idea. `RESULTS.md` lists them.

## Caveats

1. **Three settings were chosen after results were seen**: the cost row, the 25% cap and the fill at
   the close. The cap is the best of the four priced.
2. **The 63 days are a peak, not a plateau.** 21, 63 and 126 days gave 0.269, 0.321 and 0.271 at a
   flat 5 bp in iteration 14; at the close and 15 bp, 42 days gave 0.232 and 63 gave 0.280.
3. **The slippage charged is small.** The owner's cost is \$0.0075 a share in all: \$0.005 for the
   broker's commission and \$0.0025 for slippage. The engine charges the sum as a commission, with
   its own slippage setting at zero. Over the window it comes to about 1.1 bp of the dollars traded,
   0.4 of them the slippage, and to about 0.4 bp in all in 2026, because a cost per share weighs
   less as prices rise (from the `commissions`, `orders` and `daily_weights` sheets of the rule's
   workbook, exits valued at the close before). Every order fills at the official close; market
   impact, a minimum a ticket and taxes are not modelled.
4. **The commission is slightly overstated**, against the book. The figures above carry it.
5. **The recent high has no published evidence in this library.** It is the owner's idea.
6. **The index's history before its live date is a backtest of its own rules**, and attribution
   reads today's sector map.
