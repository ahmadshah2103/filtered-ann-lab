# Filtered ANN Lab — v6 Benchmark Report

v6 Occam suite: **N=50000**, **Q=50**, methods `ExactSIMD, BitsetHNSW, RACORN1, BudgetQuantHNSW, AtlasBudgetQuantHNSW`. Wall time **581.41s**.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

Real embedding dataset `glove-100-angular` from `https://ann-benchmarks.com/glove-100-angular.hdf5` SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`, file **485413888 bytes**, source train **1183514** × **100d**.

## Dataset `hard_intrinsic`

Measured on **N=50000**, **D=384**, **Q=50** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build wall **85.84s**, build CPU **85.83s**. Unfiltered Recall@10 = **0.9680**. Exact-scan floor **8500**. Hardware calibration `r_hw=0.349`, `alpha_lat=0.500`. Atlas `K=514`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 4.260 | 5.735 | 4.255 | 5.779 | 4.423 | 5993.9 | 76800000 | 2.259 |
| `BitsetHNSW` | 0.937 | 29.321 | 33.886 | 29.312 | 33.851 | 29.447 | 26887.8 | 110800000 | 3.259 |
| `RACORN1` | 0.934 | 10.480 | 12.336 | 10.477 | 12.328 | 10.580 | 26843.2 | 110800000 | 3.259 |
| `BudgetQuantHNSW` | 1.000 | 2.471 | 2.946 | 2.468 | 2.941 | 2.492 | 7934.7 | 115215360 | 1.130 |
| `AtlasBudgetQuantHNSW` | 1.000 | 2.423 | 2.821 | 2.421 | 2.817 | 2.449 | 7934.7 | 116123368 | 1.157 |

Plain HNSW graph **34000000 bytes**, FP32 vectors **76800000 bytes**, 1-bit sidecar **2400000 bytes**, Anchor Atlas **908008 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.038 | 0.028 | 1.966 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BitsetHNSW` | 0.992 | 73.158 | 80.423 | 73.137 | 80.327 | 48620.4 |
| `equality` | `uncorrelated` | 0.05% | `RACORN1` | 0.964 | 17.629 | 18.775 | 17.627 | 18.771 | 48115.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.038 | 0.057 | 0.038 | 0.056 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.037 | 0.049 | 0.037 | 0.048 | 29.7 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.037 | 0.052 | 0.036 | 0.052 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `BitsetHNSW` | 0.978 | 70.084 | 82.555 | 70.078 | 82.550 | 48620.4 |
| `equality` | `uncorrelated` | 0.10% | `RACORN1` | 0.968 | 17.960 | 23.844 | 17.957 | 23.839 | 48108.5 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.063 | 0.047 | 0.063 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.046 | 0.051 | 0.045 | 0.051 | 55.6 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.131 | 0.150 | 0.131 | 0.149 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.914 | 37.374 | 44.141 | 37.366 | 44.137 | 41658.9 |
| `equality` | `uncorrelated` | 0.50% | `RACORN1` | 0.934 | 13.882 | 14.672 | 13.879 | 14.669 | 41947.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.161 | 0.193 | 0.160 | 0.191 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.151 | 0.167 | 0.150 | 0.166 | 255.0 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.287 | 0.327 | 0.285 | 0.323 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.862 | 23.198 | 26.438 | 23.191 | 26.434 | 34549.8 |
| `equality` | `uncorrelated` | 1.00% | `RACORN1` | 0.852 | 11.587 | 15.907 | 11.582 | 15.888 | 34443.6 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.335 | 0.436 | 0.333 | 0.432 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.336 | 0.503 | 0.333 | 0.500 | 505.5 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.589 | 1.981 | 1.586 | 1.977 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.886 | 9.803 | 11.543 | 9.794 | 11.540 | 19458.7 |
| `equality` | `uncorrelated` | 5.00% | `RACORN1` | 0.886 | 6.454 | 7.918 | 6.451 | 7.913 | 19618.7 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.552 | 1.587 | 1.549 | 1.584 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.551 | 1.648 | 1.548 | 1.645 | 2504.8 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.957 | 4.276 | 2.954 | 4.271 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.942 | 6.290 | 7.160 | 6.287 | 7.157 | 12875.3 |
| `equality` | `uncorrelated` | 10.00% | `RACORN1` | 0.942 | 4.888 | 5.372 | 4.881 | 5.368 | 12956.4 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.184 | 2.414 | 2.181 | 2.410 | 7507.0 |
| `equality` | `uncorrelated` | 10.00% | `AtlasBudgetQuantHNSW` | 1.000 | 2.146 | 2.274 | 2.143 | 2.270 | 7507.0 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 8.566 | 9.872 | 8.564 | 9.869 | 12504.6 |
| `equality` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.962 | 4.166 | 4.637 | 4.163 | 4.634 | 6459.6 |
| `equality` | `uncorrelated` | 25.00% | `RACORN1` | 0.962 | 3.782 | 4.103 | 3.780 | 4.100 | 6503.4 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.179 | 7.655 | 7.176 | 7.652 | 21106.3 |
| `equality` | `uncorrelated` | 25.00% | `AtlasBudgetQuantHNSW` | 1.000 | 7.269 | 7.654 | 7.266 | 7.651 | 21106.3 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 16.530 | 20.818 | 16.527 | 20.805 | 25004.5 |
| `equality` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.976 | 4.247 | 4.536 | 4.244 | 4.533 | 3350.9 |
| `equality` | `uncorrelated` | 50.00% | `RACORN1` | 0.976 | 4.044 | 4.650 | 4.041 | 4.646 | 3361.2 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 6.755 | 8.822 | 6.752 | 8.817 | 30722.4 |
| `equality` | `uncorrelated` | 50.00% | `AtlasBudgetQuantHNSW` | 1.000 | 6.989 | 8.201 | 6.986 | 8.198 | 30722.4 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.042 | 0.023 | 1.909 | 20.7 |
| `equality` | `positive` | 0.05% | `BitsetHNSW` | 0.984 | 73.589 | 78.270 | 73.581 | 78.254 | 48620.4 |
| `equality` | `positive` | 0.05% | `RACORN1` | 0.950 | 17.935 | 19.972 | 17.933 | 19.957 | 48095.2 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.036 | 0.061 | 0.035 | 0.061 | 20.7 |
| `equality` | `positive` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.035 | 0.050 | 0.035 | 0.050 | 20.7 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.033 | 0.052 | 0.033 | 0.051 | 49.4 |
| `equality` | `positive` | 0.10% | `BitsetHNSW` | 0.970 | 72.248 | 79.884 | 72.240 | 79.880 | 48620.4 |
| `equality` | `positive` | 0.10% | `RACORN1` | 0.972 | 17.526 | 18.609 | 17.523 | 18.606 | 48093.2 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.046 | 0.063 | 0.045 | 0.062 | 49.4 |
| `equality` | `positive` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.045 | 0.058 | 0.045 | 0.057 | 49.4 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.133 | 0.193 | 0.132 | 0.192 | 257.9 |
| `equality` | `positive` | 0.50% | `BitsetHNSW` | 0.912 | 33.098 | 38.306 | 33.090 | 38.303 | 40741.1 |
| `equality` | `positive` | 0.50% | `RACORN1` | 0.910 | 13.658 | 14.809 | 13.655 | 14.790 | 41136.6 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.161 | 0.199 | 0.160 | 0.198 | 257.9 |
| `equality` | `positive` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.152 | 0.175 | 0.151 | 0.173 | 257.9 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.288 | 0.312 | 0.286 | 0.310 | 508.5 |
| `equality` | `positive` | 1.00% | `BitsetHNSW` | 0.866 | 20.405 | 23.487 | 20.398 | 23.484 | 32840.7 |
| `equality` | `positive` | 1.00% | `RACORN1` | 0.864 | 10.263 | 11.097 | 10.261 | 11.094 | 32778.4 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.325 | 0.371 | 0.323 | 0.368 | 508.5 |
| `equality` | `positive` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.314 | 0.384 | 0.312 | 0.382 | 508.5 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.463 | 1.631 | 1.457 | 1.628 | 2509.2 |
| `equality` | `positive` | 5.00% | `BitsetHNSW` | 0.880 | 12.186 | 14.291 | 12.183 | 14.287 | 18198.0 |
| `equality` | `positive` | 5.00% | `RACORN1` | 0.880 | 7.237 | 9.952 | 7.234 | 9.943 | 18352.5 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.448 | 1.529 | 1.446 | 1.526 | 2509.2 |
| `equality` | `positive` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.441 | 1.491 | 1.438 | 1.488 | 2509.2 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 2.868 | 3.054 | 2.865 | 3.050 | 5010.4 |
| `equality` | `positive` | 10.00% | `BitsetHNSW` | 0.930 | 6.983 | 9.096 | 6.976 | 9.092 | 11907.2 |
| `equality` | `positive` | 10.00% | `RACORN1` | 0.930 | 5.802 | 6.634 | 5.799 | 6.630 | 12003.7 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.173 | 2.341 | 2.170 | 2.338 | 7515.4 |
| `equality` | `positive` | 10.00% | `AtlasBudgetQuantHNSW` | 0.998 | 2.196 | 2.757 | 2.193 | 2.753 | 7515.4 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 9.461 | 11.391 | 9.458 | 11.387 | 12509.5 |
| `equality` | `positive` | 25.00% | `BitsetHNSW` | 0.948 | 5.224 | 7.178 | 5.221 | 7.175 | 5843.0 |
| `equality` | `positive` | 25.00% | `RACORN1` | 0.948 | 5.247 | 6.216 | 5.244 | 6.212 | 5894.7 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.726 | 10.250 | 7.723 | 10.246 | 20792.8 |
| `equality` | `positive` | 25.00% | `AtlasBudgetQuantHNSW` | 1.000 | 7.609 | 8.473 | 7.606 | 8.458 | 20792.8 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 16.709 | 20.924 | 16.706 | 20.919 | 25011.5 |
| `equality` | `positive` | 50.00% | `BitsetHNSW` | 0.972 | 3.986 | 4.547 | 3.983 | 4.542 | 3154.1 |
| `equality` | `positive` | 50.00% | `RACORN1` | 0.972 | 3.702 | 4.100 | 3.699 | 4.097 | 3189.1 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 6.461 | 7.006 | 6.458 | 7.003 | 30610.2 |
| `equality` | `positive` | 50.00% | `AtlasBudgetQuantHNSW` | 1.000 | 6.431 | 8.198 | 6.429 | 8.189 | 30610.2 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.026 | 0.047 | 0.025 | 0.047 | 22.0 |
| `equality` | `adversarial` | 0.05% | `BitsetHNSW` | 0.980 | 70.338 | 78.303 | 70.328 | 78.298 | 48620.4 |
| `equality` | `adversarial` | 0.05% | `RACORN1` | 0.970 | 17.042 | 17.489 | 17.040 | 17.483 | 48103.4 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.041 | 0.053 | 0.040 | 0.052 | 22.0 |
| `equality` | `adversarial` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.038 | 0.056 | 0.038 | 0.056 | 22.0 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.053 | 0.064 | 0.052 | 0.062 | 49.7 |
| `equality` | `adversarial` | 0.10% | `BitsetHNSW` | 0.974 | 67.509 | 71.020 | 67.500 | 71.013 | 48620.4 |
| `equality` | `adversarial` | 0.10% | `RACORN1` | 0.970 | 16.844 | 17.513 | 16.833 | 17.509 | 48109.0 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.064 | 0.088 | 0.064 | 0.087 | 49.7 |
| `equality` | `adversarial` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.064 | 0.076 | 0.064 | 0.075 | 49.7 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.253 | 0.283 | 0.252 | 0.281 | 250.0 |
| `equality` | `adversarial` | 0.50% | `BitsetHNSW` | 0.922 | 34.530 | 39.622 | 34.528 | 39.608 | 42086.6 |
| `equality` | `adversarial` | 0.50% | `RACORN1` | 0.922 | 13.617 | 14.289 | 13.615 | 14.287 | 42308.9 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.285 | 0.313 | 0.284 | 0.312 | 250.0 |
| `equality` | `adversarial` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.287 | 0.310 | 0.286 | 0.308 | 250.0 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.548 | 0.578 | 0.546 | 0.575 | 500.5 |
| `equality` | `adversarial` | 1.00% | `BitsetHNSW` | 0.898 | 22.705 | 26.762 | 22.702 | 26.759 | 34787.5 |
| `equality` | `adversarial` | 1.00% | `RACORN1` | 0.878 | 10.953 | 11.863 | 10.950 | 11.860 | 34801.1 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.575 | 0.612 | 0.573 | 0.610 | 500.5 |
| `equality` | `adversarial` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.573 | 0.601 | 0.571 | 0.595 | 500.5 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.297 | 2.357 | 2.295 | 2.354 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `BitsetHNSW` | 0.892 | 10.726 | 13.690 | 10.723 | 13.687 | 19792.0 |
| `equality` | `adversarial` | 5.00% | `RACORN1` | 0.894 | 7.139 | 7.984 | 7.135 | 7.970 | 19919.8 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 2.365 | 2.437 | 2.362 | 2.434 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 2.369 | 2.896 | 2.364 | 2.893 | 2502.1 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 4.194 | 4.368 | 4.187 | 4.359 | 5004.4 |
| `equality` | `adversarial` | 10.00% | `BitsetHNSW` | 0.934 | 7.604 | 8.800 | 7.601 | 8.797 | 12893.6 |
| `equality` | `adversarial` | 10.00% | `RACORN1` | 0.934 | 6.096 | 6.717 | 6.093 | 6.714 | 13003.2 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 3.319 | 3.421 | 3.316 | 3.417 | 7506.4 |
| `equality` | `adversarial` | 10.00% | `AtlasBudgetQuantHNSW` | 1.000 | 3.321 | 3.440 | 3.318 | 3.437 | 7506.4 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 9.630 | 11.760 | 9.628 | 11.756 | 12510.1 |
| `equality` | `adversarial` | 25.00% | `BitsetHNSW` | 0.974 | 5.352 | 6.150 | 5.349 | 6.140 | 6370.0 |
| `equality` | `adversarial` | 25.00% | `RACORN1` | 0.974 | 4.778 | 5.209 | 4.775 | 5.206 | 6425.2 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 8.211 | 8.632 | 8.208 | 8.628 | 21042.0 |
| `equality` | `adversarial` | 25.00% | `AtlasBudgetQuantHNSW` | 1.000 | 8.213 | 8.466 | 8.210 | 8.463 | 21042.0 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 15.877 | 18.701 | 15.863 | 18.697 | 25016.3 |
| `equality` | `adversarial` | 50.00% | `BitsetHNSW` | 0.972 | 4.751 | 4.992 | 4.747 | 4.989 | 3314.6 |
| `equality` | `adversarial` | 50.00% | `RACORN1` | 0.972 | 4.339 | 4.628 | 4.337 | 4.626 | 3348.5 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 6.929 | 7.369 | 6.920 | 7.366 | 30739.5 |
| `equality` | `adversarial` | 50.00% | `AtlasBudgetQuantHNSW` | 1.000 | 6.861 | 7.337 | 6.854 | 7.307 | 30739.5 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.041 | 0.027 | 0.040 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BitsetHNSW` | 0.984 | 66.350 | 70.178 | 66.348 | 70.171 | 48620.4 |
| `range` | `uncorrelated` | 0.05% | `RACORN1` | 0.986 | 17.115 | 18.787 | 17.113 | 18.784 | 48114.7 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.039 | 0.054 | 0.038 | 0.053 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.039 | 0.045 | 0.038 | 0.045 | 25.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.035 | 0.044 | 0.034 | 0.042 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BitsetHNSW` | 0.994 | 67.760 | 72.739 | 67.757 | 72.736 | 48620.4 |
| `range` | `uncorrelated` | 0.10% | `RACORN1` | 0.996 | 17.177 | 17.615 | 17.175 | 17.613 | 48108.7 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.046 | 0.068 | 0.046 | 0.067 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.045 | 0.054 | 0.044 | 0.053 | 50.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.118 | 0.140 | 0.117 | 0.139 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.940 | 33.702 | 38.344 | 33.699 | 38.335 | 41699.1 |
| `range` | `uncorrelated` | 0.50% | `RACORN1` | 0.930 | 13.653 | 15.764 | 13.651 | 15.761 | 42054.1 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.139 | 0.173 | 0.138 | 0.171 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.139 | 0.155 | 0.138 | 0.153 | 250.0 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.240 | 0.304 | 0.238 | 0.301 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.886 | 21.340 | 24.666 | 21.337 | 24.663 | 34131.3 |
| `range` | `uncorrelated` | 1.00% | `RACORN1` | 0.866 | 10.339 | 11.212 | 10.336 | 11.203 | 34237.6 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.267 | 0.312 | 0.265 | 0.309 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.268 | 0.297 | 0.266 | 0.294 | 500.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.305 | 1.344 | 1.302 | 1.336 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.892 | 9.103 | 11.130 | 9.100 | 11.127 | 19287.4 |
| `range` | `uncorrelated` | 5.00% | `RACORN1` | 0.892 | 5.796 | 6.563 | 5.793 | 6.560 | 19445.4 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.342 | 1.375 | 1.339 | 1.372 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.338 | 1.371 | 1.335 | 1.368 | 2500.0 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.506 | 2.575 | 2.504 | 2.556 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.932 | 5.751 | 6.793 | 5.748 | 6.789 | 12892.0 |
| `range` | `uncorrelated` | 10.00% | `RACORN1` | 0.932 | 4.346 | 4.769 | 4.343 | 4.765 | 12986.2 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.996 | 1.711 | 2.850 | 1.708 | 2.847 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `AtlasBudgetQuantHNSW` | 0.996 | 1.701 | 1.844 | 1.698 | 1.841 | 7500.0 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 7.814 | 9.080 | 7.812 | 9.076 | 12500.0 |
| `range` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.960 | 3.393 | 4.003 | 3.390 | 4.000 | 6454.6 |
| `range` | `uncorrelated` | 25.00% | `RACORN1` | 0.960 | 2.819 | 3.229 | 2.816 | 3.226 | 6510.5 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 6.364 | 6.801 | 6.361 | 6.798 | 21121.0 |
| `range` | `uncorrelated` | 25.00% | `AtlasBudgetQuantHNSW` | 1.000 | 6.574 | 7.056 | 6.571 | 7.053 | 21121.0 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 14.727 | 18.892 | 14.724 | 18.888 | 25000.0 |
| `range` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.970 | 3.055 | 3.342 | 3.052 | 3.339 | 3292.0 |
| `range` | `uncorrelated` | 50.00% | `RACORN1` | 0.970 | 2.793 | 3.150 | 2.790 | 3.148 | 3324.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 5.233 | 5.906 | 5.230 | 5.903 | 30682.8 |
| `range` | `uncorrelated` | 50.00% | `AtlasBudgetQuantHNSW` | 1.000 | 5.349 | 6.556 | 5.346 | 6.536 | 30682.8 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.030 | 0.045 | 0.029 | 0.044 | 25.0 |
| `range` | `positive` | 0.05% | `BitsetHNSW` | 0.982 | 73.451 | 80.811 | 73.446 | 80.800 | 48620.4 |
| `range` | `positive` | 0.05% | `RACORN1` | 0.968 | 17.707 | 20.610 | 17.705 | 20.606 | 48109.5 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.060 | 0.042 | 0.059 | 25.0 |
| `range` | `positive` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.041 | 0.052 | 0.040 | 0.051 | 25.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.036 | 0.053 | 0.035 | 0.052 | 50.0 |
| `range` | `positive` | 0.10% | `BitsetHNSW` | 0.976 | 77.172 | 85.666 | 77.164 | 85.661 | 48620.4 |
| `range` | `positive` | 0.10% | `RACORN1` | 0.966 | 18.844 | 26.818 | 18.835 | 26.812 | 48100.2 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.050 | 0.074 | 0.049 | 0.073 | 50.0 |
| `range` | `positive` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.047 | 0.067 | 0.047 | 0.067 | 50.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.132 | 0.154 | 0.131 | 0.152 | 250.0 |
| `range` | `positive` | 0.50% | `BitsetHNSW` | 0.930 | 36.046 | 43.450 | 36.043 | 43.447 | 41541.1 |
| `range` | `positive` | 0.50% | `RACORN1` | 0.928 | 15.147 | 16.120 | 15.143 | 16.116 | 41898.7 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.150 | 0.213 | 0.149 | 0.211 | 250.0 |
| `range` | `positive` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.149 | 0.210 | 0.148 | 0.208 | 250.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.274 | 0.376 | 0.272 | 0.373 | 500.0 |
| `range` | `positive` | 1.00% | `BitsetHNSW` | 0.906 | 23.194 | 28.340 | 23.191 | 28.330 | 34215.4 |
| `range` | `positive` | 1.00% | `RACORN1` | 0.888 | 10.892 | 11.796 | 10.888 | 11.793 | 34428.4 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.279 | 0.329 | 0.277 | 0.326 | 500.0 |
| `range` | `positive` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.275 | 0.340 | 0.273 | 0.338 | 500.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.341 | 1.426 | 1.337 | 1.423 | 2500.0 |
| `range` | `positive` | 5.00% | `BitsetHNSW` | 0.912 | 8.738 | 10.984 | 8.734 | 10.980 | 19103.0 |
| `range` | `positive` | 5.00% | `RACORN1` | 0.912 | 5.790 | 6.803 | 5.786 | 6.799 | 19269.1 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.348 | 1.416 | 1.346 | 1.413 | 2500.0 |
| `range` | `positive` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.354 | 1.386 | 1.351 | 1.384 | 2500.0 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 2.540 | 2.794 | 2.537 | 2.791 | 5000.0 |
| `range` | `positive` | 10.00% | `BitsetHNSW` | 0.942 | 5.365 | 6.643 | 5.362 | 6.640 | 12597.6 |
| `range` | `positive` | 10.00% | `RACORN1` | 0.942 | 4.133 | 4.772 | 4.129 | 4.769 | 12704.2 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.730 | 1.852 | 1.726 | 1.848 | 7500.0 |
| `range` | `positive` | 10.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.723 | 1.815 | 1.720 | 1.812 | 7500.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 8.048 | 8.952 | 8.046 | 8.949 | 12500.0 |
| `range` | `positive` | 25.00% | `BitsetHNSW` | 0.972 | 3.322 | 4.029 | 3.319 | 4.020 | 6085.8 |
| `range` | `positive` | 25.00% | `RACORN1` | 0.972 | 2.890 | 3.508 | 2.886 | 3.500 | 6143.4 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 6.387 | 6.766 | 6.385 | 6.763 | 20823.9 |
| `range` | `positive` | 25.00% | `AtlasBudgetQuantHNSW` | 1.000 | 6.463 | 6.678 | 6.461 | 6.675 | 20823.9 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 14.616 | 17.465 | 14.609 | 17.462 | 25000.0 |
| `range` | `positive` | 50.00% | `BitsetHNSW` | 0.982 | 3.055 | 3.828 | 3.052 | 3.825 | 3198.3 |
| `range` | `positive` | 50.00% | `RACORN1` | 0.982 | 2.915 | 3.479 | 2.912 | 3.477 | 3219.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 5.839 | 6.618 | 5.836 | 6.615 | 30627.6 |
| `range` | `positive` | 50.00% | `AtlasBudgetQuantHNSW` | 1.000 | 5.678 | 6.583 | 5.670 | 6.580 | 30627.6 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.042 | 0.028 | 0.041 | 25.0 |
| `range` | `adversarial` | 0.05% | `BitsetHNSW` | 0.992 | 74.222 | 90.534 | 74.211 | 90.514 | 48620.4 |
| `range` | `adversarial` | 0.05% | `RACORN1` | 0.982 | 17.575 | 21.554 | 17.573 | 21.549 | 48101.5 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.040 | 0.059 | 0.039 | 0.058 | 25.0 |
| `range` | `adversarial` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.039 | 0.051 | 0.039 | 0.050 | 25.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.035 | 0.058 | 0.035 | 0.057 | 50.0 |
| `range` | `adversarial` | 0.10% | `BitsetHNSW` | 0.982 | 74.038 | 88.004 | 73.911 | 86.571 | 48620.4 |
| `range` | `adversarial` | 0.10% | `RACORN1` | 0.980 | 17.753 | 19.237 | 17.750 | 19.233 | 48106.5 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.047 | 0.062 | 0.046 | 0.061 | 50.0 |
| `range` | `adversarial` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.046 | 0.056 | 0.045 | 0.055 | 50.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.119 | 0.144 | 0.118 | 0.143 | 250.0 |
| `range` | `adversarial` | 0.50% | `BitsetHNSW` | 0.918 | 36.356 | 44.389 | 36.354 | 44.383 | 41722.9 |
| `range` | `adversarial` | 0.50% | `RACORN1` | 0.938 | 13.896 | 15.212 | 13.894 | 15.209 | 42062.5 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.142 | 0.172 | 0.141 | 0.170 | 250.0 |
| `range` | `adversarial` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.141 | 0.167 | 0.140 | 0.166 | 250.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.247 | 0.275 | 0.245 | 0.272 | 500.0 |
| `range` | `adversarial` | 1.00% | `BitsetHNSW` | 0.880 | 25.168 | 36.247 | 25.165 | 36.239 | 34600.4 |
| `range` | `adversarial` | 1.00% | `RACORN1` | 0.896 | 13.584 | 16.686 | 13.581 | 16.682 | 34577.2 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.274 | 0.320 | 0.272 | 0.317 | 500.0 |
| `range` | `adversarial` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.274 | 0.301 | 0.272 | 0.299 | 500.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.322 | 1.427 | 1.319 | 1.423 | 2500.0 |
| `range` | `adversarial` | 5.00% | `BitsetHNSW` | 0.862 | 11.021 | 16.073 | 11.017 | 16.069 | 19457.5 |
| `range` | `adversarial` | 5.00% | `RACORN1` | 0.864 | 7.045 | 9.715 | 7.041 | 9.706 | 19613.7 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.379 | 1.564 | 1.376 | 1.560 | 2500.0 |
| `range` | `adversarial` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.389 | 1.623 | 1.386 | 1.618 | 2500.0 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.568 | 2.960 | 2.564 | 2.956 | 5000.0 |
| `range` | `adversarial` | 10.00% | `BitsetHNSW` | 0.872 | 6.637 | 10.645 | 6.634 | 10.641 | 13029.2 |
| `range` | `adversarial` | 10.00% | `RACORN1` | 0.874 | 5.418 | 7.793 | 5.414 | 7.789 | 13130.1 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.751 | 2.064 | 1.747 | 2.061 | 7500.0 |
| `range` | `adversarial` | 10.00% | `AtlasBudgetQuantHNSW` | 0.998 | 2.005 | 2.173 | 2.000 | 2.168 | 7500.0 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 8.025 | 9.783 | 8.019 | 9.769 | 12500.0 |
| `range` | `adversarial` | 25.00% | `BitsetHNSW` | 0.922 | 3.787 | 4.993 | 3.784 | 4.990 | 6638.5 |
| `range` | `adversarial` | 25.00% | `RACORN1` | 0.922 | 3.266 | 3.985 | 3.261 | 3.982 | 6708.1 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 6.524 | 6.896 | 6.522 | 6.893 | 20860.9 |
| `range` | `adversarial` | 25.00% | `AtlasBudgetQuantHNSW` | 1.000 | 6.945 | 8.041 | 6.942 | 8.038 | 20860.9 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 15.316 | 20.618 | 15.308 | 20.606 | 25000.0 |
| `range` | `adversarial` | 50.00% | `BitsetHNSW` | 0.970 | 3.386 | 4.529 | 3.384 | 4.526 | 3515.1 |
| `range` | `adversarial` | 50.00% | `RACORN1` | 0.968 | 2.910 | 3.906 | 2.907 | 3.898 | 3533.6 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 6.117 | 7.294 | 6.114 | 7.291 | 30802.2 |
| `range` | `adversarial` | 50.00% | `AtlasBudgetQuantHNSW` | 1.000 | 5.727 | 6.948 | 5.724 | 6.944 | 30802.2 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.041 | 0.051 | 0.041 | 0.050 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BitsetHNSW` | 0.998 | 75.002 | 80.171 | 74.990 | 80.163 | 48620.4 |
| `compound` | `uncorrelated` | 0.05% | `RACORN1` | 0.992 | 18.177 | 20.446 | 18.174 | 20.434 | 48116.8 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.072 | 0.104 | 0.071 | 0.102 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.057 | 0.086 | 0.056 | 0.085 | 29.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.053 | 0.069 | 0.052 | 0.067 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BitsetHNSW` | 0.996 | 74.653 | 88.130 | 74.538 | 88.125 | 48620.4 |
| `compound` | `uncorrelated` | 0.10% | `RACORN1` | 0.994 | 21.950 | 32.495 | 21.947 | 32.474 | 48111.2 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.069 | 0.084 | 0.068 | 0.083 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.066 | 0.079 | 0.066 | 0.079 | 58.0 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.163 | 0.191 | 0.162 | 0.189 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.940 | 44.553 | 55.684 | 44.549 | 55.668 | 41966.9 |
| `compound` | `uncorrelated` | 0.50% | `RACORN1` | 0.928 | 14.808 | 19.072 | 14.804 | 19.068 | 42310.4 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.189 | 0.224 | 0.188 | 0.222 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.186 | 0.215 | 0.185 | 0.209 | 246.8 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.469 | 0.529 | 0.465 | 0.524 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.886 | 18.604 | 22.864 | 18.600 | 22.860 | 29904.2 |
| `compound` | `uncorrelated` | 1.00% | `RACORN1` | 0.852 | 9.556 | 10.637 | 9.552 | 10.634 | 29831.7 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.507 | 0.563 | 0.504 | 0.560 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.503 | 0.544 | 0.501 | 0.541 | 733.3 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.741 | 1.829 | 1.738 | 1.825 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.868 | 10.512 | 13.393 | 10.509 | 13.385 | 19819.7 |
| `compound` | `uncorrelated` | 5.00% | `RACORN1` | 0.872 | 6.908 | 7.587 | 6.905 | 7.583 | 20001.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.834 | 2.346 | 1.830 | 2.341 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.770 | 1.797 | 1.767 | 1.794 | 2392.0 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 3.662 | 5.603 | 3.659 | 5.383 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.926 | 7.485 | 8.847 | 7.481 | 8.843 | 12670.5 |
| `compound` | `uncorrelated` | 10.00% | `RACORN1` | 0.928 | 6.164 | 8.115 | 6.161 | 8.109 | 12744.5 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.825 | 3.221 | 2.822 | 3.218 | 7728.2 |
| `compound` | `uncorrelated` | 10.00% | `AtlasBudgetQuantHNSW` | 0.998 | 2.783 | 2.839 | 2.780 | 2.836 | 7728.2 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 5.708 | 5.985 | 5.705 | 5.981 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.942 | 6.842 | 8.818 | 6.832 | 8.814 | 9674.6 |
| `compound` | `uncorrelated` | 25.00% | `RACORN1` | 0.942 | 6.376 | 7.002 | 6.372 | 6.999 | 9754.7 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.429 | 4.584 | 4.425 | 4.580 | 11423.4 |
| `compound` | `uncorrelated` | 25.00% | `AtlasBudgetQuantHNSW` | 1.000 | 4.443 | 4.518 | 4.436 | 4.514 | 11423.4 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 10.996 | 17.879 | 10.993 | 17.874 | 17190.3 |
| `compound` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.964 | 6.322 | 6.937 | 6.318 | 6.933 | 4779.6 |
| `compound` | `uncorrelated` | 50.00% | `RACORN1` | 0.964 | 5.940 | 6.514 | 5.936 | 6.510 | 4815.8 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 8.433 | 8.908 | 8.429 | 8.904 | 24353.9 |
| `compound` | `uncorrelated` | 50.00% | `AtlasBudgetQuantHNSW` | 1.000 | 8.474 | 9.263 | 8.470 | 9.258 | 24353.9 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.052 | 0.067 | 0.051 | 0.066 | 28.6 |
| `compound` | `positive` | 0.05% | `BitsetHNSW` | 0.964 | 75.983 | 82.547 | 75.974 | 82.537 | 48620.4 |
| `compound` | `positive` | 0.05% | `RACORN1` | 0.950 | 17.979 | 18.956 | 17.977 | 18.952 | 48110.6 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.067 | 0.093 | 0.066 | 0.092 | 28.6 |
| `compound` | `positive` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.063 | 0.078 | 0.063 | 0.077 | 28.6 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.074 | 0.096 | 0.073 | 0.095 | 58.5 |
| `compound` | `positive` | 0.10% | `BitsetHNSW` | 0.966 | 74.601 | 80.420 | 74.589 | 80.410 | 48620.4 |
| `compound` | `positive` | 0.10% | `RACORN1` | 0.964 | 20.717 | 25.704 | 20.677 | 25.683 | 48110.9 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.096 | 0.353 | 0.095 | 0.351 | 58.5 |
| `compound` | `positive` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.092 | 0.226 | 0.091 | 0.214 | 58.5 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.278 | 0.510 | 0.277 | 0.508 | 259.8 |
| `compound` | `positive` | 0.50% | `BitsetHNSW` | 0.914 | 42.369 | 49.843 | 42.365 | 49.838 | 41861.7 |
| `compound` | `positive` | 0.50% | `RACORN1` | 0.916 | 15.619 | 17.350 | 15.616 | 17.341 | 42167.1 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.313 | 0.532 | 0.311 | 0.530 | 259.8 |
| `compound` | `positive` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.305 | 0.506 | 0.303 | 0.504 | 259.8 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.555 | 0.708 | 0.553 | 0.705 | 465.0 |
| `compound` | `positive` | 1.00% | `BitsetHNSW` | 0.890 | 29.756 | 36.505 | 29.703 | 36.025 | 35599.5 |
| `compound` | `positive` | 1.00% | `RACORN1` | 0.880 | 13.044 | 17.047 | 13.040 | 17.043 | 35590.6 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.582 | 0.740 | 0.580 | 0.738 | 465.0 |
| `compound` | `positive` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.573 | 0.705 | 0.571 | 0.703 | 465.0 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 2.678 | 3.031 | 2.674 | 3.028 | 2737.7 |
| `compound` | `positive` | 5.00% | `BitsetHNSW` | 0.896 | 11.081 | 13.011 | 11.073 | 13.007 | 18689.3 |
| `compound` | `positive` | 5.00% | `RACORN1` | 0.898 | 7.846 | 8.916 | 7.842 | 8.913 | 18822.4 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 2.748 | 3.041 | 2.745 | 3.038 | 2737.7 |
| `compound` | `positive` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 2.745 | 3.066 | 2.742 | 3.055 | 2737.7 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 5.350 | 5.883 | 5.347 | 5.879 | 7105.7 |
| `compound` | `positive` | 10.00% | `BitsetHNSW` | 0.938 | 6.914 | 8.046 | 6.910 | 8.043 | 10023.2 |
| `compound` | `positive` | 10.00% | `RACORN1` | 0.938 | 6.044 | 6.861 | 6.040 | 6.857 | 10090.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 4.169 | 4.612 | 4.166 | 4.608 | 10658.2 |
| `compound` | `positive` | 10.00% | `AtlasBudgetQuantHNSW` | 1.000 | 4.168 | 4.508 | 4.164 | 4.504 | 10658.2 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 24.670 | 33.067 | 24.665 | 33.059 | 28932.4 |
| `compound` | `positive` | 25.00% | `BitsetHNSW` | 0.980 | 8.213 | 10.120 | 8.206 | 10.089 | 2807.5 |
| `compound` | `positive` | 25.00% | `RACORN1` | 0.980 | 8.717 | 12.339 | 8.712 | 12.330 | 2823.7 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 14.228 | 19.684 | 14.194 | 19.633 | 34150.0 |
| `compound` | `positive` | 25.00% | `AtlasBudgetQuantHNSW` | 1.000 | 11.111 | 15.502 | 11.107 | 15.491 | 34150.0 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 50.757 | 87.304 | 50.740 | 87.138 | 48342.6 |
| `compound` | `positive` | 50.00% | `BitsetHNSW` | 0.968 | 8.730 | 10.218 | 8.726 | 10.207 | 1939.0 |
| `compound` | `positive` | 50.00% | `RACORN1` | 0.966 | 8.534 | 9.058 | 8.530 | 8.984 | 1949.2 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.998 | 13.275 | 14.590 | 13.270 | 14.585 | 52466.7 |
| `compound` | `positive` | 50.00% | `AtlasBudgetQuantHNSW` | 0.998 | 12.791 | 14.406 | 12.767 | 14.395 | 52466.7 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.042 | 0.061 | 0.041 | 0.058 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BitsetHNSW` | 0.994 | 79.235 | 84.787 | 79.231 | 84.776 | 48620.4 |
| `compound` | `adversarial` | 0.05% | `RACORN1` | 0.988 | 17.857 | 19.801 | 17.853 | 19.787 | 48109.4 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.057 | 0.089 | 0.057 | 0.088 | 29.0 |
| `compound` | `adversarial` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.055 | 0.062 | 0.054 | 0.061 | 29.0 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.056 | 0.075 | 0.055 | 0.074 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BitsetHNSW` | 0.984 | 74.341 | 78.802 | 74.334 | 78.784 | 48620.4 |
| `compound` | `adversarial` | 0.10% | `RACORN1` | 0.974 | 17.821 | 19.703 | 17.819 | 19.699 | 48098.6 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.071 | 0.087 | 0.071 | 0.086 | 58.0 |
| `compound` | `adversarial` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.068 | 0.084 | 0.067 | 0.083 | 58.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.174 | 0.231 | 0.173 | 0.230 | 243.0 |
| `compound` | `adversarial` | 0.50% | `BitsetHNSW` | 0.912 | 40.089 | 52.607 | 40.086 | 52.603 | 42330.1 |
| `compound` | `adversarial` | 0.50% | `RACORN1` | 0.930 | 15.275 | 17.898 | 15.271 | 17.882 | 42614.1 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.236 | 0.367 | 0.235 | 0.364 | 243.0 |
| `compound` | `adversarial` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.225 | 0.314 | 0.223 | 0.311 | 243.0 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.362 | 0.475 | 0.360 | 0.472 | 442.8 |
| `compound` | `adversarial` | 1.00% | `BitsetHNSW` | 0.906 | 27.429 | 36.954 | 27.425 | 36.950 | 36043.5 |
| `compound` | `adversarial` | 1.00% | `RACORN1` | 0.888 | 12.395 | 14.933 | 12.391 | 14.930 | 36124.3 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.362 | 0.439 | 0.360 | 0.437 | 442.8 |
| `compound` | `adversarial` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.355 | 0.392 | 0.353 | 0.390 | 442.8 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.726 | 1.881 | 1.723 | 1.877 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `BitsetHNSW` | 0.850 | 11.890 | 18.426 | 11.887 | 18.423 | 20813.5 |
| `compound` | `adversarial` | 5.00% | `RACORN1` | 0.850 | 8.031 | 10.374 | 8.028 | 10.370 | 21001.6 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.787 | 1.986 | 1.784 | 1.982 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.772 | 1.893 | 1.769 | 1.890 | 2242.7 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 3.498 | 3.854 | 3.495 | 3.850 | 4482.6 |
| `compound` | `adversarial` | 10.00% | `BitsetHNSW` | 0.874 | 8.700 | 12.125 | 8.697 | 12.121 | 14206.0 |
| `compound` | `adversarial` | 10.00% | `RACORN1` | 0.876 | 6.883 | 9.273 | 6.879 | 9.270 | 14311.4 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.815 | 3.352 | 2.811 | 3.348 | 6612.0 |
| `compound` | `adversarial` | 10.00% | `AtlasBudgetQuantHNSW` | 0.998 | 2.881 | 3.597 | 2.877 | 3.592 | 6612.0 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 5.563 | 7.406 | 5.559 | 7.402 | 8057.6 |
| `compound` | `adversarial` | 25.00% | `BitsetHNSW` | 0.912 | 6.470 | 9.246 | 6.466 | 9.236 | 9379.8 |
| `compound` | `adversarial` | 25.00% | `RACORN1` | 0.912 | 5.694 | 7.841 | 5.691 | 7.838 | 9445.0 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.345 | 7.058 | 4.333 | 7.055 | 12527.3 |
| `compound` | `adversarial` | 25.00% | `AtlasBudgetQuantHNSW` | 1.000 | 4.270 | 9.732 | 4.267 | 9.691 | 12527.3 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 12.602 | 23.897 | 12.486 | 23.893 | 19587.7 |
| `compound` | `adversarial` | 50.00% | `BitsetHNSW` | 0.948 | 6.379 | 15.137 | 6.376 | 15.026 | 4500.2 |
| `compound` | `adversarial` | 50.00% | `RACORN1` | 0.948 | 6.049 | 14.860 | 6.046 | 14.767 | 4553.7 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.998 | 8.746 | 15.797 | 8.743 | 15.668 | 26396.0 |
| `compound` | `adversarial` | 50.00% | `AtlasBudgetQuantHNSW` | 0.998 | 8.501 | 9.516 | 8.497 | 9.512 | 26396.0 |

