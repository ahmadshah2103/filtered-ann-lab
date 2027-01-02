# v13 Native Blood VectorDB — v12 real-world filter benchmark

Native Blood prototype `blood_vdb/` on the exact v12 scenarios `multi_tenant_acl`, `ecommerce_compound`, `time_window_drift`, `multilabel_and_not`, `geo_compliance`. N=100000, D=`768` and `1536`, Q=12, k=10, seed=0.

Blood engines: `BloodExact`, `BloodQuant1Bit` (recall-safe rerank floor 4000), `BloodAdaptive` (v12 exact-scan cutoff). Compared against archived v12 C99 winners at Recall@10 tier 0.98: `ExactSIMD`, `UpfrontQuantExactSIMD`, `BudgetQuantHNSW`, `MaskSwitchedIVF`, `AdaptiveFilteredRouter`.

Filter evaluation is timed separately from ANN search. Every Blood method re-evaluates the predicate in Blood and then searches the resulting bitset. Ground truth is exact filtered FP32 L2 top-10 from the exported v12 vectors.

## Toolchain

- Blood: `blood 0.0.30 (#b47e811c, store vintage #0a10e4f8)`
- Blood repo shallow clone: `82cc5fdbaed4ac034bf10a5dd9c4ada852c8a670` (`bcsv-v0.1.4`)
- Clang: `Ubuntu clang version 18.1.3 (1ubuntu1)`
- LLVM: `llvm-config unavailable; clang reports Ubuntu clang version 18.1.3 (1ubuntu1)`
- CPU: `Intel(R) Xeon(R) Processor` AVX2/AVX-512/FMA/POPCNT
- Host: `Linux-6.12.120+-x86_64-with-glibc2.39`
- `blood test`: 9 passed, 0 failed (`blood_test.log`)
- Release binary: `blood build` (Blood default optimized native build)

## On-disk snapshot footprint

| Scale | Scenario | Snapshot bytes | FP32 vectors | 1-bit codes |
|---|---|---:|---:|---:|
| n100000_d768 | `multi_tenant_acl` | 318148428 | 307200000 | 9600000 |
| n100000_d768 | `ecommerce_compound` | 318971938 | 307200000 | 9600000 |
| n100000_d768 | `time_window_drift` | 318687681 | 307200000 | 9600000 |
| n100000_d768 | `multilabel_and_not` | 320857595 | 307200000 | 9600000 |
| n100000_d768 | `geo_compliance` | 317982218 | 307200000 | 9600000 |
| n100000_d1536 | `multi_tenant_acl` | 634986460 | 614400000 | 19200000 |
| n100000_d1536 | `ecommerce_compound` | 635807698 | 614400000 | 19200000 |
| n100000_d1536 | `time_window_drift` | 635524545 | 614400000 | 19200000 |
| n100000_d1536 | `multilabel_and_not` | 637696199 | 614400000 | 19200000 |
| n100000_d1536 | `geo_compliance` | 634818042 | 614400000 | 19200000 |

Snapshots are gitignored under `data/v13_blood/`. SHA-256 values are in the manifests.

## n100000_d768

| Scenario | Load ms | Peak RSS MB | CPU % | Process wall s |
|---|---:|---:|---:|---:|
| `multi_tenant_acl` | 433.5 | 638.3 | 99.8 | 0.546 |
| `ecommerce_compound` | 335.1 | 640.0 | 99.8 | 0.421 |
| `time_window_drift` | 332.8 | 639.2 | 99.9 | 0.523 |
| `multilabel_and_not` | 419.2 | 643.6 | 99.7 | 0.593 |
| `geo_compliance` | 337.0 | 638.0 | 99.8 | 0.431 |

