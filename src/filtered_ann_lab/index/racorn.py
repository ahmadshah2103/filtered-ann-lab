"""RACORN-1: stride-sampled transient bridges on the shared plain HNSW graph.

Construction is untouched (arXiv:2607.00768). Search is ACORN-1 filter-first
expansion plus Adaptive Search Fallback: when an expansion returns too few
passing nodes, stride-sampled failing 2-hop (or 1-hop) neighbors enter the
candidate queue as bridges and never enter the result queue.
"""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats
from filtered_ann_lab.index.kernels import MODE_RACORN


class RACORN1:
    name = "RACORN1"

    def __init__(
        self,
        index: HNSWIndex,
        ef_search: int = 100,
        twohop_cap: int = 16,
        bridge_budget: float = 2.0,
    ) -> None:
        self.index = index
        self.ef_search = ef_search
        self.twohop_cap = twohop_cap
        self.bridge_budget = bridge_budget

    def search(
        self,
        query: np.ndarray,
        match_mask: np.ndarray,
        k: int = 10,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        ids, dists, stats = self.index.search_filtered(
            query,
            match_mask,
            ef=max(self.ef_search, k),
            mode=MODE_RACORN,
            k=k,
            acorn_twohop_cap=self.twohop_cap,
            racorn_b=self.bridge_budget,
        )
        return ids, dists, stats
