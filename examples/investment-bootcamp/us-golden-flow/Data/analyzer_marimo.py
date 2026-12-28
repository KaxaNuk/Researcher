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
    # Data — analyzer

    **Block 3 of 3 in the Data stage, step 3 of 8.** The other two blocks *produce* data; this notebook
    is where it is *understood*, and where a feature either earns a backtest or is dropped before
    anybody spends a week on it.

    **In plain words:** build features and test whether they carry signal, before you model anything.

    **It produces** the charts and the information-coefficient table in `Data/Analyzer/`.

    **It prevents** a book built on a feature that never predicted anything.

    > **Runs after `Data/refinery.py`, and before any experiment** — the predictions an experiment's
    > blueprint makes are supposed to come from here.

    ```
    Data/curator.py    + Data/Curator/custom_calculations.py    ->  Curator/Time_Series/   m_* + c_*
    Data/refinery.py   + Data/Refinery/custom_calculations.py   ->  Refinery/Time_Series/  + r_*
    Data/analyzer_marimo.py                                     ->  Analyzer/  charts + the IC table
    ```

    `Universe/universe_marimo.py` profiles the *catalogue* — what exists, what is missing, when each
    security becomes usable. This notebook looks at the **content**: what the data says, and whether
    the signal built on it carries anything.

    **A marimo notebook, run as a script:** `uv run python Data/analyzer_marimo.py`, or cell by cell
    with `uv run marimo edit Data/analyzer_marimo.py`. Its outputs are never saved in the file.

    **In the template this notebook holds no code:** each section below says what is expected in it.
    Write the cells.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    > **Experiment 1 reads the Curator alone** (the owner's decision of 2026-11-16), so sections 1
    > to 5.1 do too: every column they screen is a `c_*` column of `Data/Curator/Time_Series/`, the
    > files as downloaded. **Sections 5.2 to 5.6 read the Refinery's `r_*`
    > columns** for Experiment 2 — the golden cross and the Experiment 2 signal — so
    > `Data/refinery.py` runs before this notebook.
    >
    > **What is left here serves the final strategy**, Experiment 2's iteration 22: the golden
    > cross and the Experiment 2 signal — the cross held while the year's peak is 63 days old or
    > younger. The screens of the signals earlier iterations tried and dropped are at their
    > iterations' tags.

    **What this notebook screens is US-Golden-Flow's own**: the golden cross, as the 1/0 state the
    rule reads, beside the sweep's two neighbours; the Experiment 2 signal, the exit on the peak the
    final rule adds to it; and the traded-value rank the book is ranked and sized by.
    Nothing here comes from another strategy's later experiments.
    """)
    return


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 0 · Setup

    Read the refined panel, and name **the columns this notebook reads, once, in this cell** — the
    eligibility column, the features it eats, the cross-sectional candidates to screen. Everything
    below re-runs unchanged when they change. Read the window the universe notebook fixed from the
    file it wrote, never retyped, and stop the day before its sealed period, `sealed_from`: the
    analyzer screens the development period only, so a feature it keeps has not seen the dates that
    will confirm it.

    | Column family | Built by | Scope |
    | --- | --- | --- |
    | `m_*` | the provider, via the Curator | raw market data |
    | `c_*` | `Curator/custom_calculations.py` | **per security** — its own history, computed at the download |
    | `r_*` | `Refinery/custom_calculations.py` | **cross-sectional**; or added once the data is downloaded, or swept |
    | `current_*` | joined from the security master | today's classification, **not point-in-time** |

    **A new feature on the data already downloaded is an `r_*` column**, added to
    `Data/Refinery/custom_calculations.py` and read here once the refinery has run: never a widening
    of the Curator's columns and a second download.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    Read the curated panel, and name **the columns this notebook reads, once, in this cell** — the
    membership column, the features it screens, the price every return reads. Everything below
    re-runs unchanged when they change.

    | Column family | Built by | Scope |
    | --- | --- | --- |
    | `m_*` | the provider, via the Curator | raw market data |
    | `c_*` | `Curator/custom_calculations.py`, and `Data/curator.py`'s completion pass | **per security** — one security's own history, plus the Core's weight that day |
    | `r_*` | `Refinery/custom_calculations.py`, run by `Data/refinery.py` | **across the cross-section** — read from section 5.2 on, in the section that uses it |
    """)
    return


@app.cell
def _():
    import itertools
    import os
    import pathlib
    import sys

    import numpy
    import pandas

    NOTEBOOK_DIRECTORY = pathlib.Path.cwd()
    REPOSITORY_ROOT = (
        NOTEBOOK_DIRECTORY
        if (NOTEBOOK_DIRECTORY / "Experiments").is_dir()
        else NOTEBOOK_DIRECTORY.parent
    )
    os.chdir(REPOSITORY_ROOT)
    sys.path.insert(0, str(REPOSITORY_ROOT / "Experiments"))
    sys.path.insert(0, str(REPOSITORY_ROOT / "Data"))

    import securities_panel  # noqa: E402 - the path above has to exist first
    import signal_universe  # noqa: E402 - the path above has to exist first

    # The columns this notebook reads, named once. Everything below re-runs unchanged when they change.
    SIGNAL_COLUMN = "c_golden_cross_50_200"
    FAST_SIGNAL_COLUMN = "c_golden_cross_20_100"
    SLOW_SIGNAL_COLUMN = "c_golden_cross_100_300"
    ELIGIBLE_COLUMN = "c_eligible_golden_cross_50_200"
    MEMBERSHIP_COLUMN = "c_index_weight"
    TRADED_VALUE_COLUMN = "c_traded_value_sma_63d"
    CURATOR_TRADED_VALUE_COLUMN = "c_traded_value"
    PRICE_COLUMN = "c_close_dividend_and_split_adjusted"
    # The traded-value rank is cross-sectional, so it is taken here, per date, over the members:
    # the Curator writes each security's own history and knows nothing of the others.
    LIQUIDITY_NAME = "traded-value rank, per-date percentile of c_traded_value_sma_63d"
    # The rule ranks the golden-cross members by traded value and holds a few dozen, so the pool it
    # actually chooses from is the most traded members, not the whole index.
    POOL_SIZE = 50
    HORIZONS_IN_DAYS = (21, 63, 252)
    ANALYZER_DIRECTORY = pathlib.Path("Data/Analyzer")
    # The window the universe notebook fixed, read from what it wrote, and read in the three
    # sub-periods the earlier blueprints judged the book on: a signal that pays in one regime only is read as
    # such. ANALYSIS_END is the last date of the Core and of the factor model, nothing later exists,
    # or the day before the sealed period, which the analyzer never opens; US-Golden-Flow keeps none.
    window = pandas.read_csv("Universe/Window.csv")
    WINDOW_START = pandas.Timestamp(window["window_start"].iloc[0])
    ANALYSIS_END = securities_panel.last_readable_day(
        pandas.Timestamp(window["window_end"].iloc[0]),
        False,
    )
    PERIODS = (
        ("1999 to 2008", WINDOW_START, pandas.Timestamp("2008-12-31")),
        ("2009 to 2017", pandas.Timestamp("2009-01-01"), pandas.Timestamp("2017-12-31")),
        ("2018 to 2026", pandas.Timestamp("2018-01-01"), ANALYSIS_END),
        ("the window", WINDOW_START, ANALYSIS_END),
    )

    matrices = securities_panel.load_matrices((
        SIGNAL_COLUMN,
        FAST_SIGNAL_COLUMN,
        SLOW_SIGNAL_COLUMN,
        ELIGIBLE_COLUMN,
        MEMBERSHIP_COLUMN,
        TRADED_VALUE_COLUMN,
        CURATOR_TRADED_VALUE_COLUMN,
        PRICE_COLUMN,
    ))
    cut = {
        name: matrix.loc[:ANALYSIS_END]
        for name, matrix in matrices.items()
    }
    signal = cut[SIGNAL_COLUMN]
    fast_signal = cut[FAST_SIGNAL_COLUMN]
    slow_signal = cut[SLOW_SIGNAL_COLUMN]
    eligible = cut[ELIGIBLE_COLUMN]
    member = cut[MEMBERSHIP_COLUMN].fillna(0.0) > 0
    traded_value = cut[TRADED_VALUE_COLUMN]
    price = cut[PRICE_COLUMN]
    liquidity = traded_value.where(member).rank(axis=1, pct=True)
    print(f"panel: {price.shape[0]} dates x {price.shape[1]} securities")
    print(f"from {price.index.min().date()} to {price.index.max().date()}")
    print(f"members per date in the window: {int(member.loc[WINDOW_START:].sum(axis=1).min())} "
          f"to {int(member.loc[WINDOW_START:].sum(axis=1).max())}")
    return (
        ANALYSIS_END,
        ANALYZER_DIRECTORY,
        CURATOR_TRADED_VALUE_COLUMN,
        FAST_SIGNAL_COLUMN,
        HORIZONS_IN_DAYS,
        LIQUIDITY_NAME,
        PERIODS,
        POOL_SIZE,
        SIGNAL_COLUMN,
        SLOW_SIGNAL_COLUMN,
        WINDOW_START,
        cut,
        eligible,
        fast_signal,
        itertools,
        liquidity,
        member,
        numpy,
        pandas,
        price,
        securities_panel,
        signal,
        signal_universe,
        slow_signal,
        traded_value,
    )


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 · What each stage contributed

    The refined file is the Curator file plus columns, on its rows inside the span the seed gives the
    security, or all of them where it gives none. Confirming that here is what lets every section
    below read one folder and forget the Curator exists.

    Then **coverage**, per column. A column at 60% coverage is not quietly averaged over the 60%: say
    so, and decide whether the gap is a warm-up, a late listing or a broken input.

    Where the Curator rebuilt a provider's adjustment, measure here what the provider's prices are and
    what the rebuild changed, before any experiment: how coarse the provider's rounding is, where the
    rebuild departs from the provider's own series, and what the fill price keeps of the rounding.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    The panel is the Curator's files, each cut to its listing's dates in the seed. **Coverage**, per
    column, over the members only: a column at 60% coverage is not quietly averaged over the 60%.
    The cross's gap among members is the 200-day warm-up of a name that listed late, not a broken
    input.
    """)
    return


@app.cell
def _(cut, member, pandas, signal):
    # Coverage per column, over the members only, so nothing below is averaged over non-members.
    _member_cells = int(member.sum().sum())
    coverage = pandas.DataFrame({
        "populated": {
            name: int(matrix.where(member).notna().sum().sum())
            for name, matrix in cut.items()
        },
    })
    coverage["member_cells"] = _member_cells
    coverage["share"] = (coverage["populated"] / coverage["member_cells"]).round(3)
    print(coverage)

    signal_by_year = (
        signal.where(member).notna().sum(axis=1) / member.sum(axis=1)
    ).groupby(signal.index.year).mean().round(3)
    print("share of members with a usable cross, by year:")
    print(signal_by_year.loc[1999:].to_string())
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1.1 · Sharadar's prices — what they are, and what the Curator rebuilt

    Three facts about the provider decide how far a backtest on it can be trusted, and each is
    measured here rather than assumed. Every figure is weighted by the KN US Equity Core's own
    weight on the day, so it says how much of the index a fault touched, not how many files.

    1. **Sharadar rounds every price to three decimals, its adjusted ones included.** Only the
       unadjusted close is exact, so the Curator rebuilds the split factor and the total-return
       close from it and Sharadar's dividends and splits, and `Data/curator.py` adds the spin-offs
       from Sharadar's actions file — into `c_close_dividend_and_split_adjusted`, which every
       signal, return and mark here reads. The table gives, by year, the share of the Core whose
       adjusted price was under a dollar, and the largest daily gap between the rebuilt return and
       Sharadar's there.
    2. **The rebuild is checked against Sharadar file by file**, wherever Sharadar's own decimals
       are fine enough: `Data/Curator/adjustment_checks.csv`.
    3. **The open keeps Sharadar's rounding**: half a rounding step over the split-adjusted open,
       weighted by the Core, bounds that error by year. It falls either way: noise, not a bias.
    """)
    return


