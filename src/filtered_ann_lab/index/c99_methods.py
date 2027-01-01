"""Compiled C99 filtered-ANN methods sharing one engine and L2 kernel."""

from __future__ import annotations

import time

import numpy as np

from filtered_ann_lab.c_kernels.loader import C99Engine
from filtered_ann_lab.index.cost_bounded import CutoverStats
from filtered_ann_lab.index.hnsw import SearchStats
from filtered_ann_lab.workloads.predicates import Predicate, PredicateIndex, bitmap_to_ids


class C99ExactSIMD:
    name = "ExactSIMD"

    def __init__(self, engine: C99Engine) -> None:
        self.engine = engine
        self.vectors = engine.vectors

    def search(self, query: np.ndarray, matching_ids: np.ndarray, k: int = 10):
        ids = np.asarray(matching_ids, dtype=np.int32)
        if ids.size == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        out_ids, out_d, evals = self.engine.exact_scan(query, ids, k=k)
        return out_ids, out_d, SearchStats(dist_evals=evals, hops=0)


class C99UpfrontQuantExactSIMD:
    name = "UpfrontQuantExactSIMD"

    def __init__(self, engine: C99Engine, rerank_k: int = 4000) -> None:
        self.engine = engine
        self.vectors = engine.vectors
        self.rerank_k = int(rerank_k)

    def nbytes(self) -> int:
        return int(self.vectors.nbytes) + int(self.engine.binary_nbytes())

    def search(
        self,
        query: np.ndarray,
        matching_ids: np.ndarray,
        k: int = 10,
        rerank_k: int | None = None,
    ):
        ids = np.asarray(matching_ids, dtype=np.int32)
        if ids.size == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        rk = self.rerank_k if rerank_k is None else int(rerank_k)
        out_ids, out_d, evals = self.engine.upfront_binary(query, ids, k=k, rerank_k=rk)
        return out_ids, out_d, SearchStats(dist_evals=evals, hops=0)


class C99UpfrontSQ4ExactSIMD:
    name = "UpfrontSQ4ExactSIMD"

    def __init__(self, engine: C99Engine, rerank_k: int = 4000) -> None:
        self.engine = engine
        self.vectors = engine.vectors
        self.rerank_k = int(rerank_k)

    def nbytes(self) -> int:
        return int(self.vectors.nbytes) + int(self.engine.sq4_nbytes())

    def search(
        self,
        query: np.ndarray,
        matching_ids: np.ndarray,
        k: int = 10,
        rerank_k: int | None = None,
    ):
        ids = np.asarray(matching_ids, dtype=np.int32)
        if ids.size == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        rk = self.rerank_k if rerank_k is None else int(rerank_k)
        out_ids, out_d, evals = self.engine.upfront_sq4(query, ids, k=k, rerank_k=rk)
        return out_ids, out_d, SearchStats(dist_evals=evals, hops=0)


class C99UpfrontSQ4FastScan:
    name = "UpfrontSQ4FastScan"

    def __init__(self, engine: C99Engine, rerank_k: int = 4000) -> None:
        self.engine = engine
        self.vectors = engine.vectors
        self.rerank_k = int(rerank_k)

    def nbytes(self) -> int:
        return int(self.vectors.nbytes) + int(self.engine.sq4_fastscan_nbytes())

    def search(
        self,
        query: np.ndarray,
        matching_ids: np.ndarray,
        k: int = 10,
        rerank_k: int | None = None,
    ):
        ids = np.asarray(matching_ids, dtype=np.int32)
        if ids.size == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        rk = self.rerank_k if rerank_k is None else int(rerank_k)
        out_ids, out_d, evals = self.engine.upfront_sq4_fastscan(query, ids, k=k, rerank_k=rk)
        return out_ids, out_d, SearchStats(dist_evals=evals, hops=0)


