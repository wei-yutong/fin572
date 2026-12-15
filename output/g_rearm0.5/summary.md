# Pairs trading baseline: g_rearm0.5

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |      ours |   J&W Table 4A |
|:-----------------|----------:|---------------:|
| N                | 100531.00 |      103386.00 |
| mean_%           |      0.99 |           0.97 |
| t_clustered      |     29.03 |          30.41 |
| pct_converge     |     30.20 |          36.20 |
| mean_if_conv_%   |      7.12 |           6.38 |
| mean_if_noconv_% |     -1.66 |          -2.09 |
| sd_%             |      6.86 |           6.57 |
| P1_%             |    -18.56 |         -17.83 |
| P10_%            |     -7.23 |          -7.04 |
| P25_%            |     -2.87 |          -2.73 |
| P50_%            |      1.45 |           1.59 |
| P75_%            |      5.48 |           5.23 |
| P90_%            |      8.70 |           8.21 |
| P99_%            |     15.72 |          15.19 |
| skew             |     -0.66 |          -0.78 |
| kurtosis         |      6.66 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 35357.00 |     1.43 | 27.12 |          33.48 |         1.49 |
| 1978–1993 | 34415.00 |     1.13 | 18.77 |          30.45 |         1.09 |
| 1994–2008 | 30759.00 |     0.34 |  5.33 |          26.17 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.19 |     10.45 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.14 |      9.93 |     0.01 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.15 |     10.59 |     0.14 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.15 |      9.88 |     0.15 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.29 |      9.36 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.27 |      8.99 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.27 |      9.68 |     0.15 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.28 |      9.08 |     0.15 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.29 |      9.47 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.28 |      9.10 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.28 |      9.78 |     0.15 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.28 |      9.20 |     0.15 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |      ours |       J&W |
|:-----------------------------------------------|----------:|----------:|
| round-trip trades                              | 100531.00 | 103386.00 |
| avg eligible stocks per formation              |    857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |   2129.69 |    nan    |
| avg trades per pair per 6m period              |      1.77 |    nan    |
| utilities share of pair constituents %         |     29.49 |     29.14 |
| cum. price difference at divergence (mean) %   |      7.64 |      6.68 |
| cum. price difference at divergence (median) % |      7.25 |      6.28 |
| return difference on divergence day (mean) %   |      2.92 |      2.84 |
| return difference on divergence day (median) % |      2.33 |      2.29 |
| avg trading days held                          |     17.85 |    nan    |
| % exits: converged                             |     30.20 |     36.20 |
| % exits: max hold (1 month)                    |     69.61 |    nan    |
| % exits: delisting                             |      0.19 |    nan    |
| runtime (s)                                    |     16.81 |    nan    |
