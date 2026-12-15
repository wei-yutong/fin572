# Pairs trading baseline: r_unique

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |     ours |   J&W Table 4A |
|:-----------------|---------:|---------------:|
| N                | 92204.00 |      103386.00 |
| mean_%           |     1.11 |           0.97 |
| t_clustered      |    33.62 |          30.41 |
| pct_converge     |    29.57 |          36.20 |
| mean_if_conv_%   |     8.69 |           6.38 |
| mean_if_noconv_% |    -2.08 |          -2.09 |
| sd_%             |     8.26 |           6.57 |
| P1_%             |   -22.01 |         -17.83 |
| P10_%            |    -8.77 |          -7.04 |
| P25_%            |    -3.62 |          -2.73 |
| P50_%            |     1.58 |           1.59 |
| P75_%            |     6.55 |           5.23 |
| P90_%            |    10.43 |           8.21 |
| P99_%            |    18.91 |          15.19 |
| skew             |    -0.65 |          -0.78 |
| kurtosis         |     7.07 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 31874.00 |     1.52 | 28.46 |          32.10 |         1.49 |
| 1978–1993 | 31821.00 |     1.26 | 23.62 |          30.08 |         1.09 |
| 1994–2008 | 28509.00 |     0.46 |  7.38 |          26.16 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.36 |     12.00 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.31 |     11.95 |     0.02 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.28 |     11.88 |     0.20 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.28 |     11.00 |     0.20 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.30 |     11.02 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.28 |     10.97 |     0.03 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.28 |     11.58 |     0.19 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.29 |     10.56 |     0.19 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.30 |     11.13 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.29 |     11.07 |     0.02 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.29 |     11.68 |     0.19 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.29 |     10.66 |     0.19 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |     ours |       J&W |
|:-----------------------------------------------|---------:|----------:|
| round-trip trades                              | 92204.00 | 103386.00 |
| avg eligible stocks per formation              |   857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |  2129.69 |    nan    |
| avg trades per pair per 6m period              |     1.62 |    nan    |
| utilities share of pair constituents %         |    17.83 |     29.14 |
| cum. price difference at divergence (mean) %   |     9.03 |      6.68 |
| cum. price difference at divergence (median) % |     8.63 |      6.28 |
| return difference on divergence day (mean) %   |     3.49 |      2.84 |
| return difference on divergence day (median) % |     2.72 |      2.29 |
| avg trading days held                          |    17.90 |    nan    |
| % exits: converged                             |    29.57 |     36.20 |
| % exits: max hold (1 month)                    |    70.25 |    nan    |
| % exits: delisting                             |     0.18 |    nan    |
| runtime (s)                                    |    14.06 |    nan    |
