# Filtered ANN Lab — Benchmark Report

Measured on **N=50000**, **D=128**, **Q=50** clustered unit-normalized vectors. HNSW `M=16`, `efConstruction=64`, `efSearch=64`.

All graph methods share the **same HNSW graph and L2 kernel**. Ground truth is `ExactSIMD` over the authorized offset set.

## RAM overhead

| Structure | Bytes | Ratio vs plain HNSW graph |
|---|---:|---:|
| Plain HNSW graph | 34000000 | 1.000 |
| EpochBridgeHNSW (bitmaps, no bridges) | 36082476 | 1.061 |
| EpochBridgeHNSW+Bridges | 37483272 | 1.102 |

## Revocation leak

- Queries under churn: **34**  - Returned IDs checked: **316**  - **Revocation Leak Rate: 0.00%**

## Selectivity × correlation sweep

### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.012 | 0.017 | 25.0 |
| 0.05% | `PostFilterHNSW` | 0.002 | 0.268 | 0.423 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.870 | 57.950 | 60.425 | 43956.4 |
| 0.05% | `ACORN1` | 0.018 | 0.038 | 0.048 | 81.5 |
| 0.05% | `EpochBridgeHNSW` | 1.000 | 0.019 | 0.032 | 25.0 |
| 0.05% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.019 | 0.024 | 25.0 |
| 0.10% | `ExactSIMD` | 1.000 | 0.014 | 0.015 | 50.0 |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.261 | 0.425 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.830 | 57.757 | 59.171 | 43956.4 |
| 0.10% | `ACORN1` | 0.030 | 0.040 | 0.060 | 82.0 |
| 0.10% | `EpochBridgeHNSW` | 1.000 | 0.021 | 0.026 | 50.0 |
| 0.10% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.021 | 0.028 | 50.0 |
| 0.50% | `ExactSIMD` | 1.000 | 0.032 | 0.037 | 250.0 |
| 0.50% | `PostFilterHNSW` | 0.024 | 0.262 | 0.428 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.672 | 15.112 | 20.191 | 26865.2 |
| 0.50% | `ACORN1` | 0.152 | 0.104 | 0.132 | 114.8 |
| 0.50% | `EpochBridgeHNSW` | 1.000 | 0.043 | 0.050 | 250.0 |
| 0.50% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.044 | 0.048 | 250.0 |
| 1.00% | `ExactSIMD` | 1.000 | 0.049 | 0.051 | 500.0 |
| 1.00% | `PostFilterHNSW` | 0.090 | 0.267 | 0.419 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.684 | 9.970 | 12.854 | 19865.3 |
| 1.00% | `ACORN1` | 0.344 | 0.214 | 0.252 | 223.9 |
| 1.00% | `EpochBridgeHNSW` | 1.000 | 0.062 | 0.077 | 500.0 |
| 1.00% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.070 | 0.082 | 500.0 |
| 5.00% | `ExactSIMD` | 1.000 | 0.380 | 0.411 | 2500.0 |
| 5.00% | `PostFilterHNSW` | 0.350 | 0.302 | 0.473 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.666 | 4.220 | 5.461 | 10210.4 |
| 5.00% | `ACORN1` | 0.540 | 0.503 | 0.560 | 761.5 |
| 5.00% | `EpochBridgeHNSW` | 1.000 | 0.418 | 0.444 | 2500.0 |
| 5.00% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.415 | 0.444 | 2500.0 |
| 10.00% | `ExactSIMD` | 1.000 | 0.722 | 0.765 | 5000.0 |
| 10.00% | `PostFilterHNSW` | 0.526 | 0.367 | 0.613 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.728 | 3.112 | 4.054 | 7574.3 |
| 10.00% | `ACORN1` | 0.696 | 0.813 | 0.922 | 1397.5 |
| 10.00% | `EpochBridgeHNSW` | 0.776 | 4.193 | 5.078 | 10539.3 |
| 10.00% | `EpochBridgeHNSW+Bridges` | 0.778 | 4.204 | 5.004 | 10536.9 |
| 25.00% | `ExactSIMD` | 1.000 | 1.844 | 1.890 | 12500.0 |
| 25.00% | `PostFilterHNSW` | 0.658 | 0.328 | 0.522 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.772 | 1.712 | 2.117 | 4166.5 |
| 25.00% | `ACORN1` | 0.802 | 1.614 | 1.790 | 3093.8 |
| 25.00% | `EpochBridgeHNSW` | 0.786 | 2.301 | 2.927 | 6599.7 |
| 25.00% | `EpochBridgeHNSW+Bridges` | 0.786 | 2.236 | 2.765 | 6594.7 |
| 50.00% | `ExactSIMD` | 1.000 | 3.535 | 3.641 | 25000.0 |
| 50.00% | `PostFilterHNSW` | 0.712 | 0.327 | 0.513 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.746 | 0.919 | 1.157 | 2223.8 |
| 50.00% | `ACORN1` | 0.810 | 2.930 | 3.340 | 5273.0 |
| 50.00% | `EpochBridgeHNSW` | 0.770 | 1.360 | 4.260 | 6040.0 |
| 50.00% | `EpochBridgeHNSW+Bridges` | 0.774 | 1.374 | 4.267 | 6054.1 |

### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.011 | 0.017 | 25.0 |
| 0.05% | `PostFilterHNSW` | 0.674 | 0.292 | 0.509 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.976 | 58.482 | 60.869 | 43956.4 |
| 0.05% | `ACORN1` | 0.456 | 0.068 | 0.144 | 92.4 |
| 0.05% | `EpochBridgeHNSW` | 1.000 | 0.019 | 0.033 | 25.0 |
| 0.05% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.018 | 0.020 | 25.0 |
| 0.10% | `ExactSIMD` | 1.000 | 0.014 | 0.016 | 50.0 |
| 0.10% | `PostFilterHNSW` | 0.884 | 0.323 | 0.635 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.976 | 59.618 | 64.080 | 43956.4 |
| 0.10% | `ACORN1` | 0.542 | 0.220 | 0.286 | 107.4 |
| 0.10% | `EpochBridgeHNSW` | 1.000 | 0.022 | 0.027 | 50.0 |
| 0.10% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.022 | 0.034 | 50.0 |
| 0.50% | `ExactSIMD` | 1.000 | 0.029 | 0.037 | 250.0 |
| 0.50% | `PostFilterHNSW` | 0.946 | 0.291 | 0.531 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.946 | 0.580 | 3.599 | 2168.8 |
| 0.50% | `ACORN1` | 0.870 | 0.319 | 0.347 | 267.7 |
| 0.50% | `EpochBridgeHNSW` | 1.000 | 0.039 | 0.057 | 250.0 |
| 0.50% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.039 | 0.044 | 250.0 |
| 1.00% | `ExactSIMD` | 1.000 | 0.056 | 0.060 | 500.0 |
| 1.00% | `PostFilterHNSW` | 0.938 | 0.278 | 0.469 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.938 | 0.577 | 2.333 | 1951.4 |
| 1.00% | `ACORN1` | 0.900 | 0.341 | 0.380 | 335.5 |
| 1.00% | `EpochBridgeHNSW` | 1.000 | 0.074 | 0.101 | 500.0 |
| 1.00% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.075 | 0.100 | 500.0 |
| 5.00% | `ExactSIMD` | 1.000 | 0.362 | 0.422 | 2500.0 |
| 5.00% | `PostFilterHNSW` | 0.904 | 0.310 | 0.510 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.904 | 0.576 | 1.593 | 1711.5 |
| 5.00% | `ACORN1` | 0.924 | 0.582 | 0.703 | 731.8 |
| 5.00% | `EpochBridgeHNSW` | 1.000 | 0.373 | 0.429 | 2500.0 |
| 5.00% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.370 | 0.400 | 2500.0 |
| 10.00% | `ExactSIMD` | 1.000 | 0.725 | 0.773 | 5000.0 |
| 10.00% | `PostFilterHNSW` | 0.860 | 0.311 | 0.490 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.858 | 0.550 | 1.169 | 1567.0 |
| 10.00% | `ACORN1` | 0.878 | 0.721 | 0.779 | 1116.6 |
| 10.00% | `EpochBridgeHNSW` | 0.884 | 0.904 | 2.008 | 3426.6 |
| 10.00% | `EpochBridgeHNSW+Bridges` | 0.884 | 0.895 | 2.039 | 3431.3 |
| 25.00% | `ExactSIMD` | 1.000 | 1.919 | 2.043 | 12500.0 |
| 25.00% | `PostFilterHNSW` | 0.798 | 0.309 | 0.492 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.796 | 0.532 | 0.952 | 1395.1 |
| 25.00% | `ACORN1` | 0.824 | 0.999 | 1.159 | 1987.2 |
| 25.00% | `EpochBridgeHNSW` | 0.838 | 0.883 | 2.305 | 4016.3 |
| 25.00% | `EpochBridgeHNSW+Bridges` | 0.838 | 0.889 | 2.311 | 4017.4 |
| 50.00% | `ExactSIMD` | 1.000 | 3.540 | 3.722 | 25000.0 |
| 50.00% | `PostFilterHNSW` | 0.778 | 0.316 | 0.488 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.766 | 0.520 | 0.873 | 1333.1 |
| 50.00% | `ACORN1` | 0.786 | 1.121 | 1.448 | 2707.5 |
| 50.00% | `EpochBridgeHNSW` | 0.812 | 0.914 | 3.831 | 6876.6 |
| 50.00% | `EpochBridgeHNSW+Bridges` | 0.812 | 0.896 | 3.829 | 6876.5 |

### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.012 | 0.018 | 25.0 |
| 0.05% | `PostFilterHNSW` | 0.000 | 0.270 | 0.435 | 1517.2 |
| 0.05% | `BitsetHNSW` | 0.880 | 58.284 | 59.559 | 43956.4 |
| 0.05% | `ACORN1` | 0.142 | 0.040 | 0.124 | 84.7 |
| 0.05% | `EpochBridgeHNSW` | 1.000 | 0.019 | 0.024 | 25.0 |
| 0.05% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.019 | 0.022 | 25.0 |
| 0.10% | `ExactSIMD` | 1.000 | 0.014 | 0.015 | 50.0 |
| 0.10% | `PostFilterHNSW` | 0.002 | 0.269 | 0.447 | 1517.2 |
| 0.10% | `BitsetHNSW` | 0.878 | 58.203 | 60.324 | 43956.4 |
| 0.10% | `ACORN1` | 0.326 | 0.042 | 0.299 | 97.7 |
| 0.10% | `EpochBridgeHNSW` | 1.000 | 0.022 | 0.032 | 50.0 |
| 0.10% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.022 | 0.023 | 50.0 |
| 0.50% | `ExactSIMD` | 1.000 | 0.032 | 0.033 | 250.0 |
| 0.50% | `PostFilterHNSW` | 0.004 | 0.317 | 0.594 | 1517.2 |
| 0.50% | `BitsetHNSW` | 0.680 | 17.006 | 38.395 | 28365.3 |
| 0.50% | `ACORN1` | 0.656 | 0.296 | 0.400 | 239.2 |
| 0.50% | `EpochBridgeHNSW` | 1.000 | 0.042 | 0.056 | 250.0 |
| 0.50% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.042 | 0.058 | 250.0 |
| 1.00% | `ExactSIMD` | 1.000 | 0.057 | 0.061 | 500.0 |
| 1.00% | `PostFilterHNSW` | 0.012 | 0.282 | 0.465 | 1517.2 |
| 1.00% | `BitsetHNSW` | 0.564 | 10.111 | 21.998 | 21187.1 |
| 1.00% | `ACORN1` | 0.740 | 0.354 | 0.425 | 389.9 |
| 1.00% | `EpochBridgeHNSW` | 1.000 | 0.071 | 0.092 | 500.0 |
| 1.00% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.070 | 0.084 | 500.0 |
| 5.00% | `ExactSIMD` | 1.000 | 0.359 | 0.384 | 2500.0 |
| 5.00% | `PostFilterHNSW` | 0.066 | 0.297 | 0.469 | 1517.2 |
| 5.00% | `BitsetHNSW` | 0.454 | 5.067 | 8.397 | 11834.2 |
| 5.00% | `ACORN1` | 0.602 | 0.561 | 0.676 | 901.2 |
| 5.00% | `EpochBridgeHNSW` | 1.000 | 0.385 | 0.416 | 2500.0 |
| 5.00% | `EpochBridgeHNSW+Bridges` | 1.000 | 0.381 | 0.413 | 2500.0 |
| 10.00% | `ExactSIMD` | 1.000 | 0.746 | 0.834 | 5000.0 |
| 10.00% | `PostFilterHNSW` | 0.082 | 0.308 | 0.473 | 1517.2 |
| 10.00% | `BitsetHNSW` | 0.416 | 3.630 | 5.427 | 9059.1 |
| 10.00% | `ACORN1` | 0.520 | 0.755 | 0.849 | 1367.3 |
| 10.00% | `EpochBridgeHNSW` | 0.922 | 3.093 | 6.730 | 10414.5 |
| 10.00% | `EpochBridgeHNSW+Bridges` | 0.922 | 3.121 | 6.859 | 10416.4 |
| 25.00% | `ExactSIMD` | 1.000 | 1.932 | 2.007 | 12500.0 |
| 25.00% | `PostFilterHNSW` | 0.108 | 0.308 | 0.481 | 1517.2 |
| 25.00% | `BitsetHNSW` | 0.394 | 2.915 | 3.880 | 7120.6 |
| 25.00% | `ACORN1` | 0.404 | 1.194 | 1.383 | 2559.2 |
| 25.00% | `EpochBridgeHNSW` | 0.972 | 3.176 | 4.689 | 15204.1 |
| 25.00% | `EpochBridgeHNSW+Bridges` | 0.972 | 3.150 | 4.715 | 15204.2 |
| 50.00% | `ExactSIMD` | 1.000 | 3.895 | 4.006 | 25000.0 |
| 50.00% | `PostFilterHNSW` | 0.092 | 0.317 | 0.501 | 1517.2 |
| 50.00% | `BitsetHNSW` | 0.364 | 2.463 | 3.576 | 6128.6 |
| 50.00% | `ACORN1` | 0.352 | 1.675 | 2.014 | 3892.4 |
| 50.00% | `EpochBridgeHNSW` | 0.978 | 4.226 | 5.960 | 26653.8 |
| 50.00% | `EpochBridgeHNSW+Bridges` | 0.978 | 4.200 | 5.814 | 26653.8 |

