# Filtered ANN Lab — v7 Benchmark Report

v7 killer-baseline suite: methods `ExactSIMD, UpfrontQuantExactSIMD, BudgetQuantHNSW, QuantGraphBudgetHNSW, RACORN1`. Scale N=`50000, 100000, 200000`. Wall time **1821.64s**.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

Real embedding dataset `glove-100-angular` from `https://ann-benchmarks.com/glove-100-angular.hdf5` SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`, file **485413888 bytes**, source train **1183514** × **100d**.

## Scaling `hard_intrinsic` N=50000

## Dataset `hard_intrinsic`

Measured on **N=50000**, **D=384**, **Q=50** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build wall **87.07s**, build CPU **87.06s**. Sidecar build wall/CPU **0.24s / 0.24s**. Unfiltered Recall@10 = **0.9680**. Exact-scan floor **8500**. BudgetQuant `r_hw=0.349`, `alpha_lat=0.500`. QuantGraph `r_hw=13.665`, `alpha_lat=0.080`, FP32 floor=True.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 4.197 | 5.433 | 4.195 | 5.423 | 4.247 | 5993.9 | 78807136 | 2.318 |
| `UpfrontQuantExactSIMD` | 0.998 | 0.980 | 1.891 | 2.089 | 1.889 | 2.172 | 1.901 | 7900.8 | 81207136 | 2.388 |
| `BudgetQuantHNSW` | 1.000 | 0.996 | 2.327 | 2.621 | 2.325 | 2.698 | 2.342 | 7934.7 | 115215360 | 1.130 |
| `QuantGraphBudgetHNSW` | 0.998 | 0.980 | 2.174 | 2.505 | 2.172 | 2.670 | 2.199 | 8146.4 | 115215360 | 1.130 |
| `RACORN1` | 0.934 | 0.850 | 10.255 | 12.607 | 10.251 | 12.603 | 10.364 | 26843.2 | 112807136 | 1.059 |

Plain HNSW graph **34000000 bytes**, FP32 vectors **76800000 bytes**, 1-bit sidecar **2400000 bytes**, predicate index **2007136 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.050 | 0.026 | 0.048 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.039 | 0.026 | 6.158 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.036 | 0.052 | 0.035 | 0.051 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.037 | 0.056 | 0.036 | 6.175 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `RACORN1` | 0.964 | 17.037 | 19.448 | 17.022 | 19.445 | 48115.7 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.036 | 0.060 | 0.035 | 0.059 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.035 | 0.067 | 0.035 | 0.067 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.043 | 0.055 | 0.043 | 0.054 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.044 | 0.054 | 0.043 | 0.053 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `RACORN1` | 0.968 | 17.027 | 18.364 | 17.025 | 18.361 | 48108.5 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.116 | 0.151 | 0.115 | 0.150 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.141 | 0.347 | 0.140 | 0.345 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.132 | 0.171 | 0.131 | 0.169 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.130 | 0.171 | 0.128 | 0.169 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `RACORN1` | 0.934 | 13.375 | 14.570 | 13.372 | 14.567 | 41947.0 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.277 | 0.447 | 0.275 | 0.410 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.303 | 0.356 | 0.300 | 0.353 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.293 | 0.327 | 0.291 | 0.325 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.295 | 0.458 | 0.293 | 0.455 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `RACORN1` | 0.852 | 10.321 | 11.709 | 10.318 | 11.705 | 34443.6 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.462 | 1.698 | 1.458 | 1.571 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.514 | 1.625 | 1.511 | 1.621 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.478 | 1.527 | 1.475 | 1.524 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.487 | 1.550 | 1.483 | 1.547 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `RACORN1` | 0.886 | 6.117 | 6.817 | 6.114 | 6.814 | 19618.7 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.830 | 3.127 | 2.827 | 3.124 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.563 | 2.692 | 2.560 | 2.690 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.080 | 2.139 | 2.078 | 2.136 | 7507.0 |
| `equality` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.846 | 2.967 | 2.843 | 2.960 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `RACORN1` | 0.942 | 4.735 | 5.458 | 4.717 | 5.454 | 12956.4 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 8.035 | 12.598 | 8.033 | 12.594 | 12504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 4.760 | 5.177 | 4.756 | 5.175 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.083 | 8.918 | 7.080 | 8.916 | 21106.3 |
| `equality` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 0.998 | 5.395 | 6.338 | 5.390 | 6.335 | 21504.6 |
| `equality` | `uncorrelated` | 25.00% | `RACORN1` | 0.962 | 3.646 | 3.965 | 3.638 | 3.963 | 6503.4 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 15.683 | 19.577 | 15.680 | 19.573 | 25004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 4.856 | 5.408 | 4.853 | 5.404 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 6.426 | 8.114 | 6.422 | 8.112 | 30722.4 |
| `equality` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.990 | 5.883 | 6.654 | 5.878 | 6.643 | 35004.5 |
| `equality` | `uncorrelated` | 50.00% | `RACORN1` | 0.976 | 3.863 | 4.157 | 3.860 | 4.155 | 3361.2 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.023 | 0.041 | 0.023 | 0.039 | 20.7 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.024 | 0.034 | 0.023 | 0.033 | 20.7 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.050 | 0.033 | 6.164 | 20.7 |
| `equality` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.033 | 0.045 | 0.033 | 6.162 | 20.7 |
| `equality` | `positive` | 0.05% | `RACORN1` | 0.950 | 17.143 | 21.828 | 17.141 | 21.824 | 48095.2 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.034 | 0.048 | 0.034 | 0.047 | 49.4 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.034 | 0.042 | 0.033 | 0.041 | 49.4 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.043 | 0.052 | 0.042 | 0.051 | 49.4 |
| `equality` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.043 | 0.060 | 0.042 | 0.059 | 49.4 |
| `equality` | `positive` | 0.10% | `RACORN1` | 0.972 | 17.314 | 19.354 | 17.313 | 19.351 | 48093.2 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.134 | 0.157 | 0.133 | 0.155 | 257.9 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.157 | 0.181 | 0.155 | 0.180 | 515.8 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.148 | 0.183 | 0.147 | 0.182 | 257.9 |
| `equality` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.148 | 0.183 | 0.147 | 0.181 | 257.9 |
| `equality` | `positive` | 0.50% | `RACORN1` | 0.910 | 13.151 | 15.881 | 13.143 | 15.878 | 41136.6 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.280 | 0.310 | 0.279 | 0.307 | 508.5 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.314 | 0.345 | 0.312 | 0.342 | 1017.0 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.298 | 0.332 | 0.296 | 0.330 | 508.5 |
| `equality` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.298 | 0.327 | 0.296 | 0.326 | 508.5 |
| `equality` | `positive` | 1.00% | `RACORN1` | 0.864 | 10.041 | 11.491 | 10.039 | 11.488 | 32778.4 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.341 | 1.446 | 1.338 | 1.443 | 2509.2 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.398 | 1.452 | 1.394 | 1.448 | 5018.5 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.361 | 1.403 | 1.359 | 1.400 | 2509.2 |
| `equality` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.357 | 1.403 | 1.355 | 1.400 | 2509.2 |
| `equality` | `positive` | 5.00% | `RACORN1` | 0.880 | 5.692 | 7.206 | 5.690 | 7.203 | 18352.5 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 2.757 | 3.264 | 2.755 | 3.252 | 5010.4 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.512 | 2.638 | 2.509 | 2.635 | 9010.4 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.999 | 2.091 | 1.996 | 2.088 | 7515.4 |
| `equality` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.776 | 2.873 | 2.773 | 2.848 | 5010.4 |
| `equality` | `positive` | 10.00% | `RACORN1` | 0.930 | 4.632 | 5.849 | 4.629 | 5.846 | 12003.7 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 6.106 | 6.742 | 6.103 | 6.738 | 12509.5 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.503 | 3.773 | 3.500 | 3.769 | 16509.5 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 6.149 | 6.545 | 6.146 | 6.542 | 20792.8 |
| `equality` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 1.000 | 4.215 | 4.331 | 4.213 | 4.328 | 21509.9 |
| `equality` | `positive` | 25.00% | `RACORN1` | 0.948 | 4.049 | 4.498 | 4.046 | 4.495 | 5894.7 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 16.404 | 21.516 | 16.401 | 21.392 | 25011.5 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 4.829 | 5.489 | 4.826 | 5.486 | 29011.5 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 7.177 | 7.971 | 7.174 | 7.968 | 30610.2 |
| `equality` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.988 | 6.180 | 8.414 | 6.177 | 8.411 | 35011.9 |
| `equality` | `positive` | 50.00% | `RACORN1` | 0.972 | 4.086 | 4.608 | 4.083 | 4.605 | 3189.1 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.026 | 0.050 | 0.026 | 0.049 | 22.0 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.040 | 0.025 | 0.040 | 22.0 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.036 | 0.049 | 0.035 | 0.048 | 22.0 |
| `equality` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.037 | 0.067 | 0.036 | 0.066 | 22.0 |
| `equality` | `adversarial` | 0.05% | `RACORN1` | 0.970 | 19.531 | 25.394 | 19.522 | 25.388 | 48103.4 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.050 | 0.075 | 0.050 | 0.073 | 49.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.050 | 0.082 | 0.050 | 0.081 | 49.7 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.060 | 0.084 | 0.060 | 0.083 | 49.7 |
| `equality` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.061 | 0.093 | 0.061 | 0.092 | 49.7 |
| `equality` | `adversarial` | 0.10% | `RACORN1` | 0.970 | 17.966 | 24.328 | 17.958 | 24.323 | 48109.0 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.257 | 0.301 | 0.256 | 0.299 | 250.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.279 | 0.323 | 0.278 | 0.321 | 500.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.283 | 0.334 | 0.282 | 0.332 | 250.0 |
| `equality` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.284 | 0.309 | 0.282 | 0.307 | 250.0 |
| `equality` | `adversarial` | 0.50% | `RACORN1` | 0.922 | 14.606 | 19.945 | 14.604 | 19.941 | 42308.9 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.573 | 0.614 | 0.571 | 0.610 | 500.5 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.610 | 0.683 | 0.608 | 0.681 | 1001.0 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.600 | 0.669 | 0.598 | 0.667 | 500.5 |
| `equality` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.601 | 0.640 | 0.599 | 0.638 | 500.5 |
| `equality` | `adversarial` | 1.00% | `RACORN1` | 0.878 | 11.487 | 16.491 | 11.481 | 16.487 | 34801.1 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.322 | 2.738 | 2.319 | 2.735 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.355 | 2.460 | 2.352 | 2.456 | 5004.2 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 2.352 | 2.591 | 2.349 | 2.587 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.323 | 2.387 | 2.320 | 2.385 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `RACORN1` | 0.894 | 8.019 | 10.103 | 8.016 | 10.100 | 19919.8 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 4.125 | 6.108 | 4.122 | 6.104 | 5004.4 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.831 | 3.954 | 3.828 | 3.946 | 9004.4 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 3.298 | 3.428 | 3.296 | 3.424 | 7506.4 |
| `equality` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 4.127 | 4.272 | 4.124 | 4.269 | 5004.4 |
| `equality` | `adversarial` | 10.00% | `RACORN1` | 0.934 | 6.840 | 8.097 | 6.837 | 8.094 | 13003.2 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 7.346 | 8.253 | 7.343 | 8.249 | 12510.1 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 4.419 | 4.612 | 4.416 | 4.598 | 16510.1 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.415 | 7.918 | 7.412 | 7.915 | 21042.0 |
| `equality` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 0.998 | 5.153 | 5.246 | 5.150 | 5.243 | 21510.3 |
| `equality` | `adversarial` | 25.00% | `RACORN1` | 0.974 | 5.050 | 5.604 | 5.047 | 5.601 | 6425.2 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 24.115 | 32.622 | 24.109 | 32.615 | 25016.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 7.263 | 7.734 | 7.259 | 7.723 | 29016.3 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 8.454 | 9.433 | 8.451 | 9.430 | 30739.5 |
| `equality` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.988 | 7.278 | 11.335 | 7.275 | 11.314 | 35017.3 |
| `equality` | `adversarial` | 50.00% | `RACORN1` | 0.972 | 4.882 | 5.520 | 4.879 | 5.462 | 3348.5 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.037 | 0.027 | 0.035 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.027 | 0.031 | 0.027 | 0.031 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.039 | 0.057 | 0.038 | 0.056 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.038 | 0.046 | 0.037 | 0.046 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `RACORN1` | 0.986 | 17.506 | 23.205 | 17.503 | 23.202 | 48114.7 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.033 | 0.042 | 0.033 | 0.041 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.033 | 0.043 | 0.032 | 0.042 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.044 | 0.055 | 0.043 | 0.054 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.043 | 0.053 | 0.043 | 0.052 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `RACORN1` | 0.996 | 17.392 | 21.347 | 17.391 | 21.345 | 48108.7 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.121 | 0.147 | 0.120 | 0.145 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.142 | 0.159 | 0.141 | 0.157 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.139 | 0.158 | 0.138 | 0.157 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.140 | 0.162 | 0.139 | 0.161 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `RACORN1` | 0.930 | 13.875 | 16.637 | 13.873 | 16.633 | 42054.1 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.263 | 0.291 | 0.261 | 0.289 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.292 | 0.322 | 0.290 | 0.320 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.286 | 0.320 | 0.285 | 0.318 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.286 | 0.325 | 0.284 | 0.323 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `RACORN1` | 0.866 | 11.366 | 16.775 | 11.363 | 16.772 | 34237.6 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.272 | 1.381 | 1.270 | 1.377 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.324 | 1.403 | 1.321 | 1.400 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.301 | 1.352 | 1.299 | 1.349 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.303 | 1.341 | 1.301 | 1.338 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `RACORN1` | 0.892 | 6.233 | 9.708 | 6.230 | 9.705 | 19445.4 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.459 | 2.602 | 2.456 | 2.597 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.203 | 2.299 | 2.200 | 2.297 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.996 | 1.661 | 1.712 | 1.658 | 1.709 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.499 | 2.538 | 2.496 | 2.535 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `RACORN1` | 0.932 | 4.625 | 5.747 | 4.623 | 5.744 | 12986.2 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 5.551 | 6.019 | 5.548 | 6.016 | 12500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 2.645 | 2.877 | 2.642 | 2.874 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 5.500 | 5.831 | 5.497 | 5.828 | 21121.0 |
| `range` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 0.996 | 3.406 | 3.529 | 3.402 | 3.522 | 21500.0 |
| `range` | `uncorrelated` | 25.00% | `RACORN1` | 0.960 | 3.129 | 3.625 | 3.122 | 3.622 | 6510.5 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 15.040 | 20.175 | 15.037 | 20.169 | 25000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.984 | 3.774 | 4.196 | 3.772 | 4.193 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 5.911 | 6.697 | 5.908 | 6.675 | 30682.8 |
| `range` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.984 | 4.913 | 5.438 | 4.911 | 5.435 | 35000.0 |
| `range` | `uncorrelated` | 50.00% | `RACORN1` | 0.970 | 3.219 | 3.711 | 3.216 | 3.708 | 3324.0 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.030 | 0.054 | 0.030 | 0.046 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.030 | 0.034 | 0.029 | 0.033 | 25.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.039 | 0.045 | 0.039 | 0.044 | 25.0 |
| `range` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.039 | 0.061 | 0.038 | 0.060 | 25.0 |
| `range` | `positive` | 0.05% | `RACORN1` | 0.968 | 18.979 | 23.424 | 18.977 | 23.413 | 48109.5 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.036 | 0.047 | 0.035 | 0.045 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.036 | 0.051 | 0.035 | 0.050 | 50.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.045 | 0.057 | 0.045 | 0.056 | 50.0 |
| `range` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.045 | 0.055 | 0.045 | 0.054 | 50.0 |
| `range` | `positive` | 0.10% | `RACORN1` | 0.966 | 19.268 | 23.311 | 19.266 | 23.307 | 48100.2 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.134 | 0.149 | 0.133 | 0.147 | 250.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.155 | 0.184 | 0.154 | 0.183 | 500.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.147 | 0.169 | 0.145 | 0.168 | 250.0 |
| `range` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.145 | 0.166 | 0.144 | 0.165 | 250.0 |
| `range` | `positive` | 0.50% | `RACORN1` | 0.928 | 15.500 | 20.493 | 15.486 | 20.490 | 41898.7 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.290 | 0.313 | 0.289 | 0.310 | 500.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.315 | 0.358 | 0.313 | 0.356 | 1000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.300 | 0.328 | 0.298 | 0.326 | 500.0 |
| `range` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.296 | 0.327 | 0.294 | 0.325 | 500.0 |
| `range` | `positive` | 1.00% | `RACORN1` | 0.888 | 11.091 | 13.650 | 11.077 | 13.647 | 34428.4 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.329 | 1.474 | 1.325 | 1.470 | 2500.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.362 | 1.401 | 1.360 | 1.398 | 5000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.343 | 1.389 | 1.341 | 1.386 | 2500.0 |
| `range` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.354 | 2.367 | 1.351 | 2.357 | 2500.0 |
| `range` | `positive` | 5.00% | `RACORN1` | 0.912 | 6.068 | 7.266 | 6.065 | 7.264 | 19269.1 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 2.561 | 2.732 | 2.558 | 2.729 | 5000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.299 | 2.432 | 2.296 | 2.429 | 9000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.720 | 1.771 | 1.717 | 1.768 | 7500.0 |
| `range` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.578 | 2.661 | 2.575 | 2.659 | 5000.0 |
| `range` | `positive` | 10.00% | `RACORN1` | 0.942 | 4.524 | 5.313 | 4.521 | 5.310 | 12704.2 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 5.685 | 6.233 | 5.681 | 6.229 | 12500.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 2.700 | 2.875 | 2.697 | 2.871 | 16500.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 5.136 | 5.554 | 5.133 | 5.550 | 20823.9 |
| `range` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 0.998 | 3.431 | 3.525 | 3.429 | 3.522 | 21500.0 |
| `range` | `positive` | 25.00% | `RACORN1` | 0.972 | 2.812 | 3.407 | 2.809 | 3.405 | 6143.4 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 14.844 | 19.151 | 14.842 | 19.146 | 25000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 3.736 | 4.162 | 3.734 | 4.159 | 29000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 5.546 | 6.095 | 5.543 | 6.093 | 30627.6 |
| `range` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.990 | 4.714 | 5.142 | 4.712 | 5.140 | 35000.0 |
| `range` | `positive` | 50.00% | `RACORN1` | 0.982 | 2.773 | 3.324 | 2.771 | 3.321 | 3219.0 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.036 | 0.027 | 0.035 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.028 | 0.038 | 0.028 | 0.038 | 25.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.038 | 0.046 | 0.037 | 0.045 | 25.0 |
| `range` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.038 | 0.044 | 0.038 | 0.044 | 25.0 |
| `range` | `adversarial` | 0.05% | `RACORN1` | 0.982 | 17.874 | 20.870 | 17.871 | 20.867 | 48101.5 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.033 | 0.042 | 0.032 | 0.040 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.034 | 0.044 | 0.033 | 0.044 | 50.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.044 | 0.063 | 0.043 | 0.062 | 50.0 |
| `range` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.043 | 0.055 | 0.043 | 0.054 | 50.0 |
| `range` | `adversarial` | 0.10% | `RACORN1` | 0.980 | 17.275 | 18.546 | 17.274 | 18.544 | 48106.5 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.121 | 0.154 | 0.120 | 0.152 | 250.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.143 | 0.159 | 0.141 | 0.157 | 500.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.140 | 0.169 | 0.139 | 0.167 | 250.0 |
| `range` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.139 | 0.177 | 0.138 | 0.173 | 250.0 |
| `range` | `adversarial` | 0.50% | `RACORN1` | 0.938 | 13.861 | 15.169 | 13.859 | 15.167 | 42062.5 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.266 | 0.293 | 0.264 | 0.290 | 500.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.295 | 0.332 | 0.293 | 0.328 | 1000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.292 | 0.336 | 0.290 | 0.334 | 500.0 |
| `range` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.292 | 0.359 | 0.290 | 0.356 | 500.0 |
| `range` | `adversarial` | 1.00% | `RACORN1` | 0.896 | 10.938 | 14.470 | 10.935 | 14.467 | 34577.2 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.276 | 1.389 | 1.274 | 1.386 | 2500.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.326 | 1.378 | 1.323 | 1.375 | 5000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.308 | 1.340 | 1.305 | 1.337 | 2500.0 |
| `range` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.315 | 1.361 | 1.312 | 1.358 | 2500.0 |
| `range` | `adversarial` | 5.00% | `RACORN1` | 0.864 | 6.177 | 9.456 | 6.174 | 9.453 | 19613.7 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.474 | 2.613 | 2.471 | 2.610 | 5000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.213 | 2.321 | 2.210 | 2.317 | 9000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.671 | 1.716 | 1.668 | 1.713 | 7500.0 |
| `range` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.509 | 2.548 | 2.506 | 2.544 | 5000.0 |
| `range` | `adversarial` | 10.00% | `RACORN1` | 0.874 | 5.052 | 6.844 | 5.049 | 6.841 | 13130.1 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 5.571 | 6.559 | 5.569 | 6.554 | 12500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.994 | 2.657 | 2.863 | 2.653 | 2.860 | 16500.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 5.245 | 5.662 | 5.242 | 5.658 | 20860.9 |
| `range` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 0.994 | 3.380 | 3.477 | 3.377 | 3.474 | 21500.0 |
| `range` | `adversarial` | 25.00% | `RACORN1` | 0.922 | 3.042 | 3.803 | 3.039 | 3.800 | 6708.1 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 14.682 | 18.136 | 14.680 | 18.131 | 25000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.988 | 3.749 | 4.167 | 3.747 | 4.165 | 29000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 5.929 | 8.233 | 5.927 | 8.229 | 30802.2 |
| `range` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.988 | 4.573 | 5.065 | 4.570 | 4.917 | 35000.0 |
| `range` | `adversarial` | 50.00% | `RACORN1` | 0.968 | 2.827 | 3.607 | 2.824 | 3.605 | 3533.6 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.039 | 0.049 | 0.038 | 0.048 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.039 | 0.050 | 0.038 | 0.049 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.050 | 0.062 | 0.050 | 0.061 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.050 | 0.062 | 0.050 | 0.061 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `RACORN1` | 0.992 | 17.256 | 20.674 | 17.254 | 20.671 | 48116.8 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.054 | 0.069 | 0.053 | 0.067 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.052 | 0.077 | 0.052 | 0.076 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.064 | 0.076 | 0.063 | 0.075 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.064 | 0.080 | 0.063 | 0.079 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `RACORN1` | 0.994 | 17.253 | 20.802 | 17.251 | 20.798 | 48111.2 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.166 | 0.208 | 0.165 | 0.207 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.183 | 0.203 | 0.182 | 0.202 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.180 | 0.199 | 0.179 | 0.198 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.181 | 0.203 | 0.180 | 0.201 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `RACORN1` | 0.928 | 13.725 | 17.771 | 13.723 | 17.768 | 42310.4 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.486 | 0.538 | 0.484 | 0.530 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.519 | 0.571 | 0.517 | 0.568 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.511 | 0.549 | 0.508 | 0.546 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.508 | 0.556 | 0.505 | 0.553 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `RACORN1` | 0.852 | 8.874 | 11.267 | 8.866 | 11.264 | 29831.7 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.728 | 1.856 | 1.725 | 1.852 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.787 | 1.861 | 1.785 | 1.858 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.776 | 1.940 | 1.774 | 1.937 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.791 | 1.933 | 1.788 | 1.930 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `RACORN1` | 0.872 | 7.368 | 9.449 | 7.364 | 9.446 | 20001.0 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 3.654 | 3.730 | 3.651 | 3.725 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.300 | 3.477 | 3.297 | 3.474 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.765 | 2.889 | 2.762 | 2.885 | 7728.2 |
| `compound` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.650 | 3.765 | 3.646 | 3.761 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `RACORN1` | 0.928 | 5.896 | 8.181 | 5.893 | 8.178 | 12744.5 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 5.776 | 6.029 | 5.772 | 6.019 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.552 | 4.924 | 4.548 | 4.920 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.395 | 4.494 | 4.391 | 4.490 | 11423.4 |
| `compound` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 1.000 | 5.719 | 5.887 | 5.715 | 5.883 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `RACORN1` | 0.942 | 6.138 | 6.958 | 6.135 | 6.955 | 9754.7 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 10.943 | 17.587 | 10.940 | 17.574 | 17190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.994 | 6.213 | 7.220 | 6.210 | 7.210 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 8.636 | 9.577 | 8.632 | 9.157 | 24353.9 |
| `compound` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.994 | 6.941 | 8.670 | 6.938 | 8.667 | 26565.1 |
| `compound` | `uncorrelated` | 50.00% | `RACORN1` | 0.964 | 6.250 | 6.804 | 6.247 | 6.801 | 4815.8 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.053 | 0.064 | 0.052 | 0.061 | 28.6 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.052 | 0.069 | 0.052 | 0.069 | 28.6 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.062 | 0.069 | 0.062 | 0.069 | 28.6 |
| `compound` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.063 | 0.070 | 0.062 | 0.069 | 28.6 |
| `compound` | `positive` | 0.05% | `RACORN1` | 0.950 | 17.293 | 20.879 | 17.291 | 20.876 | 48110.6 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.071 | 0.088 | 0.071 | 0.087 | 58.5 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.075 | 0.112 | 0.074 | 0.111 | 65.5 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.082 | 0.108 | 0.081 | 0.107 | 58.5 |
| `compound` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.085 | 0.100 | 0.084 | 0.099 | 58.5 |
| `compound` | `positive` | 0.10% | `RACORN1` | 0.964 | 17.279 | 19.000 | 17.269 | 18.997 | 48110.9 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.282 | 0.541 | 0.281 | 0.539 | 259.8 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.303 | 0.513 | 0.302 | 0.510 | 519.6 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.297 | 0.506 | 0.295 | 0.503 | 259.8 |
| `compound` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.294 | 0.492 | 0.292 | 0.490 | 259.8 |
| `compound` | `positive` | 0.50% | `RACORN1` | 0.916 | 14.418 | 16.706 | 14.416 | 16.703 | 42167.1 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.556 | 0.767 | 0.553 | 0.765 | 465.0 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.578 | 0.739 | 0.576 | 0.736 | 930.1 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.578 | 0.721 | 0.576 | 0.719 | 465.0 |
| `compound` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.574 | 0.722 | 0.572 | 0.719 | 465.0 |
| `compound` | `positive` | 1.00% | `RACORN1` | 0.880 | 11.640 | 16.666 | 11.625 | 16.662 | 35590.6 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 2.695 | 3.040 | 2.693 | 3.037 | 2737.7 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.731 | 3.038 | 2.728 | 3.036 | 5475.4 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 2.733 | 3.036 | 2.730 | 3.033 | 2737.7 |
| `compound` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.722 | 3.020 | 2.718 | 3.017 | 2737.7 |
| `compound` | `positive` | 5.00% | `RACORN1` | 0.898 | 7.274 | 8.718 | 7.272 | 8.715 | 18822.4 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 5.236 | 5.862 | 5.233 | 5.858 | 7105.7 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.243 | 4.422 | 4.240 | 4.419 | 11105.7 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 4.079 | 4.364 | 4.077 | 4.361 | 10658.2 |
| `compound` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 5.267 | 5.818 | 5.263 | 5.815 | 7105.7 |
| `compound` | `positive` | 10.00% | `RACORN1` | 0.938 | 5.625 | 6.436 | 5.622 | 6.433 | 10090.2 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 30.271 | 40.713 | 30.265 | 40.695 | 28932.4 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.994 | 7.628 | 10.764 | 7.626 | 10.760 | 32932.4 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 9.873 | 11.016 | 9.870 | 11.013 | 34150.0 |
| `compound` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 0.990 | 8.842 | 12.741 | 8.840 | 12.736 | 39246.5 |
| `compound` | `positive` | 25.00% | `RACORN1` | 0.980 | 7.749 | 9.162 | 7.743 | 9.154 | 2823.7 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 48.092 | 62.422 | 48.079 | 62.276 | 48342.6 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 10.302 | 11.158 | 10.299 | 11.155 | 52342.6 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.998 | 12.204 | 13.200 | 12.200 | 13.196 | 52466.7 |
| `compound` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.980 | 12.366 | 13.078 | 12.361 | 13.073 | 58840.5 |
| `compound` | `positive` | 50.00% | `RACORN1` | 0.966 | 8.348 | 8.773 | 8.343 | 8.768 | 1949.2 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.040 | 0.052 | 0.040 | 0.050 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.039 | 0.046 | 0.039 | 0.045 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.051 | 0.067 | 0.050 | 0.067 | 29.0 |
| `compound` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.051 | 0.072 | 0.051 | 0.072 | 29.0 |
| `compound` | `adversarial` | 0.05% | `RACORN1` | 0.988 | 17.285 | 20.371 | 17.283 | 20.368 | 48109.4 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.055 | 0.074 | 0.055 | 0.069 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.052 | 0.059 | 0.051 | 0.058 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.065 | 0.089 | 0.065 | 0.088 | 58.0 |
| `compound` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.063 | 0.088 | 0.062 | 0.081 | 58.0 |
| `compound` | `adversarial` | 0.10% | `RACORN1` | 0.974 | 18.219 | 23.891 | 18.217 | 23.882 | 48098.6 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.176 | 0.244 | 0.175 | 0.242 | 243.0 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.194 | 0.250 | 0.193 | 0.248 | 486.0 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.186 | 0.244 | 0.185 | 0.242 | 243.0 |
| `compound` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.192 | 0.244 | 0.190 | 0.242 | 243.0 |
| `compound` | `adversarial` | 0.50% | `RACORN1` | 0.930 | 14.559 | 18.516 | 14.556 | 18.512 | 42614.1 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.342 | 0.423 | 0.341 | 0.414 | 442.8 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.363 | 0.414 | 0.361 | 0.412 | 885.5 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.364 | 0.400 | 0.362 | 0.399 | 442.8 |
| `compound` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.362 | 0.421 | 0.360 | 0.419 | 442.8 |
| `compound` | `adversarial` | 1.00% | `RACORN1` | 0.888 | 11.991 | 16.056 | 11.981 | 16.053 | 36124.3 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.773 | 1.921 | 1.770 | 1.916 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.824 | 1.954 | 1.821 | 1.950 | 4485.5 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.788 | 1.893 | 1.785 | 1.890 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.784 | 1.870 | 1.781 | 1.867 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `RACORN1` | 0.850 | 7.622 | 10.489 | 7.620 | 10.478 | 21001.6 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 3.500 | 3.790 | 3.497 | 3.785 | 4482.6 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.376 | 3.507 | 3.372 | 3.503 | 8462.9 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.762 | 3.246 | 2.760 | 3.243 | 6612.0 |
| `compound` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.530 | 3.745 | 3.527 | 3.741 | 4482.6 |
| `compound` | `adversarial` | 10.00% | `RACORN1` | 0.876 | 6.884 | 9.725 | 6.881 | 9.721 | 14311.4 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 5.588 | 6.452 | 5.586 | 6.444 | 8057.6 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.326 | 4.442 | 4.323 | 4.438 | 12057.6 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.310 | 6.757 | 4.306 | 6.753 | 12527.3 |
| `compound` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 1.000 | 5.593 | 5.815 | 5.589 | 5.812 | 9282.2 |
| `compound` | `adversarial` | 25.00% | `RACORN1` | 0.912 | 5.811 | 7.264 | 5.808 | 7.260 | 9445.0 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 12.097 | 22.561 | 12.094 | 22.557 | 19587.7 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.984 | 6.113 | 6.884 | 6.110 | 6.881 | 23587.7 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.998 | 8.630 | 9.644 | 8.619 | 9.641 | 26396.0 |
| `compound` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.984 | 7.290 | 9.853 | 7.287 | 9.847 | 29154.3 |
| `compound` | `adversarial` | 50.00% | `RACORN1` | 0.948 | 7.592 | 8.778 | 7.588 | 8.772 | 4553.7 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 33/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 39/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 0/72 cells below 0.98 recall (worst 0.980).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 25/72 cells; ≤ UpfrontQuantExactSIMD p50 in 35/72 cells; 0/72 cells below 0.98 recall (worst 0.996).
- `QuantGraphBudgetHNSW`: ≤ ExactSIMD p50 in 18/72 cells; ≤ UpfrontQuantExactSIMD p50 in 25/72 cells; 0/72 cells below 0.98 recall (worst 0.980).
- `RACORN1`: ≤ ExactSIMD p50 in 16/72 cells; ≤ UpfrontQuantExactSIMD p50 in 8/72 cells; 63/72 cells below 0.98 recall (worst 0.850).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4237258 |
| `fp32_vectors` | 76800268 | 71129485 |
| `roaring_predicate_index` | 1968224 | 1315681 |
| `quant_1bit_sidecar` | 2400266 | 2400978 |
| `anchor_atlas` | 0 | 0 |
| `ivf_lists` | 0 | 0 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 78768492 | 72445166 | 0.711 | 0.961 | 1.026 | 1.018 |
| `UpfrontQuantExactSIMD` | 81168758 | 74846144 | 0.733 | 0.993 | 1.057 | 1.052 |
| `BudgetQuantHNSW` | 115170508 | 79083402 | 1.039 | 1.049 | 1.500 | 1.112 |
| `QuantGraphBudgetHNSW` | 115170508 | 79083402 | 1.039 | 1.049 | 1.500 | 1.112 |
| `RACORN1` | 112770242 | 76682424 | 1.018 | 1.017 | 1.468 | 1.078 |

### UpfrontQuantExactSIMD rerank sweep (equality / uncorrelated)

| Selectivity | rerank_k | Recall@10 | p50 ms | p99 ms | CPU p50 ms |
|---:|---:|---:|---:|---:|---:|
| 0.05% | 4000 | 1.000 | 0.028 | 0.060 | 0.028 |
| 0.05% | 8000 | 1.000 | 0.027 | 0.034 | 0.026 |
| 0.05% | 16000 | 1.000 | 0.026 | 0.032 | 0.025 |
| 0.10% | 4000 | 1.000 | 0.038 | 0.082 | 0.037 |
| 0.10% | 8000 | 1.000 | 0.035 | 0.057 | 0.035 |
| 0.10% | 16000 | 1.000 | 0.034 | 0.058 | 0.033 |
| 0.50% | 4000 | 1.000 | 0.155 | 0.212 | 0.154 |
| 0.50% | 8000 | 1.000 | 0.148 | 0.175 | 0.146 |
| 0.50% | 16000 | 1.000 | 0.138 | 0.163 | 0.137 |
| 1.00% | 4000 | 1.000 | 0.331 | 0.398 | 0.329 |
| 1.00% | 8000 | 1.000 | 0.314 | 0.344 | 0.312 |
| 1.00% | 16000 | 1.000 | 0.304 | 0.339 | 0.302 |
| 5.00% | 4000 | 1.000 | 1.553 | 1.682 | 1.550 |
| 5.00% | 8000 | 1.000 | 1.516 | 1.563 | 1.513 |
| 5.00% | 16000 | 1.000 | 1.512 | 1.539 | 1.509 |
| 10.00% | 4000 | 1.000 | 2.593 | 2.891 | 2.591 |
| 10.00% | 8000 | 1.000 | 2.894 | 2.967 | 2.891 |
| 10.00% | 16000 | 1.000 | 2.911 | 2.997 | 2.908 |
| 25.00% | 4000 | 0.998 | 4.805 | 5.244 | 4.803 |
| 25.00% | 8000 | 1.000 | 6.426 | 6.589 | 6.425 |
| 25.00% | 16000 | 1.000 | 8.245 | 8.522 | 8.243 |
| 50.00% | 4000 | 0.988 | 4.699 | 5.778 | 4.697 |
| 50.00% | 8000 | 1.000 | 6.695 | 8.425 | 6.692 |
| 50.00% | 16000 | 1.000 | 12.374 | 24.608 | 12.370 |

Primary apples-to-apples comparison stays at top-`4k`. `8k`/`16k` rows are a diagnostic of 1-bit ranking quality.

## Scaling `hard_intrinsic` N=100000

## Dataset `hard_intrinsic`

Measured on **N=100000**, **D=384**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **158.29s**, build CPU **158.26s**. Sidecar build wall/CPU **0.44s / 0.44s**. Unfiltered Recall@10 = **0.9533**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.505`, `alpha_lat=0.166`. QuantGraph `r_hw=16.000`, `alpha_lat=0.080`, FP32 floor=True.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 11.546 | 15.096 | 11.542 | 15.191 | 11.675 | 11984.4 | 157609344 | 2.318 |
| `UpfrontQuantExactSIMD` | 0.998 | 0.980 | 3.959 | 4.435 | 3.956 | 4.431 | 3.981 | 14189.4 | 162409344 | 2.388 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 4.759 | 5.418 | 4.757 | 5.403 | 4.797 | 14436.5 | 230425760 | 1.130 |
| `QuantGraphBudgetHNSW` | 0.998 | 0.980 | 4.553 | 4.920 | 4.545 | 4.916 | 4.538 | 15683.9 | 230425760 | 1.130 |
| `RACORN1` | 0.889 | 0.663 | 25.426 | 31.907 | 25.416 | 31.897 | 25.664 | 40163.0 | 225609344 | 1.059 |

