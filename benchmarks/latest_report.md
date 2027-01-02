# Filtered ANN Lab — v13 Blood VectorDB summary

Native Blood prototype `blood_vdb/` was benchmarked on the exact v12 real-world VectorDB scenarios at N=100000, D=`768` and `1536`, Q=12, k=10, seed=0. Full tables, raw JSON, manifests, and toolchain metadata: [`benchmarks/runs/v13_blood_vdb_20270102/`](runs/v13_blood_vdb_20270102/).

Blood: `blood 0.0.30 (#b47e811c, store vintage #0a10e4f8)`. Clang 18.1.3. `blood test`: 9/9 passed.

Headline at D=768, min Recall@10 = **1.000** on every Blood cell, including whale tenants:

| Scenario | Variant | BloodAdaptive p50 | BloodQuant1Bit p50 | v12 winner p50 |
|---|---|---:|---:|---:|
| `multi_tenant_acl` | tiny | 0.020 ms | 0.021 ms | ExactSIMD 0.022 ms |
| `multi_tenant_acl` | whale | 1.966 ms | 2.303 ms | MaskSwitchedIVF 1.624 ms |
| `time_window_drift` | 90d | 2.391 ms | 2.663 ms | BudgetQuantHNSW 1.549 ms |
| `multilabel_and_not` | or_broad_40 | 3.336 ms | 3.656 ms | BudgetQuantHNSW 2.017 ms |

`BloodExact` matches v12 ExactSIMD on tiny ACL (~0.02 ms) and is slower on large `|S|` because the Blood kernel is `f32x8` while v12 C99 uses AVX-512. Blood filter scans rebuild bitsets from columns each query, so ACL/tag/geo filter p50 is higher than v12 Roaring postings. Snapshots are ~305 MB at D=768 and ~607 MB at D=1536. Peak RSS ~638 MB / ~1.27 GB.

The remainder of this file is the archived v12 report.

---

# Filtered ANN Lab — v12 Benchmark Report

v12 real-world VectorDB filtered-retrieval scenarios: methods `ExactSIMD, UpfrontQuantExactSIMD, UpfrontSQ4FastScan, MaskSwitchedIVF, BudgetQuantHNSW, AdaptiveFilteredRouter`. Scenarios `multi_tenant_acl, ecommerce_compound, time_window_drift, multilabel_and_not, geo_compliance`. D=`768, 1536`, N=100000, k=10. Wall time **4352.47s**.

CPU `Intel(R) Xeon(R) Processor`. Host SIMD flags: AVX2=**True**, AVX-512=**True**, FMA=**True**, POPCNT=**True**.

ISA runtime: flags `31` (AVX2, AVX512, FMA, POPCNT, FASTSCAN_AVX2); FastScan AVX2 vpshufb path **True**. C99 flags `-O3 -march=native -shared -fPIC -std=c99`.

Filter bitmask evaluation (columnar/bitmap predicate evaluation + match-id materialization) is timed separately from ANN search. Every ANN method then receives the same matching-id array. AdaptiveFilteredRouter pays only the dispatch plus the chosen primitive.

## Real-World Scenario Winner Table

