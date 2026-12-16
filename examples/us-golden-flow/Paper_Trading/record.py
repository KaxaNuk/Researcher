"""
The paper-trading record -- step 7 of 8.  Where each run of `daily_update.py` writes what it saw,
and the one place that decides how a record is kept: in files, in a database, or both.

In plain words: a paper book's history is evidence only if nobody can quietly rewrite it.  Every
row is keyed, so a second run of the same day replaces that day's rows instead of adding to them,
and a past value the engine now prices differently is flagged as a restatement, never overwritten.

Six tables, each keyed by the columns named here:

    runs         book, as_of                              the commit, the status, the manifest
    books        book, as_of, series, identifier          the target weights in force that day
    performance  book, window, series, date               the engine's daily value and return
    statistics   book, as_of, window, series, statistic   the engine's summary figures
    diagnostics  book, date, measure                      what the book looked like that day
    flags        book, as_of, kind, detail                everything outside its band, every
                                                          failed check, every restatement

`window` is `whole`, from the experiment's first day, `after_window`, from the day after its last,
or `since_freeze`, from the day the book was frozen; `series` is `book`, `control` or `benchmark`.

Two sinks, chosen in `Config/.env` by `PAPER_TRADING_SINKS`: `local` writes the tables as CSV files
under `Paper_Trading/Record/`, and `database` writes them to the DuckDB database that
`PAPER_TRADING_DATABASE` names -- a file, or a PostgreSQL server reached through DuckDB's
`postgres` extension, written `postgres:<connection string>`.  A local record is not regenerable:
the provider restates its history, so a day's inputs cannot be fetched again as they were.  Local
alone is not a backup.

With `PAPER_TRADING_PUBLISH_DATA`, the refreshed price files go into the database too, as the
table `market_data`, so a machine with `PAPER_TRADING_INPUT=database` runs every book from them
without a download or a data key.

Nothing here computes a performance figure: `performance` and `statistics` hold what the engine
returned, and nothing else.
"""

# --- example: begin ---

# What US-Golden-Flow's copy of this file does. The docstring above is the template's, kept as
# it is; where the two differ, this is what the code below does.
#
# A performance row keeps the value it was first written with and, beside it, the latest value the
# engine priced; a restatement is the latest moving, flagged once on the day it moves.
#
# `window` is `whole`, from the experiment's first day, `after_window`, from the day after its last,
# or `since_freeze`, from the day the book was frozen; `series` is `book`, `control` or `benchmark`.
# Every performance and statistics row also carries `cost_row`, the cost model it was priced at, so
# the key of each reads that column too.
#
# Nothing here computes a performance figure: `performance` and `statistics` hold what the engine
# returned, and nothing else.  The connection string is never printed.

import contextlib
import os
import pathlib
import typing

import duckdb
import numpy
import pandas

__all__ = [
    "KEYS",
    "MARKET_DATA_TABLE",
    "download_market_data",
    "publish_market_data",
    "read_table",
    "shaped",
    "write_record",
]

RECORD_DIRECTORY = pathlib.Path(__file__).resolve().parent / "Record"
DEFAULT_DATABASE = pathlib.Path(__file__).resolve().parent / "paper_trading.duckdb"
POSTGRES_PREFIX = "postgres:"
ATTACHED_NAME = "paper_record"
MARKET_DATA_TABLE = "market_data"
IDENTIFIER_COLUMN = "main_identifier"

KEYS = {
    "books": (
        "book",
        "as_of",
        "series",
        "identifier",
    ),
    "diagnostics": (
        "book",
        "date",
        "measure",
    ),
    "flags": (
        "book",
        "as_of",
        "kind",
        "detail",
    ),
    "performance": (
        "book",
        "window",
        "series",
        "cost_row",
        "date",
    ),
    "runs": (
        "book",
        "as_of",
    ),
    "statistics": (
        "book",
        "as_of",
        "window",
        "series",
        "cost_row",
        "statistic",
    ),
}
# The rows a new run replaces: every row of the same book on the same day.
REPLACED_BY = {
    "books": (
        "book",
        "as_of",
    ),
    "diagnostics": (
        "book",
        "date",
    ),
    "flags": (
        "book",
        "as_of",
    ),
    "runs": (
        "book",
        "as_of",
    ),
    "statistics": (
        "book",
        "as_of",
    ),
}
# Every column of each table: the keys, then what each row holds.  A performance row keeps the value
# it was first written with and, beside it, the latest the engine priced, so a restatement is
# flagged once, on the day it appears, and the first value is never overwritten.
VALUE_COLUMNS = {
    "books": (
        "weight",
        "struck_on",
    ),
    "diagnostics": ("value",),
    "flags": (),
    "performance": (
        "value",
        "daily_return",
        "latest_value",
        "latest_daily_return",
    ),
    "runs": (
        "commit",
        "status",
        "summary",
        "manifest",
    ),
    "statistics": ("value",),
}
# Two engine values closer than this are the same value: the engine's arithmetic, not a change.
RESTATEMENT_TOLERANCE = 1e-6
DATE_COLUMNS = (
    "as_of",
    "date",
)


