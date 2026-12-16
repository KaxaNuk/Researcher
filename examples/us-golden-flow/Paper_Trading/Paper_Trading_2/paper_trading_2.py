"""
The frozen book of Experiment 2 -- step 7 of 8.  `Paper_Trading_N` mirrors the `Experiment_N` it
was promoted from, so the lineage of a paper-traded book is never in question.

In plain words: the rule that went to paper, **copied out of the experiment notebook and then
left alone**.  The notebook is the record of how the rule was *chosen*, including everything tried
and rejected, and it stays free for the next piece of research.  This file is the record of what is
*being traded*, and a change to it is a change to a live book, not a change to an experiment.

The book is Experiment 2's iteration 22, `golden_cross_recent_high`, as its notebook runs it: the
members in a golden cross whose highest price of the last 252 trading days is 63 days old or
younger, the most traded first, 1% to 25% a name, no sector cap, on the first trading day of each
month, filled at the close, with a 0.5-point band and the last-day sale; 99.0% invested.  Its
control, `golden_cross_50_200`, is the golden cross alone on the same dates.
`no_signal`, the same pool with no signal read, is built and never priced: its sale dates are rows
of every book the notebook priced, so leaving it out would move them.

What it holds:

- the rule's settings, copied from the experiment notebook, and its costs;
- the rule itself, in the form the notebook ran it, with its control;
- `BANDS`: for each diagnostic, the range registered in this book's section of `../BITACORA.md`
  before its first day, from `FINDINGS_2.md`; a day outside one is a flag;
- `run(as_of)`, which `../daily_update.py` calls once a day, in a process of its own.  It runs the
  frozen refinery in this folder over the raw files linked into `Data/Curator/Time_Series/`,
  applies the rule from the experiment's first day to `as_of`, writes the weight files, prices the
  book and its control with the frozen engine module, at US$0.0075 a share, slippage in it -- over
  the whole history, over the days after the experiment's window and since the freeze date in
  `FREEZE.json` -- and returns what the record needs: the engine's results, the book in force, the
  day's diagnostics, the flags and a summary.

**Membership past the last date its source wrote is held at that date.**  An index's holdings,
read by `Data/hand_supplied.py`, are refreshed later than prices, and the membership the Curator
and the Refinery build from them has no member past their last date: right for a backtest, and a
book that read it so would sell every name the day those files end.  Up to that date the rule
reads the Refinery's own flag, exactly as the notebook did; past it, it reads the
last membership written, with the signal's own state, and `../daily_update.py` flags the files
once they fall behind the day.  Inside the experiment's window the files cover every day, so the
rule it ran is unchanged.

Every module it imports is the copy `../promote.py` made in this folder, imported under its own
name with this folder first on the path, never the shared one in `Experiments/`: that is what
keeps it frozen.  It re-fits nothing, and it computes no performance figure -- the engine does.

See `../BITACORA.md` for the gate, and `../../RESULTS.md` for the numbers it was judged on.
"""
import argparse
import dataclasses
import datetime
import importlib
import pathlib
import pickle
import shutil
import sys
import types

import dotenv
import pandas

__all__ = [
    "BANDS",
    "run",
]

BOOK_DIRECTORY = pathlib.Path(__file__).resolve().parent
EXPERIMENT_DIRECTORY = BOOK_DIRECTORY / "Experiments" / "Experiment_2"
REPOSITORY_ENVIRONMENT_PATH = BOOK_DIRECTORY.parent.parent / "Config" / ".env"

# The window, the bounds, the band and the invested share, as BLUEPRINT_2.md fixed them.
BAND = 0.005
INVESTED = 0.990
MAXIMUM_WEIGHT = 0.25
MINIMUM_WEIGHT = 0.01
WINDOW_END = pandas.Timestamp("2026-10-31")
WINDOW_START = pandas.Timestamp("1999-12-31")

# The Curator's columns the rule reads.
# The fill and the mark are the same column, the close.
CROSS_COLUMN = "c_golden_cross_50_200"
FILL_COLUMN = "c_close_dividend_and_split_adjusted"
MEMBERSHIP_COLUMN = "c_index_weight"
SCORE_COLUMN = "c_traded_value_sma_63d"

