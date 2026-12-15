# Pairs trading baseline: c_band05

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |     ours |   J&W Table 4A |
|:-----------------|---------:|---------------:|
| N                | 94953.00 |      103386.00 |
| mean_%           |     1.04 |           0.97 |
| t_clustered      |    30.25 |          30.41 |
| pct_converge     |    42.36 |          36.20 |
| mean_if_conv_%   |     5.73 |           6.38 |
| mean_if_noconv_% |    -2.40 |          -2.09 |
| sd_%             |     6.58 |           6.57 |
| P1_%             |   -18.30 |         -17.83 |
| P10_%            |    -7.00 |          -7.04 |
| P25_%            |    -2.55 |          -2.73 |
| P50_%            |     1.84 |           1.59 |
| P75_%            |     5.24 |           5.23 |
| P90_%            |     8.07 |           8.21 |
| P99_%            |    14.84 |          15.19 |
| skew             |    -0.85 |          -0.78 |
| kurtosis         |     7.43 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 33239.00 |     1.53 | 28.93 |          47.24 |         1.49 |
| 1978–1993 | 32356.00 |     1.18 | 19.27 |          43.14 |         1.09 |
| 1994–2008 | 29358.00 |     0.33 |  5.25 |          35.98 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.42 |     10.58 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.36 |     10.14 |     0.01 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.37 |     10.58 |     0.13 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.38 |      9.93 |     0.13 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.28 |      9.59 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.27 |      9.21 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.27 |      9.92 |     0.13 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.28 |      9.32 |     0.14 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.29 |      9.71 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.28 |      9.31 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.28 |     10.02 |     0.13 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.28 |      9.43 |     0.14 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |     ours |       J&W |
|:-----------------------------------------------|---------:|----------:|
| round-trip trades                              | 94953.00 | 103386.00 |
| avg eligible stocks per formation              |   857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |  2129.69 |    nan    |
| avg trades per pair per 6m period              |     1.67 |    nan    |
| utilities share of pair constituents %         |    29.49 |     29.14 |
| cum. price difference at divergence (mean) %   |     7.67 |      6.68 |
| cum. price difference at divergence (median) % |     7.26 |      6.28 |
| return difference on divergence day (mean) %   |     3.01 |      2.84 |
| return difference on divergence day (median) % |     2.36 |      2.29 |
| avg trading days held                          |    16.05 |    nan    |
| % exits: converged                             |    42.36 |     36.20 |
| % exits: max hold (1 month)                    |    57.47 |    nan    |
| % exits: delisting                             |     0.17 |    nan    |
| runtime (s)                                    |    10.81 |    nan    |