| Scale | Scenario | Variant | R tier | mean |S| | sel | Filter p50 ms | Winner | Winner p50 / minR | Router p50 / minR / route |
|---|---|---|---|---:|---:|---:|---|---|---|
| n100000_d768 | `multi_tenant_acl` | tiny_0.1pct | 0.95 | 94 | 0.0009 | 0.019 | ExactSIMD | 0.024 / 1.000 | 0.031 / 1.000 / ExactSIMD |
| n100000_d768 | `multi_tenant_acl` | tiny_0.1pct | 0.98 | 94 | 0.0009 | 0.019 | ExactSIMD | 0.022 / 1.000 | 0.027 / 1.000 / ExactSIMD |
| n100000_d768 | `multi_tenant_acl` | medium_2pct | 0.95 | 1862 | 0.0186 | 0.028 | ExactSIMD | 0.305 / 1.000 | 0.327 / 1.000 / ExactSIMD |
| n100000_d768 | `multi_tenant_acl` | medium_2pct | 0.98 | 1862 | 0.0186 | 0.028 | ExactSIMD | 0.301 / 1.000 | 0.313 / 1.000 / ExactSIMD |
| n100000_d768 | `multi_tenant_acl` | whale_25pct | 0.95 | 23698 | 0.2370 | 0.034 | MaskSwitchedIVF | 1.658 / 1.000 | 2.890 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `multi_tenant_acl` | whale_25pct | 0.98 | 23698 | 0.2370 | 0.034 | MaskSwitchedIVF | 1.624 / 1.000 | 2.954 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `ecommerce_compound` | tight_range | 0.95 | 279 | 0.0028 | 1.585 | ExactSIMD | 0.041 / 1.000 | 0.045 / 1.000 / ExactSIMD |
| n100000_d768 | `ecommerce_compound` | tight_range | 0.98 | 279 | 0.0028 | 1.585 | UpfrontQuantExactSIMD | 0.044 / 1.000 | 0.045 / 1.000 / ExactSIMD |
| n100000_d768 | `ecommerce_compound` | mid_range | 0.95 | 623 | 0.0062 | 2.887 | ExactSIMD | 0.098 / 1.000 | 0.107 / 1.000 / ExactSIMD |
| n100000_d768 | `ecommerce_compound` | mid_range | 0.98 | 623 | 0.0062 | 2.887 | ExactSIMD | 0.096 / 1.000 | 0.109 / 1.000 / ExactSIMD |
| n100000_d768 | `ecommerce_compound` | wide_range | 0.95 | 1213 | 0.0121 | 4.881 | ExactSIMD | 0.201 / 1.000 | 0.223 / 1.000 / ExactSIMD |
| n100000_d768 | `ecommerce_compound` | wide_range | 0.98 | 1213 | 0.0121 | 4.881 | ExactSIMD | 0.203 / 1.000 | 0.213 / 1.000 / ExactSIMD |
| n100000_d768 | `time_window_drift` | 7d | 0.95 | 2075 | 0.0208 | 0.297 | ExactSIMD | 0.350 / 1.000 | 0.439 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `time_window_drift` | 7d | 0.98 | 2075 | 0.0208 | 0.297 | ExactSIMD | 0.345 / 1.000 | 0.392 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `time_window_drift` | 30d | 0.95 | 8724 | 0.0872 | 1.091 | ExactSIMD | 1.225 / 1.000 | 1.260 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `time_window_drift` | 30d | 0.98 | 8724 | 0.0872 | 1.091 | ExactSIMD | 1.245 / 1.000 | 1.267 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `time_window_drift` | 90d | 0.95 | 29789 | 0.2979 | 2.182 | BudgetQuantHNSW | 1.597 / 1.000 | 2.171 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `time_window_drift` | 90d | 0.98 | 29789 | 0.2979 | 2.182 | BudgetQuantHNSW | 1.549 / 1.000 | 2.200 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `multilabel_and_not` | and_sparse_rare | 0.95 | 180 | 0.0018 | 0.009 | ExactSIMD | 0.032 / 1.000 | 0.037 / 1.000 / ExactSIMD |
| n100000_d768 | `multilabel_and_not` | and_sparse_rare | 0.98 | 180 | 0.0018 | 0.009 | ExactSIMD | 0.032 / 1.000 | 0.038 / 1.000 / ExactSIMD |
| n100000_d768 | `multilabel_and_not` | and_sparse_mid | 0.95 | 3974 | 0.0397 | 0.021 | ExactSIMD | 0.585 / 1.000 | 0.732 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `multilabel_and_not` | and_sparse_mid | 0.98 | 3974 | 0.0397 | 0.021 | ExactSIMD | 0.591 / 1.000 | 0.714 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `multilabel_and_not` | or_broad_15 | 0.95 | 13696 | 0.1370 | 0.022 | UpfrontQuantExactSIMD | 1.587 / 1.000 | 1.606 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `multilabel_and_not` | or_broad_15 | 0.98 | 13696 | 0.1370 | 0.022 | UpfrontQuantExactSIMD | 1.466 / 1.000 | 1.607 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `multilabel_and_not` | or_broad_40 | 0.95 | 42116 | 0.4212 | 0.098 | BudgetQuantHNSW | 2.096 / 1.000 | 2.837 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `multilabel_and_not` | or_broad_40 | 0.98 | 42116 | 0.4212 | 0.098 | BudgetQuantHNSW | 2.017 / 1.000 | 2.837 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `geo_compliance` | single_region | 0.95 | 1478 | 0.0148 | 0.018 | ExactSIMD | 0.257 / 1.000 | 0.263 / 1.000 / ExactSIMD |
| n100000_d768 | `geo_compliance` | single_region | 0.98 | 1478 | 0.0148 | 0.018 | ExactSIMD | 0.247 / 1.000 | 0.265 / 1.000 / ExactSIMD |
| n100000_d768 | `geo_compliance` | neighbor_regions | 0.95 | 3036 | 0.0304 | 0.019 | ExactSIMD | 0.461 / 1.000 | 0.561 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `geo_compliance` | neighbor_regions | 0.98 | 3036 | 0.0304 | 0.019 | ExactSIMD | 0.461 / 1.000 | 0.524 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `geo_compliance` | bloc_regions | 0.95 | 4503 | 0.0450 | 0.024 | ExactSIMD | 0.652 / 1.000 | 0.849 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d768 | `geo_compliance` | bloc_regions | 0.98 | 4503 | 0.0450 | 0.024 | ExactSIMD | 0.653 / 1.000 | 0.836 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `multi_tenant_acl` | tiny_0.1pct | 0.95 | 93 | 0.0009 | 0.086 | BudgetQuantHNSW | 0.035 / 1.000 | 0.039 / 1.000 / ExactSIMD |
| n100000_d1536 | `multi_tenant_acl` | tiny_0.1pct | 0.98 | 93 | 0.0009 | 0.086 | BudgetQuantHNSW | 0.035 / 1.000 | 0.037 / 1.000 / ExactSIMD |
| n100000_d1536 | `multi_tenant_acl` | medium_2pct | 0.95 | 1872 | 0.0187 | 0.045 | MaskSwitchedIVF | 0.483 / 1.000 | 0.560 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `multi_tenant_acl` | medium_2pct | 0.98 | 1872 | 0.0187 | 0.045 | MaskSwitchedIVF | 0.458 / 1.000 | 0.539 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `multi_tenant_acl` | whale_25pct | 0.95 | 23762 | 0.2376 | 0.136 | MaskSwitchedIVF | 2.168 / 1.000 | 3.580 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `multi_tenant_acl` | whale_25pct | 0.98 | 23762 | 0.2376 | 0.136 | MaskSwitchedIVF | 2.030 / 1.000 | 3.533 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `ecommerce_compound` | tight_range | 0.95 | 278 | 0.0028 | 1.571 | ExactSIMD | 0.072 / 1.000 | 0.082 / 1.000 / ExactSIMD |
| n100000_d1536 | `ecommerce_compound` | tight_range | 0.98 | 278 | 0.0028 | 1.571 | ExactSIMD | 0.071 / 1.000 | 0.081 / 1.000 / ExactSIMD |
| n100000_d1536 | `ecommerce_compound` | mid_range | 0.95 | 613 | 0.0061 | 2.845 | ExactSIMD | 0.180 / 1.000 | 0.193 / 1.000 / ExactSIMD |
| n100000_d1536 | `ecommerce_compound` | mid_range | 0.98 | 613 | 0.0061 | 2.845 | ExactSIMD | 0.179 / 1.000 | 0.191 / 1.000 / ExactSIMD |
| n100000_d1536 | `ecommerce_compound` | wide_range | 0.95 | 1155 | 0.0115 | 4.986 | ExactSIMD | 0.328 / 1.000 | 0.337 / 1.000 / ExactSIMD |
| n100000_d1536 | `ecommerce_compound` | wide_range | 0.98 | 1155 | 0.0115 | 4.986 | ExactSIMD | 0.325 / 1.000 | 0.337 / 1.000 / ExactSIMD |
| n100000_d1536 | `time_window_drift` | 7d | 0.95 | 2075 | 0.0208 | 0.296 | ExactSIMD | 0.573 / 1.000 | 0.671 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `time_window_drift` | 7d | 0.98 | 2075 | 0.0208 | 0.296 | ExactSIMD | 0.559 / 1.000 | 0.623 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `time_window_drift` | 30d | 0.95 | 8724 | 0.0872 | 1.085 | AdaptiveFilteredRouter | 1.720 / 1.000 | 1.720 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `time_window_drift` | 30d | 0.98 | 8724 | 0.0872 | 1.085 | UpfrontQuantExactSIMD | 1.641 / 1.000 | 1.697 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `time_window_drift` | 90d | 0.95 | 29789 | 0.2979 | 2.153 | BudgetQuantHNSW | 2.002 / 1.000 | 3.157 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `time_window_drift` | 90d | 0.98 | 29789 | 0.2979 | 2.153 | BudgetQuantHNSW | 1.978 / 1.000 | 3.175 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `multilabel_and_not` | and_sparse_rare | 0.95 | 184 | 0.0018 | 0.024 | AdaptiveFilteredRouter | 0.054 / 1.000 | 0.054 / 1.000 / ExactSIMD |
| n100000_d1536 | `multilabel_and_not` | and_sparse_rare | 0.98 | 184 | 0.0018 | 0.024 | ExactSIMD | 0.045 / 1.000 | 0.054 / 1.000 / ExactSIMD |
| n100000_d1536 | `multilabel_and_not` | and_sparse_mid | 0.95 | 4056 | 0.0406 | 0.061 | ExactSIMD | 1.001 / 1.000 | 1.276 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `multilabel_and_not` | and_sparse_mid | 0.98 | 4056 | 0.0406 | 0.061 | ExactSIMD | 0.972 / 1.000 | 1.208 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `multilabel_and_not` | or_broad_15 | 0.95 | 13602 | 0.1360 | 0.044 | BudgetQuantHNSW | 1.702 / 1.000 | 2.904 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `multilabel_and_not` | or_broad_15 | 0.98 | 13602 | 0.1360 | 0.044 | BudgetQuantHNSW | 1.739 / 1.000 | 2.756 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `multilabel_and_not` | or_broad_40 | 0.95 | 42269 | 0.4227 | 0.259 | BudgetQuantHNSW | 3.661 / 1.000 | 4.262 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `multilabel_and_not` | or_broad_40 | 0.98 | 42269 | 0.4227 | 0.259 | BudgetQuantHNSW | 3.596 / 1.000 | 4.321 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `geo_compliance` | single_region | 0.95 | 1493 | 0.0149 | 0.020 | ExactSIMD | 0.412 / 1.000 | 0.499 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `geo_compliance` | single_region | 0.98 | 1493 | 0.0149 | 0.020 | ExactSIMD | 0.403 / 1.000 | 0.456 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `geo_compliance` | neighbor_regions | 0.95 | 2972 | 0.0297 | 0.027 | ExactSIMD | 0.775 / 1.000 | 0.918 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `geo_compliance` | neighbor_regions | 0.98 | 2972 | 0.0297 | 0.027 | ExactSIMD | 0.754 / 1.000 | 0.876 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `geo_compliance` | bloc_regions | 0.95 | 4487 | 0.0449 | 0.021 | ExactSIMD | 1.131 / 1.000 | 1.277 / 1.000 / UpfrontQuantExactSIMD |
| n100000_d1536 | `geo_compliance` | bloc_regions | 0.98 | 4487 | 0.0449 | 0.021 | BudgetQuantHNSW | 1.096 / 1.000 | 1.267 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `multi_tenant_acl` | tiny_0.1pct | 0.95 | 184 | 0.0009 | 0.117 | ExactSIMD | 0.037 / 1.000 | 0.041 / 1.000 / ExactSIMD |
| n200000_d768 | `multi_tenant_acl` | tiny_0.1pct | 0.98 | 184 | 0.0009 | 0.117 | ExactSIMD | 0.031 / 1.000 | 0.038 / 1.000 / ExactSIMD |
| n200000_d768 | `multi_tenant_acl` | medium_2pct | 0.95 | 3745 | 0.0187 | 0.077 | MaskSwitchedIVF | 0.510 / 1.000 | 0.571 / 1.000 / ExactSIMD |
| n200000_d768 | `multi_tenant_acl` | medium_2pct | 0.98 | 3745 | 0.0187 | 0.077 | MaskSwitchedIVF | 0.458 / 1.000 | 0.588 / 1.000 / ExactSIMD |
| n200000_d768 | `multi_tenant_acl` | whale_25pct | 0.95 | 47524 | 0.2376 | 0.184 | MaskSwitchedIVF | 3.076 / 1.000 | 4.782 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `multi_tenant_acl` | whale_25pct | 0.98 | 47524 | 0.2376 | 0.184 | MaskSwitchedIVF | 3.086 / 1.000 | 4.990 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `ecommerce_compound` | tight_range | 0.95 | 537 | 0.0027 | 3.145 | ExactSIMD | 0.089 / 1.000 | 0.091 / 1.000 / ExactSIMD |
| n200000_d768 | `ecommerce_compound` | tight_range | 0.98 | 537 | 0.0027 | 3.145 | ExactSIMD | 0.081 / 1.000 | 0.096 / 1.000 / ExactSIMD |
| n200000_d768 | `ecommerce_compound` | mid_range | 0.95 | 1280 | 0.0064 | 5.881 | ExactSIMD | 0.217 / 1.000 | 0.232 / 1.000 / ExactSIMD |
| n200000_d768 | `ecommerce_compound` | mid_range | 0.98 | 1280 | 0.0064 | 5.881 | AdaptiveFilteredRouter | 0.225 / 1.000 | 0.225 / 1.000 / ExactSIMD |
| n200000_d768 | `ecommerce_compound` | wide_range | 0.95 | 2323 | 0.0116 | 10.378 | ExactSIMD | 0.374 / 1.000 | 0.378 / 1.000 / ExactSIMD |
| n200000_d768 | `ecommerce_compound` | wide_range | 0.98 | 2323 | 0.0116 | 10.378 | ExactSIMD | 0.365 / 1.000 | 0.377 / 1.000 / ExactSIMD |
| n200000_d768 | `time_window_drift` | 7d | 0.95 | 4261 | 0.0213 | 0.571 | ExactSIMD | 0.658 / 1.000 | 0.746 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `time_window_drift` | 7d | 0.98 | 4261 | 0.0213 | 0.571 | BudgetQuantHNSW | 0.648 / 1.000 | 0.725 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `time_window_drift` | 30d | 0.95 | 17823 | 0.0891 | 2.006 | ExactSIMD | 2.429 / 1.000 | 3.123 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `time_window_drift` | 30d | 0.98 | 17823 | 0.0891 | 2.006 | BudgetQuantHNSW | 2.170 / 1.000 | 2.947 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `time_window_drift` | 90d | 0.95 | 59735 | 0.2987 | 4.390 | BudgetQuantHNSW | 2.895 / 1.000 | 5.286 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `time_window_drift` | 90d | 0.98 | 59735 | 0.2987 | 4.390 | BudgetQuantHNSW | 2.727 / 1.000 | 5.194 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `multilabel_and_not` | and_sparse_rare | 0.95 | 369 | 0.0018 | 0.027 | ExactSIMD | 0.059 / 1.000 | 0.076 / 1.000 / ExactSIMD |
| n200000_d768 | `multilabel_and_not` | and_sparse_rare | 0.98 | 369 | 0.0018 | 0.027 | ExactSIMD | 0.055 / 1.000 | 0.066 / 1.000 / ExactSIMD |
| n200000_d768 | `multilabel_and_not` | and_sparse_mid | 0.95 | 8058 | 0.0403 | 0.070 | BudgetQuantHNSW | 1.095 / 1.000 | 1.553 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `multilabel_and_not` | and_sparse_mid | 0.98 | 8058 | 0.0403 | 0.070 | BudgetQuantHNSW | 0.913 / 1.000 | 1.518 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `multilabel_and_not` | or_broad_15 | 0.95 | 27269 | 0.1363 | 0.429 | BudgetQuantHNSW | 2.671 / 1.000 | 4.465 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `multilabel_and_not` | or_broad_15 | 0.98 | 27269 | 0.1363 | 0.429 | BudgetQuantHNSW | 2.410 / 1.000 | 4.031 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `multilabel_and_not` | or_broad_40 | 0.95 | 84464 | 0.4223 | 1.353 | BudgetQuantHNSW | 4.258 / 1.000 | 6.790 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `multilabel_and_not` | or_broad_40 | 0.98 | 84464 | 0.4223 | 1.353 | BudgetQuantHNSW | 4.234 / 1.000 | 6.821 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `geo_compliance` | single_region | 0.95 | 3053 | 0.0153 | 0.073 | ExactSIMD | 0.470 / 1.000 | 0.479 / 1.000 / ExactSIMD |
| n200000_d768 | `geo_compliance` | single_region | 0.98 | 3053 | 0.0153 | 0.073 | ExactSIMD | 0.446 / 1.000 | 0.458 / 1.000 / ExactSIMD |
| n200000_d768 | `geo_compliance` | neighbor_regions | 0.95 | 5956 | 0.0298 | 0.075 | BudgetQuantHNSW | 0.777 / 1.000 | 0.928 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `geo_compliance` | neighbor_regions | 0.98 | 5956 | 0.0298 | 0.075 | BudgetQuantHNSW | 0.710 / 1.000 | 0.931 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `geo_compliance` | bloc_regions | 0.95 | 9095 | 0.0455 | 0.108 | ExactSIMD | 1.266 / 1.000 | 1.820 / 1.000 / UpfrontQuantExactSIMD |
| n200000_d768 | `geo_compliance` | bloc_regions | 0.98 | 9095 | 0.0455 | 0.108 | ExactSIMD | 1.255 / 1.000 | 1.577 / 1.000 / UpfrontQuantExactSIMD |

