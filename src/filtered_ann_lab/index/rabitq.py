"""1-bit RaBitQ residual codec with random orthogonal rotation."""

from __future__ import annotations

import numpy as np
from numba import njit

from filtered_ann_lab.index.quant import _popcount64, pack_query_signs


@njit(cache=True, fastmath=True)
def _rotate_rows(vectors: np.ndarray, rotation: np.ndarray) -> np.ndarray:
    n, dim = vectors.shape
    out = np.empty((n, dim), dtype=np.float32)
    for i in range(n):
        for j in range(dim):
            acc = 0.0
            for d in range(dim):
                acc += vectors[i, d] * rotation[j, d]
            out[i, j] = acc
    return out


@njit(cache=True, fastmath=True)
def _rotate_vec(vector: np.ndarray, rotation: np.ndarray, out: np.ndarray) -> None:
    dim = vector.shape[0]
    for j in range(dim):
        acc = 0.0
        for d in range(dim):
            acc += vector[d] * rotation[j, d]
        out[j] = acc


def _rotate_vec_alloc(vector: np.ndarray, rotation: np.ndarray) -> np.ndarray:
    out = np.empty(vector.shape[0], dtype=np.float32)
    _rotate_vec(np.ascontiguousarray(vector, dtype=np.float32), rotation, out)
    return out


def random_orthogonal(dim: int, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    gaussian = rng.normal(size=(dim, dim))
    q, r = np.linalg.qr(gaussian)
    signs = np.sign(np.diag(r))
    signs[signs == 0.0] = 1.0
    return np.ascontiguousarray(q * signs, dtype=np.float32)


@njit(cache=True)
def pack_bits_matrix(bits: np.ndarray, out: np.ndarray) -> None:
    n, dim = bits.shape
    n_words = out.shape[1]
    for i in range(n):
        for w in range(n_words):
            word = np.uint64(0)
            base = w * 64
            for b in range(64):
                d = base + b
                if d >= dim:
                    break
                if bits[i, d] != 0:
                    word |= np.uint64(1) << np.uint64(b)
            out[i, w] = word


@njit(cache=True)
def rabitq_ip_scan(
    packed: np.ndarray,
    query_words: np.ndarray,
    ids: np.ndarray,
    n_ids: int,
    dim: int,
    out_ip: np.ndarray,
) -> None:
    """Unnormalized sign inner product: (2 * matches - D) / sqrt(D)."""
    n_words = packed.shape[1]
    scale = 1.0 / np.sqrt(float(dim))
    for t in range(n_ids):
        i = int(ids[t])
        ham = 0
        for w in range(n_words):
            ham += _popcount64(packed[i, w] ^ query_words[w])
        matches = dim - ham
        out_ip[t] = (2.0 * matches - dim) * scale


@njit(cache=True)
def rabitq_l2_scan(
    packed: np.ndarray,
    query_words: np.ndarray,
    ids: np.ndarray,
    n_ids: int,
    dim: int,
    q_norm2: float,
    q_rot_norm: float,
    norms: np.ndarray,
    ip_obar: np.ndarray,
    out_d: np.ndarray,
) -> None:
    n_words = packed.shape[1]
    scale = 1.0 / np.sqrt(float(dim))
    for t in range(n_ids):
        i = int(ids[t])
        ham = 0
        for w in range(n_words):
            ham += _popcount64(packed[i, w] ^ query_words[w])
        ip_sign = (2.0 * (dim - ham) - dim) * scale
        ip = q_rot_norm * ip_sign / max(float(ip_obar[i]), 1e-6)
        r_norm = float(norms[i])
        out_d[t] = q_norm2 + r_norm * r_norm - 2.0 * r_norm * ip


class RaBitQCodec:
    """Centered residual 1-bit RaBitQ codes plus exact residual norms."""

    def __init__(self, dim: int, seed: int = 0) -> None:
        self.dim = int(dim)
        self.rotation = random_orthogonal(self.dim, seed=seed)
        self.n_words = (self.dim + 63) // 64
        self._query_words = np.empty(self.n_words, dtype=np.uint64)
        self._query_rot = np.empty(self.dim, dtype=np.float32)
        self._unit_q = np.empty(self.dim, dtype=np.float32)
        self._rot_q = np.empty(self.dim, dtype=np.float32)
        self.rotated_centroids: np.ndarray | None = None

    def encode(
        self,
        vectors: np.ndarray,
        centroids: np.ndarray,
        assignment: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        x = np.ascontiguousarray(vectors, dtype=np.float32)
        n = x.shape[0]
        assign = np.asarray(assignment, dtype=np.int32)
        residual = x - centroids[assign]
        norms = np.linalg.norm(residual, axis=1).astype(np.float32)
        unit = residual / np.maximum(norms[:, None], 1e-12)
        rotated = _rotate_rows(unit, self.rotation)
        bits = (rotated >= 0.0).astype(np.uint8)
        packed = np.zeros((n, self.n_words), dtype=np.uint64)
        pack_bits_matrix(bits, packed)
        # <o, o_bar> = sum |rotated_i| / sqrt(D) for the unbiased RaBitQ estimator.
        ip_obar = (np.sum(np.abs(rotated), axis=1) / np.sqrt(float(self.dim))).astype(np.float32)
        ip_obar = np.maximum(ip_obar, 1e-6)
        self.rotated_centroids = _rotate_rows(centroids, self.rotation)
        return packed, norms, ip_obar

    def rotate_query(self, query: np.ndarray) -> np.ndarray:
        q = np.asarray(query, dtype=np.float32)
        _rotate_vec(q, self.rotation, self._query_rot)
        return self._query_rot

    def estimate_l2(
        self,
        query: np.ndarray,
        centroid: np.ndarray,
        ids: np.ndarray,
        packed: np.ndarray,
        norms: np.ndarray,
        ip_obar: np.ndarray,
        cluster: int | None = None,
        query_rot: np.ndarray | None = None,
    ) -> np.ndarray:
        ids = np.asarray(ids, dtype=np.int32)
        n_ids = int(ids.shape[0])
        if n_ids == 0:
            return np.empty(0, dtype=np.float64)
        q = np.asarray(query, dtype=np.float32)
        c = np.asarray(centroid, dtype=np.float32)
        q_norm2 = 0.0
        for d in range(self.dim):
            diff = float(q[d] - c[d])
            q_norm2 += diff * diff
        if query_rot is None:
            query_rot = self.rotate_query(q)
        if cluster is not None and self.rotated_centroids is not None:
            np.subtract(query_rot, self.rotated_centroids[int(cluster)], out=self._rot_q)
        else:
            _rotate_vec(q - c, self.rotation, self._rot_q)
        q_rot_norm = float(np.linalg.norm(self._rot_q))
        out = np.empty(n_ids, dtype=np.float64)
        if q_rot_norm < 1e-12:
            out[:] = q_norm2 + norms[ids].astype(np.float64) ** 2
            return out
        np.divide(self._rot_q, q_rot_norm, out=self._unit_q)
        pack_query_signs(self._unit_q, self._query_words)
        rabitq_l2_scan(
            packed,
            self._query_words,
            ids,
            n_ids,
            self.dim,
            q_norm2,
            q_rot_norm,
            norms,
            ip_obar,
            out,
        )
        return out

    def nbytes_rotation(self) -> int:
        total = int(self.rotation.nbytes)
        if self.rotated_centroids is not None:
            total += int(self.rotated_centroids.nbytes)
        return total
