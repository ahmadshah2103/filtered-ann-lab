# filtered-ann-lab

Reproducible **general predicate-filtered ANN** benchmark lab. v12 takes the v11 compiled winners into five production VectorDB filtered-retrieval scenarios and adds a zero-tuning `AdaptiveFilteredRouter` that chooses a primitive from `(D, k, |S|, target_recall)`. v13 adds a native Blood-lang VectorDB prototype in `blood_vdb/` and benchmarks it on those same v12 scenarios. v14 remeasures the compiled winners on two real public filtered-ANN datasets and real external engines (FAISS, hnswlib, native Qdrant, compiled ACORN).

v12 methods, all inside the C99 shared library (`filtered_ann_c99.c` + `mask_switched_ivf.c`):

| Method | Role |
|---|---|
| `ExactSIMD` | C99 FP32 L2 scan over matching ids `A` + top-`k`. Ground truth. |
| `UpfrontQuantExactSIMD` | 1-bit popcount scan of `A` + FP32 rerank. Zero graph. |
| `UpfrontSQ4FastScan` | v9 AVX2 `vpshufb` SQ4 scan of `A` + FP32 rerank. Zero graph. |
| `MaskSwitchedIVF` | Cluster-reordered IVF-SQ4. v12 scores the full match set so correlated filters keep recall. |
| `BudgetQuantHNSW` | C99 HNSW walk, hard `dist_evals <= budget`, residual 1-bit scan of `A \ visited`, FP32 rerank. |
| `AdaptiveFilteredRouter` | Zero-tuning dispatch: ExactSIMD on small `|S|`, otherwise the v11 Pareto winner with a recall-safe rerank floor. |

Filter bitmask evaluation is timed separately from ANN search. v12 scenarios use columnar bitmap evaluators for compound `AND` / `IN` / range / `NOT` predicates.

## Headline figures

![Recall@10 vs latency](docs/figures/pareto_recall_latency.png)

![Scaling 50K to 200K](docs/figures/scaling_50k_to_200k.png)

![Trigger ablation](docs/figures/trigger_ablation.png)

![Storage and RAM breakdown](docs/figures/storage_ram_breakdown.png)

Figures remain the v6 suite until regenerated. The v12 archive is numeric.

## Architecture

Workloads (`src/filtered_ann_lab/workloads/`):

- `hard_intrinsic`: looser mixture calibrated so unfiltered HNSW is stressed rather than saturated.
- Public embeddings: deterministic 50K subset of ann-benchmarks GloVe-100.
- Selectivity sweep `s ∈ {0.05%, 0.1%, 0.5%, 1%, 5%, 10%, 25%, 50%}`.
- Correlation regimes: uncorrelated, positively correlated, adversarial anti-correlated.
- Predicate types: equality, numeric range, compound AND/OR.
- v12 production scenarios: `multi_tenant_acl`, `ecommerce_compound`, `time_window_drift`, `multilabel_and_not`, `geo_compliance`.

MaskSwitched-IVF stores vectors in cluster order so cluster `c` occupies `[offset[c], offset[c+1])`. After the match mask is remapped into that order, surviving count `k_c` is a contiguous `popcount`. If `s_c = k_c / m_c >= 0.125`, the cluster is scored with 32-wide AVX2 SQ4 FastScan; otherwise only the set bits are visited with `tzcnt`, unpacking each sparse lane from the packed FastScan block. v11 sweeps yield budget and rerank `R` instead of forcing the budget to `|A|`.

The C99 library compiles with `gcc -O3 -march=native -shared -fPIC -std=c99`.

## Reproduce

```bash
python -m pip install -e ".[dev]"
ruff check src tests scripts
pytest
filtered-ann-v12 --output benchmarks/latest_report.md --run-200k-768
```

Each v12 CLI run writes an immutable archive under `benchmarks/runs/v12_20270102/`. Unit tests never download external datasets.

v13 Blood VectorDB (optional toolchain; Python CI stays Blood-free):

