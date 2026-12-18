import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Experiment 2, iteration 22 — the golden cross with a recent high, monthly, at the close

    **Once a month, own the stocks in a golden cross that made a new yearly high in the last
    quarter, the most traded first.**

    **Steps 4, 5 and 6 of 8 — portfolio, backtest, attribution — for one idea.**

    **It produces** four books in `Portfolio/`, their track records in `Backtest/` and a breakdown
    of each return in `Attribution/`. **It prevents** a good signal in a portfolio nobody could
    hold, paper returns that real trading would have erased, and factor beta sold as alpha.

    The rule is [`BLUEPRINT_2.md`](BLUEPRINT_2.md)'s, committed before this notebook held a line of
    it. On the first trading day of each month, at the close: the KN US Equity Core's members whose
    50-day average was above their 200-day one the day before and whose highest price of the last 252
    trading days was made 63 trading days ago or less, ranked and weighted by 63-day traded value,
    no weight above 25% and none below 1%, no sector cap. Every book is struck through a 0.5-point
    band and 99.0% invested, and **a held name whose prices stop is sold at the close of its last
    priced day**, its weight poured into the names still held. Cash is paid the Fed funds rate less
    half a point; one cost row, 0.75 cents a share, slippage in it; from 1999-12-31 to 2026-10-31.
    **Every figure comes from the engine or the attribution library**; this notebook only writes
    books, asks for their prices and reads the answers.

    **The final version, chosen by the owner on 2026-12-14** after a probe of this rule, so its
    level was known before this run (`JOURNAL_2.md`). What the run settles is its control, its two
    descriptive books and its attribution. The four books are `golden_cross_recent_high`, the rule;
    `golden_cross_50_200`, the control, the same book with the golden cross alone; `no_signal`, the
    most traded members on every date; and `equal_weight`, the rule's names equally weighted.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Position in the pipeline

    This notebook is **only the strategy**. The universe and the data are built by earlier stages and
    are simply read here:

    ```
    Universe/universe_marimo.py   ->  Security_Master.csv, Data_Issues.csv, Window.csv
    Data/curator.py               ->  Data/Curator/Time_Series/     m_*, f_* + every c_*  <- read here
    Data/refinery.py              ->  Data/Refinery/Time_Series/    two r_* columns  <- read here
    Data/analyzer_marimo.py       ->  the measurements the blueprint's predictions came from
            |
            v
    experiment_2_marimo.py        ->  Portfolio/  ->  Backtest/  ->  Attribution/
    ```

    **Run `Data/refinery.py` before this notebook**: the signal, `r_golden_cross_exit_no_peak_63`, and
    its point-in-time flag, `r_eligible_golden_cross_exit_no_peak_63`, are the Refinery's; every
    other column, the control's golden cross included, is the Curator's, as in Experiment 1.

    **What this notebook does not do.** It does not download anything, profile the universe, or
    compute a signal. A number about the data itself belongs in the Universe or Data stage.

    **Four modules beside this notebook are shared by every experiment** — `securities_panel.py`,
    `portfolio_construction.py`, `backtest_engine.py` and `attribution_analysis.py`, one per Lab
    library — and no strategy column is named in any of them.

    ## The section contract

    | Section | Contains |
    | --- | --- |
    | 0 · Setup | paths, and **the strategy's columns** — the only strategy names outside the rule |
    | 1 · The panel | load the curated files and the refined signal, reshape them, and the rebalance calendar |
    | 2 · The rule | selection, sizing, timing. **The one cell you write** |
    | 2.1 · Invariants | what every rule must pass, whatever it is |
    | 3 · Construction | the book, and the diagnostics a person would run it on |
    | 4 · Backtest | the engine, guarded; costs and cash priced inside it |
    | 4.1 · The condition | the rule against its control: prediction 1, the four books, the falls, turnover and costs, the cash and the exits |
    | 5 · Attribution | where the return came from, guarded the same way |
    | 6 · Counterfactuals | what each of the four books separates, and the months beaten |
    | 7 · Verdict | the predictions, what it concluded **in words**, and the gate's criteria 1 to 4 |
    | 8 · Verify | assertions that raise when the output is wrong |
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 0 · Setup

    Three price roles, two columns, and getting them out of step is silent:

    | Role | Column | Why |
    | --- | --- | --- |
    | Daily mark | `c_close_dividend_and_split_adjusted` | the total-return close the Curator rebuilt from the exact close and the actions |
    | Fill | `c_close_dividend_and_split_adjusted` | the close of the target date, a market-on-close order, on the same basis; the rule read the close of the day before, so no fill is at the close it read |
    | Commission price | `m_close` | the unadjusted close a ticket shows, and the order's share count; commission is 0.75 cents on each |

    Every cost is the engine's: 0.75 cents a share, 0.5 of commission and 0.25 for slippage,
    charged together as a commission, and the interest on cash from FRED's `DFF` less half a point,
    which is also the risk-free rate of every Sharpe ratio below. Experiment 1 is priced the same way.
    """)
    return


@app.cell
def _():
    import os
    import pathlib
    import sys
    import time

    import numpy
    import pandas

    # Every path below is relative to the repository root, whichever folder the notebook started in.
    NOTEBOOK_DIRECTORY = pathlib.Path.cwd()
    REPOSITORY_ROOT = next(
        folder
        for folder in (NOTEBOOK_DIRECTORY, *NOTEBOOK_DIRECTORY.parents)
        if (folder / "Experiments").is_dir() and (folder / "Universe").is_dir()
    )
    os.chdir(REPOSITORY_ROOT)
    sys.path.insert(0, str(REPOSITORY_ROOT / "Experiments"))
    sys.path.insert(0, str(REPOSITORY_ROOT / "Data"))

    import attribution_analysis  # noqa: E402 - the paths above have to exist first
    import backtest_engine  # noqa: E402
    import hand_supplied  # noqa: E402
    import portfolio_construction  # noqa: E402
    import securities_panel  # noqa: E402

    EXPERIMENT_DIRECTORY = REPOSITORY_ROOT / "Experiments" / "Experiment_2"

    # The window, the bounds, the band and the columns, as BLUEPRINT_2.md fixed them.
    WINDOW_START = pandas.Timestamp("1999-12-31")
    # The sealed period: the blueprint keeps it sealed, and US-Golden-Flow keeps none. Only a
    # blueprint that opens it sets this to True; the window then ends the day before it.
    OPEN_SEALED_PERIOD = False
    WINDOW_END = securities_panel.last_readable_day(
        pandas.Timestamp("2026-10-31"),
        OPEN_SEALED_PERIOD,
    )
    MAXIMUM_WEIGHT = 0.25
    MINIMUM_WEIGHT = 0.01
    BAND = 0.005
    # No sector cap in any book: the KN sector is read by attribution alone. The golden cross is
    # the control's signal, and its 200-day history the warm-up of the control and no_signal.
    CROSS_COLUMN = "c_golden_cross_50_200"
    # The signal, a 1/0 state -- the golden cross on and the highest high of the last 252 trading days
    # 63 days old or younger, null until known -- and the Refinery's point-in-time flag the rule
    # reads: a member with the signal on at the prior close.
    SIGNAL_COLUMN = "r_golden_cross_exit_no_peak_63"
    ELIGIBLE_COLUMN = "r_eligible_golden_cross_exit_no_peak_63"
    SCORE_COLUMN = "c_traded_value_sma_63d"
    MEMBERSHIP_COLUMN = "c_index_weight"
    # Every book fills at the target date's close, the column it marks on, a market-on-close order;
    # commission and the order's share count read the unadjusted close.
    FILL_COLUMN = "c_close_dividend_and_split_adjusted"
    MARK_COLUMN = "c_close_dividend_and_split_adjusted"
    COMMISSION_PRICE_COLUMN = "m_close"

    # The one cost row every verdict is read at: $0.0075 a share, slippage in it, the owner's
    # decision of 2026-12-14, after the earlier results were seen (JOURNAL_2.md).
    INITIAL_CAPITAL = 1_000_000
    COMMISSION_MODEL = "per_share"
    COMMISSION_DOLLARS_PER_SHARE = 0.0075
    SLIPPAGE_MODEL = "basis_points"
    SLIPPAGE_BASIS_POINTS = 0.0
    COST_ROW = "per_share_0075"
    COST_SUFFIX = ", per share"
    # The engine's buffer for costs, 1%, and every book struck 99.0% invested.
    CASH_RESERVE = 0.01
    INVESTED = 0.990
    # Lead 2: the probe of this rule, 2026-12-14 (JOURNAL_2.md), and how near the run has to come:
    # the probe struck its own sale dates alone, this run those of the four books together.
    PROBE = {
        "Sharpe": 0.323,
        "CAGR": 0.1018,
        "max drawdown": -0.596,
    }
    PROBE_TOLERANCE = {
        "Sharpe": 0.005,
        "CAGR": 0.001,
        "max drawdown": 0.005,
    }
    # The four books, named for what each is: the rule, its control -- the same book with the golden
    # cross alone -- the most traded members on every date, and the rule's names equally weighted.
    RULE = "golden_cross_recent_high"
    GOLDEN_CROSS = "golden_cross_50_200"
    NO_SIGNAL = "no_signal"
    EQUAL_WEIGHT = "equal_weight"
    BOOKS = (
        RULE,
        GOLDEN_CROSS,
        NO_SIGNAL,
        EQUAL_WEIGHT,
    )
    # The books Verify refuses to see excluded: the condition and the gate stand on them.
    GUARDED_BOOKS = (
        RULE,
        GOLDEN_CROSS,
        EQUAL_WEIGHT,
    )
    # A run the engine stopped valuing before its window's end is excluded by name, never read.
    VALUED_SHARE_REQUIRED = 0.99
    UNVALUED_DAYS_AT_END_ALLOWED = 5
    # The four books attributed in all three passes, as the KaxaNuk Lab imports them: Attribution
    # Analysis's own workbook, written from the same result the tables below are read from.
    ATTRIBUTED_BOOKS = BOOKS
    LAB_REPORT_BOOKS = {
        f"{name}{COST_SUFFIX}": f"{name}_{COST_ROW}"
        for name in ATTRIBUTED_BOOKS
    }
    # Engine batches at once: each loads the whole universe, so more than six compete for the disk.
    WORKERS = 6
    # Attribution books at once: each holds the universe's returns and the factor files in memory.
    ATTRIBUTION_WORKERS = 2

    # The window is the universe notebook's, and the exclusions are its register's blocking rows: the
    # blueprint fixed both, and a run on anything else is not this experiment.
    window_written = pandas.read_csv("Universe/Window.csv")
    issues = pandas.read_csv("Universe/Data_Issues.csv").fillna("")
    blocking = issues[
        (issues["severity"] == "blocking") & ~issues["check"].str.startswith("missing file")
    ]
    EXCLUDED = tuple(sorted({
        identifier
        for identifiers in blocking["identifiers"]
        for identifier in str(identifiers).split()
    }))
    print(f"window {WINDOW_START.date()} to {WINDOW_END.date()}; the universe notebook's: "
          f"{window_written['window_start'].iloc[0]} to {window_written['window_end'].iloc[0]}")
    print(f"excluded by name: {', '.join(EXCLUDED)}")
    print(f"engine installed: {backtest_engine.ENGINE_INSTALLED}; "
          f"attribution installed: {attribution_analysis.LIBRARY_INSTALLED}")
    return (
        OPEN_SEALED_PERIOD,
        ATTRIBUTED_BOOKS,
        ATTRIBUTION_WORKERS,
        BAND,
        BOOKS,
        CASH_RESERVE,
        COMMISSION_DOLLARS_PER_SHARE,
        COMMISSION_MODEL,
        COMMISSION_PRICE_COLUMN,
        COST_ROW,
        CROSS_COLUMN,
        ELIGIBLE_COLUMN,
        EQUAL_WEIGHT,
        EXCLUDED,
        EXPERIMENT_DIRECTORY,
        FILL_COLUMN,
        COST_SUFFIX,
        GOLDEN_CROSS,
        GUARDED_BOOKS,
        INITIAL_CAPITAL,
        INVESTED,
        LAB_REPORT_BOOKS,
        MARK_COLUMN,
        MAXIMUM_WEIGHT,
        MEMBERSHIP_COLUMN,
        MINIMUM_WEIGHT,
        NO_SIGNAL,
        PROBE,
        PROBE_TOLERANCE,
        RULE,
        SCORE_COLUMN,
        SIGNAL_COLUMN,
        SLIPPAGE_BASIS_POINTS,
        SLIPPAGE_MODEL,
        UNVALUED_DAYS_AT_END_ALLOWED,
        VALUED_SHARE_REQUIRED,
        WINDOW_END,
        WINDOW_START,
        WORKERS,
        attribution_analysis,
        backtest_engine,
        hand_supplied,
        numpy,
        pandas,
        portfolio_construction,
        securities_panel,
        time,
        window_written,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 · The panel

    Load the curated files and the refined signal, resolve **one position per security**, and reshape to `dates x
    securities` matrices. Then the calendar: **the first trading day of each month**, the window's
    first month included; each book is decided on the close before it and filled at its close.
    """)
    return


