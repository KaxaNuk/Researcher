---
name: alpha-decomposition
description: >
  Load this skill when a KaxaNuk Investment Lab strategy beats its benchmark and the question
  becomes "is the signal doing anything, or is this a factor exposure wearing the signal's name?".
  Use it to read Attribution Analysis output in two layers and a third pass — Brinson-Fachler, the
  factor model, Brinson-Fachler again on the residual — to decompose idiosyncratic return into
  selection, sizing and timing by building counterfactual books the Backtest Engine can price, to
  run the exclusion-filter test when the factor model is blind to an absolute rule, and to evidence
  the gate's performance criterion P2. It does NOT run the engine or the attribution library for
  you — it says which books to price and how to read the numbers that come back. Shaping the
  attribution library's inputs and calling it is `attribution-analysis-runs`; pricing a book is
  `backtest-engine-runs`.
metadata:
  version: 0.6.1
  layer: investing
---

# Alpha decomposition — is the signal doing anything?

A book that beats its benchmark has not been understood. It has been observed. This skill is the
procedure that turns "the book went up" into "here is the part of the return that is the idea, and
here is the part that is beta, size, sector and luck". That is the question `RESULTS.md` has to
answer before a strategy can graduate, and one this stack can actually answer because step 6
exists.

The method is Paleologo's (*Advanced Portfolio Management*, 2021, chapter 8): split total return
into factor and idiosyncratic, then split the idiosyncratic part three ways **by counterfactual
books, never by formula**. The book is listed in Part 0 of the template's
`Bibliotheca/BIBLIOGRAPHY.md` as provenance, not as a note; write its note before citing it in a
findings file. Every counterfactual below is a weight file, so the same
`Experiments/backtest_engine.py` that priced the real book prices it, over the same window, at the
same costs. When a counterfactual is attributed as well, the attribution reads *its* daily weights
from *its* backtest, never the real book's.

Work in the experiment's notebook, section 5 or a section after it. Record every number in
`FINDINGS_N.md`, then `RESULTS.md`. Publish the count of counterfactuals run.

## 1. First, two layers and a third pass — read what step 6 reports