@app.cell
def _(ANALYSIS_END, member, pandas, securities_panel):
    _matrices = securities_panel.load_matrices((
        "m_close_dividend_and_split_adjusted",
        "c_close_dividend_and_split_adjusted",
        "m_open_split_adjusted",
        "c_index_weight",
    ))
    _cut = {
        _name: _matrix.loc[:ANALYSIS_END]
        for _name, _matrix in _matrices.items()
    }
    _weight = _cut["c_index_weight"].fillna(0.0).where(member, 0.0)
    _provider = _cut["m_close_dividend_and_split_adjusted"]
    _rebuilt = _cut["c_close_dividend_and_split_adjusted"]
    _open = _cut["m_open_split_adjusted"]
    _under_a_dollar = (_provider < 1.0).astype(float)
    _return_gap = ((_rebuilt / _rebuilt.shift(1)) - (_provider / _provider.shift(1))).abs()
    _open_rounding = 0.0005 / _open.where(_open > 0)
    _total_weight = _weight.sum(axis=1)
    precision_by_year = pandas.DataFrame({
        "share of the Core under a dollar, adjusted": (
            (_under_a_dollar * _weight).sum(axis=1) / _total_weight
        ),
        "largest daily return gap, rebuilt against Sharadar": (
            _return_gap.where(_weight > 0).max(axis=1)
        ),
        "open rounding, Core-weighted, basis points": (
            (_open_rounding * _weight).sum(axis=1) / _total_weight * 10_000
        ),
    }).groupby(_total_weight.index.year).agg({
        "share of the Core under a dollar, adjusted": "mean",
        "largest daily return gap, rebuilt against Sharadar": "max",
        "open rounding, Core-weighted, basis points": "mean",
    })
    checks = pandas.read_csv("Data/Curator/adjustment_checks.csv")
    _disagreeing = checks[checks["days_disagreeing"] > 0]
    print("Sharadar's precision and the rebuild, by year:")
    print(precision_by_year.round(4).to_string())
    print(f"\nfiles checked: {len(checks)}; with a day whose rebuilt return differs from "
          f"Sharadar's by more than 0.5% where both are precise: {len(_disagreeing)} "
          f"({', '.join(_disagreeing['identifier'])})")
    print(f"split-adjusted closes still off Sharadar's: "
          f"{int((checks['split_days_disagreeing'] > 0).sum())}")
    return checks, precision_by_year


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 · What diversification is actually available

    A strategy that chooses between securities is a bet that they do not all move together. Whether
    that is true is measurable, and it decides how much the strategy can possibly add: **if everything
    is one trade, choosing between them is theatre.**

    Buy-and-hold return, volatility and worst day per security; the correlation matrix; the mean
    off-diagonal correlation and the extreme pairs.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    Buy-and-hold return, volatility and worst day per security; the mean off-diagonal correlation.
    """)
    return


@app.cell
def _(ANALYZER_DIRECTORY, WINDOW_START, member, numpy, pandas, price):
    # Over the window, on the members. fill_method=None: a gap must stay a gap.
    daily_returns = price.loc[WINDOW_START:].pct_change(fill_method=None)
    ever_member = member.loc[WINDOW_START:].any(axis=0)
    survivors = daily_returns.columns[ever_member & (daily_returns.notna().sum() > 500)]
    sample = daily_returns[survivors]
    correlations = sample.corr()
    off_diagonal = ~numpy.eye(len(correlations), dtype=bool)
    mean_correlation = float(numpy.nanmean(correlations.to_numpy()[off_diagonal]))
    print(f"members with more than 500 daily observations in the window: {len(survivors)}")
    print(f"mean pairwise correlation: {mean_correlation:.3f}")

    per_security = pandas.DataFrame({
        "annualised_return": sample.mean() * 252,
        "annualised_volatility": sample.std() * (252 ** 0.5),
        "worst_day": sample.min(),
    })
    diversification = per_security.describe()
    diversification.loc["mean_pairwise_correlation"] = mean_correlation
    ANALYZER_DIRECTORY.mkdir(parents=True, exist_ok=True)
    diversification.to_csv(ANALYZER_DIRECTORY / "diversification.csv")
    print(diversification.round(3))
    return (mean_correlation,)


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 · Are the cross-sectional columns what they claim to be?

    The Refinery asserts one property that would be silent if broken: **every rank is a percentile
    taken inside a single date.** A rank computed over the pooled sample would drift as the universe's
    composition changed, and nothing would raise an error.

    Check it as an identity, not as a rule of thumb. A per-date percentile over *n* untied values has
    mean exactly `(n + 1) / (2n)` — 0.542 on twelve securities, 0.5006 on eight hundred. Testing
    against 0.5 looks like a small failure on every date of a narrow universe and passes on a wide one,
    which is the worst possible failure mode.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **The traded-value rank is a percentile taken inside a single date**, over the members. Checked as
    an identity: a per-date percentile over *n* untied values has mean exactly `(n + 1) / (2n)`.
    Testing against 0.5 looks like a small failure on every date of a narrow universe and passes on a
    wide one.

    **The rule's 63-day traded value is the 63-day average of the Curator's daily traded value**, each
    security over its own rows, and **the eligible flag is membership and the cross at the prior
    close**, on every member-date.
    """)
    return


@app.cell
def _(CURATOR_TRADED_VALUE_COLUMN, cut, eligible, liquidity, member, signal, traded_value):
    off_members = int(liquidity.where(~member).notna().sum().sum())
    observed_mean = liquidity.mean(axis=1)
    count_per_date = liquidity.notna().sum(axis=1)
    expected_mean = (count_per_date + 1) / (2 * count_per_date)
    difference = (observed_mean - expected_mean).abs()
    tested = difference[count_per_date > 0]
    largest_rank_deviation = float(tested.max())
    print(f"ranks found on non-members: {off_members}")
    print(f"dates tested: {len(tested)}")
    print(f"largest deviation from the identity: {largest_rank_deviation:.6f}")

    curator_traded_value = cut[CURATOR_TRADED_VALUE_COLUMN].rolling(63, min_periods=63).mean()
    both = traded_value.notna() & curator_traded_value.notna()
    relative_gap = (
        (traded_value - curator_traded_value).abs() / curator_traded_value.abs().clip(lower=1.0)
    ).where(both)
    largest_traded_value_gap = float(relative_gap.max().max())
    print(f"largest relative gap between the two 63-day traded values: {largest_traded_value_gap:.2e}")

    expected_eligible = (member.shift(1, fill_value=False) & (signal.shift(1) == 1)).astype(float)
    compared = member & eligible.notna()
    eligible_disagreements = int((eligible.where(compared) != expected_eligible.where(compared)).where(compared, False).sum().sum())
    print(f"member-dates compared: {int(compared.sum().sum())}; "
          f"eligible flag disagreeing with membership and the cross at the prior close: "
          f"{eligible_disagreements}")
    return (
        eligible_disagreements,
        largest_rank_deviation,
        largest_traded_value_gap,
        off_members,
    )


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4 · Information coefficient — which features predict returns

    **The section that decides things.** For each feature and horizon, the information coefficient is
    the cross-sectional rank correlation between the feature on date *t* and the forward return from
    *t* to *t+h*, computed **per date** and then averaged. Per date is what keeps it causal: the
    correlation only ever compares securities observable at the same moment.

    - **IC** — the mean daily correlation. The sign matters as much as the size: a negative IC means
      the feature works *inverted*.
    - **IR** = IC / IC standard deviation — the consistency of the edge, which is what survives into a
      portfolio.
    - **The share of dates with the expected sign**, beside the IR, and the overlap stated. A forward
      window of *h* days, measured every day, shares *h − 1* days with the next, so the dates are not
      independent observations and an IR counted over them overstates the evidence.

    Compute it over the whole panel and, separately, over the **eligible pool** the strategy actually
    selects from. The second is the one that matters: a feature can behave differently inside an
    already-filtered group.

    > **The IC table is a screening tool, not evidence.** An information ratio scales with the square
    > root of the number of independent bets, so on a narrow universe read these as directional. **A
    > feature that fails here does not get a book built on it**; one that passes has earned a backtest,
    > not a belief.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **The section that decides things.** For each feature and horizon, the information coefficient is
    the cross-sectional rank correlation between the feature on date *t* and the forward return from
    *t* to *t+h*, computed **per date** and then averaged.

    - **IC** — the mean daily correlation. A negative IC means the feature works *inverted*.
    - **IR** = IC / IC standard deviation — the consistency of the edge.
    - **The share of dates with the expected sign**, positive for every feature here, and the overlap
      stated: a forward window of *h* days, measured every day, shares *h − 1* days with the next, so
      the dates are not independent observations and an IR counted over them overstates the evidence.

    The panel is **the index's members on each date**, the pool **the fifty most traded of them** —
    Experiment 1 holds a median of 43 names, the final rule 40 — and both are read in three
    sub-periods and over the window. The crosses are 1/0 states, so many dates tie: a rank
    correlation over a binary feature is a scaled difference of mean ranks, read as directional.

    > **The IC table is a screening tool, not evidence.** A feature that fails here does not get a
    > book built on it; one that passes has earned a backtest, not a belief.
    """)
    return


@app.cell
def _(
    ANALYZER_DIRECTORY,
    FAST_SIGNAL_COLUMN,
    HORIZONS_IN_DAYS,
    LIQUIDITY_NAME,
    PERIODS,
    POOL_SIZE,
    SIGNAL_COLUMN,
    SLOW_SIGNAL_COLUMN,
    fast_signal,
    itertools,
    liquidity,
    member,
    pandas,
    price,
    signal,
    slow_signal,
    traded_value,
):
    traded_order = traded_value.where(member).rank(axis=1, ascending=False, method="first")
    pool = traded_order <= POOL_SIZE
    FEATURES = (
        (SIGNAL_COLUMN, signal),
        (FAST_SIGNAL_COLUMN, fast_signal),
        (SLOW_SIGNAL_COLUMN, slow_signal),
        (LIQUIDITY_NAME, liquidity),
    )
    POOLS = (
        ("members", member),
        ("fifty most traded members", pool),
    )
    _rows = []

    for _horizon in HORIZONS_IN_DAYS:
        _forward_return = price.shift(-_horizon) / price - 1

        for (_feature_name, _feature_matrix), (_pool_name, _mask) in itertools.product(FEATURES, POOLS):
            _daily_correlation = _feature_matrix.where(_mask).corrwith(
                _forward_return.where(_mask),
                axis=1,
                method="spearman",
            ).dropna()

            for _period_name, _period_start, _period_end in PERIODS:
                _in_period = _daily_correlation.loc[_period_start:_period_end]
                _coefficient = _in_period.mean()
                _rows.append({
                    "feature": _feature_name,
                    "pool": _pool_name,
                    "period": _period_name,
                    "horizon_days": _horizon,
                    "overlap_days": _horizon - 1,
                    "information_coefficient": round(_coefficient, 4),
                    "information_ratio": round(_coefficient / _in_period.std(), 3),
                    "share_expected_sign": round((_in_period > 0).mean(), 3),
                    "dates": len(_in_period),
                })

    information_table = pandas.DataFrame(_rows)
    information_table.to_csv(ANALYZER_DIRECTORY / "information_coefficient.csv", index=False)
    print(information_table.to_string(index=False))
    return FEATURES, POOLS, information_table, pool


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5 · The two questions any signal owes an answer to

    Sections 0 to 4 are what any strategy needs. What belongs beside them depends on your signal, and
    two are worth writing whatever it is.

    **Does the signal separate anything?** Split forward return *and* forward volatility by the
    signal's state. A signal can be worth trading on the second alone; it would not be the first.

    **If the signal is fitted, what is look-ahead worth?** Read the same model causally and smoothed
    and report the gap. It is the cheapest audit in the process and routinely the largest number in it:
    the two series agree on most days and differ exactly at the turning points, which is where the
    money is.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **Does the signal separate anything?** Forward return *and* forward volatility over 21 days, split
    by the cross's state, inside the pool, over the window. A signal can be worth trading on the second
    alone.

    **If the signal is fitted, what is look-ahead worth?** The cross is arithmetic on past prices,
    not a fitted model, so there is no smoothed reading to compare a causal one against.

    Beside them, a property of the signal and the market, never of a book: how concentrated traded
    value is among the golden-cross members — the largest member's share, and how many hold at least
    one percent of it.
    """)
    return