```bash
curl -fsSL https://blood-lang.org/install.sh | sh
export PATH="$HOME/.blood/bin:$PATH"
cd blood_vdb && blood test && blood build -o /tmp/blood_vdb && cd ..
python scripts/export_v12_for_blood.py --out-dir data/v13_blood --n 100000 --dim 768
python scripts/run_v13_blood_bench.py --binary /tmp/blood_vdb --dim 768
```

The v13 archive lives under `benchmarks/runs/v13_blood_vdb_20270102/`.

v14 public datasets and external engines (optional downloads / binaries; Python CI stays offline):

```bash
python -m pip install -e ".[dev,v14]"
python scripts/fetch_v14_datasets.py
# optional: bash scripts/build_acorn_v14.sh
# optional: export QDRANT_BIN=/path/to/qdrant   # native binary, not qdrant-client :memory:
filtered-ann-v14 --queries 16 --output benchmarks/latest_report.md
```

The v14 archive lives under `benchmarks/runs/v14_public_external_20270102/`. Paper: [`docs/paper_v14.md`](docs/paper_v14.md). Lay terminology: [`docs/terminology_guide.md`](docs/terminology_guide.md).

The compiled LaTeX draft is [`paper/main.pdf`](paper/main.pdf). Rebuild tables, figures, and the PDF with `make -C paper`. Every number is generated from the immutable v12/v13/v14 archives by `scripts/generate_paper_assets.py`.

v11 remains `filtered-ann-v11`.

## Measured v14 results

Live v14 run: [`benchmarks/latest_report.md`](benchmarks/latest_report.md). Immutable archive: [`benchmarks/runs/v14_public_external_20270102/`](benchmarks/runs/v14_public_external_20270102/). Wall **519.50s**. Dataset A: public DBpedia OpenAI `text-embedding-3-large` 1536-d, N=100K. Dataset B: BigANN YFCC-100K, D=192, real year/camera/country metadata. Q=16, k=10. External engines: FAISS 1.16.1, hnswlib 0.8.0, native Qdrant 1.21.0 musl binary, compiled ACORN-1 / ACORN-γ, usearch 2.26.6 over-fetch.

On DBpedia, lab methods held min Recall@10 **1.000**. ExactSIMD won 5/6 recall-holding regimes; 1-bit won the 30% text-length whale (**3.418 vs 10.775 ms**). On YFCC, ExactSIMD held **1.000**; unrotated 1-bit collapsed on medium/whale D=192 filters. A RaBitQ-style rotation lifted that YFCC 1-bit min recall to **1.000** at rerank 4000. FAISS IDSelector and ACORN often missed 0.98 on tight public filters. Full tables: [`docs/paper_v14.md`](docs/paper_v14.md).

## Measured v12 results

Live v12 run: [`benchmarks/latest_report.md`](benchmarks/latest_report.md). Immutable archive: [`benchmarks/runs/v12_20270102/`](benchmarks/runs/v12_20270102/). Wall **4352.47s**. `N=100K` at `D=768` and `D=1536`, plus `N=200K` at `D=768`. `Q=12` at 100K, `Q=8` at 200K. `k=10`. `M=16`, `efConstruction=128`. Seed `0`.

Hardware: Intel Xeon Processor, host flags AVX2 / AVX-512 / FMA / POPCNT. C99 flags `-O3 -march=native -shared -fPIC -std=c99`. Runtime ISA flags `31`. FastScan used the AVX2 `vpshufb` path.

Frozen v11 1-bit rerank (`R=400/1000`) and IVF yield `1024` missed Recall@10 on intra-tenant whale filters, so v12 lifts 1-bit rerank to **4000** at 100K and **8000** at 200K, and scores the full IVF match set. That repair is what lets the router keep min Recall@10 **1.000**.

### Real-World Scenario Winner Table

Aggregate ANN p50 / min Recall@10. Filter p50 is the columnar bitmap evaluation cost, reported separately.

