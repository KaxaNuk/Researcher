# Journal — Experiment 2

> **A curated copy.** The owner's repository keeps the full journal, about 3,500 lines, append-only,
> with the owner's words as they were said. This one keeps every iteration in order, the decisions
> and the figures the other documents quote, in fewer words and in English. Nothing was measured
> again for it, and every figure is the full journal's. Tags and commits live in that repository.
>
> The hypothesis is in [`BLUEPRINT_2.md`](BLUEPRINT_2.md); the results that survive are in
> [`FINDINGS_2.md`](FINDINGS_2.md); one line for each iteration, with its figures, in
> [`RESULTS.md`](../../RESULTS.md#how-it-got-here-every-iteration-in-one-line).

**Repository-level history is in [`JOURNAL_1.md`](../Experiment_1/JOURNAL_1.md)** — the benchmark,
the data step, the architecture. Experiment 1 is the shared context; this journal points there
rather than copying it.

---

## 2026-12-02 — the question: a faster exit than the golden cross

- Idea / question: the owner asked for a signal faster than the moving-average cross. Experiment 1's
  golden cross, read once a month, left the most traded names of the 2000 bubble late. Is there a
  trend gate that leaves a falling name sooner without giving up what the cross separates? No new
  download: the Refinery builds the signal from the Curator's files.
- What we tried / considered: the exponential 50/200 cross, then six exits, all screened in the
  Analyzer against Experiment 1's cross, no book priced. Only the close over its 200-day simple
  average, Faber's (2007) rule, kept the cross's separation of returns.
- Outcome / decision: **the economic reason first.** A name below its own 200-day average is one the
  market has been selling long enough to drag its year's mean; Faber reads the same filter, on
  asset-class indices, as a drawdown control
  ([note](../../Bibliotheca/Papers/Faber_2007_Quantitative_Approach_To_Tactical_Asset_Allocation.md)).
  The owner chose it, read monthly as Experiment 1 is, so the two books differ in the signal alone.

## 2026-12-02 — the look-across, written down

- Idea / question: Experiment 2 has to read Experiment 1 in two ways, which `AGENTS.md`'s *One
  experiment at a time* allows only once written here.
- Outcome / decision: **the rule's code**, the notebook a copy of Experiment 1's with the signal
  column changed, so the two books differ in exactly one thing; and **the yardstick**, Experiment
  1's published rule. Nothing of Experiment 1's choices is tuned: its parameters are taken whole.

## 2026-12-02 — the rule read back, the blueprint reviewed, the run

- What we tried / considered: the rule read back on 2026-09-01 and 2026-10-01 with the band beside
  it, name by name at the edge, and the owner's yes; the draft blueprint reviewed cold before its
  commit, and its objections taken; the blueprint committed alone, then the notebook.
- Outcome / decision: **falsified.** At the two cost rows used then, 0.142 and 0.217 of Sharpe, and
  a deeper drawdown than Experiment 1's.

## 2026-12-04 — the experiment iterates in place, and iterations 2 to 4

- Outcome / decision: the owner decided that an experiment is one line of work and takes as many
  iterations as its owner wants, each kept at its tag. More candidates were written down before
  their screen. Iterations 2 to 4 are one row each in `RESULTS.md`.

## 2026-12-07 — iteration 5: the idea, the recent high

- Idea / question: the owner's idea: read how long a stock has gone without a new high, and let it
  go when the rally stops making them. The same aim: a 0/1 gate better than the golden cross.
- What we tried / considered:
  - **The economic reason.** A rising trend is a run of new highs; a stock that stops making them
    has stopped trending before any average says so. The golden cross learns it only when the 50-day
    average has fallen under the 200-day, by which time the fall is made. **No note in this library
    supports a rule on the age of a peak**, and the blueprint says so.
  - **The definitions, fixed before the screen ran.** The adjusted high, so a dividend makes no
    false peak; the peak, the highest adjusted high of the last 252 trading days; the peak's age,
    the trading days since the day that set it. Two exits under the cross: *E*, the peak 63 days old
    or younger, and *F*, the distance from the peak.
  - **The gate was fixed before the screen too: E at 63 days**, a quarter, the window traded value
    is read over. So nothing was chosen on the screen.
- Outcome / decision: the Refinery gets the columns; the Analyzer screens them; then E is read back.

## 2026-12-07 — iteration 5: the screen, the read-back and the blueprint's review

- What we tried / considered:
  - **The read-back of 2026-10-01**, read at the close before. MU, SNDK and INTC were among the
    names sold, their peaks of late June aged past 63 days together.
  - **The cold review found that the sentence was not the rule.** The read-back said *set a new
    252-day high within the last 63 days*; the rule is the age of the highest high of the last 252.
    When an older peak leaves the window the two differ. The blueprint words the peak's age, and the
    owner was told. The code was not changed: changing it after the screen would choose a definition
    on what was seen.
- Outcome / decision: the owner's yes; the blueprint committed alone, before the rule's code.

## 2026-12-07 — iteration 5: the run

- Outcome / decision: **the condition holds at both cost rows, by more than noise**: 0.247 and 0.325
  of Sharpe against Experiment 1's 0.143 and 0.207 of that date. Whether 63 days matters was open:
  no neighbour had been priced.

## 2026-12-08 to 2026-12-11 — iterations 6 to 14

- More pieces on the recent high, a test against random books of its shape, the cash the engine can
  run on, a floor of 50 names, and the sale on the last priced day. One row each in `RESULTS.md`.
  Each went the same way: the idea, its settings fixed before the screen, the rule read back, the
  blueprint reviewed cold and committed alone, the run.
- **Iteration 13 opened** the sale of a held name on its last priced day, which iteration 14 then
  kept alone and the final version still has. The day of hindsight it needs was counted name by
  name.

## 2026-12-12 — iterations 15 to 17: a book for the panics

- A special book for the market's panics, three ways. It held twice, on one episode, 2008–09. The
  owner chose iteration 16 as the final version on 2026-12-13, and changed that the next day.

## 2026-12-14 — the costs, the clean clone, and iteration 18

- The repository was cloned into an empty folder and run from a new download: every conclusion held
  and the last digits moved. The published figures were kept and the moves recorded.
- The owner replaced the two cost rows by one, a flat 15 bp a side, as more realistic. **It was
  chosen after every earlier figure was seen.**
- **Iteration 18**, in a panic the most traded names: **falsified on its condition.**
- **The owner took the panic book out and kept its control as the strategy.** This is a choice made
  after the result. It is the forking path `AGENTS.md` warns of, written down as the owner's
  judgment, and its books are trials.

## 2026-12-14 — iterations 19 to 21, and the probes between them

- **Iteration 19**, the cross and the recent high alone, at the open. Its condition holds; it does
  not beat the index at that cost.
- **Iteration 20**, weekly, at the close; set aside. From here every book reads the close before and
  fills at the close.
- **A probe** is one book priced at the owner's word, with no control: it scores no prediction and
  counts as a trial.
- **Iteration 21**, the price above a rising 50-day average, to buy a rebound sooner. Falsified.

## 2026-12-14 — the cost, the cap and the close: a curve, read after the results

- **At 10 bp of slippage, at the close, the cap at 15%, 20%, 25% and 30%** gave 0.282, 0.292, 0.299
  and 0.294. From 20% to 30% they lie within noise. All are under the index's 0.306.
- **The owner asked for a commission a share in place of the basis points**: \$0.0075. The 20% cap
  gives 0.317, the 25% cap **0.323, 10.18% a year and −59.6%**.
- **The charge was checked order by order**: it is slightly overstated, against the book.
- **A cost row chosen after every result was seen, and the one that takes the book past its index**:
  said to the owner.

## 2026-12-14 — the final version: iteration 22 opened, read back and approved

- The owner chose the 25% cap's book at \$0.0075 a share as the final version. **Iteration 22 is
  that book as a full iteration**, with its blueprint, its control and its two descriptive books:
  until then it was one probe.
- **The rule read back**: on the first trading day of each month, at the close, own the KN US Equity
  Core members that at the close before had the 50/200 golden cross on and their 252-day high 63
  trading days old or younger, the most traded first by 63-day traded value, 1% to 25% a name, a
  band of 0.5 points, 99% invested, a held name sold at the close of its last priced day. The
  owner's yes.
- **What was seen first, and what that means.** The rule's book was known before its blueprint. So
  the run cannot surprise on the rule's level, only on its control, and nothing about the level is a
  prediction.
- The four books make **516 trials in this experiment**, and with Experiment 1's rewrite of the same
  day **524 in the repository**.

## 2026-12-14 — what the read-back left out, and a cold review of the blueprint

- **The edge of 2026-10-01**: 690 members in the pool, 284 with the signal on, 35 held. AAPL is
  first, AMD second, AMZN third. PFE is 35th, the last in at 1.04%. FCX is 36th, out because its
  weight would fall under the 1% floor.
- **The band from 2026-09-01**: of 29 held, 16 sold and 22 bought; the 13 names held before and
  after are all traded back to target. 1% in cash.
- **A cold review** of the two blueprints was taken in full: among its points, that 63 days and the
  25% cap were each the best of those priced, and that no note supports the recent high.

## 2026-12-14 — iteration 22: the run, two more, and the paper-trading rehearsal

- **The run**, from empty folders: Verify passed 123 checks. The rule 0.323 of Sharpe, 10.18% a year
  and −59.6%; its control 0.194, 7.14% and −79.2%. **The condition holds.** It confirms a figure
  already seen; it is not a test.
- **Two more runs gave the same numbers**, the last on the code as committed. No trial is added.
- **Rehearsed for paper** in a scratch clone with a sign-off that existed only there.

## 2026-12-15 — the clean clone, and the owner's decisions

- **The final version was cloned into an empty folder and run from a new download**: every
  conclusion the same, the last digits moved. The table is in [`FINDINGS_2.md`](FINDINGS_2.md). The
  published figures stay those of the download of 2026-12-10.
- **On ties**: when the 252-day high is reached on more than one day, the latest counts. The code
  already did.
- **On the index's file**: the book starts on the one that ends 2026-11-06, and holds its last
  membership, flagged, until a newer one is supplied.
- **On the cost**: the \$0.0075 a share is \$0.005 of commission and \$0.0025 for slippage. This
  corrects the entries of 2026-12-14 and both blueprints, which call the row *no slippage*. No
  figure moves.

## 2026-12-15 — when each signal earns

- The owner asked to take the signal apart by stage of the market cycle and by period. It was read
  from the files already written: no book priced, no trial added. The table is in `FINDINGS_2.md`.
- **The cuts were chosen after the results**, so they describe and prove nothing.

## 2026-12-15 — the owner starts the paper trading

- The owner was shown the sign-off line, what it accepts and that a freeze is final, and chose to
  start, to see that the daily run works. The book was frozen in their own repository, and runs
  there. This copy holds no frozen book and no record.
- **The published figures stay closed on 2026-10-31.** The days after it go to the paper record,
  apart.

## 2026-12-15 — the first real day on paper

- **What ran**, in the owner's repository: the daily run for 2026-12-15, the frozen book on prices
  downloaded that day. 28 names, last struck on 2026-12-01, no flag from the book; flagged for the
  Core's file that ends on 2026-11-06, as expected.
- **Read carefully**: the record's weights are those of the last strike and its cash is the day's,
  so the two do not sum to one. The viewer's table says so in its title.
- The days after 2026-10-31 are too few to read for skill, and change nothing in the rule or in the
  published figures. They are in the owner's record, not here.

## 2026-12-26 — the band counted a day the book did not hold

- **What was wrong.** In `banded_book`, the drift the band reads ran from the close *before* the last
  fill. The book is struck at the fill, so that first day was a return it did not hold. The end was
  right, so nothing saw the future, and the weight a kept name is written at was already measured
  from the fill. Only the choice between keeping a name and trading it was touched, near the
  half-point edge.
- **How much, decisions:** 226 of the rule's 9,656 on held names flip, 121 to traded and 105 to kept.
- **How much, the engine.** Measured in the owner's repository, the one line corrected and the same
  data, at $0.0075 a share, published then corrected. This copy was not run again:

  | Book | CAGR | Sharpe | Worst fall |
  | --- | --- | --- | --- |
  | `golden_cross_recent_high` | 10.18% → 10.18% | 0.323 → 0.324 | −59.6% → −59.5% |
  | `golden_cross_50_200` | 7.14% → 7.08% | 0.194 → 0.193 | −79.2% → −79.4% |
  | `no_signal` | 4.74% → 4.93% | 0.090 → 0.097 | −91.7% → −91.6% |
  | `equal_weight` | 7.83% → 7.87% | 0.256 → 0.258 | −58.2% → −58.1% |

  Idiosyncratic return 208.99 → 210.36; Brinson-Fachler selection 244.33 → 244.58. P1 and P2 hold as
  before.
- **Only the code changes**, as the owner decided: the findings, `RESULTS.md` and the deck keep the
  published figures, so a rerun differs from them in the third decimal.
