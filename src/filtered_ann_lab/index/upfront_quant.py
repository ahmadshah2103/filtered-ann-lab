"""UpfrontQuantExactSIMD: 1-bit packed scan of A plus top-4k FP32 rerank.

Zero HNSW graph and zero graph traversal. The query path is:
  runtime Roaring predicate evaluation (charged by the shared harness)
  -> match-id materialization
  -> packed 1-bit Hamming/popcount scan over every matching id in A
  -> exact FP32 rerank of the top-``rerank_k`` (default 4k) 1-bit hits.
"""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import SearchStats
from filtered_ann_lab.index.quant import QuantizedSidecar


class UpfrontQuantExactSIMD:
    """Killer baseline: scan the same 1-bit sidecar BudgetQuantHNSW uses, over all of A."""

    name = "UpfrontQuantExactSIMD"

    def __init__(
        self,
        vectors: np.ndarray,
        *,
        sidecar: QuantizedSidecar | None = None,
        sidecar_kind: str = "binary",
        rerank_k: int = 4000,
        exact_below: int = 64,
    ) -> None:
        self.vectors = np.ascontiguousarray(vectors, dtype=np.float32)
        self.rerank_k = int(rerank_k)
        self.exact_below = int(exact_below)
        self.sidecar = sidecar if sidecar is not None else QuantizedSidecar(
            self.vectors, kind=sidecar_kind, rerank_k=self.rerank_k
        )
        self.exact = ExactSIMD(self.vectors)
        self.last_rerank_k = self.rerank_k
        self.last_used_exact = False

    def nbytes(self) -> int:
        return int(self.vectors.nbytes) + int(self.sidecar.nbytes())

    def search(
        self,
        query: np.ndarray,
        matching_ids: np.ndarray,
        k: int = 10,
        rerank_k: int | None = None,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        ids = np.asarray(matching_ids, dtype=np.int32)
        n_auth = int(ids.shape[0])
        rk = self.rerank_k if rerank_k is None else int(rerank_k)
        self.last_rerank_k = rk
        if n_auth == 0:
            self.last_used_exact = False
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        # Tiny match sets are cheaper and exact under a direct FP32 scan.
        if n_auth <= max(k, self.exact_below):
            self.last_used_exact = True
            return self.exact.search(query, ids, k=k)
        self.last_used_exact = False
        return self.sidecar.search(query, ids, k=k, rerank_k=rk)


def make_upfront_quant_method(vectors: np.ndarray, **kwargs) -> UpfrontQuantExactSIMD:
    return UpfrontQuantExactSIMD(vectors, **kwargs)


__all__ = [
    "UpfrontQuantExactSIMD",
    "make_upfront_quant_method",
]
