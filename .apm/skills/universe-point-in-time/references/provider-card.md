# A provider card — what to ask of a new source of data

Every provider has its own identifiers, its own way of naming a renamed company, its own idea of
an adjusted price and its own licence. The adapter in the security master (section 2 of the
skill) handles a provider in code; the card is what the code was written from. A strategy keeps
one card per provider in `Universe/Providers/<provider>.md`, versioned, made with the first one.

**Written from two sources only**: the provider's public documentation, linked, and what the
strategy's own runs showed, with the file or the check that showed it. Never a value copied from a
licensed payload, never a permanent identifier, never a key. A question nobody has checked yet is
answered *not checked*: a blank invites a guess.

**The card names no answer the strategy does not need.** A provider used for prices alone has no
fundamentals question to answer; say *not used here*.

## The questions

| # | Question | Why it matters |
| --- | --- | --- |
| 1 | **Which identifier does it price under, and does it ever give it to another company?** A ticker, a permanent identifier of its own, an ISIN, a FIGI | a recycled symbol joins two companies' histories; the seed's `valid_from` and `valid_to` keep them apart only if you know it recycles |
| 2 | **How does a rename or a recycled symbol show?** A suffix, a new ticker, the old one moved | the seed's builder needs the map, as the worked example's `PROVIDER_RENAMES` does; a missed rename is a member with no prices |
| 3 | **How do its tickers differ from the index's or another source's?** Class shares, dots and dashes, exchange suffixes | the seed's two keys, `main_identifier` and `index_identifier`, and the map between them |
| 4 | **What do its adjusted prices hold?** Splits, dividends, spin-offs; to how many decimals; which columns arrive unadjusted, split-adjusted only, or empty | a rebuilt adjustment is a `c_*` column; a rounding is noise in a daily return, not the market |
| 5 | **Does it keep delisted names, and why each one stopped?** An actions or events table, a last price, a delisting return | survivorship: the missing last returns are disproportionately the bad ones |
| 6 | **Are its fundamentals as first reported, or restated?** And from what date is each one known | a restated figure is look-ahead; a filing date is the earliest a rule may read it |
| 7 | **Which calendar and time zone are its dates in?** Trading days, holidays, a close or a timestamp | two sources on different calendars line up on nothing |
| 8 | **What does it not carry?** Names, periods, columns | a gap the adapter declares is a known limitation; one it does not is a mystery |
| 9 | **How is it fetched?** Requests in a batch, rate limits, bulk files, what is worth caching | a run that is cached and resumable costs nothing the second time |
| 10 | **What may be published from it?** Prices, identifiers, derived figures, charts — under the licence the strategy holds | a public repository or a deck that quotes it is publishing it; ask the vendor when the licence does not say |

## What the card is not

Not the adapter's code, which lives in the universe notebook and the Curator's driver; not the
register of data issues, `Universe/Data_Issues.csv`, which counts what a run found; and not a
review of the vendor. When a run finds the card wrong, the card changes in the same change-set,
with the run that showed it.
