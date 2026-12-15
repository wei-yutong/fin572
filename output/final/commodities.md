# Commodity futures extension

Same trading rules as the stock baseline; top 10 pairs from the eligible contracts each month; one-month event-time returns per trade (%), t clustered by divergence day. Data: Datastream futures via WRDS, own roll of individual contracts (`pairs/commodities.py`). Signals 1980-01 to 2024-06.

## Contracts

| root   | name                     | sector   | roll     | first      | last       |   days |   ann_ret |   ann_vol |
|:-------|:-------------------------|:---------|:---------|:-----------|:-----------|-------:|----------:|----------:|
| LLC    | Brent crude (ICE)        | energy   | front    | 2003-09-09 | 2026-11-25 |   5983 |      11.9 |      36.1 |
| LTC    | WTI crude (ICE)          | energy   | front    | 2006-02-06 | 2026-11-25 |   5371 |       2.8 |      41.7 |
| LHO    | Heating oil (ICE)        | energy   | front    | 2006-04-24 | 2026-11-25 |   5317 |      10.2 |      34.8 |
| LLE    | Gasoil (ICE)             | energy   | front    | 1985-04-02 | 2026-11-25 |   7141 |      15.9 |      35.1 |
| LNG    | UK natural gas (ICE)     | energy   | front    | 1997-02-03 | 2026-11-25 |   7625 |     -15.8 |      58.2 |
| LCP    | Copper (LME)             | metals   | front    | 1993-07-13 | 2026-11-25 |   8432 |       8.8 |      24.2 |
| LAH    | Aluminium (LME)          | metals   | front    | 1993-07-13 | 2026-11-25 |   8431 |      -0.1 |      20.8 |
| LZZ    | Zinc (LME)               | metals   | front    | 1993-07-13 | 2026-11-25 |   8428 |       3.9 |      26.9 |
| LNI    | Nickel (LME)             | metals   | front    | 1993-07-13 | 2026-11-25 |   8424 |       8.4 |      35.7 |
| LED    | Lead (LME)               | metals   | front    | 1993-07-13 | 2026-11-25 |   8428 |       5.1 |      28.2 |
| LTI    | Tin (LME)                | metals   | front    | 1993-07-13 | 2026-11-25 |   8428 |       9.8 |      26.3 |
| JAU    | Gold (TOCOM)             | metals   | deferred | 1986-06-30 | 2026-11-26 |   9899 |       6.5 |      17.3 |
| JSV    | Silver (TOCOM)           | metals   | deferred | 1984-01-27 | 2026-11-26 |  10496 |       5.9 |      29.8 |
| JPL    | Platinum (TOCOM)         | metals   | deferred | 1984-01-27 | 2026-11-26 |  10495 |       5.8 |      25.0 |
| NKC    | Coffee C (ICE US)        | softs    | front    | 1977-11-09 | 2026-11-24 |  12302 |       4.5 |      35.3 |
| NSB    | Sugar #11 (ICE US)       | softs    | front    | 1973-08-02 | 2026-11-24 |  13359 |       0.9 |      38.6 |
| NCT    | Cotton #2 (ICE US)       | softs    | front    | 1977-10-20 | 2026-11-24 |  12332 |       1.5 |      24.3 |
| NCC    | Cocoa (ICE US)           | softs    | front    | 1973-08-02 | 2026-11-24 |  13369 |       7.5 |      32.5 |
| NJO    | Orange juice (ICE US)    | softs    | front    | 1973-08-02 | 2026-11-24 |  13377 |       6.3 |      31.7 |
| LCA    | Cocoa (ICE London)       | softs    | front    | 1974-04-02 | 2026-11-25 |  13092 |       2.0 |      28.2 |
| LSW    | White sugar (ICE London) | softs    | front    | 1983-07-05 | 2026-11-25 |  10455 |      11.2 |      24.3 |
| LWH    | Feed wheat (ICE London)  | grains   | front    | 1988-10-05 | 2026-11-25 |   9676 |      -2.3 |      16.5 |
| CC.    | Corn (CBOT, to 2018)     | grains   | front    | 1978-01-05 | 2015-06-30 |   9450 |      -1.8 |      23.5 |
| CW.    | Wheat (CBOT, to 2017)    | grains   | front    | 1978-01-06 | 2015-06-26 |   9448 |      -1.7 |      26.3 |

Eligible contracts per formation: min 3, median 20, max 24 (U.S. stocks: ~858).

## Distance-method pairs

