<!-- kaxanuk-example: traded US large caps, rising, with a recent yearly high -->

<!-- example: begin -->

# US-Golden-Flow

**Once a month, own the large US stocks that are rising and whose yearly high is recent, and put
more money in the ones that trade the most.**

![Three questions: is it rising, is its high fresh, how much is it traded](.assets/the_idea.svg)

> **Hypothetical results.** Every return, Sharpe and fall here is simulated: no money was at stake,
> and past returns do not guarantee future returns. They come from a backtest on the past prices the
> strategy was designed on, one of 524 portfolios tested. Its limits: [`RESULTS.md`, *Known
> limitations*](RESULTS.md#known-limitations).

> **Status, as curated on 2026-12-19 from US-Golden-Flow 1.0.5.** The final version is Experiment
> 2's iteration 22. Its owner signed it for paper trading on 2026-12-15, at their discretion, in
> their own repository, where it runs; nothing is on paper in this copy. Experiment 1 is falsified.
> The pitch deck's source is in [`Research_Insights/deck/`](Research_Insights/deck/).

**What it is, and what it is not.** A research and learning tool: a companion for your work and your
projects, and for learning to invest when you want. It is never investment advice: it never tells
you to buy, sell or hold, never trades or moves money, and every decision, and its risk, is yours.
It runs on your computer through your AI assistant; what it reads goes to the company behind that
assistant (Anthropic for Claude, OpenAI for Codex, Google for Antigravity, and for Copilot and Grok
Build, GitHub or Grok Build's maker and the maker of the model you pick there), never to KaxaNuk,
and a copy goes to your own private GitHub only when you ask. This example is free under the MIT
licence, as is and without warranty; your data provider, your assistant and the Investment Lab's
libraries, which KaxaNuk sells, each have their own terms. Its figures come from a backtest on past
prices, shown to teach the method, never a promise or a recommendation. A falsified experiment is
reported as loudly as a promising one: that is the point of showing it.

This is the worked example `copy-example` copies: for reading and running, never for building on.
A strategy of your own starts from `new-strategy`. Nothing needs installing to read it.

## Does it work?

![What one million dollars became: the strategy, the index, and the strategy without the recent
high](.assets/growth.svg)

| 1999-12-31 to 2026-10-30, after commission and slippage | A year | Sharpe | Worst fall |
| --- | ---: | ---: | ---: |
| **The strategy** | **10.18%** | **0.323** | **−59.6%** |
| Without the recent high (its control) | 7.14% | 0.194 | −79.2% |
| The index, KN US Equity Core | 7.93% | 0.306 | −54.0% |

Sharpe is the return above cash for each unit of risk; higher is better.

**It ends ahead of the index, with three warnings:**

- **The edge is small.** If each trade lost a tenth of a percent, its Sharpe would be 0.299, under
  the index.
- **The lead is recent.** It was behind the index at the end of every year from 2000 to 2019.
- **It falls harder than the index.**

*Hypothetical: every figure here is a backtest on the past prices the strategy was designed on, one
of 524 portfolios tested. Past returns do not guarantee future returns. This is research, never
investment advice.*

## Where to read

| To know | Read |
| --- | --- |
| **The idea and why it should work: start here** | [`OBJECTIVE.md`](OBJECTIVE.md) |
| How good it is, and every attempt | [`RESULTS.md`](RESULTS.md) |
| The final version in depth | [`FINDINGS_2.md`](Experiments/Experiment_2/FINDINGS_2.md) |
| Whether it can go on paper, and on what terms | [`BITACORA.md`](Paper_Trading/BITACORA.md) |
| How work is done here | [`AGENTS.md`](AGENTS.md) |
| How to set it up | [`SETUP.md`](SETUP.md) |
| What changed in each version | [`CHANGELOG.md`](CHANGELOG.md) |

## The exact rule

On the first trading day of each month, at the close, among the members of the **KN US Equity Core**
index, take every stock whose **golden cross** was on the day before (its 50-day average above its
200-day one) **and** whose highest price of the last 252 trading days was made 63 trading days ago
or less. Rank them by their 63-day traded value and weight them by it, none above 25% and none below
1%; the 1% sets how many are held. Leave a held stock alone when its target moved by half a point or
less. 99% invested, no sector limit; a stock whose prices stop is sold on its last priced day.

## How it is built

![Seven steps, from the studies to paper trading](.assets/how_it_is_built.svg)

| # | Step | Folder | Here |
| --- | --- | --- | --- |
| 1 | Bibliotheca | `Bibliotheca/` | the papers and notes behind each claim |
| 2 | Universe | `Universe/` | the seed of every listing the index ever held, delisted names kept |
| 3 | Data | `Data/` | prices from Sharadar through the Data Curator (`c_*` columns), the signals in the Refinery (`r_*`), and the Analyzer's screens |
| 4–6 | Portfolio, Backtest, Attribution | `Experiments/` | the shared modules and one folder per experiment, each with its marimo notebook |
| 7 | Paper trading | `Paper_Trading/` | the gate, and the frozen book's daily run |
| 8 | Production | elsewhere | nothing here deploys |

Each `Experiments/Experiment_N/` holds a `BLUEPRINT` (the hypothesis, committed before its code
and never edited after its run), a `JOURNAL` (append-only: every decision, in order) and a
`FINDINGS` (rewritten, so there is one current answer).

It follows the [KaxaNuk Strategy
Template](https://github.com/KaxaNuk/Researcher/blob/main/templates/strategy/README.md), whose
README says what each folder is for and where each kind of logic goes; this one does not repeat it.
In the other documents, US-Golden-Flow's own text follows the template guidance it answers.
"Golden-Flow" in these files is the earlier strategy this one rebuilt; versions such as 0.4.0 are
US-Golden-Flow's own, and its tags and commits live in its owner's private repository.

**The Analytics Factory** is KaxaNuk's benchmark portfolios and factor models:
<https://www.kaxanuk.mx/analytics>; ask `analytics@kaxanuk.mx` for them. Step 3 of
[`SETUP.md`](SETUP.md) says where a strategy reads them from.

## Words used everywhere

| Word | Means here |
| --- | --- |
| **book** | the portfolio a rule holds, date by date |
| **KN US Equity Core** | KaxaNuk's index of US large caps (694 to 916 members over the window), from its Analytics Factory; the universe and the benchmark |
| **control** | the same rule with one ingredient removed, trading on the same dates: here, the golden cross without the recent high |
| **cost row** | what each order pays: here \$0.0075 a share, \$0.005 of commission and \$0.0025 for slippage. 1 bp is a hundredth of a percent |
| **trial** | one portfolio priced to choose the rule; a cost row or a sub-period adds none |
| **falsified** | the condition the blueprint wrote before the run, saying what would refute it, came true |
| **iteration** | one attempt within an experiment; each earlier one is kept at its git tag |

## To reproduce it

It needs three things: a Sharadar key; the KN US Equity Core's holdings and the KN US Equity Factor
Model's files, from KaxaNuk's Analytics Factory, which the first script reads; and the licensed
KaxaNuk Backtest Engine and Attribution Analysis from the KaxaNuk Investment Lab (`lab@kaxanuk.mx`).
Without the last two the notebooks build the books and skip the pricing. [`SETUP.md`](SETUP.md)
walks through the keys. Then, from the repository's root:

```bash
uv sync --group notebook --inexact
uv run python Config/install_libraries.py
uv run python Universe/seed.py
uv run python Data/curator.py
uv run python Universe/universe_marimo.py
uv run python Data/refinery.py
uv run python Data/analyzer_marimo.py
uv run python Experiments/Experiment_1/experiment_1_marimo.py
uv run python Experiments/Experiment_2/experiment_2_marimo.py
```

The download takes a few hours; each notebook ends in a Verify section that raises when what it
wrote is wrong. Data and outputs are never committed: but for those index and factor files, these
commands regenerate every one of them.

**Three things to know about this copy:**

- **It was not run.** Its figures are US-Golden-Flow's, from its owner's repository, where the final
  version reproduced from a clean clone on 2026-12-15 (`RESULTS.md`, *Does it reproduce?*). A fresh
  download moves the last digits.
- **The seed here is public**: tickers and dates only. The universe notebook reads its name,
  permaticker and match columns as empty, and says so; no figure depends on them.
  One listing's ticker changed hands, and [`SETUP.md`](SETUP.md) says how it is told apart.
- **A fresh download can add a blocking row** to `Universe/Data_Issues.csv`, and the experiment's
  Verify then stops on the exclusions. That is the provider's data moving: read the new row first.

<!-- example: end -->