| Scale | ExactSIMD | 1-bit | FastScan | MaskSwitchedIVF | BudgetQuantHNSW | AdaptiveFilteredRouter | Best recall-holding static |
|---|---|---|---|---|---|---|---|
| 100K / D=768 / R≥0.95 | 1.141 / 1.000 | **0.840 / 1.000** | 3.022 / 1.000 | 1.908 / 1.000 | 1.005 / 1.000 | 0.899 / 1.000 | 1-bit |
| 100K / D=768 / R≥0.98 | 1.396 / 1.000 | **0.817 / 1.000** | 2.989 / 1.000 | 1.805 / 1.000 | 0.955 / 1.000 | 0.896 / 1.000 | 1-bit |
| 100K / D=1536 / R≥0.95 | 2.938 / 1.000 | 1.234 / 1.000 | 5.457 / 1.000 | 3.746 / 1.000 | **1.095 / 1.000** | 1.346 / 1.000 | BudgetQuantHNSW |
| 100K / D=1536 / R≥0.98 | 3.013 / 1.000 | 1.119 / 1.000 | 5.394 / 1.000 | 3.642 / 1.000 | **1.052 / 1.000** | 1.322 / 1.000 | BudgetQuantHNSW |
| 200K / D=768 / R≥0.95 | 4.354 / 1.000 | **1.941 / 1.000** | 5.894 / 1.000 | 5.892 / 1.000 | 1.321 / 0.600 miss | 1.960 / 1.000 | 1-bit |
| 200K / D=768 / R≥0.98 | 7.810 / 1.000 | **1.759 / 1.000** | 5.815 / 1.000 | 5.235 / 1.000 | 1.242 / 0.600 miss | 1.911 / 1.000 | 1-bit |

Mean filter p50: **0.826 ms** at 100K/`D=768`, **0.854 ms** at 100K/`D=1536`, **1.805 ms** at 200K/`D=768`. Ecommerce compound range evaluation is the expensive filter path (about **1.6–10.4 ms**); tenant / tag / geo bitmaps stay well below **0.3 ms** at 100K.

Cell winners across 96 scenario/tier cells: ExactSIMD **54**, BudgetQuantHNSW **25**, MaskSwitchedIVF **10**, UpfrontQuantExactSIMD **4**, AdaptiveFilteredRouter **3**. ExactSIMD wins the small-`|S|` cells (tiny tenants, sparse tag AND, tight ecommerce ranges). MaskSwitchedIVF wins the intra-tenant whale cells. BudgetQuantHNSW wins many broad time-window and tag-OR cells, then drops to min Recall@10 **0.600** on the 200K whale tenant and **0.900** on 200K geo `bloc_regions`.

**Honest router verdict.** `AdaptiveFilteredRouter` holds min Recall@10 **1.000** on every scenario, scale, and recall tier. It does **not** match or beat every static method on aggregate p50: 1-bit is faster at 100K/`D=768` (**0.817 vs 0.896 ms** at `R≥0.98`) and 200K/`D=768` (**1.759 vs 1.911 ms**), and BudgetQuantHNSW is faster at 100K/`D=1536` (**1.052 vs 1.322 ms**) while still holding recall on that scale. The v11 map plus a small-`|S|` ExactSIMD cutoff is recall-safe on this suite and is not an aggregate latency oracle.

HNSW build sums: **656.35s** (100K/768), **1381.78s** (100K/1536), **1642.46s** (200K/768). IVF build sums: **23.97 / 56.08 / 59.84s**.

## Measured v11 results

Live v11 archive: [`benchmarks/runs/v11_20270102/`](benchmarks/runs/v11_20270102/). Wall **2322.32s** for the main sweep, plus **459.20s** for optional `N=200K` `D=768`. Dataset: `hard_intrinsic`. `N=100K` at every dimension including `D=2048` (`100K × 2048 × 4 B = 819 MB` FP32). `Q=16` on the main grid, `Q=12` at 200K. `M=16`, `efConstruction=128`.

Hardware: Intel Xeon Processor, host flags AVX2 / AVX-512 / FMA / POPCNT. C99 flags `-O3 -march=native -shared -fPIC -std=c99`. Runtime ISA flags `31`. FastScan used the AVX2 `vpshufb` path.

MaskSwitchedIVF disk vs raw FP32 after dropping the duplicate SQ4 copy: **1.214×** at `D=128`, **1.157×** at `D=384`, **1.142×** at `D=768`, **1.135×** at `D=1536`, **1.133×** at `D=2048`. The v10 `1.293×` 50K/`D=384` overhead is gone at the lab's historical `D=384` point (`1.157×`, under the `1.16×` target). At `D=128` the same IVF metadata is a larger fraction of the smaller FP32 payload.