def download_market_data(
    database: str,
    directory: "pathlib.Path",
) -> int:
    """
    Write every identifier's series from the published `market_data` table into `directory`, one
    CSV a file, as the Curator writes them; the count of files written.
    """
    directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    with _connected(database) as connection:
        table = _qualified(
            database,
            MARKET_DATA_TABLE,
        )
        identifiers = connection.execute(
            f"SELECT DISTINCT {IDENTIFIER_COLUMN} FROM {table}",  # noqa: S608 - names, not input
        ).fetchall()

        for (identifier,) in identifiers:
            frame = connection.execute(
                f"SELECT * FROM {table} WHERE {IDENTIFIER_COLUMN} = ? ORDER BY m_date",  # noqa: S608
                [identifier],
            ).df()
            series = frame.drop(columns=[IDENTIFIER_COLUMN]).dropna(
                axis=1,
                how="all",
            )
            series.to_csv(
                directory / f"{identifier}.csv",
                index=False,
            )

    return len(identifiers)


def merge_performance(
    existing: "pandas.DataFrame",
    incoming: "pandas.DataFrame",
    as_of: "pandas.Timestamp",
) -> "dict[str, pandas.DataFrame]":
    """
    The performance table with a run's rows merged in, and one flag for each series restated.

    A row of the run's own day takes the run's values.  A row of another day the record already
    holds keeps the value it was first written with, and its latest value becomes the run's; when
    the run prices it differently from the latest, beyond the tolerance, that is a restatement --
    flagged once, on the day it appears, one flag a book, window, series and cost row, never an
    overwrite of the first value.  A row the run does not price, before or after the day, is kept.
    A row the record does not hold yet is added.
    """
    keys = list(KEYS["performance"])
    recorded = shaped(
        "performance",
        existing,
    )
    recorded_latest = recorded.assign(
        latest_value=recorded["latest_value"].fillna(recorded["value"]),
        latest_daily_return=recorded["latest_daily_return"].fillna(recorded["daily_return"]),
    )
    priced = shaped(
        "performance",
        incoming,
    )[[*keys, "value", "daily_return"]].rename(
        columns={
            "daily_return": "new_daily_return",
            "value": "new_value",
        },
    )
    joined = recorded_latest.merge(
        priced,
        on=keys,
        how="outer",
        indicator=True,
    )
    is_new = (joined["_merge"] == "right_only").to_numpy()
    is_today = (joined["_merge"] == "both").to_numpy() & (joined["date"] == as_of).to_numpy()
    is_repriced = (joined["_merge"] == "both").to_numpy() & ~is_today
    restated = is_repriced & (
        _moved(
            joined["new_value"],
            joined["latest_value"],
        ).to_numpy()
        | _moved(
            joined["new_daily_return"],
            joined["latest_daily_return"],
        ).to_numpy()
    )
    takes_run_value = is_new | is_today
    takes_run_latest = takes_run_value | is_repriced
    merged = joined[keys].assign(
        value=numpy.where(
            takes_run_value,
            joined["new_value"],
            joined["value"],
        ),
        daily_return=numpy.where(
            takes_run_value,
            joined["new_daily_return"],
            joined["daily_return"],
        ),
        latest_value=numpy.where(
            takes_run_latest,
            joined["new_value"],
            joined["latest_value"],
        ),
        latest_daily_return=numpy.where(
            takes_run_latest,
            joined["new_daily_return"],
            joined["latest_daily_return"],
        ),
    )

    return {
        "flags": restatement_flags(
            joined[restated],
            as_of,
        ),
        "performance": merged.sort_values(keys).reset_index(drop=True),
    }