Plain HNSW graph **68000000 bytes**, FP32 vectors **153600000 bytes**, 1-bit sidecar **4800000 bytes**, predicate index **4009344 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.044 | 0.056 | 0.043 | 8.575 | 55.1 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.041 | 0.093 | 0.040 | 0.092 | 57.3 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.074 | 0.106 | 0.073 | 0.095 | 55.1 |
| `equality` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.048 | 0.069 | 0.047 | 0.068 | 55.1 |
| `equality` | `uncorrelated` | 0.05% | `RACORN1` | 0.953 | 53.111 | 83.139 | 53.096 | 83.125 | 93206.0 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.067 | 0.075 | 0.066 | 0.074 | 106.5 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.074 | 0.089 | 0.073 | 0.088 | 212.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.069 | 0.085 | 0.069 | 0.084 | 106.5 |
| `equality` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.070 | 0.078 | 0.069 | 0.077 | 106.5 |
| `equality` | `uncorrelated` | 0.10% | `RACORN1` | 0.920 | 51.893 | 60.676 | 51.881 | 60.648 | 93010.6 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.340 | 0.388 | 0.338 | 0.384 | 505.3 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.347 | 0.427 | 0.345 | 0.423 | 1010.6 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.329 | 0.355 | 0.327 | 0.353 | 505.3 |
| `equality` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.331 | 0.379 | 0.329 | 0.376 | 505.3 |
| `equality` | `uncorrelated` | 0.50% | `RACORN1` | 0.777 | 21.038 | 30.398 | 21.035 | 30.393 | 55873.9 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.690 | 0.756 | 0.687 | 0.752 | 1004.9 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.685 | 0.749 | 0.682 | 0.745 | 2009.8 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.647 | 0.778 | 0.643 | 0.774 | 1004.9 |
| `equality` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.638 | 0.702 | 0.636 | 0.688 | 1004.9 |
| `equality` | `uncorrelated` | 1.00% | `RACORN1` | 0.757 | 15.968 | 22.181 | 15.960 | 22.169 | 40927.0 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 3.556 | 4.186 | 3.553 | 4.175 | 5005.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 3.272 | 3.515 | 3.269 | 3.502 | 9005.5 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.997 | 2.904 | 4.914 | 2.901 | 4.872 | 7508.0 |
| `equality` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.562 | 3.723 | 3.559 | 3.720 | 5005.5 |
| `equality` | `uncorrelated` | 5.00% | `RACORN1` | 0.910 | 9.460 | 11.723 | 9.457 | 11.720 | 20695.7 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 6.862 | 8.491 | 6.858 | 8.174 | 10004.2 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 4.879 | 6.034 | 4.876 | 6.028 | 14004.2 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 5.754 | 7.400 | 5.750 | 7.396 | 15509.7 |
| `equality` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 0.993 | 5.565 | 7.289 | 5.561 | 7.284 | 18804.2 |
| `equality` | `uncorrelated` | 10.00% | `RACORN1` | 0.937 | 8.300 | 10.021 | 8.297 | 10.017 | 12626.2 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 19.508 | 22.927 | 19.502 | 22.913 | 25004.5 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 7.703 | 8.424 | 7.701 | 8.421 | 29004.5 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 10.759 | 12.447 | 10.756 | 12.444 | 31889.5 |
| `equality` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 1.000 | 9.048 | 9.732 | 9.041 | 9.728 | 35004.5 |
| `equality` | `uncorrelated` | 25.00% | `RACORN1` | 0.970 | 8.827 | 9.677 | 8.822 | 9.673 | 4198.0 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 49.936 | 80.243 | 49.930 | 80.055 | 50004.3 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 13.566 | 14.917 | 13.563 | 14.914 | 54004.3 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.993 | 17.487 | 27.268 | 17.483 | 27.260 | 55068.4 |
| `equality` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.990 | 17.778 | 18.638 | 17.772 | 18.617 | 61166.7 |
| `equality` | `uncorrelated` | 50.00% | `RACORN1` | 0.970 | 12.463 | 13.831 | 12.459 | 13.827 | 2101.0 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.036 | 0.048 | 0.036 | 0.047 | 50.8 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.036 | 0.048 | 0.036 | 0.047 | 50.8 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.047 | 0.058 | 0.046 | 0.058 | 50.8 |
| `equality` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.045 | 0.054 | 0.044 | 0.054 | 50.8 |
| `equality` | `positive` | 0.05% | `RACORN1` | 0.903 | 52.284 | 66.011 | 52.275 | 65.957 | 93180.4 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.060 | 0.072 | 0.060 | 0.072 | 108.0 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.071 | 0.117 | 0.071 | 0.116 | 216.0 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.070 | 0.080 | 0.069 | 0.079 | 108.0 |
| `equality` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.068 | 0.081 | 0.068 | 0.081 | 108.0 |
| `equality` | `positive` | 0.10% | `RACORN1` | 0.927 | 50.963 | 62.974 | 50.924 | 62.919 | 92882.3 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.317 | 0.372 | 0.315 | 0.369 | 508.1 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.330 | 0.369 | 0.328 | 0.366 | 1016.3 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.317 | 0.359 | 0.314 | 0.356 | 508.1 |
| `equality` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.313 | 0.351 | 0.310 | 0.349 | 508.1 |
| `equality` | `positive` | 0.50% | `RACORN1` | 0.790 | 19.876 | 23.308 | 19.873 | 23.305 | 52970.3 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.615 | 0.661 | 0.612 | 0.659 | 1008.6 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.637 | 0.672 | 0.634 | 0.668 | 2017.1 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.610 | 0.627 | 0.607 | 0.624 | 1008.6 |
| `equality` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.613 | 0.653 | 0.611 | 0.650 | 1008.6 |
| `equality` | `positive` | 1.00% | `RACORN1` | 0.790 | 13.217 | 18.488 | 13.214 | 18.471 | 37862.1 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 3.256 | 3.552 | 3.253 | 3.547 | 5007.1 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.950 | 3.063 | 2.947 | 3.052 | 9007.1 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 0.997 | 2.387 | 2.603 | 2.384 | 2.482 | 7510.4 |
| `equality` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.195 | 3.248 | 3.185 | 3.246 | 5007.1 |
| `equality` | `positive` | 5.00% | `RACORN1` | 0.907 | 8.654 | 12.017 | 8.651 | 12.013 | 20154.4 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 6.810 | 7.232 | 6.807 | 7.229 | 10010.0 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.674 | 4.858 | 4.670 | 4.854 | 14010.0 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 5.792 | 6.078 | 5.788 | 6.074 | 15506.8 |
| `equality` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 5.502 | 5.694 | 5.498 | 5.689 | 18810.4 |
| `equality` | `positive` | 10.00% | `RACORN1` | 0.960 | 7.894 | 9.347 | 7.885 | 9.343 | 11309.4 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 19.662 | 24.007 | 19.659 | 24.000 | 25006.9 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 8.393 | 8.936 | 8.389 | 8.932 | 29006.9 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 11.297 | 12.772 | 11.294 | 12.769 | 31583.8 |
| `equality` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 0.997 | 13.444 | 14.575 | 13.429 | 14.556 | 35006.9 |
| `equality` | `positive` | 25.00% | `RACORN1` | 0.973 | 11.029 | 12.892 | 11.024 | 12.887 | 3649.9 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 55.893 | 85.212 | 55.880 | 85.032 | 50011.2 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.997 | 12.746 | 13.405 | 12.742 | 13.394 | 54011.2 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 15.536 | 16.378 | 15.532 | 16.369 | 55017.3 |
| `equality` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.997 | 14.792 | 15.586 | 14.784 | 15.582 | 61041.1 |
| `equality` | `positive` | 50.00% | `RACORN1` | 0.963 | 9.744 | 10.522 | 9.741 | 10.510 | 1945.2 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.055 | 0.068 | 0.054 | 0.065 | 49.3 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.056 | 0.059 | 0.055 | 0.058 | 49.3 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.066 | 0.099 | 0.066 | 0.097 | 49.3 |
| `equality` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.066 | 0.091 | 0.065 | 0.090 | 49.3 |
| `equality` | `adversarial` | 0.05% | `RACORN1` | 0.943 | 46.813 | 58.903 | 46.809 | 58.885 | 93230.0 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.100 | 0.122 | 0.099 | 0.121 | 100.5 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.112 | 0.124 | 0.112 | 0.124 | 200.9 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.115 | 0.150 | 0.114 | 0.148 | 100.5 |
| `equality` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.113 | 0.127 | 0.112 | 0.126 | 100.5 |
| `equality` | `adversarial` | 0.10% | `RACORN1` | 0.950 | 51.218 | 67.937 | 51.214 | 67.916 | 93200.1 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.629 | 0.688 | 0.626 | 0.685 | 500.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.657 | 0.688 | 0.655 | 0.685 | 1000.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.656 | 0.699 | 0.654 | 0.696 | 500.0 |
| `equality` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.652 | 0.724 | 0.649 | 0.722 | 500.0 |
| `equality` | `adversarial` | 0.50% | `RACORN1` | 0.807 | 25.690 | 36.686 | 25.682 | 36.683 | 57063.6 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 1.207 | 1.255 | 1.204 | 1.252 | 1000.6 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.241 | 1.302 | 1.238 | 1.299 | 2001.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.219 | 1.276 | 1.216 | 1.272 | 1000.6 |
| `equality` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.235 | 1.281 | 1.229 | 1.278 | 1000.6 |
| `equality` | `adversarial` | 1.00% | `RACORN1` | 0.740 | 16.177 | 25.018 | 16.168 | 25.014 | 41406.8 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 5.280 | 5.428 | 5.277 | 5.424 | 5002.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 5.026 | 5.364 | 5.023 | 5.360 | 9002.1 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.997 | 4.484 | 4.591 | 4.482 | 4.587 | 7502.9 |
| `equality` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 5.293 | 5.349 | 5.290 | 5.346 | 5002.1 |
| `equality` | `adversarial` | 5.00% | `RACORN1` | 0.883 | 13.150 | 15.292 | 13.147 | 15.280 | 20672.2 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 9.169 | 9.635 | 9.165 | 9.594 | 10004.5 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 7.081 | 7.245 | 7.072 | 7.242 | 14004.5 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 8.379 | 8.682 | 8.375 | 8.679 | 15512.4 |
| `equality` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 7.943 | 8.140 | 7.939 | 8.135 | 18804.5 |
| `equality` | `adversarial` | 10.00% | `RACORN1` | 0.960 | 11.729 | 13.317 | 11.719 | 13.314 | 12352.3 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 25.584 | 31.819 | 25.581 | 31.809 | 25011.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 11.787 | 12.514 | 11.776 | 12.510 | 29011.7 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 16.110 | 20.386 | 16.106 | 20.381 | 31880.8 |
| `equality` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 0.990 | 12.346 | 13.113 | 12.342 | 13.109 | 35012.5 |
| `equality` | `adversarial` | 25.00% | `RACORN1` | 0.970 | 11.709 | 15.553 | 11.706 | 15.547 | 4314.7 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 63.070 | 97.287 | 63.056 | 97.017 | 50002.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.997 | 15.380 | 16.219 | 15.376 | 16.204 | 54002.3 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 17.388 | 18.739 | 17.384 | 18.735 | 55056.1 |
| `equality` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.997 | 16.598 | 17.786 | 16.534 | 17.781 | 61128.4 |
| `equality` | `adversarial` | 50.00% | `RACORN1` | 0.973 | 12.112 | 12.724 | 12.108 | 12.720 | 2053.3 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.034 | 0.065 | 0.034 | 0.062 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.035 | 0.043 | 0.034 | 0.042 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.046 | 0.052 | 0.045 | 0.051 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.047 | 0.056 | 0.046 | 0.055 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `RACORN1` | 0.930 | 53.380 | 70.470 | 53.371 | 70.456 | 93175.8 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.053 | 0.066 | 0.052 | 0.064 | 100.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.064 | 0.074 | 0.063 | 0.073 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.066 | 0.075 | 0.066 | 0.074 | 100.0 |
| `range` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.066 | 0.073 | 0.066 | 0.072 | 100.0 |
| `range` | `uncorrelated` | 0.10% | `RACORN1` | 0.940 | 55.811 | 73.423 | 55.807 | 73.376 | 93231.1 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.262 | 0.335 | 0.260 | 0.328 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.294 | 0.337 | 0.292 | 0.335 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.295 | 0.320 | 0.293 | 0.318 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.290 | 0.344 | 0.288 | 0.341 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `RACORN1` | 0.803 | 25.793 | 34.412 | 25.789 | 34.404 | 57204.5 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.533 | 0.571 | 0.531 | 0.568 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.572 | 0.624 | 0.570 | 0.621 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.560 | 0.603 | 0.558 | 0.600 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.563 | 0.590 | 0.560 | 0.587 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `RACORN1` | 0.703 | 17.426 | 23.759 | 17.423 | 23.755 | 40990.1 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 2.506 | 2.800 | 2.503 | 2.796 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.263 | 2.373 | 2.261 | 2.370 | 9000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 1.730 | 1.778 | 1.727 | 1.774 | 7500.0 |
| `range` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.537 | 2.564 | 2.535 | 2.561 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `RACORN1` | 0.930 | 9.927 | 12.768 | 9.899 | 12.766 | 21217.2 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 4.928 | 5.670 | 4.924 | 5.665 | 10000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 2.835 | 3.186 | 2.831 | 3.182 | 14000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 4.043 | 4.183 | 4.041 | 4.179 | 15497.4 |
| `range` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 0.997 | 3.589 | 3.883 | 3.586 | 3.879 | 18800.0 |
| `range` | `uncorrelated` | 10.00% | `RACORN1` | 0.953 | 6.464 | 7.626 | 6.460 | 7.623 | 12220.2 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 15.753 | 21.258 | 15.750 | 21.217 | 25000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 4.255 | 4.735 | 4.231 | 4.732 | 29000.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.832 | 9.273 | 7.829 | 8.858 | 31856.2 |
| `range` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 0.993 | 5.487 | 6.434 | 5.484 | 6.431 | 35000.0 |
| `range` | `uncorrelated` | 25.00% | `RACORN1` | 0.973 | 4.209 | 5.101 | 4.206 | 5.078 | 3990.0 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 43.885 | 50.113 | 43.880 | 49.981 | 50000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.993 | 7.346 | 7.770 | 7.341 | 7.765 | 54000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.997 | 9.894 | 11.003 | 9.890 | 10.998 | 55048.9 |
| `range` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.993 | 9.228 | 9.830 | 9.219 | 9.826 | 61154.0 |
| `range` | `uncorrelated` | 50.00% | `RACORN1` | 0.957 | 5.243 | 5.765 | 5.238 | 5.760 | 2023.5 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.039 | 0.049 | 0.039 | 0.047 | 50.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.038 | 0.043 | 0.038 | 0.042 | 50.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.054 | 0.048 | 0.053 | 50.0 |
| `range` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.049 | 0.062 | 0.048 | 0.061 | 50.0 |
| `range` | `positive` | 0.05% | `RACORN1` | 0.943 | 70.030 | 76.058 | 69.945 | 76.054 | 93208.3 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.061 | 0.071 | 0.061 | 0.069 | 100.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.073 | 0.079 | 0.072 | 0.079 | 200.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.071 | 0.090 | 0.070 | 0.090 | 100.0 |
| `range` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.070 | 0.086 | 0.069 | 0.085 | 100.0 |
| `range` | `positive` | 0.10% | `RACORN1` | 0.930 | 64.961 | 69.990 | 64.948 | 69.984 | 93206.4 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.313 | 0.333 | 0.311 | 0.331 | 500.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.330 | 0.360 | 0.328 | 0.358 | 1000.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.312 | 0.358 | 0.310 | 0.356 | 500.0 |
| `range` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.311 | 0.344 | 0.309 | 0.343 | 500.0 |
| `range` | `positive` | 0.50% | `RACORN1` | 0.790 | 30.814 | 40.867 | 30.811 | 40.864 | 55454.9 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.611 | 0.646 | 0.608 | 0.643 | 1000.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.633 | 0.651 | 0.630 | 0.648 | 2000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.601 | 0.632 | 0.598 | 0.629 | 1000.0 |
| `range` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.589 | 0.617 | 0.586 | 0.615 | 1000.0 |
| `range` | `positive` | 1.00% | `RACORN1` | 0.807 | 19.728 | 25.400 | 19.725 | 25.397 | 39083.9 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 2.801 | 2.917 | 2.797 | 2.913 | 5000.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.507 | 2.637 | 2.504 | 2.635 | 9000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.855 | 1.955 | 1.853 | 1.952 | 7500.0 |
| `range` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.767 | 2.888 | 2.764 | 2.882 | 5000.0 |
| `range` | `positive` | 5.00% | `RACORN1` | 0.943 | 9.473 | 11.872 | 9.464 | 11.870 | 20222.5 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 5.265 | 5.636 | 5.257 | 5.632 | 10000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.045 | 3.502 | 3.039 | 3.498 | 14000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 4.272 | 4.527 | 4.269 | 4.524 | 15495.2 |
| `range` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.795 | 3.960 | 3.792 | 3.957 | 18800.0 |
| `range` | `positive` | 10.00% | `RACORN1` | 0.967 | 6.193 | 7.834 | 6.190 | 7.832 | 11162.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 17.335 | 22.840 | 17.328 | 22.834 | 25000.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.750 | 5.106 | 4.748 | 5.104 | 29000.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.659 | 8.644 | 7.656 | 8.641 | 31482.5 |
| `range` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 1.000 | 5.622 | 6.211 | 5.620 | 6.208 | 35000.0 |
| `range` | `positive` | 25.00% | `RACORN1` | 0.977 | 3.995 | 5.037 | 3.992 | 5.034 | 3468.0 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 42.951 | 78.892 | 42.946 | 78.727 | 50000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 6.628 | 7.229 | 6.624 | 7.199 | 54000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 9.374 | 10.539 | 9.369 | 10.534 | 54947.4 |
| `range` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.990 | 8.986 | 9.862 | 8.982 | 9.858 | 60912.1 |
| `range` | `positive` | 50.00% | `RACORN1` | 0.970 | 5.213 | 5.938 | 5.209 | 5.934 | 1919.9 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.035 | 0.051 | 0.034 | 0.050 | 50.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.036 | 0.042 | 0.035 | 0.041 | 50.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.046 | 0.065 | 0.046 | 0.065 | 50.0 |
| `range` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.048 | 0.062 | 0.047 | 0.061 | 50.0 |
| `range` | `adversarial` | 0.05% | `RACORN1` | 0.943 | 64.436 | 72.950 | 64.271 | 72.944 | 93167.1 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.054 | 0.068 | 0.054 | 0.067 | 100.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.066 | 0.081 | 0.066 | 0.080 | 200.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.067 | 0.077 | 0.067 | 0.076 | 100.0 |
| `range` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.066 | 0.073 | 0.066 | 0.072 | 100.0 |
| `range` | `adversarial` | 0.10% | `RACORN1` | 0.953 | 59.833 | 69.478 | 59.829 | 69.471 | 93177.1 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.277 | 0.342 | 0.274 | 0.337 | 500.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.307 | 0.342 | 0.305 | 0.339 | 1000.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.302 | 0.335 | 0.300 | 0.333 | 500.0 |
| `range` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.304 | 0.342 | 0.301 | 0.340 | 500.0 |
| `range` | `adversarial` | 0.50% | `RACORN1` | 0.783 | 28.730 | 42.818 | 28.727 | 42.815 | 57868.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.551 | 0.606 | 0.548 | 0.602 | 1000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.594 | 0.640 | 0.591 | 0.637 | 2000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.578 | 0.889 | 0.576 | 0.661 | 1000.0 |
| `range` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.578 | 0.647 | 0.576 | 0.644 | 1000.0 |
| `range` | `adversarial` | 1.00% | `RACORN1` | 0.663 | 19.461 | 35.008 | 19.452 | 35.003 | 41891.7 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.540 | 2.765 | 2.537 | 2.762 | 5000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.297 | 2.353 | 2.295 | 2.350 | 9000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.990 | 1.742 | 1.795 | 1.739 | 1.792 | 7500.0 |
| `range` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.577 | 2.633 | 2.575 | 2.630 | 5000.0 |
| `range` | `adversarial` | 5.00% | `RACORN1` | 0.737 | 10.287 | 15.421 | 10.283 | 15.418 | 21231.8 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 4.963 | 5.657 | 4.960 | 5.653 | 10000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.842 | 2.981 | 2.839 | 2.978 | 14000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 4.073 | 4.191 | 4.070 | 4.188 | 15516.9 |
| `range` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.616 | 3.757 | 3.613 | 3.754 | 18800.0 |
| `range` | `adversarial` | 10.00% | `RACORN1` | 0.807 | 7.292 | 12.345 | 7.288 | 12.342 | 13898.7 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 16.558 | 23.834 | 16.555 | 23.825 | 25000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 4.473 | 6.055 | 4.470 | 6.051 | 29000.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 7.429 | 8.401 | 7.426 | 8.398 | 31853.8 |
| `range` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 0.993 | 5.191 | 5.376 | 5.188 | 5.366 | 35000.0 |
| `range` | `adversarial` | 25.00% | `RACORN1` | 0.937 | 4.935 | 8.392 | 4.933 | 8.389 | 5515.8 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 45.052 | 54.914 | 45.042 | 54.907 | 50000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.983 | 7.410 | 7.820 | 7.405 | 7.815 | 54000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.997 | 9.977 | 11.938 | 9.972 | 11.933 | 55329.9 |
| `range` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.983 | 9.026 | 9.627 | 8.987 | 9.622 | 61361.1 |
| `range` | `adversarial` | 50.00% | `RACORN1` | 0.947 | 5.908 | 8.418 | 5.902 | 8.412 | 2526.5 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.060 | 0.082 | 0.059 | 0.081 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.059 | 0.084 | 0.058 | 0.083 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.069 | 0.080 | 0.069 | 0.079 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.069 | 0.084 | 0.069 | 0.083 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `RACORN1` | 0.947 | 68.781 | 78.992 | 68.770 | 78.986 | 93173.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.087 | 0.108 | 0.086 | 0.106 | 115.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.098 | 0.113 | 0.097 | 0.112 | 230.1 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.096 | 0.120 | 0.095 | 0.119 | 115.1 |
| `compound` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.097 | 0.124 | 0.097 | 0.123 | 115.1 |
| `compound` | `uncorrelated` | 0.10% | `RACORN1` | 0.937 | 67.408 | 79.973 | 67.397 | 79.874 | 92497.0 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.585 | 0.636 | 0.583 | 0.631 | 827.4 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.623 | 0.928 | 0.620 | 0.925 | 1654.9 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.608 | 0.660 | 0.605 | 0.654 | 827.4 |
| `compound` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.610 | 0.696 | 0.608 | 0.693 | 827.4 |
| `compound` | `uncorrelated` | 0.50% | `RACORN1` | 0.730 | 26.123 | 35.311 | 26.119 | 35.305 | 45343.3 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.764 | 0.827 | 0.761 | 0.824 | 980.2 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.794 | 0.848 | 0.792 | 0.846 | 1960.5 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.815 | 1.005 | 0.811 | 0.997 | 980.2 |
| `compound` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.802 | 0.854 | 0.800 | 0.851 | 980.2 |
| `compound` | `uncorrelated` | 1.00% | `RACORN1` | 0.747 | 23.182 | 28.023 | 23.178 | 28.019 | 41027.6 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 3.679 | 3.988 | 3.676 | 3.984 | 4675.3 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.523 | 3.599 | 3.520 | 3.596 | 8675.3 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 2.943 | 3.012 | 2.941 | 3.009 | 7012.8 |
| `compound` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.731 | 3.792 | 3.728 | 3.789 | 4675.3 |
| `compound` | `uncorrelated` | 5.00% | `RACORN1` | 0.890 | 13.454 | 14.820 | 13.450 | 14.816 | 21599.8 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 8.004 | 8.457 | 8.000 | 8.452 | 10408.0 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 5.771 | 6.277 | 5.767 | 6.270 | 14408.0 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 7.192 | 9.662 | 7.189 | 9.658 | 15963.8 |
| `compound` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 0.997 | 6.566 | 6.887 | 6.563 | 6.877 | 19240.2 |
| `compound` | `uncorrelated` | 10.00% | `RACORN1` | 0.960 | 10.503 | 11.881 | 10.500 | 11.878 | 11798.4 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 13.644 | 15.368 | 13.641 | 15.352 | 15251.0 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 9.636 | 10.269 | 9.632 | 10.266 | 19251.0 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 11.310 | 12.443 | 11.306 | 12.440 | 21412.4 |
| `compound` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 1.000 | 10.509 | 11.532 | 10.505 | 11.526 | 24470.6 |
| `compound` | `uncorrelated` | 25.00% | `RACORN1` | 0.957 | 12.323 | 14.641 | 12.316 | 14.637 | 7870.5 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 37.807 | 43.941 | 37.803 | 43.913 | 34422.5 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.993 | 15.196 | 16.274 | 15.192 | 16.265 | 38422.5 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.997 | 17.949 | 18.872 | 17.941 | 18.869 | 40221.1 |
| `compound` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.990 | 16.620 | 17.518 | 16.581 | 17.515 | 45175.9 |
| `compound` | `uncorrelated` | 50.00% | `RACORN1` | 0.963 | 14.188 | 15.100 | 14.179 | 15.096 | 2722.1 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.084 | 0.102 | 0.084 | 0.100 | 57.9 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.081 | 0.123 | 0.080 | 0.122 | 65.0 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.094 | 0.108 | 0.093 | 0.107 | 57.9 |
| `compound` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.093 | 0.105 | 0.092 | 0.104 | 57.9 |
| `compound` | `positive` | 0.05% | `RACORN1` | 0.930 | 66.807 | 73.175 | 66.749 | 73.171 | 93224.5 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.134 | 0.154 | 0.133 | 0.153 | 116.4 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.146 | 0.169 | 0.145 | 0.168 | 232.9 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.146 | 0.175 | 0.145 | 0.174 | 116.4 |
| `compound` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.148 | 0.161 | 0.147 | 0.160 | 116.4 |
| `compound` | `positive` | 0.10% | `RACORN1` | 0.917 | 70.273 | 75.497 | 70.269 | 75.490 | 92312.9 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.636 | 1.072 | 0.633 | 1.069 | 546.2 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.646 | 0.966 | 0.644 | 0.963 | 1092.5 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.634 | 0.927 | 0.632 | 0.925 | 546.2 |
| `compound` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.640 | 0.945 | 0.638 | 0.942 | 546.2 |
| `compound` | `positive` | 0.50% | `RACORN1` | 0.770 | 32.546 | 41.100 | 32.543 | 41.096 | 55524.0 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 1.262 | 1.453 | 1.259 | 1.450 | 974.3 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.264 | 1.328 | 1.261 | 1.325 | 1948.7 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.236 | 1.335 | 1.234 | 1.332 | 974.3 |
| `compound` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.242 | 1.338 | 1.239 | 1.336 | 974.3 |
| `compound` | `positive` | 1.00% | `RACORN1` | 0.770 | 22.713 | 25.304 | 22.710 | 25.284 | 40192.4 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 6.050 | 6.729 | 6.043 | 6.726 | 5586.7 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 5.502 | 5.717 | 5.499 | 5.714 | 9586.7 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 5.128 | 5.568 | 5.125 | 5.565 | 8379.8 |
| `compound` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 6.026 | 6.663 | 6.023 | 6.660 | 5586.7 |
| `compound` | `positive` | 5.00% | `RACORN1` | 0.933 | 13.026 | 15.134 | 13.023 | 15.130 | 19836.0 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 12.163 | 14.752 | 12.154 | 14.749 | 14159.2 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 8.677 | 9.153 | 8.674 | 9.150 | 18159.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 9.997 | 10.718 | 9.994 | 10.715 | 20177.3 |
| `compound` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 9.273 | 9.628 | 9.270 | 9.624 | 23291.5 |
| `compound` | `positive` | 10.00% | `RACORN1` | 0.983 | 10.909 | 11.756 | 10.905 | 11.743 | 8334.6 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 71.174 | 81.083 | 71.168 | 81.075 | 57926.5 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 18.400 | 29.639 | 18.395 | 29.632 | 61926.5 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 20.948 | 21.843 | 20.942 | 21.838 | 62719.4 |
| `compound` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 0.997 | 19.929 | 20.471 | 19.912 | 20.466 | 68664.7 |
| `compound` | `positive` | 25.00% | `RACORN1` | 0.970 | 15.400 | 17.140 | 15.396 | 17.131 | 1814.2 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 122.852 | 146.933 | 122.838 | 146.901 | 96569.7 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 24.139 | 24.809 | 24.133 | 24.802 | 100569.7 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 26.828 | 28.606 | 26.822 | 28.600 | 100683.6 |
| `compound` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.980 | 27.309 | 31.978 | 27.117 | 31.966 | 106513.1 |
| `compound` | `positive` | 50.00% | `RACORN1` | 0.953 | 21.276 | 28.554 | 21.269 | 28.547 | 1452.0 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.061 | 0.077 | 0.060 | 0.075 | 58.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.073 | 0.134 | 0.072 | 0.133 | 58.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.083 | 0.119 | 0.083 | 0.118 | 58.0 |
| `compound` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.094 | 0.126 | 0.093 | 0.124 | 58.0 |
| `compound` | `adversarial` | 0.05% | `RACORN1` | 0.967 | 58.507 | 75.980 | 58.497 | 75.966 | 93208.7 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.115 | 0.193 | 0.114 | 0.192 | 178.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.134 | 0.201 | 0.133 | 0.200 | 356.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.156 | 0.219 | 0.151 | 0.218 | 178.0 |
| `compound` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.139 | 0.218 | 0.138 | 0.216 | 178.0 |
| `compound` | `adversarial` | 0.10% | `RACORN1` | 0.920 | 52.227 | 65.336 | 52.219 | 65.323 | 85397.2 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.389 | 0.467 | 0.387 | 0.463 | 484.5 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.414 | 0.457 | 0.412 | 0.454 | 968.9 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.412 | 0.445 | 0.410 | 0.443 | 484.5 |
| `compound` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.404 | 0.436 | 0.402 | 0.434 | 484.5 |
| `compound` | `adversarial` | 0.50% | `RACORN1` | 0.790 | 26.821 | 42.029 | 26.818 | 42.026 | 58904.2 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.717 | 0.797 | 0.715 | 0.795 | 888.7 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.752 | 0.795 | 0.750 | 0.792 | 1777.3 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.740 | 0.766 | 0.737 | 0.763 | 888.7 |
| `compound` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.737 | 0.767 | 0.735 | 0.765 | 888.7 |
| `compound` | `adversarial` | 1.00% | `RACORN1` | 0.673 | 19.699 | 35.684 | 19.696 | 35.670 | 44677.1 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 4.015 | 4.196 | 4.012 | 4.193 | 4738.8 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.835 | 4.484 | 3.831 | 4.477 | 8738.8 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.997 | 3.263 | 4.155 | 3.260 | 4.152 | 7108.0 |
| `compound` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 4.027 | 4.712 | 4.023 | 4.707 | 4738.8 |
| `compound` | `adversarial` | 5.00% | `RACORN1` | 0.733 | 13.218 | 17.341 | 13.209 | 17.338 | 21696.5 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 7.605 | 8.059 | 7.602 | 8.055 | 9220.5 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 5.755 | 5.960 | 5.752 | 5.958 | 13220.5 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 7.017 | 7.348 | 7.014 | 7.330 | 14481.8 |
| `compound` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 6.648 | 7.088 | 6.631 | 7.085 | 17097.9 |
| `compound` | `adversarial` | 10.00% | `RACORN1` | 0.823 | 11.569 | 15.958 | 11.566 | 15.955 | 14958.2 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 13.021 | 15.914 | 13.017 | 15.910 | 15913.1 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 8.657 | 11.114 | 8.653 | 11.110 | 19913.1 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.997 | 10.569 | 11.022 | 10.565 | 11.009 | 22157.2 |
| `compound` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 0.997 | 10.994 | 11.701 | 10.990 | 11.697 | 25185.8 |
| `compound` | `adversarial` | 25.00% | `RACORN1` | 0.890 | 13.256 | 18.273 | 13.252 | 18.264 | 8889.0 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 46.274 | 66.414 | 46.268 | 66.392 | 38699.3 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 15.437 | 17.593 | 15.433 | 17.587 | 42699.3 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 19.080 | 22.171 | 19.076 | 22.139 | 44801.4 |
| `compound` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.987 | 16.429 | 18.611 | 16.425 | 18.591 | 49746.0 |
| `compound` | `adversarial` | 50.00% | `RACORN1` | 0.950 | 13.598 | 16.547 | 13.587 | 16.537 | 3342.3 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 31/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 41/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 0/72 cells below 0.98 recall (worst 0.980).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 44/72 cells; ≤ UpfrontQuantExactSIMD p50 in 29/72 cells; 0/72 cells below 0.98 recall (worst 0.990).
- `QuantGraphBudgetHNSW`: ≤ ExactSIMD p50 in 37/72 cells; ≤ UpfrontQuantExactSIMD p50 in 21/72 cells; 0/72 cells below 0.98 recall (worst 0.980).
- `RACORN1`: ≤ ExactSIMD p50 in 18/72 cells; ≤ UpfrontQuantExactSIMD p50 in 13/72 cells; 71/72 cells below 0.98 recall (worst 0.663).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 68001750 | 9155148 |
| `fp32_vectors` | 153600268 | 142258833 |
| `roaring_predicate_index` | 3973912 | 2691719 |
| `quant_1bit_sidecar` | 4800266 | 4801709 |
| `anchor_atlas` | 0 | 0 |
| `ivf_lists` | 0 | 0 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 157574180 | 144950552 | 0.711 | 0.957 | 1.026 | 1.019 |
| `UpfrontQuantExactSIMD` | 162374446 | 149752261 | 0.733 | 0.989 | 1.057 | 1.053 |
| `BudgetQuantHNSW` | 230376196 | 158907409 | 1.040 | 1.049 | 1.500 | 1.117 |
| `QuantGraphBudgetHNSW` | 230376196 | 158907409 | 1.040 | 1.049 | 1.500 | 1.117 |
| `RACORN1` | 225575930 | 154105700 | 1.018 | 1.018 | 1.469 | 1.083 |

