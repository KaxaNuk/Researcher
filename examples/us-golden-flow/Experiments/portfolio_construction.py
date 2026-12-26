"""
Portfolio construction -- step 4 of 8, the second shared module.  Turns the set of securities a
rule calls eligible into the weights a book holds, calling the KaxaNuk Portfolio Construction
library where it is installed.

In plain words: how much of what, and how often you change your mind.

Runs inside an experiment notebook, from the rule in section 2, on the matrices the securities
panel built.

What is expected here is one function signature and a few things behind it:

- The signature.  Given the securities eligible today, a returns history that has already been
  cut off before today and, for a scheme that sizes by a feature, that feature as it stood before
  today, return one weight per security, summing to at most 1.0.  Every weighting scheme -- equal
  weight, proportional to a score, or any sizing method the library registers whose configuration
  has no required field: inverse volatility, risk parity, hierarchical risk parity -- is the same
  shape, so swapping one for another is one line in the rule cell and nothing else in the notebook
  moves.  That is what makes two experiments comparable rather than merely adjacent.
- The library inside the signature, never around it.  Build one of its methods per rebalance date,
  on the history already cut: a method that estimates from returns uses whatever history it was
  built with, and the library's own pipeline builds each method once for every date.  Import it
  inside a guard -- it is KaxaNuk's own library, installed by hand -- and stop with an error that
  names a method needing it when it is absent.  Equal weight needs nothing.
- At most one, not exactly one.  A strategy that can go to cash cannot satisfy the stricter form;
  what the weights leave is cash, which the engine holds and pays interest on.
- The constraints every scheme respects, as arguments of `build_weights`: a maximum weight and a
  minimum holding count.  One the blueprint does not name is switched off, and a lever a later
  experiment has to earn by beating the book without it.  Bounds the blueprint names -- a cap and a
  floor on each weight -- are the design, not levers to earn: the blueprint says whether a capped
  name's excess goes to cash or to the other names, and the control holds the same bounds.
- The timing helpers that cannot be forgotten if they live here: lag the eligibility so the set
  used on rebalance date t is the one observed at t-1; rebalance on a calendar -- the first trading
  day of each month, decided on the close before it -- or only on the dates that set changes; and a
  no-trade band, so a held name whose target barely moved is left as it drifted.  A weight that has
  not moved is not a reason to pay commission, nor an order anyone wants to place by hand.  The
  band is decided at the close and written at the next open, and what the kept names hold over
  their targets comes out of the traded names, so the book never exceeds one.
- No day of hindsight for a delisting.  The engine sells a position whose prices stop at its last
  price.  A gap inside a series, which the engine cannot price, is a blocking row of
  `Universe/Data_Issues.csv`, and the name is excluded by name from every book rather than traded
  around, so no book ever trades off its own dates.
- Causality by construction.  A weigher never sees a date, only a history -- and a score, where
  the scheme sizes by one -- already cut off before the date it sizes, so it cannot reach into the
  future even by accident.  The module makes that cut once, for the book and its control alike.

It produces the `REBALANCE_DATES x securities` target weights the rule cell hands to the
diagnostics and the weight file, and, under a band, the weights actually struck.

It prevents a good signal in a portfolio nobody could hold -- and a weighting difference that reads
as a signal difference because each notebook invented its own sizing.
"""

# --- example: begin ---

# What US-Golden-Flow's copy of this file does. The docstring above is the template's, kept as
# it is; where the two differ, this is what the code below does.
#
# Portfolio construction -- step 4 of 8, the second shared module.  Turns the set of securities a
# rule calls eligible into the weights a book holds, and the weights a book holds into the book it
# actually strikes.
#
# - The sizing.  `bounded_book` cuts the score once, to the close before each date, and sizes every
#   date with a weigher: `bounded_by_score`, each name in proportion to its score inside a cap and a
#   floor that set how many names are held, or `bounded_by_score_and_sector`, the same with no
#   sector above its cap.  A weigher never sees a date, only a score already cut off, so it cannot
#   reach into the future even by accident.  This strategy sizes by average daily traded value, a
#   feature rather than a statistic of the returns, which is why the score exists.
# - The striking.  `banded_book` leaves a held name whose target barely moved as it drifted -- a
#   weight that has not moved is not a reason to pay commission, nor an order anyone wants to place
#   by hand -- and, between rebalances, puts back to work what a name whose prices stop leaves:
#   two days after its last price, as the engine sold it, or on its last priced day, sold there.
# - The dates.  The first trading day of each month; the last priced days a book sells on; and the
#   tradable mask that keeps a name whose prices stop tomorrow out of today's book.
#
# It produces the `REBALANCE_DATES x securities` target weights the rule cell hands to the
# diagnostics, and the struck book written to the weight file.

