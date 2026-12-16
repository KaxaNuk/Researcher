"""
Time series -- step 3 of 8: how every per-security file is stored, and the one way it is read.

In plain words: every price file is a CSV, read and written with PyArrow in one schema.  It is the
format the KaxaNuk app, the Backtest Engine and a spreadsheet all read, so each folder is the one
copy of its data every reader shares, curated and refined alike.

Runs inside every stage that touches a per-security file: `Data/curator.py`, `Data/refinery.py`,
the universe and analyzer notebooks, and the experiments' seams.  Each imports it from `Data/`, a
folder rather than a package, so each puts `Data/` on the import path first.

What is expected here:

- One schema for every file: the date as `date32`, every other numeric column as `float64`, and a
  text column -- an identifier, a `current_*` classification -- kept as text.  The Data Curator can
  write a provider's prices as decimals whose precision changes from file to file, and its volume
  as integers; read as they come, two files would not stack, and the engine and pandas would each
  read them their own way.  So every file the Curator writes is rewritten in the shared schema
  before anything reads it.  A decimal cast to `float64` is the same number a CSV of it parsed to.
- One place that names a file and its format, `<identifier>.csv`, so no caller says which it reads.
- Read only the columns asked for, checked against the CSV's header first.  A file
  of eighteen columns read for two is the difference between a step that loads a quarter of a
  century in seconds and one that loads it in minutes.  A caller stacking many files stacks them as
  Arrow tables and converts to pandas once.
- Name a missing column in the error, before anything is read.

It produces nothing of its own: it is how `Data/Curator/Time_Series/` and
`Data/Refinery/Time_Series/` are written and read.

It prevents two stages reading the same file two ways, two copies of the same prices in two
formats, and a step that parses every column to use two.
"""

# --- example: begin ---

# What US-Golden-Flow's copy of this file does. The docstring above is the template's, kept as
# it is; where the two differ, this is what the code below does.
#
# In plain words: every price file is a CSV, read and written with PyArrow in one schema -- the
# format the KaxaNuk app, the Backtest Engine and a person with a spreadsheet all read, curated and
# refined alike (the owner's word of 2026-12-14).
#
# Runs inside every stage that touches a per-security file: `Data/curator.py`, `Data/refinery.py`,
# the universe and analyzer notebooks, and the experiments' seams, including the engine, which reads
# the curated files itself.
#
# - One schema for every file: the date as `date32`, every other column as `float64`.  The Data
#   Curator writes Sharadar's prices as decimals whose precision changes from file to file; read as
#   they come, two files would not stack, and the engine and pandas would each read them their own
#   way.
# - Read only the columns asked for: a CSV is parsed for those alone.
#
# It produces nothing of its own: it is how `Data/Curator/Time_Series/` and
# `Data/Refinery/Time_Series/` are written and read.  It prevents two stages reading the same file
# two ways.

import pathlib

import pandas
import pyarrow
import pyarrow.compute
import pyarrow.csv

__all__ = [
    "CSV_SUFFIX",
    "DATE_COLUMN",
    "normalize_file",
    "path_for",
    "read_column_names",
    "read_frame",
    "read_table",
    "write_frame",
]

# Every stage's format: the one the KaxaNuk app and the Backtest Engine read.
CSV_SUFFIX = ".csv"
DATE_COLUMN = "m_date"
# The column types read as `float64`: decimals and integers as the Curator writes them, floats, and
# a column with no value at all, which PyArrow types as null.
NUMERIC_TYPES = (
    pyarrow.types.is_decimal,
    pyarrow.types.is_floating,
    pyarrow.types.is_integer,
    pyarrow.types.is_null,
)


def normalize_file(
    path: "pathlib.Path",
) -> None:
    """
    Rewrite one file in the shared schema: the date as `date32`, every other column as `float64`.

    The Data Curator writes Sharadar's prices as decimals of the precision each file needs and its
    volume as integers, so this is the step that makes two of its files stack.
    """
    table = read_table(path)
    _write_table(
        table,
        path,
    )


def path_for(
    directory: "pathlib.Path",
    identifier: str,
) -> "pathlib.Path":
    """
    The file that holds one identifier's series in a directory.
    """

    return directory / f"{identifier}{CSV_SUFFIX}"


def read_column_names(
    path: "pathlib.Path",
) -> tuple[str, ...]:
    """
    A file's columns, from its header, without reading a row.
    """
    reader = pyarrow.csv.open_csv(path)
    names = tuple(reader.schema.names)
    reader.close()

    return names


def read_frame(
    path: "pathlib.Path",
    columns: tuple[str, ...] | None = None,
) -> "pandas.DataFrame":
    """
    Read a file, or only some of its columns, with the date as a pandas timestamp.

    A column the file does not carry is named in the error before any row is read.
    """
    table = read_table(
        path,
        columns,
    )

    return table.to_pandas()


def read_table(
    path: "pathlib.Path",
    columns: tuple[str, ...] | None = None,
) -> "pyarrow.Table":
    """
    Read a file, or only some of its columns, as a PyArrow table, the date as a timestamp.

    A caller stacking many files stacks the tables and converts once: converting every file to
    pandas on its own costs more than reading it.  A column the file does not carry is named in the
    error before any row is read.
    """
    if columns is not None:
        carried = read_column_names(path)
        missing = [
            column
            for column in columns
            if column not in carried
        ]

        if len(missing) > 0:
            message = f"{path.name} does not carry {missing}"

            raise KeyError(message)

    wanted = None if columns is None else list(columns)
    options = pyarrow.csv.ConvertOptions(include_columns=wanted)
    stored = pyarrow.csv.read_csv(
        path,
        convert_options=options,
    )
    table = _normalized(stored)

    if DATE_COLUMN not in table.column_names:

        return table

    position = table.column_names.index(DATE_COLUMN)
    timestamps = pyarrow.compute.cast(
        table.column(DATE_COLUMN),
        pyarrow.timestamp("ns"),
    )

    return table.set_column(
        position,
        DATE_COLUMN,
        timestamps,
    )


def write_frame(
    frame: "pandas.DataFrame",
    path: "pathlib.Path",
) -> None:
    """
    Write a frame in the shared schema, its index dropped.
    """
    table = pyarrow.Table.from_pandas(
        frame,
        preserve_index=False,
    )
    _write_table(
        table,
        path,
    )


def _normalized(
    table: "pyarrow.Table",
) -> "pyarrow.Table":
    """
    The same table with the date as `date32` and every other numeric column as `float64`.

    Text columns -- an identifier, a `current_*` classification -- are kept as they are.
    """
    columns = []

    for name, column in zip(table.column_names, table.columns):
        numeric = any(
            is_type(column.type)
            for is_type in NUMERIC_TYPES
        )

        if name == DATE_COLUMN:
            dated = pyarrow.compute.cast(
                column,
                pyarrow.date32(),
            )
            columns.append(dated)
        elif numeric:
            floats = pyarrow.compute.cast(
                column,
                pyarrow.float64(),
            )
            columns.append(floats)
        else:
            columns.append(column)

    return pyarrow.Table.from_arrays(
        columns,
        names=table.column_names,
    )


def _write_table(
    table: "pyarrow.Table",
    path: "pathlib.Path",
) -> None:
    """
    Write a table in the shared schema.
    """
    normalized = _normalized(table)
    pyarrow.csv.write_csv(
        normalized,
        path,
    )

# --- example: end ---
