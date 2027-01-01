# Filtered ANN Lab — v9 Benchmark Report

v9 compiled C99 suite: methods `ExactSIMD, UpfrontQuantExactSIMD, UpfrontSQ4ExactSIMD, UpfrontSQ4FastScan, BudgetQuantHNSW`. Scale N=`50000, 100000, 200000`. Wall time **1426.35s**. C99 flags `-O3 -march=native -shared -fPIC -std=c99`.

CPU `Intel(R) Xeon(R) Processor`. Host SIMD flags: AVX2=**True**, AVX-512=**True**, FMA=**True**, POPCNT=**True**.

ISA runtime: flags `31` (AVX2, AVX512, FMA, POPCNT, FASTSCAN_AVX2); FastScan AVX2 vpshufb path **True**.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

Real embedding dataset `glove-100-angular` from `https://ann-benchmarks.com/glove-100-angular.hdf5` SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`, file **485413888 bytes**, source train **1183514** × **100d**.

## Scaling `hard_intrinsic` N=50000

Sidecar build wall/CPU **0.15s / 0.15s**.

## Dataset `hard_intrinsic`

Measured on **N=50000**, **D=384**, **Q=50** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build wall **58.04s**, build CPU **58.03s**. Sidecar build wall/CPU **0.15s / 0.15s**. Unfiltered Recall@10 = **0.9920**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.408`, `alpha_lat=0.178`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 1.434 | 1.811 | 1.432 | 1.893 | 1.464 | 5993.9 | 78807136 | 2.318 |
| `UpfrontQuantExactSIMD` | 0.998 | 0.982 | 1.472 | 1.789 | 1.469 | 1.870 | 1.487 | 7900.8 | 81207136 | 2.388 |
| `UpfrontSQ4ExactSIMD` | 1.000 | 1.000 | 3.126 | 3.838 | 3.124 | 3.919 | 3.178 | 7900.8 | 88410208 | 2.600 |
| `UpfrontSQ4FastScan` | 1.000 | 1.000 | 2.173 | 2.598 | 2.171 | 2.596 | 2.196 | 7900.8 | 88413280 | 2.600 |
| `BudgetQuantHNSW` | 1.000 | 0.996 | 1.659 | 2.023 | 1.657 | 2.178 | 1.692 | 7701.7 | 115207136 | 1.130 |

Plain HNSW graph **34000000 bytes**, FP32 vectors **76800000 bytes**, 1-bit sidecar **2400000 bytes**, SQ4 sidecar **9603072 bytes**, predicate index **2007136 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.026 | 0.110 | 0.025 | 0.109 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.099 | 0.026 | 6.111 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.025 | 0.104 | 0.024 | 6.197 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.024 | 0.113 | 0.023 | 0.113 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.027 | 0.085 | 0.026 | 6.202 | 29.7 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.029 | 0.171 | 0.028 | 0.170 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.029 | 0.144 | 0.028 | 0.142 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.028 | 0.100 | 0.027 | 0.099 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.260 | 0.026 | 0.260 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.031 | 0.130 | 0.030 | 0.130 | 55.6 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.071 | 0.088 | 0.070 | 0.087 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.078 | 0.108 | 0.077 | 0.107 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.173 | 0.282 | 0.172 | 0.281 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.113 | 0.175 | 0.112 | 0.174 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.068 | 0.180 | 0.067 | 0.179 | 255.0 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.130 | 0.297 | 0.129 | 0.295 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.146 | 0.213 | 0.145 | 0.211 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.336 | 0.425 | 0.335 | 0.424 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.206 | 0.279 | 0.205 | 0.278 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.127 | 0.259 | 0.126 | 0.256 | 505.5 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.830 | 1.132 | 0.826 | 1.128 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.893 | 1.210 | 0.891 | 1.207 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.824 | 2.333 | 1.822 | 2.330 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.211 | 1.712 | 1.207 | 1.708 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.846 | 1.059 | 0.844 | 1.057 | 2504.8 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.871 | 2.287 | 1.868 | 2.283 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.016 | 2.498 | 2.013 | 2.494 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.682 | 5.074 | 4.678 | 5.071 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.402 | 2.592 | 2.396 | 2.589 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.807 | 2.008 | 1.803 | 1.998 | 7507.0 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 2.816 | 3.812 | 2.813 | 3.798 | 12504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 2.850 | 3.012 | 2.848 | 3.009 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.451 | 6.577 | 6.448 | 6.574 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 4.335 | 4.651 | 4.332 | 4.647 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.468 | 3.954 | 3.465 | 3.941 | 18189.0 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 4.581 | 5.465 | 4.578 | 5.462 | 25004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 4.360 | 5.096 | 4.356 | 5.093 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.020 | 14.087 | 12.016 | 14.083 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 7.935 | 9.595 | 7.931 | 9.584 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.998 | 5.501 | 6.527 | 5.498 | 6.517 | 31067.0 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.025 | 0.130 | 0.025 | 6.250 | 20.7 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.023 | 0.076 | 0.023 | 0.076 | 20.7 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.022 | 0.069 | 0.022 | 0.068 | 20.7 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.023 | 0.112 | 0.023 | 0.111 | 20.7 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.027 | 0.083 | 0.026 | 5.379 | 20.7 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.030 | 0.056 | 0.029 | 0.054 | 49.4 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.029 | 0.082 | 0.028 | 0.081 | 49.4 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.034 | 0.091 | 0.033 | 0.091 | 49.4 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.028 | 0.089 | 0.028 | 0.088 | 49.4 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.107 | 0.029 | 0.106 | 49.4 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.073 | 0.183 | 0.072 | 0.182 | 257.9 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.079 | 0.142 | 0.078 | 0.141 | 515.8 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.182 | 0.280 | 0.182 | 0.279 | 515.8 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.119 | 0.247 | 0.118 | 0.246 | 515.8 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.070 | 0.133 | 0.069 | 0.132 | 257.9 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.138 | 0.213 | 0.137 | 0.211 | 508.5 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.149 | 0.179 | 0.148 | 0.178 | 1017.0 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.333 | 0.546 | 0.332 | 0.543 | 1017.0 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.211 | 0.334 | 0.210 | 0.332 | 1017.0 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.129 | 0.229 | 0.128 | 0.228 | 508.5 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.707 | 1.082 | 0.704 | 1.079 | 2509.2 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.738 | 1.187 | 0.736 | 1.184 | 5018.5 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.492 | 2.097 | 1.489 | 2.094 | 5018.5 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.106 | 1.419 | 1.103 | 1.415 | 5018.5 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.749 | 0.969 | 0.747 | 0.966 | 2509.2 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.525 | 2.113 | 1.521 | 2.110 | 5010.4 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.650 | 2.142 | 1.647 | 2.139 | 9010.4 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.130 | 4.245 | 3.126 | 4.241 | 9010.4 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.153 | 2.893 | 2.150 | 2.889 | 9010.4 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.617 | 2.076 | 1.614 | 2.073 | 7515.4 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 2.942 | 3.823 | 2.939 | 3.819 | 12509.5 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.120 | 4.139 | 3.116 | 4.135 | 16509.5 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.366 | 7.632 | 6.363 | 7.622 | 16509.5 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 4.217 | 4.451 | 4.214 | 4.448 | 16509.5 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.655 | 4.007 | 3.651 | 4.004 | 18166.9 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 4.226 | 4.971 | 4.223 | 4.966 | 25011.5 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 4.140 | 6.087 | 4.137 | 6.083 | 29011.5 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.530 | 11.844 | 10.526 | 11.841 | 29011.5 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 6.656 | 8.238 | 6.646 | 8.234 | 29011.5 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.998 | 4.773 | 5.274 | 4.770 | 5.270 | 30917.8 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.035 | 0.159 | 0.035 | 0.158 | 22.0 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.078 | 0.025 | 0.077 | 22.0 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.034 | 0.097 | 0.033 | 0.097 | 22.0 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.038 | 0.120 | 0.037 | 0.119 | 22.0 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.029 | 0.080 | 0.029 | 0.079 | 22.0 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.048 | 0.140 | 0.048 | 0.140 | 49.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.047 | 0.161 | 0.047 | 0.160 | 49.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.047 | 0.104 | 0.047 | 0.103 | 49.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.046 | 0.110 | 0.046 | 0.109 | 49.7 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.050 | 0.142 | 0.049 | 0.142 | 49.7 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.185 | 0.208 | 0.184 | 0.207 | 250.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.188 | 0.480 | 0.187 | 0.478 | 500.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.259 | 0.429 | 0.258 | 0.428 | 500.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.225 | 0.399 | 0.224 | 0.398 | 500.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.192 | 0.324 | 0.192 | 0.323 | 250.0 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.396 | 0.644 | 0.395 | 0.641 | 500.5 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.406 | 0.626 | 0.405 | 0.625 | 1001.0 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.560 | 0.725 | 0.559 | 0.724 | 1001.0 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.475 | 0.632 | 0.474 | 0.630 | 1001.0 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.410 | 0.596 | 0.409 | 0.592 | 500.5 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.553 | 1.615 | 1.551 | 1.612 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.603 | 2.327 | 1.600 | 2.324 | 5004.2 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.257 | 2.547 | 2.254 | 2.544 | 5004.2 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.828 | 1.948 | 1.825 | 1.945 | 5004.2 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.586 | 1.934 | 1.582 | 1.931 | 2502.1 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.596 | 3.335 | 2.594 | 3.332 | 5004.4 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.758 | 2.930 | 2.755 | 2.927 | 9004.4 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.034 | 4.397 | 4.031 | 4.386 | 9004.4 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 3.188 | 3.413 | 3.181 | 3.410 | 9004.4 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.729 | 3.003 | 2.726 | 3.000 | 7506.4 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 3.695 | 4.854 | 3.691 | 4.851 | 12510.1 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 4.143 | 5.784 | 4.140 | 5.781 | 16510.1 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.999 | 12.532 | 9.995 | 12.527 | 16510.1 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 8.166 | 8.991 | 8.162 | 8.986 | 16510.1 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.408 | 7.848 | 7.403 | 7.843 | 18197.2 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 5.416 | 7.032 | 5.413 | 7.029 | 25016.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 7.315 | 8.656 | 7.311 | 8.652 | 29016.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.597 | 21.062 | 12.594 | 21.057 | 29016.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 9.530 | 13.138 | 9.526 | 13.125 | 29016.3 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 7.062 | 8.592 | 7.052 | 8.566 | 31046.2 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.029 | 0.050 | 0.029 | 0.048 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.028 | 0.093 | 0.027 | 0.091 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.028 | 0.073 | 0.027 | 0.072 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.071 | 0.026 | 0.070 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.031 | 0.116 | 0.031 | 0.115 | 25.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.031 | 0.148 | 0.031 | 0.148 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.031 | 0.086 | 0.030 | 0.084 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.029 | 0.033 | 0.028 | 0.033 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.030 | 0.046 | 0.029 | 0.046 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.045 | 0.115 | 0.045 | 0.113 | 50.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.058 | 0.142 | 0.057 | 0.140 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.059 | 0.081 | 0.059 | 0.079 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.128 | 0.296 | 0.127 | 0.295 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.097 | 0.186 | 0.096 | 0.185 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.062 | 0.186 | 0.061 | 0.185 | 250.0 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.103 | 0.235 | 0.102 | 0.234 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.114 | 0.254 | 0.113 | 0.252 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.294 | 0.427 | 0.293 | 0.425 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.174 | 0.310 | 0.173 | 0.309 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.112 | 0.209 | 0.112 | 0.208 | 500.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.532 | 0.726 | 0.530 | 0.723 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.579 | 0.720 | 0.576 | 0.717 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.242 | 1.687 | 1.239 | 1.684 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.789 | 0.964 | 0.786 | 0.961 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.554 | 0.675 | 0.551 | 0.672 | 2500.0 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 0.978 | 1.439 | 0.974 | 1.435 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.178 | 1.312 | 1.175 | 1.308 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.435 | 2.957 | 2.432 | 2.954 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.599 | 2.025 | 1.595 | 2.022 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.996 | 1.143 | 1.405 | 1.140 | 1.394 | 7500.0 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 1.880 | 2.552 | 1.877 | 2.548 | 12500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 2.036 | 2.498 | 2.033 | 2.494 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.402 | 6.761 | 5.399 | 6.758 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.627 | 4.820 | 3.624 | 4.815 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 2.766 | 3.932 | 2.762 | 3.928 | 18188.1 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 3.490 | 5.128 | 3.488 | 5.123 | 25000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.984 | 3.113 | 3.467 | 3.110 | 3.464 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.642 | 9.941 | 9.640 | 9.931 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 5.530 | 6.190 | 5.526 | 6.187 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.998 | 3.781 | 4.533 | 3.770 | 4.530 | 31053.2 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.030 | 0.042 | 0.030 | 0.040 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.029 | 0.034 | 0.028 | 0.033 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.028 | 0.098 | 0.027 | 0.098 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.028 | 0.119 | 0.027 | 0.119 | 25.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.093 | 0.034 | 0.092 | 25.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.034 | 0.158 | 0.033 | 0.157 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.033 | 0.140 | 0.032 | 0.140 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.032 | 0.090 | 0.032 | 0.089 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.032 | 0.091 | 0.032 | 0.091 | 50.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.035 | 0.133 | 0.034 | 0.133 | 50.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.070 | 0.169 | 0.069 | 0.168 | 250.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.079 | 0.193 | 0.078 | 0.192 | 500.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.174 | 0.288 | 0.173 | 0.287 | 500.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.114 | 0.173 | 0.113 | 0.173 | 500.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.070 | 0.137 | 0.069 | 0.136 | 250.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.128 | 0.275 | 0.127 | 0.273 | 500.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.146 | 0.267 | 0.144 | 0.265 | 1000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.333 | 0.426 | 0.332 | 0.425 | 1000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.204 | 0.296 | 0.203 | 0.294 | 1000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.125 | 0.243 | 0.124 | 0.242 | 500.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.612 | 0.696 | 0.607 | 0.693 | 2500.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.636 | 0.754 | 0.634 | 0.751 | 5000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.508 | 1.910 | 1.505 | 1.905 | 5000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.238 | 1.463 | 1.234 | 1.460 | 5000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.583 | 0.670 | 0.581 | 0.667 | 2500.0 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.124 | 1.499 | 1.121 | 1.495 | 5000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.205 | 1.380 | 1.200 | 1.377 | 9000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.624 | 2.922 | 2.621 | 2.919 | 9000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.663 | 1.852 | 1.660 | 1.849 | 9000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.181 | 1.351 | 1.178 | 1.348 | 7500.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 2.037 | 2.662 | 2.034 | 2.659 | 12500.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 2.097 | 2.313 | 2.094 | 2.310 | 16500.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.165 | 5.542 | 5.162 | 5.539 | 16500.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.132 | 3.303 | 3.128 | 3.299 | 16500.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 2.418 | 2.668 | 2.415 | 2.664 | 18174.7 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 3.263 | 4.075 | 3.259 | 4.071 | 25000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 3.029 | 3.319 | 3.024 | 3.316 | 29000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.162 | 9.317 | 9.159 | 9.314 | 29000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 5.199 | 7.061 | 5.196 | 7.058 | 29000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.998 | 3.637 | 3.924 | 3.633 | 3.920 | 30917.8 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.044 | 0.028 | 0.043 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.028 | 0.090 | 0.028 | 0.089 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.028 | 0.032 | 0.028 | 0.032 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.038 | 0.026 | 0.037 | 25.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.077 | 0.030 | 0.077 | 25.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.032 | 0.098 | 0.031 | 0.097 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.030 | 0.079 | 0.030 | 0.079 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.030 | 0.131 | 0.030 | 0.131 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.030 | 0.078 | 0.030 | 0.077 | 50.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.033 | 0.079 | 0.033 | 0.079 | 50.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.058 | 0.195 | 0.057 | 0.194 | 250.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.060 | 0.119 | 0.059 | 0.118 | 500.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.127 | 0.210 | 0.126 | 0.209 | 500.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.096 | 0.158 | 0.096 | 0.157 | 500.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.061 | 0.121 | 0.060 | 0.120 | 250.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.107 | 0.188 | 0.106 | 0.187 | 500.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.117 | 0.200 | 0.117 | 0.199 | 1000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.258 | 0.403 | 0.257 | 0.401 | 1000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.175 | 0.258 | 0.174 | 0.257 | 1000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.113 | 0.171 | 0.113 | 0.170 | 500.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.530 | 0.716 | 0.527 | 0.713 | 2500.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.570 | 0.666 | 0.567 | 0.663 | 5000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.226 | 1.567 | 1.223 | 1.565 | 5000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.785 | 0.941 | 0.782 | 0.939 | 5000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.544 | 0.620 | 0.542 | 0.617 | 2500.0 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 1.151 | 1.573 | 1.148 | 1.559 | 5000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.189 | 1.596 | 1.186 | 1.592 | 9000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.449 | 2.954 | 2.446 | 2.895 | 9000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.580 | 1.759 | 1.577 | 1.756 | 9000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.140 | 1.429 | 1.137 | 1.426 | 7500.0 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 1.885 | 2.584 | 1.882 | 2.579 | 12500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.994 | 2.009 | 2.239 | 2.006 | 2.236 | 16500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.117 | 5.502 | 5.113 | 5.499 | 16500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.158 | 3.865 | 3.155 | 3.860 | 16500.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.998 | 2.542 | 3.039 | 2.539 | 3.035 | 18186.1 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 3.301 | 4.762 | 3.291 | 4.757 | 25000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 3.072 | 3.408 | 3.068 | 3.404 | 29000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.445 | 9.786 | 9.439 | 9.781 | 29000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 5.518 | 5.803 | 5.507 | 5.799 | 29000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 3.691 | 4.077 | 3.688 | 4.068 | 31011.6 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.040 | 0.091 | 0.039 | 0.089 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.038 | 0.083 | 0.037 | 0.083 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.038 | 0.074 | 0.038 | 0.073 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.038 | 0.050 | 0.037 | 0.049 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.087 | 0.041 | 0.087 | 29.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.050 | 0.140 | 0.049 | 0.137 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.046 | 0.100 | 0.046 | 0.099 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.045 | 0.128 | 0.044 | 0.127 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.045 | 0.093 | 0.044 | 0.092 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.049 | 0.100 | 0.049 | 0.100 | 58.0 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.111 | 0.238 | 0.110 | 0.234 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.105 | 0.203 | 0.104 | 0.203 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.168 | 0.339 | 0.167 | 0.337 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.134 | 0.248 | 0.133 | 0.247 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.102 | 0.225 | 0.102 | 0.224 | 246.8 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.255 | 0.471 | 0.253 | 0.466 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.264 | 0.309 | 0.262 | 0.307 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.476 | 0.623 | 0.474 | 0.621 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.350 | 0.488 | 0.348 | 0.485 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.252 | 0.332 | 0.251 | 0.331 | 733.3 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.029 | 1.229 | 1.026 | 1.226 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.050 | 1.200 | 1.048 | 1.197 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.716 | 2.038 | 1.713 | 2.035 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.294 | 1.627 | 1.292 | 1.624 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.036 | 1.162 | 1.034 | 1.160 | 2392.0 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.099 | 2.473 | 2.093 | 2.469 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.288 | 2.654 | 2.285 | 2.650 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.644 | 4.066 | 3.641 | 4.062 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.755 | 3.140 | 2.752 | 3.137 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.238 | 2.471 | 2.235 | 2.467 | 7728.2 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 3.490 | 4.016 | 3.487 | 4.007 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.770 | 4.558 | 3.767 | 4.555 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.785 | 6.640 | 5.783 | 6.636 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 4.537 | 4.885 | 4.534 | 4.882 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.853 | 4.787 | 3.849 | 4.784 | 11423.4 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 5.770 | 6.290 | 5.767 | 6.286 | 17190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.994 | 5.675 | 6.291 | 5.671 | 6.282 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.142 | 17.460 | 10.139 | 17.454 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 11.132 | 12.974 | 11.126 | 12.969 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 8.256 | 11.313 | 8.252 | 11.306 | 23224.4 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.059 | 0.092 | 0.059 | 0.091 | 28.6 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.051 | 0.071 | 0.051 | 0.070 | 28.6 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.050 | 0.149 | 0.049 | 0.148 | 28.6 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.050 | 0.112 | 0.050 | 0.112 | 28.6 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.109 | 0.053 | 0.109 | 28.6 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.076 | 0.200 | 0.075 | 0.199 | 58.5 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.071 | 0.137 | 0.070 | 0.136 | 65.5 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.069 | 0.164 | 0.069 | 0.163 | 65.5 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.071 | 0.189 | 0.070 | 0.187 | 65.5 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.073 | 0.163 | 0.072 | 0.162 | 58.5 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.218 | 0.317 | 0.217 | 0.316 | 259.8 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.225 | 0.373 | 0.224 | 0.371 | 519.6 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.315 | 0.525 | 0.314 | 0.523 | 519.6 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.256 | 0.407 | 0.255 | 0.406 | 519.6 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.216 | 0.420 | 0.215 | 0.418 | 259.8 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.433 | 0.604 | 0.432 | 0.602 | 465.0 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.437 | 0.594 | 0.436 | 0.592 | 930.1 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.611 | 0.882 | 0.610 | 0.880 | 930.1 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.488 | 0.622 | 0.487 | 0.621 | 930.1 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.439 | 0.598 | 0.438 | 0.596 | 465.0 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.930 | 2.109 | 1.927 | 2.106 | 2737.7 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.934 | 2.125 | 1.931 | 2.123 | 5475.4 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.716 | 3.169 | 2.714 | 3.166 | 5475.4 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 2.196 | 2.492 | 2.192 | 2.489 | 5475.4 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.916 | 2.140 | 1.914 | 2.137 | 2737.7 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 3.289 | 3.729 | 3.287 | 3.726 | 7105.7 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.574 | 3.882 | 3.571 | 3.879 | 11105.7 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.841 | 7.513 | 5.838 | 7.509 | 11105.7 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 4.449 | 5.160 | 4.446 | 5.157 | 11105.7 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 3.706 | 4.758 | 3.702 | 4.754 | 10658.2 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 7.279 | 8.480 | 7.276 | 8.475 | 28932.4 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 7.004 | 8.359 | 6.999 | 8.357 | 32932.4 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 14.412 | 15.056 | 14.409 | 15.052 | 32932.4 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 10.030 | 10.735 | 10.026 | 10.732 | 32932.4 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.998 | 7.370 | 7.799 | 7.366 | 7.795 | 34372.3 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 9.266 | 11.574 | 9.263 | 11.569 | 48342.6 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.982 | 8.459 | 11.315 | 8.456 | 11.303 | 52342.6 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 20.862 | 23.495 | 20.857 | 23.484 | 52342.6 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 13.573 | 16.012 | 13.569 | 16.008 | 52342.6 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.998 | 9.082 | 13.133 | 9.078 | 13.128 | 52469.3 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.041 | 0.055 | 0.040 | 0.052 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.039 | 0.085 | 0.039 | 0.085 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.038 | 0.090 | 0.038 | 0.089 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.038 | 0.092 | 0.038 | 0.091 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.090 | 0.042 | 0.090 | 29.0 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.051 | 0.069 | 0.051 | 0.066 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.048 | 0.057 | 0.047 | 0.057 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.046 | 0.055 | 0.046 | 0.054 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.047 | 0.108 | 0.046 | 0.108 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.050 | 0.102 | 0.050 | 0.102 | 58.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.110 | 0.226 | 0.110 | 0.225 | 243.0 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.109 | 0.200 | 0.108 | 0.200 | 486.0 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.168 | 0.271 | 0.168 | 0.270 | 486.0 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.143 | 0.208 | 0.142 | 0.207 | 486.0 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.109 | 0.207 | 0.109 | 0.207 | 243.0 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.191 | 0.244 | 0.190 | 0.243 | 442.8 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.197 | 0.234 | 0.196 | 0.232 | 885.5 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.320 | 0.450 | 0.319 | 0.448 | 885.5 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.252 | 0.334 | 0.251 | 0.332 | 885.5 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.196 | 0.284 | 0.196 | 0.283 | 442.8 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.064 | 1.212 | 1.061 | 1.207 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.075 | 1.190 | 1.073 | 1.186 | 4485.5 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.683 | 2.041 | 1.680 | 2.038 | 4485.5 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.298 | 1.568 | 1.296 | 1.565 | 4485.5 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.089 | 1.254 | 1.085 | 1.249 | 2242.7 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.180 | 2.526 | 2.177 | 2.522 | 4482.6 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.308 | 2.551 | 2.305 | 2.548 | 8462.9 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.528 | 4.018 | 3.525 | 4.014 | 8462.9 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.751 | 2.993 | 2.747 | 2.989 | 8462.9 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.382 | 3.116 | 2.378 | 3.112 | 6612.0 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 3.259 | 3.624 | 3.256 | 3.620 | 8057.6 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.456 | 3.734 | 3.450 | 3.729 | 12057.6 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.237 | 9.091 | 7.233 | 9.087 | 12057.6 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 4.182 | 5.433 | 4.179 | 5.428 | 12057.6 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.691 | 4.888 | 3.687 | 4.876 | 12183.7 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 5.508 | 6.315 | 5.505 | 6.309 | 19587.7 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.982 | 5.446 | 5.758 | 5.443 | 5.754 | 23587.7 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.844 | 16.989 | 10.841 | 16.985 | 23587.7 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 7.268 | 9.319 | 7.265 | 9.316 | 23587.7 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.998 | 6.100 | 6.482 | 6.096 | 6.478 | 25686.7 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 45/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 27/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 0/72 cells below 0.98 recall (worst 0.982).
- `UpfrontSQ4ExactSIMD`: ≤ ExactSIMD p50 in 16/72 cells; ≤ UpfrontQuantExactSIMD p50 in 13/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontSQ4FastScan`: ≤ ExactSIMD p50 in 17/72 cells; ≤ UpfrontQuantExactSIMD p50 in 17/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 20/72 cells; ≤ UpfrontQuantExactSIMD p50 in 27/72 cells; 0/72 cells below 0.98 recall (worst 0.996).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4431254 |
| `fp32_vectors` | 76800268 | 71129485 |
| `roaring_predicate_index` | 1968224 | 1315681 |
| `quant_1bit_sidecar` | 2400266 | 2400978 |
| `quant_sq4_sidecar` | 9603820 | 7278715 |
| `quant_sq4_fastscan_sidecar` | 9606892 | 7280805 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 78768492 | 72445166 | 0.711 | 0.959 | 1.026 | 1.018 |
| `UpfrontQuantExactSIMD` | 81168758 | 74846144 | 0.733 | 0.991 | 1.057 | 1.052 |
| `UpfrontSQ4ExactSIMD` | 88372312 | 79723881 | 0.798 | 1.055 | 1.151 | 1.121 |
| `UpfrontSQ4FastScan` | 88375384 | 79725971 | 0.798 | 1.055 | 1.151 | 1.121 |
| `BudgetQuantHNSW` | 115170508 | 79277398 | 1.039 | 1.049 | 1.500 | 1.115 |

## Scaling `hard_intrinsic` N=100000

Sidecar build wall/CPU **0.31s / 0.31s**.

## Dataset `hard_intrinsic`

Measured on **N=100000**, **D=384**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **111.81s**, build CPU **111.76s**. Sidecar build wall/CPU **0.31s / 0.31s**. Unfiltered Recall@10 = **0.9900**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.985`, `alpha_lat=0.126`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 4.153 | 5.006 | 4.150 | 4.999 | 4.162 | 11984.4 | 157609344 | 2.318 |
| `UpfrontQuantExactSIMD` | 0.998 | 0.980 | 3.437 | 4.139 | 3.434 | 4.250 | 3.508 | 14189.4 | 162409344 | 2.388 |
| `UpfrontSQ4ExactSIMD` | 1.000 | 1.000 | 6.845 | 8.246 | 6.841 | 8.239 | 6.947 | 14189.4 | 176812416 | 2.600 |
| `UpfrontSQ4FastScan` | 1.000 | 1.000 | 4.789 | 5.482 | 4.786 | 5.445 | 4.817 | 14189.4 | 176812416 | 2.600 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 3.803 | 4.330 | 3.800 | 4.325 | 3.812 | 14366.1 | 230409344 | 1.130 |