## Scale `n100000_d768` (N=100000, D=768, Q=12)

HNSW build sum **656.35s**, IVF build sum **23.97s**.

### Aggregate R≥0.95

| Method | mean Recall@10 | min Recall@10 | ANN p50 ms | ANN p95 ms | ANN p99 ms | CPU p50 ms | Filter p50 ms | E2E p50 ms | Holds target |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ExactSIMD | 1.000 | 1.000 | 1.141 | 1.157 | 1.159 | 1.139 | 0.826 | 1.967 | True |
| UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.840 | 0.955 | 0.967 | 0.838 | 0.826 | 1.666 | True |
| UpfrontSQ4FastScan | 1.000 | 1.000 | 3.022 | 3.294 | 3.322 | 3.019 | 0.826 | 3.848 | True |
| MaskSwitchedIVF | 1.000 | 1.000 | 1.908 | 3.135 | 3.276 | 1.906 | 0.826 | 2.734 | True |
| BudgetQuantHNSW | 1.000 | 1.000 | 1.005 | 1.036 | 1.038 | 1.003 | 0.826 | 1.831 | True |
| AdaptiveFilteredRouter | 1.000 | 1.000 | 0.899 | 0.956 | 0.960 | 0.897 | 0.826 | 1.725 | True |

Router holds target: **True**. Matches or beats every static method on aggregate p50: **False**.

### Aggregate R≥0.98

| Method | mean Recall@10 | min Recall@10 | ANN p50 ms | ANN p95 ms | ANN p99 ms | CPU p50 ms | Filter p50 ms | E2E p50 ms | Holds target |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ExactSIMD | 1.000 | 1.000 | 1.396 | 1.719 | 1.753 | 1.393 | 0.826 | 2.222 | True |
| UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.817 | 0.874 | 0.880 | 0.815 | 0.826 | 1.643 | True |
| UpfrontSQ4FastScan | 1.000 | 1.000 | 2.989 | 3.316 | 3.355 | 2.986 | 0.826 | 3.815 | True |
| MaskSwitchedIVF | 1.000 | 1.000 | 1.805 | 2.266 | 2.315 | 1.802 | 0.826 | 2.631 | True |
| BudgetQuantHNSW | 1.000 | 1.000 | 0.955 | 1.004 | 1.007 | 0.953 | 0.826 | 1.781 | True |
| AdaptiveFilteredRouter | 1.000 | 1.000 | 0.896 | 0.939 | 0.943 | 0.894 | 0.826 | 1.722 | True |

Router holds target: **True**. Matches or beats every static method on aggregate p50: **False**.

### `multi_tenant_acl` HNSW 142.37s / IVF 4.26s / unfiltered R=0.867

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 308436548 | 308436880 / 286019671 | 1.004× |
| UpfrontQuantExactSIMD | 318036548 | 318037146 / 295622847 | 1.035× |
| UpfrontSQ4FastScan | 346842692 | 346843772 / 314929744 | 1.129× |
| MaskSwitchedIVF | 352898988 | 348209166 / 316024661 | 1.133× |
| BudgetQuantHNSW | 386036548 | 386038896 / 304850155 | 1.257× |
| AdaptiveFilteredRouter | 468905132 | 464218074 / 363765218 | 1.511× |

#### tiny_0.1pct: filter p50/p95/p99 **0.019 / 0.030 / 0.031 ms**, mean `|S|` **94**, selectivity **0.0009**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.024 | 0.027 | 0.027 | 0.024 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.026 | 0.029 | 0.030 | 0.025 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.079 | 0.084 | 0.085 | 0.079 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.189 | 0.287 | 0.300 | 0.188 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.029 | 0.033 | 0.034 | 0.028 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.031 | 0.036 | 0.037 | 0.030 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.022 | 0.023 | 0.024 | 0.021 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.024 | 0.025 | 0.025 | 0.023 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.078 | 0.079 | 0.079 | 0.077 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.178 | 0.296 | 0.312 | 0.177 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.026 | 0.029 | 0.030 | 0.026 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.027 | 0.030 | 0.031 | 0.027 |

#### medium_2pct: filter p50/p95/p99 **0.028 / 0.030 / 0.030 ms**, mean `|S|` **1862**, selectivity **0.0186**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.305 | 0.307 | 0.307 | 0.303 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.362 | 0.399 | 0.403 | 0.360 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.782 | 0.813 | 0.815 | 0.780 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.365 | 0.432 | 0.437 | 0.363 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.319 | 0.321 | 0.321 | 0.317 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.327 | 0.369 | 0.374 | 0.325 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.301 | 0.303 | 0.303 | 0.299 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.333 | 0.348 | 0.350 | 0.331 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.742 | 0.755 | 0.757 | 0.740 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.315 | 0.333 | 0.335 | 0.313 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.318 | 0.347 | 0.351 | 0.316 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.313 | 0.409 | 0.423 | 0.311 |

#### whale_25pct: filter p50/p95/p99 **0.034 / 0.038 / 0.039 ms**, mean `|S|` **23698**, selectivity **0.2370**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 3.107 | 3.123 | 3.125 | 3.105 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.003 | 2.327 | 2.368 | 2.001 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 11.206 | 12.074 | 12.160 | 11.174 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 1.658 | 2.841 | 2.999 | 1.654 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 2.913 | 3.115 | 3.121 | 2.909 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.890 | 3.294 | 3.306 | 2.886 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 3.761 | 5.322 | 5.522 | 3.757 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.458 | 2.676 | 2.702 | 2.453 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 11.152 | 11.821 | 11.887 | 11.148 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 1.624 | 2.885 | 3.050 | 1.620 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 2.746 | 2.974 | 2.974 | 2.741 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.954 | 3.216 | 3.226 | 2.949 |

### `ecommerce_compound` HNSW 101.11s / IVF 4.58s / unfiltered R=0.992

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 310333472 | 310333804 / 287196723 | 1.010× |
| UpfrontQuantExactSIMD | 319933472 | 319934070 / 296799896 | 1.041× |
| UpfrontSQ4FastScan | 348739616 | 348740696 / 316122710 | 1.135× |
| MaskSwitchedIVF | 354795912 | 350106090 / 317225461 | 1.140× |
| BudgetQuantHNSW | 387933472 | 387935820 / 306044773 | 1.263× |
| AdaptiveFilteredRouter | 470802056 | 466114998 / 364999498 | 1.517× |

#### tight_range: filter p50/p95/p99 **1.585 / 1.620 / 1.622 ms**, mean `|S|` **279**, selectivity **0.0028**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.041 | 0.044 | 0.044 | 0.041 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.047 | 0.051 | 0.052 | 0.047 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.153 | 0.163 | 0.164 | 0.152 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.309 | 0.465 | 0.485 | 0.308 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.047 | 0.050 | 0.050 | 0.047 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.045 | 0.050 | 0.051 | 0.045 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.048 | 0.187 | 0.205 | 0.047 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.044 | 0.046 | 0.046 | 0.043 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.151 | 0.156 | 0.156 | 0.150 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.293 | 0.300 | 0.301 | 0.291 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.048 | 0.057 | 0.058 | 0.047 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.045 | 0.048 | 0.048 | 0.044 |

#### mid_range: filter p50/p95/p99 **2.887 / 2.949 / 2.958 ms**, mean `|S|` **623**, selectivity **0.0062**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.098 | 0.100 | 0.100 | 0.097 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.121 | 0.133 | 0.135 | 0.120 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.319 | 0.321 | 0.322 | 0.318 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.292 | 0.429 | 0.447 | 0.291 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.110 | 0.114 | 0.114 | 0.109 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.107 | 0.113 | 0.113 | 0.106 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.096 | 0.104 | 0.105 | 0.095 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.117 | 0.119 | 0.119 | 0.116 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.338 | 2.891 | 3.249 | 0.337 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.292 | 0.307 | 0.309 | 0.289 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.109 | 0.114 | 0.115 | 0.108 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.109 | 0.114 | 0.114 | 0.108 |

#### wide_range: filter p50/p95/p99 **4.881 / 4.945 / 4.947 ms**, mean `|S|` **1213**, selectivity **0.0121**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.201 | 0.203 | 0.203 | 0.199 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.248 | 0.255 | 0.255 | 0.247 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.533 | 0.559 | 0.562 | 0.532 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.372 | 0.597 | 0.628 | 0.371 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.222 | 0.224 | 0.225 | 0.219 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.223 | 0.236 | 0.238 | 0.221 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.203 | 0.204 | 0.204 | 0.201 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.227 | 0.228 | 0.228 | 0.225 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.520 | 0.528 | 0.529 | 0.519 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.366 | 0.378 | 0.379 | 0.364 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.216 | 0.305 | 0.317 | 0.214 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.213 | 0.215 | 0.215 | 0.211 |

