# Filtered ANN Lab — Benchmark Report

Measured on **N=50000**, **D=128**, **Q=50** clustered unit-normalized vectors. HNSW `M=16`, `efConstruction=64`, `efSearch=64`.

All graph methods share the **same HNSW graph and L2 kernel**. Ground truth is `ExactSIMD` over the predicate match set. Workloads cover equality, numeric range, and compound predicates.

## RAM overhead

| Structure | Bytes | Ratio vs plain HNSW graph |
|---|---:|---:|
| Plain HNSW graph | 34000000 | 1.000 |
| AdaptiveBridgeHNSW (predicate index, no overlay) | 36018528 | 1.059 |
| AdaptiveBridgeHNSW+Bridges | 37418912 | 1.101 |

## Selectivity × correlation × predicate type

## Predicate type: `equality`

### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.012 | 0.015 | 29.7 |
| 0.05% | `PostFilterHNSW` | 0.006 | 0.274 | 0.452 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.870 | 63.112 | 71.432 | 43956.4 |
| 0.05% | `ACORN1` | 0.002 | 0.041 | 0.053 | 81.5 |
| 0.05% | `AdaptiveBridgeHNSW` | 1.000 | 0.033 | 0.056 | 29.7 |
| 0.05% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.031 | 0.042 | 29.7 |
| 0.10% | `ExactSIMD` | 1.000 | 0.015 | 0.017 | 55.6 |
| 0.10% | `PostFilterHNSW` | 0.010 | 0.281 | 0.451 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.876 | 65.977 | 71.459 | 43956.4 |
| 0.10% | `ACORN1` | 0.012 | 0.043 | 0.071 | 81.9 |
| 0.10% | `AdaptiveBridgeHNSW` | 1.000 | 0.043 | 0.056 | 55.6 |
| 0.10% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.040 | 0.068 | 55.6 |
| 0.50% | `ExactSIMD` | 1.000 | 0.031 | 0.045 | 255.0 |
| 0.50% | `PostFilterHNSW` | 0.040 | 0.280 | 0.463 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.708 | 15.234 | 18.835 | 26146.5 |
| 0.50% | `ACORN1` | 0.268 | 0.175 | 0.204 | 136.8 |
| 0.50% | `AdaptiveBridgeHNSW` | 1.000 | 0.105 | 0.136 | 255.0 |
| 0.50% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.095 | 0.120 | 255.0 |
| 1.00% | `ExactSIMD` | 1.000 | 0.058 | 0.072 | 505.5 |
| 1.00% | `PostFilterHNSW` | 0.066 | 0.288 | 0.469 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.686 | 10.315 | 12.851 | 19972.9 |
| 1.00% | `ACORN1` | 0.370 | 0.220 | 0.269 | 228.1 |
| 1.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.199 | 0.274 | 505.5 |
| 1.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.186 | 0.247 | 505.5 |
| 5.00% | `ExactSIMD` | 1.000 | 0.382 | 0.434 | 2504.8 |
| 5.00% | `PostFilterHNSW` | 0.348 | 0.310 | 0.507 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.664 | 4.780 | 7.351 | 10341.9 |
| 5.00% | `ACORN1` | 0.554 | 0.525 | 0.589 | 768.5 |
| 5.00% | `AdaptiveBridgeHNSW` | 0.878 | 3.756 | 8.457 | 10470.7 |
| 5.00% | `AdaptiveBridgeHNSW+Bridges` | 0.886 | 3.651 | 8.944 | 10812.1 |
| 10.00% | `ExactSIMD` | 1.000 | 0.717 | 0.760 | 5004.8 |
| 10.00% | `PostFilterHNSW` | 0.514 | 0.300 | 0.475 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.706 | 3.145 | 3.923 | 7589.6 |
| 10.00% | `ACORN1` | 0.692 | 0.805 | 0.910 | 1403.8 |
| 10.00% | `AdaptiveBridgeHNSW` | 0.750 | 5.670 | 6.989 | 10785.0 |
| 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.778 | 6.002 | 7.137 | 11301.7 |
| 25.00% | `ExactSIMD` | 1.000 | 1.869 | 1.960 | 12504.6 |
| 25.00% | `PostFilterHNSW` | 0.638 | 0.309 | 0.499 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.746 | 1.649 | 2.086 | 4188.7 |
| 25.00% | `ACORN1` | 0.782 | 1.692 | 1.920 | 3137.6 |
| 25.00% | `AdaptiveBridgeHNSW` | 0.752 | 5.035 | 5.544 | 6303.5 |
| 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.766 | 5.152 | 5.922 | 6674.7 |
| 50.00% | `ExactSIMD` | 1.000 | 3.626 | 3.817 | 25004.5 |
| 50.00% | `PostFilterHNSW` | 0.718 | 0.315 | 0.500 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.756 | 0.892 | 1.195 | 2237.7 |
| 50.00% | `ACORN1` | 0.820 | 2.988 | 3.549 | 5270.5 |
| 50.00% | `AdaptiveBridgeHNSW` | 0.756 | 5.956 | 7.536 | 4289.3 |
| 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.762 | 5.997 | 7.958 | 4439.8 |

### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.011 | 0.013 | 21.2 |
| 0.05% | `PostFilterHNSW` | 0.000 | 0.268 | 0.441 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.850 | 61.388 | 68.201 | 43956.4 |
| 0.05% | `ACORN1` | 0.020 | 0.042 | 0.053 | 81.5 |
| 0.05% | `AdaptiveBridgeHNSW` | 1.000 | 0.032 | 0.043 | 21.2 |
| 0.05% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.029 | 0.045 | 21.2 |
| 0.10% | `ExactSIMD` | 1.000 | 0.021 | 0.031 | 50.6 |
| 0.10% | `PostFilterHNSW` | 0.006 | 0.293 | 0.523 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.842 | 74.316 | 89.656 | 43956.4 |
| 0.10% | `ACORN1` | 0.030 | 0.067 | 0.147 | 82.2 |
| 0.10% | `AdaptiveBridgeHNSW` | 1.000 | 0.065 | 0.131 | 50.6 |
| 0.10% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.059 | 0.112 | 50.6 |
| 0.50% | `ExactSIMD` | 1.000 | 0.032 | 0.034 | 257.6 |
| 0.50% | `PostFilterHNSW` | 0.050 | 0.293 | 0.484 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.712 | 16.881 | 21.726 | 24893.8 |
| 0.50% | `ACORN1` | 0.302 | 0.196 | 0.251 | 152.5 |
| 0.50% | `AdaptiveBridgeHNSW` | 1.000 | 0.108 | 0.131 | 257.6 |
| 0.50% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.101 | 0.117 | 257.6 |
| 1.00% | `ExactSIMD` | 1.000 | 0.051 | 0.064 | 508.7 |
| 1.00% | `PostFilterHNSW` | 0.096 | 0.328 | 0.484 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.630 | 9.748 | 13.102 | 18630.6 |
| 1.00% | `ACORN1` | 0.394 | 0.227 | 0.274 | 231.4 |
| 1.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.193 | 0.226 | 508.7 |
| 1.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.179 | 0.251 | 508.7 |
| 5.00% | `ExactSIMD` | 1.000 | 0.379 | 0.454 | 2509.3 |
| 5.00% | `PostFilterHNSW` | 0.384 | 0.342 | 0.588 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.680 | 4.279 | 6.244 | 9405.3 |
| 5.00% | `ACORN1` | 0.586 | 0.549 | 0.608 | 786.6 |
| 5.00% | `AdaptiveBridgeHNSW` | 0.856 | 6.033 | 8.589 | 10015.8 |
| 5.00% | `AdaptiveBridgeHNSW+Bridges` | 0.860 | 6.429 | 8.869 | 10485.0 |
| 10.00% | `ExactSIMD` | 1.000 | 0.783 | 0.833 | 5009.1 |
| 10.00% | `PostFilterHNSW` | 0.508 | 0.367 | 0.598 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.704 | 3.191 | 4.056 | 7112.2 |
| 10.00% | `ACORN1` | 0.682 | 0.870 | 1.210 | 1438.7 |
| 10.00% | `AdaptiveBridgeHNSW` | 0.740 | 5.992 | 7.510 | 10318.9 |
| 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.746 | 6.215 | 8.052 | 10782.7 |
| 25.00% | `ExactSIMD` | 1.000 | 1.951 | 2.165 | 12509.7 |
| 25.00% | `PostFilterHNSW` | 0.640 | 0.416 | 0.687 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.724 | 1.698 | 2.209 | 3770.0 |
| 25.00% | `ACORN1` | 0.772 | 1.725 | 2.325 | 3118.4 |
| 25.00% | `AdaptiveBridgeHNSW` | 0.726 | 5.909 | 7.359 | 5685.2 |
| 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.728 | 6.591 | 7.936 | 5973.4 |
| 50.00% | `ExactSIMD` | 1.000 | 3.769 | 6.334 | 25013.0 |
| 50.00% | `PostFilterHNSW` | 0.722 | 0.376 | 0.679 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.744 | 0.994 | 1.287 | 2121.1 |
| 50.00% | `ACORN1` | 0.824 | 3.017 | 3.933 | 5153.3 |
| 50.00% | `AdaptiveBridgeHNSW` | 0.746 | 7.086 | 10.850 | 4137.2 |
| 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.750 | 7.105 | 10.185 | 4297.5 |

### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.012 | 0.014 | 23.5 |
| 0.05% | `PostFilterHNSW` | 0.000 | 0.303 | 0.520 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.876 | 70.449 | 74.721 | 43956.4 |
| 0.05% | `ACORN1` | 0.018 | 0.044 | 0.070 | 81.6 |
| 0.05% | `AdaptiveBridgeHNSW` | 1.000 | 0.037 | 0.059 | 23.5 |
| 0.05% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.033 | 0.052 | 23.5 |
| 0.10% | `ExactSIMD` | 1.000 | 0.014 | 0.016 | 49.2 |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.299 | 0.502 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.882 | 64.679 | 86.209 | 43956.4 |
| 0.10% | `ACORN1` | 0.026 | 0.043 | 0.066 | 82.1 |
| 0.10% | `AdaptiveBridgeHNSW` | 1.000 | 0.060 | 0.081 | 49.2 |
| 0.10% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.060 | 0.070 | 49.2 |
| 0.50% | `ExactSIMD` | 1.000 | 0.031 | 0.042 | 250.0 |
| 0.50% | `PostFilterHNSW` | 0.030 | 0.283 | 0.467 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.712 | 16.325 | 23.575 | 26690.0 |
| 0.50% | `ACORN1` | 0.374 | 0.187 | 0.235 | 160.0 |
| 0.50% | `AdaptiveBridgeHNSW` | 1.000 | 0.225 | 0.286 | 250.0 |
| 0.50% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.222 | 0.255 | 250.0 |
| 1.00% | `ExactSIMD` | 1.000 | 0.054 | 0.058 | 500.5 |
| 1.00% | `PostFilterHNSW` | 0.066 | 0.288 | 0.466 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.716 | 11.209 | 15.207 | 20217.8 |
| 1.00% | `ACORN1` | 0.474 | 0.238 | 0.267 | 260.6 |
| 1.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.480 | 0.758 | 500.5 |
| 1.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.472 | 0.520 | 500.5 |
| 5.00% | `ExactSIMD` | 1.000 | 0.403 | 0.438 | 2502.2 |
| 5.00% | `PostFilterHNSW` | 0.302 | 0.392 | 0.675 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.632 | 4.637 | 5.856 | 10068.5 |
| 5.00% | `ACORN1` | 0.578 | 0.563 | 0.640 | 817.3 |
| 5.00% | `AdaptiveBridgeHNSW` | 0.872 | 5.166 | 11.476 | 9685.8 |
| 5.00% | `AdaptiveBridgeHNSW+Bridges` | 0.854 | 5.296 | 12.027 | 9940.5 |
| 10.00% | `ExactSIMD` | 1.000 | 0.748 | 0.794 | 5003.9 |
| 10.00% | `PostFilterHNSW` | 0.492 | 0.460 | 0.828 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.728 | 3.810 | 5.302 | 7551.5 |
| 10.00% | `ACORN1` | 0.684 | 0.890 | 0.998 | 1439.7 |
| 10.00% | `AdaptiveBridgeHNSW` | 0.786 | 8.641 | 12.286 | 10705.8 |
| 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.798 | 8.189 | 12.783 | 11251.6 |
| 25.00% | `ExactSIMD` | 1.000 | 1.830 | 1.946 | 12509.4 |
| 25.00% | `PostFilterHNSW` | 0.604 | 0.418 | 0.720 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.728 | 1.854 | 2.366 | 4326.5 |
| 25.00% | `ACORN1` | 0.744 | 1.645 | 1.773 | 3054.4 |
| 25.00% | `AdaptiveBridgeHNSW` | 0.746 | 6.309 | 7.214 | 6646.4 |
| 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.748 | 6.514 | 7.156 | 6975.8 |
| 50.00% | `ExactSIMD` | 1.000 | 3.525 | 3.683 | 25020.5 |
| 50.00% | `PostFilterHNSW` | 0.686 | 0.338 | 0.555 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.732 | 1.029 | 1.278 | 2321.4 |
| 50.00% | `ACORN1` | 0.814 | 2.939 | 3.787 | 5159.0 |
| 50.00% | `AdaptiveBridgeHNSW` | 0.752 | 7.055 | 9.786 | 5256.7 |
| 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.766 | 10.027 | 12.925 | 5425.8 |