### Dimension × Recall Pareto Winner Matrix (`k=10`)

| D | N | R≥0.90 | R≥0.95 | R≥0.98 | R≥0.99 |
|---|---:|---|---|---|---|
| 128 | 100K | UpfrontSQ4FastScan 4.040 ms | UpfrontSQ4FastScan 4.040 ms | UpfrontSQ4FastScan 4.040 ms | UpfrontSQ4FastScan 4.213 ms |
| 384 | 100K | UpfrontQuantExactSIMD 3.789 ms | BudgetQuantHNSW 4.050 ms | UpfrontQuantExactSIMD 4.294 ms | UpfrontQuantExactSIMD 4.294 ms |
| 768 | 100K | UpfrontQuantExactSIMD 4.014 ms | UpfrontQuantExactSIMD 4.014 ms | UpfrontQuantExactSIMD 4.194 ms | UpfrontQuantExactSIMD 4.194 ms |
| 1536 | 100K | UpfrontQuantExactSIMD 4.269 ms | UpfrontQuantExactSIMD 4.269 ms | UpfrontQuantExactSIMD 4.862 ms | UpfrontQuantExactSIMD 4.862 ms |
| 2048 | 100K | UpfrontQuantExactSIMD 3.820 ms | UpfrontQuantExactSIMD 3.820 ms | UpfrontQuantExactSIMD 4.422 ms | UpfrontQuantExactSIMD 4.422 ms |

At `D=128`, 1-bit min-cell Recall@10 tops out at **0.963**, so FastScan wins every tier. From `D=768` upward, ExactSIMD p50 rises with dimension (**6.304 / 11.756 / 9.520 ms**) while 1-bit stays near **4 ms**, producing **1.50×–2.75×** ExactSIMD speedups at Recall@10 `≥ 0.98`. MaskSwitchedIVF is the second-fastest high-recall method at `D=1536` (**6.103 ms**, **1.93×** ExactSIMD) and still trails 1-bit.

HNSW build wall: **49.21 / 112.44 / 183.71 / 382.90 / 484.86 s** at `D=128/384/768/1536/2048`. IVF build wall: **0.76 / 2.34 / 4.19 / 10.20 / 15.40 s**.

### `k` × Recall Pareto Winner Matrix (`D=384`, `N=100K`)

| k | N | R≥0.90 | R≥0.95 | R≥0.98 | R≥0.99 |
|---|---:|---|---|---|---|
| 1 | 100K | MaskSwitchedIVF 3.885 ms | BudgetQuantHNSW 4.023 ms | BudgetQuantHNSW 4.023 ms | BudgetQuantHNSW 4.023 ms |
| 10 | 100K | UpfrontQuantExactSIMD 3.789 ms | BudgetQuantHNSW 4.050 ms | UpfrontQuantExactSIMD 4.294 ms | UpfrontQuantExactSIMD 4.294 ms |
| 50 | 100K | UpfrontQuantExactSIMD 4.476 ms | UpfrontQuantExactSIMD 4.476 ms | BudgetQuantHNSW 4.624 ms | ExactSIMD 4.628 ms |
| 100 | 100K | ExactSIMD 4.444 ms | ExactSIMD 4.444 ms | ExactSIMD 4.444 ms | ExactSIMD 4.444 ms |

As `k` grows, shortlist methods need larger rerank `R`. At `k=50`, 1-bit best min-cell Recall@50 is **0.975**, so it cannot take the `0.98`/`0.99` tiers. At `k=100`, 1-bit best min-cell recall is **0.942** and BudgetQuantHNSW best is **0.974**, so ExactSIMD is the only method that holds every listed Recall@100 tier. FastScan and MaskSwitchedIVF still reach min-cell **0.999** at `k=100`, but their p50 (**5.039–5.476 ms**) stays above ExactSIMD **4.444 ms**.

### Optional `N=200K` `D=768` `k=10`

