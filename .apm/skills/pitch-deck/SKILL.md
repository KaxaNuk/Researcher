---
name: pitch-deck
description: >
  Make the pitch deck of a KaxaNuk strategy: the presentation that explains, to someone who was not
  there, what the strategy does, why it should work, how it was built, what failed, what it earned,
  what it costs and what is not known. Only when the owner asks for a strategy's pitch deck, or to
  present, explain or show a strategy, or the same in their language. It gives the flow of slides,
  what each must answer and the file each figure is quoted from, reads the strategy and tells the
  owner what is missing before anything is built, and gives the look; then the `deck` skill builds
  it as one HTML file that opens offline and a PDF. Plan first, the owner's go, then build. It does
  NOT make a deck of anything else (use `deck`), run the engine, compute a performance figure, give
  advice or publish.
metadata:
  version: 0.3.0
  layer: investing
---

# Pitch deck — a strategy explained, step by step

A pitch deck of a strategy answers one question: *should I believe this?* A reader who is shown the
final figure alone cannot tell. One who is shown the idea, each step with its result, what failed
and what is still unknown can. So the deck **tells how the strategy was built, with a result at
every step**, in plain words, one idea a slide.

**This skill says which slides, in which order and what each one holds. `deck` gives the look and
builds them**, and its rules hold here: its *Step 2*, on what a slide may say; its question tool,
its brief, its folder, its checks and its two files. Load it at *Step 4*, never rebuild what it
does. The flow below comes from the 34-slide deck of the worked example, US-Golden-Flow.

## Step 1: Is the strategy ready to be told?

Read, in this order: `OBJECTIVE.md`, `RESULTS.md`, `README.md`, each `FINDINGS_N.md`,
`Paper_Trading/BITACORA.md`, and the notes the objective cites. Then say, in one short table, which
slides of *Step 3* have their evidence and which do not.

- **No `FINDINGS_N.md` has reported:** there is no pitch deck yet. Offer the parts that exist, the
  idea, the evidence and the plan, as a deck with no results, and say it is one.
- **A slide's figure is in no file:** the slide is left out or says *not measured*. The number is
  never worked out for the deck; a run that would give it is named for the owner.
- **A figure differs between two files:** stop on it. `FINDINGS_N.md` wins, and the other file is
  put right first, in the strategy, on the owner's go.

## Step 2: The brief

Ask only what the owner has not said, as `deck` does, with three questions of this skill's own:

- **Who sees it.** A *client or investor* needs the story, the risks and the disclosures, with no
  jargon. An *investment committee* needs the tests, the trial count and the gate. A *class* needs
  the process and the mistakes. The flow is the same; what changes is which slides are opened and
  which are folded into one.
- **How long.** The full flow is about 30 light slides. A short one is about 12: the slides marked
  **S** below. Many light slides read better than a few full ones.
- **What the owner wants remembered**: one sentence. It is the cover's line and the close's.

Asking for a strategy's pitch deck is asking for its performance figures, which `deck` shows only
when asked by name. Show the plan, the outline slide by slide with the title and the file behind
each, and ask `Go?` before building.

## Step 3: The flow

Each row is one slide or a few. A title is **the slide's conclusion in plain words**, never its
topic: *It lost three quarters*, not *Drawdown analysis*. Read only the titles, in order, and they
should tell the whole story.

| | Part | What the slides answer | Where it comes from |
| --- | --- | --- | --- |
| **S** | **Cover** | the name, one sentence, the date, *hypothetical* | `OBJECTIVE.md` |
| **S** | **The story on one page** | where it started, what each step added, where it ended: three or four figures | `RESULTS.md` |
| **S** | **The idea** | what it owns and why that should work, in one picture | `OBJECTIVE.md`, *The main idea* |
| | **What research says** | each study, what it found, and **whether it supports this idea or not** | the notes in `Bibliotheca/` |
| | **The data** | what could be owned on each date, and the companies that disappeared kept in | `RESULTS.md`, *Before any experiment* |
| **S** | **Experiment 1 · the hypothesis** | what was expected, and what would prove it wrong, written before the code | `BLUEPRINT_1.md` |
| | **· the signal** | the rule in a drawing, and what it did on its own, stock by stock | the analyzer's rows of `RESULTS.md` |
| | **· the portfolio** | which stocks, how much of each, when | `BLUEPRINT_1.md`, *Rules* |
| **S** | **· the backtest** | growth against the index and the control; then its worst fall, on a slide of its own | `FINDINGS_1.md` |
| | **· attribution** | how much was the market and known factors, how much was not | `FINDINGS_1.md` |
| **S** | **· the verdict** | a table: expected, happened, held or not | `FINDINGS_1.md` |
| **S** | **From one to the next** | what was tried, **what was rejected**, and the one idea that worked, with a drawing of the problem it solves | `RESULTS.md`, the iterations |
| | **Experiment 2 and after** | the same slides, opened by *what changed and what did not* in two columns | `BLUEPRINT_N.md`, `FINDINGS_N.md` |
| **S** | **One real month** | from every stock it could hold to the ones it held, with real names and weights, called simulated | the findings, or the read-back in `JOURNAL_N.md` |
| **S** | **What each piece added** | no signal, one signal, two: the same figures side by side | `FINDINGS_N.md` |
| | **When it works, and when it does not** | year by year against the index; the market's stages, said to be known only afterwards | `FINDINGS_N.md` |
| **S** | **How to read these numbers** | how many portfolios were tried, and which settings were chosen after seeing results | `RESULTS.md`, *The trial count* |
| **S** | **How fragile it is** | what a dearer cost does to the lead; nearby settings | `RESULTS.md`, `FINDINGS_N.md` |
| | **Where it could fit** | the job it could do beside other holdings, **as a question for the reader**, never an allocation | the findings' caveats |
| **S** | **Risks** | the worst fall and how long it took to recover, the largest holding, capacity | `FINDINGS_N.md` |
| **S** | **What comes next** | the gate's outcome and the rows that do not hold; on paper or not, its length and its kill switch | `BITACORA.md` |
| **S** | **How these results were made** | below | `RESULTS.md`, *The trial count*, *The universe* and *Known limitations* |
| **S** | **Disclosures** | below | — |

