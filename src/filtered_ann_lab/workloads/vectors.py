"""Clustered unit-normalized synthetic vectors."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass
class ClusteredDataset:
    vectors: np.ndarray
    queries: np.ndarray
    labels: np.ndarray
    query_labels: np.ndarray
    centers: np.ndarray
    n_clusters: int
    seed: int

    @property
    def n(self) -> int:
        return int(self.vectors.shape[0])

    @property
    def dim(self) -> int:
        return int(self.vectors.shape[1])


def _l2_normalize(x: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(x, axis=1, keepdims=True)
    norms = np.maximum(norms, 1e-12)
    return (x / norms).astype(np.float32)


def generate_clustered_dataset(
    n_vectors: int = 50_000,
    dim: int = 384,
    n_queries: int = 50,
    n_clusters: int | None = None,
    cluster_std: float | None = None,
    seed: int = 0,
) -> ClusteredDataset:
    """Isotropic Gaussian clusters on the unit sphere.

    Per-dimension noise is scaled by ``sqrt(128 / dim)`` so the L2 cluster
    radius stays comparable to the 128-d v1 generator when dimension grows.
    """
    if n_vectors < 10:
        raise ValueError("n_vectors must be >= 10")
    rng = np.random.default_rng(seed)
    if cluster_std is None:
        cluster_std = 0.18 * math.sqrt(128.0 / float(max(dim, 1)))
    if n_clusters is None:
        n_clusters = int(max(8, min(256, round(np.sqrt(n_vectors)))))
    centers = _l2_normalize(rng.normal(size=(n_clusters, dim)).astype(np.float32))
    labels = rng.integers(0, n_clusters, size=n_vectors, dtype=np.int32)
    noise = rng.normal(scale=cluster_std, size=(n_vectors, dim)).astype(np.float32)
    vectors = _l2_normalize(centers[labels] + noise)

    query_labels = rng.integers(0, n_clusters, size=n_queries, dtype=np.int32)
    q_noise = rng.normal(scale=cluster_std, size=(n_queries, dim)).astype(np.float32)
    queries = _l2_normalize(centers[query_labels] + q_noise)
    return ClusteredDataset(
        vectors=vectors,
        queries=queries,
        labels=labels,
        query_labels=query_labels,
        centers=centers,
        n_clusters=n_clusters,
        seed=seed,
    )
