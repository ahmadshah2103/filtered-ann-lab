# Filtered ANN Lab — Benchmark Report

v3 suite: **N=50000**, **D=384**, **Q=50**, datasets `clustered, hard_intrinsic`. Wall time **376.80s**.

All graph methods share the **same HNSW graph and L2 kernel**. Ground truth is `ExactSIMD` over the predicate match set. Workloads cover equality, numeric range, and compound predicates. Cutover % is reported as SPRT / budget for cost-bounded methods.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

## Dataset `clustered`

Measured on **N=50000**, **D=384**, **Q=50** `clustered` unit-normalized vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build time **85.00s**. Unfiltered Recall@10 = **0.9940**. v2 work-budget `alpha=1.0`. v3 hardware calibration `r_hw=0.427`, `alpha_lat=0.500` (9.6 ms).

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM ratio |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 4.722 | 6.402 | 5954.3 | — | 1.000 |
| `PostFilterHNSW` | 0.419 | 1.683 | 2.020 | 1745.5 | — | 1.000 |
| `BitsetHNSW` | 0.954 | 10.474 | 13.126 | 27012.9 | — | 1.000 |
| `ACORN1` | 0.568 | 1.855 | 2.111 | 1601.6 | — | 1.000 |
| `RACORN1` | 0.950 | 10.435 | 12.580 | 26978.4 | — | 1.000 |
| `CostBoundedAdaptiveHNSW` | 0.998 | 2.011 | 4.270 | 2343.4 | 1.19% / 0.00% | 1.059 |
| `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.197 | 6.638 | 6490.6 | 1.19% / 2.58% | 1.059 |
| `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.643 | 3.181 | 7803.8 | 1.19% / 2.58% | 1.130 |

### Cell-by-cell win/loss vs ExactSIMD and BitsetHNSW

