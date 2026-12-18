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
    # Universe — step 2 of 8

    **In plain words:** the eligible list, rebuilt for each date rather than for today.

    **It produces** `Universe/Security_Master.csv` and `Universe/Data_Issues.csv`, and the date from
    which the universe is usable.

    **It prevents** survivorship bias — testing on the winners that happened to survive — and a
    window that opens before the universe can honestly be priced.

    > **Runs after `Data/curator.py`**, because it profiles the files that were downloaded, and
    > **before `Data/refinery.py`**, because that stage joins the security master this one writes.

    **The universe is decided in `Universe/` and nowhere else** — the seed says which securities, this
    notebook what each one is and from when. Nothing downstream second-guesses either.

    ```
    Universe/Investable_Universe.csv   the seed, committed  ->  edit this to change the universe
            |
            +--> Data/curator.py       downloads one file per identifier in it
            |
            +--> this notebook         Security_Master.csv, Data_Issues.csv, the usable date
    ```

    **A marimo notebook, run as a script:** `uv run python Universe/universe_marimo.py`, or cell by
    cell with `uv run marimo edit Universe/universe_marimo.py`. Its outputs are never saved in the
    file, so there is nothing to strip before a commit; marimo's session cache, `__marimo__/`, is
    ignored.

    **In the template this notebook holds no code:** each section below says what is expected in it.
    Write the cells.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **It produces** `Universe/Security_Master.csv`, `Universe/Data_Issues.csv` and
    `Universe/Coverage.csv`, and fixes the date the experiment's window opens, `Universe/Window.csv`.

    **The universe is decided in `Universe/` and nowhere else** — the index's membership says which
    listings, `Universe/seed.py` the span Sharadar prices each over, and this notebook what each
    one is, from when, and how much of the index this repository can price on each date.

    ```
    Data/Curator/Benchmarks/KN_US_Equity_Core_Holdings_Daily.csv   the index's daily membership
            |
            +--> Universe/seed.py      Investable_Universe.csv: each member listing and its span
            |
            +--> Data/curator.py       downloads one Sharadar file per listing in it
            |
            +--> this notebook         Security_Master.csv, Data_Issues.csv, Coverage.csv, the window
    ```

    **Since 0.16.0 the index and the prices speak one language.** The KN US Equity Core is built on
    Sharadar and keys every listing by Sharadar's ticker, so the price file of a listing is filed
    under the index's own key. What 0.15 had to prove listing by listing — that an FMP symbol was the
    index's security — is true by construction here, and Sharadar keeps delisted securities, so the
    survivorship cost this notebook publishes is the share of the index Sharadar does not price.
    """)
    return


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 0 · Setup

    Paths, and the strategy's rules for the window. Resolve the repository root whichever folder the
    notebook started in, and put `Data/` on the import path before importing from it: the files are
    read through `Data/time_series.py`, and an index's through `Data/hand_supplied.py`. Nothing here
    touches the network, and no value from `Config/.env` is ever printed.

    ## The seed

    `Universe/Investable_Universe.csv` is the only thing that decides what this repository is about.
    Replace its rows with equities, ETFs, FX crosses, crypto pairs or futures and every stage below
    still runs — nothing downstream names an asset class.

    **One column is required: `main_identifier`**, the identifier the experiment's provider prices
    each security under, which the Data Curator asks it for. A seed taken from an index also carries
    the index's own ticker, `index_identifier`, which can differ; the map between the two comes from
    the strategy's seed builder, or from the Analytics Factory when it supplies one.

    **The seed holds identifiers and dates, and nothing a provider sells.** A name, a permanent
    identifier, an ISIN, a classification: each is the provider's data, so it is read from the
    provider's catalogue cached in `Universe/Provider_Cache/`, never committed. A column only you
    know — a hand-assigned bucket, an internal classification — belongs in the seed, because nothing
    else will supply it.

    **A span ends where the security did, never where its source does.** A seed that carries the
    dates each identifier speaks for — `valid_from` and `valid_to`, so a recycled symbol never joins
    two companies — leaves the last empty for a listing still trading on its source's last date: that
    is the day the source was written, not a delisting. Closed there, every live name stops on that
    day; no backtest cut earlier can notice, and a paper book finds nothing to price the day after.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    Paths, and the owner's rules for the window. No network call is made here: the catalogue the
    security master is shaped from was cached by `Universe/seed.py`, and `Config/.env` is not read.
    """)
    return


