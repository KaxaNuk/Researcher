"""
Draw the pitch deck's charts of the runs, from the files the experiments wrote.

No chart computes a performance number: each one draws what the KaxaNuk Backtest Engine left on
disk. The words come from the deck's language file. The small drawings with a few quoted figures
are in the deck's text, beside the sentence they go with.
"""

import math
import pathlib

import pandas

__all__ = [
    "falls",
    "falls_one",
    "growth",
    "growth_one",
    "holdings",
    "lead",
]

ROOT = pathlib.Path(__file__).resolve().parents[2]
ONE = ROOT / "Experiments" / "Experiment_1" / "Backtest"
TWO = ROOT / "Experiments" / "Experiment_2"

INDEX = "KN US Equity Core"
RULE = "golden_cross_recent_high"
CROSS = "golden_cross_50_200"

GREY = "#8C877E"
INK = "#121110"
LIGHT = "#C9C4BB"
PINK = "#F0917F"
RED = "#E84328"

WIDTH = 1728
LEFT = 96
YEARS = range(
    2000,
    2027,
    5,
)

# Each book's colour, in the order the lines are drawn: the one to read is on top.
BOOKS_ONE = {
    INDEX: INK,
    "no_cross": GREY,
    CROSS: RED,
}
BOOKS_TWO = {
    INDEX: INK,
    CROSS: GREY,
    RULE: RED,
}
FALLS_TWO = {
    CROSS: GREY,
    INDEX: INK,
    RULE: RED,
}

GROWTH_FLOOR = 150_000
GROWTH_TOP = 20_000_000
GROWTH_MARKS = {
    250_000: "$0.25M",
    1_000_000: "$1M",
    4_000_000: "$4M",
    16_000_000: "$16M",
}

# How many of the largest holdings each layer reaches, and its colour.
LAYERS = {
    1: RED,
    3: PINK,
    10: GREY,
    None: LIGHT,
}


def falls(words: dict) -> str:
    """Draw how far the final version, Experiment 1 and the index were below their last peak."""
    values = _values_two()
    values[CROSS] = _values_one()[CROSS]

    return _falls(
        values.dropna(),
        FALLS_TWO,
        words["falls"],
    )


def falls_one(words: dict) -> str:
    """Draw how far Experiment 1 and the index were below their last peak."""
    books = {
        INDEX: INK,
        CROSS: RED,
    }

    return _falls(
        _values_one(),
        books,
        words["falls"],
    )


def growth(words: dict) -> str:
    """Draw the value of one million dollars in the strategy, its control and the index."""
    names = {
        name: words[f"two_{name}"]
        for name in BOOKS_TWO
    }

    return _growth(
        _values_two(),
        BOOKS_TWO,
        names,
        words["growth"],
        470,
    )


def growth_one(words: dict) -> str:
    """Draw the value of one million dollars in Experiment 1, its control and the index."""
    names = {
        name: words[f"one_{name}"]
        for name in BOOKS_ONE
    }

    return _growth(
        _values_one(),
        BOOKS_ONE,
        names,
        words["growth"],
        396,
    )


def holdings(words: dict) -> str:
    """Draw how much of the portfolio its largest holdings were, at every rebalance."""
    weights = pandas.read_csv(TWO / "Portfolio" / f"{RULE}.csv", index_col="Ticker")
    dates = pandas.to_datetime(weights.columns)
    books = weights.fillna(0).set_axis(dates, axis="columns")
    height = 450
    plot = _plot(
        dates,
        10,
        height,
        370,
    )
    parts = []
    medians = []
    reached = {
        count: _largest(books, count)
        for count in LAYERS
    }
    nothing = pandas.Series(0.0, index=dates)
    floors = [nothing, *list(reached.values())[:-1]]
    layers = zip(
        LAYERS.items(),
        floors,
        strict=True,
    )
    for (count, colour), below in layers:
        there = _points(_shares(reached[count], plot), plot)
        back = _points(_shares(below, plot), plot)
        corners = " ".join([*there, *reversed(back)])
        parts.append(f'<polygon points="{corners}" fill="{colour}"/>')
        medians.append((reached[count] - below).median())

    for level in (
        0,
        0.5,
        1,
    ):
        down = plot["bottom"] - level * (plot["bottom"] - plot["top"])
        parts.append(
            _text(
                LEFT - 12,
                down + 8,
                _percent(level, 0),
                anchor="end",
            )
        )

    parts.extend(_years(plot, height))
    side = plot["right"] + 40
    colours = list(LAYERS.values())
    for place, name in enumerate(words["layers"]):
        top = 30 + place * 96
        colour = colours[-1 - place]
        share = _percent(medians[-1 - place], 0)
        size = f'x="{side}" y="{top}" width="30" height="30" rx="8"'
        parts.append(f'<rect {size} fill="{colour}"/>')
        parts.append(
            _text(
                side + 46,
                top + 26,
                name,
                kind="lb",
            )
        )
        parts.append(
            _text(
                side + 46,
                top + 58,
                f"{words['typically']} {share}",
            )
        )

    return _drawing(
        height,
        parts,
        words["holdings"],
    )


