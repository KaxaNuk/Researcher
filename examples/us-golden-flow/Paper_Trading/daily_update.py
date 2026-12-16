"""
The daily run over every book on paper -- step 7 of the KaxaNuk Strategy Template.

In plain words: once a day, after the market closes, refresh the data, run each frozen strategy
exactly as it was frozen, price it with the engine, and write down what happened --
how the book is doing over its whole history and since the day it was frozen, and anything that
does not look like the backtest said it would.

A book on paper -- graduated, on probation or at its owner's discretion --
is a frozen copy of the strategy, made once by
`promote.py`: the files it needs, copied byte for byte into `Paper_Trading_N/` in the strategy's
own layout, with `FREEZE.json` naming the commit, the date and the hash of each.  Every path in
those copies resolves inside the book's folder, so an experiment under construction can change
the shared modules and the book never moves.  **A paper-trading run re-fits nothing**: a run
that tunes anything is a backtest wearing a costume, and it answers a question nobody asked.

What one run does, in order:

1. Takes a lock, so two runs never overlap -- a lock a killed run left for twelve hours is
   removed, and the log says so -- and writes its log to `Paper_Trading/Logs/`.
2. Refreshes the shared raw data once -- `Data/curator.py` with the day as its end date -- or,
   with `PAPER_TRADING_INPUT=database`, reads the panel another machine published.
3. Checks the newest day before any book reads it: a close with no fill price, a move no price can
   make, a cash or benchmark file behind the day, an index file behind it.  A check that fails
   stops every book before anything is written: a book on broken data is worse than none.  It
   reads that day alone: a security's file that ends before it, and a bad bar on a day between
   two runs, pass unflagged.
4. For each book in `BOOKS`: compares every frozen file with its hash in `FREEZE.json` -- the
   security master, which is never committed, among them -- and the Curator's calculations with
   the ones frozen, links the raw files into the book's folder, with the index and factor files
   from the drop zones beside them, and calls `paper_trading_N.run(as_of)`, which runs the frozen
   refinery and rule and prices the book and its control over the whole history, over the days
   after the experiment's window and since the freeze.  A frozen file missing or changed stops the
   book, as a changed calculation does.  The frozen `Data/hand_supplied.py` reads the drop zones
   in the book's folder when `KN_ANALYTICS_PATH` is empty.
5. Writes the record through `record.py`: the book in force, the engine's daily values and
   statistics, the diagnostics, and a flag for each diagnostic outside the band the book's
   section of `BITACORA.md` registered before its first day, each failed check and each
   restatement.
6. Exits 0 when clean, 1 when a flag was raised, 2 when a step failed, so a scheduler can tell.
   A step that raises is a failed day, with its traceback in the day's log: Python's own exit code
   for it, 1, would read as a flagged day, and a book flagged every day would hide the crash.

Configured in `Config/.env`: `PAPER_TRADING_INPUT` (`provider` or `database`),
`PAPER_TRADING_SINKS` (`local`, `database` or both), `PAPER_TRADING_DATABASE` and
`PAPER_TRADING_PUBLISH_DATA`; each has a flag that overrides it for one run.
`Paper_Trading/BITACORA.md` says how to schedule it.

Every performance figure it writes comes from the engine.  See `BITACORA.md` for the gate a book
passes to get here.
"""

# --- example: begin ---

