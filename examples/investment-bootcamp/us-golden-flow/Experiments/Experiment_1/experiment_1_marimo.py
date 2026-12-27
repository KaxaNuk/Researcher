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
    # Experiment 1 — the first rule against the benchmark

    **Steps 4, 5 and 6 of 8 — portfolio, backtest, attribution — for one idea.**

    **It produces** a book in `Portfolio/`, a track record in `Backtest/` and a breakdown of the
    return in `Attribution/`. **It prevents** a good signal in a portfolio nobody could hold, paper
    returns that real trading would have erased, and factor beta sold as alpha.

    Experiment 1 is the **first rule tested against the benchmark** `JOURNAL_1.md` chose, and the
    yardstick every later experiment is also measured against. It is not a null. It is a real
    strategy with a real return, and it can graduate like any other — **its rules freeze once
    `FINDINGS_1.md` reports**, because a change to them invalidates every comparison in
    `RESULTS.md`. Improvements go into a new experiment, unless the owner rewrites this one, as
    `AGENTS.md` says.

    The hypothesis is in [`BLUEPRINT_1.md`](BLUEPRINT_1.md), **written before this notebook's
    rule**. The running log is [`JOURNAL_1.md`](JOURNAL_1.md); the results that survive are in
    [`FINDINGS_1.md`](FINDINGS_1.md).

    **A marimo notebook.** From the repository's root,
    `uv run python Experiments/Experiment_1/experiment_1_marimo.py` runs every cell as a script and
    saves no output in the file; `uv run marimo edit Experiments/Experiment_1/experiment_1_marimo.py`
    opens it cell by cell, and its session cache, `__marimo__/`, is never committed. **In the
    template it holds the cells every strategy runs** — marimo's own, and the setup that finds the
    repository and imports the shared modules — and, for each section, what is expected in it.
    Write the other cells beneath each section's description.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    The rule is [`BLUEPRINT_1.md`](BLUEPRINT_1.md)'s, committed before this notebook held a line of
    it: on the first trading day of each month, at the close, the KN US Equity Core's members with a
    golden cross at the close before, ranked and weighted by 63-day traded value, no weight
    above 20%, no KN sector above 50% and none below 1%, a held name left alone when its target
    moved by half a point or less; **a held name whose prices stop sold at the close of its last
    priced day**, its weight poured into the names still held; cash paid at the Fed funds rate less
    half a point; every cost inside the engine, 0.75 cents a share, slippage in it;
    each book priced once over the whole window; judged against the KN US Equity Core, `SPY`, the
    same rule without the cross and the same rule without the sector cap, from 1999-12-31 to
    2026-10-31. The four books are `golden_cross_50_200`, the rule; `no_cross`, its control;
    `equal_weight`; and `no_sector_cap`. **Every figure comes from the engine or the attribution
    library**; this notebook only writes books, asks for their prices and reads the answers.
    """)
    return


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Position in the pipeline

    This notebook is **only the strategy**. The universe and the data are built by earlier stages and
    are simply read here:

    ```
    Universe/universe_marimo.py   ->  Security_Master.csv, Data_Issues.csv
    Data/curator.py               ->  Data/Curator/Time_Series/     m_* + c_*
    Data/refinery.py              ->  Data/Refinery/Time_Series/    + r_*      <- read here
    Data/analyzer_marimo.py       ->  the measurements the blueprint's predictions came from
            |
            v
    experiment_1_marimo.py        ->  Portfolio/  ->  Backtest/  ->  Attribution/
    ```

    **What this notebook does not do.** It does not download anything, profile the universe, or
    compute a signal. A number about the data itself belongs in the Universe or Data stage, and a
    signal a new experiment needs, on data already downloaded, is an `r_*` calculation in the
    refinery, never a wider download — that separation is what keeps every experiment comparable,
    because all of them read the identical panel.

    **Four modules beside this notebook are shared by every experiment** — `securities_panel.py`,
    `portfolio_construction.py`, `backtest_engine.py` and `attribution_analysis.py`, one per Lab
    library — and no strategy column is named in any of them.

    ## The section contract

    Every experiment notebook has the same shape, so anyone who has read one can read all of them.

    | Section | Contains |
    | --- | --- |
    | 0 · Setup | the repository and the shared modules, then **the strategy's window, columns, bounds and costs** — the only strategy names outside the rule |
    | 1 · The panel | load the refined files, reshape them, and the rebalance calendar |
    | 2 · The rule | selection, sizing, timing, and the control. **The one cell you write** |
    | 2.1 · Invariants | what every rule must pass, whatever it is |
    | 3 · Construction | the book, the diagnostics a person would run it on, and every weight file |
    | 4 · Backtest | the engine, guarded; every cost and the cash priced inside it; every run read whole or excluded by name |
    | 5 · Attribution | where the return came from, guarded the same way |
    | 6 · Counterfactuals | the sweep, and the arms that price who earned the idiosyncratic share |
    | 7 · Verdict | what it concluded, **in words**, the gate read row by row, the handoff and the open items |
    | 8 · Verify | assertions that raise when the output is wrong |
    | 9 · Dashboards | optional: the engine's and the attribution library's own, to look at a run, never to quote |
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **What this notebook does not do.** It does not download anything, profile the universe, or
    compute a signal. A number about the data itself belongs in the Universe or Data stage.

    | Section | Contains |
    | --- | --- |
    | 0 · Setup | paths, and **the strategy's columns** — the only strategy names outside the rule |
    | 1 · The panel | load the curated files, reshape them, and the rebalance calendar |
    | 2 · The rule | selection, sizing, timing. **The one cell you write** |
    | 2.1 · Invariants | what every rule must pass, whatever it is |
    | 3 · Construction | the book, and the diagnostics a person would run it on |
    | 4 · Backtest | the engine, guarded: the four books once each, at the one cost row |
    | 5 · Attribution | where the return came from, for the same four runs, guarded the same way |
    | 6 · Counterfactuals | the months beaten and the overlap: who earned the idiosyncratic share |
    | 7 · Verdict | what it concluded, **in words**, and the gate's criteria 1 to 4, one row |
    | 8 · Verify | assertions that raise when the output is wrong |
    """)
    return


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 0 · Setup

    **The cell below is every strategy's.** It finds the repository's root, whichever folder the
    notebook started in, puts `Experiments/` and `Data/` on the import path, and imports the four
    shared modules and `Data/hand_supplied.py`. Then the strategy's own setup, in a cell of its own:
    the window, the columns, the bounds, the costs and the arms, as `BLUEPRINT_1.md` fixed them.
    **Declare them here, not in a shared module**, so a signal never becomes every later
    experiment's default without anyone deciding it. Read only the columns the strategy consumes.

    **And the sealed period**: the last day the panel is read is the day before `sealed_from` in
    `Universe/Window.csv`, unless the blueprint's *The sealed period* opens it — then, and only
    then, this setup says so. An iteration never opens it on its own.

    **And the exclusions**: the names the blocking rows of `Universe/Data_Issues.csv` list, read from
    the register and never typed — typed once more beside them, as the blueprint names them, only so
    section 8 can check that the two agree. A blocking row is a label until a stage reads it; this is
    the stage.

    **Three price columns do three different jobs** — the daily mark, the fill, and the price a
    commission ticket is written in — and getting them out of step is silent: the backtest P&L and
    the attribution would quietly run on different bases. The mark and the fill share one
    total-return basis, and the fill is a price a real order gets.

    **The costs and the cash are settings of the engine**, named here once: commission in basis
    points; the engine's spread-and-impact slippage and the half-spread it falls back on; the flat
    half-spread every book is priced again at; a stress row and a small account beside the base; the
    cash reserve; and how much of its window a run must value to be read.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    Three price columns do **three different jobs**, and getting them out of step is silent:

    | Role | Column | Why |
    | --- | --- | --- |
    | Daily mark | `c_close_dividend_and_split_adjusted` | the total-return close the Curator rebuilt from the exact close and the actions |
    | Fill | `c_close_dividend_and_split_adjusted` | the close of the rebalance date, a market-on-close order; the rule read the close before it |
    | Commission price | `m_close` | the unadjusted close a ticket shows, and the order's share count; commission is 0.75 cents on each |

    Every cost is the engine's, at **one cost row: 0.75 cents a share, 0.5 of commission and
    0.25 for slippage, charged together as a commission**, and every book fills at the close, both the owner's decisions of 2026-12-14, after the
    earlier results were seen ([`JOURNAL_1.md`](JOURNAL_1.md)), so this experiment and Experiment 2
    are priced alike. The interest on cash comes from FRED's `DFF` less half a point, which is also
    the risk-free rate of every Sharpe ratio below.
    """)
    return


# --- example: end ---


@app.cell
def _():
    import os
    import pathlib
    import sys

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

    EXPERIMENT_DIRECTORY = REPOSITORY_ROOT / "Experiments" / "Experiment_1"
    return (
        EXPERIMENT_DIRECTORY,
        attribution_analysis,
        backtest_engine,
        hand_supplied,
        numpy,
        pandas,
        portfolio_construction,
        securities_panel,
    )


# --- example: begin ---


@app.cell
def _(attribution_analysis, backtest_engine, pandas, securities_panel):
    import functools
    import time

    # The window, the bounds, the band and the columns, as BLUEPRINT_1.md fixed them.
    WINDOW_START = pandas.Timestamp("1999-12-31")
    # The sealed period: the blueprint keeps it sealed, and US-Golden-Flow keeps none. Only a
    # blueprint that opens it sets this to True; the window then ends the day before it.
    OPEN_SEALED_PERIOD = False
    WINDOW_END = securities_panel.last_readable_day(
        pandas.Timestamp("2026-10-31"),
        OPEN_SEALED_PERIOD,
    )
    MAXIMUM_WEIGHT = 0.20
    MINIMUM_WEIGHT = 0.01
    BAND = 0.005
    # No KN sector above half the book: the rule's sector cap, in every book but its own control.
    SECTOR_MAXIMUM = 0.50
    # The golden cross as 1 or 0, and the Curator's point-in-time flag the rule reads: a member with
    # the cross at 1 at the prior close.  Experiment 1 reads the Curator alone.
    CROSS_COLUMN = "c_golden_cross_50_200"
    ELIGIBLE_COLUMN = "c_eligible_golden_cross_50_200"
    SCORE_COLUMN = "c_traded_value_sma_63d"
    MEMBERSHIP_COLUMN = "c_index_weight"
    # Every book fills at the rebalance date's close, the column it marks on; commission and the
    # order's share count read the unadjusted close.
    FILL_COLUMN = "c_close_dividend_and_split_adjusted"
    MARK_COLUMN = "c_close_dividend_and_split_adjusted"
    COMMISSION_PRICE_COLUMN = "m_close"

    # The one cost row every book and every verdict is read at: $0.0075 a share, slippage in it, the
    # owner's decision of 2026-12-14, after the earlier results were seen (JOURNAL_1.md).
    INITIAL_CAPITAL = 1_000_000
    COMMISSION_MODEL = "per_share"
    COMMISSION_DOLLARS_PER_SHARE = 0.0075
    SLIPPAGE_MODEL = "basis_points"
    SLIPPAGE_BASIS_POINTS = 0.0
    COST_ROW = "per_share_0075"
    COST_SUFFIX = ", per share"
    # The engine's buffer for costs, 1%, and every book struck 99.5% invested, the setting the
    # replaced version ran on after its 100% stopped the engine on 2008-07-01 (JOURNAL_1,
    # 2026-11-19). A book the engine stops is excluded by name, and Verify
    # raises on it: the four are then struck again at 99.0%, the blueprint's fallback.
    CASH_RESERVE = 0.01
    INVESTED = 0.995
    # The four books, each priced once over the whole window. The sub-periods, the random books,
    # the shifted-entry books, the sweep, the band's widths, the stress row and the small account
    # are not priced in this version: their figures are the replaced versions', at their tags and
    # in RESULTS.md, and what needs them reads "not evidenced".
    BOOK_NAMES = (
        "golden_cross_50_200",
        "no_cross",
        "equal_weight",
        "no_sector_cap",
    )
    # A run the engine stopped valuing before its window's end is excluded by name, never read.
    VALUED_SHARE_REQUIRED = 0.99
    UNVALUED_DAYS_AT_END_ALLOWED = 5
    # The four base books' attribution as the KaxaNuk Lab imports it: Attribution Analysis's own
    # workbook, written from the same result the tables below are read from.
    LAB_REPORT_BOOKS = {
        f"{_name}{COST_SUFFIX}": f"{_name}_{COST_ROW}"
        for _name in BOOK_NAMES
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
    # Each security's KN sector, the factor model's own classification: today's, for every date.
    SECTORS = attribution_analysis.kn_sectors(attribution_analysis.load_factor_returns())
    print(f"window {WINDOW_START.date()} to {WINDOW_END.date()}; the universe notebook's: "
          f"{window_written['window_start'].iloc[0]} to {window_written['window_end'].iloc[0]}")
    print(f"excluded by name: {', '.join(EXCLUDED)}")
    print(f"engine installed: {backtest_engine.ENGINE_INSTALLED}; "
          f"attribution installed: {attribution_analysis.LIBRARY_INSTALLED}")
    return (
        OPEN_SEALED_PERIOD,
        ATTRIBUTION_WORKERS,
        BAND,
        BOOK_NAMES,
        CASH_RESERVE,
        COMMISSION_DOLLARS_PER_SHARE,
        COMMISSION_MODEL,
        COMMISSION_PRICE_COLUMN,
        COST_ROW,
        COST_SUFFIX,
        CROSS_COLUMN,
        ELIGIBLE_COLUMN,
        EXCLUDED,
        FILL_COLUMN,
        INITIAL_CAPITAL,
        INVESTED,
        LAB_REPORT_BOOKS,
        MARK_COLUMN,
        MAXIMUM_WEIGHT,
        MEMBERSHIP_COLUMN,
        MINIMUM_WEIGHT,
        SCORE_COLUMN,
        SECTORS,
        SECTOR_MAXIMUM,
        SLIPPAGE_BASIS_POINTS,
        SLIPPAGE_MODEL,
        UNVALUED_DAYS_AT_END_ALLOWED,
        VALUED_SHARE_REQUIRED,
        WINDOW_END,
        WINDOW_START,
        WORKERS,
        functools,
        time,
        window_written,
    )


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 · The panel

    Load the refined files through `securities_panel.py`, resolve **one position per security**, and
    reshape them to `dates x securities` matrices, one per column the setup names, on one calendar.
    Nothing after the window's last day is read by any cell below.

    A point-in-time universe contains renamed securities: two identifiers sharing one identity, each
    carrying part of the history. Left alone they are two independent positions and the book
    double-counts at the changeover; the panel stitches them.

    Then the calendar the book trades on — the first trading day of each month, say, each decided on
    the close before it — from `portfolio_construction.py`, so every book of the experiment trades on
    the same dates.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    Load the curated files, resolve **one position per security**, and reshape to `dates x
    securities` matrices. Then the calendar: **the first trading day of each month**, the day the
    orders go in, each decided on the close before it.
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
    WINDOW_END,
    WINDOW_START,
    pandas,
    portfolio_construction,
    securities_panel,
):
    # The fill and the mark are the same column, the close, so it is read once.
    COLUMNS = (
        CROSS_COLUMN,
        ELIGIBLE_COLUMN,
        SCORE_COLUMN,
        MEMBERSHIP_COLUMN,
        MARK_COLUMN,
    )
    matrices = securities_panel.load_matrices(COLUMNS)
    # Nothing after the window's last day is read by any cell below.
    cut = {
        name: matrix.loc[:WINDOW_END]
        for name, matrix in matrices.items()
    }
    membership = cut[MEMBERSHIP_COLUMN].fillna(0.0) > 0
    # A name is priced on a day it has a close to fill at, and tradable when it has one the next
    # day too: on its last priced day a name is sold, never bought, which takes one day of
    # hindsight -- that a series stops is in the data only after it stops. A name priced on the
    # window's last day is not leaving.
    priced = cut[FILL_COLUMN].notna()
    tradable = portfolio_construction.exit_before_price_stops(priced)
    allowed = pandas.Series(
        ~cut[FILL_COLUMN].columns.isin(EXCLUDED),
        index=cut[FILL_COLUMN].columns,
    )
    calendar = cut[FILL_COLUMN].index
    window_days = calendar[(calendar >= WINDOW_START) & (calendar <= WINDOW_END)]
    REBALANCE_DATES = portfolio_construction.first_trading_days_of_month(window_days)
    print(f"panel: {len(calendar)} dates x {len(allowed)} positions; window: {len(window_days)} days")
    print(f"rebalance dates: {len(REBALANCE_DATES)}, the first {REBALANCE_DATES[0].date()}, "
          f"the last {REBALANCE_DATES[-1].date()}")
    print(f"members per window day: {int(membership.loc[window_days].sum(axis=1).min())} "
          f"to {int(membership.loc[window_days].sum(axis=1).max())}")
    return REBALANCE_DATES, allowed, cut, membership, priced, tradable, window_days


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 · The rule — the one cell you write

    Three statements, in order: **who is eligible**, **how much of each**, and **when to trade**.
    Everything below reads what this cell produces: `REBALANCE_DATES`, the days the book is struck;
    `target_weights`, `REBALANCE_DATES x securities`, its rows summing to **at most** 1.0; and, under
    a no-trade band, `struck_weights`, the book actually struck — the target, except where the band
    leaves a held name as it drifted. The control is written here too, on the rule's own dates.

    **Rows sum to at most one, not to exactly one.** A book that must be fully invested cannot express
    a defensive strategy. What the weights leave is cash, which the engine pays interest on.

    **Sizing is a seam, not a decision buried in the rule.** Hand the eligible set and a history
    already cut off before today to a weighting function in `portfolio_construction.py`, and
    swapping equal weight for inverse volatility, hierarchical risk parity or any other method of the
    KaxaNuk Portfolio Construction library is one line. That is what makes two experiments comparable
    rather than merely adjacent.

    ### The look-aheads, stated plainly

    **The lag.** Everything the rule reads on a rebalance date *d* is read at the close of the trading
    day before it, and the fill is at *d*'s price. A condition read on *d* itself — a price to fill
    at — is named as the one same-day condition.

    **No delisting exit.** The engine sells a position whose prices stop at its last price, so the
    rule takes no day of hindsight for it. A gap inside a series, which the engine cannot price, is a
    blocking row of the register, and the name is excluded by name.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    | Object | Type | Meaning |
    | --- | --- | --- |
    | `REBALANCE_DATES` | a date index | the first trading day of each month |
    | `target_weights` | `REBALANCE_DATES x securities`, rows at most 1.0 | the target on each date |
    | `struck_weights` | the monthly dates and the sale dates x securities | the book actually struck: the target, except where the band leaves a held name as it drifted; on a sale date, the book as it drifted, the leaving name sold and its weight poured into the rest |

    **Rows sum to at most one.** The rest is dollar cash, which the engine pays the cash rate.

    ### The look-aheads, stated

    **The lag.** Everything the rule reads on a rebalance date d — membership, the cross, the traded
    value, the band's drifted weights — is read at the close of the trading day before d; the fill is
    d's close. **The one condition read on d** is that the name has a close to fill at.

    **The last-day sale, one day of hindsight.** A held name whose prices stop is sold at the close
    of its last priced day L, and its weight poured into the names still held, by traded value at
    the prior close (equally in `equal_weight`), inside the caps; a name whose L is a monthly date
    is left out of that date's book. That L is the last day is in the data only the day after: for
    an acquisition the closing date was announced, for a bankruptcy or a halt it was not. Sold at the
    close, the book takes the whole of L's move. Each exit is classified from Sharadar's actions
    table and reported.
    """)
    return


