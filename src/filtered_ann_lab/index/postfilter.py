"""PostFilterHNSW: unfiltered HNSW over-fetch, then keep authorized IDs."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats


class PostFilterHNSW:
    name = "PostFilterHNSW"

    def __init__(
        self,
        index: HNSWIndex,
        ef_search: int = 64,
        overfetch: int = 8,
    ) -> None:
        self.index = index
        self.ef_search = ef_search
        self.overfetch = overfetch

    def search(
        self,
        query: np.ndarray,
        authorized_mask: np.ndarray,
        k: int = 10,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        ef = max(self.ef_search, k * self.overfetch)
        ids, dists, stats = self.index.search(query, ef=ef, k=None)
        if ids.size == 0:
            return ids, dists, stats
        keep = authorized_mask[ids] != 0
        ids_f = ids[keep][:k]
        dists_f = dists[keep][:k]
        return ids_f, dists_f, stats