# What US-Golden-Flow's copy of this file does. The docstring above is the template's, kept as
# it is; where the two differ, this is what the code below does.
#
# 1. Takes a lock, so two runs never overlap -- a lock a killed run left for twelve hours is
# removed, and the log says so -- and writes its log to `Paper_Trading/Logs/`. 2. Refreshes the
# shared raw data once -- `Data/curator.py` with the day as its end date, writing to
# `Paper_Trading/Data/Curator/Time_Series/` so the experiments' files never move; the first refresh
# starts from a copy of the experiments' files -- or, with `PAPER_TRADING_INPUT=database`, reads the
# panel another machine published. 3. Checks the newest day before any book reads it: a close with
# no fill price, a move no price can make, a cash or benchmark file behind the day, an index file
# behind it. A close with no fill or an impossible move stops every book before anything is written:
# a book on broken data is worse than none; a file behind the day is a flag. It reads that day
# alone: a security's file that ends before it, and a bad bar on a day between two runs, pass
# unflagged. 4. For each book in `BOOKS`: compares every frozen file with its hash in `FREEZE.json`
# -- the security master and the data-issues register, which are never committed, among them -- and
# the Curator's calculations and version with the ones frozen, links the raw files into the book's
# folder, with the index and factor files from the drop zones beside them, and runs
# `paper_trading_N.py` for the day in a process of its own, which runs the frozen refinery and rule
# and prices the book and its control over the whole history, over the days after the experiment's
# window and since the freeze. A frozen file missing or changed stops the book with
# `unfrozen-input`, as a changed calculation does. The frozen `Data/hand_supplied.py` reads the drop
# zones in the book's folder when `KN_ANALYTICS_PATH` is empty. 5. Writes the record through
# `record.py`: the book in force, the engine's daily values and statistics, the diagnostics, and a
# flag for each diagnostic outside the band the book's section of `BITACORA.md` registered before
# its first day, each failed check and each restatement. 6. Exits 0 when clean, 1 when a flag was
# raised, 2 when a step failed, so a scheduler can tell. A step that raises is a failed day, with
# its traceback in the day's log: Python's own exit code for it, 1, would read as a flagged day, and
# a book flagged every day would hide the crash.
#
# Configured in `Config/.env`: `PAPER_TRADING_INPUT` (`provider` or `database`),
# `PAPER_TRADING_SINKS` (`local`, `database` or both), `PAPER_TRADING_DATABASE` and
# `PAPER_TRADING_PUBLISH_DATA`; each has a flag that overrides it for one run.  The file is loaded
# into the environment, never printed.  `Paper_Trading/BITACORA.md` says how to schedule it.

import argparse
import datetime
import hashlib
import importlib.metadata
import io
import json
import logging
import os
import pathlib
import pickle
import shutil
import subprocess
import sys
import time
import traceback

import dotenv
import pandas
import record

__all__ = [
    "BOOKS",
    "main",
]

PAPER_DIRECTORY = pathlib.Path(__file__).resolve().parent
REPOSITORY_DIRECTORY = PAPER_DIRECTORY.parent
ENVIRONMENT_PATH = REPOSITORY_DIRECTORY / "Config" / ".env"
LOCK_PATH = PAPER_DIRECTORY / "daily_update.lock"
LOG_DIRECTORY = PAPER_DIRECTORY / "Logs"
LOCK_STALE_SECONDS = 12 * 60 * 60

# The books on paper: the number of each frozen book, `Paper_Trading_N`.
BOOKS = ()

# The shared raw prices every book reads, refreshed here and never in `Data/`.
EXPERIMENT_RAW_DIRECTORY = REPOSITORY_DIRECTORY / "Data" / "Curator" / "Time_Series"
RAW_DIRECTORY = PAPER_DIRECTORY / "Data" / "Curator" / "Time_Series"
DROP_ZONES = (
    "Benchmarks",
    "Factors",
)
CURATOR_SCRIPT = REPOSITORY_DIRECTORY / "Data" / "curator.py"
CURATOR_LIBRARY = "kaxanuk.data_curator"

# The checks of the newest day.
CLOSE_COLUMN = "m_close"
DATE_COLUMN = "m_date"
FILL_COLUMN = "c_close_dividend_and_split_adjusted"
# How far behind the day each shared input may end, in calendar days, before it is a flag: the
# cash rate is published the next business day, and the index files a week after the prices.
LAG_ALLOWED_DAYS = {
    "DFF": 4,
    "KN_US_Equity_Core": 7,
    "SPY": 0,
}
# A day the provider has published: at least this share of the listings that were still trading in
# the last ten days end on it.  Fewer, and the run would price yesterday under today's name.
LIVE_WINDOW_DAYS = 10
PUBLISHED_SHARE_REQUIRED = 0.9
# A close more than five times the one before, or under a fifth of it, is a price no market made
# in a day without a corporate action the file should already have adjusted for.
LARGEST_DAILY_RATIO = 5.0
TAIL_BYTES = 8192

# The record's settings, from `Config/.env` unless a flag overrides them.
DEFAULT_INPUT = "provider"
DEFAULT_SINKS = "local"
EXIT_CLEAN = 0
EXIT_FAILED = 2
EXIT_FLAGGED = 1