import collections.abc

import numpy
import pandas

__all__ = [
    "banded_book",
    "bounded_book",
    "bounded_by_score",
    "bounded_by_score_and_sector",
    "exit_before_price_stops",
    "first_trading_days_of_month",
    "last_day_sale_dates",
]

# The sector of a name the sector map does not carry: a group of its own, capped like the rest.
UNCLASSIFIED_SECTOR = "unclassified"


def banded_book(
    targets: "pandas.DataFrame",
    decision_prices: "pandas.DataFrame",
    fill_prices: "pandas.DataFrame",
    band: float,
    *,
    maximum_weight: float = 1.0,
    sectors: "collections.abc.Mapping[str, str] | None" = None,
    sector_maximum: float = 1.0,
    invested: float = 1.0,
    top_up_dates: "pandas.DatetimeIndex | None" = None,
    top_up_scores: "pandas.DataFrame | None" = None,
    sell_on_last_day: bool = False,
) -> "pandas.DataFrame":
    """
    The book actually struck on each rebalance date: the target, except where a trade is too small.

    On each of `top_up_dates` between the targets' dates, a fund's housekeeping instead of a
    rebalance: what the names whose prices stopped were worth goes back into the names still held,
    in proportion to `top_up_scores` at that date (equally when none are given), into what each has
    left under `maximum_weight` and each sector under `sector_maximum`.  Every other held name is
    written as it drifted to the fill, so nothing is sold and nothing new is bought.  A name with no
    price that day is valued at its last fill price, the cash the engine sold it for.

    With `sell_on_last_day`, a held name is sold on its last priced day instead -- the last day its
    fill price exists before the prices' end -- at that day's fill, and its weight poured the same
    way: the top-up dates are then `last_day_sale_dates`.  A target that holds a name on its last
    priced day is refused, because the book would buy what it sells: the rule leaves the name out
    of that day's eligibility with `exit_before_price_stops`.

    A name held since the last rebalance and still in the target keeps the weight it drifted to
    when its target differs from that weight by no more than `band`; every other name -- an entry,
    an exit, a held name whose target moved further -- is traded.  The decision is made on
    `decision_prices`, the close before the fill, so it uses nothing the person placing the orders
    could not see.  The drift it reads starts at the last fill, where the book was struck, never the
    close before it, which would count a day the book did not hold (corrected 2026-12-26,
    `JOURNAL_2.md`).  The kept weight is then written as it stands at `fill_prices`, the fill, which
    is how "leave this name alone" is said in a weight file.

    The traded names share what the kept names leave of a book invested to `invested`, in
    proportion to their targets: what the kept names hold over their targets comes out of the
    traded names, and what they hold under it goes into them, by the owner's decision of
    2026-11-17, so the band leaves no cash of its own.  The first date is the target scaled to
    `invested`; the rest of each book is the cash the owner chose to hold.  The traded names stay
    inside the target's bounds -- none above `maximum_weight`, no sector of `sectors` above
    `sector_maximum` with its kept names counted -- and what no traded name can take is cash.
    Cash is carried flat between rebalances: its interest is the engine's, and a few basis points
    of it moves no decision.
    """
    extra_dates = pandas.DatetimeIndex([]) if top_up_dates is None else top_up_dates
    housekeeping = set(extra_dates.difference(targets.index))
    all_dates = targets.index.union(extra_dates)
    dates = list(all_dates.sort_values())
    carried_prices = fill_prices.ffill()
    priced = fill_prices.notna()
    leaving = (
        priced & ~exit_before_price_stops(priced)
        if sell_on_last_day
        else pandas.DataFrame(
            False,
            index=fill_prices.index,
            columns=fill_prices.columns,
        )
    )
    held_while_leaving = (targets > 0) & leaving.reindex(
        index=targets.index,
        columns=targets.columns,
        fill_value=False,
    )

    if held_while_leaving.to_numpy().any():
        message = "a target holds a name on its last priced day; leave it out first"

        raise ValueError(message)

    sector_of = _sector_labels(
        targets.columns,
        sectors or {},
    )
    struck_rows = {
        dates[0]: targets.loc[dates[0]] * invested,
    }

    for previous_date, date in zip(
        dates[:-1],
        dates[1:],
        strict=True,
    ):
        previous_weights = struck_rows[previous_date]

        if date in housekeeping:
            struck_rows[date] = _topped_up(
                previous_weights,
                carried_prices.loc[previous_date],
                carried_prices.loc[date],
                priced.loc[date] & ~leaving.loc[date],
                None if top_up_scores is None else top_up_scores.loc[date],
                maximum_weight,
                sector_of,
                sector_maximum,
            )
            continue

        target = targets.loc[date]
        decided = _drifted(
            previous_weights,
            fill_prices.loc[previous_date],
            decision_prices.loc[date],
        )
        at_fill = _drifted(
            previous_weights,
            fill_prices.loc[previous_date],
            fill_prices.loc[date],
        )
        held_both = (previous_weights > 0) & (target > 0)
        small = (target - decided).abs() <= band
        kept = held_both & small & at_fill.notna()
        traded = _traded_into_room(
            target.where(~kept, 0.0),
            at_fill.where(kept, 0.0).fillna(0.0),
            maximum_weight,
            sector_of,
            sector_maximum,
            invested,
        )
        struck = traded.where(~kept, at_fill)
        struck_rows[date] = struck.fillna(0.0)

    return pandas.DataFrame.from_dict(
        struck_rows,
        orient="index",
    )


