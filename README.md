# filtered-ann-lab

Reproducible **general predicate-filtered ANN** benchmark lab. Every graph method shares the **same HNSW graph and L2 kernel**, so Recall@10, latency, distance evaluations, and RAM are comparable.

The constructive hybrid is **CostBoundedAdaptiveHNSW**: a runtime predicate index, a cardinality-aware exact SIMD floor, a zero-tax high-selectivity path, RACORN-1 stride-sampled transient bridges, an online Wald-SPRT desert detector, and a hard `dist_evals <= alpha * |A|` work-budget cutover.

## Architecture

| Method | Role |
|---|---|
| `ExactSIMD` | Pre-filter vectorized scan over the predicate match set. Ground truth and exact-scan latency baseline. |
| `PostFilterHNSW` | Unfiltered HNSW over-fetch, then drop non-matching IDs. |
| `BitsetHNSW` | In-traversal bitmap check: non-matching nodes may be walked, only matching IDs enter results. |
| `ACORN1` | Predicate-subgraph walk on the same plain HNSW graph; 2-hop expansion when a 1-hop neighbor fails the filter. |
| `RACORN1` | ACORN-1 plus Adaptive Search Fallback (arXiv:2607.00768): stride-sampled failing neighbors enter the candidate queue as transient bridges. Zero build change over base HNSW. |
| `CostBoundedAdaptiveHNSW` | v2 hybrid: Roaring cardinality floor, zero-tax path at `s >= 0.20`, RACORN-1 traversal, Wald-SPRT, hard work-budget cutover. |
| `CostBoundedAdaptiveHNSW+EMA` | Same hybrid plus a bounded EMA pruned-edge recovery overlay (arXiv:2606.00734). |

CostBounded mechanisms:

1. **Predicate index + exact-cardinality SIMD floor.** Equality uses inverted Roaring postings; numeric ranges use sorted indexes; compound predicates compose with Roaring AND/OR. `|A|` is known before the graph is touched. If `|A|` is below the calibrated break-even, the query skips HNSW and returns exact SIMD top-k.
2. **Zero-tax high-selectivity path.** At `s >= 0.20` the search is a single Bitset traversal from the HNSW entry point. Multi-seed sampling and extra probe searches are skipped so wall-clock stays comparable to `BitsetHNSW`.
3. **RACORN-1 + Wald-SPRT + work budget.** Below `s = 0.20` the beam uses stride-sampled transient bridges. If Wald-SPRT accepts a local-selectivity collapse, or graph `dist_evals` reaches `alpha * |A|` (`alpha = 1.0` by default, the exact SIMD break-even), the query cuts over immediately to exact SIMD over `|A|`. SPRT and budget cutovers are counted separately.
4. **EMA overlay (ablation).** Recovers a bounded set of edges dropped by HNSW's diversity heuristic. Built once from the plain graph; RAM stays under 1.3× plain HNSW.

Unvisited neighbor L2 evaluations are batched as a single slice for every graph searcher.

Workloads (`src/filtered_ann_lab/workloads/`):

- Clustered unit-normalized vectors (default **50,000 × 384d**, CLI up to 1M; **100,000 × 384d** is configurable). Per-dimension cluster noise is scaled by `sqrt(128 / D)` so the L2 cluster radius stays comparable across dimensions.
- Selectivity sweep `s ∈ {0.05%, 0.1%, 0.5%, 1%, 5%, 10%, 25%, 50%}`.
- Correlation regimes: uncorrelated, positively correlated, adversarial anti-correlated.
- Predicate types:
  - **Equality** on a high-cardinality categorical attribute (1K–10K categories).
  - **Numeric range** (`price` / `timestamp` BETWEEN), narrow and wide.
  - **Compound** `(category IN S AND price BETWEEN a AND b) OR timestamp BETWEEN c AND d`.

Base HNSW defaults: `M=16`, `efConstruction=200`, `efSearch=100`.

## Reproduce

```bash
python -m pip install -e ".[dev]"
ruff check src tests
pytest
filtered-ann-bench --n-vectors 50000 --dim 384 --queries 10 --output benchmarks/latest_report.md
# optional larger grid:
filtered-ann-bench --n-vectors 100000 --dim 384 --queries 10 --output benchmarks/latest_report.md
```

## Measured results

Live run: **N=50,000**, **D=384**, **Q=10**, HNSW `M=16`, `efConstruction=200`, `efSearch=100`. Unfiltered Recall@10 = **1.000**. Wall time **194s**. Full tables: [`benchmarks/latest_report.md`](benchmarks/latest_report.md).

### Pareto summary (grid mean)

| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM ratio |
|---|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 3.636 | 4.317 | 5946.6 | — | 1.000 |
| PostFilterHNSW | 0.414 | 0.668 | 0.763 | 1740.4 | — | 1.000 |
| BitsetHNSW | 0.964 | 8.331 | 9.987 | 27239.4 | — | 1.000 |
| ACORN1 | 0.568 | 0.670 | 0.792 | 1614.0 | — | 1.000 |
| RACORN1 | 0.958 | 8.108 | 8.852 | 27200.8 | — | 1.000 |
| CostBoundedAdaptiveHNSW | 1.000 | 2.101 | 3.494 | 2931.9 | 1.81% / 7.92% | 1.059 |
| CostBoundedAdaptiveHNSW+EMA | 1.000 | 2.133 | 3.646 | 2978.2 | 1.81% / 7.92% | 1.089 |

CostBoundedAdaptiveHNSW reaches Recall@10 = 1.000 in every 0.05%–50% cell, but it does **not** jointly stay at or below ExactSIMD and BitsetHNSW p50 latency: 56/72 cells are slower than ExactSIMD p50 and 22/72 cells are slower than BitsetHNSW p50. Predicate evaluation plus exact-floor / cutover scans explain most of the ExactSIMD gap. The EMA overlay stays inside the 1.3× RAM budget (1.089×) and is recall-neutral on this grid.

## Layout

```
src/filtered_ann_lab/
  index/          # shared HNSW kernel, baselines, RACORN-1, CostBoundedAdaptiveHNSW, Wald-SPRT
  workloads/      # clustered vectors, predicate index, equality/range/compound workloads
  bench/          # runner, metrics, Markdown report, CLI
tests/            # pytest coverage for predicates, kernels, SPRT, budget, RACORN, EMA
benchmarks/       # latest_report.md from the live suite
```

## License

MIT. See [LICENSE](LICENSE).
