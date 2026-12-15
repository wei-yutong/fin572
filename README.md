# Pairs trading: replication and extensions of Jacobs & Weber (2015)

FIN 572 final project · Yutong Wei, Linyun Liu, Gregoire Jau

We rebuild the distance-based pairs trading strategy of Jacobs and Weber (2015, *Journal of Financial Markets*)
from CRSP data, replicate their U.S. results for 1962–2008 (Tables 3–8), and extend them in three directions:
out of sample (2009–2024, with transaction costs), RavenPack newswire data as a substitute for their Dow Jones
articles, and commodity futures (distance-selected vs. economically linked pairs).

Every implementation choice the paper leaves open is a field in `pairs/config.py`.

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest tests          # engine and regression-estimator unit tests
```

Data are not included: CRSP, Compustat, I/B/E/S, CBOE, RavenPack and Datastream are licensed through WRDS. The
pull scripts need a WRDS account (the `wrds` package prompts for credentials). Public series (Ken French, FRED,
ALFRED, Baker–Wurgler, Federal Reserve FOMC calendar) are downloaded and cached in `data/raw/`. Full pulls take
about 4 GB.

## Reproduce

Run from the project root, in this order. `output/<tag>/` holds the trades of each engine run;
`output/tables/` and `output/final/` hold the result tables (markdown) that the paper reads.

```bash
# 1. Data
.venv/bin/python -m pairs.wrds_pull --start 1960 --end 2024   # CRSP daily stocks, names, delistings (~5 min)
.venv/bin/python -m pairs.external                            # Fama-French factors, Pastor-Stambaugh, FF49 map
.venv/bin/python -m pairs.panel                               # date x permno matrices -> data/processed/
.venv/bin/python -m pairs.wrds_extra                          # high/low, names, index, S&P 500, dividends, Compustat, VIX, I/B/E/S (~15 min)
.venv/bin/python -m pairs.wrds_extra --only ba                # closing bid/ask 1993+
.venv/bin/python -m pairs.public_extra                        # daily factors, FRED, Baker-Wurgler sentiment
.venv/bin/python -m pairs.macro_calendar                      # CPI/PPI/employment/FOMC dates
.venv/bin/python -m pairs.market_spread                       # market-wide Corwin-Schultz spread
.venv/bin/python -m pairs.conditioning                        # data/processed/market_daily.parquet
.venv/bin/python -m pairs.characteristics daily               # turnover, dollar volume, spread matrices
.venv/bin/python -m pairs.ravenpack pull && .venv/bin/python -m pairs.ravenpack build      # newswire counts
.venv/bin/python -m pairs.commodities pull && .venv/bin/python -m pairs.commodities build  # futures, own roll

# 2. Engine runs (each ~15 s)
.venv/bin/python scripts/run_baseline.py                                   # 1962-2008 baseline -> output/baseline/
.venv/bin/python scripts/run_baseline.py --tag oos --first 2009-01 --last 2024-06
.venv/bin/python scripts/run_baseline.py --tag r_no_util  --set exclude_utilities=true
.venv/bin/python scripts/run_baseline.py --tag r_unique   --set unique_firms=true
.venv/bin/python scripts/run_baseline.py --tag r_same_ind --set industry_mode=same
for k in 0.5 1.0 1.5; do .venv/bin/python scripts/run_baseline.py --tag g_rearm$k --set rearm=level rearm_level=$k; done
.venv/bin/python scripts/run_baseline.py --tag v_rearm_band --set rearm=band
.venv/bin/python scripts/run_baseline.py --tag g_price --set trade_filter=price
.venv/bin/python scripts/run_baseline.py --tag g_median_screened --set size_median_universe=screened
.venv/bin/python -m pairs.characteristics trades --tag baseline
.venv/bin/python -m pairs.characteristics trades --tag oos

# 3. Replication tables -> output/tables/
.venv/bin/python scripts/table3_5b.py        # J&W Tables 3 and 5B
.venv/bin/python scripts/table5a_oos.py      # Table 5A robustness, out-of-sample summary
.venv/bin/python scripts/table6.py           # news on the divergence day
.venv/bin/python scripts/table7.py           # investor attention
.venv/bin/python scripts/table8.py           # limits to arbitrage
.venv/bin/python scripts/costs.py            # transaction costs
.venv/bin/python scripts/gap_analysis.py     # remaining gap to J&W's trade count and convergence

# 4. Extensions -> output/final/
.venv/bin/python scripts/table7_vix_oos.py   # Table 7 VIX test applied unchanged to 2009-2024
.venv/bin/python scripts/ravenpack_news.py   # newswire tests with RavenPack
.venv/bin/python scripts/commodities.py      # commodity distance pairs and linked spreads
.venv/bin/python scripts/commodity_pairs.py  # which commodity pairs each approach picks, and why
.venv/bin/python scripts/commodity_tests.py  # formal linked-vs-distance tests, 3- and 6-month holds
.venv/bin/python -m pairs.performance        # calendar-time performance, Sharpe ratios, drawdowns
```

## Layout

| Path | Contents |
|---|---|
| `pairs/config.py` | All parameters; every implementation choice is a field |
| `pairs/wrds_pull.py`, `wrds_extra.py`, `public_extra.py`, `external.py` | Data downloads |
| `pairs/panel.py` | Cleaning: delisting returns, names as of month end, market equity |
| `pairs/engine.py` | Formation (vectorised SSD), trading, event- and calendar-time returns |
| `pairs/characteristics.py`, `market_spread.py`, `macro_calendar.py`, `conditioning.py` | Firm/pair characteristics; news, attention and limits-to-arbitrage variables |
| `pairs/regress.py` | Pooled regressions with absorbed fixed effects, t clustered by divergence day |
| `pairs/ravenpack.py` | RavenPack article counts linked to CRSP |
| `pairs/commodities.py`, `commodity_engine.py` | Futures data, roll, and the engine applied to commodities |
| `pairs/performance.py` | Calendar-time series for any subset of trades, costs, performance statistics |
| `scripts/` | One script per table or extension (see Reproduce) |
| `tests/` | Unit tests for the engine and the regression estimator |
| `output/tables/`, `output/final/` | Result tables (markdown) read by the paper |
| `output/figures/` | Figures in the paper |

`output/<tag>/trades.parquet` has one row per round trip (`m0, rank, permno_a, permno_b, signal_date,
entry_date, exit_date, direction, reason, ret, days_held`); `signal_date` is the divergence day used by all
conditioning tests. `calendar_returns.csv` holds the monthly committed (`cc`) and employed (`ec`) return series.
