"""Controllable HNSW graph with full visibility into neighbors, hops, and distances."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from filtered_ann_lab.index import kernels


@dataclass
class SearchStats:
    dist_evals: int = 0
    hops: int = 0
    sprt_abort: bool = False
    budget_abort: bool = False
    sprt_passes: int = 0
    sprt_obs: int = 0


@dataclass
class HNSWIndex:
    """Plain HNSW over a frozen vector matrix. Shared by every graph method."""

    vectors: np.ndarray
    m: int = 16
    ef_construction: int = 200
    max_level_cap: int = 8
    seed: int = 0
    neigh0: np.ndarray = field(init=False)
    deg0: np.ndarray = field(init=False)
    neigh_u: np.ndarray = field(init=False)
    deg_u: np.ndarray = field(init=False)
    levels: np.ndarray = field(init=False)
    entry_point: int = field(default=-1, init=False)
    max_level: int = field(default=-1, init=False)
    _visited: np.ndarray = field(init=False, repr=False)
    _visit_gen: np.ndarray = field(init=False, repr=False)
    _cand_d: np.ndarray = field(init=False, repr=False)
    _cand_i: np.ndarray = field(init=False, repr=False)
    _res_d: np.ndarray = field(init=False, repr=False)
    _res_i: np.ndarray = field(init=False, repr=False)
    _dist_evals: np.ndarray = field(init=False, repr=False)
    _hops: np.ndarray = field(init=False, repr=False)
    _entries: np.ndarray = field(init=False, repr=False)
    _out_ids: np.ndarray = field(init=False, repr=False)
    _out_dists: np.ndarray = field(init=False, repr=False)
    _scratch_ids: np.ndarray = field(init=False, repr=False)
    _scratch_d: np.ndarray = field(init=False, repr=False)
    _selected: np.ndarray = field(init=False, repr=False)
    _sprt_abort: np.ndarray = field(init=False, repr=False)
    _budget_abort: np.ndarray = field(init=False, repr=False)
    _pass_obs: np.ndarray = field(init=False, repr=False)
    _built: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        vecs = np.asarray(self.vectors, dtype=np.float32)
        if vecs.ndim != 2:
            raise ValueError("vectors must be a 2-D array")
        self.vectors = np.ascontiguousarray(vecs)
        n = self.vectors.shape[0]
        m_max0 = self.m * 2
        cap = max(self.ef_construction * 32, 4096)
        self.neigh0 = np.full((n, m_max0), -1, dtype=np.int32)
        self.deg0 = np.zeros(n, dtype=np.int32)
        self.neigh_u = np.full((self.max_level_cap, n, self.m), -1, dtype=np.int32)
        self.deg_u = np.zeros((self.max_level_cap, n), dtype=np.int32)
        self.levels = np.zeros(n, dtype=np.int32)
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
        scratch = max(m_max0 + 2, self.ef_construction + 2, 64)
        self._scratch_ids = np.empty(scratch, dtype=np.int32)
        self._scratch_d = np.empty(scratch, dtype=np.float64)
        self._selected = np.empty(m_max0, dtype=np.int32)
        self._sprt_abort = np.zeros(1, dtype=np.int32)
        self._budget_abort = np.zeros(1, dtype=np.int32)
        self._pass_obs = np.zeros(2, dtype=np.int32)
        self._naive_ring = np.zeros(64, dtype=np.int32)
        self._naive_meta = np.zeros(4, dtype=np.int32)

    @property
    def n(self) -> int:
        return int(self.vectors.shape[0])

    @property
    def dim(self) -> int:
        return int(self.vectors.shape[1])

    @property
    def m_max0(self) -> int:
        return self.m * 2

    def neighbors(self, node: int, layer: int = 0) -> np.ndarray:
        if layer == 0:
            d = int(self.deg0[node])
            return self.neigh0[node, :d].copy()
        d = int(self.deg_u[layer - 1, node])
        return self.neigh_u[layer - 1, node, :d].copy()

    def graph_nbytes(self) -> int:
        return int(
            self.neigh0.nbytes
            + self.deg0.nbytes
            + self.neigh_u.nbytes
            + self.deg_u.nbytes
            + self.levels.nbytes
        )

    def build(self) -> HNSWIndex:
        rng = np.random.default_rng(self.seed)
        n = self.n
        ml = 1.0 / np.log(max(self.m, 2))
        order = rng.permutation(n)
        # Assign levels first so storage bounds are known.
        for i in range(n):
            lvl = int(np.floor(-np.log(max(rng.random(), 1e-12)) * ml))
            self.levels[i] = min(lvl, self.max_level_cap - 1)

        self.entry_point = -1
        self.max_level = -1
        self._dist_evals[0] = 0
        for node in order:
            node = int(node)
            self.entry_point, self.max_level = kernels.insert_node(
                self.vectors,
                node,
                int(self.levels[node]),
                int(self.max_level),
                int(self.entry_point),
                int(self.m),
                int(self.m_max0),
                int(self.ef_construction),
                self.neigh0,
                self.deg0,
                self.neigh_u,
                self.deg_u,
                self._visited,
                self._visit_gen,
                self._cand_d,
                self._cand_i,
                self._res_d,
                self._res_i,
                self._dist_evals,
                self._hops,
                self._scratch_ids,
                self._scratch_d,
                self._selected,
                self._entries,
            )
        self._built = True
        return self

    def _ensure_built(self) -> None:
        if not self._built:
            raise RuntimeError("HNSWIndex.build() must be called first")

    def search(
        self, query: np.ndarray, ef: int, k: int | None = None
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        self._ensure_built()
        q = np.ascontiguousarray(query, dtype=np.float32)
        n_found = kernels.knn_search_unfiltered(
            self.vectors,
            q,
            int(self.entry_point),
            int(self.max_level),
            int(ef),
            self.neigh0,
            self.deg0,
            self.neigh_u,
            self.deg_u,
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
        )
        take = n_found if k is None else min(k, n_found)
        ids = self._out_ids[:take].copy()
        dists = self._out_dists[:take].copy()
        stats = SearchStats(dist_evals=int(self._dist_evals[0]), hops=int(self._hops[0]))
        return ids, dists, stats

    def search_filtered(
        self,
        query: np.ndarray,
        authorized: np.ndarray,
        ef: int,
        mode: int,
        k: int | None = None,
        acorn_twohop_cap: int = 16,
        seeds: np.ndarray | None = None,
        sprt_enable: bool = False,
        sprt_w: int = 24,
        sprt_llr_low: float = -2.0,
        sprt_llr_high: float = 2.0,
        sprt_ll_one: float = 0.0,
        sprt_ll_zero: float = 0.0,
        sprt_p1: float = 0.05,
        bridge_neigh: np.ndarray | None = None,
        bridge_deg: np.ndarray | None = None,
        use_bridges: bool = False,
        dist_budget: int = 0,
        racorn_b: float = 2.0,
        trigger_mode: int = 0,
        naive_w: int = 30,
        naive_thresh: float = 0.05,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        self._ensure_built()
        q = np.ascontiguousarray(query, dtype=np.float32)
        auth = np.ascontiguousarray(authorized, dtype=np.uint8)
        if seeds is None:
            seed_arr = np.full(1, -1, dtype=np.int32)
            n_seeds = 0
        else:
            seed_arr = np.ascontiguousarray(seeds, dtype=np.int32)
            n_seeds = int(seed_arr.shape[0])
            if n_seeds + 1 > self._entries.shape[0]:
                self._entries = np.empty(n_seeds + 1, dtype=np.int32)
        if bridge_neigh is None or bridge_deg is None:
            b_neigh, b_deg = kernels.empty_bridge_tables(self.n, 1)
            use_bridges = False
        else:
            b_neigh = bridge_neigh
            b_deg = bridge_deg
        n_found = kernels.knn_search_filtered(
            self.vectors,
            q,
            int(self.entry_point),
            int(self.max_level),
            int(ef),
            auth,
            int(mode),
            int(acorn_twohop_cap),
            seed_arr,
            n_seeds,
            self.neigh0,
            self.deg0,
            self.neigh_u,
            self.deg_u,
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
            bool(sprt_enable),
            int(sprt_w),
            float(sprt_llr_low),
            float(sprt_llr_high),
            float(sprt_ll_one),
            float(sprt_ll_zero),
            float(sprt_p1),
            self._sprt_abort,
            self._pass_obs,
            b_neigh,
            b_deg,
            bool(use_bridges),
            int(dist_budget),
            self._budget_abort,
            float(racorn_b),
            int(trigger_mode),
            int(naive_w),
            float(naive_thresh),
            self._naive_ring,
            self._naive_meta,
        )
        take = n_found if k is None else min(k, n_found)
        ids = self._out_ids[:take].copy()
        dists = self._out_dists[:take].copy()
        stats = SearchStats(
            dist_evals=int(self._dist_evals[0]),
            hops=int(self._hops[0]),
            sprt_abort=bool(self._sprt_abort[0]),
            budget_abort=bool(self._budget_abort[0]),
            sprt_passes=int(self._pass_obs[0]),
            sprt_obs=int(self._pass_obs[1]),
        )
        return ids, dists, stats

    def visit_state(self) -> tuple[np.ndarray, int]:
        """Visited generation array from the most recent search."""
        return self._visited, int(self._visit_gen[0])
