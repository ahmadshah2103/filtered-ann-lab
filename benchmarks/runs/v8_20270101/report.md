# Filtered ANN Lab — v8 Benchmark Report

v8 compiled C99 suite: methods `ExactSIMD, UpfrontQuantExactSIMD, UpfrontSQ4ExactSIMD, BudgetQuantHNSW, BudgetSQ4HNSW, BitsetHNSW`. Scale N=`50000, 100000, 200000`. Wall time **1547.02s**. C99 flags ``.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

Real embedding dataset `glove-100-angular` from `https://ann-benchmarks.com/glove-100-angular.hdf5` SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`, file **485413888 bytes**, source train **1183514** × **100d**.

## Scaling `hard_intrinsic` N=50000

## Dataset `hard_intrinsic`

Measured on **N=50000**, **D=384**, **Q=50** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build wall **53.22s**, build CPU **53.22s**. Sidecar build wall/CPU **0.00s / 0.00s**. Unfiltered Recall@10 = **0.9920**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.531`, `alpha_lat=0.163`. QuantGraph `r_hw=0.000`, `alpha_lat=0.000`, FP32 floor=True.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 1.408 | 1.767 | 1.406 | 1.841 | 1.433 | 5993.9 | 78807136 | 2.318 |
| `UpfrontQuantExactSIMD` | 0.998 | 0.982 | 1.400 | 1.566 | 1.398 | 1.648 | 1.411 | 7900.8 | 81207136 | 2.388 |
| `UpfrontSQ4ExactSIMD` | 1.000 | 1.000 | 2.884 | 3.334 | 2.881 | 3.413 | 2.916 | 7900.8 | 88410208 | 2.600 |
| `BudgetQuantHNSW` | 1.000 | 0.996 | 1.513 | 1.701 | 1.511 | 1.698 | 1.522 | 7681.0 | 115207136 | 1.130 |
| `BudgetSQ4HNSW` | 1.000 | 1.000 | 2.864 | 3.393 | 2.862 | 3.482 | 2.883 | 7681.0 | 122410208 | 1.341 |
| `BitsetHNSW` | 0.990 | 0.968 | 5.773 | 6.746 | 5.770 | 7.228 | 5.819 | 32485.3 | 112807136 | 1.059 |

Plain HNSW graph **34000000 bytes**, FP32 vectors **76800000 bytes**, 1-bit sidecar **2400000 bytes**, predicate index **2007136 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.085 | 0.024 | 6.204 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.025 | 0.098 | 0.025 | 6.216 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.024 | 0.076 | 0.024 | 5.949 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.027 | 0.118 | 0.027 | 0.117 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.027 | 0.074 | 0.026 | 0.695 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BitsetHNSW` | 1.000 | 8.478 | 10.331 | 8.476 | 17.912 | 50078.0 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.029 | 0.037 | 0.029 | 0.036 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.028 | 0.050 | 0.028 | 0.049 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.027 | 0.055 | 0.027 | 0.054 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.031 | 0.171 | 0.030 | 0.170 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.031 | 0.087 | 0.031 | 0.086 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `BitsetHNSW` | 1.000 | 8.041 | 9.400 | 8.038 | 9.398 | 50078.0 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.067 | 0.108 | 0.067 | 0.107 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.071 | 0.092 | 0.071 | 0.091 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.163 | 0.219 | 0.162 | 0.218 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.065 | 0.118 | 0.065 | 0.118 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.065 | 0.122 | 0.065 | 0.121 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `BitsetHNSW` | 1.000 | 6.989 | 7.616 | 6.987 | 7.614 | 49341.8 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.126 | 0.150 | 0.126 | 0.149 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.137 | 0.186 | 0.136 | 0.185 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.320 | 0.415 | 0.319 | 0.413 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.126 | 0.204 | 0.125 | 0.203 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.125 | 0.227 | 0.124 | 0.225 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.996 | 6.156 | 7.109 | 6.154 | 7.106 | 46668.8 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.775 | 1.001 | 0.772 | 0.999 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.798 | 0.952 | 0.796 | 0.950 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.605 | 1.779 | 1.603 | 1.776 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.778 | 0.927 | 0.775 | 0.924 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.795 | 0.895 | 0.793 | 0.893 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.996 | 4.508 | 5.487 | 4.506 | 5.479 | 31505.5 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.617 | 1.994 | 1.614 | 1.991 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.753 | 1.917 | 1.744 | 1.913 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.087 | 3.452 | 3.084 | 3.449 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.722 | 2.011 | 1.720 | 2.007 | 7507.0 |
| `equality` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 3.030 | 3.370 | 3.028 | 3.367 | 7507.0 |
| `equality` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.990 | 3.435 | 3.868 | 3.432 | 3.864 | 20254.9 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 2.750 | 3.453 | 2.747 | 3.450 | 12504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 2.766 | 3.062 | 2.763 | 3.058 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.913 | 6.663 | 5.910 | 6.653 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.121 | 3.479 | 3.117 | 3.476 | 18054.2 |
| `equality` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 6.016 | 6.451 | 6.011 | 6.447 | 18054.2 |
| `equality` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.974 | 2.715 | 2.947 | 2.713 | 2.944 | 8823.0 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 4.355 | 5.760 | 4.352 | 5.757 | 25004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 4.038 | 4.376 | 4.035 | 4.372 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.015 | 11.637 | 10.011 | 11.633 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.998 | 4.611 | 4.826 | 4.608 | 4.823 | 31010.1 |
| `equality` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 10.166 | 14.225 | 10.163 | 14.178 | 31010.1 |
| `equality` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.982 | 3.137 | 3.332 | 3.134 | 3.310 | 4136.2 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.023 | 0.034 | 0.023 | 0.031 | 20.7 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.023 | 0.086 | 0.023 | 0.085 | 20.7 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.023 | 0.071 | 0.022 | 0.070 | 20.7 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.026 | 0.115 | 0.026 | 0.115 | 20.7 |
| `equality` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.026 | 0.081 | 0.026 | 6.192 | 20.7 |
| `equality` | `positive` | 0.05% | `BitsetHNSW` | 1.000 | 8.231 | 10.063 | 8.224 | 37.520 | 50078.0 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.029 | 0.044 | 0.028 | 0.043 | 49.4 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.029 | 0.043 | 0.028 | 0.042 | 49.4 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.040 | 0.052 | 0.040 | 0.051 | 49.4 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.031 | 0.119 | 0.031 | 0.117 | 49.4 |
| `equality` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.031 | 0.101 | 0.030 | 0.100 | 49.4 |
| `equality` | `positive` | 0.10% | `BitsetHNSW` | 1.000 | 8.587 | 9.785 | 8.585 | 9.782 | 50078.0 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.068 | 0.080 | 0.067 | 0.079 | 257.9 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.074 | 0.087 | 0.074 | 0.086 | 515.8 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.165 | 0.232 | 0.165 | 0.231 | 515.8 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.070 | 0.132 | 0.069 | 0.131 | 257.9 |
| `equality` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.068 | 0.143 | 0.068 | 0.142 | 257.9 |
| `equality` | `positive` | 0.50% | `BitsetHNSW` | 1.000 | 7.605 | 8.126 | 7.603 | 8.123 | 49059.9 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.124 | 0.224 | 0.123 | 0.223 | 508.5 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.140 | 0.216 | 0.139 | 0.215 | 1017.0 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.319 | 0.431 | 0.318 | 0.430 | 1017.0 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.127 | 0.155 | 0.126 | 0.154 | 508.5 |
| `equality` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.131 | 0.166 | 0.130 | 0.165 | 508.5 |
| `equality` | `positive` | 1.00% | `BitsetHNSW` | 0.996 | 6.329 | 6.655 | 6.326 | 6.653 | 45762.1 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.684 | 0.874 | 0.681 | 0.871 | 2509.2 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.723 | 0.808 | 0.721 | 0.805 | 5018.5 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.438 | 1.695 | 1.434 | 1.692 | 5018.5 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.700 | 0.834 | 0.698 | 0.830 | 2509.2 |
| `equality` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.694 | 0.787 | 0.691 | 0.784 | 2509.2 |
| `equality` | `positive` | 5.00% | `BitsetHNSW` | 0.982 | 4.068 | 4.856 | 4.065 | 4.824 | 29265.9 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.433 | 1.828 | 1.431 | 1.825 | 5010.4 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.604 | 1.723 | 1.600 | 1.719 | 9010.4 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.889 | 3.301 | 2.886 | 3.298 | 9010.4 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.577 | 1.688 | 1.574 | 1.685 | 7515.4 |
| `equality` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 2.839 | 3.091 | 2.837 | 3.087 | 7515.4 |
| `equality` | `positive` | 10.00% | `BitsetHNSW` | 0.986 | 3.234 | 3.962 | 3.231 | 3.959 | 17902.9 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 2.920 | 3.603 | 2.912 | 3.600 | 12509.5 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.044 | 3.272 | 3.040 | 3.267 | 16509.5 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.044 | 7.376 | 6.040 | 7.372 | 16509.5 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.515 | 3.666 | 3.511 | 3.663 | 18035.5 |
| `equality` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 6.391 | 6.938 | 6.388 | 6.935 | 18035.5 |
| `equality` | `positive` | 25.00% | `BitsetHNSW` | 0.970 | 2.993 | 3.302 | 2.990 | 3.299 | 7672.1 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 4.067 | 4.923 | 4.058 | 4.920 | 25011.5 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 3.808 | 3.994 | 3.805 | 3.990 | 29011.5 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.730 | 9.896 | 9.727 | 9.886 | 29011.5 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.996 | 4.435 | 4.670 | 4.432 | 4.666 | 30884.1 |
| `equality` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 9.985 | 10.209 | 9.979 | 10.200 | 30884.1 |
| `equality` | `positive` | 50.00% | `BitsetHNSW` | 0.980 | 2.910 | 3.074 | 2.907 | 3.070 | 3825.5 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.100 | 0.028 | 0.099 | 22.0 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.025 | 0.074 | 0.025 | 0.074 | 22.0 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.024 | 0.087 | 0.024 | 0.086 | 22.0 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.028 | 0.082 | 0.028 | 0.081 | 22.0 |
| `equality` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.028 | 0.097 | 0.028 | 0.092 | 22.0 |
| `equality` | `adversarial` | 0.05% | `BitsetHNSW` | 1.000 | 8.137 | 9.396 | 8.136 | 9.394 | 50078.0 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.047 | 0.116 | 0.047 | 0.115 | 49.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.048 | 0.103 | 0.047 | 0.102 | 49.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.047 | 0.125 | 0.047 | 0.124 | 49.7 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.049 | 0.063 | 0.049 | 0.062 | 49.7 |
| `equality` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.050 | 0.056 | 0.050 | 0.056 | 49.7 |
| `equality` | `adversarial` | 0.10% | `BitsetHNSW` | 1.000 | 8.036 | 9.474 | 8.034 | 9.466 | 50078.0 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.193 | 0.207 | 0.193 | 0.206 | 250.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.194 | 0.234 | 0.194 | 0.233 | 500.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.259 | 0.340 | 0.259 | 0.339 | 500.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.192 | 0.248 | 0.192 | 0.248 | 250.0 |
| `equality` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.194 | 0.248 | 0.194 | 0.248 | 250.0 |
| `equality` | `adversarial` | 0.50% | `BitsetHNSW` | 0.998 | 7.159 | 7.949 | 7.157 | 7.946 | 49421.9 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.419 | 0.687 | 0.417 | 0.525 | 500.5 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.420 | 0.445 | 0.418 | 0.444 | 1001.0 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.558 | 0.689 | 0.557 | 0.688 | 1001.0 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.408 | 0.484 | 0.407 | 0.482 | 500.5 |
| `equality` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.414 | 0.495 | 0.413 | 0.494 | 500.5 |
| `equality` | `adversarial` | 1.00% | `BitsetHNSW` | 0.996 | 6.377 | 8.632 | 6.375 | 8.629 | 46856.2 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.576 | 1.628 | 1.574 | 1.625 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.603 | 1.656 | 1.600 | 1.654 | 5004.2 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.271 | 2.447 | 2.268 | 2.444 | 5004.2 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.590 | 1.722 | 1.587 | 1.675 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 1.576 | 1.657 | 1.573 | 1.655 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `BitsetHNSW` | 0.992 | 5.297 | 6.614 | 5.294 | 6.611 | 32012.8 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.608 | 2.754 | 2.605 | 2.752 | 5004.4 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.791 | 3.149 | 2.789 | 3.146 | 9004.4 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.064 | 5.708 | 4.061 | 5.705 | 9004.4 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.768 | 3.202 | 2.765 | 3.199 | 7506.4 |
| `equality` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 4.014 | 4.847 | 4.011 | 4.844 | 7506.4 |
| `equality` | `adversarial` | 10.00% | `BitsetHNSW` | 0.984 | 4.571 | 5.436 | 4.568 | 5.433 | 19606.6 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 3.614 | 3.703 | 3.611 | 3.699 | 12510.1 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 3.727 | 3.865 | 3.724 | 3.862 | 16510.1 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.726 | 6.974 | 6.723 | 6.971 | 16510.1 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.224 | 4.436 | 4.220 | 4.432 | 18062.1 |
| `equality` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 7.110 | 7.272 | 7.101 | 7.269 | 18062.1 |
| `equality` | `adversarial` | 25.00% | `BitsetHNSW` | 0.992 | 3.813 | 4.132 | 3.810 | 4.130 | 8622.3 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 4.892 | 6.858 | 4.887 | 6.855 | 25016.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 4.661 | 5.290 | 4.658 | 5.286 | 29016.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.682 | 14.303 | 10.673 | 14.299 | 29016.3 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 5.321 | 5.653 | 5.317 | 5.650 | 30989.8 |
| `equality` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 10.827 | 11.113 | 10.820 | 10.997 | 30989.8 |
| `equality` | `adversarial` | 50.00% | `BitsetHNSW` | 0.984 | 3.838 | 4.046 | 3.836 | 4.043 | 4028.8 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.077 | 0.028 | 0.075 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.077 | 0.026 | 0.076 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.026 | 0.070 | 0.025 | 0.070 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.114 | 0.029 | 0.113 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.030 | 0.037 | 0.029 | 0.037 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BitsetHNSW` | 1.000 | 8.138 | 9.339 | 8.135 | 9.337 | 50078.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.031 | 0.159 | 0.030 | 0.158 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.030 | 0.080 | 0.029 | 0.079 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.030 | 0.074 | 0.029 | 0.073 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.033 | 0.118 | 0.033 | 0.117 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.033 | 0.038 | 0.033 | 0.037 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BitsetHNSW` | 1.000 | 8.067 | 8.945 | 8.063 | 8.943 | 50078.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.058 | 0.119 | 0.057 | 0.118 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.060 | 0.124 | 0.059 | 0.123 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.126 | 0.195 | 0.125 | 0.194 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.061 | 0.177 | 0.060 | 0.176 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.061 | 0.074 | 0.060 | 0.074 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.996 | 7.019 | 7.393 | 7.017 | 7.390 | 49327.7 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.105 | 0.174 | 0.105 | 0.167 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.114 | 0.182 | 0.113 | 0.181 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.255 | 0.334 | 0.254 | 0.333 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.113 | 0.228 | 0.112 | 0.223 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.112 | 0.134 | 0.111 | 0.132 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.994 | 6.154 | 7.384 | 6.152 | 7.381 | 46529.1 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.532 | 0.750 | 0.529 | 0.747 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.576 | 0.718 | 0.573 | 0.714 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.228 | 1.517 | 1.226 | 1.513 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.541 | 0.654 | 0.538 | 0.652 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.539 | 0.589 | 0.537 | 0.586 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.978 | 3.868 | 4.875 | 3.866 | 4.871 | 31138.7 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 0.974 | 1.133 | 0.971 | 1.130 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.156 | 1.266 | 1.152 | 1.262 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.408 | 2.720 | 2.405 | 2.716 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.996 | 1.127 | 1.365 | 1.124 | 1.361 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 2.369 | 2.436 | 2.366 | 2.433 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.978 | 2.836 | 3.674 | 2.834 | 3.671 | 19821.0 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 1.863 | 2.385 | 1.860 | 2.382 | 12500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 2.000 | 2.213 | 1.996 | 2.210 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.990 | 5.271 | 4.987 | 5.268 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 2.431 | 2.691 | 2.428 | 2.687 | 18054.7 |
| `range` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 5.286 | 5.544 | 5.283 | 5.540 | 18054.7 |
| `range` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.976 | 1.978 | 2.308 | 1.974 | 2.305 | 8631.7 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 3.274 | 4.083 | 3.266 | 4.079 | 25000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.984 | 3.032 | 3.221 | 3.027 | 3.217 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.011 | 9.177 | 9.007 | 9.173 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.998 | 3.724 | 4.066 | 3.720 | 4.060 | 30985.8 |
| `range` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 9.191 | 11.235 | 9.188 | 11.231 | 30985.8 |
| `range` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.978 | 2.171 | 2.958 | 2.166 | 2.953 | 4074.4 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.030 | 0.103 | 0.029 | 0.101 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.029 | 0.082 | 0.028 | 0.081 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.028 | 0.081 | 0.027 | 0.081 | 25.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.032 | 0.089 | 0.031 | 0.089 | 25.0 |
| `range` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.031 | 0.082 | 0.031 | 0.081 | 25.0 |
| `range` | `positive` | 0.05% | `BitsetHNSW` | 1.000 | 8.777 | 11.071 | 8.775 | 11.068 | 50078.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.033 | 0.120 | 0.033 | 0.118 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.033 | 0.097 | 0.032 | 0.096 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.032 | 0.082 | 0.031 | 0.081 | 50.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.035 | 0.087 | 0.034 | 0.086 | 50.0 |
| `range` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.035 | 0.101 | 0.035 | 0.100 | 50.0 |
| `range` | `positive` | 0.10% | `BitsetHNSW` | 1.000 | 8.124 | 9.037 | 8.122 | 9.033 | 50078.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.068 | 0.161 | 0.068 | 0.160 | 250.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.074 | 0.146 | 0.073 | 0.145 | 500.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.163 | 0.251 | 0.162 | 0.250 | 500.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.068 | 0.128 | 0.067 | 0.128 | 250.0 |
| `range` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.068 | 0.143 | 0.068 | 0.134 | 250.0 |
| `range` | `positive` | 0.50% | `BitsetHNSW` | 1.000 | 7.091 | 8.085 | 7.089 | 8.078 | 49309.8 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.130 | 0.260 | 0.130 | 0.258 | 500.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.140 | 0.232 | 0.138 | 0.230 | 1000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.316 | 0.459 | 0.315 | 0.457 | 1000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.125 | 0.204 | 0.124 | 0.203 | 500.0 |
| `range` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.125 | 0.196 | 0.123 | 0.195 | 500.0 |
| `range` | `positive` | 1.00% | `BitsetHNSW` | 0.992 | 6.108 | 6.629 | 6.106 | 6.627 | 46542.3 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.591 | 0.755 | 0.588 | 0.752 | 2500.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.584 | 0.700 | 0.581 | 0.697 | 5000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.315 | 1.506 | 1.313 | 1.503 | 5000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.548 | 0.630 | 0.545 | 0.627 | 2500.0 |
| `range` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.550 | 0.640 | 0.548 | 0.637 | 2500.0 |
| `range` | `positive` | 5.00% | `BitsetHNSW` | 0.994 | 3.860 | 4.378 | 3.857 | 4.375 | 30716.7 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.020 | 1.577 | 1.017 | 1.574 | 5000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.201 | 1.315 | 1.198 | 1.312 | 9000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.509 | 2.875 | 2.506 | 2.872 | 9000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.180 | 1.387 | 1.177 | 1.383 | 7500.0 |
| `range` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 2.419 | 2.519 | 2.416 | 2.516 | 7500.0 |
| `range` | `positive` | 10.00% | `BitsetHNSW` | 0.982 | 2.911 | 3.406 | 2.908 | 3.403 | 19278.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 1.897 | 2.613 | 1.894 | 2.610 | 12500.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 2.054 | 2.665 | 2.051 | 2.661 | 16500.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.081 | 8.688 | 5.077 | 8.683 | 16500.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 2.426 | 3.059 | 2.423 | 3.054 | 18040.4 |
| `range` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 5.394 | 8.239 | 5.390 | 8.235 | 18040.4 |
| `range` | `positive` | 25.00% | `BitsetHNSW` | 0.992 | 1.960 | 2.372 | 1.957 | 2.369 | 8203.3 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 3.244 | 4.246 | 3.241 | 4.241 | 25000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 2.979 | 3.503 | 2.976 | 3.493 | 29000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 8.914 | 9.124 | 8.911 | 9.121 | 29000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.998 | 3.526 | 3.795 | 3.523 | 3.792 | 30858.4 |
| `range` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 9.098 | 9.288 | 9.094 | 9.284 | 30858.4 |
| `range` | `positive` | 50.00% | `BitsetHNSW` | 0.986 | 2.068 | 2.346 | 2.064 | 2.337 | 3922.1 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.147 | 0.027 | 0.147 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.027 | 0.088 | 0.026 | 0.087 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.027 | 0.076 | 0.026 | 0.075 | 25.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.115 | 0.030 | 0.114 | 25.0 |
| `range` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.030 | 0.078 | 0.029 | 0.077 | 25.0 |
| `range` | `adversarial` | 0.05% | `BitsetHNSW` | 1.000 | 8.481 | 10.219 | 8.479 | 10.205 | 50078.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.032 | 0.122 | 0.031 | 0.121 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.032 | 0.047 | 0.032 | 0.046 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.030 | 0.050 | 0.030 | 0.049 | 50.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.085 | 0.033 | 0.084 | 50.0 |
| `range` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.034 | 0.085 | 0.033 | 0.085 | 50.0 |
| `range` | `adversarial` | 0.10% | `BitsetHNSW` | 1.000 | 8.820 | 10.828 | 8.813 | 10.825 | 50078.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.059 | 0.126 | 0.059 | 0.125 | 250.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.062 | 0.120 | 0.061 | 0.119 | 500.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.129 | 0.236 | 0.128 | 0.235 | 500.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.063 | 0.163 | 0.062 | 0.163 | 250.0 |
| `range` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.062 | 0.119 | 0.061 | 0.118 | 250.0 |
| `range` | `adversarial` | 0.50% | `BitsetHNSW` | 0.998 | 7.536 | 8.278 | 7.534 | 8.274 | 49335.1 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.112 | 0.239 | 0.111 | 0.237 | 500.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.121 | 0.214 | 0.120 | 0.212 | 1000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.266 | 0.427 | 0.265 | 0.424 | 1000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.116 | 0.290 | 0.115 | 0.287 | 500.0 |
| `range` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.118 | 0.212 | 0.117 | 0.209 | 500.0 |
| `range` | `adversarial` | 1.00% | `BitsetHNSW` | 0.996 | 6.474 | 7.952 | 6.472 | 7.944 | 46668.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.575 | 0.663 | 0.572 | 0.660 | 2500.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.575 | 0.729 | 0.573 | 0.726 | 5000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.278 | 1.574 | 1.275 | 1.571 | 5000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.555 | 0.679 | 0.552 | 0.676 | 2500.0 |
| `range` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.551 | 0.683 | 0.549 | 0.679 | 2500.0 |
| `range` | `adversarial` | 5.00% | `BitsetHNSW` | 0.986 | 4.248 | 5.690 | 4.246 | 5.687 | 31607.9 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 0.983 | 1.284 | 0.981 | 1.280 | 5000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.158 | 1.382 | 1.155 | 1.377 | 9000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.418 | 2.736 | 2.416 | 2.732 | 9000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.160 | 1.367 | 1.157 | 1.364 | 7500.0 |
| `range` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 2.431 | 2.628 | 2.428 | 2.625 | 7500.0 |
| `range` | `adversarial` | 10.00% | `BitsetHNSW` | 0.982 | 3.113 | 4.263 | 3.110 | 4.258 | 20492.9 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 1.916 | 3.035 | 1.913 | 2.577 | 12500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.994 | 2.026 | 2.269 | 2.023 | 2.266 | 16500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.006 | 5.266 | 5.001 | 5.262 | 16500.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.998 | 2.443 | 2.621 | 2.440 | 2.617 | 18051.5 |
| `range` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 5.326 | 5.565 | 5.323 | 5.562 | 18051.5 |
| `range` | `adversarial` | 25.00% | `BitsetHNSW` | 0.968 | 2.097 | 2.606 | 2.094 | 2.603 | 9185.5 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 3.214 | 4.549 | 3.211 | 4.544 | 25000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 2.992 | 3.218 | 2.989 | 3.214 | 29000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.114 | 11.924 | 9.109 | 11.920 | 29000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 3.569 | 3.824 | 3.566 | 3.820 | 30927.2 |
| `range` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 9.086 | 9.360 | 9.082 | 9.356 | 30927.2 |
| `range` | `adversarial` | 50.00% | `BitsetHNSW` | 0.978 | 2.084 | 2.432 | 2.081 | 2.428 | 4320.1 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.040 | 0.099 | 0.040 | 0.099 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.039 | 0.093 | 0.039 | 0.092 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.039 | 0.085 | 0.038 | 0.084 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.043 | 0.097 | 0.043 | 0.096 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.043 | 0.129 | 0.042 | 0.128 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BitsetHNSW` | 1.000 | 8.215 | 9.051 | 8.213 | 9.047 | 50078.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.049 | 0.069 | 0.049 | 0.068 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.046 | 0.061 | 0.045 | 0.061 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.046 | 0.056 | 0.045 | 0.056 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.049 | 0.100 | 0.049 | 0.099 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.049 | 0.108 | 0.049 | 0.108 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BitsetHNSW` | 1.000 | 8.153 | 9.404 | 8.147 | 9.401 | 50078.0 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.106 | 0.193 | 0.105 | 0.192 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.099 | 0.161 | 0.098 | 0.160 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.161 | 0.247 | 0.160 | 0.246 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.099 | 0.160 | 0.099 | 0.159 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.101 | 0.171 | 0.100 | 0.165 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.998 | 7.057 | 7.675 | 7.055 | 7.672 | 49386.8 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.238 | 0.279 | 0.237 | 0.275 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.250 | 0.283 | 0.248 | 0.281 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.458 | 0.569 | 0.456 | 0.567 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.239 | 0.333 | 0.238 | 0.331 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.239 | 0.331 | 0.237 | 0.329 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.996 | 5.644 | 7.300 | 5.642 | 7.296 | 43978.2 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.001 | 1.181 | 0.999 | 1.178 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.011 | 1.107 | 1.008 | 1.104 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.665 | 1.877 | 1.662 | 1.874 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.002 | 1.089 | 0.999 | 1.087 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 1.003 | 1.368 | 1.000 | 1.364 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.976 | 4.740 | 5.424 | 4.713 | 5.420 | 32086.7 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.029 | 2.309 | 2.026 | 2.306 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.166 | 2.319 | 2.164 | 2.316 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.479 | 3.690 | 3.476 | 3.686 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.194 | 2.394 | 2.190 | 2.391 | 7728.2 |
| `compound` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 3.470 | 3.742 | 3.467 | 3.739 | 7728.2 |
| `compound` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.972 | 3.986 | 4.712 | 3.983 | 4.709 | 19302.6 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 3.295 | 3.766 | 3.292 | 3.763 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.542 | 3.796 | 3.539 | 3.789 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.467 | 5.901 | 5.464 | 5.893 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.566 | 4.408 | 3.562 | 4.403 | 11423.4 |
| `compound` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 5.435 | 5.648 | 5.431 | 5.644 | 11423.4 |
| `compound` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.972 | 4.350 | 4.983 | 4.346 | 4.980 | 14021.7 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 5.340 | 6.063 | 5.337 | 6.060 | 17190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.994 | 5.285 | 5.404 | 5.282 | 5.400 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.444 | 9.680 | 9.440 | 9.671 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 5.825 | 6.059 | 5.822 | 6.056 | 23065.1 |
| `compound` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 13.547 | 18.829 | 13.542 | 18.824 | 23065.1 |
| `compound` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.976 | 8.303 | 9.250 | 8.298 | 9.245 | 6171.7 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.055 | 0.093 | 0.054 | 0.092 | 28.6 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.051 | 0.068 | 0.050 | 0.067 | 28.6 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.050 | 0.109 | 0.049 | 0.108 | 28.6 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.055 | 0.123 | 0.055 | 0.122 | 28.6 |
| `compound` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.054 | 0.094 | 0.054 | 0.093 | 28.6 |
| `compound` | `positive` | 0.05% | `BitsetHNSW` | 1.000 | 10.090 | 12.743 | 10.088 | 12.738 | 50078.0 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.075 | 0.189 | 0.074 | 0.188 | 58.5 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.085 | 0.219 | 0.084 | 0.218 | 65.5 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.081 | 0.189 | 0.081 | 0.188 | 65.5 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.086 | 0.163 | 0.086 | 0.162 | 58.5 |
| `compound` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.092 | 0.227 | 0.091 | 0.226 | 58.5 |
| `compound` | `positive` | 0.10% | `BitsetHNSW` | 1.000 | 9.401 | 11.820 | 9.399 | 11.817 | 50078.0 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.215 | 0.466 | 0.214 | 0.457 | 259.8 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.235 | 0.394 | 0.234 | 0.392 | 519.6 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.316 | 0.533 | 0.315 | 0.532 | 519.6 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.216 | 0.314 | 0.216 | 0.313 | 259.8 |
| `compound` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.221 | 0.360 | 0.220 | 0.359 | 259.8 |
| `compound` | `positive` | 0.50% | `BitsetHNSW` | 1.000 | 7.316 | 8.706 | 7.314 | 8.701 | 49245.0 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.415 | 0.572 | 0.414 | 0.571 | 465.0 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.421 | 0.511 | 0.420 | 0.509 | 930.1 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.573 | 0.781 | 0.572 | 0.780 | 930.1 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.410 | 0.516 | 0.409 | 0.515 | 465.0 |
| `compound` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.409 | 0.500 | 0.408 | 0.498 | 465.0 |
| `compound` | `positive` | 1.00% | `BitsetHNSW` | 0.988 | 6.633 | 7.712 | 6.630 | 7.709 | 47209.4 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.870 | 2.227 | 1.867 | 2.224 | 2737.7 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.929 | 2.720 | 1.927 | 2.716 | 5475.4 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.777 | 4.329 | 2.774 | 4.324 | 5475.4 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.864 | 2.043 | 1.861 | 2.041 | 2737.7 |
| `compound` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 1.859 | 2.065 | 1.853 | 2.062 | 2737.7 |
| `compound` | `positive` | 5.00% | `BitsetHNSW` | 0.984 | 5.169 | 5.748 | 5.166 | 5.745 | 29813.1 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 3.201 | 4.119 | 3.199 | 4.115 | 7105.7 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.530 | 3.834 | 3.527 | 3.831 | 11105.7 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.303 | 6.005 | 5.300 | 6.001 | 11105.7 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 3.572 | 3.897 | 3.568 | 3.893 | 10658.2 |
| `compound` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 5.354 | 5.984 | 5.352 | 5.981 | 10658.2 |
| `compound` | `positive` | 10.00% | `BitsetHNSW` | 0.980 | 4.589 | 5.397 | 4.586 | 5.390 | 14794.8 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 7.113 | 8.530 | 7.110 | 8.525 | 28932.4 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 6.789 | 7.244 | 6.786 | 7.241 | 32932.4 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 13.695 | 14.227 | 13.688 | 14.219 | 32932.4 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.998 | 7.208 | 8.411 | 7.205 | 8.406 | 34372.3 |
| `compound` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 14.297 | 24.989 | 14.289 | 24.985 | 34372.3 |
| `compound` | `positive` | 25.00% | `BitsetHNSW` | 0.984 | 6.410 | 7.762 | 6.405 | 7.758 | 3341.9 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 9.819 | 11.678 | 9.798 | 11.673 | 48342.6 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.982 | 8.310 | 8.748 | 8.306 | 8.744 | 52342.6 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 20.006 | 20.445 | 20.001 | 20.441 | 52342.6 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.998 | 8.732 | 9.196 | 8.729 | 9.192 | 52469.3 |
| `compound` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 19.871 | 20.291 | 19.867 | 20.282 | 52469.3 |
| `compound` | `positive` | 50.00% | `BitsetHNSW` | 0.992 | 6.755 | 7.105 | 6.749 | 7.101 | 2108.1 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.043 | 0.057 | 0.042 | 0.055 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.040 | 0.062 | 0.040 | 0.060 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.040 | 0.087 | 0.039 | 0.086 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.044 | 0.096 | 0.043 | 0.095 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.043 | 0.095 | 0.043 | 0.094 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BitsetHNSW` | 1.000 | 8.496 | 9.455 | 8.494 | 9.451 | 50078.0 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.050 | 0.124 | 0.049 | 0.122 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.046 | 0.107 | 0.046 | 0.106 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.046 | 0.148 | 0.045 | 0.147 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.050 | 0.101 | 0.049 | 0.101 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.050 | 0.103 | 0.050 | 0.102 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BitsetHNSW` | 1.000 | 8.389 | 9.332 | 8.387 | 9.329 | 50078.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.112 | 0.211 | 0.111 | 0.210 | 243.0 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.110 | 0.189 | 0.110 | 0.188 | 486.0 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.175 | 0.286 | 0.174 | 0.285 | 486.0 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.112 | 0.169 | 0.111 | 0.168 | 243.0 |
| `compound` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.108 | 0.166 | 0.107 | 0.165 | 243.0 |
| `compound` | `adversarial` | 0.50% | `BitsetHNSW` | 0.996 | 7.445 | 8.446 | 7.434 | 8.443 | 49381.0 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.195 | 0.319 | 0.194 | 0.318 | 442.8 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.198 | 0.285 | 0.197 | 0.283 | 885.5 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.322 | 0.471 | 0.320 | 0.470 | 885.5 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.192 | 0.270 | 0.191 | 0.269 | 442.8 |
| `compound` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.196 | 0.263 | 0.195 | 0.262 | 442.8 |
| `compound` | `adversarial` | 1.00% | `BitsetHNSW` | 0.998 | 6.652 | 7.978 | 6.649 | 7.975 | 47473.5 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.043 | 1.269 | 1.040 | 1.266 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.073 | 1.199 | 1.070 | 1.196 | 4485.5 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.670 | 1.948 | 1.667 | 1.945 | 4485.5 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.051 | 1.121 | 1.048 | 1.119 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 1.059 | 1.128 | 1.056 | 1.125 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `BitsetHNSW` | 0.986 | 5.023 | 6.360 | 5.020 | 6.357 | 33728.5 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 3.034 | 3.834 | 3.030 | 3.830 | 4482.6 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.043 | 3.761 | 3.040 | 3.756 | 8462.9 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.096 | 6.547 | 5.091 | 6.543 | 8462.9 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 3.335 | 3.745 | 3.331 | 3.740 | 6612.0 |
| `compound` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 5.409 | 6.312 | 5.404 | 6.308 | 6612.0 |
| `compound` | `adversarial` | 10.00% | `BitsetHNSW` | 0.986 | 5.172 | 6.489 | 5.163 | 6.485 | 22181.3 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 3.366 | 3.977 | 3.362 | 3.974 | 8057.6 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.539 | 3.948 | 3.532 | 3.945 | 12057.6 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.532 | 7.198 | 5.528 | 7.195 | 12057.6 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.516 | 4.156 | 3.513 | 4.153 | 12168.4 |
| `compound` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 5.480 | 6.591 | 5.476 | 6.586 | 12168.4 |
| `compound` | `adversarial` | 25.00% | `BitsetHNSW` | 0.976 | 4.285 | 5.602 | 4.282 | 5.590 | 13719.2 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 5.411 | 6.475 | 5.408 | 6.470 | 19587.7 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.982 | 5.385 | 5.735 | 5.382 | 5.731 | 23587.7 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.045 | 11.904 | 10.042 | 11.901 | 23587.7 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.998 | 5.934 | 6.460 | 5.931 | 6.456 | 25536.2 |
| `compound` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 10.196 | 12.044 | 10.193 | 12.041 | 25536.2 |
| `compound` | `adversarial` | 50.00% | `BitsetHNSW` | 0.968 | 4.754 | 5.181 | 4.751 | 5.177 | 5720.4 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 46/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 26/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 0/72 cells below 0.98 recall (worst 0.982).
- `UpfrontSQ4ExactSIMD`: ≤ ExactSIMD p50 in 16/72 cells; ≤ UpfrontQuantExactSIMD p50 in 15/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 15/72 cells; ≤ UpfrontQuantExactSIMD p50 in 29/72 cells; 0/72 cells below 0.98 recall (worst 0.996).
- `BudgetSQ4HNSW`: ≤ ExactSIMD p50 in 12/72 cells; ≤ UpfrontQuantExactSIMD p50 in 24/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BitsetHNSW`: ≤ ExactSIMD p50 in 10/72 cells; ≤ UpfrontQuantExactSIMD p50 in 13/72 cells; 14/72 cells below 0.98 recall (worst 0.968).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4431254 |
| `fp32_vectors` | 76800268 | 71129485 |
| `roaring_predicate_index` | 1968224 | 1315681 |
| `quant_1bit_sidecar` | 2400266 | 2400978 |
| `quant_sq4_sidecar` | 9603820 | 7278715 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 78768492 | 72445166 | 0.711 | 0.959 | 1.026 | 1.018 |
| `UpfrontQuantExactSIMD` | 81168758 | 74846144 | 0.733 | 0.991 | 1.057 | 1.052 |
| `UpfrontSQ4ExactSIMD` | 88372312 | 79723881 | 0.798 | 1.055 | 1.151 | 1.121 |
| `BudgetQuantHNSW` | 115170508 | 79277398 | 1.039 | 1.049 | 1.500 | 1.115 |
| `BudgetSQ4HNSW` | 122374062 | 84155135 | 1.104 | 1.114 | 1.593 | 1.183 |
| `BitsetHNSW` | 112770242 | 76876420 | 1.018 | 1.017 | 1.468 | 1.081 |

