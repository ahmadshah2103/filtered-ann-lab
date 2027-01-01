"""AdaptiveBridgeHNSW: general predicate index, SIMD floor, SPRT cutover, overlay."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats
from filtered_ann_lab.index.kernels import MODE_BITSET, MODE_SEEDED, empty_bridge_tables
from filtered_ann_lab.index.sprt import sprt_config_for_selectivity
from filtered_ann_lab.workloads.predicates import (
    Predicate,
    PredicateIndex,
    bitmap_to_ids,
    mask_from_bitmap,
    roaring_nbytes,
)


@dataclass
class CutoverStats:
    exact_floor: int = 0
    sprt_cutover: int = 0
    graph_completed: int = 0

    def record(self, kind: str) -> None:
        if kind == "exact_floor":
            self.exact_floor += 1
        elif kind == "sprt_cutover":
            self.sprt_cutover += 1
        else:
            self.graph_completed += 1

    def as_rates(self) -> dict[str, float]:
        total = self.exact_floor + self.sprt_cutover + self.graph_completed
        if total == 0:
            return {"exact_floor": 0.0, "sprt_cutover": 0.0, "graph_completed": 0.0}
        return {
            "exact_floor": self.exact_floor / total,
            "sprt_cutover": self.sprt_cutover / total,
            "graph_completed": self.graph_completed / total,
        }


class AdaptiveBridgeHNSW:
    """Predicate-filtered ANN hybrid on a shared HNSW graph.

    Runtime predicates of any supported shape are evaluated into a Roaring match
    set. The overlay is built from geometry only — no per-predicate indexing.
    """

    def __init__(
        self,
        index: HNSWIndex,
        *,
        use_bridges: bool = False,
        ef_search: int = 64,
        exact_scan_threshold: int = 2048,
        n_seeds: int = 8,
        sprt_window: int = 24,
        m_bridge: int = 6,
        recover_degree: int = 4,
    ) -> None:
        self.index = index
        self.use_bridges = use_bridges
        self.ef_search = ef_search
        self.exact_scan_threshold = exact_scan_threshold
        self.n_seeds = n_seeds
        self.sprt_window = sprt_window
        self.m_bridge = m_bridge
        self.recover_degree = recover_degree
        self.exact = ExactSIMD(index.vectors)
        self.name = "AdaptiveBridgeHNSW+Bridges" if use_bridges else "AdaptiveBridgeHNSW"
        self.predicate_index: PredicateIndex | None = None
        self._match_ids = np.empty(0, dtype=np.int32)
        self._match_mask = np.zeros(index.n, dtype=np.uint8)
        self._match_bitmap = None
        self.cutover = CutoverStats()
        self.last_cutover = "graph_completed"
        self.bridge_neigh, self.bridge_deg = empty_bridge_tables(index.n, m_bridge)
        self.hub_ids = np.empty(0, dtype=np.int32)
        self._bridges_built = False
        if use_bridges:
            self._build_predicate_agnostic_overlay()

    def index_nbytes(self) -> int:
        total = self.index.graph_nbytes()
        if self.predicate_index is not None:
            total += self.predicate_index.nbytes()
        if self._match_bitmap is not None:
            total += roaring_nbytes(self._match_bitmap)
        if self.use_bridges:
            total += int(self.bridge_neigh.nbytes + self.bridge_deg.nbytes + self.hub_ids.nbytes)
        return total

    def ram_overhead_ratio(self) -> float:
        base = max(self.index.graph_nbytes(), 1)
        return self.index_nbytes() / base

    def install_predicate_index(self, predicate_index: PredicateIndex) -> None:
        self.predicate_index = predicate_index

    def bind_matches(self, matching_ids: np.ndarray) -> None:
        ids = np.asarray(matching_ids, dtype=np.int32)
        mask = np.zeros(self.index.n, dtype=np.uint8)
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
        self._match_mask = mask_from_bitmap(self.index.n, bitmap)
        return ids

    def _build_predicate_agnostic_overlay(self) -> None:
        """Sparse cluster bridges + bounded recovery of unused 2-hop candidates.

        Built once from vectors and the plain HNSW graph. Independent of any
        runtime predicate.
        """
        n = self.index.n
        if n < 8:
            self._bridges_built = True
            return
        rng = np.random.default_rng(0)
        n_hubs = int(min(96, max(16, round(np.sqrt(n)))))
        hub_ids = np.unique(rng.choice(n, size=min(n_hubs, n), replace=False).astype(np.int32))
        vectors = self.index.vectors
        sample_n = min(n, 4096)
        sample_idx = rng.choice(n, size=sample_n, replace=False)
        sample = vectors[sample_idx]
        hubs = vectors[hub_ids]
        d2 = (
            np.sum(sample * sample, axis=1, keepdims=True)
            + np.sum(hubs * hubs, axis=1)
            - 2.0 * (sample @ hubs.T)
        )
        assign = np.argmin(d2, axis=1)
        snapped: list[int] = []
        for h in range(hub_ids.size):
            members = sample_idx[assign == h]
            if members.size == 0:
                snapped.append(int(hub_ids[h]))
                continue
            centroid = vectors[members].mean(axis=0)
            diff = vectors[members] - centroid
            snapped.append(int(members[int(np.argmin(np.einsum("ij,ij->i", diff, diff)))]))
        hub_ids = np.unique(np.asarray(snapped, dtype=np.int32))
        self.hub_ids = hub_ids

        width = max(self.m_bridge, self.recover_degree)
        self.bridge_neigh, self.bridge_deg = empty_bridge_tables(n, width)

        if hub_ids.size > 1:
            hub_vecs = vectors[hub_ids]
            sq = np.sum(hub_vecs * hub_vecs, axis=1, keepdims=True)
            dist = sq + sq.T - 2.0 * (hub_vecs @ hub_vecs.T)
            np.fill_diagonal(dist, np.inf)
            k = min(self.m_bridge, hub_ids.size - 1)
            nn = np.argpartition(dist, kth=k - 1, axis=1)[:, :k]
            for i, hid in enumerate(hub_ids):
                self.bridge_deg[hid] = k
                self.bridge_neigh[hid, :k] = hub_ids[nn[i]]
                deg = int(self.index.deg0[hid])
                for t in range(min(deg, 4)):
                    nb = int(self.index.neigh0[hid, t])
                    if nb >= 0 and self.bridge_deg[nb] == 0:
                        self.bridge_deg[nb] = 1
                        self.bridge_neigh[nb, 0] = hid

        # Bounded RNG-style recovery: unused 2-hop neighbors of low-degree nodes.
        # Stored only when the overlay slot is still free, keeping RAM sparse.
        recover = self.recover_degree
        for node in range(n):
            if self.bridge_deg[node] > 0:
                continue
            deg = int(self.index.deg0[node])
            if deg == 0:
                continue
            seen = set(int(x) for x in self.index.neigh0[node, :deg] if int(x) >= 0)
            seen.add(node)
            recovered: list[int] = []
            for t in range(deg):
                nb = int(self.index.neigh0[node, t])
                if nb < 0:
                    continue
                deg2 = int(self.index.deg0[nb])
                for u in range(deg2):
                    cand = int(self.index.neigh0[nb, u])
                    if cand < 0 or cand in seen:
                        continue
                    seen.add(cand)
                    recovered.append(cand)
                    if len(recovered) >= recover:
                        break
                if len(recovered) >= recover:
                    break
            if recovered:
                self.bridge_deg[node] = len(recovered)
                self.bridge_neigh[node, : len(recovered)] = np.asarray(recovered, dtype=np.int32)
        self._bridges_built = True

    def matching_ids(self) -> np.ndarray:
        return self._match_ids

    def matching_mask(self) -> np.ndarray:
        return self._match_mask

    def _seeds_from_matches(self, query: np.ndarray) -> np.ndarray:
        ids = self._match_ids
        if ids.size == 0:
            return np.empty(0, dtype=np.int32)
        take = min(self.n_seeds * 4, ids.size)
        if ids.size <= take:
            sample = ids
        else:
            step = max(ids.size // take, 1)
            sample = ids[::step][:take]
        q = np.asarray(query, dtype=np.float32)
        sub = self.index.vectors[sample]
        diff = sub - q
        d2 = np.einsum("ij,ij->i", diff, diff)
        k = min(self.n_seeds, sample.size)
        pick = np.argpartition(d2, k - 1)[:k]
        return sample[pick].astype(np.int32)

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
        cfg = sprt_config_for_selectivity(sel, window=self.sprt_window)

        _, _, probe = self.index.search_filtered(
            query,
            mask,
            ef=max(16, k),
            mode=MODE_BITSET,
            k=k,
            sprt_enable=True,
            sprt_w=cfg.window,
            sprt_llr_low=cfg.lower,
            sprt_llr_high=cfg.upper,
            sprt_ll_one=cfg.ll_one,
            sprt_ll_zero=cfg.ll_zero,
            sprt_p1=cfg.p1,
        )
        nn_ids, _, nn_stats = self.index.search(query, ef=max(32, k), k=32)
        nn_rate = float(mask[nn_ids].mean()) if nn_ids.size else 0.0
        desert = probe.sprt_abort or (nn_ids.size > 0 and nn_rate <= cfg.p1)
        if desert:
            out_ids, out_d, exact_stats = self.exact.search(query, ids, k=k)
            stats = SearchStats(
                dist_evals=probe.dist_evals + nn_stats.dist_evals + exact_stats.dist_evals,
                hops=probe.hops + nn_stats.hops,
                sprt_abort=True,
                sprt_passes=probe.sprt_passes,
                sprt_obs=probe.sprt_obs,
            )
            self.last_cutover = "sprt_cutover"
            self.cutover.record("sprt_cutover")
            return self._keep_matching(out_ids, out_d, stats)

        seeds = self._seeds_from_matches(query)
        out_ids, out_d, stats = self.index.search_filtered(
            query,
            mask,
            ef=max(self.ef_search, k),
            mode=MODE_SEEDED,
            k=k,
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
            use_bridges=self.use_bridges,
        )
        stats = SearchStats(
            dist_evals=probe.dist_evals + nn_stats.dist_evals + stats.dist_evals,
            hops=probe.hops + nn_stats.hops + stats.hops,
            sprt_abort=stats.sprt_abort,
            sprt_passes=probe.sprt_passes + stats.sprt_passes,
            sprt_obs=probe.sprt_obs + stats.sprt_obs,
        )
        if stats.sprt_abort or out_ids.size < min(k, n_match):
            out_ids, out_d, exact_stats = self.exact.search(query, ids, k=k)
            stats = SearchStats(
                dist_evals=stats.dist_evals + exact_stats.dist_evals,
                hops=stats.hops,
                sprt_abort=True,
                sprt_passes=stats.sprt_passes,
                sprt_obs=stats.sprt_obs,
            )
            self.last_cutover = "sprt_cutover"
            self.cutover.record("sprt_cutover")
        else:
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
    "AdaptiveBridgeHNSW",
    "CutoverStats",
]