| Scenario | Variant | |S| | Blood filter p50 | BloodExact p50 / minR | BloodQuant1Bit p50 / minR | BloodAdaptive p50 / minR | v12 ExactSIMD p50 | v12 Quant p50 | v12 winner |
|---|---|---:|---:|---|---|---|---:|---:|---|
| `multi_tenant_acl` | `tiny_0.1pct` | 94 | 0.674 | 0.020 / 1.000 | 0.021 / 1.000 | 0.020 / 1.000 | 0.022 | 0.024 | `ExactSIMD` |
| `multi_tenant_acl` | `medium_2pct` | 1862 | 0.703 | 0.729 / 1.000 | 0.501 / 1.000 | 0.424 / 1.000 | 0.301 | 0.333 | `ExactSIMD` |
| `multi_tenant_acl` | `whale_25pct` | 23698 | 1.048 | 10.381 / 1.000 | 2.303 / 1.000 | 1.966 / 1.000 | 3.761 | 2.458 | `MaskSwitchedIVF` |
| `ecommerce_compound` | `tight_range` | 279 | 1.468 | 0.094 / 1.000 | 0.075 / 1.000 | 0.062 / 1.000 | 0.048 | 0.044 | `UpfrontQuantExactSIMD` |
| `ecommerce_compound` | `mid_range` | 623 | 1.365 | 0.331 / 1.000 | 0.227 / 1.000 | 0.186 / 1.000 | 0.096 | 0.117 | `ExactSIMD` |
| `ecommerce_compound` | `wide_range` | 1213 | 1.054 | 0.540 / 1.000 | 0.297 / 1.000 | 0.294 / 1.000 | 0.203 | 0.227 | `ExactSIMD` |
| `time_window_drift` | `7d` | 2075 | 1.596 | 0.582 / 1.000 | 0.459 / 1.000 | 0.473 / 1.000 | 0.345 | 0.378 | `ExactSIMD` |
| `time_window_drift` | `30d` | 8724 | 1.740 | 2.822 / 1.000 | 1.633 / 1.000 | 1.396 / 1.000 | 1.245 | 1.264 | `ExactSIMD` |
| `time_window_drift` | `90d` | 29789 | 1.879 | 10.436 / 1.000 | 2.663 / 1.000 | 2.391 / 1.000 | 3.928 | 2.067 | `BudgetQuantHNSW` |
| `multilabel_and_not` | `and_sparse_rare` | 180 | 0.443 | 0.072 / 1.000 | 0.071 / 1.000 | 0.059 / 1.000 | 0.032 | 0.034 | `ExactSIMD` |
| `multilabel_and_not` | `and_sparse_mid` | 3974 | 0.663 | 2.025 / 1.000 | 1.276 / 1.000 | 1.074 / 1.000 | 0.591 | 0.691 | `ExactSIMD` |
| `multilabel_and_not` | `or_broad_15` | 13696 | 0.593 | 6.500 / 1.000 | 2.875 / 1.000 | 2.246 / 1.000 | 1.833 | 1.466 | `UpfrontQuantExactSIMD` |
| `multilabel_and_not` | `or_broad_40` | 42116 | 1.744 | 18.164 / 1.000 | 3.656 / 1.000 | 3.336 / 1.000 | 8.573 | 2.338 | `BudgetQuantHNSW` |
| `geo_compliance` | `single_region` | 1478 | 0.813 | 0.388 / 1.000 | 0.408 / 1.000 | 0.346 / 1.000 | 0.247 | 0.291 | `ExactSIMD` |
| `geo_compliance` | `neighbor_regions` | 3036 | 0.949 | 1.209 / 1.000 | 0.725 / 1.000 | 0.680 / 1.000 | 0.461 | 0.511 | `ExactSIMD` |
| `geo_compliance` | `bloc_regions` | 4503 | 1.147 | 1.624 / 1.000 | 1.277 / 1.000 | 1.161 / 1.000 | 0.653 | 0.825 | `ExactSIMD` |

p95 / p99 for Blood methods:

