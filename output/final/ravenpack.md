# Newswire tests with RavenPack (2000–2024)

Substitute for J&W's Dow Jones News Service data (Chan 2003, 1980–2000), which we do not have. RavenPack Dow Jones edition: stories about U.S. firms with relevance ≥ 90; *articles* = full articles and news flashes from Dow Jones Newswires, WSJ and Barron's (no press releases, tables or SEC-filing notices). Stories at/after 16:00 New York time count for the next trading day. Linked to 94–96% of pair legs. One-month event-time returns, % per trade; t clustered by divergence day. Multivariate = Table 6 controls (market conditions, Table 3 characteristics, year/month/weekday and industry-pair FE).

Check: 58% of Compustat earnings dates of our pair firms have a linked article the same trading day (vs 25% of an average firm-day).

## Table 6 Panels A/B: news on the divergence day

J&W (1980–2000, N = 45,871): newswire dummy −0.36 (t −2.26) univariate, −0.13 (−0.84) multivariate; constant 0.80.

|                                                          |        N |   share with news % |   univ |     t |   constant |   multiv |    t  |
|:---------------------------------------------------------|---------:|--------------------:|-------:|------:|-----------:|---------:|------:|
| ('2000–2008', 'newswire article')                        | 16822.00 |               47.91 |  -0.05 | -0.36 |       0.45 |    -0.27 | -1.65 |
| ('2000–2008', 'any story incl. press releases')          | 16822.00 |               57.31 |  -0.25 | -1.63 |       0.57 |    -0.32 | -1.94 |
| ('2000–2008', 'newswire, no earnings/dividend that day') | 15297.00 |               45.24 |   0.01 |  0.03 |       0.49 |    -0.16 | -0.94 |
| ('2000–2008', 'earnings (for comparison)')               | 16822.00 |                6.69 |  -0.88 | -3.17 |       0.48 |    -0.90 | -3.15 |
| ('2009–2024', 'newswire article')                        | 26563.00 |               53.96 |  -0.11 | -1.04 |       0.30 |    -0.19 | -1.71 |
| ('2009–2024', 'any story incl. press releases')          | 26563.00 |               78.07 |  -0.23 | -2.02 |       0.42 |    -0.08 | -0.69 |
| ('2009–2024', 'newswire, no earnings/dividend that day') | 23074.00 |               49.59 |  -0.07 | -0.58 |       0.29 |    -0.21 | -1.77 |
| ('2009–2024', 'earnings (for comparison)')               | 26563.00 |               10.45 |  -0.14 | -0.77 |       0.26 |    -0.04 | -0.20 |
| ('2000–2024', 'newswire article')                        | 43385.00 |               51.61 |  -0.10 | -1.12 |       0.36 |    -0.21 | -2.27 |
| ('2000–2024', 'any story incl. press releases')          | 43385.00 |               70.02 |  -0.27 | -2.87 |       0.50 |    -0.20 | -2.08 |
| ('2000–2024', 'newswire, no earnings/dividend that day') | 38371.00 |               47.85 |  -0.05 | -0.50 |       0.37 |    -0.19 | -1.97 |
| ('2000–2024', 'earnings (for comparison)')               | 43385.00 |                8.99 |  -0.38 | -2.46 |       0.35 |    -0.32 | -1.94 |

## Table 6 Panel C: common (macro only) vs firm-specific news

J&W (1964–2008, N = 19,207): 0.65 (4.61) univariate, 0.45 (2.81) multivariate.

|                                                             |        N |   univ |     t |   multiv |    t  |
|:------------------------------------------------------------|---------:|-------:|------:|---------:|------:|
| ('2000–2008', 'firm news = earnings or dividend')           |  3978.00 |   0.68 |  1.89 |     0.91 |  2.06 |
| ('2000–2008', 'firm news = earnings, dividend or newswire') |  8500.00 |  -0.19 | -0.64 |     0.05 |  0.16 |
| ('2009–2024', 'firm news = earnings or dividend')           |  7156.00 |   0.13 |  0.60 |    -0.13 | -0.46 |
| ('2009–2024', 'firm news = earnings, dividend or newswire') | 14716.00 |   0.24 |  1.18 |     0.21 |  1.01 |
| ('2000–2024', 'firm news = earnings or dividend')           | 11134.00 |   0.29 |  1.54 |     0.23 |  0.99 |
| ('2000–2024', 'firm news = earnings, dividend or newswire') | 23216.00 |   0.07 |  0.40 |     0.09 |  0.51 |

## Table 5 Panel B: newswire coverage

Articles over the 12 formation months (trades from 2001-01, so the window is inside RavenPack); J&W fn. 6 procedure. J&W (1991–2008): few articles 0.73% (t 5.32), many articles 0.06% (0.23), difference 0.67 (2.36).

| sample    |       N |   low coverage % |   N low |   high coverage % |   N high |   diff % |   t diff |
|:----------|--------:|-----------------:|--------:|------------------:|---------:|---------:|---------:|
| 2000–2008 | 1048.00 |             0.39 |  526.00 |             -0.00 |   522.00 |     0.39 |     0.78 |
| 2009–2024 | 2360.00 |             0.69 | 1261.00 |              0.08 |  1099.00 |     0.61 |     2.07 |
| 2000–2024 | 3418.00 |             0.60 | 1789.00 |              0.01 |  1629.00 |     0.59 |     2.29 |