def book_tables(
    number: int,
    answer: dict[str, object],
    freeze: dict[str, object],
    as_of: "pandas.Timestamp",
    status: str,
) -> "dict[str, pandas.DataFrame]":
    """
    The six tables of one book's day, from what its frozen run returned: the engine's values and
    statistics as the engine gave them, and nothing computed here.
    """
    book = f"Paper_Trading_{number}"
    performance = []
    statistics = []

    for name, priced in answer["priced"].items():
        if not priced.get("success"):
            continue

        portfolio, window, cost_row = name.split(" | ")
        series = "book" if portfolio == answer["rule"] else "control"
        register = priced["register"]
        performance.extend(
            {
                "book": book,
                "window": window,
                "series": series,
                "cost_row": cost_row,
                "date": pandas.Timestamp(date),
                "value": float(row["Total_Portfolio_Value"]),
                "daily_return": float(row["Returns"]),
            }
            for date, row in register.iterrows()
        )
        statistics.extend(
            {
                "book": book,
                "as_of": as_of,
                "window": window,
                "series": series,
                "cost_row": cost_row,
                "statistic": statistic,
                "value": float(value),
            }
            for statistic, value in priced["portfolio_stats"].items()
            if _is_number(value)
        )

        if series != "book":
            continue

        # A benchmark file behind the day leaves the engine no value for the days past its end:
        # those days are left out, and the flag for the file behind the day says why.
        for identifier, values in priced["benchmark_values"].items():
            performance.extend(
                {
                    "book": book,
                    "window": window,
                    "series": f"benchmark {identifier}",
                    "cost_row": cost_row,
                    "date": pandas.Timestamp(row["date_column"]),
                    "value": float(row["bench_value"]),
                    "daily_return": _number_or_missing(row["daily_return"]),
                }
                for _, row in values.iterrows()
                if _is_number(row["bench_value"])
            )

    books = answer["books_in_force"].assign(
        book=book,
        as_of=as_of,
    )
    diagnostics = answer["diagnostics"].assign(book=book)
    flags = pandas.DataFrame([
        {
            "book": book,
            "as_of": as_of,
            "kind": flag["kind"],
            "detail": flag["detail"],
        }
        for flag in answer["flags"]
    ])
    runs = pandas.DataFrame([{
        "book": book,
        "as_of": as_of,
        "commit": freeze["commit"],
        "status": status,
        "summary": answer["summary"],
        "manifest": json.dumps(
            freeze["frozen_files"],
            sort_keys=True,
        ),
    }])

    return {
        "books": books,
        "diagnostics": diagnostics,
        "flags": flags,
        "performance": pandas.DataFrame(performance),
        "runs": runs,
        "statistics": pandas.DataFrame(statistics),
    }


def check_newest_day(
    directory: "pathlib.Path",
    as_of: "pandas.Timestamp",
) -> "dict[str, list[str]]":
    """
    The checks of the newest day, read from the last two rows of each file: what stops every book,
    and what is only flagged.

    A close on the day with no fill price, a close that moved more than a price can in a day, or a
    day the provider has not published -- fewer than nine in ten of the live listings ending on it
    -- stops every book.  The cash rate, the benchmark and the index further behind the day than
    each is allowed are flags.
    """
    stops = []
    lags = []
    live_dates = []

    for path in sorted(directory.glob("*.csv")):
        tail = _last_rows(path)

        if tail.empty:
            stops.append(f"{path.stem}: the file has no rows")

            continue

        last_date = pandas.Timestamp(tail[DATE_COLUMN].iloc[-1])

        if path.stem in LAG_ALLOWED_DAYS:
            behind = (as_of - last_date).days

            if behind > LAG_ALLOWED_DAYS[path.stem]:
                last_day = last_date.date()
                lags.append(f"{path.stem} ends on {last_day}, {behind} days behind {as_of.date()}")

            continue

        if (as_of - last_date).days <= LIVE_WINDOW_DAYS:
            live_dates.append(last_date)

        if last_date != as_of or CLOSE_COLUMN not in tail.columns:
            continue

        close = tail[CLOSE_COLUMN].astype(float)

        if pandas.notna(close.iloc[-1]) and pandas.isna(tail[FILL_COLUMN].iloc[-1]):
            stops.append(f"{path.stem}: a close on {as_of.date()} with no fill price")

        if len(close) > 1 and close.iloc[-2] > 0 and pandas.notna(close.iloc[-1]):
            ratio = float(close.iloc[-1] / close.iloc[-2])

            if ratio > LARGEST_DAILY_RATIO or ratio < 1.0 / LARGEST_DAILY_RATIO:
                stops.append(f"{path.stem}: the close moved {ratio:.2f} times on {as_of.date()}")

    published = sum(
        1
        for date in live_dates
        if date == as_of
    )

    if len(live_dates) == 0 or published < PUBLISHED_SHARE_REQUIRED * len(live_dates):
        live_count = len(live_dates)
        day = as_of.date()
        stops.append(" ".join([
            f"{published} of {live_count} live listings end on {day}:",
            "the provider has not published the day",
        ]))

    return {
        "lags": lags,
        "stops": stops,
    }


