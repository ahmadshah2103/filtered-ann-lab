# Filtered ANN Lab — v14 Public Datasets & External Engines

Paper: [`docs/paper_v14.md`](../docs/paper_v14.md). Lay terminology: [`docs/terminology_guide.md`](../docs/terminology_guide.md). FAISS retune: [`runs/v14_public_external_20270102/faiss_retune.json`](runs/v14_public_external_20270102/faiss_retune.json).

Head-to-head filtered ANN on real public datasets. Q=16, k=10, seed=0. Wall **519.50s**.

CPU `Intel(R) Xeon(R) Processor`. Versions: `{"faiss": "1.16.1", "hnswlib": "present", "usearch": "2.26.6", "numpy": "2.5.5", "pyarrow": "27.0.0", "qdrant_binary": "/tmp/v14_ext/qdrant-musl/qdrant", "qdrant_version": "qdrant 1.21.0", "acorn_binary": "/tmp/v14_ext/acorn_v14_cli"}`.

Lab methods, FAISS IDSelector, hnswlib, usearch, and ACORN receive the same precomputed matching-id set; filter mask rebuild is timed separately. Qdrant native uses payload filters equivalent to the same predicate and therefore includes Qdrant's own filter evaluation plus HTTP localhost overhead.

- dbpedia-openai3-large-1536-100k: recall-holding p50 wins by method: ExactSIMD 5, UpfrontQuantExactSIMD 1
- yfcc-100k-filtered: recall-holding p50 wins by method: ExactSIMD 5, FAISS-IVF-IDSelector-nprobe64 2, FAISS-IVF-IDSelector-nprobe32 1

## dbpedia-openai3-large-1536-100k

Source: https://huggingface.co/datasets/Qdrant/dbpedia-entities-openai3-text-embedding-3-large-1536-100K
License: HuggingFace card does not declare a license field; DBpedia text is CC-BY-SA 3.0; OpenAI embeddings follow OpenAI terms.
N=100000, D=1536, Q=16.
Peak RSS **5753.8 MB**. CPU% sample **76.2**.

### Builds (s)

- `lab_sidecar_s`: 1.397
- `lab_ivf_s`: 10.046
- `FAISS-Flat-IDSelector`: 0.386
- `FAISS-IVF-IDSelector-nprobe32`: 9.999
- `FAISS-IVF-IDSelector-nprobe64`: 0.000
- `FAISS-HNSW-IDSelector`: 32.445
- `hnswlib-filter`: 32.412
- `usearch-overfetch-filter`: 26.742
- `Qdrant-native`: 97.082
- `ACORN-1`: 15.557
- `ACORN-gamma`: 190.908

### Notes

- usearch 2.26.6 Python search() has no native predicate; v14 uses over-fetch then keep matches.

### RaBitQ-style rotation ablation (1-bit)

Min rerank R for min-recall ≥0.98: plain **400**, rotated **400**. For 1.000: plain **400**, rotated **400**.

| rerank R | plain mean/min | rotated mean/min |
|---:|---|---|
| 40 | 0.887/0.700 | 0.931/0.700 |
| 100 | 0.975/0.900 | 0.969/0.800 |
| 400 | 1.000/1.000 | 1.000/1.000 |
| 1000 | 1.000/1.000 | 1.000/1.000 |
| 4000 | 1.000/1.000 | 1.000/1.000 |

### Per-regime Recall@10 / p50 ms

