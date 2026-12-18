# Blueprint — Experiment 1

> **The hypothesis, fixed once written.** Thesis, the claim it moves, rules, predictions, success
> criteria, what would falsify it and key risks, recorded *before* any code runs.
>
> **This file does not change when results arrive.** A hypothesis edited after its test is no longer
> a hypothesis — that is the whole reason it is kept apart from the result. What the experiment
> actually produced is in [`FINDINGS_1.md`](FINDINGS_1.md); the running log, the thinking
> before this blueprint included, in [`JOURNAL_1.md`](JOURNAL_1.md).
>
> In a new strategy, record the date it was written and delete this blockquote.

---

## Experiment 1 — the first rule against the benchmark

<!-- example: begin -->

**the most traded members in a golden cross, no sector above half, monthly, at the close.**

**A public copy.** The text is the owner's repository's, where it was committed alone before its
code; here the owner's words are given in English, in other words. Tags and commits named live
there, not in this copy.

**What was corrected later, in the journal and not here**: the \$0.0075 a share is \$0.005 of
commission and \$0.0025 for slippage. *No slippage*, below, is the engine's setting, which stays at
zero because the sum is charged as a commission.

**Rewritten 2026-12-14, and committed alone before the commit that changes the notebook.** **It
replaces the version of 2026-12-10**, at the tag `experiment-1-two-cost-rows` with its blueprint,
notebook and findings; the versions before it are at `experiment-1-two-day-top-up`,
`experiment-1-reinvest-v2` and `experiment-1-sector-cap-v1`. **What changes is the fill, the cost
row and what is no longer priced**; the signal, the sizing, the caps, the band, the cash and the
dates are the replaced version's. Data Curator 0.51.0, Backtest Engine 0.68.0, Attribution Analysis
0.8.0, as `uv.lock` pins them.

**The owner's word, 2026-12-14**: the same costs and at the close, so this experiment and
Experiment 2's final version are priced alike; the read-back of 2026-10-01 was approved the same day
(`JOURNAL_1.md`, *a rewrite: at the close*). The book read back was struck at the open; its names do
not depend on the fill.

**Seen before this file was written**: every figure of every earlier version, and of Experiment 2.
At the flat 15 bp row, filled at the open: the rule 0.186 of Sharpe, 6.64% a year and -78.0% at the
worst; its control 0.120, 5.40% and -89.9%; equal weight 0.122, 4.79% and -73.0%; no sector cap
0.184, 6.84% and -80.1%; the KN US Equity Core 0.306, 7.93% and -54.0%. **At the close, one near
relative**: Experiment 2's iteration 21 priced the golden cross with no sector cap, at 99.0%
invested and 15 bp, 0.174, 6.58% and -80.5%. **Not seen**: the rule, `no_cross` and `equal_weight`
at the close, and any of the four at this cost row.

**The four books**, and the names of their weight files:

| Book | What it is |
| --- | --- |
| `golden_cross_50_200` | **the rule** |
| `no_cross` | **the control**: the same book with the golden cross removed |
| `equal_weight` | the rule's names, equally weighted inside the same caps |
| `no_sector_cap` | the rule without the 50% sector cap |

<!-- example: end -->

### Thesis

One paragraph: what book this rule produces, why it should beat the benchmark
`JOURNAL_1.md` chose, and why it is also a fair yardstick — sensible, liquid, low-complexity
— for judging whether any later idea adds value. **Be modest on purpose.** A first rule does not
assert its signal is the best of its kind, only that it is simple enough to be understood, liquid
enough to be traded, and stable enough to measure other things against.

<!-- example: begin -->

**Own what the market trades most, while its trend is up.** The golden cross is a risk gate: a name
falling through its averages is one the market is selling, and leaving it should cut the drawdowns a
book of the most traded names rides through. Trend has a century of evidence ([Hurst, Ooi &
Pedersen](../../Bibliotheca/Papers/Hurst_Ooi_Pedersen_2017_Century_Of_Evidence_On_Trend_Following.md);
[Moskowitz, Ooi &
Pedersen](../../Bibliotheca/Papers/Moskowitz_Ooi_Pedersen_2012_Time_Series_Momentum.md)), and a
moving-average filter has been read as a drawdown control
([Faber](../../Bibliotheca/Papers/Faber_2007_Quantitative_Approach_To_Tactical_Asset_Allocation.md)).