## Scaling `hard_intrinsic` N=200000

## Dataset `hard_intrinsic`

Measured on **N=200000**, **D=384**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **354.16s**, build CPU **354.11s**. Sidecar build wall/CPU **0.81s / 0.81s**. Unfiltered Recall@10 = **0.8733**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.557`, `alpha_lat=0.161`. QuantGraph `r_hw=16.000`, `alpha_lat=0.080`, FP32 floor=True.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 26.673 | 39.014 | 26.665 | 38.945 | 27.386 | 23949.2 | 315012448 | 2.316 |
| `UpfrontQuantExactSIMD` | 0.995 | 0.970 | 6.369 | 6.902 | 6.366 | 6.892 | 6.390 | 26359.6 | 324612448 | 2.387 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 7.759 | 8.443 | 7.754 | 8.432 | 7.777 | 26911.2 | 460639578 | 1.128 |
| `QuantGraphBudgetHNSW` | 0.995 | 0.967 | 7.134 | 7.680 | 7.130 | 7.663 | 7.152 | 28939.7 | 460639578 | 1.128 |
| `RACORN1` | 0.851 | 0.600 | 45.110 | 50.949 | 45.101 | 50.932 | 45.125 | 58657.6 | 451012448 | 1.057 |

Plain HNSW graph **136000000 bytes**, FP32 vectors **307200000 bytes**, 1-bit sidecar **9600000 bytes**, predicate index **7812448 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.062 | 0.089 | 0.061 | 0.088 | 109.0 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.073 | 0.095 | 0.073 | 0.094 | 218.1 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.072 | 0.085 | 0.071 | 0.085 | 109.0 |
| `equality` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.074 | 0.095 | 0.073 | 0.094 | 109.0 |
| `equality` | `uncorrelated` | 0.05% | `RACORN1` | 0.880 | 164.100 | 170.918 | 164.084 | 170.883 | 177155.3 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.121 | 0.146 | 0.120 | 0.145 | 211.5 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.135 | 0.156 | 0.134 | 0.155 | 422.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.130 | 0.160 | 0.129 | 0.159 | 211.5 |
| `equality` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.131 | 0.145 | 0.130 | 0.144 | 211.5 |
| `equality` | `uncorrelated` | 0.10% | `RACORN1` | 0.827 | 121.846 | 129.728 | 121.842 | 129.725 | 141747.7 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.645 | 0.684 | 0.643 | 0.681 | 1009.3 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.644 | 0.694 | 0.642 | 0.691 | 2018.7 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.607 | 0.730 | 0.604 | 0.657 | 1009.3 |
| `equality` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.604 | 0.634 | 0.602 | 0.631 | 1009.3 |
| `equality` | `uncorrelated` | 0.50% | `RACORN1` | 0.717 | 44.369 | 53.004 | 44.358 | 53.001 | 62300.7 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 1.263 | 1.374 | 1.260 | 1.370 | 2010.6 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.302 | 1.345 | 1.300 | 1.343 | 4021.1 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.275 | 1.307 | 1.272 | 1.304 | 2010.6 |
| `equality` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.292 | 1.459 | 1.289 | 1.453 | 2010.6 |
| `equality` | `uncorrelated` | 1.00% | `RACORN1` | 0.743 | 31.622 | 37.407 | 31.619 | 37.403 | 44329.3 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 7.418 | 7.793 | 7.407 | 7.789 | 10010.2 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.892 | 5.096 | 4.889 | 5.093 | 14010.2 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 6.427 | 6.684 | 6.423 | 6.681 | 15542.9 |
| `equality` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 5.707 | 5.882 | 5.698 | 5.879 | 18810.5 |
| `equality` | `uncorrelated` | 5.00% | `RACORN1` | 0.967 | 17.078 | 19.943 | 17.075 | 19.940 | 21073.1 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 17.561 | 22.285 | 17.558 | 22.278 | 20010.7 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.993 | 8.549 | 8.876 | 8.547 | 8.873 | 24010.7 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 11.681 | 12.300 | 11.675 | 12.291 | 26910.4 |
| `equality` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 0.993 | 9.944 | 10.316 | 9.941 | 10.314 | 29611.1 |
| `equality` | `uncorrelated` | 10.00% | `RACORN1` | 0.967 | 12.226 | 14.386 | 12.214 | 14.374 | 9387.6 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 60.928 | 108.587 | 60.914 | 108.171 | 50009.8 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.997 | 13.730 | 18.251 | 13.725 | 18.216 | 54009.8 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 17.619 | 18.506 | 17.610 | 18.500 | 56024.4 |
| `equality` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 0.997 | 14.997 | 15.413 | 14.993 | 15.388 | 61885.3 |
| `equality` | `uncorrelated` | 25.00% | `RACORN1` | 0.980 | 11.196 | 13.556 | 11.191 | 13.547 | 2722.9 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 123.434 | 180.687 | 123.419 | 180.358 | 100011.0 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.973 | 19.722 | 22.844 | 19.716 | 22.828 | 104011.0 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 23.521 | 24.535 | 23.515 | 24.525 | 105004.4 |
| `equality` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.977 | 22.137 | 22.552 | 22.112 | 22.545 | 110547.1 |
| `equality` | `uncorrelated` | 50.00% | `RACORN1` | 0.943 | 16.242 | 16.668 | 16.237 | 16.663 | 1920.5 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.057 | 0.070 | 0.057 | 0.069 | 97.1 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.071 | 0.083 | 0.070 | 0.083 | 194.3 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.071 | 0.083 | 0.070 | 0.082 | 97.1 |
| `equality` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.072 | 0.087 | 0.071 | 0.086 | 97.1 |
| `equality` | `positive` | 0.05% | `RACORN1` | 0.883 | 161.465 | 168.423 | 161.451 | 168.389 | 177912.6 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.128 | 0.240 | 0.126 | 0.237 | 219.8 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.137 | 0.185 | 0.136 | 0.183 | 439.7 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.133 | 0.182 | 0.132 | 0.180 | 219.8 |
| `equality` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.189 | 0.246 | 0.187 | 0.243 | 219.8 |
| `equality` | `positive` | 0.10% | `RACORN1` | 0.797 | 120.918 | 135.578 | 120.896 | 135.562 | 142959.6 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.651 | 0.726 | 0.646 | 0.723 | 1019.3 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.625 | 0.684 | 0.623 | 0.681 | 2038.6 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.594 | 0.628 | 0.591 | 0.625 | 1019.3 |
| `equality` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.587 | 0.629 | 0.585 | 0.627 | 1019.3 |
| `equality` | `positive` | 0.50% | `RACORN1` | 0.683 | 38.405 | 45.598 | 38.403 | 45.596 | 61661.9 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 1.228 | 1.379 | 1.225 | 1.376 | 2017.8 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.207 | 1.276 | 1.204 | 1.273 | 4035.6 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.155 | 1.253 | 1.152 | 1.250 | 2017.8 |
| `equality` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.139 | 1.191 | 1.136 | 1.188 | 2017.8 |
| `equality` | `positive` | 1.00% | `RACORN1` | 0.783 | 25.647 | 28.870 | 25.644 | 28.858 | 42488.2 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 5.946 | 6.525 | 5.943 | 6.522 | 10019.2 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 4.143 | 4.554 | 4.140 | 4.550 | 14019.2 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 5.563 | 5.776 | 5.560 | 5.773 | 15547.4 |
| `equality` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 4.977 | 5.110 | 4.974 | 5.107 | 18820.2 |
| `equality` | `positive` | 5.00% | `RACORN1` | 0.963 | 13.583 | 16.291 | 13.580 | 16.288 | 20302.4 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 15.146 | 18.991 | 15.143 | 18.984 | 20020.1 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 7.682 | 8.408 | 7.680 | 8.404 | 24020.1 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.997 | 10.819 | 11.366 | 10.816 | 11.348 | 26898.2 |
| `equality` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 0.997 | 9.356 | 9.713 | 9.353 | 9.710 | 29621.1 |
| `equality` | `positive` | 10.00% | `RACORN1` | 0.970 | 11.439 | 14.932 | 11.436 | 14.919 | 8385.6 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 57.240 | 63.555 | 57.231 | 63.550 | 50017.8 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.980 | 14.613 | 16.365 | 14.605 | 16.361 | 54017.8 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 17.900 | 19.332 | 17.896 | 19.326 | 55895.3 |
| `equality` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 0.983 | 16.165 | 16.770 | 16.142 | 16.765 | 61657.1 |
| `equality` | `positive` | 25.00% | `RACORN1` | 0.953 | 12.177 | 13.861 | 12.174 | 13.856 | 2612.3 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 134.878 | 219.164 | 134.837 | 218.753 | 100031.0 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.983 | 20.283 | 21.570 | 20.277 | 21.563 | 104031.0 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 23.693 | 25.043 | 23.683 | 25.037 | 104972.1 |
| `equality` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.987 | 22.578 | 26.295 | 22.572 | 25.944 | 110505.3 |
| `equality` | `positive` | 50.00% | `RACORN1` | 0.917 | 16.647 | 24.666 | 16.641 | 24.652 | 1860.8 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.104 | 0.127 | 0.103 | 0.126 | 95.7 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.115 | 0.142 | 0.115 | 0.142 | 191.4 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.122 | 0.149 | 0.121 | 0.148 | 95.7 |
| `equality` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.117 | 0.132 | 0.116 | 0.132 | 95.7 |
| `equality` | `adversarial` | 0.05% | `RACORN1` | 0.883 | 121.398 | 123.822 | 121.385 | 123.725 | 177773.1 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.219 | 0.273 | 0.218 | 0.272 | 202.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.233 | 0.278 | 0.232 | 0.277 | 405.3 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.256 | 0.315 | 0.255 | 0.314 | 202.7 |
| `equality` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.255 | 0.283 | 0.254 | 0.281 | 202.7 |
| `equality` | `adversarial` | 0.10% | `RACORN1` | 0.850 | 95.125 | 106.701 | 95.109 | 106.685 | 149403.3 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 1.110 | 1.201 | 1.107 | 1.197 | 1000.6 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 1.138 | 1.198 | 1.135 | 1.195 | 2001.3 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 1.136 | 1.188 | 1.134 | 1.185 | 1000.6 |
| `equality` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 1.138 | 1.184 | 1.135 | 1.181 | 1000.6 |
| `equality` | `adversarial` | 0.50% | `RACORN1` | 0.627 | 35.431 | 41.320 | 35.401 | 41.310 | 63752.1 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 2.008 | 2.080 | 2.006 | 2.075 | 2000.8 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.054 | 2.134 | 2.052 | 2.132 | 4001.5 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 2.053 | 2.852 | 2.051 | 2.848 | 2000.8 |
| `equality` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.034 | 2.089 | 2.032 | 2.086 | 2000.8 |
| `equality` | `adversarial` | 1.00% | `RACORN1` | 0.667 | 23.365 | 26.777 | 23.358 | 26.774 | 44195.5 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 9.295 | 9.640 | 9.292 | 9.636 | 10005.3 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 7.333 | 7.864 | 7.326 | 7.860 | 14005.3 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.997 | 8.643 | 8.840 | 8.639 | 8.837 | 15534.9 |
| `equality` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 8.156 | 8.465 | 8.153 | 8.461 | 18805.3 |
| `equality` | `adversarial` | 5.00% | `RACORN1` | 0.930 | 17.886 | 21.381 | 17.883 | 21.326 | 21830.3 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 20.578 | 26.199 | 20.576 | 26.190 | 20010.1 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 12.002 | 12.727 | 11.999 | 12.724 | 24010.1 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 14.077 | 14.968 | 14.074 | 14.966 | 26900.9 |
| `equality` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 12.714 | 14.110 | 12.712 | 14.107 | 29610.2 |
| `equality` | `adversarial` | 10.00% | `RACORN1` | 0.963 | 14.190 | 16.359 | 14.188 | 16.353 | 9760.0 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 57.828 | 84.125 | 57.823 | 83.914 | 50020.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 17.502 | 18.546 | 17.495 | 18.536 | 54020.0 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 20.608 | 22.970 | 20.603 | 22.964 | 56005.0 |
| `equality` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 0.993 | 18.251 | 20.951 | 18.247 | 20.946 | 61840.5 |
| `equality` | `adversarial` | 25.00% | `RACORN1` | 0.967 | 14.780 | 19.241 | 14.776 | 19.235 | 2691.7 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 127.312 | 230.920 | 127.282 | 230.342 | 100017.0 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.983 | 20.394 | 21.254 | 20.374 | 21.246 | 104017.0 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 23.501 | 24.208 | 23.476 | 24.203 | 104992.2 |
| `equality` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.983 | 22.426 | 24.542 | 22.420 | 24.534 | 110557.3 |
| `equality` | `adversarial` | 50.00% | `RACORN1` | 0.937 | 17.860 | 25.644 | 17.848 | 25.637 | 1921.6 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.057 | 0.105 | 0.057 | 0.104 | 100.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.067 | 0.091 | 0.067 | 0.090 | 200.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.074 | 0.098 | 0.073 | 0.097 | 100.0 |
| `range` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.074 | 0.094 | 0.073 | 0.092 | 100.0 |
| `range` | `uncorrelated` | 0.05% | `RACORN1` | 0.880 | 124.861 | 143.114 | 124.835 | 143.039 | 177989.8 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.098 | 0.130 | 0.097 | 0.128 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.119 | 0.175 | 0.118 | 0.173 | 400.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.125 | 0.162 | 0.124 | 0.160 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.125 | 0.141 | 0.124 | 0.139 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `RACORN1` | 0.817 | 98.071 | 108.065 | 98.062 | 108.056 | 149618.2 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.545 | 0.621 | 0.542 | 0.618 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.587 | 0.617 | 0.585 | 0.614 | 2000.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.584 | 0.619 | 0.581 | 0.616 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.579 | 0.625 | 0.577 | 0.622 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `RACORN1` | 0.620 | 36.869 | 42.972 | 36.858 | 42.969 | 65026.9 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 1.050 | 1.202 | 1.047 | 1.198 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.097 | 1.157 | 1.095 | 1.154 | 4000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.086 | 1.129 | 1.083 | 1.126 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.077 | 1.118 | 1.075 | 1.115 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `RACORN1` | 0.697 | 21.896 | 26.109 | 21.893 | 26.106 | 43137.2 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 5.086 | 6.051 | 5.084 | 6.047 | 10000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.005 | 3.225 | 3.002 | 3.222 | 14000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.327 | 4.529 | 4.323 | 4.526 | 15528.7 |
| `range` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.823 | 4.033 | 3.820 | 4.030 | 18800.0 |
| `range` | `uncorrelated` | 5.00% | `RACORN1` | 0.957 | 12.053 | 13.573 | 12.050 | 13.563 | 20615.7 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 13.544 | 17.905 | 13.542 | 17.899 | 20000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 5.530 | 5.992 | 5.528 | 5.989 | 24000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 8.023 | 8.377 | 8.021 | 8.374 | 26891.2 |
| `range` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 6.518 | 6.951 | 6.509 | 6.948 | 29600.0 |
| `range` | `uncorrelated` | 10.00% | `RACORN1` | 0.967 | 6.980 | 8.844 | 6.977 | 8.842 | 9139.4 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 45.058 | 49.825 | 45.053 | 49.812 | 50000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 8.326 | 8.816 | 8.321 | 8.812 | 54000.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 11.794 | 12.950 | 11.778 | 12.944 | 55941.1 |
| `range` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 0.993 | 10.289 | 10.974 | 10.285 | 10.969 | 61849.5 |
| `range` | `uncorrelated` | 25.00% | `RACORN1` | 0.963 | 6.384 | 7.261 | 6.379 | 7.256 | 2654.3 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 111.835 | 124.908 | 111.807 | 124.762 | 100000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.980 | 12.433 | 13.313 | 12.427 | 12.942 | 104000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 16.191 | 20.095 | 16.185 | 20.048 | 104999.3 |
| `range` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.980 | 14.979 | 18.258 | 14.973 | 18.252 | 110545.0 |
| `range` | `uncorrelated` | 50.00% | `RACORN1` | 0.947 | 8.833 | 9.320 | 8.828 | 9.264 | 1863.8 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.066 | 0.089 | 0.065 | 0.087 | 100.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.076 | 0.091 | 0.075 | 0.090 | 200.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.078 | 0.096 | 0.078 | 0.095 | 100.0 |
| `range` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.079 | 0.105 | 0.079 | 0.104 | 100.0 |
| `range` | `positive` | 0.05% | `RACORN1` | 0.903 | 122.886 | 125.909 | 122.859 | 125.893 | 178003.9 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.110 | 0.127 | 0.109 | 0.126 | 200.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.124 | 0.133 | 0.123 | 0.132 | 400.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.125 | 0.142 | 0.123 | 0.140 | 200.0 |
| `range` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.123 | 0.146 | 0.122 | 0.145 | 200.0 |
| `range` | `positive` | 0.10% | `RACORN1` | 0.817 | 91.371 | 100.102 | 91.367 | 100.099 | 146984.4 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.612 | 0.649 | 0.610 | 0.646 | 1000.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.614 | 0.653 | 0.611 | 0.650 | 2000.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.593 | 0.663 | 0.590 | 0.620 | 1000.0 |
| `range` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.590 | 0.618 | 0.588 | 0.615 | 1000.0 |
| `range` | `positive` | 0.50% | `RACORN1` | 0.723 | 30.023 | 39.173 | 30.020 | 39.170 | 62986.6 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 1.149 | 1.263 | 1.145 | 1.259 | 2000.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.157 | 1.213 | 1.155 | 1.210 | 4000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.101 | 1.136 | 1.098 | 1.134 | 2000.0 |
| `range` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.107 | 1.136 | 1.105 | 1.133 | 2000.0 |
| `range` | `positive` | 1.00% | `RACORN1` | 0.810 | 20.928 | 24.489 | 20.924 | 24.485 | 43024.3 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 5.718 | 6.197 | 5.715 | 6.193 | 10000.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.386 | 3.607 | 3.382 | 3.603 | 14000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.573 | 4.847 | 4.569 | 4.844 | 15520.1 |
| `range` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 4.224 | 4.373 | 4.218 | 4.370 | 18800.0 |
| `range` | `positive` | 5.00% | `RACORN1` | 0.947 | 10.731 | 14.429 | 10.727 | 14.426 | 18911.5 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 14.258 | 19.777 | 14.256 | 19.757 | 20000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 5.526 | 5.755 | 5.522 | 5.752 | 24000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 7.890 | 8.159 | 7.887 | 8.147 | 26835.6 |
| `range` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 0.997 | 6.687 | 7.068 | 6.684 | 6.991 | 29600.0 |
| `range` | `positive` | 10.00% | `RACORN1` | 0.970 | 6.521 | 9.980 | 6.518 | 9.976 | 7844.3 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 51.186 | 82.142 | 51.180 | 81.961 | 50000.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.993 | 8.562 | 8.895 | 8.556 | 8.890 | 54000.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 11.831 | 16.908 | 11.827 | 16.902 | 55926.0 |
| `range` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 0.993 | 10.336 | 10.906 | 10.332 | 10.902 | 61546.3 |
| `range` | `positive` | 25.00% | `RACORN1` | 0.963 | 6.212 | 7.961 | 6.209 | 7.956 | 2629.4 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 106.936 | 175.910 | 106.926 | 175.572 | 100000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.987 | 12.364 | 12.736 | 12.351 | 12.731 | 104000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 15.279 | 16.375 | 15.268 | 16.073 | 104911.1 |
| `range` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.987 | 14.935 | 15.398 | 14.929 | 15.392 | 110468.3 |
| `range` | `positive` | 50.00% | `RACORN1` | 0.940 | 8.723 | 9.483 | 8.717 | 9.478 | 1823.6 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.052 | 0.087 | 0.052 | 0.085 | 100.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.063 | 0.075 | 0.063 | 0.074 | 200.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.071 | 0.089 | 0.071 | 0.087 | 100.0 |
| `range` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.078 | 0.092 | 0.077 | 0.091 | 100.0 |
| `range` | `adversarial` | 0.05% | `RACORN1` | 0.893 | 113.536 | 120.118 | 113.503 | 120.104 | 178005.5 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.102 | 0.127 | 0.101 | 0.124 | 200.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.120 | 0.157 | 0.119 | 0.156 | 400.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.128 | 0.150 | 0.127 | 0.148 | 200.0 |
| `range` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.126 | 0.146 | 0.125 | 0.145 | 200.0 |
| `range` | `adversarial` | 0.10% | `RACORN1` | 0.830 | 83.224 | 100.165 | 83.186 | 99.805 | 148936.3 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.544 | 0.597 | 0.542 | 0.594 | 1000.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.584 | 0.623 | 0.582 | 0.620 | 2000.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.578 | 0.619 | 0.576 | 0.616 | 1000.0 |
| `range` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.577 | 0.640 | 0.574 | 0.630 | 1000.0 |
| `range` | `adversarial` | 0.50% | `RACORN1` | 0.620 | 31.842 | 40.146 | 31.832 | 40.134 | 68004.1 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 1.041 | 1.124 | 1.039 | 1.122 | 2000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.101 | 1.164 | 1.098 | 1.161 | 4000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.075 | 1.120 | 1.072 | 1.117 | 2000.0 |
| `range` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.072 | 1.118 | 1.070 | 1.116 | 2000.0 |
| `range` | `adversarial` | 1.00% | `RACORN1` | 0.607 | 20.932 | 27.763 | 20.923 | 27.759 | 47534.6 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 5.013 | 5.575 | 5.010 | 5.571 | 10000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 2.966 | 3.156 | 2.963 | 3.152 | 14000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.997 | 4.221 | 4.395 | 4.219 | 4.392 | 15541.8 |
| `range` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 0.997 | 3.803 | 3.960 | 3.800 | 3.956 | 18800.0 |
| `range` | `adversarial` | 5.00% | `RACORN1` | 0.797 | 13.335 | 16.591 | 13.331 | 16.588 | 22904.2 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 12.654 | 17.422 | 12.647 | 17.418 | 20000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 0.987 | 5.251 | 5.466 | 5.248 | 5.463 | 24000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.993 | 7.456 | 7.899 | 7.453 | 7.896 | 26870.5 |
| `range` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 0.987 | 6.347 | 6.654 | 6.344 | 6.650 | 29600.0 |
| `range` | `adversarial` | 10.00% | `RACORN1` | 0.887 | 8.361 | 12.947 | 8.358 | 12.945 | 13516.3 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 36.161 | 65.252 | 36.156 | 65.111 | 50000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.983 | 7.197 | 7.811 | 7.194 | 7.807 | 54000.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 11.743 | 14.404 | 11.740 | 14.401 | 57119.8 |
| `range` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 0.987 | 9.103 | 9.891 | 9.100 | 9.886 | 61763.3 |
| `range` | `adversarial` | 25.00% | `RACORN1` | 0.950 | 6.596 | 10.277 | 6.592 | 10.273 | 4266.5 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 109.357 | 226.722 | 109.346 | 226.232 | 100000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.983 | 12.197 | 14.991 | 12.188 | 14.983 | 104000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 15.746 | 17.374 | 15.741 | 17.358 | 105167.1 |
| `range` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.983 | 14.917 | 17.789 | 14.911 | 17.781 | 110943.4 |
| `range` | `adversarial` | 50.00% | `RACORN1` | 0.940 | 9.311 | 10.607 | 9.305 | 10.601 | 2102.4 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.083 | 0.105 | 0.083 | 0.103 | 115.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.095 | 0.112 | 0.094 | 0.111 | 230.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.092 | 0.125 | 0.091 | 0.124 | 115.0 |
| `compound` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.093 | 0.114 | 0.092 | 0.113 | 115.0 |
| `compound` | `uncorrelated` | 0.05% | `RACORN1` | 0.877 | 151.521 | 157.167 | 151.515 | 157.141 | 177513.6 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.144 | 0.175 | 0.143 | 0.171 | 227.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.162 | 0.219 | 0.161 | 0.217 | 454.2 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.173 | 0.198 | 0.171 | 0.196 | 227.1 |
| `compound` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.171 | 0.204 | 0.170 | 0.202 | 227.1 |
| `compound` | `uncorrelated` | 0.10% | `RACORN1` | 0.777 | 112.595 | 123.519 | 112.582 | 123.499 | 141404.5 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.783 | 0.828 | 0.781 | 0.823 | 999.7 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.811 | 0.855 | 0.809 | 0.852 | 1999.4 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.807 | 0.859 | 0.804 | 0.856 | 999.7 |
| `compound` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.803 | 0.856 | 0.800 | 0.853 | 999.7 |
| `compound` | `uncorrelated` | 0.50% | `RACORN1` | 0.670 | 44.754 | 60.530 | 44.742 | 60.517 | 65491.9 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 1.291 | 1.435 | 1.288 | 1.430 | 1830.6 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.348 | 1.397 | 1.346 | 1.394 | 3661.3 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.325 | 1.389 | 1.320 | 1.385 | 1830.6 |
| `compound` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.315 | 1.358 | 1.313 | 1.355 | 1830.6 |
| `compound` | `uncorrelated` | 1.00% | `RACORN1` | 0.710 | 30.251 | 36.616 | 30.247 | 36.608 | 46344.6 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 6.533 | 7.010 | 6.527 | 7.006 | 8719.4 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 0.997 | 4.920 | 5.089 | 4.916 | 5.085 | 12719.4 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.997 | 6.317 | 6.531 | 6.312 | 6.527 | 14062.0 |
| `compound` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 0.997 | 5.733 | 5.843 | 5.730 | 5.837 | 17416.4 |
| `compound` | `uncorrelated` | 5.00% | `RACORN1` | 0.933 | 17.513 | 19.925 | 17.510 | 19.921 | 22880.7 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 13.248 | 15.996 | 13.240 | 15.990 | 17716.7 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 0.997 | 8.373 | 8.697 | 8.370 | 8.693 | 21716.7 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 10.816 | 11.277 | 10.813 | 11.273 | 24314.3 |
| `compound` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 0.997 | 9.416 | 9.621 | 9.413 | 9.615 | 27133.5 |
| `compound` | `uncorrelated` | 10.00% | `RACORN1` | 0.967 | 13.868 | 15.892 | 13.858 | 15.889 | 11344.8 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 27.704 | 35.219 | 27.702 | 35.213 | 30472.3 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.987 | 13.830 | 15.278 | 13.826 | 15.275 | 34472.3 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 17.407 | 18.306 | 17.404 | 18.303 | 38019.9 |
| `compound` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 0.983 | 14.896 | 15.319 | 14.889 | 15.192 | 40909.5 |
| `compound` | `uncorrelated` | 25.00% | `RACORN1` | 0.963 | 14.504 | 16.334 | 14.501 | 16.331 | 4508.6 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 88.987 | 112.580 | 88.970 | 112.479 | 68747.6 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.990 | 24.211 | 24.619 | 24.184 | 24.612 | 72747.6 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 27.556 | 32.150 | 27.541 | 32.144 | 74206.9 |
| `compound` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.990 | 25.801 | 28.697 | 25.795 | 28.692 | 80090.8 |
| `compound` | `uncorrelated` | 50.00% | `RACORN1` | 0.957 | 20.806 | 21.971 | 20.801 | 21.966 | 2257.5 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.133 | 0.338 | 0.132 | 0.336 | 130.3 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.146 | 0.368 | 0.145 | 0.365 | 260.5 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.178 | 0.384 | 0.177 | 0.381 | 130.3 |
| `compound` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.148 | 0.313 | 0.147 | 0.311 | 130.3 |
| `compound` | `positive` | 0.05% | `RACORN1` | 0.867 | 147.251 | 160.793 | 147.233 | 160.773 | 172503.1 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.252 | 0.322 | 0.251 | 0.321 | 219.6 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.274 | 0.329 | 0.273 | 0.327 | 439.1 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.266 | 0.319 | 0.265 | 0.317 | 219.6 |
| `compound` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.277 | 0.324 | 0.276 | 0.322 | 219.6 |
| `compound` | `positive` | 0.10% | `RACORN1` | 0.770 | 106.475 | 124.812 | 106.465 | 124.808 | 143479.8 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 1.151 | 1.460 | 1.148 | 1.457 | 926.1 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 1.157 | 1.301 | 1.154 | 1.298 | 1852.3 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 1.138 | 1.292 | 1.136 | 1.290 | 926.1 |
| `compound` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 1.138 | 1.266 | 1.135 | 1.264 | 926.1 |
| `compound` | `positive` | 0.50% | `RACORN1` | 0.663 | 41.145 | 50.710 | 41.136 | 50.699 | 67564.7 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 2.354 | 2.714 | 2.351 | 2.711 | 1856.9 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.373 | 2.573 | 2.371 | 2.571 | 3713.9 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 2.517 | 2.801 | 2.513 | 2.798 | 1856.9 |
| `compound` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.576 | 2.914 | 2.573 | 2.911 | 1856.9 |
| `compound` | `positive` | 1.00% | `RACORN1` | 0.740 | 38.490 | 45.646 | 38.478 | 45.638 | 45950.8 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 11.506 | 13.285 | 11.502 | 13.078 | 11301.3 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 8.908 | 9.425 | 8.905 | 9.421 | 15301.3 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 10.891 | 11.519 | 10.887 | 11.516 | 17018.8 |
| `compound` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 9.991 | 10.573 | 9.987 | 10.562 | 20205.0 |
| `compound` | `positive` | 5.00% | `RACORN1` | 0.957 | 19.925 | 23.070 | 19.922 | 23.066 | 18914.5 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 33.376 | 37.759 | 33.371 | 37.732 | 28061.2 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.993 | 13.926 | 14.372 | 13.922 | 14.370 | 32061.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 17.834 | 20.183 | 17.831 | 20.180 | 35757.8 |
| `compound` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 0.993 | 15.088 | 15.638 | 15.086 | 15.635 | 38305.6 |
| `compound` | `positive` | 10.00% | `RACORN1` | 0.963 | 15.223 | 16.981 | 15.220 | 16.963 | 5339.4 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 155.152 | 269.534 | 155.118 | 269.021 | 118493.3 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.980 | 30.790 | 33.898 | 30.778 | 33.881 | 122493.3 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 33.779 | 34.825 | 33.746 | 34.818 | 123259.7 |
| `compound` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 0.980 | 33.027 | 34.931 | 33.019 | 34.923 | 128788.4 |
| `compound` | `positive` | 25.00% | `RACORN1` | 0.947 | 25.935 | 26.751 | 25.888 | 26.742 | 1779.3 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 246.989 | 280.858 | 246.931 | 280.599 | 197240.5 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.970 | 38.582 | 40.168 | 38.575 | 40.156 | 201240.5 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.997 | 42.921 | 44.642 | 42.912 | 44.556 | 201348.5 |
| `compound` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.967 | 42.110 | 45.072 | 42.083 | 44.644 | 207058.3 |
| `compound` | `positive` | 50.00% | `RACORN1` | 0.873 | 35.468 | 38.467 | 35.453 | 38.456 | 1439.2 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.105 | 0.134 | 0.104 | 0.132 | 101.1 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.097 | 0.159 | 0.096 | 0.157 | 202.3 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.099 | 0.137 | 0.098 | 0.125 | 101.1 |
| `compound` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.104 | 0.122 | 0.103 | 0.121 | 101.1 |
| `compound` | `adversarial` | 0.05% | `RACORN1` | 0.900 | 125.323 | 129.349 | 125.310 | 129.330 | 177677.5 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.153 | 0.206 | 0.152 | 0.204 | 227.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.171 | 0.221 | 0.170 | 0.218 | 454.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.176 | 0.207 | 0.175 | 0.206 | 227.0 |
| `compound` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.178 | 0.204 | 0.177 | 0.203 | 227.0 |
| `compound` | `adversarial` | 0.10% | `RACORN1` | 0.800 | 91.437 | 110.830 | 91.425 | 110.825 | 142767.8 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.746 | 0.834 | 0.743 | 0.829 | 964.1 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.783 | 0.826 | 0.780 | 0.823 | 1928.2 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.768 | 0.831 | 0.765 | 0.828 | 964.1 |
| `compound` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.766 | 0.815 | 0.763 | 0.812 | 964.1 |
| `compound` | `adversarial` | 0.50% | `RACORN1` | 0.600 | 36.647 | 46.211 | 36.643 | 46.201 | 69271.6 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 1.648 | 1.840 | 1.645 | 1.837 | 2052.2 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.683 | 1.797 | 1.681 | 1.794 | 4104.3 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.670 | 1.754 | 1.667 | 1.751 | 2052.2 |
| `compound` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.675 | 1.724 | 1.672 | 1.720 | 2052.2 |
| `compound` | `adversarial` | 1.00% | `RACORN1` | 0.627 | 25.971 | 36.905 | 25.956 | 36.901 | 47658.0 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 7.206 | 8.427 | 7.203 | 8.423 | 8913.1 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 5.822 | 6.346 | 5.818 | 6.342 | 12913.1 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 6.746 | 7.477 | 6.742 | 7.473 | 13621.7 |
| `compound` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 7.180 | 8.474 | 7.169 | 8.470 | 13015.6 |
| `compound` | `adversarial` | 5.00% | `RACORN1` | 0.767 | 17.198 | 22.352 | 17.194 | 22.348 | 23745.4 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 13.845 | 15.486 | 13.840 | 15.472 | 17514.3 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 0.987 | 8.948 | 9.523 | 8.943 | 9.519 | 21514.3 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.990 | 11.315 | 11.866 | 11.311 | 11.861 | 24107.0 |
| `compound` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 0.987 | 10.235 | 10.694 | 10.230 | 10.690 | 26915.1 |
| `compound` | `adversarial` | 10.00% | `RACORN1` | 0.863 | 16.181 | 21.338 | 16.178 | 21.327 | 15424.9 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 36.482 | 42.622 | 36.476 | 42.615 | 31551.5 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 15.008 | 16.583 | 15.003 | 16.565 | 35551.5 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.997 | 19.098 | 21.510 | 19.094 | 21.505 | 39302.4 |
| `compound` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 0.990 | 16.303 | 16.818 | 16.299 | 16.814 | 42073.1 |
| `compound` | `adversarial` | 25.00% | `RACORN1` | 0.917 | 17.402 | 22.716 | 17.363 | 22.712 | 7821.6 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 103.195 | 169.152 | 103.086 | 168.786 | 75888.0 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.977 | 25.150 | 28.225 | 25.143 | 28.218 | 79888.0 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 28.391 | 31.530 | 28.384 | 31.522 | 81561.7 |
| `compound` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.977 | 28.022 | 30.545 | 28.015 | 30.535 | 87618.1 |
| `compound` | `adversarial` | 50.00% | `RACORN1` | 0.947 | 22.574 | 24.975 | 22.568 | 24.941 | 2593.6 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 32/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 40/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 3/72 cells below 0.98 recall (worst 0.970).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 43/72 cells; ≤ UpfrontQuantExactSIMD p50 in 22/72 cells; 0/72 cells below 0.98 recall (worst 0.990).
- `QuantGraphBudgetHNSW`: ≤ ExactSIMD p50 in 43/72 cells; ≤ UpfrontQuantExactSIMD p50 in 20/72 cells; 3/72 cells below 0.98 recall (worst 0.967).
- `RACORN1`: ≤ ExactSIMD p50 in 25/72 cells; ≤ UpfrontQuantExactSIMD p50 in 16/72 cells; 71/72 cells below 0.98 recall (worst 0.600).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 136001750 | 19167787 |
| `fp32_vectors` | 307200268 | 284519600 |
| `roaring_predicate_index` | 7838916 | 5287397 |
| `quant_1bit_sidecar` | 9600266 | 9603177 |
| `anchor_atlas` | 0 | 0 |
| `ivf_lists` | 0 | 0 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 315039184 | 289806997 | 0.711 | 0.954 | 1.026 | 1.019 |
| `UpfrontQuantExactSIMD` | 324639450 | 299410174 | 0.732 | 0.986 | 1.057 | 1.052 |
| `BudgetQuantHNSW` | 460641200 | 318577961 | 1.039 | 1.049 | 1.499 | 1.120 |
| `QuantGraphBudgetHNSW` | 460641200 | 318577961 | 1.039 | 1.049 | 1.499 | 1.120 |
| `RACORN1` | 451040934 | 308974784 | 1.018 | 1.017 | 1.468 | 1.086 |

## Public `glove-100-angular`

## Dataset `glove-100-angular`

Public source **glove-100-angular** from `https://ann-benchmarks.com/glove-100-angular.hdf5` (SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`). Deterministic subset **N=50000**, **D=100**, **Q=50**, unit-normalized.

