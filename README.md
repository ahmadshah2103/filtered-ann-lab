# filtered-ann-lab

Reproducible Filtered ANN benchmark lab. Every graph method shares the **same HNSW graph and L2 kernel**, so Recall@10, latency, distance evaluations, and RAM are comparable.

The constructive hybrid is **EpochBridgeHNSW**: epoch-locked Roaring grant bitmaps, a cardinality-aware exact SIMD floor, authorized multi-seed entry with an online Wald-SPRT desert detector, and optional subtree-hub shortcut bridges.

## Architecture

| Method | Role |
|---|---|
| `ExactSIMD` | Pre-filter vectorized scan over authorized offsets. Ground truth and exact-scan latency baseline. |
| `PostFilterHNSW` | Unfiltered HNSW over-fetch, then drop unauthorized IDs. |
| `BitsetHNSW` | In-traversal bitmap check: unauthorized nodes may be walked, only authorized IDs enter results. |
| `ACORN1` | Predicate-subgraph walk on the same plain HNSW graph; 2-hop expansion when a 1-hop neighbor fails the filter. |
| `EpochBridgeHNSW` | Hybrid: Roaring grants + epoch lock, exact floor when `|A|` is small, SPRT cutover in anti-correlated deserts. |
| `EpochBridgeHNSW+Bridges` | Same hybrid plus sparse subtree-hub / medoid shortcuts (ablation). |

EpochBridge mechanisms:

1. **Epoch-locked Roaring layer.** One `pyroaring.BitMap` per hierarchy node. A grant is a union of roots. Revoke swaps the bitmap and bumps a monotonic epoch; results are re-verified before return so unauthorized IDs cannot leak.
2. **Cardinality-aware exact floor.** `|A|` is known from the bitmap before the graph is touched. If `|A|` is below the calibrated break-even, the query skips HNSW and returns exact SIMD top-k (Recall@10 = 1.00).
3. **Authorized seeds + Wald-SPRT.** The beam can start from authorized samples. A sequential Bernoulli test on query-neighborhood pass rate abort-cuts to exact SIMD when the local filter collapses (adversarial / graph-desert regime).
4. **Subtree-hub bridges.** Optional overlay, kept under the 1.3× RAM budget versus plain HNSW.

Workloads (`src/filtered_ann_lab/workloads/`):

- Clustered unit-normalized vectors (default **50,000 × 128d**, CLI up to 1M).
- Selectivity sweep `s ∈ {0.05%, 0.1%, 0.5%, 1%, 5%, 10%, 25%, 50%}`.
- Correlation regimes: uncorrelated, positively correlated, adversarial anti-correlated.
- Depth-5 Zipfian `org.dept.team.proj.doc` grants, multi-root unions, and live revocation churn.

## Reproduce

```bash
python -m pip install -e ".[dev]"
ruff check src tests
pytest
filtered-ann-bench --n-vectors 50000 --dim 128 --queries 50 --output benchmarks/latest_report.md
```

The default 50K × 128d suite builds HNSW and scores every `(regime, selectivity, method)` cell plus the hierarchical grant / revocation workload in about two minutes on CPU.

## Measured results

Live run: **N=50,000**, **D=128**, **Q=50**, HNSW `M=16`, `efConstruction=64`, `efSearch=64`. Full tables: [`benchmarks/latest_report.md`](benchmarks/latest_report.md).

### RAM and revocation

| Structure | Bytes | Ratio vs plain HNSW graph |
|---|---:|---:|
| Plain HNSW graph | 34,000,000 | 1.000 |
| EpochBridgeHNSW (bitmaps, no bridges) | 36,082,476 | 1.061 |
| EpochBridgeHNSW+Bridges | 37,483,272 | 1.102 |

**Revocation Leak Rate: 0.00%** (34 interleaved grant/query steps, 316 returned IDs checked).

### Unhappy middle, adversarial anti-correlation (mean over 0.5%–10%)

| Method | Mean Recall@10 | Mean p50 ms |
|---|---:|---:|
| ExactSIMD | 1.000 | 0.298 |
| PostFilterHNSW | 0.041 | 0.301 |
| BitsetHNSW | 0.528 | 8.953 |
| ACORN1 | 0.629 | 0.492 |
| EpochBridgeHNSW | 0.981 | 0.898 |
| EpochBridgeHNSW+Bridges | 0.981 | 0.903 |

On this 50K × 128d CPU kernel, ExactSIMD remains the latency winner whenever `|A|` is a few thousand vectors. EpochBridge matches that ceiling through 5% selectivity via the exact floor, then uses SPRT cutover in the adversarial desert (10% selectivity: Recall@10 **0.922**, 86% SPRT cutover). Subtree-hub bridges did **not** beat ExactSIMD or change EpochBridge recall on this scale (1.102× RAM).

### Hierarchical ltree / CoBAC grants

| Workload | Method | Recall@10 | p50 ms | p99 ms |
|---|---|---:|---:|---:|
| narrow | ExactSIMD | 1.000 | 0.013 | 0.029 |
| narrow | PostFilterHNSW | 0.005 | 0.466 | 0.904 |
| narrow | BitsetHNSW | 0.810 | 58.081 | 64.134 |
| narrow | ACORN1 | 0.045 | 0.040 | 0.124 |
| narrow | EpochBridgeHNSW | 1.000 | 0.022 | 0.045 |
| narrow | EpochBridgeHNSW+Bridges | 1.000 | 0.021 | 0.041 |
| union | ExactSIMD | 1.000 | 0.029 | 0.182 |
| union | PostFilterHNSW | 0.055 | 0.357 | 0.584 |
| union | BitsetHNSW | 0.775 | 20.966 | 63.275 |
| union | ACORN1 | 0.195 | 0.062 | 0.307 |
| union | EpochBridgeHNSW | 1.000 | 0.039 | 0.175 |
| union | EpochBridgeHNSW+Bridges | 1.000 | 0.039 | 0.166 |

Narrow and union grants on this hierarchy stay inside the exact-scan floor, so EpochBridge matches ExactSIMD recall.

## Layout

```
src/filtered_ann_lab/
  index/          # shared HNSW kernel, baselines, EpochBridgeHNSW, Wald-SPRT
  workloads/      # clustered vectors, correlation regimes, ltree/CoBAC grants
  bench/          # runner, metrics, Markdown report, CLI
tests/            # pytest coverage for workloads, kernels, SPRT, revocation, RAM
benchmarks/       # latest_report.md from the live suite
```

## License

MIT. See [LICENSE](LICENSE).
