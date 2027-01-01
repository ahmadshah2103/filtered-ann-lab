# filtered-ann-lab

Reproducible **general predicate-filtered ANN** benchmark lab. Every graph method shares the **same HNSW graph and L2 kernel**, so Recall@10, latency, distance evaluations, RAM, and on-disk bytes are comparable.

v7 adds the missing killer baseline **`UpfrontQuantExactSIMD`**: runtime Roaring predicate evaluation, match-id materialization, packed 1-bit Hamming/popcount scan over every matching id `A`, and exact FP32 rerank of the top-`4k`. **Zero HNSW. Zero graph traversal.** It also adds **`QuantGraphBudgetHNSW`**, which walks the shared HNSW graph with the same 1-bit sidecar.

v6 remains the Occam graph hybrid **`BudgetQuantHNSW`**: HNSW (`M=16`, `efConstruction=200`, `efSearch=100`) + Roaring predicate index + upfront SIMD floor + hard work budget `dist_evals <= alpha * |A|` + 1-bit packed scan of `A \ visited` + top-`4k` FP32 rerank.

## Headline figures

![Recall@10 vs latency](docs/figures/pareto_recall_latency.png)

![Scaling 50K to 200K](docs/figures/scaling_50k_to_200k.png)

![Trigger ablation](docs/figures/trigger_ablation.png)

![Storage and RAM breakdown](docs/figures/storage_ram_breakdown.png)

Figures are regenerated from immutable `benchmarks/runs/` JSON by `scripts/generate_figures.py`. SVG copies live next to the PNGs under [`docs/figures/`](docs/figures/). The v7 archive is numeric; the plotted figures remain the v6 suite until regenerated.

## Architecture

| Method | Role |
|---|---|
| `ExactSIMD` | Pre-filter vectorized FP32 scan over the predicate match set. Ground truth and exact-scan latency baseline. |
| `UpfrontQuantExactSIMD` | v7 killer baseline: 1-bit packed scan of `A` + top-`4k` FP32 rerank. No HNSW. |
| `RACORN1` | ACORN-1 plus Adaptive Search Fallback (arXiv:2607.00768). |
| `BudgetQuantHNSW` | v6 Occam hybrid: Roaring floor, RACORN/Bitset walk, hard work budget, 1-bit QuantCutover, no SPRT, no Atlas. |
| `QuantGraphBudgetHNSW` | v7: same budget/cutover/rerank path as BudgetQuantHNSW, but HNSW traversal scores packed 1-bit Hamming. |

Earlier hybrids remain in the tree and in the v3–v6 archives.

Workloads (`src/filtered_ann_lab/workloads/`):

- `hard_intrinsic`: looser mixture calibrated so unfiltered HNSW lands near **0.96–0.985 Recall@10**.
- Public embeddings: deterministic 50K subset of ann-benchmarks GloVe-100 (see v7 metadata).
- Selectivity sweep `s ∈ {0.05%, 0.1%, 0.5%, 1%, 5%, 10%, 25%, 50%}`.
- Correlation regimes: uncorrelated, positively correlated, adversarial anti-correlated.
- Predicate types: equality, numeric range, compound AND/OR.

## Reproduce

```bash
python -m pip install -e ".[dev]"
ruff check src tests scripts
pytest
filtered-ann-v7 --output benchmarks/latest_report.md
python scripts/generate_figures.py
```

Each v7 CLI run writes an immutable archive under `benchmarks/runs/v7_<YYYYMMDD>/` containing `results.json`, `results.csv`, `metadata.json`, and `report.md`. The GloVe HDF5 is downloaded to `/tmp/ann-data/` (or `$FILTERED_ANN_DATA`) and is not committed. Unit tests never download external datasets.

v6 remains `filtered-ann-v6`. v5 remains `filtered-ann-v5`.

## Measured v7 results

Live v7 run: [`benchmarks/latest_report.md`](benchmarks/latest_report.md). Immutable archive: [`benchmarks/runs/v7_20270101/`](benchmarks/runs/v7_20270101/). Paper outline: [`docs/paper_draft_outline.md`](docs/paper_draft_outline.md). Wall **1821.64s**. Primary comparison uses top-`4k` FP32 rerank.

### `hard_intrinsic` scaling (`D=384`)

50K uses `Q=50`, `efConstruction=200`. 100K/200K use `Q=30`, `efConstruction=128`.

