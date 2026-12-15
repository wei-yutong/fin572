# Pairs trading baseline: oos

Signals 2009-01 to 2024-06. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |     ours |   J&W Table 4A |
|:-----------------|---------:|---------------:|
| N                | 26563.00 |      103386.00 |
| mean_%           |     0.24 |           0.97 |
| t_clustered      |     3.64 |          30.41 |
| pct_converge     |    20.98 |          36.20 |
| mean_if_conv_%   |     7.56 |           6.38 |
| mean_if_noconv_% |    -1.70 |          -2.09 |
| sd_%             |     6.69 |           6.57 |
| P1_%             |   -17.49 |         -17.83 |
| P10_%            |    -7.67 |          -7.04 |
| P25_%            |    -3.49 |          -2.73 |
| P50_%            |     0.47 |           1.59 |
| P75_%            |     4.44 |           5.23 |
| P90_%            |     7.75 |           8.21 |
| P99_%            |    15.66 |          15.19 |
| skew             |    -0.56 |          -0.78 |
| kurtosis         |     8.84 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |    N |   mean_% |   t |   pct_converge |   J&W mean_% |
|:----------|-----:|---------:|----:|---------------:|-------------:|
| 1962–1977 | 0.00 |      nan | nan |            nan |         1.49 |
| 1978–1993 | 0.00 |      nan | nan |            nan |         1.09 |
| 1994–2008 | 0.00 |      nan | nan |            nan |         0.24 |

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

## Diagnostics (cf. J&W Table 3)

|                                                |     ours |       J&W |
|:-----------------------------------------------|---------:|----------:|
| round-trip trades                              | 26563.00 | 103386.00 |
| avg eligible stocks per formation              |   739.54 |    nan    |
| avg NYSE/AMEX common stocks with ME            |  1522.49 |    nan    |
| avg trades per pair per 6m period              |     1.39 |    nan    |
| utilities share of pair constituents %         |    16.58 |     29.14 |
| cum. price difference at divergence (mean) %   |     7.35 |      6.68 |
| cum. price difference at divergence (median) % |     6.89 |      6.28 |
| return difference on divergence day (mean) %   |     2.82 |      2.84 |
| return difference on divergence day (median) % |     1.89 |      2.29 |
| avg trading days held                          |    18.88 |    nan    |
| % exits: converged                             |    20.98 |     36.20 |
| % exits: max hold (1 month)                    |    78.94 |    nan    |
| % exits: delisting                             |     0.08 |    nan    |
| runtime (s)                                    |     5.47 |    nan    |
