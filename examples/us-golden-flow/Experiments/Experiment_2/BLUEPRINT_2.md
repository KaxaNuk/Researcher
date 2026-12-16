# Blueprint — Experiment 2

> **The hypothesis, fixed once written.** Thesis, the claim it moves, rules, predictions, success
> criteria, what would falsify it and key risks, recorded *before* any code runs. What the
> experiment produced is in [`FINDINGS_2.md`](FINDINGS_2.md); the running log, the thinking before
> this blueprint included, in [`JOURNAL_2.md`](JOURNAL_2.md).

---

## Experiment 2, iteration 22 — the golden cross with a recent high, monthly, at the close

**Written 2026-12-14, and committed alone before the commit that puts the rule in
`experiment_2_marimo.py`.** **It replaces iteration 21**, above a rising 50-day average, which
failed its condition; it is at the tag `experiment-2-rising-average`. The signal is iteration 19's,
at `experiment-2-no-panic`; the earlier iterations are at the tags `RESULTS.md` lists. Experiment 2
iterates in place (`AGENTS.md`, *An experiment iterates*). Data Curator 0.51.0, Backtest Engine
0.68.0, Attribution Analysis 0.8.0, as `uv.lock` pins them.

**The owner's word, 2026-12-14**: this is the final version; and, to the read-back, yes, it is the
rule (`JOURNAL_2.md`, *the final version*).

**A public copy.** The text is the owner's repository's, where it was committed alone before its
code; here the owner's words are given in English, in other words. Tags and commits named live
there, not in this copy.

**What was corrected later, in the journal and not here**: the \$0.0075 a share is \$0.005 of
commission and \$0.0025 for slippage. *No slippage*, below, is the engine's setting, which stays at
zero because the sum is charged as a commission.

**The rule in one sentence**: on the first trading day of each month, at the close, own the index
members whose 50-day average was above their 200-day one the day before and whose highest price of
the last 252 trading days was made 63 trading days ago or less, the most traded first, by traded
value, 1% to 25% a name.

**The four books**, and the names of their weight files:

| Book | What it is |
| --- | --- |
| `golden_cross_recent_high` | **the rule**: the cross and the recent high, no sector cap |
| `golden_cross_50_200` | **the control**: the same book with the golden cross alone |
| `no_signal` | the rule with no signal read: the most traded members on every date |
| `equal_weight` | the rule's names on every date, equally weighted inside the 25% cap |

**The read-back**: the book of 2026-10-01 is the 35 most traded of the 284 members with the signal
on: AAPL 15.9%, AMD 13.0%, AMZN 10.6%; PFE, the 35th, is the last in at 1.04%, and FCX, the 36th, is
out because it would fall under the 1% floor. From 2026-09-01, of 29 held 16 are sold, MU and SNDK
among them, 22 bought, and the 13 that stay are all traded back to target; 1% stays in cash
(`JOURNAL_2.md`, *what the read-back left out*).

**The rule's own result was seen before this file was written.** A probe of 2026-12-14 priced this
rule at this cap and cost row: 0.323 of Sharpe, 10.18% a year, -59.6% at the worst, against the KN
US Equity Core's 0.306, 7.93% and -54.0% and `SPY`'s 0.303 and 7.89%. **So beating the index is not
a prediction here, it is a known figure**, and the run can only settle what the probe did not price:
the control, the two descriptive books and the attribution.

**Three settings were chosen after results were seen.** Two raised the Sharpe; the close cost some:

| Setting | Before | Seen first |
| --- | --- | --- |
| the cost row, $0.0075 a share and no slippage | 16 bp a side in all | at the close with a 25% cap, 10 bp of slippage and 1 bp of commission: 0.299, **under the index** |
| the 25% name cap | 20% | the best of the four priced: 15%, 20%, 25% and 30% gave 0.282, 0.292, 0.299 and 0.294 at 10 bp of slippage; from 20% to 30% they are within noise |
| the fill at the close | the open | 0.280 at the close against 0.300 at the open, both at 15 bp |

**The 63 days are the best of every age priced.** At the close, with a 20% cap at 15 bp, 42 days
gave 0.232 and -72.9% against the 63's 0.280 and -64.0%; in iteration 14, 21, 63 and 126 days gave
0.269, 0.321 and 0.271 at a flat 5 bp. All beat the golden cross alone, and none but 63 beat the
index.

**The condition below has been passed before by this same pair**, at other prices and costs:
iteration 19, 0.300 and -61.0% against 0.184 and -80.0%; at the close, 0.280 and -64.0% against
0.174 and -80.5%. **Not seen**: the control at this cap and cost row, the other two books at them,
and any attribution of this book.

