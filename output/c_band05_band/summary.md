# Pairs trading baseline: c_band05_band

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |      ours |   J&W Table 4A |
|:-----------------|----------:|---------------:|
| N                | 145459.00 |      103386.00 |
| mean_%           |      0.86 |           0.97 |
| t_clustered      |     31.84 |          30.41 |
| pct_converge     |     40.21 |          36.20 |
| mean_if_conv_%   |      5.74 |           6.38 |
| mean_if_noconv_% |     -2.42 |          -2.09 |
| sd_%             |      6.55 |           6.57 |
| P1_%             |    -18.18 |         -17.83 |
| P10_%            |     -7.13 |          -7.04 |
| P25_%            |     -2.76 |          -2.73 |
| P50_%            |      1.61 |           1.59 |
| P75_%            |      5.07 |           5.23 |
| P90_%            |      7.90 |           8.21 |
| P99_%            |     14.66 |          15.19 |
| skew             |     -0.79 |          -0.78 |
| kurtosis         |      7.63 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 51817.00 |     1.18 | 28.28 |          43.40 |         1.49 |
| 1978–1993 | 49962.00 |     1.01 | 21.70 |          40.79 |         1.09 |
| 1994–2008 | 43680.00 |     0.33 |  6.23 |          35.76 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.14 |     11.03 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.09 |     10.47 |     0.01 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.13 |     11.15 |     0.17 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.13 |     10.24 |     0.17 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.36 |      9.91 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.35 |      9.47 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.36 |     10.15 |     0.16 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.36 |      9.38 |     0.16 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.37 |     10.03 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.35 |      9.58 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.37 |     10.27 |     0.16 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.37 |      9.49 |     0.16 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |      ours |       J&W |
|:-----------------------------------------------|----------:|----------:|
| round-trip trades                              | 145459.00 | 103386.00 |
| avg eligible stocks per formation              |    857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |   2129.69 |    nan    |
| avg trades per pair per 6m period              |      2.56 |    nan    |
| utilities share of pair constituents %         |     29.49 |     29.14 |
| cum. price difference at divergence (mean) %   |      7.65 |      6.68 |
| cum. price difference at divergence (median) % |      7.28 |      6.28 |
| return difference on divergence day (mean) %   |      2.74 |      2.84 |
| return difference on divergence day (median) % |      2.19 |      2.29 |
| avg trading days held                          |     16.37 |    nan    |
| % exits: converged                             |     40.21 |     36.20 |
| % exits: max hold (1 month)                    |     59.62 |    nan    |
| % exits: delisting                             |      0.17 |    nan    |
| runtime (s)                                    |     11.09 |    nan    |