## Scaling `hard_intrinsic` N=100000

## Dataset `hard_intrinsic`

Measured on **N=100000**, **D=384**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **86.98s**, build CPU **86.96s**. Sidecar build wall/CPU **0.00s / 0.00s**. Unfiltered Recall@10 = **0.9900**. Exact-scan floor **8500**. BudgetQuant `r_hw=2.002`, `alpha_lat=0.125`. QuantGraph `r_hw=0.000`, `alpha_lat=0.000`, FP32 floor=True.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 3.438 | 4.050 | 3.435 | 4.046 | 3.479 | 11984.4 | 157609344 | 2.318 |
| `UpfrontQuantExactSIMD` | 0.998 | 0.980 | 3.094 | 3.403 | 3.091 | 3.400 | 3.113 | 14189.4 | 162409344 | 2.388 |
| `UpfrontSQ4ExactSIMD` | 1.000 | 1.000 | 6.179 | 6.946 | 6.175 | 7.059 | 6.237 | 14189.4 | 176812416 | 2.600 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 3.371 | 3.876 | 3.368 | 3.858 | 3.399 | 14362.7 | 230409344 | 1.130 |
| `BudgetSQ4HNSW` | 1.000 | 1.000 | 6.301 | 7.143 | 6.298 | 7.256 | 6.377 | 14362.7 | 244812416 | 1.341 |
| `BitsetHNSW` | 0.975 | 0.893 | 12.361 | 14.982 | 12.357 | 14.958 | 12.516 | 51386.9 | 225609344 | 1.059 |

