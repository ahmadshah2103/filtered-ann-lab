# Predicate-filtered ANN on public corpora: exact match-set scans versus FAISS, hnswlib, Qdrant, and ACORN

**Working title.** Real public filtered-ANN datasets and real external engines: at N=100K the recall-holding latency winner is usually an exact scan of the matching IDs, not a filtered graph.

All live numbers below come from [`benchmarks/runs/v14_public_external_20270102/`](../benchmarks/runs/v14_public_external_20270102/). Reproduce with `python scripts/fetch_v14_datasets.py` and `filtered-ann-v14`.

## 1. Question

v1–v13 of this lab measured compiled filtered-ANN methods on synthetic vectors, GloVe with generated attributes, and production-shaped synthetic metadata. The remaining peer-review gap was simple: **do those rankings survive real public embeddings, real public attributes, and real external engines on the same machine and the same queries?**

This paper answers that question at N=100,000, k=10, Q=16, seed 0, on an Intel Xeon host with AVX2/AVX-512.

## 2. How this lab differs from RaBitQ and ACORN

The user asked how the lab differs from “RabbitQ” and “Akon”. Those names are **RaBitQ** and **ACORN**.

| System | What it is | What it optimizes | Filter model | This lab’s relationship |
|---|---|---|---|---|
| **RaBitQ** (Gao & Long, SIGMOD 2024) | Randomized 1-bit quantization, usually inside IVF, for *unfiltered* ANN | Compress vectors so a scan or IVF probe is cheap, then rerank | Not a filtered-search index | The lab’s `UpfrontQuantExactSIMD` is a 1-bit sign scan of the *already filtered* ID set `A`, plus FP32 rerank. It borrows the “cheap bits, then exact rerank” idea. It does **not** implement RaBitQ’s residual codec, IVF layout, or unbiased estimator. v14 also tests a RaBitQ-style random orthogonal rotation before 1-bit signs. |
| **ACORN** (Patel et al., SIGMOD 2024) | Predicate-agnostic HNSW variant: denser neighbor lists (`γ`) so a walk can hop across filtered-out nodes | Keep graph search alive when many neighbors fail the predicate | Query-time bitmap / metadata predicate | The lab’s historical `ACORN1`/`RACORN1` Python modes were in-lab approximations. **v14 compiles the real Stanford ACORN FAISS fork** and reports `ACORN-1` (`γ=1`) and `ACORN-γ` (`γ=12`) on the same public queries. |
| **This lab (v14)** | Compiled exact / 1-bit / SQ4 / MaskSwitched-IVF / router methods, timed against FAISS IDSelector, hnswlib, native Qdrant, usearch, and ACORN | Hold Recall@10 while measuring real public filters | Shared match-set `A` from real attributes | The contribution is empirical: public data + external engines, not a new RaBitQ codec or a new ACORN graph. |

Short version:

- **RaBitQ** is a compression method for nearest-neighbor *distance estimates*.
- **ACORN** is a graph index for nearest-neighbor *search under a predicate*.
- **This lab** asks which of exact scan, quantized scan, IVF, router, and those external engines actually wins on public filtered queries.

## 3. Datasets

### Dataset A — DBpedia + OpenAI 1536-d embeddings

- Source: `https://huggingface.co/datasets/Qdrant/dbpedia-entities-openai3-text-embedding-3-large-1536-100K`
- N=100,000, D=1536, real `text-embedding-3-large` vectors
- Files (SHA-256):
  - `train-00000-of-00003.parquet` `793fa64beb2d89added80b2a4640719e6a26216f31122d222f7b37ee2dbc24cb`
  - `train-00001-of-00003.parquet` `d9831c504ad11a88c9ebe1b5e1b5379cee6b025eccf76f0f3594e6511993fc21`
  - `train-00002-of-00003.parquet` `af9407b804c593e4f988a6463ea66409b9f3ec91fa110e7b3e2e9c175baa6efb`
- License note: the HuggingFace card does not declare a license field. DBpedia text is CC-BY-SA 3.0; the OpenAI vectors follow OpenAI terms.
- Attributes are deterministic extracts of the real `_id` / `title` / `text` fields: keyword tags, text length, title first letter. They are not randomly generated.
- Queries: deterministic sample of corpus vectors; the query ID is removed from its own match set.

### Dataset B — BigANN YFCC-100K filtered

- Source: `https://comp21storage.z5.web.core.windows.net/yfcc/`
- First 100,000 of the public 1M CLIP `uint8` slice, promoted to FP32, D=192
- Real metadata: year, month, camera, country
- Queries: official BigANN public query vectors
- License: CC BY 4.0
- SHA-256:
  - `base.1M.u8bin` `3ea51347cb66416abf75c670b69997e41c01713e10fc54fabba36795c746f90f`
  - `base.1M.jsonl` `9a7444346ea5572245edc1fe96c9fbf7a64d0882fc251dc4f7321c3fe1151ab0`
  - `query.public.100K.u8bin` `77a937d67baf7523a7d9089a6e49c0ac8c6a3e7eb5499d759afeacf0a843df82`
  - `query.public.100K.jsonl` `9b5764a73d98db88c292f015bff3d0331119314c3c6a7b79a6aa9e432bc06b5c`

Filter suites cover tight (~0.1–1%), medium (~2–10%), and whale (~20–40%) selectivities, including equality, multi-label AND, compound range+category, and skewed whale classes. Ground truth is exact FP32 brute force over the matching IDs.

## 4. Engines