A strategy with one experiment stops after its verdict and goes to the last seven rows. Never add a
second experiment, a step or a failure the files do not hold, to fill the shape.

**The uncomfortable part is in the body, not in the notes.** A book that loses to its index says so
in a title. So do a failed hypothesis, a lead that rests on a few months, and a comparison that
turns with the cost.

**Every figure has its ruler beside it**: the index, the control or the step before. A Sharpe ratio
or a drawdown is explained the first time it appears, in a few words: *return for each unit of
risk*, *the worst fall from a peak*.

### Disclosures

**Before them, a slide on how these results were made**, each line quoted from its file: the
securities and dates, the departed ones kept in and any left out; how orders fill, what they pay
and what is not modelled; how many portfolios were tried and which settings were chosen after a
result; and that the figures are in sample, before management fees, with no money added or
withdrawn.

**At the foot of every slide with a hypothetical figure**, one line: hypothetical, its dates, one of
how many portfolios, before management fees, and that past returns do not guarantee future ones.

**The last slide:**

- the results are hypothetical: a rule chosen with hindsight, applied to past prices, no money
  invested; past results do not guarantee future ones;
- what they leave out: market impact, taxes, management fees, and what the cost does hold;
- the window, the index, the data's provider where its licence allows naming it, and the date;
- this is research, not advice nor an offer, and no regulator has reviewed or approved it;
- who the deck is for. **Ask the owner; never choose it.** Showing hypothetical results to the
  general public is restricted in some countries, so the line is theirs or their compliance's.

They are a start, not a legal text. **Before a client or an investor sees the deck, the owner's
compliance reviews it**: say so when handing it over, every time.

## Step 4: Build it with `deck`

Load `deck` and follow it from its *Step 3*, with this flow as the outline and **its *The look* as
the style**: titles that conclude, one idea a slide, large text, one accent. A strategy adds four
things to it:

- **The accent is always the strategy.** The index and the control keep their own tone, the same on
  every chart.
- **Charts come from the run's own files**, such as `Backtest/daily_values.csv`, and the figure
  printed on one equals the findings'.
- **The section names the experiment and the step**: *Experiment 1 · The backtest*.
- **The growth chart and the fall chart each fill a slide**, growth on a log scale, said on the
  axis.

**It is kept in the strategy**, in `Research_Insights/deck/`, as `deck` says for a strategy: its
slides, notes and design committed, so the next version of the deck starts from this one; the
files handed over named `<Strategy>_Presentation` and `<Strategy>_Presentación`, one per language,
never committed. The worked example's `Research_Insights/deck/` is one built its own way: the
slides of each language in `deck.en.html` and `deck.es.html`, the charts drawn by `charts.py`
from the run's files, and `build.py` joining them with the owner's brand, `--assets`, into a folder
`present` serves.

## Step 5: Check it, then hand it over

1. **The figures**: each one on the slides is read again from its file. The `researcher-checker`
   agent, where the assistant has agents, does it cold, with the slides and the files only.
2. **The titles**, read alone, in order: do they tell the story?
3. **A newcomer's eye**: every slide looked at as an image, for a word nobody explained, text that
   is cut, or a chart that cannot be read.
4. **Both files whole**: `deck`'s `walk_deck.py` goes through the HTML with the arrows, and the PDF
   has as many pages.
5. **The owner**, slide by slide. Their changes are theirs.

Give them the two files with the line on compliance. When the strategy's figures change, the deck is
out of date: say so, and rebuild it from the files, never by editing a number on a slide.

## What it never does

- **Compute a figure, or round one further than its file does.**
- **Recommend**: no slide says to buy, hold or allocate, or promises a return.
- **Hide a failure** the findings report, the trial count, or a setting chosen after a result.
- **Show what is not the owner's to show**: a provider's data, an index's holdings file, a client.
- **Publish or send the deck.** The owner does, after the `security` skill's check.
