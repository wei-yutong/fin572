# Commodity pairs: formal tests and longer holding periods

## A. Differences in convergence (pp) and mean return (pp per trade)

OLS of the outcome on a group dummy; t clustered by divergence day. flag = 1 is the first group named.

|                                                             |   N (flag=1) |   N (flag=0) |   converge: flag=1 |   converge: flag=0 |   converge: diff |   converge: t |   return: flag=1 |   return: flag=0 |   return: diff |   return: t |
|:------------------------------------------------------------|-------------:|-------------:|-------------------:|-------------------:|-----------------:|--------------:|-----------------:|-----------------:|---------------:|------------:|
| Linked spreads (fixed set) vs. distance top 10, same period |      2361.00 |      5383.00 |              10.42 |              14.40 |            -3.98 |         -5.21 |             0.01 |            -0.54 |           0.54 |        2.82 |
| Distance top 10: linked vs. unlinked pairs                  |      1255.00 |      4141.00 |              12.75 |              14.85 |            -2.10 |         -1.64 |            -0.30 |            -0.65 |           0.35 |        1.37 |

## B. Same rules with a longer maximum holding period

Exit at the first crossing or after the maximum holding period; returns over the whole holding period (%), before costs; t clustered by divergence day.

|                             |   trades |   % converge |   mean % |     t |   days held |
|:----------------------------|---------:|-------------:|---------:|------:|------------:|
| Distance top 10, hold ≤ 1 m |  5396.00 |        14.36 |    -0.57 | -3.68 |       20.25 |
| Linked spreads, hold ≤ 1 m  |  2361.00 |        10.42 |     0.01 |  0.04 |       20.65 |
| Distance top 10, hold ≤ 3 m |  5220.00 |        33.47 |    -1.32 | -5.47 |       52.73 |
| Linked spreads, hold ≤ 3 m  |  2316.00 |        25.13 |    -0.91 | -3.28 |       56.11 |
| Distance top 10, hold ≤ 6 m |  5180.00 |        47.20 |    -2.29 | -7.00 |       90.90 |
| Linked spreads, hold ≤ 6 m  |  2303.00 |        39.99 |    -0.99 | -2.67 |       99.12 |
