# Filtered ANN Lab — v11 Benchmark Report

v11 Dimension × k × Recall Pareto sweep: methods `ExactSIMD, UpfrontQuantExactSIMD, UpfrontSQ4FastScan, MaskSwitchedIVF, BudgetQuantHNSW`. D=`128, 384, 768, 1536, 2048`, k=`1, 10, 50, 100`, N=100000 (N=100000 at D=2048). Wall time **2322.32s**.

CPU `Intel(R) Xeon(R) Processor`. Host SIMD flags: AVX2=**True**, AVX-512=**True**, FMA=**True**, POPCNT=**True**.

ISA runtime: flags `31` (AVX2, AVX512, FMA, POPCNT, FASTSCAN_AVX2); FastScan AVX2 vpshufb path **True**. C99 flags `-O3 -march=native -shared -fPIC -std=c99`.

Every method is charged identically for runtime Roaring predicate evaluation, match-id materialization, and mask fill, then for the search itself. Reported latency is end-to-end query time, not a pre-materialized match array.

MaskSwitchedIVF on-disk raw/compressed at N=100000 D=384: **177661090 / 160006608** (**1.157×** raw FP32).

## Dimension × Recall Pareto Winner Matrix (k=10)

| D | N | R≥0.90 | R≥0.95 | R≥0.98 | R≥0.99 |
|---|---|---|---|---|---|
| 128 | 100000 | UpfrontSQ4FastScan 4.040 ms | UpfrontSQ4FastScan 4.040 ms | UpfrontSQ4FastScan 4.040 ms | UpfrontSQ4FastScan 4.213 ms |
| 384 | 100000 | UpfrontQuantExactSIMD 3.789 ms | BudgetQuantHNSW 4.050 ms | UpfrontQuantExactSIMD 4.294 ms | UpfrontQuantExactSIMD 4.294 ms |
| 768 | 100000 | UpfrontQuantExactSIMD 4.014 ms | UpfrontQuantExactSIMD 4.014 ms | UpfrontQuantExactSIMD 4.194 ms | UpfrontQuantExactSIMD 4.194 ms |
| 1536 | 100000 | UpfrontQuantExactSIMD 4.269 ms | UpfrontQuantExactSIMD 4.269 ms | UpfrontQuantExactSIMD 4.862 ms | UpfrontQuantExactSIMD 4.862 ms |
| 2048 | 100000 | UpfrontQuantExactSIMD 3.820 ms | UpfrontQuantExactSIMD 3.820 ms | UpfrontQuantExactSIMD 4.422 ms | UpfrontQuantExactSIMD 4.422 ms |

## k × Recall Pareto Winner Matrix (D=384)

| k | N | R≥0.90 | R≥0.95 | R≥0.98 | R≥0.99 |
|---|---|---|---|---|---|
| 1 | 100000 | MaskSwitchedIVF 3.885 ms | BudgetQuantHNSW 4.023 ms | BudgetQuantHNSW 4.023 ms | BudgetQuantHNSW 4.023 ms |
| 10 | 100000 | UpfrontQuantExactSIMD 3.789 ms | BudgetQuantHNSW 4.050 ms | UpfrontQuantExactSIMD 4.294 ms | UpfrontQuantExactSIMD 4.294 ms |
| 50 | 100000 | UpfrontQuantExactSIMD 4.476 ms | UpfrontQuantExactSIMD 4.476 ms | BudgetQuantHNSW 4.624 ms | ExactSIMD 4.628 ms |
| 100 | 100000 | ExactSIMD 4.444 ms | ExactSIMD 4.444 ms | ExactSIMD 4.444 ms | ExactSIMD 4.444 ms |

## D × Recall method detail

### D=128 N=100000 k=10 HNSW build 49.21s IVF build 0.76s