# The Refinery's.
ELIGIBLE_COLUMN = "r_eligible_golden_cross_exit_no_peak_63"
SIGNAL_COLUMN = "r_golden_cross_exit_no_peak_63"

# The books.
CONTROL = "golden_cross_50_200"
NO_SIGNAL = "no_signal"
RULE = "golden_cross_recent_high"

# The one cost row every verdict was read at.
CASH_RESERVE = 0.01
COMMISSION_DOLLARS_PER_SHARE = 0.0075
COMMISSION_PRICE_COLUMN = "m_close"
COST_ROWS = {
    "0.75 cents a share": {
        "slippage_model": "basis_points",
        "slippage_basis_points": 0.0,
    },
}
ENGINE_WORKERS = 2
INITIAL_CAPITAL = 1_000_000

# The bands, registered in `../BITACORA.md`, *Paper_Trading_2*, before the book's first day.
BANDS = {
    "cash share": (
        0.0,
        0.05,
    ),
    "invested share": (
        0.97,
        1.0,
    ),
    "largest weight": (
        0.0,
        MAXIMUM_WEIGHT + BAND + 0.01,
    ),
    "names held": (
        15.0,
        60.0,
    ),
    "one-way turnover, last 252 days": (
        0.0,
        6.0,
    ),
}
# The kill switch, as registered: a drawdown since the freeze deeper than the backtest's worst,
# and this many consecutive struck dates outside the names band, one more than the backtest's
# longest run, nine from 2008-12-01 to 2009-03-26.
KILL_CONSECUTIVE_DATES = 10
KILL_DRAWDOWN = -0.596
KILL_ROW = "0.75 cents a share"
# The index files are refreshed about once a month; membership held longer than this past their
# last date is flagged, because the book is then trading members the index may have dropped.
MEMBERSHIP_HELD_DAYS = 45
TURNOVER_DAYS = 252


@dataclasses.dataclass
class Panel:
    """Every matrix the rule reads, on one calendar and one set of positions, cut at the day."""

    allowed: "pandas.Series"
    cross_before: "pandas.DataFrame"
    cross_known_before: "pandas.DataFrame"
    days: "pandas.DatetimeIndex"
    fills: "pandas.DataFrame"
    last_covered: "pandas.Timestamp"
    member_before: "pandas.DataFrame"
    priced: "pandas.DataFrame"
    priced_through_tomorrow: "pandas.DataFrame"
    score_before: "pandas.DataFrame"
    scores: "pandas.DataFrame"
    signal_before: "pandas.DataFrame"


@dataclasses.dataclass
class Schedule:
    """When the book trades: the first trading day of each month."""

    target_dates: "pandas.DatetimeIndex"


def band_flags(
    diagnostics: "pandas.DataFrame",
    struck: "pandas.DataFrame",
    priced: dict[str, dict[str, object]],
) -> list[dict[str, str]]:
    """
    A flag for each diagnostic outside its band on the day, each kill-switch reading, and each
    engine run that failed.

    A flag is information for the owner, never a reason to tune: the kill switch retires the book
    by the owner's decision, which the record makes visible.
    """
    flags = []

    for _, row in diagnostics.iterrows():
        bounds = BANDS.get(str(row["measure"]))
        value = float(row["value"])

        if bounds is None or pandas.isna(value):
            continue

        if value < bounds[0] or value > bounds[1]:
            flags.append({
                "kind": "band",
                "detail": f"{row['measure']} {value:.4f} outside {bounds[0]} to {bounds[1]}",
            })

    names_by_date = (struck > 0).sum(axis=1)
    names_bounds = BANDS["names held"]
    outside = (names_by_date < names_bounds[0]) | (names_by_date > names_bounds[1])
    last_dates = outside.tail(KILL_CONSECUTIVE_DATES)

    all_outside = bool(last_dates.all())

    if len(last_dates) == KILL_CONSECUTIVE_DATES and all_outside:
        flags.append({
            "kind": "kill switch",
            "detail": f"{KILL_CONSECUTIVE_DATES} consecutive struck dates outside the names band",
        })

    since_freeze = priced.get(run_name(
        RULE,
        "since_freeze",
        KILL_ROW,
    ))

    if since_freeze is not None and since_freeze.get("success"):
        drawdown = float(since_freeze["portfolio_stats"].get("Max Drawdown") or 0.0)

        if drawdown < KILL_DRAWDOWN:
            flags.append({
                "kind": "kill switch",
                "detail": f"drawdown since the freeze {drawdown:.4f}, beyond {KILL_DRAWDOWN}",
            })

    for name, answer in priced.items():
        if not answer.get("success"):
            flags.append({
                "kind": "engine",
                "detail": f"{name}: {answer.get('error')}",
            })

    return flags