| Method | Cells | ≤ ExactSIMD p50 | > ExactSIMD p50 | ≤ BitsetHNSW p50 | > BitsetHNSW p50 | Recall < 0.98 |
|---|---:|---:|---:|---:|---:|---:|
| `CostBoundedAdaptiveHNSW` | 72 | 18 | 54 | 57 | 15 | 1 |
| `CostBoundedAdaptiveHNSW+Teleport` | 72 | 3 | 69 | 55 | 17 | 0 |
| `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 72 | 27 | 45 | 56 | 16 | 0 |

### RAM overhead

| Structure | Bytes | Ratio vs plain HNSW graph | Ratio vs graph+FP32 vectors |
|---|---:|---:|---:|
| Plain HNSW graph | 34000000 | 1.000 | 0.307 |
| FP32 vectors | 76800000 | 2.259 | 0.693 |
| CostBoundedAdaptiveHNSW (predicate index) | 36011904 | 1.059 | 1.018 |
| CostBoundedAdaptiveHNSW+Teleport | 36011904 | 1.059 | 1.018 |
| QuantCutover sidecar (`binary`) | 2400000 | 0.071 | 0.022 |
| CostBoundedAdaptiveHNSW+Teleport+QuantCutover | 38411904 | 1.130 | 1.040 |

### Selectivity × correlation × predicate type

#### Predicate type: `equality`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.034 | 29.7 | — |
| 0.05% | `PostFilterHNSW` | 0.008 | 0.543 | 0.890 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.984 | 16.616 | 21.472 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.014 | 0.052 | 0.067 | 86.3 | — |
| 0.05% | `RACORN1` | 0.952 | 17.251 | 20.067 | 48366.9 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.038 | 0.058 | 29.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.036 | 0.056 | 29.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.036 | 0.048 | 29.7 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.031 | 0.045 | 55.6 | — |
| 0.10% | `PostFilterHNSW` | 0.010 | 0.524 | 0.778 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.984 | 18.807 | 22.943 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.016 | 0.058 | 0.082 | 86.9 | — |
| 0.10% | `RACORN1` | 0.956 | 17.510 | 20.214 | 48359.5 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.044 | 0.057 | 55.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.042 | 0.048 | 55.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.043 | 0.058 | 55.6 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.129 | 0.159 | 255.0 | — |
| 0.50% | `PostFilterHNSW` | 0.048 | 0.582 | 0.748 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.920 | 12.359 | 14.624 | 42100.7 | — |
| 0.50% | `ACORN1` | 0.264 | 0.248 | 0.317 | 156.7 | — |
| 0.50% | `RACORN1` | 0.920 | 12.789 | 16.444 | 42336.0 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.153 | 0.179 | 255.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.144 | 0.169 | 255.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.143 | 0.171 | 255.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.256 | 0.284 | 505.5 | — |
| 1.00% | `PostFilterHNSW` | 0.108 | 0.579 | 0.762 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.892 | 9.512 | 11.225 | 34814.5 | — |
| 1.00% | `ACORN1` | 0.454 | 0.376 | 0.422 | 272.4 | — |
| 1.00% | `RACORN1` | 0.900 | 9.521 | 13.596 | 34771.3 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.285 | 0.330 | 505.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.275 | 0.308 | 505.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.272 | 0.321 | 505.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.524 | 1.600 | 2504.8 | — |
| 5.00% | `PostFilterHNSW` | 0.506 | 0.982 | 1.273 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.940 | 5.257 | 6.149 | 19233.4 | — |
| 5.00% | `ACORN1` | 0.826 | 1.071 | 1.137 | 969.8 | — |
| 5.00% | `RACORN1` | 0.942 | 5.336 | 6.830 | 19384.2 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.554 | 1.606 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.565 | 1.622 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.587 | 1.644 | 2504.8 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.201 | 3.347 | 5004.8 | — |
| 10.00% | `PostFilterHNSW` | 0.828 | 1.590 | 1.759 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.980 | 5.624 | 6.481 | 12487.5 | — |
| 10.00% | `ACORN1` | 0.954 | 1.915 | 1.994 | 1774.2 | — |
| 10.00% | `RACORN1` | 0.980 | 4.349 | 5.515 | 12587.1 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.184 | 3.259 | 5004.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.154 | 3.246 | 5004.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.380 | 4.126 | 7507.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 9.089 | 11.876 | 12504.6 | — |
| 25.00% | `PostFilterHNSW` | 0.978 | 2.435 | 2.717 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.998 | 3.805 | 4.316 | 5823.1 | — |
| 25.00% | `ACORN1` | 0.998 | 3.556 | 3.832 | 3881.1 | — |
| 25.00% | `RACORN1` | 0.998 | 3.870 | 4.385 | 5877.1 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.998 | 3.687 | 9.132 | 6264.0 | 6.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 10.353 | 12.372 | 16609.1 | 6.00% / 20.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 7.063 | 7.825 | 20609.1 | 6.00% / 20.00% |
| 50.00% | `ExactSIMD` | 1.000 | 21.330 | 24.891 | 25004.5 | — |
| 50.00% | `PostFilterHNSW` | 0.990 | 4.333 | 5.609 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 1.000 | 4.762 | 5.032 | 2775.9 | — |
| 50.00% | `ACORN1` | 1.000 | 6.736 | 9.162 | 6192.5 | — |
| 50.00% | `RACORN1` | 1.000 | 4.636 | 5.058 | 2796.3 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 4.882 | 22.710 | 3685.4 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 22.528 | 30.217 | 26386.3 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 8.627 | 10.796 | 30386.3 | 4.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.029 | 22.3 | — |
| 0.05% | `PostFilterHNSW` | 0.008 | 0.553 | 0.885 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.980 | 17.738 | 23.764 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.016 | 0.053 | 0.087 | 86.3 | — |
| 0.05% | `RACORN1` | 0.970 | 16.775 | 18.003 | 48369.3 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.036 | 0.050 | 22.3 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.035 | 0.048 | 22.3 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.034 | 0.040 | 22.3 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.033 | 0.045 | 50.6 | — |
| 0.10% | `PostFilterHNSW` | 0.014 | 0.555 | 0.788 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.978 | 17.273 | 20.447 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.022 | 0.059 | 0.077 | 87.0 | — |
| 0.10% | `RACORN1` | 0.960 | 16.978 | 18.783 | 48362.8 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.047 | 0.066 | 50.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.046 | 0.066 | 50.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.044 | 0.053 | 50.6 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.136 | 0.165 | 259.4 | — |
| 0.50% | `PostFilterHNSW` | 0.062 | 0.584 | 0.834 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.906 | 13.283 | 14.988 | 41068.8 | — |
| 0.50% | `ACORN1` | 0.336 | 0.269 | 0.350 | 169.1 | — |
| 0.50% | `RACORN1` | 0.912 | 12.440 | 16.182 | 41432.8 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.157 | 0.183 | 259.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.149 | 0.177 | 259.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.148 | 0.174 | 259.4 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.261 | 0.303 | 508.6 | — |
| 1.00% | `PostFilterHNSW` | 0.122 | 0.605 | 0.823 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.884 | 10.317 | 13.120 | 33065.3 | — |
| 1.00% | `ACORN1` | 0.450 | 0.484 | 0.528 | 272.3 | — |
| 1.00% | `RACORN1` | 0.878 | 10.283 | 12.881 | 33014.5 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.290 | 0.327 | 508.6 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.280 | 0.303 | 508.6 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.278 | 0.313 | 508.6 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.500 | 1.584 | 2507.8 | — |
| 5.00% | `PostFilterHNSW` | 0.520 | 1.028 | 1.201 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.934 | 5.013 | 5.885 | 17716.4 | — |
| 5.00% | `ACORN1` | 0.826 | 1.003 | 1.080 | 975.1 | — |
| 5.00% | `RACORN1` | 0.936 | 5.220 | 6.530 | 17857.4 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.508 | 1.720 | 2507.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.506 | 1.568 | 2507.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.515 | 1.712 | 2507.8 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.057 | 3.193 | 5008.8 | — |
| 10.00% | `PostFilterHNSW` | 0.846 | 1.719 | 1.846 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.966 | 4.172 | 5.784 | 11377.3 | — |
| 10.00% | `ACORN1` | 0.942 | 1.846 | 1.950 | 1783.9 | — |
| 10.00% | `RACORN1` | 0.966 | 4.095 | 4.970 | 11463.5 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.150 | 3.246 | 5008.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.199 | 3.400 | 5008.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.360 | 3.976 | 7513.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 9.269 | 14.497 | 12508.1 | — |
| 25.00% | `PostFilterHNSW` | 0.976 | 3.038 | 3.545 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.998 | 4.455 | 5.385 | 5305.3 | — |
| 25.00% | `ACORN1` | 0.992 | 3.982 | 5.254 | 3842.2 | — |
| 25.00% | `RACORN1` | 0.998 | 4.901 | 6.098 | 5357.5 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.998 | 4.777 | 5.531 | 5305.3 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 10.963 | 13.956 | 16429.6 | 0.00% / 12.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 7.501 | 8.042 | 20429.6 | 0.00% / 12.00% |
| 50.00% | `ExactSIMD` | 1.000 | 19.044 | 28.426 | 25011.6 | — |
| 50.00% | `PostFilterHNSW` | 0.984 | 3.985 | 4.218 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.996 | 4.328 | 5.176 | 2667.5 | — |
| 50.00% | `ACORN1` | 0.996 | 6.463 | 7.977 | 6105.4 | — |
| 50.00% | `RACORN1` | 0.996 | 4.796 | 5.211 | 2711.7 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.996 | 4.619 | 13.482 | 3116.0 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 20.855 | 25.124 | 26344.5 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 7.718 | 8.291 | 30344.5 | 2.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.031 | 0.054 | 22.2 | — |
| 0.05% | `PostFilterHNSW` | 0.006 | 0.555 | 0.877 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.956 | 17.037 | 21.107 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.014 | 0.058 | 0.120 | 86.2 | — |
| 0.05% | `RACORN1` | 0.938 | 15.079 | 19.153 | 48376.4 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.044 | 0.066 | 22.2 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.043 | 0.053 | 22.2 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.043 | 0.060 | 22.2 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.052 | 0.069 | 49.8 | — |
| 0.10% | `PostFilterHNSW` | 0.010 | 0.560 | 0.902 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.972 | 17.251 | 19.445 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.026 | 0.076 | 0.115 | 86.9 | — |
| 0.10% | `RACORN1` | 0.958 | 16.638 | 19.028 | 48373.1 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.065 | 0.101 | 49.8 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.066 | 0.080 | 49.8 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.064 | 0.079 | 49.8 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.249 | 0.291 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.074 | 0.772 | 1.054 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.928 | 12.920 | 15.315 | 42530.8 | — |
| 0.50% | `ACORN1` | 0.328 | 0.390 | 0.461 | 170.2 | — |
| 0.50% | `RACORN1` | 0.940 | 13.530 | 14.973 | 42869.8 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.274 | 0.307 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.269 | 0.304 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.269 | 0.293 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.592 | 0.637 | 500.1 | — |
| 1.00% | `PostFilterHNSW` | 0.110 | 1.003 | 1.246 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.908 | 10.242 | 12.777 | 35442.4 | — |
| 1.00% | `ACORN1` | 0.500 | 0.669 | 0.735 | 285.0 | — |
| 1.00% | `RACORN1` | 0.906 | 10.386 | 13.098 | 35298.4 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.619 | 0.661 | 500.1 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.618 | 0.650 | 500.1 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.620 | 0.659 | 500.1 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 2.474 | 2.565 | 2501.8 | — |
| 5.00% | `PostFilterHNSW` | 0.528 | 2.082 | 2.249 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.920 | 6.576 | 7.929 | 19656.3 | — |
| 5.00% | `ACORN1` | 0.828 | 1.955 | 2.074 | 971.2 | — |
| 5.00% | `RACORN1` | 0.918 | 6.580 | 8.594 | 19824.7 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.506 | 2.568 | 2501.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.500 | 2.575 | 2501.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.510 | 2.717 | 2501.8 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 4.377 | 4.491 | 5003.4 | — |
| 10.00% | `PostFilterHNSW` | 0.810 | 3.046 | 4.547 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.962 | 5.896 | 6.917 | 12638.2 | — |
| 10.00% | `ACORN1` | 0.934 | 3.087 | 3.202 | 1767.0 | — |
| 10.00% | `RACORN1` | 0.962 | 6.242 | 7.382 | 12743.2 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 4.424 | 4.864 | 5003.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 4.420 | 4.498 | 5003.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 3.573 | 3.954 | 7504.9 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 9.954 | 12.080 | 12511.7 | — |
| 25.00% | `PostFilterHNSW` | 0.976 | 3.794 | 4.717 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.988 | 5.291 | 5.914 | 5839.5 | — |
| 25.00% | `ACORN1` | 0.994 | 4.248 | 4.394 | 3797.6 | — |
| 25.00% | `RACORN1` | 0.988 | 5.461 | 6.163 | 5895.0 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.988 | 5.379 | 8.387 | 5962.8 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 12.139 | 12.684 | 16675.7 | 2.00% / 46.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 9.251 | 10.615 | 20675.7 | 2.00% / 46.00% |
| 50.00% | `ExactSIMD` | 1.000 | 26.258 | 33.528 | 25019.0 | — |
| 50.00% | `PostFilterHNSW` | 0.982 | 5.230 | 7.006 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.992 | 5.663 | 6.310 | 2794.3 | — |
| 50.00% | `ACORN1` | 0.994 | 7.161 | 7.648 | 6207.2 | — |
| 50.00% | `RACORN1` | 0.992 | 5.654 | 6.155 | 2828.3 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.992 | 5.770 | 24.318 | 4583.4 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 25.525 | 28.728 | 26360.0 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 10.623 | 13.950 | 30360.0 | 8.00% / 0.00% |

#### Predicate type: `range`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.041 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.000 | 0.607 | 0.919 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.976 | 19.472 | 31.557 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.014 | 0.054 | 0.082 | 86.2 | — |
| 0.05% | `RACORN1` | 0.958 | 18.102 | 20.521 | 48374.6 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.038 | 0.055 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.038 | 0.046 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.038 | 0.048 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.035 | 0.042 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.539 | 0.762 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.980 | 19.261 | 22.602 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.026 | 0.061 | 0.097 | 87.0 | — |
| 0.10% | `RACORN1` | 0.958 | 19.399 | 20.992 | 48371.1 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.047 | 0.063 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.047 | 0.052 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.047 | 0.062 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.116 | 0.141 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.032 | 0.615 | 0.863 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.952 | 13.046 | 15.573 | 41992.8 | — |
| 0.50% | `ACORN1` | 0.292 | 0.189 | 0.279 | 145.1 | — |
| 0.50% | `RACORN1` | 0.958 | 13.374 | 14.518 | 42276.7 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.136 | 0.161 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.135 | 0.149 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.134 | 0.154 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.259 | 0.284 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.082 | 0.677 | 0.916 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.926 | 9.664 | 12.571 | 34625.0 | — |
| 1.00% | `ACORN1` | 0.446 | 0.339 | 0.378 | 274.6 | — |
| 1.00% | `RACORN1` | 0.902 | 9.892 | 10.937 | 34575.9 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.288 | 0.322 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.286 | 0.315 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.287 | 0.323 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.314 | 1.398 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.494 | 0.914 | 1.117 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.960 | 5.124 | 6.253 | 19012.1 | — |
| 5.00% | `ACORN1` | 0.856 | 0.816 | 0.935 | 974.9 | — |
| 5.00% | `RACORN1` | 0.960 | 5.637 | 6.796 | 19171.0 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.357 | 1.407 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.354 | 1.383 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.352 | 1.386 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.597 | 2.757 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.842 | 1.160 | 1.292 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.972 | 3.617 | 4.367 | 12603.6 | — |
| 10.00% | `ACORN1` | 0.942 | 1.287 | 1.438 | 1793.4 | — |
| 10.00% | `RACORN1` | 0.972 | 4.144 | 5.000 | 12689.2 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.648 | 2.727 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.634 | 2.732 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.770 | 1.917 | 7500.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 8.177 | 12.854 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.966 | 1.663 | 2.037 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.994 | 3.035 | 3.479 | 6028.7 | — |
| 25.00% | `ACORN1` | 0.988 | 2.442 | 2.876 | 3878.7 | — |
| 25.00% | `RACORN1` | 0.994 | 3.131 | 3.634 | 6074.6 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.994 | 3.358 | 9.194 | 6698.3 | 10.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 9.959 | 10.968 | 16502.7 | 10.00% / 34.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.588 | 7.031 | 20502.7 | 10.00% / 34.00% |
| 50.00% | `ExactSIMD` | 1.000 | 19.340 | 38.404 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.984 | 2.672 | 2.990 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.996 | 3.303 | 3.717 | 2825.8 | — |
| 50.00% | `ACORN1` | 0.994 | 5.116 | 5.467 | 6304.3 | — |
| 50.00% | `RACORN1` | 0.996 | 3.350 | 3.950 | 2864.5 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.996 | 3.598 | 25.220 | 4617.0 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 20.942 | 26.391 | 26346.1 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.663 | 7.217 | 30346.1 | 8.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.029 | 0.040 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.104 | 0.570 | 0.893 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.988 | 20.622 | 24.500 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.034 | 0.057 | 0.076 | 86.5 | — |
| 0.05% | `RACORN1` | 0.974 | 20.534 | 24.693 | 48361.2 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.041 | 0.061 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.040 | 0.056 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.039 | 0.050 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.037 | 0.049 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.112 | 0.591 | 0.874 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.986 | 21.640 | 26.124 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.054 | 0.066 | 0.098 | 87.3 | — |
| 0.10% | `RACORN1` | 0.974 | 20.254 | 23.052 | 48369.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.049 | 0.078 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.049 | 0.063 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.049 | 0.062 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.127 | 0.147 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.170 | 0.596 | 0.851 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.952 | 12.874 | 16.926 | 41955.1 | — |
| 0.50% | `ACORN1` | 0.372 | 0.252 | 0.308 | 167.4 | — |
| 0.50% | `RACORN1` | 0.932 | 15.437 | 18.000 | 42243.4 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.144 | 0.169 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.141 | 0.159 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.142 | 0.168 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.280 | 0.312 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.214 | 0.602 | 0.829 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.902 | 9.863 | 13.071 | 34280.3 | — |
| 1.00% | `ACORN1` | 0.506 | 0.355 | 0.390 | 279.6 | — |
| 1.00% | `RACORN1` | 0.890 | 9.501 | 13.235 | 34114.9 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.330 | 0.451 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.296 | 0.436 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.297 | 0.357 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.356 | 1.492 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.642 | 0.814 | 0.972 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.958 | 4.870 | 6.232 | 18592.5 | — |
| 5.00% | `ACORN1` | 0.854 | 0.851 | 0.960 | 984.8 | — |
| 5.00% | `RACORN1` | 0.958 | 5.082 | 6.167 | 18789.3 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.360 | 1.417 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.381 | 1.428 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.382 | 1.444 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.655 | 2.809 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.894 | 1.133 | 1.250 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.978 | 3.656 | 4.936 | 11790.7 | — |
| 10.00% | `ACORN1` | 0.944 | 1.434 | 1.668 | 1777.0 | — |
| 10.00% | `RACORN1` | 0.978 | 4.028 | 5.179 | 11871.1 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.773 | 3.825 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.821 | 3.137 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.884 | 2.413 | 7500.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 8.621 | 14.730 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.978 | 1.734 | 1.976 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.992 | 3.061 | 4.058 | 5399.8 | — |
| 25.00% | `ACORN1` | 0.992 | 2.837 | 3.220 | 3783.4 | — |
| 25.00% | `RACORN1` | 0.992 | 3.150 | 4.172 | 5447.9 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.992 | 3.292 | 8.733 | 5667.9 | 4.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 10.382 | 11.320 | 16283.2 | 4.00% / 22.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.877 | 7.470 | 20283.2 | 4.00% / 22.00% |
| 50.00% | `ExactSIMD` | 1.000 | 19.664 | 28.812 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.976 | 2.622 | 2.817 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.994 | 3.148 | 3.579 | 2631.2 | — |
| 50.00% | `ACORN1` | 0.994 | 4.977 | 5.483 | 5876.4 | — |
| 50.00% | `RACORN1` | 0.994 | 3.070 | 3.615 | 2662.4 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.994 | 3.120 | 19.964 | 3983.8 | 6.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 22.086 | 25.614 | 26267.6 | 6.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.447 | 7.913 | 30267.6 | 6.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.038 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.006 | 0.568 | 0.907 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.990 | 18.859 | 22.393 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.010 | 0.054 | 0.071 | 86.2 | — |
| 0.05% | `RACORN1` | 0.988 | 17.163 | 18.926 | 48370.2 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.039 | 0.061 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.039 | 0.048 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.039 | 0.050 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.036 | 0.052 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.010 | 0.569 | 0.886 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.996 | 18.150 | 21.780 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.028 | 0.063 | 0.086 | 87.6 | — |
| 0.10% | `RACORN1` | 0.994 | 17.662 | 20.222 | 48365.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.047 | 0.066 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.046 | 0.061 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.046 | 0.051 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.116 | 0.142 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.050 | 0.630 | 0.927 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.936 | 13.591 | 17.282 | 42315.2 | — |
| 0.50% | `ACORN1` | 0.442 | 0.267 | 0.320 | 194.6 | — |
| 0.50% | `RACORN1` | 0.932 | 13.324 | 16.938 | 42717.9 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.139 | 0.165 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.137 | 0.154 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.136 | 0.160 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.261 | 0.285 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.088 | 0.670 | 0.940 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.900 | 9.536 | 14.165 | 35183.8 | — |
| 1.00% | `ACORN1` | 0.506 | 0.364 | 0.402 | 307.8 | — |
| 1.00% | `RACORN1` | 0.890 | 9.943 | 12.915 | 35133.1 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.290 | 0.317 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.289 | 0.313 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.288 | 0.307 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.303 | 1.404 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.336 | 0.912 | 1.100 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.840 | 5.370 | 7.532 | 20060.0 | — |
| 5.00% | `ACORN1` | 0.708 | 0.832 | 0.985 | 1058.5 | — |
| 5.00% | `RACORN1` | 0.842 | 5.654 | 7.701 | 20234.7 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.330 | 1.368 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.326 | 1.356 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.326 | 1.360 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.548 | 2.695 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.520 | 1.182 | 1.309 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.860 | 3.968 | 5.743 | 13227.6 | — |
| 10.00% | `ACORN1` | 0.788 | 1.331 | 1.449 | 1888.2 | — |
| 10.00% | `RACORN1` | 0.860 | 4.029 | 5.419 | 13318.8 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.591 | 2.637 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.600 | 2.833 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.994 | 1.762 | 1.883 | 7500.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 8.873 | 12.103 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.822 | 1.687 | 2.174 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.944 | 3.156 | 4.518 | 6687.4 | — |
| 25.00% | `ACORN1` | 0.942 | 2.455 | 2.872 | 3933.9 | — |
| 25.00% | `RACORN1` | 0.944 | 3.276 | 4.501 | 6747.1 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.946 | 3.466 | 8.651 | 7373.6 | 12.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 9.882 | 12.568 | 16248.3 | 12.00% / 50.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.531 | 10.115 | 20248.3 | 12.00% / 50.00% |
| 50.00% | `ExactSIMD` | 1.000 | 19.006 | 22.615 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.964 | 2.519 | 2.654 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.988 | 3.554 | 5.245 | 3473.1 | — |
| 50.00% | `ACORN1` | 0.986 | 5.251 | 6.345 | 6027.5 | — |
| 50.00% | `RACORN1` | 0.988 | 3.827 | 5.535 | 3509.3 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.988 | 3.844 | 26.534 | 5526.7 | 10.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.998 | 24.315 | 30.550 | 26574.6 | 10.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.996 | 7.088 | 9.629 | 30574.6 | 10.00% / 0.00% |

#### Predicate type: `compound`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.037 | 0.051 | 20.0 | — |
| 0.05% | `PostFilterHNSW` | 0.002 | 0.569 | 0.915 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.972 | 18.260 | 30.358 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.010 | 0.072 | 0.145 | 86.2 | — |
| 0.05% | `RACORN1` | 0.960 | 22.978 | 27.624 | 48369.2 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.052 | 0.085 | 20.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.050 | 0.078 | 20.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.050 | 0.076 | 20.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.048 | 0.060 | 44.0 | — |
| 0.10% | `PostFilterHNSW` | 0.002 | 0.594 | 0.951 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.988 | 22.760 | 25.578 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.024 | 0.075 | 0.103 | 86.7 | — |
| 0.10% | `RACORN1` | 0.984 | 21.348 | 23.905 | 48372.4 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.063 | 0.079 | 44.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.060 | 0.073 | 44.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.060 | 0.071 | 44.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.148 | 0.170 | 224.8 | — |
| 0.50% | `PostFilterHNSW` | 0.032 | 0.693 | 0.999 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.950 | 17.490 | 21.047 | 43361.4 | — |
| 0.50% | `ACORN1` | 0.316 | 0.247 | 0.309 | 151.8 | — |
| 0.50% | `RACORN1` | 0.952 | 16.673 | 21.054 | 43723.4 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.169 | 0.200 | 224.8 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.166 | 0.193 | 224.8 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.165 | 0.225 | 224.8 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.333 | 0.417 | 470.3 | — |
| 1.00% | `PostFilterHNSW` | 0.094 | 0.783 | 1.100 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.916 | 11.214 | 15.377 | 35527.5 | — |
| 1.00% | `ACORN1` | 0.470 | 0.560 | 0.665 | 268.8 | — |
| 1.00% | `RACORN1` | 0.906 | 10.996 | 18.215 | 35395.5 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.364 | 0.407 | 470.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.358 | 0.384 | 470.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.359 | 0.385 | 470.3 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.733 | 1.821 | 2351.0 | — |
| 5.00% | `PostFilterHNSW` | 0.430 | 1.460 | 1.720 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.944 | 6.683 | 7.859 | 19857.4 | — |
| 5.00% | `ACORN1` | 0.782 | 1.312 | 1.434 | 913.0 | — |
| 5.00% | `RACORN1` | 0.944 | 6.468 | 9.005 | 20050.5 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.767 | 1.815 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.760 | 1.789 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.765 | 1.814 | 2351.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.267 | 3.338 | 4291.7 | — |
| 10.00% | `PostFilterHNSW` | 0.760 | 2.267 | 2.384 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.980 | 6.387 | 8.013 | 13875.9 | — |
| 10.00% | `ACORN1` | 0.936 | 2.516 | 3.142 | 1573.7 | — |
| 10.00% | `RACORN1` | 0.980 | 9.836 | 11.502 | 13973.6 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.462 | 3.944 | 4291.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.455 | 4.086 | 4291.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.745 | 3.322 | 6437.3 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 6.208 | 7.249 | 7615.8 | — |
| 25.00% | `PostFilterHNSW` | 0.946 | 3.746 | 4.778 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.986 | 7.117 | 8.561 | 9201.3 | — |
| 25.00% | `ACORN1` | 0.972 | 3.957 | 4.201 | 2587.0 | — |
| 25.00% | `RACORN1` | 0.988 | 6.566 | 7.209 | 9264.2 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 6.114 | 6.809 | 7615.8 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 6.078 | 6.335 | 7615.8 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 4.762 | 4.890 | 11423.4 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 11.795 | 19.370 | 17190.3 | — |
| 50.00% | `PostFilterHNSW` | 0.964 | 5.384 | 5.597 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.992 | 6.438 | 7.146 | 4292.4 | — |
| 50.00% | `ACORN1` | 0.992 | 6.696 | 7.124 | 4981.8 | — |
| 50.00% | `RACORN1` | 0.992 | 6.616 | 7.106 | 4332.8 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.992 | 6.601 | 12.903 | 4801.9 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 14.192 | 19.321 | 19922.4 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 9.331 | 11.092 | 23922.4 | 4.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.052 | 0.066 | 26.1 | — |
| 0.05% | `PostFilterHNSW` | 0.002 | 0.603 | 0.910 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.974 | 20.572 | 24.684 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.018 | 0.083 | 0.108 | 86.4 | — |
| 0.05% | `RACORN1` | 0.952 | 19.913 | 22.153 | 48373.5 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.066 | 0.085 | 26.1 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.063 | 0.079 | 26.1 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.062 | 0.072 | 26.1 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.072 | 0.099 | 51.4 | — |
| 0.10% | `PostFilterHNSW` | 0.002 | 0.647 | 0.920 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.968 | 21.475 | 25.393 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.030 | 0.104 | 0.131 | 87.1 | — |
| 0.10% | `RACORN1` | 0.960 | 20.501 | 22.606 | 48359.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.088 | 0.150 | 51.4 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.083 | 0.102 | 51.4 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.083 | 0.115 | 51.4 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.277 | 0.364 | 231.4 | — |
| 0.50% | `PostFilterHNSW` | 0.042 | 0.784 | 1.037 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.922 | 14.096 | 19.237 | 42988.7 | — |
| 0.50% | `ACORN1` | 0.300 | 0.389 | 0.536 | 150.7 | — |
| 0.50% | `RACORN1` | 0.924 | 15.560 | 19.458 | 43226.8 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.306 | 0.409 | 231.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.297 | 0.391 | 231.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.293 | 0.385 | 231.4 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.582 | 0.647 | 464.5 | — |
| 1.00% | `PostFilterHNSW` | 0.076 | 0.983 | 1.216 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.892 | 12.228 | 15.063 | 35520.2 | — |
| 1.00% | `ACORN1` | 0.410 | 0.694 | 0.785 | 257.9 | — |
| 1.00% | `RACORN1` | 0.886 | 12.464 | 15.697 | 35634.5 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.609 | 0.666 | 464.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.596 | 0.647 | 464.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.602 | 0.802 | 464.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 2.743 | 3.087 | 2692.1 | — |
| 5.00% | `PostFilterHNSW` | 0.472 | 2.266 | 2.461 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.930 | 6.971 | 8.391 | 18585.4 | — |
| 5.00% | `ACORN1` | 0.800 | 2.272 | 2.594 | 1037.3 | — |
| 5.00% | `RACORN1` | 0.932 | 7.245 | 9.125 | 18766.1 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.751 | 3.104 | 2692.1 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.759 | 3.105 | 2692.1 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.753 | 3.089 | 2692.1 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 5.332 | 6.088 | 6900.7 | — |
| 10.00% | `PostFilterHNSW` | 0.944 | 3.297 | 3.473 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.980 | 5.465 | 6.073 | 9860.7 | — |
| 10.00% | `ACORN1` | 0.974 | 3.638 | 3.889 | 2358.9 | — |
| 10.00% | `RACORN1` | 0.980 | 5.758 | 6.622 | 9920.1 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 5.418 | 6.232 | 6900.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.426 | 6.323 | 6900.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 4.274 | 4.689 | 10349.5 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 22.753 | 26.623 | 28702.4 | — |
| 25.00% | `PostFilterHNSW` | 0.990 | 6.475 | 6.703 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.998 | 6.851 | 7.219 | 2405.5 | — |
| 25.00% | `ACORN1` | 0.998 | 8.744 | 9.298 | 6352.9 | — |
| 25.00% | `RACORN1` | 0.998 | 6.896 | 7.175 | 2421.7 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.998 | 6.947 | 15.727 | 2920.3 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 25.036 | 28.791 | 29734.4 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 12.083 | 16.783 | 33734.4 | 2.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 49.696 | 67.082 | 48076.7 | — |
| 50.00% | `PostFilterHNSW` | 0.994 | 8.322 | 9.300 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.994 | 8.461 | 11.158 | 1745.5 | — |
| 50.00% | `ACORN1` | 0.994 | 8.875 | 10.656 | 2639.7 | — |
| 50.00% | `RACORN1` | 0.994 | 8.475 | 8.857 | 1752.7 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.994 | 8.644 | 9.101 | 1745.5 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 53.738 | 90.417 | 48202.6 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 13.254 | 15.333 | 52202.6 | 0.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.040 | 0.063 | 24.5 | — |
| 0.05% | `PostFilterHNSW` | 0.008 | 0.619 | 0.948 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.988 | 17.061 | 26.141 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.022 | 0.071 | 0.101 | 86.3 | — |
| 0.05% | `RACORN1` | 0.982 | 16.959 | 19.004 | 48369.1 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.054 | 0.068 | 24.5 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.052 | 0.065 | 24.5 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.052 | 0.060 | 24.5 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.052 | 0.062 | 49.1 | — |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.596 | 0.908 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.992 | 16.459 | 19.286 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.024 | 0.080 | 0.142 | 87.5 | — |
| 0.10% | `RACORN1` | 0.990 | 17.084 | 25.782 | 48370.0 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.068 | 0.103 | 49.1 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.064 | 0.078 | 49.1 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.064 | 0.076 | 49.1 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.182 | 0.264 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.050 | 0.764 | 1.059 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.930 | 24.390 | 28.512 | 42449.3 | — |
| 0.50% | `ACORN1` | 0.458 | 0.346 | 0.436 | 194.4 | — |
| 0.50% | `RACORN1` | 0.938 | 17.723 | 21.371 | 42773.1 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.195 | 0.273 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.196 | 0.253 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.198 | 0.289 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.334 | 0.389 | 421.3 | — |
| 1.00% | `PostFilterHNSW` | 0.078 | 0.814 | 1.096 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.900 | 12.984 | 17.375 | 36971.7 | — |
| 1.00% | `ACORN1` | 0.518 | 0.464 | 0.544 | 270.7 | — |
| 1.00% | `RACORN1` | 0.882 | 12.140 | 16.213 | 37198.6 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.479 | 0.576 | 421.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.454 | 0.570 | 421.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.427 | 0.569 | 421.3 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.871 | 2.024 | 2314.5 | — |
| 5.00% | `PostFilterHNSW` | 0.306 | 1.562 | 1.730 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.826 | 6.367 | 9.733 | 21009.1 | — |
| 5.00% | `ACORN1` | 0.702 | 1.433 | 1.576 | 1002.1 | — |
| 5.00% | `RACORN1` | 0.824 | 7.091 | 10.017 | 21188.6 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.918 | 2.668 | 2314.5 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.882 | 2.035 | 2314.5 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.885 | 1.978 | 2314.5 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.674 | 4.124 | 4502.5 | — |
| 10.00% | `PostFilterHNSW` | 0.498 | 2.426 | 2.591 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.858 | 5.737 | 7.664 | 14178.5 | — |
| 10.00% | `ACORN1` | 0.796 | 2.549 | 2.726 | 1729.2 | — |
| 10.00% | `RACORN1` | 0.858 | 6.061 | 8.747 | 14298.5 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.705 | 3.886 | 4502.5 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.711 | 3.861 | 4502.5 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.996 | 2.926 | 3.085 | 6722.9 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 5.906 | 6.714 | 7866.5 | — |
| 25.00% | `PostFilterHNSW` | 0.692 | 3.274 | 3.440 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.920 | 5.380 | 6.491 | 9728.0 | — |
| 25.00% | `ACORN1` | 0.894 | 3.704 | 4.036 | 2740.7 | — |
| 25.00% | `RACORN1` | 0.920 | 5.977 | 7.304 | 9794.9 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 5.956 | 6.507 | 7820.5 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.965 | 7.938 | 7944.7 | 0.00% / 2.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 4.586 | 6.671 | 11861.8 | 0.00% / 2.00% |
| 50.00% | `ExactSIMD` | 1.000 | 13.115 | 22.963 | 18856.4 | — |
| 50.00% | `PostFilterHNSW` | 0.946 | 5.350 | 5.646 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.986 | 6.641 | 7.992 | 4566.2 | — |
| 50.00% | `ACORN1` | 0.992 | 7.117 | 7.943 | 5303.8 | — |
| 50.00% | `RACORN1` | 0.986 | 6.693 | 8.049 | 4605.7 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.990 | 7.189 | 14.787 | 5690.5 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 15.813 | 26.612 | 21530.1 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 9.597 | 11.676 | 25530.1 | 8.00% / 0.00% |

### CostBounded cutover rates

| Predicate | Regime | Selectivity | Method | Exact floor | Wald-SPRT cutover | Budget cutover | Graph completed |
|---|---|---:|---|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 6.00% | 0.00% | 94.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 6.00% | 20.00% | 74.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 6.00% | 20.00% | 74.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 12.00% | 88.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 12.00% | 88.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 46.00% | 52.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 46.00% | 52.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 8.00% | 0.00% | 92.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 8.00% | 0.00% | 92.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 8.00% | 0.00% | 92.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 10.00% | 0.00% | 90.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 10.00% | 34.00% | 56.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 10.00% | 34.00% | 56.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 8.00% | 0.00% | 92.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 8.00% | 0.00% | 92.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 8.00% | 0.00% | 92.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 22.00% | 74.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 22.00% | 74.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 6.00% | 0.00% | 94.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 6.00% | 0.00% | 94.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 6.00% | 0.00% | 94.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 12.00% | 0.00% | 88.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 12.00% | 50.00% | 38.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 12.00% | 50.00% | 38.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 10.00% | 0.00% | 90.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 10.00% | 0.00% | 90.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 10.00% | 0.00% | 90.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 98.00% | 0.00% | 0.00% | 2.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 98.00% | 0.00% | 2.00% | 0.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 98.00% | 0.00% | 2.00% | 0.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 8.00% | 0.00% | 92.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 8.00% | 0.00% | 92.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 8.00% | 0.00% | 92.00% |

### Key takeaways

- Dataset `clustered`: unfiltered base HNSW Recall@10 = 0.9940 with M=16, efConstruction=200, efSearch=100.
- Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.
- QuantCutover sidecar RAM is 1.130× plain HNSW graph and 1.040× graph+FP32 vectors (sidecar kind `binary`).
- CostBoundedAdaptiveHNSW: grid-mean Recall@10=0.998; 18/72 cells ≤ ExactSIMD p50, 57/72 cells ≤ BitsetHNSW p50; 1/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 4/6 cells.
- CostBoundedAdaptiveHNSW+Teleport: grid-mean Recall@10=1.000; 3/72 cells ≤ ExactSIMD p50, 55/72 cells ≤ BitsetHNSW p50; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 6/6 cells.
- CostBoundedAdaptiveHNSW+Teleport+QuantCutover: grid-mean Recall@10=1.000; 27/72 cells ≤ ExactSIMD p50, 56/72 cells ≤ BitsetHNSW p50; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 0/6 cells.

## Dataset `hard_intrinsic`

Measured on **N=50000**, **D=384**, **Q=50** `hard_intrinsic` unit-normalized vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build time **86.07s**. Unfiltered Recall@10 = **0.9680**. v2 work-budget `alpha=1.0`. v3 hardware calibration `r_hw=0.403`, `alpha_lat=0.500` (10.2 ms).

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM ratio |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 4.901 | 6.620 | 5984.5 | — | 1.000 |
| `PostFilterHNSW` | 0.413 | 1.710 | 2.158 | 1939.0 | — | 1.000 |
| `BitsetHNSW` | 0.938 | 10.413 | 12.798 | 26992.7 | — | 1.000 |
| `ACORN1` | 0.547 | 1.888 | 2.275 | 1686.7 | — | 1.000 |
| `RACORN1` | 0.936 | 10.347 | 12.449 | 26944.5 | — | 1.000 |
| `CostBoundedAdaptiveHNSW` | 0.992 | 1.971 | 3.741 | 2377.8 | 0.64% / 0.08% | 1.059 |
| `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.358 | 6.849 | 6589.6 | 0.61% / 4.64% | 1.059 |
| `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.584 | 2.993 | 7908.0 | 0.61% / 4.64% | 1.130 |

### Cell-by-cell win/loss vs ExactSIMD and BitsetHNSW

| Method | Cells | ≤ ExactSIMD p50 | > ExactSIMD p50 | ≤ BitsetHNSW p50 | > BitsetHNSW p50 | Recall < 0.98 |
|---|---:|---:|---:|---:|---:|---:|
| `CostBoundedAdaptiveHNSW` | 72 | 20 | 52 | 64 | 8 | 15 |
| `CostBoundedAdaptiveHNSW+Teleport` | 72 | 7 | 65 | 56 | 16 | 0 |
| `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 72 | 31 | 41 | 56 | 16 | 0 |

