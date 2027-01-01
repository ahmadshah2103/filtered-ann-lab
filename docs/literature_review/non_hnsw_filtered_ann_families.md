# Non-HNSW Mathematical Families & Hybrid Indexing Structures for General Predicate-Filtered ANN (2024–2027)

**Date:** January 1, 2027  
**Scope:** Primary-source literature review and production-engine prior-art audit of non-HNSW mathematical families and hybrid/deformed indexing structures for **General Predicate-Filtered ANN** (arbitrary equality, numeric range, and compound AND/OR predicates; strict **≤1.3× RAM** budget; **zero per-predicate sub-indexes**; including **adversarial anti-correlated 1%–15% selectivity**).

---

## Executive Verdict

Across the 2024–2027 literature and production vector engines, **only one non-HNSW family** stands as a genuinely competitive, general-predicate contender under **≤1.3× RAM** and adversarial anti-correlated 1%–15% selectivity:

1. **Bitmap-Pruned IVF + Multi-Bit Randomized Quantization + Dynamic `nprobe` / Exact Cutover (`BitmapPrunedIVF-RaBitQ`)**, optionally augmented with **SOAR orthogonality-amplified spilling** (`arXiv:2404.00774`). Crucially, **no major production engine (FAISS, Milvus/Knowhere, `rabitq-rs`, LanceDB) currently combines per-cluster Roaring bitmap intersection for `O(1)` empty-cluster skipping with 4-bit Extended RaBitQ and a hard work-budget exact-SIMD cutover.**
2. **Expander / Spectral-Connectivity Graphs for Filtered ANN** remain a **genuine open gap** in 2024–2027 literature — no published paper constructs explicit Ramanujan, spectral-gap, or Cheeger-constant expanders to resist predicate percolation collapse — *however*, pure expanders break metric greedy navigability and cannot alone solve spatially correlated (adversarial anti-correlated) pockets without a coarse geometric atlas.
3. **Trees, Space-Filling Curves (Hilbert/Z-order), LSH, and Metric/Kernel Deformation** are **structural dead ends** under high-D ($d \ge 128\text{–}1536$), arbitrary general predicates, zero per-predicate sub-indexes, and ≤1.3× RAM.
4. A high-leverage **hybrid** insight from 2026 (**Fiber-Navigable Search**, `arXiv:2604.00102`) shows that the exact same lightweight coarse k-means + per-cluster Roaring bitmap atlas used in Contender #1 can also serve as a **fiber-present teleportation atlas** for `CostBoundedAdaptiveHNSW` when local selectivity collapses.

---

## 1. Bitmap-Pruned IVF + Quantization Hybrids

### 1.1 Core Mechanism
In a Voronoi-partitioned Inverted File (IVF) index with $K$ coarse centroids $\{c_1, \dots, c_K\}$ (typically $K \approx 4\sqrt{N}$), each cluster $C_i$ stores its member vector IDs and compact quantized residuals. To support **arbitrary** general predicates (equality, numeric ranges, compound AND/OR) with zero per-predicate sub-indexes:
1. Evaluate the metadata predicate into a compressed **Roaring bitmap** $A \subseteq [N]$.
2. Score centroids $c_i$ against query $q$ (via brute-force SIMD or a tiny HNSW over the $K$ centroids) and iterate clusters in ascending distance order.
3. For each cluster $C_i$, maintain a compact **per-cluster Roaring bitmap** $B_i$ (or sorted ID list). Compute $S_i = B_i \cap A$:
   - If $S_i = \emptyset$, **skip cluster $C_i$ in $O(1)$ bitmap container operations** without touching quantized codes or triggering cache misses.
   - If $S_i \neq \emptyset$, score only the passing vectors in $S_i$ using ultra-compact quantized codes (**Extended RaBitQ** 1-bit/4-bit, **PQ/FastScan**, or **SQ4**), maintaining a top-$R$ rerank heap for exact FP32 refinement.
4. Dynamically advance `nprobe` until either enough passing candidates ($\ge R$) are scored, centroid distance bounds guarantee termination, or a **hard work-budget invariant** (`work <= α · |A|`) triggers an immediate cutover to exact SIMD scan over $A$.

### 1.2 Primary-Source Prior-Art & Production Engine Audit (2024–2027)