## EpochBridge cutover rates

| Regime | Selectivity | Method | Exact floor | Wald-SPRT cutover | Graph completed |
|---|---:|---|---:|---:|---:|
| `uncorrelated` | 0.05% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `uncorrelated` | 0.05% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `uncorrelated` | 0.10% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `uncorrelated` | 0.10% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `uncorrelated` | 0.50% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `uncorrelated` | 0.50% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `uncorrelated` | 1.00% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `uncorrelated` | 1.00% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `uncorrelated` | 5.00% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `uncorrelated` | 5.00% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `uncorrelated` | 10.00% | `EpochBridgeHNSW` | 0.00% | 16.00% | 84.00% |
| `uncorrelated` | 10.00% | `EpochBridgeHNSW+Bridges` | 0.00% | 16.00% | 84.00% |
| `uncorrelated` | 25.00% | `EpochBridgeHNSW` | 0.00% | 6.00% | 94.00% |
| `uncorrelated` | 25.00% | `EpochBridgeHNSW+Bridges` | 0.00% | 6.00% | 94.00% |
| `uncorrelated` | 50.00% | `EpochBridgeHNSW` | 0.00% | 10.00% | 90.00% |
| `uncorrelated` | 50.00% | `EpochBridgeHNSW+Bridges` | 0.00% | 10.00% | 90.00% |
| `positive` | 0.05% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `positive` | 0.05% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `positive` | 0.10% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `positive` | 0.10% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `positive` | 0.50% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `positive` | 0.50% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `positive` | 1.00% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `positive` | 1.00% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `positive` | 5.00% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `positive` | 5.00% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `positive` | 10.00% | `EpochBridgeHNSW` | 0.00% | 16.00% | 84.00% |
| `positive` | 10.00% | `EpochBridgeHNSW+Bridges` | 0.00% | 16.00% | 84.00% |
| `positive` | 25.00% | `EpochBridgeHNSW` | 0.00% | 12.00% | 88.00% |
| `positive` | 25.00% | `EpochBridgeHNSW+Bridges` | 0.00% | 12.00% | 88.00% |
| `positive` | 50.00% | `EpochBridgeHNSW` | 0.00% | 18.00% | 82.00% |
| `positive` | 50.00% | `EpochBridgeHNSW+Bridges` | 0.00% | 18.00% | 82.00% |
| `adversarial` | 0.05% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `adversarial` | 0.05% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `adversarial` | 0.10% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `adversarial` | 0.10% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `adversarial` | 0.50% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `adversarial` | 0.50% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `adversarial` | 1.00% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `adversarial` | 1.00% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `adversarial` | 5.00% | `EpochBridgeHNSW` | 100.00% | 0.00% | 0.00% |
| `adversarial` | 5.00% | `EpochBridgeHNSW+Bridges` | 100.00% | 0.00% | 0.00% |
| `adversarial` | 10.00% | `EpochBridgeHNSW` | 0.00% | 86.00% | 14.00% |
| `adversarial` | 10.00% | `EpochBridgeHNSW+Bridges` | 0.00% | 86.00% | 14.00% |
| `adversarial` | 25.00% | `EpochBridgeHNSW` | 0.00% | 94.00% | 6.00% |
| `adversarial` | 25.00% | `EpochBridgeHNSW+Bridges` | 0.00% | 94.00% | 6.00% |
| `adversarial` | 50.00% | `EpochBridgeHNSW` | 0.00% | 96.00% | 4.00% |
| `adversarial` | 50.00% | `EpochBridgeHNSW+Bridges` | 0.00% | 96.00% | 4.00% |