def bounded_book(
    eligibility: "pandas.DataFrame",
    scores: "pandas.DataFrame",
    maximum_weight: float,
    minimum_weight: float,
    weigher: "collections.abc.Callable[..., pandas.Series] | None" = None,
) -> "pandas.DataFrame":
    """
    The target book on every date: the eligible names by score, the bounds setting how many.

    The score is cut here, once, to the value it had at the close before each date -- the matrix
    is moved one row down its own calendar, which is the panel's trading calendar -- so no notebook
    writes a `.shift(1)` of its own.  Each date is then sized by `bounded_by_score`.  The book on
    every date, not only on rebalance dates, is what lets a rule re-strike exactly when the held set
    changes.  `weigher` sizes each date, `bounded_by_score` when none is named.
    """
    sizing = bounded_by_score if weigher is None else weigher
    scores_before = scores.shift(1)
    rows = {}

    for date in eligibility.index:
        eligible = eligibility.loc[date]
        names = eligible.index[eligible.to_numpy(dtype=bool)]
        score = scores_before.loc[date, names]
        rows[date] = sizing(
            score,
            maximum_weight,
            minimum_weight,
        )

    book = pandas.DataFrame.from_dict(
        rows,
        orient="index",
    )
    aligned = book.reindex(
        index=eligibility.index,
        columns=eligibility.columns,
    )

    return aligned.fillna(0.0)


def bounded_by_score(
    score: "pandas.Series",
    maximum_weight: float,
    minimum_weight: float,
) -> "pandas.Series":
    """
    Size one date's eligible names in proportion to their score, inside a cap and a floor.

    Names are taken in order of score, highest first.  For a given count, each weight is its score
    over the sum of the counted names' scores, capped at `maximum_weight`, the excess spread over
    the uncapped names in proportion until no name is above the cap.  The count grows while the
    smallest weight stays at or above `minimum_weight`; the last count that passed is the book.
    As the count grows the proportional share of every uncapped name can only fall, so the first
    count to fail ends the walk.  With too few names for the cap to place every dollar, each takes
    the cap and the rest is left uninvested: the weights sum to at most one.  A name with no score,
    or a score that is not positive, is not counted.  Ties are broken by name, so the book never
    depends on the order the columns arrived in.
    """
    usable = score[score > 0].dropna()
    by_name = usable.sort_index()
    ordered = by_name.sort_values(
        ascending=False,
        kind="mergesort",
    )
    values = ordered.to_numpy(dtype=float)
    counts = range(1, len(values) + 1)
    first_failing = next(
        (
            count
            for count in counts
            if _capped_proportional(values[:count], maximum_weight).min() < minimum_weight
        ),
        None,
    )
    held_count = len(values) if first_failing is None else first_failing - 1
    weights = _capped_proportional(
        values[:held_count],
        maximum_weight,
    )

    return pandas.Series(
        weights,
        index=ordered.index[:held_count],
        dtype=float,
    )