def frozen_input_problems(
    number: int,
    freeze: dict[str, object],
) -> list[str]:
    """
    Every frozen file missing or changed, and every shared input that no longer matches the freeze.

    The Curator's calculations and version are shared by every book: a book frozen on others stops.
    """
    book_directory = PAPER_DIRECTORY / f"Paper_Trading_{number}"
    problems = []

    for path, expected in freeze["frozen_files"].items():
        frozen = book_directory / path

        if not frozen.is_file():
            problems.append(f"{path} is missing")
        elif _file_hash(frozen) != expected:
            problems.append(f"{path} changed since the freeze")

    for path, expected in freeze["shared_inputs"].items():
        if _file_hash(REPOSITORY_DIRECTORY / path) != expected:
            problems.append(f"the shared input {path} changed since the freeze")

    rule_path = REPOSITORY_DIRECTORY / str(freeze["rule"])

    if _file_hash(rule_path) != freeze["rule_hash"]:
        problems.append(f"the rule {freeze['rule']} changed since the freeze")

    frozen_version = freeze["libraries"].get(CURATOR_LIBRARY)
    installed = _installed_version(CURATOR_LIBRARY)

    if installed != frozen_version:
        problems.append(f"the Data Curator is {installed}, frozen on {frozen_version}")

    return problems


def library_changes(
    freeze: dict[str, object],
) -> list[str]:
    """
    Every library but the Curator whose installed version is not the one frozen: a flag, not a
    stop, because an engine upgrade reprices the record and what it moves shows as restatements.
    """
    changes = []

    for library, frozen_version in freeze["libraries"].items():
        installed = _installed_version(library)

        if library != CURATOR_LIBRARY and installed != frozen_version:
            changes.append(f"{library} is {installed}, frozen on {frozen_version}")

    return changes


def link_inputs(
    number: int,
) -> int:
    """
    Link the shared raw files and the drop zones into the book's folder, fresh each day; the count
    of raw files linked.

    Hard links cost no disk and no copy; each is made anew, so a file the refresh replaced is
    never read through a stale link.
    """
    book_curator = PAPER_DIRECTORY / f"Paper_Trading_{number}" / "Data" / "Curator"
    linked = _link_folder(
        RAW_DIRECTORY,
        book_curator / "Time_Series",
    )

    for zone in DROP_ZONES:
        source = REPOSITORY_DIRECTORY / "Data" / "Curator" / zone

        if source.is_dir():
            _link_folder(
                source,
                book_curator / zone,
            )

    return linked


def main() -> int:
    """
    One day's run over every book: the lock, the refresh, the checks, each book, the record.

    Whatever raises is a failed day, exit 2, with its traceback in the day's log.
    """
    arguments = parse_arguments()

    try:
        as_of = pandas.Timestamp(datetime.date.fromisoformat(arguments.as_of))
    except ValueError:
        print(f"--as-of {arguments.as_of!r} is not an ISO date")

        return EXIT_FAILED

    logger = _day_logger(as_of)

    if not _take_lock(logger):

        return EXIT_FAILED

    try:
        exit_code = run_day(
            arguments,
            as_of,
            logger,
        )
    except Exception:  # noqa: BLE001 - every failure is a failed day, never a flagged one
        logger.error("the day failed:\n%s", traceback.format_exc())
        exit_code = EXIT_FAILED
    finally:
        LOCK_PATH.unlink(missing_ok=True)

    logger.info("exit %s", exit_code)

    return exit_code


