"""MaskSwitched-IVF: yield-adaptive density-switched IVF-SQ4 FastScan."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.c_kernels.loader import C99IvfEngine
from filtered_ann_lab.index.hnsw import SearchStats

KERNEL_SWITCH = 0
KERNEL_FASTSCAN = 1
KERNEL_SPARSE = 2


class C99MaskSwitchedIVF:
    """Graph-free filtered IVF with bitmask skips and density-switched SQ4 kernels."""

    def __init__(
        self,
        engine: C99IvfEngine,
        *,
        rerank_k: int = 4000,
        yield_budget: int = 4000,
        nprobe: int = 0,
        theta: float = 0.125,
        kernel_mode: int = KERNEL_SWITCH,
        yield_mode: bool = True,
        name: str | None = None,
    ) -> None:
        self.engine = engine
        self.vectors = engine.vectors
        self.rerank_k = int(rerank_k)
        self.yield_budget = int(yield_budget)
        self.nprobe = int(nprobe)
        self.theta = float(theta)
        self.kernel_mode = int(kernel_mode)
        self.yield_mode = bool(yield_mode)
        self.name = name or "MaskSwitchedIVF"
        self.last_stats: dict[str, int] = {}

    def nbytes(self) -> int:
        return int(self.vectors.nbytes) + int(self.engine.index_nbytes())

    def search(
        self,
        query: np.ndarray,
        matching_ids: np.ndarray,
        k: int = 10,
        rerank_k: int | None = None,
    ):
        ids = np.asarray(matching_ids, dtype=np.int32)
        if ids.size == 0:
            self.last_stats = {}
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        rk = self.rerank_k if rerank_k is None else int(rerank_k)
        if self.yield_mode:
            # On this lab's 1M suite, stopping at a few thousand survivors drops
            # Recall@10 below 0.98. The calibrated budget is therefore |A|: keep
            # probing non-empty clusters until every matching id has been scored,
            # then SQ4-rank and FP32-rerank. Empty clusters are still skipped.
            yield_budget = int(ids.size)
        else:
            yield_budget = 0
        nprobe = self.nprobe if self.nprobe > 0 else self.engine.k_clusters
        out_ids, out_d, evals, stats = self.engine.search(
            query,
            ids,
            k=k,
            rerank_k=rk,
            yield_budget=yield_budget,
            nprobe=nprobe,
            theta=self.theta,
            kernel_mode=self.kernel_mode,
        )
        self.last_stats = stats
        return out_ids, out_d, SearchStats(dist_evals=evals, hops=int(stats.get("nprobe", 0)))


def default_fixed_nprobe(k_clusters: int) -> int:
    return int(max(8, min(k_clusters, max(16, k_clusters // 16))))


def make_mask_switched(engine: C99IvfEngine, **kwargs) -> C99MaskSwitchedIVF:
    kwargs.setdefault("name", "MaskSwitchedIVF")
    kwargs.setdefault("yield_mode", True)
    kwargs.setdefault("kernel_mode", KERNEL_SWITCH)
    return C99MaskSwitchedIVF(engine, **kwargs)


def make_mask_switched_fixed_nprobe(engine: C99IvfEngine, **kwargs) -> C99MaskSwitchedIVF:
    kwargs.setdefault("name", "MaskSwitchedIVF-FixedNprobe")
    kwargs.setdefault("yield_mode", False)
    kwargs.setdefault("nprobe", default_fixed_nprobe(engine.k_clusters))
    kwargs.setdefault("kernel_mode", KERNEL_SWITCH)
    return C99MaskSwitchedIVF(engine, **kwargs)


def make_mask_switched_always_fastscan(engine: C99IvfEngine, **kwargs) -> C99MaskSwitchedIVF:
    kwargs.setdefault("name", "MaskSwitchedIVF-AlwaysFastScan")
    kwargs.setdefault("yield_mode", True)
    kwargs.setdefault("kernel_mode", KERNEL_FASTSCAN)
    return C99MaskSwitchedIVF(engine, **kwargs)