def bounded_by_score_and_sector(
    score: "pandas.Series",
    maximum_weight: float,
    minimum_weight: float,
    sectors: "collections.abc.Mapping[str, str]",
    sector_maximum: float,
) -> "pandas.Series":
    """
    `bounded_by_score`, with no sector above `sector_maximum` either.

    Names are taken in order of score, ties by name.  Each is added to the book if, sized with the
    names already in it, no weight falls below `minimum_weight`; otherwise it is skipped and the
    next is tried.  With the name cap alone, a name that fails makes every later one fail too, so
    skipping gives `bounded_by_score`'s book; with the sector cap, a name in a full sector can fail
    while one in another sector still fits, and stopping would leave in cash what that one could
    hold.  A book is sized by filling -- every name proportional to its score, a name above the cap
    held at it, a sector above its cap scaled down to it, what either frees spread over the names
    still free -- and what no free name can take is left uninvested.  A name with no sector in
    `sectors` is a sector of its own, `unclassified`, capped like any other.  Pass it to
    `bounded_book` with `functools.partial`, naming `sectors` and `sector_maximum`.
    """
    ordered = _ordered_by_score(score)
    labels = _sector_labels(
        ordered.index,
        sectors,
    )
    codes = pandas.factorize(labels)[0]
    values = ordered.to_numpy(dtype=float)
    held = []

    for position in range(len(values)):
        trial = [*held, position]
        trial_weights = _capped_by_name_and_sector(
            values[trial],
            codes[trial],
            maximum_weight,
            sector_maximum,
        )

        if trial_weights.min() >= minimum_weight:
            held.append(position)

    weights = _capped_by_name_and_sector(
        values[held],
        codes[held],
        maximum_weight,
        sector_maximum,
    )

    return pandas.Series(
        weights,
        index=ordered.index[held],
        dtype=float,
    )


def exit_before_price_stops(
    tradable: "pandas.DataFrame",
) -> "pandas.DataFrame":
    """
    Tradable on a day and on the next one: a name whose prices stop tomorrow is sold today.

    When a company is delisted, or a corporate event leaves its price series with a gap, the engine
    cannot trade it on a day it has no price -- and a book that still holds it on that day cannot be
    re-struck at all.  So the book re-strikes on the last day the name is priced, t-1, and sells it
    there, at a real price.  The day the prices stop is known only the day after, so this is one day
    of hindsight: the leak `AGENTS.md` names for a delisting exit, applied to every stop in a price
    series.  The last day of the matrix has no next day to look at, and is taken as tradable, so a
    window's end never empties the book.
    """
    tomorrow = tradable.shift(
        -1,
        fill_value=True,
    )

    return tradable & tomorrow.astype(bool)


def first_trading_days_of_month(
    calendar: "pandas.DatetimeIndex",
) -> "pandas.DatetimeIndex":
    """
    The first trading day of every month in the calendar, the first day of the calendar included.

    A monthly book is decided on the month's last close and filled at the next close, so it is dated
    on the first trading day of the next month: the weight file's date is the day the orders go in,
    and everything the rule reads on that date was known at the close before it.
    """
    months = calendar.to_period("M")
    starts = months != numpy.roll(months, 1)
    starts[0] = True

    return calendar[starts]



def last_day_sale_dates(
    targets: "pandas.DataFrame",
    fill_prices: "pandas.DataFrame",
) -> "pandas.DatetimeIndex":
    """
    The days a book sells a held name on its last price: the last day its fill price exists.

    The rule's own answer to a delisting, in place of the engine's sale and a top-up two days
    later: the book sells the name at the fill of its last priced day and pours its weight into
    the names it still holds, so no day of cash waits for an order.  It needs one day of hindsight
    -- that a series stops is in the data only after it stops -- which the experiment discloses
    and measures.  A last priced day on or after the next target date is that date's rebalance,
    where the rule leaves the name out; a name priced on the prices' last day is not leaving.
    """
    calendar = fill_prices.index
    last_priced = fill_prices.apply(pandas.Series.last_valid_index)
    starts = list(targets.index)
    ends = [*starts[1:], pandas.Timestamp.max]
    found = set()

    for start, end in zip(
        starts,
        ends,
        strict=True,
    ):
        held = targets.columns[targets.loc[start].to_numpy() > 0]

        for name in held:
            last = last_priced.get(name)

            if last is None or pandas.isna(last) or last >= calendar[-1]:
                continue

            if start < last < end:
                found.add(last)

    return pandas.DatetimeIndex(sorted(found))