@app.cell
def _():
    import datetime
    import json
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
        if (folder / "Universe").is_dir() and (folder / "Data").is_dir()
    )
    os.chdir(REPOSITORY_ROOT)
    # The index's files are the desk's, read in place by one module, never renamed or re-headed.
    sys.path.insert(0, str(REPOSITORY_ROOT / "Data"))

    import hand_supplied  # noqa: E402 - the path above has to exist first
    import time_series  # noqa: E402

    SEED_PATH = pathlib.Path("Universe/Investable_Universe.csv")
    CATALOGUE_DIRECTORY = pathlib.Path("Universe/Provider_Cache")
    CURATOR_DIRECTORY = pathlib.Path("Data/Curator/Time_Series")
    BENCHMARK_DIRECTORY = pathlib.Path("Data/Curator/Benchmarks")
    FETCH_OUTCOMES_PATH = pathlib.Path("Data/Curator/fetch_outcomes.json")
    SECURITY_MASTER_PATH = pathlib.Path("Universe/Security_Master.csv")
    DATA_ISSUES_PATH = pathlib.Path("Universe/Data_Issues.csv")
    COVERAGE_PATH = pathlib.Path("Universe/Coverage.csv")
    WINDOW_PATH = pathlib.Path("Universe/Window.csv")
    PRICE_COLUMN = "c_close_dividend_and_split_adjusted"
    TRADED_VALUE_COLUMN = "c_traded_value"
    SPLIT_RATIO_COLUMN = "c_split_ratio"

    # The owner's floor and the panel's last day, decided on 2026-11-16: the window opens no
    # earlier than the last trading day of 1999, and closes on the last day of October 2026, inside
    # what the Core and the factor model reach.
    WINDOW_FLOOR = pandas.Timestamp("1999-12-31")
    # The sealed period, the owner's choice of 2026-12-18: none. The window was fixed, and both
    # experiments had run over all of it, before the template kept one (RESULTS.md).
    SEALED_FROM = None
    PANEL_END = pandas.Timestamp("2026-10-31")
    # The owner's rule of 2026-10-05, kept: the window opens on the first date from which the
    # members Sharadar prices, with a signal, hold at least this share of the index's weight on
    # every date to the window's end.
    COVERAGE_REQUIRED = 0.90
    # The golden cross needs 200 trading days of prices before it can say anything.
    WARM_UP_DAYS = 200
    # The data checks look at what the rule can read: the window and the warm-up before it.
    CHECK_FROM = WINDOW_FLOOR - pandas.Timedelta(450, unit="D")
    # A price file that starts or ends this far outside the security's own span carries another
    # company's history under the same symbol, and only the span is read.
    SPAN_TOLERANCE_DAYS = 30
    IMPOSSIBLE_DAILY_MOVE = 5.0
    # Traded value moves with the market, never by the split ratio itself: a step by the split's own
    # factor, within a tenth in logs, while the shares traded stay within this, over this many days
    # on each side, is volume adjusted twice.
    SPLIT_JUMP_TOLERANCE = 0.10
    SPLIT_SHARES_TOLERANCE = 0.15
    SPLIT_WINDOW_DAYS = 30
    VOLUME_COLUMN = "m_volume_split_adjusted"
    # The price checks of 2026-12-10, reported to the owner before any experiment runs, their
    # thresholds fixed before the first run on the download of that day. Each finding is a name, a
    # date and a size in `Universe/Price_Findings.csv`. The gap in the dates blocks because both
    # blueprints of that date pre-registered it; the open off the close's scale and the frozen price while the
    # volume trades block on the owner's word of 2026-12-10, given on the data review and before
    # any experiment ran on this download, for a name with a finding on a day it was a member.
    PRICE_FINDINGS_PATH = pathlib.Path("Universe/Price_Findings.csv")
    INDEX_RECONSTRUCTION_PATH = pathlib.Path("Universe/Index_Reconstruction.csv")
    OPEN_COLUMN = "m_open_split_adjusted"
    HIGH_COLUMN = "m_high_split_adjusted"
    LOW_COLUMN = "m_low_split_adjusted"
    RAW_CLOSE_COLUMN = "m_close"
    # The total-return open, the fill of that date, and the close Sharadar adjusts for splits alone.
    FILL_OPEN_COLUMN = "c_open_dividend_and_split_adjusted"
    SPLIT_CLOSE_COLUMN = "m_close_split_adjusted"
    # A spike is a day that moves the adjusted close by a quarter or more, in logs, and a next day
    # that takes back at least four fifths of it.
    SPIKE_MOVE = 0.223
    SPIKE_REVERSAL = 0.8
    # A frozen price is the same unadjusted close on this many trading days in a row.
    FROZEN_DAYS = 10
    # The total-return open sits on the scale of the total-return close: the day's open over
    # its close is the same in the total-return family as in Sharadar's split-adjusted one, but for
    # rounding. A difference over a tenth in logs is a split applied to one price and not the other.
    SCALE_GAP = 0.1
    # An open outside the day's range by more than Sharadar's rounding, three decimals, and a tenth
    # of a percent.
    RANGE_ROUNDING = 0.0015
    RANGE_TOLERANCE = 0.001
    # The trading calendar is the dates at least this many files price.
    CALENDAR_FILES = 100
    # A day on which the index rebuilt from its weights and the curated prices is more than half a
    # percent from the desk's own return.
    INDEX_GAP = 0.005

    # The example's seed is public, so it carries tickers and dates only: the name, the permaticker
    # and how each listing was matched are read as empty, and the checks on them pass on nothing.
    # The positions are joined by ISIN, not permaticker, so no figure moves.
    _seed_read = pandas.read_csv(SEED_PATH, dtype=str, keep_default_na=False)
    _absent = [
        column
        for column in ("name", "permaticker", "match")
        if column not in _seed_read.columns
    ]
    seed_rows = _seed_read.reindex(columns=[*_seed_read.columns, *_absent], fill_value="")
    if _absent:
        print(f"the seed carries no {', '.join(_absent)}: read as empty")
    priced_rows = seed_rows[seed_rows["main_identifier"] != ""]
    identifiers = list(priced_rows["main_identifier"])
    holdings = hand_supplied.read_benchmark_holdings()
    print(f"seed: {len(seed_rows)} index listings, {len(priced_rows)} with a price key")
    print(seed_rows["match"].value_counts().to_string())
    return (
        SEALED_FROM,
        BENCHMARK_DIRECTORY,
        CALENDAR_FILES,
        CATALOGUE_DIRECTORY,
        CHECK_FROM,
        COVERAGE_PATH,
        COVERAGE_REQUIRED,
        CURATOR_DIRECTORY,
        DATA_ISSUES_PATH,
        FETCH_OUTCOMES_PATH,
        FILL_OPEN_COLUMN,
        FROZEN_DAYS,
        HIGH_COLUMN,
        IMPOSSIBLE_DAILY_MOVE,
        INDEX_GAP,
        INDEX_RECONSTRUCTION_PATH,
        LOW_COLUMN,
        OPEN_COLUMN,
        PANEL_END,
        PRICE_COLUMN,
        PRICE_FINDINGS_PATH,
        RANGE_ROUNDING,
        RANGE_TOLERANCE,
        RAW_CLOSE_COLUMN,
        SCALE_GAP,
        SECURITY_MASTER_PATH,
        SEED_PATH,
        SPAN_TOLERANCE_DAYS,
        SPIKE_MOVE,
        SPIKE_REVERSAL,
        SPLIT_CLOSE_COLUMN,
        SPLIT_JUMP_TOLERANCE,
        SPLIT_RATIO_COLUMN,
        SPLIT_SHARES_TOLERANCE,
        SPLIT_WINDOW_DAYS,
        TRADED_VALUE_COLUMN,
        VOLUME_COLUMN,
        WARM_UP_DAYS,
        WINDOW_FLOOR,
        WINDOW_PATH,
        datetime,
        hand_supplied,
        holdings,
        identifiers,
        json,
        numpy,
        pandas,
        priced_rows,
        seed_rows,
        time_series,
    )


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 · The seed, checked

    Two things to establish before anything downstream trusts this file.

    1. **Every identifier is unique**, and so is every identity the provider's catalogue gives a row —
       a permanent identifier, an ISIN — but where a renamed security's rows follow each other in
       time. A repeated identity under two rows is usually a renamed security, and the two legs have
       to be stitched into one position or the book holds it twice. A point-in-time universe is
       supposed to contain these; what it must not do is hide them.
    2. **Nothing the strategy needs is missing.** For a seed taken from an index, every listing the
       index weights from the window's floor is a row; and whatever column the strategy compares
       things by, a missing value in it is a security that silently drops out of every group-level
       view.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    Before anything downstream trusts this file:

    1. **Every key is unique**, the price key, the index's key and Sharadar's permanent identifier.
       A repeated identity under two rows is usually a renamed security, and the two legs have to be
       stitched into one position or the book holds it twice.
    2. **Every listing the index ever weighted from the floor on is a row**, so no member drops out
       of the cross-section because nobody wrote it down.
    3. **The desk's two companion files agree with the holdings**: the 0/1 mask marks exactly the
       weighted cells, and the ticker list names exactly the holdings' columns.
    """)
    return


@app.cell
def _(
    BENCHMARK_DIRECTORY,
    WINDOW_FLOOR,
    hand_supplied,
    holdings,
    pandas,
    priced_rows,
    seed_rows,
):
    duplicate_symbols = priced_rows["main_identifier"][priced_rows["main_identifier"].duplicated()]
    duplicate_listings = seed_rows["index_identifier"][seed_rows["index_identifier"].duplicated()]
    _permanent = seed_rows.loc[seed_rows["permaticker"] != "", "permaticker"]
    duplicate_permatickers = _permanent[_permanent.duplicated()]
    _since_floor = holdings.loc[holdings.index >= WINDOW_FLOOR - pandas.Timedelta(450, unit="D")]
    weighted_listings = set(_since_floor.columns[(_since_floor > 0).any(axis=0)])
    listings_without_row = sorted(weighted_listings - set(seed_rows["index_identifier"]))
    _mask = pandas.read_csv(
        BENCHMARK_DIRECTORY / hand_supplied.BENCHMARK_MEMBERSHIP_NAME,
        index_col=0,
        parse_dates=True,
    )
    _tickers = pandas.read_csv(BENCHMARK_DIRECTORY / hand_supplied.BENCHMARK_TICKERS_NAME)["ticker"]
    _aligned_mask = _mask.reindex(index=holdings.index, columns=holdings.columns)
    mask_disagreements = int(((holdings > 0) != (_aligned_mask == 1)).sum().sum())
    tickers_agree = set(_tickers) == set(holdings.columns)
    print(f"duplicate price keys: {len(duplicate_symbols)}, index keys: {len(duplicate_listings)}, "
          f"permatickers: {len(duplicate_permatickers)}")
    print(f"listings weighted from the warm-up on with no seed row: {listings_without_row}")
    print(f"mask cells disagreeing with the weights: {mask_disagreements}; "
          f"ticker list equals the holdings' columns: {tickers_agree}")
    return (
        duplicate_listings,
        duplicate_permatickers,
        duplicate_symbols,
        listings_without_row,
        mask_disagreements,
        tickers_agree,
        weighted_listings,
    )


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 · The security master

    The seed gives identity. Everything else comes from the provider: the official name, what kind of
    instrument it is, where it trades, in what currency, and when it started.

    **Cache the provider's raw payload, then shape the master from the cache.** Re-running then costs
    nothing, changing the column mapping never triggers a refetch, and the untouched payload stays
    available for fields this notebook does not yet use. Adding a provider is one fetch function and
    one normaliser.

    **The seed wins.** Its identity columns define the universe, so a provider value never overwrites
    one — it is compared instead, and a disagreement is reported. A provider that now points a symbol
    at a different security is a recycled identifier, and joining on it across the whole history would
    silently mix two companies.

    > **What the master carries is what a security is *today*.** The provider keeps no history, so on
    > a universe whose members get reclassified, every period before the move is attributed wrongly and
    > nothing raises an error. That is why the refinery prefixes every joined column `current_`.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    The seed gives identity. Everything else comes from the provider's catalogue, cached by
    `Universe/seed.py` under the date it was fetched: the name, what kind of instrument it is, where
    it trades, in what currency, and its sector and industry.

    **The seed wins.** Its identity columns define the universe, so a catalogue value never
    overwrites one.
    """)
    return