Plain HNSW graph **68000000 bytes**, FP32 vectors **153600000 bytes**, 1-bit sidecar **4800000 bytes**, SQ4 sidecar **19203072 bytes**, predicate index **4009344 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.054 | 0.063 | 0.053 | 0.061 | 55.1 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.036 | 0.163 | 0.035 | 8.590 | 57.3 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.034 | 0.136 | 0.033 | 0.135 | 57.3 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.046 | 0.159 | 0.046 | 0.158 | 57.3 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.052 | 0.126 | 0.051 | 0.125 | 55.1 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.070 | 0.085 | 0.069 | 0.084 | 106.5 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.055 | 0.195 | 0.054 | 0.194 | 212.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.121 | 0.199 | 0.120 | 0.197 | 212.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.086 | 0.170 | 0.086 | 0.169 | 212.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.046 | 0.138 | 0.045 | 0.137 | 106.5 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.212 | 0.281 | 0.211 | 0.280 | 505.3 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.222 | 0.518 | 0.220 | 0.515 | 1010.6 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.495 | 0.675 | 0.493 | 0.673 | 1010.6 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.290 | 0.436 | 0.288 | 0.434 | 1010.6 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.195 | 0.314 | 0.194 | 0.313 | 505.3 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.559 | 0.629 | 0.556 | 0.625 | 1004.9 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.504 | 0.654 | 0.501 | 0.650 | 2009.8 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.170 | 1.315 | 1.167 | 1.312 | 2009.8 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.770 | 0.931 | 0.767 | 0.928 | 2009.8 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.555 | 0.706 | 0.552 | 0.702 | 1004.9 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 2.854 | 4.099 | 2.851 | 4.096 | 5005.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 2.830 | 3.003 | 2.827 | 3.000 | 9005.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.877 | 5.017 | 4.874 | 5.014 | 9005.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.333 | 3.440 | 3.330 | 3.436 | 9005.5 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 2.545 | 2.684 | 2.542 | 2.681 | 7508.0 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 5.649 | 6.657 | 5.645 | 6.653 | 10004.2 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.993 | 5.505 | 6.812 | 5.468 | 6.808 | 14004.2 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.898 | 11.826 | 9.893 | 11.821 | 14004.2 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 6.575 | 8.226 | 6.571 | 8.222 | 14004.2 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.993 | 5.500 | 5.980 | 5.493 | 5.977 | 15148.5 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 10.284 | 11.897 | 10.280 | 11.893 | 25004.5 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 9.792 | 13.230 | 9.780 | 13.222 | 29004.5 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 19.169 | 25.113 | 19.164 | 25.106 | 29004.5 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 12.572 | 15.247 | 12.568 | 15.242 | 29004.5 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 10.620 | 12.194 | 10.616 | 12.190 | 31389.9 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 21.700 | 24.542 | 21.690 | 24.536 | 50004.3 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 14.926 | 18.370 | 14.921 | 18.358 | 54004.3 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 30.246 | 39.116 | 30.241 | 39.095 | 54004.3 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 27.075 | 29.767 | 27.061 | 29.757 | 54004.3 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.997 | 21.967 | 22.997 | 21.959 | 22.981 | 55238.0 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.051 | 0.073 | 0.050 | 0.072 | 50.8 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.047 | 0.067 | 0.046 | 0.066 | 50.8 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.046 | 0.059 | 0.045 | 0.058 | 50.8 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.046 | 0.055 | 0.045 | 0.055 | 50.8 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.050 | 0.057 | 0.049 | 0.056 | 50.8 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.064 | 0.078 | 0.063 | 0.077 | 108.0 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.071 | 0.089 | 0.070 | 0.088 | 216.0 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.142 | 0.166 | 0.141 | 0.165 | 216.0 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.092 | 0.114 | 0.091 | 0.113 | 216.0 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.066 | 0.091 | 0.065 | 0.090 | 108.0 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.257 | 0.302 | 0.255 | 0.300 | 508.1 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.275 | 0.460 | 0.273 | 0.457 | 1016.3 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.587 | 0.635 | 0.585 | 0.633 | 1016.3 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.347 | 0.470 | 0.344 | 0.468 | 1016.3 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.233 | 0.373 | 0.232 | 0.372 | 508.1 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.549 | 0.662 | 0.546 | 0.659 | 1008.6 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.558 | 0.605 | 0.555 | 0.601 | 2017.1 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.202 | 1.316 | 1.199 | 1.302 | 2017.1 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.743 | 0.814 | 0.741 | 0.810 | 2017.1 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.514 | 0.556 | 0.511 | 0.552 | 1008.6 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 3.223 | 3.505 | 3.219 | 3.500 | 5007.1 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.627 | 4.190 | 3.624 | 4.186 | 9007.1 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.984 | 7.448 | 6.980 | 7.444 | 9007.1 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.605 | 7.559 | 3.601 | 6.844 | 9007.1 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 0.997 | 2.842 | 3.493 | 2.839 | 3.489 | 7510.4 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 4.262 | 6.344 | 4.259 | 6.339 | 10010.0 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 5.265 | 7.749 | 5.262 | 7.744 | 14010.0 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.454 | 11.445 | 9.450 | 11.441 | 14010.0 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 5.825 | 7.606 | 5.822 | 7.602 | 14010.0 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 6.184 | 7.263 | 6.180 | 7.258 | 15148.7 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 12.682 | 16.853 | 12.676 | 16.836 | 25006.9 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 8.834 | 14.862 | 8.830 | 14.856 | 29006.9 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 16.741 | 23.192 | 16.737 | 23.188 | 29006.9 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 12.472 | 16.800 | 12.468 | 16.795 | 29006.9 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 10.520 | 14.362 | 10.510 | 14.357 | 31346.3 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 21.280 | 23.721 | 21.268 | 23.712 | 50011.2 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.997 | 13.712 | 27.064 | 13.694 | 26.818 | 54011.2 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 27.599 | 44.013 | 27.594 | 43.805 | 54011.2 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 18.940 | 22.828 | 18.935 | 22.819 | 54011.2 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 12.525 | 14.313 | 12.522 | 14.308 | 55143.4 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.054 | 0.178 | 0.053 | 0.175 | 49.3 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.052 | 0.184 | 0.051 | 0.183 | 49.3 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.051 | 0.125 | 0.051 | 0.124 | 49.3 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.051 | 0.133 | 0.050 | 0.133 | 49.3 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.055 | 0.268 | 0.055 | 0.266 | 49.3 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.085 | 0.105 | 0.084 | 0.104 | 100.5 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.086 | 0.269 | 0.085 | 0.266 | 200.9 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.113 | 0.267 | 0.112 | 0.264 | 200.9 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.109 | 0.149 | 0.108 | 0.148 | 200.9 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.088 | 0.094 | 0.087 | 0.093 | 100.5 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.441 | 0.473 | 0.440 | 0.470 | 500.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.454 | 0.648 | 0.453 | 0.646 | 1000.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.597 | 0.717 | 0.596 | 0.715 | 1000.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.512 | 0.603 | 0.511 | 0.601 | 1000.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.449 | 0.549 | 0.447 | 0.547 | 500.0 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.887 | 0.948 | 0.885 | 0.943 | 1000.6 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.910 | 1.164 | 0.908 | 1.161 | 2001.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.189 | 1.378 | 1.187 | 1.375 | 2001.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.019 | 1.165 | 1.017 | 1.163 | 2001.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.068 | 1.806 | 1.065 | 1.798 | 1000.6 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 3.787 | 4.213 | 3.784 | 3.997 | 5002.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.954 | 4.160 | 3.951 | 4.157 | 9002.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.413 | 6.280 | 5.410 | 6.275 | 9002.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 4.607 | 5.413 | 4.604 | 5.401 | 9002.1 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.997 | 4.048 | 5.700 | 4.045 | 5.697 | 7502.9 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 6.155 | 6.592 | 6.151 | 6.587 | 10004.5 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 6.393 | 7.056 | 6.390 | 7.052 | 14004.5 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 8.957 | 10.263 | 8.954 | 10.256 | 14004.5 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 7.182 | 7.524 | 7.178 | 7.521 | 14004.5 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 6.955 | 8.501 | 6.952 | 8.400 | 15150.7 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 10.452 | 14.653 | 10.448 | 14.645 | 25011.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 10.095 | 12.705 | 10.091 | 12.700 | 29011.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 19.297 | 22.669 | 19.283 | 22.664 | 29011.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 13.885 | 16.531 | 13.881 | 16.527 | 29011.7 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 11.862 | 17.005 | 11.851 | 17.000 | 31390.8 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 31.866 | 35.193 | 31.858 | 35.183 | 50002.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.997 | 14.619 | 17.588 | 14.614 | 17.581 | 54002.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 31.128 | 39.366 | 31.106 | 39.343 | 54002.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 20.312 | 29.259 | 20.299 | 29.251 | 54002.3 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 17.666 | 19.784 | 17.658 | 19.776 | 55227.3 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.048 | 0.091 | 0.048 | 0.088 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.051 | 0.063 | 0.050 | 0.061 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.032 | 0.048 | 0.032 | 0.047 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.031 | 0.042 | 0.030 | 0.041 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.035 | 0.049 | 0.035 | 0.049 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.040 | 0.059 | 0.039 | 0.057 | 100.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.042 | 0.141 | 0.041 | 0.140 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.076 | 0.248 | 0.075 | 0.245 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.061 | 0.128 | 0.061 | 0.127 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.059 | 0.182 | 0.058 | 0.180 | 100.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.133 | 0.221 | 0.131 | 0.218 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.119 | 0.252 | 0.118 | 0.251 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.378 | 0.559 | 0.377 | 0.556 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.195 | 0.295 | 0.193 | 0.293 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.148 | 0.208 | 0.146 | 0.204 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.229 | 0.385 | 0.227 | 0.379 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.265 | 0.467 | 0.263 | 0.464 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.573 | 0.870 | 0.571 | 0.867 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.357 | 0.532 | 0.355 | 0.529 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.274 | 0.342 | 0.271 | 0.339 | 1000.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.085 | 1.587 | 1.082 | 1.583 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.375 | 1.737 | 1.371 | 1.733 | 9000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.841 | 3.741 | 2.838 | 3.737 | 9000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.821 | 2.225 | 1.817 | 2.211 | 9000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 1.334 | 1.651 | 1.331 | 1.647 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.059 | 3.405 | 2.054 | 3.401 | 10000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 2.280 | 2.992 | 2.276 | 2.988 | 14000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.761 | 7.138 | 5.756 | 7.134 | 14000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 3.512 | 4.130 | 3.508 | 4.125 | 14000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 2.992 | 3.795 | 2.988 | 3.791 | 15140.2 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 4.470 | 7.102 | 4.466 | 7.097 | 25000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 4.039 | 4.662 | 4.034 | 4.658 | 29000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.162 | 12.932 | 12.157 | 12.927 | 29000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 7.211 | 9.118 | 7.200 | 9.114 | 29000.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 6.196 | 7.114 | 6.191 | 7.109 | 31385.6 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 8.225 | 17.582 | 8.221 | 17.550 | 50000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.993 | 5.928 | 6.330 | 5.925 | 6.327 | 54000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 18.503 | 20.818 | 18.496 | 20.813 | 54000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 14.153 | 15.559 | 14.147 | 14.686 | 54000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 6.764 | 8.384 | 6.760 | 8.380 | 55199.4 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.037 | 0.048 | 0.037 | 0.046 | 50.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.036 | 0.155 | 0.035 | 0.154 | 50.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.034 | 0.108 | 0.034 | 0.107 | 50.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.034 | 0.103 | 0.033 | 0.102 | 50.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.039 | 0.109 | 0.038 | 0.108 | 50.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.046 | 0.059 | 0.045 | 0.058 | 100.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.047 | 0.064 | 0.046 | 0.063 | 200.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.088 | 0.124 | 0.087 | 0.124 | 200.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.070 | 0.079 | 0.069 | 0.078 | 200.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.046 | 0.063 | 0.046 | 0.062 | 100.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.139 | 0.161 | 0.137 | 0.159 | 500.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.149 | 0.166 | 0.147 | 0.165 | 1000.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.331 | 0.362 | 0.329 | 0.361 | 1000.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.204 | 0.220 | 0.203 | 0.219 | 1000.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.133 | 0.146 | 0.132 | 0.144 | 500.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.279 | 0.312 | 0.277 | 0.310 | 1000.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.299 | 0.445 | 0.297 | 0.442 | 2000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.651 | 0.846 | 0.649 | 0.844 | 2000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.402 | 0.523 | 0.401 | 0.520 | 2000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.264 | 0.289 | 0.263 | 0.287 | 1000.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.349 | 1.507 | 1.347 | 1.504 | 5000.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.573 | 1.738 | 1.570 | 1.735 | 9000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.220 | 3.485 | 3.217 | 3.482 | 9000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 2.024 | 2.135 | 2.021 | 2.132 | 9000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.376 | 1.538 | 1.374 | 1.535 | 7500.0 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 2.369 | 2.741 | 2.367 | 2.738 | 10000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.270 | 2.543 | 2.267 | 2.539 | 14000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.311 | 5.704 | 5.307 | 5.701 | 14000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 3.224 | 3.438 | 3.221 | 3.433 | 14000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.550 | 2.894 | 2.547 | 2.891 | 15136.4 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 4.385 | 5.600 | 4.382 | 5.596 | 25000.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 3.663 | 4.205 | 3.659 | 4.201 | 29000.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.291 | 11.062 | 10.287 | 11.057 | 29000.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 5.996 | 6.369 | 5.993 | 6.365 | 29000.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.335 | 4.881 | 4.332 | 4.878 | 31309.6 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 7.382 | 9.802 | 7.379 | 9.798 | 50000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 5.392 | 5.904 | 5.383 | 5.891 | 54000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 17.763 | 18.536 | 17.760 | 18.529 | 54000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 10.320 | 10.614 | 10.316 | 10.600 | 54000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 6.010 | 6.909 | 6.007 | 6.905 | 55071.3 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.034 | 0.044 | 0.033 | 0.042 | 50.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.032 | 0.128 | 0.032 | 0.128 | 50.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.031 | 0.093 | 0.031 | 0.092 | 50.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.032 | 0.095 | 0.031 | 0.095 | 50.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.036 | 0.098 | 0.035 | 0.097 | 50.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.040 | 0.055 | 0.040 | 0.054 | 100.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.040 | 0.048 | 0.040 | 0.047 | 200.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.067 | 0.093 | 0.066 | 0.092 | 200.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.061 | 0.070 | 0.060 | 0.070 | 200.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.041 | 0.046 | 0.041 | 0.046 | 100.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.113 | 0.141 | 0.112 | 0.140 | 500.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.122 | 0.228 | 0.121 | 0.227 | 1000.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.265 | 0.356 | 0.264 | 0.354 | 1000.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.180 | 0.266 | 0.179 | 0.265 | 1000.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.122 | 0.227 | 0.121 | 0.226 | 500.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.227 | 0.261 | 0.226 | 0.259 | 1000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.249 | 0.342 | 0.247 | 0.340 | 2000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.523 | 0.619 | 0.520 | 0.616 | 2000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.346 | 0.431 | 0.344 | 0.428 | 2000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.242 | 0.380 | 0.240 | 0.368 | 1000.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.039 | 1.312 | 1.036 | 1.310 | 5000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.274 | 1.412 | 1.271 | 1.409 | 9000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.551 | 2.997 | 2.548 | 2.994 | 9000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.643 | 1.769 | 1.640 | 1.765 | 9000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.990 | 1.199 | 1.310 | 1.196 | 1.307 | 7500.0 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 1.902 | 2.489 | 1.895 | 2.486 | 10000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.059 | 2.292 | 2.056 | 2.288 | 14000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.638 | 5.472 | 4.635 | 5.468 | 14000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.912 | 3.110 | 2.910 | 3.107 | 14000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.453 | 2.632 | 2.450 | 2.628 | 15150.1 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 5.446 | 7.005 | 5.439 | 7.000 | 25000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 4.166 | 4.333 | 4.162 | 4.328 | 29000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.767 | 13.144 | 10.763 | 13.140 | 29000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 5.722 | 6.026 | 5.718 | 6.023 | 29000.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.208 | 4.616 | 4.205 | 4.612 | 31353.0 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 7.530 | 9.655 | 7.526 | 9.651 | 50000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.983 | 5.453 | 5.792 | 5.449 | 5.788 | 54000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 17.744 | 18.240 | 17.736 | 18.235 | 54000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 10.214 | 10.718 | 10.211 | 10.708 | 54000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.997 | 6.050 | 6.841 | 6.046 | 6.837 | 55568.4 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.055 | 0.133 | 0.054 | 0.132 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.050 | 0.064 | 0.049 | 0.063 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.046 | 0.053 | 0.046 | 0.052 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.048 | 0.130 | 0.047 | 0.129 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.052 | 0.119 | 0.051 | 0.118 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.069 | 0.169 | 0.068 | 0.169 | 115.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.065 | 0.078 | 0.064 | 0.078 | 230.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.090 | 0.157 | 0.089 | 0.156 | 230.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.086 | 0.164 | 0.085 | 0.163 | 230.1 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.065 | 0.134 | 0.064 | 0.133 | 115.1 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.274 | 0.326 | 0.273 | 0.322 | 827.4 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.293 | 0.332 | 0.290 | 0.329 | 1654.9 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.519 | 0.675 | 0.517 | 0.672 | 1654.9 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.371 | 0.462 | 0.369 | 0.459 | 1654.9 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.276 | 0.357 | 0.274 | 0.355 | 827.4 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.416 | 0.476 | 0.414 | 0.474 | 980.2 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.428 | 0.475 | 0.426 | 0.473 | 1960.5 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.700 | 0.791 | 0.698 | 0.788 | 1960.5 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.528 | 0.660 | 0.525 | 0.657 | 1960.5 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.418 | 0.506 | 0.416 | 0.503 | 980.2 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 2.141 | 2.213 | 2.138 | 2.209 | 4675.3 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.277 | 2.394 | 2.273 | 2.391 | 8675.3 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.538 | 5.025 | 3.535 | 5.020 | 8675.3 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 2.708 | 2.760 | 2.705 | 2.757 | 8675.3 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 2.266 | 2.369 | 2.263 | 2.366 | 7012.8 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 4.556 | 4.592 | 4.553 | 4.589 | 10408.0 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 4.740 | 5.067 | 4.736 | 5.063 | 14408.0 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.458 | 8.201 | 7.454 | 8.197 | 14408.0 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 5.631 | 5.796 | 5.627 | 5.793 | 14408.0 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 5.323 | 5.735 | 5.320 | 5.731 | 15590.7 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 8.375 | 8.909 | 8.371 | 8.905 | 15251.0 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 8.435 | 8.598 | 8.426 | 8.595 | 19251.0 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.251 | 12.719 | 12.247 | 12.715 | 19251.0 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 9.851 | 10.173 | 9.848 | 10.170 | 19251.0 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 9.217 | 9.720 | 9.214 | 9.716 | 20889.0 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 13.882 | 14.712 | 13.873 | 14.706 | 34422.5 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.993 | 12.801 | 13.511 | 12.791 | 13.508 | 38422.5 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 21.433 | 21.741 | 21.430 | 21.735 | 38422.5 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 15.781 | 16.040 | 15.774 | 16.036 | 38422.5 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 13.545 | 13.966 | 13.542 | 13.963 | 40691.3 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.076 | 0.092 | 0.076 | 0.091 | 57.9 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.073 | 0.089 | 0.072 | 0.088 | 65.0 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.070 | 0.161 | 0.070 | 0.160 | 65.0 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.071 | 0.161 | 0.071 | 0.160 | 65.0 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.077 | 0.151 | 0.076 | 0.150 | 57.9 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.114 | 0.141 | 0.114 | 0.140 | 116.4 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.113 | 0.121 | 0.112 | 0.121 | 232.9 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.156 | 0.274 | 0.155 | 0.273 | 232.9 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.137 | 0.218 | 0.137 | 0.218 | 232.9 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.112 | 0.186 | 0.111 | 0.186 | 116.4 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.450 | 0.656 | 0.448 | 0.654 | 546.2 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.459 | 0.599 | 0.457 | 0.597 | 1092.5 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.623 | 0.973 | 0.622 | 0.971 | 1092.5 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.512 | 0.698 | 0.510 | 0.696 | 1092.5 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.442 | 0.582 | 0.441 | 0.580 | 546.2 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.938 | 1.135 | 0.936 | 1.132 | 974.3 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.935 | 0.991 | 0.933 | 0.989 | 1948.7 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.236 | 1.344 | 1.234 | 1.342 | 1948.7 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.017 | 1.079 | 1.015 | 1.077 | 1948.7 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.911 | 0.972 | 0.909 | 0.970 | 974.3 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 4.316 | 4.713 | 4.309 | 4.710 | 5586.7 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.493 | 4.743 | 4.490 | 4.740 | 9586.7 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.145 | 6.572 | 6.142 | 6.569 | 9586.7 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 4.953 | 5.289 | 4.950 | 5.286 | 9586.7 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.401 | 4.867 | 4.398 | 4.864 | 8379.8 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 7.273 | 8.291 | 7.262 | 8.288 | 14159.2 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 7.217 | 7.700 | 7.209 | 7.696 | 18159.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 11.142 | 12.019 | 11.138 | 12.015 | 18159.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 8.669 | 9.342 | 8.666 | 9.338 | 18159.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 7.846 | 8.408 | 7.839 | 8.405 | 19699.8 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 16.715 | 19.986 | 16.712 | 19.981 | 57926.5 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 14.631 | 15.962 | 14.627 | 15.956 | 61926.5 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 28.746 | 29.732 | 28.742 | 29.729 | 61926.5 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 20.276 | 20.836 | 20.272 | 20.833 | 61926.5 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 15.200 | 16.483 | 15.196 | 16.476 | 62814.5 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 24.270 | 27.224 | 24.262 | 27.219 | 96569.7 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 18.710 | 19.700 | 18.706 | 19.695 | 100569.7 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 42.665 | 61.600 | 42.596 | 61.594 | 100569.7 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 28.387 | 28.999 | 28.377 | 28.995 | 100569.7 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 20.026 | 21.184 | 20.023 | 21.181 | 100689.4 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.054 | 0.073 | 0.053 | 0.070 | 58.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.049 | 0.055 | 0.049 | 0.055 | 58.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.048 | 0.121 | 0.048 | 0.121 | 58.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.048 | 0.114 | 0.048 | 0.113 | 58.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.053 | 0.120 | 0.053 | 0.119 | 58.0 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.085 | 0.196 | 0.084 | 0.195 | 178.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.075 | 0.104 | 0.074 | 0.103 | 356.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.103 | 0.199 | 0.102 | 0.198 | 356.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.103 | 0.140 | 0.102 | 0.139 | 356.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.081 | 0.101 | 0.081 | 0.100 | 178.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.225 | 0.292 | 0.224 | 0.286 | 484.5 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.229 | 0.268 | 0.227 | 0.266 | 968.9 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.365 | 0.500 | 0.364 | 0.498 | 968.9 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.278 | 0.376 | 0.277 | 0.375 | 968.9 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.222 | 0.305 | 0.221 | 0.303 | 484.5 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.439 | 0.614 | 0.437 | 0.611 | 888.7 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.445 | 0.495 | 0.442 | 0.493 | 1777.3 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.713 | 0.812 | 0.711 | 0.810 | 1777.3 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.534 | 0.592 | 0.532 | 0.571 | 1777.3 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.434 | 0.470 | 0.432 | 0.468 | 888.7 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.456 | 2.760 | 2.453 | 2.757 | 4738.8 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.635 | 2.783 | 2.632 | 2.780 | 8738.8 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.946 | 4.277 | 3.942 | 4.273 | 8738.8 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.034 | 3.133 | 3.030 | 3.129 | 8738.8 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.993 | 2.606 | 2.773 | 2.603 | 2.770 | 7108.0 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 4.671 | 5.279 | 4.667 | 5.276 | 9220.5 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.853 | 4.990 | 4.849 | 4.986 | 13220.5 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.696 | 8.334 | 7.692 | 8.331 | 13220.5 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 6.104 | 6.414 | 6.100 | 6.411 | 13220.5 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 5.546 | 5.843 | 5.542 | 5.839 | 14169.7 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 7.727 | 8.578 | 7.722 | 8.574 | 15913.1 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 7.621 | 7.930 | 7.617 | 7.926 | 19913.1 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 11.830 | 12.682 | 11.826 | 12.678 | 19913.1 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 9.118 | 9.593 | 9.115 | 9.589 | 19913.1 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.997 | 8.592 | 9.064 | 8.583 | 9.060 | 21629.1 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 13.356 | 15.115 | 13.344 | 15.111 | 38699.3 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 12.115 | 12.713 | 12.112 | 12.709 | 42699.3 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 21.179 | 24.401 | 21.175 | 24.397 | 42699.3 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 15.314 | 18.130 | 15.308 | 17.348 | 42699.3 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 12.596 | 13.254 | 12.592 | 13.250 | 44934.7 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 35/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 37/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 0/72 cells below 0.98 recall (worst 0.980).
- `UpfrontSQ4ExactSIMD`: ≤ ExactSIMD p50 in 10/72 cells; ≤ UpfrontQuantExactSIMD p50 in 9/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontSQ4FastScan`: ≤ ExactSIMD p50 in 12/72 cells; ≤ UpfrontQuantExactSIMD p50 in 9/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 35/72 cells; ≤ UpfrontQuantExactSIMD p50 in 29/72 cells; 0/72 cells below 0.98 recall (worst 0.990).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 68001750 | 9266708 |
| `fp32_vectors` | 153600268 | 142258833 |
| `roaring_predicate_index` | 3973912 | 2691719 |
| `quant_1bit_sidecar` | 4800266 | 4801709 |
| `quant_sq4_sidecar` | 19203820 | 14373037 |
| `quant_sq4_fastscan_sidecar` | 19203820 | 14375475 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 157574180 | 144950552 | 0.711 | 0.957 | 1.026 | 1.019 |
| `UpfrontQuantExactSIMD` | 162374446 | 149752261 | 0.733 | 0.988 | 1.057 | 1.053 |
| `UpfrontSQ4ExactSIMD` | 176778000 | 159323589 | 0.798 | 1.051 | 1.151 | 1.120 |
| `UpfrontSQ4FastScan` | 176778000 | 159326027 | 0.798 | 1.051 | 1.151 | 1.120 |
| `BudgetQuantHNSW` | 230376196 | 159018969 | 1.040 | 1.049 | 1.500 | 1.118 |

## Scaling `hard_intrinsic` N=200000

Sidecar build wall/CPU **0.63s / 0.63s**.

## Dataset `hard_intrinsic`

Measured on **N=200000**, **D=384**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **170.36s**, build CPU **170.34s**. Sidecar build wall/CPU **0.63s / 0.63s**. Unfiltered Recall@10 = **0.9633**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.893`, `alpha_lat=0.132`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 7.532 | 8.725 | 7.523 | 8.720 | 7.578 | 23949.2 | 315012448 | 2.316 |
| `UpfrontQuantExactSIMD` | 0.995 | 0.967 | 5.336 | 5.851 | 5.333 | 5.847 | 5.364 | 26359.6 | 324612448 | 2.387 |
| `UpfrontSQ4ExactSIMD` | 1.000 | 1.000 | 11.527 | 12.866 | 11.523 | 12.858 | 11.625 | 26359.6 | 353415520 | 2.599 |
| `UpfrontSQ4FastScan` | 1.000 | 1.000 | 7.842 | 8.297 | 7.839 | 8.292 | 7.838 | 26359.6 | 353415520 | 2.599 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 5.902 | 6.422 | 5.899 | 6.416 | 5.903 | 26825.0 | 460612448 | 1.128 |