| Regime | Band | sel | Filter p50 | Method | mean R | min R | ANN p50 | p95 | p99 |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|
| `tag_genus_tight` | tight | 0.0095 | 0.008 | ExactSIMD | 1.000 | 1.000 | 0.261 | 0.273 | 0.275 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.293 | 0.325 | 0.330 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.819 | 0.907 | 0.946 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | MaskSwitchedIVF | 1.000 | 1.000 | 0.605 | 0.741 | 0.921 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.277 | 0.300 | 0.302 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 0.604 | 0.893 | 1.239 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | FAISS-IVF-IDSelector-nprobe32 | 0.231 | 0.000 | 0.197 | 0.284 | 0.346 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | FAISS-IVF-IDSelector-nprobe64 | 0.331 | 0.000 | 0.209 | 0.528 | 0.631 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | FAISS-HNSW-IDSelector | 0.169 | 0.000 | 1.751 | 2.107 | 2.155 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | hnswlib-filter | 1.000 | 1.000 | 97.577 | 126.054 | 128.164 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | usearch-overfetch-filter | 0.906 | 0.700 | 107.269 | 179.957 | 185.395 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | Qdrant-native | 1.000 | 1.000 | 2.166 | 4.701 | 6.887 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | ACORN-1 | 0.956 | 0.800 | 3.388 | 7.041 | 7.855 |
| `tag_genus_tight` | tight | 0.0095 | 0.008 | ACORN-gamma | 0.887 | 0.600 | 15.555 | 16.240 | 16.846 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | ExactSIMD | 1.000 | 1.000 | 1.079 | 1.135 | 1.223 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.234 | 1.245 | 1.246 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.927 | 3.129 | 3.314 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | MaskSwitchedIVF | 1.000 | 1.000 | 2.456 | 4.258 | 5.710 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.284 | 1.968 | 2.275 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 1.669 | 2.755 | 3.898 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | FAISS-IVF-IDSelector-nprobe32 | 0.631 | 0.200 | 0.416 | 2.202 | 2.423 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | FAISS-IVF-IDSelector-nprobe64 | 0.762 | 0.200 | 0.519 | 1.495 | 1.643 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | FAISS-HNSW-IDSelector | 0.562 | 0.200 | 1.665 | 2.006 | 2.060 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | hnswlib-filter | 0.988 | 0.800 | 38.578 | 60.216 | 62.184 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | usearch-overfetch-filter | 0.963 | 0.800 | 16.371 | 33.241 | 34.550 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | Qdrant-native | 0.725 | 0.200 | 2.625 | 4.618 | 6.807 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | ACORN-1 | 0.744 | 0.500 | 11.903 | 11.963 | 11.977 |
| `tag_band_medium` | medium | 0.0433 | 0.019 | ACORN-gamma | 0.756 | 0.100 | 3.152 | 14.993 | 15.744 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | ExactSIMD | 1.000 | 1.000 | 0.156 | 0.166 | 0.176 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.182 | 0.188 | 0.196 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.529 | 0.582 | 0.630 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | MaskSwitchedIVF | 1.000 | 1.000 | 1.046 | 1.114 | 1.137 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.167 | 0.189 | 0.194 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 0.465 | 0.582 | 0.748 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | FAISS-IVF-IDSelector-nprobe32 | 0.512 | 0.000 | 0.250 | 0.443 | 0.489 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | FAISS-IVF-IDSelector-nprobe64 | 0.669 | 0.100 | 0.387 | 0.552 | 0.668 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | FAISS-HNSW-IDSelector | 0.331 | 0.000 | 2.042 | 2.442 | 2.497 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | hnswlib-filter | 1.000 | 1.000 | 112.769 | 186.848 | 189.094 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | usearch-overfetch-filter | 0.969 | 0.900 | 74.054 | 155.908 | 156.607 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | Qdrant-native | 1.000 | 1.000 | 2.237 | 3.257 | 4.474 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | ACORN-1 | 0.925 | 0.800 | 4.874 | 19.317 | 20.739 |
| `and_tight_american_school` | tight | 0.0054 | 0.006 | ACORN-gamma | 0.856 | 0.700 | 0.909 | 4.251 | 4.474 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | ExactSIMD | 1.000 | 1.000 | 1.066 | 1.181 | 1.316 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 1.122 | 1.205 | 1.217 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.725 | 2.824 | 2.959 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | MaskSwitchedIVF | 1.000 | 1.000 | 2.215 | 3.669 | 4.820 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | AdaptiveFilteredRouter | 1.000 | 1.000 | 1.159 | 1.335 | 1.539 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 1.614 | 2.450 | 3.412 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | FAISS-IVF-IDSelector-nprobe32 | 0.512 | 0.000 | 0.464 | 1.637 | 1.657 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | FAISS-IVF-IDSelector-nprobe64 | 0.631 | 0.000 | 0.478 | 1.436 | 1.495 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | FAISS-HNSW-IDSelector | 0.600 | 0.000 | 1.856 | 2.318 | 2.407 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | hnswlib-filter | 1.000 | 1.000 | 25.823 | 95.949 | 99.705 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | usearch-overfetch-filter | 0.944 | 0.800 | 6.574 | 108.703 | 115.731 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | Qdrant-native | 0.869 | 0.500 | 3.018 | 5.007 | 7.507 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | ACORN-1 | 0.806 | 0.700 | 14.051 | 25.746 | 27.500 |
| `and_medium_born_american` | medium | 0.0395 | 0.019 | ACORN-gamma | 0.912 | 0.500 | 11.933 | 24.230 | 24.915 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | ExactSIMD | 1.000 | 1.000 | 0.061 | 0.091 | 0.131 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.069 | 0.080 | 0.084 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.286 | 0.312 | 0.320 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | MaskSwitchedIVF | 1.000 | 1.000 | 0.670 | 0.755 | 0.797 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.068 | 0.083 | 0.085 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 0.336 | 0.437 | 0.468 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | FAISS-IVF-IDSelector-nprobe32 | 0.613 | 0.300 | 0.277 | 0.324 | 0.335 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | FAISS-IVF-IDSelector-nprobe64 | 0.781 | 0.500 | 0.235 | 0.454 | 0.474 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | FAISS-HNSW-IDSelector | 0.287 | 0.100 | 1.877 | 2.253 | 2.313 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | hnswlib-filter | 1.000 | 1.000 | 154.038 | 173.353 | 174.977 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | usearch-overfetch-filter | 0.988 | 0.900 | 116.378 | 187.054 | 208.685 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | Qdrant-native | 1.000 | 1.000 | 1.821 | 2.840 | 3.916 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | ACORN-1 | 0.875 | 0.700 | 7.965 | 15.960 | 15.967 |
| `compound_range_category_medium` | tight | 0.0026 | 0.005 | ACORN-gamma | 0.431 | 0.000 | 0.610 | 2.829 | 6.414 |
| `text_len_whale` | whale | 0.3012 | 0.086 | ExactSIMD | 1.000 | 1.000 | 10.775 | 11.705 | 11.810 |
| `text_len_whale` | whale | 0.3012 | 0.086 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 3.418 | 3.878 | 3.919 |
| `text_len_whale` | whale | 0.3012 | 0.086 | UpfrontSQ4FastScan | 1.000 | 1.000 | 18.624 | 20.405 | 20.838 |
| `text_len_whale` | whale | 0.3012 | 0.086 | MaskSwitchedIVF | 1.000 | 1.000 | 6.372 | 12.064 | 14.861 |
| `text_len_whale` | whale | 0.3012 | 0.086 | AdaptiveFilteredRouter | 1.000 | 1.000 | 3.684 | 4.680 | 5.017 |
| `text_len_whale` | whale | 0.3012 | 0.086 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 21.467 | 21.969 | 22.301 |
| `text_len_whale` | whale | 0.3012 | 0.086 | FAISS-IVF-IDSelector-nprobe32 | 0.981 | 0.900 | 2.789 | 3.664 | 3.704 |
| `text_len_whale` | whale | 0.3012 | 0.086 | FAISS-IVF-IDSelector-nprobe64 | 0.994 | 0.900 | 4.021 | 5.504 | 5.751 |
| `text_len_whale` | whale | 0.3012 | 0.086 | FAISS-HNSW-IDSelector | 0.994 | 0.900 | 1.735 | 2.096 | 2.114 |
| `text_len_whale` | whale | 0.3012 | 0.086 | hnswlib-filter | 1.000 | 1.000 | 5.165 | 6.097 | 6.317 |
| `text_len_whale` | whale | 0.3012 | 0.086 | usearch-overfetch-filter | 1.000 | 1.000 | 3.878 | 5.319 | 5.440 |
| `text_len_whale` | whale | 0.3012 | 0.086 | Qdrant-native | 0.944 | 0.800 | 3.193 | 6.560 | 6.748 |
| `text_len_whale` | whale | 0.3012 | 0.086 | ACORN-1 | 0.325 | 0.000 | 11.869 | 20.841 | 23.214 |
| `text_len_whale` | whale | 0.3012 | 0.086 | ACORN-gamma | 0.988 | 0.900 | 11.910 | 15.889 | 15.900 |

