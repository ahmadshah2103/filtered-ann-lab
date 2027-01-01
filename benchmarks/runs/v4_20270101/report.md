# Filtered ANN Lab — Benchmark Report

v4 suite: **N=50000**, **D=384**, **Q=50**, datasets `clustered, hard_intrinsic`. Wall time **529.17s**.

All graph methods share the **same HNSW graph and L2 kernel**. Ground truth is `ExactSIMD` over the predicate match set. Workloads cover equality, numeric range, and compound predicates. Cutover % is reported as SPRT / budget for cost-bounded methods.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

## Dataset `clustered`

Measured on **N=50000**, **D=384**, **Q=50** `clustered` unit-normalized vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build time **88.51s**. Unfiltered Recall@10 = **0.9940**. v2 work-budget `alpha=1.0`. v3 hardware calibration `r_hw=0.476`, `alpha_lat=0.500` (11.4 ms). v4 atlas `K=514`, IVF `K=896`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM ratio vs graph | RAM ratio vs graph+FP32 | nprobe_eff |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 4.882 | 6.777 | 5954.3 | — | 1.000 | 0.307 | — |
| `PostFilterHNSW` | 0.419 | 1.746 | 2.173 | 1745.5 | — | 1.000 | 0.307 | — |
| `BitsetHNSW` | 0.954 | 10.176 | 13.320 | 27012.9 | — | 1.000 | 0.307 | — |
| `ACORN1` | 0.568 | 1.844 | 2.209 | 1601.6 | — | 1.000 | 0.307 | — |
| `RACORN1` | 0.950 | 9.998 | 12.215 | 26978.4 | — | 1.000 | 0.307 | — |
| `CostBoundedAdaptiveHNSW` | 0.998 | 1.989 | 4.000 | 2343.4 | 1.19% / 0.00% | 1.059 | 1.018 | — |
| `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.340 | 6.710 | 6490.6 | 1.19% / 2.58% | 1.059 | 1.018 | — |
| `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.679 | 3.225 | 7803.8 | 1.19% / 2.58% | 1.130 | 1.040 | — |
| `AtlasAdaptiveHNSW+QuantCutover` | 0.999 | 1.929 | 2.964 | 3219.4 | 1.19% / 2.58% | 1.157 | 1.048 | — |
| `BitmapPrunedIVF-RaBitQ` | 1.000 | 5.666 | 7.146 | 3247.3 | — / 0.00% | 2.514 | 0.772 | 35.20 |
| `SOAR-BitmapIVF-RaBitQ` | 1.000 | 7.200 | 9.034 | 3253.7 | — / 0.00% | 2.612 | 0.802 | 26.76 |

### Cell-by-cell win/loss vs ExactSIMD and BitsetHNSW

