# filtered-ann-lab

Reproducible **general predicate-filtered ANN** benchmark lab. Every graph method shares the **same HNSW graph and L2 kernel**, so Recall@10, latency, distance evaluations, and RAM are comparable.

The constructive hybrid is **CostBoundedAdaptiveHNSW**. v4 adds lazy Anchor-Atlas teleportation and a head-to-head against two non-HNSW families: `BitmapPrunedIVF-RaBitQ` and `SOAR-BitmapIVF-RaBitQ`.

## Architecture

| Method | Role |
|---|---|
| `ExactSIMD` | Pre-filter vectorized scan over the predicate match set. Ground truth and exact-scan latency baseline. |
| `PostFilterHNSW` | Unfiltered HNSW over-fetch, then drop non-matching IDs. |
| `BitsetHNSW` | In-traversal bitmap check: non-matching nodes may be walked, only matching IDs enter results. |
| `ACORN1` | Predicate-subgraph walk on the same plain HNSW graph; 2-hop expansion when a 1-hop neighbor fails the filter. |
| `RACORN1` | ACORN-1 plus Adaptive Search Fallback (arXiv:2607.00768): stride-sampled failing neighbors enter the candidate queue as transient bridges. |
| `CostBoundedAdaptiveHNSW` | v2 hybrid: Roaring cardinality floor, zero-tax path at `s >= 0.20`, RACORN-1 traversal, Wald-SPRT, hard work-budget cutover. |
| `CostBoundedAdaptiveHNSW+Teleport+QuantCutover` | Full v3: eager stratified teleportation, calibrated residual cutover, 1-bit sidecar, FP32 top-`4k` rerank. |
| `AtlasAdaptiveHNSW+QuantCutover` | v4 lazy Anchor Atlas: start on the v2 HNSW path; teleport only after Wald-SPRT collapse. |
| `BitmapPrunedIVF-RaBitQ` | Non-HNSW family 1: coarse k-means, per-cluster Roaring skip, 1-bit residual RaBitQ, density-adaptive scan, exact cutover. |
| `SOAR-BitmapIVF-RaBitQ` | Non-HNSW family 2: SOAR orthogonality-amplified dual assignment on top of BitmapPrunedIVF-RaBitQ. |

v4 mechanisms:

1. **Lazy Anchor Atlas (`~0.027×` graph RAM).** Coarse k-means with `K=514` at `N=50,000` plus per-cluster Roaring bitmaps `B_i`. Every mid/high-selectivity query starts on v2's zero-tax HNSW path. Atlas work runs only when Wald-SPRT fires: one vectorized centroid matmul, `O(1)` empty-cluster skip via `B_i.intersection_cardinality(A) == 0`, then layer-0 seeds from the nearest non-empty clusters. The 1-bit QuantCutover sidecar remains the hard-budget backstop over `A \ visited`.
2. **Bitmap-pruned IVF-RaBitQ.** `K=896` Voronoi lists, per-cluster Roaring bitmaps, centered residual 1-bit RaBitQ with a random orthogonal rotation, density-adaptive sparse/dense cluster scan, FP32 rerank, and a hard work-budget exact-SIMD cutover. IVF stores no HNSW edges; RAM is reported as total bytes and as ratios against both the plain HNSW graph and graph+FP32 vectors.
3. **SOAR dual assignment.** Each vector is stored in its primary centroid and in the secondary centroid that minimizes `||x-c2||^2 + λ (r1ᵀ(c2-c1))^2 / ||r1||^2`. Query-time IDs are deduplicated across probed lists.

Workloads (`src/filtered_ann_lab/workloads/`):

- `clustered`: v2 unit-normalized Gaussian clusters (default **50,000 × 384d**).
- `hard_intrinsic`: looser mixture calibrated so unfiltered HNSW `M=16, efConstruction=200, efSearch=100` lands near **0.96–0.985 Recall@10**.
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

Each CLI run also writes an immutable archive under `benchmarks/runs/v4_<YYYYMMDD>/` containing `results.json`, `results.csv`, `metadata.json`, and `report.md`.

## Measured results

Live run: **N=50,000**, **D=384**, **Q=50**, both `clustered` and `hard_intrinsic`. Timing includes runtime Roaring predicate evaluation for every method. Full tables: [`benchmarks/latest_report.md`](benchmarks/latest_report.md). Immutable archive: [`benchmarks/runs/v4_20270101/`](benchmarks/runs/v4_20270101/).

### `clustered` (unfiltered Recall@10 = 0.994)

| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM vs graph | RAM vs graph+FP32 | nprobe_eff |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 4.882 | 6.777 | 5954.3 | — | 1.000 | 0.307 | — |
| PostFilterHNSW | 0.419 | 1.746 | 2.173 | 1745.5 | — | 1.000 | 0.307 | — |
| BitsetHNSW | 0.954 | 10.176 | 13.320 | 27012.9 | — | 1.000 | 0.307 | — |
| ACORN1 | 0.568 | 1.844 | 2.209 | 1601.6 | — | 1.000 | 0.307 | — |
| RACORN1 | 0.950 | 9.998 | 12.215 | 26978.4 | — | 1.000 | 0.307 | — |
| CostBoundedAdaptiveHNSW | 0.998 | 1.989 | 4.000 | 2343.4 | 1.19% / 0.00% | 1.059 | 1.018 | — |
| CostBoundedAdaptiveHNSW+Teleport+QuantCutover | 1.000 | 2.679 | 3.225 | 7803.8 | 1.19% / 2.58% | 1.130 | 1.040 | — |
| AtlasAdaptiveHNSW+QuantCutover | 0.999 | 1.929 | 2.964 | 3219.4 | 1.19% / 2.58% | 1.157 | 1.048 | — |
| BitmapPrunedIVF-RaBitQ | 1.000 | 5.666 | 7.146 | 3247.3 | — / 0.00% | 2.514 | 0.772 | 35.20 |
| SOAR-BitmapIVF-RaBitQ | 1.000 | 7.200 | 9.034 | 3253.7 | — / 0.00% | 2.612 | 0.802 | 26.76 |

### `hard_intrinsic` (unfiltered Recall@10 = 0.968)

| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM vs graph | RAM vs graph+FP32 | nprobe_eff |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 4.646 | 6.582 | 5984.5 | — | 1.000 | 0.307 | — |
| PostFilterHNSW | 0.413 | 1.647 | 2.077 | 1939.0 | — | 1.000 | 0.307 | — |
| BitsetHNSW | 0.938 | 9.596 | 12.390 | 26992.7 | — | 1.000 | 0.307 | — |
| ACORN1 | 0.547 | 1.729 | 2.027 | 1686.7 | — | 1.000 | 0.307 | — |
| RACORN1 | 0.936 | 9.698 | 12.412 | 26944.5 | — | 1.000 | 0.307 | — |
| CostBoundedAdaptiveHNSW | 0.992 | 1.890 | 3.275 | 2377.8 | 0.64% / 0.08% | 1.059 | 1.018 | — |
| CostBoundedAdaptiveHNSW+Teleport+QuantCutover | 1.000 | 2.758 | 3.366 | 7908.0 | 0.61% / 4.64% | 1.130 | 1.040 | — |
| AtlasAdaptiveHNSW+QuantCutover | 0.995 | 2.073 | 3.026 | 3486.6 | 0.64% / 4.61% | 1.157 | 1.048 | — |
| BitmapPrunedIVF-RaBitQ | 0.998 | 5.515 | 7.133 | 3261.0 | — / 0.00% | 2.514 | 0.771 | 34.65 |
| SOAR-BitmapIVF-RaBitQ | 0.998 | 6.907 | 9.018 | 3266.3 | — / 0.00% | 2.612 | 0.802 | 25.52 |

`AtlasAdaptiveHNSW+QuantCutover` removes v3's eager-teleport p50 tax (clustered **1.929 ms** vs v3 **2.679 ms** and v2 **1.989 ms**) while holding Recall@10 **0.999 / 0.995** and adversarial-band p99 **2.964 / 3.026 ms**. Atlas RAM is **1.157×** graph / **1.048×** graph+FP32. IVF holds near-exact recall but loses the 25% cells to both ExactSIMD and the lazy HNSW hybrid; SOAR cuts mean `nprobe_eff` from **35.2 → 26.8** (about **1.3×**, not 2–3×) and adds RAM.

## Layout

```
src/filtered_ann_lab/
  index/          # shared HNSW kernel, baselines, RACORN-1, CostBounded v2/v3, atlas v4, IVF-RaBitQ
  workloads/      # clustered + hard_intrinsic vectors, predicate index, workloads
  bench/          # runner, metrics, Markdown report, immutable run archives, CLI
docs/             # literature review archive and research log
tests/            # pytest coverage for predicates, kernels, SPRT, v3/v4 mechanisms, archives
benchmarks/       # latest_report.md and per-run archives
```

## License

MIT. See [LICENSE](LICENSE).