@app.cell
def _(ANALYZER_DIRECTORY, WINDOW_START, member, pandas, pool, price, signal, traded_value):
    _horizon = 21
    _forward_return = price.shift(-_horizon) / price - 1
    _daily = price.pct_change(fill_method=None)
    _forward_volatility = _daily.rolling(_horizon).std().shift(-_horizon) * 252 ** 0.5
    _in_window = pandas.DataFrame(
        False,
        index=pool.index,
        columns=pool.columns,
    )
    _in_window.loc[WINDOW_START:, :] = True
    _window_pool = pool & _in_window
    _uptrend = (signal == 1) & _window_pool
    _downtrend = (signal == 0) & _window_pool
    separation = pandas.DataFrame({
        "forward_return_21d": {
            "50-day above 200-day": _forward_return.where(_uptrend).stack().mean(),
            "50-day below 200-day": _forward_return.where(_downtrend).stack().mean(),
        },
        "forward_volatility_21d": {
            "50-day above 200-day": _forward_volatility.where(_uptrend).stack().mean(),
            "50-day below 200-day": _forward_volatility.where(_downtrend).stack().mean(),
        },
        "observations": {
            "50-day above 200-day": int(_uptrend.sum().sum()),
            "50-day below 200-day": int(_downtrend.sum().sum()),
        },
    })
    separation.to_csv(ANALYZER_DIRECTORY / "separation.csv")
    print(separation.round(4))

    _cross_value = traded_value.where(member & (signal == 1))
    _cross_share = _cross_value.div(_cross_value.sum(axis=1), axis=0)
    _concentration = pandas.DataFrame({
        "eligible_members": _cross_value.notna().sum(axis=1),
        "largest_share": _cross_share.max(axis=1),
        "members_at_one_percent_or_more": (_cross_share >= 0.01).sum(axis=1),
    }).loc[WINDOW_START:]
    concentration_by_year = _concentration.groupby(_concentration.index.year).median().round(3)
    concentration_by_year.to_csv(ANALYZER_DIRECTORY / "concentration.csv")
    print(concentration_by_year.to_string())
    print("signal is unfitted: causal and smoothed readings are the same series")
    return concentration_by_year, separation


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.1 · Buy and hold against the cross, stock by stock

    **The signal read the way a person first asks about it: on how many stocks would holding only
    while the cross is on have beaten simply holding?** Asked for the Investment Bootcamp, before any
    book and with no bearing on the experiment's verdict.

    For each security, on the days it was a member of the KN US Equity Core at the prior close and
    its `c_golden_cross_50_200` existed at that close, two paths over the same days:

    - **buy and hold:** the stock's total-return close, every one of those days;
    - **the cross:** the same return on the days the cross was 1 at the prior close, and nothing on
      the others: cash earning nothing, no costs, no sizing.

    A security enters a period with at least 252 such days in it. Per period and over the window:
    how many stocks, on how many the cross earned more, fell less at its worst and moved less, the
    median of each measure on each path, and the spread — the cross's annual return less buy and
    hold's — at five percentiles across stocks. **It is a teaching measurement, not a book:** cash
    earns nothing, no trade costs anything, and a stock's spans in the Core are read as one path.
    """)
    return


@app.cell
def _(ANALYZER_DIRECTORY, PERIODS, member, numpy, pandas, price, signal):
    # The days each security is counted: a member at the prior close, with its signal already there.
    _returns = price.pct_change(fill_method=None)
    _counted = member.shift(1, fill_value=False) & signal.shift(1).notna()
    _on = _counted & (signal.shift(1) == 1)
    _hold = _returns.where(_counted)
    _cross = _returns.where(_on, 0.0).where(_counted)
    _minimum_days = 252
    _rows = []
    _spread_rows = []

    for _period_name, _period_start, _period_end in PERIODS:
        _hold_period = _hold.loc[_period_start:_period_end]
        _cross_period = _cross.loc[_period_start:_period_end]
        _days = _hold_period.notna().sum()
        _kept = _days[_days >= _minimum_days].index
        _hold_kept = _hold_period[_kept]
        _cross_kept = _cross_period[_kept]
        _hold_path = (1 + _hold_kept.fillna(0.0)).cumprod()
        _cross_path = (1 + _cross_kept.fillna(0.0)).cumprod()
        _years = _days[_kept] / 252
        _hold_annual = _hold_path.iloc[-1] ** (1 / _years) - 1
        _cross_annual = _cross_path.iloc[-1] ** (1 / _years) - 1
        _hold_decline = (_hold_path / _hold_path.cummax()).min() - 1
        _cross_decline = (_cross_path / _cross_path.cummax()).min() - 1
        _hold_volatility = _hold_kept.std() * numpy.sqrt(252)
        _cross_volatility = _cross_kept.std() * numpy.sqrt(252)
        _spread = _cross_annual - _hold_annual
        _rows.append({
            "period": _period_name,
            "stocks": len(_kept),
            "stocks_cross_earned_more": int((_cross_annual > _hold_annual).sum()),
            "share_cross_earned_more": float((_cross_annual > _hold_annual).mean()),
            "share_cross_fell_less": float((_cross_decline > _hold_decline).mean()),
            "share_cross_moved_less": float((_cross_volatility < _hold_volatility).mean()),
            "median_hold_annual_return": float(_hold_annual.median()),
            "median_cross_annual_return": float(_cross_annual.median()),
            "median_hold_worst_decline": float(_hold_decline.median()),
            "median_cross_worst_decline": float(_cross_decline.median()),
            "median_hold_volatility": float(_hold_volatility.median()),
            "median_cross_volatility": float(_cross_volatility.median()),
            "median_share_of_days_on": float(
                _on.loc[_period_start:_period_end, _kept]
                .astype(float)
                .where(_hold_kept.notna())
                .mean()
                .median()
            ),
        })
        _spread_rows.append({
            "period": _period_name,
            **{
                f"spread_p{_percentile}": float(_spread.quantile(_percentile / 100))
                for _percentile in (10, 25, 50, 75, 90)
            },
        })

    hold_against_cross = pandas.DataFrame(_rows)
    hold_against_cross_spread = pandas.DataFrame(_spread_rows)
    hold_against_cross.to_csv(ANALYZER_DIRECTORY / "hold_against_cross.csv", index=False)
    hold_against_cross_spread.to_csv(ANALYZER_DIRECTORY / "hold_against_cross_spread.csv", index=False)
    print(hold_against_cross.round(4).to_string(index=False))
    print(hold_against_cross_spread.round(4).to_string(index=False))
    return hold_against_cross, hold_against_cross_spread


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.2 · The Experiment 2 signal against buy and hold and the golden cross, stock by stock

    **Section 5.1's question asked of the final rule's signal** (the owner's word of 2026-12-03):
    on the stocks of the Core, does holding a stock only while the signal is on beat simply holding
    it, and does it beat holding it while the golden cross is on? Two signals, each a 1/0 state on
    the same close from the cross's 200-day warm-up, both read from the Refinery:

    - the simple 50/200 cross, **Experiment 1's**, from `r_trend_50_200`: the baseline;
    - **the Experiment 2 signal**, the golden cross held while the highest high of the last 252
      days is 63 days old or
      younger, `r_golden_cross_exit_no_peak_63`, fixed in `JOURNAL_2.md` on 2026-12-07 before any
      screen read it.

    A new candidate is one more line in `EXIT_CANDIDATES` and `COMPARED_SIGNALS`; the first line,
    Experiment 1's cross, stays the baseline. Earlier iterations' candidates, and the exponential
    crosses they started from, are screened at version 0.43.0, commit 8c3ebf4.

    **What each signal does with the days**, over members: switches a year and the share of days
    on. **What it separates**, on the fifty most traded members, the pool the rule chooses from: the
    mean 21-day forward return and its annualised volatility with the signal on and off, and the
    share of 21-day forward returns below −10%, the falls a drawdown is made of. **How the
    Experiment 2 signal exits against the cross**: at each exit of Experiment 1's cross, whether the
    signal was already out and by how many days, at most 126, and the stock's return between the two
    exits, positive when getting out earlier avoided a fall; and of the signal's own exits, the share the cross did not follow within 126
    days, with the stock's 63-day return after them, which is what a false exit cost. Written to
    `exit_candidates_signal.csv` and `exit_candidates_timing.csv`.

    **Then the paths, stock by stock.** For each security, on the days it was a member at the
    prior close and **every** compared signal existed at that close, so all the paths cover the
    same days:

    - **buy and hold:** the stock's total-return close, every one of those days;
    - **each signal:** the same return on the days the signal was 1 at the prior close, and nothing
      on the others: cash earning nothing, no costs, no sizing.

    A security enters a period with at least 252 such days in it. Per period and path: the median
    across stocks of the annual return, the worst decline and the volatility; the median share of
    days on and switches a year; and the share of stocks on which the signal earned more than buy
    and hold, fell less at its worst, and earned more than the golden cross. **A teaching
    measurement, not a book:** no Sharpe is quoted, and what a signal is worth net, sized and
    traded, is the Backtest Engine's, in an experiment.
    """)
    return


