# Results

> **Executive summary of everything this repository has measured.**
>
> Experiment sections are compiled from the `FINDINGS_N.md` files and cite each one. **When a number
> changes, change it in `FINDINGS_N.md` first**, then here, as `AGENTS.md` says. The one exception
> is step 3, `Data/analyzer_marimo.py`: its findings go straight into *Before any experiment*
> below, because a notebook saves no output.
>
> Every performance figure comes from the **KaxaNuk Backtest Engine**, the only backtest here.
>
> Until the first experiment reports, every table below except *Known limitations* is empty: the
> shape is fixed, and the numbers come from the pipeline.

> **Each technical section opens with one line, *In short***, that a reader can stop at.

<!-- example: begin -->

**In the backtest the strategy ends ahead of its index, by little and only in recent years, and it
falls harder.** It is not proven. Its owner put it on paper on 2026-12-15, at their discretion, to
watch it.

![What one million dollars became: the strategy, the index, and the strategy without the recent
high](.assets/growth.svg)

| To know | Go to |
| --- | --- |
| How it compares | [Where it stands](#where-it-stands) |
| What could be wrong with it | [The uncomfortable part, first](#the-uncomfortable-part-first) |
| How we got here | [Every iteration in one line](#how-it-got-here-every-iteration-in-one-line) |
| What the signal does to a stock | [The signal's diagnosis](#the-signals-diagnosis) |
| What not to try again, and what is missing | [What is closed](#what-is-closed--do-not-re-propose-without-a-new-argument), [Open leads](#open-leads-ranked) |
| Whether to trust the numbers | [Known limitations](#known-limitations), [Does it reproduce?](#does-it-reproduce) |

New here? [`OBJECTIVE.md`](OBJECTIVE.md) explains the idea first.

**Where the tags and commits are.** Tags such as `experiment-2-e` and commits such as `e5861cb` live
in the owner's own repository, which is private; this copy has none of them.

<!-- example: end -->

## Where it stands

The answer first, in plain words: does the current book beat its benchmark and its control, with its
headline figures; where attribution says the return comes from; whether it is on paper. Then **the
uncomfortable part**: what qualifies the idea itself, before anybody has to look for it.

<!-- example: begin -->

1999-12-31 to 2026-10-30, the last trading day before the cut of 2026-10-31. Each trade pays
\$0.0075 a share: \$0.005 of commission and \$0.0025 for slippage. Sharpe is the return above cash
for each unit of risk; higher is better.

| Portfolio | A year | Sharpe | Worst fall | What it shows |
| --- | ---: | ---: | ---: | --- |
| **The strategy** | **10.18%** | **0.323** | **−59.6%** | **its written condition holds** |
| Without the recent high (its control) | 7.14% | 0.194 | −79.2% | the recent high earned its place |
| The same stocks, equal money in each | 7.83% | 0.256 | −58.2% | weighting by dollars traded helped |
| The most traded stocks, no signal | 4.74% | 0.090 | −91.7% | being popular is not enough |
| Experiment 1, the golden cross with a 50% sector limit | 7.16% | 0.207 | −76.4% | falsified; its own control gave 0.126 |
| **The index**, KN US Equity Core | 7.93% | 0.306 | −54.0% | the one to beat |
| `SPY` | 7.89% | 0.303 | −55.2% | the same story, with a fund anyone can buy |

Sources: [`FINDINGS_2.md`](Experiments/Experiment_2/FINDINGS_2.md) and, for Experiment 1,
[`FINDINGS_1.md`](Experiments/Experiment_1/FINDINGS_1.md). The strategy is Experiment 2's iteration
22, `golden_cross_recent_high`; [`README.md`](README.md) has its exact rule. Its owner signed it for
paper trading on 2026-12-15, in their own repository: [`BITACORA.md`](Paper_Trading/BITACORA.md).

*Hypothetical: every figure here is a backtest on the past prices the strategy was designed on, one
of 524 portfolios tested. Past returns do not guarantee future returns. This is research, never
investment advice.*

### The uncomfortable part, first

- **A small trading cost erases the edge over the index.** With 10 bp of slippage and 1 bp of
  commission the same book gave 0.299, under the Core's 0.306 (`JOURNAL_2.md`, 2026-12-14).
- **The lead is recent.** The book ended every year from 2000 to 2019 behind the Core, a third
  poorer at the end of 2019, and was behind again at the end of 2021, 2022 and 2023. 2020, 2024 and
  2026 make the difference (`FINDINGS_2.md`, *The falls*).
- **It misses the first bounce.** In the six months after a bear market's low it was behind the Core
  in 5 of 7 cases; its lead comes later, and the recent high's gain over the golden cross alone was
  earned almost all in bear markets (`FINDINGS_2.md`, *Where each signal earned*). Its lead over 322
  months adds to 91 points, and to 6 without the best five.
- **It falls harder than the index**, −59.6% against −54.0%, and took more than fourteen years to
  pass its peak of March 2000.
- **Three settings were chosen after results were seen**: the cost row, the 25% cap and the fill at
  the close. The 63 days are the best age of those priced, with worse on both sides.
- **Three quarters of the excess return is known factors**, and no test here survives 524 trials.
  The deflated Sharpe has not been computed.

<!-- example: end -->

## How it got here: every iteration in one line

One row per iteration of every experiment, oldest first: the idea, its figure against its control
and the index, kept or rejected, and its tag. An earlier figure stays here when its blueprint and
findings are rewritten, so the path is never lost. Costs or windows that differ between rows are
said beside them.

<!-- example: begin -->

![Twenty-two attempts: the fifth found the recent high; the last is the simple
version](.assets/the_22_attempts.svg)

**In short:** the golden cross alone was too slow to leave. The fifth attempt fixed that, and most
of what was added afterwards did not help. The tables below are the full record.

Each was judged against its own control, on its own costs, so **do not rank one row against
another**. The detail of each is at its tag and in `JOURNAL_2.md`. Costs, limits and the fill
changed between rows, so the same signal shows several Sharpes. The letters are the signals' names
in the journal: **E** is the golden cross with a yearly high no older than 63 trading days, the
final rule's. A *limb* is one part of an iteration's written condition.

**Experiment 1 and iterations 1 to 17**, Sharpe at the two cost rows used then: the pre-registered
one, the engine's spread estimate plus impact, then a flat 5 bp, each with 1 bp of commission.

| # | What changed | Sharpe | Verdict | Tag |
| --- | --- | --- | --- | --- |
| Exp 1 | the golden cross, no KN sector above half | 0.141, 0.205 | falsified: beats its control in 1 of 3 sub-periods | `experiment-1-two-cost-rows` |
| 2.1 | Faber's filter, the close above its 200-day average, in place of the cross | 0.142, 0.217 | falsified: deeper drawdown | `experiment-2-faber` |
| 2.2 | Faber's filter with a 2% band | 0.156, 0.233 | falsified: deeper drawdown | `experiment-2-band` |
| 2.3 | A or B: the band or the 12-month return less the last month | 0.127, 0.179 | falsified on every limb | `experiment-2-a-or-b` |
| 2.4 | D: the cross, left under the 100-day average | 0.153, 0.255 | holds, within noise | `experiment-2-d` |
| 2.5 | **E: the cross, left when the 252-day high is over 63 days old — the final rule's signal** | 0.247, 0.325 | **holds, by more than noise** | `experiment-2-e` |
| 2.6 | H: the cross alone in a breadth thrust, E otherwise | 0.249, 0.327 | falsified: adds nothing to E | `experiment-2-h` |
| 2.7 | K: the cross alone while the Core is above its 200-day average | 0.208, 0.280 | falsified: takes from E | `experiment-2-k` |
| 2.8 | E with a 25% cap a name | 0.247, 0.324 | falsified: the same book | `experiment-2-cap25` |
| 2.9 | E held only while sales grow | 0.248, 0.328 | falsified: within 0.003 | `experiment-2-sales-growth` |
| 2.10 | E switched to an extreme book in the market's extremes | 0.226, 0.347 | falsified: behind E pre-registered | `experiment-2-market-extremes` |
| 2.11 | E beside twenty random books of its shape | 0.247, 0.325 | not evidenced: above 18 of 19 read | `experiment-2-random-books` |
| 2.12 | a feasibility test of the cash, eight books, none published | — | — | `experiment-2-thin-book` |
| 2.13 | E with a floor of 50 names and the last-day sale | 0.286, 0.359 | falsified on its drawdown | `experiment-2-floor-and-sale` |
| 2.14 | E with the last-day sale, against Experiment 1 rewritten | 0.243, 0.321 | holds | `experiment-2-last-day-sale` |
| 2.15 | E, no sector cap, a book by beta in the extremes | 0.290, 0.369 | holds, on one episode | `experiment-2-beta-extremes` |
| 2.16 | E, no sector cap, in a panic the 50 most fallen | 0.297, 0.375 | holds, on one episode | `experiment-2-oversold-drawdown` |
| 2.17 | the same, the panic read from the Core's 20% fall | 0.212, 0.337 | falsified: worse than breadth | `experiment-2-index-drawdown` |

**Iterations 18 to 22 and the probes**, one cost row each. A probe is one book priced at the owner's
word with no control; it scores no prediction and counts as a trial.

| # | What changed | Costs, fill | Sharpe, CAGR, max DD | Verdict | Tag |
| --- | --- | --- | --- | --- | --- |
| 2.18 | in a panic, the most traded names | 15 bp, open | 0.308, 10.09%, −63.7% | falsified: 0.007 over its control, deeper | `experiment-2-panic-liquid` |
| 2.19 | no panic book: the cross and the recent high, 20% cap | 15 bp, open | 0.300, 9.53%, −61.0% | holds against 0.184 | `experiment-2-no-panic` |
| 2.20 | the same, weekly | 15 bp, close | 0.250, 8.29%, −61.6% | holds against 0.184, and trades more for less; set aside | `experiment-2-weekly-close` |
| 2.21 | the price above a rising 50-day average | 15 bp, close | 0.102, 4.53%, −82.7% | falsified | `experiment-2-rising-average` |
| probe | the recent high, or no new low | 15 bp, close | 0.177, 6.83%, −85.1% | dropped | — |
| probe | the high 42 days old at most | 15 bp, close | 0.232, 7.70%, −72.9% | dropped | — |
| probe | 2.19 at the close | 15 bp, close | 0.280, 9.05%, −64.0% | — | — |
| probe | 2.19 at 10 bp | 10 bp, open | 0.312, 9.83%, −59.7% | — | — |
| probe | 2.19 with a 25% cap | 15 bp, open | 0.303, 9.65%, −60.4% | — | — |
| probes | the cap at 15%, 20%, 25%, 30% | 10 bp, close | 0.282, 0.292, 0.299, 0.294 | within noise from 20% to 30% | — |
| probe | 20% cap, a commission a share | \$0.0075 a share, close | 0.317, 9.95%, −60.7% | — | — |
| probe | 25% cap, a commission a share | \$0.0075 a share, close | 0.323, 10.18%, −59.6% | the owner's choice | — |
| **2.22** | **that book, with its control and attribution** | **\$0.0075 a share, close** | **0.323, 10.18%, −59.6%** | **holds against 0.194 — the final version** | (current) |

In basis points, the slippage a side; those rows also paid 1 bp of commission.

<!-- example: end -->

---

## Before any experiment: what the data already says

Findings from step 3, `Data/analyzer_marimo.py`: whether a candidate feature carries information,
over what horizon and with which sign, and anything else measured about the signal that needs no
book. Cite the section each number came from.

**State the horizon and the overlap**, item 11 of the bar in `AGENTS.md`: a coefficient over *h*
days, measured every day, shares *h − 1* days with the next one. Beside any coefficient or ratio,
report the share of dates on which it had the sign the hypothesis expects.

| # | Measurement | Value | Dates with the expected sign | Section |
| --- | --- | ---: | ---: | --- |
| 1 | what was measured, over which horizon, on which pool | the number | for a coefficient or a ratio, the share of dates with the sign the hypothesis expects | the analyzer section |

<!-- example: begin -->

Three checks made before building any portfolio: which stocks there are, whether their prices can be
trusted, and whether the signal says anything.

### The universe, as `Universe/` holds it

**In short:** 2,203 stocks were in the index at some point. More than half no longer trade, and they
are kept, so the test does not only see the survivors. 11 are left out by name, for a short history
or bad prices.

Read on 2026-12-10 from what `Universe/universe_marimo.py` wrote that day from the Curator's files
of 2026-12-10, the download every final run reads. Every file named here is regenerable and
gitignored, but the seed. The owner's repository records the rename of U11 in
`Provider_Renames.csv`, which holds a vendor's permanent identifier; here `Universe/seed.py` carries
it, by a date.

| # | Measurement | Value | Source |
| --- | --- | ---: | --- |
| U1 | Listings in the seed, one row each, every one with its own Sharadar permaticker | 2,203 | `Universe/Investable_Universe.csv`; `Universe/Security_Master.csv` |
| U2 | Of them, delisted by Sharadar's catalogue (`is_delisted` Y) — the seed keeps them | 1,148 (52.1%) | `Universe/Security_Master.csv` |
| U3 | Listings whose last price comes before the panel ends — delisted, acquired or halted | 1,144 | `Universe/Data_Issues.csv`, *early end* |
| U4 | Listings with no price when the floor opens — listed later | 751 | `Universe/Data_Issues.csv`, *late start* |
| U5 | Core members a day, 1999-12-31 to 2026-10-30, 6,749 trading days | 694 to 916, median 815 — the fewest on 2026-10-30, the most on 2014-09-22 | `Universe/Coverage.csv` |
| U6 | Members priced, as a share of the Core's weight | at least 99.87% (2000-09-27): two members Sharadar no longer prices, ANSS, a member 2008-06-23 to 2025-07-16 at 0.086% at most, and RBAK before 2004, a member 1999-12-20 to 2001-09-21 at 0.133% at most | `Universe/Coverage.csv`; `Universe/Data_Issues.csv` |
| U7 | Members priced and with 200 days of history behind them, as a share of the Core's weight | at least 96.65% (2000-03-20); 98.30% on the floor, 1999-12-31, against the 90% the window requires | `Universe/Coverage.csv`; `Universe/Window.csv` |
| U8 | The window | 1999-12-31 to 2026-10-31 | `Universe/Window.csv` |
| U9 | Index listings Sharadar does not list, or does not carry | 0 and 1, ANSS — carried on 2026-11-16, not on 2026-12-10 | `Universe/Data_Issues.csv` |
| U10 | Blocking rows — excluded by name from every book | 11: eight with a history shorter than the warm-up, ARXS, CBRS, FDXF, FPS, H1, ILA.A, PS, SUNB; KMG1, its open off its close's scale; CYH and CYN1, their prices frozen while their volume traded — the last three on the owner's word of 2026-12-10, below | `Universe/Data_Issues.csv` |
| U11 | A listing Sharadar files under another ticker: Six Flags Entertainment (delisted 2024-07-01), the index's `SIX`, fetched as `SIX1`; a fetch of `SIX` had returned another listing's rows | 1 | `Universe/seed.py`, `PROVIDER_RENAMES` |
| U12 | Splits the Curator's rebuilt adjustment carries | 1,984, in 1,061 listings | `Data/Curator/adjustment_checks.csv` |
| U13 | Days the rebuilt total-return close moves more than 0.5% off Sharadar's own; days a split leaves the rebuilt split-adjusted close more than 2% off | 4 days, in CXW (1.0%) and KMG1 (51.7%); 48 days, in KMG1 alone — the fault U10 blocks | `Data/Curator/adjustment_checks.csv` |
| U14 | Spin-offs in Sharadar's actions file inside a seed listing's span, the ones the Curator's dividend column leaves out and `Data/curator.py` adds to the total-return close | added to 253 files | `Data/Curator/Actions/sharadar_actions_2026-12-10.csv` |

### The data review of 2026-12-10 — read with the owner before any experiment ran

**In short:** three stocks with bad prices were blocked before any result was seen. The index
rebuilt from these prices matches the official one almost exactly.

The download of 2026-12-10 was read with the owner before the Refinery or any experiment ran on
it, so that what the data gets wrong was decided before a result could make it a rescue
(`Experiments/Experiment_1/JOURNAL_1.md`, *the data review of the new download*). The universe
notebook's section 4.1 checks the prices themselves; each finding is a name, a date and a size in
`Universe/Price_Findings.csv`, and *on a member's day* counts the findings the rule can read,
apart from a file's tail after the index let the name go.

| # | Check | Severity | Findings, names | On a member's day | What they are |
| --- | --- | --- | ---: | ---: | --- |
| D1 | Spike that reverses: a day of a quarter or more in logs, four fifths taken back the next | reported | 670, 299 | 106, 93 | the 20 that touch a book of the dry runs are market events: 2001-01-02, Lehman, Wachovia, AIG and Morgan Stanley in 2008, C and JPM on 2009-01-20, UBER on 2020-03-18 |
| D2 | Frozen price: the same close ten days or more | reported | 243, 62 | 7, 7 | halts and cash takeovers — Genentech 1999, WaMu 2008, Santander Consumer 2022, SVB and Signature 2023 — and D3's two |
| D3 | Frozen price while the volume trades, every day of it | **blocking** on a member's day | 90, 36 | 2, 2 | CYH and CYN1, 21 days from 2006-06-20: a stale print, not a halt |
| D4 | Gap in the dates inside a name's span | **blocking**, pre-registered by both blueprints of that date | 0 | 0 | — |
| D5 | Open off the close's scale: the open, the fill of that date, over the close against the split-adjusted ones, a tenth in logs apart | **blocking** on a member's day | 1, 1 | 1, 1 | KMG1, 2006-06-02 to 2006-08-09: Sharadar adjusts its split-adjusted close for the split of 2006-06-15 on nine days before it and not after, so the total-return open is half the total-return close |
| D6 | Open outside the day's range | reported | 0 | 0 | — |
| D7 | Zero or missing volume | reported | 3,272 runs, 264 | 79, 55 | mostly one day; the long ones halts — WorldCom 2002, WaMu 2008, SVB and Signature 2023 |
| D8 | The Core rebuilt from its weights and the curated prices against the desk's returns | reported | 7,000 days: mean gap +0.03 bp, mean absolute 0.66 bp, no day over 0.5% | — | the prices and the weights agree, and a weight at the close of t−1 earns the return of t |

**Against the download of 2026-11-16**, name by name on the columns the rule reads: Sharadar
restated 25 names, most on one day each — spin-offs (TWX 2009 +36%, XRX 2017 +31%, MTCH 2008, SGID
2000, QCOM 1998), dividends (AES, LYB, TEL, CSC, CAL1, CBSH, VLY), a day's price (AMD, DIS, MRK,
NEBLQ) and KMG1's split — moving the golden cross on 376 name-days of 9 names; it dropped RBAK's
prices before 2004, a book the earlier Experiment 1 held at 1.1% on 2000-11-01, and ANSS. **The
earlier download had KMG1 without its split**, so its adjusted close fell 48% on 2006-06-15, a day
both experiments' published books held it, Experiment 1's rule at 1.6% and Experiment 2's E at
1.2%: those figures carried that false day.

**What the review decided**, on the owner's word to block the three: D3 and D5 were written on the
review to find the two faults it read by hand, run before any experiment on this download, and
block a name with a finding on a member's day. Each finds those names alone on a member's day over
the whole download. The other checks stay reported: their findings on a member's day are market
events or halts the rule should read. Every experiment reads the register's blocking rows as its
exclusions, and its Verify raises if a blocked name is ever held.

### The signal's diagnosis

![Return over the next 21 days, worst fall of the typical stock, and how many stocks did
better](.assets/what_the_signal_does.svg)

**In short:** it protects more than it earns. Most stocks fall less with the signal, and most also
earn less than by always owning them.

`Data/analyzer_marimo.py`, run 2026-12-14 from empty folders; its Verify passed 28 checks. The pool
is the fifty most traded members by 63-day traded value. No book is built and no trade costs
anything. A coefficient over *h* days measured daily shares *h − 1* days with the next.

| # | Measurement | Value | Section |
| --- | --- | ---: | --- |
| A1 | Information coefficient of the golden cross on the pool, 21, 63 and 252 days | +0.0119, +0.0181, +0.0174 | 4 |
| A2 | — its ratio; the share of dates with a positive sign | 0.055, 0.088, 0.090; 52.4%, 53.0%, 52.7% | 4 |
| A3 | The same for the cross with the recent high, 63 days; share of dates | **+0.0311**; 57.3% | 5 |
| A4 | Traded-value rank, 252 days: every member; the pool | −0.0408; +0.0129 | 4 |
| A5 | 21-day forward return on the pool, signal on and off: the cross | +0.87% and +0.21% | 5 |
| A6 | — the cross with the recent high | +1.04% and +0.28% | 5 |
| A7 | 21-day forward volatility, on and off: the cross; with the recent high | 31.9% and 43.1%; 31.7% and 39.7% | 5 |
| A8 | Stock by stock, 1,843 stocks: the share that earned more than buy and hold: the cross; with the recent high | 39.8%; 38.7% | 5 |
| A9 | — the share that fell less at the worst | 80.3%; 87.4% | 5 |
| A10 | — median worst fall: buy and hold; the cross; with the recent high | −69.5%; −52.1%; −44.8% | 5 |
| A11 | The exits of the cross that the recent high had already made; median days ahead | 79.7%; 8 | 5 |
| A12 | The exits of the recent high that the cross never followed; their median 63-day return after | 23.6%; +10.4% | 5 |
| A13 | Mean pairwise correlation of the members' daily returns | 0.236 | 2 |

**What it says.** Both signals separate risk more than return: most stocks fall less under them, and
most earn less than holding. The recent high separates a little more than the cross and leaves
sooner; the price is A12, names sold that then recovered. Across every member the most traded names
earn less (A4), as the liquidity notes say, and inside the pool the sign turns with the period, so
nothing here supports traded value as a source of return.

<!-- example: end -->

---

## The experiments

Each experiment ranks its variants over **one window shared by all of them**; windows can differ
between experiments.

> **Compare a winner's Sharpe with its own experiment's control**, never with another experiment's
> headline. Across experiments, compare the `vs control` column.

**Each row names the claim it moved**: the claim of `OBJECTIVE.md` its blueprint set out to move,
and the status it reached. A row that beats its benchmarks and moves no claim is a number, not a
finding. **Its status is the gate's outcome**, as `Paper_Trading/BITACORA.md` reads it: graduates,
sound and regime-dependent with its periods named, or not sound with the soundness row that failed.

| Exp | Book | CAGR | Sharpe | Max DD | Control Sharpe | vs control | Status | Claim moved | Findings |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| **1** | the first rule, in five words | | | | — | — | the gate's outcome | the claim's number, and its new status | [`FINDINGS_1.md`](Experiments/Experiment_1/FINDINGS_1.md) |

<!-- example: begin -->

**Two experiments have reported**, each at \$0.0075 a share, filled at the close, 1999-12-31 to
2026-10-30.

| Exp | Book | CAGR | Sharpe | Max DD | Control Sharpe | vs control | Status | Claim moved | Findings |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| **1** | the golden cross, no sector above half | 7.16% | 0.207 | −76.4% | 0.126 | +0.081 | falsified; no sign-off sought | 1, **falsified**; 2, confirmed against its control only | [`FINDINGS_1.md`](Experiments/Experiment_1/FINDINGS_1.md) |
| **2** | the golden cross with a recent high | 10.18% | 0.323 | −59.6% | 0.194 | +0.129 | on paper at the owner's discretion: S3 in part, P3 not evidenced | 2, confirmed against its control only | [`FINDINGS_2.md`](Experiments/Experiment_2/FINDINGS_2.md) |

<!-- example: end -->

### Against the world

The same book measured against every benchmark it reports against, over one stated window.

**Does it reproduce?** Re-run from a wiped working copy and state the drift. A Sharpe moving in the
third decimal is the re-pull's rebasing, limitation 5 below, not a strategy change.

<!-- example: begin -->

*Where it stands*, above, holds the table against the KN US Equity Core and `SPY`.

### Does it reproduce?

**Yes, from emptied output folders on the same download.** On 2026-12-14 both experiments ran three
times with every output and cache deleted first, the last time with the Refinery and the Analyzer,
on the code as committed: the 2,202 refined files, the Analyzer's 15 tables and the experiments' 56
are the same, number for number. The frozen book, rehearsed apart, gives the rule's and the
control's figures too. On 2026-12-13 the repository as it then stood was cloned into an empty folder
and run from a new download; every conclusion held, and the figures that moved are in
`JOURNAL_2.md`, *the clean clone*.

**And from a clean clone on a new download, with every conclusion the same.** On 2026-12-15 the
final version, commit `e5861cb`, was cloned into an empty folder and run there from the seed to both
experiments, every Verify passing. Two of the index's inputs, its holdings and its factors, are
supplied by hand and were copied in. The rule reads 0.3236 of Sharpe, 10.19% a year and −59.67%
where 0.3233, 10.18% and −59.59% are published; its control 0.1950 where 0.1945; `equal_weight`
0.2551 where 0.2562; Experiment 1's rule 0.2072 where 0.2071. Sharadar had corrected seven
companies' history, and the book differs only between February 2001 and April 2004. The published
figures stay those of the download of 2026-12-10; both findings files list what moved.

**This copy, the worked example, was not run**: its figures are the owner's repository's.

<!-- example: end -->

### The trial count

**How many variants were ranked in each experiment, plus any excluded run**, published as item 3 of
the bar in `AGENTS.md` asks: every book priced, in every iteration, how the total was reached, and
which settings were chosen after a result was seen. Each trial's Sharpe is in
`Experiments/trials.csv`.

<!-- example: begin -->

**524 in the repository**: 362 books of Experiment 1's earlier versions, 8 of its two rewrites, and
154 of Experiment 2. A trial is one portfolio priced; a cost row or a sub-period of the same
iteration adds none, and a re-run byte for byte adds none.

| Read when | Running total, Experiment 1's 362 earlier books included |
| --- | ---: |
| iterations 1 to 4 | 366, 370, 374, 378 |
| iterations 5 to 10 | 382, 387, 392, 396, 400, 405 |
| iteration 11, twenty random books | 425 |
| iterations 12 to 14 | 433, 444, 470 |
| iterations 15 to 17 | 474, 480, 482 |
| two more books of iteration 16's set, in a run stopped before any figure was read | 484 |
| iterations 18 to 20 | 488, 492, 496 |
| the high-or-no-new-low probe; iteration 21; the 42-day probe | 497, 501, 502 |
| iteration 19 at the close; at 10 bp; the 25% cap; the other caps; the commission a share | 503, 505, 506, 510, 512 |
| **iteration 22** | **516** |
| Experiment 1's two rewrites, 8 books more: the repository | **524** |

**What the count means.** The best of many tries looks good by chance ([Bailey and
others](Bibliotheca/Papers/Bailey_Borwein_LopezDePrado_Zhu_2014_Pseudo_Mathematics_And_Financial_Charlatanism.md);
[Harvey, Liu &
Zhu](Bibliotheca/Papers/Harvey_Liu_Zhu_2016_And_The_Cross_Section_Of_Expected_Returns.md)). The
deflated Sharpe of [Bailey & López de
Prado](Bibliotheca/Papers/Bailey_LopezDePrado_2014_The_Deflated_Sharpe_Ratio.md) is the measure that
would say whether this one survives its own search. It needs every trial's Sharpe, and they were not
all kept: this repository has no `Experiments/trials.csv`, and none is rebuilt after the fact.

**Counted by idea, ten.** A portfolio is not an idea: the 524 hold controls, random books and
settings. Grouped by the question each asked, Experiment 1 and the 22 iterations held ten. The
grouping is a judgment, made on 2026-12-17 after every result was known; it adds no trial and
removes none.

| Idea | Iterations |
| --- | --- |
| the golden cross alone | Experiment 1 |
| the price above its 200-day average | 1, 2 |
| the 12-month return | 3 |
| leaving under the 100-day average | 4 |
| **the recent yearly high** | 5, 8, 11, 14, 19, 20, **22** |
| the cross alone in a strong market | 6, 7 |
| growing sales | 9 |
| another book in the market's extremes or a panic | 10, 15, 16, 17, 18 |
| at least 50 names | 12, 13 |
| the price above a rising 50-day average | 21 |

Beside them, one probe, the recent high or no new low, and 33 signals beside the cross screened
without a book of their own for most, 19 of them by the time the recent high was chosen (tags
`experiment-2-e` and `experiment-2-market-extremes`).

**Against chance**, iteration 11 at the flat 5 bp row: a Sharpe of 0.325 against 0.058 to 0.280 for
the 19 random books read whole, the twentieth excluded (`FINDINGS_2.md` at
`experiment-2-random-books`). Each random book replaces the signal and the ranking together, and the
final version has none of its own.

<!-- example: end -->

### The sealed period

**The choice made at step 2, and every opening since**: the first sealed date, a holdout of names,
or none, and why, in the owner's words. Then one line per opening — the date, the experiment and
its iteration, the book, and its figure beside the development period's. Append only. A period
opened twice for one rule is no longer sealed for it: say so.

<!-- example: begin -->

**None.** The window, 1999-12-31 to 2026-10-31, was fixed, and both experiments had run over all of
it, before the template kept a sealed period, at example 2.1.0. Sealing part of it now would seal
dates already seen, so `sealed_from` is empty. Its evidence out of sample is paper trading.

<!-- example: end -->

---

## What stands — reuse, do not rebuild

A result, a module or a method later work should start from rather than re-derive. One line each,
with its number.

<!-- example: begin -->

- **The recent high over the golden cross alone**: +0.129 of Sharpe and a worst fall 19.6 points
  shallower (Experiment 2, prediction 1).
- **The weighting by traded value over equal weight**: +0.059 of Sharpe in Experiment 1, +0.067 in
  Experiment 2. Why is not known.
- **A sale on a name's last priced day**: no cash left waiting; all 42 such exits of the final book
  were acquisitions or mergers.

<!-- example: end -->

## What is closed — do not re-propose without a new argument

Each rejected idea, with the number that rejected it. This list is what stops the next person
repeating it.

<!-- example: begin -->

| Idea | What rejected it |
| --- | --- |
| The golden cross alone, to beat the index | 0 of 8 settings beat the Core at a flat 5 bp (this file at commit `ec03b6d`); 0.194 and 0.207 at the final costs |
| A sector limit at 50% as a source of return | a risk limit only: +0.008 of Sharpe, volatility and worst fall lower (Experiment 1) |
| Other exits from the cross: Faber's filter, a 2% band, A or B, D | each falsified or within noise, iterations 1 to 4 |
| Switching the recent high off in strong markets, or under the index's own trend | +0.002 and −0.039 of Sharpe, iterations 6 and 7 |
| A sales-growth filter | within 0.003, iteration 9 |
| A book for the market's extremes, or for a panic | falsified, or one episode carried it; removed on the owner's word, iterations 10 and 15 to 18 |
| A floor of 50 names | a fall 3.6 points deeper, iteration 13 |
| Weekly rebalancing | 0.250 against the monthly 0.280 at the same cost and fill |
| Another age for the yearly high: 21, 42, 126 days | 0.269, 0.232 and 0.271, each under the 63 days beside it |
| A price above a rising 50-day average | 0.102, iteration 21 |

<!-- example: end -->

### The uncomfortable one

The finding that qualifies the idea itself rather than a lever — the claim in `OBJECTIVE.md` that
turned out weaker than stated. Every honest project has one; write it here rather than letting it
sit in a findings file.

<!-- example: begin -->

[*The uncomfortable part, first*](#the-uncomfortable-part-first), above, is this section, moved to
where a reader starts.

<!-- example: end -->

## Open leads, ranked

The single highest-value run outstanding, and what it would settle. Then the next.

<!-- example: begin -->

Evidence still missing, for whoever opens the work; none is planned.

1. **Days on paper**, the only evidence out of sample.
2. **A sweep with a control at each setting**: gate row P3.
3. **The deflated Sharpe**, from now on with every trial's Sharpe kept.
4. **A measured cost of trading at the close**, which decides the comparison with the index. Net
   results are the only ones that count, and costs take most from the books that trade most
   ([Novy-Marx &
   Velikov](Bibliotheca/Papers/NovyMarx_Velikov_2016_A_Taxonomy_Of_Anomalies_And_Their_Trading_Costs.md)).
5. **Random books of the final version's shape**: whether its residual beats a draw.

<!-- example: end -->

## Excluded runs

Variants removed from the tables above, each by name with its reason, rather than reported with a
caveat. **A metric computed over a truncated or rejected run does not belong in the same column as
a complete one.**

| Variant | Why |
| --- | --- |
| | what went wrong, how it was caught, and what now prevents it |

<!-- example: begin -->

**In short:** nothing was left out of the final figures. The list is of earlier versions.

**Neither experiment's final run excluded any**: eight engine runs, all read whole. The earlier
versions' exclusions:

| Variant | Why |
| --- | --- |
| Experiment 2, iteration 17, run of 2026-12-13 | **None**: 16 engine runs, all read whole (tag `experiment-2-index-drawdown`) |
| Experiment 2, iteration 16, run of 2026-12-12, the first pricing at 99.5% | **The rule at the pre-registered costs, over the window and over 1999–2008**; every other run repriced at 99.0% with them: the engine stopped the rule on 2008-10-31 for want of \$512.34 of cash, valued to 2008-10-30 (32.9% and 98.1% of their days); all three books struck again at 99.0% by the fallback the blueprint named, and none of the 18 runs at 99.0% excluded (that run's own list, its findings at the tag `experiment-2-oversold-drawdown`) |
| Experiment 2, iteration 15, run of 2026-12-12 | **None**: 20 engine runs, all read whole (tag `experiment-2-beta-extremes`) |
| Experiment 2, iteration 14, run of 2026-12-11, thirteen runs — at the pre-registered costs `peak_exit_21` and random books 01, 02, 04, 06, 07, 12, 13, 14, 15, 17, 18 and 20 | **Truncated**: the engine stopped valuing for want of cash, `peak_exit_21` on 2000-04-28 after 1.2% of the window, ten random books on 2008-11-28 and random 07 and 20 on 2008-12-31, caught by Verify's count of valued days against the window's. None is a book the fallback reads, so it was not taken. Listed in that run's findings, at the tag `experiment-2-last-day-sale`; all thirteen read whole at the flat row; not redrawn |
| Experiment 2, iteration 13, final run of 2026-12-10 to 2026-12-11, two runs — at the pre-registered costs `threshold_100` and `peak_exit_21` | **Truncated**: the engine stopped valuing for want of cash, `threshold_100` on 2008-10-31 after 32.9% of the window and `peak_exit_21` on 2000-04-28 after 1.2%, caught by Verify's count of valued days against the window's. Neither is a book the fallback reads, so it was not taken. Listed in that run's `excluded_runs.csv`, at the tag `experiment-2-floor-and-sale`; both read whole at the flat row |
| Experiment 2, iteration 11, run of 2026-12-09, twelve runs — at the pre-registered costs random books 01, 02, 03, 04, 05, 07, 09, 10, 15, 16 and 19; at the flat row random book 10 | **Truncated**: the engine stopped valuing for want of cash, ten books in November and December 2008 and random 10 on 2000-02-29, caught by Verify's count of valued days against the window's. Listed in that run's `excluded_runs.csv`, at the tag `experiment-2-random-books`; not redrawn, and no smaller count read in their place |
| Experiment 1, the rewrite, final run of 2026-12-10 to 2026-12-11 | **None**: 20 engine runs, all read whole (tag `experiment-1-two-cost-rows`) |
| Experiment 1, replaced version (tag `experiment-1-two-day-top-up`), run of 2026-11-24, nine runs — at the pre-registered costs random books 02, 05, 07, 09, 13, 16, 17, 19 and 20 | **Truncated**: the engine stopped valuing with a "Cash error", in 2000 or in the autumn of 2008, caught by Verify's count of valued days against the window's. Listed in that version's `FINDINGS_1.md`, at its tag, *Excluded runs*; at the flat row all twenty are whole |
| Experiment 1, replaced version at 100% invested, run of 2026-11-19 — the rule at the pre-registered costs and its 1999–2008 sub-period | **Truncated**: "Cash error" on 2008-07-01; every book struck 99.5% instead, the fallback the blueprint named, and nothing of the 100% run read (`JOURNAL_1.md`, 2026-11-19) |
| Experiment 1, third version (tag `experiment-1-reinvest-v2`), run of 2026-11-18, eleven runs — at the pre-registered costs random books 02, 05, 07, 09, 10, 13, 16, 19 and 20; at the flat row random book 10; the control at \$100,000 | **Truncated**: the engine stopped valuing with a "Cash error", caught by Verify's count of valued days against the window's. Listed in that version's `FINDINGS_1.md`, at its tag, *Excluded runs* |
| Experiment 1, second pass, run of 2026-11-17, twenty-one runs — at the pre-registered costs all twenty random books and the 20/100 cross | **Truncated**: the engine stopped valuing at a rebalance, caught by Verify's count of valued days against the window's |
| Experiment 1, the rewrite's first draft, run of 2026-11-17, all 104 runs — 55 of them out of cash, the rule's included | **Not read**: the book at 100% with a 0.5% reserve; the blueprint was amended before any result was read (`JOURNAL_1.md`, 2026-11-17) |
| Experiment 1, first pass, run of 2026-11-16, twenty-four runs — at the pre-registered costs random books 01–08 and 10–20, the 21-day traded-value setting, the 20/100 cross, and the rule and the control at \$100,000; at the flat row random book 12 | **Truncated**, as above; the same twenty-four as Golden-Flow's run of 2026-11-08 |

<!-- example: end -->

## Known limitations

| # | Limitation | Effect |
| --- | --- | --- |
| 1 | **Nothing is out of sample** until a frozen book has days on paper after its freeze | Every number here is in-sample, and in-sample selection is what the deflation literature warns about |
| 2 | **A control arm differing in exactly one thing**, item 9 of the bar in `AGENTS.md`, is missing from any experiment that claims a margin | Which lever earned that margin is inferred from per-lever rows, not measured |
| 3 | Classification buckets use today's labels, not point-in-time | Anything reclassified mid-window is misattributed before its move — the `current_*` prefix marks exactly this |
| 4 | Delisting exits use one day of hindsight | A position is sold on the last day it still has a fill price, knowable only the day after |
| 5 | Curator output is not reproducible across download dates | Dividend adjustment is computed from the present, so a re-pull rebases every adjusted column |
| 6 | The Deflated Sharpe Ratio has never been computed | The one number that would say whether a winner survives its own trial count |

> **Under the bar in [`AGENTS.md`](AGENTS.md), most numbers above are a reason to run an experiment
> rather than a result.**

<!-- example: begin -->

| # | Limitation | Effect |
| --- | --- | --- |
| 1 | **Nothing is out of sample** until a frozen book has days on paper | every number here is in sample |
| 2 | **Little slippage** | \$0.0025 a share, about 0.4 bp of the dollars traded; 10 bp puts the book under the index. Every order fills at the official close. Impact, a minimum a ticket and taxes are not modelled |
| 3 | **The figures read slightly low** | the commission is slightly overstated, and every CAGR and Sharpe reads low, the index's with the book's; the comparisons stand |
| 4 | **Capacity is stated, not modelled** | \$3.3 million for the worst trade at 1% of its 63-day traded value |
| 5 | A held name is sold at the close of its last priced day | one day of hindsight; all 42 exits of the final book were acquisitions or mergers. Experiment 1's control sold WorldCom and Lehman that way |
| 6 | Sector labels are today's | attribution by sector, and Experiment 1's sector limit, misplace a name before it was reclassified |
| 7 | The Curator's files change with the download date | dividends are adjusted from the present, so a new download rebases every adjusted column. The figures here are of the files of 2026-12-10 |
| 8 | The engine buys whole shares at the adjusted price | a name split in reverse later looks dear in the past |
| 9 | The gate and the ranking are not told apart | the same names held equally leave 15 points of residual where the rule leaves 209, so most of it comes with the sizing; whether that is skill or luck was not tested |

<!-- example: end -->
