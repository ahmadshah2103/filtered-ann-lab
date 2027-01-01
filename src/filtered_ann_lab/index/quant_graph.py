"""QuantGraphBudgetHNSW: HNSW traversal on the packed 1-bit sidecar.

The shared HNSW topology is unchanged (built with FP32 L2). Query-time greedy
descent and layer-0 beam search score candidates with packed Hamming/popcount
against the same 1-bit sidecar as BudgetQuantHNSW, so the method adds 0 extra
RAM beyond that sidecar. Search is:

  Roaring predicate index -> upfront floor for tiny |A|
  -> 1-bit HNSW walk under ``dist_evals <= alpha * |A|``
  -> 1-bit packed scan of ``A \\ visited`` on budget exhaustion (and, by
     default, after graph completion so Recall@10 stays comparable)
  -> top-``4k`` 1-bit candidates -> exact FP32 rerank.
"""

from __future__ import annotations

import time

import numpy as np
from numba import njit

from filtered_ann_lab.index.cost_bounded import CutoverStats
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats
from filtered_ann_lab.index.kernels import (
    BATCH_CAP,
    MODE_BITSET,
    MODE_RACORN,
    _extract_sorted,
    _layer_neighbors,
    maxheap_pop,
    maxheap_push,
    minheap_pop,
    minheap_push,
)
from filtered_ann_lab.index.quant import (
    QuantizedSidecar,
    _popcount64,
    pack_query_signs,
)
from filtered_ann_lab.workloads.predicates import (
    Predicate,
    PredicateIndex,
    bitmap_to_ids,
    roaring_nbytes,
)


@njit(cache=True)
def hamming_row(packed: np.ndarray, i: int, query_words: np.ndarray) -> float:
    acc = 0
    n_words = packed.shape[1]
    for w in range(n_words):
        acc += _popcount64(packed[i, w] ^ query_words[w])
    return float(acc)


@njit(cache=True)
def hamming_batch_ids(
    packed: np.ndarray,
    query_words: np.ndarray,
    ids: np.ndarray,
    n_ids: int,
    out_d: np.ndarray,
) -> None:
    for t in range(n_ids):
        out_d[t] = hamming_row(packed, int(ids[t]), query_words)


@njit(cache=True)
def greedy_closest_hamming(
    packed: np.ndarray,
    query_words: np.ndarray,
    entry: int,
    layer: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    neigh_u: np.ndarray,
    deg_u: np.ndarray,
    dist_evals: np.ndarray,
    dist_budget: int,
    budget_abort: np.ndarray,
) -> tuple[int, float]:
    cur = entry
    if dist_budget > 0 and dist_evals[0] >= dist_budget:
        budget_abort[0] = 1
        return cur, 1.0e30
    cur_d = hamming_row(packed, cur, query_words)
    dist_evals[0] += 1
    improved = True
    hops = 0
    batch_ids = np.empty(BATCH_CAP, dtype=np.int32)
    batch_d = np.empty(BATCH_CAP, dtype=np.float64)
    while improved and hops < 64:
        if dist_budget > 0 and dist_evals[0] >= dist_budget:
            budget_abort[0] = 1
            break
        improved = False
        hops += 1
        neigh, deg = _layer_neighbors(cur, layer, neigh0, deg0, neigh_u, deg_u)
        n_batch = 0
        for j in range(deg):
            nb = int(neigh[j])
            if nb < 0:
                continue
            if n_batch < BATCH_CAP:
                batch_ids[n_batch] = nb
                n_batch += 1
        if dist_budget > 0 and dist_evals[0] + n_batch > dist_budget:
            n_batch = dist_budget - dist_evals[0]
            if n_batch < 0:
                n_batch = 0
            budget_abort[0] = 1
        if n_batch > 0:
            hamming_batch_ids(packed, query_words, batch_ids, n_batch, batch_d)
            dist_evals[0] += n_batch
            for t in range(n_batch):
                d = batch_d[t]
                if d < cur_d:
                    cur_d = d
                    cur = int(batch_ids[t])
                    improved = True
        if budget_abort[0] != 0:
            break
    return cur, cur_d