def _capped_by_name_and_sector(
    values: "numpy.ndarray",
    groups: "numpy.ndarray",
    maximum_weight: float,
    sector_maximum: float,
    budget: float = 1.0,
    group_rooms: "numpy.ndarray | None" = None,
) -> "numpy.ndarray":
    """
    Weights proportional to values, no name above `maximum_weight`, no group above `sector_maximum`.

    Filling: the free names share what is left of `budget` in proportion to their values; a name
    above the cap is fixed at it; a group above its room has every name in it scaled down to the
    room and fixed.  A group's room is `sector_maximum` unless `group_rooms` gives one per group,
    in the order of the sorted group labels, which is how the band counts what its kept names
    already hold.  Each pass fixes at least one name, so the loop ends; what no free name is left
    to take stays uninvested.  An empty input is an empty book.
    """
    count = len(values)
    weights = numpy.zeros(count)
    free = numpy.ones(
        count,
        dtype=bool,
    )
    labels, codes = numpy.unique(
        groups,
        return_inverse=True,
    )
    full_rooms = numpy.full(
        len(labels),
        sector_maximum,
    )
    rooms = full_rooms if group_rooms is None else group_rooms
    tolerance = 1e-12

    for _ in range(2 * count + 1):
        if not free.any():
            break

        left = budget - float(weights[~free].sum())
        shares = left * values[free] / float(values[free].sum())
        weights[free] = shares
        over_name = free & (weights > maximum_weight + tolerance)

        if over_name.any():
            weights[over_name] = maximum_weight
            free[over_name] = False
            continue

        totals = numpy.bincount(
            codes,
            weights=weights,
            minlength=len(labels),
        )
        over_sector = numpy.flatnonzero(totals > rooms + tolerance)

        if len(over_sector) == 0:
            break

        for code in over_sector:
            in_group = codes == code
            weights[in_group] = weights[in_group] * rooms[code] / float(totals[code])
            free[in_group] = False

    return weights


def _capped_proportional(
    values: "numpy.ndarray",
    maximum_weight: float,
) -> "numpy.ndarray":
    """
    Weights proportional to values sorted highest first, none above the cap, the excess spread.

    With the k largest capped, the rest share what is left in proportion; k is the smallest count
    for which the largest uncapped weight is within the cap.  When no count works -- too few names
    for the cap to place every dollar -- every name takes the cap.  An empty input is an empty book.
    """
    count = len(values)

    if count == 0:

        return numpy.zeros(0)

    tails = numpy.cumsum(values[::-1])[::-1]
    feasible = [
        capped
        for capped in range(count)
        if 1.0 - capped * maximum_weight > 0
        and values[capped] * (1.0 - capped * maximum_weight) / tails[capped]
        <= maximum_weight + 1e-12
    ]

    if len(feasible) == 0:

        return numpy.full(count, maximum_weight)

    capped_count = feasible[0]
    scale = (1.0 - capped_count * maximum_weight) / tails[capped_count]

    return numpy.concatenate([
        numpy.full(capped_count, maximum_weight),
        values[capped_count:] * scale,
    ])


def _drifted(
    weights: "pandas.Series",
    prices_then: "pandas.Series",
    prices_now: "pandas.Series",
) -> "pandas.Series":
    """
    Where last rebalance's weights stand now, after the prices moved and the cash stood still.

    A name with no price now drifts to nothing: it cannot be kept, only traded or sold by the
    engine at its last price.
    """
    held = weights[weights > 0]
    growth = prices_now.reindex(held.index) / prices_then.reindex(held.index)
    grown = held * growth
    cash = 1.0 - float(held.sum())
    total = float(grown.sum(skipna=True)) + cash
    shares = grown / total

    return shares.reindex(weights.index)


def _ordered_by_score(
    score: "pandas.Series",
) -> "pandas.Series":
    """
    The names with a positive score, highest first, ties broken by name.
    """
    usable = score[score > 0].dropna()
    by_name = usable.sort_index()

    return by_name.sort_values(
        ascending=False,
        kind="mergesort",
    )