| Scenario | Variant | Method | p50 | p95 | p99 | mean R | min R |
|---|---|---|---:|---:|---:|---:|---:|
| `multi_tenant_acl` | `tiny_0.1pct` | `BloodExact` | 0.020 | 0.022 | 0.022 | 1.000 | 1.000 |
| `multi_tenant_acl` | `medium_2pct` | `BloodExact` | 0.729 | 1.115 | 1.127 | 1.000 | 1.000 |
| `multi_tenant_acl` | `whale_25pct` | `BloodExact` | 10.381 | 11.215 | 11.217 | 1.000 | 1.000 |
| `multi_tenant_acl` | `tiny_0.1pct` | `BloodQuant1Bit` | 0.021 | 0.028 | 0.029 | 1.000 | 1.000 |
| `multi_tenant_acl` | `medium_2pct` | `BloodQuant1Bit` | 0.501 | 0.625 | 0.632 | 1.000 | 1.000 |
| `multi_tenant_acl` | `whale_25pct` | `BloodQuant1Bit` | 2.303 | 2.572 | 2.577 | 1.000 | 1.000 |
| `multi_tenant_acl` | `tiny_0.1pct` | `BloodAdaptive` | 0.020 | 0.023 | 0.023 | 1.000 | 1.000 |
| `multi_tenant_acl` | `medium_2pct` | `BloodAdaptive` | 0.424 | 0.438 | 0.440 | 1.000 | 1.000 |
| `multi_tenant_acl` | `whale_25pct` | `BloodAdaptive` | 1.966 | 2.046 | 2.052 | 1.000 | 1.000 |
| `ecommerce_compound` | `tight_range` | `BloodExact` | 0.094 | 0.135 | 0.140 | 1.000 | 1.000 |
| `ecommerce_compound` | `mid_range` | `BloodExact` | 0.331 | 0.439 | 0.447 | 1.000 | 1.000 |
| `ecommerce_compound` | `wide_range` | `BloodExact` | 0.540 | 0.755 | 0.756 | 1.000 | 1.000 |
| `ecommerce_compound` | `tight_range` | `BloodQuant1Bit` | 0.075 | 0.097 | 0.099 | 1.000 | 1.000 |
| `ecommerce_compound` | `mid_range` | `BloodQuant1Bit` | 0.227 | 0.268 | 0.273 | 1.000 | 1.000 |
| `ecommerce_compound` | `wide_range` | `BloodQuant1Bit` | 0.297 | 0.316 | 0.318 | 1.000 | 1.000 |
| `ecommerce_compound` | `tight_range` | `BloodAdaptive` | 0.062 | 0.065 | 0.065 | 1.000 | 1.000 |
| `ecommerce_compound` | `mid_range` | `BloodAdaptive` | 0.186 | 0.218 | 0.221 | 1.000 | 1.000 |
| `ecommerce_compound` | `wide_range` | `BloodAdaptive` | 0.294 | 0.299 | 0.300 | 1.000 | 1.000 |
| `time_window_drift` | `7d` | `BloodExact` | 0.582 | 1.073 | 1.138 | 1.000 | 1.000 |
| `time_window_drift` | `30d` | `BloodExact` | 2.822 | 3.779 | 3.789 | 1.000 | 1.000 |
| `time_window_drift` | `90d` | `BloodExact` | 10.436 | 11.558 | 11.560 | 1.000 | 1.000 |
| `time_window_drift` | `7d` | `BloodQuant1Bit` | 0.459 | 0.461 | 0.461 | 1.000 | 1.000 |
| `time_window_drift` | `30d` | `BloodQuant1Bit` | 1.633 | 1.881 | 1.886 | 1.000 | 1.000 |
| `time_window_drift` | `90d` | `BloodQuant1Bit` | 2.663 | 2.820 | 2.821 | 1.000 | 1.000 |
| `time_window_drift` | `7d` | `BloodAdaptive` | 0.473 | 0.512 | 0.517 | 1.000 | 1.000 |
| `time_window_drift` | `30d` | `BloodAdaptive` | 1.396 | 1.421 | 1.423 | 1.000 | 1.000 |
| `time_window_drift` | `90d` | `BloodAdaptive` | 2.391 | 2.414 | 2.415 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_rare` | `BloodExact` | 0.072 | 0.088 | 0.090 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_mid` | `BloodExact` | 2.025 | 2.128 | 2.138 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_15` | `BloodExact` | 6.500 | 6.534 | 6.537 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_40` | `BloodExact` | 18.164 | 18.772 | 18.826 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_rare` | `BloodQuant1Bit` | 0.071 | 0.074 | 0.074 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_mid` | `BloodQuant1Bit` | 1.276 | 1.618 | 1.648 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_15` | `BloodQuant1Bit` | 2.875 | 2.885 | 2.886 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_40` | `BloodQuant1Bit` | 3.656 | 3.686 | 3.689 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_rare` | `BloodAdaptive` | 0.059 | 0.060 | 0.060 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_mid` | `BloodAdaptive` | 1.074 | 1.148 | 1.155 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_15` | `BloodAdaptive` | 2.246 | 2.335 | 2.343 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_40` | `BloodAdaptive` | 3.336 | 3.359 | 3.361 | 1.000 | 1.000 |
| `geo_compliance` | `single_region` | `BloodExact` | 0.388 | 0.754 | 0.801 | 1.000 | 1.000 |
| `geo_compliance` | `neighbor_regions` | `BloodExact` | 1.209 | 1.746 | 1.761 | 1.000 | 1.000 |
| `geo_compliance` | `bloc_regions` | `BloodExact` | 1.624 | 2.280 | 2.298 | 1.000 | 1.000 |
| `geo_compliance` | `single_region` | `BloodQuant1Bit` | 0.408 | 0.418 | 0.419 | 1.000 | 1.000 |
| `geo_compliance` | `neighbor_regions` | `BloodQuant1Bit` | 0.725 | 0.796 | 0.799 | 1.000 | 1.000 |
| `geo_compliance` | `bloc_regions` | `BloodQuant1Bit` | 1.277 | 1.402 | 1.409 | 1.000 | 1.000 |
| `geo_compliance` | `single_region` | `BloodAdaptive` | 0.346 | 0.388 | 0.394 | 1.000 | 1.000 |
| `geo_compliance` | `neighbor_regions` | `BloodAdaptive` | 0.680 | 0.725 | 0.730 | 1.000 | 1.000 |
| `geo_compliance` | `bloc_regions` | `BloodAdaptive` | 1.161 | 1.263 | 1.268 | 1.000 | 1.000 |