### Thesis

**A golden cross says a stock has been rising; a recent high says it still is.** The cross is slow
to end: a stock can fall for months before its 50-day average crosses back. Leaving when the yearly
high is more than 63 days old leaves such a stock earlier, so the book should give back less of a
fall than one that waits for the cross. The cross belongs to a family with evidence, trend on
futures and a moving average on asset classes ([Moskowitz, Ooi &
Pedersen](../../Bibliotheca/Papers/Moskowitz_Ooi_Pedersen_2012_Time_Series_Momentum.md);
[Faber](../../Bibliotheca/Papers/Faber_2007_Quantitative_Approach_To_Tactical_Asset_Allocation.md)),
neither on single stocks. **The recent high is the owner's idea and no note here supports it**; the
closest published work, George & Hwang (2004), *The 52-Week High and Momentum Investing*, is an
unread lead in `Bibliotheca/BIBLIOGRAPHY.md`.

**Ranking by traded value puts the money where the market is putting it**, and keeps the book in
names that can be traded at size. The evidence is against it as a source of return: the least traded
names have earned more
([Amihud](../../Bibliotheca/Papers/Amihud_2002_Illiquidity_And_Stock_Returns.md); [Ibbotson &
others](../../Bibliotheca/Papers/Ibbotson_Chen_Kim_Hu_2013_Liquidity_As_An_Investment_Style.md)).

**The case against it**: after a crash the rebound comes from the names that fell most, and this
rule holds none of them until they make a new yearly high
([Daniel & Moskowitz](../../Bibliotheca/Papers/Daniel_Moskowitz_2016_Momentum_Crashes.md)); and an
exit of this kind loses where prices recover
([Kaminski & Lo](../../Bibliotheca/Papers/Kaminski_Lo_2014_When_Do_Stop_Loss_Rules_Stop_Losses.md)).

### The claim this moves

**Claim 1 of `OBJECTIVE.md`, the trend filter, does not move**: it is Experiment 1's, the cross
against no cross. What is tested here is whether the recent high adds to the cross. **Claim 2, the
rank by traded value**, is read against `equal_weight`, at a 25% cap where the claim says 20%:
confirmed against its control only, or falsified. **Claim 3, the construction**, holds in part: no
falling stock enters and no target is under 1%; the 20% and the 50% sector limits are departed from
here, on the owner's word.

### Rules

- **Universe**: the KN US Equity Core's members as of each date, through the seed's two keys; the
  delisted kept.
- **Prices**: Sharadar through the Data Curator, the files of 2026-12-10; the Refinery's of the run.
- **The signal**, `r_golden_cross_exit_no_peak_63`: on when the 50-day simple average of the
  dividend-and-split-adjusted close is above the 200-day, and the highest daily high of the last 252
  trading days, on the same adjusted scale and the latest one on a tie, is 63 trading days old or
  younger.
- **The dates**: the first trading day of each month, 1999-12-31 included, and the last-day sale
  dates of the four books together. On a sale date nothing is re-struck and nothing new is bought:
  a book that loses a name pours its weight into the rest, and the others are written as they
  drifted.
- **Eligible on a date d**: a member at the close before d with the signal on then, a traded value
  then, a close on d and a price the day after, and not excluded by name. Every book but
  `equal_weight`, which copies the rule's names, asks for 200 days of history; the peak is read over
  the days there are, up to 252.
- **Rank and size**: by `c_traded_value_sma_63d` at the close before d, each weight proportional to
  it, none above **25%** and none below **1%**; the floor sets how many are held. **No sector cap.**
- **The band**: a held name whose target is within **0.5 points** of the weight it drifted to is not
  traded; the traded names share what the kept ones leave of 99%.
- **The last-day sale**: a held name is sold at the close of its last priced day and its weight
  poured into the names held, by traded value, into the room each has under 25%. It takes one day of
  hindsight, for a bankruptcy or a halt.
- **The fill and the mark**: the day's close, dividend-and-split adjusted. The signal is the close
  before, so the order can be sent as a market-on-close order on the day.
- **Cash**: 99.0% invested, 1% held back by the engine, paid the Fed funds rate less 0.5 points. A
  book the engine stops for want of cash is excluded by name and reported; if it is the rule, the
  control or `equal_weight`, the run fails.
- **Costs**: one row, the engine's `per_share` model at **$0.0075 a share on the unadjusted close,
  no slippage**. Not modelled: a minimum a ticket, the spread, the impact of the order on the
  close.