| Method | R≥0.90 p50 / speedup / minR | R≥0.95 p50 / speedup / minR | R≥0.98 p50 / speedup / minR | R≥0.99 p50 / speedup / minR | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 4.534 ms / 1.00× / minR 1.000 | 4.534 ms / 1.00× / minR 1.000 | 4.534 ms / 1.00× / minR 1.000 | 4.534 ms / 1.00× / minR 1.000 | 55211200 | 55175500 / 50234830 | 1.078× |
| UpfrontQuantExactSIMD | 4.179 ms / 1.08× / minR 0.963 | 4.179 ms / 1.08× / minR 0.963 | 4.179 ms / 1.08× / minR 0.963 miss | 4.179 ms / 1.08× / minR 0.963 miss | 56811200 | 56775766 / 51835566 | 1.109× |
| UpfrontSQ4FastScan | 4.040 ms / 1.12× / minR 0.981 | 4.040 ms / 1.12× / minR 0.981 | 4.040 ms / 1.12× / minR 0.981 | 4.213 ms / 1.08× / minR 1.000 | 61612224 | 61577272 / 55068572 | 1.203× |
| MaskSwitchedIVF | 4.796 ms / 0.95× / minR 0.981 | 4.796 ms / 0.95× / minR 0.981 | 4.796 ms / 0.95× / minR 0.981 | 5.169 ms / 0.88× / minR 1.000 | 63623720 | 62138826 / 55456292 | 1.214× |
| BudgetQuantHNSW | 4.482 ms / 1.01× / minR 0.988 | 4.482 ms / 1.01× / minR 0.988 | 4.482 ms / 1.01× / minR 0.988 | 5.196 ms / 0.87× / minR 0.994 | 124811200 | 124777516 / 61105598 | 2.437× |

### D=384 N=100000 k=10 HNSW build 112.44s IVF build 2.34s

| Method | R≥0.90 p50 / speedup / minR | R≥0.95 p50 / speedup / minR | R≥0.98 p50 / speedup / minR | R≥0.99 p50 / speedup / minR | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 4.350 ms / 1.00× / minR 1.000 | 4.350 ms / 1.00× / minR 1.000 | 4.350 ms / 1.00× / minR 1.000 | 4.350 ms / 1.00× / minR 1.000 | 157609344 | 157574180 / 144950552 | 1.026× |
| UpfrontQuantExactSIMD | 3.789 ms / 1.15× / minR 0.938 | 4.294 ms / 1.01× / minR 0.994 | 4.294 ms / 1.01× / minR 0.994 | 4.294 ms / 1.01× / minR 0.994 | 162409344 | 162374446 / 149752261 | 1.057× |
| UpfrontSQ4FastScan | 4.850 ms / 0.90× / minR 0.963 | 4.850 ms / 0.90× / minR 0.963 | 4.859 ms / 0.90× / minR 0.994 | 4.859 ms / 0.90× / minR 0.994 | 176812416 | 176778000 / 159326027 | 1.151× |
| MaskSwitchedIVF | 4.603 ms / 0.95× / minR 0.950 | 4.603 ms / 0.95× / minR 0.950 | 4.943 ms / 0.88× / minR 0.988 | 5.252 ms / 0.83× / minR 0.994 | 180441832 | 177661090 / 160006608 | 1.157× |
| BudgetQuantHNSW | 3.963 ms / 1.10× / minR 0.938 | 4.050 ms / 1.07× / minR 0.975 | 4.616 ms / 0.94× / minR 1.000 | 4.616 ms / 0.94× / minR 1.000 | 230409344 | 230376196 / 159018969 | 1.500× |

### D=768 N=100000 k=10 HNSW build 183.71s IVF build 4.19s

| Method | R≥0.90 p50 / speedup / minR | R≥0.95 p50 / speedup / minR | R≥0.98 p50 / speedup / minR | R≥0.99 p50 / speedup / minR | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 6.304 ms / 1.00× / minR 1.000 | 6.304 ms / 1.00× / minR 1.000 | 6.304 ms / 1.00× / minR 1.000 | 6.304 ms / 1.00× / minR 1.000 | 311222112 | 311184608 / 287960867 | 1.013× |
| UpfrontQuantExactSIMD | 4.014 ms / 1.57× / minR 0.975 | 4.014 ms / 1.57× / minR 0.975 | 4.194 ms / 1.50× / minR 0.994 | 4.194 ms / 1.50× / minR 0.994 | 320822112 | 320784874 / 297564045 | 1.044× |
| UpfrontSQ4FastScan | 6.743 ms / 0.93× / minR 0.969 | 6.743 ms / 0.93× / minR 0.969 | 7.432 ms / 0.85× / minR 1.000 | 7.432 ms / 0.85× / minR 1.000 | 349628256 | 349591500 / 316655068 | 1.138× |
| MaskSwitchedIVF | 6.262 ms / 1.01× / minR 0.988 | 6.262 ms / 1.01× / minR 0.988 | 6.262 ms / 1.01× / minR 0.988 | 8.343 ms / 0.76× / minR 0.994 | 355684552 | 350956894 / 317776136 | 1.142× |
| BudgetQuantHNSW | 5.055 ms / 1.25× / minR 1.000 | 5.055 ms / 1.25× / minR 1.000 | 5.055 ms / 1.25× / minR 1.000 | 5.055 ms / 1.25× / minR 1.000 | 388822112 | 388786624 / 306826999 | 1.266× |

