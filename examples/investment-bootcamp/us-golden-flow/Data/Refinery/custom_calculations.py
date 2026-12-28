"""
The `r_*` columns -- step 3 of 8, computed by the Data Refinery over the whole cross-section.

Three kinds of column live here:

1.  Anything that compares securities against each other on a date -- a rank, a breadth reading, a
    share of the cross-section.  No per-security calculation can express it.
2.  Anything with a setting an experiment will sweep, even when it is per-security -- a fitted
    model, or a window such as a twelve-month return's.  Widening the Curator's schema costs a
    refetch of every identifier, and a sweep must never cost a download, so the frozen inputs stay
    in the Curator and the column with the setting lives here.
3.  A signal added or recomputed once the data is downloaded, even when it reads one security's own
    history alone.  Before the download it would be a `c_*` column of the Curator.

**So a new experiment's signal on the data already downloaded is an `r_*` column here**, from the
`c_*` columns the Curator wrote -- the daily total-return log returns, the traded value -- never a
widening of the Curator's columns and a second download.

**A column the provider leaves empty, but publishes the makings of, is rebuilt here too.**  Under
Sharadar the unadjusted and the dividend-and-split adjusted open, high, low and volume arrive
empty, because Sharadar publishes them only split-adjusted, with its close in all three
adjustments.  Each is the split-adjusted value moved by the ratio of the day's closes -- `r_open`
is `m_open_split_adjusted` times `m_close` over `m_close_split_adjusted`, `r_volume` the inverse,
and the total-return volume the split-adjusted one -- so a rule that reads the unadjusted volume
reads `r_volume`, never the empty `m_volume`, and a fix to it costs no download
(KaxaNuk/Data-Curator#44).

What is expected here is one function per column, named exactly as the column, resolved by
parameter name the same way the Curator resolves its own.  Every parameter is a column of the
panel -- the date, `main_identifier`, any `c_*` or `r_*` column, any `current_*` column -- and a
function may group by any of them.  The column is registered by listing it in this module's output
tuple; nothing else registers it.

One requirement this module exists to enforce: causality.  Every cross-sectional column on date t
uses only the cross-section as of t, and every rolling window looks strictly backward.  A rank
taken over the pooled sample, or a mean over the whole history, would leak the future distribution
into every row and would not raise a single error doing it.

Rank convention: every `*_rank` column is a per-date percentile, ascending, so 1.0 is the highest
raw value in that day's cross-section.  A percentile over n values averages to (n + 1) / 2n, not to
0.5 -- 0.542 on 12 securities, 0.5006 on 800.  A check written against 0.5 fails on every date of
a narrow universe and passes on a wide one, which is the worst possible failure mode; check against
the identity.

The minimum that ships in a filled-in repository: a per-date liquidity rank, the universe size on
each date (the denominator behind every rank), and one worked example of per-date normalisation.
A column that reads a `current_*` column is marked as such, so the refinery can skip it before the
security master exists.

It produces the `r_*` columns in every file under `Data/Refinery/Time_Series/`.

It prevents a signal that knew the future distribution, and a rank that was silently pooled.
"""

# --- example: begin ---

# What US-Golden-Flow's copy of this file does. The docstring above is the template's, kept as
# it is; where the two differ, this is what the code below does.
#
# 1.  Anything that compares securities against each other on a date -- a rank, a share of the
#     cross-section.  No per-security calculation can express it.
# 2.  Anything with a setting an experiment may sweep, even when it is per-security -- a window
#     such as the peak's 252 days.  Widening the Curator's schema costs a refetch of every
#     identifier, and a sweep must never cost a download, so the frozen inputs stay in the Curator
#     and the column with the setting lives here.
#
# What is left here is what Experiment 2's iterations read, and the steps that build them:
#
# - **The golden cross.**  `r_trend_50_200`, how far the 50-day average sits above the 200-day one,
#   and `r_golden_cross_50_200`, its sign as a 1 or a 0, checked against the Curator's own cross.
# - **The peak, and the Experiment 2 signal.**  `r_high_dividend_and_split_adjusted` puts the day's
#   high on the scale of the close the averages read, and `r_days_since_peak_252` says how many days
#   ago the highest high of the last 252 was set.  The signal, `r_golden_cross_exit_no_peak_63`, is
#   the cross held while that peak is 63 days old or younger;
#   `r_eligible_golden_cross_exit_no_peak_63` is the signal on at a member's prior close, the book's
#   universe.
#
# The columns earlier iterations screened -- other windows, exits, trends and the market's other
# readings -- are in the repository's history, at the tags of the iterations that used them.
#
# It prevents a signal that knew the future distribution.

import numpy
import pandas

