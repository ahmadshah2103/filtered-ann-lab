# Filtered ANN Lab — v10 Benchmark Report

v10 compiled C99 suite: methods `ExactSIMD, UpfrontSQ4FastScan, BudgetQuantHNSW, MaskSwitchedIVF, MaskSwitchedIVF-FixedNprobe, MaskSwitchedIVF-AlwaysFastScan`. Scale N=`50000, 100000, 200000`. Wall time **1768.30s**. C99 flags `-O3 -march=native -shared -fPIC -std=c99`.

CPU `Intel(R) Xeon(R) Processor`. Host SIMD flags: AVX2=**True**, AVX-512=**True**, FMA=**True**, POPCNT=**True**.

ISA runtime: flags `31` (AVX2, AVX512, FMA, POPCNT, FASTSCAN_AVX2); FastScan AVX2 vpshufb path **True**. Yield budget **8000**, density threshold θ=**0.125**, rerank R=**4000**.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

Real embedding dataset `glove-100-angular` from `https://ann-benchmarks.com/glove-100-angular.hdf5` SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`, file **485413888 bytes**, source train **1183514** × **100d**.

## Scaling `hard_intrinsic` N=50000

HNSW build wall/CPU **62.83s / 62.81s**. MaskSwitched-IVF build wall/CPU **1.44s / 1.44s** (K=256).

## Dataset `hard_intrinsic`

Measured on **N=50000**, **D=384**, **Q=50** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build wall **62.83s**, build CPU **62.81s**. Sidecar build wall/CPU **0.15s / 0.15s**. Unfiltered Recall@10 = **0.9920**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.559`, `alpha_lat=0.160`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 1.656 | 2.127 | 1.654 | 2.209 | 1.686 | 5993.9 | 78807136 | 2.318 |
| `UpfrontSQ4FastScan` | 1.000 | 1.000 | 2.638 | 3.108 | 2.636 | 3.190 | 2.663 | 7900.8 | 88413280 | 2.600 |
| `BudgetQuantHNSW` | 1.000 | 0.996 | 1.810 | 2.121 | 1.808 | 2.139 | 1.810 | 7676.5 | 115207136 | 3.388 |
| `MaskSwitchedIVF` | 1.000 | 1.000 | 2.368 | 3.041 | 2.366 | 3.096 | 2.423 | 7900.8 | 100581416 | 2.958 |
| `MaskSwitchedIVF-FixedNprobe` | 0.764 | 0.256 | 1.458 | 1.834 | 1.456 | 1.966 | 1.479 | 1757.5 | 100581416 | 2.958 |
| `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.000 | 2.282 | 2.908 | 2.279 | 2.897 | 2.324 | 7900.8 | 100581416 | 2.958 |

Plain HNSW graph **34000000 bytes**, FP32 vectors **76800000 bytes**, 1-bit sidecar **2400000 bytes**, predicate index **2007136 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.025 | 0.088 | 0.025 | 0.087 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.026 | 0.110 | 0.025 | 0.107 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.028 | 0.102 | 0.027 | 0.100 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.027 | 0.124 | 0.027 | 0.124 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.027 | 0.087 | 0.026 | 3.963 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.039 | 0.131 | 0.038 | 0.130 | 29.7 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.045 | 0.059 | 0.045 | 0.059 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.028 | 0.060 | 0.028 | 0.060 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.270 | 0.029 | 0.269 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.030 | 0.169 | 0.030 | 0.168 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.984 | 0.030 | 0.116 | 0.029 | 0.115 | 54.5 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.045 | 0.221 | 0.044 | 0.220 | 56.9 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.072 | 0.091 | 0.071 | 0.091 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.136 | 0.211 | 0.135 | 0.210 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.070 | 0.095 | 0.070 | 0.094 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.296 | 0.427 | 0.295 | 0.425 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.290 | 0.118 | 0.204 | 0.117 | 0.203 | 77.5 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.389 | 0.746 | 0.387 | 0.744 | 510.0 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.219 | 0.387 | 0.217 | 0.383 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.391 | 0.499 | 0.389 | 0.497 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.160 | 0.312 | 0.158 | 0.309 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.479 | 0.573 | 0.477 | 0.571 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.370 | 0.179 | 0.246 | 0.178 | 0.245 | 153.8 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.534 | 0.910 | 0.532 | 0.906 | 1011.0 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.878 | 1.431 | 0.875 | 1.427 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.951 | 2.291 | 1.948 | 2.287 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.168 | 1.463 | 1.165 | 1.459 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 2.074 | 2.989 | 2.071 | 2.705 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.720 | 0.821 | 0.936 | 0.819 | 0.934 | 757.1 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.707 | 2.624 | 1.705 | 2.621 | 5009.6 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.697 | 1.849 | 1.693 | 1.845 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.672 | 2.754 | 2.668 | 2.750 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.815 | 2.041 | 1.810 | 2.023 | 7507.0 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 3.625 | 3.989 | 3.622 | 3.985 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.888 | 1.543 | 1.786 | 1.541 | 1.680 | 1509.6 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.756 | 3.516 | 2.754 | 3.513 | 9004.8 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 2.859 | 3.400 | 2.857 | 3.396 | 12504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 4.909 | 5.240 | 4.904 | 5.237 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.266 | 3.529 | 3.263 | 3.527 | 18027.1 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 3.911 | 4.656 | 3.908 | 4.653 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.950 | 4.135 | 6.506 | 4.131 | 6.501 | 3771.2 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 8.855 | 9.870 | 8.829 | 9.864 | 16504.6 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 10.591 | 12.379 | 10.587 | 12.372 | 25004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 12.455 | 14.722 | 12.450 | 14.718 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.998 | 7.909 | 9.003 | 7.905 | 8.987 | 30993.0 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 9.032 | 11.689 | 9.027 | 11.677 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.964 | 7.182 | 8.745 | 7.171 | 8.740 | 7536.8 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 5.838 | 6.480 | 5.835 | 6.477 | 29004.5 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.059 | 0.024 | 6.180 | 20.7 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.023 | 0.099 | 0.022 | 6.209 | 20.7 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.026 | 0.076 | 0.025 | 1.638 | 20.7 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.026 | 0.118 | 0.026 | 4.602 | 20.7 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.026 | 0.085 | 0.026 | 6.206 | 20.7 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.026 | 0.085 | 0.026 | 0.079 | 20.7 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.027 | 0.037 | 0.027 | 0.403 | 49.4 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.035 | 0.027 | 0.034 | 49.4 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.042 | 0.029 | 0.041 | 49.4 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.031 | 0.097 | 0.030 | 0.097 | 49.4 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.030 | 0.092 | 0.030 | 0.091 | 49.4 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.030 | 0.081 | 0.029 | 0.080 | 49.4 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.067 | 0.081 | 0.067 | 0.080 | 257.9 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.128 | 0.141 | 0.128 | 0.140 | 515.8 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.068 | 0.086 | 0.067 | 0.085 | 257.9 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.276 | 0.350 | 0.275 | 0.349 | 515.8 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.320 | 0.114 | 0.170 | 0.113 | 0.170 | 79.0 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.386 | 0.523 | 0.384 | 0.522 | 515.8 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.124 | 0.168 | 0.123 | 0.166 | 508.5 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.231 | 0.322 | 0.229 | 0.315 | 1017.0 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.124 | 0.194 | 0.123 | 0.193 | 508.5 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.445 | 0.566 | 0.444 | 0.564 | 1017.0 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.434 | 0.166 | 0.234 | 0.166 | 0.234 | 157.4 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.493 | 0.844 | 0.492 | 0.843 | 1017.0 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.680 | 0.813 | 0.678 | 0.810 | 2509.2 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.102 | 1.208 | 1.099 | 1.204 | 5018.5 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.693 | 0.727 | 0.690 | 0.724 | 2509.2 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 1.556 | 2.242 | 1.549 | 2.238 | 5018.5 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.746 | 0.688 | 1.076 | 0.686 | 1.072 | 775.9 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.467 | 2.404 | 1.464 | 2.400 | 5018.5 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.487 | 2.045 | 1.484 | 2.041 | 5010.4 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.461 | 3.169 | 2.445 | 3.164 | 9010.4 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.633 | 2.456 | 1.630 | 2.452 | 7515.4 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 3.213 | 4.100 | 3.209 | 4.096 | 9010.4 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.866 | 1.457 | 2.056 | 1.454 | 2.053 | 1537.4 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.586 | 3.873 | 2.574 | 3.870 | 9010.4 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 2.893 | 3.421 | 2.888 | 3.417 | 12509.5 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 4.746 | 5.131 | 4.742 | 5.128 | 16509.5 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.540 | 4.223 | 3.537 | 4.220 | 18008.9 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 3.910 | 5.386 | 3.907 | 5.377 | 16509.5 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.934 | 2.409 | 3.479 | 2.406 | 3.476 | 3842.9 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.893 | 4.827 | 3.891 | 4.823 | 16509.5 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 4.159 | 5.776 | 4.156 | 5.773 | 25011.5 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 7.708 | 9.357 | 7.705 | 9.353 | 29011.5 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.996 | 4.788 | 5.907 | 4.785 | 5.904 | 30874.5 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 5.142 | 6.687 | 5.138 | 6.678 | 29011.5 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.962 | 3.197 | 4.474 | 3.194 | 4.472 | 7619.9 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 5.186 | 6.194 | 5.184 | 6.190 | 29011.5 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.110 | 0.028 | 0.110 | 22.0 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.026 | 0.077 | 0.025 | 0.077 | 22.0 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.033 | 0.117 | 0.033 | 0.116 | 22.0 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.030 | 0.116 | 0.029 | 0.115 | 22.0 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.037 | 0.099 | 0.037 | 0.098 | 22.0 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.038 | 0.149 | 0.037 | 0.147 | 22.0 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.046 | 0.083 | 0.045 | 0.082 | 49.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.046 | 0.057 | 0.045 | 0.056 | 49.7 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.050 | 0.064 | 0.050 | 0.063 | 49.7 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.050 | 0.111 | 0.049 | 0.110 | 49.7 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.051 | 0.107 | 0.050 | 0.106 | 49.7 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.050 | 0.149 | 0.049 | 0.148 | 49.7 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.189 | 0.390 | 0.188 | 0.388 | 250.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.242 | 0.474 | 0.241 | 0.473 | 500.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.190 | 0.267 | 0.190 | 0.266 | 250.0 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.331 | 0.782 | 0.330 | 0.780 | 500.0 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.256 | 0.235 | 0.307 | 0.234 | 0.306 | 61.0 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.451 | 0.627 | 0.450 | 0.625 | 500.0 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.405 | 0.511 | 0.404 | 0.510 | 500.5 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.504 | 0.757 | 0.503 | 0.755 | 1001.0 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.416 | 0.475 | 0.415 | 0.473 | 500.5 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.743 | 0.931 | 0.741 | 0.929 | 1001.0 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.344 | 0.589 | 0.800 | 0.587 | 0.798 | 131.9 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.169 | 1.395 | 1.166 | 1.391 | 1001.0 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.483 | 2.950 | 2.479 | 2.634 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 2.257 | 2.950 | 2.253 | 2.947 | 5004.2 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.611 | 2.074 | 1.608 | 2.072 | 2502.1 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 2.339 | 2.836 | 2.337 | 2.833 | 5004.2 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.718 | 1.626 | 1.901 | 1.623 | 1.899 | 713.4 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.359 | 3.115 | 2.357 | 3.111 | 5004.2 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.641 | 3.739 | 2.639 | 3.727 | 5004.4 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 3.513 | 4.901 | 3.510 | 4.897 | 9004.4 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.801 | 3.921 | 2.798 | 3.918 | 7506.4 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 3.949 | 5.580 | 3.943 | 5.577 | 9004.4 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.872 | 2.524 | 2.633 | 2.521 | 2.631 | 1416.9 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.562 | 4.345 | 3.558 | 4.330 | 9004.4 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 3.616 | 3.741 | 3.612 | 3.736 | 12510.1 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 5.510 | 6.006 | 5.506 | 6.002 | 16510.1 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.274 | 4.441 | 4.271 | 4.438 | 18034.5 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 4.581 | 5.645 | 4.579 | 5.642 | 16510.1 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.952 | 3.118 | 3.314 | 3.115 | 3.311 | 3619.2 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 4.622 | 5.390 | 4.619 | 5.387 | 16510.1 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 5.000 | 6.235 | 4.996 | 6.230 | 25016.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 8.481 | 8.994 | 8.478 | 8.991 | 29016.3 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 5.517 | 5.873 | 5.514 | 5.869 | 30971.7 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 5.557 | 6.977 | 5.555 | 6.974 | 29016.3 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.972 | 3.843 | 3.995 | 3.840 | 3.993 | 7517.7 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 5.760 | 6.501 | 5.758 | 6.498 | 29016.3 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.029 | 0.088 | 0.028 | 0.085 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.079 | 0.027 | 0.078 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.079 | 0.029 | 0.078 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.030 | 0.113 | 0.029 | 0.113 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.030 | 0.096 | 0.029 | 0.091 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.030 | 0.077 | 0.030 | 0.076 | 25.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.031 | 0.039 | 0.030 | 0.037 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.030 | 0.039 | 0.030 | 0.039 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.033 | 0.050 | 0.033 | 0.049 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.032 | 0.131 | 0.032 | 0.130 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.033 | 0.077 | 0.032 | 0.077 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.033 | 0.081 | 0.032 | 0.081 | 50.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.058 | 0.085 | 0.057 | 0.083 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.109 | 0.127 | 0.108 | 0.126 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.060 | 0.075 | 0.060 | 0.074 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.199 | 0.294 | 0.198 | 0.293 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.296 | 0.103 | 0.172 | 0.103 | 0.172 | 78.2 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.305 | 0.501 | 0.304 | 0.500 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.103 | 0.134 | 0.102 | 0.131 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.200 | 0.220 | 0.199 | 0.219 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.112 | 0.132 | 0.111 | 0.131 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.345 | 0.495 | 0.343 | 0.493 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.368 | 0.155 | 0.217 | 0.154 | 0.216 | 149.2 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.467 | 0.790 | 0.466 | 0.788 | 1000.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.531 | 0.617 | 0.528 | 0.612 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.942 | 1.042 | 0.939 | 1.039 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.547 | 0.578 | 0.545 | 0.575 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 1.300 | 1.914 | 1.297 | 1.911 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.722 | 0.532 | 0.626 | 0.530 | 0.624 | 781.1 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.278 | 1.997 | 1.275 | 1.994 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 0.979 | 1.277 | 0.976 | 1.272 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.850 | 1.989 | 1.847 | 1.986 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.996 | 1.131 | 1.348 | 1.128 | 1.345 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 2.369 | 3.337 | 2.366 | 3.329 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.892 | 0.926 | 1.025 | 0.923 | 1.022 | 1519.2 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.959 | 2.844 | 1.956 | 2.841 | 9000.0 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 1.875 | 2.231 | 1.872 | 2.226 | 12500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.789 | 4.065 | 3.783 | 4.062 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 2.519 | 2.794 | 2.516 | 2.791 | 18027.6 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 2.882 | 3.815 | 2.879 | 3.811 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.944 | 1.378 | 1.522 | 1.375 | 1.519 | 3808.4 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.501 | 3.985 | 3.497 | 3.981 | 16500.0 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 3.835 | 5.017 | 3.832 | 5.010 | 25000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 9.753 | 10.753 | 9.748 | 10.748 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.998 | 4.898 | 5.300 | 4.894 | 5.288 | 30967.0 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 5.740 | 6.679 | 5.736 | 6.674 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.962 | 2.882 | 3.199 | 2.878 | 3.195 | 7552.6 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.973 | 6.233 | 3.970 | 6.229 | 29000.0 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.042 | 0.149 | 0.042 | 0.146 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.046 | 0.121 | 0.046 | 0.120 | 25.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.052 | 0.127 | 0.051 | 0.126 | 25.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.045 | 0.116 | 0.045 | 0.115 | 25.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.052 | 0.119 | 0.051 | 0.118 | 25.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.046 | 0.146 | 0.046 | 0.145 | 25.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.051 | 0.082 | 0.050 | 0.080 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.050 | 0.082 | 0.050 | 0.081 | 50.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.052 | 0.096 | 0.052 | 0.095 | 50.0 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.055 | 0.118 | 0.054 | 0.117 | 50.0 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.055 | 0.142 | 0.055 | 0.140 | 50.0 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.055 | 0.139 | 0.054 | 0.138 | 50.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.097 | 0.171 | 0.096 | 0.169 | 250.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.200 | 0.276 | 0.199 | 0.274 | 500.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.101 | 0.238 | 0.100 | 0.237 | 250.0 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.396 | 0.598 | 0.395 | 0.595 | 500.0 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.366 | 0.175 | 0.285 | 0.174 | 0.283 | 76.0 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.502 | 0.663 | 0.499 | 0.661 | 500.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.130 | 0.342 | 0.129 | 0.340 | 500.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.329 | 0.466 | 0.327 | 0.463 | 1000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.143 | 0.240 | 0.142 | 0.213 | 500.0 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.622 | 0.675 | 0.620 | 0.673 | 1000.0 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.452 | 0.245 | 0.341 | 0.244 | 0.340 | 151.5 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.719 | 1.048 | 0.716 | 1.044 | 1000.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.594 | 0.707 | 0.592 | 0.705 | 2500.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.355 | 1.591 | 1.352 | 1.580 | 5000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.772 | 0.859 | 0.770 | 0.856 | 2500.0 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 2.561 | 2.715 | 2.558 | 2.712 | 5000.0 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.772 | 0.798 | 0.934 | 0.796 | 0.931 | 758.0 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.078 | 2.712 | 2.075 | 2.708 | 5000.0 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.344 | 1.599 | 1.341 | 1.596 | 5000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.689 | 2.968 | 2.685 | 2.955 | 9000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.286 | 1.544 | 1.282 | 1.541 | 7500.0 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 2.837 | 3.478 | 2.835 | 3.474 | 9000.0 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.904 | 0.959 | 1.165 | 0.957 | 1.156 | 1509.3 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.108 | 2.822 | 2.105 | 2.819 | 9000.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 2.008 | 2.520 | 2.002 | 2.517 | 12500.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 4.078 | 4.374 | 4.075 | 4.370 | 16500.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 2.551 | 3.255 | 2.548 | 3.251 | 18013.8 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 3.033 | 4.233 | 3.030 | 4.228 | 16500.0 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.964 | 1.398 | 1.768 | 1.395 | 1.764 | 3770.4 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.944 | 3.735 | 2.939 | 3.730 | 16500.0 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 3.555 | 5.452 | 3.552 | 5.445 | 25000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 7.819 | 8.886 | 7.814 | 8.881 | 29000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.998 | 4.308 | 5.354 | 4.304 | 5.350 | 30843.8 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 6.749 | 7.705 | 6.744 | 7.700 | 29000.0 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.982 | 3.023 | 3.668 | 3.020 | 3.664 | 7488.0 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 5.621 | 6.474 | 5.617 | 6.470 | 29000.0 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.034 | 0.058 | 0.033 | 0.057 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.050 | 0.197 | 0.050 | 0.195 | 25.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.044 | 0.121 | 0.044 | 0.119 | 25.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.046 | 0.149 | 0.045 | 0.148 | 25.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.045 | 0.095 | 0.045 | 0.094 | 25.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.031 | 0.113 | 0.031 | 0.112 | 25.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.035 | 0.053 | 0.034 | 0.052 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.030 | 0.045 | 0.030 | 0.044 | 50.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.033 | 0.051 | 0.033 | 0.050 | 50.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.034 | 0.096 | 0.033 | 0.096 | 50.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.037 | 0.123 | 0.036 | 0.122 | 50.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.039 | 0.118 | 0.038 | 0.117 | 50.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.087 | 0.123 | 0.086 | 0.119 | 250.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.116 | 0.163 | 0.115 | 0.162 | 500.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.073 | 0.139 | 0.073 | 0.138 | 250.0 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.207 | 0.409 | 0.207 | 0.407 | 500.0 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.274 | 0.104 | 0.199 | 0.103 | 0.198 | 66.5 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.350 | 0.483 | 0.348 | 0.481 | 500.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.186 | 0.227 | 0.183 | 0.224 | 500.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.216 | 0.361 | 0.215 | 0.359 | 1000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.183 | 0.235 | 0.182 | 0.233 | 500.0 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.579 | 0.805 | 0.576 | 0.802 | 1000.0 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.306 | 0.165 | 0.277 | 0.164 | 0.276 | 128.2 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.459 | 0.896 | 0.457 | 0.892 | 1000.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.572 | 0.865 | 0.568 | 0.861 | 2500.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.123 | 1.375 | 1.120 | 1.371 | 5000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.666 | 0.711 | 0.663 | 0.707 | 2500.0 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 1.666 | 2.289 | 1.663 | 2.279 | 5000.0 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.638 | 0.573 | 0.916 | 0.570 | 0.913 | 721.9 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.300 | 2.466 | 1.295 | 2.462 | 5000.0 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 1.065 | 1.579 | 1.062 | 1.575 | 5000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.940 | 2.245 | 1.937 | 2.241 | 9000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 1.320 | 1.477 | 1.316 | 1.474 | 7500.0 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 2.382 | 3.618 | 2.379 | 3.613 | 9000.0 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.748 | 0.931 | 1.131 | 0.929 | 1.121 | 1455.8 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.264 | 2.783 | 2.261 | 2.780 | 9000.0 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 2.018 | 2.961 | 2.015 | 2.957 | 12500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 4.157 | 4.850 | 4.154 | 4.846 | 16500.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.998 | 2.623 | 3.272 | 2.620 | 3.268 | 18024.9 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 3.742 | 4.832 | 3.738 | 4.827 | 16500.0 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.904 | 1.473 | 1.954 | 1.469 | 1.950 | 3739.4 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.002 | 3.872 | 2.999 | 3.868 | 16500.0 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 3.701 | 5.688 | 3.696 | 5.682 | 25000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 7.425 | 8.026 | 7.421 | 8.023 | 29000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 3.772 | 4.368 | 3.768 | 4.364 | 30905.0 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 4.393 | 5.212 | 4.388 | 5.208 | 29000.0 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.964 | 2.264 | 2.659 | 2.261 | 2.656 | 7509.9 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 4.468 | 5.059 | 4.464 | 5.055 | 29000.0 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.042 | 0.125 | 0.042 | 0.122 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.044 | 0.146 | 0.043 | 0.145 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.044 | 0.279 | 0.044 | 0.276 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.043 | 0.092 | 0.042 | 0.091 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.042 | 0.091 | 0.041 | 0.091 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.042 | 0.132 | 0.042 | 0.132 | 29.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.051 | 0.071 | 0.050 | 0.070 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.048 | 0.062 | 0.047 | 0.062 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.049 | 0.099 | 0.049 | 0.099 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.049 | 0.102 | 0.049 | 0.101 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.050 | 0.107 | 0.050 | 0.107 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.050 | 0.138 | 0.049 | 0.138 | 58.0 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.107 | 0.227 | 0.106 | 0.226 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.152 | 0.321 | 0.151 | 0.319 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.106 | 0.209 | 0.106 | 0.207 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.223 | 0.503 | 0.222 | 0.500 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.316 | 0.155 | 0.284 | 0.154 | 0.282 | 70.4 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.351 | 0.531 | 0.349 | 0.528 | 493.6 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.251 | 0.309 | 0.250 | 0.307 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.381 | 0.435 | 0.379 | 0.433 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.250 | 0.320 | 0.249 | 0.318 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.584 | 0.753 | 0.582 | 0.750 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.450 | 0.293 | 0.377 | 0.292 | 0.376 | 225.4 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.707 | 1.203 | 0.705 | 1.200 | 1466.6 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.063 | 1.317 | 1.059 | 1.305 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.436 | 1.784 | 1.433 | 1.781 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.042 | 1.167 | 1.039 | 1.164 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 1.841 | 2.426 | 1.837 | 2.423 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.694 | 1.051 | 1.216 | 1.048 | 1.213 | 750.3 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.814 | 2.630 | 1.810 | 2.626 | 4784.0 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.559 | 2.664 | 2.555 | 2.659 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 3.883 | 4.143 | 3.879 | 4.140 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.829 | 3.023 | 2.826 | 3.018 | 7728.2 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 4.816 | 5.594 | 4.812 | 5.590 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.876 | 2.646 | 2.846 | 2.643 | 2.843 | 1563.9 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.973 | 4.932 | 3.969 | 4.928 | 9152.3 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 4.219 | 5.034 | 4.215 | 5.029 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 6.679 | 7.009 | 6.675 | 7.006 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.769 | 5.221 | 3.766 | 5.217 | 11423.4 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 6.198 | 7.234 | 6.194 | 7.189 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.910 | 4.422 | 4.690 | 4.418 | 4.686 | 2273.1 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 5.673 | 7.465 | 5.669 | 7.461 | 11615.8 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 5.715 | 6.995 | 5.712 | 6.991 | 17190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 8.817 | 11.447 | 8.813 | 11.442 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 8.334 | 9.259 | 8.330 | 9.254 | 23032.3 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 8.963 | 11.210 | 8.960 | 11.206 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.946 | 5.957 | 7.717 | 5.954 | 7.713 | 5230.4 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 7.206 | 9.895 | 7.202 | 9.362 | 21190.3 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.056 | 0.131 | 0.055 | 0.129 | 28.6 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.084 | 0.163 | 0.083 | 0.161 | 28.6 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.090 | 0.188 | 0.090 | 0.187 | 28.6 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.087 | 0.202 | 0.087 | 0.201 | 28.6 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.053 | 0.150 | 0.053 | 0.149 | 28.6 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.083 | 0.174 | 0.082 | 0.172 | 28.6 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.086 | 0.255 | 0.086 | 0.253 | 58.5 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.101 | 0.170 | 0.101 | 0.169 | 65.5 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.115 | 0.284 | 0.114 | 0.281 | 58.5 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.115 | 0.352 | 0.114 | 0.350 | 65.5 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.920 | 0.069 | 0.159 | 0.069 | 0.158 | 53.5 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.071 | 0.355 | 0.070 | 0.353 | 65.5 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.228 | 0.478 | 0.227 | 0.474 | 259.8 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.280 | 0.551 | 0.279 | 0.550 | 519.6 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.215 | 0.339 | 0.215 | 0.337 | 259.8 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.429 | 0.676 | 0.428 | 0.675 | 519.6 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.256 | 0.262 | 0.425 | 0.261 | 0.424 | 76.3 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.567 | 0.848 | 0.566 | 0.846 | 519.6 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.445 | 0.624 | 0.444 | 0.622 | 465.0 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.536 | 0.676 | 0.533 | 0.675 | 930.1 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.434 | 0.576 | 0.433 | 0.575 | 465.0 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.752 | 1.110 | 0.750 | 1.107 | 930.1 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.330 | 0.616 | 0.742 | 0.614 | 0.740 | 135.4 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.897 | 1.288 | 0.894 | 1.286 | 930.1 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 2.681 | 2.926 | 2.677 | 2.923 | 2737.7 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 2.529 | 3.531 | 2.526 | 3.527 | 5475.4 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.998 | 2.480 | 1.994 | 2.477 | 2737.7 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 3.029 | 3.882 | 3.026 | 3.878 | 5475.4 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.754 | 1.934 | 2.466 | 1.925 | 2.463 | 804.6 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.801 | 3.973 | 2.797 | 3.970 | 5475.4 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 3.392 | 4.175 | 3.388 | 4.172 | 7105.7 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 4.667 | 5.381 | 4.664 | 5.378 | 11105.7 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 3.673 | 4.349 | 3.670 | 4.344 | 10658.2 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 5.273 | 6.238 | 5.270 | 6.234 | 11105.7 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.910 | 3.303 | 4.286 | 3.299 | 4.282 | 2111.3 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 5.190 | 7.162 | 5.187 | 7.152 | 11105.7 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 8.935 | 12.044 | 8.932 | 12.033 | 28932.4 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 12.213 | 12.782 | 12.209 | 12.777 | 32932.4 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.998 | 8.384 | 9.174 | 8.380 | 9.170 | 34372.3 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 11.530 | 15.348 | 11.526 | 15.342 | 32932.4 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.970 | 9.261 | 11.105 | 9.256 | 10.872 | 8352.7 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 13.168 | 14.735 | 13.152 | 14.729 | 32932.4 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 12.499 | 17.906 | 12.494 | 17.891 | 48342.6 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 19.505 | 27.794 | 19.498 | 27.787 | 52342.6 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.998 | 15.637 | 16.563 | 15.631 | 16.546 | 52469.3 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 13.428 | 17.644 | 13.422 | 17.638 | 52342.6 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.978 | 8.981 | 11.658 | 8.977 | 11.652 | 11316.0 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 12.349 | 14.279 | 12.338 | 14.268 | 52342.6 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.043 | 0.134 | 0.043 | 0.133 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.042 | 0.103 | 0.041 | 0.102 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.058 | 0.156 | 0.058 | 0.155 | 29.0 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.050 | 0.148 | 0.050 | 0.147 | 29.0 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.060 | 0.119 | 0.059 | 0.119 | 29.0 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.045 | 0.128 | 0.044 | 0.127 | 29.0 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.065 | 0.089 | 0.064 | 0.088 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.051 | 0.134 | 0.051 | 0.132 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.055 | 0.082 | 0.054 | 0.081 | 58.0 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.051 | 0.177 | 0.050 | 0.175 | 58.0 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.051 | 0.143 | 0.050 | 0.142 | 58.0 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.052 | 0.165 | 0.051 | 0.162 | 58.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.118 | 0.153 | 0.117 | 0.152 | 243.0 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.174 | 0.273 | 0.173 | 0.271 | 486.0 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.116 | 0.192 | 0.115 | 0.191 | 243.0 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.265 | 0.429 | 0.264 | 0.427 | 486.0 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.264 | 0.158 | 0.267 | 0.157 | 0.266 | 66.8 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.353 | 0.564 | 0.352 | 0.563 | 486.0 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.206 | 0.307 | 0.204 | 0.305 | 442.8 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.290 | 0.349 | 0.289 | 0.347 | 885.5 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.211 | 0.297 | 0.210 | 0.295 | 442.8 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.439 | 0.676 | 0.437 | 0.674 | 885.5 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.304 | 0.245 | 0.403 | 0.244 | 0.401 | 114.3 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.515 | 0.873 | 0.513 | 0.870 | 885.5 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.104 | 1.519 | 1.101 | 1.515 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.472 | 1.886 | 1.469 | 1.882 | 4485.5 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.118 | 1.406 | 1.114 | 1.402 | 2242.7 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 1.785 | 2.455 | 1.782 | 2.452 | 4485.5 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.600 | 1.097 | 1.419 | 1.094 | 1.416 | 648.8 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.921 | 2.607 | 1.918 | 2.604 | 4485.5 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.187 | 2.637 | 2.184 | 2.633 | 4482.6 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.978 | 3.226 | 2.975 | 3.222 | 8462.9 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.998 | 2.398 | 3.303 | 2.394 | 3.277 | 6612.0 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 3.609 | 4.522 | 3.605 | 4.518 | 8462.9 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.738 | 2.762 | 3.049 | 2.759 | 3.045 | 1306.6 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.179 | 4.001 | 3.176 | 3.997 | 8462.9 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 3.308 | 3.706 | 3.305 | 3.703 | 8057.6 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 4.742 | 5.233 | 4.735 | 5.230 | 12057.6 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 3.584 | 4.359 | 3.581 | 4.355 | 12165.2 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 5.132 | 7.650 | 5.129 | 7.635 | 12057.6 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.856 | 3.044 | 3.273 | 3.041 | 3.269 | 2372.4 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 4.440 | 5.323 | 4.437 | 5.319 | 12057.6 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 6.672 | 7.420 | 6.668 | 7.415 | 19587.7 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 10.938 | 12.304 | 10.934 | 12.300 | 23587.7 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.998 | 8.271 | 9.166 | 8.257 | 9.155 | 25504.5 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 7.927 | 8.566 | 7.924 | 8.562 | 23587.7 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.942 | 5.976 | 8.880 | 5.973 | 8.876 | 5875.1 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 9.060 | 10.923 | 9.047 | 10.918 | 23587.7 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontSQ4FastScan`: ≤ ExactSIMD p50 in 14/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 21/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 0.996).
- `MaskSwitchedIVF`: ≤ ExactSIMD p50 in 6/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `MaskSwitchedIVF-FixedNprobe`: ≤ ExactSIMD p50 in 34/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 54/72 cells below 0.98 recall (worst 0.256).
- `MaskSwitchedIVF-AlwaysFastScan`: ≤ ExactSIMD p50 in 8/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4431254 |
| `fp32_vectors` | 76800268 | 71129485 |
| `roaring_predicate_index` | 1968224 | 1315681 |
| `quant_sq4_fastscan_sidecar` | 9606892 | 7280805 |
| `mask_switched_ivf_index` | 20534862 | 15124952 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 78768492 | 72445166 | 0.711 | 0.959 | 1.026 | 1.018 |
| `UpfrontSQ4FastScan` | 88375384 | 79725971 | 0.798 | 1.055 | 1.151 | 1.121 |
| `BudgetQuantHNSW` | 112770242 | 76876420 | 1.018 | 1.017 | 1.468 | 1.081 |
| `MaskSwitchedIVF` | 99303354 | 87570118 | 0.896 | 1.159 | 1.293 | 1.231 |
| `MaskSwitchedIVF-FixedNprobe` | 99303354 | 87570118 | 0.896 | 1.159 | 1.293 | 1.231 |
| `MaskSwitchedIVF-AlwaysFastScan` | 99303354 | 87570118 | 0.896 | 1.159 | 1.293 | 1.231 |

