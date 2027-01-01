# Filtered ANN Lab — v5 Benchmark Report

v5 suite: trigger ablation on **N=50000**, **D=384**, **Q=50** `hard_intrinsic`, plus scaling **N=50000 → 100000 → 200000**, **Q=30**. Wall time **943.63s**.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

## Experiment 1 — Trigger-mechanism ablation

Shared graph `M=16`, `efConstruction=200`, `efSearch=100`. Build **85.22s**. Unfiltered Recall@10 = **0.9680**. Atlas `K=514` (**908008 bytes**), 1-bit sidecar **2400000 bytes**. Exact-scan floor held at **512** so 10%–25% cells exercise the mid-search trigger rather than the v4 cardinality floor.

Policies vary only the mid-search trigger: `WaldSPRT`, `NaiveWindow` (W=30, pass rate < 5%), `BudgetOnly`, and `UpfrontOnly`.

### Extreme-trap generator checks

| Selectivity | Local k | Mean local match rate | Max local match rate | Mean global selectivity |
|---:|---:|---:|---:|---:|
| 15.00% | 500 | 0.00% | 0.00% | 15.00% |
| 25.00% | 500 | 0.00% | 0.00% | 25.00% |

### Ablation cells

| Family | Regime | Selectivity | Policy | Recall@10 | p50 ms | p99 ms | Mean dist evals | FP cutover | Detector fire | Time-to-detect hops | Time-to-detect evals | Mid-search cutover |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `trap` | `extreme_trap` | 15.00% | `WaldSPRT` | 0.986 | 4.084 | 4.798 | 14237.5 | — | 4.00% | 1.0 | 63.0 | 100.00% |
| `trap` | `extreme_trap` | 15.00% | `NaiveWindow` | 0.984 | 4.431 | 4.546 | 14771.6 | — | 100.00% | 2.6 | 172.1 | 100.00% |
| `trap` | `extreme_trap` | 15.00% | `BudgetOnly` | 0.986 | 4.017 | 4.154 | 14216.9 | — | 0.00% | 223.8 | 3750.0 | 100.00% |
| `trap` | `extreme_trap` | 15.00% | `UpfrontOnly` | 0.482 | 3.559 | 4.018 | 12920.5 | — | 0.00% | 0.0 | 0.0 | 0.00% |
| `trap` | `extreme_trap` | 25.00% | `WaldSPRT` | 0.966 | 5.502 | 6.513 | 21350.3 | — | 16.00% | 1.0 | 84.4 | 100.00% |
| `trap` | `extreme_trap` | 25.00% | `NaiveWindow` | 0.966 | 5.967 | 6.888 | 21898.4 | — | 100.00% | 14.0 | 437.6 | 100.00% |
| `trap` | `extreme_trap` | 25.00% | `BudgetOnly` | 0.966 | 6.001 | 6.766 | 21263.2 | — | 0.00% | 391.9 | 6250.0 | 100.00% |
| `trap` | `extreme_trap` | 25.00% | `UpfrontOnly` | 0.428 | 4.048 | 4.498 | 10137.4 | — | 0.00% | 0.0 | 0.0 | 0.00% |
| `false_alarm` | `uncorrelated` | 15.00% | `WaldSPRT` | 1.000 | 3.040 | 3.291 | 14181.1 | 70.00% | 0.00% | 0.0 | 0.0 | 100.00% |
| `false_alarm` | `uncorrelated` | 15.00% | `NaiveWindow` | 1.000 | 3.454 | 3.596 | 14762.2 | 70.00% | 100.00% | 4.9 | 271.4 | 100.00% |
| `false_alarm` | `uncorrelated` | 15.00% | `BudgetOnly` | 1.000 | 3.099 | 3.458 | 14181.1 | 70.00% | 0.00% | 225.1 | 3752.3 | 100.00% |
| `false_alarm` | `uncorrelated` | 15.00% | `UpfrontOnly` | 0.952 | 2.902 | 3.396 | 9740.6 | 0.00% | 0.00% | 0.0 | 0.0 | 0.00% |
| `false_alarm` | `uncorrelated` | 25.00% | `WaldSPRT` | 0.992 | 8.192 | 11.179 | 15388.3 | 42.00% | 0.00% | 0.0 | 0.0 | 62.00% |
| `false_alarm` | `uncorrelated` | 25.00% | `NaiveWindow` | 1.000 | 7.612 | 8.885 | 22189.6 | 74.00% | 100.00% | 96.5 | 1791.6 | 100.00% |
| `false_alarm` | `uncorrelated` | 25.00% | `BudgetOnly` | 0.992 | 7.257 | 7.984 | 15388.3 | 42.00% | 0.00% | 385.1 | 6251.8 | 62.00% |
| `false_alarm` | `uncorrelated` | 25.00% | `UpfrontOnly` | 0.962 | 3.368 | 4.146 | 6459.6 | 0.00% | 0.00% | 0.0 | 0.0 | 0.00% |
| `standard` | `adversarial` | 10.00% | `WaldSPRT` | 1.000 | 2.880 | 4.093 | 9738.7 | — | 16.00% | 1.0 | 123.8 | 100.00% |
| `standard` | `adversarial` | 10.00% | `NaiveWindow` | 1.000 | 3.068 | 3.415 | 10193.9 | — | 100.00% | 2.1 | 142.8 | 100.00% |
| `standard` | `adversarial` | 10.00% | `BudgetOnly` | 1.000 | 2.667 | 2.793 | 9653.5 | — | 0.00% | 128.9 | 2502.0 | 100.00% |
| `standard` | `adversarial` | 10.00% | `UpfrontOnly` | 0.934 | 5.170 | 6.016 | 13003.2 | — | 0.00% | 0.0 | 0.0 | 0.00% |
| `standard` | `adversarial` | 15.00% | `WaldSPRT` | 1.000 | 3.854 | 5.609 | 14198.1 | — | 0.00% | 0.0 | 0.0 | 100.00% |
| `standard` | `adversarial` | 15.00% | `NaiveWindow` | 1.000 | 3.796 | 4.215 | 14779.4 | — | 100.00% | 4.6 | 263.5 | 100.00% |
| `standard` | `adversarial` | 15.00% | `BudgetOnly` | 1.000 | 3.330 | 4.352 | 14198.1 | — | 0.00% | 224.8 | 3752.9 | 100.00% |
| `standard` | `adversarial` | 15.00% | `UpfrontOnly` | 0.940 | 3.315 | 4.202 | 9645.8 | — | 0.00% | 0.0 | 0.0 | 0.00% |
| `standard` | `adversarial` | 25.00% | `WaldSPRT` | 0.994 | 5.568 | 7.225 | 16195.9 | — | 2.00% | 1.0 | 82.0 | 68.00% |
| `standard` | `adversarial` | 25.00% | `NaiveWindow` | 1.000 | 6.090 | 6.577 | 21686.7 | — | 98.00% | 66.4 | 1302.2 | 98.00% |
| `standard` | `adversarial` | 25.00% | `BudgetOnly` | 0.994 | 5.620 | 5.977 | 16184.9 | — | 0.00% | 389.7 | 6254.6 | 68.00% |
| `standard` | `adversarial` | 25.00% | `UpfrontOnly` | 0.974 | 2.642 | 3.313 | 6370.0 | — | 0.00% | 0.0 | 0.0 | 0.00% |

