# filtered-ann-lab

Reproducible **general predicate-filtered ANN** benchmark lab. v9 tests whether a true AVX2 `vpshufb` (`_mm256_shuffle_epi8`) 16-entry LUT kernel can turn v8's recall-perfect scalar SQ4 scan into the overall Pareto winner.

v9 methods, all inside `src/filtered_ann_lab/c_kernels/filtered_ann_c99.c`:

| Method | Role |
|---|---|
| `ExactSIMD` | C99 FP32 L2 scan over matching ids `A` + top-`k`. Ground truth. Same `-O3 -march=native` flags as FastScan. |
| `UpfrontQuantExactSIMD` | Packed 1-bit Hamming scan of `A` + top-`4k` FP32 rerank. Zero graph. |
| `UpfrontSQ4ExactSIMD` | v8 scalar nibble SQ4 scan + top-`4k` FP32 rerank. Speedup sanity column. |
| `UpfrontSQ4FastScan` | Asymmetric SQ4, uint8 16-entry LUT, 32-vector transposed blocks, AVX2 `vpshufb` accumulation, top-`4k` FP32 rerank. Zero graph. |
| `BudgetQuantHNSW` | C99 HNSW walk, hard `dist_evals <= budget`, residual 1-bit scan of `A \ visited`, top-`4k` rerank. |

Runtime Roaring predicate evaluation and match-id materialization are charged identically **before** the C search call.

v8 remains `filtered-ann-v8`. The C99 library still compiles with a scalar FastScan fallback when `__AVX2__` is absent. `get_isa_flags()` / `fa_fastscan_uses_avx2()` record whether the loaded `.so` actually used the AVX2 path.

## Headline figures

![Recall@10 vs latency](docs/figures/pareto_recall_latency.png)

![Scaling 50K to 200K](docs/figures/scaling_50k_to_200k.png)

![Trigger ablation](docs/figures/trigger_ablation.png)

![Storage and RAM breakdown](docs/figures/storage_ram_breakdown.png)

Figures are regenerated from immutable `benchmarks/runs/` JSON by `scripts/generate_figures.py`. The plotted figures remain the v6 suite until regenerated. The v9 archive is numeric.

## Architecture

Workloads (`src/filtered_ann_lab/workloads/`):

- `hard_intrinsic`: looser mixture calibrated so unfiltered HNSW is stressed rather than saturated.
- Public embeddings: deterministic 50K subset of ann-benchmarks GloVe-100.
- Selectivity sweep `s ∈ {0.05%, 0.1%, 0.5%, 1%, 5%, 10%, 25%, 50%}`.
- Correlation regimes: uncorrelated, positively correlated, adversarial anti-correlated.
- Predicate types: equality, numeric range, compound AND/OR.

The C99 library is compiled on demand, and in CI, with `gcc -O3 -march=native -shared -fPIC` (portable `-O3 -shared -fPIC` fallback). FastScan packs 4-bit codes into 32-vector transposed blocks. Full aligned match runs use those blocks directly; arbitrary Roaring subsets gather 32 matching rows and transpose them before `_mm256_shuffle_epi8`. It depends only on libc/libm and compiles in under 2 seconds.

## Reproduce

```bash
python -m pip install -e ".[dev]"
ruff check src tests scripts
pytest
filtered-ann-v9 --output benchmarks/latest_report.md
python scripts/generate_figures.py
```

Each v9 CLI run writes an immutable archive under `benchmarks/runs/v9_<YYYYMMDD>/` containing `results.json`, `results.csv`, `metadata.json`, and `report.md`. The GloVe HDF5 is downloaded to `/tmp/ann-data/` (or `$FILTERED_ANN_DATA`) and is not committed. Unit tests never download external datasets.

v8 remains `filtered-ann-v8`. v7 remains `filtered-ann-v7`.

## Measured v9 results

Live v9 run: [`benchmarks/latest_report.md`](benchmarks/latest_report.md). Immutable archive: [`benchmarks/runs/v9_20270101/`](benchmarks/runs/v9_20270101/). Paper outline: [`docs/paper_draft_outline.md`](docs/paper_draft_outline.md). Wall **1426.35s**. Primary comparison uses top-`4k` FP32 rerank. All search kernels are C99.

Hardware: Intel Xeon Processor, host flags AVX2 / AVX-512 / FMA / POPCNT. C99 flags `-O3 -march=native -shared -fPIC -std=c99`. Runtime ISA flags `31` = AVX2, AVX512, FMA, POPCNT, FASTSCAN_AVX2. The loaded `.so` used the AVX2 `vpshufb` path.

### `hard_intrinsic` scaling (`D=384`)