@app.cell
def _(
    CROSS_COLUMN,
    ELIGIBLE_COLUMN,
    EXCLUDED,
    FILL_COLUMN,
    MARK_COLUMN,
    MEMBERSHIP_COLUMN,
    SCORE_COLUMN,
    SIGNAL_COLUMN,
    WINDOW_END,
    WINDOW_START,
    pandas,
    portfolio_construction,
    securities_panel,
    time,
):
    _started = time.perf_counter()
    # The fill and the mark are the same column, the close, so it is read once.
    COLUMNS = (
        CROSS_COLUMN,
        SCORE_COLUMN,
        MEMBERSHIP_COLUMN,
        MARK_COLUMN,
    )
    matrices = securities_panel.load_matrices(COLUMNS)
    # The signal and its flag are the Refinery's, read once and put on the Curator panel's dates
    # and positions, so every matrix below lines up.
    refined = securities_panel.load_matrices(
        (SIGNAL_COLUMN, ELIGIBLE_COLUMN),
        directory=securities_panel.REFINED_PANEL_DIRECTORY,
    )
    panel_dates = matrices[FILL_COLUMN].index
    panel_positions = matrices[FILL_COLUMN].columns
    refined_on_panel = {
        name: matrix.reindex(
            index=panel_dates,
            columns=panel_positions,
        )
        for name, matrix in refined.items()
    }
    every_matrix = {**matrices, **refined_on_panel}
    # Nothing after the window's last day is read by any cell below.
    cut = {
        name: matrix.loc[:WINDOW_END]
        for name, matrix in every_matrix.items()
    }
    membership = cut[MEMBERSHIP_COLUMN].fillna(0.0) > 0
    # A name is tradable on a day it has a close to fill at; the rule cell takes the one day of
    # hindsight the last-day sale needs.
    priced = cut[FILL_COLUMN].notna()
    allowed = pandas.Series(
        ~cut[FILL_COLUMN].columns.isin(EXCLUDED),
        index=cut[FILL_COLUMN].columns,
    )
    calendar = cut[FILL_COLUMN].index
    window_days = calendar[(calendar >= WINDOW_START) & (calendar <= WINDOW_END)]
    # The first trading day of each month: the earliest window day of the month, the window's first
    # month included.
    MONTHLY_DATES = portfolio_construction.first_trading_days_of_month(window_days)
    # The rule's target dates: the first trading day of each month, and nothing else.
    REBALANCE_DATES = MONTHLY_DATES
    print(f"panel: {len(calendar)} dates x {len(allowed)} positions; window: {len(window_days)} days")
    print(f"target dates, the monthly dates: {len(REBALANCE_DATES)}, the first "
          f"{REBALANCE_DATES[0].date()}, the last {REBALANCE_DATES[-1].date()}")
    print(f"members per window day: {int(membership.loc[window_days].sum(axis=1).min())} "
          f"to {int(membership.loc[window_days].sum(axis=1).max())}")
    print(f"refined positions not on the Curator panel: "
          f"{len(refined[SIGNAL_COLUMN].columns.difference(panel_positions))}")
    print(f"the panel loaded in {time.perf_counter() - _started:.1f} seconds")
    return (
        MONTHLY_DATES,
        REBALANCE_DATES,
        allowed,
        cut,
        membership,
        priced,
        window_days,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 · The rule — the one cell you write

    | Object | Type | Meaning |
    | --- | --- | --- |
    | `MONTHLY_DATES` | a date index | the first trading day of each month |
    | `REBALANCE_DATES` | a date index | the target dates: the monthly dates, and nothing else |
    | `target_weights` | `REBALANCE_DATES x securities`, rows at most 1.0 | the rule's target on each date: the members with the signal on at the prior close, the most traded first, 1% to 25% a name |
    | `struck_weights` | the struck dates `x securities` | the book actually struck: the target, except where the band leaves a held name as it drifted, and on a sale date the held names with a sold name's weight poured in |

    **Rows sum to at most one.** The rest is dollar cash, which the engine pays the cash rate.

    ### The look-aheads, stated

    **The lag.** Everything the rule reads on a target date d — membership, the signal and its
    warm-up, the control's golden cross and its 200-day history, the traded value, the band's
    drifted weights — is read at the close of the trading day before d; the fill is d's close, a market-on-close
    order, so no fill is at the close the rule read. **The one condition read on d** is that the name has a close to fill
    at.

    **The last-day sale, one day of hindsight.** A held name is sold at the close of its last
    priced day L, the last day its file has a close before the prices' end; a name whose L is a
    target date is left out of that date's book. That L is the last day is in the data only the day
    after, so every book takes one day of hindsight there, disclosed in the blueprint: for an
    acquisition it was known, for a bankruptcy or a halt it was not. Sold at the close of L, the
    book takes the whole of L's move, as the engine's own sale at the last price would; the
    hindsight left is only knowing that L is the last day, which a sale at the close barely uses.
    Section 4.1 reports each exit's class and, for those not acquisitions, the move from the close
    before L to the close of L, which the book took.
    """)
    return


@app.cell
def _(
    BAND,
    CROSS_COLUMN,
    ELIGIBLE_COLUMN,
    EQUAL_WEIGHT,
    FILL_COLUMN,
    GOLDEN_CROSS,
    INVESTED,
    MARK_COLUMN,
    MAXIMUM_WEIGHT,
    MINIMUM_WEIGHT,
    NO_SIGNAL,
    REBALANCE_DATES,
    RULE,
    SCORE_COLUMN,
    SIGNAL_COLUMN,
    allowed,
    cut,
    membership,
    pandas,
    portfolio_construction,
    priced,
    time,
):
    # The rule, from BLUEPRINT_2.md, iteration 22. The pool on a target date d, the first trading
    # day of a month: a member at the close before d with a traded value then, not excluded by
    # name, with a close on d to fill at and a price the day after, so a name whose last priced day
    # is d is left out of d's book. The signal and the golden cross are both known from the 200th
    # day, so the rule and the control read the same pool and differ in the recent high alone.
    _started = time.perf_counter()
    member_before = membership.shift(1, fill_value=False)
    base_before = (
        member_before
        & cut[SCORE_COLUMN].shift(1).notna()
        & allowed
    )
    priced_through_tomorrow = portfolio_construction.exit_before_price_stops(priced)
    tradable_through_tomorrow = priced & priced_through_tomorrow
    score_before = cut[SCORE_COLUMN].shift(1)
    signal_pool = (
        base_before
        & cut[SIGNAL_COLUMN].shift(1).notna()
        & tradable_through_tomorrow
    ).loc[REBALANCE_DATES]
    # The golden cross's pool, the control's and no_signal's.
    cross_pool = (
        base_before
        & cut[CROSS_COLUMN].shift(1).notna()
        & tradable_through_tomorrow
    ).loc[REBALANCE_DATES]
    signal_eligibility = signal_pool & (cut[ELIGIBLE_COLUMN] == 1).loc[REBALANCE_DATES]
    # The control's eligibility: the golden cross alone at the prior close, in place of the signal.
    cross_eligibility = cross_pool & (cut[CROSS_COLUMN].shift(1) == 1).loc[REBALANCE_DATES]
    # The rule: the signal's book with no sector cap, the bounds setting the count.
    rule_targets = portfolio_construction.bounded_book(
        signal_eligibility,
        cut[SCORE_COLUMN],
        MAXIMUM_WEIGHT,
        MINIMUM_WEIGHT,
    )
    # The control: the same book with the golden cross alone in place of the signal.
    cross_targets = portfolio_construction.bounded_book(
        cross_eligibility,
        cut[SCORE_COLUMN],
        MAXIMUM_WEIGHT,
        MINIMUM_WEIGHT,
    )
    # no_signal: the same book with no signal read, the most traded of the golden cross's pool.
    pool_targets = portfolio_construction.bounded_book(
        cross_pool,
        cut[SCORE_COLUMN],
        MAXIMUM_WEIGHT,
        MINIMUM_WEIGHT,
    )

    def equal_book(targets: "pandas.DataFrame") -> "pandas.DataFrame":
        """The same names equally weighted inside the same cap: equal scores, no floor."""
        rows = {}

        for date in targets.index:
            names = targets.columns[targets.loc[date] > 0]
            rows[date] = portfolio_construction.bounded_by_score(
                pandas.Series(1.0, index=names),
                MAXIMUM_WEIGHT,
                0.0,
            )

        frame = pandas.DataFrame.from_dict(rows, orient="index")

        return frame.reindex(index=targets.index, columns=targets.columns).fillna(0.0)

    # The four books on the same target dates: the rule; the control, the golden cross alone;
    # no_signal, the most traded of the pool; equal_weight, the rule's names equally.
    targets_by_book = {
        RULE: rule_targets,
        GOLDEN_CROSS: cross_targets,
        NO_SIGNAL: pool_targets,
        EQUAL_WEIGHT: equal_book(rule_targets),
    }
    # Every book trades on the same dates: the target dates and the sale dates of the four
    # together.
    shared_sales = pandas.DatetimeIndex([])

    for _targets in targets_by_book.values():
        shared_sales = shared_sales.union(
            portfolio_construction.last_day_sale_dates(_targets, cut[FILL_COLUMN])
        )

    def strike(targets: "pandas.DataFrame", sized_equally: bool) -> "pandas.DataFrame":
        """
        The book struck on each date: the target, except where the band keeps a held name.

        The traded names take up what the kept names leave of the invested share, inside the 25%
        cap, no sector cap. Marks are the prior close and fills d's close. On a sale date the book
        is poured, never re-struck: a name sold at the close of its last priced day goes into the
        names still held, by traded value at the prior close, or equally for `equal_weight`; every
        other name is written as it drifted, and a book that lost nothing that day writes no order.
        """
        return portfolio_construction.banded_book(
            targets,
            cut[MARK_COLUMN].shift(1),
            cut[FILL_COLUMN],
            BAND,
            maximum_weight=MAXIMUM_WEIGHT,
            invested=INVESTED,
            top_up_dates=shared_sales,
            top_up_scores=None if sized_equally else score_before,
            sell_on_last_day=True,
        )

    books = {
        _name: strike(_targets, sized_equally=_name == EQUAL_WEIGHT)
        for _name, _targets in targets_by_book.items()
    }
    target_weights = targets_by_book[RULE]
    struck_weights = books[RULE]
    print(f"target dates: {len(REBALANCE_DATES)}; sale dates shared by the four books: "
          f"{len(shared_sales.difference(REBALANCE_DATES))}")

    for _name, _book_targets in targets_by_book.items():
        _counts = (_book_targets > 0).sum(axis=1)
        print(f"{_name}, names per target date: {int(_counts.min())} to {int(_counts.max())}, "
              f"median {float(_counts.median()):.0f}")

    for _name, _book in books.items():
        print(f"{_name}, invested, struck: {float(_book.sum(axis=1).min()):.3f} to "
              f"{float(_book.sum(axis=1).max()):.3f}, mean {float(_book.sum(axis=1).mean()):.4f}")

    print(f"the rule struck in {time.perf_counter() - _started:.1f} seconds")
    return (
        books,
        priced_through_tomorrow,
        shared_sales,
        struck_weights,
        target_weights,
        targets_by_book,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.1 · Invariants

    Cheap to check here, expensive to discover inside a P&L. On **the calendar**: the target dates
    are the first trading day of each month, one in every month of the window, each the earliest
    window day of its month. On the **targets** of every book: never more than
    fully invested, no negative weight, no weight above the cap, every holding a member at the prior
    close with a close on its date and a price the day after, no excluded name; in the rule, the
    control and `no_signal`, no weight under the floor. **Every name the rule holds had the signal
    known and on at the prior close; every name the control holds had the golden cross on then**;
    `equal_weight` holds exactly the rule's names; the Refinery's flag agrees with what it says. On
    the **struck books**: every book struck
    on the target dates and the shared sale dates; never more than fully invested, no negative
    weight, no weight past the cap by more than the band and a point; **a sale date sells only the
    names whose last priced day it is and buys nothing new**.
    """)
    return