HNSW build **314.14s**, IVF build **11.79s**. Winners: 1-bit at `R≥0.90/0.95/0.98` (**5.627 / 5.627 / 5.904 ms**, **1.82× / 1.82× / 1.73×** ExactSIMD) and BudgetQuantHNSW at `R≥0.99` (**6.049 ms**, **1.69×**). MaskSwitchedIVF disk **1.141×** raw FP32.

**Honest v11 verdict.** Dimension, not IVF novelty, is what finally produces a multi-x ExactSIMD win: 1-bit scan of `A` becomes the Pareto winner once FP32 bandwidth dominates. Raising `k` reverses that: ExactSIMD takes the high-recall crown at `k=50`/`k=100` because quantized shortlists miss the min-cell floor. MaskSwitchedIVF remains a fast-build graph-free index with repaired disk, not the overall winner.

## Measured v10 results

Live v10 run: [`benchmarks/latest_report.md`](benchmarks/latest_report.md). Immutable archive: [`benchmarks/runs/v10_20270101/`](benchmarks/runs/v10_20270101/). Paper outline: [`docs/paper_draft_outline.md`](docs/paper_draft_outline.md). Wall **1768.30s**. All search kernels are C99.

Hardware: Intel Xeon Processor, host flags AVX2 / AVX-512 / FMA / POPCNT. C99 flags `-O3 -march=native -shared -fPIC -std=c99`. Runtime ISA flags `31`. The loaded `.so` used the AVX2 `vpshufb` path.

### `hard_intrinsic` scaling (`D=384`)

50K uses `Q=50`, `efConstruction=200`. 100K/200K use `Q=30`, `efConstruction=128`. HNSW build wall: 50K **62.83s**, 100K **104.38s**, 200K **217.52s**. MaskSwitched-IVF build wall: **1.44 / 2.13 / 6.91s** (`K=256/316/447`). Unfiltered Recall@10: **0.992 / 0.990 / 0.963**.

| N | Method | Recall@10 | min cell | p50 ms | p95 ms | p99 ms | CPU p50 ms |
|---:|---|---:|---:|---:|---:|---:|---:|
| 50K | ExactSIMD | 1.000 | 1.000 | 1.656 | 1.965 | 2.127 | 1.654 |
| 50K | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.638 | 2.983 | 3.108 | 2.636 |
| 50K | BudgetQuantHNSW | 1.000 | 0.996 | 1.810 | 2.018 | 2.121 | 1.808 |
| 50K | MaskSwitchedIVF | 1.000 | 1.000 | 2.368 | 2.849 | 3.041 | 2.366 |
| 50K | MaskSwitchedIVF-FixedNprobe | 0.764 | 0.256 | 1.458 | 1.716 | 1.834 | 1.456 |
| 50K | MaskSwitchedIVF-AlwaysFastScan | 1.000 | 1.000 | 2.282 | 2.650 | 2.908 | 2.279 |
| 100K | ExactSIMD | 1.000 | 1.000 | 4.329 | 4.818 | 5.087 | 4.326 |
| 100K | UpfrontSQ4FastScan | 1.000 | 1.000 | 5.619 | 6.575 | 6.851 | 5.616 |
| 100K | BudgetQuantHNSW | 0.999 | 0.990 | 3.976 | 4.474 | 4.700 | 3.973 |
| 100K | MaskSwitchedIVF | 1.000 | 1.000 | 5.336 | 5.965 | 6.169 | 5.332 |
| 100K | MaskSwitchedIVF-FixedNprobe | 0.695 | 0.200 | 3.220 | 3.503 | 3.603 | 3.218 |
| 100K | MaskSwitchedIVF-AlwaysFastScan | 1.000 | 1.000 | 5.456 | 6.167 | 6.401 | 5.454 |
| 200K | ExactSIMD | 1.000 | 1.000 | 7.947 | 8.761 | 9.071 | 7.942 |
| 200K | UpfrontSQ4FastScan | 1.000 | 1.000 | 9.470 | 10.214 | 10.638 | 9.467 |
| 200K | BudgetQuantHNSW | 0.999 | 0.990 | 6.119 | 6.762 | 6.929 | 6.115 |
| 200K | MaskSwitchedIVF | 1.000 | 1.000 | 8.840 | 9.643 | 9.862 | 8.836 |
| 200K | MaskSwitchedIVF-FixedNprobe | 0.693 | 0.210 | 5.040 | 5.559 | 5.751 | 5.037 |
| 200K | MaskSwitchedIVF-AlwaysFastScan | 1.000 | 1.000 | 8.504 | 9.582 | 10.034 | 8.500 |