def publish_market_data(
    database: str,
    directory: "pathlib.Path",
) -> int:
    """
    Replace the `market_data` table with every refreshed price file in `directory`, keyed by the
    identifier each file is named for; the count of rows published.
    """
    pattern = (directory / "*.csv").as_posix()

    with _connected(database) as connection:
        table = _qualified(
            database,
            MARKET_DATA_TABLE,
        )
        connection.execute(f"DROP TABLE IF EXISTS {table}")
        connection.execute(
            " ".join([
                f"CREATE TABLE {table} AS SELECT",
                f"regexp_extract(filename, '([^/\\\\]+)\\.csv$', 1) AS {IDENTIFIER_COLUMN}, *",
                "EXCLUDE (filename) FROM read_csv(?, filename = true, union_by_name = true)",
            ]),
            [pattern],
        )
        count = connection.execute(f"SELECT count(*) FROM {table}").fetchone()  # noqa: S608

    return int(count[0])


def read_table(
    name: str,
    sinks: tuple[str, ...],
    database: str,
) -> "pandas.DataFrame":
    """
    One table as the record holds it: from the database when it is a sink, else from the files.

    A table never written reads empty, with its key columns.
    """
    if "database" in sinks:
        with _connected(database) as connection:
            table = _qualified(
                database,
                name,
            )
            exists = connection.execute(
                "SELECT count(*) FROM duckdb_tables() WHERE table_name = ?",
                [name],
            ).fetchone()

            if int(exists[0]) > 0:
                frame = connection.execute(f"SELECT * FROM {table}").df()  # noqa: S608

                return _normalized_dates(frame)

        return shaped(
            name,
            pandas.DataFrame(),
        )

    path = RECORD_DIRECTORY / f"{name}.csv"

    if not path.is_file():

        return shaped(
            name,
            pandas.DataFrame(),
        )

    written = pandas.read_csv(path)

    return _normalized_dates(written)


def replace_rows(
    name: str,
    existing: "pandas.DataFrame",
    incoming: "pandas.DataFrame",
    book: str,
    as_of: "pandas.Timestamp",
) -> "pandas.DataFrame":
    """
    A keyed table with a run's rows in place of the rows of the same book and day, so a second run
    of a day replaces that day's rows instead of adding to them -- a day re-run with no flag clears
    the flags the first run wrote.
    """
    groups = list(REPLACED_BY[name])
    recorded = shaped(
        name,
        existing,
    )
    written = shaped(
        name,
        incoming,
    )
    run_day = pandas.DataFrame([{
        "as_of": as_of,
        "book": book,
    }])
    replaced_by_run = written[groups].drop_duplicates()
    replaced = (
        pandas.concat(
            [
                replaced_by_run,
                run_day[groups],
            ],
            ignore_index=True,
        ).drop_duplicates()
        if groups == ["book", "as_of"]
        else replaced_by_run
    )
    marked = recorded.merge(
        replaced,
        on=groups,
        how="left",
        indicator=True,
    )
    kept = marked.loc[marked["_merge"] == "left_only", list(recorded.columns)]

    return pandas.concat(
        [
            kept,
            written,
        ],
        ignore_index=True,
    )


def restatement_flags(
    restated: "pandas.DataFrame",
    as_of: "pandas.Timestamp",
) -> "pandas.DataFrame":
    """
    One flag for each book, window, series and cost row whose past values the run priced anew:
    how many dates moved, the first, and the largest move in value.
    """
    if restated.empty:

        return shaped(
            "flags",
            pandas.DataFrame(),
        )

    groups = [
        "book",
        "window",
        "series",
        "cost_row",
    ]
    rows = []

    for (book, window, series, cost_row), group in restated.groupby(groups):
        moves = (group["new_value"] - group["latest_value"]).abs()
        first_timestamp = pandas.Timestamp(group["date"].min())
        first_date = first_timestamp.date()
        detail = " ".join([
            f"{window} {series} {cost_row}: {len(group)} past dates repriced,",
            f"the first {first_date}, the largest move {float(moves.max()):.2f} in value",
        ])
        rows.append({
            "book": book,
            "as_of": as_of,
            "kind": "restatement",
            "detail": detail,
        })

    return shaped(
        "flags",
        pandas.DataFrame(rows),
    )


def shaped(
    name: str,
    frame: "pandas.DataFrame",
) -> "pandas.DataFrame":
    """
    A table with exactly its columns, in order, its dates as timestamps: an empty run writes a
    header the next run can read, and two frames of one table always line up.
    """
    columns = [
        *KEYS[name],
        *VALUE_COLUMNS[name],
    ]
    text_keys = {
        column: "object"
        for column in KEYS[name]
        if column not in DATE_COLUMNS
    }
    ordered = frame.reindex(columns=columns).astype(text_keys)

    return _normalized_dates(ordered)