Plain HNSW graph **68000000 bytes**, FP32 vectors **153600000 bytes**, 1-bit sidecar **4800000 bytes**, predicate index **4009344 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.034 | 0.101 | 0.033 | 0.100 | 55.1 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.030 | 0.036 | 0.030 | 0.035 | 57.3 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.029 | 0.059 | 0.029 | 0.058 | 57.3 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.043 | 0.034 | 0.042 | 55.1 |
| `equality` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.034 | 0.049 | 0.034 | 8.503 | 55.1 |
| `equality` | `uncorrelated` | 0.05% | `BitsetHNSW` | 1.000 | 22.533 | 25.861 | 22.524 | 25.855 | 99915.9 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.049 | 0.151 | 0.048 | 0.151 | 106.5 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.045 | 0.052 | 0.045 | 0.052 | 212.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.085 | 0.093 | 0.085 | 0.092 | 212.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.083 | 0.042 | 0.082 | 106.5 |
| `equality` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.043 | 0.076 | 0.042 | 0.075 | 106.5 |
| `equality` | `uncorrelated` | 0.10% | `BitsetHNSW` | 1.000 | 23.074 | 26.165 | 23.071 | 26.152 | 99830.5 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.163 | 0.205 | 0.162 | 0.204 | 505.3 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.160 | 0.286 | 0.159 | 0.285 | 1010.6 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.348 | 0.437 | 0.347 | 0.435 | 1010.6 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.143 | 0.223 | 0.142 | 0.222 | 505.3 |
| `equality` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.139 | 0.225 | 0.138 | 0.224 | 505.3 |
| `equality` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.980 | 14.187 | 17.974 | 14.183 | 17.970 | 84792.7 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.354 | 0.403 | 0.351 | 0.400 | 1004.9 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.347 | 0.461 | 0.344 | 0.458 | 2009.8 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.716 | 0.838 | 0.713 | 0.835 | 2009.8 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.321 | 0.407 | 0.319 | 0.404 | 1004.9 |
| `equality` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.306 | 0.352 | 0.304 | 0.350 | 1004.9 |
| `equality` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.977 | 14.401 | 15.908 | 14.388 | 15.897 | 69487.3 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 2.517 | 3.822 | 2.508 | 3.818 | 5005.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 2.752 | 4.226 | 2.748 | 4.222 | 9005.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.488 | 4.682 | 4.485 | 4.679 | 9005.5 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 2.385 | 2.519 | 2.382 | 2.515 | 7508.0 |
| `equality` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 4.045 | 4.220 | 4.042 | 4.216 | 7508.0 |
| `equality` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.987 | 6.999 | 8.367 | 6.996 | 8.364 | 33053.4 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 4.538 | 5.025 | 4.535 | 5.021 | 10004.2 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.993 | 4.423 | 4.581 | 4.420 | 4.569 | 14004.2 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.321 | 8.080 | 7.317 | 8.076 | 14004.2 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.993 | 4.654 | 5.035 | 4.650 | 5.031 | 15139.1 |
| `equality` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 7.581 | 8.227 | 7.578 | 8.224 | 15139.1 |
| `equality` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.960 | 5.913 | 6.943 | 5.910 | 6.916 | 17217.6 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 7.951 | 9.058 | 7.943 | 9.054 | 25004.5 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 7.090 | 7.868 | 7.075 | 7.856 | 29004.5 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 13.684 | 13.951 | 13.673 | 13.947 | 29004.5 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 8.162 | 8.545 | 8.159 | 8.524 | 31369.8 |
| `equality` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 14.356 | 14.862 | 14.352 | 14.858 | 31369.8 |
| `equality` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.980 | 6.421 | 11.139 | 6.417 | 11.135 | 5469.3 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 13.990 | 15.539 | 13.986 | 15.535 | 50004.3 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 10.664 | 12.109 | 10.660 | 12.103 | 54004.3 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 23.566 | 24.174 | 23.562 | 24.147 | 54004.3 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.997 | 11.419 | 12.439 | 11.414 | 12.434 | 55238.0 |
| `equality` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 24.015 | 24.933 | 24.012 | 24.905 | 55238.0 |
| `equality` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.983 | 8.623 | 9.300 | 8.619 | 9.291 | 2364.5 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.032 | 0.040 | 0.032 | 0.038 | 50.8 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.032 | 0.132 | 0.031 | 0.131 | 50.8 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.030 | 0.114 | 0.030 | 8.588 | 50.8 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.108 | 0.034 | 0.107 | 50.8 |
| `equality` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.035 | 0.040 | 0.034 | 0.039 | 50.8 |
| `equality` | `positive` | 0.05% | `BitsetHNSW` | 1.000 | 22.391 | 25.275 | 22.387 | 25.267 | 99915.9 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.043 | 0.053 | 0.042 | 0.053 | 108.0 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.045 | 0.053 | 0.044 | 0.053 | 216.0 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.087 | 0.111 | 0.086 | 0.110 | 216.0 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.043 | 0.051 | 0.043 | 0.050 | 108.0 |
| `equality` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.042 | 0.063 | 0.042 | 0.062 | 108.0 |
| `equality` | `positive` | 0.10% | `BitsetHNSW` | 0.997 | 20.285 | 24.559 | 20.281 | 24.553 | 99786.2 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.155 | 0.185 | 0.154 | 0.184 | 508.1 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.158 | 0.199 | 0.157 | 0.194 | 1016.3 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.346 | 0.390 | 0.345 | 0.389 | 1016.3 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.142 | 0.162 | 0.141 | 0.161 | 508.1 |
| `equality` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.139 | 0.225 | 0.138 | 0.224 | 508.1 |
| `equality` | `positive` | 0.50% | `BitsetHNSW` | 0.973 | 13.246 | 15.579 | 13.243 | 15.576 | 81614.1 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.318 | 0.486 | 0.316 | 0.484 | 1008.6 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.312 | 0.409 | 0.310 | 0.407 | 2017.1 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.664 | 0.694 | 0.662 | 0.691 | 2017.1 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.284 | 0.305 | 0.282 | 0.304 | 1008.6 |
| `equality` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.279 | 0.321 | 0.277 | 0.318 | 1008.6 |
| `equality` | `positive` | 1.00% | `BitsetHNSW` | 0.983 | 9.419 | 11.027 | 9.416 | 11.025 | 64770.9 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.754 | 2.086 | 1.750 | 2.083 | 5007.1 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.888 | 1.983 | 1.886 | 1.980 | 9007.1 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.342 | 3.726 | 3.339 | 3.723 | 9007.1 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 0.997 | 1.863 | 1.977 | 1.861 | 1.974 | 7510.4 |
| `equality` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 3.201 | 3.443 | 3.198 | 3.440 | 7510.4 |
| `equality` | `positive` | 5.00% | `BitsetHNSW` | 0.963 | 5.303 | 6.824 | 5.300 | 6.821 | 29919.3 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 3.597 | 4.217 | 3.594 | 4.213 | 10010.0 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.715 | 3.950 | 3.712 | 3.946 | 14010.0 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.296 | 6.887 | 6.294 | 6.884 | 14010.0 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 4.146 | 4.333 | 4.142 | 4.329 | 15139.4 |
| `equality` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 6.610 | 7.239 | 6.607 | 7.235 | 15139.4 |
| `equality` | `positive` | 10.00% | `BitsetHNSW` | 0.970 | 5.178 | 5.889 | 5.175 | 5.886 | 15027.2 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 7.453 | 10.059 | 7.444 | 10.056 | 25006.9 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 7.042 | 7.386 | 7.039 | 7.382 | 29006.9 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 14.094 | 14.885 | 14.090 | 14.881 | 29006.9 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.883 | 8.457 | 7.880 | 8.453 | 31326.9 |
| `equality` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 14.307 | 22.128 | 14.303 | 22.124 | 31326.9 |
| `equality` | `positive` | 25.00% | `BitsetHNSW` | 0.980 | 6.476 | 6.821 | 6.473 | 6.815 | 4582.1 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 10.739 | 13.297 | 10.736 | 13.285 | 50011.2 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.997 | 8.818 | 9.152 | 8.815 | 9.148 | 54011.2 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 21.492 | 22.014 | 21.483 | 22.010 | 54011.2 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 9.707 | 10.507 | 9.704 | 10.504 | 55143.4 |
| `equality` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 22.126 | 22.653 | 22.123 | 22.649 | 55143.4 |
| `equality` | `positive` | 50.00% | `BitsetHNSW` | 0.983 | 7.335 | 7.651 | 7.332 | 7.644 | 2234.4 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.051 | 0.060 | 0.050 | 0.058 | 49.3 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.051 | 0.160 | 0.051 | 0.159 | 49.3 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.051 | 0.103 | 0.051 | 0.102 | 49.3 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.055 | 0.118 | 0.054 | 0.118 | 49.3 |
| `equality` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.055 | 0.122 | 0.055 | 0.121 | 49.3 |
| `equality` | `adversarial` | 0.05% | `BitsetHNSW` | 0.997 | 18.717 | 25.044 | 18.714 | 25.038 | 99915.9 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.083 | 0.096 | 0.083 | 0.094 | 100.5 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.085 | 0.172 | 0.085 | 0.171 | 200.9 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.111 | 0.191 | 0.111 | 0.190 | 200.9 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.088 | 0.158 | 0.087 | 0.157 | 100.5 |
| `equality` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.087 | 0.099 | 0.086 | 0.099 | 100.5 |
| `equality` | `adversarial` | 0.10% | `BitsetHNSW` | 1.000 | 18.268 | 22.107 | 18.264 | 22.100 | 99905.1 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.436 | 0.481 | 0.435 | 0.473 | 500.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.453 | 0.558 | 0.451 | 0.557 | 1000.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.595 | 0.690 | 0.594 | 0.688 | 1000.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.456 | 0.535 | 0.455 | 0.533 | 500.0 |
| `equality` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.451 | 0.492 | 0.449 | 0.490 | 500.0 |
| `equality` | `adversarial` | 0.50% | `BitsetHNSW` | 0.983 | 14.538 | 17.397 | 14.536 | 17.022 | 86165.5 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.878 | 0.930 | 0.876 | 0.925 | 1000.6 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.896 | 0.992 | 0.893 | 0.990 | 2001.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.177 | 1.300 | 1.175 | 1.297 | 2001.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.890 | 0.978 | 0.888 | 0.975 | 1000.6 |
| `equality` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.886 | 0.927 | 0.884 | 0.925 | 1000.6 |
| `equality` | `adversarial` | 1.00% | `BitsetHNSW` | 0.953 | 10.752 | 13.701 | 10.749 | 13.698 | 68574.0 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 3.812 | 3.970 | 3.809 | 3.967 | 5002.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.046 | 6.415 | 4.043 | 6.411 | 9002.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.389 | 7.706 | 6.384 | 7.701 | 9002.1 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.997 | 4.974 | 6.891 | 4.970 | 6.888 | 7502.9 |
| `equality` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 6.609 | 9.678 | 6.606 | 9.674 | 7502.9 |
| `equality` | `adversarial` | 5.00% | `BitsetHNSW` | 0.957 | 11.137 | 15.691 | 11.133 | 15.686 | 33064.2 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 6.200 | 6.878 | 6.197 | 6.874 | 10004.5 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 6.424 | 6.623 | 6.420 | 6.619 | 14004.5 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 8.972 | 10.908 | 8.969 | 10.903 | 14004.5 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 6.783 | 7.749 | 6.779 | 7.744 | 15140.8 |
| `equality` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 9.341 | 10.503 | 9.337 | 10.499 | 15140.8 |
| `equality` | `adversarial` | 10.00% | `BitsetHNSW` | 0.980 | 8.835 | 10.365 | 8.832 | 10.361 | 16998.2 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 8.798 | 9.395 | 8.794 | 9.389 | 25011.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 8.524 | 8.976 | 8.520 | 8.971 | 29011.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 14.949 | 15.336 | 14.945 | 15.332 | 29011.7 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 9.518 | 9.954 | 9.514 | 9.950 | 31370.4 |
| `equality` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 16.033 | 16.230 | 16.029 | 16.227 | 31370.4 |
| `equality` | `adversarial` | 25.00% | `BitsetHNSW` | 0.987 | 8.392 | 12.199 | 8.388 | 12.195 | 5627.9 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 12.890 | 15.828 | 12.887 | 15.818 | 50002.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.997 | 10.788 | 13.029 | 10.785 | 13.026 | 54002.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 23.253 | 25.713 | 23.250 | 25.703 | 54002.3 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 12.296 | 18.399 | 12.292 | 18.394 | 55227.3 |
| `equality` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 24.482 | 35.744 | 24.478 | 35.736 | 55227.3 |
| `equality` | `adversarial` | 50.00% | `BitsetHNSW` | 0.990 | 10.651 | 15.105 | 10.646 | 15.100 | 2350.3 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.034 | 0.148 | 0.033 | 0.147 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.031 | 0.098 | 0.031 | 0.097 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.032 | 0.096 | 0.032 | 0.096 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.035 | 0.040 | 0.035 | 0.039 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.036 | 0.104 | 0.035 | 0.103 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `BitsetHNSW` | 1.000 | 30.493 | 38.794 | 30.482 | 38.787 | 99915.9 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.039 | 0.061 | 0.038 | 0.058 | 100.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.040 | 0.120 | 0.039 | 0.119 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.065 | 0.088 | 0.064 | 0.088 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.051 | 0.060 | 0.050 | 0.059 | 100.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.058 | 0.077 | 0.058 | 0.076 | 100.0 |
| `range` | `uncorrelated` | 0.10% | `BitsetHNSW` | 0.997 | 29.312 | 31.402 | 29.305 | 31.396 | 99909.1 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.108 | 0.140 | 0.107 | 0.138 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.114 | 0.142 | 0.113 | 0.141 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.266 | 0.451 | 0.264 | 0.449 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.109 | 0.206 | 0.108 | 0.205 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.116 | 0.202 | 0.115 | 0.201 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.980 | 17.567 | 21.753 | 17.558 | 21.748 | 85901.6 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.222 | 0.275 | 0.220 | 0.272 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.238 | 0.285 | 0.236 | 0.283 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.518 | 0.648 | 0.516 | 0.646 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.230 | 0.254 | 0.228 | 0.251 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.233 | 0.339 | 0.231 | 0.337 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.943 | 10.913 | 13.426 | 10.910 | 13.422 | 68798.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.041 | 1.336 | 1.038 | 1.333 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.254 | 1.373 | 1.251 | 1.370 | 9000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.556 | 3.567 | 2.553 | 3.555 | 9000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 1.220 | 1.343 | 1.217 | 1.340 | 7500.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 2.523 | 3.013 | 2.517 | 3.010 | 7500.0 |
| `range` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.970 | 5.577 | 6.773 | 5.573 | 6.770 | 33850.2 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.881 | 2.492 | 1.878 | 2.488 | 10000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 2.079 | 2.257 | 2.076 | 2.253 | 14000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.605 | 5.995 | 4.602 | 5.991 | 14000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 2.478 | 2.692 | 2.474 | 2.689 | 15129.8 |
| `range` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 4.968 | 5.771 | 4.965 | 5.767 | 15129.8 |
| `range` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.960 | 3.863 | 4.482 | 3.860 | 4.478 | 17295.4 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 3.839 | 5.286 | 3.835 | 5.283 | 25000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 3.508 | 3.768 | 3.504 | 3.764 | 29000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.610 | 14.554 | 9.607 | 14.550 | 29000.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.246 | 4.535 | 4.242 | 4.532 | 31365.1 |
| `range` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 10.481 | 11.084 | 10.454 | 11.080 | 31365.1 |
| `range` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.980 | 2.950 | 3.418 | 2.945 | 3.414 | 5119.6 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 6.793 | 9.620 | 6.790 | 9.614 | 50000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.993 | 5.343 | 6.758 | 5.339 | 6.753 | 54000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 17.586 | 17.777 | 17.582 | 17.769 | 54000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 6.057 | 6.531 | 6.053 | 6.526 | 55199.4 |
| `range` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 18.024 | 18.273 | 18.021 | 18.263 | 55199.4 |
| `range` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.977 | 3.747 | 3.956 | 3.743 | 3.945 | 2302.2 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.036 | 0.155 | 0.035 | 0.153 | 50.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.034 | 0.128 | 0.034 | 0.127 | 50.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.034 | 0.104 | 0.033 | 0.103 | 50.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.038 | 0.050 | 0.038 | 0.050 | 50.0 |
| `range` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.038 | 0.043 | 0.037 | 0.042 | 50.0 |
| `range` | `positive` | 0.05% | `BitsetHNSW` | 1.000 | 19.692 | 23.722 | 19.689 | 23.717 | 99915.9 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.044 | 0.065 | 0.043 | 0.064 | 100.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.046 | 0.060 | 0.046 | 0.059 | 200.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.085 | 0.096 | 0.084 | 0.095 | 200.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.047 | 0.155 | 0.046 | 0.154 | 100.0 |
| `range` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.047 | 0.124 | 0.046 | 0.123 | 100.0 |
| `range` | `positive` | 0.10% | `BitsetHNSW` | 1.000 | 22.035 | 24.837 | 22.032 | 24.823 | 99899.1 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.138 | 0.270 | 0.137 | 0.268 | 500.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.147 | 0.159 | 0.146 | 0.158 | 1000.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.331 | 0.355 | 0.330 | 0.353 | 1000.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.130 | 0.143 | 0.129 | 0.142 | 500.0 |
| `range` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.132 | 0.224 | 0.131 | 0.223 | 500.0 |
| `range` | `positive` | 0.50% | `BitsetHNSW` | 0.980 | 13.945 | 15.778 | 13.942 | 15.775 | 84542.4 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.278 | 0.300 | 0.276 | 0.298 | 1000.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.284 | 0.310 | 0.282 | 0.308 | 2000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.637 | 0.732 | 0.635 | 0.729 | 2000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.254 | 0.335 | 0.252 | 0.333 | 1000.0 |
| `range` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.250 | 0.336 | 0.247 | 0.334 | 1000.0 |
| `range` | `positive` | 1.00% | `BitsetHNSW` | 0.963 | 9.867 | 11.986 | 9.864 | 11.983 | 67291.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.326 | 1.461 | 1.323 | 1.458 | 5000.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.374 | 1.560 | 1.371 | 1.545 | 9000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.937 | 3.229 | 2.934 | 3.226 | 9000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.279 | 1.439 | 1.276 | 1.436 | 7500.0 |
| `range` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 2.832 | 3.111 | 2.829 | 3.108 | 7500.0 |
| `range` | `positive` | 5.00% | `BitsetHNSW` | 0.977 | 5.015 | 6.256 | 5.011 | 6.253 | 30129.3 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 2.250 | 2.875 | 2.247 | 2.872 | 10000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.149 | 2.410 | 2.146 | 2.407 | 14000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.854 | 5.498 | 4.851 | 5.495 | 14000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.433 | 2.748 | 2.429 | 2.744 | 15126.9 |
| `range` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 5.021 | 5.576 | 5.013 | 5.573 | 15126.9 |
| `range` | `positive` | 10.00% | `BitsetHNSW` | 0.980 | 3.079 | 3.998 | 3.076 | 3.994 | 15495.2 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 3.985 | 5.700 | 3.981 | 5.696 | 25000.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 3.509 | 3.870 | 3.497 | 3.866 | 29000.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.739 | 10.324 | 9.736 | 10.320 | 29000.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.157 | 4.646 | 4.153 | 4.642 | 31293.6 |
| `range` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 10.166 | 10.736 | 10.162 | 10.732 | 31293.6 |
| `range` | `positive` | 25.00% | `BitsetHNSW` | 0.990 | 2.647 | 3.080 | 2.644 | 3.076 | 4374.4 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 6.703 | 9.655 | 6.700 | 9.651 | 50000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 5.282 | 5.663 | 5.278 | 5.660 | 54000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 17.770 | 27.491 | 17.765 | 27.486 | 54000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 5.810 | 6.392 | 5.806 | 6.388 | 55071.3 |
| `range` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 17.935 | 18.412 | 17.927 | 18.408 | 55071.3 |
| `range` | `positive` | 50.00% | `BitsetHNSW` | 0.993 | 3.749 | 4.039 | 3.746 | 4.036 | 2123.7 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.031 | 0.046 | 0.031 | 0.044 | 50.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.034 | 0.041 | 0.033 | 0.040 | 50.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.031 | 0.036 | 0.031 | 0.035 | 50.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.036 | 0.056 | 0.035 | 0.056 | 50.0 |
| `range` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.035 | 0.105 | 0.035 | 0.104 | 50.0 |
| `range` | `adversarial` | 0.05% | `BitsetHNSW` | 1.000 | 22.144 | 24.885 | 22.139 | 24.873 | 99915.9 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.039 | 0.152 | 0.038 | 0.150 | 100.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.040 | 0.108 | 0.039 | 0.108 | 200.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.064 | 0.090 | 0.063 | 0.089 | 200.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.041 | 0.049 | 0.041 | 0.048 | 100.0 |
| `range` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.042 | 0.125 | 0.041 | 0.125 | 100.0 |
| `range` | `adversarial` | 0.10% | `BitsetHNSW` | 1.000 | 22.522 | 24.849 | 22.518 | 24.839 | 99908.2 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.115 | 0.234 | 0.114 | 0.233 | 500.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.128 | 0.216 | 0.127 | 0.215 | 1000.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.267 | 0.337 | 0.266 | 0.336 | 1000.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.123 | 0.136 | 0.122 | 0.135 | 500.0 |
| `range` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.123 | 0.143 | 0.122 | 0.141 | 500.0 |
| `range` | `adversarial` | 0.50% | `BitsetHNSW` | 0.967 | 19.227 | 25.309 | 19.222 | 25.304 | 85382.1 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.236 | 0.285 | 0.234 | 0.282 | 1000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.250 | 0.279 | 0.248 | 0.277 | 2000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.575 | 0.704 | 0.573 | 0.702 | 2000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.245 | 0.331 | 0.243 | 0.329 | 1000.0 |
| `range` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.244 | 0.329 | 0.242 | 0.327 | 1000.0 |
| `range` | `adversarial` | 1.00% | `BitsetHNSW` | 0.917 | 11.651 | 16.725 | 11.648 | 16.720 | 70243.3 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.043 | 1.344 | 1.040 | 1.341 | 5000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.252 | 1.439 | 1.249 | 1.435 | 9000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.565 | 3.211 | 2.562 | 3.208 | 9000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.990 | 1.213 | 1.412 | 1.210 | 1.409 | 7500.0 |
| `range` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 2.506 | 2.793 | 2.503 | 2.790 | 7500.0 |
| `range` | `adversarial` | 5.00% | `BitsetHNSW` | 0.930 | 5.763 | 11.056 | 5.754 | 11.052 | 36022.2 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 1.889 | 2.615 | 1.886 | 2.612 | 10000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.100 | 2.367 | 2.097 | 2.363 | 14000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.866 | 5.633 | 4.862 | 5.629 | 14000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.556 | 3.621 | 2.553 | 3.617 | 15140.2 |
| `range` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 5.682 | 6.830 | 5.679 | 6.824 | 15140.2 |
| `range` | `adversarial` | 10.00% | `BitsetHNSW` | 0.893 | 4.896 | 8.808 | 4.892 | 8.805 | 19798.5 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 4.683 | 6.437 | 4.680 | 6.433 | 25000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 3.717 | 4.011 | 3.713 | 4.007 | 29000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.111 | 10.514 | 10.108 | 10.510 | 29000.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.283 | 4.803 | 4.280 | 4.799 | 31333.7 |
| `range` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 10.758 | 11.160 | 10.755 | 11.157 | 31333.7 |
| `range` | `adversarial` | 25.00% | `BitsetHNSW` | 0.963 | 2.997 | 4.219 | 2.993 | 4.215 | 7143.3 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 7.888 | 9.771 | 7.884 | 9.767 | 50000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.983 | 5.676 | 5.910 | 5.673 | 5.900 | 54000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 17.672 | 17.879 | 17.668 | 17.875 | 54000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.997 | 5.935 | 6.445 | 5.931 | 6.442 | 55567.7 |
| `range` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 18.129 | 18.922 | 18.126 | 18.883 | 55567.7 |
| `range` | `adversarial` | 50.00% | `BitsetHNSW` | 0.967 | 3.876 | 4.247 | 3.873 | 4.244 | 2950.5 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.054 | 0.095 | 0.053 | 0.094 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.050 | 0.149 | 0.049 | 0.148 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.049 | 0.122 | 0.049 | 0.121 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.164 | 0.053 | 0.163 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.056 | 0.131 | 0.055 | 0.130 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `BitsetHNSW` | 1.000 | 20.032 | 24.248 | 20.029 | 24.239 | 99915.9 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.067 | 0.082 | 0.066 | 0.079 | 115.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.064 | 0.149 | 0.064 | 0.148 | 230.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.089 | 0.155 | 0.089 | 0.155 | 230.1 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.066 | 0.143 | 0.065 | 0.142 | 115.1 |
| `compound` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.065 | 0.081 | 0.065 | 0.080 | 115.1 |
| `compound` | `uncorrelated` | 0.10% | `BitsetHNSW` | 1.000 | 18.368 | 22.725 | 18.361 | 22.721 | 99714.6 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.279 | 0.328 | 0.277 | 0.324 | 827.4 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.293 | 0.417 | 0.291 | 0.415 | 1654.9 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.538 | 0.644 | 0.536 | 0.641 | 1654.9 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.293 | 0.386 | 0.291 | 0.384 | 827.4 |
| `compound` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.290 | 0.324 | 0.288 | 0.322 | 827.4 |
| `compound` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.953 | 10.370 | 15.400 | 10.367 | 15.396 | 73475.6 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.404 | 0.469 | 0.402 | 0.466 | 980.2 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.416 | 0.531 | 0.414 | 0.529 | 1960.5 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.708 | 0.807 | 0.706 | 0.805 | 1960.5 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.427 | 0.520 | 0.425 | 0.518 | 980.2 |
| `compound` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.415 | 0.472 | 0.412 | 0.469 | 980.2 |
| `compound` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.967 | 10.000 | 12.563 | 9.997 | 12.559 | 69586.6 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 2.141 | 2.256 | 2.137 | 2.251 | 4675.3 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.281 | 2.476 | 2.277 | 2.473 | 8675.3 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.560 | 3.928 | 3.557 | 3.925 | 8675.3 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 2.313 | 2.460 | 2.309 | 2.457 | 7012.8 |
| `compound` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 3.544 | 4.321 | 3.540 | 4.317 | 7012.8 |
| `compound` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.957 | 7.315 | 8.827 | 7.312 | 8.824 | 35241.7 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 4.571 | 5.082 | 4.568 | 5.078 | 10408.0 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 4.709 | 4.999 | 4.705 | 4.995 | 14408.0 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.400 | 8.034 | 7.392 | 8.029 | 14408.0 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 5.135 | 5.397 | 5.126 | 5.393 | 15580.7 |
| `compound` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 7.709 | 8.238 | 7.700 | 8.234 | 15580.7 |
| `compound` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.963 | 6.780 | 7.923 | 6.777 | 7.919 | 16875.7 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 8.298 | 8.879 | 8.291 | 8.875 | 15251.0 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 8.228 | 8.463 | 8.224 | 8.458 | 19251.0 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.172 | 12.934 | 12.168 | 12.923 | 19251.0 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 8.964 | 9.499 | 8.961 | 9.495 | 20874.9 |
| `compound` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 13.044 | 14.689 | 13.041 | 14.685 | 20874.9 |
| `compound` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.970 | 9.184 | 9.717 | 9.181 | 9.713 | 10793.8 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 13.184 | 13.932 | 13.181 | 13.926 | 34422.5 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.993 | 12.258 | 12.588 | 12.254 | 12.584 | 38422.5 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 22.506 | 22.821 | 22.501 | 22.815 | 38422.5 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 14.682 | 15.463 | 14.677 | 15.431 | 40688.1 |
| `compound` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 22.862 | 23.391 | 22.858 | 23.387 | 40688.1 |
| `compound` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.980 | 12.164 | 12.540 | 12.160 | 12.536 | 3459.1 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.079 | 0.094 | 0.078 | 0.092 | 57.9 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.073 | 0.192 | 0.072 | 0.192 | 65.0 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.072 | 0.160 | 0.071 | 0.159 | 65.0 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.076 | 0.151 | 0.075 | 0.151 | 57.9 |
| `compound` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.075 | 0.095 | 0.074 | 0.095 | 57.9 |
| `compound` | `positive` | 0.05% | `BitsetHNSW` | 0.997 | 24.495 | 27.198 | 24.491 | 27.173 | 99915.9 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.120 | 0.162 | 0.119 | 0.161 | 116.4 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.117 | 0.228 | 0.116 | 0.227 | 232.9 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.157 | 0.234 | 0.157 | 0.233 | 232.9 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.114 | 0.192 | 0.114 | 0.191 | 116.4 |
| `compound` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.113 | 0.126 | 0.112 | 0.125 | 116.4 |
| `compound` | `positive` | 0.10% | `BitsetHNSW` | 0.990 | 19.969 | 24.492 | 19.966 | 24.487 | 99644.8 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.470 | 0.631 | 0.467 | 0.628 | 546.2 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.459 | 0.630 | 0.458 | 0.628 | 1092.5 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.629 | 0.975 | 0.628 | 0.972 | 1092.5 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.444 | 0.607 | 0.443 | 0.605 | 546.2 |
| `compound` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.440 | 0.565 | 0.439 | 0.563 | 546.2 |
| `compound` | `positive` | 0.50% | `BitsetHNSW` | 0.987 | 13.098 | 17.050 | 13.090 | 17.047 | 84121.7 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.940 | 0.999 | 0.938 | 0.997 | 974.3 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.927 | 1.050 | 0.924 | 1.048 | 1948.7 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.251 | 1.381 | 1.248 | 1.378 | 1948.7 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.894 | 1.029 | 0.892 | 1.026 | 974.3 |
| `compound` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.893 | 0.952 | 0.892 | 0.950 | 974.3 |
| `compound` | `positive` | 1.00% | `BitsetHNSW` | 0.977 | 10.689 | 12.408 | 10.686 | 12.404 | 68702.1 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 4.326 | 4.820 | 4.323 | 4.817 | 5586.7 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.471 | 4.686 | 4.468 | 4.683 | 9586.7 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.134 | 6.597 | 6.131 | 6.593 | 9586.7 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.452 | 4.670 | 4.449 | 4.667 | 8379.8 |
| `compound` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 6.085 | 6.561 | 6.082 | 6.558 | 8379.8 |
| `compound` | `positive` | 5.00% | `BitsetHNSW` | 0.967 | 8.005 | 9.420 | 8.003 | 9.406 | 29972.3 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 7.476 | 8.657 | 7.442 | 8.653 | 14159.2 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 7.354 | 7.978 | 7.344 | 7.974 | 18159.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.894 | 11.967 | 10.891 | 11.963 | 18159.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 8.044 | 9.537 | 7.975 | 8.482 | 19687.0 |
| `compound` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 11.554 | 12.639 | 11.550 | 12.636 | 19687.0 |
| `compound` | `positive` | 10.00% | `BitsetHNSW` | 0.983 | 8.193 | 8.856 | 8.189 | 8.853 | 11245.9 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 18.767 | 20.133 | 18.763 | 20.129 | 57926.5 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 15.071 | 15.471 | 15.063 | 15.463 | 61926.5 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 29.227 | 30.473 | 29.219 | 30.469 | 61926.5 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 16.826 | 17.339 | 16.822 | 17.335 | 62814.5 |
| `compound` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 30.045 | 30.951 | 30.041 | 30.947 | 62814.5 |
| `compound` | `positive` | 25.00% | `BitsetHNSW` | 0.987 | 13.297 | 13.734 | 13.294 | 13.730 | 2019.6 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 25.182 | 27.409 | 25.177 | 27.399 | 96569.7 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 19.953 | 20.439 | 19.949 | 20.435 | 100569.7 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 43.325 | 53.709 | 43.320 | 53.695 | 100569.7 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 20.843 | 30.952 | 20.839 | 30.944 | 100689.4 |
| `compound` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 43.318 | 57.378 | 43.309 | 57.356 | 100689.4 |
| `compound` | `positive` | 50.00% | `BitsetHNSW` | 0.990 | 16.266 | 17.161 | 16.263 | 17.158 | 1507.2 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.054 | 0.066 | 0.053 | 0.064 | 58.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.050 | 0.131 | 0.049 | 0.131 | 58.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.049 | 0.114 | 0.049 | 0.113 | 58.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.142 | 0.054 | 0.141 | 58.0 |
| `compound` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.055 | 0.072 | 0.054 | 0.072 | 58.0 |
| `compound` | `adversarial` | 0.05% | `BitsetHNSW` | 1.000 | 21.790 | 26.076 | 21.787 | 26.072 | 99915.9 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.084 | 0.114 | 0.084 | 0.113 | 178.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.082 | 0.169 | 0.081 | 0.168 | 356.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.128 | 0.208 | 0.127 | 0.207 | 356.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.080 | 0.146 | 0.080 | 0.145 | 178.0 |
| `compound` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.083 | 0.092 | 0.082 | 0.092 | 178.0 |
| `compound` | `adversarial` | 0.10% | `BitsetHNSW` | 0.993 | 24.780 | 28.387 | 24.775 | 28.377 | 97817.2 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.223 | 0.289 | 0.222 | 0.288 | 484.5 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.233 | 0.352 | 0.232 | 0.350 | 968.9 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.370 | 0.475 | 0.368 | 0.474 | 968.9 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.223 | 0.311 | 0.222 | 0.310 | 484.5 |
| `compound` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.219 | 0.249 | 0.218 | 0.248 | 484.5 |
| `compound` | `adversarial` | 0.50% | `BitsetHNSW` | 0.970 | 17.027 | 20.985 | 17.024 | 20.981 | 86340.5 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.432 | 0.507 | 0.429 | 0.505 | 888.7 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.447 | 0.567 | 0.445 | 0.565 | 1777.3 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.701 | 0.816 | 0.699 | 0.813 | 1777.3 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.437 | 0.530 | 0.436 | 0.528 | 888.7 |
| `compound` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.436 | 0.463 | 0.434 | 0.462 | 888.7 |
| `compound` | `adversarial` | 1.00% | `BitsetHNSW` | 0.940 | 11.234 | 16.259 | 11.232 | 16.251 | 73290.7 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.847 | 3.313 | 2.832 | 3.297 | 4738.8 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.044 | 3.347 | 3.040 | 3.336 | 8738.8 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.569 | 5.090 | 4.549 | 5.077 | 8738.8 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.993 | 2.994 | 3.242 | 2.984 | 3.235 | 7108.0 |
| `compound` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 4.429 | 4.897 | 4.418 | 4.863 | 7108.0 |
| `compound` | `adversarial` | 5.00% | `BitsetHNSW` | 0.933 | 10.183 | 16.357 | 10.151 | 15.402 | 37455.9 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 4.685 | 5.353 | 4.682 | 5.349 | 9220.5 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.843 | 5.051 | 4.839 | 5.047 | 13220.5 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.269 | 8.014 | 7.262 | 8.010 | 13220.5 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 5.178 | 5.430 | 5.175 | 5.427 | 14160.9 |
| `compound` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 7.588 | 8.224 | 7.585 | 8.221 | 14160.9 |
| `compound` | `adversarial` | 10.00% | `BitsetHNSW` | 0.900 | 7.226 | 9.961 | 7.223 | 9.957 | 21779.6 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 7.670 | 8.901 | 7.667 | 8.898 | 15913.1 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 7.678 | 8.788 | 7.675 | 8.774 | 19913.1 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.225 | 13.544 | 12.191 | 13.472 | 19913.1 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.997 | 8.140 | 8.918 | 8.136 | 8.914 | 21614.1 |
| `compound` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 12.131 | 13.226 | 12.128 | 13.216 | 21614.1 |
| `compound` | `adversarial` | 25.00% | `BitsetHNSW` | 0.920 | 8.237 | 10.196 | 8.234 | 10.192 | 12089.4 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 13.728 | 15.918 | 13.723 | 15.914 | 38699.3 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 12.243 | 13.040 | 12.239 | 13.036 | 42699.3 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 20.969 | 24.436 | 20.962 | 24.432 | 42699.3 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 12.653 | 13.421 | 12.649 | 13.417 | 44926.9 |
| `compound` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 22.660 | 25.482 | 22.657 | 25.466 | 44926.9 |
| `compound` | `adversarial` | 50.00% | `BitsetHNSW` | 0.960 | 10.719 | 11.558 | 10.715 | 11.554 | 4165.5 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 36/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 36/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 0/72 cells below 0.98 recall (worst 0.980).
- `UpfrontSQ4ExactSIMD`: ≤ ExactSIMD p50 in 7/72 cells; ≤ UpfrontQuantExactSIMD p50 in 7/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 26/72 cells; ≤ UpfrontQuantExactSIMD p50 in 26/72 cells; 0/72 cells below 0.98 recall (worst 0.990).
- `BudgetSQ4HNSW`: ≤ ExactSIMD p50 in 15/72 cells; ≤ UpfrontQuantExactSIMD p50 in 20/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BitsetHNSW`: ≤ ExactSIMD p50 in 16/72 cells; ≤ UpfrontQuantExactSIMD p50 in 16/72 cells; 32/72 cells below 0.98 recall (worst 0.893).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 68001750 | 9266708 |
| `fp32_vectors` | 153600268 | 142258833 |
| `roaring_predicate_index` | 3973912 | 2691719 |
| `quant_1bit_sidecar` | 4800266 | 4801709 |
| `quant_sq4_sidecar` | 19203820 | 14373037 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 157574180 | 144950552 | 0.711 | 0.957 | 1.026 | 1.019 |
| `UpfrontQuantExactSIMD` | 162374446 | 149752261 | 0.733 | 0.988 | 1.057 | 1.053 |
| `UpfrontSQ4ExactSIMD` | 176778000 | 159323589 | 0.798 | 1.051 | 1.151 | 1.120 |
| `BudgetQuantHNSW` | 230376196 | 159018969 | 1.040 | 1.049 | 1.500 | 1.118 |
| `BudgetSQ4HNSW` | 244779750 | 168590297 | 1.105 | 1.113 | 1.594 | 1.185 |
| `BitsetHNSW` | 225575930 | 154217260 | 1.018 | 1.018 | 1.469 | 1.084 |

## Scaling `hard_intrinsic` N=200000

## Dataset `hard_intrinsic`

Measured on **N=200000**, **D=384**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **173.42s**, build CPU **173.39s**. Sidecar build wall/CPU **0.00s / 0.00s**. Unfiltered Recall@10 = **0.9633**. Exact-scan floor **8500**. BudgetQuant `r_hw=2.670`, `alpha_lat=0.094`. QuantGraph `r_hw=0.000`, `alpha_lat=0.000`, FP32 floor=True.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 7.329 | 8.212 | 7.326 | 8.203 | 7.362 | 23949.2 | 315012448 | 2.316 |
| `UpfrontQuantExactSIMD` | 0.995 | 0.967 | 5.355 | 5.880 | 5.352 | 5.874 | 5.384 | 26359.6 | 324612448 | 2.387 |
| `UpfrontSQ4ExactSIMD` | 1.000 | 1.000 | 11.499 | 12.276 | 11.496 | 12.272 | 11.546 | 26359.6 | 353415520 | 2.599 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 5.781 | 6.258 | 5.776 | 6.254 | 5.814 | 26663.8 | 460612448 | 1.128 |
| `BudgetSQ4HNSW` | 1.000 | 1.000 | 11.760 | 13.165 | 11.755 | 13.156 | 11.853 | 26663.8 | 489415520 | 1.340 |
| `BitsetHNSW` | 0.958 | 0.857 | 23.208 | 26.954 | 23.203 | 26.931 | 23.348 | 77114.7 | 451012448 | 1.057 |

Plain HNSW graph **136000000 bytes**, FP32 vectors **307200000 bytes**, 1-bit sidecar **9600000 bytes**, predicate index **7812448 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.043 | 0.117 | 0.042 | 0.116 | 109.0 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.043 | 0.050 | 0.042 | 0.050 | 218.1 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.086 | 0.101 | 0.085 | 0.100 | 218.1 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.044 | 0.050 | 0.043 | 0.049 | 109.0 |
| `equality` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.043 | 0.055 | 0.042 | 0.055 | 109.0 |
| `equality` | `uncorrelated` | 0.05% | `BitsetHNSW` | 0.997 | 51.245 | 57.404 | 51.242 | 57.400 | 198217.3 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.063 | 0.177 | 0.062 | 0.176 | 211.5 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.062 | 0.068 | 0.061 | 0.067 | 422.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.144 | 0.166 | 0.143 | 0.165 | 422.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.059 | 0.151 | 0.059 | 0.150 | 211.5 |
| `equality` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.059 | 0.137 | 0.058 | 0.136 | 211.5 |
| `equality` | `uncorrelated` | 0.10% | `BitsetHNSW` | 0.970 | 44.662 | 51.035 | 44.656 | 51.030 | 185318.8 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.292 | 0.322 | 0.289 | 0.320 | 1009.3 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.286 | 0.414 | 0.284 | 0.412 | 2018.7 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.633 | 0.742 | 0.631 | 0.739 | 2018.7 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.248 | 0.334 | 0.245 | 0.332 | 1009.3 |
| `equality` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.237 | 0.323 | 0.236 | 0.321 | 1009.3 |
| `equality` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.907 | 20.665 | 24.789 | 20.656 | 24.785 | 103834.1 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.598 | 0.630 | 0.595 | 0.628 | 2010.6 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.594 | 0.737 | 0.592 | 0.735 | 4021.1 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.283 | 1.361 | 1.279 | 1.358 | 4021.1 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.538 | 0.647 | 0.535 | 0.641 | 2010.6 |
| `equality` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.518 | 0.554 | 0.515 | 0.551 | 2010.6 |
| `equality` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.893 | 14.184 | 17.831 | 14.181 | 17.828 | 74331.1 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 3.981 | 4.474 | 3.978 | 4.471 | 10010.2 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.833 | 5.985 | 3.830 | 5.979 | 14010.2 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.066 | 7.334 | 7.063 | 7.331 | 14010.2 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.212 | 4.431 | 4.209 | 4.429 | 14905.0 |
| `equality` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 7.453 | 7.746 | 7.450 | 7.743 | 14905.0 |
| `equality` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.987 | 8.071 | 8.999 | 8.068 | 8.996 | 27823.9 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 7.515 | 7.878 | 7.511 | 7.875 | 20010.7 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.993 | 6.170 | 6.481 | 6.166 | 6.478 | 24010.7 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.088 | 12.557 | 12.079 | 12.553 | 24010.7 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.993 | 6.832 | 7.215 | 6.825 | 7.212 | 25706.0 |
| `equality` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 12.565 | 12.877 | 12.562 | 12.866 | 25706.0 |
| `equality` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.983 | 6.705 | 7.493 | 6.702 | 7.490 | 11506.4 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 13.722 | 14.934 | 13.719 | 14.931 | 50009.8 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 10.207 | 11.596 | 10.204 | 11.592 | 54009.8 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 23.664 | 24.391 | 23.660 | 24.388 | 54009.8 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 11.192 | 14.026 | 11.184 | 14.023 | 56185.6 |
| `equality` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 24.320 | 24.848 | 24.312 | 24.843 | 56185.6 |
| `equality` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.983 | 8.095 | 8.595 | 8.091 | 8.592 | 2874.4 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 26.475 | 28.245 | 26.471 | 28.234 | 100011.0 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.973 | 15.978 | 16.514 | 15.974 | 16.510 | 104011.0 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 40.833 | 42.280 | 40.823 | 42.275 | 104011.0 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 17.597 | 18.833 | 17.589 | 18.821 | 105014.8 |
| `equality` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 41.792 | 45.157 | 41.787 | 45.145 | 105014.8 |
| `equality` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.993 | 12.986 | 13.723 | 12.982 | 13.718 | 1914.1 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.042 | 0.053 | 0.041 | 0.052 | 97.1 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.043 | 0.050 | 0.042 | 0.049 | 194.3 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.083 | 0.094 | 0.082 | 0.094 | 194.3 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.043 | 0.049 | 0.042 | 0.048 | 97.1 |
| `equality` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.043 | 0.130 | 0.043 | 0.129 | 97.1 |
| `equality` | `positive` | 0.05% | `BitsetHNSW` | 0.987 | 56.318 | 62.560 | 56.314 | 62.553 | 198639.2 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.067 | 0.077 | 0.067 | 0.076 | 219.8 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.068 | 0.185 | 0.067 | 0.184 | 439.7 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.153 | 0.242 | 0.152 | 0.241 | 439.7 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.063 | 0.140 | 0.062 | 0.139 | 219.8 |
| `equality` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.071 | 0.233 | 0.070 | 0.117 | 219.8 |
| `equality` | `positive` | 0.10% | `BitsetHNSW` | 0.953 | 44.249 | 48.706 | 44.245 | 48.702 | 181597.0 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.301 | 0.496 | 0.299 | 0.493 | 1019.3 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.303 | 0.421 | 0.301 | 0.418 | 2038.6 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.652 | 0.748 | 0.650 | 0.745 | 2038.6 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.264 | 0.366 | 0.262 | 0.364 | 1019.3 |
| `equality` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.257 | 0.293 | 0.255 | 0.283 | 1019.3 |
| `equality` | `positive` | 0.50% | `BitsetHNSW` | 0.920 | 21.360 | 25.210 | 21.352 | 25.206 | 101381.0 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.589 | 0.731 | 0.586 | 0.728 | 2017.8 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.584 | 0.755 | 0.581 | 0.752 | 4035.6 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.278 | 1.396 | 1.275 | 1.393 | 4035.6 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.548 | 0.607 | 0.545 | 0.604 | 2017.8 |
| `equality` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.524 | 0.577 | 0.521 | 0.575 | 2017.8 |
| `equality` | `positive` | 1.00% | `BitsetHNSW` | 0.900 | 17.046 | 20.422 | 17.043 | 20.418 | 74548.2 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 3.811 | 4.119 | 3.808 | 4.115 | 10019.2 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 3.740 | 3.958 | 3.737 | 3.955 | 14019.2 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.907 | 7.221 | 6.903 | 7.217 | 14019.2 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 3.986 | 4.310 | 3.982 | 4.297 | 14910.9 |
| `equality` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 7.305 | 7.870 | 7.301 | 7.866 | 14910.9 |
| `equality` | `positive` | 5.00% | `BitsetHNSW` | 0.983 | 8.281 | 9.931 | 8.277 | 9.928 | 26375.1 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 6.849 | 7.428 | 6.845 | 7.417 | 20020.1 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 7.448 | 8.967 | 7.444 | 8.962 | 24020.1 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 13.149 | 13.440 | 13.145 | 13.437 | 24020.1 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.997 | 7.537 | 8.039 | 7.534 | 8.035 | 25706.8 |
| `equality` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 13.953 | 14.674 | 13.950 | 14.670 | 25706.8 |
| `equality` | `positive` | 10.00% | `BitsetHNSW` | 0.977 | 7.384 | 8.123 | 7.380 | 8.120 | 10044.7 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 14.266 | 16.411 | 14.262 | 16.406 | 50017.8 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.983 | 12.245 | 12.798 | 12.240 | 12.791 | 54017.8 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 25.695 | 26.159 | 25.691 | 26.150 | 54017.8 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 13.308 | 13.906 | 13.304 | 13.902 | 55985.2 |
| `equality` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 26.566 | 27.139 | 26.563 | 27.129 | 55985.2 |
| `equality` | `positive` | 25.00% | `BitsetHNSW` | 0.973 | 10.340 | 10.906 | 10.336 | 10.903 | 2633.4 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 27.295 | 28.985 | 27.291 | 28.980 | 100031.0 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.983 | 15.759 | 17.750 | 15.755 | 17.747 | 104031.0 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 39.832 | 43.005 | 39.827 | 43.000 | 104031.0 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 16.689 | 18.834 | 16.685 | 18.821 | 104980.4 |
| `equality` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 40.883 | 41.330 | 40.879 | 41.323 | 104980.4 |
| `equality` | `positive` | 50.00% | `BitsetHNSW` | 0.980 | 12.287 | 12.794 | 12.284 | 12.789 | 1861.9 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.087 | 0.133 | 0.087 | 0.132 | 95.7 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.090 | 0.249 | 0.089 | 0.248 | 191.4 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.115 | 0.223 | 0.114 | 0.222 | 191.4 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.094 | 0.174 | 0.094 | 0.174 | 95.7 |
| `equality` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.093 | 0.169 | 0.092 | 0.168 | 95.7 |
| `equality` | `adversarial` | 0.05% | `BitsetHNSW` | 0.993 | 58.487 | 60.139 | 58.470 | 59.652 | 198818.5 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.319 | 0.403 | 0.318 | 0.402 | 202.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.187 | 0.382 | 0.187 | 0.381 | 405.3 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.248 | 0.548 | 0.246 | 0.546 | 405.3 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.306 | 0.469 | 0.304 | 0.467 | 202.7 |
| `equality` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.336 | 0.381 | 0.335 | 0.379 | 202.7 |
| `equality` | `adversarial` | 0.10% | `BitsetHNSW` | 0.983 | 48.625 | 51.282 | 48.621 | 51.267 | 187223.9 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.821 | 0.875 | 0.819 | 0.871 | 1000.6 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.834 | 0.959 | 0.832 | 0.956 | 2001.3 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.114 | 1.225 | 1.111 | 1.223 | 2001.3 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.834 | 0.959 | 0.832 | 0.957 | 1000.6 |
| `equality` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.832 | 0.907 | 0.830 | 0.870 | 1000.6 |
| `equality` | `adversarial` | 0.50% | `BitsetHNSW` | 0.877 | 23.826 | 28.884 | 23.823 | 28.870 | 106160.4 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 1.428 | 1.463 | 1.425 | 1.458 | 2000.8 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.444 | 1.592 | 1.441 | 1.589 | 4001.5 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.008 | 2.208 | 2.005 | 2.205 | 4001.5 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.446 | 1.570 | 1.444 | 1.567 | 2000.8 |
| `equality` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 1.442 | 1.476 | 1.439 | 1.473 | 2000.8 |
| `equality` | `adversarial` | 1.00% | `BitsetHNSW` | 0.900 | 18.178 | 20.610 | 18.175 | 20.604 | 77630.1 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 6.428 | 6.691 | 6.424 | 6.686 | 10005.3 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 6.603 | 6.837 | 6.600 | 6.834 | 14005.3 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.221 | 10.023 | 9.217 | 10.019 | 14005.3 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 7.002 | 7.249 | 6.999 | 7.245 | 14902.9 |
| `equality` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 9.573 | 10.358 | 9.570 | 10.355 | 14902.9 |
| `equality` | `adversarial` | 5.00% | `BitsetHNSW` | 0.967 | 11.917 | 14.209 | 11.914 | 14.206 | 28948.9 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 9.577 | 10.353 | 9.574 | 10.348 | 20010.1 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 9.486 | 10.346 | 9.482 | 10.342 | 24010.1 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 16.306 | 27.553 | 16.298 | 27.548 | 24010.1 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 10.311 | 11.147 | 10.308 | 11.141 | 25712.4 |
| `equality` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 16.374 | 16.847 | 16.371 | 16.836 | 25712.4 |
| `equality` | `adversarial` | 10.00% | `BitsetHNSW` | 0.977 | 10.913 | 12.043 | 10.909 | 12.039 | 11990.0 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 17.487 | 18.725 | 17.484 | 18.717 | 50020.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 13.505 | 15.771 | 13.502 | 15.766 | 54020.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 27.450 | 31.996 | 27.445 | 31.991 | 54020.0 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 15.535 | 16.536 | 15.531 | 16.532 | 56171.0 |
| `equality` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 28.334 | 30.685 | 28.329 | 30.680 | 56171.0 |
| `equality` | `adversarial` | 25.00% | `BitsetHNSW` | 0.987 | 11.454 | 12.923 | 11.451 | 12.918 | 2839.4 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 29.970 | 33.253 | 29.959 | 33.246 | 100017.0 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.983 | 17.151 | 17.716 | 17.138 | 17.704 | 104017.0 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 41.756 | 42.337 | 41.751 | 42.325 | 104017.0 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 18.474 | 19.061 | 18.470 | 19.056 | 105012.0 |
| `equality` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 42.719 | 43.188 | 42.705 | 43.180 | 105012.0 |
| `equality` | `adversarial` | 50.00% | `BitsetHNSW` | 0.990 | 13.654 | 14.461 | 13.650 | 14.456 | 1898.6 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.042 | 0.057 | 0.042 | 0.053 | 100.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.042 | 0.058 | 0.042 | 0.058 | 200.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.066 | 0.148 | 0.066 | 0.147 | 200.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.047 | 0.120 | 0.046 | 0.119 | 100.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.047 | 0.115 | 0.046 | 0.114 | 100.0 |
| `range` | `uncorrelated` | 0.05% | `BitsetHNSW` | 0.993 | 57.427 | 58.325 | 57.412 | 58.312 | 198918.3 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.057 | 0.074 | 0.057 | 0.073 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.056 | 0.072 | 0.056 | 0.071 | 400.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.108 | 0.149 | 0.107 | 0.148 | 400.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.061 | 0.083 | 0.060 | 0.082 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.061 | 0.067 | 0.061 | 0.066 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `BitsetHNSW` | 0.970 | 48.597 | 52.053 | 48.593 | 52.049 | 185928.3 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.232 | 0.305 | 0.230 | 0.302 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.252 | 0.376 | 0.250 | 0.374 | 2000.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.532 | 0.659 | 0.530 | 0.657 | 2000.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.250 | 0.339 | 0.248 | 0.336 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.249 | 0.329 | 0.247 | 0.327 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.877 | 23.754 | 27.722 | 23.748 | 27.711 | 103684.3 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.482 | 0.689 | 0.479 | 0.685 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.509 | 0.610 | 0.506 | 0.606 | 4000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.102 | 1.304 | 1.099 | 1.301 | 4000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.492 | 0.602 | 0.489 | 0.598 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.489 | 0.548 | 0.485 | 0.545 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.920 | 17.766 | 22.135 | 17.762 | 22.132 | 77273.6 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 2.072 | 2.776 | 2.069 | 2.773 | 10000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.270 | 2.481 | 2.266 | 2.477 | 14000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.906 | 5.883 | 4.902 | 5.879 | 14000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 2.595 | 2.903 | 2.591 | 2.899 | 14894.3 |
| `range` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 5.509 | 6.349 | 5.505 | 6.345 | 14894.3 |
| `range` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.977 | 7.229 | 9.288 | 7.221 | 9.284 | 27708.6 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 3.814 | 5.630 | 3.811 | 5.625 | 20000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.539 | 4.003 | 3.536 | 3.999 | 24000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.411 | 10.258 | 9.402 | 10.254 | 24000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 4.412 | 4.853 | 4.409 | 4.850 | 25691.7 |
| `range` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 10.832 | 12.576 | 10.828 | 12.561 | 25691.7 |
| `range` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.977 | 4.618 | 5.309 | 4.608 | 5.305 | 11088.7 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 10.553 | 11.943 | 10.550 | 11.938 | 50000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 6.733 | 7.011 | 6.730 | 7.007 | 54000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 19.647 | 19.938 | 19.644 | 19.933 | 54000.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.696 | 8.258 | 7.692 | 8.254 | 56106.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 20.651 | 21.054 | 20.647 | 21.050 | 56106.0 |
| `range` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.980 | 4.601 | 5.053 | 4.598 | 5.048 | 2779.3 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 21.614 | 22.547 | 21.610 | 22.541 | 100000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 10.497 | 10.790 | 10.493 | 10.786 | 104000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 34.470 | 34.718 | 34.464 | 34.712 | 104000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 11.536 | 12.058 | 11.532 | 12.054 | 105007.2 |
| `range` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 35.295 | 36.619 | 35.291 | 36.613 | 105007.2 |
| `range` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.990 | 7.517 | 9.930 | 7.513 | 9.921 | 1914.2 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.049 | 0.196 | 0.048 | 0.195 | 100.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.051 | 0.064 | 0.051 | 0.063 | 200.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.093 | 0.187 | 0.093 | 0.185 | 200.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.068 | 0.082 | 0.067 | 0.081 | 100.0 |
| `range` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.052 | 0.079 | 0.052 | 0.078 | 100.0 |
| `range` | `positive` | 0.05% | `BitsetHNSW` | 1.000 | 57.124 | 61.616 | 57.114 | 61.611 | 198861.3 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.068 | 0.074 | 0.067 | 0.073 | 200.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.072 | 0.202 | 0.071 | 0.202 | 400.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.154 | 0.235 | 0.153 | 0.235 | 400.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.072 | 0.152 | 0.071 | 0.151 | 200.0 |
| `range` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.071 | 0.154 | 0.070 | 0.153 | 200.0 |
| `range` | `positive` | 0.10% | `BitsetHNSW` | 0.983 | 52.851 | 59.058 | 52.846 | 58.976 | 186062.9 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.298 | 0.328 | 0.296 | 0.326 | 1000.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.311 | 0.429 | 0.309 | 0.427 | 2000.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.667 | 0.770 | 0.665 | 0.765 | 2000.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.286 | 0.443 | 0.283 | 0.440 | 1000.0 |
| `range` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.273 | 0.296 | 0.271 | 0.294 | 1000.0 |
| `range` | `positive` | 0.50% | `BitsetHNSW` | 0.937 | 23.397 | 29.701 | 23.393 | 29.690 | 104104.3 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.604 | 0.900 | 0.601 | 0.884 | 2000.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.633 | 0.692 | 0.630 | 0.689 | 4000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.373 | 1.420 | 1.371 | 1.417 | 4000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.594 | 0.657 | 0.591 | 0.654 | 2000.0 |
| `range` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.574 | 0.621 | 0.571 | 0.617 | 2000.0 |
| `range` | `positive` | 1.00% | `BitsetHNSW` | 0.947 | 16.831 | 19.718 | 16.827 | 19.689 | 77480.4 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 2.786 | 2.917 | 2.782 | 2.914 | 10000.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 2.754 | 2.935 | 2.751 | 2.932 | 14000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.132 | 6.352 | 6.129 | 6.349 | 14000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 3.067 | 3.204 | 3.064 | 3.200 | 14887.8 |
| `range` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 6.366 | 6.454 | 6.360 | 6.451 | 14887.8 |
| `range` | `positive` | 5.00% | `BitsetHNSW` | 0.973 | 6.525 | 9.134 | 6.522 | 9.131 | 25496.3 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 4.965 | 5.348 | 4.962 | 5.346 | 20000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 3.890 | 4.043 | 3.887 | 4.041 | 24000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.973 | 10.226 | 9.969 | 10.223 | 24000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.997 | 4.478 | 4.726 | 4.475 | 4.723 | 25672.7 |
| `range` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 10.747 | 10.936 | 10.740 | 10.932 | 25672.7 |
| `range` | `positive` | 10.00% | `BitsetHNSW` | 0.973 | 4.153 | 5.699 | 4.150 | 5.696 | 9918.8 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 10.123 | 11.364 | 10.119 | 11.361 | 50000.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 6.435 | 6.835 | 6.432 | 6.831 | 54000.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 19.562 | 19.995 | 19.559 | 19.988 | 54000.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.633 | 9.800 | 7.630 | 9.795 | 56061.1 |
| `range` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 20.888 | 21.754 | 20.883 | 21.732 | 56061.1 |
| `range` | `positive` | 25.00% | `BitsetHNSW` | 0.990 | 4.567 | 5.359 | 4.562 | 5.355 | 2816.1 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 21.178 | 23.909 | 21.147 | 23.904 | 100000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.987 | 10.316 | 10.563 | 10.312 | 10.559 | 104000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 34.129 | 34.519 | 34.125 | 34.515 | 104000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 11.433 | 11.779 | 11.430 | 11.776 | 104907.4 |
| `range` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 34.960 | 42.094 | 34.955 | 42.090 | 104907.4 |
| `range` | `positive` | 50.00% | `BitsetHNSW` | 1.000 | 7.266 | 7.773 | 7.260 | 7.767 | 1839.4 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.044 | 0.059 | 0.043 | 0.058 | 100.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.044 | 0.051 | 0.043 | 0.051 | 200.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.067 | 0.159 | 0.067 | 0.158 | 200.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.047 | 0.124 | 0.047 | 0.123 | 100.0 |
| `range` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.048 | 0.136 | 0.048 | 0.136 | 100.0 |
| `range` | `adversarial` | 0.05% | `BitsetHNSW` | 0.997 | 55.599 | 73.451 | 55.591 | 73.250 | 198892.3 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.062 | 0.204 | 0.061 | 0.198 | 200.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.063 | 0.135 | 0.063 | 0.134 | 400.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.120 | 0.408 | 0.119 | 0.407 | 400.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.068 | 0.177 | 0.067 | 0.176 | 200.0 |
| `range` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.067 | 0.242 | 0.067 | 0.227 | 200.0 |
| `range` | `adversarial` | 0.10% | `BitsetHNSW` | 0.977 | 53.303 | 83.304 | 53.292 | 83.020 | 186719.9 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.255 | 0.374 | 0.253 | 0.350 | 1000.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.278 | 0.402 | 0.276 | 0.399 | 2000.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.566 | 0.692 | 0.564 | 0.690 | 2000.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.268 | 0.361 | 0.266 | 0.359 | 1000.0 |
| `range` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.263 | 0.291 | 0.261 | 0.289 | 1000.0 |
| `range` | `adversarial` | 0.50% | `BitsetHNSW` | 0.883 | 25.513 | 32.364 | 25.509 | 32.335 | 112865.8 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.455 | 0.611 | 0.452 | 0.606 | 2000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.497 | 0.576 | 0.494 | 0.573 | 4000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.048 | 1.238 | 1.045 | 1.234 | 4000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.467 | 0.497 | 0.464 | 0.494 | 2000.0 |
| `range` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.467 | 0.493 | 0.464 | 0.490 | 2000.0 |
| `range` | `adversarial` | 1.00% | `BitsetHNSW` | 0.863 | 17.199 | 24.138 | 17.195 | 24.134 | 82796.1 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.100 | 2.807 | 2.097 | 2.804 | 10000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 2.278 | 2.500 | 2.275 | 2.497 | 14000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.983 | 5.833 | 4.980 | 5.830 | 14000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.997 | 2.614 | 2.899 | 2.611 | 2.895 | 14900.0 |
| `range` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 5.349 | 6.209 | 5.346 | 6.205 | 14900.0 |
| `range` | `adversarial` | 5.00% | `BitsetHNSW` | 0.927 | 8.655 | 12.880 | 8.652 | 12.872 | 36214.6 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 3.834 | 6.808 | 3.831 | 6.802 | 20000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 0.987 | 3.557 | 3.869 | 3.554 | 3.866 | 24000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.070 | 9.974 | 9.066 | 9.971 | 24000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.990 | 4.166 | 4.648 | 4.163 | 4.644 | 25711.8 |
| `range` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 9.468 | 10.692 | 9.446 | 10.688 | 25711.8 |
| `range` | `adversarial` | 10.00% | `BitsetHNSW` | 0.943 | 5.923 | 8.861 | 5.919 | 8.856 | 17354.8 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 9.011 | 11.785 | 9.008 | 11.781 | 50000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.983 | 7.112 | 7.365 | 7.108 | 7.361 | 54000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 21.599 | 24.484 | 21.593 | 24.467 | 54000.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 8.627 | 9.690 | 8.623 | 9.685 | 56829.7 |
| `range` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 21.630 | 28.980 | 21.618 | 28.869 | 56829.7 |
| `range` | `adversarial` | 25.00% | `BitsetHNSW` | 0.970 | 5.022 | 6.701 | 5.018 | 6.696 | 4829.0 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 21.237 | 22.020 | 21.232 | 22.005 | 100000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 10.449 | 10.879 | 10.445 | 10.875 | 104000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 34.192 | 34.430 | 34.184 | 34.425 | 104000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 11.375 | 11.994 | 11.371 | 11.990 | 105197.4 |
| `range` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 35.038 | 35.524 | 35.034 | 35.479 | 105197.4 |
| `range` | `adversarial` | 50.00% | `BitsetHNSW` | 0.983 | 7.375 | 8.980 | 7.370 | 8.971 | 2192.8 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.066 | 0.179 | 0.066 | 0.177 | 115.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.065 | 0.084 | 0.064 | 0.083 | 230.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.091 | 0.105 | 0.091 | 0.104 | 230.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.070 | 0.081 | 0.069 | 0.080 | 115.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.070 | 0.087 | 0.069 | 0.087 | 115.0 |
| `compound` | `uncorrelated` | 0.05% | `BitsetHNSW` | 0.993 | 51.510 | 60.043 | 51.506 | 60.040 | 197934.7 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.092 | 0.109 | 0.092 | 0.106 | 227.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.090 | 0.109 | 0.090 | 0.108 | 454.2 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.146 | 0.233 | 0.146 | 0.232 | 454.2 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.096 | 0.173 | 0.096 | 0.172 | 227.1 |
| `compound` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.096 | 0.179 | 0.095 | 0.178 | 227.1 |
| `compound` | `uncorrelated` | 0.10% | `BitsetHNSW` | 0.983 | 42.348 | 46.292 | 42.344 | 46.266 | 181991.0 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.432 | 0.497 | 0.430 | 0.492 | 999.7 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.452 | 0.614 | 0.450 | 0.611 | 1999.4 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.761 | 0.895 | 0.758 | 0.892 | 1999.4 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.449 | 0.526 | 0.446 | 0.523 | 999.7 |
| `compound` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.451 | 0.925 | 0.448 | 0.921 | 999.7 |
| `compound` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.897 | 22.425 | 28.028 | 22.421 | 28.024 | 105935.8 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.762 | 0.804 | 0.759 | 0.799 | 1830.6 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.791 | 0.914 | 0.787 | 0.911 | 3661.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.297 | 1.485 | 1.294 | 1.481 | 3661.3 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.771 | 0.848 | 0.768 | 0.844 | 1830.6 |
| `compound` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.767 | 0.802 | 0.763 | 0.798 | 1830.6 |
| `compound` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.923 | 15.530 | 18.383 | 15.527 | 18.380 | 78761.4 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 3.920 | 4.024 | 3.916 | 4.020 | 8719.4 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 4.114 | 4.332 | 4.110 | 4.328 | 12719.4 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.435 | 7.071 | 6.431 | 7.067 | 12719.4 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.444 | 4.679 | 4.441 | 4.676 | 13504.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 6.719 | 7.333 | 6.716 | 7.329 | 13504.0 |
| `compound` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.963 | 9.309 | 10.491 | 9.305 | 10.488 | 33021.8 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 7.905 | 8.287 | 7.902 | 8.283 | 17716.7 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 7.856 | 8.268 | 7.853 | 8.117 | 21716.7 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.415 | 13.521 | 12.411 | 13.517 | 21716.7 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 8.495 | 8.782 | 8.491 | 8.778 | 23236.4 |
| `compound` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 13.033 | 13.980 | 13.025 | 13.976 | 23236.4 |
| `compound` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.973 | 9.331 | 10.193 | 9.328 | 10.190 | 13711.6 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 16.664 | 17.249 | 16.659 | 17.244 | 30472.3 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.983 | 14.309 | 14.636 | 14.305 | 14.632 | 34472.3 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 22.544 | 22.823 | 22.540 | 22.819 | 34472.3 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.997 | 16.700 | 21.458 | 16.586 | 21.433 | 36897.8 |
| `compound` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 23.100 | 34.047 | 23.093 | 34.040 | 36897.8 |
| `compound` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.973 | 12.596 | 13.327 | 12.592 | 13.323 | 5635.5 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 27.707 | 28.781 | 27.703 | 28.776 | 68747.6 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 21.447 | 22.649 | 21.443 | 22.634 | 72747.6 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 38.556 | 39.167 | 38.552 | 39.162 | 72747.6 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 22.739 | 23.392 | 22.730 | 23.384 | 74246.9 |
| `compound` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 39.799 | 40.219 | 39.792 | 40.205 | 74246.9 |
| `compound` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.983 | 19.173 | 19.488 | 19.165 | 19.483 | 2231.3 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.121 | 0.297 | 0.120 | 0.296 | 130.3 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.118 | 0.233 | 0.117 | 0.232 | 260.5 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.161 | 0.329 | 0.161 | 0.328 | 260.5 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.117 | 0.171 | 0.117 | 0.170 | 130.3 |
| `compound` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.118 | 0.217 | 0.117 | 0.216 | 130.3 |
| `compound` | `positive` | 0.05% | `BitsetHNSW` | 0.993 | 55.873 | 57.977 | 55.864 | 57.969 | 196197.8 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.206 | 0.357 | 0.205 | 0.356 | 219.6 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.255 | 0.409 | 0.254 | 0.408 | 439.1 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.373 | 0.435 | 0.372 | 0.433 | 439.1 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.248 | 0.288 | 0.246 | 0.287 | 219.6 |
| `compound` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.243 | 0.279 | 0.242 | 0.278 | 219.6 |
| `compound` | `positive` | 0.10% | `BitsetHNSW` | 0.977 | 46.679 | 52.136 | 46.675 | 52.132 | 183192.7 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.882 | 1.028 | 0.879 | 1.026 | 926.1 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.871 | 0.946 | 0.869 | 0.944 | 1852.3 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.183 | 1.318 | 1.181 | 1.316 | 1852.3 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.846 | 0.926 | 0.844 | 0.923 | 926.1 |
| `compound` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.856 | 0.924 | 0.854 | 0.922 | 926.1 |
| `compound` | `positive` | 0.50% | `BitsetHNSW` | 0.903 | 24.982 | 31.361 | 24.978 | 31.222 | 111939.6 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 1.862 | 2.098 | 1.859 | 2.095 | 1856.9 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.919 | 2.105 | 1.916 | 2.102 | 3713.9 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.592 | 2.935 | 2.589 | 2.932 | 3713.9 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.897 | 2.071 | 1.893 | 2.067 | 1856.9 |
| `compound` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 1.899 | 2.541 | 1.896 | 2.538 | 1856.9 |
| `compound` | `positive` | 1.00% | `BitsetHNSW` | 0.913 | 19.643 | 24.823 | 19.639 | 24.819 | 79168.1 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 8.151 | 8.961 | 8.146 | 8.958 | 11301.3 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 8.502 | 9.668 | 8.498 | 9.665 | 15301.3 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.320 | 14.152 | 12.315 | 14.149 | 15301.3 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 8.586 | 9.175 | 8.583 | 9.172 | 16306.2 |
| `compound` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 11.795 | 12.687 | 11.792 | 12.684 | 16306.2 |
| `compound` | `positive` | 5.00% | `BitsetHNSW` | 0.967 | 11.803 | 14.193 | 11.799 | 14.191 | 24739.4 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 13.690 | 15.292 | 13.686 | 15.022 | 28061.2 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.993 | 12.653 | 13.109 | 12.650 | 13.105 | 32061.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 20.910 | 22.566 | 20.906 | 22.562 | 32061.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.997 | 13.857 | 14.454 | 13.853 | 14.450 | 34332.0 |
| `compound` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 21.973 | 24.476 | 21.969 | 24.472 | 34332.0 |
| `compound` | `positive` | 10.00% | `BitsetHNSW` | 0.973 | 12.540 | 13.554 | 12.537 | 13.551 | 6406.8 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 40.314 | 42.482 | 40.310 | 42.452 | 118493.3 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.980 | 28.174 | 37.693 | 28.164 | 37.633 | 122493.3 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 55.301 | 57.183 | 55.296 | 57.161 | 122493.3 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 27.971 | 28.924 | 27.966 | 28.917 | 123272.3 |
| `compound` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 55.760 | 57.185 | 55.743 | 57.182 | 123272.3 |
| `compound` | `positive` | 25.00% | `BitsetHNSW` | 0.993 | 23.370 | 23.966 | 23.366 | 23.957 | 1781.6 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 55.869 | 66.983 | 55.864 | 66.978 | 197240.5 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.967 | 35.029 | 38.535 | 35.025 | 38.531 | 201240.5 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 82.191 | 84.162 | 82.187 | 84.142 | 201240.5 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.997 | 36.110 | 38.526 | 36.096 | 38.523 | 201346.5 |
| `compound` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 84.180 | 120.990 | 84.150 | 120.958 | 201346.5 |
| `compound` | `positive` | 50.00% | `BitsetHNSW` | 0.963 | 31.643 | 42.895 | 31.638 | 42.887 | 1478.4 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.069 | 0.218 | 0.068 | 0.217 | 101.1 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.068 | 0.148 | 0.067 | 0.147 | 202.3 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.093 | 0.180 | 0.093 | 0.180 | 202.3 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.072 | 0.081 | 0.071 | 0.080 | 101.1 |
| `compound` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.072 | 0.148 | 0.071 | 0.147 | 101.1 |
| `compound` | `adversarial` | 0.05% | `BitsetHNSW` | 0.993 | 56.478 | 62.285 | 56.470 | 62.245 | 198530.5 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.109 | 0.224 | 0.108 | 0.223 | 227.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.106 | 0.192 | 0.105 | 0.191 | 454.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.163 | 0.223 | 0.162 | 0.222 | 454.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.107 | 0.126 | 0.106 | 0.125 | 227.0 |
| `compound` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.107 | 0.145 | 0.107 | 0.144 | 227.0 |
| `compound` | `adversarial` | 0.10% | `BitsetHNSW` | 0.987 | 44.929 | 49.590 | 44.919 | 49.576 | 183041.8 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.448 | 0.587 | 0.446 | 0.584 | 964.1 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.455 | 0.611 | 0.452 | 0.608 | 1928.2 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.764 | 0.856 | 0.761 | 0.853 | 1928.2 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.446 | 0.564 | 0.443 | 0.561 | 964.1 |
| `compound` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.438 | 0.555 | 0.435 | 0.552 | 964.1 |
| `compound` | `adversarial` | 0.50% | `BitsetHNSW` | 0.870 | 23.157 | 30.568 | 23.153 | 30.554 | 114054.9 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.884 | 1.114 | 0.881 | 1.111 | 2052.2 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.941 | 1.043 | 0.938 | 1.039 | 4104.3 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.621 | 1.913 | 1.618 | 1.908 | 4104.3 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.893 | 1.053 | 0.889 | 1.050 | 2052.2 |
| `compound` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.897 | 0.995 | 0.894 | 0.992 | 2052.2 |
| `compound` | `adversarial` | 1.00% | `BitsetHNSW` | 0.857 | 17.581 | 21.646 | 17.577 | 21.642 | 83776.7 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 4.715 | 6.101 | 4.711 | 6.095 | 8913.1 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.731 | 5.183 | 4.723 | 5.178 | 12913.1 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.398 | 8.230 | 7.394 | 8.226 | 12913.1 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 5.035 | 5.607 | 5.032 | 5.594 | 13329.4 |
| `compound` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 7.488 | 8.604 | 7.484 | 8.601 | 13329.4 |
| `compound` | `adversarial` | 5.00% | `BitsetHNSW` | 0.923 | 12.604 | 16.364 | 12.600 | 16.361 | 39972.3 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 7.977 | 9.215 | 7.973 | 9.211 | 17514.3 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 0.987 | 7.871 | 8.107 | 7.867 | 8.103 | 21514.3 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.707 | 14.650 | 12.703 | 14.646 | 21514.3 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.990 | 9.701 | 10.327 | 9.697 | 10.324 | 23035.1 |
| `compound` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 15.756 | 19.012 | 15.752 | 19.005 | 23035.1 |
| `compound` | `adversarial` | 10.00% | `BitsetHNSW` | 0.917 | 12.179 | 16.365 | 12.173 | 16.360 | 20316.8 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 17.286 | 19.371 | 17.281 | 19.366 | 31551.5 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 14.092 | 14.466 | 14.087 | 14.460 | 35551.5 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 22.563 | 24.156 | 22.557 | 24.149 | 35551.5 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.997 | 14.514 | 15.230 | 14.505 | 15.225 | 37999.6 |
| `compound` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 23.141 | 24.475 | 23.137 | 24.471 | 37999.6 |
| `compound` | `adversarial` | 25.00% | `BitsetHNSW` | 0.950 | 12.952 | 15.341 | 12.942 | 15.333 | 9552.5 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 29.628 | 36.288 | 29.624 | 36.280 | 75888.0 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.977 | 21.336 | 21.797 | 21.333 | 21.793 | 79888.0 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 39.606 | 43.935 | 39.603 | 43.931 | 79888.0 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 22.549 | 23.555 | 22.546 | 23.551 | 81686.1 |
| `compound` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 42.243 | 46.533 | 42.234 | 46.526 | 81686.1 |
| `compound` | `adversarial` | 50.00% | `BitsetHNSW` | 0.987 | 18.617 | 19.733 | 18.613 | 19.729 | 2733.1 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 29/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 43/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 3/72 cells below 0.98 recall (worst 0.967).
- `UpfrontSQ4ExactSIMD`: ≤ ExactSIMD p50 in 1/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 32/72 cells; ≤ UpfrontQuantExactSIMD p50 in 21/72 cells; 0/72 cells below 0.98 recall (worst 0.990).
- `BudgetSQ4HNSW`: ≤ ExactSIMD p50 in 12/72 cells; ≤ UpfrontQuantExactSIMD p50 in 22/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BitsetHNSW`: ≤ ExactSIMD p50 in 21/72 cells; ≤ UpfrontQuantExactSIMD p50 in 20/72 cells; 43/72 cells below 0.98 recall (worst 0.857).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 136001750 | 19218146 |
| `fp32_vectors` | 307200268 | 284519600 |
| `roaring_predicate_index` | 7838916 | 5287397 |
| `quant_1bit_sidecar` | 9600266 | 9603177 |
| `quant_sq4_sidecar` | 38403820 | 28372439 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 315039184 | 289806997 | 0.711 | 0.954 | 1.026 | 1.019 |
| `UpfrontQuantExactSIMD` | 324639450 | 299410174 | 0.732 | 0.986 | 1.057 | 1.052 |
| `UpfrontSQ4ExactSIMD` | 353443004 | 318179436 | 0.797 | 1.048 | 1.151 | 1.118 |
| `BudgetQuantHNSW` | 460641200 | 318628320 | 1.039 | 1.049 | 1.499 | 1.120 |
| `BudgetSQ4HNSW` | 489444754 | 337397582 | 1.104 | 1.111 | 1.593 | 1.186 |
| `BitsetHNSW` | 451040934 | 309025143 | 1.018 | 1.017 | 1.468 | 1.086 |

