"""Ultra-compact quantized sidecars for exact-floor and mid-search cutover scans."""

from __future__ import annotations

import numpy as np
from numba import njit

from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import SearchStats


@njit(cache=True)
def _popcount64(x: np.uint64) -> int:
    x = x - ((x >> np.uint64(1)) & np.uint64(0x5555555555555555))
    x = (x & np.uint64(0x3333333333333333)) + ((x >> np.uint64(2)) & np.uint64(0x3333333333333333))
    x = (x + (x >> np.uint64(4))) & np.uint64(0x0F0F0F0F0F0F0F0F)
    return int((x * np.uint64(0x0101010101010101)) >> np.uint64(56))


@njit(cache=True)
def pack_sign_bits(vectors: np.ndarray, out: np.ndarray) -> None:
    n, dim = vectors.shape
    n_words = out.shape[1]
    for i in range(n):
        for w in range(n_words):
            word = np.uint64(0)
            base = w * 64
            for b in range(64):
                d = base + b
                if d >= dim:
                    break
                if vectors[i, d] >= 0.0:
                    word |= np.uint64(1) << np.uint64(b)
            out[i, w] = word


@njit(cache=True)
def pack_query_signs(query: np.ndarray, out: np.ndarray) -> None:
    dim = query.shape[0]
    n_words = out.shape[0]
    for w in range(n_words):
        word = np.uint64(0)
        base = w * 64
        for b in range(64):
            d = base + b
            if d >= dim:
                break
            if query[d] >= 0.0:
                word |= np.uint64(1) << np.uint64(b)
        out[w] = word


@njit(cache=True)
def hamming_scan_ids(
    packed: np.ndarray,
    query_words: np.ndarray,
    ids: np.ndarray,
    n_ids: int,
    out_d: np.ndarray,
) -> None:
    n_words = packed.shape[1]
    for t in range(n_ids):
        i = int(ids[t])
        acc = 0
        for w in range(n_words):
            acc += _popcount64(packed[i, w] ^ query_words[w])
        out_d[t] = acc


@njit(cache=True)
def pack_sq4(codes: np.ndarray, out: np.ndarray) -> None:
    n, dim = codes.shape
    stride = out.shape[1]
    for i in range(n):
        for b in range(stride):
            lo = int(codes[i, 2 * b]) & 0x0F
            hi = 0
            if 2 * b + 1 < dim:
                hi = int(codes[i, 2 * b + 1]) & 0x0F
            out[i, b] = lo | (hi << 4)


@njit(cache=True)
def sq4_scan_ids(
    packed: np.ndarray,
    query_codes: np.ndarray,
    ids: np.ndarray,
    n_ids: int,
    dim: int,
    out_d: np.ndarray,
) -> None:
    stride = packed.shape[1]
    for t in range(n_ids):
        i = int(ids[t])
        acc = 0
        for b in range(stride):
            byte = int(packed[i, b])
            c0 = byte & 0x0F
            d0 = c0 - int(query_codes[2 * b])
            acc += d0 * d0
            if 2 * b + 1 < dim:
                c1 = (byte >> 4) & 0x0F
                d1 = c1 - int(query_codes[2 * b + 1])
                acc += d1 * d1
        out_d[t] = acc


