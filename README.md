# filtered-ann-lab

Reproducible **general predicate-filtered ANN** benchmark lab. Every graph method shares the **same HNSW graph and L2 kernel**, so Recall@10, latency, distance evaluations, and RAM are comparable.

The constructive hybrid is **CostBoundedAdaptiveHNSW**. v3 adds fair end-to-end predicate timing, a harder `hard_intrinsic` dataset, stratified Roaring teleportation, a hardware-calibrated residual-budget cutover with `A \ visited` deduplication, and an ultra-compact quantized exact-cutover sidecar.

## Architecture

| Method | Role |
|---|---|
| `ExactSIMD` | Pre-filter vectorized scan over the predicate match set. Ground truth and exact-scan latency baseline. |
| `PostFilterHNSW` | Unfiltered HNSW over-fetch, then drop non-matching IDs. |
| `BitsetHNSW` | In-traversal bitmap check: non-matching nodes may be walked, only matching IDs enter results. |
| `ACORN1` | Predicate-subgraph walk on the same plain HNSW graph; 2-hop expansion when a 1-hop neighbor fails the filter. |
| `RACORN1` | ACORN-1 plus Adaptive Search Fallback (arXiv:2607.00768): stride-sampled failing neighbors enter the candidate queue as transient bridges. |
| `CostBoundedAdaptiveHNSW` | v2 hybrid: Roaring cardinality floor, zero-tax path at `s >= 0.20`, RACORN-1 traversal, Wald-SPRT, hard work-budget cutover. |
| `CostBoundedAdaptiveHNSW+Teleport` | v3 Mechanisms 1+2: stratified multi-entry teleportation, hardware-calibrated `alpha_lat`, residual `A \ visited` SIMD cutover. |
| `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | Full v3: Mechanisms 1+2 plus a 1-bit quantized sidecar and FP32 rerank of the top `4k` candidates. |

v3 mechanisms:

1. **Fair timing.** Every method, including `ExactSIMD`, evaluates the runtime Roaring predicate, materializes match IDs, and fills the membership mask inside the timed call.
2. **Stratified teleportation (0 extra RAM).** When `s < 0.20` and `|A|` is above the exact floor, stride-sample `B ∈ [32, 64]` passing IDs from `A`, score them in one SIMD batch, and seed layer-0 `C`/`W` with the top-`m` closest passing nodes.
3. **Hardware-calibrated residual budget (0 extra RAM).** At init, measure `r_hw = t_graph_eval / t_simd_eval` and set `alpha_lat = beta / r_hw` (`beta = 0.25`, clamped). On Wald-SPRT collapse or budget exhaustion, scan only `A \ visited` and merge with already-scored hits in `W`.
4. **1-bit quantized sidecar (`<= 1.15×` graph RAM).** Packed sign bits (`N * D / 8 = 2.4 MB` at 50K×384) accelerate exact-floor and cutover scans; the top `4k` candidates are exact-reranked in FP32.

Workloads (`src/filtered_ann_lab/workloads/`):

- `clustered`: v2 unit-normalized Gaussian clusters (default **50,000 × 384d**).
- `hard_intrinsic`: looser mixture calibrated so unfiltered HNSW `M=16, efConstruction=200, efSearch=100` lands near **0.96–0.985 Recall@10**, not a trivial 1.000.
- Selectivity sweep `s ∈ {0.05%, 0.1%, 0.5%, 1%, 5%, 10%, 25%, 50%}`.
- Correlation regimes: uncorrelated, positively correlated, adversarial anti-correlated.
- Predicate types: equality, numeric range, compound AND/OR.

Base HNSW defaults: `M=16`, `efConstruction=200`, `efSearch=100`. Default query count is **Q=50**.

## Reproduce

```bash
python -m pip install -e ".[dev]"
ruff check src tests
pytest
filtered-ann-bench --n-vectors 50000 --dim 384 --queries 50 --output benchmarks/latest_report.md
```

Each CLI run also writes an immutable archive under `benchmarks/runs/v3_<YYYYMMDD>/` containing `results.json`, `results.csv`, `metadata.json`, and `report.md`.

## Measured results

Live run: **N=50,000**, **D=384**, **Q=50**, both `clustered` and `hard_intrinsic`. Timing includes runtime Roaring predicate evaluation for every method. Full tables: [`benchmarks/latest_report.md`](benchmarks/latest_report.md). Immutable archive: [`benchmarks/runs/v3_20270101/`](benchmarks/runs/v3_20270101/).

### `clustered` (unfiltered Recall@10 = 0.994)

| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM ratio |
|---|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 4.722 | 6.402 | 5954.3 | — | 1.000 |
| PostFilterHNSW | 0.419 | 1.683 | 2.020 | 1745.5 | — | 1.000 |
| BitsetHNSW | 0.954 | 10.474 | 13.126 | 27012.9 | — | 1.000 |
| ACORN1 | 0.568 | 1.855 | 2.111 | 1601.6 | — | 1.000 |
| RACORN1 | 0.950 | 10.435 | 12.580 | 26978.4 | — | 1.000 |
| CostBoundedAdaptiveHNSW | 0.998 | 2.011 | 4.270 | 2343.4 | 1.19% / 0.00% | 1.059 |
| CostBoundedAdaptiveHNSW+Teleport | 1.000 | 5.197 | 6.638 | 6490.6 | 1.19% / 2.58% | 1.059 |
| CostBoundedAdaptiveHNSW+Teleport+QuantCutover | 1.000 | 2.643 | 3.181 | 7803.8 | 1.19% / 2.58% | 1.130 |

### `hard_intrinsic` (unfiltered Recall@10 = 0.968)

| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM ratio |
|---|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 4.901 | 6.620 | 5984.5 | — | 1.000 |
| PostFilterHNSW | 0.413 | 1.710 | 2.158 | 1939.0 | — | 1.000 |
| BitsetHNSW | 0.938 | 10.413 | 12.798 | 26992.7 | — | 1.000 |
| ACORN1 | 0.547 | 1.888 | 2.275 | 1686.7 | — | 1.000 |
| RACORN1 | 0.936 | 10.347 | 12.449 | 26944.5 | — | 1.000 |
| CostBoundedAdaptiveHNSW | 0.992 | 1.971 | 3.741 | 2377.8 | 0.64% / 0.08% | 1.059 |
| CostBoundedAdaptiveHNSW+Teleport | 1.000 | 5.358 | 6.849 | 6589.6 | 0.61% / 4.64% | 1.059 |
| CostBoundedAdaptiveHNSW+Teleport+QuantCutover | 1.000 | 2.584 | 2.993 | 7908.0 | 0.61% / 4.64% | 1.130 |

`CostBoundedAdaptiveHNSW+Teleport+QuantCutover` holds Recall@10 = 1.000 on both datasets, stays at **1.130×** graph RAM / **1.040×** graph+FP32 RAM, and beats ExactSIMD p50 on every adversarial 10%–25% cell. `+Teleport` without the quantized sidecar restores exact recall but loses those adversarial cells because the residual scan is still FP32.

## Layout

```
src/filtered_ann_lab/
  index/          # shared HNSW kernel, baselines, RACORN-1, CostBounded v2/v3, quantized sidecar
  workloads/      # clustered + hard_intrinsic vectors, predicate index, workloads
  bench/          # runner, metrics, Markdown report, immutable run archives, CLI
docs/             # literature review archive and research log
tests/            # pytest coverage for predicates, kernels, SPRT, v3 mechanisms, archives
benchmarks/       # latest_report.md and per-run archives
```

## License

MIT. See [LICENSE](LICENSE).
