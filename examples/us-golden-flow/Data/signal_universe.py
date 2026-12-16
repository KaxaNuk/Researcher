"""
Each screened signal held alone on each stock, for the Analyzer's sections 5.5 and 5.6.

A stock's path under a signal earns the stock's daily return on the days the signal was on at the
prior close and nothing otherwise; buy and hold earns it on every counted day. Which days count is
the caller's: section 5.5 counts a stock's days as a member, section 5.6 its days in the pool of the
most traded members, the pool the book buys from. The measurement is the same for both, so it lives
here once. A teaching measurement, not a book: no costs, no sizing, cash earning nothing.
"""

import numpy
import pandas

__all__ = [
    "measure_paths",
    "summarise_paths",
]

HOLD_PATH = "buy and hold"
TRADING_DAYS_A_YEAR = 252


def measure_paths(
    returns: "pandas.DataFrame",
    states: "dict[str, pandas.DataFrame]",
    counted: "pandas.DataFrame",
    periods: "tuple[tuple[str, pandas.Timestamp, pandas.Timestamp], ...]",
    baseline_name: "str",
    minimum_days: "int",
) -> "pandas.DataFrame":
    """
    One row per stock, path and period: the annual return, the worst decline, the volatility, the
    share of days on, switches a year, and each path against buy and hold and against the baseline.

    The states are already read at the prior close. A stock enters a period with at least
    `minimum_days` counted days, so every path of a stock covers the same days and a short stub
    never reads as a year.
    """
    paths = {
        HOLD_PATH: returns.where(counted),
    }

    for name, state in states.items():
        held_returns = returns.where(state == 1, 0.0)
        paths[name] = held_returns.where(counted)

    stock_frames = []

    for period_name, period_start, period_end in periods:
        hold_period = paths[HOLD_PATH].loc[period_start:period_end]
        days = hold_period.notna().sum()
        kept = days[days >= minimum_days].index
        years = days[kept] / TRADING_DAYS_A_YEAR
        counted_period = counted.loc[period_start:period_end, kept]
        measures = {}

        for path_name, path_returns in paths.items():
            kept_returns = path_returns.loc[period_start:period_end, kept]
            growth = (1 + kept_returns.fillna(0.0)).cumprod()
            is_signal = path_name in states
            state_period = (
                states[path_name].loc[period_start:period_end, kept]
                if is_signal
                else counted_period.astype(float)
            )
            state_changes = state_period.diff().abs()
            switches = state_changes.where(counted_period).sum()
            measures[path_name] = pandas.DataFrame({
                "annual_return": growth.iloc[-1] ** (1 / years) - 1,
                "worst_decline": (growth / growth.cummax()).min() - 1,
                "volatility": kept_returns.std() * numpy.sqrt(TRADING_DAYS_A_YEAR),
                "share_of_days_on": (state_period == 1).where(counted_period).mean(),
                "switches_a_year": (switches / years) if is_signal else years * 0.0,
            })

        hold = measures[HOLD_PATH]
        baseline = measures[baseline_name]

        for path_name, frame in measures.items():
            compared = frame.assign(
                period=period_name,
                path=path_name,
                counted_days=days[kept],
                return_over_hold=frame["annual_return"] - hold["annual_return"],
                decline_over_hold=frame["worst_decline"] - hold["worst_decline"],
                return_over_cross=frame["annual_return"] - baseline["annual_return"],
                decline_over_cross=frame["worst_decline"] - baseline["worst_decline"],
            )
            named = compared.rename_axis("stock")
            stock_frames.append(named.reset_index())

    by_stock = pandas.concat(
        stock_frames,
        ignore_index=True,
    )

    return by_stock


def summarise_paths(
    by_stock: "pandas.DataFrame",
    baseline_name: "str",
) -> "pandas.DataFrame":
    """
    Per path and period, the spread across stocks and the share of stocks on which the path earned
    more, and fell less, than buy and hold and than the baseline.

    A path is not compared with itself: buy and hold against buy and hold, or the baseline against
    the baseline, is left empty rather than read as a share of zero.
    """
    is_hold = by_stock["path"] == HOLD_PATH
    is_hold_or_baseline = is_hold | (by_stock["path"] == baseline_name)
    flags = pandas.DataFrame({
        "period": by_stock["period"],
        "path": by_stock["path"],
        "earned_more_than_hold": (by_stock["return_over_hold"] > 0).where(~is_hold),
        "fell_less_than_hold": (by_stock["decline_over_hold"] > 0).where(~is_hold),
        "earned_more_than_cross": (by_stock["return_over_cross"] > 0).where(~is_hold_or_baseline),
        "fell_less_than_cross": (by_stock["decline_over_cross"] > 0).where(~is_hold_or_baseline),
    })
    keys = [
        "period",
        "path",
    ]
    grouped = by_stock.groupby(
        keys,
        sort=False,
    )
    float_flags = flags.astype({
        "earned_more_than_cross": float,
        "earned_more_than_hold": float,
        "fell_less_than_cross": float,
        "fell_less_than_hold": float,
    })
    shares = float_flags.groupby(
        keys,
        sort=False,
    ).mean()
    summary = pandas.DataFrame({
        "stocks": grouped["stock"].count(),
        "annual return, 25th percentile": grouped["annual_return"].quantile(0.25),
        "annual return, median": grouped["annual_return"].median(),
        "annual return, 75th percentile": grouped["annual_return"].quantile(0.75),
        "worst decline, median": grouped["worst_decline"].median(),
        "volatility, median": grouped["volatility"].median(),
        "share of days on, median": grouped["share_of_days_on"].median(),
        "switches a year, median": grouped["switches_a_year"].median(),
        "share of stocks earning more than buy and hold": shares["earned_more_than_hold"],
        "share of stocks falling less than buy and hold": shares["fell_less_than_hold"],
        "share of stocks earning more than the cross": shares["earned_more_than_cross"],
        "share of stocks falling less than the cross": shares["fell_less_than_cross"],
    })

    return summary.reset_index()