### D=1536 N=100000 k=10 HNSW build 382.90s IVF build 10.20s

| Method | R≥0.90 p50 / speedup / minR | R≥0.95 p50 / speedup / minR | R≥0.98 p50 / speedup / minR | R≥0.99 p50 / speedup / minR | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 11.756 ms / 1.00× / minR 1.000 | 11.756 ms / 1.00× / minR 1.000 | 11.756 ms / 1.00× / minR 1.000 | 11.756 ms / 1.00× / minR 1.000 | 618399968 | 618366632 / 573381654 | 1.006× |
| UpfrontQuantExactSIMD | 4.269 ms / 2.75× / minR 0.969 | 4.269 ms / 2.75× / minR 0.969 | 4.862 ms / 2.42× / minR 1.000 | 4.862 ms / 2.42× / minR 1.000 | 637599968 | 637566898 / 592587759 | 1.038× |
| UpfrontSQ4FastScan | 13.633 ms / 0.86× / minR 1.000 | 13.633 ms / 0.86× / minR 1.000 | 13.633 ms / 0.86× / minR 1.000 | 13.633 ms / 0.86× / minR 1.000 | 695212256 | 695179668 / 630711277 | 1.131× |
| MaskSwitchedIVF | 6.103 ms / 1.93× / minR 0.994 | 6.103 ms / 1.93× / minR 0.994 | 6.103 ms / 1.93× / minR 0.994 | 6.103 ms / 1.93× / minR 0.994 | 706122312 | 697509670 / 632721793 | 1.135× |
| BudgetQuantHNSW | 5.320 ms / 2.21× / minR 1.000 | 5.320 ms / 2.21× / minR 1.000 | 5.320 ms / 2.21× / minR 1.000 | 5.320 ms / 2.21× / minR 1.000 | 705599968 | 705568648 / 601850889 | 1.148× |

### D=2048 N=100000 k=10 HNSW build 484.86s IVF build 15.40s

| Method | R≥0.90 p50 / speedup / minR | R≥0.95 p50 / speedup / minR | R≥0.98 p50 / speedup / minR | R≥0.99 p50 / speedup / minR | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 9.520 ms / 1.00× / minR 1.000 | 9.520 ms / 1.00× / minR 1.000 | 9.520 ms / 1.00× / minR 1.000 | 9.520 ms / 1.00× / minR 1.000 | 823190272 | 823158540 / 763328363 | 1.005× |
| UpfrontQuantExactSIMD | 3.820 ms / 2.49× / minR 0.969 | 3.820 ms / 2.49× / minR 0.969 | 4.422 ms / 2.15× / minR 1.000 | 4.422 ms / 2.15× / minR 1.000 | 848790272 | 848758806 / 788936422 | 1.036× |
| UpfrontSQ4FastScan | 11.566 ms / 0.82× / minR 1.000 | 11.566 ms / 0.82× / minR 1.000 | 11.566 ms / 0.82× / minR 1.000 | 11.566 ms / 0.82× / minR 1.000 | 925606656 | 925575672 / 839750534 | 1.130× |
| MaskSwitchedIVF | 5.174 ms / 1.84× / minR 0.975 | 5.174 ms / 1.84× / minR 0.975 | 8.490 ms / 1.12× / minR 1.000 | 8.490 ms / 1.12× / minR 1.000 | 939752552 | 928548746 / 842357552 | 1.133× |
| BudgetQuantHNSW | 4.650 ms / 2.05× / minR 1.000 | 4.650 ms / 2.05× / minR 1.000 | 4.650 ms / 2.05× / minR 1.000 | 4.650 ms / 2.05× / minR 1.000 | 916790272 | 916760556 / 798198932 | 1.119× |