### `time_window_drift` HNSW 118.01s / IVF 4.58s / unfiltered R=0.908

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 309351168 | 309351500 / 286590679 | 1.007× |
| UpfrontQuantExactSIMD | 318951168 | 318951766 / 296193859 | 1.038× |
| UpfrontSQ4FastScan | 347757312 | 347758392 / 315492539 | 1.132× |
| MaskSwitchedIVF | 353813608 | 349123786 / 316592948 | 1.136× |
| BudgetQuantHNSW | 386951168 | 386953516 / 305434706 | 1.260× |
| AdaptiveFilteredRouter | 469819752 | 465132694 / 364338835 | 1.514× |

#### 7d: filter p50/p95/p99 **0.297 / 0.312 / 0.314 ms**, mean `|S|` **2075**, selectivity **0.0208**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.350 | 0.352 | 0.352 | 0.348 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.439 | 0.472 | 0.476 | 0.436 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.827 | 0.891 | 0.899 | 0.825 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 1.912 | 4.099 | 4.368 | 1.910 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.364 | 0.374 | 0.375 | 0.362 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.439 | 0.595 | 0.615 | 0.436 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.345 | 0.348 | 0.348 | 0.343 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.378 | 0.398 | 0.401 | 0.376 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.810 | 0.834 | 0.837 | 0.808 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 1.597 | 1.644 | 1.650 | 1.595 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.364 | 0.379 | 0.380 | 0.362 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.392 | 0.393 | 0.393 | 0.390 |

#### 30d: filter p50/p95/p99 **1.091 / 1.100 / 1.101 ms**, mean `|S|` **8724**, selectivity **0.0872**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 1.225 | 1.237 | 1.238 | 1.222 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.379 | 1.422 | 1.427 | 1.377 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.873 | 3.070 | 3.097 | 2.871 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 4.465 | 6.540 | 6.827 | 4.463 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 2.424 | 2.510 | 2.518 | 2.422 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.260 | 1.310 | 1.316 | 1.258 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 1.245 | 1.329 | 1.339 | 1.243 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.264 | 1.408 | 1.426 | 1.261 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.867 | 2.908 | 2.912 | 2.864 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 4.337 | 4.488 | 4.509 | 4.336 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 2.115 | 2.338 | 2.348 | 2.113 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.267 | 1.280 | 1.281 | 1.265 |

#### 90d: filter p50/p95/p99 **2.182 / 2.212 / 2.214 ms**, mean `|S|` **29789**, selectivity **0.2979**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 3.825 | 3.829 | 3.829 | 3.822 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.130 | 2.433 | 2.475 | 2.128 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 8.970 | 9.692 | 9.791 | 8.969 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 3.709 | 6.902 | 7.323 | 3.707 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 1.597 | 1.680 | 1.690 | 1.595 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.171 | 2.216 | 2.219 | 2.169 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 3.928 | 4.473 | 4.545 | 3.927 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.067 | 2.086 | 2.087 | 2.065 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 8.935 | 9.236 | 9.278 | 8.914 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 3.775 | 5.483 | 5.683 | 3.772 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 1.549 | 1.597 | 1.604 | 1.546 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.200 | 2.237 | 2.241 | 2.198 |

### `multilabel_and_not` HNSW 124.97s / IVF 5.30s / unfiltered R=0.958

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 310927608 | 310927940 / 287559606 | 1.012× |
| UpfrontQuantExactSIMD | 320527608 | 320528206 / 297162786 | 1.043× |
| UpfrontSQ4FastScan | 349333752 | 349334832 / 316475634 | 1.137× |
| MaskSwitchedIVF | 355390048 | 350700226 / 317576605 | 1.142× |
| BudgetQuantHNSW | 388527608 | 388529956 / 306405202 | 1.265× |
| AdaptiveFilteredRouter | 471396192 | 466709134 / 365338229 | 1.519× |

#### and_sparse_rare: filter p50/p95/p99 **0.009 / 0.015 / 0.016 ms**, mean `|S|` **180**, selectivity **0.0018**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.032 | 0.049 | 0.050 | 0.031 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.034 | 0.201 | 0.216 | 0.034 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.110 | 0.115 | 0.116 | 0.109 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.303 | 0.582 | 0.607 | 0.301 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.037 | 0.039 | 0.039 | 0.036 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.037 | 0.039 | 0.039 | 0.037 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.032 | 0.032 | 0.032 | 0.031 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.034 | 0.035 | 0.035 | 0.034 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.111 | 0.111 | 0.111 | 0.111 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.303 | 0.305 | 0.305 | 0.300 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.037 | 0.038 | 0.038 | 0.036 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.038 | 0.038 | 0.038 | 0.037 |

#### and_sparse_mid: filter p50/p95/p99 **0.021 / 0.023 / 0.023 ms**, mean `|S|` **3974**, selectivity **0.0397**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.585 | 0.591 | 0.592 | 0.583 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.777 | 0.823 | 0.827 | 0.775 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.517 | 1.648 | 1.660 | 1.515 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 2.957 | 5.591 | 5.825 | 2.956 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.609 | 0.616 | 0.616 | 0.608 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.732 | 0.750 | 0.752 | 0.729 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.591 | 0.607 | 0.608 | 0.588 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.691 | 0.809 | 0.819 | 0.689 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.485 | 1.492 | 1.493 | 1.484 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 2.523 | 2.647 | 2.658 | 2.521 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.599 | 0.608 | 0.608 | 0.597 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.714 | 0.715 | 0.715 | 0.711 |

#### or_broad_15: filter p50/p95/p99 **0.022 / 0.027 / 0.028 ms**, mean `|S|` **13696**, selectivity **0.1370**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 1.841 | 1.845 | 1.845 | 1.838 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.587 | 1.891 | 1.918 | 1.585 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 4.421 | 5.040 | 5.095 | 4.419 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 5.065 | 5.913 | 5.988 | 5.062 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 3.899 | 3.899 | 3.899 | 3.896 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.606 | 1.645 | 1.648 | 1.602 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 1.833 | 1.852 | 1.854 | 1.831 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.466 | 1.482 | 1.484 | 1.463 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 4.360 | 4.483 | 4.493 | 4.358 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 4.755 | 5.004 | 5.027 | 4.753 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 3.749 | 3.819 | 3.826 | 3.747 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.607 | 1.652 | 1.656 | 1.605 |

#### or_broad_40: filter p50/p95/p99 **0.098 / 0.132 / 0.135 ms**, mean `|S|` **42116**, selectivity **0.4212**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 5.254 | 5.410 | 5.423 | 5.252 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.479 | 2.964 | 3.007 | 2.477 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 13.153 | 14.547 | 14.671 | 13.151 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 4.096 | 7.557 | 7.865 | 4.094 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 2.096 | 2.098 | 2.098 | 2.094 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.837 | 2.906 | 2.912 | 2.835 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 8.573 | 11.336 | 11.582 | 8.555 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.338 | 2.658 | 2.686 | 2.335 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 12.958 | 14.412 | 14.541 | 12.956 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 3.919 | 7.431 | 7.743 | 3.917 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 2.017 | 2.032 | 2.033 | 2.015 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.837 | 2.926 | 2.933 | 2.835 |

### `geo_compliance` HNSW 169.89s / IVF 5.25s / unfiltered R=0.608

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 308446240 | 308446572 / 286031257 | 1.004× |
| UpfrontQuantExactSIMD | 318046240 | 318046838 / 295634438 | 1.035× |
| UpfrontSQ4FastScan | 346852384 | 346853464 / 315206740 | 1.129× |
| MaskSwitchedIVF | 352908680 | 348218858 / 316285801 | 1.134× |
| BudgetQuantHNSW | 386046240 | 386048588 / 304742861 | 1.257× |
| AdaptiveFilteredRouter | 468914824 | 464227766 / 364172888 | 1.511× |

#### single_region: filter p50/p95/p99 **0.018 / 0.033 / 0.035 ms**, mean `|S|` **1478**, selectivity **0.0148**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.257 | 0.272 | 0.273 | 0.254 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.309 | 0.329 | 0.330 | 0.307 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.640 | 0.713 | 0.720 | 0.639 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.976 | 1.583 | 1.664 | 0.974 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.268 | 0.300 | 0.304 | 0.266 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.263 | 0.293 | 0.296 | 0.261 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.247 | 0.251 | 0.251 | 0.245 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.291 | 0.299 | 0.299 | 0.289 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.613 | 0.616 | 0.616 | 0.612 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.946 | 1.036 | 1.048 | 0.944 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.262 | 0.264 | 0.264 | 0.260 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.265 | 0.278 | 0.280 | 0.263 |

#### neighbor_regions: filter p50/p95/p99 **0.019 / 0.024 / 0.024 ms**, mean `|S|` **3036**, selectivity **0.0304**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.461 | 0.464 | 0.464 | 0.458 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.563 | 0.601 | 0.606 | 0.561 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.174 | 1.254 | 1.260 | 1.172 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 1.656 | 2.780 | 2.931 | 1.654 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.475 | 0.491 | 0.493 | 0.473 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.561 | 0.584 | 0.587 | 0.559 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.461 | 0.473 | 0.474 | 0.458 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.511 | 0.517 | 0.517 | 0.509 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.126 | 1.131 | 1.132 | 1.124 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 1.639 | 1.685 | 1.687 | 1.637 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.477 | 0.500 | 0.503 | 0.475 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.524 | 0.617 | 0.630 | 0.521 |

#### bloc_regions: filter p50/p95/p99 **0.024 / 0.029 / 0.030 ms**, mean `|S|` **4503**, selectivity **0.0450**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.652 | 0.662 | 0.663 | 0.649 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.937 | 0.947 | 0.948 | 0.935 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.599 | 1.721 | 1.738 | 1.597 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 2.205 | 3.561 | 3.725 | 2.203 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.667 | 0.705 | 0.711 | 0.665 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.849 | 0.856 | 0.857 | 0.846 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.653 | 0.658 | 0.658 | 0.651 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.825 | 0.847 | 0.849 | 0.824 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.581 | 1.605 | 1.607 | 1.579 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 2.017 | 2.035 | 2.037 | 2.007 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.655 | 0.667 | 0.668 | 0.652 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.836 | 0.853 | 0.855 | 0.833 |

