# Pairs trading baseline: r_no_util

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |     ours |   J&W Table 4A |
|:-----------------|---------:|---------------:|
| N                | 92493.00 |      103386.00 |
| mean_%           |     1.08 |           0.97 |
| t_clustered      |    31.29 |          30.41 |
| pct_converge     |    29.84 |          36.20 |
| mean_if_conv_%   |     8.31 |           6.38 |
| mean_if_noconv_% |    -1.99 |          -2.09 |
| sd_%             |     7.79 |           6.57 |
| P1_%             |   -20.20 |         -17.83 |
| P10_%            |    -8.41 |          -7.04 |
| P25_%            |    -3.46 |          -2.73 |
| P50_%            |     1.56 |           1.59 |
| P75_%            |     6.32 |           5.23 |
| P90_%            |     9.95 |           8.21 |
| P99_%            |    17.81 |          15.19 |
| skew             |    -0.63 |          -0.78 |
| kurtosis         |     6.12 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 31827.00 |     1.42 | 24.48 |          32.07 |         1.49 |
| 1978–1993 | 32125.00 |     1.30 | 23.25 |          30.57 |         1.09 |
| 1994–2008 | 28541.00 |     0.46 |  7.12 |          26.52 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.28 |     11.51 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.23 |     10.98 |     0.02 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.26 |     12.15 |     0.23 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.26 |     11.24 |     0.23 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.29 |     10.75 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.28 |     10.12 |     0.02 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.29 |     11.36 |     0.24 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.29 |     10.34 |     0.24 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.29 |     10.84 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.28 |     10.19 |     0.02 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.29 |     11.46 |     0.24 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.29 |     10.43 |     0.24 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |     ours |       J&W |
|:-----------------------------------------------|---------:|----------:|
| round-trip trades                              | 92493.00 | 103386.00 |
| avg eligible stocks per formation              |   759.99 |    nan    |
| avg NYSE/AMEX common stocks with ME            |  2129.69 |    nan    |
| avg trades per pair per 6m period              |     1.63 |    nan    |
| utilities share of pair constituents %         |     0.00 |     29.14 |
| cum. price difference at divergence (mean) %   |     8.55 |      6.68 |
| cum. price difference at divergence (median) % |     8.16 |      6.28 |
| return difference on divergence day (mean) %   |     3.32 |      2.84 |
| return difference on divergence day (median) % |     2.61 |      2.29 |
| avg trading days held                          |    17.86 |    nan    |
| % exits: converged                             |    29.84 |     36.20 |
| % exits: max hold (1 month)                    |    70.01 |    nan    |
| % exits: delisting                             |     0.15 |    nan    |
| runtime (s)                                    |    12.77 |    nan    |
