# Objective

> **Step 1 of 8, with `Bibliotheca/`.** One idea, one objective, and the claims inside it with
> their status. The first thing a reader reads and the last thing that changes: a change here means
> a *different* strategy, not a better version of this one.
>
> **Write it before any paper is read, and before anything is measured.** The claims table is a set
> of predictions; a claim written after the reading, or added after a result, is an observation
> wearing a hypothesis's clothes.
>
> In a new strategy, everything in italics below is guidance: replace it, keep the plain text,
> then delete this blockquote.
>
> **Once an experiment reports**, the first four sections carry the answer for somebody who was not
> there, in plain words and with drawings, SVG text in `.assets/`; the terms, the claims and their
> evidence come after them.

<!-- example: begin -->

**Build a portfolio of large US stocks that anyone can explain in one sentence, and find out how
much of its return is the idea and how much is just the market.**

The sentence: **once a month, own the stocks that are rising and whose yearly high is recent, and
put more money in the ones that trade the most.**

## The main idea

![Three questions: is it rising, is its high fresh, how much is it traded](.assets/the_idea.svg)

The name is the idea: **golden** for the golden cross, **flow** for the dollars that change hands.

## Why it should work

| The piece | The logic | What the evidence says |
| --- | --- | --- |
| **It is rising** | News takes time to reach prices, and large investors take time to build a position. A stock that is rising can keep rising, and one in a downtrend never gets in | **In favour**, but studied on futures and asset classes, not on single stocks |
| **Its high is fresh** | Averages are slow: a stock can fall for months while they still say *rising*. With no new high in about three months, it is let go | The owner's idea; no study here supports it. **Our own backtest does** |
| **It trades a lot** | Money goes where the market is active, and where it is easy to buy and sell | **Against**: across the whole market, the most traded stocks have earned less. It helped here, and why is not known |
| **It is simple** | Each piece has to beat the version without it, so when the strategy fails we can say which part failed | The way we work, not a result |

The logic is why we tested it, not proof that it works. The studies, for and against, are under each
claim below.

## One month, step by step

![From 690 stocks to 284 that pass both questions to 35 owned](.assets/one_month.svg)

The last stock in was PFE, at 1.04%; the next, FCX, stayed out because it would have been under 1%.
Of the 29 stocks held the month before, 16 were sold and 22 new ones bought
([`JOURNAL_2.md`](Experiments/Experiment_2/JOURNAL_2.md), 2026-12-14).

## Does it work?

![Sharpe ratio and worst fall as each piece is added](.assets/what_each_piece_added.svg)

**In the backtest each piece helped, and the result ends a little ahead of the index.**

| 1999-12-31 to 2026-10-30, after commissions | A year | Sharpe | Worst fall |
| --- | ---: | ---: | ---: |
| **The strategy** | **10.18%** | **0.323** | **−59.6%** |
| Its control, without the recent high | 7.14% | 0.194 | −79.2% |
| KN US Equity Core, the index | 7.93% | 0.306 | −54.0% |

*Hypothetical: a backtest on the past prices the strategy was designed on, one of 524 portfolios
tested. Past returns do not guarantee future returns. This is research, never investment advice.*

[`FINDINGS_2.md`](Experiments/Experiment_2/FINDINGS_2.md). Sharpe is the return above cash for each
unit of risk; the control is the same book with one piece removed. **Four things to know before
liking these results:**

1. **The edge over the index is small and depends on the cost.** With a tenth of a percent lost on
   each trade, the Sharpe is 0.299, under the index's 0.306.
2. **The lead is recent.** At the end of 2019 the book was a third poorer than the index, and it was
   behind again at the end of 2021, 2022 and 2023.
3. **It falls harder than the index**, and took until November 2014 to pass its peak of March 2000.
4. **It is the best of 524 tries**, and its cost, its 25% limit and its closing price were set after
   results were seen.

## The rule, part by part

| Part | What it is | Why |
| --- | --- | --- |
| The stocks it may own | the members of the KN US Equity Core index on each date, those that later disappeared included | a test on today's members only would have deleted every failure |
| The trend | the 50-day average price above the 200-day average: the **golden cross** | the stock has been rising |
| The recent high | the highest price of the last 252 trading days was made 63 trading days ago or less | the last high is fresh: the cross alone can hold a stock for months after it turned |
| The size | in proportion to the dollars traded over the last 63 days, 1% to 25% a stock when bought; a price can carry it higher | money goes where it can be bought and sold easily |
| The day | the first trading day of the month, at the close, on what was known the day before | the order can be sent before the price it fills at |
| The band | a stock whose target moved half a point or less is left alone | trading less costs less |
| The cash | 99% invested, 1% held back | the engine needs cash to pay for each trade |

### How it was found