@app.cell
def _(
    ANALYZER_DIRECTORY,
    PERIODS,
    WINDOW_START,
    member,
    numpy,
    pandas,
    pool,
    price,
    securities_panel,
):
    # A signal's exit counts as ahead of the cross's when it came at most this many trading days
    # before it and the signal was still out; an exit the cross did not follow within as many days
    # is a false exit.
    _reach = 126
    _forward_days = 21
    _false_exit_days = 63
    _refined = securities_panel.load_matrices(
        (
            "r_golden_cross_exit_no_peak_63",
            "r_trend_50_200",
        ),
        directory=securities_panel.REFINED_PANEL_DIRECTORY,
    )
    _states = {}

    for _column, _values in _refined.items():
        _aligned = _values.reindex(
            index=price.index,
            columns=price.columns,
        )
        _states[_column] = (_aligned > 0).astype(float).where(_aligned.notna())

    # The signals every section below compares with buy and hold. The first, Experiment 1's cross,
    # is the baseline every later one is also read against.
    EXIT_CANDIDATES = (
        ("simple 50/200, Experiment 1's", _states["r_trend_50_200"]),
        (
            "Experiment 2 signal: golden cross, no new high in 63 days",
            _states["r_golden_cross_exit_no_peak_63"],
        ),
    )
    _returns = price.pct_change(fill_method=None)
    _forward_return = price.shift(-_forward_days) / price - 1
    _forward_volatility = (
        _returns.rolling(_forward_days).std().shift(-_forward_days) * numpy.sqrt(252)
    )
    _signal_rows = []

    for _name, _state in EXIT_CANDIDATES:
        _counted = member & _state.notna() & _state.shift(1).notna()
        _switched = _state.diff().abs().where(_counted)
        _in_pool = pool & _state.notna() & _forward_return.notna()

        for _period_name, _period_start, _period_end in PERIODS:
            _days = int(_counted.loc[_period_start:_period_end].sum().sum())
            _pool_period = _in_pool.loc[_period_start:_period_end]
            _state_period = _state.loc[_period_start:_period_end]
            _on = _pool_period & (_state_period == 1)
            _off = _pool_period & (_state_period == 0)
            _return_period = _forward_return.loc[_period_start:_period_end]
            _volatility_period = _forward_volatility.loc[_period_start:_period_end]
            _on_returns = _return_period.where(_on).stack()
            _off_returns = _return_period.where(_off).stack()
            _signal_rows.append({
                "signal": _name,
                "period": _period_name,
                "switches_a_year": float(_switched.loc[_period_start:_period_end].sum().sum())
                / _days
                * 252,
                "share_of_days_on": float(
                    _state.where(_counted).loc[_period_start:_period_end].stack().mean()
                ),
                "forward_return_on": float(_on_returns.mean()),
                "forward_return_off": float(_off_returns.mean()),
                "forward_volatility_on": float(_volatility_period.where(_on).stack().mean()),
                "forward_volatility_off": float(_volatility_period.where(_off).stack().mean()),
                "share_falls_on": float((_on_returns < -0.10).mean()),
                "share_falls_off": float((_off_returns < -0.10).mean()),
                "observations_on": len(_on_returns),
                "observations_off": len(_off_returns),
            })

    exit_signals = pandas.DataFrame(_signal_rows)
    exit_signals.to_csv(ANALYZER_DIRECTORY / "exit_candidates_signal.csv", index=False)
    print(exit_signals.round(4).to_string(index=False))

    _dates = price.index
    _prices = price.to_numpy()
    _members = member.to_numpy()
    _in_window = numpy.asarray(_dates >= WINDOW_START)
    _baseline = EXIT_CANDIDATES[0][1].to_numpy()
    _baseline_rows, _baseline_columns = numpy.nonzero(numpy.diff(_baseline, axis=0) == -1)
    _baseline_rows = _baseline_rows + 1
    _timing_events = []

    for _name, _state in EXIT_CANDIDATES[1:]:
        _candidate = _state.to_numpy()
        _candidate_rows, _candidate_columns = numpy.nonzero(numpy.diff(_candidate, axis=0) == -1)
        _candidate_rows = _candidate_rows + 1

        for _column in numpy.unique(numpy.concatenate([_baseline_columns, _candidate_columns])):
            _own = numpy.sort(_candidate_rows[_candidate_columns == _column])
            _theirs = numpy.sort(_baseline_rows[_baseline_columns == _column])

            for _row in _theirs:
                if not (_members[_row, _column] and _in_window[_row]):
                    continue

                _before = numpy.searchsorted(_own, _row, side="right") - 1
                _ahead = (
                    _before >= 0
                    and _row - _own[_before] <= _reach
                    and _candidate[_row, _column] == 0
                )
                _timing_events.append({
                    "signal": _name,
                    "kind": "baseline exit",
                    "date": _dates[_row],
                    "ahead": bool(_ahead),
                    "days_ahead": float(_row - _own[_before]) if _ahead else numpy.nan,
                    "avoided": (
                        float(_prices[_own[_before], _column] / _prices[_row, _column] - 1)
                        if _ahead
                        else numpy.nan
                    ),
                })

            for _row in _own:
                if not (_members[_row, _column] and _in_window[_row]):
                    continue

                _next = numpy.searchsorted(_theirs, _row, side="left")
                _followed = _next < len(_theirs) and _theirs[_next] - _row <= _reach
                _later = min(_row + _false_exit_days, len(_dates) - 1)
                _timing_events.append({
                    "signal": _name,
                    "kind": "candidate exit",
                    "date": _dates[_row],
                    "ahead": bool(_followed),
                    "days_ahead": numpy.nan,
                    "avoided": float(_prices[_later, _column] / _prices[_row, _column] - 1),
                })

    _events = pandas.DataFrame(_timing_events)
    _timing_rows = []

    for _name, _group in _events.groupby("signal", sort=False):
        for _period_name, _period_start, _period_end in PERIODS:
            _in_period = _group[_group["date"].between(_period_start, _period_end)]
            _baseline_exits = _in_period[_in_period["kind"] == "baseline exit"]
            _ahead_exits = _baseline_exits[_baseline_exits["ahead"]]
            _own_exits = _in_period[_in_period["kind"] == "candidate exit"]
            _false_exits = _own_exits[~_own_exits["ahead"]]
            _timing_rows.append({
                "signal": _name,
                "period": _period_name,
                "baseline_exits": len(_baseline_exits),
                "share_already_out": float(_baseline_exits["ahead"].mean()),
                "median_days_ahead": float(_ahead_exits["days_ahead"].median()),
                "median_fall_avoided": float(_ahead_exits["avoided"].median()),
                "mean_fall_avoided": float(_ahead_exits["avoided"].mean()),
                "candidate_exits": len(_own_exits),
                "share_false_exits": float((~_own_exits["ahead"]).mean()),
                "median_return_after_false_exit": float(_false_exits["avoided"].median()),
                "mean_return_after_false_exit": float(_false_exits["avoided"].mean()),
            })

    exit_timing = pandas.DataFrame(_timing_rows)
    exit_timing.to_csv(ANALYZER_DIRECTORY / "exit_candidates_timing.csv", index=False)
    print(exit_timing.round(4).to_string(index=False))
    return EXIT_CANDIDATES, exit_signals, exit_timing


@app.cell
def _(ANALYZER_DIRECTORY, EXIT_CANDIDATES, PERIODS, member, numpy, pandas, price):
    # The signals compared with buy and hold, by their names in EXIT_CANDIDATES above. The first is
    # the baseline every later one is also read against; a new candidate is one more line.
    COMPARED_SIGNALS = (
        "simple 50/200, Experiment 1's",
        "Experiment 2 signal: golden cross, no new high in 63 days",
    )
    _minimum_days = 252
    _candidates = dict(EXIT_CANDIDATES)
    _states = {
        _name: _candidates[_name].shift(1)
        for _name in COMPARED_SIGNALS
    }
    _known_count = sum(
        _state.notna().astype(int)
        for _state in _states.values()
    )
    _counted = member.shift(1, fill_value=False) & (_known_count == len(_states))
    _returns = price.pct_change(fill_method=None)
    _paths = {
        "buy and hold": _returns.where(_counted),
        **{
            _name: _returns.where(_states[_name] == 1, 0.0).where(_counted)
            for _name in COMPARED_SIGNALS
        },
    }
    _rows = []

    for _period_name, _period_start, _period_end in PERIODS:
        _days = _paths["buy and hold"].loc[_period_start:_period_end].notna().sum()
        _kept = _days[_days >= _minimum_days].index
        _years = _days[_kept] / 252
        _counted_period = _counted.loc[_period_start:_period_end, _kept]
        _measures = {}

        for _path_name, _path_returns in _paths.items():
            _kept_returns = _path_returns.loc[_period_start:_period_end, _kept]
            _growth = (1 + _kept_returns.fillna(0.0)).cumprod()
            _measures[_path_name] = {
                "annual": _growth.iloc[-1] ** (1 / _years) - 1,
                "decline": (_growth / _growth.cummax()).min() - 1,
                "volatility": _kept_returns.std() * numpy.sqrt(252),
            }

        _hold = _measures["buy and hold"]
        _baseline = _measures[COMPARED_SIGNALS[0]]

        for _path_name, _measure in _measures.items():
            _is_signal = _path_name in _states
            _is_candidate = _is_signal and _path_name != COMPARED_SIGNALS[0]
            _on = (
                (_states[_path_name].loc[_period_start:_period_end, _kept] == 1)
                if _is_signal
                else _counted_period
            )
            _switches = (
                _states[_path_name].loc[_period_start:_period_end, _kept].diff().abs()
                if _is_signal
                else _counted_period.astype(float) * 0.0
            )
            _rows.append({
                "period": _period_name,
                "path": _path_name,
                "stocks": len(_kept),
                "median_annual_return": float(_measure["annual"].median()),
                "median_worst_decline": float(_measure["decline"].median()),
                "median_volatility": float(_measure["volatility"].median()),
                "median_share_of_days_on": float(
                    _on.astype(float).where(_counted_period).mean().median()
                ),
                "median_switches_a_year": float(
                    (_switches.where(_counted_period).sum() / _years).median()
                ),
                "share_earned_more_than_hold": (
                    float((_measure["annual"] > _hold["annual"]).mean())
                    if _is_signal
                    else numpy.nan
                ),
                "share_fell_less_than_hold": (
                    float((_measure["decline"] > _hold["decline"]).mean())
                    if _is_signal
                    else numpy.nan
                ),
                "share_earned_more_than_cross": (
                    float((_measure["annual"] > _baseline["annual"]).mean())
                    if _is_candidate
                    else numpy.nan
                ),
                "share_fell_less_than_cross": (
                    float((_measure["decline"] > _baseline["decline"]).mean())
                    if _is_candidate
                    else numpy.nan
                ),
            })

    signal_comparison = pandas.DataFrame(_rows)
    signal_comparison.to_csv(ANALYZER_DIRECTORY / "signal_comparison.csv", index=False)
    print(signal_comparison.round(4).to_string(index=False))
    return COMPARED_SIGNALS, signal_comparison