## k × Recall method detail

### k=1 N=100000 k=1 HNSW build 83.56s IVF build 2.64s

| Method | R≥0.90 p50 / speedup / minR | R≥0.95 p50 / speedup / minR | R≥0.98 p50 / speedup / minR | R≥0.99 p50 / speedup / minR | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 4.411 ms / 1.00× / minR 1.000 | 4.411 ms / 1.00× / minR 1.000 | 4.411 ms / 1.00× / minR 1.000 | 4.411 ms / 1.00× / minR 1.000 | 157609344 | 157574180 / 144950552 | 1.026× |
| UpfrontQuantExactSIMD | 4.410 ms / 1.00× / minR 1.000 | 4.410 ms / 1.00× / minR 1.000 | 4.410 ms / 1.00× / minR 1.000 | 4.410 ms / 1.00× / minR 1.000 | 162409344 | 162374446 / 149752261 | 1.057× |
| UpfrontSQ4FastScan | 5.032 ms / 0.88× / minR 1.000 | 5.032 ms / 0.88× / minR 1.000 | 5.032 ms / 0.88× / minR 1.000 | 5.032 ms / 0.88× / minR 1.000 | 176812416 | 176778000 / 159326027 | 1.151× |
| MaskSwitchedIVF | 3.885 ms / 1.14× / minR 0.938 | 4.673 ms / 0.94× / minR 1.000 | 4.673 ms / 0.94× / minR 1.000 | 4.673 ms / 0.94× / minR 1.000 | 180441832 | 177661090 / 160006608 | 1.157× |
| BudgetQuantHNSW | 3.930 ms / 1.12× / minR 0.938 | 4.023 ms / 1.10× / minR 1.000 | 4.023 ms / 1.10× / minR 1.000 | 4.023 ms / 1.10× / minR 1.000 | 230409344 | 230376196 / 159018969 | 1.500× |

### k=10 N=100000 k=10 HNSW build 83.56s IVF build 2.64s

| Method | R≥0.90 p50 / speedup / minR | R≥0.95 p50 / speedup / minR | R≥0.98 p50 / speedup / minR | R≥0.99 p50 / speedup / minR | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 4.350 ms / 1.00× / minR 1.000 | 4.350 ms / 1.00× / minR 1.000 | 4.350 ms / 1.00× / minR 1.000 | 4.350 ms / 1.00× / minR 1.000 | 157609344 | 157574180 / 144950552 | 1.026× |
| UpfrontQuantExactSIMD | 3.789 ms / 1.15× / minR 0.938 | 4.294 ms / 1.01× / minR 0.994 | 4.294 ms / 1.01× / minR 0.994 | 4.294 ms / 1.01× / minR 0.994 | 162409344 | 162374446 / 149752261 | 1.057× |
| UpfrontSQ4FastScan | 4.850 ms / 0.90× / minR 0.963 | 4.850 ms / 0.90× / minR 0.963 | 4.859 ms / 0.90× / minR 0.994 | 4.859 ms / 0.90× / minR 0.994 | 176812416 | 176778000 / 159326027 | 1.151× |
| MaskSwitchedIVF | 4.603 ms / 0.95× / minR 0.950 | 4.603 ms / 0.95× / minR 0.950 | 4.943 ms / 0.88× / minR 0.988 | 5.252 ms / 0.83× / minR 0.994 | 180441832 | 177661090 / 160006608 | 1.157× |
| BudgetQuantHNSW | 3.963 ms / 1.10× / minR 0.938 | 4.050 ms / 1.07× / minR 0.975 | 4.616 ms / 0.94× / minR 1.000 | 4.616 ms / 0.94× / minR 1.000 | 230409344 | 230376196 / 159018969 | 1.500× |

### k=50 N=100000 k=50 HNSW build 83.56s IVF build 2.64s