class C99BitsetHNSW:
    name = "BitsetHNSW"

    def __init__(self, engine: C99Engine, ef_search: int = 100) -> None:
        self.engine = engine
        self.ef_search = int(ef_search)

    def search(self, query: np.ndarray, match_mask: np.ndarray, k: int = 10):
        out_ids, out_d, evals, hops = self.engine.bitset_search(
            query, match_mask, ef=max(self.ef_search, k), k=k
        )
        return out_ids, out_d, SearchStats(dist_evals=evals, hops=hops)


class C99BudgetQuantHNSW:
    """C99 HNSW walk under a hard work budget, then residual 1-bit or 4-bit scan."""

    def __init__(
        self,
        engine: C99Engine,
        *,
        ef_search: int = 100,
        exact_scan_threshold: int = 2048,
        work_budget_alpha: float = 0.50,
        rerank_k: int = 4000,
        cutover_kind: str = "binary",
        calibrate_budget: bool = True,
        name: str | None = None,
    ) -> None:
        self.engine = engine
        self.ef_search = int(ef_search)
        self.exact_scan_threshold = int(exact_scan_threshold)
        self.work_budget_alpha = float(work_budget_alpha)
        self.rerank_k = int(rerank_k)
        self.cutover_kind = cutover_kind
        self.calibrate_budget = bool(calibrate_budget)
        self.name = name or (
            "BudgetSQ4HNSW" if cutover_kind == "sq4" else "BudgetQuantHNSW"
        )
        self.predicate_index: PredicateIndex | None = None
        self._match_ids = np.empty(0, dtype=np.int32)
        self._match_mask = np.zeros(engine.n, dtype=np.uint8)
        self.cutover = CutoverStats()
        self.last_cutover = "graph_completed"
        self.last_graph_dist_evals = 0
        self.r_hw = 1.0
        self.alpha_lat = work_budget_alpha
        self.calibration_seconds = 0.0
        if calibrate_budget:
            self.calibrate_hardware()

    def install_predicate_index(self, predicate_index: PredicateIndex) -> None:
        self.predicate_index = predicate_index

    def bind_matches(self, matching_ids: np.ndarray, matching_bitmap=None) -> None:
        ids = np.asarray(matching_ids, dtype=np.int32)
        mask = self._match_mask
        mask.fill(0)
        if ids.size:
            mask[ids] = 1
        self._match_ids = ids
        _ = matching_bitmap

    def evaluate_predicate(self, predicate: Predicate) -> np.ndarray:
        if self.predicate_index is None:
            raise RuntimeError("install_predicate_index() before evaluating predicates")
        bitmap = self.predicate_index.evaluate(predicate)
        ids = bitmap_to_ids(bitmap)
        self.bind_matches(ids, bitmap)
        return ids

    def work_budget(self, n_match: int) -> int:
        alpha = self.alpha_lat if self.calibrate_budget else self.work_budget_alpha
        return max(1, int(alpha * n_match))

    def index_nbytes(self) -> int:
        extra = self.engine.sq4_nbytes() if self.cutover_kind == "sq4" else self.engine.binary_nbytes()
        total = self.engine.graph_nbytes() + extra
        if self.predicate_index is not None:
            total += int(self.predicate_index.nbytes())
        return total

    def calibrate_hardware(self, n_probe: int = 1024) -> dict[str, float]:
        t0 = time.perf_counter()
        n = self.engine.n
        rng = np.random.default_rng(0)
        probe_n = int(min(max(n_probe, 64), n))
        ids = rng.choice(n, size=probe_n, replace=False).astype(np.int32)
        query = self.engine.vectors[int(ids[0])]
        self.engine.exact_scan(query, ids, k=10)
        t_simd0 = time.perf_counter()
        reps = 4
        for _ in range(reps):
            self.engine.exact_scan(query, ids, k=10)
        t_simd = (time.perf_counter() - t_simd0) / float(reps * probe_n)
        q2 = np.ascontiguousarray(self.engine.vectors[int(ids[min(1, probe_n - 1)])], dtype=np.float32)
        self.engine.unfiltered_search(q2, ef=self.ef_search, k=10)
        t_g0 = time.perf_counter()
        dist_total = 0
        for i in range(3):
            qq = self.engine.vectors[int(i % n)]
            _, _, evals, _ = self.engine.unfiltered_search(qq, ef=self.ef_search, k=10)
            dist_total += max(int(evals), 1)
        t_graph = (time.perf_counter() - t_g0) / float(max(dist_total, 1))
        r_hw = float(t_graph / max(t_simd, 1e-12))
        r_hw = float(min(max(r_hw, 0.25), 16.0))
        alpha = float(min(max(0.25 / r_hw, 0.08), 0.50))
        self.r_hw = r_hw
        self.alpha_lat = alpha
        if self.calibrate_budget:
            self.work_budget_alpha = alpha
        self.calibration_seconds = time.perf_counter() - t0
        return {"r_hw": self.r_hw, "alpha_lat": self.alpha_lat}

    def _floor_scan(self, query: np.ndarray, ids: np.ndarray, k: int):
        n_ids = int(ids.shape[0])
        if n_ids > 4096:
            rk = min(max(self.rerank_k, 2000), max(2000, n_ids // 2))
            if self.cutover_kind == "sq4":
                out_ids, out_d, evals = self.engine.upfront_sq4(query, ids, k=k, rerank_k=rk)
            else:
                out_ids, out_d, evals = self.engine.upfront_binary(query, ids, k=k, rerank_k=rk)
            return out_ids, out_d, SearchStats(dist_evals=evals)
        out_ids, out_d, evals = self.engine.exact_scan(query, ids, k=k)
        return out_ids, out_d, SearchStats(dist_evals=evals)

    def search(
        self,
        query: np.ndarray,
        k: int = 10,
        predicate: Predicate | None = None,
        selectivity_hint: float | None = None,
    ):
        if predicate is not None:
            self.evaluate_predicate(predicate)
        ids = self._match_ids
        mask = self._match_mask
        n_match = int(ids.shape[0])
        self.last_graph_dist_evals = 0
        if n_match == 0:
            self.last_cutover = "exact_floor"
            self.cutover.record("exact_floor")
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), SearchStats()
        if n_match <= self.exact_scan_threshold:
            out_ids, out_d, stats = self._floor_scan(query, ids, k=k)
            self.last_cutover = "exact_floor"
            self.cutover.record("exact_floor")
            return out_ids, out_d, stats
        _ = selectivity_hint
        budget = self.work_budget(n_match)
        kind = 1 if self.cutover_kind == "sq4" else 0
        out_ids, out_d, evals, hops, graph_evals, budget_abort, cut_code = self.engine.budget_search(
            query,
            mask,
            ids,
            ef=max(self.ef_search, k),
            k=k,
            dist_budget=budget,
            rerank_k=self.rerank_k,
            cutover_kind=kind,
        )
        self.last_graph_dist_evals = int(graph_evals)
        cutover_kind = "budget_cutover" if cut_code == 1 else "graph_completed"
        self.last_cutover = cutover_kind
        self.cutover.record(cutover_kind)
        stats = SearchStats(
            dist_evals=int(evals),
            hops=int(hops),
            budget_abort=bool(budget_abort),
        )
        if out_ids.size:
            keep = mask[out_ids] != 0
            if not bool(np.all(keep)):
                out_ids, out_d = out_ids[keep], out_d[keep]
        return out_ids, out_d, stats


def make_c99_budget_quant(engine: C99Engine, **kwargs) -> C99BudgetQuantHNSW:
    kwargs.setdefault("name", "BudgetQuantHNSW")
    kwargs.setdefault("cutover_kind", "binary")
    return C99BudgetQuantHNSW(engine, **kwargs)


def make_c99_budget_sq4(engine: C99Engine, **kwargs) -> C99BudgetQuantHNSW:
    kwargs.setdefault("name", "BudgetSQ4HNSW")
    kwargs.setdefault("cutover_kind", "sq4")
    return C99BudgetQuantHNSW(engine, **kwargs)