False-positive cutover is the share of uncorrelated queries that took a mid-search cutover (detector or hard budget) when UpfrontOnly HNSW already returned Recall@10 = 1. Detector fire is reported separately because the shared `alpha_lat` budget can cut over even when the collapse detector stays quiet. Time-to-detect averages hops and distance evaluations only over queries where that policy's trigger fired.

### Honest verdict

- WaldSPRT trap-mean Recall@10=0.976, p50=4.793 ms, detector fire=10.0%, time-to-detect=73.7 evals / 1.0 hops.
- NaiveWindow trap-mean Recall@10=0.975, p50=5.199 ms, detector fire=100.0%, time-to-detect=304.9 evals / 8.3 hops.
- False-alarm FP cutover: WaldSPRT 56.00% vs NaiveWindow 72.00%; uncorrelated detector fire WaldSPRT 0.0% vs NaiveWindow 100.0%; uncorrelated p50 WaldSPRT 5.616 ms vs NaiveWindow 5.533 ms.
- Time-to-detect is averaged only over queries where the detector itself fired. WaldSPRT uses the v4 first-window rule (W=24) and then stops observing, so a low trap fire rate means most trap queries fall through to the hard work-budget backstop.
- Honest verdict: mixed result. WaldSPRT wins on trap p50 0.406 ms faster, false-alarm FP 16.00 pp lower, uncorrelated detector fire 100.0 pp lower; NaiveWindow wins on trap detector fire 90.0 pp higher. Neither detector dominates recall, latency, false-alarm rate, and time-to-detect together.
- BudgetOnly trap-mean Recall@10=0.976, p50=5.009 ms. UpfrontOnly trap-mean Recall@10=0.455, p50=3.804 ms.