## Hierarchical ltree / CoBAC grants

| Workload | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |
|---|---|---:|---:|---:|---:|
| `narrow` | `ExactSIMD` | 1.000 | 0.013 | 0.032 | 60.2 |
| `narrow` | `PostFilterHNSW` | 0.005 | 0.461 | 0.907 | 1595.8 |
| `narrow` | `BitsetHNSW` | 0.810 | 57.904 | 64.800 | 40774.4 |
| `narrow` | `ACORN1` | 0.045 | 0.041 | 0.143 | 86.0 |
| `narrow` | `EpochBridgeHNSW` | 1.000 | 0.022 | 0.044 | 60.2 |
| `narrow` | `EpochBridgeHNSW+Bridges` | 1.000 | 0.020 | 0.037 | 60.2 |
| `union` | `ExactSIMD` | 1.000 | 0.029 | 0.182 | 291.4 |
| `union` | `PostFilterHNSW` | 0.055 | 0.396 | 0.665 | 1595.8 |
| `union` | `BitsetHNSW` | 0.775 | 20.937 | 58.919 | 30811.5 |
| `union` | `ACORN1` | 0.195 | 0.063 | 0.337 | 149.3 |
| `union` | `EpochBridgeHNSW` | 1.000 | 0.042 | 0.176 | 291.4 |
| `union` | `EpochBridgeHNSW+Bridges` | 1.000 | 0.038 | 0.165 | 291.4 |

## Key takeaways

- Revocation Leak Rate measured at 0.00% across 34 interleaved grant/query steps.
- Subtree-hub bridges + Roaring bitmaps use 1.102× plain HNSW graph RAM (budget 1.3×).
- Adversarial 0.5%–10% mean Recall@10: EpochBridgeHNSW=0.981, ACORN1=0.629, PostFilterHNSW=0.041.
- Bridges ablation on the same adversarial band: EpochBridgeHNSW+Bridges=0.981 vs ExactSIMD=1.000.
- ExactSIMD is the recall ceiling (1.000) and the latency baseline for tiny authorized sets; EpochBridge uses that floor whenever |A| is below the calibrated threshold.