@app.cell
def _(ANALYZER_DIRECTORY, numpy, signal_comparison):
    import matplotlib.figure
    import matplotlib.ticker

    _charted = (
        ("median_annual_return", "Median annual return"),
        ("median_worst_decline", "Median worst decline"),
        ("median_volatility", "Median volatility"),
    )
    _periods = list(dict.fromkeys(signal_comparison["period"]))
    _paths = list(dict.fromkeys(signal_comparison["path"]))
    _positions = numpy.arange(len(_periods))
    _width = 0.8 / len(_paths)
    comparison_figure = matplotlib.figure.Figure(
        figsize=(15, 4 * len(_charted)),
        layout="constrained",
    )
    _axes = comparison_figure.subplots(len(_charted), 1)

    for _axis, (_column, _title) in zip(_axes, _charted, strict=True):
        _table = signal_comparison.pivot(
            index="period",
            columns="path",
            values=_column,
        ).reindex(
            index=_periods,
            columns=_paths,
        )

        for _number, _path in enumerate(_paths):
            _offset = (_number - (len(_paths) - 1) / 2) * _width
            _bars = _axis.bar(
                _positions + _offset,
                _table[_path] * 100,
                width=_width,
                label=_path,
            )
            _axis.bar_label(_bars, fmt="%.1f", fontsize=6)

        _axis.set_xticks(_positions, _periods, fontsize=8)
        _axis.set_title(_title)
        _axis.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter())
        _axis.axhline(0, color="grey", linewidth=0.8)

    _axes[0].legend(fontsize=8, ncol=4)
    comparison_figure.suptitle(
        "Core members, stock by stock: buy and hold against each signal "
        + "(no costs, cash earns nothing; not a book)"
    )
    comparison_figure.savefig(ANALYZER_DIRECTORY / "signal_comparison.png", dpi=150)
    comparison_figure
    return (matplotlib,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.3 · One stock under each signal

    **The same comparison, one stock at a time, so a signal can be seen doing what the medians
    say.** Pick a stock; the chart shows, over the window and on the days it was a member at the
    prior close with every compared signal known:

    - its total-return close, on a log scale;
    - a strip for each signal in `COMPARED_SIGNALS`, filled on the days it was on at the prior
      close: a long unbroken strip is a stable signal, a comb of short ones is whipsaw;
    - the growth of a dollar held every day, and held only while each signal was on, cash earning
      nothing and no costs.

    The table beside it gives each path's annual return, worst decline, volatility, share of days
    on and switches a year. Run as a script, the notebook charts the picked stock and every one in
    `STOCKS_TO_CHART` into `Data/Analyzer/signal_by_stock_<stock>.png`, and writes their table to
    `signal_by_stock.csv`. **A picture of a few stocks illustrates; it does not decide**: what
    decides is the medians of section 5.2 and the summary of section 5.4.
    """)
    return


@app.cell
def _(member, mo):
    # The stocks charted when the notebook runs as a script; the first is the picker's default.
    STOCKS_TO_CHART = (
        "NVDA",
        "INTC",
        "CSCO",
        "AAPL",
    )
    stock_picker = mo.ui.dropdown(
        options=sorted(member.columns[member.any(axis=0)]),
        value=STOCKS_TO_CHART[0],
        label="Stock",
        searchable=True,
    )
    stock_picker
    return STOCKS_TO_CHART, stock_picker


@app.cell
def _(
    ANALYZER_DIRECTORY,
    COMPARED_SIGNALS,
    EXIT_CANDIDATES,
    STOCKS_TO_CHART,
    WINDOW_START,
    member,
    mo,
    numpy,
    pandas,
    matplotlib,
    price,
    stock_picker,
):
    # A stock is charted only with at least a year of counted days.
    _minimum_days = 252
    _candidates = dict(EXIT_CANDIDATES)
    _charted_stocks = tuple(dict.fromkeys((stock_picker.value, *STOCKS_TO_CHART)))
    _in_window = pandas.Series(
        price.index >= WINDOW_START,
        index=price.index,
    )
    _stock_rows = []
    stock_figures = {}

    for _stock in _charted_stocks:
        _states = {
            _name: _candidates[_name][_stock].shift(1)
            for _name in COMPARED_SIGNALS
        }
        _known = pandas.concat(
            [_state.notna() for _state in _states.values()],
            axis=1,
        ).all(axis=1)
        _counted = member[_stock].shift(1, fill_value=False) & _known & _in_window
        _days = int(_counted.sum())

        if _days < _minimum_days:
            continue

        _years = _days / 252
        _returns = price[_stock].pct_change(fill_method=None).where(_counted)
        _paths = {
            "buy and hold": _returns,
            **{
                _name: _returns.where(_states[_name] == 1, 0.0).where(_counted)
                for _name in COMPARED_SIGNALS
            },
        }
        _growths = {
            _name: (1 + _path.fillna(0.0)).cumprod().where(_counted)
            for _name, _path in _paths.items()
        }

        for _name, _path in _paths.items():
            _growth = _growths[_name].dropna()
            _on = (
                (_states[_name] == 1) & _counted
                if _name in _states
                else _counted
            )
            _switches = (
                _states[_name].diff().abs().where(_counted).sum()
                if _name in _states
                else 0.0
            )
            _stock_rows.append({
                "stock": _stock,
                "path": _name,
                "counted_days": _days,
                "annual_return": float(_growth.iloc[-1] ** (1 / _years) - 1),
                "worst_decline": float((_growth / _growth.cummax()).min() - 1),
                "volatility": float(_path.std() * numpy.sqrt(252)),
                "share_of_days_on": float(_on.sum() / _days),
                "switches_a_year": float(_switches / _years),
            })

        _figure = matplotlib.figure.Figure(
            figsize=(14, 10),
            layout="constrained",
        )
        _axes = _figure.subplots(
            3,
            1,
            sharex=True,
            height_ratios=(3, 2, 3),
        )
        _axes[0].plot(price[_stock].where(_counted), color="black", linewidth=0.9)
        _axes[0].set_yscale("log")
        _axes[0].set_title(f"{_stock}: total-return close, on the days counted")

        for _number, (_name, _state) in enumerate(_states.items()):
            _axes[1].fill_between(
                price.index,
                _number,
                _number + 0.8,
                where=((_state == 1) & _counted).to_numpy(),
                step="post",
                color=f"C{_number + 1}",
                linewidth=0,
            )

        _axes[1].set_yticks(
            numpy.arange(len(_states)) + 0.4,
            list(_states),
            fontsize=8,
        )
        _axes[1].set_title("Days each signal was on at the prior close", fontsize=10)

        for _number, (_name, _growth) in enumerate(_growths.items()):
            _axes[2].plot(_growth, color=f"C{_number}", linewidth=1.0, label=_name)

        _axes[2].set_yscale("log")
        _axes[2].legend(fontsize=8)
        _axes[2].set_title("Growth of a dollar: no costs, cash earns nothing; not a book")
        _figure.savefig(ANALYZER_DIRECTORY / f"signal_by_stock_{_stock}.png", dpi=130)
        stock_figures[_stock] = _figure

    signal_by_stock = pandas.DataFrame(_stock_rows)
    signal_by_stock.to_csv(ANALYZER_DIRECTORY / "signal_by_stock.csv", index=False)
    _picked = signal_by_stock[signal_by_stock["stock"] == stock_picker.value]
    print(signal_by_stock.round(4).to_string(index=False))
    mo.vstack([
        (
            stock_figures[stock_picker.value]
            if stock_picker.value in stock_figures
            else mo.md(f"{stock_picker.value} has under {_minimum_days} counted days.")
        ),
        _picked.round(4),
    ])
    return signal_by_stock, stock_figures


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.4 · The summary: every compared signal, every measure

    **One table to read the signals by**, built from section 5.2's measurements for the signals in
    `COMPARED_SIGNALS`, with buy and hold beside them, plus each signal's information coefficient on
    the pool at 63 days, by the method of section 4 (overlap 62 days). By period in
    `Data/Analyzer/signal_summary.csv`; the window shown here, a measure to a row.

    Read it as the owner's question is put: **fast** is switches a year and how far ahead of the
    cross's exits a signal is; **stable** is few switches and few false exits; **useful** is the
    separation it makes — forward return and falls on against off, and the coefficient — and what
    it does to the typical stock. The chart under it places every signal of section 5.2 on the same
    two axes, switching against the return it separates, which is the trade-off any new signal is
    trying to beat: up and to the left.
    """)
    return