__all__ = [
    "REFINERY_COLUMNS",
    "r_days_since_peak_252",
    "r_eligible_golden_cross_exit_no_peak_63",
    "r_golden_cross_50_200",
    "r_golden_cross_exit_no_peak_63",
    "r_high_dividend_and_split_adjusted",
    "r_trend_50_200",
]

# The columns this module produces, in the order the driver builds them.  A column may read any
# column built before it, and `r_index_weight`, which the driver attaches from the index's
# holdings before any of them.
REFINERY_COLUMNS = (
    "r_trend_50_200",
    "r_golden_cross_50_200",
    "r_high_dividend_and_split_adjusted",
    "r_days_since_peak_252",
    "r_golden_cross_exit_no_peak_63",
    "r_eligible_golden_cross_exit_no_peak_63",
)
# How many rows the Refinery's golden cross may differ from the Curator's before the run stops:
# a tie between the two averages can flip in the last digit, nothing else should.
CROSS_MISMATCH_ALLOWED = 50
CROSS_MISMATCH_SHARE = 1e-5
# The windows in trading days: a quarter, the peak's age the signal allows, and a year, the peak's
# window.
QUARTER_DAYS = 63
YEAR_DAYS = 252
# The golden cross's warm-up, its 200-day average: the peak's columns are null through it, so a
# state on the cross and the peak is null exactly where the cross is.
CROSS_WARM_UP_DAYS = 200


def r_days_since_peak_252(
    main_identifier: "pandas.Series",
    r_high_dividend_and_split_adjusted: "pandas.Series",
) -> "pandas.Series":
    """
    Trading days since the highest high of the last 252 was set, the latest one on a tie.

    How long a stock has gone without a new high, the reading the owner asked for on 2026-12-07:
    0 on the day of a new peak, 251 when the peak is about to leave the window.  Null until the
    golden cross's 200 days are seen, so a state built on both is null where the cross is.
    """
    peaks = _peak(
        main_identifier,
        r_high_dividend_and_split_adjusted,
        YEAR_DAYS,
        CROSS_WARM_UP_DAYS,
    )

    return peaks["age"]


def r_eligible_golden_cross_exit_no_peak_63(
    main_identifier: "pandas.Series",
    r_golden_cross_exit_no_peak_63: "pandas.Series",
    r_index_weight: "pandas.Series",
) -> "pandas.Series":
    """
    1 when a security was a member with the Experiment 2 signal on at its prior close: the cross
    on, the highest high of its last 252 days 63 days old or younger.

    Experiment 2's point-in-time universe: what the rule may hold on a rebalance date, read from
    the close before it, so nothing on the row's own date decides it.  Before the cross's 200th day
    the state is empty, and the flag 0.
    """
    member = r_index_weight.fillna(0.0) > 0
    state_on = r_golden_cross_exit_no_peak_63 == 1
    both = (member & state_on).astype(float)
    by_security = both.groupby(main_identifier.to_numpy())
    before = by_security.shift(1)

    return before.fillna(0.0)


def r_golden_cross_50_200(
    r_trend_50_200: "pandas.Series",
    c_golden_cross_50_200: "pandas.Series",
) -> "pandas.Series":
    """
    1 while the 50-day average is above the 200-day one, else 0: the rule's state.

    The same state the Curator's `c_golden_cross_50_200` holds, recomputed here from the same close
    so the signal is built on the Refinery's own trend.  The two must agree: the app charts
    the Curator's and the rule reads this one, so a row where they differ stops the refinery,
    beyond the few a tie between the two averages can flip in the last digit.
    """
    crossed = _crossed(r_trend_50_200)
    both = crossed.notna() & c_golden_cross_50_200.notna()
    differing = int((crossed[both] != c_golden_cross_50_200[both]).sum())
    crossed_known = crossed.notna()
    curated_known = c_golden_cross_50_200.notna()
    one_side = int((crossed_known != curated_known).sum())
    allowed = max(
        CROSS_MISMATCH_ALLOWED,
        int(len(crossed) * CROSS_MISMATCH_SHARE),
    )
    print(f"golden cross, Refinery against Curator: {differing} rows differ, {one_side} one-sided")

    if differing + one_side > allowed:
        count = differing + one_side
        message = f"r_golden_cross_50_200 differs from the Curator's on {count} rows, > {allowed}"

        raise ValueError(message)

    return crossed


def r_golden_cross_exit_no_peak_63(
    r_days_since_peak_252: "pandas.Series",
    r_golden_cross_50_200: "pandas.Series",
) -> "pandas.Series":
    """
    1 while the golden cross holds and the year's peak is 63 days old or younger, else 0.

    The Experiment 2 signal, fixed on 2026-12-07 before any screen: the cross for the
    entry, and out once the stock has made no new high for that long; back on a new peak
    while the cross still holds.  Null through the cross's warm-up.
    """
    inside = r_days_since_peak_252 <= QUARTER_DAYS

    return _under_cross(
        inside,
        r_golden_cross_50_200,
    )


