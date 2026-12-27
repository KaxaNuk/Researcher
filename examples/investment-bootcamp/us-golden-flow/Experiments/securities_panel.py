"""
Securities panel -- steps 4 to 6 of 8, the first of four modules shared by every experiment.  It
turns the refined files into the matrices a rule is written against.

In plain words: one loader, so every experiment measures the same universe the same way.  A
notebook that reads the panel its own way has broken the comparison before the rule is written.

Runs inside an experiment notebook, after `Data/refinery.py` has written
`Data/Refinery/Time_Series/`.

What is expected here:

- Read every refined file for a security in `Universe/Investable_Universe.csv`, and only those --
  the cash proxy and the benchmarks sit in the Curator folder for the engine, not for the
  cross-section.
- Key positions by security, not by listing.  A point-in-time universe contains renamed securities
  -- two identifiers sharing one ISIN, each carrying part of the history -- and left alone they
  become two positions and a double-counted company at the changeover.  Stitch the legs; where two
  overlap on a date, the one still reporting later is the surviving listing.
- Pivot the long panel into one wide `dates x securities` matrix per column the notebook asks for:
  the signal, the mark price, the fill price, and whatever else the rule reads.  A matrix per input
  is what lets the whole rule be a handful of whole-matrix statements instead of a loop over files.
  Return every matrix on one calendar and one set of positions, so the rule combines them without
  aligning them first: a pivot drops any date on which a column is null for every security -- the
  first days of a moving average -- and two matrices then disagree about which days exist.
- Give every notebook the last day it may read: the window's end, or the day before the sealed
  period, `sealed_from` in `Universe/Window.csv`, unless the notebook's setup opens it, as a
  blueprint that opens the sealed period says.  A paper book trades after the window and reads
  every date.
- Name no strategy column.  The columns to load arrive as arguments from the notebook's setup cell.
  A signal declared here becomes every later experiment's default without anyone deciding it.
- Fail readably: a column the files do not carry is named in the error, not discovered inside a
  read.

It produces the matrices section 1 of every experiment notebook starts from, and nothing on disk.

It prevents two experiments that appear to disagree about a strategy when they only disagree
about how the panel was loaded.
"""

# --- example: begin ---

# What US-Golden-Flow's copy of this file does. The docstring above is the template's, kept as
# it is; where the two differ, this is what the code below does.
#
# Runs inside an experiment notebook, after `Data/curator.py` has written
# `Data/Curator/Time_Series/`. Experiment 1 reads the Curator alone, by the owner's decision of
# 2026-11-16: every signal it needs is a `c_*` column, each file already cut to its listing's dates.
# Experiment 2 reads the Refinery's folder as well, `REFINED_PANEL_DIRECTORY`, for its `r_*`
# columns.
#
# - Pivot the long panel into one wide `dates x securities` matrix per column the notebook asks for:
#   the signal, the mark price, the fill price, and whatever else the rule reads. A matrix per input
#   is what lets the whole rule be a handful of whole-matrix statements instead of a loop over
#   files.

import collections
import csv
import operator
import pathlib
import sys

import pandas
import pyarrow
import pyarrow.compute

# Every per-security file is read through the one module that writes it, in `Data/`.
DATA_DIRECTORY = pathlib.Path(__file__).parent.parent / "Data"
sys.path.insert(0, str(DATA_DIRECTORY))

import time_series  # noqa: E402 - the path above has to exist first

__all__ = [
    "classify_exits",
    "expand_to_identifiers",
    "last_readable_day",
    "load_matrices",
    "read_investable_identifiers",
    "read_position_keys",
    "read_sealed_from",
]

