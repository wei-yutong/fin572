# Pairs trading baseline: g_rearm1.5

Signals 1962-01 to 2008-12. Top 100 pairs, 2.0σ trigger, 1-day skip, max hold 1 month, industry mode = different, screen = volume.

## Event-time one-month returns (cf. J&W Table 4 Panel A)

t-stat clustered by divergence day.

|                  |      ours |   J&W Table 4A |
|:-----------------|----------:|---------------:|
| N                | 124573.00 |      103386.00 |
| mean_%           |      0.89 |           0.97 |
| t_clustered      |     29.19 |          30.41 |
| pct_converge     |     29.35 |          36.20 |
| mean_if_conv_%   |      7.13 |           6.38 |
| mean_if_noconv_% |     -1.70 |          -2.09 |
| sd_%             |      6.86 |           6.57 |
| P1_%             |    -18.42 |         -17.83 |
| P10_%            |     -7.32 |          -7.04 |
| P25_%            |     -2.98 |          -2.73 |
| P50_%            |      1.32 |           1.59 |
| P75_%            |      5.38 |           5.23 |
| P90_%            |      8.62 |           8.21 |
| P99_%            |     15.67 |          15.19 |
| skew             |     -0.62 |          -0.78 |
| kurtosis         |      7.10 |           7.33 |

## Subperiods (cf. J&W Table 5 Panel A)

|           |        N |   mean_% |     t |   pct_converge |   J&W mean_% |
|:----------|---------:|---------:|------:|---------------:|-------------:|
| 1962–1977 | 44241.00 |     1.25 | 26.40 |          32.00 |         1.49 |
| 1978–1993 | 42680.00 |     1.02 | 19.36 |          29.45 |         1.09 |
| 1994–2008 | 37652.00 |     0.32 |  5.54 |          26.11 |         0.24 |

## Calendar time (cf. J&W Table 4 Panel B)

Monthly series, Newey-West (6 lags). J&W do not fully specify how the calendar-time series is built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.

|                                                                  |      N |   alpha_% |   t_alpha |   adj_R2 |   J&W alpha_% |
|:-----------------------------------------------------------------|-------:|----------:|----------:|---------:|--------------:|
| ('open_ew (avg of open trades)', 'mean')                         | 564.00 |      1.07 |     10.53 |   nan    |        nan    |
| ('open_ew (avg of open trades)', 'Model 1 (FF3)')                | 564.00 |      1.02 |     10.01 |     0.01 |          1.29 |
| ('open_ew (avg of open trades)', 'Model 2 (+UMD, STREV, LTREV)') | 564.00 |      1.04 |     10.69 |     0.15 |          1.31 |
| ('open_ew (avg of open trades)', 'Model 3 (+PS liq, 1968+)')     | 492.00 |      1.05 |      9.88 |     0.15 |          1.32 |
| ('GGR committed', 'mean')                                        | 564.00 |      0.32 |      9.33 |   nan    |        nan    |
| ('GGR committed', 'Model 1 (FF3)')                               | 564.00 |      0.30 |      8.92 |     0.01 |          1.29 |
| ('GGR committed', 'Model 2 (+UMD, STREV, LTREV)')                | 564.00 |      0.31 |      9.68 |     0.15 |          1.31 |
| ('GGR committed', 'Model 3 (+PS liq, 1968+)')                    | 492.00 |      0.31 |      8.97 |     0.15 |          1.32 |
| ('GGR employed', 'mean')                                         | 564.00 |      0.33 |      9.44 |   nan    |        nan    |
| ('GGR employed', 'Model 1 (FF3)')                                | 564.00 |      0.31 |      9.03 |     0.01 |          1.29 |
| ('GGR employed', 'Model 2 (+UMD, STREV, LTREV)')                 | 564.00 |      0.32 |      9.78 |     0.15 |          1.31 |
| ('GGR employed', 'Model 3 (+PS liq, 1968+)')                     | 492.00 |      0.32 |      9.08 |     0.15 |          1.32 |

## Diagnostics (cf. J&W Table 3)

|                                                |      ours |       J&W |
|:-----------------------------------------------|----------:|----------:|
| round-trip trades                              | 124573.00 | 103386.00 |
| avg eligible stocks per formation              |    857.61 |    nan    |
| avg NYSE/AMEX common stocks with ME            |   2129.69 |    nan    |
| avg trades per pair per 6m period              |      2.19 |    nan    |
| utilities share of pair constituents %         |     29.49 |     29.14 |
| cum. price difference at divergence (mean) %   |      7.63 |      6.68 |
| cum. price difference at divergence (median) % |      7.26 |      6.28 |
| return difference on divergence day (mean) %   |      2.87 |      2.84 |
| return difference on divergence day (median) % |      2.31 |      2.29 |
| avg trading days held                          |     17.94 |    nan    |
| % exits: converged                             |     29.35 |     36.20 |
| % exits: max hold (1 month)                    |     70.48 |    nan    |
| % exits: delisting                             |      0.18 |    nan    |
| runtime (s)                                    |     17.33 |    nan    |