## Scale `n100000_d1536` (N=100000, D=1536, Q=12)

HNSW build sum **1381.78s**, IVF build sum **56.08s**.

### Aggregate R≥0.95

| Method | mean Recall@10 | min Recall@10 | ANN p50 ms | ANN p95 ms | ANN p99 ms | CPU p50 ms | Filter p50 ms | E2E p50 ms | Holds target |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ExactSIMD | 1.000 | 1.000 | 2.938 | 3.018 | 3.027 | 2.935 | 0.854 | 3.791 | True |
| UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.234 | 1.314 | 1.323 | 1.230 | 0.854 | 2.088 | True |
| UpfrontSQ4FastScan | 1.000 | 1.000 | 5.457 | 5.784 | 5.822 | 5.454 | 0.854 | 6.311 | True |
| MaskSwitchedIVF | 1.000 | 1.000 | 3.746 | 6.026 | 6.279 | 3.744 | 0.854 | 4.599 | True |
| BudgetQuantHNSW | 1.000 | 1.000 | 1.095 | 1.191 | 1.201 | 1.092 | 0.854 | 1.948 | True |
| AdaptiveFilteredRouter | 1.000 | 1.000 | 1.346 | 1.428 | 1.433 | 1.344 | 0.854 | 2.199 | True |

Router holds target: **True**. Matches or beats every static method on aggregate p50: **False**.

### Aggregate R≥0.98

| Method | mean Recall@10 | min Recall@10 | ANN p50 ms | ANN p95 ms | ANN p99 ms | CPU p50 ms | Filter p50 ms | E2E p50 ms | Holds target |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ExactSIMD | 1.000 | 1.000 | 3.013 | 5.589 | 5.939 | 3.011 | 0.854 | 3.866 | True |
| UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.119 | 1.168 | 1.173 | 1.117 | 0.854 | 1.972 | True |
| UpfrontSQ4FastScan | 1.000 | 1.000 | 5.394 | 5.753 | 5.790 | 5.391 | 0.854 | 6.248 | True |
| MaskSwitchedIVF | 1.000 | 1.000 | 3.642 | 4.769 | 4.892 | 3.640 | 0.854 | 4.496 | True |
| BudgetQuantHNSW | 1.000 | 1.000 | 1.052 | 3.401 | 3.610 | 1.050 | 0.854 | 1.905 | True |
| AdaptiveFilteredRouter | 1.000 | 1.000 | 1.322 | 1.390 | 1.394 | 1.320 | 0.854 | 2.176 | True |

Router holds target: **True**. Matches or beats every static method on aggregate p50: **False**.

### `multi_tenant_acl` HNSW 320.03s / IVF 10.10s / unfiltered R=0.717

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 615635934 | 615636266 / 571463274 | 1.002× |
| UpfrontQuantExactSIMD | 634835934 | 634836532 / 590669381 | 1.033× |
| UpfrontSQ4FastScan | 692448222 | 692449302 / 629264625 | 1.127× |
| MaskSwitchedIVF | 703358278 | 694779304 / 631237999 | 1.131× |
| BudgetQuantHNSW | 702835934 | 702838282 / 599890832 | 1.144× |
| AdaptiveFilteredRouter | 867370566 | 858794356 / 717466908 | 1.398× |

#### tiny_0.1pct: filter p50/p95/p99 **0.086 / 0.105 / 0.108 ms**, mean `|S|` **93**, selectivity **0.0009**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.039 | 0.054 | 0.055 | 0.038 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.073 | 0.090 | 0.090 | 0.072 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.155 | 0.209 | 0.215 | 0.154 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.246 | 0.315 | 0.325 | 0.244 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.035 | 0.044 | 0.045 | 0.034 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.039 | 0.064 | 0.067 | 0.038 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.058 | 33.860 | 38.630 | 0.057 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.039 | 0.042 | 0.042 | 0.038 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.140 | 0.145 | 0.146 | 0.140 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.208 | 0.218 | 0.218 | 0.207 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.035 | 0.037 | 0.038 | 0.034 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.037 | 0.039 | 0.039 | 0.036 |

#### medium_2pct: filter p50/p95/p99 **0.045 / 0.053 / 0.054 ms**, mean `|S|` **1872**, selectivity **0.0187**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.494 | 0.527 | 0.531 | 0.492 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.580 | 0.600 | 0.602 | 0.578 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.383 | 1.486 | 1.497 | 1.381 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.483 | 0.616 | 0.634 | 0.482 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.507 | 0.526 | 0.527 | 0.504 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.560 | 0.577 | 0.578 | 0.558 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.487 | 0.509 | 0.512 | 0.485 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.545 | 0.551 | 0.552 | 0.542 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.345 | 1.454 | 1.467 | 1.343 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.458 | 0.461 | 0.461 | 0.456 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.497 | 0.508 | 0.509 | 0.495 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.539 | 0.559 | 0.561 | 0.537 |

#### whale_25pct: filter p50/p95/p99 **0.136 / 0.150 / 0.152 ms**, mean `|S|` **23762**, selectivity **0.2376**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 6.376 | 7.139 | 7.234 | 6.373 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.918 | 3.120 | 3.147 | 2.915 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 14.393 | 15.849 | 16.028 | 14.391 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 2.168 | 3.869 | 4.105 | 2.164 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 2.877 | 2.934 | 2.940 | 2.874 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 3.580 | 4.178 | 4.180 | 3.578 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 7.365 | 10.441 | 10.776 | 7.363 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.494 | 2.662 | 2.682 | 2.492 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 14.434 | 15.723 | 15.865 | 14.433 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 2.030 | 3.783 | 4.020 | 2.027 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 2.703 | 2.798 | 2.809 | 2.700 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 3.533 | 4.049 | 4.050 | 3.529 |

### `ecommerce_compound` HNSW 214.88s / IVF 11.42s / unfiltered R=0.975

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 617533472 | 617533804 / 572641319 | 1.005× |
| UpfrontQuantExactSIMD | 636733472 | 636734070 / 591847424 | 1.036× |
| UpfrontSQ4FastScan | 694345760 | 694346840 / 630475217 | 1.130× |
| MaskSwitchedIVF | 705255816 | 696676842 / 632465875 | 1.134× |
| BudgetQuantHNSW | 704733472 | 704735820 / 601090684 | 1.147× |
| AdaptiveFilteredRouter | 869268104 | 860691894 / 718749138 | 1.401× |

#### tight_range: filter p50/p95/p99 **1.571 / 1.607 / 1.610 ms**, mean `|S|` **278**, selectivity **0.0028**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.072 | 0.078 | 0.079 | 0.071 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.086 | 0.098 | 0.099 | 0.085 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.322 | 0.334 | 0.335 | 0.320 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.654 | 0.848 | 0.861 | 0.652 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.081 | 0.086 | 0.087 | 0.080 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.082 | 0.086 | 0.087 | 0.081 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.071 | 0.073 | 0.073 | 0.070 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.082 | 0.091 | 0.092 | 0.081 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.304 | 0.315 | 0.316 | 0.303 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.540 | 0.559 | 0.562 | 0.537 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.082 | 0.087 | 0.088 | 0.081 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.081 | 0.086 | 0.086 | 0.081 |

#### mid_range: filter p50/p95/p99 **2.845 / 2.976 / 2.993 ms**, mean `|S|` **613**, selectivity **0.0061**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.180 | 0.182 | 0.182 | 0.178 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.217 | 0.231 | 0.233 | 0.215 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.583 | 0.608 | 0.611 | 0.581 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.475 | 0.685 | 0.714 | 0.474 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.206 | 0.225 | 0.226 | 0.204 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.193 | 0.284 | 0.296 | 0.191 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.179 | 0.181 | 0.181 | 0.177 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.200 | 0.212 | 0.214 | 0.198 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.570 | 0.573 | 0.573 | 0.568 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.471 | 0.476 | 0.476 | 0.469 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.188 | 0.193 | 0.193 | 0.187 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.191 | 0.193 | 0.193 | 0.188 |

#### wide_range: filter p50/p95/p99 **4.986 / 5.096 / 5.107 ms**, mean `|S|` **1155**, selectivity **0.0115**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.328 | 0.332 | 0.333 | 0.326 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.378 | 0.390 | 0.391 | 0.376 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.926 | 0.978 | 0.985 | 0.925 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.637 | 0.964 | 1.010 | 0.635 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.347 | 0.369 | 0.372 | 0.345 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.337 | 0.343 | 0.343 | 0.335 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.325 | 0.337 | 0.339 | 0.323 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.362 | 0.433 | 0.441 | 0.360 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.922 | 0.935 | 0.935 | 0.919 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.604 | 0.609 | 0.610 | 0.601 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.339 | 0.371 | 0.375 | 0.337 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.337 | 0.343 | 0.343 | 0.334 |

### `time_window_drift` HNSW 250.77s / IVF 11.51s / unfiltered R=0.975

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 616551168 | 616551500 / 572036944 | 1.004× |
| UpfrontQuantExactSIMD | 635751168 | 635751766 / 591243050 | 1.035× |
| UpfrontSQ4FastScan | 693363456 | 693364536 / 629795877 | 1.129× |
| MaskSwitchedIVF | 704273512 | 695694538 / 631780640 | 1.132× |
| BudgetQuantHNSW | 703751168 | 703753516 / 600478207 | 1.145× |
| AdaptiveFilteredRouter | 868285800 | 859709590 / 717980836 | 1.399× |

#### 7d: filter p50/p95/p99 **0.296 / 0.320 / 0.323 ms**, mean `|S|` **2075**, selectivity **0.0208**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.573 | 0.584 | 0.585 | 0.568 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.699 | 0.711 | 0.711 | 0.696 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.597 | 1.749 | 1.762 | 1.594 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 3.226 | 6.593 | 7.035 | 3.224 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.589 | 0.596 | 0.597 | 0.586 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.671 | 0.684 | 0.685 | 0.669 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.559 | 0.581 | 0.583 | 0.556 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.607 | 0.624 | 0.627 | 0.605 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.479 | 1.493 | 1.494 | 1.476 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 2.885 | 2.978 | 2.991 | 2.883 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.571 | 0.598 | 0.601 | 0.569 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.623 | 0.632 | 0.633 | 0.620 |

