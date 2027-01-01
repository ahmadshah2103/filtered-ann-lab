# filtered-ann-lab

Reproducible **general predicate-filtered ANN** benchmark lab. v8 puts every compared method on one compiled C99 footing (`gcc -O3`, `ctypes`) so the graph-vs-scan crossover is not a Python-vs-C artifact.

v8 methods, all inside `src/filtered_ann_lab/c_kernels/filtered_ann_c99.c`:

| Method | Role |
|---|---|
| `ExactSIMD` | C99 FP32 L2 scan over matching ids `A` + top-`k`. Ground truth. |
| `UpfrontQuantExactSIMD` | Packed 1-bit Hamming scan of `A` + top-`4k` FP32 rerank. Zero graph. |
| `UpfrontSQ4ExactSIMD` | Asymmetric 4-bit SQ (per-dimension min/scale, query LUT, nibble scan) + top-`4k` FP32 rerank. Zero graph. |
| `BudgetQuantHNSW` | C99 HNSW walk, hard `dist_evals <= budget`, residual 1-bit scan of `A \ visited`, top-`4k` rerank. |
| `BudgetSQ4HNSW` | Same budget walk with residual 4-bit SQ4 scan. |
| `BitsetHNSW` | Plain compiled filtered HNSW baseline, no residual fill. |

Runtime Roaring predicate evaluation and match-id materialization are charged identically **before** the C search call, as in v3–v7.

v7 remains the previous Numba/NumPy suite. Its 1M probe did not build an HNSW graph.

## Headline figures

![Recall@10 vs latency](docs/figures/pareto_recall_latency.png)

![Scaling 50K to 200K](docs/figures/scaling_50k_to_200k.png)

![Trigger ablation](docs/figures/trigger_ablation.png)

![Storage and RAM breakdown](docs/figures/storage_ram_breakdown.png)

Figures are regenerated from immutable `benchmarks/runs/` JSON by `scripts/generate_figures.py`. The plotted figures remain the v6 suite until regenerated. The v8 archive is numeric.

## Architecture

Workloads (`src/filtered_ann_lab/workloads/`):

- `hard_intrinsic`: looser mixture calibrated so unfiltered HNSW is stressed rather than saturated.
- Public embeddings: deterministic 50K subset of ann-benchmarks GloVe-100.
- Selectivity sweep `s ∈ {0.05%, 0.1%, 0.5%, 1%, 5%, 10%, 25%, 50%}`.
- Correlation regimes: uncorrelated, positively correlated, adversarial anti-correlated.
- Predicate types: equality, numeric range, compound AND/OR.

The C99 library is compiled on demand, and in CI, with `gcc -O3 -march=native -shared -fPIC` (portable `-O3 -shared -fPIC` fallback). It depends only on libc/libm and compiles in under 2 seconds.

## Reproduce

```bash
python -m pip install -e ".[dev]"
ruff check src tests scripts
pytest
filtered-ann-v8 --output benchmarks/latest_report.md
python scripts/generate_figures.py
```

Each v8 CLI run writes an immutable archive under `benchmarks/runs/v8_<YYYYMMDD>/` containing `results.json`, `results.csv`, `metadata.json`, and `report.md`. The GloVe HDF5 is downloaded to `/tmp/ann-data/` (or `$FILTERED_ANN_DATA`) and is not committed. Unit tests never download external datasets.

v7 remains `filtered-ann-v7`. v6 remains `filtered-ann-v6`.

## Measured v8 results

Live v8 run: [`benchmarks/latest_report.md`](benchmarks/latest_report.md). Immutable archive: [`benchmarks/runs/v8_20270101/`](benchmarks/runs/v8_20270101/). Paper outline: [`docs/paper_draft_outline.md`](docs/paper_draft_outline.md). Wall **1547.02s**. Primary comparison uses top-`4k` FP32 rerank. All search kernels are C99.

### `hard_intrinsic` scaling (`D=384`)

50K uses `Q=50`, `efConstruction=200`. 100K/200K use `Q=30`, `efConstruction=128`. C99 HNSW build wall/CPU: 50K **53.22 / 53.22s**, 100K **86.98 / 86.96s**, 200K **173.42 / 173.39s**. Unfiltered Recall@10: **0.992 / 0.990 / 0.963**.

