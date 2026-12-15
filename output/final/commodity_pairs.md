# Commodity pairs: chosen by the distance method vs. chosen for an economic link

Distance top 10 per formation, 1980–2024 (`output/final/cmdty_dist10`); linked spreads = the 11 fixed pairs of `FUNDAMENTAL` (`output/final/cmdty_fundamental`). Same trading rules. % per trade, t clustered by divergence day. corr = correlation of daily excess returns over the 12-month formation period. Long leg = contract that fell before the trade (bought), short leg = contract that rose (sold); trade return = long leg − short leg. Against 12m mom. = the long leg had the lower trailing 250-day return on the divergence day.

## A. Pairs most often selected by the distance method (538 formations, 232 distinct pairs)

|                                               | sectors      | economic link             |   formations |   % of formations |   trades |   mean % |     t |   % conv |   corr |
|:----------------------------------------------|:-------------|:--------------------------|-------------:|------------------:|---------:|---------:|------:|---------:|-------:|
| Cocoa (ICE London) – Cocoa (ICE US)           | softs        | NY–London cocoa           |          251 |             46.65 |      229 |    -0.42 | -1.18 |    17.90 |   0.72 |
| Gold (TOCOM) – Platinum (TOCOM)               | metals       | Gold–platinum             |          175 |             32.53 |      135 |     0.08 |  0.18 |     8.89 |   0.71 |
| Gold (TOCOM) – Silver (TOCOM)                 | metals       | Gold–silver               |          171 |             31.78 |      140 |    -0.89 | -1.29 |     7.14 |   0.71 |
| Gasoil (ICE) – Heating oil (ICE)              | energy       |                           |          170 |             31.60 |      230 |     0.30 |  1.23 |    53.48 |   0.74 |
| Corn (CBOT, to 2018) – Wheat (CBOT, to 2017)  | grains       | Corn–wheat (CBOT)         |          154 |             28.62 |      146 |    -1.04 | -1.72 |     9.59 |   0.58 |
| Platinum (TOCOM) – Silver (TOCOM)             | metals       |                           |          152 |             28.25 |      142 |    -0.12 | -0.18 |    11.27 |   0.63 |
| Brent crude (ICE) – Heating oil (ICE)         | energy       | Heating oil–Brent (crack) |          128 |             23.79 |      102 |    -0.57 | -1.35 |    14.71 |   0.93 |
| Brent crude (ICE) – Gasoil (ICE)              | energy       | Gasoil–Brent (crack)      |          127 |             23.61 |      120 |     1.05 |  2.37 |    24.17 |   0.67 |
| Brent crude (ICE) – WTI crude (ICE)           | energy       | WTI–Brent                 |          115 |             21.38 |       88 |    -1.67 | -2.81 |     6.82 |   0.96 |
| Aluminium (LME) – Copper (LME)                | metals       | Copper–aluminium          |          101 |             18.77 |       94 |     0.86 |  1.39 |    11.70 |   0.64 |
| Sugar #11 (ICE US) – White sugar (ICE London) | softs        | Raw–white sugar           |           89 |             16.54 |       71 |    -0.91 | -1.37 |     2.82 |   0.82 |
| Aluminium (LME) – Zinc (LME)                  | metals       |                           |           84 |             15.61 |       80 |     0.77 |  1.08 |    12.50 |   0.59 |
| Cotton #2 (ICE US) – Wheat (CBOT, to 2017)    | grains/softs |                           |           84 |             15.61 |       82 |    -0.04 | -0.03 |    15.85 |   0.18 |
| Copper (LME) – Zinc (LME)                     | metals       |                           |           77 |             14.31 |       88 |     0.93 |  1.82 |    17.05 |   0.63 |
| Corn (CBOT, to 2018) – Cotton #2 (ICE US)     | grains/softs |                           |           75 |             13.94 |       64 |     0.58 |  0.78 |    15.62 |   0.19 |
| All other pairs (217)                         |              |                           |         3364 |            nan    |     3585 |    -0.80 | -3.74 |    12.50 |   0.15 |

## B. Distance-selected vs. economically linked pairs

|                                         |   pairs selected |   trades |   mean % |     t |   % conv |   corr |   spread sigma % |   same sector % |   long leg % |   short leg % |   against 12m mom. % |
|:----------------------------------------|-----------------:|---------:|---------:|------:|---------:|-------:|-----------------:|----------------:|-------------:|--------------:|---------------------:|
| Distance top 10, all                    |          5317.00 |  5396.00 |    -0.57 | -3.68 |    14.36 |   0.34 |             5.49 |           59.66 |         0.20 |          0.76 |                85.32 |
| Distance top 10, no economic link       |          3886.00 |  4141.00 |    -0.65 | -3.39 |    14.85 |   0.21 |             6.05 |           47.43 |         0.23 |          0.87 |                85.44 |
| Distance top 10, economically linked    |          1431.00 |  1255.00 |    -0.30 | -1.67 |    12.75 |   0.71 |             3.96 |          100.00 |         0.10 |          0.40 |                84.94 |
| Economically linked spreads (fixed set) |          3767.00 |  2361.00 |     0.01 |  0.04 |    10.42 |   0.67 |             7.04 |          100.00 |         0.21 |          0.20 |                84.58 |

## C. Distance trades by formation-period correlation tercile

|                    | corr range   |   trades |   mean % |     t |   % conv |   economically linked % |
|:-------------------|:-------------|---------:|---------:|------:|---------:|------------------------:|
| low correlation    | -0.17–0.08   |     1799 |    -0.98 | -3.43 |    12.62 |                    2.06 |
| middle correlation | 0.08–0.52    |     1798 |    -0.63 | -2.38 |    12.74 |                    8.79 |
| high correlation   | 0.52–0.99    |     1799 |    -0.09 | -0.48 |    17.73 |                   58.92 |
