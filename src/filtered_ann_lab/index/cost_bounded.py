"""CostBoundedAdaptiveHNSW: cardinality floor, zero-tax high-s path, RACORN, SPRT, budget."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats
from filtered_ann_lab.index.kernels import (
    MODE_BITSET,
    MODE_RACORN,
    empty_bridge_tables,
    recover_closest_pruned,
)
from filtered_ann_lab.index.sprt import sprt_config_for_selectivity
from filtered_ann_lab.workloads.predicates import (
    Predicate,
    PredicateIndex,
    bitmap_to_ids,
    roaring_nbytes,
)


@dataclass
class CutoverStats:
    exact_floor: int = 0
    sprt_cutover: int = 0
    budget_cutover: int = 0
    graph_completed: int = 0

    def record(self, kind: str) -> None:
        if kind == "exact_floor":
            self.exact_floor += 1
        elif kind == "sprt_cutover":
            self.sprt_cutover += 1
        elif kind == "budget_cutover":
            self.budget_cutover += 1
        else:
            self.graph_completed += 1

    def reset(self) -> None:
        self.exact_floor = 0
        self.sprt_cutover = 0
        self.budget_cutover = 0
        self.graph_completed = 0

    def as_rates(self) -> dict[str, float]:
        total = self.exact_floor + self.sprt_cutover + self.budget_cutover + self.graph_completed
        if total == 0:
            return {
                "exact_floor": 0.0,
                "sprt_cutover": 0.0,
                "budget_cutover": 0.0,
                "graph_completed": 0.0,
            }
        return {
            "exact_floor": self.exact_floor / total,
            "sprt_cutover": self.sprt_cutover / total,
            "budget_cutover": self.budget_cutover / total,
            "graph_completed": self.graph_completed / total,
        }


class CostBoundedAdaptiveHNSW:
    """v2 hybrid on a shared HNSW graph.

    Roaring cardinality floor, zero-tax Bitset path at s >= 0.20, RACORN-1
    stride-sampled bridges below that, online Wald-SPRT, and a hard
    ``dist_evals <= alpha * |A|`` work-budget cutover to exact SIMD.
    """

    def __init__(
        self,
        index: HNSWIndex,
        *,
        use_ema: bool = False,
        ef_search: int = 100,
        exact_scan_threshold: int = 2048,
        high_selectivity: float = 0.20,
        work_budget_alpha: float = 1.0,
        sprt_window: int = 24,
        recover_degree: int = 4,
        racorn_b: float = 2.0,
        twohop_cap: int = 16,
    ) -> None:
        self.index = index
        self.use_ema = use_ema
        self.ef_search = ef_search
        self.exact_scan_threshold = exact_scan_threshold
        self.high_selectivity = high_selectivity
        self.work_budget_alpha = work_budget_alpha
        self._mask_workspace = np.zeros(index.n, dtype=np.uint8)
        self.sprt_window = sprt_window
        self.recover_degree = recover_degree
        self.racorn_b = racorn_b
        self.twohop_cap = twohop_cap
        self.exact = ExactSIMD(index.vectors)
        self.name = "CostBoundedAdaptiveHNSW+EMA" if use_ema else "CostBoundedAdaptiveHNSW"
        self.predicate_index: PredicateIndex | None = None
        self._match_ids = np.empty(0, dtype=np.int32)
        self._match_mask = np.zeros(index.n, dtype=np.uint8)
        self._match_bitmap = None
        self.cutover = CutoverStats()
        self.last_cutover = "graph_completed"
        self.last_graph_dist_evals = 0
        self.bridge_neigh, self.bridge_deg = empty_bridge_tables(index.n, recover_degree)
        self._ema_built = False
        if use_ema:
            self._build_ema_overlay()

    def index_nbytes(self) -> int:
        total = self.index.graph_nbytes()
        if self.predicate_index is not None:
            total += self.predicate_index.nbytes()
        if self._match_bitmap is not None:
            total += roaring_nbytes(self._match_bitmap)
        if self.use_ema:
            total += int(self.bridge_neigh.nbytes + self.bridge_deg.nbytes)
        return total

    def ram_overhead_ratio(self) -> float:
        base = max(self.index.graph_nbytes(), 1)
        return self.index_nbytes() / base

    def install_predicate_index(self, predicate_index: PredicateIndex) -> None:
        self.predicate_index = predicate_index

    def bind_matches(self, matching_ids: np.ndarray) -> None:
        ids = np.asarray(matching_ids, dtype=np.int32)
        mask = self._mask_workspace
        mask.fill(0)
        if ids.size:
            mask[ids] = 1
        self._match_ids = ids
        self._match_mask = mask
        self._match_bitmap = None

    def evaluate_predicate(self, predicate: Predicate) -> np.ndarray:
        if self.predicate_index is None:
            raise RuntimeError("install_predicate_index() before evaluating predicates")
        bitmap = self.predicate_index.evaluate(predicate)
        self._match_bitmap = bitmap
        ids = bitmap_to_ids(bitmap)
        self._match_ids = ids
        mask = self._mask_workspace
        mask.fill(0)
        if ids.size:
            mask[ids] = 1
        self._match_mask = mask
        return ids

    def _build_ema_overlay(self) -> None:
        """Bounded recovery of edges dropped by HNSW's diversity heuristic.

        For each node, 2-hop candidates that are absent from the pruned 1-hop
        list are ranked by distance and the closest ``recover_degree`` edges
        are stored. RAM stays O(N * recover_degree).
        """
        n = self.index.n
        width = max(self.recover_degree, 1)
        self.bridge_neigh, self.bridge_deg = empty_bridge_tables(n, width)
        recover = self.recover_degree
        vectors = self.index.vectors
        cap = max(64, self.index.m_max0 * self.index.m_max0)
        scratch_ids = np.empty(cap, dtype=np.int32)
        scratch_d = np.empty(cap, dtype=np.float64)
        chosen = np.empty(max(recover, 1), dtype=np.int32)
        seen = np.zeros(n, dtype=np.int32)
        for node in range(n):
            n_keep = recover_closest_pruned(
                vectors,
                self.index.neigh0,
                self.index.deg0,
                node,
                recover,
                chosen,
                seen,
                node + 1,
                scratch_ids,
                scratch_d,
            )
            if n_keep <= 0:
                continue
            self.bridge_deg[node] = int(n_keep)
            self.bridge_neigh[node, :n_keep] = chosen[:n_keep]
        self._ema_built = True

    def matching_ids(self) -> np.ndarray:
        return self._match_ids

    def matching_mask(self) -> np.ndarray:
        return self._match_mask

    def work_budget(self, n_match: int) -> int:
        return max(1, int(self.work_budget_alpha * n_match))

    def search(
        self,
        query: np.ndarray,
        k: int = 10,
        predicate: Predicate | None = None,
        selectivity_hint: float | None = None,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        if predicate is not None:
            self.evaluate_predicate(predicate)
        ids = self._match_ids
        mask = self._match_mask
        n_match = int(ids.shape[0])
        stats = SearchStats()
        self.last_graph_dist_evals = 0

        if n_match == 0:
            self.last_cutover = "exact_floor"
            self.cutover.record("exact_floor")
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), stats

        if n_match <= self.exact_scan_threshold:
            out_ids, out_d, stats = self.exact.search(query, ids, k=k)
            self.last_cutover = "exact_floor"
            self.cutover.record("exact_floor")
            return self._keep_matching(out_ids, out_d, stats)

        sel = selectivity_hint if selectivity_hint is not None else (n_match / max(self.index.n, 1))
        budget = self.work_budget(n_match)
        cfg = sprt_config_for_selectivity(sel, window=self.sprt_window)
        high_s = sel >= self.high_selectivity
        mode = MODE_BITSET if high_s else MODE_RACORN

        out_ids, out_d, stats = self.index.search_filtered(
            query,
            mask,
            ef=max(self.ef_search, k),
            mode=mode,
            k=k,
            acorn_twohop_cap=self.twohop_cap,
            sprt_enable=True,
            sprt_w=cfg.window,
            sprt_llr_low=cfg.lower,
            sprt_llr_high=cfg.upper,
            sprt_ll_one=cfg.ll_one,
            sprt_ll_zero=cfg.ll_zero,
            sprt_p1=cfg.p1,
            bridge_neigh=self.bridge_neigh,
            bridge_deg=self.bridge_deg,
            use_bridges=self.use_ema,
            dist_budget=budget,
            racorn_b=self.racorn_b,
        )
        self.last_graph_dist_evals = int(stats.dist_evals)

        cutover_kind = None
        if stats.sprt_abort:
            cutover_kind = "sprt_cutover"
        elif stats.budget_abort or stats.dist_evals >= budget:
            cutover_kind = "budget_cutover"
        elif out_ids.size < min(k, n_match):
            cutover_kind = "budget_cutover"

        if cutover_kind is not None:
            exact_ids, exact_d, exact_stats = self.exact.search(query, ids, k=k)
            stats = SearchStats(
                dist_evals=stats.dist_evals + exact_stats.dist_evals,
                hops=stats.hops,
                sprt_abort=stats.sprt_abort,
                budget_abort=cutover_kind == "budget_cutover" or stats.budget_abort,
                sprt_passes=stats.sprt_passes,
                sprt_obs=stats.sprt_obs,
            )
            self.last_cutover = cutover_kind
            self.cutover.record(cutover_kind)
            return self._keep_matching(exact_ids, exact_d, stats)

        self.last_cutover = "graph_completed"
        self.cutover.record("graph_completed")
        return self._keep_matching(out_ids, out_d, stats)

    def _keep_matching(
        self,
        ids: np.ndarray,
        dists: np.ndarray,
        stats: SearchStats,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        if ids.size == 0:
            return ids, dists, stats
        keep = self._match_mask[ids] != 0
        if bool(np.all(keep)):
            return ids, dists, stats
        return ids[keep], dists[keep], stats


__all__ = [
    "CostBoundedAdaptiveHNSW",
    "CutoverStats",
]
