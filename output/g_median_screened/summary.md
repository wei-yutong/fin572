# Pairs trading baseline: g_median_screened

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |     ours |   J&W Table 4A |
|:-----------------|---------:|---------------:|
| N                | 89570.00 |      103386.00 |
| mean_%           |     1.04 |           0.97 |
| t_clustered      |    29.08 |          30.41 |
| pct_converge     |    29.11 |          36.20 |
| mean_if_conv_%   |     7.46 |           6.38 |
| mean_if_noconv_% |    -1.59 |          -2.09 |
| sd_%             |     6.94 |           6.57 |
| P1_%             |   -18.31 |         -17.83 |
| P10_%            |    -7.30 |          -7.04 |
| P25_%            |    -2.93 |          -2.73 |
| P50_%            |     1.45 |           1.59 |
| P75_%            |     5.60 |           5.23 |
| P90_%            |     8.90 |           8.21 |
| P99_%            |    16.13 |          15.19 |
| skew             |    -0.65 |          -0.78 |
| kurtosis         |     6.87 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 31116.00 |     1.51 | 26.32 |          32.53 |         1.49 |
| 1978–1993 | 30501.00 |     1.16 | 18.98 |          29.04 |         1.09 |
| 1994–2008 | 27953.00 |     0.40 |  5.92 |          25.37 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.23 |     10.56 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.18 |      9.84 |     0.01 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.21 |     10.43 |     0.16 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.22 |      9.91 |     0.17 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.27 |      9.76 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.26 |      9.24 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.26 |      9.77 |     0.16 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.26 |      9.34 |     0.17 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.27 |      9.90 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.26 |      9.36 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.27 |      9.89 |     0.16 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.27 |      9.46 |     0.17 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |     ours |       J&W |
|:-----------------------------------------------|---------:|----------:|
| round-trip trades                              | 89570.00 | 103386.00 |
| avg eligible stocks per formation              |   591.21 |    nan    |
| avg NYSE/AMEX common stocks with ME            |  2129.69 |    nan    |
| avg trades per pair per 6m period              |     1.57 |    nan    |
| utilities share of pair constituents %         |    27.11 |     29.14 |
| cum. price difference at divergence (mean) %   |     7.87 |      6.68 |
| cum. price difference at divergence (median) % |     7.47 |      6.28 |
| return difference on divergence day (mean) %   |     2.97 |      2.84 |
| return difference on divergence day (median) % |     2.32 |      2.29 |
| avg trading days held                          |    17.97 |    nan    |
| % exits: converged                             |    29.11 |     36.20 |
| % exits: max hold (1 month)                    |    70.70 |    nan    |
| % exits: delisting                             |     0.20 |    nan    |
| runtime (s)                                    |    14.30 |    nan    |
