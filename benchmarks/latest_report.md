# Filtered ANN Lab — v5 Benchmark Report

v5 suite: trigger ablation on **N=50000**, **D=384**, **Q=50** `hard_intrinsic`, plus scaling **N=50000 → 100000 → 200000**, **Q=30**. Wall time **986.33s**.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

## Experiment 1 — Trigger-mechanism ablation

Shared graph `M=16`, `efConstruction=200`, `efSearch=100`. Build wall **90.75s**, build CPU **90.73s**. Unfiltered Recall@10 = **0.9680**. Atlas `K=514` (**908008 bytes**), 1-bit sidecar **2400000 bytes**. Exact-scan floor held at **512** so 10%–25% cells exercise the mid-search trigger rather than the v4 cardinality floor.

Policies vary only the mid-search trigger: `WaldSPRT`, `NaiveWindow` (W=30, pass rate < 5%), `BudgetOnly`, and `UpfrontOnly`.

### Extreme-trap generator checks

| Selectivity | Local k | Mean local match rate | Max local match rate | Mean global selectivity |
|---:|---:|---:|---:|---:|
| 15.00% | 500 | 0.00% | 0.00% | 15.00% |
| 25.00% | 500 | 0.00% | 0.00% | 25.00% |

### Ablation cells

| Family | Regime | Selectivity | Policy | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | FP cutover | Detector fire | Time-to-detect hops | Time-to-detect evals | Mid-search cutover |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `trap` | `extreme_trap` | 15.00% | `WaldSPRT` | 0.986 | 4.318 | 5.142 | 4.315 | 5.139 | 4.414 | 14237.5 | — | 4.00% | 1.0 | 63.0 | 100.00% |
| `trap` | `extreme_trap` | 15.00% | `NaiveWindow` | 0.984 | 4.729 | 5.376 | 4.727 | 5.373 | 4.747 | 14771.6 | — | 100.00% | 2.6 | 172.1 | 100.00% |
| `trap` | `extreme_trap` | 15.00% | `BudgetOnly` | 0.986 | 4.396 | 5.870 | 4.393 | 5.867 | 4.574 | 14216.9 | — | 0.00% | 223.8 | 3750.0 | 100.00% |
| `trap` | `extreme_trap` | 15.00% | `UpfrontOnly` | 0.482 | 4.468 | 6.686 | 4.465 | 6.662 | 4.569 | 12920.5 | — | 0.00% | 0.0 | 0.0 | 0.00% |
| `trap` | `extreme_trap` | 25.00% | `WaldSPRT` | 0.966 | 6.242 | 7.733 | 6.239 | 7.729 | 6.366 | 21350.3 | — | 16.00% | 1.0 | 84.4 | 100.00% |
| `trap` | `extreme_trap` | 25.00% | `NaiveWindow` | 0.966 | 6.427 | 6.843 | 6.424 | 6.830 | 6.447 | 21898.4 | — | 100.00% | 14.0 | 437.6 | 100.00% |
| `trap` | `extreme_trap` | 25.00% | `BudgetOnly` | 0.966 | 5.859 | 6.314 | 5.857 | 6.311 | 5.865 | 21263.2 | — | 0.00% | 391.9 | 6250.0 | 100.00% |
| `trap` | `extreme_trap` | 25.00% | `UpfrontOnly` | 0.428 | 4.298 | 4.981 | 4.291 | 4.978 | 4.269 | 10137.4 | — | 0.00% | 0.0 | 0.0 | 0.00% |
| `false_alarm` | `uncorrelated` | 15.00% | `WaldSPRT` | 1.000 | 3.181 | 5.626 | 3.177 | 5.622 | 3.305 | 14181.1 | 70.00% | 0.00% | 0.0 | 0.0 | 100.00% |
| `false_alarm` | `uncorrelated` | 15.00% | `NaiveWindow` | 1.000 | 3.681 | 4.285 | 3.677 | 4.282 | 3.715 | 14762.2 | 70.00% | 100.00% | 4.9 | 271.4 | 100.00% |
| `false_alarm` | `uncorrelated` | 15.00% | `BudgetOnly` | 1.000 | 3.275 | 4.051 | 3.263 | 4.048 | 3.302 | 14181.1 | 70.00% | 0.00% | 225.1 | 3752.3 | 100.00% |
| `false_alarm` | `uncorrelated` | 15.00% | `UpfrontOnly` | 0.952 | 3.220 | 4.519 | 3.216 | 4.515 | 3.283 | 9740.6 | 0.00% | 0.00% | 0.0 | 0.0 | 0.00% |
| `false_alarm` | `uncorrelated` | 25.00% | `WaldSPRT` | 0.992 | 6.075 | 6.685 | 6.072 | 6.683 | 4.872 | 15388.3 | 42.00% | 0.00% | 0.0 | 0.0 | 62.00% |
| `false_alarm` | `uncorrelated` | 25.00% | `NaiveWindow` | 1.000 | 6.695 | 7.119 | 6.692 | 7.117 | 6.682 | 22189.6 | 74.00% | 100.00% | 96.5 | 1791.6 | 100.00% |
| `false_alarm` | `uncorrelated` | 25.00% | `BudgetOnly` | 0.992 | 6.208 | 6.876 | 6.206 | 6.873 | 5.060 | 15388.3 | 42.00% | 0.00% | 385.1 | 6251.8 | 62.00% |
| `false_alarm` | `uncorrelated` | 25.00% | `UpfrontOnly` | 0.962 | 2.806 | 3.458 | 2.803 | 3.456 | 2.809 | 6459.6 | 0.00% | 0.00% | 0.0 | 0.0 | 0.00% |
| `standard` | `adversarial` | 10.00% | `WaldSPRT` | 1.000 | 2.568 | 3.334 | 2.565 | 3.331 | 2.665 | 9738.7 | — | 16.00% | 1.0 | 123.8 | 100.00% |
| `standard` | `adversarial` | 10.00% | `NaiveWindow` | 1.000 | 2.928 | 3.236 | 2.925 | 3.083 | 2.926 | 10193.9 | — | 100.00% | 2.1 | 142.8 | 100.00% |
| `standard` | `adversarial` | 10.00% | `BudgetOnly` | 1.000 | 2.538 | 2.694 | 2.535 | 2.691 | 2.546 | 9653.5 | — | 0.00% | 128.9 | 2502.0 | 100.00% |
| `standard` | `adversarial` | 10.00% | `UpfrontOnly` | 0.934 | 4.442 | 5.064 | 4.439 | 5.061 | 4.390 | 13003.2 | — | 0.00% | 0.0 | 0.0 | 0.00% |
| `standard` | `adversarial` | 15.00% | `WaldSPRT` | 1.000 | 3.345 | 5.141 | 3.342 | 5.137 | 3.429 | 14198.1 | — | 0.00% | 0.0 | 0.0 | 100.00% |
| `standard` | `adversarial` | 15.00% | `NaiveWindow` | 1.000 | 3.747 | 3.978 | 3.743 | 3.974 | 3.758 | 14779.4 | — | 100.00% | 4.6 | 263.5 | 100.00% |
| `standard` | `adversarial` | 15.00% | `BudgetOnly` | 1.000 | 3.326 | 3.806 | 3.323 | 3.803 | 3.342 | 14198.1 | — | 0.00% | 224.8 | 3752.9 | 100.00% |
| `standard` | `adversarial` | 15.00% | `UpfrontOnly` | 0.940 | 3.483 | 5.061 | 3.480 | 5.058 | 3.579 | 9645.8 | — | 0.00% | 0.0 | 0.0 | 0.00% |
| `standard` | `adversarial` | 25.00% | `WaldSPRT` | 0.994 | 6.191 | 7.393 | 6.188 | 7.389 | 5.181 | 16195.9 | — | 2.00% | 1.0 | 82.0 | 68.00% |
| `standard` | `adversarial` | 25.00% | `NaiveWindow` | 1.000 | 6.489 | 6.686 | 6.486 | 6.684 | 6.393 | 21686.7 | — | 98.00% | 66.4 | 1302.2 | 98.00% |
| `standard` | `adversarial` | 25.00% | `BudgetOnly` | 0.994 | 6.159 | 6.710 | 6.154 | 6.708 | 5.098 | 16184.9 | — | 0.00% | 389.7 | 6254.6 | 68.00% |
| `standard` | `adversarial` | 25.00% | `UpfrontOnly` | 0.974 | 2.988 | 3.792 | 2.981 | 3.790 | 2.948 | 6370.0 | — | 0.00% | 0.0 | 0.0 | 0.00% |