Measured on **N=50000**, **D=100**, **Q=50** `glove-100-angular` vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build wall **30.91s**, build CPU **31.11s**. Sidecar build wall/CPU **0.05s / 0.05s**. Unfiltered Recall@10 = **0.7720**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.204`, `alpha_lat=0.208`. QuantGraph `r_hw=16.000`, `alpha_lat=0.080`, FP32 floor=True.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 1.619 | 1.878 | 1.617 | 1.925 | 1.633 | 5972.7 | 22000128 | 0.647 |
| `UpfrontQuantExactSIMD` | 0.994 | 0.930 | 1.226 | 1.359 | 1.224 | 1.357 | 1.232 | 7885.8 | 22800128 | 0.671 |
| `BudgetQuantHNSW` | 0.998 | 0.986 | 1.444 | 1.614 | 1.442 | 1.611 | 1.450 | 7684.7 | 56808352 | 1.083 |
| `QuantGraphBudgetHNSW` | 0.994 | 0.932 | 1.444 | 1.533 | 1.443 | 1.615 | 1.450 | 8116.5 | 56808352 | 1.083 |
| `RACORN1` | 0.911 | 0.772 | 7.115 | 8.321 | 7.111 | 8.975 | 7.134 | 25673.3 | 56000128 | 1.059 |

Plain HNSW graph **34000000 bytes**, FP32 vectors **20000000 bytes**, 1-bit sidecar **800000 bytes**, predicate index **2000128 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.022 | 0.030 | 0.021 | 0.028 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.021 | 0.033 | 0.020 | 0.032 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.031 | 0.037 | 0.030 | 0.036 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.030 | 0.039 | 0.029 | 6.157 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `RACORN1` | 0.940 | 12.157 | 13.824 | 12.155 | 33.679 | 46518.2 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.027 | 0.032 | 0.026 | 0.031 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.026 | 0.056 | 0.026 | 0.049 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.035 | 0.045 | 0.034 | 0.044 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.034 | 0.047 | 0.034 | 0.046 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `RACORN1` | 0.964 | 11.997 | 12.708 | 11.984 | 12.706 | 46512.3 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.065 | 0.080 | 0.065 | 0.080 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.078 | 0.098 | 0.077 | 0.097 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.073 | 0.079 | 0.072 | 0.078 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.074 | 0.083 | 0.073 | 0.082 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `RACORN1` | 0.970 | 9.649 | 11.096 | 9.647 | 11.094 | 39609.6 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.120 | 0.138 | 0.119 | 0.137 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.133 | 0.152 | 0.133 | 0.151 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.128 | 0.141 | 0.127 | 0.140 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.127 | 0.146 | 0.127 | 0.145 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `RACORN1` | 0.964 | 7.252 | 8.243 | 7.249 | 8.240 | 32262.6 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.874 | 0.953 | 0.872 | 0.951 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.863 | 0.988 | 0.861 | 0.985 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.837 | 0.887 | 0.834 | 0.885 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.819 | 0.868 | 0.816 | 0.865 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `RACORN1` | 0.926 | 3.809 | 4.453 | 3.799 | 4.449 | 16938.1 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.713 | 1.914 | 1.709 | 1.911 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.625 | 1.828 | 1.623 | 1.825 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.504 | 1.567 | 1.501 | 1.564 | 7507.0 |
| `equality` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.733 | 1.849 | 1.730 | 1.846 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `RACORN1` | 0.900 | 3.228 | 3.721 | 3.225 | 3.711 | 11297.2 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 3.096 | 3.499 | 3.093 | 3.496 | 12504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.994 | 2.328 | 2.526 | 2.325 | 2.523 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.996 | 3.216 | 3.921 | 3.214 | 3.919 | 18470.3 |
| `equality` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 0.994 | 2.950 | 3.086 | 2.947 | 3.083 | 21504.6 |
| `equality` | `uncorrelated` | 25.00% | `RACORN1` | 0.832 | 2.811 | 3.045 | 2.808 | 3.042 | 5982.3 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 5.136 | 5.493 | 5.134 | 5.488 | 25004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.970 | 3.172 | 3.423 | 3.170 | 3.420 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 4.444 | 4.586 | 4.442 | 4.583 | 30828.1 |
| `equality` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.972 | 4.169 | 4.316 | 4.166 | 4.313 | 35004.5 |
| `equality` | `uncorrelated` | 50.00% | `RACORN1` | 0.828 | 3.296 | 3.548 | 3.288 | 3.545 | 3598.7 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.019 | 0.035 | 0.018 | 6.155 | 20.8 |
| `equality` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.019 | 0.023 | 0.019 | 0.023 | 20.8 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.028 | 0.036 | 0.028 | 0.035 | 20.8 |
| `equality` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.028 | 0.034 | 0.027 | 0.034 | 20.8 |
| `equality` | `positive` | 0.05% | `RACORN1` | 0.942 | 12.092 | 12.904 | 12.090 | 40.432 | 46512.3 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.026 | 0.042 | 0.025 | 0.041 | 51.5 |
| `equality` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.025 | 0.031 | 0.024 | 0.030 | 51.5 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.045 | 0.034 | 0.044 | 51.5 |
| `equality` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.034 | 0.043 | 0.033 | 0.042 | 51.5 |
| `equality` | `positive` | 0.10% | `RACORN1` | 0.966 | 12.039 | 12.220 | 12.035 | 12.219 | 46504.6 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.066 | 0.079 | 0.065 | 0.078 | 258.5 |
| `equality` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.078 | 0.099 | 0.078 | 0.098 | 517.1 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.075 | 0.092 | 0.075 | 0.091 | 258.5 |
| `equality` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.075 | 0.090 | 0.074 | 0.086 | 258.5 |
| `equality` | `positive` | 0.50% | `RACORN1` | 0.944 | 8.840 | 9.556 | 8.836 | 9.554 | 38853.0 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.116 | 0.137 | 0.116 | 0.136 | 509.3 |
| `equality` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.134 | 0.150 | 0.133 | 0.150 | 1018.6 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.129 | 0.153 | 0.128 | 0.152 | 509.3 |
| `equality` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.127 | 0.144 | 0.126 | 0.143 | 509.3 |
| `equality` | `positive` | 1.00% | `RACORN1` | 0.974 | 6.470 | 7.176 | 6.468 | 7.174 | 30825.8 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.738 | 0.847 | 0.736 | 0.844 | 2508.8 |
| `equality` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.766 | 0.820 | 0.764 | 0.817 | 5017.7 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.753 | 0.785 | 0.751 | 0.783 | 2508.8 |
| `equality` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.753 | 0.796 | 0.751 | 0.793 | 2508.8 |
| `equality` | `positive` | 5.00% | `RACORN1` | 0.924 | 3.499 | 4.217 | 3.496 | 4.215 | 15719.2 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.581 | 1.762 | 1.579 | 1.759 | 5008.5 |
| `equality` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 0.998 | 1.519 | 1.683 | 1.516 | 1.681 | 9008.5 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.996 | 1.391 | 1.462 | 1.386 | 1.459 | 7512.4 |
| `equality` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.608 | 1.673 | 1.606 | 1.667 | 5008.5 |
| `equality` | `positive` | 10.00% | `RACORN1` | 0.886 | 2.949 | 3.709 | 2.946 | 3.706 | 10206.1 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 3.273 | 3.421 | 3.271 | 3.418 | 12509.2 |
| `equality` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.990 | 2.469 | 2.601 | 2.466 | 2.598 | 16509.2 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.401 | 4.078 | 3.398 | 4.075 | 18416.5 |
| `equality` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 0.990 | 3.186 | 3.305 | 3.182 | 3.287 | 21509.6 |
| `equality` | `positive` | 25.00% | `RACORN1` | 0.850 | 3.037 | 3.458 | 3.035 | 3.455 | 5483.9 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 5.005 | 5.110 | 5.002 | 5.108 | 25012.4 |
| `equality` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.968 | 3.038 | 3.173 | 3.035 | 3.170 | 29012.4 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.992 | 4.222 | 4.455 | 4.219 | 4.452 | 30678.1 |
| `equality` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.962 | 4.101 | 4.438 | 4.098 | 4.435 | 35012.9 |
| `equality` | `positive` | 50.00% | `RACORN1` | 0.822 | 3.210 | 3.491 | 3.207 | 3.489 | 3408.7 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.025 | 0.043 | 0.025 | 0.040 | 21.9 |
| `equality` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.023 | 0.034 | 0.022 | 0.034 | 21.9 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.035 | 0.092 | 0.034 | 0.091 | 21.9 |
| `equality` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.035 | 0.044 | 0.034 | 0.043 | 21.9 |
| `equality` | `adversarial` | 0.05% | `RACORN1` | 0.937 | 16.325 | 19.373 | 16.322 | 19.369 | 46510.9 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.044 | 0.059 | 0.043 | 0.057 | 49.3 |
| `equality` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.044 | 0.051 | 0.044 | 0.050 | 49.3 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.078 | 0.053 | 0.077 | 49.3 |
| `equality` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.052 | 0.062 | 0.052 | 0.061 | 49.3 |
| `equality` | `adversarial` | 0.10% | `RACORN1` | 0.934 | 13.759 | 18.649 | 13.757 | 18.644 | 46511.2 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.187 | 0.204 | 0.185 | 0.203 | 250.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.198 | 0.226 | 0.197 | 0.226 | 500.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.198 | 0.225 | 0.197 | 0.225 | 250.0 |
| `equality` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.199 | 0.211 | 0.198 | 0.211 | 250.0 |
| `equality` | `adversarial` | 0.50% | `RACORN1` | 0.946 | 9.747 | 11.744 | 9.746 | 11.741 | 41174.3 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.378 | 0.397 | 0.378 | 0.396 | 500.6 |
| `equality` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.397 | 0.429 | 0.397 | 0.428 | 1001.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.396 | 0.428 | 0.395 | 0.427 | 500.6 |
| `equality` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.393 | 0.455 | 0.392 | 0.453 | 500.6 |
| `equality` | `adversarial` | 1.00% | `RACORN1` | 0.940 | 8.355 | 10.298 | 8.353 | 10.295 | 34871.7 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.586 | 1.709 | 1.584 | 1.705 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.615 | 1.703 | 1.612 | 1.700 | 5004.7 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.623 | 1.704 | 1.621 | 1.697 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.613 | 1.691 | 1.610 | 1.688 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `RACORN1` | 0.930 | 5.681 | 7.961 | 5.678 | 7.942 | 18545.4 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.672 | 2.918 | 2.669 | 2.914 | 5004.7 |
| `equality` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.615 | 2.743 | 2.610 | 2.740 | 9004.7 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.996 | 2.497 | 2.599 | 2.492 | 2.596 | 7506.8 |
| `equality` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.696 | 2.792 | 2.693 | 2.790 | 5004.7 |
| `equality` | `adversarial` | 10.00% | `RACORN1` | 0.934 | 4.613 | 5.555 | 4.611 | 5.552 | 11836.9 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 3.946 | 4.169 | 3.944 | 4.165 | 12509.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.988 | 3.149 | 3.296 | 3.146 | 3.293 | 16509.7 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.996 | 4.063 | 4.869 | 4.060 | 4.859 | 18508.6 |
| `equality` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 0.988 | 3.874 | 3.995 | 3.867 | 3.992 | 21509.8 |
| `equality` | `adversarial` | 25.00% | `RACORN1` | 0.854 | 3.871 | 4.310 | 3.868 | 4.308 | 6238.2 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 5.708 | 5.894 | 5.705 | 5.889 | 25019.1 |
| `equality` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.966 | 3.782 | 3.994 | 3.779 | 3.991 | 29019.1 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.994 | 4.983 | 5.213 | 4.980 | 5.210 | 30920.6 |
| `equality` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.968 | 4.749 | 4.894 | 4.746 | 4.880 | 35020.1 |
| `equality` | `adversarial` | 50.00% | `RACORN1` | 0.834 | 3.821 | 4.074 | 3.818 | 4.072 | 3682.6 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.023 | 0.033 | 0.023 | 0.031 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.024 | 0.037 | 0.023 | 0.037 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.044 | 0.033 | 0.043 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.034 | 0.038 | 0.033 | 0.038 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `RACORN1` | 0.946 | 12.031 | 12.464 | 12.029 | 12.462 | 46520.6 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.027 | 0.043 | 0.026 | 0.042 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.028 | 0.042 | 0.027 | 0.041 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.037 | 0.043 | 0.036 | 0.042 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.037 | 0.043 | 0.036 | 0.043 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `RACORN1` | 0.956 | 12.030 | 12.415 | 12.028 | 12.413 | 46512.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.060 | 0.083 | 0.059 | 0.082 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.070 | 0.085 | 0.069 | 0.084 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.072 | 0.085 | 0.071 | 0.085 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.071 | 0.076 | 0.071 | 0.075 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `RACORN1` | 0.968 | 9.513 | 11.134 | 9.511 | 11.132 | 39799.2 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.105 | 0.138 | 0.104 | 0.137 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.118 | 0.144 | 0.117 | 0.143 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.118 | 0.135 | 0.117 | 0.134 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.119 | 0.135 | 0.118 | 0.134 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `RACORN1` | 0.960 | 9.005 | 12.303 | 8.995 | 12.299 | 32546.9 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.601 | 0.740 | 0.598 | 0.736 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.642 | 0.710 | 0.640 | 0.707 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.638 | 0.737 | 0.636 | 0.735 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.629 | 0.666 | 0.627 | 0.664 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `RACORN1` | 0.942 | 3.800 | 4.868 | 3.797 | 4.865 | 16966.5 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.146 | 1.316 | 1.143 | 1.312 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.088 | 1.182 | 1.085 | 1.179 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.992 | 0.955 | 1.020 | 0.952 | 1.018 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.168 | 1.210 | 1.166 | 1.207 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `RACORN1` | 0.906 | 2.859 | 3.460 | 2.856 | 3.457 | 11261.5 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 2.342 | 2.661 | 2.339 | 2.658 | 12500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.988 | 1.518 | 1.659 | 1.516 | 1.655 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.994 | 2.362 | 3.071 | 2.359 | 3.069 | 18472.4 |
| `range` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 0.986 | 2.225 | 2.289 | 2.222 | 2.286 | 21500.0 |
| `range` | `uncorrelated` | 25.00% | `RACORN1` | 0.856 | 2.159 | 2.405 | 2.156 | 2.402 | 5983.2 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 4.137 | 4.410 | 4.135 | 4.406 | 25000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.970 | 2.183 | 2.386 | 2.180 | 2.383 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.996 | 3.435 | 3.682 | 3.432 | 3.678 | 30844.1 |
| `range` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.974 | 3.210 | 3.317 | 3.206 | 3.314 | 35000.0 |
| `range` | `uncorrelated` | 50.00% | `RACORN1` | 0.838 | 2.257 | 2.447 | 2.254 | 2.445 | 3617.4 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.025 | 0.037 | 0.024 | 0.035 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.024 | 0.028 | 0.024 | 0.027 | 25.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.035 | 0.052 | 0.034 | 0.051 | 25.0 |
| `range` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.035 | 0.046 | 0.034 | 0.045 | 25.0 |
| `range` | `positive` | 0.05% | `RACORN1` | 0.966 | 12.044 | 13.552 | 12.043 | 13.549 | 46514.9 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.030 | 0.045 | 0.029 | 0.042 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.029 | 0.035 | 0.029 | 0.034 | 50.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.039 | 0.056 | 0.038 | 0.055 | 50.0 |
| `range` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.039 | 0.051 | 0.039 | 0.051 | 50.0 |
| `range` | `positive` | 0.10% | `RACORN1` | 0.976 | 12.067 | 15.164 | 12.063 | 15.161 | 46516.9 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.067 | 0.088 | 0.066 | 0.087 | 250.0 |
| `range` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.082 | 0.102 | 0.081 | 0.101 | 500.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.079 | 0.089 | 0.078 | 0.089 | 250.0 |
| `range` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.078 | 0.099 | 0.077 | 0.098 | 250.0 |
| `range` | `positive` | 0.50% | `RACORN1` | 0.960 | 8.927 | 10.133 | 8.919 | 10.122 | 38494.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.118 | 0.142 | 0.117 | 0.141 | 500.0 |
| `range` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.133 | 0.152 | 0.132 | 0.151 | 1000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.129 | 0.158 | 0.128 | 0.157 | 500.0 |
| `range` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.128 | 0.161 | 0.128 | 0.160 | 500.0 |
| `range` | `positive` | 1.00% | `RACORN1` | 0.960 | 6.671 | 7.831 | 6.669 | 7.828 | 30720.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.638 | 0.742 | 0.635 | 0.739 | 2500.0 |
| `range` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.643 | 0.680 | 0.641 | 0.678 | 5000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.630 | 0.720 | 0.628 | 0.717 | 2500.0 |
| `range` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.631 | 0.654 | 0.628 | 0.651 | 2500.0 |
| `range` | `positive` | 5.00% | `RACORN1` | 0.930 | 3.278 | 3.922 | 3.275 | 3.920 | 15263.8 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.168 | 1.365 | 1.165 | 1.361 | 5000.0 |
| `range` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.100 | 1.164 | 1.098 | 1.161 | 9000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 0.955 | 1.050 | 0.952 | 1.040 | 7500.0 |
| `range` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.179 | 1.211 | 1.177 | 1.208 | 5000.0 |
| `range` | `positive` | 10.00% | `RACORN1` | 0.892 | 2.373 | 2.989 | 2.370 | 2.986 | 9676.2 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 2.324 | 2.647 | 2.321 | 2.644 | 12500.0 |
| `range` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.994 | 1.528 | 1.617 | 1.526 | 1.614 | 16500.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.996 | 2.379 | 2.819 | 2.376 | 2.816 | 18336.4 |
| `range` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 0.996 | 2.235 | 2.543 | 2.232 | 2.540 | 21500.0 |
| `range` | `positive` | 25.00% | `RACORN1` | 0.840 | 1.958 | 2.438 | 1.955 | 2.408 | 5214.8 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 4.156 | 4.315 | 4.153 | 4.313 | 25000.0 |
| `range` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.966 | 2.197 | 2.360 | 2.195 | 2.357 | 29000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.994 | 3.313 | 3.670 | 3.310 | 3.667 | 30522.1 |
| `range` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.966 | 3.225 | 3.337 | 3.221 | 3.334 | 34993.3 |
| `range` | `positive` | 50.00% | `RACORN1` | 0.822 | 2.209 | 2.492 | 2.207 | 2.489 | 3249.7 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.023 | 0.032 | 0.023 | 0.031 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.024 | 0.035 | 0.024 | 0.034 | 25.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.033 | 0.041 | 0.033 | 0.040 | 25.0 |
| `range` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.034 | 0.042 | 0.034 | 0.041 | 25.0 |
| `range` | `adversarial` | 0.05% | `RACORN1` | 0.888 | 12.066 | 12.695 | 12.051 | 12.664 | 46521.9 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.027 | 0.037 | 0.027 | 0.035 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.028 | 0.039 | 0.028 | 0.038 | 50.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.039 | 0.048 | 0.038 | 0.047 | 50.0 |
| `range` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.038 | 0.046 | 0.038 | 0.045 | 50.0 |
| `range` | `adversarial` | 0.10% | `RACORN1` | 0.918 | 12.025 | 12.389 | 12.022 | 12.382 | 46514.5 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.061 | 0.072 | 0.060 | 0.070 | 250.0 |
| `range` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.072 | 0.086 | 0.071 | 0.085 | 500.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.073 | 0.085 | 0.072 | 0.084 | 250.0 |
| `range` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.072 | 0.082 | 0.071 | 0.081 | 250.0 |
| `range` | `adversarial` | 0.50% | `RACORN1` | 0.932 | 9.855 | 11.260 | 9.853 | 11.258 | 41511.7 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.107 | 0.126 | 0.106 | 0.125 | 500.0 |
| `range` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.122 | 0.142 | 0.121 | 0.141 | 1000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.123 | 0.143 | 0.122 | 0.142 | 500.0 |
| `range` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.121 | 0.139 | 0.121 | 0.138 | 500.0 |
| `range` | `adversarial` | 1.00% | `RACORN1` | 0.958 | 7.719 | 9.900 | 7.717 | 9.898 | 35753.4 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.594 | 0.635 | 0.591 | 0.632 | 2500.0 |
| `range` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.632 | 0.696 | 0.630 | 0.692 | 5000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.627 | 0.658 | 0.624 | 0.655 | 2500.0 |
| `range` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.627 | 0.657 | 0.625 | 0.655 | 2500.0 |
| `range` | `adversarial` | 5.00% | `RACORN1` | 0.924 | 4.618 | 6.299 | 4.616 | 6.296 | 21511.1 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 1.141 | 1.189 | 1.138 | 1.186 | 5000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.092 | 1.162 | 1.089 | 1.158 | 9000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.994 | 0.951 | 1.050 | 0.949 | 1.046 | 7500.0 |
| `range` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.175 | 1.228 | 1.173 | 1.226 | 5000.0 |
| `range` | `adversarial` | 10.00% | `RACORN1` | 0.886 | 3.333 | 5.351 | 3.325 | 5.348 | 14986.6 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 2.311 | 2.592 | 2.308 | 2.589 | 12500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.982 | 1.514 | 1.669 | 1.511 | 1.666 | 16500.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.990 | 2.395 | 3.710 | 2.392 | 3.706 | 18548.9 |
| `range` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 0.986 | 2.215 | 2.304 | 2.211 | 2.300 | 21500.0 |
| `range` | `adversarial` | 25.00% | `RACORN1` | 0.848 | 2.259 | 3.545 | 2.257 | 3.542 | 7831.6 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 4.131 | 4.382 | 4.128 | 4.379 | 25000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.958 | 2.181 | 2.364 | 2.179 | 2.361 | 29000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.992 | 3.572 | 4.062 | 3.569 | 4.059 | 31204.4 |
| `range` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.960 | 3.212 | 3.336 | 3.209 | 3.333 | 35000.0 |
| `range` | `adversarial` | 50.00% | `RACORN1` | 0.840 | 2.346 | 2.998 | 2.344 | 2.995 | 4254.9 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.037 | 0.047 | 0.036 | 0.045 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.036 | 0.049 | 0.036 | 0.048 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.060 | 0.047 | 0.059 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.047 | 0.054 | 0.046 | 0.054 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `RACORN1` | 0.992 | 12.024 | 12.437 | 12.022 | 12.434 | 46525.1 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.044 | 0.060 | 0.044 | 0.058 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.043 | 0.054 | 0.042 | 0.054 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.061 | 0.053 | 0.061 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.054 | 0.062 | 0.053 | 0.062 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `RACORN1` | 0.968 | 12.027 | 12.706 | 12.025 | 12.703 | 46512.9 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.105 | 0.120 | 0.105 | 0.118 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.111 | 0.123 | 0.111 | 0.122 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.112 | 0.128 | 0.111 | 0.127 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.112 | 0.128 | 0.112 | 0.127 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `RACORN1` | 0.966 | 9.270 | 9.806 | 9.268 | 9.798 | 40031.6 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.231 | 0.262 | 0.230 | 0.261 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.248 | 0.288 | 0.247 | 0.281 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.246 | 0.282 | 0.245 | 0.280 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.249 | 0.289 | 0.248 | 0.283 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `RACORN1` | 0.950 | 6.018 | 7.535 | 6.016 | 7.532 | 28781.5 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.023 | 1.119 | 1.020 | 1.115 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.062 | 1.110 | 1.059 | 1.108 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.055 | 1.102 | 1.053 | 1.099 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.051 | 1.091 | 1.048 | 1.088 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `RACORN1` | 0.934 | 5.218 | 6.131 | 5.215 | 6.127 | 17565.3 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.301 | 4.991 | 2.298 | 2.487 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.263 | 2.339 | 2.260 | 2.336 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.992 | 2.071 | 2.204 | 2.068 | 2.201 | 7728.2 |
| `compound` | `uncorrelated` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.279 | 2.337 | 2.276 | 2.335 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `RACORN1` | 0.862 | 4.438 | 5.028 | 4.435 | 5.025 | 11180.5 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 3.587 | 3.901 | 3.584 | 3.897 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontQuantExactSIMD` | 0.998 | 3.225 | 3.397 | 3.222 | 3.394 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.996 | 3.249 | 3.367 | 3.246 | 3.364 | 11423.4 |
| `compound` | `uncorrelated` | 25.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.574 | 3.639 | 3.572 | 3.637 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `RACORN1` | 0.852 | 4.374 | 4.862 | 4.372 | 4.859 | 8580.3 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 5.912 | 6.419 | 5.907 | 6.415 | 17190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontQuantExactSIMD` | 0.978 | 4.663 | 4.837 | 4.660 | 4.834 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.994 | 5.889 | 6.130 | 5.885 | 6.127 | 23504.0 |
| `compound` | `uncorrelated` | 50.00% | `QuantGraphBudgetHNSW` | 0.978 | 5.493 | 5.641 | 5.490 | 5.633 | 26565.1 |
| `compound` | `uncorrelated` | 50.00% | `RACORN1` | 0.826 | 5.056 | 5.337 | 5.054 | 5.334 | 4829.9 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.049 | 0.057 | 0.048 | 0.056 | 29.5 |
| `compound` | `positive` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.048 | 0.059 | 0.048 | 0.059 | 29.5 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.059 | 0.068 | 0.058 | 0.067 | 29.5 |
| `compound` | `positive` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.058 | 0.081 | 0.058 | 0.080 | 29.5 |
| `compound` | `positive` | 0.05% | `RACORN1` | 0.942 | 11.923 | 12.646 | 11.922 | 12.643 | 46528.0 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.066 | 0.078 | 0.065 | 0.077 | 57.9 |
| `compound` | `positive` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.065 | 0.095 | 0.064 | 0.094 | 62.3 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.075 | 0.090 | 0.074 | 0.090 | 57.9 |
| `compound` | `positive` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.075 | 0.085 | 0.075 | 0.085 | 57.9 |
| `compound` | `positive` | 0.10% | `RACORN1` | 0.950 | 12.103 | 16.643 | 12.102 | 16.639 | 46516.8 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.217 | 0.356 | 0.216 | 0.354 | 286.5 |
| `compound` | `positive` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.227 | 0.362 | 0.226 | 0.360 | 572.9 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.229 | 0.337 | 0.228 | 0.336 | 286.5 |
| `compound` | `positive` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.373 | 0.521 | 0.371 | 0.519 | 286.5 |
| `compound` | `positive` | 0.50% | `RACORN1` | 0.960 | 9.193 | 13.583 | 9.190 | 13.553 | 38440.5 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.395 | 0.522 | 0.394 | 0.520 | 466.9 |
| `compound` | `positive` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.418 | 0.514 | 0.417 | 0.513 | 933.8 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.406 | 0.504 | 0.405 | 0.502 | 466.9 |
| `compound` | `positive` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.409 | 0.507 | 0.408 | 0.506 | 466.9 |
| `compound` | `positive` | 1.00% | `RACORN1` | 0.952 | 7.281 | 8.816 | 7.279 | 8.813 | 32574.6 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.952 | 2.199 | 1.950 | 2.195 | 2682.2 |
| `compound` | `positive` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.939 | 2.154 | 1.936 | 2.150 | 5364.4 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.928 | 2.132 | 1.925 | 2.129 | 2682.2 |
| `compound` | `positive` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.940 | 2.154 | 1.937 | 2.151 | 2682.2 |
| `compound` | `positive` | 5.00% | `RACORN1` | 0.898 | 4.588 | 5.304 | 4.585 | 5.300 | 15567.1 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 3.341 | 3.725 | 3.339 | 3.721 | 6902.2 |
| `compound` | `positive` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 3.052 | 3.259 | 3.049 | 3.257 | 10902.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.994 | 3.030 | 3.243 | 3.027 | 3.240 | 10349.9 |
| `compound` | `positive` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.367 | 3.725 | 3.364 | 3.722 | 6902.2 |
| `compound` | `positive` | 10.00% | `RACORN1` | 0.878 | 4.175 | 4.676 | 4.172 | 4.673 | 8672.2 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 10.206 | 15.132 | 10.201 | 15.126 | 28729.4 |
| `compound` | `positive` | 25.00% | `UpfrontQuantExactSIMD` | 0.964 | 6.919 | 10.020 | 6.915 | 10.014 | 32729.4 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.992 | 7.239 | 7.580 | 7.229 | 7.576 | 34046.3 |
| `compound` | `positive` | 25.00% | `QuantGraphBudgetHNSW` | 0.964 | 7.218 | 7.691 | 7.212 | 7.686 | 39007.1 |
| `compound` | `positive` | 25.00% | `RACORN1` | 0.810 | 5.643 | 6.279 | 5.640 | 6.276 | 3153.3 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 11.174 | 11.849 | 11.171 | 11.844 | 47751.4 |
| `compound` | `positive` | 50.00% | `UpfrontQuantExactSIMD` | 0.930 | 7.177 | 7.546 | 7.173 | 7.542 | 51751.4 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.986 | 8.218 | 8.740 | 8.215 | 8.722 | 51871.3 |
| `compound` | `positive` | 50.00% | `QuantGraphBudgetHNSW` | 0.932 | 8.666 | 9.067 | 8.662 | 9.063 | 58405.9 |
| `compound` | `positive` | 50.00% | `RACORN1` | 0.772 | 6.793 | 7.127 | 6.790 | 7.123 | 2140.2 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.036 | 0.050 | 0.036 | 0.049 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontQuantExactSIMD` | 1.000 | 0.036 | 0.053 | 0.035 | 0.052 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.046 | 0.053 | 0.046 | 0.052 | 29.0 |
| `compound` | `adversarial` | 0.05% | `QuantGraphBudgetHNSW` | 1.000 | 0.047 | 0.052 | 0.046 | 0.051 | 29.0 |
| `compound` | `adversarial` | 0.05% | `RACORN1` | 0.922 | 12.069 | 13.149 | 12.067 | 13.146 | 46511.3 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.044 | 0.061 | 0.044 | 0.060 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontQuantExactSIMD` | 1.000 | 0.043 | 0.054 | 0.043 | 0.054 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.055 | 0.073 | 0.055 | 0.073 | 58.0 |
| `compound` | `adversarial` | 0.10% | `QuantGraphBudgetHNSW` | 1.000 | 0.055 | 0.068 | 0.054 | 0.067 | 58.0 |
| `compound` | `adversarial` | 0.10% | `RACORN1` | 0.932 | 12.086 | 12.902 | 12.084 | 12.898 | 46515.3 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.109 | 0.147 | 0.108 | 0.146 | 245.5 |
| `compound` | `adversarial` | 0.50% | `UpfrontQuantExactSIMD` | 1.000 | 0.121 | 0.153 | 0.120 | 0.152 | 491.0 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.130 | 0.208 | 0.129 | 0.207 | 245.5 |
| `compound` | `adversarial` | 0.50% | `QuantGraphBudgetHNSW` | 1.000 | 0.119 | 0.142 | 0.118 | 0.142 | 245.5 |
| `compound` | `adversarial` | 0.50% | `RACORN1` | 0.934 | 10.200 | 12.360 | 10.198 | 12.356 | 41426.6 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.213 | 0.304 | 0.212 | 0.302 | 549.9 |
| `compound` | `adversarial` | 1.00% | `UpfrontQuantExactSIMD` | 1.000 | 0.228 | 0.306 | 0.227 | 0.305 | 1099.8 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.223 | 0.296 | 0.222 | 0.295 | 549.9 |
| `compound` | `adversarial` | 1.00% | `QuantGraphBudgetHNSW` | 1.000 | 0.219 | 0.292 | 0.218 | 0.291 | 549.9 |
| `compound` | `adversarial` | 1.00% | `RACORN1` | 0.934 | 8.164 | 10.615 | 8.161 | 10.612 | 34922.0 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.168 | 1.460 | 1.165 | 1.457 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `UpfrontQuantExactSIMD` | 1.000 | 1.178 | 1.392 | 1.174 | 1.389 | 5220.6 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.174 | 1.345 | 1.171 | 1.342 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `QuantGraphBudgetHNSW` | 1.000 | 1.174 | 1.353 | 1.171 | 1.350 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `RACORN1` | 0.908 | 5.038 | 7.410 | 5.035 | 7.407 | 21308.5 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.152 | 2.346 | 2.148 | 2.342 | 4130.9 |
| `compound` | `adversarial` | 10.00% | `UpfrontQuantExactSIMD` | 1.000 | 2.191 | 2.254 | 2.188 | 2.250 | 8112.6 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.007 | 2.171 | 2.004 | 2.168 | 5634.9 |
| `compound` | `adversarial` | 10.00% | `QuantGraphBudgetHNSW` | 1.000 | 2.193 | 2.374 | 2.191 | 2.371 | 4130.9 |
| `compound` | `adversarial` | 10.00% | `RACORN1` | 0.902 | 4.870 | 6.746 | 4.866 | 6.743 | 16598.8 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 3.382 | 3.786 | 3.378 | 3.782 | 7899.3 |
| `compound` | `adversarial` | 25.00% | `UpfrontQuantExactSIMD` | 0.996 | 3.050 | 3.172 | 3.047 | 3.168 | 11899.3 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.996 | 3.060 | 3.952 | 3.057 | 3.948 | 11905.6 |
| `compound` | `adversarial` | 25.00% | `QuantGraphBudgetHNSW` | 1.000 | 3.418 | 3.989 | 3.414 | 3.985 | 8424.3 |
| `compound` | `adversarial` | 25.00% | `RACORN1` | 0.858 | 4.700 | 6.916 | 4.697 | 6.913 | 10935.5 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 7.047 | 9.368 | 7.043 | 9.363 | 19111.1 |
| `compound` | `adversarial` | 50.00% | `UpfrontQuantExactSIMD` | 0.976 | 4.720 | 5.526 | 4.717 | 5.522 | 23111.1 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.990 | 6.174 | 7.247 | 6.167 | 7.243 | 25586.9 |
| `compound` | `adversarial` | 50.00% | `QuantGraphBudgetHNSW` | 0.974 | 5.814 | 6.191 | 5.810 | 6.180 | 28639.6 |
| `compound` | `adversarial` | 50.00% | `RACORN1` | 0.816 | 5.092 | 6.313 | 5.088 | 6.310 | 5310.8 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 32/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontQuantExactSIMD`: ≤ ExactSIMD p50 in 40/72 cells; ≤ UpfrontQuantExactSIMD p50 in 72/72 cells; 10/72 cells below 0.98 recall (worst 0.930).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 24/72 cells; ≤ UpfrontQuantExactSIMD p50 in 27/72 cells; 0/72 cells below 0.98 recall (worst 0.986).
- `QuantGraphBudgetHNSW`: ≤ ExactSIMD p50 in 21/72 cells; ≤ UpfrontQuantExactSIMD p50 in 19/72 cells; 10/72 cells below 0.98 recall (worst 0.932).
- `RACORN1`: ≤ ExactSIMD p50 in 16/72 cells; ≤ UpfrontQuantExactSIMD p50 in 2/72 cells; 71/72 cells below 0.98 recall (worst 0.772).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4267774 |
| `fp32_vectors` | 20000268 | 18577009 |
| `roaring_predicate_index` | 1963844 | 1309296 |
| `quant_1bit_sidecar` | 800266 | 691814 |
| `anchor_atlas` | 0 | 0 |
| `ivf_lists` | 0 | 0 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 21964112 | 19886305 | 0.407 | 0.870 | 1.098 | 1.070 |
| `UpfrontQuantExactSIMD` | 22764378 | 20578119 | 0.422 | 0.901 | 1.138 | 1.108 |
| `BudgetQuantHNSW` | 56766128 | 24845893 | 1.051 | 1.088 | 2.838 | 1.337 |
| `QuantGraphBudgetHNSW` | 56766128 | 24845893 | 1.051 | 1.088 | 2.838 | 1.337 |
| `RACORN1` | 55965862 | 24154079 | 1.036 | 1.057 | 2.798 | 1.300 |