## Scaling `hard_intrinsic` N=100000

HNSW build wall/CPU **104.38s / 104.34s**. MaskSwitched-IVF build wall/CPU **2.13s / 2.13s** (K=316).

## Dataset `hard_intrinsic`

Measured on **N=100000**, **D=384**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **104.38s**, build CPU **104.34s**. Sidecar build wall/CPU **0.33s / 0.33s**. Unfiltered Recall@10 = **0.9900**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.613`, `alpha_lat=0.155`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 4.329 | 5.087 | 4.326 | 5.083 | 4.345 | 11984.4 | 157609344 | 2.318 |
| `UpfrontSQ4FastScan` | 1.000 | 1.000 | 5.619 | 6.851 | 5.616 | 6.835 | 5.773 | 14189.4 | 176812416 | 2.600 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 3.976 | 4.700 | 3.973 | 4.813 | 4.050 | 14454.3 | 230409344 | 3.388 |
| `MaskSwitchedIVF` | 1.000 | 1.000 | 5.336 | 6.169 | 5.332 | 6.159 | 5.393 | 14189.4 | 199641832 | 2.936 |
| `MaskSwitchedIVF-FixedNprobe` | 0.695 | 0.200 | 3.220 | 3.603 | 3.218 | 3.635 | 3.248 | 2481.7 | 199641832 | 2.936 |
| `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.000 | 5.456 | 6.401 | 5.454 | 6.514 | 5.482 | 14189.4 | 199641832 | 2.936 |