False-positive cutover is the share of uncorrelated queries that took a mid-search cutover (detector or hard budget) when UpfrontOnly HNSW already returned Recall@10 = 1. Detector fire is reported separately because the shared `alpha_lat` budget can cut over even when the collapse detector stays quiet. Time-to-detect averages hops and distance evaluations only over queries where that policy's trigger fired.

### Honest verdict

- WaldSPRT trap-mean Recall@10=0.976, p50=5.280 ms, detector fire=10.0%, time-to-detect=73.7 evals / 1.0 hops.
- NaiveWindow trap-mean Recall@10=0.975, p50=5.578 ms, detector fire=100.0%, time-to-detect=304.9 evals / 8.3 hops.
- False-alarm FP cutover: WaldSPRT 56.00% vs NaiveWindow 72.00%; uncorrelated detector fire WaldSPRT 0.0% vs NaiveWindow 100.0%; uncorrelated p50 WaldSPRT 4.628 ms vs NaiveWindow 5.188 ms.
- Time-to-detect is averaged only over queries where the detector itself fired. WaldSPRT uses the v4 first-window rule (W=24) and then stops observing, so a low trap fire rate means most trap queries fall through to the hard work-budget backstop.
- Honest verdict: mixed result. WaldSPRT wins on trap p50 0.298 ms faster, false-alarm FP 16.00 pp lower, uncorrelated p50 0.560 ms faster, uncorrelated detector fire 100.0 pp lower; NaiveWindow wins on trap detector fire 90.0 pp higher. Neither detector dominates recall, latency, false-alarm rate, and time-to-detect together.
- BudgetOnly trap-mean Recall@10=0.976, p50=5.128 ms. UpfrontOnly trap-mean Recall@10=0.455, p50=4.383 ms.