def book_diagnostics(
    struck: "pandas.DataFrame",
    priced: dict[str, dict[str, object]],
    panel: "Panel",
) -> "pandas.DataFrame":
    """
    What the book looked like on the day: its names, invested share, cash, turnover and largest
    weight as last struck.

    Turnover is the struck rows' own, half the sum of each row's absolute changes over the last
    252 trading days: the shape the book trades in, not a performance figure.  The cash share is
    the engine's, from the whole history.
    """
    last_struck = struck.iloc[-1]
    window_start = panel.days[max(len(panel.days) - TURNOVER_DAYS, 0)]
    recent = struck.loc[struck.index >= window_start]
    absolute_changes = recent.diff().abs()
    changes = absolute_changes.sum(axis=1).iloc[1:]
    whole = priced.get(run_name(
        RULE,
        "whole",
        KILL_ROW,
    ))
    cash_share = _engine_cash_share(whole)

    measures = {
        "cash share": cash_share,
        "invested share": float(last_struck.sum()),
        "largest weight": float(last_struck.max()),
        "names held": float((last_struck > 0).sum()),
        "one-way turnover, last 252 days": float(changes.sum() / 2.0),
    }

    return pandas.DataFrame([
        {
            "date": panel.days[-1],
            "measure": measure,
            "value": value,
        }
        for measure, value in measures.items()
    ])


def books_in_force(
    struck: dict[str, "pandas.DataFrame"],
) -> "pandas.DataFrame":
    """The book and the control as last struck: the weights in force on the day, by position."""
    rows = []

    for series, name in (("book", RULE), ("control", CONTROL)):
        last_row = struck[name].iloc[-1]
        held = last_row[last_row > 0]
        rows.extend(
            {
                "series": series,
                "identifier": identifier,
                "weight": float(weight),
                "struck_on": struck[name].index[-1],
            }
            for identifier, weight in held.items()
        )

    return pandas.DataFrame(rows)


def frozen_modules() -> dict[str, "types.ModuleType"]:
    """The frozen copies in this folder, each imported from here and nowhere else."""
    for folder in ("Data", "Experiments"):
        path = str(BOOK_DIRECTORY / folder)

        if path not in sys.path:
            sys.path.insert(0, path)

    relative_paths = {
        "backtest_engine": "Experiments/backtest_engine.py",
        "portfolio_construction": "Experiments/portfolio_construction.py",
        "refinery": "Data/refinery.py",
        "securities_panel": "Experiments/securities_panel.py",
    }

    return {
        name: _load_frozen(
            name,
            BOOK_DIRECTORY / relative,
        )
        for name, relative in relative_paths.items()
    }


def held_membership(
    weights: "pandas.DataFrame",
) -> "pandas.DataFrame":
    """
    Membership as the index files wrote it, and past their last date, the last membership written.

    A date with no member at all is a date the files do not cover; every one after the last covered
    date reads that date's members, so the book does not sell every name the day the files end.
    """
    membership = weights.fillna(0.0) > 0
    covered = membership.any(axis=1)

    if not bool(covered.any()):
        message = "the index membership is empty on every date"

        raise ValueError(message)

    last_covered = covered.index[covered.to_numpy()][-1]
    held = membership.copy()
    held.loc[held.index > last_covered] = membership.loc[last_covered].to_numpy()

    return held


