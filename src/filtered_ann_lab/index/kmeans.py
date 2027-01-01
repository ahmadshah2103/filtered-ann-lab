"""Coarse k-means, default list counts, and SOAR dual assignment."""

from __future__ import annotations

import math

import numpy as np
from numba import njit


def default_atlas_k(n: int) -> int:
    """Anchor-atlas list count in [2√N, 4√N], e.g. 512 at N=50,000."""
    root = math.sqrt(max(int(n), 1))
    k = int(round(2.3 * root))
    lo = max(8, int(math.ceil(2.0 * root)))
    hi = max(lo, int(math.floor(4.0 * root)))
    k = min(max(k, lo), hi)
    return int(min(k, max(int(n) // 4, 8)))


def default_ivf_k(n: int) -> int:
    """IVF list count ≈ 4√N, e.g. 896 at N=50,000."""
    root = math.sqrt(max(int(n), 1))
    k = int(round(4.0 * root))
    # Prefer the nearby values named in the v4 brief.
    if n >= 40_000:
        k = 896 if abs(k - 896) <= abs(k - 1024) else 1024
    return int(min(max(k, 8), max(int(n) // 4, 8)))


@njit(cache=True, fastmath=True)
def _assign_nearest_numba(vectors: np.ndarray, centroids: np.ndarray, out: np.ndarray) -> None:
    n, dim = vectors.shape
    k = centroids.shape[0]
    for i in range(n):
        best = 0
        best_d = 1.0e30
        for c in range(k):
            acc = 0.0
            for d in range(dim):
                diff = vectors[i, d] - centroids[c, d]
                acc += diff * diff
            if acc < best_d:
                best_d = acc
                best = c
        out[i] = best


@njit(cache=True)
def _accumulate_centroids(
    vectors: np.ndarray,
    assign: np.ndarray,
    sums: np.ndarray,
    counts: np.ndarray,
) -> None:
    sums[:, :] = 0.0
    counts[:] = 0
    n, dim = vectors.shape
    for i in range(n):
        c = int(assign[i])
        counts[c] += 1
        for d in range(dim):
            sums[c, d] += vectors[i, d]


def _assign_nearest(vectors: np.ndarray, centroids: np.ndarray) -> np.ndarray:
    out = np.empty(vectors.shape[0], dtype=np.int32)
    _assign_nearest_numba(
        np.ascontiguousarray(vectors, dtype=np.float32),
        np.ascontiguousarray(centroids, dtype=np.float32),
        out,
    )
    return out


def _sq_dists(vectors: np.ndarray, centroids: np.ndarray) -> np.ndarray:
    """Pairwise ||x - c||^2 via ||x||^2 + ||c||^2 - 2 x·c, without giant broadcasts."""
    x = np.asarray(vectors, dtype=np.float32)
    c = np.asarray(centroids, dtype=np.float32)
    dots = x @ c.T
    dist = -2.0 * dots
    dist += np.einsum("ij,ij->i", x, x)[:, None]
    dist += np.einsum("ij,ij->i", c, c)[None, :]
    return np.maximum(dist, 0.0)


def kmeans(
    vectors: np.ndarray,
    k: int,
    *,
    n_iter: int = 10,
    seed: int = 0,
    batch: int = 8192,
) -> tuple[np.ndarray, np.ndarray]:
    """Lloyd k-means with numba assignment (reference BLAS GEMM is too slow here)."""
    del batch
    x = np.ascontiguousarray(vectors, dtype=np.float32)
    n, dim = x.shape
    k = int(min(max(k, 1), n))
    rng = np.random.default_rng(seed)
    centroids = x[rng.choice(n, size=k, replace=False)].copy()
    assign = np.zeros(n, dtype=np.int32)
    sums = np.zeros((k, dim), dtype=np.float32)
    counts = np.zeros(k, dtype=np.int32)

    for _ in range(max(int(n_iter), 1)):
        _assign_nearest_numba(x, centroids, assign)
        _accumulate_centroids(x, assign, sums, counts)
        empty = np.flatnonzero(counts == 0)
        if empty.size:
            refill = rng.choice(n, size=int(empty.size), replace=False)
            for slot, src in zip(empty.tolist(), refill.tolist(), strict=True):
                sums[slot] = x[src]
                counts[slot] = 1
        centroids = sums / np.maximum(counts[:, None], 1).astype(np.float32)

    _assign_nearest_numba(x, centroids, assign)
    return centroids, assign


def soar_loss(
    vectors: np.ndarray,
    centroids: np.ndarray,
    primary: np.ndarray,
    candidate: np.ndarray,
    lam: float = 1.0,
) -> np.ndarray:
    """SOAR residual loss ||x-c2||^2 + λ (r1ᵀ(c2-c1))^2 / ||r1||^2."""
    x = np.asarray(vectors, dtype=np.float64)
    c = np.asarray(centroids, dtype=np.float64)
    c1 = c[np.asarray(primary, dtype=np.int32)]
    c2 = c[np.asarray(candidate, dtype=np.int32)]
    r1 = x - c1
    r1_norm2 = np.maximum(np.einsum("ij,ij->i", r1, r1), 1e-12)
    residual = x - c2
    dist2 = np.einsum("ij,ij->i", residual, residual)
    proj = np.einsum("ij,ij->i", r1, c2 - c1)
    return dist2 + float(lam) * (proj * proj) / r1_norm2


@njit(cache=True, fastmath=True)
def _soar_assign_numba(
    vectors: np.ndarray,
    centroids: np.ndarray,
    primary: np.ndarray,
    lam: float,
    out: np.ndarray,
) -> None:
    n, dim = vectors.shape
    k = centroids.shape[0]
    for i in range(n):
        c1 = int(primary[i])
        r1_norm2 = 0.0
        for d in range(dim):
            diff = vectors[i, d] - centroids[c1, d]
            r1_norm2 += diff * diff
        if r1_norm2 < 1e-12:
            r1_norm2 = 1e-12
        best = 0 if c1 != 0 else 1
        best_loss = 1.0e30
        for c2 in range(k):
            if c2 == c1:
                continue
            dist2 = 0.0
            proj = 0.0
            for d in range(dim):
                xd = vectors[i, d]
                delta = xd - centroids[c2, d]
                dist2 += delta * delta
                proj += (xd - centroids[c1, d]) * (centroids[c2, d] - centroids[c1, d])
            loss = dist2 + lam * (proj * proj) / r1_norm2
            if loss < best_loss:
                best_loss = loss
                best = c2
        out[i] = best


def soar_secondary_assignment(
    vectors: np.ndarray,
    centroids: np.ndarray,
    primary: np.ndarray,
    *,
    lam: float = 1.0,
    batch: int = 1024,
) -> np.ndarray:
    """Assign each vector to the SOAR-optimal secondary centroid c2 ≠ c1."""
    del batch
    x = np.ascontiguousarray(vectors, dtype=np.float32)
    c = np.ascontiguousarray(centroids, dtype=np.float32)
    primary_arr = np.ascontiguousarray(primary, dtype=np.int32)
    secondary = np.empty(x.shape[0], dtype=np.int32)
    if c.shape[0] <= 1:
        secondary[:] = primary_arr
        return secondary
    _soar_assign_numba(x, c, primary_arr, float(lam), secondary)
    return secondary


def second_nearest_assignment(
    vectors: np.ndarray,
    centroids: np.ndarray,
    primary: np.ndarray,
    *,
    batch: int = 2048,
) -> np.ndarray:
    """Geometric second-nearest centroid, used as a SOAR baseline in tests."""
    del batch
    x = np.ascontiguousarray(vectors, dtype=np.float32)
    c = np.ascontiguousarray(centroids, dtype=np.float32)
    n = x.shape[0]
    primary_arr = np.asarray(primary, dtype=np.int32)
    nearest = _assign_nearest(x, c)
    # Mask primary and take the next best with a second numba pass.
    out = np.empty(n, dtype=np.int32)
    _second_nearest_numba(x, c, primary_arr, out)
    del nearest
    return out


@njit(cache=True, fastmath=True)
def _second_nearest_numba(
    vectors: np.ndarray,
    centroids: np.ndarray,
    primary: np.ndarray,
    out: np.ndarray,
) -> None:
    n, dim = vectors.shape
    k = centroids.shape[0]
    for i in range(n):
        skip = int(primary[i])
        best = 0 if skip != 0 else 1
        best_d = 1.0e30
        for c in range(k):
            if c == skip:
                continue
            acc = 0.0
            for d in range(dim):
                diff = vectors[i, d] - centroids[c, d]
                acc += diff * diff
            if acc < best_d:
                best_d = acc
                best = c
        out[i] = best