# Sharadar's actions table, the whole of it, cached by `Data/curator.py` under the date fetched.
ACTIONS_DIRECTORY = pathlib.Path(__file__).parent.parent / "Data" / "Curator" / "Actions"
# The actions that name an exit announced before it happens: every `acquisition*` row of the
# company bought -- `acquisitionof` is the buyer's row, and is not one -- and the two merger rows
# of the company merged away; and those that name an exit nobody announced.
ACQUISITION_PREFIX = "acquisition"
BUYER_ACTION = "acquisitionof"
MERGER_ACTIONS = frozenset({
    "mergerto",
    "spacmerger",
})
FAILURE_ACTIONS = frozenset({
    "bankruptcyliquidation",
    "regulatorydelisting",
})
# How far from a name's last price an action is read as the reason it stopped.
EXIT_WINDOW_DAYS = 30
DATE_COLUMN = "m_date"
IDENTIFIER_COLUMN = "main_identifier"
# The folders a panel is read from: the Curator's for Experiment 1, the Refinery's, with its `r_*`
# columns, for Experiment 2 and the Analyzer's study of it.
PANEL_DIRECTORY = pathlib.Path(__file__).parent.parent / "Data" / "Curator" / "Time_Series"
REFINED_PANEL_DIRECTORY = pathlib.Path(__file__).parent.parent / "Data" / "Refinery" / "Time_Series"
SECURITY_MASTER_PATH = pathlib.Path(__file__).parent.parent / "Universe" / "Security_Master.csv"
SEED_PATH = pathlib.Path(__file__).parent.parent / "Universe" / "Investable_Universe.csv"
# The window the universe notebook fixed, with its sealed period, `sealed_from`, empty for none.
WINDOW_PATH = pathlib.Path(__file__).parent.parent / "Universe" / "Window.csv"


def classify_exits(
    exits: "pandas.DataFrame",
) -> "pandas.DataFrame":
    """
    Why each name a book sold on its last priced day stopped trading, from Sharadar's actions.

    `exits` holds a `position` and its `last_day`.  An acquisition or a merger was announced
    before it closed, so selling on the last day used nothing the market did not know; a
    bankruptcy or a regulatory delisting was not, and there the sale escapes a day the book could
    not have escaped -- the hindsight an experiment discloses and measures.  An action inside
    `EXIT_WINDOW_DAYS` of the last day, on any listing of the position, names the reason; an
    acquisition wins over a failure when both appear, and a name with neither is "not named".
    """
    cached = sorted(ACTIONS_DIRECTORY.glob("sharadar_actions_*.csv"))

    if not cached:
        message = f"no Sharadar actions table in {ACTIONS_DIRECTORY}; run Data/curator.py first"

        raise FileNotFoundError(message)

    actions = pandas.read_csv(
        cached[-1],
        usecols=[
            "date",
            "action",
            "ticker",
        ],
        parse_dates=["date"],
    )
    acquired = (
        actions["action"].str.startswith(ACQUISITION_PREFIX)
        & (actions["action"] != BUYER_ACTION)
    ) | actions["action"].isin(MERGER_ACTIONS)
    actions["kind"] = "failure"
    actions.loc[acquired, "kind"] = "acquisition"
    named = actions[acquired | actions["action"].isin(FAILURE_ACTIONS)]
    listings_by_position = collections.defaultdict(set)

    for identifier, position in read_position_keys().items():
        listings_by_position[position].add(identifier)

    window = pandas.Timedelta(
        EXIT_WINDOW_DAYS,
        unit="D",
    )
    reasons = []

    for exit_row in exits.itertuples(index=False):
        listings = listings_by_position.get(exit_row.position, set()) | {exit_row.position}
        near = named[
            named["ticker"].isin(listings)
            & ((named["date"] - exit_row.last_day).abs() <= window)
        ]
        found = set(near["kind"])

        if "acquisition" in found:
            reasons.append("acquisition or merger")
        elif "failure" in found:
            reasons.append("bankruptcy or regulatory delisting")
        else:
            reasons.append("not named")

    classified = exits.copy()
    classified["reason"] = reasons

    return classified