@app.cell
def _(
    BAND,
    BOOKS,
    CROSS_COLUMN,
    ELIGIBLE_COLUMN,
    EQUAL_WEIGHT,
    EXCLUDED,
    FILL_COLUMN,
    GOLDEN_CROSS,
    MAXIMUM_WEIGHT,
    MINIMUM_WEIGHT,
    MONTHLY_DATES,
    REBALANCE_DATES,
    RULE,
    SIGNAL_COLUMN,
    allowed,
    books,
    cut,
    membership,
    pandas,
    priced,
    priced_through_tomorrow,
    shared_sales,
    targets_by_book,
    window_days,
):
    _held = targets_by_book[RULE] > 0
    _control_held = targets_by_book[GOLDEN_CROSS] > 0
    _cross_yesterday = cut[CROSS_COLUMN].shift(1).reindex_like(_held)
    _signal_yesterday = cut[SIGNAL_COLUMN].shift(1).reindex_like(_held)
    # The Refinery's flag against what it says, on the target dates, within the tradable pool -- a
    # close on d, not excluded: a member with the signal on at the prior close.
    _tradable_pool = (priced & allowed).loc[REBALANCE_DATES]
    _flag = (cut[ELIGIBLE_COLUMN] == 1).loc[REBALANCE_DATES]
    _recomputed = (
        membership.shift(1, fill_value=False) & (cut[SIGNAL_COLUMN].shift(1) > 0)
    ).loc[REBALANCE_DATES]
    flag_disagreements = int(((_flag != _recomputed) & _tradable_pool).sum().sum())
    _pool_size = int(_tradable_pool.sum().sum())
    _member_yesterday = membership.shift(1, fill_value=False).reindex_like(_held)
    _priced_today = priced.reindex_like(_held)
    _tomorrow_held = priced_through_tomorrow.reindex_like(_held).fillna(False)
    _struck_dates = REBALANCE_DATES.union(shared_sales)
    # Each window day's calendar month, and the earliest window day in it: a target date is that
    # day, and every month of the window has exactly one.
    _window_months = window_days.to_period("M")
    _month_first = pandas.Series(
        window_days,
        index=window_days,
    ).groupby(_window_months).transform("min")
    _target_months = REBALANCE_DATES.to_period("M")
    invariants = {
        "the target dates are the monthly dates": bool(REBALANCE_DATES.equals(MONTHLY_DATES)),
        "the target dates are the first trading day of each month": bool(
            REBALANCE_DATES.isin(window_days).all()
            and (pandas.DatetimeIndex(_month_first.loc[REBALANCE_DATES]) == REBALANCE_DATES).all()
        ),
        "every month of the window has exactly one target date": bool(
            _target_months.is_unique and set(_target_months) == set(_window_months)
        ),
        "every name the rule holds had the signal known at the prior close": bool(
            (~_held | _signal_yesterday.notna()).all().all()
        ),
        "every name the rule holds had the signal on at the prior close": bool(
            (~_held | (_signal_yesterday > 0)).all().all()
        ),
        "every name the control holds had the golden cross on at the prior close": bool(
            (~_control_held | (_cross_yesterday.reindex_like(_control_held) == 1)).all().all()
        ),
        (
            "the eligibility flag agrees with membership and the signal at the prior close, within "
            "the tradable pool"
        ): flag_disagreements <= 0.0001 * _pool_size,
        "equal_weight holds exactly the rule's names on every target date": bool(
            (targets_by_book[EQUAL_WEIGHT] > 0).equals(_held)
        ),
    }

    for _name in BOOKS:
        _targets = targets_by_book[_name]
        _book_held = _targets > 0
        _struck = books[_name]
        _struck_on_targets = _struck.reindex(REBALANCE_DATES).fillna(0.0)
        invariants[f"{_name}: no target more than fully invested"] = bool(
            (_targets.sum(axis=1) <= 1.0 + 1e-9).all()
        )
        invariants[f"{_name}: no negative target"] = bool((_targets >= -1e-12).all().all())
        invariants[f"{_name}: no target above the cap"] = bool(
            (_targets <= MAXIMUM_WEIGHT + 1e-9).all().all()
        )

        if _name != EQUAL_WEIGHT:
            invariants[f"{_name}: no held target below the floor"] = bool(
                (~_book_held | (_targets >= MINIMUM_WEIGHT - 1e-9)).all().all()
            )

        invariants[f"{_name}: every holding was a member at the prior close"] = bool(
            (~_book_held | _member_yesterday).all().all()
        )
        invariants[f"{_name}: every holding has a close on its date"] = bool(
            (~_book_held | _priced_today).all().all()
        )
        invariants[f"{_name}: no holding is a name on its last priced day"] = bool(
            (~_book_held | _tomorrow_held).all().all()
        )
        invariants[f"{_name}: no excluded name is ever held"] = not bool(
            _book_held[[_excluded for _excluded in EXCLUDED if _excluded in _book_held]].any().any()
        )
        invariants[f"{_name}: struck on the target dates and the shared sale dates"] = bool(
            _struck.index.equals(_struck_dates)
        )
        invariants[f"{_name}: no struck row more than fully invested"] = bool(
            (_struck.sum(axis=1) <= 1.0 + 1e-6).all()
        )
        invariants[f"{_name}: no negative struck weight"] = bool((_struck >= -1e-12).all().all())
        # A kept name is decided at the prior close and written at d's close, so a whole day's move
        # can carry it past the band: a weight past the cap, the band and a point is the rule's only
        # for a name already held whose own move from the prior close to d's close explains it.
        _day_move = (cut[MARK_COLUMN] / cut[MARK_COLUMN].shift(1)).reindex(
            index=_struck_on_targets.index,
            columns=_struck_on_targets.columns,
        ).fillna(1.0)
        _held_before = _struck.shift(1, fill_value=0.0).reindex(
            index=_struck_on_targets.index,
        ) > 0
        _over_cap = _struck_on_targets > MAXIMUM_WEIGHT + BAND + 0.01
        _explained = _held_before & (
            _struck_on_targets / _day_move <= MAXIMUM_WEIGHT + BAND + 0.01
        )
        _past_cap = f"{_name}: no struck weight on a target date past the cap, the band and a point"
        invariants[_past_cap] = bool((~_over_cap | _explained).all().all())
        invariants[f"{_name}: no entry struck above the cap"] = bool(
            (_struck <= MAXIMUM_WEIGHT + 1e-9)
            .where(_struck.shift(1, fill_value=0.0) <= 0, True).all().all()
        )
        # Each sale row beside the row the book held before it, and which names were priced through
        # the day after: those are the names a sale may not sell.
        _is_sale = ~_struck.index.isin(REBALANCE_DATES)
        _sale_rows = _struck.loc[_is_sale]
        _sale_before = _struck.shift(1).fillna(0.0).loc[_is_sale]
        _sale_priced = (priced & priced_through_tomorrow).reindex(
            index=_sale_rows.index,
            columns=_sale_rows.columns,
        ).fillna(False)
        # What each sale row would be had nothing traded since the row before: every name grown by
        # its own fill price, the cash left as it was. A sale pours a sold name's weight only into
        # room under the cap, so a sale-date weight past the cap, the band and a point is the
        # rule's only as the name's own drift, within a fifth of a point for the pour's rescaling.
        _marks = cut[FILL_COLUMN].ffill().reindex(
            index=_struck.index,
            columns=_struck.columns,
        )
        _struck_before = _struck.shift(1).fillna(0.0)
        _grown = _struck_before * (_marks / _marks.shift(1)).fillna(1.0)
        _book_grown = _grown.sum(axis=1) + 1 - _struck_before.sum(axis=1)
        _sale_drifted = _grown.div(_book_grown, axis=0).loc[_is_sale]
        _sale_over = _sale_rows > MAXIMUM_WEIGHT + BAND + 0.01
        invariants[f"{_name}: a sale date buys no name the book did not hold"] = bool(
            (~(_sale_rows > 0) | (_sale_before > 0)).all().all()
        )
        invariants[f"{_name}: a sale date sells only names on their last priced day"] = bool(
            (~((_sale_before > 0) & _sale_priced) | (_sale_rows > 0)).all().all()
        )
        _past_drift = f"{_name}: no sale-date weight past the cap, the band and a point but by drift"
        invariants[_past_drift] = bool(
            (~_sale_over | (_sale_rows <= _sale_drifted + 0.002)).all().all()
        )

    for _name, _passed in invariants.items():
        print(f"{'PASS' if _passed else 'FAIL'}  {_name}")

    print(f"eligibility flag disagreements: {flag_disagreements} of {_pool_size} tradable "
          f"name-dates")
    return (invariants,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 · Construction — is this a book you would actually run?

    | Property | What a bad value would mean |
    | --- | --- |
    | Invested share over time | the eligibility column is not doing what the analyzer says |
    | Orders and turnover | a book nobody could follow by hand at a broker |
    | Holdings and concentration | a "diversified" label on a book that is one or two positions |
    | Group drift | a disguised bet on one group |

    The orders here are the rule's own: every name that enters, leaves, or is traded back to target.
    The engine's own orders, in section 4, are the ones quoted.
    """)
    return


@app.cell
def _(
    MAXIMUM_WEIGHT,
    REBALANCE_DATES,
    SCORE_COLUMN,
    WINDOW_END,
    WINDOW_START,
    cut,
    numpy,
    pandas,
    struck_weights,
    target_weights,
):
    _years = (WINDOW_END - WINDOW_START).days / 365.25
    holdings_count = (struck_weights > 0).sum(axis=1)
    effective_positions = 1 / struck_weights.pow(2).sum(axis=1).replace(0, numpy.nan)
    previous_held = (struck_weights.shift(1).fillna(0.0) > 0)
    # A sale date has no target of its own: every name it holds is poured into, so none is kept.
    targets_on_struck = target_weights.reindex(struck_weights.index).fillna(0.0)
    kept = (
        previous_held
        & (targets_on_struck > 0)
        & ((struck_weights - targets_on_struck).abs() > 1e-9)
    )
    touched = (struck_weights > 0) | previous_held
    orders_per_date = (touched & ~kept).sum(axis=1)
    turnover = struck_weights.diff().abs().sum(axis=1) / 2
    turnover.iloc[0] = struck_weights.iloc[0].sum() / 2
    cap_binding = (target_weights >= MAXIMUM_WEIGHT - 1e-9).any(axis=1)
    construction = pandas.Series({
        "rebalance dates": len(REBALANCE_DATES),
        "sale dates": len(struck_weights) - len(REBALANCE_DATES),
        "rule orders per date, median": float(orders_per_date.median()),
        "rule orders per date, largest": int(orders_per_date.max()),
        "held names kept by the band per date, median": float(kept.sum(axis=1).median()),
        "holdings, median": float(holdings_count.median()),
        "holdings, minimum": int(holdings_count.min()),
        "holdings, maximum": int(holdings_count.max()),
        "share of dates holding 15 to 60 names": round(float(holdings_count.between(15, 60).mean()), 3),
        "effective positions, mean": round(float(effective_positions.mean()), 1),
        "share of rebalance dates the cap binds": round(float(cap_binding.mean()), 3),
        "mean invested share": round(float(struck_weights.sum(axis=1).mean()), 3),
        "lowest invested share": round(float(struck_weights.sum(axis=1).min()), 3),
        "annual turnover, one way, struck to struck": round(float(turnover.sum() / _years), 2),
    })
    print(construction.to_string())
    print("\nmedian holdings and rule orders, by year:")
    print(pandas.DataFrame({
        "holdings": holdings_count.groupby(holdings_count.index.year).median(),
        "orders": orders_per_date.groupby(orders_per_date.index.year).sum(),
    }).to_string())

    # Capacity, gate criterion 4: every trade's size against the name's 63-day traded value at the
    # prior close; the largest book at which a trade stays within a share of that value.
    traded_weight = struck_weights.diff().abs()
    traded_weight.iloc[0] = struck_weights.iloc[0]
    traded_value_before = cut[SCORE_COLUMN].shift(1).reindex(
        index=struck_weights.index,
        columns=struck_weights.columns,
    )
    room = traded_value_before / traded_weight.where(traded_weight > 1e-9)
    capacity_rows = {}

    for _participation in (0.01, 0.05):
        _trade_capacity = (room * _participation).stack().dropna()
        capacity_rows[f"{_participation:.0%} of the name's 63-day traded value"] = {
            "worst trade": float(_trade_capacity.min()),
            "1st percentile of trades": float(_trade_capacity.quantile(0.01)),
            "median trade": float(_trade_capacity.median()),
        }

    capacity = pandas.DataFrame(capacity_rows).T
    print("\ncapacity -- the largest book, in dollars, at which a trade stays within the share:")
    print(capacity.map(lambda value: f"{value:,.0f}").to_string())

    master = pandas.read_csv("Universe/Security_Master.csv").set_index("main_identifier")
    sector_of = master["sector"].reindex(struck_weights.columns).fillna("unknown")
    by_sector = struck_weights.T.groupby(sector_of).sum().T
    yearly_sector = by_sector.groupby(by_sector.index.year).mean()
    top_sectors = yearly_sector.mean().sort_values(ascending=False).head(6).index
    print("\naverage weight by sector (today's labels, indicative), by year:")
    print(yearly_sector[top_sectors].round(3).to_string())
    return capacity, construction


@app.cell
def _(
    EXPERIMENT_DIRECTORY,
    backtest_engine,
    books,
    securities_panel,
):
    # Every book is written under its own name where the KaxaNuk app lists it.
    for _name, _weights in books.items():
        backtest_engine.write_weight_file(
            securities_panel.expand_to_identifiers(_weights),
            EXPERIMENT_DIRECTORY,
            _name,
            backtest_engine.PORTFOLIO_FOLDER,
        )

    print(f"books written where the app lists them: {len(books)}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4 · Backtest — KaxaNuk Backtest Engine

    **The only backtest in the repository**, and results are accepted **net** or not at all. The
    engine fills at the target date's close, adjusted, a market-on-close order, with commission
    and the share count on the unadjusted close; it holds integer shares and a 1% cash reserve,
    charges 0.75 cents a share, slippage in it, pays the cash the Fed funds rate less half a point
    and marks the book daily; every book has already sold a name on its last priced day. **The four
    books are priced once each, over the whole window, in one call**, at the one cost row. A run the engine
    stops is excluded by name, with its reason, and reported; it is not priced again without the
    owner's word, and Verify raises if the rule, the control or `equal_weight` is among them.
    """)
    return


