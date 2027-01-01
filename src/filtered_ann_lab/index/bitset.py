"""BitsetHNSW: in-traversal membership check on the shared HNSW graph."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats
from filtered_ann_lab.index.kernels import MODE_BITSET


class BitsetHNSW:
    name = "BitsetHNSW"

    def __init__(self, index: HNSWIndex, ef_search: int = 64) -> None:
        self.index = index
        self.ef_search = ef_search

    def search(
        self,
        query: np.ndarray,
        authorized_mask: np.ndarray,
        k: int = 10,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        ids, dists, stats = self.index.search_filtered(
            query,
            authorized_mask,
            ef=max(self.ef_search, k),
            mode=MODE_BITSET,
            k=k,
        )
        return ids, dists, stats
