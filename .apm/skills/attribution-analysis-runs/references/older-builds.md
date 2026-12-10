# Attribution Analysis on 0.2.0 to 0.4.x

Moved here from `SKILL.md` unchanged, for a strategy still on one of these builds. Its class
names fail from 0.5.0: on a later build, read `SKILL.md`'s section 6.

## 6b. The attribution objects, on 0.2.0 to 0.4.x only

What follows is how 0.2.0 was read. Its class names fail from 0.5.0, and a strategy on a later
build reads section 6 instead.

**`main()` writes no files on 0.2.0.** It returns `None`: log lines, figures, and perhaps a
dashboard. The quick start, the Excel workflow and the CLI page all say results are written to
`Output/`; nothing is. **To get numbers back, build the two attribution objects yourself** and read
their attributes:

```python
brinson = BrinstonFachlerArrowAttribution(
    returns_investable_assets=asset_returns,
    complete_portfolio_weights=portfolio_weights,
    complete_benchmark_weights=benchmark_weights,
    date_column="date",
)
brinson.time_series_calculation()          # sets .df and .output_dict
brinson.attribution_plots()                # sets .brinston_fach_indexes, and draws its figure
```

| Attribute | What it holds |
| --- | --- |
| `.df` | the daily totals: `date`, `portfolio_returns`, `benchmark_returns`, `alpha`, `allocation`, `selection`, `interaction` |
| `.output_dict` | date to per-asset detail: `asset`, both weights, `returns_data`, both returns, `alpha` and the three effects |
| `.brinston_fach_indexes` | the cumulative sums — the series to quote. Set only by `attribution_plots()` |

**Read the effects the way the library defines them.** Its *Brinson-Fachler* methodology page
computes them **per asset and per date**: with `r` the asset's return, `r_b = w_b · r`, and
`alpha = w_p · r − r_b`, allocation is `(w_p − w_b) · r_b`, selection is `alpha · w_p`, and
interaction the remainder. That is not the textbook group-level split, so an *allocation* number is
not a sector bet unless the inputs were built as groups. Say which you mean when you quote one.

```python
factor_returns = load_by_factor_returns_arrow(
    path=factor_directory,
    available_factors=factor_file_names,
    portfolio_weights=portfolio_weights_entity,
)
factor_tables = {
    factor_name: factor.table
    for factor_name, factor in factor_returns.items()
}
factor_model = KNFMArrowAttribution(
    daily_portfolio_weights=portfolio_weights,
    by_factor_factor_returns=factor_tables,
    asset_returns=asset_returns,
    benchmark_returns=benchmark_returns,
    date_column="date",
)
factor_model.run()                         # sets .portfolio_attribution_ts and .simulated_rets
factor_model.calc_pct_area()               # sets .pct_df_returns
decomposition = factor_model.cummulative_pct_decomp()
```

`load_by_factor_returns_arrow` returns `FactorReturns` entities; the class wants their tables.
`.portfolio_attribution_ts` is the daily contribution per factor, `.simulated_rets` its cumulative
sum, `.pct_df_returns` the daily percentage split, and `cummulative_pct_decomp()` a dict: each
factor's share of total excess return at the last date. Tables are `pa.Table`; `.to_pandas()` at the
analysis boundary.

Note the names, none of which is a typo you may fix. The first cut is
**`Brinston`**`FachlerArrowAttribution` with `.brinston_fach_indexes`, while its method is
`brinson_fachler_model`; its constructor takes `returns_investable_assets` where the documented
interface spells it `returns_investible_assets`. **The factor model class is
`KNFMArrowAttribution`** — the documentation calls it `FactorModelArrowAttribution` throughout,
importing that name from `interfaces.factor_model_arrow_attribution` raises `ImportError` on 0.2.0,
and the worked example runs `KNFMArrowAttribution` from the same module.

Four things to know before quoting any of it:

- **The idiosyncratic residual has three spellings.** `f_idio_returns` is the column
  `calc_pct_area()` creates and `idio_returns` the key `cummulative_pct_decomp()` returns, as the
  API reference says; `f_idyo_returns` is the Analytics Factory's series, which the decomposition
  leaves out (section 3). Say which one a quoted number came from.
- **The percentage decomposition divides by the day's total return**, and the API reference says
  non-finite values are forward-filled. On days near zero the ratio explodes: read
  `.pct_df_returns` as a shape and quote `cummulative_pct_decomp()` for a number.
- **Everything is aligned to the intersection of every input's date range**, and the run logs it as
  `Aligned all tables to common date range`. One short factor file shortens the whole analysis;
  state the common range beside the backtest window. Ranges that do not overlap leave no data.
- `summary_stats(returns)`, in `modules.performance_functions`, gives the one-row frame the
  dashboard shows; the whole module is public, so a figure in a document can be recomputed from the
  series. `summary_stats` assumes 252 periods a year unless told otherwise; the annualising
  functions take `periods_per_year` and infer nothing.
