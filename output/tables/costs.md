# Transaction costs: in sample 1994-2008 vs out of sample 2009-2024

One-month event-time returns per trade (%). Cost = half-spread at entry + half-spread at exit, both legs. Quoted = CRSP closing quoted spread; half-quoted approximates effective spreads; CS = formation-period Corwin-Schultz (overstates spreads for large caps after decimalisation). t clustered by divergence day. Trades without a quote within 7 days of entry/exit are dropped (5.6% in 1994-2008, none after 2009). Before decimalisation (2001) quotes were in eighths/sixteenths and NYSE effective spreads were well below quoted.

| period                               |        N |   gross % |   t gross |   quoted cost % |   CS cost % |   net quoted % |   t net quoted |   net half-quoted % |   t net half-quoted |   net CS % |   t net CS |
|:-------------------------------------|---------:|----------:|----------:|----------------:|------------:|---------------:|---------------:|--------------------:|--------------------:|-----------:|-----------:|
| 1994-2008 (in sample)                | 26821.00 |      0.32 |      4.77 |            1.49 |        0.97 |          -1.17 |         -16.13 |               -0.42 |               -6.16 |      -0.65 |      -9.72 |
| 2009-2024 (out of sample)            | 26563.00 |      0.24 |      3.64 |            0.07 |        1.02 |           0.17 |           2.60 |                0.21 |                3.12 |      -0.78 |     -11.79 |
| COVID crash (2020-02-20..2020-04-30) |   740.00 |      3.15 |      3.29 |            0.09 |        0.90 |           3.07 |           3.21 |                3.11 |                3.25 |       2.26 |       2.36 |
| 2020 rest of year                    |  1220.00 |      0.62 |      2.01 |            0.08 |        1.37 |           0.54 |           1.76 |                0.58 |                1.89 |      -0.75 |      -2.40 |
| 2022 rate-hike bear market           |  1851.00 |     -0.32 |     -1.15 |            0.07 |        1.09 |          -0.38 |          -1.41 |               -0.35 |               -1.28 |      -1.41 |      -5.17 |

## Out of sample by signal year

|   period |       N |   gross % |   quoted cost % |   net quoted % |   net half-quoted % |   t net half-quoted |
|---------:|--------:|----------:|----------------:|---------------:|--------------------:|--------------------:|
|     2009 | 1909.00 |      1.21 |            0.18 |           1.04 |                1.12 |                4.60 |
|     2010 | 1422.00 |      0.07 |            0.08 |          -0.01 |                0.03 |                0.15 |
|     2011 | 1659.00 |      0.45 |            0.07 |           0.38 |                0.42 |                2.13 |
|     2012 | 1570.00 |      0.18 |            0.06 |           0.12 |                0.15 |                0.81 |
|     2013 | 1722.00 |      0.50 |            0.05 |           0.45 |                0.47 |                2.84 |
|     2014 | 1702.00 |      0.01 |            0.06 |          -0.04 |               -0.02 |               -0.07 |
|     2015 | 1697.00 |     -0.02 |            0.06 |          -0.08 |               -0.05 |               -0.26 |
|     2016 | 1878.00 |      0.24 |            0.05 |           0.19 |                0.21 |                0.93 |
|     2017 | 1531.00 |     -0.64 |            0.04 |          -0.68 |               -0.66 |               -2.79 |
|     2018 | 1793.00 |      0.03 |            0.05 |          -0.02 |                0.01 |                0.04 |
|     2019 | 1593.00 |      0.25 |            0.05 |           0.19 |                0.22 |                0.99 |
|     2020 | 2242.00 |      1.31 |            0.08 |           1.23 |                1.27 |                3.15 |
|     2021 | 1555.00 |      0.30 |            0.07 |           0.23 |                0.27 |                1.33 |
|     2022 | 1851.00 |     -0.32 |            0.07 |          -0.38 |               -0.35 |               -1.28 |
|     2023 | 1649.00 |     -0.11 |            0.07 |          -0.17 |               -0.14 |               -0.50 |
|     2024 |  790.00 |     -0.60 |            0.06 |          -0.66 |               -0.63 |               -1.85 |
