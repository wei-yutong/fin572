# Portfolio performance of the pairs strategies

Monthly calendar-time returns (average daily P&L per dollar of initial capital across open trades, compounded; cash earns 0). Ann. mean = 12 × monthly mean; Ann. compound = geometric; Sharpe = annualised mean / annualised volatility (strategy returns are excess returns); drawdown on the compounded series. Net = half the closing quoted spread at entry and exit on both legs, charged on the exit day. VIX filter: only trades whose divergence day has VIX ≥ 25.

Rebuild check (2009-07..2024-06, all OOS trades vs engine open_ew): correlation 1.0000, max abs monthly gap 0.000 pp.

FF3 alpha 1962–2008 (NW 6 lags): initial-capital convention 1.09% a month (t 9.14); engine value convention 1.20% (t 9.93). Share of days the VIX-filtered strategy has an open trade, 2009–2024: 35%.

|                                                                                        |   Months |   Ann. mean % |   Ann. compound % |   Ann. vol. % |   Sharpe |   Max drawdown % |   Worst month % |   % months > 0 |
|:---------------------------------------------------------------------------------------|---------:|--------------:|------------------:|--------------:|---------:|-----------------:|----------------:|---------------:|
| ('A. U.S. equity pairs, top 100, invested capital', '1962–2008 (J&W sample)')          |   564.00 |         13.77 |             14.41 |          6.84 |     2.01 |            -9.61 |           -7.07 |          72.87 |
| ('A. U.S. equity pairs, top 100, invested capital', '1962–1977')                       |   192.00 |         21.23 |             23.12 |          7.28 |     2.92 |            -6.51 |           -4.29 |          81.25 |
| ('A. U.S. equity pairs, top 100, invested capital', '1978–1993')                       |   192.00 |         15.74 |             16.70 |          6.28 |     2.51 |            -7.07 |           -7.07 |          80.21 |
| ('A. U.S. equity pairs, top 100, invested capital', '1994–2008')                       |   180.00 |          3.70 |              3.59 |          5.89 |     0.63 |            -9.61 |           -5.26 |          56.11 |
| ('A. U.S. equity pairs, top 100, invested capital', '1994–2008, net of costs')         |   180.00 |         -5.66 |             -5.69 |          6.06 |    -0.93 |           -60.69 |           -7.11 |          35.00 |
| ('A. U.S. equity pairs, top 100, invested capital', '2009–2024 (out of sample)')       |   186.00 |          2.58 |              2.47 |          5.27 |     0.49 |            -9.83 |           -4.24 |          54.84 |
| ('A. U.S. equity pairs, top 100, invested capital', '2009–2024, net of costs')         |   186.00 |          2.13 |              2.01 |          5.24 |     0.41 |           -10.88 |           -4.27 |          53.76 |
| ('A. U.S. equity pairs, top 100, invested capital', '2009–2024, VIX ≥ 25 filter')      |   186.00 |          3.40 |              3.33 |          5.07 |     0.67 |            -9.09 |           -4.37 |          29.57 |
| ('A. U.S. equity pairs, top 100, invested capital', '2009–2024, VIX ≥ 25 filter, net') |   186.00 |          3.14 |              3.06 |          5.03 |     0.63 |            -9.33 |           -4.39 |          29.57 |
| ('B. Committed capital and variants, U.S. equity', 'Committed capital, 1962–2008')     |   564.00 |          3.23 |              3.26 |          1.64 |     1.97 |            -2.67 |           -1.46 |          73.76 |
| ('B. Committed capital and variants, U.S. equity', 'Committed capital, 2009–2024')     |   186.00 |          0.66 |              0.66 |          1.32 |     0.50 |            -2.67 |           -1.10 |          54.84 |
| ('B. Committed capital and variants, U.S. equity', 'Excluding utilities, 1962–2008')   |   564.00 |         14.06 |             14.78 |          6.25 |     2.25 |            -8.62 |           -4.85 |          75.18 |
| ('B. Committed capital and variants, U.S. equity', 'Same-industry pairs, 1962–2008')   |   564.00 |         20.16 |             21.86 |          6.83 |     2.95 |           -13.31 |           -9.32 |          82.80 |
| ('C. Commodity futures pairs', 'Distance top 10, 1980–2024')                           |   534.00 |         -6.74 |             -7.87 |         16.77 |    -0.40 |           -97.37 |          -23.53 |          46.25 |
| ('C. Commodity futures pairs', 'Distance top 10, 2009–2024')                           |   186.00 |         -0.33 |             -1.39 |         14.56 |    -0.02 |           -48.27 |          -13.59 |          51.08 |
| ('C. Commodity futures pairs', 'Fundamental spreads, 1980–2024')                       |   534.00 |         -2.94 |             -4.08 |         15.58 |    -0.19 |           -90.84 |          -17.39 |          46.07 |
| ('D. Benchmark', 'U.S. market excess return, 1962–2008')                               |   564.00 |          4.43 |              3.26 |         15.50 |     0.29 |           -55.71 |          -23.19 |          57.09 |
| ('D. Benchmark', 'U.S. market excess return, 2009–2024')                               |   186.00 |         13.95 |             13.48 |         15.75 |     0.89 |           -25.28 |          -13.37 |          67.74 |
