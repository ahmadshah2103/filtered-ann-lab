# filtered-ann-lab

Reproducible **general predicate-filtered ANN** benchmark lab. Every graph method shares the **same HNSW graph and L2 kernel**, so Recall@10, latency, distance evaluations, RAM, and on-disk bytes are comparable.

v6 ships the Occam champion **`BudgetQuantHNSW`**: HNSW (`M=16`, `efConstruction=200`, `efSearch=100`) + Roaring predicate index + upfront SIMD floor + hard work budget `dist_evals <= alpha * |A|` + 1-bit packed scan of `A \ visited` + top-`4k` FP32 rerank. **No Wald-SPRT. No Anchor Atlas.**

## Headline figures

![Recall@10 vs latency](docs/figures/pareto_recall_latency.png)

![Scaling 50K to 200K](docs/figures/scaling_50k_to_200k.png)

![Trigger ablation](docs/figures/trigger_ablation.png)

![Storage and RAM breakdown](docs/figures/storage_ram_breakdown.png)

Figures are regenerated from immutable `benchmarks/runs/` JSON by `scripts/generate_figures.py`. SVG copies live next to the PNGs under [`docs/figures/`](docs/figures/).

## Architecture

| Method | Role |
|---|---|
| `ExactSIMD` | Pre-filter vectorized scan over the predicate match set. Ground truth and exact-scan latency baseline. |
| `BitsetHNSW` | In-traversal bitmap check: non-matching nodes may be walked, only matching IDs enter results. |
| `RACORN1` | ACORN-1 plus Adaptive Search Fallback (arXiv:2607.00768). |
| `BudgetQuantHNSW` | v6 Occam hybrid: Roaring floor, RACORN/Bitset walk, hard work budget, 1-bit QuantCutover, no SPRT, no Atlas. |
| `AtlasBudgetQuantHNSW` | Same query path as BudgetQuantHNSW plus the v4/v5 Anchor Atlas, kept only to measure atlas RAM/disk. |

Earlier hybrids (`CostBoundedAdaptiveHNSW`, `AtlasAdaptiveHNSW+QuantCutover`, `BitmapPrunedIVF-RaBitQ`, `SOAR-BitmapIVF-RaBitQ`) remain in the tree and in the v3–v5 archives.

Workloads (`src/filtered_ann_lab/workloads/`):

- `hard_intrinsic`: looser mixture calibrated so unfiltered HNSW lands near **0.96–0.985 Recall@10**.
- Public embeddings: deterministic 50K subset of ann-benchmarks GloVe-100 (see v6 metadata).
- Selectivity sweep `s ∈ {0.05%, 0.1%, 0.5%, 1%, 5%, 10%, 25%, 50%}`.
- Correlation regimes: uncorrelated, positively correlated, adversarial anti-correlated.
- Predicate types: equality, numeric range, compound AND/OR.

## Reproduce

```bash
python -m pip install -e ".[dev]"
ruff check src tests
pytest
filtered-ann-v6 --output benchmarks/latest_report.md
python scripts/generate_figures.py
```

Each v6 CLI run writes an immutable archive under `benchmarks/runs/v6_<YYYYMMDD>/` containing `results.json`, `results.csv`, `metadata.json`, and `report.md`. The GloVe HDF5 is downloaded to `/tmp/ann-data/` (or `$FILTERED_ANN_DATA`) and is not committed. Unit tests never download external datasets.

v5 remains `filtered-ann-v5`. v4 remains `filtered-ann-bench`.

## Measured v6 results

Live v6 run: [`benchmarks/latest_report.md`](benchmarks/latest_report.md). Immutable archive: [`benchmarks/runs/v6_20270101/`](benchmarks/runs/v6_20270101/). Paper outline: [`docs/paper_draft_outline.md`](docs/paper_draft_outline.md). Wall **581.41s**.

### Experiment 1 — `hard_intrinsic` (N=50,000, D=384, Q=50, unfiltered Recall@10 = 0.968)

| Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | Mean dist evals | RAM vs graph |
|---|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 4.260 | 5.735 | 4.255 | 5993.9 | 2.259 |
| BitsetHNSW | 0.937 | 29.321 | 33.886 | 29.312 | 26887.8 | 3.259 |
| RACORN1 | 0.934 | 10.480 | 12.336 | 10.477 | 26843.2 | 3.259 |
| BudgetQuantHNSW | 1.000 | 2.471 | 2.946 | 2.468 | 7934.7 | 1.130 |
| AtlasBudgetQuantHNSW | 1.000 | 2.423 | 2.821 | 2.421 | 7934.7 | 1.157 |

BudgetQuantHNSW matches AtlasBudgetQuantHNSW within noise (Δp50 **0.048 ms**) and saves the **908,008**-byte atlas. On-disk raw size **115,170,508** bytes (**1.039×** plain HNSW, **1.500×** FP32 vectors). Recall@10 stayed `>= 0.98` in **72/72** cells. Adversarial 10%–25%: slower than ExactSIMD p50 in **0/6** cells.

### Experiment 2 — public GloVe-100 (N=50,000, D=100, Q=50)

Source: `https://ann-benchmarks.com/glove-100-angular.hdf5`  
SHA-256: `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`  
Unfiltered HNSW Recall@10 = **0.772**.

| Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | Mean dist evals |
|---|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 1.598 | 1.830 | 1.596 | 5972.7 |
| BitsetHNSW | 0.914 | 27.679 | 32.355 | 27.673 | 25861.1 |
| RACORN1 | 0.911 | 6.941 | 8.158 | 6.938 | 25673.3 |
| BudgetQuantHNSW | 0.998 | 1.418 | 1.654 | 1.416 | 7578.7 |
| AtlasBudgetQuantHNSW | 0.998 | 1.446 | 1.659 | 1.444 | 7680.6 |

BudgetQuantHNSW grid-mean p50 **1.418 ms** beats ExactSIMD **1.598 ms**. Atlas extra RAM on this 100d subset is **324,104** bytes.

## Layout

```
src/filtered_ann_lab/
  index/          # shared HNSW kernel, baselines, RACORN-1, CostBounded, atlas, BudgetQuantHNSW
  workloads/      # clustered + hard_intrinsic vectors, public embedding loader, predicates
  bench/          # runner, v5/v6 suites, metrics, Markdown report, immutable archives, CLI
docs/             # literature reviews, research log, paper outline, publication figures
scripts/          # generate_figures.py (loads benchmarks/runs only)
tests/            # pytest coverage, including v6 methods and figure smoke test
benchmarks/       # latest_report.md and per-run archives
```

## License

MIT. See [LICENSE](LICENSE).
