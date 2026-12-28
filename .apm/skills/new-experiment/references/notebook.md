# The notebook and the columns — what goes where

The sections every experiment's notebook follows, the modules it shares, and which file owns each
column by its prefix.

## The notebook — one section contract, one cell that is the strategy

`experiment_N_marimo.py` follows the same sections every time. **Every notebook is a marimo
notebook**: a Python file of cells that runs as a script, `uv run python <file>`, opens with
`uv run marimo edit <file>`, and saves no output in itself, so there is nothing to strip before a
commit; marimo's cache, `__marimo__/`, is ignored. There is no Jupyter notebook in the template or
the example. `experiment-notebook_marimo.py` is the worked example's Experiment 1
notebook with its own lines stripped — one markdown cell per section saying what that section
computes, and the cells every strategy runs — and is the file to copy. The example's own lines sit
between `# --- example: begin ---` and `# --- example: end ---`, each alone at column 0.

| Section | Contains |
| --- | --- |
| Header · Position in the pipeline · What this notebook does not do | the claim, the standing warnings, the four shared modules |
| 0 · Setup | the repository and the shared modules, then **the strategy's window, columns, bounds and costs** — the only strategy names in the notebook outside the rule |
| 1 · The panel | the refined files loaded and reshaped to `dates x securities` matrices, and the rebalance calendar |
| 2 · The rule | selection, sizing, timing and the control — **the one cell you write**; it produces `REBALANCE_DATES`, `target_weights` with rows summing to **at most** 1.0, the rest cash the engine pays interest on, and, under a no-trade band, `struck_weights` |
| 2.1 · Invariants | what every rule must pass, whatever it is: printed here, raised on in section 8 |
| 3 · Construction | the book's shape — invested share, orders and turnover, holdings and concentration, group drift — capacity against traded value, and every weight file written before any is priced |
| 4 · Backtest | the KaxaNuk Backtest Engine, the only backtest anywhere, guarded; every cost and the cash priced inside it; every run read whole or excluded by name |
| 5 · Attribution | where the return came from, by the library's own pipeline, guarded the same way |
| 6 · Counterfactuals | the sweep, and the arms that price who earned the idiosyncratic share: the same book with one choice removed, priced by the same engine |
| 7 · Verdict | what it concluded, **in words**: the gate read row by row, soundness then performance, the handoff and the open items |
| 8 · Verify | assertions that raise when the output is wrong: the invariants, the weight file read back, each engine run's valued days against its window's trading days, no blocking name held by any book, and the first cut's benchmark within a point a year of the index's own returns file — each skipped where its library is absent. A truncated run is excluded by name with its reason; Verify fails a run that is neither read whole nor excluded, and refuses to exclude the rule, its control or the equal-weight arm |
| 9 · Dashboards | optional: the engine's and the attribution library's own, to look at a run, never to quote |

**The KaxaNuk Lab is shown the books the verdict reads, and nothing else.** The rule, its control
and each arm the blueprint names get the engine's own results workbook, and each attribution case
the attribution library's, written by the notebook into the experiment's `Backtest/` and
`Attribution/`, ignored, and uploaded to the Lab by the owner; nothing is sent from the repository,
and Verify checks that each workbook exists. **The benchmark priced as a book gets none of its
own**: it is the benchmark of every other workbook, and a benchmark against itself says nothing. Nor
do the random draws, the sweep's settings or a run excluded by name: the Lab shows what the verdict
stands on, not the null. How each library writes its workbook is `backtest-engine-runs`' and
`attribution-analysis-runs`'.

**Every notebook of the pipeline ends in a Verify section** — `Universe/universe_marimo.py`,
`Data/analyzer_marimo.py` and each experiment's — that reads back what the notebook wrote and raises
when it is wrong. It is where a strategy's tests live; `AGENTS.md` says why it counts against the
window rather than a fixed floor.

**The look-aheads are stated plainly, in section 2 and nowhere else:** everything the rule reads on
a rebalance date *d* is read at the close of the trading day before it, and the fill is at *d*'s
price (the lag); a condition read on *d* itself is named as the one same-day condition. There is no
delisting exit: the engine sells a position whose prices stop at its last price, so the rule takes
no day of hindsight for it, and a gap inside a series, which the engine cannot price, is a blocking
row of the register, its name excluded by name.

**Four modules beside the notebook are shared by every experiment**, one per Lab library.
`securities_panel.py` is the one panel loader. `portfolio_construction.py` takes the eligible set
to weights, with one signature every scheme shares. Where it is installed, the Portfolio
Construction library is called inside it one rebalance date at a time. The bounds the blueprint
names are the design, and every other constraint is switched off — a lever a later experiment
earns. `backtest_engine.py` is the one path from a weight file to a number.
`attribution_analysis.py` shapes the hand-supplied inputs and the book's **daily** weights from the
backtest — the attribution library rejects a rebalance-only file. It holds both weight tables
overnight, reconciles the benchmark with the index's own returns before any figure is read, and
says what is missing first. **A strategy column is named in exactly two kinds of place — a
notebook's setup cell and the rule — never in a shared module**, so a signal cannot become every
later experiment's default without anyone deciding it. Experiment 1 loads the panel through
`securities_panel.py` like every later experiment, so the comparison is on the rule and nothing
else.

## Where each kind of logic goes

**The prefix tells you which stage owns a column, and therefore which file to open.**

| Prefix | Built by | Scope |
| --- | --- | --- |
| `m_*` | the provider, via the Curator | raw market data — never edited |
| `c_*` | `Data/Curator/custom_calculations.py` | **one security's own history**, computed while the data is downloaded |
| `r_*` | `Data/Refinery/custom_calculations.py` | **securities against each other, per date**; or one security's own history once the data is downloaded, and anything fitted |
| `current_*` | `Data/refinery.py`, joined from the security master | today's classification — **not point-in-time**; group or report by it, never select on it |

A `c_*` column that needs other securities is misplaced. Widening the Curator's schema refetches
every identifier, so nothing tunable lives there: **a fitted column lives in the Refinery even when
it is per-security, because a sweep must never cost a download.** Its inputs — arithmetic with
nothing to tune — stay in the Curator. **A new experiment's signal on the data already downloaded is
an `r_*` calculation of the Refinery**, never a wider Curator schema and a second download.

**A column the provider leaves empty, but publishes the makings of, is rebuilt in the Refinery
too.** The Curator writes what the provider sends, and an `m_*` column it leaves empty stays empty:
a custom calculation can only add a `c_*` column, and a fix there costs a download. Under Sharadar
on Data Curator 0.51.0 the unadjusted and the dividend-and-split adjusted open, high, low and volume
are such columns: Sharadar publishes the open, high, low and volume only split-adjusted, and the
close in all three adjustments, so each is the split-adjusted value moved by the ratio of the day's
closes — `r_open` is `m_open_split_adjusted` × `m_close` / `m_close_split_adjusted`, `r_volume` is
`m_volume_split_adjusted` × `m_close_split_adjusted` / `m_close`, the price's inverse, and the
total-return volume is the split-adjusted one, since a dividend changes no share count. A rule that
reads the unadjusted volume — a count of the days a security traded — reads the `r_*` column, never
the empty `m_*` one, which would read every security as untraded without an error. Asked of the
Curator as built-in calculations, <https://github.com/KaxaNuk/Data-Curator/issues/44>; once they
ship, read them from it and retire the `r_*` ones.