Plain HNSW graph **68000000 bytes**, FP32 vectors **153600000 bytes**, 1-bit sidecar **4800000 bytes**, predicate index **4009344 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.036 | 0.118 | 0.035 | 0.116 | 55.1 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.032 | 0.061 | 0.031 | 0.060 | 57.3 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.041 | 0.033 | 0.041 | 55.1 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.033 | 0.174 | 0.033 | 0.173 | 57.3 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.973 | 0.032 | 0.102 | 0.032 | 0.102 | 53.3 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.032 | 0.208 | 0.032 | 8.636 | 57.3 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.066 | 0.089 | 0.066 | 0.088 | 106.5 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.079 | 0.323 | 0.078 | 0.320 | 212.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.043 | 0.130 | 0.042 | 0.130 | 106.5 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.181 | 0.263 | 0.180 | 0.262 | 212.9 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.233 | 0.090 | 0.178 | 0.089 | 0.177 | 23.5 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.305 | 0.447 | 0.304 | 0.445 | 212.9 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.184 | 0.282 | 0.183 | 0.281 | 505.3 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.291 | 0.475 | 0.290 | 0.474 | 1010.6 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.172 | 0.284 | 0.171 | 0.282 | 505.3 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.565 | 0.854 | 0.564 | 0.848 | 1010.6 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.327 | 0.206 | 0.243 | 0.205 | 0.242 | 116.1 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.722 | 0.974 | 0.720 | 0.971 | 1010.6 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.434 | 0.630 | 0.431 | 0.627 | 1004.9 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.601 | 0.937 | 0.598 | 0.933 | 2009.8 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.434 | 0.727 | 0.432 | 0.723 | 1004.9 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 1.282 | 1.570 | 1.279 | 1.567 | 2009.8 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.437 | 0.540 | 0.610 | 0.537 | 0.606 | 226.9 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.672 | 2.183 | 1.669 | 2.179 | 2009.8 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 2.583 | 2.734 | 2.581 | 2.728 | 5005.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.613 | 3.715 | 3.611 | 3.712 | 9005.5 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 2.617 | 3.369 | 2.614 | 3.366 | 7508.0 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 5.142 | 6.603 | 5.139 | 6.599 | 9005.5 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.833 | 2.166 | 2.539 | 2.163 | 2.536 | 1147.5 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 5.839 | 6.310 | 5.835 | 6.300 | 9005.5 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 5.498 | 6.332 | 5.486 | 6.328 | 10004.2 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 6.928 | 7.767 | 6.924 | 7.764 | 14004.2 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.993 | 5.789 | 6.553 | 5.784 | 6.550 | 15407.5 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 9.172 | 9.990 | 9.169 | 9.986 | 14004.2 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.903 | 4.288 | 4.653 | 4.285 | 4.649 | 2295.7 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 8.243 | 8.958 | 8.240 | 8.955 | 14004.2 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 11.263 | 12.971 | 11.259 | 12.967 | 25004.5 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 12.552 | 13.025 | 12.548 | 13.021 | 29004.5 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 9.845 | 11.532 | 9.841 | 11.529 | 31911.7 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 12.124 | 12.862 | 12.120 | 12.858 | 29004.5 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.967 | 7.101 | 7.375 | 7.098 | 7.372 | 5749.0 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 11.797 | 12.115 | 11.794 | 12.112 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 18.851 | 20.729 | 18.848 | 20.724 | 50004.3 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 20.022 | 22.359 | 20.018 | 22.354 | 54004.3 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.997 | 13.134 | 13.589 | 13.129 | 13.586 | 55238.0 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 16.104 | 17.029 | 16.092 | 17.025 | 54004.3 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.963 | 10.790 | 11.148 | 10.787 | 11.144 | 9757.0 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 15.884 | 16.628 | 15.880 | 16.624 | 54004.3 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.031 | 0.041 | 0.031 | 0.040 | 50.8 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.029 | 0.136 | 0.028 | 0.135 | 50.8 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.108 | 0.033 | 8.657 | 50.8 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.032 | 0.102 | 0.031 | 0.101 | 50.8 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.032 | 0.037 | 0.031 | 2.558 | 50.8 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.032 | 0.038 | 0.031 | 0.037 | 50.8 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.040 | 0.141 | 0.039 | 0.140 | 108.0 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.075 | 0.151 | 0.074 | 0.151 | 216.0 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.118 | 0.042 | 0.117 | 108.0 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.184 | 0.218 | 0.183 | 0.217 | 216.0 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.247 | 0.092 | 0.169 | 0.091 | 0.167 | 26.8 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.284 | 0.343 | 0.283 | 0.342 | 216.0 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.163 | 0.404 | 0.162 | 0.402 | 508.1 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.268 | 0.374 | 0.267 | 0.373 | 1016.3 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.151 | 0.177 | 0.150 | 0.176 | 508.1 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.514 | 0.698 | 0.513 | 0.696 | 1016.3 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.360 | 0.191 | 0.309 | 0.190 | 0.307 | 123.5 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.696 | 0.923 | 0.694 | 0.920 | 1016.3 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.354 | 0.394 | 0.352 | 0.392 | 1008.6 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.515 | 0.564 | 0.513 | 0.550 | 2017.1 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.308 | 0.492 | 0.306 | 0.489 | 1008.6 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.880 | 1.172 | 0.875 | 1.170 | 2017.1 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.553 | 0.325 | 0.406 | 0.324 | 0.404 | 244.5 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.008 | 1.557 | 1.005 | 1.555 | 2017.1 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 2.017 | 2.450 | 2.014 | 2.446 | 5007.1 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 2.981 | 3.290 | 2.978 | 3.287 | 9007.1 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 0.997 | 2.104 | 2.275 | 2.102 | 2.272 | 7510.4 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 3.895 | 4.458 | 3.892 | 4.454 | 9007.1 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.850 | 1.747 | 1.933 | 1.744 | 1.930 | 1198.9 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.615 | 4.944 | 3.612 | 4.940 | 9007.1 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 4.441 | 5.286 | 4.438 | 5.282 | 10010.0 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 6.613 | 7.970 | 6.609 | 7.966 | 14010.0 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 5.455 | 6.796 | 5.426 | 6.792 | 15408.4 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 9.081 | 10.160 | 9.076 | 10.157 | 14010.0 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.920 | 3.905 | 4.717 | 3.902 | 4.714 | 2410.3 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 7.091 | 8.119 | 7.087 | 8.115 | 14010.0 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 7.966 | 9.337 | 7.962 | 9.331 | 25006.9 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 12.796 | 13.851 | 12.791 | 13.847 | 29006.9 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 9.690 | 10.370 | 9.687 | 10.366 | 31830.8 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 12.033 | 13.031 | 12.029 | 13.014 | 29006.9 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.960 | 7.679 | 8.153 | 7.676 | 8.149 | 6009.2 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 12.693 | 13.042 | 12.689 | 13.038 | 29006.9 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 15.157 | 18.157 | 15.153 | 18.142 | 50011.2 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 19.654 | 21.643 | 19.598 | 21.637 | 54011.2 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 11.754 | 13.998 | 11.750 | 13.994 | 55143.4 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 13.737 | 14.998 | 13.724 | 14.928 | 54011.2 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.963 | 9.107 | 9.527 | 9.104 | 9.523 | 9858.9 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 14.276 | 14.837 | 14.272 | 14.834 | 54011.2 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.051 | 0.069 | 0.050 | 0.067 | 49.3 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.050 | 0.162 | 0.050 | 0.161 | 49.3 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.056 | 0.109 | 0.055 | 0.108 | 49.3 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.056 | 0.125 | 0.055 | 0.124 | 49.3 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.056 | 0.130 | 0.055 | 0.129 | 49.3 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.055 | 0.074 | 0.055 | 0.074 | 49.3 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.083 | 0.124 | 0.083 | 0.123 | 100.5 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.116 | 0.208 | 0.115 | 0.207 | 200.9 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.092 | 0.178 | 0.091 | 0.178 | 100.5 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.182 | 0.272 | 0.181 | 0.270 | 200.9 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.200 | 0.133 | 0.156 | 0.133 | 0.155 | 23.8 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.245 | 0.316 | 0.245 | 0.315 | 200.9 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.463 | 0.510 | 0.462 | 0.508 | 500.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.558 | 0.604 | 0.557 | 0.602 | 1000.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.465 | 0.516 | 0.464 | 0.515 | 500.0 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.741 | 0.824 | 0.739 | 0.822 | 1000.0 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.340 | 0.522 | 0.619 | 0.521 | 0.617 | 122.1 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.893 | 1.211 | 0.891 | 1.209 | 1000.0 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.908 | 0.956 | 0.906 | 0.953 | 1000.6 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.087 | 1.139 | 1.084 | 1.136 | 2001.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.924 | 0.969 | 0.921 | 0.966 | 1000.6 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 1.318 | 1.580 | 1.315 | 1.577 | 2001.2 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.410 | 0.965 | 1.215 | 0.963 | 1.213 | 235.5 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.595 | 2.062 | 1.593 | 2.058 | 2001.2 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 4.078 | 4.174 | 4.075 | 4.171 | 5002.1 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 5.028 | 5.242 | 5.025 | 5.238 | 9002.1 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.997 | 4.238 | 4.448 | 4.235 | 4.445 | 7502.9 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 5.429 | 6.786 | 5.426 | 6.775 | 9002.1 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.790 | 3.761 | 4.192 | 3.759 | 4.190 | 1164.1 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 5.738 | 7.474 | 5.735 | 7.470 | 9002.1 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 6.154 | 6.834 | 6.151 | 6.828 | 10004.5 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 7.706 | 8.040 | 7.693 | 8.036 | 14004.5 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 6.894 | 8.606 | 6.892 | 8.601 | 15411.9 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 8.358 | 9.811 | 8.356 | 9.808 | 14004.5 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.927 | 5.887 | 6.040 | 5.885 | 6.038 | 2307.9 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 7.789 | 9.647 | 7.787 | 9.645 | 14004.5 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 8.984 | 10.680 | 8.981 | 10.674 | 25011.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 12.472 | 14.390 | 12.469 | 14.382 | 29011.7 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 9.762 | 10.400 | 9.758 | 10.396 | 31910.3 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 12.120 | 12.516 | 12.117 | 12.513 | 29011.7 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.943 | 7.787 | 8.017 | 7.785 | 8.013 | 5806.7 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 11.270 | 12.509 | 11.266 | 12.498 | 29011.7 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 14.114 | 16.539 | 14.110 | 16.535 | 50002.3 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 19.786 | 22.399 | 19.783 | 22.395 | 54002.3 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 13.126 | 13.774 | 13.123 | 13.770 | 55227.3 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 15.654 | 16.267 | 15.650 | 16.263 | 54002.3 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.973 | 11.001 | 11.948 | 10.997 | 11.944 | 9801.4 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 15.221 | 17.013 | 15.217 | 17.010 | 54002.3 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.034 | 0.141 | 0.033 | 0.139 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.033 | 0.120 | 0.033 | 0.119 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.036 | 0.043 | 0.035 | 0.042 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.035 | 0.056 | 0.034 | 0.055 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.036 | 0.052 | 0.035 | 0.051 | 50.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.035 | 0.042 | 0.035 | 0.041 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.040 | 0.055 | 0.039 | 0.054 | 100.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.069 | 0.085 | 0.068 | 0.084 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.121 | 0.041 | 0.121 | 100.0 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.138 | 0.238 | 0.138 | 0.236 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.243 | 0.088 | 0.166 | 0.088 | 0.165 | 26.6 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.205 | 0.326 | 0.204 | 0.325 | 200.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.108 | 0.140 | 0.106 | 0.139 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.202 | 0.320 | 0.200 | 0.318 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.116 | 0.196 | 0.115 | 0.195 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.372 | 0.531 | 0.371 | 0.529 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.327 | 0.157 | 0.186 | 0.156 | 0.185 | 113.5 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.546 | 0.890 | 0.544 | 0.887 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.221 | 0.347 | 0.219 | 0.344 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.392 | 0.488 | 0.390 | 0.486 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.233 | 0.314 | 0.231 | 0.312 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.639 | 0.933 | 0.637 | 0.931 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.433 | 0.250 | 0.286 | 0.249 | 0.285 | 234.7 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.821 | 1.463 | 0.819 | 1.460 | 2000.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.048 | 1.431 | 1.045 | 1.425 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.971 | 2.104 | 1.967 | 2.101 | 9000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 1.252 | 1.387 | 1.249 | 1.385 | 7500.0 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 2.826 | 5.037 | 2.822 | 4.676 | 9000.0 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.847 | 1.193 | 1.366 | 1.189 | 1.362 | 1145.2 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.318 | 5.432 | 3.314 | 5.427 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 2.187 | 3.194 | 2.183 | 3.190 | 10000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 4.337 | 4.824 | 4.332 | 4.820 | 14000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 3.396 | 3.963 | 3.391 | 3.959 | 15400.7 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 5.253 | 7.995 | 5.249 | 7.990 | 14000.0 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.913 | 1.667 | 1.762 | 1.664 | 1.759 | 2335.6 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.660 | 5.917 | 3.657 | 5.913 | 14000.0 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 3.883 | 5.884 | 3.879 | 5.880 | 25000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 7.731 | 9.514 | 7.721 | 9.499 | 29000.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.683 | 6.732 | 4.679 | 6.723 | 31913.7 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 5.697 | 7.913 | 5.693 | 7.909 | 29000.0 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.960 | 2.694 | 2.877 | 2.691 | 2.873 | 5842.5 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 5.383 | 7.108 | 5.379 | 7.104 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 8.794 | 10.586 | 8.791 | 10.580 | 50000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 14.069 | 14.382 | 14.066 | 14.374 | 54000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 6.664 | 7.312 | 6.660 | 7.309 | 55199.4 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 9.787 | 11.485 | 9.783 | 11.480 | 54000.0 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.960 | 5.962 | 6.336 | 5.958 | 6.332 | 9795.8 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 10.372 | 12.663 | 10.368 | 12.646 | 54000.0 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.046 | 0.088 | 0.045 | 0.087 | 50.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.049 | 0.065 | 0.048 | 0.064 | 50.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.056 | 0.079 | 0.055 | 0.078 | 50.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.038 | 0.066 | 0.038 | 0.065 | 50.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.048 | 0.124 | 0.047 | 0.123 | 50.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.048 | 0.128 | 0.048 | 0.127 | 50.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.046 | 0.208 | 0.046 | 0.206 | 100.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.082 | 0.177 | 0.081 | 0.176 | 200.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.047 | 0.050 | 0.046 | 0.049 | 100.0 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.186 | 0.227 | 0.185 | 0.226 | 200.0 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.273 | 0.094 | 0.103 | 0.093 | 0.103 | 23.7 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.306 | 0.371 | 0.305 | 0.369 | 200.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.140 | 0.304 | 0.139 | 0.303 | 500.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.253 | 0.295 | 0.252 | 0.294 | 1000.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.135 | 0.155 | 0.134 | 0.155 | 500.0 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.513 | 0.601 | 0.512 | 0.600 | 1000.0 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.437 | 0.182 | 0.207 | 0.182 | 0.206 | 116.3 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.720 | 0.992 | 0.717 | 0.990 | 1000.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.302 | 0.338 | 0.300 | 0.336 | 1000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.504 | 0.671 | 0.501 | 0.668 | 2000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.277 | 0.383 | 0.275 | 0.380 | 1000.0 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.903 | 1.099 | 0.900 | 1.095 | 2000.0 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.590 | 0.297 | 0.405 | 0.296 | 0.403 | 234.5 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.997 | 1.687 | 0.994 | 1.683 | 2000.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 1.357 | 1.752 | 1.354 | 1.748 | 5000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 2.512 | 2.922 | 2.509 | 2.919 | 9000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.466 | 1.592 | 1.462 | 1.589 | 7500.0 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 3.752 | 4.141 | 3.749 | 4.137 | 9000.0 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.890 | 1.065 | 1.303 | 1.062 | 1.299 | 1178.5 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.039 | 4.703 | 3.035 | 4.699 | 9000.0 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 2.534 | 3.716 | 2.530 | 3.712 | 10000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 4.196 | 4.988 | 4.192 | 4.984 | 14000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.981 | 3.242 | 2.977 | 3.239 | 15396.2 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 6.022 | 6.901 | 6.012 | 6.897 | 14000.0 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.950 | 1.836 | 2.229 | 1.833 | 2.226 | 2318.1 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 4.795 | 6.389 | 4.792 | 6.385 | 14000.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 4.596 | 5.837 | 4.589 | 5.834 | 25000.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 8.054 | 8.513 | 8.051 | 8.509 | 29000.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 4.486 | 5.159 | 4.483 | 5.156 | 31725.4 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 6.258 | 8.232 | 6.255 | 8.228 | 29000.0 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.970 | 2.790 | 3.246 | 2.786 | 3.242 | 5782.2 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 8.407 | 8.710 | 8.404 | 8.707 | 29000.0 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 10.427 | 13.091 | 10.423 | 13.086 | 50000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 14.792 | 21.346 | 14.789 | 21.337 | 54000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 6.440 | 7.161 | 6.436 | 7.156 | 55071.3 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 9.922 | 10.462 | 9.918 | 10.458 | 54000.0 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.973 | 4.816 | 5.077 | 4.813 | 5.074 | 9732.4 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 9.971 | 10.311 | 9.967 | 10.308 | 54000.0 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.034 | 0.065 | 0.034 | 0.064 | 50.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.031 | 0.125 | 0.031 | 0.124 | 50.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.036 | 0.113 | 0.035 | 0.112 | 50.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.035 | 0.116 | 0.034 | 0.115 | 50.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.035 | 0.120 | 0.034 | 0.120 | 50.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.035 | 0.047 | 0.034 | 0.046 | 50.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.039 | 0.163 | 0.038 | 0.162 | 100.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.070 | 0.149 | 0.069 | 0.148 | 200.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.044 | 0.136 | 0.043 | 0.135 | 100.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.136 | 0.191 | 0.136 | 0.191 | 200.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.200 | 0.085 | 0.111 | 0.085 | 0.110 | 25.7 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.204 | 0.313 | 0.204 | 0.312 | 200.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.142 | 0.228 | 0.140 | 0.225 | 500.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.250 | 0.348 | 0.249 | 0.345 | 1000.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.125 | 0.157 | 0.124 | 0.155 | 500.0 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.410 | 0.641 | 0.409 | 0.639 | 1000.0 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.267 | 0.224 | 0.316 | 0.223 | 0.314 | 115.5 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.587 | 1.082 | 0.585 | 1.079 | 1000.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.248 | 0.409 | 0.245 | 0.405 | 1000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.438 | 0.512 | 0.436 | 0.508 | 2000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.249 | 0.275 | 0.247 | 0.272 | 1000.0 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.684 | 0.932 | 0.682 | 0.930 | 2000.0 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.310 | 0.260 | 0.295 | 0.259 | 0.294 | 222.8 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.818 | 1.470 | 0.816 | 1.467 | 2000.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.097 | 1.379 | 1.093 | 1.376 | 5000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 2.012 | 2.320 | 2.009 | 2.315 | 9000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.990 | 1.240 | 1.456 | 1.237 | 1.452 | 7500.0 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 2.531 | 3.376 | 2.528 | 3.373 | 9000.0 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.580 | 0.935 | 1.041 | 0.933 | 1.039 | 1137.7 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.376 | 3.858 | 2.374 | 3.855 | 9000.0 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 1.909 | 2.594 | 1.906 | 2.592 | 10000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 3.573 | 3.981 | 3.570 | 3.978 | 14000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 2.567 | 2.879 | 2.564 | 2.876 | 15414.2 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 4.009 | 5.405 | 4.005 | 5.402 | 14000.0 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.720 | 1.565 | 1.689 | 1.562 | 1.686 | 2291.1 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.509 | 5.246 | 3.506 | 5.243 | 14000.0 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 4.122 | 6.604 | 4.118 | 6.599 | 25000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 7.911 | 9.504 | 7.907 | 9.500 | 29000.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 5.231 | 5.670 | 5.227 | 5.666 | 31822.5 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 8.424 | 9.554 | 8.407 | 9.549 | 29000.0 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.913 | 2.902 | 3.221 | 2.896 | 3.217 | 5719.5 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 8.040 | 8.505 | 8.036 | 8.501 | 29000.0 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 10.590 | 11.989 | 10.586 | 11.984 | 50000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 15.151 | 22.184 | 15.147 | 22.178 | 54000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.997 | 7.521 | 9.988 | 7.517 | 9.981 | 55568.4 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 10.143 | 10.386 | 10.139 | 10.352 | 54000.0 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.947 | 4.881 | 5.178 | 4.877 | 5.174 | 9726.5 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 9.827 | 10.115 | 9.822 | 10.110 | 54000.0 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.072 | 0.125 | 0.071 | 0.123 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.059 | 0.101 | 0.058 | 0.099 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.055 | 0.076 | 0.054 | 0.075 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.054 | 0.139 | 0.053 | 0.137 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.052 | 0.151 | 0.052 | 0.150 | 58.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.055 | 0.246 | 0.054 | 0.241 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.073 | 0.195 | 0.072 | 0.194 | 115.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.100 | 0.157 | 0.099 | 0.155 | 230.1 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.068 | 0.090 | 0.068 | 0.089 | 115.1 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.161 | 0.233 | 0.161 | 0.232 | 230.1 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.217 | 0.111 | 0.247 | 0.110 | 0.242 | 32.3 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.260 | 0.475 | 0.259 | 0.472 | 230.1 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.292 | 0.383 | 0.289 | 0.379 | 827.4 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.468 | 0.566 | 0.466 | 0.563 | 1654.9 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.316 | 0.438 | 0.314 | 0.435 | 827.4 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.688 | 0.742 | 0.685 | 0.740 | 1654.9 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.363 | 0.341 | 0.427 | 0.340 | 0.424 | 187.9 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.004 | 1.537 | 1.002 | 1.533 | 1654.9 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.427 | 0.478 | 0.425 | 0.475 | 980.2 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.618 | 0.696 | 0.615 | 0.693 | 1960.5 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.434 | 0.472 | 0.431 | 0.470 | 980.2 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.851 | 0.957 | 0.849 | 0.954 | 1960.5 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.397 | 0.451 | 0.493 | 0.449 | 0.491 | 217.7 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.035 | 1.730 | 1.033 | 1.727 | 1960.5 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 2.260 | 2.501 | 2.256 | 2.497 | 4675.3 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.292 | 4.107 | 3.288 | 4.103 | 8675.3 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.993 | 2.653 | 3.027 | 2.649 | 3.023 | 7012.8 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 4.110 | 4.833 | 4.106 | 4.829 | 8675.3 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.803 | 2.291 | 2.952 | 2.287 | 2.949 | 1062.9 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.858 | 6.035 | 3.855 | 6.030 | 8675.3 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 4.808 | 4.985 | 4.805 | 4.981 | 10408.0 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 6.523 | 8.491 | 6.519 | 8.479 | 14408.0 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 5.690 | 7.009 | 5.686 | 6.987 | 15859.0 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 7.626 | 9.142 | 7.622 | 9.138 | 14408.0 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.913 | 4.558 | 4.801 | 4.554 | 4.797 | 2387.5 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 6.516 | 8.633 | 6.512 | 8.629 | 14408.0 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 8.679 | 8.829 | 8.675 | 8.825 | 15251.0 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 11.422 | 14.613 | 11.418 | 14.515 | 19251.0 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 9.967 | 12.874 | 9.954 | 12.688 | 21264.3 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 12.319 | 14.526 | 12.309 | 14.519 | 19251.0 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.933 | 8.291 | 8.810 | 8.287 | 8.806 | 3494.9 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 11.928 | 12.891 | 11.924 | 12.887 | 19251.0 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 16.349 | 17.928 | 16.346 | 17.924 | 34422.5 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 20.082 | 20.462 | 20.078 | 20.458 | 38422.5 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 15.592 | 16.066 | 15.580 | 16.061 | 40721.4 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 18.897 | 19.439 | 18.893 | 19.436 | 38422.5 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.957 | 12.875 | 13.732 | 12.872 | 13.724 | 7862.8 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 21.860 | 25.598 | 21.856 | 25.593 | 38422.5 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.113 | 0.135 | 0.112 | 0.134 | 57.9 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.110 | 0.166 | 0.109 | 0.165 | 65.0 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.100 | 0.119 | 0.099 | 0.119 | 57.9 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.112 | 0.343 | 0.111 | 0.342 | 65.0 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.923 | 0.108 | 0.230 | 0.108 | 0.229 | 52.7 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.113 | 0.413 | 0.111 | 0.411 | 65.0 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.172 | 0.211 | 0.171 | 0.210 | 116.4 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.223 | 0.259 | 0.222 | 0.258 | 232.9 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.165 | 0.208 | 0.165 | 0.208 | 116.4 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.389 | 0.443 | 0.388 | 0.441 | 232.9 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.253 | 0.234 | 0.275 | 0.233 | 0.274 | 26.9 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.541 | 0.596 | 0.538 | 0.594 | 232.9 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.671 | 0.926 | 0.669 | 0.923 | 546.2 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.836 | 1.271 | 0.827 | 1.267 | 1092.5 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.672 | 0.988 | 0.669 | 0.986 | 546.2 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 1.159 | 1.778 | 1.157 | 1.774 | 1092.5 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.337 | 0.737 | 0.871 | 0.735 | 0.868 | 123.1 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.445 | 2.400 | 1.442 | 2.397 | 1092.5 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 1.349 | 1.463 | 1.345 | 1.459 | 974.3 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.571 | 1.769 | 1.567 | 1.766 | 1948.7 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.279 | 1.470 | 1.276 | 1.467 | 974.3 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 2.015 | 2.342 | 2.011 | 2.339 | 1948.7 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.470 | 1.316 | 1.407 | 1.313 | 1.404 | 218.4 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.307 | 2.838 | 2.304 | 2.835 | 1948.7 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 4.688 | 5.952 | 4.684 | 5.943 | 5586.7 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 7.756 | 8.611 | 7.753 | 8.607 | 9586.7 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 6.692 | 7.185 | 6.688 | 7.181 | 8379.8 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 10.036 | 10.925 | 10.033 | 10.922 | 9586.7 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.870 | 6.304 | 6.626 | 6.298 | 6.617 | 1249.0 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 9.492 | 11.266 | 9.488 | 11.262 | 9586.7 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 11.262 | 12.410 | 11.258 | 12.405 | 14159.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 14.471 | 15.720 | 14.467 | 15.714 | 18159.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 9.438 | 12.881 | 9.435 | 12.877 | 20049.3 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 11.316 | 12.151 | 11.313 | 12.147 | 18159.2 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.950 | 7.602 | 9.352 | 7.598 | 9.347 | 3201.9 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 13.039 | 14.410 | 13.035 | 14.405 | 18159.2 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 21.062 | 25.002 | 21.057 | 24.979 | 57926.5 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 27.431 | 37.704 | 27.425 | 36.919 | 61926.5 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 19.421 | 22.711 | 19.416 | 22.701 | 62814.5 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 20.256 | 24.413 | 20.252 | 24.409 | 61926.5 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.973 | 16.070 | 17.850 | 16.064 | 17.845 | 10655.1 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 25.804 | 26.946 | 25.798 | 26.939 | 61926.5 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 35.568 | 41.146 | 35.559 | 41.136 | 96569.7 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 37.633 | 54.726 | 37.625 | 54.694 | 100569.7 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 25.567 | 32.713 | 25.552 | 32.706 | 100689.4 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 27.060 | 37.159 | 27.055 | 37.147 | 100569.7 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.983 | 22.297 | 26.720 | 22.289 | 26.714 | 15142.4 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 33.234 | 38.888 | 33.225 | 38.880 | 100569.7 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.060 | 0.213 | 0.059 | 0.211 | 58.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.054 | 0.144 | 0.054 | 0.144 | 58.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.056 | 0.080 | 0.055 | 0.079 | 58.0 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.055 | 0.135 | 0.055 | 0.134 | 58.0 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.054 | 0.137 | 0.053 | 0.136 | 58.0 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.056 | 0.147 | 0.056 | 0.146 | 58.0 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.096 | 0.137 | 0.095 | 0.136 | 178.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.139 | 0.237 | 0.138 | 0.236 | 356.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.092 | 0.152 | 0.091 | 0.137 | 178.0 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.222 | 0.405 | 0.221 | 0.403 | 356.0 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.223 | 0.126 | 0.222 | 0.125 | 0.221 | 45.1 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.336 | 0.610 | 0.335 | 0.609 | 356.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.240 | 0.331 | 0.239 | 0.330 | 484.5 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.350 | 0.496 | 0.348 | 0.494 | 968.9 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.244 | 0.382 | 0.243 | 0.380 | 484.5 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.513 | 0.716 | 0.511 | 0.714 | 968.9 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.260 | 0.287 | 0.322 | 0.285 | 0.310 | 118.2 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.620 | 1.034 | 0.618 | 1.032 | 968.9 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.476 | 0.594 | 0.474 | 0.592 | 888.7 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.654 | 0.814 | 0.651 | 0.812 | 1777.3 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.488 | 0.599 | 0.485 | 0.596 | 888.7 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.868 | 1.134 | 0.865 | 1.132 | 1777.3 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.310 | 0.592 | 0.739 | 0.589 | 0.736 | 202.5 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.208 | 2.022 | 1.205 | 2.017 | 1777.3 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.799 | 3.748 | 2.795 | 3.743 | 4738.8 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.810 | 4.339 | 3.806 | 4.336 | 8738.8 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.993 | 3.329 | 4.025 | 3.324 | 4.021 | 7108.0 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 5.892 | 6.607 | 5.888 | 6.602 | 8738.8 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.607 | 3.383 | 3.535 | 3.378 | 3.531 | 1082.9 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 5.770 | 7.087 | 5.766 | 7.082 | 8738.8 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 6.339 | 7.237 | 6.335 | 7.232 | 9220.5 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 8.113 | 9.425 | 8.109 | 9.421 | 13220.5 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 6.970 | 8.665 | 6.965 | 8.661 | 14395.3 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 10.154 | 12.110 | 10.150 | 12.106 | 13220.5 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.727 | 5.110 | 6.333 | 5.106 | 6.329 | 2119.9 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 9.626 | 10.396 | 9.621 | 10.388 | 13220.5 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 9.920 | 11.101 | 9.915 | 11.095 | 15913.1 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 13.599 | 18.387 | 13.595 | 18.371 | 19913.1 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.997 | 14.146 | 14.709 | 14.141 | 14.704 | 22019.0 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 18.187 | 18.857 | 18.183 | 18.841 | 19913.1 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.827 | 11.466 | 11.923 | 11.461 | 11.919 | 3652.7 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 17.914 | 18.432 | 17.910 | 18.427 | 19913.1 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 26.044 | 29.686 | 26.036 | 29.678 | 38699.3 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 22.750 | 31.254 | 22.738 | 31.242 | 42699.3 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 16.389 | 23.339 | 16.385 | 23.333 | 45139.9 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 23.687 | 25.738 | 23.681 | 25.733 | 42699.3 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.933 | 14.725 | 19.160 | 14.721 | 19.155 | 8356.7 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 19.825 | 26.554 | 19.820 | 26.533 | 42699.3 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontSQ4FastScan`: ≤ ExactSIMD p50 in 9/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 28/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 0.990).
- `MaskSwitchedIVF`: ≤ ExactSIMD p50 in 12/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `MaskSwitchedIVF-FixedNprobe`: ≤ ExactSIMD p50 in 38/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 64/72 cells below 0.98 recall (worst 0.200).
- `MaskSwitchedIVF-AlwaysFastScan`: ≤ ExactSIMD p50 in 10/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 68001750 | 9266708 |
| `fp32_vectors` | 153600268 | 142258833 |
| `roaring_predicate_index` | 3973912 | 2691719 |
| `quant_sq4_fastscan_sidecar` | 19203820 | 14375475 |
| `mask_switched_ivf_index` | 40159358 | 29544823 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 157574180 | 144950552 | 0.711 | 0.957 | 1.026 | 1.019 |
| `UpfrontSQ4FastScan` | 176778000 | 159326027 | 0.798 | 1.051 | 1.151 | 1.120 |
| `BudgetQuantHNSW` | 225575930 | 154217260 | 1.018 | 1.018 | 1.469 | 1.084 |
| `MaskSwitchedIVF` | 197733538 | 174495375 | 0.892 | 1.152 | 1.287 | 1.227 |
| `MaskSwitchedIVF-FixedNprobe` | 197733538 | 174495375 | 0.892 | 1.152 | 1.287 | 1.227 |
| `MaskSwitchedIVF-AlwaysFastScan` | 197733538 | 174495375 | 0.892 | 1.152 | 1.287 | 1.227 |

## Scaling `hard_intrinsic` N=200000

HNSW build wall/CPU **217.52s / 217.45s**. MaskSwitched-IVF build wall/CPU **6.91s / 6.91s** (K=447).

## Dataset `hard_intrinsic`

Measured on **N=200000**, **D=384**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **217.52s**, build CPU **217.45s**. Sidecar build wall/CPU **0.66s / 0.66s**. Unfiltered Recall@10 = **0.9633**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.976`, `alpha_lat=0.127`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 7.947 | 9.071 | 7.942 | 9.066 | 7.980 | 23949.2 | 315012448 | 2.316 |
| `UpfrontSQ4FastScan` | 1.000 | 1.000 | 9.470 | 10.638 | 9.467 | 10.630 | 9.544 | 26359.6 | 353415520 | 2.599 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 6.119 | 6.929 | 6.115 | 6.925 | 6.186 | 26802.2 | 460612448 | 3.387 |
| `MaskSwitchedIVF` | 1.000 | 1.000 | 8.840 | 9.862 | 8.836 | 9.857 | 8.847 | 26359.6 | 397652064 | 2.924 |
| `MaskSwitchedIVF-FixedNprobe` | 0.693 | 0.210 | 5.040 | 5.751 | 5.037 | 5.744 | 5.102 | 3479.6 | 397652064 | 2.924 |
| `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.000 | 8.504 | 10.034 | 8.500 | 10.022 | 8.619 | 26359.6 | 397652064 | 2.924 |

Plain HNSW graph **136000000 bytes**, FP32 vectors **307200000 bytes**, 1-bit sidecar **9600000 bytes**, predicate index **7812448 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.044 | 0.082 | 0.044 | 0.081 | 109.0 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.084 | 0.115 | 0.083 | 0.114 | 218.1 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.062 | 0.047 | 0.062 | 109.0 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.244 | 0.324 | 0.243 | 0.323 | 218.1 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.240 | 0.120 | 0.178 | 0.120 | 0.178 | 19.6 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.385 | 0.463 | 0.384 | 0.462 | 218.1 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.070 | 0.115 | 0.069 | 0.114 | 211.5 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.126 | 0.286 | 0.125 | 0.285 | 422.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.066 | 0.149 | 0.065 | 0.148 | 211.5 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.353 | 0.469 | 0.352 | 0.467 | 422.9 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.340 | 0.141 | 0.196 | 0.140 | 0.195 | 38.3 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.593 | 0.702 | 0.592 | 0.700 | 422.9 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.317 | 0.485 | 0.315 | 0.482 | 1009.3 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.530 | 0.693 | 0.528 | 0.690 | 2018.7 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.300 | 0.499 | 0.298 | 0.496 | 1009.3 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 1.046 | 1.149 | 1.043 | 1.146 | 2018.7 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.550 | 0.320 | 0.429 | 0.319 | 0.427 | 182.3 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.536 | 1.935 | 1.533 | 1.931 | 2018.7 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.671 | 0.868 | 0.668 | 0.865 | 2010.6 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.114 | 1.183 | 1.112 | 1.181 | 4021.1 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.638 | 0.771 | 0.636 | 0.768 | 2010.6 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 1.879 | 2.176 | 1.876 | 2.172 | 4021.1 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.683 | 0.573 | 0.716 | 0.570 | 0.713 | 363.3 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.456 | 3.336 | 2.453 | 3.332 | 4021.1 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 4.671 | 4.992 | 4.668 | 4.987 | 10010.2 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 5.934 | 7.121 | 5.923 | 7.117 | 14010.2 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.737 | 5.145 | 4.733 | 5.141 | 15217.7 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 8.241 | 8.607 | 8.235 | 8.532 | 14010.2 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.973 | 3.418 | 3.754 | 3.415 | 3.749 | 1792.1 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 9.784 | 10.396 | 9.781 | 10.393 | 14010.2 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 7.932 | 8.369 | 7.928 | 8.365 | 20010.7 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 10.008 | 10.255 | 10.001 | 10.251 | 24010.7 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.993 | 7.709 | 7.904 | 7.701 | 7.901 | 26295.5 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 13.677 | 16.666 | 13.670 | 16.661 | 24010.7 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.983 | 5.819 | 6.198 | 5.816 | 6.194 | 3592.9 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 13.058 | 13.802 | 13.055 | 13.798 | 24010.7 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 17.015 | 23.463 | 17.011 | 23.458 | 50009.8 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 19.432 | 20.188 | 19.428 | 20.183 | 54009.8 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 13.397 | 14.299 | 13.393 | 14.294 | 56185.6 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 19.631 | 25.893 | 19.626 | 25.888 | 54009.8 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.990 | 11.072 | 15.889 | 11.063 | 15.883 | 8468.8 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 19.021 | 23.436 | 19.016 | 23.426 | 54009.8 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 38.872 | 43.678 | 38.864 | 43.667 | 100011.0 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 37.936 | 53.935 | 37.925 | 53.926 | 104011.0 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 20.035 | 28.142 | 20.026 | 28.136 | 105014.8 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 33.987 | 36.270 | 33.971 | 36.262 | 104011.0 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.997 | 18.470 | 24.107 | 18.458 | 24.102 | 12960.8 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 28.072 | 32.339 | 28.064 | 32.331 | 104011.0 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.045 | 0.067 | 0.044 | 0.066 | 97.1 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.083 | 0.196 | 0.082 | 0.194 | 194.3 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.129 | 0.047 | 0.128 | 97.1 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.251 | 0.360 | 0.250 | 0.359 | 194.3 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.210 | 0.128 | 0.208 | 0.127 | 0.207 | 18.7 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.375 | 0.431 | 0.373 | 0.430 | 194.3 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.073 | 0.116 | 0.072 | 0.115 | 219.8 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.128 | 0.267 | 0.127 | 0.266 | 439.7 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.069 | 0.149 | 0.069 | 0.147 | 219.8 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.388 | 0.455 | 0.387 | 0.454 | 439.7 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.270 | 0.149 | 0.199 | 0.148 | 0.198 | 40.5 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.611 | 0.750 | 0.610 | 0.748 | 439.7 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.334 | 0.408 | 0.330 | 0.406 | 1019.3 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.533 | 0.683 | 0.531 | 0.681 | 2038.6 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.311 | 0.372 | 0.309 | 0.362 | 1019.3 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 1.045 | 1.361 | 1.042 | 1.358 | 2038.6 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.593 | 0.339 | 0.422 | 0.337 | 0.419 | 185.6 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.706 | 2.066 | 1.703 | 2.063 | 2038.6 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.855 | 1.101 | 0.852 | 1.097 | 2017.8 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.389 | 1.603 | 1.386 | 1.600 | 4035.6 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.842 | 0.987 | 0.838 | 0.984 | 2017.8 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 2.427 | 2.728 | 2.424 | 2.725 | 4035.6 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.743 | 0.787 | 1.021 | 0.784 | 1.017 | 371.1 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.981 | 3.732 | 2.977 | 3.729 | 4035.6 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 5.596 | 6.963 | 5.593 | 6.959 | 10019.2 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 8.264 | 8.928 | 8.260 | 8.716 | 14019.2 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 6.586 | 6.879 | 6.579 | 6.808 | 15222.8 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 12.024 | 12.477 | 12.019 | 12.474 | 14019.2 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.960 | 3.857 | 4.926 | 3.853 | 4.923 | 1806.3 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 10.228 | 12.602 | 10.224 | 12.597 | 14019.2 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 8.372 | 10.451 | 8.368 | 10.448 | 20020.1 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 11.661 | 15.298 | 11.657 | 15.294 | 24020.1 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.997 | 11.264 | 12.485 | 11.254 | 12.481 | 26296.7 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 14.459 | 20.698 | 14.456 | 20.693 | 24020.1 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.970 | 6.347 | 6.837 | 6.343 | 6.833 | 3578.8 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 15.003 | 17.579 | 14.999 | 17.563 | 24020.1 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 19.958 | 20.588 | 19.951 | 20.581 | 50017.8 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 22.693 | 23.226 | 22.686 | 23.219 | 54017.8 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 15.294 | 16.511 | 15.283 | 16.504 | 55985.2 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 22.224 | 24.222 | 22.209 | 24.212 | 54017.8 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.980 | 12.178 | 14.952 | 12.174 | 14.802 | 8459.1 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 21.950 | 23.878 | 21.944 | 23.872 | 54017.8 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 32.084 | 40.365 | 32.075 | 40.355 | 100031.0 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 34.636 | 36.105 | 34.628 | 36.097 | 104031.0 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 18.919 | 23.784 | 18.900 | 23.776 | 104980.4 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 30.475 | 32.921 | 30.460 | 32.911 | 104031.0 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.990 | 15.290 | 20.386 | 15.286 | 20.379 | 13004.5 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 26.404 | 32.220 | 26.396 | 32.201 | 104031.0 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.091 | 0.281 | 0.091 | 0.279 | 95.7 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.117 | 0.164 | 0.117 | 0.163 | 191.4 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.093 | 0.182 | 0.093 | 0.181 | 95.7 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.244 | 0.430 | 0.243 | 0.428 | 191.4 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.250 | 0.172 | 0.292 | 0.172 | 0.289 | 16.9 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.408 | 0.561 | 0.406 | 0.559 | 191.4 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.167 | 0.219 | 0.166 | 0.218 | 202.7 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.208 | 0.249 | 0.208 | 0.248 | 405.3 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.171 | 0.227 | 0.170 | 0.226 | 202.7 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.357 | 0.477 | 0.356 | 0.476 | 405.3 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.297 | 0.246 | 0.294 | 0.245 | 0.293 | 33.1 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.555 | 0.693 | 0.554 | 0.691 | 405.3 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.821 | 1.072 | 0.818 | 1.069 | 1000.6 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.994 | 1.121 | 0.991 | 1.118 | 2001.3 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.828 | 1.139 | 0.826 | 1.136 | 1000.6 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 1.290 | 1.618 | 1.287 | 1.615 | 2001.3 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.450 | 0.866 | 0.980 | 0.863 | 0.978 | 168.5 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.807 | 2.647 | 1.804 | 2.642 | 2001.3 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 1.435 | 1.548 | 1.432 | 1.544 | 2000.8 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.754 | 2.457 | 1.751 | 2.452 | 4001.5 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.435 | 1.515 | 1.432 | 1.512 | 2000.8 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 2.175 | 2.855 | 2.172 | 2.851 | 4001.5 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.603 | 1.476 | 2.078 | 1.473 | 2.074 | 344.9 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.561 | 3.586 | 2.558 | 3.582 | 4001.5 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 6.774 | 7.160 | 6.771 | 7.155 | 10005.3 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 8.399 | 8.992 | 8.388 | 8.988 | 14005.3 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 7.515 | 7.939 | 7.512 | 7.935 | 15215.4 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 9.518 | 10.847 | 9.514 | 10.843 | 14005.3 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.927 | 6.406 | 6.905 | 6.374 | 6.889 | 1720.2 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 11.379 | 12.804 | 11.375 | 12.800 | 14005.3 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 10.041 | 10.839 | 10.037 | 10.835 | 20010.1 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 13.606 | 14.039 | 13.602 | 14.034 | 24010.1 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 1.000 | 10.993 | 11.431 | 10.990 | 11.427 | 26304.6 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 16.109 | 17.833 | 16.105 | 17.829 | 24010.1 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.977 | 9.794 | 10.269 | 9.791 | 10.266 | 3489.9 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 17.929 | 18.521 | 17.924 | 18.517 | 24010.1 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 16.357 | 19.021 | 16.353 | 19.017 | 50020.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 21.978 | 23.614 | 21.974 | 23.602 | 54020.0 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 15.314 | 16.489 | 15.311 | 16.483 | 56182.1 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 21.781 | 22.690 | 21.777 | 22.685 | 54020.0 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.983 | 14.431 | 17.259 | 14.426 | 17.254 | 8408.4 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 22.221 | 27.046 | 22.211 | 27.038 | 54020.0 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 37.067 | 40.923 | 36.924 | 40.910 | 100017.0 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 34.798 | 35.635 | 34.787 | 35.625 | 104017.0 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 20.242 | 21.631 | 20.231 | 21.626 | 105012.0 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 25.379 | 25.866 | 25.374 | 25.855 | 104017.0 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.993 | 16.855 | 18.482 | 16.851 | 18.474 | 12898.2 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 24.831 | 25.591 | 24.827 | 25.585 | 104017.0 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.041 | 0.178 | 0.041 | 0.177 | 100.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.071 | 0.148 | 0.071 | 0.147 | 200.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.046 | 0.117 | 0.045 | 0.116 | 100.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.178 | 0.273 | 0.177 | 0.272 | 200.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.217 | 0.113 | 0.168 | 0.113 | 0.167 | 14.2 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.264 | 0.356 | 0.263 | 0.355 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.056 | 0.076 | 0.055 | 0.075 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.100 | 0.155 | 0.099 | 0.154 | 400.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.061 | 0.091 | 0.061 | 0.090 | 200.0 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.256 | 0.401 | 0.255 | 0.398 | 400.0 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.277 | 0.143 | 0.288 | 0.142 | 0.286 | 31.5 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.394 | 0.553 | 0.393 | 0.551 | 400.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.254 | 0.345 | 0.252 | 0.343 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.433 | 0.539 | 0.431 | 0.537 | 2000.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.258 | 0.316 | 0.256 | 0.313 | 1000.0 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.755 | 1.034 | 0.752 | 1.031 | 2000.0 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.523 | 0.291 | 0.366 | 0.289 | 0.364 | 168.2 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.070 | 1.641 | 1.067 | 1.637 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.468 | 0.532 | 0.465 | 0.529 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.834 | 1.019 | 0.831 | 1.016 | 4000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.489 | 0.613 | 0.486 | 0.610 | 2000.0 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 1.290 | 1.779 | 1.288 | 1.776 | 4000.0 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.670 | 0.460 | 0.608 | 0.458 | 0.575 | 339.3 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.674 | 2.860 | 1.671 | 2.856 | 4000.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 2.068 | 2.809 | 2.065 | 2.805 | 10000.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.696 | 4.075 | 3.693 | 4.071 | 14000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 2.767 | 2.947 | 2.764 | 2.943 | 15206.0 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 4.845 | 6.390 | 4.837 | 6.386 | 14000.0 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.967 | 1.723 | 1.814 | 1.719 | 1.810 | 1793.3 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 4.711 | 7.475 | 4.707 | 7.472 | 14000.0 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 3.597 | 4.862 | 3.594 | 4.858 | 20000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 6.260 | 6.917 | 6.256 | 6.913 | 24000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 4.259 | 4.724 | 4.255 | 4.720 | 26283.7 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 8.128 | 10.213 | 8.124 | 10.209 | 24000.0 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.980 | 2.871 | 3.117 | 2.867 | 3.113 | 3627.7 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 6.350 | 9.628 | 6.347 | 9.625 | 24000.0 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 8.125 | 10.437 | 8.121 | 10.434 | 50000.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 13.591 | 14.310 | 13.588 | 14.307 | 54000.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 6.871 | 7.582 | 6.867 | 7.578 | 56106.0 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 9.130 | 12.761 | 9.121 | 12.758 | 54000.0 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.987 | 5.024 | 5.271 | 5.021 | 5.268 | 8481.4 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 9.531 | 12.135 | 9.528 | 12.124 | 54000.0 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 17.170 | 20.644 | 17.167 | 20.638 | 100000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 24.698 | 25.539 | 24.694 | 25.535 | 104000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 10.690 | 11.526 | 10.687 | 11.523 | 105007.2 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 14.411 | 16.644 | 14.408 | 16.640 | 104000.0 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.990 | 8.522 | 8.813 | 8.518 | 8.767 | 12975.6 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 13.398 | 15.483 | 13.395 | 15.479 | 104000.0 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.049 | 0.059 | 0.048 | 0.055 | 100.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.084 | 0.097 | 0.083 | 0.096 | 200.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.053 | 0.060 | 0.052 | 0.059 | 100.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.233 | 0.335 | 0.232 | 0.334 | 200.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.303 | 0.123 | 0.213 | 0.122 | 0.209 | 19.2 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.353 | 0.471 | 0.352 | 0.470 | 200.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.068 | 0.218 | 0.068 | 0.217 | 200.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.120 | 0.131 | 0.119 | 0.130 | 400.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.071 | 0.152 | 0.071 | 0.151 | 200.0 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.331 | 0.430 | 0.330 | 0.428 | 400.0 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.370 | 0.146 | 0.231 | 0.145 | 0.230 | 36.7 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.534 | 0.586 | 0.532 | 0.585 | 400.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.282 | 0.301 | 0.280 | 0.299 | 1000.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.467 | 0.586 | 0.465 | 0.584 | 2000.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.266 | 0.357 | 0.264 | 0.354 | 1000.0 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.910 | 1.022 | 0.903 | 1.019 | 2000.0 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.603 | 0.302 | 0.337 | 0.300 | 0.335 | 181.6 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.121 | 1.662 | 1.119 | 1.656 | 2000.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.557 | 0.592 | 0.554 | 0.589 | 2000.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.896 | 0.940 | 0.893 | 0.938 | 4000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.505 | 0.618 | 0.502 | 0.616 | 2000.0 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 1.467 | 1.705 | 1.465 | 1.702 | 4000.0 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.780 | 0.460 | 0.511 | 0.458 | 0.509 | 363.2 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.675 | 2.649 | 1.673 | 2.646 | 4000.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 2.530 | 2.818 | 2.528 | 2.815 | 10000.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 4.071 | 4.279 | 4.067 | 4.203 | 14000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 2.867 | 3.045 | 2.864 | 3.042 | 15198.1 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 5.751 | 6.208 | 5.748 | 6.205 | 14000.0 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.967 | 1.830 | 1.983 | 1.827 | 1.980 | 1800.7 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 4.879 | 7.672 | 4.870 | 7.668 | 14000.0 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 4.783 | 5.340 | 4.779 | 5.335 | 20000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 7.037 | 7.550 | 7.033 | 7.545 | 24000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.997 | 4.464 | 4.733 | 4.461 | 4.726 | 26259.1 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 8.992 | 9.996 | 8.989 | 9.993 | 24000.0 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.980 | 2.950 | 3.238 | 2.947 | 3.235 | 3589.1 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 6.406 | 9.172 | 6.402 | 9.168 | 24000.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 9.117 | 11.409 | 9.114 | 11.406 | 50000.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 13.626 | 14.371 | 13.620 | 14.366 | 54000.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 6.867 | 7.767 | 6.863 | 7.763 | 56092.4 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 9.885 | 12.947 | 9.882 | 12.943 | 54000.0 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.983 | 5.160 | 5.936 | 5.156 | 5.931 | 8434.3 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 9.389 | 11.914 | 9.385 | 11.909 | 54000.0 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 18.799 | 21.138 | 18.795 | 21.130 | 100000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 25.445 | 25.694 | 25.442 | 25.691 | 104000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 11.242 | 11.655 | 11.237 | 11.651 | 104907.4 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 16.719 | 17.013 | 16.717 | 17.010 | 104000.0 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.997 | 8.884 | 9.325 | 8.880 | 9.314 | 12999.4 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 18.232 | 23.974 | 18.227 | 23.966 | 104000.0 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.074 | 0.099 | 0.073 | 0.095 | 100.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.122 | 0.345 | 0.121 | 0.342 | 200.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.090 | 0.229 | 0.089 | 0.227 | 100.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.328 | 0.445 | 0.326 | 0.443 | 200.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.217 | 0.197 | 0.318 | 0.196 | 0.316 | 16.3 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.425 | 0.507 | 0.423 | 0.505 | 200.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.103 | 0.156 | 0.102 | 0.153 | 200.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.187 | 0.222 | 0.185 | 0.219 | 400.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.090 | 0.150 | 0.089 | 0.149 | 200.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.273 | 0.492 | 0.272 | 0.490 | 400.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.297 | 0.138 | 0.158 | 0.137 | 0.158 | 37.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.522 | 0.678 | 0.521 | 0.675 | 400.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.338 | 0.551 | 0.335 | 0.548 | 1000.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.630 | 0.781 | 0.623 | 0.777 | 2000.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.364 | 0.491 | 0.361 | 0.487 | 1000.0 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.740 | 1.175 | 0.737 | 1.172 | 2000.0 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.423 | 0.287 | 0.416 | 0.285 | 0.415 | 174.1 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.927 | 1.543 | 0.925 | 1.540 | 2000.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.458 | 0.631 | 0.455 | 0.629 | 2000.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.818 | 0.922 | 0.815 | 0.919 | 4000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.466 | 0.518 | 0.463 | 0.515 | 2000.0 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 1.205 | 1.735 | 1.202 | 1.732 | 4000.0 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.543 | 0.453 | 0.666 | 0.451 | 0.662 | 343.9 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.694 | 2.621 | 1.692 | 2.617 | 4000.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.266 | 3.401 | 2.263 | 3.397 | 10000.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 3.762 | 4.160 | 3.759 | 4.157 | 14000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.997 | 2.772 | 3.071 | 2.769 | 3.068 | 15214.3 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 4.860 | 6.325 | 4.857 | 6.321 | 14000.0 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.780 | 1.780 | 1.929 | 1.777 | 1.927 | 1724.9 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 4.959 | 7.204 | 4.955 | 7.200 | 14000.0 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 5.953 | 7.451 | 5.949 | 7.432 | 20000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 10.916 | 11.920 | 10.912 | 11.913 | 24000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.990 | 7.090 | 7.463 | 7.086 | 7.458 | 26305.5 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 13.551 | 14.269 | 13.546 | 14.255 | 24000.0 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.880 | 2.938 | 3.291 | 2.935 | 3.288 | 3497.3 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 9.836 | 10.273 | 9.833 | 10.270 | 24000.0 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 12.582 | 13.378 | 12.577 | 13.374 | 50000.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 15.016 | 15.361 | 15.007 | 15.357 | 54000.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 1.000 | 8.813 | 9.848 | 8.805 | 9.844 | 57249.5 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 13.693 | 14.303 | 13.684 | 14.299 | 54000.0 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.963 | 5.636 | 6.281 | 5.632 | 6.277 | 8332.8 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 13.601 | 14.368 | 13.597 | 14.364 | 54000.0 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 24.810 | 31.875 | 24.804 | 31.863 | 100000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 25.986 | 26.290 | 25.982 | 26.284 | 104000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 12.016 | 13.517 | 12.013 | 13.512 | 105197.4 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 22.110 | 22.643 | 22.104 | 22.636 | 104000.0 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.990 | 9.130 | 9.429 | 9.127 | 9.426 | 12927.9 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 16.835 | 17.161 | 16.826 | 17.157 | 104000.0 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.067 | 0.089 | 0.066 | 0.086 | 115.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.096 | 0.218 | 0.095 | 0.217 | 230.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.069 | 0.151 | 0.069 | 0.150 | 115.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.215 | 0.457 | 0.214 | 0.455 | 230.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.273 | 0.138 | 0.154 | 0.137 | 0.153 | 18.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.297 | 0.375 | 0.296 | 0.373 | 230.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.101 | 0.149 | 0.100 | 0.147 | 227.1 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.149 | 0.220 | 0.148 | 0.219 | 454.2 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.127 | 0.144 | 0.126 | 0.143 | 227.1 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.286 | 0.448 | 0.285 | 0.445 | 454.2 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.277 | 0.182 | 0.433 | 0.180 | 0.419 | 36.9 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.476 | 1.214 | 0.475 | 0.681 | 454.2 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.448 | 0.564 | 0.445 | 0.561 | 999.7 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.628 | 0.842 | 0.626 | 0.839 | 1999.4 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.454 | 0.514 | 0.452 | 0.512 | 999.7 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.925 | 1.341 | 0.922 | 1.338 | 1999.4 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.590 | 0.458 | 0.565 | 0.456 | 0.563 | 173.3 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.249 | 2.084 | 1.246 | 2.080 | 1999.4 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.770 | 0.996 | 0.766 | 0.992 | 1830.6 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.068 | 1.186 | 1.066 | 1.181 | 3661.3 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.782 | 0.851 | 0.779 | 0.848 | 1830.6 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 1.458 | 1.966 | 1.455 | 1.962 | 3661.3 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.700 | 0.782 | 1.121 | 0.780 | 1.115 | 306.9 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.835 | 3.124 | 1.832 | 3.120 | 3661.3 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 4.004 | 4.111 | 4.000 | 4.105 | 8719.4 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 5.459 | 5.823 | 5.456 | 5.819 | 12719.4 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.712 | 5.046 | 4.709 | 5.043 | 13778.5 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 6.468 | 7.684 | 6.464 | 7.680 | 12719.4 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.927 | 3.739 | 3.941 | 3.736 | 3.938 | 1575.5 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 6.999 | 10.900 | 6.995 | 10.896 | 12719.4 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 8.457 | 9.698 | 8.453 | 9.694 | 17716.7 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 11.644 | 12.521 | 11.640 | 12.517 | 21716.7 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.997 | 9.191 | 12.320 | 9.187 | 12.315 | 23768.3 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 12.570 | 17.234 | 12.566 | 17.230 | 21716.7 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.967 | 7.613 | 10.465 | 7.609 | 10.460 | 3233.1 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 11.157 | 15.480 | 11.153 | 15.476 | 21716.7 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 14.534 | 15.458 | 14.530 | 15.447 | 30472.3 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 18.667 | 19.708 | 18.663 | 19.704 | 34472.3 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 1.000 | 15.175 | 15.831 | 15.171 | 15.828 | 37671.3 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 21.808 | 22.934 | 21.804 | 22.930 | 34472.3 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.973 | 12.621 | 13.022 | 12.617 | 13.018 | 5539.1 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 19.626 | 21.731 | 19.623 | 21.728 | 34472.3 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 28.753 | 30.871 | 28.748 | 30.867 | 68747.6 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 33.037 | 38.312 | 33.019 | 38.305 | 72747.6 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 22.658 | 23.629 | 22.649 | 23.624 | 74246.9 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 28.687 | 29.120 | 28.657 | 29.113 | 72747.6 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.983 | 20.445 | 20.849 | 20.442 | 20.836 | 10174.0 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 27.155 | 30.164 | 27.153 | 30.152 | 72747.6 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.116 | 0.306 | 0.115 | 0.304 | 130.3 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.153 | 0.312 | 0.152 | 0.310 | 260.5 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.118 | 0.218 | 0.117 | 0.216 | 130.3 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.305 | 0.559 | 0.304 | 0.557 | 260.5 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.243 | 0.190 | 0.270 | 0.189 | 0.269 | 24.5 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.443 | 0.885 | 0.441 | 0.883 | 260.5 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.187 | 0.302 | 0.187 | 0.302 | 219.6 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.245 | 0.316 | 0.245 | 0.315 | 439.1 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.190 | 0.221 | 0.189 | 0.220 | 219.6 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.438 | 0.572 | 0.437 | 0.571 | 439.1 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.260 | 0.268 | 0.365 | 0.267 | 0.364 | 39.6 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.696 | 0.825 | 0.695 | 0.824 | 439.1 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.907 | 0.986 | 0.904 | 0.983 | 926.1 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 1.062 | 1.172 | 1.060 | 1.170 | 1852.3 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.864 | 0.984 | 0.861 | 0.982 | 926.1 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 1.469 | 1.633 | 1.467 | 1.631 | 1852.3 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.480 | 0.887 | 0.966 | 0.885 | 0.965 | 166.4 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.812 | 2.409 | 1.810 | 2.407 | 1852.3 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 1.852 | 2.088 | 1.850 | 2.085 | 1856.9 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 2.141 | 2.367 | 2.138 | 2.364 | 3713.9 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 1.762 | 1.911 | 1.759 | 1.909 | 1856.9 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 2.676 | 3.139 | 2.673 | 3.136 | 3713.9 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.630 | 1.708 | 1.817 | 1.706 | 1.815 | 328.7 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.049 | 4.392 | 3.047 | 4.389 | 3713.9 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 7.980 | 8.476 | 7.977 | 8.473 | 11301.3 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 9.740 | 10.313 | 9.736 | 10.310 | 15301.3 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 8.750 | 9.205 | 8.746 | 9.201 | 16656.4 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 11.482 | 12.596 | 11.478 | 12.592 | 15301.3 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.947 | 7.315 | 7.684 | 7.312 | 7.681 | 2035.9 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 10.849 | 14.484 | 10.845 | 14.480 | 15301.3 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 13.770 | 14.839 | 13.766 | 14.835 | 28061.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 16.886 | 17.981 | 16.881 | 17.977 | 32061.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 14.283 | 15.127 | 14.246 | 15.123 | 35082.3 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 17.475 | 20.992 | 17.472 | 20.979 | 32061.2 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.980 | 11.931 | 12.341 | 11.927 | 12.337 | 5065.3 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 16.354 | 19.765 | 16.350 | 19.761 | 32061.2 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 41.994 | 45.050 | 41.982 | 45.012 | 118493.3 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 45.878 | 47.356 | 45.868 | 47.352 | 122493.3 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 28.636 | 29.425 | 28.632 | 29.421 | 123272.3 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 35.467 | 36.099 | 35.462 | 36.095 | 122493.3 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.997 | 25.957 | 26.929 | 25.950 | 26.917 | 14695.4 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 34.868 | 36.034 | 34.864 | 36.030 | 122493.3 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 64.023 | 67.293 | 64.017 | 67.275 | 197240.5 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 67.822 | 94.945 | 67.812 | 94.928 | 201240.5 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.997 | 40.898 | 57.193 | 40.892 | 57.171 | 201346.5 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 45.899 | 49.308 | 45.893 | 49.290 | 201240.5 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 34.781 | 41.943 | 34.777 | 41.934 | 21772.0 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 42.231 | 44.387 | 42.219 | 44.382 | 201240.5 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.067 | 0.209 | 0.067 | 0.208 | 101.1 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.095 | 0.195 | 0.094 | 0.194 | 202.3 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.071 | 0.084 | 0.070 | 0.083 | 101.1 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.207 | 0.274 | 0.206 | 0.273 | 202.3 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 0.230 | 0.141 | 0.157 | 0.140 | 0.155 | 16.7 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.285 | 0.368 | 0.284 | 0.367 | 202.3 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.108 | 0.128 | 0.107 | 0.127 | 227.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.149 | 0.177 | 0.148 | 0.176 | 454.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.105 | 0.203 | 0.105 | 0.202 | 227.0 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.304 | 0.424 | 0.303 | 0.423 | 454.0 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.297 | 0.177 | 0.261 | 0.176 | 0.260 | 43.4 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.417 | 0.594 | 0.415 | 0.593 | 454.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.433 | 0.512 | 0.430 | 0.510 | 964.1 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.600 | 0.780 | 0.598 | 0.778 | 1928.2 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.437 | 0.543 | 0.433 | 0.541 | 964.1 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.905 | 1.145 | 0.903 | 1.142 | 1928.2 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.417 | 0.468 | 0.583 | 0.466 | 0.582 | 166.7 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.083 | 1.659 | 1.081 | 1.655 | 1928.2 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.881 | 1.094 | 0.878 | 1.091 | 2052.2 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 1.258 | 1.425 | 1.255 | 1.422 | 4104.3 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.904 | 0.967 | 0.901 | 0.963 | 2052.2 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 1.686 | 2.296 | 1.683 | 2.293 | 4104.3 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.530 | 0.854 | 0.931 | 0.851 | 0.929 | 355.3 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.930 | 3.102 | 1.928 | 3.099 | 4104.3 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 4.604 | 5.020 | 4.601 | 5.017 | 8913.1 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 6.020 | 6.735 | 6.017 | 6.732 | 12913.1 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 4.811 | 5.609 | 4.808 | 5.605 | 13474.2 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 7.824 | 8.808 | 7.821 | 8.804 | 12913.1 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.777 | 4.368 | 4.666 | 4.365 | 4.663 | 1529.3 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 7.745 | 9.703 | 7.742 | 9.699 | 12913.1 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 7.967 | 9.406 | 7.964 | 9.402 | 17514.3 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 10.801 | 12.823 | 10.798 | 12.819 | 21514.3 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.990 | 8.780 | 9.397 | 8.777 | 9.393 | 23559.5 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 11.945 | 13.245 | 11.942 | 13.241 | 21514.3 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.863 | 7.198 | 7.722 | 7.195 | 7.718 | 3048.1 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 10.552 | 13.026 | 10.549 | 13.023 | 21514.3 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 13.199 | 15.359 | 13.196 | 15.355 | 31551.5 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 17.045 | 17.745 | 17.042 | 17.725 | 35551.5 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.997 | 13.920 | 14.369 | 13.917 | 14.365 | 38735.7 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 18.712 | 19.321 | 18.709 | 19.317 | 35551.5 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.940 | 11.221 | 11.563 | 11.219 | 11.558 | 5539.3 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 15.050 | 17.644 | 15.047 | 17.641 | 35551.5 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 32.770 | 37.602 | 32.757 | 37.593 | 75888.0 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 35.959 | 39.780 | 35.950 | 39.772 | 79888.0 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 1.000 | 22.545 | 24.568 | 22.535 | 24.561 | 81686.1 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 28.007 | 28.554 | 27.999 | 28.545 | 79888.0 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.990 | 20.646 | 23.630 | 20.641 | 23.623 | 10774.7 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 31.459 | 34.369 | 31.454 | 34.361 | 79888.0 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontSQ4FastScan`: ≤ ExactSIMD p50 in 2/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 31/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 0.990).
- `MaskSwitchedIVF`: ≤ ExactSIMD p50 in 10/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `MaskSwitchedIVF-FixedNprobe`: ≤ ExactSIMD p50 in 45/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 53/72 cells below 0.98 recall (worst 0.210).
- `MaskSwitchedIVF-AlwaysFastScan`: ≤ ExactSIMD p50 in 10/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 136001750 | 19218146 |
| `fp32_vectors` | 307200268 | 284519600 |
| `roaring_predicate_index` | 7838916 | 5287397 |
| `quant_sq4_fastscan_sidecar` | 38403820 | 28377538 |
| `mask_switched_ivf_index` | 79603466 | 58045058 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 315039184 | 289806997 | 0.711 | 0.954 | 1.026 | 1.019 |
| `UpfrontSQ4FastScan` | 353443004 | 318184535 | 0.797 | 1.048 | 1.151 | 1.118 |
| `BudgetQuantHNSW` | 451040934 | 309025143 | 1.018 | 1.017 | 1.468 | 1.086 |
| `MaskSwitchedIVF` | 394642650 | 347852055 | 0.890 | 1.145 | 1.285 | 1.223 |
| `MaskSwitchedIVF-FixedNprobe` | 394642650 | 347852055 | 0.890 | 1.145 | 1.285 | 1.223 |
| `MaskSwitchedIVF-AlwaysFastScan` | 394642650 | 347852055 | 0.890 | 1.145 | 1.285 | 1.223 |