def last_covered_date(
    weights: "pandas.DataFrame",
) -> "pandas.Timestamp":
    """The last date on which the index files name any member."""
    covered = (weights.fillna(0.0) > 0).any(axis=1)

    return covered.index[covered.to_numpy()][-1]


def main() -> int:
    """Run the book for one day in this process, and pickle the answer for `daily_update.py`."""
    parser = argparse.ArgumentParser(description="Run Experiment 2's frozen book for one day.")
    parser.add_argument(
        "--as-of",
        required=True,
        help="the day to run through, ISO",
    )
    parser.add_argument(
        "--freeze-date",
        default="",
        help="the freeze date, ISO; the since-freeze window is not priced when empty",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="where to pickle the answer",
    )
    parser.add_argument(
        "--skip-refine",
        action="store_true",
        help="read the refined files already written instead of running the refinery",
    )
    arguments = parser.parse_args()
    # The frozen modules look for `Config/.env` inside the book's folder, where it never is: the
    # repository's is loaded here, never overriding what the environment already holds, so the
    # book run on its own finds the engine's licence and the desk's folder as `daily_update.py`
    # gives them.
    dotenv.load_dotenv(
        REPOSITORY_ENVIRONMENT_PATH,
        override=False,
    )
    freeze_date = (
        datetime.date.fromisoformat(arguments.freeze_date)
        if arguments.freeze_date
        else None
    )
    answer = run(
        datetime.date.fromisoformat(arguments.as_of),
        freeze_date,
        refine=not arguments.skip_refine,
    )
    pickled = pickle.dumps(answer)
    pathlib.Path(arguments.output).write_bytes(pickled)
    print(answer["summary"])

    return 0


def opening_from(
    weights: "pandas.DataFrame",
    window_days: "pandas.DatetimeIndex",
) -> "pandas.DataFrame":
    """
    The book over a window: its first trading day holds the row struck last on or before it, as
    struck, then the book's own rows to the window's end.
    """
    first_day = window_days[0]
    struck_before = weights.index[weights.index <= first_day]
    opening_date = struck_before[-1] if len(struck_before) > 0 else weights.index[0]
    opening = weights.loc[[opening_date]].set_axis(
        pandas.DatetimeIndex([max(first_day, opening_date)]),
    )
    later = (weights.index > opening.index[0]) & (weights.index <= window_days[-1])

    return pandas.concat([
        opening,
        weights.loc[weights.index[later]],
    ])


def price_books(
    modules: dict[str, "types.ModuleType"],
    struck: dict[str, "pandas.DataFrame"],
    days: "pandas.DatetimeIndex",
    freeze_date: "datetime.date | None",
) -> dict[str, dict[str, object]]:
    """
    Write the book's and the control's weight files and price them at the cost row, over the
    whole history, the days after the experiment's window and the days since the freeze.

    A window with fewer than two trading days is not priced.  The answers are keyed by
    `run_name`.
    """
    backtest_engine = modules["backtest_engine"]
    securities_panel = modules["securities_panel"]
    last_day = days[-1]
    starts = {
        "after_window": WINDOW_END + pandas.Timedelta(days=1),
        "whole": days[0],
    }

    if freeze_date is not None:
        starts["since_freeze"] = pandas.Timestamp(freeze_date)

    tasks_by_row = {
        row: []
        for row in COST_ROWS
    }

    for window, start in starts.items():
        window_days = days[(days >= start) & (days <= last_day)]

        if len(window_days) < 2:
            continue

        for name in (RULE, CONTROL):
            file_name = f"{name}_{window}"
            opened = opening_from(
                struck[name],
                window_days,
            )
            backtest_engine.write_weight_file(
                securities_panel.expand_to_identifiers(opened),
                EXPERIMENT_DIRECTORY,
                file_name,
                backtest_engine.VARIANTS_FOLDER,
            )

            for row, costs in COST_ROWS.items():
                tasks_by_row[row].append({
                    "experiment_directory": str(EXPERIMENT_DIRECTORY),
                    "portfolio_folder": backtest_engine.VARIANTS_FOLDER,
                    "portfolio_name": file_name,
                    "start": window_days[0].date().isoformat(),
                    "end": last_day.date().isoformat(),
                    "initial_capital": INITIAL_CAPITAL,
                    "commission_basis_points": 0.0,
                    "commission_model": "per_share",
                    "commission_dollars_per_share": COMMISSION_DOLLARS_PER_SHARE,
                    "commission_price_column": COMMISSION_PRICE_COLUMN,
                    "execution_price_column": FILL_COLUMN,
                    "slippage_model": costs["slippage_model"],
                    "slippage_basis_points": costs["slippage_basis_points"],
                    "cash_reserve_percentage": CASH_RESERVE,
                })

    # Every window ends on the day, so no answer of an earlier day can be reused; the cache is
    # emptied so it never answers from yesterday's prices, nor grows a dozen files a day.
    shutil.rmtree(
        EXPERIMENT_DIRECTORY / "Backtest" / "cache",
        ignore_errors=True,
    )
    by_run = {}

    for row, tasks in tasks_by_row.items():
        if len(tasks) == 0:
            continue

        answers = backtest_engine.price_books(
            tasks,
            ENGINE_WORKERS,
        )

        for task in tasks:
            portfolio_name = str(task["portfolio_name"])
            book, window = _split_file_name(portfolio_name)
            by_run[run_name(
                book,
                window,
                row,
            )] = answers[portfolio_name]

    return by_run