| N | Method | Recall@10 | min cell | p50 ms | p99 ms | CPU p50 ms |
|---:|---|---:|---:|---:|---:|---:|
| 50K | ExactSIMD | 1.000 | 1.000 | 1.408 | 1.767 | 1.406 |
| 50K | UpfrontQuantExactSIMD | 0.998 | 0.982 | 1.400 | 1.566 | 1.398 |
| 50K | UpfrontSQ4ExactSIMD | 1.000 | 1.000 | 2.884 | 3.334 | 2.881 |
| 50K | BudgetQuantHNSW | 1.000 | 0.996 | 1.513 | 1.701 | 1.511 |
| 50K | BudgetSQ4HNSW | 1.000 | 1.000 | 2.864 | 3.393 | 2.862 |
| 50K | BitsetHNSW | 0.990 | 0.968 | 5.773 | 6.746 | 5.770 |
| 100K | ExactSIMD | 1.000 | 1.000 | 3.438 | 4.050 | 3.435 |
| 100K | UpfrontQuantExactSIMD | 0.998 | 0.980 | 3.094 | 3.403 | 3.091 |
| 100K | UpfrontSQ4ExactSIMD | 1.000 | 1.000 | 6.179 | 6.946 | 6.175 |
| 100K | BudgetQuantHNSW | 0.999 | 0.990 | 3.371 | 3.876 | 3.368 |
| 100K | BudgetSQ4HNSW | 1.000 | 1.000 | 6.301 | 7.143 | 6.298 |
| 100K | BitsetHNSW | 0.975 | 0.893 | 12.361 | 14.982 | 12.357 |
| 200K | ExactSIMD | 1.000 | 1.000 | 7.329 | 8.212 | 7.326 |
| 200K | UpfrontQuantExactSIMD | 0.995 | 0.967 | 5.355 | 5.880 | 5.352 |
| 200K | UpfrontSQ4ExactSIMD | 1.000 | 1.000 | 11.499 | 12.276 | 11.496 |
| 200K | BudgetQuantHNSW | 0.999 | 0.990 | 5.781 | 6.258 | 5.776 |
| 200K | BudgetSQ4HNSW | 1.000 | 1.000 | 11.760 | 13.165 | 11.755 |
| 200K | BitsetHNSW | 0.958 | 0.857 | 23.208 | 26.954 | 23.203 |

**Honest latency verdict.** Grid-mean p50 at 50K / 100K / 200K belongs to `UpfrontQuantExactSIMD` (**1.400 / 3.094 / 5.355 ms**). Compiled `BudgetQuantHNSW` is close (**1.513 / 3.371 / 5.781 ms**) and does **not** take the grid-mean lead.

**Honest recall verdict.** `UpfrontSQ4ExactSIMD` and `BudgetSQ4HNSW` hold Recall@10 **1.000** in every 50K–200K cell. `UpfrontQuantExactSIMD` stays `>= 0.98` at 50K and 100K, then misses **3/72** cells at 200K (worst **0.967**). `BudgetQuantHNSW` holds **0/72** misses at every scale (min **0.990**). At 200K, the fastest method whose min cell is still `>= 0.98` is `BudgetQuantHNSW`.

**Honest crossover verdict.** Above the exact-scan floor, compiled `BudgetQuantHNSW` beat compiled `UpfrontQuantExactSIMD` p50 in **3/89** cells across 50K–200K plus 1M. Two of those wins are 50K compound/adversarial 25% (**3.516 vs 3.539 ms**) and 200K compound/positive 25% (**27.971 vs 28.174 ms**). That is not a scale crossover.

50K RAM: graph **34,000,000**, FP32 **76,800,000**, 1-bit sidecar **2,400,000**, SQ4 sidecar **9,603,072**. `BudgetQuantHNSW` RAM **115,207,136** (**1.130×** graph). On-disk raw/compressed at 50K: UpfrontQuant **81,168,758 / 74,846,144**; UpfrontSQ4 **88,372,312 / 79,723,881**; BudgetQuant **115,170,508 / 79,277,398** (**1.039×** plain HNSW, **1.500×** FP32); BudgetSQ4 **122,374,062 / 84,155,135**.

### Public `glove-100-angular` (`50K × 100d`, `Q=50`)

Source: `https://ann-benchmarks.com/glove-100-angular.hdf5`  
SHA-256: `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`  
Unfiltered C99 HNSW Recall@10 = **0.918**. Build wall/CPU **18.32 / 18.32s**.

| Method | Recall@10 | min cell | `<0.98` cells | p50 ms | p99 ms | CPU p50 ms |
|---|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 1.000 | 0/72 | 1.080 | 1.330 | 1.079 |
| UpfrontQuantExactSIMD | 0.994 | 0.930 | 8/72 | 1.232 | 1.490 | 1.230 |
| UpfrontSQ4ExactSIMD | 1.000 | 1.000 | 0/72 | 1.608 | 1.856 | 1.606 |
| BudgetQuantHNSW | 0.999 | 0.990 | 0/72 | 1.309 | 1.470 | 1.307 |
| BudgetSQ4HNSW | 1.000 | 1.000 | 0/72 | 1.630 | 1.883 | 1.628 |
| BitsetHNSW | 0.990 | 0.918 | 13/72 | 4.068 | 5.230 | 4.065 |

**4-bit SQ4 does fix the GloVe 0.930 hole.** `UpfrontSQ4ExactSIMD` holds min-cell Recall@10 **1.000** and **0/72** misses, at p50 **1.608 ms** versus 1-bit **1.232 ms**. On this 100d set, compiled `ExactSIMD` is the grid-mean latency champion (**1.080 ms**) because `|A|` is often small enough that an FP32 scan is cheap.

