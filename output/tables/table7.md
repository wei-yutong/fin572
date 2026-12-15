# Table 7: limited attention on the divergence day

Trades `output/baseline`, signals 1962-2008. % per trade; t clustered by divergence day. Multivariate: market return and its square, market turnover, SMB/HML/UMD/STREV on the divergence day; Table 3 firm and pair characteristics; year, month, weekday and FF49 industry-pair FE (the Friday regression drops the day-of-week dummies, which are collinear with it). Google proxy not built.

## Panel A

| dummy                      |        N |     J&W N |   univ |     t |   J&W univ |   J&W t |   multiv |    t  |   J&W multiv |   J&W t  |   adj R2 |
|:---------------------------|---------:|----------:|-------:|------:|-----------:|--------:|---------:|------:|-------------:|---------:|---------:|
| Fridays                    | 91809.00 | 103386.00 |  -0.03 | -0.30 |       0.02 |    0.21 |    -0.02 | -0.23 |         0.03 |     0.30 |     0.03 |
| No. pairs opening          | 39205.00 |  53274.00 |   0.33 |  2.64 |       0.38 |    3.83 |     0.10 |  0.76 |         0.11 |     1.04 |     0.05 |
| NBER recessions            | 91809.00 | 103386.00 |   1.13 | 10.97 |       0.90 |    8.99 |     0.98 |  4.62 |         0.59 |     3.32 |     0.03 |
| 3Y market return < 0       | 91809.00 | 103386.00 |   0.63 |  5.04 |       0.55 |    5.51 |    -0.10 | -0.48 |         0.25 |     1.49 |     0.03 |
| VIX (1990-2008)            | 14645.00 |  16507.00 |   1.01 |  5.58 |       0.75 |    4.71 |     0.86 |  4.52 |         0.60 |     3.50 |     0.06 |
| Abs. sentiment (1965-2008) | 85374.00 |  96315.00 |   0.71 |  7.48 |       0.97 |   12.05 |    -0.02 | -0.09 |         0.60 |     3.60 |     0.03 |

## Panel B: interaction D x characteristic (multivariate)

|                            | High idio vola   | Low market share   |
|:---------------------------|:-----------------|:-------------------|
| Fridays                    | -0.26 (-1.17)    | -0.00 (-0.02)      |
| J&W Fridays                | -0.21            | -0.12              |
| No. pairs opening          | 0.29 (0.79)      | -0.37 (-1.09)      |
| J&W No. pairs opening      | 0.09             | 0.96               |
| NBER recessions            | 0.28 (0.97)      | 0.59 (2.20)        |
| J&W NBER recessions        | 0.68             | 0.67               |
| 3Y market return < 0       | 0.06 (0.18)      | 0.48 (1.51)        |
| J&W 3Y market return < 0   | 0.45             | 0.02               |
| VIX (1990-2008)            | -0.57 (-1.15)    | 0.33 (0.75)        |
| J&W VIX                    | -0.11            | -0.1               |
| Abs. sentiment (1965-2008) | -0.19 (-0.75)    | 0.50 (2.08)        |
| J&W Abs. sentiment         | 0.04             | 0.57               |

## Panel C: pre-holiday divergence (baseline convergence on other days: 30.4%)

| holiday               |   years |   mean % years |    p |   median % years |   p  |   excess P(conv) pp |     t |   J&W mean % |   J&W median % |   J&W excess |   J&W t |
|:----------------------|--------:|---------------:|-----:|-----------------:|-----:|--------------------:|------:|-------------:|---------------:|-------------:|--------:|
| New Year's Day        |   46.00 |          63.04 | 0.10 |            63.04 | 0.10 |               18.89 |  4.45 |        72.00 |          70.00 |        15.77 |    3.67 |
| Washington's Birthday |   47.00 |          63.83 | 0.08 |            57.45 | 0.38 |                1.69 |  0.54 |        61.00 |          46.00 |        -0.48 |   -0.14 |
| Memorial Day          |   45.00 |          40.00 | 0.23 |            44.44 | 0.55 |                2.98 |  0.73 |        47.00 |          45.00 |         3.87 |    0.94 |
| Independence Day      |   47.00 |          51.06 | 1.00 |            40.43 | 0.24 |               -1.04 | -0.30 |        51.00 |          53.00 |         5.61 |    1.35 |
| Labor Day             |   47.00 |          42.55 | 0.38 |            38.30 | 0.14 |                1.28 |  0.28 |        60.00 |          60.00 |         3.87 |    1.14 |
| Thanksgiving          |   45.00 |          48.89 | 1.00 |            42.22 | 0.37 |               -4.74 | -1.41 |        61.00 |          55.00 |         0.42 |    0.10 |
| Christmas Day         |   46.00 |          65.22 | 0.05 |            50.00 | 1.00 |                4.81 |  1.30 |        70.00 |          63.00 |         7.39 |    1.68 |