## Predicate type: `range`

### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.012 | 0.013 | 25.0 |
| 0.05% | `PostFilterHNSW` | 0.006 | 0.279 | 0.458 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.902 | 71.091 | 91.213 | 43956.4 |
| 0.05% | `ACORN1` | 0.014 | 0.046 | 0.060 | 81.7 |
| 0.05% | `AdaptiveBridgeHNSW` | 1.000 | 0.032 | 0.054 | 25.0 |
| 0.05% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.031 | 0.038 | 25.0 |
| 0.10% | `ExactSIMD` | 1.000 | 0.014 | 0.019 | 50.0 |
| 0.10% | `PostFilterHNSW` | 0.010 | 0.301 | 0.538 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.898 | 71.539 | 79.236 | 43956.4 |
| 0.10% | `ACORN1` | 0.024 | 0.076 | 0.114 | 82.3 |
| 0.10% | `AdaptiveBridgeHNSW` | 1.000 | 0.040 | 0.087 | 50.0 |
| 0.10% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.058 | 0.082 | 50.0 |
| 0.50% | `ExactSIMD` | 1.000 | 0.032 | 0.049 | 250.0 |
| 0.50% | `PostFilterHNSW` | 0.042 | 0.332 | 0.510 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.672 | 17.556 | 21.869 | 26515.1 |
| 0.50% | `ACORN1` | 0.244 | 0.172 | 0.234 | 144.4 |
| 0.50% | `AdaptiveBridgeHNSW` | 1.000 | 0.089 | 0.461 | 250.0 |
| 0.50% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.090 | 0.257 | 250.0 |
| 1.00% | `ExactSIMD` | 1.000 | 0.055 | 0.064 | 500.0 |
| 1.00% | `PostFilterHNSW` | 0.086 | 0.308 | 0.511 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.662 | 10.883 | 14.663 | 19886.5 |
| 1.00% | `ACORN1` | 0.364 | 0.241 | 0.298 | 224.8 |
| 1.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.152 | 0.196 | 500.0 |
| 1.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.161 | 0.243 | 500.0 |
| 5.00% | `ExactSIMD` | 1.000 | 0.419 | 0.517 | 2500.0 |
| 5.00% | `PostFilterHNSW` | 0.352 | 0.367 | 0.600 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.664 | 4.750 | 6.374 | 10055.6 |
| 5.00% | `ACORN1` | 0.536 | 0.555 | 0.617 | 775.4 |
| 5.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.928 | 1.040 | 2500.0 |
| 5.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.935 | 1.210 | 2500.0 |
| 10.00% | `ExactSIMD` | 1.000 | 0.798 | 0.830 | 5000.0 |
| 10.00% | `PostFilterHNSW` | 0.496 | 0.418 | 0.718 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.718 | 3.361 | 4.611 | 7677.6 |
| 10.00% | `ACORN1` | 0.648 | 0.865 | 0.966 | 1404.0 |
| 10.00% | `AdaptiveBridgeHNSW` | 0.782 | 5.674 | 7.755 | 10459.1 |
| 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.792 | 6.141 | 8.196 | 10967.1 |
| 25.00% | `ExactSIMD` | 1.000 | 1.951 | 2.588 | 12500.0 |
| 25.00% | `PostFilterHNSW` | 0.638 | 0.395 | 0.664 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.718 | 1.850 | 2.366 | 4190.9 |
| 25.00% | `ACORN1` | 0.756 | 1.712 | 1.911 | 3138.2 |
| 25.00% | `AdaptiveBridgeHNSW` | 0.738 | 4.025 | 4.938 | 6982.5 |
| 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.744 | 4.171 | 4.913 | 7262.9 |
| 50.00% | `ExactSIMD` | 1.000 | 3.840 | 3.949 | 25000.0 |
| 50.00% | `PostFilterHNSW` | 0.724 | 0.343 | 0.548 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.752 | 0.938 | 1.440 | 2235.0 |
| 50.00% | `ACORN1` | 0.820 | 3.494 | 4.174 | 5270.6 |
| 50.00% | `AdaptiveBridgeHNSW` | 0.752 | 4.330 | 5.408 | 3782.1 |
| 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.766 | 4.400 | 5.446 | 3955.7 |

### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.012 | 0.030 | 25.0 |
| 0.05% | `PostFilterHNSW` | 0.074 | 0.272 | 0.454 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.868 | 60.700 | 71.240 | 43956.4 |
| 0.05% | `ACORN1` | 0.030 | 0.040 | 0.053 | 81.7 |
| 0.05% | `AdaptiveBridgeHNSW` | 1.000 | 0.035 | 0.048 | 25.0 |
| 0.05% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.033 | 0.054 | 25.0 |
| 0.10% | `ExactSIMD` | 1.000 | 0.014 | 0.019 | 50.0 |
| 0.10% | `PostFilterHNSW` | 0.078 | 0.272 | 0.440 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.864 | 61.479 | 67.243 | 43956.4 |
| 0.10% | `ACORN1` | 0.042 | 0.043 | 0.075 | 82.3 |
| 0.10% | `AdaptiveBridgeHNSW` | 1.000 | 0.041 | 0.059 | 50.0 |
| 0.10% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.040 | 0.058 | 50.0 |
| 0.50% | `ExactSIMD` | 1.000 | 0.029 | 0.039 | 250.0 |
| 0.50% | `PostFilterHNSW` | 0.104 | 0.276 | 0.457 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.714 | 15.133 | 20.736 | 25941.4 |
| 0.50% | `ACORN1` | 0.312 | 0.193 | 0.254 | 155.0 |
| 0.50% | `AdaptiveBridgeHNSW` | 1.000 | 0.090 | 0.136 | 250.0 |
| 0.50% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.088 | 0.107 | 250.0 |
| 1.00% | `ExactSIMD` | 1.000 | 0.049 | 0.053 | 500.0 |
| 1.00% | `PostFilterHNSW` | 0.138 | 0.282 | 0.456 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.678 | 9.406 | 12.825 | 19137.2 |
| 1.00% | `ACORN1` | 0.400 | 0.233 | 0.278 | 232.7 |
| 1.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.156 | 0.180 | 500.0 |
| 1.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.153 | 0.178 | 500.0 |
| 5.00% | `ExactSIMD` | 1.000 | 0.398 | 0.423 | 2500.0 |
| 5.00% | `PostFilterHNSW` | 0.420 | 0.302 | 0.477 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.708 | 4.146 | 5.797 | 9992.7 |
| 5.00% | `ACORN1` | 0.622 | 0.519 | 0.623 | 790.3 |
| 5.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.886 | 0.953 | 2500.0 |
| 5.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.872 | 0.924 | 2500.0 |
| 10.00% | `ExactSIMD` | 1.000 | 0.783 | 0.836 | 5000.0 |
| 10.00% | `PostFilterHNSW` | 0.538 | 0.302 | 0.486 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.730 | 3.045 | 3.937 | 7338.6 |
| 10.00% | `ACORN1` | 0.710 | 0.836 | 1.007 | 1442.2 |
| 10.00% | `AdaptiveBridgeHNSW` | 0.776 | 4.646 | 6.187 | 9996.1 |
| 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.786 | 5.184 | 6.979 | 10519.4 |
| 25.00% | `ExactSIMD` | 1.000 | 1.823 | 1.877 | 12500.0 |
| 25.00% | `PostFilterHNSW` | 0.660 | 0.309 | 0.504 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.752 | 1.482 | 2.385 | 3898.5 |
| 25.00% | `ACORN1` | 0.800 | 1.678 | 1.809 | 3082.0 |
| 25.00% | `AdaptiveBridgeHNSW` | 0.780 | 3.722 | 4.919 | 6427.2 |
| 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.784 | 3.806 | 5.032 | 6696.2 |
| 50.00% | `ExactSIMD` | 1.000 | 3.596 | 4.323 | 25000.0 |
| 50.00% | `PostFilterHNSW` | 0.730 | 0.311 | 0.515 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.760 | 0.868 | 1.489 | 2130.9 |
| 50.00% | `ACORN1` | 0.832 | 2.673 | 3.229 | 4822.8 |
| 50.00% | `AdaptiveBridgeHNSW` | 0.780 | 4.275 | 7.099 | 6435.7 |
| 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.780 | 4.364 | 7.052 | 6580.3 |

### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.012 | 0.014 | 25.0 |
| 0.05% | `PostFilterHNSW` | 0.006 | 0.275 | 0.447 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.952 | 62.886 | 81.678 | 43956.4 |
| 0.05% | `ACORN1` | 0.006 | 0.040 | 0.071 | 81.5 |
| 0.05% | `AdaptiveBridgeHNSW` | 1.000 | 0.033 | 0.048 | 25.0 |
| 0.05% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.033 | 0.044 | 25.0 |
| 0.10% | `ExactSIMD` | 1.000 | 0.015 | 0.017 | 50.0 |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.268 | 0.450 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.948 | 62.090 | 68.375 | 43956.4 |
| 0.10% | `ACORN1` | 0.122 | 0.046 | 0.115 | 87.2 |
| 0.10% | `AdaptiveBridgeHNSW` | 1.000 | 0.039 | 0.057 | 50.0 |
| 0.10% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.039 | 0.049 | 50.0 |
| 0.50% | `ExactSIMD` | 1.000 | 0.030 | 0.037 | 250.0 |
| 0.50% | `PostFilterHNSW` | 0.030 | 0.273 | 0.444 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.702 | 15.578 | 27.623 | 26802.6 |
| 0.50% | `ACORN1` | 0.464 | 0.230 | 0.284 | 187.9 |
| 0.50% | `AdaptiveBridgeHNSW` | 1.000 | 0.086 | 0.111 | 250.0 |
| 0.50% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.085 | 0.102 | 250.0 |
| 1.00% | `ExactSIMD` | 1.000 | 0.055 | 0.068 | 500.0 |
| 1.00% | `PostFilterHNSW` | 0.052 | 0.280 | 0.447 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.630 | 10.882 | 20.217 | 21366.4 |
| 1.00% | `ACORN1` | 0.476 | 0.305 | 0.746 | 280.5 |
| 1.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.157 | 0.190 | 500.0 |
| 1.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.155 | 0.187 | 500.0 |
| 5.00% | `ExactSIMD` | 1.000 | 0.399 | 0.445 | 2500.0 |
| 5.00% | `PostFilterHNSW` | 0.208 | 0.315 | 0.519 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.646 | 4.970 | 8.575 | 11627.6 |
| 5.00% | `ACORN1` | 0.596 | 0.645 | 0.726 | 917.7 |
| 5.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.881 | 0.956 | 2500.0 |
| 5.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.878 | 1.001 | 2500.0 |
| 10.00% | `ExactSIMD` | 1.000 | 0.760 | 0.790 | 5000.0 |
| 10.00% | `PostFilterHNSW` | 0.356 | 0.358 | 0.595 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.636 | 3.487 | 6.361 | 8714.6 |
| 10.00% | `ACORN1` | 0.632 | 0.913 | 1.084 | 1558.5 |
| 10.00% | `AdaptiveBridgeHNSW` | 0.804 | 4.987 | 10.027 | 10905.2 |
| 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.808 | 5.122 | 10.088 | 11276.9 |
| 25.00% | `ExactSIMD` | 1.000 | 1.809 | 1.862 | 12500.0 |
| 25.00% | `PostFilterHNSW` | 0.496 | 0.312 | 0.501 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.690 | 1.957 | 3.158 | 5031.3 |
| 25.00% | `ACORN1` | 0.720 | 1.609 | 1.732 | 3101.6 |
| 25.00% | `AdaptiveBridgeHNSW` | 0.816 | 4.326 | 5.798 | 9897.5 |
| 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.832 | 4.421 | 6.258 | 10123.7 |
| 50.00% | `ExactSIMD` | 1.000 | 3.785 | 5.442 | 25000.0 |
| 50.00% | `PostFilterHNSW` | 0.640 | 0.342 | 0.554 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.694 | 1.054 | 1.654 | 2597.5 |
| 50.00% | `ACORN1` | 0.744 | 2.426 | 2.726 | 4587.7 |
| 50.00% | `AdaptiveBridgeHNSW` | 0.750 | 4.627 | 7.660 | 9179.8 |
| 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.762 | 4.781 | 7.758 | 9340.7 |

## Predicate type: `compound`

### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.013 | 0.014 | 29.0 |
| 0.05% | `PostFilterHNSW` | 0.006 | 0.283 | 0.485 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.954 | 64.811 | 82.921 | 43956.4 |
| 0.05% | `ACORN1` | 0.034 | 0.041 | 0.055 | 82.0 |
| 0.05% | `AdaptiveBridgeHNSW` | 1.000 | 0.046 | 0.070 | 29.0 |
| 0.05% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.044 | 0.069 | 29.0 |
| 0.10% | `ExactSIMD` | 1.000 | 0.015 | 0.019 | 58.0 |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.292 | 0.470 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.898 | 61.076 | 66.528 | 43956.4 |
| 0.10% | `ACORN1` | 0.042 | 0.052 | 0.076 | 82.7 |
| 0.10% | `AdaptiveBridgeHNSW` | 1.000 | 0.075 | 0.099 | 58.0 |
| 0.10% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.054 | 0.064 | 58.0 |
| 0.50% | `ExactSIMD` | 1.000 | 0.031 | 0.034 | 283.8 |
| 0.50% | `PostFilterHNSW` | 0.040 | 0.274 | 0.449 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.674 | 14.820 | 19.932 | 25250.8 |
| 0.50% | `ACORN1` | 0.298 | 0.167 | 0.197 | 156.7 |
| 0.50% | `AdaptiveBridgeHNSW` | 1.000 | 0.129 | 0.154 | 283.8 |
| 0.50% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.124 | 0.138 | 283.8 |
| 1.00% | `ExactSIMD` | 1.000 | 0.059 | 0.071 | 567.3 |
| 1.00% | `PostFilterHNSW` | 0.098 | 0.275 | 0.452 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.622 | 10.039 | 13.751 | 19177.0 |
| 1.00% | `ACORN1` | 0.366 | 0.279 | 0.322 | 250.9 |
| 1.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.311 | 0.351 | 567.3 |
| 1.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.235 | 0.294 | 567.3 |
| 5.00% | `ExactSIMD` | 1.000 | 0.459 | 0.509 | 2873.4 |
| 5.00% | `PostFilterHNSW` | 0.380 | 0.348 | 0.561 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.642 | 4.063 | 5.083 | 9627.4 |
| 5.00% | `ACORN1` | 0.606 | 0.557 | 0.621 | 867.9 |
| 5.00% | `AdaptiveBridgeHNSW` | 0.880 | 3.783 | 8.117 | 9089.1 |
| 5.00% | `AdaptiveBridgeHNSW+Bridges` | 0.884 | 3.778 | 8.814 | 9409.7 |
| 10.00% | `ExactSIMD` | 1.000 | 0.850 | 0.880 | 5626.1 |
| 10.00% | `PostFilterHNSW` | 0.490 | 0.358 | 0.591 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.712 | 3.091 | 4.125 | 7436.8 |
| 10.00% | `ACORN1` | 0.688 | 0.915 | 1.081 | 1561.0 |
| 10.00% | `AdaptiveBridgeHNSW` | 0.778 | 5.997 | 7.765 | 10108.7 |
| 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.786 | 6.304 | 7.712 | 10592.9 |
| 25.00% | `ExactSIMD` | 1.000 | 1.145 | 1.214 | 7615.8 |
| 25.00% | `PostFilterHNSW` | 0.538 | 0.325 | 0.546 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.738 | 2.560 | 3.315 | 6389.8 |
| 25.00% | `ACORN1` | 0.718 | 1.119 | 1.216 | 2050.9 |
| 25.00% | `AdaptiveBridgeHNSW` | 0.778 | 6.340 | 7.220 | 9133.7 |
| 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.798 | 6.697 | 8.284 | 9626.0 |
| 50.00% | `ExactSIMD` | 1.000 | 2.554 | 2.717 | 17190.3 |
| 50.00% | `PostFilterHNSW` | 0.674 | 0.339 | 0.634 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.752 | 1.281 | 1.718 | 3146.9 |
| 50.00% | `ACORN1` | 0.806 | 2.215 | 2.371 | 4100.0 |
| 50.00% | `AdaptiveBridgeHNSW` | 0.778 | 6.365 | 8.221 | 6042.4 |
| 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.784 | 6.648 | 12.184 | 6254.2 |

### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.012 | 0.014 | 29.5 |
| 0.05% | `PostFilterHNSW` | 0.002 | 0.299 | 0.489 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.880 | 63.802 | 67.346 | 43956.4 |
| 0.05% | `ACORN1` | 0.006 | 0.041 | 0.060 | 81.6 |
| 0.05% | `AdaptiveBridgeHNSW` | 1.000 | 0.057 | 0.072 | 29.5 |
| 0.05% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.053 | 0.098 | 29.5 |
| 0.10% | `ExactSIMD` | 1.000 | 0.015 | 0.022 | 58.9 |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.265 | 0.444 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.896 | 63.221 | 76.280 | 43931.8 |
| 0.10% | `ACORN1` | 0.018 | 0.040 | 0.069 | 82.1 |
| 0.10% | `AdaptiveBridgeHNSW` | 1.000 | 0.077 | 0.101 | 58.9 |
| 0.10% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.071 | 0.091 | 58.9 |
| 0.50% | `ExactSIMD` | 1.000 | 0.031 | 0.046 | 261.3 |
| 0.50% | `PostFilterHNSW` | 0.040 | 0.269 | 0.455 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.720 | 14.896 | 21.190 | 25896.2 |
| 0.50% | `ACORN1` | 0.302 | 0.183 | 0.230 | 148.4 |
| 0.50% | `AdaptiveBridgeHNSW` | 1.000 | 0.222 | 0.264 | 261.3 |
| 0.50% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.213 | 0.252 | 261.3 |
| 1.00% | `ExactSIMD` | 1.000 | 0.046 | 0.060 | 438.7 |
| 1.00% | `PostFilterHNSW` | 0.070 | 0.292 | 0.456 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.702 | 10.936 | 15.541 | 21045.6 |
| 1.00% | `ACORN1` | 0.320 | 0.211 | 0.271 | 204.5 |
| 1.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.413 | 0.590 | 438.7 |
| 1.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.392 | 0.585 | 438.7 |
| 5.00% | `ExactSIMD` | 1.000 | 0.338 | 0.412 | 2185.7 |
| 5.00% | `PostFilterHNSW` | 0.304 | 0.318 | 0.522 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.682 | 4.500 | 5.813 | 10530.5 |
| 5.00% | `ACORN1` | 0.532 | 0.466 | 0.533 | 689.6 |
| 5.00% | `AdaptiveBridgeHNSW` | 1.000 | 1.900 | 4.234 | 2364.0 |
| 5.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 1.790 | 3.399 | 2364.0 |
| 10.00% | `ExactSIMD` | 1.000 | 0.877 | 0.940 | 5957.9 |
| 10.00% | `PostFilterHNSW` | 0.540 | 0.312 | 0.509 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.736 | 2.930 | 3.529 | 7103.9 |
| 10.00% | `ACORN1` | 0.682 | 0.923 | 1.088 | 1652.9 |
| 10.00% | `AdaptiveBridgeHNSW` | 0.748 | 6.409 | 7.268 | 10060.8 |
| 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.754 | 6.731 | 7.560 | 10619.4 |
| 25.00% | `ExactSIMD` | 1.000 | 3.882 | 4.037 | 27241.1 |
| 25.00% | `PostFilterHNSW` | 0.734 | 0.311 | 0.485 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.756 | 0.783 | 1.014 | 1986.6 |
| 25.00% | `ACORN1` | 0.826 | 2.902 | 3.191 | 5343.0 |
| 25.00% | `AdaptiveBridgeHNSW` | 0.764 | 7.447 | 10.532 | 4536.5 |
| 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.774 | 7.467 | 10.529 | 4661.8 |
| 50.00% | `ExactSIMD` | 1.000 | 6.227 | 7.037 | 48171.3 |
| 50.00% | `PostFilterHNSW` | 0.740 | 0.325 | 0.518 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.728 | 0.533 | 0.959 | 1278.4 |
| 50.00% | `ACORN1` | 0.730 | 0.730 | 1.098 | 1803.7 |
| 50.00% | `AdaptiveBridgeHNSW` | 0.732 | 9.949 | 14.836 | 2627.2 |
| 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.736 | 9.519 | 13.492 | 2695.0 |

### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.012 | 0.013 | 29.0 |
| 0.05% | `PostFilterHNSW` | 0.006 | 0.278 | 0.464 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.942 | 62.754 | 67.241 | 43956.4 |
| 0.05% | `ACORN1` | 0.022 | 0.039 | 0.071 | 81.9 |
| 0.05% | `AdaptiveBridgeHNSW` | 1.000 | 0.046 | 0.060 | 29.0 |
| 0.05% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.043 | 0.056 | 29.0 |
| 0.10% | `ExactSIMD` | 1.000 | 0.015 | 0.029 | 58.0 |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.323 | 0.574 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.940 | 66.056 | 75.800 | 43956.4 |
| 0.10% | `ACORN1` | 0.092 | 0.044 | 0.118 | 86.7 |
| 0.10% | `AdaptiveBridgeHNSW` | 1.000 | 0.057 | 0.073 | 58.0 |
| 0.10% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.056 | 0.104 | 58.0 |
| 0.50% | `ExactSIMD` | 1.000 | 0.031 | 0.033 | 283.3 |
| 0.50% | `PostFilterHNSW` | 0.028 | 0.287 | 0.483 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.738 | 15.283 | 25.048 | 25840.6 |
| 0.50% | `ACORN1` | 0.506 | 0.237 | 0.277 | 205.7 |
| 0.50% | `AdaptiveBridgeHNSW` | 1.000 | 0.138 | 0.165 | 283.3 |
| 0.50% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.133 | 0.155 | 283.3 |
| 1.00% | `ExactSIMD` | 1.000 | 0.059 | 0.069 | 566.2 |
| 1.00% | `PostFilterHNSW` | 0.056 | 0.291 | 0.469 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.652 | 10.709 | 18.115 | 20829.4 |
| 1.00% | `ACORN1` | 0.500 | 0.309 | 0.367 | 319.5 |
| 1.00% | `AdaptiveBridgeHNSW` | 1.000 | 0.270 | 0.306 | 566.2 |
| 1.00% | `AdaptiveBridgeHNSW+Bridges` | 1.000 | 0.258 | 0.298 | 566.2 |
| 5.00% | `ExactSIMD` | 1.000 | 0.447 | 0.476 | 2818.9 |
| 5.00% | `PostFilterHNSW` | 0.240 | 0.314 | 0.501 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.662 | 4.616 | 8.259 | 11236.1 |
| 5.00% | `ACORN1` | 0.582 | 0.692 | 0.813 | 999.6 |
| 5.00% | `AdaptiveBridgeHNSW` | 0.902 | 2.930 | 9.584 | 8973.0 |
| 5.00% | `AdaptiveBridgeHNSW+Bridges` | 0.904 | 2.799 | 10.592 | 9234.4 |
| 10.00% | `ExactSIMD` | 1.000 | 0.882 | 0.980 | 5600.6 |
| 10.00% | `PostFilterHNSW` | 0.354 | 0.370 | 0.611 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.650 | 3.523 | 6.049 | 8224.6 |
| 10.00% | `ACORN1` | 0.644 | 1.025 | 1.202 | 1700.4 |
| 10.00% | `AdaptiveBridgeHNSW` | 0.800 | 6.384 | 9.138 | 11085.4 |
| 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.798 | 6.514 | 9.642 | 11505.4 |
| 25.00% | `ExactSIMD` | 1.000 | 1.208 | 1.462 | 7880.4 |
| 25.00% | `PostFilterHNSW` | 0.426 | 0.342 | 0.562 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.690 | 2.984 | 4.542 | 6915.6 |
| 25.00% | `ACORN1` | 0.666 | 1.283 | 1.510 | 2179.9 |
| 25.00% | `AdaptiveBridgeHNSW` | 0.808 | 6.266 | 8.481 | 10067.4 |
| 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.816 | 6.484 | 8.520 | 10456.1 |
| 50.00% | `ExactSIMD` | 1.000 | 2.579 | 3.986 | 18980.9 |
| 50.00% | `PostFilterHNSW` | 0.590 | 0.325 | 0.779 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.702 | 1.352 | 2.274 | 3439.4 |
| 50.00% | `ACORN1` | 0.736 | 2.164 | 2.932 | 4118.4 |
| 50.00% | `AdaptiveBridgeHNSW` | 0.746 | 6.718 | 8.054 | 7712.0 |
| 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.762 | 6.802 | 8.230 | 7953.4 |

## AdaptiveBridge cutover rates