@app.cell
def _(CATALOGUE_DIRECTORY, SECURITY_MASTER_PATH, pandas, priced_rows):
    _catalogue_path = sorted(CATALOGUE_DIRECTORY.glob("sharadar_tickers_*.csv"))[-1]
    _catalogue = pandas.read_csv(_catalogue_path, dtype=str, keep_default_na=False)
    _equities = _catalogue[_catalogue["table"] == "SEP"] if "table" in _catalogue else _catalogue
    _by_ticker = _equities.drop_duplicates("ticker").set_index("ticker")
    _master_rows = []

    for _row in priced_rows.itertuples(index=False):
        _entry = _by_ticker.loc[_row.main_identifier] if _row.main_identifier in _by_ticker.index else {}
        _master_rows.append({
            "main_identifier": _row.main_identifier,
            "index_identifier": _row.index_identifier,
            "permaticker": _row.permaticker or None,
            "name": _row.name or _entry.get("name"),
            "category": _entry.get("category"),
            "exchange": _entry.get("exchange"),
            "currency": _entry.get("currency"),
            "is_delisted": _entry.get("isdelisted"),
            # Today's classification, never point-in-time: the refinery joins these as `current_*`.
            "sector": _entry.get("sector"),
            "industry": _entry.get("industry"),
            "valid_from": _row.valid_from or None,
            "valid_to": _row.valid_to or None,
            "match": _row.match,
        })

    security_master = pandas.DataFrame(_master_rows)
    security_master.to_csv(SECURITY_MASTER_PATH, index=False)
    print(f"catalogue {_catalogue_path.name}; wrote {SECURITY_MASTER_PATH}: {len(security_master)} rows")
    print(security_master["category"].value_counts(dropna=False).head(8).to_string())
    return (security_master,)


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 · Composition, and how long each member has existed

    Two facts decide what a backtest can honestly claim. **What the universe is made of** sets what
    diversification is even available; **when each member started trading** sets the window, because a
    universe is only complete from the inception of its youngest member. **How much of it stopped
    trading before the panel ends** says whether this is a universe or a survivor list.

    ## 4 · The data-issues register

    The seed says what *should* exist. This section reads what *does*, and writes
    `Universe/Data_Issues.csv`. Every check below has cost somebody real time somewhere:

    | Check | The failure it catches |
    | --- | --- |
    | **Missing file** | an identifier the provider does not carry, which becomes a silent hole in the panel — counted apart from one it refused today, because only the second is worth asking again |
    | **Schema drift** | a folder holding two column sets, which makes every downstream read conditional |
    | **No usable signal** | a history shorter than the strategy's longest warm-up, so the name can never be selected |
    | **Unusable values** | zero or negative prices, which break every return calculation downstream |
    | **Spliced** | a file running outside its security's own span: another company's history under the same symbol, read only inside the span |
    | **Impossible daily move** | an adjusted price that multiplies by more than six in a day: an unadjusted corporate action or a bad print, not a return |
    | **Traded value across a split** | volume adjusted twice: traded value steps by the split's own factor while the shares traded stay flat, so liquidity is ranked on a number off by that factor |
    | **Late start** | a series that begins after the panel does, so the cross-section is smaller before that date |
    | **Status disagreement** | a series that ends early on a name the provider still calls active: a data gap, not a delisting |
    | **Early end** | a series that stops early — delisted or halted, and a held position must be exited on its last priced day |

    **Each row has a severity, blocking first.** A blocking row lists names no book may hold: every
    experiment reads them from this file and excludes them by name, so the row is never just a label.

    The split check is for any strategy that ranks, weights or screens on traded value: at every
    split, the median traded value of the thirty trading days after, against the thirty before, stays
    near one on a correct series, and lands near the split factor where the provider's volume counted
    the split twice. Where `Data/curator.py` corrects that signature, this check reads the same one,
    so a name the correction missed is named here. The `universe-point-in-time` skill lists two more:
    **internal gaps** and **identity conflict**.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **What the universe is made of** sets what diversification is even available; **how much of it
    stopped trading before the panel ends** says whether this is a universe or a survivor list.

    The seed says what *should* exist. This section reads what *does*, and writes
    `Universe/Data_Issues.csv`, one row per check, each with a severity: a **blocking** row is an
    exclusion every experiment applies by name, **survivorship** rows are the cost published beside
    every result, **masked** rows are read only inside their span, and **expected** rows are facts
    of a point-in-time universe.

    | Check | The failure it catches |
    | --- | --- |
    | **Not in the catalogue** | an index member Sharadar does not list: survivorship cost, by name |
    | **Missing file** | a listing Sharadar does not price, or refused tonight — counted apart, because only the second is worth asking again |
    | **Schema drift** | a folder holding two column sets |
    | **No usable signal** | a history shorter than the longest warm-up, so the name can never be selected |
    | **Unusable values** | zero or negative prices, which break every return downstream |
    | **Spliced** | a file running outside its security's own span: masked to the span |
    | **Impossible daily move** | an adjusted price that multiplies by more than six in a day |
    | **Traded value across a split** | volume adjusted twice, or not at all: liquidity ranked on a number off by the split's factor |
    | **Late start** | a series that begins after the floor |
    | **Status disagreement** | a series that ends early on a name the catalogue still calls listed: a gap, not a delisting |
    | **Early end** | a series that stops before the panel ends — delisted, acquired or halted |
    | **Keys used twice** | a price key, index key or permaticker on two rows |
    | **Listing with no seed row** | a weighted member nobody wrote down |

    ### 4.1 · What the prices themselves say

    Eight checks of 2026-12-10, each finding a name, a date and a size in
    `Universe/Price_Findings.csv`, read with the owner before any experiment runs. The thresholds
    of the first six were fixed before their first run on the download of that day; the last two
    were written on the data review of the same day, to find the two faults it read by hand, and
    were run before any experiment on that download.

    **The gap in the dates is blocking**: both blueprints of that date, at the tags
    `experiment-1-two-cost-rows` and `experiment-2-floor-and-sale`, said that a gap inside a series is a blocking row of
    `Universe/Data_Issues.csv`, excluded by name from every book. That rule was in the committed
    blueprints before any run of the check, so the check only applies it.

    **Two more block on the owner's word of 2026-12-10**, given on the data review and before any
    experiment ran on this download: the **open off the close's scale** — KMG1, whose split
    Sharadar applied to its split-adjusted close for nine days before the split and not after, so
    that from 2006-06-02 to its last day the total-return open was half the total-return
    close — and the **frozen price while the volume trades** — CYH and CYN1, whose closes stood still
    for 21 days from 2006-06-20 while their shares traded every day. Each blocks a name with a
    finding on a day it was a member; a finding on a file's tail after the index let the name go
    stays in the findings file. **The other five are reported**: one becomes blocking only on the
    owner's word — never after an experiment's result, when it would be a rescue.

    **A day is priced when its unadjusted close and its open are both there.** The adjusted close is
    the Curator's calculation, filled even on a row whose own close is missing, so it cannot say
    whether the provider priced the day. The gap and the volume checks count priced days, and the
    spike check reads the adjusted close on priced days only.

    Each finding says whether the name was a member of the index that day or the trading day
    before, `member_that_day`: the findings the rule reads, apart from the tails a file runs on
    after its name left the index. The index's own rows are always a member's.

    | Check | Severity | The failure it catches |
    | --- | --- | --- |
    | **Spike that reverses** | reported | a priced day that moves the adjusted close by a quarter or more, in logs, taken back by four fifths the next priced day: a bad print the rule would read as a trend |
    | **Frozen price** | reported | the same unadjusted close on ten trading days or more in a row: a stale series, or a halt |
    | **Frozen price while the volume trades** | blocking, on a member's day | a frozen price with volume on every one of its days: a stale print, not a halt, which a halted name would show without volume |
    | **Gap in the dates** | blocking | trading days with no priced day inside a name's own span: a day the engine has no price to fill at |
    | **Open off the close's scale** | blocking, on a member's day | the total-return open over the total-return close differs from the split-adjusted open over close by more than a tenth in logs: a split in one price and not the other, which books the split as a return at the fill |
    | **Open outside the day's range** | reported | an open above the high or below the low by more than the rounding: the open is wrong |
    | **Zero or missing volume** | reported | a priced day with no volume: liquidity ranked on nothing |
    | **The index rebuilt** | reported | the KN US Equity Core's return rebuilt from its weights and the curated prices, against the desk's own returns file, day by day: a gap over half a percent names the day and the member that moved most |
    """)
    return


@app.cell
def _(PANEL_END, pandas, security_master):
    _valid_to = pandas.to_datetime(security_master["valid_to"], errors="coerce")
    ended = int((_valid_to < PANEL_END).sum())
    print(f"prices end before {PANEL_END.date()}: {ended} of {len(security_master)} "
          f"({ended / len(security_master):.0%} of the universe is dead today)")
    print(security_master["sector"].value_counts(dropna=False).head(12).to_string())
    return


@app.cell
def _(
    CHECK_FROM,
    CURATOR_DIRECTORY,
    FETCH_OUTCOMES_PATH,
    FILL_OPEN_COLUMN,
    HIGH_COLUMN,
    IMPOSSIBLE_DAILY_MOVE,
    LOW_COLUMN,
    OPEN_COLUMN,
    PANEL_END,
    PRICE_COLUMN,
    RAW_CLOSE_COLUMN,
    SPAN_TOLERANCE_DAYS,
    SPLIT_CLOSE_COLUMN,
    SPLIT_JUMP_TOLERANCE,
    SPLIT_RATIO_COLUMN,
    SPLIT_SHARES_TOLERANCE,
    SPLIT_WINDOW_DAYS,
    TRADED_VALUE_COLUMN,
    VOLUME_COLUMN,
    WARM_UP_DAYS,
    WINDOW_FLOOR,
    datetime,
    identifiers,
    json,
    numpy,
    pandas,
    priced_rows,
    security_master,
    time_series,
):
    # The checks run against what the curator wrote, inside each security's span, over the window
    # and its warm-up. Each row names the identifiers, so the next stage gets a work list.
    fetch_outcomes = (
        json.loads(FETCH_OUTCOMES_PATH.read_text(encoding="utf-8"))
        if FETCH_OUTCOMES_PATH.is_file()
        else {}
    )
    _spans = {
        _row.main_identifier: (
            pandas.Timestamp(_row.valid_from) if _row.valid_from else None,
            pandas.Timestamp(_row.valid_to) if _row.valid_to else None,
        )
        for _row in priced_rows.itertuples(index=False)
    }
    price_frames = {}
    short_history = []
    non_positive_prices = []
    impossible_moves = []
    split_traded_value = []
    spliced = []
    schema_drift = []
    _expected_header = None

    for _identifier in identifiers:
        _path = time_series.path_for(CURATOR_DIRECTORY, _identifier)

        if not _path.is_file():
            continue

        _header = time_series.read_column_names(_path)

        if _expected_header is None:
            _expected_header = _header
        elif _header != _expected_header:
            schema_drift.append(_identifier)

        _whole = time_series.read_frame(
            _path,
            (
                "m_date",
                PRICE_COLUMN,
                TRADED_VALUE_COLUMN,
                SPLIT_RATIO_COLUMN,
                VOLUME_COLUMN,
                OPEN_COLUMN,
                HIGH_COLUMN,
                LOW_COLUMN,
                RAW_CLOSE_COLUMN,
                FILL_OPEN_COLUMN,
                SPLIT_CLOSE_COLUMN,
            ),
        )
        _span_start, _span_end = _spans[_identifier]
        _tolerance = pandas.Timedelta(SPAN_TOLERANCE_DAYS, unit="D")
        _starts_early = _span_start is not None and _whole["m_date"].min() < _span_start - _tolerance
        _ends_late = _span_end is not None and _whole["m_date"].max() > _span_end + _tolerance

        if _starts_early or _ends_late:
            spliced.append(_identifier)

        _inside = pandas.Series(True, index=_whole.index)

        if _span_start is not None:
            _inside &= _whole["m_date"] >= _span_start

        if _span_end is not None:
            _inside &= _whole["m_date"] <= _span_end

        _frame = _whole.loc[_inside].reset_index(drop=True)
        price_frames[_identifier] = _frame

        if len(_frame) < WARM_UP_DAYS:
            short_history.append(_identifier)

        _checked = _frame[(_frame["m_date"] >= CHECK_FROM) & (_frame["m_date"] <= PANEL_END)]

        if (_checked[PRICE_COLUMN] <= 0).any():
            non_positive_prices.append(_identifier)

        # A price that multiplies by six in one day is an unadjusted corporate action or a bad
        # print, not a return; real squeezes reach three or four times.
        _daily_move = _checked[PRICE_COLUMN].pct_change(fill_method=None)

        if (_daily_move.abs() > IMPOSSIBLE_DAILY_MOVE).any():
            impossible_moves.append(_identifier)

        # Across a split, the 30 days after against the 30 before: traded value that lands on the
        # split's own factor while the shares the tape printed do not move is volume the provider
        # adjusted twice -- the signature `Data/curator.py` corrects, so a name here is one it
        # missed.  A jump without the flat shares is the market, and is not flagged.
        _ratio = _checked[SPLIT_RATIO_COLUMN].astype(float)
        _split_rows = numpy.flatnonzero(
            (_ratio / _ratio.shift(1) - 1).abs().fillna(0).to_numpy() > 0.01
        )
        _value = _checked[TRADED_VALUE_COLUMN].astype(float).to_numpy()
        _shares = (_checked[VOLUME_COLUMN] * _checked[SPLIT_RATIO_COLUMN]).astype(float).to_numpy()

        for _position in _split_rows:
            if _position < SPLIT_WINDOW_DAYS or _position + SPLIT_WINDOW_DAYS > len(_value):
                continue

            _factor = float(_ratio.iloc[_position - 1] / _ratio.iloc[_position])
            _value_jump = numpy.nanmedian(_value[_position:_position + SPLIT_WINDOW_DAYS]) / numpy.nanmedian(_value[_position - SPLIT_WINDOW_DAYS:_position])
            _shares_jump = numpy.nanmedian(_shares[_position:_position + SPLIT_WINDOW_DAYS]) / numpy.nanmedian(_shares[_position - SPLIT_WINDOW_DAYS:_position])

            # A stock dividend of a few percent cannot show the signature: only a real split is read.
            if _factor > 0 and abs(numpy.log(_factor)) >= 0.2 and _value_jump > 0 and _shares_jump > 0:
                _lands_on_factor = abs(numpy.log(_value_jump / _factor)) < SPLIT_JUMP_TOLERANCE
                _shares_flat = abs(numpy.log(_shares_jump)) < SPLIT_SHARES_TOLERANCE

                if _lands_on_factor and _shares_flat:
                    split_traded_value.append(_identifier)

    split_traded_value = sorted(set(split_traded_value))
    missing_files = [
        _identifier
        for _identifier in identifiers
        if _identifier not in price_frames
    ]
    not_carried = [
        _identifier
        for _identifier in missing_files
        if fetch_outcomes.get(_identifier) == "not carried"
    ]
    refused = [
        _identifier
        for _identifier in missing_files
        if _identifier not in not_carried
    ]
    late_start = [
        _identifier
        for _identifier, _frame in price_frames.items()
        if len(_frame) > 0 and _frame["m_date"].min() > WINDOW_FLOOR
    ]
    early_end = [
        _identifier
        for _identifier, _frame in price_frames.items()
        if len(_frame) > 0 and _frame["m_date"].max() < PANEL_END - datetime.timedelta(days=7)
    ]
    # A series that stops while the catalogue still calls the security listed is a data gap, not a
    # delisting -- and the two need different answers, so they are counted apart.
    _listed = set(security_master.loc[security_master["is_delisted"] == "N", "main_identifier"])
    status_disagreement = [
        _identifier
        for _identifier in early_end
        if _identifier in _listed
    ]
    print(f"files read: {len(price_frames)}, missing: {len(missing_files)} "
          f"({len(not_carried)} not carried, {len(refused)} refused or never asked)")
    return (
        early_end,
        impossible_moves,
        late_start,
        missing_files,
        non_positive_prices,
        not_carried,
        price_frames,
        refused,
        schema_drift,
        short_history,
        spliced,
        split_traded_value,
        status_disagreement,
    )


@app.cell
def _(
    CALENDAR_FILES,
    CHECK_FROM,
    FILL_OPEN_COLUMN,
    FROZEN_DAYS,
    HIGH_COLUMN,
    INDEX_GAP,
    INDEX_RECONSTRUCTION_PATH,
    LOW_COLUMN,
    OPEN_COLUMN,
    PANEL_END,
    PRICE_COLUMN,
    PRICE_FINDINGS_PATH,
    RANGE_ROUNDING,
    RANGE_TOLERANCE,
    RAW_CLOSE_COLUMN,
    SCALE_GAP,
    SPIKE_MOVE,
    SPIKE_REVERSAL,
    SPLIT_CLOSE_COLUMN,
    VOLUME_COLUMN,
    hand_supplied,
    holdings,
    numpy,
    pandas,
    price_frames,
    window_start,
):
    # Section 4.1: what the prices say, over the window and its warm-up, inside each name's span.
    def _runs(flags: "pandas.Series") -> list[tuple]:
        """Each run of consecutive true values: its first date and its length."""
        _values = flags.to_numpy()
        _starts = numpy.flatnonzero(_values & ~numpy.r_[False, _values[:-1]])
        _ends = numpy.flatnonzero(_values & ~numpy.r_[_values[1:], False])

        return [
            (flags.index[_start], int(_end - _start + 1))
            for _start, _end in zip(_starts, _ends, strict=True)
        ]

    _date_counts = pandas.Series(
        numpy.concatenate([
            _frame["m_date"].to_numpy()
            for _frame in price_frames.values()
        ])
    ).value_counts()
    _every_date = pandas.DatetimeIndex(
        sorted(_date_counts.index[_date_counts >= CALENDAR_FILES])
    )
    calendar = _every_date[(_every_date >= CHECK_FROM) & (_every_date <= PANEL_END)]
    # Verify reads the calendar against the holdings' own dates, both ways: a calendar missing the
    # index's dates would hide every gap that falls on one, and a calendar padded with days nothing
    # traded would raise gaps that are not there.
    _holdings_dates = holdings.index[(holdings.index >= window_start) & (holdings.index <= PANEL_END)]
    _calendar_dates = calendar[(calendar >= window_start) & (calendar <= PANEL_END)]
    calendar_agreement = {
        "share of the index's window dates in the calendar": (
            float(_holdings_dates.isin(calendar).mean()) if len(_holdings_dates) > 0 else 0.0
        ),
        "share of the calendar's window dates in the index's": (
            float(_calendar_dates.isin(holdings.index).mean()) if len(_calendar_dates) > 0 else 0.0
        ),
    }
    _read_columns = (
        OPEN_COLUMN,
        HIGH_COLUMN,
        LOW_COLUMN,
        RAW_CLOSE_COLUMN,
        VOLUME_COLUMN,
    )
    _non_null_rows = dict.fromkeys(_read_columns, 0)
    _checked_rows = 0
    _findings = []

    for _identifier, _whole in price_frames.items():
        _checked = _whole[(_whole["m_date"] >= CHECK_FROM) & (_whole["m_date"] <= PANEL_END)]
        _checked_rows += len(_checked)

        for _column in _read_columns:
            _non_null_rows[_column] += int(_checked[_column].notna().sum())

        if len(_checked) < 2:
            continue

        _frame = _checked.set_index("m_date")
        # The adjusted close is the Curator's calculation and is filled even where the provider has
        # no close, so a day is priced only when its unadjusted close and its open are both there.
        _priced = _frame[RAW_CLOSE_COLUMN].notna() & _frame[OPEN_COLUMN].notna()
        _close = _frame.loc[_priced, PRICE_COLUMN].astype(float)
        _log_move = numpy.log(_close / _close.shift(1))
        _next_move = _log_move.shift(-1)
        _spikes = (
            (_log_move.abs() >= SPIKE_MOVE)
            & (numpy.sign(_next_move) == -numpy.sign(_log_move))
            & (_next_move.abs() >= SPIKE_REVERSAL * _log_move.abs())
        )

        for _date in _close.index[_spikes.fillna(False).to_numpy()]:
            _findings.append({
                "check": "spike that reverses",
                "identifier": _identifier,
                "date": _date,
                "size": round(float(numpy.expm1(_log_move.loc[_date])), 4),
                "detail": f"next day {float(numpy.expm1(_next_move.loc[_date])):+.2%}",
            })

        _raw = _frame[RAW_CLOSE_COLUMN].astype(float)
        _unchanged = (_raw == _raw.shift(1)) & _raw.notna()
        _traded = _frame[VOLUME_COLUMN].astype(float) > 0

        for _start, _length in _runs(_unchanged):
            if _length + 1 >= FROZEN_DAYS:
                _first = _raw.index.get_loc(_start) - 1
                _frozen_days = _raw.index[_first:_first + _length + 1]
                _findings.append({
                    "check": "frozen price",
                    "identifier": _identifier,
                    "date": _raw.index[_first],
                    "size": _length + 1,
                    "detail": f"close {float(_raw.loc[_start]):g} on {_length + 1} trading days",
                })

                # A price that stands still while the shares change hands every day is a stale
                # print, not a halt: a halted name trades no volume.
                if bool(_traded.loc[_frozen_days].all()):
                    _findings.append({
                        "check": "frozen price while the volume trades",
                        "identifier": _identifier,
                        "date": _raw.index[_first],
                        "size": _length + 1,
                        "detail": (
                            f"close {float(_raw.loc[_start]):g} on {_length + 1} trading days, "
                            "volume on every one"
                        ),
                    })

        # The ratio of the total-return open to the total-return close must be the split-adjusted
        # family's, or a split sits in one price and not the other.
        _scale = (
            numpy.log(_frame[FILL_OPEN_COLUMN].astype(float) / _frame[PRICE_COLUMN].astype(float))
            - numpy.log(_frame[OPEN_COLUMN].astype(float) / _frame[SPLIT_CLOSE_COLUMN].astype(float))
        ).abs()
        _off_scale = (_scale > SCALE_GAP).fillna(False)

        for _start, _length in _runs(_off_scale):
            _largest = float(_scale.loc[_off_scale].loc[_start:].iloc[:_length].max())
            _findings.append({
                "check": "open off the close's scale",
                "identifier": _identifier,
                "date": _start,
                "size": _length,
                "detail": (
                    f"{_length} trading days, the fill open off the close by up to "
                    f"{numpy.expm1(_largest):.0%}"
                ),
            })

        _priced_days = _frame.index[_priced.to_numpy()]

        if len(_priced_days) > 0:
            _inside = calendar[(calendar >= _priced_days.min()) & (calendar <= _priced_days.max())]
            _missing = pandas.Series(~_inside.isin(_priced_days), index=_inside)

            for _start, _length in _runs(_missing):
                _findings.append({
                    "check": "gap in the dates",
                    "identifier": _identifier,
                    "date": _start,
                    "size": _length,
                    "detail": f"{_length} trading days with no price",
                })

        _open = _frame[OPEN_COLUMN].astype(float)
        _high = _frame[HIGH_COLUMN].astype(float)
        _low = _frame[LOW_COLUMN].astype(float)
        _above = _open - _high * (1 + RANGE_TOLERANCE) - RANGE_ROUNDING
        _below = _low * (1 - RANGE_TOLERANCE) - RANGE_ROUNDING - _open
        _outside = (_above > 0) | (_below > 0)

        for _date in _open.index[_outside.fillna(False).to_numpy()]:
            _distance = (
                _open.loc[_date] / _high.loc[_date] - 1
                if _above.loc[_date] > 0
                else _open.loc[_date] / _low.loc[_date] - 1
            )
            _findings.append({
                "check": "open outside the day's range",
                "identifier": _identifier,
                "date": _date,
                "size": round(float(_distance), 4),
                "detail": (
                    f"open {_open.loc[_date]:g}, high {_high.loc[_date]:g}, "
                    f"low {_low.loc[_date]:g}"
                ),
            })

        _volume = _frame[VOLUME_COLUMN].astype(float)
        _no_volume = _priced & ((_volume <= 0) | _volume.isna())

        for _start, _length in _runs(_no_volume):
            _findings.append({
                "check": "zero or missing volume",
                "identifier": _identifier,
                "date": _start,
                "size": _length,
                "detail": f"{_length} priced trading days with no volume",
            })

    price_column_coverage = {
        _column: _non_null_rows[_column] / max(_checked_rows, 1)
        for _column in _read_columns
    }

    # The index rebuilt: each member's total return on day t, weighted by its index weight at the
    # close of t-1 -- a weight struck at a close earns the next day's return -- over the weight
    # the curated files price, against the desk's own daily return.
    _keys = hand_supplied.read_listing_keys()
    _desk_returns = hand_supplied.read_benchmark_returns()
    _days = holdings.index[(holdings.index >= CHECK_FROM) & (holdings.index <= PANEL_END)]
    _member_returns = pandas.DataFrame(index=_days, columns=holdings.columns, dtype=float)

    for _listing in holdings.columns:
        _symbol = _keys.get(_listing)

        if _symbol is None or _symbol not in price_frames:
            continue

        _series = price_frames[_symbol].set_index("m_date")[PRICE_COLUMN].astype(float)
        _member_returns[_listing] = (
            _series.pct_change(fill_method=None).reindex(_days).to_numpy()
        )

    _weights_before = holdings.loc[_days].shift(1)
    _priced_weights = _weights_before.where(_member_returns.notna(), 0.0)
    _contributions = _priced_weights * _member_returns.fillna(0.0)
    _priced_share = _priced_weights.sum(axis=1) / _weights_before.sum(axis=1)
    _rebuilt = _contributions.sum(axis=1) / _priced_weights.sum(axis=1)
    index_reconstruction = pandas.DataFrame({
        "desk_return": _desk_returns.reindex(_days),
        "rebuilt_return": _rebuilt,
        "priced_share_of_weight": _priced_share,
    }).iloc[1:]
    index_reconstruction["gap"] = (
        index_reconstruction["rebuilt_return"] - index_reconstruction["desk_return"]
    )
    index_reconstruction.index.name = "m_date"
    index_reconstruction.round(8).to_csv(INDEX_RECONSTRUCTION_PATH)
    _wide = index_reconstruction[index_reconstruction["gap"].abs() > INDEX_GAP]

    for _date, _row in _wide.iterrows():
        _largest = _contributions.loc[_date].abs().idxmax()
        _findings.append({
            "check": "the index rebuilt",
            "identifier": "KN_US_Equity_Core",
            "date": _date,
            "size": round(float(_row["gap"]), 4),
            "detail": (
                f"desk {_row['desk_return']:+.2%}, rebuilt {_row['rebuilt_return']:+.2%}; "
                f"largest member {_keys.get(_largest, _largest)} "
                f"{_member_returns.loc[_date, _largest]:+.2%} at "
                f"{_weights_before.loc[_date, _largest]:.2%}"
            ),
        })

    _unsorted = pandas.DataFrame(
        _findings,
        columns=[
            "check",
            "identifier",
            "date",
            "size",
            "detail",
        ],
    )
    # A finding the rule reads is one on a day its name was a member, or the trading day after it
    # left; the rest are a file's tail after the index let the name go. A price file can carry more
    # than one listing, so each symbol is a member when any of its listings is weighted.
    _listings_of_symbol = {}

    for _listing, _symbol in _keys.items():
        if _listing in holdings.columns:
            _listings_of_symbol.setdefault(_symbol, []).append(_listing)

    _member_days = {}

    for _symbol, _listings in _listings_of_symbol.items():
        _member = (holdings[_listings] > 0).any(axis=1)
        _member_days[_symbol] = _member | _member.shift(1, fill_value=False)

    _finding_dates = pandas.to_datetime(_unsorted["date"])
    _on_member_day = []

    for _identifier, _date in zip(_unsorted["identifier"], _finding_dates, strict=True):
        _days_of_name = _member_days.get(_identifier)

        if _identifier == "KN_US_Equity_Core":
            _on_member_day.append(True)
        elif _days_of_name is None:
            _on_member_day.append(False)
        else:
            # A finding's date the holdings do not carry reads the last date they carry before it.
            _up_to_date = _days_of_name.loc[:_date]
            _on_member_day.append(bool(len(_up_to_date) > 0 and _up_to_date.iloc[-1]))

    _unsorted["member_that_day"] = pandas.Series(_on_member_day, index=_unsorted.index, dtype=bool)
    _unsorted["date"] = _finding_dates.dt.date
    price_findings = _unsorted.sort_values(["check", "identifier", "date"])
    price_findings.to_csv(PRICE_FINDINGS_PATH, index=False)
    price_check_names = (
        "spike that reverses",
        "frozen price",
        "frozen price while the volume trades",
        "gap in the dates",
        "open off the close's scale",
        "open outside the day's range",
        "zero or missing volume",
        "the index rebuilt",
    )
    # The gap blocks every name it finds, as the blueprints of that date said; the two checks the owner made
    # blocking on 2026-12-10 block a name with a finding on a day it was a member, the days the rule
    # reads, and leave a file's tail after the index let it go in the findings file alone.
    price_severities = {
        _check: (
            "blocking"
            if _check in (
                "gap in the dates",
                "open off the close's scale",
                "frozen price while the volume trades",
            )
            else "reported"
        )
        for _check in price_check_names
    }
    _member_only = ("open off the close's scale", "frozen price while the volume trades")
    price_flags = {
        _check: sorted(set(price_findings.loc[
            (price_findings["check"] == _check)
            & (price_findings["member_that_day"] | (_check not in _member_only)),
            "identifier",
        ]))
        for _check in price_check_names
    }
    _tracking = index_reconstruction["gap"].dropna()
    print(f"price findings written to {PRICE_FINDINGS_PATH}: {len(price_findings)} rows")
    _all_days = price_findings.groupby("check").agg(
        findings=("identifier", "size"),
        names=("identifier", "nunique"),
    )
    _member_findings = price_findings[price_findings["member_that_day"]]
    _on_member_days = _member_findings.groupby("check").agg(
        findings_on_member_days=("identifier", "size"),
        names_on_member_days=("identifier", "nunique"),
    )
    _by_check = _all_days.join(_on_member_days).reindex(list(price_check_names))
    print(_by_check.fillna(0).astype(int).to_string())
    print("share of the checked rows each price column fills: " + ", ".join(
        f"{_column} {_share:.2%}"
        for _column, _share in price_column_coverage.items()
    ))
    print(f"the index rebuilt against the desk's returns, {len(_tracking)} days: mean gap "
          f"{_tracking.mean() * 1e4:+.2f} bp a day, mean absolute {_tracking.abs().mean() * 1e4:.2f} bp, "
          f"days over {INDEX_GAP:.1%}: {int((_tracking.abs() > INDEX_GAP).sum())}; "
          f"weight priced, lowest {index_reconstruction['priced_share_of_weight'].min():.2%}")
    return (
        calendar_agreement,
        index_reconstruction,
        price_check_names,
        price_column_coverage,
        price_findings,
        price_flags,
        price_severities,
    )


@app.cell
def _(
    DATA_ISSUES_PATH,
    duplicate_listings,
    duplicate_permatickers,
    duplicate_symbols,
    early_end,
    impossible_moves,
    late_start,
    listings_without_row,
    non_positive_prices,
    not_carried,
    pandas,
    price_check_names,
    price_flags,
    price_severities,
    refused,
    schema_drift,
    seed_rows,
    short_history,
    spliced,
    split_traded_value,
    status_disagreement,
):
    _not_catalogued = seed_rows.loc[seed_rows["match"] == "not in catalogue", "index_identifier"].tolist()
    _duplicates = sorted(
        set(duplicate_symbols) | set(duplicate_listings) | set(duplicate_permatickers)
    )
    _checks = (
        ("not in the catalogue (index listing Sharadar does not list)", "survivorship", _not_catalogued),
        ("missing file (Sharadar does not carry the listing)", "survivorship", not_carried),
        ("missing file (refused by the provider, or never asked)", "blocking", refused),
        ("schema drift", "blocking", schema_drift),
        ("no usable signal (history shorter than the warm-up)", "blocking", short_history),
        ("unusable values (zero or negative prices)", "blocking", non_positive_prices),
        ("impossible daily move (the adjusted price multiplies by more than six)", "blocking", impossible_moves),
        ("traded value across a split (volume adjusted twice, missed by the curator)", "blocking", split_traded_value),
        ("spliced (the file runs outside the security's own span; only the span is read)", "masked", spliced),
        ("late start (no prices when the floor opens, 1999-12-31)", "expected", late_start),
        ("status disagreement (series ends early, catalogue still calls it listed)", "blocking", status_disagreement),
        ("early end (last price before the panel ends: delisted, acquired or halted)", "expected", early_end),
        ("keys used twice (a price key, index key or permaticker on two rows)", "blocking", _duplicates),
        ("listing with no seed row (weighted by the index, absent from the seed)", "blocking", listings_without_row),
        # A gap inside a series is blocking because both blueprints of that date pre-registered it so; the open
        # off the close's scale and the frozen price while the volume trades on the owner's word of
        # 2026-12-10; the other price checks are reported.
        *(
            (
                f"{_check} (section 4.1; Universe/Price_Findings.csv)",
                price_severities[_check],
                price_flags[_check],
            )
            for _check in price_check_names
        ),
    )
    issues = pandas.DataFrame([
        {
            "check": _name,
            "severity": _severity,
            "count": len(_identifiers),
            "identifiers": " ".join(_identifiers),
        }
        for _name, _severity, _identifiers in _checks
    ])
    issues.to_csv(DATA_ISSUES_PATH, index=False)
    print(f"wrote {DATA_ISSUES_PATH}")
    issues[["check", "severity", "count"]]
    return


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5 · When the universe is actually usable

    A file that starts in 2010 gives no signal in 2010. Every feature has a warm-up, and a five-year
    one moves the honest start of a backtest by five years.

    **The date that matters is the first day on which the universe can be both priced and
    signalled** — every security in it, or the share of it the strategy declares, with the shortfall
    published beside every result. A shortfall is a member the provider does not carry, never a listing
    whose key did not join. Before that date the strategy is choosing from a smaller menu than it
    appears to be, and a backtest that starts earlier is quietly comparing books drawn from different
    universes. Nothing else in the pipeline says so, which is why it is answered here.

    Write the coverage per date, and the date itself, to files of their own beside the master, so the
    analyzer and every experiment read the same first date rather than retype it.

    ### The sealed period

    **Decide here, before the analyzer looks, which part of the history no experiment sees.** Every
    screen and every iteration spends the dates it runs on: a feature screened over the whole window
    has already seen its end. A sealed period is kept back to confirm a rule once it is frozen, so
    the strategy has evidence out of sample before months of paper trading.

    **There is no default share.** Print the facts the choice rests on — how long the window is, how
    many rebalances a candidate period would hold at the strategy's frequency, which of the
    benchmark's drawdowns and regimes each candidate covers — and the owner chooses: a final block of
    time, long enough to reject something; a holdout of names, part of the seed drawn at random with
    a fixed seed and kept in a file beside the window, for a rule that ranks across names;
    walk-forward or purged cross-validation with an embargo, for a rule that is refitted; or none,
    with the reason. A period too short to reject anything is no evidence, and saying so is the
    honest answer.

    Write its first date to the window file as `sealed_from`, empty for none, and the choice and its
    reason to `RESULTS.md`, under *The sealed period*. The analyzer and every experiment stop the day
    before it unless a blueprint opens it.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    A file that starts in 1999 gives no golden cross until its 200th day, and a member Sharadar does
    not price gives none at all. **The date that matters is the first day from which this repository
    can price, and signal, the index it says it trades**: the owner's rule of 2026-10-05, kept on
    2026-11-16 — the window opens on the later of the floor, 1999-12-31, and the first date from
    which the members with a price and 200 days of history behind it on that date hold at least 90%
    of the index's weight on every date to the window's end.

    The coverage is written per date to `Universe/Coverage.csv`, and the share the index loses is
    **the survivorship cost**, quoted beside every result.
    """)
    return