## Public `glove-100-angular`

## Dataset `glove-100-angular`

Public source **glove-100-angular** from `https://ann-benchmarks.com/glove-100-angular.hdf5` (SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`). Deterministic subset **N=50000**, **D=100**, **Q=50**, unit-normalized.

Measured on **N=50000**, **D=100**, **Q=50** `glove-100-angular` vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build wall **18.32s**, build CPU **18.32s**. Sidecar build wall/CPU **0.00s / 0.00s**. Unfiltered Recall@10 = **0.9180**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.997`, `alpha_lat=0.125`. QuantGraph `r_hw=0.000`, `alpha_lat=0.000`, FP32 floor=True.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 1.080 | 1.330 | 1.079 | 1.405 | 1.098 | 5972.7 | 22000128 | 0.647 |
| `UpfrontQuantExactSIMD` | 0.994 | 0.930 | 1.232 | 1.490 | 1.230 | 1.571 | 1.246 | 7885.8 | 22800128 | 0.671 |
| `UpfrontSQ4ExactSIMD` | 1.000 | 1.000 | 1.608 | 1.856 | 1.606 | 1.936 | 1.634 | 7885.8 | 24500928 | 0.721 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 1.309 | 1.470 | 1.307 | 1.464 | 1.315 | 7574.6 | 56800128 | 1.082 |
| `BudgetSQ4HNSW` | 1.000 | 1.000 | 1.630 | 1.883 | 1.628 | 1.966 | 1.657 | 7574.6 | 58500928 | 1.132 |
| `BitsetHNSW` | 0.990 | 0.918 | 4.068 | 5.230 | 4.065 | 5.850 | 4.123 | 30314.2 | 56000128 | 1.059 |

Plain HNSW graph **34000000 bytes**, FP32 vectors **20000000 bytes**, 1-bit sidecar **800000 bytes**, predicate index **2000128 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.025 | 0.037 | 0.024 | 6.145 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.024 | 0.175 | 0.023 | 6.295 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.023 | 0.071 | 0.022 | 0.070 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.026 | 0.078 | 0.025 | 0.077 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.025 | 0.076 | 0.025 | 6.196 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BitsetHNSW` | 1.000 | 6.637 | 10.389 | 6.634 | 26.442 | 50086.8 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.028 | 0.104 | 0.028 | 0.103 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.029 | 0.125 | 0.028 | 0.124 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.025 | 0.079 | 0.025 | 0.078 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.028 | 0.076 | 0.028 | 0.075 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.028 | 0.082 | 0.028 | 0.082 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `BitsetHNSW` | 1.000 | 6.243 | 8.583 | 6.242 | 8.581 | 50086.8 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.056 | 0.070 | 0.055 | 0.069 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.058 | 0.115 | 0.057 | 0.114 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.091 | 0.148 | 0.090 | 0.147 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.115 | 0.054 | 0.114 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.054 | 0.160 | 0.054 | 0.160 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `BitsetHNSW` | 1.000 | 4.405 | 5.351 | 4.404 | 5.342 | 47135.7 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.093 | 0.199 | 0.093 | 0.198 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.095 | 0.210 | 0.094 | 0.209 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.155 | 0.219 | 0.154 | 0.218 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.089 | 0.146 | 0.088 | 0.145 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.088 | 0.195 | 0.087 | 0.194 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `BitsetHNSW` | 1.000 | 3.469 | 4.284 | 3.468 | 4.281 | 41942.5 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.580 | 0.787 | 0.579 | 0.784 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.589 | 0.680 | 0.587 | 0.679 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.802 | 1.114 | 0.800 | 1.111 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.583 | 0.731 | 0.582 | 0.680 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.577 | 0.673 | 0.575 | 0.671 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `BitsetHNSW` | 1.000 | 2.167 | 2.955 | 2.164 | 2.952 | 23493.8 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.295 | 1.635 | 1.290 | 1.631 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.446 | 1.699 | 1.443 | 1.695 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.770 | 2.154 | 1.767 | 2.150 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.504 | 1.761 | 1.501 | 1.758 | 7507.0 |
| `equality` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 1.842 | 2.182 | 1.839 | 2.178 | 7507.0 |
| `equality` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.994 | 2.073 | 2.442 | 2.070 | 2.439 | 15287.3 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 2.013 | 2.521 | 2.010 | 2.518 | 12504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.994 | 2.471 | 2.907 | 2.468 | 2.904 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.240 | 3.560 | 3.233 | 3.557 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.998 | 2.711 | 3.060 | 2.696 | 3.057 | 17705.2 |
| `equality` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 3.417 | 3.764 | 3.414 | 3.761 | 17705.2 |
| `equality` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.980 | 2.124 | 2.373 | 2.121 | 2.370 | 7462.0 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 3.237 | 4.348 | 3.234 | 4.345 | 25004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.970 | 3.778 | 3.977 | 3.775 | 3.969 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.368 | 8.481 | 5.364 | 8.477 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 4.246 | 4.773 | 4.243 | 4.769 | 30575.9 |
| `equality` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 5.575 | 8.667 | 5.571 | 8.664 | 30575.9 |
| `equality` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.958 | 2.985 | 4.876 | 2.981 | 4.872 | 4276.4 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.022 | 0.033 | 0.021 | 0.031 | 20.8 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.022 | 0.026 | 0.021 | 0.025 | 20.8 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.021 | 0.031 | 0.021 | 6.153 | 20.8 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.024 | 0.076 | 0.024 | 0.075 | 20.8 |
| `equality` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.025 | 0.074 | 0.024 | 0.073 | 20.8 |
| `equality` | `positive` | 0.05% | `BitsetHNSW` | 1.000 | 6.577 | 9.087 | 6.571 | 37.990 | 50086.8 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.028 | 0.105 | 0.027 | 0.104 | 51.5 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.076 | 0.025 | 0.076 | 51.5 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.025 | 0.071 | 0.024 | 0.071 | 51.5 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.028 | 0.119 | 0.028 | 0.118 | 51.5 |
| `equality` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.029 | 0.083 | 0.028 | 0.082 | 51.5 |
| `equality` | `positive` | 0.10% | `BitsetHNSW` | 1.000 | 6.413 | 6.922 | 6.401 | 6.919 | 50086.8 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.055 | 0.072 | 0.054 | 0.071 | 258.5 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.058 | 0.079 | 0.057 | 0.078 | 517.1 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.092 | 0.152 | 0.092 | 0.151 | 517.1 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.055 | 0.119 | 0.055 | 0.118 | 258.5 |
| `equality` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.056 | 0.125 | 0.055 | 0.124 | 258.5 |
| `equality` | `positive` | 0.50% | `BitsetHNSW` | 1.000 | 4.350 | 5.540 | 4.348 | 5.537 | 46533.8 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.090 | 0.185 | 0.089 | 0.184 | 509.3 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.096 | 0.170 | 0.095 | 0.169 | 1018.6 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.152 | 0.277 | 0.152 | 0.276 | 1018.6 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.090 | 0.153 | 0.089 | 0.152 | 509.3 |
| `equality` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.089 | 0.157 | 0.089 | 0.156 | 509.3 |
| `equality` | `positive` | 1.00% | `BitsetHNSW` | 1.000 | 3.377 | 4.311 | 3.369 | 4.308 | 40701.3 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.525 | 0.737 | 0.522 | 0.735 | 2508.8 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.540 | 0.656 | 0.538 | 0.654 | 5017.7 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.758 | 0.918 | 0.756 | 0.915 | 5017.7 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.524 | 0.558 | 0.522 | 0.557 | 2508.8 |
| `equality` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.521 | 0.558 | 0.519 | 0.556 | 2508.8 |
| `equality` | `positive` | 5.00% | `BitsetHNSW` | 0.998 | 1.836 | 2.480 | 1.834 | 2.477 | 21568.2 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.175 | 1.458 | 1.171 | 1.454 | 5008.5 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.998 | 1.364 | 1.484 | 1.361 | 1.471 | 9008.5 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.670 | 1.843 | 1.667 | 1.840 | 9008.5 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.994 | 1.389 | 1.523 | 1.387 | 1.520 | 7512.4 |
| `equality` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 1.696 | 1.839 | 1.693 | 1.836 | 7512.4 |
| `equality` | `positive` | 10.00% | `BitsetHNSW` | 0.988 | 1.895 | 2.345 | 1.891 | 2.342 | 13633.0 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 2.261 | 2.846 | 2.257 | 2.843 | 12509.2 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 2.702 | 2.873 | 2.699 | 2.870 | 16509.2 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.432 | 3.624 | 3.429 | 3.621 | 16509.2 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.996 | 3.003 | 4.157 | 3.000 | 4.153 | 17666.8 |
| `equality` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 3.727 | 6.067 | 3.724 | 6.063 | 17666.8 |
| `equality` | `positive` | 25.00% | `BitsetHNSW` | 0.976 | 2.458 | 3.593 | 2.455 | 3.589 | 6809.8 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 2.903 | 3.754 | 2.900 | 3.750 | 25012.4 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.966 | 3.510 | 3.686 | 3.507 | 3.683 | 29012.4 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.987 | 5.196 | 4.984 | 5.187 | 29012.4 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 3.859 | 3.981 | 3.852 | 3.978 | 30509.5 |
| `equality` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 5.250 | 5.392 | 5.247 | 5.389 | 30509.5 |
| `equality` | `positive` | 50.00% | `BitsetHNSW` | 0.956 | 2.668 | 2.808 | 2.664 | 2.805 | 4022.1 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.026 | 0.041 | 0.025 | 0.038 | 21.9 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.025 | 0.036 | 0.025 | 0.035 | 21.9 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.027 | 0.081 | 0.026 | 0.080 | 21.9 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.029 | 0.041 | 0.028 | 0.040 | 21.9 |
| `equality` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.028 | 0.038 | 0.027 | 0.037 | 21.9 |
| `equality` | `adversarial` | 0.05% | `BitsetHNSW` | 1.000 | 6.563 | 8.840 | 6.561 | 8.837 | 50086.8 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.044 | 0.054 | 0.043 | 0.052 | 49.3 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.045 | 0.077 | 0.045 | 0.076 | 49.3 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.044 | 0.089 | 0.043 | 0.089 | 49.3 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.083 | 0.047 | 0.083 | 49.3 |
| `equality` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.048 | 0.102 | 0.047 | 0.102 | 49.3 |
| `equality` | `adversarial` | 0.10% | `BitsetHNSW` | 1.000 | 6.366 | 8.313 | 6.363 | 8.309 | 50086.8 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.176 | 0.293 | 0.176 | 0.292 | 250.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.178 | 0.244 | 0.178 | 0.244 | 500.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.195 | 0.287 | 0.194 | 0.286 | 500.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.179 | 0.229 | 0.178 | 0.228 | 250.0 |
| `equality` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.178 | 0.240 | 0.177 | 0.239 | 250.0 |
| `equality` | `adversarial` | 0.50% | `BitsetHNSW` | 1.000 | 4.781 | 6.296 | 4.779 | 6.293 | 48017.5 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.341 | 0.498 | 0.340 | 0.497 | 500.6 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.343 | 0.403 | 0.343 | 0.402 | 1001.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.382 | 0.488 | 0.381 | 0.486 | 1001.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.344 | 0.371 | 0.344 | 0.371 | 500.6 |
| `equality` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.347 | 0.359 | 0.346 | 0.358 | 500.6 |
| `equality` | `adversarial` | 1.00% | `BitsetHNSW` | 1.000 | 4.093 | 5.376 | 4.090 | 5.372 | 44015.8 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.324 | 1.590 | 1.323 | 1.587 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.358 | 1.458 | 1.356 | 1.456 | 5004.7 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.567 | 1.724 | 1.565 | 1.720 | 5004.7 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.357 | 1.457 | 1.355 | 1.455 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 1.357 | 1.419 | 1.355 | 1.417 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `BitsetHNSW` | 0.990 | 3.024 | 3.974 | 3.020 | 3.971 | 25609.6 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.244 | 2.689 | 2.241 | 2.686 | 5004.7 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.411 | 2.526 | 2.409 | 2.523 | 9004.7 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.729 | 2.960 | 2.725 | 2.919 | 9004.7 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.996 | 2.468 | 2.580 | 2.465 | 2.577 | 7506.8 |
| `equality` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 2.761 | 2.935 | 2.758 | 2.917 | 7506.8 |
| `equality` | `adversarial` | 10.00% | `BitsetHNSW` | 0.996 | 3.166 | 3.843 | 3.164 | 3.840 | 16017.4 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 2.914 | 3.816 | 2.911 | 3.812 | 12509.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.988 | 3.368 | 3.512 | 3.364 | 3.509 | 16509.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.091 | 4.465 | 4.082 | 4.462 | 16509.7 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.998 | 3.620 | 3.897 | 3.617 | 3.887 | 17720.8 |
| `equality` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 4.343 | 4.502 | 4.341 | 4.499 | 17720.8 |
| `equality` | `adversarial` | 25.00% | `BitsetHNSW` | 0.974 | 3.181 | 3.445 | 3.178 | 3.442 | 8016.3 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 3.639 | 5.321 | 3.636 | 5.318 | 25019.1 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.970 | 4.215 | 6.028 | 4.212 | 6.019 | 29019.1 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.709 | 5.914 | 5.706 | 5.911 | 29019.1 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.996 | 4.571 | 4.746 | 4.566 | 4.741 | 30631.8 |
| `equality` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 5.998 | 6.733 | 5.994 | 6.726 | 30631.8 |
| `equality` | `adversarial` | 50.00% | `BitsetHNSW` | 0.956 | 3.630 | 4.016 | 3.627 | 4.013 | 4396.1 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.043 | 0.028 | 0.041 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.045 | 0.026 | 0.044 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.026 | 0.043 | 0.026 | 0.042 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.029 | 0.080 | 0.028 | 0.079 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.029 | 0.086 | 0.029 | 0.085 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BitsetHNSW` | 1.000 | 6.879 | 9.861 | 6.876 | 9.852 | 50086.8 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.030 | 0.049 | 0.030 | 0.048 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.030 | 0.091 | 0.029 | 0.091 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.028 | 0.084 | 0.028 | 0.084 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.032 | 0.120 | 0.032 | 0.119 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.032 | 0.084 | 0.031 | 0.083 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BitsetHNSW` | 1.000 | 6.517 | 8.739 | 6.515 | 8.735 | 50086.8 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.051 | 0.069 | 0.050 | 0.067 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.050 | 0.063 | 0.049 | 0.062 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.067 | 0.098 | 0.067 | 0.097 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.053 | 0.114 | 0.052 | 0.113 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.054 | 0.116 | 0.053 | 0.116 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `BitsetHNSW` | 1.000 | 4.543 | 6.194 | 4.541 | 6.191 | 47345.4 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.081 | 0.095 | 0.080 | 0.091 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.079 | 0.101 | 0.078 | 0.101 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.113 | 0.156 | 0.113 | 0.155 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.082 | 0.152 | 0.081 | 0.151 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.082 | 0.135 | 0.081 | 0.135 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `BitsetHNSW` | 1.000 | 3.569 | 4.442 | 3.567 | 4.439 | 42337.3 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.361 | 0.415 | 0.360 | 0.405 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.388 | 0.480 | 0.387 | 0.478 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.589 | 0.716 | 0.587 | 0.714 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.374 | 0.496 | 0.372 | 0.494 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.374 | 0.450 | 0.373 | 0.448 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.998 | 1.802 | 2.659 | 1.800 | 2.656 | 23462.8 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 0.719 | 0.810 | 0.716 | 0.806 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.910 | 0.967 | 0.907 | 0.963 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.225 | 1.637 | 1.222 | 1.634 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.990 | 1.132 | 1.325 | 1.128 | 1.315 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 1.567 | 1.740 | 1.563 | 1.736 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.994 | 1.583 | 2.517 | 1.580 | 2.513 | 14989.5 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 1.277 | 1.490 | 1.273 | 1.486 | 12500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.988 | 1.721 | 1.969 | 1.718 | 1.966 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.464 | 2.555 | 2.461 | 2.552 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.994 | 1.964 | 2.185 | 1.961 | 2.181 | 17695.3 |
| `range` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 2.687 | 2.817 | 2.679 | 2.813 | 17695.3 |
| `range` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.980 | 1.469 | 1.662 | 1.466 | 1.658 | 7534.8 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 2.107 | 2.880 | 2.104 | 2.376 | 25000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.982 | 2.692 | 2.913 | 2.689 | 2.909 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.216 | 6.830 | 4.212 | 6.827 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 3.000 | 3.127 | 2.996 | 3.123 | 30578.4 |
| `range` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 4.481 | 5.205 | 4.478 | 5.201 | 30578.4 |
| `range` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.956 | 1.857 | 2.321 | 1.854 | 2.317 | 4278.4 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.116 | 0.027 | 0.113 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.027 | 0.117 | 0.027 | 0.117 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.026 | 0.041 | 0.026 | 0.040 | 25.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.036 | 0.030 | 0.035 | 25.0 |
| `range` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.030 | 0.080 | 0.030 | 0.080 | 25.0 |
| `range` | `positive` | 0.05% | `BitsetHNSW` | 1.000 | 6.426 | 8.086 | 6.424 | 8.083 | 50086.8 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.032 | 0.124 | 0.031 | 0.123 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.031 | 0.126 | 0.030 | 0.126 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.030 | 0.084 | 0.029 | 0.083 | 50.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.094 | 0.033 | 0.093 | 50.0 |
| `range` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.034 | 0.126 | 0.033 | 0.126 | 50.0 |
| `range` | `positive` | 0.10% | `BitsetHNSW` | 1.000 | 6.781 | 9.218 | 6.779 | 9.215 | 50086.8 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.056 | 0.073 | 0.056 | 0.072 | 250.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.061 | 0.122 | 0.060 | 0.122 | 500.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.095 | 0.162 | 0.095 | 0.162 | 500.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.059 | 0.124 | 0.058 | 0.123 | 250.0 |
| `range` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.059 | 0.158 | 0.059 | 0.157 | 250.0 |
| `range` | `positive` | 0.50% | `BitsetHNSW` | 1.000 | 4.566 | 5.926 | 4.564 | 5.923 | 46291.4 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.088 | 0.193 | 0.087 | 0.192 | 500.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.096 | 0.207 | 0.095 | 0.206 | 1000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.157 | 0.187 | 0.156 | 0.187 | 1000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.091 | 0.102 | 0.090 | 0.101 | 500.0 |
| `range` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.091 | 0.154 | 0.090 | 0.153 | 500.0 |
| `range` | `positive` | 1.00% | `BitsetHNSW` | 1.000 | 3.492 | 4.569 | 3.490 | 4.566 | 40159.6 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.395 | 0.547 | 0.394 | 0.545 | 2500.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.409 | 0.544 | 0.407 | 0.542 | 5000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.613 | 0.728 | 0.611 | 0.725 | 5000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.393 | 0.469 | 0.392 | 0.468 | 2500.0 |
| `range` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.397 | 0.535 | 0.396 | 0.533 | 2500.0 |
| `range` | `positive` | 5.00% | `BitsetHNSW` | 1.000 | 1.715 | 2.158 | 1.712 | 2.155 | 20779.8 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 0.730 | 0.874 | 0.728 | 0.871 | 5000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.921 | 1.060 | 0.918 | 1.057 | 9000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.228 | 1.376 | 1.225 | 1.373 | 9000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 0.951 | 1.023 | 0.949 | 1.019 | 7500.0 |
| `range` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 1.267 | 1.369 | 1.264 | 1.366 | 7500.0 |
| `range` | `positive` | 10.00% | `BitsetHNSW` | 0.996 | 1.337 | 1.688 | 1.334 | 1.685 | 12745.3 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 1.276 | 1.551 | 1.270 | 1.548 | 12500.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.996 | 1.750 | 1.896 | 1.747 | 1.892 | 16500.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.468 | 2.712 | 2.465 | 2.570 | 16500.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.996 | 1.938 | 2.108 | 1.935 | 2.105 | 17624.9 |
| `range` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 2.775 | 4.793 | 2.772 | 4.789 | 17624.9 |
| `range` | `positive` | 25.00% | `BitsetHNSW` | 0.982 | 1.414 | 2.423 | 1.411 | 2.406 | 6370.7 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 2.173 | 2.725 | 2.169 | 2.720 | 25000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.964 | 2.734 | 3.154 | 2.729 | 3.149 | 29000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.217 | 4.393 | 4.213 | 4.390 | 29000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 3.080 | 3.309 | 3.077 | 3.305 | 30360.9 |
| `range` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 4.504 | 5.323 | 4.501 | 5.319 | 30360.9 |
| `range` | `positive` | 50.00% | `BitsetHNSW` | 0.956 | 1.825 | 2.050 | 1.822 | 2.046 | 3777.1 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.038 | 0.027 | 0.036 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.033 | 0.026 | 0.032 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.026 | 0.069 | 0.026 | 0.069 | 25.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.077 | 0.029 | 0.076 | 25.0 |
| `range` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.029 | 0.078 | 0.029 | 0.077 | 25.0 |
| `range` | `adversarial` | 0.05% | `BitsetHNSW` | 1.000 | 6.433 | 7.440 | 6.431 | 7.437 | 50086.8 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.030 | 0.095 | 0.030 | 0.094 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.029 | 0.080 | 0.028 | 0.080 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.028 | 0.112 | 0.028 | 0.112 | 50.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.032 | 0.085 | 0.031 | 0.085 | 50.0 |
| `range` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.032 | 0.078 | 0.031 | 0.077 | 50.0 |
| `range` | `adversarial` | 0.10% | `BitsetHNSW` | 1.000 | 6.346 | 9.885 | 6.344 | 9.873 | 50086.8 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.052 | 0.067 | 0.052 | 0.066 | 250.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.051 | 0.064 | 0.051 | 0.063 | 500.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.067 | 0.128 | 0.067 | 0.127 | 500.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.115 | 0.054 | 0.115 | 250.0 |
| `range` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.053 | 0.109 | 0.053 | 0.108 | 250.0 |
| `range` | `adversarial` | 0.50% | `BitsetHNSW` | 1.000 | 4.763 | 5.585 | 4.761 | 5.582 | 47948.1 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.081 | 0.094 | 0.081 | 0.093 | 500.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.083 | 0.103 | 0.082 | 0.102 | 1000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.119 | 0.205 | 0.118 | 0.204 | 1000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.085 | 0.136 | 0.084 | 0.135 | 500.0 |
| `range` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.086 | 0.148 | 0.085 | 0.148 | 500.0 |
| `range` | `adversarial` | 1.00% | `BitsetHNSW` | 1.000 | 3.965 | 5.356 | 3.962 | 5.353 | 44461.6 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.367 | 0.462 | 0.366 | 0.460 | 2500.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.395 | 0.476 | 0.392 | 0.475 | 5000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.594 | 0.748 | 0.592 | 0.745 | 5000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.385 | 0.448 | 0.383 | 0.446 | 2500.0 |
| `range` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.383 | 0.459 | 0.381 | 0.458 | 2500.0 |
| `range` | `adversarial` | 5.00% | `BitsetHNSW` | 1.000 | 2.412 | 3.832 | 2.408 | 3.828 | 29533.5 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 0.728 | 0.799 | 0.725 | 0.794 | 5000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.914 | 0.984 | 0.912 | 0.977 | 9000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.223 | 1.361 | 1.220 | 1.358 | 9000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.994 | 0.958 | 1.050 | 0.956 | 1.047 | 7500.0 |
| `range` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 1.262 | 1.366 | 1.259 | 1.363 | 7500.0 |
| `range` | `adversarial` | 10.00% | `BitsetHNSW` | 0.994 | 1.898 | 3.145 | 1.895 | 3.143 | 20427.4 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 1.271 | 1.479 | 1.268 | 1.476 | 12500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.986 | 1.719 | 1.785 | 1.716 | 1.781 | 16500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.464 | 2.570 | 2.461 | 2.567 | 16500.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.994 | 1.942 | 2.073 | 1.939 | 2.070 | 17752.3 |
| `range` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 2.654 | 2.795 | 2.650 | 2.792 | 17752.3 |
| `range` | `adversarial` | 25.00% | `BitsetHNSW` | 0.964 | 1.561 | 2.226 | 1.558 | 2.223 | 10064.2 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 2.095 | 2.455 | 2.092 | 2.450 | 25000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.960 | 2.670 | 2.934 | 2.667 | 2.813 | 29000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.171 | 4.272 | 4.168 | 4.265 | 29000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.994 | 2.982 | 3.119 | 2.978 | 3.117 | 30719.4 |
| `range` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 4.393 | 4.526 | 4.389 | 4.523 | 30719.4 |
| `range` | `adversarial` | 50.00% | `BitsetHNSW` | 0.956 | 1.893 | 2.208 | 1.890 | 2.205 | 5192.2 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.039 | 0.050 | 0.038 | 0.046 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.038 | 0.109 | 0.038 | 0.108 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.038 | 0.084 | 0.037 | 0.083 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.130 | 0.041 | 0.129 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.042 | 0.091 | 0.041 | 0.091 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BitsetHNSW` | 1.000 | 6.434 | 7.315 | 6.431 | 7.312 | 50086.8 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.052 | 0.101 | 0.051 | 0.101 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.046 | 0.062 | 0.045 | 0.061 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.044 | 0.073 | 0.044 | 0.072 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.095 | 0.047 | 0.094 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.048 | 0.109 | 0.047 | 0.109 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BitsetHNSW` | 1.000 | 9.555 | 10.632 | 9.552 | 10.627 | 50086.8 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.099 | 0.194 | 0.099 | 0.193 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.092 | 0.153 | 0.091 | 0.153 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.107 | 0.158 | 0.106 | 0.157 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.093 | 0.149 | 0.093 | 0.149 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.093 | 0.147 | 0.092 | 0.146 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `BitsetHNSW` | 1.000 | 5.564 | 8.654 | 5.562 | 8.650 | 47470.5 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.191 | 0.221 | 0.190 | 0.220 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.186 | 0.268 | 0.185 | 0.268 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.235 | 0.334 | 0.234 | 0.333 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.189 | 0.274 | 0.188 | 0.273 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.185 | 0.250 | 0.185 | 0.249 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `BitsetHNSW` | 1.000 | 3.500 | 4.787 | 3.498 | 4.784 | 39184.3 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.832 | 1.110 | 0.830 | 1.108 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.843 | 1.063 | 0.841 | 1.061 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.051 | 1.399 | 1.049 | 1.396 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.836 | 1.047 | 0.835 | 1.043 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.825 | 1.077 | 0.823 | 1.074 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.998 | 2.529 | 3.297 | 2.525 | 3.294 | 24254.4 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.761 | 2.188 | 1.758 | 2.184 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.936 | 2.345 | 1.932 | 2.342 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.286 | 3.223 | 2.282 | 3.217 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.992 | 1.981 | 2.626 | 1.979 | 2.621 | 7728.2 |
| `compound` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 2.292 | 2.453 | 2.289 | 2.450 | 7728.2 |
| `compound` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.988 | 2.528 | 2.996 | 2.525 | 2.993 | 14838.6 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 2.956 | 3.424 | 2.953 | 3.420 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.996 | 3.268 | 3.554 | 3.263 | 3.551 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.866 | 4.514 | 3.863 | 4.511 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.996 | 3.304 | 3.419 | 3.300 | 3.415 | 11423.4 |
| `compound` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 3.746 | 3.870 | 3.743 | 3.867 | 11423.4 |
| `compound` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.986 | 3.442 | 3.837 | 3.439 | 3.833 | 11164.9 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 4.451 | 5.138 | 4.448 | 5.135 | 17190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 4.957 | 5.229 | 4.952 | 5.225 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.994 | 6.263 | 5.991 | 6.258 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.994 | 5.236 | 5.451 | 5.233 | 5.448 | 22634.1 |
| `compound` | `uncorrelated` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 6.228 | 6.862 | 6.224 | 6.858 | 22634.1 |
| `compound` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.970 | 4.442 | 4.628 | 4.439 | 4.623 | 5813.2 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.053 | 0.066 | 0.053 | 0.065 | 29.5 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.049 | 0.064 | 0.049 | 0.063 | 29.5 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.048 | 0.096 | 0.048 | 0.095 | 29.5 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.052 | 0.077 | 0.052 | 0.076 | 29.5 |
| `compound` | `positive` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.051 | 0.063 | 0.051 | 0.062 | 29.5 |
| `compound` | `positive` | 0.05% | `BitsetHNSW` | 1.000 | 6.604 | 7.948 | 6.602 | 7.945 | 50086.8 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.069 | 0.086 | 0.069 | 0.085 | 57.9 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.068 | 7.976 | 0.068 | 7.975 | 62.3 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.066 | 0.084 | 0.065 | 0.084 | 62.3 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.069 | 0.084 | 0.068 | 0.080 | 57.9 |
| `compound` | `positive` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.070 | 0.122 | 0.069 | 0.121 | 57.9 |
| `compound` | `positive` | 0.10% | `BitsetHNSW` | 1.000 | 6.460 | 8.235 | 6.458 | 8.232 | 50086.8 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.199 | 0.341 | 0.198 | 0.340 | 286.5 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.199 | 0.334 | 0.199 | 0.333 | 572.9 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.229 | 0.340 | 0.228 | 0.339 | 572.9 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.197 | 0.281 | 0.197 | 0.280 | 286.5 |
| `compound` | `positive` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.198 | 0.316 | 0.197 | 0.315 | 286.5 |
| `compound` | `positive` | 0.50% | `BitsetHNSW` | 1.000 | 4.586 | 5.891 | 4.584 | 5.888 | 46153.3 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.370 | 0.514 | 0.369 | 0.513 | 466.9 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.368 | 0.500 | 0.367 | 0.499 | 933.8 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.421 | 0.553 | 0.420 | 0.552 | 933.8 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.363 | 0.458 | 0.362 | 0.457 | 466.9 |
| `compound` | `positive` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.370 | 0.496 | 0.369 | 0.495 | 466.9 |
| `compound` | `positive` | 1.00% | `BitsetHNSW` | 1.000 | 3.953 | 5.152 | 3.951 | 5.150 | 42111.9 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.791 | 2.236 | 1.789 | 2.232 | 2682.2 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.785 | 2.174 | 1.782 | 2.171 | 5364.4 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.233 | 2.629 | 2.229 | 2.626 | 5364.4 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.717 | 2.115 | 1.714 | 2.111 | 2682.2 |
| `compound` | `positive` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 1.705 | 1.867 | 1.703 | 1.865 | 2682.2 |
| `compound` | `positive` | 5.00% | `BitsetHNSW` | 0.998 | 3.144 | 3.641 | 3.141 | 3.638 | 21407.4 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 2.843 | 3.623 | 2.840 | 3.610 | 6902.2 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.078 | 3.273 | 3.069 | 3.269 | 10902.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.522 | 3.854 | 3.519 | 3.850 | 10902.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.992 | 3.096 | 3.435 | 3.092 | 3.431 | 10349.9 |
| `compound` | `positive` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 3.479 | 3.766 | 3.476 | 3.762 | 10349.9 |
| `compound` | `positive` | 10.00% | `BitsetHNSW` | 0.990 | 3.242 | 3.553 | 3.239 | 3.481 | 11182.7 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 5.513 | 5.894 | 5.509 | 5.890 | 28729.4 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.962 | 6.179 | 6.386 | 6.175 | 6.383 | 32729.4 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.902 | 8.748 | 7.899 | 8.732 | 32729.4 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 6.476 | 6.700 | 6.473 | 6.697 | 34125.7 |
| `compound` | `positive` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 8.104 | 8.379 | 8.101 | 8.376 | 34125.7 |
| `compound` | `positive` | 25.00% | `BitsetHNSW` | 0.958 | 5.150 | 5.361 | 5.146 | 5.357 | 3681.2 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 7.263 | 7.751 | 7.260 | 7.740 | 47751.4 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.930 | 7.918 | 8.191 | 7.915 | 8.188 | 51751.4 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.826 | 11.161 | 10.822 | 11.157 | 51751.4 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.994 | 8.257 | 8.601 | 8.253 | 8.597 | 51865.6 |
| `compound` | `positive` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 11.098 | 11.524 | 11.094 | 11.521 | 51865.6 |
| `compound` | `positive` | 50.00% | `BitsetHNSW` | 0.918 | 6.666 | 6.947 | 6.663 | 6.943 | 2454.6 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.041 | 0.124 | 0.040 | 0.122 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.039 | 0.111 | 0.038 | 0.110 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.038 | 0.144 | 0.037 | 0.144 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.095 | 0.041 | 0.094 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BudgetSQ4HNSW` | 1.000 | 0.042 | 0.101 | 0.041 | 0.100 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BitsetHNSW` | 1.000 | 6.390 | 7.927 | 6.388 | 7.924 | 50086.8 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.049 | 0.062 | 0.049 | 0.060 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.046 | 0.054 | 0.046 | 0.054 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.045 | 0.096 | 0.045 | 0.095 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.049 | 0.100 | 0.049 | 0.100 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BudgetSQ4HNSW` | 1.000 | 0.049 | 0.111 | 0.049 | 0.110 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BitsetHNSW` | 1.000 | 6.307 | 7.946 | 6.304 | 7.943 | 50086.8 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.101 | 0.130 | 0.100 | 0.129 | 245.5 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.097 | 0.152 | 0.096 | 0.151 | 491.0 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.111 | 0.196 | 0.111 | 0.195 | 491.0 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.100 | 0.161 | 0.099 | 0.161 | 245.5 |
| `compound` | `adversarial` | 0.50% | `BudgetSQ4HNSW` | 1.000 | 0.099 | 0.153 | 0.099 | 0.152 | 245.5 |
| `compound` | `adversarial` | 0.50% | `BitsetHNSW` | 1.000 | 4.922 | 6.980 | 4.920 | 6.977 | 47807.6 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.179 | 0.230 | 0.178 | 0.229 | 549.9 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.170 | 0.268 | 0.170 | 0.268 | 1099.8 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.204 | 0.307 | 0.203 | 0.306 | 1099.8 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.175 | 0.239 | 0.175 | 0.238 | 549.9 |
| `compound` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 0.170 | 0.268 | 0.169 | 0.267 | 549.9 |
| `compound` | `adversarial` | 1.00% | `BitsetHNSW` | 1.000 | 4.183 | 5.905 | 4.180 | 5.896 | 43664.5 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.927 | 1.114 | 0.926 | 1.111 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.961 | 1.112 | 0.959 | 1.109 | 5220.6 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.140 | 1.415 | 1.137 | 1.413 | 5220.6 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.944 | 1.062 | 0.943 | 1.060 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 0.932 | 1.133 | 0.930 | 1.131 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `BitsetHNSW` | 0.998 | 2.898 | 4.503 | 2.896 | 4.500 | 29309.7 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 1.777 | 1.955 | 1.775 | 1.952 | 4130.9 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.901 | 2.028 | 1.898 | 2.025 | 8112.6 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.176 | 2.376 | 2.172 | 2.370 | 8112.6 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.996 | 1.990 | 2.153 | 1.988 | 2.150 | 5634.9 |
| `compound` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 2.275 | 2.428 | 2.272 | 2.425 | 5634.9 |
| `compound` | `adversarial` | 10.00% | `BitsetHNSW` | 0.998 | 3.184 | 4.625 | 3.181 | 4.622 | 22795.2 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 2.681 | 2.944 | 2.678 | 2.941 | 7899.3 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 3.027 | 3.220 | 3.023 | 3.217 | 11899.3 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.525 | 3.742 | 3.522 | 3.739 | 11899.3 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.998 | 3.130 | 3.515 | 3.127 | 3.511 | 11866.5 |
| `compound` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 3.563 | 3.973 | 3.560 | 3.969 | 11866.5 |
| `compound` | `adversarial` | 25.00% | `BitsetHNSW` | 0.984 | 3.382 | 4.322 | 3.379 | 4.319 | 14508.0 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 4.382 | 5.497 | 4.379 | 5.493 | 19111.1 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.976 | 4.896 | 5.102 | 4.893 | 5.099 | 23111.1 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.053 | 6.642 | 6.050 | 6.632 | 23111.1 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.996 | 5.308 | 6.806 | 5.304 | 6.566 | 24702.9 |
| `compound` | `adversarial` | 50.00% | `BudgetSQ4HNSW` | 1.000 | 6.295 | 6.842 | 6.289 | 6.839 | 24702.9 |
| `compound` | `adversarial` | 50.00% | `BitsetHNSW` | 0.952 | 4.314 | 4.847 | 4.310 | 4.843 | 6620.1 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 47/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 25/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 8/72 cells below 0.98 recall (worst 0.930).
- `UpfrontSQ4ExactSIMD`: ≤ ExactSIMD p50 in 17/72 cells; ≤ UpfrontQuantExactSIMD p50 in 16/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 15/72 cells; ≤ UpfrontQuantExactSIMD p50 in 18/72 cells; 0/72 cells below 0.98 recall (worst 0.990).
- `BudgetSQ4HNSW`: ≤ ExactSIMD p50 in 15/72 cells; ≤ UpfrontQuantExactSIMD p50 in 20/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BitsetHNSW`: ≤ ExactSIMD p50 in 10/72 cells; ≤ UpfrontQuantExactSIMD p50 in 16/72 cells; 13/72 cells below 0.98 recall (worst 0.918).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4423320 |
| `fp32_vectors` | 20000268 | 18577009 |
| `roaring_predicate_index` | 1963844 | 1309296 |
| `quant_1bit_sidecar` | 800266 | 691814 |
| `quant_sq4_sidecar` | 2501548 | 1927615 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 21964112 | 19886305 | 0.407 | 0.865 | 1.098 | 1.070 |
| `UpfrontQuantExactSIMD` | 22764378 | 20578119 | 0.422 | 0.895 | 1.138 | 1.108 |
| `UpfrontSQ4ExactSIMD` | 24465660 | 21813920 | 0.453 | 0.948 | 1.223 | 1.174 |
| `BudgetQuantHNSW` | 56766128 | 25001439 | 1.051 | 1.087 | 2.838 | 1.346 |
| `BudgetSQ4HNSW` | 58467410 | 26237240 | 1.083 | 1.141 | 2.923 | 1.412 |
| `BitsetHNSW` | 55965862 | 24309625 | 1.036 | 1.057 | 2.798 | 1.309 |

## Real 1M compiled crossover

N=**1000000**, D=**128**, Q=**30**, `hard_intrinsic`, equality predicates. HNSW graph built: **True**. `M=16`, `efConstruction=128`, `efSearch=100`. Build wall/CPU **553.98s / 553.89s**. Unfiltered Recall@10 = **0.6433**.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.


Measured on **N=1000000**, **D=128**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **553.98s**, build CPU **553.89s**. Sidecar build wall/CPU **0.00s / 0.00s**. Unfiltered Recall@10 = **0.6433**. Exact-scan floor **8500**. BudgetQuant `r_hw=4.614`, `alpha_lat=0.080`. QuantGraph `r_hw=0.000`, `alpha_lat=0.000`, FP32 floor=True.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 30.153 | 33.940 | 30.111 | 33.934 | 30.786 | 102531.4 | 550233856 | 0.809 |
| `UpfrontQuantExactSIMD` | 0.888 | 0.770 | 27.117 | 30.217 | 27.102 | 30.207 | 27.332 | 106531.4 | 566233856 | 0.833 |
| `UpfrontSQ4ExactSIMD` | 1.000 | 1.000 | 36.573 | 40.047 | 36.565 | 39.713 | 36.804 | 106531.4 | 614234880 | 0.903 |
| `BudgetQuantHNSW` | 0.947 | 0.907 | 28.789 | 32.059 | 28.781 | 31.704 | 28.980 | 111083.3 | 1246233856 | 1.080 |
| `BudgetSQ4HNSW` | 1.000 | 1.000 | 39.014 | 42.722 | 39.000 | 42.708 | 39.273 | 111083.3 | 1294234880 | 1.150 |

Plain HNSW graph **680000000 bytes**, FP32 vectors **512000000 bytes**, 1-bit sidecar **16000000 bytes**, predicate index **38233856 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 1.728 | 1.851 | 1.725 | 1.848 | 10046.9 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 0.987 | 1.998 | 2.060 | 1.994 | 2.056 | 14046.9 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.798 | 3.959 | 3.795 | 3.956 | 14046.9 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 0.987 | 2.331 | 2.460 | 2.328 | 2.457 | 14843.4 |
| `equality` | `uncorrelated` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 4.099 | 4.278 | 4.096 | 4.276 | 14843.4 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 17.062 | 25.983 | 17.052 | 25.975 | 50051.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 0.923 | 18.963 | 23.018 | 18.957 | 23.010 | 54051.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 23.594 | 25.649 | 23.586 | 25.636 | 54051.5 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.960 | 17.433 | 19.262 | 17.428 | 19.256 | 57866.9 |
| `equality` | `uncorrelated` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 24.623 | 25.152 | 24.614 | 25.147 | 57866.9 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 28.573 | 29.988 | 28.564 | 29.975 | 100046.3 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.870 | 25.169 | 25.504 | 25.165 | 25.499 | 104046.3 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 36.449 | 36.718 | 36.445 | 36.711 | 104046.3 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.940 | 27.338 | 29.690 | 27.326 | 28.648 | 111266.5 |
| `equality` | `uncorrelated` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 38.659 | 39.393 | 38.654 | 39.387 | 111266.5 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 50.270 | 51.795 | 50.267 | 51.791 | 250057.3 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.770 | 39.398 | 41.782 | 39.393 | 41.761 | 254057.3 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 60.258 | 75.032 | 60.245 | 72.480 | 254057.3 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.907 | 43.192 | 54.870 | 43.180 | 53.134 | 260259.6 |
| `equality` | `uncorrelated` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 65.718 | 84.162 | 65.688 | 84.136 | 260259.6 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 5.141 | 5.304 | 5.138 | 5.299 | 10013.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 0.997 | 5.559 | 8.220 | 5.556 | 8.208 | 14013.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.535 | 9.846 | 6.527 | 9.842 | 14013.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 5.799 | 6.004 | 5.795 | 6.000 | 14808.1 |
| `equality` | `adversarial` | 1.00% | `BudgetSQ4HNSW` | 1.000 | 6.849 | 7.491 | 6.828 | 7.436 | 14808.1 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 27.688 | 28.575 | 27.681 | 28.566 | 50003.0 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 0.910 | 27.803 | 29.625 | 27.793 | 29.621 | 54003.0 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 33.410 | 35.853 | 33.406 | 35.814 | 54003.0 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.940 | 30.005 | 30.607 | 30.001 | 30.595 | 57820.9 |
| `equality` | `adversarial` | 5.00% | `BudgetSQ4HNSW` | 1.000 | 37.131 | 38.393 | 37.121 | 38.385 | 57820.9 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 43.896 | 53.826 | 43.601 | 53.821 | 100026.0 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 0.853 | 42.745 | 47.274 | 42.658 | 47.257 | 104026.0 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 53.406 | 56.193 | 53.393 | 56.149 | 104026.0 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.907 | 45.948 | 53.496 | 45.937 | 53.490 | 111244.3 |
| `equality` | `adversarial` | 10.00% | `BudgetSQ4HNSW` | 1.000 | 56.796 | 59.966 | 56.780 | 59.961 | 111244.3 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 66.867 | 74.202 | 66.861 | 74.193 | 250007.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.793 | 55.303 | 64.252 | 55.297 | 64.244 | 254007.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 75.137 | 77.127 | 75.126 | 77.117 | 254007.0 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.933 | 58.265 | 60.081 | 58.254 | 60.049 | 260556.4 |
| `equality` | `adversarial` | 25.00% | `BudgetSQ4HNSW` | 1.000 | 78.235 | 82.943 | 78.220 | 82.937 | 260556.4 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 8/8 cells; ≤ UpfrontQuantExactSIMD p50 in 4/8 cells; 0/8 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 4/8 cells; ≤ UpfrontQuantExactSIMD p50 in 8/8 cells; 6/8 cells below 0.98 recall (worst 0.770).
- `UpfrontSQ4ExactSIMD`: ≤ ExactSIMD p50 in 0/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 0/8 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 3/8 cells; ≤ UpfrontQuantExactSIMD p50 in 1/8 cells; 6/8 cells below 0.98 recall (worst 0.907).
- `BudgetSQ4HNSW`: ≤ ExactSIMD p50 in 0/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 0/8 cells below 0.98 recall (worst 1.000).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 680001750 | 105530046 |
| `fp32_vectors` | 512000268 | 475400893 |
| `roaring_predicate_index` | 38798568 | 26555749 |
| `quant_1bit_sidecar` | 16000266 | 16005130 |
| `quant_sq4_sidecar` | 64001772 | 46510095 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 550798836 | 501956642 | 0.462 | 0.864 | 1.076 | 1.056 |
| `UpfrontQuantExactSIMD` | 566799102 | 517961772 | 0.476 | 0.892 | 1.107 | 1.090 |
| `UpfrontSQ4ExactSIMD` | 614800608 | 548466737 | 0.516 | 0.944 | 1.201 | 1.154 |
| `BudgetQuantHNSW` | 1246800852 | 623491818 | 1.046 | 1.073 | 2.435 | 1.312 |
| `BudgetSQ4HNSW` | 1294802358 | 653996783 | 1.086 | 1.126 | 2.529 | 1.376 |

## Compiled scale crossover vs 1-bit and 4-bit scans

Above the exact-scan floor, BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in **3/89** cells and beat UpfrontSQ4ExactSIMD p50 in **89/89** cells.

At 1M, BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in **1/8** cells and beat UpfrontSQ4ExactSIMD in **8/8** cells.

First above-floor BudgetQuantHNSW win vs UpfrontQuantExactSIMD: N=50000 compound/adversarial/s=0.25 (Budget 3.516 ms vs Upfront 3.539 ms).

## Honest verdict

- hard_intrinsic N=50000: ExactSIMD Recall@10=1.000 (min 1.000) p50=1.408 ms p99=1.767 ms CPU p50=1.406 ms; UpfrontQuantExactSIMD Recall@10=0.998 (min 0.982) p50=1.400 ms p99=1.566 ms CPU p50=1.398 ms; UpfrontSQ4ExactSIMD Recall@10=1.000 (min 1.000) p50=2.884 ms p99=3.334 ms CPU p50=2.881 ms; BudgetQuantHNSW Recall@10=1.000 (min 0.996) p50=1.513 ms p99=1.701 ms CPU p50=1.511 ms; BudgetSQ4HNSW Recall@10=1.000 (min 1.000) p50=2.864 ms p99=3.393 ms CPU p50=2.862 ms; BitsetHNSW Recall@10=0.990 (min 0.968) p50=5.773 ms p99=6.746 ms CPU p50=5.770 ms.
- N=50000 UpfrontQuantExactSIMD: 0/72 cells below 0.98 recall (worst 0.982); ≤ ExactSIMD p50 in 26/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 57/72 cells.
- N=50000 UpfrontSQ4ExactSIMD: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 16/72 cells; ≤ UpfrontQuantExactSIMD p50 in 15/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 72/72 cells.
- N=50000 BudgetQuantHNSW: 0/72 cells below 0.98 recall (worst 0.996); ≤ ExactSIMD p50 in 15/72 cells; ≤ UpfrontQuantExactSIMD p50 in 29/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 55/72 cells.
- N=50000 BudgetSQ4HNSW: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 12/72 cells; ≤ UpfrontQuantExactSIMD p50 in 24/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 38/72 cells.
- N=50000 BitsetHNSW: 14/72 cells below 0.98 recall (worst 0.968); ≤ ExactSIMD p50 in 10/72 cells; ≤ UpfrontQuantExactSIMD p50 in 13/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 19/72 cells.
- N=50000 Pareto: fastest p50=UpfrontQuantExactSIMD; best min-recall=ExactSIMD; fastest p50 with min cell >=0.98=UpfrontQuantExactSIMD.
- hard_intrinsic N=100000: ExactSIMD Recall@10=1.000 (min 1.000) p50=3.438 ms p99=4.050 ms CPU p50=3.435 ms; UpfrontQuantExactSIMD Recall@10=0.998 (min 0.980) p50=3.094 ms p99=3.403 ms CPU p50=3.091 ms; UpfrontSQ4ExactSIMD Recall@10=1.000 (min 1.000) p50=6.179 ms p99=6.946 ms CPU p50=6.175 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990) p50=3.371 ms p99=3.876 ms CPU p50=3.368 ms; BudgetSQ4HNSW Recall@10=1.000 (min 1.000) p50=6.301 ms p99=7.143 ms CPU p50=6.298 ms; BitsetHNSW Recall@10=0.975 (min 0.893) p50=12.361 ms p99=14.982 ms CPU p50=12.357 ms.
- N=100000 UpfrontQuantExactSIMD: 0/72 cells below 0.98 recall (worst 0.980); ≤ ExactSIMD p50 in 36/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 65/72 cells.
- N=100000 UpfrontSQ4ExactSIMD: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 7/72 cells; ≤ UpfrontQuantExactSIMD p50 in 7/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 72/72 cells.
- N=100000 BudgetQuantHNSW: 0/72 cells below 0.98 recall (worst 0.990); ≤ ExactSIMD p50 in 26/72 cells; ≤ UpfrontQuantExactSIMD p50 in 26/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 63/72 cells.
- N=100000 BudgetSQ4HNSW: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 15/72 cells; ≤ UpfrontQuantExactSIMD p50 in 20/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 37/72 cells.
- N=100000 BitsetHNSW: 32/72 cells below 0.98 recall (worst 0.893); ≤ ExactSIMD p50 in 16/72 cells; ≤ UpfrontQuantExactSIMD p50 in 16/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 26/72 cells.
- N=100000 Pareto: fastest p50=UpfrontQuantExactSIMD; best min-recall=ExactSIMD; fastest p50 with min cell >=0.98=UpfrontQuantExactSIMD.
- hard_intrinsic N=200000: ExactSIMD Recall@10=1.000 (min 1.000) p50=7.329 ms p99=8.212 ms CPU p50=7.326 ms; UpfrontQuantExactSIMD Recall@10=0.995 (min 0.967) p50=5.355 ms p99=5.880 ms CPU p50=5.352 ms; UpfrontSQ4ExactSIMD Recall@10=1.000 (min 1.000) p50=11.499 ms p99=12.276 ms CPU p50=11.496 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990) p50=5.781 ms p99=6.258 ms CPU p50=5.776 ms; BudgetSQ4HNSW Recall@10=1.000 (min 1.000) p50=11.760 ms p99=13.165 ms CPU p50=11.755 ms; BitsetHNSW Recall@10=0.958 (min 0.857) p50=23.208 ms p99=26.954 ms CPU p50=23.203 ms.
- N=200000 UpfrontQuantExactSIMD: 3/72 cells below 0.98 recall (worst 0.967); ≤ ExactSIMD p50 in 43/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 72/72 cells.
- N=200000 UpfrontSQ4ExactSIMD: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 1/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 72/72 cells.
- N=200000 BudgetQuantHNSW: 0/72 cells below 0.98 recall (worst 0.990); ≤ ExactSIMD p50 in 32/72 cells; ≤ UpfrontQuantExactSIMD p50 in 21/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 71/72 cells.
- N=200000 BudgetSQ4HNSW: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 12/72 cells; ≤ UpfrontQuantExactSIMD p50 in 22/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 36/72 cells.
- N=200000 BitsetHNSW: 43/72 cells below 0.98 recall (worst 0.857); ≤ ExactSIMD p50 in 21/72 cells; ≤ UpfrontQuantExactSIMD p50 in 20/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 28/72 cells.
- N=200000 Pareto: fastest p50=UpfrontQuantExactSIMD; best min-recall=ExactSIMD; fastest p50 with min cell >=0.98=BudgetQuantHNSW.
- glove-100-angular: ExactSIMD Recall@10=1.000 (min 1.000, 0/72 <0.98) p50=1.080 ms; UpfrontQuantExactSIMD Recall@10=0.994 (min 0.930, 8/72 <0.98) p50=1.232 ms; UpfrontSQ4ExactSIMD Recall@10=1.000 (min 1.000, 0/72 <0.98) p50=1.608 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990, 0/72 <0.98) p50=1.309 ms; BudgetSQ4HNSW Recall@10=1.000 (min 1.000, 0/72 <0.98) p50=1.630 ms; BitsetHNSW Recall@10=0.990 (min 0.918, 13/72 <0.98) p50=4.068 ms.
- GloVe Pareto: fastest p50=ExactSIMD; fastest p50 with min cell >=0.98=ExactSIMD.
- 1M compiled crossover N=1000000 D=128 M=16 efC=128 efS=100 build wall/CPU=553.98/553.89s RAM graph=680000000 FP32=512000000.
- 1M cells: uncorrelated/s=0.01 ExactSIMD R=1.000 p50=1.728 CPU=1.725 UpfrontQuantExactSIMD R=0.987 p50=1.998 CPU=1.994 UpfrontSQ4ExactSIMD R=1.000 p50=3.798 CPU=3.795 BudgetQuantHNSW R=0.987 p50=2.331 CPU=2.328 BudgetSQ4HNSW R=1.000 p50=4.099 CPU=4.096 | uncorrelated/s=0.05 ExactSIMD R=1.000 p50=17.062 CPU=17.052 UpfrontQuantExactSIMD R=0.923 p50=18.963 CPU=18.957 UpfrontSQ4ExactSIMD R=1.000 p50=23.594 CPU=23.586 BudgetQuantHNSW R=0.960 p50=17.433 CPU=17.428 BudgetSQ4HNSW R=1.000 p50=24.623 CPU=24.614 | uncorrelated/s=0.10 ExactSIMD R=1.000 p50=28.573 CPU=28.564 UpfrontQuantExactSIMD R=0.870 p50=25.169 CPU=25.165 UpfrontSQ4ExactSIMD R=1.000 p50=36.449 CPU=36.445 BudgetQuantHNSW R=0.940 p50=27.338 CPU=27.326 BudgetSQ4HNSW R=1.000 p50=38.659 CPU=38.654 | uncorrelated/s=0.25 ExactSIMD R=1.000 p50=50.270 CPU=50.267 UpfrontQuantExactSIMD R=0.770 p50=39.398 CPU=39.393 UpfrontSQ4ExactSIMD R=1.000 p50=60.258 CPU=60.245 BudgetQuantHNSW R=0.907 p50=43.192 CPU=43.180 BudgetSQ4HNSW R=1.000 p50=65.718 CPU=65.688 | adversarial/s=0.01 ExactSIMD R=1.000 p50=5.141 CPU=5.138 UpfrontQuantExactSIMD R=0.997 p50=5.559 CPU=5.556 UpfrontSQ4ExactSIMD R=1.000 p50=6.535 CPU=6.527 BudgetQuantHNSW R=1.000 p50=5.799 CPU=5.795 BudgetSQ4HNSW R=1.000 p50=6.849 CPU=6.828 | adversarial/s=0.05 ExactSIMD R=1.000 p50=27.688 CPU=27.681 UpfrontQuantExactSIMD R=0.910 p50=27.803 CPU=27.793 UpfrontSQ4ExactSIMD R=1.000 p50=33.410 CPU=33.406 BudgetQuantHNSW R=0.940 p50=30.005 CPU=30.001 BudgetSQ4HNSW R=1.000 p50=37.131 CPU=37.121 | adversarial/s=0.10 ExactSIMD R=1.000 p50=43.896 CPU=43.601 UpfrontQuantExactSIMD R=0.853 p50=42.745 CPU=42.658 UpfrontSQ4ExactSIMD R=1.000 p50=53.406 CPU=53.393 BudgetQuantHNSW R=0.907 p50=45.948 CPU=45.937 BudgetSQ4HNSW R=1.000 p50=56.796 CPU=56.780 | adversarial/s=0.25 ExactSIMD R=1.000 p50=66.867 CPU=66.861 UpfrontQuantExactSIMD R=0.793 p50=55.303 CPU=55.297 UpfrontSQ4ExactSIMD R=1.000 p50=75.137 CPU=75.126 BudgetQuantHNSW R=0.933 p50=58.265 CPU=58.254 BudgetSQ4HNSW R=1.000 p50=78.235 CPU=78.220.
- 1M BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in 1/8 cells; beat UpfrontSQ4ExactSIMD p50 in 8/8 cells.
- Above-floor compiled crossover: BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in 3/89 cells; beat UpfrontSQ4ExactSIMD in 89/89 cells.
- Honest compiled verdict: above the exact-scan floor, a compiled graph method first beats a compiled scan at N=50000 compound/adversarial/s=0.25.
