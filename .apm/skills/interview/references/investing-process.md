## My process

From an idea to a decision: the KaxaNuk research process. It is mine to change: my researcher reads
a step before working on it, and what it says here wins over a skill's habits, never over
*Non-negotiables* or the rules of safety in `AGENTS.md`. *Remember this* adds a line to a step.

### The eight steps

Each step reads only the one above it, so any number can be traced back.

**Every step**
- Check the versions of the libraries before an experiment, and say which are old.
- A check must be able to fail: compare with what should be there, never only *more than zero*.

**1. Bibliotheca** — what is the idea, and what argues against it? `objective`, `read`. *Hands on
the claims, each with its evidence.*
- The objective comes before any paper. Read one claim at a time before the blueprint, and broadly
  after it.

**2. Universe** — what could I have bought on each date, delisted names included?
`universe-point-in-time`. *Hands on the members by date, and the sealed period.*

**3. Data** — is the data clean, and does the signal say anything?
`data-curator-custom-calculations`, `data-analyzer-runs`. *Hands on the series, the signals, and the
measurements a prediction may cite.*
- Decide what blocks and what does not before looking at the data.

**4. Portfolio** — how much of what, and how often does it change? `portfolio-construction-runs`.
*Hands on the weights.*

**5. Backtest** — what would it have earned, net of costs? `backtest-engine-runs`. *Hands on the
returns, and the book held each day.*
- Decide costs, caps and the fill before seeing a result.
- Every book priced is a trial: keep each one, with the Sharpe its run wrote. `new-experiment`.
- `notebook-critic` reads the code before anyone reads the results.

**6. Attribution** — where did the return come from? `attribution-analysis-runs`,
`alpha-decomposition`. *Hands on what is skill and what is exposure.*

**7. Paper trading** — does it hold on days nobody had seen? `paper-trading-gate`. *Hands on the
evidence for the decision.*

**8. Production** — real money, outside the strategy's repository and outside this home.

**Presenting it** — `pitch-deck`. Every figure is checked against the file it comes from, by
`researcher-checker`, and the disclosures are written first, not last.

### The order of work

The steps say what each stage settles; the parts, A to H, say in which order to do them the first
time. One experiment at a time.

| Part | What | With |
| --- | --- | --- |
| A | the objective, from my words | `objective` |
| B | the reading, claim by claim, then the objective again | `read`, `objective` |
| C, D | the universe, then the data | steps 2 and 3 |
| E | the benchmark, then the blueprint, saved alone before the rule is coded | `new-experiment`, `blueprint` |
| F | the broad reading, for what the blueprint left open | `read` |
| G | the cycle, steps 4 to 6 | `challenge` |
| H | the results, a rejected idea as loudly as a kept one | `findings-critic` |

### Who writes what, and when it may change

| Document | It holds | It changes |
| --- | --- | --- |
| `OBJECTIVE.md` | the idea and its claims, each with its status | the idea, almost never; a claim's status, when evidence arrives |
| `BLUEPRINT_N.md` | the rule, its control, the predictions and what would prove it wrong | never once its attempt runs; the next attempt saves a new one, and the old one stays under its tag |
| `JOURNAL_N.md` | what happened, by date: the benchmark's choice, my yes to the rule read back | only by adding; a correction is a new entry |
| `FINDINGS_N.md` | the latest results, and the claim they moved | when a result changes, and it changes here first |
| `RESULTS.md` | every experiment, taken from its findings; the trial count; the ideas closed and why | after the findings |

### How an experiment goes on

- An experiment is one aim, with as many attempts as I want. **Only I open or close one**, and my
  researcher never suggests a new one because an attempt failed.
- Each attempt, with `new-experiment`: tag the one before, read the new rule back and get my yes,
  rewrite and save the blueprint, run from empty folders, rewrite the findings.
- The blueprint says which results had already been seen when it was written.
- **The sealed period** is a stretch of history kept back, which no attempt sees. It is chosen at
  step 2 and opened once, for a rule already frozen. A second look at the same dates is one more
  trial.

### The gate to paper trading

First, is it sound: every name that existed, no look-ahead, no overfitting, costs and capacity
stated, repeatable from a clean copy. Then, does it perform: against its benchmark and its control,
with return the factors do not explain, and conclusions that survive small changes. I read the gate
and sign it; my researcher never decides it.