@app.cell
def _(
    BAND,
    CROSS_COLUMN,
    ELIGIBLE_COLUMN,
    FILL_COLUMN,
    INVESTED,
    MARK_COLUMN,
    MAXIMUM_WEIGHT,
    MINIMUM_WEIGHT,
    REBALANCE_DATES,
    SCORE_COLUMN,
    SECTORS,
    SECTOR_MAXIMUM,
    allowed,
    cut,
    functools,
    membership,
    portfolio_construction,
    tradable,
):
    # The rule, from BLUEPRINT_1.md. Who may be held on a rebalance date d:
    # `c_eligible_golden_cross_50_200` -- a member with the golden cross at 1 at the close before d --
    # with a traded value then, a close on d and on the day after, not excluded by name. The control
    # keeps everything but the cross: a member with a 200-day history.
    def eligibility(
        cross_column: str,
        use_cross: bool,
        score_column: str,
    ) -> "pandas.DataFrame":
        """Who may be held on each rebalance date, decided at the prior close."""
        crossed_before = cut[cross_column].shift(1)
        member_before = membership.shift(1, fill_value=False)
        score_before = cut[score_column].shift(1)
        eligible = (
            member_before & crossed_before.notna() & score_before.notna() & tradable & allowed
        )

        if use_cross and cross_column == CROSS_COLUMN:
            eligible = eligible & (cut[ELIGIBLE_COLUMN] == 1)
        elif use_cross:
            eligible = eligible & (crossed_before == 1)

        return eligible.loc[REBALANCE_DATES]

    def target_book(
        cross_column: str = CROSS_COLUMN,
        score_column: str = SCORE_COLUMN,
        maximum_weight: float = MAXIMUM_WEIGHT,
        minimum_weight: float = MINIMUM_WEIGHT,
        use_cross: bool = True,
        sector_maximum: float | None = SECTOR_MAXIMUM,
    ) -> "pandas.DataFrame":
        """The target on every rebalance date; the bounds set the count, the seam cuts the score."""
        weigher = None if sector_maximum is None else functools.partial(
            portfolio_construction.bounded_by_score_and_sector,
            sectors=SECTORS,
            sector_maximum=sector_maximum,
        )

        return portfolio_construction.bounded_book(
            eligibility(cross_column, use_cross, score_column),
            cut[score_column],
            maximum_weight,
            minimum_weight,
            weigher,
        )

    def sale_dates(targets: "pandas.DataFrame") -> "pandas.DatetimeIndex":
        """The book's own sale dates: each held name's last priced day between two monthly dates."""

        return portfolio_construction.last_day_sale_dates(
            targets,
            cut[FILL_COLUMN],
        )

    def strike(
        targets: "pandas.DataFrame",
        band: float = BAND,
        sector_maximum: float = SECTOR_MAXIMUM,
        maximum_weight: float = MAXIMUM_WEIGHT,
        dates: "pandas.DatetimeIndex | None" = None,
        sized_equally: bool = False,
    ) -> "pandas.DataFrame":
        """
        The book struck on each date: the target, except where the band keeps a held name.

        The traded names take up what the kept names leave of a book invested to `INVESTED`,
        inside the same caps; on a sale date the book sells a held name at the close of its last
        priced day and pours its weight into the names still held, by traded value at the prior
        close, or equally for the equal-weight arm, and a book that sells nothing that day keeps
        what it drifted to.
        """
        return portfolio_construction.banded_book(
            targets,
            cut[MARK_COLUMN].shift(1),
            cut[FILL_COLUMN],
            band,
            maximum_weight=maximum_weight,
            sectors=SECTORS,
            sector_maximum=sector_maximum,
            invested=INVESTED,
            top_up_dates=sale_dates(targets) if dates is None else dates,
            top_up_scores=None if sized_equally else cut[SCORE_COLUMN].shift(1),
            sell_on_last_day=True,
        )

    target_weights = target_book()
    control_targets = target_book(use_cross=False)
    # The control trades on the rule's dates: the monthly dates and the sale dates of both books.
    shared_sales = sale_dates(target_weights).union(sale_dates(control_targets))
    struck_weights = strike(
        target_weights,
        dates=shared_sales,
    )
    control_weights = strike(
        control_targets,
        dates=shared_sales,
    )
    # The cap's own control: the rule with the sector cap removed, on its own sale dates.
    uncapped_targets = target_book(sector_maximum=None)
    uncapped_weights = strike(
        uncapped_targets,
        sector_maximum=1.0,
    )
    held_counts = (target_weights > 0).sum(axis=1)
    print(f"rebalance dates: {len(REBALANCE_DATES)} monthly and {len(shared_sales)} sale dates "
          f"shared by the rule and its control")
    print(f"target holdings per date: {int(held_counts.min())} to {int(held_counts.max())}, "
          f"median {float(held_counts.median()):.0f}")
    print(f"invested, struck: {float(struck_weights.sum(axis=1).min()):.3f} to "
          f"{float(struck_weights.sum(axis=1).max()):.3f}, "
          f"mean {float(struck_weights.sum(axis=1).mean()):.4f}; "
          f"dates under 99%: {int((struck_weights.sum(axis=1) < 0.99).sum())}")
    return (
        control_targets,
        control_weights,
        eligibility,
        shared_sales,
        strike,
        struck_weights,
        target_book,
        target_weights,
        uncapped_targets,
        uncapped_weights,
    )


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2.1 · Invariants

    Cheap to check here, expensive to discover inside a P&L. **Every rule must pass these unchanged**,
    whatever the strategy is; this section prints them and section 8 raises on them:

    - no book is more than fully invested, and none is negatively invested;
    - no negative weights, if the strategy is long-only;
    - no target outside the bounds the blueprint names;
    - **every security paid for today had its signal on the prior close** — check the signal itself,
      not the composed eligibility, because the signal is the thing that had to exist in advance;
    - every security bought has a price to fill at on the day it is bought;
    - no name a blocking row of the register lists is ever held;
    - under a band, every struck weight is its target or a held name's drift within the band, and
      the struck weights the band leaves outside the bounds are counted;
    - the control trades only on the rule's dates.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    Cheap to check here, expensive to discover inside a P&L. On the **targets**: never more than
    fully invested, no negative weight, no weight above the cap or under the floor, every holding a
    member with its cross at 1 at the prior close and a close on its date and the day after, no
    excluded name. On the **struck book**: never more than fully invested, every weight either its
    target or a held name's drift within half a point of it — the band's excursions outside the
    bounds counted — and **on a sale date**, nothing bought that
    was not held and nothing sold but a name on its last priced day.
    """)
    return


@app.cell
def _(
    BAND,
    EXCLUDED,
    FILL_COLUMN,
    MARK_COLUMN,
    MAXIMUM_WEIGHT,
    MINIMUM_WEIGHT,
    REBALANCE_DATES,
    CROSS_COLUMN,
    ELIGIBLE_COLUMN,
    SECTORS,
    SECTOR_MAXIMUM,
    control_targets,
    control_weights,
    cut,
    membership,
    priced,
    struck_weights,
    target_weights,
    tradable,
):
    held = target_weights > 0
    cross_yesterday = cut[CROSS_COLUMN].shift(1).reindex_like(held)
    sector_of_name = [
        SECTORS.get(str(name), "unclassified")
        for name in target_weights.columns
    ]
    target_by_sector = target_weights.T.groupby(sector_of_name).sum().T
    control_by_sector = control_targets.T.groupby(sector_of_name).sum().T
    struck_on_targets = struck_weights.reindex_like(target_weights).fillna(0.0)
    struck_by_sector = struck_on_targets.T.groupby(sector_of_name).sum().T
    # The Curator's flag against what it says: a member with the cross at 1 at the prior close.
    flag = (cut[ELIGIBLE_COLUMN] == 1).loc[REBALANCE_DATES]
    recomputed = (
        membership.shift(1, fill_value=False) & (cut[CROSS_COLUMN].shift(1) == 1)
    ).loc[REBALANCE_DATES]
    flag_disagreements = int((flag != recomputed).sum().sum())
    member_yesterday = membership.shift(1, fill_value=False).reindex_like(held)
    priced_today = priced.reindex_like(held)
    struck_held = struck_weights.reindex_like(target_weights).fillna(0.0)
    # The names the band left above their targets, counted by sector: each may carry its sector past
    # the cap by at most the band and a point overnight, so that is the struck sector's bound.
    kept_above = (struck_held - target_weights) > 1e-9
    kept_above_by_sector = kept_above.T.groupby(sector_of_name).sum().T
    # What the kept names' own move on the date added to each sector, from the prior close to the fill.
    _own_move = (cut[MARK_COLUMN] / cut[MARK_COLUMN].shift(1)).reindex_like(struck_held).fillna(1.0)
    _moved = (struck_held * (1 - 1 / _own_move)).clip(lower=0.0).where(kept_above, 0.0)
    _moved_by_sector = _moved.T.groupby(sector_of_name).sum().T
    struck_invested = struck_held.sum(axis=1)
    outside_bounds = struck_held.where(struck_held > 0)
    band_excursions = int(
        ((outside_bounds > MAXIMUM_WEIGHT + 1e-9) | (outside_bounds < MINIMUM_WEIGHT - 1e-9)).sum().sum()
    )
    # Each sale row beside the row the book held before it, and which names left that day: priced
    # on it and not on the next.
    _is_sale = ~struck_weights.index.isin(REBALANCE_DATES)
    _day_move = (cut[MARK_COLUMN] / cut[MARK_COLUMN].shift(1)).reindex(
        index=struck_held.index,
        columns=struck_held.columns,
    ).fillna(1.0)
    _over_cap = struck_held > MAXIMUM_WEIGHT + BAND + 0.01
    _held_before = struck_weights.shift(1, fill_value=0.0).reindex(index=struck_held.index) > 0
    _explained = _held_before & (struck_held / _day_move <= MAXIMUM_WEIGHT + BAND + 0.01)
    sale_rows = struck_weights.loc[_is_sale]
    sale_before = struck_weights.shift(1).fillna(0.0).loc[_is_sale]
    sale_leaving = (priced & ~tradable).reindex(
        index=sale_rows.index,
        columns=sale_rows.columns,
    ).fillna(False)
    # Every struck row of either book, against which names had a close that day.
    struck_priced = priced.reindex(
        index=struck_weights.index,
        columns=struck_weights.columns,
    ).fillna(False)
    control_priced = priced.reindex(
        index=control_weights.index,
        columns=control_weights.columns,
    ).fillna(False)
    tradable_today = tradable.reindex_like(held)
    # What each struck row would be had nothing traded since the row before: every name grown by
    # its own fill price -- a sale is booked at the close, and the names kept are written as they
    # drifted to it -- the cash left as it was. A sale pours a sold name's weight only into room
    # under the cap, so a sale-date weight past the cap, the band and a point is the rule's only as
    # the name's own drift between two monthly dates, within a fifth of a point for the pour's
    # rescaling.
    _marks = cut[FILL_COLUMN].ffill().reindex(
        index=struck_weights.index,
        columns=struck_weights.columns,
    )
    _struck_before = struck_weights.shift(1).fillna(0.0)
    _grown = _struck_before * (_marks / _marks.shift(1)).fillna(1.0)
    _book_grown = _grown.sum(axis=1) + 1 - _struck_before.sum(axis=1)
    sale_drifted = _grown.div(_book_grown, axis=0).loc[_is_sale]
    sale_over = sale_rows > MAXIMUM_WEIGHT + BAND + 0.01
    print(f"sale-date weights past the cap, the band and a point: {int(sale_over.sum().sum())}")
    invariants = {
        "no target more than fully invested": bool((target_weights.sum(axis=1) <= 1.0 + 1e-9).all()),
        "no negative target": bool((target_weights >= -1e-12).all().all()),
        "no target above the cap": bool((target_weights <= MAXIMUM_WEIGHT + 1e-9).all().all()),
        "no held target below the floor": bool(
            (~held | (target_weights >= MINIMUM_WEIGHT - 1e-9)).all().all()
        ),
        "every holding had its cross at 1 at the prior close": bool(
            (~held | (cross_yesterday == 1)).all().all()
        ),
        "no target sector above the sector cap": bool(
            (target_by_sector <= SECTOR_MAXIMUM + 1e-9).all().all()
        ),
        "no control target sector above the sector cap": bool(
            (control_by_sector <= SECTOR_MAXIMUM + 1e-9).all().all()
        ),
        # How far the band lets a struck sector sit above the cap is reported, not held to a fixed
        # margin: what is checked is that only the band's kept names carry it there, each by no more
        # than the band, a point, and its own move that day.
        "no struck sector above the cap by more than its kept names drifted": bool(
            (
                struck_by_sector
                <= SECTOR_MAXIMUM
                + (BAND + 0.01) * kept_above_by_sector
                + _moved_by_sector
                + 1e-9
            ).all().all()
        ),
        "c_eligible_golden_cross_50_200 agrees with membership and the cross at the prior close": (
            flag_disagreements <= 0.0001 * flag.size
        ),
        "every holding was a member at the prior close": bool((~held | member_yesterday).all().all()),
        "every holding has a close on its date": bool((~held | priced_today).all().all()),
        "no target holds a name on its last priced day": bool(
            (~held | tradable_today).all().all()
        ),
        "no struck book of the rule or its control holds a name with no close on its date": bool(
            (~((struck_weights > 0) & ~struck_priced)).all().all()
            and (~((control_weights > 0) & ~control_priced)).all().all()
        ),
        "no excluded name is ever held": not bool(
            held[[name for name in EXCLUDED if name in held]].any().any()
        ),
        "no struck book more than fully invested": bool((struck_invested <= 1.0 + 1e-6).all()),
        "no negative struck weight": bool((struck_held >= -1e-12).all().all()),
        # A kept name is decided at the prior close and written at d's close, so its own day's move can
        # carry it past the band: past the cap, the band and a point is the rule's only for a name
        # already held whose move that day explains it. A traded name may sit above its target, by
        # what the kept names left, but never the cap.
        "no struck weight past the cap, the band and a point but by the name's own day": bool(
            (~_over_cap | _explained).all().all()
        ),
        "no entry struck above the cap": bool(
            (struck_held <= MAXIMUM_WEIGHT + 1e-9)
            .where(struck_held.shift(1, fill_value=0.0) <= 0, True).all().all()
        ),
        "the control trades only on the rule's dates": bool(
            control_weights.index.equals(struck_weights.index)
        ),
        "every monthly date is a rebalance date of the rule": bool(
            REBALANCE_DATES.isin(struck_weights.index).all()
        ),
        # A sale only sells a name on its last priced day and pours its weight into what the book
        # holds: nothing new is bought, nothing else is sold, and no weight leaves the band's
        # allowance.
        "a sale buys no name the book did not hold": bool(
            (~(sale_rows > 0) | (sale_before > 0)).all().all()
        ),
        "a sale sells only a name on its last priced day": bool(
            (~((sale_before > 0) & (sale_rows <= 0)) | sale_leaving).all().all()
        ),
        "a sale sells every held name on its last priced day": bool(
            (~((sale_before > 0) & sale_leaving) | (sale_rows <= 0)).all().all()
        ),
        "no sale-date weight above the cap, the band and a point but by the name's own drift": bool(
            (~sale_over | (sale_rows <= sale_drifted + 0.002)).all().all()
        ),
        "no sale-date book more than fully invested": bool(
            (sale_rows.sum(axis=1) <= 1.0 + 1e-6).all()
        ),
    }

    for _name, _passed in invariants.items():
        print(f"{'PASS' if _passed else 'FAIL'}  {_name}")

    print(f"struck weights the band left outside the 1% to 20% bounds: {band_excursions}")
    print(f"largest struck weight above its target: {float((struck_held - target_weights).max().max()):.4f}")
    print(f"rebalance dates with a struck sector above the cap: "
          f"{int((struck_by_sector > SECTOR_MAXIMUM + 1e-9).any(axis=1).sum())} of "
          f"{len(struck_by_sector)}")
    print(f"largest struck sector: {float(struck_by_sector.max().max()):.4f}; "
          f"eligibility flag disagreements: {flag_disagreements} of {flag.size} name-dates")
    print(f"share of rebalance dates the sector cap binds: "
          f"{float((target_by_sector >= SECTOR_MAXIMUM - 1e-9).any(axis=1).mean()):.3f}")
    return band_excursions, invariants


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 · Construction — is this a book you would actually run?

    **This is where step 4, Portfolio Construction, lives.** Four properties, each with a failure mode
    a performance chart would hide: the invested share over time, the orders and the turnover, the
    holdings and their concentration, and any drift into one group. Turnover measured here is target
    to target; the engine's own orders and daily weights, in section 4, are the figures quoted.

    > **The blueprint's predictions about the *shape* of the book, rather than about its return, are
    > settled here — before any backtest.** They are the first ones that can be wrong, and the
    > cheapest to be wrong about.

    Then **every book the experiment prices is written** — the rule, its control, every arm and every
    sweep setting — before any is priced, through `backtest_engine.write_weight_file`: wide, keyed by
    the identifier the market-data files are named by, its columns summing to at most one.
    **Capacity** is read here too: each trade's size against the name's traded value at the prior
    close.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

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
    years = (WINDOW_END - WINDOW_START).days / 365.25
    holdings_count = (struck_weights > 0).sum(axis=1)
    effective_positions = 1 / struck_weights.pow(2).sum(axis=1).replace(0, numpy.nan)
    previous_held = (struck_weights.shift(1).fillna(0.0) > 0)
    # A sale date has no target of its own: every name it holds is bought into, so none is kept.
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
        "annual turnover, one way, struck to struck": round(float(turnover.sum() / years), 2),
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
    BOOK_NAMES,
    EXPERIMENT_DIRECTORY,
    MAXIMUM_WEIGHT,
    REBALANCE_DATES,
    SECTORS,
    SECTOR_MAXIMUM,
    backtest_engine,
    control_weights,
    pandas,
    portfolio_construction,
    securities_panel,
    strike,
    struck_weights,
    target_weights,
    uncapped_weights,
):
    # Every book this experiment prices, written before any is priced: the rule and its control on
    # the rule's dates, the rule without the sector cap and the equal-weight arm each on its own
    # sale dates, every one under its band, and every one but the uncapped arm inside the same
    # sector cap.
    # The rule's own names, equally weighted inside the same caps: equal scores, no floor.
    equal_rows = {}

    for _date in REBALANCE_DATES:
        _names = target_weights.columns[target_weights.loc[_date] > 0]
        equal_rows[_date] = portfolio_construction.bounded_by_score_and_sector(
            pandas.Series(1.0, index=_names),
            MAXIMUM_WEIGHT,
            0.0,
            SECTORS,
            SECTOR_MAXIMUM,
        )

    equal_targets = pandas.DataFrame.from_dict(equal_rows, orient="index").reindex(
        index=REBALANCE_DATES,
        columns=target_weights.columns,
    ).fillna(0.0)
    books = {
        "golden_cross_50_200": struck_weights,
        "no_cross": control_weights,
        "equal_weight": strike(
            equal_targets,
            sized_equally=True,
        ),
        "no_sector_cap": uncapped_weights,
    }
    # Each book's weight file is named for what the book is, by the owner's word of 2026-12-10.
    file_names = {
        _label: _label
        for _label in books
    }
    # The KaxaNuk app lists the top level of `Portfolio/`: the four books a reader compares go
    # there, and the copies written under the cost row's name go beneath it, in
    # section 4, which the app ignores.
    for _label, _weights in books.items():
        backtest_engine.write_weight_file(
            securities_panel.expand_to_identifiers(_weights),
            EXPERIMENT_DIRECTORY,
            file_names[_label],
            backtest_engine.PORTFOLIO_FOLDER,
        )

    print(f"books written to Portfolio/: {len(books)} of the {len(BOOK_NAMES)} the rule names")
    return books, file_names


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The exits

    Every name a book sold on its last priced day: why its prices stopped, from Sharadar's actions
    table — an acquisition or a merger, announced before it closed; a bankruptcy or a regulatory
    delisting, which nobody announced; or not named — its weight at the sale, and the move from the
    close before to the close of that day, which the book took.
    """)
    return