def expand_to_identifiers(
    weights: "pandas.DataFrame",
) -> "pandas.DataFrame":
    """
    Rewrite a book keyed by position into one keyed by the listing live on each date.

    The rest of the pipeline thinks in positions, because a company that changed ticker is one bet
    and not two.  The backtest engine thinks in identifiers, because that is what its market-data
    folder is named by.  This is the one place the two meet: a stitched position becomes whichever
    of its listings had a price on the date, so a weight is never written against a ticker that did
    not exist yet or had already gone.
    """
    position_keys = read_position_keys()
    identifiers_by_position = {}

    for identifier, position in position_keys.items():
        listings_so_far = identifiers_by_position.setdefault(position, [])
        listings_so_far.append(identifier)

    listings_in_master = set(position_keys.keys())
    positions_in_book = set(weights.columns)
    every_listing = listings_in_master | positions_in_book
    expanded = pandas.DataFrame(
        0.0,
        index=weights.index,
        columns=sorted(every_listing),
    )

    for position in weights.columns:
        listings = identifiers_by_position.get(position, [position])

        if len(listings) == 1:
            expanded[position] = weights[position]

            continue

        spans = []

        for listing in listings:
            path = time_series.path_for(PANEL_DIRECTORY, listing)

            if not path.is_file():
                continue

            dates = time_series.read_frame(
                path,
                (DATE_COLUMN,),
            )[DATE_COLUMN]
            spans.append((
                dates.max(),
                dates.min(),
                listing,
            ))

        # Ordered by the date each listing stops reporting, so that where two overlap -- the weeks
        # around a ticker change, when both have prices -- the surviving one is written last and
        # wins.  Writing both would put the position in the book twice.
        chosen = pandas.Series(
            None,
            index=weights.index,
            dtype=object,
        )

        for last_date, first_date, listing in sorted(spans):
            live = (weights.index >= first_date) & (weights.index <= last_date)
            chosen[live] = listing

        for last_date, first_date, listing in spans:
            holds = chosen == listing

            if listing not in expanded.columns:
                expanded[listing] = 0.0

            expanded.loc[holds, listing] = weights.loc[holds, position]

    held = expanded.columns[expanded.abs().sum() > 0]

    return expanded[held]


def last_readable_day(
    window_end: "pandas.Timestamp",
    open_sealed: bool,
) -> "pandas.Timestamp":
    """
    Return the last day a notebook may read: the window's end, or the day before the sealed period
    when the strategy keeps one and the notebook's setup does not open it.
    """
    sealed_from = read_sealed_from()
    is_sealed = sealed_from is not None and not open_sealed
    last_day = min(window_end, sealed_from - pandas.Timedelta(days=1)) if is_sealed else window_end

    return last_day