Plain HNSW graph **136000000 bytes**, FP32 vectors **307200000 bytes**, 1-bit sidecar **9600000 bytes**, SQ4 sidecar **38403072 bytes**, predicate index **7812448 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.057 | 0.071 | 0.056 | 0.070 | 109.0 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.062 | 0.147 | 0.061 | 0.145 | 218.1 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.105 | 0.220 | 0.105 | 0.217 | 218.1 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.082 | 0.109 | 0.081 | 0.108 | 218.1 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.059 | 0.084 | 0.058 | 0.083 | 109.0 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.096 | 0.139 | 0.095 | 0.138 | 211.5 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.090 | 0.173 | 0.089 | 0.171 | 422.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.197 | 0.349 | 0.196 | 0.346 | 422.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.130 | 0.207 | 0.129 | 0.205 | 422.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.090 | 0.127 | 0.089 | 0.126 | 211.5 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.336 | 0.401 | 0.334 | 0.399 | 1009.3 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.353 | 0.508 | 0.350 | 0.505 | 2018.7 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.732 | 0.858 | 0.729 | 0.855 | 2018.7 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.461 | 0.637 | 0.458 | 0.634 | 2018.7 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.306 | 0.433 | 0.304 | 0.430 | 1009.3 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.691 | 0.800 | 0.688 | 0.797 | 2010.6 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.758 | 0.831 | 0.755 | 0.827 | 4021.1 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.555 | 1.974 | 1.551 | 1.970 | 4021.1 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.046 | 1.413 | 1.043 | 1.408 | 4021.1 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.718 | 1.300 | 0.716 | 1.296 | 2010.6 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 4.690 | 6.982 | 4.687 | 6.978 | 10010.2 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.341 | 4.743 | 4.337 | 4.739 | 14010.2 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 8.021 | 12.535 | 8.017 | 12.529 | 14010.2 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 5.764 | 7.376 | 5.760 | 7.319 | 14010.2 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 5.013 | 6.416 | 5.009 | 6.412 | 15271.2 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 8.324 | 9.288 | 8.320 | 9.285 | 20010.7 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.993 | 6.739 | 8.049 | 6.736 | 8.040 | 24010.7 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.219 | 12.877 | 12.210 | 12.873 | 24010.7 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 8.195 | 8.838 | 8.192 | 8.835 | 24010.7 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.993 | 7.122 | 7.738 | 7.119 | 7.735 | 26396.4 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 14.391 | 17.557 | 14.387 | 17.553 | 50009.8 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 10.661 | 12.410 | 10.657 | 12.403 | 54009.8 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 23.280 | 23.811 | 23.276 | 23.808 | 54009.8 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 15.138 | 15.488 | 15.131 | 15.484 | 54009.8 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 10.854 | 11.710 | 10.850 | 11.706 | 56185.6 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 27.717 | 30.434 | 27.713 | 30.429 | 100011.0 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.973 | 17.857 | 23.665 | 17.847 | 23.659 | 104011.0 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 40.913 | 45.380 | 40.900 | 45.373 | 104011.0 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 28.695 | 30.939 | 28.684 | 30.931 | 104011.0 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 19.180 | 27.058 | 19.176 | 27.040 | 105014.8 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.043 | 0.057 | 0.042 | 0.056 | 97.1 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.044 | 0.168 | 0.044 | 0.164 | 194.3 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.092 | 0.179 | 0.092 | 0.178 | 194.3 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.065 | 0.139 | 0.065 | 0.139 | 194.3 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.043 | 0.057 | 0.043 | 0.056 | 97.1 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.063 | 0.076 | 0.062 | 0.071 | 219.8 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.068 | 0.165 | 0.067 | 0.164 | 439.7 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.165 | 0.253 | 0.165 | 0.252 | 439.7 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.102 | 0.174 | 0.101 | 0.173 | 439.7 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.062 | 0.068 | 0.061 | 0.068 | 219.8 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.332 | 0.384 | 0.330 | 0.382 | 1019.3 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.329 | 0.460 | 0.327 | 0.457 | 2038.6 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.779 | 0.844 | 0.777 | 0.842 | 2038.6 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.477 | 0.573 | 0.475 | 0.571 | 2038.6 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.309 | 0.358 | 0.307 | 0.355 | 1019.3 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.698 | 0.847 | 0.696 | 0.844 | 2017.8 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.677 | 0.891 | 0.674 | 0.888 | 4035.6 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.523 | 1.698 | 1.520 | 1.686 | 4035.6 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.884 | 0.972 | 0.881 | 0.969 | 4035.6 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.569 | 0.636 | 0.567 | 0.633 | 2017.8 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 3.921 | 4.426 | 3.918 | 4.415 | 10019.2 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 3.550 | 3.902 | 3.547 | 3.898 | 14019.2 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 8.083 | 8.447 | 8.079 | 8.430 | 14019.2 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 4.757 | 5.208 | 4.754 | 5.204 | 14019.2 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.386 | 4.810 | 4.362 | 4.659 | 15276.0 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 8.185 | 9.305 | 8.181 | 9.297 | 20020.1 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 6.994 | 7.469 | 6.982 | 7.466 | 24020.1 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 15.162 | 23.919 | 15.151 | 23.903 | 24020.1 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 9.195 | 11.481 | 9.192 | 11.477 | 24020.1 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.997 | 8.434 | 10.245 | 8.431 | 10.240 | 26397.8 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 13.511 | 17.365 | 13.508 | 17.286 | 50017.8 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.983 | 11.910 | 12.308 | 11.898 | 12.304 | 54017.8 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 27.155 | 35.231 | 27.151 | 35.212 | 54017.8 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 28.420 | 29.958 | 28.413 | 29.952 | 54017.8 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 22.094 | 22.885 | 22.072 | 22.881 | 55985.2 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 27.892 | 30.444 | 27.881 | 30.438 | 100031.0 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.983 | 15.675 | 18.068 | 15.672 | 18.064 | 104031.0 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 40.814 | 42.441 | 40.810 | 42.437 | 104031.0 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 26.051 | 31.521 | 26.047 | 31.496 | 104031.0 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 16.295 | 16.803 | 16.292 | 16.800 | 104980.4 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.088 | 0.114 | 0.088 | 0.114 | 95.7 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.089 | 0.225 | 0.089 | 0.224 | 191.4 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.117 | 0.216 | 0.117 | 0.215 | 191.4 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.114 | 0.205 | 0.113 | 0.204 | 191.4 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.094 | 0.196 | 0.094 | 0.195 | 95.7 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.172 | 0.219 | 0.171 | 0.217 | 202.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.167 | 0.225 | 0.166 | 0.224 | 405.3 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.222 | 0.290 | 0.221 | 0.289 | 405.3 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.196 | 0.239 | 0.195 | 0.238 | 405.3 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.173 | 0.286 | 0.172 | 0.285 | 202.7 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.817 | 0.886 | 0.815 | 0.873 | 1000.6 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.831 | 0.895 | 0.829 | 0.892 | 2001.3 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.102 | 1.268 | 1.100 | 1.265 | 2001.3 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.924 | 0.961 | 0.922 | 0.958 | 2001.3 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.819 | 0.872 | 0.816 | 0.869 | 1000.6 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 1.431 | 1.505 | 1.428 | 1.500 | 2000.8 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.438 | 1.731 | 1.435 | 1.728 | 4001.5 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.027 | 2.912 | 2.024 | 2.909 | 4001.5 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.623 | 1.705 | 1.620 | 1.702 | 4001.5 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.430 | 1.523 | 1.427 | 1.519 | 2000.8 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 6.370 | 7.197 | 6.367 | 7.193 | 10005.3 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 6.573 | 8.169 | 6.570 | 8.165 | 14005.3 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.251 | 11.415 | 9.237 | 11.412 | 14005.3 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 7.472 | 7.563 | 7.465 | 7.560 | 14005.3 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 7.147 | 7.884 | 7.144 | 7.880 | 15268.3 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 9.478 | 12.197 | 9.470 | 12.181 | 20010.1 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 9.341 | 11.779 | 9.337 | 11.775 | 24010.1 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 14.346 | 16.371 | 14.342 | 16.367 | 24010.1 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 11.008 | 11.133 | 11.000 | 11.129 | 24010.1 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 10.318 | 10.891 | 10.315 | 10.888 | 26406.0 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 13.406 | 15.081 | 13.402 | 15.072 | 50020.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 11.887 | 12.604 | 11.878 | 12.600 | 54020.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 23.977 | 25.762 | 23.971 | 25.759 | 54020.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 16.160 | 16.264 | 16.156 | 16.258 | 54020.0 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 13.004 | 13.891 | 13.000 | 13.887 | 56182.1 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 32.220 | 33.129 | 32.216 | 33.121 | 100017.0 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.983 | 17.748 | 18.168 | 17.745 | 18.163 | 104017.0 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 41.934 | 42.939 | 41.930 | 42.781 | 104017.0 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 26.462 | 27.104 | 26.457 | 27.099 | 104017.0 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 17.672 | 17.958 | 17.669 | 17.954 | 105012.0 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.042 | 0.056 | 0.041 | 0.053 | 100.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.042 | 0.051 | 0.041 | 0.050 | 200.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.066 | 0.097 | 0.066 | 0.097 | 200.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.063 | 0.131 | 0.063 | 0.130 | 200.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.046 | 0.113 | 0.046 | 0.113 | 100.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.056 | 0.139 | 0.055 | 0.139 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.056 | 0.070 | 0.055 | 0.069 | 400.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.107 | 0.155 | 0.107 | 0.154 | 400.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.086 | 0.099 | 0.085 | 0.098 | 400.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.062 | 0.068 | 0.061 | 0.067 | 200.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.227 | 0.324 | 0.225 | 0.321 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.257 | 0.353 | 0.255 | 0.350 | 2000.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.529 | 0.796 | 0.527 | 0.793 | 2000.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.348 | 0.477 | 0.346 | 0.474 | 2000.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.247 | 0.330 | 0.245 | 0.328 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.442 | 0.601 | 0.440 | 0.598 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.468 | 0.528 | 0.466 | 0.525 | 4000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.010 | 1.323 | 1.007 | 1.320 | 4000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.652 | 0.675 | 0.648 | 0.672 | 4000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.455 | 0.509 | 0.452 | 0.507 | 2000.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 2.057 | 2.997 | 2.054 | 2.994 | 10000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.299 | 2.551 | 2.296 | 2.547 | 14000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.856 | 6.612 | 4.853 | 6.609 | 14000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.116 | 3.209 | 3.113 | 3.206 | 14000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 2.833 | 3.034 | 2.830 | 3.031 | 15258.6 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 3.580 | 5.458 | 3.577 | 5.454 | 20000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.473 | 3.959 | 3.470 | 3.955 | 24000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 8.533 | 10.919 | 8.530 | 10.915 | 24000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 5.179 | 5.394 | 5.173 | 5.391 | 24000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 4.440 | 5.035 | 4.437 | 5.031 | 26383.9 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 8.988 | 12.351 | 8.985 | 12.347 | 50000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 6.037 | 6.826 | 6.034 | 6.823 | 54000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 18.604 | 20.401 | 18.600 | 20.394 | 54000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 10.796 | 11.292 | 10.792 | 11.289 | 54000.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.153 | 8.079 | 7.149 | 8.075 | 56106.0 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 19.336 | 23.987 | 19.332 | 23.982 | 100000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 10.016 | 10.584 | 10.013 | 10.580 | 104000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 34.202 | 34.522 | 34.199 | 34.511 | 104000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 19.397 | 20.109 | 19.393 | 20.105 | 104000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 11.755 | 12.208 | 11.752 | 12.204 | 105007.2 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.049 | 0.067 | 0.049 | 0.067 | 100.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.053 | 0.188 | 0.052 | 0.185 | 200.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.103 | 0.191 | 0.103 | 0.190 | 200.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.075 | 0.086 | 0.074 | 0.086 | 200.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.052 | 0.060 | 0.051 | 0.059 | 100.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.071 | 0.083 | 0.070 | 0.082 | 200.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.075 | 0.085 | 0.074 | 0.085 | 400.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.174 | 0.201 | 0.173 | 0.200 | 400.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.107 | 0.121 | 0.106 | 0.120 | 400.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.072 | 0.160 | 0.071 | 0.160 | 200.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.321 | 0.506 | 0.319 | 0.504 | 1000.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.321 | 0.416 | 0.319 | 0.414 | 2000.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.758 | 0.846 | 0.756 | 0.844 | 2000.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.408 | 0.429 | 0.406 | 0.427 | 2000.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.264 | 0.312 | 0.262 | 0.302 | 1000.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.661 | 0.705 | 0.658 | 0.702 | 2000.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.619 | 0.755 | 0.617 | 0.752 | 4000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.433 | 13.429 | 1.430 | 13.417 | 4000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.767 | 0.814 | 0.764 | 0.810 | 4000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.485 | 0.520 | 0.482 | 0.517 | 2000.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 3.018 | 3.344 | 3.014 | 3.340 | 10000.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 2.605 | 2.820 | 2.601 | 2.816 | 14000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.094 | 6.884 | 6.091 | 6.881 | 14000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.599 | 3.794 | 3.596 | 3.791 | 14000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 3.039 | 3.322 | 3.036 | 3.319 | 15249.9 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 5.170 | 6.203 | 5.159 | 6.199 | 20000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 3.806 | 4.159 | 3.802 | 4.155 | 24000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 9.729 | 11.726 | 9.725 | 11.722 | 24000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 5.947 | 6.174 | 5.943 | 6.171 | 24000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.997 | 4.852 | 5.252 | 4.848 | 5.248 | 26356.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 12.549 | 14.345 | 12.545 | 14.341 | 50000.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 6.364 | 7.090 | 6.360 | 7.084 | 54000.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 21.414 | 21.750 | 21.410 | 21.736 | 54000.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 12.143 | 12.630 | 12.139 | 12.626 | 54000.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.875 | 9.159 | 7.871 | 9.155 | 56092.4 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 24.405 | 28.225 | 24.401 | 28.220 | 100000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.987 | 10.923 | 11.277 | 10.919 | 11.273 | 104000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 34.895 | 35.256 | 34.885 | 35.252 | 104000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 20.796 | 21.183 | 20.792 | 21.180 | 104000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 11.621 | 12.386 | 11.618 | 12.383 | 104907.4 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.044 | 0.061 | 0.043 | 0.060 | 100.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.043 | 0.059 | 0.043 | 0.058 | 200.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.067 | 0.101 | 0.067 | 0.100 | 200.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.064 | 0.073 | 0.064 | 0.072 | 200.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.060 | 0.048 | 0.059 | 100.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.056 | 0.070 | 0.056 | 0.069 | 200.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.058 | 0.076 | 0.057 | 0.075 | 400.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.113 | 0.155 | 0.112 | 0.154 | 400.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.091 | 0.107 | 0.090 | 0.106 | 400.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.063 | 0.088 | 0.063 | 0.086 | 200.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.234 | 0.309 | 0.232 | 0.307 | 1000.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.260 | 0.370 | 0.258 | 0.368 | 2000.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.535 | 0.701 | 0.533 | 0.699 | 2000.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.356 | 0.438 | 0.354 | 0.436 | 2000.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.255 | 0.344 | 0.254 | 0.342 | 1000.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.439 | 0.576 | 0.436 | 0.573 | 2000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.477 | 0.541 | 0.474 | 0.538 | 4000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.061 | 1.287 | 1.059 | 1.284 | 4000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.653 | 0.689 | 0.650 | 0.686 | 4000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.459 | 0.486 | 0.456 | 0.483 | 2000.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.053 | 3.016 | 2.051 | 3.008 | 10000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 2.290 | 2.518 | 2.287 | 2.514 | 14000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.880 | 6.660 | 4.868 | 6.657 | 14000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.107 | 3.162 | 3.104 | 3.159 | 14000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.997 | 2.863 | 3.117 | 2.859 | 3.113 | 15267.3 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 3.599 | 5.741 | 3.596 | 5.733 | 20000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 0.987 | 3.469 | 3.966 | 3.466 | 3.962 | 24000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 8.667 | 11.165 | 8.663 | 11.151 | 24000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 5.231 | 5.420 | 5.228 | 5.417 | 24000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.990 | 4.448 | 5.063 | 4.445 | 5.060 | 26403.9 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 8.479 | 13.541 | 8.476 | 13.538 | 50000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.983 | 6.085 | 7.135 | 6.082 | 7.131 | 54000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 18.913 | 20.449 | 18.910 | 20.445 | 54000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 11.285 | 11.609 | 11.281 | 11.606 | 54000.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 8.068 | 9.020 | 8.064 | 9.016 | 57298.6 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 23.194 | 25.156 | 23.190 | 25.152 | 100000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 10.731 | 11.221 | 10.727 | 11.217 | 104000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 34.657 | 34.871 | 34.654 | 34.863 | 104000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 19.879 | 20.159 | 19.871 | 20.138 | 104000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 11.521 | 12.359 | 11.518 | 12.356 | 105197.4 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.066 | 0.193 | 0.065 | 0.192 | 115.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.064 | 0.139 | 0.063 | 0.138 | 230.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.091 | 0.165 | 0.091 | 0.164 | 230.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.086 | 0.108 | 0.086 | 0.100 | 230.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.069 | 0.083 | 0.069 | 0.083 | 115.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.092 | 0.233 | 0.091 | 0.231 | 227.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.090 | 0.166 | 0.089 | 0.165 | 454.2 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.145 | 0.235 | 0.144 | 0.234 | 454.2 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.121 | 0.140 | 0.120 | 0.139 | 454.2 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.095 | 0.205 | 0.095 | 0.204 | 227.1 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.413 | 0.491 | 0.411 | 0.486 | 999.7 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.431 | 0.496 | 0.429 | 0.493 | 1999.4 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.736 | 0.924 | 0.733 | 0.921 | 1999.4 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.534 | 0.566 | 0.532 | 0.563 | 1999.4 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.420 | 0.536 | 0.418 | 0.534 | 999.7 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.740 | 0.955 | 0.737 | 0.952 | 1830.6 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.781 | 0.874 | 0.778 | 0.872 | 3661.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.325 | 1.546 | 1.322 | 1.543 | 3661.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.924 | 0.954 | 0.921 | 0.951 | 3661.3 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.739 | 0.777 | 0.737 | 0.774 | 1830.6 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 3.957 | 4.174 | 3.954 | 4.162 | 8719.4 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 4.204 | 4.729 | 4.198 | 4.724 | 12719.4 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.497 | 7.671 | 6.493 | 7.667 | 12719.4 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 4.976 | 5.107 | 4.972 | 5.100 | 12719.4 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.663 | 5.010 | 4.659 | 5.007 | 13824.1 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 8.019 | 9.066 | 8.011 | 9.059 | 17716.7 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 7.954 | 8.405 | 7.950 | 8.401 | 21716.7 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.616 | 14.530 | 12.611 | 14.526 | 21716.7 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 9.562 | 9.807 | 9.559 | 9.803 | 21716.7 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 8.935 | 9.340 | 8.931 | 9.335 | 23858.8 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 14.166 | 15.207 | 14.163 | 15.202 | 30472.3 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.983 | 13.179 | 13.670 | 13.175 | 13.666 | 34472.3 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 21.396 | 22.862 | 21.392 | 22.857 | 34472.3 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 16.054 | 17.105 | 16.050 | 17.100 | 34472.3 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 14.477 | 15.351 | 14.467 | 15.337 | 37790.1 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 27.396 | 34.695 | 27.392 | 34.690 | 68747.6 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 20.803 | 22.483 | 20.799 | 22.438 | 72747.6 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 39.049 | 39.516 | 39.045 | 39.512 | 72747.6 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 28.387 | 28.712 | 28.380 | 28.705 | 72747.6 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 22.165 | 22.921 | 22.161 | 22.917 | 74246.9 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.119 | 0.295 | 0.118 | 0.294 | 130.3 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.116 | 0.186 | 0.115 | 0.185 | 260.5 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.173 | 0.364 | 0.172 | 0.363 | 260.5 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.141 | 0.226 | 0.141 | 0.225 | 260.5 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.119 | 0.182 | 0.118 | 0.174 | 130.3 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.197 | 0.310 | 0.194 | 0.309 | 219.6 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.194 | 0.236 | 0.193 | 0.235 | 439.1 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.282 | 0.328 | 0.281 | 0.327 | 439.1 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.224 | 0.269 | 0.223 | 0.261 | 439.1 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.191 | 0.209 | 0.190 | 0.208 | 219.6 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.897 | 1.027 | 0.895 | 1.025 | 926.1 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.863 | 0.931 | 0.861 | 0.928 | 1852.3 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.263 | 1.415 | 1.260 | 1.412 | 1852.3 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.952 | 1.033 | 0.950 | 1.030 | 1852.3 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.827 | 0.935 | 0.825 | 0.933 | 926.1 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 1.846 | 2.143 | 1.843 | 2.139 | 1856.9 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.784 | 1.924 | 1.781 | 1.921 | 3713.9 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.491 | 2.842 | 2.488 | 2.839 | 3713.9 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.941 | 2.070 | 1.938 | 2.067 | 3713.9 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.705 | 1.834 | 1.702 | 1.831 | 1856.9 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 8.021 | 9.548 | 8.018 | 9.544 | 11301.3 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 7.980 | 8.411 | 7.976 | 8.407 | 15301.3 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 11.491 | 12.364 | 11.488 | 12.352 | 15301.3 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 9.112 | 9.817 | 9.109 | 9.813 | 15301.3 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 8.736 | 9.191 | 8.733 | 9.186 | 16716.2 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 14.172 | 15.561 | 14.168 | 15.554 | 28061.2 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.993 | 13.053 | 13.634 | 13.049 | 13.630 | 32061.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 20.606 | 22.820 | 20.597 | 22.816 | 32061.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 16.309 | 17.207 | 16.306 | 17.203 | 32061.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 14.384 | 15.251 | 14.380 | 15.247 | 35201.7 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 42.722 | 45.870 | 42.718 | 45.862 | 118493.3 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.980 | 27.914 | 29.092 | 27.909 | 29.088 | 122493.3 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 56.575 | 58.496 | 56.561 | 58.491 | 122493.3 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 39.887 | 41.150 | 39.883 | 41.146 | 122493.3 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 28.589 | 29.427 | 28.585 | 29.380 | 123272.3 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 65.365 | 71.324 | 64.870 | 71.317 | 197240.5 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.967 | 36.737 | 39.251 | 36.732 | 39.246 | 201240.5 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 83.836 | 85.363 | 83.826 | 85.332 | 201240.5 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 55.397 | 57.689 | 55.393 | 57.681 | 201240.5 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.997 | 37.000 | 38.847 | 36.991 | 38.843 | 201346.5 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.066 | 0.244 | 0.066 | 0.243 | 101.1 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.064 | 0.137 | 0.064 | 0.137 | 202.3 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.090 | 0.166 | 0.090 | 0.165 | 202.3 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.087 | 0.097 | 0.087 | 0.097 | 202.3 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.071 | 0.085 | 0.070 | 0.084 | 101.1 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.102 | 0.246 | 0.101 | 0.245 | 227.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.102 | 0.189 | 0.101 | 0.188 | 454.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.163 | 0.257 | 0.162 | 0.256 | 454.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.132 | 0.157 | 0.132 | 0.156 | 454.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.107 | 0.129 | 0.106 | 0.128 | 227.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.428 | 0.549 | 0.426 | 0.547 | 964.1 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.442 | 0.527 | 0.440 | 0.525 | 1928.2 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.715 | 0.885 | 0.713 | 0.883 | 1928.2 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.530 | 0.570 | 0.527 | 0.567 | 1928.2 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.427 | 0.462 | 0.425 | 0.460 | 964.1 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.877 | 1.142 | 0.874 | 1.139 | 2052.2 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.914 | 1.032 | 0.911 | 1.029 | 4104.3 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.554 | 2.056 | 1.551 | 2.053 | 4104.3 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.116 | 1.176 | 1.113 | 1.172 | 4104.3 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.882 | 0.943 | 0.879 | 0.941 | 2052.2 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 4.578 | 5.252 | 4.575 | 5.248 | 8913.1 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.782 | 5.192 | 4.779 | 5.188 | 12913.1 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.477 | 8.984 | 7.474 | 8.981 | 12913.1 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 5.394 | 6.077 | 5.391 | 6.073 | 12913.1 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.850 | 5.829 | 4.847 | 5.826 | 13499.2 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 8.199 | 10.137 | 8.196 | 10.133 | 17514.3 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 0.987 | 7.938 | 8.396 | 7.934 | 8.392 | 21514.3 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 12.554 | 14.859 | 12.550 | 14.856 | 21514.3 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 9.507 | 9.739 | 9.503 | 9.735 | 21514.3 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.990 | 8.942 | 9.282 | 8.938 | 9.278 | 23649.4 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 14.090 | 16.692 | 14.086 | 16.688 | 31551.5 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 12.577 | 13.116 | 12.573 | 13.112 | 35551.5 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 21.929 | 23.226 | 21.920 | 23.222 | 35551.5 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 16.204 | 16.792 | 16.201 | 16.788 | 35551.5 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.997 | 14.277 | 15.948 | 14.274 | 15.943 | 38861.7 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 31.808 | 36.065 | 31.803 | 36.056 | 75888.0 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.977 | 22.229 | 22.679 | 22.225 | 22.675 | 79888.0 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 41.726 | 51.794 | 41.722 | 51.733 | 79888.0 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 29.516 | 32.333 | 29.512 | 32.329 | 79888.0 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 23.106 | 24.313 | 23.098 | 24.309 | 81686.1 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 26/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 46/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 3/72 cells below 0.98 recall (worst 0.967).
- `UpfrontSQ4ExactSIMD`: ≤ ExactSIMD p50 in 0/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontSQ4FastScan`: ≤ ExactSIMD p50 in 9/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 31/72 cells; ≤ UpfrontQuantExactSIMD p50 in 25/72 cells; 0/72 cells below 0.98 recall (worst 0.990).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 136001750 | 19218146 |
| `fp32_vectors` | 307200268 | 284519600 |
| `roaring_predicate_index` | 7838916 | 5287397 |
| `quant_1bit_sidecar` | 9600266 | 9603177 |
| `quant_sq4_sidecar` | 38403820 | 28372439 |
| `quant_sq4_fastscan_sidecar` | 38403820 | 28377538 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 315039184 | 289806997 | 0.711 | 0.954 | 1.026 | 1.019 |
| `UpfrontQuantExactSIMD` | 324639450 | 299410174 | 0.732 | 0.986 | 1.057 | 1.052 |
| `UpfrontSQ4ExactSIMD` | 353443004 | 318179436 | 0.797 | 1.048 | 1.151 | 1.118 |
| `UpfrontSQ4FastScan` | 353443004 | 318184535 | 0.797 | 1.048 | 1.151 | 1.118 |
| `BudgetQuantHNSW` | 460641200 | 318628320 | 1.039 | 1.049 | 1.499 | 1.120 |

## Public `glove-100-angular`

## Dataset `glove-100-angular`

Public source **glove-100-angular** from `https://ann-benchmarks.com/glove-100-angular.hdf5` (SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`). Deterministic subset **N=50000**, **D=100**, **Q=50**, unit-normalized.

