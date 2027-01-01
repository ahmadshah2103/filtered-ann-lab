"""Anchor Atlas: coarse k-means plus per-cluster Roaring bitmaps (arXiv:2604.00102)."""

from __future__ import annotations

import numpy as np
from pyroaring import BitMap

from filtered_ann_lab.index.kernels import batch_l2sq
from filtered_ann_lab.index.kmeans import default_atlas_k, kmeans
from filtered_ann_lab.workloads.predicates import bitmap_to_ids, roaring_nbytes


class AnchorAtlas:
    """Lightweight fiber-present teleportation atlas.

    Stores K centroids, contiguous member ID lists, and a Roaring bitmap B_i per
    cluster so empty adversarial pockets skip in O(1) via
    ``B_i.intersection_cardinality(A) == 0``.
    """

    def __init__(
        self,
        vectors: np.ndarray,
        *,
        k: int | None = None,
        seed: int = 0,
        n_iter: int = 8,
    ) -> None:
        self.vectors = np.ascontiguousarray(vectors, dtype=np.float32)
        self.n, self.dim = self.vectors.shape
        self.k = int(k if k is not None else default_atlas_k(self.n))
        self.k = int(min(max(self.k, 1), self.n))
        centroids, assignment = kmeans(self.vectors, self.k, n_iter=n_iter, seed=seed)
        self.centroids = centroids
        self.centroid_norms = np.einsum("ij,ij->i", self.centroids, self.centroids)
        self.bitmaps: list[BitMap] = []
        for cluster in range(self.k):
            ids = np.flatnonzero(assignment == cluster).astype(np.int32)
            self.bitmaps.append(BitMap(ids.tolist()) if ids.size else BitMap())
        # Assignment and member arrays are rebuildable from B_i; drop them to
        # keep the atlas near the 0.01×–0.03× graph-RAM budget.
        self.teleport_calls = 0
        self.last_empty_skips = 0
        self.last_nonempty_probes = 0
        self.last_centroid_evals = 0

    def reset_query_stats(self) -> None:
        self.last_empty_skips = 0
        self.last_nonempty_probes = 0
        self.last_centroid_evals = 0

    def nbytes(self) -> int:
        total = int(self.centroids.nbytes + self.centroid_norms.nbytes)
        for bitmap in self.bitmaps:
            total += roaring_nbytes(bitmap)
        return total

    @property
    def members(self) -> list[np.ndarray]:
        return [bitmap_to_ids(bitmap) for bitmap in self.bitmaps]

    def cluster_cardinality(self, cluster: int) -> int:
        return int(len(self.bitmaps[int(cluster)]))

    def intersection_cardinality(self, cluster: int, match_bitmap: BitMap) -> int:
        return int(self.bitmaps[int(cluster)].intersection_cardinality(match_bitmap))

    def passing_ids(self, cluster: int, match_bitmap: BitMap) -> np.ndarray:
        hit = self.bitmaps[int(cluster)].intersection(match_bitmap)
        return bitmap_to_ids(hit)

    def centroid_distances(self, query: np.ndarray) -> np.ndarray:
        """One vectorized query-to-centroid matmul."""
        q = np.asarray(query, dtype=np.float32)
        q_norm = float(np.dot(q, q))
        dots = self.centroids @ q
        dist = self.centroid_norms + q_norm - 2.0 * dots
        self.last_centroid_evals = int(self.k)
        return np.maximum(dist, 0.0)

    def teleport_seeds(
        self,
        query: np.ndarray,
        match_bitmap: BitMap,
        *,
        n_clusters: int = 8,
        per_cluster: int = 4,
        max_seeds: int = 16,
    ) -> np.ndarray:
        """Seed layer-0 with passing nodes from the nearest non-empty clusters."""
        self.teleport_calls += 1
        self.reset_query_stats()
        dist = self.centroid_distances(query)
        order = np.argsort(dist, kind="mergesort")
        collected: list[np.ndarray] = []
        taken_clusters = 0
        for cluster in order.tolist():
            card = self.intersection_cardinality(cluster, match_bitmap)
            if card == 0:
                self.last_empty_skips += 1
                continue
            ids = self.passing_ids(cluster, match_bitmap)
            if ids.size == 0:
                self.last_empty_skips += 1
                continue
            self.last_nonempty_probes += 1
            scored = batch_l2sq(self.vectors, ids, query)
            take = min(int(per_cluster), int(ids.size))
            if take < ids.size:
                part = np.argpartition(scored, take - 1)[:take]
            else:
                part = np.arange(ids.size)
            chosen = ids[part[np.argsort(scored[part], kind="mergesort")]]
            collected.append(chosen.astype(np.int32, copy=False))
            taken_clusters += 1
            if taken_clusters >= int(n_clusters):
                break
            if sum(int(c.size) for c in collected) >= int(max_seeds):
                break
        if not collected:
            return np.empty(0, dtype=np.int32)
        seeds = np.unique(np.concatenate(collected))
        if seeds.size > max_seeds:
            scored = batch_l2sq(self.vectors, seeds, query)
            part = np.argpartition(scored, max_seeds - 1)[:max_seeds]
            seeds = seeds[part[np.argsort(scored[part], kind="mergesort")]]
        return seeds.astype(np.int32, copy=False)