@app.cell
def _(
    CASH_RESERVE,
    COMMISSION_DOLLARS_PER_SHARE,
    COMMISSION_MODEL,
    COMMISSION_PRICE_COLUMN,
    COST_ROW,
    EXPERIMENT_DIRECTORY,
    FILL_COLUMN,
    COST_SUFFIX,
    INITIAL_CAPITAL,
    REBALANCE_DATES,
    SLIPPAGE_BASIS_POINTS,
    SLIPPAGE_MODEL,
    UNVALUED_DAYS_AT_END_ALLOWED,
    VALUED_SHARE_REQUIRED,
    WINDOW_END,
    WORKERS,
    backtest_engine,
    books,
    pandas,
    securities_panel,
    time,
    window_days,
):
    _started = time.perf_counter()
    _first_day = REBALANCE_DATES[0]
    tasks = []
    _names_by_label = {}

    # Each book's weights again under the cost row's name, beneath `Portfolio/`, so the engine's
    # cache and the KaxaNuk app keep the pricing apart from the book the app lists.
    for _name, _weights in books.items():
        _priced_name = f"{_name}_{COST_ROW}"
        backtest_engine.write_weight_file(
            securities_panel.expand_to_identifiers(_weights),
            EXPERIMENT_DIRECTORY,
            _priced_name,
            backtest_engine.VARIANTS_FOLDER,
        )
        tasks.append({
            "experiment_directory": str(EXPERIMENT_DIRECTORY),
            "portfolio_folder": backtest_engine.VARIANTS_FOLDER,
            "portfolio_name": _priced_name,
            "start": _first_day.date().isoformat(),
            "end": WINDOW_END.date().isoformat(),
            "initial_capital": INITIAL_CAPITAL,
            "commission_basis_points": 0.0,
            "commission_model": COMMISSION_MODEL,
            "commission_dollars_per_share": COMMISSION_DOLLARS_PER_SHARE,
            "slippage_model": SLIPPAGE_MODEL,
            "slippage_basis_points": SLIPPAGE_BASIS_POINTS,
            "cash_reserve_percentage": CASH_RESERVE,
            # The fill at the target date's close, adjusted; commission on the unadjusted close.
            "execution_price_column": FILL_COLUMN,
            "commission_price_column": COMMISSION_PRICE_COLUMN,
        })
        _names_by_label[f"{_name}{COST_SUFFIX}"] = _priced_name

    _priced_runs = backtest_engine.price_books(tasks, WORKERS)
    all_runs = {
        _label: _priced_runs[_priced_name]
        for _label, _priced_name in _names_by_label.items()
    }
    # A run the engine refused, or stopped valuing before the window's end -- a cash error at a
    # rebalance whose costs outran the reserve stops its valuation -- is excluded by name, and no
    # cell below reads it.
    _run_days = window_days[(window_days >= _first_day) & (window_days <= WINDOW_END)]
    excluded_runs = {}

    for _label, _run in all_runs.items():
        if not _run["success"]:
            excluded_runs[_label] = f"the engine refused it: {str(_run['error'])[:200]}"

            continue

        _valued_days = pandas.DatetimeIndex(_run["register"].index)
        _valued_share = len(_run_days.intersection(_valued_days)) / len(_run_days)
        _unvalued_at_end = len(_run_days[_run_days > _valued_days.max()])

        if _valued_share < VALUED_SHARE_REQUIRED or _unvalued_at_end > UNVALUED_DAYS_AT_END_ALLOWED:
            excluded_runs[_label] = (
                f"truncated: valued {_valued_share:.1%} of its trading days, to "
                f"{_valued_days.max().date()}"
            )

    runs = {
        _label: _run
        for _label, _run in all_runs.items()
        if _label not in excluded_runs
    }
    print(f"engine runs: {len(all_runs)}, read: {len(runs)}, excluded by name: "
          f"{len(excluded_runs)}")

    for _label, _reason in excluded_runs.items():
        print(f"  {_label}: {_reason}")

    EXPERIMENT_DIRECTORY.joinpath("Backtest").mkdir(exist_ok=True)
    pandas.Series(excluded_runs, name="reason", dtype=object).to_csv(
        EXPERIMENT_DIRECTORY / "Backtest" / "excluded_runs.csv"
    )
    print(f"the engine priced the four books in {time.perf_counter() - _started:.1f} seconds")
    return all_runs, excluded_runs, runs, tasks