**The sector cap is a risk limit, not a source of return.** Ranking by traded value piles the book
into the sector the market trades most. Half the book is the owner's number, never tuned.

**The evidence is against ranking by traded value as a source of return**: the least traded names
have earned more ([Amihud](../../Bibliotheca/Papers/Amihud_2002_Illiquidity_And_Stock_Returns.md);
[Ibbotson &
others](../../Bibliotheca/Papers/Ibbotson_Chen_Kim_Hu_2013_Liquidity_As_An_Investment_Style.md)).

<!-- example: end -->

### The claim this moves

Which claim of `OBJECTIVE.md`, by number, this experiment exists to move, the status it reaches if
the predictions below hold, and the one it reaches if they fail. **One claim.** An experiment that
could beat every benchmark and settle nothing is a measurement, not a test.

<!-- example: begin -->

**Claim 1 of `OBJECTIVE.md`, the trend filter**, against the control; it is falsified, and this
version cannot lift that. **Claim 2, the rank by traded value**, against `equal_weight`: confirmed
against its control only if prediction 3 fails, falsified if it holds. **Claim 3, the
construction**, true by construction on the targets.

<!-- example: end -->

### Rules

- **Selection:** the eligibility condition, naming the column it reads.
- **Sizing:** the weighting scheme, and any bounds it sizes inside — a cap and a floor on each
  weight, and whether a capped name's excess goes to cash or to the other names. Named bounds are
  the design, and the control holds them too; every other constraint is switched off, a lever a
  later experiment has to earn.
- **Cash:** what the weights leave uninvested is cash, which the engine holds and pays interest
  on: name the rate file, the spread a broker keeps below it, and the cash reserve. The same rate
  is the risk-free rate of every Sharpe ratio the engine reports.
- **Costs, inside the engine:** commission in basis points of the notional or in dollars a share,
  saying what that figure holds; the slippage model and
  the half-spread it falls back on; and, registered now so it is never a forking path later, the
  flat half-spread every book is priced again at beside the model, a stress row and a small
  account. Then **what the cost model does not do**, by name.
- **Delistings and gaps:** a position whose prices stop is sold by the engine at its last price; a
  gap inside a series, which the engine cannot price, is a blocking row of the register, excluded
  by name from every book.
- **Timing:** calendar, or event-driven on a stated trigger. Say what happens between triggers,
  and name any no-trade band: how far a held name's target may move before it is traded, read
  back beside the rule in `JOURNAL_1.md` before this file is written.
- **Lag:** how many days between the signal and the fill, and what the engine adds on top.
- **The sealed period:** stays sealed, or opened here, and why — once, to confirm a rule frozen
  before this file, on the dates `Universe/Window.csv` seals. An opening is counted in `RESULTS.md`
  beside the trials, and the notebook's setup says it too.
- **Control:** the same rule with exactly one ingredient removed — name which — trading on this
  rule's own rebalance dates, so that the ingredient is the only difference. A control left to find
  its own dates differs in when it trades as well.
- **Screens deliberately absent**, and why each is redundant under the rules above.

<!-- example: begin -->

- **Universe**: the KN US Equity Core's members as of each date, through the seed's two keys; the
  delisted kept.
- **Prices**: Sharadar through the Data Curator, the files of 2026-12-10.
- **The signal**, `c_golden_cross_50_200`: 1 while the 50-day simple average of the
  dividend-and-split-adjusted close is above the 200-day.
- **The dates**: the first trading day of each month, 1999-12-31 included, and the last-day sale
  dates. On a sale date nothing is re-struck and nothing new is bought: a book that loses a name
  pours its weight into the rest, and the others are written as they drifted.
- **Eligible on a date d**: a member at the close before d with the cross on then, a traded value
  then, a close on d and a price the day after, and not excluded by name.
- **Rank and size**: by `c_traded_value_sma_63d` at the close before d, each weight proportional to
  it, none above **20%** and none below **1%**, and **no KN sector above 50%**; the floor sets how
  many are held. What no free name can take is cash.
- **The band**: a held name whose target is within **0.5 points** of the weight it drifted to is not
  traded; the traded names share what the kept ones leave of 99.5%, inside both caps.
- **The last-day sale**: a held name is sold at the close of its last priced day and its weight
  poured into the names held, inside both caps. It takes one day of hindsight, for a bankruptcy or a
  halt.