### Win/loss vs ExactSIMD and BitsetHNSW

- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 30/72 cells; ≤ BitsetHNSW p50 in 56/72 cells; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 0/6 cells.
- `AtlasBudgetQuantHNSW`: ≤ ExactSIMD p50 in 30/72 cells; ≤ BitsetHNSW p50 in 56/72 cells; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 0/6 cells.

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4237258 |
| `fp32_vectors` | 76800268 | 71129485 |
| `roaring_predicate_index` | 1968224 | 1315681 |
| `quant_1bit_sidecar` | 2400266 | 2400978 |
| `anchor_atlas` | 900316 | 848203 |
| `ivf_lists` | 0 | 0 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 78768492 | 72445166 | 0.711 | 0.961 | 1.026 | 1.018 |
| `BitsetHNSW` | 112770242 | 76682424 | 1.018 | 1.017 | 1.468 | 1.078 |
| `RACORN1` | 112770242 | 76682424 | 1.018 | 1.017 | 1.468 | 1.078 |
| `BudgetQuantHNSW` | 115170508 | 79083402 | 1.039 | 1.049 | 1.500 | 1.112 |
| `AtlasBudgetQuantHNSW` | 116070824 | 79931605 | 1.048 | 1.061 | 1.511 | 1.124 |

## Dataset `glove-100-angular`

