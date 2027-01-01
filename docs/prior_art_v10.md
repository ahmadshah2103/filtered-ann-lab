# Prior art verified before v10 (`MaskSwitched-IVF`)

This note records the sources checked **before** implementing v10, so later claims stay inside what those sources actually do. Verification date: 2027-01-01. Live pages were fetched; titles, venues, and URLs below are the verified ones.

## Verified sources

| Work | Verified identifier | What it actually contributes | What it does **not** do |
|---|---|---|---|
| FAISS `IndexIVFFastScan` | [faiss/IndexIVFFastScan.cpp](https://github.com/facebookresearch/faiss/blob/main/faiss/IndexIVFFastScan.cpp); Faiss library paper [arXiv:2401.08281](https://arxiv.org/abs/2401.08281) | IVF + 32-vector FastScan (`bbs = 32`). Filtered search accepts an `IDSelector` and drops non-members in the result handler. | Does not skip empty inverted lists from a contiguous match bitmask before SIMD scoring. Selector checks happen after, or independently of, packed-block scoring. `nprobe` stays a caller knob. |
| PredicatePQ | EDBT 2027, [openproceedings.org/2027/conf/edbt/paper-70.pdf](https://openproceedings.org/2027/conf/edbt/paper-70.pdf), DOI `10.48786/edbt.2027.17` | Disk-resident hybrid retrieval. IVF clusters are the shared unit for predicate evaluation, PQ scoring, and SSD refinement. `ClusterReduce` regroups sparse predicate hits into cluster-local batches. Adaptive pre/post-filter planning. | Targets CPU–SSD execution regularity, not in-memory AVX2 SQ4 FastScan occupancy. Does not switch a 32-wide `vpshufb` kernel to a `tzcnt` sparse kernel from per-cluster density. |
| CLIP | Song, Lu, Zhang, Xu, [arXiv:2606.29968](https://arxiv.org/abs/2606.29968) (Jun 2026) | Unfiltered IVF pruning from cosine-law distance lower bounds, inter-cluster and intra-cluster. | No metadata predicate, no FastScan mask, no yield budget over surviving filtered candidates. |
| RaBitQ | Gao & Long, SIGMOD 2024, [arXiv:2405.12497](https://arxiv.org/abs/2405.12497) | 1-bit randomized quantization with a theoretical error bound; FastScan-style SIMD. Unfiltered ANN. | No predicate filter. |
| Extended RaBitQ | Gao, Gou, Xu, Yang, Long, Wong, [arXiv:2409.09913](https://arxiv.org/abs/2409.09913); later SIGMOD 2025 | Multi-bit extension of RaBitQ with asymptotic space/error optimality. Unfiltered ANN. | No predicate filter. |
| RaBitQ-SSD | Xu et al., [arXiv:2610.02652](https://arxiv.org/abs/2610.02652) (Oct 2026) | IVF-RaBitQ on SSD: Split-RaBitQ DRAM prefix codes, candidate pruning, pipelined I/O. | Storage-resident unfiltered/quantized search, not in-memory filtered FastScan occupancy. |
| HIG | Zhang et al., [arXiv:2612.37231](https://arxiv.org/abs/2612.37231) (Dec 2026) | Two-level IVF plus a portal centroid graph for **range-filtered** search under updates. | Range predicates, not arbitrary Roaring equality/range/compound filters. No 32-wide occupancy switch. |
| IVF² | Landrum, Dobson Manohar, Karjikar, Dhulipala, *IVF² Index: Fusing Classic and Spatial Inverted Indices for Fast Filtered ANNS*, **1st Workshop on Vector Databases at ICML 2025** (VecDB 2025), [OpenReview kXw8E3xT7O](https://openreview.net/forum?id=kXw8E3xT7O) | Label-centric filtered ANNS for the NeurIPS’23 BigANN filter track (binary labels, AND queries). Fuses classic inverted indexes with spatial IVF lists. | **Not an ICML 2025 main-conference paper.** Optimized for binary label intersection, not general Roaring predicates. Does not address FastScan 32-lane occupancy. |
| ACORN | Patel, Kraft, Guestrin, Zaharia, SIGMOD 2024, [arXiv:2403.04871](https://arxiv.org/abs/2403.04871) | Predicate-agnostic HNSW variants (ACORN-γ, ACORN-1). | Graph index. No IVF FastScan kernel. |
| turbovec | RyanCodrai/turbovec, 2026; issue [#30](https://github.com/RyanCodrai/turbovec/issues/30) and follow-up block-skip commit | Allowlist/mask search over a FastScan-style packed layout. **Block-level early exit**: if a 32-vector block has no allowed slot, skip SIMD scoring for that block. Issue text also proposed a scalar path for very selective allowlists; the landed change documented in #30 is the 32-vector block skip. | Still scores a partially occupied 32-vector block. No IVF cluster reorder, no per-cluster density switch to `tzcnt`, no yield-budgeted `nprobe`. |

v4 of this lab already measured `BitmapPrunedIVF-RaBitQ` (per-cluster Roaring intersection, empty-cluster skip, RaBitQ). That is **internal prior art**, not a new v10 invention. v10 has to beat compiled scans, not merely restate empty-cluster skipping.

## The two failures v10 is aimed at

**FastScan 32-wide block-occupancy collapse.** A packed FastScan block scores 32 lanes together. If a filter keeps a random subset of density `s`, the expected occupied-lane fraction is `s`, and the probability that a block is non-empty is `1 - (1-s)^32`. At `s = 1%`, about 27.5% of blocks are non-empty, but those blocks still run 32-wide SIMD for roughly 0.32 expected survivors. turbovec’s block skip removes the empty 72.5%; it does not remove the wasted lanes inside occupied blocks. At 1%–15% arbitrary selectivity that leftover waste is the occupancy collapse.

**Adversarial fixed-`nprobe` starvation.** Ranking IVF lists by query-to-centroid distance and then probing a constant `nprobe` fails when the predicate is anti-correlated with the query neighborhood: the nearest lists can contain zero surviving IDs. A fixed probe count then returns too few candidates, or the caller raises `nprobe` globally and pays for easy queries.

## Exact novel contribution claimed for v10

`MaskSwitched-IVF` is a **graph-free** IVF-SQ4 index that combines four mechanisms in one compiled query path:

1. **O(1) bitmask-sliced empty-cluster skip.** Vectors are stored in cluster order, so cluster `c` occupies a contiguous ID range `[offset[c], offset[c+1])`. After the query match mask is remapped into that order, surviving count `k_c` is a `popcount` over the cluster’s contiguous bitmask slice. Empty clusters (`k_c == 0`) are skipped without touching SQ4 codes.
2. **Yield-budgeted adaptive probing.** Clusters are visited in query-to-centroid order. Empty clusters are free. Probing continues until the accumulated surviving-candidate count reaches a calibrated budget `B`, so adversarial filters automatically raise effective `nprobe`.
3. **Per-cluster density-switched SIMD kernel.** Let `s_c = k_c / m_c`. If `s_c >= θ` (default `θ = 0.125`, at least 4 of 32 lanes), score the cluster’s packed 32-vector SQ4 blocks with AVX2 `_mm256_shuffle_epi8` FastScan and keep only masked lanes. If `0 < s_c < θ`, skip packed blocks and iterate only the `k_c` set bits with `__builtin_ctzll`, scoring those vectors with a compact SQ4 kernel.
4. **Exact FP32 rerank** of the top-`R` SQ4 shortlist, with `R` chosen to hold Recall@10 in the 0.98–0.99 band.

The novelty is the **combination** of contiguous bitmask slicing, yield-budgeted probing, and density-switched FastScan/`tzcnt` scoring on SQ4 codes. Empty-list skipping, IVF, FastScan, SQ4, and FP32 rerank are prior art on their own.

## Claims this lab will not make unless the v10 archive supports them

- That IVF, bitmap filtering, FastScan, or SQ4 are new.
- That IVF² is an ICML 2025 main-conference paper.
- That `MaskSwitched-IVF` is 2×–5× faster than compiled `ExactSIMD` at 1M, or that density switching beats always-FastScan at 1%–5%, unless the measured tables show it.
- That a graph-free index wins every cell of the general-predicate grid.