|                            |        N |   mean % |     t |   % conv |   median % |   days held |
|:---------------------------|---------:|---------:|------:|---------:|-----------:|------------:|
| top 10, 1980–2024          |  5396.00 |    -0.57 | -3.68 |    14.36 |      -0.09 |       20.25 |
| top 10, 1994–2024 (LME in) |  3882.00 |    -0.31 | -1.98 |    16.05 |       0.09 |       20.04 |
| top 10, 1980–2008          |  3436.00 |    -0.81 | -3.96 |    11.82 |      -0.29 |       20.69 |
| top 10, 2009–2024          |  1960.00 |    -0.14 | -0.63 |    18.83 |       0.06 |       19.48 |
| top 5, 1980–2024           |  2874.00 |    -0.40 | -2.35 |    17.71 |       0.04 |       19.85 |
| top 20, 1980–2024          | 10056.00 |    -0.70 | -5.10 |    12.34 |      -0.17 |       20.51 |
| top 10, same sector        |  3219.00 |    -0.38 | -2.20 |    15.81 |       0.02 |       20.00 |
| top 10, cross sector       |  2177.00 |    -0.84 | -3.17 |    12.22 |      -0.41 |       20.63 |

Calendar time (average of open trades, 1980-2024): -0.55% a month (Newey-West t = -2.65). U.S. stocks 1962-2008: 1.03% per trade, 30% converge.

## Fundamental spreads (same rules, fixed pairs)

|                               |       N |   mean % |     t |   % conv |   median % |   days held |   in top 10 (% of formations available) |
|:------------------------------|--------:|---------:|------:|---------:|-----------:|------------:|----------------------------------------:|
| WTI–Brent                     |  122.00 |    -0.95 | -1.88 |     6.56 |      -0.33 |       21.09 |                                   55.83 |
| Heating oil–Brent (crack)     |  136.00 |    -0.44 | -1.24 |    12.50 |       0.10 |       20.48 |                                   62.75 |
| Gasoil–Brent (crack)          |  176.00 |     0.72 |  1.36 |    21.59 |       0.78 |       19.22 |                                   54.04 |
| Gold–silver                   |  229.00 |    -0.81 | -1.34 |     4.80 |       0.54 |       21.38 |                                   42.43 |
| Gold–platinum                 |  244.00 |     0.11 |  0.24 |     7.79 |       0.54 |       21.06 |                                   43.42 |
| Corn–wheat (CBOT)             |  288.00 |    -0.26 | -0.54 |     9.03 |      -0.34 |       20.75 |                                   36.58 |
| CBOT–London wheat             |  193.00 |     0.92 |  1.25 |    12.95 |       1.16 |       20.17 |                                   20.75 |
| Copper–aluminium              |  222.00 |     1.42 |  2.54 |    11.26 |       1.71 |       20.67 |                                   29.19 |
| Zinc–lead                     |  203.00 |     0.29 |  0.44 |     9.85 |       0.56 |       20.66 |                                   17.10 |
| Raw–white sugar               |  219.00 |    -0.76 | -1.66 |     4.11 |      -0.77 |       21.24 |                                   21.98 |
| NY–London cocoa               |  329.00 |    -0.27 | -0.86 |    14.59 |      -0.01 |       20.29 |                                   49.70 |
| All fundamental spreads       | 2361.00 |     0.01 |  0.04 |    10.42 |       0.28 |       20.65 |                                  nan    |
| Distance top 10 (same period) | 5383.00 |    -0.54 | -3.50 |    14.40 |      -0.08 |       20.25 |                                  nan    |

## Pooled regressions, distance top 10 (univariate rows, then multivariate)

ln_n_eligible = log number of eligible contracts in the formation (J&W Table 1B: more eligible assets → higher profits). carry_pp = carry of the long leg minus the short leg on the divergence day (annualised, pp): positive means the trade is long the higher roll yield.

|               |   coef |     t |        N |   adj_R2 |
|:--------------|-------:|------:|---------:|---------:|
| ln_n_eligible |  1.189 | 2.459 | 5396.000 |    0.003 |
| same_sector_f |  0.462 | 1.518 | 5396.000 |    0.001 |
| fundamental   |  0.349 | 1.369 | 5396.000 |    0.000 |
| carry_pp      |  0.001 | 0.406 | 5387.000 |   -0.000 |

|               |   coef |     t |        N |   adj_R2 |
|:--------------|-------:|------:|---------:|---------:|
| ln_n_eligible |  1.119 | 2.217 | 5387.000 |    0.003 |
| same_sector_f |  0.298 | 0.941 | 5387.000 |    0.003 |
| carry_pp      |  0.000 | 0.158 | 5387.000 |    0.003 |

With time fixed effects the eligible-count effect disappears: the number of contracts grows over time, so the univariate coefficient is a time trend, not a few-pairs effect.

|                          |   coef |      t |        N |   adj_R2 |
|:-------------------------|-------:|-------:|---------:|---------:|
| ln_n_eligible, decade FE | -0.022 | -0.034 | 5396.000 |    0.004 |
| ln_n_eligible, year FE   | -0.545 | -0.869 | 5396.000 |    0.018 |