| Method | R≥0.90 p50 / speedup / minR | R≥0.95 p50 / speedup / minR | R≥0.98 p50 / speedup / minR | R≥0.99 p50 / speedup / minR | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 4.628 ms / 1.00× / minR 1.000 | 4.628 ms / 1.00× / minR 1.000 | 4.628 ms / 1.00× / minR 1.000 | 4.628 ms / 1.00× / minR 1.000 | 157609344 | 157574180 / 144950552 | 1.026× |
| UpfrontQuantExactSIMD | 4.476 ms / 1.03× / minR 0.975 | 4.476 ms / 1.03× / minR 0.975 | 4.476 ms / 1.03× / minR 0.975 miss | 4.476 ms / 1.03× / minR 0.975 miss | 162409344 | 162374446 / 149752261 | 1.057× |
| UpfrontSQ4FastScan | 5.345 ms / 0.87× / minR 1.000 | 5.345 ms / 0.87× / minR 1.000 | 5.345 ms / 0.87× / minR 1.000 | 5.345 ms / 0.87× / minR 1.000 | 176812416 | 176778000 / 159326027 | 1.151× |
| MaskSwitchedIVF | 5.099 ms / 0.91× / minR 0.941 | 5.340 ms / 0.87× / minR 0.999 | 5.340 ms / 0.87× / minR 0.999 | 5.340 ms / 0.87× / minR 0.999 | 180441832 | 177661090 / 160006608 | 1.157× |
| BudgetQuantHNSW | 4.624 ms / 1.00× / minR 0.988 | 4.624 ms / 1.00× / minR 0.988 | 4.624 ms / 1.00× / minR 0.988 | 5.368 ms / 0.86× / minR 0.988 miss | 230409344 | 230376196 / 159018969 | 1.500× |

### k=100 N=100000 k=100 HNSW build 83.56s IVF build 2.64s

| Method | R≥0.90 p50 / speedup / minR | R≥0.95 p50 / speedup / minR | R≥0.98 p50 / speedup / minR | R≥0.99 p50 / speedup / minR | RAM bytes | Disk raw / compressed | Disk vs FP32 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 4.444 ms / 1.00× / minR 1.000 | 4.444 ms / 1.00× / minR 1.000 | 4.444 ms / 1.00× / minR 1.000 | 4.444 ms / 1.00× / minR 1.000 | 157609344 | 157574180 / 144950552 | 1.026× |
| UpfrontQuantExactSIMD | 4.475 ms / 0.99× / minR 0.942 | 4.475 ms / 0.99× / minR 0.942 miss | 4.475 ms / 0.99× / minR 0.942 miss | 4.475 ms / 0.99× / minR 0.942 miss | 162409344 | 162374446 / 149752261 | 1.057× |
| UpfrontSQ4FastScan | 5.039 ms / 0.88× / minR 0.978 | 5.039 ms / 0.88× / minR 0.978 | 5.153 ms / 0.86× / minR 0.999 | 5.153 ms / 0.86× / minR 0.999 | 176812416 | 176778000 / 159326027 | 1.151× |
| MaskSwitchedIVF | 5.476 ms / 0.81× / minR 0.999 | 5.476 ms / 0.81× / minR 0.999 | 5.476 ms / 0.81× / minR 0.999 | 5.476 ms / 0.81× / minR 0.999 | 180441832 | 177661090 / 160006608 | 1.157× |
| BudgetQuantHNSW | 4.802 ms / 0.93× / minR 0.974 | 4.802 ms / 0.93× / minR 0.974 | 5.396 ms / 0.82× / minR 0.974 miss | 5.396 ms / 0.82× / minR 0.974 miss | 230409344 | 230376196 / 159018969 | 1.500× |

## Optional N=200K D=768 k=10

HNSW build **314.14s**, IVF build **11.79s**.

- R≥0.90: **UpfrontQuantExactSIMD** 5.627 ms (1.82× ExactSIMD)
- R≥0.95: **UpfrontQuantExactSIMD** 5.627 ms (1.82× ExactSIMD)
- R≥0.98: **UpfrontQuantExactSIMD** 5.904 ms (1.73× ExactSIMD)
- R≥0.99: **BudgetQuantHNSW** 6.049 ms (1.69× ExactSIMD)

## Honest verdict