def lead(words: dict) -> str:
    """Draw the strategy's return less the index's, each calendar year, in points."""
    table = pandas.read_csv(TWO / "Backtest" / "calendar_years.csv", index_col="date").loc[2000:]
    leads = table[RULE] - table[INDEX]
    height = 560
    scale = (height - 144) / (leads.max() - leads.min())
    base = 44 + leads.max() * scale
    step = WIDTH / len(leads)
    parts = []
    for place, (year, points) in enumerate(leads.items()):
        left = place * step + 5
        tall = max(abs(points) * scale, 3)
        ahead = points > 0
        top = base - tall if ahead else base
        size = f'x="{left:.1f}" y="{top:.1f}" width="{step - 10:.1f}" height="{tall:.1f}" rx="6"'
        ours = _percent(table.loc[year, RULE], 1)
        theirs = _percent(table.loc[year, INDEX], 1)
        said = words["lead_year"].format(
            year=year,
            strategy=ours,
            index=theirs,
        )
        colour = RED if ahead else INK
        parts.append(f'<rect {size} fill="{colour}"><title>{said}</title></rect>')
        middle = left + (step - 10) / 2
        parts.append(
            _text(
                middle,
                top - 12 if ahead else base + tall + 30,
                _signed(round(points * 100)),
                anchor="middle",
                kind="v2",
            )
        )
        parts.append(
            _text(
                middle,
                height - 6,
                f"’{year % 100:02d}",
                anchor="middle",
            )
        )

    ends = f'x1="0" x2="{WIDTH}" y1="{base:.1f}" y2="{base:.1f}"'
    parts.append(f'<line {ends} stroke="{INK}" stroke-width="2"/>')

    return _drawing(
        height,
        parts,
        words["lead"],
    )


def _apart(ends: dict, gap: float) -> dict:
    """Return where each name goes, from the top down, so no two touch."""
    placed = {}
    for name in sorted(ends, key=ends.get):
        floor = max(placed.values(), default=-math.inf) + gap
        placed[name] = max(ends[name], floor)

    return placed


def _drawing(
    height: float,
    parts: list[str],
    label: str,
) -> str:
    """Return the whole SVG, with the sentence a screen reader says."""
    view = f'viewBox="0 0 {WIDTH} {height}"'
    opening = f'<svg {view} class="chart" role="img" aria-label="{label}">'

    return "".join(
        [
            opening,
            *parts,
            "</svg>",
        ]
    )


def _falls(
    values: pandas.DataFrame,
    books: dict,
    label: str,
) -> str:
    """Draw each book's fall from its last peak, week by week at its lowest."""
    height = 500
    plot = _plot(
        values.index,
        16,
        height,
        30,
    )
    scale = (plot["bottom"] - plot["top"]) / 0.8
    parts = []
    for level in (
        0,
        -0.2,
        -0.4,
        -0.6,
        -0.8,
    ):
        down = plot["top"] - level * scale
        parts.append(
            _rule(
                plot,
                down,
                0.6 if level == 0 else 0.14,
            )
        )
        parts.append(
            _text(
                LEFT - 12,
                down + 7,
                _percent(level, 0),
                anchor="end",
            )
        )

    parts.extend(_years(plot, height))
    under = values / values.cummax() - 1
    weeks = under.resample("W").min()
    days = weeks.index.where(weeks.index < values.index[-1], values.index[-1])
    heights = plot["top"] - weeks.set_axis(days) * scale
    for name, colour in books.items():
        points = _points(heights[name], plot)
        first = f"{LEFT},{plot['top']:.1f}"
        last = f"{plot['right']},{plot['top']:.1f}"
        corners = " ".join(
            [
                first,
                *points,
                last,
            ]
        )
        if colour == RED:
            parts.append(f'<polygon points="{corners}" fill="{RED}" fill-opacity=".22"/>')

        parts.append(
            _series(
                points,
                colour,
                4 if colour == RED else 3,
            )
        )

    return _drawing(
        height,
        parts,
        label,
    )


def _growth(
    values: pandas.DataFrame,
    books: dict,
    names: dict,
    label: str,
    height: float,
) -> str:
    """Draw one million dollars on a log scale, each line named at its end."""
    plot = _plot(
        values.index,
        12,
        height,
        290,
    )
    top = math.log10(GROWTH_TOP)
    scale = (plot["bottom"] - plot["top"]) / (top - math.log10(GROWTH_FLOOR))
    parts = []
    for level, mark in GROWTH_MARKS.items():
        down = plot["top"] + (top - math.log10(level)) * scale
        parts.append(
            _rule(
                plot,
                down,
                0.14,
            )
        )
        parts.append(
            _text(
                LEFT - 12,
                down + 7,
                mark,
                anchor="end",
            )
        )

    parts.extend(_years(plot, height))
    months = values.resample("ME").last()
    shown = pandas.concat(
        [
            values.iloc[[0]],
            months[months.index < values.index[-1]],
            values.iloc[[-1]],
        ]
    )
    heights = plot["top"] + (top - shown.map(math.log10)) * scale
    for name, colour in books.items():
        points = _points(heights[name], plot)
        parts.append(
            _series(
                points,
                colour,
                8 if colour == RED else 4,
            )
        )

    ends = heights.iloc[-1][list(books)].to_dict()
    right = plot["right"]
    for name, down in _apart(ends, 76).items():
        colour = books[name]
        end = ends[name]
        amount = f"${values[name].iloc[-1] / 1_000_000:.1f}M"
        route = f"M{right + 12},{end:.1f} L{right + 36},{down:.1f}"
        parts.append(f'<circle cx="{right}" cy="{end:.1f}" r="9" fill="{colour}"/>')
        parts.append(f'<path d="{route}" stroke="{colour}" stroke-width="2" fill="none"/>')
        parts.append(
            _text(
                right + 46,
                down + 6,
                amount,
                kind="big2",
                colour=RED if colour == RED else INK,
            )
        )
        parts.append(
            _text(
                right + 46,
                down + 34,
                names[name],
            )
        )

    return _drawing(
        height,
        parts,
        label,
    )


