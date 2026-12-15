# Table 6: firm-specific vs common news on the divergence day

Trades `output/baseline`, 1962-2008; % per trade; t clustered by divergence day. Multivariate: market conditions, Table 3 firm/pair characteristics, year/month/weekday and industry-pair FE. Newswire (Chan 2003 DJNS) not available, so firm-specific news in Panels C-D = earnings or dividends only. PPI dates start 1978 (ALFRED).

## Panels A and B

| news     | N     |   share with news % |   univ |      t |   constant |   multiv |     t  |   adj R2 |   J&W N |   J&W univ |   J&W t |   J&W const |   J&W multiv |   J&W t  |
|:---------|:------|--------------------:|-------:|-------:|-----------:|---------:|-------:|---------:|--------:|-----------:|--------:|------------:|-------------:|---------:|
| earnings | 72952 |                4.29 |  -0.83 |  -5.29 |       0.96 |    -0.60 |  -3.79 |     0.03 |   80701 |      -0.80 |   -5.20 |        0.88 |        -0.53 |    -3.36 |
| dividend | 91809 |                3.46 |  -0.39 |  -2.40 |       1.04 |    -0.33 |  -2.11 |     0.03 |  103386 |      -0.26 |   -1.80 |        0.98 |        -0.22 |    -1.52 |
| newswire | n/a   |              nan    | nan    | nan    |     nan    |   nan    | nan    |   nan    |   45871 |      -0.36 |   -2.26 |      nan    |        -0.13 |    -0.84 |
| macro    | 88162 |               16.00 |  -0.13 |  -1.29 |       1.05 |    -0.05 |  -0.53 |     0.03 |   99955 |       0.09 |    0.86 |        0.97 |         0.19 |     1.79 |

## Panel C

|                              |        N |   univ |    t |   multiv |   t  |    J&W N |   J&W univ |   J&W t |   J&W multiv |   J&W t  |
|:-----------------------------|---------:|-------:|-----:|---------:|-----:|---------:|-----------:|--------:|-------------:|---------:|
| common vs firm-specific news | 18278.00 |   0.54 | 3.41 |     0.53 | 3.01 | 19207.00 |       0.65 |    4.61 |         0.45 |     2.81 |

## Panel D (median splits within the Panel C sample)

| split                |       N |   univ |    t |   multiv |    t  |   J&W univ |   J&W t |   J&W multiv |   J&W t  |
|:---------------------|--------:|-------:|-----:|---------:|------:|-----------:|--------:|-------------:|---------:|
| Low common_analysts  | 4049.00 |   0.73 | 2.23 |     1.65 |  4.17 |       0.61 |    2.21 |         0.63 |     1.86 |
| High common_analysts | 3578.00 |   0.28 | 0.83 |    -0.10 | -0.26 |       0.23 |    1.09 |        -0.15 |    -0.61 |
| High avg_idio        | 9139.00 |   0.23 | 1.00 |     0.48 |  1.79 |       0.72 |    3.25 |         0.65 |     2.46 |
| Low avg_idio         | 9139.00 |   0.82 | 4.20 |     0.58 |  2.70 |       0.55 |    3.36 |         0.32 |     1.72 |
| High avg_disp        | 3536.00 |   0.21 | 0.62 |     0.76 |  1.81 |       0.72 |    2.87 |         0.69 |     2.41 |
| Low avg_disp         | 3537.00 |   0.74 | 2.27 |     0.77 |  1.95 |       0.57 |    2.73 |         0.35 |     1.40 |