@app.cell
def _(
    BOOKS,
    EXPERIMENT_DIRECTORY,
    COST_SUFFIX,
    RULE,
    pandas,
    runs,
):
    # Every figure below comes from the engine. There is no second simulator in this repository.
    STATISTICS = {
        "CAGR": "Annualized Return (CAGR)",
        "volatility": "Annualized Volatility",
        "Sharpe": "Portfolio Sharpe Ratio",
        "Sortino": "Portfolio Sortino Ratio",
        "max drawdown": "Max Drawdown",
    }
    _rows = {}

    for _label, _run in runs.items():
        _statistics = _run["portfolio_stats"]
        _rows[_label] = {
            name: _statistics.get(key)
            for name, key in STATISTICS.items()
        }
        _rows[_label]["alpha vs the index"] = _statistics.get("Alpha")
        _rows[_label]["information ratio"] = _statistics.get("Information Ratio")
        _rows[_label]["commissions"] = _statistics.get("Total Commissions")
        _rows[_label]["slippage"] = _statistics.get("Total Slippage Costs")
        _rows[_label]["financing"] = _statistics.get("Total Financing Costs")
        _rows[_label]["risk-free rate"] = _run.get("risk_free_rate")
        _rows[_label]["window"] = _run["window"]

    summary = pandas.DataFrame(_rows).T
    _benchmark_rows = {}
    _rule_label = f"{RULE}{COST_SUFFIX}"

    if _rule_label in runs:
        for _identifier, _statistics in runs[_rule_label]["benchmarks_stats"].items():
            _benchmark_rows[f"{_identifier}, as priced beside {_rule_label}"] = {
                name: _statistics.get(key)
                for name, key in STATISTICS.items()
            }

    benchmarks = pandas.DataFrame(_benchmark_rows).T
    _headline = [
        f"{_book}{COST_SUFFIX}"
        for _book in BOOKS
        if f"{_book}{COST_SUFFIX}" in summary.index
    ]
    _details = [
        "alpha vs the index",
        "information ratio",
        "commissions",
        "slippage",
        "financing",
        "risk-free rate",
        "window",
    ]
    print(summary.loc[_headline, list(STATISTICS)].astype(float).round(4).to_string())
    print()
    print(benchmarks.astype(float).round(4).to_string())
    print()
    print(summary.loc[_headline, _details].to_string())
    summary.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "summary.csv")
    benchmarks.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "benchmarks.csv")
    return STATISTICS, summary


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4.1 · The condition — the rule against its control, the falls and the costs

    **Prediction 1**, this iteration's condition, against the control, `golden_cross_50_200` — the
    same book with the golden cross alone: **(a)** the rule's Sharpe over the window at least 0.01
    higher; **(b)** its maximum drawdown no more than a point deeper. It reads "not evidenced" if
    the rule or the control was excluded by name; either limb missed falsifies it. Then the leads:
    **lead 2**, the probe of this rule given again; **lead 3**, the rule against
    `equal_weight`; **lead 4**, every calendar year for the rule, the control, the index and `SPY`,
    2002, 2008, 2009 and 2022 among them. Beside them, turnover and commissions, the daily cash and
    the exits.
    """)
    return


@app.cell
def _(
    BOOKS,
    COST_SUFFIX,
    EQUAL_WEIGHT,
    EXPERIMENT_DIRECTORY,
    FILL_COLUMN,
    GOLDEN_CROSS,
    INITIAL_CAPITAL,
    MARK_COLUMN,
    PROBE,
    PROBE_TOLERANCE,
    REBALANCE_DATES,
    RULE,
    books,
    cut,
    engine_values,
    numpy,
    pandas,
    runs,
    securities_panel,
    summary,
    tradeability_table,
    window_days,
):
    SHARPE_MARGIN = 0.01
    DRAWDOWN_MARGIN = 0.01
    # Lead 4: the years the thesis and the case against it name.
    WATCHED_YEARS = [
        2002,
        2008,
        2009,
        2022,
    ]
    rule_label = f"{RULE}{COST_SUFFIX}"
    control_label = f"{GOLDEN_CROSS}{COST_SUFFIX}"

    def daily_cash(label: str) -> "pandas.Series":
        """The engine's share of the book in cash on every valued day of the window."""
        cash = runs[label]["daily_weights"]["CASH_RESERVE"].astype(float)
        cash.index = pandas.to_datetime(cash.index)

        return cash[cash.index.isin(window_days)]

    def figure(label: str, name: str) -> float:
        """One summary figure of one run, or nothing for a run excluded by name."""
        if label not in summary.index:

            return numpy.nan

        return float(summary.loc[label, name])

    # Prediction 1, both limbs, at the one row.
    _read = rule_label in runs and control_label in runs

    if _read:
        _limbs = {
            "a": bool(
                figure(rule_label, "Sharpe")
                >= figure(control_label, "Sharpe") + SHARPE_MARGIN
            ),
            "b": bool(
                figure(rule_label, "max drawdown")
                >= figure(control_label, "max drawdown") - DRAWDOWN_MARGIN
            ),
        }
    else:
        _limbs = dict.fromkeys(("a", "b"), "not evidenced")

    if any(_limb is False for _limb in _limbs.values()):
        condition_verdict = False
    elif all(_limb is True for _limb in _limbs.values()):
        condition_verdict = True
    else:
        condition_verdict = "not evidenced"

    condition_table = pandas.Series({
        "rule Sharpe": figure(rule_label, "Sharpe"),
        "control Sharpe": figure(control_label, "Sharpe"),
        "(a) Sharpe at least 0.01 higher": _limbs["a"],
        "rule max drawdown": figure(rule_label, "max drawdown"),
        "control max drawdown": figure(control_label, "max drawdown"),
        "(b) drawdown no more than a point deeper": _limbs["b"],
        "prediction 1 holds": condition_verdict,
    }, name="0.75 cents a share", dtype=object)
    condition_table.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "condition.csv")
    print(condition_table.to_string())
    print(f"\nprediction 1, the recent high earns its place: {condition_verdict}")

    # The four books side by side, at the one row.
    four_books = pandas.DataFrame({
        _book: {
            "Sharpe": figure(f"{_book}{COST_SUFFIX}", "Sharpe"),
            "CAGR": figure(f"{_book}{COST_SUFFIX}", "CAGR"),
            "volatility": figure(f"{_book}{COST_SUFFIX}", "volatility"),
            "max drawdown": figure(f"{_book}{COST_SUFFIX}", "max drawdown"),
        }
        for _book in BOOKS
    }).T
    four_books.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "four_books.csv")
    print("\nthe four books:")
    print(four_books.round(4).to_string())

    # The engine's commissions over the window, as a share of the initial capital, empty when the
    # engine returned the total as nothing.
    def cost_share(label: str, columns: list[str]) -> float:
        """The engine's totals of the named costs for one run, as a share of the initial capital."""
        if label not in summary.index:

            return numpy.nan

        totals = pandas.to_numeric(
            summary.loc[label, columns],
            errors="coerce",
        )

        return float(totals.sum(min_count=len(columns))) / INITIAL_CAPITAL

    def turnover_a_year(label: str) -> float:
        """The one-way turnover a year of one run, from the tradeability table."""
        if label not in tradeability_table.index:

            return numpy.nan

        return float(tradeability_table.loc[label, "one-way turnover a year"])

    # Lead 2: the probe given again, within the blueprint's tolerance.
    reproduced = pandas.DataFrame({
        "this run": {
            _name: figure(rule_label, _name)
            for _name in PROBE
        },
        "the probe": PROBE,
    })
    reproduced["agrees"] = [
        bool(abs(_row["this run"] - _row["the probe"]) <= PROBE_TOLERANCE[_name])
        for _name, _row in reproduced.iterrows()
    ]
    reproduced.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "probe.csv")
    print("\nlead 2, the probe of this book given again:")
    print(reproduced.to_string())

    # Lead 3: what sizing by traded value earned over the same names equally weighted.
    size_margin = figure(rule_label, "Sharpe") - figure(f"{EQUAL_WEIGHT}{COST_SUFFIX}", "Sharpe")
    print(f"\nlead 3, the rule's Sharpe less equal_weight's: {size_margin:+.4f}")

    # Lead 4: every calendar year, from the engine's daily values, for the rule, the control, the
    # index and SPY.
    _drawn = {
        RULE: rule_label,
        GOLDEN_CROSS: control_label,
    }
    _values = {
        _book: engine_values(_label)["Total_Portfolio_Value"]
        for _book, _label in _drawn.items()
        if _label in runs
    }

    if rule_label in runs:
        _beside = engine_values(rule_label)
        _values["KN US Equity Core"] = _beside["KN_US_Equity_Core_Value"]
        _values["SPY"] = _beside["SPY_Value"]

    daily_values = pandas.DataFrame(_values)
    daily_values.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "daily_values.csv")
    _year_ends = daily_values.groupby(daily_values.index.year).last()
    calendar_years = _year_ends / _year_ends.shift(1).fillna(daily_values.iloc[0]) - 1
    calendar_years.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "calendar_years.csv")
    print("\nlead 4, every calendar year:")
    print(calendar_years.round(4).to_string())
    print("\nof them, the falls the blueprint names:")
    print(calendar_years.reindex(WATCHED_YEARS).round(4).to_string())

    # Turnover and commissions, the rule against the control.
    turnover_and_costs = pandas.DataFrame({
        _label: {
            "one-way turnover a year": turnover_a_year(_label),
            "commissions, share of initial capital": cost_share(
                _label,
                ["commissions"],
            ),
        }
        for _label in (rule_label, control_label)
    })
    turnover_and_costs["rule less control"] = (
        turnover_and_costs[rule_label] - turnover_and_costs[control_label]
    )
    turnover_and_costs.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "turnover_and_costs.csv")
    print("\nturnover and commissions, the rule against the control:")
    print(turnover_and_costs.round(4).to_string())

    # Watched: the cash, for the rule and the control.
    _cash_rows = {}

    for _label in (rule_label, control_label):
        if _label not in runs:
            continue

        _cash = daily_cash(_label)
        _cash_rows[_label] = {
            "mean": _cash.mean(),
            "median": _cash.median(),
            "largest": _cash.max(),
            "largest on": str(_cash.idxmax().date()),
            "days above 1.5%": int((_cash > 0.015).sum()),
            "days above 3%": int((_cash > 0.03).sum()),
            "days above 5%": int((_cash > 0.05).sum()),
            "valued days": len(_cash),
        }

    cash_table = pandas.DataFrame(_cash_rows).T
    cash_table.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "cash.csv")
    print("\nwatched, the daily cash:")
    print(cash_table.to_string())

    # The five largest days in cash of each, with the names the book held the valued day before
    # and not that day.
    _largest_rows = []

    for _label in cash_table.index:
        _weights = runs[_label]["daily_weights"].drop(columns=["CASH_RESERVE"], errors="ignore")
        _weights.index = pandas.to_datetime(_weights.index)
        _held_daily = _weights.fillna(0.0) > 0
        _cash = daily_cash(_label)

        for _day, _value in _cash.nlargest(5).items():
            _position = _held_daily.index.get_loc(_day)
            _gone = (
                list(
                    _held_daily.columns[
                        _held_daily.iloc[_position - 1] & ~_held_daily.iloc[_position]
                    ]
                )
                if _position > 0
                else []
            )
            _largest_rows.append({
                "book": _label,
                "day": str(_day.date()),
                "cash": _value,
                "left the book that day": " ".join(sorted(map(str, _gone))),
            })

    largest_cash = pandas.DataFrame(_largest_rows)
    largest_cash.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "largest_cash_days.csv", index=False)
    print("\nthe five largest days in cash:")
    print(largest_cash.to_string(index=False))

    # Watched: every name the rule sold on its last priced day, classified from Sharadar's actions,
    # with its weight at the sale and, for those not acquisitions, the move from the close before L
    # to the close of L. Sold at the close of L, the book took that move, as the engine's own sale
    # at the last price would; the hindsight left is only knowing L is the last day.
    rule_book = books[RULE]
    _sale_rows = []
    _before = rule_book.shift(1).fillna(0.0)
    # The weight at the sale: the struck row before L, every name grown by its own fill price from
    # that row's close to L's, the cash left as it was, and the book renormalised -- the drift
    # section 2.1 checks a sale date against.
    _marks = cut[FILL_COLUMN].ffill().reindex(
        index=rule_book.index,
        columns=rule_book.columns,
    )
    _grown = _before * (_marks / _marks.shift(1)).fillna(1.0)
    _book_grown = _grown.sum(axis=1) + 1 - _before.sum(axis=1)
    _at_sale = _grown.div(_book_grown, axis=0)
    _close_before = cut[MARK_COLUMN].ffill().shift(1)

    for _date in rule_book.index:
        if _date in REBALANCE_DATES:
            _was_held = _before.loc[_date] > 0
        else:
            _was_held = (_before.loc[_date] > 0) & (rule_book.loc[_date] <= 0)

        for _name in rule_book.columns[_was_held.to_numpy()]:
            _after = cut[FILL_COLUMN][_name].loc[_date:].iloc[1:]

            if _after.notna().any() or pandas.isna(cut[FILL_COLUMN].loc[_date, _name]):
                continue

            _prior_close = float(_close_before.loc[_date, _name])
            _close = float(cut[MARK_COLUMN].loc[_date, _name])
            _sale_rows.append({
                "position": _name,
                "last_day": _date,
                "weight at the sale": float(_at_sale.loc[_date, _name]),
                "prior close to the close of the last day": _close / _prior_close - 1,
            })

    exits = securities_panel.classify_exits(pandas.DataFrame(
        _sale_rows,
        columns=[
            "position",
            "last_day",
            "weight at the sale",
            "prior close to the close of the last day",
        ],
    ))
    exits.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "exits.csv", index=False)
    exits_not_acquired = exits[exits["reason"] != "acquisition or merger"]
    print(f"\nwatched, the names the rule sold on their last priced day: {len(exits)}")
    print(exits.groupby("reason").agg(
        names=("position", "count"),
        weight=("weight at the sale", "sum"),
    ).to_string())
    print("the exits that are not acquisitions, and the last day's move the book took:")
    print(exits_not_acquired.to_string(index=False))

    return (
        calendar_years,
        cash_table,
        condition_table,
        condition_verdict,
        control_label,
        exits,
        exits_not_acquired,
        four_books,
        reproduced,
        rule_label,
        size_margin,
        turnover_and_costs,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Tradeability, from the engine's own orders

    What a person following the book at a broker would do: the orders the engine placed on each
    rebalance date, their size in dollars, and the one-way turnover from the engine's daily weights —
    the weight each name held the day before a rebalance against the day after. Section 4.1 reads
    the rule's and the control's turnover from here.
    """)
    return


@app.cell
def _(
    EXPERIMENT_DIRECTORY,
    FILL_COLUMN,
    cut,
    numpy,
    pandas,
    runs,
):
    def tradeability(label: str) -> dict:
        """Orders, their sizes and the turnover of one engine run, from its own tables."""
        run = runs[label]
        orders = run["orders"].copy()
        orders.index = pandas.to_datetime(orders.index)
        shares = orders.select_dtypes("number")
        prices = cut[FILL_COLUMN].reindex(index=shares.index, columns=shares.columns)
        notional = (shares.abs() * prices).where(shares.abs() > 0)
        orders_per_date = notional.notna().sum(axis=1)
        daily = run["daily_weights"].copy()
        daily.index = pandas.to_datetime(daily.index)
        holdings = daily.drop(columns=["CASH_RESERVE"], errors="ignore").fillna(0.0)
        change = holdings.diff().abs().sum(axis=1) / 2
        traded_days = change.reindex(shares.index).fillna(0.0)
        years = (holdings.index.max() - holdings.index.min()).days / 365.25

        return {
            "rebalance dates with orders": int((orders_per_date > 0).sum()),
            "orders a year": round(float(orders_per_date.sum() / years), 1),
            "orders per date, median": float(orders_per_date[orders_per_date > 0].median()),
            "orders under $1,000": int((notional < 1000).sum().sum()),
            "orders under $100, the band's residue": int((notional < 100).sum().sum()),
            "median order, dollars": round(float(numpy.nanmedian(notional.to_numpy())), 0),
            "one-way turnover a year": round(float(traded_days.sum() / years), 2),
        }

    tradeability_table = pandas.DataFrame({
        _label: tradeability(_label)
        for _label in runs
    }).T
    print(tradeability_table.to_string())
    tradeability_table.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "tradeability.csv")
    return (tradeability_table,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The book in pictures

    The value of US$1 million in the rule, `golden_cross_50_200`, the KN US
    Equity Core and `SPY`, on a log scale; each one's drawdown from its peak; and each calendar year's
    return. Every line is the engine's own daily value, as its batch returned it for the run, so
    nothing here is simulated a second time.
    """)
    return