def parse_arguments() -> "argparse.Namespace":
    """The run's flags; the ones about the record override `Config/.env` for this run."""
    parser = argparse.ArgumentParser(description="Run every book on paper for one day.")
    parser.add_argument(
        "--as-of",
        default=datetime.date.today().isoformat(),
        help="the day to run, ISO; today when omitted",
    )
    parser.add_argument(
        "--book",
        type=int,
        default=0,
        help="run one book, by its number; every book in BOOKS when omitted",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="refresh, check, run and price everything, and write no record",
    )
    parser.add_argument(
        "--input",
        default="",
        help="provider or database, for this run",
    )
    parser.add_argument(
        "--sinks",
        default="",
        help="local, database or local,database, for this run",
    )
    parser.add_argument(
        "--skip-refresh",
        action="store_true",
        help="read the shared raw files as they are, without refreshing them",
    )

    return parser.parse_args()


def refresh(
    as_of: "pandas.Timestamp",
    source: str,
    database: str,
    logger: "logging.Logger",
) -> None:
    """
    Refresh the shared raw files to the day, from the provider or from the published database.

    The first refresh from the provider starts from a copy of the experiments' files, so a
    delisted listing whose history no longer moves is never fetched again.
    """
    if source == "database":
        written = record.download_market_data(
            database,
            RAW_DIRECTORY,
        )
        logger.info("read %s price files from the database", written)

        return

    if source != "provider":
        message = f"unknown input {source!r}: provider or database"

        raise ValueError(message)

    if not RAW_DIRECTORY.is_dir():
        logger.info("first refresh: copying the experiments' raw files")
        shutil.copytree(
            EXPERIMENT_RAW_DIRECTORY,
            RAW_DIRECTORY,
        )

        for name in ("fetched_through.json", "fetch_outcomes.json"):
            shutil.copy2(
                EXPERIMENT_RAW_DIRECTORY.parent / name,
                RAW_DIRECTORY.parent / name,
            )

    environment = {
        **os.environ,
        "CURATOR_OUTPUT_DIRECTORY": str(RAW_DIRECTORY),
    }
    completed = subprocess.run(
        [
            sys.executable,
            str(CURATOR_SCRIPT),
            "--end-date",
            as_of.date().isoformat(),
        ],
        cwd=REPOSITORY_DIRECTORY,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )
    logger.info("curator output:\n%s", completed.stdout[-4000:])

    if completed.returncode != 0:
        curator_errors = completed.stderr[-4000:]
        curator_message = f"the curator returned {completed.returncode}:\n{curator_errors}"

        raise RuntimeError(curator_message)


def run_book(
    number: int,
    as_of: "pandas.Timestamp",
    logger: "logging.Logger",
) -> dict[str, object]:
    """
    Run one frozen book for the day in a process of its own, so its frozen modules never meet
    another book's, and hand back its answer.
    """
    book_directory = PAPER_DIRECTORY / f"Paper_Trading_{number}"
    freeze = json.loads((book_directory / "FREEZE.json").read_text(encoding="utf-8"))
    answer_path = book_directory / f"answer_{as_of.date().isoformat()}.pkl"
    completed = subprocess.run(
        [
            sys.executable,
            str(book_directory / f"paper_trading_{number}.py"),
            "--as-of",
            as_of.date().isoformat(),
            "--freeze-date",
            str(freeze["freeze_date"]),
            "--output",
            str(answer_path),
        ],
        cwd=book_directory,
        capture_output=True,
        text=True,
        check=False,
    )
    logger.info(
        "Paper_Trading_%s output:\n%s",
        number,
        completed.stdout[-4000:],
    )

    if completed.returncode != 0:
        message = f"Paper_Trading_{number} returned {completed.returncode}:\n{completed.stderr}"

        raise RuntimeError(message)

    answer = pickle.loads(answer_path.read_bytes())  # noqa: S301 - written by the frozen book
    answer_path.unlink()

    return answer