@app.cell
def _(
    EXPERIMENT_DIRECTORY,
    FILL_COLUMN,
    MARK_COLUMN,
    books,
    cut,
    pandas,
    priced,
    securities_panel,
    tradable,
):
    # A name is sold on its last priced day when the book held it the row before, holds none of it
    # on this row, and it leaves that day. Every struck row after the first is read, the monthly
    # dates too: a monthly date's target leaves out a name whose last priced day falls on it.
    _leaving = priced & ~tradable
    # A sale is booked at the close, so each held name is drifted by its fill price, as the book
    # writes it.
    _marks = cut[FILL_COLUMN].ffill()
    _close_before = _marks.shift(1)
    _exit_rows = []

    for _label, _weights in books.items():
        _before = _weights.shift(1).fillna(0.0)
        # Each held name as it drifted from the row before to the sale day's close.
        _marks_on_rows = _marks.reindex(
            index=_weights.index,
            columns=_weights.columns,
        )
        _grown = _before * (_marks_on_rows / _marks_on_rows.shift(1)).fillna(1.0)
        _book_grown = _grown.sum(axis=1) + 1 - _before.sum(axis=1)
        _drifted = _grown.div(_book_grown, axis=0)

        for _date in _weights.index[1:]:
            _sold = _weights.columns[
                (_before.loc[_date] > 0).to_numpy()
                & (_weights.loc[_date] <= 0).to_numpy()
                & _leaving.loc[_date].reindex(_weights.columns).fillna(False).to_numpy()
            ]

            for _name in _sold:
                _exit_rows.append({
                    "book": _label,
                    "position": _name,
                    "last_day": _date,
                    "weight at the sale": float(_drifted.loc[_date, _name]),
                    "prior close to the close of the last day": float(
                        cut[MARK_COLUMN].loc[_date, _name] / _close_before.loc[_date, _name] - 1
                    ),
                })

    _columns = [
        "book",
        "position",
        "last_day",
        "weight at the sale",
        "prior close to the close of the last day",
    ]
    _exits = pandas.DataFrame(
        _exit_rows,
        columns=_columns,
    )
    exits_table = (
        securities_panel.classify_exits(_exits)
        if len(_exits) > 0
        else _exits.assign(reason=pandas.Series(dtype=str))
    )
    exits_table["not an acquisition"] = exits_table["reason"] != "acquisition or merger"
    (EXPERIMENT_DIRECTORY / "Backtest").mkdir(
        parents=True,
        exist_ok=True,
    )
    exits_table.to_csv(
        EXPERIMENT_DIRECTORY / "Backtest" / "exits.csv",
        index=False,
    )
    _not_acquired = exits_table[exits_table["not an acquisition"]]
    _weighted_move = (
        _not_acquired["weight at the sale"] * _not_acquired["prior close to the close of the last day"]
    )
    exits_summary = pandas.DataFrame({
        "exits": exits_table.groupby("book").size(),
        "not acquisitions": _not_acquired.groupby("book").size(),
        "their weight at the sale, summed": (
            _not_acquired.groupby("book")["weight at the sale"].sum()
        ),
        "their last day's move, weighted": _weighted_move.groupby(_not_acquired["book"]).sum(),
    }).reindex(list(books)).fillna(0)
    print(exits_summary.to_string())
    print()
    print(exits_table.groupby(["book", "reason"]).size().to_string())
    print()
    print(_not_acquired.to_string(index=False))
    return (exits_table,)


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4 · Backtest — KaxaNuk Backtest Engine

    **In plain words:** run the rules over history, with costs, without peeking ahead.

    **This is the only backtest in the repository**, and results are accepted **net** or not at all.
    Every cost and the cash are the engine's: commission in basis points of the notional, slippage
    from its spread-and-impact model, the interest the cash earns at a rate file's rate less a
    broker's spread, a delisted name sold at its last price. **Every book is priced again at a flat
    half-spread** beside the model, so a verdict that rides on the spread estimate shows it. The books
    go to the engine together, in its batch mode, each answer cached by its weight file and settings.

    **Every run is read whole or excluded by name.** A run the engine stopped valuing before its
    window's end — a cash error at a rebalance whose costs outran the reserve, say — can still return
    figures over the stub. Count the days each run valued against the trading days of its window,
    exclude a short one **by name, with its reason**, write the list to
    `Backtest/excluded_runs.csv`, and let no cell below read it. A criterion that needs an excluded
    run reads "not evidenced".

    > **Guard the import.** The engine installs from KaxaNuk's licensed index rather than PyPI, so
    > this section reports what is missing and skips without it. Everything in `Portfolio/` is
    > already written and does not depend on the engine — a clone with no licence gets a real book
    > and no numbers, by design.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **The only backtest in the repository**, and results are accepted **net** or not at all. The
    engine fills at the close, holds integer shares and a 1% cash reserve, charges 0.75 cents a share
    and no slippage, pays the cash the Fed funds rate less half a point, and marks the book daily; a
    name whose prices stop the book has already sold on its last priced day. **Each of the four books
    is priced once, over the whole window, at that one cost row.** A book the engine stops, or values short of the window, is excluded by
    name with its reason, and Verify raises on it.
    """)
    return


@app.cell
def _(
    CASH_RESERVE,
    COMMISSION_DOLLARS_PER_SHARE,
    COMMISSION_MODEL,
    COMMISSION_PRICE_COLUMN,
    COST_ROW,
    COST_SUFFIX,
    EXPERIMENT_DIRECTORY,
    FILL_COLUMN,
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
    file_names,
    pandas,
    securities_panel,
    time,
    window_days,
):
    _engine_started = time.perf_counter()

    def task(
        portfolio_name: str,
        start: "pandas.Timestamp",
        end: "pandas.Timestamp",
    ) -> dict:
        """One engine run's settings at the one cost row, and the folder its weight file is in."""
        return {
            "experiment_directory": str(EXPERIMENT_DIRECTORY),
            "portfolio_folder": backtest_engine.VARIANTS_FOLDER,
            "portfolio_name": portfolio_name,
            "start": start.date().isoformat(),
            "end": end.date().isoformat(),
            "initial_capital": INITIAL_CAPITAL,
            "commission_basis_points": 0.0,
            "commission_model": COMMISSION_MODEL,
            "commission_dollars_per_share": COMMISSION_DOLLARS_PER_SHARE,
            "slippage_model": SLIPPAGE_MODEL,
            "slippage_basis_points": SLIPPAGE_BASIS_POINTS,
            "cash_reserve_percentage": CASH_RESERVE,
            "execution_price_column": FILL_COLUMN,
            "commission_price_column": COMMISSION_PRICE_COLUMN,
        }

    # Each of the four books once, over the whole window, at the one cost row: the same weights
    # as in Portfolio/, under the row's name, so a cached answer at another row is never read.
    first_day = REBALANCE_DATES[0]
    tasks = []
    runs_by_label = {}

    for _label in books:
        _priced_name = f"{file_names[_label]}_{COST_ROW}"
        backtest_engine.write_weight_file(
            securities_panel.expand_to_identifiers(books[_label]),
            EXPERIMENT_DIRECTORY,
            _priced_name,
            backtest_engine.VARIANTS_FOLDER,
        )
        tasks.append(task(
            _priced_name,
            first_day,
            WINDOW_END,
        ))
        runs_by_label[f"{_label}{COST_SUFFIX}"] = _priced_name

    priced_runs = backtest_engine.price_books(tasks, WORKERS)
    all_runs = {
        _label: priced_runs[_name]
        for _label, _name in runs_by_label.items()
    }
    _tasks_by_name = {
        _settings["portfolio_name"]: _settings
        for _settings in tasks
    }
    # A run the engine stopped valuing early -- a cash error at a rebalance whose costs outran the
    # reserve -- or refused is excluded by name with its reason, and no cell below reads it.
    excluded_runs = {}

    for _label, _run in all_runs.items():
        if not _run["success"]:
            excluded_runs[_label] = f"the engine refused it: {str(_run['error'])[:200]}"

            continue

        _settings = _tasks_by_name[runs_by_label[_label]]
        _run_days = window_days[
            (window_days >= pandas.Timestamp(_settings["start"]))
            & (window_days <= pandas.Timestamp(_settings["end"]))
        ]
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
    print(f"engine runs: {len(all_runs)}, read: {len(runs)}, excluded by name: {len(excluded_runs)}")

    for _label, _reason in excluded_runs.items():
        print(f"  {_label}: {_reason}")

    pandas.Series(excluded_runs, name="reason").to_csv(
        EXPERIMENT_DIRECTORY / "Backtest" / "excluded_runs.csv"
    )
    print(f"the engine took {time.perf_counter() - _engine_started:.1f} seconds")
    return (
        all_runs,
        excluded_runs,
        runs,
        runs_by_label,
        tasks,
    )