@app.cell
def _(
    ANALYZER_DIRECTORY,
    COMPARED_SIGNALS,
    EXIT_CANDIDATES,
    PERIODS,
    exit_signals,
    exit_timing,
    matplotlib,
    numpy,
    pandas,
    pool,
    price,
    signal_comparison,
):
    _horizon = 63
    _candidates = dict(EXIT_CANDIDATES)
    _forward_return = price.shift(-_horizon) / price - 1
    _daily_coefficients = {
        _name: _candidates[_name].where(pool).corrwith(
            _forward_return.where(pool),
            axis=1,
            method="spearman",
        ).dropna()
        for _name in COMPARED_SIGNALS
    }
    _rows = []

    for _period_name, _period_start, _period_end in PERIODS:
        _signals = exit_signals[exit_signals["period"] == _period_name].set_index("signal")
        _timing = exit_timing[exit_timing["period"] == _period_name].set_index("signal")
        _stocks = signal_comparison[signal_comparison["period"] == _period_name].set_index("path")

        for _path in ("buy and hold", *COMPARED_SIGNALS):
            _is_signal = _path != "buy and hold"
            _signal_row = _signals.loc[_path] if _is_signal else None
            _timing_row = _timing.loc[_path] if _path in _timing.index else None
            _coefficients = (
                _daily_coefficients[_path].loc[_period_start:_period_end]
                if _is_signal
                else None
            )
            _stock_row = _stocks.loc[_path]
            _rows.append({
                "period": _period_name,
                "path": _path,
                "switches a year, members": (
                    _signal_row["switches_a_year"] if _is_signal else 0.0
                ),
                "share of days on, members": (
                    _signal_row["share_of_days_on"] if _is_signal else 1.0
                ),
                "21-day forward return on, pool": (
                    _signal_row["forward_return_on"] if _is_signal else numpy.nan
                ),
                "21-day forward return off, pool": (
                    _signal_row["forward_return_off"] if _is_signal else numpy.nan
                ),
                "return separated, on less off": (
                    _signal_row["forward_return_on"] - _signal_row["forward_return_off"]
                    if _is_signal
                    else numpy.nan
                ),
                "share of 21-day falls below -10%, on": (
                    _signal_row["share_falls_on"] if _is_signal else numpy.nan
                ),
                "share of 21-day falls below -10%, off": (
                    _signal_row["share_falls_off"] if _is_signal else numpy.nan
                ),
                "information coefficient, pool, 63 days": (
                    float(_coefficients.mean()) if _is_signal else numpy.nan
                ),
                "share of dates with a positive coefficient": (
                    float((_coefficients > 0).mean()) if _is_signal else numpy.nan
                ),
                "cross's exits it was already out for": (
                    _timing_row["share_already_out"] if _timing_row is not None else numpy.nan
                ),
                "median days ahead of the cross": (
                    _timing_row["median_days_ahead"] if _timing_row is not None else numpy.nan
                ),
                "share of its exits the cross never followed": (
                    _timing_row["share_false_exits"] if _timing_row is not None else numpy.nan
                ),
                "median 63-day return after those exits": (
                    _timing_row["median_return_after_false_exit"]
                    if _timing_row is not None
                    else numpy.nan
                ),
                "stocks counted": _stock_row["stocks"],
                "median annual return, stock by stock": _stock_row["median_annual_return"],
                "median worst decline, stock by stock": _stock_row["median_worst_decline"],
                "median volatility, stock by stock": _stock_row["median_volatility"],
                "share of stocks earning more than buy and hold": (
                    _stock_row["share_earned_more_than_hold"]
                ),
                "share of stocks falling less than buy and hold": (
                    _stock_row["share_fell_less_than_hold"]
                ),
                "share of stocks earning more than the cross": (
                    _stock_row["share_earned_more_than_cross"]
                ),
                "share of stocks falling less than the cross": (
                    _stock_row["share_fell_less_than_cross"]
                ),
            })

    signal_summary = pandas.DataFrame(_rows)
    signal_summary.to_csv(ANALYZER_DIRECTORY / "signal_summary.csv", index=False)
    _window_summary = (
        signal_summary[signal_summary["period"] == PERIODS[-1][0]]
        .drop(columns="period")
        .set_index("path")
        .transpose()
    )
    print(_window_summary.round(4).to_string())

    _all_signals = exit_signals[exit_signals["period"] == PERIODS[-1][0]].set_index("signal")
    summary_figure = matplotlib.figure.Figure(
        figsize=(13, 5),
        layout="constrained",
    )
    _axes = summary_figure.subplots(1, 2)
    _charted = (
        (
            (_all_signals["forward_return_on"] - _all_signals["forward_return_off"]) * 100,
            "21-day forward return, on less off (points)",
        ),
        (
            (_all_signals["share_falls_off"] - _all_signals["share_falls_on"]) * 100,
            "Share of falls below -10%, off less on (points)",
        ),
    )

    for _axis, (_separated, _label) in zip(_axes, _charted, strict=True):
        _axis.scatter(_all_signals["switches_a_year"], _separated, color="C0")

        for _name in _all_signals.index:
            _axis.annotate(
                _name,
                (_all_signals.loc[_name, "switches_a_year"], _separated.loc[_name]),
                fontsize=7,
                xytext=(4, 4),
                textcoords="offset points",
                color="C3" if _name in COMPARED_SIGNALS else "black",
            )

        _axis.set_xscale("log")
        _axis.set_xticks(
            (1, 2, 5, 10, 20),
            ("1", "2", "5", "10", "20"),
        )
        _axis.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        _axis.set_xlabel("Switches a year per member (log): fewer is more stable")
        _axis.set_ylabel(_label)
        _axis.axhline(0, color="grey", linewidth=0.8)

    summary_figure.suptitle(
        "Every compared signal, the window: what it separates against how often it switches "
        + "(compared signals in red)"
    )
    summary_figure.savefig(ANALYZER_DIRECTORY / "signal_summary.png", dpi=150)
    summary_figure
    return signal_summary, summary_figure


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.5 · Every signal, every stock: the explorer

    **Section 5.2's comparison for every signal of `EXIT_CANDIDATES`, kept stock by stock across
    the whole universe**, so any signal can be read on its own, beside any other, and on any one
    stock (the owner's word of 2026-12-04). Each stock is read on the days it was a member at the
    prior close with **every** signal known, so its three paths — buy and hold, the cross and the
    Experiment 2 signal —
    cover the same days; a stock enters a period with at least 252 of them. Per stock,
    path and period: the annual return, the worst decline, the volatility, the share of days on and
    switches a year, and each against buy and hold and against Experiment 1's cross.

    - `Data/Analyzer/signal_universe_by_stock.csv`: one row per stock, path and period;
    - `Data/Analyzer/signal_universe_summary.csv`: per path and period, the spread across stocks —
      quartiles of the annual return, medians of the rest — and the share of stocks on which the
      signal earned more, and fell less, than buy and hold and than the cross;
    - `Data/Analyzer/signal_universe.png`: the picked signals across the universe.

    **Pick the signals, the period and a stock below**: the charts and tables follow the picks, and
    the table of stocks can be sorted and searched. Run as a script, the notebook uses the defaults:
    the signals of `COMPARED_SIGNALS`, the window and NVDA. **A teaching measurement, not a book**:
    no costs, cash earning nothing, no sizing; what a signal is worth in a book is the Backtest
    Engine's, in an experiment.
    """)
    return


@app.cell
def _(ANALYZER_DIRECTORY, EXIT_CANDIDATES, PERIODS, member, price, signal_universe):
    # The baseline every signal is also read against is the first of section 5.2, Experiment 1's
    # cross; a stock needs a year of counted days in a period to be read in it. The measurement is
    # Data/signal_universe.py's, which section 5.6 shares.
    explorer_states = {
        _name: _state.shift(1)
        for _name, _state in EXIT_CANDIDATES
    }
    _known_count = sum(
        _state.notna().astype(int)
        for _state in explorer_states.values()
    )
    explorer_known = _known_count == len(explorer_states)
    explorer_returns = price.pct_change(fill_method=None)
    universe_by_stock = signal_universe.measure_paths(
        returns=explorer_returns,
        states=explorer_states,
        counted=member.shift(1, fill_value=False) & explorer_known,
        periods=PERIODS,
        baseline_name=EXIT_CANDIDATES[0][0],
        minimum_days=252,
    )
    universe_by_stock.to_csv(ANALYZER_DIRECTORY / "signal_universe_by_stock.csv", index=False)
    universe_summary = signal_universe.summarise_paths(
        universe_by_stock,
        baseline_name=EXIT_CANDIDATES[0][0],
    )
    universe_summary.to_csv(ANALYZER_DIRECTORY / "signal_universe_summary.csv", index=False)
    _window = universe_summary[universe_summary["period"] == PERIODS[-1][0]]
    print(_window.drop(columns="period").set_index("path").round(4).to_string())
    return (
        explorer_known,
        explorer_returns,
        explorer_states,
        universe_by_stock,
        universe_summary,
    )


@app.cell
def _(COMPARED_SIGNALS, EXIT_CANDIDATES, PERIODS, member, mo):
    # The picks the charts and tables below follow; run as a script, these defaults are used.
    explorer_signals = mo.ui.multiselect(
        options=[
            _name
            for _name, _state in EXIT_CANDIDATES
        ],
        value=list(COMPARED_SIGNALS),
        label="Signals",
    )
    explorer_period = mo.ui.dropdown(
        options=[
            _period[0]
            for _period in PERIODS
        ],
        value=PERIODS[-1][0],
        label="Period",
    )
    explorer_stock = mo.ui.dropdown(
        options=sorted(member.columns[member.any(axis=0)]),
        value="NVDA",
        label="Stock",
        searchable=True,
    )
    mo.vstack([
        explorer_signals,
        mo.hstack([
            explorer_period,
            explorer_stock,
        ]),
    ])
    return explorer_period, explorer_signals, explorer_stock


@app.cell
def _(
    ANALYZER_DIRECTORY,
    explorer_period,
    explorer_signals,
    matplotlib,
    mo,
    numpy,
    universe_by_stock,
    universe_summary,
):
    _picked_paths = ["buy and hold", *explorer_signals.value]
    _in_period = universe_by_stock[universe_by_stock["period"] == explorer_period.value]
    _summary_period = universe_summary[universe_summary["period"] == explorer_period.value]
    universe_figure = matplotlib.figure.Figure(
        figsize=(15, 11),
        layout="constrained",
    )
    _axes = universe_figure.subplots(2, 2)
    _boxed = (
        (_axes[0, 0], "annual_return", "Annual return, stock by stock"),
        (_axes[0, 1], "worst_decline", "Worst decline, stock by stock"),
    )

    for _axis, _column, _title in _boxed:
        _values = [
            _in_period.loc[_in_period["path"] == _path, _column].dropna() * 100
            for _path in _picked_paths
        ]
        _axis.boxplot(
            _values,
            showfliers=False,
            vert=False,
        )
        _axis.set_yticks(
            numpy.arange(1, len(_picked_paths) + 1),
            _picked_paths,
            fontsize=8,
        )
        _axis.axvline(0, color="grey", linewidth=0.8)
        _axis.set_title(f"{_title}, %: box the middle half, whiskers 1.5 times it", fontsize=10)

    for _number, _path in enumerate(explorer_signals.value):
        _over_hold = _in_period.loc[_in_period["path"] == _path, "return_over_hold"].dropna()
        _sorted = numpy.sort(_over_hold.to_numpy()) * 100
        _axes[1, 0].plot(
            _sorted,
            numpy.arange(1, len(_sorted) + 1) / len(_sorted),
            color=f"C{_number + 1}",
            linewidth=1.0,
            label=_path,
        )

    _axes[1, 0].axvline(0, color="grey", linewidth=0.8)
    _axes[1, 0].set_xlim(-30, 30)
    _axes[1, 0].set_xlabel("Annual return less buy and hold's, points")
    _axes[1, 0].set_ylabel("Share of stocks at or below")
    _axes[1, 0].legend(fontsize=7)
    _axes[1, 0].set_title(
        "Against buy and hold, stock by stock: the height at zero is the share that earned less"
    )
    _medians = _summary_period.set_index("path")
    _axes[1, 1].scatter(
        _medians["worst decline, median"] * 100,
        _medians["annual return, median"] * 100,
        color="C0",
    )

    for _path in _medians.index:
        _axes[1, 1].annotate(
            _path,
            (
                _medians.loc[_path, "worst decline, median"] * 100,
                _medians.loc[_path, "annual return, median"] * 100,
            ),
            fontsize=7,
            xytext=(4, 4),
            textcoords="offset points",
            color="C3" if _path in _picked_paths else "black",
        )

    _axes[1, 1].set_xlabel("Median worst decline, % (right is shallower)")
    _axes[1, 1].set_ylabel("Median annual return, %")
    _axes[1, 1].set_title("Every signal, the median stock: up and to the right is better")
    universe_figure.suptitle(
        f"The universe, {explorer_period.value}: buy and hold against the picked signals "
        + "(no costs, cash earns nothing; not a book)"
    )
    universe_figure.savefig(ANALYZER_DIRECTORY / "signal_universe.png", dpi=130)
    _picked_summary = _summary_period[_summary_period["path"].isin(_picked_paths)]
    mo.vstack([
        universe_figure,
        mo.ui.table(
            _picked_summary.drop(columns="period").round(4),
            selection=None,
            label="The picked signals across the universe",
        ),
    ])
    return (universe_figure,)


@app.cell
def _(explorer_period, explorer_signals, mo, universe_by_stock):
    # Every stock of the period in one table, a row per stock: each picked path's annual return and
    # worst decline side by side, sortable and searchable.
    _picked_paths = ["buy and hold", *explorer_signals.value]
    _in_period = universe_by_stock[
        (universe_by_stock["period"] == explorer_period.value)
        & universe_by_stock["path"].isin(_picked_paths)
    ]
    _wide = _in_period.pivot(
        index="stock",
        columns="path",
        values=[
            "annual_return",
            "worst_decline",
        ],
    ).reindex(
        columns=_picked_paths,
        level=1,
    )
    _wide.columns = [
        f"{_path}: {_measure.replace('_', ' ')}"
        for _measure, _path in _wide.columns
    ]
    mo.ui.table(
        _wide.round(4).reset_index(),
        selection=None,
        page_size=20,
        label=f"Every stock, {explorer_period.value}: the picked paths side by side",
    )
    return


@app.cell
def _(
    EXIT_CANDIDATES,
    WINDOW_START,
    explorer_signals,
    explorer_stock,
    matplotlib,
    member,
    mo,
    numpy,
    pandas,
    price,
    universe_by_stock,
):
    # One stock under the picked signals, on the days section 5.5 counts it: every signal known at
    # the prior close.
    _candidates = dict(EXIT_CANDIDATES)
    _stock = explorer_stock.value
    _all_states = {
        _name: _state[_stock].shift(1)
        for _name, _state in _candidates.items()
    }
    _known = pandas.concat(
        [_state.notna() for _state in _all_states.values()],
        axis=1,
    ).all(axis=1)
    _in_window = pandas.Series(
        price.index >= WINDOW_START,
        index=price.index,
    )
    _counted = member[_stock].shift(1, fill_value=False) & _known & _in_window
    _returns = price[_stock].pct_change(fill_method=None).where(_counted)
    _picked = {
        _name: _all_states[_name]
        for _name in explorer_signals.value
    }
    _growths = {
        "buy and hold": (1 + _returns.fillna(0.0)).cumprod().where(_counted),
        **{
            _name: (1 + _returns.where(_state == 1, 0.0).fillna(0.0)).cumprod().where(_counted)
            for _name, _state in _picked.items()
        },
    }
    stock_explorer_figure = matplotlib.figure.Figure(
        figsize=(14, 10),
        layout="constrained",
    )
    _axes = stock_explorer_figure.subplots(
        3,
        1,
        sharex=True,
        height_ratios=(3, 2, 3),
    )
    _axes[0].plot(price[_stock].where(_counted), color="black", linewidth=0.9)
    _axes[0].set_yscale("log")
    _axes[0].set_title(f"{_stock}: total-return close, on the days counted")

    for _number, (_name, _state) in enumerate(_picked.items()):
        _axes[1].fill_between(
            price.index,
            _number,
            _number + 0.8,
            where=((_state == 1) & _counted).to_numpy(),
            step="post",
            color=f"C{_number + 1}",
            linewidth=0,
        )

    _axes[1].set_yticks(
        numpy.arange(len(_picked)) + 0.4,
        list(_picked),
        fontsize=8,
    )
    _axes[1].set_title("Days each picked signal was on at the prior close", fontsize=10)

    for _number, (_name, _growth) in enumerate(_growths.items()):
        _axes[2].plot(_growth, color=f"C{_number}", linewidth=1.0, label=_name)

    _axes[2].set_yscale("log")
    _axes[2].legend(fontsize=8)
    _axes[2].set_title("Growth of a dollar: no costs, cash earns nothing; not a book")
    _rows = universe_by_stock[
        (universe_by_stock["stock"] == _stock)
        & universe_by_stock["path"].isin(["buy and hold", *explorer_signals.value])
    ]
    mo.vstack([
        stock_explorer_figure,
        mo.ui.table(
            _rows.round(4),
            selection=None,
            label=f"{_stock}, every period: the picked paths",
        ),
    ])
    return (stock_explorer_figure,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5.6 · The same, on the pool the book buys from

    **Section 5.5 read on the fifty most traded members, the pool of section 4**, because the book
    holds the most traded names, not the whole index, and the stock-level screen did not predict
    the book before: an earlier iteration's candidate, A, fell less than the cross on 55% of all
    stocks, and its book fell further than Experiment 1's (the owner's go of 2026-12-06). A stock's
    days count while it was in the pool at the prior close with every signal known, so its path is
    stitched from those days; since names enter and leave the pool, a stock is read in a period
    with half a year of them, 126 days.

    Beside the four periods, **the three bear markets of the window**, peak to trough of the
    S&P 500 by its close — 2000-03-24 to 2002-10-09, 2007-10-09 to 2009-03-09 and 2022-01-03 to
    2022-10-12 — where a book's drawdown is made. The dates are known only afterwards: a reading of
    the data, never a rule.

    - `Data/Analyzer/signal_pool_by_stock.csv` and `signal_pool_summary.csv`, the same columns as
      section 5.5's;
    - `Data/Analyzer/signal_pool.png`: for the picked signals, the share of pool stocks falling
      less than the cross, and earning more, in every period.

    **Still not a book**: the book's drawdown is that of the names held together, ranked and capped,
    and only the Backtest Engine measures it.
    """)
    return