Measured on **N=50000**, **D=100**, **Q=50** `glove-100-angular` vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build wall **17.89s**, build CPU **17.89s**. Sidecar build wall/CPU **0.03s / 0.13s**. Unfiltered Recall@10 = **0.9180**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.890`, `alpha_lat=0.132`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 1.070 | 1.234 | 1.068 | 1.316 | 1.080 | 5972.7 | 22000128 | 0.647 |
| `UpfrontQuantExactSIMD` | 0.994 | 0.930 | 1.226 | 1.313 | 1.224 | 1.481 | 1.234 | 7885.8 | 22800128 | 0.671 |
| `UpfrontSQ4ExactSIMD` | 1.000 | 1.000 | 1.592 | 1.706 | 1.590 | 1.721 | 1.595 | 7885.8 | 24500928 | 0.721 |
| `UpfrontSQ4FastScan` | 1.000 | 1.000 | 1.370 | 1.472 | 1.369 | 1.555 | 1.375 | 7885.8 | 24501728 | 0.721 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 1.298 | 1.410 | 1.296 | 1.578 | 1.306 | 7589.6 | 56800128 | 1.082 |

Plain HNSW graph **34000000 bytes**, FP32 vectors **20000000 bytes**, 1-bit sidecar **800000 bytes**, SQ4 sidecar **2500800 bytes**, predicate index **2000128 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.035 | 0.023 | 6.154 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.023 | 0.074 | 0.022 | 6.191 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.023 | 0.066 | 0.022 | 0.065 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.023 | 0.082 | 0.022 | 6.202 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.025 | 0.076 | 0.025 | 6.194 | 29.7 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.026 | 0.031 | 0.025 | 0.030 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.030 | 0.025 | 0.030 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.026 | 0.042 | 0.025 | 0.042 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.025 | 0.127 | 0.025 | 0.126 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.028 | 0.083 | 0.028 | 0.082 | 55.6 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.053 | 0.073 | 0.052 | 0.072 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.058 | 0.112 | 0.057 | 0.112 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.091 | 0.163 | 0.090 | 0.163 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.065 | 0.120 | 0.064 | 0.120 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.152 | 0.054 | 0.151 | 255.0 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.086 | 0.167 | 0.085 | 0.166 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.093 | 0.160 | 0.092 | 0.160 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.138 | 0.253 | 0.138 | 0.252 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.106 | 0.174 | 0.106 | 0.174 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.087 | 0.156 | 0.087 | 0.150 | 505.5 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.561 | 0.767 | 0.560 | 0.765 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.574 | 0.664 | 0.572 | 0.659 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.768 | 0.843 | 0.766 | 0.841 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.640 | 0.711 | 0.638 | 0.710 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.560 | 0.662 | 0.558 | 0.660 | 2504.8 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.245 | 1.493 | 1.242 | 1.490 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.432 | 1.538 | 1.429 | 1.535 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.733 | 1.860 | 1.730 | 1.857 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.538 | 1.616 | 1.535 | 1.613 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.467 | 1.557 | 1.465 | 1.554 | 7507.0 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 1.987 | 2.539 | 1.984 | 2.536 | 12504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.994 | 2.456 | 2.549 | 2.453 | 2.546 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.189 | 3.266 | 3.183 | 3.262 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 2.769 | 2.896 | 2.765 | 2.893 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.998 | 2.667 | 2.799 | 2.664 | 2.795 | 17771.3 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 3.147 | 3.648 | 3.144 | 3.622 | 25004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.970 | 3.740 | 3.829 | 3.738 | 3.825 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.248 | 5.328 | 5.245 | 5.325 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 4.360 | 4.451 | 4.357 | 4.447 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 4.072 | 4.257 | 4.069 | 4.253 | 30654.7 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.021 | 0.033 | 0.021 | 0.031 | 20.8 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.022 | 0.031 | 0.021 | 6.150 | 20.8 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.021 | 0.026 | 0.020 | 0.026 | 20.8 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.021 | 0.064 | 0.021 | 0.063 | 20.8 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.024 | 0.079 | 0.023 | 6.197 | 20.8 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.024 | 0.030 | 0.024 | 0.029 | 51.5 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.025 | 0.070 | 0.024 | 0.069 | 51.5 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.025 | 0.076 | 0.025 | 1.471 | 51.5 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.025 | 0.070 | 0.024 | 0.070 | 51.5 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.028 | 0.128 | 0.027 | 0.128 | 51.5 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.050 | 0.072 | 0.049 | 0.065 | 258.5 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.056 | 0.070 | 0.055 | 0.069 | 517.1 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.089 | 0.143 | 0.088 | 0.142 | 517.1 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.065 | 0.124 | 0.064 | 0.124 | 517.1 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.055 | 0.108 | 0.054 | 0.107 | 258.5 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.083 | 0.098 | 0.082 | 0.097 | 509.3 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.093 | 0.115 | 0.092 | 0.114 | 1018.6 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.137 | 0.156 | 0.136 | 0.156 | 1018.6 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.106 | 0.213 | 0.105 | 0.212 | 1018.6 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.087 | 0.143 | 0.087 | 0.142 | 509.3 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.508 | 0.665 | 0.507 | 0.663 | 2508.8 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.529 | 0.646 | 0.527 | 0.644 | 5017.7 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.722 | 0.819 | 0.719 | 0.817 | 5017.7 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.594 | 0.665 | 0.592 | 0.663 | 5017.7 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.517 | 0.629 | 0.515 | 0.627 | 2508.8 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.160 | 1.386 | 1.157 | 1.383 | 5008.5 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.998 | 1.318 | 1.437 | 1.315 | 1.433 | 9008.5 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.648 | 1.817 | 1.645 | 1.813 | 9008.5 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.448 | 1.525 | 1.445 | 1.521 | 9008.5 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.994 | 1.381 | 1.482 | 1.378 | 1.479 | 7512.4 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 2.207 | 2.861 | 2.203 | 2.856 | 12509.2 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 2.642 | 2.779 | 2.639 | 2.775 | 16509.2 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.391 | 3.628 | 3.387 | 3.494 | 16509.2 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 2.953 | 3.117 | 2.950 | 3.114 | 16509.2 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.996 | 2.931 | 3.058 | 2.928 | 3.055 | 17730.9 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 2.911 | 3.384 | 2.908 | 3.381 | 25012.4 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.966 | 3.474 | 3.607 | 3.471 | 3.604 | 29012.4 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.997 | 5.185 | 4.994 | 5.182 | 29012.4 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 4.101 | 4.264 | 4.096 | 4.260 | 29012.4 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 3.849 | 4.372 | 3.846 | 4.368 | 30582.8 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.034 | 0.078 | 0.033 | 0.077 | 21.9 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.088 | 0.026 | 0.087 | 21.9 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.027 | 0.111 | 0.026 | 0.111 | 21.9 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.024 | 0.040 | 0.024 | 0.039 | 21.9 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.028 | 0.038 | 0.027 | 0.038 | 21.9 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.044 | 0.092 | 0.044 | 0.090 | 49.3 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.044 | 0.098 | 0.044 | 0.098 | 49.3 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.046 | 0.089 | 0.045 | 0.088 | 49.3 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.046 | 0.088 | 0.046 | 0.088 | 49.3 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.050 | 0.125 | 0.049 | 0.125 | 49.3 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.171 | 0.275 | 0.171 | 0.275 | 250.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.177 | 0.229 | 0.176 | 0.228 | 500.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.195 | 0.271 | 0.194 | 0.270 | 500.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.183 | 0.254 | 0.183 | 0.253 | 500.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.175 | 0.245 | 0.174 | 0.244 | 250.0 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.351 | 0.378 | 0.350 | 0.378 | 500.6 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.359 | 0.383 | 0.358 | 0.382 | 1001.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.391 | 0.417 | 0.390 | 0.416 | 1001.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.365 | 0.435 | 0.365 | 0.434 | 1001.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.357 | 0.429 | 0.357 | 0.428 | 500.6 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.343 | 1.457 | 1.341 | 1.453 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.385 | 1.454 | 1.383 | 1.452 | 5004.7 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.586 | 1.682 | 1.584 | 1.680 | 5004.7 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.446 | 1.494 | 1.444 | 1.492 | 5004.7 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.364 | 1.446 | 1.362 | 1.444 | 2502.4 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.242 | 2.386 | 2.239 | 2.382 | 5004.7 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.416 | 2.546 | 2.413 | 2.542 | 9004.7 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.715 | 2.872 | 2.712 | 2.869 | 9004.7 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.532 | 2.654 | 2.529 | 2.617 | 9004.7 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.996 | 2.468 | 2.651 | 2.465 | 2.649 | 7506.8 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 2.978 | 3.149 | 2.971 | 3.145 | 12509.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.988 | 3.431 | 3.563 | 3.428 | 3.560 | 16509.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.172 | 4.284 | 4.169 | 4.280 | 16509.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.738 | 3.901 | 3.733 | 3.898 | 16509.7 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.998 | 3.699 | 3.883 | 3.696 | 3.880 | 17788.1 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 3.631 | 4.355 | 3.625 | 4.351 | 25019.1 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.970 | 4.224 | 4.390 | 4.221 | 4.388 | 29019.1 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 5.728 | 5.944 | 5.724 | 5.941 | 29019.1 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 4.827 | 5.027 | 4.825 | 5.025 | 29019.1 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.996 | 4.628 | 4.824 | 4.625 | 4.821 | 30712.5 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.036 | 0.026 | 0.035 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.072 | 0.026 | 0.071 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.026 | 0.071 | 0.026 | 0.070 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.072 | 0.026 | 0.071 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.029 | 0.075 | 0.029 | 0.074 | 25.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.029 | 0.036 | 0.028 | 0.035 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.029 | 0.088 | 0.029 | 0.087 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.029 | 0.076 | 0.028 | 0.075 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.029 | 0.113 | 0.028 | 0.112 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.032 | 0.077 | 0.032 | 0.077 | 50.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.051 | 0.119 | 0.051 | 0.118 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.052 | 0.146 | 0.051 | 0.146 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.067 | 0.122 | 0.067 | 0.121 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.059 | 0.111 | 0.059 | 0.110 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.141 | 0.053 | 0.140 | 250.0 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.078 | 0.098 | 0.077 | 0.096 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.079 | 0.092 | 0.079 | 0.091 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.113 | 0.173 | 0.112 | 0.172 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.093 | 0.160 | 0.093 | 0.160 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.082 | 0.137 | 0.081 | 0.136 | 500.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.358 | 0.435 | 0.357 | 0.433 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.381 | 0.450 | 0.378 | 0.448 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.580 | 0.655 | 0.578 | 0.653 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.453 | 0.524 | 0.451 | 0.522 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.375 | 0.442 | 0.373 | 0.440 | 2500.0 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 0.709 | 0.778 | 0.707 | 0.774 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.909 | 0.942 | 0.906 | 0.939 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.209 | 1.285 | 1.206 | 1.282 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.018 | 1.104 | 1.015 | 1.100 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.990 | 0.953 | 1.028 | 0.950 | 1.026 | 7500.0 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 1.256 | 1.447 | 1.253 | 1.445 | 12500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.988 | 1.733 | 1.833 | 1.729 | 1.830 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.455 | 2.570 | 2.452 | 2.566 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 2.036 | 2.162 | 2.033 | 2.159 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.996 | 1.973 | 2.128 | 1.969 | 2.122 | 17761.2 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 2.087 | 2.235 | 2.084 | 2.232 | 25000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.982 | 2.676 | 2.778 | 2.673 | 2.775 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.179 | 4.277 | 4.176 | 4.274 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 3.289 | 3.436 | 3.286 | 3.433 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 3.003 | 3.184 | 2.999 | 3.181 | 30658.6 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.029 | 0.096 | 0.029 | 0.094 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.028 | 0.078 | 0.027 | 0.077 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.028 | 0.134 | 0.027 | 0.134 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.073 | 0.027 | 0.073 | 25.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.031 | 0.084 | 0.030 | 0.084 | 25.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.031 | 0.159 | 0.030 | 0.158 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.032 | 0.086 | 0.031 | 0.085 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.034 | 0.104 | 0.033 | 0.099 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.031 | 0.122 | 0.031 | 0.122 | 50.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.035 | 0.042 | 0.034 | 0.042 | 50.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.056 | 0.077 | 0.056 | 0.076 | 250.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.061 | 0.139 | 0.061 | 0.138 | 500.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.096 | 0.186 | 0.095 | 0.185 | 500.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.069 | 0.130 | 0.068 | 0.129 | 500.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.059 | 0.120 | 0.058 | 0.119 | 250.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.087 | 0.097 | 0.086 | 0.096 | 500.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.097 | 0.116 | 0.097 | 0.116 | 1000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.149 | 0.170 | 0.148 | 0.170 | 1000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.109 | 0.170 | 0.108 | 0.169 | 1000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.091 | 0.154 | 0.090 | 0.153 | 500.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.400 | 0.447 | 0.397 | 0.445 | 2500.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.402 | 0.476 | 0.401 | 0.474 | 5000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.595 | 0.713 | 0.593 | 0.711 | 5000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.467 | 0.557 | 0.465 | 0.555 | 5000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.388 | 0.507 | 0.387 | 0.506 | 2500.0 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 0.746 | 0.915 | 0.743 | 0.911 | 5000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.913 | 1.008 | 0.911 | 1.005 | 9000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.226 | 1.354 | 1.222 | 1.351 | 9000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.024 | 1.175 | 1.022 | 1.172 | 9000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 0.959 | 1.065 | 0.956 | 1.062 | 7500.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 1.268 | 1.533 | 1.265 | 1.530 | 12500.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.996 | 1.737 | 1.831 | 1.734 | 1.828 | 16500.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.452 | 2.569 | 2.449 | 2.565 | 16500.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 2.046 | 2.141 | 2.043 | 2.137 | 16500.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.996 | 1.935 | 2.081 | 1.932 | 2.077 | 17689.3 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 2.121 | 2.605 | 2.118 | 2.601 | 25000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.964 | 2.704 | 2.846 | 2.701 | 2.843 | 29000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.200 | 4.319 | 4.197 | 4.316 | 29000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 3.286 | 3.404 | 3.282 | 3.401 | 29000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 3.003 | 3.139 | 2.996 | 3.136 | 30422.3 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.037 | 0.027 | 0.035 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.027 | 0.043 | 0.027 | 0.043 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.026 | 0.032 | 0.026 | 0.031 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.079 | 0.026 | 0.078 | 25.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.038 | 0.030 | 0.038 | 25.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.029 | 0.045 | 0.029 | 0.041 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.030 | 0.089 | 0.030 | 0.088 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.029 | 0.075 | 0.028 | 0.074 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.029 | 0.074 | 0.029 | 0.073 | 50.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.033 | 0.117 | 0.033 | 0.116 | 50.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.052 | 0.110 | 0.052 | 0.109 | 250.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.052 | 0.109 | 0.052 | 0.108 | 500.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.069 | 0.159 | 0.068 | 0.158 | 500.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.060 | 0.113 | 0.059 | 0.111 | 500.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.108 | 0.054 | 0.107 | 250.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.081 | 0.149 | 0.080 | 0.148 | 500.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.083 | 0.094 | 0.082 | 0.093 | 1000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.118 | 0.158 | 0.117 | 0.157 | 1000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.097 | 0.116 | 0.096 | 0.113 | 1000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.086 | 0.143 | 0.085 | 0.142 | 500.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.367 | 0.463 | 0.365 | 0.461 | 2500.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.390 | 0.471 | 0.388 | 0.469 | 5000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.587 | 0.722 | 0.585 | 0.720 | 5000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.463 | 0.533 | 0.461 | 0.531 | 5000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.383 | 0.455 | 0.381 | 0.453 | 2500.0 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 0.714 | 0.845 | 0.711 | 0.843 | 5000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.907 | 0.990 | 0.905 | 0.987 | 9000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.216 | 1.293 | 1.213 | 1.289 | 9000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.019 | 1.136 | 1.016 | 1.133 | 9000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.994 | 0.954 | 1.026 | 0.951 | 1.024 | 7500.0 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 1.264 | 1.526 | 1.261 | 1.523 | 12500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.986 | 1.733 | 1.824 | 1.730 | 1.821 | 16500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.463 | 2.623 | 2.460 | 2.619 | 16500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 2.044 | 2.144 | 2.040 | 2.140 | 16500.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.994 | 1.952 | 2.090 | 1.949 | 2.086 | 17819.7 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 2.081 | 2.387 | 2.078 | 2.385 | 25000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.960 | 2.700 | 2.835 | 2.694 | 2.832 | 29000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 4.179 | 4.270 | 4.176 | 4.267 | 29000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 3.279 | 3.429 | 3.276 | 3.427 | 29000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.994 | 3.011 | 3.168 | 3.008 | 3.164 | 30807.3 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.040 | 0.052 | 0.039 | 0.050 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.038 | 0.044 | 0.037 | 0.044 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.039 | 0.140 | 0.038 | 0.139 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.037 | 0.041 | 0.037 | 0.041 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.049 | 0.041 | 0.048 | 29.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.048 | 0.057 | 0.048 | 0.056 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.046 | 0.052 | 0.046 | 0.051 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.044 | 0.056 | 0.044 | 0.056 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.044 | 0.092 | 0.043 | 0.091 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.097 | 0.048 | 0.096 | 58.0 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.095 | 0.176 | 0.094 | 0.175 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.089 | 0.146 | 0.089 | 0.145 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.105 | 0.156 | 0.105 | 0.155 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.098 | 0.190 | 0.097 | 0.189 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.092 | 0.147 | 0.092 | 0.146 | 246.8 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.182 | 0.209 | 0.182 | 0.209 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.183 | 0.214 | 0.182 | 0.209 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.230 | 0.250 | 0.229 | 0.248 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.200 | 0.259 | 0.199 | 0.258 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.185 | 0.276 | 0.184 | 0.275 | 733.3 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.796 | 0.872 | 0.794 | 0.869 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.813 | 0.861 | 0.811 | 0.859 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.006 | 1.123 | 1.004 | 1.120 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.882 | 0.950 | 0.880 | 0.948 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.802 | 0.902 | 0.800 | 0.900 | 2392.0 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.716 | 1.803 | 1.713 | 1.798 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.912 | 1.995 | 1.909 | 1.992 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.229 | 2.362 | 2.226 | 2.358 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.030 | 2.156 | 2.027 | 2.152 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.992 | 1.959 | 2.077 | 1.956 | 2.073 | 7728.2 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 2.910 | 3.016 | 2.907 | 3.012 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.996 | 3.225 | 3.290 | 3.222 | 3.286 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.643 | 3.753 | 3.641 | 3.749 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.393 | 3.496 | 3.389 | 3.493 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.996 | 3.231 | 3.324 | 3.228 | 3.321 | 11423.4 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 4.487 | 4.738 | 4.483 | 4.734 | 17190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 4.991 | 5.204 | 4.988 | 5.201 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.037 | 6.140 | 6.031 | 6.136 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 5.444 | 5.571 | 5.441 | 5.568 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.994 | 5.311 | 5.460 | 5.308 | 5.456 | 22714.0 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.053 | 0.126 | 0.052 | 0.126 | 29.5 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.050 | 0.105 | 0.049 | 0.104 | 29.5 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.049 | 0.137 | 0.049 | 0.136 | 29.5 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.049 | 0.098 | 0.048 | 0.097 | 29.5 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.053 | 0.102 | 0.052 | 0.101 | 29.5 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.070 | 0.095 | 0.069 | 0.094 | 57.9 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.065 | 0.073 | 0.064 | 0.072 | 62.3 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.064 | 0.085 | 0.063 | 0.085 | 62.3 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.064 | 0.118 | 0.064 | 0.117 | 62.3 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.068 | 0.121 | 0.068 | 0.121 | 57.9 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.197 | 0.261 | 0.197 | 0.260 | 286.5 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.197 | 0.265 | 0.196 | 0.264 | 572.9 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.226 | 0.358 | 0.225 | 0.356 | 572.9 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.206 | 0.331 | 0.206 | 0.330 | 572.9 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.195 | 0.300 | 0.195 | 0.299 | 286.5 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.356 | 0.419 | 0.356 | 0.418 | 466.9 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.363 | 0.426 | 0.362 | 0.424 | 933.8 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.400 | 0.504 | 0.399 | 0.503 | 933.8 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.373 | 0.467 | 0.373 | 0.466 | 933.8 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.357 | 0.456 | 0.357 | 0.455 | 466.9 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.671 | 1.858 | 1.669 | 1.855 | 2682.2 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.683 | 1.836 | 1.681 | 1.834 | 5364.4 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.897 | 2.062 | 1.894 | 2.055 | 5364.4 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.744 | 1.889 | 1.742 | 1.887 | 5364.4 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.664 | 1.798 | 1.661 | 1.795 | 2682.2 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 2.755 | 3.200 | 2.752 | 3.197 | 6902.2 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.025 | 3.309 | 3.021 | 3.305 | 10902.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.457 | 3.680 | 3.454 | 3.677 | 10902.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 3.263 | 3.509 | 3.259 | 3.504 | 10902.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.992 | 3.076 | 3.316 | 3.073 | 3.312 | 10349.9 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 5.572 | 6.122 | 5.568 | 6.118 | 28729.4 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.962 | 6.171 | 6.530 | 6.168 | 6.526 | 32729.4 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 7.932 | 8.414 | 7.928 | 8.411 | 32729.4 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 6.857 | 7.245 | 6.853 | 7.242 | 32729.4 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 6.501 | 6.789 | 6.498 | 6.786 | 34176.2 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 7.189 | 8.289 | 7.186 | 8.284 | 47751.4 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.930 | 7.916 | 8.309 | 7.912 | 8.305 | 51751.4 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 10.838 | 11.379 | 10.834 | 11.375 | 51751.4 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 8.946 | 9.352 | 8.943 | 9.344 | 51751.4 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.994 | 8.221 | 8.670 | 8.217 | 8.666 | 51865.6 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.041 | 0.121 | 0.040 | 0.119 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.039 | 0.096 | 0.038 | 0.095 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.039 | 0.084 | 0.038 | 0.083 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.039 | 0.084 | 0.038 | 0.083 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.044 | 0.092 | 0.043 | 0.091 | 29.0 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.047 | 0.061 | 0.046 | 0.059 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.045 | 0.052 | 0.044 | 0.051 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.043 | 0.058 | 0.043 | 0.057 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.044 | 0.148 | 0.043 | 0.147 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.106 | 0.048 | 0.105 | 58.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.098 | 0.195 | 0.097 | 0.194 | 245.5 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.098 | 0.192 | 0.098 | 0.191 | 491.0 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.113 | 0.187 | 0.112 | 0.186 | 491.0 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.105 | 0.168 | 0.104 | 0.168 | 491.0 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.100 | 0.195 | 0.099 | 0.194 | 245.5 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.177 | 0.224 | 0.176 | 0.223 | 549.9 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.169 | 0.220 | 0.168 | 0.219 | 1099.8 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 0.204 | 0.371 | 0.204 | 0.370 | 1099.8 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.182 | 0.251 | 0.181 | 0.250 | 1099.8 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.170 | 0.246 | 0.169 | 0.245 | 549.9 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.913 | 1.105 | 0.912 | 1.102 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.931 | 1.080 | 0.929 | 1.077 | 5220.6 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 1.120 | 1.385 | 1.118 | 1.383 | 5220.6 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.993 | 1.135 | 0.992 | 1.133 | 5220.6 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.926 | 1.108 | 0.925 | 1.106 | 2610.3 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 1.771 | 1.977 | 1.769 | 1.974 | 4130.9 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.905 | 1.994 | 1.901 | 1.991 | 8112.6 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 2.173 | 2.344 | 2.170 | 2.341 | 8112.6 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.986 | 2.106 | 1.983 | 2.103 | 8112.6 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.996 | 1.979 | 2.108 | 1.976 | 2.105 | 5634.9 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 2.721 | 2.956 | 2.718 | 2.952 | 7899.3 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 3.035 | 3.171 | 3.032 | 3.167 | 11899.3 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.489 | 3.706 | 3.484 | 3.703 | 11899.3 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.228 | 3.410 | 3.225 | 3.407 | 11899.3 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.998 | 3.078 | 3.422 | 3.075 | 3.418 | 11870.0 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 4.309 | 4.822 | 4.305 | 4.795 | 19111.1 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.976 | 4.895 | 5.142 | 4.889 | 5.138 | 23111.1 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.018 | 6.637 | 6.015 | 6.633 | 23111.1 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 5.372 | 5.725 | 5.368 | 5.722 | 23111.1 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.996 | 5.212 | 5.404 | 5.208 | 5.400 | 24791.6 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 58/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 14/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 8/72 cells below 0.98 recall (worst 0.930).
- `UpfrontSQ4ExactSIMD`: ≤ ExactSIMD p50 in 13/72 cells; ≤ UpfrontQuantExactSIMD p50 in 12/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontSQ4FastScan`: ≤ ExactSIMD p50 in 14/72 cells; ≤ UpfrontQuantExactSIMD p50 in 15/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 9/72 cells; ≤ UpfrontQuantExactSIMD p50 in 19/72 cells; 0/72 cells below 0.98 recall (worst 0.990).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4423320 |
| `fp32_vectors` | 20000268 | 18577009 |
| `roaring_predicate_index` | 1963844 | 1309296 |
| `quant_1bit_sidecar` | 800266 | 691814 |
| `quant_sq4_sidecar` | 2501548 | 1927615 |
| `quant_sq4_fastscan_sidecar` | 2502348 | 1930022 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 21964112 | 19886305 | 0.407 | 0.865 | 1.098 | 1.070 |
| `UpfrontQuantExactSIMD` | 22764378 | 20578119 | 0.422 | 0.895 | 1.138 | 1.108 |
| `UpfrontSQ4ExactSIMD` | 24465660 | 21813920 | 0.453 | 0.948 | 1.223 | 1.174 |
| `UpfrontSQ4FastScan` | 24466460 | 21816327 | 0.453 | 0.949 | 1.223 | 1.174 |
| `BudgetQuantHNSW` | 56766128 | 25001439 | 1.051 | 1.087 | 2.838 | 1.346 |