Public source **glove-100-angular** from `https://ann-benchmarks.com/glove-100-angular.hdf5` (SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`). Deterministic subset **N=50000**, **D=100**, **Q=50**, unit-normalized.

Measured on **N=50000**, **D=100**, **Q=50** `glove-100-angular` vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build wall **30.34s**, build CPU **30.54s**. Unfiltered Recall@10 = **0.7720**. Exact-scan floor **8500**. Hardware calibration `r_hw=1.918`, `alpha_lat=0.130`. Atlas `K=514`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.598 | 1.830 | 1.596 | 1.911 | 1.621 | 5972.7 | 20000000 | 0.588 |
| `BitsetHNSW` | 0.914 | 27.679 | 32.355 | 27.673 | 32.348 | 27.826 | 25861.1 | 54000000 | 1.588 |
| `RACORN1` | 0.911 | 6.941 | 8.158 | 6.938 | 8.154 | 6.937 | 25673.3 | 54000000 | 1.588 |
| `BudgetQuantHNSW` | 0.998 | 1.418 | 1.654 | 1.416 | 1.642 | 1.428 | 7578.7 | 56808352 | 1.083 |
| `AtlasBudgetQuantHNSW` | 0.998 | 1.446 | 1.659 | 1.444 | 1.650 | 1.454 | 7680.6 | 57132456 | 1.092 |

Plain HNSW graph **34000000 bytes**, FP32 vectors **20000000 bytes**, 1-bit sidecar **800000 bytes**, Anchor Atlas **324104 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.023 | 0.034 | 0.023 | 0.033 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BitsetHNSW` | 0.964 | 70.397 | 78.116 | 70.389 | 78.108 | 47344.9 |
| `equality` | `uncorrelated` | 0.05% | `RACORN1` | 0.940 | 11.835 | 14.250 | 11.833 | 14.247 | 46518.2 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.045 | 0.033 | 0.044 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.033 | 0.047 | 0.032 | 0.046 | 29.7 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.028 | 0.038 | 0.027 | 0.037 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `BitsetHNSW` | 0.974 | 67.701 | 73.259 | 67.689 | 73.248 | 47344.9 |
| `equality` | `uncorrelated` | 0.10% | `RACORN1` | 0.964 | 11.831 | 12.345 | 11.827 | 12.336 | 46512.3 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.040 | 0.048 | 0.039 | 0.047 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.038 | 0.057 | 0.037 | 0.056 | 55.6 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.065 | 0.082 | 0.065 | 0.081 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.972 | 31.695 | 37.090 | 31.693 | 37.084 | 39533.8 |
| `equality` | `uncorrelated` | 0.50% | `RACORN1` | 0.970 | 8.963 | 10.705 | 8.961 | 10.702 | 39609.6 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.085 | 0.101 | 0.084 | 0.100 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.077 | 0.088 | 0.076 | 0.087 | 255.0 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.115 | 0.141 | 0.115 | 0.140 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.966 | 20.158 | 24.345 | 20.156 | 24.336 | 32474.3 |
| `equality` | `uncorrelated` | 1.00% | `RACORN1` | 0.964 | 6.911 | 7.577 | 6.909 | 7.575 | 32262.6 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.145 | 0.179 | 0.144 | 0.178 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.132 | 0.156 | 0.131 | 0.155 | 505.5 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.800 | 0.857 | 0.798 | 0.854 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.926 | 6.651 | 8.210 | 6.648 | 8.207 | 16817.3 |
| `equality` | `uncorrelated` | 5.00% | `RACORN1` | 0.926 | 3.529 | 4.183 | 3.525 | 4.180 | 16938.1 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.822 | 0.858 | 0.820 | 0.856 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.801 | 0.836 | 0.798 | 0.833 | 2504.8 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.672 | 1.850 | 1.669 | 1.846 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.900 | 4.482 | 5.198 | 4.479 | 5.195 | 11206.9 |
| `equality` | `uncorrelated` | 10.00% | `RACORN1` | 0.900 | 3.075 | 3.471 | 3.072 | 3.468 | 11297.2 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.478 | 1.562 | 1.475 | 1.559 | 7507.0 |
| `equality` | `uncorrelated` | 10.00% | `AtlasBudgetQuantHNSW` | 0.998 | 1.462 | 1.546 | 1.460 | 1.543 | 7507.0 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 3.071 | 3.417 | 3.068 | 3.415 | 12504.6 |
| `equality` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.832 | 3.205 | 3.466 | 3.202 | 3.463 | 5927.9 |
| `equality` | `uncorrelated` | 25.00% | `RACORN1` | 0.832 | 2.746 | 3.017 | 2.743 | 3.014 | 5982.3 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.994 | 2.874 | 4.368 | 2.871 | 4.365 | 17751.2 |
| `equality` | `uncorrelated` | 25.00% | `AtlasBudgetQuantHNSW` | 0.994 | 3.072 | 3.765 | 3.069 | 3.762 | 18435.8 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 5.303 | 5.784 | 5.300 | 5.780 | 25004.5 |
| `equality` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.826 | 3.580 | 3.782 | 3.577 | 3.775 | 3565.8 |
| `equality` | `uncorrelated` | 50.00% | `RACORN1` | 0.828 | 3.389 | 3.664 | 3.386 | 3.661 | 3598.7 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 4.556 | 4.734 | 4.553 | 4.731 | 30579.6 |
| `equality` | `uncorrelated` | 50.00% | `AtlasBudgetQuantHNSW` | 1.000 | 4.602 | 4.849 | 4.599 | 4.846 | 30828.1 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.020 | 0.030 | 0.020 | 6.145 | 20.8 |
| `equality` | `positive` | 0.05% | `BitsetHNSW` | 0.958 | 67.710 | 75.624 | 67.703 | 75.614 | 47344.9 |
| `equality` | `positive` | 0.05% | `RACORN1` | 0.942 | 11.903 | 13.305 | 11.900 | 13.297 | 46512.3 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.032 | 0.045 | 0.032 | 0.045 | 20.8 |
| `equality` | `positive` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.031 | 0.041 | 0.030 | 0.041 | 20.8 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.026 | 0.032 | 0.025 | 0.031 | 51.5 |
| `equality` | `positive` | 0.10% | `BitsetHNSW` | 0.968 | 68.967 | 74.054 | 68.956 | 74.039 | 47344.9 |
| `equality` | `positive` | 0.10% | `RACORN1` | 0.966 | 11.824 | 12.712 | 11.821 | 12.704 | 46504.6 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.039 | 0.060 | 0.038 | 0.054 | 51.5 |
| `equality` | `positive` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.037 | 0.059 | 0.037 | 0.059 | 51.5 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.067 | 0.083 | 0.066 | 0.082 | 258.5 |
| `equality` | `positive` | 0.50% | `BitsetHNSW` | 0.960 | 31.288 | 39.415 | 31.286 | 39.412 | 38685.4 |
| `equality` | `positive` | 0.50% | `RACORN1` | 0.944 | 9.497 | 12.724 | 9.495 | 12.721 | 38853.0 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.118 | 0.157 | 0.117 | 0.155 | 258.5 |
| `equality` | `positive` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.080 | 0.131 | 0.080 | 0.130 | 258.5 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.119 | 0.147 | 0.118 | 0.146 | 509.3 |
| `equality` | `positive` | 1.00% | `BitsetHNSW` | 0.964 | 18.979 | 21.874 | 18.974 | 21.871 | 31013.4 |
| `equality` | `positive` | 1.00% | `RACORN1` | 0.974 | 6.494 | 7.257 | 6.491 | 7.253 | 30825.8 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.144 | 0.219 | 0.143 | 0.218 | 509.3 |
| `equality` | `positive` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.136 | 0.161 | 0.136 | 0.160 | 509.3 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.761 | 0.961 | 0.758 | 0.958 | 2508.8 |
| `equality` | `positive` | 5.00% | `BitsetHNSW` | 0.924 | 6.248 | 7.890 | 6.245 | 7.887 | 15577.4 |
| `equality` | `positive` | 5.00% | `RACORN1` | 0.924 | 3.392 | 3.987 | 3.388 | 3.984 | 15719.2 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.780 | 0.997 | 0.777 | 0.994 | 2508.8 |
| `equality` | `positive` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.773 | 0.885 | 0.769 | 0.882 | 2508.8 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.609 | 2.073 | 1.606 | 2.069 | 5008.5 |
| `equality` | `positive` | 10.00% | `BitsetHNSW` | 0.884 | 4.116 | 5.455 | 4.113 | 5.452 | 10119.5 |
| `equality` | `positive` | 10.00% | `RACORN1` | 0.886 | 2.868 | 3.579 | 2.865 | 3.575 | 10206.1 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.996 | 1.422 | 1.699 | 1.419 | 1.696 | 7512.4 |
| `equality` | `positive` | 10.00% | `AtlasBudgetQuantHNSW` | 0.996 | 1.421 | 1.883 | 1.418 | 1.880 | 7512.4 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 3.381 | 3.487 | 3.373 | 3.484 | 12509.2 |
| `equality` | `positive` | 25.00% | `BitsetHNSW` | 0.848 | 3.441 | 3.946 | 3.438 | 3.943 | 5427.4 |
| `equality` | `positive` | 25.00% | `RACORN1` | 0.850 | 3.014 | 3.296 | 3.005 | 3.293 | 5483.9 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.998 | 3.160 | 3.537 | 3.156 | 3.534 | 17720.0 |
| `equality` | `positive` | 25.00% | `AtlasBudgetQuantHNSW` | 1.000 | 3.433 | 4.213 | 3.430 | 4.210 | 18382.8 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 5.152 | 5.342 | 5.149 | 5.339 | 25012.4 |
| `equality` | `positive` | 50.00% | `BitsetHNSW` | 0.822 | 3.382 | 3.617 | 3.379 | 3.615 | 3376.5 |
| `equality` | `positive` | 50.00% | `RACORN1` | 0.822 | 3.203 | 3.468 | 3.200 | 3.465 | 3408.7 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.990 | 4.269 | 4.552 | 4.266 | 4.549 | 30499.1 |
| `equality` | `positive` | 50.00% | `AtlasBudgetQuantHNSW` | 0.992 | 4.412 | 4.942 | 4.408 | 4.938 | 30678.1 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.026 | 0.046 | 0.026 | 0.044 | 21.9 |
| `equality` | `adversarial` | 0.05% | `BitsetHNSW` | 0.934 | 73.734 | 78.412 | 73.729 | 78.395 | 47344.9 |
| `equality` | `adversarial` | 0.05% | `RACORN1` | 0.937 | 12.464 | 14.443 | 12.462 | 14.434 | 46510.9 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.040 | 0.053 | 0.039 | 0.052 | 21.9 |
| `equality` | `adversarial` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.035 | 0.047 | 0.034 | 0.046 | 21.9 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.044 | 0.062 | 0.043 | 0.060 | 49.3 |
| `equality` | `adversarial` | 0.10% | `BitsetHNSW` | 0.936 | 73.803 | 78.569 | 73.784 | 78.560 | 47344.9 |
| `equality` | `adversarial` | 0.10% | `RACORN1` | 0.934 | 12.891 | 17.718 | 12.888 | 17.714 | 46511.2 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.057 | 0.075 | 0.056 | 0.074 | 49.3 |
| `equality` | `adversarial` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.054 | 0.085 | 0.054 | 0.084 | 49.3 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.187 | 0.234 | 0.187 | 0.233 | 250.0 |
| `equality` | `adversarial` | 0.50% | `BitsetHNSW` | 0.944 | 40.161 | 46.583 | 40.153 | 46.578 | 41053.5 |
| `equality` | `adversarial` | 0.50% | `RACORN1` | 0.946 | 9.990 | 11.937 | 9.987 | 11.933 | 41174.3 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.207 | 0.242 | 0.206 | 0.241 | 250.0 |
| `equality` | `adversarial` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.208 | 0.222 | 0.207 | 0.221 | 250.0 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.397 | 0.428 | 0.396 | 0.427 | 500.6 |
| `equality` | `adversarial` | 1.00% | `BitsetHNSW` | 0.948 | 26.978 | 36.852 | 26.970 | 36.848 | 35066.2 |
| `equality` | `adversarial` | 1.00% | `RACORN1` | 0.940 | 7.999 | 9.366 | 7.997 | 9.361 | 34871.7 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.407 | 0.433 | 0.405 | 0.431 | 500.6 |
| `equality` | `adversarial` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.414 | 0.486 | 0.413 | 0.484 | 500.6 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.579 | 1.640 | 1.576 | 1.636 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `BitsetHNSW` | 0.930 | 9.169 | 12.385 | 9.165 | 12.382 | 18412.7 |
| `equality` | `adversarial` | 5.00% | `RACORN1` | 0.930 | 4.965 | 5.893 | 4.962 | 5.890 | 18545.4 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.656 | 1.714 | 1.654 | 1.711 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.627 | 2.690 | 1.624 | 2.182 | 2502.4 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.894 | 4.422 | 2.867 | 4.349 | 5004.7 |
| `equality` | `adversarial` | 10.00% | `BitsetHNSW` | 0.934 | 6.278 | 7.801 | 6.275 | 7.797 | 11739.3 |
| `equality` | `adversarial` | 10.00% | `RACORN1` | 0.934 | 4.394 | 5.022 | 4.391 | 5.019 | 11836.9 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.996 | 2.496 | 2.636 | 2.493 | 2.633 | 7506.8 |
| `equality` | `adversarial` | 10.00% | `AtlasBudgetQuantHNSW` | 0.996 | 2.497 | 2.606 | 2.494 | 2.603 | 7506.8 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 4.011 | 4.249 | 4.008 | 4.245 | 12509.7 |
| `equality` | `adversarial` | 25.00% | `BitsetHNSW` | 0.854 | 4.455 | 5.158 | 4.452 | 5.156 | 6179.8 |
| `equality` | `adversarial` | 25.00% | `RACORN1` | 0.854 | 3.909 | 5.523 | 3.906 | 5.520 | 6238.2 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.998 | 3.910 | 4.350 | 3.902 | 4.347 | 17770.7 |
| `equality` | `adversarial` | 25.00% | `AtlasBudgetQuantHNSW` | 0.996 | 4.174 | 4.778 | 4.171 | 4.775 | 18471.7 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 5.822 | 6.401 | 5.819 | 6.397 | 25019.1 |
| `equality` | `adversarial` | 50.00% | `BitsetHNSW` | 0.832 | 4.130 | 4.379 | 4.127 | 4.376 | 3652.0 |
| `equality` | `adversarial` | 50.00% | `RACORN1` | 0.834 | 3.843 | 4.069 | 3.841 | 4.062 | 3682.6 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.996 | 4.939 | 5.204 | 4.935 | 5.201 | 30628.6 |
| `equality` | `adversarial` | 50.00% | `AtlasBudgetQuantHNSW` | 0.994 | 5.061 | 5.322 | 5.058 | 5.319 | 30920.6 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.033 | 0.023 | 0.032 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BitsetHNSW` | 0.958 | 73.638 | 77.785 | 73.634 | 77.776 | 47344.9 |
| `range` | `uncorrelated` | 0.05% | `RACORN1` | 0.946 | 12.810 | 17.169 | 12.807 | 17.164 | 46520.6 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.036 | 0.097 | 0.036 | 0.096 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.036 | 0.049 | 0.036 | 0.048 | 25.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.028 | 0.070 | 0.027 | 0.068 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BitsetHNSW` | 0.972 | 74.707 | 82.574 | 74.702 | 82.567 | 47344.9 |
| `range` | `uncorrelated` | 0.10% | `RACORN1` | 0.956 | 12.028 | 13.964 | 12.025 | 13.960 | 46512.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.038 | 0.052 | 0.038 | 0.051 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.039 | 0.047 | 0.038 | 0.046 | 50.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.060 | 0.076 | 0.059 | 0.074 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.966 | 34.802 | 43.859 | 34.799 | 43.850 | 39689.4 |
| `range` | `uncorrelated` | 0.50% | `RACORN1` | 0.968 | 9.352 | 11.377 | 9.349 | 11.373 | 39799.2 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.074 | 0.096 | 0.073 | 0.095 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.074 | 0.086 | 0.073 | 0.085 | 250.0 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.105 | 0.126 | 0.104 | 0.126 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.966 | 21.712 | 27.165 | 21.710 | 27.163 | 32764.4 |
| `range` | `uncorrelated` | 1.00% | `RACORN1` | 0.960 | 6.980 | 7.600 | 6.978 | 7.598 | 32546.9 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.120 | 0.152 | 0.119 | 0.151 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.120 | 0.144 | 0.119 | 0.140 | 500.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.589 | 0.664 | 0.587 | 0.661 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.942 | 6.830 | 8.184 | 6.828 | 8.181 | 16840.7 |
| `range` | `uncorrelated` | 5.00% | `RACORN1` | 0.942 | 3.476 | 3.970 | 3.472 | 3.966 | 16966.5 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.623 | 0.657 | 0.621 | 0.654 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.624 | 0.649 | 0.621 | 0.647 | 2500.0 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.156 | 1.607 | 1.153 | 1.603 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.906 | 4.301 | 5.423 | 4.298 | 5.420 | 11163.3 |
| `range` | `uncorrelated` | 10.00% | `RACORN1` | 0.906 | 2.647 | 3.066 | 2.644 | 3.063 | 11261.5 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.992 | 0.961 | 1.068 | 0.958 | 1.065 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `AtlasBudgetQuantHNSW` | 0.992 | 0.982 | 1.566 | 0.980 | 1.560 | 7500.0 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 2.363 | 2.627 | 2.359 | 2.623 | 12500.0 |
| `range` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.856 | 2.623 | 2.982 | 2.619 | 2.978 | 5934.1 |
| `range` | `uncorrelated` | 25.00% | `RACORN1` | 0.856 | 2.112 | 2.679 | 2.109 | 2.675 | 5983.2 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.994 | 2.186 | 2.886 | 2.182 | 2.882 | 17745.6 |
| `range` | `uncorrelated` | 25.00% | `AtlasBudgetQuantHNSW` | 0.994 | 2.463 | 3.195 | 2.459 | 3.191 | 18436.9 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 4.346 | 5.420 | 4.343 | 5.415 | 25000.0 |
| `range` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.838 | 2.507 | 2.836 | 2.504 | 2.832 | 3582.4 |
| `range` | `uncorrelated` | 50.00% | `RACORN1` | 0.838 | 2.311 | 2.518 | 2.303 | 2.514 | 3617.4 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.994 | 3.442 | 4.026 | 3.438 | 3.913 | 30591.3 |
| `range` | `uncorrelated` | 50.00% | `AtlasBudgetQuantHNSW` | 0.996 | 3.450 | 4.121 | 3.447 | 4.117 | 30844.1 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.025 | 0.034 | 0.025 | 0.033 | 25.0 |
| `range` | `positive` | 0.05% | `BitsetHNSW` | 0.970 | 71.589 | 75.835 | 71.577 | 75.825 | 47344.9 |
| `range` | `positive` | 0.05% | `RACORN1` | 0.966 | 12.033 | 13.787 | 12.031 | 13.783 | 46514.9 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.038 | 0.053 | 0.038 | 0.052 | 25.0 |
| `range` | `positive` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.036 | 0.041 | 0.035 | 0.040 | 25.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.030 | 0.040 | 0.029 | 0.038 | 50.0 |
| `range` | `positive` | 0.10% | `BitsetHNSW` | 0.978 | 70.988 | 75.710 | 70.980 | 75.694 | 47344.9 |
| `range` | `positive` | 0.10% | `RACORN1` | 0.976 | 12.114 | 13.585 | 12.112 | 13.582 | 46516.9 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.063 | 0.041 | 0.062 | 50.0 |
| `range` | `positive` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.040 | 0.057 | 0.040 | 0.056 | 50.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.068 | 0.084 | 0.067 | 0.083 | 250.0 |
| `range` | `positive` | 0.50% | `BitsetHNSW` | 0.950 | 33.385 | 39.050 | 33.382 | 39.044 | 38373.0 |
| `range` | `positive` | 0.50% | `RACORN1` | 0.960 | 8.955 | 9.828 | 8.953 | 9.826 | 38494.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.081 | 0.100 | 0.080 | 0.099 | 250.0 |
| `range` | `positive` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.080 | 0.107 | 0.080 | 0.106 | 250.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.119 | 0.140 | 0.118 | 0.138 | 500.0 |
| `range` | `positive` | 1.00% | `BitsetHNSW` | 0.970 | 20.391 | 26.452 | 20.388 | 26.450 | 30910.1 |
| `range` | `positive` | 1.00% | `RACORN1` | 0.960 | 6.766 | 7.605 | 6.763 | 7.603 | 30720.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.132 | 0.153 | 0.131 | 0.152 | 500.0 |
| `range` | `positive` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.132 | 0.147 | 0.131 | 0.145 | 500.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.635 | 0.737 | 0.633 | 0.733 | 2500.0 |
| `range` | `positive` | 5.00% | `BitsetHNSW` | 0.930 | 6.062 | 8.213 | 6.059 | 8.210 | 15139.0 |
| `range` | `positive` | 5.00% | `RACORN1` | 0.930 | 3.235 | 3.953 | 3.232 | 3.950 | 15263.8 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.642 | 0.679 | 0.639 | 0.675 | 2500.0 |
| `range` | `positive` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.641 | 0.668 | 0.639 | 0.665 | 2500.0 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.163 | 1.370 | 1.161 | 1.367 | 5000.0 |
| `range` | `positive` | 10.00% | `BitsetHNSW` | 0.892 | 3.444 | 4.617 | 3.441 | 4.614 | 9584.6 |
| `range` | `positive` | 10.00% | `RACORN1` | 0.892 | 2.336 | 2.913 | 2.332 | 2.910 | 9676.2 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 0.967 | 1.047 | 0.963 | 1.044 | 7500.0 |
| `range` | `positive` | 10.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.964 | 1.019 | 0.961 | 1.016 | 7500.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 2.339 | 2.669 | 2.336 | 2.666 | 12500.0 |
| `range` | `positive` | 25.00% | `BitsetHNSW` | 0.840 | 2.200 | 2.929 | 2.198 | 2.926 | 5168.9 |
| `range` | `positive` | 25.00% | `RACORN1` | 0.840 | 1.889 | 2.331 | 1.885 | 2.328 | 5214.8 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.996 | 2.132 | 2.433 | 2.128 | 2.430 | 17676.9 |
| `range` | `positive` | 25.00% | `AtlasBudgetQuantHNSW` | 0.996 | 2.335 | 2.768 | 2.332 | 2.765 | 18305.4 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 4.201 | 4.449 | 4.198 | 4.445 | 25000.0 |
| `range` | `positive` | 50.00% | `BitsetHNSW` | 0.822 | 2.343 | 2.756 | 2.339 | 2.753 | 3213.7 |
| `range` | `positive` | 50.00% | `RACORN1` | 0.822 | 2.179 | 2.450 | 2.176 | 2.448 | 3249.7 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.996 | 3.297 | 3.438 | 3.294 | 3.435 | 30341.1 |
| `range` | `positive` | 50.00% | `AtlasBudgetQuantHNSW` | 0.994 | 3.340 | 4.306 | 3.336 | 4.302 | 30522.1 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.032 | 0.023 | 0.030 | 25.0 |
| `range` | `adversarial` | 0.05% | `BitsetHNSW` | 0.898 | 70.689 | 75.130 | 70.676 | 75.126 | 47344.9 |
| `range` | `adversarial` | 0.05% | `RACORN1` | 0.888 | 11.964 | 13.649 | 11.962 | 13.646 | 46521.9 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.035 | 0.047 | 0.035 | 0.046 | 25.0 |
| `range` | `adversarial` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.035 | 0.049 | 0.034 | 0.048 | 25.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.028 | 0.046 | 0.027 | 0.040 | 50.0 |
| `range` | `adversarial` | 0.10% | `BitsetHNSW` | 0.930 | 69.109 | 74.665 | 69.106 | 74.657 | 47344.9 |
| `range` | `adversarial` | 0.10% | `RACORN1` | 0.918 | 11.951 | 12.799 | 11.949 | 12.795 | 46514.5 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.039 | 0.057 | 0.039 | 0.056 | 50.0 |
| `range` | `adversarial` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.039 | 0.054 | 0.038 | 0.052 | 50.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.062 | 0.074 | 0.062 | 0.072 | 250.0 |
| `range` | `adversarial` | 0.50% | `BitsetHNSW` | 0.934 | 38.906 | 53.930 | 38.898 | 53.922 | 41432.3 |
| `range` | `adversarial` | 0.50% | `RACORN1` | 0.932 | 9.740 | 11.216 | 9.738 | 11.213 | 41511.7 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.075 | 0.099 | 0.075 | 0.098 | 250.0 |
| `range` | `adversarial` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.074 | 0.087 | 0.074 | 0.086 | 250.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.108 | 0.121 | 0.108 | 0.120 | 500.0 |
| `range` | `adversarial` | 1.00% | `BitsetHNSW` | 0.952 | 26.063 | 44.308 | 26.060 | 44.306 | 35902.0 |
| `range` | `adversarial` | 1.00% | `RACORN1` | 0.958 | 7.897 | 10.414 | 7.895 | 10.410 | 35753.4 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.126 | 0.160 | 0.125 | 0.158 | 500.0 |
| `range` | `adversarial` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.126 | 0.163 | 0.125 | 0.162 | 500.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.602 | 0.710 | 0.600 | 0.707 | 2500.0 |
| `range` | `adversarial` | 5.00% | `BitsetHNSW` | 0.928 | 10.630 | 20.199 | 10.627 | 20.192 | 21515.6 |
| `range` | `adversarial` | 5.00% | `RACORN1` | 0.924 | 4.538 | 6.215 | 4.535 | 6.211 | 21511.1 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.634 | 0.672 | 0.631 | 0.669 | 2500.0 |
| `range` | `adversarial` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.634 | 0.664 | 0.632 | 0.660 | 2500.0 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 1.151 | 1.295 | 1.148 | 1.292 | 5000.0 |
| `range` | `adversarial` | 10.00% | `BitsetHNSW` | 0.886 | 5.454 | 14.609 | 5.451 | 14.606 | 14897.5 |
| `range` | `adversarial` | 10.00% | `RACORN1` | 0.886 | 3.254 | 5.290 | 3.250 | 5.286 | 14986.6 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.994 | 0.969 | 1.080 | 0.966 | 1.076 | 7500.0 |
| `range` | `adversarial` | 10.00% | `AtlasBudgetQuantHNSW` | 0.994 | 0.962 | 1.032 | 0.959 | 1.029 | 7500.0 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 2.338 | 2.659 | 2.335 | 2.656 | 12500.0 |
| `range` | `adversarial` | 25.00% | `BitsetHNSW` | 0.846 | 3.077 | 6.161 | 3.074 | 6.158 | 7773.0 |
| `range` | `adversarial` | 25.00% | `RACORN1` | 0.848 | 2.288 | 3.516 | 2.285 | 3.512 | 7831.6 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.994 | 2.142 | 2.415 | 2.139 | 2.412 | 17794.3 |
| `range` | `adversarial` | 25.00% | `AtlasBudgetQuantHNSW` | 0.994 | 2.353 | 2.987 | 2.350 | 2.983 | 18512.1 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 4.218 | 4.595 | 4.215 | 4.591 | 25000.0 |
| `range` | `adversarial` | 50.00% | `BitsetHNSW` | 0.838 | 2.600 | 3.891 | 2.598 | 3.888 | 4218.1 |
| `range` | `adversarial` | 50.00% | `RACORN1` | 0.840 | 2.313 | 3.012 | 2.309 | 3.009 | 4254.9 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.988 | 3.363 | 3.973 | 3.359 | 3.971 | 30713.5 |
| `range` | `adversarial` | 50.00% | `AtlasBudgetQuantHNSW` | 0.992 | 3.598 | 4.011 | 3.595 | 4.008 | 31192.7 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.038 | 0.049 | 0.037 | 0.047 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BitsetHNSW` | 0.996 | 70.352 | 74.856 | 70.329 | 74.841 | 47344.9 |
| `compound` | `uncorrelated` | 0.05% | `RACORN1` | 0.992 | 12.025 | 12.418 | 12.023 | 12.416 | 46525.1 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.050 | 0.069 | 0.049 | 0.068 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.049 | 0.055 | 0.048 | 0.054 | 29.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.045 | 0.067 | 0.045 | 0.064 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BitsetHNSW` | 0.982 | 72.153 | 76.743 | 72.149 | 76.738 | 47344.9 |
| `compound` | `uncorrelated` | 0.10% | `RACORN1` | 0.968 | 11.991 | 13.595 | 11.981 | 13.591 | 46512.9 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.058 | 0.076 | 0.057 | 0.075 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.056 | 0.071 | 0.055 | 0.070 | 58.0 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.107 | 0.122 | 0.106 | 0.121 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `BitsetHNSW` | 0.970 | 36.702 | 45.393 | 36.699 | 45.389 | 39925.3 |
| `compound` | `uncorrelated` | 0.50% | `RACORN1` | 0.966 | 9.618 | 12.429 | 9.615 | 12.425 | 40031.6 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.120 | 0.162 | 0.119 | 0.161 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.115 | 0.125 | 0.114 | 0.125 | 246.8 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.237 | 0.271 | 0.236 | 0.269 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `BitsetHNSW` | 0.964 | 17.541 | 22.409 | 17.539 | 22.405 | 29111.1 |
| `compound` | `uncorrelated` | 1.00% | `RACORN1` | 0.950 | 6.086 | 6.938 | 6.082 | 6.935 | 28781.5 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.263 | 0.304 | 0.262 | 0.302 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.257 | 0.289 | 0.256 | 0.287 | 733.3 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.039 | 1.141 | 1.036 | 1.137 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `BitsetHNSW` | 0.932 | 8.045 | 9.839 | 8.042 | 9.833 | 17438.4 |
| `compound` | `uncorrelated` | 5.00% | `RACORN1` | 0.934 | 4.176 | 4.718 | 4.172 | 4.715 | 17565.3 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.097 | 1.142 | 1.094 | 1.139 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.082 | 1.129 | 1.079 | 1.125 | 2392.0 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.169 | 2.296 | 2.166 | 2.291 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `BitsetHNSW` | 0.862 | 5.257 | 6.050 | 5.254 | 6.046 | 11096.5 |
| `compound` | `uncorrelated` | 10.00% | `RACORN1` | 0.862 | 3.772 | 4.164 | 3.769 | 4.160 | 11180.5 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.992 | 2.012 | 2.127 | 2.009 | 2.123 | 7728.2 |
| `compound` | `uncorrelated` | 10.00% | `AtlasBudgetQuantHNSW` | 0.992 | 1.984 | 2.102 | 1.980 | 2.099 | 7728.2 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 3.607 | 3.742 | 3.604 | 3.739 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `BitsetHNSW` | 0.852 | 5.338 | 5.922 | 5.335 | 5.919 | 8511.5 |
| `compound` | `uncorrelated` | 25.00% | `RACORN1` | 0.852 | 4.470 | 4.796 | 4.467 | 4.792 | 8580.3 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.996 | 3.371 | 4.746 | 3.368 | 4.724 | 11423.4 |
| `compound` | `uncorrelated` | 25.00% | `AtlasBudgetQuantHNSW` | 0.996 | 3.461 | 4.102 | 3.458 | 4.097 | 11423.4 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 6.579 | 9.185 | 6.568 | 9.169 | 17190.3 |
| `compound` | `uncorrelated` | 50.00% | `BitsetHNSW` | 0.826 | 5.727 | 7.711 | 5.720 | 7.676 | 4789.1 |
| `compound` | `uncorrelated` | 50.00% | `RACORN1` | 0.826 | 5.340 | 6.655 | 5.328 | 6.634 | 4829.9 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.994 | 6.058 | 10.332 | 6.030 | 10.252 | 22692.2 |
| `compound` | `uncorrelated` | 50.00% | `AtlasBudgetQuantHNSW` | 0.992 | 5.948 | 6.227 | 5.945 | 6.223 | 23464.4 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.049 | 0.070 | 0.049 | 0.070 | 29.5 |
| `compound` | `positive` | 0.05% | `BitsetHNSW` | 0.958 | 73.685 | 84.096 | 73.676 | 84.057 | 47344.9 |
| `compound` | `positive` | 0.05% | `RACORN1` | 0.942 | 12.102 | 14.450 | 12.100 | 14.446 | 46528.0 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.064 | 0.078 | 0.063 | 0.077 | 29.5 |
| `compound` | `positive` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.061 | 0.084 | 0.060 | 0.083 | 29.5 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.065 | 0.075 | 0.064 | 0.075 | 57.9 |
| `compound` | `positive` | 0.10% | `BitsetHNSW` | 0.968 | 70.990 | 76.650 | 70.986 | 76.640 | 47344.9 |
| `compound` | `positive` | 0.10% | `RACORN1` | 0.950 | 12.009 | 13.742 | 12.007 | 13.738 | 46516.8 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.082 | 0.102 | 0.081 | 0.101 | 57.9 |
| `compound` | `positive` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.079 | 0.092 | 0.078 | 0.092 | 57.9 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.210 | 0.331 | 0.209 | 0.329 | 286.5 |
| `compound` | `positive` | 0.50% | `BitsetHNSW` | 0.964 | 33.782 | 43.388 | 33.780 | 43.386 | 38282.6 |
| `compound` | `positive` | 0.50% | `RACORN1` | 0.960 | 9.029 | 10.468 | 9.026 | 10.465 | 38440.5 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.236 | 0.338 | 0.235 | 0.337 | 286.5 |
| `compound` | `positive` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.226 | 0.329 | 0.225 | 0.327 | 286.5 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.397 | 0.511 | 0.396 | 0.510 | 466.9 |
| `compound` | `positive` | 1.00% | `BitsetHNSW` | 0.958 | 22.117 | 25.601 | 22.109 | 25.598 | 32834.7 |
| `compound` | `positive` | 1.00% | `RACORN1` | 0.952 | 7.265 | 8.012 | 7.263 | 8.009 | 32574.6 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.439 | 0.567 | 0.438 | 0.565 | 466.9 |
| `compound` | `positive` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.427 | 0.554 | 0.425 | 0.535 | 466.9 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.969 | 2.187 | 1.966 | 2.184 | 2682.2 |
| `compound` | `positive` | 5.00% | `BitsetHNSW` | 0.898 | 7.400 | 8.841 | 7.396 | 8.812 | 15441.5 |
| `compound` | `positive` | 5.00% | `RACORN1` | 0.898 | 4.559 | 5.114 | 4.556 | 5.111 | 15567.1 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.978 | 2.226 | 1.975 | 2.223 | 2682.2 |
| `compound` | `positive` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.949 | 2.531 | 1.946 | 2.527 | 2682.2 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 3.382 | 3.724 | 3.379 | 3.721 | 6902.2 |
| `compound` | `positive` | 10.00% | `BitsetHNSW` | 0.878 | 5.026 | 5.934 | 5.023 | 5.931 | 8596.3 |
| `compound` | `positive` | 10.00% | `RACORN1` | 0.878 | 4.111 | 4.513 | 4.107 | 4.510 | 8672.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.994 | 3.070 | 3.309 | 3.067 | 3.306 | 10349.9 |
| `compound` | `positive` | 10.00% | `AtlasBudgetQuantHNSW` | 0.994 | 3.055 | 3.275 | 3.052 | 3.272 | 10349.9 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 8.031 | 8.628 | 8.027 | 8.615 | 28729.4 |
| `compound` | `positive` | 25.00% | `BitsetHNSW` | 0.810 | 5.757 | 6.002 | 5.754 | 5.994 | 3121.5 |
| `compound` | `positive` | 25.00% | `RACORN1` | 0.810 | 5.564 | 5.812 | 5.561 | 5.809 | 3153.3 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.996 | 6.808 | 7.021 | 6.805 | 7.018 | 34027.8 |
| `compound` | `positive` | 25.00% | `AtlasBudgetQuantHNSW` | 0.992 | 6.883 | 7.152 | 6.880 | 7.148 | 34046.3 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 11.106 | 12.019 | 11.103 | 11.991 | 47751.4 |
| `compound` | `positive` | 50.00% | `BitsetHNSW` | 0.772 | 6.916 | 7.237 | 6.913 | 7.233 | 2134.9 |
| `compound` | `positive` | 50.00% | `RACORN1` | 0.772 | 6.792 | 7.189 | 6.789 | 7.186 | 2140.2 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.986 | 8.248 | 8.630 | 8.240 | 8.626 | 51871.3 |
| `compound` | `positive` | 50.00% | `AtlasBudgetQuantHNSW` | 0.986 | 8.225 | 8.629 | 8.222 | 8.625 | 51871.3 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.038 | 0.050 | 0.037 | 0.048 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BitsetHNSW` | 0.916 | 69.380 | 75.111 | 69.364 | 75.102 | 47344.9 |
| `compound` | `adversarial` | 0.05% | `RACORN1` | 0.922 | 11.823 | 13.260 | 11.820 | 13.257 | 46511.3 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.052 | 0.069 | 0.052 | 0.068 | 29.0 |
| `compound` | `adversarial` | 0.05% | `AtlasBudgetQuantHNSW` | 1.000 | 0.049 | 0.057 | 0.049 | 0.056 | 29.0 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.045 | 0.067 | 0.045 | 0.067 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BitsetHNSW` | 0.936 | 70.647 | 77.196 | 70.638 | 77.192 | 47344.9 |
| `compound` | `adversarial` | 0.10% | `RACORN1` | 0.932 | 11.885 | 13.465 | 11.883 | 13.462 | 46515.3 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.060 | 0.079 | 0.059 | 0.078 | 58.0 |
| `compound` | `adversarial` | 0.10% | `AtlasBudgetQuantHNSW` | 1.000 | 0.059 | 0.073 | 0.058 | 0.072 | 58.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.110 | 0.143 | 0.109 | 0.142 | 245.5 |
| `compound` | `adversarial` | 0.50% | `BitsetHNSW` | 0.944 | 41.024 | 55.599 | 41.021 | 55.596 | 41460.7 |
| `compound` | `adversarial` | 0.50% | `RACORN1` | 0.934 | 10.081 | 11.537 | 10.079 | 11.533 | 41426.6 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.129 | 0.166 | 0.129 | 0.165 | 245.5 |
| `compound` | `adversarial` | 0.50% | `AtlasBudgetQuantHNSW` | 1.000 | 0.120 | 0.148 | 0.120 | 0.147 | 245.5 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.207 | 0.275 | 0.206 | 0.274 | 549.9 |
| `compound` | `adversarial` | 1.00% | `BitsetHNSW` | 0.940 | 27.399 | 44.241 | 27.391 | 44.234 | 35135.5 |
| `compound` | `adversarial` | 1.00% | `RACORN1` | 0.934 | 7.969 | 10.133 | 7.967 | 10.131 | 34922.0 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.235 | 0.321 | 0.234 | 0.316 | 549.9 |
| `compound` | `adversarial` | 1.00% | `AtlasBudgetQuantHNSW` | 1.000 | 0.234 | 0.296 | 0.233 | 0.295 | 549.9 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.150 | 1.499 | 1.148 | 1.496 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `BitsetHNSW` | 0.910 | 10.358 | 21.184 | 10.356 | 21.182 | 21353.9 |
| `compound` | `adversarial` | 5.00% | `RACORN1` | 0.908 | 5.072 | 7.116 | 5.069 | 7.113 | 21308.5 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.190 | 1.371 | 1.181 | 1.368 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `AtlasBudgetQuantHNSW` | 1.000 | 1.167 | 1.366 | 1.164 | 1.363 | 2610.3 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.142 | 2.365 | 2.139 | 2.362 | 4130.9 |
| `compound` | `adversarial` | 10.00% | `BitsetHNSW` | 0.902 | 7.749 | 17.243 | 7.746 | 17.241 | 16500.5 |
| `compound` | `adversarial` | 10.00% | `RACORN1` | 0.902 | 4.725 | 6.758 | 4.722 | 6.755 | 16598.8 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.070 | 2.233 | 2.067 | 2.231 | 5634.9 |
| `compound` | `adversarial` | 10.00% | `AtlasBudgetQuantHNSW` | 0.998 | 2.028 | 2.200 | 2.025 | 2.197 | 5634.9 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 3.374 | 3.742 | 3.372 | 3.739 | 7899.3 |
| `compound` | `adversarial` | 25.00% | `BitsetHNSW` | 0.858 | 5.521 | 10.508 | 5.514 | 10.506 | 10857.8 |
| `compound` | `adversarial` | 25.00% | `RACORN1` | 0.858 | 4.399 | 5.971 | 4.396 | 5.958 | 10935.5 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.996 | 3.086 | 3.703 | 3.083 | 3.699 | 11869.7 |
| `compound` | `adversarial` | 25.00% | `AtlasBudgetQuantHNSW` | 0.996 | 3.070 | 3.914 | 3.066 | 3.910 | 11903.8 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 5.996 | 7.714 | 5.993 | 7.712 | 19111.1 |
| `compound` | `adversarial` | 50.00% | `BitsetHNSW` | 0.816 | 5.229 | 7.069 | 5.226 | 7.061 | 5268.5 |
| `compound` | `adversarial` | 50.00% | `RACORN1` | 0.816 | 4.829 | 5.722 | 4.826 | 5.714 | 5310.8 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.990 | 5.427 | 6.539 | 5.423 | 6.021 | 24757.5 |
| `compound` | `adversarial` | 50.00% | `AtlasBudgetQuantHNSW` | 0.990 | 5.740 | 6.745 | 5.736 | 6.741 | 25553.5 |

### Win/loss vs ExactSIMD and BitsetHNSW

- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 27/72 cells; ≤ BitsetHNSW p50 in 62/72 cells; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 0/6 cells.
- `AtlasBudgetQuantHNSW`: ≤ ExactSIMD p50 in 23/72 cells; ≤ BitsetHNSW p50 in 61/72 cells; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 2/6 cells.

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4267774 |
| `fp32_vectors` | 20000268 | 18577009 |
| `roaring_predicate_index` | 1963844 | 1309296 |
| `quant_1bit_sidecar` | 800266 | 691814 |
| `anchor_atlas` | 316412 | 306576 |
| `ivf_lists` | 0 | 0 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 21964112 | 19886305 | 0.407 | 0.870 | 1.098 | 1.070 |
| `BitsetHNSW` | 55965862 | 24154079 | 1.036 | 1.057 | 2.798 | 1.300 |
| `RACORN1` | 55965862 | 24154079 | 1.036 | 1.057 | 2.798 | 1.300 |
| `BudgetQuantHNSW` | 56766128 | 24845893 | 1.051 | 1.088 | 2.838 | 1.337 |
| `AtlasBudgetQuantHNSW` | 57082540 | 25152469 | 1.057 | 1.101 | 2.854 | 1.354 |

## Occam verdict

- hard_intrinsic: BudgetQuantHNSW grid-mean Recall@10=1.000, p50=2.471 ms, p99=2.946 ms, CPU p50=2.468 ms versus ExactSIMD p50=4.260 ms, BitsetHNSW p50=29.321 ms, RACORN1 p50=10.480 ms.
- hard_intrinsic: AtlasBudgetQuantHNSW grid-mean Recall@10=1.000, p50=2.423 ms. Atlas extra RAM 908008 bytes. BudgetQuantHNSW beat ExactSIMD p50 in 30/72 cells and BitsetHNSW p50 in 56/72 cells; 0/72 cells below 0.98 recall.
- hard_intrinsic: Occam verdict — dropping Wald-SPRT and the Anchor Atlas matches AtlasBudgetQuantHNSW recall/latency within noise (Δrecall=0.0000, Δp50=0.048 ms) while saving 908008 atlas bytes.
- real_public: BudgetQuantHNSW grid-mean Recall@10=0.998, p50=1.418 ms, p99=1.654 ms, CPU p50=1.416 ms versus ExactSIMD p50=1.598 ms, BitsetHNSW p50=27.679 ms, RACORN1 p50=6.941 ms.
- real_public: AtlasBudgetQuantHNSW grid-mean Recall@10=0.998, p50=1.446 ms. Atlas extra RAM 324104 bytes. BudgetQuantHNSW beat ExactSIMD p50 in 27/72 cells and BitsetHNSW p50 in 62/72 cells; 0/72 cells below 0.98 recall.
- real_public: Occam verdict — dropping Wald-SPRT and the Anchor Atlas matches AtlasBudgetQuantHNSW recall/latency within noise (Δrecall=0.0000, Δp50=0.028 ms) while saving 324104 atlas bytes.