Lab compiled methods: `ExactSIMD`, `UpfrontQuantExactSIMD` (1-bit), `UpfrontSQ4FastScan`, `MaskSwitchedIVF`, `AdaptiveFilteredRouter`.

External engines, same machine:

- FAISS 1.16.1: `IndexFlatL2`, `IndexIVFFlat` (`nprobe` 32 and 64), `IndexHNSWFlat` (`efSearch=128`), all with `IDSelectorBitmap`
- hnswlib 0.8.0 filtered `knn_query(..., filter=)`
- Qdrant **native musl binary 1.21.0** (the linux-gnu 1.21.0 binary requires GLIBC 2.43; this VM has 2.39). Payload filters, not `:memory:` Python simulation
- usearch 2.26.6: Python `search()` has no native predicate, so v14 uses over-fetch then keep matches
- ACORN from `https://github.com/stanford-futuredata/ACORN`, compiled on this VM after installing `libstdc++` and patching a CMake 3.28 nlohmann include-dir error. `ACORN-1` and `ACORN-γ=12`

## 5. Headline results

Wall time **519.50s**. Filter evaluation is cheap: typically **0.005–0.105 ms** p50.

### 5.1 DBpedia 100K / D=1536

Lab methods hold min Recall@10 **1.000** on every regime. Among methods with min recall ≥ 0.98, ExactSIMD wins 5/6 regimes. `UpfrontQuantExactSIMD` wins the 30% `text_len` whale: **3.418 ms** versus ExactSIMD **10.775 ms**.

External engines on the same queries:

| Regime | ExactSIMD p50 / minR | FAISS-Flat | FAISS-HNSW ef=128 | Qdrant native | ACORN-1 | hnswlib |
|---|---|---|---|---|---|---|
| tag `genus` 0.95% | 0.261 / 1.000 | 0.604 / 1.000 | 1.751 / 0.000 | 2.166 / 1.000 | 3.388 / 0.800 | 97.577 / 1.000 |
| tag `band` 4.33% | 1.079 / 1.000 | 1.669 / 1.000 | 1.665 / 0.200 | 2.625 / 0.200 | 11.903 / 0.500 | 38.578 / 0.800 |
| text_len whale 30% | 10.775 / 1.000 | 21.467 / 1.000 | 1.735 / 0.900 | 3.193 / 0.800 | 11.869 / 0.000 | 5.165 / 1.000 |

FAISS IVF/HNSW IDSelector at the primary settings often miss 0.98, especially on tight filters. A retune to `efSearch=512` and `nprobe=128` still leaves DBpedia tight/medium min-recall below 0.98 ([`faiss_retune.json`](../benchmarks/runs/v14_public_external_20270102/faiss_retune.json)). FAISS-Flat holds recall and is slower than compiled ExactSIMD.

hnswlib’s Python filter callback holds high recall and is latency-bound by the per-node Python predicate. That is a measurement of the public Python API, not of a C++ bitset callback.

Qdrant native holds min recall 1.000 on the tight DBpedia cells and drops on some medium/whale cells. Its p50 includes localhost HTTP and native payload filtering.

ACORN-1 / ACORN-γ miss 0.98 on most DBpedia cells at `efSearch=64`.

### 5.2 YFCC 100K / D=192

ExactSIMD again holds min Recall@10 **1.000** and wins the tight cells (DE country **0.026 ms**). 1-bit sign scan **fails** at D=192 on medium/whale YFCC filters: `camera_SONY` min recall **0.400**, Canon whale min recall **0.000**. That matches the lab’s earlier low-D result that 1-bit needs a large rerank or a stronger code.

FAISS-IVF `nprobe=32/64` wins some YFCC broad cells when it holds recall, e.g. year 2004–2008 whale **0.547 / 1.000** versus ExactSIMD **1.174 / 1.000**. On tight YFCC filters the same IVF settings drop min recall to **0.500**.

Qdrant holds 1.000 on several YFCC equality/AND cells and drops on the year-range whale (min **0.300**).

### 5.3 RaBitQ-style rotation ablation

On DBpedia D=1536, rotating before 1-bit signs does **not** reduce the rerank needed for min recall 0.98 or 1.000: both plain and rotated scans need **R=400**.

On YFCC D=192, rotation is decisive. Plain 1-bit never reaches min recall 0.98 even at R=4000 (best min **0.400**). Rotated 1-bit reaches min recall **1.000** at **R=4000**. Rotation helps low-D 1-bit; it does not replace a larger rerank budget.

## 6. Honest verdict

1. On these two public 100K corpora, **compiled ExactSIMD over the match set is the recall-holding latency winner on most regimes**.
2. 1-bit scan wins the DBpedia 1536-d whale and loses YFCC 192-d unless a RaBitQ-style rotation and a large rerank are used.
3. Real FAISS IDSelector, Qdrant, hnswlib, and ACORN numbers are now in the archive. Several external graph/IVF settings are faster only when they miss the 0.98 floor.
4. ACORN compiled and ran. It did not take the recall-constrained crown on this suite.
5. The earlier synthetic-only critique is closed for N=100K public data. Scale beyond 100K, multi-thread QPS, and C++ hnswlib bitset callbacks remain future work.

## 7. Reproducibility

```bash
python -m pip install -e ".[dev,v14]"
python scripts/fetch_v14_datasets.py
bash scripts/build_acorn_v14.sh   # optional; report records a skip if absent
# Qdrant native musl binary optional: set QDRANT_BIN
filtered-ann-v14 --queries 16 --output benchmarks/latest_report.md
```

CI stays offline: unit tests never download these corpora or require FAISS/Qdrant/ACORN.
