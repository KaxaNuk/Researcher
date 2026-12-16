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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 0 · Setup

    Read the record through `record.py`, from where `Config/.env` says `daily_update.py` writes it, by
    the setting's name; a connection string is never shown. Read each book's `FREEZE.json`. With more
    than one book, let the reader pick.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1 · What it holds today

    The newest day of the record: each holding, its weight, the cash, and **the date the weights were
    struck**, since between two rebalances the names stay and only their weights drift. Simulated, and
    never a recommendation to buy them.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2 · How it has done

    The book against its index and its control over the three windows, the line between them drawn on
    the chart, and the engine's own statistics for each. A window too short to read says so.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3 · Does it behave like its backtest?

    Each diagnostic of the newest day beside its band from `BITACORA.md`, how far the book is from its
    kill switch, and the flags: what each one means, and which are new today. A flag that comes every
    day, as from an index file behind the day, hides a new one among the old.
    """)
    return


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


if __name__ == "__main__":
    app.run()
