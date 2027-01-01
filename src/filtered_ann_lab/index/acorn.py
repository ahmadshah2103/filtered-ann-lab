"""ACORN-1: 2-hop predicate-subgraph traversal on the shared plain HNSW graph."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats
from filtered_ann_lab.index.kernels import MODE_ACORN


class ACORN1:
    name = "ACORN1"

    def __init__(
        self,
        index: HNSWIndex,
        ef_search: int = 64,
        twohop_cap: int = 16,
    ) -> None:
        self.index = index
        self.ef_search = ef_search
        self.twohop_cap = twohop_cap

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
            mode=MODE_ACORN,
            k=k,
            acorn_twohop_cap=self.twohop_cap,
        )
        return ids, dists, stats