def write_record(
    tables: "dict[str, pandas.DataFrame]",
    as_of: "pandas.Timestamp",
    sinks: tuple[str, ...],
    database: str,
) -> "pandas.DataFrame":
    """
    Merge one run's tables into the record and write it to every sink; the restatement flags.

    The merged tables are read from the database when it is a sink, so the database is the source
    of truth when both are on.  The restatements are added to the run's flags before they are
    written, so the record carries them as it carries any flag.  `tables["runs"]` names the book.
    """
    book = str(tables["runs"]["book"].iloc[0])
    performance = merge_performance(
        read_table(
            "performance",
            sinks,
            database,
        ),
        tables["performance"],
        as_of,
    )
    every_flag = pandas.concat(
        [
            shaped(
                "flags",
                tables["flags"],
            ),
            performance["flags"],
        ],
        ignore_index=True,
    )
    merged = {"performance": performance["performance"]}

    for name in REPLACED_BY:
        incoming = every_flag if name == "flags" else tables[name]
        merged[name] = replace_rows(
            name,
            read_table(
                name,
                sinks,
                database,
            ),
            incoming,
            book,
            as_of,
        )

    for sink in sinks:
        _write_sink(
            sink,
            merged,
            database,
        )

    return performance["flags"]


@contextlib.contextmanager
def _connected(
    database: str,
) -> "typing.Iterator[duckdb.DuckDBPyConnection]":
    """
    A DuckDB connection to the record's database: a file, or a PostgreSQL server attached through
    the `postgres` extension under one name.

    A server that refuses the attachment is reported without its connection string, which holds
    a password and never reaches a log.
    """
    if database.startswith(POSTGRES_PREFIX):
        connection = duckdb.connect()
        connection.execute("INSTALL postgres")
        connection.execute("LOAD postgres")

        try:
            connection.execute(
                f"ATTACH '{database[len(POSTGRES_PREFIX):]}' AS {ATTACHED_NAME} (TYPE postgres)",
            )
        except duckdb.Error:
            connection.close()
            attach_message = "the PostgreSQL database PAPER_TRADING_DATABASE names refused"

            raise ConnectionError(attach_message) from None
    else:
        target = pathlib.Path(database)
        target.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        connection = duckdb.connect(str(target))

    try:
        yield connection
    finally:
        connection.close()


def _moved(
    current: "pandas.Series",
    recorded: "pandas.Series",
) -> "pandas.Series":
    """Whether each value the engine returns now differs from the recorded one, past tolerance."""
    current_values = current.astype(float)
    recorded_values = recorded.astype(float)
    difference = (current_values - recorded_values).abs()
    scale = recorded_values.abs().clip(lower=1.0)

    return difference > RESTATEMENT_TOLERANCE * scale


def _normalized_dates(
    frame: "pandas.DataFrame",
) -> "pandas.DataFrame":
    """The frame with its `date` and `as_of` columns as timestamps, so keys compare as written."""
    normalized = frame.copy()

    for column in DATE_COLUMNS:
        if column in normalized.columns:
            normalized[column] = pandas.to_datetime(normalized[column])

    return normalized


def _qualified(
    database: str,
    name: str,
) -> str:
    """A table's name as the connection reads it: inside the attached server, or as it is."""
    if database.startswith(POSTGRES_PREFIX):

        return f"{ATTACHED_NAME}.{name}"

    return name


def _write_sink(
    sink: str,
    tables: "dict[str, pandas.DataFrame]",
    database: str,
) -> None:
    """
    Write every merged table to one sink, whole, so a crash part way leaves the record as it was:
    `local` writes each CSV beside its file and renames it over, `database` replaces every table
    inside one transaction.
    """
    if sink == "local":
        RECORD_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True,
        )

        for name, frame in tables.items():
            final_path = RECORD_DIRECTORY / f"{name}.csv"
            partial_path = RECORD_DIRECTORY / f"{name}.csv.partial"
            frame.to_csv(
                partial_path,
                index=False,
            )
            os.replace(
                partial_path,
                final_path,
            )

        return

    if sink != "database":
        message = f"unknown sink {sink!r}: local or database"

        raise ValueError(message)

    with _connected(database) as connection:
        connection.execute("BEGIN TRANSACTION")

        try:
            for name, frame in tables.items():
                table = _qualified(
                    database,
                    name,
                )
                connection.register(
                    "incoming_frame",
                    frame,
                )
                connection.execute(f"DROP TABLE IF EXISTS {table}")
                connection.execute(f"CREATE TABLE {table} AS SELECT * FROM incoming_frame")  # noqa: S608
                connection.unregister("incoming_frame")
        except duckdb.Error:
            connection.execute("ROLLBACK")

            raise

        connection.execute("COMMIT")

# --- example: end ---
