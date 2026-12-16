import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Paper trading — what the frozen book holds, and how it has done

    **To look, never to decide.** `daily_update.py` runs each book after the close and writes the
    record; this notebook only reads that record back. It computes no performance figure: every value
    and statistic here is the KaxaNuk Backtest Engine's, as the record holds it.

    **In plain words:** the page where the owner sees the portfolio. **It prevents** a book on paper
    that nobody looks at.

        uv run marimo run Paper_Trading/paper_trading_marimo.py

    or as a script, which prints the newest day and runs Verify:
    `uv run python Paper_Trading/paper_trading_marimo.py`.

    **Three windows, one rule.** *In sample* is the experiment's window, the prices the rule was
    designed on; *out of sample* is every day after it; *since the freeze* is every day since
    `promote.py` froze the book. A month on paper is read for whether the book behaves like its
    backtest, never for skill.

    **In the template this notebook holds no code:** each section below says what is expected in it.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    **To look, never to decide.** `daily_update.py` runs each book after the close and writes the
    record, `Paper_Trading/Record/` or the database `Config/.env` names; this notebook only reads
    that record back. It computes no performance figure: every value and statistic below is the
    KaxaNuk Backtest Engine's, as the record holds it. Open it after a day's run:

    **Hypothetical:** the backtest part is one of the portfolios tested in this repository; past
    returns do not guarantee future returns. Research, never investment advice.
    """)
    return


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 0 · Setup

    Read the record through `record.py`, from where `Config/.env` says `daily_update.py` writes it, by
    the setting's name; a connection string is never shown. Read each book's `FREEZE.json`. With more
    than one book, let the reader pick.
    """)
    return


# --- example: begin ---


@app.cell
def _():
    import json
    import os
    import pathlib
    import sys

    import dotenv
    import matplotlib.dates
    import matplotlib.pyplot
    import matplotlib.ticker
    import pandas

    PAPER_DIRECTORY = pathlib.Path(__file__).resolve().parent
    REPOSITORY_DIRECTORY = PAPER_DIRECTORY.parent
    sys.path.insert(0, str(PAPER_DIRECTORY))

    import record  # noqa: E402 - the path above has to exist first

    # Where the record is read from: the same two settings `daily_update.py` writes it with, read
    # by name; the database's connection string is never shown.
    dotenv.load_dotenv(
        REPOSITORY_DIRECTORY / "Config" / ".env",
        override=False,
    )
    SINKS = tuple(
        sink.strip()
        for sink in os.environ.get("PAPER_TRADING_SINKS", "local").split(",")
        if sink.strip()
    )
    DATABASE = os.environ.get("PAPER_TRADING_DATABASE", "") or str(record.DEFAULT_DATABASE)
    # The engine's statistics shown for each window, as the engine names them.
    SHOWN_STATISTICS = {
        "Annualized Return (CAGR)": "CAGR",
        "Annualized Volatility": "volatility",
        "Portfolio Sharpe Ratio": "Sharpe",
        "Max Drawdown": "max drawdown",
        "Total Return": "total return",
    }
    WINDOW_NAMES = {
        "whole": "whole history",
        "after_window": "out of sample",
        "since_freeze": "since the freeze",
    }
    frozen = {
        _path.parent.name: json.loads(_path.read_text(encoding="utf-8"))
        for _path in sorted(PAPER_DIRECTORY.glob("Paper_Trading_*/FREEZE.json"))
    }
    tables = {
        _name: record.read_table(
            _name,
            SINKS,
            DATABASE,
        )
        for _name in record.KEYS
    }
    print(f"record read from {', '.join(SINKS)}; frozen books: {', '.join(frozen) or 'none'}")
    print({_name: len(_table) for _name, _table in tables.items()})
    return (
        SHOWN_STATISTICS,
        WINDOW_NAMES,
        frozen,
        matplotlib,
        pandas,
        tables,
    )