#### 30d: filter p50/p95/p99 **1.085 / 3.178 / 3.473 ms**, mean `|S|` **8724**, selectivity **0.0872**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 2.114 | 2.130 | 2.132 | 2.110 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.748 | 1.847 | 1.860 | 1.746 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 5.427 | 5.791 | 5.839 | 5.426 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 8.408 | 11.632 | 12.055 | 8.405 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 2.039 | 2.427 | 2.479 | 2.036 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.720 | 1.735 | 1.737 | 1.718 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 2.101 | 2.115 | 2.116 | 2.099 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.641 | 1.681 | 1.685 | 1.639 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 5.406 | 5.431 | 5.433 | 5.395 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 8.031 | 8.111 | 8.113 | 8.028 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 1.766 | 2.250 | 2.298 | 1.763 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.697 | 1.714 | 1.716 | 1.695 |

#### 90d: filter p50/p95/p99 **2.153 / 2.221 / 2.229 ms**, mean `|S|` **29789**, selectivity **0.2979**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 7.019 | 7.088 | 7.098 | 7.017 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.663 | 3.096 | 3.147 | 2.631 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 17.678 | 19.073 | 19.253 | 17.669 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 7.185 | 13.242 | 13.970 | 7.183 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 2.002 | 2.245 | 2.272 | 2.000 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 3.157 | 3.227 | 3.233 | 3.155 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 7.557 | 10.408 | 10.754 | 7.555 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.591 | 2.740 | 2.758 | 2.589 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 17.597 | 18.836 | 18.992 | 17.585 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 6.880 | 12.410 | 13.101 | 6.878 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 1.978 | 2.088 | 2.092 | 1.975 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 3.175 | 3.192 | 3.194 | 3.172 |

### `multilabel_and_not` HNSW 257.60s / IVF 11.25s / unfiltered R=0.983

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 618127830 | 618128162 / 573004108 | 1.006× |
| UpfrontQuantExactSIMD | 637327830 | 637328428 / 592210218 | 1.037× |
| UpfrontSQ4FastScan | 694940118 | 694941198 / 630816892 | 1.131× |
| MaskSwitchedIVF | 705850174 | 697271200 / 632798482 | 1.135× |
| BudgetQuantHNSW | 705327830 | 705330178 / 601450809 | 1.148× |
| AdaptiveFilteredRouter | 869862462 | 861286252 / 719057967 | 1.402× |

#### and_sparse_rare: filter p50/p95/p99 **0.024 / 0.054 / 0.057 ms**, mean `|S|` **184**, selectivity **0.0018**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.063 | 0.098 | 0.101 | 0.062 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.054 | 0.104 | 0.109 | 0.054 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.277 | 0.278 | 0.278 | 0.269 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.504 | 1.113 | 1.167 | 0.503 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.067 | 0.074 | 0.074 | 0.067 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.054 | 0.063 | 0.064 | 0.053 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.045 | 0.050 | 0.051 | 0.044 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.050 | 0.057 | 0.058 | 0.049 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.214 | 0.232 | 0.234 | 0.213 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.527 | 0.530 | 0.530 | 0.525 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.052 | 0.060 | 0.060 | 0.051 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.054 | 0.057 | 0.057 | 0.053 |

#### and_sparse_mid: filter p50/p95/p99 **0.061 / 0.067 / 0.068 ms**, mean `|S|` **4056**, selectivity **0.0406**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 1.001 | 1.031 | 1.034 | 0.999 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.322 | 1.338 | 1.339 | 1.320 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.705 | 2.883 | 2.899 | 2.703 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 6.059 | 10.474 | 10.866 | 6.057 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 1.020 | 1.118 | 1.127 | 1.018 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.276 | 1.276 | 1.276 | 1.273 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.972 | 0.997 | 1.000 | 0.970 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.219 | 1.226 | 1.226 | 1.216 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.638 | 2.651 | 2.652 | 2.637 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 4.888 | 5.006 | 5.016 | 4.885 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.990 | 1.015 | 1.017 | 0.988 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.208 | 1.215 | 1.216 | 1.204 |

#### or_broad_15: filter p50/p95/p99 **0.044 / 0.080 / 0.084 ms**, mean `|S|` **13602**, selectivity **0.1360**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 3.170 | 3.222 | 3.227 | 3.168 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.058 | 2.321 | 2.345 | 2.056 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 8.321 | 8.950 | 9.005 | 8.319 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 10.878 | 16.510 | 17.011 | 10.875 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 1.702 | 1.779 | 1.786 | 1.699 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.904 | 3.127 | 3.146 | 2.900 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 3.338 | 4.330 | 4.419 | 3.335 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.881 | 1.893 | 1.894 | 1.879 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 9.683 | 10.860 | 10.964 | 9.679 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 12.489 | 16.277 | 16.613 | 12.486 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 1.739 | 2.260 | 2.306 | 1.737 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.756 | 3.159 | 3.194 | 2.753 |

#### or_broad_40: filter p50/p95/p99 **0.259 / 0.261 / 0.261 ms**, mean `|S|` **42269**, selectivity **0.4227**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 23.254 | 23.462 | 23.481 | 23.251 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 4.101 | 4.172 | 4.179 | 4.099 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 27.216 | 27.364 | 27.377 | 27.213 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 9.116 | 13.899 | 14.324 | 9.114 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 3.661 | 4.183 | 4.229 | 3.657 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 4.262 | 4.291 | 4.293 | 4.260 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 22.864 | 23.218 | 23.249 | 22.862 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 3.625 | 3.771 | 3.784 | 3.622 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 25.366 | 26.895 | 27.031 | 25.363 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 8.978 | 13.781 | 14.208 | 8.976 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 3.596 | 39.648 | 42.853 | 3.593 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 4.321 | 4.348 | 4.350 | 4.319 |

### `geo_compliance` HNSW 338.51s / IVF 11.80s / unfiltered R=0.625

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 615646240 | 615646572 / 571470980 | 1.002× |
| UpfrontQuantExactSIMD | 634846240 | 634846838 / 590677085 | 1.033× |
| UpfrontSQ4FastScan | 692458528 | 692459608 / 629734455 | 1.127× |
| MaskSwitchedIVF | 703368584 | 694789610 / 631687233 | 1.131× |
| BudgetQuantHNSW | 702846240 | 702848588 / 599744990 | 1.144× |
| AdaptiveFilteredRouter | 867380872 | 858804662 / 718224718 | 1.398× |

#### single_region: filter p50/p95/p99 **0.020 / 0.036 / 0.038 ms**, mean `|S|` **1493**, selectivity **0.0149**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.412 | 0.418 | 0.419 | 0.410 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.511 | 0.540 | 0.543 | 0.510 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.236 | 1.306 | 1.314 | 1.234 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 1.815 | 2.891 | 3.037 | 1.813 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.428 | 0.439 | 0.439 | 0.426 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.499 | 0.673 | 0.697 | 0.497 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.403 | 0.409 | 0.409 | 0.401 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.449 | 0.466 | 0.467 | 0.448 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.144 | 1.162 | 1.164 | 1.141 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 1.703 | 1.754 | 1.762 | 1.701 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.417 | 0.425 | 0.426 | 0.416 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.456 | 0.466 | 0.467 | 0.454 |

#### neighbor_regions: filter p50/p95/p99 **0.027 / 0.044 / 0.046 ms**, mean `|S|` **2972**, selectivity **0.0297**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.775 | 0.784 | 0.785 | 0.772 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.933 | 0.937 | 0.938 | 0.931 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.074 | 2.293 | 2.323 | 2.072 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 3.095 | 4.986 | 5.218 | 3.093 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.791 | 0.833 | 0.838 | 0.789 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.918 | 0.926 | 0.926 | 0.916 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.754 | 0.776 | 0.779 | 0.752 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.872 | 0.976 | 0.987 | 0.870 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.068 | 2.137 | 2.146 | 2.066 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 2.874 | 3.389 | 3.461 | 2.872 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.779 | 0.959 | 0.984 | 0.778 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.876 | 0.890 | 0.891 | 0.874 |

#### bloc_regions: filter p50/p95/p99 **0.021 / 0.026 / 0.027 ms**, mean `|S|` **4487**, selectivity **0.0449**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 1.131 | 1.154 | 1.156 | 1.128 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.407 | 1.435 | 1.436 | 1.405 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 3.020 | 3.391 | 3.437 | 3.018 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 4.984 | 7.782 | 8.136 | 4.982 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 1.161 | 1.178 | 1.179 | 1.159 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.277 | 1.320 | 1.322 | 1.275 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 1.124 | 1.148 | 1.150 | 1.122 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.242 | 1.257 | 1.258 | 1.240 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 3.001 | 3.207 | 3.229 | 2.999 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 4.707 | 5.958 | 6.121 | 4.705 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 1.096 | 1.115 | 1.118 | 1.093 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.267 | 1.304 | 1.309 | 1.265 |

## Scale `n200000_d768` (N=200000, D=768, Q=8)

HNSW build sum **1642.46s**, IVF build sum **59.84s**.

### Aggregate R≥0.95

| Method | mean Recall@10 | min Recall@10 | ANN p50 ms | ANN p95 ms | ANN p99 ms | CPU p50 ms | Filter p50 ms | E2E p50 ms | Holds target |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ExactSIMD | 1.000 | 1.000 | 4.354 | 4.509 | 4.522 | 4.351 | 1.805 | 6.159 | True |
| UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.941 | 2.029 | 2.037 | 1.938 | 1.805 | 3.746 | True |
| UpfrontSQ4FastScan | 1.000 | 1.000 | 5.894 | 6.082 | 6.099 | 5.892 | 1.805 | 7.700 | True |
| MaskSwitchedIVF | 1.000 | 1.000 | 5.892 | 7.119 | 7.228 | 5.889 | 1.805 | 7.697 | True |
| BudgetQuantHNSW | 0.981 | 0.600 | 1.321 | 1.482 | 1.497 | 1.318 | 1.805 | 3.127 | False |
| AdaptiveFilteredRouter | 1.000 | 1.000 | 1.960 | 2.009 | 2.013 | 1.958 | 1.805 | 3.765 | True |

Router holds target: **True**. Matches or beats every static method on aggregate p50: **False**.

### Aggregate R≥0.98