### GloVe UpfrontQuantExactSIMD rerank sweep

| Selectivity | rerank_k | Recall@10 | p50 ms | p99 ms |
|---:|---:|---:|---:|---:|
| 0.05% | 4000 | 1.000 | 0.023 | 0.045 |
| 0.05% | 8000 | 1.000 | 0.021 | 0.036 |
| 0.05% | 16000 | 1.000 | 0.021 | 0.027 |
| 0.10% | 4000 | 1.000 | 0.029 | 0.065 |
| 0.10% | 8000 | 1.000 | 0.027 | 0.045 |
| 0.10% | 16000 | 1.000 | 0.026 | 0.044 |
| 0.50% | 4000 | 1.000 | 0.088 | 0.133 |
| 0.50% | 8000 | 1.000 | 0.076 | 0.089 |
| 0.50% | 16000 | 1.000 | 0.073 | 0.092 |
| 1.00% | 4000 | 1.000 | 0.154 | 0.225 |
| 1.00% | 8000 | 1.000 | 0.136 | 0.167 |
| 1.00% | 16000 | 1.000 | 0.133 | 0.151 |
| 5.00% | 4000 | 1.000 | 0.844 | 0.953 |
| 5.00% | 8000 | 1.000 | 0.829 | 0.861 |
| 5.00% | 16000 | 1.000 | 0.820 | 0.875 |
| 10.00% | 4000 | 1.000 | 1.630 | 2.050 |
| 10.00% | 8000 | 1.000 | 1.713 | 1.786 |
| 10.00% | 16000 | 1.000 | 1.801 | 1.876 |
| 25.00% | 4000 | 0.994 | 2.229 | 2.651 |
| 25.00% | 8000 | 1.000 | 2.661 | 2.932 |
| 25.00% | 16000 | 1.000 | 3.096 | 3.161 |
| 50.00% | 4000 | 0.970 | 3.195 | 3.628 |
| 50.00% | 8000 | 0.996 | 3.636 | 4.318 |
| 50.00% | 16000 | 1.000 | 4.461 | 5.775 |