- **The control, `golden_cross_50_200`**: the same on the same dates, with the golden cross alone.
  **It differs from the rule in one thing: the recent high.**
- **Window**: 1999-12-31 to 2026-10-31. $1,000,000, whole shares.
- **Scope**: the four books, once each, in one batch; the three passes of attribution on the four.
  No sub-periods, random books, sweep or shifted entries.

### What this experiment should show

**Predictions, fixed before the run.** A lead is reported, not scored.

| # | Prediction | Where it comes from | What would falsify it |
| --- | --- | --- | --- |
| 1 | **The recent high earns its place — this iteration's condition.** The rule against the control over the window: **(a)** a Sharpe at least 0.01 higher; **(b)** a maximum drawdown no more than a point deeper | the thesis, and the marks every iteration has used | either limb missed |
| 2 | **Lead, the probe reproduced**: the rule's book gives 0.323 of Sharpe within 0.005, 10.18% a year within 0.1 points and -59.6% within half a point. The probe struck its own sale dates alone, so small differences are expected | the probe | a larger difference, whose cause is found before anything is written |
| 3 | **Lead, the size**: the rule against `equal_weight` on Sharpe | claim 2 | counted as a lead |
| 4 | **Lead, the falls**: 2002, 2008, 2009 and 2022, the rule against the control and the index | the thesis and the case against it | counted as a lead |
| 5 | **Lead, the attribution**: selection, the idiosyncratic return and the residual's selection, each above zero | gate P2 | counted as a lead |

**Prediction 1 is a confirmation, not a test.** This pair has passed it twice, by about 0.11 of
Sharpe and 16 to 19 points of drawdown, ten times the mark; a change of cap and cost row is unlikely
to erase that. If it holds, it says the result survives the final settings, and no more.

**Horizon and overlap**: daily returns, a one-day horizon, no overlap. The books share names, so
their returns are not independent.

### Success criteria

1. Prediction 1 holds, both limbs.
2. Reproducible from empty output folders, the notebook run twice with the same files and its Verify
   passing.
3. Tradeable and stated: orders and turnover a year, every cost as the engine priced it, and
   capacity for the largest trade.
4. Every prediction and lead reported in `FINDINGS_2.md`, **including the ones that turn out
   wrong.**

**Success is necessary for graduation, not sufficient**: the gate in `Paper_Trading/BITACORA.md`.
P1 is read on the benchmarks and the control at the one cost row; P2 on the attribution's limbs,
with no random books; **P3 is not evidenced**, with no sweep in this version, and the ages already
priced say the result weakens on both sides of 63 days.

**The trial count**: 512 in this experiment before, 362 of them Experiment 1's earlier versions,
which this count has always carried; this iteration's four make **516**. The repository's count was
516 and becomes **524**, with these four and the four of Experiment 1's rewrite of the same day. The
deflated Sharpe is not computed.

### What would falsify it

**The recent high does not earn its place**, if either limb of prediction 1 fails. **What may not
rescue it**: the 252 and the 63 days; the 50 and the 200 days; the rank by 63-day traded value; the
monthly date and the fill; the 25% cap, the 1% floor and the 0.5-point band; the last-day sale; the
marks, 0.01 of Sharpe and a point of drawdown; the window; the cash; the cost row; a blocking row
added to `Universe/Data_Issues.csv` after the result. Moving any of them is a new iteration, its
books counted.

### Key risks

- **The 63 days are a peak, not a plateau**: 42 and 21 days, and 126, each gave less.
- **The best of 516.** This book is the last of a long search on one past, and a rule found to work
  is the best of many tried ([Sullivan, Timmermann &
  White](../../Bibliotheca/Papers/Sullivan_Timmermann_White_1999_Data_Snooping_Technical_Trading_Rules.md);
  [Bailey &
  others](../../Bibliotheca/Papers/Bailey_Borwein_LopezDePrado_Zhu_2014_Pseudo_Mathematics_And_Financial_Charlatanism.md)).
- **The cost row decides the comparison with the index.** No slippage assumes every order fills at
  the official close; 10 bp of it puts the book under the index.
- **The fall is deeper than the index's**: -59.6% against -54.0%.
- **Concentration**: one name up to 25%, the three largest together up to 65%.
- **A thin book after a crash**: 8 names on 2009-01-05.
- **The sale's hindsight flatters the book** where a name's end was not announced
  ([Shumway](../../Bibliotheca/Papers/Shumway_1997_The_Delisting_Bias_In_CRSP_Data.md)).
- **The index's history before its live date is a backtest of its own rules**, and the sector map
  attribution reads is today's.
