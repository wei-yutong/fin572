# Pairs trading baseline: c_band025

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |     ours |   J&W Table 4A |
|:-----------------|---------:|---------------:|
| N                | 93450.00 |      103386.00 |
| mean_%           |     1.04 |           0.97 |
| t_clustered      |    29.24 |          30.41 |
| pct_converge     |    36.10 |          36.20 |
| mean_if_conv_%   |     6.42 |           6.38 |
| mean_if_noconv_% |    -2.01 |          -2.09 |
| sd_%             |     6.75 |           6.57 |
| P1_%             |   -18.49 |         -17.83 |
| P10_%            |    -7.14 |          -7.04 |
| P25_%            |    -2.73 |          -2.73 |
| P50_%            |     1.66 |           1.59 |
| P75_%            |     5.42 |           5.23 |
| P90_%            |     8.41 |           8.21 |
| P99_%            |    15.37 |          15.19 |
| skew             |    -0.75 |          -0.78 |
| kurtosis         |     7.04 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 32698.00 |     1.53 | 28.02 |          40.46 |         1.49 |
| 1978–1993 | 31845.00 |     1.17 | 18.53 |          36.47 |         1.09 |
| 1994–2008 | 28907.00 |     0.33 |  5.07 |          30.76 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.33 |     10.44 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.27 |     10.01 |     0.01 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.28 |     10.45 |     0.13 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.29 |      9.80 |     0.14 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.28 |      9.35 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.26 |      8.97 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.27 |      9.68 |     0.14 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.27 |      9.09 |     0.15 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.28 |      9.46 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.27 |      9.07 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.27 |      9.78 |     0.14 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.28 |      9.20 |     0.14 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |     ours |       J&W |
|:-----------------------------------------------|---------:|----------:|
| round-trip trades                              | 93450.00 | 103386.00 |
| avg eligible stocks per formation              |   857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |  2129.69 |    nan    |
| avg trades per pair per 6m period              |     1.64 |    nan    |
| utilities share of pair constituents %         |    29.49 |     29.14 |
| cum. price difference at divergence (mean) %   |     7.67 |      6.68 |
| cum. price difference at divergence (median) % |     7.26 |      6.28 |
| return difference on divergence day (mean) %   |     3.01 |      2.84 |
| return difference on divergence day (median) % |     2.35 |      2.29 |
| avg trading days held                          |    17.01 |    nan    |
| % exits: converged                             |    36.10 |     36.20 |
| % exits: max hold (1 month)                    |    63.72 |    nan    |
| % exits: delisting                             |     0.18 |    nan    |
| runtime (s)                                    |    11.76 |    nan    |