## n100000_d1536

| Scenario | Load ms | Peak RSS MB | CPU % | Process wall s |
|---|---:|---:|---:|---:|
| `multi_tenant_acl` | 711.3 | 1271.9 | 99.9 | 0.944 |
| `ecommerce_compound` | 805.9 | 1273.6 | 99.9 | 0.904 |
| `time_window_drift` | 892.7 | 1273.0 | 99.9 | 1.186 |
| `multilabel_and_not` | 690.9 | 1277.4 | 99.9 | 0.975 |
| `geo_compliance` | 688.4 | 1271.6 | 99.8 | 0.820 |

| Scenario | Variant | |S| | Blood filter p50 | BloodExact p50 / minR | BloodQuant1Bit p50 / minR | BloodAdaptive p50 / minR | v12 ExactSIMD p50 | v12 Quant p50 | v12 winner |
|---|---|---:|---:|---|---|---|---:|---:|---|
| `multi_tenant_acl` | `tiny_0.1pct` | 93 | 0.703 | 0.071 / 1.000 | 0.050 / 1.000 | 0.053 / 1.000 | 0.058 | 0.039 | `BudgetQuantHNSW` |
| `multi_tenant_acl` | `medium_2pct` | 1872 | 0.957 | 1.400 / 1.000 | 1.311 / 1.000 | 0.835 / 1.000 | 0.487 | 0.545 | `MaskSwitchedIVF` |
| `multi_tenant_acl` | `whale_25pct` | 23762 | 1.398 | 24.568 / 1.000 | 6.769 / 1.000 | 5.190 / 1.000 | 7.365 | 2.494 | `MaskSwitchedIVF` |
| `ecommerce_compound` | `tight_range` | 278 | 1.446 | 0.153 / 1.000 | 0.101 / 1.000 | 0.102 / 1.000 | 0.071 | 0.082 | `ExactSIMD` |
| `ecommerce_compound` | `mid_range` | 613 | 1.379 | 0.493 / 1.000 | 0.256 / 1.000 | 0.243 / 1.000 | 0.179 | 0.200 | `ExactSIMD` |
| `ecommerce_compound` | `wide_range` | 1155 | 1.039 | 0.861 / 1.000 | 0.457 / 1.000 | 0.453 / 1.000 | 0.325 | 0.362 | `ExactSIMD` |
| `time_window_drift` | `7d` | 2075 | 1.668 | 0.913 / 1.000 | 0.836 / 1.000 | 0.857 / 1.000 | 0.559 | 0.607 | `ExactSIMD` |
| `time_window_drift` | `30d` | 8724 | 1.665 | 5.790 / 1.000 | 3.183 / 1.000 | 2.748 / 1.000 | 2.101 | 1.641 | `UpfrontQuantExactSIMD` |
| `time_window_drift` | `90d` | 29789 | 2.070 | 22.080 / 1.000 | 5.118 / 1.000 | 4.520 / 1.000 | 7.557 | 2.591 | `BudgetQuantHNSW` |
| `multilabel_and_not` | `and_sparse_rare` | 184 | 0.436 | 0.076 / 1.000 | 0.105 / 1.000 | 0.124 / 1.000 | 0.045 | 0.050 | `ExactSIMD` |
| `multilabel_and_not` | `and_sparse_mid` | 4056 | 0.717 | 3.936 / 1.000 | 3.479 / 1.000 | 2.637 / 1.000 | 0.972 | 1.219 | `ExactSIMD` |
| `multilabel_and_not` | `or_broad_15` | 13602 | 0.604 | 11.666 / 1.000 | 4.872 / 1.000 | 3.956 / 1.000 | 3.338 | 1.881 | `BudgetQuantHNSW` |
| `multilabel_and_not` | `or_broad_40` | 42269 | 1.719 | 34.321 / 1.000 | 6.154 / 1.000 | 5.350 / 1.000 | 22.864 | 3.625 | `BudgetQuantHNSW` |
| `geo_compliance` | `single_region` | 1493 | 0.812 | 0.719 / 1.000 | 0.638 / 1.000 | 0.637 / 1.000 | 0.403 | 0.449 | `ExactSIMD` |
| `geo_compliance` | `neighbor_regions` | 2972 | 0.948 | 2.149 / 1.000 | 1.482 / 1.000 | 1.366 / 1.000 | 0.754 | 0.872 | `ExactSIMD` |
| `geo_compliance` | `bloc_regions` | 4487 | 1.114 | 3.650 / 1.000 | 2.308 / 1.000 | 2.068 / 1.000 | 1.124 | 1.242 | `BudgetQuantHNSW` |