50K uses `Q=50`, `efConstruction=200`. 100K/200K use `Q=30`, `efConstruction=128`. C99 HNSW build wall/CPU: 50K **58.04 / 58.03s**, 100K **111.81 / 111.76s**, 200K **170.36 / 170.34s**. SQ4/FastScan sidecar build wall: **0.15 / 0.31 / 0.63s**. Unfiltered Recall@10: **0.992 / 0.990 / 0.963**.

| N | Method | Recall@10 | min cell | p50 ms | p99 ms | CPU p50 ms |
|---:|---|---:|---:|---:|---:|---:|
| 50K | ExactSIMD | 1.000 | 1.000 | 1.434 | 1.811 | 1.432 |
| 50K | UpfrontQuantExactSIMD | 0.998 | 0.982 | 1.472 | 1.789 | 1.469 |
| 50K | UpfrontSQ4ExactSIMD | 1.000 | 1.000 | 3.126 | 3.838 | 3.124 |
| 50K | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.173 | 2.598 | 2.171 |
| 50K | BudgetQuantHNSW | 1.000 | 0.996 | 1.659 | 2.023 | 1.657 |
| 100K | ExactSIMD | 1.000 | 1.000 | 4.153 | 5.006 | 4.150 |
| 100K | UpfrontQuantExactSIMD | 0.998 | 0.980 | 3.437 | 4.139 | 3.434 |
| 100K | UpfrontSQ4ExactSIMD | 1.000 | 1.000 | 6.845 | 8.246 | 6.841 |
| 100K | UpfrontSQ4FastScan | 1.000 | 1.000 | 4.789 | 5.482 | 4.786 |
| 100K | BudgetQuantHNSW | 0.999 | 0.990 | 3.803 | 4.330 | 3.800 |
| 200K | ExactSIMD | 1.000 | 1.000 | 7.532 | 8.725 | 7.523 |
| 200K | UpfrontQuantExactSIMD | 0.995 | 0.967 | 5.336 | 5.851 | 5.333 |
| 200K | UpfrontSQ4ExactSIMD | 1.000 | 1.000 | 11.527 | 12.866 | 11.523 |
| 200K | UpfrontSQ4FastScan | 1.000 | 1.000 | 7.842 | 8.297 | 7.839 |
| 200K | BudgetQuantHNSW | 0.999 | 0.990 | 5.902 | 6.422 | 5.899 |

**Honest latency verdict.** AVX2 FastScan is consistently faster than scalar SQ4 (50K **2.173 vs 3.126 ms**, 200K **7.842 vs 11.527 ms**) and holds Recall@10 **1.000** in every cell. It does **not** take the grid-mean p50 crown: ExactSIMD wins 50K (**1.434 ms**), and `UpfrontQuantExactSIMD` wins 100K / 200K (**3.437 / 5.336 ms**). FastScan beats scalar SQ4 p50 in **208/224** suite cells.

**Honest recall verdict.** `UpfrontSQ4FastScan` matches scalar SQ4: min-cell Recall@10 **1.000** at 50K, 100K, 200K, GloVe, and all eight 1M cells. `UpfrontQuantExactSIMD` still misses **3/72** cells at 200K (worst **0.967**). At 200K, the fastest method whose min cell is still `>= 0.98` is `BudgetQuantHNSW`.

**Honest Pareto verdict.** FastScan does **not** take the overall crown of `1.000` recall + fastest latency + zero graph + `~1.15×` disk. It keeps the recall, build-time, and disk parts of that claim, and it repairs most of v8's scalar SQ4 latency tax, but ExactSIMD / 1-bit / BudgetQuant remain faster on the grid means.

50K RAM: graph **34,000,000**, FP32 **76,800,000**, 1-bit sidecar **2,400,000**, SQ4 sidecar **9,603,072**, FastScan sidecar **9,606,144**. On-disk raw/compressed at 50K: UpfrontSQ4FastScan **88,375,384 / 79,725,971** (**1.151×** raw FP32, **0.798×** raw plain HNSW).

### Public `glove-100-angular` (`50K × 100d`, `Q=50`)

Source: `https://ann-benchmarks.com/glove-100-angular.hdf5`  
SHA-256: `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`  
Unfiltered C99 HNSW Recall@10 = **0.918**. Build wall/CPU **17.89 / 17.89s**. Sidecar **0.03s**.

| Method | Recall@10 | min cell | `<0.98` cells | p50 ms | p99 ms | CPU p50 ms |
|---|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 1.000 | 0/72 | 1.070 | 1.234 | 1.068 |
| UpfrontQuantExactSIMD | 0.994 | 0.930 | 8/72 | 1.226 | 1.313 | 1.224 |
| UpfrontSQ4ExactSIMD | 1.000 | 1.000 | 0/72 | 1.592 | 1.706 | 1.590 |
| UpfrontSQ4FastScan | 1.000 | 1.000 | 0/72 | 1.370 | 1.472 | 1.369 |
| BudgetQuantHNSW | 0.999 | 0.990 | 0/72 | 1.298 | 1.410 | 1.296 |