### RAM overhead

| Structure | Bytes | Ratio vs plain HNSW graph | Ratio vs graph+FP32 vectors |
|---|---:|---:|---:|
| Plain HNSW graph | 34000000 | 1.000 | 0.307 |
| FP32 vectors | 76800000 | 2.259 | 0.693 |
| CostBoundedAdaptiveHNSW (predicate index) | 36007136 | 1.059 | 1.018 |
| CostBoundedAdaptiveHNSW+Teleport | 36007136 | 1.059 | 1.018 |
| QuantCutover sidecar (`binary`) | 2400000 | 0.071 | 0.022 |
| CostBoundedAdaptiveHNSW+Teleport+QuantCutover | 38407136 | 1.130 | 1.040 |

### Selectivity × correlation × predicate type

#### Predicate type: `equality`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.025 | 0.036 | 29.7 | — |
| 0.05% | `PostFilterHNSW` | 0.004 | 0.586 | 0.942 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.992 | 17.936 | 23.769 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.012 | 0.052 | 0.067 | 84.4 | — |
| 0.05% | `RACORN1` | 0.964 | 17.795 | 19.780 | 48115.7 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.038 | 0.061 | 29.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.037 | 0.055 | 29.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.036 | 0.048 | 29.7 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.033 | 0.048 | 55.6 | — |
| 0.10% | `PostFilterHNSW` | 0.010 | 0.581 | 0.892 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.978 | 17.576 | 21.541 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.030 | 0.070 | 0.095 | 85.3 | — |
| 0.10% | `RACORN1` | 0.968 | 18.133 | 22.942 | 48108.5 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.047 | 0.064 | 55.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.044 | 0.061 | 55.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.058 | 0.116 | 55.6 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.126 | 0.150 | 255.0 | — |
| 0.50% | `PostFilterHNSW` | 0.050 | 0.607 | 0.868 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.914 | 11.974 | 14.920 | 41658.9 | — |
| 0.50% | `ACORN1` | 0.300 | 0.244 | 0.317 | 159.0 | — |
| 0.50% | `RACORN1` | 0.934 | 13.364 | 15.665 | 41947.0 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.211 | 0.249 | 255.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.146 | 0.194 | 255.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.144 | 0.170 | 255.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.283 | 0.331 | 505.5 | — |
| 1.00% | `PostFilterHNSW` | 0.084 | 0.608 | 0.887 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.862 | 8.453 | 10.182 | 34549.8 | — |
| 1.00% | `ACORN1` | 0.388 | 0.367 | 0.420 | 269.4 | — |
| 1.00% | `RACORN1` | 0.852 | 9.451 | 11.168 | 34443.6 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.309 | 0.356 | 505.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.299 | 0.325 | 505.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.297 | 0.329 | 505.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.514 | 1.585 | 2504.8 | — |
| 5.00% | `PostFilterHNSW` | 0.434 | 1.006 | 1.164 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.886 | 5.052 | 5.817 | 19458.7 | — |
| 5.00% | `ACORN1` | 0.688 | 1.044 | 1.120 | 981.9 | — |
| 5.00% | `RACORN1` | 0.886 | 5.332 | 6.093 | 19618.7 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.651 | 2.111 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.885 | 2.321 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.622 | 2.082 | 2504.8 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.015 | 3.243 | 5004.8 | — |
| 10.00% | `PostFilterHNSW` | 0.800 | 1.681 | 2.116 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.942 | 4.184 | 4.765 | 12875.3 | — |
| 10.00% | `ACORN1` | 0.902 | 2.552 | 3.383 | 1799.0 | — |
| 10.00% | `RACORN1` | 0.942 | 4.524 | 7.173 | 12956.4 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.052 | 3.159 | 5004.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.048 | 3.127 | 5004.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.273 | 2.401 | 7507.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 9.345 | 11.617 | 12504.6 | — |
| 25.00% | `PostFilterHNSW` | 0.908 | 2.511 | 2.707 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.962 | 3.936 | 4.393 | 6459.6 | — |
| 25.00% | `ACORN1` | 0.948 | 3.581 | 3.719 | 4001.2 | — |
| 25.00% | `RACORN1` | 0.962 | 3.902 | 4.488 | 6503.4 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.962 | 3.919 | 6.259 | 6459.6 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 10.134 | 11.405 | 17106.3 | 0.00% / 62.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 8.429 | 9.161 | 21106.3 | 0.00% / 62.00% |
| 50.00% | `ExactSIMD` | 1.000 | 22.463 | 26.166 | 25004.5 | — |
| 50.00% | `PostFilterHNSW` | 0.944 | 4.353 | 6.734 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.976 | 5.062 | 5.773 | 3350.9 | — |
| 50.00% | `ACORN1` | 0.986 | 6.451 | 7.178 | 6840.3 | — |
| 50.00% | `RACORN1` | 0.976 | 4.818 | 5.669 | 3361.2 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.976 | 4.818 | 13.186 | 3778.9 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 22.746 | 29.104 | 26685.5 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 8.428 | 10.358 | 30685.5 | 2.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.022 | 0.032 | 20.7 | — |
| 0.05% | `PostFilterHNSW` | 0.000 | 0.589 | 0.937 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.984 | 17.276 | 19.663 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.026 | 0.052 | 0.068 | 84.4 | — |
| 0.05% | `RACORN1` | 0.950 | 16.419 | 18.766 | 48095.2 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.036 | 0.057 | 20.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.035 | 0.053 | 20.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.034 | 0.053 | 20.7 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.030 | 0.045 | 49.4 | — |
| 0.10% | `PostFilterHNSW` | 0.014 | 0.530 | 0.785 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.970 | 17.248 | 19.350 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.030 | 0.058 | 0.075 | 85.3 | — |
| 0.10% | `RACORN1` | 0.972 | 19.909 | 23.422 | 48093.2 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.045 | 0.090 | 49.4 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.041 | 0.047 | 49.4 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.041 | 0.049 | 49.4 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.129 | 0.165 | 257.9 | — |
| 0.50% | `PostFilterHNSW` | 0.060 | 0.617 | 0.954 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.912 | 11.717 | 15.318 | 40741.1 | — |
| 0.50% | `ACORN1` | 0.294 | 0.277 | 0.388 | 156.7 | — |
| 0.50% | `RACORN1` | 0.910 | 14.545 | 18.698 | 41136.6 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.151 | 0.180 | 257.9 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.144 | 0.163 | 257.9 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.145 | 0.175 | 257.9 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.284 | 0.328 | 508.5 | — |
| 1.00% | `PostFilterHNSW` | 0.122 | 0.634 | 0.935 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.866 | 8.616 | 9.530 | 32840.7 | — |
| 1.00% | `ACORN1` | 0.422 | 0.393 | 0.508 | 269.7 | — |
| 1.00% | `RACORN1` | 0.864 | 9.831 | 10.855 | 32778.4 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.319 | 0.416 | 508.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.311 | 0.381 | 508.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.310 | 0.340 | 508.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.497 | 1.615 | 2509.2 | — |
| 5.00% | `PostFilterHNSW` | 0.524 | 1.057 | 1.442 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.880 | 5.155 | 6.256 | 18198.0 | — |
| 5.00% | `ACORN1` | 0.770 | 0.989 | 1.113 | 975.9 | — |
| 5.00% | `RACORN1` | 0.880 | 5.499 | 6.604 | 18352.5 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.541 | 1.606 | 2509.2 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.538 | 1.602 | 2509.2 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.535 | 1.638 | 2509.2 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.095 | 3.204 | 5010.4 | — |
| 10.00% | `PostFilterHNSW` | 0.820 | 1.655 | 1.853 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.930 | 4.312 | 6.791 | 11907.2 | — |
| 10.00% | `ACORN1` | 0.900 | 1.884 | 2.385 | 1802.3 | — |
| 10.00% | `RACORN1` | 0.930 | 4.193 | 5.252 | 12003.7 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.028 | 3.306 | 5010.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.047 | 3.120 | 5010.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.228 | 2.349 | 7515.4 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 9.052 | 16.653 | 12509.5 | — |
| 25.00% | `PostFilterHNSW` | 0.918 | 2.874 | 3.456 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.948 | 4.307 | 4.885 | 5843.0 | — |
| 25.00% | `ACORN1` | 0.946 | 4.495 | 6.144 | 3962.8 | — |
| 25.00% | `RACORN1` | 0.948 | 4.799 | 7.326 | 5894.7 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.948 | 4.415 | 7.897 | 5955.6 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 10.742 | 11.798 | 16700.3 | 2.00% / 28.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 7.743 | 8.859 | 20700.3 | 2.00% / 28.00% |
| 50.00% | `ExactSIMD` | 1.000 | 20.409 | 25.313 | 25011.5 | — |
| 50.00% | `PostFilterHNSW` | 0.948 | 3.950 | 4.497 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.972 | 4.482 | 4.980 | 3154.1 | — |
| 50.00% | `ACORN1` | 0.978 | 6.264 | 7.189 | 6745.5 | — |
| 50.00% | `RACORN1` | 0.972 | 4.513 | 4.974 | 3189.1 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.972 | 4.489 | 21.451 | 4033.1 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 21.118 | 24.231 | 26550.3 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 7.574 | 8.285 | 30550.3 | 4.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.037 | 22.0 | — |
| 0.05% | `PostFilterHNSW` | 0.004 | 0.590 | 0.936 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.980 | 17.023 | 20.269 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.016 | 0.056 | 0.078 | 84.3 | — |
| 0.05% | `RACORN1` | 0.970 | 16.453 | 18.271 | 48103.4 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.041 | 0.062 | 22.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.036 | 0.048 | 22.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.035 | 0.047 | 22.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.051 | 0.067 | 49.7 | — |
| 0.10% | `PostFilterHNSW` | 0.002 | 0.590 | 0.975 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.974 | 16.164 | 19.245 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.012 | 0.072 | 0.094 | 84.5 | — |
| 0.10% | `RACORN1` | 0.970 | 16.701 | 17.790 | 48109.0 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.064 | 0.075 | 49.7 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.063 | 0.079 | 49.7 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.063 | 0.077 | 49.7 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.245 | 0.273 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.066 | 0.800 | 1.148 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.922 | 11.357 | 13.974 | 42086.6 | — |
| 0.50% | `ACORN1` | 0.374 | 0.389 | 0.436 | 172.3 | — |
| 0.50% | `RACORN1` | 0.922 | 13.106 | 15.377 | 42308.9 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.271 | 0.301 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.266 | 0.329 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.269 | 0.299 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.588 | 0.764 | 500.5 | — |
| 1.00% | `PostFilterHNSW` | 0.112 | 0.979 | 1.347 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.898 | 8.806 | 10.535 | 34787.5 | — |
| 1.00% | `ACORN1` | 0.484 | 0.637 | 0.687 | 285.3 | — |
| 1.00% | `RACORN1` | 0.878 | 9.729 | 11.118 | 34801.1 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.594 | 1.474 | 500.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.592 | 0.625 | 500.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.594 | 0.646 | 500.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 2.341 | 2.468 | 2502.1 | — |
| 5.00% | `PostFilterHNSW` | 0.496 | 2.000 | 2.279 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.892 | 6.241 | 7.729 | 19792.0 | — |
| 5.00% | `ACORN1` | 0.720 | 1.885 | 2.002 | 1009.1 | — |
| 5.00% | `RACORN1` | 0.894 | 6.525 | 8.558 | 19919.8 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.378 | 2.510 | 2502.1 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.508 | 3.208 | 2502.1 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.431 | 2.863 | 2502.1 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 4.177 | 4.314 | 5004.4 | — |
| 10.00% | `PostFilterHNSW` | 0.788 | 2.970 | 3.235 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.934 | 6.293 | 7.711 | 12893.6 | — |
| 10.00% | `ACORN1` | 0.892 | 3.086 | 4.156 | 1818.8 | — |
| 10.00% | `RACORN1` | 0.934 | 6.287 | 7.346 | 13003.2 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 4.250 | 4.848 | 5004.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 4.222 | 4.354 | 5004.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 3.414 | 3.696 | 7506.4 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 10.267 | 15.070 | 12510.1 | — |
| 25.00% | `PostFilterHNSW` | 0.946 | 3.665 | 5.503 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.974 | 5.158 | 6.024 | 6370.0 | — |
| 25.00% | `ACORN1` | 0.980 | 4.261 | 5.810 | 3983.7 | — |
| 25.00% | `RACORN1` | 0.974 | 5.239 | 5.827 | 6425.2 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.976 | 5.088 | 7.772 | 6482.5 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 12.773 | 17.212 | 16948.7 | 2.00% / 66.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 8.258 | 8.599 | 20948.7 | 2.00% / 66.00% |
| 50.00% | `ExactSIMD` | 1.000 | 27.339 | 39.139 | 25016.3 | — |
| 50.00% | `PostFilterHNSW` | 0.946 | 5.108 | 6.256 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.972 | 5.711 | 9.521 | 3314.6 | — |
| 50.00% | `ACORN1` | 0.976 | 7.163 | 9.254 | 6747.4 | — |
| 50.00% | `RACORN1` | 0.972 | 5.595 | 6.179 | 3348.5 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.972 | 5.706 | 6.120 | 3314.6 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 25.850 | 33.409 | 26739.5 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 10.142 | 10.750 | 30739.5 | 0.00% / 0.00% |