## Experiment 2 — Scaling curve

`hard_intrinsic`, **D=384**, **Q=30**, equality predicates, regimes `adversarial, uncorrelated`, selectivities 1.00%, 5.00%, 10.00%, 25.00%. Scaling uses M=16, efConstruction=128, efSearch=100 so the 50K–200K curve stays inside a practical CPU wall-time budget.

### Build parameters and unfiltered HNSW Recall@10

| N | M | efConstruction | efSearch | Build s | Unfiltered Recall@10 | Atlas K |
|---:|---:|---:|---:|---:|---:|---:|
| 50000 | 16 | 128 | 100 | 70.23 | 0.9867 | 514 |
| 100000 | 16 | 128 | 100 | 151.20 | 0.9533 | 727 |
| 200000 | 16 | 128 | 100 | 330.53 | 0.8733 | 1029 |

### N=50000

| Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | RAM bytes | RAM vs graph | RAM vs graph+FP32 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 0.575 | 0.607 | 500.5 | 76800000 | 2.259 | 0.693 |
| `adversarial` | 1.00% | `BitsetHNSW` | 0.870 | 21.087 | 24.631 | 32869.0 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `RACORN1` | 0.870 | 10.964 | 14.254 | 33438.1 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.618 | 0.676 | 500.5 | 116176232 | 1.158 | 1.049 |
| `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 2.294 | 2.388 | 2501.6 | 76800000 | 2.259 | 0.693 |
| `adversarial` | 5.00% | `BitsetHNSW` | 0.890 | 14.318 | 16.061 | 18385.1 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `RACORN1` | 0.883 | 9.340 | 10.748 | 18278.7 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.027 | 3.477 | 3334.8 | 116176232 | 1.158 | 1.049 |
| `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 4.251 | 4.468 | 5003.4 | 76800000 | 2.259 | 0.693 |
| `adversarial` | 10.00% | `BitsetHNSW` | 0.923 | 9.397 | 10.272 | 11993.7 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `RACORN1` | 0.923 | 7.125 | 7.894 | 12112.8 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 4.423 | 5.026 | 8809.0 | 116176232 | 1.158 | 1.049 |
| `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 7.615 | 8.243 | 12509.5 | 76800000 | 2.259 | 0.693 |
| `adversarial` | 25.00% | `BitsetHNSW` | 0.957 | 5.372 | 6.035 | 5451.5 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `RACORN1` | 0.957 | 4.920 | 5.700 | 5504.3 | 110800000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 6.815 | 7.230 | 18722.8 | 116176232 | 1.158 | 1.049 |
| `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.293 | 0.314 | 504.9 | 76800000 | 2.259 | 0.693 |
| `uncorrelated` | 1.00% | `BitsetHNSW` | 0.867 | 19.592 | 23.753 | 32392.3 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `RACORN1` | 0.870 | 10.292 | 13.805 | 32695.7 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 0.327 | 0.352 | 504.9 | 116176232 | 1.158 | 1.049 |
| `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 1.605 | 1.658 | 2504.8 | 76800000 | 2.259 | 0.693 |
| `uncorrelated` | 5.00% | `BitsetHNSW` | 0.900 | 10.851 | 11.920 | 18082.9 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `RACORN1` | 0.903 | 6.613 | 7.567 | 17953.2 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.997 | 2.028 | 2.509 | 3387.6 | 116176232 | 1.158 | 1.049 |
| `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 3.144 | 3.303 | 5005.0 | 76800000 | 2.259 | 0.693 |
| `uncorrelated` | 10.00% | `BitsetHNSW` | 0.943 | 6.205 | 7.361 | 11709.1 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `RACORN1` | 0.943 | 4.620 | 5.119 | 11839.6 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.095 | 3.577 | 8786.0 | 116176232 | 1.158 | 1.049 |
| `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 6.667 | 7.102 | 12504.7 | 76800000 | 2.259 | 0.693 |
| `uncorrelated` | 25.00% | `BitsetHNSW` | 0.963 | 4.606 | 5.517 | 5571.8 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `RACORN1` | 0.963 | 4.578 | 5.251 | 5621.3 | 110800000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 6.136 | 7.060 | 19234.3 | 116176232 | 1.158 | 1.049 |

| Regime | Selectivity | Atlas p50 ms | ExactSIMD p50 ms | BitsetHNSW p50 ms | Speedup vs ExactSIMD | Speedup vs BitsetHNSW |
|---|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | 0.618 | 0.575 | 21.087 | 0.93× | 34.13× |
| `adversarial` | 5.00% | 3.027 | 2.294 | 14.318 | 0.76× | 4.73× |
| `adversarial` | 10.00% | 4.423 | 4.251 | 9.397 | 0.96× | 2.12× |
| `adversarial` | 25.00% | 6.815 | 7.615 | 5.372 | 1.12× | 0.79× |
| `uncorrelated` | 1.00% | 0.327 | 0.293 | 19.592 | 0.90× | 59.94× |
| `uncorrelated` | 5.00% | 2.028 | 1.605 | 10.851 | 0.79× | 5.35× |
| `uncorrelated` | 10.00% | 3.095 | 3.144 | 6.205 | 1.02× | 2.00× |
| `uncorrelated` | 25.00% | 6.136 | 6.667 | 4.606 | 1.09× | 0.75× |

Atlas RAM at N=50000: atlas **908008 bytes**, sidecar **2400000 bytes**, method **39376232 bytes** plus FP32 vectors.

### N=100000

| Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | RAM bytes | RAM vs graph | RAM vs graph+FP32 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 1.221 | 1.303 | 1000.6 | 153600000 | 2.259 | 0.693 |
| `adversarial` | 1.00% | `BitsetHNSW` | 0.760 | 36.841 | 45.909 | 40916.1 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `RACORN1` | 0.740 | 26.032 | 29.604 | 41406.8 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.912 | 2.186 | 1724.0 | 231879260 | 1.151 | 1.046 |
| `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 5.329 | 5.564 | 5002.1 | 153600000 | 2.259 | 0.693 |
| `adversarial` | 5.00% | `BitsetHNSW` | 0.887 | 17.355 | 19.052 | 20780.6 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `RACORN1` | 0.883 | 13.997 | 15.588 | 20672.2 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.997 | 5.720 | 6.677 | 8724.6 | 231879260 | 1.151 | 1.046 |
| `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 9.106 | 9.814 | 10004.5 | 153600000 | 2.259 | 0.693 |
| `adversarial` | 10.00% | `BitsetHNSW` | 0.960 | 13.666 | 17.398 | 12262.4 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `RACORN1` | 0.960 | 11.990 | 13.483 | 12352.3 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 9.087 | 9.889 | 16004.8 | 231879260 | 1.151 | 1.046 |
| `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 28.387 | 33.332 | 25011.7 | 153600000 | 2.259 | 0.693 |
| `adversarial` | 25.00% | `BitsetHNSW` | 0.970 | 12.011 | 13.146 | 4244.7 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `RACORN1` | 0.970 | 11.676 | 14.572 | 4314.7 | 221600000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.990 | 14.089 | 19.906 | 8901.2 | 231879260 | 1.151 | 1.046 |
| `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 0.681 | 0.721 | 1004.9 | 153600000 | 2.259 | 0.693 |
| `uncorrelated` | 1.00% | `BitsetHNSW` | 0.730 | 27.176 | 31.416 | 40091.4 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `RACORN1` | 0.757 | 19.765 | 23.881 | 40927.0 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 1.366 | 1.547 | 1802.7 | 231879260 | 1.151 | 1.046 |
| `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 3.772 | 4.428 | 5005.5 | 153600000 | 2.259 | 0.693 |
| `uncorrelated` | 5.00% | `BitsetHNSW` | 0.923 | 15.244 | 18.275 | 20986.2 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `RACORN1` | 0.910 | 11.883 | 13.670 | 20695.7 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.997 | 4.022 | 4.605 | 8780.0 | 231879260 | 1.151 | 1.046 |
| `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 7.448 | 7.702 | 10004.2 | 153600000 | 2.259 | 0.693 |
| `uncorrelated` | 10.00% | `BitsetHNSW` | 0.937 | 11.808 | 13.447 | 12504.5 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `RACORN1` | 0.937 | 10.035 | 11.164 | 12626.2 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.997 | 7.272 | 7.751 | 15924.2 | 231879260 | 1.151 | 1.046 |
| `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 24.994 | 29.182 | 25004.5 | 153600000 | 2.259 | 0.693 |
| `uncorrelated` | 25.00% | `BitsetHNSW` | 0.970 | 9.443 | 10.400 | 4129.8 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `RACORN1` | 0.970 | 8.883 | 9.975 | 4198.0 | 221600000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.977 | 9.662 | 14.936 | 6920.1 | 231879260 | 1.151 | 1.046 |