Two experiments, each with its hypothesis written and saved before its code.

- **Experiment 1**, the golden cross alone, is the yardstick. It beats the same book without it and
  loses to the index. It is falsified.
- **Experiment 2** looked for a better trend condition in twenty-two attempts. The fifth found the
  recent high. The later ones added switches, filters and a special book for market panics, and each
  was taken away again. **The final version is the simple one that was left.**

### What it costs

Each trade pays \$0.0075 a share: \$0.005 for the broker's commission and \$0.0025 for slippage, the
difference between the price expected and the price paid. Over the window the book paid \$36,774 on
a first \$1,000,000, about a hundredth of a percent of what it traded. The slippage part is small: a
real order could cost more.

### Is it skill?

**Nobody can say yet.** Three quarters of its return above cash is what known factors explain: the
market first, then technology and momentum. The rest, 209 of 813 points, is above zero in every pass
of the attribution, and no test was run that survives 524 tries. Paper trading will show whether the
book behaves like its backtest; a year of it cannot show skill either.

### The five ways a backtest lies

| The lie | What was done | What is still open |
| --- | --- | --- |
| **Survivors only** | the index as it was each day, dead companies kept | the last day of each one is not audited |
| **Seeing the future** | every signal is read the day before the trade; the hypothesis is saved before the code | selling a stock on its last priced day needs one day of hindsight; all 42 such sales were mergers |
| **Trying until it works** | every try counted and published; a control on the same dates | no sweep and no deflated Sharpe |
| **Ignoring costs** | commission and a small slippage a share inside the engine; trades, turnover and capacity stated | a larger slippage, and the order's own effect on the price |
| **Bad data** | a review before any experiment; names with faults excluded by name | what nobody thought to check |

### Where every number comes from

`Universe/` lists every stock the index ever held → `Data/` downloads prices and computes the
signals → each experiment's notebook builds the book, the KaxaNuk Backtest Engine prices it and
Attribution Analysis explains it → `FINDINGS_N.md` → [`RESULTS.md`](RESULTS.md) → this file. There
is one simulator and no second opinion to pick from.

## The claims inside the idea

The main idea as it was first written: *own the KN US Equity Core stocks the market is trading most,
while their trend is up, in proportion to what they trade*, with no stock above a fifth and no
sector above half. The recent high, the 25% limit and the end of the sector limit came later, on the
owner's word. Claims 1 to 3 keep the first wording, because that is what was tested first.

They are tested separately and **their status is not the same.**

| | Claim | Status |
| --- | --- | --- |
| **1. The signal** | Holding only members in a confirmed uptrend — the golden cross — produces a better book than the same rule without it | **falsified**, as `BLUEPRINT_1.md` words it. Over the window the cross beats its control, 0.207 of Sharpe against 0.126; it had done so in only 1 of 3 sub-periods where 2 were asked, which was not priced again, and it loses to the index's 0.306 ([`FINDINGS_1.md`](Experiments/Experiment_1/FINDINGS_1.md)). In sample |
| **2. The sizing** | Ranking and weighting by 63-day traded value, inside the 20% and 1% bounds, tilts capital toward what the market is buying, and that is worth return | **confirmed against its control only**: 0.207 against 0.148 for the same names equally weighted in Experiment 1; 0.323 against 0.256 in the final version, at a 25% bound ([`FINDINGS_2.md`](Experiments/Experiment_2/FINDINGS_2.md)). In sample |
| **3. The construction** | A trend filter is a value-trap screen — a falling stock can never enter — and the bounds guarantee no name above 20%, none below 1% and no KN sector above 50% | **true by construction on the targets in Experiment 1; in part in the final version**: the trend and the 1% hold, the 20% and the sector limit were dropped |

Status vocabulary: **untested** · **measured** (no book has been run) · **falsified** · **confirmed
as a book** (it beats its benchmarks) · **confirmed as a factor** (attribution assigns it the
return) · **unexplained** (a book, not a factor) · **true by construction** · **confirmed against
its control only**.

### Claim 1 — the signal

**The question that settles it:** does the book beat the same rule with the golden cross switched
off, on the same dates, by the margins the blueprint fixes before the run?

