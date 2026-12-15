# Table 8: time-varying limits to arbitrage on the divergence day

Trades `output/baseline`; % per trade; t clustered by divergence day. Multivariate: market conditions, Table 3 characteristics, year/month/weekday and industry-pair FE. LIBOR = 3m Eurodollar deposit rate (FRED DED3). Hasbrouck = annual mean of his Gibbs effective-cost estimates. Bid-ask = daily mean two-day Corwin-Schultz spread, NYSE/AMEX/Nasdaq common stocks, lagged ME > NYSE 10th percentile, lagged price >= $5.

## Panel A: standardised levels

| proxy                     | sample    |     N |   univ |     t |   multiv |     t  |   adj R2 |   J&W N |   J&W univ |   J&W t |   J&W multiv |   J&W t  |
|:--------------------------|:----------|------:|-------:|------:|---------:|-------:|---------:|--------:|-----------:|--------:|-------------:|---------:|
| VIX                       | 1990-2008 | 35464 |   0.31 |  4.06 |     0.48 |   3.28 |     0.03 |   39537 |       0.24 |    3.49 |         0.36 |     3.44 |
| Bid-ask spread            | 1962-2008 | 91809 |  -0.09 | -2.07 |     0.18 |   2.42 |     0.03 |  103386 |       0.30 |    4.51 |         0.66 |     4.51 |
| Moody's spread            | 1986-2008 | 43191 |   0.30 |  4.59 |     0.25 |   1.95 |     0.03 |   48333 |       0.31 |    4.88 |         0.28 |     2.39 |
| Libor                     | 1986-2008 | 43214 |   0.10 |  2.00 |     0.06 |   0.27 |     0.03 |   48333 |       0.08 |    1.72 |         0.23 |     1.15 |
| TED spread                | 1986-2008 | 42368 |   0.29 |  4.45 |     0.29 |   2.24 |     0.03 |   48333 |       0.27 |    4.13 |         0.47 |     4.55 |
| Hu-Pan-Wang               | 1987-2008 | 40788 |   0.29 |  4.68 |     0.06 |   0.50 |     0.03 |   43048 |       0.22 |    3.32 |        -0.00 |    -0.02 |
| Hasbrouck                 | 1962-2005 | 85755 |  -0.18 | -4.93 |   nan    | nan    |     0.03 |   96680 |       0.33 |    5.86 |         0.22 |     4.29 |
| First principal component | 1990-2005 | 28526 |   0.14 |  2.17 |     0.49 |   2.10 |     0.03 |   32405 |       0.24 |    3.95 |         0.41 |     3.63 |

PC1 loadings: {'vix': 0.17, 'cs_mkt': 0.26, 'baa_aaa': -0.09, 'libor': 0.54, 'ted': 0.51, 'hpw_noise': 0.39, 'hasbrouck': 0.44}; share of variance 36%. Hasbrouck multivariate: the annual proxy is collinear with the year dummies, so it is not identified.

## Panel B: yearly quintile dummies (top = 1, bottom = 0)

| proxy             | sample    | N                 |   univ |      t |   multiv |     t  |   adj R2 |   J&W N |   J&W univ |   J&W t |   J&W multiv |   J&W t  |
|:------------------|:----------|:------------------|-------:|-------:|---------:|-------:|---------:|--------:|-----------:|--------:|-------------:|---------:|
| VIX               | 1990-2008 | 14645             |   1.01 |   5.58 |     0.86 |   4.52 |     0.06 |   16507 |       0.75 |    4.71 |         0.60 |     3.50 |
| Bid-ask spread    | 1962-2008 | 37888             |   0.36 |   3.05 |     0.20 |   1.76 |     0.04 |   43048 |       0.45 |    4.37 |         0.36 |     3.60 |
| Moody's spread    | 1986-2008 | 17598             |   0.41 |   2.42 |     0.25 |   1.49 |     0.05 |   20093 |       0.51 |    3.45 |         0.51 |     3.37 |
| Libor             | 1986-2008 | 16736             |   0.25 |   1.42 |     0.15 |   0.86 |     0.05 |   20716 |       0.13 |    0.87 |         0.23 |     1.57 |
| TED spread        | 1986-2008 | 16945             |   0.71 |   4.07 |     0.50 |   2.43 |     0.05 |   19423 |       0.63 |    4.23 |         0.43 |     2.52 |
| Hu-Pan-Wang       | 1987-2008 | 16298             |   0.07 |   0.38 |    -0.28 |  -1.59 |     0.05 |   18130 |       0.20 |    1.29 |         0.02 |     0.11 |
| Hasbrouck         | 1962-2005 | n/a (annual data) | nan    | nan    |   nan    | nan    |   nan    |   39945 |       0.62 |    5.88 |         0.45 |     4.23 |
| Aggregate measure | 1962-2008 | 37287             |   0.81 |   6.73 |     0.59 |   5.31 |     0.05 |   80905 |       0.68 |    7.89 |         0.52 |     6.16 |