| Regime | Selectivity | Atlas p50 ms | ExactSIMD p50 ms | BitsetHNSW p50 ms | Speedup vs ExactSIMD | Speedup vs BitsetHNSW |
|---|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | 1.912 | 1.221 | 36.841 | 0.64× | 19.26× |
| `adversarial` | 5.00% | 5.720 | 5.329 | 17.355 | 0.93× | 3.03× |
| `adversarial` | 10.00% | 9.087 | 9.106 | 13.666 | 1.00× | 1.50× |
| `adversarial` | 25.00% | 14.089 | 28.387 | 12.011 | 2.01× | 0.85× |
| `uncorrelated` | 1.00% | 1.366 | 0.681 | 27.176 | 0.50× | 19.90× |
| `uncorrelated` | 5.00% | 4.022 | 3.772 | 15.244 | 0.94× | 3.79× |
| `uncorrelated` | 10.00% | 7.272 | 7.448 | 11.808 | 1.02× | 1.62× |
| `uncorrelated` | 25.00% | 9.662 | 24.994 | 9.443 | 2.59× | 0.98× |

Atlas RAM at N=100000: atlas **1342844 bytes**, sidecar **4800000 bytes**, method **78279260 bytes** plus FP32 vectors.

### N=200000

| Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | RAM bytes | RAM vs graph | RAM vs graph+FP32 |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | `ExactSIMD` | 1.000 | 2.099 | 2.200 | 2000.8 | 307200000 | 2.259 | 0.693 |
| `adversarial` | 1.00% | `BitsetHNSW` | 0.710 | 30.918 | 36.103 | 44244.3 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `RACORN1` | 0.667 | 23.121 | 27.369 | 44195.5 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 3.054 | 5.749 | 3327.9 | 462763908 | 1.144 | 1.044 |
| `adversarial` | 5.00% | `ExactSIMD` | 1.000 | 9.694 | 10.567 | 10005.3 | 307200000 | 2.259 | 0.693 |
| `adversarial` | 5.00% | `BitsetHNSW` | 0.923 | 20.893 | 24.850 | 21702.5 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `RACORN1` | 0.930 | 16.831 | 20.031 | 21830.3 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 9.240 | 10.033 | 16338.4 | 462763908 | 1.144 | 1.044 |
| `adversarial` | 10.00% | `ExactSIMD` | 1.000 | 19.581 | 25.078 | 20010.1 | 307200000 | 2.259 | 0.693 |
| `adversarial` | 10.00% | `BitsetHNSW` | 0.963 | 15.805 | 17.966 | 9574.4 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `RACORN1` | 0.963 | 14.045 | 16.481 | 9760.0 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 13.712 | 15.237 | 26168.2 | 462763908 | 1.144 | 1.044 |
| `adversarial` | 25.00% | `ExactSIMD` | 1.000 | 50.415 | 57.186 | 50020.0 | 307200000 | 2.259 | 0.693 |
| `adversarial` | 25.00% | `BitsetHNSW` | 0.967 | 13.893 | 16.785 | 2614.7 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `RACORN1` | 0.967 | 13.027 | 14.201 | 2691.7 | 443200000 | 3.259 | 1.000 |
| `adversarial` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.967 | 13.855 | 18.760 | 4418.1 | 462763908 | 1.144 | 1.044 |
| `uncorrelated` | 1.00% | `ExactSIMD` | 1.000 | 1.231 | 1.305 | 2010.6 | 307200000 | 2.259 | 0.693 |
| `uncorrelated` | 1.00% | `BitsetHNSW` | 0.753 | 26.952 | 32.473 | 43135.4 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `RACORN1` | 0.743 | 21.783 | 25.317 | 44329.3 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 1.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 2.149 | 2.234 | 3167.6 | 462763908 | 1.144 | 1.044 |
| `uncorrelated` | 5.00% | `ExactSIMD` | 1.000 | 7.163 | 7.326 | 10010.2 | 307200000 | 2.259 | 0.693 |
| `uncorrelated` | 5.00% | `BitsetHNSW` | 0.963 | 16.067 | 18.394 | 20768.6 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `RACORN1` | 0.967 | 13.721 | 17.943 | 21073.1 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 5.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 6.529 | 7.209 | 16241.8 | 462763908 | 1.144 | 1.044 |
| `uncorrelated` | 10.00% | `ExactSIMD` | 1.000 | 16.789 | 22.922 | 20010.7 | 307200000 | 2.259 | 0.693 |
| `uncorrelated` | 10.00% | `BitsetHNSW` | 0.967 | 11.452 | 13.429 | 9235.1 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `RACORN1` | 0.967 | 10.256 | 12.890 | 9387.6 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 10.00% | `AtlasAdaptiveHNSW+QuantCutover` | 1.000 | 10.596 | 12.861 | 27643.7 | 462763908 | 1.144 | 1.044 |
| `uncorrelated` | 25.00% | `ExactSIMD` | 1.000 | 49.341 | 66.655 | 50009.8 | 307200000 | 2.259 | 0.693 |
| `uncorrelated` | 25.00% | `BitsetHNSW` | 0.980 | 10.991 | 11.641 | 2648.0 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `RACORN1` | 0.980 | 10.130 | 11.029 | 2722.9 | 443200000 | 3.259 | 1.000 |
| `uncorrelated` | 25.00% | `AtlasAdaptiveHNSW+QuantCutover` | 0.980 | 11.076 | 11.640 | 2648.0 | 462763908 | 1.144 | 1.044 |