## 1M `UpfrontQuantExactSIMD` latency probe

N=**1000000**, D=**384**, Q=**20**, `hard_intrinsic`, `equality` / `uncorrelated`. HNSW graph built: **False**. Sidecar build wall/CPU **2.03s / 2.03s**.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1.00% | `ExactSIMD` | 1.000 | 5.578 | 5.846 | 5.575 | 5.842 | 5.573 | 10045.2 |
| 1.00% | `UpfrontQuantExactSIMD` | 0.995 | 3.214 | 3.340 | 3.210 | 3.336 | 3.231 | 14045.2 |
| 1.00% | `UpfrontQuantExactSIMD@4000` | 0.995 | 3.156 | 3.320 | 3.153 | 3.317 | 3.158 | 14045.2 |
| 1.00% | `UpfrontQuantExactSIMD@8000` | 1.000 | 4.899 | 5.171 | 4.891 | 5.167 | 4.919 | 18045.2 |
| 1.00% | `UpfrontQuantExactSIMD@16000` | 1.000 | 5.956 | 6.746 | 5.953 | 6.739 | 6.072 | 20090.4 |
| 5.00% | `ExactSIMD` | 1.000 | 53.757 | 61.951 | 53.741 | 61.903 | 55.103 | 50055.5 |
| 5.00% | `UpfrontQuantExactSIMD` | 0.975 | 17.653 | 17.980 | 17.650 | 17.975 | 17.665 | 54055.5 |
| 5.00% | `UpfrontQuantExactSIMD@4000` | 0.975 | 17.591 | 18.321 | 17.562 | 17.962 | 17.563 | 54055.5 |
| 5.00% | `UpfrontQuantExactSIMD@8000` | 0.995 | 19.550 | 20.574 | 19.547 | 20.569 | 19.587 | 58055.5 |
| 5.00% | `UpfrontQuantExactSIMD@16000` | 1.000 | 24.104 | 25.234 | 24.100 | 25.230 | 24.158 | 66055.5 |
| 10.00% | `ExactSIMD` | 1.000 | 122.335 | 155.145 | 122.298 | 155.138 | 124.961 | 100043.8 |
| 10.00% | `UpfrontQuantExactSIMD` | 0.985 | 29.231 | 29.571 | 29.212 | 29.565 | 29.226 | 104043.8 |
| 10.00% | `UpfrontQuantExactSIMD@4000` | 0.985 | 29.151 | 29.662 | 29.101 | 29.655 | 29.139 | 104043.8 |
| 10.00% | `UpfrontQuantExactSIMD@8000` | 0.990 | 32.239 | 32.939 | 32.229 | 32.934 | 32.224 | 108043.8 |
| 10.00% | `UpfrontQuantExactSIMD@16000` | 1.000 | 38.472 | 41.180 | 38.466 | 41.173 | 38.687 | 116043.8 |
| 25.00% | `ExactSIMD` | 1.000 | 352.939 | 467.769 | 352.926 | 466.307 | 364.224 | 250060.2 |
| 25.00% | `UpfrontQuantExactSIMD` | 0.955 | 46.062 | 48.545 | 46.045 | 48.538 | 46.310 | 254060.2 |
| 25.00% | `UpfrontQuantExactSIMD@4000` | 0.955 | 46.057 | 52.670 | 46.046 | 52.663 | 46.446 | 254060.2 |
| 25.00% | `UpfrontQuantExactSIMD@8000` | 0.975 | 49.567 | 50.383 | 49.549 | 50.361 | 49.531 | 258060.2 |
| 25.00% | `UpfrontQuantExactSIMD@16000` | 0.995 | 55.604 | 63.535 | 55.577 | 63.517 | 56.078 | 266060.2 |