@app.cell
def _(
    SEALED_FROM,
    COVERAGE_PATH,
    COVERAGE_REQUIRED,
    PANEL_END,
    PRICE_COLUMN,
    WARM_UP_DAYS,
    WINDOW_FLOOR,
    WINDOW_PATH,
    hand_supplied,
    holdings,
    pandas,
    price_frames,
):
    _keys = hand_supplied.read_listing_keys()
    _window_dates = holdings.index[(holdings.index >= WINDOW_FLOOR) & (holdings.index <= PANEL_END)]
    _on_window = holdings.loc[_window_dates]
    _signalled = pandas.DataFrame(False, index=_window_dates, columns=holdings.columns)
    _priced = pandas.DataFrame(False, index=_window_dates, columns=holdings.columns)

    for _listing in holdings.columns:
        _symbol = _keys.get(_listing)

        if _symbol is None or _symbol not in price_frames:
            continue

        _series = price_frames[_symbol].set_index("m_date")[PRICE_COLUMN]
        _history = _series.notna().cumsum()
        _priced[_listing] = _series.reindex(_window_dates).notna().to_numpy()
        _signalled[_listing] = (
            _history.reindex(_window_dates, method="ffill").fillna(0) >= WARM_UP_DAYS
        ).to_numpy() & _priced[_listing].to_numpy()

    _members = _on_window > 0
    _index_weight = _on_window.sum(axis=1)
    _priced_weight = _on_window.where(_priced, 0.0).sum(axis=1)
    _signalled_weight = _on_window.where(_signalled, 0.0).sum(axis=1)
    coverage_share = _signalled_weight / _index_weight
    coverage = pandas.DataFrame({
        "members": _members.sum(axis=1),
        "members_priced": (_members & _priced).sum(axis=1),
        "members_signalled": (_members & _signalled).sum(axis=1),
        "index_weight": _index_weight.round(6),
        "priced_weight": _priced_weight.round(6),
        "signalled_weight": _signalled_weight.round(6),
        "coverage": coverage_share.round(6),
        "survivorship_cost": (1 - _priced_weight / _index_weight).round(6),
    })
    coverage.index.name = "m_date"
    coverage.to_csv(COVERAGE_PATH)
    _short = coverage_share[coverage_share < COVERAGE_REQUIRED]
    window_start = (
        _window_dates[_window_dates > _short.index.max()].min()
        if len(_short) > 0
        else _window_dates.min()
    )
    print(f"coverage on the floor, {WINDOW_FLOOR.date()}: {coverage_share.iloc[0]:.2%}")
    print(f"dates below {COVERAGE_REQUIRED:.0%}: {len(_short)}")
    print(f"THE WINDOW OPENS ON {window_start.date()} and closes on {PANEL_END.date()}")
    print(f"the sealed period: {'none' if SEALED_FROM is None else f'from {SEALED_FROM.date()}'}")
    pandas.DataFrame([{
        "window_start": window_start.date().isoformat(),
        "window_end": PANEL_END.date().isoformat(),
        "coverage_required": COVERAGE_REQUIRED,
        "coverage_on_floor": round(float(coverage_share.iloc[0]), 6),
        "sealed_from": "" if SEALED_FROM is None else SEALED_FROM.date().isoformat(),
    }]).to_csv(WINDOW_PATH, index=False)
    by_year = coverage.groupby(coverage.index.year).agg(
        members=("members", "mean"),
        members_priced=("members_priced", "mean"),
        coverage_mean=("coverage", "mean"),
        coverage_min=("coverage", "min"),
        survivorship_cost_max=("survivorship_cost", "max"),
    )
    print(by_year.round(4).to_string())
    return (window_start,)


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6 · Handoff

    | Output | Consumed by |
    | --- | --- |
    | `Universe/Security_Master.csv` | `Data/refinery.py`, which joins its columns onto the panel as `current_*` |
    | `Universe/Data_Issues.csv` | the caveats section of every `FINDINGS_N.md`; its blocking rows are each experiment's exclusions |
    | the usable date, and the sealed period | the analyzer and the experiment, which stop before the sealed period, and `BLUEPRINT_N.md` before any rule exists |

    ## Open items to carry forward

    | # | Item | Why it matters |
    | --- | --- | --- |
    | 1 | **Classification is a snapshot, not a history.** | A security reclassified mid-window is misattributed before its move. The `current_*` prefix marks exactly this. |
    | 2 | **The last day of a delisted name is unaudited.** Nothing here checks whether a truncated series ends on a real final price or on a provider gap. | On a universe that retains delisted names, the missing returns are disproportionately the bad ones. |
    | 3 | **Inception dates come from the provider, not from the price file.** | The price file is what the backtest actually trades; the master is what a reader believes. Where they disagree, say so. |
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    | Output | Consumed by |
    | --- | --- |
    | `Universe/Security_Master.csv` | `Data/refinery.py`, which joins its columns onto the panel as `current_*` |
    | `Universe/Data_Issues.csv` | the caveats of every `FINDINGS_N.md`; its blocking rows are the experiment's exclusions |
    | `Universe/Coverage.csv` | the survivorship row of `RESULTS.md` and `FINDINGS_1.md` |
    | `Universe/Price_Findings.csv`, `Universe/Index_Reconstruction.csv` | the owner's review before any experiment; `RESULTS.md`, *Before any experiment* |
    | `Universe/Window.csv` | the analyzer, which screens over the same window, and the experiment; its `sealed_from` is empty, since US-Golden-Flow keeps no sealed period |
    | the window's first date | `JOURNAL_1.md`, then `BLUEPRINT_1.md`, before any rule exists |

    | # | Item | Why it matters |
    | --- | --- | --- |
    | 1 | **Classification is a snapshot, not a history.** | A security reclassified mid-window is misattributed before its move. The `current_*` prefix marks exactly this. |
    | 2 | **The last day of a delisted name is Sharadar's last trade**, often over the counter after the exchange dropped it. | A held name is sold at the close of its last priced day; a delisting return after it (a cash-out, a write-off) is not in any file. |
    | 3 | **The catalogue is a snapshot**, the newest one cached by `Universe/seed.py`. | A listing added to Sharadar later is "not in the catalogue" until the seed is rebuilt with `--refresh`. |
    """)
    return


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7 · Verify

    **Assertions that raise when this stage's output is wrong**, read back from the files this notebook
    wrote rather than from the variables that wrote them. A check that prints is one somebody has to
    read; one that raises stops the run, so a notebook that reaches its last cell is one whose outputs
    hold. At the least:

    - `Universe/Security_Master.csv` has one row per identifier in the seed, each once, and no
      identifier the seed lacks;
    - `Universe/Data_Issues.csv` has a row for every check section 4 runs, each with a count;
    - the downloaded files and the register's missing ones account for the whole seed;
    - section 5 found a date from which the universe is usable;
    - the window file holds the sealed period the owner chose, `sealed_from`, or says there is none;
    - for a seed taken from an index: every listing the index weights from the window's floor, the
      earliest date it may open, is a row of the seed under `index_identifier`; every row with no
      `main_identifier` is named in the register; no `main_identifier` or `index_identifier` appears
      twice; and no two rows hold one identity over the same dates — a renamed security's two rows
      follow each other.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **Assertions that raise when this stage's output is wrong**, read back from the files this
    notebook wrote rather than from the variables that wrote them:

    - the security master has one row per price key in the seed, each once, and no key the seed
      lacks;
    - Sharadar's catalogue gave a span to more than 90% of the seed's rows: a catalogue read wrong
      writes every member as not in it, and every stage after it still runs;
    - the register has a row for every check section 4 runs, each with a count, and its
      structural rows — keys twice, listings with no row — are empty;
    - every price check of section 4.1 ran: its register row is there, `blocking` for the gap in
      the dates, the open off the close's scale and the frozen price while the volume trades, and
      `reported` for the other five, with the count of names `Universe/Price_Findings.csv` gives it
      — for the two blocking on the owner's word, the names found on a member's day;
    - section 4.1 read real prices: the open, high, low, unadjusted close and volume each fill
      more than 90% of the rows it checked, and its trading calendar holds at least 95% of the
      holdings' dates inside the window;
    - the index was rebuilt on every window date: `Universe/Index_Reconstruction.csv` has the
      desk's return and the gap on each, and the curated files price more than 90% of the index's
      weight on each;
    - the downloaded files and the missing ones account for every key in the seed;
    - the desk's mask and ticker list agree with the holdings;
    - section 5 found a window, and from its first date to its last the members Sharadar prices and
      signals hold at least 90% of the index's weight.
    """)
    return