| Method | mean Recall@10 | min Recall@10 | ANN p50 ms | ANN p95 ms | ANN p99 ms | CPU p50 ms | Filter p50 ms | E2E p50 ms | Holds target |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| ExactSIMD | 1.000 | 1.000 | 7.810 | 10.817 | 11.085 | 7.787 | 1.805 | 9.615 | True |
| UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.759 | 1.804 | 1.809 | 1.756 | 1.805 | 3.564 | True |
| UpfrontSQ4FastScan | 1.000 | 1.000 | 5.815 | 5.981 | 5.996 | 5.812 | 1.805 | 7.620 | True |
| MaskSwitchedIVF | 1.000 | 1.000 | 5.235 | 5.798 | 5.848 | 5.232 | 1.805 | 7.040 | True |
| BudgetQuantHNSW | 0.981 | 0.600 | 1.242 | 1.398 | 1.411 | 1.240 | 1.805 | 3.047 | False |
| AdaptiveFilteredRouter | 1.000 | 1.000 | 1.911 | 1.937 | 1.939 | 1.908 | 1.805 | 3.717 | True |

Router holds target: **True**. Matches or beats every static method on aggregate p50: **False**.

### `multi_tenant_acl` HNSW 339.10s / IVF 13.51s / unfiltered R=0.713

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 616791944 | 616792276 / 571993972 | 1.004× |
| UpfrontQuantExactSIMD | 635991944 | 635992542 / 591200078 | 1.035× |
| UpfrontSQ4FastScan | 693598088 | 693599168 / 629129112 | 1.129× |
| MaskSwitchedIVF | 702867592 | 695767518 / 630825256 | 1.132× |
| BudgetQuantHNSW | 771991944 | 771994292 / 610380781 | 1.257× |
| AdaptiveFilteredRouter | 934873736 | 927776426 / 726347205 | 1.510× |

#### tiny_0.1pct: filter p50/p95/p99 **0.117 / 0.133 / 0.134 ms**, mean `|S|` **184**, selectivity **0.0009**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.037 | 0.045 | 0.046 | 0.037 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.073 | 0.078 | 0.078 | 0.070 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.158 | 0.173 | 0.174 | 0.156 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.248 | 0.261 | 0.262 | 0.246 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.071 | 0.073 | 0.074 | 0.069 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.041 | 0.045 | 0.045 | 0.040 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.031 | 0.482 | 0.522 | 0.030 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.034 | 0.042 | 0.043 | 0.034 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.112 | 0.113 | 0.113 | 0.111 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.172 | 0.180 | 0.181 | 0.172 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.038 | 0.039 | 0.040 | 0.038 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.038 | 0.044 | 0.044 | 0.037 |

#### medium_2pct: filter p50/p95/p99 **0.077 / 0.089 / 0.090 ms**, mean `|S|` **3745**, selectivity **0.0187**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.558 | 0.559 | 0.559 | 0.557 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.763 | 0.785 | 0.787 | 0.761 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.390 | 1.529 | 1.541 | 1.388 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.510 | 0.635 | 0.646 | 0.508 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.592 | 0.606 | 0.607 | 0.588 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.571 | 0.571 | 0.571 | 0.568 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.559 | 0.561 | 0.562 | 0.558 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.709 | 0.735 | 0.738 | 0.708 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.355 | 1.367 | 1.368 | 1.353 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.458 | 0.468 | 0.468 | 0.456 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.607 | 0.610 | 0.610 | 0.606 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.588 | 0.598 | 0.599 | 0.576 |

#### whale_25pct: filter p50/p95/p99 **0.184 / 0.290 / 0.300 ms**, mean `|S|` **47524**, selectivity **0.2376**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 13.461 | 13.966 | 14.011 | 13.458 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 4.956 | 4.962 | 4.963 | 4.953 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 15.939 | 16.254 | 16.282 | 15.937 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 3.076 | 4.019 | 4.102 | 3.074 |
| 0.95 | BudgetQuantHNSW | 0.750 | 0.600 | 2.292 | 2.432 | 2.445 | 2.289 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 4.782 | 5.065 | 5.090 | 4.779 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 11.241 | 11.604 | 11.637 | 11.239 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 4.293 | 4.315 | 4.317 | 4.282 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 15.654 | 16.047 | 16.082 | 15.651 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 3.086 | 3.975 | 4.054 | 3.083 |
| 0.98 | BudgetQuantHNSW | 0.750 | 0.600 | 2.580 | 2.785 | 2.803 | 2.578 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 4.990 | 5.068 | 5.074 | 4.987 |

### `ecommerce_compound` HNSW 276.51s / IVF 12.07s / unfiltered R=0.925

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 620654086 | 620654418 / 574382781 | 1.010× |
| UpfrontQuantExactSIMD | 639854086 | 639854684 / 593588888 | 1.041× |
| UpfrontSQ4FastScan | 697460230 | 697461310 / 631610423 | 1.135× |
| MaskSwitchedIVF | 706729734 | 699629660 / 633327564 | 1.139× |
| BudgetQuantHNSW | 775854086 | 775856434 / 612792168 | 1.263× |
| AdaptiveFilteredRouter | 938735878 | 931638568 / 728964593 | 1.516× |

#### tight_range: filter p50/p95/p99 **3.145 / 3.147 / 3.147 ms**, mean `|S|` **537**, selectivity **0.0027**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.089 | 0.264 | 0.279 | 0.086 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.106 | 0.127 | 0.129 | 0.105 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.302 | 0.317 | 0.319 | 0.300 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.525 | 0.781 | 0.804 | 0.523 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.100 | 0.108 | 0.109 | 0.099 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.091 | 0.095 | 0.095 | 0.091 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.081 | 0.082 | 0.082 | 0.080 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.099 | 0.102 | 0.102 | 0.098 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.277 | 0.296 | 0.297 | 0.276 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.507 | 0.524 | 0.525 | 0.505 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.098 | 0.101 | 0.101 | 0.097 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.096 | 0.104 | 0.104 | 0.094 |

#### mid_range: filter p50/p95/p99 **5.881 / 5.901 / 5.902 ms**, mean `|S|` **1280**, selectivity **0.0064**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.217 | 0.223 | 0.224 | 0.216 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.266 | 0.290 | 0.292 | 0.264 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.573 | 0.597 | 0.599 | 0.571 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.431 | 0.689 | 0.711 | 0.430 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.234 | 0.238 | 0.238 | 0.232 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.232 | 0.237 | 0.237 | 0.229 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.251 | 0.320 | 0.326 | 0.249 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.236 | 0.248 | 0.249 | 0.234 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.542 | 0.557 | 0.558 | 0.540 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.427 | 0.428 | 0.428 | 0.426 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.234 | 0.254 | 0.256 | 0.232 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.225 | 0.234 | 0.235 | 0.223 |

#### wide_range: filter p50/p95/p99 **10.378 / 10.512 / 10.524 ms**, mean `|S|` **2323**, selectivity **0.0116**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.374 | 0.375 | 0.375 | 0.372 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.455 | 0.461 | 0.462 | 0.452 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.952 | 0.966 | 0.968 | 0.950 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 0.756 | 0.931 | 0.946 | 0.753 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.391 | 0.391 | 0.391 | 0.389 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.378 | 0.382 | 0.383 | 0.376 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.365 | 0.366 | 0.366 | 0.363 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.428 | 0.430 | 0.430 | 0.426 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.921 | 0.940 | 0.942 | 0.919 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.553 | 0.553 | 0.553 | 0.550 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.390 | 0.390 | 0.391 | 0.388 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.377 | 0.378 | 0.378 | 0.375 |

### `time_window_drift` HNSW 304.19s / IVF 11.92s / unfiltered R=0.900

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 618652864 | 618653196 / 573140835 | 1.007× |
| UpfrontQuantExactSIMD | 637852864 | 637853462 / 592346942 | 1.038× |
| UpfrontSQ4FastScan | 695459008 | 695460088 / 630295482 | 1.132× |
| MaskSwitchedIVF | 704728512 | 697628438 / 631991740 | 1.135× |
| BudgetQuantHNSW | 773852864 | 773855212 / 611547138 | 1.260× |
| AdaptiveFilteredRouter | 936734656 | 929637346 / 727552690 | 1.513× |

#### 7d: filter p50/p95/p99 **0.571 / 0.586 / 0.587 ms**, mean `|S|` **4261**, selectivity **0.0213**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.658 | 0.679 | 0.681 | 0.654 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.842 | 0.844 | 0.844 | 0.837 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.560 | 1.697 | 1.709 | 1.558 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 3.803 | 7.263 | 7.570 | 3.801 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.671 | 0.747 | 0.754 | 0.669 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.746 | 0.751 | 0.751 | 0.744 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.657 | 0.670 | 0.671 | 0.655 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.710 | 0.736 | 0.738 | 0.708 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.544 | 1.555 | 1.556 | 1.540 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 3.095 | 3.107 | 3.108 | 3.091 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.648 | 0.649 | 0.649 | 0.646 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.725 | 0.747 | 0.749 | 0.724 |

#### 30d: filter p50/p95/p99 **2.006 / 2.046 / 2.050 ms**, mean `|S|` **17823**, selectivity **0.0891**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 2.429 | 2.431 | 2.432 | 2.426 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.712 | 2.990 | 3.014 | 2.710 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 5.595 | 6.113 | 6.159 | 5.593 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 10.348 | 14.267 | 14.615 | 10.346 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 2.472 | 2.484 | 2.486 | 2.469 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 3.123 | 3.207 | 3.214 | 3.121 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 2.415 | 2.475 | 2.481 | 2.414 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 2.465 | 2.466 | 2.466 | 2.462 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 5.602 | 6.041 | 6.080 | 5.600 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 9.838 | 11.881 | 12.063 | 9.836 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 2.170 | 2.352 | 2.368 | 2.165 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.947 | 3.022 | 3.028 | 2.945 |