- **The fill and the mark**: the day's close, dividend-and-split adjusted.
- **Cash**: 99.5% invested, 1% held back by the engine, paid the Fed funds rate less 0.5 points. If
  the engine stops any of the four for want of cash, all four are struck at 99.0%, and are counted
  again.
- **Costs**: one row, the engine's `per_share` model at **$0.0075 a share on the unadjusted close,
  no slippage**. Not modelled: a minimum a ticket, the spread, the impact of the order on the
  close.
- **The control, `no_cross`**: every rule but the cross, the 200-day history still asked for, on the
  rule's own dates; on the sale dates of the rule and of the control together. **It differs in one
  thing.**
- **`equal_weight` and `no_sector_cap`**: on the monthly dates and their own sale dates, so each
  differs from the rule in a handful of sale dates as well as its ingredient.
- **Window**: 1999-12-31 to 2026-10-31. $1,000,000, whole shares.
- **Scope**: the four books, once each; the three passes of attribution on the four. No sub-periods,
  random books, sweep, shifted entries or tests for alpha.
- **The sealed period**: none. This blueprint ran over the whole window before the template kept a
  sealed period; the line was added at example 2.1.0, and `RESULTS.md` says why.

<!-- example: end -->

### What this experiment should show

**Predictions, fixed before the run.** Each cites a `Bibliotheca/` note or a section of
`Data/analyzer_marimo.py`, which measures the signal but builds no book. Getting these right is
worth more than a good Sharpe; getting them wrong is worth more than a bad one.

| # | Prediction | Where it comes from | What would falsify it |
| --- | --- | --- | --- |
| 1 | what the book should do | a `Bibliotheca/` note, or the analyzer section and its number | the observation that would refute it |

Note anything you are watching but cannot predict, because nothing licenses a prediction about it.
Costs usually belong here.

<!-- example: begin -->

**Predictions, fixed before the run.** A lead is reported, not scored.

| # | Prediction | Where it comes from | What would falsify it |
| --- | --- | --- | --- |
| 1 | **The golden cross earns its keep**: the book beats its control by at least 0.03 of Sharpe and 0.5 points of CAGR over the window | the replaced versions' prediction, the window's limb | either margin missed |
| 2 | **The cross is a drawdown control**: the book's maximum drawdown shallower than its control's, its volatility lower | the replaced versions | either deeper or higher |
| 3 | **Weighting by traded value does not beat equal weight** by more than 0.03 of Sharpe | the replaced versions; it failed at the 15 bp row, and is kept as written | a margin above 0.03 |
| 4 | **The sector cap is a risk limit**: the capped book's volatility and maximum drawdown both below the uncapped one's, its Sharpe within 0.03 either way | the replaced versions | any of the three missed |
| 5 | **Lead**: the book beats both benchmarks on Sharpe | the owner's aim | counted as a lead |

**This version cannot lift the earlier verdict.** Prediction 1 had a second limb, that the book
beats its control in at least two of three sub-periods, and it is the limb that falsified the
earlier versions. The sub-periods are no longer priced, on the owner's word, so that limb reads *not
evidenced* here and **its last reading stands**: prediction 1 can fail again in this version, and it
can hold over the window, but the experiment stays falsified.

**Nor is it blind**: the same books were seen at another price and cost row, and they point to
predictions 1, 2 and 4 holding and 3 failing.

**Horizon and overlap**: daily returns, a one-day horizon, no overlap. The books share names, so
their returns are not independent.

<!-- example: end -->

### Success criteria

What the experiment has to show to count as a success, fixed now. At the least:

1. It beats the benchmark `JOURNAL_1.md` chose **and its own control** on risk-adjusted
   return, net, over the same window — performance criterion P1 of the gate in
   `Paper_Trading/BITACORA.md`.
2. Reproducible from a working copy whose data folders were emptied first, through the pipeline,
   with no manual step, every Verify passing — soundness criterion S5.
3. A tradeable trigger frequency — not a rule that fires every day.
4. Every prediction above evaluated explicitly in `FINDINGS_1.md`, **including the ones that turn
   out wrong.**