def _largest(books: pandas.DataFrame, count: int | None) -> pandas.Series:
    """Return the share of the `count` largest holdings on each date, or of all of them."""
    kept = count or len(books)
    shares = {}
    for day, weights in books.items():
        largest = weights.nlargest(kept)
        shares[day] = largest.sum()

    return pandas.Series(shares)


def _percent(value: float, digits: int) -> str:
    """Return a share as a percentage, with a real minus sign."""
    share = f"{value * 100:.{digits}f}%"

    return share.replace("-", "−")


def _plot(
    days: pandas.DatetimeIndex,
    top: float,
    height: float,
    margin: float,
) -> dict:
    """Return the plot's edges and the days it runs between."""
    return {
        "right": WIDTH - margin,
        "top": top,
        "bottom": height - 44,
        "first": days[0],
        "days": days[-1] - days[0],
    }


def _points(heights: pandas.Series, plot: dict) -> list[str]:
    """Return a series as the corners of its line."""
    passed = (heights.index - plot["first"]) / plot["days"]
    across = LEFT + passed * (plot["right"] - LEFT)
    pairs = zip(
        across,
        heights,
        strict=True,
    )

    return [
        f"{over:.1f},{down:.1f}"
        for over, down in pairs
    ]


def _rule(
    plot: dict,
    down: float,
    opacity: float,
) -> str:
    """Return a faint line across the plot."""
    ends = f'x1="{LEFT}" x2="{plot["right"]}" y1="{down:.1f}" y2="{down:.1f}"'

    return f'<line {ends} stroke="{INK}" stroke-opacity="{opacity}"/>'


def _series(
    points: list[str],
    colour: str,
    thickness: float,
) -> str:
    """Return one series as a line."""
    corners = " ".join(points)
    look = f'stroke="{colour}" stroke-width="{thickness}" stroke-linejoin="round"'

    return f'<polyline points="{corners}" fill="none" {look}/>'


def _shares(shares: pandas.Series, plot: dict) -> pandas.Series:
    """Return where each share of the portfolio falls on the plot."""
    return plot["top"] + (1 - shares) * (plot["bottom"] - plot["top"])


def _signed(points: int) -> str:
    """Return points with their sign, and zero without one."""
    sign = {
        True: "+",
        False: "−",
    }[points > 0]

    return f"{sign}{abs(points)}" if points else "0"


def _text(
    across: float,
    down: float,
    words: str,
    **style: str,
) -> str:
    """Return a label in one of the design's letters: `anchor`, `colour` and `kind` change it."""
    where = f'x="{across:.1f}" y="{down:.1f}" text-anchor="{style.get("anchor", "start")}"'
    look = f'class="{style.get("kind", "ax")}"'
    paint = f' style="fill:{style["colour"]}"' if "colour" in style else ""

    return f"<text {where} {look}{paint}>{words}</text>"


def _values_one() -> pandas.DataFrame:
    """Return the daily value of Experiment 1's rule, its control and the index, as priced."""
    columns = {}
    for name in (CROSS, "no_cross"):
        workbook = next(ONE.glob(f"{name}_per_share_0075*.xlsx"))
        sheet = pandas.read_excel(
            workbook,
            sheet_name="portfolio_bench_total_value",
            header=2,
            index_col=0,
        )
        columns[name] = sheet["Total_Portfolio_Value"]
        columns[INDEX] = sheet["KN_US_Equity_Core_Value"]

    values = pandas.DataFrame(columns)
    days = pandas.to_datetime(values.index)

    return values.set_axis(days)


def _values_two() -> pandas.DataFrame:
    """Return the daily value of the final version's books and the index, as the engine priced."""
    return pandas.read_csv(
        TWO / "Backtest" / "daily_values.csv",
        index_col="date",
        parse_dates=True,
    )


def _years(plot: dict, height: float) -> list[str]:
    """Return a label every five years under the plot."""
    labels = []
    for year in YEARS:
        day = pandas.Timestamp(f"{year}-01-03")
        share = (day - plot["first"]) / plot["days"]
        labels.append(
            _text(
                LEFT + share * (plot["right"] - LEFT),
                height - 6,
                str(year),
                anchor="middle",
            )
        )

    return labels