Step 6 says where a book's return came from; the return alone shows neither the process nor the
thesis behind it. Run both methodologies (the experiment notebook's attribution cell does this) and
record:

| Layer | From | Numbers to record | The question it answers |
| --- | --- | --- | --- |
| **First cut** | Brinson-Fachler | cumulative alpha; **allocation**, **selection**, **interaction** | is the return the groups the book leans into, or the names it picks inside them? The exact lever that moved |
| **Second layer** | the factor model | total excess; **factor** contribution by factor — beta, size, value, momentum, residual volatility, liquidity, industries — and the **idiosyncratic** residual | which systematic premia paid, on purpose or by accident? How much of this is a factor fund wearing the strategy's name? |
| **Third pass** | Brinson-Fachler on the residual | allocation and selection of the return left after factor exposure is stripped | does the selection story survive — and would the Sharpe survive once that factor turns? |

The third pass is what the first cut alone cannot give: a book that looks like skilful stock-picking
in Brinson-Fachler can be a persistent low-beta or momentum tilt that happened to pay over the
sample. The attribution library does not run Brinson-Fachler on residual returns directly, so build
the residual series from the factor model's output: `calc_pct_area()` names it `f_idio_returns`,
`cummulative_pct_decomp()` names it `idio_returns`. Run the first cut on it in the notebook, and
say in `FINDINGS_N.md` that it was done that way. Getting those tables out at all is
`attribution-analysis-runs`.

**Know what the library calls allocation.** On 0.2.0, KaxaNuk's Attribution Analysis computes the
three effects **per asset and per date** — its methodology page gives the formulas, and
`attribution-analysis-runs` repeats them — not by group; the worked example, on 0.5.0, runs the
textbook formula by KN sector, the book's cash a segment of its own. An allocation number is a
statement about groups only when the effects were computed by group; `FINDINGS_N.md` says which was
run, and whether its cumulative figures are summed daily effects or linked, compounded ones.

**Check the benchmark is whole and aligned before reading any of it.** The first cut prices only
the securities the book's weight file names, so a book that lists only its holdings is compared
with the part of the index it owns. In the run that proved it, that part was 6% of the index's
return, with alpha five times too large and the excess filed under interaction. And a weight struck
at a day's close earns the next day's return, the close of t−1 earning day t: paired with its own
day, every pass reads larger — in the worked example's earlier Experiment 1, on Attribution
Analysis 0.2.0, an idiosyncratic return of 61.02 points against the 13.84 that stood. Compare the
first cut's `benchmark_returns` with the index's own
return over the same window; if they are not close, the book was not widened to every constituent
or not held overnight (`attribution-analysis-runs`, section 3) and no row of the table can be read
yet.

Two readings, both of which count as answers:

- **Allocation ≈ 0 with selection and interaction positive**, on inputs aggregated to groups, means
  a large group tilt is *not* where the money comes from. Say so plainly; it is the opposite of what
  the tilt makes a reader assume.
- **A roughly even factor / idiosyncratic split** is a *pass with a qualification* on the gate's
  performance criterion P2.
  There is real idiosyncratic alpha, and half the excess is exposure available more cheaply
  elsewhere. Report both halves with equal weight.

State the attribution window beside the backtest window — it is bound by factor-file coverage and
benchmark-holdings start, and is usually shorter. Record how many factor files the run used;
attribution numbers are only comparable across runs when the factor set is identical.

## 2. When the factor model is blind — the absolute-versus-relative problem

**Momentum in a factor model is relative**: a name ranked against its peers. **A trend or regime
rule is absolute**: a name against its own history. The two produce different books from the same
names, and a factor model built on the relative kind is close to invisible to an absolute rule. So a
strategy can beat every benchmark while the model assigns roughly nothing to the factor its thesis
is named after.

**That is a finding, not a failure**, and it is the expected state for any threshold signal — a
moving-average cross, a breakout, a regime label, a drawdown gate. When you see it:

1. Say so in `FINDINGS_N.md`, in those terms.
2. Do not conclude the signal is weak. Conclude the model cannot see it, and go to section 4.
3. Rename the pillar in `OBJECTIVE.md` if it is called "momentum" and is a trend rule. The
   distinction predicts which factor model will see the strategy and which will not.

## 3. Then, the idiosyncratic part three ways — counterfactual books

Before any of them: **drop economically insignificant positions** from both the real book and the
counterfactuals, or the comparison is dominated by residual slivers nobody was betting on.

Each counterfactual keeps everything about the real book except one thing. The Sharpe difference
between the real book and the counterfactual, over the same engine window, is that one thing's
contribution. All three read the objects the experiment notebook already has: `REBALANCE_DATES`,
`target_weights`, and the eligibility matrix the rule built them from, lagged as the rule lagged it
and called `eligible_matrix` below. Under a no-trade band, strike each counterfactual's targets
under the same band, as the rule's `struck_weights` were, so the band is no difference between
them. Price each new book the way the worked example's notebook prices its arms:
`securities_panel.expand_to_identifiers`, then `backtest_engine.write_weight_file` under a name of
its own, then `backtest_engine.price_books` with the real book's window and costs, which prices
them in the engine's batch mode, each answer cached under its weight file and settings. A run the
engine stopped early is excluded by name, and a reading that needs it is "not evidenced".

### 3a. Sizing skill — equalise positions within each date

Same names, same dates, every held position at equal weight. Side and gross unchanged.

```python
held_positions = target_weights > 0
held_counts = held_positions.sum(axis=1)
held_indicator = held_positions.astype(float)
equal_weights = held_indicator.div(held_counts, axis=0)
sizing_counterfactual = equal_weights.fillna(0.0)
```

**Sharpe(real) − Sharpe(equal-weighted) is what sizing contributed.** Positive means the big
positions were the good ones. This is the cheapest counterfactual and often already exists: an
equal-weight variant in the same experiment *is* this book — and for a benchmark that is already
equal weight, sizing skill is zero by construction and should be reported as such.

### 3b. Selection skill — a random draw from the eligible pool at the same sizes

Same dates, same number of names, same weight vector — but the names are drawn at random from
what was eligible that day. Repeat K times (`draw_count`); K is a trial count and is published.

```python
random_generator = numpy.random.default_rng(seed)
random_books = []
for draw_number in range(draw_count):
    drawn_rows = []
    for rebalance_date in REBALANCE_DATES:
        real_row = target_weights.loc[rebalance_date]
        real_sizes = real_row[real_row > 0]
        size_values = real_sizes.to_numpy()
        descending_sizes = numpy.sort(size_values)[::-1]
        eligible_row = eligible_matrix.loc[rebalance_date]
        eligible_names = eligible_row.index[eligible_row]
        picked_names = random_generator.choice(
            eligible_names,
            size=real_sizes.size,
            replace=False,
        )
        drawn_row = pandas.Series(
            descending_sizes,
            index=picked_names,
            name=rebalance_date,
        )
        drawn_rows.append(drawn_row)
    drawn_frame = pandas.DataFrame(drawn_rows)
    widened_frame = drawn_frame.reindex(columns=target_weights.columns)
    random_book = widened_frame.fillna(0.0)
    random_books.append(random_book)
```

Price every draw. **The real book's percentile among the K random books is the selection skill**;
the mean random Sharpe is what the eligibility rule plus the sizing scheme earn *without* picking.
Report the percentile and K, as a permutation test reports a p-value.

### 3c. Timing skill — the same names with entry dates shifted

Same selections, same weights, every re-strike moved by a fixed lag (5, 21 days) or to a random
date inside a window around the real one. If moving the entries costs nothing, the rule has no
timing skill — it is a selection rule that happens to fire on some day.

```python
shifted_dates = REBALANCE_DATES + pandas.tseries.offsets.BDay(lag)
timing_counterfactual = target_weights.set_axis(shifted_dates)
```

Clip to trading days that exist in the panel and drop any shifted date past the sample's end.

### Reading the three together

| Counterfactual | Sharpe gap to the real book | Reading |
| --- | --- | --- |
| equal-weighted | small positive | sizing helps a little — say "a little", in Sharpe |
| random draw (mean) | large positive | the names matter; the rule is selecting, not just filtering |
| random draw (mean) | ≈ 0 | the eligibility filter plus sizing is the whole strategy |
| shifted entries | ≈ 0 | no timing skill; do not claim any |

Sizing plus selection plus timing does not have to sum to the idiosyncratic return — the
counterfactuals overlap. They are three questions, not a partition.

## 4. The exclusion-filter test — the counterfactual for an absolute rule

The direct test of whether a threshold signal earns its keep, and the fallback when section 2
applies: **the same book with the signal switched off.**

```python
# the rule's eligibility with only the signal's condition dropped; in the worked example
# `eligible & (trend_before > 0)` loses its last term, which is `target_book(use_cross=False)`
eligible_without_signal = tradable_matrix                               # signal removed
# then re-run the experiment's own selection and weighting on this eligibility matrix
```

Same ranking column, same holding count or the bounds that set it, same weighting, same trigger —
only the eligibility condition changes. Price both. **Sharpe(with signal) − Sharpe(without) is what
the signal contributes as a filter**, which a factor model cannot measure.

**What a null result means.** If the two books are close, the signal is not adding beyond the
sizing rule's own selection, and the honest description of the strategy is "top-N by the sizing
column". That is worth knowing and belongs in `OBJECTIVE.md` as a falsified claim.

### Two versions of a strategy, side by side

When one experiment improves on another, the question is which part improved. Put both rules, and
each one's control, in one attribution table: same window, same factor files, same benchmark, same
library build. Then read down it:

- **Where the gain landed**: factors, or the residual. A higher return that is all market and
  momentum is more exposure, not a better signal.
- **The control's column beside the rule's**, since a control that improved as much says the
  construction changed and not the signal.
- **The same names held equally**, beside the residual. In the worked example's Experiment 2 the
  rule's residual is +208.99 points and the same names at equal weight keep +15.35: most of it
  comes with the sizing.
- **The factor contributions by period**, which show a failure the total hides: that rule lost
  30.5 points to momentum in 2009 alone.

**Where in the market cycle it earned** is a description for the owner, read from the daily values
already priced: the bear markets, the first six months after each low, the months after. The
example's misses the first bounce and leads from the seventh month. **Say with it that the cuts were
chosen after the results and that a low is known only afterwards**, count how many cuts were looked
at, and say how few months carry the lead: without its best five of 322, the example's 91 points
are 6. It is never a rule to trade on, nor a regime to register after the fact.

## 5. The worked example — `us-golden-flow`

The KaxaNuk Strategy Template works one strategy through the process in its worked example,
`examples/us-golden-flow/` in `KaxaNuk/Researcher`, which `create-example` copies into a folder of
its own. Its final version, Experiment 2's, owns once a month the KN US Equity Core members with a
50/200 golden cross whose 252-day high is 63 trading days old or younger, weighted by 63-day traded
value, none above 25% and none below 1%. The numbers below are measured, not made up for
illustration: an in-sample backtest over 1999-12-31 to 2026-10-30, priced by the engine at \$0.0075
a share and filled at the close, and attributed by Attribution Analysis 0.8.0 — Brinson-Fachler by
KN sector, linked, in points of compounded return over the bill — as reported in
`Experiments/Experiment_2/FINDINGS_2.md`. Hypothetical, the best of 524 portfolios tested, never
traded; past returns do not guarantee future returns.

| Arm | What it removes | CAGR | Sharpe | **Idiosyncratic** |
| --- | --- | ---: | ---: | ---: |
| The rule | — | 10.18% | 0.323 | **+208.99** |
| The control | the recent high | 7.14% | 0.194 | **+87.30** |
| Equal weight | traded-value sizing | 7.83% | 0.256 | **+15.35** |
| No signal | the golden cross and the recent high | 4.74% | 0.090 | **+17.35** |

What the arms teach this skill:

- **The control prices a filter whatever the model shows.** The recent high adds +0.129 of Sharpe
  over the golden cross alone, with a maximum drawdown of −59.6% against −79.2%. Read the arms, not
  the name, before saying what a signal does.
- **A positive residual is not yet selection.** The rule's +208.99 falls to +15.35 when the same
  names are held equally: the residual comes with the sizing by traded value. The third pass's
  selection, +26.23, is small beside it.
- **Sizing is measured here, not assumed.** Traded-value weighting against the same names equally
  weighted: 0.323 against 0.256 of Sharpe. A rule that weights equally across whatever passes its
  screen has sizing skill zero by construction — report it as zero, not as a finding.
- **What was never priced is said to be missing.** This version has no random books and no shifted
  entries, so nothing separates its picking from luck, and sections 3b and 3c report nothing. An arm
  you did not run is reported as not run, never inferred from the ones you did.
- **Three quarters of the excess is factor exposure.** Of 812.87 points over the bill, 603.88 are
  factors — the market 581.28, technology +118.28, momentum +106.84 the largest style, beta −118.54
  — and 208.99 idiosyncratic. Report both parts, as section 1 asks.
- **The first cut names the lever.** Allocation −14.23, selection +244.33, interaction +181.14: the
  sectors it leans into earn it nothing, the names inside them do. In the control, selection is
  −75.80 and allocation −124.14 beside a positive residual, which is not a contradiction: the two
  layers ask different questions.
- **The same example holds a falsified book.** Experiment 1, the golden cross with a 50% sector
  limit: 7.16% a year, 0.207 of Sharpe against 0.126 without the cross and 0.306 for the index.
  `FINDINGS_1.md` reports it as loudly.

## What this skill will not let you do

- **Call a strategy understood on the factor split alone.** The split says how much is
  idiosyncratic; the counterfactuals say what the idiosyncratic part is made of.
- **Run one random draw.** K is a trial count. Publish it, and report the percentile, not the best
  draw.
- **Tune on the counterfactuals.** They measure the rule you stated in `BLUEPRINT_N.md`. A rule
  changed to look better against its own counterfactual is a new iteration with a new blueprint,
  and a trial.
- **Quote a number that did not come from the engine.** Every counterfactual is priced by
  `backtest_engine.run_backtest` over the shared window, never approximated.
- **Use a live KaxaNuk strategy as a worked example.** Examples in this package come only from
  `us-golden-flow` as the package ships it, never from a live strategy repository.