@app.cell(hide_code=True)
def _(frozen, mo, tables):
    _books = sorted(set(frozen) | set(tables["runs"]["book"].dropna().astype(str)))
    book_choice = mo.ui.dropdown(
        options=_books or ["none"],
        value=(_books or ["none"])[-1],
        label="Book",
    )
    _rows = sorted(set(tables["performance"]["cost_row"].dropna().astype(str)))
    row_choice = mo.ui.dropdown(
        options=_rows or ["0.75 cents a share"],
        value=(_rows or ["0.75 cents a share"])[0],
        label="Cost row",
    )
    mo.hstack([book_choice, row_choice], justify="start")
    return book_choice, row_choice


@app.cell(hide_code=True)
def _(book_choice, frozen, mo, pandas, tables):
    # The book's three dates: where its experiment's window ends, when it was frozen, and the
    # newest day the record holds.
    book = book_choice.value
    freeze = frozen.get(book, {})
    freeze_date = pandas.Timestamp(freeze["freeze_date"]) if "freeze_date" in freeze else None
    runs = tables["runs"][tables["runs"]["book"] == book].sort_values("as_of")
    performance = tables["performance"][tables["performance"]["book"] == book].copy()
    # The latest value the engine priced, the first one where no later run repriced it.
    performance["shown_value"] = performance["latest_value"].fillna(performance["value"])
    _after = performance.loc[performance["window"] == "after_window", "date"]
    out_of_sample_start = _after.min() if len(_after) > 0 else None
    newest_day = runs["as_of"].max() if len(runs) > 0 else None
    _rows = [
        ("Frozen on", freeze_date.date() if freeze_date is not None else "not frozen yet"),
        ("From the commit", str(freeze.get("commit", ""))[:10] or "—"),
        ("Signed off", freeze.get("sign_off", "—")),
        (
            "Out of sample from",
            out_of_sample_start.date() if out_of_sample_start is not None else "no day yet",
        ),
        ("Newest day in the record", newest_day.date() if newest_day is not None else "none"),
        ("Days run", len(runs)),
        ("Last status", runs["status"].iloc[-1] if len(runs) > 0 else "—"),
    ]
    mo.vstack([
        mo.md(f"### {book}"),
        mo.ui.table(
            pandas.DataFrame(_rows, columns=["", "value"]),
            selection=None,
            pagination=False,
        ),
    ])
    return book, freeze_date, newest_day, out_of_sample_start, performance, runs


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 · What it holds today

    The newest day of the record: each holding, its weight, the cash, and **the date the weights were
    struck**, since between two rebalances the names stay and only their weights drift. Simulated, and
    never a recommendation to buy them.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(book, mo, tables):
    _days = sorted(
        tables["books"].loc[tables["books"]["book"] == book, "as_of"].dropna().unique(),
    )
    _labels = [str(_day)[:10] for _day in _days]
    day_choice = mo.ui.dropdown(
        options=_labels or ["none"],
        value=(_labels or ["none"])[-1],
        label="Day",
    )
    mo.vstack([
        mo.md(r"""
        ### The portfolio on a day

        The weights in force at that day's close, as the book was last struck on or before it: what
        a person would have held. The control's beside it. Weights are shares of the book.
        """),
        day_choice,
    ])
    return (day_choice,)