RAM: FP32 vectors **1536000000 bytes**, 1-bit sidecar **48000000 bytes**, predicate index **38320000 bytes**, UpfrontQuant total **1622320000 bytes**.

### 1M storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 0 | 0 |
| `fp32_vectors` | 1536000268 | 1422599723 |
| `roaring_predicate_index` | 39384784 | 27304319 |
| `quant_1bit_sidecar` | 48000266 | 48014892 |
| `anchor_atlas` | 0 | 0 |
| `ivf_lists` | 0 | 0 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1575385052 | 1449904042 | 0.000 | 0.000 | 1.026 | 1.019 |
| `UpfrontQuantExactSIMD` | 1623385318 | 1497918934 | 0.000 | 0.000 | 1.057 | 1.053 |

## Scale crossover vs `UpfrontQuantExactSIMD`

BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in **86/216** cells. QuantGraphBudgetHNSW beat UpfrontQuantExactSIMD p50 in **66/216** cells.

First BudgetQuantHNSW win: N=50000 equality/uncorrelated/s=0.005 (Budget 0.132 ms vs Upfront 0.141 ms).
First QuantGraphBudgetHNSW win: N=50000 equality/uncorrelated/s=0.005 (QuantGraph 0.130 ms vs Upfront 0.141 ms).