def run_day(
    arguments: "argparse.Namespace",
    as_of: "pandas.Timestamp",
    logger: "logging.Logger",
) -> int:
    """The day itself, under the lock: what `main` runs, and the exit code it returns."""
    dotenv.load_dotenv(
        ENVIRONMENT_PATH,
        override=False,
    )
    source = arguments.input or os.environ.get("PAPER_TRADING_INPUT", DEFAULT_INPUT)
    sinks_text = arguments.sinks or os.environ.get("PAPER_TRADING_SINKS", DEFAULT_SINKS)
    sinks = tuple(
        sink.strip()
        for sink in sinks_text.split(",")
        if sink.strip()
    )
    database = os.environ.get("PAPER_TRADING_DATABASE", "") or str(record.DEFAULT_DATABASE)
    publish_text = os.environ.get("PAPER_TRADING_PUBLISH_DATA", "false")
    publish = publish_text.strip().lower() == "true"
    books = (arguments.book,) if arguments.book else BOOKS
    logger.info(
        "as of %s; input %s; sinks %s; dry run %s",
        as_of.date(),
        source,
        sinks,
        arguments.dry_run,
    )

    if not arguments.skip_refresh:
        refresh(
            as_of,
            source,
            database,
            logger,
        )

        if publish and "database" in sinks and not arguments.dry_run:
            rows = record.publish_market_data(
                database,
                RAW_DIRECTORY,
            )
            logger.info("published %s rows of market data", rows)

    checks = check_newest_day(
        RAW_DIRECTORY,
        as_of,
    )

    for lag in checks["lags"]:
        logger.warning("input behind the day: %s", lag)

    if len(checks["stops"]) > 0:
        logger.error("the newest day failed its checks; no book runs:\n%s",
                     "\n".join(checks["stops"]))

        return EXIT_FAILED

    book_codes = [
        run_one(
            number,
            as_of,
            checks,
            sinks,
            database,
            arguments.dry_run,
            logger,
        )
        for number in books
    ]

    if EXIT_FAILED in book_codes:

        return EXIT_FAILED

    if EXIT_FLAGGED in book_codes or len(checks["lags"]) > 0:

        return EXIT_FLAGGED

    return EXIT_CLEAN


def run_one(
    number: int,
    as_of: "pandas.Timestamp",
    checks: "dict[str, list[str]]",
    sinks: tuple[str, ...],
    database: str,
    dry_run: bool,
    logger: "logging.Logger",
) -> int:
    """One book's day: its frozen inputs checked, its inputs linked, its run, its record."""
    freeze_path = PAPER_DIRECTORY / f"Paper_Trading_{number}" / "FREEZE.json"

    if not freeze_path.is_file():
        logger.error("Paper_Trading_%s has no FREEZE.json: run promote.py first", number)

        return EXIT_FAILED

    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    problems = frozen_input_problems(
        number,
        freeze,
    )

    if len(problems) > 0:
        logger.error(
            "Paper_Trading_%s: unfrozen-input; the book does not run:\n%s",
            number,
            "\n".join(problems),
        )

        if not dry_run:
            record.write_record(
                _stopped_tables(
                    number,
                    as_of,
                    freeze,
                    problems,
                ),
                as_of,
                sinks,
                database,
            )

        return EXIT_FAILED

    linked = link_inputs(number)
    logger.info(
        "Paper_Trading_%s: %s raw files linked",
        number,
        linked,
    )
    answer = run_book(
        number,
        as_of,
        logger,
    )
    flags = [
        *answer["flags"],
        *(
            {
                "kind": "input behind the day",
                "detail": lag,
            }
            for lag in checks["lags"]
        ),
        *(
            {
                "kind": "library changed",
                "detail": change,
            }
            for change in library_changes(freeze)
        ),
    ]
    status = "flagged" if len(flags) > 0 else "clean"
    tables = book_tables(
        number,
        {**answer, "flags": flags},
        freeze,
        as_of,
        status,
    )
    logger.info(
        "Paper_Trading_%s: %s",
        number,
        answer["summary"],
    )

    for flag in flags:
        logger.warning(
            "Paper_Trading_%s flag, %s: %s",
            number,
            flag["kind"],
            flag["detail"],
        )

    if dry_run:
        logger.info("dry run: no record written")
    else:
        restatements = record.write_record(
            tables,
            as_of,
            sinks,
            database,
        )
        status_after = "flagged" if len(restatements) > 0 else status
        logger.info(
            "Paper_Trading_%s: record written, %s restatements",
            number,
            len(restatements),
        )

        if status_after == "flagged":

            return EXIT_FLAGGED

    return EXIT_FLAGGED if status == "flagged" else EXIT_CLEAN


def _day_logger(
    as_of: "pandas.Timestamp",
) -> "logging.Logger":
    """The day's logger: to the screen and to a file of its own in `Paper_Trading/Logs/`."""
    LOG_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    logger = logging.getLogger("daily_update")
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    file_handler = logging.FileHandler(
        LOG_DIRECTORY / f"daily_update_{as_of.date().isoformat()}_{stamp}.log",
        encoding="utf-8",
    )
    screen_handler = logging.StreamHandler(sys.stdout)

    for handler in (file_handler, screen_handler):
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


