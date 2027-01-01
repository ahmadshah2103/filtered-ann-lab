# filtered-ann-lab

Reproducible **general predicate-filtered ANN** benchmark lab. Every graph method shares the **same HNSW graph and L2 kernel**, so Recall@10, latency, distance evaluations, and RAM are comparable.

The constructive hybrid is **AdaptiveBridgeHNSW**: a runtime predicate index, a cardinality-aware exact SIMD floor, matching multi-seed entry with an online Wald-SPRT desert detector, and an optional predicate-agnostic bridge overlay.

## Architecture

| Method | Role |
|---|---|
| `ExactSIMD` | Pre-filter vectorized scan over the predicate match set. Ground truth and exact-scan latency baseline. |
| `PostFilterHNSW` | Unfiltered HNSW over-fetch, then drop non-matching IDs. |
| `BitsetHNSW` | In-traversal bitmap check: non-matching nodes may be walked, only matching IDs enter results. |
| `ACORN1` | Predicate-subgraph walk on the same plain HNSW graph; 2-hop expansion when a 1-hop neighbor fails the filter. |
| `AdaptiveBridgeHNSW` | Hybrid: evaluate any supported predicate into a Roaring match set, exact floor when `|A|` is small, SPRT cutover in anti-correlated deserts. |
| `AdaptiveBridgeHNSW+Bridges` | Same hybrid plus a geometry-only overlay (cluster bridges + bounded pruned-edge recovery). |

AdaptiveBridge mechanisms:

1. **Predicate index + exact-cardinality SIMD floor.** Equality uses inverted Roaring postings; numeric ranges use sorted indexes; compound predicates compose with Roaring AND/OR. `|A|` is known before the graph is touched. If `|A|` is below the calibrated break-even, the query skips HNSW and returns exact SIMD top-k (Recall@10 = 1.00).
2. **Matching seeds + Wald-SPRT.** The beam can start from matching IDs sampled from `A`. A sequential Bernoulli test on query-neighborhood pass rate abort-cuts to exact SIMD when the local filter collapses.
3. **Predicate-agnostic overlay.** Sparse long-range cluster-bridge shortcuts and bounded recovery of unused 2-hop edges, built once from vectors and the plain HNSW graph. No per-predicate indexing. RAM stays under 1.3× plain HNSW.

Workloads (`src/filtered_ann_lab/workloads/`):

- Clustered unit-normalized vectors (default **50,000 × 128d**, CLI up to 1M).
- Selectivity sweep `s ∈ {0.05%, 0.1%, 0.5%, 1%, 5%, 10%, 25%, 50%}`.
- Correlation regimes: uncorrelated, positively correlated, adversarial anti-correlated.
- Predicate types:
  - **Equality** on a high-cardinality categorical attribute (1K–10K categories).
  - **Numeric range** (`price` / `timestamp` BETWEEN), narrow and wide.
  - **Compound** `(category IN S AND price BETWEEN a AND b) OR timestamp BETWEEN c AND d`.

## Reproduce

```bash
python -m pip install -e ".[dev]"
ruff check src tests
pytest
filtered-ann-bench --n-vectors 50000 --dim 128 --queries 50 --output benchmarks/latest_report.md
```

The default 50K × 128d suite builds HNSW and scores every `(predicate type, regime, selectivity, method)` cell.

## Measured results

Live run: **N=50,000**, **D=128**, **Q=50**, HNSW `M=16`, `efConstruction=64`, `efSearch=64`. Full tables: [`benchmarks/latest_report.md`](benchmarks/latest_report.md).

### RAM

| Structure | Bytes | Ratio vs plain HNSW graph |
|---|---:|---:|
| Plain HNSW graph | 34,000,000 | 1.000 |
| AdaptiveBridgeHNSW (predicate index, no overlay) | 36,018,528 | 1.059 |
| AdaptiveBridgeHNSW+Bridges | 37,418,912 | 1.101 |

### Adversarial unhappy middle (mean Recall@10 over target 0.5%–10%)

| Method | Equality | Range | Compound |
|---|---:|---:|---:|
| ExactSIMD | 1.000 | 1.000 | 1.000 |
| PostFilterHNSW | 0.223 | 0.162 | 0.169 |
| BitsetHNSW | 0.697 | 0.653 | 0.675 |
| ACORN1 | 0.527 | 0.542 | 0.558 |
| AdaptiveBridgeHNSW | 0.914 | 0.951 | 0.925 |
| AdaptiveBridgeHNSW+Bridges | 0.913 | 0.952 | 0.925 |

On this 50K × 128d CPU kernel, ExactSIMD remains the latency winner whenever `|A|` is a few thousand vectors. AdaptiveBridge matches that ceiling through the exact floor, then uses SPRT cutover when the query neighborhood is a desert. The predicate-agnostic overlay stayed inside the 1.3× RAM budget (1.101×) and did not beat ExactSIMD on this scale.

### Adversarial 10% target selectivity

| Predicate | AdaptiveBridge Recall@10 | SPRT cutover | ACORN1 | Bitset | PostFilter |
|---|---:|---:|---:|---:|---:|
| equality | 0.786 | 16% | 0.684 | 0.728 | 0.492 |
| range | 0.804 | 40% | 0.632 | 0.636 | 0.356 |
| compound | 0.800 | 34% | 0.644 | 0.650 | 0.354 |

## Layout

```
src/filtered_ann_lab/
  index/          # shared HNSW kernel, baselines, AdaptiveBridgeHNSW, Wald-SPRT
  workloads/      # clustered vectors, predicate index, equality/range/compound workloads
  bench/          # runner, metrics, Markdown report, CLI
tests/            # pytest coverage for predicates, kernels, SPRT, overlay RAM
benchmarks/       # latest_report.md from the live suite
```

## License

MIT. See [LICENSE](LICENSE).