FastScan keeps GloVe min-cell Recall@10 **1.000** and cuts scalar SQ4 p50 from **1.592** to **1.370 ms**. Compiled `ExactSIMD` remains the GloVe grid-mean latency champion (**1.070 ms**).

GloVe RAM: graph **34,000,000**, FP32 **20,000,000**, 1-bit **800,000**, SQ4 **2,500,800**, FastScan **2,501,600**. On-disk raw: UpfrontSQ4FastScan **24,466,460** (**1.223×** FP32).

### REAL `N = 1,000,000` compiled crossover (`D=128`, `M=16`)

A real 1M HNSW was built in C99. Logged params: `N=1,000,000`, `D=128`, `M=16`, `efConstruction=128`, `efSearch=100`, `Q=30`, equality predicates, uncorrelated **and** adversarial, selectivities **1% / 5% / 10% / 25%**. Build wall/CPU **536.12 / 536.06s**. Sidecar **1.68s**. Unfiltered Recall@10 **0.643**. RAM: graph **680,000,000**, FP32 **512,000,000**, 1-bit **16,000,000**, SQ4/FastScan **64,001,024**, predicate index **38,233,856**.

| Regime | s | ExactSIMD p50 / R | Upfront 1-bit p50 / R | Scalar SQ4 p50 / R | FastScan p50 / R | Budget 1-bit p50 / R |
|---|---:|---|---|---|---|---|
| uncorrelated | 1% | 1.687 / 1.000 | 1.971 / 0.987 | 3.472 / 1.000 | 2.108 / 1.000 | 2.410 / 0.987 |
| uncorrelated | 5% | 15.539 / 1.000 | 14.483 / 0.923 | 20.417 / 1.000 | 16.030 / 1.000 | 16.332 / 0.963 |
| uncorrelated | 10% | 27.190 / 1.000 | 24.066 / 0.870 | 34.022 / 1.000 | 27.692 / 1.000 | 27.923 / 0.963 |
| uncorrelated | 25% | 51.402 / 1.000 | 39.978 / 0.770 | 60.034 / 1.000 | 47.960 / 1.000 | 42.107 / 0.907 |
| adversarial | 1% | 5.076 / 1.000 | 5.436 / 0.997 | 6.476 / 1.000 | 5.720 / 1.000 | 6.113 / 1.000 |
| adversarial | 5% | 27.550 / 1.000 | 28.359 / 0.910 | 33.759 / 1.000 | 29.650 / 1.000 | 31.021 / 0.957 |
| adversarial | 10% | 43.056 / 1.000 | 41.785 / 0.853 | 52.620 / 1.000 | 44.243 / 1.000 | 45.376 / 0.933 |
| adversarial | 25% | 61.502 / 1.000 | 51.829 / 0.793 | 71.949 / 1.000 | 60.905 / 1.000 | 55.158 / 0.933 |

CPU p50 tracks wall p50 within **0.02 ms** on these cells. FastScan holds **1.000** in all 8 cells and beats scalar SQ4 in **8/8**. It beats ExactSIMD p50 in **2/8** cells (uncorrelated 25% **47.960 vs 51.402 ms**, adversarial 25% **60.905 vs 61.502 ms**). It never beats 1-bit p50 at 1M. Grid-mean 1M p50: ExactSIMD **29.125**, FastScan **29.289**, BudgetQuant **28.305**, 1-bit **25.988**, scalar SQ4 **35.344**. 1-bit still collapses to **0.770** at uncorrelated 25%.

**True compiled 1M verdict.** FastScan makes SQ4 latency competitive with FP32 ExactSIMD at 1M, including two high-selectivity wins, while keeping the recall that 1-bit and BudgetQuant give up. It is still not the overall Pareto winner: 1-bit is faster when recall holes are ignored, and ExactSIMD remains slightly faster on the 1M grid mean.

## Layout

```
src/filtered_ann_lab/
  c_kernels/      # self-contained C99 library and ctypes loader
  index/          # shared HNSW kernel, baselines, C99 method wrappers
  workloads/      # clustered + hard_intrinsic vectors, public embedding loader, predicates
  bench/          # runner, v5–v9 suites, metrics, Markdown report, immutable archives, CLI
docs/             # literature reviews, research log, paper outline, publication figures
scripts/          # generate_figures.py (loads benchmarks/runs only)
tests/            # pytest coverage, including v9 FastScan methods
benchmarks/       # latest_report.md and per-run archives
```

## License

MIT. See [LICENSE](LICENSE).