## yfcc-100k-filtered

Source: https://comp21storage.z5.web.core.windows.net/yfcc/
License: CC BY 4.0
N=100000, D=192, Q=16.
Peak RSS **3709.1 MB**. CPU% sample **85.0**.

### Builds (s)

- `lab_sidecar_s`: 0.154
- `lab_ivf_s`: 1.305
- `FAISS-Flat-IDSelector`: 0.050
- `FAISS-IVF-IDSelector-nprobe32`: 1.844
- `FAISS-IVF-IDSelector-nprobe64`: 0.000
- `FAISS-HNSW-IDSelector`: 4.571
- `hnswlib-filter`: 4.392
- `usearch-overfetch-filter`: 4.648
- `Qdrant-native`: 6.468
- `ACORN-1`: 3.575
- `ACORN-gamma`: 22.914

### Notes

- usearch 2.26.6 Python search() has no native predicate; v14 uses over-fetch then keep matches.

### RaBitQ-style rotation ablation (1-bit)

Min rerank R for min-recall ≥0.98: plain **None**, rotated **4000**. For 1.000: plain **None**, rotated **4000**.

| rerank R | plain mean/min | rotated mean/min |
|---:|---|---|
| 40 | 0.006/0.000 | 0.319/0.000 |
| 100 | 0.019/0.000 | 0.419/0.100 |
| 400 | 0.056/0.000 | 0.688/0.300 |
| 1000 | 0.150/0.000 | 0.794/0.400 |
| 4000 | 0.581/0.400 | 1.000/1.000 |