p95 / p99 for Blood methods:

| Scenario | Variant | Method | p50 | p95 | p99 | mean R | min R |
|---|---|---|---:|---:|---:|---:|---:|
| `multi_tenant_acl` | `tiny_0.1pct` | `BloodExact` | 0.071 | 0.101 | 0.104 | 1.000 | 1.000 |
| `multi_tenant_acl` | `medium_2pct` | `BloodExact` | 1.400 | 2.493 | 2.593 | 1.000 | 1.000 |
| `multi_tenant_acl` | `whale_25pct` | `BloodExact` | 24.568 | 26.204 | 26.337 | 1.000 | 1.000 |
| `multi_tenant_acl` | `tiny_0.1pct` | `BloodQuant1Bit` | 0.050 | 0.062 | 0.062 | 1.000 | 1.000 |
| `multi_tenant_acl` | `medium_2pct` | `BloodQuant1Bit` | 1.311 | 1.860 | 1.903 | 1.000 | 1.000 |
| `multi_tenant_acl` | `whale_25pct` | `BloodQuant1Bit` | 6.769 | 7.204 | 7.215 | 1.000 | 1.000 |
| `multi_tenant_acl` | `tiny_0.1pct` | `BloodAdaptive` | 0.053 | 0.054 | 0.054 | 1.000 | 1.000 |
| `multi_tenant_acl` | `medium_2pct` | `BloodAdaptive` | 0.835 | 1.114 | 1.141 | 1.000 | 1.000 |
| `multi_tenant_acl` | `whale_25pct` | `BloodAdaptive` | 5.190 | 5.728 | 5.769 | 1.000 | 1.000 |
| `ecommerce_compound` | `tight_range` | `BloodExact` | 0.153 | 0.237 | 0.247 | 1.000 | 1.000 |
| `ecommerce_compound` | `mid_range` | `BloodExact` | 0.493 | 0.656 | 0.660 | 1.000 | 1.000 |
| `ecommerce_compound` | `wide_range` | `BloodExact` | 0.861 | 1.190 | 1.199 | 1.000 | 1.000 |
| `ecommerce_compound` | `tight_range` | `BloodQuant1Bit` | 0.101 | 0.102 | 0.102 | 1.000 | 1.000 |
| `ecommerce_compound` | `mid_range` | `BloodQuant1Bit` | 0.256 | 0.266 | 0.266 | 1.000 | 1.000 |
| `ecommerce_compound` | `wide_range` | `BloodQuant1Bit` | 0.457 | 0.475 | 0.477 | 1.000 | 1.000 |
| `ecommerce_compound` | `tight_range` | `BloodAdaptive` | 0.102 | 0.103 | 0.103 | 1.000 | 1.000 |
| `ecommerce_compound` | `mid_range` | `BloodAdaptive` | 0.243 | 0.251 | 0.252 | 1.000 | 1.000 |
| `ecommerce_compound` | `wide_range` | `BloodAdaptive` | 0.453 | 0.461 | 0.462 | 1.000 | 1.000 |
| `time_window_drift` | `7d` | `BloodExact` | 0.913 | 1.880 | 2.006 | 1.000 | 1.000 |
| `time_window_drift` | `30d` | `BloodExact` | 5.790 | 6.764 | 6.776 | 1.000 | 1.000 |
| `time_window_drift` | `90d` | `BloodExact` | 22.080 | 22.275 | 22.287 | 1.000 | 1.000 |
| `time_window_drift` | `7d` | `BloodQuant1Bit` | 0.836 | 0.903 | 0.912 | 1.000 | 1.000 |
| `time_window_drift` | `30d` | `BloodQuant1Bit` | 3.183 | 3.654 | 3.660 | 1.000 | 1.000 |
| `time_window_drift` | `90d` | `BloodQuant1Bit` | 5.118 | 5.458 | 5.460 | 1.000 | 1.000 |
| `time_window_drift` | `7d` | `BloodAdaptive` | 0.857 | 0.949 | 0.961 | 1.000 | 1.000 |
| `time_window_drift` | `30d` | `BloodAdaptive` | 2.748 | 2.889 | 2.894 | 1.000 | 1.000 |
| `time_window_drift` | `90d` | `BloodAdaptive` | 4.520 | 4.637 | 4.646 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_rare` | `BloodExact` | 0.076 | 0.164 | 0.172 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_mid` | `BloodExact` | 3.936 | 3.963 | 3.965 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_15` | `BloodExact` | 11.666 | 11.788 | 11.799 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_40` | `BloodExact` | 34.321 | 34.328 | 34.328 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_rare` | `BloodQuant1Bit` | 0.105 | 0.143 | 0.146 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_mid` | `BloodQuant1Bit` | 3.479 | 3.841 | 3.873 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_15` | `BloodQuant1Bit` | 4.872 | 4.917 | 4.921 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_40` | `BloodQuant1Bit` | 6.154 | 6.311 | 6.325 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_rare` | `BloodAdaptive` | 0.124 | 0.129 | 0.129 | 1.000 | 1.000 |
| `multilabel_and_not` | `and_sparse_mid` | `BloodAdaptive` | 2.637 | 2.705 | 2.711 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_15` | `BloodAdaptive` | 3.956 | 4.048 | 4.056 | 1.000 | 1.000 |
| `multilabel_and_not` | `or_broad_40` | `BloodAdaptive` | 5.350 | 5.391 | 5.395 | 1.000 | 1.000 |
| `geo_compliance` | `single_region` | `BloodExact` | 0.719 | 1.405 | 1.499 | 1.000 | 1.000 |
| `geo_compliance` | `neighbor_regions` | `BloodExact` | 2.149 | 3.077 | 3.104 | 1.000 | 1.000 |
| `geo_compliance` | `bloc_regions` | `BloodExact` | 3.650 | 4.680 | 4.715 | 1.000 | 1.000 |
| `geo_compliance` | `single_region` | `BloodQuant1Bit` | 0.638 | 0.904 | 0.940 | 1.000 | 1.000 |
| `geo_compliance` | `neighbor_regions` | `BloodQuant1Bit` | 1.482 | 1.949 | 1.977 | 1.000 | 1.000 |
| `geo_compliance` | `bloc_regions` | `BloodQuant1Bit` | 2.308 | 2.855 | 2.886 | 1.000 | 1.000 |
| `geo_compliance` | `single_region` | `BloodAdaptive` | 0.637 | 0.764 | 0.781 | 1.000 | 1.000 |
| `geo_compliance` | `neighbor_regions` | `BloodAdaptive` | 1.366 | 1.729 | 1.756 | 1.000 | 1.000 |
| `geo_compliance` | `bloc_regions` | `BloodAdaptive` | 2.068 | 2.373 | 2.397 | 1.000 | 1.000 |