@njit(cache=True)
def search_layer_filtered_hamming(
    packed: np.ndarray,
    query_words: np.ndarray,
    entries: np.ndarray,
    n_entries: int,
    ef: int,
    authorized: np.ndarray,
    mode: int,
    acorn_twohop_cap: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    visited: np.ndarray,
    visit_gen: int,
    cand_d: np.ndarray,
    cand_i: np.ndarray,
    res_d: np.ndarray,
    res_i: np.ndarray,
    dist_evals: np.ndarray,
    hops_out: np.ndarray,
    dist_budget: int,
    budget_abort: np.ndarray,
    racorn_b: float,
) -> int:
    cand_size = 0
    res_size = 0
    hops = 0
    budget_abort[0] = 0
    allow_unauth = mode != MODE_RACORN
    batch_ids = np.empty(BATCH_CAP, dtype=np.int32)
    batch_d = np.empty(BATCH_CAP, dtype=np.float64)
    twohop_ids = np.empty(BATCH_CAP, dtype=np.int32)
    fail1 = np.empty(BATCH_CAP, dtype=np.int32)

    for e in range(n_entries):
        ep = int(entries[e])
        if ep < 0 or visited[ep] == visit_gen:
            continue
        visited[ep] = visit_gen
        if dist_budget > 0 and dist_evals[0] >= dist_budget:
            budget_abort[0] = 1
            hops_out[0] += hops
            return res_size
        d = hamming_row(packed, ep, query_words)
        dist_evals[0] += 1
        cand_size = minheap_push(cand_d, cand_i, cand_size, d, ep)
        if authorized[ep] != 0:
            res_size = maxheap_push(res_d, res_i, res_size, d, ep)

    while cand_size > 0:
        if budget_abort[0] != 0:
            break
        cand_size, c_dist, c = minheap_pop(cand_d, cand_i, cand_size)
        worst = res_d[0] if res_size > 0 else 1.0e30
        if c_dist > worst and res_size >= ef:
            break
        hops += 1
        deg = int(deg0[c])

        if mode == MODE_RACORN:
            n_unvisited = 0
            n_c1 = 0
            n_f1 = 0
            n_batch = 0
            for j in range(deg):
                nb = int(neigh0[c, j])
                if nb < 0 or visited[nb] == visit_gen:
                    continue
                n_unvisited += 1
                visited[nb] = visit_gen
                if n_batch < BATCH_CAP:
                    batch_ids[n_batch] = nb
                    n_batch += 1
                if authorized[nb] != 0:
                    n_c1 += 1
                elif n_f1 < BATCH_CAP:
                    fail1[n_f1] = nb
                    n_f1 += 1
            if n_batch > 0:
                if dist_budget > 0 and dist_evals[0] + n_batch > dist_budget:
                    remain = dist_budget - dist_evals[0]
                    if remain < 0:
                        remain = 0
                    n_batch = remain
                    budget_abort[0] = 1
                if n_batch > 0:
                    hamming_batch_ids(packed, query_words, batch_ids, n_batch, batch_d)
                    dist_evals[0] += n_batch
                    for t in range(n_batch):
                        nb = int(batch_ids[t])
                        d = batch_d[t]
                        is_auth = authorized[nb] != 0
                        worst = res_d[0] if res_size > 0 else 1.0e30
                        if d < worst or res_size < ef:
                            if cand_size < cand_d.shape[0] - 1:
                                cand_size = minheap_push(cand_d, cand_i, cand_size, d, nb)
                            if is_auth:
                                if res_size < ef:
                                    res_size = maxheap_push(res_d, res_i, res_size, d, nb)
                                elif d < res_d[0]:
                                    res_size, _, _ = maxheap_pop(res_d, res_i, res_size)
                                    res_size = maxheap_push(res_d, res_i, res_size, d, nb)
            tau = int(racorn_b * n_unvisited)
            if tau < 0:
                tau = 0
            if n_c1 < tau and res_size < ef and budget_abort[0] == 0:
                raw2 = 0
                for t in range(n_f1):
                    src = int(fail1[t])
                    deg2 = int(deg0[src])
                    for u in range(deg2):
                        nb2 = int(neigh0[src, u])
                        if nb2 < 0 or visited[nb2] == visit_gen:
                            continue
                        if raw2 < BATCH_CAP:
                            twohop_ids[raw2] = nb2
                            raw2 += 1
                cap2 = acorn_twohop_cap if acorn_twohop_cap > 0 else 16
                n_take = raw2 if raw2 < cap2 else cap2
                n_score = 0
                if raw2 > 0 and n_take > 0:
                    stride = max(1, raw2 // n_take)
                    t = 0
                    while t < raw2 and n_score < n_take:
                        nb2 = int(twohop_ids[t])
                        t += stride
                        if visited[nb2] == visit_gen:
                            continue
                        visited[nb2] = visit_gen
                        batch_ids[n_score] = nb2
                        n_score += 1
                if n_score > 0:
                    if dist_budget > 0 and dist_evals[0] + n_score > dist_budget:
                        remain = dist_budget - dist_evals[0]
                        if remain < 0:
                            remain = 0
                        n_score = remain
                        budget_abort[0] = 1
                    if n_score > 0:
                        hamming_batch_ids(packed, query_words, batch_ids, n_score, batch_d)
                        dist_evals[0] += n_score
                        for t in range(n_score):
                            nb = int(batch_ids[t])
                            d = batch_d[t]
                            is_auth = authorized[nb] != 0
                            worst = res_d[0] if res_size > 0 else 1.0e30
                            if d < worst or res_size < ef:
                                if cand_size < cand_d.shape[0] - 1:
                                    cand_size = minheap_push(cand_d, cand_i, cand_size, d, nb)
                                if is_auth:
                                    if res_size < ef:
                                        res_size = maxheap_push(res_d, res_i, res_size, d, nb)
                                    elif d < res_d[0]:
                                        res_size, _, _ = maxheap_pop(res_d, res_i, res_size)
                                        res_size = maxheap_push(res_d, res_i, res_size, d, nb)
        else:
            n_batch = 0
            for j in range(deg):
                nb = int(neigh0[c, j])
                if nb < 0 or visited[nb] == visit_gen:
                    continue
                is_auth = authorized[nb] != 0
                if (not is_auth) and (not allow_unauth):
                    visited[nb] = visit_gen
                    continue
                visited[nb] = visit_gen
                if n_batch < BATCH_CAP:
                    batch_ids[n_batch] = nb
                    n_batch += 1
            if n_batch > 0:
                if dist_budget > 0 and dist_evals[0] + n_batch > dist_budget:
                    remain = dist_budget - dist_evals[0]
                    if remain < 0:
                        remain = 0
                    n_batch = remain
                    budget_abort[0] = 1
                if n_batch > 0:
                    hamming_batch_ids(packed, query_words, batch_ids, n_batch, batch_d)
                    dist_evals[0] += n_batch
                    for t in range(n_batch):
                        nb = int(batch_ids[t])
                        d = batch_d[t]
                        is_auth = authorized[nb] != 0
                        worst = res_d[0] if res_size > 0 else 1.0e30
                        if d < worst or res_size < ef:
                            if cand_size < cand_d.shape[0] - 1:
                                cand_size = minheap_push(cand_d, cand_i, cand_size, d, nb)
                            if is_auth:
                                if res_size < ef:
                                    res_size = maxheap_push(res_d, res_i, res_size, d, nb)
                                elif d < res_d[0]:
                                    res_size, _, _ = maxheap_pop(res_d, res_i, res_size)
                                    res_size = maxheap_push(res_d, res_i, res_size, d, nb)

        if budget_abort[0] != 0:
            break

    hops_out[0] += hops
    return res_size


@njit(cache=True)
def knn_search_filtered_hamming(
    packed: np.ndarray,
    query_words: np.ndarray,
    entry: int,
    max_level: int,
    ef: int,
    authorized: np.ndarray,
    mode: int,
    acorn_twohop_cap: int,
    neigh0: np.ndarray,
    deg0: np.ndarray,
    neigh_u: np.ndarray,
    deg_u: np.ndarray,
    visited: np.ndarray,
    visit_gen_box: np.ndarray,
    cand_d: np.ndarray,
    cand_i: np.ndarray,
    res_d: np.ndarray,
    res_i: np.ndarray,
    dist_evals: np.ndarray,
    hops_out: np.ndarray,
    entries_buf: np.ndarray,
    out_ids: np.ndarray,
    out_dists: np.ndarray,
    dist_budget: int,
    budget_abort: np.ndarray,
    racorn_b: float,
) -> int:
    dist_evals[0] = 0
    hops_out[0] = 0
    budget_abort[0] = 0
    if entry < 0:
        return 0
    cur = entry
    for layer in range(max_level, 0, -1):
        if dist_budget > 0 and dist_evals[0] >= dist_budget:
            budget_abort[0] = 1
            return 0
        cur, _ = greedy_closest_hamming(
            packed,
            query_words,
            cur,
            layer,
            neigh0,
            deg0,
            neigh_u,
            deg_u,
            dist_evals,
            dist_budget,
            budget_abort,
        )
        if budget_abort[0] != 0:
            break
    visit_gen_box[0] += 1
    if visit_gen_box[0] >= 2_000_000_000:
        visited[:] = 0
        visit_gen_box[0] = 1
    entries_buf[0] = cur
    res_size = search_layer_filtered_hamming(
        packed,
        query_words,
        entries_buf,
        1,
        ef,
        authorized,
        mode,
        acorn_twohop_cap,
        neigh0,
        deg0,
        visited,
        visit_gen_box[0],
        cand_d,
        cand_i,
        res_d,
        res_i,
        dist_evals,
        hops_out,
        dist_budget,
        budget_abort,
        racorn_b,
    )
    return _extract_sorted(res_size, res_i, res_d, out_ids, out_dists)


class QuantGraphBudgetHNSW:
    """1-bit HNSW walk + hard work budget + residual 1-bit scan + FP32 rerank."""

    def __init__(
        self,
        index: HNSWIndex,
        *,
        sidecar: QuantizedSidecar | None = None,
        ef_search: int = 100,
        exact_scan_threshold: int = 2048,
        high_selectivity: float = 0.20,
        work_budget_alpha: float = 1.0,
        sidecar_kind: str = "binary",
        rerank_k: int = 4000,
        calibrate_budget: bool = True,
        residual_on_complete: bool = True,
        floor_kind: str = "auto",
        twohop_cap: int = 16,
        racorn_b: float = 2.0,
        latency_beta: float = 0.25,
        name: str | None = None,
    ) -> None:
        self.index = index
        self.ef_search = int(ef_search)
        self.exact_scan_threshold = int(exact_scan_threshold)
        self.high_selectivity = float(high_selectivity)
        self.work_budget_alpha = float(work_budget_alpha)
        self.rerank_k = int(rerank_k)
        self.calibrate_budget = bool(calibrate_budget)
        self.residual_on_complete = bool(residual_on_complete)
        self.floor_kind = floor_kind
        self.twohop_cap = int(twohop_cap)
        self.racorn_b = float(racorn_b)
        self.latency_beta = float(latency_beta)
        self.name = name or "QuantGraphBudgetHNSW"
        self.sidecar = sidecar if sidecar is not None else QuantizedSidecar(
            index.vectors, kind=sidecar_kind, rerank_k=self.rerank_k
        )
        self.exact = ExactSIMD(index.vectors)
        n = index.n
        cap = max(self.ef_search * 32, 4096)
        self._visited = np.zeros(n, dtype=np.int32)
        self._visit_gen = np.zeros(1, dtype=np.int32)
        self._cand_d = np.empty(cap, dtype=np.float64)
        self._cand_i = np.empty(cap, dtype=np.int32)
        self._res_d = np.empty(cap, dtype=np.float64)
        self._res_i = np.empty(cap, dtype=np.int32)
        self._dist_evals = np.zeros(1, dtype=np.int64)
        self._hops = np.zeros(1, dtype=np.int32)
        self._entries = np.empty(64, dtype=np.int32)
        self._out_ids = np.empty(cap, dtype=np.int32)
        self._out_dists = np.empty(cap, dtype=np.float64)
        self._budget_abort = np.zeros(1, dtype=np.int32)
        self._query_words = np.empty((index.dim + 63) // 64, dtype=np.uint64)
        self._mask_workspace = np.zeros(n, dtype=np.uint8)
        self.predicate_index: PredicateIndex | None = None
        self._match_ids = np.empty(0, dtype=np.int32)
        self._match_mask = np.zeros(n, dtype=np.uint8)
        self._match_bitmap = None
        self.cutover = CutoverStats()
        self.last_cutover = "graph_completed"
        self.last_graph_dist_evals = 0
        self.last_residual_ids = np.empty(0, dtype=np.int32)
        self.last_rescored_visited = 0
        self.r_hw = 1.0
        self.alpha_lat = work_budget_alpha
        self.calibration_seconds = 0.0
        self.floor_fp32_ms = 0.0
        self.floor_quant_ms = 0.0
        self.use_fp32_floor = True
        if calibrate_budget:
            self.calibrate_hardware()
        self.calibrate_floor()

    def index_nbytes(self) -> int:
        total = self.index.graph_nbytes()
        if self.predicate_index is not None:
            total += self.predicate_index.nbytes()
        if self._match_bitmap is not None:
            total += roaring_nbytes(self._match_bitmap)
        total += self.sidecar.nbytes()
        return total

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

    def work_budget(self, n_match: int) -> int:
        alpha = self.alpha_lat if self.calibrate_budget else self.work_budget_alpha
        return max(1, int(alpha * n_match))

    def visit_state(self) -> tuple[np.ndarray, int]:
        return self._visited, int(self._visit_gen[0])

    def calibrate_hardware(self, n_probe: int = 1024, n_graph: int = 3) -> dict[str, float]:
        """r_hw = t_1bit_graph_eval / t_1bit_scan_eval; alpha_lat from that ratio."""
        t0 = time.perf_counter()
        n = self.index.n
        rng = np.random.default_rng(0)
        probe_n = int(min(max(n_probe, 64), n))
        ids = rng.choice(n, size=probe_n, replace=False).astype(np.int32)
        query = np.ascontiguousarray(self.index.vectors[int(ids[0])], dtype=np.float32)
        pack_query_signs(query, self._query_words)
        ham = np.empty(probe_n, dtype=np.float64)
        hamming_batch_ids(self.sidecar.packed, self._query_words, ids, probe_n, ham)
        t_scan0 = time.perf_counter()
        reps = 4
        for _ in range(reps):
            hamming_batch_ids(self.sidecar.packed, self._query_words, ids, probe_n, ham)
        t_scan = (time.perf_counter() - t_scan0) / float(reps * probe_n)

        dummy_auth = np.ones(n, dtype=np.uint8)
        self._ensure_graph_search(query, dummy_auth, ef=self.ef_search, mode=MODE_BITSET, budget=0)
        t_g0 = time.perf_counter()
        dist_total = 0
        graph_reps = max(1, min(n_graph, 4))
        for i in range(graph_reps):
            qq = np.ascontiguousarray(self.index.vectors[int(i % n)], dtype=np.float32)
            _, _, stats = self._ensure_graph_search(
                qq, dummy_auth, ef=self.ef_search, mode=MODE_BITSET, budget=0
            )
            dist_total += max(int(stats.dist_evals), 1)
        t_graph = (time.perf_counter() - t_g0) / float(max(dist_total, 1))

        r_hw = float(t_graph / max(t_scan, 1e-12))
        r_hw = float(min(max(r_hw, 0.25), 16.0))
        alpha = float(self.latency_beta / r_hw)
        # 1-bit graph steps can be cheaper than a gathered scan, so allow a
        # slightly wider alpha band than the FP32 BudgetQuantHNSW clamp of 0.50.
        alpha = float(min(max(alpha, 0.08), 0.75))
        self.r_hw = r_hw
        self.alpha_lat = alpha
        if self.calibrate_budget:
            self.work_budget_alpha = alpha
        self.calibration_seconds = time.perf_counter() - t0
        return {
            "r_hw": self.r_hw,
            "alpha_lat": self.alpha_lat,
            "t_scan_eval": t_scan,
            "t_graph_eval": t_graph,
            "calibration_seconds": self.calibration_seconds,
        }

    def calibrate_floor(self, n_probe: int = 2048) -> dict[str, float | bool | str]:
        """Pick FP32 vs 1-bit+rerank for the tiny-|A| floor by measured latency."""
        n = self.index.n
        take = int(min(max(n_probe, 64), n, max(self.exact_scan_threshold, 64)))
        ids = np.arange(take, dtype=np.int32)
        query = np.ascontiguousarray(self.index.vectors[0], dtype=np.float32)
        self.exact.search(query, ids, k=10)
        self.sidecar.search(query, ids, k=10, rerank_k=min(self.rerank_k, take))
        t0 = time.perf_counter()
        for _ in range(3):
            self.exact.search(query, ids, k=10)
        self.floor_fp32_ms = (time.perf_counter() - t0) * 1000.0 / 3.0
        t1 = time.perf_counter()
        for _ in range(3):
            self.sidecar.search(query, ids, k=10, rerank_k=min(self.rerank_k, take))
        self.floor_quant_ms = (time.perf_counter() - t1) * 1000.0 / 3.0
        if self.floor_kind == "fp32":
            self.use_fp32_floor = True
        elif self.floor_kind == "quant":
            self.use_fp32_floor = False
        else:
            # Prefer FP32 on the floor when it is within 10% of 1-bit+rerank:
            # the floor is the exact path and tiny |A| is already cheap.
            self.use_fp32_floor = self.floor_fp32_ms <= self.floor_quant_ms * 1.10
        return {
            "floor_fp32_ms": self.floor_fp32_ms,
            "floor_quant_ms": self.floor_quant_ms,
            "use_fp32_floor": self.use_fp32_floor,
            "floor_kind": self.floor_kind,
        }

    def _ensure_graph_search(
        self,
        query: np.ndarray,
        mask: np.ndarray,
        *,
        ef: int,
        mode: int,
        budget: int,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        q = np.ascontiguousarray(query, dtype=np.float32)
        pack_query_signs(q, self._query_words)
        auth = np.ascontiguousarray(mask, dtype=np.uint8)
        n_found = knn_search_filtered_hamming(
            self.sidecar.packed,
            self._query_words,
            int(self.index.entry_point),
            int(self.index.max_level),
            int(ef),
            auth,
            int(mode),
            int(self.twohop_cap),
            self.index.neigh0,
            self.index.deg0,
            self.index.neigh_u,
            self.index.deg_u,
            self._visited,
            self._visit_gen,
            self._cand_d,
            self._cand_i,
            self._res_d,
            self._res_i,
            self._dist_evals,
            self._hops,
            self._entries,
            self._out_ids,
            self._out_dists,
            int(budget),
            self._budget_abort,
            float(self.racorn_b),
        )
        ids = self._out_ids[:n_found].copy()
        dists = self._out_dists[:n_found].copy()
        stats = SearchStats(
            dist_evals=int(self._dist_evals[0]),
            hops=int(self._hops[0]),
            budget_abort=bool(self._budget_abort[0]),
        )
        return ids, dists, stats

    def _scan_floor(
        self, query: np.ndarray, ids: np.ndarray, k: int
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        if self.use_fp32_floor or int(ids.shape[0]) <= 64:
            return self.exact.search(query, ids, k=k)
        return self.sidecar.search(query, ids, k=k, rerank_k=self.rerank_k)

    def _residual_ids(self, matching_ids: np.ndarray) -> np.ndarray:
        visited, gen = self.visit_state()
        mask = visited[matching_ids] != gen
        residual = matching_ids[mask]
        self.last_rescored_visited = int(np.count_nonzero(~mask))
        self.last_residual_ids = residual
        return residual

    def _visited_matching_ids(self, matching_ids: np.ndarray) -> np.ndarray:
        visited, gen = self.visit_state()
        if matching_ids.size == 0:
            return matching_ids
        return matching_ids[visited[matching_ids] == gen]

    def _collect_rerank_pool(
        self,
        query: np.ndarray,
        matching_ids: np.ndarray,
        graph_ids: np.ndarray,
        residual_ids: np.ndarray,
        k: int,
    ) -> tuple[np.ndarray, np.ndarray, int]:
        """Keep the best 1-bit candidates from visited matches ∪ residual, then FP32 rerank.

        The layer-0 result heap is only ``efSearch`` wide. Dropping visited matching
        nodes that missed that heap loses true neighbors under 1-bit ranking, so the
        pool retains visited matches (already Hamming-scored during traversal) plus
        residual hits, then keeps top-``max(4k, efSearch)``.
        """
        pool_ids = []
        visited_match = self._visited_matching_ids(matching_ids)
        if visited_match.size:
            pool_ids.append(visited_match)
        elif graph_ids.size:
            keep = self._match_mask[graph_ids] != 0
            g_ids = graph_ids[keep]
            if g_ids.size:
                pool_ids.append(g_ids)
        n_scan = 0
        if residual_ids.size:
            scores = self.sidecar._score_ids(query, residual_ids)
            n_scan = int(residual_ids.shape[0])
            take = min(max(self.rerank_k, self.ef_search, k), int(residual_ids.shape[0]))
            if take < residual_ids.shape[0]:
                part = np.argpartition(scores, take - 1)[:take]
            else:
                part = np.arange(residual_ids.shape[0])
            pool_ids.append(residual_ids[part])
        if not pool_ids:
            empty_i = np.empty(0, dtype=np.int32)
            empty_d = np.empty(0, dtype=np.float64)
            return empty_i, empty_d, n_scan
        cand = np.unique(np.concatenate(pool_ids).astype(np.int32, copy=False))
        ham = self.sidecar._score_ids(query, cand)
        n_scan += int(cand.shape[0])
        keep_n = min(max(self.rerank_k, self.ef_search, k), int(cand.shape[0]))
        if keep_n < cand.shape[0]:
            part = np.argpartition(ham, keep_n - 1)[:keep_n]
            cand = cand[part]
        out_ids, out_d, stats = self.exact.search(query, cand, k=k)
        return out_ids, out_d, n_scan + int(stats.dist_evals)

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
            out_ids, out_d, stats = self._scan_floor(query, ids, k=k)
            self.last_cutover = "exact_floor"
            self.cutover.record("exact_floor")
            return self._keep_matching(out_ids, out_d, stats)

        sel = selectivity_hint if selectivity_hint is not None else (n_match / max(self.index.n, 1))
        budget = self.work_budget(n_match)
        high_s = sel >= self.high_selectivity
        mode = MODE_BITSET if high_s else MODE_RACORN
        graph_ids, graph_d, stats = self._ensure_graph_search(
            query, mask, ef=max(self.ef_search, k), mode=mode, budget=budget
        )
        self.last_graph_dist_evals = int(stats.dist_evals)

        matching_hits = 0
        if graph_ids.size:
            matching_hits = int(np.count_nonzero(mask[graph_ids] != 0))

        if stats.budget_abort or self.last_graph_dist_evals >= budget:
            cutover_kind = "budget_cutover"
        elif matching_hits < min(k, n_match):
            cutover_kind = "budget_cutover"
        else:
            cutover_kind = "graph_completed"

        do_residual = cutover_kind == "budget_cutover" or self.residual_on_complete
        if do_residual:
            residual = self._residual_ids(ids)
        else:
            residual = np.empty(0, dtype=np.int32)
            self.last_residual_ids = residual
            visited, gen = self.visit_state()
            if ids.size:
                self.last_rescored_visited = int(np.count_nonzero(visited[ids] == gen))

        out_ids, out_d, extra_evals = self._collect_rerank_pool(
            query, ids, graph_ids, residual, k
        )
        stats = SearchStats(
            dist_evals=int(stats.dist_evals) + int(extra_evals),
            hops=stats.hops,
            budget_abort=cutover_kind == "budget_cutover" or stats.budget_abort,
        )
        self.last_cutover = cutover_kind
        self.cutover.record(cutover_kind)
        _ = graph_d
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


def make_quant_graph_method(index: HNSWIndex, **kwargs) -> QuantGraphBudgetHNSW:
    kwargs.setdefault("name", "QuantGraphBudgetHNSW")
    return QuantGraphBudgetHNSW(index, **kwargs)


__all__ = [
    "QuantGraphBudgetHNSW",
    "hamming_batch_ids",
    "hamming_row",
    "knn_search_filtered_hamming",
    "make_quant_graph_method",
]