def _poured_into_room(
    held: "pandas.Series",
    scores: "pandas.Series",
    amount: float,
    maximum_weight: float,
    sector_of: "pandas.Series",
    sector_maximum: float,
) -> "pandas.Series":
    """
    What each held name receives of `amount`: in proportion to its score, inside both caps' room.

    A name's room is what it has left under `maximum_weight`, a sector's what it has left under
    `sector_maximum`, both counted on the weights the names already hold.  A pass hands what is left
    to the names with room, cuts each to its own room and each sector to its room, and goes again on
    what that left over; a name or a sector that fills drops out, so the passes end.  What no name
    has room for stays uninvested.
    """
    added = pandas.Series(
        0.0,
        index=held.index,
    )
    tolerance = 1e-12

    for _ in range(2 * len(held) + 1):
        left = amount - float(added.sum())
        name_room = (maximum_weight - held - added).clip(lower=0.0)
        sector_totals = (held + added).groupby(sector_of).sum()
        sector_room = (sector_maximum - sector_totals).clip(lower=0.0)
        has_room = (
            (name_room > tolerance)
            & (sector_of.map(sector_room) > tolerance)
            & (scores > 0)
        )

        if left <= tolerance or not has_room.any():
            break

        room_total = float(scores[has_room].sum())
        shares = scores.where(has_room, 0.0) / room_total
        offered = (shares * left).clip(upper=name_room)
        offered_by_sector = offered.groupby(sector_of).sum()
        offered_sectors = offered_by_sector.where(offered_by_sector > 0)
        sector_scale = (sector_room / offered_sectors).clip(upper=1.0)
        given = offered * sector_of.map(sector_scale.fillna(1.0))
        added.loc[:] = added + given

    return added


def _sector_labels(
    identifiers: "pandas.Index",
    sectors: "collections.abc.Mapping[str, str]",
) -> "numpy.ndarray":
    """
    Each identifier's sector, `unclassified` where the map has none.
    """
    labels = [
        sectors.get(str(identifier), UNCLASSIFIED_SECTOR)
        for identifier in identifiers
    ]

    return numpy.array(
        labels,
        dtype=object,
    )


def _topped_up(
    previous_weights: "pandas.Series",
    prices_then: "pandas.Series",
    prices_now: "pandas.Series",
    priced_now: "pandas.Series",
    scores: "pandas.Series | None",
    maximum_weight: float,
    sector_of: "numpy.ndarray",
    sector_maximum: float,
) -> "pandas.Series":
    """
    The book on a top-up date: as it drifted, with the delisted names' cash poured into the rest.

    The prices carry each name's last price forward, so a name sold at its last price still counts
    in the book's value, as the cash it became; that value is what `_poured_into_room` hands out.
    """
    drifted = _drifted(
        previous_weights,
        prices_then,
        prices_now,
    ).fillna(0.0)
    stopped = (drifted > 0) & ~priced_now.reindex(drifted.index, fill_value=False)
    freed = float(drifted[stopped].sum())
    kept = drifted.where(~stopped, 0.0)
    held_names = kept.index[kept.to_numpy() > 0]
    held_scores = (
        pandas.Series(1.0, index=held_names)
        if scores is None
        else scores.reindex(held_names).fillna(0.0)
    )
    sector_labels = pandas.Series(
        sector_of,
        index=drifted.index,
    )
    added = _poured_into_room(
        kept[held_names],
        held_scores,
        freed,
        maximum_weight,
        sector_labels[held_names],
        sector_maximum,
    )

    return kept.add(
        added,
        fill_value=0.0,
    )


def _traded_into_room(
    traded_targets: "pandas.Series",
    kept_weights: "pandas.Series",
    maximum_weight: float,
    sector_of: "numpy.ndarray",
    sector_maximum: float,
    invested: float,
) -> "pandas.Series":
    """
    The traded names' weights: what the kept names leave of a book invested to `invested`.

    The kept names' weight comes off the top, and off each sector's room; the traded names then
    fill the rest in proportion to their targets, inside the name and sector caps.  A sector its
    kept names already fill to the cap leaves its traded names nothing, which only kept names that
    drifted up can cause.
    """
    trading = (traded_targets > 0).to_numpy()
    weights = pandas.Series(
        0.0,
        index=traded_targets.index,
    )

    if not trading.any():
        return weights

    labels, codes = numpy.unique(
        sector_of,
        return_inverse=True,
    )
    kept_by_sector = numpy.bincount(
        codes,
        weights=kept_weights.to_numpy(),
        minlength=len(labels),
    )
    rooms = numpy.clip(
        sector_maximum - kept_by_sector,
        0.0,
        None,
    )
    trading_labels = numpy.unique(sector_of[trading])
    trading_rooms = rooms[numpy.searchsorted(labels, trading_labels)]
    kept_total = float(kept_weights.sum())
    filled = _capped_by_name_and_sector(
        traded_targets.to_numpy()[trading],
        sector_of[trading],
        maximum_weight,
        sector_maximum,
        budget=max(0.0, invested - kept_total),
        group_rooms=trading_rooms,
    )
    weights[trading] = filled

    return weights

# --- example: end ---