## Recall

Every Blood cell on both scales held min Recall@10 = **1.000**, including whale tenants (`|S|≈23.7K`) and the 40% multi-label OR cell. The 1-bit shortlist used the v12 recall-safe floor `rerank_k=4000`.

## Honest Blood systems notes

- Blood 0.0.30 is pre-alpha. `region` is a reserved keyword, so the geo column is named `region_col`.
- `std.u64.popcount`, `std.u64.trailing_zeros`, and `std.simd.f32x8` compiled and ran. No missing Hamming intrinsic blocked the 1-bit path.
- Filter bitsets are rebuilt by scanning metadata columns on every query. v12 uses prebuilt Roaring postings, so ACL / tag / geo Blood filter p50 is higher (about 0.6–2.1 ms at D=768 versus v12 0.01–0.10 ms). Ecommerce range filters are closer to v12 because v12 also walks a sorted price index plus intersections.
- `BloodExact` matches v12 `ExactSIMD` on tiny ACL sets (~0.02 ms at D=768) and is slower on large `|S|` (whale Exact 10.4 ms versus v12 ExactSIMD 3.8 ms). The Blood L2 kernel uses AVX2-width `f32x8`, while the v12 C99 kernel uses AVX-512 when the host reports it.
- `BloodQuant1Bit` is the Blood latency winner on large match sets. At D=768 whale ACL, p50 is 2.303 ms versus v12 `UpfrontQuantExactSIMD` 2.458 ms, with Recall@10 = 1.000.
- `BloodAdaptive` routes `|S|<=2000` at D=768 and `|S|<=1200` at D=1536 to `BloodExact`, otherwise `BloodQuant1Bit`. It kept min Recall@10 = 1.000 on every cell.
- Peak RSS is about 638 MB at D=768 and 1.27 GB at D=1536, dominated by the loaded FP32 snapshot plus decoded vectors.
- Snapshot load is 0.33–0.43 s at D=768 and 0.69–0.89 s at D=1536 for ~305 MB / ~607 MB files.
- Q=12 yields about 3–4 queries per variant, so p95/p99 are coarse.
- Python CI does not install Blood. `ruff` and `pytest` stay self-contained; Blood tests were run locally and archived.

## Reproduce

```bash
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"
cd blood_vdb && blood test && blood build -o /tmp/blood_vdb && cd ..
python scripts/export_v12_for_blood.py --out-dir data/v13_blood --n 100000 --dim 768
python scripts/export_v12_for_blood.py --out-dir data/v13_blood --n 100000 --dim 1536
python scripts/run_v13_blood_bench.py --binary /tmp/blood_vdb --dim 768
python scripts/run_v13_blood_bench.py --binary /tmp/blood_vdb --dim 1536
```