| Method | Cells | ≤ ExactSIMD p50 | > ExactSIMD p50 | ≤ BitsetHNSW p50 | > BitsetHNSW p50 | Recall < 0.98 |
|---|---:|---:|---:|---:|---:|---:|
| `CostBoundedAdaptiveHNSW` | 72 | 17 | 55 | 64 | 8 | 1 |
| `CostBoundedAdaptiveHNSW+Teleport` | 72 | 4 | 68 | 56 | 16 | 0 |
| `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 72 | 28 | 44 | 56 | 16 | 0 |
| `AtlasAdaptiveHNSW+QuantCutover` | 72 | 27 | 45 | 61 | 11 | 0 |
| `BitmapPrunedIVF-RaBitQ` | 72 | 16 | 56 | 56 | 16 | 0 |
| `SOAR-BitmapIVF-RaBitQ` | 72 | 15 | 57 | 55 | 17 | 0 |

### RAM overhead

| Structure | Bytes | Ratio vs plain HNSW graph | Ratio vs graph+FP32 vectors |
|---|---:|---:|---:|
| Plain HNSW graph | 34000000 | 1.000 | 0.307 |
| FP32 vectors | 76800000 | 2.259 | 0.693 |
| CostBoundedAdaptiveHNSW (predicate index) | 36020128 | 1.059 | 1.018 |
| CostBoundedAdaptiveHNSW+Teleport | 36020128 | 1.059 | 1.018 |
| QuantCutover sidecar (`binary`) | 2400000 | 0.071 | 0.022 |
| CostBoundedAdaptiveHNSW+Teleport+QuantCutover | 38420128 | 1.130 | 1.040 |
| Anchor Atlas (`K=514`) | 908008 | 0.027 | 0.008 |
| AtlasAdaptiveHNSW+QuantCutover | 39328136 | 1.157 | 1.048 |
| BitmapPrunedIVF-RaBitQ (no HNSW edges; includes FP32) | 85486496 | 2.514 | 0.772 |
| SOAR-BitmapIVF-RaBitQ (no HNSW edges; includes FP32) | 88815168 | 2.612 | 0.802 |

### Selectivity × correlation × predicate type

#### Predicate type: `equality`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.025 | 0.031 | 29.7 | — |
| 0.05% | `PostFilterHNSW` | 0.008 | 0.501 | 0.733 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.984 | 14.858 | 17.253 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.014 | 0.051 | 0.070 | 86.3 | — |
| 0.05% | `RACORN1` | 0.952 | 14.779 | 15.464 | 48366.9 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.039 | 0.061 | 29.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.037 | 0.053 | 29.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.037 | 0.067 | 29.7 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.038 | 0.054 | 29.7 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.029 | 0.045 | 29.7 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.029 | 0.046 | 29.7 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.035 | 0.053 | 55.6 | — |
| 0.10% | `PostFilterHNSW` | 0.010 | 0.557 | 0.757 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.984 | 15.975 | 19.359 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.016 | 0.057 | 0.077 | 86.9 | — |
| 0.10% | `RACORN1` | 0.956 | 15.993 | 17.983 | 48359.5 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.048 | 0.063 | 55.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.046 | 0.056 | 55.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.045 | 0.057 | 55.6 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.045 | 0.060 | 55.6 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.037 | 0.049 | 55.6 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.037 | 0.041 | 55.6 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.126 | 0.143 | 255.0 | — |
| 0.50% | `PostFilterHNSW` | 0.048 | 0.578 | 0.808 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.920 | 12.331 | 15.183 | 42100.7 | — |
| 0.50% | `ACORN1` | 0.264 | 0.259 | 0.343 | 156.7 | — |
| 0.50% | `RACORN1` | 0.920 | 12.862 | 14.498 | 42336.0 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.155 | 0.178 | 255.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.148 | 0.169 | 255.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.145 | 0.170 | 255.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.147 | 0.178 | 255.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.131 | 0.155 | 255.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.129 | 0.151 | 255.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.285 | 0.318 | 505.5 | — |
| 1.00% | `PostFilterHNSW` | 0.108 | 0.579 | 0.771 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.892 | 8.491 | 11.887 | 34814.5 | — |
| 1.00% | `ACORN1` | 0.454 | 0.365 | 0.425 | 272.4 | — |
| 1.00% | `RACORN1` | 0.900 | 9.008 | 11.318 | 34771.3 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.311 | 0.944 | 505.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.299 | 0.335 | 505.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.297 | 0.340 | 505.5 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.297 | 0.319 | 505.5 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.276 | 0.296 | 505.5 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.276 | 0.305 | 505.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.544 | 1.620 | 2504.8 | — |
| 5.00% | `PostFilterHNSW` | 0.506 | 0.978 | 1.158 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.940 | 5.159 | 5.888 | 19233.4 | — |
| 5.00% | `ACORN1` | 0.826 | 1.019 | 1.103 | 969.8 | — |
| 5.00% | `RACORN1` | 0.942 | 5.073 | 5.915 | 19384.2 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.550 | 1.700 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.550 | 1.621 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.600 | 1.693 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.588 | 1.659 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.569 | 2.264 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.504 | 1.584 | 2504.8 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.140 | 3.487 | 5004.8 | — |
| 10.00% | `PostFilterHNSW` | 0.828 | 1.618 | 1.753 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.980 | 4.037 | 4.543 | 12487.5 | — |
| 10.00% | `ACORN1` | 0.954 | 1.900 | 1.989 | 1774.2 | — |
| 10.00% | `RACORN1` | 0.980 | 4.193 | 4.708 | 12587.1 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.180 | 4.792 | 5004.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.676 | 4.897 | 5004.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.403 | 2.646 | 7507.0 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.364 | 2.582 | 7507.0 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 3.213 | 3.381 | 5004.8 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 3.132 | 3.404 | 5004.8 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 8.745 | 10.875 | 12504.6 | — |
| 25.00% | `PostFilterHNSW` | 0.978 | 2.330 | 2.624 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.998 | 3.481 | 3.955 | 5823.1 | — |
| 25.00% | `ACORN1` | 0.998 | 3.525 | 4.951 | 3881.1 | — |
| 25.00% | `RACORN1` | 0.998 | 3.481 | 4.061 | 5877.1 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.998 | 3.402 | 8.539 | 6264.0 | 6.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 10.258 | 10.923 | 16609.1 | 6.00% / 20.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 7.497 | 7.944 | 20609.1 | 6.00% / 20.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.740 | 8.536 | 9705.9 | 6.00% / 20.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.998 | 27.241 | 29.655 | 8919.2 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.998 | 37.402 | 40.400 | 8939.1 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 18.732 | 29.401 | 25004.5 | — |
| 50.00% | `PostFilterHNSW` | 0.990 | 3.802 | 4.011 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 1.000 | 4.386 | 5.228 | 2775.9 | — |
| 50.00% | `ACORN1` | 1.000 | 5.436 | 6.205 | 6192.5 | — |
| 50.00% | `RACORN1` | 1.000 | 4.075 | 4.476 | 2796.3 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.781 | 16.612 | 3685.4 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 17.901 | 19.030 | 26386.3 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.569 | 7.742 | 30386.3 | 4.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 4.026 | 8.507 | 3916.8 | 4.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 18.478 | 22.699 | 8939.2 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 22.048 | 38.419 | 8978.2 | 0.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.037 | 22.3 | — |
| 0.05% | `PostFilterHNSW` | 0.008 | 0.555 | 0.968 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.980 | 16.600 | 21.037 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.016 | 0.054 | 0.068 | 86.3 | — |
| 0.05% | `RACORN1` | 0.970 | 15.368 | 17.253 | 48369.3 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.037 | 0.049 | 22.3 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.036 | 0.042 | 22.3 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.036 | 0.048 | 22.3 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.035 | 0.047 | 22.3 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.027 | 0.039 | 22.3 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.027 | 0.035 | 22.3 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.034 | 0.042 | 50.6 | — |
| 0.10% | `PostFilterHNSW` | 0.014 | 0.607 | 0.954 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.978 | 29.940 | 34.907 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.022 | 0.065 | 0.091 | 87.0 | — |
| 0.10% | `RACORN1` | 0.960 | 22.999 | 28.161 | 48362.8 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.050 | 0.106 | 50.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.047 | 0.109 | 50.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.045 | 0.058 | 50.6 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.046 | 0.068 | 50.6 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.037 | 0.043 | 50.6 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.037 | 0.044 | 50.6 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.132 | 0.227 | 259.4 | — |
| 0.50% | `PostFilterHNSW` | 0.062 | 0.602 | 1.903 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.906 | 10.428 | 13.171 | 41068.8 | — |
| 0.50% | `ACORN1` | 0.336 | 0.275 | 0.364 | 169.1 | — |
| 0.50% | `RACORN1` | 0.912 | 11.500 | 12.696 | 41432.8 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.161 | 0.220 | 259.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.148 | 0.179 | 259.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.143 | 0.159 | 259.4 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.149 | 0.226 | 259.4 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.158 | 0.226 | 259.4 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.159 | 0.204 | 259.4 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.258 | 0.293 | 508.6 | — |
| 1.00% | `PostFilterHNSW` | 0.122 | 0.563 | 0.796 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.884 | 8.586 | 10.349 | 33065.3 | — |
| 1.00% | `ACORN1` | 0.450 | 0.362 | 0.423 | 272.3 | — |
| 1.00% | `RACORN1` | 0.878 | 8.735 | 10.303 | 33014.5 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.299 | 0.356 | 508.6 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.285 | 0.406 | 508.6 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.283 | 0.307 | 508.6 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.285 | 0.314 | 508.6 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.266 | 0.302 | 508.6 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.264 | 0.298 | 508.6 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.494 | 1.557 | 2507.8 | — |
| 5.00% | `PostFilterHNSW` | 0.520 | 0.973 | 1.213 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.934 | 4.646 | 5.251 | 17716.4 | — |
| 5.00% | `ACORN1` | 0.826 | 1.001 | 1.128 | 975.1 | — |
| 5.00% | `RACORN1` | 0.936 | 4.771 | 5.432 | 17857.4 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.531 | 1.590 | 2507.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.479 | 1.579 | 2507.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.482 | 1.548 | 2507.8 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.524 | 1.663 | 2507.8 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.477 | 1.596 | 2507.8 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.476 | 1.608 | 2507.8 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.137 | 3.354 | 5008.8 | — |
| 10.00% | `PostFilterHNSW` | 0.846 | 1.658 | 1.789 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.966 | 4.075 | 4.665 | 11377.3 | — |
| 10.00% | `ACORN1` | 0.942 | 1.911 | 2.068 | 1783.9 | — |
| 10.00% | `RACORN1` | 0.966 | 4.292 | 5.182 | 11463.5 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.273 | 3.565 | 5008.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.284 | 3.545 | 5008.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.357 | 4.386 | 7513.0 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.338 | 2.436 | 7513.0 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 3.108 | 3.213 | 5008.8 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 3.137 | 3.215 | 5008.8 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 9.681 | 11.657 | 12508.1 | — |
| 25.00% | `PostFilterHNSW` | 0.976 | 3.522 | 4.136 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.998 | 5.566 | 6.755 | 5305.3 | — |
| 25.00% | `ACORN1` | 0.992 | 4.259 | 4.460 | 3842.2 | — |
| 25.00% | `RACORN1` | 0.998 | 4.809 | 5.926 | 5357.5 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.998 | 4.582 | 5.435 | 5305.3 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 10.971 | 11.729 | 16429.6 | 0.00% / 12.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 7.558 | 8.412 | 20429.6 | 0.00% / 12.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.965 | 8.393 | 7053.1 | 0.00% / 12.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 27.275 | 47.014 | 8920.8 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.998 | 38.286 | 42.886 | 8927.2 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 24.444 | 29.557 | 25011.6 | — |
| 50.00% | `PostFilterHNSW` | 0.984 | 4.385 | 5.225 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.996 | 3.913 | 4.494 | 2667.5 | — |
| 50.00% | `ACORN1` | 0.996 | 5.534 | 6.536 | 6105.4 | — |
| 50.00% | `RACORN1` | 0.996 | 4.181 | 4.497 | 2711.7 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.996 | 4.542 | 12.692 | 3116.0 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 29.310 | 40.455 | 26344.5 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 10.996 | 12.678 | 30344.5 | 2.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.996 | 5.854 | 11.578 | 3232.4 | 2.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 17.659 | 25.372 | 8944.3 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 21.814 | 30.430 | 8974.9 | 0.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.032 | 0.050 | 22.2 | — |
| 0.05% | `PostFilterHNSW` | 0.006 | 0.670 | 1.076 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.956 | 30.713 | 38.181 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.014 | 0.061 | 0.097 | 86.2 | — |
| 0.05% | `RACORN1` | 0.938 | 28.036 | 36.707 | 48376.4 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.046 | 0.071 | 22.2 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.044 | 0.062 | 22.2 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.043 | 0.062 | 22.2 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.043 | 0.052 | 22.2 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.035 | 0.056 | 22.2 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.035 | 0.044 | 22.2 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.052 | 0.070 | 49.8 | — |
| 0.10% | `PostFilterHNSW` | 0.010 | 0.762 | 1.267 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.972 | 16.112 | 21.689 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.026 | 0.077 | 0.109 | 86.9 | — |
| 0.10% | `RACORN1` | 0.958 | 14.425 | 16.531 | 48373.1 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.067 | 0.091 | 49.8 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.065 | 0.079 | 49.8 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.064 | 0.074 | 49.8 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.064 | 0.072 | 49.8 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.056 | 0.062 | 49.8 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.056 | 0.064 | 49.8 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.235 | 0.263 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.074 | 0.729 | 1.110 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.928 | 11.999 | 13.787 | 42530.8 | — |
| 0.50% | `ACORN1` | 0.328 | 0.384 | 0.432 | 170.2 | — |
| 0.50% | `RACORN1` | 0.940 | 11.949 | 14.666 | 42869.8 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.266 | 0.305 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.266 | 0.295 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.260 | 0.301 | 250.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.262 | 0.347 | 250.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.244 | 0.269 | 250.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.247 | 0.437 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.561 | 0.726 | 500.1 | — |
| 1.00% | `PostFilterHNSW` | 0.110 | 0.972 | 1.363 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.908 | 9.098 | 12.429 | 35442.4 | — |
| 1.00% | `ACORN1` | 0.500 | 0.667 | 0.980 | 285.0 | — |
| 1.00% | `RACORN1` | 0.906 | 10.578 | 13.236 | 35298.4 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.595 | 0.813 | 500.1 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.587 | 0.804 | 500.1 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.596 | 0.636 | 500.1 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.593 | 0.637 | 500.1 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.577 | 0.608 | 500.1 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.579 | 0.620 | 500.1 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 2.402 | 2.465 | 2501.8 | — |
| 5.00% | `PostFilterHNSW` | 0.528 | 2.086 | 2.354 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.920 | 6.457 | 8.277 | 19656.3 | — |
| 5.00% | `ACORN1` | 0.828 | 1.966 | 2.104 | 971.2 | — |
| 5.00% | `RACORN1` | 0.918 | 7.088 | 8.815 | 19824.7 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.455 | 2.524 | 2501.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.458 | 2.545 | 2501.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.445 | 2.618 | 2501.8 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.462 | 2.691 | 2501.8 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.617 | 3.918 | 2501.8 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 3.216 | 4.045 | 2501.8 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 4.814 | 6.503 | 5003.4 | — |
| 10.00% | `PostFilterHNSW` | 0.810 | 3.519 | 4.535 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.962 | 7.040 | 10.245 | 12638.2 | — |
| 10.00% | `ACORN1` | 0.934 | 3.085 | 3.283 | 1767.0 | — |
| 10.00% | `RACORN1` | 0.962 | 6.066 | 7.078 | 12743.2 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 4.323 | 4.447 | 5003.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 4.335 | 4.513 | 5003.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 3.546 | 3.817 | 7504.9 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.560 | 3.699 | 7504.9 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 4.314 | 4.640 | 5003.4 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 4.318 | 5.513 | 5003.4 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 10.647 | 27.815 | 12511.7 | — |
| 25.00% | `PostFilterHNSW` | 0.976 | 4.913 | 5.565 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.988 | 6.226 | 9.874 | 5839.5 | — |
| 25.00% | `ACORN1` | 0.994 | 5.427 | 7.125 | 3797.6 | — |
| 25.00% | `RACORN1` | 0.988 | 5.147 | 5.847 | 5895.0 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.988 | 5.057 | 8.522 | 5962.8 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 12.478 | 17.230 | 16675.7 | 2.00% / 46.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 9.034 | 11.678 | 20675.7 | 2.00% / 46.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.998 | 5.980 | 10.843 | 12831.0 | 2.00% / 46.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.998 | 28.771 | 32.062 | 8921.0 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.996 | 40.953 | 46.504 | 8932.4 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 21.025 | 24.582 | 25019.0 | — |
| 50.00% | `PostFilterHNSW` | 0.982 | 5.490 | 5.797 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.992 | 5.736 | 6.191 | 2794.3 | — |
| 50.00% | `ACORN1` | 0.994 | 6.706 | 8.222 | 6207.2 | — |
| 50.00% | `RACORN1` | 0.992 | 5.583 | 6.703 | 2828.3 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.992 | 5.473 | 20.384 | 4583.4 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 21.461 | 24.346 | 26360.0 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 8.531 | 9.829 | 30360.0 | 8.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.992 | 5.482 | 10.458 | 5060.0 | 8.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 17.469 | 19.696 | 8939.6 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 22.670 | 25.772 | 8987.8 | 0.00% / 0.00% |

#### Predicate type: `range`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.026 | 0.034 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.000 | 0.544 | 0.912 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.976 | 15.277 | 21.678 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.014 | 0.054 | 0.077 | 86.2 | — |
| 0.05% | `RACORN1` | 0.958 | 14.525 | 17.891 | 48374.6 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.039 | 0.055 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.038 | 0.043 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.039 | 0.047 | 25.0 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.039 | 0.058 | 25.0 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.031 | 0.044 | 25.0 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.029 | 0.035 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.037 | 0.045 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.468 | 0.668 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.980 | 14.020 | 15.578 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.026 | 0.059 | 0.088 | 87.0 | — |
| 0.10% | `RACORN1` | 0.958 | 14.251 | 16.275 | 48371.1 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.048 | 0.059 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.047 | 0.053 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.047 | 0.063 | 50.0 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.048 | 0.055 | 50.0 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.039 | 0.044 | 50.0 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.039 | 0.050 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.112 | 0.129 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.032 | 0.473 | 0.620 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.952 | 10.223 | 11.762 | 41992.8 | — |
| 0.50% | `ACORN1` | 0.292 | 0.184 | 0.254 | 145.1 | — |
| 0.50% | `RACORN1` | 0.958 | 11.056 | 11.935 | 42276.7 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.134 | 0.164 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.133 | 0.155 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.132 | 0.173 | 250.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.133 | 0.147 | 250.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.119 | 0.136 | 250.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.119 | 0.138 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.228 | 0.264 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.082 | 0.610 | 0.943 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.926 | 8.365 | 10.611 | 34625.0 | — |
| 1.00% | `ACORN1` | 0.446 | 0.329 | 0.369 | 274.6 | — |
| 1.00% | `RACORN1` | 0.902 | 8.925 | 9.753 | 34575.9 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.258 | 0.301 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.257 | 0.312 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.257 | 0.280 | 500.0 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.258 | 0.281 | 500.0 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.241 | 0.272 | 500.0 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.241 | 0.264 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.294 | 1.334 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.494 | 0.852 | 1.165 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.960 | 4.768 | 5.952 | 19012.1 | — |
| 5.00% | `ACORN1` | 0.856 | 0.787 | 0.853 | 974.9 | — |
| 5.00% | `RACORN1` | 0.960 | 4.950 | 5.816 | 19171.0 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.360 | 1.459 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.409 | 1.473 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.391 | 1.918 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.326 | 1.371 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.302 | 1.369 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.304 | 1.356 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.483 | 2.658 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.842 | 1.249 | 1.552 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.972 | 3.802 | 4.573 | 12603.6 | — |
| 10.00% | `ACORN1` | 0.942 | 1.300 | 1.462 | 1793.4 | — |
| 10.00% | `RACORN1` | 0.972 | 3.959 | 4.942 | 12689.2 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.523 | 2.596 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.598 | 2.752 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.783 | 1.958 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.781 | 2.136 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.494 | 2.586 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 2.488 | 2.561 | 5000.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 7.509 | 10.566 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.966 | 1.652 | 2.040 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.994 | 3.864 | 5.048 | 6028.7 | — |
| 25.00% | `ACORN1` | 0.988 | 2.573 | 3.249 | 3878.7 | — |
| 25.00% | `RACORN1` | 0.994 | 2.873 | 3.365 | 6074.6 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.994 | 2.957 | 7.664 | 6698.3 | 10.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 9.898 | 15.203 | 16502.7 | 10.00% / 34.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 7.049 | 8.450 | 20502.7 | 10.00% / 34.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.996 | 3.387 | 7.646 | 12529.4 | 10.00% / 34.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 26.763 | 30.826 | 8916.2 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 37.046 | 42.475 | 8934.3 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 20.896 | 25.688 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.984 | 2.541 | 2.782 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.996 | 3.056 | 3.352 | 2825.8 | — |
| 50.00% | `ACORN1` | 0.994 | 4.475 | 5.169 | 6304.3 | — |
| 50.00% | `RACORN1` | 0.996 | 3.026 | 3.413 | 2864.5 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.996 | 3.365 | 23.532 | 4617.0 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 22.758 | 28.175 | 26346.1 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 7.403 | 10.602 | 30346.1 | 8.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.996 | 3.219 | 8.677 | 5082.3 | 8.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 15.774 | 17.733 | 8939.9 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 20.190 | 26.505 | 8985.2 | 0.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.040 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.104 | 0.549 | 0.952 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.988 | 22.651 | 32.289 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.034 | 0.058 | 0.076 | 86.5 | — |
| 0.05% | `RACORN1` | 0.974 | 16.490 | 18.932 | 48361.2 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.043 | 0.064 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.039 | 0.054 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.041 | 0.046 | 25.0 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.041 | 0.046 | 25.0 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.033 | 0.045 | 25.0 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.031 | 0.035 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.038 | 0.044 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.112 | 0.563 | 0.935 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.986 | 22.282 | 30.359 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.054 | 0.064 | 0.087 | 87.3 | — |
| 0.10% | `RACORN1` | 0.974 | 16.288 | 23.491 | 48369.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.051 | 0.060 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.049 | 0.054 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.048 | 0.058 | 50.0 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.050 | 0.069 | 50.0 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.041 | 0.052 | 50.0 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.041 | 0.048 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.124 | 0.227 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.170 | 0.542 | 0.844 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.952 | 11.146 | 12.242 | 41955.1 | — |
| 0.50% | `ACORN1` | 0.372 | 0.248 | 0.293 | 167.4 | — |
| 0.50% | `RACORN1` | 0.932 | 12.704 | 13.643 | 42243.4 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.143 | 0.164 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.142 | 0.162 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.139 | 0.159 | 250.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.142 | 0.176 | 250.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.128 | 0.145 | 250.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.127 | 0.140 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.271 | 0.301 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.214 | 0.576 | 0.793 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.902 | 9.274 | 10.937 | 34280.3 | — |
| 1.00% | `ACORN1` | 0.506 | 0.362 | 0.416 | 279.6 | — |
| 1.00% | `RACORN1` | 0.890 | 10.193 | 11.732 | 34114.9 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.293 | 0.325 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.291 | 0.318 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.291 | 0.322 | 500.0 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.291 | 0.330 | 500.0 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.272 | 0.304 | 500.0 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.273 | 0.299 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.350 | 1.407 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.642 | 0.795 | 0.899 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.958 | 5.037 | 6.237 | 18592.5 | — |
| 5.00% | `ACORN1` | 0.854 | 0.847 | 0.939 | 984.8 | — |
| 5.00% | `RACORN1` | 0.958 | 5.210 | 6.499 | 18789.3 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.372 | 1.408 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.380 | 1.419 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.379 | 1.413 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.385 | 1.423 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.362 | 1.398 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.363 | 1.389 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.567 | 2.638 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.894 | 1.110 | 1.285 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.978 | 3.352 | 4.543 | 11790.7 | — |
| 10.00% | `ACORN1` | 0.944 | 1.346 | 1.477 | 1777.0 | — |
| 10.00% | `RACORN1` | 0.978 | 3.526 | 4.697 | 11871.1 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.603 | 2.731 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.591 | 2.873 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.775 | 1.960 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.782 | 1.930 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.569 | 2.682 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 2.559 | 2.617 | 5000.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 7.994 | 9.385 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.978 | 1.458 | 1.553 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.992 | 2.488 | 3.172 | 5399.8 | — |
| 25.00% | `ACORN1` | 0.992 | 2.311 | 2.615 | 3783.4 | — |
| 25.00% | `RACORN1` | 0.992 | 3.001 | 3.959 | 5447.9 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.992 | 2.825 | 8.522 | 5667.9 | 4.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 9.763 | 12.330 | 16283.2 | 4.00% / 22.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 7.267 | 9.672 | 20283.2 | 4.00% / 22.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.994 | 3.509 | 8.781 | 9179.0 | 4.00% / 22.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 27.280 | 30.966 | 8927.9 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 38.326 | 59.265 | 8944.4 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 18.662 | 29.265 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.976 | 2.595 | 2.754 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.994 | 2.972 | 3.475 | 2631.2 | — |
| 50.00% | `ACORN1` | 0.994 | 4.034 | 4.709 | 5876.4 | — |
| 50.00% | `RACORN1` | 0.994 | 2.686 | 3.308 | 2662.4 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.994 | 2.809 | 16.499 | 3983.8 | 6.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 19.243 | 22.112 | 26267.6 | 6.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.315 | 7.192 | 30267.6 | 6.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.994 | 3.141 | 7.845 | 4331.5 | 6.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.996 | 15.398 | 18.840 | 8944.1 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.998 | 18.984 | 22.726 | 8968.1 | 0.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.042 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.006 | 0.540 | 0.925 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.990 | 15.193 | 22.592 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.010 | 0.055 | 0.073 | 86.2 | — |
| 0.05% | `RACORN1` | 0.988 | 15.261 | 17.664 | 48370.2 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.041 | 0.057 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.037 | 0.044 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.039 | 0.043 | 25.0 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.040 | 0.049 | 25.0 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.032 | 0.039 | 25.0 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.031 | 0.038 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.038 | 0.050 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.010 | 0.536 | 0.857 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.996 | 21.748 | 31.363 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.028 | 0.063 | 0.082 | 87.6 | — |
| 0.10% | `RACORN1` | 0.994 | 17.737 | 23.638 | 48365.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.049 | 0.073 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.048 | 0.055 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.048 | 0.063 | 50.0 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.048 | 0.062 | 50.0 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.039 | 0.057 | 50.0 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.039 | 0.044 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.116 | 0.153 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.050 | 0.599 | 0.934 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.936 | 11.916 | 18.064 | 42315.2 | — |
| 0.50% | `ACORN1` | 0.442 | 0.265 | 0.326 | 194.6 | — |
| 0.50% | `RACORN1` | 0.932 | 13.387 | 20.073 | 42717.9 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.136 | 0.167 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.134 | 0.156 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.134 | 0.164 | 250.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.137 | 0.156 | 250.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.122 | 0.142 | 250.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.121 | 0.141 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.256 | 0.296 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.088 | 0.610 | 0.991 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.900 | 9.423 | 12.365 | 35183.8 | — |
| 1.00% | `ACORN1` | 0.506 | 0.355 | 0.390 | 307.8 | — |
| 1.00% | `RACORN1` | 0.890 | 9.746 | 13.294 | 35133.1 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.287 | 0.315 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.284 | 0.314 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.282 | 0.317 | 500.0 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.287 | 0.313 | 500.0 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.267 | 0.310 | 500.0 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.266 | 0.293 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.305 | 1.356 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.336 | 0.876 | 1.152 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.840 | 6.221 | 8.684 | 20060.0 | — |
| 5.00% | `ACORN1` | 0.708 | 0.836 | 0.958 | 1058.5 | — |
| 5.00% | `RACORN1` | 0.842 | 5.694 | 8.317 | 20234.7 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.344 | 1.413 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.342 | 1.383 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.343 | 1.379 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.344 | 1.377 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.323 | 1.360 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.318 | 1.397 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.513 | 2.607 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.520 | 1.135 | 1.353 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.860 | 3.979 | 5.586 | 13227.6 | — |
| 10.00% | `ACORN1` | 0.788 | 1.338 | 1.471 | 1888.2 | — |
| 10.00% | `RACORN1` | 0.860 | 4.300 | 6.138 | 13318.8 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.557 | 2.600 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.552 | 2.594 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.994 | 1.758 | 1.856 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.994 | 1.759 | 1.876 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.523 | 2.592 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 2.529 | 2.563 | 5000.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 7.838 | 9.890 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.822 | 1.544 | 2.478 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.944 | 3.314 | 4.504 | 6687.4 | — |
| 25.00% | `ACORN1` | 0.942 | 2.425 | 2.951 | 3933.9 | — |
| 25.00% | `RACORN1` | 0.944 | 3.597 | 5.879 | 6747.1 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.946 | 3.351 | 8.328 | 7373.6 | 12.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 9.571 | 10.871 | 16248.3 | 12.00% / 50.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.672 | 7.025 | 20248.3 | 12.00% / 50.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.998 | 6.807 | 7.687 | 15038.1 | 12.00% / 50.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.988 | 26.445 | 30.375 | 8922.2 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.988 | 37.632 | 44.035 | 8941.7 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 19.512 | 23.346 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.964 | 2.462 | 2.724 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.988 | 3.044 | 4.274 | 3473.1 | — |
| 50.00% | `ACORN1` | 0.986 | 4.329 | 5.462 | 6027.5 | — |
| 50.00% | `RACORN1` | 0.988 | 3.099 | 4.155 | 3509.3 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.988 | 3.478 | 21.488 | 5526.7 | 10.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.998 | 20.889 | 25.145 | 26574.6 | 10.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.996 | 7.406 | 9.507 | 30574.6 | 10.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.988 | 3.295 | 9.058 | 6218.7 | 10.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.998 | 15.175 | 17.629 | 8942.6 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.998 | 20.007 | 23.800 | 8993.2 | 0.00% / 0.00% |

#### Predicate type: `compound`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.038 | 0.061 | 20.0 | — |
| 0.05% | `PostFilterHNSW` | 0.002 | 0.559 | 0.999 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.972 | 15.436 | 18.745 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.010 | 0.070 | 0.085 | 86.2 | — |
| 0.05% | `RACORN1` | 0.960 | 15.333 | 17.191 | 48369.2 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.054 | 0.070 | 20.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.051 | 0.057 | 20.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.051 | 0.063 | 20.0 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.052 | 0.058 | 20.0 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.043 | 0.051 | 20.0 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.042 | 0.066 | 20.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.049 | 0.061 | 44.0 | — |
| 0.10% | `PostFilterHNSW` | 0.002 | 0.599 | 1.013 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.988 | 14.753 | 18.705 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.024 | 0.077 | 0.104 | 86.7 | — |
| 0.10% | `RACORN1` | 0.984 | 15.211 | 17.923 | 48372.4 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.067 | 0.080 | 44.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.064 | 0.081 | 44.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.062 | 0.076 | 44.0 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.062 | 0.077 | 44.0 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.052 | 0.067 | 44.0 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.052 | 0.056 | 44.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.145 | 0.179 | 224.8 | — |
| 0.50% | `PostFilterHNSW` | 0.032 | 0.644 | 1.055 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.950 | 12.848 | 14.944 | 43361.4 | — |
| 0.50% | `ACORN1` | 0.316 | 0.254 | 0.319 | 151.8 | — |
| 0.50% | `RACORN1` | 0.952 | 12.758 | 14.838 | 43723.4 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.175 | 0.207 | 224.8 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.168 | 0.206 | 224.8 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.162 | 0.201 | 224.8 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.161 | 0.182 | 224.8 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.146 | 0.198 | 224.8 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.147 | 0.182 | 224.8 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.338 | 0.380 | 470.3 | — |
| 1.00% | `PostFilterHNSW` | 0.094 | 0.737 | 1.160 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.916 | 9.429 | 12.126 | 35527.5 | — |
| 1.00% | `ACORN1` | 0.470 | 0.446 | 0.543 | 268.8 | — |
| 1.00% | `RACORN1` | 0.906 | 10.492 | 13.292 | 35395.5 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.375 | 0.422 | 470.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.365 | 0.393 | 470.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.361 | 0.411 | 470.3 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.361 | 0.400 | 470.3 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.341 | 0.379 | 470.3 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.339 | 0.371 | 470.3 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.775 | 1.912 | 2351.0 | — |
| 5.00% | `PostFilterHNSW` | 0.430 | 1.492 | 1.778 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.944 | 6.773 | 8.567 | 19857.4 | — |
| 5.00% | `ACORN1` | 0.782 | 1.346 | 1.495 | 913.0 | — |
| 5.00% | `RACORN1` | 0.944 | 7.087 | 8.742 | 20050.5 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.804 | 1.897 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.794 | 1.925 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.797 | 1.991 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.802 | 1.850 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.782 | 1.845 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.786 | 1.942 | 2351.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.355 | 3.462 | 4291.7 | — |
| 10.00% | `PostFilterHNSW` | 0.760 | 2.377 | 2.555 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.980 | 6.114 | 7.247 | 13875.9 | — |
| 10.00% | `ACORN1` | 0.936 | 2.371 | 2.485 | 1573.7 | — |
| 10.00% | `RACORN1` | 0.980 | 6.338 | 7.527 | 13973.6 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.398 | 3.487 | 4291.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.392 | 4.505 | 4291.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.685 | 2.780 | 6437.3 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.704 | 2.773 | 6437.3 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 3.362 | 3.467 | 4291.7 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 3.362 | 3.501 | 4291.7 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 6.042 | 6.525 | 7615.8 | — |
| 25.00% | `PostFilterHNSW` | 0.946 | 3.948 | 4.152 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.986 | 6.803 | 7.749 | 9201.3 | — |
| 25.00% | `ACORN1` | 0.972 | 4.156 | 4.324 | 2587.0 | — |
| 25.00% | `RACORN1` | 0.988 | 6.801 | 7.852 | 9264.2 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 6.308 | 6.875 | 7615.8 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 6.614 | 9.765 | 7615.8 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 4.917 | 5.834 | 11423.4 | 0.00% / 0.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 4.742 | 5.573 | 11423.4 | 0.00% / 0.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 5.984 | 6.125 | 7615.8 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 5.910 | 6.879 | 7615.8 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 11.317 | 20.523 | 17190.3 | — |
| 50.00% | `PostFilterHNSW` | 0.964 | 5.105 | 5.939 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.992 | 6.342 | 9.095 | 4292.4 | — |
| 50.00% | `ACORN1` | 0.992 | 7.141 | 7.787 | 4981.8 | — |
| 50.00% | `RACORN1` | 0.992 | 6.115 | 6.555 | 4332.8 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.992 | 6.626 | 12.689 | 4801.9 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 14.645 | 19.488 | 19922.4 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 8.738 | 9.636 | 23922.4 | 4.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.992 | 6.819 | 10.525 | 5097.8 | 4.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.998 | 23.010 | 40.504 | 8930.4 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.998 | 29.315 | 32.710 | 8947.7 | 0.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.053 | 0.063 | 26.1 | — |
| 0.05% | `PostFilterHNSW` | 0.002 | 0.572 | 0.979 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.974 | 15.634 | 20.223 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.018 | 0.084 | 0.104 | 86.4 | — |
| 0.05% | `RACORN1` | 0.952 | 14.715 | 17.221 | 48373.5 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.069 | 0.087 | 26.1 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.064 | 0.072 | 26.1 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.064 | 0.074 | 26.1 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.064 | 0.075 | 26.1 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.054 | 0.068 | 26.1 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.053 | 0.061 | 26.1 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.071 | 0.132 | 51.4 | — |
| 0.10% | `PostFilterHNSW` | 0.002 | 0.552 | 0.816 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.968 | 22.530 | 37.089 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.030 | 0.119 | 0.162 | 87.1 | — |
| 0.10% | `RACORN1` | 0.960 | 32.562 | 34.551 | 48359.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.094 | 0.122 | 51.4 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.088 | 0.187 | 51.4 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.086 | 0.153 | 51.4 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.086 | 0.109 | 51.4 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.076 | 0.092 | 51.4 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.074 | 0.094 | 51.4 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.279 | 0.400 | 231.4 | — |
| 0.50% | `PostFilterHNSW` | 0.042 | 0.807 | 1.105 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.922 | 16.465 | 25.243 | 42988.7 | — |
| 0.50% | `ACORN1` | 0.300 | 0.404 | 0.522 | 150.7 | — |
| 0.50% | `RACORN1` | 0.924 | 21.038 | 31.814 | 43226.8 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.365 | 0.486 | 231.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.313 | 0.442 | 231.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.301 | 0.400 | 231.4 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.303 | 0.463 | 231.4 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.293 | 0.441 | 231.4 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.283 | 0.460 | 231.4 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.582 | 0.663 | 464.5 | — |
| 1.00% | `PostFilterHNSW` | 0.076 | 1.032 | 1.438 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.892 | 15.208 | 19.989 | 35520.2 | — |
| 1.00% | `ACORN1` | 0.410 | 0.710 | 0.790 | 257.9 | — |
| 1.00% | `RACORN1` | 0.886 | 13.915 | 16.962 | 35634.5 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.617 | 0.725 | 464.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.596 | 0.650 | 464.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.596 | 0.637 | 464.5 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.594 | 0.649 | 464.5 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.564 | 0.608 | 464.5 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.567 | 0.619 | 464.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 2.742 | 3.118 | 2692.1 | — |
| 5.00% | `PostFilterHNSW` | 0.472 | 2.360 | 3.630 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.930 | 7.263 | 8.498 | 18585.4 | — |
| 5.00% | `ACORN1` | 0.800 | 2.384 | 3.481 | 1037.3 | — |
| 5.00% | `RACORN1` | 0.932 | 7.509 | 8.856 | 18766.1 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.938 | 3.911 | 2692.1 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.763 | 3.258 | 2692.1 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.823 | 3.757 | 2692.1 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.011 | 3.844 | 2692.1 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.807 | 4.133 | 2692.1 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 2.723 | 3.066 | 2692.1 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 5.340 | 6.078 | 6900.7 | — |
| 10.00% | `PostFilterHNSW` | 0.944 | 3.316 | 3.584 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.980 | 5.771 | 6.508 | 9860.7 | — |
| 10.00% | `ACORN1` | 0.974 | 3.586 | 3.836 | 2358.9 | — |
| 10.00% | `RACORN1` | 0.980 | 6.379 | 8.674 | 9920.1 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 5.674 | 6.724 | 6900.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.770 | 7.704 | 6900.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 4.495 | 5.342 | 10349.5 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 4.557 | 5.027 | 10349.5 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 5.529 | 6.405 | 6900.7 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 6.097 | 7.667 | 6900.7 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 25.496 | 32.366 | 28702.4 | — |
| 25.00% | `PostFilterHNSW` | 0.990 | 7.096 | 10.245 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.998 | 7.530 | 9.436 | 2405.5 | — |
| 25.00% | `ACORN1` | 0.998 | 9.523 | 11.855 | 6352.9 | — |
| 25.00% | `RACORN1` | 0.998 | 7.340 | 7.899 | 2421.7 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.998 | 7.428 | 16.036 | 2920.3 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 34.325 | 50.476 | 29734.4 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 12.356 | 16.151 | 33734.4 | 2.00% / 0.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.998 | 7.972 | 10.754 | 3030.3 | 2.00% / 0.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 17.793 | 19.328 | 8957.4 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 21.634 | 24.140 | 8999.3 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 62.189 | 91.357 | 48076.7 | — |
| 50.00% | `PostFilterHNSW` | 0.994 | 9.392 | 9.854 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.994 | 9.526 | 14.036 | 1745.5 | — |
| 50.00% | `ACORN1` | 0.994 | 10.311 | 14.886 | 2639.7 | — |
| 50.00% | `RACORN1` | 0.994 | 9.668 | 11.976 | 1752.7 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.994 | 9.986 | 11.655 | 1745.5 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 60.244 | 75.165 | 48202.6 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 14.993 | 18.637 | 52202.6 | 0.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.994 | 9.688 | 10.723 | 1745.5 | 0.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 18.163 | 19.855 | 8998.3 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 20.023 | 22.131 | 9034.3 | 0.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.040 | 0.056 | 24.5 | — |
| 0.05% | `PostFilterHNSW` | 0.008 | 0.548 | 0.952 | 1745.5 | — |
| 0.05% | `BitsetHNSW` | 0.988 | 14.737 | 19.718 | 48821.3 | — |
| 0.05% | `ACORN1` | 0.022 | 0.070 | 0.086 | 86.3 | — |
| 0.05% | `RACORN1` | 0.982 | 15.834 | 22.942 | 48369.1 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.054 | 0.069 | 24.5 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.052 | 0.065 | 24.5 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.052 | 0.057 | 24.5 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.053 | 0.065 | 24.5 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.044 | 0.054 | 24.5 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.043 | 0.052 | 24.5 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.053 | 0.084 | 49.1 | — |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.578 | 0.953 | 1745.5 | — |
| 0.10% | `BitsetHNSW` | 0.992 | 19.273 | 28.866 | 48821.3 | — |
| 0.10% | `ACORN1` | 0.024 | 0.080 | 0.102 | 87.5 | — |
| 0.10% | `RACORN1` | 0.990 | 15.718 | 19.196 | 48370.0 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.069 | 0.098 | 49.1 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.067 | 0.083 | 49.1 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.066 | 0.091 | 49.1 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.067 | 0.084 | 49.1 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.055 | 0.070 | 49.1 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.057 | 0.069 | 49.1 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.192 | 0.263 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.050 | 0.692 | 1.115 | 1745.5 | — |
| 0.50% | `BitsetHNSW` | 0.930 | 14.965 | 20.116 | 42449.3 | — |
| 0.50% | `ACORN1` | 0.458 | 0.326 | 0.398 | 194.4 | — |
| 0.50% | `RACORN1` | 0.938 | 13.509 | 16.446 | 42773.1 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.207 | 0.280 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.205 | 0.346 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.206 | 0.348 | 250.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.228 | 0.409 | 250.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.214 | 0.381 | 250.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.208 | 0.325 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.322 | 0.403 | 421.3 | — |
| 1.00% | `PostFilterHNSW` | 0.078 | 0.755 | 1.081 | 1745.5 | — |
| 1.00% | `BitsetHNSW` | 0.900 | 10.669 | 17.407 | 36971.7 | — |
| 1.00% | `ACORN1` | 0.518 | 0.451 | 0.536 | 270.7 | — |
| 1.00% | `RACORN1` | 0.882 | 9.859 | 12.999 | 37198.6 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.357 | 0.508 | 421.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.343 | 0.483 | 421.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.339 | 0.376 | 421.3 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.350 | 0.472 | 421.3 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.320 | 0.352 | 421.3 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.322 | 0.483 | 421.3 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.851 | 2.604 | 2314.5 | — |
| 5.00% | `PostFilterHNSW` | 0.306 | 1.593 | 1.836 | 1745.5 | — |
| 5.00% | `BitsetHNSW` | 0.826 | 8.174 | 10.857 | 21009.1 | — |
| 5.00% | `ACORN1` | 0.702 | 1.525 | 1.725 | 1002.1 | — |
| 5.00% | `RACORN1` | 0.824 | 8.456 | 11.938 | 21188.6 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.894 | 2.015 | 2314.5 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.882 | 1.980 | 2314.5 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.898 | 1.997 | 2314.5 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.912 | 2.008 | 2314.5 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.886 | 1.963 | 2314.5 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.882 | 1.959 | 2314.5 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.678 | 4.117 | 4502.5 | — |
| 10.00% | `PostFilterHNSW` | 0.498 | 3.225 | 3.549 | 1745.5 | — |
| 10.00% | `BitsetHNSW` | 0.858 | 7.263 | 10.346 | 14178.5 | — |
| 10.00% | `ACORN1` | 0.796 | 2.659 | 2.820 | 1729.2 | — |
| 10.00% | `RACORN1` | 0.858 | 7.084 | 9.384 | 14298.5 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.723 | 3.949 | 4502.5 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.734 | 3.876 | 4502.5 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.996 | 2.999 | 3.327 | 6722.9 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.996 | 3.024 | 3.536 | 6722.9 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 3.841 | 4.463 | 4502.5 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 3.727 | 3.836 | 4502.5 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 6.100 | 7.128 | 7866.5 | — |
| 25.00% | `PostFilterHNSW` | 0.692 | 4.437 | 5.797 | 1745.5 | — |
| 25.00% | `BitsetHNSW` | 0.920 | 9.711 | 12.016 | 9728.0 | — |
| 25.00% | `ACORN1` | 0.894 | 5.052 | 5.912 | 2740.7 | — |
| 25.00% | `RACORN1` | 0.920 | 7.940 | 9.734 | 9794.9 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 6.706 | 8.153 | 7820.5 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 6.814 | 9.154 | 7944.7 | 0.00% / 2.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 5.101 | 7.534 | 11861.8 | 0.00% / 2.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.998 | 4.811 | 6.392 | 11860.8 | 0.00% / 2.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 5.986 | 22.554 | 7853.8 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 5.915 | 29.500 | 7854.3 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 12.618 | 29.085 | 18856.4 | — |
| 50.00% | `PostFilterHNSW` | 0.946 | 5.487 | 6.117 | 1745.5 | — |
| 50.00% | `BitsetHNSW` | 0.986 | 6.158 | 7.659 | 4566.2 | — |
| 50.00% | `ACORN1` | 0.992 | 6.460 | 8.222 | 5303.8 | — |
| 50.00% | `RACORN1` | 0.986 | 6.752 | 8.705 | 4605.7 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.990 | 6.960 | 13.361 | 5690.5 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 13.468 | 19.735 | 21530.1 | 8.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 8.683 | 10.407 | 25530.1 | 8.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.990 | 6.352 | 10.408 | 6291.9 | 8.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.998 | 20.751 | 23.476 | 8930.8 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 26.871 | 32.024 | 8963.9 | 0.00% / 0.00% |

### CostBounded cutover rates

| Predicate | Regime | Selectivity | Method | Exact floor | Wald-SPRT cutover | Budget cutover | Graph completed |
|---|---|---:|---|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 6.00% | 0.00% | 94.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 6.00% | 20.00% | 74.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 6.00% | 20.00% | 74.00% |
| `equality` | `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 6.00% | 20.00% | 74.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `uncorrelated` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 12.00% | 88.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 12.00% | 88.00% |
| `equality` | `positive` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 0.00% | 12.00% | 88.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `positive` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 46.00% | 52.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 46.00% | 52.00% |
| `equality` | `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 2.00% | 46.00% | 52.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 8.00% | 0.00% | 92.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 8.00% | 0.00% | 92.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 8.00% | 0.00% | 92.00% |
| `equality` | `adversarial` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 8.00% | 0.00% | 92.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 10.00% | 0.00% | 90.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 10.00% | 34.00% | 56.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 10.00% | 34.00% | 56.00% |
| `range` | `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 10.00% | 34.00% | 56.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 8.00% | 0.00% | 92.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 8.00% | 0.00% | 92.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 8.00% | 0.00% | 92.00% |
| `range` | `uncorrelated` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 8.00% | 0.00% | 92.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 22.00% | 74.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 22.00% | 74.00% |
| `range` | `positive` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 4.00% | 22.00% | 74.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 6.00% | 0.00% | 94.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 6.00% | 0.00% | 94.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 6.00% | 0.00% | 94.00% |
| `range` | `positive` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 6.00% | 0.00% | 94.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 12.00% | 0.00% | 88.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 12.00% | 50.00% | 38.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 12.00% | 50.00% | 38.00% |
| `range` | `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 12.00% | 50.00% | 38.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 10.00% | 0.00% | 90.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 10.00% | 0.00% | 90.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 10.00% | 0.00% | 90.00% |
| `range` | `adversarial` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 10.00% | 0.00% | 90.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `uncorrelated` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `positive` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 98.00% | 0.00% | 0.00% | 2.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 98.00% | 0.00% | 2.00% | 0.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 98.00% | 0.00% | 2.00% | 0.00% |
| `compound` | `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 98.00% | 0.00% | 2.00% | 0.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 8.00% | 0.00% | 92.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 8.00% | 0.00% | 92.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 8.00% | 0.00% | 92.00% |
| `compound` | `adversarial` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 8.00% | 0.00% | 92.00% |