**Success is necessary for graduation, not sufficient.** The gate in `Paper_Trading/BITACORA.md`
decides it, in two layers — soundness, S1 to S5, then performance, P1 to P3 — and a person signs
it. Name here what will evidence each soundness row: the trial count and the sweep, the control
and the random books, the cost rows, the run from emptied data folders. A row without its evidence
does not hold, and a book whose soundness fails yields no conclusion at all.

<!-- example: begin -->

1. The book beats the KN US Equity Core and `SPY` on Sharpe over the window, and its control as
   prediction 1 states. **With the sub-periods not priced, this criterion can fail here and cannot
   be met.**
2. Reproducible from empty output folders, every Verify passing.
3. Tradeable and stated: orders and turnover a year, and every cost as the engine priced it.
4. Every prediction and lead reported in `FINDINGS_1.md`, **including the ones that turn out
   wrong.**

**Success is necessary for graduation, not sufficient**: the gate in `Paper_Trading/BITACORA.md`.
P2 is read on the attribution's limbs, with no random books; **P3 is not evidenced**, with no sweep.

**The trial count**: 366 in this experiment before; the fill moves the book, so these four make
**370**, and with Experiment 2's iteration 22 of the same day **524 in the repository**; 374 and 528
if the 99.0% fallback is taken. The deflated Sharpe is not computed.

<!-- example: end -->

### What would falsify it

**One condition for the whole experiment, fixed now.** Each prediction above has its own falsifier;
this is the result under which the experiment as a whole has failed — usually a margin against its
control, or a result that holds in one sub-period and not in the others. Then **the
changes that may not rescue it**: every setting that could be moved once the result is in — a
holding count, a trigger, a window, a threshold — by name. Moving one after the result is a new
experiment, and one more trial in the count.

<!-- example: begin -->

**It is falsified already**, by the sub-period limb's earlier failure, which stands. **It is
falsified over the window too** — the golden cross adds nothing on this universe, read monthly,
inside a sector cap — if prediction 1 fails. **What may not rescue it**: the window; the universe
and the provider; the 63-day traded value; the 50 and the 200 days; the control; the monthly date,
the fill and the band; the 20% cap, the 1% floor, the 50% sector cap and the sector map; the cash;
the last-day sale; the exclusions; the cost row. Moving any of them after the result is a new
version, its books counted.

<!-- example: end -->

### Key risks

- **Survivorship and point-in-time integrity.** The universe must include delisted names; step 2
  quantifies how many.
- **The signal's known weakness** — slow exits, whipsaw, regime dependence — named here, and either
  handled by the rules above or accepted on simplicity grounds and left to a later experiment.
- **Concentration.** How the weighting concentrates, and which diagnostics measure it.
- **The signal may not be what earns the return.** If the book beats its benchmarks because of a
  factor exposure rather than the signal, the honest product is a cheaper factor fund. That is what
  step 6 exists to answer.

<!-- example: begin -->

- **The sector map looks ahead**: today's KN sector, for every date.
- **The cost row and the fill were chosen after every earlier result was seen**, and no slippage
  assumes every order fills at the official close.
- **The signal is slow**, and read monthly it is slower.
- **After a panic the beaten-down names rally**, and a trend filter has left them ([Daniel &
  Moskowitz](../../Bibliotheca/Papers/Daniel_Moskowitz_2016_Momentum_Crashes.md)); an exit loses
  where prices recover ([Kaminski &
  Lo](../../Bibliotheca/Papers/Kaminski_Lo_2014_When_Do_Stop_Loss_Rules_Stop_Losses.md)).
- **The best of many**: 524 books across the repository ([Sullivan, Timmermann &
  White](../../Bibliotheca/Papers/Sullivan_Timmermann_White_1999_Data_Snooping_Technical_Trading_Rules.md)).
- **The sale's hindsight flatters the book** where a name's end was not announced
  ([Shumway](../../Bibliotheca/Papers/Shumway_1997_The_Delisting_Bias_In_CRSP_Data.md)).
- **The index's history before its live date is a backtest of its own rules**, and the factor model
  is provisional.

<!-- example: end -->

### Open questions this experiment deliberately does not answer

Each is a later experiment, and each has to beat this one.

| # | Question | Why it is not answered here |
| --- | --- | --- |
| 1 | the question | why this experiment leaves it open |

<!-- example: begin -->

**A faster exit than the golden cross** was the open question this rule left, and Experiment 2's
aim.

<!-- example: end -->