def read_panel(
    modules: dict[str, "types.ModuleType"],
    as_of: "pandas.Timestamp",
) -> "Panel":
    """
    Every matrix the rule reads, from the frozen copies' panels, cut at `as_of`.

    The Curator's columns and the Refinery's are put on one calendar and one set of positions, as
    the notebook put them.  Up to the index files' last date, the signal's flag is the Refinery's;
    past it, it is read from the signal's own state and the last membership written.
    """
    securities_panel = modules["securities_panel"]
    portfolio_construction = modules["portfolio_construction"]
    matrices = securities_panel.load_matrices((
        CROSS_COLUMN,
        SCORE_COLUMN,
        MEMBERSHIP_COLUMN,
        FILL_COLUMN,
    ))
    refined = securities_panel.load_matrices(
        (
            ELIGIBLE_COLUMN,
            SIGNAL_COLUMN,
        ),
        directory=securities_panel.REFINED_PANEL_DIRECTORY,
    )
    panel_dates = matrices[FILL_COLUMN].index
    positions = matrices[FILL_COLUMN].columns
    refined_on_panel = {
        name: matrix.reindex(
            index=panel_dates,
            columns=positions,
        )
        for name, matrix in refined.items()
    }
    every_matrix = {**matrices, **refined_on_panel}
    cut = {
        name: matrix.loc[:as_of]
        for name, matrix in every_matrix.items()
    }
    calendar = cut[FILL_COLUMN].index
    days = calendar[calendar >= WINDOW_START]
    membership = held_membership(cut[MEMBERSHIP_COLUMN])
    signal_on = cut[SIGNAL_COLUMN] == 1
    held_signal_before = (membership & signal_on).shift(
        1,
        fill_value=False,
    )
    refined_signal_before = cut[ELIGIBLE_COLUMN] == 1
    last_covered = last_covered_date(cut[MEMBERSHIP_COLUMN])
    after_membership = calendar > last_covered
    signal_before = refined_signal_before.copy()
    signal_before.loc[after_membership] = held_signal_before.loc[after_membership]
    priced = cut[FILL_COLUMN].notna()

    return Panel(
        allowed=pandas.Series(
            ~positions.isin(_excluded_names()),
            index=positions,
        ),
        cross_before=cut[CROSS_COLUMN].shift(1) == 1,
        cross_known_before=cut[CROSS_COLUMN].shift(1).notna(),
        days=days,
        fills=cut[FILL_COLUMN],
        last_covered=last_covered,
        member_before=membership.shift(
            1,
            fill_value=False,
        ),
        priced=priced,
        priced_through_tomorrow=portfolio_construction.exit_before_price_stops(priced),
        score_before=cut[SCORE_COLUMN].shift(1),
        scores=cut[SCORE_COLUMN],
        signal_before=signal_before,
    )