### Key takeaways

- Dataset `clustered`: unfiltered base HNSW Recall@10 = 0.9940 with M=16, efConstruction=200, efSearch=100.
- Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.
- QuantCutover sidecar RAM is 1.130× plain HNSW graph and 1.040× graph+FP32 vectors (sidecar kind `binary`).
- AtlasAdaptiveHNSW+QuantCutover RAM is 1.157× plain HNSW graph and 1.048× graph+FP32 vectors (atlas 908008 bytes).
- BitmapPrunedIVF-RaBitQ: 85486496 bytes total (2.514× plain HNSW graph, 0.772× graph+FP32 vectors). IVF stores no HNSW edges; FP32 vectors stay resident for exact rerank.
- BitmapPrunedIVF-RaBitQ: grid-mean Recall@10=1.000; mean non-empty clusters probed nprobe_eff=35.20.
- SOAR-BitmapIVF-RaBitQ: 88815168 bytes total (2.612× plain HNSW graph, 0.802× graph+FP32 vectors). IVF stores no HNSW edges; FP32 vectors stay resident for exact rerank.
- SOAR-BitmapIVF-RaBitQ: grid-mean Recall@10=1.000; mean non-empty clusters probed nprobe_eff=26.76.
- CostBoundedAdaptiveHNSW: grid-mean Recall@10=0.998; 17/72 cells ≤ ExactSIMD p50, 64/72 cells ≤ BitsetHNSW p50; 1/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 3/6 cells.
- CostBoundedAdaptiveHNSW+Teleport: grid-mean Recall@10=1.000; 4/72 cells ≤ ExactSIMD p50, 56/72 cells ≤ BitsetHNSW p50; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 5/6 cells.
- CostBoundedAdaptiveHNSW+Teleport+QuantCutover: grid-mean Recall@10=1.000; 28/72 cells ≤ ExactSIMD p50, 56/72 cells ≤ BitsetHNSW p50; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 0/6 cells.
- AtlasAdaptiveHNSW+QuantCutover: grid-mean Recall@10=0.999; 27/72 cells ≤ ExactSIMD p50, 61/72 cells ≤ BitsetHNSW p50; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 0/6 cells.