**Honest latency verdict.** MaskSwitchedIVF holds min-cell Recall@10 **1.000** at 50K/100K/200K and is faster than v9 FastScan on the grid mean (**2.368 vs 2.638**, **5.336 vs 5.619**, **8.840 vs 9.470 ms**). It does **not** take the latency crown: ExactSIMD wins 50K, BudgetQuantHNSW wins 100K/200K among methods with min cell `>= 0.98`. MaskSwitchedIVF beat ExactSIMD p50 in **6/72**, **12/72**, and **10/72** cells, and never reached a 2× ExactSIMD speedup.

**Honest recall verdict.** Yield-budgeted probing is what holds recall. Fixed-`nprobe` min cells collapse to **0.256 / 0.200 / 0.210**. Always-FastScan matches MaskSwitchedIVF recall **1.000**.

**Honest Pareto verdict.** MaskSwitched-IVF is a fast-build, graph-free, recall-perfect scan. It is not the overall Fast + Novel winner on this suite.

50K RAM: graph **34,000,000**, FP32 **76,800,000**, IVF index **21,774,280**, MaskSwitchedIVF total **100,581,416**. On-disk raw/compressed at 50K: MaskSwitchedIVF **99,303,354 / 87,570,118** (**1.293×** raw FP32). The `~1.16×` disk target was missed because the index stores both row-major SQ4 and packed FastScan blocks plus the reorder map.

### Public `glove-100-angular` (`50K × 100d`, `Q=50`)

Source: `https://ann-benchmarks.com/glove-100-angular.hdf5`  
SHA-256: `544af1d5e84e112cd4749571dcfd8ca109818a572f850af75a3a09e093a953c4`  
Unfiltered C99 HNSW Recall@10 = **0.918**. HNSW build **22.79s**. IVF build **0.35s**.

| Method | Recall@10 | min cell | `<0.98` cells | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|---:|---:|
| ExactSIMD | 1.000 | 1.000 | 0/72 | 1.151 | 1.351 | 1.469 |
| UpfrontSQ4FastScan | 1.000 | 1.000 | 0/72 | 1.588 | 1.796 | 1.902 |
| BudgetQuantHNSW | 0.999 | 0.990 | 0/72 | 1.432 | 1.671 | 1.801 |
| MaskSwitchedIVF | 1.000 | 1.000 | 0/72 | 1.562 | 1.916 | 2.067 |
| MaskSwitchedIVF-FixedNprobe | 0.683 | 0.250 | 55/72 | 1.122 | 1.327 | 1.462 |
| MaskSwitchedIVF-AlwaysFastScan | 1.000 | 1.000 | 0/72 | 1.511 | 1.759 | 1.900 |

MaskSwitchedIVF keeps GloVe min-cell Recall@10 **1.000** and is slightly faster than v9 FastScan (**1.562 vs 1.588 ms**). ExactSIMD remains the GloVe grid-mean latency champion (**1.151 ms**). Fixed-`nprobe` misses **55/72** cells below 0.98. On-disk raw MaskSwitchedIVF **27,476,606** (**1.374×** FP32).

### REAL `N = 1,000,000` compiled crossover (`D=128`, `M=16`)

Logged params: `N=1,000,000`, `D=128`, `M=16`, `efConstruction=128`, `efSearch=100`, `Q=30`, equality predicates, uncorrelated **and** adversarial, selectivities **1% / 5% / 10% / 25%**. HNSW build wall **692.00s**. IVF build wall **15.98s** (`K=1000`) — just over the `< 15s` target, and far below the HNSW build. Unfiltered Recall@10 **0.643**. RAM: graph **680,000,000**, FP32 **512,000,000**, IVF **142,569,032**, predicate index **38,233,856**.

