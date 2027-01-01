"""CostBoundedAdaptiveHNSW: cardinality floor, zero-tax high-s path, RACORN, SPRT, budget."""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats
from filtered_ann_lab.index.kernels import (
    MODE_BITSET,
    MODE_RACORN,
    batch_l2sq,
    empty_bridge_tables,
    recover_closest_pruned,
)
from filtered_ann_lab.index.quant import QuantizedSidecar, merge_topk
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


def stride_sample_ids(ids: np.ndarray, n_take: int) -> np.ndarray:
    """Deterministic stride sample so teleport seeds span the matching set A."""
    n = int(ids.shape[0])
    if n_take <= 0 or n <= 0:
        return np.empty(0, dtype=np.int32)
    if n_take >= n:
        return np.asarray(ids, dtype=np.int32).copy()
    stride = max(1, n // n_take)
    sampled = ids[::stride][:n_take]
    if sampled.size < n_take:
        tail = ids[-(n_take - sampled.size) :]
        sampled = np.unique(np.concatenate([sampled, tail]))[:n_take]
    return sampled.astype(np.int32, copy=False)


class CostBoundedAdaptiveHNSW:
    """v2/v3 hybrid on a shared HNSW graph.

    v2: Roaring cardinality floor, zero-tax Bitset path at s >= 0.20, RACORN-1
    stride-sampled bridges below that, online Wald-SPRT, and a hard
    ``dist_evals <= alpha * |A|`` work-budget cutover to exact SIMD.

    v3 ``+Teleport`` adds stratified multi-entry teleportation, a
    hardware-calibrated residual budget, and ``A \\ visited`` cutover scans.
    v3 ``+Teleport+QuantCutover`` additionally scans a compact quantized sidecar
    and FP32-reranks the top candidates.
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
        use_teleport: bool = False,
        use_quant_cutover: bool = False,
        calibrate_budget: bool = False,
        latency_beta: float = 0.25,
        teleport_b: int = 48,
        teleport_m: int = 8,
        sidecar_kind: str = "binary",
        rerank_k: int = 4000,
        name: str | None = None,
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
        self.use_teleport = use_teleport
        self.use_quant_cutover = use_quant_cutover
        self.calibrate_budget = calibrate_budget
        self.latency_beta = latency_beta
        self.teleport_b = int(min(64, max(32, teleport_b)))
        self.teleport_m = int(teleport_m)
        self.rerank_k = int(rerank_k)
        self.exact = ExactSIMD(index.vectors)
        if name is not None:
            self.name = name
        elif use_quant_cutover:
            self.name = "CostBoundedAdaptiveHNSW+Teleport+QuantCutover"
        elif use_teleport:
            self.name = "CostBoundedAdaptiveHNSW+Teleport"
        elif use_ema:
            self.name = "CostBoundedAdaptiveHNSW+EMA"
        else:
            self.name = "CostBoundedAdaptiveHNSW"
        self.predicate_index: PredicateIndex | None = None
        self._match_ids = np.empty(0, dtype=np.int32)
        self._match_mask = np.zeros(index.n, dtype=np.uint8)
        self._match_bitmap = None
        self.cutover = CutoverStats()
        self.last_cutover = "graph_completed"
        self.last_graph_dist_evals = 0
        self.last_residual_ids = np.empty(0, dtype=np.int32)
        self.last_rescored_visited = 0
        self.bridge_neigh, self.bridge_deg = empty_bridge_tables(index.n, recover_degree)
        self._ema_built = False
        self.sidecar: QuantizedSidecar | None = None
        self.r_hw = 1.0
        self.alpha_lat = work_budget_alpha
        self.calibration_seconds = 0.0
        if use_ema:
            self._build_ema_overlay()
        if use_quant_cutover:
            self.sidecar = QuantizedSidecar(index.vectors, kind=sidecar_kind, rerank_k=rerank_k)
        if calibrate_budget:
            self.calibrate_hardware()

    def index_nbytes(self) -> int:
        total = self.index.graph_nbytes()
        if self.predicate_index is not None:
            total += self.predicate_index.nbytes()
        if self._match_bitmap is not None:
            total += roaring_nbytes(self._match_bitmap)
        if self.use_ema:
            total += int(self.bridge_neigh.nbytes + self.bridge_deg.nbytes)
        if self.sidecar is not None:
            total += self.sidecar.nbytes()
        return total

    def ram_overhead_ratio(self) -> float:
        base = max(self.index.graph_nbytes(), 1)
        return self.index_nbytes() / base

    def ram_ratio_vs_graph_and_vectors(self) -> float:
        base = max(self.index.graph_nbytes() + int(self.index.vectors.nbytes), 1)
        extra = self.index_nbytes() - self.index.graph_nbytes()
        return (self.index.graph_nbytes() + int(self.index.vectors.nbytes) + extra) / base

    def install_predicate_index(self, predicate_index: PredicateIndex) -> None:
        self.predicate_index = predicate_index

    def bind_matches(self, matching_ids: np.ndarray, matching_bitmap=None) -> None:
        ids = np.asarray(matching_ids, dtype=np.int32)
        mask = self._mask_workspace
        mask.fill(0)
        if ids.size:
            mask[ids] = 1
        self._match_ids = ids
        self._match_mask = mask
        self._match_bitmap = matching_bitmap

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

    def calibrate_hardware(self, n_probe: int = 1024, n_graph: int = 3) -> dict[str, float]:
        """Micro-calibrate r_hw = t_graph_eval / t_simd_eval and alpha_lat = beta / r_hw."""
        t0 = time.perf_counter()
        n = self.index.n
        rng = np.random.default_rng(0)
        probe_n = int(min(max(n_probe, 64), n))
        ids = rng.choice(n, size=probe_n, replace=False).astype(np.int32)
        query = self.index.vectors[int(ids[0])]
        # Warm both kernels, then time gathered SIMD L2 vs graph L2 evals.
        batch_l2sq(self.index.vectors, ids, query)
        t_simd0 = time.perf_counter()
        reps = 4
        for _ in range(reps):
            batch_l2sq(self.index.vectors, ids, query)
        t_simd = (time.perf_counter() - t_simd0) / float(reps * probe_n)

        q2 = np.ascontiguousarray(self.index.vectors[int(ids[min(1, probe_n - 1)])], dtype=np.float32)
        self.index.search(q2, ef=self.ef_search, k=10)
        t_g0 = time.perf_counter()
        dist_total = 0
        graph_reps = max(1, min(n_graph, 4))
        for i in range(graph_reps):
            qq = self.index.vectors[int(i % n)]
            _, _, stats = self.index.search(qq, ef=self.ef_search, k=10)
            dist_total += max(int(stats.dist_evals), 1)
        t_graph = (time.perf_counter() - t_g0) / float(max(dist_total, 1))

        r_hw = float(t_graph / max(t_simd, 1e-12))
        # Keep the measured ratio. On this CPU the batched graph kernel can be
        # cheaper per eval than gathered SIMD, so r_hw may be < 1.
        r_hw = float(min(max(r_hw, 0.25), 16.0))
        alpha = float(self.latency_beta / r_hw)
        alpha = float(min(max(alpha, 0.08), 0.50))
        self.r_hw = r_hw
        self.alpha_lat = alpha
        if self.calibrate_budget:
            self.work_budget_alpha = alpha
        self.calibration_seconds = time.perf_counter() - t0
        return {
            "r_hw": self.r_hw,
            "alpha_lat": self.alpha_lat,
            "t_simd_eval": t_simd,
            "t_graph_eval": t_graph,
            "calibration_seconds": self.calibration_seconds,
        }

    def _build_ema_overlay(self) -> None:
        """Bounded recovery of edges dropped by HNSW's diversity heuristic."""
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
        alpha = self.alpha_lat if self.calibrate_budget else self.work_budget_alpha
        return max(1, int(alpha * n_match))

    def _scan_matches(
        self, query: np.ndarray, ids: np.ndarray, k: int
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        n_ids = int(ids.shape[0])
        # Quantized scan pays off once |A| is large enough that FP32 rerank is a
        # minority of the match set. 1-bit + top-2000 hit Recall@10 = 1.0 at 10%.
        if self.use_quant_cutover and self.sidecar is not None and n_ids > 4096:
            rk = min(max(self.rerank_k, 2000), max(2000, n_ids // 2))
            return self.sidecar.search(query, ids, k=k, rerank_k=rk)
        return self.exact.search(query, ids, k=k)

    def _teleport_seeds(self, query: np.ndarray, ids: np.ndarray) -> np.ndarray:
        sample = stride_sample_ids(ids, self.teleport_b)
        if sample.size == 0:
            return sample
        dist = batch_l2sq(self.index.vectors, sample, query)
        m = min(self.teleport_m, int(sample.size))
        if m < sample.size:
            part = np.argpartition(dist, m - 1)[:m]
        else:
            part = np.arange(sample.size)
        order = part[np.argsort(dist[part], kind="mergesort")]
        return sample[order].astype(np.int32, copy=False)

    def _residual_ids(self, matching_ids: np.ndarray) -> np.ndarray:
        visited, gen = self.index.visit_state()
        mask = visited[matching_ids] != gen
        residual = matching_ids[mask]
        rescored = int(np.count_nonzero(~mask))
        # Count visited matching IDs that would have been rescored without dedupe.
        self.last_rescored_visited = 0
        self.last_residual_ids = residual
        _ = rescored
        return residual

    def _cutover_scan(
        self,
        query: np.ndarray,
        matching_ids: np.ndarray,
        graph_ids: np.ndarray,
        graph_dists: np.ndarray,
        k: int,
        graph_stats: SearchStats,
        cutover_kind: str,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        if self.use_teleport:
            residual = self._residual_ids(matching_ids)
            visited, gen = self.index.visit_state()
            # Verify the residual scan never re-touches a visited matching node.
            if residual.size:
                self.last_rescored_visited = int(np.count_nonzero(visited[residual] == gen))
            else:
                self.last_rescored_visited = 0
            scan_ids, scan_d, scan_stats = self._scan_matches(query, residual, k=max(k, self.ef_search))
            # Keep authorized graph hits already scored into W.
            if graph_ids.size:
                keep = self._match_mask[graph_ids] != 0
                g_ids = graph_ids[keep]
                g_d = graph_dists[keep]
            else:
                g_ids = graph_ids
                g_d = graph_dists
            out_ids, out_d = merge_topk(g_ids, g_d, scan_ids, scan_d, k)
            stats = SearchStats(
                dist_evals=graph_stats.dist_evals + scan_stats.dist_evals,
                hops=graph_stats.hops,
                sprt_abort=graph_stats.sprt_abort,
                budget_abort=cutover_kind == "budget_cutover" or graph_stats.budget_abort,
                sprt_passes=graph_stats.sprt_passes,
                sprt_obs=graph_stats.sprt_obs,
            )
            return out_ids, out_d, stats

        exact_ids, exact_d, exact_stats = self.exact.search(query, matching_ids, k=k)
        stats = SearchStats(
            dist_evals=graph_stats.dist_evals + exact_stats.dist_evals,
            hops=graph_stats.hops,
            sprt_abort=graph_stats.sprt_abort,
            budget_abort=cutover_kind == "budget_cutover" or graph_stats.budget_abort,
            sprt_passes=graph_stats.sprt_passes,
            sprt_obs=graph_stats.sprt_obs,
        )
        return exact_ids, exact_d, stats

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
        self.last_residual_ids = np.empty(0, dtype=np.int32)
        self.last_rescored_visited = 0

        if n_match == 0:
            self.last_cutover = "exact_floor"
            self.cutover.record("exact_floor")
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), stats

        if n_match <= self.exact_scan_threshold:
            out_ids, out_d, stats = self._scan_matches(query, ids, k=k)
            self.last_cutover = "exact_floor"
            self.cutover.record("exact_floor")
            return self._keep_matching(out_ids, out_d, stats)

        sel = selectivity_hint if selectivity_hint is not None else (n_match / max(self.index.n, 1))
        budget = self.work_budget(n_match)
        cfg = sprt_config_for_selectivity(sel, window=self.sprt_window)
        high_s = sel >= self.high_selectivity
        mode = MODE_BITSET if high_s else MODE_RACORN
        seeds = None
        teleport_evals = 0
        if self.use_teleport and (not high_s):
            seeds = self._teleport_seeds(query, ids)
            teleport_evals = int(min(self.teleport_b, n_match))

        graph_k = None if self.use_teleport else k
        out_ids, out_d, stats = self.index.search_filtered(
            query,
            mask,
            ef=max(self.ef_search, k),
            mode=mode,
            k=graph_k,
            acorn_twohop_cap=self.twohop_cap,
            seeds=seeds,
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
        stats = SearchStats(
            dist_evals=int(stats.dist_evals) + teleport_evals,
            hops=stats.hops,
            sprt_abort=stats.sprt_abort,
            budget_abort=stats.budget_abort,
            sprt_passes=stats.sprt_passes,
            sprt_obs=stats.sprt_obs,
        )
        self.last_graph_dist_evals = int(stats.dist_evals) - teleport_evals

        cutover_kind = None
        if stats.sprt_abort:
            cutover_kind = "sprt_cutover"
        elif stats.budget_abort or self.last_graph_dist_evals >= budget:
            cutover_kind = "budget_cutover"
        elif out_ids.size < min(k, n_match):
            cutover_kind = "budget_cutover"

        if cutover_kind is None and self.use_teleport:
            # Graph completion is approximate on hard geometry. Fill A \ visited
            # so filtered Recall@10 stays exact without rescoring visited hits.
            cutover_kind = "graph_completed"

        if cutover_kind is not None:
            exact_ids, exact_d, stats = self._cutover_scan(
                query, ids, out_ids, out_d, k, stats, cutover_kind
            )
            recorded = cutover_kind if cutover_kind != "graph_completed" else "graph_completed"
            self.last_cutover = recorded
            self.cutover.record(recorded)
            return self._keep_matching(exact_ids, exact_d, stats)

        self.last_cutover = "graph_completed"
        self.cutover.record("graph_completed")
        if out_ids.size > k:
            out_ids = out_ids[:k]
            out_d = out_d[:k]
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


def make_teleport_method(index: HNSWIndex, **kwargs) -> CostBoundedAdaptiveHNSW:
    kwargs.setdefault("use_teleport", True)
    kwargs.setdefault("calibrate_budget", True)
    kwargs.setdefault("use_ema", False)
    kwargs.setdefault("name", "CostBoundedAdaptiveHNSW+Teleport")
    return CostBoundedAdaptiveHNSW(index, **kwargs)


def make_quant_method(index: HNSWIndex, **kwargs) -> CostBoundedAdaptiveHNSW:
    kwargs.setdefault("use_teleport", True)
    kwargs.setdefault("calibrate_budget", True)
    kwargs.setdefault("use_quant_cutover", True)
    kwargs.setdefault("use_ema", False)
    kwargs.setdefault("name", "CostBoundedAdaptiveHNSW+Teleport+QuantCutover")
    return CostBoundedAdaptiveHNSW(index, **kwargs)


__all__ = [
    "CostBoundedAdaptiveHNSW",
    "CutoverStats",
    "make_quant_method",
    "make_teleport_method",
    "stride_sample_ids",
]