## Honest verdict

- hard_intrinsic N=50000: ExactSIMD Recall@10=1.000 (min 1.000) p50=4.197 ms p99=5.433 ms CPU p50=4.195 ms; UpfrontQuantExactSIMD Recall@10=0.998 (min 0.980) p50=1.891 ms p99=2.089 ms CPU p50=1.889 ms; BudgetQuantHNSW Recall@10=1.000 (min 0.996) p50=2.327 ms p99=2.621 ms CPU p50=2.325 ms; QuantGraphBudgetHNSW Recall@10=0.998 (min 0.980) p50=2.174 ms p99=2.505 ms CPU p50=2.172 ms; RACORN1 Recall@10=0.934 (min 0.850) p50=10.255 ms p99=12.607 ms CPU p50=10.251 ms.
- N=50000 UpfrontQuantExactSIMD: 0/72 cells below 0.98 recall (worst 0.980); ≤ ExactSIMD p50 in 39/72 cells.
- N=50000 BudgetQuantHNSW: 0/72 cells below 0.98 recall (worst 0.996); ≤ ExactSIMD p50 in 25/72 cells; ≤ UpfrontQuantExactSIMD p50 in 35/72 cells.
- N=50000 QuantGraphBudgetHNSW: 0/72 cells below 0.98 recall (worst 0.980); ≤ ExactSIMD p50 in 18/72 cells; ≤ UpfrontQuantExactSIMD p50 in 25/72 cells.
- hard_intrinsic N=100000: ExactSIMD Recall@10=1.000 (min 1.000) p50=11.546 ms p99=15.096 ms CPU p50=11.542 ms; UpfrontQuantExactSIMD Recall@10=0.998 (min 0.980) p50=3.959 ms p99=4.435 ms CPU p50=3.956 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990) p50=4.759 ms p99=5.418 ms CPU p50=4.757 ms; QuantGraphBudgetHNSW Recall@10=0.998 (min 0.980) p50=4.553 ms p99=4.920 ms CPU p50=4.545 ms; RACORN1 Recall@10=0.889 (min 0.663) p50=25.426 ms p99=31.907 ms CPU p50=25.416 ms.
- N=100000 UpfrontQuantExactSIMD: 0/72 cells below 0.98 recall (worst 0.980); ≤ ExactSIMD p50 in 41/72 cells.
- N=100000 BudgetQuantHNSW: 0/72 cells below 0.98 recall (worst 0.990); ≤ ExactSIMD p50 in 44/72 cells; ≤ UpfrontQuantExactSIMD p50 in 29/72 cells.
- N=100000 QuantGraphBudgetHNSW: 0/72 cells below 0.98 recall (worst 0.980); ≤ ExactSIMD p50 in 37/72 cells; ≤ UpfrontQuantExactSIMD p50 in 21/72 cells.
- hard_intrinsic N=200000: ExactSIMD Recall@10=1.000 (min 1.000) p50=26.673 ms p99=39.014 ms CPU p50=26.665 ms; UpfrontQuantExactSIMD Recall@10=0.995 (min 0.970) p50=6.369 ms p99=6.902 ms CPU p50=6.366 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990) p50=7.759 ms p99=8.443 ms CPU p50=7.754 ms; QuantGraphBudgetHNSW Recall@10=0.995 (min 0.967) p50=7.134 ms p99=7.680 ms CPU p50=7.130 ms; RACORN1 Recall@10=0.851 (min 0.600) p50=45.110 ms p99=50.949 ms CPU p50=45.101 ms.
- N=200000 UpfrontQuantExactSIMD: 3/72 cells below 0.98 recall (worst 0.970); ≤ ExactSIMD p50 in 40/72 cells.
- N=200000 BudgetQuantHNSW: 0/72 cells below 0.98 recall (worst 0.990); ≤ ExactSIMD p50 in 43/72 cells; ≤ UpfrontQuantExactSIMD p50 in 22/72 cells.
- N=200000 QuantGraphBudgetHNSW: 3/72 cells below 0.98 recall (worst 0.967); ≤ ExactSIMD p50 in 43/72 cells; ≤ UpfrontQuantExactSIMD p50 in 20/72 cells.
- glove-100-angular: ExactSIMD Recall@10=1.000 p50=1.619 ms; UpfrontQuantExactSIMD Recall@10=0.994 p50=1.226 ms; BudgetQuantHNSW Recall@10=0.998 p50=1.444 ms; QuantGraphBudgetHNSW Recall@10=0.994 p50=1.444 ms; RACORN1 Recall@10=0.911 p50=7.115 ms.
- 1M UpfrontQuantExactSIMD probe: s=0.01 UpfrontQuant p50/p99=3.214/3.340 ms CPU p50=3.210 ms Recall@10=0.995; s=0.05 UpfrontQuant p50/p99=17.653/17.980 ms CPU p50=17.650 ms Recall@10=0.975; s=0.10 UpfrontQuant p50/p99=29.231/29.571 ms CPU p50=29.212 ms Recall@10=0.985; s=0.25 UpfrontQuant p50/p99=46.062/48.545 ms CPU p50=46.045 ms Recall@10=0.955.
- Crossover 50K–200K: BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in 86/216 cells; QuantGraphBudgetHNSW beat UpfrontQuantExactSIMD p50 in 66/216 cells.
- Honest novelty verdict: graph traversal first beats UpfrontQuantExactSIMD at N=50000 equality/uncorrelated/s=0.005.

## Post-run honest analysis (floor vs graph path)

The archive verdict line that names `s=0.005` as the first graph win is a **floor-path** comparison: at N=50,000 the exact-scan floor is 8500, so `|A|≈250` never enters HNSW. Those cells measure bind/scan bookkeeping, not traversal.

Above the floor (`|A| > 8500`):

- N=50,000: BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in **2/18** cells (`compound` / uncorrelated and adversarial at 25%, both by **<0.16 ms**). QuantGraphBudgetHNSW beat UpfrontQuantExactSIMD in **0/18** cells.
- N=100,000: **0/27** above-floor wins for either graph method.
- N=200,000: **0/36** above-floor wins for either graph method.

Grid-mean p50 champion on every `hard_intrinsic` scale is **UpfrontQuantExactSIMD** (1.891 / 3.959 / 6.369 ms). BudgetQuantHNSW is the only method that holds Recall@10 `>= 0.98` in every 50K–200K and GloVe cell. Top-`4k` 1-bit rerank is not enough at 200K 50% (UpfrontQuant worst cell **0.970**) or on GloVe (UpfrontQuant **10/72** cells below 0.98, worst **0.930**). The 50K equality/uncorrelated diagnostic recovered Recall@10 **1.000** at `8k` for s=0.25 and s=0.50; GloVe s=0.50 needed `16k` to reach **1.000**. Primary comparison stays at top-`4k`.

1M probe (no HNSW): UpfrontQuantExactSIMD p50 **3.214 / 17.653 / 29.231 / 46.062 ms** at 1% / 5% / 10% / 25%, with top-`4k` Recall@10 **0.995 / 0.975 / 0.985 / 0.955**. A 1M graph was not built, so the 1M graph-vs-scan crossover is unmeasured. Through N=200K, graph traversal has not overtaken the packed scan on the cells that actually walk the graph.
