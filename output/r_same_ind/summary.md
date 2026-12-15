# Pairs trading baseline: r_same_ind

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = same, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |     ours |   J&W Table 4A |
|:-----------------|---------:|---------------:|
| N                | 89157.00 |      103386.00 |
| mean_%           |     1.49 |           0.97 |
| t_clustered      |    51.76 |          30.41 |
| pct_converge     |    35.53 |          36.20 |
| mean_if_conv_%   |     5.10 |           6.38 |
| mean_if_noconv_% |    -0.49 |          -2.09 |
| sd_%             |     4.94 |           6.57 |
| P1_%             |   -12.19 |         -17.83 |
| P10_%            |    -4.12 |          -7.04 |
| P25_%            |    -1.17 |          -2.73 |
| P50_%            |     1.71 |           1.59 |
| P75_%            |     4.52 |           5.23 |
| P90_%            |     6.95 |           8.21 |
| P99_%            |    12.46 |          15.19 |
| skew             |    -0.69 |          -0.78 |
| kurtosis         |    18.93 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 32819.00 |     2.20 | 45.48 |          41.30 |         1.49 |
| 1978–1993 | 31986.00 |     1.74 | 46.65 |          39.12 |         1.09 |
| 1994–2008 | 24352.00 |     0.21 |  3.73 |          23.04 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      2.31 |      4.36 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      2.35 |      3.94 |     0.00 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      2.25 |      4.31 |     0.00 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      2.24 |      3.81 |     0.00 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.38 |      9.83 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.37 |      9.62 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.37 |     10.18 |     0.05 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.35 |      9.06 |     0.04 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.39 |     10.13 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.38 |      9.90 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.39 |     10.44 |     0.05 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.37 |      9.27 |     0.04 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |     ours |       J&W |
|:-----------------------------------------------|---------:|----------:|
| round-trip trades                              | 89157.00 | 103386.00 |
| avg eligible stocks per formation              |   857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |  2129.69 |    nan    |
| avg trades per pair per 6m period              |     1.57 |    nan    |
| utilities share of pair constituents %         |    86.73 |     29.14 |
| cum. price difference at divergence (mean) %   |     6.19 |      6.68 |
| cum. price difference at divergence (median) % |     5.89 |      6.28 |
| return difference on divergence day (mean) %   |     2.42 |      2.84 |
| return difference on divergence day (median) % |     1.93 |      2.29 |
| avg trading days held                          |    17.13 |    nan    |
| % exits: converged                             |    35.53 |     36.20 |
| % exits: max hold (1 month)                    |    64.31 |    nan    |
| % exits: delisting                             |     0.16 |    nan    |
| runtime (s)                                    |    12.57 |    nan    |
