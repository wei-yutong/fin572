# Pairs trading baseline: baseline

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |      ours |   J&W Table 4A |
|:-----------------|----------:|---------------:|
| N                | 139568.00 |      103386.00 |
| mean_%           |      0.83 |           0.97 |
| t_clustered      |     29.22 |          30.41 |
| pct_converge     |     28.49 |          36.20 |
| mean_if_conv_%   |      7.19 |           6.38 |
| mean_if_noconv_% |     -1.70 |          -2.09 |
| sd_%             |      6.85 |           6.57 |
| P1_%             |    -18.39 |         -17.83 |
| P10_%            |     -7.36 |          -7.04 |
| P25_%            |     -3.06 |          -2.73 |
| P50_%            |      1.21 |           1.59 |
| P75_%            |      5.31 |           5.23 |
| P90_%            |      8.58 |           8.21 |
| P99_%            |     15.66 |          15.19 |
| skew             |     -0.60 |          -0.78 |
| kurtosis         |      6.92 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 49493.00 |     1.14 | 25.80 |          30.78 |         1.49 |
| 1978–1993 | 47814.00 |     0.96 | 19.59 |          28.50 |         1.09 |
| 1994–2008 | 42261.00 |     0.32 |  5.88 |          25.80 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.00 |     10.72 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      0.96 |     10.16 |     0.01 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      0.99 |     10.85 |     0.17 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.00 |     10.02 |     0.17 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.33 |      9.47 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.32 |      9.04 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.33 |      9.79 |     0.17 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.33 |      9.08 |     0.17 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.34 |      9.58 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.32 |      9.14 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.33 |      9.89 |     0.17 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.34 |      9.19 |     0.17 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |      ours |       J&W |
|:-----------------------------------------------|----------:|----------:|
| round-trip trades                              | 139568.00 | 103386.00 |
| avg eligible stocks per formation              |    857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |   2129.69 |    nan    |
| avg trades per pair per 6m period              |      2.45 |    nan    |
| utilities share of pair constituents %         |     29.49 |     29.14 |
| cum. price difference at divergence (mean) %   |      7.65 |      6.68 |
| cum. price difference at divergence (median) % |      7.28 |      6.28 |
| return difference on divergence day (mean) %   |      2.72 |      2.84 |
| return difference on divergence day (median) % |      2.17 |      2.29 |
| avg trading days held                          |     18.05 |    nan    |
| % exits: converged                             |     28.49 |     36.20 |
| % exits: max hold (1 month)                    |     71.32 |    nan    |
| % exits: delisting                             |      0.18 |    nan    |
| runtime (s)                                    |     12.13 |    nan    |