#### 90d: filter p50/p95/p99 **4.390 / 4.420 / 4.423 ms**, mean `|S|` **59735**, selectivity **0.2987**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 13.094 | 13.764 | 13.823 | 13.092 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 4.841 | 5.081 | 5.103 | 4.838 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 19.195 | 19.821 | 19.877 | 19.192 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 11.669 | 14.564 | 14.821 | 11.667 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 2.895 | 3.248 | 3.279 | 2.884 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 5.286 | 5.293 | 5.294 | 5.284 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 14.812 | 15.505 | 15.566 | 14.810 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 4.684 | 4.783 | 4.791 | 4.681 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 19.023 | 19.798 | 19.867 | 19.021 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 11.687 | 14.422 | 14.666 | 11.684 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 2.727 | 3.038 | 3.065 | 2.723 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 5.194 | 5.233 | 5.236 | 5.191 |

### `multilabel_and_not` HNSW 337.70s / IVF 11.59s / unfiltered R=0.888

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 621781568 | 621781900 / 575073373 | 1.012× |
| UpfrontQuantExactSIMD | 640981568 | 640982166 / 594279478 | 1.043× |
| UpfrontSQ4FastScan | 698587712 | 698588792 / 632260283 | 1.137× |
| MaskSwitchedIVF | 707857216 | 700757142 / 633958939 | 1.141× |
| BudgetQuantHNSW | 776981568 | 776983916 / 613482404 | 1.265× |
| AdaptiveFilteredRouter | 939863360 | 932766050 / 729554880 | 1.518× |

#### and_sparse_rare: filter p50/p95/p99 **0.027 / 0.030 / 0.031 ms**, mean `|S|` **369**, selectivity **0.0018**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.059 | 0.063 | 0.063 | 0.056 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.088 | 0.096 | 0.096 | 0.087 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.261 | 0.273 | 0.274 | 0.259 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 1.061 | 1.469 | 1.505 | 1.058 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.077 | 0.087 | 0.087 | 0.076 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.076 | 0.086 | 0.087 | 0.074 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.055 | 0.057 | 0.057 | 0.054 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.074 | 0.082 | 0.082 | 0.072 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.327 | 0.439 | 0.449 | 0.326 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 0.555 | 0.566 | 0.567 | 0.553 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.069 | 0.072 | 0.072 | 0.068 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.066 | 0.069 | 0.069 | 0.065 |

#### and_sparse_mid: filter p50/p95/p99 **0.070 / 0.089 / 0.090 ms**, mean `|S|` **8058**, selectivity **0.0403**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 1.154 | 1.170 | 1.171 | 1.151 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.791 | 1.824 | 1.827 | 1.788 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.988 | 3.190 | 3.208 | 2.986 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 11.100 | 13.705 | 13.937 | 11.097 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 1.095 | 1.194 | 1.203 | 1.093 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.553 | 1.624 | 1.631 | 1.550 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 1.127 | 1.128 | 1.128 | 1.125 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.445 | 1.468 | 1.470 | 1.442 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.858 | 2.926 | 2.932 | 2.849 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 6.656 | 7.790 | 7.890 | 6.654 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.913 | 0.930 | 0.931 | 0.910 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.518 | 1.583 | 1.588 | 1.516 |

#### or_broad_15: filter p50/p95/p99 **0.429 / 0.790 / 0.823 ms**, mean `|S|` **27269**, selectivity **0.1363**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 5.032 | 5.897 | 5.974 | 5.021 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 3.502 | 3.799 | 3.825 | 3.500 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 9.526 | 10.113 | 10.165 | 9.523 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 21.500 | 21.529 | 21.531 | 21.497 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 2.671 | 3.729 | 3.823 | 2.668 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 4.465 | 4.598 | 4.610 | 4.462 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 61.477 | 107.898 | 112.025 | 61.140 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 3.612 | 3.646 | 3.649 | 3.609 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 9.340 | 10.025 | 10.086 | 9.338 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 21.055 | 21.498 | 21.537 | 21.046 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 2.410 | 3.269 | 3.345 | 2.407 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 4.031 | 4.056 | 4.058 | 4.029 |

#### or_broad_40: filter p50/p95/p99 **1.353 / 2.502 / 2.605 ms**, mean `|S|` **84464**, selectivity **0.4223**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 29.899 | 29.972 | 29.979 | 29.897 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 7.331 | 7.707 | 7.741 | 7.322 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 29.313 | 29.343 | 29.346 | 29.310 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 17.523 | 18.270 | 18.337 | 17.520 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 4.258 | 4.941 | 5.002 | 4.249 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 6.790 | 6.791 | 6.792 | 6.788 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 29.348 | 29.367 | 29.369 | 29.345 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 6.319 | 6.693 | 6.727 | 6.316 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 29.303 | 29.311 | 29.312 | 29.300 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 16.704 | 18.067 | 18.188 | 16.702 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 4.234 | 4.955 | 5.019 | 4.232 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 6.821 | 6.872 | 6.876 | 6.818 |

### `geo_compliance` HNSW 384.97s / IVF 10.75s / unfiltered R=0.412

| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|
| ExactSIMD | 616785534 | 616785866 / 571980275 | 1.004× |
| UpfrontQuantExactSIMD | 635985534 | 635986132 / 591186381 | 1.035× |
| UpfrontSQ4FastScan | 693591678 | 693592758 / 629660657 | 1.129× |
| MaskSwitchedIVF | 702861182 | 695761108 / 631325729 | 1.132× |
| BudgetQuantHNSW | 771985534 | 771987882 / 610123489 | 1.256× |
| AdaptiveFilteredRouter | 934867326 | 927770016 / 727149325 | 1.510× |

#### single_region: filter p50/p95/p99 **0.073 / 0.113 / 0.117 ms**, mean `|S|` **3053**, selectivity **0.0153**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.470 | 0.471 | 0.471 | 0.468 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.534 | 0.578 | 0.582 | 0.533 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.182 | 1.274 | 1.282 | 1.180 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 1.413 | 2.476 | 2.570 | 1.411 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.487 | 0.500 | 0.501 | 0.486 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.479 | 0.480 | 0.480 | 0.476 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.446 | 0.448 | 0.448 | 0.443 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.517 | 0.532 | 0.533 | 0.515 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 1.103 | 1.127 | 1.129 | 1.102 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 1.404 | 1.424 | 1.425 | 1.401 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.470 | 0.471 | 0.471 | 0.468 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.458 | 0.462 | 0.463 | 0.456 |

#### neighbor_regions: filter p50/p95/p99 **0.075 / 0.130 / 0.135 ms**, mean `|S|` **5956**, selectivity **0.0298**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 0.862 | 0.989 | 1.001 | 0.859 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.053 | 1.060 | 1.061 | 1.051 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.129 | 2.268 | 2.281 | 2.127 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 3.376 | 5.046 | 5.194 | 3.374 |
| 0.95 | BudgetQuantHNSW | 1.000 | 1.000 | 0.777 | 0.786 | 0.787 | 0.775 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.928 | 0.939 | 0.940 | 0.926 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 0.838 | 0.853 | 0.855 | 0.835 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.919 | 0.930 | 0.931 | 0.916 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.021 | 2.023 | 2.023 | 2.018 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 2.917 | 3.044 | 3.056 | 2.915 |
| 0.98 | BudgetQuantHNSW | 1.000 | 1.000 | 0.710 | 0.727 | 0.729 | 0.708 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.931 | 0.939 | 0.939 | 0.928 |

#### bloc_regions: filter p50/p95/p99 **0.108 / 0.145 / 0.149 ms**, mean `|S|` **9095**, selectivity **0.0455**

| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.95 | ExactSIMD | 1.000 | 1.000 | 1.266 | 1.268 | 1.268 | 1.263 |
| 0.95 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.743 | 1.782 | 1.785 | 1.730 |
| 0.95 | UpfrontSQ4FastScan | 1.000 | 1.000 | 3.247 | 3.389 | 3.402 | 3.245 |
| 0.95 | MaskSwitchedIVF | 1.000 | 1.000 | 6.926 | 8.005 | 8.101 | 6.923 |
| 0.95 | BudgetQuantHNSW | 0.950 | 0.900 | 2.060 | 2.152 | 2.160 | 2.057 |
| 0.95 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.820 | 1.979 | 1.993 | 1.817 |
| 0.98 | ExactSIMD | 1.000 | 1.000 | 1.255 | 1.260 | 1.260 | 1.252 |
| 0.98 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.598 | 1.665 | 1.671 | 1.596 |
| 0.98 | UpfrontSQ4FastScan | 1.000 | 1.000 | 3.058 | 3.127 | 3.134 | 3.055 |
| 0.98 | MaskSwitchedIVF | 1.000 | 1.000 | 4.644 | 4.847 | 4.865 | 4.641 |
| 0.98 | BudgetQuantHNSW | 0.950 | 0.900 | 1.570 | 1.721 | 1.734 | 1.567 |
| 0.98 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.577 | 1.588 | 1.589 | 1.567 |

## Honest verdict

- n100000_d768 R>=0.95: router mean p50 0.899 ms minR 1.000 holds=True; best static UpfrontQuantExactSIMD 0.840 ms holds=True; router matches/beats every static=False.
- n100000_d768 R>=0.98: router mean p50 0.896 ms minR 1.000 holds=True; best static UpfrontQuantExactSIMD 0.817 ms holds=True; router matches/beats every static=False.
- n100000_d768 HNSW build sum 656.35s, IVF build sum 23.97s.
- n100000_d1536 R>=0.95: router mean p50 1.346 ms minR 1.000 holds=True; best static BudgetQuantHNSW 1.095 ms holds=True; router matches/beats every static=False.
- n100000_d1536 R>=0.98: router mean p50 1.322 ms minR 1.000 holds=True; best static BudgetQuantHNSW 1.052 ms holds=True; router matches/beats every static=False.
- n100000_d1536 HNSW build sum 1381.78s, IVF build sum 56.08s.
- n200000_d768 R>=0.95: router mean p50 1.960 ms minR 1.000 holds=True; best static UpfrontQuantExactSIMD 1.941 ms holds=True; router matches/beats every static=False.
- n200000_d768 R>=0.98: router mean p50 1.911 ms minR 1.000 holds=True; best static UpfrontQuantExactSIMD 1.759 ms holds=True; router matches/beats every static=False.
- n200000_d768 HNSW build sum 1642.46s, IVF build sum 59.84s.
- Scenario-cell winners (96 cells): ExactSIMD 54, BudgetQuantHNSW 25, MaskSwitchedIVF 10, UpfrontQuantExactSIMD 4, AdaptiveFilteredRouter 3.