@app.cell
def _(
    ANALYSIS_END,
    ANALYZER_DIRECTORY,
    EXIT_CANDIDATES,
    PERIODS,
    WINDOW_START,
    explorer_known,
    explorer_returns,
    explorer_states,
    pandas,
    pool,
    signal_universe,
):
    BEAR_MARKETS = (
        (
            "2000 to 2002, bear market",
            pandas.Timestamp("2000-03-24"),
            pandas.Timestamp("2002-10-09"),
        ),
        (
            "2007 to 2009, bear market",
            pandas.Timestamp("2007-10-09"),
            pandas.Timestamp("2009-03-09"),
        ),
        (
            "2022, bear market",
            pandas.Timestamp("2022-01-03"),
            pandas.Timestamp("2022-10-12"),
        ),
    )
    POOL_PERIODS = (
        *PERIODS,
        *(
            _bear
            for _bear in BEAR_MARKETS
            if WINDOW_START <= _bear[1] and _bear[2] <= ANALYSIS_END
        ),
    )
    pool_by_stock = signal_universe.measure_paths(
        returns=explorer_returns,
        states=explorer_states,
        counted=pool.shift(1, fill_value=False) & explorer_known,
        periods=POOL_PERIODS,
        baseline_name=EXIT_CANDIDATES[0][0],
        minimum_days=126,
    )
    pool_by_stock.to_csv(ANALYZER_DIRECTORY / "signal_pool_by_stock.csv", index=False)
    pool_summary = signal_universe.summarise_paths(
        pool_by_stock,
        baseline_name=EXIT_CANDIDATES[0][0],
    )
    pool_summary.to_csv(ANALYZER_DIRECTORY / "signal_pool_summary.csv", index=False)
    _shown = pool_summary.set_index(["period", "path"])[[
        "stocks",
        "annual return, median",
        "worst decline, median",
        "share of stocks earning more than the cross",
        "share of stocks falling less than the cross",
    ]]
    print(_shown.round(3).to_string())
    return POOL_PERIODS, pool_by_stock, pool_summary


@app.cell
def _(
    ANALYZER_DIRECTORY,
    POOL_PERIODS,
    explorer_signals,
    matplotlib,
    mo,
    numpy,
    pool_summary,
):
    _picked = pool_summary[pool_summary["path"].isin(explorer_signals.value)]
    _periods = [
        _period[0]
        for _period in POOL_PERIODS
    ]
    _positions = numpy.arange(len(_periods))
    _width = 0.8 / max(len(explorer_signals.value), 1)
    pool_figure = matplotlib.figure.Figure(
        figsize=(15, 9),
        layout="constrained",
    )
    _axes = pool_figure.subplots(2, 1, sharex=True)
    _charted = (
        (
            _axes[0],
            "share of stocks falling less than the cross",
            "Pool stocks falling less than the cross",
        ),
        (
            _axes[1],
            "share of stocks earning more than the cross",
            "Pool stocks earning more than the cross",
        ),
    )

    for _axis, _column, _title in _charted:
        for _number, _path in enumerate(explorer_signals.value):
            _values = (
                _picked[_picked["path"] == _path]
                .set_index("period")[_column]
                .reindex(_periods)
            )
            _axis.bar(
                _positions + _number * _width,
                _values.to_numpy(),
                width=_width,
                label=_path,
            )
        _axis.axhline(0.5, color="black", linewidth=0.8)
        _axis.set_ylim(0, 1)
        _axis.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        _axis.set_title(_title)

    _axes[1].set_xticks(_positions + 0.4 - _width / 2)
    _axes[1].set_xticklabels(_periods, rotation=20, ha="right")
    _axes[0].legend(fontsize=8, ncol=2)
    pool_figure.savefig(ANALYZER_DIRECTORY / "signal_pool.png", dpi=110)
    _table = _picked.round(3)
    mo.vstack([
        pool_figure,
        mo.ui.table(_table, page_size=30, label="The pool, the picked signals, every period"),
    ])
    return (pool_figure,)


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6 · Handoff

    | Output | Consumed by |
    | --- | --- |
    | `Data/Refinery/Time_Series/` | **`Experiments/` — read this one** |
    | `Data/Analyzer/` — the IC table | feature selection in every experiment |
    | `Data/Analyzer/Charts/` | `FINDINGS_N.md` |

    ## What to write in the blueprint before running an experiment

    **Write down what you expect before you run this.** A prediction made from the data and then
    confirmed by the engine is the strongest methodological result an experiment can report; a number
    found first and explained afterwards is a story.

    Put the predictions this notebook licenses in `BLUEPRINT_N.md` **before** the backtest, each with
    the section it came from and the observation that would falsify it. **Findings from this stage go
    straight into `RESULTS.md`**, under *Before any experiment* — a marimo notebook saves no output in
    its file, so a measurement living only in a cell's output does not survive the run.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    | Output | Consumed by |
    | --- | --- |
    | `Data/Curator/Time_Series/` | **`Experiments/`, both** |
    | `Data/Refinery/Time_Series/` | Experiment 2, for its signal |
    | `Data/Analyzer/information_coefficient.csv` | feature selection, and a blueprint's predictions |
    | `Data/Analyzer/separation.csv`, `concentration.csv`, `diversification.csv` | `RESULTS.md`, *Before any experiment* |
    | `Data/Analyzer/hold_against_cross.csv`, `hold_against_cross_spread.csv`, section 5.1 | `RESULTS.md`, the Investment Bootcamp |
    | `Data/Analyzer/exit_candidates_signal.csv`, `exit_candidates_timing.csv`, `signal_comparison.csv`, `signal_comparison.png`, section 5.2 | `RESULTS.md`, *Before any experiment*, and `BLUEPRINT_2.md` |
    | `Data/Analyzer/signal_by_stock.csv`, `signal_by_stock_<stock>.png`, section 5.3 | the owner's reading, stock by stock; illustration, never a decision |
    | `Data/Analyzer/signal_summary.csv`, `signal_summary.png`, section 5.4 | `RESULTS.md`, *Before any experiment*, and the next experiment's blueprint |
    | `Data/Analyzer/signal_universe_by_stock.csv`, `signal_universe_summary.csv`, `signal_universe.png`, section 5.5 | the owner's reading of every signal across the universe and stock by stock; `RESULTS.md` when a figure from it is quoted |
    | `Data/Analyzer/signal_pool_by_stock.csv`, `signal_pool_summary.csv`, `signal_pool.png`, section 5.6 | the same on the pool the book buys from, and in the window's bear markets; `RESULTS.md` |

    **Write down what you expect before you run this.** A prediction made from the data and then
    confirmed by the engine is the strongest methodological result an experiment can report; a number
    found first and explained afterwards is a story. **Findings from this stage go straight into
    `RESULTS.md`**, under *Before any experiment*: a marimo notebook saves no output, so a measurement
    living only in a cell's output does not survive the run.
    """)
    return


@app.cell
def _(
    ANALYZER_DIRECTORY,
    concentration_by_year,
    hold_against_cross,
    hold_against_cross_spread,
    information_table,
    separation,
):
    print(f"{ANALYZER_DIRECTORY / 'information_coefficient.csv'} -> RESULTS.md, Before any experiment")
    print(information_table.to_string(index=False))
    print(separation.round(4).to_string())
    print(concentration_by_year.to_string())
    print(hold_against_cross.to_string(index=False))
    print(hold_against_cross_spread.to_string(index=False))
    return


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7 · Verify

    **Assertions that raise when this stage's output is wrong**, read back from what this notebook
    wrote to `Data/Analyzer/` rather than from the variables that wrote it. A notebook that reaches its
    last cell is then one whose tables can be quoted. At the least:

    - the coefficient table has a row for every feature, pool and horizon, each with a finite
      coefficient, ratio and share of dates with the expected sign;
    - no coefficient is averaged over no dates, nor over more dates than the panel has a forward
      return for at its horizon;
    - the pool the strategy selects from never counts more dates than the whole panel at the same
      horizon, because it is a part of it.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **Assertions that raise when this stage's output is wrong**, read back from what this notebook
    wrote to `Data/Analyzer/` rather than from the variables that wrote it. Here:

    - the panel ends on or before the window's last date, the Core's and the factor model's last;
    - the coefficient table has a row for every feature, pool, period and horizon, each with a finite
      coefficient and ratio and a share of dates with the expected sign between 0 and 1;
    - no row averages over no dates or over more dates than have a forward return at its horizon, and
      the pool never counts more dates than the members;
    - no rank sits on a non-member, every date's ranks satisfy the percentile identity, the rule's
      63-day traded value is the average of the Curator's, and the eligible flag is membership and the
      cross at the prior close on every member-date;
    - buy and hold against the cross has every period, each with stocks, its shares between 0 and 1,
      its count of stocks no larger than its stocks, and its spread's percentiles in order;
    - section 5.2 has every signal and period, with observations on and off, the signal's exits timed
      against the cross in every period, every share between 0 and 1, and its paths every path
      and period, the same stocks on every path of a period, buy and hold on every day;
    - section 5.3 charted at least one stock, with every path for each, and section 5.4 has every
      path and period, the same stocks as section 5.2, and a finite coefficient for every signal;
    - section 5.5 has every signal and period, the same stocks on every path, its shares between 0
      and 1, a year of days on every stock, and section 5.2's stocks and median annual return on
      every path the two share — the same days, as both signals warm up over the cross's 200 days;
    - section 5.6 has every signal and period, bear markets included, the same stocks on every path,
      its shares between 0 and 1, half a year of pool days on every stock, and no more stocks than
      section 5.5 in any period the two share.
    """)
    return


