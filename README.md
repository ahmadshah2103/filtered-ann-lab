# filtered-ann-lab

Reproducible **general predicate-filtered ANN** benchmark lab. Every graph method shares the **same HNSW graph and L2 kernel**, so Recall@10, latency, distance evaluations, and RAM are comparable.

The constructive hybrid is **CostBoundedAdaptiveHNSW**. v4 adds lazy Anchor-Atlas teleportation and a head-to-head against two non-HNSW families: `BitmapPrunedIVF-RaBitQ` and `SOAR-BitmapIVF-RaBitQ`. v5 ablates the mid-search trigger (`WaldSPRT`, `NaiveWindow`, `BudgetOnly`, `UpfrontOnly`) and measures the Atlas hybrid from 50K to 200K vectors.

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
filtered-ann-v5 --output benchmarks/latest_report.md
# equivalent: filtered-ann-bench --suite v5 --output benchmarks/latest_report.md
```

Each v5 CLI run writes an immutable archive under `benchmarks/runs/v5_<YYYYMMDD>/` containing `results.json`, `results.csv`, `metadata.json`, and `report.md`. The v4 suite remains available as `filtered-ann-bench` without `--suite v5`.

## Measured results

Live v5 run: trigger ablation on **N=50,000**, **D=384**, **Q=50** `hard_intrinsic`, plus scaling **N=50K → 100K → 200K**, **Q=30**. Timing includes runtime Roaring predicate evaluation. Full tables: [`benchmarks/latest_report.md`](benchmarks/latest_report.md). Immutable archive: [`benchmarks/runs/v5_20270101/`](benchmarks/runs/v5_20270101/). Prior v4 archive: [`benchmarks/runs/v4_20270101/`](benchmarks/runs/v4_20270101/).

### Trigger ablation (`hard_intrinsic`, unfiltered Recall@10 = 0.968)

| Policy | Trap Recall@10 | Trap p50 ms | Trap detector fire | Trap TTD evals | Uncorr. FP cutover | Uncorr. detector fire |
|---|---:|---:|---:|---:|---:|---:|
| WaldSPRT | 0.976 | 5.280 | 10% | 73.7 | 56% | 0% |
| NaiveWindow | 0.975 | 5.578 | 100% | 304.9 | 72% | 100% |
| BudgetOnly | 0.976 | 5.128 | 0% | 5000.0 | 56% | 0% |
| UpfrontOnly | 0.455 | 4.383 | 0% | — | 0% | 0% |

Honest verdict: NaiveWindow does not match WaldSPRT, and WaldSPRT does not win the detection task. WaldSPRT fires on only **10%** of extreme-trap queries and otherwise falls through to the hard budget, matching BudgetOnly Recall@10 **0.976**. NaiveWindow detects every trap query and also fires on **100%** of uncorrelated false-alarm queries. Recall is restored by QuantCutover either way; UpfrontOnly drops to **0.455** on the trap.

### Scaling curve (`hard_intrinsic`, Q=30, efConstruction=128)

| N | Build s | Unfiltered Recall@10 | Atlas mean speedup vs ExactSIMD | Atlas mean speedup vs BitsetHNSW | Atlas RAM vs graph |
|---:|---:|---:|---:|---:|---:|
| 50,000 | 73.30 | 0.987 | 0.95× | 15.28× | 1.158 |
| 100,000 | 158.04 | 0.953 | 1.21× | 5.90× | 1.151 |
| 200,000 | 329.79 | 0.873 | 1.86× | 4.06× | 1.144 |

Atlas vs ExactSIMD speedup grows with N, driven by the 25% cells. `efConstruction=128` keeps the 200K build practical, but unfiltered HNSW Recall@10 falls to **0.873**. Per-query CPU ms (`time.process_time()`) and serialized on-disk raw/compressed footprints are in the Storage & CPU Footprint section of [`benchmarks/latest_report.md`](benchmarks/latest_report.md). At 50K, Atlas on-disk raw size is **116,103,864 bytes** (**1.048×** plain HNSW, **1.512×** FP32 vectors).

## Layout

```
src/filtered_ann_lab/
  index/          # shared HNSW kernel, baselines, RACORN-1, CostBounded v2/v3, atlas v4, trigger policies, IVF-RaBitQ
  workloads/      # clustered + hard_intrinsic vectors, predicate index, extreme-trap workloads
  bench/          # runner, v5 ablation/scaling suite, metrics, Markdown report, immutable run archives, CLI
docs/             # literature review archive and research log
tests/            # pytest coverage for predicates, kernels, SPRT, v3/v4/v5 mechanisms, archives
benchmarks/       # latest_report.md and per-run archives
```

## License

MIT. See [LICENSE](LICENSE).