def load_matrices(
    columns: tuple[str, ...],
    directory: "pathlib.Path" = PANEL_DIRECTORY,
) -> dict[str, "pandas.DataFrame"]:
    """
    Return one `dates x securities` matrix per column the notebook asks for.

    A matrix per input is what lets a rule be a handful of whole-matrix statements instead of a
    loop over files, and every matrix comes back on the same calendar and the same positions, so a
    rule can combine them without aligning them first.  Listings that share an identity are
    stitched into one position first, so a renamed security is one column rather than two
    half-filled ones, and where two legs overlap the one still reporting later wins.  The panel is
    the Curator's unless a stage's folder is named, as an experiment on the Refinery's `r_*`
    columns names `Data/Refinery/Time_Series/`.
    """
    investable = read_investable_identifiers()
    position_keys = read_position_keys()
    panel_paths = sorted(directory.glob(f"*{time_series.CSV_SUFFIX}"))
    paths = [
        path
        for path in panel_paths
        if path.stem in investable
    ]

    if len(paths) == 0:
        empty_folder_message = (
            f"no panel files in {directory}: run the stage that writes them first"
        )

        raise FileNotFoundError(empty_folder_message)

    tables = []

    for path in paths:
        # A column the file does not carry is named by the reader before a row is read.
        table = time_series.read_table(
            path,
            (DATE_COLUMN, *columns),
        )
        rows = table.num_rows
        position = position_keys.get(path.stem, path.stem)
        last_reported = pyarrow.compute.max(table.column(DATE_COLUMN))
        keyed = table.append_column(
            IDENTIFIER_COLUMN,
            pyarrow.array([position] * rows, pyarrow.string()),
        )
        tables.append(keyed.append_column(
            "last_reported",
            pyarrow.repeat(last_reported, rows),
        ))

    # Every file is stacked as Arrow and converted to pandas once: a conversion per file costs
    # more than reading it.
    stacked = pyarrow.concat_tables(tables)
    panel = stacked.to_pandas()
    ordered = panel.sort_values(
        [
            DATE_COLUMN,
            "last_reported",
        ],
        kind="stable",
    )
    # One calendar and one set of positions for every matrix.  A pivot drops a date on which every
    # value of a column is null -- the first sixty-two days of a traded-value average, the first
    # hundred and ninety-nine of a trend -- and matrices on different calendars line up on nothing.
    unique_dates = ordered[DATE_COLUMN].unique()
    calendar = pandas.DatetimeIndex(sorted(unique_dates))
    positions = sorted(ordered[IDENTIFIER_COLUMN].unique())
    # One grouping for every column: on a date where two legs of one position both report, the
    # last value that is not null wins, the leg still reporting later sorting last.
    grouped = ordered.groupby(
        [
            DATE_COLUMN,
            IDENTIFIER_COLUMN,
        ],
        sort=True,
    )
    last_values = grouped[list(columns)].last()
    matrices = {}

    for column in columns:
        matrix = last_values[column].unstack(IDENTIFIER_COLUMN)
        matrices[column] = matrix.reindex(
            index=calendar,
            columns=positions,
        )

    return matrices


def read_investable_identifiers() -> frozenset[str]:
    """
    Read the seed, which decides membership here as it does everywhere else.

    The cash proxy and the benchmark sit in the Curator's folder because the engine prices from one
    directory; neither belongs in a cross-section, and neither is in the seed.
    """
    with SEED_PATH.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        identifiers = {
            row[IDENTIFIER_COLUMN].strip()
            for row in reader
            if row.get(IDENTIFIER_COLUMN, "").strip()
        }

    return frozenset(identifiers)


def read_position_keys() -> dict[str, str]:
    """
    Map each listing onto the position it belongs to, using the master's identity column.

    Two identifiers sharing an ISIN are one company that changed ticker, and left alone they become
    two positions and a double-counted bet at the changeover.  Where the master has no identity
    column the mapping is empty and every listing stands alone, which is correct: the seed has said
    nothing about identity, so nothing may be assumed.
    """
    if not SECURITY_MASTER_PATH.is_file():

        return {}

    with SECURITY_MASTER_PATH.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)

        if "isin" not in (reader.fieldnames or ()):

            return {}

        rows = [
            row
            for row in reader
            if (row.get("isin") or "").strip()
        ]

    first_identifier_by_isin = {}
    position_keys = {}

    by_identifier = operator.itemgetter(IDENTIFIER_COLUMN)

    for row in sorted(rows, key=by_identifier):
        isin = row["isin"].strip()
        first_identifier_by_isin.setdefault(isin, row[IDENTIFIER_COLUMN])
        position_keys[row[IDENTIFIER_COLUMN]] = first_identifier_by_isin[isin]

    return position_keys


def read_sealed_from() -> "pandas.Timestamp | None":
    """
    Return the first date of the sealed period the universe notebook wrote, or None when the
    strategy keeps none or its window file was written before the column existed.
    """
    window = pandas.read_csv(
        WINDOW_PATH,
        dtype=str,
        keep_default_na=False,
    )
    written = window["sealed_from"].iloc[0] if "sealed_from" in window.columns else ""
    sealed_from = pandas.Timestamp(written) if written != "" else None

    return sealed_from
# --- example: end ---