@app.cell
def _(
    SEALED_FROM,
    COVERAGE_PATH,
    COVERAGE_REQUIRED,
    DATA_ISSUES_PATH,
    INDEX_RECONSTRUCTION_PATH,
    PANEL_END,
    PRICE_FINDINGS_PATH,
    SECURITY_MASTER_PATH,
    SEED_PATH,
    WINDOW_FLOOR,
    WINDOW_PATH,
    calendar_agreement,
    identifiers,
    mask_disagreements,
    missing_files,
    pandas,
    price_check_names,
    price_column_coverage,
    price_frames,
    price_severities,
    tickers_agree,
    weighted_listings,
    window_start,
):
    _seed = pandas.read_csv(SEED_PATH, dtype=str, keep_default_na=False)
    _priced = _seed[_seed["main_identifier"] != ""]
    _master = pandas.read_csv(SECURITY_MASTER_PATH)
    _issues = pandas.read_csv(DATA_ISSUES_PATH).set_index("check")
    _coverage = pandas.read_csv(COVERAGE_PATH, parse_dates=["m_date"]).set_index("m_date")
    _in_window = _coverage.loc[window_start:PANEL_END, "coverage"]
    _structural = _issues[
        _issues.index.str.startswith("keys used twice") | _issues.index.str.startswith("listing with no")
    ]
    _verifications = {
        "the catalogue spans more than 90% of the seed's rows": (
            (_seed["valid_from"] != "").mean() > 0.9
        ),
        "the master has one row per price key in the seed": len(_master) == len(_priced),
        "the master holds exactly the seed's keys": (
            set(_master["main_identifier"]) == set(_priced["main_identifier"])
        ),
        "the register holds every check, fourteen and section 4.1's": (
            len(_issues) == 14 + len(price_check_names)
        ),
        "every check has a count": bool(_issues["count"].notna().all()),
        "no key is used twice and every weighted listing has a row": int(_structural["count"].sum()) == 0,
        "files and missing files account for every key": (
            len(price_frames) + len(missing_files) == len(identifiers)
        ),
        "every weighted listing is a row of the seed": (
            weighted_listings <= set(_seed["index_identifier"])
        ),
        "the desk's mask agrees with its weights": mask_disagreements == 0,
        "the desk's ticker list names the holdings' columns": tickers_agree,
        "the window has a first date": pandas.notna(window_start),
        "the window opens no earlier than the floor": window_start >= WINDOW_FLOOR,
        "the window file says the same": (
            pandas.read_csv(WINDOW_PATH)["window_start"].iloc[0] == window_start.date().isoformat()
        ),
        "the window file names the sealed period chosen, none here": (
            pandas.read_csv(WINDOW_PATH, dtype=str, keep_default_na=False)["sealed_from"].iloc[0]
            == ("" if SEALED_FROM is None else SEALED_FROM.date().isoformat())
        ),
        "coverage holds the owner's share on every window date": bool(
            (_in_window >= COVERAGE_REQUIRED).all()
        ),
    }
    # Section 4.1: every price check ran, its row at the severity the blueprints and the owner gave
    # it -- the gap in the dates, the open off the close's scale and the frozen price while the
    # volume trades blocking, the rest reported -- with the names its findings give it, the two
    # owner's checks counting only the names found on a member's day.
    _findings = pandas.read_csv(PRICE_FINDINGS_PATH)
    _owner_blocking = {
        "gap in the dates": "blocking",
        "open off the close's scale": "blocking",
        "frozen price while the volume trades": "blocking",
    }
    _rebuilt = pandas.read_csv(INDEX_RECONSTRUCTION_PATH, parse_dates=["m_date"]).set_index("m_date")

    for _check in price_check_names:
        _rows = _issues[_issues.index.str.startswith(f"{_check} (section 4.1")]
        _counted = _findings["check"] == _check

        if _check in ("open off the close's scale", "frozen price while the volume trades"):
            _counted &= _findings["member_that_day"].astype(bool)

        _names = _findings.loc[_counted, "identifier"].nunique()
        _severity = _owner_blocking.get(_check, "reported")
        _verifications[f"section 4.1 ran: {_check}"] = (
            len(_rows) == 1
            and _rows["severity"].iloc[0] == _severity
            and int(_rows["count"].iloc[0]) == _names
        )

    # A check that read empty columns, or a calendar missing dates, finds nothing and passes; so
    # each price column must fill most rows, and the calendar must hold the window's dates.
    for _column, _share in price_column_coverage.items():
        _verifications[f"section 4.1 read {_column} on more than 90% of its rows"] = _share > 0.9

    for _name, _share in calendar_agreement.items():
        _verifications[f"section 4.1's calendar: {_name} is 95% or more"] = _share >= 0.95
    _rebuilt_window = _rebuilt.loc[window_start:PANEL_END]
    _verifications["the index was rebuilt on every window date"] = bool(
        len(_rebuilt_window) > 0
        and _rebuilt_window["rebuilt_return"].notna().all()
        and _rebuilt_window["desk_return"].notna().all()
        and _rebuilt_window["gap"].notna().all()
    )
    _verifications["the curated files price over 90% of the index on every window date"] = bool(
        len(_rebuilt_window) > 0 and (_rebuilt_window["priced_share_of_weight"] > 0.9).all()
    )
    _verifications["Price_Findings.csv says which findings fall on a member's day"] = (
        "member_that_day" in _findings.columns
    )
    _verifications["the notebook's severities are the ones the owner gave"] = all(
        price_severities[_check] == _owner_blocking.get(_check, "reported")
        for _check in price_check_names
    )
    _failed = [
        _name
        for _name, _passed in _verifications.items()
        if not _passed
    ]

    if len(_failed) > 0:
        _message = f"the universe failed verification: {'; '.join(_failed)}"

        raise AssertionError(_message)

    print(f"verified: {len(_verifications)} checks on the master, the register and the coverage")
    return


# --- example: end ---


if __name__ == "__main__":
    app.run()