## Public `glove-100-angular`

## Dataset `glove-100-angular`

Public source **glove-100-angular** from `https://ann-benchmarks.com/glove-100-angular.hdf5` (SHA-256 `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`). Deterministic subset **N=50000**, **D=100**, **Q=50**, unit-normalized.

Measured on **N=50000**, **D=100**, **Q=50** `glove-100-angular` vectors. HNSW `M=16`, `efConstruction=200`, `efSearch=100`.

Build wall **22.79s**, build CPU **22.75s**. Sidecar build wall/CPU **0.03s / 0.14s**. Unfiltered Recall@10 = **0.9180**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.944`, `alpha_lat=0.129`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 1.151 | 1.469 | 1.149 | 1.550 | 1.178 | 5972.7 | 22000128 | 0.647 |
| `UpfrontSQ4FastScan` | 1.000 | 1.000 | 1.588 | 1.902 | 1.585 | 1.900 | 1.604 | 7885.8 | 24501728 | 0.721 |
| `BudgetQuantHNSW` | 0.999 | 0.990 | 1.432 | 1.801 | 1.430 | 1.876 | 1.461 | 7581.9 | 56800128 | 1.671 |
| `MaskSwitchedIVF` | 1.000 | 1.000 | 1.562 | 2.067 | 1.560 | 2.169 | 1.611 | 7885.8 | 28115784 | 0.827 |
| `MaskSwitchedIVF-FixedNprobe` | 0.683 | 0.250 | 1.122 | 1.462 | 1.120 | 1.458 | 1.141 | 1030.0 | 28115784 | 0.827 |
| `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.000 | 1.511 | 1.900 | 1.509 | 1.897 | 1.540 | 7885.8 | 28115784 | 0.827 |