@app.cell
def _(BOOK_NAMES, EXPERIMENT_DIRECTORY, COST_SUFFIX, pandas, runs):
    # Every figure below comes from the engine. There is no second simulator in this repository.
    STATISTICS = {
        "CAGR": "Annualized Return (CAGR)",
        "volatility": "Annualized Volatility",
        "Sharpe": "Portfolio Sharpe Ratio",
        "Sortino": "Portfolio Sortino Ratio",
        "max drawdown": "Max Drawdown",
    }
    rows = {}

    for _label, _run in runs.items():
        if not _run["success"]:
            continue

        _statistics = _run["portfolio_stats"]
        rows[_label] = {
            name: _statistics.get(key)
            for name, key in STATISTICS.items()
        }
        rows[_label]["alpha vs the index"] = _statistics.get("Alpha")
        rows[_label]["information ratio"] = _statistics.get("Information Ratio")
        rows[_label]["commissions"] = _statistics.get("Total Commissions")
        rows[_label]["slippage"] = _statistics.get("Total Slippage Costs")
        rows[_label]["financing"] = _statistics.get("Total Financing Costs")
        rows[_label]["risk-free rate"] = _run.get("risk_free_rate")
        rows[_label]["window"] = _run["window"]

    summary = pandas.DataFrame(rows).T
    benchmark_rows = {}
    for _label in (f"golden_cross_50_200{COST_SUFFIX}",):
        if _label not in runs:
            continue

        for _identifier, _statistics in runs[_label]["benchmarks_stats"].items():
            benchmark_rows[f"{_identifier}, as priced beside {_label}"] = {
                name: _statistics.get(key)
                for name, key in STATISTICS.items()
            }

    benchmarks = pandas.DataFrame(benchmark_rows).T
    headline = [
        f"{_name}{COST_SUFFIX}"
        for _name in BOOK_NAMES
        if f"{_name}{COST_SUFFIX}" in summary.index
    ]
    print(summary.loc[headline, list(STATISTICS)].astype(float).round(4).to_string())
    print()
    print(benchmarks.astype(float).round(4).to_string())
    print()
    _cost_columns = [
        "alpha vs the index",
        "information ratio",
        "commissions",
        "slippage",
        "financing",
        "risk-free rate",
        "window",
    ]
    print(summary.loc[headline, _cost_columns].to_string())
    EXPERIMENT_DIRECTORY.joinpath("Backtest").mkdir(exist_ok=True)
    summary.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "summary.csv")
    benchmarks.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "benchmarks.csv")
    return STATISTICS, summary


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Tradeability, from the engine's own orders

    What a person following the book at a broker would do: the orders the engine placed on each
    rebalance date, their size in dollars, and the one-way turnover from the engine's daily weights —
    the weight each name held the day before a rebalance against the day after.
    """)
    return


@app.cell
def _(EXPERIMENT_DIRECTORY, FILL_COLUMN, COST_SUFFIX, cut, numpy, pandas, runs):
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

    tradeability_rows = {
        _label: tradeability(_label)
        for _label in (
            f"golden_cross_50_200{COST_SUFFIX}",
            f"no_cross{COST_SUFFIX}",
        )
        if _label in runs
    }
    tradeability_table = pandas.DataFrame(tradeability_rows).T
    print(tradeability_table.to_string())
    tradeability_table.to_csv(EXPERIMENT_DIRECTORY / "Backtest" / "tradeability.csv")
    return (tradeability_table,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The book in pictures

    The value of US$1 million in the rule, its
    control, the KN US Equity Core and `SPY`, on a log scale; each one's drawdown from its peak; and
    each calendar year's return. Every line is the engine's own daily value, as its batch returned
    it for the run, so nothing here is simulated a second time.
    """)
    return


