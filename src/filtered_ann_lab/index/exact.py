"""ExactSIMD: vectorized pre-filter scan over predicate-matching offsets (ground truth)."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.index.hnsw import SearchStats


class ExactSIMD:
    """Exact top-k over a predicate match set using a BLAS/NumPy GEMV."""

    name = "ExactSIMD"

    def __init__(self, vectors: np.ndarray) -> None:
        self.vectors = np.ascontiguousarray(vectors, dtype=np.float32)

    def search(
        self,
        query: np.ndarray,
        matching_ids: np.ndarray,
        k: int = 10,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        ids = np.asarray(matching_ids, dtype=np.int32)
        n_auth = int(ids.shape[0])
        if n_auth == 0:
            empty_i = np.empty(0, dtype=np.int32)
            empty_d = np.empty(0, dtype=np.float64)
            return empty_i, empty_d, SearchStats()
        q = np.asarray(query, dtype=np.float32)
        subset = self.vectors[ids]
        # ||v - q||^2 = ||v||^2 + ||q||^2 - 2 v·q. Ranking by -dot is equivalent
        # only if vectors are unit-normalized; we compute exact L2 for safety.
        diff = subset - q
        dists = np.einsum("ij,ij->i", diff, diff)
        kk = min(k, n_auth)
        if kk < n_auth:
            part = np.argpartition(dists, kk - 1)[:kk]
        else:
            part = np.arange(n_auth)
        order = part[np.argsort(dists[part], kind="mergesort")]
        stats = SearchStats(dist_evals=n_auth, hops=0)
        return ids[order].astype(np.int32), dists[order].astype(np.float64), stats

    def score(self, query: np.ndarray, matching_ids: np.ndarray) -> np.ndarray:
        ids = np.asarray(matching_ids, dtype=np.int32)
        if ids.size == 0:
            return np.empty(0, dtype=np.float64)
        q = np.asarray(query, dtype=np.float32)
        subset = self.vectors[ids]
        diff = subset - q
        return np.einsum("ij,ij->i", diff, diff)