Plain HNSW graph **34000000 bytes**, FP32 vectors **20000000 bytes**, 1-bit sidecar **800000 bytes**, predicate index **2000128 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.027 | 0.053 | 0.026 | 6.162 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.026 | 0.095 | 0.025 | 0.094 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.026 | 0.078 | 0.026 | 0.077 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.028 | 0.185 | 0.027 | 6.313 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.026 | 0.096 | 0.025 | 0.096 | 29.7 |
| `equality` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.026 | 0.113 | 0.026 | 0.113 | 29.7 |
| `equality` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.030 | 0.116 | 0.030 | 0.115 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.029 | 0.130 | 0.028 | 0.129 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.029 | 0.120 | 0.029 | 0.120 | 55.6 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.029 | 0.122 | 0.029 | 0.122 | 56.9 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.982 | 0.030 | 0.134 | 0.029 | 0.133 | 54.3 |
| `equality` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.030 | 0.305 | 0.029 | 0.303 | 56.9 |
| `equality` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.069 | 0.128 | 0.068 | 0.126 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.095 | 0.191 | 0.094 | 0.190 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.060 | 0.167 | 0.060 | 0.166 | 255.0 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.178 | 0.241 | 0.177 | 0.240 | 510.0 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.382 | 0.082 | 0.172 | 0.081 | 0.171 | 44.2 |
| `equality` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.203 | 0.411 | 0.202 | 0.410 | 510.0 |
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.108 | 0.217 | 0.107 | 0.216 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.156 | 0.242 | 0.155 | 0.241 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.098 | 0.207 | 0.097 | 0.206 | 505.5 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.248 | 0.350 | 0.247 | 0.349 | 1011.0 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.462 | 0.117 | 0.233 | 0.116 | 0.232 | 88.6 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.289 | 0.423 | 0.289 | 0.422 | 1011.0 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.669 | 1.063 | 0.667 | 1.059 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.809 | 0.950 | 0.808 | 0.948 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.644 | 0.790 | 0.643 | 0.787 | 2504.8 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 1.009 | 1.717 | 1.007 | 1.699 | 5009.6 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.634 | 0.769 | 1.041 | 0.766 | 1.039 | 428.8 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.076 | 1.476 | 1.074 | 1.472 | 5009.6 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.451 | 1.899 | 1.447 | 1.853 | 5004.8 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.871 | 2.486 | 1.861 | 2.483 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 1.000 | 1.605 | 2.070 | 1.603 | 2.067 | 7507.0 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 1.998 | 2.541 | 1.995 | 2.538 | 9004.8 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.668 | 1.241 | 1.763 | 1.238 | 1.760 | 866.0 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.898 | 2.797 | 1.895 | 2.793 | 9004.8 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 2.045 | 3.108 | 2.043 | 3.105 | 12504.6 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.398 | 4.960 | 3.395 | 4.956 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.998 | 4.524 | 4.783 | 4.521 | 4.779 | 17736.8 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 3.047 | 5.295 | 3.044 | 5.292 | 16504.6 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.718 | 1.874 | 2.159 | 1.869 | 2.156 | 2141.2 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.021 | 3.509 | 3.013 | 3.506 | 16504.6 |
| `equality` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 3.243 | 4.747 | 3.239 | 4.743 | 25004.5 |
| `equality` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 6.630 | 8.531 | 6.625 | 8.527 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 4.242 | 5.983 | 4.239 | 5.972 | 30615.4 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 4.638 | 6.155 | 4.634 | 6.151 | 29004.5 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.766 | 3.072 | 4.596 | 3.069 | 4.593 | 4277.0 |
| `equality` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 4.427 | 6.253 | 4.424 | 6.250 | 29004.5 |
| `equality` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.024 | 0.101 | 0.023 | 0.097 | 20.8 |
| `equality` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.022 | 0.072 | 0.022 | 0.072 | 20.8 |
| `equality` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.038 | 0.156 | 0.037 | 6.274 | 20.8 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.026 | 0.075 | 0.025 | 1.692 | 20.8 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.025 | 0.082 | 0.024 | 0.081 | 20.8 |
| `equality` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.025 | 0.113 | 0.025 | 0.112 | 20.8 |
| `equality` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.046 | 0.148 | 0.045 | 0.147 | 51.5 |
| `equality` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.111 | 0.026 | 0.110 | 51.5 |
| `equality` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.028 | 0.120 | 0.028 | 0.119 | 51.5 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.029 | 0.033 | 0.028 | 0.032 | 51.5 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.028 | 0.032 | 0.028 | 0.032 | 51.5 |
| `equality` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.029 | 0.043 | 0.028 | 0.042 | 51.5 |
| `equality` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.059 | 0.150 | 0.058 | 0.150 | 258.5 |
| `equality` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.087 | 0.159 | 0.086 | 0.158 | 517.1 |
| `equality` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.062 | 0.136 | 0.061 | 0.135 | 258.5 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.164 | 0.392 | 0.164 | 0.345 | 517.1 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.406 | 0.080 | 0.104 | 0.079 | 0.104 | 48.8 |
| `equality` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.182 | 0.277 | 0.181 | 0.276 | 517.1 |
| `equality` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.095 | 0.122 | 0.095 | 0.121 | 509.3 |
| `equality` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.142 | 0.175 | 0.141 | 0.174 | 1018.6 |
| `equality` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.091 | 0.106 | 0.091 | 0.105 | 509.3 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.230 | 0.377 | 0.229 | 0.376 | 1018.6 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.452 | 0.112 | 0.176 | 0.112 | 0.175 | 93.3 |
| `equality` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.265 | 0.391 | 0.264 | 0.389 | 1018.6 |
| `equality` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.544 | 0.661 | 0.542 | 0.659 | 2508.8 |
| `equality` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.836 | 1.084 | 0.833 | 1.080 | 5017.7 |
| `equality` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.756 | 0.927 | 0.754 | 0.925 | 2508.8 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 1.098 | 1.708 | 1.096 | 1.703 | 5017.7 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.600 | 0.750 | 1.062 | 0.748 | 1.060 | 456.3 |
| `equality` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.437 | 1.666 | 1.434 | 1.663 | 5017.7 |
| `equality` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 1.237 | 1.395 | 1.234 | 1.392 | 5008.5 |
| `equality` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.579 | 1.854 | 1.576 | 1.851 | 9008.5 |
| `equality` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.994 | 1.878 | 2.219 | 1.875 | 2.215 | 7512.4 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 2.456 | 2.940 | 2.453 | 2.936 | 9008.5 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.646 | 1.156 | 1.487 | 1.154 | 1.485 | 904.4 |
| `equality` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.728 | 1.952 | 1.725 | 1.950 | 9008.5 |
| `equality` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 2.301 | 2.474 | 2.298 | 2.469 | 12509.2 |
| `equality` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.258 | 3.533 | 3.255 | 3.530 | 16509.2 |
| `equality` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.996 | 3.020 | 3.162 | 3.017 | 3.159 | 17696.9 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 3.116 | 3.380 | 3.113 | 3.377 | 16509.2 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.686 | 2.166 | 2.322 | 2.163 | 2.319 | 2263.7 |
| `equality` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.101 | 3.295 | 3.097 | 3.292 | 16509.2 |
| `equality` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 3.045 | 4.948 | 3.042 | 4.944 | 25012.4 |
| `equality` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 4.736 | 5.944 | 4.732 | 5.940 | 29012.4 |
| `equality` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 4.005 | 5.144 | 4.002 | 5.139 | 30545.4 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 3.955 | 5.302 | 3.949 | 5.290 | 29012.4 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.750 | 2.746 | 3.676 | 2.743 | 3.672 | 4438.5 |
| `equality` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.962 | 5.473 | 3.958 | 5.470 | 29012.4 |
| `equality` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.033 | 0.170 | 0.033 | 0.169 | 21.9 |
| `equality` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.029 | 0.083 | 0.028 | 0.082 | 21.9 |
| `equality` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.213 | 0.034 | 0.212 | 21.9 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.037 | 0.074 | 0.036 | 0.073 | 21.9 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.035 | 0.094 | 0.035 | 0.093 | 21.9 |
| `equality` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.035 | 0.073 | 0.034 | 0.072 | 21.9 |
| `equality` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.046 | 0.105 | 0.045 | 0.102 | 49.3 |
| `equality` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.044 | 0.065 | 0.044 | 0.063 | 49.3 |
| `equality` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.100 | 0.048 | 0.099 | 49.3 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.048 | 0.114 | 0.048 | 0.114 | 49.3 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.049 | 0.159 | 0.049 | 0.158 | 49.3 |
| `equality` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.049 | 0.101 | 0.049 | 0.100 | 49.3 |
| `equality` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.177 | 0.206 | 0.177 | 0.206 | 250.0 |
| `equality` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.190 | 0.340 | 0.189 | 0.338 | 500.0 |
| `equality` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.179 | 0.296 | 0.178 | 0.294 | 250.0 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.241 | 0.505 | 0.240 | 0.502 | 500.0 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.388 | 0.203 | 0.381 | 0.202 | 0.380 | 43.1 |
| `equality` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.286 | 0.404 | 0.285 | 0.402 | 500.0 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.353 | 0.625 | 0.352 | 0.623 | 500.6 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.373 | 0.627 | 0.371 | 0.626 | 1001.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.352 | 0.477 | 0.352 | 0.476 | 500.6 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.442 | 0.718 | 0.441 | 0.717 | 1001.2 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.440 | 0.370 | 0.599 | 0.369 | 0.597 | 83.1 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.534 | 0.756 | 0.533 | 0.754 | 1001.2 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 1.372 | 1.605 | 1.370 | 1.603 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.507 | 1.805 | 1.503 | 1.802 | 5004.7 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.392 | 1.702 | 1.390 | 1.700 | 2502.4 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 1.692 | 2.366 | 1.690 | 2.364 | 5004.7 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.578 | 1.391 | 1.700 | 1.390 | 1.698 | 412.6 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.720 | 2.388 | 1.718 | 2.386 | 5004.7 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 2.270 | 2.561 | 2.267 | 2.559 | 5004.7 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.615 | 2.921 | 2.612 | 2.918 | 9004.7 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.996 | 2.497 | 2.673 | 2.494 | 2.662 | 7506.8 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 2.796 | 3.089 | 2.793 | 3.085 | 9004.7 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.662 | 2.195 | 2.393 | 2.193 | 2.391 | 842.8 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.764 | 3.017 | 2.758 | 3.014 | 9004.7 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 4.803 | 5.524 | 4.800 | 5.518 | 12509.7 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 6.175 | 6.956 | 6.161 | 6.953 | 16509.7 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.998 | 5.827 | 6.888 | 5.823 | 6.883 | 17752.9 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 5.430 | 7.500 | 5.427 | 7.496 | 16509.7 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.696 | 4.662 | 5.637 | 4.659 | 5.633 | 2134.6 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 4.102 | 4.510 | 4.098 | 4.506 | 16509.7 |
| `equality` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 3.786 | 4.784 | 3.777 | 4.780 | 25019.1 |
| `equality` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 5.391 | 6.131 | 5.388 | 6.128 | 29019.1 |
| `equality` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.996 | 5.468 | 9.876 | 5.464 | 9.871 | 30670.3 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 6.547 | 9.288 | 6.541 | 9.283 | 29019.1 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.736 | 3.508 | 4.100 | 3.505 | 4.097 | 4263.0 |
| `equality` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 4.801 | 5.358 | 4.797 | 5.354 | 29019.1 |
| `range` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.028 | 0.093 | 0.028 | 0.093 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.026 | 0.084 | 0.025 | 0.084 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.029 | 0.081 | 0.028 | 0.081 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.030 | 0.180 | 0.030 | 0.179 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.030 | 0.126 | 0.029 | 0.125 | 25.0 |
| `range` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.029 | 0.083 | 0.028 | 0.082 | 25.0 |
| `range` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.029 | 0.093 | 0.029 | 0.091 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.029 | 0.035 | 0.029 | 0.034 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.031 | 0.046 | 0.031 | 0.045 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.033 | 0.088 | 0.032 | 0.087 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.033 | 0.118 | 0.032 | 0.117 | 50.0 |
| `range` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.032 | 0.113 | 0.032 | 0.112 | 50.0 |
| `range` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.050 | 0.108 | 0.049 | 0.106 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.062 | 0.089 | 0.061 | 0.089 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.053 | 0.065 | 0.052 | 0.064 | 250.0 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.113 | 0.335 | 0.112 | 0.333 | 500.0 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.406 | 0.072 | 0.127 | 0.072 | 0.126 | 47.3 |
| `range` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.159 | 0.350 | 0.158 | 0.348 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.080 | 0.097 | 0.079 | 0.095 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.103 | 0.230 | 0.102 | 0.227 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.084 | 0.127 | 0.084 | 0.126 | 500.0 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.217 | 0.362 | 0.215 | 0.360 | 1000.0 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.472 | 0.116 | 0.218 | 0.115 | 0.217 | 89.3 |
| `range` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.253 | 0.449 | 0.252 | 0.447 | 1000.0 |
| `range` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.369 | 0.522 | 0.367 | 0.511 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.492 | 0.657 | 0.490 | 0.653 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.391 | 0.529 | 0.390 | 0.526 | 2500.0 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 0.687 | 0.975 | 0.685 | 0.973 | 5000.0 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.622 | 0.378 | 0.506 | 0.376 | 0.504 | 430.9 |
| `range` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.709 | 0.950 | 0.707 | 0.948 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 0.716 | 0.901 | 0.713 | 0.898 | 5000.0 |
| `range` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.087 | 1.372 | 1.084 | 1.368 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.990 | 0.966 | 1.214 | 0.963 | 1.196 | 7500.0 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 1.308 | 1.841 | 1.305 | 1.838 | 9000.0 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.686 | 0.682 | 0.825 | 0.680 | 0.822 | 858.7 |
| `range` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.258 | 1.634 | 1.255 | 1.630 | 9000.0 |
| `range` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 1.263 | 1.484 | 1.260 | 1.481 | 12500.0 |
| `range` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 2.216 | 2.617 | 2.212 | 2.614 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.994 | 1.997 | 2.240 | 1.994 | 2.236 | 17726.9 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 2.071 | 2.383 | 2.068 | 2.380 | 16500.0 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.690 | 1.100 | 1.350 | 1.098 | 1.347 | 2132.5 |
| `range` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.046 | 3.070 | 2.043 | 3.061 | 16500.0 |
| `range` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 2.080 | 2.300 | 2.078 | 2.297 | 25000.0 |
| `range` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 3.638 | 3.869 | 3.634 | 3.865 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 1.000 | 2.993 | 3.227 | 2.990 | 3.224 | 30617.4 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 2.989 | 3.219 | 2.986 | 3.215 | 29000.0 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.736 | 1.767 | 1.932 | 1.764 | 1.910 | 4281.3 |
| `range` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.985 | 3.253 | 2.982 | 3.250 | 29000.0 |
| `range` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.030 | 0.046 | 0.030 | 0.043 | 25.0 |
| `range` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.037 | 0.027 | 0.036 | 25.0 |
| `range` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.093 | 0.029 | 0.092 | 25.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.031 | 0.125 | 0.030 | 0.124 | 25.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.030 | 0.087 | 0.030 | 0.086 | 25.0 |
| `range` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.030 | 0.080 | 0.030 | 0.079 | 25.0 |
| `range` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.032 | 0.053 | 0.031 | 0.045 | 50.0 |
| `range` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.031 | 0.042 | 0.030 | 0.041 | 50.0 |
| `range` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.034 | 0.045 | 0.034 | 0.044 | 50.0 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.034 | 0.086 | 0.033 | 0.085 | 50.0 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.033 | 0.085 | 0.033 | 0.084 | 50.0 |
| `range` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.034 | 0.109 | 0.033 | 0.108 | 50.0 |
| `range` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.057 | 0.074 | 0.057 | 0.074 | 250.0 |
| `range` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.082 | 0.102 | 0.082 | 0.101 | 500.0 |
| `range` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.059 | 0.066 | 0.058 | 0.066 | 250.0 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.164 | 0.244 | 0.163 | 0.243 | 500.0 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.442 | 0.080 | 0.145 | 0.079 | 0.144 | 52.7 |
| `range` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.186 | 0.459 | 0.186 | 0.456 | 500.0 |
| `range` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.090 | 0.179 | 0.089 | 0.176 | 500.0 |
| `range` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.134 | 0.255 | 0.133 | 0.252 | 1000.0 |
| `range` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.092 | 0.205 | 0.091 | 0.204 | 500.0 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.254 | 0.455 | 0.253 | 0.452 | 1000.0 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.518 | 0.112 | 0.235 | 0.111 | 0.234 | 103.2 |
| `range` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.273 | 0.544 | 0.272 | 0.542 | 1000.0 |
| `range` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 0.389 | 0.451 | 0.387 | 0.449 | 2500.0 |
| `range` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.537 | 0.638 | 0.535 | 0.636 | 5000.0 |
| `range` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.392 | 0.482 | 0.390 | 0.480 | 2500.0 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 0.713 | 1.068 | 0.711 | 1.058 | 5000.0 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.646 | 0.383 | 0.493 | 0.381 | 0.491 | 508.6 |
| `range` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.703 | 0.925 | 0.701 | 0.922 | 5000.0 |
| `range` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 0.748 | 0.918 | 0.742 | 0.913 | 5000.0 |
| `range` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.130 | 1.443 | 1.126 | 1.439 | 9000.0 |
| `range` | `positive` | 10.00% | `BudgetQuantHNSW` | 1.000 | 0.970 | 1.154 | 0.968 | 1.151 | 7500.0 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 1.336 | 1.713 | 1.332 | 1.710 | 9000.0 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.660 | 0.702 | 0.942 | 0.701 | 0.939 | 1000.9 |
| `range` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.273 | 1.597 | 1.271 | 1.592 | 9000.0 |
| `range` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 1.287 | 1.536 | 1.284 | 1.532 | 12500.0 |
| `range` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 2.211 | 2.591 | 2.208 | 2.587 | 16500.0 |
| `range` | `positive` | 25.00% | `BudgetQuantHNSW` | 0.996 | 1.938 | 2.111 | 1.935 | 2.108 | 17655.8 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 2.122 | 2.455 | 2.118 | 2.451 | 16500.0 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.726 | 1.123 | 1.412 | 1.121 | 1.409 | 2432.1 |
| `range` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.078 | 2.253 | 2.075 | 2.250 | 16500.0 |
| `range` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 2.124 | 2.545 | 2.121 | 2.541 | 25000.0 |
| `range` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 3.616 | 4.513 | 3.612 | 4.506 | 29000.0 |
| `range` | `positive` | 50.00% | `BudgetQuantHNSW` | 1.000 | 2.994 | 3.232 | 2.991 | 3.228 | 30390.7 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 2.978 | 3.233 | 2.975 | 3.229 | 29000.0 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.760 | 1.790 | 1.968 | 1.787 | 1.960 | 4695.7 |
| `range` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.010 | 3.638 | 3.007 | 3.633 | 29000.0 |
| `range` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.030 | 0.103 | 0.030 | 0.102 | 25.0 |
| `range` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.027 | 0.081 | 0.027 | 0.081 | 25.0 |
| `range` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.030 | 0.084 | 0.029 | 0.083 | 25.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.031 | 0.104 | 0.030 | 0.103 | 25.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.031 | 0.143 | 0.030 | 0.142 | 25.0 |
| `range` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.030 | 0.084 | 0.030 | 0.083 | 25.0 |
| `range` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.031 | 0.041 | 0.030 | 0.039 | 50.0 |
| `range` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.030 | 0.093 | 0.030 | 0.092 | 50.0 |
| `range` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.032 | 0.092 | 0.031 | 0.091 | 50.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.033 | 0.124 | 0.032 | 0.123 | 50.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.033 | 0.083 | 0.032 | 0.082 | 50.0 |
| `range` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.032 | 0.080 | 0.032 | 0.079 | 50.0 |
| `range` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.051 | 0.071 | 0.051 | 0.069 | 250.0 |
| `range` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.063 | 0.097 | 0.062 | 0.097 | 500.0 |
| `range` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.054 | 0.073 | 0.053 | 0.072 | 250.0 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.115 | 0.227 | 0.114 | 0.227 | 500.0 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.250 | 0.074 | 0.152 | 0.073 | 0.151 | 35.9 |
| `range` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.149 | 0.274 | 0.148 | 0.274 | 500.0 |
| `range` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.082 | 0.123 | 0.081 | 0.123 | 500.0 |
| `range` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.104 | 0.132 | 0.103 | 0.131 | 1000.0 |
| `range` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.085 | 0.105 | 0.084 | 0.104 | 500.0 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.173 | 0.325 | 0.172 | 0.324 | 1000.0 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.302 | 0.103 | 0.171 | 0.103 | 0.170 | 69.2 |
| `range` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.233 | 0.377 | 0.232 | 0.375 | 1000.0 |
| `range` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.365 | 0.414 | 0.363 | 0.412 | 2500.0 |
| `range` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.494 | 0.671 | 0.492 | 0.669 | 5000.0 |
| `range` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.378 | 0.485 | 0.377 | 0.483 | 2500.0 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 0.650 | 0.999 | 0.649 | 0.996 | 5000.0 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.494 | 0.370 | 0.473 | 0.369 | 0.472 | 356.8 |
| `range` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.686 | 0.860 | 0.684 | 0.857 | 5000.0 |
| `range` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 0.708 | 0.759 | 0.705 | 0.756 | 5000.0 |
| `range` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 1.085 | 1.261 | 1.082 | 1.258 | 9000.0 |
| `range` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.994 | 0.947 | 1.007 | 0.944 | 1.005 | 7500.0 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 1.239 | 1.576 | 1.236 | 1.573 | 9000.0 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.564 | 0.672 | 0.800 | 0.670 | 0.798 | 735.4 |
| `range` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.216 | 1.425 | 1.213 | 1.422 | 9000.0 |
| `range` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 1.257 | 1.380 | 1.254 | 1.355 | 12500.0 |
| `range` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 2.216 | 2.457 | 2.212 | 2.453 | 16500.0 |
| `range` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.994 | 1.973 | 2.190 | 1.969 | 2.187 | 17784.9 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 2.064 | 2.388 | 2.061 | 2.384 | 16500.0 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.656 | 1.101 | 1.264 | 1.099 | 1.262 | 1907.7 |
| `range` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.056 | 2.258 | 2.053 | 2.250 | 16500.0 |
| `range` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 2.084 | 2.438 | 2.081 | 2.435 | 25000.0 |
| `range` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 3.645 | 3.999 | 3.642 | 3.995 | 29000.0 |
| `range` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.994 | 3.032 | 3.253 | 3.028 | 3.249 | 30761.6 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 3.017 | 3.238 | 3.014 | 3.234 | 29000.0 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.710 | 1.772 | 1.989 | 1.769 | 1.986 | 3985.2 |
| `range` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.018 | 3.284 | 3.014 | 3.273 | 29000.0 |
| `compound` | `uncorrelated` | 0.05% | `ExactSIMD` | 1.000 | 0.043 | 0.111 | 0.042 | 0.110 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.039 | 0.098 | 0.038 | 0.098 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.042 | 0.133 | 0.041 | 0.132 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.042 | 0.048 | 0.041 | 0.048 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.042 | 0.052 | 0.041 | 0.051 | 29.0 |
| `compound` | `uncorrelated` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.042 | 0.139 | 0.041 | 0.138 | 29.0 |
| `compound` | `uncorrelated` | 0.10% | `ExactSIMD` | 1.000 | 0.050 | 0.249 | 0.049 | 0.248 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.046 | 0.101 | 0.045 | 0.100 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.049 | 0.170 | 0.048 | 0.169 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.049 | 0.109 | 0.048 | 0.108 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.048 | 0.117 | 0.047 | 0.116 | 58.0 |
| `compound` | `uncorrelated` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.048 | 0.149 | 0.047 | 0.148 | 58.0 |
| `compound` | `uncorrelated` | 0.50% | `ExactSIMD` | 1.000 | 0.101 | 0.201 | 0.100 | 0.200 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.106 | 0.182 | 0.106 | 0.181 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.096 | 0.161 | 0.095 | 0.160 | 246.8 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.154 | 0.342 | 0.153 | 0.340 | 493.6 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.434 | 0.113 | 0.194 | 0.113 | 0.193 | 47.3 |
| `compound` | `uncorrelated` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.191 | 0.285 | 0.190 | 0.284 | 493.6 |
| `compound` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.195 | 0.226 | 0.194 | 0.223 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.218 | 0.247 | 0.217 | 0.246 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.189 | 0.212 | 0.188 | 0.211 | 733.3 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.295 | 0.401 | 0.294 | 0.400 | 1466.6 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.538 | 0.206 | 0.273 | 0.205 | 0.272 | 130.4 |
| `compound` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.394 | 0.528 | 0.393 | 0.525 | 1466.6 |
| `compound` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 0.841 | 0.903 | 0.839 | 0.901 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 0.952 | 1.016 | 0.950 | 1.013 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 1.000 | 0.844 | 0.880 | 0.843 | 0.878 | 2392.0 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 1.159 | 1.389 | 1.157 | 1.386 | 4784.0 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.630 | 0.885 | 1.195 | 0.883 | 1.192 | 412.0 |
| `compound` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.225 | 1.485 | 1.223 | 1.482 | 4784.0 |
| `compound` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 1.813 | 2.079 | 1.811 | 2.076 | 5152.3 |
| `compound` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.209 | 2.412 | 2.206 | 2.409 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.992 | 2.068 | 2.210 | 2.065 | 2.207 | 7728.2 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 2.443 | 2.810 | 2.437 | 2.807 | 9152.3 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.686 | 1.787 | 1.950 | 1.785 | 1.948 | 878.8 |
| `compound` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.385 | 2.627 | 2.382 | 2.624 | 9152.3 |
| `compound` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 3.089 | 3.199 | 3.086 | 3.196 | 7615.8 |
| `compound` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.779 | 4.014 | 3.772 | 4.010 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.996 | 3.490 | 3.808 | 3.487 | 3.804 | 11423.4 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 3.848 | 4.186 | 3.844 | 4.183 | 11615.8 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.694 | 3.031 | 3.186 | 3.028 | 3.182 | 1311.5 |
| `compound` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.925 | 4.240 | 3.922 | 4.237 | 11615.8 |
| `compound` | `uncorrelated` | 50.00% | `ExactSIMD` | 1.000 | 4.670 | 4.947 | 4.666 | 4.936 | 17190.3 |
| `compound` | `uncorrelated` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 5.906 | 6.483 | 5.903 | 6.478 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `BudgetQuantHNSW` | 0.994 | 5.634 | 5.994 | 5.630 | 5.990 | 22673.4 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF` | 1.000 | 6.054 | 8.353 | 6.050 | 8.349 | 21190.3 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.708 | 4.568 | 6.050 | 4.562 | 6.046 | 2952.9 |
| `compound` | `uncorrelated` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 6.106 | 8.571 | 6.102 | 8.565 | 21190.3 |
| `compound` | `positive` | 0.05% | `ExactSIMD` | 1.000 | 0.054 | 0.188 | 0.053 | 0.187 | 29.5 |
| `compound` | `positive` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.051 | 0.159 | 0.051 | 0.159 | 29.5 |
| `compound` | `positive` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.053 | 0.111 | 0.053 | 0.110 | 29.5 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.052 | 0.105 | 0.052 | 0.105 | 29.5 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.052 | 0.149 | 0.051 | 0.148 | 29.5 |
| `compound` | `positive` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.051 | 0.067 | 0.051 | 0.067 | 29.5 |
| `compound` | `positive` | 0.10% | `ExactSIMD` | 1.000 | 0.073 | 0.100 | 0.072 | 0.099 | 57.9 |
| `compound` | `positive` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.068 | 0.121 | 0.067 | 0.120 | 62.3 |
| `compound` | `positive` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.072 | 0.144 | 0.072 | 0.143 | 57.9 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.071 | 0.197 | 0.071 | 0.196 | 62.3 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 0.952 | 0.079 | 0.154 | 0.079 | 0.153 | 54.4 |
| `compound` | `positive` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.110 | 0.282 | 0.109 | 0.281 | 62.3 |
| `compound` | `positive` | 0.50% | `ExactSIMD` | 1.000 | 0.242 | 0.390 | 0.241 | 0.387 | 286.5 |
| `compound` | `positive` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.250 | 0.382 | 0.249 | 0.382 | 572.9 |
| `compound` | `positive` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.209 | 0.331 | 0.208 | 0.330 | 286.5 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.333 | 0.488 | 0.332 | 0.487 | 572.9 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.404 | 0.228 | 0.307 | 0.227 | 0.306 | 52.6 |
| `compound` | `positive` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.346 | 0.559 | 0.345 | 0.558 | 572.9 |
| `compound` | `positive` | 1.00% | `ExactSIMD` | 1.000 | 0.397 | 0.553 | 0.395 | 0.550 | 466.9 |
| `compound` | `positive` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.423 | 0.642 | 0.422 | 0.640 | 933.8 |
| `compound` | `positive` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.401 | 0.583 | 0.400 | 0.580 | 466.9 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.669 | 0.883 | 0.667 | 0.881 | 933.8 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.468 | 0.549 | 0.657 | 0.540 | 0.655 | 83.8 |
| `compound` | `positive` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.853 | 1.036 | 0.843 | 1.032 | 933.8 |
| `compound` | `positive` | 5.00% | `ExactSIMD` | 1.000 | 2.481 | 2.695 | 2.477 | 2.692 | 2682.2 |
| `compound` | `positive` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 2.766 | 3.127 | 2.763 | 3.123 | 5364.4 |
| `compound` | `positive` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.870 | 3.240 | 1.867 | 2.685 | 2682.2 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF` | 1.000 | 2.112 | 2.450 | 2.109 | 2.436 | 5364.4 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.624 | 1.758 | 1.956 | 1.756 | 1.954 | 489.6 |
| `compound` | `positive` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.237 | 2.675 | 2.234 | 2.671 | 5364.4 |
| `compound` | `positive` | 10.00% | `ExactSIMD` | 1.000 | 2.838 | 3.574 | 2.834 | 3.569 | 6902.2 |
| `compound` | `positive` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 3.417 | 3.965 | 3.414 | 3.961 | 10902.2 |
| `compound` | `positive` | 10.00% | `BudgetQuantHNSW` | 0.992 | 3.464 | 3.881 | 3.460 | 3.876 | 10349.9 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF` | 1.000 | 3.839 | 4.901 | 3.835 | 4.897 | 10902.2 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.682 | 2.984 | 3.496 | 2.981 | 3.491 | 1264.6 |
| `compound` | `positive` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.829 | 4.738 | 3.824 | 4.735 | 10902.2 |
| `compound` | `positive` | 25.00% | `ExactSIMD` | 1.000 | 5.810 | 7.171 | 5.807 | 7.168 | 28729.4 |
| `compound` | `positive` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 7.542 | 7.772 | 7.539 | 7.768 | 32729.4 |
| `compound` | `positive` | 25.00% | `BudgetQuantHNSW` | 1.000 | 6.771 | 7.398 | 6.767 | 7.395 | 34151.3 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF` | 1.000 | 6.640 | 7.438 | 6.637 | 7.434 | 32729.4 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.770 | 5.380 | 6.201 | 5.377 | 6.197 | 5075.2 |
| `compound` | `positive` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 6.623 | 7.470 | 6.620 | 7.459 | 32729.4 |
| `compound` | `positive` | 50.00% | `ExactSIMD` | 1.000 | 7.371 | 10.602 | 7.367 | 10.597 | 47751.4 |
| `compound` | `positive` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 9.972 | 12.065 | 9.968 | 12.060 | 51751.4 |
| `compound` | `positive` | 50.00% | `BudgetQuantHNSW` | 0.994 | 8.425 | 12.809 | 8.422 | 12.805 | 51865.6 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF` | 1.000 | 8.332 | 12.398 | 8.328 | 12.393 | 51751.4 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.744 | 7.944 | 10.526 | 7.938 | 10.521 | 7896.4 |
| `compound` | `positive` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 7.908 | 10.615 | 7.905 | 10.611 | 51751.4 |
| `compound` | `adversarial` | 0.05% | `ExactSIMD` | 1.000 | 0.045 | 0.120 | 0.044 | 0.120 | 29.0 |
| `compound` | `adversarial` | 0.05% | `UpfrontSQ4FastScan` | 1.000 | 0.039 | 0.109 | 0.039 | 0.109 | 29.0 |
| `compound` | `adversarial` | 0.05% | `BudgetQuantHNSW` | 1.000 | 0.043 | 0.106 | 0.043 | 0.105 | 29.0 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF` | 1.000 | 0.043 | 0.097 | 0.042 | 0.096 | 29.0 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.042 | 0.090 | 0.041 | 0.089 | 29.0 |
| `compound` | `adversarial` | 0.05% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.042 | 0.102 | 0.041 | 0.101 | 29.0 |
| `compound` | `adversarial` | 0.10% | `ExactSIMD` | 1.000 | 0.072 | 0.104 | 0.071 | 0.103 | 58.0 |
| `compound` | `adversarial` | 0.10% | `UpfrontSQ4FastScan` | 1.000 | 0.046 | 0.073 | 0.045 | 0.072 | 58.0 |
| `compound` | `adversarial` | 0.10% | `BudgetQuantHNSW` | 1.000 | 0.048 | 0.074 | 0.048 | 0.073 | 58.0 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF` | 1.000 | 0.052 | 0.146 | 0.052 | 0.145 | 58.0 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF-FixedNprobe` | 1.000 | 0.050 | 0.122 | 0.049 | 0.122 | 58.0 |
| `compound` | `adversarial` | 0.10% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.049 | 0.105 | 0.048 | 0.104 | 58.0 |
| `compound` | `adversarial` | 0.50% | `ExactSIMD` | 1.000 | 0.106 | 0.138 | 0.105 | 0.137 | 245.5 |
| `compound` | `adversarial` | 0.50% | `UpfrontSQ4FastScan` | 1.000 | 0.110 | 0.141 | 0.109 | 0.140 | 491.0 |
| `compound` | `adversarial` | 0.50% | `BudgetQuantHNSW` | 1.000 | 0.098 | 0.121 | 0.098 | 0.121 | 245.5 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF` | 1.000 | 0.164 | 0.300 | 0.163 | 0.299 | 491.0 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF-FixedNprobe` | 0.272 | 0.117 | 0.181 | 0.117 | 0.180 | 36.2 |
| `compound` | `adversarial` | 0.50% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.204 | 0.327 | 0.203 | 0.326 | 491.0 |
| `compound` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.186 | 0.243 | 0.186 | 0.241 | 549.9 |
| `compound` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 0.194 | 0.276 | 0.194 | 0.275 | 1099.8 |
| `compound` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 0.176 | 0.231 | 0.176 | 0.230 | 549.9 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 0.279 | 0.452 | 0.278 | 0.451 | 1099.8 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.298 | 0.195 | 0.263 | 0.194 | 0.262 | 77.5 |
| `compound` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 0.329 | 0.529 | 0.328 | 0.528 | 1099.8 |
| `compound` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 0.991 | 1.331 | 0.988 | 1.328 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 1.127 | 1.639 | 1.125 | 1.635 | 5220.6 |
| `compound` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 1.000 | 1.012 | 1.332 | 1.009 | 1.329 | 2610.3 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 1.330 | 1.706 | 1.328 | 1.702 | 5220.6 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.494 | 1.029 | 1.336 | 1.027 | 1.332 | 377.0 |
| `compound` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.256 | 1.649 | 1.254 | 1.645 | 5220.6 |
| `compound` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 1.875 | 2.652 | 1.871 | 2.648 | 4130.9 |
| `compound` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 2.153 | 2.899 | 2.149 | 2.895 | 8112.6 |
| `compound` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.996 | 2.007 | 2.358 | 2.004 | 2.355 | 5634.9 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 2.302 | 3.259 | 2.299 | 3.254 | 8112.6 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.552 | 1.775 | 1.953 | 1.773 | 1.950 | 603.2 |
| `compound` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 2.249 | 2.500 | 2.246 | 2.497 | 8112.6 |
| `compound` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 2.861 | 3.876 | 2.857 | 3.872 | 7899.3 |
| `compound` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 3.541 | 4.235 | 3.532 | 4.231 | 11899.3 |
| `compound` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.998 | 3.653 | 4.640 | 3.649 | 4.635 | 11868.1 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 4.206 | 6.643 | 4.202 | 6.461 | 11899.3 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.588 | 3.287 | 4.209 | 3.284 | 4.205 | 1186.2 |
| `compound` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 3.879 | 5.230 | 3.876 | 5.223 | 11899.3 |
| `compound` | `adversarial` | 50.00% | `ExactSIMD` | 1.000 | 4.861 | 6.512 | 4.857 | 6.496 | 19111.1 |
| `compound` | `adversarial` | 50.00% | `UpfrontSQ4FastScan` | 1.000 | 6.239 | 7.967 | 6.225 | 7.963 | 23111.1 |
| `compound` | `adversarial` | 50.00% | `BudgetQuantHNSW` | 0.996 | 5.904 | 8.148 | 5.901 | 8.144 | 24744.2 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF` | 1.000 | 6.113 | 7.521 | 6.109 | 7.516 | 23111.1 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF-FixedNprobe` | 0.682 | 5.357 | 10.779 | 5.353 | 10.657 | 3023.1 |
| `compound` | `adversarial` | 50.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 6.039 | 7.615 | 6.035 | 7.605 | 23111.1 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 72/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `UpfrontSQ4FastScan`: ≤ ExactSIMD p50 in 17/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 22/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 0.990).
- `MaskSwitchedIVF`: ≤ ExactSIMD p50 in 9/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).
- `MaskSwitchedIVF-FixedNprobe`: ≤ ExactSIMD p50 in 34/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 55/72 cells below 0.98 recall (worst 0.250).
- `MaskSwitchedIVF-AlwaysFastScan`: ≤ ExactSIMD p50 in 11/72 cells; ≤ UpfrontQuantExactSIMD p50 in 0/72 cells; 0/72 cells below 0.98 recall (worst 1.000).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4423320 |
| `fp32_vectors` | 20000268 | 18577009 |
| `roaring_predicate_index` | 1963844 | 1309296 |
| `quant_sq4_fastscan_sidecar` | 2502348 | 1930022 |
| `mask_switched_ivf_index` | 5512494 | 4093897 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 21964112 | 19886305 | 0.407 | 0.865 | 1.098 | 1.070 |
| `UpfrontSQ4FastScan` | 24466460 | 21816327 | 0.453 | 0.949 | 1.223 | 1.174 |
| `BudgetQuantHNSW` | 55965862 | 24309625 | 1.036 | 1.057 | 2.798 | 1.309 |
| `MaskSwitchedIVF` | 27476606 | 23980202 | 0.509 | 1.043 | 1.374 | 1.291 |
| `MaskSwitchedIVF-FixedNprobe` | 27476606 | 23980202 | 0.509 | 1.043 | 1.374 | 1.291 |
| `MaskSwitchedIVF-AlwaysFastScan` | 27476606 | 23980202 | 0.509 | 1.043 | 1.374 | 1.291 |