| Regime | s | ExactSIMD p50 / R | FastScan p50 / R | Budget p50 / R | MaskSwitched p50 / R | FixedNprobe p50 / R | AlwaysFS p50 / R |
|---|---:|---|---|---|---|---|---|
| uncorrelated | 1% | 1.841 / 1.000 | 2.565 / 1.000 | 2.810 / 0.987 | 5.148 / 1.000 | 1.586 / 0.507 | 7.707 / 1.000 |
| uncorrelated | 5% | 17.680 / 1.000 | 26.796 / 1.000 | 23.948 / 0.963 | 34.761 / 1.000 | 19.342 / 0.710 | 28.927 / 1.000 |
| uncorrelated | 10% | 44.736 / 1.000 | 33.376 / 1.000 | 31.466 / 0.963 | 39.572 / 1.000 | 24.735 / 0.743 | 39.161 / 1.000 |
| uncorrelated | 25% | 54.325 / 1.000 | 56.012 / 1.000 | 46.883 / 0.907 | 57.003 / 1.000 | 38.997 / 0.763 | 54.454 / 1.000 |
| adversarial | 1% | 6.963 / 1.000 | 8.329 / 1.000 | 6.885 / 1.000 | 8.425 / 1.000 | 6.090 / 0.543 | 9.668 / 1.000 |
| adversarial | 5% | 28.524 / 1.000 | 32.293 / 1.000 | 33.012 / 0.957 | 41.411 / 1.000 | 30.914 / 0.650 | 46.292 / 1.000 |
| adversarial | 10% | 48.959 / 1.000 | 64.120 / 1.000 | 51.554 / 0.927 | 61.460 / 1.000 | 59.348 / 0.703 | 58.360 / 1.000 |
| adversarial | 25% | 73.120 / 1.000 | 70.518 / 1.000 | 58.818 / 0.933 | 68.285 / 1.000 | 52.722 / 0.793 | 67.293 / 1.000 |

CPU p50 tracks wall p50 within **0.03 ms** on these cells. MaskSwitchedIVF holds **1.000** in all 8 cells. It beats ExactSIMD p50 in **2/8** cells (uncorrelated 10% **39.572 vs 44.736 ms**, adversarial 25% **68.285 vs 73.120 ms**) and beats FastScan in those same **2/8** cells. It never reaches **2×** or **5×** ExactSIMD at 5%–25%. Fixed-`nprobe` recall falls to **0.507–0.793**. Density-switch beats always-FastScan p50 in **5/8** 1M cells, including both 1% cells (**5.148 vs 7.707**, **8.425 vs 9.668**).

On-disk raw/compressed at 1M: MaskSwitchedIVF **684,324,770 / 598,380,639** (**1.337×** raw FP32).

**True compiled 1M verdict.** MaskSwitched-IVF repairs the recall collapse of fixed-`nprobe` IVF and keeps Recall@10 **1.000**, with a **15.98s** graph-free build. It does **not** beat ExactSIMD by 2×–5× at 5%–25% selectivity. Holding 0.98 recall on this suite required scoring essentially every matching id, so the IVF path became a cluster-ordered SQ4 scan of `A` rather than a cheap partial probe.

**Ablation verdict.** Density-switch beat always-FastScan p50 in **130/224** suite cells and in **38/58** cells at 1%–5%. Yield-budgeted probing beat fixed-`nprobe` on recall in **212/224** cells; the latency wins of fixed-`nprobe` are recall failures.

## Layout

```
src/filtered_ann_lab/
  c_kernels/      # self-contained C99 library, MaskSwitched-IVF, ctypes loader
  index/          # shared HNSW kernel, baselines, C99 method wrappers
  workloads/      # clustered + hard_intrinsic vectors, public embeddings, predicates, v12 scenarios
  bench/          # runner, v5–v12 suites, metrics, Markdown report, immutable archives, CLI
docs/             # prior art, literature reviews, research log, paper outline, figures
scripts/          # generate_figures.py (loads benchmarks/runs only)
tests/            # pytest coverage, including v12 scenario evaluators and AdaptiveFilteredRouter
benchmarks/       # latest_report.md and per-run archives
```

## License

MIT. See [LICENSE](LICENSE).