@app.cell
def _(
    ANALYSIS_END,
    ANALYZER_DIRECTORY,
    COMPARED_SIGNALS,
    EXIT_CANDIDATES,
    FEATURES,
    HORIZONS_IN_DAYS,
    PERIODS,
    POOLS,
    POOL_PERIODS,
    eligible_disagreements,
    exit_signals,
    exit_timing,
    largest_rank_deviation,
    largest_traded_value_gap,
    numpy,
    off_members,
    pandas,
    price,
):
    # Read back the tables this notebook wrote, and raise on the first thing that is wrong.
    table_path = ANALYZER_DIRECTORY / "information_coefficient.csv"
    written_table = pandas.read_csv(table_path)
    hold_written = pandas.read_csv(ANALYZER_DIRECTORY / "hold_against_cross.csv")
    spread_written = pandas.read_csv(ANALYZER_DIRECTORY / "hold_against_cross_spread.csv")
    signals_written = pandas.read_csv(ANALYZER_DIRECTORY / "exit_candidates_signal.csv")
    timing_written = pandas.read_csv(ANALYZER_DIRECTORY / "exit_candidates_timing.csv")
    comparison_written = pandas.read_csv(ANALYZER_DIRECTORY / "signal_comparison.csv")
    comparison_shares = comparison_written.filter(like="share_").stack()
    comparison_hold = comparison_written[comparison_written["path"] == "buy and hold"]
    by_stock_written = pandas.read_csv(ANALYZER_DIRECTORY / "signal_by_stock.csv")
    summary_written = pandas.read_csv(ANALYZER_DIRECTORY / "signal_summary.csv")
    summary_signals = summary_written[summary_written["path"] != "buy and hold"]
    universe_written = pandas.read_csv(ANALYZER_DIRECTORY / "signal_universe_summary.csv")
    universe_stocks_written = pandas.read_csv(
        ANALYZER_DIRECTORY / "signal_universe_by_stock.csv",
        usecols=[
            "period",
            "path",
            "counted_days",
        ],
    )
    universe_shares = universe_written.filter(like="share of").stack()
    pool_written = pandas.read_csv(ANALYZER_DIRECTORY / "signal_pool_summary.csv")
    pool_days_written = pandas.read_csv(
        ANALYZER_DIRECTORY / "signal_pool_by_stock.csv",
        usecols=["counted_days"],
    )
    pool_against_universe = pool_written.merge(
        universe_written,
        on=[
            "period",
            "path",
        ],
    )
    universe_shared = universe_written.merge(
        comparison_written,
        on=[
            "period",
            "path",
        ],
    )
    hold_shares = hold_written[[
        "share_cross_earned_more",
        "share_cross_fell_less",
        "share_cross_moved_less",
    ]]
    measured = written_table[[
        "information_coefficient",
        "information_ratio",
        "share_expected_sign",
    ]]
    dates_by_pool = written_table.pivot_table(
        index=["feature", "period", "horizon_days"],
        columns="pool",
        values="dates",
    )
    trading_days = len(price.index)
    most_dates = trading_days - written_table["horizon_days"]
    verifications = {
        "the panel ends no later than the window's last date": price.index.max() <= ANALYSIS_END,
        "a row for every feature, pool, period and horizon": (
            len(written_table) == len(FEATURES) * len(POOLS) * len(PERIODS) * len(HORIZONS_IN_DAYS)
        ),
        "every coefficient, ratio and sign share is finite": bool(
            numpy.isfinite(measured).all(axis=None)
        ),
        "every sign share lies between 0 and 1": bool(
            measured["share_expected_sign"].between(0, 1).all()
        ),
        "every row averages over at least one date": bool((written_table["dates"] > 0).all()),
        "no row counts more dates than have a forward return": bool(
            (written_table["dates"] <= most_dates).all()
        ),
        "the pool never counts more dates than the members": bool(
            (dates_by_pool["fifty most traded members"] <= dates_by_pool["members"]).all()
        ),
        "no rank sits on a non-member": off_members == 0,
        "every date's ranks satisfy the percentile identity": largest_rank_deviation < 1e-9,
        "the rule's traded value is the Curator's": largest_traded_value_gap < 1e-6,
        "the eligible flag is membership and the cross at the prior close": eligible_disagreements == 0,
        "the separation, concentration and diversification tables were written": (
            (ANALYZER_DIRECTORY / "separation.csv").is_file()
            and (ANALYZER_DIRECTORY / "concentration.csv").is_file()
            and (ANALYZER_DIRECTORY / "diversification.csv").is_file()
        ),
        "buy and hold against the cross has every period, each with stocks": (
            len(hold_written) == len(PERIODS) and bool((hold_written["stocks"] > 0).all())
        ),
        "its shares lie between 0 and 1": bool(hold_shares.stack().between(0, 1).all()),
        "its count of stocks is no larger than its stocks": bool(
            (hold_written["stocks_cross_earned_more"] <= hold_written["stocks"]).all()
        ),
        "its spread's percentiles are in order": bool(
            spread_written.drop(columns="period").diff(axis=1).iloc[:, 1:].ge(0).all(axis=None)
        ),
        "section 5.2 has every signal and period, with observations on and off": (
            len(signals_written) == len(exit_signals)
            and len(signals_written) == len(EXIT_CANDIDATES) * len(PERIODS)
            and bool(
                (signals_written[["observations_on", "observations_off"]] > 0).all(axis=None)
            )
            and len(timing_written) == len(exit_timing)
            and len(timing_written) == (len(EXIT_CANDIDATES) - 1) * len(PERIODS)
            and bool((timing_written["baseline_exits"] > 0).all())
        ),
        "section 5.2's signal shares lie between 0 and 1": bool(
            signals_written[["share_of_days_on", "share_falls_on", "share_falls_off"]]
            .stack()
            .between(0, 1)
            .all()
            and timing_written[["share_already_out", "share_false_exits"]]
            .stack()
            .between(0, 1)
            .all()
        ),
        "section 5.2's paths have every path and period, the same stocks on every path": (
            len(comparison_written) == (len(COMPARED_SIGNALS) + 1) * len(PERIODS)
            and bool((comparison_written.groupby("period")["stocks"].nunique() == 1).all())
            and bool((comparison_written["stocks"] > 0).all())
        ),
        "section 5.2's buy and hold is on every day, and its shares lie between 0 and 1": (
            bool((comparison_hold["median_share_of_days_on"] == 1).all())
            and bool(comparison_shares.between(0, 1).all())
        ),
        "section 5.3 charted a stock, with every path for each": (
            len(by_stock_written) > 0
            and bool(
                (by_stock_written.groupby("stock")["path"].nunique() == len(COMPARED_SIGNALS) + 1)
                .all()
            )
        ),
        "section 5.4 has every path and period, section 5.2's stocks and finite coefficients": (
            len(summary_written) == (len(COMPARED_SIGNALS) + 1) * len(PERIODS)
            and summary_written["stocks counted"].tolist() == comparison_written["stocks"].tolist()
            and bool(
                numpy.isfinite(summary_signals["information coefficient, pool, 63 days"]).all()
            )
        ),
        "section 5.5 has every signal and period, the same stocks on every path": (
            len(universe_written) == (len(EXIT_CANDIDATES) + 1) * len(PERIODS)
            and bool((universe_written.groupby("period")["stocks"].nunique() == 1).all())
            and bool((universe_written["stocks"] > 0).all())
        ),
        "section 5.5's shares lie between 0 and 1, and every stock has a year of days": (
            bool(universe_shares.between(0, 1).all())
            and bool((universe_stocks_written["counted_days"] >= 252).all())
        ),
        "section 5.5 agrees with section 5.2 on every path they share": (
            len(universe_shared) == len(comparison_written)
            and bool((universe_shared["stocks_x"] == universe_shared["stocks_y"]).all())
            and bool(
                numpy.allclose(
                    universe_shared["annual return, median"],
                    universe_shared["median_annual_return"],
                )
            )
        ),
        "section 5.6 has every signal and period, the same stocks on every path": (
            len(pool_written) == (len(EXIT_CANDIDATES) + 1) * len(POOL_PERIODS)
            and bool((pool_written.groupby("period")["stocks"].nunique() == 1).all())
            and bool((pool_written["stocks"] > 0).all())
        ),
        "section 5.6's shares lie between 0 and 1, every stock has half a year of pool days": (
            bool(pool_written.filter(like="share of").stack().between(0, 1).all())
            and bool((pool_days_written["counted_days"] >= 126).all())
        ),
        "section 5.6 counts no more stocks than section 5.5 in any period they share": (
            len(pool_against_universe) == (len(EXIT_CANDIDATES) + 1) * len(PERIODS)
            and bool(
                (pool_against_universe["stocks_x"] <= pool_against_universe["stocks_y"]).all()
            )
        ),
    }
    failed = [
        name
        for name, passed in verifications.items()
        if not passed
    ]

    if len(failed) > 0:
        message = f"the analyzer failed verification: {'; '.join(failed)}"

        raise AssertionError(message)

    print(f"verified: {len(verifications)} checks on {table_path}")
    return


# --- example: end ---


if __name__ == "__main__":
    app.run()