**What the library says.** Trend rules earn their keep by cutting falls more than by adding return:
[Faber](Bibliotheca/Papers/Faber_2007_Quantitative_Approach_To_Tactical_Asset_Allocation.md),
[Hurst, Ooi &
Pedersen](Bibliotheca/Papers/Hurst_Ooi_Pedersen_2017_Century_Of_Evidence_On_Trend_Following.md) and
[Moskowitz, Ooi & Pedersen](Bibliotheca/Papers/Moskowitz_Ooi_Pedersen_2012_Time_Series_Momentum.md),
all on asset classes or futures, not single stocks. A faster exit has support in a neighbouring
case: a stop on the losers of a momentum book ([Han, Zhou &
Zhu](Bibliotheca/Papers/Han_Zhou_Zhu_2016_Taming_Momentum_Crashes.md)). **Against it:** a
moving-average rule found to work is the best of many tried ([Sullivan, Timmermann &
White](Bibliotheca/Papers/Sullivan_Timmermann_White_1999_Data_Snooping_Technical_Trading_Rules.md));
an exit loses where prices recover ([Kaminski &
Lo](Bibliotheca/Papers/Kaminski_Lo_2014_When_Do_Stop_Loss_Rules_Stop_Losses.md)); and after a panic
a trend filter misses the rebound ([Daniel &
Moskowitz](Bibliotheca/Papers/Daniel_Moskowitz_2016_Momentum_Crashes.md)).

**What the runs found.** The cross controls falls: −76.4% against −89.8% without it. The recent
high, tested in Experiment 2 against the cross alone, controls them more: −59.6% against −79.2%,
with 0.129 more of Sharpe. And the rebound is missed, as the notes warn: +4.4% in 2009 against the
index's +27.9%. The recent high is the owner's idea; no note here supports it.

### Claim 2 — the sizing

**The question that settles it:** does the rule's own selection, weighted by traded value, beat the
same selection equally weighted?

**What the library says.** The most traded names *underperform* across the whole market
([Amihud](Bibliotheca/Papers/Amihud_2002_Illiquidity_And_Stock_Returns.md), [Ibbotson, Chen, Kim &
Hu](Bibliotheca/Papers/Ibbotson_Chen_Kim_Hu_2013_Liquidity_As_An_Investment_Style.md)). The sizing
goes against that evidence, and the contradiction is kept visible.

**What the runs found.** It beats equal weight in both experiments, and in the final version most of
the return no factor explains comes with it: 209 points against 15 for the same names held equally.
Why is not known. Against random draws it is not evidenced.

### Claim 3 — the construction

True by construction: a stock that is falling cannot pass the cross, so no valuation model is needed
([Asness, Moskowitz &
Pedersen](Bibliotheca/Papers/Asness_Moskowitz_Pedersen_2013_Value_And_Momentum_Everywhere.md) for
why a trend filter screens out value traps). In Experiment 1 the sector limit lowered volatility and
the worst fall at about the same Sharpe. The final version has none, and by today's labels
technology averaged 64.5% of it in 2026.

## What is not claimed

- **Not that the parameters are right.** The 50 and 200 days are the best-known pair and were never
  tuned. The 63 days of the recent high are the best of the ages priced, and the 25% limit the best
  of four.
- **Not that this is out of sample.** Nothing is, until a book has days on paper after its freeze.
- **Not that it will beat the index after real costs.** At 10 bp of slippage its Sharpe fell below
  the index's.
- **Not that the sector map is point in time.** It is today's, for every date.

## Where each part is named

| Part | Column | Built by |
| --- | --- | --- |
| the golden cross | `c_golden_cross_50_200` | `Data/Curator/custom_calculations.py` |
| the cross with the recent high | `r_golden_cross_exit_no_peak_63`; with membership, `r_eligible_golden_cross_exit_no_peak_63` | `Data/Refinery/custom_calculations.py` |
| the sizing | `c_traded_value_sma_63d` | `Data/Curator/custom_calculations.py` |
| the price it fills and is valued at | `c_close_dividend_and_split_adjusted` | `Data/curator.py` |

---

**Where the main idea comes from.** The owner's idea for Golden-Flow, the strategy this one rebuilds
in the Investment Lab: the 35 most traded stocks by 63-day traded value, weighted by it, once in a
50/200 golden cross; then no fixed count, only weights between 1% and 20%. This file was first
written on 2026-11-23, after Experiment 1 had reported, and says so: the order it asks for was not
kept.

<!-- example: end -->

---

## The five parts, and the job each does

| Part | Its job | The failure it prevents |
| --- | --- | --- |
| **The main idea** | one sentence somebody outside the team could repeat | a strategy nobody can explain is a strategy nobody can debug |
| **The objective** | the *capability* a finished version gives you, not a number | you cannot tell whether you have achieved "a Sharpe of 1.2" |
| **The claims** | the sentence broken into parts testable separately, each with a status | a strategy that half works reads as working, unless the halves are listed |
| **What is not claimed** | what a reader might assume and would be wrong to | the reader assumes it anyway if you do not say |
| **The named columns** | which `c_*` or `r_*` column carries each half | attribution cannot say which half earned the return unless the halves have names |

---

**Where this stands, with every number and its caveats: [`RESULTS.md`](RESULTS.md).**
How work is done here, and the bar a result has to clear: [`AGENTS.md`](AGENTS.md).