| Predicate | Regime | Selectivity | Method | Exact floor | Wald-SPRT cutover | Graph completed |
|---|---|---:|---|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `AdaptiveBridgeHNSW` | 8.00% | 48.00% | 44.00% |
| `equality` | `uncorrelated` | 5.00% | `AdaptiveBridgeHNSW+Bridges` | 8.00% | 48.00% | 44.00% |
| `equality` | `uncorrelated` | 10.00% | `AdaptiveBridgeHNSW` | 0.00% | 14.00% | 86.00% |
| `equality` | `uncorrelated` | 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 14.00% | 86.00% |
| `equality` | `uncorrelated` | 25.00% | `AdaptiveBridgeHNSW` | 0.00% | 2.00% | 98.00% |
| `equality` | `uncorrelated` | 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 2.00% | 98.00% |
| `equality` | `uncorrelated` | 50.00% | `AdaptiveBridgeHNSW` | 0.00% | 2.00% | 98.00% |
| `equality` | `uncorrelated` | 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 2.00% | 98.00% |
| `equality` | `positive` | 0.05% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `AdaptiveBridgeHNSW` | 0.00% | 48.00% | 52.00% |
| `equality` | `positive` | 5.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 48.00% | 52.00% |
| `equality` | `positive` | 10.00% | `AdaptiveBridgeHNSW` | 0.00% | 8.00% | 92.00% |
| `equality` | `positive` | 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 8.00% | 92.00% |
| `equality` | `positive` | 25.00% | `AdaptiveBridgeHNSW` | 0.00% | 0.00% | 100.00% |
| `equality` | `positive` | 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 0.00% | 100.00% |
| `equality` | `positive` | 50.00% | `AdaptiveBridgeHNSW` | 0.00% | 2.00% | 98.00% |
| `equality` | `positive` | 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 2.00% | 98.00% |
| `equality` | `adversarial` | 0.05% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `AdaptiveBridgeHNSW` | 18.00% | 40.00% | 42.00% |
| `equality` | `adversarial` | 5.00% | `AdaptiveBridgeHNSW+Bridges` | 18.00% | 40.00% | 42.00% |
| `equality` | `adversarial` | 10.00% | `AdaptiveBridgeHNSW` | 0.00% | 16.00% | 84.00% |
| `equality` | `adversarial` | 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 16.00% | 84.00% |
| `equality` | `adversarial` | 25.00% | `AdaptiveBridgeHNSW` | 0.00% | 4.00% | 96.00% |
| `equality` | `adversarial` | 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 4.00% | 96.00% |
| `equality` | `adversarial` | 50.00% | `AdaptiveBridgeHNSW` | 0.00% | 6.00% | 94.00% |
| `equality` | `adversarial` | 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 6.00% | 94.00% |
| `range` | `uncorrelated` | 0.05% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `AdaptiveBridgeHNSW` | 0.00% | 20.00% | 80.00% |
| `range` | `uncorrelated` | 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 20.00% | 80.00% |
| `range` | `uncorrelated` | 25.00% | `AdaptiveBridgeHNSW` | 0.00% | 10.00% | 90.00% |
| `range` | `uncorrelated` | 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 10.00% | 90.00% |
| `range` | `uncorrelated` | 50.00% | `AdaptiveBridgeHNSW` | 0.00% | 0.00% | 100.00% |
| `range` | `uncorrelated` | 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 0.00% | 100.00% |
| `range` | `positive` | 0.05% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `AdaptiveBridgeHNSW` | 0.00% | 14.00% | 86.00% |
| `range` | `positive` | 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 14.00% | 86.00% |
| `range` | `positive` | 25.00% | `AdaptiveBridgeHNSW` | 0.00% | 8.00% | 92.00% |
| `range` | `positive` | 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 8.00% | 92.00% |
| `range` | `positive` | 50.00% | `AdaptiveBridgeHNSW` | 0.00% | 12.00% | 88.00% |
| `range` | `positive` | 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 12.00% | 88.00% |
| `range` | `adversarial` | 0.05% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `AdaptiveBridgeHNSW` | 0.00% | 40.00% | 60.00% |
| `range` | `adversarial` | 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 40.00% | 60.00% |
| `range` | `adversarial` | 25.00% | `AdaptiveBridgeHNSW` | 0.00% | 38.00% | 62.00% |
| `range` | `adversarial` | 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 38.00% | 62.00% |
| `range` | `adversarial` | 50.00% | `AdaptiveBridgeHNSW` | 0.00% | 22.00% | 78.00% |
| `range` | `adversarial` | 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 22.00% | 78.00% |
| `compound` | `uncorrelated` | 0.05% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `AdaptiveBridgeHNSW` | 0.00% | 62.00% | 38.00% |
| `compound` | `uncorrelated` | 5.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 62.00% | 38.00% |
| `compound` | `uncorrelated` | 10.00% | `AdaptiveBridgeHNSW` | 0.00% | 22.00% | 78.00% |
| `compound` | `uncorrelated` | 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 22.00% | 78.00% |
| `compound` | `uncorrelated` | 25.00% | `AdaptiveBridgeHNSW` | 0.00% | 14.00% | 86.00% |
| `compound` | `uncorrelated` | 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 14.00% | 86.00% |
| `compound` | `uncorrelated` | 50.00% | `AdaptiveBridgeHNSW` | 0.00% | 8.00% | 92.00% |
| `compound` | `uncorrelated` | 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 8.00% | 92.00% |
| `compound` | `positive` | 0.05% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `AdaptiveBridgeHNSW` | 94.00% | 6.00% | 0.00% |
| `compound` | `positive` | 5.00% | `AdaptiveBridgeHNSW+Bridges` | 94.00% | 6.00% | 0.00% |
| `compound` | `positive` | 10.00% | `AdaptiveBridgeHNSW` | 0.00% | 4.00% | 96.00% |
| `compound` | `positive` | 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 4.00% | 96.00% |
| `compound` | `positive` | 25.00% | `AdaptiveBridgeHNSW` | 0.00% | 4.00% | 96.00% |
| `compound` | `positive` | 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 4.00% | 96.00% |
| `compound` | `positive` | 50.00% | `AdaptiveBridgeHNSW` | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 0.00% | 100.00% |
| `compound` | `adversarial` | 0.05% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `AdaptiveBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `AdaptiveBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `AdaptiveBridgeHNSW` | 2.00% | 68.00% | 30.00% |
| `compound` | `adversarial` | 5.00% | `AdaptiveBridgeHNSW+Bridges` | 2.00% | 68.00% | 30.00% |
| `compound` | `adversarial` | 10.00% | `AdaptiveBridgeHNSW` | 0.00% | 34.00% | 66.00% |
| `compound` | `adversarial` | 10.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 34.00% | 66.00% |
| `compound` | `adversarial` | 25.00% | `AdaptiveBridgeHNSW` | 0.00% | 32.00% | 68.00% |
| `compound` | `adversarial` | 25.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 32.00% | 68.00% |
| `compound` | `adversarial` | 50.00% | `AdaptiveBridgeHNSW` | 0.00% | 16.00% | 84.00% |
| `compound` | `adversarial` | 50.00% | `AdaptiveBridgeHNSW+Bridges` | 0.00% | 16.00% | 84.00% |

## Key takeaways

- Predicate-agnostic overlay + predicate index use 1.101× plain HNSW graph RAM (budget 1.3×).
- Equality adversarial 0.5%–10% mean Recall@10: AdaptiveBridgeHNSW=0.914, ACORN1=0.527, PostFilterHNSW=0.223.
- Overlay ablation on the same adversarial equality band: AdaptiveBridgeHNSW+Bridges=0.913 vs ExactSIMD=1.000.
- ExactSIMD is the recall ceiling (1.000). AdaptiveBridgeHNSW evaluates the runtime predicate into a Roaring match set and uses the exact SIMD floor whenever |A| is below the calibrated threshold.