## Dataset `hard_intrinsic`

Measured on **N=50000**, **D=384**, **Q=50** `hard_intrinsic` unit-normalized vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build time **88.37s**. Unfiltered Recall@10 = **0.9680**. v2 work-budget `alpha=1.0`. v3 hardware calibration `r_hw=0.460`, `alpha_lat=0.500` (11.2 ms). v4 atlas `K=514`, IVF `K=896`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM ratio vs graph | RAM ratio vs graph+FP32 | nprobe_eff |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 4.646 | 6.582 | 5984.5 | — | 1.000 | 0.307 | — |
| `PostFilterHNSW` | 0.413 | 1.647 | 2.077 | 1939.0 | — | 1.000 | 0.307 | — |
| `BitsetHNSW` | 0.938 | 9.596 | 12.390 | 26992.7 | — | 1.000 | 0.307 | — |
| `ACORN1` | 0.547 | 1.729 | 2.027 | 1686.7 | — | 1.000 | 0.307 | — |
| `RACORN1` | 0.936 | 9.698 | 12.412 | 26944.5 | — | 1.000 | 0.307 | — |
| `CostBoundedAdaptiveHNSW` | 0.992 | 1.890 | 3.275 | 2377.8 | 0.64% / 0.08% | 1.059 | 1.018 | — |
| `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.011 | 6.397 | 6589.6 | 0.61% / 4.64% | 1.059 | 1.018 | — |
| `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.758 | 3.366 | 7908.0 | 0.61% / 4.64% | 1.130 | 1.040 | — |
| `AtlasAdaptiveHNSW+QuantCutover` | 0.995 | 2.073 | 3.026 | 3486.6 | 0.64% / 4.61% | 1.157 | 1.048 | — |
| `BitmapPrunedIVF-RaBitQ` | 0.998 | 5.515 | 7.133 | 3261.0 | — / 0.00% | 2.514 | 0.771 | 34.65 |
| `SOAR-BitmapIVF-RaBitQ` | 0.998 | 6.907 | 9.018 | 3266.3 | — / 0.00% | 2.612 | 0.802 | 25.52 |