| Regime | Selectivity | Atlas p50 ms | ExactSIMD p50 ms | BitsetHNSW p50 ms | Speedup vs ExactSIMD | Speedup vs BitsetHNSW |
|---|---:|---:|---:|---:|---:|---:|
| `adversarial` | 1.00% | 3.054 | 2.099 | 30.918 | 0.69× | 10.12× |
| `adversarial` | 5.00% | 9.240 | 9.694 | 20.893 | 1.05× | 2.26× |
| `adversarial` | 10.00% | 13.712 | 19.581 | 15.805 | 1.43× | 1.15× |
| `adversarial` | 25.00% | 13.855 | 50.415 | 13.893 | 3.64× | 1.00× |
| `uncorrelated` | 1.00% | 2.149 | 1.231 | 26.952 | 0.57× | 12.54× |
| `uncorrelated` | 5.00% | 6.529 | 7.163 | 16.067 | 1.10× | 2.46× |
| `uncorrelated` | 10.00% | 10.596 | 16.789 | 11.452 | 1.58× | 1.08× |
| `uncorrelated` | 25.00% | 11.076 | 49.341 | 10.991 | 4.45× | 0.99× |

Atlas RAM at N=200000: atlas **2017588 bytes**, sidecar **9600000 bytes**, method **155563908 bytes** plus FP32 vectors.

### Speedup versus N

| N | Mean Atlas speedup vs ExactSIMD | Mean Atlas speedup vs BitsetHNSW |
|---:|---:|---:|
| 50000 | 0.94× | 13.73× |
| 100000 | 1.20× | 6.37× |
| 200000 | 1.81× | 3.95× |