def _file_hash(
    path: "pathlib.Path",
) -> str:
    """The SHA-256 of a file, as `promote.py` wrote it into `FREEZE.json`; empty when missing."""
    if not path.is_file():

        return ""

    digest = hashlib.sha256(path.read_bytes())

    return digest.hexdigest()


def _installed_version(
    library: str,
) -> str:
    """A library's installed version, or `missing`."""
    try:

        return importlib.metadata.version(library)
    except importlib.metadata.PackageNotFoundError:

        return "missing"


def _is_number(
    value: object,
) -> bool:
    """Whether an engine statistic is a number the record can hold, not a date or a label."""
    try:
        float(value)
    except (TypeError, ValueError):

        return False

    return not isinstance(value, (pandas.Timestamp, datetime.date))


def _last_rows(
    path: "pathlib.Path",
) -> "pandas.DataFrame":
    """A CSV's header and its last two rows, read from the file's end without reading it whole."""
    with path.open("rb") as handle:
        header = handle.readline()
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        tail_start = max(size - TAIL_BYTES, len(header))
        handle.seek(tail_start)
        tail_text = handle.read().decode("utf-8", errors="replace")

    # A seek into the middle of the file lands inside a row, which is dropped; a small file is read
    # from just after its header, so its first row is whole and kept.
    tail_lines = tail_text.splitlines()
    whole_rows = tail_lines if tail_start == len(header) else tail_lines[1:]
    rows = [
        line
        for line in whole_rows
        if line.strip()
    ]

    if len(rows) == 0:

        return pandas.DataFrame()

    text = "\n".join([
        header.decode("utf-8").strip(),
        *rows[-2:],
    ])

    return pandas.read_csv(io.StringIO(text))


def _link_folder(
    source: "pathlib.Path",
    target: "pathlib.Path",
) -> int:
    """Hard-link every file under `source` into `target`, emptied first; the count linked."""
    if target.exists():
        shutil.rmtree(target)

    shutil.copytree(
        source,
        target,
        copy_function=os.link,
    )
    files = [
        path
        for path in target.rglob("*")
        if path.is_file()
    ]

    return len(files)


def _number_or_missing(
    value: object,
) -> float:
    """A value the engine left empty -- the first day's return, say -- as a missing number."""
    if _is_number(value):

        return float(value)

    return float("nan")


def _stopped_tables(
    number: int,
    as_of: "pandas.Timestamp",
    freeze: dict[str, object],
    problems: list[str],
) -> "dict[str, pandas.DataFrame]":
    """The record of a day a book did not run: its run row and an `unfrozen-input` flag each."""
    book = f"Paper_Trading_{number}"
    empty = {
        name: pandas.DataFrame(columns=list(keys))
        for name, keys in record.KEYS.items()
    }
    runs = pandas.DataFrame([{
        "book": book,
        "as_of": as_of,
        "commit": freeze["commit"],
        "status": "unfrozen-input",
        "summary": "the book did not run",
        "manifest": "",
    }])
    flags = pandas.DataFrame([
        {
            "book": book,
            "as_of": as_of,
            "kind": "unfrozen-input",
            "detail": problem,
        }
        for problem in problems
    ])

    return {
        **empty,
        "flags": flags,
        "runs": runs,
    }


def _take_lock(
    logger: "logging.Logger",
) -> bool:
    """
    Take the lock, or say why not: a lock a killed run left for twelve hours is removed, and the
    log says so.  The lock file is created only if absent, in one step, so two runs started
    together cannot both take it.
    """
    if LOCK_PATH.exists():
        age = time.time() - LOCK_PATH.stat().st_mtime

        if age < LOCK_STALE_SECONDS:
            logger.error("another run holds the lock, %.0f minutes old", age / 60)

            return False

        logger.warning("removed a lock a killed run left %.1f hours ago", age / 3600)
        LOCK_PATH.unlink()

    try:
        descriptor = os.open(
            LOCK_PATH,
            os.O_CREAT | os.O_EXCL | os.O_WRONLY,
        )
    except FileExistsError:
        logger.error("another run took the lock first")

        return False

    os.write(
        descriptor,
        f"{os.getpid()}\n".encode(),
    )
    os.close(descriptor)

    return True


if __name__ == "__main__":
    sys.exit(main())

# --- example: end ---