def rule_targets(
    portfolio_construction: "types.ModuleType",
    panel: "Panel",
    schedule: "Schedule",
) -> dict[str, "pandas.DataFrame"]:
    """
    The targets of the book, its control and `no_signal` on the target dates.

    The pool on a target date: a member at the prior close with the cross's history and a traded
    value then, not excluded by name, with a close on the date and a price the day after.  The
    book is the signal's names in that pool with no sector cap, the bounds setting the count; the
    control the golden cross's names; `no_signal` the pool with no signal read.
    """
    dates = schedule.target_dates
    pool_before = (
        panel.member_before
        & panel.cross_known_before
        & panel.score_before.notna()
        & panel.allowed
    )
    holdable = (pool_before & panel.priced & panel.priced_through_tomorrow).loc[dates]
    signal_targets = portfolio_construction.bounded_book(
        holdable & panel.signal_before.loc[dates],
        panel.scores,
        MAXIMUM_WEIGHT,
        MINIMUM_WEIGHT,
    )
    cross_targets = portfolio_construction.bounded_book(
        holdable & panel.cross_before.loc[dates],
        panel.scores,
        MAXIMUM_WEIGHT,
        MINIMUM_WEIGHT,
    )
    pool_targets = portfolio_construction.bounded_book(
        holdable,
        panel.scores,
        MAXIMUM_WEIGHT,
        MINIMUM_WEIGHT,
    )

    return {
        CONTROL: cross_targets,
        NO_SIGNAL: pool_targets,
        RULE: signal_targets,
    }


def run(
    as_of: "datetime.date",
    freeze_date: "datetime.date | None" = None,
    refine: bool = True,
) -> dict[str, object]:
    """
    Run the frozen refinery and rule to `as_of`, price the book and its control, and report.

    The refinery runs first because the rule reads its columns, rebuilt from the raw files each day
    exactly as the frozen code builds them.  `refine` is off only for a rerun of a day whose
    refined files were already written.
    """
    modules = frozen_modules()

    if refine:
        refined = modules["refinery"].main()

        if refined != 0:
            message = f"the frozen refinery returned {refined}"

            raise RuntimeError(message)

    panel = read_panel(
        modules,
        pandas.Timestamp(as_of),
    )
    schedule = trading_schedule(
        modules["portfolio_construction"],
        panel,
    )
    targets = rule_targets(
        modules["portfolio_construction"],
        panel,
        schedule,
    )
    struck = strike_books(
        modules["portfolio_construction"],
        panel,
        targets,
    )
    priced = price_books(
        modules,
        struck,
        panel.days,
        freeze_date,
    )
    diagnostics = book_diagnostics(
        struck[RULE],
        priced,
        panel,
    )
    band_and_engine_flags = band_flags(
        diagnostics,
        struck[RULE],
        priced,
    )
    held_days = (pandas.Timestamp(as_of) - panel.last_covered).days
    membership_flag = {
        "kind": "membership held",
        "detail": f"the index files end on {panel.last_covered.date()}, {held_days} days ago",
    }
    membership_flags = [membership_flag] if held_days > MEMBERSHIP_HELD_DAYS else []
    flags = [
        *band_and_engine_flags,
        *membership_flags,
    ]

    return {
        "as_of": pandas.Timestamp(as_of),
        "books_in_force": books_in_force(struck),
        "diagnostics": diagnostics,
        "flags": flags,
        "priced": priced,
        "rule": RULE,
        "struck": struck,
        "summary": run_summary(
            panel,
            schedule,
            struck,
            flags,
        ),
    }


def run_name(
    book: str,
    window: str,
    row: str,
) -> str:
    """The key of one engine run: the book, the window and the cost row."""

    return f"{book} | {window} | {row}"