def r_high_dividend_and_split_adjusted(
    m_high_split_adjusted: "pandas.Series",
    m_close_split_adjusted: "pandas.Series",
    c_close_dividend_and_split_adjusted: "pandas.Series",
) -> "pandas.Series":
    """
    The day's high on the total-return scale of the close the averages read.

    The provider publishes the high only split-adjusted, so it is rebuilt here by the ratio of the
    day's two closes: a dividend then lowers every earlier high as it lowers every earlier close,
    and no ex-date makes a false peak.  The high is divided by its own day's close first, so a
    day that closed at its high has a ratio of exactly one and a high equal to its close.
    """
    over_close = m_high_split_adjusted / m_close_split_adjusted

    return c_close_dividend_and_split_adjusted * over_close


def r_trend_50_200(
    main_identifier: "pandas.Series",
    c_close_dividend_and_split_adjusted: "pandas.Series",
) -> "pandas.Series":
    """
    Measure how far the 50-day average sits above the 200-day one, as a fraction.

    Positive means the golden cross is on for that security on that date; the rule reads only the
    sign, but the distance is kept because it costs nothing and a later experiment can rank on it.
    The first 199 rows of every security are null, which is the warm-up rather than a downtrend,
    and keeping them null is what stops a young listing being read as one.
    """
    return _trend(
        main_identifier,
        c_close_dividend_and_split_adjusted,
        50,
        200,
    )


def _crossed(
    trend: "pandas.Series",
) -> "pandas.Series":
    """
    1 where a trend is above zero, 0 where it is not, null through the warm-up, as the trend is.
    """
    crossed = (trend > 0).astype(float)

    return crossed.where(trend.notna())


def _peak(
    main_identifier: "pandas.Series",
    highs: "pandas.Series",
    window: int,
    warm_up: int,
) -> "pandas.DataFrame":
    """
    The highest of the last `window` highs per security, and the rows since it was set.

    Strictly backward, the day's own high included.  On a tie the latest day is the peak, so a
    stock matching its high is read as making it.  Null until `warm_up` highs are seen: the panel
    is in date order inside each security, which the positions of each group rely on.
    """
    known = highs.notna().to_numpy()
    floored = highs.fillna(-numpy.inf)
    values = floored.to_numpy()
    grouped = floored.groupby(main_identifier.to_numpy())
    padding = numpy.full(
        window - 1,
        -numpy.inf,
    )
    peaks = numpy.full(
        len(values),
        numpy.nan,
    )
    ages = numpy.full(
        len(values),
        numpy.nan,
    )
    for positions in grouped.indices.values():
        padded = numpy.concatenate([padding, values[positions]])
        windows = numpy.lib.stride_tricks.sliding_window_view(
            padded,
            window,
        )
        newest_first = windows[:, ::-1]
        newest_peak = newest_first.argmax(axis=1)
        seen = numpy.cumsum(known[positions])
        warm = seen >= warm_up
        highest = windows.max(axis=1)
        peaks[positions] = numpy.where(
            warm,
            highest,
            numpy.nan,
        )
        ages[positions] = numpy.where(
            warm,
            newest_peak,
            numpy.nan,
        )

    return pandas.DataFrame(
        {
            "peak": peaks,
            "age": ages,
        },
        index=highs.index,
    )


def _rolling_mean(
    main_identifier: "pandas.Series",
    values: "pandas.Series",
    window: int,
) -> "pandas.Series":
    """
    A strictly backward simple average per security, null until the window is full.
    """
    panel = pandas.DataFrame({
        "identifier": main_identifier,
        "value": values,
    })
    values_by_security = panel.groupby("identifier")["value"]
    rolling = values_by_security.rolling(window).mean()

    return rolling.reset_index(
        level=0,
        drop=True,
    )


def _trend(
    main_identifier: "pandas.Series",
    prices: "pandas.Series",
    short_window: int,
    long_window: int,
) -> "pandas.Series":
    """
    The short average over the long one, minus one, per security, null through the long warm-up.

    Both windows are arguments so that a sweep of the pair -- earlier iterations screened two
    neighbours -- shares one definition, and never tests a new definition with the new window.
    """
    short_average = _rolling_mean(
        main_identifier,
        prices,
        short_window,
    )
    long_average = _rolling_mean(
        main_identifier,
        prices,
        long_window,
    )

    return short_average / long_average - 1


def _under_cross(
    inside: "pandas.Series",
    crossed: "pandas.Series",
) -> "pandas.Series":
    """
    1 where the cross is on and an exit's own condition holds, 0 elsewhere, null where the cross is.
    """
    both = (inside & (crossed == 1)).astype(float)

    return both.where(crossed.notna())

# --- example: end ---