#### Predicate type: `range`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.063 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.004 | 0.600 | 0.951 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.984 | 18.481 | 21.550 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.016 | 0.053 | 0.073 | 84.4 | — |
| 0.05% | `RACORN1` | 0.986 | 17.014 | 19.756 | 48114.7 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.038 | 0.054 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.039 | 0.043 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.038 | 0.045 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.034 | 0.048 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.590 | 0.902 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.994 | 19.341 | 22.562 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.026 | 0.060 | 0.081 | 85.1 | — |
| 0.10% | `RACORN1` | 0.996 | 17.978 | 21.028 | 48108.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.046 | 0.070 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.046 | 0.051 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.047 | 0.052 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.111 | 0.126 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.056 | 0.632 | 0.945 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.940 | 11.781 | 14.230 | 41699.1 | — |
| 0.50% | `ACORN1` | 0.314 | 0.213 | 0.252 | 154.3 | — |
| 0.50% | `RACORN1` | 0.930 | 13.298 | 16.038 | 42054.1 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.131 | 0.161 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.132 | 0.194 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.133 | 0.180 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.258 | 0.302 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.090 | 0.692 | 0.994 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.886 | 9.293 | 12.380 | 34131.3 | — |
| 1.00% | `ACORN1` | 0.422 | 0.355 | 0.408 | 269.0 | — |
| 1.00% | `RACORN1` | 0.866 | 9.343 | 11.244 | 34237.6 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.283 | 0.324 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.281 | 0.307 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.283 | 0.331 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.276 | 1.429 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.508 | 0.942 | 1.214 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.892 | 5.521 | 6.364 | 19287.4 | — |
| 5.00% | `ACORN1` | 0.742 | 0.822 | 1.034 | 973.5 | — |
| 5.00% | `RACORN1` | 0.892 | 5.189 | 7.191 | 19445.4 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.313 | 1.353 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.307 | 1.342 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.324 | 1.467 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.543 | 2.674 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.792 | 1.170 | 1.389 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.932 | 3.922 | 4.378 | 12892.0 | — |
| 10.00% | `ACORN1` | 0.894 | 1.284 | 1.395 | 1803.4 | — |
| 10.00% | `RACORN1` | 0.932 | 3.838 | 5.015 | 12986.2 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.576 | 2.654 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.591 | 2.754 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 1.734 | 1.823 | 7500.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 8.014 | 9.896 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.914 | 1.690 | 1.847 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.960 | 3.082 | 3.482 | 6454.6 | — |
| 25.00% | `ACORN1` | 0.966 | 2.390 | 2.851 | 3989.0 | — |
| 25.00% | `RACORN1` | 0.960 | 3.236 | 3.730 | 6510.5 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.960 | 3.154 | 5.977 | 6581.3 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 9.375 | 9.842 | 17028.2 | 2.00% / 54.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.355 | 6.857 | 21028.2 | 2.00% / 54.00% |
| 50.00% | `ExactSIMD` | 1.000 | 19.899 | 41.107 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.948 | 2.753 | 3.400 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.970 | 3.578 | 4.471 | 3292.0 | — |
| 50.00% | `ACORN1` | 0.974 | 5.577 | 6.836 | 6851.0 | — |
| 50.00% | `RACORN1` | 0.970 | 3.423 | 4.066 | 3324.0 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.970 | 3.523 | 14.329 | 3736.4 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 22.142 | 24.449 | 26654.3 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.993 | 9.031 | 30654.3 | 2.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.040 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.106 | 0.647 | 1.231 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.982 | 21.560 | 24.431 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.036 | 0.058 | 0.077 | 84.6 | — |
| 0.05% | `RACORN1` | 0.968 | 22.313 | 25.170 | 48109.5 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.040 | 0.052 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.039 | 0.047 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.039 | 0.058 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.037 | 0.053 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.114 | 0.635 | 0.993 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.976 | 22.309 | 26.392 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.044 | 0.064 | 0.081 | 85.3 | — |
| 0.10% | `RACORN1` | 0.966 | 20.521 | 23.974 | 48100.2 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.050 | 0.069 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.048 | 0.061 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.048 | 0.057 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.125 | 0.145 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.146 | 0.657 | 0.955 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.930 | 14.914 | 18.700 | 41541.1 | — |
| 0.50% | `ACORN1` | 0.286 | 0.260 | 0.308 | 161.5 | — |
| 0.50% | `RACORN1` | 0.928 | 13.927 | 18.376 | 41898.7 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.141 | 0.191 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.138 | 0.158 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.138 | 0.161 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.284 | 0.316 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.194 | 0.652 | 0.932 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.906 | 9.361 | 11.316 | 34215.4 | — |
| 1.00% | `ACORN1` | 0.430 | 0.354 | 0.386 | 271.2 | — |
| 1.00% | `RACORN1` | 0.888 | 9.856 | 11.033 | 34428.4 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.297 | 0.325 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.297 | 0.330 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.298 | 0.348 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.389 | 1.478 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.560 | 0.874 | 1.134 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.912 | 5.360 | 6.352 | 19103.0 | — |
| 5.00% | `ACORN1` | 0.772 | 0.898 | 0.957 | 989.6 | — |
| 5.00% | `RACORN1` | 0.912 | 5.620 | 6.831 | 19269.1 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.397 | 1.445 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.413 | 1.528 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.420 | 1.459 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.739 | 2.879 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.830 | 1.242 | 1.443 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.942 | 4.199 | 5.640 | 12597.6 | — |
| 10.00% | `ACORN1` | 0.894 | 1.589 | 1.779 | 1813.5 | — |
| 10.00% | `RACORN1` | 0.942 | 3.962 | 5.085 | 12704.2 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.750 | 2.888 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.783 | 2.879 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.826 | 1.910 | 7500.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 8.833 | 11.620 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.922 | 1.751 | 2.003 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.972 | 3.366 | 4.140 | 6085.8 | — |
| 25.00% | `ACORN1` | 0.974 | 2.997 | 3.317 | 3953.5 | — |
| 25.00% | `RACORN1` | 0.972 | 3.510 | 4.340 | 6143.4 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.972 | 3.406 | 8.940 | 6331.2 | 4.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 10.263 | 11.068 | 16643.1 | 4.00% / 44.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.752 | 8.539 | 20643.1 | 4.00% / 44.00% |
| 50.00% | `ExactSIMD` | 1.000 | 22.358 | 29.441 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.962 | 2.693 | 3.350 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.982 | 3.320 | 4.031 | 3198.3 | — |
| 50.00% | `ACORN1` | 0.984 | 5.022 | 5.644 | 6480.1 | — |
| 50.00% | `RACORN1` | 0.982 | 3.188 | 3.924 | 3219.0 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.982 | 3.304 | 3.932 | 3198.3 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 21.164 | 29.055 | 26627.6 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.722 | 7.724 | 30627.6 | 0.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.044 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.008 | 0.577 | 0.918 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.992 | 17.814 | 22.161 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.004 | 0.055 | 0.074 | 84.2 | — |
| 0.05% | `RACORN1` | 0.982 | 16.993 | 19.679 | 48101.5 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.038 | 0.055 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.038 | 0.050 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.038 | 0.052 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.035 | 0.048 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.020 | 0.600 | 0.962 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.982 | 17.895 | 23.304 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.014 | 0.061 | 0.085 | 84.8 | — |
| 0.10% | `RACORN1` | 0.980 | 18.038 | 20.244 | 48106.5 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.046 | 0.061 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.046 | 0.051 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.046 | 0.051 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.112 | 0.145 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.076 | 0.640 | 1.013 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.918 | 11.509 | 14.834 | 41722.9 | — |
| 0.50% | `ACORN1` | 0.446 | 0.253 | 0.297 | 190.7 | — |
| 0.50% | `RACORN1` | 0.938 | 12.581 | 13.972 | 42062.5 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.130 | 0.160 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.131 | 0.149 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.130 | 0.159 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.258 | 0.307 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.112 | 0.683 | 1.028 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.880 | 9.084 | 11.926 | 34600.4 | — |
| 1.00% | `ACORN1` | 0.584 | 0.363 | 0.412 | 318.1 | — |
| 1.00% | `RACORN1` | 0.896 | 9.742 | 12.628 | 34577.2 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.286 | 0.340 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.286 | 0.318 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.285 | 0.320 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.276 | 1.352 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.428 | 0.911 | 1.208 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.862 | 4.903 | 6.754 | 19457.5 | — |
| 5.00% | `ACORN1` | 0.712 | 0.836 | 0.906 | 1072.2 | — |
| 5.00% | `RACORN1` | 0.864 | 5.482 | 7.800 | 19613.7 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.315 | 1.443 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.307 | 1.388 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.310 | 1.389 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.540 | 2.704 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.634 | 1.210 | 1.739 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.872 | 3.866 | 4.947 | 13029.2 | — |
| 10.00% | `ACORN1` | 0.826 | 1.314 | 1.431 | 1883.2 | — |
| 10.00% | `RACORN1` | 0.874 | 4.015 | 5.593 | 13130.1 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.593 | 2.684 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.629 | 4.511 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 1.744 | 1.853 | 7500.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 8.128 | 11.252 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.864 | 1.650 | 1.856 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.922 | 3.125 | 4.088 | 6638.5 | — |
| 25.00% | `ACORN1` | 0.932 | 2.499 | 3.048 | 3986.1 | — |
| 25.00% | `RACORN1` | 0.922 | 3.216 | 4.032 | 6708.1 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.924 | 3.036 | 5.972 | 6716.9 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 9.343 | 11.884 | 16765.9 | 2.00% / 66.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.265 | 6.732 | 20765.9 | 2.00% / 66.00% |
| 50.00% | `ExactSIMD` | 1.000 | 19.701 | 25.043 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.942 | 2.842 | 3.611 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.970 | 3.709 | 5.324 | 3515.1 | — |
| 50.00% | `ACORN1` | 0.970 | 5.754 | 7.014 | 6372.6 | — |
| 50.00% | `RACORN1` | 0.968 | 3.747 | 5.095 | 3533.6 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.976 | 3.779 | 27.070 | 6050.2 | 12.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.996 | 24.426 | 27.661 | 26565.4 | 12.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.996 | 6.605 | 8.278 | 30565.4 | 12.00% / 0.00% |