@app.cell
def _(
    COST_SUFFIX,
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

        for _identifier, _table in answer["benchmark_values"].items():
            _dated = _table.set_index(pandas.to_datetime(_table["date_column"]))
            values[f"{_identifier}_Value"] = _dated["bench_value"].astype(float)

        return values

    def calendar_returns(values: "pandas.Series") -> "pandas.Series":
        """Each calendar year's return, from the last value of the year before, or the first."""
        year_ends = values.groupby(values.index.year).last()
        year_starts = year_ends.shift(1).fillna(values.iloc[0])

        return year_ends / year_starts - 1

    # The rule and its control; a run excluded by name leaves nothing to draw.
    _drawn = all(
        _label in runs
        for _label in (f"golden_cross_50_200{COST_SUFFIX}", f"no_cross{COST_SUFFIX}")
    )

    if _drawn:
        _rule_values = engine_values(f"golden_cross_50_200{COST_SUFFIX}")
        _control_values = engine_values(f"no_cross{COST_SUFFIX}")
        book_values = pandas.DataFrame({
            "golden_cross_50_200": _rule_values["Total_Portfolio_Value"],
            "no_cross": _control_values["Total_Portfolio_Value"],
            "KN US Equity Core": _rule_values["KN_US_Equity_Core_Value"],
            "SPY": _rule_values["SPY_Value"],
        })
        _colours = {
            "golden_cross_50_200": "#e84328",
            "no_cross": "#56534e",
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
        _years = pandas.DataFrame({
            _name: calendar_returns(book_values[_name])
            for _name in ("golden_cross_50_200", "KN US Equity Core")
        })
        _positions = range(len(_years))
        _axes[2].bar(
            [
                _position - 0.2
                for _position in _positions
            ],
            _years["golden_cross_50_200"],
            width=0.4,
            color=_colours["golden_cross_50_200"],
            label="golden_cross_50_200",
        )
        _axes[2].bar(
            [
                _position + 0.2
                for _position in _positions
            ],
            _years["KN US Equity Core"],
            width=0.4,
            color=_colours["KN US Equity Core"],
            label="KN US Equity Core",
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
        _shown = mo.as_html(_figure)
    else:
        book_values = pandas.DataFrame()
        _shown = mo.md(
            "The rule or its control was excluded by name: nothing to draw."
        )

    _shown
    return book_values, matplotlib


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5 · Attribution — KaxaNuk Attribution Analysis

    **In plain words:** which part of the return did you actually earn?

    - **Brinson-Fachler**, the first cut: active return into **allocation** — being overweight the
      right groups — **selection** inside them, and their **interaction**.
    - **A factor model**, the second layer: excess return into **compensated factor tilts** and
      **idiosyncratic** alpha, what was earned on purpose rather than by accident.
    - **Brinson-Fachler again, on the residual**, the third pass: whether the selection survives once
      the factors are taken out.

    **What it settles and what it does not** is in [`../../AGENTS.md`](../../AGENTS.md).

    **The book arrives daily**, as the engine held it, from `Backtest/` — never the weight file,
    which holds only the rebalance dates. **Every weight is held overnight**, so the close of t−1
    earns day t. **The first cut's benchmark is reconciled** against the index's own returns file
    before any figure is read, and section 8 raises unless the two come within a point a year. **The
    attribution window** is bound by the supplied files, usually shorter than the backtest's: record
    both in `FINDINGS_1.md`.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **Brinson–Fachler**, the first cut; **the KN US Equity Factor Model**, the second layer — its
    Experiment 1, momentum skipping the latest month, **unreviewed by its owner and provisional**;
    and **Brinson–Fachler on the residual**, the third pass, on each of the four books at the one
    cost row, over the whole window. The book arrives daily, as the engine held it, both weight
    tables held overnight. The first cut's benchmark is reconciled against the
    Core's own returns file before any figure is read.
    """)
    return


@app.cell
def _(
    ATTRIBUTION_WORKERS,
    EXCLUDED,
    EXPERIMENT_DIRECTORY,
    BOOK_NAMES,
    COST_SUFFIX,
    LAB_REPORT_BOOKS,
    attribution_analysis,
    backtest_engine,
    hand_supplied,
    membership,
    pandas,
    runs,
    time,
    window_days,
):
    _attribution_started = time.perf_counter()
    # The KaxaNuk app imports an attribution workbook only from `Attribution/reports/`.
    (EXPERIMENT_DIRECTORY / "Attribution" / "reports").mkdir(parents=True, exist_ok=True)
    missing = attribution_analysis.report_missing_inputs()
    ATTRIBUTION_READY = len(missing) == 0 and f"golden_cross_50_200{COST_SUFFIX}" in runs

    if not ATTRIBUTION_READY:
        print("step 6 skipped:", "; ".join(missing) or "the rule was excluded by name")
    else:
        market_factor = pandas.read_csv(hand_supplied.factor_path("Market"), usecols=[0])
        factor_dates = pandas.DatetimeIndex(pandas.to_datetime(market_factor.iloc[:, 0]))
        rule_days = pandas.DatetimeIndex(
            runs[f"golden_cross_50_200{COST_SUFFIX}"]["daily_weights"].index
        )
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

    def attribution_task(
        label: str,
        layers: tuple[str, ...],
    ) -> dict:
        """
        One book's inputs for the library: widened to the index, every name priced, no nulls.

        Every book is read over the whole attribution window; a book of `LAB_REPORT_BOOKS` also
        writes the library's own workbook.
        """
        engine_weights = runs[label]["daily_weights"]
        daily_weights = engine_weights.reindex(window).fillna(0.0)
        window_index = index_weights.reindex(window).fillna(0.0)
        book = attribution_analysis.widen_to_benchmark(
            daily_weights,
            window_index,
            backtest_engine.BENCHMARK_IDENTIFIERS,
        ).drop(columns=list(EXCLUDED), errors="ignore")
        benchmark = window_index.reindex(columns=book.columns).fillna(0.0)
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
        # The four books, over the whole window; a book excluded by name is
        # not attributed, and Verify raises on it.
        attributed_labels = [
            f"{_name}{COST_SUFFIX}"
            for _name in BOOK_NAMES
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

    print(f"attribution took {time.perf_counter() - _attribution_started:.1f} seconds")
    return ATTRIBUTION_READY, attributed, bill, lab_reports, window


@app.cell
def _(ATTRIBUTION_READY, COST_SUFFIX, attributed, bill, hand_supplied, window):
    # First cut: Brinson-Fachler, per asset, as the library computes it. Then the reconciliation
    # every reading rests on: the first cut's benchmark against the Core's own returns file.
    brinson_totals = None
    reconciliation_gap = None
    _rule_label = f"golden_cross_50_200{COST_SUFFIX}"

    if ATTRIBUTION_READY and "brinson_totals" in attributed.get(_rule_label, {}):
        rule_answer = attributed[_rule_label]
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
def _(ATTRIBUTION_READY, EXPERIMENT_DIRECTORY, COST_SUFFIX, attributed, pandas):
    # Second layer: the factor model, on the four books this experiment attributes.
    decomposition = pandas.DataFrame()

    if ATTRIBUTION_READY:
        decomposition = pandas.DataFrame({
            _name: _answer["factor_totals"]
            for _name, _answer in attributed.items()
            if "factor_totals" in _answer
        })
        reserved = [
            "f_total_excess_returns",
            "f_total_factor_returns",
            "f_idyo_returns",
        ]
        priced_factors = [
            _name
            for _name in decomposition.index
            if _name not in reserved
        ]
        # A book excluded by name has no column, and is left out of what is shown.
        _shown = [
            _name
            for _name in (
                f"golden_cross_50_200{COST_SUFFIX}",
                f"no_cross{COST_SUFFIX}",
                f"equal_weight{COST_SUFFIX}",
            )
            if _name in decomposition.columns
        ]
        print("factor model on the rule, the control and equal weight, in points:")
        print(decomposition.loc[priced_factors, _shown]
              .round(2).sort_values(_shown[0], ascending=False).to_string())
        print()
        print(decomposition.loc[[_name for _name in reserved if _name in decomposition.index]]
              .round(2).T.to_string())
        decomposition.to_csv(EXPERIMENT_DIRECTORY / "Attribution" / "factor_model.csv")
    return (decomposition,)


@app.cell
def _(ATTRIBUTION_READY, EXPERIMENT_DIRECTORY, attributed, pandas):
    # Third pass: Brinson-Fachler on the residual, on the books attributed in full.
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
    COST_SUFFIX,
    attributed,
    bill,
    hand_supplied,
    pandas,
    window,
):
    # The window's other tables for the four books, as FINDINGS_1.md reads them.

    def _benchmark_annual(daily: "pandas.DataFrame") -> float:
        """The first cut's benchmark, mean daily excess return a year, in points."""
        column = next(
            _column
            for _column in daily.columns
            if "bench" in _column.lower() and "return" in _column.lower()
        )

        return float(daily[column].mean() * 252 * 100)

    _rule_label = f"golden_cross_50_200{COST_SUFFIX}"

    if ATTRIBUTION_READY and _rule_label in attributed:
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

        _excess_index = hand_supplied.read_benchmark_returns() - bill
        _first_cut = _benchmark_annual(attributed[_rule_label]["brinson_daily"])
        _index = float(_excess_index.reindex(window[1:]).mean() * 252 * 100)
        pandas.Series({
            "first_cut_benchmark_points_a_year": _first_cut,
            "core_less_bill_points_a_year": _index,
            "gap_points_a_year": abs(_first_cut - _index),
            "window_start": str(window.min().date()),
            "window_end": str(window.max().date()),
        }).to_csv(_output / "reconciliation.csv", header=False)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Attribution in pictures

    Left, the second layer: the rule's excess return over the risk-free rate,
    split into the market, each style, each KN sector and the idiosyncratic part no factor explains.
    Right, that idiosyncratic part beside its control, equal weight and the uncapped arm; alpha is
    its *expected* value, and the random books that would read it against chance are not priced in
    this version. Below, the first cut against the Core, and the same cut on the residual.
    """)
    return


@app.cell
def _(
    ATTRIBUTION_READY,
    COST_SUFFIX,
    brinson_totals,
    decomposition,
    matplotlib,
    mo,
    residual_table,
):
    mo.stop(
        not ATTRIBUTION_READY or decomposition.empty,
        mo.md("Step 6 was skipped in section 5: there is no attribution to draw."),
    )
    _book = f"golden_cross_50_200{COST_SUFFIX}"
    mo.stop(
        _book not in decomposition.columns,
        mo.md("The rule was excluded by name: there is no attribution of it to draw."),
    )
    _totals = [
        "f_total_excess_returns",
        "f_total_factor_returns",
    ]
    _sources = decomposition[_book].drop(index=_totals, errors="ignore").dropna()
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
    _axes["factors"].set_title(
        f"Excess return {decomposition.loc['f_total_excess_returns', _book]:.1f} points, by source"
    )
    _idiosyncratic = decomposition.loc["f_idyo_returns"]

    for _offset, (_name, _colour) in enumerate((
        (_book, "#e84328"),
        (f"no_cross{COST_SUFFIX}", "#56534e"),
        (f"equal_weight{COST_SUFFIX}", "#121110"),
        (f"no_sector_cap{COST_SUFFIX}", "#a9a59c"),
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
    _axes["books"].set_title("Idiosyncratic return, points: the four books")
    _axes["books"].legend(loc="upper left", fontsize=8)
    _brinson = {}

    if brinson_totals is not None:
        _brinson.update({
            f"first cut: {_name}": float(_value)
            for _name, _value in brinson_totals.items()
        })

    if _book in residual_table.columns:
        _brinson.update({
            f"residual: {_name}": float(_value)
            for _name, _value in residual_table[_book].items()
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


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6 · Counterfactuals — the sweep, and who earned the idiosyncratic share

    The factor model leaves part of the book's excess return unexplained. That is a number, not an
    answer. **Each counterfactual removes exactly one of the book's choices and keeps the rest** —
    the control, the same names equally weighted, random books at the same sizes — and the engine
    prices them all. **The sweep is read as a curve**, each setting against its own control on the
    rule's dates, never as a search for its best cell. Beside every margin over the control: the
    share of months the book beat it, and how much of the two books' weight overlapped, because two
    books holding the same names do not make independent observations.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    Beside the rule's margin over its control: the share of months the book beat it, and how much of
    the two books' weight overlapped, because two books holding the same names do not make
    independent observations. The random books, the sweep and the band's other widths are not
    priced in this version: the replaced versions' are at their tags and in `RESULTS.md`, and
    selection against chance reads "not evidenced".
    """)
    return


@app.cell
def _(
    COST_SUFFIX,
    STATISTICS,
    books,
    numpy,
    pandas,
    runs,
):
    def statistic(label: str, name: str) -> float:
        """One engine figure for one run, or nothing for a run excluded by name."""
        if label not in runs:

            return numpy.nan

        return float(runs[label]["portfolio_stats"][STATISTICS[name]])

    def months_beaten(rule_label: str, control_label: str) -> float:
        """The share of months the rule's value grew more than its control's."""
        if rule_label not in runs or control_label not in runs:

            return numpy.nan

        register = runs[rule_label]["register"]
        value_columns = [
            column
            for column in register.columns
            if "value" in column.lower()
        ]

        if len(value_columns) == 0:

            return numpy.nan

        rule_value = runs[rule_label]["register"][value_columns[0]]
        control_value = runs[control_label]["register"][value_columns[0]]
        rule_value.index = pandas.to_datetime(rule_value.index)
        control_value.index = pandas.to_datetime(control_value.index)
        rule_monthly = rule_value.resample("ME").last().pct_change().dropna()
        control_monthly = control_value.resample("ME").last().pct_change().dropna()

        return float((rule_monthly > control_monthly.reindex(rule_monthly.index)).mean())

    months = months_beaten(
        f"golden_cross_50_200{COST_SUFFIX}",
        f"no_cross{COST_SUFFIX}",
    )
    _rule_book = books["golden_cross_50_200"]
    _control_book = books["no_cross"].reindex_like(_rule_book).fillna(0.0)
    overlap = float(numpy.minimum(_rule_book, _control_book).sum(axis=1).mean())
    print(f"\nshare of months the rule beat its control: {months:.3f}")
    print(f"weight the rule and its control share, mean over rebalance dates: {overlap:.3f}")
    return months, overlap, statistic


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7 · Verdict

    **In words.** A notebook that ends in a number and no sentence gets read as whatever the reader
    hoped. The record is [`FINDINGS_1.md`](FINDINGS_1.md); **this notebook is the method.**

    The cell below reads the gate of `Paper_Trading/BITACORA.md` from the numbers above, row by row,
    at every pricing the blueprint or the owner named. **Soundness first** — no survivorship bias,
    no look-ahead, no overfitting, costs and capacity stated, reproducible — then **performance** —
    beats the benchmarks and its control over the whole window, idiosyncratic alpha in both layers,
    conclusions that survive perturbation. A row that needs an excluded run reads "not evidenced".
    The outcome — graduates, sound and regime-dependent, or not sound — and the sign-off are a
    person's, never this cell's.

    Then the handoff, what each output feeds, and the open items to carry forward. If sections 4 and
    5 reported "not installed", this notebook has produced a book and no result, which is the honest
    outcome and not a failure.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **In words**, in [`FINDINGS_1.md`](FINDINGS_1.md) — **that file is the record, this notebook is
    the method.** The cell below reads the gate's criteria 1 to 4 and the predictions from the
    numbers above, at the one cost row this version prices: 0.75 cents a share and no
    slippage. A criterion that needs a run excluded by name, or a book this version does not
    price — the sub-periods, the random books, the sweep — reads "not evidenced", or fails when a
    limb it does price fails. Criterion 5 is a person's signature, never this cell's.

    ## Handoff

    | Output | Consumed by |
    | --- | --- |
    | `Portfolio/golden_cross_50_200.csv` and the three other books | the backtest engine, and the KaxaNuk app |
    | `Backtest/` — the summary, tradeability, the exits, the gate, the excluded runs | `FINDINGS_1.md` |
    | `Attribution/` — the three passes' tables for the four books, over the window | `FINDINGS_1.md` |
    | `Attribution/reports/*_per_share_0075_attribution_results.xlsx` — the four books | the KaxaNuk Lab's import |

    ## Open items to carry forward

    | # | Item | Why it matters |
    | --- | --- | --- |
    | 1 | **The slippage charged is small**, 0.25 cents a share. | It holds only if every order fills at the official close |
    | 2 | **A name whose prices stop is sold at the close of its last priced day**, with one day of hindsight, often over the counter. | A hand-traded account may not reach that venue |
    | 3 | **The factor model is provisional.** | Its owner's review is pending |
    | 4 | **The cost row is a judgment.** | 0.75 cents a share, chosen after the earlier results were seen |
    | 5 | **What this version does not price.** | The sub-periods, the random books, the shifted entries, the sweep and the band's widths: the replaced versions' figures are at their tags and in `RESULTS.md` |
    """)
    return


@app.cell
def _(
    ATTRIBUTION_READY,
    EXPERIMENT_DIRECTORY,
    COST_SUFFIX,
    STATISTICS,
    attributed,
    decomposition,
    numpy,
    pandas,
    reconciliation_gap,
    residual_table,
    runs,
    statistic,
):
    def judged(passed: bool, figures: list) -> "bool | str":
        """
        A reading, or "not evidenced" when a figure it stands on is not a finite number.

        A run excluded by name leaves its figures empty, and a comparison with an empty figure is
        False, which would read as a failure the run never showed.
        """
        finite = len(figures) > 0 and all(
            figure is not None and bool(numpy.isfinite(float(figure)))
            for figure in figures
        )

        if not finite:

            return "not evidenced"

        return bool(passed)

    def with_unpriced_limb(reading: "bool | str") -> "bool | str":
        """
        A criterion one of whose limbs this version does not price: it fails when a limb it does
        price fails, and otherwise it is not evidenced, never passed.
        """
        if reading is False:

            return False

        return "not evidenced"

    def read_gate(suffix: str, pricing: str) -> dict:
        """The gate's criteria 1 to 4 and the four predictions at the one cost row."""
        rule_label = f"golden_cross_50_200{suffix}"
        control_label = f"no_cross{suffix}"
        equal_label = f"equal_weight{suffix}"
        uncapped_label = f"no_sector_cap{suffix}"
        rule_sharpe = statistic(rule_label, "Sharpe")
        rule_cagr = statistic(rule_label, "CAGR")
        control_sharpe = statistic(control_label, "Sharpe")
        control_cagr = statistic(control_label, "CAGR")
        benchmark_sharpes = (
            {
                identifier: float(statistics[STATISTICS["Sharpe"]])
                for identifier, statistics in runs[rule_label]["benchmarks_stats"].items()
            }
            if rule_label in runs
            else {}
        )
        margins_met = rule_sharpe - control_sharpe >= 0.03 and rule_cagr - control_cagr >= 0.005
        benchmarks_met = all(
            rule_sharpe > sharpe
            for sharpe in benchmark_sharpes.values()
        )
        margin_figures = [
            rule_sharpe,
            rule_cagr,
            control_sharpe,
            control_cagr,
        ]
        # The sub-periods are not priced in this version: criterion 1 and prediction 1 read their
        # whole-window limbs, and fail on them or are not evidenced.
        criterion_1 = with_unpriced_limb(
            judged(
                margins_met and benchmarks_met,
                margin_figures + (list(benchmark_sharpes.values()) or [numpy.nan]),
            )
        )
        # The sweep is not priced in this version, so criterion 3 cannot be read here.
        criterion_3 = "not evidenced"
        criterion_2 = "not evidenced"
        rule_idiosyncratic = numpy.nan

        if ATTRIBUTION_READY and rule_label in decomposition.columns:
            rule_idiosyncratic = float(decomposition.loc["f_idyo_returns", rule_label])
            residual_selection = (
                float(residual_table.loc["selection", rule_label])
                if "selection" in residual_table.index and rule_label in residual_table.columns
                else numpy.nan
            )
            brinson_selection = (
                float(attributed[rule_label]["brinson_totals"].get("selection", numpy.nan))
                if "brinson_totals" in attributed.get(rule_label, {})
                else numpy.nan
            )
            reconciled = reconciliation_gap is not None and reconciliation_gap <= 1.0
            # Any other limb that fails fails the criterion; the random books' limb is not priced in
            # this version, so with every other limb held the criterion is not evidenced, and so it
            # is when a limb's figure is missing.
            criterion_2 = with_unpriced_limb(
                judged(
                    reconciled
                    and brinson_selection > 0
                    and rule_idiosyncratic > 0
                    and residual_selection > 0,
                    [
                        reconciliation_gap,
                        brinson_selection,
                        rule_idiosyncratic,
                        residual_selection,
                    ],
                )
            )

        gate = pandas.DataFrame([
            {
                "pricing": pricing,
                "criterion": "1, beats the benchmarks and its control",
                "passes": criterion_1,
                "evidence": (
                    f"Sharpe {rule_sharpe:.3f} against {benchmark_sharpes} and the control's "
                    f"{control_sharpe:.3f}; CAGR margin {(rule_cagr - control_cagr) * 100:+.2f} "
                    f"points; the sub-periods are not priced in this version"
                ),
            },
            {
                "pricing": pricing,
                "criterion": "2, idiosyncratic alpha in both layers",
                "passes": criterion_2,
                "evidence": (
                    f"reconciliation gap {reconciliation_gap}; idiosyncratic {rule_idiosyncratic:.2f}; "
                    f"the random books are not priced in this version"
                ),
            },
            {
                "pricing": pricing,
                "criterion": "3, survives perturbation",
                "passes": criterion_3,
                "evidence": "the sweep is not priced in this version; the replaced versions' in RESULTS.md",
            },
            {
                "pricing": pricing,
                "criterion": "4, costs and capacity stated",
                "passes": judged(True, [statistic(rule_label, "Sharpe")]),
                "evidence": "the one cost row, tradeability and the participation bound above",
            },
        ])
        rule_drawdown = statistic(rule_label, "max drawdown")
        rule_volatility = statistic(rule_label, "volatility")
        control_drawdown = statistic(control_label, "max drawdown")
        control_volatility = statistic(control_label, "volatility")
        equal_sharpe = statistic(equal_label, "Sharpe")
        uncapped_drawdown = statistic(uncapped_label, "max drawdown")
        uncapped_sharpe = statistic(uncapped_label, "Sharpe")
        uncapped_volatility = statistic(uncapped_label, "volatility")
        predictions = pandas.Series({
            "1, the cross earns its keep": with_unpriced_limb(
                judged(
                    margins_met,
                    margin_figures,
                )
            ),
            "2, a drawdown control": judged(
                rule_drawdown > control_drawdown and rule_volatility < control_volatility,
                [
                    rule_drawdown,
                    control_drawdown,
                    rule_volatility,
                    control_volatility,
                ],
            ),
            "3, traded value does not beat equal weight": judged(
                equal_sharpe >= rule_sharpe - 0.03,
                [
                    equal_sharpe,
                    rule_sharpe,
                ],
            ),
            "4, the sector cap is a risk limit": judged(
                rule_volatility < uncapped_volatility
                and rule_drawdown > uncapped_drawdown
                and abs(rule_sharpe - uncapped_sharpe) <= 0.03,
                [
                    rule_volatility,
                    uncapped_volatility,
                    rule_drawdown,
                    uncapped_drawdown,
                    rule_sharpe,
                    uncapped_sharpe,
                ],
            ),
        }, name=pricing, dtype=object)

        return {
            "gate": gate,
            "predictions": predictions,
        }

    gate_reading = read_gate(COST_SUFFIX, "0.75 cents a share, slippage in it")
    print(gate_reading["gate"].to_string(index=False))
    print(gate_reading["predictions"].to_string())
    gate_reading["gate"].to_csv(
        EXPERIMENT_DIRECTORY / "Backtest" / "gate.csv",
        index=False,
    )
    return (gate_reading,)


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 8 · Verify

    **Assertions that raise when this experiment's output is wrong.** Section 2.1 prints its
    invariants; this section raises on them, and on what the notebook wrote, so a run that reaches
    the last cell is one whose book and numbers hold. At the least:

    - every invariant of section 2.1 holds, and the window and the exclusions are the blueprint's;
    - **no date of the sealed period is read** unless this setup opens it, as the blueprint does: the
      window file is read again here, so a sealed period written after the setup ran still counts;
    - **no name a blocking row of `Universe/Data_Issues.csv` lists is held by any book** — the rule,
      the control or any arm;
    - every weight file, read back, has one column per rebalance date, none summing to more than one
      and no weight negative;
    - **every engine run is read whole or excluded by name, with its reason**: counted against the
      trading days of its own window — never against a fixed floor, which a run that stopped years
      early can clear — it is read, or it is excluded and written to `Backtest/excluded_runs.csv`.
      This raises only if a run is neither read nor excluded, or if a book the verdict stands on —
      the rule, its control, the arms the blueprint names — is excluded. Skipped, as section 4 is,
      when the engine is not installed;
    - **the first cut's benchmark is the index**: its return, the mean day times 252, within a point
      a year of the index's own returns file over the same days. Wider, and the weights were paired
      with a return they already held, members went unpriced or the book was not widened, and no
      attribution figure stands until it closes;
    - the attribution window lies inside the backtest's, and every arm has an idiosyncratic figure.
      Both are skipped, as section 5 is, when attribution did not run.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **Assertions that raise when this experiment's output is wrong**: every invariant of section
    2.1; the window and the exclusions the blueprint's; every weight file read back with one column
    per rebalance date, none over one, none negative; the four books written to `Portfolio/`; **no
    name a blocking register row lists held by any book**; every engine run read whole or excluded
    by name, **and each of the four books valued whole over the window at the one cost row** —
    a book the engine stopped is excluded by name, and this section raises on it; every exit a book
    sold, on a monthly date or a sale date, written with its reason; and, when attribution ran, its
    window inside the backtest's, each of the four books attributed, both layers compounding the
    same return, every arm with an idiosyncratic figure, and **the first cut's benchmark within a
    point a year of the Core's own returns file**.
    """)
    return


@app.cell
def _(
    OPEN_SEALED_PERIOD,
    securities_panel,
    ATTRIBUTION_READY,
    BOOK_NAMES,
    EXCLUDED,
    EXPERIMENT_DIRECTORY,
    COST_SUFFIX,
    MARK_COLUMN,
    REBALANCE_DATES,
    WINDOW_START,
    all_runs,
    attributed,
    books,
    decomposition,
    excluded_runs,
    exits_table,
    file_names,
    invariants,
    pandas,
    reconciliation_gap,
    runs,
    summary,
    tasks,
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

    _weight_file = pandas.read_csv(
        EXPERIMENT_DIRECTORY / "Portfolio" / f"{file_names['golden_cross_50_200']}.csv",
        index_col=0,
    )
    verifications["the weight file has one column per rebalance date, sale dates included"] = (
        _weight_file.shape[1] == len(books["golden_cross_50_200"].index)
    )
    verifications["every monthly date is in the rule's weight file"] = bool(
        REBALANCE_DATES.isin(books["golden_cross_50_200"].index).all()
    )
    verifications["no weight-file column sums to more than one"] = bool(
        (_weight_file.sum(axis=0) <= 1.0 + 1e-6).all()
    )
    verifications["no weight in the file is negative"] = bool((_weight_file >= 0).all().all())

    for _label in BOOK_NAMES:
        verifications[f"{_label}: written to Portfolio/"] = (
            EXPERIMENT_DIRECTORY / "Portfolio" / f"{file_names[_label]}.csv"
        ).is_file()

    # Every run is read whole or excluded by name with its reason; the books the verdict stands on
    # are never among the excluded.
    verifications["every run is read or excluded by name, with its reason"] = (
        set(runs) | set(excluded_runs) == set(all_runs)
        and all(len(_reason) > 0 for _reason in excluded_runs.values())
    )
    _written = pandas.read_csv(EXPERIMENT_DIRECTORY / "Backtest" / "excluded_runs.csv", index_col=0)
    verifications["the excluded runs are written to Backtest/excluded_runs.csv"] = (
        set(_written.index) == set(excluded_runs)
    )

    # The four books: each one the engine stopped is excluded by name, with
    # its reason, and raises here.
    for _label in BOOK_NAMES:
        _priced_label = f"{_label}{COST_SUFFIX}"
        verifications[
            f"{_priced_label}: valued whole, never excluded -- "
            f"{excluded_runs.get(_priced_label, 'read')}"
        ] = _priced_label in runs

    # The exits: written, one row for each name a book sold on its last priced day, each
    # with its reason.
    _exits_written = pandas.read_csv(EXPERIMENT_DIRECTORY / "Backtest" / "exits.csv")
    verifications["the exits are written to Backtest/exits.csv, each with its reason"] = (
        len(_exits_written) == len(exits_table)
        and bool(_exits_written["reason"].notna().all())
        and set(_exits_written["book"]) <= set(BOOK_NAMES)
    )
    verifications["every exit is inside the window"] = bool(
        (pandas.to_datetime(_exits_written["last_day"]) >= window_days.min()).all()
        and (pandas.to_datetime(_exits_written["last_day"]) <= window_days.max()).all()
    )

    # The cash a fund would hold: the rule's daily cash, as the engine held it. Reported, not raised.
    for _label in (f"golden_cross_50_200{COST_SUFFIX}",):
        if _label not in runs:
            continue

        _cash = runs[_label]["daily_weights"]["CASH_RESERVE"].astype(float)
        _cash.index = pandas.to_datetime(_cash.index)
        print(
            f"{_label}: daily cash mean {_cash.mean():.4f}, median {_cash.median():.4f}, "
            f"99th percentile {_cash.quantile(0.99):.4f}, largest {_cash.max():.4f} on "
            f"{_cash.idxmax().date()}; days above 3%: {int((_cash > 0.03).sum())}, above 5%: "
            f"{int((_cash > 0.05).sum())}"
        )

    if ATTRIBUTION_READY:
        verifications["the attribution window lies inside the backtest's"] = bool(
            window.min() >= window_days.min() and window.max() <= window_days.max()
        )
        # Every layer starts on the engine's first return day, the day after the lead row, and the
        # two layers compound the same book over the same days (JOURNAL_1, 2026-12-01).
        # Only the books attributed: a book excluded by name already raises above.
        for _label in BOOK_NAMES:
            # A book excluded by name already raises above; every book read is attributed.
            if f"{_label}{COST_SUFFIX}" not in runs:
                continue

            verifications[f"{_label}: attributed"] = (
                f"{_label}{COST_SUFFIX}" in attributed
            )

            if f"{_label}{COST_SUFFIX}" not in attributed:
                continue

            _answer = attributed[f"{_label}{COST_SUFFIX}"]
            verifications[f"{_label}: Brinson-Fachler starts on the engine's first return day"] = (
                _answer["brinson_daily"].index[0] == window[1]
            )
            verifications[f"{_label}: both layers compound the same return"] = bool(
                abs(
                    float(_answer["brinson_totals"]["portfolio_returns"])
                    - float(_answer["factor_totals"]["f_total_excess_returns"])
                ) < 0.01
            )
        verifications["every attributed arm has an idiosyncratic figure"] = bool(
            "f_idyo_returns" in decomposition.index
            and decomposition.loc["f_idyo_returns"].notna().all()
        )
        verifications["the first cut's benchmark reconciles within a point a year"] = (
            reconciliation_gap is not None and reconciliation_gap <= 1.0
        )

    verifications["every run fills at the adjusted close and pays a commission a share, no slippage"] = all(
        _task.get("execution_price_column") == MARK_COLUMN
        and _task.get("commission_price_column") == "m_close"
        and _task.get("commission_model") == "per_share"
        and _task.get("commission_dollars_per_share") == 0.0075
        and _task.get("slippage_basis_points") == 0.0
        for _task in tasks
    )
    verifications["the engine charged a commission and no slippage to every run"] = bool(
        (summary["commissions"].astype(float) > 0).all()
        and (summary["slippage"].astype(float).fillna(0.0) == 0).all()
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


# --- example: end ---


if __name__ == "__main__":
    app.run()