### Per-regime Recall@10 / p50 ms

| Regime | Band | sel | Filter p50 | Method | mean R | min R | ANN p50 | p95 | p99 |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|
| `country_DE_tight` | tight | 0.0059 | 0.006 | ExactSIMD | 1.000 | 1.000 | 0.026 | 0.031 | 0.038 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.031 | 0.032 | 0.033 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.098 | 0.126 | 0.180 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | MaskSwitchedIVF | 1.000 | 1.000 | 0.288 | 0.321 | 0.342 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.030 | 0.035 | 0.037 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 0.273 | 0.297 | 0.310 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | FAISS-IVF-IDSelector-nprobe32 | 0.875 | 0.500 | 0.090 | 0.139 | 0.151 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | FAISS-IVF-IDSelector-nprobe64 | 0.944 | 0.500 | 0.114 | 0.133 | 0.136 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | FAISS-HNSW-IDSelector | 0.562 | 0.200 | 0.367 | 0.463 | 0.480 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | hnswlib-filter | 0.994 | 0.900 | 21.935 | 33.386 | 36.100 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | usearch-overfetch-filter | 0.988 | 0.800 | 5.219 | 13.626 | 13.937 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | Qdrant-native | 1.000 | 1.000 | 0.870 | 5.041 | 6.891 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | ACORN-1 | 0.912 | 0.800 | 1.755 | 4.722 | 5.620 |
| `country_DE_tight` | tight | 0.0059 | 0.006 | ACORN-gamma | 0.625 | 0.000 | 13.943 | 17.494 | 21.155 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | ExactSIMD | 1.000 | 1.000 | 0.323 | 0.403 | 0.462 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | UpfrontQuantExactSIMD | 0.581 | 0.400 | 0.349 | 0.365 | 0.367 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.669 | 0.720 | 0.721 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | MaskSwitchedIVF | 1.000 | 1.000 | 1.341 | 1.399 | 1.443 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.680 | 0.711 | 0.712 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 0.775 | 1.106 | 1.717 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | FAISS-IVF-IDSelector-nprobe32 | 0.994 | 0.900 | 0.278 | 0.394 | 0.410 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | FAISS-IVF-IDSelector-nprobe64 | 1.000 | 1.000 | 0.323 | 0.367 | 0.369 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | FAISS-HNSW-IDSelector | 0.988 | 0.900 | 0.442 | 0.544 | 0.554 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | hnswlib-filter | 1.000 | 1.000 | 3.074 | 4.160 | 4.390 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | usearch-overfetch-filter | 1.000 | 1.000 | 0.791 | 1.171 | 1.188 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | Qdrant-native | 1.000 | 1.000 | 1.292 | 1.797 | 2.031 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | ACORN-1 | 0.781 | 0.500 | 2.626 | 9.415 | 13.048 |
| `camera_SONY_medium` | medium | 0.0665 | 0.020 | ACORN-gamma | 1.000 | 1.000 | 11.941 | 15.499 | 15.865 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | ExactSIMD | 1.000 | 1.000 | 1.308 | 1.767 | 2.344 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | UpfrontQuantExactSIMD | 0.144 | 0.000 | 0.435 | 0.502 | 0.536 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.801 | 3.034 | 3.213 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | MaskSwitchedIVF | 1.000 | 1.000 | 1.479 | 1.751 | 2.270 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.806 | 2.905 | 2.921 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 1.830 | 3.037 | 3.986 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | FAISS-IVF-IDSelector-nprobe32 | 0.994 | 0.900 | 0.638 | 0.769 | 0.818 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | FAISS-IVF-IDSelector-nprobe64 | 0.994 | 0.900 | 0.721 | 0.850 | 0.872 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | FAISS-HNSW-IDSelector | 0.994 | 0.900 | 0.480 | 0.573 | 0.595 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | hnswlib-filter | 0.994 | 0.900 | 1.022 | 1.377 | 1.592 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | usearch-overfetch-filter | 0.981 | 0.900 | 0.853 | 1.133 | 1.156 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | Qdrant-native | 0.963 | 0.800 | 2.131 | 3.555 | 5.719 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | ACORN-1 | 0.388 | 0.000 | 2.579 | 15.851 | 15.876 |
| `camera_Canon_whale` | whale | 0.3392 | 0.105 | ACORN-gamma | 0.994 | 0.900 | 4.548 | 15.880 | 15.884 |
| `month_February_medium` | medium | 0.0661 | 0.027 | ExactSIMD | 1.000 | 1.000 | 0.320 | 0.372 | 0.429 |
| `month_February_medium` | medium | 0.0661 | 0.027 | UpfrontQuantExactSIMD | 0.575 | 0.300 | 0.349 | 0.356 | 0.365 |
| `month_February_medium` | medium | 0.0661 | 0.027 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.652 | 0.685 | 0.705 |
| `month_February_medium` | medium | 0.0661 | 0.027 | MaskSwitchedIVF | 1.000 | 1.000 | 1.306 | 1.522 | 1.538 |
| `month_February_medium` | medium | 0.0661 | 0.027 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.664 | 0.690 | 0.693 |
| `month_February_medium` | medium | 0.0661 | 0.027 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 0.761 | 1.035 | 1.549 |
| `month_February_medium` | medium | 0.0661 | 0.027 | FAISS-IVF-IDSelector-nprobe32 | 0.994 | 0.900 | 0.236 | 0.322 | 0.328 |
| `month_February_medium` | medium | 0.0661 | 0.027 | FAISS-IVF-IDSelector-nprobe64 | 1.000 | 1.000 | 0.287 | 0.335 | 0.346 |
| `month_February_medium` | medium | 0.0661 | 0.027 | FAISS-HNSW-IDSelector | 0.988 | 0.900 | 0.383 | 0.509 | 0.547 |
| `month_February_medium` | medium | 0.0661 | 0.027 | hnswlib-filter | 0.994 | 0.900 | 3.038 | 3.969 | 4.204 |
| `month_February_medium` | medium | 0.0661 | 0.027 | usearch-overfetch-filter | 0.994 | 0.900 | 0.768 | 1.070 | 1.074 |
| `month_February_medium` | medium | 0.0661 | 0.027 | Qdrant-native | 1.000 | 1.000 | 1.047 | 2.084 | 4.212 |
| `month_February_medium` | medium | 0.0661 | 0.027 | ACORN-1 | 0.806 | 0.500 | 7.909 | 15.939 | 15.939 |
| `month_February_medium` | medium | 0.0661 | 0.027 | ACORN-gamma | 1.000 | 1.000 | 7.931 | 15.963 | 15.966 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | ExactSIMD | 1.000 | 1.000 | 0.104 | 0.117 | 0.125 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.132 | 0.138 | 0.143 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.256 | 0.273 | 0.280 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | MaskSwitchedIVF | 1.000 | 1.000 | 0.638 | 0.685 | 0.744 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.112 | 0.132 | 0.144 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 0.454 | 0.557 | 0.743 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | FAISS-IVF-IDSelector-nprobe32 | 0.969 | 0.900 | 0.149 | 0.231 | 0.239 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | FAISS-IVF-IDSelector-nprobe64 | 0.994 | 0.900 | 0.166 | 0.208 | 0.210 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | FAISS-HNSW-IDSelector | 0.806 | 0.500 | 0.421 | 0.554 | 0.558 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | hnswlib-filter | 0.994 | 0.900 | 8.732 | 11.078 | 12.074 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | usearch-overfetch-filter | 1.000 | 1.000 | 1.945 | 4.191 | 4.467 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | Qdrant-native | 1.000 | 1.000 | 1.268 | 1.677 | 1.915 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | ACORN-1 | 0.869 | 0.600 | 2.102 | 6.643 | 8.057 |
| `and_US_Canon_medium` | medium | 0.0202 | 0.011 | ACORN-gamma | 0.975 | 0.900 | 0.666 | 7.177 | 14.406 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | ExactSIMD | 1.000 | 1.000 | 0.022 | 0.023 | 0.024 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.025 | 0.063 | 0.116 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.054 | 0.060 | 0.071 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | MaskSwitchedIVF | 1.000 | 1.000 | 0.170 | 0.190 | 0.209 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.025 | 0.029 | 0.031 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 0.260 | 0.278 | 0.283 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | FAISS-IVF-IDSelector-nprobe32 | 0.856 | 0.600 | 0.083 | 0.122 | 0.127 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | FAISS-IVF-IDSelector-nprobe64 | 0.931 | 0.800 | 0.107 | 0.119 | 0.119 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | FAISS-HNSW-IDSelector | 0.425 | 0.100 | 0.376 | 0.486 | 0.525 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | hnswlib-filter | 0.994 | 0.900 | 35.055 | 40.801 | 42.333 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | usearch-overfetch-filter | 1.000 | 1.000 | 6.106 | 12.543 | 12.920 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | Qdrant-native | 1.000 | 1.000 | 0.881 | 1.649 | 2.124 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | ACORN-1 | 0.906 | 0.700 | 1.518 | 5.511 | 6.576 |
| `and_US_SONY_tight` | tight | 0.0035 | 0.006 | ACORN-gamma | 0.106 | 0.000 | 0.058 | 1.366 | 3.547 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | ExactSIMD | 1.000 | 1.000 | 0.028 | 0.033 | 0.041 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | UpfrontQuantExactSIMD | 1.000 | 1.000 | 0.032 | 0.034 | 0.034 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | UpfrontSQ4FastScan | 1.000 | 1.000 | 0.109 | 0.115 | 0.119 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | MaskSwitchedIVF | 1.000 | 1.000 | 0.320 | 0.364 | 0.426 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | AdaptiveFilteredRouter | 1.000 | 1.000 | 0.033 | 0.041 | 0.044 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 0.271 | 0.296 | 0.321 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | FAISS-IVF-IDSelector-nprobe32 | 0.938 | 0.800 | 0.090 | 0.140 | 0.143 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | FAISS-IVF-IDSelector-nprobe64 | 0.963 | 0.800 | 0.117 | 0.130 | 0.133 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | FAISS-HNSW-IDSelector | 0.569 | 0.000 | 0.356 | 0.437 | 0.449 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | hnswlib-filter | 0.994 | 0.900 | 20.460 | 26.877 | 29.266 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | usearch-overfetch-filter | 0.988 | 0.900 | 3.791 | 6.885 | 7.616 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | Qdrant-native | 0.988 | 0.900 | 0.899 | 1.312 | 1.510 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | ACORN-1 | 0.838 | 0.500 | 1.874 | 11.926 | 11.955 |
| `year_2007_2007_camera_SONY_medium` | tight | 0.0066 | 0.007 | ACORN-gamma | 0.738 | 0.000 | 0.430 | 3.980 | 4.011 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | ExactSIMD | 1.000 | 1.000 | 1.174 | 1.438 | 1.832 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | UpfrontQuantExactSIMD | 0.156 | 0.000 | 0.456 | 0.720 | 0.756 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | UpfrontSQ4FastScan | 1.000 | 1.000 | 2.485 | 2.625 | 2.855 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | MaskSwitchedIVF | 1.000 | 1.000 | 1.478 | 1.750 | 2.162 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | AdaptiveFilteredRouter | 1.000 | 1.000 | 2.500 | 2.559 | 2.585 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | FAISS-Flat-IDSelector | 1.000 | 1.000 | 1.689 | 2.651 | 3.556 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | FAISS-IVF-IDSelector-nprobe32 | 1.000 | 1.000 | 0.547 | 0.694 | 0.711 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | FAISS-IVF-IDSelector-nprobe64 | 1.000 | 1.000 | 0.637 | 0.744 | 0.761 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | FAISS-HNSW-IDSelector | 0.994 | 0.900 | 0.445 | 0.518 | 0.529 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | hnswlib-filter | 1.000 | 1.000 | 1.065 | 1.616 | 1.663 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | usearch-overfetch-filter | 0.994 | 0.900 | 0.788 | 1.079 | 1.120 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | Qdrant-native | 0.912 | 0.300 | 1.761 | 2.213 | 2.254 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | ACORN-1 | 0.381 | 0.000 | 1.886 | 9.886 | 14.708 |
| `year_2004_2008_whale` | whale | 0.3010 | 0.094 | ACORN-gamma | 0.994 | 0.900 | 1.051 | 5.332 | 7.120 |