@app.cell
def _(
    COST_SUFFIX,
    GOLDEN_CROSS,
    RULE,
    mo,
    pandas,
    runs,
):
    import matplotlib.pyplot
    import matplotlib.ticker

    def engine_values(label: str) -> "pandas.DataFrame":
        """The daily values the engine returned for one run: the book's and every benchmark's."""
        answer = runs[label]
        register = answer["register"]
        values = pandas.DataFrame({
            "Total_Portfolio_Value": register["Total_Portfolio_Value"].astype(float),
        })
        values.index = pandas.to_datetime(register.index)

        for identifier, table in answer["benchmark_values"].items():
            dated = table.set_index(pandas.to_datetime(table["date_column"]))
            values[f"{identifier}_Value"] = dated["bench_value"].astype(float)

        return values

    def calendar_returns(values: "pandas.Series") -> "pandas.Series":
        """Each calendar year's return, from the last value of the year before, or the first."""
        year_ends = values.groupby(values.index.year).last()
        year_starts = year_ends.shift(1).fillna(values.iloc[0])

        return year_ends / year_starts - 1

    # A book excluded by name is drawn without; the benchmarks come from the first book drawn, as
    # the engine priced them beside it.
    _drawn = {
        _book: engine_values(f"{_book}{COST_SUFFIX}")
        for _book in (RULE, GOLDEN_CROSS)
        if f"{_book}{COST_SUFFIX}" in runs
    }
    _benchmark_values = next(iter(_drawn.values()), pandas.DataFrame())
    _benchmark_columns = {
        "KN US Equity Core": "KN_US_Equity_Core_Value",
        "SPY": "SPY_Value",
    }
    book_values = pandas.DataFrame({
        **{
            _book: _values["Total_Portfolio_Value"]
            for _book, _values in _drawn.items()
        },
        **{
            _name: _benchmark_values[_column]
            for _name, _column in _benchmark_columns.items()
            if _column in _benchmark_values.columns
        },
    })
    _colours = {
        RULE: "#e84328",
        GOLDEN_CROSS: "#56534e",
        "KN US Equity Core": "#121110",
        "SPY": "#a9a59c",
    }
    _figure, _axes = matplotlib.pyplot.subplots(
        3,
        1,
        figsize=(11, 13),
    )

    for _name, _series in book_values.items():
        _axes[0].plot(
            _series.index,
            _series,
            color=_colours[_name],
            label=_name,
            linewidth=1.4,
        )
        _drawdown = _series / _series.cummax() - 1
        _axes[1].plot(
            _drawdown.index,
            _drawdown,
            color=_colours[_name],
            label=_name,
            linewidth=1.0,
        )

    _axes[0].set_yscale("log")
    _axes[0].set_title("Value of US$1 million, net of every cost")
    _axes[0].legend()
    _axes[1].set_title("Drawdown from the peak")
    _axes[1].yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    _yearly_names = [
        _name
        for _name in (RULE, "KN US Equity Core")
        if _name in book_values.columns
    ]
    _years = pandas.DataFrame({
        _name: calendar_returns(book_values[_name])
        for _name in _yearly_names
    })
    _positions = range(len(_years))

    for _offset, _name in zip((-0.2, 0.2), _yearly_names):
        _axes[2].bar(
            [
                _position + _offset
                for _position in _positions
            ],
            _years[_name],
            width=0.4,
            color=_colours[_name],
            label=_name,
        )

    _axes[2].set_xticks(
        list(_positions),
        [
            str(_year)
            for _year in _years.index
        ],
        rotation=90,
    )
    _axes[2].yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    _axes[2].axhline(
        0.0,
        color="#121110",
        linewidth=0.8,
    )
    _axes[2].set_title("Calendar-year return")
    _axes[2].legend()
    _figure.tight_layout()
    mo.as_html(_figure)
    return book_values, engine_values, matplotlib


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5 · Attribution — KaxaNuk Attribution Analysis

    **Brinson–Fachler**, the first cut; **the KN US Equity Factor Model**, the second layer — its
    Experiment 1, momentum skipping the latest month, **unreviewed by its owner and provisional**;
    and **Brinson–Fachler on the residual**, the third pass — on each of the four books, over the
    whole window, at the one cost row. The book arrives daily, as the engine held it, both weight
    tables held overnight. The first cut's benchmark is reconciled against the Core's own returns
    file before any figure is read.
    """)
    return


@app.cell
def _(
    ATTRIBUTED_BOOKS,
    ATTRIBUTION_WORKERS,
    EXCLUDED,
    EXPERIMENT_DIRECTORY,
    COST_SUFFIX,
    LAB_REPORT_BOOKS,
    attribution_analysis,
    backtest_engine,
    hand_supplied,
    membership,
    pandas,
    rule_label,
    runs,
    time,
    window_days,
):
    _started = time.perf_counter()
    # The KaxaNuk app imports an attribution workbook only from `Attribution/reports/`.
    (EXPERIMENT_DIRECTORY / "Attribution" / "reports").mkdir(parents=True, exist_ok=True)
    missing = attribution_analysis.report_missing_inputs()
    ATTRIBUTION_READY = len(missing) == 0 and rule_label in runs

    if not ATTRIBUTION_READY:
        print("step 6 skipped:", "; ".join(missing))
    else:
        market_factor = pandas.read_csv(hand_supplied.factor_path("Market"), usecols=[0])
        factor_dates = pandas.DatetimeIndex(pandas.to_datetime(market_factor.iloc[:, 0]))
        rule_days = pandas.DatetimeIndex(runs[rule_label]["daily_weights"].index)
        # The window opens one trading day before the factor model's first return, as a lead row
        # that earns nothing: every layer then starts on the same day (JOURNAL_1, 2026-12-01).
        _lead_day = window_days[window_days < factor_dates.min()].max()
        window = window_days[
            (window_days >= max(_lead_day, rule_days.min()))
            & (window_days <= factor_dates.max())
        ]
        members_ever = membership.loc[window].columns[membership.loc[window].any(axis=0)]
        print(f"backtest window:    {rule_days.min().date()} to {rule_days.max().date()}")
        print(f"attribution window: {window.min().date()} to {window.max().date()}")

    def attribution_task(label: str, layers: tuple[str, ...]) -> dict:
        """
        One book's inputs for the library: widened to the index, every name priced, no nulls.

        A book of `LAB_REPORT_BOOKS` also writes the library's own workbook.
        """
        engine_weights = runs[label]["daily_weights"]
        daily_weights = engine_weights.reindex(window).fillna(0.0)
        period_index = index_weights.reindex(window).fillna(0.0)
        book = attribution_analysis.widen_to_benchmark(
            daily_weights,
            period_index,
            backtest_engine.BENCHMARK_IDENTIFIERS,
        ).drop(columns=list(EXCLUDED), errors="ignore")
        benchmark = period_index.reindex(columns=book.columns).fillna(0.0)
        book_overnight = attribution_analysis.held_overnight(book)
        benchmark_overnight = attribution_analysis.held_overnight(benchmark)
        task = {
            "name": label,
            "book": book_overnight,
            "benchmark": benchmark_overnight,
            "asset_returns": all_returns.reindex(
                index=book_overnight.index,
                columns=book_overnight.columns,
            ).fillna(0.0),
            "layers": layers,
            "cache_directory": str(EXPERIMENT_DIRECTORY / "Attribution" / "cache"),
        }

        if label in LAB_REPORT_BOOKS:
            task["report_directory"] = str(EXPERIMENT_DIRECTORY / "Attribution" / "reports")
            task["report_name"] = LAB_REPORT_BOOKS[label]
            task["benchmark_name"] = "KN US Equity Core"

        return task

    if ATTRIBUTION_READY:
        attributed_labels = [
            f"{_name}{COST_SUFFIX}"
            for _name in ATTRIBUTED_BOOKS
            if f"{_name}{COST_SUFFIX}" in runs
        ]
        names_held = set(members_ever)

        for _label in attributed_labels:
            names_held = names_held | set(runs[_label]["daily_weights"].columns)

        all_prices = attribution_analysis.load_prices(tuple(sorted(names_held)), window)
        # Every return over the factor model's bill, the owner's decision of 2026-11-08.
        bill = attribution_analysis.implied_bill(all_prices)
        all_returns = attribution_analysis.load_excess_returns(all_prices, bill)
        priced_index = attribution_analysis.load_benchmark_weights(window, all_prices).drop(
            columns=list(EXCLUDED),
            errors="ignore",
        )
        index_weights = priced_index.div(priced_index.sum(axis=1), axis=0).fillna(0.0)
        FULL = (
            "brinson",
            "factor",
            "residual",
        )
        # The four books in all three passes, over the whole window.
        attribution_tasks = [
            attribution_task(_label, FULL)
            for _label in attributed_labels
        ]
        coverage = attribution_analysis.benchmark_coverage(window, all_prices)
        print("share of the whole index the first cut can price, by year:")
        print(coverage.groupby(coverage.index.year).mean().round(4).to_string())
        attributed = attribution_analysis.attribute_books(attribution_tasks, ATTRIBUTION_WORKERS)
        errors = {
            _name: _answer["error"]
            for _name, _answer in attributed.items()
            if "error" in _answer
        }
        print(f"books attributed: {len(attributed)}, failed: {len(errors)} {errors}")

        if len(errors) > 0:
            _message = f"attribution failed: {errors}"

            raise RuntimeError(_message)

        lab_reports = {
            _name: _answer["report_path"]
            for _name, _answer in attributed.items()
            if "report_path" in _answer
        }
        print("the Lab's workbooks:", lab_reports)
    else:
        attributed = {}
        bill = None
        window = window_days
        lab_reports = {}

    print(f"attribution ran in {time.perf_counter() - _started:.1f} seconds")
    return ATTRIBUTION_READY, attributed, bill, lab_reports, window


@app.cell
def _(ATTRIBUTION_READY, attributed, bill, hand_supplied, rule_label, window):
    # First cut: Brinson-Fachler, per asset, as the library computes it. Then the reconciliation
    # every reading rests on: the first cut's benchmark against the Core's own returns file.
    brinson_totals = None
    reconciliation_gap = None

    if ATTRIBUTION_READY and "brinson_totals" in attributed.get(rule_label, {}):
        rule_answer = attributed[rule_label]
        brinson_totals = rule_answer["brinson_totals"]
        print("Brinson-Fachler on the rule, summed over the window, in points:")
        print(brinson_totals.round(2).to_string())
        brinson_daily = rule_answer["brinson_daily"]
        benchmark_columns = [
            column
            for column in brinson_daily.columns
            if "bench" in column.lower() and "return" in column.lower()
        ]
        # The Core over the same bill, as the first cut now reads it.
        index_returns = (hand_supplied.read_benchmark_returns() - bill).reindex(window[1:])

        if len(benchmark_columns) > 0:
            first_cut_annual = float(brinson_daily[benchmark_columns[0]].mean() * 252 * 100)
            index_annual = float(index_returns.mean() * 252 * 100)
            reconciliation_gap = abs(first_cut_annual - index_annual)
            print(f"first cut's benchmark, mean daily return a year: {first_cut_annual:.2f} points")
            print(f"the KN US Equity Core's own less the bill:      {index_annual:.2f} points")
            print(f"gap: {reconciliation_gap:.2f} points a year (tolerance 1.0)")
        else:
            print("the library returned no benchmark return column: the reconciliation cannot be read")
    return brinson_totals, reconciliation_gap


@app.cell
def _(
    ATTRIBUTION_READY,
    EXPERIMENT_DIRECTORY,
    attributed,
    pandas,
):
    # Second layer: the factor model, on the four books.
    decomposition = pandas.DataFrame()

    if ATTRIBUTION_READY:
        decomposition = pandas.DataFrame({
            _name: _answer["factor_totals"]
            for _name, _answer in attributed.items()
            if "factor_totals" in _answer
        })
        _reserved = [
            "f_total_excess_returns",
            "f_total_factor_returns",
            "f_idyo_returns",
        ]
        _priced_factors = [
            _name
            for _name in decomposition.index
            if _name not in _reserved
        ]
        print("factor model on the four books, in points:")
        print(decomposition.loc[_priced_factors]
              .round(2).sort_values(decomposition.columns[0], ascending=False).to_string())
        print()
        print(decomposition.loc[[_name for _name in _reserved if _name in decomposition.index]]
              .round(2).T.to_string())
        decomposition.to_csv(EXPERIMENT_DIRECTORY / "Attribution" / "factor_model.csv")
    return (decomposition,)


@app.cell
def _(ATTRIBUTION_READY, EXPERIMENT_DIRECTORY, attributed, pandas):
    # Third pass: Brinson-Fachler on the residual, on the four books.
    residual_table = pandas.DataFrame()

    if ATTRIBUTION_READY:
        residual_table = pandas.DataFrame({
            _name: _answer["residual_totals"]
            for _name, _answer in attributed.items()
            if "residual_totals" in _answer
        })
        print("Brinson-Fachler on the residual, in points:")
        print(residual_table.round(2).to_string())
        print()
        print("share of each book the factor model covers:", {
            _name: round(_answer["covered_share"], 3)
            for _name, _answer in attributed.items()
            if "covered_share" in _answer
        })
        brinson_table = pandas.DataFrame({
            _name: _answer["brinson_totals"]
            for _name, _answer in attributed.items()
            if "brinson_totals" in _answer
        })
        brinson_table.to_csv(EXPERIMENT_DIRECTORY / "Attribution" / "brinson_fachler.csv")
        residual_table.to_csv(EXPERIMENT_DIRECTORY / "Attribution" / "brinson_fachler_residual.csv")
    return (residual_table,)


@app.cell
def _(
    ATTRIBUTION_READY,
    EXPERIMENT_DIRECTORY,
    attributed,
    bill,
    hand_supplied,
    pandas,
    reconciliation_gap,
    window,
):
    # The window's other tables: the relative statistics, each book by year, and the reconciliation.
    if ATTRIBUTION_READY:
        _output = EXPERIMENT_DIRECTORY / "Attribution"
        _full = [
            _name
            for _name, _answer in attributed.items()
            if "residual_totals" in _answer
        ]
        pandas.DataFrame({
            _name: attributed[_name]["relative_stats"]
            for _name in _full
        }).to_csv(_output / "relative_stats.csv")

        for _name in _full:
            _stem = _name.replace(", ", "_").replace(" ", "_")
            attributed[_name]["brinson_by_year"].to_csv(
                _output / f"brinson_fachler_by_year_{_stem}.csv",
                index=False,
            )
            attributed[_name]["factor_by_year"].to_csv(
                _output / f"factor_model_by_year_{_stem}.csv",
                index=False,
            )

        _index = float(
            (hand_supplied.read_benchmark_returns() - bill).reindex(window[1:]).mean() * 252 * 100
        )
        pandas.Series({
            "core_less_bill_points_a_year": _index,
            "gap_points_a_year": reconciliation_gap,
            "window_start": str(window.min().date()),
            "window_end": str(window.max().date()),
        }).to_csv(_output / "reconciliation.csv", header=False)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Attribution in pictures

    Left, the second layer: the rule's excess return over the risk-free
    rate, split into the market, each style, each KN sector and the idiosyncratic part no factor
    explains. Right, that idiosyncratic part beside the control's, `golden_cross_50_200`. Below,
    the first cut against the Core, and the same cut on the residual.
    """)
    return