## Real 1M compiled crossover

N=**1000000**, D=**128**, Q=**30**, `hard_intrinsic`, equality predicates. HNSW graph built: **True**. `M=16`, `efConstruction=128`, `efSearch=100`. Build wall/CPU **536.12s / 536.06s**. Unfiltered Recall@10 = **0.6433**.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.


Measured on **N=1000000**, **D=128**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **536.12s**, build CPU **536.06s**. Sidecar build wall/CPU **1.68s / 1.68s**. Unfiltered Recall@10 = **0.6433**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.327`, `alpha_lat=0.188`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 29.125 | 30.287 | 29.121 | 30.244 | 29.215 | 102531.4 | 550233856 | 0.809 |
| `UpfrontQuantExactSIMD` | 0.888 | 0.770 | 25.988 | 26.540 | 25.982 | 26.530 | 25.989 | 106531.4 | 566233856 | 0.833 |
| `UpfrontSQ4ExactSIMD` | 1.000 | 1.000 | 35.344 | 36.681 | 35.338 | 36.673 | 35.432 | 106531.4 | 614234880 | 0.903 |
| `UpfrontSQ4FastScan` | 1.000 | 1.000 | 29.289 | 29.815 | 29.284 | 29.798 | 29.307 | 106531.4 | 614234880 | 0.903 |
| `BudgetQuantHNSW` | 0.955 | 0.907 | 28.305 | 29.074 | 28.299 | 29.062 | 28.276 | 114790.9 | 1246233856 | 1.080 |

Plain HNSW graph **680000000 bytes**, FP32 vectors **512000000 bytes**, 1-bit sidecar **16000000 bytes**, SQ4 sidecar **64001024 bytes**, predicate index **38233856 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 1.687 | 1.837 | 1.685 | 1.834 | 10046.9 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 0.987 | 1.971 | 2.043 | 1.967 | 2.040 | 14046.9 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 3.472 | 3.709 | 3.469 | 3.706 | 14046.9 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 2.108 | 2.170 | 2.105 | 2.167 | 14046.9 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 0.987 | 2.410 | 2.545 | 2.407 | 2.542 | 15922.7 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 15.539 | 15.966 | 15.536 | 15.962 | 50051.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 0.923 | 14.483 | 15.285 | 14.480 | 15.274 | 54051.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 20.417 | 23.131 | 20.414 | 23.117 | 54051.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 16.030 | 16.841 | 16.026 | 16.775 | 54051.5 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.963 | 16.332 | 17.150 | 16.329 | 17.147 | 63025.7 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 27.190 | 27.531 | 27.181 | 27.528 | 100046.3 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.870 | 24.066 | 25.042 | 24.062 | 25.038 | 104046.3 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 34.022 | 35.902 | 34.014 | 35.888 | 104046.3 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 27.692 | 28.143 | 27.688 | 28.139 | 104046.3 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.963 | 27.923 | 29.118 | 27.919 | 29.106 | 119941.0 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 51.402 | 53.154 | 51.397 | 53.043 | 250057.3 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.770 | 39.978 | 40.683 | 39.954 | 40.634 | 254057.3 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 60.034 | 60.697 | 60.025 | 60.693 | 254057.3 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 47.960 | 48.609 | 47.952 | 48.592 | 254057.3 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.907 | 42.107 | 43.004 | 42.098 | 42.964 | 260259.6 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 5.076 | 5.442 | 5.070 | 5.285 | 10013.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 0.997 | 5.436 | 5.656 | 5.433 | 5.653 | 14013.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 6.476 | 7.287 | 6.473 | 7.284 | 14013.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 5.720 | 5.795 | 5.717 | 5.792 | 14013.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 6.113 | 6.377 | 6.110 | 6.373 | 15882.1 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 27.550 | 28.300 | 27.546 | 28.252 | 50003.0 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 0.910 | 28.359 | 28.749 | 28.356 | 28.745 | 54003.0 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 33.759 | 35.653 | 33.756 | 35.634 | 54003.0 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 29.650 | 30.188 | 29.646 | 30.174 | 54003.0 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.957 | 31.021 | 31.683 | 31.017 | 31.670 | 62979.4 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 43.056 | 46.135 | 43.053 | 46.131 | 100026.0 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 0.853 | 41.785 | 42.403 | 41.778 | 42.400 | 104026.0 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 52.620 | 53.984 | 52.616 | 53.978 | 104026.0 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 44.243 | 44.944 | 44.232 | 44.939 | 104026.0 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.933 | 45.376 | 46.346 | 45.362 | 46.333 | 119760.7 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 61.502 | 63.931 | 61.497 | 63.919 | 250007.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.793 | 51.829 | 52.456 | 51.825 | 52.453 | 254007.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4ExactSIMD` | 1.000 | 71.949 | 73.086 | 71.936 | 73.082 | 254007.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 60.905 | 61.831 | 60.901 | 61.804 | 254007.0 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.933 | 55.158 | 56.370 | 55.148 | 56.364 | 260556.4 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 8/8 cells; ≤ UpfrontQuantExactSIMD p50 in 3/8 cells; 0/8 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 5/8 cells; ≤ UpfrontQuantExactSIMD p50 in 8/8 cells; 6/8 cells below 0.98 recall (worst 0.770).
- `UpfrontSQ4ExactSIMD`: ≤ ExactSIMD p50 in 0/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 0/8 cells below 0.98 recall (worst 1.000).
- `UpfrontSQ4FastScan`: ≤ ExactSIMD p50 in 2/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 0/8 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 2/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 6/8 cells below 0.98 recall (worst 0.907).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 680001750 | 105530046 |
| `fp32_vectors` | 512000268 | 475400893 |
| `roaring_predicate_index` | 38798568 | 26555749 |
| `quant_1bit_sidecar` | 16000266 | 16005130 |
| `quant_sq4_sidecar` | 64001772 | 46510095 |
| `quant_sq4_fastscan_sidecar` | 64001772 | 46529283 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 550798836 | 501956642 | 0.462 | 0.864 | 1.076 | 1.056 |
| `UpfrontQuantExactSIMD` | 566799102 | 517961772 | 0.476 | 0.892 | 1.107 | 1.090 |
| `UpfrontSQ4ExactSIMD` | 614800608 | 548466737 | 0.516 | 0.944 | 1.201 | 1.154 |
| `UpfrontSQ4FastScan` | 614800608 | 548485925 | 0.516 | 0.944 | 1.201 | 1.154 |
| `BudgetQuantHNSW` | 1246800852 | 623491818 | 1.046 | 1.073 | 2.435 | 1.312 |