## Real 1M compiled crossover

N=**1000000**, D=**128**, Q=**30**, `hard_intrinsic`, equality predicates. HNSW build **692.00s**. MaskSwitched-IVF build **15.98s** (K=1000).


Measured on **N=1000000**, **D=128**, **Q=30** `hard_intrinsic` vectors. HNSW `M=16`, `efConstruction=128`, `efSearch=100`.

Build wall **692.00s**, build CPU **691.89s**. Sidecar build wall/CPU **1.91s / 1.91s**. Unfiltered Recall@10 = **0.6433**. Exact-scan floor **8500**. BudgetQuant `r_hw=1.439`, `alpha_lat=0.174`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

### Pareto summary

| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 1.000 | 1.000 | 34.519 | 38.549 | 34.498 | 38.540 | 34.655 | 102531.4 | 550233856 | 0.809 |
| `UpfrontSQ4FastScan` | 1.000 | 1.000 | 36.751 | 39.427 | 36.740 | 39.418 | 36.138 | 106531.4 | 614234880 | 0.903 |
| `BudgetQuantHNSW` | 0.955 | 0.907 | 31.922 | 37.055 | 31.916 | 36.977 | 32.278 | 114342.4 | 1246233856 | 1.833 |
| `MaskSwitchedIVF` | 1.000 | 1.000 | 39.508 | 46.717 | 39.494 | 46.691 | 40.472 | 106531.4 | 692802888 | 1.019 |
| `MaskSwitchedIVF-FixedNprobe` | 0.677 | 0.507 | 29.217 | 36.048 | 29.211 | 36.041 | 29.375 | 9347.8 | 692802888 | 1.019 |
| `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 1.000 | 38.983 | 45.690 | 38.974 | 45.682 | 39.730 | 106531.4 | 692802888 | 1.019 |

Plain HNSW graph **680000000 bytes**, FP32 vectors **512000000 bytes**, 1-bit sidecar **16000000 bytes**, predicate index **38233856 bytes**.

### Cell-by-cell results

| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `equality` | `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 1.841 | 2.177 | 1.837 | 2.174 | 10046.9 |
| `equality` | `uncorrelated` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 2.565 | 2.775 | 2.562 | 2.773 | 14046.9 |
| `equality` | `uncorrelated` | 1.00% | `BudgetQuantHNSW` | 0.987 | 2.810 | 3.888 | 2.807 | 3.381 | 15777.1 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF` | 1.000 | 5.148 | 5.963 | 5.145 | 5.959 | 14046.9 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.507 | 1.586 | 1.804 | 1.583 | 1.802 | 1261.2 |
| `equality` | `uncorrelated` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 7.707 | 8.449 | 7.703 | 8.445 | 14046.9 |
| `equality` | `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 17.680 | 22.275 | 17.676 | 22.270 | 50051.5 |
| `equality` | `uncorrelated` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 26.796 | 28.999 | 26.781 | 28.982 | 54051.5 |
| `equality` | `uncorrelated` | 5.00% | `BudgetQuantHNSW` | 0.963 | 23.948 | 26.582 | 23.943 | 26.576 | 62327.5 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF` | 1.000 | 34.761 | 36.644 | 34.754 | 36.638 | 54051.5 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.710 | 19.342 | 21.591 | 19.337 | 21.586 | 6234.3 |
| `equality` | `uncorrelated` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 28.927 | 31.008 | 28.914 | 31.003 | 54051.5 |
| `equality` | `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 44.736 | 48.057 | 44.710 | 48.043 | 100046.3 |
| `equality` | `uncorrelated` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 33.376 | 34.972 | 33.369 | 34.965 | 104046.3 |
| `equality` | `uncorrelated` | 10.00% | `BudgetQuantHNSW` | 0.963 | 31.466 | 34.002 | 31.460 | 33.988 | 119025.7 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF` | 1.000 | 39.572 | 40.759 | 39.567 | 40.696 | 104046.3 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.743 | 24.735 | 25.835 | 24.732 | 25.830 | 10226.5 |
| `equality` | `uncorrelated` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 39.161 | 39.646 | 39.156 | 39.640 | 104046.3 |
| `equality` | `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 54.325 | 55.529 | 54.311 | 55.523 | 250057.3 |
| `equality` | `uncorrelated` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 56.012 | 58.857 | 55.998 | 58.850 | 254057.3 |
| `equality` | `uncorrelated` | 25.00% | `BudgetQuantHNSW` | 0.907 | 46.883 | 51.320 | 46.876 | 51.311 | 260259.6 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF` | 1.000 | 57.003 | 76.632 | 56.984 | 76.618 | 254057.3 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.763 | 38.997 | 42.074 | 38.992 | 42.069 | 19553.5 |
| `equality` | `uncorrelated` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 54.454 | 60.063 | 54.442 | 60.056 | 254057.3 |
| `equality` | `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 6.963 | 8.920 | 6.960 | 8.911 | 10013.2 |
| `equality` | `adversarial` | 1.00% | `UpfrontSQ4FastScan` | 1.000 | 8.329 | 9.319 | 8.324 | 9.314 | 14013.2 |
| `equality` | `adversarial` | 1.00% | `BudgetQuantHNSW` | 1.000 | 6.885 | 8.426 | 6.881 | 8.422 | 15737.2 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF` | 1.000 | 8.425 | 10.848 | 8.422 | 10.835 | 14013.2 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF-FixedNprobe` | 0.543 | 6.090 | 7.210 | 6.086 | 7.206 | 1290.9 |
| `equality` | `adversarial` | 1.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 9.668 | 11.131 | 9.664 | 11.123 | 14013.2 |
| `equality` | `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 28.524 | 30.114 | 28.448 | 30.102 | 50003.0 |
| `equality` | `adversarial` | 5.00% | `UpfrontSQ4FastScan` | 1.000 | 32.293 | 33.198 | 32.284 | 33.184 | 54003.0 |
| `equality` | `adversarial` | 5.00% | `BudgetQuantHNSW` | 0.957 | 33.012 | 35.048 | 33.007 | 35.043 | 62281.2 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF` | 1.000 | 41.411 | 54.211 | 41.396 | 54.206 | 54003.0 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF-FixedNprobe` | 0.650 | 30.914 | 48.485 | 30.904 | 48.479 | 6280.4 |
| `equality` | `adversarial` | 5.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 46.292 | 60.152 | 46.283 | 60.145 | 54003.0 |
| `equality` | `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 48.959 | 55.760 | 48.954 | 55.751 | 100026.0 |
| `equality` | `adversarial` | 10.00% | `UpfrontSQ4FastScan` | 1.000 | 64.120 | 74.059 | 64.102 | 74.049 | 104026.0 |
| `equality` | `adversarial` | 10.00% | `BudgetQuantHNSW` | 0.927 | 51.554 | 68.136 | 51.547 | 68.072 | 118774.7 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF` | 1.000 | 61.460 | 76.104 | 61.423 | 76.096 | 104026.0 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF-FixedNprobe` | 0.703 | 59.348 | 65.955 | 59.338 | 65.947 | 10292.7 |
| `equality` | `adversarial` | 10.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 58.360 | 84.155 | 58.348 | 84.139 | 104026.0 |
| `equality` | `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 73.120 | 85.560 | 73.090 | 85.548 | 250007.0 |
| `equality` | `adversarial` | 25.00% | `UpfrontSQ4FastScan` | 1.000 | 70.518 | 73.234 | 70.496 | 73.225 | 254007.0 |
| `equality` | `adversarial` | 25.00% | `BudgetQuantHNSW` | 0.933 | 58.818 | 69.040 | 58.808 | 69.019 | 260556.4 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF` | 1.000 | 68.285 | 72.574 | 68.263 | 72.476 | 254007.0 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF-FixedNprobe` | 0.793 | 52.722 | 75.433 | 52.716 | 75.407 | 19643.1 |
| `equality` | `adversarial` | 25.00% | `MaskSwitchedIVF-AlwaysFastScan` | 1.000 | 67.293 | 70.913 | 67.287 | 70.903 | 254007.0 |

### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD

- `ExactSIMD`: ≤ ExactSIMD p50 in 8/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 0/8 cells below 0.98 recall (worst 1.000).
- `UpfrontSQ4FastScan`: ≤ ExactSIMD p50 in 2/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 0/8 cells below 0.98 recall (worst 1.000).
- `BudgetQuantHNSW`: ≤ ExactSIMD p50 in 4/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 6/8 cells below 0.98 recall (worst 0.907).
- `MaskSwitchedIVF`: ≤ ExactSIMD p50 in 2/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 0/8 cells below 0.98 recall (worst 1.000).
- `MaskSwitchedIVF-FixedNprobe`: ≤ ExactSIMD p50 in 5/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 8/8 cells below 0.98 recall (worst 0.507).
- `MaskSwitchedIVF-AlwaysFastScan`: ≤ ExactSIMD p50 in 2/8 cells; ≤ UpfrontQuantExactSIMD p50 in 0/8 cells; 0/8 cells below 0.98 recall (worst 1.000).

### Storage footprint

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 680001750 | 105530046 |
| `fp32_vectors` | 512000268 | 475400893 |
| `roaring_predicate_index` | 38798568 | 26555749 |
| `quant_sq4_fastscan_sidecar` | 64001772 | 46529283 |
| `mask_switched_ivf_index` | 133525934 | 96423997 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 550798836 | 501956642 | 0.462 | 0.864 | 1.076 | 1.056 |
| `UpfrontSQ4FastScan` | 614800608 | 548485925 | 0.516 | 0.944 | 1.201 | 1.154 |
| `BudgetQuantHNSW` | 1230800586 | 607486688 | 1.033 | 1.046 | 2.404 | 1.278 |
| `MaskSwitchedIVF` | 684324770 | 598380639 | 0.574 | 1.030 | 1.337 | 1.259 |
| `MaskSwitchedIVF-FixedNprobe` | 684324770 | 598380639 | 0.574 | 1.030 | 1.337 | 1.259 |
| `MaskSwitchedIVF-AlwaysFastScan` | 684324770 | 598380639 | 0.574 | 1.030 | 1.337 | 1.259 |

## MaskSwitched-IVF vs compiled scans, graphs, and ablations

MaskSwitchedIVF beat ExactSIMD p50 in **30/224** cells, beat UpfrontSQ4FastScan in **54/224**, and beat BudgetQuantHNSW in **19/224**.

Density-switch beat always-FastScan p50 in **130/224** cells; at 1%–5% selectivity in **38/58** cells.

At 1M, MaskSwitchedIVF beat ExactSIMD p50 in **2/8** cells. Among 5%–25% cells with Recall@10 ≥ 0.98, speedup ≥2× ExactSIMD in **0** and ≥5× in **0**.

## Honest verdict

- hard_intrinsic N=50000: ExactSIMD Recall@10=1.000 (min 1.000) p50=1.656 ms p95=1.965 ms CPU p50=1.654 ms; UpfrontSQ4FastScan Recall@10=1.000 (min 1.000) p50=2.638 ms p95=2.983 ms CPU p50=2.636 ms; BudgetQuantHNSW Recall@10=1.000 (min 0.996) p50=1.810 ms p95=2.018 ms CPU p50=1.808 ms; MaskSwitchedIVF Recall@10=1.000 (min 1.000) p50=2.368 ms p95=2.849 ms CPU p50=2.366 ms; MaskSwitchedIVF-FixedNprobe Recall@10=0.764 (min 0.256) p50=1.458 ms p95=1.716 ms CPU p50=1.456 ms; MaskSwitchedIVF-AlwaysFastScan Recall@10=1.000 (min 1.000) p50=2.282 ms p95=2.650 ms CPU p50=2.279 ms.
- N=50000 HNSW build 62.83s; MaskSwitched-IVF build 1.44s (K=256).
- N=50000 MaskSwitchedIVF: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 6/72 cells; ≥2× ExactSIMD in 0/72 cells.
- N=50000 Pareto: fastest p50=MaskSwitchedIVF-FixedNprobe; fastest p50 with min cell >=0.98=ExactSIMD.
- hard_intrinsic N=100000: ExactSIMD Recall@10=1.000 (min 1.000) p50=4.329 ms p95=4.818 ms CPU p50=4.326 ms; UpfrontSQ4FastScan Recall@10=1.000 (min 1.000) p50=5.619 ms p95=6.575 ms CPU p50=5.616 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990) p50=3.976 ms p95=4.474 ms CPU p50=3.973 ms; MaskSwitchedIVF Recall@10=1.000 (min 1.000) p50=5.336 ms p95=5.965 ms CPU p50=5.332 ms; MaskSwitchedIVF-FixedNprobe Recall@10=0.695 (min 0.200) p50=3.220 ms p95=3.503 ms CPU p50=3.218 ms; MaskSwitchedIVF-AlwaysFastScan Recall@10=1.000 (min 1.000) p50=5.456 ms p95=6.167 ms CPU p50=5.454 ms.
- N=100000 HNSW build 104.38s; MaskSwitched-IVF build 2.13s (K=316).
- N=100000 MaskSwitchedIVF: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 12/72 cells; ≥2× ExactSIMD in 0/72 cells.
- N=100000 Pareto: fastest p50=MaskSwitchedIVF-FixedNprobe; fastest p50 with min cell >=0.98=BudgetQuantHNSW.
- hard_intrinsic N=200000: ExactSIMD Recall@10=1.000 (min 1.000) p50=7.947 ms p95=8.761 ms CPU p50=7.942 ms; UpfrontSQ4FastScan Recall@10=1.000 (min 1.000) p50=9.470 ms p95=10.214 ms CPU p50=9.467 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990) p50=6.119 ms p95=6.762 ms CPU p50=6.115 ms; MaskSwitchedIVF Recall@10=1.000 (min 1.000) p50=8.840 ms p95=9.643 ms CPU p50=8.836 ms; MaskSwitchedIVF-FixedNprobe Recall@10=0.693 (min 0.210) p50=5.040 ms p95=5.559 ms CPU p50=5.037 ms; MaskSwitchedIVF-AlwaysFastScan Recall@10=1.000 (min 1.000) p50=8.504 ms p95=9.582 ms CPU p50=8.500 ms.
- N=200000 HNSW build 217.52s; MaskSwitched-IVF build 6.91s (K=447).
- N=200000 MaskSwitchedIVF: 0/72 cells below 0.98 recall (worst 1.000); ≤ ExactSIMD p50 in 10/72 cells; ≥2× ExactSIMD in 0/72 cells.
- N=200000 Pareto: fastest p50=MaskSwitchedIVF-FixedNprobe; fastest p50 with min cell >=0.98=BudgetQuantHNSW.
- glove-100-angular: ExactSIMD Recall@10=1.000 (min 1.000, 0/72 <0.98) p50=1.151 ms; UpfrontSQ4FastScan Recall@10=1.000 (min 1.000, 0/72 <0.98) p50=1.588 ms; BudgetQuantHNSW Recall@10=0.999 (min 0.990, 0/72 <0.98) p50=1.432 ms; MaskSwitchedIVF Recall@10=1.000 (min 1.000, 0/72 <0.98) p50=1.562 ms; MaskSwitchedIVF-FixedNprobe Recall@10=0.683 (min 0.250, 55/72 <0.98) p50=1.122 ms; MaskSwitchedIVF-AlwaysFastScan Recall@10=1.000 (min 1.000, 0/72 <0.98) p50=1.511 ms.
- 1M compiled crossover N=1000000 D=128 HNSW build 692.00s IVF build 15.98s K=1000 yield_budget=8000.
- 1M cells: uncorrelated/s=0.01 ExactSIMD R=1.000 p50=1.841 CPU=1.837 UpfrontSQ4FastScan R=1.000 p50=2.565 CPU=2.562 BudgetQuantHNSW R=0.987 p50=2.810 CPU=2.807 MaskSwitchedIVF R=1.000 p50=5.148 CPU=5.145 nprobe=868.8 MaskSwitchedIVF-FixedNprobe R=0.507 p50=1.586 CPU=1.583 nprobe=54.8 MaskSwitchedIVF-AlwaysFastScan R=1.000 p50=7.707 CPU=7.703 nprobe=868.8 | uncorrelated/s=0.05 ExactSIMD R=1.000 p50=17.680 CPU=17.676 UpfrontSQ4FastScan R=1.000 p50=26.796 CPU=26.781 BudgetQuantHNSW R=0.963 p50=23.948 CPU=23.943 MaskSwitchedIVF R=1.000 p50=34.761 CPU=34.754 nprobe=997.7 MaskSwitchedIVF-FixedNprobe R=0.710 p50=19.342 CPU=19.337 nprobe=61.9 MaskSwitchedIVF-AlwaysFastScan R=1.000 p50=28.927 CPU=28.914 nprobe=997.7 | uncorrelated/s=0.10 ExactSIMD R=1.000 p50=44.736 CPU=44.710 UpfrontSQ4FastScan R=1.000 p50=33.376 CPU=33.369 BudgetQuantHNSW R=0.963 p50=31.466 CPU=31.460 MaskSwitchedIVF R=1.000 p50=39.572 CPU=39.567 nprobe=999.9 MaskSwitchedIVF-FixedNprobe R=0.743 p50=24.735 CPU=24.732 nprobe=62.0 MaskSwitchedIVF-AlwaysFastScan R=1.000 p50=39.161 CPU=39.156 nprobe=999.9 | uncorrelated/s=0.25 ExactSIMD R=1.000 p50=54.325 CPU=54.311 UpfrontSQ4FastScan R=1.000 p50=56.012 CPU=55.998 BudgetQuantHNSW R=0.907 p50=46.883 CPU=46.876 MaskSwitchedIVF R=1.000 p50=57.003 CPU=56.984 nprobe=1000.0 MaskSwitchedIVF-FixedNprobe R=0.763 p50=38.997 CPU=38.992 nprobe=62.0 MaskSwitchedIVF-AlwaysFastScan R=1.000 p50=54.454 CPU=54.442 nprobe=1000.0 | adversarial/s=0.01 ExactSIMD R=1.000 p50=6.963 CPU=6.960 UpfrontSQ4FastScan R=1.000 p50=8.329 CPU=8.324 BudgetQuantHNSW R=1.000 p50=6.885 CPU=6.881 MaskSwitchedIVF R=1.000 p50=8.425 CPU=8.422 nprobe=826.0 MaskSwitchedIVF-FixedNprobe R=0.543 p50=6.090 CPU=6.086 nprobe=51.8 MaskSwitchedIVF-AlwaysFastScan R=1.000 p50=9.668 CPU=9.664 nprobe=826.0 | adversarial/s=0.05 ExactSIMD R=1.000 p50=28.524 CPU=28.448 UpfrontSQ4FastScan R=1.000 p50=32.293 CPU=32.284 BudgetQuantHNSW R=0.957 p50=33.012 CPU=33.007 MaskSwitchedIVF R=1.000 p50=41.411 CPU=41.396 nprobe=994.0 MaskSwitchedIVF-FixedNprobe R=0.650 p50=30.914 CPU=30.904 nprobe=61.7 MaskSwitchedIVF-AlwaysFastScan R=1.000 p50=46.292 CPU=46.283 nprobe=994.0 | adversarial/s=0.10 ExactSIMD R=1.000 p50=48.959 CPU=48.954 UpfrontSQ4FastScan R=1.000 p50=64.120 CPU=64.102 BudgetQuantHNSW R=0.927 p50=51.554 CPU=51.547 MaskSwitchedIVF R=1.000 p50=61.460 CPU=61.423 nprobe=1000.0 MaskSwitchedIVF-FixedNprobe R=0.703 p50=59.348 CPU=59.338 nprobe=62.0 MaskSwitchedIVF-AlwaysFastScan R=1.000 p50=58.360 CPU=58.348 nprobe=1000.0 | adversarial/s=0.25 ExactSIMD R=1.000 p50=73.120 CPU=73.090 UpfrontSQ4FastScan R=1.000 p50=70.518 CPU=70.496 BudgetQuantHNSW R=0.933 p50=58.818 CPU=58.808 MaskSwitchedIVF R=1.000 p50=68.285 CPU=68.263 nprobe=1000.0 MaskSwitchedIVF-FixedNprobe R=0.793 p50=52.722 CPU=52.716 nprobe=62.0 MaskSwitchedIVF-AlwaysFastScan R=1.000 p50=67.293 CPU=67.287 nprobe=1000.0.
- 1M MaskSwitchedIVF beat ExactSIMD p50 in 2/8 cells; beat UpfrontSQ4FastScan in 2/8; beat BudgetQuantHNSW in 0/8.
- 1M 5%–25% cells with Recall@10>=0.98: 6; >=2× ExactSIMD in 0; >=5× in 0.
- Density-switch beat always-FastScan p50 in 130/224 cells; at 1%–5% in 38/58 cells.