@app.cell
def _(
    ATTRIBUTION_READY,
    brinson_totals,
    control_label,
    decomposition,
    matplotlib,
    mo,
    residual_table,
    rule_label,
):
    mo.stop(
        not ATTRIBUTION_READY or decomposition.empty or rule_label not in decomposition.columns,
        mo.md("Step 6 was skipped in section 5: there is no attribution to draw."),
    )
    _totals = [
        "f_total_excess_returns",
        "f_total_factor_returns",
    ]
    _sources = decomposition[rule_label].drop(index=_totals, errors="ignore").dropna()
    _parts = _sources.rename(index={
        "f_market": "market",
        "f_idyo_returns": "idiosyncratic",
    }).sort_values()
    _figure, _axes = matplotlib.pyplot.subplot_mosaic(
        [
            ["factors", "books"],
            ["brinson", "brinson"],
        ],
        figsize=(13, 11),
        height_ratios=[3, 1.2],
    )
    _axes["factors"].barh(
        _parts.index,
        _parts,
        color=[
            "#e84328" if _name == "idiosyncratic" else "#3a3833"
            for _name in _parts.index
        ],
    )
    _axes["factors"].axvline(
        0.0,
        color="#121110",
        linewidth=0.8,
    )
    _excess = float(decomposition.loc["f_total_excess_returns", rule_label])
    _axes["factors"].set_title(f"Excess return {_excess:.1f} points, by source")
    _idiosyncratic = decomposition.loc["f_idyo_returns"]

    for _offset, (_name, _colour) in enumerate((
        (rule_label, "#e84328"),
        (control_label, "#56534e"),
    )):
        if _name in _idiosyncratic.index:
            _axes["books"].scatter(
                [_idiosyncratic[_name]],
                [0.25 * _offset],
                s=220,
                color=_colour,
                label=_name,
            )

    _axes["books"].axvline(
        0.0,
        color="#121110",
        linestyle="--",
        linewidth=0.8,
    )
    _axes["books"].set_yticks([])
    _axes["books"].set_ylim(-0.5, 1.5)
    _axes["books"].set_title("Idiosyncratic return, points: the rule and its control")
    _axes["books"].legend(loc="upper left", fontsize=8)
    _brinson = {}

    if brinson_totals is not None:
        _brinson.update({
            f"first cut: {_name}": float(_value)
            for _name, _value in brinson_totals.items()
        })

    if rule_label in residual_table.columns:
        _brinson.update({
            f"residual: {_name}": float(_value)
            for _name, _value in residual_table[rule_label].items()
        })

    _axes["brinson"].bar(
        list(_brinson),
        list(_brinson.values()),
        color=[
            "#e84328" if "selection" in _name else "#3a3833"
            for _name in _brinson
        ],
    )
    _axes["brinson"].axhline(
        0.0,
        color="#121110",
        linewidth=0.8,
    )
    _axes["brinson"].tick_params(axis="x", rotation=30)
    _axes["brinson"].set_title(
        "Brinson-Fachler against the Core, and on the residual, points (the rule)"
    )
    _figure.tight_layout()
    mo.as_html(_figure)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6 · Counterfactuals — what each book separates

    **Only what the four books separate**, each the rule with one thing changed:
    `golden_cross_50_200` the recent high; `no_signal` the whole signal; `equal_weight` the sizing
    by traded value. Beside the rule's margin over each: the share of months the rule beat the
    control, and how much of the rule's weight each book shares, because books that hold the same
    names are far from independent. **No random books, no sweep and no shifted
    entries are priced**: selection, the parameters and timing are not separated here.
    """)
    return


@app.cell
def _(
    EQUAL_WEIGHT,
    EXPERIMENT_DIRECTORY,
    COST_SUFFIX,
    GOLDEN_CROSS,
    NO_SIGNAL,
    RULE,
    STATISTICS,
    books,
    control_label,
    numpy,
    pandas,
    rule_label,
    runs,
):
    def statistic(label: str, name: str) -> float:
        """One engine figure for one run, or nothing for a run excluded by name."""
        if label not in runs:

            return numpy.nan

        return float(runs[label]["portfolio_stats"][STATISTICS[name]])

    def months_beaten(first_label: str, other_label: str) -> float:
        """The share of months the first book's value grew more than the other book's."""
        if first_label not in runs or other_label not in runs:

            return numpy.nan

        first_value = runs[first_label]["register"]["Total_Portfolio_Value"].astype(float)
        other_value = runs[other_label]["register"]["Total_Portfolio_Value"].astype(float)
        first_value.index = pandas.to_datetime(first_value.index)
        other_value.index = pandas.to_datetime(other_value.index)
        first_monthly = first_value.resample("ME").last().pct_change().dropna()
        other_monthly = other_value.resample("ME").last().pct_change().dropna()

        return float((first_monthly > other_monthly.reindex(first_monthly.index)).mean())

    months = months_beaten(rule_label, control_label)
    # Every book is struck on the same dates, so the rows line up as they are.
    overlap = {
        _other: float(
            numpy.minimum(
                books[RULE],
                books[_other].reindex_like(books[RULE]).fillna(0.0),
            ).sum(axis=1).mean()
        )
        for _other in (
            GOLDEN_CROSS,
            NO_SIGNAL,
            EQUAL_WEIGHT,
        )
    }
    print(f"share of months the rule beat golden_cross_50_200: {months}")
    print(f"weight the rule shares with each book, mean over its struck dates: {overlap}")
    SEPARATES = {
        GOLDEN_CROSS: "the recent high",
        NO_SIGNAL: "the whole signal",
        EQUAL_WEIGHT: "sizing by traded value",
    }
    _rows = {}

    for _book, _lever in SEPARATES.items():
        _other = f"{_book}{COST_SUFFIX}"
        _rows[_lever] = {
            "against": _book,
            "rule Sharpe less the book's": (
                statistic(rule_label, "Sharpe") - statistic(_other, "Sharpe")
            ),
            "rule CAGR less the book's, points": 100 * (
                statistic(rule_label, "CAGR") - statistic(_other, "CAGR")
            ),
            "rule max drawdown less the book's, points": 100 * (
                statistic(rule_label, "max drawdown") - statistic(_other, "max drawdown")
            ),
        }

    counterfactual_table = pandas.DataFrame(_rows).T
    counterfactual_table.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "counterfactuals.csv")
    print()
    print(counterfactual_table.to_string())
    return counterfactual_table, months, overlap, statistic


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7 · Verdict

    **In words**, in [`FINDINGS_2.md`](FINDINGS_2.md) — **that file is the record, this notebook
    is the method.** The cell below reads `BLUEPRINT_2.md`'s predictions and the gate's criteria 1 to
    4 from the numbers above, at the one cost row, 0.75 cents a share, slippage in it: **the owner's
    decision of 2026-12-14, chosen after the earlier results were seen** (`JOURNAL_2.md`), and the
    gate says so. Prediction 1, this iteration's condition, is section 4.1's reading; the rest are
    leads, reported, not scored. A prediction or criterion that needs a run excluded by name reads
    "not evidenced". **P2 reads the attribution's limbs alone**, with no random books, and **P3 is
    not evidenced**, with no sweep. Criterion 5 is a person's signature, never this cell's.

    **The trial count**: 512 books in this experiment and 516 in the repository before this
    iteration; its four make 516 in the experiment, and with Experiment 1's rewrite of the same day
    524 in the repository.

    **Horizon and overlap**: daily returns, a one-day horizon, no overlap. The rule and the control
    hold many of the same names on the same days, so their daily returns are far from independent.

    ## Handoff

    | Output | Consumed by |
    | --- | --- |
    | `Portfolio/golden_cross_recent_high.csv`, `golden_cross_50_200.csv`, `no_signal.csv`, `equal_weight.csv` | the backtest engine, and the KaxaNuk app |
    | `Portfolio/variants/*_per_share_0075.csv` — the four books under the cost row's name | the backtest engine |
    | `Backtest/` — the summary, the condition, the four books, the probe given again, the calendar years, the daily values, turnover and commissions, the cash, the exits, tradeability, the counterfactuals, the predictions, the gate, the excluded runs | `FINDINGS_2.md` |
    | `Attribution/` — the three passes' tables on the four books, by year, the reconciliation | `FINDINGS_2.md` |
    | `Attribution/reports/*_per_share_0075_attribution_results.xlsx` — the four books | the KaxaNuk Lab's import |

    ## Open items to carry forward

    | # | Item | Why it matters |
    | --- | --- | --- |
    | 1 | **The slippage charged is small**, 0.25 cents a share. | It holds only if every order fills at about the official close; with 10 bp a side and 1 bp of commission the probe of this book gave 0.299 of Sharpe, under the index |
    | 2 | **The last-day sale takes a day of hindsight**, and books the sale at Sharadar's close of L. | For a bankruptcy or a halt the day was not known, and the venue may not be one the account reaches |
    | 3 | **The factor model is provisional.** | Its owner's review is pending |
    | 4 | **The cap, the cost row and the fill were chosen after results were seen.** | No sweep is priced with this version, so P3 is not evidenced |
    """)
    return


