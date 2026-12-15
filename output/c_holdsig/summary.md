# Pairs trading baseline: c_holdsig

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |     ours |   J&W Table 4A |
|:-----------------|---------:|---------------:|
| N                | 92028.00 |      103386.00 |
| mean_%           |     1.02 |           0.97 |
| t_clustered      |    28.70 |          30.41 |
| pct_converge     |    29.32 |          36.20 |
| mean_if_conv_%   |     7.11 |           6.38 |
| mean_if_noconv_% |    -1.51 |          -2.09 |
| sd_%             |     6.77 |           6.57 |
| P1_%             |   -18.12 |         -17.83 |
| P10_%            |    -7.06 |          -7.04 |
| P25_%            |    -2.77 |          -2.73 |
| P50_%            |     1.42 |           1.59 |
| P75_%            |     5.39 |           5.23 |
| P90_%            |     8.65 |           8.21 |
| P99_%            |    15.68 |          15.19 |
| skew             |    -0.63 |          -0.78 |
| kurtosis         |     6.97 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 32179.00 |     1.51 | 27.56 |          33.07 |         1.49 |
| 1978–1993 | 31381.00 |     1.13 | 17.97 |          29.37 |         1.09 |
| 1994–2008 | 28468.00 |     0.34 |  5.19 |          25.03 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.29 |     10.61 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.24 |     10.17 |     0.01 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.24 |     10.53 |     0.12 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.25 |      9.88 |     0.12 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.27 |      9.36 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.26 |      8.98 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.26 |      9.60 |     0.13 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.26 |      9.02 |     0.14 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.27 |      9.47 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.26 |      9.08 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.26 |      9.70 |     0.13 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.26 |      9.13 |     0.14 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |     ours |       J&W |
|:-----------------------------------------------|---------:|----------:|
| round-trip trades                              | 92028.00 | 103386.00 |
| avg eligible stocks per formation              |   857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |  2129.69 |    nan    |
| avg trades per pair per 6m period              |     1.62 |    nan    |
| utilities share of pair constituents %         |    29.49 |     29.14 |
| cum. price difference at divergence (mean) %   |     7.67 |      6.68 |
| cum. price difference at divergence (median) % |     7.26 |      6.28 |
| return difference on divergence day (mean) %   |     3.01 |      2.84 |
| return difference on divergence day (median) % |     2.35 |      2.29 |
| avg trading days held                          |    17.10 |    nan    |
| % exits: converged                             |    29.32 |     36.20 |
| % exits: max hold (1 month)                    |    70.50 |    nan    |
| % exits: delisting                             |     0.18 |    nan    |
| runtime (s)                                    |    10.85 |    nan    |
