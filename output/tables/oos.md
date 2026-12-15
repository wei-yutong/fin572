# Out-of-sample 2009-2024 (signals 2009-01 to 2024-06; same rules as the baseline)

Event time: N = 26,563, mean = 0.24% per trade (t = 3.64), 21.0% converge. Baseline 1962-2008: 1.03% (t = 28.25), 30.5%; J&W 1994-2008: 0.24%.

Before transaction costs. 2024 only has signals to June.

## By signal year

|   year |       N |   mean_pct |   pct_conv |     t |
|-------:|--------:|-----------:|-----------:|------:|
|   2009 | 1909.00 |       1.21 |      26.93 |  4.96 |
|   2010 | 1422.00 |       0.07 |      11.53 |  0.32 |
|   2011 | 1659.00 |       0.45 |      22.54 |  2.30 |
|   2012 | 1570.00 |       0.18 |      16.56 |  0.97 |
|   2013 | 1722.00 |       0.50 |      18.23 |  3.00 |
|   2014 | 1702.00 |       0.01 |      18.92 |  0.05 |
|   2015 | 1697.00 |      -0.02 |      20.62 | -0.11 |
|   2016 | 1878.00 |       0.24 |      23.75 |  1.04 |
|   2017 | 1531.00 |      -0.64 |      15.09 | -2.71 |
|   2018 | 1793.00 |       0.03 |      21.47 |  0.15 |
|   2019 | 1593.00 |       0.25 |      19.15 |  1.11 |
|   2020 | 2242.00 |       1.31 |      34.97 |  3.25 |
|   2021 | 1555.00 |       0.30 |      17.43 |  1.49 |
|   2022 | 1851.00 |      -0.32 |      20.69 | -1.15 |
|   2023 | 1649.00 |      -0.11 |      20.50 | -0.38 |
|   2024 |  790.00 |      -0.60 |      16.58 | -1.77 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 186.00 |      0.24 |      2.00 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 186.00 |      0.14 |      1.31 |     0.08 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 186.00 |      0.18 |      1.95 |     0.20 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 186.00 |      0.18 |      1.96 |     0.20 |          1.32 |
| ('GGR committed', 'mean')                                        | 186.00 |      0.06 |      1.67 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 186.00 |      0.04 |      1.20 |     0.04 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 186.00 |      0.04 |      1.62 |     0.14 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 186.00 |      0.04 |      1.63 |     0.14 |          1.32 |
| ('GGR employed', 'mean')                                         | 186.00 |      0.06 |      1.68 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 186.00 |      0.04 |      1.21 |     0.04 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 186.00 |      0.05 |      1.63 |     0.14 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 186.00 |      0.04 |      1.65 |     0.14 |          1.32 |