@app.cell
def _(
    ATTRIBUTION_READY,
    BOOKS,
    EXPERIMENT_DIRECTORY,
    STATISTICS,
    attributed,
    cash_table,
    condition_verdict,
    control_label,
    decomposition,
    exits_not_acquired,
    numpy,
    pandas,
    reconciliation_gap,
    reproduced,
    residual_table,
    rule_label,
    runs,
    size_margin,
    statistic,
    turnover_and_costs,
):
    # The trials before this iteration, as JOURNAL_2.md counts them on 2026-12-14, this iteration's
    # four books, and the four of Experiment 1's rewrite of the same day.
    TRIALS_BEFORE_IN_EXPERIMENT = 512
    TRIALS_BEFORE_IN_REPOSITORY = 516
    TRIALS_OF_EXPERIMENT_1_THAT_DAY = 4
    trials_in_experiment = TRIALS_BEFORE_IN_EXPERIMENT + len(BOOKS)
    trials_in_repository = (
        TRIALS_BEFORE_IN_REPOSITORY + len(BOOKS) + TRIALS_OF_EXPERIMENT_1_THAT_DAY
    )
    PRICING = "0.75 cents a share, slippage in it"

    def read_if_finite(figures: list, holds: bool) -> "bool | str":
        """
        A comparison read only on figures that exist: a run excluded by name leaves its statistic
        NaN, and a comparison with NaN is False, which would read as a falsification.
        """
        if not numpy.isfinite(numpy.asarray(figures, dtype=float)).all():

            return "not evidenced"

        return bool(holds)

    def every_limb(limbs: list) -> "bool | str":
        """All limbs at once: False if any is False, True if every one is, otherwise not evidenced."""
        if any(limb is False for limb in limbs):

            return False

        if all(limb is True for limb in limbs):

            return True

        return "not evidenced"

    _rule_sharpe = statistic(rule_label, "Sharpe")
    _rule_cagr = statistic(rule_label, "CAGR")
    _control_sharpe = statistic(control_label, "Sharpe")
    _control_cagr = statistic(control_label, "CAGR")
    _benchmark_sharpes = (
        {
            _identifier: float(_statistics[STATISTICS["Sharpe"]])
            for _identifier, _statistics in runs[rule_label]["benchmarks_stats"].items()
        }
        if rule_label in runs
        else {}
    )
    benchmarks_met = (
        read_if_finite(
            [_rule_sharpe, *_benchmark_sharpes.values()],
            all(
                _rule_sharpe > _sharpe
                for _sharpe in _benchmark_sharpes.values()
            ),
        )
        if len(_benchmark_sharpes) > 0
        else "not evidenced"
    )
    _control_met = read_if_finite(
        [_rule_sharpe, _control_sharpe],
        _rule_sharpe > _control_sharpe,
    )
    # P2 on the attribution's limbs alone: no random books were priced.
    _other_limbs = "not read: step 6 was skipped"
    _criterion_2 = "not evidenced"

    if ATTRIBUTION_READY and rule_label in decomposition.columns:
        _rule_idiosyncratic = float(decomposition.loc["f_idyo_returns", rule_label])
        _residual_selection = (
            float(residual_table.loc["selection", rule_label])
            if "selection" in residual_table.index and rule_label in residual_table.columns
            else numpy.nan
        )
        _brinson_selection = (
            float(attributed[rule_label]["brinson_totals"].get("selection", numpy.nan))
            if "brinson_totals" in attributed.get(rule_label, {})
            else numpy.nan
        )
        _reconciled = reconciliation_gap is not None and reconciliation_gap <= 1.0
        _other_limbs = (
            f"reconciled {_reconciled}; Brinson-Fachler selection {_brinson_selection:.2f}; "
            f"idiosyncratic {_rule_idiosyncratic:.2f}; residual selection "
            f"{_residual_selection:.2f}; no random books"
        )
        # A limb with no figure reads "not evidenced", never False.
        _criterion_2 = every_limb([
            _reconciled,
            *(
                read_if_finite([_limb], _limb > 0)
                for _limb in (
                    _brinson_selection,
                    _rule_idiosyncratic,
                    _residual_selection,
                )
            ),
        ])

    gate = pandas.DataFrame([
        {
            "pricing": PRICING,
            "criterion": "P1, beats the benchmarks and its control",
            "passes": every_limb([benchmarks_met, _control_met]),
            "evidence": (
                f"Sharpe {_rule_sharpe:.3f} against {_benchmark_sharpes} and the control's "
                f"{_control_sharpe:.3f}; CAGR {_rule_cagr * 100:.2f}% against "
                f"{_control_cagr * 100:.2f}%"
            ),
        },
        {
            "pricing": PRICING,
            "criterion": "P2, idiosyncratic alpha in both layers",
            "passes": _criterion_2,
            "evidence": _other_limbs,
        },
        {
            "pricing": PRICING,
            "criterion": "P3, survives perturbation",
            "passes": "not evidenced",
            "evidence": "no sweep was priced",
        },
        {
            "pricing": PRICING,
            "criterion": "4, costs and capacity stated",
            "passes": True,
            "evidence": (
                "one cost row, the owner's decision after earlier results; "
                "tradeability and the participation bound above"
            ),
        },
    ])
    _rule_cash_read = rule_label in cash_table.index
    predictions = pandas.Series({
        "1, the recent high earns its place: +0.01 Sharpe, drawdown within a point": (
            condition_verdict
        ),
        "known before the run, P1: beats the KN US Equity Core and SPY on Sharpe": benchmarks_met,
        "lead 2, the probe given again": bool(reproduced["agrees"].all()),
        "lead 3, the rule's Sharpe less equal_weight's": float(size_margin),
        "lead 5, the attribution's limbs above zero": _criterion_2,
        "watched, the rule's one-way turnover a year less the control's": float(
            turnover_and_costs.loc["one-way turnover a year", "rule less control"]
        ),
        "watched, exits that are not acquisitions or mergers": len(exits_not_acquired),
        "watched, their weight at the sale on L": float(
            exits_not_acquired["weight at the sale"].sum()
        ),
        "watched, the rule's largest day in cash": (
            float(cash_table.loc[rule_label, "largest"]) if _rule_cash_read else numpy.nan
        ),
        "watched, the rule's mean day in cash": (
            float(cash_table.loc[rule_label, "mean"]) if _rule_cash_read else numpy.nan
        ),
        "trials in Experiment 2": trials_in_experiment,
        "trials in the repository": trials_in_repository,
    }, name=PRICING, dtype=object)
    print(gate.to_string(index=False))
    print()
    print(predictions.to_string())
    gate.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "gate.csv", index=False)
    predictions.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "predictions.csv")
    return gate, predictions, trials_in_experiment, trials_in_repository


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 8 · Verify

    **Assertions that raise when this experiment's output is wrong**: every invariant of section
    2.1; the window and the exclusions the blueprint's; **the four books written to `Portfolio/`**,
    the rule's weight file read back with one column per struck date, none over one, none negative;
    **no name a blocking register row lists held by any book**; exactly the four books priced, over
    the whole window, each read whole or excluded by name with its reason, and **the rule,
    `golden_cross_50_200` and `equal_weight` never excluded**; and, when attribution ran, its
    window inside the backtest's, **the four books attributed in all three passes**, both layers
    compounding the same return, **the first cut's benchmark within a point a year of the Core's
    own returns file**, and a Lab workbook in `Attribution/reports/` for each attributed book. Then
    this iteration's own: the target dates are the first trading day of each month; **the rule
    holds only names whose eligibility flag is 1 on the struck date, or names it already held on a
    sale date**; every run was asked to fill at the adjusted close, with 0.75 cents a share on the
    unadjusted close and no slippage, and the engine charged no slippage; **the rule's book gives
    the probe's figures again**; `Backtest/calendar_years.csv` holds every year of the window for the
    rule, the control, the index and `SPY`; `Backtest/condition.csv` holds both limbs and the
    verdict; the trial count reads 516 and 524; and `Backtest/exits.csv` gives every name the rule
    sold on its last priced day a reason.
    """)
    return


@app.cell
def _(
    OPEN_SEALED_PERIOD,
    securities_panel,
    ATTRIBUTED_BOOKS,
    ATTRIBUTION_READY,
    BOOKS,
    COMMISSION_DOLLARS_PER_SHARE,
    COMMISSION_PRICE_COLUMN,
    ELIGIBLE_COLUMN,
    EXCLUDED,
    EXPERIMENT_DIRECTORY,
    FILL_COLUMN,
    COST_SUFFIX,
    GUARDED_BOOKS,
    MARK_COLUMN,
    MONTHLY_DATES,
    REBALANCE_DATES,
    RULE,
    VALUED_SHARE_REQUIRED,
    WINDOW_END,
    WINDOW_START,
    all_runs,
    attributed,
    books,
    calendar_years,
    cut,
    decomposition,
    excluded_runs,
    exits,
    invariants,
    lab_reports,
    pandas,
    reconciliation_gap,
    reproduced,
    residual_table,
    runs,
    summary,
    tasks,
    trials_in_experiment,
    trials_in_repository,
    window,
    window_days,
    window_written,
):
    verifications = {
        f"invariant: {_name}": _passed
        for _name, _passed in invariants.items()
    }
    verifications["the window is the universe notebook's"] = (
        window_written["window_start"].iloc[0] == WINDOW_START.date().isoformat()
    )
    # The window file is read again, so a sealed period written after the setup ran still counts.
    _sealed_from = securities_panel.read_sealed_from()
    verifications["no date of the sealed period is read, or the setup opens it"] = (
        _sealed_from is None or OPEN_SEALED_PERIOD or window_days.max() < _sealed_from
    )
    # The exclusions are a rule, the register's blocking rows (the owner's ruling of 2026-11-08):
    # the register is read again here, so one changed after the setup cell read it fails.
    _register = pandas.read_csv("Universe/Data_Issues.csv").fillna("")
    _blocking = _register[
        (_register["severity"] == "blocking") & ~_register["check"].str.startswith("missing file")
    ]
    _by_rule = tuple(sorted({
        _identifier
        for _identifiers in _blocking["identifiers"]
        for _identifier in str(_identifiers).split()
    }))
    verifications["the exclusions are the blueprint's rule, the register's blocking rows"] = (
        EXCLUDED == _by_rule
    )
    print(f"excluded by name, the register's blocking rows: {sorted(EXCLUDED)}")

    for _label, _weights in books.items():
        _held = _weights.columns[(_weights > 0).any(axis=0)]
        verifications[f"{_label}: no blocking name is ever held"] = len(set(_held) & set(EXCLUDED)) == 0

    # The four books written where the KaxaNuk app lists them, and the rule's read back.
    for _book in BOOKS:
        verifications[f"{_book}: written to Portfolio/"] = (
            EXPERIMENT_DIRECTORY / "Portfolio" / f"{_book}.csv"
        ).is_file()

    _weight_file = pandas.read_csv(
        EXPERIMENT_DIRECTORY / "Portfolio" / f"{RULE}.csv",
        index_col=0,
    )
    verifications["the rule's weight file has one column per struck date, sales included"] = (
        _weight_file.shape[1] == len(books[RULE].index)
    )
    verifications["no weight-file column sums to more than one"] = bool(
        (_weight_file.sum(axis=0) <= 1.0 + 1e-6).all()
    )
    verifications["no weight in the file is negative"] = bool((_weight_file >= 0).all().all())

    # Exactly the four books priced, once each, over the whole window, in one call.
    verifications["the engine was asked for exactly the four books"] = (
        len(tasks) == len(BOOKS) and set(all_runs) == {f"{_book}{COST_SUFFIX}" for _book in BOOKS}
    )
    verifications["every run was asked for the whole window, the first target date to its end"] = (
        all(
            pandas.Timestamp(_task["start"]) == REBALANCE_DATES[0]
            and pandas.Timestamp(_task["end"]) == WINDOW_END
            for _task in tasks
        )
    )
    # Every run is read whole or excluded by name with its reason; the books the condition and the
    # gate stand on are never among the excluded.
    verifications["every run is read or excluded by name, with its reason"] = (
        set(runs) | set(excluded_runs) == set(all_runs)
        and all(len(_reason) > 0 for _reason in excluded_runs.values())
    )
    _written = pandas.read_csv(EXPERIMENT_DIRECTORY / "Backtest" / "excluded_runs.csv", index_col=0)
    verifications["the excluded runs are written to Backtest/excluded_runs.csv"] = (
        set(_written.index) == set(excluded_runs)
    )

    for _book in GUARDED_BOOKS:
        verifications[f"{_book}{COST_SUFFIX}: valued whole, never excluded"] = (
            f"{_book}{COST_SUFFIX}" in runs
        )

    # Each run read is valued over the window: the share of its trading days it valued.
    _run_days = window_days[window_days >= REBALANCE_DATES[0]]

    for _label, _run in runs.items():
        _valued = pandas.DatetimeIndex(_run["register"].index)
        _share = len(_run_days.intersection(_valued)) / len(_run_days)
        verifications[f"{_label}: valued over {VALUED_SHARE_REQUIRED:.0%} of the window"] = (
            _share >= VALUED_SHARE_REQUIRED
        )

    if ATTRIBUTION_READY:
        verifications["the attribution window lies inside the backtest's"] = bool(
            window.min() >= window_days.min() and window.max() <= window_days.max()
        )
        _attributed_books = [
            _book
            for _book in ATTRIBUTED_BOOKS
            if f"{_book}{COST_SUFFIX}" in runs
        ]
        # Every layer starts on the engine's first return day, the day after the lead row, and the
        # two layers compound the same book over the same days (JOURNAL_1, 2026-12-01).
        for _book in _attributed_books:
            _label = f"{_book}{COST_SUFFIX}"
            _answer = attributed.get(_label, {})
            verifications[f"{_book}: attributed in all three passes"] = bool(
                "brinson_totals" in _answer
                and _label in decomposition.columns
                and _label in residual_table.columns
            )
            verifications[f"{_book}: Brinson-Fachler starts on the engine's first return day"] = (
                "brinson_daily" in _answer and _answer["brinson_daily"].index[0] == window[1]
            )
            verifications[f"{_book}: both layers compound the same return"] = bool(
                "brinson_totals" in _answer
                and abs(
                    float(_answer["brinson_totals"]["portfolio_returns"])
                    - float(_answer["factor_totals"]["f_total_excess_returns"])
                ) < 0.01
            )

        verifications["every attributed book has an idiosyncratic figure"] = bool(
            decomposition.loc["f_idyo_returns"].notna().all()
        )
        verifications["the first cut's benchmark reconciles within a point a year"] = (
            reconciliation_gap is not None and reconciliation_gap <= 1.0
        )
        verifications["a Lab workbook in Attribution/reports/ for every attributed book"] = (
            len(lab_reports) == len(_attributed_books)
            and all(
                str(_path).replace(chr(92), "/").split("/")[-2] == "reports"
                for _path in lab_reports.values()
            )
        )

    # This iteration's own: the close, the cost row, the monthly dates, the rule's eligibility, the
    # probe, the calendar years, the trial count, the condition and the exits.
    verifications["the fill is the close the book is marked on, adjusted"] = (
        FILL_COLUMN == MARK_COLUMN == "c_close_dividend_and_split_adjusted"
    )
    verifications["every run fills at the adjusted close, commission on the unadjusted close"] = (
        all(
            _task.get("execution_price_column") == FILL_COLUMN
            and _task.get("commission_price_column") == COMMISSION_PRICE_COLUMN == "m_close"
            for _task in tasks
        )
    )
    verifications["every run pays a commission a share and no slippage"] = all(
        _task.get("commission_model") == "per_share"
        and _task.get("commission_dollars_per_share") == COMMISSION_DOLLARS_PER_SHARE == 0.0075
        and _task.get("slippage_basis_points") == 0.0
        for _task in tasks
    )
    verifications["the engine charged a commission and no slippage to every run"] = bool(
        (summary["commissions"].astype(float) > 0).all()
        and (summary["slippage"].astype(float).fillna(0.0) == 0).all()
    )
    _months_of_window = window_days.to_period("M")
    _month_firsts = pandas.Series(
        window_days,
        index=window_days,
    ).groupby(_months_of_window).min()
    _first_days = pandas.DatetimeIndex(_month_firsts.to_numpy())
    verifications["the target dates are the first trading day of each month of the window"] = bool(
        REBALANCE_DATES.equals(MONTHLY_DATES) and REBALANCE_DATES.equals(_first_days)
    )
    # The rule holds a name on a struck date only when the Refinery's flag is 1 that date, or, on a
    # sale date, when the book already held it the struck date before.
    _rule_book = books[RULE]
    _rule_held = _rule_book > 0
    _eligible_struck = (cut[ELIGIBLE_COLUMN] == 1).reindex(
        index=_rule_book.index,
        columns=_rule_book.columns,
        fill_value=False,
    )
    _sale_date = pandas.Series(
        (~_rule_book.index.isin(REBALANCE_DATES)).astype(int),
        index=_rule_book.index,
    )
    _held_struck_before = _rule_book.shift(1).fillna(0.0) > 0
    _kept_on_sale = _held_struck_before.mul(_sale_date, axis=0) > 0
    _eligibility_check = (
        f"the rule holds only names whose {ELIGIBLE_COLUMN} is 1 on the struck date, or names "
        "kept on a sale date"
    )
    verifications[_eligibility_check] = bool(
        (~_rule_held | _eligible_struck | _kept_on_sale).all().all()
    )
    verifications["the rule's book gives the probe's figures again"] = bool(
        reproduced["agrees"].all()
    )
    _years_written = pandas.read_csv(
        EXPERIMENT_DIRECTORY / "Backtest" / "calendar_years.csv",
        index_col=0,
    )
    verifications["Backtest/calendar_years.csv holds every year for the four lines"] = bool(
        set(window_days.year) == set(_years_written.index)
        and list(_years_written.columns) == list(calendar_years.columns)
        and _years_written.shape[1] == 4
        and _years_written.notna().all().all()
    )
    verifications["the trial count reads 516 in the experiment and 524 in the repository"] = (
        trials_in_experiment == 516 and trials_in_repository == 524
    )
    _condition = pandas.read_csv(EXPERIMENT_DIRECTORY / "Backtest" / "condition.csv", index_col=0)
    verifications["Backtest/condition.csv has both limbs and the verdict"] = {
        "(a) Sharpe at least 0.01 higher",
        "(b) drawdown no more than a point deeper",
        "prediction 1 holds",
    } <= set(_condition.index)
    _exits = pandas.read_csv(EXPERIMENT_DIRECTORY / "Backtest" / "exits.csv")
    verifications["every name sold on its last priced day has a reason"] = bool(
        len(_exits) == len(exits) and _exits["reason"].notna().all()
    )
    verifications["every exit lies inside the window"] = bool(
        pandas.to_datetime(_exits["last_day"]).between(window_days.min(), window_days.max()).all()
    )

    _failed = [
        _name
        for _name, _passed in verifications.items()
        if not _passed
    ]

    if len(_failed) > 0:
        _message = f"the experiment failed verification: {'; '.join(_failed)}"

        raise AssertionError(_message)

    print(f"verified: {len(verifications)} checks; {len(runs)} engine runs read, "
          f"{len(excluded_runs)} excluded by name")
    return


if __name__ == "__main__":
    app.run()
