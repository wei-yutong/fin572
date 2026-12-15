# Pairs trading baseline: v_noreopen

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |     ours |   J&W Table 4A |
|:-----------------|---------:|---------------:|
| N                | 55122.00 |      103386.00 |
| mean_%           |     0.92 |           0.97 |
| t_clustered      |    21.90 |          30.41 |
| pct_converge     |    27.77 |          36.20 |
| mean_if_conv_%   |     7.26 |           6.38 |
| mean_if_noconv_% |    -1.52 |          -2.09 |
| sd_%             |     6.73 |           6.57 |
| P1_%             |   -18.00 |         -17.83 |
| P10_%            |    -7.17 |          -7.04 |
| P25_%            |    -2.87 |          -2.73 |
| P50_%            |     1.31 |           1.59 |
| P75_%            |     5.35 |           5.23 |
| P90_%            |     8.54 |           8.21 |
| P99_%            |    15.38 |          15.19 |
| skew             |    -0.64 |          -0.78 |
| kurtosis         |     6.78 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 18593.00 |     1.45 | 23.16 |          31.14 |         1.49 |
| 1978–1993 | 18758.00 |     0.99 | 12.67 |          27.60 |         1.09 |
| 1994–2008 | 17771.00 |     0.30 |  3.97 |          24.43 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.17 |      9.81 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.12 |      9.27 |     0.01 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.11 |      9.72 |     0.11 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.10 |      8.94 |     0.11 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.15 |      9.68 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.14 |      9.14 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.14 |      9.60 |     0.11 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.14 |      8.93 |     0.12 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.15 |      9.77 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.15 |      9.23 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.14 |      9.69 |     0.11 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.14 |      9.02 |     0.12 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |     ours |       J&W |
|:-----------------------------------------------|---------:|----------:|
| round-trip trades                              | 55122.00 | 103386.00 |
| avg eligible stocks per formation              |   857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |  2129.69 |    nan    |
| avg trades per pair per 6m period              |     0.97 |    nan    |
| utilities share of pair constituents %         |    29.49 |     29.14 |
| cum. price difference at divergence (mean) %   |     7.67 |      6.68 |
| cum. price difference at divergence (median) % |     7.28 |      6.28 |
| return difference on divergence day (mean) %   |     2.81 |      2.84 |
| return difference on divergence day (median) % |     2.25 |      2.29 |
| avg trading days held                          |    18.19 |    nan    |
| % exits: converged                             |    27.77 |     36.20 |
| % exits: max hold (1 month)                    |    72.04 |    nan    |
| % exits: delisting                             |     0.19 |    nan    |
| runtime (s)                                    |    10.03 |    nan    |