| N | Method | Recall@10 | min cell | p50 ms | p99 ms | CPU p50 ms |
|---:|---|---:|---:|---:|---:|---:|
| 50K | ExactSIMD | 1.000 | 1.000 | 4.197 | 5.433 | 4.195 |
| 50K | UpfrontQuantExactSIMD | 0.998 | 0.980 | 1.891 | 2.089 | 1.889 |
| 50K | BudgetQuantHNSW | 1.000 | 0.996 | 2.327 | 2.621 | 2.325 |
| 50K | QuantGraphBudgetHNSW | 0.998 | 0.980 | 2.174 | 2.505 | 2.172 |
| 50K | RACORN1 | 0.934 | 0.850 | 10.255 | 12.607 | 10.251 |
| 100K | ExactSIMD | 1.000 | 1.000 | 11.546 | 15.096 | 11.542 |
| 100K | UpfrontQuantExactSIMD | 0.998 | 0.980 | 3.959 | 4.435 | 3.956 |
| 100K | BudgetQuantHNSW | 0.999 | 0.990 | 4.759 | 5.418 | 4.757 |
| 100K | QuantGraphBudgetHNSW | 0.998 | 0.980 | 4.553 | 4.920 | 4.545 |
| 100K | RACORN1 | 0.889 | 0.663 | 25.426 | 31.907 | 25.416 |
| 200K | ExactSIMD | 1.000 | 1.000 | 26.673 | 39.014 | 26.665 |
| 200K | UpfrontQuantExactSIMD | 0.995 | 0.970 | 6.369 | 6.902 | 6.366 |
| 200K | BudgetQuantHNSW | 0.999 | 0.990 | 7.759 | 8.443 | 7.754 |
| 200K | QuantGraphBudgetHNSW | 0.995 | 0.967 | 7.134 | 7.680 | 7.130 |
| 200K | RACORN1 | 0.851 | 0.600 | 45.110 | 50.949 | 45.101 |

**Honest latency verdict.** Grid-mean p50 at every scale belongs to `UpfrontQuantExactSIMD`. Above the exact-scan floor, graph traversal beat that baseline in **2/18** cells at 50K (both BudgetQuantHNSW, both `<0.16 ms`) and in **0/27** and **0/36** cells at 100K and 200K. Floor-path “wins” at `s<=5%` are bookkeeping, not HNSW.

**Honest recall verdict.** BudgetQuantHNSW held Recall@10 `>= 0.98` in **72/72** cells at 50K, 100K, and 200K. Top-`4k` 1-bit rerank dropped below 0.98 in **3/72** cells at 200K for both UpfrontQuantExactSIMD (worst **0.970**) and QuantGraphBudgetHNSW (worst **0.967**).

### Public `glove-100-angular` (`50K × 100d`, `Q=50`)

Source: `https://ann-benchmarks.com/glove-100-angular.hdf5`  
SHA-256: `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`  
Unfiltered HNSW Recall@10 = **0.772**.

| Method | Recall@10 | min cell | p50 ms | p99 ms | CPU p50 ms |
|---|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 1.000 | 1.619 | 1.878 | 1.617 |
| UpfrontQuantExactSIMD | 0.994 | 0.930 | 1.226 | 1.359 | 1.224 |
| BudgetQuantHNSW | 0.998 | 0.986 | 1.444 | 1.614 | 1.442 |
| QuantGraphBudgetHNSW | 0.994 | 0.932 | 1.444 | 1.533 | 1.443 |
| RACORN1 | 0.911 | 0.772 | 7.115 | 8.321 | 7.111 |

UpfrontQuantExactSIMD is fastest on GloVe grid-mean p50 and fails the 0.98 floor in **10/72** cells. BudgetQuantHNSW holds **0/72** misses. QuantGraphBudgetHNSW matches UpfrontQuant recall (**10/72** misses, worst **0.932**) and does not beat it on p50.

### 1M `UpfrontQuantExactSIMD` probe (`N=1,000,000`, `D=384`, `Q=20`, no HNSW)

| Selectivity | Recall@10 @4k | p50 ms | p99 ms | CPU p50 ms | ExactSIMD p50 ms |
|---:|---:|---:|---:|---:|---:|
| 1% | 0.995 | 3.214 | 3.340 | 3.210 | 5.578 |
| 5% | 0.975 | 17.653 | 17.980 | 17.650 | 53.757 |
| 10% | 0.985 | 29.231 | 29.571 | 29.212 | 122.335 |
| 25% | 0.955 | 46.062 | 48.545 | 46.045 | 352.939 |

Top-`4k` is not enough at 1M 5% or 25%. The diagnostic sweep reached Recall@10 **0.995** at 25% only with `16k` rerank (p50 **55.604 ms**). No 1M HNSW was built, so a 1M graph-vs-scan crossover is unmeasured. Through 200K, the packed scan has not been overtaken on cells that actually walk the graph.

## Layout

```
src/filtered_ann_lab/
  index/          # shared HNSW kernel, baselines, RACORN-1, BudgetQuantHNSW, QuantGraph, UpfrontQuant
  workloads/      # clustered + hard_intrinsic vectors, public embedding loader, predicates
  bench/          # runner, v5/v6/v7 suites, metrics, Markdown report, immutable archives, CLI
docs/             # literature reviews, research log, paper outline, publication figures
scripts/          # generate_figures.py (loads benchmarks/runs only)
tests/            # pytest coverage, including v7 methods
benchmarks/       # latest_report.md and per-run archives
```

## License

MIT. See [LICENSE](LICENSE).