### Cell-by-cell win/loss vs ExactSIMD and BitsetHNSW

| Method | Cells | ≤ ExactSIMD p50 | > ExactSIMD p50 | ≤ BitsetHNSW p50 | > BitsetHNSW p50 | Recall < 0.98 |
|---|---:|---:|---:|---:|---:|---:|
| `CostBoundedAdaptiveHNSW` | 72 | 18 | 54 | 60 | 12 | 15 |
| `CostBoundedAdaptiveHNSW+Teleport` | 72 | 5 | 67 | 54 | 18 | 0 |
| `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 72 | 27 | 45 | 56 | 16 | 0 |
| `AtlasAdaptiveHNSW+QuantCutover` | 72 | 28 | 44 | 56 | 16 | 10 |
| `BitmapPrunedIVF-RaBitQ` | 72 | 23 | 49 | 54 | 18 | 0 |
| `SOAR-BitmapIVF-RaBitQ` | 72 | 19 | 53 | 53 | 19 | 1 |

### RAM overhead

| Structure | Bytes | Ratio vs plain HNSW graph | Ratio vs graph+FP32 vectors |
|---|---:|---:|---:|
| Plain HNSW graph | 34000000 | 1.000 | 0.307 |
| FP32 vectors | 76800000 | 2.259 | 0.693 |
| CostBoundedAdaptiveHNSW (predicate index) | 36015360 | 1.059 | 1.018 |
| CostBoundedAdaptiveHNSW+Teleport | 36015360 | 1.059 | 1.018 |
| QuantCutover sidecar (`binary`) | 2400000 | 0.071 | 0.022 |
| CostBoundedAdaptiveHNSW+Teleport+QuantCutover | 38415360 | 1.130 | 1.040 |
| Anchor Atlas (`K=514`) | 908008 | 0.027 | 0.008 |
| AtlasAdaptiveHNSW+QuantCutover | 39323368 | 1.157 | 1.048 |
| BitmapPrunedIVF-RaBitQ (no HNSW edges; includes FP32) | 85481728 | 2.514 | 0.771 |
| SOAR-BitmapIVF-RaBitQ (no HNSW edges; includes FP32) | 88810400 | 2.612 | 0.802 |

### Selectivity × correlation × predicate type

#### Predicate type: `equality`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.025 | 0.032 | 29.7 | — |
| 0.05% | `PostFilterHNSW` | 0.004 | 0.504 | 0.717 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.992 | 13.895 | 15.153 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.012 | 0.054 | 0.068 | 84.4 | — |
| 0.05% | `RACORN1` | 0.964 | 14.188 | 14.539 | 48115.7 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.040 | 0.070 | 29.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.038 | 0.045 | 29.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.037 | 0.050 | 29.7 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.037 | 0.046 | 29.7 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.028 | 0.038 | 29.7 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.029 | 0.040 | 29.7 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.034 | 0.053 | 55.6 | — |
| 0.10% | `PostFilterHNSW` | 0.010 | 0.452 | 0.571 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.978 | 13.972 | 16.742 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.030 | 0.060 | 0.081 | 85.3 | — |
| 0.10% | `RACORN1` | 0.968 | 14.109 | 14.540 | 48108.5 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.051 | 0.069 | 55.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.047 | 0.061 | 55.6 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.045 | 0.056 | 55.6 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.045 | 0.058 | 55.6 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.037 | 0.042 | 55.6 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.037 | 0.050 | 55.6 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.126 | 0.146 | 255.0 | — |
| 0.50% | `PostFilterHNSW` | 0.050 | 0.516 | 0.706 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.914 | 10.154 | 11.066 | 41658.9 | — |
| 0.50% | `ACORN1` | 0.300 | 0.246 | 0.292 | 159.0 | — |
| 0.50% | `RACORN1` | 0.934 | 11.357 | 12.328 | 41947.0 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.161 | 0.190 | 255.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.148 | 0.180 | 255.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.143 | 0.157 | 255.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.144 | 0.161 | 255.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.128 | 0.140 | 255.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.128 | 0.154 | 255.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.279 | 0.311 | 505.5 | — |
| 1.00% | `PostFilterHNSW` | 0.084 | 0.599 | 0.850 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.862 | 8.297 | 9.795 | 34549.8 | — |
| 1.00% | `ACORN1` | 0.388 | 0.352 | 0.402 | 269.4 | — |
| 1.00% | `RACORN1` | 0.852 | 8.784 | 10.448 | 34443.6 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.324 | 0.367 | 505.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.307 | 0.329 | 505.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.301 | 0.336 | 505.5 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.298 | 0.322 | 505.5 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.279 | 0.307 | 505.5 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.277 | 0.303 | 505.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.554 | 1.649 | 2504.8 | — |
| 5.00% | `PostFilterHNSW` | 0.434 | 1.001 | 1.197 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.886 | 4.995 | 5.588 | 19458.7 | — |
| 5.00% | `ACORN1` | 0.688 | 1.036 | 1.202 | 981.9 | — |
| 5.00% | `RACORN1` | 0.886 | 5.129 | 5.815 | 19618.7 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.571 | 1.654 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.621 | 2.331 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.249 | 2.458 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.653 | 2.338 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.544 | 1.595 | 2504.8 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.546 | 1.605 | 2504.8 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.124 | 3.337 | 5004.8 | — |
| 10.00% | `PostFilterHNSW` | 0.800 | 1.560 | 1.769 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.942 | 3.924 | 4.352 | 12875.3 | — |
| 10.00% | `ACORN1` | 0.902 | 1.851 | 1.978 | 1799.0 | — |
| 10.00% | `RACORN1` | 0.942 | 3.998 | 4.520 | 12956.4 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.263 | 4.914 | 5004.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.279 | 3.367 | 5004.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.348 | 2.513 | 7507.0 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.341 | 2.466 | 7507.0 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 3.147 | 3.263 | 5004.8 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 3.150 | 3.255 | 5004.8 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 9.118 | 10.106 | 12504.6 | — |
| 25.00% | `PostFilterHNSW` | 0.908 | 2.375 | 2.607 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.962 | 3.394 | 3.873 | 6459.6 | — |
| 25.00% | `ACORN1` | 0.948 | 3.362 | 3.900 | 4001.2 | — |
| 25.00% | `RACORN1` | 0.962 | 3.494 | 4.145 | 6503.4 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.962 | 3.497 | 3.860 | 6459.6 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 11.318 | 13.276 | 17106.3 | 0.00% / 62.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 7.654 | 8.323 | 21106.3 | 0.00% / 62.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.992 | 6.932 | 7.579 | 15388.3 | 0.00% / 62.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.988 | 25.628 | 28.356 | 8922.6 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.986 | 34.193 | 38.606 | 8925.6 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 16.428 | 24.521 | 25004.5 | — |
| 50.00% | `PostFilterHNSW` | 0.944 | 3.235 | 3.640 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.976 | 3.786 | 4.338 | 3350.9 | — |
| 50.00% | `ACORN1` | 0.986 | 5.142 | 6.041 | 6840.3 | — |
| 50.00% | `RACORN1` | 0.976 | 4.133 | 4.566 | 3361.2 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.976 | 3.934 | 10.610 | 3778.9 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 17.198 | 19.507 | 26685.5 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.526 | 7.203 | 30685.5 | 2.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.976 | 4.039 | 6.916 | 3907.2 | 2.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.982 | 16.072 | 25.716 | 8935.1 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.990 | 21.144 | 30.779 | 8979.6 | 0.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.042 | 0.160 | 20.7 | — |
| 0.05% | `PostFilterHNSW` | 0.000 | 0.700 | 1.337 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.984 | 14.925 | 20.722 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.026 | 0.052 | 0.072 | 84.4 | — |
| 0.05% | `RACORN1` | 0.950 | 14.923 | 16.672 | 48095.2 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.036 | 0.055 | 20.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.036 | 0.048 | 20.7 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.033 | 0.041 | 20.7 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.035 | 0.054 | 20.7 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.028 | 0.047 | 20.7 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.026 | 0.057 | 20.7 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.033 | 0.041 | 49.4 | — |
| 0.10% | `PostFilterHNSW` | 0.014 | 0.567 | 0.904 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.970 | 15.100 | 17.552 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.030 | 0.058 | 0.079 | 85.3 | — |
| 0.10% | `RACORN1` | 0.972 | 15.525 | 18.302 | 48093.2 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.047 | 0.065 | 49.4 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.044 | 0.058 | 49.4 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.044 | 0.054 | 49.4 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.044 | 0.052 | 49.4 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.036 | 0.049 | 49.4 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.036 | 0.042 | 49.4 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.130 | 0.191 | 257.9 | — |
| 0.50% | `PostFilterHNSW` | 0.060 | 0.561 | 0.802 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.912 | 12.041 | 14.762 | 40741.1 | — |
| 0.50% | `ACORN1` | 0.294 | 0.275 | 0.366 | 156.7 | — |
| 0.50% | `RACORN1` | 0.910 | 14.833 | 17.772 | 41136.6 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.165 | 0.198 | 257.9 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.154 | 0.181 | 257.9 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.153 | 0.200 | 257.9 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.156 | 0.204 | 257.9 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.140 | 0.173 | 257.9 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.137 | 0.161 | 257.9 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.273 | 0.321 | 508.5 | — |
| 1.00% | `PostFilterHNSW` | 0.122 | 0.673 | 0.976 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.866 | 9.470 | 10.608 | 32840.7 | — |
| 1.00% | `ACORN1` | 0.422 | 0.390 | 0.457 | 269.7 | — |
| 1.00% | `RACORN1` | 0.864 | 10.471 | 15.196 | 32778.4 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.294 | 0.333 | 508.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.282 | 0.327 | 508.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.290 | 4.363 | 508.5 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.283 | 0.327 | 508.5 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.261 | 0.285 | 508.5 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.258 | 0.280 | 508.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.365 | 1.488 | 2509.2 | — |
| 5.00% | `PostFilterHNSW` | 0.524 | 1.000 | 1.243 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.880 | 4.524 | 5.415 | 18198.0 | — |
| 5.00% | `ACORN1` | 0.770 | 0.936 | 2.334 | 975.9 | — |
| 5.00% | `RACORN1` | 0.880 | 4.400 | 5.032 | 18352.5 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.392 | 1.450 | 2509.2 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.384 | 1.518 | 2509.2 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.370 | 1.461 | 2509.2 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.380 | 1.418 | 2509.2 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.353 | 1.392 | 2509.2 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.349 | 1.397 | 2509.2 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.785 | 3.131 | 5010.4 | — |
| 10.00% | `PostFilterHNSW` | 0.820 | 1.564 | 1.779 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.930 | 3.583 | 4.514 | 11907.2 | — |
| 10.00% | `ACORN1` | 0.900 | 1.689 | 1.864 | 1802.3 | — |
| 10.00% | `RACORN1` | 0.930 | 3.674 | 4.634 | 12003.7 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.824 | 2.902 | 5010.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.815 | 2.857 | 5010.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.100 | 2.246 | 7515.4 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.105 | 2.223 | 7515.4 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.801 | 2.872 | 5010.4 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 2.809 | 4.049 | 5010.4 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 8.982 | 16.231 | 12509.5 | — |
| 25.00% | `PostFilterHNSW` | 0.918 | 3.003 | 3.906 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.948 | 4.279 | 5.350 | 5843.0 | — |
| 25.00% | `ACORN1` | 0.946 | 3.378 | 4.681 | 3962.8 | — |
| 25.00% | `RACORN1` | 0.948 | 4.015 | 4.696 | 5894.7 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.948 | 4.149 | 7.812 | 5955.6 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 10.948 | 17.693 | 16700.3 | 2.00% / 28.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 12.188 | 16.617 | 20700.3 | 2.00% / 28.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.974 | 5.810 | 13.873 | 10232.4 | 2.00% / 28.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.990 | 27.963 | 36.511 | 8924.1 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.984 | 35.970 | 39.844 | 8928.8 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 19.083 | 29.158 | 25011.5 | — |
| 50.00% | `PostFilterHNSW` | 0.948 | 3.802 | 4.763 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.972 | 4.637 | 6.202 | 3154.1 | — |
| 50.00% | `ACORN1` | 0.978 | 7.110 | 8.528 | 6745.5 | — |
| 50.00% | `RACORN1` | 0.972 | 5.188 | 8.021 | 3189.1 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.972 | 3.877 | 16.733 | 4033.1 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 21.642 | 42.331 | 26550.3 | 4.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 9.309 | 12.091 | 30550.3 | 4.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.972 | 5.089 | 10.479 | 4275.9 | 4.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.992 | 17.584 | 21.069 | 8940.1 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.992 | 21.218 | 25.117 | 8984.2 | 0.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.026 | 0.074 | 22.0 | — |
| 0.05% | `PostFilterHNSW` | 0.004 | 0.582 | 0.965 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.980 | 15.333 | 19.939 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.016 | 0.058 | 0.078 | 84.3 | — |
| 0.05% | `RACORN1` | 0.970 | 14.571 | 15.124 | 48103.4 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.041 | 0.058 | 22.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.038 | 0.049 | 22.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.037 | 0.048 | 22.0 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.039 | 0.050 | 22.0 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.030 | 0.049 | 22.0 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.029 | 0.041 | 22.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.052 | 0.068 | 49.7 | — |
| 0.10% | `PostFilterHNSW` | 0.002 | 0.587 | 0.963 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.974 | 14.781 | 24.998 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.012 | 0.126 | 0.235 | 84.5 | — |
| 0.10% | `RACORN1` | 0.970 | 14.784 | 19.956 | 48109.0 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.066 | 0.085 | 49.7 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.064 | 0.092 | 49.7 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.063 | 0.070 | 49.7 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.064 | 0.071 | 49.7 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.056 | 0.071 | 49.7 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.056 | 0.069 | 49.7 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.252 | 1.312 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.066 | 0.842 | 1.188 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.922 | 24.586 | 28.511 | 42086.6 | — |
| 0.50% | `ACORN1` | 0.374 | 0.402 | 0.715 | 172.3 | — |
| 0.50% | `RACORN1` | 0.922 | 16.525 | 31.006 | 42308.9 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.275 | 0.455 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.276 | 0.568 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.272 | 0.488 | 250.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.275 | 0.529 | 250.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.261 | 0.520 | 250.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.257 | 0.296 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.570 | 0.755 | 500.5 | — |
| 1.00% | `PostFilterHNSW` | 0.112 | 1.105 | 1.413 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.898 | 9.162 | 16.854 | 34787.5 | — |
| 1.00% | `ACORN1` | 0.484 | 0.641 | 0.680 | 285.3 | — |
| 1.00% | `RACORN1` | 0.878 | 9.699 | 12.196 | 34801.1 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.608 | 0.657 | 500.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.608 | 0.882 | 500.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.606 | 0.649 | 500.5 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.607 | 0.652 | 500.5 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.589 | 0.629 | 500.5 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.588 | 0.761 | 500.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 2.318 | 2.432 | 2502.1 | — |
| 5.00% | `PostFilterHNSW` | 0.496 | 1.938 | 2.245 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.892 | 5.991 | 7.823 | 19792.0 | — |
| 5.00% | `ACORN1` | 0.720 | 1.870 | 2.004 | 1009.1 | — |
| 5.00% | `RACORN1` | 0.894 | 6.582 | 7.862 | 19919.8 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.349 | 2.429 | 2502.1 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.343 | 2.406 | 2502.1 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.360 | 2.561 | 2502.1 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.358 | 3.398 | 2502.1 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.329 | 2.427 | 2502.1 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 2.326 | 2.387 | 2502.1 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 4.179 | 4.313 | 5004.4 | — |
| 10.00% | `PostFilterHNSW` | 0.788 | 2.966 | 3.318 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.934 | 5.445 | 6.312 | 12893.6 | — |
| 10.00% | `ACORN1` | 0.892 | 2.970 | 3.139 | 1818.8 | — |
| 10.00% | `RACORN1` | 0.934 | 5.657 | 6.330 | 13003.2 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 4.217 | 4.323 | 5004.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 4.246 | 4.728 | 5004.4 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 3.929 | 4.965 | 7506.4 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.396 | 5.049 | 7506.4 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 4.171 | 4.286 | 5004.4 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 6.042 | 8.479 | 5004.4 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 10.583 | 17.796 | 12510.1 | — |
| 25.00% | `PostFilterHNSW` | 0.946 | 3.492 | 4.902 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.974 | 4.659 | 5.539 | 6370.0 | — |
| 25.00% | `ACORN1` | 0.980 | 4.093 | 4.748 | 3983.7 | — |
| 25.00% | `RACORN1` | 0.974 | 5.006 | 6.888 | 6425.2 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.976 | 4.920 | 7.967 | 6482.5 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 11.505 | 13.175 | 16948.7 | 2.00% / 66.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 9.521 | 14.003 | 20948.7 | 2.00% / 66.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.994 | 9.529 | 13.711 | 16195.9 | 2.00% / 66.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.996 | 29.491 | 34.191 | 8924.1 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.996 | 39.481 | 57.132 | 8925.4 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 19.032 | 25.265 | 25016.3 | — |
| 50.00% | `PostFilterHNSW` | 0.946 | 4.360 | 7.113 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.972 | 4.424 | 4.779 | 3314.6 | — |
| 50.00% | `ACORN1` | 0.976 | 5.292 | 5.573 | 6747.4 | — |
| 50.00% | `RACORN1` | 0.972 | 4.709 | 5.749 | 3348.5 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.972 | 5.588 | 6.081 | 3314.6 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 23.074 | 24.935 | 26739.5 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 9.140 | 9.967 | 30739.5 | 0.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.972 | 5.522 | 6.180 | 3314.6 | 0.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.990 | 17.195 | 18.824 | 8935.1 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.988 | 21.525 | 26.492 | 8958.8 | 0.00% / 0.00% |

#### Predicate type: `range`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.034 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.004 | 0.561 | 0.918 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.984 | 15.508 | 21.380 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.016 | 0.054 | 0.078 | 84.4 | — |
| 0.05% | `RACORN1` | 0.986 | 15.433 | 17.171 | 48114.7 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.040 | 0.051 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.039 | 0.052 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.040 | 0.044 | 25.0 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.039 | 0.050 | 25.0 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.031 | 0.037 | 25.0 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.031 | 0.036 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.036 | 0.045 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.541 | 0.835 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.994 | 14.398 | 17.263 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.026 | 0.058 | 0.089 | 85.1 | — |
| 0.10% | `RACORN1` | 0.996 | 14.912 | 17.044 | 48108.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.048 | 0.068 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.048 | 0.063 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.047 | 0.060 | 50.0 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.048 | 0.066 | 50.0 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.039 | 0.049 | 50.0 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.039 | 0.049 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.114 | 0.133 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.056 | 0.605 | 0.865 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.940 | 10.827 | 13.192 | 41699.1 | — |
| 0.50% | `ACORN1` | 0.314 | 0.212 | 0.245 | 154.3 | — |
| 0.50% | `RACORN1` | 0.930 | 11.873 | 12.826 | 42054.1 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.138 | 0.164 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.134 | 0.152 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.134 | 0.162 | 250.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.136 | 0.171 | 250.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.123 | 0.148 | 250.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.123 | 0.141 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.230 | 0.257 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.090 | 0.653 | 0.969 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.886 | 8.296 | 11.614 | 34131.3 | — |
| 1.00% | `ACORN1` | 0.422 | 0.334 | 0.377 | 269.0 | — |
| 1.00% | `RACORN1` | 0.866 | 8.964 | 11.023 | 34237.6 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.261 | 0.309 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.260 | 0.286 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.260 | 0.285 | 500.0 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.261 | 0.286 | 500.0 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.243 | 0.270 | 500.0 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.243 | 0.281 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.199 | 1.287 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.508 | 0.906 | 1.181 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.892 | 5.125 | 6.214 | 19287.4 | — |
| 5.00% | `ACORN1` | 0.742 | 0.828 | 1.171 | 973.5 | — |
| 5.00% | `RACORN1` | 0.892 | 5.267 | 6.764 | 19445.4 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.242 | 1.272 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.238 | 1.273 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.237 | 1.276 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.238 | 1.265 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.220 | 1.282 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.218 | 1.319 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.361 | 2.523 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.792 | 1.138 | 1.421 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.932 | 3.659 | 4.154 | 12892.0 | — |
| 10.00% | `ACORN1` | 0.894 | 1.265 | 1.394 | 1803.4 | — |
| 10.00% | `RACORN1` | 0.932 | 3.713 | 4.274 | 12986.2 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.405 | 2.453 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.403 | 2.444 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 1.673 | 1.771 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.998 | 1.671 | 1.767 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.369 | 2.426 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 2.345 | 2.404 | 5000.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 7.475 | 8.967 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.914 | 1.556 | 2.094 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.960 | 2.606 | 3.099 | 6454.6 | — |
| 25.00% | `ACORN1` | 0.966 | 2.207 | 2.422 | 3989.0 | — |
| 25.00% | `RACORN1` | 0.960 | 2.696 | 3.052 | 6510.5 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.960 | 2.552 | 5.346 | 6581.3 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 8.504 | 8.933 | 17028.2 | 2.00% / 54.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 5.915 | 6.495 | 21028.2 | 2.00% / 54.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.990 | 5.878 | 12.355 | 14517.0 | 2.00% / 54.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.988 | 25.576 | 39.354 | 8916.4 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.992 | 35.843 | 54.245 | 8934.3 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 18.807 | 26.428 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.948 | 2.379 | 2.984 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.970 | 2.736 | 3.085 | 3292.0 | — |
| 50.00% | `ACORN1` | 0.974 | 3.813 | 4.243 | 6851.0 | — |
| 50.00% | `RACORN1` | 0.970 | 2.792 | 3.442 | 3324.0 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.970 | 2.998 | 10.079 | 3736.4 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 21.560 | 24.062 | 26654.3 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.876 | 8.982 | 30654.3 | 2.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.970 | 3.285 | 6.037 | 3856.9 | 2.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.986 | 14.911 | 16.766 | 8939.1 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.990 | 19.410 | 22.712 | 8961.8 | 0.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.029 | 0.037 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.106 | 0.599 | 0.964 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.982 | 20.560 | 23.414 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.036 | 0.060 | 0.085 | 84.6 | — |
| 0.05% | `RACORN1` | 0.968 | 17.372 | 25.730 | 48109.5 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.043 | 0.056 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.040 | 0.062 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.040 | 0.054 | 25.0 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.041 | 0.075 | 25.0 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.032 | 0.038 | 25.0 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.033 | 0.050 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.037 | 0.045 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.114 | 0.609 | 0.976 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.976 | 17.427 | 25.173 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.044 | 0.063 | 0.079 | 85.3 | — |
| 0.10% | `RACORN1` | 0.966 | 16.327 | 17.421 | 48100.2 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.050 | 0.067 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.049 | 0.063 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.049 | 0.061 | 50.0 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.049 | 0.065 | 50.0 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.040 | 0.052 | 50.0 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.041 | 0.047 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.131 | 0.154 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.146 | 0.627 | 0.954 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.930 | 12.386 | 14.657 | 41541.1 | — |
| 0.50% | `ACORN1` | 0.286 | 0.270 | 0.316 | 161.5 | — |
| 0.50% | `RACORN1` | 0.928 | 13.046 | 14.728 | 41898.7 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.149 | 0.190 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.147 | 0.177 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.145 | 0.171 | 250.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.147 | 0.171 | 250.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.132 | 0.164 | 250.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.132 | 0.145 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.291 | 0.363 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.194 | 0.652 | 0.928 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.906 | 10.027 | 11.930 | 34215.4 | — |
| 1.00% | `ACORN1` | 0.430 | 0.367 | 0.411 | 271.2 | — |
| 1.00% | `RACORN1` | 0.888 | 9.711 | 11.790 | 34428.4 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.309 | 0.393 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.417 | 0.463 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.304 | 0.397 | 500.0 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.305 | 0.348 | 500.0 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.288 | 0.324 | 500.0 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.287 | 0.320 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.374 | 1.489 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.560 | 0.862 | 1.001 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.912 | 5.749 | 6.812 | 19103.0 | — |
| 5.00% | `ACORN1` | 0.772 | 0.889 | 0.976 | 989.6 | — |
| 5.00% | `RACORN1` | 0.912 | 5.986 | 7.281 | 19269.1 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.410 | 1.469 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.421 | 1.470 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.415 | 1.473 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.422 | 1.478 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.407 | 1.452 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.391 | 1.444 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.678 | 2.845 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.830 | 1.078 | 1.228 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.942 | 3.904 | 4.772 | 12597.6 | — |
| 10.00% | `ACORN1` | 0.894 | 1.530 | 1.734 | 1813.5 | — |
| 10.00% | `RACORN1` | 0.942 | 4.071 | 5.110 | 12704.2 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.722 | 2.791 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.695 | 2.892 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.811 | 1.911 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.836 | 1.910 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.682 | 2.819 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 2.648 | 3.039 | 5000.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 8.279 | 9.603 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.922 | 1.563 | 1.705 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.972 | 2.565 | 3.195 | 6085.8 | — |
| 25.00% | `ACORN1` | 0.974 | 2.574 | 2.864 | 3953.5 | — |
| 25.00% | `RACORN1` | 0.972 | 2.744 | 3.379 | 6143.4 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.972 | 2.727 | 8.176 | 6331.2 | 4.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 8.985 | 9.541 | 16643.1 | 4.00% / 44.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.497 | 6.886 | 20643.1 | 4.00% / 44.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.992 | 3.336 | 9.778 | 12959.5 | 4.00% / 44.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.994 | 25.230 | 28.906 | 8924.4 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.996 | 34.422 | 39.385 | 8933.6 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 17.583 | 26.436 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.962 | 2.487 | 2.945 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.982 | 3.181 | 3.810 | 3198.3 | — |
| 50.00% | `ACORN1` | 0.984 | 4.117 | 4.735 | 6480.1 | — |
| 50.00% | `RACORN1` | 0.982 | 3.293 | 4.026 | 3219.0 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.982 | 2.729 | 3.101 | 3198.3 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 16.352 | 18.875 | 26627.6 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.886 | 7.937 | 30627.6 | 0.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.982 | 3.387 | 4.133 | 3198.3 | 0.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.994 | 14.886 | 16.958 | 8948.2 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.996 | 19.005 | 22.349 | 8978.9 | 0.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.043 | 25.0 | — |
| 0.05% | `PostFilterHNSW` | 0.008 | 0.590 | 0.979 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.992 | 17.419 | 20.610 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.004 | 0.088 | 0.125 | 84.2 | — |
| 0.05% | `RACORN1` | 0.982 | 16.563 | 21.801 | 48101.5 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.041 | 0.059 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.040 | 0.051 | 25.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.040 | 0.045 | 25.0 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.041 | 0.091 | 25.0 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.032 | 0.038 | 25.0 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.032 | 0.050 | 25.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.038 | 0.052 | 50.0 | — |
| 0.10% | `PostFilterHNSW` | 0.020 | 0.608 | 0.962 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.982 | 17.126 | 22.153 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.014 | 0.059 | 0.081 | 84.8 | — |
| 0.10% | `RACORN1` | 0.980 | 16.557 | 18.310 | 48106.5 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.048 | 0.067 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.048 | 0.062 | 50.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.048 | 0.066 | 50.0 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.048 | 0.066 | 50.0 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.039 | 0.051 | 50.0 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.039 | 0.046 | 50.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.120 | 0.158 | 250.0 | — |
| 0.50% | `PostFilterHNSW` | 0.076 | 0.661 | 0.995 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.918 | 12.331 | 16.155 | 41722.9 | — |
| 0.50% | `ACORN1` | 0.446 | 0.265 | 0.317 | 190.7 | — |
| 0.50% | `RACORN1` | 0.938 | 12.528 | 14.785 | 42062.5 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.138 | 0.169 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.138 | 0.169 | 250.0 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.137 | 0.163 | 250.0 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.139 | 0.160 | 250.0 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.125 | 0.160 | 250.0 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.148 | 0.229 | 250.0 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.258 | 0.302 | 500.0 | — |
| 1.00% | `PostFilterHNSW` | 0.112 | 0.702 | 1.112 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.880 | 9.293 | 13.653 | 34600.4 | — |
| 1.00% | `ACORN1` | 0.584 | 0.379 | 0.464 | 318.1 | — |
| 1.00% | `RACORN1` | 0.896 | 10.334 | 15.547 | 34577.2 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.397 | 0.438 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.389 | 0.434 | 500.0 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.385 | 0.468 | 500.0 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.297 | 0.412 | 500.0 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.276 | 0.453 | 500.0 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.277 | 0.319 | 500.0 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.329 | 1.459 | 2500.0 | — |
| 5.00% | `PostFilterHNSW` | 0.428 | 0.943 | 1.207 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.862 | 5.128 | 6.869 | 19457.5 | — |
| 5.00% | `ACORN1` | 0.712 | 0.866 | 0.994 | 1072.2 | — |
| 5.00% | `RACORN1` | 0.864 | 5.841 | 8.844 | 19613.7 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.370 | 1.802 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.344 | 1.486 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.325 | 1.417 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.330 | 1.371 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.307 | 1.367 | 2500.0 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.302 | 1.346 | 2500.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 2.557 | 2.675 | 5000.0 | — |
| 10.00% | `PostFilterHNSW` | 0.634 | 1.172 | 1.393 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.872 | 3.909 | 5.532 | 13029.2 | — |
| 10.00% | `ACORN1` | 0.826 | 1.333 | 1.591 | 1883.2 | — |
| 10.00% | `RACORN1` | 0.874 | 4.050 | 5.628 | 13130.1 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.607 | 2.636 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.629 | 2.780 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 1.788 | 1.924 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.998 | 1.786 | 1.876 | 7500.0 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.610 | 2.672 | 5000.0 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 2.607 | 2.678 | 5000.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 8.081 | 10.825 | 12500.0 | — |
| 25.00% | `PostFilterHNSW` | 0.864 | 1.625 | 1.889 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.922 | 2.916 | 3.668 | 6638.5 | — |
| 25.00% | `ACORN1` | 0.932 | 2.415 | 4.015 | 3986.1 | — |
| 25.00% | `RACORN1` | 0.922 | 2.952 | 5.620 | 6708.1 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.924 | 2.933 | 6.051 | 6716.9 | 2.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 9.116 | 11.147 | 16765.9 | 2.00% / 66.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 6.470 | 7.645 | 20765.9 | 2.00% / 66.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.996 | 6.299 | 7.312 | 15978.7 | 2.00% / 66.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.982 | 25.675 | 31.734 | 8928.5 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.978 | 34.322 | 40.529 | 8933.2 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 17.749 | 20.998 | 25000.0 | — |
| 50.00% | `PostFilterHNSW` | 0.942 | 2.439 | 2.809 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.970 | 2.892 | 3.689 | 3515.1 | — |
| 50.00% | `ACORN1` | 0.970 | 3.949 | 4.543 | 6372.6 | — |
| 50.00% | `RACORN1` | 0.968 | 2.665 | 3.399 | 3533.6 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.976 | 2.773 | 15.766 | 6050.2 | 12.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.996 | 17.211 | 21.848 | 26565.4 | 12.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.996 | 6.637 | 8.026 | 30565.4 | 12.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.976 | 3.558 | 9.494 | 6834.2 | 12.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.986 | 15.082 | 19.927 | 8934.9 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.986 | 19.636 | 25.998 | 8965.6 | 0.00% / 0.00% |

#### Predicate type: `compound`

##### Regime: `uncorrelated`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.038 | 0.104 | 20.0 | — |
| 0.05% | `PostFilterHNSW` | 0.002 | 0.641 | 1.052 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 1.000 | 18.688 | 25.222 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.020 | 0.071 | 0.125 | 84.4 | — |
| 0.05% | `RACORN1` | 0.998 | 16.613 | 19.707 | 48109.2 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.054 | 0.081 | 20.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.052 | 0.066 | 20.0 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.051 | 0.067 | 20.0 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.052 | 0.074 | 20.0 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.041 | 0.047 | 20.0 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.041 | 0.052 | 20.0 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.052 | 0.080 | 44.0 | — |
| 0.10% | `PostFilterHNSW` | 0.002 | 0.626 | 1.022 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 1.000 | 18.800 | 21.848 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.032 | 0.079 | 0.139 | 85.7 | — |
| 0.10% | `RACORN1` | 0.996 | 17.252 | 23.952 | 48105.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.066 | 0.083 | 44.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.063 | 0.081 | 44.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.062 | 0.074 | 44.0 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.063 | 0.088 | 44.0 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.052 | 0.066 | 44.0 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.052 | 0.071 | 44.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.152 | 0.175 | 224.8 | — |
| 0.50% | `PostFilterHNSW` | 0.050 | 0.734 | 1.087 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.944 | 16.818 | 20.127 | 42931.3 | — |
| 0.50% | `ACORN1` | 0.328 | 0.234 | 0.288 | 148.9 | — |
| 0.50% | `RACORN1` | 0.952 | 13.469 | 15.022 | 43098.4 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.175 | 0.210 | 224.8 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.169 | 0.232 | 224.8 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.167 | 0.220 | 224.8 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.165 | 0.190 | 224.8 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.150 | 0.183 | 224.8 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.149 | 0.173 | 224.8 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.347 | 0.429 | 470.3 | — |
| 1.00% | `PostFilterHNSW` | 0.090 | 0.797 | 1.163 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.898 | 8.808 | 11.194 | 34974.3 | — |
| 1.00% | `ACORN1` | 0.448 | 0.429 | 0.469 | 262.5 | — |
| 1.00% | `RACORN1` | 0.876 | 9.616 | 11.632 | 34873.8 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.381 | 0.417 | 470.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.371 | 0.398 | 470.3 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.367 | 0.399 | 470.3 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.369 | 0.396 | 470.3 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.349 | 0.381 | 470.3 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.349 | 0.389 | 470.3 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.760 | 1.817 | 2351.0 | — |
| 5.00% | `PostFilterHNSW` | 0.476 | 1.471 | 1.765 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.868 | 6.290 | 7.347 | 20020.1 | — |
| 5.00% | `ACORN1` | 0.656 | 1.338 | 1.412 | 916.6 | — |
| 5.00% | `RACORN1` | 0.872 | 6.138 | 7.895 | 20188.7 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.803 | 1.849 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.794 | 1.854 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.810 | 2.281 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.802 | 1.883 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.794 | 1.857 | 2351.0 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.800 | 2.023 | 2351.0 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 3.272 | 3.338 | 4291.7 | — |
| 10.00% | `PostFilterHNSW` | 0.722 | 2.270 | 2.518 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.918 | 5.509 | 6.486 | 14141.2 | — |
| 10.00% | `ACORN1` | 0.858 | 2.311 | 2.435 | 1591.5 | — |
| 10.00% | `RACORN1` | 0.920 | 5.569 | 6.967 | 14208.1 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.359 | 3.467 | 4291.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.341 | 3.448 | 4291.7 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 2.673 | 2.797 | 6437.3 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.998 | 2.658 | 2.799 | 6437.3 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 3.335 | 3.823 | 4291.7 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 3.343 | 3.552 | 4291.7 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 5.840 | 7.375 | 7615.8 | — |
| 25.00% | `PostFilterHNSW` | 0.886 | 3.555 | 3.793 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.942 | 5.602 | 6.446 | 9674.6 | — |
| 25.00% | `ACORN1` | 0.938 | 3.819 | 4.708 | 2626.3 | — |
| 25.00% | `RACORN1` | 0.942 | 5.510 | 6.894 | 9754.7 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 5.905 | 6.734 | 7615.8 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.963 | 6.417 | 7615.8 | 0.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 4.685 | 4.858 | 11423.4 | 0.00% / 0.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 4.722 | 4.836 | 11423.4 | 0.00% / 0.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 5.986 | 6.118 | 7615.8 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 5.964 | 6.104 | 7615.8 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 11.426 | 17.261 | 17190.3 | — |
| 50.00% | `PostFilterHNSW` | 0.926 | 5.396 | 5.851 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.964 | 6.439 | 7.139 | 4779.6 | — |
| 50.00% | `ACORN1` | 0.972 | 6.440 | 6.865 | 5240.4 | — |
| 50.00% | `RACORN1` | 0.964 | 6.346 | 6.837 | 4815.8 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.964 | 6.214 | 9.138 | 5039.8 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 14.687 | 15.757 | 20299.5 | 2.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 10.067 | 12.047 | 24299.5 | 2.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.964 | 7.833 | 10.994 | 5188.1 | 2.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.988 | 22.242 | 26.529 | 8928.0 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.990 | 28.537 | 32.049 | 8942.7 | 0.00% / 0.00% |

##### Regime: `positive`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.053 | 0.075 | 26.2 | — |
| 0.05% | `PostFilterHNSW` | 0.002 | 0.634 | 1.051 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.962 | 18.829 | 28.185 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.012 | 0.086 | 0.152 | 84.4 | — |
| 0.05% | `RACORN1` | 0.946 | 17.015 | 24.970 | 48103.1 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.068 | 0.085 | 26.2 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.066 | 0.077 | 26.2 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.065 | 0.090 | 26.2 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.065 | 0.091 | 26.2 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.056 | 0.077 | 26.2 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.055 | 0.066 | 26.2 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.072 | 0.106 | 53.7 | — |
| 0.10% | `PostFilterHNSW` | 0.008 | 0.643 | 0.992 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.964 | 21.603 | 29.647 | 48553.8 | — |
| 0.10% | `ACORN1` | 0.024 | 0.115 | 0.195 | 85.5 | — |
| 0.10% | `RACORN1` | 0.960 | 23.072 | 31.924 | 48052.2 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.091 | 0.130 | 53.7 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.087 | 0.127 | 53.7 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.087 | 0.164 | 53.7 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.086 | 0.120 | 53.7 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.077 | 0.113 | 53.7 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.078 | 0.113 | 53.7 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.267 | 0.403 | 228.5 | — |
| 0.50% | `PostFilterHNSW` | 0.042 | 0.778 | 1.113 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.934 | 14.078 | 19.334 | 42861.2 | — |
| 0.50% | `ACORN1` | 0.268 | 0.403 | 0.568 | 140.7 | — |
| 0.50% | `RACORN1` | 0.942 | 21.618 | 29.449 | 43186.7 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.304 | 0.483 | 228.5 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.298 | 0.445 | 228.5 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.294 | 0.423 | 228.5 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.293 | 0.469 | 228.5 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.278 | 0.387 | 228.5 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.278 | 0.368 | 228.5 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.572 | 0.693 | 456.5 | — |
| 1.00% | `PostFilterHNSW` | 0.078 | 0.996 | 1.304 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.890 | 9.728 | 13.103 | 35867.8 | — |
| 1.00% | `ACORN1` | 0.412 | 0.671 | 0.735 | 253.5 | — |
| 1.00% | `RACORN1` | 0.896 | 10.216 | 12.051 | 35806.6 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.612 | 0.772 | 456.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.583 | 0.769 | 456.5 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.587 | 0.745 | 456.5 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.574 | 0.629 | 456.5 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.564 | 0.792 | 456.5 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.569 | 0.694 | 456.5 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 2.751 | 3.098 | 2742.2 | — |
| 5.00% | `PostFilterHNSW` | 0.486 | 2.266 | 2.533 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.900 | 6.503 | 7.592 | 18682.5 | — |
| 5.00% | `ACORN1` | 0.784 | 2.196 | 2.446 | 1057.0 | — |
| 5.00% | `RACORN1` | 0.902 | 6.493 | 7.663 | 18838.9 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 2.755 | 3.066 | 2742.2 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 2.767 | 3.282 | 2742.2 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 2.793 | 3.160 | 2742.2 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.754 | 3.092 | 2742.2 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 2.698 | 3.026 | 2742.2 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 2.728 | 3.055 | 2742.2 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 5.580 | 6.279 | 7092.8 | — |
| 10.00% | `PostFilterHNSW` | 0.862 | 3.415 | 3.741 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.946 | 6.872 | 8.180 | 10075.7 | — |
| 10.00% | `ACORN1` | 0.922 | 3.942 | 4.258 | 2449.0 | — |
| 10.00% | `RACORN1` | 0.946 | 6.917 | 7.632 | 10162.3 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 5.842 | 6.450 | 7092.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 5.622 | 6.089 | 7092.8 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 4.433 | 4.737 | 10638.9 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 4.490 | 4.797 | 10638.9 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 5.545 | 6.068 | 7092.8 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 5.689 | 6.121 | 7092.8 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 25.583 | 37.939 | 28837.0 | — |
| 25.00% | `PostFilterHNSW` | 0.948 | 6.270 | 6.655 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.978 | 6.387 | 7.020 | 2815.1 | — |
| 25.00% | `ACORN1` | 0.982 | 7.843 | 8.714 | 7074.1 | — |
| 25.00% | `RACORN1` | 0.978 | 7.182 | 7.755 | 2830.5 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.978 | 6.833 | 24.480 | 3881.1 | 4.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 27.434 | 34.618 | 30018.5 | 4.00% / 0.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 11.537 | 12.146 | 34018.5 | 4.00% / 0.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.978 | 7.370 | 12.490 | 4108.8 | 4.00% / 0.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.990 | 17.912 | 20.661 | 8955.0 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.990 | 21.474 | 23.885 | 8981.8 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 59.918 | 90.145 | 48340.9 | — |
| 50.00% | `PostFilterHNSW` | 0.968 | 8.548 | 9.306 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.968 | 8.549 | 9.161 | 1939.0 | — |
| 50.00% | `ACORN1` | 0.968 | 9.228 | 11.604 | 2831.4 | — |
| 50.00% | `RACORN1` | 0.966 | 9.020 | 12.584 | 1949.2 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.968 | 9.034 | 11.389 | 1939.0 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 59.542 | 79.454 | 48465.1 | 0.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 14.217 | 18.495 | 52465.1 | 0.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.968 | 9.129 | 9.556 | 1939.0 | 0.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.994 | 17.002 | 23.757 | 8983.8 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.996 | 18.865 | 20.408 | 9066.2 | 0.00% / 0.00% |

##### Regime: `adversarial`

| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |
|---:|---|---:|---:|---:|---:|---:|
| 0.05% | `ExactSIMD` | 1.000 | 0.040 | 0.050 | 21.4 | — |
| 0.05% | `PostFilterHNSW` | 0.004 | 0.683 | 1.077 | 1939.0 | — |
| 0.05% | `BitsetHNSW` | 0.990 | 18.168 | 31.117 | 48620.4 | — |
| 0.05% | `ACORN1` | 0.008 | 0.071 | 0.089 | 84.3 | — |
| 0.05% | `RACORN1` | 0.982 | 18.785 | 33.492 | 48097.7 | — |
| 0.05% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.056 | 0.071 | 21.4 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.068 | 0.094 | 21.4 | 0.00% / 0.00% |
| 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.055 | 0.090 | 21.4 | 0.00% / 0.00% |
| 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.054 | 0.080 | 21.4 | 0.00% / 0.00% |
| 0.05% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.043 | 0.051 | 21.4 | 0.00% / 0.00% |
| 0.05% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.043 | 0.051 | 21.4 | 0.00% / 0.00% |
| 0.10% | `ExactSIMD` | 1.000 | 0.065 | 0.104 | 59.0 | — |
| 0.10% | `PostFilterHNSW` | 0.022 | 0.738 | 1.144 | 1939.0 | — |
| 0.10% | `BitsetHNSW` | 0.988 | 20.618 | 34.235 | 48620.4 | — |
| 0.10% | `ACORN1` | 0.026 | 0.085 | 0.151 | 85.3 | — |
| 0.10% | `RACORN1` | 0.984 | 19.541 | 23.796 | 48109.7 | — |
| 0.10% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.076 | 0.103 | 59.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.069 | 0.089 | 59.0 | 0.00% / 0.00% |
| 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.069 | 0.087 | 59.0 | 0.00% / 0.00% |
| 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.069 | 0.085 | 59.0 | 0.00% / 0.00% |
| 0.10% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.065 | 0.094 | 59.0 | 0.00% / 0.00% |
| 0.10% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.056 | 0.075 | 59.0 | 0.00% / 0.00% |
| 0.50% | `ExactSIMD` | 1.000 | 0.172 | 0.278 | 226.4 | — |
| 0.50% | `PostFilterHNSW` | 0.060 | 0.727 | 1.275 | 1939.0 | — |
| 0.50% | `BitsetHNSW` | 0.950 | 12.833 | 15.818 | 42583.6 | — |
| 0.50% | `ACORN1` | 0.450 | 0.319 | 0.496 | 184.7 | — |
| 0.50% | `RACORN1` | 0.954 | 15.463 | 18.544 | 42939.7 | — |
| 0.50% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.196 | 0.340 | 226.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.193 | 0.313 | 226.4 | 0.00% / 0.00% |
| 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.186 | 0.299 | 226.4 | 0.00% / 0.00% |
| 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.184 | 0.220 | 226.4 | 0.00% / 0.00% |
| 0.50% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.167 | 0.276 | 226.4 | 0.00% / 0.00% |
| 0.50% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.168 | 0.202 | 226.4 | 0.00% / 0.00% |
| 1.00% | `ExactSIMD` | 1.000 | 0.365 | 0.530 | 443.4 | — |
| 1.00% | `PostFilterHNSW` | 0.098 | 0.866 | 1.316 | 1939.0 | — |
| 1.00% | `BitsetHNSW` | 0.904 | 10.557 | 15.751 | 36121.0 | — |
| 1.00% | `ACORN1` | 0.574 | 0.475 | 0.560 | 294.7 | — |
| 1.00% | `RACORN1` | 0.898 | 11.673 | 27.224 | 36106.9 | — |
| 1.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 0.390 | 0.543 | 443.4 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 0.383 | 0.503 | 443.4 | 0.00% / 0.00% |
| 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 0.381 | 0.770 | 443.4 | 0.00% / 0.00% |
| 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.387 | 0.540 | 443.4 | 0.00% / 0.00% |
| 1.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 0.362 | 0.394 | 443.4 | 0.00% / 0.00% |
| 1.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 0.359 | 0.563 | 443.4 | 0.00% / 0.00% |
| 5.00% | `ExactSIMD` | 1.000 | 1.919 | 2.076 | 2409.3 | — |
| 5.00% | `PostFilterHNSW` | 0.396 | 1.595 | 1.880 | 1939.0 | — |
| 5.00% | `BitsetHNSW` | 0.848 | 6.635 | 8.794 | 20124.8 | — |
| 5.00% | `ACORN1` | 0.710 | 1.513 | 1.648 | 1046.3 | — |
| 5.00% | `RACORN1` | 0.848 | 7.110 | 10.285 | 20313.6 | — |
| 5.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 1.977 | 2.244 | 2409.3 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 1.959 | 2.090 | 2409.3 | 0.00% / 0.00% |
| 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 1.970 | 2.117 | 2409.3 | 0.00% / 0.00% |
| 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.948 | 2.130 | 2409.3 | 0.00% / 0.00% |
| 5.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 1.919 | 2.587 | 2409.3 | 0.00% / 0.00% |
| 5.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 1.918 | 2.051 | 2409.3 | 0.00% / 0.00% |
| 10.00% | `ExactSIMD` | 1.000 | 4.043 | 4.589 | 5025.0 | — |
| 10.00% | `PostFilterHNSW` | 0.636 | 2.988 | 5.538 | 1939.0 | — |
| 10.00% | `BitsetHNSW` | 0.870 | 5.923 | 7.746 | 13159.5 | — |
| 10.00% | `ACORN1` | 0.810 | 2.666 | 2.865 | 1896.0 | — |
| 10.00% | `RACORN1` | 0.872 | 5.769 | 7.543 | 13248.5 | — |
| 10.00% | `CostBoundedAdaptiveHNSW` | 1.000 | 3.686 | 3.836 | 5025.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 3.662 | 3.837 | 5025.0 | 0.00% / 0.00% |
| 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 3.061 | 3.265 | 7507.1 | 0.00% / 0.00% |
| 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.998 | 3.052 | 3.271 | 7507.1 | 0.00% / 0.00% |
| 10.00% | `BitmapPrunedIVF-RaBitQ` | 1.000 | 3.630 | 3.909 | 5025.0 | 0.00% / 0.00% |
| 10.00% | `SOAR-BitmapIVF-RaBitQ` | 1.000 | 3.648 | 3.836 | 5025.0 | 0.00% / 0.00% |
| 25.00% | `ExactSIMD` | 1.000 | 5.707 | 6.939 | 8057.6 | — |
| 25.00% | `PostFilterHNSW` | 0.810 | 3.259 | 3.470 | 1939.0 | — |
| 25.00% | `BitsetHNSW` | 0.912 | 5.497 | 6.730 | 9379.8 | — |
| 25.00% | `ACORN1` | 0.892 | 3.725 | 3.958 | 2783.7 | — |
| 25.00% | `RACORN1` | 0.912 | 5.922 | 7.257 | 9445.0 | — |
| 25.00% | `CostBoundedAdaptiveHNSW` | 0.996 | 5.879 | 10.453 | 8518.8 | 2.00% / 6.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 7.270 | 11.150 | 8601.0 | 0.00% / 14.00% |
| 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 1.000 | 4.432 | 7.316 | 12533.8 | 0.00% / 14.00% |
| 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.998 | 4.386 | 7.033 | 12538.3 | 2.00% / 12.00% |
| 25.00% | `BitmapPrunedIVF-RaBitQ` | 0.998 | 6.090 | 37.273 | 7998.3 | 0.00% / 0.00% |
| 25.00% | `SOAR-BitmapIVF-RaBitQ` | 0.998 | 6.248 | 52.074 | 8000.4 | 0.00% / 0.00% |
| 50.00% | `ExactSIMD` | 1.000 | 13.325 | 29.981 | 19587.7 | — |
| 50.00% | `PostFilterHNSW` | 0.918 | 5.170 | 5.676 | 1939.0 | — |
| 50.00% | `BitsetHNSW` | 0.948 | 5.853 | 6.961 | 4500.2 | — |
| 50.00% | `ACORN1` | 0.964 | 7.006 | 8.191 | 5603.6 | — |
| 50.00% | `RACORN1` | 0.948 | 6.468 | 7.259 | 4553.7 | — |
| 50.00% | `CostBoundedAdaptiveHNSW` | 0.950 | 6.475 | 13.076 | 5364.0 | 6.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 1.000 | 15.702 | 29.686 | 22237.7 | 6.00% / 0.00% |
| 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.998 | 13.634 | 17.071 | 26237.7 | 6.00% / 0.00% |
| 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.950 | 7.970 | 13.135 | 5796.0 | 6.00% / 0.00% |
| 50.00% | `BitmapPrunedIVF-RaBitQ` | 0.990 | 21.213 | 24.820 | 8939.0 | 0.00% / 0.00% |
| 50.00% | `SOAR-BitmapIVF-RaBitQ` | 0.982 | 26.705 | 30.791 | 8958.9 | 0.00% / 0.00% |

### CostBounded cutover rates

| Predicate | Regime | Selectivity | Method | Exact floor | Wald-SPRT cutover | Budget cutover | Graph completed |
|---|---|---:|---|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 62.00% | 38.00% |
| `equality` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 62.00% | 38.00% |
| `equality` | `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 0.00% | 62.00% | 38.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `uncorrelated` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 28.00% | 70.00% |
| `equality` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 28.00% | 70.00% |
| `equality` | `positive` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 2.00% | 28.00% | 70.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `positive` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 66.00% | 32.00% |
| `equality` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 66.00% | 32.00% |
| `equality` | `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 2.00% | 66.00% | 32.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 0.00% | 100.00% |
| `equality` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `equality` | `adversarial` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 54.00% | 44.00% |
| `range` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 54.00% | 44.00% |
| `range` | `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 2.00% | 54.00% | 44.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `uncorrelated` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 44.00% | 52.00% |
| `range` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 44.00% | 52.00% |
| `range` | `positive` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 4.00% | 44.00% | 52.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 0.00% | 100.00% |
| `range` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `range` | `positive` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 66.00% | 32.00% |
| `range` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 66.00% | 32.00% |
| `range` | `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 2.00% | 66.00% | 32.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 12.00% | 0.00% | 88.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 12.00% | 0.00% | 88.00% |
| `range` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 12.00% | 0.00% | 88.00% |
| `range` | `adversarial` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 12.00% | 0.00% | 88.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `uncorrelated` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `uncorrelated` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 2.00% | 0.00% | 98.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `positive` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `positive` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 4.00% | 0.00% | 96.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `positive` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 0.00% | 0.00% | 100.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.05% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.10% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 0.50% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 100.00% | 0.00% | 0.00% | 0.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW` | 86.00% | 2.00% | 6.00% | 6.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport` | 86.00% | 0.00% | 14.00% | 0.00% |
| `compound` | `adversarial` | 25.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 86.00% | 0.00% | 14.00% | 0.00% |
| `compound` | `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 86.00% | 2.00% | 12.00% | 0.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW` | 0.00% | 6.00% | 0.00% | 94.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport` | 0.00% | 6.00% | 0.00% | 94.00% |
| `compound` | `adversarial` | 50.00% | `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | 0.00% | 6.00% | 0.00% | 94.00% |
| `compound` | `adversarial` | 50.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.00% | 6.00% | 0.00% | 94.00% |

### Key takeaways

- Dataset `hard_intrinsic`: unfiltered base HNSW Recall@10 = 0.9680 with M=16, efConstruction=200, efSearch=100.
- Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.
- QuantCutover sidecar RAM is 1.130× plain HNSW graph and 1.040× graph+FP32 vectors (sidecar kind `binary`).
- AtlasAdaptiveHNSW+QuantCutover RAM is 1.157× plain HNSW graph and 1.048× graph+FP32 vectors (atlas 908008 bytes).
- BitmapPrunedIVF-RaBitQ: 85481728 bytes total (2.514× plain HNSW graph, 0.771× graph+FP32 vectors). IVF stores no HNSW edges; FP32 vectors stay resident for exact rerank.
- BitmapPrunedIVF-RaBitQ: grid-mean Recall@10=0.998; mean non-empty clusters probed nprobe_eff=34.65.
- SOAR-BitmapIVF-RaBitQ: 88810400 bytes total (2.612× plain HNSW graph, 0.802× graph+FP32 vectors). IVF stores no HNSW edges; FP32 vectors stay resident for exact rerank.
- SOAR-BitmapIVF-RaBitQ: grid-mean Recall@10=0.998; mean non-empty clusters probed nprobe_eff=25.52.
- CostBoundedAdaptiveHNSW: grid-mean Recall@10=0.992; 18/72 cells ≤ ExactSIMD p50, 60/72 cells ≤ BitsetHNSW p50; 15/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 3/6 cells.
- CostBoundedAdaptiveHNSW+Teleport: grid-mean Recall@10=1.000; 5/72 cells ≤ ExactSIMD p50, 54/72 cells ≤ BitsetHNSW p50; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 5/6 cells.
- CostBoundedAdaptiveHNSW+Teleport+QuantCutover: grid-mean Recall@10=1.000; 27/72 cells ≤ ExactSIMD p50, 56/72 cells ≤ BitsetHNSW p50; 0/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 0/6 cells.
- AtlasAdaptiveHNSW+QuantCutover: grid-mean Recall@10=0.995; 28/72 cells ≤ ExactSIMD p50, 56/72 cells ≤ BitsetHNSW p50; 10/72 cells below 0.98 recall; adversarial 10%–25% slower than ExactSIMD p50 in 0/6 cells.