@app.cell(hide_code=True)
def _(book, day_choice, mo, pandas, tables):
    _books = tables["books"]
    _day = pandas.Timestamp(day_choice.value) if day_choice.value != "none" else None
    _held = _books[(_books["book"] == book) & (_books["as_of"] == _day)]
    holdings = pandas.DataFrame(columns=["book", "control"])

    if len(_held) > 0:
        holdings = _held.pivot_table(
            index="identifier",
            columns="series",
            values="weight",
            aggfunc="sum",
        ).reindex(columns=["book", "control"]).fillna(0.0).sort_values(
            ["book", "control"],
            ascending=False,
        )
    _struck_on = (
        str(_held.loc[_held["series"] == "book", "struck_on"].max())[:10]
        if len(_held) > 0
        else "—"
    )
    _diagnostics = tables["diagnostics"]
    _measures = _diagnostics[(_diagnostics["book"] == book) & (_diagnostics["date"] == _day)]
    _flags = tables["flags"]
    _flags_on_day = _flags[(_flags["book"] == book) & (_flags["as_of"] == _day)]
    _names = int((holdings["book"] > 0).sum())
    _weights_shown = holdings.mul(100).round(2).reset_index()
    _flag_view = (
        mo.ui.table(
            _flags_on_day[["kind", "detail"]].reset_index(drop=True),
            selection=None,
            pagination=False,
            label="Flags",
        )
        if len(_flags_on_day) > 0
        else mo.md("_No flag that day._")
    )
    mo.vstack([
        mo.md(f"**{day_choice.value}**: last struck on {_struck_on}; {_names} names in the book"),
        mo.hstack(
            [
                mo.ui.table(
                    _weights_shown,
                    selection=None,
                    pagination=False,
                    label="Weights when last struck, %",
                ),
                mo.vstack([
                    mo.ui.table(
                        _measures[["measure", "value"]].reset_index(drop=True),
                        selection=None,
                        pagination=False,
                        label="Diagnostics",
                    ),
                    _flag_view,
                ]),
            ],
            align="start",
        ),
    ])
    return (holdings,)


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 · How it has done

    The book against its index and its control over the three windows, the line between them drawn on
    the chart, and the engine's own statistics for each. A window too short to read says so.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The whole history: in sample, out of sample, since the freeze

    The engine's value of the book, its control and the benchmarks over the whole history, from
    the newest run, on a log scale. Grey is the experiment's window, the prices the rule was chosen
    on; white is out of sample; the dashed line is the freeze.
    """)
    return


@app.cell(hide_code=True)
def _(freeze_date, matplotlib, out_of_sample_start, performance, row_choice):
    _whole = performance[
        (performance["window"] == "whole") & (performance["cost_row"] == row_choice.value)
    ]
    _figure, _axis = matplotlib.pyplot.subplots(figsize=(11, 5))

    for _series, _frame in _whole.groupby("series"):
        _line = _frame.sort_values("date")
        _axis.plot(
            _line["date"],
            _line["shown_value"],
            label=_series,
            linewidth=1.6 if _series == "book" else 1.0,
        )

    if out_of_sample_start is not None and len(_whole) > 0:
        _axis.axvspan(
            _whole["date"].min(),
            out_of_sample_start,
            color="0.92",
            label="in sample",
        )

    if freeze_date is not None:
        _axis.axvline(
            freeze_date,
            color="0.2",
            linestyle="--",
            linewidth=1.0,
            label="frozen",
        )

    _axis.set_yscale("log")
    _axis.set_title(f"Whole history, {row_choice.value}")
    _axis.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    _axis.legend(loc="upper left")
    _axis.grid(alpha=0.3)
    _figure.tight_layout()
    _figure
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Out of sample and since the freeze

    Each window priced on its own, from the book in force on its first day: the engine's value of
    the book and its control, and the engine's statistics as of the newest run. A window of fewer
    than two trading days is not priced, so the first day after the freeze shows nothing yet.
    """)
    return


@app.cell(hide_code=True)
def _(matplotlib, performance, row_choice):
    _windows = [
        _window
        for _window in ("after_window", "since_freeze")
        if ((performance["window"] == _window) & (performance["cost_row"] == row_choice.value)).any()
    ]
    _figure, _axes = matplotlib.pyplot.subplots(
        1,
        max(len(_windows), 1),
        figsize=(11, 4),
        squeeze=False,
    )

    for _axis, _window in zip(_axes[0], _windows, strict=False):
        _frame = performance[
            (performance["window"] == _window) & (performance["cost_row"] == row_choice.value)
        ]

        for _series, _line in _frame.groupby("series"):
            _ordered = _line.sort_values("date")
            _axis.plot(
                _ordered["date"],
                _ordered["shown_value"],
                label=_series,
                linewidth=1.6 if _series == "book" else 1.0,
            )

        _axis.set_title(f"{_window.replace('_', ' ')}, {row_choice.value}")
        _axis.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y-%m-%d"))
        _axis.tick_params(axis="x", rotation=30)
        _axis.legend(loc="upper left")
        _axis.grid(alpha=0.3)

    if len(_windows) == 0:
        _axes[0][0].set_title("no window after the experiment's priced yet")

    _figure.tight_layout()
    _figure
    return


