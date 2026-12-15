# Pairs trading baseline: c_rms

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |     ours |   J&W Table 4A |
|:-----------------|---------:|---------------:|
| N                | 87627.00 |      103386.00 |
| mean_%           |     1.06 |           0.97 |
| t_clustered      |    27.97 |          30.41 |
| pct_converge     |    28.50 |          36.20 |
| mean_if_conv_%   |     7.51 |           6.38 |
| mean_if_noconv_% |    -1.52 |          -2.09 |
| sd_%             |     6.98 |           6.57 |
| P1_%             |   -18.70 |         -17.83 |
| P10_%            |    -7.30 |          -7.04 |
| P25_%            |    -2.89 |          -2.73 |
| P50_%            |     1.47 |           1.59 |
| P75_%            |     5.62 |           5.23 |
| P90_%            |     8.93 |           8.21 |
| P99_%            |    16.17 |          15.19 |
| skew             |    -0.61 |          -0.78 |
| kurtosis         |     6.59 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 30305.00 |     1.57 | 26.71 |          31.98 |         1.49 |
| 1978–1993 | 29842.00 |     1.15 | 17.08 |          28.47 |         1.09 |
| 1994–2008 | 27480.00 |     0.38 |  5.55 |          24.70 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.27 |     10.51 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.21 |     10.00 |     0.01 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.21 |     10.35 |     0.15 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.21 |      9.72 |     0.15 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.26 |      9.34 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.25 |      8.91 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.25 |      9.62 |     0.15 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.25 |      9.06 |     0.16 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.27 |      9.49 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.26 |      9.05 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.26 |      9.75 |     0.15 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.26 |      9.20 |     0.16 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |     ours |       J&W |
|:-----------------------------------------------|---------:|----------:|
| round-trip trades                              | 87627.00 | 103386.00 |
| avg eligible stocks per formation              |   857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |  2129.69 |    nan    |
| avg trades per pair per 6m period              |     1.54 |    nan    |
| utilities share of pair constituents %         |    29.49 |     29.14 |
| cum. price difference at divergence (mean) %   |     8.03 |      6.68 |
| cum. price difference at divergence (median) % |     7.60 |      6.28 |
| return difference on divergence day (mean) %   |     3.04 |      2.84 |
| return difference on divergence day (median) % |     2.37 |      2.29 |
| avg trading days held                          |    18.05 |    nan    |
| % exits: converged                             |    28.50 |     36.20 |
| % exits: max hold (1 month)                    |    71.31 |    nan    |
| % exits: delisting                             |     0.19 |    nan    |
| runtime (s)                                    |    10.92 |    nan    |