#### Predicate type: `compound`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.037 | 0.050 | 20.0 | — |
| 0.05% | `PostFilterHNSW` | 0.002 | 0.654 | 1.034 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 1.000 | 21.745 | 29.268 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.020 | 0.070 | 0.111 | 84.4 | — |
| 0.05% | `RACORN1` | 0.998 | 20.597 | 23.133 | 48109.2 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.051 | 0.073 | 20.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.049 | 0.055 | 20.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.049 | 0.053 | 20.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.046 | 0.057 | 44.0 | — |
| 0.10% | `PostFilterHNSW` | 0.002 | 0.643 | 1.017 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 1.000 | 23.429 | 26.146 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.032 | 0.077 | 0.096 | 85.7 | — |
| 0.10% | `RACORN1` | 0.996 | 23.164 | 25.539 | 48105.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.060 | 0.079 | 44.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.059 | 0.070 | 44.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.058 | 0.071 | 44.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.142 | 0.171 | 224.8 | — |
| 0.50% | `PostFilterHNSW` | 0.050 | 0.756 | 1.801 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.944 | 14.433 | 18.533 | 42931.3 | — |
| 0.50% | `ACORN1` | 0.328 | 0.243 | 0.318 | 148.9 | — |
| 0.50% | `RACORN1` | 0.952 | 16.075 | 19.247 | 43098.4 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.166 | 0.193 | 224.8 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.163 | 0.191 | 224.8 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.162 | 0.184 | 224.8 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.334 | 0.374 | 470.3 | — |
| 1.00% | `PostFilterHNSW` | 0.090 | 0.829 | 1.155 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.898 | 9.745 | 15.095 | 34974.3 | — |
| 1.00% | `ACORN1` | 0.448 | 0.434 | 0.542 | 262.5 | — |
| 1.00% | `RACORN1` | 0.876 | 11.242 | 15.360 | 34873.8 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.366 | 0.402 | 470.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.360 | 0.401 | 470.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.360 | 0.391 | 470.3 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.723 | 1.777 | 2351.0 | — |
| 5.00% | `PostFilterHNSW` | 0.476 | 1.487 | 1.770 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.868 | 6.282 | 7.325 | 20020.1 | — |
| 5.00% | `ACORN1` | 0.656 | 1.275 | 1.360 | 916.6 | — |
| 5.00% | `RACORN1` | 0.872 | 6.396 | 8.274 | 20188.7 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.768 | 1.821 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.761 | 1.825 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.768 | 1.819 | 2351.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.889 | 4.725 | 4291.7 | — |
| 10.00% | `PostFilterHNSW` | 0.722 | 2.738 | 3.078 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.918 | 7.770 | 11.188 | 14141.2 | — |
| 10.00% | `ACORN1` | 0.858 | 2.405 | 2.926 | 1591.5 | — |
| 10.00% | `RACORN1` | 0.920 | 7.291 | 9.542 | 14208.1 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.407 | 4.141 | 4291.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.442 | 4.133 | 4291.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 2.714 | 3.245 | 6437.3 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 5.901 | 6.276 | 7615.8 | — |
| 25.00% | `PostFilterHNSW` | 0.886 | 3.594 | 4.836 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.942 | 6.510 | 7.223 | 9674.6 | — |
| 25.00% | `ACORN1` | 0.938 | 3.942 | 4.039 | 2626.3 | — |
| 25.00% | `RACORN1` | 0.942 | 6.638 | 7.789 | 9754.7 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 5.913 | 6.058 | 7615.8 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.856 | 6.225 | 7615.8 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 4.637 | 4.812 | 11423.4 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 11.595 | 19.109 | 17190.3 | — |
| 50.00% | `PostFilterHNSW` | 0.926 | 5.255 | 5.583 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.964 | 6.473 | 6.950 | 4779.6 | — |
| 50.00% | `ACORN1` | 0.972 | 6.681 | 9.107 | 5240.4 | — |
| 50.00% | `RACORN1` | 0.964 | 6.665 | 8.187 | 4815.8 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.964 | 6.651 | 10.123 | 5039.8 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 13.853 | 15.122 | 20299.5 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 9.337 | 10.636 | 24299.5 | 2.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.055 | 0.069 | 26.2 | — |
| 0.05% | `PostFilterHNSW` | 0.002 | 0.705 | 1.119 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.962 | 23.747 | 27.351 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.012 | 0.085 | 0.110 | 84.4 | — |
| 0.05% | `RACORN1` | 0.946 | 20.381 | 21.770 | 48103.1 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.068 | 0.085 | 26.2 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.064 | 0.078 | 26.2 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.064 | 0.084 | 26.2 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.077 | 0.116 | 53.7 | — |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.663 | 1.009 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.964 | 21.291 | 25.852 | 48553.8 | — |
| 0.10% | `ACORN1` | 0.024 | 0.104 | 0.181 | 85.5 | — |
| 0.10% | `RACORN1` | 0.960 | 20.821 | 24.149 | 48052.2 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.088 | 0.135 | 53.7 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.084 | 0.126 | 53.7 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.082 | 0.128 | 53.7 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.267 | 0.363 | 228.5 | — |
| 0.50% | `PostFilterHNSW` | 0.042 | 0.810 | 1.116 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.934 | 13.984 | 16.867 | 42861.2 | — |
| 0.50% | `ACORN1` | 0.268 | 0.369 | 0.506 | 140.7 | — |
| 0.50% | `RACORN1` | 0.942 | 14.356 | 18.255 | 43186.7 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.294 | 0.424 | 228.5 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.284 | 0.388 | 228.5 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.286 | 0.377 | 228.5 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.567 | 0.645 | 456.5 | — |
| 1.00% | `PostFilterHNSW` | 0.078 | 0.979 | 1.276 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.890 | 11.582 | 14.811 | 35867.8 | — |
| 1.00% | `ACORN1` | 0.412 | 0.691 | 0.760 | 253.5 | — |
| 1.00% | `RACORN1` | 0.896 | 10.711 | 17.289 | 35806.6 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.594 | 0.682 | 456.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.582 | 0.633 | 456.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.579 | 0.623 | 456.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 2.741 | 3.088 | 2742.2 | — |
| 5.00% | `PostFilterHNSW` | 0.486 | 2.313 | 2.570 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.900 | 6.976 | 8.278 | 18682.5 | — |
| 5.00% | `ACORN1` | 0.784 | 2.196 | 2.457 | 1057.0 | — |
| 5.00% | `RACORN1` | 0.902 | 6.672 | 8.236 | 18838.9 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.727 | 3.050 | 2742.2 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.746 | 3.071 | 2742.2 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.735 | 3.058 | 2742.2 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 5.481 | 6.037 | 7092.8 | — |
| 10.00% | `PostFilterHNSW` | 0.862 | 3.254 | 3.507 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.946 | 5.804 | 6.706 | 10075.7 | — |
| 10.00% | `ACORN1` | 0.922 | 3.685 | 3.977 | 2449.0 | — |
| 10.00% | `RACORN1` | 0.946 | 5.783 | 6.809 | 10162.3 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 5.590 | 6.186 | 7092.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.653 | 6.057 | 7092.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 4.381 | 5.594 | 10638.9 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 27.718 | 32.948 | 28837.0 | — |
| 25.00% | `PostFilterHNSW` | 0.948 | 6.442 | 6.856 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.978 | 6.876 | 7.296 | 2815.1 | — |
| 25.00% | `ACORN1` | 0.982 | 9.008 | 9.860 | 7074.1 | — |
| 25.00% | `RACORN1` | 0.978 | 6.882 | 7.931 | 2830.5 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.978 | 7.075 | 30.764 | 3881.1 | 4.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 35.828 | 54.469 | 30018.5 | 4.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 10.718 | 11.318 | 34018.5 | 4.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 50.358 | 64.226 | 48340.9 | — |
| 50.00% | `PostFilterHNSW` | 0.968 | 8.210 | 8.642 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.968 | 8.344 | 10.845 | 1939.0 | — |
| 50.00% | `ACORN1` | 0.968 | 8.753 | 12.671 | 2831.4 | — |
| 50.00% | `RACORN1` | 0.966 | 8.355 | 13.134 | 1949.2 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.968 | 8.535 | 9.171 | 1939.0 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 56.870 | 84.516 | 48465.1 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 12.786 | 17.388 | 52465.1 | 0.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.039 | 0.052 | 21.4 | — |
| 0.05% | `PostFilterHNSW` | 0.004 | 0.727 | 1.113 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.990 | 32.818 | 37.792 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.008 | 0.072 | 0.090 | 84.3 | — |
| 0.05% | `RACORN1` | 0.982 | 22.200 | 26.950 | 48097.7 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.053 | 0.118 | 21.4 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.051 | 0.074 | 21.4 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.052 | 0.079 | 21.4 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.084 | 0.121 | 59.0 | — |
| 0.10% | `PostFilterHNSW` | 0.022 | 0.654 | 1.032 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.988 | 19.374 | 26.149 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.026 | 0.094 | 0.181 | 85.3 | — |
| 0.10% | `RACORN1` | 0.984 | 15.535 | 18.336 | 48109.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.072 | 0.093 | 59.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.069 | 0.082 | 59.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.067 | 0.080 | 59.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.159 | 0.183 | 226.4 | — |
| 0.50% | `PostFilterHNSW` | 0.060 | 0.725 | 1.118 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.950 | 12.317 | 16.223 | 42583.6 | — |
| 0.50% | `ACORN1` | 0.450 | 0.311 | 0.353 | 184.7 | — |
| 0.50% | `RACORN1` | 0.954 | 12.625 | 14.317 | 42939.7 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.182 | 0.220 | 226.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.178 | 0.205 | 226.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.181 | 0.211 | 226.4 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.377 | 0.481 | 443.4 | — |
| 1.00% | `PostFilterHNSW` | 0.098 | 0.788 | 1.127 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.904 | 10.155 | 12.509 | 36121.0 | — |
| 1.00% | `ACORN1` | 0.574 | 0.457 | 0.511 | 294.7 | — |
| 1.00% | `RACORN1` | 0.898 | 11.233 | 14.608 | 36106.9 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.386 | 0.440 | 443.4 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.375 | 0.457 | 443.4 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.368 | 0.406 | 443.4 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.909 | 2.233 | 2409.3 | — |
| 5.00% | `PostFilterHNSW` | 0.396 | 1.615 | 1.929 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.848 | 6.187 | 8.485 | 20124.8 | — |
| 5.00% | `ACORN1` | 0.710 | 1.763 | 1.915 | 1046.3 | — |
| 5.00% | `RACORN1` | 0.848 | 7.101 | 10.761 | 20313.6 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.216 | 2.465 | 2409.3 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.246 | 2.526 | 2409.3 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.908 | 2.066 | 2409.3 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.760 | 3.978 | 5025.0 | — |
| 10.00% | `PostFilterHNSW` | 0.636 | 2.463 | 3.015 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.870 | 5.577 | 7.429 | 13159.5 | — |
| 10.00% | `ACORN1` | 0.810 | 2.587 | 2.830 | 1896.0 | — |
| 10.00% | `RACORN1` | 0.872 | 5.623 | 7.384 | 13248.5 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.826 | 5.201 | 5025.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.814 | 3.989 | 5025.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 2.972 | 3.164 | 7507.1 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 5.759 | 6.723 | 8057.6 | — |
| 25.00% | `PostFilterHNSW` | 0.810 | 3.349 | 3.556 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.912 | 6.076 | 7.563 | 9379.8 | — |
| 25.00% | `ACORN1` | 0.892 | 3.838 | 4.617 | 2783.7 | — |
| 25.00% | `RACORN1` | 0.912 | 6.054 | 7.359 | 9445.0 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.996 | 5.865 | 10.586 | 8518.8 | 2.00% / 6.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.851 | 8.863 | 8601.0 | 0.00% / 14.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 4.559 | 7.161 | 12533.8 | 0.00% / 14.00% |
| 50.00% | `ExactSIMD` | 1.000 | 13.438 | 27.659 | 19587.7 | — |
| 50.00% | `PostFilterHNSW` | 0.918 | 5.591 | 7.233 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.948 | 6.943 | 8.847 | 4500.2 | — |
| 50.00% | `ACORN1` | 0.964 | 7.379 | 8.821 | 5603.6 | — |
| 50.00% | `RACORN1` | 0.948 | 5.868 | 6.755 | 4553.7 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.950 | 5.858 | 12.701 | 5364.0 | 6.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 13.621 | 22.179 | 22237.7 | 6.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 8.585 | 10.267 | 26237.7 | 6.00% / 0.00% |