def run_summary(
    panel: "Panel",
    schedule: "Schedule",
    struck: dict[str, "pandas.DataFrame"],
    flags: list[dict[str, str]],
) -> str:
    """One line a person can read in the log: the day, the book's size and state, the flags."""
    last_row = struck[RULE].iloc[-1]
    names = int((last_row > 0).sum())
    invested = float(last_row.sum())
    day = panel.days[-1].date()
    struck_on = struck[RULE].index[-1].date()
    parts = [
        f"{day}: {names} names",
        f"{invested:.4f} invested",
        f"last struck {struck_on}",
        f"{len(schedule.target_dates)} target dates since {WINDOW_START.date()}",
        f"{len(flags)} flags",
    ]

    return ", ".join(parts)


def strike_books(
    portfolio_construction: "types.ModuleType",
    panel: "Panel",
    targets: dict[str, "pandas.DataFrame"],
) -> dict[str, "pandas.DataFrame"]:
    """
    The book and the control as struck, on the rows the notebook's books share.

    The sale dates of the three together -- `equal_weight` holds the book's names, so it adds
    none -- are rows of each, as the notebook struck them: on a sale
    date a name sold at the close of its last priced day is poured into the names still held, by
    traded value at the prior close, and every other name is written as it drifted.
    """
    sale_dates = [
        portfolio_construction.last_day_sale_dates(
            frame,
            panel.fills,
        )
        for frame in targets.values()
    ]
    every_sale = set().union(*sale_dates)
    shared_sales = pandas.DatetimeIndex(sorted(every_sale))

    return {
        name: portfolio_construction.banded_book(
            targets[name],
            panel.fills.shift(1),
            panel.fills,
            BAND,
            maximum_weight=MAXIMUM_WEIGHT,
            invested=INVESTED,
            top_up_dates=shared_sales,
            top_up_scores=panel.score_before,
            sell_on_last_day=True,
        )
        for name in (RULE, CONTROL)
    }


def trading_schedule(
    portfolio_construction: "types.ModuleType",
    panel: "Panel",
) -> "Schedule":
    """The target dates: the first trading day of each month."""

    return Schedule(
        target_dates=portfolio_construction.first_trading_days_of_month(panel.days),
    )


def _engine_cash_share(
    whole: "dict[str, object] | None",
) -> float:
    """The engine's cash share on the last day of the whole history, or NaN without a run."""
    if whole is None or not whole.get("success"):

        return float("nan")

    daily = whole["daily_weights"]

    if "CASH_RESERVE" not in daily.columns:

        return float("nan")

    cash = daily["CASH_RESERVE"].astype(float)

    return float(cash.iloc[-1])


def _excluded_names() -> tuple[str, ...]:
    """The register's blocking rows, as frozen in this folder's `Universe/Data_Issues.csv`."""
    issues = pandas.read_csv(BOOK_DIRECTORY / "Universe" / "Data_Issues.csv").fillna("")
    blocking = issues[
        (issues["severity"] == "blocking") & ~issues["check"].str.startswith("missing file")
    ]
    names = {
        identifier
        for identifiers in blocking["identifiers"]
        for identifier in str(identifiers).split()
    }

    return tuple(sorted(names))


def _load_frozen(
    name: str,
    path: "pathlib.Path",
) -> "types.ModuleType":
    """
    One frozen module, imported under its own name with this folder's copies first on the path.

    Its own name, not an alias, because the engine prices in worker processes that import it again
    by name, from the path they inherit; the run refuses a module that resolved anywhere but here.
    """
    if not path.is_file():
        message = f"the frozen file {path} is missing: run promote.py first"

        raise FileNotFoundError(message)

    module = importlib.import_module(name)
    resolved = pathlib.Path(module.__file__).resolve()

    if resolved != path.resolve():
        outside_message = f"{name} resolved to {resolved}, not the frozen copy {path}"

        raise ImportError(outside_message)

    return module


def _split_file_name(
    file_name: str,
) -> list[str]:
    """A weight file's name back into its book and its window."""
    windows = (
        "after_window",
        "since_freeze",
        "whole",
    )

    for window in windows:
        suffix = f"_{window}"

        if file_name.endswith(suffix):

            return [
                file_name[:-len(suffix)],
                window,
            ]

    message = f"no window in the weight file name {file_name}"

    raise ValueError(message)


if __name__ == "__main__":
    sys.exit(main())