@app.cell(hide_code=True)
def _(SHOWN_STATISTICS, WINDOW_NAMES, book, mo, newest_day, pandas, row_choice, tables):
    _statistics = tables["statistics"]
    _latest = _statistics[
        (_statistics["book"] == book)
        & (_statistics["as_of"] == newest_day)
        & (_statistics["cost_row"] == row_choice.value)
        & (_statistics["statistic"].isin(SHOWN_STATISTICS))
    ]
    statistics_table = pandas.DataFrame()

    if len(_latest) > 0:
        statistics_table = _latest.assign(
            window=_latest["window"].map(WINDOW_NAMES),
            statistic=_latest["statistic"].map(SHOWN_STATISTICS),
        ).pivot_table(
            index=["window", "series"],
            columns="statistic",
            values="value",
        ).round(4)

    mo.vstack([
        mo.md(f"**The engine's statistics as of {newest_day.date() if newest_day is not None else '—'}, {row_choice.value}**"),
        mo.ui.table(statistics_table.reset_index(), selection=None, pagination=False)
        if len(statistics_table) > 0
        else mo.md("_No statistics in the record yet._"),
    ])
    return


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 · Does it behave like its backtest?

    Each diagnostic of the newest day beside its band from `BITACORA.md`, how far the book is from its
    kill switch, and the flags: what each one means, and which are new today. A flag that comes every
    day, as from an index file behind the day, hides a new one among the old.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo, runs):
    mo.vstack([
        mo.md(r"""
        ### Every day run

        One row a day: its status — clean, flagged or stopped — and the run's own summary line.
        """),
        mo.ui.table(
            runs[["as_of", "status", "summary"]].sort_values("as_of", ascending=False).reset_index(drop=True),
            selection=None,
        )
        if len(runs) > 0
        else mo.md("_No day run yet: `daily_update.py` has not written this book's record._"),
    ])
    return


# --- example: end ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4 · Verify

    Reads the record back and **raises**: the newest run finished, no day's holdings are more than
    fully invested or negative, no name is above the rule's cap plus its drift, and every table ends on
    the same day. Holdings and cash are not asked to sum to one: the record keeps the weights as last
    struck and the cash of the day. With no book on paper it says so and passes.
    """)
    return


# --- example: begin ---


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **In US-Golden-Flow.**

    Reads the record back and **raises** where it contradicts itself: a day's book more than fully
    invested or holding a negative weight; a window starting before the day it names; a since-the-
    freeze window starting before the freeze; a day with performance but no run. A record that has
    no day yet passes, and says so.
    """)
    return


@app.cell
def _(book, freeze_date, out_of_sample_start, pandas, performance, runs, tables):
    verifications = {}
    _books = tables["books"][tables["books"]["book"] == book]

    if len(runs) == 0:
        print(f"{book}: no day in the record yet; nothing to verify")
    else:
        _invested = _books[_books["series"] == "book"].groupby("as_of")["weight"].sum()
        verifications["no day's book more than fully invested"] = bool((_invested <= 1.0 + 1e-6).all())
        verifications["no negative weight held"] = bool((_books["weight"] >= -1e-12).all())
        verifications["every day with a book has a run"] = set(_books["as_of"]) <= set(runs["as_of"])

        if out_of_sample_start is not None:
            _whole_book = performance[(performance["window"] == "whole") & (performance["series"] == "book")]
            verifications["out of sample starts after the whole history does"] = bool(
                out_of_sample_start > _whole_book["date"].min()
            )

        _since = performance[performance["window"] == "since_freeze"]

        if len(_since) > 0:
            verifications["since the freeze starts on or after the freeze"] = bool(
                freeze_date is not None and _since["date"].min() >= freeze_date
            )

        _failed = [
            _name
            for _name, _passed in verifications.items()
            if not _passed
        ]

        if len(_failed) > 0:
            _message = f"the paper record failed verification: {'; '.join(_failed)}"

            raise AssertionError(_message)

        print(f"{book}: verified {len(verifications)} checks over {len(runs)} days run")
    return


# --- example: end ---


if __name__ == "__main__":
    app.run()