class QuantizedSidecar:
    """Contiguous quantized codes plus exact FP32 rerank of a short candidate list."""

    def __init__(self, vectors: np.ndarray, kind: str = "binary", rerank_k: int = 4000) -> None:
        self.vectors = np.ascontiguousarray(vectors, dtype=np.float32)
        self.kind = kind
        self.rerank_k = int(rerank_k)
        self.exact = ExactSIMD(self.vectors)
        n, dim = self.vectors.shape
        self.n = n
        self.dim = dim
        self._hamming = np.empty(max(n, 1), dtype=np.int32)
        self._query_words = np.empty((dim + 63) // 64, dtype=np.uint64)
        if kind == "binary":
            n_words = (dim + 63) // 64
            self.packed = np.zeros((n, n_words), dtype=np.uint64)
            pack_sign_bits(self.vectors, self.packed)
            self.vmin = None
            self.scale = None
            self.codes = None
        elif kind == "sq4":
            self.vmin = self.vectors.min(axis=0).astype(np.float32)
            vmax = self.vectors.max(axis=0).astype(np.float32)
            self.scale = np.maximum(vmax - self.vmin, 1e-8).astype(np.float32)
            codes = np.clip(
                np.round((self.vectors - self.vmin) / self.scale * 15.0), 0, 15
            ).astype(np.uint8)
            stride = (dim + 1) // 2
            self.packed = np.zeros((n, stride), dtype=np.uint8)
            pack_sq4(codes, self.packed)
            self.codes = codes
        elif kind == "sq8":
            self.vmin = self.vectors.min(axis=0).astype(np.float32)
            vmax = self.vectors.max(axis=0).astype(np.float32)
            self.scale = np.maximum(vmax - self.vmin, 1e-8).astype(np.float32)
            self.packed = np.clip(
                np.round((self.vectors - self.vmin) / self.scale * 255.0), 0, 255
            ).astype(np.uint8)
            self.codes = self.packed
        else:
            raise ValueError(f"unknown sidecar kind {kind}")

    def nbytes(self) -> int:
        total = int(self.packed.nbytes)
        if self.vmin is not None:
            total += int(self.vmin.nbytes + self.scale.nbytes)
        return total

    def _score_ids(self, query: np.ndarray, ids: np.ndarray) -> np.ndarray:
        n_ids = int(ids.shape[0])
        scores = np.empty(n_ids, dtype=np.float64)
        q = np.ascontiguousarray(query, dtype=np.float32)
        if self.kind == "binary":
            pack_query_signs(q, self._query_words)
            ham = np.empty(n_ids, dtype=np.int32)
            hamming_scan_ids(self.packed, self._query_words, ids, n_ids, ham)
            scores[:] = ham.astype(np.float64)
            return scores
        if self.kind == "sq4":
            qcodes = np.clip(
                np.round((q - self.vmin) / self.scale * 15.0), 0, 15
            ).astype(np.uint8)
            acc = np.empty(n_ids, dtype=np.int32)
            sq4_scan_ids(self.packed, qcodes, ids, n_ids, self.dim, acc)
            scores[:] = acc.astype(np.float64)
            return scores
        qcodes = np.clip(np.round((q - self.vmin) / self.scale * 255.0), 0, 255).astype(np.int16)
        subset = self.packed[ids].astype(np.int16)
        diff = subset - qcodes
        return np.einsum("ij,ij->i", diff, diff).astype(np.float64)

    def search(
        self,
        query: np.ndarray,
        matching_ids: np.ndarray,
        k: int = 10,
        rerank_k: int | None = None,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        ids = np.asarray(matching_ids, dtype=np.int32)
        n_auth = int(ids.shape[0])
        if n_auth == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        rk = self.rerank_k if rerank_k is None else int(rerank_k)
        if n_auth <= max(k, min(rk, 64)):
            return self.exact.search(query, ids, k=k)
        scores = self._score_ids(query, ids)
        take = min(max(rk, k), n_auth)
        if take < n_auth:
            part = np.argpartition(scores, take - 1)[:take]
        else:
            part = np.arange(n_auth)
        cand = ids[part]
        out_ids, out_d, stats = self.exact.search(query, cand, k=k)
        stats = SearchStats(dist_evals=n_auth + int(stats.dist_evals), hops=0)
        return out_ids, out_d, stats


def merge_topk(
    ids_a: np.ndarray,
    dist_a: np.ndarray,
    ids_b: np.ndarray,
    dist_b: np.ndarray,
    k: int,
) -> tuple[np.ndarray, np.ndarray]:
    if ids_a.size == 0:
        take = min(k, int(ids_b.size))
        return ids_b[:take].copy(), dist_b[:take].copy()
    if ids_b.size == 0:
        take = min(k, int(ids_a.size))
        return ids_a[:take].copy(), dist_a[:take].copy()
    ids = np.concatenate([ids_a, ids_b])
    dist = np.concatenate([dist_a, dist_b])
    # Keep the first occurrence of each id (graph heap wins ties).
    _, uniq = np.unique(ids, return_index=True)
    ids = ids[uniq]
    dist = dist[uniq]
    take = min(k, int(ids.size))
    if take < ids.size:
        part = np.argpartition(dist, take - 1)[:take]
    else:
        part = np.arange(ids.size)
    order = part[np.argsort(dist[part], kind="mergesort")]
    return ids[order].astype(np.int32), dist[order].astype(np.float64)