GloVe RAM: graph **34,000,000**, FP32 **20,000,000**, 1-bit **800,000**, SQ4 **2,500,800**. On-disk raw: UpfrontQuant **22,764,378**; UpfrontSQ4 **24,465,660**; BudgetQuant **56,766,128** (**1.051×** plain HNSW, **2.838×** FP32).

### REAL `N = 1,000,000` compiled crossover (`D=128`, `M=16`)

A real 1M HNSW was built in C99. `D=384` was not used at 1M: the 200K×384d C99 build already took **173s**, and 1M×128d keeps RAM and build time inside this VM. Logged params: `N=1,000,000`, `D=128`, `M=16`, `efConstruction=128`, `efSearch=100`, `Q=30`, equality predicates, uncorrelated **and** adversarial, selectivities **1% / 5% / 10% / 25%**. Build wall/CPU **553.98 / 553.89s**. Unfiltered Recall@10 **0.643**. RAM: graph **680,000,000**, FP32 **512,000,000**, 1-bit **16,000,000**, SQ4 **64,001,024**, predicate index **38,233,856**.

| Regime | s | ExactSIMD p50 / R | Upfront 1-bit p50 / R | Upfront SQ4 p50 / R | Budget 1-bit p50 / R | Budget SQ4 p50 / R |
|---|---:|---|---|---|---|---|
| uncorrelated | 1% | 1.728 / 1.000 | 1.998 / 0.987 | 3.798 / 1.000 | 2.331 / 0.987 | 4.099 / 1.000 |
| uncorrelated | 5% | 17.062 / 1.000 | 18.963 / 0.923 | 23.594 / 1.000 | 17.433 / 0.960 | 24.623 / 1.000 |
| uncorrelated | 10% | 28.573 / 1.000 | 25.169 / 0.870 | 36.449 / 1.000 | 27.338 / 0.940 | 38.659 / 1.000 |
| uncorrelated | 25% | 50.270 / 1.000 | 39.398 / 0.770 | 60.258 / 1.000 | 43.192 / 0.907 | 65.718 / 1.000 |
| adversarial | 1% | 5.141 / 1.000 | 5.559 / 0.997 | 6.535 / 1.000 | 5.799 / 1.000 | 6.849 / 1.000 |
| adversarial | 5% | 27.688 / 1.000 | 27.803 / 0.910 | 33.410 / 1.000 | 30.005 / 0.940 | 37.131 / 1.000 |
| adversarial | 10% | 43.896 / 1.000 | 42.745 / 0.853 | 53.406 / 1.000 | 45.948 / 0.907 | 56.796 / 1.000 |
| adversarial | 25% | 66.867 / 1.000 | 55.303 / 0.793 | 75.137 / 1.000 | 58.265 / 0.933 | 78.235 / 1.000 |

CPU p50 tracks wall p50 within **0.02 ms** on these cells. 1-bit top-`4k` recall collapses at 1M: UpfrontQuantExactSIMD falls to **0.770** at uncorrelated 25%. SQ4 holds **1.000** in all 8 cells and therefore **does** fix the v7 1M 0.955 hole, at a latency cost. `BudgetQuantHNSW` residual 1-bit fill also misses 0.98 in **6/8** cells (worst **0.907**). `BudgetSQ4HNSW` holds **1.000** and is slower than `UpfrontSQ4ExactSIMD` in **8/8** cells.

**True compiled 1M verdict.** Compiled `BudgetQuantHNSW` beat compiled `UpfrontQuantExactSIMD` p50 in **1/8** cells (uncorrelated 5%: **17.433 vs 18.963 ms**) and beat compiled `UpfrontSQ4ExactSIMD` in **8/8** cells only because the SQ4 scan is slower, not because the graph is the recall/latency Pareto winner. No compiled graph method is Pareto-optimal at 1M once recall `>= 0.98` is required: `ExactSIMD` wins the low-selectivity cells, `UpfrontSQ4ExactSIMD` is the fastest method that holds recall at 5%–25%, and 1-bit methods buy latency by giving up recall.

## Layout

```
src/filtered_ann_lab/
  c_kernels/      # self-contained C99 library and ctypes loader
  index/          # shared HNSW kernel, baselines, C99 method wrappers
  workloads/      # clustered + hard_intrinsic vectors, public embedding loader, predicates
  bench/          # runner, v5–v8 suites, metrics, Markdown report, immutable archives, CLI
docs/             # literature reviews, research log, paper outline, publication figures
scripts/          # generate_figures.py (loads benchmarks/runs only)
tests/            # pytest coverage, including v8 C99 methods
benchmarks/       # latest_report.md and per-run archives
```

## License

MIT. See [LICENSE](LICENSE).