- D=128 N=100000 k=10: R>=0.90: UpfrontSQ4FastScan 4.040 ms (1.12x ExactSIMD); R>=0.95: UpfrontSQ4FastScan 4.040 ms (1.12x ExactSIMD); R>=0.98: UpfrontSQ4FastScan 4.040 ms (1.12x ExactSIMD); R>=0.99: UpfrontSQ4FastScan 4.213 ms (1.08x ExactSIMD).
- D=384 N=100000 k=10: R>=0.90: UpfrontQuantExactSIMD 3.789 ms (1.15x ExactSIMD); R>=0.95: BudgetQuantHNSW 4.050 ms (1.07x ExactSIMD); R>=0.98: UpfrontQuantExactSIMD 4.294 ms (1.01x ExactSIMD); R>=0.99: UpfrontQuantExactSIMD 4.294 ms (1.01x ExactSIMD).
- D=768 N=100000 k=10: R>=0.90: UpfrontQuantExactSIMD 4.014 ms (1.57x ExactSIMD); R>=0.95: UpfrontQuantExactSIMD 4.014 ms (1.57x ExactSIMD); R>=0.98: UpfrontQuantExactSIMD 4.194 ms (1.50x ExactSIMD); R>=0.99: UpfrontQuantExactSIMD 4.194 ms (1.50x ExactSIMD).
- D=1536 N=100000 k=10: R>=0.90: UpfrontQuantExactSIMD 4.269 ms (2.75x ExactSIMD); R>=0.95: UpfrontQuantExactSIMD 4.269 ms (2.75x ExactSIMD); R>=0.98: UpfrontQuantExactSIMD 4.862 ms (2.42x ExactSIMD); R>=0.99: UpfrontQuantExactSIMD 4.862 ms (2.42x ExactSIMD).
- D=2048 N=100000 k=10: R>=0.90: UpfrontQuantExactSIMD 3.820 ms (2.49x ExactSIMD); R>=0.95: UpfrontQuantExactSIMD 3.820 ms (2.49x ExactSIMD); R>=0.98: UpfrontQuantExactSIMD 4.422 ms (2.15x ExactSIMD); R>=0.99: UpfrontQuantExactSIMD 4.422 ms (2.15x ExactSIMD).
- k=1 N=100000 D=384: R>=0.90: MaskSwitchedIVF 3.885 ms (1.14x ExactSIMD); R>=0.95: BudgetQuantHNSW 4.023 ms (1.10x ExactSIMD); R>=0.98: BudgetQuantHNSW 4.023 ms (1.10x ExactSIMD); R>=0.99: BudgetQuantHNSW 4.023 ms (1.10x ExactSIMD).
- k=10 N=100000 D=384: R>=0.90: UpfrontQuantExactSIMD 3.789 ms (1.15x ExactSIMD); R>=0.95: BudgetQuantHNSW 4.050 ms (1.07x ExactSIMD); R>=0.98: UpfrontQuantExactSIMD 4.294 ms (1.01x ExactSIMD); R>=0.99: UpfrontQuantExactSIMD 4.294 ms (1.01x ExactSIMD).
- k=50 N=100000 D=384: R>=0.90: UpfrontQuantExactSIMD 4.476 ms (1.03x ExactSIMD); R>=0.95: UpfrontQuantExactSIMD 4.476 ms (1.03x ExactSIMD); R>=0.98: BudgetQuantHNSW 4.624 ms (1.00x ExactSIMD); R>=0.99: ExactSIMD 4.628 ms (1.00x ExactSIMD).
- k=100 N=100000 D=384: R>=0.90: ExactSIMD 4.444 ms (1.00x ExactSIMD); R>=0.95: ExactSIMD 4.444 ms (1.00x ExactSIMD); R>=0.98: ExactSIMD 4.444 ms (1.00x ExactSIMD); R>=0.99: ExactSIMD 4.444 ms (1.00x ExactSIMD).
- MaskSwitchedIVF disk vs raw FP32: 1.157× at N=100000 D=384.
- Optional N=200000 D=768 k=10 Q=12: R>=0.90: UpfrontQuantExactSIMD 5.627 ms (1.82x ExactSIMD); R>=0.95: UpfrontQuantExactSIMD 5.627 ms (1.82x ExactSIMD); R>=0.98: UpfrontQuantExactSIMD 5.904 ms (1.73x ExactSIMD); R>=0.99: BudgetQuantHNSW 6.049 ms (1.69x ExactSIMD). HNSW build 314.14s; IVF build 11.79s; MaskSwitchedIVF disk 1.141x FP32.