## FastScan vs compiled scans and BudgetQuantHNSW

UpfrontSQ4FastScan beat ExactSIMD p50 in **40/224** cells, beat UpfrontQuantExactSIMD in **26/224** cells, and beat scalar UpfrontSQ4ExactSIMD in **208/224** cells.

Above the exact-scan floor, BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in **4/89** cells and beat UpfrontSQ4FastScan p50 in **82/89** cells.

At 1M, UpfrontSQ4FastScan beat ExactSIMD p50 in **2/8** cells, beat UpfrontQuantExactSIMD in **0/8** cells, and BudgetQuantHNSW beat UpfrontSQ4FastScan in **2/8** cells.

## Honest verdict

- hard_intrinsic N=50000: ExactSIMD Recall@10=1.000 (min 1.000) p50=1.434 ms p99=1.811 ms CPU p50=1.432 ms; UpfrontQuantExactSIMD Recall@10=0.998 (min 0.982) p50=1.472 ms p99=1.789 ms CPU p50=1.469 ms; UpfrontSQ4ExactSIMD Recall@10=1.000 (min 1.000) p50=3.126 ms p99=3.838 ms CPU p50=3.124 ms; UpfrontSQ4FastScan Recall@10=1.000 (min 1.000) p50=2.173 ms p99=2.598 ms CPU p50=2.171 ms; BudgetQuantHNSW Recall@10=1.000 (min 0.996) p50=1.659 ms p99=2.023 ms CPU p50=1.657 ms.
- N=50000 UpfrontQuantExactSIMD: 0/72 cells below 0.98 recall (worst 0.982); ≤ ExactSIMD p50 in 27/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 59/72 cells.
- N=50000 UpfrontSQ4ExactSIMD: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 16/72 cells; ≤ UpfrontQuantExactSIMD p50 in 13/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 72/72 cells.
- N=50000 UpfrontSQ4FastScan: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 17/72 cells; ≤ UpfrontQuantExactSIMD p50 in 17/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 62/72 cells.
- N=50000 BudgetQuantHNSW: 0/72 cells below 0.98 recall (worst 0.996); ≤ ExactSIMD p50 in 20/72 cells; ≤ UpfrontQuantExactSIMD p50 in 27/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 56/72 cells.
- N=50000 Pareto: fastest p50=ExactSIMD; best min-recall=ExactSIMD; fastest p50 with min cell >=0.98=ExactSIMD.
- hard_intrinsic N=100000: ExactSIMD Recall@10=1.000 (min 1.000) p50=4.153 ms p99=5.006 ms CPU p50=4.150 ms; UpfrontQuantExactSIMD Recall@10=0.998 (min 0.980) p50=3.437 ms p99=4.139 ms CPU p50=3.434 ms; UpfrontSQ4ExactSIMD Recall@10=1.000 (min 1.000) p50=6.845 ms p99=8.246 ms CPU p50=6.841 ms; UpfrontSQ4FastScan Recall@10=1.000 (min 1.000) p50=4.789 ms p99=5.482 ms CPU p50=4.786 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990) p50=3.803 ms p99=4.330 ms CPU p50=3.800 ms.
- N=100000 UpfrontQuantExactSIMD: 0/72 cells below 0.98 recall (worst 0.980); ≤ ExactSIMD p50 in 37/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 63/72 cells.
- N=100000 UpfrontSQ4ExactSIMD: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 10/72 cells; ≤ UpfrontQuantExactSIMD p50 in 9/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 72/72 cells.
- N=100000 UpfrontSQ4FastScan: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 12/72 cells; ≤ UpfrontQuantExactSIMD p50 in 9/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 67/72 cells.
- N=100000 BudgetQuantHNSW: 0/72 cells below 0.98 recall (worst 0.990); ≤ ExactSIMD p50 in 35/72 cells; ≤ UpfrontQuantExactSIMD p50 in 29/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 63/72 cells.
- N=100000 Pareto: fastest p50=UpfrontQuantExactSIMD; best min-recall=ExactSIMD; fastest p50 with min cell >=0.98=UpfrontQuantExactSIMD.
- hard_intrinsic N=200000: ExactSIMD Recall@10=1.000 (min 1.000) p50=7.532 ms p99=8.725 ms CPU p50=7.523 ms; UpfrontQuantExactSIMD Recall@10=0.995 (min 0.967) p50=5.336 ms p99=5.851 ms CPU p50=5.333 ms; UpfrontSQ4ExactSIMD Recall@10=1.000 (min 1.000) p50=11.527 ms p99=12.866 ms CPU p50=11.523 ms; UpfrontSQ4FastScan Recall@10=1.000 (min 1.000) p50=7.842 ms p99=8.297 ms CPU p50=7.839 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990) p50=5.902 ms p99=6.422 ms CPU p50=5.899 ms.
- N=200000 UpfrontQuantExactSIMD: 3/72 cells below 0.98 recall (worst 0.967); ≤ ExactSIMD p50 in 46/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 72/72 cells.
- N=200000 UpfrontSQ4ExactSIMD: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 0/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 72/72 cells.
- N=200000 UpfrontSQ4FastScan: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 9/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 71/72 cells.
- N=200000 BudgetQuantHNSW: 0/72 cells below 0.98 recall (worst 0.990); ≤ ExactSIMD p50 in 31/72 cells; ≤ UpfrontQuantExactSIMD p50 in 25/72 cells; ≤ UpfrontSQ4ExactSIMD p50 in 72/72 cells.
- N=200000 Pareto: fastest p50=UpfrontQuantExactSIMD; best min-recall=ExactSIMD; fastest p50 with min cell >=0.98=BudgetQuantHNSW.
- glove-100-angular: ExactSIMD Recall@10=1.000 (min 1.000, 0/72 <0.98) p50=1.070 ms; UpfrontQuantExactSIMD Recall@10=0.994 (min 0.930, 8/72 <0.98) p50=1.226 ms; UpfrontSQ4ExactSIMD Recall@10=1.000 (min 1.000, 0/72 <0.98) p50=1.592 ms; UpfrontSQ4FastScan Recall@10=1.000 (min 1.000, 0/72 <0.98) p50=1.370 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990, 0/72 <0.98) p50=1.298 ms.
- GloVe Pareto: fastest p50=ExactSIMD; fastest p50 with min cell >=0.98=ExactSIMD.
- 1M compiled crossover N=1000000 D=128 M=16 efC=128 efS=100 build wall/CPU=536.12/536.06s RAM graph=680000000 FP32=512000000.
- 1M cells: uncorrelated/s=0.01 ExactSIMD R=1.000 p50=1.687 CPU=1.685 UpfrontQuantExactSIMD R=0.987 p50=1.971 CPU=1.967 UpfrontSQ4ExactSIMD R=1.000 p50=3.472 CPU=3.469 UpfrontSQ4FastScan R=1.000 p50=2.108 CPU=2.105 BudgetQuantHNSW R=0.987 p50=2.410 CPU=2.407 | uncorrelated/s=0.05 ExactSIMD R=1.000 p50=15.539 CPU=15.536 UpfrontQuantExactSIMD R=0.923 p50=14.483 CPU=14.480 UpfrontSQ4ExactSIMD R=1.000 p50=20.417 CPU=20.414 UpfrontSQ4FastScan R=1.000 p50=16.030 CPU=16.026 BudgetQuantHNSW R=0.963 p50=16.332 CPU=16.329 | uncorrelated/s=0.10 ExactSIMD R=1.000 p50=27.190 CPU=27.181 UpfrontQuantExactSIMD R=0.870 p50=24.066 CPU=24.062 UpfrontSQ4ExactSIMD R=1.000 p50=34.022 CPU=34.014 UpfrontSQ4FastScan R=1.000 p50=27.692 CPU=27.688 BudgetQuantHNSW R=0.963 p50=27.923 CPU=27.919 | uncorrelated/s=0.25 ExactSIMD R=1.000 p50=51.402 CPU=51.397 UpfrontQuantExactSIMD R=0.770 p50=39.978 CPU=39.954 UpfrontSQ4ExactSIMD R=1.000 p50=60.034 CPU=60.025 UpfrontSQ4FastScan R=1.000 p50=47.960 CPU=47.952 BudgetQuantHNSW R=0.907 p50=42.107 CPU=42.098 | adversarial/s=0.01 ExactSIMD R=1.000 p50=5.076 CPU=5.070 UpfrontQuantExactSIMD R=0.997 p50=5.436 CPU=5.433 UpfrontSQ4ExactSIMD R=1.000 p50=6.476 CPU=6.473 UpfrontSQ4FastScan R=1.000 p50=5.720 CPU=5.717 BudgetQuantHNSW R=1.000 p50=6.113 CPU=6.110 | adversarial/s=0.05 ExactSIMD R=1.000 p50=27.550 CPU=27.546 UpfrontQuantExactSIMD R=0.910 p50=28.359 CPU=28.356 UpfrontSQ4ExactSIMD R=1.000 p50=33.759 CPU=33.756 UpfrontSQ4FastScan R=1.000 p50=29.650 CPU=29.646 BudgetQuantHNSW R=0.957 p50=31.021 CPU=31.017 | adversarial/s=0.10 ExactSIMD R=1.000 p50=43.056 CPU=43.053 UpfrontQuantExactSIMD R=0.853 p50=41.785 CPU=41.778 UpfrontSQ4ExactSIMD R=1.000 p50=52.620 CPU=52.616 UpfrontSQ4FastScan R=1.000 p50=44.243 CPU=44.232 BudgetQuantHNSW R=0.933 p50=45.376 CPU=45.362 | adversarial/s=0.25 ExactSIMD R=1.000 p50=61.502 CPU=61.497 UpfrontQuantExactSIMD R=0.793 p50=51.829 CPU=51.825 UpfrontSQ4ExactSIMD R=1.000 p50=71.949 CPU=71.936 UpfrontSQ4FastScan R=1.000 p50=60.905 CPU=60.901 BudgetQuantHNSW R=0.933 p50=55.158 CPU=55.148.
- 1M BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in 0/8 cells; beat UpfrontSQ4ExactSIMD p50 in 8/8 cells; beat UpfrontSQ4FastScan p50 in 2/8 cells.
- 1M UpfrontSQ4FastScan beat ExactSIMD p50 in 2/8 cells; beat UpfrontQuantExactSIMD in 0/8 cells; beat scalar UpfrontSQ4ExactSIMD in 8/8 cells.
- Above-floor compiled crossover: BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in 4/89 cells; beat UpfrontSQ4FastScan in 82/89 cells. UpfrontSQ4FastScan beat ExactSIMD p50 above the floor in 14/89 cells.