## Experiment 2 — Scaling curve

`hard_intrinsic`, **D=384**, **Q=30**, equality predicates, regimes `adversarial, uncorrelated`, selectivities 1.00%, 5.00%, 10.00%, 25.00%. Scaling uses M=16, efConstruction=128, efSearch=100 so the 50K–200K curve stays inside a practical CPU wall-time budget.

### Build parameters and unfiltered HNSW Recall@10

| N | M | efConstruction | efSearch | Build wall s | Build CPU s | Unfiltered Recall@10 | Atlas K |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 50000 | 16 | 128 | 100 | 73.30 | 73.29 | 0.9867 | 514 |
| 100000 | 16 | 128 | 100 | 158.04 | 158.02 | 0.9533 | 727 |
| 200000 | 16 | 128 | 100 | 329.79 | 329.75 | 0.8733 | 1029 |

### N=50000

| Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM vs graph | RAM vs graph+FP32 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.602 | 0.793 | 0.599 | 0.790 | 0.623 | 500.5 | 76800000 | 2.259 | 0.693 |
| `adversarial` | 1.00% | `BitsetHNSW` | 0.870 | 36.637 | 41.161 | 36.631 | 41.155 | 36.096 | 32869.0 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `RACORN1` | 0.870 | 24.016 | 28.296 | 24.010 | 27.979 | 24.113 | 33438.1 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.938 | 0.979 | 0.934 | 0.975 | 0.899 | 500.5 | 116176232 | 1.158 | 1.049 |
| `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 3.163 | 3.279 | 3.157 | 3.268 | 3.096 | 2501.6 | 76800000 | 2.259 | 0.693 |
| `adversarial` | 5.00% | `BitsetHNSW` | 0.890 | 15.453 | 18.386 | 15.448 | 18.381 | 15.425 | 18385.1 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `RACORN1` | 0.883 | 10.366 | 12.595 | 10.363 | 12.589 | 10.482 | 18278.7 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.978 | 3.444 | 2.975 | 3.440 | 3.070 | 3220.4 | 116176232 | 1.158 | 1.049 |
| `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 4.069 | 4.284 | 4.066 | 4.279 | 4.074 | 5003.4 | 76800000 | 2.259 | 0.693 |
| `adversarial` | 10.00% | `BitsetHNSW` | 0.923 | 9.281 | 11.814 | 9.273 | 11.787 | 9.207 | 11993.7 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `RACORN1` | 0.923 | 7.755 | 8.532 | 7.752 | 8.528 | 7.737 | 12112.8 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 4.571 | 5.589 | 4.568 | 5.586 | 4.651 | 8602.4 | 116176232 | 1.158 | 1.049 |
| `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 7.879 | 10.280 | 7.875 | 10.276 | 8.094 | 12509.5 | 76800000 | 2.259 | 0.693 |
| `adversarial` | 25.00% | `BitsetHNSW` | 0.957 | 5.758 | 6.433 | 5.754 | 6.430 | 5.718 | 5451.5 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `RACORN1` | 0.957 | 5.275 | 5.963 | 5.261 | 5.959 | 5.238 | 5504.3 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 6.885 | 8.402 | 6.882 | 8.398 | 7.041 | 18283.4 | 116176232 | 1.158 | 1.049 |
| `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.310 | 0.468 | 0.307 | 0.465 | 0.317 | 504.9 | 76800000 | 2.259 | 0.693 |
| `uncorrelated` | 1.00% | `BitsetHNSW` | 0.867 | 22.709 | 26.911 | 22.699 | 26.900 | 22.772 | 32392.3 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `RACORN1` | 0.870 | 12.176 | 14.208 | 12.173 | 14.206 | 12.377 | 32695.7 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.337 | 0.371 | 0.334 | 0.369 | 0.337 | 504.9 | 116176232 | 1.158 | 1.049 |
| `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.606 | 1.766 | 1.603 | 1.763 | 1.609 | 2504.8 | 76800000 | 2.259 | 0.693 |
| `uncorrelated` | 5.00% | `BitsetHNSW` | 0.900 | 9.823 | 11.915 | 9.820 | 11.906 | 9.781 | 18082.9 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `RACORN1` | 0.903 | 6.534 | 7.266 | 6.531 | 7.260 | 6.569 | 17953.2 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.064 | 2.511 | 2.061 | 2.508 | 2.179 | 3274.2 | 116176232 | 1.158 | 1.049 |
| `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 3.036 | 3.225 | 3.033 | 3.222 | 3.051 | 5005.0 | 76800000 | 2.259 | 0.693 |
| `uncorrelated` | 10.00% | `BitsetHNSW` | 0.943 | 6.492 | 7.434 | 6.488 | 7.431 | 6.487 | 11709.1 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `RACORN1` | 0.943 | 4.998 | 5.569 | 4.995 | 5.566 | 4.990 | 11839.6 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.198 | 3.920 | 3.195 | 3.917 | 3.285 | 8580.1 | 116176232 | 1.158 | 1.049 |
| `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 6.714 | 7.703 | 6.710 | 7.700 | 6.750 | 12504.7 | 76800000 | 2.259 | 0.693 |
| `uncorrelated` | 25.00% | `BitsetHNSW` | 0.963 | 4.451 | 5.073 | 4.448 | 5.062 | 4.431 | 5571.8 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `RACORN1` | 0.963 | 3.727 | 4.247 | 3.724 | 4.244 | 3.766 | 5621.3 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 5.395 | 5.652 | 5.392 | 5.649 | 5.406 | 18782.5 | 116176232 | 1.158 | 1.049 |

| Regime | Selectivity | Atlas p50 ms | ExactSIMD p50 ms | BitsetHNSW p50 ms | Speedup vs ExactSIMD | Speedup vs BitsetHNSW |
|---|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | 0.938 | 0.602 | 36.637 | 0.64× | 39.07× |
| `adversarial` | 5.00% | 2.978 | 3.163 | 15.453 | 1.06× | 5.19× |
| `adversarial` | 10.00% | 4.571 | 4.069 | 9.281 | 0.89× | 2.03× |
| `adversarial` | 25.00% | 6.885 | 7.879 | 5.758 | 1.14× | 0.84× |
| `uncorrelated` | 1.00% | 0.337 | 0.310 | 22.709 | 0.92× | 67.48× |
| `uncorrelated` | 5.00% | 2.064 | 1.606 | 9.823 | 0.78× | 4.76× |
| `uncorrelated` | 10.00% | 3.198 | 3.036 | 6.492 | 0.95× | 2.03× |
| `uncorrelated` | 25.00% | 5.395 | 6.714 | 4.451 | 1.24× | 0.82× |

Atlas RAM at N=50000: atlas **908008 bytes**, sidecar **2400000 bytes**, method **39376232 bytes** plus FP32 vectors.

### N=100000

| Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM vs graph | RAM vs graph+FP32 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 1.216 | 1.266 | 1.213 | 1.253 | 1.213 | 1000.6 | 153600000 | 2.259 | 0.693 |
| `adversarial` | 1.00% | `BitsetHNSW` | 0.760 | 28.032 | 36.059 | 28.028 | 35.910 | 28.538 | 40916.1 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `RACORN1` | 0.740 | 26.053 | 30.306 | 26.049 | 30.298 | 26.182 | 41406.8 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.997 | 1.901 | 2.243 | 1.898 | 2.239 | 1.816 | 1719.1 | 231879260 | 1.151 | 1.046 |
| `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 5.443 | 5.547 | 5.440 | 5.542 | 5.438 | 5002.1 | 153600000 | 2.259 | 0.693 |
| `adversarial` | 5.00% | `BitsetHNSW` | 0.887 | 16.198 | 19.104 | 16.194 | 19.093 | 16.580 | 20780.6 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `RACORN1` | 0.883 | 12.953 | 14.234 | 12.951 | 14.230 | 13.028 | 20672.2 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.997 | 5.598 | 6.140 | 5.595 | 6.136 | 5.710 | 8697.9 | 231879260 | 1.151 | 1.046 |
| `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 9.513 | 10.334 | 9.509 | 10.329 | 9.556 | 10004.5 | 153600000 | 2.259 | 0.693 |
| `adversarial` | 10.00% | `BitsetHNSW` | 0.960 | 13.979 | 16.251 | 13.976 | 16.246 | 13.789 | 12262.4 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `RACORN1` | 0.960 | 11.865 | 13.491 | 11.861 | 13.488 | 11.724 | 12352.3 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 8.974 | 9.693 | 8.967 | 9.690 | 9.033 | 15953.7 | 231879260 | 1.151 | 1.046 |
| `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 23.924 | 27.675 | 23.921 | 27.662 | 24.256 | 25011.7 | 153600000 | 2.259 | 0.693 |
| `adversarial` | 25.00% | `BitsetHNSW` | 0.970 | 11.737 | 12.907 | 11.730 | 12.904 | 11.666 | 4244.7 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `RACORN1` | 0.970 | 10.572 | 11.517 | 10.568 | 11.514 | 10.543 | 4314.7 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.990 | 11.112 | 16.484 | 11.105 | 16.481 | 12.006 | 10733.1 | 231879260 | 1.151 | 1.046 |
| `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.619 | 0.663 | 0.616 | 0.660 | 0.618 | 1004.9 | 153600000 | 2.259 | 0.693 |
| `uncorrelated` | 1.00% | `BitsetHNSW` | 0.730 | 27.695 | 35.423 | 27.685 | 35.420 | 28.124 | 40091.4 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `RACORN1` | 0.757 | 23.130 | 26.512 | 23.127 | 26.509 | 23.071 | 40927.0 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.320 | 1.470 | 1.318 | 1.467 | 1.254 | 1798.1 | 231879260 | 1.151 | 1.046 |
| `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 3.751 | 4.004 | 3.748 | 4.000 | 3.758 | 5005.5 | 153600000 | 2.259 | 0.693 |
| `uncorrelated` | 5.00% | `BitsetHNSW` | 0.923 | 13.186 | 15.503 | 13.178 | 15.500 | 13.419 | 20986.2 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `RACORN1` | 0.910 | 10.084 | 11.546 | 10.081 | 11.542 | 10.145 | 20695.7 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.728 | 4.315 | 3.725 | 4.311 | 3.869 | 8753.6 | 231879260 | 1.151 | 1.046 |
| `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 7.423 | 7.734 | 7.420 | 7.569 | 7.418 | 10004.2 | 153600000 | 2.259 | 0.693 |
| `uncorrelated` | 10.00% | `BitsetHNSW` | 0.937 | 12.204 | 15.829 | 12.196 | 15.823 | 12.199 | 12504.5 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `RACORN1` | 0.937 | 13.146 | 14.862 | 13.141 | 14.856 | 13.080 | 12626.2 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 8.615 | 10.579 | 8.578 | 10.573 | 8.800 | 15872.9 | 231879260 | 1.151 | 1.046 |
| `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 22.508 | 32.417 | 22.505 | 32.411 | 24.974 | 25004.5 | 153600000 | 2.259 | 0.693 |
| `uncorrelated` | 25.00% | `BitsetHNSW` | 0.970 | 9.122 | 10.089 | 9.119 | 10.086 | 9.168 | 4129.8 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `RACORN1` | 0.970 | 8.372 | 9.095 | 8.370 | 9.085 | 8.358 | 4198.0 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.977 | 8.931 | 13.946 | 8.928 | 13.942 | 9.451 | 7836.9 | 231879260 | 1.151 | 1.046 |