### CostBounded cutover rates

| Predicate | Regime | Selectivity | Method | Exact floor | Wald-SPRT cutover | Budget cutover | Graph completed |
|---|---|---:|---|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 62.00% | 38.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 62.00% | 38.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 28.00% | 70.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 28.00% | 70.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 66.00% | 32.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 66.00% | 32.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 0.00% | 100.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 54.00% | 44.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 54.00% | 44.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 44.00% | 52.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 44.00% | 52.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 0.00% | 100.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 66.00% | 32.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 66.00% | 32.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 12.00% | 0.00% | 88.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 12.00% | 0.00% | 88.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 12.00% | 0.00% | 88.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 86.00% | 2.00% | 6.00% | 6.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 86.00% | 0.00% | 14.00% | 0.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 86.00% | 0.00% | 14.00% | 0.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 6.00% | 0.00% | 94.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 6.00% | 0.00% | 94.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 6.00% | 0.00% | 94.00% |

### Key takeaways

- Dataset `hard_intrinsic`: unfiltered base HNSW Recall@10 = 0.9680 with M=16, efConstruction=200, efSearch=100.
- Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.
- QuantCutover sidecar RAM is 1.130× plain HNSW graph and 1.040× graph+FP32 vectors (sidecar kind `binary`).
- CostBoundedAdaptiveHNSW: grid-mean Recall@10=0.992; 20/72 cells ≤ ExactSIMD p50, 64/72 cells ≤ BitsetHNSW p50; 15/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 4/6 cells.
- CostBoundedAdaptiveHNSW+Teleport: grid-mean Recall@10=1.000; 7/72 cells ≤ ExactSIMD p50, 56/72 cells ≤ BitsetHNSW p50; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 6/6 cells.
- CostBoundedAdaptiveHNSW+Teleport+QuantCutover: grid-mean Recall@10=1.000; 31/72 cells ≤ ExactSIMD p50, 56/72 cells ≤ BitsetHNSW p50; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 0/6 cells.
