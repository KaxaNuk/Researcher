# Sharadar — the worked example's provider card

Sharadar is the example's only source of prices, by its owner's decision of 2026-10-23, and the KN
US Equity Core is built on it. Each answer below names the file of this repository where a run
showed it. The questions are those of the `universe-point-in-time` skill's
`references/provider-card.md`.

| # | Question | Answer here | Shown by |
| --- | --- | --- | --- |
| 1 | Identifier, and recycling | priced by its ticker; a symbol it has given to another company carries a digit, `DD1`. It also has a permanent identifier of its own, read from its catalogue in `Universe/Provider_Cache/` and never written in this repository | `Data/hand_supplied.py`, `Universe/seed.py` |
| 2 | Renames and recycled symbols | a company whose ticker went to another keeps its history under a new one: Six Flags under `SIX1` once `SIX` was another company's. `seed.py` maps them in `PROVIDER_RENAMES`, each checked against the last price date in the catalogue | `Universe/seed.py` |
| 3 | Its tickers against the index's | the same: the Analytics Factory keys every listing by Sharadar's ticker, `BRK.B` included, so `main_identifier` and `index_identifier` agree | `Data/hand_supplied.py` |
| 4 | Adjusted prices | every price rounded to three decimals, the adjusted ones included; the open, high, low and volume arrive split-adjusted only; the volume is adjusted twice at some splits. The Curator rebuilds the adjusted close from the exact close, the dividends, the splits and the spin-offs of the actions table, and checks each file against Sharadar's own | `Data/curator.py`, `Data/Curator/custom_calculations.py`, `Data/analyzer_marimo.py` section 1.1 |
| 5 | Delisted names, and why each stopped | kept; the actions table names an acquisition, a merger, a bankruptcy or a regulatory delisting near a name's last price | `Experiments/securities_panel.py`, `classify_exits` |
| 6 | Fundamentals | not used here | — |
| 7 | Calendar | the dates at least a hundred of its price files price, read against the index's own dates both ways | `Universe/universe_marimo.py` section 4.1 |
| 8 | What it does not carry | a member it does not price is counted, per date, as the survivorship cost; between two downloads Sharadar corrected seven companies' splits, prices or volume before 2010, moved one company's first day and dropped another from its catalogue | `Universe/Coverage.csv`, `FINDINGS_1.md` |
| 9 | Fetching | several tickers in one request, in batches; the actions table as one bulk file, cached under the date fetched | `Data/curator.py` |
| 10 | What may be published | this repository publishes tickers and dates in its seed, and figures derived from prices; no price, no permanent identifier. Whether a derived figure may be quoted elsewhere is for the owner of a licence to check with the vendor | `Universe/Investable_Universe.csv` |