| Paper / System | Primary Source | Quantization / Structure | How It Filters | Skips Empty Adversarial Clusters via $B_i \cap A$? | Key Gap vs. Proposed Hybrid |
|---|---|---|---|---|---|
| **RaBitQ** (Gao & Long, SIGMOD 2024) | [arXiv:2405.12497](https://arxiv.org/abs/2405.12497) | 1-bit randomized quantization (32× compression) + IVF + FastScan | Unfiltered ANN | No | Unfiltered; 1-bit accuracy ceiling on distant anti-correlated residuals |
| **Extended RaBitQ** (Gao et al., SIGMOD 2025) | [arXiv:2409.09913](https://arxiv.org/abs/2409.09913) · [RaBitQ-Library](https://github.com/VectorDB-NTU/RaBitQ-Library) | Multi-bit ($1\text{–}9$ bit) asymptotically optimal quantization; 1-bit FastScan filter → ex-code refine | Unfiltered ANN | No | Unfiltered; two-stage 1-bit → ex-code pipeline is ideal base for filtered IVF |
| **SymphonyQG** (Gou et al., SIGMOD 2025) | [arXiv:2411.12229](https://arxiv.org/abs/2411.12229) | **Graph** index + 1-bit RaBitQ + FastScan (1.5–4.5× QPS vs baselines, 3.5–17× vs HNSWlib at 95% recall) | Unfiltered graph ANN | N/A (Graph, not IVF) | Graph topology still subject to predicate percolation collapse |
| **GPU-Native IVF-RaBitQ** (Shi et al., 2026) | [arXiv:2602.23999](https://arxiv.org/abs/2602.23999) | GPU IVF + 1-bit RaBitQ filter + multi-bit ex-code refinement | Unfiltered GPU ANN | No | "Filtering stage" refers to 1-bit distance bound, not metadata predicates |
| **FAISS** (`IndexIVF`, `IndexIVFFastScan`, `IndexIVFRaBitQ`) | [IndexIVF.cpp](https://github.com/facebookresearch/faiss/blob/main/faiss/IndexIVF.cpp) · [IndexIVFFastScan.cpp](https://github.com/facebookresearch/faiss/blob/main/faiss/IndexIVFFastScan.cpp) · [IndexIVFRaBitQ.h](https://github.com/facebookresearch/faiss/blob/main/faiss/IndexIVFRaBitQ.h) | IVF-Flat, IVF-PQ/FastScan, IVF-RaBitQ | `IDSelector` / `IDSelectorBitmap` checked per entry (`is_member`); supports `max_codes` early stop excluding filtered rows | **No** (except `IDSelectorRange` with `assume_sorted`) | Loads full inverted list & runs 32-vector FastScan LUT blocks *before* filtering in result handler; wastes full scan work on empty adversarial clusters |
| **`lqhl/rabitq-rs`** | [DeepWiki: 3.5 Filtered Search](https://deepwiki.com/lqhl/rabitq-rs/3.5-filtered-search) | Rust IVF + Extended RaBitQ + FastScan | `RoaringBitmap::contains(id)` inside `search_cluster_v2_batched` after 1-bit FastScan lower-bound pruning | **No** | Computes 1-bit FastScan on entire 32-vector batches before checking bitmap; empty clusters incur ~100% wasted FastScan work |
| **Milvus / Knowhere** (`IVF_RABITQ`, `IVF_SQ8`, `IVF_FLAT`) | [Milvus IVF_RABITQ](https://milvus.io/docs/ivf-rabitq.md) · [Milvus Filtered Search](https://milvus.io/docs/filtered-search.md) · [arXiv:2602.11443](https://arxiv.org/abs/2602.11443) | IVF + 1–9 bit RaBitQ (2.6.x) / FastScan (3.0.x), SQ8, Flat | Bitset pre-filtering + iterative filtering + hybrid exact fallback | Partial (segment/bitset pruning, not per-cluster Roaring skip + gather-RaBitQ) | Strong recall stability via hybrid exact fallback (`arXiv:2602.11443`), but lacks per-cluster Roaring skip + adaptive sparse/dense FastScan switching |
| **LanceDB** (`IVF_RQ`, `IVF_PQ`, `IVF_HNSW_SQ`) | [LanceDB Vector Indexing](https://docs.lancedb.com/indexing/vector-index) | `IVF_RQ` (RaBitQ ~1/32 raw size), `IVF_PQ`, `IVF_HNSW_SQ` (~1/4 raw size) | Prefilter bitmap/row-ID mask + disk/memory exact fallback (`bypass_vector_index`) | Partial (partition pruning on scalar indexes, not general per-cluster Roaring) | Disk-first columnar layout; brute-force fallback below ~100K rows |
| **CAPS** (Gupta et al., 2023) | [arXiv:2308.15014](https://arxiv.org/abs/2308.15014) | k-means Voronoi partitions + per-cluster attribute-frequency sub-partitioning | Discrete categorical label conjunctions via frequency-ordered sub-partitions | Only for indexed discrete labels | Not general-predicate (cannot handle arbitrary numeric ranges or ad-hoc compound AND/OR without attribute-specific partitioning) |
| **HQANN** (Wu et al., 2022) | [arXiv:2207.07940](https://arxiv.org/abs/2207.07940) | **Proximity graph** with fused vector+attribute distance | Joint attribute+vector distance during graph traversal | N/A (Graph) | Couples fixed attribute schema into graph edges; fails arbitrary predicates |
| **VBASE** (Zhang et al., OSDI 2023) | [USENIX OSDI '23](https://www.usenix.org/conference/osdi23/presentation/zhang-qianxi) · [microsoft/MSVBASE](https://github.com/microsoft/MSVBASE) | IVF / HNSW inside PostgreSQL | *Relaxed monotonicity* streaming iterator (keeps probing until relational predicates satisfied) | No | Eliminates fixed-$k'$ post-filter cliff, but still scans empty clusters in order |
| **Pinecone Serverless** (Ingber & Liberty; Slab Architecture 2025) | [Pinecone Research](https://www.pinecone.io/research/accurate-and-efficient-metadata-filtering-in-pinecones-serverless-vector-database/) · [Slab Architecture](https://www.pinecone.io/learn/slab-architecture/) | Immutable LSM vector slabs in object storage + stateless executors | Integrates ad-hoc & pre-computed filter representations into slab retrieval path | Slab-level metadata filtering | Cloud/object-storage LSM architecture, not single-node ≤1.3× RAM in-memory index |
| **Qdrant** | [Qdrant Filtering Docs](https://qdrant.tech/documentation/search-patterns/vector-search-filtering/) | **Filterable HNSW** + payload indexes + cardinality-based exact fallback | Payload index + HNSW inline / exact scan cutover | N/A (No IVF) | Graph-based; relies on payload sub-links / exact fallback |
| **Vespa** | [Vespa Blog (Sep 2025)](https://blog.vespa.ai/additions-to-hnsw/) | **HNSW only** (ACORN-1 + adaptive beam search) + pre-filter exact | Cardinality-switched pre-filter exact vs. HNSW/ACORN-1 | N/A (No IVF) | No IVF index |
| **ScaNN / SOAR** (Sun et al., NeurIPS 2023 / 2024) | [arXiv:2404.00774](https://arxiv.org/abs/2404.00774) · [Google Research Blog](https://research.google/blog/soar-new-algorithms-for-even-faster-vector-search-with-scann/) | IVF + **Spilling with Orthogonality-Amplified Residuals** (dual cluster assignment) + Anisotropic PQ | Unfiltered ANN | No | Unfiltered, *but* SOAR's orthogonal spilling directly fixes IVF's Voronoi boundary error |
| **SPANN / SPFresh** (Chen et al., 2021; Xu et al., SOSP 2023) | [arXiv:2111.08566](https://ar5iv.labs.arxiv.org/html/2111.08566) · [SPFresh](https://www.microsoft.com/en-us/research/publication/spfresh-incremental-in-place-update-for-billion-scale-vector-search/) | Disk-based balanced IVF + SPTAG centroid index + in-place updates | Primarily unfiltered billion-scale SSD | No | Designed for SSD posting-list balance, not in-memory bitmap-pruned anti-correlated filtering |
| **CLIP** (Song et al., Jun 2026) & **HIG** (Zhang et al., Dec 2026) | [arXiv:2606.29968](https://arxiv.org/abs/2606.29968) · [arXiv:2612.37231](https://arxiv.org/abs/2612.37231) | CLIP: cosine-law inverted-list pruning; HIG: 2-level IVF + portal centroid graph | CLIP: unfiltered IVF; HIG: range-filtered dynamic IVF | No (range-specific in HIG) | Confirms active 2026 revival of IVF pruning & hierarchical IVF |

### 1.3 Head-to-Head vs. Graph Methods on Adversarial Anti-Correlated 1%–15% Selectivity
Recent empirical studies directly validate the structural divergence between IVF and HNSW under low selectivity and negative query-filter correlation:
- **Amanbayev, Tsan, Dang, & Rusu (Feb 2026, [arXiv:2602.11443](https://arxiv.org/abs/2602.11443))** evaluate FAISS, Milvus, and pgvector on `MoReVec` (768-d embeddings + relational schema) and introduce the **Global-Local Selectivity (GLS) correlation** $\rho_q \in [-1, 1]$. They demonstrate two decisive phenomena:
  1. **IVFFlat outperforms HNSW at low selectivity** (Section 7.2.5): HNSW suffers premature termination when sparse valid neighbors force long-range traversals across invalid regions, whereas IVF's partition-pruning avoids graph disconnection.
  2. **Negative GLS ($\rho_q < -0.3$, anti-correlated)** pushes valid neighbors to the periphery of the query's natural neighborhood, sharply degrading recall across *both* graph and partition methods if `nprobe` or `efSearch` is fixed (Section 7.2.6).
- **Li et al. (SIGMOD 2026, [arXiv:2508.16263](https://arxiv.org/abs/2508.16263))** and **Shi et al. (Sep 2025, [arXiv:2509.07789](https://arxiv.org/abs/2509.07789))** independently confirm that graph methods suffer structural degradation at low selectivity while partition methods maintain predictable, topology-free scaling.

**Where Bitmap-Pruned IVF-RaBitQ Wins vs. HNSW (`ACORN-1`, `RACORN-1`, `SIEVE`, `NaviX`, `EMA`):**
1. **Zero graph-percolation collapse:** No predicate deletion can disconnect Voronoi clusters from the centroid table; every non-empty cluster is reachable in 1 hop from centroid ranking.
2. **$O(1)$ skipping of empty adversarial pockets:** When the query lands inside an adversarial anti-correlated region where the nearest 50–200 clusters have $|C_i \cap A| = 0$, intersecting $B_i \cap A$ skips them in microseconds without touching a single quantized vector code (unlike HNSW, which must burn hops/distance evals traversing dead neighborhoods, and unlike FAISS/`rabitq-rs`, which run FastScan over empty clusters).
3. **Predictable memory & zero per-predicate overhead:** 4-bit Extended RaBitQ codes ($0.5d$ bytes/vec) + IVF posting lists + per-cluster Roaring bitmaps sit at **~1.15×–1.18× RAM** (with FP32 vectors resident for exact rerank), beating ACORN-1/RACORN's graph-degree overhead and SIEVE's multi-index RAM blow-up.

**Where Bitmap-Pruned IVF-RaBitQ Still Collapses:**
1. **Voronoi boundary error & `nprobe → nlist` tax under anti-correlation:** In high-D, distant anti-correlated passing vectors often lie near Voronoi cell boundaries; achieving $\ge 0.95$ Recall@10 can force `nprobe` to grow to 20%–50%+ of `nlist`, paying centroid-scoring + scattered list-probe overhead that loses to a single contiguous exact SIMD scan over $A$. *(Mitigation: hard work-budget cutover + SOAR orthogonal spilling.)*
2. **FastScan SIMD batch fragmentation:** FastScan packs 32 vectors into interleaved SIMD blocks (`bbs = 32`). When $|C_i \cap A| / |C_i| \in [1\%, 5\%]$, passing offsets are sparse within a cluster: either you waste 95% of FastScan LUT work on failing vectors, or you abandon FastScan for scalar/gather RaBitQ evaluation. *(Mitigation: density-adaptive cluster scanner — FastScan when local cluster density $|C_i \cap A|/|C_i| > \tau_{\text{fs}} \approx 15\%$, direct gather-RaBitQ over the sparse offsets in $B_i \cap A$ otherwise!)*
3. **Quantization error inflation on distant residuals:** RaBitQ quantizes residuals $x - c_i$ relative to centroid $c_i$. Under anti-correlated queries where $\|q - c_i\|$ is large relative to $\|x - c_i\|$, 1-bit RaBitQ's variance grows, requiring **4-bit Extended RaBitQ** plus a wider exact FP32 rerank pool $R$ to hold $\ge 0.95$ Recall@10.

---

## 2. Expander / Spectral-Connectivity Graphs for Filtered ANN

### 2.1 Strict Prior-Art Verdict: Genuine Open Gap (with a Critical Geometric Caveat)
A thorough search across 2024–2027 SIGMOD, VLDB, ICLR, NeurIPS, ICML, and arXiv confirms: **no published paper or production engine replaces or augments HNSW/Vamana's RNG pruning with explicit Ramanujan, spectral-gap ($\lambda_2$), or Cheeger-constant ($h(G)$) expander edges specifically to resist percolation collapse under predicate node deletion in filtered ANN.**

### 2.2 Exact Taxonomy of Related 2024–2027 Work
It is essential to distinguish three distinct categories so we do not conflate them:

1. **Diagnosing RNG Pruning's Percolation / Connectivity Failure:**
   - **Li et al. (SIGMOD 2026, [arXiv:2508.16263](https://arxiv.org/abs/2508.16263)):** Component-level ablation proves that **Relative Neighbor Graph (RNG) pruning breaks down at low selectivity**, and that bypassing HNSW's multi-layer hierarchy by increasing bottom-layer entry points improves filtered performance across all selectivities.
   - **Munyampirwa, Lakshman, & Coleman (2024/2025, [arXiv:2412.01940](https://arxiv.org/abs/2412.01940)):** *"Down with the Hierarchy: The 'H' in HNSW Stands for 'Hubs'"* — shows HNSW's hierarchy is largely replaceable by flat-graph hub connectivity in high-D.
   - **Dang (Mar 2026, [arXiv:2604.00102](https://arxiv.org/abs/2604.00102)):** *"Fiber-Navigable Search: A Geometric Approach to Filtered ANN"* — models the filtered subgraph as a **fiber** and classifies search stalls into **topological cuts**, **geometric folds**, and **genuine basins**. Rather than adding expander edges, it resolves all three regimes by **restarting the walk in a fiber-present cluster** via a lightweight coarse k-means **anchor atlas**.

2. **Relaxed Pruning, Transient Bridges, Random Walks, & Graph Spanners (Not Spectral Expanders):**
   - **ACORN-$\gamma$ / ACORN-1** (Patel et al., SIGMOD 2024) & **RACORN** ([arXiv:2607.00768](https://arxiv.org/abs/2607.00768)): Relax RNG pruning or construct stride-sampled 2-hop transient bridges at query time.
   - **FAVOR** (Song et al., May 2026, [arXiv:2605.07770](https://arxiv.org/abs/2605.07770)): Selectivity-aware exclusion distances for filter-agnostic graph traversal.
   - **Mishra, Naamad, Wagner, & Zhang (ICLR 2026, [arXiv:2512.18060](https://arxiv.org/abs/2512.18060)):** *"Graph-based Nearest Neighbors with Dynamic Updates via Random Walks"* — studies randomized graph repair under deletions. Notably, their Nov 2026 v2 revision **withdrew the claim that linearly many patch edges suffice**, proving worst-case deletion hitting-time guarantees require clique-sized edge sampling over deleted neighborhoods!
   - **Li et al. (Jul/Nov 2026, [arXiv:2607.02338](https://arxiv.org/abs/2607.02338)):** *"Graph-Based Nearest-Neighbor Search with Recall Guarantees Using Graph Spanners"* (Certify-then-Rectify, unfiltered) — uses geometric spanner properties for recall certification, not spectral expansion for filtered deletion.
   - **Har-Peled, Raichel, & Robson (2025/2026, [arXiv:2509.23966](https://arxiv.org/abs/2509.23966)):** Linear-size directed ANN graph with theoretical $(1+\varepsilon)$-ANN greedy-walk guarantees (unfiltered, fixed $d$).

3. **Explicit Spectral / Ramanujan / Cheeger Expander Constructions for Filtered ANN:**
   - **None found** in 2024–2027 peer-reviewed or arXiv literature.

### 2.3 Why Pure Expanders Fail Metric Greedy Routing (and Where an Overlay Breaks)
- A $d$-regular Ramanujan expander maximizes edge expansion (Cheeger constant $h(G) \ge \frac{d - 2\sqrt{d-1}}{2}$), guaranteeing that under **independent random (i.i.d.)** node deletion, a giant connected component survives down to percolation threshold $p_c \approx 1/(d-1)$.
- **Fatal flaw #1 (Navigability vs. Expansion):** Greedy best-first search in $\mathbb{R}^D$ relies on **monotonic metric descent** (RNG/Vamana edges pointing toward closer regions). Pure expander edges are geometrically uncorrelated with $q$: they ensure a short path *exists* ($O(\log N)$ diameter), but greedy routing has no gradient to find it without flooding $O(N)$ nodes.
- **Fatal flaw #2 (Adversarial Anti-Correlation ≠ i.i.d. Percolation):** Under adversarial anti-correlated predicates, deleted nodes are **spatially clustered** around $q$. Even an expander overlay ($M_{\text{geom}}$ RNG edges + $M_{\text{exp}}$ random/expander shortcuts) only lets you jump *out* of an empty pocket to a random distant node — it does not tell you *which* distant pocket contains passing vectors near $q$. By contrast, a **coarse k-means + per-cluster Roaring bitmap anchor atlas** (`arXiv:2604.00102`) teleports directly to the **geometrically closest non-empty fiber cluster** in $O(K)$ time!

---

## 3. Survey of Other Mathematical Families (2024–2027)

Evaluating each family strictly against: **general arbitrary predicates (equality, range, compound AND/OR) + high-D ($d \ge 128\text{–}1536$) + ≤1.3× RAM + zero per-predicate sub-indexes + anti-correlated 1%–15%**.

| Mathematical Family | Key 2024–2027 Papers | Verdict | Why (Structural Mechanics) |
|---|---|---|---|
| **1. Trees** (k-d, Ball, VP, Cover, R-tree, Hierarchical k-means, Attribute+Graph Trees) | **KHI** (Yu et al., Feb 2026, [arXiv:2602.15488](https://arxiv.org/abs/2602.15488)); **HIG** (Zhang et al., Dec 2026, [arXiv:2612.37231](https://arxiv.org/abs/2612.37231)) | **Structural Dead End** | Metric trees (k-d, ball, VP, cover, R-tree) suffer curse-of-dimensionality backtracking ($O(N)$ leaves visited for $d \ge 128$). Attribute-tree + HNSW hybrids (KHI) require per-attribute tree construction, violate zero per-predicate sub-indexes and ≤1.3× RAM, and only cover numeric range predicates. |
| **2. Space-Filling Curves** (Hilbert, Z-order / Morton) | **Hilbert Forest** (Imamura et al., Aug 2025, [arXiv:2508.21682](https://arxiv.org/abs/2508.21682)) | **Structural Dead End** | In $d \ge 128$, 1D Hilbert/Z-order projections lose spatial locality exponentially with $d$, requiring many rotated forests (violating ≤1.3× RAM). Joint vector-attribute SFCs hard-code a fixed schema and fail arbitrary compound AND/OR predicates. |
| **3. Locality-Sensitive Hashing (LSH)** (E2LSH, Cross-Polytope, FALCONN, DET-LSH) | **DET-LSH** (Wei et al., 2024/v2 Feb 2026, [arXiv:2406.10938](https://arxiv.org/abs/2406.10938)) | **Structural Dead End** | Reaching ≥0.95 Recall@10 in high-D requires $L \gg 10$ hash tables (blowing past 1.3× RAM in bucket/ID overhead alone). Under anti-correlated 1%–15%, true passing neighbors are far from $q$, where LSH collision probability decays exponentially. |
| **4. Metric / Kernel Deformation** (Fused distance, geometric transformation, learned filter-aware metrics) | **FCVI** (Heidari & Zhang, aiDM '25, [arXiv:2506.15987](https://arxiv.org/abs/2506.15987)); **Filter-Aware Metrics** (Sutradhar et al., ICML '25 Workshop, [arXiv:2511.04073](https://arxiv.org/abs/2511.04073)); **HQANN** ([arXiv:2207.07940](https://arxiv.org/abs/2207.07940)) | **Structural Dead End** | Baking filter attributes into $\psi(v, f, \alpha)$ or a deformed metric requires knowing the filter schema at index-build time. Cannot serve arbitrary ad-hoc ranges, negation, or compound boolean predicates without rebuilding; distorting geometry collapses recall when filter penalties fight Euclidean distance under anti-correlation. |
| **5. Algebraic / Learned Partitions** (Orthogonal spilling, learned routing, multi-index routers) | **SOAR** ([arXiv:2404.00774](https://arxiv.org/abs/2404.00774)); **LIRA** (WWW 2025, [arXiv:2503.23409](https://arxiv.org/abs/2503.23409)); **PathFinder** (Nov 2025, [arXiv:2511.00995](https://arxiv.org/abs/2511.00995)); **Query-Aware Routing** (Jun 2026, [arXiv:2606.19898](https://arxiv.org/abs/2606.19898)); **BLISS** (KDD 2022) | **Partial — Augmentation Only** | Multi-index routers (PathFinder, `arXiv:2606.19898`) violate ≤1.3× RAM & zero per-predicate sub-indexes. Pure learned partitions (BLISS) degrade under OOD anti-correlated queries. **However, SOAR orthogonal spilling** and **LIRA-style adaptive probing** are directly viable *augmentations* on top of Bitmap-Pruned IVF. |

---

## 4. Top 2 Non-HNSW Contenders for `filtered-ann-lab` v4

To test genuinely orthogonal architectures head-to-head against `CostBoundedAdaptiveHNSW` under ≤1.3× RAM and adversarial anti-correlated 1%–15% selectivity:

### Contender #1 (Primary): `BitmapPrunedIVF-RaBitQ4` (with Density-Adaptive Scanner & Work-Budget Cutover)
- **Architecture:**
  - Coarse k-means IVF with $K \approx 4\sqrt{N}$ centroids (e.g., $K = 4096$ for $N = 1\text{M}$, $d = 768$).
  - **Per-cluster Roaring bitmap $B_i$** (plus contiguous array of local vector IDs) enabling $O(1)$ empty-cluster skipping via `B_i.intersection_cardinality(A) == 0`.
  - **4-bit Extended RaBitQ codes** (1-bit FastScan block + 3-bit ex-code, per `arXiv:2409.09913`) stored per cluster, plus resident FP32 vectors for exact reranking of top-$R$ candidates ($R \approx 4k\text{–}10k$).
  - **Density-Adaptive Cluster Scanner:** If $|C_i \cap A| / |C_i| \ge 0.15$, run 1-bit FastScan + ex-code refinement; if $< 0.15$, gather-evaluate 4-bit RaBitQ *only* on the passing offsets in $C_i \cap A$ (solving FAISS/`rabitq-rs`'s FastScan fragmentation waste!).
  - **Hard Work-Budget Cutover:** Track cumulative centroid + RaBitQ + rerank work; if work exceeds $\alpha \cdot |A|$ (tuned to exact SIMD scan cost), immediately cut over to exact SIMD over $A$.
- **Verified RAM Footprint (for $N = 1\text{M}, d = 768$ FP32 = 3.07 GB raw = $1.00\times$):**
  - Raw FP32 vectors: $3.07\text{ GB}$ ($1.00\times$)
  - 4-bit Extended RaBitQ codes ($0.5d$ bytes + ~16 B constants/vec): $0.40\text{ GB}$ ($0.13\times$)
  - IVF posting IDs ($4\text{ B/vec}$) + per-cluster Roaring bitmaps (~$2\text{–}4\text{ B/vec}$) + centroids ($12\text{ MB}$): $\sim 0.02\text{ GB}$ ($0.01\times$)
  - **Total: ~1.14× RAM** (well inside ≤1.3× RAM, zero per-predicate sub-indexes!).
- **Why Orthogonal to `CostBoundedAdaptiveHNSW`:** Zero graph-percolation collapse, $O(1)$ skipping of empty adversarial pockets, contiguous memory access, and monotonic cluster-order expansion.
- **Concrete Failure Modes to Stress-Test vs. `CostBoundedAdaptiveHNSW`:**
  1. High-D Voronoi boundary error under anti-correlated 1%–5% forcing `nprobe` > 30% of $K$ (triggering exact cutover earlier than HNSW or losing QPS).
  2. Sparse cluster fragmentation ($|C_i \cap A| \in [1, 5]$) where gather-RaBitQ cache misses lose to HNSW's local traversal at 10%–15% uncorrelated selectivity.
  3. 4-bit RaBitQ residual-variance recall ceiling when true passing neighbors are far from $q$.

### Contender #2 (Secondary / Ablation): `SOAR-BitmapIVF-RaBitQ4` (Orthogonality-Amplified Dual Spilling)
- **Architecture:** Identical to Contender #1, but applies **SOAR** (`arXiv:2404.00774`) at build time: each vector $x$ is assigned to its primary centroid $c_1$ AND an orthogonality-amplified secondary centroid $c_2$ that minimizes residual correlation with $x - c_1$. Store 4-bit RaBitQ codes once (or 1-bit per posting + shared 3-bit ex-code) and deduplicate via a small query-local visited bitset.
- **Verified RAM Footprint:** Adds ~$0.04\text{–}0.08\times$ RAM for secondary posting IDs, secondary Roaring bitmaps, and 1-bit secondary codes → **~1.19×–1.24× RAM** (still ≤1.3× RAM!).
- **Why Worth Testing:** Directly attacks Contender #1's #1 failure mode (Voronoi boundary error forcing huge `nprobe` under anti-correlated 1%–15%), testing whether orthogonal spilling cuts required `nprobe` by 2–3× at 0.95+ Recall@10.

*(Bonus Architectural Transfer for `CostBoundedAdaptiveHNSW` v4: Borrow Contender #1's lightweight **coarse k-means + per-cluster Roaring bitmap atlas** (~0.01× RAM) as a **Fiber-Navigable Anchor Atlas** per `arXiv:2604.00102` — when Wald-SPRT detects local selectivity collapse inside HNSW, instead of immediately paying exact SIMD over all of $A$, teleport the HNSW beam directly into the closest cluster $C_i$ with $|C_i \cap A| > 0$!)*

---

## 5. Verified Primary References

1. **RaBitQ:** J. Gao, C. Long. *"RaBitQ: Quantizing High-Dimensional Vectors with a Theoretical Error Bound for Approximate Nearest Neighbor Search."* SIGMOD 2024. https://arxiv.org/abs/2405.12497
2. **Extended RaBitQ:** J. Gao, Y. Gou, Y. Xu, Y. Yang, C. Long, R. C.-W. Wong. *"Practical and Asymptotically Optimal Quantization of High-Dimensional Vectors in Euclidean Space for Approximate Nearest Neighbor Search."* SIGMOD 2025. https://arxiv.org/abs/2409.09913 · https://github.com/VectorDB-NTU/RaBitQ-Library
3. **SymphonyQG:** Y. Gou, J. Gao, Y. Xu, C. Long. *"SymphonyQG: Towards Symphonious Integration of Quantization and Graph for Approximate Nearest Neighbor Search."* SIGMOD 2025. https://arxiv.org/abs/2411.12229
4. **GPU-Native IVF-RaBitQ:** J. Shi, J. Gao, J. Xia, T. B. Fehér, C. Long. *"GPU-Native Approximate Nearest Neighbor Search with IVF-RaBitQ: Fast Index Build and Search."* arXiv, Feb/Aug 2026. https://arxiv.org/abs/2602.23999
5. **SOAR:** P. Sun, D. Simcha, D. Dopson, R. Guo, S. Kumar. *"SOAR: Improved Indexing for Approximate Nearest Neighbor Search."* NeurIPS 2023 / arXiv 2024. https://arxiv.org/abs/2404.00774
6. **Filtered ANN Experimental Study (SIGMOD 2026):** M. Li, X. Yan, B. Lu, Y. Zhang, J. Cheng, C. Ma. *"Attribute Filtering in Approximate Nearest Neighbor Search: An In-depth Experimental Study."* SIGMOD 2026. https://arxiv.org/abs/2508.16263
7. **Unified FANNS Benchmark:** J. Shi, Y. Cai, W. Zheng. *"Filtered Approximate Nearest Neighbor Search: A Unified Benchmark and Systematic Experimental Study."* arXiv, Sep 2025. https://arxiv.org/abs/2509.07789
8. **Vector DB FANNS & GLS Correlation:** A. Amanbayev, B. Tsan, T. Dang, F. Rusu. *"Filtered Approximate Nearest Neighbor Search in Vector Databases: System Design and Performance Analysis."* arXiv, Feb 2026. https://arxiv.org/abs/2602.11443
9. **Fiber-Navigable Search:** T. Dang. *"Fiber-Navigable Search: A Geometric Approach to Filtered ANN."* arXiv, Mar 2026. https://arxiv.org/abs/2604.00102
10. **Dynamic Deletion via Random Walks:** N. Mishra, Y. Naamad, T. Wagner, L. Zhang. *"Graph-based Nearest Neighbors with Dynamic Updates via Random Walks."* ICLR 2026 (v2 Nov 2026). https://arxiv.org/abs/2512.18060
11. **Graph Spanners for HNSW:** M. Li, R. Mittal, S. Rana, S. Shetiya, G. Das, N. Koudas. *"Graph-Based Nearest-Neighbor Search with Recall Guarantees Using Graph Spanners."* arXiv, Jul/Nov 2026. https://arxiv.org/abs/2607.02338
12. **Down with the Hierarchy:** B. Munyampirwa, V. Lakshman, B. Coleman. *"Down with the Hierarchy: The 'H' in HNSW Stands for 'Hubs'."* arXiv, Dec 2024 / Jul 2025. https://arxiv.org/abs/2412.01940
13. **FAVOR:** J. Song, Y. Liu, G. Hu, Z. Xie, M. Yang, B. C. Ooi, K. Zhou. *"FAVOR: Efficient Filter-Agnostic Vector ANNS Based on Selectivity-Aware Exclusion Distances."* arXiv, May 2026. https://arxiv.org/abs/2605.07770
14. **RACORN:** *"RACORN: Robust Predicate-Agnostic Filtered Vector Search under Extreme Selectivity."* arXiv, Jul 2026. https://arxiv.org/html/2607.00768v2
15. **CAPS:** G. Gupta, J. Yi, B. Coleman, C. Luo, V. Lakshman, A. Shrivastava. *"CAPS: A Practical Partition Index for Filtered Similarity Search."* arXiv, Aug 2023. https://arxiv.org/abs/2308.15014
16. **HQANN:** W. Wu, J. He, Y. Qiao, G. Fu, L. Liu, J. Yu. *"HQANN: Efficient and Robust Similarity Search for Hybrid Queries with Structured and Unstructured Constraints."* arXiv, Jul 2022. https://arxiv.org/abs/2207.07940
17. **VBASE:** Q. Zhang et al. *"VBASE: Unifying Online Vector Similarity Search and Relational Queries via Relaxed Monotonicity."* USENIX OSDI 2023. https://www.usenix.org/conference/osdi23/presentation/zhang-qianxi
18. **CLIP (IVF Pruning):** Y. Song, S. Lu, P. Zhang, J. Xu. *"CLIP: Lightweight Cosine-Law-Based Inverted-List Pruning for IVF-Based Vector Search."* arXiv, Jun 2026. https://arxiv.org/abs/2606.29968
19. **HIG (Hierarchical IVF):** S. Zhang, L. Wang, S. Zhang, Y. Shu, Q. Xie, Z. Peng. *"HIG: A Balanced Hierarchical IVF Index for Efficient Range-Filtered Vector Search."* arXiv, Dec 2026. https://arxiv.org/abs/2612.37231
20. **KHI (Multi-Attribute Range):** Y. Yu, D. Cheng, Y. Zhang, L. Qin, W. Zhang, X. Lin. *"Efficient Approximate Nearest Neighbor Search under Multi-Attribute Range Filter."* arXiv, Feb 2026. https://arxiv.org/abs/2602.15488
21. **Hilbert Forest:** Y. Imamura et al. *"Hilbert Forest in the SISAP 2025 Indexing Challenge."* arXiv, Aug 2025. https://arxiv.org/abs/2508.21682
22. **DET-LSH:** J. Wei, B. Peng, X. Lee, T. Palpanas. *"DET-LSH: A Locality-Sensitive Hashing Scheme with Dynamic Encoding Tree for Approximate Nearest Neighbor Search."* arXiv, Jun 2024 / Feb 2026. https://arxiv.org/abs/2406.10938
23. **FCVI:** A. Heidari, W. Zhang. *"Filter-Centric Vector Indexing: Geometric Transformation for Efficient Filtered Vector Search."* aiDM '25 (SIGMOD Workshop). https://arxiv.org/abs/2506.15987
24. **Filter-Aware Distance Metrics:** A. Sutradhar et al. *"Learning Filter-Aware Distance Metrics for Nearest Neighbor Search with Multiple Filters."* ICML 2025 VectorDB Workshop. https://arxiv.org/abs/2511.04073
25. **LIRA:** X. Zeng et al. *"LIRA: A Learning-based Query-aware Partition Framework for Large-scale ANN Search."* WWW 2025. https://arxiv.org/abs/2503.23409
26. **PathFinder:** T. Wu, D. Tang. *"PathFinder: Efficiently Supporting Conjunctions and Disjunctions for Filtered Approximate Nearest Neighbor Search."* arXiv, Nov 2025. https://arxiv.org/abs/2511.00995
27. **Query-Aware Routing:** Q. Xiong, M. Zhang. *"Query-aware Routing for Filtered Approximate Nearest Neighbors Search."* arXiv, Jun 2026. https://arxiv.org/abs/2606.19898
28. **Good Neighbors (Theory):** S. Har-Peled, B. Raichel, E. W. Robson. *"The Road to the Closest Point is Paved by Good Neighbors."* arXiv, Sep 2025 / Dec 2026. https://arxiv.org/abs/2509.23966
29. **Production Docs & Source:**
    - FAISS: https://github.com/facebookresearch/faiss/blob/main/faiss/IndexIVF.cpp · https://github.com/facebookresearch/faiss/blob/main/faiss/IndexIVFFastScan.cpp · https://github.com/facebookresearch/faiss/blob/main/faiss/IndexIVFRaBitQ.h
    - `lqhl/rabitq-rs`: https://deepwiki.com/lqhl/rabitq-rs/3.5-filtered-search
    - Milvus: https://milvus.io/docs/ivf-rabitq.md · https://milvus.io/docs/filtered-search.md
    - LanceDB: https://docs.lancedb.com/indexing/vector-index
    - Pinecone: https://www.pinecone.io/research/accurate-and-efficient-metadata-filtering-in-pinecones-serverless-vector-database/ · https://www.pinecone.io/learn/slab-architecture/
    - Qdrant: https://qdrant.tech/documentation/search-patterns/vector-search-filtering/
    - Vespa: https://blog.vespa.ai/additions-to-hnsw/