| Regime | Selectivity | Atlas p50 ms | ExactSIMD p50 ms | BitsetHNSW p50 ms | Speedup vs ExactSIMD | Speedup vs BitsetHNSW |
|---|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | 1.901 | 1.216 | 28.032 | 0.64× | 14.74× |
| `adversarial` | 5.00% | 5.598 | 5.443 | 16.198 | 0.97× | 2.89× |
| `adversarial` | 10.00% | 8.974 | 9.513 | 13.979 | 1.06× | 1.56× |
| `adversarial` | 25.00% | 11.112 | 23.924 | 11.737 | 2.15× | 1.06× |
| `uncorrelated` | 1.00% | 1.320 | 0.619 | 27.695 | 0.47× | 20.97× |
| `uncorrelated` | 5.00% | 3.728 | 3.751 | 13.186 | 1.01× | 3.54× |
| `uncorrelated` | 10.00% | 8.615 | 7.423 | 12.204 | 0.86× | 1.42× |
| `uncorrelated` | 25.00% | 8.931 | 22.508 | 9.122 | 2.52× | 1.02× |

Atlas RAM at N=100000: atlas **1342844 bytes**, sidecar **4800000 bytes**, method **78279260 bytes** plus FP32 vectors.

### N=200000

| Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM vs graph | RAM vs graph+FP32 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 2.069 | 2.354 | 2.066 | 2.351 | 2.081 | 2000.8 | 307200000 | 2.259 | 0.693 |
| `adversarial` | 1.00% | `BitsetHNSW` | 0.710 | 31.328 | 36.680 | 31.324 | 36.676 | 31.624 | 44244.3 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `RACORN1` | 0.667 | 23.980 | 27.839 | 23.977 | 27.836 | 24.051 | 44195.5 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.003 | 3.190 | 2.999 | 3.186 | 2.954 | 3307.1 | 462763908 | 1.144 | 1.044 |
| `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 9.638 | 10.352 | 9.635 | 10.347 | 9.693 | 10005.3 | 307200000 | 2.259 | 0.693 |
| `adversarial` | 5.00% | `BitsetHNSW` | 0.923 | 21.487 | 26.524 | 21.484 | 26.521 | 21.115 | 21702.5 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `RACORN1` | 0.930 | 17.398 | 20.942 | 17.394 | 20.939 | 17.239 | 21830.3 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 9.470 | 12.334 | 9.467 | 12.331 | 9.544 | 16240.8 | 462763908 | 1.144 | 1.044 |
| `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 19.902 | 25.126 | 19.891 | 25.118 | 20.337 | 20010.1 | 307200000 | 2.259 | 0.693 |
| `adversarial` | 10.00% | `BitsetHNSW` | 0.963 | 16.176 | 18.904 | 16.173 | 18.901 | 15.758 | 9574.4 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `RACORN1` | 0.963 | 14.515 | 16.832 | 14.512 | 16.829 | 14.206 | 9760.0 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 14.038 | 15.131 | 14.034 | 15.106 | 14.044 | 26775.3 | 462763908 | 1.144 | 1.044 |
| `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 56.798 | 67.176 | 56.793 | 66.830 | 57.132 | 50020.0 | 307200000 | 2.259 | 0.693 |
| `adversarial` | 25.00% | `BitsetHNSW` | 0.967 | 14.193 | 19.255 | 14.160 | 19.247 | 14.356 | 2614.7 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `RACORN1` | 0.967 | 13.370 | 19.126 | 13.361 | 19.120 | 13.779 | 2691.7 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.967 | 14.149 | 20.157 | 14.144 | 20.153 | 14.627 | 4418.1 | 462763908 | 1.144 | 1.044 |
| `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 1.217 | 1.281 | 1.214 | 1.278 | 1.218 | 2010.6 | 307200000 | 2.259 | 0.693 |
| `uncorrelated` | 1.00% | `BitsetHNSW` | 0.753 | 27.238 | 33.652 | 27.235 | 33.641 | 27.426 | 43135.4 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `RACORN1` | 0.743 | 22.476 | 27.261 | 22.467 | 27.258 | 22.211 | 44329.3 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.117 | 2.265 | 2.114 | 2.261 | 2.014 | 3147.2 | 462763908 | 1.144 | 1.044 |
| `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 7.208 | 7.619 | 7.204 | 7.612 | 7.210 | 10010.2 | 307200000 | 2.259 | 0.693 |
| `uncorrelated` | 5.00% | `BitsetHNSW` | 0.963 | 16.988 | 20.032 | 16.984 | 20.027 | 16.987 | 20768.6 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `RACORN1` | 0.967 | 14.254 | 16.324 | 14.250 | 16.195 | 13.908 | 21073.1 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 6.382 | 7.032 | 6.379 | 7.029 | 6.524 | 16144.2 | 462763908 | 1.144 | 1.044 |
| `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 17.065 | 21.365 | 17.051 | 21.344 | 17.313 | 20010.7 | 307200000 | 2.259 | 0.693 |
| `uncorrelated` | 10.00% | `BitsetHNSW` | 0.967 | 11.693 | 13.643 | 11.690 | 13.640 | 11.859 | 9235.1 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `RACORN1` | 0.967 | 10.199 | 13.720 | 10.195 | 13.717 | 10.378 | 9387.6 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 10.369 | 12.606 | 10.366 | 12.603 | 10.521 | 27459.6 | 462763908 | 1.144 | 1.044 |
| `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 48.362 | 62.259 | 48.329 | 62.246 | 49.071 | 50009.8 | 307200000 | 2.259 | 0.693 |
| `uncorrelated` | 25.00% | `BitsetHNSW` | 0.980 | 10.861 | 11.805 | 10.857 | 11.801 | 10.925 | 2648.0 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `RACORN1` | 0.980 | 10.265 | 12.518 | 10.261 | 12.513 | 10.419 | 2722.9 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.980 | 11.076 | 13.323 | 11.072 | 13.310 | 11.185 | 2648.0 | 462763908 | 1.144 | 1.044 |

| Regime | Selectivity | Atlas p50 ms | ExactSIMD p50 ms | BitsetHNSW p50 ms | Speedup vs ExactSIMD | Speedup vs BitsetHNSW |
|---|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | 3.003 | 2.069 | 31.328 | 0.69× | 10.43× |
| `adversarial` | 5.00% | 9.470 | 9.638 | 21.487 | 1.02× | 2.27× |
| `adversarial` | 10.00% | 14.038 | 19.902 | 16.176 | 1.42× | 1.15× |
| `adversarial` | 25.00% | 14.149 | 56.798 | 14.193 | 4.01× | 1.00× |
| `uncorrelated` | 1.00% | 2.117 | 1.217 | 27.238 | 0.57× | 12.87× |
| `uncorrelated` | 5.00% | 6.382 | 7.208 | 16.988 | 1.13× | 2.66× |
| `uncorrelated` | 10.00% | 10.369 | 17.065 | 11.693 | 1.65× | 1.13× |
| `uncorrelated` | 25.00% | 11.076 | 48.362 | 10.861 | 4.37× | 0.98× |

Atlas RAM at N=200000: atlas **2017588 bytes**, sidecar **9600000 bytes**, method **155563908 bytes** plus FP32 vectors.

### Speedup versus N

| N | Mean Atlas speedup vs ExactSIMD | Mean Atlas speedup vs BitsetHNSW |
|---:|---:|---:|
| 50000 | 0.95× | 15.28× |
| 100000 | 1.21× | 5.90× |
| 200000 | 1.86× | 4.06× |

## Storage & CPU Footprint

Per-query CPU time uses `time.process_time()` (process user+sys CPU) alongside wall-clock latency, so multi-threaded ExactSIMD BLAS and single-threaded graph walks are compared on actual CPU work. On-disk sizes are serialized component bytes: `np.savez` / raw roaring blobs for uncompressed, and `np.savez_compressed` / zlib for compressed. Ratios are versus plain HNSW (`hnsw_graph + fp32_vectors`) and versus raw `fp32_vectors` alone. `ivf_lists` is unused in the v5 suite.

Ablation HNSW build: wall **90.75s**, CPU **90.73s**. Atlas build CPU **14.10s**; sidecar build CPU **0.33s**.

### Ablation on-disk components

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4237258 |
| `fp32_vectors` | 76800268 | 71129485 |
| `roaring_predicate_index` | 2001264 | 1367485 |
| `quant_1bit_sidecar` | 2400266 | 2400978 |
| `anchor_atlas` | 900316 | 848203 |
| `ivf_lists` | 0 | 0 |

### Ablation per-method disk footprint

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `WaldSPRT` | 116103864 | 79983409 | 1.048 | 1.061 | 1.512 | 1.124 |
| `NaiveWindow` | 116103864 | 79983409 | 1.048 | 1.061 | 1.512 | 1.124 |
| `BudgetOnly` | 116103864 | 79983409 | 1.048 | 1.061 | 1.512 | 1.124 |
| `UpfrontOnly` | 112803282 | 76734228 | 1.018 | 1.018 | 1.469 | 1.079 |

### Ablation mean CPU vs wall

| Policy | Mean wall p50 ms | Mean CPU p50 ms | Mean CPU mean ms |
|---|---:|---:|---:|
| `WaldSPRT` | 4.560 | 4.557 | 4.319 |
| `NaiveWindow` | 4.957 | 4.953 | 4.953 |
| `BudgetOnly` | 4.537 | 4.533 | 4.255 |
| `UpfrontOnly` | 3.672 | 3.668 | 3.692 |

### Scaling N=50000 storage and build CPU

Build wall **73.30s**, build CPU **73.29s**.

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 34001750 | 4262576 |
| `fp32_vectors` | 76800268 | 71129485 |
| `roaring_predicate_index` | 2001264 | 1367485 |
| `quant_1bit_sidecar` | 2400266 | 2400978 |
| `anchor_atlas` | 900316 | 848203 |
| `ivf_lists` | 0 | 0 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 78801532 | 72496970 | 0.711 | 0.962 | 1.026 | 1.019 |
| `BitsetHNSW` | 112803282 | 76759546 | 1.018 | 1.018 | 1.469 | 1.079 |
| `RACORN1` | 112803282 | 76759546 | 1.018 | 1.018 | 1.469 | 1.079 |
| `AtlasAdaptiveHNSW+QuantCutover` | 116103864 | 80008727 | 1.048 | 1.061 | 1.512 | 1.125 |

| Method | Mean wall p50 ms | Mean CPU p50 ms | Mean CPU mean ms |
|---|---:|---:|---:|
| `ExactSIMD` | 3.422 | 3.419 | 3.452 |
| `BitsetHNSW` | 13.825 | 13.820 | 13.740 |
| `RACORN1` | 9.356 | 9.351 | 9.409 |
| `AtlasAdaptiveHNSW+QuantCutover` | 3.296 | 3.293 | 3.359 |

### Scaling N=100000 storage and build CPU

Build wall **158.04s**, build CPU **158.02s**.

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 68001750 | 9155148 |
| `fp32_vectors` | 153600268 | 142258833 |
| `roaring_predicate_index` | 4078648 | 2828006 |
| `quant_1bit_sidecar` | 4800266 | 4801709 |
| `anchor_atlas` | 1337544 | 1263973 |
| `ivf_lists` | 0 | 0 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 157678916 | 145086839 | 0.712 | 0.958 | 1.027 | 1.020 |
| `BitsetHNSW` | 225680666 | 154241987 | 1.018 | 1.019 | 1.469 | 1.084 |
| `RACORN1` | 225680666 | 154241987 | 1.018 | 1.019 | 1.469 | 1.084 |
| `AtlasAdaptiveHNSW+QuantCutover` | 231818476 | 160307669 | 1.046 | 1.059 | 1.509 | 1.127 |

| Method | Mean wall p50 ms | Mean CPU p50 ms | Mean CPU mean ms |
|---|---:|---:|---:|
| `ExactSIMD` | 9.300 | 9.296 | 9.654 |
| `BitsetHNSW` | 16.519 | 16.513 | 16.685 |
| `RACORN1` | 14.522 | 14.518 | 14.516 |
| `AtlasAdaptiveHNSW+QuantCutover` | 6.273 | 6.264 | 6.492 |

### Scaling N=200000 storage and build CPU

Build wall **329.79s**, build CPU **329.75s**.

| Component | Raw bytes | Compressed bytes |
|---|---:|---:|
| `hnsw_graph` | 136001750 | 19167787 |
| `fp32_vectors` | 307200268 | 284519600 |
| `roaring_predicate_index` | 7983984 | 5489116 |
| `quant_1bit_sidecar` | 9600266 | 9603177 |
| `anchor_atlas` | 2025016 | 1920398 |
| `ivf_lists` | 0 | 0 |

| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |
|---|---:|---:|---:|---:|---:|---:|
| `ExactSIMD` | 315184252 | 290008716 | 0.711 | 0.955 | 1.026 | 1.019 |
| `BitsetHNSW` | 451186002 | 309176503 | 1.018 | 1.018 | 1.469 | 1.087 |
| `RACORN1` | 451186002 | 309176503 | 1.018 | 1.018 | 1.469 | 1.087 |
| `AtlasAdaptiveHNSW+QuantCutover` | 462811284 | 320700078 | 1.044 | 1.056 | 1.507 | 1.127 |

| Method | Mean wall p50 ms | Mean CPU p50 ms | Mean CPU mean ms |
|---|---:|---:|---:|
| `ExactSIMD` | 20.282 | 20.273 | 20.507 |
| `BitsetHNSW` | 18.746 | 18.739 | 18.756 |
| `RACORN1` | 15.807 | 15.802 | 15.774 |
| `AtlasAdaptiveHNSW+QuantCutover` | 8.825 | 8.822 | 8.926 |
